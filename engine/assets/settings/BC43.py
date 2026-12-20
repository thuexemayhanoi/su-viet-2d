# -*- coding: utf-8 -*-
"""Bến Chương Dương (BC43): bối cảnh sông có lửa, thủy trại Đại Việt thời Trần.
Kiểu cắt giấy 2D bằng cairo. Chỉ dùng math, random.Random(seed) cục bộ và cairo."""
import math
import random
import cairo

META = {"id": "BC43", "ten": "Bến Chương Dương", "layers": ["sky", "far", "mid", "near"]}

OUT = (0.10, 0.07, 0.05)
TAU = math.tau
PX_PER_M = 40.0
PARALLAX = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}
RED = (0.718, 0.110, 0.110)
GOLD = (1.0, 0.757, 0.027)
ARMOR = (0.365, 0.251, 0.216)
WOOD = (0.36, 0.25, 0.15)
WOOD_LT = (0.52, 0.38, 0.23)
WOOD_DK = (0.20, 0.13, 0.08)
THATCH = (0.56, 0.47, 0.25)
LEAF = (0.22, 0.42, 0.20)
LEAF_DK = (0.12, 0.27, 0.13)
BAMBOO = (0.42, 0.55, 0.26)
EARTH = (0.33, 0.25, 0.17)
FIRE = (1.0, 0.62, 0.18)
REED = (0.45, 0.42, 0.22)

_RNG = random.Random(43)
_STARS = [(_RNG.random(), _RNG.random() * 0.62, 0.6 + 1.3 * _RNG.random(), TAU * _RNG.random())
          for _ in range(50)]
_TUFTS = [_RNG.random() for _ in range(30)]
_REEDS = [(_RNG.random(), 0.9 + 0.08 * _RNG.random(), 0.05 + 0.06 * _RNG.random()) for _ in range(18)]
_CLOUDS = [(0.18, 0.12, 0.10), (0.56, 0.07, 0.13), (0.86, 0.17, 0.085)]
_LIGHTS = (0.16, 0.36, 0.63, 0.84)
_HOUSES = ((0.22, 0.13), (0.46, 0.10), (0.70, 0.12))

TOD = {
    "dawn": dict(top=(0.20, 0.25, 0.42), bot=(0.95, 0.62, 0.42), sun=(1.0, 0.72, 0.42),
                 sun_xy=(0.12, 0.47), shadow=1.6, lamp=0.35, amb=0.75,
                 water=(0.22, 0.32, 0.45), night=False),
    "morning": dict(top=(0.42, 0.68, 0.90), bot=(0.86, 0.93, 0.97), sun=(1.0, 0.94, 0.70),
                    sun_xy=(0.25, 0.20), shadow=0.9, lamp=0.08, amb=1.0,
                    water=(0.20, 0.45, 0.58), night=False),
    "noon": dict(top=(0.30, 0.60, 0.88), bot=(0.78, 0.90, 0.98), sun=(1.0, 0.98, 0.85),
                 sun_xy=(0.50, 0.06), shadow=0.25, lamp=0.0, amb=1.05,
                 water=(0.18, 0.46, 0.58), night=False),
    "dusk": dict(top=(0.22, 0.16, 0.34), bot=(0.95, 0.44, 0.22), sun=(1.0, 0.50, 0.20),
                 sun_xy=(0.88, 0.46), shadow=1.8, lamp=0.6, amb=0.7,
                 water=(0.18, 0.22, 0.36), night=False),
    "night": dict(top=(0.03, 0.04, 0.11), bot=(0.10, 0.12, 0.24), sun=(0.92, 0.93, 0.82),
                  sun_xy=(0.72, 0.18), shadow=0.6, lamp=1.0, amb=0.42,
                  water=(0.05, 0.09, 0.16), night=True),
}


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _shade(c, k):
    return tuple(min(1.0, max(0.0, v * k)) for v in c)


def _set(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _fill(ctx, pts, c, a=1.0, outline=False, lw=1.6):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _set(ctx, c, a)
    if outline:
        ctx.fill_preserve()
        _set(ctx, OUT)
        ctx.set_line_width(lw)
        ctx.stroke()
    else:
        ctx.fill()


def _seg(ctx, p, q, w, c, a=1.0):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(w)
    _set(ctx, c, a)
    ctx.move_to(*p)
    ctx.line_to(*q)
    ctx.stroke()


def _circ(ctx, x, y, r, c, a=1.0, outline=False):
    ctx.arc(x, y, r, 0, TAU)
    _set(ctx, c, a)
    if outline:
        ctx.fill_preserve()
        _set(ctx, OUT)
        ctx.set_line_width(1.5)
        ctx.stroke()
    else:
        ctx.fill()


def _glow(ctx, x, y, r, c, a):
    if a <= 0.01:
        return
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, c[0], c[1], c[2], a)
    g.add_color_stop_rgba(1, c[0], c[1], c[2], 0.0)
    ctx.set_source(g)
    ctx.arc(x, y, r, 0, TAU)
    ctx.fill()


def _flicker(t, k=0):
    return 0.85 + 0.12 * math.sin(t * 9.0 + k) + 0.05 * math.sin(t * 23.0 + 1.3 * k)


def _skew(cfg):
    return -(cfg["sun_xy"][0] - 0.5) * 2 * cfg["shadow"] * 0.6


def _side(cfg):
    """+1 nếu nguồn sáng ở bên phải, -1 nếu bên trái."""
    return 1 if cfg["sun_xy"][0] >= 0.5 else -1


def _ground_shadow(ctx, x, y, w, h, sk, alpha):
    ctx.set_source_rgba(0, 0, 0, alpha)
    ctx.move_to(x - w / 2, y)
    ctx.line_to(x + w / 2, y)
    ctx.line_to(x + w / 2 + sk * h, y + 0.08 * h)
    ctx.line_to(x - w / 2 + sk * h, y + 0.08 * h)
    ctx.close_path()
    ctx.fill()


# ---------------------------------------------------------------- trời
def _sky(ctx, W, H, t, cfg):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0.0, *cfg["top"])
    g.add_color_stop_rgb(0.72, *cfg["bot"])
    g.add_color_stop_rgb(1.0, *_mix(cfg["bot"], cfg["water"], 0.4))
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()
    mx, my = cfg["sun_xy"][0] * W, cfg["sun_xy"][1] * H
    r = 0.055 * H
    if cfg["night"]:
        for fx, fy, sz, ph in _STARS:
            a = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(t * 1.7 + ph))
            _circ(ctx, fx * W, fy * H, sz, (0.95, 0.95, 0.85), a)
        _glow(ctx, mx, my, r * 4.5, (0.85, 0.90, 1.0), 0.35)
        _circ(ctx, mx, my, r, cfg["sun"])
        _circ(ctx, mx + r * 0.42, my - r * 0.18, r * 0.92, cfg["top"], 0.95)
        return
    _glow(ctx, mx, my, r * 4.0, cfg["sun"], 0.45)
    _circ(ctx, mx, my, r, cfg["sun"])
    base = _mix(_mix(cfg["bot"], (1, 1, 1), 0.6), cfg["sun"], 0.2)
    lo = _shade(_mix(base, cfg["top"], 0.3), 0.92)
    for cx, cy, s in _CLOUDS:
        x, y, w = cx * W, cy * H, s * W
        # đáy mây phẳng kiểu cắt giấy: tối ở dưới, sáng ở trên
        for col, oy in ((lo, 0.06), (base, 0.0)):
            ctx.new_path()
            ctx.arc(x, y + oy * w, 0.22 * w, math.pi, TAU)
            ctx.arc(x + 0.28 * w, y + 0.04 * w + oy * w, 0.18 * w, math.pi * 1.1, TAU)
            ctx.arc(x - 0.28 * w, y + 0.08 * w + oy * w, 0.14 * w, math.pi, TAU)
            ctx.close_path()
            _set(ctx, col)
            ctx.fill()


def _far(ctx, W, H, t, cfg):
    col = _mix(_mix(cfg["water"], (0.45, 0.42, 0.55), 0.5), cfg["bot"], 0.35)
    pts = []
    for i in range(41):
        u = (-1.0 + 3.0 * i / 40)
        y = 0.40 * H + 0.07 * H * math.sin(u * 3.1 + 0.6) + 0.035 * H * math.sin(u * 7.3 + 1.9)
        pts.append((u * W, y))
    _fill(ctx, pts + [(2 * W, 0.66 * H), (-W, 0.66 * H)], col)
    pts2 = [(x, y + 0.05 * H + 0.02 * H * math.sin(x * 0.01)) for x, y in pts]
    _fill(ctx, pts2 + [(2 * W, 0.66 * H), (-W, 0.66 * H)], _shade(col, 0.82))


# ---------------------------------------------------------------- thủy trại
def _water(ctx, W, H, t, cfg):
    top = 0.60 * H
    g = cairo.LinearGradient(0, top, 0, 0.92 * H)
    g.add_color_stop_rgb(0, *_mix(cfg["water"], (1, 1, 1), 0.15))
    g.add_color_stop_rgb(1, *_shade(cfg["water"], 0.7))
    ctx.set_source(g)
    ctx.rectangle(-W, top, 3 * W, 0.32 * H)
    ctx.fill()
    lamp = cfg["lamp"]
    # vệt sáng mặt trời/trăng trên nước
    sx = cfg["sun_xy"][0] * W
    for i in range(6):
        y = top + (0.03 + 0.045 * i) * H
        _seg(ctx, (sx - (10 + 9 * i), y), (sx + (10 + 9 * i), y), 2.5, cfg["sun"], 0.45 - 0.05 * i)
    for i in range(10):
        y = top + (0.02 + 0.028 * i) * H
        x = ((i * 0.173 + t * 0.02 * (1 + i % 3)) % 1.3 - 0.15) * W
        _seg(ctx, (x, y), (x + 0.03 * W, y), 2, _mix(cfg["water"], (1, 1, 1), 0.4), 0.4)
    for k, lx in enumerate(_LIGHTS):
        x = lx * W
        a = 0.45 * lamp * _flicker(t, k)
        if a > 0.01:
            g2 = cairo.LinearGradient(0, top, 0, top + 0.25 * H)
            g2.add_color_stop_rgba(0, FIRE[0], FIRE[1], FIRE[2], a)
            g2.add_color_stop_rgba(1, FIRE[0], FIRE[1], FIRE[2], 0)
            ctx.set_source(g2)
            ctx.rectangle(x - 0.02 * W, top, 0.04 * W, 0.25 * H)
            ctx.fill()


def _palisade(ctx, W, H, cfg):
    base = 0.62 * H
    col = _shade(WOOD_DK, cfg["amb"] + 0.1)
    x = -0.5 * W
    while x < 1.5 * W:
        h = 0.07 * H * (0.9 + 0.1 * math.sin(x * 0.05))
        _fill(ctx, [(x - 0.01 * W, base), (x + 0.01 * W, base), (x, base - h)], col, outline=True, lw=1.0)
        x += 0.024 * W


def _house(ctx, cx, base, w, h, cfg, t, k):
    amb, lamp = cfg["amb"], cfg["lamp"]
    sd = _side(cfg)
    lw = max(3.0, 0.008 * h)
    wood, thatch = _shade(WOOD, amb), _shade(THATCH, amb)
    # bóng phản chiếu trên nước
    ctx.set_source_rgba(0, 0, 0, 0.18)
    ctx.rectangle(cx - w * 0.45, base + 0.02 * h, w * 0.9, 0.5 * h)
    ctx.fill()
    for px in (-0.42, -0.14, 0.14, 0.42):
        x = cx + px * w
        _seg(ctx, (x, base - 0.01 * h), (x, base + 0.45 * h), lw, _shade(WOOD_DK, amb + 0.1))
    plat_y = base - 0.02 * h
    _fill(ctx, [(cx - w * 0.55, plat_y), (cx + w * 0.55, plat_y), (cx + w * 0.55, base),
                (cx - w * 0.55, base)], wood, outline=True, lw=1.2)
    wt = plat_y - 0.55 * h
    _fill(ctx, [(cx - w * 0.45, plat_y), (cx + w * 0.45, plat_y), (cx + w * 0.45, wt), (cx - w * 0.45, wt)],
          _shade(WOOD_LT, amb), outline=True, lw=1.2)
    for j in range(1, 5):
        yy = wt + j * (plat_y - wt) / 5
        _seg(ctx, (cx - w * 0.45, yy), (cx + w * 0.45, yy), 1.2, WOOD_DK, 0.5)
    # mặt vách quay lưng nguồn sáng tối hơn
    xs = cx - sd * w * 0.45
    _fill(ctx, [(xs, wt), (xs + -sd * 0.0 + sd * -0.0 + (-sd) * 0 + sd * w * 0.0, wt),
                (xs + sd * 0.0, plat_y), (xs, plat_y)], WOOD_DK, 0.0)
    x2 = cx + (-sd) * w * 0.45
    x3 = x2 + sd * w * 0.18
    _fill(ctx, [(x2, wt), (x3, wt), (x3, plat_y), (x2, plat_y)], (0, 0, 0), 0.22)
    rt = wt - 0.42 * h
    _fill(ctx, [(cx - w * 0.62, wt), (cx + w * 0.62, wt), (cx + w * 0.22, rt), (cx - w * 0.22, rt)],
          thatch, outline=True, lw=1.4)
    # nửa mái phía khuất sáng tối hơn
    if sd > 0:
        _fill(ctx, [(cx - w * 0.22, rt), (cx - w * 0.62, wt), (cx - w * 0.30, wt)], (0, 0, 0), 0.28)
    else:
        _fill(ctx, [(cx + w * 0.22, rt), (cx + w * 0.62, wt), (cx + w * 0.30, wt)], (0, 0, 0), 0.28)
    # bóng mái đổ xuống vách
    _fill(ctx, [(cx - w * 0.45, wt), (cx + w * 0.45, wt), (cx + w * 0.45, wt + 0.07 * h),
                (cx - w * 0.45, wt + 0.07 * h)], (0, 0, 0), 0.3)
    warm = _mix(WOOD_DK, FIRE, min(1.0, lamp * _flicker(t, k)))
    for wx in (-0.25, 0.1):
        x0 = cx + wx * w
        _fill(ctx, [(x0, wt + 0.15 * h), (x0 + 0.14 * w, wt + 0.15 * h),
                    (x0 + 0.14 * w, wt + 0.38 * h), (x0, wt + 0.38 * h)], warm, outline=True, lw=1.0)
        _seg(ctx, (x0 + 0.07 * w, wt + 0.15 * h), (x0 + 0.07 * w, wt + 0.38 * h), 1.0, WOOD_DK)
        if lamp > 0.3:
            _glow(ctx, x0 + 0.07 * w, wt + 0.27 * h, 0.35 * w, FIRE, 0.35 * lamp)
    # thang lên sàn và đèn lồng treo
    lx = cx + w * 0.30
    _seg(ctx, (lx, plat_y), (lx + 0.1 * w, base + 0.30 * h), 1.8, WOOD_DK)
    _seg(ctx, (lx + 0.1 * w - 4, plat_y), (lx + 0.1 * w + 2, base + 0.30 * h), 1.8, WOOD_DK)
    _seg(ctx, (cx - w * 0.5, plat_y - 0.30 * h), (cx - w * 0.5, plat_y - 0.18 * h), 1.0, OUT)
    _circ(ctx, cx - w * 0.5, plat_y - 0.15 * h, 0.04 * h, _mix(RED, FIRE, lamp), outline=True)


def _tower(ctx, cx, base, H, cfg, t):
    h = 0.30 * H
    amb = cfg["amb"]
    top = base - h
    for dx in (-0.05, 0.05):
        _seg(ctx, (cx + dx * H, base), (cx + dx * H * 0.7, top), 0.012 * H, _shade(WOOD_DK, amb + 0.1))
    _seg(ctx, (cx - 0.045 * H, base - 0.05 * H), (cx + 0.035 * H, base - 0.17 * H), 0.006 * H, WOOD_DK)
    _fill(ctx, [(cx - 0.09 * H, top), (cx + 0.09 * H, top), (cx + 0.09 * H, top - 0.012 * H),
                (cx - 0.09 * H, top - 0.012 * H)], _shade(WOOD_LT, amb), outline=True, lw=1.2)
    _fill(ctx, [(cx - 0.07 * H, top - 0.012 * H), (cx + 0.07 * H, top - 0.012 * H),
                (cx + 0.07 * H, top - 0.07 * H), (cx - 0.07 * H, top - 0.07 * H)],
          _shade(WOOD, amb), outline=True, lw=1.2)
    _fill(ctx, [(cx - 0.03 * H, top - 0.03 * H), (cx + 0.03 * H, top - 0.03 * H),
                (cx + 0.03 * H, top - 0.06 * H), (cx - 0.03 * H, top - 0.06 * H)],
          _mix(WOOD_DK, FIRE, cfg["lamp"]))
    _fill(ctx, [(cx - 0.09 * H, top - 0.07 * H), (cx + 0.09 * H, top - 0.07 * H), (cx, top - 0.13 * H)],
          _shade(THATCH, amb), outline=True, lw=1.4)
    pole_top = top - 0.22 * H
    _seg(ctx, (cx - 0.03 * H, top - 0.1 * H), (cx - 0.03 * H, pole_top), 0.005 * H, WOOD_DK)
    w = math.sin(t * 3.0) * 0.006 * H
    x0, y0 = cx - 0.03 * H, pole_top
    fw, fh = 0.09 * H, 0.06 * H
    ctx.move_to(x0, y0)
    ctx.curve_to(x0 + fw * 0.3, y0 + w, x0 + fw * 0.6, y0 - w, x0 + fw, y0 + w)
    ctx.line_to(x0 + fw, y0 + fh + w)
    ctx.curve_to(x0 + fw * 0.6, y0 + fh - w, x0 + fw * 0.3, y0 + fh + w, x0, y0 + fh)
    ctx.close_path()
    _set(ctx, _shade(RED, amb))
    ctx.fill_preserve()
    _set(ctx, OUT)
    ctx.set_line_width(1.2)
    ctx.stroke()
    _seg(ctx, (x0 + fw * 0.2, y0 + fh * 0.5), (x0 + fw * 0.8, y0 + fh * 0.5), 1.5, GOLD, 0.9)


def _boat(ctx, cx, y, L, cfg):
    amb = cfg["amb"]
    ctx.set_source_rgba(0, 0, 0, 0.2)
    ctx.rectangle(cx - L * 0.4, y + 0.06 * L, L * 0.8, 0.03 * L)
    ctx.fill()
    _fill(ctx, [(cx - L / 2, y - 0.02 * L), (cx + L / 2, y - 0.02 * L),
                (cx + L * 0.42, y + 0.06 * L), (cx - L * 0.4, y + 0.06 * L)],
          _shade(WOOD, amb), outline=True, lw=1.4)
    _fill(ctx, [(cx - L * 0.4, y + 0.03 * L), (cx + L * 0.42, y + 0.03 * L),
                (cx + L * 0.42, y + 0.06 * L), (cx - L * 0.4, y + 0.06 * L)], (0, 0, 0), 0.25)
    _seg(ctx, (cx - L * 0.45, y - 0.02 * L), (cx + L * 0.45, y - 0.02 * L), 2, _shade(GOLD, amb), 0.9)
    _seg(ctx, (cx, y - 0.02 * L), (cx, y - 0.25 * L), 2.2, WOOD_DK)


def _mid(ctx, W, H, t, cfg):
    _water(ctx, W, H, t, cfg)
    _palisade(ctx, W, H, cfg)
    for k, (hx, hw) in enumerate(_HOUSES):
        _house(ctx, hx * W, 0.60 * H, hw * W, 0.16 * H, cfg, t, k)
    _tower(ctx, 0.575 * W, 0.60 * H, H, cfg, t)
    _boat(ctx, 0.34 * W, 0.70 * H, 0.22 * W, cfg)
    _boat(ctx, 0.78 * W, 0.74 * H, 0.16 * W, cfg)


# ---------------------------------------------------------------- bờ gần
def _tree(ctx, x, H, cfg, sk, t):
    amb = cfg["amb"]
    sd = _side(cfg)
    base, top = 0.90 * H, 0.20 * H
    h = base - top
    _ground_shadow(ctx, x, base, 0.05 * H, h * 0.5, sk, 0.35)
    trunk = [(x - 0.024 * H, base), (x + 0.024 * H, base), (x + 0.010 * H, top), (x - 0.010 * H, top)]
    _fill(ctx, trunk, _shade((0.30, 0.22, 0.14), amb), outline=True)
    _fill(ctx, [(x - sd * 0.024 * H, base), (x - sd * 0.004 * H, base), (x - sd * 0.002 * H, top),
                (x - sd * 0.010 * H, top)], (0, 0, 0), 0.25)
    for dx in (-0.06, 0.06):
        _seg(ctx, (x + dx * H * 0.4, 0.45 * H), (x + dx * H, 0.88 * H), 2.2, _shade(WOOD_DK, amb + 0.1))
    blobs = ((-0.07, -0.05, 0.10), (0.06, -0.08, 0.11), (0.0, 0.02, 0.12), (-0.11, 0.06, 0.07), (0.11, 0.03, 0.07))
    for ox, oy, r in blobs:
        _circ(ctx, x + ox * H, top + oy * H, r * H, _shade(LEAF_DK, amb), outline=True)
    for ox, oy, r in ((-0.04, -0.06, 0.07), (0.05, -0.02, 0.08)):
        _circ(ctx, x + (ox + sd * 0.02) * H, top + (oy - 0.02) * H, r * H, _shade(LEAF, amb), 0.95)
        _circ(ctx, x + (ox + sd * 0.035) * H, top + (oy - 0.035) * H, r * H * 0.5,
              _shade(_mix(LEAF, cfg["sun"], 0.3), amb), 0.8)


def _bamboo(ctx, x, H, cfg, sk, t):
    amb = cfg["amb"]
    _ground_shadow(ctx, x, 0.9 * H, 0.08 * H, 0.5 * H, sk, 0.3)
    for i, dx in enumerate((-0.012, 0.0, 0.014, 0.03)):
        bx = x + dx * H
        top = (0.14 + 0.05 * (i % 2)) * H
        sway = math.sin(t * 1.3 + i) * 0.004 * H
        _seg(ctx, (bx, 0.92 * H), (bx + sway, top), 0.012 * H, _shade(BAMBOO, amb), 1.0)
        for j in range(1, 6):
            yy = 0.92 * H - j * (0.92 * H - top) / 6
            _seg(ctx, (bx + sway * 0.1, yy), (bx + sway * 0.1 + 0.008 * H, yy), 1.5, _shade(BAMBOO, amb * 0.7))
        for s in (-1, 1):
            _fill(ctx, [(bx + sway, top), (bx + sway + s * 0.05 * H, top + 0.02 * H),
                        (bx + sway + s * 0.03 * H, top + 0.06 * H)], _shade(LEAF, amb), outline=True, lw=1.0)


def _torch(ctx, x, H, cfg, t, k):
    amb = cfg["amb"]
    base, top = 0.90 * H, 0.50 * H
    _ground_shadow(ctx, x, base, 0.015 * H, 0.4 * H, _skew(cfg), 0.3)
    _seg(ctx, (x, base), (x, top), 0.012 * H, _shade(WOOD_DK, amb + 0.1))
    _seg(ctx, (x - 0.008 * H, top), (x + 0.008 * H, top), 0.02 * H, _shade(WOOD, amb))
    f = _flicker(t, k + 2)
    lamp = max(0.25, cfg["lamp"])
    _glow(ctx, x, top - 0.02 * H, 0.22 * H * lamp * f + 0.05 * H, FIRE, 0.55 * cfg["lamp"] + 0.05)
    fy = top - 0.02 * H
    _fill(ctx, [(x - 0.012 * H, fy), (x + 0.012 * H, fy), (x + 0.003 * H, fy - (0.05 + 0.02 * f) * H),
                (x - 0.004 * H, fy - (0.04 + 0.03 * (f - 0.5)) * H)], (1.0, 0.85, 0.35))


def _pier(ctx, x0, x1, H, cfg, t):
    amb = cfg["amb"]
    y = 0.84 * H
    for px in range(int(x0), int(x1) + 1, int(0.06 * H)):
        _seg(ctx, (px, y), (px, 0.97 * H), 0.012 * H, _shade(WOOD_DK, amb + 0.1))
    for i in range(7):
        yy = y + i * 0.012 * H
        _fill(ctx, [(x0, yy), (x1, yy), (x1, yy + 0.010 * H), (x0, yy + 0.010 * H)],
              _shade(WOOD_LT, amb), outline=True, lw=1.0)


def _near(ctx, W, H, t, cfg):
    amb = cfg["amb"]
    sk = _skew(cfg)
    _fill(ctx, [(-W, 0.90 * H), (2 * W, 0.90 * H), (2 * W, H), (-W, H)], _shade(EARTH, amb))
    for fx in _TUFTS:
        x = (fx * 3 - 1) * W
        _fill(ctx, [(x - 6, 0.90 * H), (x + 6, 0.90 * H), (x, 0.88 * H - 4)], _shade(LEAF, amb))
    _pier(ctx, -W, 0.20 * W, H, cfg, t)
    _pier(ctx, 0.80 * W, 2 * W, H, cfg, t)
    _tree(ctx, 0.06 * W, H, cfg, sk, t)
    _bamboo(ctx, 0.95 * W, H, cfg, sk, t)
    _torch(ctx, 0.14 * W, H, cfg, t, 0)
    _torch(ctx, 0.86 * W, H, cfg, t, 3)
    for rx, ry, hh in _REEDS:
        x = rx * W
        if 0.2 * W < x < 0.8 * W and ry < 0.95:
            continue
        for k in range(3):
            _seg(ctx, (x + k * 4, 0.97 * H), (x + k * 4 + math.sin(t + k) * 3, (0.97 - hh * 2.2) * H),
                 2.2, _shade(REED, amb))


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    cfg = TOD.get(tod, TOD["morning"])
    names = META["layers"] if layer == "all" else [layer]
    for name in names:
        if name not in PARALLAX:
            continue
        dx = -cam_x * PX_PER_M * PARALLAX[name]
        ctx.save()
        ctx.translate(dx, 0)
        if name == "sky":
            _sky(ctx, W, H, t, cfg)
        elif name == "far":
            _far(ctx, W, H, t, cfg)
        elif name == "mid":
            _mid(ctx, W, H, t, cfg)
        elif name == "near":
            _near(ctx, W, H, t, cfg)
        ctx.restore()
