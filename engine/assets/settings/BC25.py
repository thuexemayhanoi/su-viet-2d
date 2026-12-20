# -*- coding: utf-8 -*-
"""Cung điện Hoa Lư (BC25) - nội cảnh điện gỗ, đuốc, ngai rồng.
Cắt giấy 2D bằng cairo, 4 lớp sky/far/mid/near có thị sai theo cam_x.
Lớp tĩnh được cache vào ImageSurface (đệm PAD); chỉ phần động vẽ mỗi khung."""
import math
import random
import cairo

META = {"id": "BC25", "ten": "Cung điện Hoa Lư", "layers": ["sky", "far", "mid", "near"]}
PX_PER_M = 24.0
PARALLAX = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}
OUTLINE = (0.10, 0.07, 0.05)
TAU = math.tau
PAD_FRAC = 0.08

TOD = {
    "dawn":    dict(top=(0.30, 0.32, 0.50), bot=(0.95, 0.62, 0.45), amb=0.62, warm=0.5, sun=(-0.7, 0.30), sun_on=True, star=0.15, glow=0.5),
    "morning": dict(top=(0.45, 0.66, 0.86), bot=(0.90, 0.88, 0.78), amb=0.90, warm=0.2, sun=(-0.6, 0.50), sun_on=True, star=0.0, glow=0.2),
    "noon":    dict(top=(0.42, 0.66, 0.92), bot=(0.86, 0.90, 0.92), amb=1.00, warm=0.1, sun=(-0.1, 0.90), sun_on=True, star=0.0, glow=0.1),
    "dusk":    dict(top=(0.20, 0.18, 0.35), bot=(0.90, 0.45, 0.25), amb=0.55, warm=0.6, sun=(0.7, 0.30), sun_on=True, star=0.2, glow=0.7),
    "night":   dict(top=(0.02, 0.03, 0.08), bot=(0.10, 0.10, 0.20), amb=0.38, warm=1.0, sun=(0.0, 0.0), sun_on=False, star=1.0, glow=1.0),
}

_rng = random.Random(25)
_STARS = [(_rng.random(), _rng.random() * 0.5, 0.6 + _rng.random() * 1.0) for _ in range(24)]
_TREES = [(i / 7.0 + _rng.random() * 0.05, 0.9 + _rng.random() * 0.5) for i in range(8)]
_cache = {}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _lit(E, c):
    k = E["amb"]
    w = E["warm"] * 0.07
    return (min(1.0, c[0] * k + w), min(1.0, c[1] * k), min(1.0, c[2] * k * (1.0 - w)))


def _fillp(ctx, pts, rgb, ol=False, lw=1.5, a=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _c(ctx, rgb, a)
    if ol:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _rect(ctx, x0, y0, x1, y1, rgb, ol=False, lw=1.5, a=1.0):
    _fillp(ctx, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], rgb, ol, lw, a)


def _line(ctx, p, q, w, rgb, a=1.0, ol=False):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if ol:
        ctx.set_line_width(w + 3)
        _c(ctx, OUTLINE)
        ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()
    ctx.set_line_width(w)
    _c(ctx, rgb, a)
    ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()


def _disk(ctx, x, y, r, rgb, a=1.0):
    ctx.arc(x, y, r, 0, TAU)
    _c(ctx, rgb, a)
    ctx.fill()


def _glow(ctx, x, y, r, rgb, a):
    if a <= 0.01:
        return
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, rgb[0], rgb[1], rgb[2], a)
    g.add_color_stop_rgba(1, rgb[0], rgb[1], rgb[2], 0.0)
    ctx.set_source(g)
    ctx.arc(x, y, r, 0, TAU)
    ctx.fill()


def _ellipse(ctx, x, y, rx, ry, rgb):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1.0, 0, TAU)
    ctx.restore()
    _c(ctx, rgb)
    ctx.fill_preserve()
    ctx.set_line_width(1.8)
    _c(ctx, OUTLINE)
    ctx.stroke()


def _pine(ctx, x, base, s, col):
    _fillp(ctx, [(x - 14 * s, base + 4 * s), (x + 16 * s, base + 4 * s), (x + 10 * s, base + 8 * s), (x - 10 * s, base + 8 * s)],
           (0.05, 0.04, 0.03), a=0.35)
    _line(ctx, (x, base), (x, base - 26 * s), 4 * s, (0.25, 0.16, 0.09), ol=True)
    for k in range(3):
        y = base - (26 + k * 22) * s
        w = (32 - k * 8) * s
        _fillp(ctx, [(x, y - 36 * s), (x + w, y), (x - w, y)], _mix(col, (0.05, 0.12, 0.08), k * 0.15), ol=True, lw=1.2)


def _bamboo(ctx, x, base, h, col):
    for i, dx in enumerate((-7, 0, 8)):
        top = base - h * (0.8 + 0.2 * (i % 2))
        _line(ctx, (x + dx, base), (x + dx + 3, top), 4, col, ol=True)
        for j in range(1, 5):
            yy = base - (top and (base - top)) * j / 5
            _line(ctx, (x + dx - 3, yy), (x + dx + 5, yy), 1.5, OUTLINE)
        for j in range(3):
            yy = top + 14 + j * 18
            _fillp(ctx, [(x + dx + 3, yy), (x + dx + 24, yy + 7), (x + dx + 4, yy + 5)], _mix(col, (0.1, 0.3, 0.1), 0.4), ol=True, lw=1)
            _fillp(ctx, [(x + dx + 3, yy + 4), (x + dx - 18, yy + 11), (x + dx + 2, yy + 9)], _mix(col, (0.1, 0.3, 0.1), 0.4), ol=True, lw=1)


# ---------------------------------------------------------------- sky
def _sky(ctx, W, H, E):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *E["top"])
    g.add_color_stop_rgb(1, *E["bot"])
    ctx.set_source(g)
    ctx.rectangle(-W, 0, 3 * W, H)
    ctx.fill()
    if E["star"] > 0:
        for fx, fy, r in _STARS:
            _disk(ctx, fx * W, fy * H, r, (0.95, 0.95, 1.0), E["star"] * 0.7)
    if E["tod"] in ("night", "dusk"):
        mx, my, mr = 0.80 * W, 0.13 * H, 0.045 * H
        _glow(ctx, mx, my, mr * 3, (0.80, 0.85, 1.0), 0.25)
        _disk(ctx, mx, my, mr, (0.96, 0.94, 0.82), 0.95)
    elif E["sun_on"]:
        sx, sy = W * (0.5 - E["sun"][0] * 0.45), H * (0.5 - E["sun"][1] * 0.42)
        _glow(ctx, sx, sy, H * 0.30, (1.0, 0.95, 0.70), 0.45)
        _disk(ctx, sx, sy, H * 0.05, (1.0, 0.96, 0.75), 0.95)


# ---------------------------------------------------------------- far
def _karst(u):
    return (0.50 - 0.20 * max(0.0, math.cos(u * 3.2 + 0.6)) ** 1.5
            - 0.10 * max(0.0, math.cos(u * 6.1 + 2.0)) ** 2)


def _far(ctx, W, H, E):
    haze = _mix(E["bot"], E["top"], 0.25)
    col = _mix(_lit(E, (0.24, 0.28, 0.28)), haze, 0.45)
    pts = [((-0.1 + 1.2 * i / 24) * W, _karst(-0.1 + 1.2 * i / 24) * H) for i in range(25)]
    pts += [(1.1 * W, 0.8 * H), (-0.1 * W, 0.8 * H)]
    _fillp(ctx, pts, col)
    pc = _mix(_lit(E, (0.12, 0.24, 0.16)), haze, 0.25)
    for u, s in _TREES:
        x = (-0.05 + u * 1.1) * W
        _pine(ctx, x, 0.72 * H, s * 1.1, pc)
    _rect(ctx, -0.1 * W, 0.66 * H, 1.1 * W, 0.80 * H, haze, a=0.3)
    _rect(ctx, -0.1 * W, 0.74 * H, 1.1 * W, 0.80 * H, _lit(E, (0.18, 0.30, 0.16)))  # sân cỏ


# ---------------------------------------------------------------- mid
def _mid_static(ctx, W, H, E):
    wood = _lit(E, (0.32, 0.19, 0.10))
    dark = _lit(E, (0.14, 0.08, 0.05))
    red = _lit(E, (0.55, 0.10, 0.08))
    gold = _lit(E, (0.88, 0.68, 0.22))
    tile = _lit(E, (0.18, 0.15, 0.14))
    yH, yF = 0.80 * H, H
    # sàn gỗ và thảm
    _rect(ctx, -0.1 * W, yH, 1.1 * W, yF, _lit(E, (0.40, 0.25, 0.14)))
    for i in range(7):
        _line(ctx, (0.5 * W, yH), ((-0.1 + i * 0.2) * W, yF), 1.5, dark, 0.5)
    # vách giữa (giữa hai cột), hai bên mở ra sân
    _rect(ctx, 0.22 * W, 0.24 * H, 0.78 * W, yH, wood)
    for i in range(1, 14):
        _line(ctx, ((0.22 + i * 0.04) * W, 0.24 * H), ((0.22 + i * 0.04) * W, yH), 1.3, dark, 0.5)
    # lan can hai bên và bậc thềm
    for a, b in ((0.0, 0.22), (0.78, 1.0)):
        _rect(ctx, a * W, yH - 0.10 * H, b * W, yH - 0.08 * H, red, ol=True, lw=1.2)
        for i in range(8):
            x = (a + (b - a) * i / 7.0) * W
            _line(ctx, (x, yH - 0.08 * H), (x, yH), 4, red, ol=True)
    # mái ngói, xà ngang, đầu đao
    _fillp(ctx, [(0.0, 0.26 * H), (0.08 * W, 0.15 * H), (0.22 * W, 0.07 * H), (0.78 * W, 0.07 * H),
                 (0.92 * W, 0.15 * H), (W, 0.26 * H), (W, 0.30 * H), (0.0, 0.30 * H)], tile, ol=True)
    for k in range(4):
        y = (0.10 + k * 0.045) * H
        _line(ctx, (0.15 * W - k * 0.02 * W, y), (0.85 * W + k * 0.02 * W, y), 2, dark, 0.7)
        for j in range(18):
            x = (0.12 + j * 0.044) * W
            _line(ctx, (x, y), (x, y + 0.04 * H), 1, dark, 0.4)
    _rect(ctx, 0.0, 0.28 * H, W, 0.31 * H, red, ol=True, lw=1.5)   # xà ngang
    for sx, d in ((0.02, 1), (0.98, -1)):
        ctx.move_to(sx * W, 0.27 * H)
        ctx.curve_to((sx + 0.02 * d) * W, 0.20 * H, (sx + 0.06 * d) * W, 0.14 * H, (sx + 0.09 * d) * W, 0.12 * H)
        _c(ctx, OUTLINE); ctx.set_line_width(7); ctx.stroke_preserve()
        _c(ctx, gold); ctx.set_line_width(4); ctx.stroke()
    _line(ctx, (0.22 * W, 0.07 * H), (0.78 * W, 0.07 * H), 7, gold)
    # cột đỏ + chân cột đá + bóng
    for xp in (0.22, 0.78):
        dx = 0.05 * W * (1 if (E["sun_on"] and E["sun"][0] < 0) else -1 if E["sun_on"] else (1 if xp > 0.5 else -1))
        _fillp(ctx, [((xp - 0.016) * W, yH), ((xp + 0.016) * W, yH), ((xp + 0.016) * W + dx, yH + 0.10 * H),
                     ((xp - 0.016) * W + dx, yH + 0.10 * H)], (0.03, 0.02, 0.02), a=0.35)
        _rect(ctx, (xp - 0.016) * W, 0.31 * H, (xp + 0.016) * W, yH, red, ol=True)
        _rect(ctx, (xp - 0.011) * W, 0.31 * H, (xp - 0.005) * W, yH, _mix(red, (1, 0.5, 0.4), 0.25), a=0.5)
        _rect(ctx, (xp - 0.024) * W, yH - 0.04 * H, (xp + 0.024) * W, yH, gold, ol=True, lw=1.2)
    # bệ ba bậc
    for k, (x0, y0) in enumerate(((0.34, 0.76), (0.37, 0.73), (0.40, 0.70))):
        _rect(ctx, x0 * W, y0 * H, (1 - x0) * W, (y0 + 0.04) * H, _lit(E, (0.46 - 0.04 * k, 0.15, 0.11)), ol=True)
    _rect(ctx, 0.34 * W, 0.78 * H, 0.66 * W, yH, _lit(E, (0.36, 0.12, 0.09)), ol=True)
    # ngai: lưng cong, thân vàng, rồng uốn
    _fillp(ctx, [(0.45 * W, 0.70 * H), (0.455 * W, 0.40 * H), (0.5 * W, 0.34 * H), (0.545 * W, 0.40 * H), (0.55 * W, 0.70 * H)],
           gold, ol=True)
    _rect(ctx, 0.43 * W, 0.58 * H, 0.57 * W, 0.62 * H, red, ol=True)
    ctx.move_to(0.47 * W, 0.67 * H)
    ctx.curve_to(0.53 * W, 0.62 * H, 0.47 * W, 0.52 * H, 0.52 * W, 0.46 * H)
    ctx.curve_to(0.54 * W, 0.43 * H, 0.50 * W, 0.40 * H, 0.52 * W, 0.38 * H)
    _c(ctx, dark); ctx.set_line_width(4); ctx.stroke()
    _disk(ctx, 0.512 * W, 0.385 * H, 0.004 * W, red)
    _disk(ctx, 0.5 * W, 0.32 * H, 0.012 * W, gold)
    # lư hương
    for sx in (0.40, 0.60):
        _fillp(ctx, [((sx - 0.015) * W, 0.69 * H), ((sx + 0.015) * W, 0.69 * H), ((sx + 0.010) * W, 0.72 * H), ((sx - 0.010) * W, 0.72 * H)],
               gold, ol=True, lw=1.2)
    # thảm đỏ
    _fillp(ctx, [(0.42 * W, yH), (0.58 * W, yH), (0.72 * W, yF), (0.28 * W, yF)], _lit(E, (0.60, 0.10, 0.09)), ol=True)
    _line(ctx, (0.42 * W, yH), (0.28 * W, yF), 4, gold)
    _line(ctx, (0.58 * W, yH), (0.72 * W, yF), 4, gold)
    # tre và chậu cảnh nhìn ra sân
    bc = _lit(E, (0.25, 0.45, 0.20))
    _bamboo(ctx, 0.06 * W, 0.74 * H, 0.30 * H, bc)
    _bamboo(ctx, 0.94 * W, 0.74 * H, 0.26 * H, bc)


def _mid_live(ctx, W, H, E):
    t = E["t"]
    red = _lit(E, (0.52, 0.10, 0.08))
    sw = 0.008 * W * math.sin(t * 1.3)
    for x0 in (0.235, 0.765):
        s = 1 if x0 < 0.5 else -1
        pts = [(x0 * W, 0.31 * H), ((x0 + 0.07 * s) * W, 0.31 * H),
               ((x0 + 0.055 * s) * W + sw, 0.62 * H), ((x0 + 0.005 * s) * W + sw * 0.5, 0.62 * H)]
        _fillp(ctx, pts, red, ol=True, lw=1.2)
    _glow(ctx, 0.5 * W, 0.55 * H, 0.2 * W, (1.0, 0.70, 0.35), 0.2 * E["glow"])
    if E["tod"] not in ("night", "dusk"):   # tia nắng chéo qua gian bên
        for i in range(3):
            x = (0.04 + i * 0.05) * W
            _fillp(ctx, [(x, 0.3 * H), (x + 0.03 * W, 0.3 * H), (x + 0.16 * W, 0.8 * H), (x + 0.10 * W, 0.8 * H)],
                   (1, 0.95, 0.7), a=0.07)


# ---------------------------------------------------------------- near
def _near_static(ctx, W, H, E):
    wood = _lit(E, (0.20, 0.11, 0.06))
    dark = _lit(E, (0.12, 0.07, 0.04))
    gold = _lit(E, (0.88, 0.68, 0.22))
    _rect(ctx, -0.1 * W, 0.92 * H, 1.1 * W, H, _lit(E, (0.22, 0.14, 0.08)))
    for fy in (0.95, 0.975):
        _line(ctx, (-0.1 * W, fy * H), (1.1 * W, fy * H), 2.5, dark, 0.6)
    for x0, x1 in ((-0.05, 0.07), (0.93, 1.05)):
        _rect(ctx, x0 * W, -0.05 * H, x1 * W, 0.92 * H, wood, ol=True, lw=2)
        _rect(ctx, x0 * W, 0.10 * H, x1 * W, 0.13 * H, gold, ol=True, lw=1.2)
    for u in (0.02, 0.97):
        _ellipse(ctx, u * W, 0.90 * H, 0.05 * W, 0.04 * H, _lit(E, (0.14, 0.26, 0.14)))
    for lx, ly, r in ((0.10, 0.22, 0.030), (0.90, 0.22, 0.030), (0.50, 0.16, 0.024)):
        _line(ctx, (lx * W, 0.0), (lx * W, ly * H - r * H), 2, dark)
        _ellipse(ctx, lx * W, ly * H, r * H * 0.85, r * H, _lit(E, (0.70, 0.12, 0.08)))
        _line(ctx, (lx * W, ly * H - r * H), (lx * W, ly * H + r * H), 1.5, gold, 0.9)
    for tx in (0.12, 0.88):
        _fillp(ctx, [((tx - 0.03) * W, 0.92 * H), ((tx + 0.09) * W * (1 if tx < .5 else -1) + (tx - .06) * W * (0 if tx < .5 else 0) , 0.93 * H),
                     ((tx + 0.02) * W, 0.94 * H)], (0.03, 0.02, 0.02), a=0.3)
        _line(ctx, (tx * W, 0.92 * H), (tx * W, 0.50 * H), 8, dark, ol=True)
        _fillp(ctx, [((tx - 0.018) * W, 0.49 * H), ((tx + 0.018) * W, 0.49 * H),
                     ((tx + 0.010) * W, 0.53 * H), ((tx - 0.010) * W, 0.53 * H)], gold, ol=True, lw=1.2)
    edge = max(0.0, 1.0 - E["amb"]) * 0.6
    g = cairo.RadialGradient(0.5 * W, 0.5 * H, 0.3 * H, 0.5 * W, 0.5 * H, 0.8 * W)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.0)
    g.add_color_stop_rgba(1, 0, 0, 0, edge)
    ctx.set_source(g)
    ctx.rectangle(-0.1 * W, 0, 1.2 * W, H)
    ctx.fill()


def _near_live(ctx, W, H, E):
    t = E["t"]
    for tx in (0.12, 0.88):
        fx = tx * W
        fl = 1.0 + 0.1 * math.sin(t * 9.0 + tx * 7.0)
        _glow(ctx, fx, 0.44 * H, 0.30 * H * fl, (1.0, 0.55, 0.15), 0.45 * E["warm"] + 0.1)
        for i in range(3):
            flick = 1.0 + 0.15 * math.sin(t * 11.0 + i * 2.1 + tx * 9.0)
            r = H * (0.035 - 0.008 * i) * flick
            sway = math.sin(t * 7.0 + i) * 0.004 * W
            _disk(ctx, fx + sway, 0.45 * H - i * 0.012 * H, r, (1.0, 0.85 - 0.25 * i, 0.30 - 0.12 * i), 0.95)


# ---------------------------------------------------------------- cache
def _surface(key, W, H, painter, E):
    if key in _cache:
        return _cache[key]
    pad = int(PAD_FRAC * W)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W + 2 * pad, H)
    c = cairo.Context(s)
    c.translate(pad, 0)
    painter(c, W, H, E)
    if len(_cache) > 24:
        _cache.clear()
    _cache[key] = (s, pad)
    return _cache[key]


def _blit(ctx, surf_pad):
    surf, pad = surf_pad
    ctx.set_source_surface(surf, -pad, 0)
    ctx.paint()


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    E = dict(TOD.get(tod, TOD["morning"]))
    E["t"] = t
    E["tod"] = tod if tod in TOD else "morning"
    names = ["sky", "far", "mid", "near"] if layer == "all" else [layer]
    fn = {"sky": _sky, "far": _far, "mid": _mid_static, "near": _near_static}
    for name in names:
        if name not in PARALLAX:
            continue
        ctx.save()
        pad = int(PAD_FRAC * W)
        off = max(-pad + 1, min(pad - 1, cam_x * PX_PER_M * PARALLAX[name]))
        key = (name, W, H, E["tod"])
        surf = _surface(key, W, H, fn[name], E)
        ctx.translate(-off, 0)
        _blit(ctx, surf)
        if name == "mid":
            _mid_live(ctx, W, H, E)
        elif name == "near":
            _near_live(ctx, W, H, E)
        ctx.restore()
