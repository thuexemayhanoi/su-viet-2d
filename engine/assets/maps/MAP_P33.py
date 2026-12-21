# -*- coding: utf-8 -*-
"""MAP_P33 — bảng tên Đa Bang và Hàm Tử cho phim P33 "Nhà Hồ – Thành Đa Bang" (mã tạm, chờ mã chính thức).

Nhịp P33-S04: "Thẻ Đại Ngu và nhà Minh", "Chữ năm 1406", "So sánh tên Tây Đô và Đa Bang trên bảng", "Cận tên Hồ Hán
Thương và Trương Phụ, Mộc Thạnh", "Bảng hai cách ghi năm theo lịch"; ánh sáng "không sơ đồ". Lời dẫn: Đa Bang thất
thủ "tháng chạp năm Bính Tuất, tương ứng đầu năm 1407 theo dương lịch".
Nhịp P33-S07: "Ba thẻ Hàm Tử 1285, 1407, 1409", "Tô rõ năm 1407", "Tên Hồ Nguyên Trừng, Hồ Đỗ, Đỗ Mãn bằng chữ",
"Bảng gợi khác thời kỳ không bản đồ", "Nền nước ước lệ". Giới hạn P33: Hàm Tử 1407 khác 1285 và 1409; không tái dựng
tấn công, vị trí, cách thành thất thủ → không vẽ thành, không chấm vị trí, không mũi tên.

Preset:
  "da_bang" (P33-S04) — Đại Ngu | 1406 | nhà Minh; Tây Đô ≠ Đa Bang; tên hai phía; hai cách ghi năm.
  "ham_tu" (P33-S07)  — ba thẻ Hàm Tử 1285 · 1407 · 1409 (tô 1407); tên Hồ Nguyên Trừng, Hồ Đỗ, Đỗ Mãn; nền nước.
Dùng: draw(ctx, W, H, t, preset="da_bang", a=1.0, progress=1.0).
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

META = {"id": "MAP_P33", "ten": "Bảng tên Đa Bang và Hàm Tử cho P33 (mã tạm)", "kind": "map", "provisional": True,
        "presets": ["da_bang", "ham_tu"], "scene_presets": {"P33-S04": "da_bang", "P33-S07": "ham_tu"}}

SPECS = {
    "da_bang": {
        "title": "Thành Đa Bang",
        "note": K.NOTE_BOARD,
        "rules": [0.19, 0.555, 0.69],
        "items": [
            {"kind": "card", "text": "Đại Ngu", "sub": "nhà Hồ", "tone": "a", "at": (0.24, 0.275), "w": 0.24,
             "sub_ratio": 0.72, "p": 0.20},
            {"kind": "label", "text": "1406", "at": (0.5, 0.30), "size": 0.072, "p": 0.27, "hl": True},
            {"kind": "card", "text": "nhà Minh", "sub": "xâm lược", "tone": "b", "at": (0.76, 0.275), "w": 0.24,
             "sub_ratio": 0.72, "with_prev": True},
            {"kind": "card", "text": "Tây Đô", "sub": "thành xây từ cuối thời Trần", "tone": "m",
             "at": (0.27, 0.455), "w": 0.34, "size": 0.046, "sub_ratio": 0.70, "p": 0.36},
            {"kind": "label", "text": "≠", "at": (0.5, 0.48), "size": 0.072, "with_prev": True},
            {"kind": "card", "text": "Đa Bang", "sub": "địa danh trong sử liệu cuộc chiến", "tone": "n",
             "at": (0.73, 0.455), "w": 0.34, "size": 0.046, "sub_ratio": 0.70, "with_prev": True},
            {"kind": "label", "text": "Hồ Hán Thương", "at": (0.27, 0.635), "size": 0.040, "tone": "a", "p": 0.50},
            {"kind": "label", "text": "Trương Phụ · Mộc Thạnh", "at": (0.73, 0.635), "size": 0.040, "tone": "b",
             "with_prev": True},
            {"kind": "card", "text": "Tháng chạp Bính Tuất (âm lịch)",
             "sub": "Đa Bang thất thủ – tương ứng đầu năm 1407 dương lịch", "tone": "n", "at": (0.5, 0.785),
             "w": 0.66, "size": 0.044, "sub_ratio": 0.74, "p": 0.64},
        ],
    },
    "ham_tu": {
        "title": "Hàm Tử – cùng tên đất, ba mốc",
        "note": K.NOTE_BOARD,
        "ridges": [{"y": 0.68, "amp": 0.07, "seed": 51, "tone": 0.15, "freq": 1.8}],
        "water": {"y0": 0.67, "y1": 1.0, "rows": 7},
        "items": [
            {"kind": "card", "text": "1285", "sub": "thời nhà Trần", "tone": "m", "at": (0.20, 0.32), "w": 0.24,
             "size": 0.058, "sub_ratio": 0.62, "p": 0.20},
            {"kind": "card", "text": "1407", "sub": "thời nhà Hồ", "tone": "a", "at": (0.50, 0.32), "w": 0.26,
             "size": 0.058, "sub_ratio": 0.62, "p": 0.30, "hl": True},
            {"kind": "card", "text": "1409", "sub": "thời Hậu Trần", "tone": "m", "at": (0.80, 0.32), "w": 0.24,
             "size": 0.058, "sub_ratio": 0.62, "p": 0.40},
            {"kind": "label", "text": "Hồ Nguyên Trừng · Hồ Đỗ · Đỗ Mãn", "at": (0.5, 0.515), "size": 0.040,
             "tone": "a", "p": 0.52},
            {"kind": "label", "text": "Cùng tên đất – khác thời kỳ, khác sự kiện", "at": (0.5, 0.60),
             "size": 0.034, "font": "DejaVu Sans", "bold": False, "p": 0.62},
            {"kind": "label", "text": "Hàm Tử", "at": (0.5, 0.79), "size": 0.054, "spacing": 0.10, "p": 0.70},
        ],
    },
}


def spec(name="da_bang"):
    return _kit().hud_spec(SPECS.get(name, SPECS["da_bang"]))


def draw(ctx, W, H, t=0.0, preset="da_bang", a=1.0, progress=1.0):
    _kit().draw(ctx, W, H, SPECS.get(preset) or SPECS["da_bang"], t=t, a=a, progress=progress)
