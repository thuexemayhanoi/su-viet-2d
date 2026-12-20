# -*- coding: utf-8 -*-
"""BC56 – Đa Căng – Trà Lân (Thành, P39, ngày): thành nhỏ bên sông Lam.
Lớp sky/far/mid/near, thị sai theo cam_x, ánh sáng theo tod. Bản tối ưu < 50 ms."""
import math
import cairo
from random import Random

TAU = math.tau
META = {"id": "BC56", "ten": "Đa Căng – Trà Lân", "layers": ["sky", "far", "mid", "near"]}
OUT = (0.10, 0.07, 0.05)
RED = (0.718, 0.110, 0.110)
GOLD = (1.000, 0.757, 0.027)
BRONZE = (0.365, 0.251, 0.216)
SH = (0.05, 0.03, 0.02)
PAR = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}
PX_PER_M = 9.0

TOD = {
    "dawn":    dict(top=(0.80, 0.52, 0.50), bot=(0.99, 0.80, 0.58), sun=(1.0, 0.72, 0.42),
                    sx=0.10, sy=0.62, shear=1.5, lit=0.78, haze=(0.98, 0.74, 0.62), night=False),
    "morning": dict(top=(0.42, 0.66, 0.88), bot=(0.86, 0.93, 0.97), sun=(1.0, 0.95, 0.80),
                    sx=0.30, sy=0.30, shear=0.9, lit=0.92, haze=(0.80, 0.88, 0.92), night=False),
    "noon":    dict(top=(0.30, 0.58, 0.90), bot=(0.78, 0.90, 0.98), sun=(1.0, 0.99, 0.92),
                    sx=0.50, sy=0.08, shear=0.2, lit=1.0, haze=(0.82, 0.90, 0.95), night=False),
    "dusk":    dict(top=(0.36, 0.30, 0.50), bot=(0.98, 0.56, 0.36), sun=(1.0, 0.56, 0.30),
                    sx=0.90, sy=0.60, shear=-1.5, lit=0.74, haze=(0.90, 0.56, 0.48), night=False),
    "night":   dict(top=(0.03, 0.05, 0.12), bot=(0.12, 0.16, 0.28), sun=(0.80, 0.85, 0.95),
                    sx=0.72, sy=0.22, shear=0.0, lit=0.32, haze=(0.18, 0.22, 0.36), night=True),
}

_r = Random(56)
STARS = [(_r.random(), _r.random() * 0.5, 0.6 + _r.random() * 1.2) for _ in range(40)]
_r = Random(57)
CLOUDS = [(_r.random(), 0.08 + _r.random() * 0.22, 0.7 + _r.random() * 0.6) for _ in range(4)]


def _gen(seed, specs):
    rng = Random(seed)
    out = []
    for kind, n in specs:
        for _ in range(n):
            out.append((rng.random(), kind, rng.random(), rng.random(), rng.random()))
    out.sort(key=lambda it: it[0])
    return out


MID_ITEMS = _gen(561, [("tower", 3), ("hut", 4), ("bamboo", 4)])
NEAR_ITEMS = _gen(562, [("da", 2), ("pillar", 2), ("drum", 2), ("rack", 2), ("stake", 8),
                        ("grass", 22), ("bamboo", 3), ("basket", 2)])
CANOPY = [(-0.60, 0.12, 0.46, 0.36), (0.60, 0.14, 0.46, 0.36), (0.0, -0.10, 0.60, 0.42),
          (-0.30, 0.40, 0.42, 0.28), (0.32, 0.42, 0.40, 0.27), (0.0, 0.56, 0.58, 0.24)]
AERIAL = [(-0.55, 0.70), (-0.25, 0.95), (0.35, 0.88), (0.62, 0.66)]


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _sh(c, f):
    return tuple(min(1.0, v * f) for v in c)


def _lit(c, cfg):
    return _mix(_sh(c, cfg["lit"]), cfg["haze"], 0.12)


def _set(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _poly(ctx, pts, c, a=1.0, ln=False):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _set(ctx, c, a)
    if ln:
        ctx.fill_preserve()
        ctx.set_line_width(1.5)
        _set(ctx, OUT, a)
        ctx.stroke()
    else:
        ctx.fill()


def _ell(ctx, x, y, rx, ry, c, a=1.0, ln=False):
    if rx <= 0.3 or ry <= 0.3:
        return
    m = ctx.get_matrix()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.set_matrix(m)
    _set(ctx, c, a)
    if ln:
        ctx.fill_preserve()
        ctx.set_line_width(1.3)
        _set(ctx, OUT, a)
        ctx.stroke()
    else:
        ctx.fill()


def _line(ctx, p, q, w, c, a=1.0):
    ctx.set_line_cap(1)
    ctx.set_line_width(w)
    _set(ctx, c, a)
    ctx.move_to(*p)
    ctx.line_to(*q)
    ctx.stroke()


def _sd(cfg):
    return 1 if cfg["sx"] >= 0.5 else -1


def _shadow(ctx, bx, by, h, w, cfg, H):
    a = 0.14 if cfg["night"] else 0.34
    L = cfg["shear"] * h * 0.5
    _ell(ctx, bx + L * 0.5, by + 2, abs(L) * 0.5 + w * 0.6, max(4.0, H * 0.012), SH, a)


def _edge_ok(sx, r, W):
    return sx + r < 0.26 * W or sx - r > 0.74 * W


def _tiled(W, P, shift, u):
    base = (u * P + shift) % P
    for k in (-1, 0, 1):
        sx = base + k * P
        if -200 < sx < W + 200:
            yield sx


def _sky(ctx, W, H, t, cfg):
    g = cairo.LinearGradient(0, 0, 0, H * 0.75)
    g.add_color_stop_rgb(0, *cfg["top"])
    g.add_color_stop_rgb(1, *cfg["bot"])
    ctx.rectangle(0, 0, W, H)
    ctx.set_source(g)
    ctx.fill()
    sx, sy = W * cfg["sx"], H * cfg["sy"]
    if cfg["night"]:
        for u, v, r in STARS:
            _ell(ctx, u * W, v * H, r, r, (0.95, 0.95, 1.0), 0.8)
    s = cfg["sun"]
    rg = cairo.RadialGradient(sx, sy, 0, sx, sy, 0.38 * H)
    rg.add_color_stop_rgba(0, s[0], s[1], s[2], 0.25 if cfg["night"] else 0.55)
    rg.add_color_stop_rgba(1, s[0], s[1], s[2], 0.0)
    ctx.arc(sx, sy, 0.38 * H, 0, TAU)
    ctx.set_source(rg)
    ctx.fill()
    _ell(ctx, sx, sy, 0.045 * H, 0.045 * H, s)
    if cfg["night"]:
        return
    lc = _lit((0.98, 0.98, 0.98), cfg)
    sh = _sh(lc, 0.82)
    for u, v, s_ in CLOUDS:
        x0 = (u * W + t * 12.0 * s_) % W
        for k in (-1, 0, 1):
            cx, cy = x0 + k * W, v * H
            for dx, rx in ((0, 0.07), (0.06, 0.05), (-0.06, 0.05)):
                _ell(ctx, cx + dx * W * s_, cy + 0.006 * H * s_, rx * W * s_, 0.018 * H * s_, sh, 0.8)
                _ell(ctx, cx + dx * W * s_, cy - 0.003 * H * s_, rx * W * s_ * 0.92, 0.015 * H * s_, lc, 0.9)


def _ridge(xw, P, H, amp, ph, base):
    a = TAU * xw / P
    return H * base - H * amp * ((1 + math.sin(3 * a + ph)) / 2 * 0.6 + (1 + math.sin(7 * a + 2.1 * ph)) / 2 * 0.3
                                  + (1 + math.sin(13 * a)) / 2 * 0.1)


def _far(ctx, W, H, shift, P, cfg):
    for amp, ph, base, f in ((0.30, 0.7, 0.56, 0.55), (0.20, 2.0, 0.60, 0.25)):
        c = _mix(_lit((0.36, 0.44, 0.44), cfg), cfg["haze"], f)
        pts = [(x, _ridge(x - shift, P, H, amp, ph, base)) for x in range(-16, int(W) + 40, 16)]
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        ctx.set_line_width(2.5)
        _set(ctx, _sh(c, 1.18), 0.7)
        ctx.stroke_preserve()
        ctx.line_to(W + 40, H)
        ctx.line_to(-16, H)
        ctx.close_path()
        _set(ctx, c)
        ctx.fill()


def _flag(ctx, x, base_y, ln, fw, t, ph):
    top = base_y - ln
    _line(ctx, (x, base_y), (x, top), 2.4, BRONZE)
    fh = ln * 0.42
    tp, bp = [], []
    for i in range(4):
        fx = x + fw * i / 3
        wv = math.sin(t * 4.0 + ph + i * 0.9) * fh * 0.08 * (i / 3)
        tp.append((fx, top + wv))
        bp.append((fx, top + fh + wv))
    _poly(ctx, tp + bp[::-1], RED, ln=True)
    _line(ctx, bp[0], bp[-1], 2.0, GOLD, 0.9)


def _tower(ctx, x, by, tw, th, cfg, t, ph):
    stone = _lit((0.62, 0.52, 0.40), cfg)
    dark = _sh(stone, 0.66)
    sd = _sd(cfg)
    _ell(ctx, x + cfg["shear"] * th * 0.15, by + 2, tw * 0.7, 5, SH, 0.3)
    _poly(ctx, [(x - tw / 2 - 5, by), (x + tw / 2 + 5, by), (x + tw / 2, by - th), (x - tw / 2, by - th)], stone, ln=True)
    a, b = (x + tw * 0.15, x + tw / 2 + 5) if sd > 0 else (x - tw / 2 - 5, x - tw * 0.15)
    _poly(ctx, [(a, by), (b, by), (b - sd * 5, by - th), (a, by - th)], dark, 0.55)
    for j in range(1, 5):
        _line(ctx, (x - tw / 2, by - th * j / 5), (x + tw / 2, by - th * j / 5), 1.0, dark, 0.5)
    d = (0.10, 0.07, 0.05)
    _poly(ctx, [(x - tw * 0.14, by), (x + tw * 0.14, by), (x + tw * 0.14, by - th * 0.28), (x - tw * 0.14, by - th * 0.28)], d)
    for k in (-1, 1):
        _poly(ctx, [(x + k * tw * 0.3 - 4, by - th * 0.62), (x + k * tw * 0.3 + 4, by - th * 0.62),
                    (x + k * tw * 0.3 + 4, by - th * 0.76), (x + k * tw * 0.3 - 4, by - th * 0.76)], d)
    roof = _lit((0.30, 0.20, 0.16), cfg)
    ry = by - th
    _poly(ctx, [(x - tw * 0.75, ry + 4), (x + tw * 0.75, ry + 4), (x + tw * 0.45, ry - th * 0.16),
                (x - tw * 0.45, ry - th * 0.16)], roof, ln=True)
    _line(ctx, (x - tw * 0.72, ry + 3), (x + tw * 0.72, ry + 3), 2.5, GOLD, 0.8)
    _flag(ctx, x, ry - th * 0.16, th * 0.45, tw * 0.9, t, ph)


def _hut(ctx, x, by, s, cfg):
    w, h = 60 * s, 34 * s
    wall = _lit((0.86, 0.80, 0.62), cfg)
    thatch = _lit((0.70, 0.55, 0.30), cfg)
    sd = _sd(cfg)
    _ell(ctx, x + cfg["shear"] * 8 * s, by + 1, w * 0.6, 4, SH, 0.3)
    _poly(ctx, [(x - w / 2, by), (x + w / 2, by), (x + w / 2, by - h), (x - w / 2, by - h)], wall, ln=True)
    _poly(ctx, [(x + w * 0.2 * sd, by), (x + w / 2 * sd, by), (x + w / 2 * sd, by - h), (x + w * 0.2 * sd, by - h)], _sh(wall, 0.7), 0.4)
    _poly(ctx, [(x - w * 0.62, by - h), (x + w * 0.62, by - h), (x, by - h * 1.8)], thatch, ln=True)
    _poly(ctx, [(x - 6 * s, by), (x + 6 * s, by), (x + 6 * s, by - h * 0.5), (x - 6 * s, by - h * 0.5)], (0.18, 0.12, 0.08))


def _bamboo(ctx, x, by, s, cfg):
    g = _lit((0.30, 0.50, 0.22), cfg)
    gl = _sh(g, 1.25)
    sd = _sd(cfg)
    for i in range(4):
        dx = (i - 1.5) * 8 * s
        hh = (120 + 25 * ((i * 7) % 3)) * s
        _line(ctx, (x + dx, by), (x + dx + 3 * s, by - hh), 4.5 * s, _sh(g, 0.7))
        _line(ctx, (x + dx - sd * s, by), (x + dx + 3 * s - sd * s, by - hh), 1.6 * s, gl, 0.8)
        for j in (2, 4):
            yy = by - hh * j / 5
            _line(ctx, (x + dx - 2 * s, yy), (x + dx + 5 * s, yy), 1.0, _sh(g, 0.55), 0.8)
        for j in range(3):
            yy = by - hh * (0.75 + 0.08 * j)
            for k in (-1, 1):
                _line(ctx, (x + dx + 3 * s, yy), (x + dx + 3 * s + k * 15 * s, yy - 6 * s), 1.4 * s, gl if k == sd else g, 0.9)


def _mid(ctx, W, H, shift, P, cfg, t):
    base, wt = 0.64 * H, 0.52 * H
    stone = _lit((0.70, 0.62, 0.50), cfg)
    for u, kind, a, b, c in MID_ITEMS:
        for sx in _tiled(W, P, shift, u):
            if kind == "tower":
                _tower(ctx, sx, base, 80 + 40 * a, 0.2 * H * (0.8 + 0.4 * b), cfg, t, c * TAU)
            elif kind == "hut":
                _hut(ctx, sx, base - 2, 0.8 + 0.5 * a, cfg)
            else:
                _bamboo(ctx, sx, base, 0.8 + 0.5 * a, cfg)
    cr = 0.04 * H
    _poly(ctx, [(-10, wt + cr), (W + 10, wt + cr), (W + 10, base), (-10, base)], stone)
    cell = 22.0
    x = -cell + (shift % cell)
    dk = _sh(stone, 0.75)
    while x < W + cell:
        _poly(ctx, [(x, wt), (x + cell * 0.55, wt), (x + cell * 0.55, wt + cr), (x, wt + cr)], stone)
        _poly(ctx, [(x + cell * 0.38, wt), (x + cell * 0.55, wt), (x + cell * 0.55, wt + cr), (x + cell * 0.38, wt + cr)], dk, 0.5)
        x += cell
    jc = _sh(stone, 0.72)
    hgt = base - wt - cr
    ctx.set_line_width(1.0)
    _set(ctx, jc, 0.4)
    for r in range(4):
        yy = wt + cr + hgt * (r + 1) / 5
        ctx.move_to(0, yy)
        ctx.line_to(W, yy)
        xx = -30 + (shift + r * 11) % 30
        while xx < W:
            ctx.move_to(xx, yy)
            ctx.line_to(xx, yy - hgt / 5)
            xx += 36
    ctx.stroke()
    _line(ctx, (0, wt + 0.5), (W, wt + 0.5), 2, _sh(stone, 1.2), 0.7)
    g = cairo.LinearGradient(0, base - 0.05 * H, 0, base)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.0)
    g.add_color_stop_rgba(1, 0.05, 0.03, 0.02, 0.35)
    ctx.rectangle(0, base - 0.05 * H, W, 0.05 * H)
    ctx.set_source(g)
    ctx.fill()
    rt, rb = base, base + 0.08 * H
    wg = cairo.LinearGradient(0, rt, 0, rb)
    wc = _mix(_lit((0.30, 0.52, 0.60), cfg), cfg["haze"], 0.25)
    wg.add_color_stop_rgb(0, *_sh(wc, 1.12))
    wg.add_color_stop_rgb(1, *_sh(wc, 0.78))
    ctx.rectangle(0, rt, W, rb - rt)
    ctx.set_source(wg)
    ctx.fill()
    for i in range(8):
        yy = rt + (i + 0.5) * (rb - rt) / 8
        xx = (i * 137.0 + t * 30.0 * (1 + i % 3)) % (W + 120) - 60
        _line(ctx, (xx, yy), (xx + 60, yy), 1.5, (0.92, 0.96, 1.0), 0.35)
    if not cfg["night"]:
        for i in range(4):
            xx = cfg["sx"] * W + (i - 1.5) * 18
            _line(ctx, (xx, rt + 6 + i * 2), (xx + 24, rt + 6 + i * 2), 2, cfg["sun"], 0.7)


def _banyan(ctx, bx, by, s, cfg, H):
    h = 0.40 * H * s
    R = 0.19 * H * (0.8 + 0.4 * s)
    bark = _lit((0.34, 0.24, 0.17), cfg)
    sd = _sd(cfg)
    _shadow(ctx, bx, by, h + R, R * 1.1, cfg, H)
    cy = by - h - 0.2 * R
    for dx, ln_ in AERIAL:
        x0 = bx + dx * R
        _line(ctx, (x0, cy + 0.2 * R), (x0 + dx * 0.08 * R, cy + ln_ * R), 2.4, _sh(bark, 1.1), 0.9)
    tw = R * 0.2
    _poly(ctx, [(bx - tw * 1.8, by), (bx - tw * 0.9, by - h * 0.15), (bx - tw * 0.5, by - h), (bx + tw * 0.5, by - h),
                (bx + tw * 0.9, by - h * 0.15), (bx + tw * 1.8, by)], bark, ln=True)
    _poly(ctx, [(bx, by), (bx + sd * tw * 1.8, by), (bx + sd * tw * 0.9, by - h * 0.15), (bx + sd * tw * 0.5, by - h), (bx, by - h)],
          _sh(bark, 0.62), 0.6)
    leaf = _lit((0.20, 0.42, 0.18), cfg)
    ll = _lit((0.42, 0.66, 0.30), cfg)
    for dx, dy, rx, ry in CANOPY:
        ex, ey, erx, ery = bx + dx * R, cy + dy * R, rx * R, ry * R
        _ell(ctx, ex, ey, erx, ery, _sh(leaf, 0.55), 1.0, ln=True)
        _ell(ctx, ex + sd * erx * 0.2, ey - ery * 0.2, erx * 0.75, ery * 0.68, leaf)
        _ell(ctx, ex + sd * erx * 0.38, ey - ery * 0.38, erx * 0.38, ery * 0.3, ll, 0.9)


def _drum(ctx, x, gy, s, cfg, H):
    bz = _lit((0.55, 0.40, 0.18), cfg)
    w, h = 0.05 * H * s, 0.07 * H * s
    sd = _sd(cfg)
    _ell(ctx, x + cfg["shear"] * 6, gy + 2, w * 1.5, 5, SH, 0.32)
    _poly(ctx, [(x - w * 0.8, gy), (x + w * 0.8, gy), (x + w * 1.25, gy - h), (x - w * 1.25, gy - h)], bz, ln=True)
    _poly(ctx, [(x + sd * w * 0.4, gy), (x + sd * w * 0.8, gy), (x + sd * w * 1.25, gy - h), (x + sd * w * 0.6, gy - h)], _sh(bz, 0.65), 0.55)
    _ell(ctx, x, gy - h, w * 1.25, h * 0.14, _sh(bz, 1.2), 1.0, ln=True)
    _ell(ctx, x, gy - h, w * 0.5, h * 0.06, GOLD, 0.85)


def _rack(ctx, x, gy, s, cfg, H):
    wood = _lit((0.42, 0.28, 0.16), cfg)
    h, w = 0.17 * H * s, 0.07 * H * s
    _ell(ctx, x + cfg["shear"] * 6, gy + 2, w * 1.1, 4, SH, 0.3)
    for xx in (x - w, x + w):
        _line(ctx, (xx, gy), (xx, gy - h * 0.7), 5, OUT)
        _line(ctx, (xx, gy), (xx, gy - h * 0.7), 3, wood)
    _line(ctx, (x - w - 3, gy - h * 0.55), (x + w + 3, gy - h * 0.55), 5, OUT)
    _line(ctx, (x - w - 3, gy - h * 0.55), (x + w + 3, gy - h * 0.55), 3, wood)
    for i in range(4):
        sx = x - w * 0.8 + i * w * 0.53
        _line(ctx, (sx, gy - 3), (sx + 4, gy - h), 2.6, OUT)
        _line(ctx, (sx, gy - 3), (sx + 4, gy - h), 1.6, wood)
        _poly(ctx, [(sx + 4, gy - h - 9), (sx + 1.5, gy - h), (sx + 6.5, gy - h)], (0.75, 0.75, 0.78), ln=True)


def _near(ctx, W, H, shift, P, cfg):
    gy0 = 0.88 * H
    c = _lit((0.36, 0.50, 0.22), cfg)
    _poly(ctx, [(-10, gy0), (W + 10, gy0), (W + 10, H + 10), (-10, H + 10)], c)
    _poly(ctx, [(-10, 0.94 * H), (W + 10, 0.94 * H), (W + 10, H + 10), (-10, H + 10)], _sh(c, 0.8))
    _line(ctx, (0, gy0), (W, gy0), 3, _sh(c, 0.7), 0.8)
    gy = 0.90 * H
    sd = _sd(cfg)
    for u, kind, a, b, cc in NEAR_ITEMS:
        for sx in _tiled(W, P, shift, u):
            if kind == "da":
                if _edge_ok(sx, 0.19 * H, W):
                    _banyan(ctx, sx, gy, a, cfg, H)
            elif kind == "pillar":
                if _edge_ok(sx, 0.05 * H, W):
                    ph_ = 0.22 * H * (0.8 + 0.4 * a)
                    st = _lit((0.66, 0.60, 0.50), cfg)
                    _shadow(ctx, sx, gy, ph_, 0.04 * H, cfg, H)
                    _poly(ctx, [(sx - 0.02 * H, gy), (sx + 0.02 * H, gy), (sx + 0.015 * H, gy - ph_), (sx - 0.015 * H, gy - ph_)], st, ln=True)
                    _poly(ctx, [(sx + sd * 0.004 * H, gy), (sx + sd * 0.02 * H, gy), (sx + sd * 0.015 * H, gy - ph_),
                                (sx + sd * 0.004 * H, gy - ph_)], _sh(st, 0.68), 0.5)
                    _poly(ctx, [(sx - 0.03 * H, gy - ph_), (sx + 0.03 * H, gy - ph_), (sx + 0.03 * H, gy - ph_ - 0.012 * H),
                                (sx - 0.03 * H, gy - ph_ - 0.012 * H)], _sh(st, 1.05), ln=True)
            elif kind == "drum":
                if _edge_ok(sx, 0.07 * H, W):
                    _drum(ctx, sx, gy + 0.01 * H, 0.9 + 0.4 * a, cfg, H)
            elif kind == "rack":
                if _edge_ok(sx, 0.09 * H, W):
                    _rack(ctx, sx, gy + 0.01 * H, 0.9 + 0.3 * a, cfg, H)
            elif kind == "bamboo":
                if _edge_ok(sx, 0.07 * H, W):
                    _bamboo(ctx, sx, gy + 0.02 * H, 1.2 + 0.4 * a, cfg)
            elif kind == "basket":
                if _edge_ok(sx, 0.03 * H, W):
                    bw = (0.03 + 0.01 * a) * H
                    _ell(ctx, sx + cfg["shear"] * 4, gy + 0.005 * H, bw * 1.3, 0.008 * H, SH, 0.3)
                    _poly(ctx, [(sx - bw, gy), (sx + bw, gy), (sx + bw * 0.7, gy - bw * 0.9), (sx - bw * 0.7, gy - bw * 0.9)],
                          _lit((0.66, 0.52, 0.30), cfg), ln=True)
                    _ell(ctx, sx, gy - bw * 0.9, bw * 0.7, bw * 0.18, _lit((0.86, 0.74, 0.36), cfg), 1.0, ln=True)
            elif kind == "stake":
                yy = 0.93 * H + 0.02 * H * b
                s_ = 0.8 + 0.4 * a
                wd = _lit((0.45, 0.32, 0.20), cfg)
                _ell(ctx, sx + cfg["shear"] * 3, yy + 1, 6 * s_, 2, SH, 0.3)
                _poly(ctx, [(sx - 4 * s_, yy), (sx + 4 * s_, yy), (sx + 1, yy - 26 * s_), (sx - 1, yy - 26 * s_)], wd, ln=True)
            else:
                g = _lit((0.28, 0.44, 0.18), cfg)
                for k in range(3):
                    _line(ctx, (sx + k * 3, 0.9 * H + 2), (sx + k * 3 + (k - 1) * 4 * a, 0.9 * H - 12 * (0.6 + b)), 2, g)


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """layer: sky | far | mid | near | all ; tod: dawn | morning | noon | dusk | night."""
    cfg = TOD.get(tod, TOD["morning"])
    layers = META["layers"] if layer == "all" else [layer]
    P = 2.0 * W
    k = H / 540.0
    for L in layers:
        if L not in PAR:
            continue
        shift = -cam_x * PX_PER_M * k * PAR[L]
        if L == "sky":
            _sky(ctx, W, H, t, cfg)
        elif L == "far":
            _far(ctx, W, H, shift, P, cfg)
        elif L == "mid":
            _mid(ctx, W, H, shift, P, cfg, t)
        else:
            _near(ctx, W, H, shift, P, cfg)
