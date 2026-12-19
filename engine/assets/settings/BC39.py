# -*- coding: utf-8 -*-
"""BC39 - Điện Diên Hồng (Nội cảnh, phim P23, ban ngày).
Bối cảnh cắt giấy 2D bằng cairo: trời, núi và thành xa, điện chính và sân ở giữa, cột và cây cảnh ở tiền cảnh.
Thị sai: far 5%, mid 25%, near 100% của cam_x (quy đổi 55 px/m).
Lớp near để trống vùng giữa 40-90% chiều cao cho nhân vật."""
import math
import random
import cairo

META = {"id": "BC39", "ten": "Điện Diên Hồng", "layers": ["sky", "far", "mid", "near"]}

TAU = math.tau
OUT = (0.10, 0.07, 0.05)
PX_PER_M = 55.0
PARALLAX = {"far": 0.05, "mid": 0.25, "near": 1.0}
_RNG = random.Random(39)
CLOUDS = [(_RNG.random(), 0.06 + 0.22 * _RNG.random(), 0.035 + 0.02 * _RNG.random(), 0.6 + 0.8 * _RNG.random())
          for _ in range(5)]
STARS = [(_RNG.random(), 0.02 + 0.45 * _RNG.random(), _RNG.random()) for _ in range(60)]

TOD = {
    "dawn": dict(top=(0.93, 0.62, 0.52), bot=(0.99, 0.80, 0.55), sun=(0.12, 0.52), sun_c=(1.0, 0.60, 0.35),
                 sun_on=True, amb=0.80, side=-1, shadow=2.2, sh_a=0.28, tint=(1.0, 0.82, 0.65), ray=0.10),
    "morning": dict(top=(0.45, 0.70, 0.90), bot=(0.85, 0.93, 0.98), sun=(0.24, 0.20), sun_c=(1.0, 0.95, 0.80),
                    sun_on=True, amb=1.0, side=-1, shadow=1.1, sh_a=0.30, tint=(1, 1, 1), ray=0.06),
    "noon": dict(top=(0.36, 0.62, 0.92), bot=(0.78, 0.90, 0.98), sun=(0.50, 0.06), sun_c=(1, 1, 0.92),
                 sun_on=True, amb=1.0, side=0, shadow=0.25, sh_a=0.18, tint=(1, 1, 1), ray=0.0),
    "dusk": dict(top=(0.28, 0.20, 0.38), bot=(0.96, 0.52, 0.30), sun=(0.86, 0.50), sun_c=(1.0, 0.50, 0.25),
                 sun_on=True, amb=0.80, side=1, shadow=2.4, sh_a=0.36, tint=(1.0, 0.78, 0.62), ray=0.08),
    "night": dict(top=(0.03, 0.04, 0.10), bot=(0.12, 0.14, 0.26), sun=(0.80, 0.18), sun_c=(0.85, 0.90, 1.0),
                  sun_on=False, amb=0.42, side=0, shadow=0.0, sh_a=0.08, tint=(0.6, 0.7, 1.0), ray=0.0),
}


# ---------------------------------------------------------------- tiện ích
def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _sh(c, k):
    return tuple(max(0.0, min(1.0, v * k)) for v in c)


def _c(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _poly(ctx, pts, c, outline=True, lw=1.6):
    _path(ctx, pts)
    _c(ctx, c)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUT)
        ctx.stroke()
    else:
        ctx.fill()


def _rect(ctx, x, y, w, h, c, outline=True, lw=1.4):
    _poly(ctx, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], c, outline, lw)


def _seg(ctx, p, q, w, c, a=1.0):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(w)
    _c(ctx, c, a)
    ctx.move_to(*p)
    ctx.line_to(*q)
    ctx.stroke()


def _lit(c, S):
    cf = S["cfg"]
    k, tn = cf["amb"], cf["tint"]
    return (min(1.0, c[0] * k * tn[0]), min(1.0, c[1] * k * tn[1]), min(1.0, c[2] * k * tn[2]))


def _face(ctx, pts, S, k=1.0):
    """Mặt khuất đổ bóng: dải tối rõ ở cạnh xa nguồn sáng."""
    s = S["cfg"]["side"]
    if s == 0:
        return
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    if x1 - x0 < 1 or y1 - y0 < 1:
        return
    ctx.save()
    _path(ctx, pts)
    ctx.clip()
    if s < 0:
        g = cairo.LinearGradient(x0 + 0.5 * (x1 - x0), 0, x1, 0)
    else:
        g = cairo.LinearGradient(x1 - 0.5 * (x1 - x0), 0, x0, 0)
    g.add_color_stop_rgba(0, 0.12, 0.07, 0.10, 0.0)
    g.add_color_stop_rgba(1, 0.12, 0.07, 0.10, S["cfg"]["sh_a"] * 1.6 * k)
    ctx.set_source(g)
    ctx.rectangle(x0, y0, x1 - x0, y1 - y0)
    ctx.fill()
    ctx.restore()


def _cast(ctx, x0, x1, yb, S, L=160.0):
    """Bóng đổ dải sắc trên đất, hướng ngược nguồn sáng, có mép tối rõ."""
    cf = S["cfg"]
    if cf["shadow"] <= 0:
        return
    dx = -cf["side"] * cf["shadow"] * L * 0.5
    dy = 10 + 0.06 * abs(dx)
    ctx.save()
    _path(ctx, [(x0, yb), (x1, yb), (x1 + dx, yb + dy), (x0 + dx, yb + dy)])
    ctx.set_source_rgba(0.18, 0.10, 0.05, cf["sh_a"] * 1.8)
    ctx.fill()
    ctx.restore()


def _ox(S, layer):
    return S["cam"] * PX_PER_M * PARALLAX[layer]


# ---------------------------------------------------------------- trời
def _sky(ctx, S):
    W, H, cf = S["W"], S["H"], S["cfg"]
    top, bot = cf["top"], cf["bot"]
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *top)
    g.add_color_stop_rgb(0.55, *_mix(top, bot, 0.7))
    g.add_color_stop_rgb(1, *bot)
    ctx.rectangle(0, 0, W, H)
    ctx.set_source(g)
    ctx.fill()
    sx, sy = cf["sun"][0] * W, cf["sun"][1] * H
    m = min(W, H)
    if cf["sun_on"]:
        r = m * 0.22
        rg = cairo.RadialGradient(sx, sy, 0, sx, sy, r)
        sc = cf["sun_c"]
        rg.add_color_stop_rgba(0, sc[0], sc[1], sc[2], 0.9)
        rg.add_color_stop_rgba(0.3, sc[0], sc[1], sc[2], 0.3)
        rg.add_color_stop_rgba(1, sc[0], sc[1], sc[2], 0.0)
        ctx.arc(sx, sy, r, 0, TAU)
        ctx.set_source(rg)
        ctx.fill()
        ctx.arc(sx, sy, m * 0.035, 0, TAU)
        _c(ctx, sc)
        ctx.fill()
    else:
        for fx, fy, ph in STARS:
            a = 0.45 + 0.55 * math.sin(S["t"] * 2.0 + ph * TAU) ** 2
            ctx.arc(fx * W, fy * H, 1.3, 0, TAU)
            _c(ctx, (1, 1, 0.9), a)
            ctx.fill()
        ctx.arc(sx, sy, m * 0.04, 0, TAU)
        _c(ctx, (0.92, 0.94, 1.0))
        ctx.fill()
    cc = _mix((1, 1, 1), bot, 0.2)
    for fx, fy, sz, sp in CLOUDS:
        cx = ((fx + S["t"] * 0.004 * sp) % 1.0) * W * 1.2 - 0.1 * W
        cy = fy * H
        r = sz * H
        ctx.arc(cx - r * 0.9, cy + r * 0.2, r * 0.8, 0, TAU)
        ctx.arc(cx, cy, r, 0, TAU)
        ctx.arc(cx + r * 1.0, cy + r * 0.25, r * 0.7, 0, TAU)
        _c(ctx, _lit(cc, S), 0.82)
        ctx.fill()


# ---------------------------------------------------------------- xa
def _far(ctx, S):
    W, H, cf = S["W"], S["H"], S["cfg"]
    ctx.translate(-_ox(S, "far"), 0)
    haze = _mix(cf["bot"], (0.25, 0.22, 0.30), 0.45)
    hills = _mix(_lit((0.38, 0.40, 0.52), S), haze, 0.45)
    pts = []
    for i in range(-10, 111, 5):
        x = i / 100.0 * W
        y = 0.40 * H + 0.05 * H * math.sin(i * 0.23) + 0.03 * H * math.sin(i * 0.61 + 1.3)
        pts.append((x, y))
    pts += [(1.2 * W, 0.58 * H), (-0.2 * W, 0.58 * H)]
    _poly(ctx, pts, hills, outline=False)
    wall = _mix(_lit((0.62, 0.55, 0.44), S), haze, 0.35)
    _rect(ctx, -0.05 * W, 0.44 * H, 0.42 * W, 0.12 * H, wall, lw=1.0)
    for i in range(0, 14, 2):
        _rect(ctx, -0.05 * W + i * 0.03 * W, 0.42 * H, 0.012 * W, 0.02 * H, wall, lw=0.8)
    _rect(ctx, 0.36 * W, 0.34 * H, 0.10 * W, 0.22 * H, _sh(wall, 0.9), lw=1.2)
    _poly(ctx, [(0.35 * W, 0.34 * H), (0.47 * W, 0.34 * H), (0.41 * W, 0.28 * H)],
          _lit((0.30, 0.22, 0.18), S), lw=1.2)
    leaf = _mix(_lit((0.22, 0.34, 0.20), S), haze, 0.4)
    for i in range(-2, 22, 2):
        x = i * 0.05 * W + 0.02 * W * math.sin(i * 1.7)
        r = (0.025 + 0.012 * abs(math.sin(i * 2.3))) * H
        ctx.arc(x, 0.52 * H - r * 0.4, r, 0, TAU)
        _c(ctx, leaf)
        ctx.fill()


# ---------------------------------------------------------------- giữa
def _rays(ctx, S):
    """Dải sáng mờ từ nguồn sáng đi xuống, alpha thấp, chỉ một lượt fill."""
    W, H, cf = S["W"], S["H"], S["cfg"]
    sx, sy = cf["sun"][0] * W, cf["sun"][1] * H
    tx, ty = 0.5 * W, 0.56 * H
    a = cf["ray"]
    nx, ny = -(ty - sy), (tx - sx)
    n = math.hypot(nx, ny) or 1.0
    nx, ny = nx / n, ny / n
    w = 0.10 * W
    g = cairo.LinearGradient(sx, sy, tx, ty)
    g.add_color_stop_rgba(0, *cf["sun_c"], a)
    g.add_color_stop_rgba(1, *cf["sun_c"], 0.0)
    _path(ctx, [(sx + nx * 0.02 * W, sy + ny * 0.02 * W), (sx - nx * 0.02 * W, sy - ny * 0.02 * W),
                (tx - nx * w, ty - ny * w), (tx + nx * w, ty + ny * w)])
    ctx.set_source(g)
    ctx.fill()


def _mid(ctx, S):
    W, H, cf = S["W"], S["H"], S["cfg"]
    ctx.translate(-_ox(S, "mid"), 0)
    vy = 0.56 * H
    yard = _lit((0.74, 0.66, 0.52), S)
    _poly(ctx, [(0.0, 0.56 * H), (W, 0.56 * H), (1.1 * W, 0.94 * H), (-0.1 * W, 0.94 * H)], yard, outline=False)
    brick = _sh(yard, 0.82)
    for i in range(1, 4):
        y = vy + (H * 0.38) * (1 - 0.7 ** (i * 2)) / 0.3 * 0.3
        _seg(ctx, (0, y), (W, y), 1.0, brick, 0.6)
    for k in (-2, 0, 2):
        _seg(ctx, (0.5 * W, vy), (0.5 * W + k * 0.25 * W, 0.94 * H), 1.0, brick, 0.45)
    _trees(ctx, S)
    _hall(ctx, S)
    if cf["sun_on"] and cf["side"] != 0 and cf["ray"] > 0:
        _rays(ctx, S)
    if not cf["sun_on"] or cf["side"] == 1:
        for fx in (0.27, 0.73):
            rg = cairo.RadialGradient(fx * W, 0.30 * H, 0, fx * W, 0.30 * H, 0.09 * H)
            rg.add_color_stop_rgba(0, 1.0, 0.7, 0.3, 0.6)
            rg.add_color_stop_rgba(1, 1.0, 0.7, 0.3, 0.0)
            ctx.arc(fx * W, 0.30 * H, 0.09 * H, 0, TAU)
            ctx.set_source(rg)
            ctx.fill()


def _trees(ctx, S):
    """Đa cổ: thân rễ nhiều nhánh xoắn, tán lá nhiều cụm chồng lớp, bóng tán dưới."""
    W, H = S["W"], S["H"]
    trunk = _lit((0.30, 0.22, 0.14), S)
    trunk_hi = _sh(trunk, 1.4)
    leaf_d = _lit((0.16, 0.30, 0.16), S)
    leaf_l = _lit((0.30, 0.46, 0.22), S)
    for cx, sgn in ((0.06, 1), (0.94, -1)):
        bx = cx * W
        for j in range(3):
            x1 = bx + sgn * (j * 14 - 18)
            _seg(ctx, (bx + sgn * j * 10, 0.66 * H), (x1, 0.30 * H), 9, OUT, 0.9)
            _seg(ctx, (bx + sgn * j * 10, 0.66 * H), (x1, 0.30 * H), 6, trunk)
            _seg(ctx, (x1, 0.30 * H), (bx + sgn * (j * 14 - 40), 0.20 * H), 3, trunk_hi)
        for (ox, oy, r, c) in ((0, 0.20, 0.09, leaf_d), (-0.06, 0.25, 0.08, leaf_d),
                               (0.06, 0.26, 0.08, leaf_d), (0.0, 0.30, 0.10, leaf_d),
                               (-0.03, 0.17, 0.045, leaf_l), (0.04, 0.21, 0.04, leaf_l)):
            ctx.arc(bx + ox * W, oy * H, r * H, 0, TAU)
            _c(ctx, c)
            ctx.fill_preserve()
            _c(ctx, OUT)
            ctx.set_line_width(1.2)
            ctx.stroke()


def _hall(ctx, S):
    W, H, cf = S["W"], S["H"], S["cfg"]
    stone = _lit((0.66, 0.63, 0.58), S)
    wood = _lit((0.36, 0.20, 0.12), S)
    wood_d = _sh(wood, 0.45)
    gold = _lit((0.88, 0.68, 0.22), S)
    red = _lit((0.72, 0.12, 0.10), S)
    # bệ đá và bậc thềm
    _rect(ctx, 0.10 * W, 0.50 * H, 0.80 * W, 0.09 * H, stone)
    _face(ctx, [(0.10 * W, 0.50 * H), (0.90 * W, 0.50 * H), (0.90 * W, 0.59 * H), (0.10 * W, 0.59 * H)], S, 0.7)
    _rect(ctx, 0.40 * W, 0.585 * H, 0.20 * W, 0.02 * H, _sh(stone, 1.05))
    _rect(ctx, 0.37 * W, 0.605 * H, 0.26 * W, 0.02 * H, _sh(stone, 0.95))
    # lan can đá hai bên bậc
    for sx in (-1, 1):
        x = 0.5 * W + sx * 0.14 * W
        _seg(ctx, (x, 0.47 * H), (x, 0.60 * H), 3, _sh(stone, 0.9))
    # tường lùi, nội thất tối dần về phía trong
    _rect(ctx, 0.20 * W, 0.30 * H, 0.60 * W, 0.20 * H, wood_d, lw=1.2)
    rg = cairo.LinearGradient(0.40 * W, 0, 0.60 * W, 0)
    rg.add_color_stop_rgba(0, 0.05, 0.03, 0.02, 1.0)
    rg.add_color_stop_rgba(0.5, 0.10, 0.06, 0.04, 1.0)
    rg.add_color_stop_rgba(1, 0.05, 0.03, 0.02, 1.0)
    _path(ctx, [(0.40 * W, 0.32 * H), (0.60 * W, 0.32 * H), (0.60 * W, 0.50 * H), (0.40 * W, 0.50 * H)])
    ctx.set_source(rg)
    ctx.fill_preserve()
    ctx.set_line_width(1.0)
    _c(ctx, OUT)
    ctx.stroke()
    # bình phong bên trong và hoa đăng
    _rect(ctx, 0.42 * W, 0.36 * H, 0.16 * W, 0.12 * H, _sh(wood, 0.7), lw=1.0)
    _rect(ctx, 0.44 * W, 0.38 * H, 0.12 * W, 0.08 * H, _sh(gold, 0.55), lw=0.8)
    # thảm đỏ từ cửa tới ngai
    _poly(ctx, [(0.47 * W, 0.50 * H), (0.53 * W, 0.50 * H), (0.55 * W, 0.59 * H), (0.45 * W, 0.59 * H)],
          red, lw=1.0)
    # ngai vàng có lưng và tay ghế
    _rect(ctx, 0.465 * W, 0.40 * H, 0.07 * W, 0.10 * H, gold, lw=1.0)
    _rect(ctx, 0.46 * W, 0.37 * H, 0.08 * W, 0.04 * H, _sh(gold, 0.8), lw=1.0)
    _rect(ctx, 0.475 * W, 0.33 * H, 0.05 * W, 0.04 * H, _sh(gold, 0.7), lw=1.0)
    # lư hương hai bên
    for fx in (0.44, 0.56):
        _poly(ctx, [(fx * W - 0.008 * W, 0.47 * H), (fx * W + 0.008 * W, 0.47 * H),
                    (fx * W + 0.012 * W, 0.50 * H), (fx * W - 0.012 * W, 0.50 * H)], _sh(gold, 0.6), lw=1.0)
        _seg(ctx, (fx * W, 0.47 * H), (fx * W, 0.45 * H), 1.5, OUT)
    # đèn lồng treo
    for fx in (0.36, 0.64):
        _seg(ctx, (fx * W, 0.30 * H), (fx * W, 0.36 * H), 1.2, OUT)
        _poly(ctx, [(fx * W - 0.012 * W, 0.36 * H), (fx * W + 0.012 * W, 0.36 * H),
                    (fx * W + 0.015 * W, 0.42 * H), (fx * W - 0.015 * W, 0.42 * H)], red, lw=1.0)
        _seg(ctx, (fx * W - 0.012 * W, 0.37 * H), (fx * W + 0.012 * W, 0.37 * H), 1.0, gold)
    # cột
    for cx in (0.18, 0.28, 0.38, 0.62, 0.72, 0.82):
        x = cx * W - 0.011 * W
        _rect(ctx, x, 0.30 * H, 0.022 * W, 0.22 * H, wood, lw=1.4)
        _face(ctx, [(x, 0.30 * H), (x + 0.022 * W, 0.30 * H), (x + 0.022 * W, 0.52 * H), (x, 0.52 * H)], S, 1.0)
        _rect(ctx, x - 0.004 * W, 0.50 * H, 0.03 * W, 0.015 * H, stone, lw=1.0)
    # mái hai tầng, đao cong hai đầu
    roof = _lit((0.42, 0.34, 0.30), S)
    roof_hi = _sh(roof, 1.25)
    for (lift, span) in ((0.0, 1.0), (0.05, 0.84)):
        x0, x1 = 0.5 - 0.48 * span, 0.5 + 0.48 * span
        ctx.new_path()
        ctx.move_to(x0 * W, (0.30 - lift) * H)
        ctx.curve_to(x0 * W + 0.12 * W, (0.22 - lift) * H, (0.5 - 0.1 * span) * W, (0.12 - lift) * H, 0.5 * W, (0.10 - lift) * H)
        ctx.curve_to((0.5 + 0.1 * span) * W, (0.12 - lift) * H, x1 * W - 0.12 * W, (0.22 - lift) * H, x1 * W, (0.30 - lift) * H)
        ctx.curve_to(x1 * W - 0.05 * W, (0.27 - lift) * H, (0.5 + 0.12 * span) * W, (0.25 - lift) * H, 0.5 * W, (0.25 - lift) * H)
        ctx.curve_to((0.5 - 0.12 * span) * W, (0.25 - lift) * H, x0 * W + 0.05 * W, (0.27 - lift) * H, x0 * W, (0.30 - lift) * H)
        ctx.close_path()
        _c(ctx, roof)
        ctx.fill_preserve()
        ctx.set_line_width(1.8)
        _c(ctx, OUT)
        ctx.stroke()
        for i in range(1, 4):
            y = (0.12 - lift) * H + i * 0.04 * H
            _seg(ctx, (x0 * W + 0.06 * W, y + 0.06 * H), (x1 * W - 0.06 * W, y + 0.06 * H), 1.2, _sh(roof, 0.7), 0.8)
    _seg(ctx, (0.40 * W, 0.11 * H), (0.60 * W, 0.11 * H), 2.5, roof_hi, 0.8)
    for sx in (-1, 1):
        cx = 0.5 * W + sx * 0.035 * W
        _poly(ctx, [(cx - 0.012 * W, 0.12 * H), (cx, 0.03 * H), (cx + 0.012 * W, 0.12 * H)], gold, lw=1.2)
    # cờ rủ hai bên
    for fx, ph in ((0.33, 0.0), (0.67, 1.3)):
        sway = 0.006 * W * math.sin(S["t"] * 2.0 + ph)
        x = fx * W
        _poly(ctx, [(x - 0.018 * W, 0.28 * H), (x + 0.018 * W, 0.28 * H),
                    (x + 0.018 * W + sway, 0.50 * H), (x - 0.018 * W + sway, 0.50 * H)], red, lw=1.2)
        _seg(ctx, (x - 0.014 * W, 0.30 * H), (x - 0.014 * W + sway, 0.48 * H), 1.5, gold)
        _seg(ctx, (x + 0.014 * W, 0.30 * H), (x + 0.014 * W + sway, 0.48 * H), 1.5, gold)


# ---------------------------------------------------------------- gần
def _near(ctx, S):
    W, H, cf = S["W"], S["H"], S["cfg"]
    ctx.translate(-_ox(S, "near"), 0)
    base_y = 0.95 * H
    tile = _lit((0.80, 0.72, 0.58), S)
    _rect(ctx, -0.1 * W, 0.90 * H, 1.2 * W, 0.12 * H, tile, outline=False)
    for i in range(4):
        y = 0.90 * H + (i + 1) * 0.12 * H / 5.0
        _seg(ctx, (-0.1 * W, y), (1.1 * W, y), 1.2, _sh(tile, 0.75), 0.7)
    for k in (-2, 0, 2):
        _seg(ctx, (0.5 * W, 0.90 * H), (0.5 * W + k * 0.3 * W, H), 1.2, _sh(tile, 0.75), 0.6)
    wood = _lit((0.40, 0.22, 0.13), S)
    for x0 in (0.0, 0.93):
        x = x0 * W
        _cast(ctx, x + 0.012 * W, x + 0.07 * W, base_y, S, 180)
        _rect(ctx, x, 0.0, 0.07 * W, base_y, wood, lw=1.8)
        _face(ctx, [(x, 0), (x + 0.07 * W, 0), (x + 0.07 * W, base_y), (x, base_y)], S, 1.1)
        _rect(ctx, x - 0.006 * W, base_y - 0.03 * H, 0.082 * W, 0.03 * H, _lit((0.66, 0.63, 0.58), S))
    # đỉnh đồng bên trái
    bronze = _lit((0.55, 0.42, 0.20), S)
    cx, cy = 0.14 * W, 0.84 * H
    _cast(ctx, cx - 0.045 * W, cx + 0.045 * W, 0.92 * H, S, 90)
    _poly(ctx, [(cx - 0.045 * W, cy + 0.06 * H), (cx + 0.045 * W, cy + 0.06 * H),
                (cx + 0.03 * W, cy), (cx - 0.03 * W, cy)], bronze, lw=1.6)
    _rect(ctx, cx - 0.012 * W, cy - 0.04 * H, 0.024 * W, 0.04 * H, _sh(bronze, 0.9), lw=1.2)
    _face(ctx, [(cx - 0.045 * W, cy), (cx + 0.045 * W, cy), (cx + 0.045 * W, cy + 0.06 * H), (cx - 0.045 * W, cy + 0.06 * H)], S, 1.0)
    # chậu cây cảnh bên phải
    px, py = 0.88 * W, 0.80 * H
    pot = _lit((0.45, 0.28, 0.18), S)
    _cast(ctx, px - 0.04 * W, px + 0.04 * W, 0.92 * H, S, 70)
    _poly(ctx, [(px - 0.04 * W, py + 0.10 * H), (px + 0.04 * W, py + 0.10 * H),
                (px + 0.03 * W, py + 0.15 * H), (px - 0.03 * W, py + 0.15 * H)], pot, lw=1.4)
    leaf = _lit((0.20, 0.38, 0.18), S)
    for ox, oy, r in ((0, 0, 0.035), (-0.02, 0.01, 0.025), (0.025, -0.01, 0.028)):
        ctx.arc(px + ox * W, py + oy * H, r * H, 0, TAU)
        _c(ctx, leaf)
        ctx.fill_preserve()
        _c(ctx, OUT)
        ctx.set_line_width(1.2)
        ctx.stroke()


# ---------------------------------------------------------------- API
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC39. layer: sky|far|mid|near|all; tod: dawn|morning|noon|dusk|night."""
    if tod not in TOD:
        tod = "morning"
    S = {"W": float(W), "H": float(H), "t": float(t), "cam": float(cam_x), "cfg": TOD[tod], "tod": tod}
    fns = {"sky": _sky, "far": _far, "mid": _mid, "near": _near}
    order = ["sky", "far", "mid", "near"] if layer == "all" else [layer]
    for name in order:
        if name in fns:
            ctx.save()
            ctx.set_line_join(cairo.LINE_JOIN_ROUND)
            fns[name](ctx, S)
            ctx.restore()
