# -*- coding: utf-8 -*-
"""BC46 · Chiêu Lăng (bản 4): lăng mộ cắt giấy 2D, 4 lớp thị sai (sky/far/mid/near).

Một nguồn sáng chính theo tod (sun_xy quyết định hướng sáng, độ dài bóng). Lớp near để trống 40–90% chiều cao."""
import math
import random

import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

TAU = math.tau
META = {"id": "BC46", "ten": "Chiêu Lăng", "layers": ["sky", "far", "mid", "near"]}
PX_PER_M = 14.0
PARALLAX = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}
_RNG = random.Random(4611)

GREY = (0.52, 0.52, 0.54)
STONE = (0.76, 0.73, 0.66)
STONE_D = (0.56, 0.54, 0.50)
GRASS = (0.34, 0.44, 0.26)
GRASS_D = (0.20, 0.27, 0.17)
BARK = (0.26, 0.19, 0.13)
CANOPY = (0.20, 0.32, 0.21)
CANOPY_L = (0.36, 0.50, 0.30)
ROOF = (0.24, 0.21, 0.20)
SHADOW = (0.05, 0.04, 0.03)

_CLOUDS = [(_RNG.random(), _RNG.uniform(0.05, 0.24), _RNG.uniform(0.10, 0.18),
            _RNG.uniform(0.025, 0.045), _RNG.uniform(0.5, 0.85), _RNG.uniform(0.004, 0.012))
           for _ in range(6)]
_STARS = [(_RNG.random(), _RNG.uniform(0.02, 0.42), _RNG.uniform(0.6, 1.4)) for _ in range(40)]
_LEAVES = [(_RNG.random(), _RNG.random(), _RNG.uniform(0.3, 0.7)) for _ in range(6)]
_TUFTS = [(i / 30.0 + _RNG.uniform(-0.008, 0.008), _RNG.uniform(0.5, 1.0)) for i in range(30)]
_FAR_COMPS = [(1, 0.055, 0.3), (2, 0.03, 1.7), (5, 0.014, 0.4), (9, 0.006, 2.2)]
STATUES_L = [(0.12, "gate"), (0.235, "lion"), (0.33, "civil")]
STATUES_R = [(0.60, "military"), (0.71, "horse"), (0.845, "elephant")]
SHADOW_DIM = {"civil": (30, 150), "military": (30, 150), "gate": (170, 190),
              "lion": (90, 50), "elephant": (120, 85), "horse": (110, 100)}

TOD = {
    "dawn": dict(top=(0.36, 0.42, 0.56), bot=(0.88, 0.72, 0.62), sun=(1.0, 0.70, 0.45),
                 sun_xy=(0.10, 0.66), sun_a=0.35, light=0.84, tint=(1.0, 0.86, 0.76),
                 skew=1.7, shadow_a=0.45, moon=0.0, cloud=0.8),
    "morning": dict(top=(0.46, 0.56, 0.68), bot=(0.82, 0.84, 0.80), sun=(1.0, 0.95, 0.82),
                    sun_xy=(0.22, 0.22), sun_a=0.30, light=0.96, tint=(1.0, 0.98, 0.92),
                    skew=0.8, shadow_a=0.45, moon=0.0, cloud=0.9),
    "noon": dict(top=(0.50, 0.62, 0.74), bot=(0.84, 0.86, 0.82), sun=(1.0, 0.98, 0.90),
                 sun_xy=(0.48, 0.06), sun_a=0.25, light=1.05, tint=(1.0, 1.0, 0.97),
                 skew=0.12, shadow_a=0.52, moon=0.0, cloud=1.0),
    "dusk": dict(top=(0.30, 0.28, 0.42), bot=(0.76, 0.44, 0.34), sun=(1.0, 0.50, 0.30),
                 sun_xy=(0.90, 0.66), sun_a=0.35, light=0.76, tint=(1.0, 0.80, 0.68),
                 skew=-1.6, shadow_a=0.45, moon=0.0, cloud=0.9),
    "night": dict(top=(0.05, 0.06, 0.10), bot=(0.14, 0.15, 0.20), sun=(0.6, 0.7, 0.9),
                  sun_xy=(0.80, 0.16), sun_a=0.0, light=0.40, tint=(0.7, 0.78, 1.0),
                  skew=0.3, shadow_a=0.22, moon=1.0, cloud=0.5),
}


def _tone(c, P, k=0.18):
    return shade(mix(mix(c, GREY, k), P["tint"], 0.14), P["light"])


def _fillc(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ellipse(ctx, cx, cy, rx, ry):
    ctx.new_path()
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()


def _ell(ctx, cx, cy, rx, ry, rgb, lw=1.6):
    _ellipse(ctx, cx, cy, rx, ry)
    _fillc(ctx, rgb)
    ctx.fill_preserve()
    ctx.set_line_width(lw)
    _fillc(ctx, OUTLINE)
    ctx.stroke()


def _apoly(ctx, pts, rgb, a=1.0):
    ctx.new_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _fillc(ctx, rgb, a)
    ctx.fill()


def _wrap_copies(x, W, pad):
    return [x + o for o in (-W, 0, W) if -pad <= x + o <= W + pad]


def _solid(ctx, cx, y0, y1, hw, P, col=STONE):
    lit = _tone(col, P)
    _poly(ctx, [(cx - hw, y0), (cx + hw, y0), (cx + hw, y1), (cx - hw, y1)], lit, lw=1.6)
    if P["skew"] >= 0:
        xs = [cx + 0.2 * hw, cx + hw]
    else:
        xs = [cx - hw, cx - 0.2 * hw]
    _poly(ctx, [(xs[0], y0), (xs[1], y0), (xs[1], y1), (xs[0], y1)], shade(lit, 0.70), outline=False)
    _seg(ctx, (cx - hw * 0.8, y0 + 2), (cx + hw * 0.5, y0 + 2), 1.2, shade(lit, 1.15), outline=False)


def _contact(ctx, x, y, w, P):
    _ellipse(ctx, x, y + 1, w * 0.55, 4)
    _fillc(ctx, SHADOW, 0.55 * P["shadow_a"] + 0.2)
    ctx.fill()


def _cast(ctx, x, y, w, h, P):
    dx = P["skew"] * h
    _apoly(ctx, [(x - w / 2, y), (x + w / 2, y), (x + w / 2 + dx, y + 0.06 * h), (x - w / 2 + dx, y + 0.06 * h)],
           SHADOW, min(0.7, P["shadow_a"] * 1.5))


# ---------------------------------------------------------------- trời
def _sky(ctx, W, H, P, dx, t):
    gr = cairo.LinearGradient(0, 0, 0, H)
    gr.add_color_stop_rgb(0, *P["top"])
    gr.add_color_stop_rgb(0.8, *P["bot"])
    gr.add_color_stop_rgb(1, *P["bot"])
    ctx.set_source(gr)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()
    sx, sy = P["sun_xy"][0] * W, P["sun_xy"][1] * H
    if P["moon"] > 0:
        _fillc(ctx, (0.9, 0.92, 1.0), 0.7)
        for fx, fy, r in _STARS:
            ctx.new_sub_path()
            ctx.arc(fx * W, fy * H, r, 0, TAU)
        ctx.fill()
        _circle(ctx, sx, sy, 0.035 * H, (0.92, 0.93, 0.98), outline=False)
    if P["sun_a"] > 0:
        rg = cairo.RadialGradient(sx, sy, 0, sx, sy, 0.5 * H)
        c = P["sun"]
        rg.add_color_stop_rgba(0, c[0], c[1], c[2], P["sun_a"])
        rg.add_color_stop_rgba(1, c[0], c[1], c[2], 0.0)
        ctx.set_source(rg)
        ctx.rectangle(0, 0, W, H)
        ctx.fill()
        _circle(ctx, sx, sy, 0.03 * H, mix(c, (1, 1, 1), 0.4), outline=False)
    lit = mix(P["bot"], (1, 1, 1), 0.35)
    dark = mix(P["top"], P["bot"], 0.5)
    for xf, yf, rx, ry, a, sp in _CLOUDS:
        x = ((xf + t * sp) % 1.0) * W
        for xx in _wrap_copies(x, W, rx * W):
            y = yf * H
            _ellipse(ctx, xx, y, rx * W, ry * H)
            _fillc(ctx, dark, a * P["cloud"] * 0.8)
            ctx.fill()
            _ellipse(ctx, xx - rx * W * 0.1, y - ry * H * 0.3, rx * W * 0.7, ry * H * 0.6)
            _fillc(ctx, lit, a * P["cloud"] * 0.8)
            ctx.fill()


# ---------------------------------------------------------------- núi xa
def _far(ctx, W, H, P, dx, t):
    n = 30
    pts = [(-W + dx + 3.0 * W * i / n,
            H * (0.50 + sum(a * math.sin(TAU * k * (-1.0 + 3.0 * i / n) + ph) for k, a, ph in _FAR_COMPS)))
           for i in range(n + 1)]
    pts += [(2 * W + dx, H), (-W + dx, H)]
    _poly(ctx, pts, _tone(mix(P["bot"], (0.36, 0.42, 0.44), 0.5), P, 0.15), outline=False)
    gr = cairo.LinearGradient(0, 0.46 * H, 0, 0.72 * H)
    b = P["bot"]
    gr.add_color_stop_rgba(0, b[0], b[1], b[2], 0.0)
    gr.add_color_stop_rgba(0.5, b[0], b[1], b[2], 0.55)
    gr.add_color_stop_rgba(1, b[0], b[1], b[2], 0.0)
    ctx.set_source(gr)
    ctx.rectangle(0, 0.46 * H, W, 0.26 * H)
    ctx.fill()


# ---------------------------------------------------------------- cây, đạo cụ
def _cypress(ctx, x, y, h, P):
    _cast(ctx, x, y, 0.26 * h, h * 0.9, P)
    _contact(ctx, x, y, 0.26 * h, P)
    _seg(ctx, (x, y), (x, y - h * 0.2), 5, BARK)
    base = _tone(CANOPY, P)
    body = [(x - 0.13 * h, y - 0.12 * h), (x + 0.13 * h, y - 0.12 * h), (x + 0.06 * h, y - 0.55 * h),
            (x, y - h), (x - 0.06 * h, y - 0.55 * h)]
    _poly(ctx, body, base, lw=1.5)
    sgn = 1 if P["skew"] >= 0 else -1
    _poly(ctx, [(x + sgn * 0.02 * h, y - 0.12 * h), (x + sgn * 0.13 * h, y - 0.12 * h),
                (x + sgn * 0.06 * h, y - 0.55 * h), (x, y - h), (x + sgn * 0.02 * h, y - 0.55 * h)],
          shade(base, 0.66), outline=False)
    for fy in (0.3, 0.5, 0.7, 0.85):
        w = 0.12 - 0.1 * fy
        _seg(ctx, (x - w * h, y - fy * h), (x + w * h, y - fy * h - 0.03 * h), 1.2, shade(base, 0.5), outline=False)


def _guan(ctx, x, y, s, P, mil):
    st = _tone(STONE, P)
    _solid(ctx, x, y - 8 * s, y, 15 * s, P, STONE)
    _poly(ctx, [(x - 11 * s, y - 92 * s), (x + 11 * s, y - 92 * s), (x + 14 * s, y - 8 * s), (x - 14 * s, y - 8 * s)], st, lw=1.5)
    _poly(ctx, [(x + 2 * s, y - 92 * s), (x + 11 * s, y - 92 * s), (x + 14 * s, y - 8 * s), (x + 2 * s, y - 8 * s)],
          shade(st, 0.72), outline=False)
    _seg(ctx, (x - 11 * s, y - 56 * s), (x + 12 * s, y - 56 * s), 3 * s, _tone((0.6, 0.5, 0.2), P), outline=False)
    _seg(ctx, (x - 10 * s, y - 86 * s), (x - 18 * s, y - 58 * s), 5 * s, st)
    if mil:
        _seg(ctx, (x + 10 * s, y - 86 * s), (x + 22 * s, y - 60 * s), 5 * s, st)
        _seg(ctx, (x + 22 * s, y - 60 * s), (x + 22 * s, y - 150 * s), 2.2 * s, (0.30, 0.22, 0.14))
        _poly(ctx, [(x + 19 * s, y - 150 * s), (x + 25 * s, y - 150 * s), (x + 22 * s, y - 164 * s)], (0.75, 0.75, 0.78), lw=1)
    else:
        _poly(ctx, [(x + 10 * s, y - 86 * s), (x + 16 * s, y - 86 * s), (x + 8 * s, y - 62 * s), (x + 4 * s, y - 64 * s)],
              (0.82, 0.78, 0.66), lw=1)
    _circle(ctx, x, y - 104 * s, 10 * s, _tone(STONE, P, 0.1))
    for d in (-3.5, 3.5):
        _circle(ctx, x + d * s, y - 105 * s, 1.2 * s, OUTLINE, outline=False)
    _seg(ctx, (x - 3 * s, y - 100 * s), (x + 3 * s, y - 100 * s), 1 * s, OUTLINE, outline=False)
    hat = _tone(ROOF, P)
    hw = 12 if mil else 14
    _poly(ctx, [(x - hw * s, y - 110 * s), (x + hw * s, y - 110 * s), (x + 7 * s, y - 122 * s), (x - 7 * s, y - 122 * s)], hat)
    if mil:
        _seg(ctx, (x, y - 122 * s), (x - 5 * s, y - 140 * s), 3 * s, _tone((0.6, 0.12, 0.10), P))
    else:
        _seg(ctx, (x - 14 * s, y - 110 * s), (x - 23 * s, y - 117 * s), 2 * s, hat)
        _seg(ctx, (x + 14 * s, y - 110 * s), (x + 23 * s, y - 117 * s), 2 * s, hat)


def _gate(ctx, x, y, s, P):
    s *= 1.1
    _solid(ctx, x - 52 * s, y - 150 * s, y, 8 * s, P)
    _solid(ctx, x + 52 * s, y - 150 * s, y, 8 * s, P)
    _apoly(ctx, [(x - 44 * s, y - 140 * s), (x + 44 * s, y - 140 * s), (x + 44 * s, y), (x - 44 * s, y)], (0.07, 0.06, 0.05), 0.9)
    rc = _tone(ROOF, P)
    _poly(ctx, [(x - 88 * s, y - 165 * s), (x - 40 * s, y - 184 * s), (x + 40 * s, y - 184 * s),
                (x + 88 * s, y - 165 * s), (x + 70 * s, y - 152 * s), (x - 70 * s, y - 152 * s)], rc)
    _seg(ctx, (x - 70 * s, y - 153 * s), (x + 70 * s, y - 153 * s), 3 * s, shade(rc, 1.5), outline=False)
    _poly(ctx, [(x - 60 * s, y - 152 * s), (x + 60 * s, y - 152 * s), (x + 52 * s, y - 140 * s), (x - 52 * s, y - 140 * s)],
          _tone((0.55, 0.15, 0.10), P), lw=1.2)


def _urn(ctx, x, y, s, P):
    st = _tone(STONE, P, 0.25)
    _solid(ctx, x, y - 26 * s, y - 12 * s, 7 * s, P, STONE)
    _ell(ctx, x, y - 14 * s, 14 * s, 6 * s, st)
    _seg(ctx, (x, y - 26 * s), (x, y - 36 * s), 3 * s, st)
    for k in range(3):
        _circle(ctx, x + (k - 1) * 3 * s, y - 40 * s - k * 5 * s, 3 * s, _tone((0.8, 0.8, 0.82), P), outline=False)


def _lion(ctx, x, y, s, P):
    body = _tone(STONE, P)
    _solid(ctx, x, y - 10 * s, y, 48 * s, P, STONE_D)
    y -= 10 * s
    _poly(ctx, [(x - 44 * s, y), (x + 40 * s, y), (x + 42 * s, y - 40 * s), (x - 38 * s, y - 44 * s)], body)
    _poly(ctx, [(x + 8 * s, y), (x + 40 * s, y), (x + 42 * s, y - 40 * s), (x + 8 * s, y - 42 * s)], shade(body, 0.74), outline=False)
    _circle(ctx, x + 32 * s, y - 60 * s, 27 * s, _tone(STONE, P, 0.3))
    _circle(ctx, x + 32 * s, y - 60 * s, 19 * s, body)
    for d in (28, 38):
        _circle(ctx, x + d * s, y - 64 * s, 2.2 * s, OUTLINE, outline=False)
    _seg(ctx, (x + 30 * s, y - 52 * s), (x + 40 * s, y - 52 * s), 2 * s, OUTLINE, outline=False)
    _circle(ctx, x + 14 * s, y - 6 * s, 5 * s, _tone(STONE, P, 0.3))


def _beast(ctx, x, y, s, P, kind):
    st = _tone(STONE, P)
    dk = shade(st, 0.68)
    _solid(ctx, x, y - 8 * s, y, 70 * s, P, STONE_D)
    y -= 8 * s
    if kind == "elephant":
        s *= 0.85
        for ox in (-36, -18, 18, 36):
            _seg(ctx, (x + ox * s, y - 40 * s), (x + ox * s, y), 11 * s, dk if ox in (-18, 18) else st)
        _ell(ctx, x, y - 52 * s, 52 * s, 30 * s, st)
        _poly(ctx, [(x - 46 * s, y - 74 * s), (x + 40 * s, y - 74 * s), (x + 36 * s, y - 52 * s), (x - 42 * s, y - 52 * s)],
              _tone((0.7, 0.28, 0.22), P, 0.1), lw=1.2)
        _ell(ctx, x + 46 * s, y - 72 * s, 25 * s, 23 * s, st)
        _seg(ctx, (x + 62 * s, y - 62 * s), (x + 78 * s, y - 18 * s), 10 * s, st)
        _seg(ctx, (x + 66 * s, y - 56 * s), (x + 80 * s, y - 44 * s), 4 * s, (0.92, 0.9, 0.82))
        _circle(ctx, x + 54 * s, y - 80 * s, 2 * s, OUTLINE, outline=False)
    else:
        _seg(ctx, (x - 50 * s, y - 66 * s), (x - 66 * s, y - 36 * s), 6 * s, dk)
        for ox in (-30, -18, 18, 30):
            _seg(ctx, (x + ox * s, y - 44 * s), (x + (ox + (-4 if ox < 0 else 4)) * s, y), 7 * s, dk if abs(ox) == 18 else st)
        _seg(ctx, (x + 38 * s, y - 70 * s), (x + 56 * s, y - 104 * s), 16 * s, st)
        _ell(ctx, x, y - 62 * s, 50 * s, 24 * s, st)
        _poly(ctx, [(x - 14 * s, y - 84 * s), (x + 20 * s, y - 84 * s), (x + 18 * s, y - 70 * s), (x - 12 * s, y - 70 * s)],
              _tone((0.7, 0.28, 0.22), P, 0.1), lw=1.2)
        _ell(ctx, x + 62 * s, y - 108 * s, 14 * s, 10 * s, st)
        _circle(ctx, x + 64 * s, y - 111 * s, 1.8 * s, OUTLINE, outline=False)
        _seg(ctx, (x + 40 * s, y - 80 * s), (x + 54 * s, y - 112 * s), 3 * s, dk, outline=False)


def _statue(ctx, x, y, s, kind, P):
    w, h = SHADOW_DIM[kind]
    _cast(ctx, x, y, w * s, h * s, P)
    _contact(ctx, x, y, w * s, P)
    if kind == "gate":
        _gate(ctx, x, y, s, P)
    elif kind == "lion":
        _lion(ctx, x, y, s, P)
    elif kind in ("elephant", "horse"):
        _beast(ctx, x, y, s, P, kind)
    else:
        _guan(ctx, x, y, s, P, kind == "military")


def _mid(ctx, W, H, P, dx, t):
    s = H / 540.0
    gy = 0.70 * H
    _poly(ctx, [(-W + dx, gy), (2 * W + dx, gy), (2 * W + dx, H), (-W + dx, H)], _tone(GRASS, P), outline=False)
    cx, rx, ry = 0.5 * W + dx, 0.24 * W, 0.30 * H
    arc = [(cx - rx * math.cos(k * math.pi / 24), gy - ry * math.sin(k * math.pi / 24)) for k in range(25)]
    _poly(ctx, arc, _tone(mix(GRASS, (0.5, 0.6, 0.4), 0.3), P))
    ctx.save()
    ctx.new_path()
    for i, p in enumerate(arc):
        (ctx.move_to if i == 0 else ctx.line_to)(*p)
    ctx.close_path()
    ctx.clip()
    sgn = 1 if P["skew"] >= 0 else -1
    x0 = cx + sgn * 0.05 * rx
    _apoly(ctx, [(x0, 0), (x0 + sgn * rx * 2, 0), (x0 + sgn * rx * 2, H), (x0, H)], (0.08, 0.08, 0.07), 0.40)
    ctx.restore()
    # viền sáng phía mặt trời
    ctx.new_path()
    half = arc[:13] if sgn > 0 else arc[12:]
    for i, p in enumerate(half):
        (ctx.move_to if i == 0 else ctx.line_to)(p[0], p[1] + 1)
    ctx.set_line_width(2.5 * s)
    _fillc(ctx, shade(_tone(GRASS, P), 1.35), 0.8)
    ctx.stroke()
    ctx.new_path()
    for k in (0.45, 0.68, 0.86):
        ctx.move_to(cx - rx * k, gy)
        for j in range(1, 13):
            a = j * math.pi / 12
            ctx.line_to(cx - rx * k * math.cos(a), gy - ry * k * math.sin(a))
    ctx.set_line_width(2 * s)
    _fillc(ctx, _tone(GRASS_D, P), 0.8)
    ctx.stroke()
    _solid(ctx, cx, gy - 44 * s, gy, 16 * s, P, STONE_D)
    _apoly(ctx, [(cx - 8 * s, gy - 34 * s), (cx + 8 * s, gy - 34 * s), (cx + 8 * s, gy), (cx - 8 * s, gy)], (0.06, 0.05, 0.05), 0.9)
    for xf in (0.20, 0.80):
        _cypress(ctx, xf * W + dx, gy + 0.01 * H, 250 * s, P)
    for xf, kind in STATUES_L + STATUES_R:
        x = xf * W + dx
        for xx in _wrap_copies(x, W, 200 * s):
            _statue(ctx, xx, gy + 0.02 * H, s, kind, P)
    _urn(ctx, 0.5 * W + dx - 0.07 * W, gy + 0.03 * H, s, P)


# ---------------------------------------------------------------- tiền cảnh
def _near_tree(ctx, x, H, s, P):
    _cast(ctx, x, H - 2, 52 * s, 260 * s, P)
    _seg(ctx, (x, H), (x + 6 * s, 0.15 * H), 26 * s, BARK)
    _seg(ctx, (x + 4 * s, 0.40 * H), (x - 60 * s, 0.25 * H), 10 * s, BARK)
    for cx, cy, r in ((-10, 0.20, 80), (40, 0.12, 70), (-60, 0.10, 60), (10, 0.02, 60)):
        _circle(ctx, x + cx * s, cy * H, r * s, _tone(CANOPY, P, 0.12))
        _circle(ctx, x + (cx - 14) * s, (cy - 0.03) * H, r * s * 0.6, _tone(CANOPY_L, P, 0.12), outline=False)


def _near(ctx, W, H, P, dx, t):
    s = H / 540.0
    pc = _tone((0.60, 0.58, 0.54), P)
    _poly(ctx, [(0.30 * W + dx, 0.91 * H), (0.70 * W + dx, 0.91 * H), (0.92 * W + dx, H), (0.08 * W + dx, H)], pc, lw=1.6)
    ctx.new_path()
    for i in range(1, 4):
        f = i / 4.0
        ctx.move_to(0.30 * W + f * 0.40 * W + dx, 0.91 * H)
        ctx.line_to(0.08 * W + f * 0.84 * W + dx, H)
    ctx.set_line_width(1.5)
    _fillc(ctx, shade(pc, 0.75))
    ctx.stroke()
    ctx.new_path()
    for xf, h in _TUFTS:
        x = (xf * W + dx) % W
        sway = math.sin(t * 1.6 + xf * 30) * 4 * s
        for j in (-1, 1):
            ctx.move_to(x + j * 4 * s, H)
            ctx.line_to(x + j * 6 * s + sway, H - h * 40 * s * (1 - 0.2 * abs(j)))
    ctx.set_line_width(3 * s)
    ctx.set_line_cap(1)
    _fillc(ctx, _tone(GRASS_D, P))
    ctx.stroke()
    for side in (0.04, 0.96):
        for xx in _wrap_copies((side * W + dx) % W, W, 120 * s):
            _near_tree(ctx, xx, H, s, P)
    _fillc(ctx, _tone((0.55, 0.38, 0.18), P), 0.9)
    for a, b, sp in _LEAVES:
        x = ((a + t * sp * 0.05) % 1.0) * W
        y = (0.05 + ((b + t * sp * 0.03) % 1.0) * 0.3) * H
        _ellipse(ctx, x, y, 4 * s, 2 * s)
        ctx.fill()


_LAYERS = {"sky": _sky, "far": _far, "mid": _mid, "near": _near}


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC46. cam_x (m) -> thị sai: far 5%, mid 25%, near 100%."""
    P = TOD.get(tod, TOD["morning"])
    names = META["layers"] if layer == "all" else [layer]
    for name in names:
        fn = _LAYERS.get(name)
        if fn is None:
            continue
        ctx.save()
        fn(ctx, W, H, P, -cam_x * PX_PER_M * PARALLAX[name], t)
        ctx.restore()
