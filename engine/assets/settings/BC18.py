# -*- coding: utf-8 -*-
"""BC18 – Thành Tống Bình – Đại La (fortress). Bối cảnh cắt giấy 2D, 4 lớp thị sai.

Chỉ dùng math, random.Random(seed) và cairo. Không đọc file, không mạng, không chữ Latin.
Hệ tọa độ tham chiếu 1280x720 (ref), co giãn theo H. 1 m máy quay = 6 đơn vị ref × parallax.
"""
import math
import random

import cairo

META = {"id": "BC18", "ten": "Thành Tống Bình – Đại La", "layers": ["sky", "far", "mid", "near"]}

REF_H = 720.0
PERIOD = 1400.0
REF_PER_M = 6.0
PARALLAX = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}
OUTLINE = (0.10, 0.07, 0.05)
HORIZON = 460.0
WALL_TOP, WALL_BASE = 300.0, 440.0
RIVER_Y0, RIVER_Y1 = 440.0, 468.0
GROUND_Y = 600.0

TRAN_RED = (0xB7 / 255, 0x1C / 255, 0x1C / 255)   # mau_co kit K15
TRAN_GOLD = (0xFF / 255, 0xC1 / 255, 0x07 / 255)  # mau_vien kit K15


def _hex(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _sh(c, k):
    return tuple(min(1.0, max(0.0, v * k)) for v in c)


def _set(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _poly(ctx, pts, c, a=1.0, outline=False, lw=1.6):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _set(ctx, c, a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _set(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _rect(ctx, x, y, w, h, c, a=1.0, outline=False, lw=1.6):
    _poly(ctx, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], c, a, outline, lw)


def _circ(ctx, x, y, r, c, a=1.0):
    ctx.arc(x, y, r, 0, math.tau)
    _set(ctx, c, a)
    ctx.fill()


def _line(ctx, p, q, w, c, a=1.0):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(w)
    _set(ctx, c, a)
    ctx.move_to(*p)
    ctx.line_to(*q)
    ctx.stroke()


# ---------------------------------------------------------------- dữ liệu cố định
_rng = random.Random(18)
CLOUDS = [(_rng.uniform(0, 1280), _rng.uniform(40, 190), _rng.uniform(0.7, 1.4), _rng.uniform(4, 9))
          for _ in range(7)]
STARS = [(_rng.uniform(0, 1280), _rng.uniform(10, 300), _rng.uniform(0, math.tau)) for _ in range(60)]
TREES = [(_rng.uniform(40, PERIOD - 40), _rng.uniform(0.8, 1.25), _rng.randint(0, 2)) for _ in range(12)]
BLADES = [(x, _rng.uniform(6, 16), _rng.uniform(-0.35, 0.35), _rng.uniform(0.85, 1.1))
          for x in range(0, int(PERIOD), 9)]
RIPPLES = [(_rng.uniform(0, PERIOD), _rng.uniform(0, math.tau)) for _ in range(18)]
BAMBOO = [(_rng.uniform(10, 150), _rng.uniform(200, 320), _rng.uniform(0.9, 1.15)) for _ in range(3)] + \
         [(_rng.uniform(1260, 1390), _rng.uniform(200, 320), _rng.uniform(0.9, 1.15)) for _ in range(3)]
REED_X = [(_rng.uniform(0, PERIOD), _rng.uniform(0.9, 1.2)) for _ in range(10)]

TOD = {
    "dawn":    dict(top=_hex("#5F6C9E"), bot=_hex("#F4B48A"), sun=_hex("#FFB36B"), alt=0.30, sx=0.08,
                    sl=2.2, light=0.80, tint=_hex("#FFB58A"), moon=False, haze=_hex("#E9B8A0")),
    "morning": dict(top=_hex("#4F86C0"), bot=_hex("#CFE6F2"), sun=_hex("#FFF3D0"), alt=0.55, sx=0.25,
                    sl=0.9, light=1.00, tint=_hex("#FFF0D0"), moon=False, haze=_hex("#CFE3EA")),
    "noon":    dict(top=_hex("#3F7FD0"), bot=_hex("#BFE0F5"), sun=_hex("#FFFFF0"), alt=0.92, sx=0.50,
                    sl=0.25, light=1.06, tint=_hex("#FFFFFF"), moon=False, haze=_hex("#C9E4F2")),
    "dusk":    dict(top=_hex("#3A2F5C"), bot=_hex("#F08A4B"), sun=_hex("#FF8A3A"), alt=0.30, sx=0.92,
                    sl=2.0, light=0.78, tint=_hex("#FF9A6A"), moon=False, haze=_hex("#D98C6E")),
    "night":   dict(top=_hex("#050814"), bot=_hex("#1A2540"), sun=None, alt=0.0, sx=0.5,
                    sl=0.0, light=0.36, tint=_hex("#8FA8D8"), moon=True, haze=_hex("#2A3556")),
}


def _far_h(x):
    u = math.tau * x / PERIOD
    return 110 + 38 * math.sin(2 * u + 1.3) + 18 * math.sin(5 * u + 0.4) + 6 * math.sin(13 * u)


def _st(tod, t, cam_x=0.0):
    p = TOD.get(tod, TOD["morning"])
    dirn = -(p["sx"] - 0.5) * 2.0
    return dict(p=p, t=t, dirn=dirn, night=(tod == "night"),
                lit=_sh(_mix(_hex("#FFFFFF"), p["tint"], 0.35), p["light"]))


def _dx(st, h):
    return h * st["p"]["sl"] * st["dirn"] * 0.6


def _shadow(ctx, st, base_pts, h, extra=1.0):
    """Bóng đổ dài trên mặt đất; đậm hơn để đọc được nguồn sáng."""
    if st["night"]:
        return
    dx = _dx(st, h)
    a = min(0.6, (0.46 if st["p"]["alt"] > 0.3 else 0.36) * extra)
    pts = base_pts + [(x + dx, y) for (x, y) in reversed(base_pts)]
    _poly(ctx, pts, (0.10, 0.07, 0.05), a)


# ---------------------------------------------------------------- bầu trời
def _sky(ctx, Wr, Hr, st):
    p, t = st["p"], st["t"]
    g = cairo.LinearGradient(0, 0, 0, HORIZON)
    g.add_color_stop_rgb(0.0, *p["top"])
    g.add_color_stop_rgb(1.0, *p["bot"])
    ctx.rectangle(0, 0, Wr, HORIZON + 40)
    ctx.set_source(g)
    ctx.fill()
    if st["night"]:
        for x, y, ph in STARS:
            a = 0.45 + 0.4 * math.sin(t * 2.0 + ph)
            _circ(ctx, x % Wr, y, 1.3, (0.95, 0.95, 1.0), a)
        _circ(ctx, 1020, 120, 46, (0.95, 0.96, 0.85), 0.10)
        _circ(ctx, 1020, 120, 30, (0.95, 0.96, 0.88), 0.95)
    elif p["sun"] is not None:
        sx = p["sx"] * Wr
        sy = HORIZON - p["alt"] * 380
        glow = cairo.RadialGradient(sx, sy, 8, sx, sy, 150)
        glow.add_color_stop_rgba(0, *p["sun"], 0.5)
        glow.add_color_stop_rgba(1, *p["sun"], 0.0)
        ctx.arc(sx, sy, 150, 0, math.tau)
        ctx.set_source(glow)
        ctx.fill()
        _circ(ctx, sx, sy, 30, p["sun"], 1.0)
        _circ(ctx, sx, sy, 30, (1, 1, 1), 0.25)
    for cx, cy, s, spd in CLOUDS:
        x = (cx + t * spd) % (Wr + 300) - 150
        cc = _mix((1, 1, 1), p["haze"], 0.25 if not st["night"] else 0.7)
        for dx, dy, r in ((0, 0, 22), (24, -8, 28), (50, 0, 20), (-22, 4, 16)):
            _circ(ctx, x + dx * s, cy + dy * s, r * s, cc, 0.85)


# ---------------------------------------------------------------- núi xa
def _far(ctx, Wr, Hr, st):
    p = st["p"]
    hz = p["haze"]
    base_col = _mix(_hex("#4F6E62"), hz, 0.35)
    if st["night"]:
        base_col = _mix(_hex("#1E2A40"), hz, 0.4)
    pts = [(x, 380 - _far_h(x)) for x in range(-20, int(PERIOD) + 40, 28)]
    _poly(ctx, pts + [(PERIOD + 40, HORIZON + 30), (-20, HORIZON + 30)], base_col, 1.0)
    if p["alt"] < 0.35 and not st["night"]:
        g = cairo.LinearGradient(0, 300, 0, HORIZON)
        g.add_color_stop_rgba(0, *hz, 0.0)
        g.add_color_stop_rgba(1, *hz, 0.5)
        ctx.rectangle(-20, 300, PERIOD + 40, HORIZON - 300)
        ctx.set_source(g)
        ctx.fill()


# ---------------------------------------------------------------- cây
def _tree(ctx, x, s, kind, col, st):
    trunk = _sh(_hex("#5A4030"), 0.9)
    _shadow(ctx, st, [(x - 20 * s, 300), (x + 20 * s, 300)], 60 * s, 0.5)
    _rect(ctx, x - 4 * s, 262, 8 * s, 38 * s, trunk)
    if kind == 0:   # cây tán tròn xếp lớp
        for dx, dy, r in ((0, 0, 40), (-28, 10, 28), (30, 8, 30), (4, -22, 28)):
            _circ(ctx, x + dx * s, 258 + dy * s, r * s, col)
        _circ(ctx, x + 10 * s, 252 * s + 20, 14 * s, _sh(col, 1.12), 0.5)
    elif kind == 1:  # cây thông/tam giác phân tầng
        for i in range(3):
            y = 290 - i * 30
            w = (54 - i * 12) * s
            _poly(ctx, [(x - w, y), (x + w, y), (x, y - 44 * s)], _sh(col, 0.85 + 0.1 * i))
    else:            # cây tán dẹt rộng
        _poly(ctx, [(x - 58 * s, 272), (x - 30 * s, 238), (x + 10 * s, 240), (x + 60 * s, 270)], col)
        _circ(ctx, x - 10 * s, 250, 26 * s, _sh(col, 1.1), 0.7)


# ---------------------------------------------------------------- thành (mid)
def _mid(ctx, st):
    p, t = st["p"], st["t"]
    lit_wall = _sh(_mix(_hex("#B08458"), p["tint"], 0.25), p["light"])
    dark_wall = _sh(_hex("#6E4B33"), p["light"] * 0.7 if not st["night"] else 0.6)
    tree_base = _sh(_hex("#3E6B3A"), p["light"] * (0.6 if st["night"] else 1.0))
    for x, s, kind in TREES:
        _tree(ctx, x, s, kind, tree_base, st)
    g = cairo.LinearGradient(0, 0, PERIOD, 0)
    mid_c = _mix(lit_wall, dark_wall, 0.4)
    if st["dirn"] >= 0:
        g.add_color_stop_rgb(0.0, *lit_wall); g.add_color_stop_rgb(0.55, *mid_c); g.add_color_stop_rgb(1.0, *dark_wall)
    else:
        g.add_color_stop_rgb(0.0, *dark_wall); g.add_color_stop_rgb(0.45, *mid_c); g.add_color_stop_rgb(1.0, *lit_wall)
    ctx.rectangle(0, WALL_TOP, PERIOD, WALL_BASE - WALL_TOP)
    ctx.set_source(g)
    ctx.fill()
    # gạch/đất nện theo hàng so le
    for row, y in enumerate(range(int(WALL_TOP) + 14, int(WALL_BASE) - 16, 14)):
        off = 0 if row % 2 == 0 else 22
        for x in range(-off, int(PERIOD), 44):
            _line(ctx, (x, y), (x, y + 14), 1.0, (0.35, 0.22, 0.12), 0.35)
        _line(ctx, (0, y), (PERIOD, y + 1), 1.0, (0.35, 0.22, 0.12), 0.28)
    # chân đá xếp
    _rect(ctx, 0, WALL_BASE - 22, PERIOD, 22, _sh(_hex("#8A8580"), p["light"] * (0.55 if st["night"] else 1)))
    for x in range(0, int(PERIOD), 56):
        _line(ctx, (x, WALL_BASE - 22), (x, WALL_BASE), 1.0, OUTLINE, 0.5)
    # mép tường và lỗ châu mai (có khối bóng bên dưới)
    _rect(ctx, 0, WALL_TOP - 14, PERIOD, 14, _sh(lit_wall, 1.05))
    for x in range(0, int(PERIOD), 30):
        _rect(ctx, x + 4, WALL_TOP - 24, 14, 10, _sh(lit_wall, 1.02), outline=True, lw=1.2)
        _rect(ctx, x + 4, WALL_TOP - 14, 14, 3, (0.1, 0.07, 0.05), 0.35 if not st["night"] else 0.0)
    _rect(ctx, 0, WALL_TOP, PERIOD, 8, (0.1, 0.07, 0.05), 0.22 if not st["night"] else 0.0)
    _shadow(ctx, st, [(0, WALL_BASE), (PERIOD, WALL_BASE)], 140, 0.45)

    # cổng Đại La (x = 700): mái cong hai tầng, bậc đá và trụ cổng
    gx = 700
    _shadow(ctx, st, [(gx - 70, WALL_BASE), (gx + 70, WALL_BASE)], 190, 0.9)
    _rect(ctx, gx - 72, 352, 144, 12, _sh(_hex("#7F7A72"), p["light"]), outline=True, lw=1.2)
    for i in range(3):
        _rect(ctx, gx - 66 + i * 3, 364 + i * 12, 132 - i * 6, 12, _sh(_hex("#8A8580"), p["light"] * (0.9 + 0.05 * i)), outline=True, lw=1.0)
    ctx.move_to(gx - 60, WALL_BASE); ctx.line_to(gx - 60, 380)
    ctx.arc(gx, 380, 60, math.pi, 2 * math.pi); ctx.line_to(gx + 60, WALL_BASE); ctx.close_path()
    _set(ctx, (0.12, 0.09, 0.07)); ctx.fill()
    _poly(ctx, [(gx - 66, 380), (gx - 56, 380), (gx - 56, 440), (gx - 66, 440)], _sh(_hex("#8A8580"), p["light"]), outline=True, lw=1.2)
    _poly(ctx, [(gx + 56, 380), (gx + 66, 380), (gx + 66, 440), (gx + 56, 440)], _sh(_hex("#8A8580"), p["light"]), outline=True, lw=1.2)
    if st["night"]:
        _circ(ctx, gx, 404, 40, (1.0, 0.75, 0.35), 0.25)
    wood = _sh(_hex("#8B5A2B"), p["light"])
    roof = _sh(_hex("#3A3530"), p["light"])
    _rect(ctx, gx - 72, 250, 144, 52, wood, outline=True)
    for x in (gx - 40, gx - 4, gx + 32):
        _rect(ctx, x, 262, 8, 14, (0.10, 0.08, 0.06), 0.9)
    # mái cong hai tầng
    for (y0, half) in ((238, 102), (212, 58)):
        ctx.move_to(gx - half, y0 + 24)
        ctx.curve_to(gx - half * 0.5, y0 + 12, gx - half * 0.2, y0 + 4, gx, y0 + 2)
        ctx.curve_to(gx + half * 0.2, y0 + 4, gx + half * 0.5, y0 + 12, gx + half, y0 + 24)
        ctx.line_to(gx + half - 12, y0 + 24)
        ctx.curve_to(gx + half * 0.5, y0 + 20, gx - half * 0.5, y0 + 20, gx - half + 12, y0 + 24)
        ctx.close_path()
        _set(ctx, roof); ctx.fill_preserve(); ctx.set_line_width(1.6); _set(ctx, OUTLINE); ctx.stroke()
        _rect(ctx, gx - half + 8, y0 + 22, 2 * half - 16, 3, TRAN_GOLD, 0.6)
    if st["night"]:
        for x in (gx - 40, gx + 32):
            _circ(ctx, x + 4, 270, 16, (1.0, 0.8, 0.4), 0.22)
    # đèn lồng đỏ treo hai bên cổng
    for lx in (gx - 84, gx + 84):
        _line(ctx, (lx, 262), (lx, 276), 1.2, OUTLINE, 0.8)
        _circ(ctx, lx, 284, 7, TRAN_RED, 1.0)
        _circ(ctx, lx, 284, 11, (1.0, 0.8, 0.4), 0.18 if not st["night"] else 0.55)
    # cờ Trần viền vàng
    for px in (gx - 96, gx + 96):
        _line(ctx, (px, 262), (px, 150), 3, _sh(_hex("#5D4037"), 1.0))
        w = math.sin(t * 3.0 + px) * 6
        pts = [(px, 160), (px + 44, 166 + w), (px + 42, 200 - w), (px, 196)]
        _poly(ctx, pts, TRAN_RED, outline=True, lw=1.2)
        _poly(ctx, [(px + 1, 163), (px + 40, 168 + w), (px + 40, 170 + w), (px + 1, 165)], TRAN_GOLD, 0.95)
    # chòi canh: hai tầng mái ngói
    for wx in (240, 1080):
        _rect(ctx, wx - 14, 200, 28, 100, wood, outline=True)
        _poly(ctx, [(wx - 28, 204), (wx + 28, 204), (wx + 20, 192), (wx - 20, 192)], roof, outline=True, lw=1.2)
        _poly(ctx, [(wx - 22, 192), (wx + 22, 192), (wx, 172)], roof, outline=True, lw=1.2)
        _shadow(ctx, st, [(wx - 14, WALL_BASE), (wx + 14, WALL_BASE)], 110, 0.7)
    # giá binh khí, trống và thần công (đạo cụ)
    rx = 800
    _line(ctx, (rx, 400), (rx, 448), 3, _sh(_hex("#5D4037"), 1.0))
    _line(ctx, (rx + 14, 400), (rx + 14, 448), 3, _sh(_hex("#5D4037"), 1.0))
    for i in range(3):
        _line(ctx, (rx - 4 + i * 8, 404), (rx - 4 + i * 8, 352), 1.6, (0.75, 0.75, 0.78))
    _poly(ctx, [(rx + 30, 452), (rx + 58, 452), (rx + 62, 430), (rx + 34, 430)], _sh(_hex("#5D4037"), 1.0), outline=True, lw=1.2)
    _rect(ctx, rx + 30, 425, 32, 6, TRAN_RED, 0.95, outline=True, lw=1.0)
    _rect(ctx, 960, 436, 40, 14, _sh(_hex("#3A3530"), p["light"]), outline=True, lw=1.2)
    _circ(ctx, 1000, 443, 5, _sh(_hex("#3A3530"), p["light"] * 1.2))
    # sông Tô Lịch
    _rect(ctx, 0, RIVER_Y0, PERIOD, RIVER_Y1 - RIVER_Y0, _sh(_hex("#4F7C8A"), p["light"]))
    if not st["night"]:
        glit = p["sun"] or (1, 1, 1)
        for x, ph in RIPPLES:
            a = 0.25 + 0.2 * math.sin(t * 2 + ph)
            _line(ctx, (x, 452 + (ph % 1) * 8), (x + 26, 452 + (ph % 1) * 8), 1.2, glit, a * 0.6)
    # bờ đất: phủ kín đến đáy khung (sửa dải đen hở)
    _rect(ctx, 0, RIVER_Y1, PERIOD, 720 - RIVER_Y1, _sh(_hex("#A88B5E"), p["light"]))
    _rect(ctx, 0, 500, PERIOD, 22, _sh(_hex("#8E7048"), p["light"]), 0.8)
    # bia đá trên bệ rùa
    sx = 520
    _shadow(ctx, st, [(sx - 14, 472), (sx + 20, 472)], 60, 0.7)
    _poly(ctx, [(sx - 22, 480), (sx + 22, 480), (sx + 16, 468), (sx - 16, 468)], _sh(_hex("#7F7A72"), p["light"]), outline=True)
    _circ(ctx, sx - 16, 476, 5, _sh(_hex("#7F7A72"), p["light"]))
    _poly(ctx, [(sx - 12, 468), (sx + 12, 468), (sx + 12, 418), (sx, 404), (sx - 12, 418)],
          _sh(_hex("#9A958C"), p["light"]), outline=True)
    _line(ctx, (sx - 4, 422), (sx - 4, 456), 1.2, OUTLINE, 0.5)
    for x in range(40, int(PERIOD), 180):
        _rect(ctx, x, 484, 4, 22, _sh(_hex("#6D4C30"), p["light"]), outline=True, lw=1.0)


# ---------------------------------------------------------------- tiền cảnh (near)
def _near(ctx, st):
    p, t = st["p"], st["t"]
    gcol = _sh(_hex("#5E8A3A"), p["light"] * (0.45 if st["night"] else 1.0))
    dcol = _sh(_hex("#3D5E28"), p["light"] * (0.45 if st["night"] else 1.0))
    _rect(ctx, 0, 620, PERIOD, 100, dcol)
    for x, h, lean, k in BLADES:
        base = 652 + (x % 7)
        _line(ctx, (x, base), (x + lean * h * 2, base - h * 1.2 * k), 1.6, gcol, 0.95)
    for x, top, s in BAMBOO:
        sway = math.sin(t * 0.8 + x) * 3
        _line(ctx, (x, 720), (x + sway, top * s), 7, _sh(_hex("#3E6B3A"), p["light"]))
        for j in range(4):
            y = 720 - j * 90
            _line(ctx, (x + sway, y), (x + sway + 8, y - 4), 1.8, _sh(_hex("#2E5A2B"), p["light"]))
        for j in range(5):
            yy = top * s + 14 * j
            _line(ctx, (x + sway, yy), (x + sway - 26, yy - 10), 3, _sh(_hex("#4F8A46"), p["light"]))
            _line(ctx, (x + sway, yy), (x + sway + 24, yy - 9), 3, _sh(_hex("#4F8A46"), p["light"]))
    for x, s in REED_X:
        _line(ctx, (x, 660), (x + 3, 600 - 20 * s), 2.2, _sh(_hex("#8BA060"), p["light"]), 0.9)
    for x, y, r in ((200, 705, 14), (1120, 712, 18)):
        _circ(ctx, x, y, r, _sh(_hex("#6F6A62"), p["light"]))


# ---------------------------------------------------------------- điều phối
def _tiles(ctx, Wr, shift, fn, st):
    """Chỉ vẽ tile giao với khung nhìn [0, Wr] (cull)."""
    k0 = int(math.floor(-shift / PERIOD)) - 1
    k1 = int(math.ceil((Wr - shift) / PERIOD)) + 1
    for k in range(k0, k1 + 1):
        left = shift + k * PERIOD
        if left > Wr or left + PERIOD < 0:
            continue
        ctx.save()
        ctx.translate(left, 0)
        fn(ctx, st)
        ctx.restore()


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC18. layer: sky|far|mid|near|all; cam_x (m) cho thị sai; tod: giờ trong ngày."""
    k = H / REF_H
    Wr = W / k
    st = _st(tod, t, cam_x)
    ctx.save()
    ctx.scale(k, k)
    layers = META["layers"] if layer == "all" else [layer]
    for name in layers:
        shift = -cam_x * REF_PER_M * PARALLAX.get(name, 0.0)
        if name == "sky":
            _sky(ctx, Wr, REF_H, st)
        elif name == "far":
            _tiles(ctx, Wr, shift, lambda c, s: _far(c, PERIOD, REF_H, s), st)
        elif name == "mid":
            _tiles(ctx, Wr, shift, _mid, st)
        elif name == "near":
            _tiles(ctx, Wr, shift, _near, st)
    ctx.restore()
