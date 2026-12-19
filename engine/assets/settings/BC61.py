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


# ---------------------------------------------------------------- tiện ích
def _clamp(v):
    return max(0.0, min(1.0, v))


def _c_rgb(ctx, rgb):
    ctx.set_source_rgb(rgb[0], rgb[1], rgb[2])


def _lit(c, P):
    """Nhuộm màu theo nguồn sáng và độ sáng của giờ."""
    k, L = P["dim"], P["light"]
    return (_clamp(c[0] * L[0] * k), _clamp(c[1] * L[1] * k), _clamp(c[2] * L[2] * k))


def _away(P, W, x):
    """+1 nếu mặt trời ở bên trái vật (bóng đổ sang phải), -1 nếu ngược lại."""
    return 1 if P["sx"] * W < x else -1


def _cast(ctx, x, yb, h, w, P, W, H, ground=GROUND):
    """Bóng đổ dẹt trên đất, kéo theo hướng ngược nguồn sáng; đậm ở chân, nhạt dần ra xa."""
    d = _away(P, W, x)
    L = min(h * P["shadow"] * 0.35, 0.35 * W)
    base = shade(_lit(ground, P), 0.45)
    y1 = yb + 0.022 * H
    _poly(ctx, [(x - w / 2, yb), (x + w / 2, yb), (x + w / 2 + d * L, y1), (x - w / 2 + d * L, y1)],
          base, outline=False)
    _poly(ctx, [(x - w / 2, yb), (x + w / 2, yb), (x + w / 2 + d * L * 0.5, yb + 0.008 * H),
                (x - w / 2 + d * L * 0.5, yb + 0.008 * H)], shade(base, 0.7), outline=False)


def _block(ctx, x0, x1, y0, y1, col, P, W, H, outline=True):
    """Khối đứng: mặt sáng + dải mặt tối quay khỏi nguồn sáng + viền ánh sáng ở mép đón nắng."""
    c = _lit(col, P)
    _poly(ctx, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], c, outline=outline, lw=2.2)
    fw = (x1 - x0) * 0.22
    if _away(P, W, (x0 + x1) / 2) == 1:
        sx0, sx1 = x1 - fw, x1
        ex = x0 + 1.5
    else:
        sx0, sx1 = x0, x0 + fw
        ex = x1 - 1.5
    _poly(ctx, [(sx0, y0), (sx1, y0), (sx1, y1), (sx0, y1)], shade(c, 0.7), outline=False)
    _seg(ctx, (ex, y0 + 2), (ex, y1 - 2), 1.2, mix(c, (1, 1, 0.9), 0.35), outline=False)


def _roof(ctx, cx, top_y, w, h, P):
    """Mái ngói kiểu Minh: đầu mái vểnh lên, có diềm sáng."""
    c = _lit(ROOF, P)
    pts = [(cx - w / 2 - w * 0.12, top_y - h * 0.05), (cx - w * 0.32, top_y - h * 0.75),
           (cx - w * 0.18, top_y - h), (cx + w * 0.18, top_y - h), (cx + w * 0.32, top_y - h * 0.75),
           (cx + w / 2 + w * 0.12, top_y - h * 0.05), (cx + w / 2, top_y), (cx - w / 2, top_y)]
    _poly(ctx, pts, c, lw=2.2)
    _seg(ctx, (cx - w * 0.30, top_y - h * 0.22), (cx + w * 0.30, top_y - h * 0.22), 2.5,
         mix(c, (1, 1, 1), 0.25), outline=False)


def _rep(ctx, W, ox, fn):
    """Lặp nội dung theo chu kỳ W; chỉ vẽ tile giao với khung hình (cắt bớt chi phí)."""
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
    for i in range(5):
        u, v = rng.random(), 0.08 + 0.25 * rng.random()
        s = (0.03 + 0.03 * rng.random()) * W
        x = (u * W + t * 6 * (1 + i * 0.1)) % W
        y = v * H
        # đáy mây phẳng, không lệch thành khuôn mặt
        _poly(ctx, [(x - s * 1.1, y + s * 0.35), (x + s * 1.2, y + s * 0.35),
                    (x + s * 0.8, y + s * 0.85), (x - s * 0.9, y + s * 0.85)], under, outline=False)
        for dx, dy, r in ((0, 0, s), (s * 0.9, s * 0.2, s * 0.7), (-s * 0.8, s * 0.3, s * 0.6)):
            _circle(ctx, x + dx, y + dy, r, cloud, lw=1.5)


# ---------------------------------------------------------------- xa (far)
def _hill_y(u, H):
    return H * (0.40 + 0.03 * math.sin(math.tau * (u * 2) + 0.7) + 0.02 * math.sin(math.tau * u * 5))


def _far_tile(ctx, x0, W, H, P):
    haze = mix(P["bot"], P["top"], 0.4)
    hill = mix((0.42, 0.52, 0.46), haze, 0.55)
    pts = [(x0 + u / 40 * W, _hill_y(u / 40, H)) for u in range(41)]
    pts += [(x0 + W, H * 0.66), (x0, H * 0.66)]
    _poly(ctx, pts, _lit(hill, P), outline=False)
    rng = random.Random(SEED + 1)
    for _ in range(24):
        u = rng.random()
        y = _hill_y(u, H) + H * (0.01 + 0.02 * rng.random())
        r = W * (0.006 + 0.01 * rng.random())
        _circle(ctx, x0 + u * W, y, r, _lit(mix(LEAF, haze, 0.5), P), outline=False)


def _far(ctx, W, H, P, ox):
    _rep(ctx, W, ox * PARALLAX["far"], lambda x0: _far_tile(ctx, x0, W, H, P))


# ---------------------------------------------------------------- giữa (mid)
def _rampart(ctx, x0, W, H, P):
    top, base = 0.46 * H, 0.66 * H
    # bóng chân tường và thân tường
    _poly(ctx, [(x0, base - 0.01 * H), (x0 + W, base - 0.01 * H), (x0 + W, base + 0.01 * H),
                (x0, base + 0.01 * H)], shade(_lit(BRICK, P), 0.5), outline=False)
    _block(ctx, x0, x0 + W, top + 0.035 * H, base, BRICK, P, W, H)
    # răng lỗ châu mai: mỗi nhịp có trụ và lỗ tối
    step = 0.035 * W
    for i in range(int(W / step) + 1):
        cx = x0 + i * step
        _block(ctx, cx, cx + 0.018 * W, top, top + 0.035 * H, BRICK, P, W, H)
        _poly(ctx, [(cx + 0.006 * W, top + 0.012 * H), (cx + 0.012 * W, top + 0.012 * H),
                    (cx + 0.012 * W, top + 0.026 * H), (cx + 0.006 * W, top + 0.026 * H)],
              shade(_lit(BRICK, P), 0.45), outline=False)
    for row in range(1, 4):
        yy = top + 0.035 * H + (base - top - 0.035 * H) * row / 4
        _seg(ctx, (x0, yy), (x0 + W, yy), 1, shade(_lit(BRICK, P), 0.7), outline=False)


def _gate(ctx, cx, W, H, P, t, night):
    yb = 0.66 * H
    _cast(ctx, cx, yb, 0.42 * H, 0.2 * W, P, W, H)
    _block(ctx, cx - 0.10 * W, cx + 0.10 * W, yb - 0.085 * H, yb, BRICK, P, W, H)
    gw, gy = 0.055 * W, yb - 0.06 * H
    arch = [(cx - gw, yb), (cx - gw, gy), (cx - gw * 0.5, gy - 0.02 * H), (cx, gy - 0.03 * H),
            (cx + gw * 0.5, gy - 0.02 * H), (cx + gw, gy), (cx + gw, yb)]
    _poly(ctx, arch, _lit((0.12, 0.09, 0.07), P), lw=2)
    tw = 0.07 * W
    _block(ctx, cx - tw, cx + tw, yb - 0.22 * H, yb - 0.085 * H, RED, P, W, H)
    _roof(ctx, cx, yb - 0.22 * H, tw * 2.5, 0.06 * H, P)
    _block(ctx, cx - tw * 0.7, cx + tw * 0.7, yb - 0.36 * H, yb - 0.28 * H, RED, P, W, H)
    _roof(ctx, cx, yb - 0.36 * H, tw * 1.8, 0.05 * H, P)
    top = (cx, yb - 0.41 * H)
    _seg(ctx, top, (top[0], top[1] - 0.12 * H), 3, (0.30, 0.22, 0.14))
    # cờ phồng gió: nếp lượn hình sóng, mép dọc theo cột
    for i, col in enumerate(((0.95, 0.75, 0.20), (0.18, 0.28, 0.52))):
        fx = top[0] + (1 if i == 0 else -1) * 0.012 * W
        y0 = top[1] - 0.1 * H * (0.25 + 0.5 * i)
        ph = math.sin(t * 3 + i)
        ctx.move_to(fx, y0)
        for k in range(4):
            x1 = fx + (k + 1) * 0.02 * W * (1 if i == 0 else -1)
            amp = 4 + 3 * ph * (1 if k % 2 else -1)
            ctx.curve_to(x1 - 0.005 * W, y0 + amp, x1 - 0.005 * W, y0 + 0.04 * H - amp, x1, y0 + 0.04 * H)
        ctx.close_path()
        _c_rgb(ctx, _lit(col, P))
        ctx.fill_preserve()
        ctx.set_line_width(1.4)
        _c_rgb(ctx, OUTLINE)
        ctx.stroke()
    if night:
        for lx in (cx - tw * 0.9, cx + tw * 0.9):
            ly = yb - 0.25 * H
            for r, a in ((0.03 * W, 0.10), (0.015 * W, 0.25)):
                ctx.set_source_rgba(1.0, 0.75, 0.3, a)
                ctx.arc(lx, ly, r, 0, math.tau)
                ctx.fill()


def _sampan(ctx, x, y, s, P, W, H, col):
    """Thuyền sampan: thân, đường nước, mui che và sào."""
    _cast(ctx, x, y + 4 * s, 20 * s, 60 * s, P, W, H, ground=(0.30, 0.24, 0.20))
    hull = [(x - 40 * s, y - 6 * s), (x + 40 * s, y - 6 * s), (x + 30 * s, y + 6 * s), (x - 30 * s, y + 6 * s)]
    _poly(ctx, hull, _lit(col, P), lw=1.8)
    _seg(ctx, (x - 34 * s, y + 1 * s), (x + 34 * s, y + 1 * s), 1.5, _lit((0.75, 0.80, 0.78), P), outline=False)
    _block(ctx, x - 14 * s, x + 14 * s, y - 20 * s, y - 6 * s, (0.62, 0.50, 0.32), P, W, H)
    _seg(ctx, (x + 40 * s, y - 6 * s), (x + 58 * s, y - 24 * s), 2, _lit((0.35, 0.24, 0.14), P))


def _pier(ctx, x, yb, P, W, H):
    """Cọc bến và sàn gỗ: cọc tròn thẳng đứng, phản chiếu ánh nước ở chân."""
    for dx in (-18, 0, 18):
        _seg(ctx, (x + dx, yb - 0.05 * H), (x + dx, yb + 0.03 * H), 5, shade(_lit(WOOD, P), 0.9))
    _poly(ctx, [(x - 30, yb - 0.045 * H), (x + 30, yb - 0.045 * H), (x + 30, yb - 0.035 * H),
                (x - 30, yb - 0.035 * H)], _lit(WOOD, P), lw=1.2)


def _mid_tile(ctx, x0, W, H, P, t):
    # sông Hồng: nước đỏ phù sa, vệt nắng và gợn sóng trôi theo t
    yt, yb = 0.66 * H, 0.82 * H
    _poly(ctx, [(x0, yt), (x0 + W, yt), (x0 + W, yb), (x0, yb)], _lit(MUD, P), outline=False)
    glint = _lit((1.0, 0.95, 0.80), P)
    for i in range(8):
        yy = yt + (yb - yt) * (i + 0.5) / 8
        xs = x0 + ((i * 0.37 * W + t * 14 * (1 + i * 0.05)) % W)
        _seg(ctx, (xs, yy), (xs + (0.03 + 0.01 * (i % 3)) * W, yy), 2,
             mix(_lit(MUD, P), glint, 0.35 if i % 2 else 0.2), outline=False)
    _rampart(ctx, x0, W, H, P)
    _gate(ctx, x0 + 0.30 * W, W, H, P, t, P["night"])
    _pier(ctx, x0 + 0.70 * W, yb - 0.01 * H, P, W, H)
    _seg(ctx, (x0, yb), (x0 + W, yb), 3, shade(_lit(MUD, P), 0.6), outline=False)
    # lau sậy bến Bồ Đề
    rng = random.Random(SEED + 2)
    for _ in range(10):
        bx = x0 + rng.random() * 0.5 * W
        for k in range(3):
            hh = 0.05 * H * (0.7 + 0.6 * rng.random())
            _seg(ctx, (bx + k * 4, 0.74 * H), (bx + k * 4 + math.sin(t + k) * 3, 0.74 * H - hh), 2,
                 _lit(LEAF, P), outline=False)
    for i, (u, spd, s) in enumerate(((0.62, 1.2, 0.9), (0.80, 0.8, 0.7))):
        bx = (u * W + t * spd * 10) % W
        _sampan(ctx, x0 + bx, 0.76 * H + i * 0.02 * H, s, P, W, H, WOOD)


def _mid(ctx, W, H, P, ox, t):
    _rep(ctx, W, ox * PARALLAX["mid"], lambda x0: _mid_tile(ctx, x0, W, H, P, t))


# ---------------------------------------------------------------- gần (near)
def _bamboo(ctx, W, H, P, x0):
    """Tre: thân có đốt, mặt tối khuất sáng, lá mác hai bên; bóng đổ theo hướng nắng."""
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
    """Liễu rủ: thân nghiêng thon, tán mềm hai tông, sợi rủ cong từ vòm tán chạm đất."""
    cx = x0 + 0.92 * W
    base_y = 0.90 * H
    _cast(ctx, cx, base_y, 0.5 * H, 0.08 * W, P, W, H)
    _poly(ctx, [(cx - 0.012 * W, base_y), (cx - 0.02 * W, 0.42 * H), (cx + 0.02 * W, 0.42 * H),
                (cx + 0.012 * W, base_y)], _lit(TRUNK, P), lw=2)
    _seg(ctx, (cx, 0.55 * H), (cx - 0.05 * W, 0.47 * H), 6, _lit(TRUNK, P))
    rng = random.Random(SEED + 4)
    light, dark = _lit(LEAF, P), shade(_lit(LEAF, P), 0.62)
    d = _away(P, W, cx)
    # vòm tán: cụm dẹt chồng lên nhau, đỉnh sáng đón nắng
    for i in range(7):
        ex = cx + (i - 3) * 0.022 * W
        ey = 0.27 * H + 0.03 * H * math.cos(i * 0.9)
        r = 0.035 * W * (0.9 + 0.3 * rng.random())
        _circle(ctx, ex, ey, r, dark, lw=1.6)
        _circle(ctx, ex + d * r * 0.2, ey - r * 0.25, r * 0.65, light, outline=False)
    # sợi liễu cong rủ xuống từ mép tán
    for i in range(14):
        sx = cx + (rng.random() - 0.5) * 0.14 * W
        ln = (0.16 + 0.12 * rng.random()) * H
        sway = 0.012 * W * math.sin(t * 1.3 + i * 0.7)
        ctx.move_to(sx, 0.31 * H)
        ctx.curve_to(sx + sway * 0.3, 0.31 * H + ln * 0.5, sx + sway, 0.31 * H + ln * 0.8, sx + sway * 1.4,
                     0.31 * H + ln)
        ctx.set_line_width(1.6)
        _c_rgb(ctx, shade(light, 0.85))
        ctx.stroke()


def _near_tile(ctx, x0, W, H, P, t):
    _poly(ctx, [(x0, 0.84 * H), (x0 + W, 0.84 * H), (x0 + W, H), (x0, H)], _lit(EARTH, P), outline=False)
    _poly(ctx, [(x0, 0.835 * H), (x0 + W, 0.835 * H), (x0 + W, 0.855 * H), (x0, 0.855 * H)],
          _lit(GRASS, P), outline=False)
    rng = random.Random(SEED + 5)
    for _ in range(20):
        px = x0 + rng.random() * W
        py = (0.92 + 0.07 * rng.random()) * H
        _circle(ctx, px, py, 0.006 * W * (0.5 + rng.random()), _lit((0.48, 0.42, 0.36), P), outline=False)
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
