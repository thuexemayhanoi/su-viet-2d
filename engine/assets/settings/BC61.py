# -*- coding: utf-8 -*-
"""BC61 – Thành Đông Quan – Bồ Đề (preset: fortress, ban ngày/hoàng hôn/đêm).
Bối cảnh cắt giấy: tường thành Đông Quan (kiến trúc Minh, không chữ trên cờ),
gác cổng hai tầng, sông Hồng, thuyền, cọc bến và lau sậy Bồ Đề.
Chỉ dùng math, cairo và engine.rig. Không đọc file, không mạng, không random toàn cục."""
import math
import random
import cairo
from engine.rig import _poly, _circle, _seg, shade, mix, OUTLINE

META = {"id": "BC61", "ten": "Thành Đông Quan – Bồ Đề", "layers": ["sky", "far", "mid", "near"]}

PX_PER_M = 6.0
PARALLAX = {"far": 0.05, "mid": 0.25, "near": 1.0}
SEED = 61

TOD = {
    "dawn":    dict(top=(0.52, 0.60, 0.80), bot=(0.98, 0.80, 0.62), sun=(1.0, 0.72, 0.45),
                    sx=0.12, sy=0.44, light=(1.0, 0.86, 0.72), shadow=1.7, dim=0.9, night=False),
    "morning": dict(top=(0.42, 0.66, 0.90), bot=(0.84, 0.92, 0.99), sun=(1.0, 0.95, 0.75),
                    sx=0.25, sy=0.16, light=(1.0, 0.97, 0.90), shadow=0.9, dim=1.0, night=False),
    "noon":    dict(top=(0.30, 0.58, 0.90), bot=(0.72, 0.87, 0.98), sun=(1.0, 1.0, 0.92),
                    sx=0.50, sy=0.04, light=(1.0, 1.0, 0.97), shadow=0.35, dim=1.0, night=False),
    "dusk":    dict(top=(0.30, 0.26, 0.48), bot=(0.96, 0.52, 0.30), sun=(1.0, 0.55, 0.25),
                    sx=0.88, sy=0.40, light=(1.0, 0.72, 0.55), shadow=1.8, dim=0.85, night=False),
    "night":   dict(top=(0.04, 0.06, 0.14), bot=(0.14, 0.17, 0.30), sun=(0.82, 0.86, 0.95),
                    sx=0.72, sy=0.14, light=(0.55, 0.62, 0.85), shadow=0.8, dim=0.42, night=True),
}

BRICK = (0.60, 0.52, 0.42)
RED = (0.52, 0.16, 0.12)
ROOF = (0.20, 0.24, 0.27)
MUD = (0.55, 0.36, 0.24)
EARTH = (0.36, 0.26, 0.18)
GRASS = (0.36, 0.52, 0.25)
LEAF = (0.22, 0.42, 0.20)
TRUNK = (0.30, 0.22, 0.15)
GROUND = (0.40, 0.30, 0.20)
WOOD = (0.42, 0.28, 0.16)


def _clamp(v):
    return max(0.0, min(1.0, v))


def _c_rgb(ctx, rgb):
    ctx.set_source_rgb(rgb[0], rgb[1], rgb[2])


def _lit(c, P):
    k, L = P["dim"], P["light"]
    return (_clamp(c[0] * L[0] * k), _clamp(c[1] * L[1] * k), _clamp(c[2] * L[2] * k))


def _away(P, W, x):
    return 1 if P["sx"] * W < x else -1


def _cast(ctx, x, yb, h, w, P, W, H, ground=GROUND):
    d = _away(P, W, x)
    L = min(h * P["shadow"] * 0.35, 0.35 * W)
    base = shade(_lit(ground, P), 0.45)
    y1 = yb + 0.022 * H
    _poly(ctx, [(x - w / 2, yb), (x + w / 2, yb), (x + w / 2 + d * L, y1), (x - w / 2 + d * L, y1)],
          base, outline=False)
    _poly(ctx, [(x - w / 2, yb), (x + w / 2, yb), (x + w / 2 + d * L * 0.5, yb + 0.008 * H),
                (x - w / 2 + d * L * 0.5, yb + 0.008 * H)], shade(base, 0.7), outline=False)


def _block(ctx, x0, x1, y0, y1, col, P, W, H, outline=True):
    """Khối đứng: mặt sáng + dải tối hẹp ở mép khuất sáng + viền sáng ở mép đón nắng."""
    c = _lit(col, P)
    _poly(ctx, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], c, outline=outline, lw=2.2)
    fw = min((x1 - x0) * 0.22, 0.02 * W)
    if _away(P, W, (x0 + x1) / 2) == 1:
        sx0, sx1, ex = x1 - fw, x1, x0 + 1.5
    else:
        sx0, sx1, ex = x0, x0 + fw, x1 - 1.5
    _poly(ctx, [(sx0, y0), (sx1, y0), (sx1, y1), (sx0, y1)], shade(c, 0.7), outline=False)
    _seg(ctx, (ex, y0 + 2), (ex, y1 - 2), 1.2, mix(c, (1, 1, 0.9), 0.35), outline=False)


def _roof(ctx, cx, top_y, w, h, P):
    c = _lit(ROOF, P)
    pts = [(cx - w / 2 - w * 0.12, top_y - h * 0.05), (cx - w * 0.32, top_y - h * 0.75),
           (cx - w * 0.18, top_y - h), (cx + w * 0.18, top_y - h), (cx + w * 0.32, top_y - h * 0.75),
           (cx + w / 2 + w * 0.12, top_y - h * 0.05), (cx + w / 2, top_y), (cx - w / 2, top_y)]
    _poly(ctx, pts, c, lw=2.2)
    _poly(ctx, [(cx - w / 2, top_y), (cx + w / 2, top_y), (cx + w / 2, top_y + h * 0.12),
                (cx - w / 2, top_y + h * 0.12)], shade(c, 0.6), outline=False)
    _seg(ctx, (cx - w * 0.30, top_y - h * 0.22), (cx + w * 0.30, top_y - h * 0.22), 2.5,
         mix(c, (1, 1, 1), 0.25), outline=False)


def _rep(ctx, W, ox, fn):
    base = (-ox) % W - W
    for k in range(3):
        x0 = base + k * W
        if x0 + W > 0 and x0 < W:
            fn(x0)


# ---------------------------------------------------------------- trời
def _sky(ctx, W, H, P, t):
    top, bot = P["top"], P["bot"]
    g = cairo.LinearGradient(0, 0, 0, H * 0.62)
    g.add_color_stop_rgb(0.0, *top)
    g.add_color_stop_rgb(1.0, *bot)
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, H * 0.62 + 1)
    ctx.fill()
    sx, sy = P["sx"] * W, P["sy"] * H
    col = P["sun"]
    for r, a in ((0.09, 0.07), (0.06, 0.12), (0.038, 0.22)):
        ctx.set_source_rgba(col[0], col[1], col[2], a)
        ctx.arc(sx, sy, r * W, 0, math.tau)
        ctx.fill()
    _circle(ctx, sx, sy, 0.024 * W, col, outline=False)
    rng = random.Random(SEED)
    if P["night"]:
        for _ in range(30):
            _circle(ctx, rng.random() * W, rng.random() * H * 0.45, 1.3, (0.9, 0.9, 1.0), outline=False)
        return
    cloud = _lit(mix(bot, (1, 1, 1), 0.75), P)
    under = shade(cloud, 0.86)
    for i in range(4):
        u, v = rng.random(), 0.05 + 0.15 * rng.random()
        s = (0.025 + 0.025 * rng.random()) * W
        x = (u * W + t * 6 * (1 + i * 0.1)) % W
        y = v * H
        _poly(ctx, [(x - s * 1.1, y + s * 0.35), (x + s * 1.2, y + s * 0.35),
                    (x + s * 0.8, y + s * 0.85), (x - s * 0.9, y + s * 0.85)], under, outline=False)
        for dx, dy, r in ((0, 0, s), (s * 0.9, s * 0.2, s * 0.7), (-s * 0.8, s * 0.3, s * 0.6)):
            _circle(ctx, x + dx, y + dy, r, cloud, outline=False)


# ---------------------------------------------------------------- xa
def _hill_y(u, H):
    return H * (0.40 + 0.03 * math.sin(math.tau * (u * 2) + 0.7) + 0.02 * math.sin(math.tau * u * 5))


def _far_tile(ctx, x0, W, H, P):
    haze = mix(P["bot"], P["top"], 0.4)
    hill = mix((0.42, 0.52, 0.46), haze, 0.55)
    pts = [(x0 + u / 30 * W, _hill_y(u / 30, H)) for u in range(31)]
    pts += [(x0 + W, H * 0.66), (x0, H * 0.66)]
    _poly(ctx, pts, _lit(hill, P), outline=False)
    rng = random.Random(SEED + 1)
    c = _lit(mix(LEAF, haze, 0.5), P)
    for _ in range(12):
        u = rng.random()
        _circle(ctx, x0 + u * W, _hill_y(u, H) + H * (0.01 + 0.02 * rng.random()),
                W * (0.006 + 0.01 * rng.random()), c, outline=False)


def _far(ctx, W, H, P, ox):
    _rep(ctx, W, ox * PARALLAX["far"], lambda x0: _far_tile(ctx, x0, W, H, P))


# ---------------------------------------------------------------- giữa
def _rampart(ctx, x0, W, H, P):
    top, base = 0.46 * H, 0.66 * H
    wall = _lit(BRICK, P)
    dark = shade(wall, 0.5)
    _block(ctx, x0, x0 + W, top + 0.035 * H, base, BRICK, P, W, H)
    # dải bóng dưới gờ tường
    _poly(ctx, [(x0, top + 0.035 * H), (x0 + W, top + 0.035 * H), (x0 + W, top + 0.05 * H),
                (x0, top + 0.05 * H)], shade(wall, 0.75), outline=False)
    step = 0.035 * W
    n = int(W / step) + 1
    for i in range(n):
        cx = x0 + i * step
        ctx.rectangle(cx, top, 0.018 * W, 0.035 * H)
    _c_rgb(ctx, wall)
    ctx.fill_preserve()
    ctx.set_line_width(1.4)
    _c_rgb(ctx, OUTLINE)
    ctx.stroke()
    for i in range(n):
        ctx.rectangle(x0 + i * step + 0.006 * W, top + 0.012 * H, 0.006 * W, 0.014 * H)
    _c_rgb(ctx, dark)
    ctx.fill()
    for row in range(1, 4):
        yy = top + 0.035 * H + (base - top - 0.035 * H) * row / 4
        _seg(ctx, (x0, yy), (x0 + W, yy), 1, shade(wall, 0.7), outline=False)
    # bệ chân tường
    _poly(ctx, [(x0, base - 0.012 * H), (x0 + W, base - 0.012 * H), (x0 + W, base), (x0, base)],
          shade(wall, 0.8), outline=False)


def _gate(ctx, cx, W, H, P, t, night):
    yb = 0.66 * H
    _cast(ctx, cx, yb, 0.42 * H, 0.2 * W, P, W, H)
    _block(ctx, cx - 0.10 * W, cx + 0.10 * W, yb - 0.085 * H, yb, BRICK, P, W, H)
    gw, gy = 0.055 * W, yb - 0.06 * H
    arch = [(cx - gw, yb), (cx - gw, gy), (cx - gw * 0.5, gy - 0.02 * H), (cx, gy - 0.03 * H),
            (cx + gw * 0.5, gy - 0.02 * H), (cx + gw, gy), (cx + gw, yb)]
    _poly(ctx, arch, _lit((0.12, 0.09, 0.07), P), lw=2)
    # cánh cửa gỗ đóng nửa và đinh đồng
    _poly(ctx, [(cx - gw * 0.8, yb), (cx - gw * 0.8, gy + 0.01 * H), (cx - 0.004 * W, gy + 0.01 * H),
                (cx - 0.004 * W, yb)], _lit((0.30, 0.18, 0.10), P), lw=1.4)
    for k in range(3):
        _circle(ctx, cx - gw * 0.55, gy + 0.02 * H + k * 0.012 * H, 1.6, _lit((0.85, 0.65, 0.25), P), outline=False)
    tw = 0.07 * W
    for lo, hi, w_, rf in ((yb - 0.22 * H, yb - 0.085 * H, tw, 0.06), (yb - 0.36 * H, yb - 0.28 * H, tw * 0.7, 0.05)):
        _block(ctx, cx - w_, cx + w_, lo, hi, RED, P, W, H)
        # cột sơn đỏ sẫm và cửa sổ chấn song
        for fx in (-0.8, 0.8):
            _seg(ctx, (cx + w_ * fx, lo + 2), (cx + w_ * fx, hi - 2), 3, shade(_lit(RED, P), 0.6), outline=False)
        wy = lo + (hi - lo) * 0.3
        wh = (hi - lo) * 0.4
        ww = w_ * 0.28
        for fx in (-0.4, 0.4):
            wx = cx + w_ * fx
            lit_win = _lit((1.0, 0.75, 0.3), P) if night else _lit((0.12, 0.08, 0.06), P)
            _poly(ctx, [(wx - ww, wy), (wx + ww, wy), (wx + ww, wy + wh), (wx - ww, wy + wh)], lit_win, lw=1.4)
            _seg(ctx, (wx, wy), (wx, wy + wh), 1, _lit(WOOD, P), outline=False)
        _roof(ctx, cx, lo, w_ * (2.5 if rf == 0.06 else 2.6), rf * H, P)
    top = (cx, yb - 0.41 * H)
    _seg(ctx, top, (top[0], top[1] - 0.12 * H), 3, (0.30, 0.22, 0.14))
    # hai lá cờ cùng bay theo một chiều gió (về bên trái)
    for i, col in enumerate(((0.95, 0.75, 0.20), (0.18, 0.28, 0.52))):
        y0 = top[1] - 0.115 * H + i * 0.05 * H
        ph = math.sin(t * 3 + i)
        ctx.move_to(top[0], y0)
        for k in range(4):
            x1 = top[0] - (k + 1) * 0.02 * W
            amp = 4 + 3 * ph * (1 if k % 2 else -1)
            ctx.curve_to(x1 + 0.005 * W, y0 + amp, x1 + 0.005 * W, y0 + 0.035 * H - amp, x1, y0 + 0.035 * H * (1 - k * 0.15))
        ctx.line_to(top[0], y0 + 0.035 * H)
        ctx.close_path()
        _c_rgb(ctx, _lit(col, P))
        ctx.fill_preserve()
        ctx.set_line_width(1.4)
        _c_rgb(ctx, OUTLINE)
        ctx.stroke()
    # đèn lồng đỏ treo hai bên cổng
    for lx in (cx - gw * 1.25, cx + gw * 1.25):
        ly = yb - 0.07 * H
        if night:
            for r, a in ((0.03 * W, 0.10), (0.015 * W, 0.25)):
                ctx.set_source_rgba(1.0, 0.75, 0.3, a)
                ctx.arc(lx, ly, r, 0, math.tau)
                ctx.fill()
        _seg(ctx, (lx, ly - 0.015 * H), (lx, ly - 0.005 * H), 1.2, OUTLINE, outline=False)
        _circle(ctx, lx, ly, 0.007 * W, (1.0, 0.7, 0.3) if night else _lit((0.85, 0.2, 0.12), P), lw=1.2)


def _sampan(ctx, x, y, s, P, W, H, col):
    _cast(ctx, x, y + 4 * s, 20 * s, 60 * s, P, W, H, ground=(0.30, 0.24, 0.20))
    hull = [(x - 40 * s, y - 6 * s), (x + 40 * s, y - 6 * s), (x + 30 * s, y + 6 * s), (x - 30 * s, y + 6 * s)]
    _poly(ctx, hull, _lit(col, P), lw=1.8)
    _seg(ctx, (x - 34 * s, y + 1 * s), (x + 34 * s, y + 1 * s), 1.5, _lit((0.75, 0.80, 0.78), P), outline=False)
    _block(ctx, x - 14 * s, x + 14 * s, y - 20 * s, y - 6 * s, (0.62, 0.50, 0.32), P, W, H)
    _seg(ctx, (x + 40 * s, y - 6 * s), (x + 58 * s, y - 24 * s), 2, _lit((0.35, 0.24, 0.14), P))


def _pier(ctx, x, yb, P, W, H):
    w = _lit(WOOD, P)
    for dx in (-18, 0, 18):
        _seg(ctx, (x + dx, yb - 0.05 * H), (x + dx, yb + 0.03 * H), 5, shade(w, 0.9))
    _poly(ctx, [(x - 30, yb - 0.045 * H), (x + 30, yb - 0.045 * H), (x + 30, yb - 0.035 * H),
                (x - 30, yb - 0.035 * H)], w, lw=1.2)
    # thùng gỗ và cuộn dây trên sàn
    _block(ctx, x - 22, x - 8, yb - 0.075 * H, yb - 0.045 * H, (0.50, 0.34, 0.20), P, W, H)
    _circle(ctx, x + 14, yb - 0.054 * H, 0.008 * H * 1.2, _lit((0.70, 0.60, 0.40), P), lw=1.2)


def _stakes(ctx, x0, W, H, P):
    """Hàng cọc nhọn Bồ Đề cắm dưới sông."""
    w = _lit((0.34, 0.23, 0.14), P)
    for i in range(7):
        x = x0 + (0.40 + i * 0.022) * W
        y = 0.80 * H
        hh = 0.045 * H * (0.8 + 0.3 * ((i * 5) % 3) / 2)
        _poly(ctx, [(x - 3, y), (x + 3, y), (x + 2, y - hh), (x, y - hh - 6), (x - 2, y - hh)], w, lw=1.2)


def _mid_tile(ctx, x0, W, H, P, t):
    yt, yb = 0.66 * H, 0.82 * H
    _poly(ctx, [(x0, yt), (x0 + W, yt), (x0 + W, yb), (x0, yb)], _lit(MUD, P), outline=False)
    glint = _lit((1.0, 0.95, 0.80), P)
    for i in range(7):
        yy = yt + (yb - yt) * (i + 0.5) / 7
        xs = x0 + ((i * 0.37 * W + t * 14 * (1 + i * 0.05)) % W)
        _seg(ctx, (xs, yy), (xs + (0.03 + 0.01 * (i % 3)) * W, yy), 2,
             mix(_lit(MUD, P), glint, 0.35 if i % 2 else 0.2), outline=False)
    _rampart(ctx, x0, W, H, P)
    _gate(ctx, x0 + 0.30 * W, W, H, P, t, P["night"])
    _stakes(ctx, x0, W, H, P)
    _pier(ctx, x0 + 0.70 * W, yb - 0.01 * H, P, W, H)
    _seg(ctx, (x0, yb), (x0 + W, yb), 3, shade(_lit(MUD, P), 0.6), outline=False)
    rng = random.Random(SEED + 2)
    for _ in range(7):
        bx = x0 + rng.random() * 0.5 * W
        for k in range(3):
            hh = 0.05 * H * (0.7 + 0.6 * rng.random())
            _seg(ctx, (bx + k * 4, 0.74 * H), (bx + k * 4 + math.sin(t + k) * 3, 0.74 * H - hh), 2,
                 _lit(LEAF, P), outline=False)
    for i, (u, spd, s) in enumerate(((0.55, 1.2, 1.1), (0.84, 0.8, 0.9))):
        bx = (u * W + t * spd * 10) % W
        _sampan(ctx, x0 + bx, 0.76 * H + i * 0.02 * H, s, P, W, H, WOOD)


def _mid(ctx, W, H, P, ox, t):
    _rep(ctx, W, ox * PARALLAX["mid"], lambda x0: _mid_tile(ctx, x0, W, H, P, t))


# ---------------------------------------------------------------- gần
def _bamboo(ctx, W, H, P, x0):
    rng = random.Random(SEED + 3)
    base_y = 0.90 * H
    d = _away(P, W, x0 + 0.1 * W)
    for k in range(4):
        bx = x0 + (0.02 + 0.03 * k) * W
        top = (0.22 + 0.10 * rng.random()) * H
        lean = (rng.random() - 0.5) * 0.012 * W
        w = 0.011 * W
        _cast(ctx, bx, base_y, base_y - top, w * 3, P, W, H, ground=(0.30, 0.24, 0.18))
        green = _lit((0.40, 0.55, 0.28), P)
        _seg(ctx, (bx, base_y), (bx + lean, top), w, green)
        _seg(ctx, (bx - d * w * 0.3, base_y), (bx + lean - d * w * 0.3, top), w * 0.35,
             shade(green, 0.7), outline=False)
        for n in range(1, 8):
            f = n / 8
            yy = base_y - (base_y - top) * f
            xx = bx + lean * f
            _seg(ctx, (xx - w * 0.7, yy), (xx + w * 0.7, yy), 2.5, shade(green, 0.6), outline=False)
            if n % 2 == 0:
                s_ = 1 if (n + k) % 4 == 0 else -1
                tip = (xx + s_ * (0.04 + 0.01 * rng.random()) * W, yy - (0.025 + 0.01 * rng.random()) * H)
                _poly(ctx, [(xx, yy), tip, (xx + s_ * 0.008 * W, yy + 0.01 * H)], _lit(LEAF, P), lw=1.0)


def _willow(ctx, W, H, P, x0, t):
    """Liễu rủ: gốc xòe rễ, thân thon có mặt tối, cành cong, tán hai tông, sợi rủ cong."""
    cx = x0 + 0.88 * W
    base_y = 0.90 * H
    d = _away(P, W, cx)
    tr = _lit(TRUNK, P)
    _cast(ctx, cx, base_y, 0.5 * H, 0.08 * W, P, W, H)
    _poly(ctx, [(cx - 0.022 * W, base_y), (cx - 0.012 * W, 0.62 * H), (cx - 0.016 * W, 0.46 * H),
                (cx + 0.014 * W, 0.46 * H), (cx + 0.010 * W, 0.62 * H), (cx + 0.022 * W, base_y)], tr, lw=2)
    sx0 = cx + (0.004 * W if d == 1 else -0.022 * W)
    _poly(ctx, [(sx0, base_y), (sx0 + 0.018 * W, base_y), (sx0 + 0.012 * W, 0.46 * H),
                (sx0 + 0.002 * W, 0.46 * H)], shade(tr, 0.7), outline=False)
    _seg(ctx, (cx, 0.52 * H), (cx - 0.05 * W, 0.40 * H), 6, tr)
    _seg(ctx, (cx + 0.005 * W, 0.50 * H), (cx + 0.05 * W, 0.38 * H), 5, tr)
    rng = random.Random(SEED + 4)
    light, dark = _lit(LEAF, P), shade(_lit(LEAF, P), 0.62)
    for i in range(6):
        ex = cx + (i - 2.5) * 0.022 * W
        ey = 0.33 * H + 0.025 * H * math.cos(i * 0.9)
        r = 0.032 * W * (0.9 + 0.3 * rng.random())
        _circle(ctx, ex, ey, r, dark, lw=1.6)
        _circle(ctx, ex + d * r * 0.2, ey - r * 0.25, r * 0.65, light, outline=False)
    for i in range(10):
        sx = cx + (rng.random() - 0.5) * 0.13 * W
        ln = (0.14 + 0.12 * rng.random()) * H
        sway = 0.012 * W * math.sin(t * 1.3 + i * 0.7)
        y0 = 0.35 * H
        ctx.move_to(sx, y0)
        ctx.curve_to(sx + sway * 0.3, y0 + ln * 0.5, sx + sway, y0 + ln * 0.8, sx + sway * 1.4, y0 + ln)
        ctx.set_line_width(1.6)
        _c_rgb(ctx, shade(light, 0.85))
        ctx.stroke()


def _near_tile(ctx, x0, W, H, P, t):
    _poly(ctx, [(x0, 0.84 * H), (x0 + W, 0.84 * H), (x0 + W, H), (x0, H)], _lit(EARTH, P), outline=False)
    _poly(ctx, [(x0, 0.835 * H), (x0 + W, 0.835 * H), (x0 + W, 0.855 * H), (x0, 0.855 * H)],
          _lit(GRASS, P), outline=False)
    rng = random.Random(SEED + 5)
    pc = _lit((0.48, 0.42, 0.36), P)
    for _ in range(12):
        _circle(ctx, x0 + rng.random() * W, (0.92 + 0.07 * rng.random()) * H,
                0.006 * W * (0.5 + rng.random()), pc, outline=False)
    _bamboo(ctx, W, H, P, x0)
    _willow(ctx, W, H, P, x0, t)


def _near(ctx, W, H, P, ox, t):
    _rep(ctx, W, ox * PARALLAX["near"], lambda x0: _near_tile(ctx, x0, W, H, P, t))


# ---------------------------------------------------------------- API
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh Đông Quan – Bồ Đề. Lớp near để trống 40–90% chiều cao cho nhân vật."""
    P = TOD.get(tod, TOD["morning"])
    ox = cam_x * PX_PER_M
    ctx.save()
    if layer in ("sky", "all"):
        _sky(ctx, W, H, P, t)
    if layer in ("far", "all"):
        _far(ctx, W, H, P, ox)
    if layer in ("mid", "all"):
        _mid(ctx, W, H, P, ox, t)
    if layer in ("near", "all"):
        _near(ctx, W, H, P, ox, t)
    ctx.restore()
