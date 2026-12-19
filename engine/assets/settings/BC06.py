# -*- coding: utf-8 -*-
"""BC06 - Thành Luy Lâu (Bắc Ninh): bối cảnh cắt giấy, 4 lớp thị sai.

Quy ước: gốc (0,0) ở góc trên trái khung W x H. Mặt trời/trăng và bóng đổ
đổi theo tod. Không chữ Latin, không đọc file, không mạng, RNG cố định."""
import math
import random
import cairo
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix, OUTLINE

META = {"id": "BC06", "ten": "Thành Luy Lâu", "layers": ["sky", "far", "mid", "near"]}

TAU = math.tau
PX_PER_M = 14.0
PARALLAX = {"far": 0.05, "mid": 0.25, "near": 1.0}
PERIOD = {"mid": 1400.0, "near": 1100.0, "far": 900.0}

# Bảng màu gốc (trước khi nhuộm theo giờ trong ngày)
WALL = (0.70, 0.58, 0.42)
TILE = (0.24, 0.22, 0.22)
RED = (0.55, 0.20, 0.14)
WOOD = (0.36, 0.24, 0.14)
GATE_DARK = (0.18, 0.11, 0.07)
ROAD = (0.62, 0.52, 0.38)
GRASS = (0.42, 0.56, 0.28)
STEM = (0.45, 0.58, 0.26)
LEAF = (0.30, 0.50, 0.22)
FAR_HILL = (0.46, 0.56, 0.50)
FAR_HILL2 = (0.36, 0.48, 0.40)
TREE = (0.24, 0.38, 0.22)
WATER = (0.42, 0.60, 0.70)
STONE = (0.58, 0.56, 0.50)
SHADOW = (0.20, 0.15, 0.10)
AWN_A = (0.62, 0.18, 0.14)
AWN_B = (0.92, 0.88, 0.76)

# Bảng giờ trong ngày: bầu trời, mặt trời (sx, sy theo tỉ lệ), độ dài bóng, nhuộm màu
TOD = {
    "dawn":    dict(top=(0.42, 0.46, 0.62), bot=(0.98, 0.72, 0.55), sun=(1.0, 0.75, 0.45),
                    sx=0.08, sy=0.50, shadow=1.2, tint=((0.45, 0.50, 0.70), 0.18),
                    cloud=(1.0, 0.85, 0.75), lantern=0.0),
    "morning": dict(top=(0.45, 0.66, 0.85), bot=(0.85, 0.92, 0.95), sun=(1.0, 0.94, 0.75),
                    sx=0.22, sy=0.25, shadow=0.8, tint=((0.60, 0.70, 0.90), 0.06),
                    cloud=(1.0, 1.0, 1.0), lantern=0.0),
    "noon":    dict(top=(0.36, 0.62, 0.90), bot=(0.80, 0.90, 0.98), sun=(1.0, 0.98, 0.88),
                    sx=0.50, sy=0.06, shadow=0.15, tint=((0.90, 0.95, 1.0), 0.0),
                    cloud=(1.0, 1.0, 1.0), lantern=0.0),
    "dusk":    dict(top=(0.30, 0.25, 0.45), bot=(0.95, 0.52, 0.30), sun=(1.0, 0.55, 0.25),
                    sx=0.92, sy=0.50, shadow=1.3, tint=((0.50, 0.35, 0.50), 0.22),
                    cloud=(1.0, 0.70, 0.55), lantern=0.5),
    "night":   dict(top=(0.04, 0.05, 0.14), bot=(0.12, 0.14, 0.28), sun=(0.85, 0.88, 0.95),
                    sx=0.78, sy=0.18, shadow=0.5, tint=((0.15, 0.18, 0.35), 0.50),
                    cloud=(0.35, 0.38, 0.50), lantern=1.0),
}

_RNG = random.Random(6)  # seed cố định
CLOUDS = [(_RNG.random(), _RNG.uniform(0.08, 0.32), _RNG.uniform(0.7, 1.2)) for _ in range(7)]
STARS = [(_RNG.random(), _RNG.uniform(0.02, 0.42), _RNG.uniform(0.6, 1.6)) for _ in range(60)]
BAMBOO_SEEDS = [(_RNG.uniform(0.0, 1.0), _RNG.randint(4, 6)) for _ in range(12)]


# ---------------------------------------------------------------- tiện ích
def _rgba(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _c(env, rgb):
    return mix(rgb, env["tint"][0], env["tint"][1])


def _tiles(W, period, off):
    """Các điểm bắt đầu của ô lặp, phủ kín [0, W] sau khi cuộn off."""
    start = (off % period) - period
    n = int((W - start) / period) + 2
    return [start + i * period for i in range(n)]


def _env(tod, W, H):
    d = TOD.get(tod, TOD["morning"])
    e = dict(d)
    e["tint"] = d["tint"]
    e["sx"], e["sy"] = W * d["sx"], H * d["sy"]
    e["sdx"] = -(d["sx"] - 0.5) * 2 * d["shadow"]       # bóng lệch về phía đối diện nắng
    e["dyp"] = 0.06 + 0.10 * d["shadow"]                 # bóng dài/ngắn theo độ cao mặt trời
    e["lit_left"] = d["sx"] <= 0.5
    e["night"] = tod == "night"
    return e


def _shade_rect(ctx, x, y, w, h, env, rgb):
    """Khối chữ nhật có mặt tối đổ về phía ngược nguồn sáng."""
    base = _c(env, rgb)
    _poly(ctx, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], base)
    dark = _c(env, shade(rgb, 0.72))
    sx = x + w * 0.70 if env["lit_left"] else x
    _poly(ctx, [(sx, y), (sx + w * 0.30, y), (sx + w * 0.30, y + h), (sx, y + h)], dark, outline=False)


def _ground_shadow(ctx, x0, x1, yb, h, env):
    dx, dy = env["sdx"] * h, env["dyp"] * h
    _poly(ctx, [(x0, yb), (x1, yb), (x1 + dx, yb + dy), (x0 + dx, yb + dy)],
          _c(env, SHADOW), outline=False)


def _cloud(ctx, x, y, s, col):
    _circle(ctx, x, y, 28 * s, col, outline=False)
    _circle(ctx, x + 30 * s, y - 12 * s, 36 * s, col, outline=False)
    _circle(ctx, x + 64 * s, y, 26 * s, col, outline=False)
    _poly(ctx, [(x - 26 * s, y), (x + 90 * s, y), (x + 90 * s, y + 14 * s), (x - 26 * s, y + 14 * s)],
          col, outline=False)


def _roof(ctx, cx, y, w, h, env):
    """Mái ngói có đầu đao cong, đỉnh ở trên y."""
    col = _c(env, TILE)
    pts = [(cx - w / 2 - 18, y + 8), (cx - w / 2, y), (cx - w * 0.3, y - h * 0.5),
           (cx + w * 0.3, y - h * 0.5), (cx + w / 2, y), (cx + w / 2 + 18, y + 8),
           (cx + w / 2 - 6, y + 16), (cx - w / 2 + 6, y + 16)]
    _poly(ctx, pts, col)
    _seg(ctx, (cx - w * 0.28, y - h * 0.42), (cx + w * 0.28, y - h * 0.42), 2,
         _c(env, shade(TILE, 1.6)), outline=False)


# ---------------------------------------------------------------- sky
def _sky(ctx, W, H, t, cam, env):
    g = cairo.LinearGradient(0, 0, 0, H * 0.62)
    g.add_color_stop_rgb(0, *env["top"])
    g.add_color_stop_rgb(1, *env["bot"])
    ctx.rectangle(0, 0, W, H)
    ctx.set_source(g)
    ctx.fill()
    if env["night"]:
        for u, v, r in STARS:
            _rgba(ctx, (1, 1, 0.9), 0.55 + 0.35 * math.sin(t * 2 + u * 9))
            ctx.arc(u * W, v * H, r, 0, TAU)
            ctx.fill()
    sx, sy = env["sx"], env["sy"]
    for r, a in ((120, 0.10), (74, 0.18)):
        _rgba(ctx, env["sun"], a)
        ctx.arc(sx, sy, r, 0, TAU)
        ctx.fill()
    _circle(ctx, sx, sy, 34, env["sun"], outline=False)
    col = env["cloud"]
    for u, v, s in CLOUDS:
        x = ((u * W + t * 10 * s) % (W + 400)) - 200
        _cloud(ctx, x, v * H, s, col)


# ---------------------------------------------------------------- far
def _ridge(ctx, W, H, off, base, amp, freq, phase, rgb, env):
    pts = [(-30, H)]
    for x in range(-30, W + 31, 24):
        u = (x - off) * freq + phase
        y = base - amp * (0.6 + 0.4 * math.sin(u)) - amp * 0.3 * math.sin(u * 2.7 + 1.3)
        pts.append((x, y))
    pts.append((W + 30, H))
    _poly(ctx, pts, _c(env, rgb), lw=1.5)


def _far(ctx, W, H, t, cam, env):
    off = -cam * PX_PER_M * PARALLAX["far"]
    base = 0.56 * H
    _ridge(ctx, W, H, off, base - 40, 70, 0.006, 0.0, FAR_HILL, env)
    _ridge(ctx, W, H, off * 1.0, base, 40, 0.011, 2.0, FAR_HILL2, env)
    # sông Dâu
    top, bot = 0.57 * H, 0.61 * H
    _poly(ctx, [(0, top), (W, top), (W, bot), (0, bot)], _c(env, WATER), outline=False)
    for i in range(8):
        x = (i * 151 + t * 30) % W
        _seg(ctx, (x, top + 0.02 * H), (x + 40, top + 0.02 * H), 2,
             _c(env, mix(WATER, (1, 1, 1), 0.4)), outline=False)
    # cụm cây trên đồi
    for x0 in _tiles(W, 260, off):
        k = int(abs(x0)) % 3
        cy = base - 26 - 8 * k
        _circle(ctx, x0 + 60, cy, 18 + 4 * k, _c(env, TREE))
        _circle(ctx, x0 + 84, cy + 6, 14, _c(env, TREE))


# ---------------------------------------------------------------- mid
def _wall_seg(ctx, x0, H, env, P):
    top, base = 0.44 * H, 0.66 * H
    _ground_shadow(ctx, x0, x0 + P, base, base - top, env)
    _shade_rect(ctx, x0, top, P, base - top, env, WALL)
    for i in range(1, 4):
        y = top + i * (base - top) / 4
        _seg(ctx, (x0, y), (x0 + P, y), 2, _c(env, shade(WALL, 0.85)), outline=False)
    _poly(ctx, [(x0 - 6, top - 12), (x0 + P + 6, top - 12), (x0 + P + 6, top), (x0 - 6, top)],
          _c(env, TILE), lw=1.5)


def _gate(ctx, gx, H, env):
    wall_top, base = 0.44 * H, 0.66 * H
    gw = 230
    body_top = wall_top - 110
    _ground_shadow(ctx, gx - gw / 2, gx + gw / 2, base, wall_top - body_top + 40, env)
    _shade_rect(ctx, gx - gw / 2, body_top, gw, wall_top - body_top + 6, env, RED)
    _seg(ctx, (gx - gw / 2 + 4, body_top + 6), (gx + gw / 2 - 4, body_top + 6), 3,
         _c(env, (0.92, 0.75, 0.30)), outline=False)
    # cổng vòm tối
    _poly(ctx, [(gx - 40, base - 2), (gx - 40, base - 70), (gx, base - 92), (gx + 40, base - 70),
                (gx + 40, base - 2)], _c(env, GATE_DARK), outline=False)
    _roof(ctx, gx, body_top + 6, gw + 60, 40, env)
    _roof(ctx, gx, body_top - 40, gw - 70, 34, env)
    _roof(ctx, gx, body_top - 78, 90, 26, env)


def _stall(ctx, x, base, H, env, t):
    w = 150
    _ground_shadow(ctx, x - w / 2, x + w / 2, base, 120, env)
    for px in (x - w / 2 + 6, x + w / 2 - 6):
        _seg(ctx, (px, base - 120), (px, base), 6, _c(env, WOOD))
    n = 5
    for i in range(n):
        x1 = x - w / 2 + i * w / n
        col = AWN_A if i % 2 == 0 else AWN_B
        _poly(ctx, [(x1, base - 120), (x1 + w / n, base - 120),
                    (x1 + w / n + 4, base - 138), (x1 + 4, base - 138)], _c(env, col))
    _poly(ctx, [(x - w / 2, base - 52), (x + w / 2, base - 52), (x + w / 2, base - 42),
                (x - w / 2, base - 42)], _c(env, WOOD))
    for i, col in enumerate(((0.92, 0.50, 0.20), (0.40, 0.62, 0.30), (0.85, 0.75, 0.30))):
        _circle(ctx, x - 40 + i * 40, base - 56, 7, _c(env, col), lw=1.5)
    if env["lantern"] > 0:
        lx, ly = x + w / 2 - 10, base - 112
        a = env["lantern"] * (0.7 + 0.3 * math.sin(t * 5 + x))
        _rgba(ctx, (1.0, 0.7, 0.3), 0.25 * a)
        ctx.arc(lx, ly, 26, 0, TAU); ctx.fill()
        _circle(ctx, lx, ly, 7, (1.0, 0.82, 0.4), outline=False)


def _mid(ctx, W, H, t, cam, env):
    off = -cam * PX_PER_M * PARALLAX["mid"]
    P = int(PERIOD["mid"])
    _poly(ctx, [(0, 0.66 * H), (W, 0.66 * H), (W, 0.80 * H), (0, 0.80 * H)],
          _c(env, ROAD), outline=False)
    tiles = _tiles(W, P, off)
    for x0 in tiles:
        _wall_seg(ctx, x0, H, env, P)
    for x0 in tiles:
        _gate(ctx, x0 + P / 2, H, env)
    for x0 in tiles:
        for sx in (x0 + 150, x0 + 1000):
            _stall(ctx, sx, 0.70 * H, H, env, t)


# ---------------------------------------------------------------- near
def _bamboo(ctx, x, H, env, t, seed):
    base = 0.97 * H
    _ground_shadow(ctx, x - 60, x + 60, base, 300, env)
    for j in range(seed[1]):
        sx = x + (j - 2) * 14
        h = (320 + 60 * ((j * 37 + int(seed[0] * 10)) % 4)) * H / 720.0
        sway = 10 * math.sin(t * 1.3 + j)
        top = (sx + sway, base - h)
        _seg(ctx, (sx, base), top, 8, _c(env, STEM))
        for k in range(3):
            yy = base - h * (0.45 + 0.18 * k)
            d = 1 if (j + k) % 2 == 0 else -1
            tip = (sx + d * 70 + sway * 0.5, yy - 36)
            _poly(ctx, [(sx, yy), (tip[0], tip[1]), (sx + d * 8, yy + 12)], _c(env, LEAF), lw=1.5)


def _stone_post(ctx, x, H, env):
    base = 0.95 * H
    _ground_shadow(ctx, x - 30, x + 30, base, 150, env)
    _shade_rect(ctx, x - 20, base - 150, 40, 150, env, STONE)
    _poly(ctx, [(x - 30, base - 150), (x + 30, base - 150), (x + 22, base - 166), (x - 22, base - 166)],
          _c(env, shade(STONE, 0.9)))


def _near(ctx, W, H, t, cam, env):
    off = -cam * PX_PER_M * PARALLAX["near"]
    P = int(PERIOD["near"])
    # dải nền dưới cùng (sau 90% chiều cao)
    _poly(ctx, [(0, 0.90 * H), (W, 0.90 * H), (W, H), (0, H)], _c(env, GRASS), outline=False)
    for x0 in _tiles(W, 40, 0):
        k = (int(x0) // 40) % 3
        y = 0.90 * H - 4 - 2 * k
        sway = 3 * math.sin(t * 2 + x0)
        _poly(ctx, [(x0, 0.90 * H), (x0 + 12, y + sway), (x0 + 20, 0.90 * H)], _c(env, LEAF), lw=1.0)
    # tre và trụ đá chỉ ở mép (14% trái, 14% phải) để giữ khoảng trống cho nhân vật
    for x0 in _tiles(W, P, off):
        for dx, seed_i in ((120, 0), (820, 1)):
            x = x0 + dx
            if not (x < 0.14 * W or x > 0.86 * W):
                continue
            _bamboo(ctx, x, H, env, t, BAMBOO_SEEDS[(int(abs(x0) // P) * 2 + seed_i) % len(BAMBOO_SEEDS)])
        xs = x0 + 500
        if xs < 0.14 * W or xs > 0.86 * W:
            _stone_post(ctx, xs, H, env)


_DRAWERS = {"sky": _sky, "far": _far, "mid": _mid, "near": _near}


# ---------------------------------------------------------------- API
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC06. layer: sky | far | mid | near | all.
    cam_x (m) gây thị sai: far 5%, mid 25%, near 100%. tod: dawn|morning|noon|dusk|night."""
    env = _env(tod, W, H)
    names = list(_DRAWERS) if layer == "all" else [layer]
    for name in names:
        fn = _DRAWERS.get(name)
        if fn is None:
            continue
        ctx.save()
        fn(ctx, W, H, t, cam_x, env)
        ctx.restore()
