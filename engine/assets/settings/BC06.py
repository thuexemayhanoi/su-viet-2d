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
CLOUDS = [(_RNG.random(), _RNG.uniform(0.08, 0.32), _RNG.uniform(0.7, 1.2)) for _ in range(6)]
STARS = [(_RNG.random(), _RNG.uniform(0.02, 0.42), _RNG.uniform(0.6, 1.6)) for _ in range(50)]
BAMBOO_SEEDS = [(_RNG.uniform(0.0, 1.0), _RNG.randint(4, 5)) for _ in range(12)]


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
    return _c(env, rgb if lit else shade(rgb, 0.70))


def _box(ctx, x, y, w, h, env, rgb, rim=True):
    """Khối: mặt sáng, dải tối hẹp ở mép xa nguồn sáng, viền sáng ở mép gần nguồn."""
    _poly(ctx, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], _c(env, rgb))
    dw = min(w * 0.28, 22)
    xs = x + w - dw if env["lit_left"] else x
    _poly(ctx, [(xs, y), (xs + dw, y), (xs + dw, y + h), (xs, y + h)], _lit(env, rgb, False), outline=False)
    if rim:
        rx = x if env["lit_left"] else x + w - 2
        _seg(ctx, (rx + 1, y), (rx + 1, y + h), 2, _c(env, mix(rgb, (1, 1, 0.9), 0.35)), outline=False)


def _soft_shadow(ctx, x0, x1, yb, h, env):
    dx, dy = env["sdx"] * h * 0.5, env["dyp"] * h
    g = cairo.LinearGradient(0, yb, 0, yb + dy + 6)
    g.add_color_stop_rgba(0, *_c(env, SHADOW), 0.6)
    g.add_color_stop_rgba(1, *_c(env, SHADOW), 0.0)
    ctx.move_to(x0, yb); ctx.line_to(x1, yb)
    ctx.line_to(x1 + dx, yb + dy); ctx.line_to(x0 + dx, yb + dy + 6)
    ctx.close_path()
    ctx.set_source(g); ctx.fill()


def _cloud(ctx, x, y, s, col):
    sh = shade(col, 0.88)
    ctx.new_path()
    ctx.arc(x, y, 26 * s, 0, TAU); ctx.new_sub_path()
    ctx.arc(x + 30 * s, y - 12 * s, 34 * s, 0, TAU); ctx.new_sub_path()
    ctx.arc(x + 64 * s, y, 24 * s, 0, TAU); ctx.new_sub_path()
    ctx.arc(x + 32 * s, y + 4 * s, 26 * s, 0, TAU)
    _rgba(ctx, col); ctx.fill()
    ctx.save()
    ctx.rectangle(x - 40 * s, y + 6 * s, 160 * s, 40 * s); ctx.clip()
    ctx.arc(x + 32 * s, y - 10 * s, 36 * s, 0, TAU); ctx.new_sub_path()
    ctx.arc(x + 64 * s, y - 4 * s, 26 * s, 0, TAU); ctx.new_sub_path()
    ctx.arc(x, y - 4 * s, 28 * s, 0, TAU)
    _rgba(ctx, sh, 0.0); ctx.new_path()
    ctx.restore()
    _seg(ctx, (x - 8 * s, y + 16 * s), (x + 76 * s, y + 16 * s), 4 * s, sh, outline=False)


def _roof(ctx, cx, y, w, h, env):
    """Mái ngói cong, đầu đao vút, bờ nóc, hàng ngói và đường diềm mái."""
    col = _c(env, TILE)
    e = 26
    ctx.move_to(cx - w / 2 - e, y - 14)
    ctx.curve_to(cx - w / 2 - 4, y + 2, cx - w * 0.36, y - h * 0.30, cx - w * 0.22, y - h)
    ctx.line_to(cx + w * 0.22, y - h)
    ctx.curve_to(cx + w * 0.36, y - h * 0.30, cx + w / 2 + 4, y + 2, cx + w / 2 + e, y - 14)
    ctx.curve_to(cx + w / 2 - 2, y + 14, cx - w / 2 + 2, y + 14, cx - w / 2 - e, y - 14)
    ctx.close_path()
    _rgba(ctx, col); ctx.fill_preserve()
    ctx.set_line_width(1.8); _rgba(ctx, OUTLINE); ctx.stroke()
    ctx.new_path()
    for i in range(1, 5):
        yy = y - h + i * h * 0.19
        k = 0.22 + 0.07 * i
        ctx.move_to(cx - w * k, yy); ctx.line_to(cx + w * k, yy)
    ctx.set_line_width(1); _rgba(ctx, _c(env, shade(TILE, 1.5))); ctx.stroke()
    _seg(ctx, (cx - w * 0.22, y - h), (cx + w * 0.22, y - h), 4, _c(env, shade(TILE, 1.8)))
    for sgn in (-1, 1):
        tx = cx + sgn * w * 0.22
        _poly(ctx, [(tx - 4, y - h + 2), (tx + sgn * 7, y - h - 16), (tx + 4, y - h + 2)],
              _c(env, shade(TILE, 1.3)), lw=1.2)
    _seg(ctx, (cx - w / 2 + 6, y + 8), (cx + w / 2 - 6, y + 8), 3, _lit(env, TILE, False), outline=False)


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
    for u, v, s in CLOUDS:
        x = ((u * W + t * 10 * s) % (W + 400)) - 200
        _cloud(ctx, x, v * H, s, env["cloud"])


def _ridge(ctx, W, H, off, base, amp, freq, phase, rgb, env):
    pts = [(-30, H)]
    for x in range(-30, W + 51, 32):
        u = (x - off) * freq + phase
        pts.append((x, base - amp * (0.6 + 0.4 * math.sin(u)) - amp * 0.3 * math.sin(u * 2.7 + 1.3)))
    pts.append((W + 50, H))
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
    for i in range(6):
        x = (i * 151 + t * 30) % W
        _seg(ctx, (x, top + 0.02 * H), (x + 40, top + 0.02 * H), 2,
             _c(env, mix(WATER, (1, 1, 1), 0.4)), outline=False)
    for x0 in _tiles(W, 260, off):
        k = int(abs(x0)) % 3
        _far_tree(ctx, x0 + 60, base - 20 - 8 * k, 0.9 + 0.15 * k, env)


def _wall_seg(ctx, x0, H, env, P, W):
    top, base = 0.44 * H, 0.66 * H
    _soft_shadow(ctx, max(x0, -20), min(x0 + P, W + 20), base, base - top, env)
    _box(ctx, x0, top, P, base - top, env, WALL)
    xa, xb = int(max(x0, -10)), int(min(x0 + P, W + 10))
    rh = (base - top) / 9
    ctx.new_path()
    for i in range(1, 9):
        y = top + i * rh
        ctx.move_to(xa, y); ctx.line_to(xb, y)
        off = 0 if i % 2 else 45
        s0 = int(x0) + off
        for xx in range(s0 + ((xa - s0) // 90) * 90, xb, 90):
            if xx >= xa:
                ctx.move_to(xx, y - rh); ctx.line_to(xx, y)
    ctx.set_line_width(1.3); _rgba(ctx, _lit(env, WALL, False)); ctx.stroke()
    s0 = int(x0) + 30
    for xx in range(s0 + ((xa - s0) // 180) * 180, xb, 180):
        _poly(ctx, [(xx, top), (xx + 16, top), (xx + 16, base), (xx, base)], _c(env, shade(WALL, 1.08)), lw=1.2)
    _box(ctx, x0, base - 16, P, 16, env, STONE, rim=False)
    _poly(ctx, [(x0 - 6, top - 12), (x0 + P + 6, top - 12), (x0 + P + 6, top), (x0 - 6, top)], _c(env, TILE), lw=1.5)
    ctx.new_path()
    for xx in range(xa - xa % 22, xb, 22):
        ctx.new_sub_path(); ctx.arc(xx + 11, top - 12, 5, math.pi, TAU)
    _rgba(ctx, _c(env, TILE)); ctx.fill()


def _lantern(ctx, x, y, env, t):
    _seg(ctx, (x, y - 14), (x, y - 6), 1.5, OUTLINE, outline=False)
    _circle(ctx, x, y + 4, 8, _c(env, (0.78, 0.18, 0.12)), lw=1.5)
    _seg(ctx, (x, y + 12), (x, y + 20), 2, _c(env, GOLD), outline=False)
    if env["lantern"] > 0:
        a = env["lantern"] * (0.7 + 0.3 * math.sin(t * 5 + x))
        _rgba(ctx, (1.0, 0.7, 0.3), 0.28 * a)
        ctx.arc(x, y + 4, 30, 0, TAU); ctx.fill()
        _circle(ctx, x, y + 4, 5, (1.0, 0.82, 0.4), outline=False)


def _gate(ctx, gx, H, env, t):
    wall_top, base = 0.44 * H, 0.66 * H
    gw = 250
    bt = wall_top - 130
    _soft_shadow(ctx, gx - gw / 2, gx + gw / 2, base, base - bt, env)
    _box(ctx, gx - gw / 2, bt, gw, base - bt, env, RED)
    # đài gạch chân cổng và đường gờ vàng
    _box(ctx, gx - gw / 2 - 8, base - 22, gw + 16, 22, env, STONE, rim=False)
    _seg(ctx, (gx - gw / 2 + 4, bt + 8), (gx + gw / 2 - 4, bt + 8), 3, _c(env, GOLD), outline=False)
    # cột và đấu củng dưới mái
    for px in (gx - gw / 2 + 12, gx + gw / 2 - 12):
        _poly(ctx, [(px - 7, bt + 10), (px + 7, bt + 10), (px + 7, base - 22), (px - 7, base - 22)],
              _c(env, shade(RED, 0.8)), lw=1.2)
    for i in range(5):
        bx = gx - 80 + i * 40
        _poly(ctx, [(bx - 10, bt + 10), (bx + 10, bt + 10), (bx + 6, bt + 22), (bx - 6, bt + 22)],
              _c(env, WOOD), lw=1)
    # vòm cổng + hai cánh cửa gỗ đóng đinh
    ax, aw = gx - 50, 100
    _poly(ctx, [(ax, base - 22), (ax, base - 84), (gx, base - 112), (ax + aw, base - 84), (ax + aw, base - 22)],
          _c(env, GATE_DARK))
    for dx in (-25, 25):
        _poly(ctx, [(gx + dx - 24, base - 24), (gx + dx + 24, base - 24), (gx + dx + 24, base - 84),
                    (gx + dx - 24, base - 84)], _c(env, WOOD), lw=1.2)
        for yy in (base - 74, base - 54, base - 34):
            _circle(ctx, gx + dx - 8 * (1 if dx > 0 else -1), yy, 2, _c(env, GOLD), outline=False)
    _seg(ctx, (gx, base - 24), (gx, base - 90), 2, OUTLINE, outline=False)
    for sx in (-1, 1):
        _lantern(ctx, gx + sx * 76, bt + 36, env, t)
    # ba tầng mái, càng lên càng nhỏ
    _roof(ctx, gx, bt + 14, gw + 80, 46, env)
    _box(ctx, gx - 70, bt - 56, 140, 46, env, RED)
    _roof(ctx, gx, bt - 40, gw - 40, 40, env)
    _roof(ctx, gx, bt - 86, 120, 28, env)


def _stall(ctx, x, base, H, env, t):
    w = 150
    _soft_shadow(ctx, x - w / 2, x + w / 2, base, 120, env)
    for px in (x - w / 2 + 6, x + w / 2 - 6):
        _seg(ctx, (px, base - 120), (px, base), 6, _c(env, WOOD))
    n = 5
    for i in range(n):
        x1 = x - w / 2 + i * w / n
        col = AWN_A if i % 2 == 0 else AWN_B
        _poly(ctx, [(x1, base - 120), (x1 + w / n, base - 120), (x1 + w / n + 4, base - 138), (x1 + 4, base - 138)], _c(env, col))
        _circle(ctx, x1 + w / n * 0.5 + 2, base - 120, 6, _c(env, col), outline=False)
    _poly(ctx, [(x - w / 2 + 14, base - 96), (x - w / 2 + 26, base - 96), (x - w / 2 + 26, base - 66),
                (x - w / 2 + 14, base - 66)], _c(env, AWN_A), lw=1.0)
    _poly(ctx, [(x + w / 2 - 26, base - 96), (x + w / 2 - 14, base - 96), (x + w / 2 - 14, base - 66),
                (x + w / 2 - 26, base - 66)], _c(env, AWN_B), lw=1.0)
    _poly(ctx, [(x - w / 2, base - 52), (x + w / 2, base - 52), (x + w / 2, base - 42), (x - w / 2, base - 42)], _c(env, WOOD))
    for i, col in enumerate(((0.92, 0.50, 0.20), (0.40, 0.62, 0.30), (0.85, 0.75, 0.30))):
        _circle(ctx, x - 40 + i * 40, base - 56, 7, _c(env, col), lw=1.5)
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
    _poly(ctx, [(0, 0.66 * H), (W, 0.66 * H), (W, 0.80 * H), (0, 0.80 * H)], _c(env, ROAD), outline=False)
    ctx.new_path()
    for x0 in range(0, W + 1, 60):
        ctx.move_to(x0, 0.74 * H); ctx.line_to(x0 + 30, 0.74 * H)
    ctx.set_line_width(1.5); _rgba(ctx, _lit(env, ROAD, False)); ctx.stroke()
    tiles = _tiles(W, P, off)
    for x0 in tiles:
        _wall_seg(ctx, x0, H, env, P, W)
    for x0 in tiles:
        if -200 < x0 + P / 2 < W + 200:
            _gate(ctx, x0 + P / 2, H, env, t)
    for x0 in tiles:
        for sx in (x0 + 150, x0 + 1000):
            if -120 < sx < W + 120:
                _stall(ctx, sx, 0.70 * H, H, env, t)


def _leaf(ctx, x, y, d, length, env, bend):
    tip = (x + d * length, y - length * 0.40 + bend)
    c1 = (x + d * length * 0.35, y - length * 0.30 - bend * 0.4)
    c2 = (x + d * length * 0.7, y - length * 0.15 + bend * 0.2)
    ctx.move_to(x, y)
    ctx.curve_to(c1[0], c1[1] - 7, c2[0], c2[1] - 4, tip[0], tip[1])
    ctx.curve_to(c2[0], c2[1] + 6, c1[0], c1[1] + 8, x + d * 4, y + 5)
    ctx.close_path()
    _rgba(ctx, _c(env, LEAF)); ctx.fill_preserve()
    ctx.set_line_width(1.2); _rgba(ctx, OUTLINE); ctx.stroke()


def _bamboo(ctx, x, H, env, t, seed):
    base = 0.97 * H
    _soft_shadow(ctx, x - 50, x + 50, base, 260, env)
    for j in range(seed[1]):
        sx = x + (j - 2) * 14
        h = (320 + 60 * ((j * 37 + int(seed[0] * 10)) % 4)) * H / 720.0
        sway = 10 * math.sin(t * 1.3 + j)
        top = (sx + sway, base - h)
        _seg(ctx, (sx, base), top, 8, _c(env, STEM))
        _seg(ctx, (sx + 2, base), (top[0] + 2, top[1]), 2, _lit(env, STEM, True), outline=False)
        ctx.new_path()
        for k in range(int(h / 60)):
            yy = base - k * 60 - 20
            ctx.move_to(sx - 4, yy); ctx.line_to(sx + 4, yy)
        ctx.set_line_width(1.5); _rgba(ctx, _c(env, shade(STEM, 0.7))); ctx.stroke()
        for k in range(3):
            yy = base - h * (0.50 + 0.17 * k) - sway * 0.2 * (k + 1)
            d = 1 if (j + k) % 2 == 0 else -1
            _leaf(ctx, sx, yy, d, 66 - 8 * k, env, 4 + k * 2)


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
    y0 = 0.90 * H
    for col, dx, f in ((shade(GRASS, 0.8), 0, 0.8), (shade(GRASS, 1.1), 6, 1.1)):
        ctx.new_path()
        for x0 in range(0, W + 36, 36):
            k = (x0 // 36) % 3
            sw = 2 * math.sin(t * 2 + x0)
            ctx.move_to(x0 + dx, y0); ctx.line_to(x0 + dx + 4 + sw * f, y0 - 2 - 3 * k)
        ctx.set_line_width(2.5); _rgba(ctx, _c(env, col)); ctx.stroke()
    for x0 in _tiles(W, P, off):
        for dx, seed_i in ((120, 0), (820, 1)):
            x = x0 + dx
            if x < 0.10 * W or x > 0.90 * W:
                if -80 < x < W + 80:
                    _bamboo(ctx, x, H, env, t, BAMBOO_SEEDS[(int(abs(x0) // P) * 2 + seed_i) % len(BAMBOO_SEEDS)])
        xs = x0 + 500
        if (xs < 0.14 * W or xs > 0.86 * W) and -50 < xs < W + 50:
            _stone_post(ctx, xs, H, env)


_DRAWERS = {"sky": _sky, "far": _far, "mid": _mid, "near": _near}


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
