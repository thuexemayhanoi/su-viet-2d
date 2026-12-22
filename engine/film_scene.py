# -*- coding: utf-8 -*-
"""Dựng cảnh phim KHÔNG phải trận (triều đình, trại, làng, bờ sông, lời dẫn trên phong cảnh,
nhân vật đối thoại) từ kế hoạch đạo diễn + kịch bản văn học ra video (không tiếng).

  python -m engine.film_scene P13 P13-S01 --stills 5,20 --out out/scene_tests/
  python -m engine.film_scene P13 P13-S02 --start-ms 253000 --end-ms 266000 --out out/scene_tests/s02.mp4

Giao diện cho bộ ráp phim:

  render_scene(film_plan, scene_plan, literary_scene, out_mp4, *, res=(1280, 720), fps=24,
               start_ms=None, end_ms=None, cue_timing=None, stills=None) -> dict

- film_plan: screenplay/director/films/Pxx.json; scene_plan: một phần tử "scenes" của nó;
  literary_scene: cảnh cùng id trong screenplay/films/Pxx.json.
- start_ms/end_ms: mốc tuyệt đối trong phim (ms) để dựng một đoạn con của cảnh.
- cue_timing: {cue_id: (start_s, end_s)} theo giây TUYỆT ĐỐI trong phim (cùng đồng hồ với
  voice_cues.start_ms/1000) của tiếng TTS thật → miệng chỉ động khi nhân vật đó nói.
  Nhận cả {cue_id: {"start_s":..,"end_s":..}} hoặc {"start_ms":..,"end_ms":..}.
- stills: danh sách giây TÍNH TỪ đầu đoạn dựng (start_ms hoặc đầu cảnh) → ghi PNG thay video.
  out_mp4 là thư mục (kết thúc bằng '/' hoặc không có đuôi .mp4) thì ghi <thư mục>/<scene>_tXXX.X.png.
- Trả về: duration_s, frames, warnings, shots_rendered (+ out, stills, ms_per_frame).

Chữ trên khung chỉ có: thẻ tựa phim, thẻ tên nhân vật, chú thích địa danh/năm (hud.py). Lời dẫn
và thoại đi file SRT riêng. Không máu me.
"""
import argparse
import copy
import json
import math
import zlib
import os
import random
import re
import subprocess
import sys
import time

import cairo

from .core import clamp, smooth, lerp, mix
from . import hud
from .film_stage import Stage, Grade, LightProfile, load_data, load_asset, ROOT, _box_blur, day_exterior, moon_lift
from .film_cast import Actor, Cue, SpriteBank, MOUNT_VERSION, mount_scale
from .film_props import props_for, draw_prop, is_letter, is_paper, PAPER_VERSION
from . import film_props
from . import film_map
from . import film_rules as rules

NV_RE = re.compile(r"^NV\d{3}$")
YEAR_RE = re.compile(r"(?<!\d)(\d{1,4})(?!\d)")
NARRATOR = "Ngọc Linh"
CROWD = "Quân lính"          # người nói quần chúng trong kịch bản (không có mã NV)

# Tăng tay mỗi khi đổi cách dựng hình (bộ ráp phim dùng trong mã băm checkpoint từng đoạn).
RENDERER_VERSION = "film_scene-2026.12.21-12"

# Bối cảnh chọn theo luật chung (engine/film_rules.py: BC + chữ ánh sáng + chữ nhịp + tham số tài sản).
# Bảng dưới chỉ là NGOẠI LỆ chỉ đạo sản xuất của phim mẫu P13 (giữ hình đã duyệt); kịch bản có trường
# "setting_variant" thì trường đó thắng cả bảng. Tham số chuyển thẳng vào draw(...) của tài sản BC.
STAGE_OVERRIDES = {
    "P13-S01": {"variant": "lang"},
    "P13-S02": {"variant": "lau"},
    "P13-S03": {"variant": "calm"},
    "P13-S04": {"variant": "calm"},
    "P13-S06": {"variant": "calm"},
    "P13-S07": {"variant": "lau"},
    "P13-S09": {"variant": "noi_that", "den": True},
}
# Đổi bối cảnh từ một nhịp trở đi: (cảnh, chữ trong nhịp) → (BC, tham số). Kịch bản có trường
# "setting" ở nhịp (director beat) thì trường đó thắng.
BEAT_OVERRIDES = {
    ("P13-S11", "Hoa Lư"): ("BC24", {}),
}
# tên cũ (mã khác còn import)
SCENE_STAGE, BEAT_STAGE = STAGE_OVERRIDES, BEAT_OVERRIDES
# chữ cho biết cảnh có cưỡi ngựa/voi thật (khi đó giữ tài sản cưỡi)
RIDE_WORDS = ("cưỡi", "ngựa", "phi ngựa", "lưng ngựa", "voi", "kỵ")
MILITARY_WORDS = ("lính", "quân", "trại", "canh gác", "gác", "giáp", "giáo", "doanh", "tướng", "binh", "luyện")
# màu áo luân phiên cho vai quần chúng hư cấu (đồ dân K28 đổi màu để hai người khác nhau)
EXTRA_COLORS = ("#795548", "#4E5B6E", "#6B5A3E", "#5D6D4E", "#5B4A6B", "#8D6E63", "#3E4A52")

# Cảnh chỉ có lời dẫn MC: thêm vài người sinh hoạt ở hậu cảnh (đi lại, đứng gác) để khung không là phong cảnh
# trống suốt cả cảnh (21/12: 247 cảnh ≈ 805 phút). Không thêm ở nội cảnh và bối cảnh phía bên kia/nước ngoài.
LIFE_VERSION = "life-1"
LIFE_FOREIGN = {"BC07", "BC27", "BC28", "BC30", "BC32", "BC35", "BC52", "BC74", "BC75", "BC76"}
LIFE_GUARDS = {"fortress", "fortress_stone", "camp", "fort_small", "mountain_pass"}
LIFE_WATER = "boat1"     # sông/biển: thêm một thuyền lớn có người chèo ở giữa dòng (21/12, báo cáo P31)
LIFE_RIVERBANK = "bank1"  # sông có bờ gần dưới dải nước: thêm 1 người đứng + 1 người đi trên bờ (21/12, báo cáo P26 BC42 vắng)
# bank2 (21/12, báo cáo P23 BC38): người đứng trên bờ đặt depth 1,6 → chân y = sàn − 0,08H lọt vào dải nước
# (người đứng giữa sông/hồ). Nay giới hạn depth để chân luôn dưới mép dưới dải nước; bờ quá mỏng thì không đặt.
# Kèm: khung sân khấu cắt đầu/chân người sinh hoạt theo mép trên/dưới (người khổng lồ mất đầu) → bỏ người đó.
LIFE_BANK_VERSION = "bank2"
LIFE_SHORE = "shore1"    # sông/đầm không có dải nước ngang (bãi triều, nhìn từ trên): người đi lại trên bãi (21/12, P12)
LIFE_TEMPLE = "temple1"  # đền/chùa (preset temple): một người dâng hương đứng ở sân (21/12, báo cáo P19-S08 BC33 đêm vắng)
LIFE_PALACE = "guard1"   # cung điện: hai lính gác đứng hai bên (21/12, báo cáo P11: sân cung vắng)
# bối cảnh phía bên kia có quân phục riêng: lính gác mặc quân phục phe đó; bến/biển phía bên kia: thuyền có người
# chèo (thuyền không mang trang phục phe nào). 21/12, báo cáo P16: bến Khâm Châu, thành Liêm Châu vắng người.
LIFE_FOREIGN_V = "foreign1"
LIFE_FOREIGN_KIT = {"BC28": "K13", "BC30": "K13", "BC32": "K13", "BC52": "K20"}


def _setting_info(sid):
    return load_data("settings").get(sid or "", {})


def setting_watery(sid):
    info = _setting_info(sid)
    pr = info.get("preset", "")
    return info.get("loai", "") in ("Sông", "Biển", "Đầm lầy", "Đồng lầy") or "river" in pr or "sea" in pr


_WATER_FOUND = {}


def _water_found(sid):
    """bối cảnh sông/biển có dải nước dò được (ban ngày) hay không (vd. BC21 bãi cọc triều rút: không)."""
    if sid not in _WATER_FOUND:
        light = LightProfile("", _setting_info(sid))
        light.tod = "morning"
        _WATER_FOUND[sid] = Stage(sid, 640, 360, light, [], 1, {}).water is not None
    return _WATER_FOUND[sid]


def setting_temple(sid):
    return _setting_info(sid).get("preset", "") == "temple"


def setting_palace(sid):
    return _setting_info(sid).get("preset", "") == "palace"


def life_tag(lscene, dscene, sid):
    """nhãn phiên bản đời sống nền của một đoạn (film_build cộng vào băm): None khi cảnh có người nói.
    Sông/biển và cung điện có nhãn riêng nên sửa đời sống ở đó chỉ dựng lại các đoạn đó."""
    if not wants_life(lscene, dscene):
        return None
    tag = LIFE_VERSION
    if sid in LIFE_FOREIGN:
        if LIFE_FOREIGN_V and (sid in LIFE_FOREIGN_KIT or (setting_watery(sid) and _water_found(sid))):
            tag += "+" + LIFE_FOREIGN_V
    else:
        if setting_watery(sid):
            tag += "+" + (LIFE_WATER if _water_found(sid) else LIFE_SHORE)
            if LIFE_RIVERBANK and _water_found(sid):
                tag += "+" + LIFE_RIVERBANK
        elif setting_palace(sid):
            tag += "+" + LIFE_PALACE
        elif LIFE_TEMPLE and setting_temple(sid):
            tag += "+" + LIFE_TEMPLE
    return tag


def wants_life(lscene, dscene, cue_timing=None):
    """True khi cảnh chỉ có lời dẫn (không vai nói, không quần chúng nói, không ứng viên khung thoại).
    film_build dùng cùng hàm này để chỉ dựng lại đúng các đoạn đó khi LIFE_VERSION đổi."""
    for ln in (lscene or {}).get("lines") or []:
        if (ln.get("speaker") or NARRATOR) != NARRATOR:
            return False
    for b in (dscene or {}).get("beats") or []:
        for sh in b.get("shots") or []:
            if sh.get("visible_dialogue_candidates"):
                return False
    return True


WATER_VERSION = "water-1"
_WATER_CACHE = {}


def water_tag(lscene, dscene, sid):
    """nhãn cho đoạn mà dải nước chỉ dò được nhờ bản vẽ ban ngày (hoàng hôn/đêm, Stage.water_fallback):
    film_build cộng vào băm để chỉ dựng lại đúng các đoạn đó. None với cảnh không có nước."""
    info = load_data("settings").get(sid or "", {})
    if not setting_watery(sid):
        return None
    text = ((lscene or {}).get("light") or (dscene or {}).get("source_light") or "")
    tod = LightProfile(text, info).tod
    if tod == "morning":
        return None
    key = (sid, tod)
    if key not in _WATER_CACHE:
        light = LightProfile(text, info)
        st = Stage(sid, 640, 360, light, [], 1, {})
        _WATER_CACHE[key] = bool(getattr(st, "water_fallback", False))
    return f"{WATER_VERSION}:{tod}" if _WATER_CACHE[key] else None


MAPWIN_VERSION = "mapwin-1"


def mapwin_tag(dscene):
    """MAPWIN_VERSION khi cảnh có cửa sổ bản đồ (META.scene_windows) trải từ nhịp thứ hai trở đi: diễn tiến
    bản đồ ở các nhịp đó nay chạy tiếp từ đầu cửa sổ. film_build cộng vào băm, chỉ các đoạn đó dựng lại."""
    sid = (dscene or {}).get("id") or ""
    if not sid:
        return None
    mod = load_asset("maps", "MAP_" + sid.split("-")[0])[0]
    for b in (dscene or {}).get("beats") or []:
        t0, t1 = b.get("start_ms", 0) / 1000.0, b.get("end_ms", 0) / 1000.0
        span = rules.window_span(mod, sid, t0, t1)
        if span and (span[0] < t0 - 0.5 or span[1] > t1 + 0.5):
            return MAPWIN_VERSION
    return None


MAPFLOOR_VERSION = "mapfloor-1"
MAP_FLOOR = 0.30
MAP_RAMP_MAX = 45.0


def mapfloor_tag(film_plan, dscene, lscene):
    """MAPFLOOR_VERSION khi cảnh có khung sơ đồ theo hợp đồng mới (tài sản nhận progress, tự vẽ tựa/thẻ): nền và
    tên vùng nay có ngay từ đầu, nhãn hiện dần trong ≤45 s. film_build cộng vào băm, chỉ các cảnh đó dựng lại."""
    if not dscene or dscene.get("battle_ref") or "beats" not in dscene:
        return None
    try:
        r = SceneRenderer(film_plan, dscene, lscene or {}, 320, 180, 24, None, [])
    except Exception:
        return None
    for s in r.shots:
        if s.mode == "map" and getattr(s, "map", None) and getattr(s, "map_anim", None) is None \
                and rules.accepts(s.map[0].draw, "progress"):
            return MAPFLOOR_VERSION
    return None


def propword_tag(film_plan, dscene, lscene):
    """film_props.PROPWORD_VERSION khi so khớp nguyên từ đổi khung chèn đạo cụ của cảnh (shot đổi chế độ hoặc đạo
    cụ) so với so khớp chuỗi con cũ. film_build cộng vào băm, chỉ các cảnh đó dựng lại (21/12, báo cáo P21-S02)."""
    global props_for
    if not film_props.PROPWORD_VERSION or not dscene or dscene.get("battle_ref") or "beats" not in dscene:
        return None
    texts = [b.get("source_beat", "") or "" for b in dscene.get("beats") or []]
    d2 = bool(film_props.PROPWORD2_VERSION) and any(film_props.props_for_v1(x) != film_props.props_for(x) for x in texts)
    d1 = any(film_props.props_for_substr(x) != film_props.props_for_v1(x) for x in texts)
    if not d1 and not d2:
        return None
    sig = lambda r: [(s.mode, getattr(s, "prop", None)) for s in r.shots]  # noqa: E731

    def build(fn):
        global props_for
        saved, props_for = props_for, fn
        try:
            return sig(SceneRenderer(film_plan, dscene, lscene or {}, 320, 180, 24, None, []))
        finally:
            props_for = saved

    try:
        v1 = build(film_props.props_for_v1)
        # propword-2 (quả cam, đồ đan tre, "chiếu" = tấm chiếu): chỉ cảnh có khung chèn đổi so với propword-1
        if d2 and build(film_props.props_for) != v1:
            return film_props.PROPWORD2_VERSION
        if d1 and build(film_props.props_for_substr) != v1:
            return film_props.PROPWORD_VERSION
    except Exception:
        return None
    return None


MILCLONE_VERSION = "milclone-1"


def milclone_tag(film_plan, dscene, lscene):
    """MILCLONE_VERSION khi cảnh có từ hai lính vô danh cùng quân phục nói (nay người thứ hai đeo cung, áo sẫm hơn).
    film_build cộng vào băm, chỉ các cảnh đó dựng lại (21/12, báo cáo P21-S07)."""
    if not dscene or dscene.get("battle_ref") or "beats" not in dscene:
        return None
    try:
        r = SceneRenderer(film_plan, dscene, lscene or {}, 320, 180, 24, None, [])
    except Exception:
        return None
    return MILCLONE_VERSION if getattr(r, "milclone", False) else None


OSTDUP_VERSION = "ostdup-1"


def ostdup_tag(film_plan, dscene, lscene, t0_ms=None, t1_ms=None):
    """OSTDUP_VERSION khi trong đoạn [t0, t1] có nhãn góc (địa danh/tên/năm) trùng thời gian với bảng chữ trên
    màn hình: nay nhãn cũ mờ đi khi bảng hiện. film_build cộng vào băm, chỉ các đoạn đó dựng lại."""
    if not dscene or not ost_entries(dscene):
        return None
    try:
        r = SceneRenderer(film_plan, dscene, lscene or {}, 640, 360, 24, None, [])
    except Exception:
        return None
    lo = (t0_ms if t0_ms is not None else dscene.get("start_ms", 0)) / 1000.0
    hi = (t1_ms if t1_ms is not None else dscene.get("end_ms", 0)) / 1000.0
    caps = [(a, a + d, x) for a, d, x in r.place_captions]
    caps += [(sh.title[0], sh.title[0] + sh.title[1], sh.title[2]) for sh in r.shots if sh.title]
    caps += [(sh.caption[0], sh.caption[0] + sh.caption[1], sh.caption[2]) for sh in r.shots if sh.caption]
    for a, b, txt in caps:
        for o0, odur, _, lines in r.ost_windows:
            x0, x1 = max(a, o0, lo), min(b, o0 + odur, hi)
            if x1 > x0 and ost_dup(txt, lines):
                return OSTDUP_VERSION
    return None


_DUP_STOP = {"năm", "thế", "kỷ", "thời", "nhà", "quân", "sông", "thành", "phủ", "vùng", "cảnh", "và", "của", "sau",
             "trước", "theo", "truyền", "thuyết"}


def _dup_tokens(text):
    low = (text or "").lower()
    nums = set(re.findall(r"\d{2,4}", low))
    words = [w for w in re.findall(r"[^\W\d_]+", text or "") if w[:1].isupper() and w.lower() not in _DUP_STOP]
    # tên riêng: cặp hai chữ hoa liền nhau (Đông Quan, Lê Lễ) để "Đông" một mình không đủ trùng
    pairs = {(a.lower(), b.lower()) for a, b in zip(words, words[1:])}
    return nums, pairs


def ost_dup(caption, lines):
    """nhãn góc cũ trùng nội dung bảng chữ: cùng số năm, hoặc cùng một tên riêng hai chữ."""
    cn, cp = _dup_tokens(caption)
    on, op = _dup_tokens(" · ".join(lines or []))
    return bool(cn & on) or bool(cp & op)


CAMVAR_VERSION = "camvar-1"


def camvar_tag(film_plan, dscene, lscene, t0_ms=None, t1_ms=None):
    """CAMVAR_VERSION khi đoạn [t0, t1] có shot rộng không người dùng chuyển động máy mới (lia/đẩy/lùi/nâng)."""
    if not dscene or dscene.get("battle_ref") or "beats" not in dscene:
        return None
    try:
        r = SceneRenderer(film_plan, dscene, lscene or {}, 640, 360, 24, None, [])
    except Exception:
        return None
    lo = (t0_ms if t0_ms is not None else dscene.get("start_ms", 0)) / 1000.0
    hi = (t1_ms if t1_ms is not None else dscene.get("end_ms", 0)) / 1000.0
    for sh in r.shots:
        if getattr(sh, "camvar", False) and sh.t1 > lo and sh.t0 < hi:
            return CAMVAR_VERSION
    return None


SHOTVAR_VERSION = "shotvar-1"
# shotvar-1: một bố cục (cùng bối cảnh, cùng người trong khung, cùng cỡ) lặp lần thứ ba trong một cảnh → đổi sang
# bố cục ít dùng nhất: khung đôi → khung đơn người nói/người nghe hoặc cận; khung đơn → cận hoặc khung nhóm;
# phong cảnh không người → điểm nhìn khác (thuyền/chân trời/cò/mặt đất/người sinh hoạt). (22/12, bảng khung P14 cung
# điện, P17 Ung Châu, P18 sông BC31, P35 BC51: 20–25 khung gần trùng mỗi phim, camera 7–7,5)


_SIGC_CACHE = {}
# chỉ phim chưa qua duyệt hình (REVIEW_FAIL) hoặc chưa dựng lúc phát hành (22/12 01:23 UTC); phim đã PASS giữ bản đã duyệt.
# Rút ra khi PASS trên mã cũ: P36 (máy 4, 01:18).
SHOTVAR_FILMS = frozenset("P11 P12 P13 P14 P15 P16 P17 P18 P20 P23 P27 P45 P46 "
                          "P19 P26 P29 P30 P33 P37 P38 P39 P40 P47 P48 P49 P50".split())


def shotvar_on(film_plan, dscene):
    fid = (film_plan or {}).get("id") or str((dscene or {}).get("id", "")).split("-")[0]
    return bool(SHOTVAR_VERSION) and fid in SHOTVAR_FILMS


PALACELIFE_VERSION = "palacelife-1"
# palacelife-1: sân cung toàn lời dẫn chỉ có hai lính gác đứng sát hai mép → phần lớn khung lời dẫn là bia đá/lư hương
# không người (22/12, máy 2 P11-S03/S05 sân Đại La đêm, camera 7,5). Thêm một văn quan đứng giữa–trái sân và một người
# đi chậm qua sân (K28). Cùng danh sách phim với shotvar-1 (phim chưa PASS).


def palacelife_on(film_plan, dscene):
    fid = (film_plan or {}).get("id") or str((dscene or {}).get("id", "")).split("-")[0]
    return bool(PALACELIFE_VERSION) and fid in SHOTVAR_FILMS


def palacelife_tag(film_plan, dscene, lscene, t0_ms=None, t1_ms=None):
    """PALACELIFE_VERSION cho mọi đoạn của cảnh sân cung toàn lời dẫn có thêm người sinh hoạt (người vẽ ở mọi khung)."""
    if not palacelife_on(film_plan, dscene) or not dscene or dscene.get("battle_ref") or "beats" not in dscene:
        return None
    try:
        r = SceneRenderer(film_plan, dscene, lscene or {}, 640, 360, 24, None, [])
    except Exception:
        return None
    return PALACELIFE_VERSION if any(getattr(a, "palacelife", False) for a in r.life) else None


INSRUN_VERSION = "insrun-1"
# insrun-1: hai cận đạo cụ liền nhau (cùng nhịp "Cận giỏ…", "Cận mép vải…") → shot sau thành khung người đang có
# mặt hoặc bối cảnh có sự sống; đạo cụ đứng yên không còn chiếm 20–40 s liền (22/12, báo cáo P47 ~2840 s, P19 ~43:00
# giỏ tre không người; P18 tấm vải lặp ba lần). Cùng danh sách phim với shotvar-1 (phim chưa PASS).


def insrun_on(film_plan, dscene):
    fid = (film_plan or {}).get("id") or str((dscene or {}).get("id", "")).split("-")[0]
    return bool(INSRUN_VERSION) and fid in SHOTVAR_FILMS


NIGHTLIFE_VERSION = "nightlife-1"
# nightlife-1 (22/12, máy 5 P49-S01 đèo đêm ~108 s, camera 7,5): lifecam-2 để 1/4 khung lời dẫn là phong cảnh không
# người; ban đêm/hoàng hôn không thuyền, không cò thì khung ấy chỉ còn trời tối và bóng cây. Nay cảnh tối dùng khung
# người sinh hoạt cả ở lượt ấy. Chỉ phim chưa PASS.
# P12, P27 rút ra 22/12 05:10: đã PASS trên bản dựng trước 85b341a (giữ bản đã chấm, mã băm khớp lại)
NIGHTLIFE_FILMS = frozenset("P11 P13 P14 P15 P16 P17 P18 P19 P20 P23 P26 P29 P30 P37 P38 P39 P40 "
                            "P45 P46 P47 P49 P50".split())


def nightlife_on(film_plan, dscene):
    fid = (film_plan or {}).get("id") or str((dscene or {}).get("id", "")).split("-")[0]
    return bool(NIGHTLIFE_VERSION) and fid in NIGHTLIFE_FILMS


BOATCLOSE_VERSION = "boatclose-1"
BOATCLOSE_FILMS = NIGHTLIFE_FILMS - frozenset("P30 P38 P50".split())     # P30, P38, P50 PASS trước bản này
# boatclose-1 (22/12, máy 2 P13 camera 7,5: "mặt sông chỉ có thuyền tí hon", "làng ven sông không người"): cảnh lời
# dẫn ven sông không có người sinh hoạt — khung thuyền nhắm thuyền lớn nhất và đủ gần để thấy người chèo; khung
# chân trời/mặt đất không người thành khung thuyền, chỉ giữ 1/4 làm khung thở. Cùng danh sách phim với nightlife-1.


WALKGROUND_VERSION = "walkground-1"
# walkground-1 (22/12, máy 3 P23 ~239,5 s, camera 7): khung lia theo người sinh hoạt đi xa (độ sâu ≥ 2) ở máy 2,3
# làm người lơ lửng — người vẽ trên mặt phẳng gần còn sân/nhà/tường ở lớp giữa có thị sai, càng phóng càng lệch
# (2,3: chân trên mái nhà; 1,5: vẫn lệch ở rừng đêm P37; 1,15–1,2: chạm nền). Nay giới hạn 1,2 cho người đi xa.
# Cùng danh sách phim với boatclose-1 (phim chưa PASS).


WALKGROUND_FILMS = BOATCLOSE_FILMS - frozenset("P26 P39 P45".split())    # P26, P39, P45 PASS trước bản này


def walkground_on(film_plan, dscene):
    fid = (film_plan or {}).get("id") or str((dscene or {}).get("id", "")).split("-")[0]
    return bool(WALKGROUND_VERSION) and fid in WALKGROUND_FILMS


LAMPFIT_FILMS = WALKGROUND_FILMS     # phim chưa PASS lúc phát hành lampfit-1 (đạo cụ: film_props.LAMPFIT_VERSION)


def lampfit_tag(film_plan, dscene, lscene, t0_ms=None, t1_ms=None):
    """film_props.LAMPFIT_VERSION khi đoạn có khung chèn đèn dầu (đèn nay đo theo thân, không theo quầng sáng)."""
    from .film_props import LAMPFIT_VERSION
    fid = (film_plan or {}).get("id") or str((dscene or {}).get("id", "")).split("-")[0]
    if not LAMPFIT_VERSION or fid not in LAMPFIT_FILMS or not dscene or dscene.get("battle_ref") or "beats" not in dscene:
        return None
    lo = (t0_ms if t0_ms is not None else dscene.get("start_ms", 0)) / 1000.0
    hi = (t1_ms if t1_ms is not None else dscene.get("end_ms", 0)) / 1000.0
    try:
        r = SceneRenderer(film_plan, dscene, lscene or {}, 640, 360, 24, None, [])
    except Exception:
        return None
    if any(s.mode == "insert" and s.prop == "lamp" and s.t1 > lo and s.t0 < hi for s in r.shots):
        return LAMPFIT_VERSION
    return None


def walkground_tag(film_plan, dscene, lscene, t0_ms=None, t1_ms=None):
    """WALKGROUND_VERSION khi giới hạn máy cho người đi xa đổi ít nhất một shot trong [t0, t1]."""
    global WALKGROUND_VERSION
    if not walkground_on(film_plan, dscene) or not dscene or dscene.get("battle_ref") or "beats" not in dscene:
        return None
    lo = (t0_ms if t0_ms is not None else dscene.get("start_ms", 0)) / 1000.0
    hi = (t1_ms if t1_ms is not None else dscene.get("end_ms", 0)) / 1000.0
    keep = WALKGROUND_VERSION
    try:
        r = SceneRenderer(film_plan, dscene, lscene or {}, 640, 360, 24, None, [])
        WALKGROUND_VERSION = None
        r0 = SceneRenderer(film_plan, dscene, lscene or {}, 640, 360, 24, None, [])
    except Exception:
        return None
    finally:
        WALKGROUND_VERSION = keep
    if _shot_sig(r, lo, hi) != _shot_sig(r0, lo, hi):
        return WALKGROUND_VERSION
    return None


SEAFLOOR_FILMS = WALKGROUND_FILMS - frozenset({"P23", "P37", "P40", "P46"})   # phim chưa PASS lúc phát hành seafloor-1


def seafloor_on(film_plan, dscene):
    from .film_stage import SEAFLOOR_VERSION
    fid = (film_plan or {}).get("id") or str((dscene or {}).get("id", "")).split("-")[0]
    return bool(SEAFLOOR_VERSION) and fid in SEAFLOOR_FILMS


def seafloor_tag(film_plan, dscene, lscene, t0_ms=None, t1_ms=None):
    """film_stage.SEAFLOOR_VERSION khi đoạn dùng bối cảnh biển không bờ gần (thêm dải bờ đá, thuyền lùi lên trên)."""
    from .film_stage import SEAFLOOR_VERSION
    if not seafloor_on(film_plan, dscene) or not dscene or dscene.get("battle_ref") or "beats" not in dscene:
        return None
    lo = (t0_ms if t0_ms is not None else dscene.get("start_ms", 0)) / 1000.0
    hi = (t1_ms if t1_ms is not None else dscene.get("end_ms", 0)) / 1000.0
    try:
        r = SceneRenderer(film_plan, dscene, lscene or {}, 640, 360, 24, None, [])
        for s in r.shots:
            if s.t1 > lo and s.t0 < hi and s.mode != "map":
                r._use(s.stage_key or r.main_key)
                if getattr(r.stage, "shore", None) is not None:
                    return SEAFLOOR_VERSION
    except Exception:
        return None
    return None


DOCINS_VERSION = "docins-1"      # nhịp "Hình … văn thư/bức thư/chiếu" là khung chèn tờ giấy (P11 T19-S03, máy 4)
CASTLIFE_VERSION = "castlife-1"  # sân cung đêm có vai diễn: khung không người → khung người sinh hoạt (P11 T19-S03)
FIX65_FILMS = (SEAFLOOR_FILMS - frozenset({"P19"})       # phim chưa PASS lúc phát hành docins-1/castlife-1
               # cảnh trận dựng bằng film_scene mang mã trận (T19…), không mang mã phim: các trận chỉ thuộc phim chưa PASS
               | frozenset("T19 T21 T22 T23 T24 T25 T26 T27 T28 T29 T30 T32 T33 T46 T47 T75 T77 T78 T79".split()))
HARBORLIFE_VERSION = "harborlife-1"   # bến có cầu tàu: người dân trên cầu tàu (P16 BC27, máy 2: bến lặp 12/45 khung)
HARBOR_FOREIGN_KIT = {"BC27": "K13"}  # bến nước ngoài có cầu tàu: kit của người trên bến
HARBOR_FILMS = frozenset({"P16", "T25", "T26",   # harborlife-1/harborins-1: P16 (máy 2 báo)
                          "P15", "T23", "T24",    # P15: cửa sông Bạch Đằng 981 (máy 2, 11/57 khung trống)
                          "P20", "T32", "T33",    # P20: bờ nam Như Nguyệt (máy chính, 12/43 khung sông trống)
                          "P18", "T30"})          # P18: phòng tuyến sông Cầu ~12/47 khung sông trống; bến T30 (máy 4)
# bờ sông phe mình có dải bờ gần: lính gác/đi tuần thay dân (BC31: phòng tuyến nhà Lý bờ nam sông Như Nguyệt 1077)
RIVER_GUARD_KIT = {"BC31": "K14"}
# riverguard-2 (P15, máy 2 22/12 11:46: ~11/57 khung sông Bạch Đằng 981 trống/thuyền tí hon): bờ cửa sông BC22 của
# phim chưa PASS có lính Đinh – Tiền Lê gác. Theo phim vì BC22 cũng là bối cảnh của P13 (đã giao, giữ nguyên).
RIVER_GUARD_FILM_KIT = {"P15": {"BC22": "K12"}, "T23": {"BC22": "K12"}, "T24": {"BC22": "K12"}}
HARBOR_BATTLES = frozenset({"T25", "T26", "T30"})   # cảnh lời dẫn của trận P16 dựng bằng film_scene: khung thuyền gần (boatclose)
# cảnh sau khi thành bị chiếm / cảnh cố ý để trống: không thêm người đi tuần trên bến
HARBORINS_VERSION = "harborins-1"   # bến bỏ trống (sau khi thành bị chiếm): xen khung cận đồ vật bỏ lại trên bến
HARBOR_PROPS = ("basket", "oar", "pottery", "net", "sack")
HARBOR_AFTER_FALL = frozenset({"T25-S05", "T25-S06"})   # sau T25-S04 "Khâm Châu bị chiếm": không lính Tống tuần bến
HARBOR_EMPTY_WORDS = ("bị chiếm", "đã chiếm", "vắng", "khung trống", "bỏ lại", "sau trận", "bỏ dấu hiệu")
NIGHTGLOW_VERSION = "nightglow-1"     # đêm ngoài trời: quầng sáng ấm sau lưng người (P16 S10–S12 người lẫn vào nền)
NIGHTGLOW_FILMS = frozenset({"P16", "T25", "T26"})
_DOC_WORDS = ("văn thư", "bức thư", "lá thư", "phong thư", "tờ chiếu", "chiếu thư", "cuộn giấy")


# wallguard-1 (P17, máy 2 22/12 10:07): tường thành Ung Châu (BC30) + hào trống người ở các khung rộng, "tường + hào +
# một lính" lặp. Mặt thành có một hàng lính gác đứng sau lỗ châu mai (vẽ cùng lớp giữa, bị lỗ châu mai/tháp che):
# trước khi thành mất là lính Tống (K13), sau khi thành mất (P17-S09…S11) là quân Lý (K14). Bờ hào: trước khi vây
# (P17-S01…S03) lính Tống đi tuần; khi vây và sau đó là quân Lý (K14). Chỉ P17 và bản trận T28 của nó.
WALLGUARD_VERSION = "wallguard-1"
WALLGUARD_FILMS = frozenset({"P17", "T28"})
# tọa độ theo lớp giữa: walk = đường chân lỗ châu mai (phần chiều cao H), towers = khoảng có tháp (phần bề ngang lớp SW)
WALLGUARD_SETS = {"BC30": dict(walk=0.4597, towers=((0.045, 0.120), (0.428, 0.572), (0.878, 0.960)))}
WALLGUARD_PRESIEGE = frozenset({"P17-S01", "P17-S02", "P17-S03"})
WALLGUARD_FALLEN = frozenset({"P17-S09", "P17-S10", "P17-S11"})
WALLGUARD_H = 0.07           # chiều cao người trên mặt thành (phần H): đầu, vai nhô trên lỗ châu mai
# clothonce-1 (P18, máy 4 22/12 10:30): mô-típ "tay vô danh giũ/vắt tấm vải" lặp ở S03, S09, S12 thành ba khung chèn
# chồng vải xanh đứng yên. Giữ khung chèn ở lần đầu (S03); hai lần sau dựng khung sân khấu (người, bờ sông).
CLOTHONCE_VERSION = "clothonce-1"
CLOTHONCE_SCENES = frozenset({"P18-S09", "P18-S12"})
# harborquiet-1 (P18 T30-S03 ~1860–1884 s, máy 4): nhịp "mặt nước tĩnh" ở bến có cò thành chuỗi khung cò + thùng hàng
# không người ~25 s. Ở phim chưa PASS này, khung lẻ trong chuỗi lời dẫn có người sinh hoạt dựng khung người đứng/đi.
HARBORQUIET_VERSION = "harborquiet-1"
HARBORQUIET_FILMS = frozenset({"P18", "T30", "P15", "T23", "T24"})
# boatquiet-1 (P15 Bạch Đằng 981): khung toàn cảnh không vai (thẻ chữ năm, tên chiến dịch) xen khung lính gác bờ;
# khung phong cảnh (chân trời, mặt đất, cò) đổi thành khung thuyền gần có người chèo.
BOATQUIET_VERSION = "boatquiet-1"
BOATQUIET_FILMS = frozenset({"P15", "T23", "T24", "P16", "T25"})
# harborfall-1 (P16, máy 2 22/12 12:46: 7 khung bến Khâm Châu trống 11:59–22:59): bến sau khi thành bị chiếm (T25-S04,
# T25-S06, P16-S06) không để trống mà có quân Lý (K14) giữ bến, đi tuần cầu tàu.
HARBORFALL_VERSION = "harborfall-1"
HARBORFALL_FILMS = frozenset({"P16", "T25"})
# gourd-1 (P17-S03 06:00, máy 2): "Cận bầu nước trên đá" khớp chữ "nước" → khung chèn mặt nước gợn sóng phủ nửa khung
# (máy 2 thấy "sương tím chỉ thấy mái thành"). Bầu nước là vật đựng: vẽ bình nước (DC12 dạng bình). Chỉ P17.
GOURD_VERSION = "gourd-1"
GOURD_FILMS = frozenset({"P17"})


def clothonce_tag(film_plan, dscene, lscene):
    """clothonce-1 / harborquiet-1: các luật riêng cho P18 (máy 4 22/12) — mọi cảnh lời dẫn của P18 và T30."""
    if not dscene or dscene.get("battle_ref") or "beats" not in dscene:
        return None
    sid = str(dscene.get("id", ""))
    parts = []
    if CLOTHONCE_VERSION and sid in CLOTHONCE_SCENES:
        parts.append(CLOTHONCE_VERSION)
    if HARBORQUIET_VERSION and sid.split("-")[0] in HARBORQUIET_FILMS:
        parts.append(HARBORQUIET_VERSION)
    if BOATQUIET_VERSION and sid.split("-")[0] in BOATQUIET_FILMS:
        parts.append(BOATQUIET_VERSION + "+riverguard-2")
    if HARBORFALL_VERSION and sid.split("-")[0] in HARBORFALL_FILMS:
        parts.append(HARBORFALL_VERSION)
    return "+".join(parts) or None


def wallguard_tag(film_plan, dscene, lscene):
    """WALLGUARD_VERSION khi cảnh phim (hoặc cảnh trận dựng bằng film_scene) của P17/T28 dùng bối cảnh có mặt thành."""
    if not WALLGUARD_VERSION or not dscene or dscene.get("battle_ref") or "beats" not in dscene:
        return None
    fid = (film_plan or {}).get("id") or str((dscene or {}).get("id", "")).split("-")[0]
    if fid not in WALLGUARD_FILMS:
        return None
    parts = []
    if GOURD_VERSION and fid in GOURD_FILMS and any(
            "bầu nước" in str(b.get("source_beat", "")).lower() for b in dscene.get("beats") or []):
        parts.append(GOURD_VERSION)
    try:
        r = SceneRenderer(film_plan, dscene, lscene or {}, 320, 180, 24, None, [])
    except Exception:
        return "+".join(parts) or None
    if r._wg_spec():
        parts.insert(0, WALLGUARD_VERSION)
    return "+".join(parts) or None


# hatfit-1 (P13, máy 3 22/12 09:43): nón lá NV057 Lão ngư vành nằm trên đỉnh đầu → cận cảnh trông như nón lơ lửng.
# Tài sản nhận draw(..., hatfit=True) hạ nón ngang trán; chỉ bật cho phim chưa PASS có NV057 (P12/T20 đã giao giữ hình cũ).
HATFIT_VERSION = "hatfit-1"
HATFIT_FILMS = frozenset({"P11", "P13", "T21"})
HATFIT_ASSETS = frozenset({"NV057"})


def hatfit_tag(film_plan, dscene, lscene):
    """HATFIT_VERSION khi cảnh phim (hoặc cảnh trận dựng bằng film_scene) của phim trong HATFIT_FILMS có vai NV057."""
    if not HATFIT_VERSION or not dscene or dscene.get("battle_ref") or "beats" not in dscene:
        return None
    fid = (film_plan or {}).get("id") or str((dscene or {}).get("id", "")).split("-")[0]
    if fid not in HATFIT_FILMS:
        return None
    return HATFIT_VERSION if cast_asset_ids(film_plan, dscene, lscene) & HATFIT_ASSETS else None


def fix65_on(film_plan, dscene):
    fid = (film_plan or {}).get("id") or str((dscene or {}).get("id", "")).split("-")[0]
    return fid in FIX65_FILMS


def fix65_tag(film_plan, dscene, lscene, t0_ms=None, t1_ms=None):
    """phiên bản các luật gói #65–#66 (docins/castlife/harborlife/harborins, nightglow) khi chúng đổi đoạn [t0, t1]."""
    global DOCINS_VERSION, CASTLIFE_VERSION, HARBORLIFE_VERSION, HARBORINS_VERSION
    if not fix65_on(film_plan, dscene) or not dscene or dscene.get("battle_ref") or "beats" not in dscene:
        return None
    lo = (t0_ms if t0_ms is not None else dscene.get("start_ms", 0)) / 1000.0
    hi = (t1_ms if t1_ms is not None else dscene.get("end_ms", 0)) / 1000.0
    keep = (DOCINS_VERSION, CASTLIFE_VERSION, HARBORLIFE_VERSION, HARBORINS_VERSION)
    try:
        r = SceneRenderer(film_plan, dscene, lscene or {}, 640, 360, 24, None, [])
        DOCINS_VERSION = CASTLIFE_VERSION = HARBORLIFE_VERSION = HARBORINS_VERSION = None
        r0 = SceneRenderer(film_plan, dscene, lscene or {}, 640, 360, 24, None, [])
    except Exception:
        return None
    finally:
        DOCINS_VERSION, CASTLIFE_VERSION, HARBORLIFE_VERSION, HARBORINS_VERSION = keep
    parts = []
    if _shot_sig(r, lo, hi) != _shot_sig(r0, lo, hi) or [a.id for a in r.life] != [a.id for a in r0.life]:
        parts.append(f"{DOCINS_VERSION}+{CASTLIFE_VERSION}")
        if HARBORLIFE_VERSION and r._fid() in HARBOR_FILMS:
            parts.append(f"{HARBORLIFE_VERSION}+{HARBORINS_VERSION}")
    if NIGHTGLOW_VERSION:
        for sh in r.shots:
            if sh.t1 > lo and sh.t0 < hi and sh.mode == "stage":
                r._use(sh.stage_key or r.main_key)
                if r._glow_on():
                    parts.append(NIGHTGLOW_VERSION)
                    break
    return "+".join(parts) or None


OSTSIDE_VERSION = "ostside-1"
OSTSIDE_FILMS = WALKGROUND_FILMS - frozenset({"P23", "P37", "P40", "P46"})    # chưa PASS lúc phát hành (P37, P46 PASS trước)


def ostside_tag(film_plan, dscene, lscene, t0_ms=None, t1_ms=None, cue_timing=None):
    """OSTSIDE_VERSION khi một bảng chữ OST hiện trong [t0, t1] được dời sang góc phải (góc trái đè đầu người)."""
    fid = (film_plan or {}).get("id") or str((dscene or {}).get("id", "")).split("-")[0]
    if not OSTSIDE_VERSION or fid not in OSTSIDE_FILMS or not dscene or dscene.get("battle_ref") or "beats" not in dscene:
        return None
    if not ost_entries(dscene):
        return None
    lo = (t0_ms if t0_ms is not None else dscene.get("start_ms", 0)) / 1000.0
    hi = (t1_ms if t1_ms is not None else dscene.get("end_ms", 0)) / 1000.0
    try:
        # cùng mốc giọng như khi dựng: khung (và người trong khung) theo mốc thoại thật
        r = SceneRenderer(film_plan, dscene, lscene or {}, 640, 360, 24, cue_timing, [])
        for i, (o0, odur, kind, lines) in enumerate(r.ost_windows):
            if o0 < hi and o0 + odur > lo and r._ost_side(i) == "right":
                return OSTSIDE_VERSION
    except Exception:
        return None
    return None


BOATMIX_VERSION = "boatmix-1"
BOATMIX_FILMS = frozenset({"P47"})
# boatmix-1 (22/12, máy 5 P47 camera 7,5: "bố cục bờ sông dứa nước + cau + thuyền giữa sông lặp ~15 khung"): khung
# cận thuyền (boatclose-1) và khung chặt mặt nước có máy ≥ 2 nhưng lớp tiền cảnh BC67 (dứa nước, thân cau) phóng
# theo máy 2–3,7 lần, che giữa khung nên khung nào cũng thành "bụi dứa + cau". Khung phong cảnh không người có
# máy ≥ 2 bỏ lớp near (tiền cảnh); khung rộng vẫn giữ tiền cảnh.


def boatmix_on(film_plan, dscene):
    fid = (film_plan or {}).get("id") or str((dscene or {}).get("id", "")).split("-")[0]
    return bool(BOATMIX_VERSION) and fid in BOATMIX_FILMS


def boatmix_tag(film_plan, dscene, lscene, t0_ms=None, t1_ms=None):
    """BOATMIX_VERSION khi khung cận thuyền xen bờ sông có người sinh hoạt đổi ít nhất một shot trong [t0, t1]."""
    global BOATMIX_VERSION
    if not boatmix_on(film_plan, dscene) or not dscene or dscene.get("battle_ref") or "beats" not in dscene:
        return None
    lo = (t0_ms if t0_ms is not None else dscene.get("start_ms", 0)) / 1000.0
    hi = (t1_ms if t1_ms is not None else dscene.get("end_ms", 0)) / 1000.0
    keep = BOATMIX_VERSION
    try:
        r = SceneRenderer(film_plan, dscene, lscene or {}, 640, 360, 24, None, [])
        BOATMIX_VERSION = None
        r0 = SceneRenderer(film_plan, dscene, lscene or {}, 640, 360, 24, None, [])
    except Exception:
        return None
    finally:
        BOATMIX_VERSION = keep
    if _shot_sig(r, lo, hi) != _shot_sig(r0, lo, hi) or any(
            _boatmix_nonear(r, sh) for sh in r.shots if sh.t1 > lo and sh.t0 < hi):
        return BOATMIX_VERSION
    return None


def _boatmix_nonear(r, s):
    """khung phong cảnh không người, máy ≥ 2, phim boatmix: không vẽ lớp tiền cảnh (near)."""
    if not (BOATMIX_VERSION and boatmix_on(r.film, r.sp) and s.mode == "stage" and not s.subjects
            and getattr(s, "comp", None) in ("boat", "ground", "egret", "horizon")
            and s.cam0 is not None and s.cam0[2] >= 2.0):
        return False
    # đáy khung phải nằm trong phần lớp giữa phủ kín (bỏ tiền cảnh mà đáy khung hở → dải nền sáng ở mép dưới)
    return r.stage.solid_bottom("mid") is not None


def boatclose_on(film_plan, dscene):
    fid = (film_plan or {}).get("id") or str((dscene or {}).get("id", "")).split("-")[0]
    return bool(BOATCLOSE_VERSION) and (fid in BOATCLOSE_FILMS or (bool(HARBORLIFE_VERSION) and fid in HARBOR_BATTLES))


def boatclose_tag(film_plan, dscene, lscene, t0_ms=None, t1_ms=None):
    """BOATCLOSE_VERSION khi khung thuyền gần đổi ít nhất một shot trong [t0, t1]."""
    global BOATCLOSE_VERSION
    if not boatclose_on(film_plan, dscene) or not dscene or dscene.get("battle_ref") or "beats" not in dscene:
        return None
    lo = (t0_ms if t0_ms is not None else dscene.get("start_ms", 0)) / 1000.0
    hi = (t1_ms if t1_ms is not None else dscene.get("end_ms", 0)) / 1000.0
    keep = BOATCLOSE_VERSION
    try:
        r = SceneRenderer(film_plan, dscene, lscene or {}, 640, 360, 24, None, [])
        BOATCLOSE_VERSION = None
        r0 = SceneRenderer(film_plan, dscene, lscene or {}, 640, 360, 24, None, [])
    except Exception:
        return None
    finally:
        BOATCLOSE_VERSION = keep
    if _shot_sig(r, lo, hi) != _shot_sig(r0, lo, hi):
        return BOATCLOSE_VERSION
    return None


def nightlife_tag(film_plan, dscene, lscene, t0_ms=None, t1_ms=None):
    """NIGHTLIFE_VERSION khi khung người sinh hoạt thay khung phong cảnh tối đổi ít nhất một shot trong [t0, t1]."""
    global NIGHTLIFE_VERSION
    if not nightlife_on(film_plan, dscene) or not dscene or dscene.get("battle_ref") or "beats" not in dscene:
        return None
    lo = (t0_ms if t0_ms is not None else dscene.get("start_ms", 0)) / 1000.0
    hi = (t1_ms if t1_ms is not None else dscene.get("end_ms", 0)) / 1000.0
    keep = NIGHTLIFE_VERSION
    try:
        r = SceneRenderer(film_plan, dscene, lscene or {}, 640, 360, 24, None, [])
        NIGHTLIFE_VERSION = None
        r0 = SceneRenderer(film_plan, dscene, lscene or {}, 640, 360, 24, None, [])
    except Exception:
        return None
    finally:
        NIGHTLIFE_VERSION = keep
    if _shot_sig(r, lo, hi) != _shot_sig(r0, lo, hi):
        return NIGHTLIFE_VERSION
    return None


def insrun_tag(film_plan, dscene, lscene, t0_ms=None, t1_ms=None):
    """INSRUN_VERSION khi lượt bỏ cận đạo cụ liền nhau đổi ít nhất một shot trong đoạn [t0, t1] (kể cả shot đổi theo
    vì bộ đếm bố cục shotvar thay đổi)."""
    global INSRUN_VERSION
    if not insrun_on(film_plan, dscene) or not dscene or dscene.get("battle_ref") or "beats" not in dscene:
        return None
    lo = (t0_ms if t0_ms is not None else dscene.get("start_ms", 0)) / 1000.0
    hi = (t1_ms if t1_ms is not None else dscene.get("end_ms", 0)) / 1000.0
    keep = INSRUN_VERSION
    try:
        r = SceneRenderer(film_plan, dscene, lscene or {}, 640, 360, 24, None, [])
        INSRUN_VERSION = None
        r0 = SceneRenderer(film_plan, dscene, lscene or {}, 640, 360, 24, None, [])
    except Exception:
        return None
    finally:
        INSRUN_VERSION = keep
    if _shot_sig(r, lo, hi) != _shot_sig(r0, lo, hi):
        return INSRUN_VERSION
    return None


def shotvar_tag(film_plan, dscene, lscene, t0_ms=None, t1_ms=None):
    """SHOTVAR_VERSION khi lượt chống lặp bố cục đổi ít nhất một shot trong đoạn [t0, t1]."""
    global SHOTVAR_VERSION
    if not shotvar_on(film_plan, dscene) or not dscene or dscene.get("battle_ref") or "beats" not in dscene:
        return None
    lo = (t0_ms if t0_ms is not None else dscene.get("start_ms", 0)) / 1000.0
    hi = (t1_ms if t1_ms is not None else dscene.get("end_ms", 0)) / 1000.0
    keep = SHOTVAR_VERSION
    try:
        r = SceneRenderer(film_plan, dscene, lscene or {}, 640, 360, 24, None, [])
        SHOTVAR_VERSION = None
        r0 = SceneRenderer(film_plan, dscene, lscene or {}, 640, 360, 24, None, [])
    except Exception:
        return None
    finally:
        SHOTVAR_VERSION = keep
    if _shot_sig(r, lo, hi) != _shot_sig(r0, lo, hi):
        return SHOTVAR_VERSION
    return None


LIFECAM_VERSION = "lifecam-1"
# lifecam-2: bối cảnh đất liền không thuyền/cò (cổng thành, trại, ruộng): 3/4 khung lời dẫn là người sinh hoạt thay
# vì 2/6 (21/12, báo cáo P43 BC62 cổng thành trống nhiều khung, P42 BC60 ruộng lặp bố cục)
LIFECAM2_VERSION = "lifecam-2"


def lifecam_tag(film_plan, dscene, lscene, t0_ms=None, t1_ms=None):
    global LIFECAM2_VERSION
    """LIFECAM_VERSION khi đoạn [t0, t1] có shot lời dẫn đổi theo lifecam-1: máy lia theo người đi lại, khung
    người đứng sinh hoạt, hoặc người sinh hoạt bị mép khung cắt nay không vẽ trong shot (21/12, báo cáo
    P42 BC60, P17 Ung Châu: cùng một bố cục lặp ~15 phút, người đi lại cắt nửa ở mép khung)."""
    if not LIFECAM_VERSION or not dscene or dscene.get("battle_ref") or "beats" not in dscene:
        return None
    try:
        r = SceneRenderer(film_plan, dscene, lscene or {}, 640, 360, 24, None, [])
    except Exception:
        return None
    lo = (t0_ms if t0_ms is not None else dscene.get("start_ms", 0)) / 1000.0
    hi = (t1_ms if t1_ms is not None else dscene.get("end_ms", 0)) / 1000.0
    tag = None
    for sh in r.shots:
        if getattr(sh, "lifecam", False) and sh.t1 > lo and sh.t0 < hi:
            tag = LIFECAM_VERSION
            break
    if LIFECAM2_VERSION and r.life and not r.ambient.boats and not r.ambient.egrets:
        keep = LIFECAM2_VERSION
        try:
            LIFECAM2_VERSION = None
            r1 = SceneRenderer(film_plan, dscene, lscene or {}, 640, 360, 24, None, [])
        except Exception:
            r1 = None
        finally:
            LIFECAM2_VERSION = keep
        if r1 is None or _shot_sig(r, lo, hi) != _shot_sig(r1, lo, hi):
            tag = (tag + "+" if tag else "") + LIFECAM2_VERSION
    return tag


def _shot_sig(r, lo, hi):
    out = []
    for sh in r.shots:
        if sh.t1 > lo and sh.t0 < hi:
            w = getattr(sh, "walk", None)
            cam = tuple(round(v, 2) for c in (sh.cam0, sh.cam1) if c for v in c)
            out.append((round(sh.t0, 3), sh.mode, sh.comp, cam,
                        getattr(sh.subject, "id", None), getattr(w, "id", None) if w else None))
    return out


LIGHT_VERSION = "light-2"


def light_tag(lscene, dscene, sid):
    """LIGHT_VERSION khi cách đọc chữ ánh sáng mới (LightProfile v2: 'sáng dịu', 'sắp sáng'…; đêm ở cung điện bớt
    tối) đổi giờ hoặc độ tối của cảnh so với v1. film_build cộng vào băm, chỉ các cảnh đó dựng lại."""
    info = load_data("settings").get(sid or "", {})
    text = ((lscene or {}).get("light") or (dscene or {}).get("source_light") or "")
    a, b = LightProfile(text, info, v=1), LightProfile(text, info, v=2)
    if (a.tod, round(a.amb_a, 4), a.practical) != (b.tod, round(b.amb_a, 4), b.practical):
        return f"{LIGHT_VERSION}:{b.tod}"
    return None


DAY_VERSION = "day-1"


def day_tag(film_plan, dscene, lscene):
    """DAY_VERSION khi cảnh có bối cảnh ngoại cảnh ban ngày (Grade thêm bóng mây trôi, tương phản theo hướng nắng)
    hoặc khi LightProfile v3 đọc giờ khác v2 ('cuối ngày' → chiều). film_build cộng vào băm, chỉ các cảnh đó dựng lại."""
    if not dscene or dscene.get("battle_ref") or "beats" not in dscene:
        return None
    try:
        r = SceneRenderer(film_plan, dscene, lscene or {}, 320, 180, 24, None, [])
    except Exception:
        return None
    keys = {r.main_key} | set(r._beat_keys()) | {s.stage_key for s in r.shots if s.stage_key}
    tags = set()
    for key in keys:
        sid, opts = key[0], dict(key[1])
        info = {} if key in r._borrowed else load_data("settings").get(sid, {})
        l3, l2 = LightProfile(r.light_text, info), LightProfile(r.light_text, info, v=2)
        if l3.tod != l2.tod:
            tags.add(f"tod={l3.tod}")
        if day_exterior(l3, key in r._borrowed or Stage.interior_of(sid, opts)):
            tags.add("day")
    return f"{DAY_VERSION}:{','.join(sorted(tags))}" if tags else None


QCEAR_VERSION = "qcear-2"   # 2: mày lính QC01 mảnh hơn, cao hơn (21/12 chiều)


def qcear_tag(film_plan, dscene, lscene):
    """QCEAR_VERSION khi cảnh có vai quần chúng vẽ bằng QC01 (tai cũ nằm dưới mắt sau, viền tai trông như kính
    một mắt; 21/12, báo cáo máy 3 P24). film_build cộng vào băm, chỉ các cảnh đó dựng lại."""
    if not dscene or dscene.get("battle_ref") or "beats" not in dscene:
        return None
    try:
        r = SceneRenderer(film_plan, dscene, lscene or {}, 320, 180, 24, None, [])
    except Exception:
        return None
    def qc(a):
        f = getattr(getattr(a, "mod", None), "__file__", "") or ""
        return os.path.basename(f) == "QC01.py"
    # chỉ khi mặt vai QC01 đủ lớn để thấy tai: cận một người, hoặc khung trung 1–3 người
    for s in r.shots:
        if s.mode == "close" and s.subject is not None and qc(s.subject):
            return QCEAR_VERSION
        if s.mode == "stage" and 0 < len(s.subjects) <= 3 and any(qc(a) for a in s.subjects):
            return QCEAR_VERSION
    return None


LETTER_VERSION = "letter-1"


def paper_on_mat(prop, interior):
    """giấy tờ (sổ, cuộn, thư) cận ngoài trời đặt trên chiếu cói thay vì đất trống."""
    return prop == "scroll" and not interior


def letter_tag(film_plan, dscene, lscene):
    """LETTER_VERSION khi cảnh có khung chèn đạo cụ giấy tờ ngoài trời (nay trên chiếu cói) hoặc nhịp nói về một
    bức thư (DC05 dạng 'thu'). film_build cộng vào băm, chỉ các cảnh đó dựng lại (21/12, báo cáo P24-S07)."""
    if not dscene or dscene.get("battle_ref") or "beats" not in dscene:
        return None
    try:
        r = SceneRenderer(film_plan, dscene, lscene or {}, 320, 180, 24, None, [])
    except Exception:
        return None
    for s in r.shots:
        if s.mode != "insert" or s.prop != "scroll":
            continue
        key = s.stage_key or r.main_key
        interior = key in r._borrowed or Stage.interior_of(key[0], dict(key[1]))
        if paper_on_mat(s.prop, interior) or is_letter(s.beat_text):
            return LETTER_VERSION
    return None


def banner_tag(film_plan, dscene, lscene):
    """kit_patch.BANNER_VERSION khi cảnh có người mặc kit được vá theo phim (cờ K10 trơn ở P09/P10)."""
    from .kit_patch import FILM_KIT_PATCH, BANNER_VERSION
    if not BANNER_VERSION or (film_plan or {}).get("film_id") not in FILM_KIT_PATCH or not dscene:
        return None
    try:
        r = SceneRenderer(film_plan, dscene, lscene or {}, 320, 180, 24, None, [])
    except Exception:
        return None
    return BANNER_VERSION if r.kit_patched else None


def paper_tag(film_plan, dscene, lscene, t0_ms=None, t1_ms=None):
    """PAPER_VERSION khi đoạn [t0, t1] có khung chèn giấy tờ mà nhịp nói về một tờ/mảnh giấy rời (DC05 dạng 'to',
    trước đây vẽ thành cuốn sổ bìa nâu; 21/12, báo cáo P26-S01-B06). film_build cộng vào băm."""
    if not PAPER_VERSION or not dscene or dscene.get("battle_ref") or "beats" not in dscene:
        return None
    try:
        r = SceneRenderer(film_plan, dscene, lscene or {}, 320, 180, 24, None, [])
    except Exception:
        return None
    lo = (t0_ms if t0_ms is not None else dscene.get("start_ms", 0)) / 1000.0
    hi = (t1_ms if t1_ms is not None else dscene.get("end_ms", 0)) / 1000.0
    for s in r.shots:
        if s.mode == "insert" and s.prop == "scroll" and s.t1 > lo and s.t0 < hi \
                and is_paper(s.beat_text) and not is_letter(s.beat_text):
            return PAPER_VERSION
    return None


def cast_asset_ids(film_plan, dscene, lscene):
    """mã tài sản của các diễn viên cảnh phim đã phân giải (kể cả nhân vật gọi theo tên trong lời dẫn)."""
    if not dscene or dscene.get("battle_ref") or "beats" not in dscene:
        return set()
    try:
        r = SceneRenderer(film_plan, dscene, lscene or {}, 320, 180, 24, None, [])
    except Exception:
        return set()
    return {a.asset_id for a in r.actors.values() if not getattr(a, "missing", False)}


def flagtext_tag(film_plan, dscene, lscene):
    """rig.FLAGTEXT_VERSION khi cảnh phim có người cầm cờ (dàn diễn hoặc đời sống) mặc kit có chữ trên cờ."""
    from .rig import FLAGTEXT_VERSION
    if not FLAGTEXT_VERSION or not dscene or dscene.get("battle_ref") or "beats" not in dscene:
        return None
    try:
        r = SceneRenderer(film_plan, dscene, lscene or {}, 320, 180, 24, None, [])
    except Exception:
        return None
    for a in r.actors.values():
        if getattr(a, "unit", None) == "flag" and (a.kit or {}).get("chu_tren_co"):
            return FLAGTEXT_VERSION
    return None


def textflip_tag(film_plan, dscene, lscene):
    """rig.TEXTFLIP_VERSION khi cảnh phim có diễn viên là tài sản tự vẽ chữ trên cờ/biển (NV095, NV096…): chữ từng lật
    gương khi nhân vật quay trái (21/12, #44)."""
    from .rig import TEXTFLIP_VERSION, TEXT_ASSETS
    if not TEXTFLIP_VERSION:
        return None
    return TEXTFLIP_VERSION if cast_asset_ids(film_plan, dscene, lscene) & TEXT_ASSETS else None


def moat_tag(film_plan, dscene, lscene):
    """film_stage.MOAT_VERSION khi cảnh phim có bối cảnh hào/sông vẽ sẵn sát chỗ đứng và có người (diễn viên hoặc đời
    sống) đứng sâu hơn bờ gần — nay giữ chân trên bờ (22/12, P17 BC30)."""
    from .film_stage import MOAT_VERSION
    if not MOAT_VERSION or not dscene or dscene.get("battle_ref") or "beats" not in dscene:
        return None
    try:
        r = SceneRenderer(film_plan, dscene, lscene or {}, 320, 180, 24, None, [])
    except Exception:
        return None
    keys = {s.stage_key or r.main_key for s in r.shots if s.mode != "insert"} or {r.main_key}
    for k in keys:
        try:
            r._use(k)
        except Exception:
            continue
        people = list(r.actors.values()) + list(getattr(r, "life", []) or [])
        dm = r._moat_dmax()
        if dm is not None and any(getattr(a, "depth", 0) > dm + 1e-6 for a in people):
            return MOAT_VERSION
    return None


def bank_tag(film_plan, dscene, lscene, t0_ms=None, t1_ms=None):
    """LIFE_BANK_VERSION khi trong đoạn [t0, t1] người sinh hoạt đổi chỗ đứng (bờ sông) hoặc bị bỏ vì khung cắt
    đầu/chân (bank2). So sánh dàn người sinh hoạt và tập người ẩn từng shot khi bật/tắt phiên bản."""
    global LIFE_BANK_VERSION
    if not LIFE_BANK_VERSION or not dscene or dscene.get("battle_ref") or "beats" not in dscene:
        return None
    lo = (t0_ms if t0_ms is not None else dscene.get("start_ms", 0)) / 1000.0
    hi = (t1_ms if t1_ms is not None else dscene.get("end_ms", 0)) / 1000.0
    ver = LIFE_BANK_VERSION
    try:
        a = SceneRenderer(film_plan, dscene, lscene or {}, 320, 180, 24, None, [])
        LIFE_BANK_VERSION = None
        b = SceneRenderer(film_plan, dscene, lscene or {}, 320, 180, 24, None, [])
    except Exception:
        return None
    finally:
        LIFE_BANK_VERSION = ver
    if not a.life and not b.life:
        return None
    la = sorted((x.id, round(x.depth, 3)) for x in a.life)
    lb = sorted((x.id, round(x.depth, 3)) for x in b.life)
    ha = [(round(x.t0, 2), sorted(x.hide)) for x in a.shots if x.t1 > lo and x.t0 < hi]
    hb = [(round(x.t0, 2), sorted(x.hide)) for x in b.shots if x.t1 > lo and x.t0 < hi]
    return ver if (la != lb or ha != hb) else None


_TAG_R = {}


def _tag_renderer(film_plan, dscene, lscene):
    """SceneRenderer 1280×720 (cỡ dựng thật) dùng chung cho các thẻ băm tính theo kế hoạch shot; nhớ 4 cảnh gần nhất."""
    key = (id(film_plan), dscene.get("id"), dscene.get("start_ms"), id(lscene))
    if key not in _TAG_R:
        try:
            r = SceneRenderer(film_plan, dscene, lscene or {}, 1280, 720, 24, None, [])
        except Exception:
            r = None
        if len(_TAG_R) >= 4:
            _TAG_R.pop(next(iter(_TAG_R)))
        _TAG_R[key] = r
    return _TAG_R[key]


def boatcam_tag(film_plan, dscene, lscene, t0_ms=None, t1_ms=None):
    """BOATCAM_VERSION khi một shot trong đoạn được đổi sang máy bám thuyền."""
    if not BOATCAM_VERSION or not dscene:
        return None
    lo = (t0_ms if t0_ms is not None else dscene.get("start_ms", 0)) / 1000.0
    hi = (t1_ms if t1_ms is not None else dscene.get("end_ms", 0)) / 1000.0
    r = _tag_renderer(film_plan, dscene, lscene)
    if r is None:
        return None
    return BOATCAM_VERSION if any(getattr(sh, "boatcut", False) and sh.t1 > lo and sh.t0 < hi
                                  for sh in r.shots) else None


def inlift_tag(film_plan, dscene, lscene, t0_ms=None, t1_ms=None):
    """INLIFT_VERSION + mức nâng khi một shot trong đoạn dùng bối cảnh nội cảnh bị nâng sáng."""
    if not INLIFT_VERSION or not dscene:
        return None
    lo = (t0_ms if t0_ms is not None else dscene.get("start_ms", 0)) / 1000.0
    hi = (t1_ms if t1_ms is not None else dscene.get("end_ms", 0)) / 1000.0
    r = _tag_renderer(film_plan, dscene, lscene)
    if r is None:
        return None
    vals = set()
    for sh in r.shots:
        if sh.t1 > lo and sh.t0 < hi and sh.mode not in ("map",):
            r._use(sh.stage_key or r.main_key)
            v = getattr(r.grade, "lift_v", 0.5)
            if v > 0.5:
                vals.add(v)
    return f"{INLIFT_VERSION}:{max(vals)}" if vals else None


def bowgrip_tag(film_plan, dscene, lscene):
    """rig.BOWGRIP_VERSION khi cảnh có người cầm cung vẽ bằng rig (QC01/quần chúng/người sinh hoạt đơn vị archer):
    cung trước lơ lửng ~0,5 m trước tay (21/12 #40)."""
    from . import rig as _rig
    ver = getattr(_rig, "BOWGRIP_VERSION", None)
    if not ver or not dscene:
        return None
    r = _tag_renderer(film_plan, dscene, lscene)
    if r is None:
        return None
    for a in list(r.actors.values()) + list(getattr(r, "life", []) or []):
        unit = (getattr(a, "base_opts", None) or {}).get("unit") or getattr(a, "unit", None)
        if unit == "archer" and (a.mod is None or getattr(a, "asset_id", "") == "QC01" or getattr(a, "group", False)):
            return ver
    return None


def castcut_tag(film_plan, dscene, lscene, t0_ms=None, t1_ms=None):
    """CASTCUT_VERSION khi một shot trong đoạn được dời máy cho người vào khung (toàn cảnh trống người)."""
    if not CASTCUT_VERSION or not dscene:
        return None
    lo = (t0_ms if t0_ms is not None else dscene.get("start_ms", 0)) / 1000.0
    hi = (t1_ms if t1_ms is not None else dscene.get("end_ms", 0)) / 1000.0
    r = _tag_renderer(film_plan, dscene, lscene)
    if r is None:
        return None
    return CASTCUT_VERSION if any(getattr(sh, "castcut", False) and sh.t1 > lo and sh.t0 < hi
                                  for sh in r.shots) else None


def tlfirst_tag(film_plan, dscene, lscene, t0_ms=None, t1_ms=None):
    """TLFIRST_VERSION khi một shot trong đoạn trước dùng preset đầu của GFX_TL (nay trục năm theo chữ nhịp)."""
    if not TLFIRST_VERSION or not dscene:
        return None
    lo = (t0_ms if t0_ms is not None else dscene.get("start_ms", 0)) / 1000.0
    hi = (t1_ms if t1_ms is not None else dscene.get("end_ms", 0)) / 1000.0
    r = _tag_renderer(film_plan, dscene, lscene)
    if r is None:
        return None
    return TLFIRST_VERSION if any(getattr(sh, "tl_first", False) and sh.t1 > lo and sh.t0 < hi
                                  for sh in r.shots) else None


def mount_tag(film_plan, dscene, lscene):
    """MOUNT_VERSION khi cảnh có người cưỡi ngựa được thu nhỏ, hoặc có sinh vật (rùa Kim Quy) trước bị vẽ thế bằng
    người đứng."""
    if not MOUNT_VERSION or not dscene:
        return None
    r = _tag_renderer(film_plan, dscene, lscene)
    if r is None:
        return None
    for a in r.actors.values():
        if getattr(a, "mount_k", 1.0) < 1.0 or (getattr(a.mod, "META", None) or {}).get("creature"):
            return MOUNT_VERSION
    return None


def disarm_tag(film_plan, dscene, lscene):
    """film_cast.DISARM_VERSION khi cảnh trong nhà/đời thường có nhân vật mà tài sản chỉ cất vũ khí được bằng cách
    thay hàm vũ khí cầm tay (draw chưa nhận armed=), vd NV059 Lê Hoàn cầm trường đao trong điện (P14)."""
    from .film_cast import DISARM_VERSION, stub_disarm
    if not DISARM_VERSION or not dscene or dscene.get("battle_ref") or "beats" not in dscene:
        return None
    try:
        r = SceneRenderer(film_plan, dscene, lscene or {}, 320, 180, 24, None, [])
    except Exception:
        return None
    if not (r.stage.interior or r.domestic):
        return None
    for a in r.actors.values():
        if stub_disarm(getattr(a, "mod", None)):
            return DISARM_VERSION
    return None


def cardsubj_tag(film_plan, dscene, lscene, t0_ms=None, t1_ms=None):
    """CARDSUBJ_VERSION khi trong đoạn [t0, t1] có thẻ tên đổi (gọi lại cho đúng người trong khung, hoặc bỏ)."""
    global CARDSUBJ_VERSION
    if not CARDSUBJ_VERSION or not dscene or dscene.get("battle_ref") or "beats" not in dscene:
        return None
    lo = (t0_ms if t0_ms is not None else dscene.get("start_ms", 0)) / 1000.0
    hi = (t1_ms if t1_ms is not None else dscene.get("end_ms", 0)) / 1000.0
    ver = CARDSUBJ_VERSION
    try:
        a = SceneRenderer(film_plan, dscene, lscene or {}, 320, 180, 24, None, [])
        CARDSUBJ_VERSION = None
        b = SceneRenderer(film_plan, dscene, lscene or {}, 320, 180, 24, None, [])
    except Exception:
        return None
    finally:
        CARDSUBJ_VERSION = ver
    ta = [(round(x.t0, 2), x.title and x.title[2]) for x in a.shots if x.t1 > lo and x.t0 < hi]
    tb = [(round(x.t0, 2), x.title and x.title[2]) for x in b.shots if x.t1 > lo and x.t0 < hi]
    return ver if ta != tb else None


def basket_tag(film_plan, dscene, lscene, t0_ms=None, t1_ms=None):
    """film_props.BASKETHAND_VERSION khi đoạn [t0, t1] có khung chèn giỏ mà nhịp có việc tay (buộc, nối, trao…):
    bàn tay vào khung kiểm nút buộc, chữ 'buộc' vẽ nút buộc quai (21/12, báo cáo P19). film_build cộng vào băm."""
    from .film_props import BASKETHAND_VERSION, basket_hand
    if not BASKETHAND_VERSION or not dscene or dscene.get("battle_ref") or "beats" not in dscene:
        return None
    try:
        r = SceneRenderer(film_plan, dscene, lscene or {}, 320, 180, 24, None, [])
    except Exception:
        return None
    lo = (t0_ms if t0_ms is not None else dscene.get("start_ms", 0)) / 1000.0
    hi = (t1_ms if t1_ms is not None else dscene.get("end_ms", 0)) / 1000.0
    for s in r.shots:
        if s.mode == "insert" and s.prop == "basket" and s.t1 > lo and s.t0 < hi \
                and (basket_hand(s.beat_text) or "buộc" in (s.beat_text or "").lower()):
            return BASKETHAND_VERSION
    return None


MOON_VERSION = "moon-1"


def moon_tag(film_plan, dscene, lscene):
    """MOON_VERSION khi cảnh có bối cảnh đêm ngoài trời không đèn (Grade nâng phơi sáng ánh trăng, P06).
    film_build cộng vào băm, chỉ các cảnh đó dựng lại."""
    if not dscene or dscene.get("battle_ref") or "beats" not in dscene:
        return None
    try:
        r = SceneRenderer(film_plan, dscene, lscene or {}, 320, 180, 24, None, [])
    except Exception:
        return None
    keys = {r.main_key} | set(r._beat_keys()) | {s.stage_key for s in r.shots if s.stage_key}
    for key in keys:
        sid, opts = key[0], dict(key[1])
        info = {} if key in r._borrowed else load_data("settings").get(sid, {})
        if moon_lift(LightProfile(r.light_text, info), key in r._borrowed or Stage.interior_of(sid, opts)):
            return MOON_VERSION
    return None


CARD_VERSION = "card-1"
# inlift-1 (21/12, báo cáo máy 2: P12-S09/S10 nội cảnh đêm L≈48, cung P14 L≈47–57, ánh sáng 7–7,5/10): đo độ sáng
# nền nội cảnh (sau chỉnh màu, chưa có người) một lần mỗi bối cảnh; tối hơn mức chuẩn thì nâng vùng tối bằng lớp
# OVERLAY xám v>0,5 (tối ×2v, sáng nén về trắng không cháy). Mức chuẩn: ngày 92, đêm 74 (thang 0–255).
INLIFT_VERSION = "inlift-1"
INLIFT_TARGET = {"day": 92.0, "night": 74.0}
INLIFT_MAX = 0.72
# boatcam-1 (21/12, báo cáo P13 ~8/53 khung, P20, P22, P23: khung lời dẫn sông chỉ có nước và cò): shot sân khấu
# không người ở cảnh sông/biển, lúc giữa shot không thấy người sinh hoạt nào và thuyền lớn có người chèo nằm
# ngoài khung → máy bám thuyền đó (thuyền được đặt vào khung ở giữa shot), xen cỡ trung/toàn
BOATCAM_VERSION = "boatcam-1"
# nhịp niên biểu ở cảnh mà tài sản GFX_TL chưa có preset: không lấy preset đầu (niên biểu cảnh khác)
TLFIRST_VERSION = "tlfirst-1"
# khung sân khấu không chủ thể (lời dẫn, toàn cảnh) mà giữa shot không thấy ai trong cảnh có vai diễn: dời máy ngang
# cho người gần nhất vào 1/3 khung (21/12 #42, P43-S08 ~105 s toàn cảnh cổng thành trống người)
CASTCUT_VERSION = "castcut-1"

CARDSUBJ_VERSION = "cardsubj-1"     # thẻ tên gọi đúng người trong khung (P34-S05)
_TEN_RE = re.compile(r"(^|\s)(màn\s+)?tên\b")


def name_variants(nid):
    """các cách gọi một nhân vật (chữ thường) theo data/characters.json: phần trong/ngoài ngoặc, hai chữ đầu."""
    info = load_data("characters").get(nid, {})
    name = info.get("ten", "")
    vs = []
    for part in re.split(r"[()]", name):
        part = part.strip()
        if len(part) >= 4:
            vs.append(part)
            ws = part.split()
            if len(ws) >= 3:
                vs.append(" ".join(ws[:2]))
    return [v.lower() for v in vs]


def is_name_card(beat_text):
    """nhịp 'Thẻ <tên>' của kịch bản (thẻ tên nhân vật) — trước 21/12 chỉ nhịp có chữ 'tên' mới hiện thẻ."""
    t = (beat_text or "").strip().lower()
    return t.startswith("thẻ ") and not _TEN_RE.search(t)


def card_scene(dscene, nids):
    """cảnh có nhịp 'Thẻ <tên nhân vật>' (nhân vật trong nids) → film_build tính CARD_VERSION vào băm đoạn."""
    for b in (dscene or {}).get("beats") or []:
        t = b.get("source_beat") or ""
        if is_name_card(t):
            low = t.lower()
            if any(v in low for n in nids for v in name_variants(n)):
                return True
    return False


def card_name(beat_text, name):
    """tên hiện trên thẻ: 'Lý Triện/Lê Triện …' → 'Lý Triện / Lê Triện' (giữ cách gọi khác kịch bản ghi kèm)."""
    t = beat_text or ""
    i = t.lower().find(name.lower())
    if i < 0:
        return name
    rest = t[i + len(name):]
    m = re.match(r"\s*/\s*", rest)
    if not m:
        return name
    alt = []
    for w in rest[m.end():].split():
        w = w.strip(",.;:")
        if not w or not w[0].isupper():
            break
        alt.append(w)
        if len(alt) >= 3:
            break
    return f"{name} / {' '.join(alt)}" if alt else name


def _ease(u):
    u = clamp(u, 0.0, 1.0)
    return u * u * (3 - 2 * u)


def _years(text):
    out = []
    for m in YEAR_RE.finditer(text or ""):
        y = int(m.group(1))
        if 40 <= y <= 1900 and str(y) not in out and (y >= 100 or "năm" in (text or "").lower()):
            out.append(str(y))
    return out


def _short_place(name):
    return re.split(r"\s+[–-]\s+|,", name or "")[0].strip()


FICTION_TEXT = "Cảnh tái dựng · lời thoại hư cấu"


# ---------------------------------------------------------------- chữ trên màn hình (OST)
OST_VERSION = "ost-1"
OST_FILE = os.path.join(ROOT, "screenplay", "onscreen_text.json")
_OST = {}


def ost_data():
    """{beat_id: {kind, lines, beat, scene}} do tools/claude_ost.py soạn (chỉ chữ có trong nhịp/lời dẫn)."""
    try:
        mt = os.path.getmtime(OST_FILE)
    except OSError:
        return {}
    if _OST.get("mt") != mt:
        with open(OST_FILE, encoding="utf-8") as f:
            _OST.update(mt=mt, data=json.load(f))
    return _OST["data"]


def ost_entries(dscene):
    data = ost_data()
    return [(b, data[b["id"]]) for b in (dscene or {}).get("beats") or [] if b.get("id") in data]


def ost_tag(dscene):
    """OST_VERSION + băm chữ của cảnh, hoặc None: chỉ cảnh có chữ trên màn hình dựng lại khi chữ đổi."""
    e = ost_entries(dscene)
    if not e:
        return None
    h = zlib.crc32(json.dumps([[b["id"], v["kind"], v["lines"]] for b, v in e], ensure_ascii=False).encode())
    return f"{OST_VERSION}:{h:08x}"


def fiction_tag(ctx, W, H, text, a):
    """nhãn hư cấu nhỏ góc trên phải, đọc được ở 360p, không che mặt (khung cận đặt đầu ≥ 0,10H)."""
    if a <= 0:
        return
    ctx.save()
    ctx.select_font_face("DejaVu Sans", 0, 1)
    fs = max(11.0, H * 0.031)
    ctx.set_font_size(fs)
    e = ctx.text_extents(text)
    pad = fs * 0.5
    w, h = e.x_advance + 2 * pad, fs * 1.6
    x, y = W - W * 0.022 - w, H * 0.028
    r = h * 0.25
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()
    ctx.set_source_rgba(0.06, 0.04, 0.03, 0.62 * a)
    ctx.fill_preserve()
    ctx.set_line_width(max(1.0, H * 0.0018))
    ctx.set_source_rgba(0.98, 0.86, 0.55, 0.55 * a)
    ctx.stroke()
    ctx.move_to(x + pad, y + h * 0.5 + (e.height / 2) - (e.height + e.y_bearing))
    ctx.set_source_rgba(1.0, 0.95, 0.82, a)
    ctx.show_text(text)
    ctx.restore()


# ---------------------------------------------------------------- kế hoạch shot
def timeline(ctx, W, H, years, tt, a):
    """trục năm dự phòng (khi không có tài sản GFX_TL) ở nửa trên khung, chừa chỗ phụ đề: đường kẻ
    mọc dần, mốc năm hiện lần lượt (đọc được ở 360p)."""
    if a <= 0 or not years:
        return
    ys = sorted({int(y) for y in years})
    x0, x1, y = W * 0.14, W * 0.86, H * 0.30
    lo, hi = ys[0], ys[-1]
    pos = [(x0 + x1) / 2] if hi == lo else [x0 + (x1 - x0) * (v - lo) / (hi - lo) for v in ys]
    if len(pos) > 1 and min(b - a_ for a_, b in zip(pos, pos[1:])) < 0.11 * W:
        pos = [x0 + (x1 - x0) * i / (len(ys) - 1) for i in range(len(ys))]
    ctx.save()
    fs = max(12.0, 0.052 * H)
    ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(fs)
    bx0, bx1, by0, by1 = W * 0.09, W * 0.91, y - fs * 2.0, y + fs * 0.9
    r = fs * 0.45
    ctx.new_path()
    ctx.arc(bx0 + r, by0 + r, r, math.pi, 1.5 * math.pi); ctx.arc(bx1 - r, by0 + r, r, 1.5 * math.pi, 0)
    ctx.arc(bx1 - r, by1 - r, r, 0, 0.5 * math.pi); ctx.arc(bx0 + r, by1 - r, r, 0.5 * math.pi, math.pi)
    ctx.close_path()
    ctx.set_source_rgba(0.03, 0.03, 0.05, 0.74 * a); ctx.fill()   # 0,50 → 0,74: lá tre, quầng mặt trời không xuyên qua (P23-S05)
    grow = smooth(clamp(tt / 1.0, 0.0, 1.0))
    ctx.move_to(x0 - W * 0.02, y); ctx.line_to(x0 - W * 0.02 + (x1 - x0 + W * 0.04) * grow, y)
    ctx.set_line_width(max(2.0, 0.006 * H)); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgba(0.95, 0.80, 0.45, 0.95 * a); ctx.stroke()
    for i, (v, x) in enumerate(zip(ys, pos)):
        # mốc đầu hiện cùng khung (không còn khung trống ~0,5 s đầu nhịp — P31-S03 @480,5 s)
        k = smooth(clamp((tt - 0.05 - 0.45 * i) / 0.35, 0.0, 1.0))
        if k <= 0:
            continue
        ctx.arc(x, y, 0.013 * H * (0.6 + 0.4 * k), 0, math.tau)
        ctx.set_source_rgba(1.0, 0.90, 0.60, a * k); ctx.fill()
        s = str(v)
        e = ctx.text_extents(s)
        ctx.move_to(x - e.x_advance / 2, y - fs * 0.55 - (1 - k) * fs * 0.3)
        ctx.set_source_rgba(1.0, 0.97, 0.88, a * k); ctx.show_text(s)
    ctx.restore()


def _pieces(raw):
    """mốc từng đoạn TTS trong cue_timing: [{"text", "start_ms", "end_ms"}] hoặc start_s/end_s → [(câu, t0, t1)]."""
    out = []
    for p in raw or []:
        try:
            if "start_ms" in p:
                a, b = p["start_ms"] / 1000.0, p["end_ms"] / 1000.0
            else:
                a, b = float(p["start_s"]), float(p["end_s"])
        except (KeyError, TypeError, ValueError):
            continue
        if b > a:
            out.append((p.get("text", ""), a, b))
    return out or None


class Shot:
    def __init__(self, d, beat, bi, si):
        self.id = d.get("id", f"shot{bi}-{si}")
        self.t0 = d["start_ms"] / 1000.0
        self.t1 = d["end_ms"] / 1000.0
        self.camera = d.get("camera", "wide")
        self.move = d.get("move", "lock")
        self.fp = d.get("framing_profile", "context")
        self.pp = d.get("performance_profile", "context")
        self.cands = list(d.get("visible_dialogue_candidates") or [])
        self.cue_ids = list(d.get("voice_cues") or [])
        self.cut_in = d.get("cut_in", "cut")
        self.beat = beat
        self.beat_text = (beat or {}).get("source_beat", "") or ""
        self.bi, self.si = bi, si
        self.mode = "stage"
        self.subject = None
        self.subjects = []
        self.prop = None
        self.poi = None
        self.follow = False
        self.cam0 = self.cam1 = None
        self.anchor = None
        self.comp = None
        self.look_far = False
        self.title = None
        self.caption = None
        self.variant = 0
        self.hide = set()
        self.map = None          # (module, preset, t_bắt_đầu_nhịp) cho shot bản đồ
        self.stage_key = None
        self.gfx = None          # (module, kwargs, t0, t1) trục năm của tài sản GFX_TL
        self.timeline = None     # (t_bắt_đầu_nhịp, [năm…]) cho trục năm
        self.force = None        # (vai, NV, cỡ) khi chuỗi thoại được cắt lại theo mốc lời: spk/spk2/react/two
        self.pair = []           # hai người của khung đôi trong chuỗi thoại
        self.sub = 0             # thứ tự mảnh trong shot gốc của kịch bản đạo diễn (0 = mảnh đầu)
        self.map_role = "only"   # vị trí shot trong nhịp sơ đồ: first / mid / last / only
        self.map_anim = None     # film_map.RiverMap khi sơ đồ có khu cọc + lòng sông

    @property
    def dur(self):
        return max(1e-3, self.t1 - self.t0)


# ---------------------------------------------------------------- đời sống nền
class Ambient:
    """Thuyền dân chèo xa, cò, chim bay, sương trôi, lấp lánh mặt nước, mưa, bụi trong nắng."""

    def __init__(self, stage, light, seed=1):
        self.st, self.L = stage, light
        W, H = stage.W, stage.H
        rng = random.Random(seed * 7919 + 13)
        kits = load_data("kits")
        self.kit = dict(kits.get("K28", {}))
        self.boat_mod, _ = load_asset("props", "CV16")
        self.bird_mod, _ = load_asset("animals", "CV11")
        self.cache = {}
        self.boats, self.egrets, self.glints = [], [], []
        hz = (getattr(stage.mod, "META", {}) or {}).get("horizon_ratio", 0.48) if stage.mod else 0.5
        self.hz = hz * H
        if stage.water and not stage.interior:
            y0, y1 = stage.water
            yf = stage.clean_line("far", 0.035)
            # thuyền thứ hai chỉ khi có dải nước trống đủ xa mép bờ gần (tránh bị tiền cảnh che khi zoom)
            ntop = stage.near_top_at(-stage.m, W + stage.m)
            yn = stage.clean_line("near", 0.06, limit=ntop - 0.14 * H)
            lines = [(yf, 0.55)]
            if yn is not None and yf is not None and yn - yf > 0.10 * H and stage.clutter_at(yn, 0.06) < 0.12:
                lines.append((yn, 0.9))
            for i, (yy, sc) in enumerate(lines):
                if yy is None:
                    continue
                self.boats.append(dict(
                    y=yy, s=sc * (0.7 + 0.6 * (yy - y0) / max(1.0, y1 - y0)),
                    x0=rng.uniform(-0.1, 0.9) * W, v=(1 if i == 0 else -1) * W * rng.uniform(0.008, 0.013),
                    ph=rng.random()))
            ye = stage.clean_line("near", 0.045) or (y1 - 0.04 * H)
            # đêm (dải nước dò nhờ bản vẽ ban ngày): không đặt cò đứng kiếm ăn
            n_egret = 0 if (getattr(stage, "water_fallback", False) and light.tod == "night") else 3
            for i in range(n_egret):
                ex = (0.12 + 0.3 * i + rng.uniform(-0.06, 0.06)) * W
                top = stage.near_top_at(ex - 0.10 * W, ex + 0.10 * W)
                ey = min(ye, top - 0.07 * H) - rng.uniform(0.0, 0.012) * H
                if ey < y0 + 0.25 * (y1 - y0):
                    continue
                self.egrets.append(dict(x=ex, y=ey, s=rng.uniform(0.8, 1.1), ph=rng.random(),
                                        face=rng.choice((-1, 1))))
            for i in range(46):
                self.glints.append((rng.random(), rng.random(), rng.uniform(1.2, 3.2), rng.random() * 6.28))
        self.anchor = None
        self.show_egrets = True
        self.birds = [(rng.uniform(-0.04, 0.04), rng.uniform(-0.02, 0.02), rng.random()) for _ in range(6)]
        self.bird_y = rng.uniform(0.10, 0.22) * H
        self.mist = self._mist() if (light.mist or light.overcast >= 0.3) and not stage.interior else None
        self.motes = [(rng.random(), rng.random(), rng.uniform(0.6, 1.6), rng.random()) for _ in range(40)] \
            if stage.interior or light.rays else []
        self.rain = [(rng.random(), rng.random(), rng.uniform(0.7, 1.3)) for _ in range(160)] if light.rain else []

    def _mist(self):
        W, H = self.st.W, self.st.H
        w, h = int(W * 1.6), int(H * 0.22)
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
        c = cairo.Context(s)
        rng = random.Random(4)
        col = mix(self.L.key, (0.92, 0.94, 0.96), 0.7)
        for i in range(40):
            x, y = rng.random() * w, h * (0.35 + 0.3 * rng.random())
            r = H * rng.uniform(0.05, 0.12)
            g = cairo.RadialGradient(x, y, 0, x, y, r)
            g.add_color_stop_rgba(0, *col, 0.20)
            g.add_color_stop_rgba(1, *col, 0.0)
            c.save(); c.translate(x, y); c.scale(3.0, 1.0); c.translate(-x, -y)
            c.arc(x, y, r, 0, math.tau); c.set_source(g); c.fill(); c.restore()
        s.flush()
        return s

    # -- sprite đạo cụ/động vật nhỏ, cache theo pha
    def _sprite(self, kind, mod, anim, ph, k, flip):
        q = math.ceil(math.log2(max(k, 0.05)) * 4) / 4.0
        kk = 2.0 ** q
        nph = round(ph * 12) % 12
        key = (kind, anim, nph, q, flip)
        hit = self.cache.get(key)
        if hit:
            return hit
        rec = cairo.RecordingSurface(cairo.CONTENT_COLOR_ALPHA, None)
        rc = cairo.Context(rec)
        try:
            if mod is None:
                raise RuntimeError("thiếu")
            if kind == "boat":
                mod.draw(rc, self.kit, anim, nph / 12.0)
            else:
                mod.draw(rc, {}, anim, nph / 12.0)
        except Exception:  # noqa: BLE001
            self.cache[key] = None
            return None
        x, y, w, h = rec.ink_extents()
        W, Hh = int(w * kk) + 4, int(h * kk) + 4
        if W < 2 or Hh < 2 or W > 3000 or Hh > 3000:
            self.cache[key] = None
            return None
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, Hh)
        c = cairo.Context(s)
        if flip:
            c.translate(W, 0); c.scale(-1, 1)
        c.translate(2 - x * kk, 2 - y * kk); c.scale(kk, kk)
        c.set_source_surface(rec, 0, 0); c.paint()
        # hòa vào khí quyển xa: phủ màu chân trời
        c.identity_matrix(); c.set_operator(cairo.OPERATOR_ATOP)
        c.set_source_rgba(*mix(self.L.amb, (0.8, 0.84, 0.88), 0.5), 0.28); c.paint()
        s.flush()
        ox = (W - (2 - x * kk)) if flip else (2 - x * kk)
        val = (s, ox, 2 - y * kk, kk)
        if len(self.cache) > 400:
            self.cache.clear()
        self.cache[key] = val
        return val

    def boat_pos(self, b, t):
        W = self.st.W
        if self.anchor is not None and self.anchor[0] is b:
            _, tm, xm = self.anchor
            return xm + b["v"] * (t - tm), b["y"]
        span = W + 2 * self.st.m + 0.3 * W
        x = (b["x0"] + b["v"] * t) % span - self.st.m - 0.15 * W
        return x, b["y"]

    def draw_sky(self, ctx, cam, t):
        st = self.st
        if st.interior:
            return
        per = 46.0
        u = (t % per) / per
        if u > 0.55:
            return
        f = u / 0.55
        lcx, lcy, zd = st.plane(cam, 0.08)
        bx = -0.1 * st.W + f * 1.2 * st.W
        for i, (dx, dy, ph) in enumerate(self.birds):
            x = bx + dx * st.W - i * 0.02 * st.W
            y = self.bird_y + dy * st.H + 4 * math.sin(t * 0.9 + i)
            sx, sy, z = st.project(cam, x, y, 0.08)
            s = st.H * 0.008 * z
            flap = math.sin(t * 9 + ph * 6.28)
            ctx.move_to(sx - s * 1.6, sy - s * 0.6 * flap)
            ctx.curve_to(sx - s * 1.0, sy - s * 0.5, sx - s * 0.4, sy - s * 0.2, sx, sy)
            ctx.curve_to(sx + s * 0.4, sy - s * 0.2, sx + s * 1.0, sy - s * 0.5, sx + s * 1.6, sy - s * 0.6 * flap)
            ctx.set_line_width(max(1.0, s * 0.35))
            ctx.set_source_rgba(0.12, 0.12, 0.15, 0.75)
            ctx.stroke()

    def draw_far(self, ctx, cam, t):
        if self.mist is None:
            return
        st = self.st
        sx, sy, z = st.project(cam, 0, self.hz, 0.32)
        w = self.mist.get_width()
        for k, (sp, a) in enumerate(((7.0, 0.85), (-4.5, 0.6))):
            off = (t * sp * st.W / 1280.0 + k * 400) % w
            ctx.save()
            ctx.translate(st.W / 2, sy)
            ctx.scale(z, z)
            ctx.translate(-st.W / 2 - off - (cam[0] - st.W / 2) * 0.32, -self.mist.get_height() * (0.5 + 0.12 * k))
            for rep in (0, w):
                ctx.set_source_surface(self.mist, rep - w * 0.3, 0)
                ctx.paint_with_alpha(a * (0.5 + 0.5 * min(1.0, self.L.overcast + (0.5 if self.L.mist else 0))))
            ctx.restore()

    def draw_mid(self, ctx, cam, t):
        st, W, H = self.st, self.st.W, self.st.H
        d = Stage.DEPTH["mid"]
        # lấp lánh mặt nước phía nắng
        if self.glints and st.water:
            y0, y1 = st.water
            side = self.L.side
            amp = 0.45 if self.L.overcast > 0.4 else 0.9
            for (u, v, sp, ph) in self.glints:
                x = W * (0.5 + side * (0.05 + 0.5 * u) * (0.6 + 0.4 * v)) if u < 0.75 else W * u
                y = y0 + (y1 - y0) * (0.05 + 0.9 * v)
                a = max(0.0, math.sin(t * sp + ph)) ** 6 * amp
                if a < 0.03:
                    continue
                sx, sy, z = st.project(cam, x, y, d)
                ctx.save(); ctx.translate(sx, sy); ctx.scale(H * 0.006 * z * (0.6 + v), H * 0.0013 * z)
                ctx.arc(0, 0, 1, 0, math.tau); ctx.restore()
                ctx.set_source_rgba(1.0, 0.97, 0.86, a); ctx.fill()
        for b in self.boats:
            x, y = self.boat_pos(b, t)
            sx, sy, z = st.project(cam, x, y, d)
            k = (0.11 * W / 261.0) * b["s"] * z
            spr = self._sprite("boat", self.boat_mod, "row", (t * 0.45 + b["ph"]) % 1.0, k, b["v"] < 0)
            if spr is None:
                continue
            s, ox, oy, kk = spr
            if sx + s.get_width() < -50 or sx - s.get_width() > W + 50:
                continue
            dk = k / kk
            ctx.save(); ctx.translate(sx, sy + math.sin(t * 1.3 + b["ph"] * 6) * 1.2 * z); ctx.scale(dk, dk)
            ctx.set_source_surface(s, -ox, -oy); ctx.paint(); ctx.restore()
        for e in self.egrets if self.show_egrets else ():
            sx, sy, z = st.project(cam, e["x"], e["y"], d)
            k = (0.022 * H / 80.0) * e["s"] * z * 2.2
            spr = self._sprite("egret", self.bird_mod, "idle", (t * 0.12 + e["ph"]) % 1.0, k, e["face"] < 0)
            if spr is None:
                continue
            s, ox, oy, kk = spr
            dk = k / kk
            ctx.save(); ctx.translate(sx, sy); ctx.scale(dk, dk)
            ctx.set_source_surface(s, -ox, -oy); ctx.paint(); ctx.restore()
            for r in range(2):
                ph = (t * 0.4 + e["ph"] + r * 0.5) % 1.0
                ctx.save(); ctx.translate(sx, sy); ctx.scale(H * 0.03 * z * (0.4 + ph), H * 0.006 * z * (0.4 + ph))
                ctx.arc(0, 0, 1, 0, math.tau); ctx.restore()
                ctx.set_line_width(max(0.8, H * 0.0015 * z)); ctx.set_source_rgba(0.95, 0.97, 1.0, 0.35 * (1 - ph)); ctx.stroke()

    def draw_front(self, ctx, cam, t):
        W, H = self.st.W, self.st.H
        if self.motes:
            side = self.L.side
            for (u, v, sp, ph) in self.motes:
                x = ((u + t * 0.004 * sp) % 1.0) * W
                y = ((v + t * 0.006 * sp + 0.02 * math.sin(t * 0.5 + ph * 6)) % 1.0) * H
                lit = 0.5 + 0.5 * (1 - abs(x / W - (0.25 if side < 0 else 0.75)) * 2)
                a = 0.25 * lit * (0.5 + 0.5 * math.sin(t * 1.7 + ph * 9))
                if a < 0.03:
                    continue
                ctx.arc(x, y, H * 0.0022 * sp, 0, math.tau)
                ctx.set_source_rgba(*mix(self.L.key, (1, 1, 1), 0.5), a); ctx.fill()
        if self.rain:
            ctx.set_line_width(max(1.0, H / 720.0))
            for (u, v, sp) in self.rain:
                x = (u * W * 1.2 + t * 90 * sp) % (W * 1.2) - 0.1 * W
                y = (v * H + t * H * 1.6 * sp) % (H * 1.1) - 0.05 * H
                ctx.move_to(x, y); ctx.line_to(x - H * 0.012, y + H * 0.05)
            ctx.set_source_rgba(0.80, 0.85, 0.92, 0.22); ctx.stroke()


# ---------------------------------------------------------------- bộ dựng cảnh
class SceneRenderer:
    def __init__(self, film_plan, scene_plan, literary_scene, W, H, fps, cue_timing=None, warnings=None):
        self.film = film_plan or {}
        self.sp = scene_plan
        self.ls = literary_scene or {}
        self.W, self.H, self.fps = W, H, fps
        self.warn = warnings if warnings is not None else []
        self.scene_t0 = scene_plan["start_ms"] / 1000.0
        self.scene_t1 = scene_plan["end_ms"] / 1000.0
        sid = scene_plan.get("setting") or self.ls.get("setting") or ""
        settings = load_data("settings")
        self.setting = settings.get(sid, {})
        self.scene_sid = sid
        seed = sum(map(ord, scene_plan.get("id", "x"))) % 997 + 1
        self.seed = seed
        self.stage_choice = self.choose_stage(sid)
        extra = self.stage_choice.get("light_extra") or ""
        self.light_text = (self.ls.get("light") or scene_plan.get("source_light") or "") + (f", {extra}" if extra else "")
        self._sets = {}
        self._borrowed = set()
        self.main_key = (self.stage_choice["sid"], tuple(sorted(self.stage_choice["opts"].items())))
        if self.stage_choice.get("borrowed"):
            self._borrowed.add(self.main_key)
        self._use(self.main_key)
        light_all, beats_all = rules.scene_texts(scene_plan, literary_scene)
        self.scene_text = rules.norm(light_all + " \n " + beats_all)
        self.domestic = bool(self.stage.interior or self.stage_choice.get("borrowed"))
        self.bank = SpriteBank(self.light)
        self.bank.warn = self.warn
        self.char_h = 0.34 * H
        self._build_cues(cue_timing)
        self._cue_timing = cue_timing
        label = (self.ls.get("label") or scene_plan.get("label") or "").lower()
        self.fiction_scene = label == "dramatization"
        self.fiction_windows = [(c.t0, c.t1) for c in self.cues if c.fiction]
        self._build_cast()
        self._build_shots()
        self._dof = None
        self.shots_rendered = []

    # ------------------------------------------------ bối cảnh (có thể đổi theo nhịp)
    def choose_stage(self, sid):
        """bối cảnh chính: trường setting_variant của kịch bản > bảng ngoại lệ P13 > luật chung."""
        scene_id = self.sp.get("id", "")
        sv = self.sp.get("setting_variant") or self.ls.get("setting_variant")
        if isinstance(sv, str):
            sv = {"variant": sv}
        if isinstance(sv, dict):
            return dict(sid=sid, opts=dict(sv), borrowed=False, interior=False, reason="setting_variant", light_extra="")
        if scene_id in STAGE_OVERRIDES:
            return dict(sid=sid, opts=dict(STAGE_OVERRIDES[scene_id]), borrowed=False, interior=False,
                        reason="bảng ngoại lệ P13", light_extra="")
        return rules.choose_stage(sid, self.sp, self.ls)

    def _use(self, key):
        """chọn bộ (sân khấu, ánh sáng, chỉnh màu, đời sống nền) cho bối cảnh key=(BC, tham số)."""
        if getattr(self, "_cur_key", None) == key:
            return
        hit = self._sets.get(key)
        if hit is None:
            sid, opts = key[0], dict(key[1])
            # nội thất mượn: giờ/thời tiết chỉ theo chữ ánh sáng của cảnh (không theo BC mượn)
            info = {} if key in self._borrowed else load_data("settings").get(sid, {})
            light = LightProfile(self.light_text, info)
            st = Stage(sid, self.W, self.H, light, self.warn, self.seed, opts)
            if seafloor_on(self.film, self.sp) and st.sea_underfoot():
                st.apply_shore()            # trước Ambient: làn thuyền/cò dừng phía trên bờ
            meta = getattr(st.mod, "META", {}) if st.mod else {}
            grade = Grade(self.W, self.H, light, horizon=meta.get("horizon_ratio", 0.48), interior=st.interior)
            grade.lift_v = self._interior_lift(st, light, grade)
            hit = (st, light, grade, Ambient(st, light, self.seed), info)
            self._sets[key] = hit
        self.stage, self.light, self.grade, self.ambient, self.setting_info = hit
        self._cur_key = key
        self._dof = None

    def _interior_lift(self, st, light, grade):
        """mức xám OVERLAY nâng nội cảnh tối (0,5 = không đổi): đo nền ở khung chuẩn (máy giữa, z=1, t=0)."""
        if not INLIFT_VERSION or not st.interior:
            return 0.5
        import numpy as np
        W, H = self.W, self.H
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        ctx = cairo.Context(surf)
        cam = (W / 2, H / 2, 1.0)
        for n in ("sky", "far", "mid", "near"):
            if n in st.layers:
                st.draw_layers(ctx, cam, 0.0, [n])
        grade.apply(ctx, 0.0, 1.0, clouds=False)
        surf.flush()
        a = np.frombuffer(surf.get_data(), dtype=np.uint8).reshape(H, surf.get_stride())[:, :W * 4]
        a = a.reshape(H, W, 4)[::4, ::4].astype(np.float32)
        y = float((0.0722 * a[..., 0] + 0.7152 * a[..., 1] + 0.2126 * a[..., 2]).mean())   # BGRA
        tgt = INLIFT_TARGET["night" if light.tod == "night" else "day"]
        if y <= 1.0 or y >= 0.92 * tgt:
            return 0.5
        return round(min(INLIFT_MAX, 0.5 * tgt / y), 3)

    def _beat_keys(self):
        """khóa bối cảnh cho từng nhịp (đổi từ nhịp khớp BEAT_STAGE hoặc có trường 'setting')."""
        keys, cur = [], self.main_key
        sid = self.sp.get("id", "")
        for b in self.sp.get("beats") or []:
            text = b.get("source_beat", "") or ""
            if b.get("setting"):
                o = b.get("setting_variant") or {}
                o = {"variant": o} if isinstance(o, str) else o
                cur = (b["setting"], tuple(sorted(o.items())))
            else:
                for (scene, words), (bc, o) in BEAT_OVERRIDES.items():
                    if scene == sid and words.lower() in text.lower():
                        cur = (bc, tuple(sorted(o.items())))
            keys.append(cur)
        return keys

    # ------------------------------------------------ thoại
    def _build_cues(self, cue_timing):
        cue_timing = cue_timing or {}
        cues = []
        src = self.sp.get("voice_cues") or []
        if not src:
            for i, ln in enumerate(self.ls.get("lines") or []):
                src.append({"vid": f"{self.sp.get('id')}-L{i + 1:02d}", "speaker": ln.get("speaker"),
                            "start_ms": int(ln.get("start", 0) * 1000), "end_ms": int(ln.get("end", 0) * 1000),
                            "text": ln.get("text", ""), "label": ln.get("label", "")})
        for c in src:
            spk = c.get("speaker") or ""
            t0, t1 = c.get("start_ms", 0) / 1000.0, c.get("end_ms", 0) / 1000.0
            ov = cue_timing.get(c.get("vid"))
            pieces = None
            if ov is not None:
                if isinstance(ov, dict):
                    if "start_ms" in ov:
                        t0, t1 = ov["start_ms"] / 1000.0, ov["end_ms"] / 1000.0
                    else:
                        t0, t1 = float(ov.get("start_s", t0)), float(ov.get("end_s", t1))
                    pieces = _pieces(ov.get("pieces"))
                else:
                    t0, t1 = float(ov[0]), float(ov[1])
            # dòng văn học trùng giờ bắt đầu và người nói (nhãn, vai hư cấu, lời)
            line = None
            for ln in self.ls.get("lines") or []:
                if ln.get("speaker") == spk and abs(float(ln.get("start", -99)) - c.get("start_ms", 0) / 1000.0) < 0.6:
                    line = ln
                    break
            text = c.get("text") or (line or {}).get("text", "")
            cue = Cue(c.get("vid"), spk, t0, t1, text, pieces=pieces)
            lab = (c.get("label") or (line or {}).get("label") or "").lower()
            cue.fiction = "hư cấu" in lab
            cue.orig = spk
            cue.role = c.get("cast_role") or (line or {}).get("cast_role")
            cues.append(cue)
        self.cues = cues
        self.cue_by_id = {c.id: c for c in cues}

    # ------------------------------------------------ diễn viên và chặn vị trí
    def _name_variants(self, nid):
        return name_variants(nid)

    def _mentions(self, text, pool):
        s = (text or "").lower()
        out = []
        for nid in pool:
            if any(v and v in s for v in self._name_variants(nid)):
                out.append(nid)
        return out

    ROLE_TOKENS = {"CHI": "chị", "EM": "em", "ME": "mẹ", "CHA": "cha", "CON": "con", "BA": "bà", "ONG": "ông",
                   "ANH": "anh", "CO": "cô", "CHAU": "cháu", "BAC": "bác", "VO": "vợ", "CHONG": "chồng", "BO": "bố"}

    def _army_kit(self):
        """kit quân phe mình của phim (asset_ids), mặc định K10."""
        own = ("K01", "K03", "K06", "K08", "K10", "K12", "K14", "K15", "K18", "K19", "K21", "K22", "K23", "K27")
        ks = [a for a in (self.film.get("asset_ids") or []) if re.match(r"^K\d+$", a) and a not in ("K28", "K29")]
        return next((k for k in ks if k in own), ks[0] if ks else "K10")

    def _role_name(self, rid):
        roles = self.film.get("fictional_roles") or {}
        name = (roles.get(rid) or {}).get("name") if isinstance(roles.get(rid), dict) else None
        if name:
            return name
        tok = str(rid).split("_")[-1].upper()
        return self.ROLE_TOKENS.get(tok, "")

    def _fict_cast(self):
        """vai quần chúng có thoại ('Quân lính'): cast_role → vai riêng; không có → hai người vô danh nói
        luân phiên (xưng hô trong lời quyết định giới/tuổi); chỉ toàn lời hô ngắn → tốp lính (self.crowd_shout)."""
        crowd = sorted((c for c in self.cues if c.speaker == CROWD), key=lambda c: c.t0)
        self.crowd_shout = []
        self.fict_ids = []
        if not crowd:
            return
        military = (not self.domestic) and rules._count(self.scene_text, MILITARY_WORDS) >= 2
        if any(c.role for c in crowd):
            ids = []
            for c in crowd:
                rid = c.role or (ids[0] if ids else "QL_A")
                c.role = rid
                if rid not in ids:
                    ids.append(rid)
            names = {rid: self._role_name(rid) for rid in ids}
        elif all(rules.is_shout(c.text, c.t1 - c.t0) for c in crowd):
            self.crowd_shout = crowd
            return
        else:
            beats = " ".join(b.get("source_beat", "") or "" for b in self.sp.get("beats") or [])
            assign, nm = rules.anon_speakers([c.text for c in crowd], beats)
            ids = ["QL_A", "QL_B"] if len(crowd) > 1 else ["QL_A"]
            for c, side in zip(crowd, assign):
                c.role = ids[min(side, len(ids) - 1)]
            names = {ids[i]: nm.get(i) or "" for i in range(len(ids))}
        kit = self._army_kit() if military else "K28"
        males = 0
        for idx, rid in enumerate(ids):
            name = names.get(rid) or ""
            look = rules.role_look(name) if name else {}
            disp = name[:1].upper() + name[1:] if name else f"Người {'ABCDEFG'[idx % 7]}"
            if rid not in ("QL_A", "QL_B") and load_asset("characters", rid)[0] is not None:
                # vai hư cấu có tài sản riêng engine/assets/characters/<cast_role>.py (vd. P46_CHI, BAC_HA_CHA)
                a = Actor(rid, kit_id="K28" if not military else kit, warnings=self.warn, asset_id=rid, name=disp)
                a.role = "vai hư cấu"
                a.unit = "civilian"
                self.actors[rid] = a
                self.fict_ids.append(rid)
                continue
            a = Actor(rid, kit_id=kit, warnings=self.warn, asset_id="QC01", name=disp)
            a.role = "vai hư cấu"
            a.unit = "civilian"
            if look.get("female"):
                var = 3 if look.get("elder") else 0
            elif look.get("child"):
                var = 0
            elif look.get("elder"):
                var = 2 if idx % 2 == 0 else 5
            else:
                var = (1, 3, 4)[males % 3]
                males += 1
            a.base_opts = {"unit": "civilian", "variant": var}
            a.look = {k: True for k in ("female", "elder") if look.get(k)}
            if not any(look.values()) and males == 2 and not military:
                # hai người đàn ông vô danh cùng khung: người thứ hai quấn khăn đầu để phân biệt
                a.look["khan"] = True
            if military and MILCLONE_VERSION and not any(look.values()) and males >= 2:
                # hai lính vô danh cùng quân phục đứng cạnh nhau trông như nhân bản (21/12, báo cáo P21-S07):
                # người thứ hai đeo cung, áo sẫm hơn; người thứ ba áo sáng hơn, có ria (variant 4)
                k = (males - 2) % 2
                if k == 0:
                    a.unit = "archer"
                    a.base_opts = {"unit": "archer", "variant": var}
                tone = 0.80 if k == 0 else 1.15
                for key in ("mau_ao", "mau_giap"):
                    if isinstance(a.kit.get(key), str) and a.kit[key].startswith("#") and len(a.kit[key]) == 7:
                        rgb = [int(a.kit[key][i:i + 2], 16) for i in (1, 3, 5)]
                        a.kit[key] = "#" + "".join(f"{max(0, min(255, int(v * tone))):02X}" for v in rgb)
                self.milclone = True
            if look.get("child"):
                a.height = 0.80
            if not military:
                col = EXTRA_COLORS[(idx * 3 + self.seed) % len(EXTRA_COLORS)]
                a.kit["mau_ao"] = a.kit["mau_giap"] = col
            self.actors[rid] = a
            self.fict_ids.append(rid)
        for c in crowd:
            c.speaker = c.role

    def _map_cands(self, cands, t0=None, t1=None):
        """ứng viên khung thoại của kịch bản → mã diễn viên (CROWD → vai quần chúng đang nói / mọi vai)."""
        out = []
        for c in cands:
            if c == CROWD:
                ids = list(getattr(self, "fict_ids", []))
                if t0 is not None and ids:
                    talk = [x.speaker for x in self.cues if x.speaker in ids and x.t1 > t0 and x.t0 < t1]
                    ids = talk[:1] or ids
                out += [i for i in ids if i not in out]
            elif c not in out:
                out.append(c)
        return out

    def _castable(self, x):
        return bool(NV_RE.match(x or "")) or x in self.actors

    def _build_cast(self):
        film_nv = [a for a in (self.film.get("asset_ids") or []) if NV_RE.match(a)]
        self.actors = {}
        self._fict_cast()
        order = []
        for c in sorted(self.cues, key=lambda c: c.t0):
            if self._castable(c.speaker) and c.speaker not in order:
                order.append(c.speaker)
        for b in self.sp.get("beats") or []:
            for sh in b.get("shots") or []:
                for nid in self._map_cands(sh.get("visible_dialogue_candidates") or []):
                    if self._castable(nid) and nid not in order:
                        order.append(nid)
        for i, nid in enumerate(order):
            if nid not in self.actors:
                self.actors[nid] = Actor(nid, warnings=self.warn, order=i)
            self.actors[nid].order = i
        self.scene_cast = list(order)
        # nhân vật được nhắc tên trong nhịp (xuất hiện minh họa khi lời dẫn kể)
        pool = film_nv
        self.beat_cast = {}
        for bi, b in enumerate(self.sp.get("beats") or []):
            ids = [n for n in self._mentions(b.get("source_beat", ""), pool) if n not in self.scene_cast]
            self.beat_cast[bi] = ids
            for nid in ids:
                if nid not in self.actors:
                    self.actors[nid] = Actor(nid, warnings=self.warn, order=len(self.actors))
        if HATFIT_VERSION and self._fid() in HATFIT_FILMS:
            for a in self.actors.values():
                if getattr(a, "asset_id", None) in HATFIT_ASSETS:
                    a.base_opts = dict(a.base_opts, hatfit=True)
        # tốp lính hô (chỉ khi mọi lời 'Quân lính' là lời hô ngắn): đứng hàng sau, nhỏ hơn, không che vai chính
        self.troop = []
        if self.crowd_shout:
            kit = self._army_kit()
            units = ("spear", "sword_shield", "archer", "spear", "sword_shield")
            n = len(units)
            for i in range(n):
                a = Actor(f"TROOP{i}", kit_id=kit, group=True, order=100 + i, unit=units[i], asset_id="QC01",
                          name=CROWD)
                a.base_opts = {"unit": units[i], "variant": i % 6}
                a.depth = 1.0
                a.cues = list(self.crowd_shout)
                self.troop.append(a)
        for nid, a in self.actors.items():
            a.cues = [c for c in self.cues if c.speaker == nid]
        n = len(self.scene_cast)
        # hai người đứng gần (khung đôi không hở khoảng trống giữa); 3–4 người dàn đều
        slots = {1: [0.42], 2: [0.40, 0.60], 3: [0.30, 0.50, 0.70], 4: [0.23, 0.41, 0.59, 0.77]}
        xs = slots.get(n) or [0.15 + 0.7 * i / max(1, n - 1) for i in range(n)]
        for i, nid in enumerate(self.scene_cast):
            a = self.actors[nid]
            a.x = xs[i]
            a.facing = 1 if a.x <= 0.5 else -1
            if n == 1:
                a.facing = 1
        # tốp lính: hai cánh và hàng sau, tránh chỗ vai chính đứng (không chồng đầu lên người nói)
        spots = [0.06, 0.17, 0.83, 0.94, 0.28, 0.72, 0.50]
        taken = [self.actors[nid].x for nid in self.scene_cast]
        free = [x for x in spots if all(abs(x - c) >= 0.10 for c in taken)] or spots
        for i, a in enumerate(self.troop):
            a.x = free[i % len(free)] + (0.03 if i >= len(free) else 0.0)
            a.facing = 1 if a.x < 0.5 else -1
        for bi, ids in self.beat_cast.items():
            for j, nid in enumerate(ids):
                a = self.actors[nid]
                if n == 0:
                    a.x, a.facing = (0.42, 1) if j == 0 else (0.60, -1)
                else:
                    a.x, a.facing = (0.80 - 0.12 * j, -1)
        self._build_life()
        self._patch_kits()
        self._prepare_actors()

    def _patch_kits(self):
        """vá trang phục theo phim (engine/kit_patch.py: cờ K10 trơn ở P09/P10); ghi lại để film_build băm."""
        from .kit_patch import patch_for
        self.kit_patched = False
        fid = self.film.get("film_id")
        for a in list(self.actors.values()) + self.troop + self.life:
            p = patch_for(fid, a.kit_id)
            if p:
                a.kit.update(p)
                self.kit_patched = True

    # ------------------------------------------------ đời sống nền (cảnh chỉ có lời dẫn)
    LIFE_WALK = 0.011        # tốc độ người đi lại, phần bề ngang khung mỗi giây

    def _boatquiet(self, s):
        """boatquiet-1: khung toàn/cao không vai ở cửa sông P15 (máy 2: sông tím trống, thuyền tí hon) luân phiên
        khung người gác bờ và khung theo thuyền lớn có người chèo; không dựng được cả hai thì giữ khung cũ."""
        W = self.W
        n = self._bq_n = getattr(self, "_bq_n", -1) + 1
        if self.life and n % 2 == 0 and (self._frame_life(s, "stand") or self._frame_life(s, "walk")):
            return True
        if self.ambient.boats and self.stage.watery:
            b = max(self.ambient.boats, key=lambda bb: bb["s"])
            s.mode, s.follow = "stage", True
            s.anchor = (b, (s.t0 + s.t1) / 2, W * 0.5)
            z = 1 + (1.9 - 1) / Stage.DEPTH["mid"]
            s.cam0 = s.cam1 = (W / 2, b["y"], z)
            return True
        return False

    def _river_guard_kit(self):
        k = RIVER_GUARD_KIT.get(self.scene_sid)
        if not k and HARBORLIFE_VERSION:
            k = RIVER_GUARD_FILM_KIT.get(self._fid(), {}).get(self.scene_sid)
        return k

    def _build_life(self):
        """vài người sinh hoạt ở hậu cảnh khi cảnh chỉ có lời dẫn: lính gác (thành, trại, đồn, ải) hoặc dân
        (làng, đồng, sông, rừng…); 1 người đứng, 2 người đi ngang chậm. Không vẽ ở nội cảnh, bối cảnh
        phía bên kia/nước ngoài, hay khi cảnh đã có người nói/tốp lính."""
        self.life = []
        st = self.stage
        foreign = self.scene_sid in LIFE_FOREIGN
        fkit = LIFE_FOREIGN_KIT.get(self.scene_sid) if (foreign and LIFE_FOREIGN_V) else None
        if fkit and self._wg_phase() in ("siege", "fallen"):
            fkit = "K14"        # wallguard-1: bờ hào Ung Châu lúc vây và sau khi thành mất là quân Lý
        if self.troop:
            return
        if self.scene_cast and not (HARBORLIFE_VERSION and self._fid() in HARBOR_FILMS and st.watery
                                    and self._river_guard_kit()):
            return          # bờ sông phe mình (BC31): lính gác vẫn có ở khung phong cảnh, ẩn ở khung có vai
        if foreign and not (LIFE_FOREIGN_V and (fkit or (st.watery and st.water and not st.interior))):
            return
        if not wants_life(self.ls, self.sp):
            return
        if st.watery and not st.interior:
            # sông/biển: nền sân khấu là mặt nước → không đặt người đi bộ; thêm một thuyền lớn có người chèo
            # chạy chậm giữa dòng (thuyền Ambient ở xa quá nhỏ, khung trông như sông vắng)
            if st.water:
                y0, y1 = st.water
                rnd = random.Random(self.seed * 13 + 5)
                self.ambient.boats.append(dict(
                    y=y0 + 0.58 * (y1 - y0), s=1.30, x0=rnd.uniform(0.0, 0.8) * self.W,
                    v=(1 if self.seed % 2 else -1) * self.W * rnd.uniform(0.010, 0.014), ph=rnd.random()))
                if not (LIFE_RIVERBANK and y1 <= 0.86 * self.H and not foreign):
                    hkit = (HARBOR_FOREIGN_KIT.get(self.scene_sid) if foreign
                            else (self._river_guard_kit() or "K28"))
                    hguard = foreign or bool(self._river_guard_kit())
                    fallen = (any(w in self.scene_text for w in HARBOR_EMPTY_WORDS)
                              or str((self.sp or {}).get("id", "")) in HARBOR_AFTER_FALL)
                    if fallen and HARBORFALL_VERSION and foreign and hkit and self._fid() in HARBORFALL_FILMS:
                        hkit, fallen = "K14", False     # harborfall-1: bến đã mất có quân Lý giữ
                    top = (st.dry_top() if (HARBORLIFE_VERSION and hkit and self._fid() in HARBOR_FILMS
                                            and not fallen)
                           else None)
                    if top is not None:
                        # harborlife-1: bến có cầu tàu/bờ gỗ ở lớp gần: người đứng, đi lại trên cầu tàu (Khâm Châu
                        # 1075 là thành Tống: lính Tống đi tuần bến; bến Việt: dân)
                        dmax = (st.floor - (top + 0.012 * self.H)) / (0.05 * self.H)
                        if dmax >= 0:
                            self._life_people(guards=hguard, kit=hkit, n_walk=2, stand_depth=min(1.2, dmax),
                                              walk_depth=max(0.01, min(1.0, dmax)))
                            for a in self.life:
                                a.harbor = True
                    return
                if LIFE_BANK_VERSION:
                    dmax = (st.floor - (y1 + 0.012 * self.H)) / (0.05 * self.H)
                    if dmax < 0:
                        return
                    self._life_people(guards=False, kit="K28", n_walk=0, stand_depth=min(1.6, dmax))
                    return
                self._life_people(guards=False, kit="K28", n_walk=0)
                return
            if self.scene_sid in LIFE_FOREIGN or not LIFE_SHORE:
                return
            # không có dải nước ngang (bãi cọc triều rút, sông nhìn từ trên): người đi lại trên bãi như đất liền
        if foreign and not fkit:
            return
        if st.preset == "palace" and not self.stage_choice.get("borrowed") and not foreign:
            # cung điện toàn lời dẫn: hai lính gác đứng hai bên điện (không đi lại trong điện)
            kit = self._army_kit()
            for i, x in enumerate((0.11, 0.89)):
                a = Actor(f"LIFE{i}", kit_id=kit, group=True, order=200 + i, unit="archer",
                          warnings=self.warn, asset_id="QC01", name="")
                a.base_opts = {"unit": "archer", "variant": (i + self.seed) % 6}
                a.cues, a.life, a.depth, a.x = [], "stand", 1.6, x
                a.facing = 1 if x < 0.5 else -1
                self.life.append(a)
            if PALACELIFE_VERSION and palacelife_on(self.film, self.sp):
                n0 = len(self.life)
                self._life_people(guards=False, kit="K28", n_walk=1, spots=[0.36, 0.64], stand_depth=1.9,
                                  walk_depth=2.4, id0=2)
                for a in self.life[n0:]:
                    a.palacelife = True
            return
        if (LIFE_TEMPLE and st.preset == "temple" and not self.stage_choice.get("borrowed") and not foreign
                and not str(st.opts.get("variant", "")).startswith("noi")):
            self._life_people(guards=False, kit="K28", n_walk=0, spots=[0.36, 0.64])   # sân đền, giữa khung
            return
        if st.interior or self.domestic:
            return
        guards = st.preset in LIFE_GUARDS or bool(fkit)
        kit = fkit or (self._army_kit() if guards else "K28")
        self._life_people(guards, kit, n_walk=2)

    def _life_people(self, guards, kit, n_walk=2, walk_depth=None, spots=None, stand_depth=None, id0=0):
        used = [a.x for ids in self.beat_cast.values() for a in (self.actors[i] for i in ids)]
        spots = spots or [0.14, 0.86, 0.30, 0.70]
        stand_x = next((x for x in spots if all(abs(x - u) >= 0.12 for u in used)), None)
        plan = []
        if stand_x is not None:
            plan.append(("stand", stand_x))
        plan += [("walk", 0.0), ("walk", 0.5)][:n_walk]
        rnd = random.Random(self.seed * 31 + 7)
        for i, (mode, x) in enumerate(plan):
            a = Actor(f"LIFE{i + id0}", kit_id=kit, group=True, order=200 + i + id0, unit="spear" if guards else "civilian",
                      warnings=self.warn, asset_id="QC01", name="")
            if guards:
                # lính đứng gác mang cung, lính tuần mang khiên (giáo của rig cầm ngang, chĩa vào người bên cạnh)
                unit = "archer" if mode == "stand" else "sword_shield"
                a.unit = unit
                a.base_opts = {"unit": unit, "variant": (i + self.seed) % 6}
            else:
                var = (0, 1, 4, 2, 3)[(i + self.seed) % 5]
                a.base_opts = {"unit": "civilian", "variant": var}
                col = EXTRA_COLORS[(i * 2 + self.seed) % len(EXTRA_COLORS)]
                a.kit["mau_ao"] = a.kit["mau_giap"] = col
            a.cues = []
            a.life = mode
            if mode == "stand":
                a.depth = 1.6 if stand_depth is None else stand_depth
                a.x = x
                a.facing = 1 if x < 0.5 else -1
            else:
                a.depth = walk_depth if walk_depth else 2.2 + 0.4 * (i % 2)
                a.vx = self.LIFE_WALK * (1 if (i + self.seed) % 2 else -1) * (0.85 + 0.3 * rnd.random())
                a.x0 = (x + 0.37 * rnd.random()) % 1.0
                a.x = a.x0
                a.facing = 1 if a.vx > 0 else -1
            self.life.append(a)

    def _life_at(self, a, t):
        """vị trí người đi lại ở thời điểm t (đi vòng ra ngoài mép khung rồi vào lại)."""
        if getattr(a, "life", None) == "walk":
            a.x = self._walk_x(a, t)

    def _walk_x(self, a, t):
        if getattr(a, "life", None) != "walk":
            return a.x
        return (a.x0 + a.vx * (t - self.scene_t0)) % 1.3 - 0.15

    def _life_edges(self, shots):
        """lifecam-1: người sinh hoạt (đứng/đi lại) bị mép trái/phải khung cắt ở bất kỳ lúc nào trong shot thì
        không vẽ trong shot đó — trước đây người đi ngang tiền cảnh cắt nửa thân nhiều giây (P42 ~1000 s)."""
        W = self.W
        m = 0.01 * W
        for s in shots:
            w = getattr(s, "walk", None)
            if w is not None and s.comp != "walk" and getattr(w, "harbor", False):
                s.walk = None       # shot đổi bố cục sau khi chọn (shotvar): người bờ gần không còn là chủ thể
            if s.subjects:      # khung có vai (tướng ở P20-S04 B03): người bờ gần không chen vào
                s.hide.update(a.id for a in self.life if getattr(a, "harbor", False))
            if s.mode == "stage" and s.follow:
                # máy bám thuyền không đo người sinh hoạt: người trên bờ gần (harborlife) quá to, bị mép trên cắt đầu
                s.hide.update(a.id for a in self.life if getattr(a, "harbor", False))
            if s.mode != "stage" or s.follow:
                continue
            self._use(s.stage_key or self.main_key)
            for a in self.life:
                if a is getattr(s, "walk", None) or a.id in s.hide:
                    continue
                hw0 = self._half_w(a)
                n = max(2, int(s.dur / 0.5))
                for k in range(n + 1):
                    t = s.t0 + s.dur * k / n
                    cx, _, z = self.cam_at(s, t)
                    sx = W / 2 + (self._walk_x(a, t) * W - cx) * z
                    hw = hw0 * z
                    inside = sx - hw >= m and sx + hw <= W - m
                    outside = sx + hw <= -m or sx - hw >= W + m
                    if not (inside or outside):
                        s.hide.add(a.id)
                        s.lifecam = True
                        break
                    if LIFE_BANK_VERSION and inside:
                        # bank2: mép trên/dưới khung cắt đầu hoặc chân người sinh hoạt → bỏ người đó trong shot
                        _, fy, top, _ = self._body(a)
                        cam = self.cam_at(s, t)
                        _, y_top, _ = self.stage.project(cam, 0.0, top, 1.0)
                        _, y_foot, _ = self.stage.project(cam, 0.0, fy, 1.0)
                        if y_top < 0 or y_foot > self.H:
                            if (y_top >= 0 and s.comp == "stand" and a is getattr(s, "standlife", None)
                                    and self._wg_spec()):
                                continue    # wallguard-1: trung cảnh người gác là chủ thể khung, chân ngoài khung là cỡ cảnh
                            s.hide.add(a.id)
                            s.lifecam = True
                            break
            # hai người sinh hoạt chồng gần trùng nhau (người đi đuổi kịp người kia): bỏ người ở xa hơn
            vis = [a for a in self.life if a.id not in s.hide]
            for i, a in enumerate(vis):
                for b in vis[i + 1:]:
                    if a.id in s.hide or b.id in s.hide:
                        continue
                    n = max(2, int(s.dur / 0.5))
                    for k in range(n + 1):
                        t = s.t0 + s.dur * k / n
                        cx, _, z = self.cam_at(s, t)
                        if abs(self._walk_x(a, t) - self._walk_x(b, t)) * W * z < 0.6 * (self._half_w(a) + self._half_w(b)) * z:
                            far = a if a.depth > b.depth else b
                            if far is getattr(s, "walk", None):
                                far = b if far is a else a
                            s.hide.add(far.id)
                            s.lifecam = True
                            break
        self._use(self.main_key)

    def _boatmix_cover(self, s, yb):
        dm = Stage.DEPTH["mid"]
        return all(self.stage.project(self.cam_at(s, tt), self.W / 2, yb, dm)[1] >= self.H + 1
                   for tt in (s.t0, 0.5 * (s.t0 + s.t1), s.t1 - 1e-3))

    def _boatmix_lift(self, shots):
        """boatmix-1: khung phong cảnh chặt (máy ≥ 2) sẽ bỏ lớp tiền cảnh → nâng máy (≤ 0,16 H) để đáy khung
        nằm trong phần lớp giữa phủ kín (không hở dải nền ở mép dưới); không đủ thì giữ nguyên khung và tiền cảnh."""
        for s in shots:
            if not (s.mode == "stage" and not s.subjects and s.cam0 is not None and s.cam0[2] >= 2.0
                    and getattr(s, "comp", None) in ("boat", "ground", "egret", "horizon")):
                continue
            self._use(s.stage_key or self.main_key)
            yb = self.stage.solid_bottom("mid")
            if yb is None:
                continue
            keep = (s.cam0, s.cam1, getattr(s, "ylift", 0.0))
            for _ in range(17):
                if self._boatmix_cover(s, yb):
                    break
                if s.follow and self.ambient.boats:
                    s.ylift = getattr(s, "ylift", 0.0) - 0.01 * self.H
                else:
                    c1 = s.cam1 or s.cam0
                    s.cam0 = (s.cam0[0], s.cam0[1] - 0.01 * self.H, s.cam0[2])
                    s.cam1 = (c1[0], c1[1] - 0.01 * self.H, c1[2])
            else:
                s.cam0, s.cam1, s.ylift = keep
        self._use(self.main_key)

    def _boat_cut(self, shots):
        """boatcam-1: khung lời dẫn sông/biển trống người → bám thuyền lớn có người chèo."""
        W, H = self.W, self.H
        n = 0
        # boatclose-1: phim chưa PASS, ven sông không người sinh hoạt — khung rộng thấy thuyền nhỏ xíu cũng bám thuyền,
        # và lượt "giữ khung sông rộng" chỉ còn 1/6 (còn lại cận người chèo)
        bcl = bool(not self.life and boatclose_on(self.film, self.sp))
        for s in shots:
            if (s.mode != "stage" or s.subjects or s.follow or getattr(s, "walk", None) is not None
                    or s.timeline or s.gfx or not s.cam0):
                continue
            self._use(s.stage_key or self.main_key)
            st = self.stage
            if st.interior or not st.watery or not st.water or not self.ambient.boats:
                continue
            big = max(self.ambient.boats, key=lambda b: b["s"])
            if big["s"] < 1.0:
                continue
            tm = (s.t0 + s.t1) / 2
            cam = self.cam_at(s, tm)
            seen = False
            for a in self.life:
                if a.id in s.hide:
                    continue
                sx = W / 2 + (self._walk_x(a, tm) * W - cam[0]) * cam[2]
                if 0.05 * W < sx < 0.95 * W:
                    seen = True
                    break
            if seen:
                continue
            bx, by = self.ambient.boat_pos(big, tm)
            sx, sy, _ = st.project(cam, bx, by, Stage.DEPTH["mid"])
            if 0.12 * W < sx < 0.88 * W and 0 < sy < H and not (bcl and cam[2] < 1.6):
                continue
            d = Stage.DEPTH["mid"]
            k = n % 3
            n += 1
            if k == 1 and not (bcl and (n // 3) % 2 == 1):
                continue            # xen một khung cảnh sông giữ nguyên (cảnh lập), tránh chuỗi bám thuyền liền
            boat, zm = big, 1.7
            if k == 1:
                zm = 2.6            # boatclose-1: cận người chèo thay khung sông rộng
            if k == 2:
                small = sorted((b for b in self.ambient.boats if b is not big), key=lambda b: -b["s"])
                if small and small[0]["s"] >= 0.45:
                    boat, zm = small[0], 1.0 + 0.9 / small[0]["s"]       # thuyền nhỏ: máy gần hơn
                else:
                    zm = 1.35
            s.follow = True
            s.anchor = (boat, tm, W * (0.44 if boat["v"] > 0 else 0.56))
            z = 1 + (min(zm, 3.0) - 1) / d
            s.cam0, s.cam1 = (W / 2, boat["y"], z), (W / 2, boat["y"], z * 1.03)   # cam_at bám thuyền + đẩy 3 %
            s.camvar = False
            s.boatcut = True
        self._use(self.main_key)

    def _cast_cut(self, shots):
        """castcut-1: khung sân khấu không chủ thể ở cảnh ngoài trời trên cạn mà suốt shot không thấy trọn người nào
        (vai diễn, người sinh hoạt — người sinh hoạt chạm mép khung bị ẩn cả shot) → dời máy ngang để trọn đường đi
        của một người (ưu tiên vai diễn, rồi người gần tâm khung) nằm trong khung suốt shot, gần 1/3 khung; bỏ ẩn
        người đó và kiểm lại mép cho người sinh hoạt khác. Giữ cỡ khung và độ lia; giữ khung mở cảnh (lập cảnh),
        sông/biển (boatcam), nội cảnh (21/12 #42, P43-S08 ~105 s toàn cảnh cổng thành trống người)."""
        W, H = self.W, self.H
        for i, s in enumerate(shots):
            if i == 0 or (s.mode != "stage" or s.subjects or s.follow or getattr(s, "walk", None) is not None
                          or s.timeline or s.gfx or not s.cam0 or not s.cam1 or getattr(s, "boatcut", False)):
                continue
            self._use(s.stage_key or self.main_key)
            st = self.stage
            if st.interior or st.watery:
                continue
            n = max(2, int(s.dur / 0.5))
            ts = [s.t0 + s.dur * k / n for k in range(n + 1)]

            def path(a, dx=0.0):
                out = []
                for t in ts:
                    cx, _, z = self.cam_at(s, t)
                    out.append((W / 2 + (self._walk_x(a, t) * W - (cx + dx)) * z, self._half_w(a) * z))
                return out

            def inside(a, dx=0.0, lo=0.01, hi=0.99):
                return all(sx - hw >= lo * W and sx + hw <= hi * W for sx, hw in path(a, dx))

            cast = [a for a in self.visible_actors(s.t0, s.bi) if a.id not in s.hide]
            life = list(self.life)
            shown = [a for a in cast if inside(a)] + [a for a in life if a.id not in s.hide and inside(a)]
            if shown or not (cast or life):
                continue
            tm = (s.t0 + s.t1) / 2
            zm = self.cam_at(s, tm)[2]

            def sx_mid(a):
                return W / 2 + (self._walk_x(a, tm) * W - self.cam_at(s, tm)[0]) * zm

            best, keep = None, (s.cam0, s.cam1, set(s.hide))
            for a in sorted(cast, key=lambda u: abs(sx_mid(u) - W / 2)) + \
                    sorted(life, key=lambda u: abs(sx_mid(u) - W / 2)):
                p = path(a)
                lo = max(0.10 * W - (sx - hw) for sx, hw in p)      # dời màn hình tối thiểu (d ≥ lo)
                hi = min(0.90 * W - (sx + hw) for sx, hw in p)      # dời màn hình tối đa (d ≤ hi)
                if lo > hi:
                    continue
                mid = (min(sx for sx, _ in p) + max(sx for sx, _ in p)) / 2
                tgt = 0.32 * W if mid < W / 2 else 0.68 * W
                d = clamp(tgt - mid, lo, hi)
                dx = -d / zm                                        # sx = W/2 + (x − cx)·z → cx giảm d/z
                c0 = st.clamp_cam(s.cam0[0] + dx, s.cam0[1], s.cam0[2])
                c1 = st.clamp_cam(s.cam1[0] + dx, s.cam1[1], s.cam1[2])
                old = (s.cam0, s.cam1)
                s.cam0, s.cam1 = c0, c1
                if inside(a, 0.0, 0.06, 0.94) and not self._feet_wet(s, a, tm):
                    best = a
                    break
                s.cam0, s.cam1 = old                                # mép sân khấu không cho dời đủ
            if best is None:
                continue
            s.hide.discard(best.id)
            s.castcut = True
            if self.life:
                self._life_edges([s])                               # người sinh hoạt khác có thể chạm mép mới
            if best.id in s.hide:                                   # mép trên/dưới cắt người được chọn: trả lại
                s.cam0, s.cam1, s.hide = keep[0], keep[1], keep[2]
                s.castcut = False
        self._use(self.main_key)

    def _feet_wet(self, s, a, t):
        """chân người đặt trên dải nước vẽ trong bối cảnh (hào, suối) dù bối cảnh không khai là cảnh nước: lấy mẫu
        nền đã vẽ (sky…near) ngay dưới chân ở máy của shot; nền xanh lam (b − r > 24, b ≥ g) → ướt. Chỉ dùng để
        không dời máy lộ người đứng trên nước (castcut)."""
        import numpy as np
        W, H = self.W, self.H
        st = self.stage
        cam = self.cam_at(s, t)
        x, y, h = self._actor_stage(a)
        sx, sy, z = st.project(cam, self._walk_x(a, t) * W, y, 1.0)
        hw = max(4.0, 0.35 * self._half_w(a) * z)
        y0 = int(clamp(sy - 0.012 * h * z, 0, H - 3))
        x0, x1 = int(clamp(sx - hw, 0, W - 2)), int(clamp(sx + hw, 1, W - 1))
        if x1 - x0 < 2:
            return False
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        ctx = cairo.Context(surf)
        for n in ("sky", "far", "mid", "near"):
            if n in st.layers:
                st.draw_layers(ctx, cam, t, [n])
        surf.flush()
        px = np.frombuffer(surf.get_data(), dtype=np.uint8).reshape(H, surf.get_stride())[:, :W * 4]
        px = px.reshape(H, W, 4)[y0:y0 + 3, x0:x1].astype(np.float32)      # BGRA
        b, g, r = float(px[..., 0].mean()), float(px[..., 1].mean()), float(px[..., 2].mean())
        return b - r > 24 and b >= g

    def _frame_life(self, s, kind):
        """lifecam-1: khung người sinh hoạt trong cảnh lời dẫn — 'walk': máy lia theo một người đi trên bờ/đường
        (người ở 1/3 khung, chừa khoảng phía trước); 'stand': trung–toàn một người đứng gác/đứng làm việc."""
        W, H = self.W, self.H
        if self.stage.interior and not any(getattr(a, "palacelife", False) for a in self.life) \
                and not getattr(self, "_castlife_ok", False):
            return False
        lo, hi = s.t0 - 0.3, s.t1 + 0.3
        if kind == "walk":
            ws = [a for a in self.life if getattr(a, "life", None) == "walk"]
            for a in ws[(s.si + len(self.shots_planned)) % max(1, len(ws)):] + ws:
                u0 = (a.x0 + a.vx * (lo - self.scene_t0)) % 1.3
                u1 = u0 + a.vx * (hi - lo)
                if not (0.0 <= u1 < 1.3) or min(u0, u1) - 0.15 < 0.14 or max(u0, u1) - 0.15 > 0.86:
                    continue
                _, _, top, body = self._body(a)
                z = clamp(self._cut_z(body, self.CUT_FULL), 1.0 if getattr(a, "harbor", False) else 1.25, 2.3)
                cy = top - self.HEADROOM * body + H / (2 * z)
                x0 = self._walk_x(a, s.t0) * W
                s.mode, s.walk, s.comp, s.lifecam = "stage", a, "walk", True
                s.cam0 = s.cam1 = (x0, cy, z)
                return True
            return False
        st = [a for a in self.life if getattr(a, "life", None) == "stand"]
        if not st:
            return False
        k = s.si + len(self.shots_planned)
        if getattr(self, "_castlife_ok", False):
            k = self._castlife_k = getattr(self, "_castlife_k", -1) + 1     # luân phiên người gác giữa các khung
        a = st[k % len(st)]
        ax, _, top, body = self._body(a)
        full = (len(self.shots_planned) // 3) % 2 or getattr(a, "harbor", False)   # người trên cầu tàu: thấy chân
        z = clamp(self._cut_z(body, self.CUT_FULL if full else self.CUT_MEDIUM),
                  1.05 if getattr(a, "harbor", False) else 1.3, 2.6)
        cy = top - self.HEADROOM * body + H / (2 * z)
        # người ở 1/3 khung, khoảng nhìn về phía mặt
        cx = ax + a.facing * 0.16 * W / z
        s.mode, s.comp, s.lifecam = "stage", "stand", True
        s.standlife = a
        s.cam0, s.cam1 = (cx - s.drift * 0.02 * W / z, cy, z), (cx + s.drift * 0.02 * W / z, cy, z * 1.04)
        return True

    def _prepare_actors(self):
        """nhân vật có tài sản toàn thân đang cưỡi ngựa/voi trong cảnh không cưỡi → đứng bằng hình người
        theo kit (cận vẫn dùng tài sản); trong nhà/đời thường không cầm vũ khí."""
        ride = any(w in self.scene_text for w in RIDE_WORDS)
        for a in self.actors.values():
            if a.mod is None or not NV_RE.match(a.id):
                continue
            if ride and MOUNT_VERSION and self.bank.is_mounted(a):
                a.mounted = True
                a.mount_k = mount_scale(a.mod, a.kit)
                a.height = a.height * a.mount_k
                continue
            if not ride and self.bank.is_mounted(a):
                a.standin = True
                a.unit = "civilian"
                self.warn.append(f"{a.id} ({a.name}): tài sản toàn thân đang cưỡi, cảnh không cưỡi → toàn thân "
                                 f"vẽ người đứng theo kit {a.kit_id}, cận vẫn dùng tài sản")

    def visible_actors(self, t, bi):
        ids = list(self.scene_cast) + list(self.beat_cast.get(bi, []))
        return [self.actors[i] for i in ids]

    # ------------------------------------------------ shot
    def _build_shots(self):
        shots = []
        for bi, b in enumerate(self.sp.get("beats") or []):
            for si, d in enumerate(b.get("shots") or []):
                shots.append(Shot(d, b, bi, si))
        shots.sort(key=lambda s: s.t0)
        for s in shots:
            s.cands = self._map_cands(s.cands, s.t0, s.t1)
        if not shots:
            shots = [Shot({"id": self.sp.get("id", "") + "-AUTO", "start_ms": self.sp["start_ms"],
                           "end_ms": self.sp["end_ms"], "camera": "wide", "move": "slow_reframe",
                           "framing_profile": "space"}, None, 0, 0)]
        # lấp khe hở thời gian bằng shot liền kề
        for i in range(len(shots) - 1):
            if shots[i].t1 < shots[i + 1].t0:
                shots[i].t1 = shots[i + 1].t0
        shots[0].t0 = min(shots[0].t0, self.scene_t0)
        shots[-1].t1 = max(shots[-1].t1, self.scene_t1)
        shots = self._recut_dialogue(shots)
        self.shots = shots
        self._map_anims = {}
        bkeys = self._beat_keys()
        for s in shots:
            s.stage_key = bkeys[s.bi] if 0 <= s.bi < len(bkeys) else self.main_key
        self._mark_timelines(shots)
        self._single_n = {}
        self._shotvar_on = shotvar_on(self.film, self.sp)
        self._sigc = self._prior_sigc() if self._shotvar_on else {}
        self.shots_planned = []
        for i, s in enumerate(shots):
            self._use(s.stage_key)
            self._plan(s, i)
        self._use(self.main_key)
        self._sigc_final = dict(self._sigc)
        if LIFECAM_VERSION and self.life:
            self._life_edges(shots)
        if BOATCAM_VERSION:
            self._boat_cut(shots)
        if BOATMIX_VERSION and boatmix_on(self.film, self.sp):
            self._boatmix_lift(shots)
        if CASTCUT_VERSION:
            self._cast_cut(shots)
        # thẻ tựa / chú thích địa danh (đầu cảnh và mỗi lần đổi bối cảnh giữa cảnh)
        self.title_card = None
        if self.scene_t0 < 1.0 and self.film.get("title"):
            self.title_card = (self.scene_t0 + 1.0, 6.5, self.film["title"], "Sử Việt 2D")
        # chữ trên màn hình theo nhịp hình (bảng, tựa, nhãn): từ đầu nhịp, giữ tối đa 9 s (nhãn 14 s, tựa 6,5 s)
        self.ost_windows = []
        for b, v in ost_entries(self.sp):
            o0 = b["start_ms"] / 1000.0 + 0.6
            o1 = min(b["end_ms"] / 1000.0 - 0.4, o0 + {"label": 14.0, "title": 6.5}.get(v["kind"], 9.0))
            if o1 - o0 >= 2.0:
                self.ost_windows.append((o0, o1 - o0, v["kind"], v["lines"]))
        settings = load_data("settings")
        self.place_captions = []
        prev_sid = None
        for i, sh in enumerate(shots):
            sid = (sh.stage_key or self.main_key)[0]
            if sid == prev_sid:
                continue
            prev_sid = sid
            cap_t = sh.t0 + (8.5 if (i == 0 and self.title_card) else 1.2)
            # không chồng lên trục năm / bản đồ
            for sh2 in shots[i:]:
                if sh2.t1 <= cap_t:
                    continue
                if sh2.mode == "map" or sh2.gfx or sh2.timeline:
                    cap_t = max(cap_t, sh2.t1 + 1.0)
                else:
                    break
            if (sh.stage_key or self.main_key) in self._borrowed:
                continue        # nội thất mượn: không ghi tên nơi của BC mượn
            place = _short_place(settings.get(sid, {}).get("ten", ""))
            if not place or cap_t + 5.0 > self.scene_t1:
                continue
            # năm: chỉ khi nhịp lúc hiện chú thích ghi đúng một năm (phim đầu: năm trong tựa phim)
            cur = next((x for x in shots if x.t0 <= cap_t < x.t1), sh)
            end = next((x for x in shots if x.t0 <= cap_t + 5.0 < x.t1), cur)
            if (cur.stage_key or self.main_key)[0] != sid or (end.stage_key or self.main_key)[0] != sid:
                continue        # bối cảnh đã đổi trước khi chú thích kịp hiện hết
            yrs = _years(cur.beat_text)
            if not yrs and i == 0 and self.scene_t0 < 1.0:
                yrs = _years(self.film.get("title", ""))
            txt = place + (f" · {yrs[0]}" if len(yrs) == 1 else "")
            self.place_captions.append((cap_t, 5.0, txt))
        self.place_caption = self.place_captions[0] if self.place_captions else None

    # ------------------------------------------------ cắt lại chuỗi thoại theo mốc lời
    MAX_DIALOGUE_SHOT = 6.5
    MIN_DIALOGUE_SHOT = 1.8

    def _is_dialogue(self, s):
        if s.fp == "graphic" or s.camera == "high":
            return False
        if any(c in self.actors for c in s.cands):
            return True
        return any(c.speaker in self.actors and c.t1 > s.t0 + 0.3 and c.t0 < s.t1 - 0.3 for c in self.cues)

    def _recut_dialogue(self, shots):
        """thoại: không giữ một khung quá ~6,5 s. Chuỗi shot thoại liền nhau trong cùng nhịp được cắt lại
        theo mốc lời thật (cue_timing): khung người nói khi người đó nói, người nghe phản ứng / khung đôi
        lúc lặng, lời dài thì xen khung đôi (vẫn thấy người nói)."""
        out, i = [], 0
        while i < len(shots):
            if not self._is_dialogue(shots[i]):
                out.append(shots[i])
                i += 1
                continue
            j = i
            while j + 1 < len(shots) and shots[j + 1].bi == shots[i].bi and self._is_dialogue(shots[j + 1]):
                j += 1
            run = shots[i:j + 1]
            if max(x.dur for x in run) <= self.MAX_DIALOGUE_SHOT + 0.3:
                out.extend(run)
            else:
                out.extend(self._recut_run(run))
            i = j + 1
        return out

    def _recut_run(self, run):
        T0, T1 = run[0].t0, run[-1].t1
        MIN, MAX = self.MIN_DIALOGUE_SHOT, self.MAX_DIALOGUE_SHOT
        cues = sorted((c for c in self.cues if c.speaker in self.actors and c.t1 > T0 + 0.2 and c.t0 < T1 - 0.2),
                      key=lambda c: c.t0)
        marks = sorted([(c.t0 - 0.3, 1) for c in cues] + [(c.t1 + 0.5, 0) for c in cues])
        pts = []
        for k, (p, kind) in enumerate(marks):
            # lời sau bắt đầu ngay sau khi lời trước dứt → chỉ cắt một lần, ngay trước người nói mới
            if kind == 0 and any(kd == 1 and 0 <= q - p < MIN for q, kd in marks[k + 1:k + 3]):
                continue
            pts.append(p)
        cuts = [T0]
        for p in pts:
            if p - cuts[-1] >= MIN and T1 - p >= MIN:
                cuts.append(p)
        cuts.append(T1)
        spans = []
        for a, b in zip(cuts, cuts[1:]):
            n = max(1, int(math.ceil((b - a) / MAX - 1e-6)))
            spans += [(a + (b - a) * q / n, a + (b - a) * (q + 1) / n) for q in range(n)]
        visible = {a.id for a in self.visible_actors(T0, run[0].bi)}
        parts = []
        for x in run:
            for c in x.cands:
                if c in visible and c not in parts:
                    parts.append(c)
        for c in cues:
            if c.speaker in visible and c.speaker not in parts:
                parts.append(c.speaker)
        lines = {p: sum(1 for c in cues if c.speaker == p) for p in parts}

        def partner(x):
            others = sorted((p for p in parts if p != x), key=lambda p: -lines.get(p, 0))
            if others:
                return others[0]
            rest = [a for a in self.visible_actors(T0, run[0].bi) if a.id != x]
            return rest[0].id if rest else None

        out, prev, last, sizes, ntwo = [], [], None, {}, 0
        base_of = lambda o: "close" if o.camera == "close" else "medium"

        def single(aid, orig, role):
            """khung đơn: cỡ luân phiên theo người (lần đầu theo shot gốc, lần sau đổi cỡ)."""
            b = base_of(orig)
            alt = "medium" if b == "close" else "close"
            last_size = sizes.get(aid)
            size = b if last_size is None else (alt if last_size == b else b)
            sizes[aid] = size
            return (role, aid, size)

        for k, (a, b) in enumerate(spans):
            ov = {}
            for c in cues:
                o = min(b, c.t1) - max(a, c.t0)
                if o > 0:
                    ov[c.speaker] = ov.get(c.speaker, 0.0) + o
            spk = max(ov, key=ov.get) if ov else None
            if spk is not None and ov[spk] < min(1.0, 0.3 * (b - a)):
                spk = None
            orig = next((x for x in run if x.t0 <= (a + b) / 2 < x.t1), run[-1])
            p1 = prev[-1] if prev else None
            p2 = prev[-2] if len(prev) > 1 else None
            nxt = next((c.speaker for c in cues if c.t0 >= b - 0.35), None)
            if spk is not None:
                mate = partner(spk)
                if p1 and p1[1] == spk and p1[0] != "two":
                    # cùng người tiếp tục trong khung đơn → khung đôi (vẫn thấy người nói) hoặc đổi cỡ
                    fr = ("two", spk, "two") if mate else single(spk, orig, "spk")
                elif (mate and p1 and p2 and p1[0] != "two" and p2[0] != "two" and b - a >= 3.0
                      and sum(1 for q in prev[-3:] if q[0] == "two") == 0 and len(prev) % 3 == 2):
                    fr = ("two", spk, "two")          # thỉnh thoảng nhắc lại không gian hai người
                else:
                    fr = single(spk, orig, "spk")
                last = spk
            else:
                mate = partner(last) if last else None
                if last is None:
                    fr = ("two", nxt, "two")          # mở chuỗi bằng khung đôi
                elif mate is not None and not (p1 and p1[0] == "react"):
                    fr = single(mate, orig, "react")  # lặng sau lời: mặt người nghe
                else:
                    fr = ("two", last, "two")
            if p1 is not None and fr == p1:
                fr = ("two", fr[1], "two") if fr[0] != "two" else single(fr[1] or last, orig, "spk")
            role, aid, size = fr
            ns = copy.copy(orig)
            ns.t0, ns.t1 = a, b
            ns.sub = 0 if abs(a - orig.t0) < 1e-6 else 1
            ns.id = orig.id if ns.sub == 0 and abs(b - orig.t1) < 1e-6 else f"{orig.id}.{k + 1:02d}"
            ns.cut_in = orig.cut_in if ns.sub == 0 else "cut"
            ns.subjects, ns.hide, ns.subject = [], set(), None
            ns.force = fr
            mate = partner(aid) if aid else None
            ns.pair = [x for x in (aid, mate) if x]
            if size == "two":
                ns.move = "lock_or_reframe"
                ns.variant = ntwo
                ntwo += 1
            out.append(ns)
            prev.append(fr)
        return out

    _TL_STOP = {"Hai", "Trận", "Tên", "Năm", "Chữ", "Cận", "Ngày"}

    def _progress(self, t, b0, b1):
        """0→1 theo cửa sổ thời gian của nhịp: hiện dần nhãn/mũi tên/mốc, giữ trọn ở 20 % cuối nhịp."""
        return _ease(clamp((t - b0 - 0.6) / max(1.5, 0.8 * (b1 - b0) - 0.6), 0.0, 1.0))

    def _mark_timelines(self, shots):
        """nhịp trục năm (chữ nhịp 'trục năm/mốc/dòng thời gian/niên biểu…', film_rules.beat_graphic):
        tài sản engine/assets/graphics/GFX_TL_<phim>.py. Hợp đồng mới: META["scene_presets"] → preset theo
        cảnh (không có thì chữ trùng tựa preset, rồi preset đầu), draw(..., progress=) theo cửa sổ nhịp, hiện
        suốt các shot không thoại của nhịp. Tài sản cũ (P13: PRESETS theo đuôi mã cảnh) giữ cách cũ.
        Thiếu tài sản → trục năm thủ tục trên bối cảnh (≥2 năm) hoặc chú thích năm + cảnh báo."""
        fid = self.film.get("id") or str(self.sp.get("id", "")).split("-")[0]
        mod, err = load_asset("graphics", f"GFX_TL_{fid}")
        meta = (getattr(mod, "META", {}) or {}) if mod is not None else {}
        if mod is not None and not meta.get("scene_presets") and isinstance(getattr(mod, "PRESETS", None), dict):
            self._mark_timelines_legacy(shots, mod)
            return
        beats = {}
        for s in shots:
            beats.setdefault(s.bi, []).append(s)
        sid = self.sp.get("id", "")
        for bi, group in sorted(beats.items()):
            text = group[0].beat_text or ""
            bt0 = (group[0].beat or {}).get("start_ms", group[0].t0 * 1000.0) / 1000.0
            bt1 = (group[0].beat or {}).get("end_ms", group[-1].t1 * 1000.0) / 1000.0
            in_win, win_preset = rules.window_preset(mod, sid, bt0, bt1)
            if rules.beat_graphic(text) != "timeline" and not in_win:
                continue
            on = [s for s in group if not self._is_dialogue(s)]
            if not on:
                continue
            if mod is None:
                msg = f"thiếu tài sản trục năm GFX_TL_{fid} ({err}) — nhịp trục năm của {sid} dùng trục thủ tục/bối cảnh"
                if msg not in self.warn:
                    self.warn.append(msg)
                for s in on:
                    s.tl_wanted = True
                continue
            preset, how = (win_preset, "scene_windows") if win_preset else rules.pick_preset(mod, sid, text)
            if how == "first" and TLFIRST_VERSION:
                # không có preset cho cảnh này: preset đầu là niên biểu của cảnh khác (P43 S07/S08/S10 phủ ba lần
                # bảng "Văn thư và thương lượng" của S03 lên cảnh cổng, 21/12 #42) → trục năm/chú thích năm theo
                # chính chữ nhịp, như khi thiếu tài sản
                msg = (f"GFX_TL_{fid} chưa có preset cho {sid} — nhịp dùng trục năm/chú thích năm theo chữ nhịp, "
                       f"không lấy niên biểu cảnh khác")
                if msg not in self.warn:
                    self.warn.append(msg)
                for s in on:
                    s.tl_wanted = True
                    s.tl_first = True
                continue
            kw = {"preset": preset} if preset else {}
            prog = rules.accepts(mod.draw, "progress")
            if how == "first":
                msg = f"GFX_TL_{fid} chưa có preset cho {sid} — dùng preset đầu '{preset}'"
                if msg not in self.warn:
                    self.warn.append(msg)
            for s in on:
                s.gfx = (mod, kw, on[0].t0, on[-1].t1, prog)

    def _mark_timelines_legacy(self, shots, mod):
        """tài sản GFX_TL kiểu P13: preset theo đuôi mã cảnh (S03, S10…). Nhịp graphic khớp từ khóa/nhãn mốc
        → hiện suốt nhịp; nhịp thường có 'mốc/trục' và ≥2 năm → hiện ở shot đầu nhịp (dựng rộng)."""
        suffix = str(self.sp.get("id", "")).split("-")[-1]
        pre = (getattr(mod, "PRESETS", {}) or {}).get(suffix)
        if pre is None:
            return
        evs = list(pre.get("events") or [])
        band = (pre.get("band") or "").lower()
        beats = {}
        for s in shots:
            beats.setdefault(s.bi, []).append(s)
        for bi, group in sorted(beats.items()):
            text = group[0].beat_text or ""
            low = text.lower()
            graphic = any(s.fp == "graphic" for s in group)
            if graphic and ("bản đồ" in low or "sơ đồ" in low):
                continue
            yrs = _years(text)
            kw = any(w in low for w in ("mốc", "trục", "dòng thời gian", "thời gian"))

            def hit(ev):
                if str(ev[0]) in yrs:
                    return True
                toks = [w for w in re.findall(r"\w+", ev[1]) if w[:1].isupper() and len(w) >= 3 and w not in self._TL_STOP]
                return any(re.search(r"(?<!\w)" + re.escape(w) + r"(?!\w)", text) for w in toks)
            matched = [e for e in evs if hit(e)]
            band_hit = bool(band) and any(w in low for w in re.findall(r"\w+(?:\s\w+)?", band)[:1])
            eligible = (graphic and (kw or matched or band_hit)) or (kw and len(yrs) >= 2)
            if not eligible:
                continue
            kwargs = {"preset": suffix}
            if graphic and matched and len(matched) < len(evs) and not kw and not band_hit:
                kwargs = {"events": matched, "highlight": str(matched[-1][0])}
            on = group if graphic else group[:1]
            for s in on:
                s.gfx = (mod, kwargs, on[0].t0, on[-1].t1, False)

    def _card_label(self, a, kind, beat_text):
        return a.name + (f" · {a.role}" if a.role else "") if kind == "ten" else card_name(beat_text, a.name)

    def _fix_card(self, s):
        """thẻ tên phải gọi đúng người đang ở trong khung (21/12, P34-S05: 'Lữ Nghị · Tướng' trên cận tướng Hậu Trần):
        người trong khung có tên trong nhịp → thẻ gọi người đó; khung có người nhưng không ai được nêu tên → bỏ thẻ."""
        aid, named, kind = s.card
        if s.mode == "close" and s.subject is not None:
            on = [s.subject]
        elif s.mode == "stage" and s.subjects:
            on = [a for a in s.subjects if a.id not in s.hide]
        else:
            return
        if any(a.id == aid for a in on):
            return
        low = s.beat_text.lower()
        hit = [a for a in on if a.id in named]
        if hit:
            hit.sort(key=lambda a: min([low.find(v) for v in self._name_variants(a.id) if v and v in low] or [9999]))
            s.title = (s.title[0], s.title[1], self._card_label(hit[0], kind, s.beat_text))
        else:
            s.title = None

    def _plan(self, s, idx):
        self._plan_inner(s, idx)
        if CARDSUBJ_VERSION and s.title and getattr(s, "card", None):
            self._fix_card(s)
        prev = self._prev_shot if idx > 0 else None
        # hai cận liền nhau cùng một người → cắt nhảy: shot sau đổi thành khung đơn trung cảnh
        if (prev is not None and s.mode == "close" and prev.mode == "close" and s.subject is not None
                and prev.subject is s.subject):
            a = s.subject
            # người đứng thay: khung đơn toàn thân (trung cảnh của họ cũng là cận)
            self._frame_group(s, [a], 1.9 if a.standin else 2.5)
            s.subject = None
        # tránh cắt nhảy: hai shot liền nhau cùng người, cùng cỡ khung → đổi khung đơn ↔ khung đôi
        if (prev is not None and s.mode == "stage" and prev.mode == "stage" and s.subjects
                and prev.subjects and not s.follow and s.cam0 and prev.cam0
                and [a.id for a in s.subjects] == [a.id for a in prev.subjects]
                and abs(s.cam0[2] / prev.cam0[2] - 1) < 0.25):
            cast = self.visible_actors(s.t0, s.bi)
            s.hide = set()
            if s.force and len(s.subjects) == 1:
                # chuỗi thoại đã chia vai: giữ người trong khung, chỉ đổi cỡ (trung → cận)
                s.mode, s.subject, s.subjects = "close", s.subjects[0], []
            elif s.force:
                self._frame_group(s, list(s.subjects), 1.6 if s.cam0[2] > 1.85 else 2.3)
            elif len(s.subjects) == 1 and len(cast) > 1:
                self._frame_group(s, cast, 2.0)
            elif len(s.subjects) >= 2:
                spk = self._active_of([a.id for a in s.subjects], s) or s.subjects[0]
                self._frame_group(s, [spk], 2.5)
        # quy tắc cắt: shot sau gần trùng khung shot trước (cùng tâm, cùng cỡ) → đổi cỡ cảnh rõ rệt
        if (prev is not None and s.mode == "stage" and prev.mode == "stage" and not s.subjects
                and not s.follow and s.cam0 is not None and prev.cam0 is not None):
            pe = self.cam_at(prev, prev.t1 - 1e-3)
            z0 = s.cam0[2]
            if (abs(s.cam0[0] - pe[0]) * z0 < 0.12 * self.W and abs(math.log(z0 / pe[2])) < 0.15
                    and abs(s.cam0[1] - pe[1]) * z0 < 0.08 * self.H):
                f = 1.3 if pe[2] < 1.7 else 0.78
                s.cam0 = (s.cam0[0], s.cam0[1], s.cam0[2] * f)
                s.cam1 = (s.cam1[0], s.cam1[1], s.cam1[2] * f)
        if (INSRUN_VERSION and prev is not None and s.mode == "insert" and prev.mode == "insert"
                and insrun_on(self.film, self.sp)):
            self._insrun(s, idx)
        if SHOTVAR_VERSION and getattr(self, "_shotvar_on", False):
            self._shotvar(s, idx, prev)
        wa = getattr(s, "walk", None)
        if (WALKGROUND_VERSION and wa is not None and wa.depth >= 2.0 and s.cam0 is not None and s.cam0[2] > 1.2
                and walkground_on(self.film, self.sp)):
            # walkground-1: sau mọi lượt đổi cỡ khung (nhảy cắt, shotvar), người đi xa giữ máy ≤ 1,2; nếu thành
            # gần trùng khung shot trước thì lùi về toàn (1,0)
            _, _, top, body = self._body(wa)
            pe = self.cam_at(prev, prev.t1 - 1e-3) if prev is not None and prev.cam0 is not None else None
            zc = 1.2 if pe is None else max((1.2, 1.0), key=lambda z: abs(math.log(z / pe[2])))
            cy = top - self.HEADROOM * body + self.H / (2 * zc) if zc > 1.0 else self.H / 2
            s.cam0, s.cam1 = (s.cam0[0], cy, zc), (s.cam1[0], cy, zc)
        if s.mode == "stage" and not s.follow and s.cam0 is not None:
            self._clear_cast(s)
            if not s.subjects:
                self._hide_cut(s)
        self._prev_shot = s

    def _insrun(self, s, idx):
        """cận đạo cụ thứ hai liền nhau → khung người đang có mặt (người nói/người gần nhất) hoặc bối cảnh có sự sống."""
        cast = self.visible_actors(s.t0, s.bi)
        s.mode, s.prop, s.variant = "stage", None, 0
        s.insrun = True
        if cast:
            sub = self._active_of([a.id for a in cast], s)
            if sub is not None:
                self._frame_group(s, [sub], 2.3)
            else:
                self._frame_group(s, cast, 1.9 if len(cast) > 1 else 2.3)
        else:
            self._frame_poi(s, idx, z=1.6)

    def _prior_sigc(self):
        """bộ đếm bố cục sau cảnh (không phải trận) liền trước của phim: bố cục lặp qua nhiều cảnh cùng bối cảnh
        (P18 sông BC31 ở 6 cảnh) cũng được đổi. Tính lại cảnh trước khi cần (đệm theo tiến trình)."""
        sc = [x for x in self.film.get("scenes", []) if not x.get("battle_ref") and "beats" in x]
        ids = [x.get("id") for x in sc]
        me = self.sp.get("id")
        if me not in ids or ids.index(me) == 0:
            return {}
        prev = sc[ids.index(me) - 1]
        fid = str(prev.get("id", "")).split("-")[0]
        key = (fid, prev.get("id"), id(self.film), INSRUN_VERSION, PALACELIFE_VERSION, NIGHTLIFE_VERSION, BOATCLOSE_VERSION, WALKGROUND_VERSION, BOATMIX_VERSION,
               DOCINS_VERSION, CASTLIFE_VERSION, HARBORLIFE_VERSION, HARBORINS_VERSION, WALLGUARD_VERSION)
        if key not in _SIGC_CACHE:
            try:
                lit = load_film(fid)[1]
                pl = next((x for x in lit.get("scenes", []) if x.get("id") == prev.get("id")), {})
                r = SceneRenderer(self.film, prev, pl, 320, 180, 24, None, [])
                _SIGC_CACHE[key] = dict(getattr(r, "_sigc_final", {}))
            except Exception:
                _SIGC_CACHE[key] = {}
        return dict(_SIGC_CACHE[key])

    def _comp_sig(self, s):
        """chữ ký bố cục để đếm lặp trong cảnh; None = shot không tính (bản đồ, trục năm, chèn đạo cụ, máy bám)."""
        if s.mode == "close" and s.subject is not None:
            return (s.stage_key[0] if s.stage_key else None, "close", s.subject.id)
        if s.mode != "stage" or s.cam0 is None or s.follow or s.timeline or s.gfx or s.map:
            return None
        z = max(1e-3, s.cam0[2])
        if s.subjects:
            return (s.stage_key[0] if s.stage_key else None, "sub", tuple(sorted(a.id for a in s.subjects)),
                    round(math.log(z) / 0.2))
        # phong cảnh không người: khung rộng (thuyền/chân trời/đất nhìn xa đều như nhau) là một bố cục; khung chặt
        # theo điểm nhìn; khung người sinh hoạt theo người
        who = getattr(getattr(s, "walk", None), "id", None)
        if z < 1.45 and s.comp not in ("stand", "walk"):
            return (s.stage_key[0] if s.stage_key else None, "land", "loose")
        return (s.stage_key[0] if s.stage_key else None, "land", s.comp, who, z >= 1.45)

    def _shotvar(self, s, idx, prev):
        if s.title or getattr(s, "card", None) or s.caption:
            sig = self._comp_sig(s)
            if sig is not None:
                self._sigc[sig] = self._sigc.get(sig, 0) + 1
            return
        sig = self._comp_sig(s)
        if sig is None:
            return
        n = self._sigc.get(sig, 0)
        if n < 2 or sig[1] == "close":
            self._sigc[sig] = n + 1
            return
        psig = self._comp_sig(prev) if prev is not None else None
        import copy as _copy

        def snap():
            return ({k: (_copy.copy(v) if isinstance(v, (list, set, dict)) else v) for k, v in s.__dict__.items()},
                    dict(self._single_n), len(self.shots_planned))

        def restore(st):
            s.__dict__.clear()
            s.__dict__.update({k: (_copy.copy(v) if isinstance(v, (list, set, dict)) else v) for k, v in st[0].items()})
            self._single_n = dict(st[1])
            del self.shots_planned[st[2]:]

        base = snap()
        alts = []
        cast = self.visible_actors(s.t0, s.bi)
        if s.subjects:
            subs = list(s.subjects)
            # khung đơn chỉ cho người đang nói trong shot (người nói phải luôn trong khung); hai người cùng nói → giữ đôi
            talk = {c.speaker for c in self.cues if c.t1 > s.t0 and c.t0 < s.t1 and c.speaker in self.actors}
            on = [a for a in subs if a.id in talk]
            for a in subs:
                if len(subs) >= 2 and len(on) <= 1 and (not on or a is on[0]):
                    alts.append(("one", a))
            if len(cast) > len(subs):
                alts.append(("group", None))
        else:
            for k in range(1, 6):
                alts.append(("poit", idx + k))
                alts.append(("poi", idx + k))
        best, best_n, best_st = None, n, None
        for kind, arg in alts:
            restore(base)
            if kind == "one":
                self._frame_group(s, [arg], 2.5)
            elif kind == "close":
                s.mode, s.subject, s.subjects = "close", arg, []
                s.cam0 = s.cam1 = None
            elif kind == "group":
                self._frame_group(s, cast, 1.9)
            else:
                s.comp, s.cam0, s.cam1, s.anchor, s.camvar = None, None, None, None, False
                self._frame_poi(s, arg, z=1.7)
                if kind == "poit":
                    # khung chặt: đẩy vào điểm nhìn (thuyền, cò, mặt đất, người) cho bố cục khác hẳn khung rộng
                    if s.comp in ("horizon", None) or s.cam0 is None or s.cam0[2] >= 1.45:
                        continue
                    f = max(1.9, s.cam0[2] * 1.6) / s.cam0[2]
                    s.cam0 = (s.cam0[0], s.cam0[1], s.cam0[2] * f)
                    s.cam1 = (s.cam1[0], s.cam1[1], s.cam1[2] * f) if s.cam1 else s.cam0
            a_sig = self._comp_sig(s)
            if a_sig is None or a_sig == psig or a_sig == sig:
                continue
            c = self._sigc.get(a_sig, 0)
            if c < best_n:
                best, best_n, best_st = a_sig, c, snap()
                if c == 0:
                    break
        if best is None:
            restore(base)
            self._sigc[sig] = n + 1
            return
        restore(best_st)
        s.shotvar = True
        self._sigc[best] = best_n + 1

    def _hide_cut(self, s):
        """shot không chọn người (phong cảnh/cò/thuyền/chân trời): ai bị mép khung cắt ngang đầu hoặc nửa
        người thì không vẽ trong shot này (cutaway), thay vì để một cái đầu mất nửa ở mép trên."""
        W, H = self.W, self.H
        for o in self.visible_actors(s.t0, s.bi):
            if o.id in s.hide:
                continue
            x, y, top, body = self._body(o)
            hw = self._half_w(o)
            for cam in (s.cam0, s.cam1):
                cx, cy, z = self.stage.clamp_cam(*cam)
                sx0, sx1 = W / 2 + (x - hw - cx) * z, W / 2 + (x + hw - cx) * z
                sy_top, sy_feet = H / 2 + (top - cy) * z, H / 2 + (y - cy) * z
                if sx1 <= 0 or sx0 >= W or sy_top >= H:
                    continue                      # hẳn ngoài khung
                head_cut = sy_top < 0.01 * H
                side_cut = s.comp is not None and (sx0 < 0 or sx1 > W)
                if head_cut or side_cut:
                    s.hide.add(o.id)
                    break

    def _map_window(self, t0, t1):
        """(có, preset) theo META.scene_windows của MAP_<phim> cho nhịp [t0, t1] (giây phim)."""
        if not hasattr(self, "_map_mod_cache"):
            fid = self.film.get("id") or str(self.sp.get("id", "")).split("-")[0]
            self._map_mod_cache = load_asset("maps", f"MAP_{fid}")[0]
        return rules.window_preset(self._map_mod_cache, self.sp.get("id", ""), t0, t1)

    def _map_for(self, s):
        """tài sản bản đồ engine/assets/maps/MAP_<phim>.py (nạp lại mỗi lần gọi). Preset: META["scene_presets"]
        của cảnh → chú thích '"preset" (Pxx-Syy)' trong docstring (kiểu P13) → chữ trùng tựa preset → preset đầu."""
        fid = self.film.get("id") or str(self.sp.get("id", "")).split("-")[0]
        mid = f"MAP_{fid}"
        mod, err = load_asset("maps", mid)
        if mod is None:
            self.warn.append(f"thiếu tài sản bản đồ {mid} ({err}) — shot {s.id} dùng cảnh rộng bối cảnh, máy trôi chậm")
            return None
        sid = self.sp.get("id", "")
        meta = getattr(mod, "META", {}) or {}
        presets = list(meta.get("presets") or getattr(mod, "SPECS", {}).keys())
        bt0 = (s.beat or {}).get("start_ms", s.t0 * 1000.0) / 1000.0
        bt1 = (s.beat or {}).get("end_ms", s.t1 * 1000.0) / 1000.0
        hit, wp = rules.window_preset(mod, sid, bt0, bt1)
        if hit and wp and (not presets or wp in presets):
            return mod, wp
        if not (meta.get("scene_presets") or {}).get(sid):
            for name, scene in re.findall(r'"(\w+)"\s*\((P\d+-S\d+)\)', mod.__doc__ or ""):
                if scene == sid and (not presets or name in presets):
                    return mod, name
        pick, how = rules.pick_preset(mod, sid, s.beat_text)
        if how == "first" and len(presets) > 1:
            msg = f"{mid} chưa có preset cho {sid} — dùng preset đầu '{pick}'"
            if msg not in self.warn:
                self.warn.append(msg)
        return mod, pick

    def _map_anim(self, s, mod, preset):
        """kịch bản động của sơ đồ (film_map.RiverMap) cho nhịp chứa shot s, khớp lời dẫn trong nhịp."""
        key = (s.bi, preset)
        if key in self._map_anims:
            return self._map_anims[key]
        spec = (getattr(mod, "SPECS", {}) or {}).get(preset) if preset else None
        rm = None
        if isinstance(spec, dict) and spec.get("zones") and spec.get("channel"):
            same = [x for x in self.shots if x.bi == s.bi]
            bt0 = min(x.t0 for x in same)
            bt1 = max(x.t1 for x in same)
            narr = [c for c in self.cues if c.speaker not in self.actors and c.t1 > bt0 and c.t0 < bt1]
            if narr:
                c = max(narr, key=lambda c: min(c.t1, bt1) - max(c.t0, bt0))
                pieces, t0, t1 = (c.pieces or [(c.text, c.t0, c.t1)]), c.t0, c.t1
            else:
                pieces, t0, t1 = [], bt0 + 1.5, max(bt0 + 4.0, bt1 - 4.0)
            times = film_map.keyword_times(pieces, t0, t1)
            try:
                rm = film_map.RiverMap(spec, times)
            except (KeyError, IndexError, TypeError, ValueError) as e:
                self.warn.append(f"sơ đồ {preset}: không dựng được diễn tiến ({e}) — vẽ tĩnh")
                rm = None
        self._map_anims[key] = rm
        return rm

    def _map_cam(self, s, u):
        """(z, fx, fy) máy quay trên sơ đồ: rộng → đẩy vào khu cọc → rộng (khi có diễn tiến)."""
        rm = s.map_anim
        if rm is None:
            # sơ đồ tĩnh (không diễn tiến cọc/sông): nhãn và chú thích nằm sát mép khung, đẩy sâu sẽ cắt chữ
            # (pilot P13 v2 cắt mất "Nam Hán") nên chỉ trôi rất nhẹ quanh tâm.
            z, fx, fy = 1.0 + 0.035 * _ease(u), 0.5, 0.5
        else:
            zx, zy = rm.zone
            fxm, fym = (zx + rm.mouth[0]) / 2, (zy + rm.mouth[1]) / 2
            e = _ease(u)
            if s.map_role == "first":
                z, fx, fy = lerp(1.0, 1.22, e), lerp(0.5, lerp(0.5, zx, 0.4), e), lerp(0.5, lerp(0.5, zy, 0.4), e)
            elif s.map_role == "mid":
                # đẩy vào đến khi thuyền mắc cọc, rồi lùi chậm cho thấy lại cửa sông khi lời dẫn chú giải
                tp = clamp((rm.T["stuck1"] + 0.8 - s.t0) / s.dur, 0.4, 0.85)
                if u <= tp:
                    z = lerp(1.72, 1.95, _ease(u / tp))
                else:
                    z = lerp(1.95, 1.50, _ease((u - tp) / (1 - tp)))
                fx, fy = fxm + 0.01 * s.drift * (1 - 2 * e), fym
            elif s.map_role == "last":
                e2 = _ease(clamp(u / 0.55, 0, 1))
                z = lerp(1.35, 1.0, e2) * (1.0 + 0.02 * clamp((u - 0.55) / 0.45, 0, 1))
                fx, fy = lerp(fxm, 0.5, e2), lerp(fym, 0.5, e2)
            else:
                z, fx, fy = lerp(1.0, 1.08, e), lerp(0.5, 0.52, e), lerp(0.5, 0.52, e)
        half = 0.5 / z
        return z, clamp(fx, half, 1 - half), clamp(fy, half, 1 - half)

    def draw_map(self, ctx, s, t):
        """sơ đồ ước lệ trọn khung. Có diễn tiến (khu cọc + lòng sông): cọc, con nước, thuyền chạy theo
        lời dẫn; tựa ở shot đầu/cuối nhịp, chú thích "ước lệ" ở mọi shot (vẽ theo khung, không bị cắt)."""
        W, H = self.W, self.H
        mod, preset, t_beat = s.map[:3]
        t_end = s.map[3] if len(s.map) > 3 else s.t1
        rm = s.map_anim
        u = (t - s.t0) / s.dur
        # tài sản theo hợp đồng mới (nhận progress, không có diễn tiến cọc/sông): tài sản tự vẽ tựa, thẻ và
        # chú thích theo bố cục trọn khung, nên máy chỉ đẩy rất nhẹ quanh tâm, không cắt mép, không vẽ tựa chồng.
        own = rm is None and rules.accepts(mod.draw, "progress")
        if own:
            z, fx, fy = 1.0 + 0.035 * _ease(u), 0.5, 0.5
            # cửa sổ nhiều nhịp: hiện dần suốt ~3/4 cửa sổ để mỗi nhịp có thêm chi tiết mới
            kspan = 0.75 if (len(s.map) > 4 and s.map[4]) else 0.6
            ramp = kspan * (t_end - t_beat)
            floor = 0.15
            if MAPFLOOR_VERSION:
                # 21/12, báo cáo P16-S04/S10: cửa sổ 2 phút hiện dần suốt 90 s → 15 s đầu gần như giấy trắng.
                # Nay nền, sông và tên vùng (≈0–0,3 theo quy ước tài sản) có ngay; nhãn hiện dần trong ≤45 s.
                ramp, floor = min(ramp, MAP_RAMP_MAX), MAP_FLOOR
            x = clamp((t - t_beat - 0.3) / max(1.5, ramp), 0.0, 1.0)
            prog = floor + (1.0 - floor) * _ease(x)      # không để giấy trống: thấy tựa + nền ngay từ đầu nhịp
        else:
            z, fx, fy = self._map_cam(s, u)
            prog = self._progress(t, t_beat, t_end) if rules.accepts(mod.draw, "progress") else None
        ctx.set_source_rgb(0.80, 0.70, 0.50); ctx.paint()
        # vùng an toàn trên phụ đề: cả sơ đồ, tựa và chú thích "ước lệ" thu vào phần trên khung
        # (phụ đề SRT chiếm ~18% đáy), giấy phủ trọn khung. Cùng tỉ lệ với hud.tactical_map của trận.
        ctx.save()
        ctx.translate(W * (1 - hud.MAP_SAFE_K) / 2, H * hud.MAP_SAFE_TOP)
        ctx.scale(hud.MAP_SAFE_K, hud.MAP_SAFE_K)
        ctx.rectangle(0, 0, W, H); ctx.clip()      # tài sản vẽ tràn mép không lộ ra lề giấy
        ctx.save()
        ctx.translate(W / 2, H / 2); ctx.scale(z, z); ctx.translate(-fx * W, -fy * H)
        try:
            if own:
                kw = {"preset": preset} if preset else {}
                mod.draw(ctx, W, H, max(0.0, t - t_beat), a=1.0, progress=prog, **kw)
            else:
                film_map.draw_base(mod, ctx, W, H, max(0.0, t - t_beat), preset, strip_zones=rm is not None,
                                   progress=prog)
            if rm is not None:
                film_map.draw_overlay(ctx, W, H, t, rm)
        except Exception as e:  # noqa: BLE001 — tài sản bản đồ do tác nhân khác viết
            msg = f"tài sản bản đồ lỗi khi vẽ ({e}) — shot {s.id} dùng cảnh rộng"
            if msg not in self.warn:
                self.warn.append(msg)
            ctx.restore()
            ctx.restore()
            s.mode = "stage"
            s.cam0 = s.cam1 = (W / 2, H / 2, 1.04)
            self.draw_stage(ctx, s, t, self.cam_at(s, t))
            return
        ctx.restore()
        # viền tối nhẹ như ống kính, không đổi màu giấy
        g = cairo.RadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, W * 0.72)
        g.add_color_stop_rgba(0, 0, 0, 0, 0.0)
        g.add_color_stop_rgba(1, 0.05, 0.03, 0.01, 0.35)
        ctx.set_source(g); ctx.paint()
        if own:
            ctx.restore()
            return
        spec = (getattr(mod, "SPECS", {}) or {}).get(preset) or {}
        title_rect = None
        if s.map_role in ("first", "last", "only"):
            tw = film_map.label(ctx, W, H, spec.get("title", ""), W / 2, H * 0.105, 0.052,
                                smooth(clamp((t - s.t0 - 0.1) / 0.5, 0, 1)))
            title_rect = (W / 2 - tw / 2 - H * 0.02, H * 0.04, W / 2 + tw / 2 + H * 0.02, H * 0.125)
        if rm is not None:
            film_map.screen_labels(ctx, W, H, t, rm,
                                   lambda mx, my: ((mx - fx) * W * z + W / 2, (my - fy) * H * z + H / 2),
                                   t_beat, title_rect)
        # chú thích "ước lệ" giữ liên tục qua các shot của nhịp (chỉ hiện dần ở đầu nhịp)
        film_map.caption_strip(ctx, W, H, spec.get("note", ""), smooth(clamp((t - t_beat - 0.2) / 0.5, 0, 1)))
        ctx.restore()

    def _half_w(self, o):
        x0, _, x1, _ = self.bank.extents(o, "full")
        return max(abs(x0), abs(x1)) * self._actor_stage(o)[2] / 100.0

    def _clear_cast(self, s):
        """dịch ngang máy ít nhất có thể để không ai bị mép khung cắt nửa người ở đầu/cuối shot
        (người trong khung chính phải nằm trọn). Không tìm được thì giữ nguyên."""
        W = self.W
        cast = [o for o in self.visible_actors(s.t0, s.bi) if o.id not in s.hide]
        if not cast:
            return
        subs = {id(a) for a in s.subjects}
        info = [(self._actor_stage(o)[0], self._half_w(o), id(o) in subs) for o in cast]
        m = 0.02 * W

        def ok(cam):
            cx, _, z = self.stage.clamp_cam(*cam)
            for ax, hw, must in info:
                sx, h = W / 2 + (ax - cx) * z, hw * z
                inside = sx - h >= m and sx + h <= W - m
                outside = sx + h <= -m or sx - h >= W + m
                if (must and not inside) or not (inside or outside):
                    return False
            return True

        c0, c1 = s.cam0, s.cam1
        for step in range(0, 61):
            for sgn in ((1,) if step == 0 else (1, -1)):
                dx = sgn * step * 0.01 * W
                a, b = (c0[0] + dx, c0[1], c0[2]), (c1[0] + dx, c1[1], c1[2])
                if ok(a) and ok(b):
                    s.cam0, s.cam1 = a, b
                    return

    def _plan_inner(self, s, idx):
        W, H, st = self.W, self.H, self.stage
        tl_proc = getattr(s, "tl_wanted", False) and len(_years(s.beat_text)) >= 2
        if (s.gfx or tl_proc) and s.fp != "graphic":
            # shot mang trục năm: khung rộng, người nhỏ ở nửa dưới, dải chữ ở nửa trên
            s.drift = 1 if idx % 2 == 0 else -1
            s.mode = "stage"
            c = (W / 2 + s.drift * 0.02 * W, H * 0.5, 1.04)
            s.cam0, s.cam1 = c, (c[0] - s.drift * 0.015 * W, c[1], 1.07)
            if not s.gfx:
                yrs = _years(s.beat_text)
                s.timeline = (((s.beat or {}).get("start_ms", s.t0 * 1000.0)) / 1000.0, yrs)
            return
        cast = [a for a in self.visible_actors(s.t0, s.bi)]
        cast_ids = [a.id for a in cast]
        cands = [c for c in s.cands if c in self.actors]
        text = s.beat_text.lower()
        props = props_for(s.beat_text)
        if GOURD_VERSION and "bầu nước" in text and "water" in props and self._fid() in GOURD_FILMS:
            props = ["pottery" if p == "water" else p for p in props]     # gourd-1: bầu nước là vật đựng
            s.doctext = "bình nước"                                       # DC12 dạng bình cổ cao
        if CLOTHONCE_VERSION and props == ["cloth"] and str((self.sp or {}).get("id", "")) in CLOTHONCE_SCENES:
            props = []                                                    # clothonce-1: không lặp khung chèn tấm vải
        if len(props) > 1 and "water" in props:
            props = [p for p in props if p != "water"]
        shot_cues = [self.cue_by_id[c] for c in s.cue_ids if c in self.cue_by_id]
        speaking = [c for c in self.cues if c.t1 > s.t0 and c.t0 < s.t1 and c.speaker in self.actors]
        # hướng trôi máy luân phiên giữa các shot liền nhau (tránh hai khung giống hệt nhau)
        s.drift = (1 if idx % 2 == 0 else -1) * (1 if self.seed % 2 else -1)
        wants_insert = (s.fp == "detail" or s.pp == "detail" or text.startswith("cận") or text.startswith("cắt sang")) \
            and props and not speaking
        if (DOCINS_VERSION and not wants_insert and fix65_on(self.film, self.sp) and text.startswith("hình ")
                and "scroll" in props and not speaking and any(w in text for w in _DOC_WORDS)):
            wants_insert = True     # docins-1: "Hình một văn thư tượng trưng" → khung chèn tờ giấy
            s.doctext = "gửi thư"   # vẽ dạng bức thư niêm phong (DC05 'thu'), không phải cuốn sổ
        # thẻ tên khi nhịp là "Tên …"/"Màn tên …"
        named = self._mentions(s.beat_text, list(self.actors.keys()))
        if _TEN_RE.search(text) and named and s.si == 0 and s.sub == 0:
            a = self.actors[named[0]]
            s.title = (s.t0 + 0.8, min(6.5, s.dur - 1.0), a.name + (f" · {a.role}" if a.role else ""))
            s.card = (a.id, named, "ten")
        elif is_name_card(s.beat_text) and named and s.si == 0 and s.sub == 0:
            # 'Thẻ Lưu Nhân Chú': thẻ tên nhân vật ở shot đầu của nhịp (CARD_VERSION)
            a = self.actors[named[0]]
            s.title = (s.t0 + 0.8, min(6.5, s.dur - 1.0), card_name(s.beat_text, a.name))
            s.card = (a.id, named, "the")
        yrs = _years(s.beat_text)
        beat_t0 = (s.beat or {}).get("start_ms", s.t0 * 1000.0) / 1000.0
        beat_t1 = (s.beat or {}).get("end_ms", s.t1 * 1000.0) / 1000.0
        gk = rules.beat_graphic(s.beat_text)
        if gk is None and self._map_window(beat_t0, beat_t1)[0]:
            gk = "map"          # tài sản bản đồ khai báo cửa sổ nhịp (META.scene_windows) dù chữ nhịp không nói "bản đồ"
        tl_wanted = getattr(s, "tl_wanted", False)
        if s.gfx:
            pass
        elif (s.fp == "graphic" or tl_wanted) and (len(yrs) >= 3 or (len(yrs) >= 2 and (
                gk == "timeline" or "trục" in text or "thời gian" in text))):
            s.timeline = (beat_t0, yrs)
        elif (s.fp == "graphic" or (tl_wanted and not speaking)) and yrs and s.si == 0:
            s.caption = (s.t0 + 0.8, min(7.0, s.dur - 1.0), " · ".join(f"Năm {y}" if i == 0 else y for i, y in enumerate(yrs)))
        map_missing = False
        if gk == "map" and (s.fp == "graphic" or (s.fp in ("context", "space") and not speaking)):
            m = self._map_for(s)
            if m is not None:
                mt0, mt1, win = beat_t0, beat_t1, False
                span = rules.window_span(m[0], self.sp.get("id", ""), beat_t0, beat_t1) if MAPWIN_VERSION else None
                if span and (span[0] < beat_t0 - 0.5 or span[1] > beat_t1 + 0.5):
                    # cửa sổ bản đồ trải nhiều nhịp: diễn tiến liền mạch theo cả cửa sổ (21/12, bảng khung P02-S07:
                    # cùng một sơ đồ vẽ lại từ đầu 4 lần trong 144 s)
                    mt0, mt1, win = min(beat_t0, span[0]), max(beat_t1, span[1]), True
                s.mode, s.map, s.variant = "map", (m[0], m[1], mt0, mt1, win), s.si % 3
                nb = len((s.beat or {}).get("shots") or []) or 1
                s.map_role = "only" if nb == 1 else ("first" if s.si == 0 else ("last" if s.si >= nb - 1 else "mid"))
                s.map_anim = self._map_anim(s, m[0], m[1])
                return
            map_missing = True

        if s.fp == "graphic" or map_missing:
            s.mode = "stage"
            c = (W / 2 + s.drift * 0.02 * W, H * 0.5, 1.04)
            if map_missing:
                # thiếu bản đồ: cảnh rộng bối cảnh, máy trôi chậm (không khung tĩnh)
                s.cam0, s.cam1 = c, (c[0] - s.drift * 0.03 * W, c[1], 1.10)
                return
            s.cam0, s.cam1 = c, (c[0] - s.drift * (0.0 if s.move == "lock" else 0.015 * W), c[1], 1.06 if s.move != "lock" else 1.04)
            if cast and s.si > 0 and not s.gfx and not s.timeline:
                self._frame_group(s, cast, 1.4)
            elif (BOATQUIET_VERSION and not cast and s.si > 0 and not s.gfx and not s.timeline
                  and self._fid() in BOATQUIET_FILMS and self._boatquiet(s)):
                return          # boatquiet-1: nhịp chữ dài ở cửa sông: shot sau của nhịp là người gác / thuyền gần
            elif not cast and not s.gfx and not s.timeline and CAMVAR_VERSION:
                # nhịp chữ/bảng trên phong cảnh không người: máy trôi chậm thay vì khung đứng yên cả nhịp
                s.cam1 = (c[0] - s.drift * 0.06 * W, c[1], 1.11)
                s.camvar = True
            return
        if s.force:
            role, aid, size = s.force
            a = self.actors.get(aid) if aid else None
            if size == "close" and a is not None:
                s.mode, s.subject = "close", a
                return
            if size == "two" or a is None:
                grp = [self.actors[x] for x in s.pair if x in self.actors and x in cast_ids]
                if len(grp) < 2:
                    grp = cast
                if grp:
                    self._frame_group(s, grp, 2.2 if s.variant % 2 == 0 else 1.7)
                else:
                    self._frame_poi(s, idx, z=1.6)
                return
            self._frame_group(s, [a], 2.5)
            return
        if s.camera == "close":
            if cands:
                sub = self._active_of(cands, s) or self.actors[cands[0]]
                s.mode, s.subject = "close", sub
            elif cast and wants_insert and s.si % 3 == 2:
                # nhịp cận dài nhiều shot: xen một cận người (phản ứng) để không lặp đạo cụ
                sub = self._active_of(cast_ids, s) or cast[(s.si // 3) % len(cast)]
                s.mode, s.subject = "close", sub
            elif wants_insert or (s.pp == "detail" and props):
                s.mode, s.prop = "insert", props[(s.si) % len(props)] if props else ("water" if st.water else "scroll")
                s.variant = s.si % 3
            elif cast:
                sub = self._active_of(cast_ids, s) or cast[s.si % len(cast)]
                s.mode, s.subject = "close", sub
            elif props:
                s.mode, s.prop = "insert", props[s.si % len(props)]
            else:
                s.mode = "stage"
                self._frame_poi(s, idx, z=2.0)
            return
        if s.camera == "high":
            s.mode = "stage"
            if (BOATQUIET_VERSION and not cast and self._fid() in BOATQUIET_FILMS and st.watery
                    and self._boatquiet(s)):
                return                                  # boatquiet-1: khung cao không vai ở cửa sông
            s.cam0 = (W / 2 - s.drift * 0.03 * W, H * 0.62, 1.22)
            s.cam1 = (W / 2 + s.drift * 0.03 * W, H * 0.66, 1.26)
            return
        # wide / medium
        if s.move == "smooth_follow" or (s.fp == "action" and "thuyền" in text and not cast):
            if self.ambient.boats:
                b = max(self.ambient.boats, key=lambda bb: bb["s"])
                s.mode, s.follow = "stage", True
                s.anchor = (b, (s.t0 + s.t1) / 2, W * 0.5)
                zm = (2.2 if b["s"] < 0.8 else 1.7) if s.camera == "medium" else 1.35
                z = 1 + (zm - 1) / Stage.DEPTH["mid"]
                s.cam0 = s.cam1 = (W / 2, b["y"], z)
                return
        if s.camera == "wide":
            s.mode = "stage"
            if BOATQUIET_VERSION and not cast and self._fid() in BOATQUIET_FILMS and self._boatquiet(s):
                return                                  # boatquiet-1: toàn cảnh lời dẫn → người gác bờ / thuyền gần
            if s.fp == "space" or s.move == "slow_reframe":
                s.cam0 = (W / 2 - s.drift * 0.10 * W, H / 2, 1.0)
                s.cam1 = (W / 2 + s.drift * 0.10 * W, H / 2, 1.05)
            elif not cast and CAMVAR_VERSION:
                # khung rộng không người (cảnh lời dẫn): mỗi shot một kiểu chuyển động máy — lia ngang, đẩy vào,
                # lùi ra, nâng máy — để chuỗi dài không lặp một khung gần như cố định (21/12, báo cáo P31 S04/S09,
                # P41-S12: camera 7/10)
                d = s.drift
                k = (idx + self.seed) % 4
                if k == 0:
                    s.cam0, s.cam1 = (W / 2 - d * 0.12 * W, H / 2, 1.08), (W / 2 + d * 0.12 * W, H / 2, 1.08)
                elif k == 1:
                    s.cam0, s.cam1 = (W / 2 - d * 0.04 * W, H / 2, 1.0), (W / 2 + d * 0.16 * W, H * 0.48, 1.24)
                elif k == 2:
                    s.cam0, s.cam1 = (W / 2 - d * 0.15 * W, H * 0.47, 1.26), (W / 2, H / 2, 1.03)
                else:
                    s.cam0, s.cam1 = (W / 2 + d * 0.07 * W, H * 0.54, 1.12), (W / 2 - d * 0.07 * W, H * 0.46, 1.12)
                s.camvar = True
            else:
                cx = W / 2
                if cast:
                    cx = lerp(W / 2, sum(a.x for a in cast) / len(cast) * W, 0.5)
                s.cam0 = (cx - s.drift * 0.02 * W, H / 2, 1.03)
                s.cam1 = (cx + s.drift * 0.02 * W, H / 2, 1.06)
            return
        # medium
        if cands:
            group = [self.actors[c] for c in cands]
            s.subjects = group
            k = (idx + s.si) % 3
            if len(group) >= 2 and k:
                # thoại: xen khung đôi với khung đơn người đang nói / người nghe (shot–phản shot)
                spk = self._active_of(cands, s) or group[0]
                if k == 2 and s.dur <= 9.0:
                    # khung phản ứng ngắn của người nghe
                    spk = next((g for g in group if g is not spk), spk)
                self._frame_group(s, [spk], 2.5)
            else:
                self._frame_group(s, group, 2.2 if len(group) > 1 else 2.6)
            return
        if wants_insert and props and s.si % 2 == 1:
            s.mode, s.prop = "insert", props[(s.si // 2) % len(props)]
            return
        if cast:
            k = idx % 4
            if k == 0 or len(cast) == 1 and k == 2:
                self._frame_group(s, cast, 1.9 if len(cast) > 1 else 2.3)
            elif k == 1:
                self._frame_group(s, [cast[s.si % len(cast)]], 2.6)
            elif k == 2:
                self._frame_poi(s, idx, z=1.6)
            else:
                self._frame_group(s, [cast[(s.si + 1) % len(cast)]], 2.6)
            if "nhìn" in text and "xa" in text:
                s.look_far = True
                if len(s.subjects) == 1 and s.cam0:
                    # nhìn ra xa (quay lưng người kia): khoảng nhìn đổi phía theo hướng mặt mới
                    ax = self._actor_stage(s.subjects[0])[0]
                    s.cam0 = (2 * ax - s.cam0[0], s.cam0[1], s.cam0[2])
                    s.cam1 = (2 * ax - s.cam1[0], s.cam1[1], s.cam1[2])
            return
        self._frame_poi(s, idx, z=1.7)

    def _active_of(self, ids, s):
        best, bt = None, 0.0
        for c in self.cues:
            if c.speaker in ids:
                ov = min(c.t1, s.t1) - max(c.t0, s.t0)
                if ov > bt:
                    best, bt = self.actors.get(c.speaker), ov
        return best

    def _moat_dmax(self):
        """độ sâu đứng tối đa để chân người còn trên bờ gần, khi bối cảnh có hào/sông sát chỗ đứng (film_stage.MOAT)."""
        mo = getattr(self.stage, "moat", None)
        if not mo:
            return None
        return max(0.0, (self.stage.floor - (mo[1] + 0.012 * self.H)) / (0.05 * self.H))

    def _actor_stage(self, a):
        d = a.depth
        dm = self._moat_dmax()
        if dm is not None:
            d = min(d, dm)
        sh = getattr(self.stage, "shore", None)
        if sh is not None:      # seafloor-1: chân người trên dải bờ gần
            d = min(d, max(0.0, (self.stage.floor - (sh + 0.03 * self.H)) / (0.05 * self.H)))
        y = self.stage.floor - d * 0.05 * self.H
        h = self.char_h * (1 - 0.16 * d) * a.height
        return a.x * self.W, y, h

    # khung người theo "đường cắt": mép dưới khung không cắt ngang ống chân/đầu gối (0,74–1,04 thân),
    # mà ở ngang hông (trung cảnh) hoặc thấy trọn bàn chân (toàn thân); chừa khoảng đầu cố định.
    HEADROOM = 0.12
    CUT_BAD = (0.74, 1.04)
    CUT_MEDIUM = 0.62
    CUT_MCU = 0.46
    CUT_FULL = 1.10

    def _body(self, a):
        """(x, y_đất, y_đỉnh_đầu, cao_thân) theo px sân khấu (đỉnh đầu bỏ cán giáo/cờ, xem SpriteBank.head_top)."""
        x, y, h = self._actor_stage(a)
        top = y + self.bank.head_top(a) * h / 100.0
        return x, y, top, max(1.0, y - top)

    def _cut_z(self, body, f):
        return self.H / ((self.HEADROOM + f) * body)

    def _cut_of(self, z, body):
        return self.H / z / body - self.HEADROOM

    def _fit_cut(self, z, body):
        f = self._cut_of(z, body)
        lo, hi = self.CUT_BAD
        if lo < f < hi:
            return self._cut_z(body, self.CUT_FULL if f >= 0.86 else self.CUT_MEDIUM)
        return z

    def _frame_group(self, s, group, z):
        W, H = self.W, self.H
        bodies = [self._body(a) for a in group]
        top = min(b[2] for b in bodies)
        body = max(b[3] for b in bodies)
        if len(group) == 1 and group[0].standin and z >= 2.4:
            # người đứng thay (tài sản đang cưỡi ngựa): trung cảnh đơn dùng cận bằng tài sản để giữ mặt nhân vật
            s.mode, s.subject, s.subjects = "close", group[0], []
            return
        if len(group) == 1:
            a = group[0]
            cut = self.CUT_FULL
            if z >= 2.4:
                # trung cảnh đơn lặp lại của cùng một người: xen trung (ngang hông) với trung cận (ngang ngực)
                n = self._single_n.get(a.id, 0)
                self._single_n[a.id] = n + 1
                cut = self.CUT_MEDIUM if n % 2 == 0 else self.CUT_MCU
            zt = self._cut_z(body, cut)
            cx, z, group = self._clear_single(s, a, zt)
        else:
            xs = [b[0] for b in bodies]
            hw = max(self._half_w(a) for a in group)
            cx = (min(xs) + max(xs)) / 2
            span = max(xs) - min(xs) + 2 * hw + 0.12 * W
            z = min(z, W / span)
            z2 = self._fit_cut(z, body)
            z = z2 if z2 <= W / span * 1.02 else self._cut_z(body, self.CUT_FULL)
        z = max(1.15, z)
        cy = top - self.HEADROOM * body + H / (2 * z)
        s.mode = "stage"
        s.subjects = group
        if s.move == "lock_or_slow_push":
            s.cam0, s.cam1 = (cx, cy, z * 0.97), (cx, cy + 0.002 * H, z * 1.03)
        elif s.move in ("lock_or_slow_reframe", "slow_reframe"):
            s.cam0, s.cam1 = (cx - s.drift * 0.025 * W / z, cy, z), (cx + s.drift * 0.025 * W / z, cy, z * 1.02)
        else:
            s.cam0, s.cam1 = (cx - s.drift * 0.006 * W / z, cy, z), (cx + s.drift * 0.006 * W / z, cy, z * 1.008)

    def _clear_single(self, s, a, z):
        """khung đơn: người đứng cạnh nằm trọn trong khung hoặc ra hẳn ngoài. Trung cảnh thử chặt hơn, toàn
        thân thử rộng hơn (giữ đường cắt), bớt khoảng nhìn; không được thì 'cheat' như phim hoạt hình: không
        vẽ người bị mép khung cắt trong shot này (nhân vật nói với người ngoài khung, khoảng nhìn hướng về
        phía người đó)."""
        W = self.W
        ax = self._actor_stage(a)[0]
        others = [o for o in self.visible_actors(s.t0, s.bi) if o is not a]
        m = 0.03 * W
        body = self._body(a)[3]
        full = self._cut_of(z, body) > 0.9

        def partial(cx, zz, slack=0.0):
            out = []
            for o in others:
                sx = W / 2 + (self._actor_stage(o)[0] - cx) * zz
                hw = self._half_w(o) * zz
                inside = sx - hw >= m and sx + hw <= W - m
                outside = sx + hw <= -m - slack or sx - hw >= W + m + slack
                if not (inside or outside):
                    out.append(o.id)
            return out

        # trung cảnh chỉ chặt thêm 12 % (chặt hơn nữa thì trung = trung cận, mất nhịp đổi cỡ) rồi mới 'cheat'
        for zz in ((z, z * 0.9, z * 0.82) if full else (z, z * 1.12)):
            for lr in (0.16, 0.10, 0.04, 0.0):
                cx = ax + a.facing * lr * W / zz
                if not partial(cx, zz):
                    return cx, zz, [a]
        cx = ax + a.facing * 0.13 * W / z
        # chừa biên cho chuyển động máy trong shot
        s.hide = set(partial(cx, z, slack=0.06 * W))
        return cx, z, [a]

    def _frame_poi(self, s, idx, z):
        """khung phong cảnh không người: thuyền dân / chân trời / cò / mặt đất, bố cục 1/3."""
        W, H, st, amb = self.W, self.H, self.stage, self.ambient
        text = s.beat_text.lower()
        # castlife-1: sân cung/đền đêm (P11 T19-S03, ~30 s sân trống): mọi khung phong cảnh là khung người sinh hoạt
        if (HARBORINS_VERSION and st.preset == "sea" and not self.life and not self.scene_cast and not s.subjects
                and self._fid() in HARBOR_FILMS
                and (any(w in self.scene_text for w in HARBOR_EMPTY_WORDS)
                     or str((self.sp or {}).get("id", "")) in HARBOR_AFTER_FALL)):
            k = self._harborins_n = getattr(self, "_harborins_n", 0) + 1
            if k % 2 == 0:
                # harborins-1 (P16-S06, T25-S04/S06: 16 khung bến trống liền nhau): xen kẽ cận đồ dùng bỏ lại trên bến
                s.mode, s.prop = "insert", HARBOR_PROPS[(k // 2 - 1) % len(HARBOR_PROPS)]
                s.variant = (k // 2) % 3
                return
        castlife = bool(CASTLIFE_VERSION and not s.subjects and fix65_on(self.film, self.sp)
                        and st.preset == "palace" and getattr(amb.L, "tod", "") in ("night", "dusk"))
        if castlife:
            # xen kẽ: một khung người sinh hoạt, một khung sân vắng (giữ ý "chỗ ngồi bỏ trống", "nhìn xa")
            self._castlife_n = getattr(self, "_castlife_n2", 0)
            self._castlife_n2 = self._castlife_n + 1
            castlife = self._castlife_n % 2 == 0
        self._castlife_ok = castlife
        bank = bool(self.scene_cast and any(getattr(a, "harbor", False) for a in self.life))
        if LIFECAM_VERSION and self.life and (not self.scene_cast or castlife or bank):
            # lifecam-1: chuỗi lời dẫn dài xen khung người sinh hoạt (lia theo người đi, người đứng gác/làm việc)
            # để không lặp một bố cục phong cảnh suốt nhiều phút (báo cáo P42 BC60, P17 Ung Châu)
            n = len(self.shots_planned)
            if LIFECAM2_VERSION and not amb.boats and not amb.egrets:
                dark = (NIGHTLIFE_VERSION and getattr(amb.L, "tod", "") in ("night", "dusk")
                        and nightlife_on(self.film, self.sp)) or castlife
                ok = (n % 4 != 0 or dark) and (self._frame_life(s, "walk" if n % 4 in (0, 2) else "stand")
                                               or self._frame_life(s, "stand"))
                self._castlife_ok = False
                if ok:
                    self.shots_planned.append(s)
                    return
                self.shots_planned.append(s)
            else:
                if n % 3 == 1 and (self._frame_life(s, "walk") or self._frame_life(s, "stand")):
                    self.shots_planned.append(s)
                    return
                if n % 6 == 4 and self._frame_life(s, "stand"):
                    self.shots_planned.append(s)
                    return
                if (HARBORQUIET_VERSION and n % 2 == 1 and self._fid() in HARBORQUIET_FILMS
                        and (self._frame_life(s, "stand") or self._frame_life(s, "walk"))):
                    self.shots_planned.append(s)          # harborquiet-1: khung lẻ có người
                    return
                self.shots_planned.append(s)
        self._castlife_ok = False
        comps = []
        if amb.boats:
            comps.append("boat")
        comps.append("horizon")
        if amb.egrets:
            comps.append("egret")
        comps.append("ground")
        if "thuyền" in text and amb.boats:
            c = "boat"
        elif any(w in text for w in ("chân trời", "núi", "thành", "trời")):
            c = "horizon"
        elif "nước" in text and amb.egrets and idx % 2:
            c = "egret"
        else:
            c = comps[idx % len(comps)]
        bclose = bool(amb.boats and not self.life and boatclose_on(self.film, self.sp))
        if bclose and not self.scene_cast and c in ("horizon", "ground") and idx % 4 != 3:
            c = "boat"
        bq = bool(BOATQUIET_VERSION and amb.boats and self._fid() in BOATQUIET_FILMS)
        if bq and c in ("horizon", "ground", "egret"):
            bclose, c = True, "boat"                    # boatquiet-1: thuyền gần có người chèo thay phong cảnh trống
        if bq and c == "boat":
            bclose = True
        d = Stage.DEPTH["mid"]
        tm = (s.t0 + s.t1) / 2

        def cam_for(px, py, zm):
            zz = 1 + (zm - 1) / d
            return W / 2 + (px - W / 2) / d, H / 2 + (py - H / 2) / d, clamp(zz, 1.12, 2.7)

        s.mode = "stage"
        s.comp = c
        # cảnh không người (lời dẫn): xen cỡ rộng/chặt theo cặp shot để chuỗi dài không lặp một khung
        # bên lệch khung tách khỏi hướng trôi (trôi luân phiên theo shot, bố cục cũng luân phiên theo shot →
        # nếu dùng chung, mọi shot 'chân trời' đều lệch một phía)
        side = 1 if (idx // 2) % 2 == 0 else -1
        tight = not self.scene_cast and (idx // 4) % 2 == 1
        if c == "boat":
            b = amb.boats[idx % len(amb.boats)]
            if bclose:
                big = sorted(amb.boats, key=lambda q: -q["s"])
                b = big[1] if len(big) > 1 and idx % 3 == 2 and not bq else big[0]
            dirn = 1 if b["v"] > 0 else -1
            xm = W * (0.5 + 0.12 * s.drift)
            s.anchor = (b, tm, xm)
            zm = 1.55 if b["s"] < 0.8 else 1.3
            if bclose:
                zm = 1 + (clamp(2.6 / max(b["s"], 0.4) ** 0.5, 2.0, 2.7) - 1) * d
            p0 = cam_for(xm + dirn * 0.04 * W, b["y"] - 0.05 * H, zm)
            s.cam0, s.cam1 = p0, (p0[0] + dirn * 0.02 * W, p0[1], p0[2] * 1.03)
        elif c == "horizon":
            zm = 1.5 if tight else 1.22
            hz = amb.hz
            py = hz + (0.5 - 0.36) * H / zm
            px = W * (0.5 - 0.16 * side)
            p0 = cam_for(px, py, zm)
            s.cam0, s.cam1 = p0, (p0[0] + s.drift * 0.05 * W, p0[1], p0[2] * 1.02)
        elif c == "egret":
            e = amb.egrets[idx % len(amb.egrets)]
            zm = 1.9
            p0 = cam_for(e["x"] + e["face"] * 0.07 * W, e["y"] - 0.06 * H, zm)
            s.cam0, s.cam1 = p0, (p0[0], p0[1], p0[2] * 1.05)
        else:
            cx = W * (0.5 + 0.12 * side)
            zg = 1.7 if tight else 1.35
            s.cam0 = (cx, H * 0.60, zg)
            s.cam1 = (cx - s.drift * 0.03 * W, H * 0.61, zg * 1.05)
        if CAMVAR_VERSION:
            # cùng một kiểu khung lặp lại trong cảnh (thuyền, chân trời, cò, mặt đất): mỗi lần lặp đổi cỡ khung,
            # lệch bên và kiểu chuyển động (lia / đẩy vào) — trước đây tọa độ giống hệt nhau mỗi lần (báo cáo P31)
            uses = self.__dict__.setdefault("_poi_uses", {})
            n = uses.get(c, 0)
            uses[c] = n + 1
            zf = (1.0, 1.22, 0.86)[n % 3]
            if bq and c == "boat":
                zf = max(zf, 1.0)                       # boatquiet-1: không lùi máy làm thuyền nhỏ lại
            sx = (0.0, 0.06, -0.06)[n % 3] * W
            (x0, y0, z0), (x1, y1, z1) = s.cam0, s.cam1
            z0 = clamp(z0 * zf, 1.12, 2.7)
            if n % 2 == 0:      # lia ngang theo hướng trôi
                s.cam0, s.cam1 = (x0 + sx, y0, z0), (x0 + sx + s.drift * 0.08 * W / z0, y1, z0 * 1.03)
            else:               # đẩy vào chậm
                s.cam0, s.cam1 = (x0 + sx, y0, z0), (x1 + sx, y1, clamp(z0 * 1.14, 1.12, 2.8))
            s.camvar = True

    # ------------------------------------------------ camera theo thời gian
    def cam_at(self, s, t):
        W, H = self.W, self.H
        u = (t - s.t0) / s.dur
        e = _ease(u) if s.move != "lock" else 0.0
        if s.move in ("lock_or_reframe",) and not s.follow:
            e = 0.5 * u
        if getattr(s, "camvar", False):
            e = _ease(u) if s.move != "lock" else 0.4 * u     # "lock" ở cảnh không người: trôi rất chậm
        wa = getattr(s, "walk", None)
        if wa is not None:
            # lia theo người đi lại: người ở 1/3 khung, chừa khoảng phía trước theo hướng đi
            z = s.cam0[2] * (1 + 0.025 * u)
            lead = (1 if wa.vx > 0 else -1) * 0.15 * W / z
            return self.stage.clamp_cam(self._walk_x(wa, t) * W + lead, s.cam0[1], z)
        if s.follow and self.ambient.boats:
            b = s.anchor[0] if s.anchor else self.ambient.boats[0]
            bx, by = self.ambient.boat_pos(b, t)
            d = Stage.DEPTH["mid"]
            z = s.cam0[2] * (1 + 0.03 * u)
            # dẫn trước thuyền một chút theo hướng đi
            lead = (1 if b["v"] > 0 else -1) * 0.08 * W / z
            cx = W / 2 + (bx + lead - W / 2) / d
            cy = H / 2 + (by - 0.03 * H - H / 2) / d + getattr(s, "ylift", 0.0)   # ylift: boatmix-1
            return self.stage.clamp_cam(cx, cy, z)
        cx = lerp(s.cam0[0], s.cam1[0], e)
        cy = lerp(s.cam0[1], s.cam1[1], e)
        z = lerp(s.cam0[2], s.cam1[2], e)
        # đối thoại: dịch nhẹ về người đang nói (reframe), làm mượt 1 s
        if len(s.subjects) >= 2 and s.move in ("lock_or_reframe", "lock_or_slow_push"):
            off = 0.0
            for c in self.cues:
                if c.speaker in [a.id for a in s.subjects] and c.t0 < s.t1 and c.t1 > s.t0:
                    a = self.actors[c.speaker]
                    dx = (a.x * W - cx) * 0.18
                    off += dx * (smooth(clamp((t - c.t0 + 0.3) / 1.2, 0, 1)) - smooth(clamp((t - c.t1 - 0.6) / 1.2, 0, 1)))
            cx += off
        return self.stage.clamp_cam(cx, cy, z)

    def shot_at(self, t):
        for s in self.shots:
            if s.t0 <= t < s.t1:
                return s
        return self.shots[-1] if t >= self.shots[-1].t1 else self.shots[0]

    # ------------------------------------------------ diễn xuất từng khung
    def perf(self, a, t, others, glance=True, look_far=False):
        """(anim, ph, expr, mouth, lean_deg, breath, facing)"""
        if getattr(a, "life", None) == "walk":
            ph = round(((t * 0.9 + a.phase) % 1.0) * 16) / 16 % 1.0
            return "walk", ph, "neutral", "X", 0.0, 1.0, (1 if a.vx > 0 else -1)
        cue = a.cue_at(t)
        mouth = cue.mouth(t) if cue else "X"
        expr = "neutral"
        energy = 0.0
        if cue:
            expr = cue.expr
            energy = cue.energy(t)
        else:
            # người nghe: biểu cảm theo câu của người đang nói (dịu hơn)
            for o in others:
                oc = o.cue_at(t)
                if oc and oc.expr in ("sad", "smile", "fear"):
                    expr = oc.expr if oc.expr != "fear" else "sad"
                    break
        if a.group and cue:
            expr = "shout"
        facing = a.facing
        speaker_now = [o for o in others if o.speaking(t)]
        if speaker_now and not a.speaking(t):
            sp = speaker_now[0]
            facing = 1 if sp.x > a.x else -1
        elif look_far and not a.speaking(t) and not a.group:
            facing = -facing
        elif glance and not a.speaking(t) and not a.group:
            # lời dẫn kể (không ai nói): thỉnh thoảng quay nhìn ra xa
            per = 13.0 + 5.0 * a.phase
            u = ((t + a.phase * 17.0) % per) / per
            if 0.55 < u < 0.80:
                facing = -facing
        breath = 1.0 + 0.008 * math.sin(math.tau * (t / 3.7 + a.phase))
        sway = 0.45 * math.sin(math.tau * (t / 6.1 + a.phase * 2))
        lean = sway
        if cue:
            # nhấn theo âm tiết: nghiêng về phía người nghe, gật ở dấu câu
            lean += facing * (0.6 + 1.0 * energy)
            for bt in cue.beats:
                dt = t - bt
                if -0.1 < dt < 0.5:
                    lean += 1.6 * math.sin(math.pi * clamp((dt + 0.1) / 0.6, 0, 1))
        else:
            # người nghe gật nhẹ sau câu của người nói
            for o in speaker_now:
                oc = o.cue_at(t)
                if oc:
                    for bt in oc.beats:
                        dt = t - bt - 0.25
                        if 0 < dt < 0.6:
                            lean += 1.1 * math.sin(math.pi * dt / 0.6)
        return "idle", 0.0, expr, mouth, lean, breath, facing

    # ------------------------------------------------ vẽ
    def _draw_opts(self, a):
        """trong nhà / cảnh đời thường: xin tài sản bản cất vũ khí (draw(..., armed=False)) nếu tài sản có vũ khí
        (SpriteBank chỉ gửi khi hàm draw của tài sản nhận tham số đó)."""
        if (self.stage.interior or self.domestic) and a.armed_asset:
            return {"armed": False}
        return None

    def draw_actor_full(self, ctx, a, cam, t, others, glance=True, look_far=False):
        st = self.stage
        x, y, h = self._actor_stage(a)
        sx, sy, z = st.project(cam, x, y, 1.0)
        k = h / (100.0 * a.height) * a.height * z / 1.0
        k = (h / 100.0) * z
        if sx < -0.6 * self.W or sx > 1.6 * self.W:
            return
        anim, ph, expr, mouth, lean, breath, facing = self.perf(a, t, others, glance, look_far)
        spr, ox, oy, kr = self.bank.get(a, "full", anim, ph, expr, mouth, k, facing < 0, self._draw_opts(a))
        dk = k / kr
        # bóng tiếp đất
        L = self.light
        ctx.save()
        ctx.translate(sx - L.side * 0.08 * h * z, sy)
        ctx.scale(1.0, 0.16)
        g = cairo.RadialGradient(0, 0, 0, 0, 0, 0.22 * h * z)
        g.add_color_stop_rgba(0, 0.03, 0.02, 0.04, 0.42 * (1 - 0.5 * L.overcast))
        g.add_color_stop_rgba(1, 0.03, 0.02, 0.04, 0.0)
        ctx.arc(0, 0, 0.22 * h * z, 0, math.tau); ctx.set_source(g); ctx.fill()
        ctx.restore()
        ctx.save()
        ctx.translate(sx, sy)
        ctx.rotate(math.radians(lean))
        ctx.scale(dk * (2.0 - breath) ** 0.3, dk * breath)
        ctx.set_source_surface(spr, -ox, -oy)
        ctx.get_source().set_filter(cairo.FILTER_BILINEAR)
        ctx.paint()
        ctx.restore()

    def draw_stage(self, ctx, s, t, cam, out_scale=1.0, with_actors=True):
        st = self.stage
        names = st.layers
        order = [n for n in ("sky", "far", "mid", "near") if n in names]
        nonear = "near" in order and _boatmix_nonear(self, s)
        if nonear:
            order.remove("near")
        for n in order:
            st.draw_layers(ctx, cam, t, [n], out_scale)
            if n == "mid" and self._wg_spec():
                self._wallguard_paint(ctx, cam, t, out_scale)
            if out_scale == 1.0:
                if n == "sky":
                    self.ambient.draw_sky(ctx, cam, t)
                elif n == "far":
                    self.ambient.draw_far(ctx, cam, t)
                    self._haze(ctx, cam, Stage.DEPTH["far"], 0.75)
                elif n == "mid":
                    self.ambient.draw_mid(ctx, cam, t)
                    self._haze(ctx, cam, Stage.DEPTH["mid"], 0.22)
            if n == "mid" and nonear:
                self._bank_fill(ctx, cam, out_scale)
        if getattr(st, "shore", None) is not None:
            self._draw_shore(ctx, cam, out_scale)
        if with_actors:
            # người bị "cheat" ra ngoài khung vẫn tính cho hướng nhìn/nghe, chỉ không vẽ
            life = self.life if (self.life and (not self.stage.interior or self.stage.preset in ("palace", "temple"))) else []
            for a in life:
                self._life_at(a, t)
            allacts = sorted(self.visible_actors(t, s.bi) + self.troop + life, key=lambda a: -a.depth)
            ids = {a.id for a in allacts}
            talk = any(c.speaker in ids and c.t1 > s.t0 and c.t0 < s.t1 for c in self.cues)
            solo = s.subjects[0] if len(s.subjects) == 1 else None
            glow = out_scale == 1.0 and self._glow_on()
            for a in allacts:
                if a.id in s.hide:
                    continue
                if solo is not None and (a in self.troop or a in life) and abs(a.x - solo.x) * self.W < \
                        0.9 * (self._half_w(a) + self._half_w(solo)):
                    continue
                if glow:
                    self._night_glow(ctx, a, cam)
                self.draw_actor_full(ctx, a, cam, t, [o for o in allacts if o is not a],
                                     glance=not talk and len(s.subjects) != 1, look_far=s.look_far)

    def _fid(self):
        return (self.film or {}).get("id") or str((self.sp or {}).get("id", "")).split("-")[0]

    def _wg_spec(self):
        """wallguard-1: thông số mặt thành của bối cảnh nếu luật bật cho cảnh này, ngược lại None."""
        if "_wg" not in self.__dict__:
            st = self.stage
            ok = (WALLGUARD_VERSION and self._fid() in WALLGUARD_FILMS and self.scene_sid in WALLGUARD_SETS
                  and not st.interior and "mid" in st.layers)
            self._wg = WALLGUARD_SETS[self.scene_sid] if ok else None
        return self._wg

    def _wg_phase(self):
        if not self._wg_spec():
            return None
        sid = str((self.sp or {}).get("id", ""))
        if sid in WALLGUARD_PRESIEGE:
            return "pre"
        return "fallen" if sid in WALLGUARD_FALLEN else "siege"

    def _wg_actors(self):
        """(diễn viên, x sân khấu) của hàng lính trên mặt thành, rải đều ngoài các khoảng có tháp."""
        if "_wg_cast" not in self.__dict__:
            spec, st = self._wg_spec(), self.stage
            kit = "K14" if self._wg_phase() == "fallen" else "K13"
            rnd = random.Random(self.seed * 17 + 3)
            units = ("spear", "spear", "archer", "spear", "sword_shield", "archer")
            out, u, i = [], 0.03 + 0.03 * rnd.random(), 0
            while u < 0.975:
                if not any(a - 0.012 <= u <= b + 0.012 for a, b in spec["towers"]):
                    unit = units[i % len(units)]
                    a = Actor(f"WALL{i}", kit_id=kit, group=True, order=300 + i, unit=unit,
                              warnings=self.warn, asset_id="QC01", name="")
                    a.base_opts = {"unit": unit, "variant": (i + self.seed) % 6}
                    a.facing = 1 if rnd.random() < 0.5 else -1
                    a.wg_ph = rnd.random()
                    a.wg_h = WALLGUARD_H * rnd.uniform(0.94, 1.04)
                    out.append((a, u * st.SW - st.m))
                    i += 1
                u += rnd.uniform(0.036, 0.058)
            self._wg_cast = out
        return self._wg_cast

    def _wallguard_overlay(self, R):
        """lớp người trên mặt thành cùng khổ lớp giữa ở tỉ lệ R; phần nằm sau lỗ châu mai/tháp bị xóa theo độ phủ của
        lớp giữa phía trên đường chân lỗ châu mai."""
        cache = self.__dict__.setdefault("_wg_ov", {})
        if R in cache:
            return cache[R]
        st, spec = self.stage, self._wg_spec()
        base = st.render_layer("mid", 0.0, R)
        w, h = base.get_width(), base.get_height()
        ov = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
        c = cairo.Context(ov)
        Y = spec["walk"] * st.H
        for a, X in self._wg_actors():
            kl = R * a.wg_h * st.H / 100.0
            spr, ox, oy, kr = self.bank.get(a, "full", "idle", a.wg_ph, "neutral", "X", kl, a.facing < 0)
            dk = kl / kr
            c.save()
            c.translate(R * (X + st.m), R * Y)
            c.scale(dk, dk)
            c.set_source_surface(spr, -ox, -oy)
            c.get_source().set_filter(cairo.FILTER_BILINEAR)
            c.paint()
            c.restore()
        c.save()
        c.rectangle(0, 0, w, R * Y - 0.5 * R)
        c.clip()
        c.set_operator(cairo.OPERATOR_DEST_OUT)
        c.set_source_surface(base, 0, 0)
        c.paint()
        c.restore()
        ov.flush()
        cache[R] = ov
        return ov

    def _wallguard_paint(self, ctx, cam, t, out_scale=1.0):
        st = self.stage
        lcx, lcy, zd = st.plane(cam, Stage.DEPTH["mid"])
        _, R = st.layer("mid", t, zd * out_scale)
        ov = self._wallguard_overlay(R)
        k = R / (zd * out_scale)
        pat = cairo.SurfacePattern(ov)
        pat.set_filter(cairo.FILTER_BILINEAR)
        pat.set_matrix(cairo.Matrix(xx=k, yy=k, x0=R * (lcx + st.m - st.W / (2 * zd)), y0=R * (lcy - st.H / (2 * zd))))
        ctx.set_source(pat)
        ctx.paint()

    def _glow_on(self):
        return bool(NIGHTGLOW_VERSION and self._fid() in NIGHTGLOW_FILMS and not self.stage.interior
                    and getattr(self.light, "tod", "") == "night")

    def _night_glow(self, ctx, a, cam):
        """nightglow-1: quầng sáng ấm, mờ sau lưng người (như đuốc/ánh trăng hắt) để áo lam/tím không chìm vào nền
        đêm cùng tông; vẽ trước người, chỉnh màu của khung áp sau."""
        x, y, h = self._actor_stage(a)
        sx, sy, z = self.stage.project(cam, x, y, 1.0)
        hh = h * z
        if hh <= 4 or sx + hh < 0 or sx - hh > self.W:
            return
        ctx.save()
        ctx.translate(sx, sy - 0.52 * hh)
        ctx.scale(0.62 * hh, 0.78 * hh)
        g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
        g.add_color_stop_rgba(0.0, 1.0, 0.84, 0.58, 0.30)
        g.add_color_stop_rgba(0.55, 1.0, 0.80, 0.52, 0.14)
        g.add_color_stop_rgba(1.0, 1.0, 0.78, 0.50, 0.0)
        ctx.set_operator(cairo.OPERATOR_SCREEN)
        ctx.set_source(g)
        ctx.arc(0, 0, 1, 0, 2 * math.pi)
        ctx.fill()
        ctx.restore()

    def _draw_shore(self, ctx, cam, out_scale=1.0):
        """seafloor-1: bờ đá gần (lớp gần, cùng thị sai lớp near) dưới chân người ở bối cảnh biển không vẽ bờ:
        mép trên lởm chởm theo x sân khấu (đi theo máy), đá, viền bọt sóng; màu theo chỉnh màu của khung."""
        st = self.stage
        W, H = self.W, self.H
        lcx, lcy, zd = st.plane(cam, 1.0)
        ytop = st.project(cam, 0.0, st.shore, 1.0)[1]
        if ytop >= H:
            return
        k = out_scale
        x0 = lcx - (W / 2) / zd - 60.0
        x1 = lcx + (W / 2) / zd + 60.0
        step = 0.045 * H
        i0, i1 = int(math.floor(x0 / step)), int(math.ceil(x1 / step))

        def jag(i):
            return ((math.sin(i * 12.9898) * 43758.5453) % 1.0)

        pts = []
        for i in range(i0, i1 + 1):
            xs = i * step
            ys = st.shore - (0.004 + 0.016 * jag(i)) * H
            sx, sy, _ = st.project(cam, xs, ys, 1.0)
            pts.append((sx, sy))
        ctx.save()
        ctx.scale(k, k)
        # bọt sóng vỗ mép bờ
        ctx.set_line_width(max(1.5, 0.006 * H * zd))
        ctx.set_source_rgba(0.93, 0.96, 0.97, 0.55)
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(p[0], p[1] - 0.004 * H * zd)
        ctx.stroke()
        # thân bờ: đá cát sáng ở mép, sẫm dần xuống đáy khung
        ctx.move_to(pts[0][0], H + 2)
        for p in pts:
            ctx.line_to(*p)
        ctx.line_to(pts[-1][0], H + 2)
        ctx.close_path()
        g = cairo.LinearGradient(0, ytop, 0, H)
        g.add_color_stop_rgb(0, 0.64, 0.58, 0.47)
        g.add_color_stop_rgb(0.35, 0.53, 0.47, 0.38)
        g.add_color_stop_rgb(1, 0.33, 0.29, 0.24)
        ctx.set_source(g)
        ctx.fill_preserve()
        ctx.set_source_rgb(0.10, 0.07, 0.05)
        ctx.set_line_width(max(1.0, 0.0035 * H * zd))
        ctx.stroke()
        # đá rải trên bờ (theo x sân khấu)
        for i in range(i0, i1 + 1):
            u = jag(i * 7 + 3)
            if u < 0.55:
                continue
            xs = (i + jag(i * 3 + 1)) * step
            ys = st.shore + (0.02 + 0.08 * jag(i * 5 + 2)) * H
            sx, sy, _ = st.project(cam, xs, ys, 1.0)
            rw, rh = (0.022 + 0.03 * u) * H * zd, (0.012 + 0.016 * u) * H * zd
            ctx.save()
            ctx.translate(sx, sy)
            ctx.scale(rw, rh)
            ctx.arc(0, 0, 1.0, math.pi, 2 * math.pi)
            ctx.close_path()
            ctx.restore()
            ctx.set_source_rgb(0.46, 0.45, 0.43)
            ctx.fill_preserve()
            ctx.set_source_rgb(0.10, 0.07, 0.05)
            ctx.set_line_width(max(1.0, 0.0025 * H * zd))
            ctx.stroke()
        ctx.restore()

    def _bank_fill(self, ctx, cam, out_scale=1.0):
        """boatmix-1: bỏ lớp tiền cảnh mà đáy khung vượt quá phần lớp giữa phủ kín → kéo dài dải bờ cuối lớp giữa
        (cùng màu, tối dần về mép dưới) thay cho dải nền sáng bị hở."""
        st = self.stage
        yb, rgb = st.solid_bottom("mid"), st.bottom_rgb("mid")
        if yb is None or rgb is None:
            return
        y = st.project(cam, self.W / 2, yb - 8.0, Stage.DEPTH["mid"])[1]     # phủ cả viền cuối lớp
        H = self.H
        if y >= H:
            return
        k = out_scale
        g = cairo.LinearGradient(0, y * k, 0, H * k)
        g.add_color_stop_rgb(0, *rgb)
        g.add_color_stop_rgb(1, *mix(rgb, (0.03, 0.02, 0.02), 0.25))
        ctx.save()
        ctx.rectangle(0, y * k, self.W * k, (H - y) * k + 1)
        ctx.set_source(g)
        ctx.fill()
        ctx.restore()

    def _haze(self, ctx, cam, d, k):
        """phối cảnh không khí: phủ sương nhạt quanh đường chân trời lên các lớp xa."""
        if self.stage.interior:
            return
        L, H, W = self.light, self.H, self.W
        a = (0.07 + 0.18 * L.overcast + (0.07 if L.mist else 0.0)) * k
        if a < 0.01:
            return
        hz = self.ambient.hz
        y = self.stage.project(cam, 0, hz, d)[1]
        zd = self.stage.plane(cam, d)[2]
        col = {"night": (0.10, 0.14, 0.26), "dusk": mix(L.key, (0.75, 0.62, 0.66), 0.5)}.get(L.tod, mix(L.key, (0.84, 0.88, 0.93), 0.65))
        g = cairo.LinearGradient(0, y - 0.45 * H * zd, 0, y + 0.18 * H * zd)
        g.add_color_stop_rgba(0, *col, a * 0.25)
        g.add_color_stop_rgba(0.72, *col, a)
        g.add_color_stop_rgba(1, *col, 0.0)
        ctx.rectangle(0, 0, W, H)
        ctx.set_source(g)
        ctx.fill()

    def _dof_backdrop(self, ctx, s, t, cam):
        """nền mờ (độ sâu trường ảnh nông) cho cận: dựng 1/3 rồi phóng lên."""
        W, H = self.W, self.H
        sc = 1.0 / 3.0
        w, h = int(W * sc) + 1, int(H * sc) + 1
        if self._dof is None or self._dof.get_width() != w:
            self._dof = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
        c = cairo.Context(self._dof)
        c.set_operator(cairo.OPERATOR_CLEAR); c.paint(); c.set_operator(cairo.OPERATOR_OVER)
        # draw_layers đã tự quy đổi điểm ảnh của mặt nhỏ qua out_scale (không scale ngữ cảnh lần nữa)
        self.stage.draw_layers(c, cam, t, [n for n in ("sky", "far", "mid", "near") if n in self.stage.layers], sc)
        self._dof.flush()
        _box_blur(self._dof, 1)
        ctx.save()
        ctx.scale(1 / sc, 1 / sc)
        ctx.set_source_surface(self._dof, 0, 0)
        ctx.get_source().set_filter(cairo.FILTER_BILINEAR)
        ctx.paint()
        ctx.restore()
        # mờ thêm bằng lớp không khí
        ctx.set_source_rgba(*mix(self.light.amb, (0.85, 0.87, 0.9), 0.5), 0.10)
        ctx.paint()

    def draw_close(self, ctx, s, t):
        W, H = self.W, self.H
        a = s.subject
        x, y, h = self._actor_stage(a)
        u = (t - s.t0) / s.dur
        push = 1.0 + (0.06 * _ease(u) if s.move in ("lock_or_slow_push", "lock_or_slow_reframe") else 0.015 * u)
        # nền cận: máy rộng hơn (≤1,55×) để lau/sông/trời còn nhận ra được, chỉ mờ nhẹ
        bcam = self.stage.clamp_cam(x + a.facing * 0.10 * W, y - h * 0.80, 1.55 * push)
        self._dof_backdrop(ctx, s, t, bcam)
        others = [o for o in self.visible_actors(t, s.bi) if o is not a]
        anim, ph, expr, mouth, lean, breath, _ = self.perf(a, t, others)
        facing = a.facing            # cận: giữ hướng nhìn cố định suốt shot (không lật giữa chừng)
        x0, y0, x1, y1 = self.bank.extents(a, "bust")
        # cỡ theo đầu (không theo hộp bao: mũ miện/giáo cao không làm đầu tụt xuống đáy khung): tầm mắt
        # ở 0,38H, khoảng 170 đơn vị tài sản = chiều cao khung, thân phủ kín mép dưới
        eye = self.bank.bust_eye(a)
        k = max(H / 170.0, 0.66 * H / max(20.0, y1 - eye)) * push
        # tượng bán thân ngắn (dưới vai đã hết hình) → phóng lớn để phủ đáy khung có thể cắt đỉnh đầu:
        # hạ tầm mắt (tối đa 0,48H) cho trọn đầu tóc (bỏ qua mũ/lông cao quá 58 đơn vị trên mắt)
        # tài sản có nón/mũ cao khai META["bust_room"] (đơn vị trên tầm mắt) để giữ trọn chóp nón trong khung
        cap = float(((getattr(a.mod, "META", None) or {}) if a.mod else {}).get("bust_room", 58.0))
        room = min(eye - y0, cap)
        ey = max(0.38 * H, 0.02 * H + room * k)
        if ey > 0.48 * H:
            k *= 0.46 * H / (room * k)
            ey = 0.48 * H
        # thân phải phủ kín đáy khung (pilot P13 v2: tượng bán thân ngắn lơ lửng, lộ mép dưới thân):
        # chấp nhận cắt đỉnh mũ/nón hơn là để thân trôi giữa khung
        ink_bottom = y1 - 0.06 / 1.12 * max(x1 - x0, y1 - y0)     # extents có đệm 6% → mép mực thật
        if ey + (ink_bottom - eye) * k < 1.04 * H:
            k = (1.04 * H - ey) / max(20.0, ink_bottom - eye)
        spr, ox, oy, kr = self.bank.get(a, "bust", "idle", 0.0, expr, mouth, k, facing < 0, self._draw_opts(a))
        dk = k / kr
        sx = W * (0.40 if facing > 0 else 0.60) + (W * 0.010 * math.sin(t * 0.23 + a.phase * 5))
        sy = ey - eye * k + H * 0.006 * math.sin(t * 0.31 + a.phase * 3)
        hb = 0.0
        ctx.save()
        ctx.translate(sx, sy + hb)
        ctx.rotate(math.radians(lean * 0.8))
        ctx.scale(dk, dk * breath)
        ctx.set_source_surface(spr, -ox, -oy)
        ctx.get_source().set_filter(cairo.FILTER_BILINEAR)
        ctx.paint()
        ctx.restore()

    def draw_insert(self, ctx, s, t):
        W, H = self.W, self.H
        u = (t - s.t0) / s.dur
        st = self.stage
        bx = W * (0.5 + 0.2 * s.drift)
        by = st.water[0] if st.water else H * 0.6
        bcam = st.clamp_cam(bx, by, 1.7)
        self._dof_backdrop(ctx, s, t, bcam)
        ctx.set_source_rgba(0.02, 0.02, 0.04, 0.12); ctx.paint()
        if s.prop not in ("water", "stakes", "reeds"):
            self._insert_surface(ctx, s.drift, s.prop)
        # biến thể: 0 = toàn đạo cụ đẩy chậm; 1 = cận hơn, lệch phía kia, trượt ngang
        if s.variant == 1:
            sc = 1.32 + 0.04 * _ease(u)
            cx = W * (0.5 + 0.10 * s.drift) - s.drift * W * 0.03 * u
            cy = H * 0.66
        else:
            sc = 1.0 + 0.05 * _ease(u)
            cx = W * (0.5 - 0.04 * s.drift) + s.drift * W * 0.02 * u
            cy = H * 0.60
        if s.prop in ("water", "stakes", "reeds"):
            cy = H * 0.58
        draw_prop(ctx, s.prop, W, H, t, self.light, cx=cx, cy=cy, scale=sc, stage=st,
                  text=getattr(s, "doctext", None) or s.beat_text, u=u)

    def _insert_surface(self, ctx, drift, prop=None):
        """mặt phẳng đặt đạo cụ: sàn gỗ (nội cảnh), chiếu cói (giấy tờ ngoài trời), bờ đất ẩm (sông), đất nện."""
        W, H, L, st = self.W, self.H, self.light, self.stage
        y0 = H * 0.44
        mat = paper_on_mat(prop, st.interior)
        if mat:
            # 21/12, báo cáo P24-S07: bức thư/sổ nằm trên đất giữa đồng trống trông như rơi vãi
            base = (0.70, 0.60, 0.40)
        elif st.interior:
            base = (0.40, 0.25, 0.14)
        elif st.water:
            base = (0.40, 0.33, 0.24)
        else:
            base = (0.46, 0.38, 0.27)
        lit = mix(base, L.key, 0.30)
        dark = mix(base, (0.03, 0.02, 0.03), 0.45)
        g = cairo.LinearGradient(0 if L.side < 0 else W, 0, W if L.side < 0 else 0, 0)
        g.add_color_stop_rgb(0, *lit); g.add_color_stop_rgb(1, *dark)
        ctx.save()
        ctx.push_group()
        ctx.rectangle(0, y0, W, H - y0)
        ctx.set_source(g)
        ctx.fill()
        # vân ván gỗ / sợi cói / vệt đất theo phối cảnh
        rng = random.Random(77)
        vx = W * (0.5 + 0.1 * drift)
        if mat:
            # sợi cói ngang dày dần về phía máy + viền chiếu nhuộm đỏ sẫm ở mép xa
            k = 0
            y = y0 + H * 0.01
            while y < H:
                ctx.move_to(0, y)
                ctx.line_to(W, y)
                ctx.set_line_width(H * 0.0016 * (1 + 2.5 * (y - y0) / (H - y0)))
                ctx.set_source_rgba(0.30, 0.20, 0.08, 0.22 if k % 2 else 0.12)
                ctx.stroke()
                y += H * (0.006 + 0.03 * ((y - y0) / (H - y0)) ** 1.3)
                k += 1
            ctx.rectangle(0, y0 + H * 0.02, W, H * 0.025)
            ctx.set_source_rgba(0.45, 0.12, 0.08, 0.55)
            ctx.fill()
        n = 0 if mat else (14 if st.interior else 22)
        for i in range(n):
            xb = (i + 0.5) / n * W * 1.8 - 0.4 * W
            ctx.move_to(vx + (xb - vx) * 0.25, y0)
            ctx.line_to(xb, H)
            ctx.set_line_width(H * (0.003 if st.interior else 0.0015) * (0.6 + rng.random()))
            ctx.set_source_rgba(0.05, 0.03, 0.02, 0.28 if st.interior else 0.10)
            ctx.stroke()
        # mép xa mờ hòa vào nền
        g = cairo.LinearGradient(0, y0 - H * 0.02, 0, y0 + H * 0.10)
        fog = mix(L.amb, (0.85, 0.86, 0.88), 0.4)
        g.add_color_stop_rgba(0, *fog, 0.0)
        g.add_color_stop_rgba(0.25, *fog, 0.35)
        g.add_color_stop_rgba(1, *fog, 0.0)
        ctx.rectangle(0, y0 - H * 0.02, W, H * 0.12)
        ctx.set_source(g)
        ctx.fill()
        # tối dần về phía máy
        g = cairo.LinearGradient(0, H * 0.75, 0, H)
        g.add_color_stop_rgba(0, 0, 0, 0, 0.0)
        g.add_color_stop_rgba(1, 0.02, 0.01, 0.02, 0.35)
        ctx.rectangle(0, H * 0.75, W, H * 0.25)
        ctx.set_source(g)
        ctx.fill()
        ctx.pop_group_to_source()
        m = cairo.LinearGradient(0, y0, 0, y0 + H * 0.09)
        m.add_color_stop_rgba(0, 0, 0, 0, 0.0)
        m.add_color_stop_rgba(1, 0, 0, 0, 1.0)
        ctx.mask(m)
        ctx.restore()

    def frame(self, t, surf=None):
        W, H = self.W, self.H
        if surf is None:
            surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        ctx = cairo.Context(surf)
        s = self.shot_at(t)
        if s.id not in self.shots_rendered:
            self.shots_rendered.append(s.id)
        self._draw_shot(ctx, s, t)
        # hòa tan khi shot được đánh dấu dissolve_candidate
        if s.cut_in == "dissolve_candidate" and t - s.t0 < 0.6:
            i = self.shots.index(s)
            if i > 0:
                prev = self.shots[i - 1]
                tmp = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
                self._draw_shot(cairo.Context(tmp), prev, t)
                ctx.set_source_surface(tmp, 0, 0)
                ctx.paint_with_alpha(1.0 - smooth((t - s.t0) / 0.6))
        self._draw_text(ctx, s, t)
        surf.flush()
        return surf

    def _draw_shot(self, ctx, s, t):
        self._use(s.stage_key or self.main_key)
        self.ambient.anchor = s.anchor
        # cò ở mặt phẳng giữa dễ trông như đứng cạnh chân nhân vật khi cận người → ẩn trong shot người
        self.ambient.show_egrets = not s.subjects and not s.follow   # máy bám thuyền: cò dễ bị mép dưới cắt
        if s.mode == "close" and s.subject is not None:
            self.draw_close(ctx, s, t)
        elif s.mode == "insert":
            self.draw_insert(ctx, s, t)
        elif s.mode == "map":
            self.draw_map(ctx, s, t)
            return
        else:
            cam = self.cam_at(s, t)
            self.draw_stage(ctx, s, t, cam)
            self.ambient.draw_front(ctx, cam, t)
        self.grade.apply(ctx, t, 1.0, clouds=s.mode != "insert")

    def _head_boxes(self, s, t):
        """khung đầu (x0, y0, x1, y1, px) của người đứng trong khung sân khấu ở thời điểm t (ostside-1)."""
        if s.mode != "stage" or s.cam0 is None:
            return []
        self._use(s.stage_key or self.main_key)
        keep = self.ambient.anchor
        self.ambient.anchor = s.anchor          # như _draw_shot: máy bám thuyền theo thuyền neo của shot
        cam = self.cam_at(s, t)
        self.ambient.anchor = keep
        out = []
        for a in self.visible_actors(t, s.bi):
            if a.id in s.hide:
                continue
            x, y, h = self._actor_stage(a)
            sx, sy, z = self.stage.project(cam, x, y, 1.0)
            hh = h * z
            if sx + 0.2 * hh < 0 or sx - 0.2 * hh > self.W:
                continue
            out.append((sx - 0.15 * hh, sy - 1.08 * hh, sx + 0.15 * hh, sy - 0.74 * hh))
        self._use(self.main_key)
        return out

    def _ost_side(self, i):
        """góc đặt bảng chữ OST thứ i: "right" khi góc trái đè đầu người nhiều hơn góc phải (quyết một lần cho
        cả lần hiện để bảng không nhảy góc giữa chừng)."""
        memo = self.__dict__.setdefault("_ost_sides", {})
        if i in memo:
            return memo[i]
        side = "left"
        fid = (self.film or {}).get("id") or str((self.sp or {}).get("id", "")).split("-")[0]
        if OSTSIDE_VERSION and fid in OSTSIDE_FILMS:
            o0, odur, kind, lines = self.ost_windows[i]
            m = cairo.Context(cairo.ImageSurface(cairo.FORMAT_ARGB32, 4, 4))
            rl, rr = (hud.ost_rect(m, self.W, self.H, kind, lines, sd) for sd in ("left", "right"))

            def cover(rc, b):
                x0, y0 = max(rc[0], b[0]), max(rc[1], b[1])
                x1, y1 = min(rc[0] + rc[2], b[2]), min(rc[1] + rc[3], b[3])
                return max(0.0, x1 - x0) * max(0.0, y1 - y0) / max(1.0, (b[2] - b[0]) * (b[3] - b[1]))

            sl = sr = 0.0
            n = max(2, int(odur / 0.25))
            for k in range(n + 1):
                tt = o0 + odur * k / n
                sh = self.shot_at(tt)
                if sh is None or sh.mode in ("map", "close", "insert") or sh.timeline or sh.gfx:
                    continue
                for b in self._head_boxes(sh, tt):
                    sl += cover(rl, b)
                    sr += cover(rr, b)
            if sl > 0.15 * (n + 1) * 0.05 and sr < 0.5 * sl:
                side = "right"
        memo[i] = side
        return side

    def _draw_text(self, ctx, s, t):
        W, H = self.W, self.H

        def alpha(t0, dur, fade=0.7):
            if t < t0 or t > t0 + dur:
                return 0.0
            return min(1.0, (t - t0) / fade, (t0 + dur - t) / fade)

        if self.title_card:
            t0, dur, txt, sub = self.title_card
            hud.title_card(ctx, W, H, txt, sub, alpha(t0, dur))
        # fa (nhãn hư cấu) tính trước: bảng chữ trên màn hình cần biết để nhường nhãn hư cấu
        fa = 1.0 if self.fiction_scene else 0.0
        for (a0, a1) in self.fiction_windows:
            if a0 - 0.4 <= t <= a1 + 0.4:
                fa = max(fa, min(1.0, (t - a0 + 0.4) / 0.4, (a1 + 0.4 - t) / 0.4))
        ost_now = []
        if s.mode not in ("map", "close") and not s.timeline and not s.gfx:
            for i, (o0, odur, kind, lines) in enumerate(self.ost_windows):
                if kind == "label" and fa > 0 and "hư cấu" in lines[0].lower():
                    continue
                oa = alpha(o0, odur, 0.5)
                if oa > 0:
                    ost_now.append((kind, lines, oa, self._ost_side(i)))
        # bảng chữ đang hiện thay chỗ nhãn góc cũ (địa danh, tên, năm): nhãn cũ mờ đi, không chồng hai lớp
        # cùng nội dung (21/12, báo cáo P41-S03 "Đinh Lễ / Lê Lễ" dưới bảng "Đinh Lễ · Lê Lễ", P11 "Năm 938")
        def ck(txt):
            return 1.0 - max([oa for _, lines, oa, _ in ost_now if ost_dup(txt, lines)] or [0.0])
        place_on = False
        for (t0, dur, txt) in self.place_captions:
            a = alpha(t0, dur)
            if a > 0:
                hud.caption(ctx, W, H, txt, a * ck(txt))
                place_on = True
        if s.title and not place_on:
            t0, dur, txt = s.title
            hud.caption(ctx, W, H, txt, alpha(t0, dur) * ck(txt))
        elif s.caption and not place_on and not (s.mode == "map" and len(s.map or ()) > 4 and s.map[4]):
            # bản đồ cửa sổ nhiều nhịp tự vẽ thẻ năm: không chồng thêm nhãn năm
            t0, dur, txt = s.caption
            hud.caption(ctx, W, H, txt, alpha(t0, dur) * ck(txt))
        if s.gfx:
            mod, kw, g0, g1 = s.gfx[:4]
            if len(s.gfx) > 4 and s.gfx[4]:
                kw = dict(kw, progress=self._progress(t, g0, g1))
            try:
                mod.draw(ctx, W, H, max(0.0, t - g0), a=alpha(g0 + 0.2, g1 - g0 - 0.2), **kw)
            except Exception as e:  # noqa: BLE001 — tài sản đồ họa do tác nhân khác viết
                msg = f"tài sản trục năm lỗi ({e}) — bỏ trục năm ở shot {s.id}"
                if msg not in self.warn:
                    self.warn.append(msg)
        if s.timeline and s.mode != "map":
            t_beat, yrs = s.timeline
            end = max(sh.t1 for sh in self.shots if sh.timeline == s.timeline)
            timeline(ctx, W, H, yrs, t - t_beat, alpha(t_beat + 0.3, end - t_beat - 0.3))
        # chữ trên màn hình: không đè bản đồ/trục năm, tạm ẩn ở khung cận mặt; nhãn "hư cấu" nhường nhãn hư cấu góc phải
        for kind, lines, oa, side in ost_now:
            hud.ost_card(ctx, W, H, kind, lines, oa, side)
        if fa > 0:
            fiction_tag(ctx, W, H, FICTION_TEXT, fa)


# ---------------------------------------------------------------- API
def render_scene(film_plan, scene_plan, literary_scene, out_mp4, *, res=(1280, 720), fps=24,
                 start_ms=None, end_ms=None, cue_timing=None, stills=None):
    t_begin = time.time()
    if scene_plan.get("battle_ref") or "beats" not in scene_plan:
        raise ValueError(f"{scene_plan.get('id')} là cảnh trận (battle_ref) — dựng bằng engine.render, không bằng film_scene")
    W, H = int(res[0]), int(res[1])
    s0, s1 = int(scene_plan["start_ms"]), int(scene_plan["end_ms"])
    r0 = s0 if start_ms is None else int(clamp(int(start_ms), s0, s1))
    r1 = s1 if end_ms is None else int(clamp(int(end_ms), s0, s1))
    if r1 <= r0:
        raise ValueError(f"khoảng dựng rỗng: {r0}–{r1} ms (cảnh {s0}–{s1})")
    warnings = []
    sc = SceneRenderer(film_plan, scene_plan, literary_scene, W, H, fps, cue_timing, warnings)
    n = max(1, int(round((r1 - r0) * fps / 1000.0)))
    result = {"scene": scene_plan.get("id"), "start_ms": r0, "end_ms": r1, "warnings": warnings,
              "renderer_version": RENDERER_VERSION}
    if stills:
        paths = []
        if str(out_mp4).lower().endswith(".mp4"):
            base = os.path.splitext(out_mp4)[0] + "_t"
            os.makedirs(os.path.dirname(os.path.abspath(out_mp4)), exist_ok=True)
        else:
            os.makedirs(out_mp4, exist_ok=True)
            base = os.path.join(out_mp4, f"{scene_plan.get('id', 'scene')}_t")
        tt = time.time()
        for sec in stills:
            t = r0 / 1000.0 + clamp(float(sec), 0.0, (r1 - r0) / 1000.0 - 1.0 / fps)
            surf = sc.frame(t)
            p = f"{base}{t - s0 / 1000.0:06.1f}.png"
            surf.write_to_png(p)
            paths.append(p)
        result.update(duration_s=0.0, frames=len(paths), stills=paths, out=None,
                      ms_per_frame=round((time.time() - tt) * 1000 / max(1, len(paths)), 1))
    else:
        os.makedirs(os.path.dirname(os.path.abspath(out_mp4)) or ".", exist_ok=True)
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
               "-r", str(fps), "-i", "-", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
               "-pix_fmt", "yuv420p", "-movflags", "+faststart", out_mp4]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        tt = time.time()
        try:
            for i in range(n):
                t = r0 / 1000.0 + i / float(fps)
                c = cairo.Context(surf)
                c.set_operator(cairo.OPERATOR_CLEAR); c.paint()
                sc.frame(t, surf)
                proc.stdin.write(surf.get_data())
        finally:
            proc.stdin.close()
            rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"ffmpeg lỗi (mã {rc}) khi ghi {out_mp4}")
        result.update(duration_s=round(n / float(fps), 4), frames=n, out=out_mp4, stills=[],
                      ms_per_frame=round((time.time() - tt) * 1000 / n, 1))
    result["shots_rendered"] = list(sc.shots_rendered)
    result["elapsed_s"] = round(time.time() - t_begin, 2)
    # bỏ cảnh báo trùng
    seen, uniq = set(), []
    for w in warnings:
        if w not in seen:
            seen.add(w); uniq.append(w)
    result["warnings"] = uniq
    return result


def load_film(film_id):
    with open(os.path.join(ROOT, "screenplay", "director", "films", f"{film_id}.json"), encoding="utf-8") as f:
        plan = json.load(f)
    with open(os.path.join(ROOT, "screenplay", "films", f"{film_id}.json"), encoding="utf-8") as f:
        lit = json.load(f)
    return plan, lit


def find_scene(plan, lit, scene_id):
    sp = next((s for s in plan.get("scenes", []) if s.get("id") == scene_id), None)
    ls = next((s for s in lit.get("scenes", []) if s.get("id") == scene_id), None)
    if sp is None:
        raise KeyError(f"không có cảnh {scene_id} trong kế hoạch đạo diễn")
    return sp, ls or {}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Dựng một cảnh phim không phải trận ra MP4/PNG.")
    ap.add_argument("film")
    ap.add_argument("scene")
    ap.add_argument("--out", default="out/scene_tests/")
    ap.add_argument("--res", default="1280x720")
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--start-ms", type=int, default=None)
    ap.add_argument("--end-ms", type=int, default=None)
    ap.add_argument("--stills", default=None, help="giây tính từ đầu đoạn dựng, ví dụ 5,20")
    ap.add_argument("--cue-timing", default=None, help="file JSON {cue_id: [start_s, end_s]} (giây tuyệt đối)")
    a = ap.parse_args(argv)
    W, H = (int(v) for v in a.res.lower().split("x"))
    plan, lit = load_film(a.film)
    sp, ls = find_scene(plan, lit, a.scene)
    cue_timing = None
    if a.cue_timing:
        with open(a.cue_timing, encoding="utf-8") as f:
            cue_timing = json.load(f)
    stills = [float(x) for x in a.stills.split(",")] if a.stills else None
    out = a.out
    if not stills and not out.lower().endswith(".mp4"):
        os.makedirs(out, exist_ok=True)
        out = os.path.join(out, f"{a.scene}.mp4")
    res = render_scene(plan, sp, ls, out, res=(W, H), fps=a.fps, start_ms=a.start_ms, end_ms=a.end_ms,
                       cue_timing=cue_timing, stills=stills)
    print(json.dumps(res, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
