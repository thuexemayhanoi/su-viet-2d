# -*- coding: utf-8 -*-
"""Screenplay battle scene -> engine battle script (Cinematic V3), one engine run per scene.

The engine battle files ``battles/Txx_*.json`` are short demos (30–120 s).  The literary
screenplay ``screenplay/battles/Txx.json`` and its director plan
``screenplay/director/battles/Txx.json`` give each battle its full Matrix length split into
scenes, beats and shots.  This module turns ONE screenplay scene into ONE engine script of
exactly that scene's duration and renders it (video only, H.264 yuv420p) with the engine's
own ``Director``.

Public interface (used by the film assembler):

    build_engine_script(battle_id, scene_plan, literary_scene) -> dict
    render_battle_scene(battle_id, scene_plan, literary_scene, out_mp4, *, res=(1280, 720),
                        fps=24, start_ms=None, end_ms=None, stills=None, cinematic_v3=True) -> dict

Label policy (screenplay/README.md): ``dramatization`` scenes carry an on-screen
"hư cấu nghệ thuật" tag; ``tradition`` scenes a "truyền thuyết" tag; ``uncertain`` scenes never
show a specific tactic.  Combat is only *depicted* (orders, volleys, kills, fire) when the scene
text asks for it, the label is ``historical`` and the battle's ``historical_limits`` do not
forbid reconstruction.  Narration and dialogue are never burned in: they are returned as
``adapter.cues`` for the SRT.

CLI:
    python -m engine.battle_adapter T21 T21-S03 --stills 10,30 --out out/battle_tests/
    python -m engine.battle_adapter T21 T21-S02 --start-ms 0 --end-ms 8000 --out out/battle_tests/x.mp4
    python -m engine.battle_adapter --dry-run-all
"""
# Tăng tay khi đổi cách dựng; tools/film_build.py dùng giá trị này trong băm checkpoint đoạn.
RENDERER_VERSION = "battle-4"

import argparse
import copy
import functools
import glob
import json
import math
import os
import re
import subprocess
import sys
import time
import unicodedata
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NARRATOR = "Ngọc Linh"
GENERIC_SOLDIER = "Quân lính"
MIN_GAP = 2.25          # seconds a V3 beat must last before the next cut
MAP_NOTE = "Sơ đồ ước lệ, không theo tỉ lệ"          # same wording as engine/assets/maps/MAP_P13.py
STAKE_MAP_LABEL = "Ký hiệu bãi cọc (ước lệ)"
REACH_GAP = {"general": 3.4, "spear": 3.0}   # m between armed extras in a row (> weapon reach + body)
CLOSE_RUN = 12.0        # s of uninterrupted close-ups before a two-shot re-establishes the pair (closerun-1)
REPEAT_WINDOW = 60.0   # s: the same (shot kind, subject) is not used twice inside this window, dialogue closes aside
CIVIL_KIT = "K28"       # dân Việt, văn quan
PRESET_FALLBACK = {"palace": "city", "temple": "village", "tomb": "plain"}

LABEL_TAGS = {
    "dramatization": "Tái hiện · hư cấu nghệ thuật",
    "tradition": "Theo truyền thuyết",
    "uncertain": "Minh họa · sử liệu chưa xác định",
}
SYMBOLIC_TAG = "Minh họa tượng trưng"
DEPICT_TAG = "Minh họa ước lệ"


class AdapterError(ValueError):
    """The scene cannot be turned into an engine script."""


# --------------------------------------------------------------------------- data
@functools.lru_cache(maxsize=None)
def _json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _data(name):
    return _json(os.path.join(ROOT, "data", name + ".json"))


def literary_doc(battle_id):
    p = os.path.join(ROOT, "screenplay", "battles", battle_id + ".json")
    return _json(p) if os.path.exists(p) else {}


def director_doc(battle_id):
    p = os.path.join(ROOT, "screenplay", "director", "battles", battle_id + ".json")
    return _json(p) if os.path.exists(p) else {}


def base_battle_path(battle_id):
    doc = literary_doc(battle_id)
    ef = doc.get("engine_file")
    if ef and os.path.exists(os.path.join(ROOT, ef)):
        return os.path.join(ROOT, ef)
    hits = sorted(glob.glob(os.path.join(ROOT, "battles", battle_id + "_*.json")))
    if not hits:
        raise AdapterError(f"{battle_id}: không có battles/{battle_id}_*.json")
    return hits[0]


def base_battle(battle_id):
    return copy.deepcopy(_json(base_battle_path(battle_id)))


def scene_pair(battle_id, scene_id):
    """(director scene plan, literary scene) for one scene id."""
    plan = next((s for s in director_doc(battle_id).get("scenes", []) if s["id"] == scene_id), None)
    lit = next((s for s in literary_doc(battle_id).get("scenes", []) if s["id"] == scene_id), None)
    if plan is None and lit is None:
        raise AdapterError(f"{battle_id}: không tìm thấy cảnh {scene_id}")
    return plan or {}, lit or {}


@functools.lru_cache(maxsize=None)
def _char_asset_exists(nv):
    return os.path.exists(os.path.join(ROOT, "engine", "assets", "characters", nv + ".py"))


def _presets():
    from .background import PRESETS
    return PRESETS


# --------------------------------------------------------------------------- text
def _nfc(s):
    return unicodedata.normalize("NFC", s or "")


NEG_WORDS = ("không", "chưa", "tránh", "chẳng", "thay vì", "bỏ qua")
_L = r"0-9A-Za-zÀ-ỹ"
FALSE_POS = ("đánh cá", "đánh bắt", "người đánh", "nhạc rút", "rút khỏi khung", "truyền", "vây quanh bếp",
             "chiều sâu", "chiều cao", "chiều dài", "chiều rộng")


def _clauses(text):
    out = []
    for c in re.split(r"[,.;:/\n()]|\s–\s", _nfc(text).lower()):
        for fp in FALSE_POS:
            c = c.replace(fp, " " * len(fp))
        if c.strip():
            out.append(c)
    return out


def _hits(clause, key):
    return [m.start() for m in re.finditer(r"(?<![" + _L + r"])" + re.escape(key) + r"(?![" + _L + r"])", clause)]


def _neg_before(clause, i):
    return any(re.search(r"(?<![" + _L + r"])" + n + r"(?![" + _L + r"])", clause[:i]) for n in NEG_WORDS)


def mentions(text, *keys):
    """True when a key occurs (whole words) in some clause without a preceding negation."""
    for clause in _clauses(text):
        for k in keys:
            if any(not _neg_before(clause, i) for i in _hits(clause, k)):
                return True
    return False


def negated(text, *keys):
    """True when a key occurs after a negation word in the same clause."""
    for clause in _clauses(text):
        for k in keys:
            if any(_neg_before(clause, i) for i in _hits(clause, k)):
                return True
    return False


GRAPHIC_START = ("chữ", "tên", "dòng", "mốc", "bảng", "các bảng", "thẻ", "nhãn", "năm")
TRANSITION_START = ("hòa tan sang", "hòa sang", "chuyển sang", "cắt sang", "chuyển sáng sang", "dời sang")
STOP_CAPS = {
    "chữ", "tên", "dòng", "mốc", "cắt", "hình", "cận", "toàn", "góc", "chuyển", "hòa", "mặt",
    "các", "bảng", "cờ", "máy", "khung", "người", "một", "hai", "ba", "lão", "trinh", "ánh",
    "màu", "nền", "lớp", "bóng", "trở", "thẻ", "nhãn", "không", "mở", "đặt", "sau", "trước",
    "khi", "ngày", "sáng", "chiều", "đêm", "hoàng", "tiếng", "những", "đoàn", "quân", "thuyền",
    "từ", "về", "dấu", "cả", "giữa", "trên", "dưới", "kết", "dời", "minh", "lược", "biểu",
    "đồ", "lá", "bàn", "chén", "bát", "gió", "sương", "mây", "nắng", "tướng", "vua", "thượng",
    "bản", "nước", "triều", "thủy",
}
YEAR = re.compile(r"(?<![\w/])(\d{3,4}(?:\s*[/–-]\s*\d{3,4})?)(?![\w/])")


def display_tokens(beat_text, whitelist):
    """Proper names and years a graphic beat asks to show (never free prose)."""
    text = _nfc(beat_text)
    out = []
    for w in sorted(whitelist, key=len, reverse=True):
        if w and re.search(r"(?<![" + _L + r"])" + re.escape(w) + r"(?![" + _L + r"])", text) \
                and not any(w in o for o in out):
            out.append(w)
    words = re.findall(r"[" + _L + r"]+|[^\s" + _L + r"]", text)
    run = []

    def flush():
        if len(run) >= 2:
            name = " ".join(run)
            if not any(name in o or o in name for o in out):
                out.append(name)
        run.clear()

    for w in words:
        cap = w[:1].isupper() and w[:1].isalpha() and not re.match(r"K\d\d$", w)
        if cap and not (not run and w.lower() in STOP_CAPS):
            run.append(w)
        else:
            flush()
    flush()
    years = [y.replace(" ", "") for y in YEAR.findall(text)]
    ordered = sorted(out, key=lambda s: text.find(s)) + [y for y in years if y not in out]
    return ordered[:4]


def _whitelist(doc):
    names = set()
    for part in re.split(r"[;,]", _nfc(doc.get("pronunciation", ""))):
        part = part.strip().rstrip(".")
        if part and not part.lower().startswith("năm ") and part[:1].isupper():
            names.add(part)
    chars = _data("characters")
    for a in doc.get("asset_ids", []):
        if a in chars:
            names.add(chars[a]["ten"].split("(")[0].strip())
    return names


SURNAMES = {"ngô", "trần", "lê", "lý", "nguyễn", "đinh", "phùng", "mai", "triệu", "khúc", "dương", "lưu",
            "hồ", "phạm", "đỗ", "bùi", "hoàng", "vũ", "võ", "đặng", "trưng", "quang", "tô", "mã", "thoát",
            "sầm", "phạm", "đoàn", "tống", "hầu", "cao", "trương", "vương", "chu", "liễu", "mộc", "toa"}


def _name_variants(ten):
    base = ten.split("(")[0].strip()
    words = base.split()
    out = {base}
    if len(words) >= 3:
        if words[0].lower() in SURNAMES:
            out.add(" ".join(words[-2:]))       # Trần Hưng Đạo -> Hưng Đạo
        else:
            out.add(" ".join(words[:2]))        # Lão ngư Bạch Đằng -> Lão ngư
    return {v for v in out if len(v) >= 4}


def tod_from_light(text, default):
    t = _nfc(text).lower()
    if mentions(t, "đêm", "đuốc", "trăng", "khuya"):
        return "night"
    if mentions(t, "hoàng hôn", "cuối ngày", "chiều tà", "chiều muộn", "chạng vạng", "chiều"):
        return "dusk"
    if mentions(t, "bình minh", "rạng", "sớm", "rạng đông"):
        return "dawn"
    if mentions(t, "trưa", "nắng gắt"):
        return "noon"
    if mentions(t, "sáng", "nắng", "ngày"):
        return "morning" if default in ("night", "dusk") else default
    return default


SYMBOLIC_WORDS = ("giao tranh", "giao chiến", "xung đột", "đánh", "tấn công", "công thành", "vây", "rút",
                  "tháo chạy", "truy", "tên bay", "bắn", "chuyển động", "hành quân", "tiến quân", "xung phong",
                  "đội hình", "trống trận", "khói", "đột kích", "phục kích", "áp sát", "dàn trận")
DEPICT_WORDS = ("ra đánh", "đánh vào", "đánh úp", "đánh tan", "tấn công", "xông", "giao chiến", "giao tranh",
                "mắc cọc", "vỡ mạn", "nghiêng", "phóng hỏa", "đốt thuyền", "bắn tên", "rút chạy", "tháo chạy",
                "truy kích", "vây đánh", "công thành", "phá thành", "xung phong", "áp sát", "đâm", "chìm")
SYMBOLIC_MARKS = ("tượng trưng", "biểu trưng", "mờ", "xa", "che", "bóng", "ẩn", "khói che")
# Lời dẫn nói tới quân ta đang có mặt/hành tiến (cảnh cắm cờ, không dàn dựng) → đưa đạo quân phe A lên hình
MARCH_VERSION = "march-1"
MARCH_NARRATION = ("người lính", "nghĩa quân", "đạo quân", "đoàn quân", "hành quân", "tiến quân", "tiến ra",
                   "binh lính", "quân lính", "quân lam sơn", "quân ta", "đại quân")
ARMY_WORDS = ("đoàn thuyền", "chiến thuyền", "thuyền chiến", "lâu thuyền", "thuyền lớn", "thuyền nhẹ", "đội hình",
              "đạo quân", "binh", "quân đội", "đoàn quân", "hàng quân", "hai phía", "đối phương", "trại", "doanh",
              "đồn", "đội quân", "thủy quân", "quân thủy", "kỵ", "voi chiến", "thuyền việt", "thuyền nam hán")
ARMY_RE = re.compile(r"(?<![" + _L + r"])quân(?! sĩ| lính| phục| y)(?![" + _L + r"])")
CAP2_LIMITS = ("không mô phỏng", "không dựng trận", "không diễn trận", "không tái hiện trận", "không dựng giao tranh",
               "không diễn giao tranh", "không mô tả giao tranh", "không dựng cảnh giao", "không dựng hành vi chiến")
GENERALS = ("các tướng", "tướng lĩnh", "vị tướng", "chư tướng", "bộ tướng")
SOLDIERS = ("người lính", "quân sĩ", "lính", "người vót", "đồng đội", "người chèo", "trinh sát viên")
EXTRAS = ("một người", "nhóm người", "người bị mệt", "người trẻ", "mấy người", "vài người")
MILITARY = ("quân", "lính", "tướng", "trận", "binh", "doanh", "trại", "giáp")
CIVILIANS = ("người dân", "dân", "làng", "trẻ", "chợ", "người mang", "người thân", "dân làng")
# Nhịp hình nói tới đám đông/nhiều nhóm người: cảnh không giao tranh cần đông người hơn một cụm 5 người
CROWD_VERSION = "crowd-1"
CROWD = ("nhóm người", "vòng người", "hàng người", "đoàn người", "đám đông", "đám người", "dòng người", "những người",
         "nhiều người", "các hàng", "người tập hợp", "dân chúng", "người dân", "dân làng", "gánh hàng", "chợ",
         "dân đứng", "dân bước", "người chờ")


# --------------------------------------------------------------------------- analysis
def _rel(ms, scene_start_ms):
    return round((ms - scene_start_ms) / 1000.0, 3)


def _scene_times(plan, lit):
    if plan.get("start_ms") is not None:
        s0, s1 = plan["start_ms"], plan["end_ms"]
    else:
        s0, s1 = int(round(lit["start"] * 1000)), int(round(lit["end"] * 1000))
    if s1 <= s0:
        raise AdapterError(f"{plan.get('id') or lit.get('id')}: thời lượng cảnh ≤ 0")
    return s0, s1


def _cues(plan, lit, s0):
    cues = []
    for c in plan.get("voice_cues") or []:
        cues.append(dict(id=c.get("vid"), speaker=c.get("speaker", ""), t0=_rel(c["start_ms"], s0),
                         t1=_rel(c["end_ms"], s0), text=c.get("text", ""), label=c.get("label", "")))
    if not cues:
        for i, ln in enumerate(lit.get("lines") or []):
            cues.append(dict(id=f"{lit.get('id')}-L{i + 1:02d}", speaker=ln.get("speaker", ""),
                             t0=round(ln["start"] - s0 / 1000.0, 3), t1=round(ln["end"] - s0 / 1000.0, 3),
                             text=ln.get("text", ""), label=ln.get("label", "")))
    return sorted(cues, key=lambda c: c["t0"])


def _shots(plan, lit, s0, dur):
    shots = []
    for b in plan.get("beats") or []:
        for sh in b.get("shots") or []:
            shots.append(dict(id=sh.get("id"), t0=_rel(sh["start_ms"], s0), t1=_rel(sh["end_ms"], s0),
                              camera=sh.get("camera", "wide"), move=sh.get("move", "lock"),
                              intent=b.get("intent", "context"), beat_text=_nfc(b.get("source_beat", "")),
                              beat_id=b.get("id"), cut_in=sh.get("cut_in", "cut"),
                              speakers=sh.get("visible_dialogue_candidates") or []))
    if not shots:   # literary scene only: one shot per written beat
        beats = lit.get("beats") or ["Toàn cảnh"]
        n = len(beats)
        for i, bt in enumerate(beats):
            shots.append(dict(id=f"{lit.get('id')}-C{i + 1:02d}", t0=round(dur * i / n, 3),
                              t1=round(dur * (i + 1) / n, 3),
                              camera=lit.get("camera", "wide") if i == 0 else ("medium" if i % 2 else "wide"),
                              move="slow_reframe", intent="context", beat_text=_nfc(bt),
                              beat_id=f"{lit.get('id')}-B{i + 1:02d}", cut_in="cut", speakers=[]))
    shots.sort(key=lambda s: s["t0"])
    for s in shots:
        s["t0"] = max(0.0, min(s["t0"], dur))
        s["t1"] = max(s["t0"], min(s["t1"], dur))
    return [s for s in shots if s["t1"] - s["t0"] > 0.05]


def _is_graphic_text(bt):
    bt = bt.lower().strip()
    return bt.startswith(GRAPHIC_START) or bool(re.match(r"(cắt|chuyển) sang \d{3,4}", bt))


def _is_graphic(shot):
    return shot["intent"] == "graphic" or _is_graphic_text(shot["beat_text"])


def _is_map_text(bt):
    """A beat that IS a map insert ("Bản đồ ước lệ: ..."), not a map seen in the world."""
    low = _nfc(bt).lower().strip()
    return bool(re.match(r"(bản đồ|lược đồ|sơ đồ|trên bản đồ)", low)) and not negated(low, "bản đồ")


def _action_clauses(beats):
    """Clauses that describe what is SEEN in the world (not cards, maps or transitions)."""
    out = []
    for bt in beats:
        low = _nfc(bt).lower().strip()
        if _is_graphic_text(low) or _is_map_text(low):
            continue
        for c in _clauses(low):
            if c.strip().startswith(TRANSITION_START):
                continue
            out.append(c)
    return out


def _teams_in(text, base):
    """Teams ('A'/'B') a text names, through each team's kit 'phe' and name."""
    kits = _data("kits")
    low = _nfc(text).lower()
    found = set()
    for team, kit in _team_kits(base).items():
        k = kits.get(kit, {})
        names = {p.strip().lower() for p in re.split(r"[,;(]", k.get("phe", "")) if p.strip()}
        names |= {w.strip().lower() for w in re.split(r"[–-]", k.get("ten", "").replace("Quân ", "")) if len(w.strip()) > 2}
        if team == "A":
            names |= {"việt", "ta"}
        if any(re.search(r"(?<![" + _L + r"])" + re.escape(n) + r"(?![" + _L + r"])", low) for n in names if n):
            found.add(team)
    return found


def analyse_scene(battle_id, plan, lit):
    """Everything the builder needs to know about one scene, as plain data."""
    doc = literary_doc(battle_id)
    s0, s1 = _scene_times(plan, lit)
    dur = round((s1 - s0) / 1000.0, 3)
    label = plan.get("label") or lit.get("label") or "historical"
    beats = [b.get("source_beat", "") for b in plan.get("beats") or []] or list(lit.get("beats") or [])
    beats = [_nfc(b) for b in beats]
    light = _nfc(lit.get("light") or plan.get("source_light") or "")
    audio = _nfc(lit.get("audio_direction") or plan.get("source_audio") or "")
    visual = " / ".join(beats)
    limits = _nfc(doc.get("historical_limits", ""))
    cues = _cues(plan, lit, s0)
    shots = _shots(plan, lit, s0, dur)
    chars = _data("characters")
    asset_ids = doc.get("asset_ids") or []
    warnings = []
    acts = _action_clauses(beats)
    act_text = " / ".join(acts)

    # performers: speakers with an asset, named characters SEEN in the beats, extras
    cast = []
    for c in cues:
        sp = c["speaker"]
        if re.fullmatch(r"NV\d{3}", sp or ""):
            if _char_asset_exists(sp):
                if sp not in cast:
                    cast.append(sp)
            elif f"{sp}: thiếu" not in " ".join(warnings):
                warnings.append(f"{sp}: thiếu engine/assets/characters/{sp}.py, dùng lính chung")
    for nv in asset_ids:
        if nv in chars and nv not in cast and _char_asset_exists(nv):
            if any(_hits(c, v.lower()) for v in _name_variants(chars[nv]["ten"]) for c in acts):
                cast.append(nv)
    speakers = {c["speaker"] for c in cues}
    performers = any(s not in ("", NARRATOR) for s in speakers)
    generals = 2 if mentions(act_text, *GENERALS) else 0
    soldiers = 2 if (GENERIC_SOLDIER in speakers or mentions(act_text, *SOLDIERS)) else 0
    civilians = 3 if mentions(act_text, *CIVILIANS) else 0
    if mentions(act_text, *EXTRAS) and not soldiers and not civilians:
        if mentions(act_text + " / " + _nfc(lit.get("audio_direction", "")).lower(), *MILITARY) or label != "dramatization":
            soldiers = 2
        else:
            civilians = 2
    staged = bool(cast) or performers or generals > 0 or soldiers > 0 or (
        label == "dramatization" and civilians > 0)

    # how much of the fighting may be shown
    lim = limits.lower()
    army = mentions(act_text, *ARMY_WORDS) or any(ARMY_RE.search(c) and not negated(c, "quân") for c in acts)
    level = 1 if (army or mentions(act_text, "cờ")) else 0
    symbolic = mentions(act_text, *SYMBOLIC_WORDS)
    depict_clauses = [c for c in acts if mentions(c, *DEPICT_WORDS)]
    if symbolic or depict_clauses:
        level = 2
    explicit = [c for c in depict_clauses if not mentions(c, *SYMBOLIC_MARKS)]
    if explicit and label == "historical" and not any(k in lim for k in CAP2_LIMITS):
        level = 3
    if label == "tradition":
        level = min(level, 2)
    if label == "uncertain":
        level = min(level, 1)
    combat_t0 = combat_t1 = None
    if level >= 3:
        cb = [s for s in shots if any(mentions(c, *DEPICT_WORDS) and not mentions(c, *SYMBOLIC_MARKS)
                                      for c in _action_clauses([s["beat_text"]]))]
        if cb:
            combat_t0 = min(s["t0"] for s in cb)
            combat_t1 = max(s["t1"] for s in cb)

    flags_kits = []
    for k in re.findall(r"\bK\d\d\b", visual):
        if k not in flags_kits and k in _data("kits"):
            flags_kits.append(k)
    wants_flags = mentions(act_text, "cờ") or bool(flags_kits)
    map_beats = [b for b in beats if _is_map_text(b)]
    map_text = " / ".join(map_beats).lower()
    map_ok = bool(map_beats)
    arrows_ok = map_ok and label in ("historical", "dramatization") and mentions(map_text, "mũi tên", "hướng tiến",
                                                                                 "đường tiến", "hướng quân")
    stakes_forbidden = bool(re.search(r"không (dựng|vẽ|hiển thị|đưa|minh họa|cho thấy)[^.;]{0,40}cọc", lim))
    stakes_ok = level >= 3 and mentions(act_text, "cọc") and not stakes_forbidden
    map_stakes = map_ok and mentions(map_text, "cọc")
    fire_ok = level >= 3 and mentions(act_text, "lửa", "cháy", "đốt", "phóng hỏa", "hỏa công")
    boat_near = staged and mentions(act_text, "thuyền", "mạn", "bến", "lên thuyền")
    narration = " / ".join(c["text"] for c in cues if c["speaker"] == NARRATOR).lower()
    march = (not army and level == 1 and not staged and label in ("historical", "dramatization")
             and mentions(narration, *MARCH_NARRATION))
    crowd = level < 3 and mentions(act_text, *CROWD)
    return dict(march=march, crowd=crowd,
        battle_id=battle_id, scene_id=plan.get("id") or lit.get("id"), start_ms=s0, end_ms=s1,
        duration=dur, label=label, setting=plan.get("setting") or lit.get("setting"), visual=visual,
        act_text=act_text, light=light, audio=audio, limits=limits, cues=cues, shots=shots, cast=cast,
        generals=generals, soldiers=soldiers, civilians=civilians if staged else 0, staged=bool(staged),
        dialogue=performers, level=level, army=bool(army), flags_kits=flags_kits, wants_flags=wants_flags,
        map_ok=map_ok, map_text=map_text, arrows_ok=arrows_ok, stakes_ok=stakes_ok, map_stakes=map_stakes,
        fire_ok=fire_ok, boat_near=boat_near, combat_t0=combat_t0, combat_t1=combat_t1,
        whitelist=sorted(_whitelist(doc)), warnings=warnings,
        generals_named=sorted({v for nv in asset_ids if nv in chars for v in _name_variants(chars[nv]["ten"])}),
    )


# --------------------------------------------------------------------------- layout
def _team_kits(base):
    kits = {}
    for g in base.get("groups", []):
        if g.get("kit") and not str(g.get("unit", "")).startswith("NV"):
            kits.setdefault(g["team"], g["kit"])
    for g in base.get("groups", []):
        kits.setdefault(g["team"], g.get("kit"))
    return kits


def _cap(unit, n):
    if unit.startswith("boat_"):
        return min(n, 6)
    if unit.startswith(("cav_", "elephant")) or unit == "general_horse":
        return min(n, 16)
    return min(n, 40)


def _water(base, preset):
    w = base.get("water")
    if w is None:
        w = _presets().get(preset, {}).get("water")
    return list(w) if w else None


def _pick_set_x(width, busy, prefer):
    best, score = prefer, -1e9
    for i in range(16):
        x = width * (0.12 + 0.76 * i / 15)
        d = min([abs(x - (a + b) / 2) - (b - a) / 2 for a, b in busy] or [99])
        s = min(d, 40) - 0.15 * abs(x - prefer)
        if s > score:
            best, score = x, s
    return round(best, 1)


def _r(v):
    return round(v, 2)


SEABANK_VERSION = "seabank-1"    # biển/sông phủ từ mép trước: người đi bộ đứng trên mặt nước → mở bờ gần/bờ xa (22/12, P18 T30)


def _seabank(groups, water):
    """Dải nước bắt đầu sát máy (vd. biển BC27 [0, 400]) mà có nhóm đi bộ (vai diễn, lính, cờ) đứng trong dải đó:
    nhóm gần → bờ gần (mép nước lùi ra sau họ, vẽ bờ đất); nhóm sau hàng thuyền → bờ xa (nước dừng trước họ);
    nhóm lẫn giữa thuyền → về bờ gần. Thuyền bị lấn bờ được đẩy ra nước. Trả về (water, bank|None, đã_đổi)."""
    if not SEABANK_VERSION or not water or water[0] >= 3:
        return water, None, False
    z0, z1 = water
    boats = [g for g in groups if str(g["unit"]).startswith("boat_") and g.get("count", 0) > 0]
    foot = [g for g in groups if not str(g["unit"]).startswith("boat_") and g.get("count", 0) > 0]
    wet = [g for g in foot if g["area"][3] > z0 + 0.2 and g["area"][2] < z1 - 0.2]
    if not wet:
        return water, None, False
    bz1 = max([g["area"][3] for g in boats], default=None)
    far = [g for g in wet if bz1 is not None and g["area"][2] >= bz1 + 2.0]
    near = [g for g in wet if g not in far]
    shore, fz = None, None
    if near:
        close = [g["area"][3] for g in near if g["area"][2] < 8.0]
        shore = max(4.0, (max(close) if close else 3.4) + 1.2)
        for g in near:
            if g["area"][2] >= 8.0:          # đứng giữa hàng thuyền: đưa về dải bờ gần
                g["area"] = [g["area"][0], g["area"][1], _r(max(1.0, shore - 3.0)), _r(shore - 0.6)]
        for g in boats:
            if g["area"][2] < shore + 1.5:
                d = shore + 1.5 - g["area"][2]
                g["area"] = [g["area"][0], g["area"][1], _r(g["area"][2] + d), _r(g["area"][3] + d)]
    if far:
        fz = min(g["area"][2] for g in far) - 1.5
        lo = max([g["area"][3] for g in boats] + [shore or z0]) + 2.0
        if fz < lo:                          # bờ xa quá sát thuyền: lùi cả nhóm ra sau
            d = lo - fz
            for g in far:
                g["area"] = [g["area"][0], g["area"][1], _r(g["area"][2] + d), _r(g["area"][3] + d)]
            fz = lo
    return [_r(shore if shore is not None else z0), _r(fz if fz is not None else z1)], shore, True


def build_layout(ana, base, preset):
    """World groups, props and named spots for the scene."""
    width = base.get("width", 400)
    water = _water(base, preset)
    kits = _team_kits(base)
    kit_a = kits.get("A") or "K10"
    groups, spots = [], {}
    level = ana["level"]
    near_busy = []
    noboat = False
    march = ana.get("march") and level >= 1
    if level >= 2 or (level >= 1 and ana["army"]) or march:
        for g in base.get("groups", []):
            g = copy.deepcopy(g)
            if march and not ana["army"] and g["team"] != "A":
                continue        # lời dẫn chỉ nói quân ta hành tiến: không dựng đạo quân đối phương
            if g["unit"].startswith("NV") and (ana["staged"] or level < 3):
                continue
            if g["unit"] == "flag" and ana["flags_kits"]:
                continue
            if g["unit"].startswith("boat_") and not water:
                noboat = True   # bối cảnh không có dải nước (vd. T35 ở BC36): không đặt thuyền trên cỏ
                continue
            g["count"] = _cap(g["unit"], g["count"])
            if level < 3:
                g.pop("appear", None)
            groups.append(g)
            if g["area"][2] < 10:
                near_busy.append((g["area"][0], g["area"][1]))
    quiet = level <= 1 and not any(g["unit"].startswith("boat_") or g["count"] > 3 for g in groups)
    prefer = width * 0.55
    xs = [(g["area"][0] + g["area"][1]) / 2 for g in groups if g["team"] == "A" and not g["id"].startswith("amb")]
    if xs:
        prefer = sum(xs) / len(xs)
    x_set = _pick_set_x(width, near_busy, prefer)
    # quiet life: a few dugouts on the water or walkers on land
    if quiet:
        boats = bool(water and water[1] - water[0] > 6)
        amb_dir = 1
        if ana["staged"]:       # background life behind a staged set: spread thin, as before
            if boats:
                zc = water[0] + min(10.0, (water[1] - water[0]) * 0.35)
                area = [_r(width * 0.18), _r(width * 0.62), _r(zc), _r(zc + 9)]
            elif STAGEAMB_VERSION:
                # dân đi lại đứng lệch một bên dàn cảnh và đi ra xa, không cắt ngang sau lưng vai đang nói
                # (21/12, báo cáo P42 T66-S10: người nhỏ chồng lên thân tướng áo xanh)
                if x_set + 52.0 <= width - 6.0:
                    area = [_r(x_set + 16.0), _r(x_set + 34.0), 18, 24]
                else:
                    area, amb_dir = [_r(max(6.0, x_set - 34.0)), _r(max(8.0, x_set - 16.0)), 18, 24], -1
            else:
                area = [_r(width * 0.3), _r(width * 0.62), 18, 24]
        else:                   # landscape: one readable cluster beside the set, so a wide shot has a subject
            x0 = min(max(x_set + 5.0, 4.0), width - 30.0)
            if boats:
                zc = water[0] + min(4.0, (water[1] - water[0]) * 0.25)
                area = [_r(x0), _r(x0 + 26.0), _r(zc), _r(zc + 4)]
            else:
                area = [_r(x0), _r(x0 + 14.0), 5.0, 8.5]
        if boats:
            groups.append(dict(id="amb_ghe", team="A", kit=CIVIL_KIT, unit="boat_dugout",
                               count=2 if ana["staged"] else 3, rows=1, area=area, facing=1,
                               jitter=4 if ana["staged"] else 1.5))
        elif ana.get("crowd") and not ana["staged"]:
            # đám đông: ba cụm ở ba lớp sâu, để khung rộng có người ở tiền, trung và hậu cảnh
            x0 = min(max(x_set + 5.0, 26.0), width - 40.0)
            for j, (dx0, dx1, z0, z1, n) in enumerate(((0, 14, 5.0, 8.5, 6), (-24, -10, 9.0, 13.0, 5),
                                                       (18, 34, 14.0, 19.0, 5))):
                groups.append(dict(id=f"amb_dan{j or ''}", team="A", kit=CIVIL_KIT, unit="civilian", count=n,
                                   rows=1 if j else 2, area=[_r(x0 + dx0), _r(x0 + dx1), z0, z1],
                                   facing=1 if j % 2 == 0 else -1, jitter=1.4))
        else:
            g_amb = dict(id="amb_dan", team="A", kit=CIVIL_KIT, unit="civilian",
                         count=4 if ana["staged"] else 5, rows=1, area=area, facing=amb_dir,
                         jitter=3 if ana["staged"] else 1.2)
            if ana["staged"] and STAGEAMB_VERSION:
                g_amb["dir"] = amb_dir
            groups.append(g_amb)
    z_set = 2.2
    spots["set"] = (x_set, z_set)
    if ana["staged"]:
        n = len(ana["cast"])
        spacing = 2.3
        for i, nv in enumerate(ana["cast"]):
            x = x_set + (i - (n - 1) / 2) * spacing
            face = (1 if x <= x_set else -1) if n > 1 else (1 if n % 2 == 0 else -1)
            kit = _data("characters").get(nv, {}).get("kit") or kit_a
            if kit not in _data("kits"):        # vai không mang trang phục quân (vd. Kim Quy, kit "-")
                kit = CIVIL_KIT
            z = z_set + (0.35 if i % 2 else 0.0)
            groups.append(dict(id=f"cast_{nv}", team="A", kit=kit, unit=nv, count=1, rows=1,
                               area=[_r(x), _r(x), _r(z), _r(z)], facing=face, jitter=0))
        # Armed extras face OUTWARD (away from the cast) and keep more than their weapon's reach apart:
        # the rigs hold glaives and spears level and forward (reach measured on the idle sprites:
        # glaive 2.6 m, spear 2.2 m), so a blade can never point at or cross anyone's head.
        side = 1 if n % 2 == 0 else -1     # generals stand on this side of the cast, soldiers on the other
        half = max(n, 1) * spacing / 2
        near_two = None
        if ana["generals"]:
            e0 = x_set + side * (half + 1.4)
            groups.append(dict(id="cast_tuong", team="A", kit=kit_a, unit="general", count=ana["generals"], rows=1,
                               area=[_r(e0), _r(e0 + side * REACH_GAP["general"] * ana["generals"]),
                                     _r(z_set + 0.5), _r(z_set + 0.9)], facing=side, jitter=0.0))
            near_two = e0 + side * REACH_GAP["general"] * 0.5
        far = half + 1.6
        if ana["soldiers"]:
            e1 = x_set - side * far
            groups.append(dict(id="cast_linh", team="A", kit=kit_a, unit="spear", count=ana["soldiers"], rows=1,
                               area=[_r(e1), _r(e1 - side * REACH_GAP["spear"] * ana["soldiers"]),
                                     _r(z_set + 0.6), _r(z_set + 1.0)], facing=-side, jitter=0.0))
            if near_two is None:
                near_two = e1 - side * REACH_GAP["spear"] * 0.5
            far += REACH_GAP["spear"] * ana["soldiers"] + 2.6     # clear of the last spear point
        if n == 0:
            spots["set"] = (_r(x_set + side * 1.1), z_set)
        elif n == 1 and near_two is not None:     # "two-shot" = the performer and the nearest extra
            spots["two"] = (_r((x_set + near_two) / 2), z_set)
        if ana["civilians"]:
            x = x_set - side * (far + 1.0)
            groups.append(dict(id="cast_dan", team="A", kit=CIVIL_KIT, unit="civilian", count=ana["civilians"],
                               rows=1, area=[_r(x), _r(x - side * 3.5), _r(z_set + 2.2), _r(z_set + 3.2)],
                               facing=side, jitter=0.4))
            if TWOSPOT_VERSION and n == 1 and "two" not in spots:
                # khung đôi = vai diễn + người dân gần nhất; trước đây máy đặt ngay vai diễn, người dân
                # gần nhất rơi ở mép khung, cắt nửa thân (21/12, báo cáo P22 T35-S05 ~2040 s)
                spots["two"] = (_r((x_set + x) / 2), z_set)
        if n == 0 and "two" not in spots and stagecast_on(ana.get("battle_id")):
            # stagecast-1: không vai có tên → khung đôi là hai người lính (hoặc dân) gần nhất, không phải điểm bối cảnh
            g2 = next((g for g in groups if g["id"] == ("cast_linh" if ana["soldiers"] else "cast_dan")), None)
            if g2:
                a0, a1 = g2["area"][0], g2["area"][1]
                if g2["count"] >= 2 and g2["id"] == "cast_linh":
                    a1 = a0 + (a1 - a0) / max(1, g2["count"] - 1)     # hai người đầu hàng
                spots["two"] = (_r((a0 + a1) / 2), z_set)
        if ana.get("crowd"):
            # vòng người phía sau vai diễn và một cụm xa: cảnh tập hợp không còn trống
            groups.append(dict(id="crowd_sau", team="A", kit=CIVIL_KIT, unit="civilian", count=7, rows=2,
                               area=[_r(x_set - 7.0), _r(x_set + 7.0), _r(z_set + 4.5), _r(z_set + 6.5)],
                               facing=-1 if side > 0 else 1, jitter=0.6))
            groups.append(dict(id="crowd_xa", team="A", kit=CIVIL_KIT, unit="civilian", count=6, rows=1,
                               area=[_r(x_set + side * 10.0), _r(x_set + side * 22.0), _r(z_set + 9.0),
                                     _r(z_set + 13.0)], facing=-side, jitter=1.2))
        if ana["boat_near"] and water and water[1] < 300:
            zb = water[0] + 2.0
            kit = _data("characters").get(ana["cast"][0], {}).get("kit", CIVIL_KIT) if ana["cast"] else CIVIL_KIT
            groups.append(dict(id="set_thuyen", team="A", kit=kit, unit="boat_dugout", count=1, rows=1,
                               area=[_r(x_set + 6.5), _r(x_set + 6.5), _r(zb), _r(zb)], facing=-1, jitter=0))
    # flags: one group per kit, far apart so two sides never share a frame
    flag_kits = list(ana["flags_kits"])
    if ana["wants_flags"] and not flag_kits:
        flag_kits = [k for k in (kits.get("A"), kits.get("B")) if k and k != CIVIL_KIT]
        if not mentions(ana["act_text"], "hai phía", "hai bên", "đối lập", "hai màu", "hai sắc", "đối phương"):
            flag_kits = flag_kits[:1]
    zf = (water[0] - 1.6) if water and water[0] > 3 else 4.0
    nf = len(flag_kits[:3])
    for i, k in enumerate(flag_kits[:3]):
        if nf > 1:
            xf = width * (0.2 + 0.6 * i / (nf - 1))
            if abs(xf - x_set) < 18:
                xf += 26
        elif march and xs:
            xf = sum(xs) / len(xs)      # cờ đi giữa đạo quân hành tiến, không đứng riêng một góc đồng
        else:
            xf = x_set + (9 if ana["staged"] else 0)
        team = "B" if k == kits.get("B") else "A"
        groups.append(dict(id=f"co_{k}", team=team, kit=k, unit="flag", count=3, rows=1,
                           area=[_r(xf - 2.2), _r(xf + 2.2), _r(max(0.8, zf - 0.6)), _r(max(1.2, zf))],
                           facing=1 if team == "A" else -1, jitter=0.2))
    bank = None    # the estuary preset leaves the near shore as a flat wash: give it an earthen bank
    if water and ana["staged"]:
        bank = min(water[0], spots["set"][1] + 3.2)
    elif water and water[0] > 3:
        bank = water[0]
    if noboat:
        ana["noboat"] = True
    water, sb, changed = _seabank(groups, water)
    if changed:
        ana["seabank"] = True
        if sb is not None:
            bank = sb
    return dict(groups=groups, spots=spots, width=width, water=water, flag_kits=flag_kits[:3],
                bank=bank, kit_a=kit_a)


# --------------------------------------------------------------------------- events
def _group_center(g):
    a = g["area"]
    return (a[0] + a[1]) / 2, (a[2] + a[3]) / 2


def _is_actor(gid):
    return gid.startswith(("cast_", "co_", "set_"))


def _ambient_events(layout, dur, level):
    ev = []
    width = layout["width"]
    for g in layout["groups"]:
        gid, unit = g["id"], g["unit"]
        cx, cz = _group_center(g)
        if _is_actor(gid):
            ev.append(dict(t=0.01, type="order", group=gid, order="hold", keep=False, shoot=False))
        elif unit.startswith("boat_"):
            drift = (6 + (zlib.crc32(gid.encode()) % 7)) * g.get("facing", 1)
            to = [_r(min(width - 10, max(10, cx + drift * max(1.0, dur / 30)))), _r(cz)]
            ev.append(dict(t=0.01, type="order", group=gid, order="move", to=to, speed=0.12))
        elif gid.startswith("amb_"):
            ev.append(dict(t=0.01, type="order", group=gid, order="move",
                           to=[_r(cx + 0.27 * dur * g.get("dir", 1)), _r(cz)], speed=0.45))
        else:
            ev.append(dict(t=0.01, type="order", group=gid, order="hold", shoot=False, accuracy=0))
    if level == 2:
        # symbolic engagement: blocks close in slowly and spar without casualties
        a = [g for g in layout["groups"] if g["team"] == "A" and not _is_actor(g["id"]) and not g["id"].startswith("amb_")]
        b = [g for g in layout["groups"] if g["team"] == "B" and not _is_actor(g["id"])]
        if a and b:
            ax = sum(_group_center(g)[0] for g in a) / len(a)
            bx = sum(_group_center(g)[0] for g in b) / len(b)
            mid = (ax + bx) / 2
            t1, t2 = round(dur * 0.18, 2), round(dur * 0.45, 2)
            for g in a + b:
                if g["unit"].startswith("elephant") or g["unit"] in ("archer", "crossbow", "musket", "flag",
                                                                     "general", "cav_archer"):
                    continue
                cx, cz = _group_center(g)
                ev.append(dict(t=t1, type="order", group=g["id"], order="advance", to=[_r(cx + (mid - cx) * 0.55), _r(cz)],
                               speed=0.55, accuracy=0))
                if not g["unit"].startswith("boat_"):
                    ev.append(dict(t=t2, type="order", group=g["id"], order="fight", power=0.0, seek=14.0))
    return ev


def _combat_scenes(battle_id):
    doc = director_doc(battle_id)
    lits = {s["id"]: s for s in literary_doc(battle_id).get("scenes", [])}
    out = []
    for s in doc.get("scenes", []):
        try:
            if analyse_scene(battle_id, s, lits.get(s["id"], {}))["level"] >= 3:
                out.append(s["id"])
        except AdapterError:
            pass
    return out


ATTACK = ("volley", "cannon", "ignite", "kill")


def _no_casualty(e):
    """Casualty policy: nobody is shown dying; boats may still ground, burn and break up."""
    e = dict(e)
    if e["type"] == "volley":
        e["hit"] = 0.0
    elif e["type"] == "cannon":
        e["hits"] = 0
    elif e["type"] == "order":
        e["accuracy"] = 0
        if e.get("order") in ("charge", "fight", "attack"):
            e["power"] = 0.0
    return e


def _depicted_events(ana, base, layout, dur):
    """Base events for this scene's share of the battle, aligned to the screenplay's combat beat."""
    evs = sorted(base.get("events", []), key=lambda e: e["t"])
    if not evs:
        return 0.0, [], (lambda t: t), []
    keep = {g["id"] for g in layout["groups"]}
    is_attack = lambda e: e["type"] in ATTACK or (e["type"] == "order" and e.get("order") in ("charge", "fight", "flee"))
    ta_all = next((e["t"] for e in evs if is_attack(e)), evs[0]["t"])
    last = max(e["t"] for e in evs)
    combat = _combat_scenes(ana["battle_id"]) or [ana["scene_id"]]
    i = combat.index(ana["scene_id"]) if ana["scene_id"] in combat else 0
    n = len(combat)
    seg = (last - ta_all) / n
    ta, tb = ta_all + seg * i, ta_all + seg * (i + 1) + (4.0 if i == n - 1 else 0)
    c0 = ana["combat_t0"] if ana["combat_t0"] is not None else dur * 0.25
    c1 = ana["combat_t1"] if ana["combat_t1"] is not None else dur * 0.85
    lead = min(c0 + 2.0, dur * 0.6)
    if ta >= lead:
        offset, delay = round(ta - lead, 3), 0.0
    else:
        offset, delay = 0.0, lead - ta
    k = min(2.5, max(0.8, (c1 - lead) / max(1.0, tb - ta)))

    def tmap(t):
        return t + delay if t <= ta else ta + delay + (t - ta) * k

    out = []
    for e in evs:
        if e["t"] > tb and i < n - 1:
            continue
        if e["type"] == "kill":
            continue
        if e["type"] == "ignite" and not ana["fire_ok"]:
            continue
        grp = e.get("group")
        gl = [g for g in (grp if isinstance(grp, list) else [grp]) if g in keep]
        if not gl or (e.get("target") and e["target"] not in keep):
            continue
        e = _no_casualty(e)
        e["group"] = gl if isinstance(grp, list) else gl[0]
        if e["type"] == "volley" and not ana["fire_ok"]:
            e["fire"] = False
        e["t"] = round(tmap(e["t"]), 3)
        if e["t"] < offset + dur - 0.05:
            out.append(e)
    tide = [[round(tmap(t), 3), v] for t, v in (base.get("tide") or [[0, 1.0]])]
    if tide and tide[0][0] > 0:
        tide.insert(0, [0, tide[0][1]])
    return offset, out, tmap, tide


# --------------------------------------------------------------------------- camera
def _beat(t, angle, **kw):
    b = {"t": round(t, 3), "angle": angle}
    b.update({k: v for k, v in kw.items() if v is not None})
    return b


# Wide/high registers over a sparse field (a few flag bearers, a squad, a rider) used to frame people at
# 5-10 % of the frame height: an empty green screen.  The track zooms in until a standing figure is at least
# this fraction of H (FIGMIN_VERSION scopes the re-render to segments whose plan carries such a beat).
FIGMIN_VERSION = "figmin-2"
FIGMIN = {"set": 0.22, "vista": 0.2, "army": 0.15, "wide": 0.18, "near": 0.2}
SPARSE_COUNT = 24
# figmin-3 (22/12, máy 4 P11 T19-S05/S07/S08 "quân tí hon" ở khung rộng): các trận của phim chưa PASS — mức tối
# thiểu cao hơn, khung rộng kiểu cận (cu) không nhỏ hơn CU_MIN_S, khung rộng/trung không nhắm nhóm nào thì nhắm
# nhóm người gần nhất và phóng tới mức "open"
FIGMIN3_VERSION = "figmin-3"
FIGMIN3_BATTLES = frozenset({"T19"})     # P11 (máy 4 báo); trận khác chỉ thêm khi bị báo cùng lỗi
FIGMIN3 = dict(FIGMIN, open=0.2)       # giữ các mức cũ; thêm mức cho khung rộng/trung chưa nhắm ai
CU_MIN_S = 0.14


def figmin3_on(battle_id):
    return bool(FIGMIN3_VERSION) and battle_id in FIGMIN3_BATTLES


class _Planner:
    def __init__(self, ana, layout, script):
        self.ana, self.layout, self.script = ana, layout, script
        self.groups = {g["id"]: g for g in layout["groups"]}
        self.cast = [f"cast_{nv}" for nv in ana["cast"]]
        for extra in ("cast_tuong", "cast_linh"):
            if extra in self.groups:
                self.cast.append(extra)
        self.flags = [f"co_{k}" for k in layout["flag_kits"]]
        self.army = sorted((g for g in layout["groups"] if not _is_actor(g["id"]) and not g["id"].startswith("amb_")),
                           key=lambda g: (-g["unit"].startswith("boat_"), -g["count"]))
        self.boats = [g for g in self.army if g["unit"].startswith("boat_")]
        self.amb = [g for g in layout["groups"] if g["id"].startswith(("amb_", "set_"))]
        self.combat = ana["level"] >= 3
        w = layout["width"]
        if ana["staged"] or self.combat:
            xs = [layout["spots"]["set"][0]] if ana["staged"] else []
            xs += [_group_center(g)[0] for g in self.army[:3]] + [w * 0.32, w * 0.5, w * 0.68]
            self.vistas = [(x, 22.0, None) for x in xs]
        else:
            # landscape narration: look at something (life, troops, flags); one open vista for breath
            vs = []
            for g in self.amb + self.army[:3]:
                x, z = _group_center(g)
                vs.append((x, max(6.0, min(21.0, z + 2.0)), g["id"]))
            for f in self.flags[:2]:
                x, z = _group_center(self.groups[f])
                vs.append((x, max(6.0, z + 3.0), None))
            if vs:
                # khung "thở" nhắm giữa các cụm (thấy cả cờ lẫn người), không còn toàn cảnh trống (báo cáo P11)
                sx = layout["spots"]["set"][0]
                cx = sum(v[0] for v in vs) / len(vs)
                if min(abs(cx - v[0]) for v in vs) < 6.0:      # một cụm duy nhất: lùi về phía bối cảnh chính
                    cx = (cx + sx) / 2 if abs(cx - sx) >= 12.0 else cx - 12.0
                vs.append((cx, 14.0, None))
            else:
                vs.append((w * 0.5, 22.0, None))
            self.vistas = vs
        self.n = {}
        self.dir = 1
        self.fm = FIGMIN3 if figmin3_on(ana.get("battle_id")) else FIGMIN

    def rot(self, key, seq):
        i = self.n.get(key, 0)
        self.n[key] = i + 1
        return seq[i % len(seq)] if seq else None

    def flip(self):
        self.dir = -self.dir
        return self.dir

    def ref_for(self, kind):
        sx, sz = self.layout["spots"]["set"]
        if (kind in ("estab_set", "high_set") and not self.ana["cast"] and "two" in self.layout["spots"]
                and stagecast_on(self.ana.get("battle_id")) and self.ana["staged"]):
            # stagecast-1: không vai có tên → khung toàn/khung cao nhìn vào nhóm lính/dân, không vào khoảng đất trống
            sx = self.layout["spots"]["two"][0]
        if kind == "two":
            return self.layout["spots"].get("two", (sx, sz))
        if kind in ("detail_set", "estab_set"):
            return sx, sz
        if kind == "high_set":
            return sx, sz + 6.0
        v = self.rot("vista", self.vistas)
        self._vgid = v[2] if v else None
        return (v[0], v[1]) if v else None

    def _follow(self, near):
        """walkers drift: a shot aimed at an ambient group follows its middle member."""
        g = getattr(self, "_vgid", None)
        if near and g and g.startswith("amb_") and g in self.groups:
            return g, self.groups[g]["count"] // 2
        return None, None

    def _sparse(self, gid=None):
        """few bodies on the field: a vista of them would leave the frame mostly empty grass."""
        if gid:
            return self.groups.get(gid, {}).get("count", 0) < SPARSE_COUNT
        return sum(g["count"] for g in self.army) < 2 * SPARSE_COUNT

    def _min(self, b, frac):
        """minimum figure height (fraction of H) the track enforces on a wide/high register (FIGMIN)."""
        b["minfig"] = frac
        return b

    def shot(self, kind, t, subject=None, face=1, index=0):
        """(beat, ref) for a named shot kind."""
        b, ref = self._shot(kind, t, subject, face, index)
        k = kind
        if CLOSEVAR_VERSION and k in ("close", "react") and b.get("cu") and subject:
            # the same performer framed close again: alternate tighter (slow pull back, further aside) and looser
            # (drifting) set-ups, so repeated close-ups never cut back to an identical frame (21/12, P33 T53, P17)
            key = f"cv:{subject}:{index}"
            i = self.n.get(key, 0)
            self.n[key] = i + 1
            cu = dict(b["cu"])
            if i % 3 == 1:
                cu.update(s=cu["s"] * 1.18, eye=cu["eye"] - 0.02, side=cu.get("side", 0.0) * 1.7, push=-0.04)
            elif i % 3 == 2:
                cu.update(s=cu["s"] * 0.80, eye=cu["eye"] + 0.03, side=cu.get("side", 0.0) * 0.4,
                          push=0.02, drift=0.25 * self.dir)
            b["cu"] = cu
        if k == "high_set":
            self._min(b, self.fm["set"])
        elif k in ("high", "wide", "reveal") and (not self.combat or self._sparse()):
            # a vista over a sparse field: aim at the people/flags (the vista group, else the group nearest
            # the vista point) and zoom until they read; a group already framed in this register inside the
            # repeat window is skipped (same place, same size = a repeated shot)
            g0 = b.get("group")
            g = g0 if (g0 and self._fresh(k, g0, t)) else self._vista_group(k, t, ref, exclude=g0)
            if g:
                if g != g0:
                    b["group"], b["index"] = g, self.groups[g]["count"] // 2
                self._min(b, self.fm["vista" if k == "high" else "wide"])
            elif g0:            # the followed group was framed this way moments ago: look at the vista instead
                b.pop("group", None)
                b.pop("index", None)
        elif k in ("vista_medium", "boat_close", "flag_medium") and not self.combat and b.get("group") in self.groups \
                and not self.groups[b["group"]]["unit"].startswith("boat_"):
            self._min(b, self.fm["near"])
        elif k in ("army_wide", "group_high") and self._sparse(subject):
            self._min(b, self.fm["army"])
        if not b.get("cu") and b.get("angle") in ("low", "medium") and b.get("group") and self._tall_present():
            # riders/elephants in view keep their heads on low/medium shots of a group (P04 T05-S08)
            b["tallfit"] = True
        if self.fm is FIGMIN3 and k not in ("close", "react", "detail", "detail_set", "map"):
            cu = b.get("cu")
            if cu and b.get("angle") in ("wide", "medium", "high", "reveal") and cu.get("s", 1.0) < CU_MIN_S:
                b["cu"] = dict(cu, s=CU_MIN_S)
                b["fig3"] = True
            elif (not cu and not b.get("minfig") and b.get("angle") in ("wide", "medium", "high", "reveal", "low")
                  and (not self.combat or self._sparse())):
                g = b.get("group")
                if g not in self.groups or self.groups[g]["unit"].startswith("boat_"):
                    g = self._vista_group(k, t, ref or self.ref_for("wide"))
                if g and not self.groups[g]["unit"].startswith("boat_"):
                    if g != b.get("group"):
                        b["group"], b["index"] = g, self.groups[g]["count"] // 2
                    self._min(b, self.fm["open"])
                    b["fig3"] = True
        return b, ref

    def _tall_present(self):
        return any(g.get("count", 0) > 0 and (g.get("unit") in TALL_UNITS or g.get("unit") in _tall_cast_ids())
                   for g in self.groups.values())

    def _fresh(self, kind, g, t):
        return t - getattr(self, "_used", {}).get((kind, g), -1e9) >= REPEAT_WINDOW

    def _vista_group(self, kind, t, ref, exclude=None):
        g = getattr(self, "_vgid", None)
        cand = [g] if (g in self.groups and g != exclude) else []
        if ref:
            near = [x for x in self.groups.values() if x["count"] > 0 and x.get("area")
                    and not x["id"].startswith(("cast_", "set_"))]
            near.sort(key=lambda x: abs(0.5 * (x["area"][0] + x["area"][1]) - ref[0]))
            cand += [x["id"] for x in near if x["id"] not in (g, exclude)]
        return next((c for c in cand if self.groups[c]["count"] > 0 and self._fresh(kind, c, t)), None)

    def _shot(self, kind, t, subject=None, face=1, index=0):
        d = self.flip()
        if kind in ("wide", "reveal"):
            ref = self.ref_for(kind)
            near = bool(ref) and ref[1] < 22.0 and not self.ana["staged"] and not self.combat
            # a vista aimed at people/flags frames them at a readable size; the open vista stays wide
            zoom = (2.6 if kind == "wide" else 2.8) if near else (0.82 if kind == "wide" else 0.9)
            g, gi = self._follow(near)
            return _beat(t, kind, zoom=zoom, pan=[(-3 if near else -5) * d, (3 if near else 5) * d],
                         group=g, index=gi), ref
        if kind == "high":
            return _beat(t, "high", pan=[-3 * d, 3 * d]), self.ref_for(kind)
        if kind == "vista_medium":
            x, z = self.ref_for(kind)
            if z < 22.0 and not self.ana["staged"] and not self.combat:     # aimed at people/flags
                g, gi = self._follow(True)
                return _beat(t, "medium", zoom=2.6, height=4.5, anchor=0.62, pan=[-1.5 * d, 1.5 * d],
                             group=g, index=gi), (x, z)
            return _beat(t, "medium", zoom=1.45, height=8.5, anchor=0.6, pan=[-2.5 * d, 2.5 * d]), (x, min(z, 16.0))
        if kind == "estab_set":     # eye-level wide on the set, people small against the river
            return _beat(t, "wide", zoom=1.15, height=9.0, anchor=0.66, pan=[-3 * d, 3 * d],
                         cu={"s": 0.095, "eye": 0.55, "eye_h": 1.6, "push": 0.05}), self.ref_for(kind)
        if kind == "high_set":
            return _beat(t, "high", zoom=2.4, height=9.5, anchor=0.64, pan=[-1.5 * d, 1.5 * d]), self.ref_for(kind)
        if kind == "two":           # full two-shot at eye level
            return _beat(t, "medium", zoom=3.0, height=2.1, anchor=0.74, pan=[-0.45 * d, 0.45 * d],
                         cu={"s": 0.25, "eye": 0.38, "eye_h": 1.5, "push": 0.04, "drift": 0.35 * d}), self.ref_for(kind)
        if kind == "detail_set":    # a worker's hands: medium close-up of an unarmed extra (head always in frame)
            subj = subject or ("cast_dan" if "cast_dan" in self.groups else None)
            if subj:
                return _beat(t, "close", group=subj, index=0, zoom=6.0, height=1.65, anchor=0.78, pan=[0.4, 0.4],
                             cu={"s": 0.5, "eye": 0.37, "eye_h": 1.5, "push": 0.05, "side": 0.1}), None
            return self.shot("high_set", t)
        if kind == "close":         # medium close-up on the speaker, looking into the frame
            off = 0.55 * face
            return _beat(t, "close", group=subject, index=index, zoom=6.0, height=1.65, anchor=0.78,
                         pan=[off, off + 0.15 * d],
                         cu={"s": 0.52, "eye": 0.36, "eye_h": 1.5, "push": 0.05, "side": 0.11 * face}), None
        if kind == "react":         # listener, a little wider
            off = 0.45 * face
            return _beat(t, "close", group=subject, index=index, zoom=4.7, height=1.7, anchor=0.77,
                         pan=[off, off - 0.12 * d],
                         cu={"s": 0.42, "eye": 0.36, "eye_h": 1.5, "push": 0.04, "side": 0.13 * face}), None
        if kind == "group_close":
            return _beat(t, "close", group=subject, index=index, zoom=4.2, height=1.8, anchor=0.76,
                         pan=[-0.6 * d, 0.6 * d], cu={"s": 0.3, "eye": 0.4, "eye_h": 1.5, "drift": 0.5 * d}), None
        if kind == "flag":
            return _beat(t, "close", group=subject, index=1, zoom=3.1, height=2.4, anchor=0.62,
                         pan=[-0.8 * d, 0.8 * d],
                         cu={"s": 0.19, "eye": 0.55, "eye_h": 1.5, "push": 0.05, "drift": 0.6 * d}), None
        if kind == "flag_medium":
            return _beat(t, "medium", group=subject, index=1, zoom=2.0, height=4.0, anchor=0.64,
                         pan=[-1.5 * d, 1.5 * d]), None
        if kind == "army_wide":
            return _beat(t, "wide", group=subject, index=index, zoom=0.8, pan=[-6 * d, 6 * d]), None
        if kind == "group_medium":
            return _beat(t, "medium", group=subject, index=index, pan=[-3 * d, 3 * d]), None
        if kind == "group_low":
            return _beat(t, "low", group=subject, index=index, pan=[-2 * d, 2 * d]), None
        if kind == "group_high":
            return _beat(t, "high", group=subject, index=index, pan=[-3 * d, 3 * d]), None
        if kind == "boat_close":
            return _beat(t, "medium", group=subject, index=index, zoom=2.6, height=3.0, anchor=0.66,
                         pan=[-1.2 * d, 1.2 * d]), None
        raise AdapterError(f"unknown shot kind {kind}")

    def pick_army(self, key, pool=None):
        pool = pool or self.army[:4]
        g = self.rot(key, [x["id"] for x in pool])
        idx = self.n.get(key + "#", 0) % max(1, self.groups[g]["count"]) if g else 0
        self.n[key + "#"] = self.n.get(key + "#", 0) + 1
        return g, idx

    def kind_for(self, sh, i):
        ana = self.ana
        cam = sh["camera"]
        bt = sh["beat_text"].lower()
        if self.flags and ("cờ" in bt or re.search(r"\bk\d\d\b", bt)) and not _is_map_text(bt):
            mentioned = [f"co_{k}" for k in re.findall(r"\bK\d\d\b", sh["beat_text"]) if f"co_{k}" in self.groups]
            pool = mentioned or self.flags
            g = self.rot("flagbeat:" + (sh.get("beat_id") or ""), pool)
            return ("flag" if cam in ("close", "medium") or len(pool) > 1 else "flag_medium"), g, 1
        if self.combat and self.army:
            return self.combat_kind(cam, bt)
        if ana["staged"]:
            if cam == "wide":
                return "estab_set", None, 0
            if cam == "high":
                return "high_set", None, 0
            if cam == "close":
                for sp in sh["speakers"]:
                    gid = "cast_linh" if sp == GENERIC_SOLDIER else f"cast_{sp}"
                    if gid in self.groups:
                        return "close", gid, 0
                if mentions(bt, "giỏ", "bàn tay", "tay", "đồ", "bát", "chén", "vật", "món"):
                    return ("detail_set" if "cast_dan" in self.groups else "high_set"), None, 0
                if self.cast:
                    return "close", self.rot("castpick", self.cast), 0
            if "cast_dan" in self.groups and mentions(bt, "dân", "làng", "trẻ", "chợ"):
                return "group_close", "cast_dan", 0
            return "two", None, 0
        # narration over landscape: rotate so long scenes never hold one framing
        if sh["cut_in"] == "dissolve_candidate" and cam in ("wide", "high") and i > 0:
            return "reveal", None, 0
        if cam == "wide":
            return "wide", None, 0
        if cam == "high":
            if self.army:
                g, idx = self.pick_army("army_high")
                return "group_high", g, idx
            return "high", None, 0
        pool = []
        if self.army:
            pool.append("army")
        if self.flags:
            pool.append("flag")
        if self.amb:
            pool.append("amb")
        pool += ["vista_medium", "high" if cam == "close" else "wide"]
        pick = self.rot("landpool", pool)
        if pick == "army":
            g, idx = self.pick_army("armypick")
            return ("group_low" if cam == "low" else "group_medium"), g, idx
        if pick == "flag":
            return "flag_medium", self.rot("flagpick", self.flags), 1
        if pick == "amb":
            g = self.rot("ambpick", [x["id"] for x in self.amb])
            return "boat_close", g, self.n.get("ambidx", 0) % self.groups[g]["count"]
        return pick, None, 0

    def combat_kind(self, cam, bt=""):
        """Rotate wide / medium / close registers over the depicted battle (boats, foot, commander, flags)."""
        if cam in ("wide", "high"):
            g, idx = self.pick_army("combat_wide", self.boats[:2] or self.army[:2])
            k = self.rot("combat_wide_k", ["army_wide", "group_high"] if cam == "wide" else ["group_high", "army_wide"])
            return k, g, idx
        foot = [g for g in self.army if not g["unit"].startswith("boat_") and g["unit"] not in ("flag", "general")
                and not g["unit"].startswith("NV") and g["area"][3] < 12]
        gens = [g for g in self.army if g["unit"] == "general" or g["unit"].startswith("NV")]
        gens = [g for g in gens if g["area"][3] < 12]
        if not mentions(bt, "chủ tướng", "tướng", "ra lệnh", "chỉ huy", *[n.lower() for n in self.ana["generals_named"]]):
            gens = []    # no invented close-ups of the commander unless the beat puts him on screen
        flagu = [g for g in self.army if g["unit"] == "flag"]
        opts = []
        if self.boats:
            opts.append(("boat_close", self.boats))
        if foot:
            opts.append(("group_low", foot))
        if cam == "close" or len(opts) < 3:
            if gens:
                opts.append(("react", gens))
            if foot:
                opts.append(("group_close", foot))
        if self.boats:
            opts.append(("group_medium", [b for b in self.boats if b["team"] == "A"] or self.boats))
        if flagu:
            opts.append(("flag", flagu))
        if cam == "low" and foot:
            opts = [("group_low", foot)] + opts
        kind, pool = self.rot("combat_reg:" + cam, opts)
        g, idx = self.pick_army("combat:" + kind, pool)
        if kind == "react":
            idx = 0
        if kind == "flag":
            idx = min(1, self.groups[g]["count"] - 1)
        return kind, g, idx

    def face_of(self, gid):
        return self.groups.get(gid, {}).get("facing", 1)

    def plan(self):
        ana, dur = self.ana, self.ana["duration"]
        cand = []    # (t, priority, kind, subject, index)
        for i, sh in enumerate(ana["shots"]):
            kind, subj, idx = self.kind_for(sh, i)
            cand.append((sh["t0"], 2, kind, subj, idx))
            L = sh["t1"] - sh["t0"]
            if L > 14 and not ana["dialogue"]:
                if self.army and not self.combat:
                    g, ix = self.pick_army("armypick")
                    cand.append((sh["t0"] + L / 2, 1, "group_medium", g, ix))
                elif self.combat and self.army:
                    n = int(L // 7.5)
                    for j in range(1, n + 1):
                        k, g, ix = self.combat_kind("medium" if j % 2 else "close", sh["beat_text"].lower())
                        cand.append((sh["t0"] + L * j / (n + 1), 1, k, g, ix))
                elif kind in ("wide", "high", "reveal"):
                    cand.append((sh["t0"] + L / 2, 1, "vista_medium", None, 0))
                elif kind in ("two", "estab_set") and self.cast:
                    cand.append((sh["t0"] + L / 2, 1, "close", self.rot("castpick", self.cast), 0))
        sc_on = stagecast_on(ana.get("battle_id")) and ana["staged"]
        if self.cast and ana["dialogue"]:
            k_lin = 0
            for c in ana["cues"]:
                sp = c["speaker"]
                gid = "cast_linh" if sp == GENERIC_SOLDIER else f"cast_{sp}"
                if gid not in self.groups:
                    continue
                ix, kd, sj = 0, "close", gid
                if sc_on and gid == "cast_linh" and self.groups[gid]["count"] >= 2:
                    # stagecast-1: câu "Quân lính" liền nhau là hai người lính đáp nhau; hai hình người chung trông
                    # giống nhau nên cận nối cận đọc như một khung giữ lâu (P49 T79-S08) → luân phiên cận người nói,
                    # khung đôi, cận người kia rộng hơn
                    r = k_lin % 3
                    ix = (k_lin // 3) % 2
                    if r == 1:
                        kd, sj, ix = "two", None, 0
                    elif r == 2:
                        kd, ix = "react", 1 - ix
                    k_lin += 1
                cand.append((max(0.0, c["t0"] - 0.25), 3, kd, sj, ix))
                others = [g for g in self.cast if g != gid]
                if c["t1"] - c["t0"] > 7.5 and others:
                    cand.append((c["t0"] + (c["t1"] - c["t0"]) * 0.58, 1, "react", others[0], 0))
                cand.append((c["t1"] + 0.5, 1, "two", None, 0))
        cand.sort(key=lambda c: (c[0], -c[1]))
        beats = []
        for c in cand:
            if c[0] >= dur - 1.2:
                continue
            if beats and c[0] - beats[-1][0] < MIN_GAP:
                if c[1] > beats[-1][1]:
                    beats[-1] = (beats[-1][0],) + c[1:]
                continue
            beats.append(c)
        if not beats or beats[0][0] > 0:
            beats.insert(0, (0.0, 0, "estab_set" if ana["staged"] else "wide", None, 0))
        else:
            beats[0] = (0.0,) + beats[0][1:]
            if sc_on and beats[0][2] in ("close", "react") and self.cast:
                # stagecast-1: đoạn dàn dựng mở bằng khung đôi (thấy ai đứng đâu), không mở bằng cận người lính
                # nối tiếp cận cuối đoạn trước
                beats[0] = (0.0, beats[0][1], "two", None, 0)
        out, cam = [], []
        prev = None
        used = {}
        alt = {"two": "estab_set", "close": "react", "flag": "flag_medium", "group_medium": "group_low",
               "boat_close": "vista_medium", "vista_medium": "wide", "wide": "high", "high": "wide",
               "estab_set": "two", "army_wide": "group_high", "group_high": "army_wide", "detail_set": "react",
               "react": "close", "group_close": "group_low", "group_low": "group_medium"}
        maps = [(m["t0"], m["t1"]) for m in self.script.get("maps", [])]

        def hidden(a, b):       # a beat mostly under a map insert does not count as "used"
            cover = sum(max(0.0, min(b, m1) - max(a, m0)) for m0, m1 in maps)
            return b > a and cover >= 0.7 * (b - a)

        self._used = used
        run0 = None             # start of the current run of close-ups (speaker/listener/group)
        for i, (t, pr, kind, subj, idx) in enumerate(beats):
            t_next = beats[i + 1][0] if i + 1 < len(beats) else dur
            broke = False
            if kind in ("close", "react") and run0 is not None and t - run0 >= CLOSE_RUN and len(self.cast) >= 2:
                # back-and-forth close-ups of two look-alike performers (same kit) read as one held shot:
                # a two-shot every CLOSE_RUN s re-establishes who is where (P31 T49-S02, 50 s of close-ups)
                kind, subj, idx, broke = "two", None, 0, True
            if prev == (kind, subj) and kind in alt:
                kind = alt[kind]
                if kind in ("two", "estab_set", "wide", "high", "vista_medium"):
                    subj = None
                elif subj is None and kind in ("react", "close", "group_close", "group_low", "group_medium"):
                    subj = self.rot("castpick", self.cast) if self.cast else None
                    idx = 0
                    if subj is None:
                        kind = "estab_set" if ana["staged"] else "wide"
            if pr < 3 and t - used.get((kind, subj or self.peek_ref(kind)), -1e9) < REPEAT_WINDOW:
                kind, subj, idx = self.variant(kind, subj, idx, t, used)
            prev = (kind, subj)
            if not hidden(t, t_next):
                used[(kind, subj or self.peek_ref(kind))] = t
            face = self.face_of(subj) if subj else 1
            b, ref = self.shot(kind, t, subj, face, idx)
            if not subj and b.get("group") and not hidden(t, t_next):
                used[(kind, b["group"])] = t        # a vista aimed at a group: that group is "used" too
            b["_kind"] = kind
            if broke:
                b["_closerun"] = True
            run0 = (t if run0 is None else run0) if kind in ("close", "react", "group_close") else None
            out.append(b)
            cam.append((t, ref))
        return out, cam

    STAGED_TAIL = ["react:cast", "group_close:extra", "group_low:extra", "close:cast", "high_set", "two"]
    LAND_TAIL = ["vista_medium", "high", "wide", "reveal", "flag:flags", "flag_medium:flags", "boat_close:amb",
                 "group_medium:army", "group_high:army"]
    VARIANTS = {
        "estab_set": ["high_set", "group_close:extra", "two"],
        "two": ["group_close:extra", "react:cast", "high_set", "estab_set"],
        "high_set": ["estab_set", "group_close:extra", "two"],
        "detail_set": ["high_set", "group_close:extra", "two"],
        "close": ["react:same", "two"],
        "react": ["close:same", "two"],
        "group_close": ["group_low:same", "two"],
        "group_low": ["group_medium:same", "group_high:same"],
        "wide": ["vista_medium", "high", "reveal"],
        "high": ["wide", "vista_medium", "reveal"],
        "reveal": ["vista_medium", "high", "wide"],
        "vista_medium": ["high", "wide", "reveal"],
        "flag": ["flag_medium:same", "vista_medium"],
        "flag_medium": ["flag:same", "vista_medium"],
        "army_wide": ["group_high:same", "boat_close:same"],
        "group_high": ["army_wide:same", "group_medium:same"],
        "group_medium": ["group_low:same", "group_high:same"],
        "boat_close": ["group_medium:same", "army_wide:same"],
    }

    def peek_ref(self, kind):
        """Where a subject-less shot of this kind would look next (without advancing the rotation)."""
        if kind in ("two", "detail_set", "estab_set", "high_set"):
            return ("set",)
        if kind in ("wide", "reveal", "high", "vista_medium"):
            i = self.n.get("vista", 0)
            return ("vista", round(self.vistas[i % len(self.vistas)][0], 1)) if self.vistas else ("vista",)
        return None

    def variant(self, kind, subj, idx, t, used):
        """A different framing when the same (kind, subject) was used less than REPEAT_WINDOW s ago."""
        fresh = lambda k, g: t - used.get((k, g), -1e9) >= REPEAT_WINDOW
        extras = [g for g in ("cast_tuong", "cast_linh", "cast_dan") if g in self.groups]
        staged = self.ana["staged"]
        chain = list(self.VARIANTS.get(kind, []))
        if staged and kind in ("estab_set", "two", "high_set", "detail_set", "close", "react", "group_close"):
            chain += self.STAGED_TAIL
        elif not self.combat:
            chain += self.LAND_TAIL
        for v in chain:
            k2, _, who = v.partition(":")
            if k2 in ("estab_set", "high_set", "two") and not staged:
                continue
            if who == "same":
                pool = [subj] if subj else []
            elif who == "extra":
                pool = extras
            elif who == "cast":
                pool = self.cast
            elif who == "flags":
                pool = self.flags
            elif who == "amb":
                pool = [x["id"] for x in self.amb]
            elif who == "army":
                pool = [x["id"] for x in self.army[:3]]
            else:
                pool = [None]
            for s2 in pool:
                if fresh(k2, s2 if s2 else self.peek_ref(k2)):
                    return k2, s2, (idx if who in ("same", "flags") else 0)
        return kind, subj, idx


def _camera_track(cam, duration, layout):
    """Step keyframes for subject-less beats: [[t, [x, z, zoom]], ...]."""
    sx, sz = layout["spots"]["set"]
    keys = []
    last = (sx, 22.0)
    for t, ref in cam:
        ref = ref or last
        if keys:
            keys.append([round(max(keys[-1][0] + 0.001, t - 0.002), 3), [_r(last[0]), _r(last[1]), 1.0]])
        keys.append([round(t, 3), [_r(ref[0]), _r(ref[1]), 1.0]])
        last = ref
    keys.append([round(duration + 1, 3), [_r(last[0]), _r(last[1]), 1.0]])
    return keys


# --------------------------------------------------------------------------- overlays
def _cards(ana):
    """Place/year cards for graphic beats (drawn by the adapter, top-left, never narration)."""
    cards = []
    seen = set()
    for sh in ana["shots"]:
        if not _is_graphic(sh) or sh["beat_id"] in seen or _is_map_text(sh["beat_text"]):
            continue
        if sh["beat_id"] in _ost_data():    # nhịp đã có bảng chữ soạn sẵn (OST): không vẽ thẻ trùng
            continue
        seen.add(sh["beat_id"])
        if re.search(r"\bK\d\d\b", sh["beat_text"]) and "cờ" in sh["beat_text"].lower():
            continue
        toks = display_tokens(sh["beat_text"], ana["whitelist"])
        if not toks:
            continue
        beat_end = max(s["t1"] for s in ana["shots"] if s["beat_id"] == sh["beat_id"])
        t0 = sh["t0"] + 0.6
        d = max(2.5, min(7.5, beat_end - t0 - 0.6))
        if t0 + d > ana["duration"] - 0.3:
            d = ana["duration"] - 0.3 - t0
        if d >= 1.5:
            cards.append(dict(t=round(t0, 2), dur=round(d, 2), text=" · ".join(toks)))
    return cards


def _maps(ana, base):
    if not ana["map_ok"] or not base.get("maps"):
        return []
    src = base["maps"][0]
    out = []
    seen = set()
    for sh in ana["shots"]:
        if sh["beat_id"] in seen or not _is_map_text(sh["beat_text"]):
            continue
        seen.add(sh["beat_id"])
        bt = sh["beat_text"].lower()
        beat_end = max(s["t1"] for s in ana["shots"] if s["beat_id"] == sh["beat_id"])
        t0, t1 = sh["t0"] + 0.3, min(beat_end - 0.3, sh["t0"] + 12.0)
        if t1 - t0 < 3:
            continue
        m = {k: copy.deepcopy(src[k]) for k in ("land", "mountains", "rivers") if k in src}
        arrows_ok = ana["arrows_ok"] and mentions(bt, "mũi tên", "hướng tiến", "đường tiến", "hướng quân")
        teams = _teams_in(bt, base) if arrows_ok else set()
        stakes = mentions(bt, "cọc") and not negated(bt, "cọc")
        labels = []
        for lb in src.get("labels", []):
            low = lb["text"].lower()
            if "cọc" in low:
                if not stakes:
                    continue
                # stake positions are not reconstructed: the symbol is a convention, say so on the map
                labels.append(dict(lb, text=STAKE_MAP_LABEL, size=0.034, t0=min(lb.get("t0", 0), 1.5)))
                continue
            if lb.get("color") and not teams:
                continue        # side labels belong to routes: only with arrows the beat asks for
            labels.append(dict(lb, size=0.042, t0=min(lb.get("t0", 0), 1.0)))
        labels.append({"text": MAP_NOTE, "at": [0.5, 0.955], "size": 0.03, "t0": 0.0, "color": "#4a3a24"})
        span = t1 - t0
        arrows = []
        for a in src.get("arrows", []):
            if a.get("team", "A") in teams:
                arrows.append(dict(a, t0=round(1.0 + a.get("t0", 0) * span / 12.0, 2),
                                   t1=round(1.0 + a.get("t1", 3) * span / 12.0, 2)))
        m["labels"] = labels
        m["arrows"] = arrows
        title = display_tokens(sh["beat_text"], ana["whitelist"])
        m["title"] = " · ".join(title) if title else (src.get("title") or MAP_NOTE)
        m["marks"] = [dict(mk, t0=min(mk.get("t0", 0), 1.0)) for mk in src.get("marks", [])
                      if mk.get("type") != "stakes" or stakes]
        m["t0"], m["t1"] = round(t0, 2), round(t1, 2)
        out.append(m)
    return out


# --------------------------------------------------------------------------- build
def build_engine_script(battle_id, scene_plan, literary_scene):
    """Engine-format battle JSON (Cinematic V3) for one screenplay scene."""
    scene_plan, literary_scene = scene_plan or {}, literary_scene or {}
    ana = analyse_scene(battle_id, scene_plan, literary_scene)
    base = base_battle(battle_id)
    settings = _data("settings")
    warnings = list(ana["warnings"])
    setting = ana["setting"] or base.get("setting")
    if setting not in settings:
        warnings.append(f"bối cảnh {setting} không có trong data/settings.json, dùng {base.get('setting')}")
        setting = base.get("setting")
    same_place = setting == base.get("setting")
    preset = (base.get("preset") if same_place else None) or settings.get(setting, {}).get("preset")
    if preset not in _presets():
        fb = PRESET_FALLBACK.get(preset, base.get("preset") or "plain")
        warnings.append(f"{setting}: preset '{preset}' chưa có trong engine, dùng '{fb}'")
        preset = fb
    if not same_place:
        base["water"] = None
        base["stakes"] = None
        base["props"] = []
        if ana["level"] >= 3:
            warnings.append(f"cảnh giao chiến ở {setting} khác bối cảnh trận gốc: hạ xuống mức tượng trưng")
            ana["level"] = 2
    layout = build_layout(ana, base, preset)
    dur = ana["duration"]
    offset, tide = 0.0, None
    if ana["level"] >= 3:
        offset, events, _, tide = _depicted_events(ana, base, layout, dur)
    else:
        events = _ambient_events(layout, dur, ana["level"])
    seed = (base.get("seed", 1) * 7919 + zlib.crc32(ana["scene_id"].encode())) % 100003
    tod = tod_from_light(ana["light"], base.get("time_of_day", "morning"))
    light_l = ana["light"].lower()
    smoke = 0.22 if mentions(light_l, "mây dày", "u ám", "khói", "tối") else 0.0
    lighting = {"strength": 0.9 if mentions(light_l, "dịu", "mềm", "nhạt") else 1.0,
                "vignette": 0.22, "water_glints": True, "shadows": True}
    script = {
        "id": f"{battle_id}_{ana['scene_id'].split('-')[-1]}",
        "name": f"{battle_id} {ana['scene_id']}",
        "setting": setting,
        "preset": preset,
        "time_of_day": tod,
        "duration": round(offset + dur, 3),
        "seed": seed,
        "width": layout["width"],
        "cam_h": base.get("cam_h", 20),
        "groups": layout["groups"],
        "props": [],
        "events": sorted(events, key=lambda e: e["t"]),
        "maps": [],
        "captions": [],
        "titles": [],
        "subs": [],
        "shouts": [],
    }
    film = _data("battles").get(battle_id, {}).get("phim")
    from .kit_patch import FILM_KIT_PATCH, BANNER_VERSION
    if BANNER_VERSION and film in FILM_KIT_PATCH:
        script["film"] = film           # Director vá kit theo phim (cờ K10 trơn ở P09/P10)
    if layout["water"] is not None:
        script["water"] = layout["water"]
    script["tide"] = tide or [[0, (base.get("tide") or [[0, 1.0]])[0][1]]]
    if ana["level"] >= 3:
        if ana["stakes_ok"] and base.get("stakes"):
            script["stakes"] = base["stakes"]
        script["stake_safe_teams"] = base.get("stake_safe_teams", ["A"])
        script["props"] = [p for p in base.get("props", []) if p.get("type") != "torch" or tod == "night"]
    elif same_place:
        script["props"] = [p for p in base.get("props", []) if p.get("type") in ("palisade", "tent", "rock")]
    if tod == "night":
        sx, sz = layout["spots"]["set"]
        script["props"].append({"type": "torch", "x": _r(sx + 3.2), "z": _r(sz + 1.2), "h": 2.1})
        if not ana["staged"]:     # night landscapes: a few watch fires so the frame is never an empty black
            w = layout["width"]
            zt = min(6.0, layout["water"][0] - 1.5) if layout["water"] and layout["water"][0] > 3 else 6.0
            for vx in (0.32, 0.5, 0.68):
                for dx, dz in ((-5.0, 0.0), (4.0, -1.8), (11.0, 0.6)):
                    script["props"].append({"type": "torch", "x": _r(w * vx + dx), "z": _r(max(1.5, zt + dz)), "h": 2.2})
                if preset in ("camp", "plain", "steppe", "forest", "village") and not layout["water"]:
                    script["props"].append({"type": "tent", "x": _r(w * vx + 1.0), "z": _r(zt + 3.5)})
                    script["props"].append({"type": "tent", "x": _r(w * vx + 8.0), "z": _r(zt + 5.0)})
    if smoke:
        script["smoke_sky"] = [[0, smoke]]

    maps = _maps(ana, base)             # scene-relative here: the planner reads them
    script["maps"] = maps
    beats, cam = _Planner(ana, layout, script).plan()
    kinds = [b.pop("_kind") for b in beats]
    if offset:
        for b in beats:
            b["t"] = round(b["t"] + offset, 3)
        beats.insert(0, _beat(0.0, "wide"))
        kinds.insert(0, "warmup")
        cam = [(0.0, None)] + [(t + offset, r) for t, r in cam]
    script["camera"] = _camera_track(cam, offset + dur, layout)
    script["cinematic"] = {"version": 3, "lighting": lighting, "beats": beats}
    if ana["map_ok"] and not maps:
        warnings.append("kịch bản cần bản đồ nhưng trận gốc không có 'maps'")
    for m in maps:
        m["t0"] = round(m["t0"] + offset, 3)
        m["t1"] = round(m["t1"] + offset, 3)
    script["maps"] = maps
    script["ost"] = _ost(ana, scene_plan, offset, maps)
    tag = LABEL_TAGS.get(ana["label"])
    if not tag and ana["level"] >= 3:
        tag = DEPICT_TAG
    elif not tag and ana["level"] >= 2:
        tag = SYMBOLIC_TAG
    sx, sz = layout["spots"]["set"]
    script["adapter"] = {
        "version": 1,
        "battle_id": battle_id,
        "scene_id": ana["scene_id"],
        "start_ms": ana["start_ms"],
        "end_ms": ana["end_ms"],
        "scene_duration": dur,
        "offset": offset,
        "label": ana["label"],
        "label_tag": tag,
        "combat_level": ana["level"],
        "mode": "staged" if ana["staged"] else ("combat" if ana["level"] >= 3 else "landscape"),
        "cast": ana["cast"],
        "cards": [dict(c, t=round(c["t"] + offset, 3)) for c in _cards(ana)],
        "bank": {"z": _r(layout["bank"])} if layout["bank"] else None,
        "shot_kinds": kinds,
        "cues": ana["cues"],
        "policy": {
            "casualties": False, "map": bool(maps), "arrows": any(m["arrows"] for m in maps),
            "stakes": bool(script.get("stakes")), "fire": ana["fire_ok"],
        },
        "base_file": os.path.relpath(base_battle_path(battle_id), ROOT),
        "warnings": warnings,
    }
    if ana.get("noboat"):
        script["noboat"] = True
    if ana.get("seabank"):
        script["seabank"] = SEABANK_VERSION
    validate_script(script)
    return script


def validate_script(script):
    """Raise AdapterError if the engine would reject the script."""
    from .director_v3 import plan
    kits = _data("kits")
    ids = set()
    for g in script["groups"]:
        if g["id"] in ids:
            raise AdapterError(f"nhóm trùng {g['id']}")
        ids.add(g["id"])
        if g["kit"] not in kits:
            raise AdapterError(f"{g['id']}: kit {g['kit']} không có")
        if g["unit"].startswith("NV") and not _char_asset_exists(g["unit"]):
            raise AdapterError(f"{g['id']}: thiếu tài sản {g['unit']}")
        if g["count"] < 1:
            raise AdapterError(f"{g['id']}: count < 1")
    for e in script["events"]:
        gl = e["group"] if isinstance(e["group"], list) else [e["group"]]
        for g in gl:
            if g not in ids:
                raise AdapterError(f"sự kiện tới nhóm không có: {g}")
        if e.get("target") and e["target"] not in ids:
            raise AdapterError(f"mục tiêu không có: {e['target']}")
    if script.get("subs"):
        raise AdapterError("không được đốt phụ đề lời dẫn vào hình")
    try:
        plan(script)
    except ValueError as err:
        raise AdapterError(f"V3 beats: {err}") from err
    json.dumps(script)
    return True


# --------------------------------------------------------------------------- render
HI_RASTER = 512     # px per metre for staged close-ups (engine V3 caps sprites at 64)
FIG_H = 1.7         # standing figure height (m) for FIGMIN
TALL_FLOOR = 0.15   # close/react beside a taller performer: widest framing (fraction of H per metre)
TALL_MIN_S = 0.1    # close/medium beats from this framing up keep a taller neighbour's head (tallarmy-1; was 0.2)
TALL_UNITS = frozenset({"elephant", "general_horse", "cav_archer"})
TALLFIT_MIN = 0.6   # low/medium group shot: zoom out at most to this fraction to keep a rider's/elephant's head


def _tall_group(g):
    """cast group, or an army group of riders/elephants (P04 T05-S08: the war elephants behind a mounted
    general lost their howdahs and heads to the top edge on his close-up)."""
    if g.id.startswith("cast_"):
        return True
    v = g.units[0] if g.units else None
    return v is not None and not v.boat and v.kind != "flag" and (v.kind in TALL_UNITS or v.kind in _tall_cast_ids())
HEADROOM = 0.07     # close shots: fraction of H kept above the tallest point of the subject's head


def fit_tall_zoom(cam, world, height):
    """zoom at which the tallest rider/elephant in view keeps its top >= HEADROOM x H below the frame edge
    (screen y minus the anchor row is linear in zoom); the current zoom if every head already fits."""
    lim = HEADROOM * cam.H
    worst = None
    for g in world.groups.values():
        if not _tall_group(g):
            continue
        for v in g.units:
            if not v.visible or v.boat:
                continue
            sx, sy, s = cam.project(v.x, height(v), v.z)
            if s <= 0 or abs(sx - 0.5 * cam.W) > 0.5 * cam.W + 1.2 * s:
                continue
            if sy < lim and (worst is None or sy < worst):
                worst = sy
    a = cam.H * cam.anchor
    if worst is None or worst >= a:
        return cam.zoom
    return cam.zoom * (a - lim) / (a - worst)


def _director_class():
    from .core import D0, clamp, smooth
    from .director_v3 import ActionTrack
    from .render import Director

    class AdapterTrack(ActionTrack):
        """ActionTrack + eye-level framing for beats carrying ``cu`` (scale in frame heights per metre).

        The V3 dolly sits 20 m from the z=0 plane and validates zoom <= 7, which tops out at a
        medium-full shot.  ``cu`` re-derives zoom/height/anchor after the normal update so the
        subject's eyes sit at ``eye`` (fraction of H) with ``s`` x H pixels per metre."""

        _height = None

        def _fit_tall(self, cam, world):
            return fit_tall_zoom(cam, world, self._height)

        def update(self, cam, world, t, dt):
            b = super().update(cam, world, t, dt)
            cu = b.get("cu")
            if not cu:
                mf = b.get("minfig")
                if b.get("tallfit") and not mf and self._height:
                    z_floor = TALLFIT_MIN * cam.zoom
                    h0 = cam.cam_h
                    for _ in range(2):
                        z3 = max(z_floor, self._fit_tall(cam, world))
                        if z3 >= cam.zoom - 1e-3:
                            break
                        h = min(h0, (cam.anchor - 0.105) * (cam.z + D0 + cam.travel) / (0.74 * z3))
                        cam.set(cam.x, cam.z, z3, 0, t, cam_h=max(1.0, h), anchor=cam.anchor)
                if mf:
                    u = self.subject
                    tz = u.z if (u is not None and u.visible) else self.z
                    have = cam.scale(tz)
                    fh = FIG_H
                    if u is not None and u.visible and self._height and u.kind != "flag" and not u.boat:
                        fh = max(1.0, min(FIG_H, self._height(u)))      # the sprite's own drawn height
                    need = mf * cam.H / fh
                    z0, h0 = cam.zoom, cam.cam_h
                    if have < need:
                        z2 = min(7.0, cam.zoom * need / have)
                        h = min(cam.cam_h, (cam.anchor - 0.105) * (cam.z + D0 + cam.travel) / (0.74 * z2))
                        cam.set(cam.x, cam.z, z2, 0, t, cam_h=max(1.0, h), anchor=cam.anchor)
                    if self._height:
                        # riders/elephants in view keep their heads (P04 T05-S08), never below the figure floor
                        z_floor = z0 * need / have
                        for _ in range(2):
                            z3 = max(z_floor, self._fit_tall(cam, world))
                            if z3 >= cam.zoom - 1e-3:
                                break
                            h = min(h0, (cam.anchor - 0.105) * (cam.z + D0 + cam.travel) / (0.74 * z3))
                            cam.set(cam.x, cam.z, z3, 0, t, cam_h=max(1.0, h), anchor=cam.anchor)
                return b
            i = self._idx.get(id(b))
            if i is None:
                i = self._idx.setdefault(id(b), next(k for k, x in enumerate(self.beats) if x is b))
            end = self.beats[i + 1]["t"] if i + 1 < len(self.beats) else self.script["duration"]
            f = smooth((t - b["t"]) / max(1e-3, end - b["t"]))
            u = self.subject
            tz = u.z if (u is not None and u.visible) else self.z
            H, W = cam.H, cam.W
            spx = cu["s"] * H * (1 + cu.get("push", 0.0) * f)
            cam.travel = 0.0
            eye_h = cu.get("eye_h", 1.5)
            eye = cu.get("eye", 0.38)
            if u is not None and u.kind != "flag" and not u.boat and self._height:
                hgt = self._height(u)
                eye_h += max(-0.3, min(2.6, 1.2 * (hgt - 2.1)))
                spx /= 1 + max(0.0, hgt - 2.4) * 0.25     # riders / elephants: keep a little more of the body
                # headroom: the top of the head (hat, helmet) stays >= HEADROOM x H below the frame edge
                above = max(0.3, hgt - eye_h)
                if eye > HEADROOM + 0.05:
                    spx = min(spx, (eye - HEADROOM) * H / above)
            if u is not None and self._height and eye > HEADROOM + 0.05 and cu["s"] >= TALL_MIN_S:
                # another performer beside the subject (a rider, an elephant) stands taller and nearer: on a tight
                # close/react his horse fills the foreground with his head cut off.  Widen just enough to keep
                # that head in frame (eye-level geometry: depth ratio k scales the taller unit), never wider than
                # TALL_FLOOR x H per metre; past that the side offset moves him out of the frame instead.
                x_est = self.x + cu.get("side", 0.0) * W / max(1.0, spx)
                floor = min(spx, TALL_FLOOR * H)
                for g in world.groups.values():
                    if not _tall_group(g):
                        continue
                    for v in g.units:
                        if v is u or not v.visible or v.boat:
                            continue
                        k = (tz + D0) / max(1.0, v.z + D0)
                        if abs(v.x - x_est) * spx * k > 0.5 * W + 0.4 * spx * k:
                            continue
                        top = (self._height(v) - eye_h) * k
                        if top > 0.4:
                            spx = max(min(spx, (eye - HEADROOM) * H / top), floor)
            elif u is None and self._height and eye > HEADROOM + 0.05:
                # shot without a subject (two-shot, set): the tallest performer in view (a rider) keeps his head
                half = 0.5 * W / max(1.0, spx)
                tall = [self._height(v) for g in world.groups.values() if _tall_group(g)
                        for v in g.units if v.visible and not v.boat and abs(v.x - self.x) < half + 2.0]
                hgt = max(tall, default=0.0)
                if hgt > eye_h + 0.3:
                    spx = min(spx, (eye - HEADROOM) * H / (hgt - eye_h))
            zoom = spx * (tz + D0) / (0.74 * H)
            anchor = eye + eye_h * spx / H
            x = self.x + cu.get("side", 0.0) * W / spx + cu.get("drift", 0.0) * (f - 0.5)
            cam.set(x, tz, zoom, 0, t, cam_h=eye_h, anchor=anchor)
            return b

    class AdapterDirector(Director):
        """Engine Director + eye-level staging, near river bank, label tag and place cards."""

        def __init__(self, script, W, H, fps):
            super().__init__(script, W, H, fps)
            self.ad = script.get("adapter") or {}
            self.bank_z = (self.ad.get("bank") or {}).get("z")
            if self.v3:
                self.shots = AdapterTrack(script)
                self.shots._idx = {}
                self.shots._height = self._unit_height
            self._heights = {}
            rnd = zlib.crc32(script["id"].encode())
            self._tufts = [(((rnd >> (i % 24)) % 997) / 997.0, (i * 0.6180339 + 0.13) % 1.0,
                            ((i * 0.381966) + (rnd % 7) * 0.1) % 1.0) for i in range(520)]

        def _draw_unit(self, ctx, u, t, wl):
            if self.v3 and self.cam.scale(u.z) > 72:
                if not u.boat:
                    return self._draw_unit_hi(ctx, u, t, wl)
                cap = 2 ** int(math.log2(max(64, min(256, 2400 / max(1.0, u.length)))))
                if cap > 64:
                    from . import lighting_v3 as LV
                    orig = LV.clamp
                    LV.clamp = lambda v, a, b: orig(v, a, cap if b == 64 else b)
                    try:
                        return super()._draw_unit(ctx, u, t, wl)
                    finally:
                        LV.clamp = orig
            return super()._draw_unit(ctx, u, t, wl)

        def _unit_height(self, u):
            """Visible height (m) of a unit's sprite: riders, elephants and tall character assets frame higher."""
            key = (u.kind, u.kit)
            h = self._heights.get(key)
            if h is None:
                import numpy as np
                pxm = 1.06 ** round(math.log(16) / math.log(1.06))
                img, ox, oy = self.sprites.get(u.kind, u.kit, "idle", 0.0, 16, False, uid=u.id)
                img.flush()
                a = np.frombuffer(img.get_data(), np.uint8).reshape(img.get_height(), img.get_stride() // 4, 4)
                rows = np.nonzero(a[:, : img.get_width(), 3].max(axis=1) > 40)[0]
                h = max(0.5, (oy - rows[0]) / pxm) if len(rows) else 1.75
                self._heights[key] = h
            return h

        def _draw_unit_hi(self, c, u, t, wl):
            """Same as LightingV3.draw_unit for people, with a higher raster cap for close-ups."""
            cam, light = self.cam, self.light
            sx, sy, s = cam.project(u.x, 0, u.z)
            if sx < -s * 4 or sx > cam.W + s * 4 or sy - s * 9 > cam.H:
                return
            raster = 2 ** math.ceil(math.log2(clamp(s, 8, HI_RASTER)))
            img, ox, oy = self.sprites.get(u.kind, u.kit, u.anim, u.ph, raster, u.face < 0, uid=u.id)
            scale = s / (1.06 ** round(math.log(raster, 1.06)))
            light.ground_shadow(c, cam, u, wl)
            c.save()
            c.translate(sx, sy)
            c.scale(scale, scale)
            c.set_source_surface(img, -ox, -oy)
            c.paint()
            fog = clamp((u.z - 19) * 0.008, 0, 0.45)
            if fog:
                c.set_source_rgba(*_mix(light.pal[0], light.pal[1], 0.44), fog)
                c.mask_surface(img, -ox, -oy)
            if light.lamps:
                from .lighting_v3 import lamp_light
                lamp_light(c, img, ox, oy, u, light.lamps, t, light.strength, light.tod == "night")
            c.restore()

        def _draw_world(self, ctx, t):
            if self.bank_z is not None:
                self._draw_bank(ctx, t)
            super()._draw_world(ctx, t)

        def _draw_bank(self, ctx, t):
            import cairo
            from .core import mix
            cam, W, H = self.cam, self.W, self.H
            from .core import D0
            ye = cam.ground_y(self.bank_z)
            if ye >= H:
                return
            pal = getattr(self.light, "pal", None) or ((.3, .45, .6), (1, .9, .7), (1, 1, .9), (.09, .24, .25), (.07, .27, .33))
            sky, haze, sun, dark, deep = pal
            earth = mix((0.40, 0.33, 0.22), dark, 0.38)
            wet = mix(mix((0.47, 0.42, 0.33), haze, 0.25), dark, 0.25)
            grass = mix((0.28, 0.35, 0.17), dark, 0.42)
            s = cam.scale(self.bank_z)
            amp = max(1.5, s * 0.22)
            x0w = cam.x - W / (2 * max(s, 1e-3)) - 4
            x1w = cam.x + W / (2 * max(s, 1e-3)) + 4

            def edge(px):
                wx = cam.x + (px - W / 2) / max(s, 1e-3)
                return ye + amp * (math.sin(wx * 0.37) * 0.6 + math.sin(wx * 1.13 + 1.7) * 0.4)

            ctx.save()
            ctx.move_to(-2, H + 2)
            for px in range(-2, W + 24, 24):
                ctx.line_to(px, edge(px))
            ctx.line_to(W + 2, H + 2)
            ctx.close_path()
            g = cairo.LinearGradient(0, ye, 0, H)
            g.add_color_stop_rgb(0, *wet)
            g.add_color_stop_rgb(min(0.35, 0.02 + 18 / max(1, H - ye)), *earth)
            g.add_color_stop_rgb(1, *mix(earth, (0, 0, 0), 0.45))
            ctx.set_source(g)
            ctx.fill()
            # water lapping on the edge
            ctx.set_line_width(max(1.0, s * 0.05))
            for k in range(2):
                ph = math.sin(t * 1.3 + k * 2.1)
                ctx.move_to(-2, edge(-2) - 1 + ph)
                for px in range(-2, W + 24, 24):
                    ctx.line_to(px, edge(px) - 1 - k * s * 0.08 + ph * (1 + k))
                ctx.set_source_rgba(*haze, 0.28 - 0.12 * k)
                ctx.stroke()
            # mud patches, grass tufts and pebbles in world space (they parallax with the camera)
            zmin = max(-14.0, -D0 + 2.0)
            for i, (u, v, w) in enumerate(self._tufts[:90]):
                z = zmin + v * (self.bank_z - zmin)
                ss = cam.scale(z)
                wx = cam.x + ((i * 0.618 + u) % 1.0 - 0.5) * (W / max(ss, 1e-3) + 8)
                px, py, ss = cam.project(wx, 0, z)
                if py < ye or py > H + ss or px < -ss * 4 or px > W + ss * 4:
                    continue
                ctx.save()
                ctx.translate(px, py)
                ctx.scale(1, 0.18)
                ctx.arc(0, 0, ss * (0.8 + 2.2 * w), 0, math.tau)
                ctx.restore()
                ctx.set_source_rgba(*(_mix(earth, dark, 0.5) if i % 2 else _mix(earth, haze, 0.18)), 0.16)
                ctx.fill()
            for i, (u, v, w) in enumerate(self._tufts):
                z = zmin + (v ** 0.55) * (self.bank_z - 0.4 - zmin)
                ss = cam.scale(z)
                wx = cam.x + ((i * 0.7548 + u * 0.37) % 1.0 - 0.5) * (W / max(ss, 1e-3) + 6)
                px, py, ss = cam.project(wx, 0, z)
                if px < -20 or px > W + 20 or py > H + ss * 0.5 or py < ye:
                    continue
                if w < 0.62:
                    h = ss * (0.16 + 0.3 * w)
                    sway = math.sin(t * 1.6 + i) * ss * 0.03
                    ctx.set_line_width(max(0.8, ss * 0.02))
                    ctx.set_source_rgba(*_mix(grass, haze, 0.12 * v), 0.9)
                    for j in (-1, 0, 1):
                        ctx.move_to(px + j * ss * 0.04, py)
                        ctx.line_to(px + j * ss * 0.09 + sway, py - h * (1 - 0.25 * abs(j)))
                    ctx.stroke()
                else:
                    ctx.set_source_rgba(*_mix(earth, haze, 0.35), 0.55)
                    ctx.save()
                    ctx.translate(px, py)
                    ctx.scale(1, 0.45)
                    ctx.arc(0, 0, max(0.8, ss * 0.05 * w), 0, math.tau)
                    ctx.restore()
                    ctx.fill()
            ctx.restore()

        def frame(self, ctx, dt):
            super().frame(ctx, dt)
            if ctx is None:
                return
            self._night_lift(ctx)
            self._overlays(ctx, self.t)

        def _night_lift(self, ctx):
            """Moonlight floor: a frame that averages too dark for a phone screen gets a cool screen lift."""
            if self.s.get("time_of_day") not in ("night", "dusk"):
                return
            from . import hud
            if any(hud._alpha(self.t, m["t0"], m["t1"] - m["t0"], 0.6) > 0.2 for m in self.s.get("maps", [])):
                return
            self._nl_n = getattr(self, "_nl_n", 0) + 1
            if self._nl_n % 12 == 1:
                import numpy as np
                surf = ctx.get_target()
                surf.flush()
                a = np.frombuffer(surf.get_data(), np.uint8).reshape(surf.get_height(), surf.get_stride() // 4, 4)
                m = float(a[::12, : surf.get_width() : 12, :3].mean()) / 255.0
                target = min(0.4, max(0.0, (0.18 - m) * 2.6))
                cur = getattr(self, "_nl", target)
                self._nl = cur + (target - cur) * 0.5
            k = getattr(self, "_nl", 0.0)
            if k > 0.01:
                import cairo
                ctx.save()
                ctx.set_operator(cairo.OPERATOR_SCREEN)
                ctx.set_source_rgba(0.30, 0.38, 0.52, k)
                ctx.paint()
                ctx.restore()

        def _overlays(self, ctx, t):
            from . import hud
            W, H = self.W, self.H
            mapped = any(hud._alpha(t, m["t0"], m["t1"] - m["t0"], 0.6) > 0.5 for m in self.s.get("maps", []))
            for c in self.ad.get("cards", []):
                a = hud._alpha(t, c["t"], c["dur"], 0.45)
                if a > 0 and not mapped:
                    _card(ctx, W, H, c["text"], a)
            tag = self.ad.get("label_tag")
            if tag:
                _tag(ctx, W, H, tag, 0.88)

    return AdapterDirector


def _mix(a, b, k):
    return tuple(x + (y - x) * k for x, y in zip(a, b))


def _card(ctx, W, H, text, a):
    """Place/year card: top-left, large enough for a phone at 360p."""
    ctx.save()
    ctx.select_font_face("DejaVu Serif", 0, 1)
    fs = H * 0.05
    ctx.set_font_size(fs)
    e = ctx.text_extents(text)
    if e.x_advance > W * 0.62:
        fs *= W * 0.62 / e.x_advance
        ctx.set_font_size(fs)
        e = ctx.text_extents(text)
    x, y = W * 0.04, H * 0.075
    pad = fs * 0.45
    ctx.set_source_rgba(0.03, 0.035, 0.04, 0.52 * a)
    ctx.rectangle(x - pad, y - pad, e.x_advance + 2 * pad, fs * 1.18 + 2 * pad * 0.6)
    ctx.fill()
    ctx.set_source_rgba(0.98, 0.84, 0.50, 0.9 * a)
    ctx.rectangle(x - pad, y - pad, fs * 0.09, fs * 1.18 + 2 * pad * 0.6)
    ctx.fill()
    ctx.move_to(x, y + fs * 0.92)
    ctx.text_path(text)
    ctx.set_source_rgba(0.98, 0.90, 0.68, a)
    ctx.fill()
    ctx.restore()


def _tag(ctx, W, H, text, a):
    """Small permanent label tag, top-right (hư cấu / truyền thuyết / chưa xác định)."""
    ctx.save()
    ctx.select_font_face("DejaVu Sans", 1, 0)
    fs = H * 0.034
    ctx.set_font_size(fs)
    e = ctx.text_extents(text)
    x = W - W * 0.03 - e.x_advance
    y = H * 0.05
    ctx.set_source_rgba(0.02, 0.03, 0.035, 0.42 * a)
    r = fs * 0.5
    ctx.new_sub_path()
    ctx.arc(x - r * 0.4, y + fs * 0.62, r * 1.05, math.pi / 2, 3 * math.pi / 2)
    ctx.arc(x + e.x_advance + r * 0.4, y + fs * 0.62, r * 1.05, -math.pi / 2, math.pi / 2)
    ctx.close_path()
    ctx.fill()
    ctx.move_to(x, y + fs * 0.98)
    ctx.set_source_rgba(1, 0.96, 0.86, 0.92 * a)
    ctx.show_text(text)
    ctx.restore()


def _rebase_log(log, t0, t1):
    out = {"fps": log["fps"], "preset": log["preset"], "frames": [], "events": []}
    for f in log["frames"]:
        if t0 + 1e-6 < f[0] <= t1 + 1e-6:     # frame i shows the state at (i + 1) / fps
            out["frames"].append([round(f[0] - t0, 3)] + f[1:])
    for e in log["events"]:
        if e[0] <= t1 + 1e-6 and e[0] >= t0 - 3.0:
            out["events"].append([round(max(0.0, e[0] - t0), 3)] + e[1:])
    if "camera_v3" in log:
        out["camera_v3"] = [[round(c[0] - t0, 4)] + c[1:] for c in log["camera_v3"] if t0 + 1e-6 < c[0] <= t1 + 1e-6]
    return out


def render_battle_scene(battle_id, scene_plan, literary_scene, out_mp4, *, res=(1280, 720), fps=24,
                        start_ms=None, end_ms=None, stills=None, cinematic_v3=True):
    """Render one screenplay scene (or its [start_ms, end_ms) sub-range) to a video-only MP4.

    ``out_mp4`` ending in ``.mp4`` renders the video (plus ``<stem>_events.json`` for
    ``engine.audio mix`` and ``<stem>_script.json``); a directory or None renders only the stills.
    ``stills`` are scene-relative seconds, written as PNG next to the MP4 / into the directory.  Returns
    ``duration_s, frames, warnings, event_log_path`` plus ``script_path, stills, ms_per_frame``.
    """
    import cairo
    script = build_engine_script(battle_id, scene_plan, literary_scene)
    ad = script["adapter"]
    warnings = list(ad["warnings"])
    if not cinematic_v3:
        script = _v1_fallback(script)
        warnings.append("cinematic_v3=False: máy quay keyframe V1, không bám chủ thể")
    W, H = int(res[0]), int(res[1])
    if W % 2 or H % 2:
        raise AdapterError("độ phân giải phải chẵn (yuv420p)")
    dur = ad["scene_duration"]
    s0 = (start_ms or 0) / 1000.0
    s1 = dur if end_ms is None else min(dur, end_ms / 1000.0)
    if not (0 <= s0 < s1 <= dur + 1e-9):
        raise AdapterError(f"khoảng {start_ms}–{end_ms} ms ngoài cảnh 0–{int(dur * 1000)} ms")
    off = ad["offset"]
    f0, f1 = round(s0 * fps), round(s1 * fps)
    nframes = f1 - f0
    Director = _director_class()
    d = Director(script, W, H, fps)
    dt = 1.0 / fps
    for _ in range(round(off * fps) + f0):
        d.frame(None, dt)
    t_clip0 = d.t
    for k in ("frames", "events", "camera_v3"):
        if k in d.log:
            d.log[k] = []
    stills = sorted(stills or [])
    still_frames = {}
    for ts in stills:
        if not (s0 <= ts <= s1):
            warnings.append(f"still {ts}s ngoài khoảng render")
            continue
        still_frames.setdefault(max(0, min(nframes - 1, round((ts - s0) * fps) - 1)), []).append(ts)
    video = bool(out_mp4) and out_mp4.endswith(".mp4")
    if video:
        os.makedirs(os.path.dirname(os.path.abspath(out_mp4)) or ".", exist_ok=True)
        stem = out_mp4[:-4]
        still_dir = os.path.dirname(os.path.abspath(out_mp4))
    else:   # stills only: out_mp4 is a directory (or None = current directory)
        still_dir = os.path.abspath(out_mp4 or ".")
        os.makedirs(still_dir, exist_ok=True)
        stem = os.path.join(still_dir, ad["scene_id"])
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    proc = None
    if video:
        proc = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
             "-r", str(fps), "-i", "-", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
             "-pix_fmt", "yuv420p", "-movflags", "+faststart", out_mp4], stdin=subprocess.PIPE)
    still_paths = []
    painted = 0
    tp = time.perf_counter()
    last_needed = max(still_frames) if (still_frames and not proc) else nframes - 1
    for i in range(nframes):
        need = proc is not None or i in still_frames
        if not need and i > last_needed:
            break
        if need:
            ctx.set_source_rgb(0, 0, 0)
            ctx.paint()
            d.frame(ctx, dt)
            painted += 1
        else:
            d.frame(None, dt)
        if proc is not None:
            surf.flush()
            proc.stdin.write(surf.get_data())
        for ts in still_frames.get(i, []):
            p = os.path.join(still_dir, f"{os.path.basename(stem)}_{ts:06.2f}.png")
            surf.write_to_png(p)
            still_paths.append(p)
    elapsed = time.perf_counter() - tp
    if proc is not None:
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError("ffmpeg lỗi khi mã hóa " + out_mp4)
    event_path = None
    if video:
        log = _rebase_log(d.log, t_clip0, t_clip0 + nframes / fps)
        log["scene"] = {"battle_id": battle_id, "scene_id": ad["scene_id"], "start_ms": int(s0 * 1000),
                        "end_ms": int(s1 * 1000), "scene_start_ms": ad["start_ms"], "label": ad["label"]}
        event_path = stem + "_events.json"
        with open(event_path, "w", encoding="utf-8") as f:
            json.dump(log, f, ensure_ascii=False)
    script_path = stem + "_script.json"
    with open(script_path, "w", encoding="utf-8") as f:
        json.dump(script, f, ensure_ascii=False, indent=1)
    return {
        "duration_s": round(nframes / fps, 4),
        "frames": nframes if proc is not None else 0,
        "warnings": warnings,
        "event_log_path": event_path,
        "script_path": script_path,
        "stills": still_paths,
        "ms_per_frame": round(1000 * elapsed / max(1, painted), 1),
        "out": out_mp4 if proc is not None else None,
    }


def _v1_fallback(script):
    s = copy.deepcopy(script)
    keys = []
    for t, (x, z, _) in s["camera"]:
        keys.append([t, [x, z, 0.9]])
    s["camera"] = keys
    s.pop("cinematic", None)
    return s


# --------------------------------------------------------------------------- dry run
def dry_run_all(deep=False):
    """Build every scene of every battle (no render). Returns a report dict."""
    rep = {"battles": 0, "scenes": 0, "ok": 0, "failed": [], "warnings": {}, "levels": {}, "modes": {},
           "seconds": 0.0}
    for p in sorted(glob.glob(os.path.join(ROOT, "screenplay", "director", "battles", "T*.json"))):
        bid = os.path.basename(p)[:-5]
        rep["battles"] += 1
        doc = director_doc(bid)
        lits = {s["id"]: s for s in literary_doc(bid).get("scenes", [])}
        for sc in doc.get("scenes", []):
            rep["scenes"] += 1
            try:
                s = build_engine_script(bid, sc, lits.get(sc["id"], {}))
                if deep:
                    D = _director_class()
                    d = D(s, 320, 180, 12)
                    for _ in range(3):
                        d.frame(None, 1 / 12)
                ad = s["adapter"]
                rep["ok"] += 1
                rep["seconds"] += ad["scene_duration"]
                rep["levels"][ad["combat_level"]] = rep["levels"].get(ad["combat_level"], 0) + 1
                rep["modes"][ad["mode"]] = rep["modes"].get(ad["mode"], 0) + 1
                for w in ad["warnings"]:
                    rep["warnings"].setdefault(w, []).append(sc["id"])
            except Exception as err:   # report every failure, keep going
                rep["failed"].append((sc["id"], f"{type(err).__name__}: {err}"))
    rep["seconds"] = round(rep["seconds"], 1)
    return rep


# --------------------------------------------------------------------------- CLI
def main(argv=None):
    ap = argparse.ArgumentParser(description="Dựng một cảnh trận theo kịch bản bằng engine V3")
    ap.add_argument("battle_id", nargs="?")
    ap.add_argument("scene_id", nargs="?")
    ap.add_argument("--out", default="out/battle_tests/", help="thư mục (chỉ ảnh tĩnh) hoặc file .mp4")
    ap.add_argument("--stills", default="", help="giây trong cảnh, cách nhau dấu phẩy")
    ap.add_argument("--start-ms", type=int)
    ap.add_argument("--end-ms", type=int)
    ap.add_argument("--res", default="1280x720")
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--no-v3", action="store_true")
    ap.add_argument("--script-only", action="store_true", help="chỉ in script engine (JSON)")
    ap.add_argument("--dry-run-all", action="store_true")
    ap.add_argument("--deep", action="store_true", help="dry-run: dựng cả Director, chạy 3 khung không vẽ")
    a = ap.parse_args(argv)
    if a.dry_run_all:
        rep = dry_run_all(deep=a.deep)
        print(json.dumps({k: v for k, v in rep.items() if k != "warnings"}, ensure_ascii=False, indent=1))
        for w, ids in sorted(rep["warnings"].items()):
            print(f"CẢNH BÁO ({len(ids)}): {w} — {', '.join(ids[:6])}{' …' if len(ids) > 6 else ''}")
        return 1 if rep["failed"] else 0
    if not (a.battle_id and a.scene_id):
        ap.error("cần battle_id và scene_id (hoặc --dry-run-all)")
    plan, lit = scene_pair(a.battle_id, a.scene_id)
    if a.script_only:
        print(json.dumps(build_engine_script(a.battle_id, plan, lit), ensure_ascii=False, indent=1))
        return 0
    W, H = map(int, a.res.lower().split("x"))
    stills = [float(x) for x in a.stills.split(",") if x.strip()]
    out = a.out
    if not out.endswith(".mp4"):
        os.makedirs(out, exist_ok=True)
        if not stills or a.start_ms is not None or a.end_ms is not None:
            out = os.path.join(out, f"{a.scene_id}.mp4")
    res = render_battle_scene(a.battle_id, plan, lit, out, res=(W, H), fps=a.fps, start_ms=a.start_ms,
                              end_ms=a.end_ms, stills=stills, cinematic_v3=not a.no_v3)
    print(json.dumps(res, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())


def march_tag(battle_id, scene_id):
    """MARCH_VERSION nếu cảnh được thêm đạo quân hành tiến theo lời dẫn (để chỉ dựng lại các đoạn đó)."""
    d = director_doc(battle_id)
    sc = next((x for x in d.get("scenes", []) if x.get("id") == scene_id), None)
    if sc is None:
        return None
    lit = next((x for x in literary_doc(battle_id).get("scenes", []) if x.get("id") == scene_id), {})
    try:
        return MARCH_VERSION if analyse_scene(battle_id, sc, lit).get("march") else None
    except Exception:
        return None


@functools.lru_cache(maxsize=None)
def crowd_tag(battle_id, scene_id):
    """CROWD_VERSION nếu luật đám đông thật sự thêm người vào cảnh (để chỉ dựng lại các đoạn đó)."""
    d = director_doc(battle_id)
    sc = next((x for x in d.get("scenes", []) if x.get("id") == scene_id), None)
    if sc is None:
        return None
    lit = next((x for x in literary_doc(battle_id).get("scenes", []) if x.get("id") == scene_id), {})
    try:
        if not analyse_scene(battle_id, sc, lit).get("crowd"):
            return None
        script = build_engine_script(battle_id, sc, lit)
    except Exception:
        return None
    ids = [g.get("id", "") for g in script.get("groups", [])]
    return CROWD_VERSION if any(i.startswith("crowd_") or i == "amb_dan1" for i in ids) else None


TWOSPOT_VERSION = "twospot-1"


@functools.lru_cache(maxsize=None)
def twospot_tag(battle_id, scene_id):
    """TWOSPOT_VERSION nếu khung đôi của cảnh đổi tâm theo twospot-1 (một vai diễn + người dân gần nhất)."""
    global TWOSPOT_VERSION
    d = director_doc(battle_id)
    sc = next((x for x in d.get("scenes", []) if x.get("id") == scene_id), None)
    if sc is None or not TWOSPOT_VERSION:
        return None
    lit = next((x for x in literary_doc(battle_id).get("scenes", []) if x.get("id") == scene_id), {})
    saved = TWOSPOT_VERSION
    try:
        new = build_engine_script(battle_id, sc, lit)
        TWOSPOT_VERSION = None
        try:
            old = build_engine_script(battle_id, sc, lit)
        finally:
            TWOSPOT_VERSION = saved
    except Exception:
        return None
    sig = lambda x: json.dumps([x.get("camera"), x.get("cinematic")], sort_keys=True, default=str)  # noqa: E731
    return saved if sig(new) != sig(old) else None


STAGECAST_VERSION = "stagecast-1"
# stagecast-1 (22/12, máy 5 P49 T78-S03/S04, T79-S08, camera 7,5): cảnh dàn dựng chỉ có lính/dân vô danh (không vai
# có tên) — khung đôi nhắm vào điểm bối cảnh, hai người lính đứng lệch 3–6 m nên khung trống (chỉ đồn và đuốc); mỗi
# đoạn mở bằng cận cùng một người lính, cận nối cận qua ranh giới đoạn. Nay: khung đôi nhắm giữa nhóm lính (hoặc dân);
# đoạn dàn dựng mở bằng khung đôi; các câu "Quân lính" liền nhau cận luân phiên hai người lính. Chỉ phim chưa PASS.
# P12, P27 rút ra 22/12 05:10: đã PASS trên bản dựng trước 85b341a (giữ bản đã chấm, mã băm khớp lại)
STAGECAST_FILMS = frozenset("P11 P13 P14 P15 P16 P17 P18 P19 P20 P23 P26 P29 P30 P37 P38 P39 P40 "
                            "P45 P46 P47 P49 P50".split())


def stagecast_on(battle_id):
    return bool(STAGECAST_VERSION) and _data("battles").get(battle_id, {}).get("phim") in STAGECAST_FILMS


def stagecast_tag(battle_id, scene_id):
    """STAGECAST_VERSION nếu khung/cận của cảnh đổi theo stagecast-1."""
    global STAGECAST_VERSION
    if not stagecast_on(battle_id):
        return None
    d = director_doc(battle_id)
    sc = next((x for x in d.get("scenes", []) if x.get("id") == scene_id), None)
    if sc is None:
        return None
    lit = next((x for x in literary_doc(battle_id).get("scenes", []) if x.get("id") == scene_id), {})
    saved = STAGECAST_VERSION
    try:
        new = build_engine_script(battle_id, sc, lit)
        STAGECAST_VERSION = None
        try:
            old = build_engine_script(battle_id, sc, lit)
        finally:
            STAGECAST_VERSION = saved
    except Exception:
        return None
    sig = lambda x: json.dumps([x.get("camera"), x.get("cinematic")], sort_keys=True, default=str)  # noqa: E731
    return saved if sig(new) != sig(old) else None


RIGFACE_VERSION = "rigface-1"
LAMPDIR_VERSION = "lampdir-1"
CLOSEVAR_VERSION = "closevar-1"


@functools.lru_cache(maxsize=None)
def banner_tag(battle_id, scene_id=None):
    """BANNER_VERSION khi trận thuộc phim có bản vá kit (cờ K10 trơn ở P09/P10) và đội A/B dùng kit được vá."""
    from .kit_patch import FILM_KIT_PATCH, BANNER_VERSION
    film = _data("battles").get(battle_id, {}).get("phim")
    if not BANNER_VERSION or film not in FILM_KIT_PATCH:
        return None
    blob = json.dumps(literary_doc(battle_id), ensure_ascii=False) + json.dumps(director_doc(battle_id), ensure_ascii=False)
    return BANNER_VERSION if any(k in blob for k in FILM_KIT_PATCH[film]) else None


def lampdir_tag(battle_id, scene_id):
    """LAMPDIR_VERSION cho cảnh trận ban đêm (luôn có đuốc): ánh đuốc nay chiếu một phía người
    (lighting_v3.lamp_light) thay vì phủ cam đều cả thân; chỉ các cảnh đêm dựng lại."""
    from .lighting_v3 import LAMPDIR
    if not LAMPDIR:
        return None
    d = director_doc(battle_id)
    sc = next((x for x in d.get("scenes", []) if x.get("id") == scene_id), None)
    if sc is None:
        return None
    lit = next((x for x in literary_doc(battle_id).get("scenes", []) if x.get("id") == scene_id), {})
    try:
        script = build_engine_script(battle_id, sc, lit)
    except Exception:
        return None
    return LAMPDIR_VERSION if script.get("time_of_day") == "night" else None


def cast_asset_ids(battle_id, scene_id):
    """mã tài sản (NV/QC/…) mà kịch bản engine của cảnh trận dùng: film_build.deep_revisions."""
    d = director_doc(battle_id)
    sc = next((x for x in d.get("scenes", []) if x.get("id") == scene_id), None)
    if sc is None:
        return set()
    lit = next((x for x in literary_doc(battle_id).get("scenes", []) if x.get("id") == scene_id), {})
    try:
        script = build_engine_script(battle_id, sc, lit)
    except Exception:
        return set()
    return set(re.findall(r'"([A-Z]{2}\d{2,3})"', json.dumps(script.get("groups", []), ensure_ascii=False)))


def flagtext_tag(battle_id, scene_id):
    """rig.FLAGTEXT_VERSION khi cảnh trận có người cầm cờ mặc kit có chữ trên cờ (chữ từng lật gương khi quay trái)."""
    from .rig import FLAGTEXT_VERSION
    if not FLAGTEXT_VERSION:
        return None
    d = director_doc(battle_id)
    sc = next((x for x in d.get("scenes", []) if x.get("id") == scene_id), None)
    if sc is None:
        return None
    lit = next((x for x in literary_doc(battle_id).get("scenes", []) if x.get("id") == scene_id), {})
    try:
        script = build_engine_script(battle_id, sc, lit)
    except Exception:
        return None
    from .kit_patch import patch_kits
    kits = patch_kits(_data("kits"), script.get("film"))
    for g in script.get("groups", []):
        if g.get("unit") == "flag" and g.get("count", 0) > 0 and (kits.get(g.get("kit")) or {}).get("chu_tren_co"):
            return FLAGTEXT_VERSION
    return None


def textflip_tag(battle_id, scene_id):
    """rig.TEXTFLIP_VERSION khi cảnh trận có tài sản tự vẽ chữ (cờ tướng NV095/NV096…, cờ thuyền CV15/CV16) — chữ từng
    lật gương khi hình quay trái (21/12, #44 P27 T42): chỉ các đoạn đó dựng lại."""
    from .rig import TEXTFLIP_VERSION, TEXT_ASSETS
    if not TEXTFLIP_VERSION:
        return None
    d = director_doc(battle_id)
    sc = next((x for x in d.get("scenes", []) if x.get("id") == scene_id), None)
    if sc is None:
        return None
    lit = next((x for x in literary_doc(battle_id).get("scenes", []) if x.get("id") == scene_id), {})
    try:
        script = build_engine_script(battle_id, sc, lit)
    except Exception:
        return None
    from .kit_patch import patch_kits
    from .sprites import SpriteCache, _types
    kits = patch_kits(_data("kits"), script.get("film"))
    for g in script.get("groups", []):
        unit = str(g.get("unit") or "")
        if g.get("count", 0) <= 0:
            continue
        if unit in TEXT_ASSETS:
            return TEXTFLIP_VERSION
        if not unit.startswith("boat_"):
            continue
        kit = kits.get(g.get("kit")) or {}
        if not kit.get("chu_tren_co"):
            continue
        # cùng cách SpriteCache._asset_for chọn tài sản thuyền theo phe
        text = " ".join(str(v) for v in kit.values()).lower()
        best, bs = None, -1
        for iid, phe in _types().get(SpriteCache.body_of(unit), []):
            sc_ = sum(1 for tok in phe.replace(";", ",").split(",") if tok.strip() and tok.strip() in text)
            if sc_ > bs:
                best, bs = iid, sc_
        if best in TEXT_ASSETS:
            return TEXTFLIP_VERSION
    return None


def seabank_tag(battle_id, scene_id):
    """SEABANK_VERSION khi cảnh trận có người đi bộ đứng trong dải nước phủ từ mép trước (nay đứng trên bờ)."""
    if not SEABANK_VERSION:
        return None
    d = director_doc(battle_id)
    sc = next((x for x in d.get("scenes", []) if x.get("id") == scene_id), None)
    if sc is None:
        return None
    lit = next((x for x in literary_doc(battle_id).get("scenes", []) if x.get("id") == scene_id), {})
    try:
        script = build_engine_script(battle_id, sc, lit)
    except Exception:
        return None
    return script.get("seabank")


def closevar_tag(battle_id, scene_id):
    """CLOSEVAR_VERSION khi cảnh trận có khung cận lặp lại cùng một người (nay đổi xen cận chặt/cận rộng)."""
    global CLOSEVAR_VERSION
    if not CLOSEVAR_VERSION:
        return None
    d = director_doc(battle_id)
    sc = next((x for x in d.get("scenes", []) if x.get("id") == scene_id), None)
    if sc is None:
        return None
    lit = next((x for x in literary_doc(battle_id).get("scenes", []) if x.get("id") == scene_id), {})
    ver = CLOSEVAR_VERSION
    try:
        a = build_engine_script(battle_id, sc, lit)
        CLOSEVAR_VERSION = None
        b = build_engine_script(battle_id, sc, lit)
    except Exception:
        return None
    finally:
        CLOSEVAR_VERSION = ver
    key = lambda x: json.dumps(x.get("cinematic"), sort_keys=True, ensure_ascii=False, default=str)
    return ver if key(a) != key(b) else None


def rigface_tag(battle_id, scene_id):
    """RIGFACE_VERSION nếu cảnh có vai nói thoại vẽ bằng hình người chung (lính/dân, hoặc nhân vật chưa có
    tài sản): đầu hình chung nay có tai, mũi, mắt, mày, miệng (rig._rig_face), chỉ các cảnh đó dựng lại."""
    d = director_doc(battle_id)
    sc = next((x for x in d.get("scenes", []) if x.get("id") == scene_id), None)
    if sc is None:
        return None
    lit = next((x for x in literary_doc(battle_id).get("scenes", []) if x.get("id") == scene_id), {})
    try:
        script = build_engine_script(battle_id, sc, lit)
    except Exception:
        return None
    for g in script.get("groups", []):
        if str(g.get("id", "")).startswith("cast_") and not _char_asset_exists(str(g.get("unit", ""))):
            return RIGFACE_VERSION
    return None


NOBOAT_VERSION = "noboat-1"


@functools.lru_cache(maxsize=None)
def noboat_tag(battle_id, scene_id):
    """NOBOAT_VERSION nếu cảnh bỏ thuyền của trận gốc vì bối cảnh không có nước (chỉ dựng lại các đoạn đó)."""
    d = director_doc(battle_id)
    sc = next((x for x in d.get("scenes", []) if x.get("id") == scene_id), None)
    if sc is None:
        return None
    lit = next((x for x in literary_doc(battle_id).get("scenes", []) if x.get("id") == scene_id), {})
    try:
        script = build_engine_script(battle_id, sc, lit)
    except Exception:
        return None
    return NOBOAT_VERSION if script.get("noboat") else None


@functools.lru_cache(maxsize=None)
def figmin_tag(battle_id, scene_id):
    """FIGMIN_VERSION nếu cảnh có khung rộng/cao trên bãi thưa được phóng cho người đủ lớn (chỉ dựng lại các đoạn đó)."""
    d = director_doc(battle_id)
    sc = next((x for x in d.get("scenes", []) if x.get("id") == scene_id), None)
    if sc is None:
        return None
    lit = next((x for x in literary_doc(battle_id).get("scenes", []) if x.get("id") == scene_id), {})
    try:
        script = build_engine_script(battle_id, sc, lit)
    except Exception:
        return None
    beats = (script.get("cinematic") or {}).get("beats") or []
    if figmin3_on(battle_id):
        global FIGMIN3_VERSION
        keep = FIGMIN3_VERSION
        try:
            FIGMIN3_VERSION = None
            b0 = (build_engine_script(battle_id, sc, lit).get("cinematic") or {}).get("beats") or []
        except Exception:
            b0 = None
        finally:
            FIGMIN3_VERSION = keep

        def sig(bs):
            return [(round(b.get("t", 0), 3), b.get("group"), b.get("minfig"), (b.get("cu") or {}).get("s")) for b in bs]
        if b0 is not None and sig(b0) != sig(beats):
            return FIGMIN3_VERSION
    return FIGMIN_VERSION if any(b.get("minfig") for b in beats) else None


TALLCAST_VERSION = "tallcast-1"


@functools.lru_cache(maxsize=None)
def _tall_cast_ids():
    """nhân vật vẽ kèm ngựa/voi (người cưỡi cao hơn người đứng)."""
    import glob as _glob
    import re as _re
    out = set()
    for f in _glob.glob(os.path.join(ROOT, "engine", "assets", "characters", "NV*.py")):
        try:
            src = open(f, encoding="utf-8").read()
        except OSError:
            continue
        if _re.search(r"_horse\(|_elephant\(|def _voi|elephant", src):
            out.add(os.path.basename(f)[:-3])
    return frozenset(out)


@functools.lru_cache(maxsize=None)
def tallcast_tag(battle_id, scene_id):
    """TALLCAST_VERSION nếu cảnh có khung cận/phản ứng trên một nhân vật đứng cạnh người cưỡi ngựa/voi
    (khung giữ đầu người cưỡi trong hình: chỉ dựng lại các đoạn đó)."""
    d = director_doc(battle_id)
    sc = next((x for x in d.get("scenes", []) if x.get("id") == scene_id), None)
    if sc is None:
        return None
    lit = next((x for x in literary_doc(battle_id).get("scenes", []) if x.get("id") == scene_id), {})
    try:
        script = build_engine_script(battle_id, sc, lit)
    except Exception:
        return None
    cast = {g["id"]: g for g in script.get("groups", []) if g["id"].startswith("cast_")}
    tall = {g for g in cast if g[5:] in _tall_cast_ids()}
    if not tall or sum(g.get("count", 0) for g in cast.values()) < 2:
        return None
    for b in (script.get("cinematic") or {}).get("beats") or []:
        cu = b.get("cu")
        if cu and cu.get("s", 0) >= 0.2 and b.get("group") in cast and b.get("group") not in tall:
            return TALLCAST_VERSION
    return None


@functools.lru_cache(maxsize=None)
def mountcast_tag(battle_id, scene_id):
    """film_cast.MOUNT_VERSION nếu cảnh trận có vai diễn là tướng cưỡi ngựa (tài sản nhân vật) — sprites thu về cỡ
    thật bên lính đứng (21/12, #41 P25 T39): chỉ dựng lại các đoạn đó."""
    from .film_cast import MOUNT_VERSION, mount_scale
    from . import assets as _assets
    if not MOUNT_VERSION:
        return None
    d = director_doc(battle_id)
    sc = next((x for x in d.get("scenes", []) if x.get("id") == scene_id), None)
    if sc is None:
        return None
    lit = next((x for x in literary_doc(battle_id).get("scenes", []) if x.get("id") == scene_id), {})
    try:
        script = build_engine_script(battle_id, sc, lit)
    except Exception:
        return None
    for g in script.get("groups", []):
        unit = str(g.get("unit") or "")
        if g.get("count", 0) > 0 and unit.startswith("NV"):
            try:
                mod = _assets.load("characters", unit)
            except Exception:
                mod = None
            if mount_scale(mod) < 1.0:
                return MOUNT_VERSION
    return None


CLOSERUN_VERSION = "closerun-1"


@functools.lru_cache(maxsize=None)
def closerun_tag(battle_id, scene_id):
    """CLOSERUN_VERSION nếu cảnh có chuỗi cận thoại dài hơn CLOSE_RUN được chen một khung hai người
    (21/12, báo cáo P31 T49-S02): chỉ dựng lại các đoạn đó."""
    d = director_doc(battle_id)
    sc = next((x for x in d.get("scenes", []) if x.get("id") == scene_id), None)
    if sc is None:
        return None
    lit = next((x for x in literary_doc(battle_id).get("scenes", []) if x.get("id") == scene_id), {})
    try:
        script = build_engine_script(battle_id, sc, lit)
    except Exception:
        return None
    beats = (script.get("cinematic") or {}).get("beats") or []
    return CLOSERUN_VERSION if any(b.get("_closerun") for b in beats) else None


# dân đi lại hậu cảnh dàn cảnh đứng lệch một bên và đi ra xa (21/12, P42 T66-S10). Không cộng vào băm: chỉ áp
# dụng cho các đoạn dựng mới/dựng lại vì lý do khác (147 đoạn đã dựng không bị buộc dựng lại).
STAGEAMB_VERSION = "stageamb-1"


TALLARMY_VERSION = "tallarmy-1"


@functools.lru_cache(maxsize=None)
def tallarmy_tag(battle_id, scene_id):
    """TALLARMY_VERSION nếu cảnh có voi/tướng ngựa/kỵ cung (hay nhân vật cưỡi) và một khung có thể nới để giữ
    đầu họ (cận/vừa s ≥ 0,1, khung phóng theo cỡ người, khung thấp/vừa nhắm một nhóm), hoặc có khung cận
    0,1 ≤ s < 0,2 cạnh nhân vật khác: chỉ dựng lại các đoạn đó (21/12, báo cáo P04 T05-S08)."""
    d = director_doc(battle_id)
    sc = next((x for x in d.get("scenes", []) if x.get("id") == scene_id), None)
    if sc is None:
        return None
    lit = next((x for x in literary_doc(battle_id).get("scenes", []) if x.get("id") == scene_id), {})
    try:
        script = build_engine_script(battle_id, sc, lit)
    except Exception:
        return None
    groups = script.get("groups", [])
    tall = any(g.get("count", 0) > 0 and (g.get("unit") in TALL_UNITS or g.get("unit") in _tall_cast_ids())
               for g in groups)
    cast_n = sum(g.get("count", 0) for g in groups if g["id"].startswith("cast_"))
    for b in (script.get("cinematic") or {}).get("beats") or []:
        s = (b.get("cu") or {}).get("s", 0)
        if tall and (s >= TALL_MIN_S or b.get("minfig") or b.get("tallfit")):
            return TALLARMY_VERSION
        if cast_n >= 2 and TALL_MIN_S <= s < 0.2:
            return TALLARMY_VERSION
    return None


# --------------------------------------------------------------------------- chữ trên màn hình (OST)
OST_VERSION = "ost-1"
OST_FILE = os.path.join(ROOT, "screenplay", "onscreen_text.json")
_OST = {}


def _ost_data():
    try:
        mt = os.path.getmtime(OST_FILE)
    except OSError:
        return {}
    if _OST.get("mt") != mt:
        with open(OST_FILE, encoding="utf-8") as f:
            _OST.update(mt=mt, data=json.load(f))
    return _OST["data"]


def _ost(ana, plan, offset, maps):
    """bảng chữ theo nhịp hình của cảnh trận (do tools/claude_ost.py soạn); không đè bản đồ."""
    data, out = _ost_data(), []
    for b in (plan or {}).get("beats") or []:
        v = data.get(b.get("id"))
        if not v or b.get("start_ms") is None:
            continue
        o0 = (b["start_ms"] - ana["start_ms"]) / 1000.0 + 0.6
        o1 = min((b["end_ms"] - ana["start_ms"]) / 1000.0 - 0.4,
                 o0 + {"label": 14.0, "title": 6.5}.get(v["kind"], 9.0))
        if o1 - o0 < 2.0:
            continue
        if any(m["t0"] < o1 + offset and m["t1"] > o0 + offset for m in maps):
            continue
        out.append({"t": round(o0 + offset, 3), "dur": round(o1 - o0, 3), "kind": v["kind"], "lines": v["lines"]})
    return out


def ost_tag(battle_id, scene_id):
    """OST_VERSION + băm chữ của cảnh trận, hoặc None: chỉ cảnh có chữ dựng lại khi chữ đổi."""
    e = sorted((k, v["kind"], v["lines"]) for k, v in _ost_data().items() if v.get("scene") == scene_id)
    if not e:
        return None
    import zlib
    return f"{OST_VERSION}:{zlib.crc32(json.dumps(e, ensure_ascii=False).encode()):08x}"
