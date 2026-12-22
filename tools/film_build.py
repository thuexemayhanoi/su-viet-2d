#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bộ ráp phim P01–P50 (và pilot P13): plan → voice → render → mix → qa, có checkpoint theo đoạn.

  python tools/film_build.py plan P13                 # out/films/P13/plan.json (tổng phải đúng phút Matrix)
  python tools/film_build.py voice P13 [--no-asr]     # VieNeu-TTS, MC "Ngọc Linh"; thiếu → BLOCKED_VOICE (mã 4)
  python tools/film_build.py render P13 [--segments a,b] [--jobs N] [--force] [--stills 0,5]
  python tools/film_build.py mix P13 [--jobs N]       # P13.mp4 (H.264 + AAC, −14 LUFS, ≤ −1,5 dBTP) + P13.srt
  python tools/film_build.py qa P13 [--phone-video]   # qa.json + khung hình kiểm + cập nhật MANIFEST.csv
  python tools/film_build.py review P13 --camera 8 --light 8 --voice 8 --audio 8 --reviewer "..."   # điểm người xem
  python tools/film_build.py pilot [--jobs N] [--steps plan,voice,render,mix,qa] [--spec spec.json]
  python tools/film_build.py status

Chi tiết: docs/production/FILM_BUILD.md. Toàn bộ chạy CPU, `nice 10`, không gọi API trả phí.
"""
import argparse
import csv
import glob
import hashlib
import importlib
import inspect
import json
import os
import re
import shutil
import subprocess
import sys
import time
import unicodedata

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
for _p in (ROOT, os.path.join(ROOT, "tools")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import film_cast as FC  # noqa: E402
import film_srt as FS  # noqa: E402

VERSION = "film_build/1"
RES = (1280, 720)
FPS = 24
NARRATOR = FC.NARRATOR
CROWD_SPEAKERS = {"Quân lính"}
AI_LABEL = "Giọng đọc tạo bằng AI (VieNeu-TTS)"
# chủ dự án 22/12: lời dẫn không đọc tên preset giọng; MC tự xưng / nhắc người kể là "Sử Việt"
SPOKEN_NAME_BANNED = "Ngọc Linh"
SPOKEN_NAME_SELF = "Sử Việt"
PILOT_ID = "PILOT_P13"
PILOT_RANGE_S = (120.0, 180.0)

# cài đặt giọng đo trên mẫu cổng giọng Ngọc Linh (docs/production/VOICE_GATE.md): v3 Turbo fp32, nhiệt 0,5, seed 7,
# tốc độ 1,0 (không kéo giãn), QA bằng ASR mặc định bật. Áp cho mọi cue (MC và vai) để đồng nhất.
VOICE_SETTINGS = {"precision": "fp32", "seed": 7, "temperature": 0.5, "speed": 1.0, "retries": 2}
PIECE_GAP_S = 0.30          # nghỉ giữa các câu của cùng một cue
CUE_LEAD_S = 0.25           # không đặt lời sát mép đầu đoạn
CUE_TAIL_S = 0.35           # chừa cuối đoạn
CUE_GAP_S = 0.35            # khoảng tối thiểu giữa hai cue liền nhau

# ngưỡng QA tự động
QA_DUR_TOL_S = 2.0
QA_LUFS = -14.0
QA_LUFS_TOL = 1.0
QA_TP_MAX = -1.5
QA_SRT_SPEECH_COVER = 0.95   # phần thời gian có lời được phụ đề che phủ
QA_SRT_ON_SPEECH = 0.55      # phần thời gian phụ đề hiện có lời thật (phụ đề giữ thêm 0,25–0,45 s sau câu)
QA_REVIEW_MIN = 8.0

EXIT_QA = 2
EXIT_PLAN = 3
EXIT_BLOCKED_VOICE = 4
EXIT_BLOCKED_RENDERER = 5
EXIT_OVERRUN = 6
EXIT_GATE = 7

RENDERERS = {"film_scene": ("engine.film_scene", "render_scene"),
             "battle": ("engine.battle_adapter", "render_battle_scene")}


class BuildError(Exception):
    def __init__(self, msg, code=1):
        super().__init__(msg)
        self.code = code


def log(*a):
    print(*a, file=sys.stderr, flush=True)


def out_root():
    return os.environ.get("FILM_BUILD_OUT") or os.path.join(ROOT, "out", "films")


def film_dir(fid, *sub):
    d = os.path.join(out_root(), fid, *sub)
    return d


def jload(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def jsave(p, obj):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    os.replace(tmp, p)


def read_text(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def hobj(obj, n=16):
    return sha_bytes(json.dumps(obj, sort_keys=True, ensure_ascii=False, default=str).encode())[:n]


def nfc(s):
    return unicodedata.normalize("NFC", s or "")


def rel(p):
    try:
        return os.path.relpath(p, ROOT)
    except ValueError:
        return p


def be_nice():
    try:
        cur = os.nice(0)
        if cur < 10:
            os.nice(10 - cur)
    except OSError:
        pass


# ======================================================================= dữ liệu nguồn
def src_paths(kind, xid):
    """kind film|battle → (đường dẫn kịch bản văn học, đường dẫn kế hoạch đạo diễn)."""
    sub = "films" if kind == "film" else "battles"
    return (os.path.join(ROOT, "screenplay", sub, f"{xid}.json"),
            os.path.join(ROOT, "screenplay", "director", sub, f"{xid}.json"))


_JCACHE = {}


def jcached(p):
    st = os.stat(p)
    k = (p, st.st_mtime_ns, st.st_size)
    if k not in _JCACHE:
        _JCACHE[k] = jload(p)
    return _JCACHE[k]


_MATRIX = {}


def _films_json():
    p = os.path.join(ROOT, "data", "films.json")
    if not os.path.exists(p):
        return {}
    d = jload(p)
    return d if isinstance(d, dict) else {f["id"]: f for f in d}


def matrix_minutes(fid):
    """phút theo Master Matrix: bible/Su_Viet_2D_Series_Bible.xlsx (sheet Phim, cột 'Thời lượng (phút)'),
    đối chiếu data/films.json. Lệch nhau → lỗi (chạy lại tools/excel_to_json.py)."""
    if not _MATRIX:
        xl = os.path.join(ROOT, "bible", "Su_Viet_2D_Series_Bible.xlsx")
        js = {k: f.get("phut") for k, f in _films_json().items()}
        xm, src = {}, None
        try:
            import openpyxl
            wb = openpyxl.load_workbook(xl, read_only=True, data_only=True)
            ws = wb["Phim"]
            rows = ws.iter_rows(values_only=True)
            head = [str(x or "").strip() for x in next(rows)]
            ci = head.index("ID")
            cm = next(i for i, h in enumerate(head) if h.startswith("Thời lượng"))
            for r in rows:
                if r and r[ci]:
                    xm[str(r[ci]).strip()] = r[cm]
            wb.close()
            src = rel(xl)
        except Exception as e:  # noqa: BLE001
            if not js:
                raise BuildError(f"không đọc được Matrix Excel ({e}) và không có data/films.json", EXIT_PLAN)
            log(f"! không đọc được Excel ({e}); dùng data/films.json")
            xm, src = dict(js), "data/films.json"
        for k, v in xm.items():
            if js and k in js and js[k] != v:
                raise BuildError(f"{k}: Excel {v} phút ≠ data/films.json {js[k]} phút — chạy python tools/excel_to_json.py", EXIT_PLAN)
        _MATRIX.update(xm)
        _MATRIX["__src__"] = src
    if fid not in _MATRIX or not isinstance(_MATRIX[fid], (int, float)):
        raise BuildError(f"{fid} không có trong Master Matrix", EXIT_PLAN)
    return _MATRIX[fid]


def settings_preset(setting_id):
    p = os.path.join(ROOT, "data", "settings.json")
    if not os.path.exists(p):
        return ""
    s = jcached(p)
    return (s.get(setting_id) or {}).get("preset", "") if isinstance(s, dict) else ""


def settings_info(setting_id):
    p = os.path.join(ROOT, "data", "settings.json")
    if not os.path.exists(p):
        return {}
    s = jcached(p)
    return (s.get(setting_id) or {}) if isinstance(s, dict) else {}


def scene_by_id(doc, sid):
    for s in doc.get("scenes", []):
        if s.get("id") == sid:
            return s
    raise BuildError(f"không thấy cảnh {sid} trong {doc.get('id')}", EXIT_PLAN)


# ======================================================================= PLAN
def cue_role(speaker, cast_role=None):
    if speaker == NARRATOR and not cast_role:
        return "narrator"
    if speaker in CROWD_SPEAKERS:
        return "crowd"
    return "character"


def scene_cues(dscene, lscene):
    """cue thoại của một cảnh, mốc theo hệ thời gian của kế hoạch cảnh (scene-plan base: tuyệt đối trên phim với
    cảnh phim, tính từ đầu trận với cảnh trận). Kế hoạch đạo diễn không có voice_cues thì lấy lines văn học."""
    out = []
    if "voice_cues" in dscene:
        for c in dscene["voice_cues"]:
            out.append({"vid": c["vid"], "speaker": c["speaker"], "cast_role": c.get("cast_role"),
                        "text": nfc(c["text"]).strip(), "label": c.get("label", ""), "direction": c.get("direction", ""),
                        "start_ms": int(c["start_ms"]), "end_ms": int(c["end_ms"])})
    elif lscene is not None:
        for i, L in enumerate(lscene.get("lines", []), 1):
            out.append({"vid": f"{dscene['id']}-L{i:02d}", "speaker": L["speaker"], "cast_role": L.get("cast_role"),
                        "text": nfc(L["text"]).strip(), "label": L.get("label", ""), "direction": "",
                        "start_ms": int(round(L["start"] * 1000)),
                        "end_ms": int(round(L["end"] * 1000))})
    return [c for c in out if c["text"]]


INTERIOR_PRESETS = ("palace", "temple", "tomb")


def battle_route(bid, bs, bls, setting):
    """bộ dựng cho một cảnh trận. Engine trận chỉ dựng ngoài trời và quân đội; cảnh nội thất (cung, phủ, đền,
    lăng) hoặc phong cảnh không quân, không cờ (mức giao chiến 0, không có người diễn) thì dựng bằng film_scene
    như cảnh phim — đúng bối cảnh, ánh sáng và cận cảnh theo kịch bản (P11/T19: engine trận dựng phủ Đại La
    thành bãi cỏ, người chỉ vài chấm)."""
    info = settings_info(setting)
    if info.get("loai") == "Nội cảnh" or info.get("preset") in INTERIOR_PRESETS:
        return "film_scene", "nội thất"
    try:
        from engine import battle_adapter as BA
        a = BA.analyse_scene(bid, bs, bls or {})
    except Exception:  # noqa: BLE001 — phân tích lỗi thì giữ engine trận như cũ
        return "battle", "mặc định"
    if a["level"] == 0 and not a["staged"]:
        return "film_scene", "phong cảnh không quân"
    return "battle", f"mức {a['level']}, {'có người diễn' if a['staged'] else 'phong cảnh có quân/cờ'}"


def _seg_entry(seg_id, renderer, scene_id, t0, plan_start, plan_end, *, battle_id=None, parent=None,
               subrange=False, setting="", lit_file="", dir_file=""):
    return {"seg_id": seg_id, "renderer": renderer, "scene_id": scene_id, "battle_id": battle_id,
            "parent_scene": parent, "t0_ms": int(t0), "dur_ms": int(plan_end - plan_start),
            "plan_start_ms": int(plan_start), "plan_end_ms": int(plan_end), "subrange": bool(subrange),
            "setting": setting, "preset": settings_preset(setting), "literary_file": lit_file, "director_file": dir_file}


def _add_cues(plan_cues, seg, cues, rng=None):
    """thêm cue của đoạn vào danh sách phim; mốc ra mốc tuyệt đối trên phim. rng=(a,b) chỉ lấy cue nằm gọn trong."""
    off = seg["t0_ms"] - seg["plan_start_ms"]
    for c in cues:
        if rng and not (c["start_ms"] >= rng[0] and c["end_ms"] <= rng[1]):
            continue
        if c["start_ms"] < seg["plan_start_ms"] - 1 or c["start_ms"] >= seg["plan_end_ms"]:
            raise BuildError(f"cue {c['vid']} ({c['start_ms']} ms) nằm ngoài cảnh {seg['seg_id']}", EXIT_PLAN)
        role = cue_role(c["speaker"], c.get("cast_role"))
        voice = NARRATOR if role == "narrator" else FC.voice_for(c["speaker"], c.get("cast_role"))
        plan_cues.append({**c, "vid": c["vid"], "seg_id": seg["seg_id"], "role": role, "voice": voice,
                          "scene_start_ms": c["start_ms"], "scene_end_ms": min(c["end_ms"], seg["plan_end_ms"]),
                          "plan_start_ms": c["start_ms"] + off, "plan_end_ms": min(c["end_ms"], seg["plan_end_ms"]) + off})


def _uniq_vids(cues):
    seen = {}
    for c in cues:
        if c["vid"] in seen:   # cùng một trận được dùng hai lần trong một phim
            c["vid"] = f"{c['seg_id']}::{c['vid']}"
        seen[c["vid"]] = 1


def build_plan(fid):
    lit_p, dir_p = src_paths("film", fid)
    if not os.path.exists(dir_p):
        raise BuildError(f"thiếu kế hoạch đạo diễn {rel(dir_p)}", EXIT_PLAN)
    D, L = jload(dir_p), jload(lit_p)
    minutes = matrix_minutes(fid)
    segs, cues, t = [], [], 0
    for ds in D["scenes"]:
        if int(ds["start_ms"]) != t:
            raise BuildError(f"{ds['id']}: bắt đầu {ds['start_ms']} ms, chờ {t} ms (hở/chồng cảnh)", EXIT_PLAN)
        ls = next((s for s in L["scenes"] if s["id"] == ds["id"]), None)
        dur = int(ds["end_ms"]) - int(ds["start_ms"])
        if ds.get("battle_ref"):
            bid = ds["battle_ref"]
            blit, bdir = src_paths("battle", bid)
            if not os.path.exists(bdir):
                raise BuildError(f"{ds['id']}: thiếu kế hoạch trận {rel(bdir)}", EXIT_PLAN)
            B, BL = jload(bdir), jload(blit)
            if int(B["duration_ms"]) != dur:
                raise BuildError(f"{ds['id']}: cảnh {dur} ms nhưng trận {bid} dài {B['duration_ms']} ms", EXIT_PLAN)
            bt = 0
            for bs in B["scenes"]:
                if int(bs["start_ms"]) != bt:
                    raise BuildError(f"{bid}/{bs['id']}: hở/chồng cảnh trận", EXIT_PLAN)
                bls = next((s for s in BL["scenes"] if s["id"] == bs["id"]), None)
                bset = bs.get("setting") or ds.get("setting", "")
                rname, why = battle_route(bid, bs, bls, bset)
                seg = _seg_entry(f"{ds['id']}__{bs['id']}", rname, bs["id"], t + bt, bs["start_ms"], bs["end_ms"],
                                 battle_id=bid, parent=ds["id"], setting=bset,
                                 lit_file=rel(blit), dir_file=rel(bdir))
                seg["route"] = why
                segs.append(seg)
                _add_cues(cues, seg, scene_cues(bs, bls))
                bt = int(bs["end_ms"])
            if bt != dur:
                raise BuildError(f"{bid}: tổng cảnh trận {bt} ms ≠ {dur} ms", EXIT_PLAN)
        else:
            seg = _seg_entry(ds["id"], "film_scene", ds["id"], t, ds["start_ms"], ds["end_ms"],
                             setting=ds.get("setting", ""), lit_file=rel(lit_p), dir_file=rel(dir_p))
            segs.append(seg)
            _add_cues(cues, seg, scene_cues(ds, ls))
        t += dur
    total = sum(s["dur_ms"] for s in segs)
    want = int(round(minutes * 60000))
    if total != want or t != want:
        raise BuildError(f"{fid}: tổng {total / 60000:.3f} phút ≠ Matrix {minutes} phút — không dựng", EXIT_PLAN)
    _uniq_vids(cues)
    spoken = [c["vid"] for c in cues if SPOKEN_NAME_BANNED in (c.get("text") or "")]
    if spoken:
        raise BuildError(f"{fid}: lời đọc còn tên '{SPOKEN_NAME_BANNED}' ({spoken[:4]}) — MC tự xưng/nhắc kênh là "
                         f"'{SPOKEN_NAME_SELF}' (preset giọng vẫn là Ngọc Linh); sửa kịch bản", EXIT_PLAN)
    return _plan_doc(fid, D.get("title", ""), minutes, segs, cues, {"literary": lit_p, "director": dir_p})


def _plan_doc(fid, title, minutes, segs, cues, srcs, pilot=None):
    srcfiles = {}
    for s in segs:
        for k in ("literary_file", "director_file"):
            p = os.path.join(ROOT, s[k])
            if s[k] and s[k] not in srcfiles and os.path.exists(p):
                srcfiles[s[k]] = sha_file(p)
    return {"schema": VERSION, "film_id": fid, "title": title, "matrix_minutes": minutes,
            "matrix_source": _MATRIX.get("__src__"), "total_ms": sum(s["dur_ms"] for s in segs),
            "res": list(RES), "fps": FPS, "source_files": srcfiles, "pilot": pilot,
            "segments": segs, "cues": sorted(cues, key=lambda c: c["plan_start_ms"]),
            "counts": {"segments": len(segs), "battle_segments": sum(s["renderer"] == "battle" for s in segs),
                       "cues": len(cues), "narration_cues": sum(c["role"] == "narrator" for c in cues)}}


# ---------------------------------------------------------------- pilot
def _auto_dialogue_window(ds, max_ms=70000, pad=2000):
    cs = sorted(ds.get("voice_cues", []), key=lambda c: c["start_ms"])
    best = None
    for i in range(len(cs)):
        for j in range(i, len(cs)):
            span = cs[j]["end_ms"] - cs[i]["start_ms"] + 2 * pad
            if span > max_ms:
                break
            sub = cs[i:j + 1]
            score = (sum(c["speaker"] != NARRATOR for c in sub) * 3 + len({c["speaker"] for c in sub})
                     + (1 if any(c["speaker"] == NARRATOR for c in sub) else 0))
            if best is None or score > best[0]:
                best = (score, cs[i]["start_ms"], cs[j]["end_ms"])
    if not best:
        return None
    a = max(int(ds["start_ms"]), best[1] - pad)
    b = min(int(ds["end_ms"]), best[2] + pad)
    return a, b


def default_pilot_spec():
    """đoạn trích P13: (1) cảnh đối thoại P13-S02, (2) một cảnh trận T21 có lời dẫn, (3) khoảnh khắc bản đồ."""
    _, dir_p = src_paths("film", "P13")
    D = jload(dir_p)
    parts = []
    s02 = scene_by_id(D, "P13-S02")
    w = _auto_dialogue_window(s02, max_ms=70000)
    if not w:
        raise BuildError("pilot: P13-S02 không có thoại", EXIT_PLAN)
    parts.append({"scene": "P13-S02", "start_ms": w[0], "end_ms": w[1], "why": "đối thoại"})
    bscene = next(s for s in D["scenes"] if s.get("battle_ref") == "T21")
    B = jload(src_paths("battle", "T21")[1])
    pick = None
    for bs in B["scenes"]:     # ưu tiên T21-S07 (hai hạm đội áp sát, có lời dẫn); không có thì cảnh trận đầu có lời
        if bs["id"] == "T21-S07" and bs.get("voice_cues"):
            pick = bs
            break
    pick = pick or next(bs for bs in B["scenes"] if bs.get("voice_cues"))
    c0 = min(pick["voice_cues"], key=lambda c: c["start_ms"])
    a = max(int(pick["start_ms"]), c0["start_ms"] - 5000)
    b = min(int(pick["end_ms"]), a + 60000)
    parts.append({"scene": bscene["id"], "battle_scene": pick["id"], "start_ms": a, "end_ms": b, "why": "trận"})
    # bản đồ/sơ đồ ngoài trận, ưu tiên khoảnh khắc có lời dẫn nằm trọn trong cửa sổ ≤ 45 s
    cands = []
    for ds in D["scenes"]:
        if ds.get("battle_ref"):
            continue
        for bt in ds.get("beats", []):
            txt = (bt.get("source_beat") or "").lower()
            if bt.get("intent") != "graphic" or not ("bản đồ" in txt or "sơ đồ" in txt):
                continue
            a, b = int(bt["start_ms"]), int(bt["end_ms"])
            cs = [c for c in ds.get("voice_cues", []) if c["end_ms"] > a and c["start_ms"] < b]
            if cs:
                a = max(int(ds["start_ms"]), min(a, min(c["start_ms"] for c in cs) - 1500))
                b = min(int(ds["end_ms"]), max(b, max(c["end_ms"] for c in cs) + 2000))
            if b - a <= 45000:
                cands.append((0 if any(c["speaker"] == NARRATOR for c in cs) else 1, a, ds["id"], b))
    if not cands:
        raise BuildError("pilot: không thấy beat bản đồ/sơ đồ (intent graphic) trong P13", EXIT_PLAN)
    _, a, sid, b = min(cands)
    parts.append({"scene": sid, "start_ms": a, "end_ms": b, "why": "bản đồ"})

    def film_t(pt):
        ds = scene_by_id(D, pt["scene"])
        return ds["start_ms"] + pt["start_ms"] if pt.get("battle_scene") else pt["start_ms"]
    parts.sort(key=film_t)
    return {"film": "P13", "id": PILOT_ID, "parts": parts}


def build_pilot_plan(spec=None):
    spec = spec or default_pilot_spec()
    fid = spec["film"]
    lit_p, dir_p = src_paths("film", fid)
    D, L = jload(dir_p), jload(lit_p)
    segs, cues, t = [], [], 0
    for k, part in enumerate(spec["parts"], 1):
        ds = scene_by_id(D, part["scene"])
        a, b = int(part["start_ms"]), int(part["end_ms"])
        if part.get("battle_scene"):
            bid = ds["battle_ref"]
            blit, bdir = src_paths("battle", bid)
            B, BL = jload(bdir), jload(blit)
            bs = scene_by_id(B, part["battle_scene"])
            if not (bs["start_ms"] <= a < b <= bs["end_ms"]):
                raise BuildError(f"pilot: {a}–{b} ngoài cảnh {bs['id']}", EXIT_PLAN)
            bls = next((s for s in BL["scenes"] if s["id"] == bs["id"]), None)
            seg = _seg_entry(f"X{k}_{ds['id']}__{bs['id']}", "battle", bs["id"], t, a, b, battle_id=bid, parent=ds["id"],
                             subrange=(a, b) != (bs["start_ms"], bs["end_ms"]),
                             setting=bs.get("setting") or ds.get("setting", ""), lit_file=rel(blit), dir_file=rel(bdir))
            segs.append(seg)
            _add_cues(cues, seg, scene_cues(bs, bls), rng=(a, b))
        else:
            if ds.get("battle_ref"):
                raise BuildError(f"pilot: {ds['id']} là cảnh trận, cần battle_scene", EXIT_PLAN)
            if not (ds["start_ms"] <= a < b <= ds["end_ms"]):
                raise BuildError(f"pilot: {a}–{b} ngoài cảnh {ds['id']}", EXIT_PLAN)
            ls = next((s for s in L["scenes"] if s["id"] == ds["id"]), None)
            seg = _seg_entry(f"X{k}_{ds['id']}", "film_scene", ds["id"], t, a, b,
                             subrange=(a, b) != (ds["start_ms"], ds["end_ms"]), setting=ds.get("setting", ""),
                             lit_file=rel(lit_p), dir_file=rel(dir_p))
            segs.append(seg)
            _add_cues(cues, seg, scene_cues(ds, ls), rng=(a, b))
        t += b - a
    tot = t / 1000.0
    if not (PILOT_RANGE_S[0] <= tot <= PILOT_RANGE_S[1]):
        raise BuildError(f"pilot dài {tot:.1f} s, cần {PILOT_RANGE_S[0]:.0f}–{PILOT_RANGE_S[1]:.0f} s", EXIT_PLAN)
    _uniq_vids(cues)
    return _plan_doc(spec.get("id", PILOT_ID), f"Pilot {fid} – {D.get('title', '')}", round(tot / 60.0, 3),
                     segs, cues, {}, pilot=spec)


def plan_path(fid):
    return film_dir(fid, "plan.json")


def write_plan(fid, spec=None):
    plan = build_pilot_plan(spec) if fid == PILOT_ID else build_plan(fid)
    jsave(plan_path(fid), plan)
    return plan


def load_plan(fid, *, rebuild=True, spec=None):
    """plan.json; dựng lại nếu kịch bản nguồn đã đổi (sha256)."""
    p = plan_path(fid)
    if os.path.exists(p):
        plan = jload(p)
        stale = any(not os.path.exists(os.path.join(ROOT, f)) or sha_file(os.path.join(ROOT, f)) != h
                    for f, h in plan.get("source_files", {}).items())
        if not stale:
            return plan
        if not rebuild:
            raise BuildError(f"{fid}: kịch bản đã đổi sau khi lập plan — chạy lại plan", EXIT_PLAN)
        log(f"· {fid}: kịch bản nguồn đã đổi, lập lại plan")
        spec = spec or plan.get("pilot")
    return write_plan(fid, spec)


# ======================================================================= VOICE GATE
def voice_gate():
    """trạng thái cổng giọng MC (docs/production/VOICE_GATE.md, mục 'Trạng thái cổng', chữ đậm đầu tiên)."""
    p = os.environ.get("FILM_BUILD_VOICE_GATE") or os.path.join(ROOT, "docs", "production", "VOICE_GATE.md")
    if not os.path.exists(p):
        return {"status": "MISSING", "file": rel(p)}
    txt = read_text(p)
    i = txt.find("Trạng thái cổng")
    m = re.search(r"\*\*([A-ZĐ_ ]+?)\*\*", txt[i:] if i >= 0 else txt)
    st = (m.group(1).strip() if m else "UNKNOWN").replace(" ", "_")
    if st in ("ĐẠT",):
        st = "PASS"
    return {"status": st, "file": rel(p), "sha256": sha_file(p)}


def require_gate(fid, allow_pending):
    g = voice_gate()
    if fid == PILOT_ID or g["status"] == "PASS":
        return g
    if allow_pending:
        log(f"! cổng giọng {g['status']}: chạy {fid} ở chế độ xem trước (không giao như phim hoàn chỉnh)")
        return {**g, "override": True}
    raise BuildError(f"cổng giọng MC đang {g['status']} ({g['file']}): chưa được dựng hàng loạt. "
                     "Chờ chủ dự án nghe mẫu ≥ 8/10, hoặc thêm --allow-pending-gate để làm bản xem trước.", EXIT_GATE)


# ======================================================================= VOICE (VieNeu-TTS)
class VieNeu:
    """gọi VieNeu-TTS offline như engine/audio.py (subprocess `vieneu_tts.py lines`). Thiếu gì → BLOCKED_VOICE."""

    def __init__(self):
        self.py = os.path.expanduser(os.environ.get("VIENEU_PY", "~/.vieneu-tts/venv/bin/python"))
        self.script = self._find_script()

    @staticmethod
    def _find_script():
        cands = []
        if os.environ.get("VIENEU_SCRIPT"):
            cands.append(os.environ["VIENEU_SCRIPT"])
        for pat in ("~/.claude/plugins/synced/*/vieneu-tts/skills/vieneu-tts/scripts/vieneu_tts.py",
                    "/root/.claude/plugins/synced/*/vieneu-tts/skills/vieneu-tts/scripts/vieneu_tts.py",
                    "~/.claude/skills/**/vieneu-tts/scripts/vieneu_tts.py",
                    "/root/.claude/skills/**/vieneu-tts/scripts/vieneu_tts.py"):
            cands += sorted(glob.glob(os.path.expanduser(pat), recursive=True))
        return next((c for c in cands if os.path.isfile(c)), None)

    def _run_json(self, args, timeout=300):
        r = subprocess.run(["nice", "-n", "10", self.py, self.script, *args], capture_output=True, text=True,
                           timeout=timeout)
        try:
            return r.returncode, json.loads(r.stdout.strip().splitlines()[-1]) if r.stdout.strip() else None, r.stderr
        except (json.JSONDecodeError, IndexError):
            return r.returncode, None, r.stderr

    def provenance(self, need_voices):
        if not os.path.isfile(self.py) or not os.access(self.py, os.X_OK):
            raise BuildError(f"BLOCKED_VOICE: không có Python của VieNeu-TTS ({self.py}); đặt VIENEU_PY", EXIT_BLOCKED_VOICE)
        if not self.script:
            raise BuildError("BLOCKED_VOICE: không tìm thấy vieneu_tts.py; đặt VIENEU_SCRIPT", EXIT_BLOCKED_VOICE)
        rc, vs, err = self._run_json(["voices"])
        if rc != 0 or not vs or not vs.get("ok"):
            raise BuildError(f"BLOCKED_VOICE: lệnh voices lỗi (mã {rc}): {err[-600:]}", EXIT_BLOCKED_VOICE)
        names = {nfc(v["name"]): v for v in vs.get("voices", [])}
        missing = sorted(v for v in need_voices if nfc(v) not in names)
        if NARRATOR not in names or missing:
            raise BuildError(f"BLOCKED_VOICE: VieNeu thiếu giọng {missing or [NARRATOR]} (có: {sorted(names)})",
                             EXIT_BLOCKED_VOICE)
        rc, doc, err = self._run_json(["doctor"])
        if rc != 0 or not doc or not doc.get("ok"):
            raise BuildError(f"BLOCKED_VOICE: doctor lỗi (mã {rc}): {err[-600:]}", EXIT_BLOCKED_VOICE)
        home = doc.get("home") or os.path.expanduser("~/.vieneu-tts")
        pins = {}
        man = os.path.join(home, "models", "manifest.json")
        if os.path.exists(man):
            m = jload(man)
            pins = {k: {kk: v.get(kk) for kk in ("repo", "revision", "license") if kk in v}
                    for k, v in (m.get("pins") or {}).items()}
        preset_file, preset_fp = None, None
        cands = glob.glob(os.path.join(home, "models", "vieneu-v3-turbo", "voices_v3_turbo.json"))
        venv = os.path.dirname(os.path.dirname(self.py))
        cands += glob.glob(os.path.join(venv, "lib", "python*", "site-packages", "vieneu", "assets", "voices_v3_turbo.json"))
        if cands:
            preset_file = cands[0]
            pj = jload(preset_file)
            presets = pj.get("presets", pj) if isinstance(pj, dict) else {}
            entry = presets.get(NARRATOR) if isinstance(presets, dict) else None
            if entry is not None:
                preset_fp = sha_bytes(json.dumps(entry, sort_keys=True, ensure_ascii=False).encode())
        return {"engine": "VieNeu-TTS v3 Turbo (offline, CPU)", "python": self.py, "script": self.script,
                "script_sha256": sha_file(self.script), "doctor": doc, "model_pins": pins,
                "narrator": {"name": NARRATOR, **{k: names[NARRATOR].get(k) for k in ("gender", "region", "style")},
                             "cloned": False, "preset_file": preset_file,
                             "preset_file_sha256": sha_file(preset_file) if preset_file else None,
                             "preset_fingerprint": preset_fp},
                "voices_used": {v: {k: names[nfc(v)].get(k) for k in ("gender", "region", "style")} for v in need_voices}}

    def synth(self, lines, outdir, asr=False, log_path=None):
        """lines [{"id","text","voice"}] → outdir/<id>.wav, dur.json, qa_report.json. Trả về (mã, qa_report)."""
        os.makedirs(outdir, exist_ok=True)
        lp = os.path.join(outdir, "lines.json")
        jsave(lp, lines)
        s = VOICE_SETTINGS
        cmd = ["nice", "-n", "10", self.py, self.script, "lines", lp, outdir, "--precision", s["precision"],
               "--seed", str(s["seed"]), "--temperature", str(s["temperature"]), "--speed", str(s["speed"]),
               "--retries", str(s["retries"])] + (["--asr"] if asr else [])
        with open(log_path or os.path.join(outdir, "vieneu.log"), "a", encoding="utf-8") as lf:
            lf.write(f"\n# {time.strftime('%Y-%m-%d %H:%M:%S')} {' '.join(cmd)}\n")
            lf.flush()
            r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=lf, text=True)
        rep_p = os.path.join(outdir, "qa_report.json")
        rep = jload(rep_p) if os.path.exists(rep_p) else None
        return r.returncode, rep


TTS_FACTORY = VieNeu      # bài kiểm thử thay bằng bộ giả


def _wav_info(p):
    import soundfile as sf
    i = sf.info(p)
    return {"sr": i.samplerate, "dur_s": round(i.frames / i.samplerate, 4), "frames": i.frames, "channels": i.channels}


def concat_pieces(piece_paths, out_path, gap_s=PIECE_GAP_S):
    """nối các câu của một cue (mono), chèn nghỉ gap_s. Trả về [(offset_s, dur_s)]."""
    import numpy as np
    import soundfile as sf
    parts, offs, t, sr0 = [], [], 0.0, None
    for k, p in enumerate(piece_paths):
        y, sr = sf.read(p, dtype="float32", always_2d=False)
        if y.ndim > 1:
            y = y.mean(1)
        if sr0 is None:
            sr0 = sr
        if sr != sr0:
            raise BuildError(f"{p}: {sr} Hz khác {sr0} Hz")
        if k:
            parts.append(np.zeros(int(round(gap_s * sr)), np.float32))
            t += gap_s
        offs.append((round(t, 4), round(len(y) / sr, 4)))
        parts.append(y)
        t += len(y) / sr
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    sf.write(out_path, np.concatenate(parts) if parts else np.zeros(1, np.float32), sr0 or 48000, subtype="PCM_16")
    return offs


def fit_timing(items, seg_dur_s, lead=CUE_LEAD_S, tail=CUE_TAIL_S, gap=CUE_GAP_S):
    """xếp cue thật vào đoạn: giữ mốc kế hoạch khi được; lời dài hơn khe thì đẩy vào khoảng lặng phía sau,
    hết chỗ thì kéo các cue trước lùi lại (vẫn trong đoạn). Không bao giờ cắt lời.
    items: [{"vid", "p": mốc kế hoạch (s, tính từ đầu đoạn), "pe": hết khe kế hoạch, "d": độ dài thật}]
    Trả về (danh sách {"vid","start","end","shift","slot_over"}, overrun_s ≥ 0)."""
    order = sorted(range(len(items)), key=lambda i: (items[i]["p"], i))
    st = {}
    prev_end = None
    for i in order:
        p, d = items[i]["p"], items[i]["d"]
        s = max(p, lead) if prev_end is None else max(p, lead, prev_end + gap)
        st[i] = s
        prev_end = s + d
    limit = seg_dur_s - tail
    overrun = 0.0
    if order and prev_end > limit + 1e-9:
        fwd = dict(st)
        nxt = limit
        for i in reversed(order):
            st[i] = min(st[i], nxt - items[i]["d"])
            nxt = st[i] - gap
        if st[order[0]] < lead - 1e-9:          # không đủ chỗ cả đoạn: giữ bố trí xuôi và báo tràn
            overrun = round(fwd[order[-1]] + items[order[-1]]["d"] - limit, 3)
            st = fwd
    out = []
    for i, it in enumerate(items):
        s = st[i]
        e = s + it["d"]
        out.append({"vid": it["vid"], "start": round(s, 4), "end": round(e, 4), "shift": round(s - it["p"], 4),
                    "slot_over": round(max(0.0, e - it.get("pe", e)), 4)})
    return out, overrun


def voice_manifest_path(fid):
    return film_dir(fid, "voice_manifest.json")


def cmd_voice(fid, *, asr=True, allow_pending_gate=False, spec=None):
    plan = load_plan(fid, spec=spec)
    gate = require_gate(fid, allow_pending_gate)
    cues = plan["cues"]
    need = sorted({c["voice"] for c in cues} | {NARRATOR})
    tts = TTS_FACTORY()
    prov = tts.provenance(need)
    vdir = film_dir(fid, "voice")
    tdir = os.path.join(vdir, "tts")
    lines, by_cue = [], {}
    for c in cues:
        ps = FS.tts_pieces(c["text"])
        ids = []
        for k, t in enumerate(ps):
            pid = f"{c['vid']}__p{k:02d}".replace("::", "--")
            lines.append({"id": pid, "text": t, "voice": c["voice"]})
            ids.append((pid, t))
        by_cue[c["vid"]] = ids
    key = hobj({"lines": lines, "settings": VOICE_SETTINGS, "asr": asr, "pins": prov.get("model_pins"),
                "preset": prov["narrator"].get("preset_fingerprint"), "script": prov["script_sha256"]})
    done_p = os.path.join(tdir, "done.json")
    done = jload(done_p) if os.path.exists(done_p) else {}
    rep = None
    if done.get("key") == key and all(os.path.exists(os.path.join(tdir, f"{L['id']}.wav")) for L in lines):
        log(f"· {fid}: giọng đã có ({len(lines)} câu), bỏ qua VieNeu")
        rep = jload(os.path.join(tdir, "qa_report.json"))
    else:
        log(f"· {fid}: VieNeu-TTS {len(lines)} câu ({len(cues)} cue), log: {rel(os.path.join(tdir, 'vieneu.log'))}")
        t0 = time.time()
        rc, rep = tts.synth(lines, tdir, asr=asr)
        if rep is None or rc not in (0, 2):
            raise BuildError(f"BLOCKED_VOICE: VieNeu lines lỗi (mã {rc}), xem {rel(os.path.join(tdir, 'vieneu.log'))}",
                             EXIT_BLOCKED_VOICE)
        jsave(done_p, {"key": key, "rc": rc, "status": rep.get("status"), "seconds": round(time.time() - t0, 1),
                       "finished": time.strftime("%Y-%m-%dT%H:%M:%S")})
    qa_by = {r["id"]: r for r in rep.get("lines", [])}
    # giọng VieNeu thực dùng phải đúng giọng yêu cầu (không thay thế ngầm)
    wrong = [(L["id"], L["voice"], qa_by.get(L["id"], {}).get("voice")) for L in lines
             if nfc(qa_by.get(L["id"], {}).get("voice")) != nfc(L["voice"])]
    if wrong:
        raise BuildError(f"BLOCKED_VOICE: giọng sinh ra khác giọng yêu cầu: {wrong[:5]}", EXIT_BLOCKED_VOICE)
    failed = [r["id"] for r in rep.get("lines", []) if any(i.get("level") == "fail" for i in r.get("issues", []))]
    # ghép câu thành cue, đo thật, băm
    cue_info = {}
    for c in cues:
        pp = [os.path.join(tdir, f"{pid}.wav") for pid, _ in by_cue[c["vid"]]]
        miss = [p for p in pp if not os.path.exists(p)]
        if miss:
            raise BuildError(f"BLOCKED_VOICE: thiếu WAV {rel(miss[0])}", EXIT_BLOCKED_VOICE)
        cw = os.path.join(vdir, "cues", c["vid"].replace("::", "--") + ".wav")
        offs = concat_pieces(pp, cw)
        inf = _wav_info(cw)
        cue_info[c["vid"]] = {
            "wav": rel(cw), "sha256": sha_file(cw), "dur_s": inf["dur_s"], "sr": inf["sr"],
            "pieces": [{"id": pid, "text": t, "wav": rel(p), "sha256": sha_file(p), "offset_s": o, "dur_s": d,
                        "qa": {k: qa_by.get(pid, {}).get(k) for k in ("issues", "cer", "asr_text", "attempt", "seed", "cached")}}
                       for (pid, t), p, (o, d) in zip(by_cue[c["vid"]], pp, offs)]}
    # khớp thời gian theo đoạn
    seg_by = {s["seg_id"]: s for s in plan["segments"]}
    timing, overruns, cue_timing = {}, [], {}
    for sid, seg in seg_by.items():
        sc = [c for c in cues if c["seg_id"] == sid]
        if not sc:
            continue
        items = [{"vid": c["vid"], "p": (c["plan_start_ms"] - seg["t0_ms"]) / 1000.0,
                  "pe": (c["plan_end_ms"] - seg["t0_ms"]) / 1000.0, "d": cue_info[c["vid"]]["dur_s"]} for c in sc]
        fit, over = fit_timing(items, seg["dur_ms"] / 1000.0)
        if over > 0:
            overruns.append({"seg_id": sid, "overrun_s": over, "cues": [c["vid"] for c in sc],
                             "speech_s": round(sum(i["d"] for i in items), 2), "seg_s": seg["dur_ms"] / 1000.0})
        cue_timing[sid] = []
        for c, f in zip(sc, fit):
            t_abs = seg["t0_ms"] / 1000.0 + f["start"]
            timing[c["vid"]] = {"seg_start_s": f["start"], "seg_end_s": f["end"],
                                "start_s": round(t_abs, 4), "end_s": round(t_abs + (f["end"] - f["start"]), 4),
                                "scene_start_ms": int(round(seg["plan_start_ms"] + f["start"] * 1000)),
                                "scene_end_ms": int(round(seg["plan_start_ms"] + f["end"] * 1000)),
                                "shift_s": f["shift"], "slot_over_s": f["slot_over"]}
            cue_timing[sid].append({"vid": c["vid"], "speaker": c["speaker"], "cast_role": c.get("cast_role"),
                                    "role": c["role"], "voice": c["voice"], "text": c["text"],
                                    "start_ms": timing[c["vid"]]["scene_start_ms"], "end_ms": timing[c["vid"]]["scene_end_ms"],
                                    "seg_start_s": f["start"], "seg_end_s": f["end"],
                                    "pieces": [{"text": p["text"], "start_ms": timing[c["vid"]]["scene_start_ms"] + int(p["offset_s"] * 1000),
                                                "end_ms": timing[c["vid"]]["scene_start_ms"] + int((p["offset_s"] + p["dur_s"]) * 1000)}
                                               for p in cue_info[c["vid"]]["pieces"]]})
    speech = sum(v["dur_s"] for v in cue_info.values())
    status = "BLOCKED_VOICE_QA" if failed else ("OVERRUN" if overruns else
                                                 ("WARN" if rep.get("status") == "warn" else "OK"))
    man = {"schema": VERSION, "film_id": fid, "created": time.strftime("%Y-%m-%dT%H:%M:%S"), "status": status,
           "plan_sha": hobj(plan), "settings": {**VOICE_SETTINGS, "asr": asr, "piece_gap_s": PIECE_GAP_S,
                                                "cue_lead_s": CUE_LEAD_S, "cue_tail_s": CUE_TAIL_S, "cue_gap_s": CUE_GAP_S},
           "gate": gate, "voice_qa_status": "PASS" if gate.get("status") == "PASS" else gate.get("status"),
           "voice_qa_note": "Điểm nghe của chủ dự án (≥ 8/10) mới làm cổng giọng PASS; QA máy VieNeu không thay thế.",
           "narrator_settings": {"voice": NARRATOR, **VOICE_SETTINGS, "asr": asr, "anchor": "planned_start",
                                 "time_stretch": False},
           "provenance": prov, "vieneu_qa_status": rep.get("status"), "failed_lines": failed,
           "overruns": overruns,
           "stats": {"cues": len(cues), "lines": len(lines), "speech_s": round(speech, 1),
                     "film_s": plan["total_ms"] / 1000.0, "speech_coverage": round(speech / (plan["total_ms"] / 1000.0), 3),
                     "narration_s": round(sum(cue_info[c["vid"]]["dur_s"] for c in cues if c["role"] == "narrator"), 1),
                     "slot_overruns_shifted": sum(1 for t in timing.values() if t["slot_over_s"] > 0)},
           "cues": {c["vid"]: {"seg_id": c["seg_id"], "speaker": c["speaker"], "cast_role": c.get("cast_role"),
                               "role": c["role"], "voice": c["voice"], "label": c["label"], "text": c["text"],
                               "plan_start_ms": c["plan_start_ms"], "plan_end_ms": c["plan_end_ms"],
                               **cue_info[c["vid"]], **timing[c["vid"]]} for c in cues},
           "cue_timing": cue_timing}
    jsave(voice_manifest_path(fid), man)
    log(f"· {fid}: giọng {status} — {len(cues)} cue, lời {speech / 60:.1f} phút / phim {plan['total_ms'] / 60000:.1f} phút"
        f" ({man['stats']['speech_coverage'] * 100:.0f}%), tràn đoạn: {len(overruns)}")
    if failed:
        raise BuildError(f"BLOCKED_VOICE_QA: {len(failed)} câu không qua QA VieNeu: {failed[:6]}", EXIT_QA)
    if overruns:
        raise BuildError(f"VOICE_OVERRUN: {len(overruns)} đoạn có lời dài hơn đoạn (không cắt lời): "
                         + "; ".join(f"{o['seg_id']} +{o['overrun_s']}s" for o in overruns[:5]), EXIT_OVERRUN)
    return man


# ======================================================================= RENDER
def renderer_spec(kind):
    env = os.environ.get("FILM_BUILD_RENDERERS")    # "film_scene=mod:func,battle=mod:func" (kiểm thử)
    if env:
        for part in env.split(","):
            k, v = part.split("=", 1)
            if k.strip() == kind:
                m, f = v.split(":")
                return m.strip(), f.strip()
    return RENDERERS[kind]


def load_renderer(kind):
    mod, fn = renderer_spec(kind)
    try:
        m = importlib.import_module(mod)
        f = getattr(m, fn)
    except (ImportError, AttributeError) as e:
        raise BuildError(f"BLOCKED_RENDERER: {mod}.{fn} chưa có ({e})", EXIT_BLOCKED_RENDERER)
    ver = getattr(m, "RENDERER_VERSION", None) or getattr(m, "__version__", None)
    if not ver and getattr(m, "__file__", None):
        ver = "sha:" + sha_file(m.__file__)[:16]
    params = inspect.signature(f).parameters
    names = None if any(p.kind == p.VAR_KEYWORD for p in params.values()) else set(params)
    return f, f"{mod}.{fn}", ver, names


def seg_task(plan, seg, vman):
    """mọi thứ worker cần để dựng một đoạn (chọn được, băm được)."""
    D = jcached(os.path.join(ROOT, seg["director_file"]))
    L = jcached(os.path.join(ROOT, seg["literary_file"])) if seg["literary_file"] else {"scenes": []}
    dscene = scene_by_id(D, seg["scene_id"])
    lscene = next((s for s in L.get("scenes", []) if s["id"] == seg["scene_id"]), None)
    ct = None
    timing_src = "none"
    if vman and seg["seg_id"] in vman.get("cue_timing", {}):
        ct, timing_src = vman["cue_timing"][seg["seg_id"]], "voice"
    elif any(c["seg_id"] == seg["seg_id"] for c in plan["cues"]):
        timing_src = "planned"
        ct = [{"vid": c["vid"], "speaker": c["speaker"], "cast_role": c.get("cast_role"), "role": c["role"],
               "voice": c["voice"], "text": c["text"], "start_ms": c["scene_start_ms"], "end_ms": c["scene_end_ms"],
               "seg_start_s": (c["plan_start_ms"] - seg["t0_ms"]) / 1000.0,
               "seg_end_s": (c["plan_end_ms"] - seg["t0_ms"]) / 1000.0, "pieces": None}
              for c in plan["cues"] if c["seg_id"] == seg["seg_id"]]
    return {"film_id": plan["film_id"], "seg": seg, "res": plan["res"], "fps": plan["fps"],
            "dscene": dscene, "lscene": lscene, "cue_timing": ct, "timing_source": timing_src,
            "film_plan_file": seg["director_file"]}


def seg_paths(fid, seg_id):
    d = film_dir(fid, "seg")
    return {"mp4": os.path.join(d, f"{seg_id}.mp4"), "done": os.path.join(d, f"{seg_id}.done.json"),
            "events": os.path.join(d, f"{seg_id}.events.json"), "tmpdir": os.path.join(d, ".tmp", f"{seg_id}.{os.getpid()}"),
            "log": os.path.join(d, f"{seg_id}.log")}


def task_hash(task, rver, names=None):
    """băm tham số dựng; mốc thoại chỉ tính khi bộ dựng nhận cue_timing (bộ dựng trận không nhận)."""
    t = dict(task)
    t.pop("film_plan_file", None)
    if task["seg"]["renderer"] == "battle" or (names is not None and "cue_timing" not in names):
        t.pop("cue_timing", None)
        t.pop("timing_source", None)
    obj = {"task": t, "renderer": rver, "v": VERSION}
    revs = asset_revisions(t)
    if revs:            # chỉ đoạn dùng tài sản đã sửa mới đổi băm (dựng lại đúng chỗ, không cả phim)
        obj["asset_rev"] = revs
    deep = deep_revisions(task, revs)
    if deep:            # nhân vật có trong dàn diễn đã phân giải (cảnh trận, tên gọi trong lời dẫn) mà mã không nằm trong tham số
        obj["deep_rev"] = deep
    life = life_version(task)
    if life:            # đời sống nền chỉ ở cảnh toàn lời dẫn: đổi LIFE_VERSION chỉ dựng lại các đoạn đó
        obj["life"] = life
    card = card_version(task)
    if card:            # thẻ tên cho nhịp 'Thẻ <tên>': chỉ cảnh có nhịp đó dựng lại
        obj["card"] = card
    ost = ost_version(task)
    if ost:             # chữ trên màn hình theo nhịp hình: chỉ cảnh có chữ (và khi chữ đổi) dựng lại
        obj["ost"] = ost
    march = march_version(task)
    if march:           # đạo quân hành tiến theo lời dẫn: chỉ 28 cảnh trận đó dựng lại
        obj["march"] = march
    crowd = crowd_version(task)
    if crowd:           # đám đông theo nhịp hình: chỉ các cảnh trận được thêm người dựng lại
        obj["crowd"] = crowd
    noboat = noboat_version(task)
    if noboat:          # trận gốc có thuyền nhưng bối cảnh cảnh không có nước: chỉ các cảnh đó dựng lại
        obj["noboat"] = noboat
    light = light_version(task)
    if light:           # chữ ánh sáng đọc lại (sáng dịu, sắp sáng; đêm cung điện bớt tối): chỉ các cảnh đó dựng lại
        obj["light"] = light
    camvar = camvar_version(task)
    if camvar:          # khung rộng không người có chuyển động máy mới: chỉ các đoạn có shot đó dựng lại
        obj["camvar"] = camvar
    ostdup = ostdup_version(task)
    if ostdup:          # nhãn góc cũ trùng lúc bảng chữ hiện: chỉ đoạn có chồng chữ dựng lại
        obj["ostdup"] = ostdup
    mapwin = mapwin_version(task)
    if mapwin:          # bản đồ trải nhiều nhịp chạy liền mạch: chỉ cảnh có cửa sổ bản đồ như vậy dựng lại
        obj["mapwin"] = mapwin
    water = water_version(task)
    if water:           # sông lúc hoàng hôn/đêm nay dò được dải nước (thuyền chèo, cò): chỉ các đoạn đó dựng lại
        obj["water"] = water
    figmin = figmin_version(task)
    if figmin:          # khung rộng/cao trên bãi thưa phóng cho người đủ lớn: chỉ cảnh trận có shot đó dựng lại
        obj["figmin"] = figmin
    tall = tallcast_version(task)
    if tall:            # khung cận cạnh người cưỡi ngựa/voi giữ đầu người cưỡi: chỉ cảnh trận có shot đó dựng lại
        obj["tall"] = tall
    mcast = mountcast_version(task)
    if mcast:           # tướng cưỡi ngựa trong cảnh trận thu về cỡ thật bên lính đứng: chỉ cảnh trận đó dựng lại
        obj["mountcast"] = mcast
    crun = closerun_version(task)
    if crun:            # chuỗi cận thoại dài chen khung hai người: chỉ cảnh trận đó dựng lại
        obj["closerun"] = crun
    tarmy = tallarmy_version(task)
    if tarmy:           # voi/kỵ binh/tướng ngựa trong khung cận, vừa, thấp giữ đầu: chỉ cảnh trận đó dựng lại
        obj["tallarmy"] = tarmy
    pword = propword_version(task)
    if pword:           # đạo cụ khung chèn so khớp nguyên từ ("thước" không còn là "thư"): chỉ cảnh đổi khung chèn
        obj["propword"] = pword
    mclone = milclone_version(task)
    if mclone:          # hai lính vô danh cùng quân phục nói: người thứ hai đeo cung, áo sẫm hơn
        obj["milclone"] = mclone
    lcam = lifecam_version(task)
    if lcam:            # cảnh lời dẫn: khung người sinh hoạt (lia theo người đi, người đứng), bỏ người bị mép cắt/chồng nhau
        obj["lifecam"] = lcam
    plife = palacelife_version(task)
    if plife:           # sân cung toàn lời dẫn: thêm văn quan đứng + người đi qua sân (chỉ phim chưa PASS)
        obj["palacelife"] = plife
    nlife = nightlife_version(task)
    if nlife:           # cảnh lời dẫn tối: khung người sinh hoạt thay khung phong cảnh không người (chỉ phim chưa PASS)
        obj["nightlife"] = nlife
    bclose = boatclose_version(task)
    if bclose:          # ven sông không người sinh hoạt: khung bám/cận thuyền thay khung sông rộng (chỉ phim chưa PASS)
        obj["boatclose"] = bclose
    wground = walkground_version(task)
    if wground:         # người sinh hoạt đi xa: giới hạn máy lia để không lơ lửng (chỉ phim chưa PASS)
        obj["walkground"] = wground
    hf = hatfit_version(task)
    if hf:
        obj["hatfit"] = hf
    if task["seg"]["renderer"] == "film_scene" and task.get("film_plan_file"):
        _fs = importlib.import_module("engine.film_scene")
        co = _fs.clothonce_tag(None, task.get("dscene"), task.get("lscene")) if hasattr(_fs, "clothonce_tag") else None
        if co:          # mô-típ tấm vải lặp: chỉ khung chèn lần đầu (P18)
            obj["clothonce"] = co
    wg = wallguard_version(task)
    if wg:              # mặt thành Ung Châu: hàng lính gác sau lỗ châu mai; bờ hào lúc vây là quân Lý (chỉ P17)
        obj["wallguard"] = wg
    f65 = fix65_version(task)
    if f65:             # "Hình … văn thư" thành khung chèn giấy; sân cung đêm có vai: khung người sinh hoạt (chỉ phim chưa PASS)
        obj["fix65"] = f65
    sfloor = seafloor_version(task)
    if sfloor:          # biển không bờ gần: dải bờ đá cho người đứng, thuyền/cò phía trên bờ (chỉ phim chưa PASS)
        obj["seafloor"] = sfloor
    oside = ostside_version(task)
    if oside:           # bảng chữ OST đè đầu người ở góc trái → sang góc phải (chỉ phim chưa PASS)
        obj["ostside"] = oside
    bmix = boatmix_version(task)
    if bmix:            # bờ sông có người ngồi thuyền: xen khung cận thuyền chiến (P47)
        obj["boatmix"] = bmix
    lfit = lampfit_version(task)
    if lfit:            # khung chèn đèn dầu: đo theo thân đèn, không theo quầng sáng (chỉ phim chưa PASS)
        obj["lampfit"] = lfit
    irun = insrun_version(task)
    if irun:            # hai cận đạo cụ liền nhau → shot sau thành khung người/bối cảnh (chỉ phim chưa PASS)
        obj["insrun"] = irun
    svar = shotvar_version(task)
    if svar:            # bố cục lặp lần thứ ba trong phim → đổi điểm nhìn/cỡ khung (chỉ phim chưa PASS)
        obj["shotvar"] = svar
    tspot = twospot_version(task)
    if tspot:           # khung đôi một vai diễn + người dân gần nhất (không còn người bị mép khung cắt nửa)
        obj["twospot"] = tspot
    scast = stagecast_version(task)
    if scast:           # cảnh chỉ lính/dân vô danh: khung đôi nhắm vào họ, mở đoạn bằng khung đôi (chỉ phim chưa PASS)
        obj["stagecast"] = scast
    rface = rigface_version(task)
    if rface:           # vai nói thoại vẽ bằng hình người chung (lính/dân): đầu nay có mặt, chỉ cảnh trận đó dựng lại
        obj["rigface"] = rface
    mfloor = mapfloor_version(task)
    if mfloor:          # sơ đồ hợp đồng mới: nền + tên vùng có ngay từ đầu, chỉ cảnh có sơ đồ đó dựng lại
        obj["mapfloor"] = mfloor
    qcear = qcear_version(task)
    if qcear:           # vai quần chúng QC01 (tai đặt lại sau đầu): chỉ cảnh có vai đó dựng lại
        obj["qcear"] = qcear
    letter = letter_version(task)
    if letter:          # giấy tờ ngoài trời trên chiếu, bức thư gấp: chỉ cảnh có khung chèn đó dựng lại
        obj["letter"] = letter
    banner = banner_version(task)
    if banner:          # cờ K10 trơn ở P09/P10 (chữ 吳 chỉ đúng từ Ngô Quyền): chỉ đoạn có người mặc K10 dựng lại
        obj["banner"] = banner
    paper = paper_version(task)
    if paper:           # tờ/mảnh giấy rời vẽ thành tờ giấy dó (không còn cuốn sổ): chỉ đoạn có khung chèn đó dựng lại
        obj["paper"] = paper
    basket = basket_version(task)
    if basket:          # khung chèn giỏ có việc tay: bàn tay kiểm nút buộc quai; chỉ đoạn có khung chèn đó dựng lại
        obj["basket"] = basket
    moon = moon_version(task)
    if moon:            # đêm ngoài trời không đèn nâng phơi sáng: chỉ các cảnh đó dựng lại
        obj["moon"] = moon
    cardsubj = cardsubj_version(task)
    if cardsubj:        # thẻ tên gọi đúng người trong khung (hoặc bỏ): chỉ đoạn có thẻ đổi dựng lại
        obj["cardsubj"] = cardsubj
    disarm = disarm_version(task)
    if disarm:          # cất vũ khí cầm tay trong nhà cho tài sản chưa có armed=: chỉ cảnh đó dựng lại
        obj["disarm"] = disarm
    inlift = inlift_version(task)
    if inlift:          # nội cảnh tối được nâng sáng (mức nâng trong thẻ): chỉ cảnh đó dựng lại
        obj["inlift"] = inlift
    sbank = seabank_version(task)
    if sbank:           # cảnh trận: người đi bộ đứng trên mặt biển → bờ gần/bờ xa; chỉ các cảnh đó dựng lại
        obj["seabank"] = sbank
    moat = moat_version(task)
    if moat:            # người đứng lùi sâu hiện trên mặt hào/sông vẽ sẵn → giữ chân trên bờ gần: chỉ cảnh đó dựng lại
        obj["moat"] = moat
    tflip = textflip_version(task)
    if tflip:           # chữ cờ/biển tài sản tự vẽ không lật gương khi quay trái: chỉ cảnh có các tài sản đó dựng lại
        obj["textflip"] = tflip
    bgrip = bowgrip_version(task)
    if bgrip:           # cung cầm trong tay (không còn lơ lửng trước người): chỉ cảnh có lính cầm cung dựng lại
        obj["bowgrip"] = bgrip
    ccut = castcut_version(task)
    if ccut:            # toàn cảnh trống người ở cảnh có vai diễn → dời máy cho người vào khung: chỉ đoạn đó dựng lại
        obj["castcut"] = ccut
    tlf = tlfirst_version(task)
    if tlf:             # niên biểu cảnh khác (preset đầu) → trục năm theo chữ nhịp: chỉ đoạn có nhịp đó dựng lại
        obj["tlfirst"] = tlf
    mount = mount_version(task)
    if mount:           # người cưỡi ngựa thu về cỡ thật / sinh vật không vẽ thế người: chỉ cảnh đó dựng lại
        obj["mount"] = mount
    boatcam = boatcam_version(task)
    if boatcam:         # khung lời dẫn sông trống người → máy bám thuyền có người chèo
        obj["boatcam"] = boatcam
    bank = bank_version(task)
    if bank:            # người sinh hoạt đứng trên bờ (không trên mặt nước), bỏ người bị cắt đầu/chân
        obj["bank"] = bank
    flagtext = flagtext_version(task)
    if flagtext:        # chữ trên cờ không lật gương khi người cầm cờ quay trái; chỉ cảnh có cờ có chữ dựng lại
        obj["flagtext"] = flagtext
    closevar = closevar_version(task)
    if closevar:        # trận: khung cận lặp cùng một người đổi xen cận chặt/cận rộng; chỉ các cảnh đó dựng lại
        obj["closevar"] = closevar
    lampdir = lampdir_version(task)
    if lampdir:         # trận đêm: ánh đuốc chiếu một phía người, không phủ cam đều thành tượng nâu
        obj["lampdir"] = lampdir
    day = day_version(task)
    if day:             # ngoại cảnh ban ngày có bóng mây trôi, 'cuối ngày' đọc thành chiều: chỉ các cảnh đó dựng lại
        obj["day"] = day
    return hobj(obj, 24)


def closerun_version(task):
    seg = task["seg"]
    if seg["renderer"] != "battle" or not seg.get("battle_id"):
        return None
    ba = importlib.import_module("engine.battle_adapter")
    if not hasattr(ba, "closerun_tag"):
        return None
    return ba.closerun_tag(seg["battle_id"], seg["scene_id"])


def tallarmy_version(task):
    seg = task["seg"]
    if seg["renderer"] != "battle" or not seg.get("battle_id"):
        return None
    ba = importlib.import_module("engine.battle_adapter")
    if not hasattr(ba, "tallarmy_tag"):
        return None
    return ba.tallarmy_tag(seg["battle_id"], seg["scene_id"])


def qcear_version(task):
    if task["seg"]["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "qcear_tag"):
        return None
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    return fs.qcear_tag(plan, task.get("dscene"), task.get("lscene"))


def propword_version(task):
    if task["seg"]["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "propword_tag"):
        return None
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    return fs.propword_tag(plan, task.get("dscene"), task.get("lscene"))


def milclone_version(task):
    if task["seg"]["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "milclone_tag"):
        return None
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    return fs.milclone_tag(plan, task.get("dscene"), task.get("lscene"))


def mapfloor_version(task):
    if task["seg"]["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "mapfloor_tag"):
        return None
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    return fs.mapfloor_tag(plan, task.get("dscene"), task.get("lscene"))


def letter_version(task):
    if task["seg"]["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "letter_tag"):
        return None
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    return fs.letter_tag(plan, task.get("dscene"), task.get("lscene"))


def banner_version(task):
    seg = task["seg"]
    if seg["renderer"] == "battle" and seg.get("battle_id"):
        ba = importlib.import_module("engine.battle_adapter")
        return ba.banner_tag(seg["battle_id"], seg["scene_id"]) if hasattr(ba, "banner_tag") else None
    if seg["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "banner_tag"):
        return None
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    return fs.banner_tag(plan, task.get("dscene"), task.get("lscene"))


def cardsubj_version(task):
    if task["seg"]["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "cardsubj_tag"):
        return None
    seg = task["seg"]
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    return fs.cardsubj_tag(plan, task.get("dscene"), task.get("lscene"), seg.get("plan_start_ms"), seg.get("plan_end_ms"))


def disarm_version(task):
    if task["seg"]["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "disarm_tag"):
        return None
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    return fs.disarm_tag(plan, task.get("dscene"), task.get("lscene"))


def inlift_version(task):
    if task["seg"]["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "inlift_tag"):
        return None
    seg = task["seg"]
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    return fs.inlift_tag(plan, task.get("dscene"), task.get("lscene"), seg.get("plan_start_ms"), seg.get("plan_end_ms"))


def bowgrip_version(task):
    if task["seg"]["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "bowgrip_tag"):
        return None
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    return fs.bowgrip_tag(plan, task.get("dscene"), task.get("lscene"))


def seabank_version(task):
    seg = task["seg"]
    if seg["renderer"] != "battle" or not seg.get("battle_id"):
        return None
    ba = importlib.import_module("engine.battle_adapter")
    return ba.seabank_tag(seg["battle_id"], seg["scene_id"]) if hasattr(ba, "seabank_tag") else None


def moat_version(task):
    if task["seg"]["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "moat_tag"):
        return None
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    return fs.moat_tag(plan, task.get("dscene"), task.get("lscene"))


def textflip_version(task):
    seg = task["seg"]
    if seg["renderer"] == "battle" and seg.get("battle_id"):
        ba = importlib.import_module("engine.battle_adapter")
        return ba.textflip_tag(seg["battle_id"], seg["scene_id"]) if hasattr(ba, "textflip_tag") else None
    if seg["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "textflip_tag"):
        return None
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    return fs.textflip_tag(plan, task.get("dscene"), task.get("lscene"))


def castcut_version(task):
    if task["seg"]["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "castcut_tag"):
        return None
    seg = task["seg"]
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    return fs.castcut_tag(plan, task.get("dscene"), task.get("lscene"), seg.get("plan_start_ms"), seg.get("plan_end_ms"))


def tlfirst_version(task):
    if task["seg"]["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "tlfirst_tag"):
        return None
    seg = task["seg"]
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    return fs.tlfirst_tag(plan, task.get("dscene"), task.get("lscene"), seg.get("plan_start_ms"), seg.get("plan_end_ms"))


def mount_version(task):
    if task["seg"]["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "mount_tag"):
        return None
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    return fs.mount_tag(plan, task.get("dscene"), task.get("lscene"))


def boatcam_version(task):
    if task["seg"]["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "boatcam_tag"):
        return None
    seg = task["seg"]
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    return fs.boatcam_tag(plan, task.get("dscene"), task.get("lscene"), seg.get("plan_start_ms"), seg.get("plan_end_ms"))


def bank_version(task):
    if task["seg"]["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "bank_tag"):
        return None
    seg = task["seg"]
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    return fs.bank_tag(plan, task.get("dscene"), task.get("lscene"), seg.get("plan_start_ms"), seg.get("plan_end_ms"))


def flagtext_version(task):
    seg = task["seg"]
    if seg["renderer"] == "battle" and seg.get("battle_id"):
        ba = importlib.import_module("engine.battle_adapter")
        return ba.flagtext_tag(seg["battle_id"], seg["scene_id"]) if hasattr(ba, "flagtext_tag") else None
    if seg["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "flagtext_tag"):
        return None
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    return fs.flagtext_tag(plan, task.get("dscene"), task.get("lscene"))


def closevar_version(task):
    seg = task["seg"]
    if seg["renderer"] != "battle" or not seg.get("battle_id"):
        return None
    ba = importlib.import_module("engine.battle_adapter")
    return ba.closevar_tag(seg["battle_id"], seg["scene_id"]) if hasattr(ba, "closevar_tag") else None


def lampdir_version(task):
    seg = task["seg"]
    if seg["renderer"] != "battle" or not seg.get("battle_id"):
        return None
    ba = importlib.import_module("engine.battle_adapter")
    return ba.lampdir_tag(seg["battle_id"], seg["scene_id"]) if hasattr(ba, "lampdir_tag") else None


def paper_version(task):
    if task["seg"]["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "paper_tag"):
        return None
    seg = task["seg"]
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    return fs.paper_tag(plan, task.get("dscene"), task.get("lscene"), seg.get("plan_start_ms"), seg.get("plan_end_ms"))


def basket_version(task):
    if task["seg"]["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "basket_tag"):
        return None
    seg = task["seg"]
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    return fs.basket_tag(plan, task.get("dscene"), task.get("lscene"), seg.get("plan_start_ms"), seg.get("plan_end_ms"))


def moon_version(task):
    if task["seg"]["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "moon_tag"):
        return None
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    return fs.moon_tag(plan, task.get("dscene"), task.get("lscene"))


def day_version(task):
    if task["seg"]["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "day_tag"):
        return None
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    return fs.day_tag(plan, task.get("dscene"), task.get("lscene"))


def tallcast_version(task):
    seg = task["seg"]
    if seg["renderer"] != "battle" or not seg.get("battle_id"):
        return None
    ba = importlib.import_module("engine.battle_adapter")
    if not hasattr(ba, "tallcast_tag"):
        return None
    return ba.tallcast_tag(seg["battle_id"], seg["scene_id"])


def mountcast_version(task):
    seg = task["seg"]
    if seg["renderer"] != "battle" or not seg.get("battle_id"):
        return None
    ba = importlib.import_module("engine.battle_adapter")
    if not hasattr(ba, "mountcast_tag"):
        return None
    return ba.mountcast_tag(seg["battle_id"], seg["scene_id"])


def figmin_version(task):
    seg = task["seg"]
    if seg["renderer"] != "battle" or not seg.get("battle_id"):
        return None
    ba = importlib.import_module("engine.battle_adapter")
    if not hasattr(ba, "figmin_tag"):
        return None
    return ba.figmin_tag(seg["battle_id"], seg["scene_id"])


def noboat_version(task):
    seg = task["seg"]
    if seg["renderer"] != "battle" or not seg.get("battle_id"):
        return None
    ba = importlib.import_module("engine.battle_adapter")
    if not hasattr(ba, "noboat_tag"):
        return None
    return ba.noboat_tag(seg["battle_id"], seg["scene_id"])


def light_version(task):
    if task["seg"]["renderer"] != "film_scene":
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "light_tag"):
        return None
    return fs.light_tag(task.get("lscene"), task.get("dscene"), task["seg"].get("setting"))


def camvar_version(task):
    if task["seg"]["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "camvar_tag"):
        return None
    seg = task["seg"]
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    return fs.camvar_tag(plan, task.get("dscene"), task.get("lscene"), seg.get("plan_start_ms"), seg.get("plan_end_ms"))


def shotvar_version(task):
    if task["seg"]["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "shotvar_tag"):
        return None
    seg = task["seg"]
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    return fs.shotvar_tag(plan, task.get("dscene"), task.get("lscene"), seg.get("plan_start_ms"), seg.get("plan_end_ms"))


def palacelife_version(task):
    if task["seg"]["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "palacelife_tag"):
        return None
    seg = task["seg"]
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    return fs.palacelife_tag(plan, task.get("dscene"), task.get("lscene"), seg.get("plan_start_ms"), seg.get("plan_end_ms"))


def nightlife_version(task):
    if task["seg"]["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "nightlife_tag"):
        return None
    seg = task["seg"]
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    return fs.nightlife_tag(plan, task.get("dscene"), task.get("lscene"), seg.get("plan_start_ms"), seg.get("plan_end_ms"))


def boatclose_version(task):
    if task["seg"]["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "boatclose_tag"):
        return None
    seg = task["seg"]
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    return fs.boatclose_tag(plan, task.get("dscene"), task.get("lscene"), seg.get("plan_start_ms"), seg.get("plan_end_ms"))


def walkground_version(task):
    if task["seg"]["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "walkground_tag"):
        return None
    seg = task["seg"]
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    return fs.walkground_tag(plan, task.get("dscene"), task.get("lscene"), seg.get("plan_start_ms"), seg.get("plan_end_ms"))


def fix65_version(task):
    if task["seg"]["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "fix65_tag"):
        return None
    seg = task["seg"]
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    return fs.fix65_tag(plan, task.get("dscene"), task.get("lscene"), seg.get("plan_start_ms"), seg.get("plan_end_ms"))


def hatfit_version(task):
    if task["seg"]["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "hatfit_tag"):
        return None
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    return fs.hatfit_tag(plan, task.get("dscene"), task.get("lscene"))


def wallguard_version(task):
    if task["seg"]["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "wallguard_tag"):
        return None
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    return fs.wallguard_tag(plan, task.get("dscene"), task.get("lscene"))


def seafloor_version(task):
    if task["seg"]["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "seafloor_tag"):
        return None
    seg = task["seg"]
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    return fs.seafloor_tag(plan, task.get("dscene"), task.get("lscene"), seg.get("plan_start_ms"), seg.get("plan_end_ms"))


def ostside_version(task):
    if task["seg"]["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "ostside_tag"):
        return None
    seg = task["seg"]
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    ct = None
    if task.get("timing_source") == "voice" and task.get("cue_timing"):
        ct = {c["vid"]: ({"start_ms": c["start_ms"], "end_ms": c["end_ms"], "pieces": c["pieces"]}
                         if c.get("pieces") else {"start_ms": c["start_ms"], "end_ms": c["end_ms"]})
              for c in task["cue_timing"]}
    return fs.ostside_tag(plan, task.get("dscene"), task.get("lscene"), seg.get("plan_start_ms"), seg.get("plan_end_ms"),
                          cue_timing=ct)


def boatmix_version(task):
    if task["seg"]["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "boatmix_tag"):
        return None
    seg = task["seg"]
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    return fs.boatmix_tag(plan, task.get("dscene"), task.get("lscene"), seg.get("plan_start_ms"), seg.get("plan_end_ms"))


def lampfit_version(task):
    if task["seg"]["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "lampfit_tag"):
        return None
    seg = task["seg"]
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    return fs.lampfit_tag(plan, task.get("dscene"), task.get("lscene"), seg.get("plan_start_ms"), seg.get("plan_end_ms"))


def insrun_version(task):
    if task["seg"]["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "insrun_tag"):
        return None
    seg = task["seg"]
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    return fs.insrun_tag(plan, task.get("dscene"), task.get("lscene"), seg.get("plan_start_ms"), seg.get("plan_end_ms"))


def lifecam_version(task):
    if task["seg"]["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "lifecam_tag"):
        return None
    seg = task["seg"]
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    return fs.lifecam_tag(plan, task.get("dscene"), task.get("lscene"), seg.get("plan_start_ms"), seg.get("plan_end_ms"))


def ostdup_version(task):
    if task["seg"]["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "ostdup_tag"):
        return None
    seg = task["seg"]
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    return fs.ostdup_tag(plan, task.get("dscene"), task.get("lscene"), seg.get("plan_start_ms"), seg.get("plan_end_ms"))


def mapwin_version(task):
    if task["seg"]["renderer"] != "film_scene":
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "mapwin_tag"):
        return None
    return fs.mapwin_tag(task.get("dscene"))


def water_version(task):
    if task["seg"]["renderer"] != "film_scene":
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "water_tag"):
        return None
    return fs.water_tag(task.get("lscene"), task.get("dscene"), task["seg"].get("setting"))


def ost_version(task):
    seg = task["seg"]
    if seg["renderer"] == "battle" and seg.get("battle_id"):
        ba = importlib.import_module("engine.battle_adapter")
        return ba.ost_tag(seg["battle_id"], seg["scene_id"]) if hasattr(ba, "ost_tag") else None
    if seg["renderer"] != "film_scene":
        return None
    fs = importlib.import_module("engine.film_scene")
    return fs.ost_tag(task.get("dscene")) if hasattr(fs, "ost_tag") else None


def stagecast_version(task):
    seg = task["seg"]
    if seg["renderer"] != "battle" or not seg.get("battle_id"):
        return None
    ba = importlib.import_module("engine.battle_adapter")
    if not hasattr(ba, "stagecast_tag"):
        return None
    return ba.stagecast_tag(seg["battle_id"], seg["scene_id"])


def twospot_version(task):
    seg = task["seg"]
    if seg["renderer"] != "battle" or not seg.get("battle_id"):
        return None
    ba = importlib.import_module("engine.battle_adapter")
    if not hasattr(ba, "twospot_tag"):
        return None
    return ba.twospot_tag(seg["battle_id"], seg["scene_id"])


def rigface_version(task):
    seg = task["seg"]
    if seg["renderer"] != "battle" or not seg.get("battle_id"):
        return None
    ba = importlib.import_module("engine.battle_adapter")
    if not hasattr(ba, "rigface_tag"):
        return None
    return ba.rigface_tag(seg["battle_id"], seg["scene_id"])


def crowd_version(task):
    seg = task["seg"]
    if seg["renderer"] != "battle" or not seg.get("battle_id"):
        return None
    ba = importlib.import_module("engine.battle_adapter")
    if not hasattr(ba, "crowd_tag"):
        return None
    return ba.crowd_tag(seg["battle_id"], seg["scene_id"])


def march_version(task):
    seg = task["seg"]
    if seg["renderer"] != "battle" or not seg.get("battle_id"):
        return None
    ba = importlib.import_module("engine.battle_adapter")
    if not hasattr(ba, "march_tag"):
        return None
    return ba.march_tag(seg["battle_id"], seg["scene_id"])


def card_version(task):
    if task["seg"]["renderer"] != "film_scene" or not task.get("film_plan_file"):
        return None
    fs = importlib.import_module("engine.film_scene")
    if not hasattr(fs, "card_scene"):
        return None
    plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
    nids = [a for a in (plan.get("asset_ids") or []) if re.match(r"^NV\d+$", a)]
    return fs.CARD_VERSION if fs.card_scene(task.get("dscene"), nids) else None


def life_version(task):
    if task["seg"]["renderer"] != "film_scene":
        return None
    fs = importlib.import_module("engine.film_scene")
    if hasattr(fs, "life_tag"):
        return fs.life_tag(task.get("lscene"), task.get("dscene"), task["seg"].get("setting"))
    if not hasattr(fs, "wants_life") or not fs.wants_life(task.get("lscene"), task.get("dscene")):
        return None
    return fs.LIFE_VERSION


ASSET_REV_FILE = os.path.join(ROOT, "engine", "assets", "revisions.json")
_ASSET_REV = None


def asset_revisions(task):
    """{mã tài sản: bản sửa} cho các mã có trong revisions.json và xuất hiện trong tham số dựng."""
    global _ASSET_REV
    if _ASSET_REV is None:
        try:
            with open(ASSET_REV_FILE, encoding="utf-8") as f:
                _ASSET_REV = {k: v for k, v in json.load(f).items() if not k.startswith("_")}
        except FileNotFoundError:
            _ASSET_REV = {}
    if not _ASSET_REV:
        return {}
    blob = json.dumps(task, sort_keys=True, ensure_ascii=False, default=str)
    return {k: v for k, v in sorted(_ASSET_REV.items()) if f'"{k}"' in blob}


def deep_revisions(task, plain=None):
    """{mã: bản sửa} cho các mã trong '_deep' của revisions.json mà cảnh dùng qua dàn diễn đã phân giải: cảnh trận
    (kịch bản engine: nhóm cast_NVxxx) và cảnh phim (diễn viên theo tên trong lời dẫn). Mã đã có trong tham số dựng
    (asset_rev) không tính lại."""
    try:
        with open(ASSET_REV_FILE, encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        return {}
    deep = [k for k in data.get("_deep", []) if k in data and k not in (plain or {})]
    if not deep:
        return {}
    seg = task["seg"]
    ids = set()
    try:
        if seg["renderer"] == "battle" and seg.get("battle_id"):
            ba = importlib.import_module("engine.battle_adapter")
            ids = ba.cast_asset_ids(seg["battle_id"], seg["scene_id"]) if hasattr(ba, "cast_asset_ids") else set()
        elif seg["renderer"] == "film_scene" and task.get("film_plan_file"):
            fs = importlib.import_module("engine.film_scene")
            if hasattr(fs, "cast_asset_ids"):
                plan = jcached(os.path.join(ROOT, task["film_plan_file"]))
                ids = fs.cast_asset_ids(plan, task.get("dscene"), task.get("lscene"))
    except Exception:
        ids = set()
    return {k: data[k] for k in sorted(deep) if k in ids}


def ffprobe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", p],
                       capture_output=True, text=True)
    if r.returncode:
        raise BuildError(f"ffprobe lỗi {p}: {r.stderr[-400:]}")
    return json.loads(r.stdout)


def decode_errors(p, extra=()):
    r = subprocess.run(["nice", "-n", "10", "ffmpeg", "-hide_banner", "-nostdin", "-v", "error", *extra, "-i", p,
                        "-f", "null", "-"], capture_output=True, text=True)
    errs = [x for x in r.stderr.splitlines() if x.strip()]
    if r.returncode:
        errs.append(f"ffmpeg mã {r.returncode}")
    return errs


def video_info(p):
    j = ffprobe(p)
    v = next((s for s in j["streams"] if s["codec_type"] == "video"), None)
    if not v:
        raise BuildError(f"{p}: không có luồng hình")
    num, den = (v.get("r_frame_rate") or "0/1").split("/")
    dur = float(v.get("duration") or j["format"].get("duration") or 0)
    return {"codec": v.get("codec_name"), "w": v.get("width"), "h": v.get("height"), "pix_fmt": v.get("pix_fmt"),
            "fps": float(num) / float(den or 1), "r_frame_rate": v.get("r_frame_rate"), "profile": v.get("profile"),
            "time_base": v.get("time_base"), "duration": dur, "nb_frames": int(v.get("nb_frames") or 0),
            "has_audio": any(s["codec_type"] == "audio" for s in j["streams"])}


def renderer_call(task, out, stills=None):
    """đổi tham số đoạn sang đúng hệ mốc của từng bộ dựng (đã đối chiếu mã engine/film_scene.py, engine/battle_adapter.py):
    - film_scene: start_ms/end_ms tuyệt đối trên phim; cue_timing {vid: {"start_ms","end_ms"}} tuyệt đối trên phim;
      stills = giây tính từ đầu khoảng dựng.
    - battle: start_ms/end_ms tính từ đầu CẢNH trận; stills = giây tính từ đầu cảnh trận;
      nhật ký sự kiện trả về đã đặt mốc 0 ở đầu khoảng dựng."""
    seg, ds = task["seg"], task["dscene"]
    kw = {"res": tuple(task["res"]), "fps": task["fps"]}
    if seg["renderer"] == "battle":
        base = int(ds["start_ms"])
        if seg["subrange"]:
            kw.update(start_ms=seg["plan_start_ms"] - base, end_ms=seg["plan_end_ms"] - base)
        if stills is not None:
            kw["stills"] = [round(x + (seg["plan_start_ms"] - base) / 1000.0, 3) for x in stills]
        kw["cinematic_v3"] = True
        return (seg["battle_id"], ds, task["lscene"], out), kw
    if seg["subrange"]:
        kw.update(start_ms=seg["plan_start_ms"], end_ms=seg["plan_end_ms"])
    if stills is not None:
        kw["stills"] = list(stills)
    if task["timing_source"] == "voice" and task["cue_timing"]:
        kw["cue_timing"] = {c["vid"]: ({"start_ms": c["start_ms"], "end_ms": c["end_ms"], "pieces": c["pieces"]}
                                       if c.get("pieces") else {"start_ms": c["start_ms"], "end_ms": c["end_ms"]})
                            for c in task["cue_timing"]}
    return (jcached(os.path.join(ROOT, task["film_plan_file"])), ds, task["lscene"], out), kw


def _render_worker(fid, task, force=False):
    """chạy trong tiến trình con: dựng một đoạn, kiểm, đánh dấu xong. Trả về dict kết quả."""
    be_nice()
    seg = task["seg"]
    P = seg_paths(fid, seg["seg_id"])
    func, rname, rver, names = load_renderer(seg["renderer"])
    h = task_hash(task, rver, names)
    if not force and _seg_done_ok(P, h):
        return {"seg_id": seg["seg_id"], "skipped": True, "hash": h}
    shutil.rmtree(P["tmpdir"], ignore_errors=True)
    os.makedirs(P["tmpdir"], exist_ok=True)
    tmp_mp4 = os.path.join(P["tmpdir"], f"{seg['seg_id']}.mp4")
    args, kw = renderer_call(task, tmp_mp4)
    t0 = time.time()
    if names is not None:
        kw = {k: v for k, v in kw.items() if k in names}
    res = func(*args, **kw) or {}
    secs = time.time() - t0
    if not os.path.exists(tmp_mp4):
        raise BuildError(f"{seg['seg_id']}: bộ dựng không ghi {tmp_mp4}")
    vi = video_info(tmp_mp4)
    want = seg["dur_ms"] / 1000.0
    tol = max(2.0 / task["fps"], 0.05)
    problems = []
    if abs(vi["duration"] - want) > tol:
        problems.append(f"dài {vi['duration']:.3f}s, cần {want:.3f}s (±{tol:.3f})")
    if (vi["w"], vi["h"]) != tuple(task["res"]):
        problems.append(f"khung {vi['w']}x{vi['h']} ≠ {task['res']}")
    if abs(vi["fps"] - task["fps"]) > 0.01:
        problems.append(f"fps {vi['fps']} ≠ {task['fps']}")
    errs = decode_errors(tmp_mp4)
    if errs:
        problems.append("giải mã lỗi: " + "; ".join(errs[:3]))
    if problems:
        raise BuildError(f"{seg['seg_id']}: bản dựng không đạt — " + " | ".join(problems))
    ev = res.get("event_log_path")
    ev_out = None
    if ev and os.path.exists(ev):
        shutil.copyfile(ev, P["events"])
        ev_out = rel(P["events"])
    if res.get("script_path") and os.path.exists(res["script_path"]):
        shutil.copyfile(res["script_path"], P["events"].replace(".events.json", ".script.json"))
    os.replace(tmp_mp4, P["mp4"])
    marker = {"seg_id": seg["seg_id"], "params_hash": h, "renderer": rname, "renderer_version": rver,
              "timing_source": task["timing_source"], "duration_s": vi["duration"], "frames": res.get("frames"),
              "size": os.path.getsize(P["mp4"]), "codec": vi["codec"], "warnings": res.get("warnings") or [],
              "shots_rendered": res.get("shots_rendered"), "event_log": ev_out, "render_seconds": round(secs, 1),
              "finished": time.strftime("%Y-%m-%dT%H:%M:%S")}
    jsave(P["done"], marker)
    shutil.rmtree(P["tmpdir"], ignore_errors=True)
    return {"seg_id": seg["seg_id"], "skipped": False, "hash": h, "seconds": round(secs, 1),
            "warnings": marker["warnings"]}


def _seg_done_ok(P, h):
    if not (os.path.exists(P["done"]) and os.path.exists(P["mp4"])):
        return False
    try:
        m = jload(P["done"])
    except (OSError, json.JSONDecodeError):
        return False
    return m.get("params_hash") == h and m.get("size") == os.path.getsize(P["mp4"])


def _render_entry(args):
    fid, task, force = args
    try:
        return _render_worker(fid, task, force)
    except BuildError as e:
        return {"seg_id": task["seg"]["seg_id"], "error": str(e), "code": e.code}
    except Exception as e:  # noqa: BLE001
        import traceback
        return {"seg_id": task["seg"]["seg_id"], "error": f"{type(e).__name__}: {e}",
                "trace": traceback.format_exc()[-2000:], "code": 1}


def select_segments(plan, only):
    segs = plan["segments"]
    if not only:
        return segs
    want = [x.strip() for x in only.split(",") if x.strip()]
    out = [s for s in segs if s["seg_id"] in want or s["scene_id"] in want or s.get("parent_scene") in want]
    if not out:
        raise BuildError(f"không có đoạn nào khớp {want}")
    return out


def load_vman(fid):
    p = voice_manifest_path(fid)
    return jload(p) if os.path.exists(p) else None


def cmd_render(fid, *, segments=None, jobs=1, force=False, stills=None, spec=None):
    plan = load_plan(fid, spec=spec)
    vman = load_vman(fid)
    if vman is None:
        log(f"! {fid}: chưa có voice_manifest — dựng theo mốc kế hoạch; sau khi chạy voice các đoạn có thoại sẽ dựng lại")
    elif vman.get("plan_sha") != hobj(plan):
        log(f"! {fid}: voice_manifest lập cho plan cũ — nên chạy lại voice")
    segs = select_segments(plan, segments)
    for kind in {s["renderer"] for s in segs}:
        load_renderer(kind)          # chặn sớm nếu bộ dựng chưa có
    if stills:
        return _render_stills(fid, plan, segs, vman, stills)
    tasks = [(fid, seg_task(plan, s, vman), force) for s in segs]
    results = []
    if jobs <= 1 or len(tasks) == 1:
        for t in tasks:
            r = _render_entry(t)
            _report_render(r)
            results.append(r)
    else:
        from concurrent.futures import ProcessPoolExecutor, as_completed
        with ProcessPoolExecutor(max_workers=jobs, max_tasks_per_child=1) as ex:
            futs = [ex.submit(_render_entry, t) for t in tasks]
            for f in as_completed(futs):
                r = f.result()
                _report_render(r)
                results.append(r)
    bad = [r for r in results if r.get("error")]
    st = {"film_id": fid, "finished": time.strftime("%Y-%m-%dT%H:%M:%S"), "results": results}
    jsave(film_dir(fid, "seg", "render_last.json"), st)
    if bad:
        code = EXIT_BLOCKED_RENDERER if all(r.get("code") == EXIT_BLOCKED_RENDERER for r in bad) else 1
        raise BuildError(f"{len(bad)}/{len(results)} đoạn lỗi: " + "; ".join(f"{r['seg_id']}: {r['error'][:160]}" for r in bad[:4]), code)
    return results


def _report_render(r):
    if r.get("error"):
        log(f"  ✗ {r['seg_id']}: {r['error'][:300]}")
        if r.get("trace"):
            log(r["trace"])
    elif r.get("skipped"):
        log(f"  = {r['seg_id']} (checkpoint)")
    else:
        log(f"  ✓ {r['seg_id']} {r.get('seconds')}s" + (f" ⚠ {len(r['warnings'])} cảnh báo" if r.get("warnings") else ""))


def _render_stills(fid, plan, segs, vman, stills):
    """xuất khung kiểm (không checkpoint): stills = giây tính từ đầu đoạn."""
    be_nice()
    secs = [float(x) for x in str(stills).split(",") if x.strip()]
    out = []
    for s in segs:
        task = seg_task(plan, s, vman)
        func, _, _, names = load_renderer(s["renderer"])
        d = film_dir(fid, "stills", s["seg_id"])
        os.makedirs(d, exist_ok=True)
        args, kw = renderer_call(task, d + os.sep, stills=secs)
        if names is not None:
            kw = {k: v for k, v in kw.items() if k in names}
        r = func(*args, **kw) or {}
        log(f"  ◦ {s['seg_id']}: khung kiểm → {rel(d)} {r.get('warnings') or ''}")
        out.append({"seg_id": s["seg_id"], "dir": rel(d), "result": r})
    return out


# ======================================================================= MIX
def _expected_seg_hash(fid, plan, seg, vman):
    task = seg_task(plan, seg, vman)
    _, _, rver, names = load_renderer(seg["renderer"])
    return task_hash(task, rver, names)


def seg_audio_inputs(plan, seg, vman, marker):
    D = jcached(os.path.join(ROOT, seg["director_file"]))
    L = jcached(os.path.join(ROOT, seg["literary_file"])) if seg["literary_file"] else {"scenes": []}
    ds = scene_by_id(D, seg["scene_id"])
    ls = next((s for s in L.get("scenes", []) if s["id"] == seg["scene_id"]), None) or {}
    direction = ls.get("audio_direction") or ds.get("source_audio") or ""
    cues = []
    for c in (vman or {}).get("cue_timing", {}).get(seg["seg_id"], []):
        info = vman["cues"][c["vid"]]
        cues.append({"vid": c["vid"], "role": c["role"], "seg_start_s": c["seg_start_s"],
                     "wav": os.path.join(ROOT, info["wav"]), "sha256": info["sha256"],
                     "pan": 0.0 if c["role"] == "narrator" else (-0.18 if int(hobj(c["speaker"], 4), 16) % 2 else 0.18)})
    ev = os.path.join(ROOT, marker["event_log"]) if marker.get("event_log") else None
    return {"direction": direction, "preset": seg.get("preset", ""), "battle": seg["renderer"] == "battle",
            "cues": cues, "event_log": ev, "event_sha": sha_file(ev) if ev and os.path.exists(ev) else None,
            "seed": int(hobj(seg["seg_id"], 8), 16)}


def _mix_seg_entry(args):
    fid, seg, inp, first, last = args
    be_nice()
    try:
        import film_audio as FA
        adir = film_dir(fid, "audio", "seg")
        h = hobj({"inp": {k: v for k, v in inp.items() if k != "event_log"}, "seg": seg, "first": first, "last": last,
                  "v": FA.AUDIO_VERSION})
        wav = os.path.join(adir, f"{seg['seg_id']}.wav")
        vq = os.path.join(adir, f"{seg['seg_id']}.voice.wav")
        mk = os.path.join(adir, f"{seg['seg_id']}.json")
        if os.path.exists(mk) and os.path.exists(wav) and os.path.exists(vq) and jload(mk).get("hash") == h:
            m = jload(mk)
            return {"seg_id": seg["seg_id"], "skipped": True, **m}
        spec = FA.ambience_spec(inp["direction"], inp["preset"], inp["battle"])
        log_ = None
        if inp["event_log"] and os.path.exists(inp["event_log"]):
            log_ = FA.load_event_log(inp["event_log"], seg["dur_ms"] / 1000.0, seg["plan_start_ms"] / 1000.0)
        r = FA.mix_segment(seg, inp["cues"], {c["vid"]: c["wav"] for c in inp["cues"]}, spec, wav + ".tmp.wav",
                           vq + ".tmp.wav", event_log=log_, seed=inp["seed"], first=first, last=last)
        os.replace(wav + ".tmp.wav", wav)
        os.replace(vq + ".tmp.wav", vq)
        m = {"hash": h, "samples": r["samples"], "tail": r["tail"], "peak": r["peak"], "spec": spec,
             "speech_rms_db": r["speech_rms_db"], "beds_rms_db": r["beds_rms_db"], "cues": r["cues"]}
        jsave(mk, m)
        return {"seg_id": seg["seg_id"], "skipped": False, **m}
    except Exception as e:  # noqa: BLE001
        import traceback
        return {"seg_id": seg["seg_id"], "error": f"{type(e).__name__}: {e}", "trace": traceback.format_exc()[-1500:]}


# chữ viết theo cách đọc cho TTS → chữ hiển thị trên phụ đề (lời đọc giữ nguyên)
SUB_DISPLAY = (("Sử Việt hai đê", "Sử Việt 2D"), ("sử Việt hai đê", "sử Việt 2D"))


def sub_display(text):
    from vi_numerals import subs_numerals    # niên đại bằng chữ → chữ số
    text = subs_numerals(text)
    for a, b in SUB_DISPLAY:
        text = text.replace(a, b)
    return text


def srt_from_manifest(vman):
    timed = []
    for vid, c in vman["cues"].items():
        timed.append({"pieces": [{"text": sub_display(p["text"]), "start": c["start_s"] + p["offset_s"],
                                  "end": c["start_s"] + p["offset_s"] + p["dur_s"]} for p in c["pieces"]]})
    return FS.build_srt(timed)


def concat_video(fid, plan, out_mp4):
    segs = plan["segments"]
    paths = [seg_paths(fid, s["seg_id"])["mp4"] for s in segs]
    infos = [video_info(p) for p in paths]
    keys = {(i["codec"], i["w"], i["h"], i["pix_fmt"], i["r_frame_rate"], i["time_base"], i["profile"]) for i in infos}
    lst = out_mp4 + ".txt"
    with open(lst, "w", encoding="utf-8") as f:
        for p in paths:
            f.write("file '" + p.replace("'", "'\\''") + "'\n")
    copy = len(keys) == 1 and infos[0]["codec"] == "h264"
    cmd = ["nice", "-n", "10", "ffmpeg", "-hide_banner", "-nostdin", "-y", "-loglevel", "error",
           "-f", "concat", "-safe", "0", "-i", lst, "-map", "0:v:0"]
    if copy:
        cmd += ["-c", "copy"]
    else:
        cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-r", str(plan["fps"])]
    cmd += [out_mp4]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise BuildError(f"nối hình lỗi: {r.stderr[-800:]}")
    os.remove(lst)
    return {"stream_copy": copy, "segments": len(paths), "duration": video_info(out_mp4)["duration"]}


def cmd_fresh(fid):
    """MP4 hiện có có còn đúng với mã dựng hiện hành không: mọi đoạn có checkpoint khớp băm hiện tại
    (bộ dựng, tài sản, lời) và MP4 mới hơn mọi checkpoint. Trả (ok, [lý do])."""
    mp4 = os.path.join(film_dir(fid), f"{fid}.mp4")
    if not os.path.exists(mp4):
        return False, ["chưa có MP4"]
    plan = load_plan(fid, rebuild=False)
    vman = load_vman(fid)
    if vman is None or vman.get("plan_sha") != hobj(plan):
        return False, ["voice_manifest không khớp plan"]
    stale, newer = [], []
    t_mp4 = os.path.getmtime(mp4)
    for s in plan["segments"]:
        P = seg_paths(fid, s["seg_id"])
        if not _seg_done_ok(P, _expected_seg_hash(fid, plan, s, vman)):
            stale.append(s["seg_id"])
        elif os.path.getmtime(P["done"]) > t_mp4 + 1:
            newer.append(s["seg_id"])
    why = ([f"{len(stale)} đoạn cũ so với mã dựng hiện hành: {stale[:4]}"] if stale else []) + \
          ([f"{len(newer)} đoạn dựng sau MP4: {newer[:4]}"] if newer else [])
    srt_p = os.path.join(film_dir(fid), f"{fid}.srt")
    if not os.path.exists(srt_p) or read_text(srt_p) != FS.to_srt(srt_from_manifest(vman)):
        why.append("phụ đề khác bản sinh từ mã hiện hành (chạy lại mix)")
    return not why, why


def cmd_mix(fid, *, jobs=1, allow_pending_gate=False, spec=None):
    import film_audio as FA
    plan = load_plan(fid, rebuild=False, spec=spec)
    gate = require_gate(fid, allow_pending_gate)
    vman = load_vman(fid)
    if vman is None:
        raise BuildError(f"BLOCKED_VOICE: {fid} chưa có voice_manifest (chạy voice trước)", EXIT_BLOCKED_VOICE)
    if vman.get("plan_sha") != hobj(plan):
        raise BuildError(f"{fid}: voice_manifest không khớp plan hiện tại — chạy lại voice", EXIT_PLAN)
    if vman.get("status") in ("BLOCKED_VOICE_QA",):
        raise BuildError(f"{fid}: giọng chưa qua QA VieNeu ({vman['failed_lines'][:5]})", EXIT_QA)
    if vman.get("overruns"):
        raise BuildError(f"{fid}: còn {len(vman['overruns'])} đoạn tràn lời — sửa kịch bản/thời lượng trước khi mix",
                         EXIT_OVERRUN)
    # mọi đoạn phải dựng xong với đúng tham số hiện hành
    markers, stale = {}, []
    for s in plan["segments"]:
        P = seg_paths(fid, s["seg_id"])
        h = _expected_seg_hash(fid, plan, s, vman)
        if not _seg_done_ok(P, h):
            stale.append(s["seg_id"])
        else:
            markers[s["seg_id"]] = jload(P["done"])
    if stale:
        raise BuildError(f"{fid}: {len(stale)} đoạn chưa dựng/đã cũ: {stale[:6]} — chạy render", EXIT_QA)
    fdir = film_dir(fid)
    wdir = film_dir(fid, "audio")
    os.makedirs(wdir, exist_ok=True)
    t0 = time.time()
    log(f"· {fid}: nối hình {len(plan['segments'])} đoạn")
    vid_tmp = os.path.join(wdir, "video_only.mp4")
    vinfo = concat_video(fid, plan, vid_tmp)
    log(f"· {fid}: trộn tiếng theo đoạn (jobs={jobs})")
    segs = plan["segments"]
    tasks = [(fid, s, seg_audio_inputs(plan, s, vman, markers[s["seg_id"]]), i == 0, i == len(segs) - 1)
             for i, s in enumerate(segs)]
    res = {}
    if jobs <= 1:
        for t in tasks:
            r = _mix_seg_entry(t)
            res[r["seg_id"]] = r
    else:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(max_workers=jobs, max_tasks_per_child=4) as ex:
            for r in ex.map(_mix_seg_entry, tasks):
                res[r["seg_id"]] = r
    bad = [r for r in res.values() if r.get("error")]
    if bad:
        for r in bad:
            log(r.get("trace", ""))
        raise BuildError("trộn đoạn lỗi: " + "; ".join(f"{r['seg_id']}: {r['error']}" for r in bad[:3]))
    adir = film_dir(fid, "audio", "seg")
    seg_w = [(os.path.join(adir, f"{s['seg_id']}.wav"), res[s["seg_id"]]["samples"]) for s in segs]
    seg_v = [os.path.join(adir, f"{s['seg_id']}.voice.wav") for s in segs]
    premix = os.path.join(wdir, "premix.wav")
    voice_qa = os.path.join(wdir, "voice_qa.wav")
    n = FA.assemble(seg_w, seg_v, premix, voice_qa)
    want_n = sum(round(s["dur_ms"] / 1000.0 * FA.SR) for s in segs)
    if n != want_n:
        raise BuildError(f"tiếng dài {n} mẫu ≠ {want_n}")
    log(f"· {fid}: master −14 LUFS / ≤ −1,5 dBTP")
    m4a, mst = FA.master(premix, wdir, log=log)
    out_mp4 = os.path.join(fdir, f"{fid}.mp4")
    tmp_mp4 = out_mp4 + ".tmp.mp4"
    title = f"{fid} – {plan.get('title', '')}".strip(" –")
    r = subprocess.run(["nice", "-n", "10", "ffmpeg", "-hide_banner", "-nostdin", "-y", "-loglevel", "error",
                        "-i", vid_tmp, "-i", m4a, "-map", "0:v:0", "-map", "1:a:0", "-c", "copy",
                        "-movflags", "+faststart", "-metadata", f"title={title}", "-metadata", f"comment={AI_LABEL}",
                        "-metadata", "language=vie", "-metadata:s:a:0", "language=vie", tmp_mp4],
                       capture_output=True, text=True)
    if r.returncode:
        raise BuildError(f"ghép hình + tiếng lỗi: {r.stderr[-800:]}")
    os.replace(tmp_mp4, out_mp4)
    blocks = srt_from_manifest(vman)
    srt_p = os.path.join(fdir, f"{fid}.srt")
    with open(srt_p, "w", encoding="utf-8") as f:
        f.write(FS.to_srt(blocks))
    chk = FS.check_srt(FS.parse_srt(read_text(srt_p)))
    for p in (vid_tmp, premix):
        if os.path.exists(p):
            os.remove(p)
    mix = {"schema": VERSION, "film_id": fid, "finished": time.strftime("%Y-%m-%dT%H:%M:%S"),
           "seconds": round(time.time() - t0, 1), "mp4": rel(out_mp4), "srt": rel(srt_p), "gate": gate,
           "video": vinfo, "master": mst, "srt_check": {"errors": chk["errors"][:20], "warnings": len(chk["warnings"]),
                                                       "stats": chk["stats"]},
           "segments": {k: {kk: v.get(kk) for kk in ("skipped", "peak", "speech_rms_db", "beds_rms_db", "spec")}
                        for k, v in res.items()},
           "voice_manifest_sha": sha_file(voice_manifest_path(fid)), "plan_sha": hobj(plan)}
    jsave(film_dir(fid, "mix.json"), mix)
    log(f"· {fid}: xong {rel(out_mp4)} ({vinfo['duration'] / 60:.2f} phút), {rel(srt_p)} ({len(blocks)} khối)")
    return mix


# ======================================================================= QA
def ebur128(p):
    import film_audio as FA
    return FA.ebur128(p)


def speech_mask(voice_wav, hop=0.05, thr_db=-45.0):
    import numpy as np
    import soundfile as sf
    y, sr = sf.read(voice_wav, dtype="float32")
    k = int(hop * sr)
    m = len(y) // k
    fr = np.sqrt(np.mean(y[: m * k].reshape(m, k) ** 2, axis=1) + 1e-12)
    return 20 * np.log10(fr) > thr_db, hop


def srt_vs_speech(blocks, mask, hop):
    import numpy as np
    sub = np.zeros_like(mask)
    for b in blocks:
        a, e = int(b["start"] / hop), int(np.ceil(b["end"] / hop))
        sub[a:e] = True
    sp = mask.sum()
    cover = float((mask & sub).sum() / sp) if sp else 1.0
    on = float((mask & sub).sum() / sub.sum()) if sub.sum() else 0.0
    first_speech = float(np.argmax(mask) * hop) if mask.any() else None
    return {"speech_covered": round(cover, 3), "subs_on_speech": round(on, 3), "speech_s": round(sp * hop, 1),
            "subs_s": round(float(sub.sum() * hop), 1), "first_speech_s": first_speech,
            "first_sub_s": blocks[0]["start"] if blocks else None}


def grab(mp4, t, out, scale=None, srt=None):
    vf = []
    if srt:
        esc = srt.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")
        vf.append(f"subtitles='{esc}':force_style='FontName=DejaVu Sans,FontSize=20,Outline=1,MarginV=18'")
    if scale:
        vf.append(f"scale={scale}")
    cmd = ["ffmpeg", "-hide_banner", "-nostdin", "-y", "-loglevel", "error", "-ss", f"{max(0.0, t):.3f}"]
    if srt:
        cmd += ["-copyts"]
    cmd += ["-i", mp4, "-frames:v", "1", "-q:v", "3"] + (["-vf", ",".join(vf)] if vf else []) + [out]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode == 0 and os.path.exists(out)


def contact_sheet(imgs, out, cols=5):
    if not imgs:
        return None
    lst = out + ".txt"
    with open(lst, "w", encoding="utf-8") as f:
        for p in imgs:
            f.write("file '" + p.replace("'", "'\\''") + "'\nduration 1\n")
    rows = (len(imgs) + cols - 1) // cols
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
                        "-i", lst, "-vf", f"scale=320:180,tile={cols}x{rows}:padding=4:margin=4", "-frames:v", "1",
                        "-q:v", "3", out], capture_output=True, text=True)
    os.remove(lst)
    return out if r.returncode == 0 else None


def qa_status_of(fid, auto_ok, gate, review):
    if not auto_ok:
        return "FAIL_AUTO"
    if fid != PILOT_ID and gate.get("status") != "PASS":
        return "BLOCKED_VOICE_GATE"
    if fid == PILOT_ID and gate.get("status") != "PASS":     # pilot được dựng nhưng giọng chưa có điểm nghe
        return f"AUTO_PASS_VOICE_{gate.get('status', 'UNKNOWN')}"
    if review and review.get("stale"):
        return "AUTO_PASS_PENDING_REVIEW"
    if review and review.get("pass"):
        return "PASS"
    if review and not review.get("pass"):
        return "FAIL_REVIEW"
    return "AUTO_PASS_PENDING_REVIEW"


def cmd_qa(fid, *, phone_video=False, frames=True):
    plan = load_plan(fid, rebuild=False)
    fdir = film_dir(fid)
    mp4 = os.path.join(fdir, f"{fid}.mp4")
    srt = os.path.join(fdir, f"{fid}.srt")
    qdir = film_dir(fid, "qa")
    if os.path.isdir(qdir):
        for sub in ("frames", "phone", "phone_subs"):
            shutil.rmtree(os.path.join(qdir, sub), ignore_errors=True)
    os.makedirs(qdir, exist_ok=True)
    checks, fails = {}, []

    def ck(name, ok, **info):
        checks[name] = {"ok": bool(ok), **info}
        if not ok:
            fails.append(name)
    if not os.path.exists(mp4) or not os.path.exists(srt):
        ck("files", False, mp4=os.path.exists(mp4), srt=os.path.exists(srt))
        return _write_qa(fid, plan, checks, fails, None)
    ck("files", True, mp4=rel(mp4), srt=rel(srt), mp4_bytes=os.path.getsize(mp4))
    j = ffprobe(mp4)
    dur = float(j["format"]["duration"])
    want = plan["matrix_minutes"] * 60.0 if fid != PILOT_ID else plan["total_ms"] / 1000.0
    ck("duration", abs(dur - want) <= QA_DUR_TOL_S, mp4_s=round(dur, 3), matrix_s=want, delta_s=round(dur - want, 3),
       tol_s=QA_DUR_TOL_S)
    vs = [s for s in j["streams"] if s["codec_type"] == "video"]
    as_ = [s for s in j["streams"] if s["codec_type"] == "audio"]
    ck("video_stream", len(vs) == 1 and vs[0].get("codec_name") == "h264",
       codec=vs[0].get("codec_name") if vs else None, size=f"{vs[0].get('width')}x{vs[0].get('height')}" if vs else None,
       fps=vs[0].get("r_frame_rate") if vs else None)
    ck("audio_stream", len(as_) == 1 and as_[0].get("codec_name") == "aac" and int(as_[0].get("sample_rate", 0)) == 48000
       and int(as_[0].get("channels", 0)) == 2,
       codec=as_[0].get("codec_name") if as_ else None, sr=as_[0].get("sample_rate") if as_ else None,
       channels=as_[0].get("channels") if as_ else None)
    tags = {k.lower(): v for k, v in (j["format"].get("tags") or {}).items()}
    ck("ai_voice_label", AI_LABEL in (tags.get("comment") or ""), comment=tags.get("comment"))
    with open(mp4, "rb") as f:
        head = f.read(1 << 16)
    moov, mdat = head.find(b"moov"), head.find(b"mdat")
    ck("faststart", moov >= 0 and (mdat < 0 or moov < mdat))
    log(f"· {fid}: giải mã toàn bộ")
    errs = decode_errors(mp4)
    ck("decode", not errs, errors=errs[:10])
    lu = ebur128(mp4)
    ck("loudness", lu["I"] is not None and abs(lu["I"] - QA_LUFS) <= QA_LUFS_TOL, I_lufs=lu["I"], LRA=lu["LRA"],
       target=QA_LUFS, tol=QA_LUFS_TOL)
    ck("true_peak", lu["TP"] is not None and lu["TP"] <= QA_TP_MAX, TP_dbtp=lu["TP"], max=QA_TP_MAX)
    # phụ đề
    try:
        blocks = FS.parse_srt(read_text(srt))
        sc = FS.check_srt(blocks)
        ck("srt_format", not sc["errors"], errors=sc["errors"][:15], warnings=len(sc["warnings"]), **sc["stats"])
        ck("srt_in_film", bool(blocks) and blocks[-1]["end"] <= dur + 0.05, last_end=blocks[-1]["end"] if blocks else None)
        vq = film_dir(fid, "audio", "voice_qa.wav")
        if os.path.exists(vq):
            mask, hop = speech_mask(vq)
            sv = srt_vs_speech(blocks, mask, hop)
            ck("srt_sync", sv["speech_covered"] >= QA_SRT_SPEECH_COVER and sv["subs_on_speech"] >= QA_SRT_ON_SPEECH, **sv,
               need_cover=QA_SRT_SPEECH_COVER, need_on=QA_SRT_ON_SPEECH)
        else:
            ck("srt_sync", False, error="thiếu audio/voice_qa.wav (chạy lại mix)")
    except ValueError as e:
        ck("srt_format", False, error=str(e))
        blocks = []
    # khung hình kiểm
    shots = []
    if frames:
        fr_d, ph_d, ps_d = (os.path.join(qdir, x) for x in ("frames", "phone", "phone_subs"))
        for d in (fr_d, ph_d, ps_d):
            os.makedirs(d, exist_ok=True)
        pts = [("start", 0.5), ("middle", dur / 2), ("end", max(0.0, dur - 0.6))]
        for s in plan["segments"][1:]:
            tb = s["t0_ms"] / 1000.0
            pts += [(f"cut_{s['seg_id']}_a", tb - 0.5), (f"cut_{s['seg_id']}_b", tb + 0.5)]
        for name, t in pts:
            fn = f"{t:09.3f}_{re.sub(r'[^A-Za-z0-9_-]+', '_', name)}.jpg"
            okf = grab(mp4, t, os.path.join(fr_d, fn))
            okp = grab(mp4, t, os.path.join(ph_d, fn), scale="640:360")
            shots.append({"name": name, "t": round(t, 3), "frame": rel(os.path.join(fr_d, fn)) if okf else None,
                          "phone": rel(os.path.join(ph_d, fn)) if okp else None})
        sub_pts = []
        if blocks:
            idx = sorted({int(i * (len(blocks) - 1) / 7) for i in range(8)})
            for i in idx:
                b = blocks[i]
                t = (b["start"] + b["end"]) / 2
                fn = f"{t:09.3f}_srt{b['index']:04d}.jpg"
                if grab(mp4, t, os.path.join(ps_d, fn), scale="640:360", srt=srt):
                    sub_pts.append({"t": round(t, 3), "block": b["index"], "lines": b["lines"], "img": rel(os.path.join(ps_d, fn))})
        sheet = contact_sheet([os.path.join(ROOT, s["phone"]) for s in shots if s["phone"]], os.path.join(qdir, "contact_cuts.jpg"))
        sheet2 = contact_sheet([os.path.join(ROOT, s["img"]) for s in sub_pts], os.path.join(qdir, "contact_subs.jpg"), cols=4)
        ck("frames", sum(1 for s in shots if s["frame"]) == len(shots), count=len(shots),
           contact_sheet=rel(sheet) if sheet else None, subs_sheet=rel(sheet2) if sheet2 else None, subs=sub_pts)
    if phone_video:
        pv = os.path.join(qdir, f"{fid}_360p_subs.mp4")
        esc = srt.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")
        r = subprocess.run(["nice", "-n", "10", "ffmpeg", "-hide_banner", "-nostdin", "-y", "-loglevel", "error", "-i", mp4,
                            "-vf", f"scale=640:360,subtitles='{esc}':force_style='FontName=DejaVu Sans,FontSize=20,Outline=1'",
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", "28", "-c:a", "aac", "-b:a", "96k",
                            "-movflags", "+faststart", pv], capture_output=True, text=True)
        checks["phone_video"] = {"ok": r.returncode == 0, "path": rel(pv) if r.returncode == 0 else None,
                                 "error": r.stderr[-300:] if r.returncode else None}
    checks["shots"] = shots
    return _write_qa(fid, plan, checks, fails, dur)


def _write_qa(fid, plan, checks, fails, dur):
    gate = voice_gate()
    rp = film_dir(fid, "review.json")
    review = jload(rp) if os.path.exists(rp) else None
    mp4 = os.path.join(film_dir(fid), f"{fid}.mp4")
    if review and review.get("mp4_sha256") and dur and os.path.exists(mp4) \
            and review["mp4_sha256"] != sha_file(mp4):
        # 22/12: lượt duyệt của bản MP4 trước không tính cho bản dựng lại (P08 dựng lại 02:06 hiện PASS theo duyệt 16:45)
        review = dict(review, stale=True, pass_old=review.get("pass"), **{"pass": None})
    status = qa_status_of(fid, not fails, gate, review)
    qa = {"schema": VERSION, "film_id": fid, "checked": time.strftime("%Y-%m-%dT%H:%M:%S"), "qa_status": status,
          "auto_ok": not fails, "failed_checks": fails, "matrix_minutes": plan["matrix_minutes"],
          "mp4_minutes": round(dur / 60.0, 3) if dur else None, "gate": gate,
          "voice_qa": "PASS" if gate.get("status") == "PASS" else gate.get("status"), "review": review,
          "thresholds": {"duration_tol_s": QA_DUR_TOL_S, "lufs": QA_LUFS, "lufs_tol": QA_LUFS_TOL, "tp_max": QA_TP_MAX,
                         "srt_speech_cover": QA_SRT_SPEECH_COVER, "srt_on_speech": QA_SRT_ON_SPEECH,
                         "review_min": QA_REVIEW_MIN},
          "checks": checks,
          "note": "Tự động không thay cho xem/nghe: chỉ đạt PASS khi có review.json (camera, ánh sáng, giọng, âm thanh ≥ 8/10)."}
    jsave(film_dir(fid, "qa.json"), qa)
    if fid != PILOT_ID:
        update_manifest(fid, round(dur / 60.0, 2) if dur else "", rel(mp4) if dur else "", status)
    log(f"· {fid}: QA {status}" + (f" — lỗi: {', '.join(fails)}" if fails else ""))
    return qa


def manifest_csv():
    return os.environ.get("FILM_BUILD_MANIFEST") or os.path.join(ROOT, "docs", "production", "MANIFEST.csv")


def update_manifest(fid, mp4_minutes, export_path, qa_status):
    """chỉ sửa cột mp4_minutes, export_path, qa_status của hàng fid (thêm cột/hàng nếu thiếu)."""
    p = manifest_csv()
    os.makedirs(os.path.dirname(p), exist_ok=True)
    import fcntl
    with open(p + ".lock", "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        rows, header, bom = [], [], False
        if os.path.exists(p):
            with open(p, "rb") as f:
                raw = f.read()
            bom = raw.startswith(b"\xef\xbb\xbf")
            txt = raw.decode("utf-8-sig")
            import io
            rd = list(csv.reader(io.StringIO(txt, newline="")))
            if rd:
                header, rows = rd[0], rd[1:]
        if not header:
            header = ["film_id"]
            bom = True
        key = "film_id" if "film_id" in header else ("id" if "id" in header else header[0])
        for col in ("mp4_minutes", "export_path", "qa_status"):
            if col not in header:
                header.append(col)
                for r in rows:
                    r.append("")
        ki = header.index(key)
        row = next((r for r in rows if len(r) > ki and r[ki] == fid), None)
        if row is None:
            row = [""] * len(header)
            row[ki] = fid
            rows.append(row)
        while len(row) < len(header):
            row.append("")
        for col, val in (("mp4_minutes", mp4_minutes), ("export_path", export_path), ("qa_status", qa_status)):
            row[header.index(col)] = str(val)
        tmp = p + ".tmp"
        with open(tmp, "w", encoding="utf-8-sig" if bom else "utf-8", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(header)
            w.writerows(rows)
        os.replace(tmp, p)


def cmd_review(fid, *, camera, light, voice, audio, reviewer, notes=""):
    """ghi điểm xem/nghe của người duyệt (bản cuối). Đạt khi mọi điểm ≥ 8."""
    sc = {"camera": camera, "light": light, "voice": voice, "audio": audio}
    mp4 = os.path.join(film_dir(fid), f"{fid}.mp4")
    if not os.path.exists(mp4):
        raise BuildError(f"{fid}: chưa có MP4 để duyệt")
    rv = {"film_id": fid, "reviewer": reviewer, "date": time.strftime("%Y-%m-%dT%H:%M:%S"), "scores": sc,
          "pass": all(v is not None and v >= QA_REVIEW_MIN for v in sc.values()), "notes": notes,
          "mp4_sha256": sha_file(mp4)}
    jsave(film_dir(fid, "review.json"), rv)
    qp = film_dir(fid, "qa.json")
    if os.path.exists(qp):
        q = jload(qp)
        plan = load_plan(fid, rebuild=False)
        _write_qa(fid, plan, q["checks"], q["failed_checks"], (q.get("mp4_minutes") or 0) * 60.0 or None)
    return rv


# ======================================================================= STATUS
def film_ids():
    return sorted(_films_json()) or [f"P{i:02d}" for i in range(1, 51)]


def status_row(fid):
    pp = plan_path(fid)
    row = {"film": fid, "matrix": None, "segments": "-", "voice": "-", "rendered": "-", "mp4_min": "-", "qa": "-"}
    try:
        row["matrix"] = matrix_minutes(fid) if fid != PILOT_ID else None
    except BuildError:
        pass
    if not os.path.exists(pp):
        return row
    plan = jload(pp)
    if fid == PILOT_ID:
        row["matrix"] = plan["matrix_minutes"]
    segs = plan["segments"]
    row["segments"] = f"{len(segs)} ({plan['counts']['battle_segments']} trận)"
    vm = voice_manifest_path(fid)
    if os.path.exists(vm):
        v = jload(vm)
        row["voice"] = f"{v['status']} {v['stats']['cues']} cue"
    done = sum(os.path.exists(seg_paths(fid, s["seg_id"])["done"]) for s in segs)
    row["rendered"] = f"{done}/{len(segs)}"
    mp = film_dir(fid, "mix.json")
    if os.path.exists(mp):
        row["mp4_min"] = f"{jload(mp)['video']['duration'] / 60:.2f}"
    qp = film_dir(fid, "qa.json")
    if os.path.exists(qp):
        row["qa"] = jload(qp)["qa_status"]
    return row


def cmd_status():
    rows = [status_row(f) for f in film_ids() + [PILOT_ID]]
    hdr = ["film", "matrix", "segments", "voice", "rendered", "mp4_min", "qa"]
    w = {h: max(len(h), *(len(str(r[h])) for r in rows)) for h in hdr}
    print("  ".join(h.ljust(w[h]) for h in hdr))
    for r in rows:
        print("  ".join(str(r[h] if r[h] is not None else "-").ljust(w[h]) for h in hdr))
    tot = sum(r["matrix"] or 0 for r in rows if r["film"] != PILOT_ID)
    print(f"Tổng Matrix: {tot} phút; gate giọng: {voice_gate()['status']}")
    return rows


# ======================================================================= PILOT
def cmd_pilot(*, steps=("plan", "voice", "render", "mix", "qa"), jobs=1, spec_file=None, asr=True, force=False):
    spec = jload(spec_file) if spec_file else None
    if "plan" in steps or not os.path.exists(plan_path(PILOT_ID)):
        plan = write_plan(PILOT_ID, spec)
        log(f"· pilot: {plan['total_ms'] / 1000:.1f} s, {len(plan['segments'])} đoạn, {len(plan['cues'])} cue")
        for s in plan["segments"]:
            log(f"   {s['seg_id']}: {s['renderer']} {s['plan_start_ms']}–{s['plan_end_ms']} ms")
    if "voice" in steps:
        cmd_voice(PILOT_ID, asr=asr)
    if "render" in steps:
        cmd_render(PILOT_ID, jobs=jobs, force=force)
    if "mix" in steps:
        cmd_mix(PILOT_ID, jobs=jobs)
    if "qa" in steps:
        return cmd_qa(PILOT_ID, phone_video=True)
    return None


# ======================================================================= CLI
def main(argv=None):
    ap = argparse.ArgumentParser(prog="film_build", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan")
    p.add_argument("film", nargs="+")
    p = sub.add_parser("voice")
    p.add_argument("film")
    p.add_argument("--no-asr", action="store_true", help="bỏ QA bằng nhận dạng giọng (mặc định bật như cổng giọng)")
    p.add_argument("--allow-pending-gate", action="store_true", help="bản xem trước khi cổng giọng chưa PASS")
    p = sub.add_parser("render")
    p.add_argument("film")
    p.add_argument("--segments")
    p.add_argument("--jobs", type=int, default=1)
    p.add_argument("--force", action="store_true")
    p.add_argument("--stills", help="giây tính từ đầu đoạn, ví dụ 0,5,30 (không checkpoint)")
    p = sub.add_parser("mix")
    p.add_argument("film")
    p.add_argument("--jobs", type=int, default=1)
    p.add_argument("--allow-pending-gate", action="store_true")
    p = sub.add_parser("qa")
    p.add_argument("film")
    p.add_argument("--phone-video", action="store_true", help="thêm bản 360p có phụ đề để xem trên điện thoại")
    p.add_argument("--no-frames", action="store_true")
    p = sub.add_parser("review")
    p.add_argument("film")
    for k in ("camera", "light", "voice", "audio"):
        p.add_argument(f"--{k}", type=float, required=True)
    p.add_argument("--reviewer", required=True)
    p.add_argument("--notes", default="")
    p = sub.add_parser("pilot")
    p.add_argument("--steps", default="plan,voice,render,mix,qa")
    p.add_argument("--jobs", type=int, default=1)
    p.add_argument("--spec")
    p.add_argument("--no-asr", action="store_true")
    p.add_argument("--force", action="store_true")
    sub.add_parser("status")
    p = sub.add_parser("fresh", help="mã 0 nếu MP4 còn khớp mã dựng hiện hành (bộ dựng/tài sản/lời), 3 nếu phải dựng lại")
    p.add_argument("film")
    a = ap.parse_args(argv)
    be_nice()
    try:
        if a.cmd == "plan":
            for f in a.film:
                plan = write_plan(f)
                c = plan["counts"]
                print(f"{f}: {plan['total_ms'] / 60000:.2f} phút = Matrix {plan['matrix_minutes']} phút; "
                      f"{c['segments']} đoạn ({c['battle_segments']} trận), {c['cues']} cue ({c['narration_cues']} MC) "
                      f"→ {rel(plan_path(f))}")
        elif a.cmd == "voice":
            cmd_voice(a.film, asr=not a.no_asr, allow_pending_gate=a.allow_pending_gate)
        elif a.cmd == "render":
            cmd_render(a.film, segments=a.segments, jobs=a.jobs, force=a.force, stills=a.stills)
        elif a.cmd == "mix":
            cmd_mix(a.film, jobs=a.jobs, allow_pending_gate=a.allow_pending_gate)
        elif a.cmd == "qa":
            q = cmd_qa(a.film, phone_video=a.phone_video, frames=not a.no_frames)
            return 0 if q["auto_ok"] else EXIT_QA
        elif a.cmd == "review":
            rv = cmd_review(a.film, camera=a.camera, light=a.light, voice=a.voice, audio=a.audio,
                            reviewer=a.reviewer, notes=a.notes)
            print(json.dumps(rv, ensure_ascii=False, indent=1))
        elif a.cmd == "pilot":
            q = cmd_pilot(steps=tuple(x.strip() for x in a.steps.split(",")), jobs=a.jobs, spec_file=a.spec,
                          asr=not a.no_asr, force=a.force)
            return 0 if (q is None or q["auto_ok"]) else EXIT_QA
        elif a.cmd == "status":
            cmd_status()
        elif a.cmd == "fresh":
            ok, why = cmd_fresh(a.film)
            print(f"{a.film}: " + ("khớp mã dựng hiện hành" if ok else "; ".join(why)))
            return 0 if ok else 3
    except BuildError as e:
        log(f"✗ {e}")
        return e.code
    return 0


if __name__ == "__main__":
    sys.exit(main())
