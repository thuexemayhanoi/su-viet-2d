# -*- coding: utf-8 -*-
"""BC58 – Tân Bình – Thuận Hóa (cửa sông, biển). Bối cảnh cắt giấy 2D, vẽ bằng cairo."""
import math
import random
import cairo

META = {"id": "BC58", "ten": "Tân Bình – Thuận Hóa", "layers": ["sky", "far", "mid", "near"]}

TAU = math.tau
OUT = (0.18, 0.11, 0.07)
PX_PER_M = 30.0
PARALLAX = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}

TRUNK = (0.36, 0.24, 0.14)
LEAF = (0.27, 0.46, 0.25)
LEAF2 = (0.36, 0.55, 0.30)
BAMBOO = (0.46, 0.62, 0.30)
THATCH = (0.76, 0.58, 0.28)
WALL = (0.86, 0.78, 0.60)
SAND = (0.86, 0.78, 0.58)
GRASS = (0.52, 0.56, 0.30)
MOUNT = (0.28, 0.44, 0.38)
SEA = (0.22, 0.44, 0.52)
RIVER = (0.40, 0.58, 0.60)
HULL = (0.42, 0.26, 0.14)
SAIL = (0.90, 0.84, 0.66)

PAL = {
    "dawn":    dict(top=(0.93, 0.60, 0.46), bot=(0.99, 0.84, 0.66), sun=(1.0, 0.72, 0.42),
                    sx=0.90, sy=0.40, shadow=1.6, amb=(1.0, 0.84, 0.74), night=False, star=0.0),
    "morning": dict(top=(0.44, 0.69, 0.92), bot=(0.80, 0.91, 0.98), sun=(1.0, 0.96, 0.80),
                    sx=0.76, sy=0.20, shadow=0.9, amb=(1.0, 0.99, 0.95), night=False, star=0.0),
    "noon":    dict(top=(0.34, 0.62, 0.90), bot=(0.72, 0.87, 0.97), sun=(1.0, 1.0, 0.95),
                    sx=0.50, sy=0.05, shadow=0.25, amb=(1.02, 1.02, 0.98), night=False, star=0.0),
    "dusk":    dict(top=(0.30, 0.22, 0.42), bot=(0.95, 0.50, 0.30), sun=(1.0, 0.55, 0.25),
                    sx=0.12, sy=0.40, shadow=1.8, amb=(1.0, 0.74, 0.58), night=False, star=0.2),
    "night":   dict(top=(0.03, 0.04, 0.10), bot=(0.12, 0.16, 0.28), sun=(0.85, 0.90, 1.0),
                    sx=0.30, sy=0.18, shadow=0.0, amb=(0.42, 0.48, 0.68), night=True, star=1.0),
}

_RC = {}


def _cl(v):
    return 0.0 if v < 0 else (1.0 if v > 1 else v)


def _mix(a, b, t):
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))


def _lt(rgb, p, k=1.0):
    return tuple(_cl(rgb[i] * p["amb"][i] * k) for i in range(3))


def _sh(rgb, k):
    return tuple(_cl(c * k) for c in rgb)


def _light_dir(p):
    return ((p["sx"] - 0.5) * 2.0, -0.5)


def _poly(ctx, pts, rgb, lw=2.0, outline=True, a=1.0):
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        ctx.set_source_rgba(OUT[0], OUT[1], OUT[2], a)
        ctx.stroke()
    else:
        ctx.fill()


def _disk(ctx, x, y, r, rgb, outline=True, lw=2.0, a=1.0):
    ctx.arc(x, y, max(0.5, r), 0, TAU)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        ctx.set_source_rgba(OUT[0], OUT[1], OUT[2], a)
        ctx.stroke()
    else:
        ctx.fill()


def _seg(ctx, p0, p1, w, rgb, outline=True, lw=2.0):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if outline:
        ctx.set_line_width(w + lw * 1.5)
        ctx.set_source_rgba(OUT[0], OUT[1], OUT[2], 1)
        ctx.move_to(*p0); ctx.line_to(*p1); ctx.stroke()
    ctx.set_line_width(w)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], 1)
    ctx.move_to(*p0); ctx.line_to(*p1); ctx.stroke()


def _ball(ctx, x, y, r, base, p):
    ldx, ldy = _light_dir(p)
    _disk(ctx, x, y, r, _lt(base, p, 0.62))
    _disk(ctx, x + ldx * r * 0.22, y + ldy * r * 0.22, r * 0.78, _lt(base, p, 1.12), outline=False)


def _cast(ctx, x, y, h, w, p, strength=1.0):
    k = p["shadow"]
    dxh = 0.0 if p["night"] else -(p["sx"] - 0.5) * 2.0 * k * 0.9
    a = (0.14 if p["night"] else 0.30) * strength
    ctx.set_source_rgba(0.05, 0.03, 0.02, a)
    ctx.move_to(x - w / 2, y)
    ctx.line_to(x + w / 2, y)
    ctx.line_to(x + w / 2 + dxh * h * 0.5, y + 4)
    ctx.line_to(x - w / 2 + dxh * h * 0.5, y + 4)
    ctx.close_path(); ctx.fill()


def _ridge(W, base, amp, shift, P, seed_ph, step=24):
    key = (W, round(base), round(amp, 1), round(shift, 1), P, seed_ph, step)
    r = _RC.get(key)
    if r is not None:
        return r
    pts = []
    x = -10.0
    while x <= W + 10:
        v = ((x + shift) % P) / P
        f = (0.45 * math.sin(TAU * 2 * v + seed_ph) + 0.30 * math.sin(TAU * 3 * v + seed_ph * 1.7)
             + 0.18 * math.sin(TAU * 7 * v + seed_ph * 0.6) + 0.12 * abs(math.sin(TAU * 5 * v + seed_ph * 2.3)))
        pts.append((x, base - amp * (f + 0.6)))
        x += step
    if len(_RC) > 64:
        _RC.clear()
    _RC[key] = pts
    return pts


def _inst(xs, P, shift, W, pad=120):
    out = []
    for i, xi in enumerate(xs):
        b = (xi + shift) % P
        for k in (-1, 0, 1):
            x = b + k * P
            if -pad <= x <= W + pad:
                out.append((x, i))
    return out


# ---------------------------------------------------------------- vật
def _tree(ctx, x, y, h, base, p):
    tw = 0.045 * h
    _poly(ctx, [(x - tw, y), (x + tw, y), (x + tw * 0.5, y - h * 0.5), (x - tw * 0.5, y - h * 0.5)], _lt(TRUNK, p), 1.6)
    cy = y - h * 0.66
    r = h * 0.24
    for dx, dy, k in ((-0.55, 0.15, 0.85), (0.5, 0.2, 0.8), (0.0, -0.28, 1.0)):
        _ball(ctx, x + dx * r, cy + dy * r, r * k, base, p)


def _bamboo(ctx, x, y, h, p, n=4):
    for i in range(n):
        dx = (i - (n - 1) / 2) * 12
        hh = h * (0.8 + 0.2 * ((i * 37) % 5) / 5)
        _seg(ctx, (x + dx, y), (x + dx + 3, y - hh), 6, _lt(BAMBOO, p), lw=1.4)
        for k in (2, 4):
            yy = y - hh * k / 5
            _seg(ctx, (x + dx, yy), (x + dx + 3, yy - 2), 1, OUT, outline=False)
        for a in (-40, 0, 40):
            ar = math.radians(a - 90)
            tip = (x + dx + 3 + math.cos(ar) * h * 0.14, y - hh + math.sin(ar) * h * 0.12)
            _seg(ctx, (x + dx + 3, y - hh), tip, 3, _lt(LEAF2, p), lw=1.0)


def _house(ctx, x, y, w, h, p, lamp=False):
    side = 1 if _light_dir(p)[0] >= 0 else -1
    _poly(ctx, [(x - w / 2, y), (x + w / 2, y), (x + w / 2, y - h), (x - w / 2, y - h)], _lt(WALL, p), 2.2)
    sx0, sx1 = x - side * w / 2, x - side * w * 0.12
    _poly(ctx, [(sx0, y), (sx1, y), (sx1, y - h), (sx0, y - h)], _lt(WALL, p, 0.74), outline=False)
    _poly(ctx, [(x - w * 0.68, y - h * 0.95), (x + w * 0.68, y - h * 0.95), (x + w * 0.18, y - h * 1.6), (x - w * 0.18, y - h * 1.6)],
          _lt(THATCH, p, 0.8), 2.2)
    _poly(ctx, [(x + side * w * 0.68, y - h * 0.95), (x + side * w * 0.18, y - h * 1.6), (x, y - h * 1.6), (x, y - h * 0.95)],
          _lt(THATCH, p, 1.2), outline=False)
    for i in (1, 2):
        t = i / 3
        yy = y - h * (0.95 + 0.65 * t)
        hw = w * 0.68 * (1 - t) + w * 0.18 * t
        _seg(ctx, (x - hw, yy), (x + hw, yy), 1, _lt(THATCH, p, 0.55), outline=False)
    _seg(ctx, (x - w * 0.2, y - h * 1.6), (x + w * 0.2, y - h * 1.6), 3, _lt(THATCH, p, 0.5), outline=False)
    _poly(ctx, [(x - w * 0.1, y), (x + w * 0.1, y), (x + w * 0.1, y - h * 0.55), (x - w * 0.1, y - h * 0.55)],
          (0.30, 0.20, 0.12) if not lamp else (1.0, 0.80, 0.35), 1.2)
    _poly(ctx, [(x - w * 0.56, y + 3), (x + w * 0.56, y + 3), (x + w * 0.56, y - 3), (x - w * 0.56, y - 3)], _lt(SAND, p, 0.8), 1.0)
    _cast(ctx, x, y + 3, h, w, p, 0.9)


def _rack(ctx, x, y, w, p):
    """Giàn phơi lưới cá."""
    for dx in (-w / 2, w / 2):
        _seg(ctx, (x + dx, y), (x + dx, y - w * 0.7), 3, _lt(TRUNK, p), lw=1.2)
    _seg(ctx, (x - w / 2 - 3, y - w * 0.66), (x + w / 2 + 3, y - w * 0.66), 3, _lt(TRUNK, p), lw=1.2)
    _poly(ctx, [(x - w * 0.45, y - w * 0.64), (x + w * 0.45, y - w * 0.64), (x + w * 0.38, y - w * 0.30), (x - w * 0.38, y - w * 0.28)],
          _lt((0.62, 0.55, 0.40), p), 1.2)
    for i in (1, 2, 3):
        _seg(ctx, (x - w * 0.45 + i * w * 0.22, y - w * 0.63), (x - w * 0.42 + i * w * 0.21, y - w * 0.30), 1, _lt(TRUNK, p, 0.8), outline=False)
    _cast(ctx, x, y, w * 0.7, w, p, 0.6)


def _jar(ctx, x, y, r, p):
    _poly(ctx, [(x - r * 0.6, y - r * 1.6), (x + r * 0.6, y - r * 1.6), (x + r, y - r * 0.7), (x + r * 0.6, y), (x - r * 0.6, y), (x - r, y - r * 0.7)],
          _lt((0.58, 0.34, 0.20), p), 1.6)
    sg = 1 if _light_dir(p)[0] > 0 else -1
    _seg(ctx, (x + 0.35 * sg * r, y - r * 1.3), (x + 0.55 * sg * r, y - r * 0.4), 2, _lt((0.78, 0.50, 0.30), p), outline=False)
    _cast(ctx, x, y, r * 1.5, r * 1.8, p, 0.7)


def _basket_boat(ctx, x, y, r, p):
    """Thuyền thúng úp bên bờ cát."""
    ctx.save(); ctx.translate(x, y); ctx.scale(1, 0.55)
    ctx.arc(0, 0, r, math.pi, TAU); ctx.close_path(); ctx.restore()
    ctx.set_source_rgb(*_lt((0.55, 0.36, 0.18), p)); ctx.fill_preserve()
    ctx.set_line_width(2); ctx.set_source_rgb(*OUT); ctx.stroke()
    for i in (-2, -1, 0, 1, 2):
        _seg(ctx, (x + i * r * 0.35, y), (x + i * r * 0.22, y - r * 0.5), 1, _lt(TRUNK, p, 0.7), outline=False)
    _cast(ctx, x, y, r * 0.5, r * 2, p, 0.8)


def _post(ctx, x, y, h, p):
    _seg(ctx, (x, y), (x, y - h), 7, _lt(TRUNK, p), lw=1.4)
    _disk(ctx, x, y - h, 5, _lt((0.5, 0.35, 0.2), p), lw=1.2)
    _cast(ctx, x, y, h, 10, p, 0.7)


def _boat(ctx, x, y, w, p, sail=True, lamp=False):
    ctx.set_source_rgba(0.05, 0.05, 0.08, 0.25)
    ctx.save(); ctx.translate(x, y + w * 0.05); ctx.scale(w * 0.5, w * 0.05)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore(); ctx.fill()
    _poly(ctx, [(x - w / 2, y - w * 0.10), (x + w / 2, y - w * 0.12), (x + w * 0.38, y + w * 0.02), (x - w * 0.36, y + w * 0.02)], _lt(HULL, p), 2.2)
    _poly(ctx, [(x - w * 0.43, y - w * 0.04), (x + w * 0.42, y - w * 0.06), (x + w * 0.38, y + w * 0.02), (x - w * 0.36, y + w * 0.02)],
          _lt(HULL, p, 0.65), outline=False)
    if sail:
        ms, top = (x, y - w * 0.10), (x, y - w * 0.95)
        _seg(ctx, ms, top, 3, _lt(TRUNK, p), lw=1.4)
        sp = [top, (x + w * 0.36, y - w * 0.55), (x + w * 0.30, y - w * 0.14), ms]
        _poly(ctx, sp, _lt(SAIL, p), 2.0)
        _poly(ctx, sp, _lt(SAIL, p, 0.8), outline=False, a=0.35)
        _seg(ctx, (x + w * 0.02, y - w * 0.80), (x + w * 0.30, y - w * 0.30), 2, _lt(HULL, p, 1.2), outline=False)
    if lamp:
        _disk(ctx, x, y - w * 0.22, 3, (1.0, 0.82, 0.35), outline=False)


def _cloud(ctx, x, y, s, p):
    c = _lt(_mix(p["bot"], (1, 1, 1), 0.75), p)
    ds = ((-0.6, 0.6), (-0.1, 0.9), (0.45, 0.7), (0.9, 0.45))
    ctx.set_source_rgb(*OUT)
    for dx, r in ds:
        ctx.arc(x + dx * s, y, r * s + 2, 0, TAU); ctx.fill()
    ctx.rectangle(x - 1.2 * s - 2, y + 0.1 * s, 2.6 * s + 4, 0.52 * s + 2); ctx.fill()
    ctx.set_source_rgb(*c)
    for dx, r in ds:
        ctx.arc(x + dx * s, y, r * s, 0, TAU); ctx.fill()
    ctx.rectangle(x - 1.2 * s, y + 0.1 * s, 2.6 * s, 0.5 * s); ctx.fill()
    ctx.set_source_rgb(*_sh(c, 0.85))
    ctx.rectangle(x - 1.2 * s, y + 0.38 * s, 2.6 * s, 0.22 * s); ctx.fill()


# ---------------------------------------------------------------- lớp
def _sky(ctx, W, H, t, p, s):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0.0, *p["top"])
    g.add_color_stop_rgb(0.72, *p["bot"])
    g.add_color_stop_rgb(1.0, *p["bot"])
    ctx.set_source(g); ctx.paint()
    sx, sy = p["sx"] * W, p["sy"] * H
    if p["star"] > 0:
        rng = random.Random(58)
        for i in range(36):
            x, y = rng.random() * W, rng.random() * H * 0.52
            r = (0.7 + rng.random() * 1.3) * s
            a = p["star"] * (0.55 + 0.45 * math.sin(t * 2.0 + i))
            ctx.set_source_rgba(1, 1, 0.92, a * 0.9)
            ctx.rectangle(x, y, r * 2, r * 2); ctx.fill()
    halo = cairo.RadialGradient(sx, sy, 10 * s, sx, sy, 300 * s)
    sc = p["sun"]
    halo.add_color_stop_rgba(0, sc[0], sc[1], sc[2], 0.75)
    halo.add_color_stop_rgba(1, sc[0], sc[1], sc[2], 0.0)
    ctx.set_source(halo)
    ctx.rectangle(sx - 300 * s, sy - 300 * s, 600 * s, 600 * s); ctx.fill()
    _disk(ctx, sx, sy, 42 * s, sc, outline=not p["night"], lw=2.0)
    if p["night"]:
        _disk(ctx, sx + 14 * s, sy - 6 * s, 36 * s, _sh(p["top"], 1.6), outline=False, a=0.9)
    rng = random.Random(581)
    for i in range(5):
        cx = rng.random() * 1.4 * W
        cy = (0.08 + 0.22 * rng.random()) * H
        sz = (34 + rng.random() * 28) * s
        spd = (0.8 + rng.random() * 0.8) * 14 * s
        _cloud(ctx, (cx + t * spd) % (1.4 * W) - 0.2 * W, cy, sz, p)


def _far(ctx, W, H, shift, p, s):
    P = 2.0 * W
    back = _ridge(W, 0.50 * H, 0.22 * H, shift * 0.6, P, 0.7)
    _poly(ctx, back + [(W + 10, 0.66 * H), (-10, 0.66 * H)], _mix(p["bot"], _lt(MOUNT, p), 0.45), 1.5)
    front = _ridge(W, 0.58 * H, 0.14 * H, shift, P, 2.1)
    _poly(ctx, front + [(W + 10, 0.66 * H), (-10, 0.66 * H)], _lt(MOUNT, p, 0.9), 2.0)
    if _light_dir(p)[0] > 0.2:
        for (x, y) in front[::4]:
            if y < 0.55 * H:
                _seg(ctx, (x, y + 3), (x + 14 * s, y + 7 * s), 3, _lt(MOUNT, p, 1.3), outline=False)


def _mid(ctx, W, H, shift, p, s):
    P = 2.0 * W
    water = cairo.LinearGradient(0, 0.55 * H, 0, 0.70 * H)
    water.add_color_stop_rgb(0, *_lt(RIVER, p)); water.add_color_stop_rgb(1, *_sh(_lt(SEA, p), 0.85))
    ctx.rectangle(0, 0.56 * H, W, 0.15 * H); ctx.set_source(water); ctx.fill()
    # biển mở ra phía phải, mép cong mềm như cửa sông
    ctx.move_to(W + 10, 0.56 * H)
    ctx.curve_to(0.78 * W, 0.56 * H, 0.66 * W, 0.60 * H, 0.70 * W, 0.70 * H)
    ctx.line_to(W + 10, 0.70 * H); ctx.close_path()
    ctx.set_source_rgba(*_lt(SEA, p, 0.9), 0.85); ctx.fill()
    sc = p["sun"]
    rx = p["sx"] * W
    for i in range(5):
        yy = 0.575 * H + i * 0.024 * H
        ww = (40 - i * 4 + 14 * (i % 2)) * s
        ctx.set_source_rgba(sc[0], sc[1], sc[2], 0.55 - i * 0.08)
        ctx.rectangle(rx - ww / 2 + (i % 3 - 1) * 8 * s, yy, ww, 3 * s); ctx.fill()
    for i in range(7):
        x = 0.74 * W + i * 38 * s
        y = 0.60 * H + (i % 3) * 8 * s
        _seg(ctx, (x, y), (x + 22 * s, y + 2), 2, (0.95, 0.97, 0.98), outline=False)
    # đất liền
    gr = cairo.LinearGradient(0, 0.68 * H, 0, H)
    gr.add_color_stop_rgb(0, *_lt(SAND, p, 1.02)); gr.add_color_stop_rgb(1, *_lt(SAND, p, 0.88))
    ctx.move_to(0, 0.70 * H); ctx.line_to(W, 0.68 * H); ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path()
    ctx.set_source(gr); ctx.fill()
    ctx.set_source_rgba(*OUT, 1); ctx.set_line_width(1.5)
    ctx.move_to(0, 0.70 * H); ctx.line_to(W, 0.68 * H); ctx.stroke()
    for i, (bx, by, k) in enumerate([(0.10 * W, 0.62 * H, 1.0), (0.42 * W, 0.645 * H, 0.8), (0.82 * W, 0.62 * H, 1.1)]):
        for x, _ in _inst([bx], P, shift * 0.5, W, 100):
            _boat(ctx, x, by, 130 * s * k, p, sail=(i != 1), lamp=p["night"])
    # bờ cỏ liền với nền, làng nằm trên bờ
    ridge = _ridge(W, 0.700 * H, 4 * s, shift * 0.5, P, 1.1)
    _poly(ctx, ridge + [(W + 10, 0.74 * H), (-10, 0.74 * H)], _lt(GRASS, p, 0.9), 1.6)
    for xf in (0.05, 0.31, 0.64, 0.92):
        for x, _ in _inst([xf * P * 0.5], P, shift * 0.5, W, 100):
            _house(ctx, x, 0.745 * H, 120 * s, 58 * s, p, lamp=p["night"])
    for xf, kind in ((0.14, 0), (0.25, 1), (0.47, 0), (0.78, 1)):
        for x, _ in _inst([xf * P * 0.5], P, shift * 0.5, W, 100):
            if kind == 0:
                _rack(ctx, x, 0.76 * H, 70 * s, p)
            else:
                _jar(ctx, x, 0.765 * H, 14 * s, p)
    for x, _ in _inst([i * 0.14 * P for i in range(14)], P, shift * 0.5, W, 100):
        _tree(ctx, x, 0.735 * H, 130 * s, LEAF, p)


def _near(ctx, W, H, shift, p, s):
    P = 2.0 * W
    ground = _ridge(W, 0.90 * H, 0.012 * H, shift, P, 0.4)
    _poly(ctx, ground + [(W + 10, H + 10), (-10, H + 10)], _lt(SAND, p, 0.95), 3.0)
    for i in range(7):  # vệt sóng cát
        x = (i * 0.15 + 0.03) * W
        _seg(ctx, (x, 0.935 * H + (i % 2) * 8 * s), (x + 60 * s, 0.935 * H + (i % 2) * 8 * s), 2, _lt(SAND, p, 0.78), outline=False)
    _poly(ctx, [(0, 0.97 * H), (W, 0.95 * H), (W, H), (0, H)], _lt(GRASS, p, 0.9), 2.4)
    rng = random.Random(58)
    for x, _ in _inst([0.92 * P], P, shift, W, 60):
        if x > 0.80 * W:
            _cast(ctx, x, 0.92 * H, 0.58 * H, 0.32 * H, p, 1.2)
            _tree(ctx, x, 0.92 * H, 0.58 * H, LEAF2, p)
    for x, _ in _inst([0.02 * P], P, shift, W, 60):
        if x < 0.18 * W:
            _cast(ctx, x, 0.93 * H, 0.42 * H, 0.12 * H, p, 0.8)
            _bamboo(ctx, x, 0.93 * H, 0.42 * H, p, n=5)
    for xf in (0.25, 0.55, 0.88):
        _bamboo(ctx, xf * W, 0.94 * H, 0.2 * H * (0.8 + 0.4 * rng.random()), p, n=2)
    for x, _ in _inst([0.36 * P * 0.5, 0.80 * P * 0.5], P, shift, W, 80):
        _post(ctx, x, 0.93 * H, 46 * s, p)
    for x, _ in _inst([0.45 * P * 0.5], P, shift, W, 120):
        _basket_boat(ctx, x, 0.935 * H, 56 * s, p)
    for x, _ in _inst([0.6 * P * 0.5], P, shift, W, 120):
        _rack(ctx, x, 0.925 * H, 100 * s, p)
    _cast(ctx, 0.12 * W, 0.97 * H, 40 * s, 40 * s, p, 0.9)
    _disk(ctx, 0.12 * W, 0.97 * H, 22 * s, _lt((0.45, 0.42, 0.38), p), lw=2.4)
    _jar(ctx, 0.17 * W, 0.975 * H, 16 * s, p)


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    p = PAL.get(tod, PAL["morning"])
    s = H / 1080.0
    names = META["layers"] if layer == "all" else [layer]
    for name in names:
        ctx.save()
        shift = -cam_x * PX_PER_M * PARALLAX.get(name, 0.0)
        if name == "sky":
            _sky(ctx, W, H, t, p, s)
        elif name == "far":
            _far(ctx, W, H, shift, p, s)
        elif name == "mid":
            _mid(ctx, W, H, shift, p, s)
        elif name == "near":
            _near(ctx, W, H, shift, p, s)
        ctx.restore()
