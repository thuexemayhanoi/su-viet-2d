# -*- coding: utf-8 -*-
"""Cung điện Hoa Lư (BC25) - nội cảnh điện gỗ đêm, đuốc, trao áo long cổn.
Cắt giấy 2D bằng cairo, 4 lớp sky/far/mid/near có thị sai theo cam_x.
Lớp tĩnh được cache vào ImageSurface (đệm PAD); chỉ phần động vẽ mỗi khung.
Chỉ dùng math, random.Random(seed) cố định, cairo. Không đọc file, không mạng."""
import math
import random
import cairo

META = {"id": "BC25", "ten": "Cung điện Hoa Lư", "layers": ["sky", "far", "mid", "near"]}

PX_PER_M = 24.0
PARALLAX = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}
OUTLINE = (0.10, 0.07, 0.05)
TAU = math.tau
PAD_FRAC = 0.12   # đệm ngang cho thị sai (tỉ lệ W)

TOD = {
    "dawn":    dict(top=(0.30, 0.32, 0.50), bot=(0.95, 0.62, 0.45), amb=0.62, warm=0.5,
                    sun=(-0.7, 0.30), sun_on=True, star=0.15, glow=0.5),
    "morning": dict(top=(0.45, 0.66, 0.86), bot=(0.90, 0.88, 0.78), amb=0.90, warm=0.2,
                    sun=(-0.6, 0.50), sun_on=True, star=0.0, glow=0.2),
    "noon":    dict(top=(0.42, 0.66, 0.92), bot=(0.86, 0.90, 0.92), amb=1.00, warm=0.1,
                    sun=(-0.1, 0.90), sun_on=True, star=0.0, glow=0.1),
    "dusk":    dict(top=(0.20, 0.18, 0.35), bot=(0.90, 0.45, 0.25), amb=0.55, warm=0.6,
                    sun=(0.7, 0.30), sun_on=True, star=0.2, glow=0.7),
    "night":   dict(top=(0.02, 0.03, 0.08), bot=(0.10, 0.10, 0.20), amb=0.38, warm=1.0,
                    sun=(0.0, 0.0), sun_on=False, star=1.0, glow=1.0),
}

_rng = random.Random(25)
_STARS = [(_rng.random(), _rng.random() * 0.55, 0.6 + _rng.random() * 1.2, _rng.random() * TAU)
          for _ in range(40)]
_TREES = [(_rng.random(), 0.5 + _rng.random() * 0.2, 0.8 + _rng.random() * 0.5) for _ in range(9)]
_cache = {}


# ---------------------------------------------------------------- tiện ích
def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _lit(E, c):
    k = E["amb"]
    w = E["warm"] * 0.07
    return (min(1.0, c[0] * k + w), min(1.0, c[1] * k), min(1.0, c[2] * k * (1.0 - w)))


def _fillp(ctx, pts, rgb, ol=False, lw=1.5, a=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _c(ctx, rgb, a)
    if ol:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _line(ctx, p, q, w, rgb, a=1.0, ol=False):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if ol:
        ctx.set_line_width(w + 3)
        _c(ctx, OUTLINE)
        ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()
    ctx.set_line_width(w)
    _c(ctx, rgb, a)
    ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()


def _disk(ctx, x, y, r, rgb, a=1.0):
    ctx.arc(x, y, r, 0, TAU)
    _c(ctx, rgb, a)
    ctx.fill()


def _glow(ctx, x, y, r, rgb, a):
    if a <= 0.01:
        return
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, rgb[0], rgb[1], rgb[2], a)
    g.add_color_stop_rgba(1, rgb[0], rgb[1], rgb[2], 0.0)
    ctx.set_source(g)
    ctx.arc(x, y, r, 0, TAU)
    ctx.fill()


def _ellipse(ctx, x, y, rx, ry, rgb):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1.0, 0, TAU)
    ctx.restore()
    _c(ctx, rgb)
    ctx.fill_preserve()
    ctx.set_line_width(1.8)
    _c(ctx, OUTLINE)
    ctx.stroke()


def _pine(ctx, x, base, s, col):
    """Cây thông ba tầng tán, thân nâu, đổ bóng nhẹ dưới chân."""
    _fillp(ctx, [(x - 6 * s, base), (x + 6 * s, base), (x + 14 * s, base + 6 * s), (x - 14 * s, base + 6 * s)],
           (0.05, 0.04, 0.03), a=0.35)
    _line(ctx, (x, base), (x, base - 30 * s), 4 * s, (0.25, 0.16, 0.09), ol=True)
    for k in range(3):
        y = base - (30 + k * 26) * s
        w = (34 - k * 8) * s
        _fillp(ctx, [(x, y - 40 * s), (x + w, y), (x - w, y)], _mix(col, (0.05, 0.12, 0.08), k * 0.15), ol=True, lw=1.2)


# ---------------------------------------------------------------- lớp sky
def _sky(ctx, W, H, E):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *E["top"])
    g.add_color_stop_rgb(1, *E["bot"])
    ctx.set_source(g)
    ctx.paint()
    if E["star"] > 0:
        for fx, fy, r, ph in _STARS:
            _disk(ctx, fx * W, fy * H, r, (0.95, 0.95, 1.0), E["star"] * 0.7)
    if E["tod"] in ("night", "dusk"):
        mx, my, mr = 0.80 * W, 0.13 * H, 0.045 * H
        _glow(ctx, mx, my, mr * 3, (0.80, 0.85, 1.0), 0.25)
        _disk(ctx, mx, my, mr, (0.96, 0.94, 0.82), 0.95)
    elif E["sun_on"]:
        sx, sy = W * (0.5 - E["sun"][0] * 0.45), H * (0.5 - E["sun"][1] * 0.42)
        _glow(ctx, sx, sy, H * 0.30, (1.0, 0.95, 0.70), 0.45)
        _disk(ctx, sx, sy, H * 0.05, (1.0, 0.96, 0.75), 0.95)


# ---------------------------------------------------------------- lớp far
def _karst(u):
    return (0.46 - 0.17 * max(0.0, math.cos(u * 3.2 + 0.6)) ** 1.5
            - 0.09 * max(0.0, math.cos(u * 6.1 + 2.0)) ** 2
            - 0.03 * math.sin(u * 11.0) ** 2)


def _far(ctx, W, H, E):
    haze = _mix(E["bot"], E["top"], 0.25)
    col = _mix(_lit(E, (0.24, 0.26, 0.28)), haze, 0.45)
    pts = [((-0.2 + 1.4 * i / 60) * W, _karst(-0.2 + 1.4 * i / 60) * H) for i in range(61)]
    pts += [(1.2 * W, 0.75 * H), (-0.2 * W, 0.75 * H)]
    _fillp(ctx, pts, col)
    # rừng thông trên sườn karst
    pine_col = _mix(_lit(E, (0.12, 0.22, 0.16)), haze, 0.3)
    for u, yy, s in _TREES:
        x = (-0.05 + u * 1.1) * W
        _pine(ctx, x, _karst(x / W) * H + 0.10 * H, s * 1.2, pine_col)
    g = cairo.LinearGradient(0, 0.50 * H, 0, 0.66 * H)
    g.add_color_stop_rgba(0, haze[0], haze[1], haze[2], 0.0)
    g.add_color_stop_rgba(0.5, haze[0], haze[1], haze[2], 0.35)
    g.add_color_stop_rgba(1, haze[0], haze[1], haze[2], 0.0)
    ctx.set_source(g)
    ctx.rectangle(-0.2 * W, 0.50 * H, 1.4 * W, 0.16 * H)
    ctx.fill()


# ---------------------------------------------------------------- mid tĩnh
def _mid_static(ctx, W, H, E):
    wood = _lit(E, (0.30, 0.18, 0.10))
    dark = _lit(E, (0.14, 0.08, 0.05))
    red = _lit(E, (0.52, 0.10, 0.08))
    gold = _lit(E, (0.85, 0.65, 0.20))
    tile = _lit(E, (0.16, 0.13, 0.12))
    yH, yF = 0.80 * H, H

    _fillp(ctx, [(-0.15 * W, yH), (1.15 * W, yH), (1.15 * W, yF), (-0.15 * W, yF)], _lit(E, (0.40, 0.25, 0.14)))
    for i in range(8):
        _line(ctx, (0.5 * W, yH), ((-0.15 + i * 0.2) * W, yF), 1.5, _mix(dark, (0, 0, 0), 0.2), 0.7)

    # vách gỗ chỉ trong khoảng 8%–92%, hai bên để lộ rừng thông lớp far
    _fillp(ctx, [(0.08 * W, 0.26 * H), (0.92 * W, 0.26 * H), (0.92 * W, yH), (0.08 * W, yH)], wood)
    for i in range(1, 19):
        x = (0.08 + i * 0.046) * W
        _line(ctx, (x, 0.26 * H), (x, yH), 1.5, dark, 0.5)

    # cửa song giữa, nến sau song
    _fillp(ctx, [(0.30 * W, 0.30 * H), (0.70 * W, 0.30 * H), (0.70 * W, 0.78 * H), (0.30 * W, 0.78 * H)],
           _lit(E, (0.22, 0.13, 0.07)))
    for i in range(1, 20):
        _line(ctx, ((0.30 + 0.02 * i) * W, 0.30 * H), ((0.30 + 0.02 * i) * W, 0.78 * H), 2, dark, 0.9)
    _line(ctx, (0.30 * W, 0.55 * H), (0.70 * W, 0.55 * H), 2.5, dark)

    # mái ngói: lớp ngói, đầu đao cong hai bên, bờ nóc vàng
    _fillp(ctx, [(0.0 * W, 0.30 * H), (0.10 * W, 0.16 * H), (0.22 * W, 0.08 * H), (0.78 * W, 0.08 * H),
                 (0.90 * W, 0.16 * H), (1.0 * W, 0.30 * H), (1.0 * W, 0.33 * H), (0.0 * W, 0.33 * H)], tile, ol=True)
    for k in range(5):
        y = 0.10 * H + k * 0.04 * H
        inset = 0.05 * W + k * 0.02 * W
        _line(ctx, (0.22 * W + inset * 0.3, y), (0.78 * W - inset * 0.3, y), 2, dark, 0.7)
    for sx in (0.10, 0.90):   # đầu đao
        _line(ctx, (sx * W, 0.16 * H), ((sx + (0.03 if sx < 0.5 else -0.03)) * W, 0.10 * H), 4, gold, ol=True)
    _line(ctx, (0.22 * W, 0.08 * H), (0.78 * W, 0.08 * H), 7, gold)

    # cột đỏ, chân cột vàng
    for xp in (0.22, 0.78):
        _fillp(ctx, [((xp - 0.016) * W, 0.22 * H), ((xp + 0.016) * W, 0.22 * H),
                     ((xp + 0.016) * W, yH), ((xp - 0.016) * W, yH)], red, ol=True)
        _fillp(ctx, [((xp - 0.024) * W, yH - 0.04 * H), ((xp + 0.024) * W, yH - 0.04 * H),
                     ((xp + 0.024) * W, yH), ((xp - 0.024) * W, yH)], gold, ol=True, lw=1.2)

    # bóng cột: đổ ra xa nguồn sáng (mặt trời hoặc đuốc gần nhất)
    for xp in (0.22, 0.78):
        if E["sun_on"]:
            dx = -(0.5 - E["sun"][0] * 0.45 - 0.5) * 0.5 * W
        else:
            tx = 0.12 if xp < 0.5 else 0.88
            dx = (xp - tx) * 0.5 * W
        bx = xp * W
        _fillp(ctx, [(bx - 0.016 * W, yH), (bx + 0.016 * W, yH),
                     (bx + 0.016 * W + dx, yH + 0.10 * H), (bx - 0.016 * W + dx, yH + 0.10 * H)],
               (0.03, 0.02, 0.02), a=0.32)

    # bệ rồng, ngai, thảm đỏ
    _fillp(ctx, [(0.36 * W, 0.72 * H), (0.64 * W, 0.72 * H), (0.64 * W, yH), (0.36 * W, yH)],
           _lit(E, (0.48, 0.16, 0.12)), ol=True)
    for k in range(4):   # khắc hoa văn bệ
        _line(ctx, ((0.39 + k * 0.07) * W, 0.75 * H), ((0.39 + k * 0.07) * W, yH - 0.02 * H), 1.2, dark, 0.6)
    _fillp(ctx, [(0.465 * W, 0.50 * H), (0.535 * W, 0.50 * H), (0.535 * W, 0.70 * H), (0.465 * W, 0.70 * H)], gold, ol=True)
    _fillp(ctx, [(0.44 * W, 0.46 * H), (0.56 * W, 0.46 * H), (0.56 * W, 0.50 * H), (0.44 * W, 0.50 * H)], red, ol=True)
    _disk(ctx, 0.5 * W, 0.44 * H, 0.012 * W, _lit(E, (0.9, 0.75, 0.3)))
    _fillp(ctx, [(0.44 * W, 0.68 * H), (0.56 * W, 0.68 * H), (0.56 * W, 0.74 * H), (0.44 * W, 0.74 * H)], red, ol=True)
    _fillp(ctx, [(0.44 * W, yH), (0.56 * W, yH), (0.70 * W, yF), (0.30 * W, yF)], _lit(E, (0.60, 0.10, 0.09)), ol=True)
    _line(ctx, (0.44 * W, yH), (0.30 * W, yF), 4, gold)
    _line(ctx, (0.56 * W, yH), (0.70 * W, yF), 4, gold)


def _mid_live(ctx, W, H, E):
    """Rèm đung đưa và ánh nến động (vẽ mỗi khung)."""
    t = E["t"]
    red = _lit(E, (0.52, 0.10, 0.08))
    sw = 0.008 * W * math.sin(t * 1.3)
    for x0 in (0.10, 0.90):
        s = 1 if x0 < 0.5 else -1
        pts = [(x0 * W, 0.22 * H), ((x0 + 0.09 * s) * W, 0.22 * H),
               ((x0 + 0.07 * s) * W + sw, 0.62 * H), ((x0 + 0.01 * s) * W + sw * 0.5, 0.62 * H)]
        _fillp(ctx, pts, red, ol=True, lw=1.2)
    _glow(ctx, 0.5 * W, 0.62 * H, 0.18 * W, (1.0, 0.70, 0.35), 0.22 * E["glow"])


# ---------------------------------------------------------------- near tĩnh
def _near_static(ctx, W, H, E):
    wood = _lit(E, (0.20, 0.11, 0.06))
    dark = _lit(E, (0.12, 0.07, 0.04))
    gold = _lit(E, (0.85, 0.65, 0.20))
    _fillp(ctx, [(-0.15 * W, 0.92 * H), (1.15 * W, 0.92 * H), (1.15 * W, H), (-0.15 * W, H)],
           _lit(E, (0.22, 0.14, 0.08)))
    for fy in (0.95, 0.975):
        _line(ctx, (-0.15 * W, fy * H), (1.15 * W, fy * H), 2.5, dark, 0.6)
    for x0, x1 in ((-0.05, 0.07), (0.93, 1.05)):
        _fillp(ctx, [(x0 * W, -0.05 * H), (x1 * W, -0.05 * H), (x1 * W, 0.92 * H), (x0 * W, 0.92 * H)], wood, ol=True, lw=2)
        _fillp(ctx, [(x0 * W, 0.10 * H), (x1 * W, 0.10 * H), (x1 * W, 0.13 * H), (x0 * W, 0.13 * H)], gold, ol=True, lw=1.2)
    # bụi cây bồn ngoài sân, phía trước sàn
    for u in (0.02, 0.97):
        _ellipse(ctx, u * W, 0.90 * H, 0.05 * W, 0.04 * H, _lit(E, (0.14, 0.26, 0.14)))
    # đèn lồng treo
    for lx, ly, r in ((0.10, 0.22, 0.030), (0.90, 0.22, 0.030), (0.50, 0.16, 0.024)):
        _line(ctx, (lx * W, 0.0), (lx * W, ly * H - r * H), 2, dark)
        _ellipse(ctx, lx * W, ly * H, r * H * 0.85, r * H, _lit(E, (0.70, 0.12, 0.08)))
        _line(ctx, (lx * W, ly * H - r * H), (lx * W, ly * H + r * H), 1.5, gold, 0.9)
    # đuốc (thân và đế)
    for tx in (0.12, 0.88):
        _line(ctx, (tx * W, 0.92 * H), (tx * W, 0.50 * H), 8, dark, ol=True)
        _fillp(ctx, [((tx - 0.018) * W, 0.49 * H), ((tx + 0.018) * W, 0.49 * H),
                     ((tx + 0.010) * W, 0.53 * H), ((tx - 0.010) * W, 0.53 * H)], gold, ol=True, lw=1.2)
    # vignette, nặng hơn khi tối
    edge = max(0.0, 1.0 - E["amb"]) * 0.6
    g = cairo.RadialGradient(0.5 * W, 0.5 * H, 0.3 * H, 0.5 * W, 0.5 * H, 0.8 * W)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.0)
    g.add_color_stop_rgba(1, 0, 0, 0, edge)
    ctx.set_source(g)
    ctx.rectangle(-0.2 * W, -0.2 * H, 1.4 * W, 1.4 * H)
    ctx.fill()


def _near_live(ctx, W, H, E):
    """Ngọn lửa đuốc và đèn lồng nhấp nháy (vẽ mỗi khung)."""
    t = E["t"]
    for tx in (0.12, 0.88):
        fx = tx * W
        _glow(ctx, fx, 0.44 * H, 0.14 * H, (1.0, 0.55, 0.15), 0.45 * E["warm"])
        for i in range(3):
            flick = 1.0 + 0.15 * math.sin(t * 11.0 + i * 2.1 + tx * 9.0)
            r = H * (0.035 - 0.008 * i) * flick
            sway = math.sin(t * 7.0 + i) * 0.004 * W
            _disk(ctx, fx + sway, 0.45 * H - i * 0.012 * H, r, (1.0, 0.85 - 0.25 * i, 0.30 - 0.12 * i), 0.95)


# ---------------------------------------------------------------- cache
def _surface(key, W, H, painter, E):
    """Trả về ImageSurface đã vẽ (có đệm PAD ngang), tạo một lần cho mỗi khóa."""
    if key in _cache:
        return _cache[key]
    pad = int(PAD_FRAC * W)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W + 2 * pad, H)
    c = cairo.Context(s)
    c.translate(pad, 0)
    painter(c, W, H, E)
    if len(_cache) > 24:
        _cache.clear()
    _cache[key] = (s, pad)
    return _cache[key]


def _blit(ctx, surf_pad, off, W):
    surf, pad = surf_pad
    off = max(-pad + 1, min(pad - 1, off))
    ctx.set_source_surface(surf, -pad + off * 0, 0)
    ctx.paint()


# ---------------------------------------------------------------- API
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh Cung điện Hoa Lư. cam_x (m) gây thị sai: far 5%, mid 25%, near 100%."""
    E = dict(TOD.get(tod, TOD["morning"]))
    E["t"] = t
    E["tod"] = tod if tod in TOD else "morning"
    names = ["sky", "far", "mid", "near"] if layer == "all" else [layer]
    for name in names:
        if name not in PARALLAX:
            continue
        ctx.save()
        off = cam_x * PX_PER_M * PARALLAX[name]
        key = (name, W, H, E["tod"], round(E["amb"], 2))
        if name == "sky":
            surf = _surface(key, W, H, _sky, E)
            ctx.translate(-off, 0)
            _blit(ctx, surf, 0, W)
        elif name == "far":
            surf = _surface(key, W, H, _far, E)
            ctx.translate(-off, 0)
            _blit(ctx, surf, 0, W)
        elif name == "mid":
            surf = _surface(key + ("mid",), W, H, _mid_static, E)
            ctx.translate(-off, 0)
            _blit(ctx, surf, 0, W)
            _mid_live(ctx, W, H, E)
        else:
            surf = _surface(key + ("near",), W, H, _near_static, E)
            ctx.translate(-off, 0)
            _blit(ctx, surf, 0, W)
            _near_live(ctx, W, H, E)
        ctx.restore()
