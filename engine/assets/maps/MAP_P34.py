# -*- coding: utf-8 -*-
"""MAP_P34 — bảng tên Bô Cô cho phim P34 (mã tạm, chờ mã chính thức trong Excel).

Nhịp P34-S05: "Mặt nước Bô Cô ước lệ", "Chữ cuối năm Mậu Tý 1408 âm lịch", "Thẻ hai bên Hậu Trần, nhà Minh",
"Chân dung Đặng Tất và Mộc Thạnh", "Ghi tên Nguyễn Cảnh Chân, Lữ Nghị"; ánh sáng "bảng niên biểu không sơ đồ",
"Mặt nước và bờ cây minh họa". Lời dẫn: "Sử liệu ghi thắng lợi ở tháng chạp năm Mậu Tý… không tự đặt một ngày
dương lịch", "Việc sử ghi tên các nhân vật không có nghĩa chúng ta biết chính xác vị trí của mỗi người".
Vì vậy: mặt nước + bờ cây minh họa, hai thẻ tên hai phía, KHÔNG chấm vị trí, không mũi tên, không quy đổi ngày.

Preset:
  "bo_co" (P34-S05) — tháng chạp Mậu Tý 1408 (âm lịch); Hậu Trần (Đặng Tất, Nguyễn Cảnh Chân) | nhà Minh (Mộc Thạnh,
                      Lữ Nghị); tên Bô Cô trên mặt nước.
Dùng: draw(ctx, W, H, t, preset="bo_co", a=1.0, progress=1.0).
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

META = {"id": "MAP_P34", "ten": "Bảng tên Bô Cô 1408 cho P34 (mã tạm)", "kind": "map", "provisional": True,
        "presets": ["bo_co"], "scene_presets": {"P34-S05": "bo_co"}}

SPECS = {
    "bo_co": {
        "title": "Bô Cô – cuối năm Mậu Tý",
        "note": K.NOTE_BOARD,
        "ridges": [{"y": 0.665, "amp": 0.08, "seed": 61, "tone": 0.15, "freq": 1.6}],
        "trees": {"y": 0.695, "x0": 0.0, "x1": 1.0, "n": 20, "h": 0.065, "seed": 3},
        "water": {"y0": 0.69, "y1": 1.0, "rows": 8},
        "items": [
            {"kind": "label", "text": "Tháng chạp năm Mậu Tý · 1408", "at": (0.5, 0.235), "size": 0.050,
             "sub": "(âm lịch – không tự quy đổi ngày dương lịch)", "sub_size": 0.030, "sub_muted": False,
             "p": 0.20},
            {"kind": "card", "text": "Hậu Trần", "sub": ["Đặng Tất", "Nguyễn Cảnh Chân"], "tone": "a",
             "at": (0.29, 0.455), "w": 0.30, "sub_ratio": 0.70, "p": 0.34},
            {"kind": "card", "text": "nhà Minh", "sub": ["Mộc Thạnh", "Lữ Nghị"], "tone": "b",
             "at": (0.71, 0.455), "w": 0.30, "sub_ratio": 0.70, "p": 0.46},
            {"kind": "note", "text": "Sử ghi tên – không định vị từng người", "at": (0.5, 0.605), "size": 0.031,
             "p": 0.58},
            {"kind": "label", "text": "Bô Cô", "at": (0.5, 0.82), "size": 0.060, "spacing": 0.12, "p": 0.66,
             "hl": True},
        ],
    },
}


def spec(name="bo_co"):
    return _kit().hud_spec(SPECS.get(name, SPECS["bo_co"]))


def draw(ctx, W, H, t=0.0, preset="bo_co", a=1.0, progress=1.0):
    _kit().draw(ctx, W, H, SPECS.get(preset) or SPECS["bo_co"], t=t, a=a, progress=progress)
