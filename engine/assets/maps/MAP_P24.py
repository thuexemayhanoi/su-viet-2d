# -*- coding: utf-8 -*-
"""MAP_P24 — bảng mở đầu "Nội Bàng – Vạn Kiếp, 1285" cho phim P24 (mã tạm, chờ mã chính thức trong Excel).

Nhịp P24-S01: "Mở núi trùng lớp ước lệ, có tiền cảnh lá", "Tựa Nội Bàng – Vạn Kiếp, năm 1285",
"Hai bảng tên Đại Việt – nhà Nguyên, không sơ đồ quân". Lời dẫn: "Chặng này kể về Nội Bàng và Vạn Kiếp".
Giới hạn lịch sử P24: không tái hiện cửa ải chính xác, đường đi, thế bố trí, chiến thuật hay thương vong;
BC40/BC41 chỉ minh họa địa danh. Vì vậy: núi minh họa, hai tên địa danh KHÔNG có chấm/định vị, không mũi tên.

Preset:
  "mo_dau" (P24-S01) — núi trùng lớp + lá tiền cảnh; tên Nội Bàng, Vạn Kiếp; hai thẻ Đại Việt | nhà Nguyên.
Dùng: draw(ctx, W, H, t, preset="mo_dau", a=1.0, progress=1.0).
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

META = {"id": "MAP_P24", "ten": "Bảng tên Nội Bàng – Vạn Kiếp 1285 cho P24 (mã tạm)", "kind": "map",
        "provisional": True, "presets": ["mo_dau"], "scene_presets": {"P24-S01": "mo_dau"}}

SPECS = {
    "mo_dau": {
        "title": "Nội Bàng – Vạn Kiếp, 1285",
        "note": K.NOTE_BOARD,
        "ridges": [
            {"y": 0.44, "amp": 0.14, "seed": 21, "tone": 0.12, "freq": 1.8},
            {"y": 0.53, "amp": 0.16, "seed": 23, "tone": 0.26, "freq": 1.4},
            {"y": 0.63, "amp": 0.17, "seed": 29, "tone": 0.42, "freq": 1.1},
            {"y": 0.75, "amp": 0.15, "seed": 31, "tone": 0.58, "freq": 0.9},
            {"y": 0.90, "amp": 0.12, "seed": 37, "tone": 0.72, "freq": 0.7},
        ],
        "mist": [{"y": 0.48, "x": 0.25, "r": 0.4, "v": 0.003}, {"y": 0.60, "x": 0.75, "r": 0.4, "v": 0.002},
                 {"y": 0.72, "x": 0.45, "r": 0.45, "v": 0.0025}],
        "leaves": [{"at": (-0.02, 1.03), "dir": -0.85, "spread": 0.20, "len": 0.27, "n": 8},
                   {"at": (1.02, 1.03), "dir": -2.25, "spread": 0.20, "len": 0.25, "n": 7},
                   {"at": (1.02, -0.03), "dir": 2.30, "spread": 0.18, "len": 0.20, "n": 6}],
        "items": [
            {"kind": "label", "text": "Nội Bàng", "at": (0.33, 0.30), "size": 0.064, "spacing": 0.03, "p": 0.24,
             "hl": True},
            {"kind": "label", "text": "Vạn Kiếp", "at": (0.67, 0.30), "size": 0.064, "spacing": 0.03, "p": 0.36,
             "hl": True},
            {"kind": "card", "text": "Đại Việt", "sub": "nhà Trần kháng chiến", "tone": "a", "at": (0.31, 0.55),
             "w": 0.26, "p": 0.50},
            {"kind": "card", "text": "nhà Nguyên", "sub": "xâm lược, đầu năm 1285", "tone": "b", "at": (0.69, 0.55),
             "w": 0.26, "p": 0.60},
            {"kind": "note", "text": "Tên địa danh, không định vị – không vẽ sơ đồ quân", "at": (0.5, 0.775),
             "size": 0.031, "box": True, "tone": "m", "p": 0.72},
        ],
    },
}


def spec(name="mo_dau"):
    return _kit().hud_spec(SPECS.get(name, SPECS["mo_dau"]))


def draw(ctx, W, H, t=0.0, preset="mo_dau", a=1.0, progress=1.0):
    _kit().draw(ctx, W, H, SPECS.get(preset) or SPECS["mo_dau"], t=t, a=a, progress=progress)
