# -*- coding: utf-8 -*-
"""MAP_P21 — sơ đồ khái quát châu Á thế kỷ XIII cho phim P21 "Nguyên Mông lần 1" (mã tạm, chờ mã chính thức trong Excel).

Theo lời dẫn P21-S01: "Từ vùng thảo nguyên ở châu Á, đế quốc Mông Cổ mở rộng ảnh hưởng… Ở phương nam, Đại Việt
bước sang thời Trần… kinh thành", nhịp "Niên biểu thế kỷ XIII và hai tên Đại Việt, Mông Cổ", "Cận đường nét trên
sơ đồ địa lý khái quát". Chỉ có bờ biển phác (không theo tỉ lệ), tên "Mông Cổ" đặt ở vùng thảo nguyên (quê gốc,
không phải lãnh thổ), "Đại Việt" và chấm kinh thành Thăng Long. KHÔNG vẽ ranh giới, lãnh thổ, đường tiến quân,
Bình Lệ Nguyên hay số quân (giới hạn lịch sử P21: năm 1258 chỉ gọi là Mông Cổ, không thể hiện lãnh thổ).

Preset:
  "khai_quat" (P21-S01) — bờ biển Đông Á phác, thảo nguyên, Mông Cổ / Đại Việt / Thăng Long; cột phải: thế kỷ XIII,
                          hai thẻ tên, chú giải.
Dùng: draw(ctx, W, H, t, preset="khai_quat", a=1.0, progress=1.0) hoặc spec("khai_quat") cho hud.tactical_map.
Nguồn: vẽ bằng code trong repo, không dùng ảnh; bờ biển là nét phác bằng tay theo kinh/vĩ độ gần đúng.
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

META = {"id": "MAP_P21", "ten": "Sơ đồ khái quát thế kỷ XIII cho P21 (mã tạm)", "kind": "map", "provisional": True,
        "presets": ["khai_quat"], "scene_presets": {"P21-S01": "khai_quat"}}

PANEL = (0.06, 0.16, 0.66, 0.89)
_p = K.projector(79.0, 143.0, 13.0, 51.0, PANEL)


def _poly(pts):
    return [_p(lon, lat) for lon, lat in pts]


# lục địa (phác): từ góc tây bắc ngoài khung, men bờ Thái Bình Dương xuống Việt Nam, vòng vịnh Thái Lan,
# biển Andaman, vịnh Bengal rồi khép ngoài khung phía tây.
_MAINLAND = [
    (75.0, 55.0), (145.0, 55.0), (141.0, 53.5), (140.5, 51.0), (138.5, 47.0), (135.5, 44.0), (132.5, 43.0),
    (130.7, 42.3), (129.7, 41.0), (128.3, 40.0), (127.4, 39.2), (128.6, 38.0), (129.4, 36.0), (129.0, 35.1),
    (127.5, 34.7), (126.4, 34.5), (126.5, 36.0), (126.6, 37.5), (125.2, 37.8), (124.4, 39.9), (122.3, 39.4),
    (121.2, 38.8), (121.6, 39.6), (122.2, 40.6), (121.1, 40.9), (119.6, 39.9), (117.7, 39.0), (118.8, 37.6),
    (120.8, 37.8), (122.6, 37.4), (120.3, 36.1), (119.4, 34.7), (120.9, 32.6), (121.9, 31.4), (121.0, 30.6),
    (122.0, 29.9), (121.5, 28.3), (119.6, 26.0), (118.1, 24.5), (116.7, 23.3), (114.2, 22.3), (113.5, 22.1),
    (111.3, 21.5), (110.4, 21.2), (110.2, 20.25), (109.7, 21.0), (109.1, 21.45), (108.3, 21.6), (107.95, 21.5),
    (107.05, 20.95), (106.7, 20.75), (106.55, 20.28), (105.95, 19.75), (105.7, 18.7), (106.3, 18.2),
    (106.6, 17.5), (107.6, 16.5), (108.2, 16.1), (108.9, 15.1), (109.2, 13.8), (109.3, 12.4), (109.2, 11.0),
    (105.0, 8.5), (104.8, 10.4), (103.0, 11.5), (100.9, 12.7), (100.5, 13.45), (99.95, 12.8), (99.3, 10.5),
    (98.5, 8.0), (98.6, 12.4), (97.7, 16.4), (96.2, 16.8), (94.4, 16.0), (94.6, 17.8), (93.6, 19.4),
    (92.9, 20.1), (92.2, 21.4), (91.8, 22.3), (90.5, 22.2), (89.2, 21.7), (88.1, 21.6), (86.8, 20.4),
    (85.8, 19.8), (84.8, 19.2), (83.3, 17.7), (82.3, 16.6), (81.3, 15.7), (80.2, 15.0), (79.9, 11.0),
    (75.0, 11.0),
]
_ISLANDS = [
    [(108.65, 19.15), (109.15, 19.85), (110.2, 20.1), (110.9, 19.9), (111.0, 19.6), (110.6, 18.8), (110.0, 18.3),
     (109.5, 18.2), (108.7, 18.5)],                                                     # Hải Nam
    [(121.0, 25.1), (121.9, 25.0), (121.6, 23.9), (120.9, 22.0), (120.2, 22.6), (120.1, 23.5), (120.6, 24.6)],
    [(120.6, 18.5), (121.6, 18.4), (122.2, 17.0), (121.6, 15.8), (121.9, 14.6), (121.0, 14.0), (120.6, 14.3),
     (120.0, 15.9), (120.4, 16.5)],                                                     # Luzon
    [(129.6, 33.4), (130.9, 33.95), (131.9, 33.2), (131.4, 31.4), (130.6, 31.0), (130.2, 31.4), (129.8, 32.7)],
    [(132.6, 33.9), (134.2, 34.3), (134.7, 33.8), (133.0, 32.7), (132.5, 33.2)],
    [(130.9, 34.0), (131.4, 34.5), (132.7, 35.5), (135.3, 35.7), (136.0, 36.0), (136.7, 37.2), (138.5, 37.9),
     (139.6, 38.9), (139.9, 40.6), (140.4, 41.2), (141.4, 41.4), (141.9, 39.5), (141.0, 38.3), (140.9, 37.0),
     (140.8, 35.6), (139.8, 35.0), (138.8, 34.6), (137.0, 34.6), (136.8, 34.3), (135.8, 33.5), (135.1, 34.3),
     (133.5, 34.4), (132.2, 33.9), (131.0, 33.9)],                                      # Honshu
    [(140.0, 41.4), (140.4, 41.9), (141.0, 41.8), (141.6, 42.6), (143.0, 42.0), (145.0, 43.0), (145.0, 45.5),
     (141.7, 45.4), (141.4, 43.3), (140.4, 43.2), (140.0, 42.4)],
]
_HONG = [(103.4, 22.8), (104.4, 22.1), (105.2, 21.4), (105.85, 21.03), (106.2, 20.6), (106.55, 20.28)]
_GRASS = [(95, 45.0), (97.5, 42.8), (100.5, 42.5), (104.0, 41.8), (107.5, 42.2), (111.0, 42.8), (114.5, 44.0),
          (116.5, 46.5), (93.5, 47.5), (114.0, 48.8), (96.5, 49.5), (117.5, 49.0)]
_PEAKS = [(84.5, 33.0), (88.0, 34.5), (91.0, 32.5), (94.5, 34.0), (87.0, 30.5), (92.5, 29.8), (97.5, 31.5),
          (100.5, 27.0), (102.5, 25.5), (98.5, 26.0), (104.0, 23.5), (84.0, 37.5), (90.0, 38.0)]

THANG_LONG = _p(105.85, 21.03)

SPECS = {
    "khai_quat": {
        "title": "Mông Cổ và Đại Việt – sơ đồ khái quát",
        "note": K.NOTE_MAP,
        "panel": PANEL,
        "sea": [[(PANEL[0], PANEL[1]), (PANEL[2], PANEL[1]), (PANEL[2], PANEL[3]), (PANEL[0], PANEL[3])]],
        "waves": 26,
        "land": [_poly(_MAINLAND)] + [_poly(i) for i in _ISLANDS],
        "rivers": [{"path": _poly(_HONG), "w": 0.0045}],
        "grass": [_p(*g) for g in _GRASS],
        "mountains": [_p(*m) for m in _PEAKS],
        "mountain_size": 0.8,
        "items": [
            {"kind": "label", "text": "Mông Cổ", "at": _p(105.0, 47.3), "size": 0.050, "tone": "b",
             "sub": "vùng thảo nguyên", "sub_size": 0.030, "p": 0.28, "hl": True},
            {"kind": "label", "text": "Đại Việt", "at": _p(102.4, 19.2), "size": 0.042, "tone": "a", "p": 0.40,
             "hl": True},
            {"kind": "dot", "at": THANG_LONG, "r": 0.010, "p": 0.50},
            {"kind": "label", "text": "Thăng Long", "at": (THANG_LONG[0] - 0.012, THANG_LONG[1] - 0.022),
             "size": 0.030, "align": "r", "with_prev": True},
            # cột phải: niên biểu ngắn + hai thẻ tên + chú giải
            {"kind": "label", "text": "Thế kỷ XIII", "at": (0.83, 0.25), "size": 0.054, "p": 0.18},
            {"kind": "card", "text": "Mông Cổ", "sub": ["đế quốc mở rộng", "ảnh hưởng"], "tone": "b",
             "at": (0.83, 0.40), "w": 0.26, "p": 0.30},
            {"kind": "card", "text": "Đại Việt", "sub": ["bước sang", "thời Trần"], "tone": "a",
             "at": (0.83, 0.595), "w": 0.26, "p": 0.42},
            {"kind": "note", "text": ["● kinh thành", "Không vẽ ranh giới", "và đường tiến quân"],
             "at": (0.83, 0.755), "size": 0.030, "box": True, "tone": "m", "p": 0.62},
        ],
    },
}


def spec(name="khai_quat"):
    """bản rút gọn cho hud.tactical_map: đất, sông, núi, nhãn, tựa."""
    return _kit().hud_spec(SPECS.get(name, SPECS["khai_quat"]))


def draw(ctx, W, H, t=0.0, preset="khai_quat", a=1.0, progress=1.0):
    _kit().draw(ctx, W, H, SPECS.get(preset) or SPECS["khai_quat"], t=t, a=a, progress=progress)
