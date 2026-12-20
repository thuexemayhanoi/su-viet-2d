# -*- coding: utf-8 -*-
"""BC24 - Kinh đô Hoa Lư (phim P14, ban ngày, phong cách thành).

Cắt giấy 2D bằng cairo, có viền nâu sẫm. Khung W x H px. cam_x tính bằng mét,
1 m = H/10 px. Thị sai: far 5%, mid 25%, near 100%. Lớp near để trống 40-90% chiều cao giữa.
Chỉ dùng cairo, math, random.Random(seed) cố định. Không đọc file, không mạng.
"""
import math
import random
import cairo
from engine.rig import _poly, _circle, _seg, hex2rgb, shade, mix, OUTLINE

META = {"id": "BC24", "ten": "Kinh đô Hoa Lư", "layers": ["sky", "far", "mid", "near"]}

PAR = {"far": 0.05, "mid": 0.25, "near": 1.0}
HORIZON = 0.55
RIVER = (0.57, 0.64)
GROUND_Y = 0.64
KIT_RED, KIT_GOLD = "#B71C1C", "#FFC107"

STONE = "#A89E8C"
WOOD_RED = "#6B2A1E"
TILE = "#4A3A34"
CREAM = "#E9DCC0"
SHADOW_HEX = "#1E1410"

TOD = {
    "dawn": dict(top="#2E3A66", bot="#F2A679", sun=(0.12, 0.52), sun_col="#FFC48A", sun_on=True,
                 fog="#D9A38A", tint="#5A4A7A", tint_a=0.08, sdir=1, slen=1.6, amb=0.72),
    "morning": dict(top="#7FB8E0", bot="#EAF4F2", sun=(0.20, 0.22), sun_col="#FFF1C4", sun_on=True,
                    fog="#C9DCE0", tint="#FFFFFF", tint_a=0.0, sdir=1, slen=0.9, amb=1.0),
    "noon": dict(top="#4D9BD6", bot="#D8EEF6", sun=(0.50, 0.06), sun_col="#FFFBE6", sun_on=True,
                 fog="#D5E9EE", tint="#FFFFFF", tint_a=0.0, sdir=1, slen=0.25, amb=1.0),
    "dusk": dict(top="#4A3A6E", bot="#F07A4A", sun=(0.90, 0.50), sun_col="#FF9A4A", sun_on=True,
                 fog="#E0856A", tint="#6A3A5A", tint_a=0.08, sdir=-1, slen=1.8, amb=0.74),
    "night": dict(top="#0E1830", bot="#2A3A5E", sun=(0.80, 0.18), sun_col="#DDE6FF", sun_on=False,
                  fog="#2E3F63", tint="#101A38", tint_a=0.4, sdir=-1, slen=0.0, amb=0.38),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _fill(ctx, rgb, a=1.0):
    _c(ctx, rgb, a)
    ctx.fill()


def _vis(x, half, W):
    return x + half >= -20 and x - half <= W + 20


def _rect(ctx, x, y, w, h, rgb, a=1.0, outline=False):
    if a < 1.0:
        ctx.rectangle(x, y, w, h)
        _fill(ctx, rgb, a)
    else:
        _poly(ctx, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], rgb, outline=outline, lw=1.6)


def _ell(ctx, x, y, rx, ry, rgb, a=1.0, outline=False):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, math.tau)
    ctx.restore()
    if outline:
        _c(ctx, rgb, a); ctx.fill_preserve()
        ctx.set_line_width(1.6); _c(ctx, OUTLINE); ctx.stroke()
    else:
        _fill(ctx, rgb, a)


def _env(cfg):
    e = {k: cfg[k] for k in ("sun", "sdir", "slen", "amb", "sun_on", "tint_a")}
    for k in ("top", "bot", "sun_col", "fog", "tint"):
        e[k] = hex2rgb(cfg[k])
    return e


def _rep(off, P):
    base = -(off % P)
    return [base + k * P for k in (0, 1, 2)]


def _cast(ctx, x0, x1, yb, h, env):
    """Bóng đổ theo hướng nắng và bóng tiếp xúc dưới chân."""
    sc = hex2rgb(SHADOW_HEX)
    _ell(ctx, (x0 + x1) / 2, yb + 2, (x1 - x0) / 2 + 4, 4 + h * 0.03, sc, 0.35)
    if env["slen"] <= 0:
        return
    dx = env["sdir"] * env["slen"] * h * 0.45
    dy = h * 0.05
    ctx.move_to(x0, yb); ctx.line_to(x1, yb); ctx.line_to(x1 + dx, yb + dy); ctx.line_to(x0 + dx, yb + dy)
    ctx.close_path()
    _fill(ctx, sc, 0.28)


def _tint(ctx, W, H, env):
    if env["tint_a"] > 0:
        _rect(ctx, 0, 0, W, H, env["tint"], env["tint_a"])


def _sky(ctx, W, H, t, env):
    g = cairo.LinearGradient(0, 0, 0, H * HORIZON + 0.1 * H)
    g.add_color_stop_rgb(0, *env["top"])
    g.add_color_stop_rgb(1, *env["bot"])
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()
    sx, sy = env["sun"][0] * W, env["sun"][1] * H
    if env["sun_on"]:
        rg = cairo.RadialGradient(sx, sy, 0, sx, sy, H * 0.32)
        rg.add_color_stop_rgba(0, *env["sun_col"], 0.9)
        rg.add_color_stop_rgba(1, *env["sun_col"], 0.0)
        ctx.set_source(rg)
        ctx.rectangle(0, 0, W, H)
        ctx.fill()
        _circle(ctx, sx, sy, H * 0.04, env["sun_col"], outline=False)
    else:
        _circle(ctx, sx, sy, H * 0.03, (0.88, 0.90, 0.98), outline=False)
        rng = random.Random(1405)
        for _ in range(30):
            x, y = rng.random() * W, rng.random() * H * 0.45
            _ell(ctx, x, y, 1.2, 1.2, (0.95, 0.96, 1.0), 0.5 + 0.5 * rng.random())
    rng = random.Random(1402)
    cloud_col = mix(env["sun_col"], (1, 1, 1), 0.4)
    for i in range(5):
        u, v, s = rng.random(), 0.08 + 0.25 * rng.random(), 0.7 + 0.8 * rng.random()
        x = (u * W + t * 8 * (0.5 + i * 0.1)) % (1.3 * W) - 0.15 * W
        y = v * H
        for dx, dy, r in ((0, 0, 26), (30, -8, 32), (62, 0, 24)):
            _ell(ctx, x + dx * s, y + dy * s, r * s, r * 0.55 * s, cloud_col, 0.85)


def _karst(ctx, x, yb, w, h, col, dark, lit_left):
    x0, x1 = x - w / 2, x + w / 2
    top = (x + w * (0.06 if lit_left else -0.06), yb - h)
    ctx.move_to(x0, yb)
    ctx.curve_to(x0 + w * 0.05, yb - h * 0.45, x0 + w * 0.22, yb - h * 0.9, top[0], top[1])
    ctx.curve_to(x1 - w * 0.22, yb - h * 0.9, x1 - w * 0.05, yb - h * 0.45, x1, yb)
    ctx.close_path()
    _fill(ctx, col)
    ctx.move_to(top[0], top[1])
    if lit_left:
        ctx.curve_to(x1 - w * 0.22, yb - h * 0.9, x1 - w * 0.05, yb - h * 0.45, x1, yb)
        ctx.line_to(x + w * 0.02, yb)
    else:
        ctx.curve_to(x0 + w * 0.22, yb - h * 0.9, x0 + w * 0.05, yb - h * 0.45, x0, yb)
        ctx.line_to(x - w * 0.02, yb)
    ctx.close_path()
    _fill(ctx, dark)


def _far(ctx, W, H, off, env):
    P = 2.0 * W
    rng = random.Random(1401)
    feats = [(rng.random(), 0.20 + 0.22 * rng.random(), 0.07 + 0.08 * rng.random()) for _ in range(16)]
    yb = HORIZON * H + 0.02 * H
    col = mix(hex2rgb("#7E8FA6"), env["fog"], 0.45)
    dark = shade(col, 0.82)
    lit_left = env["sdir"] > 0
    for sh in _rep(off * PAR["far"], P):
        for u, hf, wf in feats:
            x = u * P + sh
            if _vis(x, wf * W * 0.7, W):
                _karst(ctx, x, yb, wf * W * 1.4, hf * H, col, dark, lit_left)


def _river(ctx, W, H, off, env):
    top, bot = RIVER[0] * H, RIVER[1] * H
    x0, x1 = -W, 2 * W
    ctx.move_to(x0, top)
    ctx.curve_to(0.3 * W, top - 0.02 * H, 0.6 * W, top + 0.02 * H, x1, top + 0.005 * H)
    ctx.line_to(x1, bot)
    ctx.curve_to(0.6 * W, bot + 0.01 * H, 0.3 * W, bot - 0.012 * H, x0, bot + 0.005 * H)
    ctx.close_path()
    water_a = mix(env["fog"], hex2rgb("#4F7A80"), 0.6)
    g = cairo.LinearGradient(0, top, 0, bot)
    g.add_color_stop_rgb(0, *mix(water_a, env["top"], 0.3))
    g.add_color_stop_rgb(1, *water_a)
    ctx.set_source(g)
    ctx.fill()
    rng = random.Random(1403)
    _c(ctx, mix(water_a, (1, 1, 1), 0.45))
    ctx.set_line_width(1.2)
    for _ in range(12):
        x = rng.random() * 2 * W - W
        y = top + rng.random() * (bot - top)
        ctx.move_to(x - 18, y); ctx.line_to(x + 18, y)
    ctx.stroke()


def _tree(ctx, x, yb, s, env, seed):
    """Cây đa: thân nâu viền đậm, tán nhiều cụm lá sáng tối theo nguồn sáng."""
    rng = random.Random(seed)
    trunk = shade(hex2rgb("#5A4A3A"), env["amb"])
    _cast(ctx, x - 30 * s, x + 30 * s, yb, 110 * s, env)
    _seg(ctx, (x, yb), (x + 4 * s, yb - 60 * s), 10 * s, trunk)
    leaf = mix(hex2rgb("#3F6A3A"), env["fog"], 0.15)
    leaf = shade(leaf, 0.5 + 0.5 * env["amb"])
    lit = env["sdir"] > 0
    for i in range(5):
        cx = x + (rng.random() - 0.5) * 90 * s
        cy = yb - (90 + rng.random() * 40) * s
        r = (22 + rng.random() * 14) * s
        _circle(ctx, cx, cy, r, shade(leaf, 0.85 + 0.2 * rng.random()))
        sx = -1 if lit else 1
        _circle(ctx, cx + sx * r * 0.3, cy - r * 0.3, r * 0.45, mix(leaf, (1, 1, 0.8), 0.25), outline=False)
        _circle(ctx, cx - sx * r * 0.35, cy + r * 0.4, r * 0.4, shade(leaf, 0.7), outline=False)


def _bamboo(ctx, x, yb, n, hgt, env, seed):
    rng = random.Random(seed)
    col = shade(hex2rgb("#5C7F3A"), env["amb"])
    dk = shade(col, 0.8)
    for i in range(n):
        bx = x + i * 7 + rng.random() * 3
        h = hgt * (0.8 + 0.3 * rng.random())
        _seg(ctx, (bx, yb), (bx + rng.random() * 4 - 2, yb - h), 4.5, col)
        for j in range(2):
            ny = yb - h * (0.35 + 0.25 * j)
            _seg(ctx, (bx - 9, ny - 10), (bx, ny), 2.4, dk, outline=False)
            _seg(ctx, (bx + 9, ny - 14), (bx, ny), 2.4, dk, outline=False)


def _mid(ctx, W, H, off, env, t):
    P = 2.0 * W
    gy = RIVER[1] * H
    base_col = hex2rgb("#6E7F48")
    g = cairo.LinearGradient(0, gy, 0, H)
    g.add_color_stop_rgb(0, *shade(base_col, env["amb"] * 0.9))
    g.add_color_stop_rgb(1, *shade(base_col, env["amb"] * 0.75))
    ctx.rectangle(-W, gy, 3 * W, H - gy)
    ctx.set_source(g)
    ctx.fill()
    _river(ctx, W, H, off * PAR["mid"], env)
    sh_list = _rep(off * PAR["mid"], P)
    for k, sh in enumerate(sh_list):
        for j, (u, sc) in enumerate(((0.05, 1.2), (0.28, 1.0), (0.86, 1.1), (1.10, 0.9), (1.62, 1.3))):
            x = u * W + sh * 0.5
            if _vis(x, 80 * sc, W):
                _tree(ctx, x, gy + 0.03 * H, sc, env, 1406 + j)
        for j, u in enumerate((0.12, 1.52)):
            x = u * W + sh * 0.5
            if _vis(x, 30, W):
                _bamboo(ctx, x, gy + 0.05 * H, 4, 0.22 * H, env, 1500 + j)
    for sh in sh_list:
        cx = 0.5 * W + sh * 0.5
        if _vis(cx, 0.45 * W, W):
            _citadel(ctx, cx, W, H, env, t)
    _tint(ctx, W, H, dict(env, tint_a=env["tint_a"] * 0.5))


def _roof(ctx, x, yb, w, h, env):
    """Mái ngói: mái cong đầu đao, nối vào đỉnh tường, có viền."""
    col = shade(hex2rgb(TILE), env["amb"])
    lit = env["sdir"] > 0
    x0, x1 = x - w / 2, x + w / 2
    ridge = yb - h
    pts = [(x0 - w * 0.12, yb - h * 0.15), (x0 + w * 0.10, ridge + h * 0.25),
           (x0 + w * 0.22, ridge), (x1 - w * 0.22, ridge), (x1 - w * 0.10, ridge + h * 0.25),
           (x1 + w * 0.12, yb - h * 0.15), (x1 - w * 0.05, yb), (x0 + w * 0.05, yb)]
    _poly(ctx, pts, col, lw=2.0)
    ss = shade(col, 0.7)
    if lit:
        _poly(ctx, [(x, ridge + 1), (x1 - w * 0.22, ridge), (x1 - w * 0.05, yb), (x, yb)], ss, outline=False)
    else:
        _poly(ctx, [(x0 + w * 0.22, ridge), (x, ridge + 1), (x, yb), (x0 + w * 0.05, yb)], ss, outline=False)
    _seg(ctx, (x0 + w * 0.2, ridge + 3), (x1 - w * 0.2, ridge + 3), 2.5, mix(col, (1, 1, 1), 0.15), outline=False)
    for k in (1, 2):   # hàng ngói
        yy = ridge + h * 0.3 * k
        _seg(ctx, (x0 + w * (0.08 + 0.03 * k), yy), (x1 - w * (0.08 + 0.03 * k), yy), 1, shade(col, 0.75), outline=False)


def _hall(ctx, x, yb, w, h, env):
    wood = shade(hex2rgb(WOOD_RED), env["amb"])
    wall = shade(hex2rgb(CREAM), env["amb"])
    stone = shade(hex2rgb(STONE), env["amb"])
    _cast(ctx, x - w / 2, x + w / 2, yb, h, env)
    _rect(ctx, x - w / 2 - 8, yb - h * 0.06, w + 16, h * 0.06, stone, outline=True)
    _rect(ctx, x - w * 0.42, yb - h * 0.5, w * 0.84, h * 0.5, wall, outline=True)
    sw = w * 0.18
    _rect(ctx, x + (w * 0.24 if env["sdir"] > 0 else -w * 0.42), yb - h * 0.5, sw, h * 0.5, shade(wall, 0.82))
    for i in range(5):
        px = x - w * 0.42 + i * w * 0.84 / 4
        _rect(ctx, px - 4, yb - h * 0.5, 8, h * 0.5, wood)
    _poly(ctx, [(x - w * 0.12, yb), (x - w * 0.12, yb - h * 0.3), (x + w * 0.12, yb - h * 0.3), (x + w * 0.12, yb)],
          shade(wood, 0.55), lw=1.5)
    _rect(ctx, x - w * 0.48, yb - h * 0.52, w * 0.96, 5, wood, outline=True)
    _roof(ctx, x, yb - h * 0.5, w * 1.2, h * 0.5, env)
    _lantern(ctx, x - w * 0.30, yb - h * 0.48, h * 0.06, env)
    _lantern(ctx, x + w * 0.30, yb - h * 0.48, h * 0.06, env)


def _lantern(ctx, x, y, r, env):
    red = shade(hex2rgb(KIT_RED), env["amb"])
    _seg(ctx, (x, y - r * 0.2), (x, y - r * 1.4), 1.5, (0.1, 0.07, 0.05), outline=False)
    _circle(ctx, x, y + r * 0.3, r, red, lw=1.5)
    _seg(ctx, (x - r * 0.7, y + r * 0.3), (x + r * 0.7, y + r * 0.3), 1, shade(red, 0.6), outline=False)


def _gate(ctx, x, yb, w, h, env):
    stone = shade(hex2rgb(STONE), env["amb"])
    wood = shade(hex2rgb(WOOD_RED), env["amb"])
    _cast(ctx, x - w / 2, x + w / 2, yb, h, env)
    _rect(ctx, x - w / 2, yb - h * 0.5, w, h * 0.5, stone, outline=True)
    for r in range(1, 4):
        _seg(ctx, (x - w / 2, yb - h * 0.5 * r / 4), (x + w / 2, yb - h * 0.5 * r / 4), 1,
             shade(stone, 0.72), outline=False)
    ctx.arc(x, yb, w * 0.22, math.pi, math.tau)
    ctx.close_path()
    _c(ctx, shade(hex2rgb(WOOD_RED), 0.4))
    ctx.fill_preserve(); ctx.set_line_width(1.5); _c(ctx, OUTLINE); ctx.stroke()
    _rect(ctx, x - w * 0.36, yb - h * 0.95, w * 0.72, h * 0.45, wood, outline=True)
    _roof(ctx, x, yb - h * 0.95, w * 1.35, h * 0.35, env)


def _banner(ctx, x, y, h, t, env):
    """Cờ đỏ viền vàng theo kit K15, có cột gỗ và đế."""
    red = hex2rgb(KIT_RED)
    gold = hex2rgb(KIT_GOLD)
    w = math.sin(t * 3.0) * 4
    _rect(ctx, x - 4, y + h - 3, 8, 3, shade(hex2rgb(STONE), env["amb"]), outline=True)
    _seg(ctx, (x, y), (x, y + h), 2.5, shade(hex2rgb(WOOD_RED), env["amb"]))
    ctx.move_to(x, y)
    ctx.curve_to(x + 14, y + w, x + 28, y - w, x + 40, y + w)
    ctx.line_to(x + 40, y + h * 0.5 + w)
    ctx.curve_to(x + 28, y + h * 0.5 - w, x + 14, y + h * 0.5 + w, x, y + h * 0.5)
    ctx.close_path()
    _c(ctx, shade(red, env["amb"])); ctx.fill_preserve()
    ctx.set_line_width(1.2); _c(ctx, OUTLINE); ctx.stroke()
    _seg(ctx, (x, y + h * 0.5 - 1), (x + 40, y + h * 0.5 + w - 1), 1.5, gold, outline=False)


def _stone_lamp(ctx, x, yb, h, env):
    st = shade(hex2rgb(STONE), env["amb"])
    _cast(ctx, x - h * 0.2, x + h * 0.2, yb, h, env)
    _rect(ctx, x - h * 0.2, yb - h * 0.15, h * 0.4, h * 0.15, st, outline=True)
    _rect(ctx, x - h * 0.07, yb - h * 0.6, h * 0.14, h * 0.45, shade(st, 0.9), outline=True)
    _rect(ctx, x - h * 0.16, yb - h * 0.8, h * 0.32, h * 0.2, mix(st, hex2rgb(KIT_GOLD), 0.25), outline=True)
    _poly(ctx, [(x - h * 0.24, yb - h * 0.8), (x + h * 0.24, yb - h * 0.8), (x, yb - h)], shade(st, 0.7), lw=1.5)


def _citadel(ctx, cx, W, H, env, t):
    gy = GROUND_Y * H
    wall_h = 0.10 * H
    span = 0.38 * W
    stone = shade(hex2rgb(STONE), env["amb"])
    # đường lát dẫn vào cổng
    _poly(ctx, [(cx - 0.05 * W, gy), (cx + 0.05 * W, gy), (cx + 0.16 * W, H), (cx - 0.16 * W, H)],
          shade(hex2rgb("#9B8C74"), env["amb"] * 0.95), outline=False)
    for i in range(1, 5):
        yy = gy + (H - gy) * (i / 5.0) ** 1.4
        k = (yy - gy) / (H - gy)
        _seg(ctx, (cx - (0.05 + 0.11 * k) * W, yy), (cx + (0.05 + 0.11 * k) * W, yy), 1, shade(stone, 0.7), outline=False)
    _hall(ctx, cx - 0.20 * W, gy - 0.02 * H, 0.16 * W, 0.24 * H, env)
    _hall(ctx, cx + 0.20 * W, gy - 0.02 * H, 0.15 * W, 0.22 * H, env)
    _hall(ctx, cx, gy - 0.09 * H, 0.20 * W, 0.32 * H, env)
    _cast(ctx, cx - span, cx + span, gy, wall_h, env)
    _rect(ctx, cx - span, gy - wall_h, 2 * span, wall_h, stone, outline=True)
    _rect(ctx, cx - span, gy - wall_h, 2 * span, wall_h * 0.18, mix(stone, (1, 1, 1), 0.12))
    ctx.set_line_width(1.2)
    for i in range(int(2 * span // 14)):
        _rect(ctx, cx - span + i * 14 + 2, gy - wall_h - 6, 8, 6, stone, outline=True)
    _gate(ctx, cx, gy, 0.12 * W, 0.17 * H, env)
    _gate(ctx, cx - span * 0.92, gy, 0.07 * W, 0.12 * H, env)
    _gate(ctx, cx + span * 0.92, gy, 0.07 * W, 0.12 * H, env)
    _stone_lamp(ctx, cx - 0.10 * W, gy + 0.03 * H, 0.07 * H, env)
    _stone_lamp(ctx, cx + 0.10 * W, gy + 0.03 * H, 0.07 * H, env)
    _banner(ctx, cx + 0.12 * W * 0.55 + 2, gy - 0.40 * H, 0.09 * H, t, env)
    _banner(ctx, cx - span * 0.92 + 0.02 * W, gy - 0.22 * H, 0.07 * H, t + 0.4, env)


def _near(ctx, W, H, off, env, t):
    P = 2.0 * W
    _bamboo(ctx, 0.02 * W, H, 5, 0.86 * H, env, 1407)
    _bamboo(ctx, 0.90 * W, H, 5, 0.86 * H, env, 1408)
    sway = math.sin(t * 1.4) * 4
    _ell(ctx, 0.07 * W + sway, 0.99 * H, 0.10 * W, 0.04 * H, shade(hex2rgb("#3F6A3A"), env["amb"]), 0.9)
    stone = shade(hex2rgb("#8C7B66"), env["amb"])
    grass = shade(hex2rgb("#4E6B34"), env["amb"])
    for sh in _rep(off * PAR["near"], P):
        rng = random.Random(1404)
        for i in range(12):
            x = (i / 12.0) * P + sh
            y = (0.93 + 0.05 * rng.random()) * H
            f = 0.9 + 0.2 * rng.random()
            if _vis(x, 0.1 * W, W):
                _poly(ctx, [(x, y), (x + 0.07 * W, y - 0.01 * H), (x + 0.085 * W, y + 0.02 * H),
                            (x + 0.01 * W, y + 0.03 * H)], shade(stone, f), lw=1.8)
        ctx.set_line_width(1.6)
        _c(ctx, grass)
        for i in range(28):
            x = rng.random() * P + sh
            y = (0.92 + 0.08 * rng.random()) * H
            hh = 12 + 6 * rng.random()
            if _vis(x, 6, W):
                for d in (-4, 0, 4):
                    ctx.move_to(x, y); ctx.line_to(x + d, y - hh)
        ctx.stroke()
    _tint(ctx, W, H, dict(env, tint_a=env["tint_a"] * 0.6))


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh Kinh đô Hoa Lư.

    layer: sky | far | mid | near | all. cam_x: độ lệch máy quay (m).
    tod: dawn | morning | noon | dusk | night. Lớp near để trống 40-90% chiều cao giữa.
    """
    cfg = TOD.get(tod, TOD["morning"])
    env = _env(cfg)
    off = cam_x * (H / 10.0)
    order = ["sky", "far", "mid", "near"] if layer == "all" else [layer]
    ctx.save()
    try:
        for name in order:
            if name == "sky":
                _sky(ctx, W, H, t, env)
            elif name == "far":
                _far(ctx, W, H, off, env)
                _tint(ctx, W, H, env)
            elif name == "mid":
                _mid(ctx, W, H, off, env, t)
            elif name == "near":
                _near(ctx, W, H, off, env, t)
    finally:
        ctx.restore()
