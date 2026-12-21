# -*- coding: utf-8 -*-
"""MAP_P18 — bảng tên địa danh trên nền giấy cho phim P18 "Như Nguyệt I" (mã tạm, chờ mã chính thức trong Excel).

Kịch bản P18 ghi rõ "không sơ đồ bố trí", "không dùng như bản đồ", "không đặt chấm định vị": vì vậy đây là
BẢNG TÊN trên phong cảnh minh họa (sông, núi ước lệ), không có chấm vị trí, mũi tên, đường quân hay số quân.
Tên và năm lấy từ lời dẫn/nhịp của P18 (S01, S04, S10) và phạm vi nguồn S35–S40.

Preset:
  "mo_dau" (P18-S01)    — Đại Việt | nhà Tống, 1076–1077; tên Khâm, Liêm, Ung (tập trước); kết bằng tên Như Nguyệt.
  "vung_bien" (P18-S04) — núi ước lệ; chữ Quyết Lý, Giáp Khẩu (vị trí chưa xác định, không chấm); Thân Cảnh Phúc
                          và các cộng đồng địa phương; ghi chú cảnh núi chỉ là minh họa (BC40 không phải địa danh thật).
Dùng: draw(ctx, W, H, t, preset="mo_dau", a=1.0, progress=1.0)  — progress 0→1 mở dần từng lớp.
Nguồn: vẽ bằng code trong repo, không dùng ảnh.
"""


def _kit():
    import importlib.util
    import os
    import sys
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_ban_do_kit.py")
    mt = os.path.getmtime(p)
    m = sys.modules.get("_su_viet_ban_do_kit")
    if m is None or getattr(m, "_MTIME", None) != mt:
        sp = importlib.util.spec_from_file_location("_su_viet_ban_do_kit", p)
        m = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(m)
        m._MTIME = mt
        sys.modules["_su_viet_ban_do_kit"] = m
    return m


K = _kit()

META = {"id": "MAP_P18", "ten": "Bảng tên Như Nguyệt – vùng biên cho P18 (mã tạm)", "kind": "map",
        "provisional": True, "presets": ["mo_dau", "vung_bien"],
        "scene_presets": {"P18-S01": "mo_dau", "P18-S04": "vung_bien"}}

SPECS = {
    "mo_dau": {
        "title": "Đại Việt – nhà Tống, 1076–1077",
        "note": K.NOTE_BOARD,
        "ridges": [
            {"y": 0.52, "amp": 0.12, "seed": 3, "tone": 0.22, "freq": 1.3},
            {"y": 0.62, "amp": 0.15, "seed": 7, "tone": 0.50, "x0": -0.02, "x1": 0.50, "peak": 0.8, "front": True},
            {"y": 0.64, "amp": 0.13, "seed": 11, "tone": 0.55, "x0": 0.50, "x1": 1.02, "peak": 0.8, "front": True},
        ],
        "mist": [{"y": 0.55, "x": 0.3, "r": 0.35, "v": 0.003}, {"y": 0.60, "x": 0.9, "r": 0.30, "v": 0.002}],
        "river_view": [(0.49, 0.605), (0.51, 0.605), (0.60, 0.68), (0.78, 0.82), (0.95, 0.98),
                       (0.05, 0.98), (0.24, 0.83), (0.41, 0.68)],
        "items": [
            {"kind": "note", "text": "Sau chiến dịch 1075–1076: Khâm, Liêm, Ung (tập trước)", "at": (0.5, 0.215),
             "size": 0.031, "box": True, "tone": "m", "p": 0.22},
            {"kind": "card", "text": "Đại Việt", "sub": "chống cuộc xâm lược", "tone": "a", "at": (0.27, 0.37),
             "w": 0.27, "p": 0.34},
            {"kind": "card", "text": "nhà Tống", "sub": "cuộc xâm lược 1076–1077", "tone": "b", "at": (0.73, 0.37),
             "w": 0.27, "p": 0.46},
            {"kind": "label", "text": "Như Nguyệt", "at": (0.5, 0.715), "size": 0.075, "sub": "sông Cầu ngày nay",
             "sub_size": 0.034, "sub_muted": False, "spacing": 0.04, "p": 0.62, "d": 0.12, "hl": True},
        ],
    },
    "vung_bien": {
        "title": "Vùng biên, 1076–1077",
        "note": K.NOTE_BOARD,
        "ridges": [
            {"y": 0.46, "amp": 0.16, "seed": 5, "tone": 0.15, "freq": 1.6},
            {"y": 0.56, "amp": 0.17, "seed": 9, "tone": 0.32, "freq": 1.2},
            {"y": 0.68, "amp": 0.16, "seed": 13, "tone": 0.50, "freq": 1.0},
            {"y": 0.82, "amp": 0.13, "seed": 17, "tone": 0.68, "freq": 0.8},
        ],
        "mist": [{"y": 0.50, "x": 0.2, "r": 0.4, "v": 0.003}, {"y": 0.64, "x": 0.8, "r": 0.35, "v": 0.002},
                 {"y": 0.78, "x": 0.5, "r": 0.4, "v": 0.0025}],
        "items": [
            {"kind": "label", "text": "Quyết Lý", "at": (0.30, 0.33), "size": 0.060, "sub": "(vị trí chưa xác định)",
             "sub_size": 0.032, "p": 0.26},
            {"kind": "label", "text": "Giáp Khẩu", "at": (0.70, 0.33), "size": 0.060, "sub": "(vị trí chưa xác định)",
             "sub_size": 0.032, "p": 0.40},
            {"kind": "card", "text": "Thân Cảnh Phúc", "sub": "và các cộng đồng địa phương", "tone": "a",
             "at": (0.5, 0.57), "p": 0.56, "hl": True},
            {"kind": "note", "text": "Cảnh núi minh họa – không phải địa điểm thật; không vẽ đường hành quân",
             "at": (0.5, 0.80), "size": 0.030, "box": True, "tone": "m", "p": 0.72},
        ],
    },
}


def spec(name="mo_dau"):
    """bản rút gọn cho hud.tactical_map (chỉ tựa và chữ; bảng tên không có đất/sông dạng sơ đồ)."""
    return _kit().hud_spec(SPECS.get(name, SPECS["mo_dau"]))


def draw(ctx, W, H, t=0.0, preset="mo_dau", a=1.0, progress=1.0):
    _kit().draw(ctx, W, H, SPECS.get(preset) or SPECS["mo_dau"], t=t, a=a, progress=progress)
