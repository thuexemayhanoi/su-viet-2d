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

TRAN_RED = (0xB7 / 255, 0x1C / 255, 0x1C / 255)
TRAN_GOLD = (0xFF / 255, 0xC1 / 255, 0x07 / 255)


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


def _multi(ctx, segs, w, c, a=1.0):
    """Nhiều đoạn thẳng trong một lần stroke (nhanh)."""
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(w)
    _set(ctx, c, a)
    for p, q in segs:
        ctx.move_to(*p)
        ctx.line_to(*q)
    ctx.stroke()


_rng = random.Random(18)
CLOUDS = [(_rng.uniform(0, 1280), _rng.uniform(40, 190), _rng.uniform(0.7, 1.4), _rng.uniform(4, 9))
          for _ in range(7)]
STARS = [(_rng.uniform(0, 1280), _rng.uniform(10, 300), _rng.uniform(0, math.tau)) for _ in range(60)]
TREES = [(_rng.uniform(40, PERIOD - 40), _rng.uniform(0.9, 1.4), _rng.randint(0, 2)) for _ in range(11)]
BLADES = [(x, _rng.uniform(6, 16), _rng.uniform(-0.35, 0.35), _rng.uniform(0.85, 1.1))
          for x in range(0, int(PERIOD), 11)]
RIPPLES = [(_rng.uniform(0, PERIOD), _rng.uniform(0, math.tau)) for _ in range(18)]
BAMBOO = [(_rng.uniform(10, 150), _rng.uniform(200, 320), _rng.uniform(0.9, 1.15)) for _ in range(3)] + \
         [(_rng.uniform(1260, 1390), _rng.uniform(200, 320), _rng.uniform(0.9, 1.15)) for _ in range(3)]
REED_X = [(_rng.uniform(0, PERIOD), _rng.uniform(0.9, 1.2)) for _ in range(10)]

TOD = {
    "dawn":    dict(top=_hex("#5F6C9E"), bot=_hex("#F4B48A"), sun=_hex("#FFB36B"), alt=0.30, sx=0.08,
                    sl=2.2, light=0.80, tint=_hex("#FFB58A"), haze=_hex("#E9B8A0")),
    "morning": dict(top=_hex("#4F86C0"), bot=_hex("#CFE6F2"), sun=_hex("#FFF3D0"), alt=0.55, sx=0.25,
                    sl=0.9, light=1.00, tint=_hex("#FFF0D0"), haze=_hex("#CFE3EA")),
    "noon":    dict(top=_hex("#3F7FD0"), bot=_hex("#BFE0F5"), sun=_hex("#FFFFF0"), alt=0.92, sx=0.50,
                    sl=0.25, light=1.06, tint=_hex("#FFFFFF"), haze=_hex("#C9E4F2")),
    "dusk":    dict(top=_hex("#3A2F5C"), bot=_hex("#F08A4B"), sun=_hex("#FF8A3A"), alt=0.30, sx=0.92,
                    sl=2.0, light=0.78, tint=_hex("#FF9A6A"), haze=_hex("#D98C6E")),
    "night":   dict(top=_hex("#050814"), bot=_hex("#1A2540"), sun=None, alt=0.0, sx=0.5,
                    sl=0.0, light=0.36, tint=_hex("#8FA8D8"), haze=_hex("#2A3556")),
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
    if st["night"]:
        return
    dx = _dx(st, h)
    a = min(0.65, (0.52 if st["p"]["alt"] > 0.3 else 0.42) * extra)
    pts = base_pts + [(x + dx, y) for (x, y) in reversed(base_pts)]
    _poly(ctx, pts, (0.08, 0.06, 0.05), a)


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
            _circ(ctx, x % Wr, y, 1.3, (0.95, 0.95, 1.0), 0.45 + 0.4 * math.sin(t * 2.0 + ph))
        _circ(ctx, 1020, 120, 46, (0.95, 0.96, 0.85), 0.10)
        _circ(ctx, 1020, 120, 30, (0.95, 0.96, 0.88), 0.95)
        _circ(ctx, 1030, 114, 6, (0.8, 0.82, 0.74), 0.5)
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
        sd = _sh(cc, 0.82)
        for dx, dy, r in ((0, 0, 22), (24, -8, 28), (50, 0, 20), (-22, 4, 16)):
            _circ(ctx, x + dx * s, cy + dy * s + 5 * s, r * s * 0.9, sd, 0.8)
        for dx, dy, r in ((0, 0, 22), (24, -8, 28), (50, 0, 20), (-22, 4, 16)):
            _circ(ctx, x + dx * s, cy + dy * s, r * s, cc, 0.85)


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


def _tree(ctx, x, s, kind, col, st):
    trunk = _sh(_hex("#5A4030"), 0.9 * st["p"]["light"] * (0.6 if st["night"] else 1))
    _shadow(ctx, st, [(x - 20 * s, 300), (x + 20 * s, 300)], 70 * s, 0.6)
    _rect(ctx, x - 4 * s, 262, 8 * s, 38 * s, trunk, outline=True, lw=1.0)
    hs = -1 if st["dirn"] >= 0 else 1
    dk, hi = _sh(col, 0.68), _sh(_mix(col, st["lit"], 0.25), 1.18)
    if kind == 0:
        cr = ((0, 0, 40), (-28, 10, 28), (30, 8, 30), (4, -22, 28))
        for dx, dy, r in cr:
            _circ(ctx, x + dx * s, 258 + dy * s, r * s, OUTLINE, 0.9)
        for dx, dy, r in cr:
            _circ(ctx, x + dx * s, 258 + dy * s, r * s - 1.5, dk)
        for dx, dy, r in cr:
            _circ(ctx, x + dx * s + hs * 6 * s, 258 + dy * s - 5 * s, r * s * 0.78, col)
        _circ(ctx, x + hs * 16 * s, 240 * s + 20, 14 * s, hi, 0.65)
    elif kind == 1:
        for i in range(3):
            y = 290 - i * 30
            w = (54 - i * 12) * s
            _poly(ctx, [(x - w, y), (x + w, y), (x, y - 44 * s)], _sh(col, 0.85 + 0.1 * i), outline=True, lw=1.2)
            side = [(x, y - 44 * s), (x - hs * w, y), (x, y)] if hs > 0 else [(x, y - 44 * s), (x + w, y), (x, y)]
            _poly(ctx, [(x, y - 44 * s), (x + hs * -w * -1, y) if False else (x + w * (1 if hs > 0 else -1), y), (x, y)], dk, 0.55)
    else:
        _poly(ctx, [(x - 58 * s, 272), (x - 30 * s, 238), (x + 10 * s, 240), (x + 60 * s, 270)], col, outline=True, lw=1.2)
        _poly(ctx, [(x - 58 * s, 272), (x + 60 * s, 270), (x + 40 * s, 258), (x - 40 * s, 260)], dk, 0.6)
        _circ(ctx, x + hs * 12 * s, 250, 26 * s, hi, 0.6)


def _mid(ctx, st):
    p, t = st["p"], st["t"]
    L = p["light"]
    night = st["night"]
    lit_wall = _sh(_mix(_hex("#B08458"), p["tint"], 0.25), L)
    dark_wall = _sh(_hex("#6E4B33"), L * 0.7 if not night else 0.6)
    tree_base = _sh(_hex("#3E6B3A"), L * (0.6 if night else 1.0))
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
    # gạch so le: gom thành vài nét
    vs, hsg = [], []
    for row, y in enumerate(range(int(WALL_TOP) + 14, int(WALL_BASE) - 16, 14)):
        off = 0 if row % 2 == 0 else 22
        for x in range(-off, int(PERIOD), 44):
            vs.append(((x, y), (x, y + 14)))
        hsg.append(((0, y), (PERIOD, y + 1)))
    _multi(ctx, vs, 1.0, (0.35, 0.22, 0.12), 0.35)
    _multi(ctx, hsg, 1.0, (0.35, 0.22, 0.12), 0.28)
    # chân đá
    _rect(ctx, 0, WALL_BASE - 22, PERIOD, 22, _sh(_hex("#8A8580"), L * (0.55 if night else 1)))
    _multi(ctx, [((x, WALL_BASE - 22), (x, WALL_BASE)) for x in range(0, int(PERIOD), 56)], 1.0, OUTLINE, 0.5)
    _rect(ctx, 0, WALL_BASE - 24, PERIOD, 3, (0.05, 0.04, 0.03), 0.3)
    # mép tường + lỗ châu mai: một path
    _rect(ctx, 0, WALL_TOP - 14, PERIOD, 14, _sh(lit_wall, 1.05))
    ml = _sh(lit_wall, 1.02)
    for x in range(0, int(PERIOD), 30):
        ctx.rectangle(x + 4, WALL_TOP - 24, 14, 10)
    _set(ctx, ml); ctx.fill_preserve(); ctx.set_line_width(1.2); _set(ctx, OUTLINE); ctx.stroke()
    for x in range(0, int(PERIOD), 30):
        ctx.rectangle(x + 4, WALL_TOP - 14, 14, 3)
    _set(ctx, OUTLINE, 0.35 if not night else 0.0); ctx.fill()
    # vệt bóng mép tường đổ xuống mặt tường
    sg = cairo.LinearGradient(0, WALL_TOP, 0, WALL_TOP + 26)
    sg.add_color_stop_rgba(0, 0.1, 0.07, 0.05, 0.38)
    sg.add_color_stop_rgba(1, 0.1, 0.07, 0.05, 0.0)
    ctx.rectangle(0, WALL_TOP, PERIOD, 26); ctx.set_source(sg); ctx.fill()
    _shadow(ctx, st, [(0, WALL_BASE), (PERIOD, WALL_BASE)], 140, 0.45)

    gx = 700
    _shadow(ctx, st, [(gx - 70, WALL_BASE), (gx + 70, WALL_BASE)], 190, 0.9)
    stone = _sh(_hex("#8A8580"), L)
    _rect(ctx, gx - 72, 352, 144, 12, _sh(_hex("#7F7A72"), L), outline=True, lw=1.2)
    for i in range(3):
        _rect(ctx, gx - 66 + i * 3, 364 + i * 12, 132 - i * 6, 12, _sh(_hex("#8A8580"), L * (0.9 + 0.05 * i)), outline=True, lw=1.0)
    ctx.move_to(gx - 60, WALL_BASE); ctx.line_to(gx - 60, 380)
    ctx.arc(gx, 380, 60, math.pi, 2 * math.pi); ctx.line_to(gx + 60, WALL_BASE); ctx.close_path()
    _set(ctx, (0.12, 0.09, 0.07)); ctx.fill()
    # cánh cổng gỗ hé với đinh tán
    _rect(ctx, gx - 52, 400, 104, 40, _sh(_hex("#4A3020"), L * 0.8), 0.9)
    _multi(ctx, [((gx + i * 17, 400), (gx + i * 17, 440)) for i in range(-3, 4)], 1.2, OUTLINE, 0.6)
    for pp in ((gx - 66, 380, 56), (gx + 56, 380, 66)):
        _poly(ctx, [(pp[0], 380), (pp[2] if pp[0] < gx else pp[2], 380), (pp[2], 440), (pp[0], 440)], stone, outline=True, lw=1.2)
    if night:
        _circ(ctx, gx, 404, 40, (1.0, 0.75, 0.35), 0.25)
    wood = _sh(_hex("#8B5A2B"), L)
    roof = _sh(_hex("#3A3530"), L)
    _rect(ctx, gx - 72, 250, 144, 52, wood, outline=True)
    # mặt tối bên phía khuất sáng
    sx0 = gx - 72 if st["dirn"] < 0 else gx + 20
    _rect(ctx, sx0, 250, 52, 52, (0.1, 0.07, 0.05), 0.22)
    for x in (gx - 40, gx - 4, gx + 32):
        _rect(ctx, x, 262, 8, 14, (0.10, 0.08, 0.06), 0.9)
    for (y0, half) in ((238, 102), (212, 58)):
        ctx.move_to(gx - half, y0 + 24)
        ctx.curve_to(gx - half * 0.5, y0 + 12, gx - half * 0.2, y0 + 4, gx, y0 + 2)
        ctx.curve_to(gx + half * 0.2, y0 + 4, gx + half * 0.5, y0 + 12, gx + half, y0 + 24)
        ctx.line_to(gx + half - 12, y0 + 24)
        ctx.curve_to(gx + half * 0.5, y0 + 20, gx - half * 0.5, y0 + 20, gx - half + 12, y0 + 24)
        ctx.close_path()
        _set(ctx, roof); ctx.fill_preserve(); ctx.set_line_width(1.6); _set(ctx, OUTLINE); ctx.stroke()
        _rect(ctx, gx - half + 8, y0 + 22, 2 * half - 16, 3, TRAN_GOLD, 0.6)
    _rect(ctx, gx - 72, 302, 144, 10, (0.08, 0.06, 0.05), 0.3)  # bóng mái hiên
    if night:
        for x in (gx - 40, gx + 32):
            _circ(ctx, x + 4, 270, 16, (1.0, 0.8, 0.4), 0.22)
    for lx in (gx - 84, gx + 84):
        _line(ctx, (lx, 262), (lx, 276), 1.2, OUTLINE, 0.8)
        _circ(ctx, lx, 284, 7, TRAN_RED, 1.0)
        _circ(ctx, lx - 2, 282, 3, (1, 0.5, 0.4), 0.5)
        _circ(ctx, lx, 284, 11, (1.0, 0.8, 0.4), 0.18 if not night else 0.55)
    for px in (gx - 96, gx + 96):
        _line(ctx, (px, 262), (px, 150), 3, _sh(_hex("#5D4037"), 1.0))
        w = math.sin(t * 3.0 + px) * 6
        _poly(ctx, [(px, 160), (px + 44, 166 + w), (px + 42, 200 - w), (px, 196)], TRAN_RED, outline=True, lw=1.2)
        _poly(ctx, [(px + 1, 163), (px + 40, 168 + w), (px + 40, 170 + w), (px + 1, 165)], TRAN_GOLD, 0.95)
    for wx in (240, 1080):
        _rect(ctx, wx - 14, 200, 28, 100, wood, outline=True)
        _rect(ctx, wx + (0 if st["dirn"] >= 0 else -14), 200, 14, 100, (0.1, 0.07, 0.05), 0.25)
        _poly(ctx, [(wx - 28, 204), (wx + 28, 204), (wx + 20, 192), (wx - 20, 192)], roof, outline=True, lw=1.2)
        _poly(ctx, [(wx - 22, 192), (wx + 22, 192), (wx, 172)], roof, outline=True, lw=1.2)
        _rect(ctx, wx - 12, 206, 24, 6, (0.05, 0.04, 0.03), 0.35)
        _shadow(ctx, st, [(wx - 14, WALL_BASE), (wx + 14, WALL_BASE)], 110, 0.7)
    rx = 800
    wd = _sh(_hex("#5D4037"), 1.0)
    _line(ctx, (rx, 400), (rx, 448), 3, wd)
    _line(ctx, (rx + 14, 400), (rx + 14, 448), 3, wd)
    _line(ctx, (rx - 4, 410), (rx + 18, 410), 2.5, wd)
    _multi(ctx, [((rx - 4 + i * 8, 404), (rx - 4 + i * 8, 352)) for i in range(3)], 1.6, (0.75, 0.75, 0.78))
    _poly(ctx, [(rx + 30, 452), (rx + 58, 452), (rx + 62, 430), (rx + 34, 430)], wd, outline=True, lw=1.2)
    _rect(ctx, rx + 30, 425, 32, 6, TRAN_RED, 0.95, outline=True, lw=1.0)
    _rect(ctx, 960, 436, 40, 14, _sh(_hex("#3A3530"), L), outline=True, lw=1.2)
    _circ(ctx, 1000, 443, 5, _sh(_hex("#3A3530"), L * 1.2))
    _rect(ctx, 960, 450, 40, 4, (0.05, 0.04, 0.03), 0.35)
    _rect(ctx, 0, RIVER_Y0, PERIOD, RIVER_Y1 - RIVER_Y0, _sh(_hex("#4F7C8A"), L))
    _rect(ctx, 0, RIVER_Y0, PERIOD, 7, (0.05, 0.05, 0.05), 0.28)  # bóng tường trên nước
    if not night:
        glit = p["sun"] or (1, 1, 1)
        _multi(ctx, [((x, 452 + (ph % 1) * 8), (x + 26, 452 + (ph % 1) * 8)) for x, ph in RIPPLES], 1.2, glit, 0.22)
    _rect(ctx, 0, RIVER_Y1, PERIOD, 720 - RIVER_Y1, _sh(_hex("#A88B5E"), L))
    _rect(ctx, 0, 500, PERIOD, 22, _sh(_hex("#8E7048"), L), 0.8)
    sx = 520
    _shadow(ctx, st, [(sx - 14, 472), (sx + 20, 472)], 60, 0.8)
    _poly(ctx, [(sx - 22, 480), (sx + 22, 480), (sx + 16, 468), (sx - 16, 468)], _sh(_hex("#7F7A72"), L), outline=True)
    _circ(ctx, sx - 16, 476, 5, _sh(_hex("#7F7A72"), L))
    _poly(ctx, [(sx - 12, 468), (sx + 12, 468), (sx + 12, 418), (sx, 404), (sx - 12, 418)],
          _sh(_hex("#9A958C"), L), outline=True)
    _line(ctx, (sx - 4, 422), (sx - 4, 456), 1.2, OUTLINE, 0.5)
    for x in range(40, int(PERIOD), 180):
        _rect(ctx, x, 484, 4, 22, _sh(_hex("#6D4C30"), L), outline=True, lw=1.0)


def _near(ctx, st):
    p, t = st["p"], st["t"]
    L = p["light"]
    k = 0.45 if st["night"] else 1.0
    gcol = _sh(_hex("#5E8A3A"), L * k)
    dcol = _sh(_hex("#3D5E28"), L * k)
    _rect(ctx, 0, 620, PERIOD, 100, dcol)
    _multi(ctx, [((x, 652 + (x % 7)), (x + lean * h * 2, 652 + (x % 7) - h * 1.2 * kk))
                 for x, h, lean, kk in BLADES], 1.6, gcol, 0.95)
    for x, top, s in BAMBOO:
        sway = math.sin(t * 0.8 + x) * 3
        _line(ctx, (x, 720), (x + sway, top * s), 7, _sh(_hex("#3E6B3A"), L))
        _line(ctx, (x - 2, 720), (x - 2 + sway, top * s), 2, _sh(_hex("#6FA860"), L), 0.6)
        _multi(ctx, [((x + sway, 720 - j * 90), (x + sway + 8, 716 - j * 90)) for j in range(4)], 1.8, _sh(_hex("#2E5A2B"), L))
        lv = []
        for j in range(5):
            yy = top * s + 14 * j
            lv += [((x + sway, yy), (x + sway - 26, yy - 10)), ((x + sway, yy), (x + sway + 24, yy - 9))]
        _multi(ctx, lv, 3, _sh(_hex("#4F8A46"), L))
    _multi(ctx, [((x, 660), (x + 3, 600 - 20 * s)) for x, s in REED_X], 2.2, _sh(_hex("#8BA060"), L), 0.9)
    for x, y, r in ((200, 705, 14), (1120, 712, 18)):
        _circ(ctx, x + 2, y + 3, r, (0.05, 0.04, 0.03), 0.3)
        _circ(ctx, x, y, r, _sh(_hex("#6F6A62"), L))
        _circ(ctx, x - r * 0.3, y - r * 0.3, r * 0.45, _sh(_hex("#8A857C"), L), 0.7)


def _tiles(ctx, Wr, shift, fn, st):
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
    """Vẽ bối cảnh BC18. layer: sky|far|mid|near|all; cam_x (m); tod: giờ trong ngày."""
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
