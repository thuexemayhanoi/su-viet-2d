#!/usr/bin/env python3
"""Vá tên trong lời dẫn của phim ĐÃ DỰNG: "Ngọc Linh" → "Sử Việt" (chủ dự án yêu cầu 22/12).

Giọng đọc giữ nguyên (VieNeu-TTS v3 Turbo, preset "Ngọc Linh", cùng thiết lập/seed); chỉ đổi chữ được đọc.
Mỗi phim:
  1. tìm cue lời trong voice_manifest có tên, lấy câu mới từ screenplay/name_patch_sv.json;
  2. chỉ thu lại các câu (piece) có tên; câu khác trong cue dùng lại WAV cũ;
  3. giữ mốc bắt đầu của cue; câu mới dài hơn khe thì nén nhẹ (atempo, giữ cao độ, tối đa 8 %);
  4. trộn lại tiếng CHỈ của các đoạn có câu đổi theo kiểu hiệu: đoạn cũ + (trộn mới − trộn cũ), nên nền,
     nhạc, tiếng động giữ nguyên; các đoạn khác dùng nguyên WAV cũ;
  5. master cả track (−14 LUFS, ≤ −1,5 dBTP), ghép với luồng hình CŨ bằng stream copy (không dựng lại hình);
  6. sinh lại SRT; QA (md5 luồng hình, thời lượng, giải mã, LUFS/đỉnh, vùng không đổi, nghe lại câu mới bằng ASR);
  7. đạt QA mới thay bản cũ (bản gốc giữ trong name_patch_orig/ tới lúc đó), cập nhật dấu đoạn hình để
     `film_build fresh/mix` vẫn nhận các đoạn hình cũ (khung hình không phụ thuộc tên MC đọc).

  python3 tools/name_patch.py film P01                 # một phim (pilot)
  python3 tools/name_patch.py batch P01 P08 ... --lot 5   # theo lô, checkpoint sau mỗi phim; chạy lại để nối tiếp
  python3 tools/name_patch.py status [P01 ...]
  python3 tools/name_patch.py --profile tt film P37      # hồ sơ khác: "truyền thuật" → "truyền thuyết"
Mã thoát: 0 đạt/không có tên, 2 QA không đạt (giữ bản cũ), 1 lỗi khác.
"""
import argparse
import copy
import json
import os
import re
import shutil
import subprocess
import sys
import time
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import film_build as FB  # noqa: E402
import film_srt as FS  # noqa: E402

# Hồ sơ vá: cùng quy trình cho mọi lần đổi chữ trong lời dẫn đã dựng (mỗi hồ sơ có bảng câu, trạng thái,
# thư mục sao lưu và khóa ghi chú riêng nên các lần vá không đè nhau).
PROFILES = {
    "sv": {"old": "Ngọc Linh", "new": "Sử Việt", "version": "name-sv-1", "map": "name_patch_sv.json",
           "state": "name_patch.json", "orig": "name_patch_orig", "work": "name_patch_work", "key": "name_patch"},
    # QA 22/12 (máy 4): nhãn truyền thuyết bị viết/đọc thành "truyền thuật" (CLAUDE.md: giữ nhãn "truyền thuyết")
    "tt": {"old": "truyền thuật", "new": "truyền thuyết", "version": "legend-tt-1", "map": "text_patch_tt.json",
           "state": "text_patch_tt.json", "orig": "text_patch_tt_orig", "work": "text_patch_tt_work",
           "key": "text_patch_tt"},
}
PROFILE = "sv"
OLD, NEW = "Ngọc Linh", "Sử Việt"
PATCH_VERSION = "name-sv-1"
MAP_FILE = os.path.join(ROOT, "screenplay", "name_patch_sv.json")
ORIG_DIR, WORK_DIR, KEY = "name_patch_orig", "name_patch_work", "name_patch"
MAX_STRETCH = 1.08            # nén tối đa khi câu mới dài hơn khe (atempo giữ cao độ)
RESID_MAX_DB = -30.0          # vùng không đổi: sai khác sau khi bù gain phải dưới ngưỡng này
STATE_FILE = "name_patch.json"
ALT_SEEDS = (11, 23, 37, 41, 53, 67, 79, 97, 101, 113, 127, 131, 149, 163)   # thu thêm bản khi máy nghe chưa ra "Sử Việt"
ISO_CER_MAX = 0.15            # bản chọn phải đúng cả phần còn lại của câu (giọng tách riêng)
ASR_HELPER = os.path.join(HERE, "name_patch_asr.py")


class PatchError(Exception):
    def __init__(self, msg, code=1):
        super().__init__(msg)
        self.code = code


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def nfc(s):
    return unicodedata.normalize("NFC", s or "")


# ------------------------------------------------------------------ câu mới
_MAP = None


def line_map():
    global _MAP
    if _MAP is None:
        d = FB.jload(MAP_FILE)
        _MAP = {nfc(e["old"]): nfc(e["new"]) for e in d["lines"]}
    return _MAP


def new_text_for(text):
    t = nfc(text)
    m = line_map()
    if t in m:
        return m[t], "map"
    for old, new in m.items():            # cue có thể là một phần của câu kịch bản
        if t in old:
            i = old.index(t)
            cand = new[i:i + len(t)] if old[:i] == new[:i] else None
            if cand and OLD not in cand:
                return cand, "map-part"
    return t.replace(OLD, NEW), "generic"


def fold(s):
    """bỏ dấu, chữ thường, gộp khoảng trắng: bắt cả dạng không dấu / tổ hợp Unicode / khoảng trắng lạ."""
    s = unicodedata.normalize("NFD", s or "")
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn").replace("đ", "d").replace("Đ", "D")
    return re.sub(r"\s+", " ", s).lower()


_OLD_RE = re.compile(r"ngoc\W*linh")


def set_profile(name):
    """chọn hồ sơ vá (mặc định "sv": tên MC)."""
    global PROFILE, OLD, NEW, PATCH_VERSION, MAP_FILE, STATE_FILE, ORIG_DIR, WORK_DIR, KEY, _OLD_RE, _MAP
    pr = PROFILES[name]
    PROFILE, OLD, NEW, PATCH_VERSION = name, pr["old"], pr["new"], pr["version"]
    MAP_FILE = os.path.join(ROOT, "screenplay", pr["map"])
    STATE_FILE, ORIG_DIR, WORK_DIR, KEY = pr["state"], pr["orig"], pr["work"], pr["key"]
    _OLD_RE = re.compile(r"\W*".join(re.escape(w) for w in fold(OLD).split()))
    _MAP = None
    _GIT_OLD.clear()


def has_old(text):
    return bool(_OLD_RE.search(fold(text)))


def norm_words(s):
    s = nfc(s).lower()
    s = re.sub(r"[^\w\s]", " ", s)
    return " ".join(s.split())


_DIG = ["không", "một", "hai", "ba", "bốn", "năm", "sáu", "bảy", "tám", "chín"]


def _vi_lt1000(n, full):
    """n < 1000 bằng chữ; full=True: đọc đủ hàng trăm ("không trăm …") khi đứng sau hàng nghìn."""
    h, t, u = n // 100, n // 10 % 10, n % 10
    out = []
    if h or full:
        out += [_DIG[h], "trăm"]
    if t == 0:
        if u:
            out += (["linh"] if (h or full) else []) + [_DIG[u]]
    elif t == 1:
        out += ["mười"] + ([{5: "lăm"}.get(u, _DIG[u])] if u else [])
    else:
        out += [_DIG[t], "mươi"] + ([{1: "mốt", 5: "lăm"}.get(u, _DIG[u])] if u else [])
    return out


def vi_number(n):
    """số nguyên ≥ 0 → chữ tiếng Việt, cách đọc năm trong kịch bản (1075 → một nghìn không trăm bảy mươi lăm)."""
    if n == 0:
        return "không"
    groups, words = [], []
    while n:
        groups.append(n % 1000)
        n //= 1000
    units = ["", "nghìn", "triệu", "tỷ"]
    for i in range(len(groups) - 1, -1, -1):
        g = groups[i]
        if g == 0 and len(groups) > 1:
            continue
        words += _vi_lt1000(g, full=i < len(groups) - 1) + ([units[i]] if units[i] else [])
    return " ".join(words)


def spell_numbers(s):
    """chữ số (ASR hay viết năm bằng số: "năm 1409", "1.075") → chữ, để so với kịch bản viết bằng chữ."""
    s = re.sub(r"(?<=\d)[.,](?=\d{3}\b)", "", s)
    return re.sub(r"\d+", lambda m: f" {vi_number(int(m.group()))} " if len(m.group()) <= 12 else m.group(), s)


def cer(ref, hyp):
    a, b = norm_words(spell_numbers(ref)).replace(" ", ""), norm_words(spell_numbers(hyp)).replace(" ", "")
    if not a:
        return 0.0 if not b else 1.0
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i] + [0] * len(b)
        for j, cb in enumerate(b, 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb))
        prev = cur
    return prev[-1] / len(a)


# ------------------------------------------------------------------ tiện ích
def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode:
        raise PatchError(f"{' '.join(cmd[:6])}…: {r.stderr[-800:]}")
    return r


def ff(args):
    return run(["nice", "-n", "10", "ffmpeg", "-hide_banner", "-nostdin", "-y", "-loglevel", "error"] + args)


def stream_md5(mp4, sel):
    r = run(["nice", "-n", "10", "ffmpeg", "-hide_banner", "-nostdin", "-v", "error", "-i", mp4, "-map", sel,
             "-c", "copy", "-f", "md5", "-"])
    return r.stdout.strip()


def probe_durs(mp4):
    j = FB.ffprobe(mp4)
    out = {"format": float(j["format"].get("duration") or 0)}
    for s in j["streams"]:
        out[s["codec_type"]] = float(s.get("duration") or 0)
    out["title"] = (j["format"].get("tags") or {}).get("title", "")
    return out


def decode_pcm(mp4, out_raw, sr=16000):
    ff(["-i", mp4, "-map", "0:a:0", "-ac", "1", "-ar", str(sr), "-f", "s16le", out_raw])


def state_path(fid):
    return os.path.join(FB.film_dir(fid), STATE_FILE)


def load_state(fid):
    p = state_path(fid)
    return FB.jload(p) if os.path.exists(p) else {}


def save_state(fid, st):
    st["updated"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    FB.jsave(state_path(fid), st)


def deep_replace(obj, pairs):
    if isinstance(obj, str):
        for a, b in pairs:
            if a in obj:
                obj = obj.replace(a, b)
        return obj
    if isinstance(obj, list):
        return [deep_replace(x, pairs) for x in obj]
    if isinstance(obj, dict):
        return {k: deep_replace(v, pairs) for k, v in obj.items()}
    return obj


def starts_with_new(text):
    return fold(text).lstrip(" \"'“”‘’([-–—…,.").startswith(fold(NEW))


# ------------------------------------------------------------------ trộn một đoạn (không cache)
def mix_seg_to(fid, seg, inp, first, last, out_wav, out_voice):
    import film_audio as FA
    spec = FA.ambience_spec(inp["direction"], inp["preset"], inp["battle"])
    ev = None
    if inp["event_log"] and os.path.exists(inp["event_log"]):
        ev = FA.load_event_log(inp["event_log"], seg["dur_ms"] / 1000.0, seg["plan_start_ms"] / 1000.0)
    return FA.mix_segment(seg, inp["cues"], {c["vid"]: c["wav"] for c in inp["cues"]}, spec, out_wav, out_voice,
                          event_log=ev, seed=inp["seed"], first=first, last=last)


def _read(p, two_d=True):
    import soundfile as sf
    y, sr = sf.read(p, dtype="float32", always_2d=two_d)
    return y, sr


def _fit_len(y, n):
    import numpy as np
    if len(y) >= n:
        return y[:n]
    pad = np.zeros((n - len(y),) + y.shape[1:], dtype=y.dtype)
    return np.concatenate([y, pad])


def delta_patch(stored, mix_old, mix_new, out_p, two_d):
    """đoạn mới = đoạn đã giao + (trộn mới − trộn cũ): chỉ phần đổi do câu mới đi vào, nền giữ nguyên."""
    import soundfile as sf
    s, sr = _read(stored, two_d)
    a, _ = _read(mix_old, two_d)
    b, _ = _read(mix_new, two_d)
    a, b = _fit_len(a, len(s)), _fit_len(b, len(s))
    diff_old = float(((s - a) ** 2).sum() / max(1e-12, (s ** 2).sum()))
    y = s + (b - a)
    sf.write(out_p, y, sr, subtype="FLOAT")
    return {"samples": len(y), "old_mix_vs_stored_db": round(10 * __import__("math").log10(diff_old + 1e-20), 1)}


# ------------------------------------------------------------------ một phim
def patch_film(fid, *, asr=True, keep_orig=False, force=False, run_film_qa=False):
    t_start = time.time()
    fdir = FB.film_dir(fid)
    mp4 = os.path.join(fdir, f"{fid}.mp4")
    srt_p = os.path.join(fdir, f"{fid}.srt")
    vman_p = FB.voice_manifest_path(fid)
    plan_p = FB.plan_path(fid)
    if not os.path.exists(mp4) or not os.path.exists(vman_p):
        return {"film_id": fid, "status": "NO_MP4"}
    st = load_state(fid)
    if st.get("status") == "COMMITTING":
        log(f"{fid}: nối tiếp bước thay bản (bị ngắt lần trước)")
        commit(fid, st)
        return st
    vman = FB.jload(vman_p)
    hits = [vid for vid, c in vman["cues"].items() if has_old(c["text"])]
    srt_hit = has_old(FB.read_text(srt_p)) if os.path.exists(srt_p) else False
    if not hits:
        if st.get("status") == "PASS" and not force:
            return st
        status = "ERROR_SRT_HAS_NAME" if srt_hit else "NO_NAME"
        st = {"film_id": fid, "status": status, "version": PATCH_VERSION, "cues": 0, "brand_tts": "PASS" if not srt_hit else "FAIL",
              "mp4_sha256": FB.sha_file(mp4), "srt_sha256": FB.sha_file(srt_p) if os.path.exists(srt_p) else None,
              "commit": _git_head(), "seconds": round(time.time() - t_start, 1)}
        save_state(fid, st)
        return st

    log(f"{fid}: {len(hits)} cue có tên {OLD!r}")
    bdir = os.path.join(fdir, ORIG_DIR)
    wdir = os.path.join(fdir, WORK_DIR)
    os.makedirs(bdir, exist_ok=True)
    os.makedirs(wdir, exist_ok=True)
    sig = [os.path.getsize(mp4), int(os.path.getmtime(mp4))]
    if st.get("orig_sig") != sig:        # bản dựng mới (hoặc lần đầu): sao lưu lại
        for name in os.listdir(bdir):
            os.remove(os.path.join(bdir, name))
        for src in (vman_p, plan_p, srt_p):
            shutil.copy2(src, os.path.join(bdir, os.path.basename(src)))
        try:
            os.link(mp4, os.path.join(bdir, f"{fid}.mp4"))
        except OSError:
            shutil.copy2(mp4, os.path.join(bdir, f"{fid}.mp4"))
    st = {"film_id": fid, "status": "RUNNING", "version": PATCH_VERSION, "orig_sig": sig,
          "started": time.strftime("%Y-%m-%dT%H:%M:%S")}
    save_state(fid, st)
    orig_mp4 = os.path.join(bdir, f"{fid}.mp4")
    plan = FB.jload(os.path.join(bdir, "plan.json"))
    vman = FB.jload(os.path.join(bdir, "voice_manifest.json"))
    seg_by = {s["seg_id"]: s for s in plan["segments"]}

    # giọng: phải đúng giọng và thiết lập lúc dựng
    tts = FB.TTS_FACTORY()
    need = sorted({vman["cues"][v]["voice"] for v in hits})
    prov = tts.provenance(need)
    pv, nv_ = vman["provenance"], prov
    same_voice = (pv["narrator"].get("preset_fingerprint") == nv_["narrator"].get("preset_fingerprint")
                  and pv.get("model_pins") == nv_.get("model_pins"))
    same_set = all(vman["settings"].get(k) == v for k, v in FB.VOICE_SETTINGS.items())
    if not (same_voice and same_set):
        raise PatchError(f"BLOCKED_VOICE: giọng/thiết lập khác lúc dựng (giọng {same_voice}, thiết lập {same_set})", 4)

    changes, tts_lines, pieces_plan = {}, [], {}
    tdir = FB.film_dir(fid, "voice", "tts_sv")
    for vid in hits:
        c = vman["cues"][vid]
        new, how = new_text_for(c["text"])
        changes[vid] = {"old": c["text"], "new": new, "how": how}
        old_by = {nfc(p["text"]): p for p in c["pieces"]}
        lst = []
        for k, t in enumerate(FS.tts_pieces(new)):
            p = old_by.get(nfc(t))
            if p is not None and not has_old(p["text"]):
                lst.append({"id": p["id"], "text": p["text"], "wav": os.path.join(ROOT, p["wav"]), "new": False,
                            "qa": p.get("qa")})
            else:
                pid = f"{vid}__sv{k:02d}".replace("::", "--")
                tts_lines.append({"id": pid, "text": t, "voice": c["voice"]})
                lst.append({"id": pid, "text": t, "wav": os.path.join(tdir, f"{pid}.wav"), "new": True})
        pieces_plan[vid] = lst
    log(f"{fid}: thu lại {len(tts_lines)} câu (VieNeu, {'có' if asr else 'không'} ASR)")
    rc, rep = tts.synth(tts_lines, tdir, asr=asr)
    if (rep is None or rc not in (0, 2)) and asr:
        log(f"{fid}: VieNeu --asr lỗi (mã {rc}), thử lại không ASR (câu mới vẫn được nghe lại ở bước QA)")
        rc, rep = tts.synth(tts_lines, tdir, asr=False)
    if rep is None or rc not in (0, 2):
        raise PatchError(f"BLOCKED_VOICE: VieNeu lỗi (mã {rc}), xem {tdir}/vieneu.log", 4)
    qa_by = {r["id"]: r for r in rep.get("lines", [])}
    for L in tts_lines:
        q = qa_by.get(L["id"], {})
        if nfc(q.get("voice")) != nfc(L["voice"]):
            raise PatchError(f"BLOCKED_VOICE: {L['id']} giọng {q.get('voice')} ≠ {L['voice']}", 4)
        if any(i.get("level") == "fail" for i in q.get("issues", [])):
            raise PatchError(f"BLOCKED_VOICE_QA: {L['id']} không qua QA VieNeu: {q.get('issues')}", 2)

    # câu có tên: nghe lại trên giọng tách riêng (không nhạc nền). Mô hình hay đọc "Sử Việt" đầu câu chưa rõ
    # (máy nghe thành "Sửa/Sự/Tử Việt", "sự việc"…): thu thêm bản khác (seed khác, có/không "…" mở đầu — mỗi seed
    # một thư mục để cache của VieNeu không trả lại bản cũ), chọn bản đầu tiên máy nghe đúng tên và đúng phần còn lại.
    name_lines = [L for L in tts_lines if norm_words(NEW) in norm_words(L["text"])]
    iso_rows, chosen = [], {}

    def judge(text, heard_):
        return (heard_ is not None and norm_words(NEW) in norm_words(heard_) and not has_old(heard_)
                and cer(text, heard_) <= ISO_CER_MAX)

    heard = run_asr([{"id": L["id"], "wav": os.path.join(tdir, f"{L['id']}.wav")} for L in name_lines], wdir)
    if heard is None:
        raise PatchError("ASR không chạy được (cần faster-whisper trong venv VieNeu)", 2)
    tries = {L["id"]: [{"seed": FB.VOICE_SETTINGS["seed"], "variant": "plain", "heard": heard.get(L["id"], "")}]
             for L in name_lines}
    for L in name_lines:
        if judge(L["text"], heard.get(L["id"])):
            chosen[L["id"]] = (os.path.join(tdir, f"{L['id']}.wav"), FB.VOICE_SETTINGS["seed"], "plain")
    for seed in ALT_SEEDS:
        todo = [L for L in name_lines if L["id"] not in chosen]
        if not todo:
            break
        cdir = os.path.join(tdir, f"cand_s{seed}")
        cand = []
        for L in todo:
            cand.append({"id": f"{L['id']}__p", "text": L["text"], "voice": L["voice"], "_of": L, "_v": "plain"})
            if starts_with_new(L["text"]):
                cand.append({"id": f"{L['id']}__e", "text": "… " + L["text"], "voice": L["voice"], "_of": L,
                             "_v": "ellipsis"})
        keep = dict(FB.VOICE_SETTINGS)
        FB.VOICE_SETTINGS["seed"] = seed
        try:
            rc2, rep2 = tts.synth([{k: v for k, v in c.items() if not k.startswith("_")} for c in cand], cdir, asr=False)
        finally:
            FB.VOICE_SETTINGS.clear()
            FB.VOICE_SETTINGS.update(keep)
        if rep2 is None or rc2 not in (0, 2):
            continue
        q2 = {r["id"]: r for r in rep2.get("lines", [])}
        h2 = run_asr([{"id": c["id"], "wav": os.path.join(cdir, f"{c['id']}.wav")} for c in cand], wdir) or {}
        for c in cand:
            L = c["_of"]
            tries[L["id"]].append({"seed": seed, "variant": c["_v"], "heard": h2.get(c["id"], "")})
            if L["id"] in chosen or any(i.get("level") == "fail" for i in q2.get(c["id"], {}).get("issues", [])):
                continue
            if judge(L["text"], h2.get(c["id"])):
                chosen[L["id"]] = (os.path.join(cdir, f"{c['id']}.wav"), seed, c["_v"])
                qa_by[L["id"]] = {**q2.get(c["id"], {}), "voice": L["voice"]}
        log(f"{fid}: seed {seed}: {sum(1 for L in name_lines if L['id'] in chosen)}/{len(name_lines)} câu có tên nghe đúng")
    for L in name_lines:
        if L["id"] in chosen:
            src, seed_used, variant = chosen[L["id"]]
            dst = os.path.join(tdir, f"{L['id']}.wav")
            if os.path.abspath(src) != os.path.abspath(dst):
                shutil.copy2(src, dst)
        iso_rows.append({"id": L["id"], "text": L["text"], "ok": L["id"] in chosen,
                         "seed": chosen.get(L["id"], (None, None, None))[1],
                         "variant": chosen.get(L["id"], (None, None, None))[2], "tries": tries[L["id"]]})
    bad = [r for r in iso_rows if not r["ok"]]
    if bad:
        st.update({"status": "VOICE_NAME_FAIL", "iso_asr": iso_rows})
        save_state(fid, st)
        raise PatchError(f"{len(bad)} câu chưa thu được bản máy nghe rõ '{NEW}': "
                         + "; ".join(f"{r['id']}: {r['tries'][-1]['heard'][:50]!r}" for r in bad[:3]), 2)
    log(f"{fid}: {len(iso_rows)} câu có tên nghe đúng '{NEW}' trên giọng tách riêng")

    # ghép cue, khớp khe, cập nhật manifest
    nv = copy.deepcopy(vman)
    cdir = FB.film_dir(fid, "voice", "cues_sv")
    report_cues = []
    for vid, lst in pieces_plan.items():
        c = nv["cues"][vid]
        seg = seg_by[c["seg_id"]]
        cw = os.path.join(cdir, vid.replace("::", "--") + ".wav")
        offs = FB.concat_pieces([p["wav"] for p in lst], cw)
        dur = FB._wav_info(cw)["dur_s"]
        same = sorted(nv["cue_timing"][c["seg_id"]], key=lambda e: e["seg_start_s"])
        i = next(k for k, e in enumerate(same) if e["vid"] == vid)
        limit = (same[i + 1]["seg_start_s"] - FB.CUE_GAP_S) if i + 1 < len(same) else seg["dur_ms"] / 1000.0 - FB.CUE_TAIL_S
        avail = limit - c["seg_start_s"]
        factor = 1.0
        if dur > avail + 1e-6:
            factor = dur / avail
            if factor > MAX_STRETCH:
                raise PatchError(f"{vid}: câu mới {dur:.2f} s dài hơn khe {avail:.2f} s quá {MAX_STRETCH:.0%}", 2)
            tmp = cw + ".tempo.wav"
            ff(["-i", cw, "-af", f"atempo={factor:.5f}", "-c:a", "pcm_s16le", tmp])
            os.replace(tmp, cw)
            dur = FB._wav_info(cw)["dur_s"]
            offs = [(round(o / factor, 4), round(d / factor, 4)) for o, d in offs]
        old_dur = c["dur_s"]
        c["text"] = changes[vid]["new"]
        c["wav"], c["sha256"], c["dur_s"] = FB.rel(cw), FB.sha_file(cw), dur
        c["pieces"] = [{"id": p["id"], "text": p["text"], "wav": FB.rel(p["wav"]), "sha256": FB.sha_file(p["wav"]),
                        "offset_s": o, "dur_s": d,
                        "qa": ({k: qa_by.get(p["id"], {}).get(k) for k in ("issues", "cer", "asr_text", "attempt", "seed", "cached")}
                               if p["new"] else p.get("qa"))}
                       for p, (o, d) in zip(lst, offs)]
        c["seg_end_s"] = round(c["seg_start_s"] + dur, 4)
        c["end_s"] = round(c["start_s"] + dur, 4)
        c["scene_end_ms"] = int(round(c["scene_start_ms"] + dur * 1000))
        c["slot_over_s"] = round(max(0.0, c["seg_end_s"] - (c["plan_end_ms"] - seg["t0_ms"]) / 1000.0), 4)
        c[KEY] = {"version": PATCH_VERSION, "old_text": changes[vid]["old"], "how": changes[vid]["how"],
                           "old_dur_s": old_dur, "stretch": round(factor, 4)}
        for e in nv["cue_timing"][c["seg_id"]]:
            if e["vid"] == vid:
                e["text"], e["end_ms"], e["seg_end_s"] = c["text"], c["scene_end_ms"], c["seg_end_s"]
                e["pieces"] = [{"text": p["text"], "start_ms": c["scene_start_ms"] + int(p["offset_s"] * 1000),
                                "end_ms": c["scene_start_ms"] + int((p["offset_s"] + p["dur_s"]) * 1000)}
                               for p in c["pieces"]]
        report_cues.append({"vid": vid, "seg_id": c["seg_id"], "start_s": c["start_s"], "old_dur_s": old_dur,
                            "new_dur_s": dur, "stretch": round(factor, 4), "how": changes[vid]["how"],
                            "old": changes[vid]["old"], "new": c["text"],
                            "new_pieces": sum(p["new"] for p in lst), "pieces": len(lst)})
    cues_all = nv["cues"].values()
    nv["stats"]["speech_s"] = round(sum(c["dur_s"] for c in cues_all), 1)
    nv["stats"]["narration_s"] = round(sum(c["dur_s"] for c in cues_all if c["role"] == "narrator"), 1)
    nv[KEY] = {"version": PATCH_VERSION, "from": OLD, "to": NEW, "cues": sorted(changes),
                        "at": time.strftime("%Y-%m-%dT%H:%M:%S")}

    # plan: chỉ đổi chữ cue; nếu dựng lại plan từ kịch bản hiện hành cho kết quả y hệt thì dùng plan đó
    np_ = copy.deepcopy(plan)
    for cc in np_["cues"]:
        if cc["vid"] in changes:
            cc["text"] = changes[cc["vid"]]["new"]
    plan_consistent = False
    try:
        rebuilt = FB.build_plan(fid)
        strip = lambda p: {k: v for k, v in p.items() if k != "source_files"}  # noqa: E731
        if FB.hobj(strip(rebuilt)) == FB.hobj(strip(np_)):
            np_, plan_consistent = rebuilt, True
    except Exception as e:  # noqa: BLE001
        log(f"{fid}: không dựng lại được plan từ kịch bản hiện hành ({e}); giữ plan đã vá")
    nv["plan_sha"] = FB.hobj(np_)

    # tiếng: trộn lại các đoạn có câu đổi theo kiểu hiệu
    segs = plan["segments"]
    aff = sorted({vman["cues"][v]["seg_id"] for v in changes})
    adir = FB.film_dir(fid, "audio", "seg")
    seg_out = {}
    for sid in aff:
        i = next(k for k, s in enumerate(segs) if s["seg_id"] == sid)
        s = segs[i]
        first, last = i == 0, i == len(segs) - 1
        marker = FB.jload(FB.seg_paths(fid, sid)["done"])
        inp_old = FB.seg_audio_inputs(plan, s, vman, marker)
        inp_new = FB.seg_audio_inputs(np_, s, nv, marker)
        po = {k: os.path.join(wdir, f"{sid}.{k}.wav") for k in ("old", "oldv", "new", "newv", "out", "outv")}
        mix_seg_to(fid, s, inp_old, first, last, po["old"], po["oldv"])
        r_new = mix_seg_to(fid, s, inp_new, first, last, po["new"], po["newv"])
        a = delta_patch(os.path.join(adir, f"{sid}.wav"), po["old"], po["new"], po["out"], True)
        b = delta_patch(os.path.join(adir, f"{sid}.voice.wav"), po["oldv"], po["newv"], po["outv"], False)
        mk_old = FB.jload(os.path.join(adir, f"{sid}.json"))
        import film_audio as FA
        h_new = FB.hobj({"inp": {k: v for k, v in inp_new.items() if k != "event_log"}, "seg": s, "first": first,
                         "last": last, "v": FA.AUDIO_VERSION})
        seg_out[sid] = {"wav": po["out"], "voice": po["outv"],
                        "marker": {**mk_old, "hash": h_new, "cues": r_new["cues"],
                                   KEY: {"version": PATCH_VERSION, "delta_from": mk_old.get("hash"),
                                                  "old_mix_vs_stored_db": a["old_mix_vs_stored_db"]}}}
        for k in ("old", "oldv", "new", "newv"):
            os.remove(po[k])
        log(f"{fid}: trộn lại {sid} (trộn cũ so bản giao {a['old_mix_vs_stored_db']} dB)")
    import film_audio as FA
    seg_w, seg_v = [], []
    for s in segs:
        sid = s["seg_id"]
        mk = seg_out[sid]["marker"] if sid in seg_out else FB.jload(os.path.join(adir, f"{sid}.json"))
        seg_w.append((seg_out[sid]["wav"] if sid in seg_out else os.path.join(adir, f"{sid}.wav"), mk["samples"]))
        seg_v.append(seg_out[sid]["voice"] if sid in seg_out else os.path.join(adir, f"{sid}.voice.wav"))
    premix = os.path.join(wdir, "premix.wav")
    voice_qa = os.path.join(wdir, "voice_qa.wav")
    n = FA.assemble(seg_w, seg_v, premix, voice_qa)
    want_n = sum(round(s["dur_ms"] / 1000.0 * FA.SR) for s in segs)
    if n != want_n:
        raise PatchError(f"tiếng dài {n} mẫu ≠ {want_n}", 2)
    log(f"{fid}: master −14 LUFS / ≤ −1,5 dBTP")
    m4a, mst = FA.master(premix, wdir, log=lambda *a: None)

    # ghép: luồng hình cũ, stream copy
    pd_old = probe_durs(orig_mp4)
    tmp_mp4 = os.path.join(wdir, f"{fid}.mp4")
    ff(["-i", orig_mp4, "-i", m4a, "-map", "0:v:0", "-map", "1:a:0", "-c", "copy", "-movflags", "+faststart",
        "-metadata", f"title={pd_old['title']}", "-metadata", f"comment={FB.AI_LABEL}", "-metadata", "language=vie",
        "-metadata:s:a:0", "language=vie", tmp_mp4])
    srt_new = FS.to_srt(FB.srt_from_manifest(nv))
    tmp_srt = os.path.join(wdir, f"{fid}.srt")
    with open(tmp_srt, "w", encoding="utf-8") as f:
        f.write(srt_new)

    qa = qa_film(fid, orig_mp4, tmp_mp4, os.path.join(bdir, f"{fid}.srt"), tmp_srt, nv, report_cues, aff, segs, wdir)
    st.update({"status": "QA_FAIL" if not qa["ok"] else "COMMITTING", "cues": len(changes), "segments": aff,
               "changes": report_cues, "plan_consistent": plan_consistent, "master": mst.get("final"), "qa": qa,
               "work": {"mp4": tmp_mp4, "srt": tmp_srt, "m4a": m4a, "premix": premix, "voice_qa": voice_qa,
                        "segs": {k: {"wav": v["wav"], "voice": v["voice"]} for k, v in seg_out.items()}},
               "keep_orig": keep_orig, "iso_asr": iso_rows, "prepare_seconds": round(time.time() - t_start, 1)})
    FB.jsave(os.path.join(wdir, "voice_manifest.json"), nv)
    FB.jsave(os.path.join(wdir, "plan.json"), np_)
    for sid, v in seg_out.items():
        FB.jsave(os.path.join(wdir, f"{sid}.marker.json"), v["marker"])
    save_state(fid, st)
    if not qa["ok"]:
        log(f"{fid}: QA KHÔNG ĐẠT — giữ bản cũ: {qa['failed']}")
        return st
    commit(fid, st)
    if run_film_qa:
        log(f"{fid}: QA chuẩn film_build trên MP4 mới")
        st["film_qa"] = film_qa(fid)
    st["seconds"] = round(time.time() - t_start, 1)
    save_state(fid, st)
    return st


# ------------------------------------------------------------------ QA
def qa_film(fid, orig_mp4, new_mp4, orig_srt, new_srt, nv, changes, aff, segs, wdir):
    import numpy as np
    import film_audio as FA
    chk, failed = {}, []

    def ok(name, cond, **info):
        chk[name] = {"ok": bool(cond), **info}
        if not cond:
            failed.append(name)

    m_old, m_new = stream_md5(orig_mp4, "0:v:0"), stream_md5(new_mp4, "0:v:0")
    ok("video_stream_identical", m_old == m_new, md5=m_new)
    d0, d1 = probe_durs(orig_mp4), probe_durs(new_mp4)
    ok("duration", abs(d0["format"] - d1["format"]) < 0.05 and abs(d0.get("audio", 0) - d1.get("audio", 0)) < 0.05,
       old=d0["format"], new=d1["format"])
    r = subprocess.run(["nice", "-n", "10", "ffmpeg", "-hide_banner", "-nostdin", "-v", "error", "-i", new_mp4,
                        "-map", "0:a:0", "-f", "null", "-"], capture_output=True, text=True)
    errs = [x for x in r.stderr.splitlines() if x.strip()] + ([f"mã {r.returncode}"] if r.returncode else [])
    ok("audio_decode", not errs, errors=errs[:5])
    lo = FA.ebur128(new_mp4)
    ok("loudness", lo["I"] is not None and abs(lo["I"] - FB.QA_LUFS) <= 1.0 and lo["TP"] is not None and lo["TP"] <= -1.5,
       **lo)
    # vùng không đổi: ngoài các đoạn có câu đổi, tiếng phải như cũ (sai khác chỉ do gain master + mã hóa lại)
    sr = 16000
    ro, rn = os.path.join(wdir, "old.s16"), os.path.join(wdir, "new.s16")
    decode_pcm(orig_mp4, ro, sr)
    decode_pcm(new_mp4, rn, sr)
    a = np.memmap(ro, dtype=np.int16, mode="r")
    b = np.memmap(rn, dtype=np.int16, mode="r")
    n = min(len(a), len(b))
    mask = np.ones(n, bool)
    by = {s["seg_id"]: s for s in segs}
    for sid in aff:
        s = by[sid]
        t0 = max(0, int((s["t0_ms"] / 1000.0 - 1.0) * sr))
        t1 = min(n, int(((s["t0_ms"] + s["dur_ms"]) / 1000.0 + 3.0) * sr))
        mask[t0:t1] = False
    sab = sbb = saa = 0.0
    for i in range(0, n, sr * 60):
        m = mask[i:i + sr * 60]
        x = a[i:i + sr * 60][m].astype(np.float64)
        y = b[i:i + sr * 60][m].astype(np.float64)
        sab += float((x * y).sum())
        sbb += float((y * y).sum())
        saa += float((x * x).sum())
    g = sab / sbb if sbb else 1.0
    err = 0.0
    for i in range(0, n, sr * 60):
        m = mask[i:i + sr * 60]
        x = a[i:i + sr * 60][m].astype(np.float64)
        y = b[i:i + sr * 60][m].astype(np.float64)
        err += float(((x - g * y) ** 2).sum())
    resid_db = 10 * np.log10(err / saa + 1e-20) if saa else -200.0
    gain_db = 20 * np.log10(1 / g) if g > 0 else 0.0
    ok("unchanged_regions", resid_db <= RESID_MAX_DB, residual_db=round(float(resid_db), 1),
       gain_db=round(float(gain_db), 3), unchanged_share=round(float(mask.mean()), 4))
    del a, b
    # nghe lại câu mới trên bản cuối
    items, ctx_items = [], []
    for ch in changes:
        c = nv["cues"][ch["vid"]]
        t0, t1 = c["start_s"] - 0.4, c["end_s"] + 0.4
        w = os.path.join(wdir, f"asr_{ch['vid'].replace('::', '--')}.wav")
        ff(["-ss", f"{max(0.0, t0):.3f}", "-t", f"{t1 - max(0.0, t0):.3f}", "-i", new_mp4, "-map", "0:a:0",
            "-ac", "1", "-ar", "16000", w])
        items.append({"id": ch["vid"], "wav": w, "ref": c["text"]})
        seq = sorted(nv["cues"].values(), key=lambda x: x["start_s"])
        k = next(i for i, x in enumerate(seq) if x is c)
        c0 = seq[k - 1]["start_s"] if k > 0 else max(0.0, c["start_s"] - 5.0)
        c1 = seq[k + 1]["end_s"] if k + 1 < len(seq) else c["end_s"] + 5.0
        c0, c1 = max(c0, c["start_s"] - 25.0), min(c1, c["end_s"] + 25.0)
        wc = os.path.join(wdir, f"asr_ctx_{ch['vid'].replace('::', '--')}.wav")
        ff(["-ss", f"{c0:.3f}", "-t", f"{c1 - c0:.3f}", "-i", new_mp4, "-map", "0:a:0", "-ac", "1", "-ar", "16000", wc])
        ctx_items.append({"id": "ctx:" + ch["vid"], "wav": wc, "ref": "", "span": [round(c0, 2), round(c1, 2)]})
    heard = run_asr(items + ctx_items, wdir)
    asr_rows = []
    if heard is None:
        failed.append("asr_unavailable")
    for it in items:
        h = (heard or {}).get(it["id"], "")
        nh = norm_words(h)
        hc = (heard or {}).get("ctx:" + it["id"], "")
        ci = next(x for x in ctx_items if x["id"] == "ctx:" + it["id"])
        row = {"vid": it["id"], "heard": h, "cer": round(cer(it["ref"], h), 3),
               "new_name": norm_words(NEW) in nh, "old_name": has_old(h) or has_old(hc),
               "context_span_s": ci["span"], "context_heard": hc}
        asr_rows.append(row)
        os.remove(it["wav"])
        os.remove(ci["wav"])
    asr_ok = heard is not None and all(not r_["old_name"] and r_["cer"] <= 0.35 for r_ in asr_rows)
    ok("asr_new_lines", asr_ok, rows=asr_rows)
    # phụ đề
    old_b = FS.parse_srt(FB.read_text(orig_srt))
    new_txt = FB.read_text(new_srt)
    new_b = FS.parse_srt(new_txt)
    sc = FS.check_srt(new_b)
    sc_old = FS.check_srt(old_b)
    key = lambda x: (round(x["start"], 3), round(x["end"], 3), "\n".join(x["lines"]))  # noqa: E731
    changed_blocks = len({key(x) for x in new_b} - {key(x) for x in old_b})
    new_errs = [e for e in sc["errors"] if e not in set(sc_old["errors"])] if len(sc["errors"]) > len(sc_old["errors"]) else []
    ok("srt", not has_old(new_txt) and not new_errs and changed_blocks <= 6 * max(1, len(changes)),
       blocks_old=len(old_b), blocks_new=len(new_b), changed_blocks=changed_blocks, errors=sc["errors"][:5],
       errors_before=len(sc_old["errors"]))
    left = [v for v, c in nv["cues"].items() if has_old(c["text"])]
    ok("manifest_clean", not left, left=left[:5])
    for p in (ro, rn):
        os.remove(p)
    return {"ok": not failed, "failed": failed, "checks": chk}


def run_asr(items, wdir):
    if not items:
        return {}
    py = FB.VieNeu().py
    req, res = os.path.join(wdir, "asr_req.json"), os.path.join(wdir, "asr_res.json")
    FB.jsave(req, {"items": [{"id": i["id"], "wav": i["wav"]} for i in items]})
    r = subprocess.run(["nice", "-n", "10", py, ASR_HELPER, req, res], capture_output=True, text=True)
    if r.returncode or not os.path.exists(res):
        log(f"ASR lỗi: {r.stderr[-600:]}")
        return None
    return {x["id"]: x["text"] for x in FB.jload(res)["items"]}


# ------------------------------------------------------------------ thay bản (nối tiếp được)
def commit(fid, st):
    fdir = FB.film_dir(fid)
    wdir = os.path.join(fdir, WORK_DIR)
    bdir = os.path.join(fdir, ORIG_DIR)
    adir = FB.film_dir(fid, "audio", "seg")
    st["status"] = "COMMITTING"
    save_state(fid, st)
    w = st["work"]

    def mv(src, dst):
        if os.path.exists(src):
            os.replace(src, dst)

    for sid, p in w["segs"].items():
        for k in ("wav", "voice.wav", "json"):
            o = os.path.join(adir, f"{sid}.{k}")
            ob = os.path.join(bdir, f"seg_{sid}.{k}")
            if os.path.exists(o) and not os.path.exists(ob):
                shutil.copy2(o, ob)
        mv(p["wav"], os.path.join(adir, f"{sid}.wav"))
        mv(p["voice"], os.path.join(adir, f"{sid}.voice.wav"))
        mk = os.path.join(wdir, f"{sid}.marker.json")
        mv(mk, os.path.join(adir, f"{sid}.json"))
    mv(w["premix"], FB.film_dir(fid, "audio", "premix.wav"))
    mv(w["voice_qa"], FB.film_dir(fid, "audio", "voice_qa.wav"))
    mv(w["m4a"], FB.film_dir(fid, "audio", "audio.m4a"))
    mv(os.path.join(wdir, "plan.json"), FB.plan_path(fid))
    mv(os.path.join(wdir, "voice_manifest.json"), FB.voice_manifest_path(fid))
    mv(w["srt"], os.path.join(fdir, f"{fid}.srt"))
    mv(w["mp4"], os.path.join(fdir, f"{fid}.mp4"))
    st["rehash"] = rehash_video_markers(fid)
    _note_qa_json(fid, st)
    if not st.get("keep_orig"):
        p = os.path.join(bdir, f"{fid}.mp4")
        if os.path.exists(p):
            os.remove(p)
    for name in os.listdir(wdir):
        if name.startswith("asr_"):
            os.remove(os.path.join(wdir, name))
    st["status"] = "PASS"
    st["brand_tts"] = "PASS"
    st["mp4_sha256"] = FB.sha_file(os.path.join(fdir, f"{fid}.mp4"))
    st["srt_sha256"] = FB.sha_file(os.path.join(fdir, f"{fid}.srt"))
    st["commit"] = _git_head()
    st["committed"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    st["orig_sig"] = [os.path.getsize(os.path.join(fdir, f"{fid}.mp4")), int(os.path.getmtime(os.path.join(fdir, f"{fid}.mp4")))]
    save_state(fid, st)
    log(f"{fid}: ĐẠT — đã thay MP4 + SRT (hình stream copy)")


def _git_head():
    r = subprocess.run(["git", "-C", ROOT, "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
    return r.stdout.strip() or None


def film_qa(fid):
    """QA chuẩn của film_build trên MP4 mới (qa.json mới, không dùng QA của bản cũ)."""
    r = subprocess.run([sys.executable, os.path.join(HERE, "film_build.py"), "qa", fid], capture_output=True, text=True)
    q = FB.jload(os.path.join(FB.film_dir(fid), "qa.json")) if os.path.exists(os.path.join(FB.film_dir(fid), "qa.json")) else {}
    return {"rc": r.returncode, "auto_ok": q.get("auto_ok"), "failed_checks": q.get("failed_checks"),
            "qa_status": q.get("qa_status"), "tail": r.stdout[-300:] + r.stderr[-300:] if r.returncode else ""}


def _note_qa_json(fid, st):
    p = os.path.join(FB.film_dir(fid), "qa.json")
    if not os.path.exists(p):
        return
    q = FB.jload(p)
    q[KEY] = {"version": PATCH_VERSION, "from": OLD, "to": NEW, "cues": st.get("cues"),
                       "qa_ok": st["qa"]["ok"], "loudness": st["qa"]["checks"].get("loudness"),
                       "at": time.strftime("%Y-%m-%dT%H:%M:%S")}
    FB.jsave(p, q)


_GIT_OLD = {}


def _git_old_doc(rel):
    """kịch bản trước commit đổi tên (cha của commit thêm screenplay/name_patch_sv.json)."""
    if rel in _GIT_OLD:
        return _GIT_OLD[rel]
    doc = None
    try:
        c = subprocess.run(["git", "-C", ROOT, "log", "--diff-filter=A", "--format=%H", "--",
                            os.path.relpath(MAP_FILE, ROOT)], capture_output=True, text=True).stdout.split()
        if c:
            r = subprocess.run(["git", "-C", ROOT, "show", f"{c[-1]}~1:{rel}"], capture_output=True, text=True)
            doc = json.loads(r.stdout) if r.returncode == 0 else None
    except (OSError, ValueError):
        doc = None
    _GIT_OLD[rel] = doc
    return doc


def rehash_video_markers(fid):
    """đoạn hình đúng với kịch bản cũ (chỉ khác tên MC đọc) được ghi nhận đúng với kịch bản mới."""
    fdir = FB.film_dir(fid)
    bdir = os.path.join(fdir, ORIG_DIR)
    plan = FB.jload(FB.plan_path(fid))
    vman = FB.jload(FB.voice_manifest_path(fid))
    oplan = FB.jload(os.path.join(bdir, "plan.json"))
    ovman = FB.jload(os.path.join(bdir, "voice_manifest.json"))
    pairs = sorted({(e["new"], e["old"]) for e in FB.jload(MAP_FILE)["lines"]}, key=lambda x: -len(x[0]))
    out = {"updated": 0, "fresh": 0, "stale_other": []}
    obys = {s["seg_id"]: s for s in oplan["segments"]}
    for s in plan["segments"]:
        P = FB.seg_paths(fid, s["seg_id"])
        if not os.path.exists(P["done"]):
            out["stale_other"].append(s["seg_id"])
            continue
        h_new = FB._expected_seg_hash(fid, plan, s, vman)
        if FB._seg_done_ok(P, h_new):
            out["fresh"] += 1
            continue
        os_ = obys.get(s["seg_id"], s)
        _, _, rver, names = FB.load_renderer(s["renderer"])
        m = FB.jload(P["done"])
        cands = []
        task = FB.seg_task(oplan, os_, ovman)               # 1) kịch bản hiện hành, đổi ngược câu mới → câu cũ
        t1 = dict(task, dscene=deep_replace(task["dscene"], pairs), lscene=deep_replace(task["lscene"], pairs))
        cands.append(FB.task_hash(t1, rver, names))
        D, L = _git_old_doc(os_["director_file"]), _git_old_doc(os_["literary_file"]) if os_["literary_file"] else None
        if D is not None:                                    # 2) kịch bản trước commit đổi tên (câu viết lại đổi cả nhịp đọc)
            t2 = dict(task, dscene=FB.scene_by_id(D, os_["scene_id"]),
                      lscene=next((x for x in (L or {}).get("scenes", []) if x["id"] == os_["scene_id"]), None)
                      if L is not None else task["lscene"])
            cands.append(FB.task_hash(t2, rver, names))
        h_old = next((h for h in cands if h == m.get("params_hash")), cands[0])
        if m.get("params_hash") == h_old and m.get("size") == os.path.getsize(P["mp4"]):
            m[KEY] = {"version": PATCH_VERSION, "params_hash_before": h_old}
            m["params_hash"] = h_new
            t_keep = os.stat(P["done"])
            FB.jsave(P["done"], m)
            os.utime(P["done"], (t_keep.st_atime, t_keep.st_mtime))   # hình không dựng lại: giữ mốc thời gian
            out["updated"] += 1
        else:
            out["stale_other"].append(s["seg_id"])
    return out


# ------------------------------------------------------------------ lô
def batch(fids, lot=5, asr_on=True, keep_orig=False, run_film_qa=False):
    root = FB.out_root()
    ck_p = os.path.join(root, "name_patch_state.json")
    ck = FB.jload(ck_p) if os.path.exists(ck_p) else {"films": {}}
    t0 = time.time()
    lots = [fids[i:i + lot] for i in range(0, len(fids), lot)]
    for li, L in enumerate(lots, 1):
        log(f"== lô {li}/{len(lots)}: {' '.join(L)}")
        for fid in L:
            prev = ck["films"].get(fid, {})
            st0 = load_state(fid)
            if st0.get("status") in ("PASS", "NO_NAME") and prev.get("status") == st0.get("status"):
                log(f"{fid}: đã xong ({st0['status']}), bỏ qua")
                continue
            t = time.time()
            try:
                st = patch_film(fid, asr=asr_on, keep_orig=keep_orig, run_film_qa=run_film_qa)
                status = st.get("status")
            except PatchError as e:
                status, st = f"ERROR: {e}", {}
                log(f"{fid}: LỖI {e}")
            except Exception as e:  # noqa: BLE001
                import traceback
                status, st = f"ERROR: {type(e).__name__}: {e}", {}
                log(traceback.format_exc()[-1500:])
            ck["films"][fid] = {"status": status if not status.startswith("ERROR") else "ERROR", "detail": status,
                                "cues": st.get("cues", 0), "seconds": round(time.time() - t, 1), "lot": li,
                                "film_qa": (st.get("film_qa") or {}).get("auto_ok"), "mp4_sha256": st.get("mp4_sha256"),
                                "at": time.strftime("%Y-%m-%dT%H:%M:%S")}
            FB.jsave(ck_p, ck)
        ck["lots_done"] = li
        FB.jsave(ck_p, ck)
        log(f"== xong lô {li}: checkpoint {ck_p}")
    ck["total_seconds"] = round(ck.get("total_seconds", 0) + time.time() - t0, 1)
    FB.jsave(ck_p, ck)
    return ck


def status(fids):
    rows = []
    for fid in fids:
        st = load_state(fid)
        rows.append((fid, st.get("status", "-"), st.get("cues", ""),
                     (st.get("qa") or {}).get("checks", {}).get("loudness", {}).get("I", ""),
                     (st.get("qa") or {}).get("checks", {}).get("unchanged_regions", {}).get("residual_db", ""),
                     st.get("seconds", "")))
    for r in rows:
        print("\t".join(str(x) for x in r))
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--profile", default="sv", choices=sorted(PROFILES),
                    help='hồ sơ vá: sv = "Ngọc Linh"→"Sử Việt" (mặc định), tt = "truyền thuật"→"truyền thuyết"')
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("film")
    a.add_argument("fid")
    a.add_argument("--no-asr", action="store_true")
    a.add_argument("--keep-orig", action="store_true")
    a.add_argument("--force", action="store_true")
    a.add_argument("--film-qa", action="store_true", help="sau khi thay bản, chạy film_build qa trên MP4 mới")
    b = sub.add_parser("batch")
    b.add_argument("fids", nargs="+")
    b.add_argument("--lot", type=int, default=5)
    b.add_argument("--no-asr", action="store_true")
    b.add_argument("--keep-orig", action="store_true")
    b.add_argument("--film-qa", action="store_true", help="sau khi thay bản, chạy film_build qa trên MP4 mới")
    c = sub.add_parser("status")
    c.add_argument("fids", nargs="*")
    args = ap.parse_args()
    set_profile(args.profile)
    if args.cmd == "film":
        try:
            st = patch_film(args.fid, asr=not args.no_asr, keep_orig=args.keep_orig, force=args.force,
                            run_film_qa=args.film_qa)
        except PatchError as e:
            log(f"{args.fid}: LỖI {e}")
            sys.exit(e.code)
        print(json.dumps({k: st.get(k) for k in ("film_id", "status", "cues", "seconds")}, ensure_ascii=False))
        sys.exit(0 if st.get("status") in ("PASS", "NO_NAME") else 2)
    if args.cmd == "batch":
        ck = batch(args.fids, lot=args.lot, asr_on=not args.no_asr, keep_orig=args.keep_orig, run_film_qa=args.film_qa)
        bad = [f for f in args.fids if ck["films"].get(f, {}).get("status") not in ("PASS", "NO_NAME")]
        print(json.dumps({"films": {f: ck["films"].get(f) for f in args.fids}, "bad": bad}, ensure_ascii=False))
        sys.exit(0 if not bad else 2)
    if args.cmd == "status":
        fids = args.fids or sorted(d for d in os.listdir(FB.out_root()) if re.fullmatch(r"P\d\d", d))
        status(fids)


if __name__ == "__main__":
    main()
