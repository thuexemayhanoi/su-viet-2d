# -*- coding: utf-8 -*-
"""BC31 - Phòng tuyến sông Như Nguyệt (1077): bối cảnh cắt giấy, 4 lớp thị sai.
Chỉ dùng math, random (Random cục bộ có seed), cairo. Không đọc file, không mạng."""
import math
import random
import cairo

META = {"id": "BC31", "ten": "Phòng tuyến sông Như Nguyệt", "layers": ["sky", "far", "mid", "near"]}

SEED = 1077
TAU = math.tau
OUTLINE = (0.10, 0.07, 0.05)
PPM = 55.0
PAR = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}
PER = {"far": 2000.0, "mid": 2400.0, "near": 1800.0}


def _hex(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


KIT_RED = _hex("#B71C1C")
KIT_GOLD = _hex("#FFC107")
KIT_BROWN = _hex("#5D4037")
KIT_SKIN = _hex("#C68E5A")
KIT_NAVY = _hex("#37474F")
EARTH = (0.56, 0.42, 0.27)
WOOD = (0.42, 0.28, 0.16)
BAMBOO = (0.52, 0.62, 0.28)
LEAF = (0.24, 0.45, 0.20)
ROOF = (0.30, 0.18, 0.14)
HILL = (0.42, 0.52, 0.46)
HILL_NEAR = (0.30, 0.40, 0.36)
WHITE = (1.0, 1.0, 1.0)

TOD = {
    "dawn": dict(top=(0.28, 0.33, 0.50), bot=(0.96, 0.66, 0.50), sun=(1.0, 0.66, 0.38),
                 sun_x=0.12, sun_y=0.52, elev=0.15, amb=0.80, tint=(1.0, 0.85, 0.75),
                 water=(0.45, 0.50, 0.60), night=False),
    "morning": dict(top=(0.45, 0.67, 0.86), bot=(0.90, 0.94, 0.97), sun=(1.0, 0.92, 0.72),
                    sun_x=0.25, sun_y=0.28, elev=0.5, amb=1.0, tint=(1, 1, 1),
                    water=(0.35, 0.55, 0.62), night=False),
    "noon": dict(top=(0.36, 0.62, 0.90), bot=(0.80, 0.90, 0.98), sun=(1.0, 0.97, 0.88),
                 sun_x=0.5, sun_y=0.10, elev=1.0, amb=1.05, tint=(1, 1, 1),
                 water=(0.30, 0.56, 0.66), night=False),
    "dusk": dict(top=(0.36, 0.24, 0.42), bot=(0.98, 0.45, 0.27), sun=(1.0, 0.50, 0.22),
                 sun_x=0.88, sun_y=0.50, elev=0.12, amb=0.75, tint=(1.0, 0.75, 0.60),
                 water=(0.55, 0.35, 0.35), night=False),
    "night": dict(top=(0.03, 0.04, 0.10), bot=(0.12, 0.16, 0.28), sun=(0.80, 0.85, 0.95),
                  sun_x=0.72, sun_y=0.18, elev=0.0, amb=0.38, tint=(0.55, 0.65, 1.0),
                  water=(0.08, 0.12, 0.22), night=True),
}

_RNG = random.Random(SEED)
_CLOUDS = [(_RNG.random(), 0.10 + 0.20 * _RNG.random(), 0.7 + 0.6 * _RNG.random()) for _ in range(6)]
_STARS = [(_RNG.random(), 0.02 + 0.5 * _RNG.random(), 0.8 + 1.2 * _RNG.random(), 0.3 + 0.7 * _RNG.random())
          for _ in range(70)]
_RIP = [(_RNG.uniform(0, 2400), 0.64 + 0.26 * _RNG.random(), 14 + 30 * _RNG.random()) for _ in range(40)]
_RSTAKE = sorted(_RNG.uniform(0, 2400) for _ in range(9))
_GRASS = [i * 45 + _RNG.uniform(-8, 8) for i in range(40)]
_CHONG = [(i * 60 + _RNG.uniform(-4, 4), 1 if i % 2 else -1) for i in range(30)]
_RIDGE = [(x, 0.40 + 0.030 * math.sin(2 * TAU * x / 2000) + 0.018 * math.sin(5 * TAU * x / 2000 + 1.3)
           + 0.010 * math.sin(9 * TAU * x / 2000)) for x in range(0, 2001, 100)]
_NEAR_HILL = [(x, 0.47 + 0.02 * math.sin(3 * TAU * x / 2000 + 0.5) + 0.012 * math.sin(7 * TAU * x / 2000))
              for x in range(0, 2001, 100)]


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _sh(c, k):
    return tuple(min(1.0, max(0.0, v * k)) for v in c)


def _lit(c, T):
    return tuple(min(1.0, c[i] * T["amb"] * T["tint"][i]) for i in range(3))


def _rgb(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _fill(ctx, pts, rgb, lw=2.0, sc=1.0, outline=True, alpha=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _rgb(ctx, rgb, alpha)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw * sc)
        _rgb(ctx, OUTLINE, alpha)
        ctx.stroke()
    else:
        ctx.fill()


def _line(ctx, p, q, w, rgb, alpha=1.0):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(w)
    _rgb(ctx, rgb, alpha)
    ctx.move_to(*p)
    ctx.line_to(*q)
    ctx.stroke()


def _disc(ctx, x, y, r, rgb, alpha=1.0):
    ctx.arc(x, y, r, 0, TAU)
    _rgb(ctx, rgb, alpha)
    ctx.fill()


def _ell(ctx, x, y, rx, ry, rgb, alpha=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _rgb(ctx, rgb, alpha)
    ctx.fill()


def _xs(wx, off, P, W, pad):
    x = ((wx - off) % P) - P
    while x <= W + pad:
        if x >= -pad:
            yield x
        x += P


def _shadow(ctx, x, y, w, h, T, sc, alpha_k=1.0):
    L = 0.3 + 1.6 * (1.0 - T["elev"])
    dx = -2.0 * (T["sun_x"] - 0.5) * L * h * 0.6
    a = (0.30 if T["night"] else 0.42) * alpha_k
    _fill(ctx, [(x - w, y), (x + w, y), (x + w + dx, y + 0.02 * h), (x - w + dx, y + 0.02 * h)],
          (0.08, 0.05, 0.03), outline=False, alpha=a)


def _flag(ctx, px, py, sc, t, ph, T):
    _line(ctx, (px, py), (px, py + 110 * sc), 3 * sc, _lit(WOOD, T))
    w = math.sin(t * 4 + ph) * 5 * sc
    pts = [(px + 2 * sc, py + 2 * sc), (px + 52 * sc, py + 6 * sc + w),
           (px + 50 * sc, py + 34 * sc - w), (px + 2 * sc, py + 36 * sc)]
    _fill(ctx, pts, _lit(KIT_RED, T), 1.5, sc)
    _fill(ctx, [(px + 2 * sc, py + 26 * sc), (px + 50 * sc, py + 28 * sc - w),
                (px + 50 * sc, py + 34 * sc - w), (px + 2 * sc, py + 36 * sc)], _sh(_lit(KIT_RED, T), 0.75),
          outline=False)
    _line(ctx, (px + 3 * sc, py + 32 * sc), (px + 48 * sc, py + 32 * sc), 3 * sc, _lit(KIT_GOLD, T))


def _sky(ctx, W, H, T, t, sc):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *T["top"])
    g.add_color_stop_rgb(1, *T["bot"])
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()
    sx, sy = T["sun_x"] * W, T["sun_y"] * H
    if T["night"]:
        for fx, fy, r, a in _STARS:
            _disc(ctx, fx * W, fy * H, r * sc, (0.92, 0.94, 1.0), a * 0.8)
        _disc(ctx, sx, sy, 38 * sc, (0.92, 0.92, 0.86))
        _disc(ctx, sx + 14 * sc, sy - 6 * sc, 34 * sc, T["top"])
    else:
        rg = cairo.RadialGradient(sx, sy, 8 * sc, sx, sy, 0.42 * H)
        rg.add_color_stop_rgba(0, T["sun"][0], T["sun"][1], T["sun"][2], 0.85)
        rg.add_color_stop_rgba(1, T["sun"][0], T["sun"][1], T["sun"][2], 0.0)
        ctx.set_source(rg)
        ctx.rectangle(0, 0, W, H)
        ctx.fill()
        _disc(ctx, sx, sy, 34 * sc, T["sun"])
    cl, cd = _lit(WHITE, T), _lit((0.80, 0.83, 0.88), T)
    span = W + 400 * sc
    for fx, fy, k in _CLOUDS:
        cx = (fx * W + t * 12 * sc) % span - 200 * sc
        cy = fy * H
        rx = 90 * sc * k
        _ell(ctx, cx, cy + 6 * sc, rx, 22 * sc * k, cd, 0.9)
        _ell(ctx, cx, cy, rx, 24 * sc * k, cl, 0.95)
        _ell(ctx, cx - rx * 0.35, cy - 12 * sc * k, rx * 0.45, 20 * sc * k, cl, 0.95)


def _far(ctx, W, H, T, off, t, sc):
    P = PER["far"] * sc
    base_hill = _lit(_mix(HILL, T["bot"], 0.35), T)
    near_hill = _lit(_mix(HILL_NEAR, T["bot"], 0.25), T)
    wall = _lit(EARTH, T)
    ytop, yb = H * 0.545, H * 0.62
    right_lit = T["sun_x"] > 0.5
    for bx in _xs(0.0, off, P, W, 0):
        x1 = bx + 2000 * sc
        _fill(ctx, [(bx + x * sc, H * y) for x, y in _RIDGE] + [(x1, yb), (bx, yb)], base_hill, 1.5, sc)
        _fill(ctx, [(bx + x * sc, H * y) for x, y in _NEAR_HILL] + [(x1, yb), (bx, yb)], near_hill, 1.5, sc)
        # lũy đất: gradient sáng trên - tối dưới, mép sáng theo hướng mặt trời
        a0, a1 = max(bx, -10), min(x1, W + 10)
        g = cairo.LinearGradient(0, ytop, 0, yb)
        g.add_color_stop_rgb(0, *_sh(wall, 1.05))
        g.add_color_stop_rgb(1, *_sh(wall, 0.55))
        ctx.rectangle(a0, ytop, a1 - a0, yb - ytop)
        ctx.set_source(g)
        ctx.fill_preserve()
        ctx.set_line_width(1.5 * sc)
        _rgb(ctx, OUTLINE)
        ctx.stroke()
        _line(ctx, (a0, ytop + 3 * sc), (a1, ytop + 3 * sc), 5 * sc, _sh(wall, 1.2), 0.7)
        # vệt đất đắp (gộp một path)
        for x in range(60, 2000, 160):
            xx = bx + x * sc
            if -20 < xx < W + 20:
                ctx.move_to(xx, ytop + 14 * sc)
                ctx.line_to(xx + 60 * sc, ytop + 14 * sc)
                ctx.move_to(xx + 30 * sc, ytop + 28 * sc)
                ctx.line_to(xx + 100 * sc, ytop + 28 * sc)
        ctx.set_line_width(2 * sc)
        _rgb(ctx, _sh(wall, 0.5), 0.5)
        ctx.stroke()
        # răng lũy (một path)
        for x in range(0, 2001, 40):
            xx = bx + x * sc
            if -20 < xx < W + 20:
                ctx.rectangle(xx, ytop - 10 * sc, 14 * sc, 8 * sc)
        _rgb(ctx, _sh(wall, 1.1))
        ctx.fill_preserve()
        ctx.set_line_width(sc)
        _rgb(ctx, OUTLINE)
        ctx.stroke()
        # chông tre vót nhọn (một path)
        for x in range(0, 2001, 30):
            xx = bx + x * sc
            if -20 < xx < W + 20:
                ctx.move_to(xx, ytop)
                ctx.line_to(xx + 5 * sc, ytop - 18 * sc)
                ctx.line_to(xx + 10 * sc, ytop)
        _rgb(ctx, _lit(BAMBOO, T))
        ctx.fill_preserve()
        ctx.set_line_width(0.8 * sc)
        _rgb(ctx, OUTLINE)
        ctx.stroke()
        # nhà canh
        tx = bx + 900 * sc
        if -120 < tx < W + 120:
            for dx in (-26, 26):
                _line(ctx, (tx + dx * sc, ytop), (tx + dx * sc, ytop - 40 * sc), 4 * sc, _lit(_sh(WOOD, 0.8), T))
            _fill(ctx, [(tx - 34 * sc, ytop - 40 * sc), (tx + 34 * sc, ytop - 40 * sc),
                        (tx + 30 * sc, ytop - 46 * sc), (tx - 30 * sc, ytop - 46 * sc)], _lit(EARTH, T), 1.2, sc)
            _fill(ctx, [(tx - 46 * sc, ytop - 46 * sc), (tx + 46 * sc, ytop - 46 * sc), (tx, ytop - 80 * sc)],
                  _lit(ROOF, T), 1.5, sc)
            sd = 1 if right_lit else -1
            _fill(ctx, [(tx, ytop - 80 * sc), (tx + 46 * sd * sc, ytop - 46 * sc), (tx, ytop - 46 * sc)],
                  _sh(_lit(ROOF, T), 1.35), outline=False, alpha=0.8)
            _line(ctx, (tx, ytop - 80 * sc), (tx, ytop - 92 * sc), 2 * sc, _lit(KIT_GOLD, T))
        for wx in (300, 1500):
            if -80 < bx + wx * sc < W + 80:
                _flag(ctx, bx + wx * sc, ytop - 110 * sc, sc, t, wx * 0.01, T)
        # cụm tre xa
        for wx, hh in ((120, 80), (760, 95), (1500, 70)):
            sx0 = bx + wx * sc
            if not -60 < sx0 < W + 60:
                continue
            for k, dx in enumerate((-12, -4, 5, 13)):
                h = (hh + 8 * (k % 2)) * sc
                _line(ctx, (sx0 + dx * sc, yb), (sx0 + (dx + 3) * sc, yb - h), 4 * sc, _lit(_sh(BAMBOO, 0.8), T))
                for ly in (0.35, 0.6, 0.85):
                    yl = yb - h * ly
                    _fill(ctx, [(sx0 + (dx + 3) * sc, yl), (sx0 + (dx + 22) * sc, yl + 8 * sc),
                                (sx0 + (dx + 3) * sc, yl + 16 * sc)], _lit(LEAF, T), 0.8, sc)


def _soldier(ctx, x, y, sc, T, k):
    cloth = _lit(KIT_RED if k % 2 else KIT_NAVY, T)
    _fill(ctx, [(x - 4 * sc, y - 18 * sc), (x + 4 * sc, y - 18 * sc), (x + 5 * sc, y), (x - 5 * sc, y)],
          cloth, 1.0, sc)
    _disc(ctx, x, y - 22 * sc, 4.5 * sc, _lit(KIT_SKIN, T))
    _fill(ctx, [(x - 5 * sc, y - 24 * sc), (x + 5 * sc, y - 24 * sc), (x + 3 * sc, y - 30 * sc),
                (x - 3 * sc, y - 30 * sc)], _lit(KIT_GOLD, T), 0.8, sc)


def _mid(ctx, W, H, T, off, t, sc):
    P = PER["mid"] * sc
    y0, y1 = H * 0.62, H * 0.925
    wcol = _lit(_mix(T["water"], T["bot"], 0.35), T)
    wdeep = _lit(_sh(T["water"], 0.8), T)
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgb(0, *wcol)
    g.add_color_stop_rgb(1, *wdeep)
    ctx.set_source(g)
    ctx.rectangle(0, y0, W, y1 - y0)
    ctx.fill()
    # bóng lũy trên mặt nước
    _fill(ctx, [(0, y0), (W, y0), (W, y0 + 0.02 * H), (0, y0 + 0.02 * H)], (0.05, 0.04, 0.03), outline=False,
          alpha=0.25)
    light = _lit(WHITE, T)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for wx, yf, L in _RIP:
        for bx in _xs(wx * sc, off, P, W, 40 * sc):
            yy = H * yf + math.sin(t * 1.5 + wx) * 1.5 * sc
            ctx.move_to(bx, yy)
            ctx.line_to(bx + L * sc, yy)
    ctx.set_line_width(2 * sc)
    _rgb(ctx, light, 0.30)
    ctx.stroke()
    if not T["night"]:
        sx = T["sun_x"] * W
        for k in range(7):
            w = (60 - 7 * k) * sc
            ctx.move_to(sx - w, 0.64 * H + k * 0.025 * H)
            ctx.line_to(sx + w, 0.64 * H + k * 0.025 * H)
        ctx.set_line_width(2.5 * sc)
        _rgb(ctx, T["sun"], 0.38)
        ctx.stroke()
    # cọc chặn sông
    for wx in _RSTAKE:
        for bx in _xs(wx * sc, off, P, W, 30 * sc):
            by = H * 0.745
            _ell(ctx, bx, by, 12 * sc, 3 * sc, light, 0.30)
            _line(ctx, (bx, by), (bx, by - 0.04 * H), 6 * sc, OUTLINE)
            _line(ctx, (bx, by), (bx, by - 0.04 * H), 4 * sc, _lit(_sh(WOOD, 0.9), T))
            _line(ctx, (bx - 1 * sc, by - 0.002 * H), (bx - 1 * sc, by - 0.038 * H), 1.2 * sc, _lit(WOOD, T) and _sh(_lit(WOOD, T), 1.4), 0.7)
    sd = 1 if T["sun_x"] > 0.5 else -1
    for wx, big in ((520, 1.0), (1700, 1.0)):
        for bx in _xs(wx * sc, off, P, W, 180 * sc):
            yb = H * 0.72 + 2 * sc * math.sin(t * 1.3 + wx)
            L = 250 * sc
            _ell(ctx, bx + 10 * sc, yb + 8 * sc, L * 0.55, 8 * sc, OUTLINE, 0.40)
            hull = _lit(WOOD, T)
            _fill(ctx, [(bx - L / 2, yb - 40 * sc), (bx + L / 2, yb - 46 * sc),
                        (bx + L * 0.38, yb), (bx - L * 0.36, yb)], hull, 2.0, sc)
            _fill(ctx, [(bx - L * 0.43, yb - 18 * sc), (bx + L * 0.44, yb - 22 * sc),
                        (bx + L * 0.38, yb), (bx - L * 0.36, yb)], _sh(hull, 0.65), outline=False)
            _line(ctx, (bx - L / 2 + 4 * sc, yb - 40 * sc), (bx + L / 2 - 4 * sc, yb - 46 * sc),
                  5 * sc, _lit(KIT_GOLD, T))
            for i in range(4):
                _soldier(ctx, bx - L * 0.3 + i * L * 0.16, yb - 42 * sc, sc, T, i + int(wx))
            # mái che lợp tranh giữa thuyền
            cx = bx + L * 0.28
            _line(ctx, (cx - 20 * sc, yb - 44 * sc), (cx - 20 * sc, yb - 70 * sc), 3 * sc, _lit(WOOD, T))
            _line(ctx, (cx + 22 * sc, yb - 45 * sc), (cx + 22 * sc, yb - 70 * sc), 3 * sc, _lit(WOOD, T))
            _fill(ctx, [(cx - 30 * sc, yb - 68 * sc), (cx + 32 * sc, yb - 69 * sc), (cx + 20 * sc, yb - 82 * sc),
                        (cx - 18 * sc, yb - 82 * sc)], _lit((0.72, 0.60, 0.30), T), 1.2, sc)
            _fill(ctx, [(cx + sd * 6 * sc, yb - 82 * sc), (cx + 32 * sc * (1 if sd > 0 else -1), yb - 69 * sc),
                        (cx, yb - 69 * sc)], _sh(_lit((0.72, 0.60, 0.30), T), 1.2), outline=False, alpha=0.6)
            _flag(ctx, bx - L * 0.2, yb - 46 * sc - 60 * sc, sc, t, wx, T)


def _near(ctx, W, H, T, off, t, sc):
    P = PER["near"] * sc
    gr = cairo.LinearGradient(0, H * 0.90, 0, H)
    gr.add_color_stop_rgb(0, *_lit(_sh(EARTH, 1.1), T))
    gr.add_color_stop_rgb(1, *_lit(_sh(EARTH, 0.6), T))
    ctx.set_source(gr)
    ctx.move_to(0, H * 0.925)
    for i in range(0, 21):
        ctx.line_to(W * i / 20, H * (0.918 + 0.006 * math.sin(i * 1.3)))
    ctx.line_to(W, H)
    ctx.line_to(0, H)
    ctx.close_path()
    ctx.fill()
    ctx.set_source_rgba(OUTLINE[0], OUTLINE[1], OUTLINE[2], 0.8)
    ctx.set_line_width(2 * sc)
    ctx.move_to(0, H * 0.925)
    for i in range(0, 21):
        ctx.line_to(W * i / 20, H * (0.918 + 0.006 * math.sin(i * 1.3)))
    ctx.stroke()
    grass = _lit(LEAF, T)
    for gx in _GRASS:
        for bx in _xs(gx * sc, off, P, W, 20 * sc):
            ctx.move_to(bx - 6 * sc, H * 0.928)
            ctx.line_to(bx, H * 0.905)
            ctx.line_to(bx + 6 * sc, H * 0.928)
    _rgb(ctx, grass)
    ctx.fill_preserve()
    ctx.set_line_width(0.8 * sc)
    _rgb(ctx, OUTLINE)
    ctx.stroke()
    for cx, d in _CHONG:
        for bx in _xs(cx * sc, off, P, W, 30 * sc):
            tipx = bx + d * 14 * sc
            base = H * 0.995
            ctx.move_to(bx - 6 * sc, base)
            ctx.line_to(tipx, H * 0.925)
            ctx.line_to(bx + 6 * sc, base)
    _rgb(ctx, _lit(BAMBOO, T))
    ctx.fill_preserve()
    ctx.set_line_width(1.5 * sc)
    _rgb(ctx, OUTLINE)
    ctx.stroke()
    for cx in (150, 1050):
        for bx in _xs(cx * sc, off, P, W, 80 * sc):
            if not (bx < 0.2 * W or bx > 0.8 * W):
                continue
            _shadow(ctx, bx, H * 0.99, 70 * sc, 0.9 * H, T, sc)
            for k, dx in enumerate((-44, -16, 14, 42)):
                sx0 = bx + dx * sc
                lean = (dx * 0.3 + math.sin(t * 0.8 + k) * 3) * sc
                top = (sx0 + lean, -0.05 * H)
                _line(ctx, (sx0, H * 0.93), top, 16 * sc, OUTLINE)
                _line(ctx, (sx0, H * 0.93), top, 13 * sc, _lit(BAMBOO, T))
                _line(ctx, (sx0 + 3 * sc, H * 0.93), (top[0] + 3 * sc, top[1]), 4 * sc,
                      _sh(_lit(BAMBOO, T), 0.7), 0.8)
                for n in range(1, 9):
                    yy = H * 0.93 - n * H * 0.12
                    _line(ctx, (sx0 - 8 * sc, yy), (sx0 + 8 * sc, yy), 3 * sc, _sh(BAMBOO, 0.55), 0.9)
                for j in range(4):
                    ly = H * (0.04 + 0.10 * j)
                    lx = sx0 + lean * (1 - 0.1 * j)
                    _fill(ctx, [(lx, ly), (lx + 90 * sc, ly + 26 * sc), (lx + 6 * sc, ly + 38 * sc)],
                          _lit(LEAF, T), 1.2, sc)
                    _fill(ctx, [(lx, ly), (lx - 66 * sc, ly + 22 * sc), (lx + 4 * sc, ly + 32 * sc)],
                          _sh(_lit(LEAF, T), 0.75), 1.0, sc)


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    T = TOD.get(tod, TOD["morning"])
    sc = H / 1080.0
    if layer == "all":
        names = ["sky", "far", "mid", "near"]
    elif layer in PAR:
        names = [layer]
    else:
        names = []
    painters = {"far": _far, "mid": _mid, "near": _near}
    ctx.save()
    for n in names:
        if n == "sky":
            _sky(ctx, W, H, T, t, sc)
        else:
            off = cam_x * PPM * sc * PAR[n]
            painters[n](ctx, W, H, T, off, t, sc)
    ctx.restore()
