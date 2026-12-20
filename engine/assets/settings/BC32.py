# -*- coding: utf-8 -*-
"""BC32 - Trại Tống bờ bắc (preset camp). Bối cảnh cắt giấy 2D, thị sai 3 lớp.

Chỉ dùng math, random.Random(seed) cố định, cairo ctx do bên gọi truyền vào.
u = H/720. Thị sai: far 5%, mid 25%, near 100% của cam_x * PPM.
Cờ Tống: nền xanh chàm, chữ 宋 trắng ngà (khác cờ đỏ của Trần).
"""
import math
import random

META = {"id": "BC32", "ten": "Trại Tống bờ bắc", "layers": ["sky", "far", "mid", "near"]}
PPM = 6.0
PARALLAX = {"far": 0.05, "mid": 0.25, "near": 1.0}
OUTLINE = (0.10, 0.07, 0.05)
WHITE = (1.0, 1.0, 1.0)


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
RIVER = _hex("#5E8FA0")
IRON = _hex("#8A8F94")
ROPE_C = (0.31, 0.23, 0.16)
STONE = (0.55, 0.53, 0.50)
BAMBOO = _hex("#7E9A4A")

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
TREES_FAR = [(_R.random(), 0.8 + _R.random() * 1.0, _R.random() < 0.4) for _ in range(22)]
RIVER_SPARK = [(_R.random(), _R.random()) for _ in range(18)]
TUFTS = [(_R.random(), 0.6 + _R.random() * 0.8, 0.8 + _R.random() * 0.4) for _ in range(24)]


# ---------------------------------------------------------------- tiện ích
def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _mul(a, k):
    return tuple(min(1.0, max(0.0, a[i] * k[i])) for i in range(3))


def _lit(c, L):
    k = [(L["amb"][i] * 0.55 + L["lit"][i] * 0.45) * 1.1 for i in range(3)]
    return _mul(c, k)


def _air(c, L, k):
    return _mix(c, L["bot"], k)


def _shadow_col(c, L):
    return _mul(_lit(c, L), (0.66, 0.64, 0.74))


def _rim(L):
    return _mix(L["lit"], (1, 1, 1), 0.35)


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
    return [x for x in (b - P, b, b + P) if -0.15 * W < x < 1.15 * W]


def _shadow(ctx, x, by, w, h, L, u):
    d = L["sdir"] * h * L["ratio"]
    ctx.set_source_rgba(0.05, 0.03, 0.02, 0.34 if L["sun_on"] else 0.18)
    ctx.move_to(x - w / 2, by)
    ctx.line_to(x + w / 2, by)
    ctx.line_to(x + w / 2 + d, by + 5 * u)
    ctx.line_to(x - w / 2 + d, by + 5 * u)
    ctx.close_path()
    ctx.fill()


def _glow(ctx, x, y, r, rgb, a):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a * 0.35)
    ctx.arc(x, y, r, 0, math.tau)
    ctx.fill()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a * 0.5)
    ctx.arc(x, y, r * 0.55, 0, math.tau)
    ctx.fill()


# ---------------------------------------------------------------- bầu trời
def _sky(ctx, W, H, t, L):
    n = 7
    band = H * 0.74 / n
    for i in range(n):
        ctx.set_source_rgb(*_mix(L["top"], L["bot"], (i / (n - 1)) ** 1.6))
        ctx.rectangle(0, i * band, W, band + 1)
        ctx.fill()
    if L["star"] > 0:
        for fx, fy, r, ph in STARS:
            a = L["star"] * (0.5 + 0.5 * math.sin(t * 2.0 + ph))
            _circ(ctx, fx * W, fy * H, r * H / 720, (1, 1, 0.95), ol=False, a=a)
    sx, sy = L["sun"][0] * W, L["sun"][1] * H
    rr = L["sun_r"] * H
    if L["sun_on"]:
        _circ(ctx, sx, sy, rr * 2.4, L["sun_col"], ol=False, a=0.12)
        _circ(ctx, sx, sy, rr * 1.7, L["sun_col"], ol=False, a=0.2)
        _circ(ctx, sx, sy, rr, L["sun_col"], ol=False)
    else:
        _circ(ctx, sx, sy, rr, (0.90, 0.92, 0.85), ol=False)
        _circ(ctx, sx + rr * 0.45, sy - rr * 0.2, rr * 0.9, L["top"], ol=False)
    cw = _lit(WHITE, L)
    cdk = _shadow_col(WHITE, L)
    for fx, fy, s, sp in CLOUDS:
        cx = ((fx * W + t * sp * 12) % (W + 320)) - 160
        cy = fy * H
        cs = s * H / 720
        cc = _mix(cw, L["bot"], 0.15)
        _circ(ctx, cx + 4 * cs, cy + 8 * cs, 28 * cs, _mix(cdk, L["bot"], 0.2), ol=False, a=0.8)
        _circ(ctx, cx + 36 * cs, cy + 6 * cs, 26 * cs, _mix(cdk, L["bot"], 0.2), ol=False, a=0.8)
        _circ(ctx, cx, cy, 26 * cs, cc, ol=False, a=0.94)
        _circ(ctx, cx + 30 * cs, cy - 8 * cs, 32 * cs, cc, ol=False, a=0.94)
        _circ(ctx, cx + 62 * cs, cy, 24 * cs, cc, ol=False, a=0.94)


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
    tc = _air(_lit(TREE_FAR, L), L, 0.40)
    tsh = _air(_shadow_col(TREE_FAR, L), L, 0.40)
    tr = _air(_lit(WOOD_DK, L), L, 0.4)
    for fx, r, pine in TREES_FAR:
        for x in _xs(fx, off, W):
            by = 0.61 * H
            s = r * u
            _seg(ctx, (x, by), (x, by - 14 * s), 3 * s, tr, ol=False)
            if pine:
                _poly(ctx, [(x - 13 * s, by - 10 * s), (x + 13 * s, by - 10 * s), (x, by - 46 * s)], tc, ol=False)
                _poly(ctx, [(x, by - 46 * s), (x + 13 * s, by - 10 * s), (x + 1 * s, by - 10 * s)], tsh, ol=False)
            else:
                _circ(ctx, x, by - 24 * s, 15 * s, tc, ol=False)
                _circ(ctx, x + 5 * s, by - 20 * s, 10 * s, tsh, ol=False, a=0.8)
                _circ(ctx, x - 8 * s, by - 30 * s, 9 * s, _mix(tc, L["lit"], 0.12), ol=False)
    ry0, ry1 = 0.60 * H, 0.655 * H
    wave = 3 * u * math.sin(off * 0.01)
    rv = _air(_lit(RIVER, L), L, 0.35)
    _poly(ctx, [(0, ry0 + wave), (W, ry0 - wave), (W, ry1 - wave), (0, ry1 + wave)], rv, ol=False)
    ctx.set_source_rgba(0.05, 0.1, 0.15, 0.18)
    ctx.rectangle(0, ry0, W, 3 * u)
    ctx.fill()
    ctx.set_line_width(1.4)
    for fx, fy in RIVER_SPARK:
        for x in _xs(fx, off * 0.5, W):
            y = ry0 + (ry1 - ry0) * (0.2 + 0.6 * fy)
            ctx.set_source_rgba(1, 1, 0.95, 0.35 + 0.25 * math.sin(t * 2 + fx * 9))
            ctx.move_to(x - 10 * u, y)
            ctx.line_to(x + 10 * u, y)
            ctx.stroke()


# ---------------------------------------------------------------- vật thể giữa (mid)
def _tent(ctx, x, by, u, L):
    hw, ht = 82 * u, 120 * u
    ap = (x, by - ht)
    _shadow(ctx, x, by, 2 * hw, ht, L, u)
    lit = _lit(CANVAS, L)
    sh = _shadow_col(CANVAS, L)
    sd = L["sdir"]
    _poly(ctx, [(x - hw, by), ap, (x + hw, by)], lit, ol=False)
    _poly(ctx, [ap, (x + sd * hw, by), (x, by)], sh, ol=False)
    for k in (-0.5, 0.5):  # đường chỉ vải
        ctx.set_line_width(1)
        ctx.set_source_rgba(0.3, 0.22, 0.15, 0.4)
        ctx.move_to(ap[0] + k * 6 * u, ap[1] + 8 * u)
        ctx.line_to(x + k * hw * 1.2, by)
        ctx.stroke()
    for sgn in (-1, 1):
        a = (x + sgn * hw * 0.6, by - 0.4 * ht)
        b = (x + sgn * hw * 1.2, by + 2 * u)
        _seg(ctx, a, b, 1.6 * u, ROPE_C, ol=False)
        _seg(ctx, (b[0], b[1] - 5 * u), (b[0], b[1] + 3 * u), 3 * u, WOOD_DK, ol=False)
    # cửa lều + vạt mở
    _poly(ctx, [(x - 20 * u, by), (x, by - 66 * u), (x + 20 * u, by)], (0.16, 0.11, 0.08), lw=1.2)
    _poly(ctx, [(x - 20 * u, by), (x, by - 66 * u), (x - 8 * u, by)], sh, lw=1.0)
    _poly(ctx, [(x + 20 * u, by), (x, by - 66 * u), (x + 8 * u, by)], lit, lw=1.0)
    ctx.set_line_width(2.0)
    ctx.set_source_rgb(*OUTLINE)
    ctx.move_to(x - hw, by)
    ctx.line_to(*ap)
    ctx.line_to(x + hw, by)
    ctx.stroke()
    _seg(ctx, ap, (x, ap[1] - 12 * u), 2.5 * u, WOOD_DK)
    _poly(ctx, [(x, ap[1] - 12 * u), (x + 16 * u, ap[1] - 8 * u), (x, ap[1] - 3 * u)], _lit(BANNER, L), lw=1.0)
    ctx.set_line_width(1.6 * u)
    ctx.set_source_rgba(*_rim(L), 0.7 if L["sun_on"] else 0.25)
    sx = -sd
    ctx.move_to(x + sx * hw * 0.97, by - 3 * u)
    ctx.line_to(x + sx * 3 * u, ap[1] + 4 * u)
    ctx.stroke()


def _banner(ctx, x, by, u, t, L):
    top = by - 190 * u
    _shadow(ctx, x, by, 6 * u, 40 * u, L, u)
    _seg(ctx, (x, by), (x, top), 4 * u, WOOD)
    _circ(ctx, x, top - 3 * u, 4 * u, _lit((0.85, 0.7, 0.3), L))
    w = math.sin(t * 2.6 + x * 0.02) * 5 * u
    col = _lit(BANNER, L)
    _poly(ctx, [(x + 2, top), (x + 70 * u + w, top + 4 * u), (x + 68 * u, top + 52 * u + w * 0.5),
                (x + 2, top + 60 * u)], col)
    ctx.set_source_rgba(1, 1, 1, 0.12)
    ctx.rectangle(x + 2, top + 2 * u, 66 * u, 6 * u)
    ctx.fill()
    ctx.select_font_face("Noto Serif CJK SC", 0, 1)
    ctx.set_font_size(26 * u)
    ext = ctx.text_extents("宋")
    ctx.move_to(x + 35 * u - ext.width / 2, top + 38 * u)
    ctx.set_source_rgb(*_lit(BANNER_TXT, L))
    ctx.show_text("宋")


def _trebuchet(ctx, x, by, u, L):
    _shadow(ctx, x, by, 130 * u, 190 * u, L, u)
    wood = _lit(WOOD, L)
    wdk = _shadow_col(WOOD, L)
    _poly(ctx, [(x - 80 * u, by - 10 * u), (x + 80 * u, by - 10 * u), (x + 80 * u, by), (x - 80 * u, by)], wdk)
    for sx in (-80, 80):
        _circ(ctx, x + sx * u, by - 6 * u, 8 * u, wdk)
    _seg(ctx, (x - 48 * u, by - 8 * u), (x - 5 * u, by - 145 * u), 10 * u, wdk)
    _seg(ctx, (x + 48 * u, by - 8 * u), (x + 5 * u, by - 145 * u), 10 * u, wood)
    _seg(ctx, (x - 40 * u, by - 20 * u), (x + 30 * u, by - 80 * u), 4 * u, wood)
    pv = (x, by - 145 * u)
    ang = math.radians(-38)
    ux, uy = math.cos(ang), math.sin(ang)
    end = (pv[0] + ux * 170 * u, pv[1] + uy * 170 * u)
    back = (pv[0] - ux * 68 * u, pv[1] - uy * 68 * u)
    _seg(ctx, back, end, 9 * u, wood)
    _seg(ctx, back, (back[0], back[1] + 22 * u), 2 * u, ROPE_C, ol=False)
    _poly(ctx, [(back[0] - 18 * u, back[1] + 20 * u), (back[0] + 18 * u, back[1] + 20 * u),
                (back[0] + 18 * u, back[1] + 52 * u), (back[0] - 18 * u, back[1] + 52 * u)], _lit(IRON, L))
    _seg(ctx, (back[0] - 18 * u, back[1] + 36 * u), (back[0] + 18 * u, back[1] + 36 * u), 1.5 * u, _shadow_col(IRON, L), ol=False)
    sl = (end[0] + 16 * u, end[1] + 46 * u)
    _seg(ctx, end, sl, 1.6 * u, ROPE_C)
    _circ(ctx, sl[0], sl[1], 7 * u, _lit(STONE, L))
    _circ(ctx, pv[0], pv[1], 6 * u, _lit(IRON, L))


def _fire(ctx, x, by, u, t, L):
    g = 0.05 + 0.4 * L["star"] + (0.12 if L["ratio"] > 1.3 else 0)
    _glow(ctx, x, by - 12 * u, 70 * u, (1.0, 0.6, 0.2), g)
    for i in range(7):
        a = i / 7 * math.tau
        _circ(ctx, x + math.cos(a) * 17 * u, by + math.sin(a) * 4 * u, 5 * u, _lit(STONE, L))
    _seg(ctx, (x - 14 * u, by - 3 * u), (x + 12 * u, by + 1 * u), 5 * u, WOOD, ol=False)
    _seg(ctx, (x + 14 * u, by - 3 * u), (x - 10 * u, by + 1 * u), 5 * u, WOOD_DK, ol=False)
    fl = math.sin(t * 9) * 2.5 * u
    _poly(ctx, [(x - 11 * u, by - 2 * u), (x + 11 * u, by - 2 * u), (x + fl, by - 36 * u)], (1.0, 0.5, 0.12), lw=1.0)
    _poly(ctx, [(x - 5 * u, by - 2 * u), (x + 5 * u, by - 2 * u), (x + fl * 0.5, by - 20 * u)], (1.0, 0.85, 0.35), ol=False)
    for i in range(3):
        ph = (t * 0.25 + i / 3.0) % 1.0
        sx = x + math.sin(ph * 6 + i) * 12 * u
        _circ(ctx, sx, by - 40 * u - ph * 150 * u, (6 + ph * 16) * u, (0.6, 0.6, 0.62), ol=False, a=0.4 * (1 - ph))


def _crates(ctx, x, by, u, L):
    wd, wdk = _lit(WOOD, L), _shadow_col(WOOD, L)
    _shadow(ctx, x + 20 * u, by, 60 * u, 40 * u, L, u)
    for bx, s in ((x, 1.0), (x + 34 * u, 0.8)):
        w = 28 * u * s
        _poly(ctx, [(bx, by), (bx + w, by), (bx + w, by - w), (bx, by - w)], wd, lw=1.4)
        _poly(ctx, [(bx + w * 0.5, by), (bx + w, by), (bx + w, by - w), (bx + w * 0.5, by - w)], wdk, ol=False)
        _seg(ctx, (bx, by), (bx + w, by - w), 1.5 * u, wdk, ol=False)
        _seg(ctx, (bx, by - w), (bx + w, by), 1.5 * u, wdk, ol=False)
    bx = x - 26 * u  # thùng tròn
    _poly(ctx, [(bx - 12 * u, by), (bx + 12 * u, by), (bx + 14 * u, by - 16 * u), (bx + 12 * u, by - 32 * u),
                (bx - 12 * u, by - 32 * u), (bx - 14 * u, by - 16 * u)], wd, lw=1.4)
    for yy in (8, 24):
        _seg(ctx, (bx - 13 * u, by - yy * u), (bx + 13 * u, by - yy * u), 2 * u, _lit(IRON, L), ol=False)


def _rack(ctx, x, by, u, L):
    wd = _lit(WOOD, L)
    _shadow(ctx, x, by, 80 * u, 90 * u, L, u)
    _seg(ctx, (x - 38 * u, by), (x - 38 * u, by - 56 * u), 5 * u, wd)
    _seg(ctx, (x + 38 * u, by), (x + 38 * u, by - 56 * u), 5 * u, wd)
    _seg(ctx, (x - 40 * u, by - 40 * u), (x + 40 * u, by - 40 * u), 4 * u, wd)
    for i, k in enumerate((-24, -8, 8, 24)):
        tip = (x + k * u + 8 * u, by - 118 * u)
        _seg(ctx, (x + k * u - 4 * u, by - 2 * u), tip, 2.6 * u, wd)
        _poly(ctx, [(tip[0] + 4 * u, tip[1] + 2 * u), (tip[0] - 1 * u, tip[1] - 14 * u), (tip[0] - 4 * u, tip[1] + 2 * u)],
              _lit(IRON, L), lw=1.0)
    _circ(ctx, x + 22 * u, by - 22 * u, 14 * u, _lit((0.62, 0.48, 0.25), L))
    _circ(ctx, x + 22 * u, by - 22 * u, 4 * u, _lit((0.85, 0.7, 0.3), L), ol=False)


def _mid(ctx, W, H, t, L, off, u):
    gy = 0.66 * H
    _poly(ctx, [(0, gy), (W, gy), (W, H), (0, H)], _lit(GRASS, L), ol=False)
    # sáng/tối theo chiều sâu mặt đất
    ctx.set_source_rgba(L["lit"][0], L["lit"][1], L["lit"][2], 0.10 if L["sun_on"] else 0.0)
    ctx.rectangle(0, gy, W, 0.08 * H)
    ctx.fill()
    ctx.set_source_rgba(0.05, 0.05, 0.1, 0.16)
    ctx.rectangle(0, 0.86 * H, W, 0.14 * H)
    ctx.fill()
    _poly(ctx, [(0, gy + 6 * u), (W, gy + 6 * u), (W, gy + 12 * u), (0, gy + 12 * u)], _lit(GRASS_DK, L), ol=False)
    # hàng rào: gộp thành vài path
    fy = 0.70 * H
    step = 24 * u
    n = int(W / step) + 3
    sd = L["sdir"]
    ctx.set_source_rgba(0.05, 0.03, 0.02, 0.3)
    ctx.rectangle(0, fy, W, 5 * u)
    ctx.fill()
    for i in range(n):
        sx = (i * step + off) % (W + step) - step / 2
        ctx.move_to(sx - 8 * u, fy)
        ctx.line_to(sx + 8 * u, fy)
        ctx.line_to(sx + 8 * u, fy - 52 * u)
        ctx.line_to(sx, fy - 60 * u)
        ctx.line_to(sx - 8 * u, fy - 52 * u)
        ctx.close_path()
    ctx.set_source_rgb(*_lit(WOOD, L))
    ctx.fill_preserve()
    ctx.set_line_width(1.2)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke()
    for i in range(n):  # mặt tối
        sx = (i * step + off) % (W + step) - step / 2
        h0 = sx if sd > 0 else sx - 8 * u
        ctx.rectangle(h0, fy - 52 * u, 8 * u, 52 * u)
    ctx.set_source_rgba(0.08, 0.04, 0.03, 0.3)
    ctx.fill()
    for yy in (18, 38):  # thanh ngang buộc dây
        _seg(ctx, (0, fy - yy * u), (W, fy - yy * u), 3 * u, _shadow_col(WOOD, L), ol=False)
    by = 0.74 * H
    for f in (0.08, 0.34, 0.60, 0.86):
        for x in _xs(f, off, W):
            _tent(ctx, x, by, u, L)
    for x in _xs(0.15, off, W):
        _rack(ctx, x, by + 20 * u, u, L)
    for x in _xs(0.195, off, W):
        _crates(ctx, x, by + 24 * u, u, L)
    for x in _xs(0.235, off, W):
        _banner(ctx, x, by + 6 * u, u, t + x * 0.003, L)
    for x in _xs(0.44, off, W):
        _trebuchet(ctx, x, by + 14 * u, u, L)
    for x in _xs(0.30, off, W):
        _fire(ctx, x, by + 32 * u, u, t, L)


# ---------------------------------------------------------------- tiền cảnh (near)
def _bamboo(ctx, ex, top_y, H, u, L):
    c, cd = _lit(BAMBOO, L), _shadow_col(BAMBOO, L)
    for k, (dx, hh) in enumerate(((0, 0), (14, 60), (-13, 100))):
        x = ex + dx * u
        ty = top_y + hh * u
        _seg(ctx, (x, H), (x, ty), 9 * u, c if k != 1 else cd)
        y = H - 40 * u
        while y > ty + 10 * u:
            _seg(ctx, (x - 5.5 * u, y), (x + 5.5 * u, y), 2.5 * u, cd, ol=False)
            y -= 52 * u
        for s in (-1, 1):
            _poly(ctx, [(x, ty + 24 * u), (x + s * 34 * u, ty + 10 * u), (x + s * 6 * u, ty + 32 * u)], c, lw=1.0)


def _near(ctx, W, H, t, L, off, u):
    gy = 0.90 * H
    _poly(ctx, [(0, gy), (W, gy), (W, H), (0, H)], _lit(EARTH, L), ol=False)
    ctx.set_source_rgba(0.05, 0.03, 0.02, 0.18)
    ctx.rectangle(0, gy, W, 4 * u)
    ctx.fill()
    col = _lit(GRASS_DK, L)
    col2 = _mix(_lit(GRASS, L), L["lit"], 0.15)
    for fx, hh, sw in TUFTS:
        x = (fx * W + off * 0.02) % W
        h = hh * 38 * u
        sway = math.sin(t * 1.6 + fx * 10) * 2 * u
        for c, sc in ((col, 1.0), (col2, 0.7)):
            ctx.set_source_rgb(*c)
            for lean in (-0.35, 0.0, 0.35):
                ctx.move_to(x - 4 * u * sc, gy + 6 * u)
                ctx.line_to(x + lean * h * sw * sc + sway, gy + 4 * u - h * sc)
                ctx.line_to(x + 4 * u * sc, gy + 6 * u)
                ctx.close_path()
            ctx.fill()
    for ex, top_y, big in ((0.04 * W, 0.50 * H, True), (0.965 * W, 0.58 * H, False)):
        ex += off * 0.02
        if big:
            _bamboo(ctx, ex, top_y, H, u, L)
        else:
            _seg(ctx, (ex, H), (ex, top_y), 10 * u, _lit(WOOD_DK, L))
            _seg(ctx, (ex, top_y + 30 * u), (ex - 26 * u, top_y + 6 * u), 2 * u, _lit(WOOD_DK, L))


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
