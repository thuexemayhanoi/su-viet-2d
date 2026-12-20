# -*- coding: utf-8 -*-
"""BC51 – Nghệ An – Hóa Châu (đèo núi, mưa, biển xa). Cắt giấy 2D bằng cairo.

far (5%): núi + sương + biển; mid (25%): đồi, đường đá, thông, tre, trạm dịch, bia, xe bò;
near (100%): nền đất, cây viền, mưa. Chỉ dùng math, random.Random(seed) cố định, pycairo.
"""
import math
import random

import cairo

META = {"id": "BC51", "ten": "Nghệ An – Hóa Châu", "layers": ["sky", "far", "mid", "near"]}

OUTLINE = (0.10, 0.07, 0.05)
PARALLAX = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}
PX_PER_M_SCREEN = 20.0
PERIOD_MUL = 3.0
RAIN_GREY = 0.28
RAIN_DARK = 0.88

TOD = {
    "dawn": {"top": (0.40, 0.38, 0.55), "bot": (0.96, 0.70, 0.52), "sun": (1.0, 0.74, 0.46),
             "sx": 0.08, "sy": 0.62, "sh": 2.2, "amb": 0.80, "shade_a": 0.42,
             "far": (0.52, 0.46, 0.62), "sea": (0.36, 0.46, 0.60), "stars": 0.0},
    "morning": {"top": (0.45, 0.66, 0.85), "bot": (0.86, 0.92, 0.95), "sun": (1.0, 0.95, 0.80),
                "sx": 0.20, "sy": 0.22, "sh": 1.2, "amb": 0.95, "shade_a": 0.48,
                "far": (0.62, 0.70, 0.80), "sea": (0.30, 0.55, 0.70), "stars": 0.0},
    "noon": {"top": (0.36, 0.60, 0.86), "bot": (0.78, 0.88, 0.94), "sun": (1.0, 1.0, 0.92),
             "sx": 0.50, "sy": 0.05, "sh": 0.35, "amb": 1.0, "shade_a": 0.55,
             "far": (0.66, 0.74, 0.82), "sea": (0.34, 0.62, 0.74), "stars": 0.0},
    "dusk": {"top": (0.32, 0.22, 0.40), "bot": (0.95, 0.52, 0.34), "sun": (1.0, 0.60, 0.30),
             "sx": 0.92, "sy": 0.60, "sh": 2.4, "amb": 0.78, "shade_a": 0.42,
             "far": (0.52, 0.42, 0.52), "sea": (0.40, 0.42, 0.56), "stars": 0.0},
    "night": {"top": (0.03, 0.04, 0.10), "bot": (0.11, 0.13, 0.23), "sun": (0.62, 0.72, 0.92),
              "sx": 0.72, "sy": 0.18, "sh": 0.8, "amb": 0.42, "shade_a": 0.30,
              "far": (0.20, 0.23, 0.34), "sea": (0.12, 0.17, 0.28), "stars": 0.6},
}

_RIDGE_TERMS = [(1, 0.3, 0.5), (2, 1.1, 0.35), (3, 2.0, 0.25), (5, 0.7, 0.12), (9, 2.6, 0.06)]

_rng = random.Random(51)
_CLOUDS = [(_rng.random(), _rng.uniform(0.08, 0.30), _rng.uniform(0.07, 0.13),
            _rng.uniform(0.03, 0.05), _rng.uniform(0.4, 1.0)) for _ in range(5)]
_STARS = [(_rng.random(), _rng.uniform(0.02, 0.35), _rng.uniform(0.6, 1.6)) for _ in range(50)]
_RAIN = [(_rng.random(), _rng.random(), _rng.uniform(0.7, 1.1), _rng.uniform(16, 26)) for _ in range(70)]
_TREE_F = sorted(_rng.random() for _ in range(14))
_BAMBOO_F = sorted(_rng.random() for _ in range(6))
_ROCK_F = sorted(_rng.random() for _ in range(8))
_ISLE_F = sorted(_rng.random() for _ in range(4))
_PEBBLE_F = sorted(_rng.random() for _ in range(30))
_ROCK_SHAPE = [(-1.0, 0.0), (-0.7, -0.6), (-0.2, -0.9), (0.3, -0.75), (0.85, -0.35), (1.0, 0.0)]
_PROPS = (0.30, 0.66, 0.46, 0.80)


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _shade(c, k):
    return tuple(min(1.0, max(0.0, c[i] * k)) for i in range(3))


def _env(tod, rain=True):
    p = TOD.get(tod, TOD["morning"])
    e = dict(p)
    e["shx"] = -(p["sx"] - 0.5) * 2.0 * 0.9
    e["shlen"] = p["sh"]
    e["rain"] = rain
    if rain:
        e["amb"] = p["amb"] * RAIN_DARK
        e["shade_a"] = p["shade_a"] * 0.9
        e["sun"] = _mix(p["sun"], (0.7, 0.72, 0.75), 0.45)
    return e


def _wx(c, env):
    if not env["rain"]:
        return c
    g = 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
    return _shade(_mix(c, (g, g, g), RAIN_GREY), RAIN_DARK)


def _lit(c, env):
    s = env["sun"]
    out = tuple(min(1.0, c[i] * env["amb"] * (0.86 + 0.14 * s[i])) for i in range(3))
    return _wx(out, env)


def _fill(ctx, pts, rgb, outline=True, lw=2.0, alpha=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], alpha)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        ctx.set_source_rgb(*OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _line(ctx, p, q, w, rgb, alpha=1.0):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(w)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], alpha)
    ctx.move_to(*p)
    ctx.line_to(*q)
    ctx.stroke()


def _ellipse(ctx, x, y, rx, ry, rgb, alpha=1.0, outline=False):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, math.tau)
    ctx.restore()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], alpha)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(1.5)
        ctx.set_source_rgb(*OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _screen_xs(W, shift, P, fracs, margin=160, avoid=False):
    out = []
    for f in fracs:
        if avoid and any(abs(f - q) < 0.028 for q in _PROPS):
            continue
        sx = (f * P - shift) % P
        for s in (sx, sx - P):
            if -margin < s < W + margin:
                out.append((f, s))
    return out


def _ridge_y(w, P, base, amp, phase=0.0):
    s = 0.0
    for k, ph, a in _RIDGE_TERMS:
        s += a * math.sin(math.tau * k * w / P + ph + phase)
    s += 0.12 * abs(math.sin(math.tau * 7 * w / P + 0.4 + phase))
    return base - amp * (0.5 + s)


def _ridge_pts(W, shift, P, base, amp, phase=0.0, step=14):
    pts = []
    x = -step * 2
    while x <= W + step * 2:
        pts.append((x, _ridge_y((x + shift) % P, P, base, amp, phase)))
        x += step
    return pts


def _wrap_pts(pts, H):
    return pts + [(pts[-1][0], H), (pts[0][0], H)]


def _shadow(ctx, pts, env):
    if env["shade_a"] > 0:
        _fill(ctx, pts, (0.05, 0.05, 0.06), outline=False, alpha=env["shade_a"])


def _pine(ctx, x, yb, h, env, tone=0.9):
    tip = (x + env["shx"] * h * env["shlen"] * 0.5, yb + 0.02 * h)
    _shadow(ctx, [(x - 0.14 * h, yb), (x + 0.14 * h, yb), tip], env)
    col = _shade(_lit((0.20, 0.36, 0.26), env), tone)
    _line(ctx, (x, yb), (x, yb - h * 0.25), 0.05 * h + 2, (0.30, 0.20, 0.12))
    for i, (yy, hw) in enumerate(((0.22, 0.20), (0.42, 0.27), (0.62, 0.32))):
        top = yb - h * (yy + 0.28)
        by = yb - h * yy
        _fill(ctx, [(x, top), (x + hw * h, by), (x - hw * h, by)], _shade(col, 1.0 - 0.08 * i), lw=1.6)
        _fill(ctx, [(x, top), (x - hw * h, by), (x - hw * 0.2 * h, by)], _shade(col, 0.72), outline=False, alpha=0.8)


def _bamboo(ctx, x, yb, h, env, k=5):
    col = _lit((0.30, 0.46, 0.28), env)
    _shadow(ctx, [(x - 0.10 * h, yb), (x + 0.10 * h, yb), (x + env["shx"] * h, yb - 0.03 * h)], env)
    for i in range(k):
        dx = (i - k / 2) * 0.07 * h
        hh = h * (0.75 + 0.25 * ((i * 7) % 3) / 2)
        top = (x + dx + 0.04 * h, yb - hh)
        _line(ctx, (x + dx, yb), top, 0.035 * h + 5, OUTLINE, 0.3)
        _line(ctx, (x + dx, yb), top, 0.035 * h + 3, _shade(col, 0.9))
        for j in range(3):
            yy = yb - hh * (0.45 + 0.18 * j)
            lx = x + dx + (0.10 if j % 2 else -0.10) * h
            _fill(ctx, [(x + dx, yy), (lx, yy - 0.05 * h), (x + dx, yy - 0.12 * h)], _shade(col, 1.05), lw=1.0)


def _rock(ctx, x, yb, w, h, env, sun_right):
    base = _lit((0.46, 0.44, 0.42), env)
    pts = [(x + px * w * 0.5, yb + (py * h if py < 0 else 0.0)) for px, py in _ROCK_SHAPE]
    _ellipse(ctx, x + env["shx"] * h * 0.4, yb + 2, w * 0.6, 4, (0.05, 0.05, 0.06), env["shade_a"])
    _fill(ctx, pts, _shade(base, 0.8))
    cx = x + (0.12 * w if sun_right else -0.12 * w)
    lit = [(cx + (p[0] - cx) * 0.6, p[1] + (yb - h - p[1]) * 0.2) for p in pts]
    _fill(ctx, lit, base, outline=False, alpha=0.85)


def _house(ctx, x, yb, env):
    wall = _lit((0.56, 0.38, 0.22), env)
    tile = _lit((0.46, 0.30, 0.22), env)
    w, h = 170, 80
    _shadow(ctx, [(x - w * 0.5, yb), (x + w * 0.5, yb), (x + w * 0.5 + env["shx"] * 120, yb - 10)], env)
    for dx in (-w * 0.42, w * 0.42, 0):
        _line(ctx, (x + dx, yb), (x + dx, yb - 28), 6, (0.28, 0.18, 0.10))
    y0 = yb - 28
    _fill(ctx, [(x - w * 0.5, y0), (x + w * 0.5, y0), (x + w * 0.5, y0 - h * 0.6), (x - w * 0.5, y0 - h * 0.6)], wall)
    _fill(ctx, [(x - w * 0.5, y0), (x - w * 0.2, y0), (x - w * 0.2, y0 - h * 0.6), (x - w * 0.5, y0 - h * 0.6)],
          _shade(wall, 0.8), outline=False, alpha=0.7)
    for i in range(1, 6):
        xx = x - w * 0.5 + i * w / 6
        _line(ctx, (xx, y0), (xx, y0 - h * 0.6), 1.5, _shade(wall, 0.7))
    _fill(ctx, [(x - 14, y0), (x + 14, y0), (x + 14, y0 - 32), (x - 14, y0 - 32)], (0.14, 0.09, 0.06), outline=False)
    _fill(ctx, [(x + 30, y0 - 18), (x + 52, y0 - 18), (x + 52, y0 - 38), (x + 30, y0 - 38)], (0.95, 0.75, 0.35), lw=1.5,
          alpha=0.85 if env["stars"] > 0 else 0.5)
    _line(ctx, (x - w * 0.6, y0 + 2), (x + w * 0.6, y0 + 2), 4, _shade(wall, 0.6))
    yr = y0 - h * 0.6
    _fill(ctx, [(x - w * 0.68, yr + 4), (x + w * 0.68, yr + 4), (x + w * 0.52, yr - 4),
                (x + w * 0.24, yr - h * 0.55), (x - w * 0.24, yr - h * 0.55), (x - w * 0.52, yr - 4)], tile)
    for r in range(3):
        yy = yr - 8 - r * 9
        _line(ctx, (x - w * 0.4 + r * 6, yy), (x + w * 0.4 - r * 6, yy), 1.2, _shade(tile, 0.6), 0.8)
    _line(ctx, (x - w * 0.24, yr - h * 0.55), (x + w * 0.24, yr - h * 0.55), 4, _shade(tile, 0.6))


def _stele(ctx, x, yb, env):
    rock = _lit((0.64, 0.62, 0.58), env)
    w, h = 30, 120
    _fill(ctx, [(x - w * 0.8, yb), (x + w * 0.8, yb), (x + w * 0.8, yb - 12), (x - w * 0.8, yb - 12)], _shade(rock, 0.75))
    _shadow(ctx, [(x - w / 2, yb), (x + w / 2, yb), (x + w / 2 + env["shx"] * 80, yb - 4)], env)
    ctx.move_to(x - w / 2, yb - 12)
    ctx.line_to(x - w / 2, yb - h)
    ctx.arc(x, yb - h, w / 2, math.pi, 2 * math.pi)
    ctx.line_to(x + w / 2, yb - 12)
    ctx.close_path()
    ctx.set_source_rgb(*rock)
    ctx.fill_preserve()
    ctx.set_line_width(2)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke()
    _fill(ctx, [(x - 7, yb - h * 0.82), (x + 7, yb - h * 0.82), (x + 7, yb - h * 0.4), (x - 7, yb - h * 0.4)],
          _shade(rock, 0.55), outline=False, alpha=0.6)
    _line(ctx, (x + w * 0.3, yb - h * 0.8), (x + w * 0.3, yb - 14), 3, _shade(rock, 0.8), 0.7)


def _cart(ctx, x, yb, env):
    wood = _lit((0.47, 0.31, 0.18), env)
    _shadow(ctx, [(x - 34, yb), (x + 34, yb), (x + 34 + env["shx"] * 40, yb - 4)], env)
    _fill(ctx, [(x - 38, yb - 28), (x + 32, yb - 28), (x + 28, yb - 16), (x - 34, yb - 16)], wood)
    _fill(ctx, [(x - 32, yb - 28), (x + 8, yb - 28), (x + 4, yb - 44), (x - 28, yb - 44)], _lit((0.72, 0.60, 0.32), env), lw=1.5)
    for dx in (-18, 20):
        ctx.arc(x + dx, yb - 12, 13, 0, math.tau)
        ctx.set_source_rgb(*OUTLINE)
        ctx.set_line_width(5)
        ctx.stroke()
        ctx.arc(x + dx, yb - 12, 13, 0, math.tau)
        ctx.set_source_rgb(*_shade(wood, 0.8))
        ctx.set_line_width(3)
        ctx.stroke()
        _line(ctx, (x + dx - 12, yb - 12), (x + dx + 12, yb - 12), 1.5, OUTLINE)
        _line(ctx, (x + dx, yb - 24), (x + dx, yb), 1.5, OUTLINE)
    _line(ctx, (x + 30, yb - 22), (x + 66, yb - 32), 3.5, _shade(wood, 0.7))


def _signpost(ctx, x, yb, env):
    wood = _lit((0.40, 0.27, 0.16), env)
    _line(ctx, (x, yb), (x, yb - 95), 6, wood)
    _fill(ctx, [(x - 18, yb - 86), (x + 30, yb - 89), (x + 36, yb - 76), (x - 16, yb - 72)], _lit((0.72, 0.62, 0.40), env))


def _draw_sky(ctx, W, H, env, t):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0.0, *_wx(env["top"], env))
    g.add_color_stop_rgb(1.0, *_wx(env["bot"], env))
    ctx.rectangle(0, 0, W, H)
    ctx.set_source(g)
    ctx.fill()
    if env["stars"] > 0:
        for fx, fy, r in _STARS:
            tw = 0.6 + 0.4 * math.sin(t * 2.0 + fx * 40)
            _ellipse(ctx, fx * W, fy * H, r, r, (1, 1, 0.92), env["stars"] * tw)
    sx, sy = env["sx"] * W, env["sy"] * H
    glow = cairo.RadialGradient(sx, sy, 2, sx, sy, H * 0.45)
    gc = env["sun"]
    glow.add_color_stop_rgba(0.0, gc[0], gc[1], gc[2], 0.55 if env["stars"] == 0 else 0.25)
    glow.add_color_stop_rgba(1.0, gc[0], gc[1], gc[2], 0.0)
    ctx.set_source(glow)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()
    _ellipse(ctx, sx, sy, H * 0.045, H * 0.045, _wx(env["sun"], env), 0.9, outline=True)
    cc = _wx(_mix(env["top"], (0.62, 0.64, 0.68), 0.6), env)
    for fx, fy, rx, ry, spd in _CLOUDS:
        span = W + 4 * rx * W
        x = (fx * W + t * spd * 18.0) % span - 2 * rx * W
        y = fy * H
        _ellipse(ctx, x, y, rx * W, ry * H, cc, 0.8)
        _ellipse(ctx, x - rx * W * 0.5, y + ry * H * 0.3, rx * W * 0.6, ry * H * 0.7, cc, 0.8)
        _ellipse(ctx, x + rx * W * 0.5, y + ry * H * 0.25, rx * W * 0.6, ry * H * 0.75, cc, 0.8)


def _draw_far(ctx, W, H, env, t, shift, P):
    hz = 0.50 * H
    far_c = _lit(env["far"], env)
    back = _mix(far_c, _wx(env["bot"], env), 0.45)
    _fill(ctx, _wrap_pts(_ridge_pts(W, shift * 0.6, P, 0.43 * H, 0.22 * H, phase=2.9), hz), back, lw=1.2)
    pts = _ridge_pts(W, shift, P, 0.47 * H, 0.26 * H)
    _fill(ctx, _wrap_pts(pts, hz), far_c, lw=1.5)
    # mặt tối của núi: dải thấp hơn một nhịp, phía xa mặt trời
    _fill(ctx, _wrap_pts([(x, y + 0.05 * H) for x, y in pts], hz), _shade(far_c, 0.82), outline=False, alpha=0.5)
    mg = cairo.LinearGradient(0, 0.36 * H, 0, hz)
    mc = _wx(env["bot"], env)
    mg.add_color_stop_rgba(0, mc[0], mc[1], mc[2], 0.0)
    mg.add_color_stop_rgba(1, mc[0], mc[1], mc[2], 0.55)
    ctx.rectangle(0, 0.36 * H, W, hz - 0.36 * H)
    ctx.set_source(mg)
    ctx.fill()
    sea = _lit(env["sea"], env)
    sg = cairo.LinearGradient(0, hz, 0, 0.66 * H)
    sg.add_color_stop_rgb(0, *_shade(sea, 1.15))
    sg.add_color_stop_rgb(1, *_shade(sea, 0.9))
    ctx.rectangle(0, hz, W, 0.16 * H)
    ctx.set_source(sg)
    ctx.fill()
    for k in range(8):
        y = hz + (0.02 + 0.014 * k) * H
        off = (k * 97 + t * (18 + k * 2)) % (W + 120) - 60
        _line(ctx, (off, y), (off + 46 + (k % 3) * 18, y), 1.6, _shade(sea, 1.35), 0.55)
    for f, sx in _screen_xs(W, shift, P, _ISLE_F):
        r = 0.03 * W * (0.6 + (f * 7) % 1)
        _fill(ctx, [(sx - r * 1.6, hz + 3), (sx - r * 0.6, hz - r * 0.35), (sx + r * 0.3, hz - r * 0.5),
                    (sx + r * 1.6, hz + 3)], _shade(far_c, 0.85), lw=1.2)


def _draw_mid(ctx, W, H, env, t, shift, P):
    base_y = 0.70 * H
    hill = _lit((0.26, 0.42, 0.30), env)
    hp = _ridge_pts(W, shift, P, base_y, 0.10 * H, phase=1.7)
    _fill(ctx, _wrap_pts(hp, H), hill, lw=2.2)
    lite = [(x, y + 0.012 * H) for x, y in hp]
    _fill(ctx, _wrap_pts(lite, H), _shade(hill, 1.12), outline=False, alpha=0.5)
    road = _lit((0.74, 0.66, 0.52), env)
    rp = [(-20, 0.80 * H), (0.28 * W, 0.745 * H), (0.55 * W, 0.725 * H), (W + 20, 0.73 * H),
          (W + 20, 0.775 * H), (0.55 * W, 0.78 * H), (0.28 * W, 0.83 * H), (-20, 0.87 * H)]
    _fill(ctx, rp, road, lw=2.0)
    for i in range(3):
        _ellipse(ctx, (0.2 + 0.3 * i) * W, 0.80 * H, 30, 4, (0.45, 0.55, 0.62), 0.5)
    for i in range(8):
        xx = (i * 0.13 * W + 0.04 * W - shift * 0.25) % W
        yy = 0.79 * H - (xx / W) * 0.04 * H
        _line(ctx, (xx, yy), (xx + 20, yy + 2), 1.2, _shade(road, 0.7), 0.8)
    for f, sx in _screen_xs(W, shift, P, _PROPS):
        if f == 0.30:
            _house(ctx, sx, 0.715 * H, env)
        elif f == 0.66:
            _stele(ctx, sx, 0.735 * H, env)
        elif f == 0.46:
            _cart(ctx, sx, 0.76 * H, env)
        else:
            _signpost(ctx, sx, 0.745 * H, env)
    for f, sx in _screen_xs(W, shift, P, _TREE_F, avoid=True):
        h = H * (0.20 + 0.10 * ((f * 13) % 1))
        _pine(ctx, sx, base_y + 0.04 * H, h, env, tone=0.9 + 0.1 * ((f * 5) % 1))
    for f, sx in _screen_xs(W, shift, P, _BAMBOO_F, avoid=True):
        _bamboo(ctx, sx, base_y + 0.06 * H, H * (0.22 + 0.06 * ((f * 9) % 1)), env)
    for f, sx in _screen_xs(W, shift, P, _ROCK_F, avoid=True):
        _rock(ctx, sx, 0.74 * H + 0.03 * H * ((f * 3) % 1), 0.07 * W, 0.05 * H, env, env["sx"] > 0.5)


def _draw_near(ctx, W, H, env, t, shift, P):
    ground_top = 0.90 * H
    earth = _lit((0.40, 0.31, 0.22), env)
    gg = cairo.LinearGradient(0, ground_top, 0, H)
    gg.add_color_stop_rgb(0, *_shade(earth, 1.1))
    gg.add_color_stop_rgb(1, *_shade(earth, 0.75))
    ctx.rectangle(-10, ground_top, W + 20, H - ground_top)
    ctx.set_source(gg)
    ctx.fill()
    _line(ctx, (0, ground_top), (W, ground_top), 3, OUTLINE, 0.9)
    for f, sx in _screen_xs(W, shift, P, _PEBBLE_F, margin=20):
        y = ground_top + (H - ground_top) * (0.2 + 0.7 * ((f * 11) % 1))
        _ellipse(ctx, sx, y, 3 + 4 * ((f * 7) % 1), 2 + 2 * ((f * 3) % 1),
                 _shade(earth, 0.7 + 0.3 * ((f * 5) % 1)), 0.9)
    _pine(ctx, -0.02 * W, H + 6, 0.80 * H, env, tone=0.82)
    _bamboo(ctx, 0.95 * W, H + 6, 0.60 * H, env, k=5)
    _rock(ctx, 0.10 * W, H + 2, 0.16 * W, 0.12 * H, env, env["sx"] > 0.5)
    _rock(ctx, 0.86 * W, H + 2, 0.12 * W, 0.09 * H, env, env["sx"] > 0.5)
    if env["rain"]:
        ctx.set_line_width(1.1)
        ctx.set_source_rgba(0.80, 0.86, 0.92, 0.45)
        for fx, fy, spd, L in _RAIN:
            y = ((fy + t * spd * 0.9) % 1.0) * H
            x = fx * W - (y / H) * 0.08 * W
            ctx.move_to(x, y)
            ctx.line_to(x - 0.10 * L, y + L)
        ctx.stroke()


_LAYER_FN = {"far": _draw_far, "mid": _draw_mid, "near": _draw_near}


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    env = _env(tod, rain=True)
    P = PERIOD_MUL * W
    ppm = W / PX_PER_M_SCREEN
    names = META["layers"] if layer == "all" else [layer]
    for name in names:
        if name not in PARALLAX:
            continue
        shift = cam_x * ppm * PARALLAX[name]
        ctx.save()
        if name == "sky":
            _draw_sky(ctx, W, H, env, t)
        else:
            _LAYER_FN[name](ctx, W, H, env, t, shift, P)
        ctx.restore()
