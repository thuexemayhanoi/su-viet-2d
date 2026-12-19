# -*- coding: utf-8 -*-
"""BC58 – Tân Bình – Thuận Hóa (cửa sông, biển). Bối cảnh cắt giấy 2D, vẽ bằng cairo.
Chỉ dùng math, random (Random có seed), cairo."""
import math
import random
import cairo

META = {"id": "BC58", "ten": "Tân Bình – Thuận Hóa", "layers": ["sky", "far", "mid", "near"]}

TAU = math.tau
OUT = (0.18, 0.11, 0.07)          # nét viền nâu sẫm
PX_PER_M = 30.0                    # quy đổi cam_x (m) -> pixel
PARALLAX = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}

TRUNK = (0.36, 0.24, 0.14)
LEAF = (0.27, 0.46, 0.25)
LEAF2 = (0.36, 0.55, 0.30)
PALM = (0.42, 0.58, 0.30)
BAMBOO = (0.46, 0.62, 0.30)
THATCH = (0.76, 0.58, 0.28)
WALL = (0.86, 0.78, 0.60)
SAND = (0.86, 0.78, 0.58)
GRASS = (0.52, 0.56, 0.30)
MOUNT = (0.28, 0.44, 0.38)
SEA = (0.22, 0.44, 0.52)
RIVER = (0.40, 0.58, 0.60)
HULL = (0.42, 0.26, 0.14)
SAIL = (0.90, 0.84, 0.66)

# Palette theo giờ: trời trên/dưới, mặt trời (sx, sy theo khung), độ dài bóng, ánh sáng, đêm
PAL = {
    "dawn":    dict(top=(0.93, 0.60, 0.46), bot=(0.99, 0.84, 0.66), sun=(1.0, 0.72, 0.42),
                    sx=0.90, sy=0.40, shadow=1.6, amb=(1.0, 0.84, 0.74), night=False, star=0.0),
    "morning": dict(top=(0.44, 0.69, 0.92), bot=(0.80, 0.91, 0.98), sun=(1.0, 0.96, 0.80),
                    sx=0.76, sy=0.20, shadow=0.9, amb=(1.0, 0.99, 0.95), night=False, star=0.0),
    "noon":    dict(top=(0.34, 0.62, 0.90), bot=(0.72, 0.87, 0.97), sun=(1.0, 1.0, 0.95),
                    sx=0.50, sy=0.05, shadow=0.25, amb=(1.02, 1.02, 0.98), night=False, star=0.0),
    "dusk":    dict(top=(0.30, 0.22, 0.42), bot=(0.95, 0.50, 0.30), sun=(1.0, 0.55, 0.25),
                    sx=0.12, sy=0.40, shadow=1.8, amb=(1.0, 0.74, 0.58), night=False, star=0.2),
    "night":   dict(top=(0.03, 0.04, 0.10), bot=(0.12, 0.16, 0.28), sun=(0.85, 0.90, 1.0),
                    sx=0.30, sy=0.18, shadow=0.0, amb=(0.42, 0.48, 0.68), night=True, star=1.0),
}


def _cl(v):
    return 0.0 if v < 0 else (1.0 if v > 1 else v)


def _mix(a, b, t):
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))


def _lt(rgb, p, k=1.0):
    """Màu chịu ánh sáng/ánh màu của giờ hiện tại."""
    return tuple(_cl(rgb[i] * p["amb"][i] * k) for i in range(3))


def _sh(rgb, k):
    return tuple(_cl(c * k) for c in rgb)


def _light_dir(p):
    return ((p["sx"] - 0.5) * 2.0, -0.5)


def _poly(ctx, pts, rgb, lw=2.0, outline=True, a=1.0):
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        ctx.set_source_rgba(OUT[0], OUT[1], OUT[2], a)
        ctx.stroke()
    else:
        ctx.fill()


def _disk(ctx, x, y, r, rgb, outline=True, lw=2.0, a=1.0):
    ctx.arc(x, y, max(0.5, r), 0, TAU)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        ctx.set_source_rgba(OUT[0], OUT[1], OUT[2], a)
        ctx.stroke()
    else:
        ctx.fill()


def _seg(ctx, p0, p1, w, rgb, outline=True, lw=2.0):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if outline:
        ctx.set_line_width(w + lw * 1.5)
        ctx.set_source_rgba(OUT[0], OUT[1], OUT[2], 1)
        ctx.move_to(*p0); ctx.line_to(*p1); ctx.stroke()
    ctx.set_line_width(w)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], 1)
    ctx.move_to(*p0); ctx.line_to(*p1); ctx.stroke()


def _ball(ctx, x, y, r, base, p, outline=True):
    """Khối cắt giấy: nền tối, phần sáng lệch về phía mặt trời."""
    ldx, ldy = _light_dir(p)
    _disk(ctx, x, y, r, _lt(base, p, 0.62), outline)
    _disk(ctx, x + ldx * r * 0.22, y + ldy * r * 0.22, r * 0.78, _lt(base, p, 1.12), outline=False)


def _cast(ctx, x, y, h, w, p, strength=1.0):
    """Bóng đổ trên đất: hình bình hành theo hướng ngược nắng + vệt tiếp xúc."""
    k = p["shadow"]
    dxh = -(p["sx"] - 0.5) * 2.0 * k * (0.9 if p["night"] is False else 0.0)
    a = (0.14 if p["night"] else 0.26) * strength
    ctx.set_source_rgba(0.05, 0.03, 0.02, a)
    ctx.move_to(x - w / 2, y)
    ctx.line_to(x + w / 2, y)
    ctx.line_to(x + w / 2 + dxh * h * 0.5, y + 3)
    ctx.line_to(x - w / 2 + dxh * h * 0.5, y + 3)
    ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(0.05, 0.03, 0.02, a * 1.3)
    ctx.save(); ctx.translate(x, y + 1); ctx.scale(w * 0.6, 5)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore(); ctx.fill()


def _ridge(W, base, amp, shift, P, seed_ph, step=8):
    """Đường núi/đồi tuần hoàn theo P: nối liền khi cuộn."""
    pts = []
    x = -10.0
    while x <= W + 10:
        v = ((x + shift) % P) / P
        f = (0.45 * math.sin(TAU * 2 * v + seed_ph)
             + 0.30 * math.sin(TAU * 3 * v + seed_ph * 1.7)
             + 0.18 * math.sin(TAU * 7 * v + seed_ph * 0.6)
             + 0.12 * abs(math.sin(TAU * 5 * v + seed_ph * 2.3)))
        pts.append((x, base - amp * (f + 0.6)))
        x += step
    return pts


def _inst(xs, P, shift, W, pad=220):
    """Trả về danh sách (x màn hình, chỉ số) cho vật lặp theo P, chỉ những cái trong khung."""
    out = []
    for i, xi in enumerate(xs):
        b = (xi + shift) % P
        for k in (-1, 0, 1):
            x = b + k * P
            if -pad <= x <= W + pad:
                out.append((x, i))
    return out


# ---------------------------------------------------------------- vật
def _tree(ctx, x, y, h, base, p, outline=True):
    tw = 0.045 * h
    _poly(ctx, [(x - tw, y), (x + tw, y), (x + tw * 0.5, y - h * 0.5), (x - tw * 0.5, y - h * 0.5)], _lt(TRUNK, p), 1.6)
    cy = y - h * 0.66
    r = h * 0.24
    for dx, dy, k in ((-0.55, 0.15, 0.85), (0.5, 0.2, 0.8), (0.0, -0.28, 1.0), (0.1, 0.25, 0.8)):
        _ball(ctx, x + dx * r, cy + dy * r, r * k, base, p, outline)


def _palm(ctx, x, y, h, p):
    top = (x + h * 0.12, y - h)
    ctx.move_to(x, y)
    ctx.curve_to(x + h * 0.02, y - h * 0.5, x + h * 0.08, y - h * 0.8, *top)
    ctx.set_line_width(h * 0.06 + 4); ctx.set_source_rgba(*OUT, 1); ctx.stroke_preserve()
    ctx.set_line_width(h * 0.05 + 2); ctx.set_source_rgba(*_lt(TRUNK, p), 1); ctx.stroke()
    for ang in (-160, -120, -70, -30, 10, 60, 150):
        a = math.radians(ang)
        tip = (top[0] + math.cos(a) * h * 0.42, top[1] + math.sin(a) * h * 0.30 + h * 0.10)
        mid = (top[0] + math.cos(a) * h * 0.2, top[1] + math.sin(a) * h * 0.12 - h * 0.05)
        _seg(ctx, top, mid, 7, _lt(PALM, p), lw=1.5)
        _seg(ctx, mid, tip, 4, _lt(PALM, p, 0.9), lw=1.2)


def _bamboo(ctx, x, y, h, p, n=4):
    for i in range(n):
        dx = (i - (n - 1) / 2) * 12
        hh = h * (0.8 + 0.2 * ((i * 37) % 5) / 5)
        _seg(ctx, (x + dx, y), (x + dx + 3, y - hh), 6, _lt(BAMBOO, p), lw=1.4)
        for k in range(1, 5):
            yy = y - hh * k / 5
            _seg(ctx, (x + dx, yy), (x + dx + 3, yy - 2), 1, OUT, outline=False)
        for j, a in enumerate((-40, -15, 15, 40)):
            ar = math.radians(a + (-90 if j % 2 else -90))
            tip = (x + dx + 3 + math.cos(ar) * h * 0.14, y - hh + math.sin(ar) * h * 0.12)
            _seg(ctx, (x + dx + 3, y - hh), tip, 3, _lt(LEAF2, p), lw=1.0)


def _house(ctx, x, y, w, h, p, lamp=False):
    """Nhà tranh vách đất, mái cỏ tranh."""
    wall = _lt(WALL, p)
    _poly(ctx, [(x - w / 2, y), (x + w / 2, y), (x + w / 2, y - h), (x - w / 2, y - h)], wall, 2.2)
    rf = [(x - w * 0.68, y - h * 0.95), (x + w * 0.68, y - h * 0.95), (x + w * 0.18, y - h * 1.6), (x - w * 0.18, y - h * 1.6)]
    _poly(ctx, rf, _lt(THATCH, p, 1.05), 2.2)
    _seg(ctx, (x - w * 0.18, y - h * 1.6), (x + w * 0.18, y - h * 1.6), 3, _lt(THATCH, p, 0.6), outline=False)
    _poly(ctx, [(x - w * 0.1, y), (x + w * 0.1, y), (x + w * 0.1, y - h * 0.5), (x - w * 0.1, y - h * 0.5)],
          _sh(OUT, 1.8), 1.2)
    if lamp:
        _disk(ctx, x + w * 0.25, y - h * 0.55, h * 0.08, (1.0, 0.82, 0.35), outline=False)
    _cast(ctx, x, y, h, w, p, 0.9)


def _boat(ctx, x, y, w, p, sail=True, lamp=False):
    hull = [(x - w / 2, y - w * 0.10), (x + w / 2, y - w * 0.12), (x + w * 0.38, y + w * 0.02), (x - w * 0.36, y + w * 0.02)]
    _poly(ctx, hull, _lt(HULL, p), 2.2)
    if sail:
        ms = (x, y - w * 0.10)
        top = (x, y - w * 0.95)
        _seg(ctx, ms, top, 3, _lt(TRUNK, p), lw=1.4)
        _poly(ctx, [top, (x + w * 0.36, y - w * 0.55), (x + w * 0.30, y - w * 0.14), ms], _lt(SAIL, p), 2.0)
        _seg(ctx, (x + w * 0.02, y - w * 0.80), (x + w * 0.30, y - w * 0.30), 2, _lt(HULL, p, 1.2), outline=False)
    if lamp:
        _disk(ctx, x, y - w * 0.22, 3, (1.0, 0.82, 0.35), outline=False)
    _cast(ctx, x, y + w * 0.03, w * 0.3, w * 0.8, p, 0.35)


def _cloud(ctx, x, y, s, p):
    c = _lt(_mix(p["bot"], (1, 1, 1), 0.75), p)
    for dx, r in ((-0.6, 0.6), (-0.1, 0.9), (0.45, 0.7), (0.9, 0.45)):
        _disk(ctx, x + dx * s, y, r * s, c, lw=2.0)
    _poly(ctx, [(x - 1.2 * s, y + 0.1 * s), (x + 1.4 * s, y + 0.1 * s), (x + 1.2 * s, y + 0.6 * s), (x - 1.0 * s, y + 0.6 * s)], c, 2.0)


# ---------------------------------------------------------------- lớp
def _sky(ctx, W, H, t, p, s):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0.0, *p["top"])
    g.add_color_stop_rgb(0.72, *p["bot"])
    g.add_color_stop_rgb(1.0, *p["bot"])
    ctx.set_source(g); ctx.paint()
    sx, sy = p["sx"] * W, p["sy"] * H
    if p["star"] > 0:
        rng = random.Random(58)
        for i in range(110):
            x, y = rng.random() * W, rng.random() * H * 0.52
            r = (0.7 + rng.random() * 1.3) * s
            a = p["star"] * (0.55 + 0.45 * math.sin(t * 2.0 + i))
            ctx.set_source_rgba(1, 1, 0.92, a * 0.9)
            ctx.arc(x, y, r, 0, TAU); ctx.fill()
    # hào quang mặt trời / trăng
    halo = cairo.RadialGradient(sx, sy, 10 * s, sx, sy, 320 * s)
    sc = p["sun"]
    halo.add_color_stop_rgba(0, sc[0], sc[1], sc[2], 0.75)
    halo.add_color_stop_rgba(1, sc[0], sc[1], sc[2], 0.0)
    ctx.set_source(halo); ctx.arc(sx, sy, 320 * s, 0, TAU); ctx.fill()
    _disk(ctx, sx, sy, 42 * s, sc, outline=not p["night"], lw=2.0)
    if p["night"]:
        _disk(ctx, sx + 14 * s, sy - 6 * s, 36 * s, _sh(p["top"], 1.6), outline=False, a=0.9)
    # mây trôi
    rng = random.Random(581)
    for i in range(6):
        cx = rng.random() * 1.4 * W
        cy = (0.08 + 0.22 * rng.random()) * H
        sz = (34 + rng.random() * 28) * s
        spd = (0.8 + rng.random() * 0.8) * 14 * s
        x = (cx + t * spd) % (1.4 * W) - 0.2 * W
        _cloud(ctx, x, cy, sz, p)


def _far(ctx, W, H, shift, p, s):
    P = 2.0 * W
    back = _ridge(W, 0.50 * H, 0.22 * H, shift * 0.6, P, 0.7, step=10)
    hz = _mix(p["bot"], _lt(MOUNT, p), 0.45)
    pts = back + [(W + 10, 0.66 * H), (-10, 0.66 * H)]
    _poly(ctx, pts, hz, 1.5)
    front = _ridge(W, 0.58 * H, 0.14 * H, shift, P, 2.1, step=10)
    pts2 = front + [(W + 10, 0.66 * H), (-10, 0.66 * H)]
    _poly(ctx, pts2, _lt(MOUNT, p, 0.9), 2.0)
    # đường sáng trên đỉnh núi đón nắng
    ldx, _ = _light_dir(p)
    for (x, y) in front[::6]:
        if ldx > 0.2 and y < 0.55 * H:
            _seg(ctx, (x, y), (x + 14 * s, y + 4 * s), 3, _lt(MOUNT, p, 1.3), outline=False)


def _mid(ctx, W, H, shift, p, s):
    P = 2.0 * W
    # biển bên phải và cửa sông bên trái
    water = cairo.LinearGradient(0, 0.55 * H, 0, 0.72 * H)
    w0 = _lt(RIVER, p); w1 = _lt(SEA, p)
    water.add_color_stop_rgb(0, *w0); water.add_color_stop_rgb(1, *_sh(w1, 0.85))
    ctx.rectangle(0, 0.56 * H, W, 0.18 * H); ctx.set_source(water); ctx.fill()
    sea_edge = 0.62 * W
    _poly(ctx, [(sea_edge, 0.50 * H), (W + 10, 0.50 * H), (W + 10, 0.72 * H), (sea_edge + 40 * s, 0.72 * H)],
          _lt(SEA, p), 1.5)
    # sóng vỗ chân bãi
    for i in range(14):
        x = sea_edge + 30 * s + i * 40 * s
        _seg(ctx, (x, 0.60 * H + (i % 3) * 6 * s), (x + 24 * s, 0.60 * H + (i % 3) * 6 * s + 3),
             2, (0.95, 0.97, 0.98), outline=False)
    # bãi cát giữa hai cửa
    _poly(ctx, [(0, 0.70 * H), (W, 0.68 * H), (W, 0.74 * H), (0, 0.76 * H)], _lt(SAND, p, 1.02), 1.5)
    # thuyền nan và thuyền buồm trên mặt nước
    boats = [(0.10 * W, 0.62 * H, 1.0), (0.42 * W, 0.64 * H, 0.8), (0.78 * W, 0.61 * H, 1.1)]
    for i, (bx, by, k) in enumerate(boats):
        for x, _ in _inst([bx], P, shift * 0.5, W):
            _boat(ctx, x, by, 130 * s * k, p, sail=(i != 1), lamp=p["night"])
    # làng nhà tranh và dương quanh bãi
    houses = [0.05, 0.19, 0.31, 0.56, 0.64, 0.92]
    for xf in houses:
        for x, _ in _inst([xf * P * 0.5], P, shift * 0.5, W):
            _house(ctx, x, 0.66 * H, 90 * s, 44 * s, p, lamp=p["night"])
    xs = [i * 0.07 * P for i in range(28)]
    for x, _ in _inst(xs, P, shift * 0.5, W):
        _tree(ctx, x, 0.66 * H, 120 * s, LEAF, p)
    # đê đất (lũy) ngang qua
    ridge = _ridge(W, 0.635 * H, 4 * s, shift * 0.5, P, 1.1, step=12)
    _poly(ctx, ridge + [(W + 10, 0.70 * H), (-10, 0.70 * H)], _lt(GRASS, p, 0.9), 1.6)


def _near(ctx, W, H, shift, p, s):
    P = 2.0 * W
    # bờ cát/cỏ dưới cùng, để trống 40–90% H giữa
    ground = _ridge(W, 0.90 * H, 0.012 * H, shift, P, 0.4, step=14)
    _poly(ctx, ground + [(W + 10, H + 10), (-10, H + 10)], _lt(SAND, p, 0.95), 3.0)
    _poly(ctx, [(0, 0.97 * H), (W, 0.95 * H), (W, H), (0, H)], _lt(GRASS, p, 0.9), 2.4)
    # cây bàng bên phải và tre bên trái (chỉ ở mép)
    rng = random.Random(58)
    for x, _ in _inst([0.92 * P + rng.random() * 0 for _ in range(1)], P, shift, W, pad=60):
        if x > 0.80 * W:
            _tree(ctx, x, 0.92 * H, 0.58 * H, LEAF2, p)
            _cast(ctx, x, 0.92 * H, 0.58 * H, 0.32 * H, p, 1.2)
    for x, _ in _inst([0.02 * P], P, shift, W, pad=60):
        if x < 0.18 * W:
            _bamboo(ctx, x, 0.93 * H, 0.42 * H, p, n=5)
            _cast(ctx, x, 0.93 * H, 0.42 * H, 0.12 * H, p, 0.8)
    for i in range(12):
        xs = (i / 11.0) * W
        if 0.2 * W < xs < 0.8 * W:
            continue
        hh = (0.05 + 0.03 * rng.random()) * H
        _tree(ctx, xs, 0.93 * H, hh * 3.0, GRASS, p) if i % 4 == 0 else _bamboo(ctx, xs, 0.94 * H, hh * 2.4, p, n=2)
    # cỏ lau, đá ven bờ
    for i in range(20):
        x = rng.random() * W
        if 0.2 * W < x < 0.8 * W:
            continue
        y = (0.95 + rng.random() * 0.04) * H
        _seg(ctx, (x, y), (x + 6 * s, y - 40 * s * (0.5 + rng.random())), 4, _lt(LEAF2, p, 0.9), lw=1.2)
    _disk(ctx, 0.12 * W, 0.97 * H, 22 * s, _lt((0.45, 0.42, 0.38), p), lw=2.4)
    _cast(ctx, 0.12 * W, 0.97 * H, 40 * s, 40 * s, p, 0.7)


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC58. layer: sky|far|mid|near|all; cam_x (m) -> thị sai far 5%, mid 25%, near 100%."""
    p = PAL.get(tod, PAL["morning"])
    s = H / 1080.0
    names = META["layers"] if layer == "all" else [layer]
    for name in names:
        ctx.save()
        shift = -cam_x * PX_PER_M * PARALLAX.get(name, 0.0)
        if name == "sky":
            _sky(ctx, W, H, t, p, s)
        elif name == "far":
            _far(ctx, W, H, shift, p, s)
        elif name == "mid":
            _mid(ctx, W, H, shift, p, s)
        elif name == "near":
            _near(ctx, W, H, shift, p, s)
        ctx.restore()
