# -*- coding: utf-8 -*-
"""BC41 - Vạn Kiếp, sông Lục Đầu (ngã sáu sông). Preset: river. Bối cảnh cắt giấy 2D vẽ bằng cairo.

Lớp: sky · far · mid (sáu nhánh sông uốn, cù lao, bến, nhà tranh) · near (bờ, đa, tre, cọc, lau sậy).
Thị sai: far 5%, mid 25%, near 100%. Vật tuần hoàn vẽ ở các bản sao để luôn có mặt trong khung.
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
NET = (0.55, 0.50, 0.40)

RIDGE_SPEC_A = ((1, 0.22, 0.3), (2, 0.12, 1.3), (3, 0.07, 0.2), (5, 0.03, 2.1), (9, 0.01, 0.7))
RIDGE_SPEC_B = ((1, 0.16, 2.2), (2, 0.10, 0.4), (4, 0.05, 1.7), (7, 0.02, 0.9))
CLOUDS = ((0.12, 0.16, 1.0), (0.52, 0.09, 1.3), (0.82, 0.24, 0.8))

_RNG = random.Random(41)
_SCRUB = [(_RNG.random(), _RNG.randrange(5), 0.7 + 0.6 * _RNG.random()) for _ in range(8)]
_RIPPLE = [(_RNG.random(), _RNG.random(), _RNG.random()) for _ in range(12)]
_REEDS = [(_RNG.random(), 0.8 + 0.7 * _RNG.random(), _RNG.random()) for _ in range(18)]
_STAKES = [(0.04 + 0.92 * k / 13.0, 0.8 + 0.4 * _RNG.random()) for k in range(14)]
_BRANCH_PH = [_RNG.random() * TAU for _ in range(6)]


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
    """Bóng đổ hướng ra xa mặt trời (mặt trời bên trái -> bóng sang phải)."""
    return -(P["sunx"] - 0.5) * 2.0 * P["shadow"] * 0.12 * W


def _cast(ctx, pts, P, a=0.30):
    _rgba(ctx, (0.05, 0.05, 0.08), a)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.fill()


def _copies(xw, off, Pw, W, lo, hi):
    """Vị trí màn hình của vật tuần hoàn, giữ những vị trí trong [lo, hi] theo W."""
    out = []
    sx = ((xw - off + 0.5 * W) % Pw) - 0.5 * W
    for cand in (sx - Pw, sx, sx + Pw):
        if lo * W <= cand <= hi * W:
            out.append(cand)
    return out


def _wave(ctx, W, off, Pw, yfun, bottom, col, outline=False):
    pts = []
    x = -0.1 * W
    step = W / 40.0
    while x <= 1.1 * W:
        pts.append((x, yfun(((x + off) / Pw) % 1.0)))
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

    sx, sy = P["sunx"] * W, P["suny"] * H
    r = min(W, H) * 0.05
    if P["sun_on"]:
        # quầng sáng mềm bằng gradient tỏa, một lần vẽ thay vì nhiều vòng
        halo = cairo.RadialGradient(sx, sy, r * 0.8, sx, sy, r * 4.5)
        halo.add_color_stop_rgba(0, *P["sun"], 0.55)
        halo.add_color_stop_rgba(1, *P["sun"], 0.0)
        ctx.set_source(halo)
        ctx.arc(sx, sy, r * 4.5, 0, TAU)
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

    lit = _lt((0.98, 0.98, 0.96), P)
    sh = shade(lit, 0.80)
    for xn, yn, s in CLOUDS:
        x = ((xn * 2 * W + t * 0.6 * W) % (2 * W)) - 0.4 * W
        y = yn * H
        for dx, dy, rr in ((0, 6, 22), (24, 2, 28), (50, 6, 20), (-22, 10, 16)):
            ctx.arc(x + dx * s, y + dy * s + 5 * s, rr * s, 0, TAU)
        ctx.set_source_rgb(*sh)
        ctx.fill()
        for dx, dy, rr in ((0, 0, 22), (24, -8, 28), (50, 0, 20), (-22, 4, 16)):
            ctx.arc(x + dx * s, y + dy * s, rr * s, 0, TAU)
        ctx.set_source_rgb(*lit)
        ctx.fill()


# ---------------------------------------------------------------- núi xa
def _far(ctx, W, H, P, off, Pw):
    rim = _lt((1.0, 0.95, 0.80), P)
    _wave(ctx, W, off, Pw, lambda xn: H * (0.46 - 0.25 * (0.6 + _ridge(xn, RIDGE_SPEC_A))),
          H * 0.6, _lt(RIDGE_A, P), outline=True)
    # viền sáng cạnh mặt trời trên đỉnh núi xa (rim light)
    _wave(ctx, W, off, Pw, lambda xn: H * (0.46 - 0.25 * (0.6 + _ridge(xn, RIDGE_SPEC_A)) - 0.012),
          H * 0.6, _rgba_mix(rim, 0.25), outline=False)
    _wave(ctx, W, off, Pw, lambda xn: H * (0.50 - 0.22 * (0.6 + _ridge(xn, RIDGE_SPEC_B))),
          H * 0.6, _lt(RIDGE_B, P), outline=True)
    g = cairo.LinearGradient(0, H * 0.40, 0, H * 0.54)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.0)
    g.add_color_stop_rgba(0.5, *_lt((0.95, 0.96, 0.98), P), 0.32)
    g.add_color_stop_rgba(1, 1, 1, 1, 0.0)
    ctx.rectangle(0, H * 0.40, W, H * 0.14)
    ctx.set_source(g)
    ctx.fill()


def _rgba_mix(c, a):
    return (c[0], c[1], c[2])


# ---------------------------------------------------------------- nhà tranh
def _hut(ctx, W, H, P, sx, yb, sc, night=False):
    dx = _shadow_dx(P, W) * 0.6
    _cast(ctx, [(sx - 34 * sc, yb), (sx + 34 * sc, yb), (sx + 34 * sc + dx, yb + 6 * sc),
                (sx - 34 * sc + dx, yb + 6 * sc)], P, 0.28)
    wl = _lt(WALL, P)
    wd = shade(wl, 0.74)
    th = _lt(THATCH, P)
    thd = shade(th, 0.70)
    _poly(ctx, [(sx - 28 * sc, yb), (sx + 28 * sc, yb), (sx + 28 * sc, yb - 26 * sc), (sx - 28 * sc, yb - 26 * sc)], wl, lw=1.5)
    _poly(ctx, [(sx + 4 * sc, yb), (sx + 28 * sc, yb), (sx + 28 * sc, yb - 26 * sc), (sx + 4 * sc, yb - 26 * sc)], wd, outline=False)
    _poly(ctx, [(sx - 38 * sc, yb - 24 * sc), (sx + 38 * sc, yb - 24 * sc), (sx, yb - 56 * sc)], th, lw=1.8)
    _poly(ctx, [(sx, yb - 56 * sc), (sx + 38 * sc, yb - 24 * sc), (sx, yb - 24 * sc)], thd, outline=False)
    _poly(ctx, [(sx - 7 * sc, yb), (sx + 6 * sc, yb), (sx + 6 * sc, yb - 14 * sc), (sx - 7 * sc, yb - 14 * sc)],
          (0.16, 0.10, 0.07), lw=1.0)
    if night:  # ánh đèn dầu trong nhà
        _circle(ctx, sx + 14 * sc, yb - 13 * sc, 4 * sc, (1.0, 0.8, 0.4), outline=False)


# ---------------------------------------------------------------- sông: vùng hợp lưu và nhánh uốn
# (21/12, báo cáo P24: sáu nhánh hội về một điểm ở chân trời kèm sáu đường kẻ thẳng trông như bản đồ.)
# Nay: một vùng nước hợp lưu rộng giữa cảnh; ba nhánh lùi xa về chân trời, hẹp dần; ba nhánh tiến về
# phía người xem, rộng dần. Viền tối chỉ ở mép ngoài của cả khối nước.
# (đích: (x/W, y/H), bề rộng đầu/cuối theo W, biên độ uốn theo W)
_BRANCHES = (((-0.06, 0.548), 0.009, 0.0025, 0.008),
             ((0.64, 0.515), 0.007, 0.0018, 0.006),
             ((1.08, 0.552), 0.009, 0.003, 0.008),
             ((-0.08, 0.960), 0.030, 0.062, 0.020),
             ((0.42, 0.990), 0.034, 0.072, 0.024),
             ((1.06, 0.900), 0.028, 0.056, 0.020))


def _pool(W, H, off):
    return (0.52 * W - off * 0.2, 0.62 * H), 0.16 * W, 0.030 * H


def _branch_pts(C, rx, ry, E, w0, w1, amp, phase, t):
    """tâm và hai mép một nhánh từ mép vùng hợp lưu tới E."""
    th = math.atan2((E[1] - C[1]) / ry, (E[0] - C[0]) / rx)
    S = (C[0] + 0.80 * rx * math.cos(th), C[1] + 0.80 * ry * math.sin(th))
    dx, dy = E[0] - S[0], E[1] - S[1]
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln, dx / ln
    mid, L, R = [], [], []
    n = 16
    for i in range(n + 1):
        u = i / n
        m = amp * math.sin(math.pi * u) * math.sin(TAU * 0.8 * u + phase + 0.4 * t)
        w = w0 + (w1 - w0) * u ** 1.25
        cx, cy = S[0] + dx * u + nx * m, S[1] + dy * u + ny * m
        mid.append((cx, cy, w))
        L.append((cx + nx * w, cy + ny * w))
        R.append((cx - nx * w, cy - ny * w))
    return mid, L + R[::-1]


def _ellipse_path(ctx, C, rx, ry):
    ctx.save()
    ctx.translate(*C)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()


def _mid(ctx, W, H, P, t, off):
    sand = _lt(SAND, P)
    water = mix(_lt(WATER, P), P["hor"], 0.18)
    by = 0.95 * H
    _poly(ctx, [(-0.2 * W, H * 0.5), (1.2 * W, H * 0.5), (1.2 * W, by), (-0.2 * W, by)], sand, outline=False)
    g = cairo.LinearGradient(0, H * 0.5, 0, H * 0.66)
    g.add_color_stop_rgba(0, *P["hor"], 0.45)
    g.add_color_stop_rgba(1, *P["hor"], 0.0)
    ctx.rectangle(0, H * 0.5, W, H * 0.16)
    ctx.set_source(g)
    ctx.fill()

    for hx in _copies(0.15 * W, off, 2.0 * W, W, -0.2, 1.2):
        _hut(ctx, W, H, P, hx, H * 0.615, 0.85, night=P is TOD["night"])

    C, rx, ry = _pool(W, H, off)
    branches = []
    for k, ((ex, ey), w0, w1, amp) in enumerate(_BRANCHES):
        E = (ex * W - off * (0.08 if ey < 0.6 else 0.3), ey * H)
        branches.append(_branch_pts(C, rx, ry, E, w0 * W, w1 * W, amp * W, _BRANCH_PH[k], t))
    # viền: tô cả khối nước bằng màu viền nới rộng, rồi tô nước đè lên → viền chỉ ở mép ngoài
    def shapes():
        ctx.new_path()
        _ellipse_path(ctx, C, rx, ry)
        yield
        for _, poly in branches:
            ctx.new_path()
            ctx.move_to(*poly[0])
            for q in poly[1:]:
                ctx.line_to(*q)
            ctx.close_path()
            yield
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for _ in shapes():
        ctx.set_line_width(3.0)
        ctx.set_source_rgb(*OUTLINE)
        ctx.stroke()
    for _ in shapes():
        ctx.set_source_rgb(*water)
        ctx.fill()
    # mặt nước vùng hợp lưu sáng hơn về phía trời
    gp = cairo.LinearGradient(0, C[1] - ry, 0, C[1] + ry)
    gp.add_color_stop_rgba(0, *P["hor"], 0.30)
    gp.add_color_stop_rgba(1, *P["hor"], 0.0)
    _ellipse_path(ctx, C, rx * 0.97, ry * 0.9)
    ctx.set_source(gp)
    ctx.fill()

    # hai cù lao có cây giữa vùng hợp lưu
    for dxr, dyr, r in ((-0.42, 0.10, 13), (0.45, -0.05, 10)):
        p = (C[0] + dxr * rx, C[1] + dyr * ry)
        _poly(ctx, [(p[0] - r * 1.6, p[1]), (p[0] + r * 1.6, p[1]), (p[0] + r * 1.1, p[1] + r * 0.45),
                    (p[0] - r * 1.1, p[1] + r * 0.45)], _lt(GRASS, P), lw=1.5)
        _circle(ctx, p[0] - r * 0.4, p[1] - r * 0.6, r * 0.8, _lt(BANYAN, P))
        _circle(ctx, p[0] + r * 0.5, p[1] - r * 0.45, r * 0.6, _lt(BANYAN_L, P))

    sun_c = mix(water, P["sun"], 0.55)
    light = mix(water, (1, 1, 1), 0.45)
    for i, (a, b, c) in enumerate(_RIPPLE):
        mid, _ = branches[3 + i % 3]
        u = 0.15 + 0.80 * ((a + t * 0.08 * (0.5 + b)) % 1.0)
        cx, cy, w = mid[min(len(mid) - 1, int(u * (len(mid) - 1)))]
        p = (cx + (c - 0.5) * 1.2 * w, cy)
        _seg(ctx, (p[0] - 4 - 6 * u, p[1]), (p[0] + 6 + 6 * u, p[1]), 1.0 + 1.5 * u, light, outline=False)
        _seg(ctx, (p[0], p[1] + 2), (p[0] + 4, p[1] + 2), 1.0, sun_c, outline=False)
    for k in range(5):
        x = C[0] + (k / 4.0 - 0.5) * 1.3 * rx + 8 * math.sin(0.3 * t + k)
        _seg(ctx, (x - 10, C[1] + (k % 2) * 0.3 * ry), (x + 12, C[1] + (k % 2) * 0.3 * ry), 1.2, light,
             outline=False)

    # bến đò: cọc gỗ và thuyền neo ở nhánh gần giữa
    mid5, _ = branches[4]
    bx_, by_, _w = mid5[int(0.62 * (len(mid5) - 1))]
    bp = (bx_ - 0.2 * _w, by_)
    s = 0.5 + 0.9 * 0.70
    _cast(ctx, [(bp[0] - 26 * s, bp[1] + 4 * s), (bp[0] + 26 * s, bp[1] + 4 * s),
                (bp[0] + 20 * s, bp[1] + 9 * s), (bp[0] - 20 * s, bp[1] + 9 * s)], P, 0.22)
    hull = [(bp[0] - 26 * s, bp[1]), (bp[0] + 26 * s, bp[1]), (bp[0] + 18 * s, bp[1] + 8 * s),
            (bp[0] - 18 * s, bp[1] + 8 * s)]
    _poly(ctx, hull, _lt(WOOD, P), lw=1.5)
    _seg(ctx, (bp[0] - 14 * s, bp[1] - 14 * s), (bp[0] - 14 * s, bp[1]), 2.5 * s, _lt(WOOD, P))
    _poly(ctx, [(bp[0] - 14 * s, bp[1] - 14 * s), (bp[0] + 4 * s, bp[1] - 10 * s), (bp[0] - 14 * s, bp[1] - 6 * s)],
          _lt((0.78, 0.22, 0.16), P), lw=1.0)
    # lưới phơi trên sào
    for j in range(3):
        px = bp[0] + 30 * s + j * 10 * s
        _seg(ctx, (px, bp[1] - 2), (px, bp[1] - 30 * s), 2 * s, _lt(WOOD, P))
    _poly(ctx, [(bp[0] + 30 * s, bp[1] - 28 * s), (bp[0] + 58 * s, bp[1] - 28 * s),
                (bp[0] + 58 * s, bp[1] - 14 * s), (bp[0] + 30 * s, bp[1] - 14 * s)], _lt(NET, P), lw=1.0)


# ---------------------------------------------------------------- gần: bờ, đa, tre, cọc, lau
def _banyan(ctx, W, H, P, sx):
    by = 0.95 * H
    dx = _shadow_dx(P, W)
    _cast(ctx, [(sx - 30, by), (sx + 30, by), (sx + 30 + dx, by + 12), (sx - 30 + dx, by + 12)], P, 0.28)
    trunk_l = _lt(TRUNK, P)
    trunk_d = shade(trunk_l, 0.72)
    _poly(ctx, [(sx - 16, by), (sx + 16, by), (sx + 9, H * 0.28), (sx - 9, H * 0.28)], trunk_l)
    _poly(ctx, [(sx + 4, by - 2), (sx + 16, by - 2), (sx + 9, H * 0.28), (sx + 3, H * 0.28)], trunk_d, outline=False)
    # rễ phụ buông xuống từ tán
    for ox in (-0.11, 0.09, 0.15):
        _seg(ctx, (sx + ox * W * 0.5, H * 0.22), (sx + ox * W * 0.5 - 4, H * 0.40), 4, trunk_l)
    r = 0.075 * W
    cx, cy = sx, H * 0.17
    base = _lt(BANYAN, P)
    lit = _lt(BANYAN_L, P)
    dark = shade(base, 0.68)
    offs = ((-1.1, 0.25, 0.9), (-0.5, -0.2, 1.0), (0.3, -0.45, 0.95), (1.1, 0.1, 0.9),
            (-0.2, 0.5, 0.9), (0.8, 0.55, 0.8), (-1.3, 0.55, 0.7))
    for ox, oy, k in offs:
        _circle(ctx, cx + ox * r, cy + oy * r, r * k, dark)
    # ánh mặt trời rọi từ phía sunx: đốm sáng đặt lệch về phía nguồn sáng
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
    _wave(ctx, W, off, Pw, lambda xn: H * (0.915 + 0.006 * math.sin(TAU * 3 * xn)), H, _lt(GRASS, P))
    _poly(ctx, [(-0.1 * W, 0.935 * H), (1.1 * W, 0.935 * H), (1.1 * W, H), (-0.1 * W, H)],
          _lt(EARTH, P), outline=True, lw=2.0)

    # cọc tre đánh dấu bờ: thân dày hơn, có đầu vát và bóng
    for xw, h in _STAKES:
        for sx in _copies(xw * 2.0 * W, off, 2.0 * W, W, -0.1, 1.1):
            hh = 46 * h
            _cast(ctx, [(sx - 4, by + 2), (sx + 4, by + 2), (sx + 12 * P["shadow"] * 0.2 + 6, by + 6)], P, 0.25)
            _poly(ctx, [(sx - 3, by), (sx + 3, by), (sx + 2, by - hh), (sx - 2, by - hh - 3)], _lt(WOOD, P), lw=1.2)
    # đá mốc
    for xw in (0.36, 0.62):
        for sx in _copies(xw * W, off, 2.0 * W, W, -0.1, 1.1):
            _cast(ctx, [(sx - 14, by + 4), (sx + 14, by + 4), (sx + 10, by + 10), (sx - 10, by + 10)], P, 0.25)
            _poly(ctx, [(sx - 13, by), (sx - 6, by - 12), (sx + 8, by - 10), (sx + 13, by)],
                  _lt((0.52, 0.50, 0.46), P), lw=1.5)

    for xn, ww, _ in _REEDS[:8]:
        for sx in _copies(xn * 2.0 * W, off, 2.0 * W, W, -0.3, 1.3):
            _circle(ctx, sx, H * 0.97, 5 + 6 * ww, _lt(GRASS_D, P), outline=False)

    for sx in _copies(0.10 * W, off, 2.0 * W, W, -0.25, 1.25):
        _banyan(ctx, W, H, P, sx)
    for xn in (0.0, 0.5):
        for sx in _copies(0.93 * W + xn * 0.02 * W, off, 2.0 * W, W, -0.1, 1.1):
            _bamboo(ctx, W, H, P, sx, 0.3 * (xn - 0.25), xn)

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
