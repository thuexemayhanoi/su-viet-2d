# -*- coding: utf-8 -*-
"""BC17 - Thành Vạn An (preset fortress), phim P08.
Thành đất có cổng lầu mái cong kiểu Trần (đầu đao), cờ đỏ viền vàng (kit K15),
núi Đụn ở xa. Vẽ bằng pycairo, deterministic, không đọc file, không mạng."""
import math
import random
import cairo
from engine.rig import _poly, _seg, _circle, OUTLINE, hex2rgb, shade, mix

META = {"id": "BC17", "ten": "Thành Vạn An", "layers": ["sky", "far", "mid", "near"]}

PX_PER_M = 12.0
PARALLAX = {"far": 0.05, "mid": 0.25, "near": 1.0}
GATE_X = 0.5
WALL_TOP = 0.50
GROUND_Y = 0.74
NEAR_Y = 0.92

RED = hex2rgb("#B71C1C")
GOLD = hex2rgb("#FFC107")
WOOD = hex2rgb("#5D4037")
EARTH = (0.66, 0.53, 0.38)
GRASS = (0.42, 0.56, 0.30)
STONE = (0.55, 0.53, 0.50)
LIGHT_FACE = (0.84, 0.76, 0.62)

TOD = {
    "dawn": dict(top=(0.42, 0.46, 0.68), bot=(0.98, 0.72, 0.55), sun=(1.0, 0.70, 0.45),
                 sun_pos=(0.12, 0.60), amb=0.78, night=0.0, far=(0.52, 0.50, 0.64)),
    "morning": dict(top=(0.45, 0.70, 0.92), bot=(0.88, 0.93, 0.97), sun=(1.0, 0.96, 0.82),
                    sun_pos=(0.18, 0.22), amb=1.0, night=0.0, far=(0.40, 0.52, 0.62)),
    "noon": dict(top=(0.34, 0.60, 0.92), bot=(0.80, 0.90, 0.98), sun=(1.0, 1.0, 0.92),
                 sun_pos=(0.50, 0.05), amb=1.05, night=0.0, far=(0.40, 0.54, 0.62)),
    "dusk": dict(top=(0.30, 0.27, 0.50), bot=(0.96, 0.55, 0.32), sun=(1.0, 0.62, 0.30),
                 sun_pos=(0.88, 0.60), amb=0.72, night=0.0, far=(0.44, 0.36, 0.48)),
    "night": dict(top=(0.03, 0.04, 0.12), bot=(0.10, 0.14, 0.28), sun=(0.75, 0.80, 0.95),
                  sun_pos=(0.80, 0.18), amb=0.32, night=1.0, far=(0.16, 0.20, 0.30)),
}


def _P(tod):
    return TOD.get(tod, TOD["morning"])


def _lit(rgb, p):
    c = tuple(min(1.0, v * p["amb"]) for v in rgb)
    if p["night"]:
        c = mix(c, (0.12, 0.15, 0.30), 0.55)
    return c


def _light(p, W, H):
    fx, fy = p["sun_pos"]
    lf = 0.25 + 1.6 * abs(fy - 0.05)
    kx = (0.5 - fx) * 1.6 * lf
    return fx * W, fy * H, kx


def _cast(ctx, pts, gy, kx, depth, p):
    a = 0.14 if p["night"] else 0.36
    d = kx * depth
    x0, x1 = pts
    ctx.move_to(x0, gy)
    ctx.line_to(x1, gy)
    ctx.line_to(x1 + d, gy + 10)
    ctx.line_to(x0 + d, gy + 10)
    ctx.close_path()
    ctx.set_source_rgba(0.10, 0.07, 0.10, a)
    ctx.fill()


def _bezier(p0, p1, p2, p3, n=6):
    out = []
    for i in range(n + 1):
        t = i / n
        mt = 1 - t
        out.append((mt**3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t**3 * p3[0],
                    mt**3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t**3 * p3[1]))
    return out


# ---------------------------------------------------------------- bầu trời
def _sky(ctx, W, H, t, p):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0.0, *p["top"])
    g.add_color_stop_rgb(1.0, *p["bot"])
    ctx.set_source(g)
    ctx.paint()
    sx, sy, _ = _light(p, W, H)
    u = H / 540.0
    if p["night"] > 0.5:
        rng = random.Random(5)
        for _ in range(30):
            x, y = rng.random() * W, rng.random() * H * 0.6
            _circle(ctx, x, y, 0.8 + rng.random() * 1.0, (0.95, 0.95, 1.0), outline=False)
        _circle(ctx, sx, sy, 22 * u, (0.92, 0.94, 1.0), outline=False)
        _circle(ctx, sx + 7 * u, sy - 4 * u, 18 * u, p["top"], outline=False)
        return
    R = 0.26 * W
    glow = cairo.RadialGradient(sx, sy, 4, sx, sy, R)
    glow.add_color_stop_rgba(0, *p["sun"], 0.5)
    glow.add_color_stop_rgba(1, *p["sun"], 0.0)
    ctx.arc(sx, sy, R, 0, math.tau)
    ctx.set_source(glow)
    ctx.fill()
    _circle(ctx, sx, sy, 26 * u + 6, p["sun"], outline=False)
    rng = random.Random(21)
    body = _lit(mix((1, 1, 1), p["bot"], 0.18), p)
    under = _lit(mix((0.7, 0.75, 0.85), p["top"], 0.4), p)
    for i in range(4):
        base_x, cy = rng.random() * 1.4 * W, H * (0.07 + 0.14 * rng.random())
        cx = (base_x + t * (8 + 6 * i)) % (1.4 * W) - 0.2 * W
        s = (34 + 26 * rng.random()) * u
        for col, oy in ((under, 5 * u), (body, 0)):
            for j in range(4):
                ctx.new_sub_path()
                ctx.arc(cx + j * s * 0.55, cy + oy - (j % 2) * s * 0.22, s * (0.55 + 0.1 * (j % 3)), 0, math.tau)
            ctx.rectangle(cx - s * 0.2, cy + oy, s * 1.9, s * 0.4)
            ctx.set_source_rgb(*col)
            ctx.fill()


# ---------------------------------------------------------------- núi Đụn (xa)
def _mountains(ctx, W, H, p, dx):
    base_y = H * GROUND_Y - 40
    amp = H * 0.34
    pts = [(-0.2 * W, H)]
    x = -0.2 * W
    while x <= 1.2 * W:
        h = amp * (0.55 * abs(math.sin(x * 0.0061 + 1.3)) + 0.30 * abs(math.sin(x * 0.0173))
                   + 0.15 * abs(math.sin(x * 0.041)))
        pts.append((x + dx, base_y - h))
        x += 30
    pts.append((1.2 * W + dx, H))
    _poly(ctx, pts, _lit(mix(p["far"], p["bot"], 0.15), p), lw=1.8)


# ---------------------------------------------------------------- cây
def _tree(ctx, x, gy, s, kind, p, seed, kx):
    trunk = _lit((0.30, 0.20, 0.12), p)
    _cast(ctx, (x - 24 * s, x + 24 * s), gy, kx, 40 * s, p)
    if kind == "pine":
        _seg(ctx, (x, gy), (x, gy - 30 * s), 5 * s, trunk)
        green = _lit((0.20, 0.36, 0.24), p)
        dark = _lit((0.13, 0.26, 0.17), p)
        for k in range(4):
            yb = gy - (18 + k * 20) * s
            w = (38 - k * 8) * s
            _poly(ctx, [(x - w, yb), (x + w, yb), (x, yb - 34 * s)], green, lw=1.8)
            sd = 1 if kx > 0 else -1
            _poly(ctx, [(x, yb - 34 * s), (x + sd * w, yb), (x, yb)], dark, outline=False)
    else:
        _seg(ctx, (x, gy), (x, gy - 36 * s), 6 * s, trunk)
        leaf = _lit((0.34 + 0.05 * (seed % 3), 0.55, 0.30), p)
        cy = gy - 56 * s
        for dx, dy, r in ((0, 0, 30), (-18, 8, 22), (20, 6, 24), (4, -16, 22)):
            _circle(ctx, x + dx * s, cy + dy * s, r * s, leaf, lw=1.8)
        _circle(ctx, x + (6 if kx < 0 else -6) * s, cy + 14 * s, 14 * s, _lit((0.22, 0.40, 0.22), p), outline=False)
        _circle(ctx, x - 6 * s, cy - 10 * s, 9 * s, _lit((0.50, 0.70, 0.40), p), outline=False)


def _trees_far(ctx, W, H, p, dx, u, kx):
    gy = H * WALL_TOP + 8 * u
    for i in range(0, 7):
        x = i * W * 0.17 + (i * 37 % 19) * u * 2 + dx
        if x < -80 or x > W + 80 or abs(x - (GATE_X * W + dx)) < 150 * u:
            continue
        _tree(ctx, x, gy, (1.2 + 0.2 * ((i * 7) % 3)) * u * 1.5,
              "pine" if i % 3 else "round", p, i, kx)


# ---------------------------------------------------------------- thành đất
def _wall(ctx, W, H, p, dx, u):
    x0, x1 = -0.2 * W + dx, 1.2 * W + dx
    gy, yt = H * GROUND_Y, H * WALL_TOP
    top = [(x0 + k * 40, yt + 3 * u * math.sin((x0 + k * 40) * 0.01)) for k in range(int((x1 - x0) / 40) + 1)]
    _poly(ctx, [(x0, gy)] + top + [(x1, gy)], _lit(EARTH, p), lw=2.4)
    rows = 5
    rh = (gy - yt) / rows
    ctx.new_path()
    for r in range(1, rows):
        yy = yt + r * rh
        ctx.move_to(x0 + 10, yy); ctx.line_to(x1 - 10, yy)
    ctx.set_line_width(2 * u); ctx.set_source_rgb(*_lit(shade(EARTH, 0.72), p)); ctx.stroke()
    ctx.new_path()
    for r in range(0, rows):
        yy = yt + r * rh
        xx = x0 + (0 if r % 2 else 28 * u)
        while xx < x1:
            ctx.move_to(xx, yy); ctx.line_to(xx, yy + rh)
            xx += 56 * u
    ctx.set_line_width(1.5 * u); ctx.set_source_rgb(*_lit(shade(EARTH, 0.8), p)); ctx.stroke()
    # khối: sáng ở đỉnh, tối dần xuống chân (ambient occlusion)
    g = cairo.LinearGradient(0, yt, 0, gy)
    g.add_color_stop_rgba(0, 1, 1, 0.9, 0.0 if p["night"] else 0.14)
    g.add_color_stop_rgba(0.6, 0, 0, 0, 0.0)
    g.add_color_stop_rgba(1, 0.08, 0.05, 0.08, 0.38)
    ctx.rectangle(x0, yt, x1 - x0, gy - yt)
    ctx.set_source(g); ctx.fill()
    _seg(ctx, (x0, yt + 3 * u), (x1, yt + 3 * u), 4 * u, _lit(mix(EARTH, (1, 1, 0.9), 0.35), p), outline=False)
    # châu mai: gộp một đường path
    xx = x0 + 6
    ctx.new_path()
    while xx < x1:
        ctx.rectangle(xx, yt - 14 * u, 14 * u, 18 * u)
        xx += 28 * u
    ctx.set_source_rgb(*_lit(EARTH, p)); ctx.fill_preserve()
    ctx.set_line_width(1.5); ctx.set_source_rgb(*OUTLINE); ctx.stroke()


def _roof(ctx, cx, y, wid, hgt, u, p, kx):
    col = _lit(RED, p)
    xl, xr = cx - wid / 2 - 14 * u, cx + wid / 2 + 14 * u
    left = _bezier((xl, y - 10 * u), (cx - wid * 0.42, y - 2 * u), (cx - wid * 0.36, y - hgt), (cx - wid * 0.22, y - hgt))
    right = _bezier((cx + wid * 0.22, y - hgt), (cx + wid * 0.36, y - hgt), (cx + wid * 0.42, y - 2 * u), (xr, y - 10 * u))
    pts = left + right + [(cx + wid / 2, y), (cx - wid / 2, y)]
    _poly(ctx, pts, col, lw=2.2)
    # nửa mái phía tối
    ctx.save()
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path(); ctx.clip()
    if kx > 0:
        ctx.rectangle(cx, y - hgt - 4, wid, hgt + 8)
    else:
        ctx.rectangle(cx - wid, y - hgt - 4, wid, hgt + 8)
    ctx.set_source_rgba(0.1, 0.0, 0.05, 0.26)
    ctx.fill()
    ctx.restore()
    gold = _lit(GOLD, p)
    _seg(ctx, (cx - wid * 0.22, y - hgt), (cx + wid * 0.22, y - hgt), 3 * u, gold, outline=False)
    _seg(ctx, (xl, y - 10 * u), (cx - wid * 0.30, y - hgt + 4 * u), 2 * u, gold, outline=False)
    _seg(ctx, (xr, y - 10 * u), (cx + wid * 0.30, y - hgt + 4 * u), 2 * u, gold, outline=False)
    _circle(ctx, xl, y - 12 * u, 3 * u, gold, lw=1)
    _circle(ctx, xr, y - 12 * u, 3 * u, gold, lw=1)
    _seg(ctx, (cx - wid / 2, y - 1 * u), (cx + wid / 2, y - 1 * u), 4 * u, _lit(shade(RED, 0.6), p), outline=False)


def _gate(ctx, cx, ybase, u, p, kx):
    wood = _lit(WOOD, p)
    bw, bh = 170 * u, 100 * u
    lit_left = kx > 0
    lit = _lit(LIGHT_FACE, p)
    shd = _lit(shade(LIGHT_FACE, 0.68), p)
    _poly(ctx, [(cx - bw / 2, ybase), (cx - bw / 2, ybase - bh), (cx + bw / 2, ybase - bh), (cx + bw / 2, ybase)],
          lit, lw=2)
    sx0, sx1 = (cx + bw / 2 - 48 * u, cx + bw / 2) if lit_left else (cx - bw / 2, cx - bw / 2 + 48 * u)
    _poly(ctx, [(sx0, ybase), (sx0, ybase - bh), (sx1, ybase - bh), (sx1, ybase)], shd, outline=False)
    # cửa vòm có cánh gỗ, đinh vàng
    r = 32 * u
    ctx.new_path(); ctx.move_to(cx - r, ybase); ctx.arc(cx, ybase - 4 * u, r, math.pi, 2 * math.pi); ctx.line_to(cx + r, ybase); ctx.close_path()
    ctx.set_source_rgb(0.10, 0.06, 0.05); ctx.fill()
    ctx.new_path(); ctx.move_to(cx - r + 5 * u, ybase); ctx.arc(cx, ybase - 4 * u, r - 5 * u, math.pi, 2 * math.pi); ctx.line_to(cx + r - 5 * u, ybase); ctx.close_path()
    ctx.set_source_rgb(*_lit(shade(WOOD, 0.9), p)); ctx.fill_preserve()
    ctx.set_line_width(1.5); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    _seg(ctx, (cx, ybase - r), (cx, ybase), 2 * u, OUTLINE, outline=False)
    for sx in (-14, -7, 7, 14):
        for yy in (8, 22):
            _circle(ctx, cx + sx * u, ybase - yy * u, 1.5 * u, _lit(GOLD, p), outline=False)
    # sàn lầu 1
    _poly(ctx, [(cx - 98 * u, ybase - bh), (cx + 98 * u, ybase - bh), (cx + 86 * u, ybase - bh - 20 * u),
                (cx - 86 * u, ybase - bh - 20 * u)], wood, lw=1.8)
    for dxx in (-60, -20, 20, 60):
        _seg(ctx, (cx + dxx * u, ybase - bh), (cx + dxx * u, ybase - bh - 18 * u), 3 * u, _lit(shade(WOOD, 1.35), p), outline=False)
    y1 = ybase - bh - 20 * u
    _roof(ctx, cx, y1, 200 * u, 40 * u, u, p, kx)
    # tầng 2
    y2 = y1 - 40 * u
    _poly(ctx, [(cx - 70 * u, y1 - 4 * u), (cx + 70 * u, y1 - 4 * u), (cx + 64 * u, y2 - 16 * u),
                (cx - 64 * u, y2 - 16 * u)], _lit((0.62, 0.45, 0.30), p), lw=1.8)
    for dxx in (-36, 0, 36):
        _poly(ctx, [(cx + dxx * u - 9 * u, y1 - 10 * u), (cx + dxx * u + 9 * u, y1 - 10 * u),
                    (cx + dxx * u + 9 * u, y2 - 8 * u), (cx + dxx * u - 9 * u, y2 - 8 * u)], (0.14, 0.09, 0.06), outline=False)
    _roof(ctx, cx, y2 - 16 * u, 150 * u, 34 * u, u, p, kx)


def _flag(ctx, x, ybase, h, u, t, p, d):
    top = (x, ybase - h)
    _seg(ctx, (x, ybase), top, 3.5 * u, _lit(WOOD, p))
    _circle(ctx, x, top[1] - 2 * u, 3 * u, _lit(GOLD, p), lw=1)
    w = math.sin(t * 3.0 + x * 0.02) * 6 * u
    fl = [(x, top[1] + 2 * u), (x + d * 52 * u, top[1] + 6 * u + w), (x + d * 56 * u, top[1] + 56 * u - w),
          (x, top[1] + 54 * u)]
    _poly(ctx, fl, _lit(RED, p), lw=1.5)
    _seg(ctx, fl[0], fl[1], 2.5 * u, _lit(GOLD, p), outline=False)
    _seg(ctx, fl[3], fl[2], 2.5 * u, _lit(GOLD, p), outline=False)


def _watch(ctx, cx, ytop, u, p):
    _poly(ctx, [(cx - 34 * u, ytop), (cx + 34 * u, ytop), (cx + 30 * u, ytop - 60 * u), (cx - 30 * u, ytop - 60 * u)],
          _lit((0.78, 0.70, 0.58), p), lw=1.8)
    _poly(ctx, [(cx - 46 * u, ytop - 60 * u), (cx + 46 * u, ytop - 60 * u), (cx, ytop - 88 * u)],
          _lit(WOOD, p), lw=1.8)
    _poly(ctx, [(cx - 16 * u, ytop - 34 * u), (cx + 16 * u, ytop - 34 * u), (cx + 16 * u, ytop - 48 * u),
                (cx - 16 * u, ytop - 48 * u)], (0.12, 0.08, 0.06), outline=False)


# ---------------------------------------------------------------- đạo cụ chiến trận
def _props(ctx, cx, gy, u, p, kx):
    wood = _lit(WOOD, p)
    for dx in (-200, -170, -140, 140, 170, 200):
        x = cx + dx * u
        _cast(ctx, (x - 11 * u, x + 11 * u), gy + 6 * u, kx, 36 * u, p)
        _poly(ctx, [(x - 11 * u, gy + 4 * u), (x + 11 * u, gy + 4 * u), (x, gy - 40 * u)], wood, lw=1.6)
        s = 1 if kx > 0 else -1
        _poly(ctx, [(x, gy - 40 * u), (x + s * 11 * u, gy + 4 * u), (x, gy + 4 * u)], _lit(shade(WOOD, 0.7), p), outline=False)
    for dx, r in ((-250, 17), (250, 17), (-275, 13)):
        x = cx + dx * u
        _cast(ctx, (x - r * u, x + r * u), gy + 18 * u, kx, 26 * u, p)
        _poly(ctx, [(x - r * u, gy + 18 * u), (x - r * u, gy - 4 * u), (x + r * u, gy - 4 * u), (x + r * u, gy + 18 * u)],
              _lit(shade(WOOD, 1.2), p), lw=1.6)
        _seg(ctx, (x - r * u, gy + 4 * u), (x + r * u, gy + 4 * u), 2 * u, _lit(GOLD, p), outline=False)
        _seg(ctx, (x, gy - 4 * u), (x, gy + 18 * u), 2 * u, _lit(GOLD, p), outline=False)


def _mid_ground(ctx, W, H, p, dx, u):
    gy = H * GROUND_Y
    g = cairo.LinearGradient(0, gy, 0, H)
    g.add_color_stop_rgb(0, *_lit(GRASS, p))
    g.add_color_stop_rgb(1, *_lit(shade(GRASS, 0.75), p))
    ctx.rectangle(-0.2 * W, gy, 1.4 * W, H - gy)
    ctx.set_source(g)
    ctx.fill()
    rng = random.Random(33)
    ctx.new_path()
    for _ in range(26):
        x, y = rng.random() * W * 1.2 - 0.1 * W, gy + rng.random() * (H - gy)
        s = 0.5 + rng.random() * 0.8
        ctx.move_to(x + dx, y); ctx.line_to(x + dx - 3 * s * u, y - 8 * s * u)
    ctx.set_line_width(1.5 * u); ctx.set_source_rgb(*_lit((0.30, 0.46, 0.22), p)); ctx.stroke()


def _mid(ctx, W, H, t, p, dx, u, kx):
    gy = H * GROUND_Y
    yt = H * WALL_TOP
    cx = GATE_X * W + dx
    _mid_ground(ctx, W, H, p, dx, u)
    _trees_far(ctx, W, H, p, dx, u, kx)
    _wall(ctx, W, H, p, dx, u)
    _cast(ctx, (-0.2 * W + dx, 1.2 * W + dx), gy, kx, 30 * u, p)
    for off in (-0.34, 0.34):
        _watch(ctx, cx + off * W, yt + 6 * u, u, p)
    _cast(ctx, (cx - 85 * u, cx + 85 * u), yt + 22 * u, kx, 190 * u, p)
    _gate(ctx, cx, yt + 22 * u, u, p, kx)
    _props(ctx, cx, yt + 24 * u + 60 * u, u, p, kx)
    _flag(ctx, cx - 150 * u, yt + 20 * u, 150 * u, u, t, p, -1)
    _flag(ctx, cx + 150 * u, yt + 20 * u, 150 * u, u, t + 1.3, p, 1)


# ---------------------------------------------------------------- tiền cảnh
def _near(ctx, W, H, t, p, dx, u, kx):
    rng = random.Random(77)
    y0 = H * NEAR_Y
    for _ in range(12):
        x = rng.random() * W
        y = y0 + rng.random() * (H - y0)
        r = (6 + rng.random() * 8) * u
        _circle(ctx, x + dx, y, r, _lit(STONE, p), lw=1.4)
        _circle(ctx, x + dx - r * 0.3, y - r * 0.3, r * 0.4, _lit((0.68, 0.66, 0.62), p), outline=False)
    ctx.new_path()
    for _ in range(16):
        x = rng.random() * W
        y = y0 - rng.random() * 8 * u
        ctx.move_to(x + dx, y); ctx.line_to(x + dx - 4 * u, y - 12 * u)
    ctx.set_line_width(2 * u); ctx.set_source_rgb(*_lit(GRASS, p)); ctx.stroke()
    for side, xs in ((0, 0.0), (1, 1.0)):
        for k in range(3):
            bx = (xs * W + (k - 1) * 40 * u * (1 if side else -1)) + dx
            by = H - 10 * u
            r = (50 + 12 * k) * u
            _circle(ctx, bx, by - r * 0.6, r, _lit((0.22, 0.40, 0.20), p), lw=2)
            _circle(ctx, bx - r * 0.3, by - r * 0.9, r * 0.55, _lit((0.32, 0.52, 0.28), p), outline=False)


# ---------------------------------------------------------------- điểm vào
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC17. layer: sky|far|mid|near|all. cam_x tính bằng mét."""
    p = _P(tod)
    u = H / 540.0
    _, _, kx = _light(p, W, H)
    shift = lambda k: -cam_x * PX_PER_M * PARALLAX[k]
    ctx.save()
    ctx.rectangle(0, 0, W, H)
    ctx.clip()
    if layer in ("sky", "all"):
        _sky(ctx, W, H, t, p)
    if layer in ("far", "all"):
        _mountains(ctx, W, H, p, shift("far"))
    if layer in ("mid", "all"):
        _mid(ctx, W, H, t, p, shift("mid"), u, kx)
    if layer in ("near", "all"):
        _near(ctx, W, H, t, p, shift("near"), u, kx)
    ctx.restore()
