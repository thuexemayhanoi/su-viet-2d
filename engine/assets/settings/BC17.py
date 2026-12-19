# -*- coding: utf-8 -*-
"""BC17 - Thành Vạn An (preset fortress), phim P08, buổi sáng.
Thành đất có cổng lầu mái cong kiểu Trần, cờ đỏ viền vàng (lấy từ kit K15),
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

TOD = {
    "dawn": dict(top=(0.42, 0.46, 0.68), bot=(0.98, 0.72, 0.55), sun=(1.0, 0.70, 0.45),
                 sun_pos=(0.12, 0.60), amb=0.78, night=0.0, far=(0.52, 0.50, 0.64)),
    "morning": dict(top=(0.45, 0.70, 0.92), bot=(0.88, 0.93, 0.97), sun=(1.0, 0.96, 0.82),
                    sun_pos=(0.18, 0.22), amb=1.0, night=0.0, far=(0.46, 0.58, 0.66)),
    "noon": dict(top=(0.34, 0.60, 0.92), bot=(0.80, 0.90, 0.98), sun=(1.0, 1.0, 0.92),
                 sun_pos=(0.50, 0.05), amb=1.05, night=0.0, far=(0.44, 0.60, 0.66)),
    "dusk": dict(top=(0.30, 0.27, 0.50), bot=(0.96, 0.55, 0.32), sun=(1.0, 0.62, 0.30),
                 sun_pos=(0.88, 0.60), amb=0.72, night=0.0, far=(0.48, 0.42, 0.52)),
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


def _ground_shadow(ctx, x0, x1, gy, kx, depth, u, p):
    """Bóng đổ trên mặt đất trước chân thành/cổng: dải tối lệch theo nắng."""
    a = 0.12 if p["night"] else 0.30
    d = kx * depth
    ctx.move_to(x0, gy)
    ctx.line_to(x1, gy)
    ctx.line_to(x1 + d, gy + 12 * u)
    ctx.line_to(x0 + d, gy + 12 * u)
    ctx.close_path()
    ctx.set_source_rgba(0.10, 0.07, 0.10, a)
    ctx.fill()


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
        for _ in range(70):
            x, y = rng.random() * W, rng.random() * H * 0.6
            _circle(ctx, x, y, 0.8 + rng.random() * 1.2, (0.95, 0.95, 1.0), outline=False)
        _circle(ctx, sx, sy, 22 * u, (0.92, 0.94, 1.0), outline=False)
        _circle(ctx, sx + 7 * u, sy - 4 * u, 18 * u, p["top"], outline=False)
        return
    # quầng sáng chỉ trong vùng tròn (không paint toàn khung)
    R = 0.30 * W
    glow = cairo.RadialGradient(sx, sy, 4, sx, sy, R)
    glow.add_color_stop_rgba(0, *p["sun"], 0.55)
    glow.add_color_stop_rgba(1, *p["sun"], 0.0)
    ctx.arc(sx, sy, R, 0, math.tau)
    ctx.set_source(glow)
    ctx.fill()
    _circle(ctx, sx, sy, 26 * u + 6, p["sun"], outline=False)
    rng = random.Random(21)
    for i in range(5):
        base_x, cy = rng.random() * 1.4 * W, H * (0.08 + 0.16 * rng.random())
        cx = (base_x + t * (8 + 6 * i)) % (1.4 * W) - 0.2 * W
        s = (50 + 40 * rng.random()) * u
        for j in range(4):
            _circle(ctx, cx + j * s * 0.45, cy - (j % 2) * s * 0.18, s * (0.5 + 0.12 * (j % 3)),
                    (1.0, 1.0, 1.0), outline=False)


# ---------------------------------------------------------------- núi Đụn (xa)
def _mountains(ctx, W, H, p, dx):
    base_y = H * GROUND_Y - 40
    amp = H * 0.30
    pts = [(-0.5 * W, H)]
    x = -0.5 * W
    while x <= 1.5 * W + 16:
        h = amp * (0.55 * abs(math.sin(x * 0.0061 + 1.3)) + 0.30 * abs(math.sin(x * 0.0173))
                   + 0.15 * abs(math.sin(x * 0.041)))
        pts.append((x + dx, base_y - h))
        x += 16
    pts.append((1.5 * W + dx, H))
    col = mix(p["far"], p["bot"], 0.35)
    _poly(ctx, pts, _lit(col, p), outline=False)


# ---------------------------------------------------------------- cây (sau thành, tán nhô lên)
def _tree(ctx, x, gy, s, kind, p, seed):
    trunk = _lit((0.30, 0.20, 0.12), p)
    if kind == "pine":
        _seg(ctx, (x, gy), (x, gy - 30 * s), 3 * s, trunk, outline=False)
        green = _lit((0.20, 0.36, 0.24), p)
        for k in range(3):
            yb = gy - (22 + k * 22) * s
            w = (36 - k * 8) * s
            _poly(ctx, [(x - w, yb), (x + w, yb), (x, yb - 34 * s)], green, outline=False)
    else:
        _seg(ctx, (x, gy), (x, gy - 36 * s), 5 * s, trunk, outline=False)
        leaf = _lit((0.34 + 0.05 * (seed % 3), 0.55, 0.30), p)
        cy = gy - 56 * s
        for dx, dy, r in ((0, 0, 30), (-18, 8, 22), (20, 6, 24), (4, -16, 22)):
            _circle(ctx, x + dx * s, cy + dy * s, r * s, leaf, outline=False)
        _circle(ctx, x - 6 * s, cy - 10 * s, 9 * s, _lit((0.50, 0.70, 0.40), p), outline=False)


def _trees_far(ctx, W, H, p, dx, u):
    """Hàng cây sau thành: gốc khuất sau tường, tán nhô lên trên đỉnh thành."""
    gy = H * WALL_TOP + 30 * u
    for i in range(-2, 9):
        x = i * W * 0.16 + (i * 37 % 19) * u * 2 + dx
        if abs(x - (GATE_X * W + dx)) < 110 * u:
            continue
        _tree(ctx, x, gy, (1.0 + 0.2 * ((i * 7) % 3) / 2) * u * 1.6,
              "pine" if i % 3 else "round", p, i)


# ---------------------------------------------------------------- thành đất
def _wall(ctx, W, H, p, dx, u):
    x0, x1 = -0.3 * W + dx, 1.3 * W + dx
    gy, yt = H * GROUND_Y, H * WALL_TOP
    top = []
    x = x0
    while x <= x1:
        top.append((x, yt + 3 * u * math.sin(x * 0.01)))
        x += 40
    poly = [(x0, gy)] + top + [(x1, gy)]
    _poly(ctx, poly, _lit(EARTH, p), lw=2.2)
    # mặt đỉnh thành được ánh sáng (dải sáng mỏng) và mép tối phía dưới
    lit_edge = [(px, py + 4 * u) for px, py in top]
    _seg(ctx, (x0, yt + 3 * u), (x1, yt + 3 * u), 3 * u, _lit(mix(EARTH, (1, 1, 0.9), 0.35), p), outline=False)
    for k in range(1, 5):
        yy = yt + k * (gy - yt) / 5
        _seg(ctx, (x0 + 10, yy + 2 * u), (x1 - 10, yy - 1 * u), 2.5 * u,
             _lit(shade(EARTH, 0.82), p), outline=False)
    xx = x0 + 6
    while xx < x1:
        _seg(ctx, (xx, yt + 4 * u), (xx, yt - 14 * u), 3 * u, _lit(WOOD, p), outline=False)
        xx += 14 * u


def _roof(ctx, cx, y, wid, hgt, u, p):
    col = _lit(RED, p)
    eave = _lit(shade(RED, 0.7), p)
    _poly(ctx, [(cx - wid / 2 - 14 * u, y - 4 * u),
                (cx - wid * 0.30, y - hgt), (cx + wid * 0.30, y - hgt),
                (cx + wid / 2 + 14 * u, y - 4 * u), (cx + wid / 2, y), (cx - wid / 2, y)],
          col, lw=2)
    _seg(ctx, (cx - wid / 2 - 14 * u, y - 4 * u), (cx - wid * 0.30, y - hgt), 2 * u, _lit(GOLD, p), outline=False)
    _seg(ctx, (cx + wid / 2 + 14 * u, y - 4 * u), (cx + wid * 0.30, y - hgt), 2 * u, _lit(GOLD, p), outline=False)
    _seg(ctx, (cx - wid / 2, y - 2 * u), (cx + wid / 2, y - 2 * u), 3 * u, eave, outline=False)


def _gate(ctx, cx, ybase, u, p, kx):
    wood = _lit(WOOD, p)
    body_w = 150 * u
    # thân cổng: mặt sáng bên phải, mặt tối bên trái (đối diện nắng)
    _poly(ctx, [(cx - body_w / 2, ybase), (cx - body_w / 2, ybase - 80 * u),
                (cx + body_w / 2, ybase - 80 * u), (cx + body_w / 2, ybase)], _lit((0.80, 0.72, 0.60), p))
    _poly(ctx, [(cx - body_w / 2, ybase), (cx - body_w / 2, ybase - 80 * u),
                (cx - body_w / 2 + 22 * u, ybase - 80 * u), (cx - body_w / 2 + 22 * u, ybase)],
          _lit(shade((0.80, 0.72, 0.60), 0.8), p), outline=False)
    ctx.arc(cx, ybase, 26 * u, math.pi, 2 * math.pi)
    ctx.set_source_rgba(0.12, 0.08, 0.06, 1.0)
    ctx.fill()
    # cờ và các đinh trang trí trên cửa
    _poly(ctx, [(cx - 90 * u, ybase - 80 * u), (cx + 90 * u, ybase - 80 * u),
                (cx + 78 * u, ybase - 98 * u), (cx - 78 * u, ybase - 98 * u)], wood)
    _roof(ctx, cx, ybase - 98 * u, 190 * u, 44 * u, u, p)
    for dx in (-60, -20, 20, 60):
        _seg(ctx, (cx + dx * u, ybase - 80 * u), (cx + dx * u, ybase - 96 * u), 2 * u,
             _lit(shade(WOOD, 1.3), p), outline=False)
    _poly(ctx, [(cx - 110 * u, ybase - 128 * u), (cx + 110 * u, ybase - 128 * u),
                (cx + 100 * u, ybase - 146 * u), (cx - 100 * u, ybase - 146 * u)], wood)
    _roof(ctx, cx, ybase - 146 * u, 230 * u, 52 * u, u, p)


def _flag(ctx, x, ybase, h, u, t, p):
    top = (x, ybase - h)
    _seg(ctx, (x, ybase), top, 3 * u, _lit(WOOD, p), outline=False)
    w = math.sin(t * 3.0 + x * 0.02) * 6 * u
    fl = [top, (top[0] - 52 * u, top[1] + 6 * u + w), (top[0] - 56 * u, top[1] + 58 * u - w),
          (top[0] - 4 * u, top[1] + 56 * u)]
    _poly(ctx, fl, _lit(RED, p), lw=1.5)
    _seg(ctx, (fl[2][0] + 3 * u, fl[2][1] - 4 * u), (fl[3][0] - 2 * u, fl[3][1] - 4 * u), 3 * u,
         _lit(GOLD, p), outline=False)
    # đường viền vàng quanh cờ
    _seg(ctx, (fl[0][0] - 2 * u, fl[0][1]), (fl[1][0], fl[1][1]), 2 * u, _lit(GOLD, p), outline=False)


def _watch(ctx, cx, ytop, u, p):
    _poly(ctx, [(cx - 34 * u, ytop), (cx + 34 * u, ytop), (cx + 30 * u, ytop - 60 * u), (cx - 30 * u, ytop - 60 * u)],
          _lit((0.78, 0.70, 0.58), p), lw=1.8)
    _poly(ctx, [(cx - 46 * u, ytop - 60 * u), (cx + 46 * u, ytop - 60 * u), (cx, ytop - 88 * u)],
          _lit(WOOD, p), lw=1.8)
    _poly(ctx, [(cx - 16 * u, ytop - 34 * u), (cx + 16 * u, ytop - 34 * u), (cx + 16 * u, ytop - 48 * u),
                (cx - 16 * u, ytop - 48 * u)], (0.12, 0.08, 0.06), outline=False)


def _mid_ground(ctx, W, H, p, dx, u):
    gy = H * GROUND_Y
    g = cairo.LinearGradient(0, gy, 0, H)
    g.add_color_stop_rgb(0, *_lit(GRASS, p))
    g.add_color_stop_rgb(1, *_lit(shade(GRASS, 0.8), p))
    ctx.rectangle(-W, gy, 3 * W, H - gy)
    ctx.set_source(g)
    ctx.fill()
    rng = random.Random(33)
    for _ in range(40):
        x, y = rng.random() * W * 1.2 - 0.1 * W, gy + rng.random() * (H - gy)
        s = 0.5 + rng.random() * 0.8
        _seg(ctx, (x + dx, y), (x + dx - 3 * s * u, y - 8 * s * u), 1.5 * u,
             _lit((0.30, 0.46, 0.22), p), outline=False)


def _mid(ctx, W, H, t, p, dx, u, kx):
    gy = H * GROUND_Y
    yt = H * WALL_TOP
    cx = GATE_X * W + dx
    _mid_ground(ctx, W, H, p, dx, u)
    _trees_far(ctx, W, H, p, dx, u)
    _wall(ctx, W, H, p, dx, u)
    # bóng thành và cổng đổ xuống mặt đất trước chân tường
    _ground_shadow(ctx, -0.3 * W + dx, 1.3 * W + dx, gy, kx, 30 * u, u, p)
    for off in (-0.34, 0.34):
        _watch(ctx, cx + off * W, yt + 6 * u, u, p)
    _ground_shadow(ctx, cx - 75 * u, cx + 75 * u, yt + 22 * u, kx, 146 * u, u, p)
    _gate(ctx, cx, yt + 22 * u, u, p, kx)
    _flag(ctx, cx - 120 * u, yt + 20 * u, 150 * u, u, t, p)
    _flag(ctx, cx + 120 * u, yt + 20 * u, 150 * u, u, t + 1.3, p)


# ---------------------------------------------------------------- tiền cảnh
def _near(ctx, W, H, t, p, dx, u, kx):
    rng = random.Random(77)
    y0 = H * NEAR_Y
    for _ in range(26):
        x = rng.random() * W
        y = y0 + rng.random() * (H - y0)
        r = (6 + rng.random() * 8) * u
        _circle(ctx, x + dx, y, r, _lit(STONE, p), lw=1.2)
    for _ in range(22):
        x = rng.random() * W
        y = y0 - rng.random() * 8 * u
        _seg(ctx, (x + dx, y), (x + dx - 4 * u, y - 12 * u), 2 * u, _lit(GRASS, p), outline=False)
    for side, xs in ((0, 0.0), (1, 1.0)):
        for k in range(3):
            bx = (xs * W + (k - 1) * 40 * u * (1 if side else -1)) + dx
            by = H - 10 * u
            r = (50 + 12 * k) * u
            _circle(ctx, bx, by - r * 0.6, r, _lit((0.22, 0.40, 0.20), p), outline=False)
            _circle(ctx, bx - r * 0.3, by - r * 0.9, r * 0.55, _lit((0.32, 0.52, 0.28), p), outline=False)


# ---------------------------------------------------------------- điểm vào
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC17. layer: sky|far|mid|near|all. cam_x tính bằng mét.
    Thị sai: far 5%, mid 25%, near 100% (quy đổi PX_PER_M px/m)."""
    p = _P(tod)
    u = H / 540.0
    _, _, kx = _light(p, W, H)
    shift = lambda k: -cam_x * PX_PER_M * PARALLAX[k]
    ctx.save()
    if layer in ("sky", "all"):
        _sky(ctx, W, H, t, p)
    if layer in ("far", "all"):
        _mountains(ctx, W, H, p, shift("far"))
    if layer in ("mid", "all"):
        _mid(ctx, W, H, t, p, shift("mid"), u, kx)
    if layer in ("near", "all"):
        _near(ctx, W, H, t, p, shift("near"), u, kx)
    ctx.restore()
