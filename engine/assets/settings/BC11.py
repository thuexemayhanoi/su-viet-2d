# -*- coding: utf-8 -*-
"""BC11 - Núi Nưa (preset mountain_pass, phim P05).
Bối cảnh cắt giấy 4 lớp: sky, far, mid, near. Thị sai theo cam_x: far 5%, mid 25%, near 100%.
Ánh sáng: một nguồn mặt trời theo giờ; mặt tối đối diện nguồn sáng; bóng đổ dài ra xa nguồn sáng.
Chỉ dùng math, cairo và engine.rig; không đọc file, không mạng, không random toàn cục."""
import math
import cairo
from engine.rig import _poly, _circle, _seg, OUTLINE

META = {"id": "BC11", "ten": "Núi Nưa", "layers": ["sky", "far", "mid", "near"]}
PARALLAX = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}
HZ = 0.62
GROUND_MID = 0.74
GROUND_NEAR = 0.88
TAU = math.tau

CANVAS_RED = (0.718, 0.110, 0.110)
GOLD = (1.0, 0.757, 0.027)
WOOD_DARK = (0.365, 0.251, 0.216)
LIMESTONE = (0.55, 0.60, 0.60)
LIMESTONE_SH = (0.36, 0.42, 0.44)
FOREST = (0.20, 0.36, 0.22)
FOREST_SH = (0.12, 0.24, 0.15)
GRASS = (0.34, 0.48, 0.26)
EARTH = (0.36, 0.28, 0.17)
PATH = (0.60, 0.50, 0.34)
CANVAS = (0.84, 0.76, 0.58)
LOG = (0.50, 0.36, 0.22)
ROCK = (0.46, 0.44, 0.41)
IRON = (0.62, 0.64, 0.66)

TOD = {
    "dawn":    dict(top=(0.42, 0.45, 0.62), bot=(0.98, 0.72, 0.55), sun=(1.0, 0.75, 0.45),
                    frac=0.06, elev=0.12, light=0.78, tint=(1.0, 0.85, 0.75), shadow=2.2, stars=0, glow=0.5),
    "morning": dict(top=(0.45, 0.70, 0.90), bot=(0.85, 0.93, 0.98), sun=(1.0, 0.95, 0.80),
                    frac=0.22, elev=0.45, light=1.0, tint=(1.0, 0.98, 0.93), shadow=1.6, stars=0, glow=0.35),
    "noon":    dict(top=(0.35, 0.62, 0.92), bot=(0.75, 0.88, 1.0), sun=(1.0, 1.0, 0.95),
                    frac=0.50, elev=0.90, light=1.05, tint=(1.0, 1.0, 1.0), shadow=0.35, stars=0, glow=0.25),
    "dusk":    dict(top=(0.30, 0.25, 0.45), bot=(0.95, 0.50, 0.30), sun=(1.0, 0.55, 0.25),
                    frac=0.90, elev=0.15, light=0.70, tint=(1.0, 0.80, 0.65), shadow=2.6, stars=0, glow=0.8),
    "night":   dict(top=(0.04, 0.05, 0.12), bot=(0.12, 0.15, 0.28), sun=(0.92, 0.94, 1.0),
                    frac=0.78, elev=0.60, light=0.35, tint=(0.6, 0.7, 1.0), shadow=1.5, stars=1, glow=1.0),
}


def _tp(tod):
    return TOD.get(tod, TOD["morning"])


def _hash(i, k):
    x = ((i * 73856093) ^ (k * 19349663)) & 0xFFFFFFFF
    x ^= x >> 13
    x = (x * 1274126177) & 0xFFFFFFFF
    x ^= x >> 16
    return (x & 0xFFFF) / 65536.0


def _lit(rgb, tp, depth=0.0):
    c = [(v * 0.7 + t * 0.3) * tp["light"] for v, t in zip(rgb, tp["tint"])]
    k = depth * 0.45
    c = [v * (1 - k) + hv * k for v, hv in zip(c, tp["bot"])]
    return tuple(min(1.0, max(0.0, v)) for v in c)


def _fill(ctx, pts, rgb, a=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.fill()


def _shadow(ctx, x, gy, w, h, s, tp, u):
    """Bóng đổ dài ra xa mặt trời, đậm hơn và có chân rõ."""
    L = tp["shadow"] * h * 0.5
    _fill(ctx, [(x - w, gy), (x + w, gy), (x + s * L, gy + 4 * u), (x + s * L * 0.8, gy + 1 * u)],
          (0.05, 0.04, 0.03), 0.38)


def _contact(ctx, x, gy, rx, a=0.45):
    """Bóng tiếp xúc đất: ellipse mờ dưới chân vật thể."""
    ctx.save()
    ctx.translate(x, gy)
    ctx.scale(1.0, 0.22)
    ctx.arc(0, 0, rx, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.04, 0.03, 0.02, a)
    ctx.fill()


# ---------------------------------------------------------------- trời
def _sky(ctx, W, H, tp, t, u):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *tp["top"])
    g.add_color_stop_rgb(HZ, *tp["bot"])
    g.add_color_stop_rgb(1, *tp["bot"])
    ctx.set_source(g)
    ctx.paint()
    sx, sy = W * tp["frac"], H * (HZ - 0.55 * tp["elev"])
    R = H * 0.38
    rg = cairo.RadialGradient(sx, sy, 0, sx, sy, R)
    sc = tp["sun"]
    rg.add_color_stop_rgba(0, sc[0], sc[1], sc[2], 0.55 * tp["glow"])
    rg.add_color_stop_rgba(1, sc[0], sc[1], sc[2], 0.0)
    ctx.set_source(rg)
    ctx.arc(sx, sy, R, 0, TAU)
    ctx.fill()
    _circle(ctx, sx, sy, H * 0.035, sc, outline=False)
    if tp["stars"]:
        for i in range(24):
            tw = 0.7 + 0.3 * math.sin(t * 2.0 + i)
            ctx.arc(_hash(i, 1) * W, _hash(i, 2) * H * 0.5, 1.2 * u + 0.3, 0, TAU)
            ctx.set_source_rgba(1, 1, 0.95, (0.4 + 0.6 * _hash(i, 3)) * tw)
            ctx.fill()
        return
    P = 2 * W
    for i in range(3):
        cx = (_hash(i, 4) * P - t * 6 * (0.5 + _hash(i, 5))) % P
        cy = H * (0.12 + 0.16 * _hash(i, 6))
        for x in (cx, cx - P):
            if -200 * u < x < W + 200 * u:
                _cloud(ctx, x, cy, (0.8 + 0.5 * _hash(i, 7)) * H * 0.06, _lit((0.97, 0.97, 0.98), tp, 0.1))


def _cloud(ctx, x, y, s, col):
    _circle(ctx, x, y, s, col, outline=False)
    _circle(ctx, x + s * 1.1, y - s * 0.4, s * 0.8, col, outline=False)
    _circle(ctx, x - s * 1.0, y - s * 0.2, s * 0.7, col, outline=False)
    _fill(ctx, [(x - s * 1.8, y), (x + s * 1.8, y), (x + s * 1.8, y + s * 0.5), (x - s * 1.8, y + s * 0.5)], col)


# ---------------------------------------------------------------- núi xa
def _peak(ctx, x, by, w, hh, s, col, dark):
    rel = [(-1.0, 0.0), (-0.45, -0.55), (-0.18, -0.8), (0.05, -1.0), (0.35, -0.7), (0.7, -0.4), (1.0, 0.0)]
    _poly(ctx, [(x + s * dx * w, by + dy * hh) for dx, dy in rel], col, outline=False)
    _poly(ctx, [(x + s * 0.05 * w, by - hh), (x + s * 0.35 * w, by - 0.7 * hh),
                (x + s * 0.7 * w, by - 0.4 * hh), (x + s * w, by), (x + s * 0.05 * w, by)], dark, outline=False)
    lit = [(x - s * 0.05 * w, by - hh), (x - s * 0.3 * w, by - 0.6 * hh), (x - s * 0.5 * w, by)]
    _poly(ctx, lit, (min(1, col[0] + 0.1), min(1, col[1] + 0.1), min(1, col[2] + 0.1)), outline=False)


def _far(ctx, W, H, tp, off, u, s):
    P = 2 * W
    base = HZ * H
    col, dark = _lit(LIMESTONE, tp, 1.0), _lit(LIMESTONE_SH, tp, 1.0)
    n = 9
    for i in range(n):
        xw = (i + 0.5) * P / n + (_hash(i, 10) - 0.5) * P / n * 0.5
        w = W * (0.07 + 0.05 * _hash(i, 11))
        hh = H * (0.20 + 0.14 * _hash(i, 12))
        sx0 = (xw - off) % P
        for sx in (sx0, sx0 - P):
            if -2 * w < sx < W + 2 * w:
                _peak(ctx, sx, base + 4 * u, w, hh, s, col, dark)
    # sương mù chỉ phủ chân núi xa, không tràn xuống mặt đất
    y0, y1 = base - 0.06 * H, base + 0.10 * H
    g = cairo.LinearGradient(0, y0, 0, y1)
    fog = _lit((0.7, 0.75, 0.78), tp, 0.9)
    g.add_color_stop_rgba(0, *fog, 0.0)
    g.add_color_stop_rgba(0.6, *fog, 0.45)
    g.add_color_stop_rgba(1, *fog, 0.0)
    ctx.set_source(g)
    ctx.rectangle(0, y0, W, y1 - y0)
    ctx.fill()
    _ridge(ctx, W, H, off, base + 6 * u, H * 0.03, 40, _lit((0.30, 0.42, 0.40), tp, 1.0), GROUND_MID * H, P)


def _ridge(ctx, W, H, off, base, amp, k, col, bottom, P):
    step = max(16, W // 50)
    pts = []
    for xs in range(-step, W + step + 1, step):
        xw = xs + off
        y = base - amp * (0.5 + 0.5 * math.sin(TAU * xw / P * k + 0.7))
        pts.append((xs, y))
    pts += [(W + step, bottom), (-step, bottom)]
    _poly(ctx, pts, col, outline=False)


# ---------------------------------------------------------------- rừng và trại
def _pine(ctx, x, gy, h, s, tp, u, sway=0.0):
    _shadow(ctx, x, gy, 0.22 * h, h, s, tp, u)
    _seg(ctx, (x, gy), (x, gy - 0.14 * h), 3 * u, _lit(WOOD_DARK, tp, 0.5), outline=False)
    col, dark = _lit(FOREST, tp, 0.5), _lit(FOREST_SH, tp, 0.5)
    for yb, yt, hw in ((0.16, 0.55, 0.30), (0.38, 0.80, 0.25), (0.60, 1.0, 0.18)):
        ax = x + sway * yt
        _poly(ctx, [(x - hw * h, gy - yb * h), (x + hw * h, gy - yb * h), (ax, gy - yt * h)], col, lw=1.2)
        _poly(ctx, [(x + s * 0.02 * h, gy - yb * h), (x + s * hw * h, gy - yb * h), (ax, gy - yt * h)], dark, outline=False)


def _tent(ctx, x, gy, w, h, s, tp, u):
    _contact(ctx, x, gy, w * 1.1)
    _shadow(ctx, x, gy, w, h, s, tp, u)
    col = _lit(CANVAS, tp, 0.4)
    _poly(ctx, [(x - w, gy), (x, gy - h), (x + w, gy)], col, lw=1.8)
    # mặt tối đối diện nguồn sáng
    _poly(ctx, [(x + s * 0.02 * w, gy - h), (x + s * w, gy), (x, gy)], _lit((0.62, 0.55, 0.42), tp, 0.4), outline=False)
    # dải đỏ viền mái
    _seg(ctx, (x - w * 0.63, gy - h * 0.30), (x + w * 0.63, gy - h * 0.30), 3.5 * u, _lit(CANVAS_RED, tp, 0.4), outline=False)
    # cửa lều tối + cột giữa
    _poly(ctx, [(x - 0.2 * w, gy), (x, gy - 0.5 * h), (x + 0.2 * w, gy)], _lit(WOOD_DARK, tp, 0.4), outline=False)
    _seg(ctx, (x, gy - h), (x, gy - h - 6 * u), 2 * u, _lit(WOOD_DARK, tp, 0.2))


def _gate(ctx, x, gy, u, tp):
    """Cổng trại: hai trụ gỗ và mái cong đỏ viền vàng."""
    wood = _lit(WOOD_DARK, tp, 0.2)
    for dx in (-44, 44):
        _seg(ctx, (x + dx * u, gy), (x + dx * u, gy - 72 * u), 7 * u, wood)
    _contact(ctx, x, gy, 52 * u, 0.35)
    _poly(ctx, [(x - 58 * u, gy - 66 * u), (x + 58 * u, gy - 66 * u), (x + 46 * u, gy - 76 * u), (x - 46 * u, gy - 76 * u)],
          _lit(CANVAS_RED, tp, 0.3), lw=1.5)
    _seg(ctx, (x - 62 * u, gy - 66 * u), (x + 62 * u, gy - 66 * u), 3 * u, _lit(GOLD, tp, 0.2), outline=False)
    _poly(ctx, [(x - 50 * u, gy - 60 * u), (x + 50 * u, gy - 60 * u), (x + 50 * u, gy - 50 * u), (x - 50 * u, gy - 50 * u)],
          _lit(WOOD_DARK, tp, 0.3), lw=1.2)


def _palisade(ctx, x0, x1, gy, u, tp, s):
    col = _lit(WOOD_DARK, tp, 0.3)
    dark = _lit((0.25, 0.17, 0.14), tp, 0.3)
    x = x0
    while x < x1:
        h = (26 + 4 * _hash(int(x), 50)) * u
        _poly(ctx, [(x - 3 * u, gy), (x - 3 * u, gy - h), (x, gy - h - 5 * u), (x + 3 * u, gy - h), (x + 3 * u, gy)],
              col, lw=1.0)
        _seg(ctx, (x + s * 1 * u, gy - h), (x + s * 1 * u, gy), 1.5 * u, dark, outline=False)
        x += 9 * u
    _seg(ctx, (x0, gy - 16 * u), (x1, gy - 16 * u), 2.5 * u, col)


def _weapon_rack(ctx, x, gy, u, tp):
    wood = _lit(WOOD_DARK, tp, 0.2)
    _seg(ctx, (x - 14 * u, gy), (x - 14 * u, gy - 42 * u), 3 * u, wood)
    _seg(ctx, (x + 14 * u, gy), (x + 14 * u, gy - 42 * u), 3 * u, wood)
    _seg(ctx, (x - 18 * u, gy - 34 * u), (x + 18 * u, gy - 34 * u), 2.5 * u, wood)
    for k in range(4):
        bx = x - 10 * u + k * 7 * u
        _seg(ctx, (bx, gy - 34 * u), (bx + 4 * u, gy - 64 * u), 1.8 * u, wood)
        _poly(ctx, [(bx + 4 * u, gy - 64 * u), (bx + 2 * u, gy - 74 * u), (bx + 7 * u, gy - 64 * u)],
              _lit(IRON, tp, 0.1), lw=1.2)


def _barrels(ctx, x, gy, u, tp, s):
    col = _lit(WOOD_DARK, tp, 0.1)
    for dx, k in ((0, 1.0), (16, 0.9)):
        bx = x + dx * u
        _contact(ctx, bx, gy, 9 * u, 0.4)
        _poly(ctx, [(bx - 7 * u, gy), (bx - 8 * u, gy - 14 * k * u), (bx + 8 * u, gy - 14 * k * u), (bx + 7 * u, gy)],
              col, lw=1.2)
        _seg(ctx, (bx - 8 * u, gy - 4 * u), (bx + 8 * u, gy - 4 * u), 1.5 * u, _lit(IRON, tp, 0.1), outline=False)
        _seg(ctx, (bx - 8 * u, gy - 10 * k * u), (bx + 8 * u, gy - 10 * k * u), 1.5 * u, _lit(IRON, tp, 0.1), outline=False)


def _camp_at(ctx, cx, H, tp, t, u, s, fire):
    gy = GROUND_MID * H
    for i in range(-12, 13):
        x = cx + i * 9 * u
        h = (30 + 3 * _hash(i, 60)) * u
        _contact(ctx, x, gy, 4 * u, 0.25)
        _poly(ctx, [(x - 3 * u, gy), (x - 3 * u, gy - h), (x, gy - h - 5 * u), (x + 3 * u, gy - h), (x + 3 * u, gy)],
              _lit(LOG, tp, 0.3), lw=1.0)
    _gate(ctx, cx - 210 * u, gy, u, tp)
    _tent(ctx, cx - 120 * u, gy, 50 * u, 46 * u, s, tp, u)
    _tent(ctx, cx - 40 * u, gy, 44 * u, 40 * u, s, tp, u)
    _tent(ctx, cx + 60 * u, gy, 52 * u, 50 * u, s, tp, u)
    _weapon_rack(ctx, cx - 165 * u, gy, u, tp)
    _barrels(ctx, cx + 100 * u, gy, u, tp, s)
    fx = cx + 160 * u
    _seg(ctx, (fx, gy), (fx, gy - 120 * u), 3 * u, _lit(WOOD_DARK, tp, 0.3))
    pts_top, pts_bot = [], []
    for k in range(6):
        xk = fx + 56 * u * k / 5
        wv = 3 * u * math.sin(TAU * t * 0.5 + k * 0.8) * (k / 5.0)
        pts_top.append((xk, gy - 118 * u + wv))
        pts_bot.append((xk, gy - 86 * u + wv))
    _poly(ctx, pts_top + pts_bot[::-1], _lit(CANVAS_RED, tp, 0.2), lw=1.5)
    _circle(ctx, fx + 28 * u, gy - 102 * u, 8 * u, _lit(GOLD, tp, 0.2), outline=False)
    if fire > 0:
        fxp = cx + 10 * u
        rg = cairo.RadialGradient(fxp, gy - 6 * u, 0, fxp, gy - 6 * u, 150 * u)
        rg.add_color_stop_rgba(0, 1.0, 0.6, 0.2, 0.45 * fire)
        rg.add_color_stop_rgba(1, 1.0, 0.6, 0.2, 0.0)
        ctx.set_source(rg)
        ctx.arc(fxp, gy - 6 * u, 150 * u, 0, TAU)
        ctx.fill()
        for k in range(3):
            fl = 9 * u + 3 * u * math.sin(t * 9 + k)
            _poly(ctx, [(fxp - 5 * u + k * 4 * u, gy), (fxp + k * 4 * u - 3 * u, gy - fl),
                        (fxp + 4 * u + k * 2 * u, gy)], (1.0, 0.65 - 0.15 * k, 0.15), outline=False)


def _mid(ctx, W, H, tp, off, t, u, s):
    P = 2 * W
    gy = GROUND_MID * H
    _ridge(ctx, W, H, off, 0.66 * H, 0.05 * H, 6, _lit(FOREST, tp, 0.5), gy, P)
    # đồng cỏ nối từ chân rừng đến tiền cảnh (không còn khoảng trống)
    g = cairo.LinearGradient(0, gy - 4 * u, 0, GROUND_NEAR * H)
    g.add_color_stop_rgb(0, *_lit(GRASS, tp, 0.3))
    g.add_color_stop_rgb(1, *_lit(GRASS, tp, 0.1))
    ctx.set_source(g)
    ctx.rectangle(0, gy - 4 * u, W, GROUND_NEAR * H - gy + 4 * u)
    ctx.fill()
    n = 16
    for i in range(n):
        xw = (i + 0.5) * P / n + (_hash(i, 20) - 0.5) * P / n * 0.6
        h = H * (0.13 + 0.07 * _hash(i, 21))
        yj = gy + (_hash(i, 22) - 0.5) * 8 * u
        sx0 = (xw - off) % P
        for sx in (sx0, sx0 - P):
            if -0.3 * W < sx < 1.3 * W:
                _pine(ctx, sx, yj, h, s, tp, u, 2 * u * math.sin(t * 1.1 + i))
    cx0 = (W * 0.72 - off) % P
    fire = tp["glow"] if tp["stars"] or tp["light"] < 0.8 else 0.0
    for cx in (cx0, cx0 - P):
        if -0.5 * W < cx < 1.5 * W:
            _palisade(ctx, cx - 260 * u, cx + 260 * u, gy + 2 * u, u, tp, s)
            _camp_at(ctx, cx, H, tp, t, u, s, fire)


# ---------------------------------------------------------------- tiền cảnh
def _tree(ctx, x, gy, h, s, tp, u, sway):
    _contact(ctx, x, gy + 2 * u, 0.2 * h, 0.5)
    _shadow(ctx, x, gy, 0.18 * h, h, s, tp, u)
    _seg(ctx, (x, gy + 4 * u), (x + sway * 0.2, gy - 0.45 * h), 22 * u, _lit(WOOD_DARK, tp, 0.0))
    r = 0.20 * h
    dark = _lit(FOREST_SH, tp, 0.0)
    light = _lit((0.22, 0.46, 0.25), tp, 0.0)
    cy = gy - 0.62 * h
    base = [(0.0, 0.0, 1.0), (-0.9, 0.3, 0.8), (0.9, 0.3, 0.8), (0.0, -0.9, 0.9)]
    for dx, dy, k in base:
        _circle(ctx, x + sway + dx * r, cy + dy * r, r * k, dark)
    for dx, dy, k in base:
        _circle(ctx, x + sway - s * 0.25 * r + dx * r * 0.85, cy + dy * r - 0.2 * r, r * k * 0.7, light, outline=False)


def _rock(ctx, x, gy, r, s, tp, u):
    _contact(ctx, x + s * r * 0.4, gy + 2 * u, r * 1.3, 0.35)
    _circle(ctx, x, gy + 4 * u - r * 0.4, r, _lit(ROCK, tp, 0.0))
    _circle(ctx, x - s * r * 0.3, gy + 4 * u - r * 0.7, r * 0.45, _lit((0.62, 0.60, 0.56), tp, 0.0), outline=False)


def _near(ctx, W, H, tp, off, t, u, s):
    P = 2 * W
    gy = GROUND_NEAR * H
    g = cairo.LinearGradient(0, gy, 0, H)
    g.add_color_stop_rgb(0, *_lit(EARTH, tp, 0.0))
    g.add_color_stop_rgb(1, *_lit((0.25, 0.19, 0.12), tp, 0.0))
    ctx.set_source(g)
    ctx.rectangle(0, gy, W, H - gy)
    ctx.fill()
    _poly(ctx, [(W * 0.36, gy), (W * 0.64, gy), (W * 0.92, H), (W * 0.08, H)], _lit(PATH, tp, 0.0), lw=2.0)
    for k in (-1, 1):
        _seg(ctx, (W * 0.5 + k * 0.07 * W, gy + 4), (W * 0.5 + k * 0.2 * W, H), 2.5 * u,
             _lit((0.45, 0.37, 0.24), tp, 0.0), outline=False)
    for i in range(10):
        gx = _hash(i, 70) * W
        _seg(ctx, (gx, gy + 6 * u + _hash(i, 71) * 30 * u),
             (gx + (_hash(i, 72) - 0.5) * 10 * u, gy - 2 * u + _hash(i, 71) * 30 * u),
             1.6 * u, _lit(GRASS, tp, 0.0), outline=False)
    n = 6
    for i in range(n):
        xw = (i + 0.5) * P / n + (_hash(i, 30) - 0.5) * P / n * 0.5
        h = H * (0.50 + 0.20 * _hash(i, 31))
        sx0 = (xw - off) % P
        for sx in (sx0, sx0 - P):
            half = 0.13 * W
            if -half < sx < W + half and (sx + half < 0.28 * W or sx - half > 0.72 * W):
                _tree(ctx, sx, gy, h, s, tp, u, 3 * u * math.sin(t * 1.2 + i))
    for i in range(4):
        xw = (i + 0.5) * P / 4 + _hash(i, 40) * 30 * u
        sx0 = (xw - off) % P
        for sx in (sx0, sx0 - P):
            if (sx < 0.2 * W or sx > 0.8 * W) and -20 * u < sx < W + 20 * u:
                _rock(ctx, sx, gy, (10 + 10 * _hash(i, 41)) * u, s, tp, u)


# ---------------------------------------------------------------- điều phối
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC11 Núi Nưa. cam_x (m); tod: dawn|morning|noon|dusk|night."""
    tp = _tp(tod)
    u = H / 720.0
    s = 1 if tp["frac"] < 0.5 else -1
    px_per_m = W / 40.0
    for name in ("sky", "far", "mid", "near"):
        if layer not in ("all", name):
            continue
        ctx.save()
        off = cam_x * PARALLAX[name] * px_per_m
        if name == "sky":
            _sky(ctx, W, H, tp, t, u)
        elif name == "far":
            _far(ctx, W, H, tp, off, u, s)
        elif name == "mid":
            _mid(ctx, W, H, tp, off, t, u, s)
        else:
            _near(ctx, W, H, tp, off, t, u, s)
        ctx.restore()
