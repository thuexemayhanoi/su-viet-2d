# -*- coding: utf-8 -*-
"""BC41 - Vạn Kiếp, sông Lục Đầu (ngã sáu sông). Preset: river. Bối cảnh cắt giấy 2D vẽ bằng cairo.

Lớp: sky · far (núi xa, sương) · mid (sáu nhánh sông, cù lao, nhà tranh, thuyền) · near (bờ, cây đa, tre, cọc, lau sậy).
Thị sai: far 5%, mid 25%, near 100% theo cam_x (m). Vật thể tuần hoàn được vẽ ở ba bản sao để luôn có mặt trong khung.
Chỉ dùng math, random (Random có seed cố định), cairo và hàm tiện ích của engine.rig.
"""
import math
import random

import cairo

from engine.rig import _poly, _circle, _seg, hex2rgb, shade, mix, OUTLINE

META = {"id": "BC41", "ten": "Vạn Kiếp – sông Lục Đầu", "layers": ["sky", "far", "mid", "near"]}

PX_PER_M = 60.0
PAR = {"far": 0.05, "mid": 0.25, "near": 1.0}
TAU = math.tau

TOD = {
    "dawn": dict(top=(0.30, 0.38, 0.58), hor=(0.98, 0.72, 0.52), sun=(1.0, 0.72, 0.45),
                 sunx=0.08, suny=0.40, light=(1.0, 0.78, 0.62), amb=0.62, shadow=1.6, sun_on=True),
    "morning": dict(top=(0.42, 0.66, 0.88), hor=(0.88, 0.94, 0.97), sun=(1.0, 0.95, 0.80),
                    sunx=0.22, suny=0.12, light=(1.0, 0.97, 0.90), amb=0.90, shadow=1.0, sun_on=True),
    "noon": dict(top=(0.30, 0.58, 0.90), hor=(0.72, 0.87, 0.98), sun=(1.0, 1.0, 0.92),
                 sunx=0.50, suny=0.02, light=(1.0, 1.0, 1.0), amb=1.0, shadow=0.35, sun_on=True),
    "dusk": dict(top=(0.28, 0.26, 0.44), hor=(0.96, 0.50, 0.30), sun=(1.0, 0.60, 0.30),
                 sunx=0.92, suny=0.42, light=(1.0, 0.70, 0.50), amb=0.60, shadow=1.8, sun_on=True),
    "night": dict(top=(0.03, 0.04, 0.10), hor=(0.10, 0.13, 0.24), sun=(0.80, 0.85, 1.0),
                  sunx=0.72, suny=0.18, light=(0.42, 0.50, 0.78), amb=0.38, shadow=0.0, sun_on=False),
}

WATER = (0.26, 0.45, 0.56)
SAND = (0.82, 0.72, 0.50)
SAND_D = (0.66, 0.55, 0.36)
GRASS = (0.40, 0.54, 0.27)
GRASS_D = (0.27, 0.39, 0.19)
EARTH = (0.46, 0.34, 0.22)
BANYAN = (0.24, 0.36, 0.20)
BANYAN_L = (0.42, 0.56, 0.30)
TRUNK = (0.34, 0.24, 0.16)
BAMBOO = (0.40, 0.56, 0.26)
BUSH = (0.30, 0.44, 0.22)
THATCH = (0.66, 0.54, 0.28)
WALL = (0.74, 0.60, 0.42)
WOOD = (0.44, 0.30, 0.18)
RIDGE_A = (0.56, 0.63, 0.72)
RIDGE_B = (0.42, 0.50, 0.60)

RIDGE_SPEC_A = ((1, 0.22, 0.3), (2, 0.12, 1.3), (3, 0.07, 0.2), (5, 0.03, 2.1), (9, 0.01, 0.7))
RIDGE_SPEC_B = ((1, 0.16, 2.2), (2, 0.10, 0.4), (4, 0.05, 1.7), (7, 0.02, 0.9))
CLOUDS = ((0.12, 0.16, 1.0, 9.0), (0.52, 0.09, 1.3, 6.0), (0.82, 0.24, 0.8, 11.0))

_RNG = random.Random(41)
_SCRUB = [(_RNG.random(), _RNG.randrange(5), 0.7 + 0.6 * _RNG.random()) for _ in range(8)]
_RIPPLE = [(_RNG.random(), _RNG.random(), _RNG.random()) for _ in range(14)]
_REEDS = [(_RNG.random(), 0.8 + 0.7 * _RNG.random(), _RNG.random()) for _ in range(30)]
_BAMBOO = [(_RNG.random(), 0.7 + 0.5 * _RNG.random(), 0.3 * _RNG.random() - 0.15) for _ in range(4)]
_STAKES = [(0.04 + 0.92 * k / 13.0, 0.8 + 0.4 * _RNG.random()) for k in range(14)]


# ---------------------------------------------------------------- tiện ích
def _P(tod):
    return TOD.get(tod, TOD["morning"])


def _lt(rgb, P):
    k = 0.55 + 0.45 * P["amb"]
    L = P["light"]
    return tuple(min(1.0, rgb[i] * L[i] * k) for i in range(3))


def _rgba(ctx, c, a):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _lerp(a, b, u):
    return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)


def _shadow_dx(P, W):
    """Bóng đổ hướng ra xa mặt trời; dài theo độ cao mặt trời."""
    return -(P["sunx"] - 0.5) * 2.0 * P["shadow"] * 0.12 * W


def _cast(ctx, pts, P, a=0.30):
    """Bóng đổ phẳng: chiếu đáy vật thể theo hướng nguồn sáng."""
    _rgba(ctx, (0.05, 0.05, 0.08), a)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.fill()


def _copies(xw, off, Pw, W, lo, hi):
    """Các vị trí màn hình của vật tuần hoàn (ba bản sao), chỉ giữ những vị trí trong [lo, hi] theo W."""
    out = []
    for k in (-1, 0, 1):
        sx = xw - off + k * Pw
        sx = ((sx + 0.5 * W) % Pw) - 0.5 * W
        for cand in (sx, sx - Pw, sx + Pw):
            if lo * W <= cand <= hi * W:
                out.append(cand)
    return out


def _wave(ctx, W, H, off, Pw, yfun, bottom, col, outline=False):
    pts = []
    x = -0.1 * W
    step = W / 60.0
    while x <= 1.1 * W:
        xn = ((x + off) / Pw) % 1.0
        pts.append((x, yfun(xn)))
        x += step
    pts.append((1.1 * W, bottom))
    pts.append((-0.1 * W, bottom))
    _poly(ctx, pts, col, outline=outline, lw=2.0)


def _ridge(xn, spec):
    return sum(a * math.sin(TAU * k * xn + ph) for k, a, ph in spec)


# ---------------------------------------------------------------- trời
def _sky(ctx, W, H, P, t):
    g = cairo.LinearGradient(0, 0, 0, H * 0.62)
    g.add_color_stop_rgb(0, *P["top"])
    g.add_color_stop_rgb(1, *P["hor"])
    ctx.rectangle(0, 0, W, H)
    ctx.set_source(g)
    ctx.fill()
    ctx.rectangle(0, H * 0.6, W, H * 0.4)
    ctx.set_source_rgb(*P["hor"])
    ctx.fill()

    sx, sy = P["sunx"] * W, P["suny"] * H
    r = min(W, H) * 0.05
    if P["sun_on"]:
        for i, a in enumerate((0.06, 0.10, 0.16, 0.24)):
            _rgba(ctx, P["sun"], a)
            ctx.arc(sx, sy, r * (3.4 - 0.6 * i), 0, TAU)
            ctx.fill()
        ctx.set_source_rgb(*P["sun"])
        ctx.arc(sx, sy, r, 0, TAU)
        ctx.fill()
    else:
        _rgba(ctx, P["sun"], 0.10)
        ctx.arc(sx, sy, r * 2.6, 0, TAU)
        ctx.fill()
        ctx.set_source_rgb(*P["sun"])
        ctx.arc(sx, sy, r, 0, TAU)
        ctx.fill()
        ctx.set_source_rgb(*P["top"])
        ctx.arc(sx + r * 0.38, sy - r * 0.12, r * 0.9, 0, TAU)
        ctx.fill()

    cloud_lit = _lt((0.98, 0.98, 0.96), P)
    cloud_sh = shade(cloud_lit, 0.80)
    for xn, yn, s, sp in CLOUDS:
        x = ((xn * 2 * W + t * sp * W * 0.02) % (2 * W)) - 0.4 * W
        y = yn * H
        for dx, dy, rr in ((0, 6, 22), (24, 2, 28), (50, 6, 20), (-22, 10, 16)):
            ctx.arc(x + dx * s, y + dy * s + 5 * s, rr * s, 0, TAU)
        ctx.set_source_rgb(*cloud_sh)
        ctx.fill()
        for dx, dy, rr in ((0, 0, 22), (24, -8, 28), (50, 0, 20), (-22, 4, 16)):
            ctx.arc(x + dx * s, y + dy * s, rr * s, 0, TAU)
        ctx.set_source_rgb(*cloud_lit)
        ctx.fill()


# ---------------------------------------------------------------- núi xa
def _far(ctx, W, H, P, off, Pw):
    _wave(ctx, W, H, off, Pw, lambda xn: H * (0.46 - 0.25 * (0.6 + _ridge(xn, RIDGE_SPEC_A))),
          H * 0.6, _lt(RIDGE_A, P), outline=True)
    _wave(ctx, W, H, off, Pw, lambda xn: H * (0.50 - 0.22 * (0.6 + _ridge(xn, RIDGE_SPEC_B))),
          H * 0.6, _lt(RIDGE_B, P), outline=True)
    g = cairo.LinearGradient(0, H * 0.40, 0, H * 0.54)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.0)
    g.add_color_stop_rgba(0.5, *_lt((0.95, 0.96, 0.98), P), 0.32)
    g.add_color_stop_rgba(1, 1, 1, 1, 0.0)
    ctx.rectangle(0, H * 0.40, W, H * 0.14)
    ctx.set_source(g)
    ctx.fill()


# ---------------------------------------------------------------- nhà tranh
def _hut(ctx, W, H, P, sx, yb, sc):
    dx = _shadow_dx(P, W) * 0.6
    _cast(ctx, [(sx - 34 * sc, yb), (sx + 34 * sc, yb), (sx + 34 * sc + dx, yb + 6 * sc), (sx - 34 * sc + dx, yb + 6 * sc)], P, 0.28)
    wl, wd = _lt(WALL, P), shade(_lt(WALL, P), 0.74)
    th, thd = _lt(THATCH, P), shade(_lt(THATCH, P), 0.70)
    _poly(ctx, [(sx - 28 * sc, yb), (sx + 28 * sc, yb), (sx + 28 * sc, yb - 26 * sc), (sx - 28 * sc, yb - 26 * sc)], wl, lw=1.5)
    _poly(ctx, [(sx + 4 * sc, yb), (sx + 28 * sc, yb), (sx + 28 * sc, yb - 26 * sc), (sx + 4 * sc, yb - 26 * sc)], wd, outline=False)
    _poly(ctx, [(sx - 38 * sc, yb - 24 * sc), (sx + 38 * sc, yb - 24 * sc), (sx, yb - 56 * sc)], th, lw=1.8)
    _poly(ctx, [(sx, yb - 56 * sc), (sx + 38 * sc, yb - 24 * sc), (sx, yb - 24 * sc)], thd, outline=False)
    _poly(ctx, [(sx - 7 * sc, yb), (sx + 6 * sc, yb), (sx + 6 * sc, yb - 14 * sc), (sx - 7 * sc, yb - 14 * sc)],
          (0.16, 0.10, 0.07), lw=1.0)


# ---------------------------------------------------------------- giữa: ngã sáu sông
def _mid(ctx, W, H, P, t, off):
    C = (0.5 * W - off, 0.50 * H)
    by = 0.95 * H
    bx = [W * (0.04 + 0.18 * k) - off for k in range(6)]
    wb = 0.028 * W
    sand, sand_d = _lt(SAND, P), _lt(SAND_D, P)
    water = mix(_lt(WATER, P), P["hor"], 0.18)

    _poly(ctx, [(-0.2 * W, H * 0.5), (1.2 * W, H * 0.5), (1.2 * W, by), (-0.2 * W, by)], sand, outline=False)
    # sương chân trời trên bãi cát: đưa cảnh xa vào
    g = cairo.LinearGradient(0, H * 0.5, 0, H * 0.66)
    g.add_color_stop_rgba(0, *P["hor"], 0.45)
    g.add_color_stop_rgba(1, *P["hor"], 0.0)
    ctx.rectangle(0, H * 0.5, W, H * 0.16)
    ctx.set_source(g)
    ctx.fill()

    # nhà tranh trên bãi cát (vị trí theo thị sai mid)
    for hx in _copies(0.30 * W, off, 2.0 * W, W, -0.2, 1.2):
        _hut(ctx, W, H, P, hx, H * 0.60, 0.9)

    for k in range(5):
        _poly(ctx, [C, (bx[k] + wb * 1.6, by), (bx[k + 1] - wb * 1.6, by)], sand_d, outline=False)
        _seg(ctx, _lerp(C, (bx[k], by), 0.6), _lerp(C, (bx[k + 1], by), 0.55), 1.5, sand, outline=False)

    bush_l, bush_d = _lt(BUSH, P), shade(_lt(BUSH, P), 0.7)
    for xn, k, sz in _SCRUB:
        k = min(k, 4)
        mxb = (bx[k] + bx[k + 1]) * 0.5
        p = _lerp(C, (mxb, by), 0.30 + 0.45 * xn)
        r = 7 * sz
        _rgba(ctx, (0.05, 0.05, 0.08), 0.25)
        ctx.save(); ctx.translate(p[0] + r * 0.5, p[1] + r * 0.9); ctx.scale(1.6, 0.4)
        ctx.arc(0, 0, r, 0, TAU); ctx.restore(); ctx.fill()
        for dx, dy, rr in ((-1.0, 0.0, 0.9), (0.0, -0.6, 1.0), (1.0, 0.1, 0.8)):
            _circle(ctx, p[0] + dx * r, p[1] + dy * r, rr * r, bush_d)
        _circle(ctx, p[0] - 0.3 * r, p[1] - 0.8 * r, 0.7 * r, bush_l)

    for k in range(6):
        _poly(ctx, [(C[0] - 1.5, C[1]), (C[0] + 1.5, C[1]), (bx[k] + wb, by), (bx[k] - wb, by)],
              water, outline=True, lw=1.5)
    # dải phản chiếu mặt trời lên mặt nước, theo tâm ngã sáu
    sun_c = mix(water, P["sun"], 0.55)
    for k in range(6):
        p0 = _lerp(C, (bx[k], by), 0.55)
        _seg(ctx, (p0[0] - 4, p0[1]), (p0[0] + 4, p0[1]), 2.0, sun_c, outline=False)

    light = mix(water, (1, 1, 1), 0.45)
    for i, (a, b, c) in enumerate(_RIPPLE):
        k = i % 6
        u = 0.25 + 0.70 * ((a + t * 0.08 * (0.5 + b)) % 1.0)
        p = _lerp(C, (bx[k], by), u)
        p = (p[0] + (c - 0.5) * wb * u, p[1])
        _seg(ctx, (p[0] - 4 * u, p[1]), (p[0] + 6 * u, p[1]), 1.0 + 1.5 * u, light, outline=False)

    # thuyền nhỏ trên nhánh sông thứ ba (trôi chậm)
    u = 0.62 + 0.05 * math.sin(TAU * t * 0.05)
    bp = _lerp(C, (bx[2], by), u)
    s = 0.5 + 0.9 * u
    _cast(ctx, [(bp[0] - 26 * s, bp[1] + 4 * s), (bp[0] + 26 * s, bp[1] + 4 * s), (bp[0] + 20 * s, bp[1] + 9 * s),
                (bp[0] - 20 * s, bp[1] + 9 * s)], P, 0.22)
    hull = [(bp[0] - 26 * s, bp[1]), (bp[0] + 26 * s, bp[1]), (bp[0] + 18 * s, bp[1] + 8 * s), (bp[0] - 18 * s, bp[1] + 8 * s)]
    _poly(ctx, hull, _lt(WOOD, P), lw=1.5)
    _seg(ctx, (bp[0] - 14 * s, bp[1] - 14 * s), (bp[0] - 14 * s, bp[1]), 2.5 * s, _lt(WOOD, P))
    _poly(ctx, [(bp[0] - 14 * s, bp[1] - 14 * s), (bp[0] + 4 * s, bp[1] - 10 * s), (bp[0] - 14 * s, bp[1] - 6 * s)],
          _lt((0.78, 0.22, 0.16), P), lw=1.0)


# ---------------------------------------------------------------- gần: bờ, cây đa, tre, cọc, lau sậy
def _banyan(ctx, W, H, P, sx):
    by = 0.95 * H
    dx = _shadow_dx(P, W)
    _cast(ctx, [(sx - 30, by), (sx + 30, by), (sx + 30 + dx, by + 12), (sx - 30 + dx, by + 12)], P, 0.28)
    trunk_l, trunk_d = _lt(TRUNK, P), shade(_lt(TRUNK, P), 0.72)
    _poly(ctx, [(sx - 16, by), (sx + 16, by), (sx + 9, H * 0.28), (sx - 9, H * 0.28)], trunk_l)
    _poly(ctx, [(sx + 4, by - 2), (sx + 16, by - 2), (sx + 9, H * 0.28), (sx + 3, H * 0.28)], trunk_d, outline=False)
    for i, ox in enumerate((-0.11, 0.09, 0.15)):
        _seg(ctx, (sx + ox * W * 0.5, H * 0.22), (sx + ox * W * 0.5 - 4, H * (0.30 + 0.05 * i)), 4, trunk_l)
    r = 0.075 * W
    cx, cy = sx, H * 0.17
    base = _lt(BANYAN, P)
    lit = _lt(BANYAN_L, P)
    dark = shade(base, 0.68)
    offs = ((-1.1, 0.25, 0.9), (-0.5, -0.2, 1.0), (0.3, -0.45, 0.95), (1.1, 0.1, 0.9),
            (-0.2, 0.5, 0.9), (0.8, 0.55, 0.8), (-1.3, 0.55, 0.7))
    for ox, oy, k in offs:
        _circle(ctx, cx + ox * r, cy + oy * r, r * k, dark)
    hl = (P["sunx"] - 0.5) * 0.8 * r
    for ox, oy, k in offs:
        _circle(ctx, cx + ox * r + hl, cy + oy * r - 0.22 * r, r * k * 0.62, lit)


def _bamboo(ctx, W, H, P, sx, lean, seed_off):
    by = 0.95 * H
    base = _lt(BAMBOO, P)
    hi = mix(base, (1, 1, 0.9), 0.25)
    dark = shade(base, 0.7)
    for i in range(4):
        x0 = sx + (i - 1.5) * 12 + seed_off * W * 0.02
        top = (x0 + lean * W * 0.04 * (i + 1), H * (0.12 + 0.05 * i))
        _seg(ctx, (x0, by), top, 9, dark)
        _seg(ctx, (x0 - 2, by), (top[0] - 2, top[1]), 4, hi, outline=False)
        for j in range(1, 6):
            p = _lerp((x0, by), top, j / 6.0)
            _seg(ctx, (p[0] - 6, p[1]), (p[0] + 6, p[1]), 2, shade(dark, 0.8), outline=False)
        for j in range(3):
            p = _lerp((x0, by), top, 0.7 + 0.1 * j)
            _poly(ctx, [p, (p[0] - 22, p[1] - 6), (p[0] - 16, p[1] + 3)], base, lw=1.2)
            _poly(ctx, [p, (p[0] + 22, p[1] - 10), (p[0] + 14, p[1] - 2)], dark, lw=1.2)


def _near(ctx, W, H, P, off, Pw):
    by = 0.95 * H
    _wave(ctx, W, H, off, Pw, lambda xn: H * (0.915 + 0.006 * math.sin(TAU * 3 * xn)),
          H, _lt(GRASS, P), outline=False)
    _poly(ctx, [(-0.1 * W, 0.935 * H), (1.1 * W, 0.935 * H), (1.1 * W, H), (-0.1 * W, H)],
          _lt(EARTH, P), outline=True, lw=2.0)

    # cọc tre (hàng cọc đánh dấu bờ) và đá mốc
    for xw, h in _STAKES:
        for sx in _copies(xw * 2.0 * W, off, 2.0 * W, W, -0.1, 1.1):
            hh = 46 * h
            _cast(ctx, [(sx - 4, by + 2), (sx + 4, by + 2), (sx + 14 * P["shadow"] * 0.2 + 6, by + 6)], P, 0.25)
            _seg(ctx, (sx, by), (sx, by - hh), 4, _lt(WOOD, P))
    for xw in (0.36, 0.62):
        for sx in _copies(xw * W * 2.0 / 2.0 * 2.0, off, 2.0 * W, W, -0.1, 1.1):
            _cast(ctx, [(sx - 14, by + 4), (sx + 14, by + 4), (sx + 10, by + 10), (sx - 10, by + 10)], P, 0.25)
            _poly(ctx, [(sx - 13, by), (sx - 6, by - 12), (sx + 8, by - 10), (sx + 13, by)], _lt((0.52, 0.50, 0.46), P), lw=1.5)

    for xn, ww, _ in _REEDS[:10]:
        for sx in _copies(xn * 2.0 * W, off, 2.0 * W, W, -0.3, 1.3):
            _circle(ctx, sx, H * 0.97, 5 + 6 * ww, _lt(GRASS_D, P), outline=False)

    for sx in _copies(0.10 * W, off, 2.0 * W, W, -0.25, 1.25):
        _banyan(ctx, W, H, P, sx)
    for xn, lean, so in _BAMBOO:
        for sx in _copies(0.90 * W + xn * 0.06 * W, off, 2.0 * W, W, -0.1, 1.1):
            _bamboo(ctx, W, H, P, sx, lean, so)

    for xn, h, ph in _REEDS:
        for sx in _copies(xn * 2.0 * W, off, 2.0 * W, W, -0.3, 1.3):
            if 0.16 * W < sx < 0.84 * W:
                continue
            hh = 40 * h + 12 * ph
            for j in range(3):
                tx = sx + (j - 1) * 6 + 4 * ph
                _seg(ctx, (sx + (j - 1) * 4, by - 0.035 * H), (tx, by - 0.035 * H - hh), 2.5,
                     _lt(GRASS_D, P), outline=False)
            _seg(ctx, (sx, by - 0.035 * H - hh), (sx + 6, by - 0.035 * H - hh - 10), 1.5,
                 _lt((0.55, 0.45, 0.28), P), outline=False)


# ---------------------------------------------------------------- điểm vào
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    P = _P(tod)
    Pw = 2.0 * W
    ctx.save()
    try:
        if layer in ("sky", "all"):
            _sky(ctx, W, H, P, t)
        if layer in ("far", "all"):
            _far(ctx, W, H, P, cam_x * PX_PER_M * PAR["far"], Pw)
        if layer in ("mid", "all"):
            _mid(ctx, W, H, P, t, cam_x * PX_PER_M * PAR["mid"])
        if layer in ("near", "all"):
            _near(ctx, W, H, P, cam_x * PX_PER_M * PAR["near"], Pw)
    finally:
        ctx.restore()
