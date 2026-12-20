# -*- coding: utf-8 -*-
"""BC48 — Thành Đa Bang: thành đất-đá dọc sông, cây đa, voi và thuyền (P33).

Phong cách cắt giấy 2D bằng cairo. Gốc tọa độ: góc trên-trái khung W x H.
Lớp: sky · far · mid · near. Không đọc file, không mạng. Ngẫu nhiên qua random.Random(seed) cố định."""
import math
import random
import cairo

META = {"id": "BC48", "ten": "Thành Đa Bang", "layers": ["sky", "far", "mid", "near"]}

TAU = math.tau
OUTLINE = (0.10, 0.07, 0.05)
PERIOD_K = 2.0
PX_PER_M = 6.0
PARALLAX = {"sky": 0.01, "far": 0.05, "mid": 0.25, "near": 1.0}
RED = (0.72, 0.11, 0.11)
GOLD = (1.0, 0.76, 0.03)
BROWN = (0.36, 0.25, 0.22)

TOD = {
    "dawn":    dict(top=(0.36, 0.42, 0.62), bot=(0.98, 0.70, 0.55), sun=(1.0, 0.74, 0.48),
                    sx=0.10, sy=0.62, amb=0.78, tint=(1.0, 0.84, 0.72), night=0.0, lamp=0.5,
                    river=(0.40, 0.50, 0.58)),
    "morning": dict(top=(0.42, 0.66, 0.90), bot=(0.82, 0.91, 0.96), sun=(1.0, 0.96, 0.82),
                    sx=0.28, sy=0.25, amb=1.0, tint=(1.0, 1.0, 1.0), night=0.0, lamp=0.0,
                    river=(0.28, 0.52, 0.66)),
    "noon":    dict(top=(0.34, 0.60, 0.92), bot=(0.86, 0.94, 0.98), sun=(1.0, 1.0, 0.92),
                    sx=0.50, sy=0.06, amb=1.08, tint=(1.0, 1.0, 1.0), night=0.0, lamp=0.0,
                    river=(0.26, 0.54, 0.66)),
    "dusk":    dict(top=(0.28, 0.22, 0.44), bot=(0.96, 0.50, 0.30), sun=(1.0, 0.62, 0.32),
                    sx=0.90, sy=0.60, amb=0.72, tint=(1.0, 0.86, 0.80), night=0.0, lamp=0.7,
                    river=(0.36, 0.34, 0.46)),
    "night":   dict(top=(0.02, 0.03, 0.09), bot=(0.09, 0.11, 0.21), sun=(0.82, 0.86, 0.95),
                    sx=0.74, sy=0.16, amb=0.36, tint=(0.80, 0.88, 1.0), night=1.0, lamp=1.0,
                    river=(0.10, 0.16, 0.26)),
}

_R = random.Random(48)
_STARS = [(_R.random(), _R.random() * 0.5, 0.5 + _R.random() * 1.4, _R.random() * TAU)
          for _ in range(70)]
_R = random.Random(49)
_CLOUDS = [(_R.random(), 0.10 + _R.random() * 0.25, 0.7 + _R.random() * 0.6) for _ in range(5)]
_R = random.Random(50)
_BAMBOO = [_R.random() for _ in range(10)]


def _clamp(v):
    return 0.0 if v < 0 else (1.0 if v > 1 else v)


def _env(tod):
    E = dict(TOD.get(tod, TOD["morning"]))
    E["slen"] = 0.3 + 0.9 * E["sy"]
    E["sdir"] = (0.5 - E["sx"]) * 2.0
    E["sh_a"] = 0.30 * (1.0 - 0.55 * E["night"])
    return E


def _lit(E, rgb, k=1.0):
    return tuple(_clamp(rgb[i] * k * E["amb"] * E["tint"][i]) for i in range(3))


def _tint(E, rgb):
    return tuple(_clamp(rgb[i] * E["tint"][i]) for i in range(3))


def _mix(a, b, t):
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))


def _setc(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _poly(ctx, pts, rgb, a=1.0, outline=True, lw=1.6):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _setc(ctx, rgb, a)
    if outline:
        ctx.fill_preserve()
        _setc(ctx, OUTLINE, a)
        ctx.set_line_width(lw)
        ctx.stroke()
    else:
        ctx.fill()


def _rect(ctx, x, y, w, h, rgb, a=1.0, outline=True, lw=1.6):
    _poly(ctx, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], rgb, a, outline, lw)


def _ellipse(ctx, x, y, rx, ry, rgb, a=1.0, outline=False):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _setc(ctx, rgb, a)
    if outline:
        ctx.fill_preserve()
        _setc(ctx, OUTLINE, a)
        ctx.set_line_width(1.4)
        ctx.stroke()
    else:
        ctx.fill()


def _line(ctx, p, q, w, rgb, a=1.0, cap=1):
    ctx.set_line_cap(cap)
    ctx.set_line_width(w)
    _setc(ctx, rgb, a)
    ctx.move_to(*p)
    ctx.line_to(*q)
    ctx.stroke()


def _glow(ctx, x, y, r, rgb, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, rgb[0], rgb[1], rgb[2], a)
    g.add_color_stop_rgba(1, rgb[0], rgb[1], rgb[2], 0.0)
    ctx.set_source(g)
    ctx.arc(x, y, r, 0, TAU)
    ctx.fill()


def _xs(bx, off, W, m=120):
    P = PERIOD_K * W
    base = (bx - off) % P
    return [c for c in (base - P, base, base + P) if -m <= c <= W + m]


def _shadow(ctx, x, y, h, w, E, k=1.0):
    dx = E["sdir"] * h * E["slen"] * 0.55
    dy = h * 0.05
    _poly(ctx, [(x - w / 2, y), (x + w / 2, y), (x + w / 2 + dx, y + dy), (x - w / 2 + dx, y + dy)],
          (0, 0, 0), a=E["sh_a"] * k, outline=False)


def _ridge_y(sx, off, W, base_y, amp, k=1.0):
    P = PERIOD_K * W
    u = TAU * ((sx + off) % P) / P
    return base_y - amp * (0.55 * math.sin(u * k) + 0.30 * math.sin(3 * u * k + 1.1)
                           + 0.15 * math.sin(7 * u * k + 0.4) ** 2)


def _sky(ctx, W, H, E, t, off):
    g = cairo.LinearGradient(0, 0, 0, H * 0.8)
    g.add_color_stop_rgb(0, *_tint(E, E["top"]))
    g.add_color_stop_rgb(1, *_tint(E, E["bot"]))
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()
    sx, sy = E["sx"] * W, (0.06 + E["sy"] * 0.36) * H
    if E["night"] > 0:
        for fx, fy, r, ph in _STARS:
            a = 0.45 + 0.45 * math.sin(t * 2.0 + ph)
            _ellipse(ctx, fx * W, fy * H, r, r, (0.95, 0.95, 1.0), a=a * E["night"])
        _glow(ctx, sx, sy, H * 0.22, (0.7, 0.78, 0.95), 0.25)
        _ellipse(ctx, sx, sy, H * 0.045, H * 0.045, E["sun"])
        _ellipse(ctx, sx - H * 0.012, sy - H * 0.01, H * 0.008, H * 0.007, (0.7, 0.74, 0.83), 0.6)
        _ellipse(ctx, sx + H * 0.018, sy + H * 0.012, H * 0.006, H * 0.005, (0.7, 0.74, 0.83), 0.5)
    else:
        _glow(ctx, sx, sy, H * 0.30, E["sun"], 0.45)
        _ellipse(ctx, sx, sy, H * 0.05, H * 0.05, E["sun"])
    hi = _lit(E, (0.98, 0.98, 1.0), 1.0)
    lo = _mix(hi, E["bot"], 0.45)
    P = PERIOD_K * W
    for fx, fy, sz in _CLOUDS:
        for cx in _xs(fx * P, off * 0.6 + t * 14.0, W, m=200):
            cy = fy * H
            for dx, dy, r in ((-40, 0, 22), (-10, -10, 28), (22, -4, 22), (46, 4, 16)):
                _ellipse(ctx, cx + dx * sz, cy + dy * sz, r * sz, r * sz * 0.7, lo, a=0.85)
            _ellipse(ctx, cx - 6 * sz, cy - 14 * sz, 22 * sz, 14 * sz, hi, a=0.85)


def _far(ctx, W, H, E, t, off):
    haze = _mix(_tint(E, E["top"]), _tint(E, E["bot"]), 0.6)
    layers = ((0.50, 0.16, 0.45, (0.34, 0.42, 0.44)), (0.56, 0.08, 0.6, (0.26, 0.34, 0.36)))
    for base, amp, haze_t, col in layers:
        c = _mix(_lit(E, col, 1.0), haze, haze_t)
        pts = [(x, _ridge_y(x, off, W, base * H, amp * H)) for x in range(-20, W + 40, 28)]
        _poly(ctx, [(-20, H)] + pts + [(W + 40, H)], c, outline=False)
    tc = _mix(_lit(E, (0.30, 0.44, 0.30)), haze, 0.5)
    P = PERIOD_K * W
    for fr in _BAMBOO:
        for cx in _xs(fr * P, off, W, m=60):
            by = _ridge_y(cx, off, W, 0.56 * H, 0.02 * H)
            for k in range(4):
                x = cx + k * 7 - 14
                hgt = (0.07 + 0.02 * ((k * 37) % 5) / 5) * H
                _line(ctx, (x, by), (x + 1.5, by - hgt), 2.2, tc)
                _ellipse(ctx, x + 1.5, by - hgt, 7, 2.5, tc)


def _roof(ctx, cx, y, w, h, E):
    tile = _lit(E, (0.42, 0.22, 0.16))
    pts = [(cx - w / 2, y + h * 0.25), (cx - w * 0.30, y - h * 0.25), (cx, y - h * 0.55),
           (cx + w * 0.30, y - h * 0.25), (cx + w / 2, y + h * 0.25),
           (cx + w * 0.36, y + h * 0.05), (cx - w * 0.36, y + h * 0.05)]
    _poly(ctx, pts, tile)
    ls = cx - w * 0.2 if E["sx"] < 0.5 else cx + w * 0.2
    _poly(ctx, [(ls, y - h * 0.2), (ls + w * 0.22, y - h * 0.2), (ls + w * 0.22, y + h * 0.03), (ls, y + h * 0.03)],
          _lit(E, (0.62, 0.34, 0.24)), a=0.8, outline=False)
    _line(ctx, (cx - w * 0.30, y - h * 0.25), (cx + w * 0.30, y - h * 0.25), 2, _lit(E, (0.25, 0.14, 0.10)))
    _line(ctx, (cx - w * 0.5, y + h * 0.25), (cx - w * 0.56, y + h * 0.05), 2, tile)
    _line(ctx, (cx + w * 0.5, y + h * 0.25), (cx + w * 0.56, y + h * 0.05), 2, tile)


def _tower(ctx, cx, base, tw, th, E, t, gate=False):
    stone = _lit(E, (0.58, 0.50, 0.42))
    dark = _lit(E, (0.58, 0.50, 0.42), 0.68)
    top = base - th
    _rect(ctx, cx - tw / 2, top, tw, th, stone)
    if E["sx"] < 0.5:
        _rect(ctx, cx + tw * 0.28, top, tw * 0.22, th, dark, outline=False)
    else:
        _rect(ctx, cx - tw * 0.50, top, tw * 0.22, th, dark, outline=False)
    for i in range(1, 6):
        _line(ctx, (cx - tw / 2, top + th * i / 6), (cx + tw / 2, top + th * i / 6), 0.8, _lit(E, (0.40, 0.33, 0.27)), a=0.6)
    _rect(ctx, cx - tw * 0.55, base - 3, tw * 1.1, 3, dark, outline=False)
    _roof(ctx, cx, top + th * 0.30, tw * 1.55, th * 0.22, E)
    _roof(ctx, cx, top, tw * 1.10, th * 0.22, E)
    for i in range(2):
        wy = top + th * (0.45 + 0.2 * i)
        _rect(ctx, cx - 2, wy, 4, th * 0.07, _lit(E, (0.12, 0.08, 0.06)), outline=False)
    if gate:
        aw, ah = tw * 0.42, th * 0.44
        gx, gy0 = cx - aw / 2, base - ah
        ctx.move_to(gx, base)
        ctx.line_to(gx, gy0 + aw / 2)
        ctx.arc(cx, gy0 + aw / 2, aw / 2, math.pi, TAU)
        ctx.line_to(gx + aw, base)
        ctx.close_path()
        _setc(ctx, _lit(E, (0.10, 0.07, 0.06), 0.6))
        ctx.fill()
        door = _lit(E, (0.34, 0.20, 0.12))
        _rect(ctx, gx + 2, gy0 + aw / 2 + 2, aw / 2 - 2, ah - aw / 2 - 2, door, lw=1.0)
        _rect(ctx, cx, gy0 + aw / 2 + 2, aw / 2 - 2, ah - aw / 2 - 2, shade_(door), lw=1.0)
        for k in range(3):
            _ellipse(ctx, cx - 4, gy0 + aw / 2 + 8 + k * 9, 1.6, 1.6, _lit(E, GOLD))
            _ellipse(ctx, cx + 4, gy0 + aw / 2 + 8 + k * 9, 1.6, 1.6, _lit(E, GOLD))
        if E["lamp"] > 0:
            _glow(ctx, cx, base - ah * 0.8, tw * 0.9, (1.0, 0.72, 0.35), 0.55 * E["lamp"])
    px = cx + tw * 0.30
    py_top = top - th * 0.12
    _line(ctx, (px, top), (px, py_top - 40), 2.5, BROWN)
    w = math.sin(t * 3.0 + cx * 0.01) * 5
    fl = [(px, py_top - 40), (px + 46, py_top - 36 + w), (px + 42, py_top - 20 - w),
          (px + 46, py_top - 4 + w), (px, py_top - 8)]
    _poly(ctx, fl, _lit(E, RED), lw=1.2)
    _line(ctx, (px, py_top - 8), (px + 46, py_top - 4 + w), 3, _lit(E, GOLD), a=0.9)


def shade_(c):
    return tuple(v * 0.8 for v in c)


def _fortress(ctx, cx, gy, W, H, E, t):
    wl, wh = 0.46 * W, 0.12 * H
    x0, x1, top = cx - wl / 2, cx + wl / 2, gy - wh
    stone = _lit(E, (0.56, 0.48, 0.40))
    dark = _lit(E, (0.56, 0.48, 0.40), 0.68)
    joint = _lit(E, (0.40, 0.33, 0.27))
    _shadow(ctx, cx, gy, wh * 0.6, wl, E, 0.8)
    _rect(ctx, x0, top, wl, wh, stone)
    if E["sx"] < 0.5:
        _rect(ctx, x1 - wl * 0.20, top, wl * 0.20, wh, dark, outline=False)
    else:
        _rect(ctx, x0, top, wl * 0.20, wh, dark, outline=False)
    yy = top + wh * 0.18
    row = 0
    while yy < gy - 2:
        _line(ctx, (x0, yy), (x1, yy), 1.0, joint, a=0.7)
        ctx.set_line_width(0.8)
        _setc(ctx, joint, 0.5)
        for xx in range(int(x0) + (row % 2) * 12, int(x1), 24):
            ctx.move_to(xx, yy)
            ctx.line_to(xx, yy + 0.035 * H)
        ctx.stroke()
        yy += 0.035 * H
        row += 1
    n = int(wl / 20)
    for i in range(0, n, 2):
        _rect(ctx, x0 + i * wl / n, top - 0.016 * H, wl / n, 0.016 * H, stone)
    _tower(ctx, x0 + 4, gy, 0.05 * W, 0.17 * H, E, t)
    _tower(ctx, x1 - 4, gy, 0.05 * W, 0.17 * H, E, t)
    _tower(ctx, cx, gy, 0.085 * W, 0.26 * H, E, t, gate=True)


def _river(ctx, W, H, E, t, off):
    y0, y1 = 0.58 * H, 0.70 * H
    rc = _lit(E, E["river"], 1.0)
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgb(0, *_mix(rc, (0, 0, 0), 0.25))
    g.add_color_stop_rgb(1, *rc)
    ctx.set_source(g)
    ctx.rectangle(0, y0, W, y1 - y0)
    ctx.fill()
    for c in _xs(0.5 * W, off, W, m=400):
        _rect(ctx, c - 0.23 * W, y0, 0.46 * W, 0.035 * H, _lit(E, (0.56, 0.48, 0.40)), a=0.18, outline=False)
        if E["lamp"] > 0:
            _glow(ctx, c, y0 + 0.02 * H, 0.10 * W, (1.0, 0.7, 0.3), 0.25 * E["lamp"])
    sheen = _mix(rc, (1, 1, 1), 0.35)
    for i in range(9):
        yy = y0 + (0.02 + 0.09 * ((i * 0.37) % 1.0)) * H
        xx = ((i * 173.0) + t * 40.0 * (1 + i % 3) + off * 0.25) % (W + 200) - 100
        _line(ctx, (xx, yy), (xx + 36, yy), 1.6, sheen, a=0.35)


def _boat(ctx, x, y, s, E, t):
    wood = _lit(E, (0.42, 0.28, 0.16))
    L = 110 * s
    _shadow(ctx, x, y + 4, 40 * s, L, E, 0.6)
    _poly(ctx, [(x - L / 2, y - 14 * s), (x + L / 2 + 16 * s, y - 24 * s), (x + L / 2 - 8 * s, y), (x - L / 2 + 14 * s, y + 2)], wood)
    _line(ctx, (x - L / 2, y - 14 * s), (x + L / 2 + 16 * s, y - 24 * s), 2.5, _lit(E, GOLD), a=0.8)
    _line(ctx, (x - 10 * s, y - 16 * s), (x - 10 * s, y - 76 * s), 3, wood)
    w = math.sin(t * 3.2 + x) * 3
    _poly(ctx, [(x - 10 * s, y - 76 * s), (x + 22 * s, y - 70 * s + w), (x - 10 * s, y - 60 * s)], _lit(E, RED), lw=1.0)


def _elephant(ctx, x, yb, s, E, t):
    u = 0.20 * s * E.get("_H", 720)
    body = _lit(E, (0.48, 0.46, 0.45))
    dark = _lit(E, (0.48, 0.46, 0.45), 0.7)
    ivory = _lit(E, (0.95, 0.92, 0.82))
    _shadow(ctx, x, yb, u * 0.7, u * 1.2, E, 1.0)
    sw = math.sin(t * 2.0) * 0.04 * u
    for dx in (-0.36, -0.10, 0.18, 0.40):
        _rect(ctx, x + dx * u, yb - 0.30 * u, 0.12 * u, 0.30 * u, dark)
        _rect(ctx, x + dx * u, yb - 0.04 * u, 0.12 * u, 0.04 * u, ivory, outline=False)
    _ellipse(ctx, x, yb - 0.55 * u, 0.52 * u, 0.32 * u, body, outline=True)
    _ellipse(ctx, x - 0.05 * u, yb - 0.45 * u, 0.45 * u, 0.14 * u, dark, a=0.45)
    _rect(ctx, x - 0.34 * u, yb - 0.84 * u, 0.62 * u, 0.12 * u, _lit(E, RED))
    _rect(ctx, x - 0.34 * u, yb - 0.74 * u, 0.62 * u, 0.025 * u, _lit(E, GOLD), outline=False)
    _poly(ctx, [(x - 0.2 * u, yb - 0.84 * u), (x + 0.1 * u, yb - 0.84 * u), (x + 0.05 * u, yb - 1.0 * u),
                (x - 0.15 * u, yb - 1.0 * u)], _lit(E, (0.55, 0.36, 0.2)), lw=1.2)
    _ellipse(ctx, x - 0.05 * u, yb - 1.04 * u, 0.06 * u, 0.06 * u, _lit(E, (0.78, 0.55, 0.36)), outline=True)
    _ellipse(ctx, x + 0.18 * u, yb - 0.92 * u, 0.05 * u, 0.05 * u, _lit(E, (0.78, 0.55, 0.36)), outline=True)
    _line(ctx, (x + 0.44 * u, yb - 0.68 * u), (x + 0.66 * u + sw, yb - 0.42 * u), 0.12 * u, dark)
    _ellipse(ctx, x + 0.52 * u, yb - 0.70 * u, 0.24 * u, 0.22 * u, body, outline=True)
    _ellipse(ctx, x + 0.44 * u, yb - 0.72 * u, 0.20 * u, 0.26 * u, dark, outline=True)
    _line(ctx, (x + 0.70 * u, yb - 0.66 * u), (x + 0.82 * u + sw, yb - 0.38 * u), 0.08 * u, dark)
    _poly(ctx, [(x + 0.64 * u, yb - 0.58 * u), (x + 0.86 * u, yb - 0.52 * u), (x + 0.68 * u, yb - 0.54 * u)], ivory, lw=1.0)
    _ellipse(ctx, x + 0.60 * u, yb - 0.76 * u, 0.018 * u, 0.018 * u, OUTLINE)


def _mid(ctx, W, H, E, t, off):
    _fortress(ctx, 0.5 * W, 0.58 * H, W, H, E, t)
    _river(ctx, W, H, E, t, off)
    P = PERIOD_K * W
    for fx, s in ((0.20, 0.8), (0.72, 1.0)):
        for x in _xs(fx * P, off, W, m=160):
            _boat(ctx, x, 0.66 * H, s * (1.4 if fx > 0.5 else 1.0), E, t)
    bank = _lit(E, (0.36, 0.44, 0.26))
    pts = [(-20, 0.70 * H)] + [(x, 0.70 * H + 6 * math.sin(x * 0.02)) for x in range(0, W + 40, 40)] + [(W + 40, H), (-20, H)]
    _poly(ctx, pts, bank, outline=False)
    E["_H"] = H
    for x in _xs(0.30 * P, off, W, m=200):
        _elephant(ctx, x, 0.78 * H, 1.0, E, t)


def _banyan(ctx, x, yb, s, E, t, H):
    rng = random.Random(int(x) + 7)
    trunk = _lit(E, (0.30, 0.22, 0.16))
    trunk_hi = _lit(E, (0.42, 0.32, 0.24))
    leaf = _lit(E, (0.18, 0.36, 0.18))
    leaf_dk = _lit(E, (0.12, 0.26, 0.13))
    leaf_hi = _lit(E, (0.34, 0.56, 0.28))
    th = 0.30 * H * s
    lx = -1 if E["sx"] < 0.5 else 1
    _shadow(ctx, x, yb, 0.5 * H * s, 0.28 * H * s, E, 1.0)
    cy_top = yb - th - 0.20 * H * s
    for i in range(7):
        rx = x + (rng.random() - 0.5) * 0.30 * H * s
        _line(ctx, (rx, cy_top + 0.04 * H * s), (rx + (rng.random() - 0.5) * 5, yb - 0.02 * H * s), 1.6, trunk)
    for i in range(9):
        cx = x + (rng.random() - 0.5) * 0.36 * H * s
        cy = cy_top + (rng.random() - 0.5) * 0.10 * H * s
        r = (0.06 + 0.03 * rng.random()) * H * s
        _ellipse(ctx, cx, cy + r * 0.25, r * 1.05, r * 0.85, leaf_dk, outline=True)
        _ellipse(ctx, cx, cy, r, r * 0.8, leaf)
        _ellipse(ctx, cx + lx * r * 0.28, cy - r * 0.3, r * 0.55, r * 0.35, leaf_hi, a=0.85)
    for k in range(-2, 3):
        bx0 = x + k * 16 * s
        tx = x + k * 6 * s
        _poly(ctx, [(bx0 - 9 * s, yb), (bx0 + 9 * s, yb), (tx + 4 * s, yb - th), (tx - 4 * s, yb - th)],
              trunk if k % 2 else trunk_hi, lw=1.3)
        _line(ctx, (bx0 + lx * 5 * s, yb), (tx + lx * 2 * s, yb - th), 2, trunk_hi, a=0.6)
    _line(ctx, (x - 20 * s, yb - 4), (x + 20 * s, yb - 4), 3, OUTLINE, a=0.4)


def _near(ctx, W, H, E, t, off):
    P = PERIOD_K * W
    grass = _lit(E, (0.30, 0.46, 0.22))
    gtop = 0.87 * H
    pts = [(-20, H)] + [(x, gtop + 5 * math.sin(x * 0.03 + 1.3)) for x in range(-20, W + 40, 30)] + [(W + 40, H)]
    _poly(ctx, pts, grass, outline=False)
    ctx.move_to(*pts[1])
    for p in pts[2:-1]:
        ctx.line_to(*p)
    _setc(ctx, OUTLINE)
    ctx.set_line_width(2.0)
    ctx.stroke()
    for fr in (0.05, 0.37, 0.61, 0.93):
        for x in _xs(fr * P, off, W, m=60):
            _line(ctx, (x, gtop + 4), (x - 5, gtop - 10), 2.0, _lit(E, (0.26, 0.42, 0.20)))
    for fr in (0.05, 0.97):
        for x in _xs(fr * P, off, W, m=180):
            _banyan(ctx, x, gtop + 30, 1.0, E, t, H)
    wood = _lit(E, (0.42, 0.30, 0.18))
    for x in _xs(0.13 * W, off, W, m=120):
        yb = 0.94 * H
        _shadow(ctx, x, yb, 0.16 * H, 0.10 * W, E, 0.9)
        _rect(ctx, x - 0.03 * W, yb - 0.16 * H, 0.06 * W, 0.02 * H, BROWN)
        _rect(ctx, x - 0.03 * W, yb - 0.16 * H, 0.06 * W, 0.006 * H, _lit(E, BROWN, 1.3), outline=False)
        for i in range(4):
            sx = x - 0.024 * W + i * 0.016 * W
            _line(ctx, (sx, yb - 0.16 * H), (sx, yb - 0.30 * H), 3, wood)
            _poly(ctx, [(sx - 3, yb - 0.30 * H), (sx + 3, yb - 0.30 * H), (sx, yb - 0.34 * H)],
                  _lit(E, (0.75, 0.75, 0.78)), lw=1.0)
    for x in _xs(0.87 * W, off, W, m=120):
        yb = 0.95 * H
        _shadow(ctx, x, yb, 0.10 * H, 0.10 * W, E, 0.9)
        _rect(ctx, x - 0.04 * W, yb - 0.09 * H, 0.08 * W, 0.02 * H, BROWN)
        _ellipse(ctx, x, yb - 0.11 * H, 0.04 * W, 0.035 * H, _lit(E, RED), outline=True)
        _rect(ctx, x - 0.04 * W, yb - 0.11 * H, 0.08 * W, 0.02 * H, _lit(E, GOLD), a=0.9, outline=False)
        if E["lamp"] > 0:
            _glow(ctx, x + 0.06 * W, yb - 0.26 * H, 0.08 * W, (1.0, 0.72, 0.35), 0.35 * E["lamp"])
            _ellipse(ctx, x + 0.06 * W, yb - 0.24 * H, 0.012 * W, 0.02 * H, (1.0, 0.85, 0.5))


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC48. layer: sky|far|mid|near|all. cam_x tính bằng m."""
    E = _env(tod)
    E["_H"] = H
    layers = META["layers"] if layer == "all" else ([layer] if layer in META["layers"] else META["layers"])
    scale = H / 720.0
    ctx.save()
    try:
        for name in layers:
            off = cam_x * PX_PER_M * scale * PARALLAX[name]
            if name == "sky":
                _sky(ctx, W, H, E, t, off)
            elif name == "far":
                _far(ctx, W, H, E, t, off)
            elif name == "mid":
                _mid(ctx, W, H, E, t, off)
            elif name == "near":
                _near(ctx, W, H, E, t, off)
    finally:
        ctx.restore()
