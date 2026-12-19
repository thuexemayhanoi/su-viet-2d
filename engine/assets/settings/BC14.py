# -*- coding: utf-8 -*-
"""BC14 – Cửa sông Tô Lịch – hồ Điển Triệt (preset river, P06/P07).
Bối cảnh cắt giấy 2D vẽ bằng cairo. Chỉ dùng math, random.Random(seed) cố định, pycairo."""
import math
import random

import cairo

META = {
    "id": "BC14",
    "ten": "Cửa sông Tô Lịch – hồ Điển Triệt",
    "loai": "Sông",
    "preset": "river",
    "phim": ["P06", "P07"],
    "layers": ["sky", "far", "mid", "near"],
}

TAU = math.tau
OUTLINE = (0.10, 0.07, 0.05)
PX_PER_M = 40.0
PARALLAX = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}

TRAN_RED = (0.72, 0.10, 0.10)
TRAN_GOLD = (1.00, 0.76, 0.07)
STONE = (0.62, 0.56, 0.46)
WOOD_PAG = (0.46, 0.27, 0.16)
TILE = (0.26, 0.20, 0.17)


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def shade(c, k):
    return tuple(min(1.0, max(0.0, v * k)) for v in c)


TOD = {
    "dawn": dict(top=(0.30, 0.34, 0.52), bot=(0.98, 0.62, 0.44), sun=(1.0, 0.66, 0.40), sp=(0.10, 0.50),
                 water=(0.36, 0.40, 0.46), hill=(0.30, 0.30, 0.36), amb=0.75, night=0.0),
    "morning": dict(top=(0.45, 0.70, 0.90), bot=(0.90, 0.94, 0.90), sun=(1.0, 0.95, 0.75), sp=(0.25, 0.22),
                    water=(0.30, 0.52, 0.56), hill=(0.34, 0.46, 0.38), amb=1.0, night=0.0),
    "noon": dict(top=(0.38, 0.66, 0.92), bot=(0.86, 0.95, 0.98), sun=(1.0, 0.99, 0.88), sp=(0.50, 0.08),
                 water=(0.26, 0.56, 0.62), hill=(0.30, 0.48, 0.36), amb=1.0, night=0.0),
    "dusk": dict(top=(0.20, 0.18, 0.36), bot=(0.92, 0.44, 0.28), sun=(1.0, 0.55, 0.25), sp=(0.86, 0.46),
                 water=(0.28, 0.26, 0.36), hill=(0.22, 0.20, 0.28), amb=0.6, night=0.25),
    "night": dict(top=(0.02, 0.03, 0.08), bot=(0.10, 0.13, 0.22), sun=(0.92, 0.94, 0.82), sp=(0.74, 0.20),
                  water=(0.06, 0.09, 0.14), hill=(0.08, 0.10, 0.14), amb=0.35, night=1.0),
}

_rng = random.Random(1401)
STARS = [(_rng.random(), _rng.random() * 0.45, 0.7 + _rng.random() * 1.3, _rng.random() * TAU) for _ in range(90)]
CLOUDS = [(_rng.random(), 0.06 + _rng.random() * 0.26, 0.7 + _rng.random() * 0.6) for _ in range(7)]
CLOUD_BLOBS = [(-1.0, 0.0, 1.0), (0.0, -0.45, 1.25), (1.0, 0.05, 0.95), (0.4, 0.25, 0.8)]
RIPPLES = [(_rng.random(), _rng.random(), 18 + _rng.random() * 55) for _ in range(70)]
REED_CL = [[(_rng.uniform(-22, 22), _rng.uniform(0.55, 1.0), _rng.uniform(-0.10, 0.10), _rng.uniform(0, TAU))
            for _ in range(_rng.randint(6, 11))] for _ in range(8)]
HILL_PH = [_rng.uniform(0, TAU) for _ in range(6)]
ROCKS = [(0.08, 0.92, 1.0), (0.31, 0.95, 0.7), (0.74, 0.93, 0.85), (0.93, 0.96, 1.2)]
TREE_SPEC = [(_rng.uniform(-1, 1), _rng.uniform(0.6, 1.0), _rng.uniform(0, 1)) for _ in range(12)]


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _poly(ctx, pts, rgb, outline=True, lw=1.4, a=1.0):
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    _c(ctx, rgb, a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE, a)
        ctx.stroke()
    else:
        ctx.fill()


def _ellipse(ctx, x, y, rx, ry, rgb, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(0.01, rx), max(0.01, ry))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    ctx.fill()


def _seg(ctx, p, q, w, rgb, a=1.0, outline=True):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if outline:
        ctx.set_line_width(w + 1.6)
        _c(ctx, OUTLINE, a)
        ctx.move_to(*p)
        ctx.line_to(*q)
        ctx.stroke()
    ctx.set_line_width(w)
    _c(ctx, rgb, a)
    ctx.move_to(*p)
    ctx.line_to(*q)
    ctx.stroke()


def _tiled(W, period, off, positions):
    for u in positions:
        b = (u - off) % period
        for x in (b - period, b, b + period):
            if -160 <= x <= W + 160:
                yield x


def _lit(col, p):
    base = shade(col, 0.45 + 0.55 * p["amb"])
    return mix(base, (0.15, 0.20, 0.36), p["night"] * 0.35)


def _light(p, W, H):
    fx, fy = p["sp"]
    sdx = (0.5 - fx) * W * 0.10
    sl = 0.45 + (1.0 - fy) * 0.9
    side = 1.0 if fx > 0.5 else -1.0
    return sdx, sl, side


def _hill_pts(W, y0, amp, off):
    pts = []
    x = -140.0
    f = (0.0021, 0.0047, 0.011)
    while x <= W + 140:
        wx = x + off
        y = y0 - amp * (0.55 * math.sin(wx * f[0] + HILL_PH[0]) + 0.3 * math.sin(wx * f[1] + HILL_PH[1])
                        + 0.15 * math.sin(wx * f[2] + HILL_PH[2]))
        pts.append((x, y))
        x += 10
    return pts


def _shadow(ctx, pts, sdx, sl, yb, p, a=0.30):
    """Bóng đổ phẳng trên mặt đất/nước, kéo về phía đối diện nguồn sáng."""
    dark = _lit((0.03, 0.05, 0.04), p)
    sh = [(x + sdx * sl * (yb - y) * 0.02 - (yb - y) * 0.02 * sl, yb + (yb - y) * 0.02) for x, y in pts]
    _poly(ctx, sh, dark, outline=False, a=a)


def _pagoda(ctx, x, yb, s, p, side, sdx, sl):
    """Chùa Lý–Trần: bệ đá, thân gỗ sơn, mái ngói nâu sẫm có đầu đao, mặt sáng theo nguồn sáng."""
    lit_stone = _lit(STONE, p)
    lit_wood = _lit(WOOD_PAG, p)
    lit_tile = _lit(TILE, p)
    dark_wood = shade(lit_wood, 0.55)
    _ellipse(ctx, x + sdx * sl * 0.4, yb + 2 * s, 34 * s * sl, 5 * s, (0.02, 0.03, 0.02), 0.35)
    _poly(ctx, [(x - 30 * s, yb), (x + 30 * s, yb), (x + 26 * s, yb - 9 * s), (x - 26 * s, yb - 9 * s)], lit_stone, lw=1.2)
    _poly(ctx, [(x + (6 * s if side > 0 else -26 * s), yb - 1), (x + (26 * s if side > 0 else 6 * s), yb - 1),
                (x + (26 * s if side > 0 else 6 * s), yb - 8 * s), (x + (6 * s if side > 0 else -26 * s), yb - 8 * s)],
          shade(lit_stone, 1.12), outline=False)
    y = yb - 9 * s
    for i in range(3):
        w = (20 - 5 * i) * s
        h = 14 * s
        _poly(ctx, [(x - w, y), (x + w, y), (x + w * 0.92, y - h), (x - w * 0.92, y - h)], lit_wood, lw=1.2)
        sx0 = x + (w * 0.2 if side > 0 else -w * 0.95)
        _poly(ctx, [(sx0, y - 1), (sx0 + w * 0.75, y - 1), (sx0 + w * 0.7, y - h + 2), (sx0, y - h + 2)],
              shade(lit_wood, 1.15) if side > 0 else dark_wood, outline=False)
        _seg(ctx, (x - w * 0.9, y - h + 1), (x + w * 0.9, y - h + 1), 1.2 * s, TRAN_GOLD, 0.6, outline=False)
        y -= h
        ov = w * 1.55
        roof = [(x - ov, y + 3 * s), (x - w * 0.5, y - 2 * s), (x, y - 5 * s),
                (x + w * 0.5, y - 2 * s), (x + ov, y + 3 * s), (x + w * 0.75, y - 1 * s), (x - w * 0.75, y - 1 * s)]
        _poly(ctx, roof, lit_tile, lw=1.2)
        _seg(ctx, (x - ov, y + 3 * s), (x - ov * 0.9, y - 2 * s), 1.4 * s, lit_tile)
        _seg(ctx, (x + ov, y + 3 * s), (x + ov * 0.9, y - 2 * s), 1.4 * s, lit_tile)
        _seg(ctx, (x - w * 0.7, y - 1 * s), (x + w * 0.7, y - 1 * s), 1.0 * s, shade(lit_tile, 1.6), outline=False)
        y -= 6 * s
    _poly(ctx, [(x - 3 * s, y), (x + 3 * s, y), (x + 1 * s, y - 20 * s), (x - 1 * s, y - 20 * s)], lit_stone, lw=1.0)
    _ellipse(ctx, x, y - 22 * s, 2.5 * s, 2.5 * s, TRAN_GOLD, 0.9 * (1 - p["night"] * 0.4))


def _stakes(ctx, x0, x1, yb, s, p):
    col = _lit((0.30, 0.22, 0.14), p)
    n = max(3, int((x1 - x0) / (14 * s)))
    tops = []
    for i in range(n):
        x = x0 + i * (x1 - x0) / (n - 1)
        h = (38 + 6 * ((i * 7) % 3)) * s
        _seg(ctx, (x, yb), (x, yb - h), 2.8 * s, col)
        tops.append((x, yb - h * 0.85))
    for (ax, ay), (bx, by) in zip(tops, tops[1:]):
        mid = ((ax + bx) / 2, max(ay, by) + 8 * s)
        ctx.move_to(ax, ay)
        ctx.curve_to(ax, ay + 9 * s, mid[0] - 6 * s, mid[1], mid[0], mid[1])
        ctx.curve_to(mid[0] + 6 * s, mid[1], bx, by + 9 * s, bx, by)
        ctx.set_line_width(1.4 * s)
        _c(ctx, shade(col, 0.5), 0.9)
        ctx.stroke()


def _fence(ctx, x0, x1, yb, s, p):
    col = _lit((0.55, 0.45, 0.22), p)
    _seg(ctx, (x0, yb - 14 * s), (x1, yb - 14 * s), 2.4 * s, col)
    _seg(ctx, (x0, yb - 6 * s), (x1, yb - 6 * s), 2.4 * s, col)
    x = x0
    while x <= x1:
        _seg(ctx, (x, yb), (x, yb - 20 * s), 2.2 * s, shade(col, 0.7))
        x += 9 * s


def _tree(ctx, x, yb, s, col, p, side, sdx, seed):
    """Cây đa/cây bàng: thân cong, tán cụm lá nhiều lớp, sáng ở phía mặt trời."""
    lit = _lit(col, p)
    dark = shade(lit, 0.5)
    _ellipse(ctx, x + sdx * 0.8, yb + 1, 32 * s, 4 * s, (0.02, 0.03, 0.02), 0.35)
    trunk_lean = 4 * s * side * (0.5 + seed * 0.5)
    _seg(ctx, (x, yb), (x + trunk_lean * 0.5, yb - 14 * s), 5 * s, shade(lit, 0.5))
    _seg(ctx, (x + trunk_lean * 0.5, yb - 14 * s), (x + trunk_lean, yb - 30 * s), 3.2 * s, shade(lit, 0.55))
    cx, cy = x + trunk_lean, yb - 34 * s
    for dx, dy, r in ((-18, 4, 16), (14, 2, 17), (-6, -10, 18), (12, -14, 14), (0, 8, 14)):
        _ellipse(ctx, cx + dx * s, cy + dy * s, r * s, r * s * 0.8, dark)
    for dx, dy, r in ((-18, 4, 16), (14, 2, 17), (-6, -10, 18), (12, -14, 14)):
        _ellipse(ctx, cx + (dx + 4 * side) * s, cy + (dy - 4) * s, r * s * 0.8, r * s * 0.66, lit)
    for ux, uy, k in TREE_SPEC:
        if ux * side > -0.2:
            _ellipse(ctx, cx + (ux * 20 + 4 * side) * s, cy + (uy * 12 - 8) * s, 2.6 * s * k, 2.2 * s * k,
                     shade(lit, 1.25), 0.7)


def _reeds(ctx, x, yb, cl, h, t, col, a=1.0):
    tips = []
    for k, (dx, hf, lean, ph) in enumerate(cl):
        hh = h * hf
        sway = math.sin(t * 1.2 + ph) * 0.05 + lean
        tip = (x + dx + sway * hh, yb - hh)
        _seg(ctx, (x + dx, yb), tip, 2.4, col, a)
        tips.append((k, tip))
    for k, tip in tips:
        if k % 3 == 0:
            _ellipse(ctx, tip[0], tip[1] + 4, 2.8, 8.5, (0.42, 0.28, 0.14), a)


def _boat(ctx, x, yb, s, t, p, sdx, sl, side):
    """Thuyền gỗ có mui che, hai người chèo và mái chèo, cờ đỏ viền vàng."""
    bob = math.sin(t * 1.1 + x * 0.01) * 1.4 * s
    _ellipse(ctx, x + sdx * 0.4 * s, yb + 6 * s, 80 * s * sl, 6 * s, (0.03, 0.04, 0.04), 0.4)
    wood = _lit((0.42, 0.28, 0.16), p)
    hull = [(x - 70 * s, yb - 18 * s + bob), (x + 75 * s, yb - 22 * s + bob),
            (x + 55 * s, yb + bob), (x - 55 * s, yb + bob)]
    _poly(ctx, hull, wood)
    _poly(ctx, [(x - 55 * s, yb - 8 * s + bob), (x + 60 * s, yb - 10 * s + bob),
                (x + 55 * s, yb + bob), (x - 55 * s, yb + bob)], shade(wood, 0.65), outline=False)
    for i in range(2):
        hx = x - 20 * s + i * 34 * s
        hy = yb - 30 * s + bob
        _circle_head(ctx, hx, hy, 7 * s, _lit((0.78, 0.58, 0.40), p))
        _poly(ctx, [(hx - 6 * s, hy + 6 * s), (hx + 6 * s, hy + 6 * s), (hx + 8 * s, yb - 20 * s + bob),
                    (hx - 8 * s, yb - 20 * s + bob)], _lit((0.25, 0.30, 0.38), p), lw=1.0)
        _seg(ctx, (hx, yb - 16 * s + bob), (hx - 30 * s, yb - 4 * s + bob + 26 * s), 1.6 * s, _lit((0.55, 0.42, 0.25), p))
    _poly(ctx, [(x - 34 * s, yb - 22 * s + bob), (x + 12 * s, yb - 50 * s + bob),
                (x + 34 * s, yb - 22 * s + bob)], _lit((0.35, 0.24, 0.14), p), lw=1.0)
    mx = x + 12 * s
    top = (mx, yb - 92 * s + bob)
    _seg(ctx, (mx, yb - 20 * s + bob), top, 2.5 * s, _lit((0.30, 0.20, 0.12), p), outline=False)
    w = math.sin(t * 2.4 + x) * 5 * s
    fl = [top, (top[0] - 46 * s, top[1] + 8 * s + w), (top[0] - 44 * s, top[1] + 30 * s - w),
          (top[0], top[1] + 28 * s)]
    _poly(ctx, fl, _lit(TRAN_RED, p), lw=1.0)
    _seg(ctx, (top[0] - 2, top[1] + 4 * s), (top[0] - 40 * s, top[1] + 12 * s), 1.4, _lit(TRAN_GOLD, p), outline=False)


def _circle_head(ctx, x, y, r, rgb):
    ctx.arc(x, y, r, 0, TAU)
    _c(ctx, rgb)
    ctx.fill_preserve()
    ctx.set_line_width(1.0)
    _c(ctx, OUTLINE)
    ctx.stroke()


def _rock(ctx, x, yb, s, p, sdx, sl, side):
    base = _lit((0.30, 0.28, 0.26), p)
    _ellipse(ctx, x + sdx * sl * 0.6, yb + 4, 70 * s * sl, 9 * s, (0.02, 0.03, 0.03), 0.45)
    body = [(x - 55 * s, yb), (x - 40 * s, yb - 28 * s), (x - 5 * s, yb - 40 * s),
            (x + 35 * s, yb - 30 * s), (x + 58 * s, yb)]
    _poly(ctx, body, base)
    if side > 0:
        face = [(x - 5 * s, yb - 40 * s), (x + 35 * s, yb - 30 * s), (x + 58 * s, yb), (x + 10 * s, yb)]
    else:
        face = [(x - 55 * s, yb), (x - 40 * s, yb - 28 * s), (x - 5 * s, yb - 40 * s), (x - 20 * s, yb)]
    _poly(ctx, face, shade(base, 0.55), outline=False)
    _poly(ctx, [(x - 5 * s, yb - 40 * s), (x + 8 * s, yb - 36 * s), (x - 2 * s, yb - 22 * s)],
          shade(base, 1.4), outline=False)


def _sky(ctx, W, H, t, p):
    g = cairo.LinearGradient(0, 0, 0, H * 0.6)
    g.add_color_stop_rgb(0, *p["top"])
    g.add_color_stop_rgb(1, *p["bot"])
    ctx.rectangle(0, 0, W, H)
    ctx.set_source(g)
    ctx.fill()
    if p["night"] > 0.05:
        for u, v, r, ph in STARS:
            a = p["night"] * (0.45 + 0.55 * math.sin(t * 2.0 + ph))
            _ellipse(ctx, u * W, v * H, r, r, (0.95, 0.95, 0.9), max(0.0, a))
    sx, sy = p["sp"][0] * W, p["sp"][1] * H
    base_r = min(W, H) * 0.045
    for k, a in ((4.5, 0.06), (3.0, 0.10), (1.8, 0.20)):
        _ellipse(ctx, sx, sy, base_r * k, base_r * k, p["sun"], a)
    _ellipse(ctx, sx, sy, base_r, base_r, p["sun"], 1.0)
    cloud_col = mix(p["top"], p["bot"], 0.72)
    cloud_col = mix(cloud_col, (0.9, 0.9, 0.95), 0.25 * (1 - p["night"]))
    for u, v, s in CLOUDS:
        cx = ((u * W * 1.6 + t * 9.0) % (W * 1.6)) - W * 0.3
        for dx, dy, r in CLOUD_BLOBS:
            _ellipse(ctx, cx + dx * 60 * s, v * H + dy * 18 * s, 48 * s * r, 20 * s, cloud_col, 0.85)


def _far(ctx, W, H, t, p, off, side, sdx, sl):
    yh = H * 0.52
    back = mix(p["hill"], p["bot"], 0.5)
    _poly(ctx, _hill_pts(W, yh - H * 0.10, H * 0.07, off) + [(W + 140, yh + 2), (-140, yh + 2)], _lit(back, p))
    _poly(ctx, _hill_pts(W, yh - H * 0.03, H * 0.05, off * 1.3 + 500) + [(W + 140, yh + 2), (-140, yh + 2)],
          _lit(p["hill"], p))
    period = W * 2.0
    s = H / 540.0 * 0.9
    for x in _tiled(W, period, off, [0.12 * W, 0.44 * W, 0.90 * W, 1.45 * W]):
        _tree(ctx, x, yh - H * 0.02, s, (0.14, 0.24, 0.14), p, side, sdx, (x * 0.013) % 1)
    for x in _tiled(W, period, off, [0.66 * W]):
        _pagoda(ctx, x, yh - H * 0.02, H / 540.0 * 0.95, p, side, sdx, sl)


def _mid(ctx, W, H, t, p, off, sdx, sl, far_off, side):
    yh = H * 0.52
    yb = H * 0.90
    g = cairo.LinearGradient(0, yh, 0, yb)
    g.add_color_stop_rgb(0, *_lit(p["water"], p))
    g.add_color_stop_rgb(1, *_lit(shade(p["water"], 0.6), p))
    ctx.rectangle(0, yh, W, yb - yh)
    ctx.set_source(g)
    ctx.fill()
    ctx.save()
    ctx.rectangle(0, yh, W, yb - yh)
    ctx.clip()
    refl = [(x, 2 * yh - y) for x, y in _hill_pts(W, yh - H * 0.10, H * 0.07, far_off)]
    _poly(ctx, refl + [(W + 140, yh), (-140, yh)], _lit(p["hill"], p), outline=False, a=0.25)
    sx = p["sp"][0] * W
    for i in range(9):
        y = yh + 16 + i * (yb - yh) / 9.5
        _ellipse(ctx, sx + sdx * 0.3 + math.sin(t * 1.5 + i) * 4, y, 70 - i * 6, 2.5 + i * 0.3,
                 p["sun"], 0.16 - 0.012 * i)
    period = W * 1.5
    for u, v, ln in RIPPLES:
        yy = yh + (yb - yh) * v
        for x in _tiled(W, period, off, [u * period]):
            xx = x + math.sin(t * 0.8 + u * 9) * 6
            _seg(ctx, (xx, yy), (xx + ln, yy), 1.2, _lit((0.75, 0.85, 0.85), p), 0.25, outline=False)
    ctx.restore()

    earth_l = _lit((0.30, 0.36, 0.20), p)
    earth_d = shade(earth_l, 0.65)
    left = [(-200 - off, yh + H * 0.05), (W * 0.10 - off, yh + H * 0.09), (W * 0.20 - off, yb - H * 0.04),
            (W * 0.16 - off, yb), (-200 - off, yb)]
    right = [(W * 0.86 - off, yb), (W * 0.82 - off, yb - H * 0.05), (W * 0.90 - off, yh + H * 0.1),
             (W * 1.05 - off, yh + H * 0.04), (W + 200 - off, yh + H * 0.04), (W + 200 - off, yb)]
    _poly(ctx, left, earth_l if side > 0 else earth_d)
    _poly(ctx, right, earth_d if side > 0 else earth_l)
    _poly(ctx, [(W * 0.10 - off, yh + H * 0.09), (W * 0.20 - off, yb - H * 0.04), (W * 0.18 - off, yb - H * 0.04)],
          shade(earth_l, 1.25), outline=False)
    _fence(ctx, W * 0.02 - off, W * 0.12 - off, yh + (yb - yh) * 0.52, H / 540.0, p)
    _stakes(ctx, W * 0.30 - off, W * 0.42 - off, yh + (yb - yh) * 0.42, H / 540.0 * 0.85, p)
    for x_rel, yy_rel, h_rel in ((0.17, 0.80, 0.30), (0.14, 0.62, 0.22), (0.83, 0.74, 0.28), (0.88, 0.86, 0.36)):
        cl = REED_CL[int(x_rel * 100) % len(REED_CL)]
        _reeds(ctx, x_rel * W - off, yh + (yb - yh) * yy_rel, cl, H * h_rel, t, _lit((0.25, 0.36, 0.18), p))
    period_b = W * 2.2
    for u, v in ((0.30, 0.62), (0.78, 0.80)):
        s = 0.45 + 0.6 * v
        for x in _tiled(W, period_b, off, [u * period_b]):
            _boat(ctx, x, yh + (yb - yh) * v, s * H / 540.0, t, p, sdx, sl, side)


def _near(ctx, W, H, t, p, off, sdx, sl, side):
    yg = H * 0.90
    ground = [(-60, yg + 6), (W * 0.25, yg - 4), (W * 0.5, yg + 2), (W * 0.75, yg - 3), (W + 60, yg + 4),
              (W + 60, H + 4), (-60, H + 4)]
    _poly(ctx, ground, _lit((0.20, 0.23, 0.13), p))
    period = W * 1.2
    for u, v, s in ROCKS:
        for x in _tiled(W, period, off, [u * period]):
            _rock(ctx, x, H * v, s * H / 540.0, p, sdx, sl, side)
    for u, cl in ((-0.02, REED_CL[1]), (0.98, REED_CL[5])):
        for x in _tiled(W, W * 1.2, off, [u * W * 1.2]):
            if -0.12 * W <= x <= 0.18 * W or 0.82 * W <= x <= 1.12 * W:
                _ellipse(ctx, x + sdx * 0.4, H * 0.96, 140, 14, (0.02, 0.03, 0.02), 0.4)
                _reeds(ctx, x, H * 0.95, cl, H * 0.50, t, _lit((0.20, 0.30, 0.14), p))


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC14. layer: sky | far | mid | near | all. cam_x tính bằng mét."""
    p = TOD.get(tod, TOD["morning"])
    sdx, sl, side = _light(p, W, H)
    offs = {k: cam_x * PX_PER_M * PARALLAX[k] for k in PARALLAX}
    layers = META["layers"] if layer == "all" else [layer]
    ctx.save()
    if "sky" in layers:
        _sky(ctx, W, H, t, p)
    if "far" in layers:
        _far(ctx, W, H, t, p, offs["far"], side, sdx, sl)
    if "mid" in layers:
        _mid(ctx, W, H, t, p, offs["mid"], sdx, sl, offs["far"], side)
    if "near" in layers:
        _near(ctx, W, H, t, p, offs["near"], sdx, sl, side)
    ctx.restore()
