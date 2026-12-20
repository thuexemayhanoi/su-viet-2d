# -*- coding: utf-8 -*-
"""BC04 · Làng Mê Linh (preset village · P02 · buổi sáng).
Cắt giấy 2D bằng cairo. Nhà sàn, cây đa và bụi tre là sprite vẽ một lần rồi blit.
Chỉ dùng math, functools, random.Random(seed) cố định và cairo."""
import math
import random
from functools import lru_cache
import cairo

META = {"id": "BC04", "ten": "Làng Mê Linh", "layers": ["sky", "far", "mid", "near"]}
OUTLINE = (0.10, 0.07, 0.05)
PX_PER_M = 40.0
PARALLAX = {"sky": 0.02, "far": 0.05, "mid": 0.25, "near": 1.0}
GROUND = 0.84
P_MID, P_NEAR = 960.0, 1400.0
_SEED = 20240604

TOD = {
    "dawn":    dict(top="#8FA6C8", bot="#F2B38A", sun="#FFD3A0", sx=0.06, sy=0.80, shadow=0.55, haze=0.28, amb=0.82, glow="#FF9A5C", moon=False),
    "morning": dict(top="#7FB8E0", bot="#CFE8F2", sun="#FFF1C4", sx=0.22, sy=0.30, shadow=0.45, haze=0.12, amb=1.00, glow="#FFE2A0", moon=False),
    "noon":    dict(top="#4E9BD6", bot="#BFE3F2", sun="#FFFBEA", sx=0.50, sy=0.06, shadow=0.12, haze=0.08, amb=1.05, glow="#FFFFFF", moon=False),
    "dusk":    dict(top="#4A4E7A", bot="#F08A4B", sun="#FFB060", sx=0.92, sy=0.72, shadow=0.60, haze=0.30, amb=0.70, glow="#FF8A3D", moon=False),
    "night":   dict(top="#0E1630", bot="#2A3558", sun="#DDE6FF", sx=0.78, sy=0.20, shadow=0.25, haze=0.35, amb=0.40, glow="#3A4A80", moon=True),
}

_rng = random.Random(_SEED)
CLOUDS = [(_rng.random(), 0.07 + 0.12 * _rng.random(), 0.7 + 0.5 * _rng.random()) for _ in range(5)]
CLOUD_PARTS = [(-50, 4, 30, 16), (-10, -6, 38, 22), (30, 2, 34, 18), (64, 8, 24, 12)]
BANYAN_CANOPY = [(-98, -150, 40, 0.0), (100, -150, 42, 0.0), (-30, -160, 50, 0.3),
                 (40, -160, 52, 0.3), (-70, -200, 60, 0.6), (70, -196, 60, 0.6), (0, -234, 78, 1.0)]
HOUSES = [(210, 80, True, 1), (170, 66, False, -1), (190, 74, True, 1)]


@lru_cache(maxsize=64)
def _hx(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _sh(c, k):
    return tuple(min(1.0, v * k) for v in c)


def _env(W, H, tod):
    T = TOD.get(tod, TOD["morning"])
    return {"W": W, "H": H, "S": H / 720.0, "T": T, "lx": (T["sx"] - 0.5) * 2.0,
            "amb": T["amb"], "tint": (0.66, 0.76, 1.0) if T["moon"] else (1.0, 1.0, 1.0),
            "night": T["amb"] < 0.85, "tod": tod}


def _L(e, c):
    k, tr = e["amb"], e["tint"]
    return tuple(min(1.0, c[i] * k * tr[i]) for i in range(3))


def _ox(cam_x, layer):
    return -cam_x * PX_PER_M * PARALLAX[layer]


def _poly(ctx, pts, c, lw=1.6, outline=True):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgb(*c)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _line(ctx, p, q, w, c, outline=False):
    ctx.set_line_cap(1)
    if outline:
        ctx.set_line_width(w + 2.5); ctx.set_source_rgb(*OUTLINE)
        ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()
    ctx.set_line_width(w); ctx.set_source_rgb(*c)
    ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()


def _oval(ctx, x, y, rx, ry, c, lw=1.6, outline=True, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, math.tau); ctx.restore()
    if outline:
        ctx.set_source_rgba(c[0], c[1], c[2], a); ctx.fill_preserve()
        ctx.set_line_width(lw); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    else:
        ctx.set_source_rgba(c[0], c[1], c[2], a); ctx.fill()


def _shadow(ctx, e, x, gy, w, h, a=0.42):
    alpha = a * (0.6 if e["night"] else 1.0)
    sdx = -e["lx"] * h * e["T"]["shadow"]
    ctx.set_source_rgba(OUTLINE[0], OUTLINE[1], OUTLINE[2], alpha * 0.8)
    ctx.move_to(x - w / 2, gy); ctx.line_to(x + w / 2, gy)
    ctx.line_to(x + w / 2 + sdx, gy + 5); ctx.line_to(x - w / 2 + sdx, gy + 5)
    ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(OUTLINE[0], OUTLINE[1], OUTLINE[2], alpha)
    ctx.save(); ctx.translate(x, gy); ctx.scale(w * 0.55, 0.07 * w + 2)
    ctx.arc(0, 0, 1, 0, math.tau); ctx.restore(); ctx.fill()


def _sky(ctx, e, t, cam_x):
    W, H, S, T = e["W"], e["H"], e["S"], e["T"]
    g = cairo.LinearGradient(0, 0, 0, H * 0.8)
    g.add_color_stop_rgb(0, *_hx(T["top"])); g.add_color_stop_rgb(1, *_hx(T["bot"]))
    ctx.set_source(g); ctx.rectangle(0, 0, W, H); ctx.fill()
    sx, sy = T["sx"] * W, T["sy"] * H
    sun, glow = _hx(T["sun"]), _hx(T["glow"])
    for r, a in ((140 * S, 0.12), (70 * S, 0.22)):
        ctx.set_source_rgba(glow[0], glow[1], glow[2], a); ctx.arc(sx, sy, r, 0, math.tau); ctx.fill()
    if T["moon"]:
        ctx.set_source_rgb(*sun); ctx.arc(sx, sy, 22 * S, 0, math.tau); ctx.fill()
        ctx.set_source_rgb(*_hx(T["top"])); ctx.arc(sx + 9 * S, sy - 5 * S, 19 * S, 0, math.tau); ctx.fill()
    else:
        _oval(ctx, sx, sy, 24 * S, 24 * S, sun, lw=1.2)
    ox = _ox(cam_x, "sky")
    if not e["night"]:
        for u, y, sc in CLOUDS:
            cx = ((u * W * 1.6 + ox + t * 12) % (W * 1.6)) - W * 0.3
            for dx, dy, rx, ry in CLOUD_PARTS:
                _oval(ctx, cx + dx * sc * S, y * H + dy * S, rx * sc * S, ry * sc * S, _L(e, (0.97, 0.97, 0.98)), lw=1.4)
    for i in range(3):
        bx = (W * (0.36 + 0.12 * i) + t * 20 + i * 30) % W
        by = H * (0.20 + 0.03 * i)
        _line(ctx, (bx - 7 * S, by), (bx, by + 3 * S), 2 * S, OUTLINE)
        _line(ctx, (bx, by + 3 * S), (bx + 7 * S, by), 2 * S, OUTLINE)


def _ridge(wx, base, amp):
    w = math.tau * wx / 1200.0
    return base - amp * (0.55 * math.sin(w) + 0.3 * math.sin(3 * w + 1.1) + 0.15 * math.sin(5 * w + 0.4))


def _far(ctx, e, t, cam_x):
    W, H, T = e["W"], e["H"], e["T"]
    ox = _ox(cam_x, "far")
    sky_b = _hx(T["bot"])
    xs = range(-40, int(W) + 41, 64)

    def band(base, amp, col):
        pts = [(sx, _ridge(sx - ox, base * H, amp * H)) for sx in xs]
        _poly(ctx, pts + [(W + 40, H), (-40, H)], col, lw=1.8)

    band(0.54, 0.06, _L(e, _mix(_hx("#7C9A86"), sky_b, T["haze"])))
    band(0.62, 0.05, _L(e, _hx("#4F7A4A")))
    y0, y1, n = 0.66 * H, GROUND * H, 6
    water = _L(e, _mix(sky_b, _hx(T["top"]), 0.4))
    rice = _L(e, _hx("#7DA64A"))
    for k in range(n):
        ya = y0 + (y1 - y0) * ((k / n) ** 1.6)
        yb = y0 + (y1 - y0) * (((k + 1) / n) ** 1.6)
        _poly(ctx, [(-20, ya), (W + 20, ya), (W + 20, yb), (-20, yb)],
              _mix(water, rice, 0.25 * k / n) if k % 2 == 0 else _sh(rice, 0.85 + 0.06 * k), lw=1.2)
        if k % 2 == 0:
            for j in range(3):
                sx = (j * 270 + ox + t * 15 + k * 90) % W
                _line(ctx, (sx, (ya + yb) / 2), (sx + 40 * e["S"], (ya + yb) / 2), 1.5, _sh(water, 1.25))


def _surf(w, h):
    return cairo.ImageSurface(cairo.FORMAT_ARGB32, int(w) + 2, int(h) + 2)


@lru_cache(maxsize=32)
def _banyan_sprite(tod, S20):
    S = S20 / 20.0
    w, h = 300 * S, 340 * S
    surf = _surf(w, h); c = cairo.Context(surf)
    c.translate(w / 2, 330 * S)
    e = _env(0, 720 * S, tod)
    trunk = _L(e, (0.42, 0.28, 0.16)); trunk_d = _sh(trunk, 0.7)
    _shadow(c, e, 0, 0, 170 * S, 260 * S, a=0.38)
    _poly(c, [(-44 * S, 0), (-34 * S, -26 * S), (-20 * S, -60 * S), (-15 * S, -130 * S),
              (15 * S, -130 * S), (20 * S, -60 * S), (34 * S, -26 * S), (44 * S, 0)], trunk, lw=2.0)
    _poly(c, [(8 * S, -130 * S), (15 * S, -130 * S), (20 * S, -60 * S), (34 * S, -26 * S), (44 * S, 0), (16 * S, 0)], trunk_d, lw=0, outline=False)
    for dx in (-44, -8, 30):
        _line(c, (dx * S * 0.7, -150 * S), (dx * S, -56 * S), 3.4 * S, trunk, outline=True)
        _line(c, (dx * S, -56 * S), (dx * S + 4 * S, -2 * S), 2.6 * S, trunk_d, outline=True)
    lx = e["lx"]
    for dx, dy, r, tone in BANYAN_CANOPY:
        cx, cy = dx * S, dy * S
        base = _mix((0.16, 0.30, 0.16), (0.42, 0.66, 0.32), tone)
        _oval(c, cx, cy, r * S, r * S * 0.78, _L(e, base), lw=2.0)
        if tone > 0.2:
            _oval(c, cx - lx * 12 * S, cy - 10 * S, r * S * 0.5, r * S * 0.36, _L(e, (0.60, 0.82, 0.44)), outline=False, a=0.8)
    return surf, w / 2, 330 * S


@lru_cache(maxsize=32)
def _house_sprite(tod, S20, idx):
    S = S20 / 20.0
    wd, rh, porch, face = HOUSES[idx]
    w, h = 300 * S, 260 * S
    surf = _surf(w, h); c = cairo.Context(surf)
    c.translate(w / 2, 250 * S)
    e = _env(0, 720 * S, tod)
    w_ = wd * S; fl = -70 * S; wall_h = 85 * S; top = fl - wall_h; ridge = rh * S; d = 34 * S
    s = -1 if e["lx"] > 0 else 1
    _shadow(c, e, 0, 0, w_ * 1.1, ridge + wall_h + 70 * S)
    post = _L(e, (0.30, 0.20, 0.12))
    for px in (-w_ / 2 + 14 * S, -w_ * 0.33, w_ * 0.33, w_ / 2 - 14 * S):
        _poly(c, [(px - 5 * S, 0), (px + 5 * S, 0), (px + 5 * S, fl), (px - 5 * S, fl)], post, lw=1.4)
    _poly(c, [(-w_ / 2, fl), (w_ / 2, fl), (w_ / 2, fl + 10 * S), (-w_ / 2, fl + 10 * S)], _L(e, (0.55, 0.38, 0.22)))
    wall = _L(e, (0.78, 0.62, 0.42))
    _poly(c, [(-w_ / 2, fl), (w_ / 2, fl), (w_ / 2, top), (-w_ / 2, top)], wall)
    _poly(c, [(s * w_ / 2, top), (s * (w_ / 2 + d), top - 0.35 * d), (s * (w_ / 2 + d), fl - 0.35 * d), (s * w_ / 2, fl)], _sh(wall, 0.62), lw=1.4)
    for k in range(1, 6):
        xx = -w_ / 2 + k * w_ / 6
        _line(c, (xx, top + 16 * S), (xx, fl - 2 * S), 1.2 * S, _sh(wall, 0.8))
    if porch:
        for k in range(7):
            xx = -w_ / 2 + 8 * S + k * (w_ - 16 * S) / 6
            _line(c, (xx, fl - 4 * S), (xx, fl - 24 * S), 2.2 * S, _L(e, (0.45, 0.58, 0.28)))
    _poly(c, [(-18 * S, fl), (18 * S, fl), (18 * S, top + 30 * S), (-18 * S, top + 30 * S)], _L(e, (0.20, 0.13, 0.08)), lw=1.2)
    win = (1.0, 0.82, 0.45) if e["night"] else _L(e, (0.92, 0.80, 0.50))
    x0 = w_ * 0.27
    _poly(c, [(x0, top + 22 * S), (x0 + 22 * S, top + 22 * S), (x0 + 22 * S, top + 44 * S), (x0, top + 44 * S)], win, lw=1.6)
    _line(c, (x0 + 11 * S, top + 22 * S), (x0 + 11 * S, top + 44 * S), 1.4 * S, _L(e, (0.3, 0.2, 0.12)))
    thatch = _L(e, (0.84, 0.68, 0.36))
    lc = thatch if e["lx"] < 0 else _sh(thatch, 0.62)
    rc = thatch if e["lx"] > 0 else _sh(thatch, 0.62)
    eave = top + 6 * S
    _poly(c, [(-w_ / 2 - 18 * S, eave), (0, top - ridge), (0, eave)], lc)
    _poly(c, [(0, top - ridge), (w_ / 2 + 18 * S, eave), (0, eave)], rc)
    for k in range(1, 6):
        yy = top - ridge + k * ridge / 6
        half = (w_ * 0.45 + 18 * S) * (k / 6)
        _line(c, (-half, yy + 4 * S), (half, yy + 4 * S), 1.2 * S, _sh(thatch, 0.7))
    _line(c, (-w_ / 2 - 18 * S, eave), (w_ / 2 + 18 * S, eave), 2.5 * S, _sh(thatch, 0.55), outline=True)
    _oval(c, -w_ / 2 - 36 * S, -12 * S, 14 * S, 12 * S, _L(e, (0.45, 0.32, 0.22)), lw=1.4)
    return surf, w / 2, 250 * S


@lru_cache(maxsize=32)
def _bamboo_sprite(tod, S20, sc, stems):
    S = S20 / 20.0 * sc
    w, h = 140 * S, 360 * S
    surf = _surf(w, h); c = cairo.Context(surf)
    e = _env(0, 720 * S, tod)
    green = _L(e, (0.36, 0.55, 0.24)); dark = _L(e, (0.22, 0.36, 0.16))
    offs = ((-30, 280), (-12, 330), (0, 260), (14, 300), (30, 240))[:stems]
    for dx, hh in offs:
        x, top = w / 2 + dx * S, h - 4 - hh * S
        _line(c, (x, h - 4), (x, top), 9 * S, green, outline=True)
        for k in (2, 4):
            yk = h - 4 - hh * S * k / 5
            _line(c, (x - 4 * S, yk), (x + 4 * S, yk), 2 * S, dark)
        for side in (-1, 1):
            for j in (0, 1):
                y1 = top + (4 + 26 * j) * S
                _poly(c, [(x, y1), (x + side * 34 * S, y1 + 20 * S), (x + side * 30 * S, y1 + 26 * S), (x, y1 + 7 * S)], dark, lw=1.1)
    return surf, w / 2, h - 4


def _bamboo(ctx, e, x, gy, t, sc, stems):
    surf, cx, cy = _bamboo_sprite(e["tod"], round(e["S"] * 20), sc, stems)
    ctx.save(); ctx.translate(x, gy)
    ctx.transform(cairo.Matrix(1, 0, 0.03 * math.sin(t * 1.6 + x), 1, 0, 0))
    ctx.set_source_surface(surf, -cx, -cy); ctx.paint(); ctx.restore()


def _blit(ctx, sprite, x, gy):
    surf, cx, cy = sprite
    ctx.set_source_surface(surf, x - cx, gy - cy)
    ctx.paint()


def _mid(ctx, e, t, cam_x):
    W, H, S = e["W"], e["H"], e["S"]
    ox = _ox(cam_x, "mid")
    gy = GROUND * H
    _poly(ctx, [(-20, gy), (W + 20, gy), (W + 20, H + 10), (-20, H + 10)], _L(e, (0.48, 0.62, 0.30)), lw=1.8)
    _poly(ctx, [(-20, gy + 6 * S), (W + 20, gy + 6 * S), (W + 20, gy + 46 * S), (-20, gy + 46 * S)], _L(e, (0.79, 0.66, 0.43)), lw=1.4)
    tod = e["tod"]; S20 = round(S * 20)
    items = [("banyan", 470, 1.0), ("house", 150, 0), ("house", 700, 1), ("bamboo", 330, 1.0), ("bamboo", 880, 0.9)]
    k0 = int(math.floor((-ox - 500) / P_MID)); k1 = int(math.ceil((W - ox + 500) / P_MID))
    for kind in ("banyan", "bamboo", "house"):
        for k in range(k0, k1 + 1):
            for name, off, sc in items:
                x = k * P_MID + ox + off
                if name != kind or x < -250 or x > W + 250:
                    continue
                if kind == "banyan":
                    _blit(ctx, _banyan_sprite(tod, S20), x, gy + 4 * S)
                elif kind == "bamboo":
                    _bamboo(ctx, e, x, gy + 6 * S, t, sc, 3)
                else:
                    _blit(ctx, _house_sprite(tod, S20, int(sc)), x, gy + 8 * S)


NEAR_ITEMS = [("bamboo_edge", 60), ("basket", 300), ("tuft", 480), ("mortar", 700), ("stone", 900),
              ("bush", 1150), ("jar", 1010), ("bench", 560), ("hat", 240), ("fence", 820), ("lantern", 1080)]


def _near(ctx, e, t, cam_x):
    W, H, S = e["W"], e["H"], e["S"]
    ox = _ox(cam_x, "near")
    k0 = int(math.floor((-ox - 200) / P_NEAR)); k1 = int(math.ceil((W - ox + 200) / P_NEAR))
    wood = _L(e, (0.40, 0.28, 0.16))
    for k in range(k0, k1 + 1):
        for kind, off in NEAR_ITEMS:
            x = k * P_NEAR + ox + off
            if x < -150 or x > W + 150:
                continue
            if kind == "bamboo_edge":
                if 0.14 * W <= x <= 0.86 * W:
                    continue
                _bamboo(ctx, e, x, H - 40 * S, t, 1.3, 2)
            elif kind == "bush":
                if 0.14 * W < x < 0.86 * W:
                    continue
                _shadow(ctx, e, x, H - 10 * S, 120 * S, 60 * S, a=0.3)
                for dx, r in ((-40, 34), (0, 44), (40, 36)):
                    _oval(ctx, x + dx * S, H - 40 * S, r * S, r * 0.8 * S, _L(e, (0.26, 0.46, 0.22)), lw=2.0)
            elif kind == "basket":
                gy = 0.93 * H
                _shadow(ctx, e, x, gy, 80 * S, 24 * S, a=0.35)
                _poly(ctx, [(x - 40 * S, gy - 34 * S), (x + 40 * S, gy - 34 * S), (x + 30 * S, gy), (x - 30 * S, gy)], _L(e, (0.70, 0.48, 0.25)), lw=2.0)
                _oval(ctx, x, gy - 34 * S, 40 * S, 10 * S, _L(e, (0.95, 0.85, 0.45)), lw=1.4)
            elif kind == "mortar":
                gy = 0.94 * H
                _shadow(ctx, e, x, gy, 70 * S, 34 * S, a=0.35)
                _poly(ctx, [(x - 24 * S, gy - 52 * S), (x + 24 * S, gy - 52 * S), (x + 28 * S, gy), (x - 28 * S, gy)], _L(e, (0.45, 0.30, 0.18)), lw=2.0)
                _oval(ctx, x, gy - 52 * S, 24 * S, 7 * S, _L(e, (0.30, 0.20, 0.12)), lw=1.2)
                _line(ctx, (x + 16 * S, gy - 54 * S), (x + 52 * S, gy - 72 * S), 5 * S, _L(e, (0.36, 0.24, 0.14)), outline=True)
            elif kind == "jar":
                gy = 0.92 * H
                _shadow(ctx, e, x, gy, 70 * S, 44 * S, a=0.35)
                _oval(ctx, x, gy - 30 * S, 30 * S, 32 * S, _L(e, (0.55, 0.36, 0.22)), lw=2.0)
                _oval(ctx, x, gy - 62 * S, 14 * S, 6 * S, _L(e, (0.30, 0.20, 0.12)), lw=1.2)
            elif kind == "bench":
                gy = 0.90 * H
                _shadow(ctx, e, x, gy, 120 * S, 16 * S, a=0.3)
                _poly(ctx, [(x - 56 * S, gy - 26 * S), (x + 56 * S, gy - 26 * S), (x + 56 * S, gy - 18 * S), (x - 56 * S, gy - 18 * S)], _L(e, (0.60, 0.42, 0.25)), lw=1.6)
                for lx_ in (-48, 46):
                    _line(ctx, (x + lx_ * S, gy - 18 * S), (x + lx_ * S, gy), 5 * S, wood)
            elif kind == "hat":
                gy = 0.91 * H
                _line(ctx, (x, gy), (x, gy - 70 * S), 5 * S, wood, outline=True)
                _poly(ctx, [(x - 50 * S, gy - 62 * S), (x + 50 * S, gy - 62 * S), (x, gy - 92 * S)], _L(e, (0.86, 0.72, 0.42)), lw=2.0)
            elif kind == "fence":
                gy = 0.97 * H
                for px in range(6):
                    xx = x + px * 26 * S
                    _line(ctx, (xx, gy), (xx, gy - 44 * S), 5 * S, _L(e, (0.42, 0.56, 0.26)), outline=True)
                _line(ctx, (x, gy - 34 * S), (x + 130 * S, gy - 34 * S), 3 * S, _L(e, (0.30, 0.42, 0.20)))
            elif kind == "lantern":
                gy = 0.90 * H
                _line(ctx, (x, gy), (x, gy - 90 * S), 4 * S, wood, outline=True)
                glow = (1.0, 0.80, 0.42) if e["night"] else _L(e, (0.96, 0.58, 0.30))
                _oval(ctx, x, gy - 100 * S, 14 * S, 18 * S, glow, lw=1.4)
            elif kind == "tuft":
                for j, dx in enumerate((-10, -3, 4, 11)):
                    _line(ctx, (x + dx * S, H), (x + dx * S + math.sin(t * 2 + j) * 4 * S, H - (22 - 3 * abs(j - 1.5)) * S), 2.2 * S, _L(e, (0.30, 0.50, 0.22)), outline=True)
            elif kind == "stone":
                _oval(ctx, x, 0.955 * H, 26 * S, 7 * S, _L(e, (0.55, 0.55, 0.52)), lw=1.4)


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC04. layer: sky | far | mid | near | all."""
    e = _env(W, H, tod)
    todo = META["layers"] if layer == "all" else [layer]
    fn = {"sky": _sky, "far": _far, "mid": _mid, "near": _near}
    ctx.save()
    try:
        for name in todo:
            if name in fn:
                fn[name](ctx, e, t, cam_x)
    finally:
        ctx.restore()
