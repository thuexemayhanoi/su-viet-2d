# -*- coding: utf-8 -*-
"""BC06 - Thành Luy Lâu (Bắc Ninh): bối cảnh cắt giấy, 4 lớp thị sai.

Quy ước: gốc (0,0) ở góc trên trái khung W x H. Mặt trời và bóng đổ đổi theo tod.
Không chữ Latin, không đọc file, không mạng, RNG cố định."""
import math
import random
import cairo
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix, OUTLINE

META = {"id": "BC06", "ten": "Thành Luy Lâu", "layers": ["sky", "far", "mid", "near"]}

TAU = math.tau
PX_PER_M = 14.0
PARALLAX = {"far": 0.05, "mid": 0.25, "near": 1.0}
PERIOD = {"mid": 1400.0, "near": 1100.0, "far": 900.0}

WALL = (0.72, 0.60, 0.44)
TILE = (0.26, 0.24, 0.24)
RED = (0.58, 0.22, 0.15)
WOOD = (0.38, 0.25, 0.14)
GATE_DARK = (0.16, 0.10, 0.07)
ROAD = (0.64, 0.54, 0.40)
GRASS = (0.42, 0.57, 0.30)
STEM = (0.46, 0.60, 0.26)
LEAF = (0.30, 0.52, 0.22)
FAR_HILL = (0.46, 0.56, 0.50)
FAR_HILL2 = (0.36, 0.48, 0.40)
TREE = (0.24, 0.40, 0.23)
WATER = (0.42, 0.60, 0.70)
STONE = (0.60, 0.58, 0.52)
SHADOW = (0.18, 0.13, 0.09)
AWN_A = (0.64, 0.20, 0.15)
AWN_B = (0.94, 0.90, 0.78)
GOLD = (0.92, 0.75, 0.30)

TOD = {
    "dawn":    dict(top=(0.42, 0.46, 0.62), bot=(0.98, 0.72, 0.55), sun=(1.0, 0.75, 0.45),
                    sx=0.10, sy=0.46, shadow=1.2, tint=((0.45, 0.50, 0.70), 0.16),
                    cloud=(1.0, 0.85, 0.75), lantern=0.2),
    "morning": dict(top=(0.45, 0.66, 0.85), bot=(0.85, 0.92, 0.95), sun=(1.0, 0.94, 0.75),
                    sx=0.22, sy=0.25, shadow=0.8, tint=((0.60, 0.70, 0.90), 0.05),
                    cloud=(1.0, 1.0, 1.0), lantern=0.0),
    "noon":    dict(top=(0.36, 0.62, 0.90), bot=(0.80, 0.90, 0.98), sun=(1.0, 0.98, 0.88),
                    sx=0.50, sy=0.06, shadow=0.15, tint=((0.90, 0.95, 1.0), 0.0),
                    cloud=(1.0, 1.0, 1.0), lantern=0.0),
    "dusk":    dict(top=(0.30, 0.25, 0.45), bot=(0.95, 0.52, 0.30), sun=(1.0, 0.60, 0.28),
                    sx=0.86, sy=0.42, shadow=1.3, tint=((0.50, 0.35, 0.50), 0.18),
                    cloud=(1.0, 0.70, 0.55), lantern=0.6),
    "night":   dict(top=(0.04, 0.05, 0.14), bot=(0.12, 0.14, 0.28), sun=(0.85, 0.88, 0.95),
                    sx=0.78, sy=0.18, shadow=0.5, tint=((0.15, 0.18, 0.35), 0.50),
                    cloud=(0.35, 0.38, 0.50), lantern=1.0),
}

_RNG = random.Random(6)
CLOUDS = [(_RNG.random(), _RNG.uniform(0.08, 0.32), _RNG.uniform(0.7, 1.2)) for _ in range(7)]
STARS = [(_RNG.random(), _RNG.uniform(0.02, 0.42), _RNG.uniform(0.6, 1.6)) for _ in range(60)]
BAMBOO_SEEDS = [(_RNG.uniform(0.0, 1.0), _RNG.randint(4, 6)) for _ in range(12)]


# ---------------------------------------------------------------- tiện ích
def _rgba(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _c(env, rgb):
    return mix(rgb, env["tint"][0], env["tint"][1])


def _tiles(W, period, off):
    start = (off % period) - period
    n = int((W - start) / period) + 2
    return [start + i * period for i in range(n)]


def _env(tod, W, H):
    d = TOD.get(tod, TOD["morning"])
    e = dict(d)
    e["sx"], e["sy"] = W * d["sx"], H * d["sy"]
    e["sdx"] = -(d["sx"] - 0.5) * 2 * d["shadow"]
    e["dyp"] = 0.06 + 0.10 * d["shadow"]
    e["lit_left"] = d["sx"] <= 0.5
    e["night"] = tod == "night"
    return e


def _lit(env, rgb, lit):
    """Màu theo mặt: lit=True là mặt đón sáng, False là mặt tối đổ khối."""
    return _c(env, rgb if lit else shade(rgb, 0.70))


def _box(ctx, x, y, w, h, env, rgb, rim=True):
    """Khối chữ nhật: mặt sáng, mặt tối, và viền sáng rim ở cạnh đón nguồn."""
    _poly(ctx, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], _c(env, rgb))
    xs = x + w * 0.68 if env["lit_left"] else x
    _poly(ctx, [(xs, y), (xs + w * 0.32, y), (xs + w * 0.32, y + h), (xs, y + h)],
          _lit(env, rgb, False), outline=False)
    if rim:
        rx = x if env["lit_left"] else x + w - 2
        _seg(ctx, (rx + 1, y), (rx + 1, y + h), 2, _c(env, mix(rgb, (1, 1, 0.9), 0.35)), outline=False)


def _soft_shadow(ctx, x0, x1, yb, h, env):
    """Bóng đổ mờ dần: gradient alpha từ đế xuống, lệch theo hướng ngược nguồn sáng."""
    dx, dy = env["sdx"] * h, env["dyp"] * h
    g = cairo.LinearGradient(0, yb, 0, yb + dy + 6)
    g.add_color_stop_rgba(0, *_c(env, SHADOW), 0.55)
    g.add_color_stop_rgba(1, *_c(env, SHADOW), 0.0)
    ctx.move_to(x0, yb); ctx.line_to(x1, yb)
    ctx.line_to(x1 + dx, yb + dy); ctx.line_to(x0 + dx, yb + dy + 6)
    ctx.close_path()
    ctx.set_source(g); ctx.fill()


def _cloud(ctx, x, y, s, col):
    _circle(ctx, x, y, 28 * s, col, outline=False)
    _circle(ctx, x + 30 * s, y - 12 * s, 36 * s, col, outline=False)
    _circle(ctx, x + 64 * s, y, 26 * s, col, outline=False)
    _poly(ctx, [(x - 26 * s, y), (x + 90 * s, y), (x + 90 * s, y + 14 * s), (x - 26 * s, y + 14 * s)],
          col, outline=False)


def _roof(ctx, cx, y, w, h, env):
    """Mái ngói hai mái, đầu đao cong lên, bờ nóc và đuôi nóc hai đầu."""
    col = _c(env, TILE)
    e = 22
    ctx.move_to(cx - w / 2 - e, y - 2)
    ctx.curve_to(cx - w / 2 - 4, y - 2, cx - w * 0.36, y - h * 0.30, cx - w * 0.22, y - h * 0.5)
    ctx.line_to(cx + w * 0.22, y - h * 0.5)
    ctx.curve_to(cx + w * 0.36, y - h * 0.30, cx + w / 2 + 4, y - 2, cx + w / 2 + e, y - 2)
    ctx.curve_to(cx + w / 2 - 2, y + 12, cx - w / 2 + 2, y + 12, cx - w / 2 - e, y - 2)
    ctx.close_path()
    _rgba(ctx, col); ctx.fill_preserve()
    ctx.set_line_width(1.8); _rgba(ctx, OUTLINE); ctx.stroke()
    # bờ nóc sáng và hàng ngói úp
    _seg(ctx, (cx - w * 0.22, y - h * 0.5), (cx + w * 0.22, y - h * 0.5), 3,
         _c(env, shade(TILE, 1.8)), outline=False)
    for i in range(1, 5):
        yy = y - h * 0.5 + i * h * 0.09
        _seg(ctx, (cx - w * 0.3, yy), (cx + w * 0.3, yy), 1, _c(env, shade(TILE, 1.5)), outline=False)
    # đuôi nóc (đao hai đầu)
    for sgn in (-1, 1):
        tx = cx + sgn * w * 0.22
        _poly(ctx, [(tx - 4, y - h * 0.5), (tx + sgn * 6, y - h * 0.5 - 14), (tx + 4, y - h * 0.5)],
              _c(env, shade(TILE, 1.3)), lw=1.2)


# ---------------------------------------------------------------- sky
def _sky(ctx, W, H, t, cam, env):
    g = cairo.LinearGradient(0, 0, 0, H * 0.62)
    g.add_color_stop_rgb(0, *env["top"])
    g.add_color_stop_rgb(1, *env["bot"])
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
    if env["night"]:
        for u, v, r in STARS:
            _rgba(ctx, (1, 1, 0.9), 0.55 + 0.35 * math.sin(t * 2 + u * 9))
            ctx.arc(u * W, v * H, r, 0, TAU); ctx.fill()
    sx, sy = env["sx"], env["sy"]
    for r, a in ((150, 0.07), (96, 0.13), (60, 0.20)):
        _rgba(ctx, env["sun"], a)
        ctx.arc(sx, sy, r, 0, TAU); ctx.fill()
    _circle(ctx, sx, sy, 30, env["sun"], outline=False)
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


def _far_tree(ctx, x, y, s, env):
    _poly(ctx, [(x - 3 * s, y), (x + 3 * s, y), (x + 2 * s, y - 20 * s), (x - 2 * s, y - 20 * s)],
          _lit(env, WOOD, False), outline=False)
    _circle(ctx, x, y - 34 * s, 18 * s, _c(env, TREE))
    _circle(ctx, x - 6 * s, y - 40 * s, 10 * s, _lit(env, TREE, True), outline=False)
    _circle(ctx, x + 10 * s, y - 28 * s, 11 * s, _lit(env, TREE, False), outline=False)


def _far(ctx, W, H, t, cam, env):
    off = -cam * PX_PER_M * PARALLAX["far"]
    base = 0.56 * H
    _ridge(ctx, W, H, off, base - 40, 70, 0.006, 0.0, FAR_HILL, env)
    _ridge(ctx, W, H, off, base, 40, 0.011, 2.0, FAR_HILL2, env)
    top, bot = 0.57 * H, 0.61 * H
    _poly(ctx, [(0, top), (W, top), (W, bot), (0, bot)], _c(env, WATER), outline=False)
    for i in range(8):
        x = (i * 151 + t * 30) % W
        _seg(ctx, (x, top + 0.02 * H), (x + 40, top + 0.02 * H), 2,
             _c(env, mix(WATER, (1, 1, 1), 0.4)), outline=False)
    for x0 in _tiles(W, 260, off):
        k = int(abs(x0)) % 3
        _far_tree(ctx, x0 + 60, base - 20 - 8 * k, 0.9 + 0.15 * k, env)


# ---------------------------------------------------------------- mid
def _wall_seg(ctx, x0, H, env, P):
    top, base = 0.44 * H, 0.66 * H
    _soft_shadow(ctx, x0, x0 + P, base, base - top, env)
    _box(ctx, x0, top, P, base - top, env, WALL)
    # gạch xếp: hàng ngang và mạch dọc so le
    for i in range(1, 9):
        y = top + i * (base - top) / 9
        _seg(ctx, (x0, y), (x0 + P, y), 1.5, _lit(env, WALL, False), outline=False)
        off = 0 if i % 2 else 45
        for xx in range(int(x0) + off, int(x0 + P), 90):
            _seg(ctx, (xx, y - (base - top) / 9), (xx, y), 1.2, _lit(env, WALL, False), outline=False)
    # cột gạch
    for xx in range(int(x0) + 30, int(x0 + P), 180):
        _poly(ctx, [(xx, top), (xx + 16, top), (xx + 16, base), (xx, base)], _c(env, shade(WALL, 1.08)), lw=1.2)
    # bệ đá và diềm ngói đầu tường (lượn sóng)
    _box(ctx, x0, base - 16, P, 16, env, STONE, rim=False)
    _poly(ctx, [(x0 - 6, top - 12), (x0 + P + 6, top - 12), (x0 + P + 6, top), (x0 - 6, top)],
          _c(env, TILE), lw=1.5)
    for xx in range(int(x0), int(x0 + P), 22):
        _circle(ctx, xx + 11, top - 12, 5, _c(env, TILE), outline=False)


def _gate(ctx, gx, H, env):
    wall_top, base = 0.44 * H, 0.66 * H
    gw = 230
    body_top = wall_top - 110
    _soft_shadow(ctx, gx - gw / 2, gx + gw / 2, base, wall_top - body_top + 40, env)
    _box(ctx, gx - gw / 2, body_top, gw, wall_top - body_top + 6, env, RED)
    _seg(ctx, (gx - gw / 2 + 4, body_top + 6), (gx + gw / 2 - 4, body_top + 6), 3,
         _c(env, GOLD), outline=False)
    # vòm cổng và hai cánh cửa gỗ có đinh
    ax, aw = gx - 44, 88
    arch = [(ax, base - 2), (ax, base - 66)]
    _poly(ctx, [(ax, base - 2), (ax, base - 70), (gx, base - 96), (ax + aw, base - 70), (ax + aw, base - 2)],
          _c(env, GATE_DARK), outline=False)
    for dx in (-22, 22):
        _poly(ctx, [(gx + dx - 20, base - 4), (gx + dx + 20, base - 4), (gx + dx + 20, base - 68),
                    (gx + dx - 20, base - 68)], _c(env, WOOD), lw=1.2)
        for yy in (base - 60, base - 40, base - 20):
            _circle(ctx, gx + dx, yy, 2, _c(env, GOLD), outline=False)
    _roof(ctx, gx, body_top + 6, gw + 60, 40, env)
    _roof(ctx, gx, body_top - 40, gw - 70, 34, env)
    _roof(ctx, gx, body_top - 78, 90, 26, env)


def _stall(ctx, x, base, H, env, t):
    w = 150
    _soft_shadow(ctx, x - w / 2, x + w / 2, base, 120, env)
    for px in (x - w / 2 + 6, x + w / 2 - 6):
        _seg(ctx, (px, base - 120), (px, base), 6, _c(env, WOOD))
    n = 5
    for i in range(n):
        x1 = x - w / 2 + i * w / n
        col = AWN_A if i % 2 == 0 else AWN_B
        _poly(ctx, [(x1, base - 120), (x1 + w / n, base - 120),
                    (x1 + w / n + 4, base - 138), (x1 + 4, base - 138)], _c(env, col))
        # mép vải lượn xuống
        _circle(ctx, x1 + w / n * 0.5 + 2, base - 120, 6, _c(env, col), outline=False)
    # vải treo hai bên
    _poly(ctx, [(x - w / 2 + 14, base - 96), (x - w / 2 + 26, base - 96), (x - w / 2 + 26, base - 66),
                (x - w / 2 + 14, base - 66)], _c(env, AWN_A), lw=1.0)
    _poly(ctx, [(x + w / 2 - 26, base - 96), (x + w / 2 - 14, base - 96), (x + w / 2 - 14, base - 66),
                (x + w / 2 - 26, base - 66)], _c(env, AWN_B), lw=1.0)
    _poly(ctx, [(x - w / 2, base - 52), (x + w / 2, base - 52), (x + w / 2, base - 42),
                (x - w / 2, base - 42)], _c(env, WOOD))
    for i, col in enumerate(((0.92, 0.50, 0.20), (0.40, 0.62, 0.30), (0.85, 0.75, 0.30))):
        _circle(ctx, x - 40 + i * 40, base - 56, 7, _c(env, col), lw=1.5)
    # giỏ và vại đất đặt dưới quầy
    _poly(ctx, [(x - w / 2 - 22, base - 6), (x - w / 2 - 6, base - 6), (x - w / 2 - 8, base - 26),
                (x - w / 2 - 20, base - 26)], _c(env, (0.62, 0.45, 0.25)), lw=1.2)
    _circle(ctx, x + w / 2 + 14, base - 16, 12, _c(env, (0.55, 0.30, 0.18)), lw=1.5)
    if env["lantern"] > 0:
        lx, ly = x + w / 2 - 10, base - 112
        a = env["lantern"] * (0.7 + 0.3 * math.sin(t * 5 + x))
        _rgba(ctx, (1.0, 0.7, 0.3), 0.30 * a)
        ctx.arc(lx, ly, 30, 0, TAU); ctx.fill()
        _circle(ctx, lx, ly, 8, (1.0, 0.82, 0.4), outline=False)


def _mid(ctx, W, H, t, cam, env):
    off = -cam * PX_PER_M * PARALLAX["mid"]
    P = int(PERIOD["mid"])
    _poly(ctx, [(0, 0.66 * H), (W, 0.66 * H), (W, 0.80 * H), (0, 0.80 * H)],
          _c(env, ROAD), outline=False)
    for x0 in range(0, W + 1, 60):   # sỏi lát đường
        _seg(ctx, (x0, 0.74 * H), (x0 + 30, 0.74 * H), 1.5, _lit(env, ROAD, False), outline=False)
    tiles = _tiles(W, P, off)
    for x0 in tiles:
        _wall_seg(ctx, x0, H, env, P)
    for x0 in tiles:
        _gate(ctx, x0 + P / 2, H, env)
    for x0 in tiles:
        for sx in (x0 + 150, x0 + 1000):
            _stall(ctx, sx, 0.70 * H, H, env, t)


# ---------------------------------------------------------------- near
def _leaf(ctx, x, y, d, length, env, bend):
    """Lá tre thon dài, cong nhẹ: hai đường cong bao quanh một trục."""
    tip = (x + d * length, y - length * 0.45 + bend)
    c1 = (x + d * length * 0.35, y - length * 0.22 - bend * 0.4)
    c2 = (x + d * length * 0.7, y - length * 0.05 + bend * 0.2)
    ctx.move_to(x, y)
    ctx.curve_to(c1[0], c1[1] - 6, c2[0], c2[1] - 2, tip[0], tip[1])
    ctx.curve_to(c2[0], c2[1] + 4, c1[0], c1[1] + 6, x + d * 4, y + 5)
    ctx.close_path()
    _rgba(ctx, _c(env, LEAF)); ctx.fill_preserve()
    ctx.set_line_width(1.2); _rgba(ctx, OUTLINE); ctx.stroke()
    _seg(ctx, (x, y), (x + d * length * 0.6, y - length * 0.2 + bend * 0.2), 0.8,
         _lit(env, LEAF, True), outline=False)


def _bamboo(ctx, x, H, env, t, seed):
    base = 0.97 * H
    _soft_shadow(ctx, x - 60, x + 60, base, 300, env)
    for j in range(seed[1]):
        sx = x + (j - 2) * 14
        h = (320 + 60 * ((j * 37 + int(seed[0] * 10)) % 4)) * H / 720.0
        sway = 10 * math.sin(t * 1.3 + j)
        top = (sx + sway, base - h)
        _seg(ctx, (sx, base), top, 8, _c(env, STEM))
        _seg(ctx, (sx + 2, base), (top[0] + 2, top[1]), 2, _lit(env, STEM, True), outline=False)
        for k in range(int(h / 60)):   # mắt tre
            yy = base - k * 60 - 20
            _seg(ctx, (sx - 4, yy), (sx + 4, yy), 1.5, _c(env, shade(STEM, 0.7)), outline=False)
        for k in range(3):
            yy = base - h * (0.45 + 0.18 * k)
            d = 1 if (j + k) % 2 == 0 else -1
            yy_sway = yy - sway * 0.2 * (k + 1)
            _leaf(ctx, sx, yy_sway, d, 70 - 8 * k, env, 4 + k * 2)


def _stone_post(ctx, x, H, env):
    base = 0.95 * H
    _soft_shadow(ctx, x - 30, x + 30, base, 150, env)
    _box(ctx, x - 20, base - 150, 40, 150, env, STONE)
    _poly(ctx, [(x - 30, base - 150), (x + 30, base - 150), (x + 22, base - 166), (x - 22, base - 166)],
          _c(env, shade(STONE, 0.9)))


def _near(ctx, W, H, t, cam, env):
    off = -cam * PX_PER_M * PARALLAX["near"]
    P = int(PERIOD["near"])
    _poly(ctx, [(0, 0.90 * H), (W, 0.90 * H), (W, H), (0, H)], _c(env, GRASS), outline=False)
    for x0 in _tiles(W, 36, 0):   # cỏ hai màu, có cụm cao thấp
        k = (int(x0) // 36) % 3
        y = 0.90 * H - 2 - 3 * k
        sway = 2 * math.sin(t * 2 + x0)
        _seg(ctx, (x0, 0.90 * H), (x0 + 4 + sway, y), 2.5, _c(env, shade(GRASS, 0.8)), outline=False)
        _seg(ctx, (x0 + 6, 0.90 * H), (x0 + 10 - sway, y + 3), 2, _c(env, shade(GRASS, 1.1)), outline=False)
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
