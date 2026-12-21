# -*- coding: utf-8 -*-
"""MAP_P28 — sơ đồ khái quát "Chặng cuối năm 1285" cho phim P28 "Tây Kết và ống đồng" (mã tạm, chờ mã chính thức).

Nhịp P28-S08: "Chữ chặng cuối năm 1285", "Tên Vạn Kiếp và sông Cầu tách riêng, ghi chú tên gọi cần nghiên cứu",
"Bảng trích yếu kết quả quân Nguyên thất bại", "Chữ ống đồng trong ô cách kể về sau"; ánh sáng: "thẻ tên Vạn Kiếp
và hướng vùng địa lý khái quát, không sơ đồ chuyển quân". Lời dẫn: "tên Vạn Kiếp và vùng Đông Bắc", "quân Nguyên
thất bại, Đại Việt giữ được nền tự chủ".
Vì vậy: khung trái là bờ vịnh Bắc Bộ phác + chữ vùng Đông Bắc + la bàn tô hướng Đông Bắc; thẻ Vạn Kiếp không có
chấm/đường dẫn (vị trí ước lệ). Sông Cầu KHÔNG được vẽ/định vị (tên gọi trận cần nghiên cứu); không mũi tên,
không đường rút, không số quân. Cột phải: ba ô chữ (sông Cầu, ống đồng, kết quả).

Preset:
  "dong_bac" (P28-S08) — khung sơ đồ khái quát + ba ô trích yếu.
Dùng: draw(ctx, W, H, t, preset="dong_bac", a=1.0, progress=1.0) hoặc spec("dong_bac") cho hud.tactical_map.
Nguồn: vẽ bằng code trong repo, không dùng ảnh; bờ biển là nét phác theo kinh/vĩ độ gần đúng.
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

META = {"id": "MAP_P28", "ten": "Sơ đồ khái quát chặng cuối 1285 cho P28 (mã tạm)", "kind": "map",
        "provisional": True, "presets": ["dong_bac"], "scene_presets": {"P28-S08": "dong_bac"}}

PANEL = (0.05, 0.16, 0.60, 0.89)
_p = K.projector(103.0, 109.6, 19.5, 24.05, PANEL)


def _poly(pts):
    return [_p(lon, lat) for lon, lat in pts]


_LAND = [
    (102.0, 25.0), (111.0, 25.0), (111.0, 21.6), (109.9, 21.5), (109.5, 21.62), (109.1, 21.45), (108.75, 21.62),
    (108.5, 21.85), (108.35, 21.6), (108.1, 21.55), (107.95, 21.5), (107.6, 21.3), (107.35, 21.2),
    (107.1, 20.98), (106.85, 20.85), (106.7, 20.72), (106.6, 20.5), (106.55, 20.28), (106.25, 20.0),
    (105.95, 19.75), (105.8, 19.45), (105.7, 18.8), (102.0, 18.8),
]
_ISLANDS = [
    [(106.95, 20.86), (107.12, 20.80), (107.08, 20.70), (106.96, 20.71)],
    [(107.32, 21.12), (107.62, 21.22), (107.60, 21.06), (107.40, 21.02)],
    [(107.75, 21.16), (107.92, 21.22), (107.88, 21.12)],
]
_HONG = [(102.9, 23.15), (103.4, 22.8), (104.4, 22.1), (105.2, 21.4), (105.85, 21.03), (106.2, 20.6),
         (106.55, 20.28)]
_PEAKS = [(103.6, 22.2), (104.1, 23.2), (104.7, 22.7), (103.8, 21.5), (104.7, 21.35), (105.2, 23.1),
          (105.8, 23.5), (106.3, 23.05), (108.2, 22.9), (108.6, 23.5), (103.5, 23.6), (104.2, 20.9)]

SPECS = {
    "dong_bac": {
        "title": "Chặng cuối năm 1285",
        "note": K.NOTE_MAP,
        "panel": PANEL,
        "sea": [[(PANEL[0], PANEL[1]), (PANEL[2], PANEL[1]), (PANEL[2], PANEL[3]), (PANEL[0], PANEL[3])]],
        "waves": 14,
        "land": [_poly(_LAND)] + [_poly(i) for i in _ISLANDS],
        "rivers": [{"path": _poly(_HONG), "w": 0.007}],
        "mountains": [_p(*m) for m in _PEAKS],
        "items": [
            {"kind": "label", "text": "Đại Việt", "at": _p(104.55, 20.45), "size": 0.050, "tone": "a", "p": 0.24},
            {"kind": "label", "text": "vùng Đông Bắc", "at": _p(107.25, 22.25), "size": 0.044, "spacing": 0.02,
             "p": 0.32, "hl": True},
            {"kind": "compass", "at": _p(108.95, 23.35), "r": 0.050, "hl": "NE", "tone": "a", "with_prev": True},
            {"kind": "card", "text": "Vạn Kiếp", "sub": "(vị trí ước lệ)", "tone": "n", "at": _p(107.0, 21.68),
             "size": 0.044, "sub_ratio": 0.74, "p": 0.40},
            {"kind": "card", "text": "Sông Cầu", "sub": ["có phải tên một trận riêng?", "cần tiếp tục nghiên cứu"],
             "tone": "n", "dashed": True, "at": (0.80, 0.305), "w": 0.31, "size": 0.048, "sub_ratio": 0.72, "p": 0.50},
            {"kind": "card", "text": "Ống đồng", "sub": ["một cách kể về sau –", "vấn đề nguồn"], "tone": "m",
             "dashed": True, "at": (0.80, 0.515), "w": 0.31, "size": 0.048, "sub_ratio": 0.72, "p": 0.61},
            {"kind": "card", "text": "Kết quả", "sub": ["quân Nguyên thất bại", "Đại Việt giữ nền tự chủ"],
             "tone": "a", "at": (0.80, 0.725), "w": 0.31, "size": 0.048, "sub_ratio": 0.72, "p": 0.72, "hl": True},
        ],
    },
}


def spec(name="dong_bac"):
    return _kit().hud_spec(SPECS.get(name, SPECS["dong_bac"]))


def draw(ctx, W, H, t=0.0, preset="dong_bac", a=1.0, progress=1.0):
    _kit().draw(ctx, W, H, SPECS.get(preset) or SPECS["dong_bac"], t=t, a=a, progress=progress)
