# -*- coding: utf-8 -*-
"""MAP_P13 — bản đồ minh họa cho phim P13 (mã tạm, chờ mã chính thức trong Excel).

Hai mẫu, đều là sơ đồ ước lệ, KHÔNG có tọa độ, KHÔNG có ranh giới hiện đại, KHÔNG có mũi tên dàn quân:
  "cua_song"  (P13-S04): sơ đồ cửa sông Bạch Đằng — đất liền, dòng sông, biển, một ký hiệu khu bãi cọc
                         để minh họa ý "cọc dưới lòng sông"; vị trí ký hiệu là ước lệ, không theo khảo cổ.
  "thoi_ky"   (P13-S10): bản đồ khái quát vùng Giao Châu – Nam Hán thế kỷ X, đường bờ biển vẽ giản lược
                         theo địa hình ngày nay (bờ biển thế kỷ X khác, nhất là vùng châu thổ).

Dùng:
  m = engine.assets.load("maps", "MAP_P13")
  m.draw(ctx, W, H, t, preset="cua_song", a=1.0)       # vẽ trọn khung (giấy cũ + biển + đất + nhãn)
  hud.tactical_map(ctx, W, H, m.spec("cua_song"), t, a) # hoặc đưa spec cho hud (hud không tô biển)
t (giây) cho nhãn hiện dần; mọi tọa độ chuẩn hóa 0..1 theo khung.
Nguồn: vẽ hoàn toàn bằng code trong repo, không dùng ảnh hay dữ liệu bản đồ có bản quyền.
"""
import copy
import math

import cairo

META = {"id": "MAP_P13", "ten": "Bản đồ minh họa P13 (mã tạm)", "kind": "map", "provisional": True,
        "presets": ["cua_song", "thoi_ky"]}

FONT = "DejaVu Serif"
INK = (0.24, 0.15, 0.07)
SEA = (0.56, 0.68, 0.70)
LAND = (0.80, 0.78, 0.58)
LAND_EDGE = (0.36, 0.30, 0.18)
RIVER = (0.45, 0.62, 0.70)

# ---------------------------------------------------------------- thời kỳ: phép chiếu khái quát
LON0, LON1, LAT0, LAT1 = 100.6, 114.9, 16.5, 24.0      # tỉ lệ ngang/dọc ~16:9 sau khi nhân cos(21°)


def _p(lon, lat):
    return ((lon - LON0) / (LON1 - LON0), (LAT1 - lat) / (LAT1 - LAT0))


_COAST = [(100.0, 16.5), (107.6, 16.5), (107.2, 16.9), (106.6, 17.5), (106.4, 18.0), (105.75, 18.8),
          (105.8, 19.3), (105.9, 19.8), (106.15, 20.0), (106.6, 20.4), (106.8, 20.75), (107.1, 20.95),
          (107.6, 21.25), (108.0, 21.5), (108.35, 21.6), (108.7, 21.6), (109.1, 21.45), (109.7, 21.0),
          (109.9, 20.4), (110.2, 20.25), (110.5, 20.6), (110.4, 21.2), (111.0, 21.5), (112.0, 21.8),
          (113.0, 22.1), (113.5, 22.2), (113.6, 22.5), (114.2, 22.3), (114.9, 22.6), (115.5, 22.7),
          (115.5, 24.5), (100.0, 24.5)]
_HAINAN = [(108.6, 19.1), (108.7, 18.5), (109.5, 18.2), (110.1, 18.4), (110.5, 18.8), (111.0, 19.6),
           (110.7, 20.1), (110.2, 20.05), (109.6, 20.0), (109.2, 19.8), (108.7, 19.4)]
_HONG = [(103.4, 22.8), (104.4, 22.1), (105.2, 21.4), (105.85, 21.03), (106.2, 20.6), (106.55, 20.28)]
_BACH_DANG = [(106.45, 21.1), (106.68, 20.92), (106.86, 20.8)]
_CHAU_GIANG = [(111.4, 23.45), (112.5, 23.12), (113.26, 23.1), (113.5, 22.75), (113.6, 22.45)]

SPECS = {
    "cua_song": {
        "title": "Cửa sông Bạch Đằng",
        "sea": [[(0.0, 0.74), (0.30, 0.70), (0.52, 0.76), (0.70, 0.64), (1.0, 0.60), (1.0, 1.0), (0.0, 1.0)]],
        "land": [
            [(0.0, 0.0), (0.34, 0.0), (0.37, 0.16), (0.42, 0.30), (0.48, 0.42), (0.53, 0.56), (0.52, 0.76),
             (0.30, 0.70), (0.0, 0.74)],
            [(0.48, 0.0), (1.0, 0.0), (1.0, 0.60), (0.70, 0.64), (0.64, 0.52), (0.58, 0.38), (0.53, 0.22)],
        ],
        "mountains": [(0.10, 0.24), (0.16, 0.18), (0.22, 0.26), (0.80, 0.20), (0.87, 0.26), (0.93, 0.18)],
        "rivers": [{"path": [(0.40, 0.0), (0.43, 0.14), (0.47, 0.28), (0.53, 0.42), (0.58, 0.56), (0.62, 0.70)],
                    "w": 0.07}],
        # lòng sông = khe giữa hai bờ, tô nước và nối thẳng ra biển (chỉ dùng khi vẽ bằng draw())
        "channel": [(0.34, 0.0), (0.37, 0.16), (0.42, 0.30), (0.48, 0.42), (0.53, 0.56), (0.52, 0.76),
                    (0.70, 0.64), (0.64, 0.52), (0.58, 0.38), (0.53, 0.22), (0.48, 0.0)],
        "zones": [{"type": "stakes", "at": (0.565, 0.53), "r": 0.045, "t0": 1.5}],
        "dots": [],
        "labels": [
            {"text": "Sông Bạch Đằng", "at": (0.70, 0.40), "t0": 0.5, "size": 0.034},
            {"text": "Biển", "at": (0.30, 0.88), "t0": 0.8, "size": 0.040},
            {"text": "ký hiệu bãi cọc (ước lệ)", "at": (0.28, 0.54), "t0": 1.8, "size": 0.026},
        ],
        "leaders": [{"from": (0.39, 0.535), "to": (0.52, 0.53), "t0": 1.8}],
        "note": "Sơ đồ ước lệ, không theo tỉ lệ",
    },
    "thoi_ky": {
        "title": "Thế kỷ X – sơ đồ khái quát",
        "sea": [[(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]],
        "land": [[_p(*q) for q in _COAST], [_p(*q) for q in _HAINAN]],
        "mountains": [_p(103.2, 22.3), _p(104.0, 23.0), _p(107.6, 22.55), _p(108.6, 22.85), _p(109.6, 22.45),
                      _p(104.6, 20.2), _p(105.0, 19.4), _p(103.4, 21.0)],
        "rivers": [{"path": [_p(*q) for q in _HONG], "w": 0.010},
                   {"path": [_p(*q) for q in _BACH_DANG], "w": 0.008},
                   {"path": [_p(*q) for q in _CHAU_GIANG], "w": 0.010}],
        "zones": [],
        "dots": [{"at": _p(105.87, 21.12), "t0": 1.0}, {"at": _p(105.84, 21.02), "t0": 1.2},
                 {"at": _p(113.26, 23.12), "t0": 1.4}],
        "labels": [
            {"text": "Giao Châu", "at": _p(104.6, 21.85), "t0": 0.3, "size": 0.044},
            {"text": "Nam Hán", "at": _p(111.9, 22.35), "t0": 0.6, "size": 0.044},
            {"text": "Cổ Loa", "at": _p(106.75, 21.32), "t0": 1.0, "size": 0.026},
            {"text": "Đại La", "at": _p(105.05, 21.0), "t0": 1.2, "size": 0.026},
            {"text": "Quảng Châu", "at": _p(113.3, 23.42), "t0": 1.4, "size": 0.026},
            {"text": "Bạch Đằng", "at": _p(107.75, 20.62), "t0": 1.6, "size": 0.028},
            {"text": "Biển", "at": _p(110.6, 17.6), "t0": 0.8, "size": 0.040},
        ],
        "leaders": [{"from": _p(107.1, 20.7), "to": _p(106.86, 20.8), "t0": 1.6}],
        "note": "Khái quát, không có ranh giới hiện đại; bờ biển vẽ theo địa hình ngày nay",
    },
}


def spec(name="cua_song"):
    """Spec cho hud.tactical_map (land, mountains, rivers, marks, labels, title). hud không tô biển."""
    s = SPECS.get(name, SPECS["cua_song"])
    out = {"title": s["title"], "land": copy.deepcopy(s["land"]), "mountains": list(s["mountains"]),
           "rivers": copy.deepcopy(s["rivers"]),
           "marks": [dict(z) for z in s["zones"]],
           "labels": [dict(lb) for lb in s["labels"]] + [{"text": s["note"], "at": (0.5, 0.955), "size": 0.022}]}
    return out


# ---------------------------------------------------------------- vẽ trọn khung
def _path(ctx, pts, W, H, close=True):
    ctx.move_to(pts[0][0] * W, pts[0][1] * H)
    for x, y in pts[1:]:
        ctx.line_to(x * W, y * H)
    if close:
        ctx.close_path()


def _fade(t, t0, d=0.6):
    return max(0.0, min(1.0, (t - t0) / d))


def _label(ctx, W, H, text, at, size, a, bold=True):
    ctx.select_font_face(FONT, 0, 1 if bold else 0)
    ctx.set_font_size(H * size)
    e = ctx.text_extents(text)
    x, y = at[0] * W - e.x_advance / 2, at[1] * H
    ctx.move_to(x, y)
    ctx.text_path(text)
    ctx.set_source_rgba(0.95, 0.90, 0.76, 0.85 * a)       # quầng giấy quanh chữ cho dễ đọc trên sông/núi
    ctx.set_line_width(H * 0.008)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.stroke()
    ctx.move_to(x, y)
    ctx.set_source_rgba(INK[0], INK[1], INK[2], a)
    ctx.show_text(text)


def draw(ctx, W, H, t=0.0, preset="cua_song", a=1.0):
    """Vẽ trọn khung. Khung hẹp hơn 3:2 (vd. 9:16) thì đặt bản đồ 16:9 vào giữa, nền giấy hai đầu."""
    if W / float(H) < 1.5:
        bh = W * 9.0 / 16.0
        ctx.save()
        ctx.push_group()
        ctx.set_source_rgb(0.80, 0.70, 0.50)
        ctx.paint()
        ctx.translate(0, (H - bh) / 2.0)
        ctx.rectangle(0, 0, W, bh)
        ctx.clip()
        _draw(ctx, W, bh, t, preset, 1.0)
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(a)
        ctx.restore()
        return
    _draw(ctx, W, H, t, preset, a)


_PAPER = {}


def _paper(W, H):
    """Nền giấy cũ (gradient tròn) dựng một lần cho mỗi cỡ khung, giữ trong bộ nhớ."""
    key = (int(round(W)), int(round(H)))
    surf = _PAPER.get(key)
    if surf is None:
        if len(_PAPER) > 4:
            _PAPER.clear()
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, max(1, key[0]), max(1, key[1]))
        c = cairo.Context(surf)
        g = cairo.RadialGradient(W / 2, H / 2, H * 0.1, W / 2, H / 2, W * 0.7)
        g.add_color_stop_rgb(0, 0.93, 0.86, 0.68)
        g.add_color_stop_rgb(1, 0.72, 0.60, 0.40)
        c.set_source(g)
        c.paint()
        _PAPER[key] = surf
    return surf


def _draw(ctx, W, H, t, preset, a):
    s = SPECS.get(preset, SPECS["cua_song"])
    ctx.save()
    ctx.rectangle(0, 0, W, H)
    ctx.clip()
    grouped = a < 0.999
    if grouped:
        ctx.push_group()
    ctx.set_source_surface(_paper(W, H), 0, 0)
    ctx.paint()
    for poly in s["sea"]:                               # biển: lớp nước nhạt trên giấy
        ctx.new_path()
        _path(ctx, poly, W, H)
        ctx.set_source_rgba(SEA[0], SEA[1], SEA[2], 0.55)
        ctx.fill()
    ctx.new_path()                                      # sóng nét mảnh ngoài khơi
    for i in range(18):
        x = ((i * 0.137 + 0.05) % 0.92 + 0.04) * W
        y = (0.80 + (i * 0.061) % 0.16) * H if preset == "cua_song" else (0.70 + (i * 0.083) % 0.26) * H
        if preset == "thoi_ky" and x < 0.45 * W:
            continue
        ctx.move_to(x, y)
        ctx.curve_to(x + 8, y - 5, x + 16, y - 5, x + 24, y)
        ctx.curve_to(x + 32, y + 5, x + 40, y + 5, x + 48, y)
    ctx.set_source_rgba(0.30, 0.40, 0.44, 0.45)
    ctx.set_line_width(max(1.0, H * 0.0022))
    ctx.stroke()
    for poly in s["land"]:
        ctx.new_path()
        _path(ctx, poly, W, H)
        ctx.set_source_rgba(LAND[0], LAND[1], LAND[2], 0.92)
        ctx.fill_preserve()
        ctx.set_source_rgba(0.55, 0.62, 0.40, 0.35)
        ctx.fill_preserve()
        ctx.set_source_rgb(*LAND_EDGE)
        ctx.set_line_width(H * 0.003)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()
    ctx.new_path()
    for mx, my in s["mountains"]:
        x, y = mx * W, my * H
        ctx.move_to(x - H * 0.025, y)
        ctx.line_to(x, y - H * 0.04)
        ctx.line_to(x + H * 0.025, y)
    ctx.set_source_rgba(0.35, 0.28, 0.18, 0.8)
    ctx.set_line_width(H * 0.004)
    ctx.stroke()
    if s.get("channel"):
        ctx.new_path()
        _path(ctx, s["channel"], W, H)
        ctx.set_source_rgb(*RIVER)
        ctx.fill_preserve()
        ctx.set_source_rgb(0.30, 0.36, 0.38)
        ctx.set_line_width(H * 0.003)
        ctx.stroke()
        ctx.new_path()                                  # dòng chảy nét mảnh trong lòng sông
        for i in range(7):
            f = 0.08 + i * 0.12
            x = (0.41 + 0.20 * f) * W
            y = f * 0.72 * H
            ctx.move_to(x, y)
            ctx.line_to(x + 0.012 * W, y + 0.035 * H)
        ctx.set_source_rgba(0.88, 0.94, 0.96, 0.7)
        ctx.set_line_width(max(1.0, H * 0.0025))
        ctx.stroke()
    for r in ([] if s.get("channel") else s["rivers"]):
        ctx.new_path()
        _path(ctx, r["path"], W, H, close=False)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_width(r["w"] * H + H * 0.006)
        ctx.set_source_rgb(0.30, 0.36, 0.38)
        ctx.stroke_preserve()
        ctx.set_line_width(r["w"] * H)
        ctx.set_source_rgb(*RIVER)
        ctx.stroke()
    for z in s["zones"]:                                # ký hiệu khu bãi cọc: các vạch nhỏ trong vòng nét đứt
        k = _fade(t, z["t0"], 1.0)
        if k <= 0:
            continue
        x, y, r = z["at"][0] * W, z["at"][1] * H, z["r"] * W
        ctx.new_path()
        n = int(16 * k)
        for i in range(n):
            ang = i * 2.399
            rr = r * 0.85 * math.sqrt((i + 0.5) / 16)
            cx, cy = x + math.cos(ang) * rr, y + math.sin(ang) * rr * 0.55
            ctx.move_to(cx, cy + H * 0.008)
            ctx.line_to(cx + H * 0.002, cy - H * 0.010)
        ctx.set_source_rgba(0.25, 0.12, 0.05, k)
        ctx.set_line_width(H * 0.0035)
        ctx.stroke()
        ctx.new_path()
        ctx.save()
        ctx.translate(x, y)
        ctx.scale(1.0, 0.55)
        ctx.arc(0, 0, r, 0, math.tau)
        ctx.restore()
        ctx.set_dash([H * 0.008, H * 0.006])
        ctx.set_source_rgba(0.25, 0.12, 0.05, 0.8 * k)
        ctx.set_line_width(H * 0.0025)
        ctx.stroke()
        ctx.set_dash([])
    for ld in s["leaders"]:
        k = _fade(t, ld["t0"])
        if k > 0:
            ctx.new_path()
            ctx.move_to(ld["from"][0] * W, ld["from"][1] * H)
            ctx.line_to(ld["to"][0] * W, ld["to"][1] * H)
            ctx.set_source_rgba(INK[0], INK[1], INK[2], 0.7 * k)
            ctx.set_line_width(H * 0.0022)
            ctx.stroke()
    for d in s["dots"]:
        k = _fade(t, d["t0"])
        if k > 0:
            ctx.new_path()
            ctx.arc(d["at"][0] * W, d["at"][1] * H, H * 0.008, 0, math.tau)
            ctx.set_source_rgba(0.45, 0.10, 0.05, k)
            ctx.fill_preserve()
            ctx.set_source_rgba(0.95, 0.90, 0.76, k)
            ctx.set_line_width(H * 0.002)
            ctx.stroke()
    for lb in s["labels"]:
        k = _fade(t, lb.get("t0", 0.0))
        if k > 0:
            _label(ctx, W, H, lb["text"], lb["at"], lb.get("size", 0.03), k)
    _label(ctx, W, H, s["title"], (0.5, 0.09), 0.05, 1.0)
    _label(ctx, W, H, s["note"], (0.5, 0.955), 0.022, _fade(t, 0.4), bold=False)
    ctx.new_path()
    ctx.rectangle(H * 0.02, H * 0.02, W - H * 0.04, H - H * 0.04)
    ctx.set_source_rgb(0.35, 0.22, 0.10)
    ctx.set_line_width(H * 0.006)
    ctx.stroke()
    if grouped:
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(a)
    ctx.restore()
