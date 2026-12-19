# -*- coding: utf-8 -*-
"""BC32 - Trại Tống bờ bắc (preset camp). Bối cảnh cắt giấy 2D, thị sai 3 lớp.

Quy ước:
- Chỉ dùng math, random.Random(seed) cố định, và ctx pycairo do bên gọi truyền vào.
- Mốc chiều cao: u = H/720.
- Thị sai: far 5%, mid 25%, near 100% của cam_x * PPM.
- Cờ Tống: nền xanh chàm, chữ 宋 ngà.
"""
import math
import random

META = {"id": "BC32", "ten": "Trại Tống bờ bắc", "layers": ["sky", "far", "mid", "near"]}

PPM = 6.0
PARALLAX = {"far": 0.05, "mid": 0.25, "near": 1.0}
OUTLINE = (0.10, 0.07, 0.05)
WHITE = (1.0, 1.0, 1.0)
ROPE_C = (0.31, 0.23, 0.16)


def _hex(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


CANVAS = _hex("#D7C9A5")
WOOD = _hex("#6D4C2F")
WOOD_DK = _hex("#4A3220")
BANNER = _hex("#1F3A5F")
BANNER_TXT = (0.96, 0.92, 0.78)
GRASS = _hex("#6F8F4A")
GRASS_DK = _hex("#4D6B34")
EARTH = _hex("#9C7A4E")
HILL_FAR = _hex("#7C8C86")
TREE_FAR = _hex("#3F5A45")
TREE_MID = _hex("#2F4A38")
RIVER = _hex("#5E8FA0")
IRON = _hex("#8A8F94")

TOD = {
    "dawn": {"top": (0.32, 0.36, 0.52), "bot": (0.98, 0.68, 0.45), "sun": (0.14, 0.52),
             "sun_col": (1.0, 0.75, 0.45), "lit": (1.0, 0.84, 0.70), "amb": (0.50, 0.45, 0.60),
             "ratio": 1.4, "sdir": 1, "sun_on": True, "star": 0.0, "sun_r": 0.05},
    "morning": {"top": (0.38, 0.62, 0.88), "bot": (0.85, 0.93, 0.98), "sun": (0.20, 0.22),
                "sun_col": (1.0, 0.97, 0.85), "lit": (1.0, 0.97, 0.90), "amb": (0.68, 0.74, 0.82),
                "ratio": 0.9, "sdir": 1, "sun_on": True, "star": 0.0, "sun_r": 0.045},
    "noon": {"top": (0.28, 0.55, 0.95), "bot": (0.72, 0.88, 1.0), "sun": (0.50, 0.07),
             "sun_col": (1.0, 1.0, 0.95), "lit": (1.0, 1.0, 0.97), "amb": (0.80, 0.84, 0.90),
             "ratio": 0.18, "sdir": 1, "sun_on": True, "star": 0.0, "sun_r": 0.04},
    "dusk": {"top": (0.22, 0.18, 0.38), "bot": (0.95, 0.48, 0.22), "sun": (0.86, 0.60),
             "sun_col": (1.0, 0.55, 0.25), "lit": (1.0, 0.66, 0.45), "amb": (0.55, 0.42, 0.50),
             "ratio": 1.7, "sdir": -1, "sun_on": True, "star": 0.3, "sun_r": 0.05},
    "night": {"top": (0.02, 0.03, 0.08), "bot": (0.09, 0.11, 0.24), "sun": (0.80, 0.16),
              "sun_col": (0.85, 0.90, 1.0), "lit": (0.38, 0.44, 0.66), "amb": (0.20, 0.24, 0.42),
              "ratio": 0.5, "sdir": -1, "sun_on": False, "star": 1.0, "sun_r": 0.035},
}

_R = random.Random(32)
STARS = [(_R.random(), _R.random() * 0.45, 0.6 + _R.random() * 1.2, _R.random() * 6.28) for _ in range(40)]
CLOUDS = [(_R.random(), 0.10 + _R.random() * 0.22, 0.8 + _R.random() * 0.6, 0.5 + _R.random() * 1.0)
          for _ in range(6)]
TREES_FAR = [(_R.random(), 0.8 + _R.random() * 1.2) for _ in range(18)]
TREES_MID = [(_R.random(), 0.9 + _R.random() * 0.5, _R.random()) for _ in range(12)]
RIVER_SPARK = [(_R.random(), _R.random()) for _ in range(14)]
TUFTS = [(_R.random(), 0.6 + _R.random() * 0.8, 0.8 + _R.random() * 0.4) for _ in range(30)]


# ---------------------------------------------------------------- tiện ích
def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _mul(a, k):
    return tuple(min(1.0, max(0.0, a[i] * k[i])) for i in range(3))


def _lit(c, L):
    k = [L["amb"][i] * 0.55 + L["lit"][i] * 0.45 for i in range(3)]
    return _mul(c, [x * 1.1 for x in k])


def _air(c, L, k):
    return _mix(c, L["bot"], k)


def _shade(c, L):
    return _mul(_lit(c, L), (0.62, 0.60, 0.72))


def _rim(c, L):
    return _mix(_lit(c, L), L["sun_col"], 0.35)


def _poly(ctx, pts, rgb, ol=True, lw=1.6):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgb(*rgb)
    if ol:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        ctx.set_source_rgb(*OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _circ(ctx, x, y, r, rgb, ol=True, a=1.0):
    ctx.new_path()
    ctx.arc(x, y, max(0.1, r), 0, math.tau)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    if ol:
        ctx.fill_preserve()
        ctx.set_line_width(1.6)
        ctx.set_source_rgb(*OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _seg(ctx, p, q, w, rgb, ol=True):
    ctx.set_line_cap(1)
    if ol:
        ctx.set_line_width(w + 2.5)
        ctx.set_source_rgb(*OUTLINE)
        ctx.move_to(*p)
        ctx.line_to(*q)
        ctx.stroke()
    ctx.set_line_width(w)
    ctx.set_source_rgb(*rgb)
    ctx.move_to(*p)
    ctx.line_to(*q)
    ctx.stroke()


def _xs(f, off, W):
    P = 2.0 * W
    b = (f * P + off) % P
    return [x for x in (b - P, b, b + P) if -0.3 * W < x < 1.3 * W]


def _shadow(ctx, x, by, w, h, L, u):
    """bóng đổ dài theo hướng mặt trời: đậm hơn khi có nắng, nhạt khi trăng."""
    d = L["sdir"] * h * L["ratio"]
    ctx.set_source_rgba(0.05, 0.03, 0.02, 0.42 if L["sun_on"] else 0.22)
    ctx.move_to(x - w / 2, by)
    ctx.line_to(x + w / 2, by)
    ctx.line_to(x + w / 2 + d, by + 2.5 * u)
    ctx.line_to(x - w / 2 + d, by + 2.5 * u)
    ctx.close_path()
    ctx.fill()


def _contact(ctx, x, by, w, u, L):
    """bóng tiếp xúc tối dưới chân vật thể."""
    ctx.set_source_rgba(0.04, 0.02, 0.02, 0.50 if L["sun_on"] else 0.28)
    ctx.save()
    ctx.translate(x, by)
    ctx.scale(w, 5 * u)
    ctx.arc(0, 0, 1, 0, math.tau)
    ctx.restore()
    ctx.fill()


# ---------------------------------------------------------------- bầu trời
def _sky(ctx, W, H, t, L):
    n = 7
    band = H * 0.74 / n
    for i in range(n):
        c = _mix(L["top"], L["bot"], (i / (n - 1)) ** 1.6)
        ctx.set_source_rgb(*c)
        ctx.rectangle(0, i * band, W, band + 1)
        ctx.fill()
    if L["star"] > 0:
        for fx, fy, r, ph in STARS:
            a = L["star"] * (0.5 + 0.5 * math.sin(t * 2.0 + ph))
            _circ(ctx, fx * W, fy * H, r * H / 720, (1, 1, 0.95), ol=False, a=a)
    sx, sy = L["sun"][0] * W, L["sun"][1] * H
    rr = L["sun_r"] * H
    if L["sun_on"]:
        _circ(ctx, sx, sy, rr * 3.4, L["sun_col"], ol=False, a=0.10)
        _circ(ctx, sx, sy, rr * 2.2, L["sun_col"], ol=False, a=0.20)
        _circ(ctx, sx, sy, rr, L["sun_col"], ol=False)
    else:
        _circ(ctx, sx, sy, rr, (0.90, 0.92, 0.85), ol=False)
        _circ(ctx, sx + rr * 0.45, sy - rr * 0.2, rr * 0.9, L["top"], ol=False)
    cw = _lit(WHITE, L)
    for fx, fy, s, sp in CLOUDS:
        cx = ((fx * W + t * sp * 12) % (W + 320)) - 160
        cy = fy * H
        cs = s * H / 720
        cc = _mix(cw, L["bot"], 0.15)
        _circ(ctx, cx, cy, 26 * cs, cc, ol=False, a=0.92)
        _circ(ctx, cx + 30 * cs, cy - 8 * cs, 32 * cs, cc, ol=False, a=0.92)
        _circ(ctx, cx + 62 * cs, cy, 24 * cs, cc, ol=False, a=0.92)


# ---------------------------------------------------------------- xa (far)
def _ridge(ctx, W, H, base, amp, off, ph, col):
    pts = [(-20.0, H)]
    x = -20.0
    while x <= W + 20:
        xx = x + off
        y = base - amp * (0.5 + 0.3 * math.sin(2 * math.pi * xx / (W * 0.9) + ph)
                          + 0.2 * math.sin(2 * math.pi * xx / (W * 0.37) + ph * 1.7))
        pts.append((x, y))
        x += 24
    pts.append((W + 20.0, H))
    _poly(ctx, pts, col, ol=False)
    ctx.set_line_width(1.2)
    ctx.set_source_rgba(OUTLINE[0], OUTLINE[1], OUTLINE[2], 0.45)
    ctx.move_to(*pts[1])
    for p in pts[2:-1]:
        ctx.line_to(*p)
    ctx.stroke()


def _far(ctx, W, H, t, L, off, u):
    base = 0.56 * H
    _ridge(ctx, W, H, base - 0.10 * H, 0.10 * H, off, 0.4, _air(_lit(HILL_FAR, L), L, 0.55))
    _ridge(ctx, W, H, base, 0.07 * H, off, 2.1, _air(_lit(HILL_FAR, L), L, 0.35))
    for fx, r in TREES_FAR:
        for x in _xs(fx, off, W):
            _circ(ctx, x, 0.60 * H - 6 * u, r * 12 * u, _air(_lit(TREE_FAR, L), L, 0.45), ol=False)
    ry0, ry1 = 0.60 * H, 0.655 * H
    wave = 3 * u * math.sin(off * 0.01)
    rv = _air(_lit(RIVER, L), L, 0.35)
    _poly(ctx, [(0, ry0 + wave), (W, ry0 - wave), (W, ry1 - wave), (0, ry1 + wave)], rv, ol=False)
    for fx, fy in RIVER_SPARK:
        for x in _xs(fx, off * 0.5, W):
            y = ry0 + (ry1 - ry0) * (0.2 + 0.6 * fy)
            ctx.set_source_rgba(1, 1, 0.95, 0.35 + 0.25 * math.sin(t * 2 + fx * 9))
            ctx.set_line_width(1.4)
            ctx.move_to(x - 10 * u, y)
            ctx.line_to(x + 10 * u, y)
            ctx.stroke()


# ---------------------------------------------------------------- vật thể giữa (mid)
def _pine(ctx, x, by, h, L, u):
    """thông bốn tầng, tán tối ở mặt khuất, mặt sáng phía mặt trời."""
    _shadow(ctx, x, by, h * 0.35, h * 0.3, L, u)
    _contact(ctx, x, by, h * 0.18, u, L)
    _seg(ctx, (x, by), (x, by - h * 0.22), 4.5 * u, _shade(WOOD, L))
    dark = _shade(TREE_MID, L)
    lit = _rim(TREE_MID, L)
    for k in range(4):
        yb = by - h * (0.18 + k * 0.19)
        w = h * (0.30 - k * 0.055)
        top = yb - h * 0.30
        _poly(ctx, [(x - w, yb), (x, top), (x + w, yb)], dark, lw=1.3)
        s = 1.0 if L["sdir"] > 0 else -1.0
        _poly(ctx, [(x, top), (x + s * w, yb), (x, yb)], lit, ol=False)


def _tent(ctx, x, by, u, L):
    hw, ht = 80 * u, 120 * u
    ap = (x, by - ht)
    _shadow(ctx, x, by, 2 * hw, ht, L, u)
    lit = _lit(CANVAS, L)
    sh = _shade(CANVAS, L)
    if L["sdir"] > 0:
        _poly(ctx, [(x - hw, by), ap, (x + hw, by)], lit, ol=False)
        _poly(ctx, [ap, (x + hw, by), (x, by)], sh, ol=False)
    else:
        _poly(ctx, [(x - hw, by), ap, (x + hw, by)], sh, ol=False)
        _poly(ctx, [ap, (x - hw, by), (x, by)], lit, ol=False)
    _seg(ctx, (x - hw * 0.6, by - 55 * u), (x - hw * 1.15, by), 1.8 * u, ROPE_C)
    _seg(ctx, (x + hw * 0.6, by - 55 * u), (x + hw * 1.15, by), 1.8 * u, ROPE_C)
    # cửa lều có khung gỗ và tấm che
    _poly(ctx, [(x - 20 * u, by), (x, by - 62 * u), (x + 20 * u, by)], (0.20, 0.14, 0.10), lw=1.2)
    _seg(ctx, (x - 24 * u, by - 62 * u), (x + 24 * u, by - 62 * u), 2 * u, WOOD)
    _circ(ctx, ap[0], ap[1] - 3 * u, 2.8 * u, _lit(IRON, L), ol=False)
    ctx.set_line_width(2.0)
    ctx.set_source_rgb(*OUTLINE)
    ctx.move_to(x - hw, by); ctx.line_to(*ap); ctx.line_to(x + hw, by); ctx.stroke()


def _banner(ctx, x, by, u, t, L):
    top = by - 210 * u
    _contact(ctx, x, by, 14 * u, u, L)
    _seg(ctx, (x, by), (x, top), 4.5 * u, WOOD)
    w = math.sin(t * 2.6 + x * 0.02) * 6 * u
    col = _lit(BANNER, L)
    _poly(ctx, [(x + 2, top), (x + 84 * u + w, top + 5 * u), (x + 80 * u, top + 68 * u + w * 0.5),
                (x + 2, top + 74 * u)], col)
    # đường viền ngà quanh cờ để đọc được từ xa
    ctx.set_line_width(2.2 * u)
    ctx.set_source_rgb(*_lit(BANNER_TXT, L))
    ctx.rectangle(x + 8 * u, top + 6 * u, 68 * u, 62 * u)
    ctx.stroke()
    ctx.select_font_face("Noto Serif CJK SC", 0, 1)
    ctx.set_font_size(40 * u)
    ext = ctx.text_extents("宋")
    ctx.move_to(x + 42 * u - ext.width / 2, top + 48 * u)
    ctx.set_source_rgb(*_lit(BANNER_TXT, L))
    ctx.show_text("宋")


def _trebuchet(ctx, x, by, u, L):
    _shadow(ctx, x, by, 130 * u, 190 * u, L, u)
    _contact(ctx, x, by, 90 * u, u, L)
    wood = _lit(WOOD, L)
    _poly(ctx, [(x - 75 * u, by - 10 * u), (x + 75 * u, by - 10 * u), (x + 75 * u, by), (x - 75 * u, by)], wood)
    _seg(ctx, (x - 45 * u, by), (x - 5 * u, by - 150 * u), 11 * u, wood)
    _seg(ctx, (x + 45 * u, by), (x + 5 * u, by - 150 * u), 11 * u, wood)
    pv = (x, by - 150 * u)
    ang = math.radians(-38)
    ux, uy = math.cos(ang), math.sin(ang)
    end = (pv[0] + ux * 150 * u, pv[1] + uy * 150 * u)
    back = (pv[0] - ux * 70 * u, pv[1] - uy * 70 * u)
    _seg(ctx, back, end, 10 * u, wood)
    _poly(ctx, [(back[0] - 18 * u, back[1] - 16 * u), (back[0] + 18 * u, back[1] - 16 * u),
                (back[0] + 18 * u, back[1] + 4 * u), (back[0] - 18 * u, back[1] + 4 * u)], _lit(IRON, L))
    _seg(ctx, end, (end[0] - 24 * u, end[1] + 46 * u), 1.8 * u, ROPE_C)
    _circ(ctx, pv[0], pv[1], 7 * u, _lit(IRON, L))


def _fire(ctx, x, by, u, t, L):
    """đống lửa: quầng nhẹ, ngọn lửa nhiều lớp, khói bay lên."""
    glow = _mix(L["sun_col"], (1.0, 0.5, 0.1), 0.5)
    _circ(ctx, x, by - 18 * u, 55 * u, glow, ol=False, a=0.08 if L["sun_on"] else 0.20)
    _seg(ctx, (x - 16 * u, by - 2 * u), (x + 16 * u, by + 3 * u), 5 * u, WOOD, ol=False)
    _seg(ctx, (x - 14 * u, by + 2 * u), (x + 12 * u, by - 4 * u), 5 * u, WOOD, ol=False)
    flick = math.sin(t * 9) * 3 * u
    layers = (((1.0, 0.35, 0.08), 12, 46), ((1.0, 0.65, 0.15), 8, 34), ((1.0, 0.92, 0.40), 4, 20))
    for col, half, hgt in layers:
        _poly(ctx, [(x - half * u, by - 2 * u), (x + half * u, by - 2 * u),
                    (x + flick * 0.5, by - hgt * u)], col, ol=False)
    for i in range(3):
        ph = (t * 0.25 + i / 3.0) % 1.0
        sx = x + math.sin(ph * 6 + i) * 10 * u
        sy = by - 50 * u - ph * 150 * u
        _circ(ctx, sx, sy, (5 + ph * 16) * u, (0.6, 0.6, 0.62), ol=False, a=0.40 * (1 - ph))


def _barrels(ctx, x, by, u, L):
    _shadow(ctx, x, by, 52 * u, 26 * u, L, u)
    _contact(ctx, x + 13 * u, by, 40 * u, u, L)
    for i in range(2):
        bx = x + i * 28 * u
        _poly(ctx, [(bx - 11 * u, by), (bx + 11 * u, by), (bx + 11 * u, by - 28 * u), (bx - 11 * u, by - 28 * u)],
              _lit(WOOD, L), lw=1.4)
        for yy in (-22, -6):
            _seg(ctx, (bx - 11 * u, by + yy * u), (bx + 11 * u, by + yy * u), 2 * u, _lit(IRON, L), ol=False)


def _spear_rack(ctx, x, by, u, L):
    """giá cắm giáo: hai cột gỗ, thanh ngang và năm cán giáo song song có mũi sắt."""
    _shadow(ctx, x, by, 50 * u, 60 * u, L, u)
    _seg(ctx, (x - 22 * u, by), (x - 22 * u, by - 70 * u), 6 * u, WOOD)
    _seg(ctx, (x + 22 * u, by), (x + 22 * u, by - 70 * u), 6 * u, WOOD)
    _seg(ctx, (x - 26 * u, by - 44 * u), (x + 26 * u, by - 44 * u), 4.5 * u, WOOD)
    for i in range(5):
        sx = x - 16 * u + i * 8 * u
        _seg(ctx, (sx, by - 44 * u), (sx, by - 128 * u), 2.4 * u, WOOD)
        _poly(ctx, [(sx - 3 * u, by - 128 * u), (sx, by - 140 * u), (sx + 3 * u, by - 128 * u)],
              _lit(IRON, L), lw=1.0)


def _fence(ctx, W, gy, off, u, L):
    """hàng rào cọc gỗ nhọn, đầu cọc có khía sáng."""
    step = 18 * u
    n = int(W / step) + 4
    for i in range(n):
        sx = (i * step + off) % (W + step) - step / 2
        _poly(ctx, [(sx - 7 * u, gy), (sx + 7 * u, gy), (sx + 7 * u, gy - 56 * u), (sx, gy - 64 * u),
                    (sx - 7 * u, gy - 56 * u)], _lit(WOOD, L), lw=1.2)
        _seg(ctx, (sx + 2 * u, gy - 52 * u), (sx + 2 * u, gy - 4 * u), 1.4 * u, _rim(WOOD, L), ol=False)


def _mid(ctx, W, H, t, L, off, u):
    gy = 0.66 * H
    _poly(ctx, [(0, gy), (W, gy), (W, H), (0, H)], _lit(GRASS, L), ol=False)
    _poly(ctx, [(0, gy + 6 * u), (W, gy + 6 * u), (W, gy + 12 * u), (0, gy + 12 * u)], _lit(GRASS_DK, L), ol=False)
    by_tree = 0.64 * H
    for fx, h, ph in TREES_MID:
        for x in _xs(fx, off, W):
            _pine(ctx, x, by_tree, h * 150 * u, L, u)
    _fence(ctx, W, 0.70 * H, off, u, L)
    by = 0.74 * H
    for f in (0.10, 0.36, 0.62, 0.88):
        for x in _xs(f, off, W):
            _tent(ctx, x, by, u, L)
    for f in (0.24, 0.50, 0.76):
        for x in _xs(f, off, W):
            _banner(ctx, x - 6 * u, by + 6 * u, u, t + f * 5, L)
    for x in _xs(0.47, off, W):
        _trebuchet(ctx, x, by + 14 * u, u, L)
    for x in _xs(0.22, off, W):
        _barrels(ctx, x, by + 22 * u, u, L)
    for x in _xs(0.34, off, W):
        _fire(ctx, x, by + 30 * u, u, t, L)


# ---------------------------------------------------------------- tiền cảnh (near)
def _near(ctx, W, H, t, L, off, u):
    gy = 0.90 * H
    _poly(ctx, [(0, gy), (W, gy), (W, H), (0, H)], _lit(EARTH, L), ol=False)
    for fx, hh, sw in TUFTS:
        x = fx * W + math.sin(t * 1.6 + fx * 10) * 2 * u + off * 0.02
        h = hh * 46 * u
        col = _lit(GRASS_DK, L)
        for lean in (-0.35, 0.0, 0.35):
            tip = (x + lean * h * sw, gy + 4 * u - h)
            _poly(ctx, [(x - 5 * u, gy + 6 * u), (x + 5 * u, gy + 6 * u), tip], col, lw=1.2)
    for ex, top_y in ((0.035 * W, 0.42 * H), (0.965 * W, 0.50 * H)):
        ex = ex + off * 0.02
        _seg(ctx, (ex, H), (ex, top_y), 11 * u, WOOD_DK)
        _seg(ctx, (ex, top_y + 30 * u), (ex - 26 * u, top_y + 6 * u), 2.5 * u, WOOD_DK)
    cx = 0.12 * W + off * 0.02
    for dx, dy in ((0, 0), (36, 0), (18, -30)):
        _shadow(ctx, cx + (dx + 17) * u, gy + 30 * u + dy * u, 34 * u, 28 * u, L, u)
        _poly(ctx, [(cx + dx * u, gy + 30 * u + dy * u), (cx + (dx + 34) * u, gy + 30 * u + dy * u),
                    (cx + (dx + 34) * u, gy + 2 * u + dy * u), (cx + dx * u, gy + 2 * u + dy * u)],
              _lit(WOOD, L), lw=1.6)
    _spear_rack(ctx, 0.86 * W + off * 0.02, gy + 40 * u, u, L)


# ---------------------------------------------------------------- API
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """vẽ bối cảnh trại Tống; khung W x H px."""
    L = TOD.get(tod, TOD["morning"])
    u = H / 720.0
    names = ["sky", "far", "mid", "near"] if layer == "all" else [layer]
    ctx.save()
    for name in names:
        if name == "sky":
            _sky(ctx, W, H, t, L)
        elif name == "far":
            _far(ctx, W, H, t, L, -cam_x * PPM * PARALLAX["far"], u)
        elif name == "mid":
            _mid(ctx, W, H, t, L, -cam_x * PPM * PARALLAX["mid"], u)
        elif name == "near":
            _near(ctx, W, H, t, L, -cam_x * PPM * PARALLAX["near"], u)
    ctx.restore()
