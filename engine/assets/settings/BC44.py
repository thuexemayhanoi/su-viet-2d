# -*- coding: utf-8 -*-
"""BC44 - Tây Kết (đồng, sông, ban ngày), bối cảnh cắt giấy cho series Sử Việt 2D.

Các lớp: sky (không thị sai), far (5%), mid (25%), near (100%).
Số ngẫu nhiên lấy từ random.Random(seed) cố định. S = H/600."""
import math
import random
import cairo
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix, OUTLINE

META = {"id": "BC44", "ten": "Tây Kết", "layers": ["sky", "far", "mid", "near"]}

TAU = math.tau
P = 2400.0
DIKE = 120.0
PX_PER_M = 24.0
HORIZON = 0.56
PAR = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}
SEED = {"sky": 4414, "far": 4412, "mid": 4411, "near": 4413}

TOD = {
    "dawn":    dict(top="#5a6b93", bot="#ffd7a8", mid="#f4b08a", sun=(0.14, 0.50), sun_c="#ffc98a",
                    sh_x=1.4, light=0.78, tint=(1.0, 0.90, 0.80), stars=0.0, moon=False, haze="#e9c3a0"),
    "morning": dict(top="#6fb6e8", bot="#cfeaf7", mid="#a9d8ef", sun=(0.25, 0.28), sun_c="#fff1b8",
                    sh_x=0.9, light=0.95, tint=(1.0, 1.0, 0.97), stars=0.0, moon=False, haze="#d7e9ef"),
    "noon":    dict(top="#3d8fd9", bot="#b9e0f5", mid="#8fcbeb", sun=(0.50, 0.08), sun_c="#fffbe0",
                    sh_x=0.12, light=1.0, tint=(1.0, 1.0, 1.0), stars=0.0, moon=False, haze="#c7e6f5"),
    "dusk":    dict(top="#3b3b7a", bot="#f7b25e", mid="#d9674a", sun=(0.84, 0.50), sun_c="#ffb070",
                    sh_x=-1.3, light=0.72, tint=(1.0, 0.82, 0.72), stars=0.0, moon=False, haze="#e8a78a"),
    "night":   dict(top="#0b1430", bot="#34497a", mid="#1b2a55", sun=(0.70, 0.20), sun_c="#e8ecf5",
                    sh_x=-0.4, light=0.40, tint=(0.55, 0.66, 0.98), stars=1.0, moon=True, haze="#4a5c86"),
}

_CACHE = {}
_LC = {}


def _rgb(c):
    return hex2rgb(c) if isinstance(c, str) else tuple(c)


def _lit(c, T):
    key = (c if isinstance(c, str) else tuple(c), tuple(T["tint"]), T["light"])
    v = _LC.get(key)
    if v is None:
        r, g, b = _rgb(c)
        k = T["light"]; tr, tg, tb = T["tint"]
        v = (min(1.0, r * k * tr), min(1.0, g * k * tg), min(1.0, b * k * tb))
        _LC[key] = v
    return v


def _tint(c, T):
    r, g, b = _rgb(c)
    tr, tg, tb = T["tint"]
    return (min(1.0, r * tr), min(1.0, g * tg), min(1.0, b * tb))


def _shadow(ctx, x, yb, w, h, T, a=0.38):
    if h <= 0:
        return
    dx = T["sh_x"] * h
    dy = 0.10 * h
    ctx.move_to(x, yb); ctx.line_to(x + w, yb); ctx.line_to(x + w + dx, yb + dy); ctx.line_to(x + dx, yb + dy)
    ctx.close_path()
    ctx.set_source_rgba(0.06, 0.04, 0.02, a)
    ctx.fill()


def _visible(wx, off, W, margin=160.0):
    sx = (wx - off) % P
    return [c for c in (sx - P, sx, sx + P) if -margin < c < W + margin]


def _data(key):
    if key in _CACHE:
        return _CACHE[key]
    rng = random.Random(SEED.get(key, 4400))
    if key == "mid":
        objs = []
        for _ in range(15):
            kind = rng.choices(["house", "tree", "bamboo", "haystack", "jars", "net"],
                               weights=[4, 3, 2, 2, 1, 1])[0]
            objs.append((rng.uniform(0, P), kind, rng.uniform(0.85, 1.15), rng.uniform(0.0, 0.05)))
        objs.sort(key=lambda o: o[3])
        data = {"objs": objs,
                "boats": [(rng.uniform(0, P), rng.uniform(0.9, 1.2), rng.choice((-1, 1))) for _ in range(2)]}
    elif key == "far":
        data = [(rng.uniform(0, P), rng.uniform(9, 16), rng.uniform(0.0, 0.03)) for _ in range(18)]
    elif key == "near":
        data = {
            # cây gần: (x thế giới, độ rộng thân, tỉ lệ, bán kính tán) - thân nối từ gốc lên tán
            "trees": [(rng.uniform(0, P), rng.uniform(26, 34), rng.uniform(0.95, 1.1), rng.uniform(85, 105)) for _ in range(4)],
            "grass": [(rng.uniform(0, P), rng.uniform(0.90, 0.99), rng.uniform(10, 22)) for _ in range(22)],
            "bamboo": [(rng.uniform(0, P), rng.uniform(0.9, 1.2)) for _ in range(4)],
        }
    else:
        data = {
            "clouds": [(rng.uniform(0, 1), rng.uniform(0.08, 0.36), rng.uniform(0.7, 1.4)) for _ in range(5)],
            "stars": [(rng.uniform(0, 1), rng.uniform(0.0, 0.45), rng.uniform(0.6, 1.8)) for _ in range(36)],
        }
    _CACHE[key] = data
    return data


def _ridge(wx, S):
    u = TAU * wx / P
    return S * (18 * math.sin(3 * u + 0.4) + 10 * math.sin(7 * u + 1.7) + 6 * math.sin(11 * u))


def _river_y(wx, H):
    u = TAU * wx / P
    return H * (0.63 + 0.025 * math.sin(u) + 0.012 * math.sin(2 * u + 1.0))


def _river_hw(wx, H):
    u = TAU * wx / P
    return H * (0.030 + 0.008 * math.cos(2 * u))


def _sky(ctx, W, H, t, off, T):
    hz = H * HORIZON
    g = cairo.LinearGradient(0, 0, 0, hz + 4)
    g.add_color_stop_rgb(0.0, *_tint(T["top"], T))
    g.add_color_stop_rgb(0.6, *_tint(T["mid"], T))
    g.add_color_stop_rgb(1.0, *_tint(T["bot"], T))
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()
    sx, sy = T["sun"][0] * W, T["sun"][1] * H
    sc = _rgb(T["sun_c"])
    rad = H * (0.12 if not T["moon"] else 0.08)
    glow = cairo.RadialGradient(sx, sy, 0, sx, sy, rad * 3.4)
    glow.add_color_stop_rgba(0.0, sc[0], sc[1], sc[2], 0.6)
    glow.add_color_stop_rgba(1.0, sc[0], sc[1], sc[2], 0.0)
    ctx.set_source(glow)
    ctx.arc(sx, sy, rad * 3.4, 0, TAU)
    ctx.fill()
    _circle(ctx, sx, sy, rad, sc, outline=False)
    if T["moon"]:
        _circle(ctx, sx + rad * 0.35, sy - rad * 0.2, rad * 0.85, _tint(T["top"], T), outline=False)
    if T["stars"] > 0:
        for i, (fx, fy, r) in enumerate(_data("sky")["stars"]):
            ctx.set_source_rgba(1, 1, 0.95, max(0.0, (0.45 + 0.4 * math.sin(t * 2.0 + i)) * T["stars"]))
            ctx.arc(fx * W, fy * H, 1.0 + 0.4 * r, 0, TAU)
            ctx.fill()
    lit = _lit((1.0, 1.0, 1.0), T)
    dark = shade(lit, 0.82)
    for fx, fy, s in _data("sky")["clouds"]:
        cx = ((fx * W + t * 10.0 * s) % (W + 400)) - 200
        cy = fy * H
        u = H * 0.035 * s
        _poly(ctx, [(cx - u * 1.2, cy + u * 0.9), (cx + u * 3.8, cy + u * 0.9),
                    (cx + u * 3.6, cy + u * 1.5), (cx - u * 1.0, cy + u * 1.5)], dark, outline=False)
        _circle(ctx, cx, cy, u * 1.2, lit, outline=False)
        _circle(ctx, cx + u * 1.3, cy - u * 0.4, u * 1.5, lit, outline=False)
        _circle(ctx, cx + u * 2.6, cy, u * 1.1, lit, outline=False)


def _far(ctx, W, H, t, off, T):
    S = H / 600.0
    hz = H * HORIZON
    haze = _tint(T["haze"], T)
    for k, (base, col, fac) in enumerate(((0.0, "#8fa6b8", 0.35), (-14 * S, "#7d95a8", 0.20))):
        pts = [(sx, hz + base - _ridge(sx + off + 300 * k, S) * (1 if k == 0 else 0.7))
               for sx in range(-40, int(W) + 81, 50)]
        pts += [(W + 80, H), (-40, H)]
        _poly(ctx, pts, mix(_tint(col, T), haze, fac), outline=False)
    cc = mix(_tint("#4f7460", T), haze, 0.45)
    for wx, r, dy in _data("far"):
        for c in _visible(wx, off, W, 40):
            _circle(ctx, c, hz - _ridge(wx, S) - 6 * S - dy * H, r * S, cc, outline=False)


def _house(ctx, x, yb, s, S, T):
    w, h = 74 * S * s, 42 * S * s
    fl = 0.30 * h
    _shadow(ctx, x, yb, w, h * 1.2, T)
    wood = shade(_lit("#6b4a2e", T), 0.9)
    for px in (0.06, 0.38, 0.62, 0.94):
        _seg(ctx, (x + w * px, yb), (x + w * px, yb - fl), 2.4 * S * s, wood, outline=False)
    base = yb - fl
    top = base - h * 0.85
    wall = _lit("#d9b98c", T)
    side = shade(wall, 0.68)
    _poly(ctx, [(x + w * 0.08, top), (x + w * 0.92, top), (x + w * 0.92, base), (x + w * 0.08, base)], wall, lw=1.5)
    a, b = (0.72, 0.92) if T["sh_x"] >= 0 else (0.08, 0.28)
    _poly(ctx, [(x + w * a, top), (x + w * b, top), (x + w * b, base), (x + w * a, base)], side, outline=False)
    _poly(ctx, [(x + w * 0.40, base), (x + w * 0.40, base - h * 0.45), (x + w * 0.58, base - h * 0.45),
                (x + w * 0.58, base)], _lit("#3d2a1c", T), outline=False)
    _poly(ctx, [(x + w * 0.14, top + h * 0.2), (x + w * 0.26, top + h * 0.2), (x + w * 0.26, top + h * 0.4),
                (x + w * 0.14, top + h * 0.4)], _lit("#ffe6a8", T), outline=False)
    _poly(ctx, [(x + w * 0.02, base + 1), (x + w * 0.98, base + 1), (x + w * 0.98, base + 4 * S),
                (x + w * 0.02, base + 4 * S)], _lit("#8a6a44", T), outline=False)
    roof = _lit("#b8873f", T)
    rt = (x + w * 0.5, top - h * 0.62)
    _poly(ctx, [(x - w * 0.14, top + 2), (x + w * 1.14, top + 2), rt], roof, lw=1.5)
    if T["sh_x"] >= 0:
        _poly(ctx, [(x + w * 0.5, top + 2), (x + w * 1.14, top + 2), rt], shade(roof, 0.72), outline=False)
    else:
        _poly(ctx, [(x - w * 0.14, top + 2), (x + w * 0.5, top + 2), rt], shade(roof, 0.72), outline=False)


def _tree(ctx, x, yb, s, S, T):
    trunk_h = 50 * S * s
    r = 28 * S * s
    _shadow(ctx, x - r, yb, 2 * r, r * 0.9, T, 0.26)
    _poly(ctx, [(x - 5 * S * s, yb), (x + 5 * S * s, yb), (x + 3 * S * s, yb - trunk_h), (x - 3 * S * s, yb - trunk_h)],
          _lit("#5a4030", T), outline=False)
    cy = yb - trunk_h
    base, hi = _lit("#3d7a3a", T), _lit("#5b9a4e", T)
    lo = shade(base, 0.7)
    for dx, dy, k in ((0, 0, 1.0), (-18, 6, 0.85), (18, 4, 0.9), (0, -14, 0.85)):
        _circle(ctx, x + dx * S * s, cy + dy * S * s, r * k, base, outline=False)
        _circle(ctx, x + dx * S * s + r * 0.25 * k, cy + dy * S * s + r * 0.3 * k, r * k * 0.7, lo, outline=False)
    _circle(ctx, x - 6 * S * s, cy - 8 * S * s, r * 0.5, hi, outline=False)


def _bamboo(ctx, x, yb, s, S, T, t):
    sway = 2.5 * S * math.sin(t * 1.3 + x * 0.01)
    for i in range(5):
        bx = x + i * 4 * S * s
        h = (70 + 14 * (i % 3)) * S * s
        _seg(ctx, (bx, yb), (bx + sway + i * 0.5, yb - h), 2.6 * S * s, _lit("#6f9b4c", T), outline=False)
        _circle(ctx, bx + sway, yb - h, 4 * S * s, _lit("#7fb35a", T), outline=False)


def _haystack(ctx, x, yb, s, S, T):
    r = 20 * S * s
    _shadow(ctx, x - r, yb, 2 * r, r * 0.5, T, 0.3)
    _circle(ctx, x, yb - r * 0.9, r, _lit("#d8b45a", T), outline=False)
    _circle(ctx, x + r * 0.3, yb - r * 0.7, r * 0.8, shade(_lit("#d8b45a", T), 0.7), outline=False)
    for i in range(4):
        _seg(ctx, (x - r * 0.6 + i * r * 0.4, yb - r * 0.4), (x - r * 0.5 + i * r * 0.4, yb - r * 1.5),
             1.0, _lit("#a88a3a", T), outline=False)


def _jars(ctx, x, yb, s, S, T):
    for i, k in enumerate((0.8, 1.0, 0.7)):
        cx = x + i * 14 * S * s
        _shadow(ctx, cx - 6 * S, yb, 12 * S, 5 * S, T, 0.3)
        _circle(ctx, cx, yb - 10 * S * k, 8 * S * k, _lit("#8a5a3a", T))
        _poly(ctx, [(cx - 3 * S, yb - 16 * S * k), (cx + 3 * S, yb - 16 * S * k), (cx + 4 * S, yb - 18 * S * k),
                    (cx - 4 * S, yb - 18 * S * k)], shade(_lit("#8a5a3a", T), 0.8), outline=False)


def _net(ctx, x, yb, s, S, T):
    h = 46 * S * s
    _shadow(ctx, x - 20 * S, yb, 50 * S, 10 * S, T, 0.25)
    for px in (x - 18 * S, x + 22 * S):
        _seg(ctx, (px, yb), (px, yb - h), 2.5 * S, _lit("#6b4a2e", T), outline=False)
    _poly(ctx, [(x - 18 * S, yb - h), (x + 22 * S, yb - h), (x + 18 * S, yb - h * 0.2), (x - 14 * S, yb - h * 0.2)],
          _lit("#c9b98a", T), lw=1)
    for i in range(1, 4):
        yy = yb - h + i * h * 0.2
        _seg(ctx, (x - 18 * S, yy), (x + 22 * S, yy), 0.8, _lit("#8a7a50", T), outline=False)


def _boat(ctx, x, yb, s, S, T, d):
    k = S * s * d
    hull = _lit("#7a5530", T)
    _poly(ctx, [(x - 45 * k, yb - 8 * S), (x + 45 * k, yb - 8 * S), (x + 36 * k, yb + 2 * S), (x - 36 * k, yb + 2 * S)],
          hull, lw=1.2)
    _poly(ctx, [(x - 45 * k, yb - 8 * S), (x + 45 * k, yb - 8 * S), (x + 45 * k, yb - 5 * S), (x - 45 * k, yb - 5 * S)],
          shade(hull, 0.7), outline=False)
    _seg(ctx, (x, yb - 8 * S), (x, yb - 40 * S * s), 2 * S, _lit("#5a3d22", T), outline=False)
    _poly(ctx, [(x, yb - 40 * S * s), (x + 22 * k, yb - 34 * S * s), (x, yb - 28 * S * s)],
          _lit("#c33b2b", T), outline=False)


def _mid(ctx, W, H, t, off, T):
    S = H / 600.0
    hz = H * HORIZON
    edges = [hz + 4 * S, hz + 22 * S, hz + 46 * S, hz + 76 * S, hz + 110 * S, H * 0.63]
    for i in range(len(edges) - 1):
        y0, y1 = edges[i], edges[i + 1]
        _poly(ctx, [(-20, y0), (W + 20, y0), (W + 20, y1), (-20, y1)],
              _lit("#7fae4a" if i % 2 == 0 else "#9bc260", T), outline=False)
        _poly(ctx, [(-20, y0), (W + 20, y0), (W + 20, y0 + 3 * S), (-20, y0 + 3 * S)], _lit("#cfe9f0", T), outline=False)
    x = (-off) % DIKE - DIKE
    while x < W + DIKE:
        _seg(ctx, (x, hz + 4 * S), (x - 6 * S, H * 0.63), 1.2 * S, _lit("#5d7f35", T), outline=False)
        x += DIKE
    top, bot = [], []
    for sx in range(-20, int(W) + 41, 30):
        wx = sx + off
        yc, hw = _river_y(wx, H), _river_hw(wx, H)
        top.append((sx, yc - hw)); bot.append((sx, yc + hw))
    _poly(ctx, top + bot[::-1], _lit("#5fa8c9", T), outline=False)
    for i in range(0, len(top) - 1, 3):
        y = (top[i][1] + bot[i][1]) / 2
        _seg(ctx, (top[i][0], y), (top[i + 1][0], y), 1.5 * S, _lit("#d8f1fb", T), outline=False)
    for wx, kind, s, dy in _data("mid")["objs"]:
        yb = H * 0.66 + dy * H
        for x in _visible(wx, off, W, 120):
            if kind == "house":
                _house(ctx, x, yb, s, S, T)
            elif kind == "tree":
                _tree(ctx, x, yb, s, S, T)
            elif kind == "bamboo":
                _bamboo(ctx, x, yb, s, S, T, t)
            elif kind == "haystack":
                _haystack(ctx, x, yb, s, S, T)
            elif kind == "jars":
                _jars(ctx, x, yb, s, S, T)
            else:
                _net(ctx, x, yb, s, S, T)
    for wx, s, d in _data("mid")["boats"]:
        for x in _visible(wx, off, W, 120):
            _boat(ctx, x, _river_y(wx, H) + 6 * S, s, S, T, d)
    road = [(-20, H * 0.70)]
    for sx in range(0, int(W) + 61, 80):
        road.append((sx, H * (0.70 + 0.01 * math.sin(TAU * (sx + off) / P))))
    road += [(W + 20, H * 0.70), (W + 20, H), (-20, H)]
    _poly(ctx, road, _lit("#c9a470", T), outline=False)
    _poly(ctx, [(-20, H * 0.74), (W + 20, H * 0.74), (W + 20, H * 0.80), (-20, H * 0.80)],
          _lit("#b48c5a", T), outline=False)


def _near_tree(ctx, c, W, H, S, w, s, r, T):
    """Cây lớn ở mép khung: thân liền từ gốc (đất) lên tán, có rễ, nhánh, bóng đổ."""
    gy = H * 0.86
    cy = H * 0.12
    tw = w * S * s
    rr = r * S * s
    left = T["sh_x"] >= 0      # nắng từ trái -> mặt phải tối
    _shadow(ctx, c - tw * 0.8, gy, tw * 1.6, tw * 2.2, T, 0.30)
    bark = _lit("#5a4030", T)
    dk = shade(bark, 0.62)
    # thân + rễ loe
    _poly(ctx, [(c - tw * 1.1, gy + 3 * S), (c - tw * 0.55, gy - 40 * S), (c - tw * 0.42, cy + rr * 0.3),
                (c + tw * 0.42, cy + rr * 0.3), (c + tw * 0.55, gy - 40 * S), (c + tw * 1.1, gy + 3 * S)], bark, lw=1.5)
    a, b = (0.05, 0.55) if left else (-0.55, -0.05)
    xa, xb = (c + tw * 0.05, c + tw * 0.55) if left else (c - tw * 0.55, c - tw * 0.05)
    _poly(ctx, [(xa, gy), (xb, gy - 40 * S), (xb * 0.98 + c * 0.02, cy + rr * 0.3), (xa, cy + rr * 0.3)], dk, outline=False)
    for i in range(1, 6):   # vân vỏ cây
        yy = gy - i * (gy - cy) / 6.5
        _seg(ctx, (c - tw * 0.3, yy), (c - tw * 0.1, yy - 10 * S), 1.2, dk, outline=False)
    # hai nhánh đỡ tán
    _seg(ctx, (c, cy + rr * 0.9), (c - rr * 0.7, cy + rr * 0.15), tw * 0.35, bark, outline=False)
    _seg(ctx, (c, cy + rr * 0.9), (c + rr * 0.7, cy + rr * 0.15), tw * 0.35, bark, outline=False)
    # tán: nhiều cụm quanh đỉnh thân; mặt tối phía đối diện nắng
    base = _lit("#2e5e2c", T)
    lo = shade(base, 0.65)
    hi = _lit("#4a8a40", T)
    sd = -1 if left else 1
    for dx, dy, k in ((0, 0, 1.0), (-0.75, 0.15, 0.75), (0.75, 0.1, 0.8), (-0.3, -0.45, 0.7), (0.4, 0.45, 0.65)):
        px, py, pr = c + dx * rr, cy + dy * rr, rr * k
        _circle(ctx, px, py, pr, base, outline=False)
        _circle(ctx, px - sd * pr * 0.28, py + pr * 0.28, pr * 0.7, lo, outline=False)
        _circle(ctx, px + sd * pr * 0.2, py - pr * 0.25, pr * 0.45, hi, outline=False)


def _near(ctx, W, H, t, off, T):
    S = H / 600.0
    d = _data("near")
    # bụi tre mép khung (sau cây)
    for wx, s in d["bamboo"]:
        for c in _visible(wx, off, W, 60):
            if W * 0.25 < c < W * 0.75:
                continue
            _bamboo(ctx, c, H * 0.92, s * 1.6, S, T, t)
    for wx, w, s, r in d["trees"]:
        for c in _visible(wx, off, W, 140):
            if W * 0.22 < c < W * 0.78:
                continue
            _near_tree(ctx, c, W, H, S, w, s, r, T)
    for wx, fy, h in d["grass"]:
        for c in _visible(wx, off, W, 30):
            base = fy * H
            hh = h * S
            _poly(ctx, [(c - 4 * S, base), (c, base - hh), (c + 4 * S, base)], _lit("#4e7f3a", T), outline=False)
            _poly(ctx, [(c + 2 * S, base), (c + 9 * S, base - hh * 0.7), (c + 9 * S, base)],
                  _lit("#3d6b2e", T), outline=False)
    g = cairo.LinearGradient(0, H * 0.7, 0, H)
    g.add_color_stop_rgba(0.0, 0, 0, 0, 0.0)
    g.add_color_stop_rgba(1.0, 0.05, 0.03, 0.02, 0.18 * (1.0 - T["light"] * 0.5))
    ctx.set_source(g)
    ctx.rectangle(0, H * 0.7, W, H * 0.3)
    ctx.fill()


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC44. layer: sky | far | mid | near | all. tod: dawn | morning | noon | dusk | night."""
    T = TOD.get(tod, TOD["morning"])
    names = META["layers"] if layer == "all" else [layer]
    fns = {"sky": _sky, "far": _far, "mid": _mid, "near": _near}
    if len(_LC) > 4000:
        _LC.clear()
    for name in names:
        if name not in fns:
            continue
        off = cam_x * PX_PER_M * PAR[name]
        ctx.save()
        fns[name](ctx, float(W), float(H), float(t), float(off), T)
        ctx.restore()
