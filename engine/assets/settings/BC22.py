# -*- coding: utf-8 -*-
"""BC22 - Cửa sông Bạch Đằng, thủy chiến (preset river_estuary).
Bối cảnh 2D cắt giấy vẽ bằng cairo. Thiết kế theo khung 1080p, co giãn theo H.
Lớp near để trống vùng giữa 40–90% chiều cao cho nhân vật đứng."""
import math
import random
import cairo

META = {"id": "BC22", "ten": "Cửa sông Bạch Đằng – thủy chiến",
        "layers": ["sky", "far", "mid", "near"]}

TAU = math.tau
OUTLINE = (0.10, 0.07, 0.05)
PX_PER_M = 6.0
RATIO = {"sky": 0.01, "far": 0.05, "mid": 0.25, "near": 1.0}
PER = {"sky": 2400.0, "far": 1600.0, "mid": 1000.0, "near": 900.0}
CO_TRAN = (0.72, 0.11, 0.11)
GOLD = (1.0, 0.76, 0.18)
HZ = 0.44

_rng = random.Random(2213)
PEAKS = [(i * 1600 / 9 + _rng.uniform(-60, 60), _rng.uniform(170, 330),
          _rng.uniform(220, 400), _rng.random()) for i in range(9)]
CLUMPS = [(i * 1000 / 12 + _rng.uniform(-30, 30), _rng.uniform(0.8, 1.3),
           _rng.uniform(40, 70), _rng.random()) for i in range(12)]
STAKE_ROWS = [(0.68, 0.7), (0.78, 1.1)]
STAKES = [(i * 980 / 7 + _rng.uniform(-45, 45), _rng.uniform(-0.12, 0.12),
           _rng.random() < 0.22, _rng.uniform(0.75, 1.25)) for i in range(7)]
REEDS = [(_rng.uniform(0, 900), _rng.uniform(0.7, 1.3)) for _ in range(14)]
NEAR_STAKES = [(i * 900 / 5 + _rng.uniform(-80, 80), _rng.uniform(0.9, 1.3),
                _rng.uniform(-0.08, 0.08)) for i in range(5)]
CLOUDS = [(_rng.uniform(0, 2400), _rng.uniform(0.08, 0.30), _rng.uniform(0.7, 1.4))
          for _ in range(6)]
STARS = [(_rng.random(), _rng.uniform(0.02, 0.42), _rng.uniform(0.8, 1.9), _rng.random())
         for _ in range(60)]
HUTS = [(260, 1.0), (980, 0.8)]
HUT_PER = 1400.0

PAL = {
    "dawn": dict(top=(0.33, 0.40, 0.56), bot=(0.96, 0.66, 0.48), sun=(1.0, 0.72, 0.42),
                 sun_x=0.10, sun_y=0.36, glow=0.45, amb=0.78, tint=(0.45, 0.42, 0.60),
                 rock_lit=(0.80, 0.72, 0.66), rock_dark=(0.48, 0.46, 0.50),
                 forest=(0.20, 0.36, 0.24), forest_d=(0.12, 0.22, 0.16),
                 wa=(0.46, 0.56, 0.62), wb=(0.24, 0.34, 0.42), mud=(0.50, 0.40, 0.30),
                 shadow=0.30, sdk=1.5, night=False),
    "morning": dict(top=(0.42, 0.66, 0.88), bot=(0.86, 0.92, 0.92), sun=(1.0, 0.95, 0.80),
                    sun_x=0.25, sun_y=0.20, glow=0.35, amb=1.0, tint=(0.50, 0.55, 0.70),
                    rock_lit=(0.86, 0.84, 0.76), rock_dark=(0.52, 0.56, 0.54),
                    forest=(0.24, 0.48, 0.27), forest_d=(0.14, 0.30, 0.18),
                    wa=(0.38, 0.60, 0.66), wb=(0.18, 0.40, 0.48), mud=(0.58, 0.48, 0.34),
                    shadow=0.28, sdk=0.9, night=False),
    "noon": dict(top=(0.30, 0.58, 0.90), bot=(0.78, 0.90, 0.98), sun=(1.0, 1.0, 0.92),
                 sun_x=0.50, sun_y=0.08, glow=0.30, amb=1.0, tint=(0.50, 0.60, 0.75),
                 rock_lit=(0.92, 0.90, 0.82), rock_dark=(0.60, 0.62, 0.58),
                 forest=(0.22, 0.50, 0.26), forest_d=(0.12, 0.32, 0.16),
                 wa=(0.30, 0.56, 0.62), wb=(0.14, 0.36, 0.44), mud=(0.62, 0.52, 0.38),
                 shadow=0.25, sdk=0.35, night=False),
    "dusk": dict(top=(0.36, 0.26, 0.46), bot=(0.98, 0.50, 0.30), sun=(1.0, 0.55, 0.25),
                 sun_x=0.88, sun_y=0.36, glow=0.50, amb=0.70, tint=(0.45, 0.36, 0.60),
                 rock_lit=(0.85, 0.55, 0.42), rock_dark=(0.36, 0.30, 0.38),
                 forest=(0.18, 0.30, 0.22), forest_d=(0.10, 0.18, 0.14),
                 wa=(0.66, 0.42, 0.38), wb=(0.30, 0.26, 0.36), mud=(0.46, 0.32, 0.26),
                 shadow=0.32, sdk=1.5, night=False),
    "night": dict(top=(0.03, 0.04, 0.10), bot=(0.10, 0.13, 0.24), sun=(0.92, 0.94, 0.85),
                  sun_x=0.70, sun_y=0.18, glow=0.15, amb=0.30, tint=(0.15, 0.18, 0.35),
                  rock_lit=(0.30, 0.34, 0.42), rock_dark=(0.14, 0.16, 0.24),
                  forest=(0.10, 0.18, 0.16), forest_d=(0.05, 0.10, 0.09),
                  wa=(0.10, 0.14, 0.24), wb=(0.04, 0.06, 0.12), mud=(0.20, 0.18, 0.18),
                  shadow=0.0, sdk=1.0, night=True),
}


def _mix(a, b, f):
    return tuple(a[i] + (b[i] - a[i]) * f for i in range(3))


def _lit(c, pal):
    a, t = pal["amb"], pal["tint"]
    return tuple(c[i] * a + t[i] * (1 - a) for i in range(3))


def shade_c(c, f, pal):
    return _lit(tuple(v * f for v in c), pal)


def _src(ctx, col, a=1.0):
    ctx.set_source_rgba(col[0], col[1], col[2], a)


def _poly(ctx, pts, col, lw=0.0, a=1.0):
    ctx.new_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _src(ctx, col, a)
    if lw > 0:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _src(ctx, OUTLINE, a)
        ctx.stroke()
    else:
        ctx.fill()


def _circ(ctx, x, y, r, col, lw=0.0, a=1.0):
    ctx.new_path()
    ctx.arc(x, y, r, 0, TAU)
    _src(ctx, col, a)
    if lw > 0:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _src(ctx, OUTLINE, a)
        ctx.stroke()
    else:
        ctx.fill()


def _line(ctx, p, q, w, col, a=1.0):
    ctx.new_path()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(w)
    ctx.move_to(*p)
    ctx.line_to(*q)
    _src(ctx, col, a)
    ctx.stroke()


def _tiles(feats, P, ox, s, W, margin):
    base = -(ox % P)
    n = int((W + 2 * margin) // P) + 2
    for k in range(-2, n):
        for item in feats:
            sx = base + k * P + item[0] * s
            if -margin <= sx <= W + margin:
                yield sx, item


def _shadow(ctx, x, y, h, sdx, k, pal, w=4.0):
    """Bóng đổ phẳng, dài theo hướng nắng, kèm vệt tối tiếp đất."""
    if pal["shadow"] <= 0:
        return
    ex = x + sdx * h * k * 0.9
    ey = y + h * 0.05
    _poly(ctx, [(x - w * 0.6, y), (x + w * 0.6, y), (ex + w * 0.3, ey), (ex - w * 0.3, ey)],
          (0.05, 0.04, 0.03), a=pal["shadow"])


def _stake(ctx, x, y, h, w, lean, col, pal, sdx, flag=False):
    """Cọc nhọn có mặt sáng/tối theo hướng nắng."""
    top = (x + lean * h, y - h)
    _poly(ctx, [(x - w / 2, y), (x - w / 2, y - h * 0.85), top, (x + w / 2, y - h * 0.85), (x + w / 2, y)],
          _lit(col, pal), lw=1.2)
    xs = x + sdx * w / 2
    _poly(ctx, [(xs, y), (xs, y - h * 0.85), top, (x, y - h * 0.5)], shade_c(col, 0.6, pal), a=0.8)
    if flag:
        tx, ty = top
        _poly(ctx, [(tx, ty + 2), (tx + h * 0.34, ty + h * 0.10), (tx, ty + h * 0.20)], _lit(CO_TRAN, pal), lw=1.0)


def _cloud(ctx, x, y, sc, col, a):
    for dx, dy, r in ((-30, 4, 18), (-6, -6, 26), (20, -2, 20), (38, 6, 14)):
        _circ(ctx, x + dx * sc, y + dy * sc, r * sc, col, a=a)


def _hut(ctx, x, y, sc, pal, sdx):
    """Chòi canh sàn cao: cột chéo giằng, sàn, vách, mái lá, thang."""
    h = 190 * sc
    wood = _lit((0.36, 0.25, 0.16), pal)
    dark = shade_c((0.36, 0.25, 0.16), 0.6, pal)
    _shadow(ctx, x, y, h, sdx, pal["sdk"], pal, w=16 * sc)
    for dx in (-26, 26):
        _line(ctx, (x + dx * sc, y), (x + dx * sc * 0.9, y - h), 5 * sc, dark if dx * sdx > 0 else wood)
    _line(ctx, (x - 26 * sc, y - 5 * sc), (x + 24 * sc, y - h * 0.55), 2.5 * sc, dark)
    _line(ctx, (x + 26 * sc, y - 5 * sc), (x - 24 * sc, y - h * 0.55), 2.5 * sc, dark)
    _poly(ctx, [(x - 46 * sc, y - h), (x + 46 * sc, y - h), (x + 46 * sc, y - h - 7 * sc), (x - 46 * sc, y - h - 7 * sc)],
          wood, lw=1.5)
    _poly(ctx, [(x - 38 * sc, y - h - 7 * sc), (x + 38 * sc, y - h - 7 * sc), (x + 32 * sc, y - h - 50 * sc),
                (x - 32 * sc, y - h - 50 * sc)], wood, lw=1.5)
    _poly(ctx, [(x - 14 * sc, y - h - 10 * sc), (x + 14 * sc, y - h - 10 * sc), (x + 14 * sc, y - h - 38 * sc),
                (x - 14 * sc, y - h - 38 * sc)], (0.08, 0.06, 0.05), a=0.85)
    _poly(ctx, [(x - 56 * sc, y - h - 48 * sc), (x + 56 * sc, y - h - 48 * sc), (x + 6 * sc, y - h - 90 * sc),
                (x - 6 * sc, y - h - 90 * sc)], _lit((0.42, 0.50, 0.24), pal), lw=1.5)
    if pal["night"]:
        _circ(ctx, x, y - h - 24 * sc, 6 * sc, (1.0, 0.7, 0.3), a=0.9)


def _sky(ctx, W, H, t, ox, s, pal, tod):
    g = cairo.LinearGradient(0, 0, 0, H * HZ + 10)
    g.add_color_stop_rgb(0, *pal["top"])
    g.add_color_stop_rgb(1, *pal["bot"])
    ctx.rectangle(0, 0, W, H * HZ + 10)
    ctx.set_source(g)
    ctx.fill()
    if pal["night"]:
        for fx, fy, r, ph in STARS:
            a = 0.45 + 0.45 * math.sin(TAU * (t / 3.0 + ph))
            _circ(ctx, fx * W, fy * H, r * s, (0.95, 0.95, 1.0), a=max(0.1, a))
    sx, sy = pal["sun_x"] * W, pal["sun_y"] * H
    c = pal["sun"]
    rg = cairo.RadialGradient(sx, sy, 0, sx, sy, H * 0.38)
    rg.add_color_stop_rgba(0, c[0], c[1], c[2], pal["glow"])
    rg.add_color_stop_rgba(1, c[0], c[1], c[2], 0.0)
    ctx.rectangle(0, 0, W, H * HZ)
    ctx.set_source(rg)
    ctx.fill()
    _circ(ctx, sx, sy, 34 * s, c, a=0.95)
    base = -((ox - t * 8 * s) % (PER["sky"] * s))
    cc = _lit(_mix(pal["bot"], (1, 1, 1), 0.7 if not pal["night"] else 0.12), pal)
    for k in range(-1, 3):
        for wx, wy, sc in CLOUDS:
            x = base + k * PER["sky"] * s + wx * s
            if -200 <= x <= W + 200:
                _cloud(ctx, x, wy * H, sc * s, cc, 0.85)


def _far(ctx, W, H, t, ox, s, pal, tod):
    hz = HZ * H
    # dải núi xa mờ phía sau
    back = _mix(pal["rock_dark"], pal["bot"], 0.6)
    pts = [(0, hz)]
    for i in range(0, int(W) + 120, 120):
        pts.append((i, hz - (70 + 40 * math.sin((i + ox * 0.5) / 210.0)) * s))
    pts.append((W + 120, hz))
    _poly(ctx, pts, _lit(back, pal), a=0.7)
    lit_left = pal["sun_x"] < 0.5
    for sx, (_, h, w, k) in _tiles(PEAKS, PER["far"] * s, ox, s, W, 400 * s):
        ww, hh = w * s, h * s
        apex = (sx + (k - 0.5) * ww * 0.25, hz - hh)
        left, right, mid = (sx - ww / 2, hz), (sx + ww / 2, hz), (sx, hz)
        _poly(ctx, [left, apex, right], _lit(pal["rock_dark"], pal), lw=1.4)
        _poly(ctx, [left, apex, mid] if lit_left else [mid, apex, right], _lit(pal["rock_lit"], pal))
        _line(ctx, (apex[0] + ww * 0.05, apex[1] + hh * 0.35), (apex[0] - ww * 0.04, apex[1] + hh * 0.6),
              1.0, _lit(pal["rock_dark"], pal), a=0.8)
    haze = cairo.LinearGradient(0, hz - H * 0.10, 0, hz)
    haze.add_color_stop_rgba(0, *pal["bot"], 0.0)
    haze.add_color_stop_rgba(1, *pal["bot"], 0.6)
    ctx.rectangle(0, hz - H * 0.10, W, H * 0.10)
    ctx.set_source(haze)
    ctx.fill()


def _mid(ctx, W, H, t, ox, s, pal, tod):
    hz = HZ * H
    sh_y = hz + 0.05 * H
    tide = 0.5 + 0.5 * math.sin(TAU * t / 48.0)
    y_edge = H * (0.60 - 0.05 * tide)
    sdx = 1 if pal["sun_x"] < 0.5 else -1
    for sx, (_, hh, sc, k) in _tiles(CLUMPS, PER["mid"] * s, ox, s, W, 120 * s):
        r = sc * s * hh
        cy = sh_y - 0.02 * H
        base_c = pal["forest"] if k > 0.3 else pal["forest_d"]
        for dx, dy, rr in ((-0.6, 0.3, 0.8), (0.0, -0.2, 1.0), (0.6, 0.3, 0.8)):
            _circ(ctx, sx + dx * r * 1.4, cy + dy * r, r * rr, _lit(base_c, pal), lw=1.2)
            _circ(ctx, sx + dx * r * 1.4 + sdx * r * rr * 0.3, cy + dy * r - r * rr * 0.3, r * rr * 0.45,
                  _lit(_mix(base_c, (1, 1, 0.8), 0.25), pal), a=0.8)
    for sx, (_, sc) in _tiles(HUTS, HUT_PER * s, ox, s, W, 200 * s):
        _hut(ctx, sx, sh_y + 0.02 * H, sc * s, pal, sdx)
    # bãi bùn có bờ nước tối và vệt sáng
    mud = _lit(pal["mud"], pal)
    mg = cairo.LinearGradient(0, sh_y, 0, y_edge + 6)
    mg.add_color_stop_rgb(0, *_lit(_mix(pal["mud"], pal["forest_d"], 0.35), pal))
    mg.add_color_stop_rgb(1, *mud)
    ctx.rectangle(0, sh_y, W, y_edge + 6 - sh_y)
    ctx.set_source(mg)
    ctx.fill()
    ctx.new_path()
    for i in range(0, int(W) + 90, 90):
        yy = sh_y + (y_edge - sh_y) * (0.3 + 0.5 * ((i // 90 * 37) % 10) / 10)
        ctx.move_to(i, yy)
        ctx.line_to(i + 34 * s, yy + 2)
    ctx.set_line_width(2 * s)
    _src(ctx, shade_c(pal["mud"], 0.7, pal), 0.6)
    ctx.stroke()
    _line(ctx, (0, y_edge + 5), (W, y_edge + 5), 3, shade_c(pal["mud"], 0.45, pal), a=0.8)
    # mặt sông
    y_bot = H * 0.92
    g = cairo.LinearGradient(0, y_edge, 0, y_bot)
    g.add_color_stop_rgb(0, *_lit(pal["wa"], pal))
    g.add_color_stop_rgb(1, *_lit(pal["wb"], pal))
    ctx.rectangle(0, y_edge, W, y_bot - y_edge)
    ctx.set_source(g)
    ctx.fill()
    # vệt phản chiếu mặt trời / trăng
    sx0 = pal["sun_x"] * W
    c = pal["sun"]
    for i in range(7):
        yy = y_edge + (y_bot - y_edge) * (i / 7.0) ** 1.2
        ww = (30 + i * 16) * s * (1 + 0.2 * math.sin(t * 2 + i))
        _poly(ctx, [(sx0 - ww, yy), (sx0 + ww, yy), (sx0 + ww * 0.8, yy + 4 * s), (sx0 - ww * 0.8, yy + 4 * s)],
              c, a=0.18 * (1 if pal["glow"] > 0.2 else 0.5))
    # sóng: mỗi hàng một đường gộp
    rows = 8
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for r in range(rows):
        f = (r / rows) ** 1.3
        y = y_edge + (y_bot - y_edge) * f + 8
        sp = 80 * s * (1 + r * 0.3)
        x = -sp + (t * 30 * s * (1 + r * 0.08)) % sp
        ctx.new_path()
        while x < W + sp:
            ctx.move_to(x, y)
            ctx.line_to(x + sp * 0.4, y)
            x += sp
        ctx.set_line_width(1.2 + f * 2.5)
        _src(ctx, _lit((0.9, 0.95, 1.0), pal), 0.25 + 0.2 * (1 - f))
        ctx.stroke()
    # hàng cọc Bạch Đằng, theo phối cảnh
    for yf, sz in STAKE_ROWS:
        y = yf * H
        for sx, (_, lean, flag, v) in _tiles(STAKES, PER["mid"] * s * 0.98, ox + yf * 140 * s, s, W, 60 * s):
            h = 80 * s * sz * v
            _shadow(ctx, sx, y, h, sdx, pal["sdk"], pal, w=8 * s * sz)
            _stake(ctx, sx, y, h, 11 * s * sz, lean, (0.32, 0.22, 0.13), pal, sdx, flag=flag)
    # sương nhẹ trên mặt nước xa
    mist = cairo.LinearGradient(0, y_edge, 0, y_edge + H * 0.07)
    mist.add_color_stop_rgba(0, *pal["bot"], 0.35)
    mist.add_color_stop_rgba(1, *pal["bot"], 0.0)
    ctx.rectangle(0, y_edge, W, H * 0.07)
    ctx.set_source(mist)
    ctx.fill()


def _near(ctx, W, H, t, ox, s, pal, tod):
    sdx = 1 if pal["sun_x"] < 0.5 else -1
    wave = [(x, H * 0.92 + 6 * math.sin(x / 90.0 * 1.3)) for x in range(0, int(W) + 81, 80)]
    _poly(ctx, wave + [(W, H), (0, H)], _lit(_mix(pal["mud"], (0, 0, 0), 0.2), pal), lw=2.0)
    for sx, (_, sc) in _tiles(REEDS, PER["near"] * s, ox, s, W, 40 * s):
        if 0.18 * W < sx < 0.82 * W:
            continue
        base_y = H * 0.94
        for j in range(4):
            x0 = sx + j * 6 * s
            tip = (x0 + math.sin(t * 1.2 + j) * 4 * s + (j - 1.5) * 5 * s, base_y - 110 * s * sc * (0.7 + 0.1 * j))
            _line(ctx, (x0, base_y), tip, 3 * s, _lit((0.30, 0.45, 0.22), pal))
    for sx, (_, sc, lean) in _tiles(NEAR_STAKES, PER["near"] * s, ox, s, W, 80 * s):
        if 0.16 * W < sx < 0.84 * W:
            continue
        h = 320 * s * sc
        base_y = H * 0.97
        _shadow(ctx, sx, base_y, h, sdx, pal["sdk"], pal, w=30 * s)
        _stake(ctx, sx, base_y, h, 26 * s, lean, (0.28, 0.19, 0.11), pal, sdx, flag=(sx < 0.16 * W))
    # tán đước rủ từ hai mép trên, kèm cành
    for side in (-1, 1):
        x0 = 0 if side < 0 else W
        _line(ctx, (x0 + side * 10 * s, 0), (x0 - side * 150 * s, 120 * s), 10 * s, _lit((0.25, 0.17, 0.10), pal))
        for i in range(3):
            cx = x0 - side * (10 + i * 55) * s
            cy = (20 + i * 22) * s
            _circ(ctx, cx, cy, (62 - i * 8) * s, _lit(pal["forest_d"], pal), lw=2.0)
            _circ(ctx, cx - side * 10 * s, cy + 12 * s, (38 - i * 5) * s, _lit(pal["forest"], pal), lw=1.5)
            _circ(ctx, cx + sdx * 14 * s, cy - 12 * s, (18 - i * 2) * s,
                  _lit(_mix(pal["forest"], (1, 1, 0.8), 0.3), pal), a=0.7)


FN = {"sky": _sky, "far": _far, "mid": _mid, "near": _near}


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC22. cam_x (m) -> lệch px theo tỉ lệ từng lớp."""
    pal = PAL.get(tod, PAL["morning"])
    s = H / 1080.0
    names = ["sky", "far", "mid", "near"] if layer == "all" else [layer]
    ctx.save()
    try:
        for name in names:
            fn = FN.get(name)
            if fn is None:
                continue
            ox = cam_x * PX_PER_M * RATIO[name] * s
            fn(ctx, W, H, t, ox, s, pal, tod)
    finally:
        ctx.restore()
