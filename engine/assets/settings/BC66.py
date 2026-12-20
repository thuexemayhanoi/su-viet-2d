# -*- coding: utf-8 -*-
"""BC66 – Ấp Tây Sơn – thành Quy Nhơn. Bối cảnh cắt giấy 2D bằng cairo.
Lớp: sky | far (núi 5%) | mid (tường thành, cổng, đuốc 25%) | near (đất, cây, nhà tranh 100%).
Chỉ dùng math, pycairo và random.Random(seed) cố định."""
import math
import random
import cairo

META = {"id": "BC66", "ten": "Ấp Tây Sơn – thành Quy Nhơn",
        "layers": ["sky", "far", "mid", "near"],
        "loai": "Thành", "preset": "fortress", "phim": "P46",
        "gio_thoi_tiet": "Đêm", "parallax": "núi, thành", "tod_mac_dinh": "night"}

TAU = math.tau
OUTLINE = (0.10, 0.07, 0.05)
PPM_VIEW = 60.0
FACTOR = {"far": 0.05, "mid": 0.25, "near": 1.0}
PER_MID = 1.5
PER_NEAR = 1.6
GROUND_Y = 0.86
WALL_TOP, WALL_BOT = 0.50, 0.76

TOD = {
    "dawn":    {"top": (0.30, 0.34, 0.55), "bot": (0.98, 0.66, 0.46), "sun": (0.06, 0.74),
                "sun_c": (1.00, 0.72, 0.45), "moon": None, "amb": 0.80, "tint": (0.30, 0.25, 0.45),
                "tint_a": 0.12, "shadow": 0.22, "torch": 0.35, "stars": 0.15, "cloud": 0.45},
    "morning": {"top": (0.42, 0.64, 0.86), "bot": (0.86, 0.92, 0.96), "sun": (0.22, 0.24),
                "sun_c": (1.00, 0.95, 0.80), "moon": None, "amb": 0.95, "tint": (0.5, 0.5, 0.6),
                "tint_a": 0.0, "shadow": 0.30, "torch": 0.0, "stars": 0.0, "cloud": 0.7},
    "noon":    {"top": (0.36, 0.66, 0.92), "bot": (0.80, 0.92, 1.00), "sun": (0.50, 0.10),
                "sun_c": (1.00, 1.00, 0.92), "moon": None, "amb": 1.0, "tint": (0.5, 0.5, 0.6),
                "tint_a": 0.0, "shadow": 0.38, "torch": 0.0, "stars": 0.0, "cloud": 0.8},
    "dusk":    {"top": (0.20, 0.18, 0.38), "bot": (0.96, 0.50, 0.30), "sun": (0.90, 0.78),
                "sun_c": (1.00, 0.62, 0.30), "moon": None, "amb": 0.70, "tint": (0.35, 0.22, 0.40),
                "tint_a": 0.18, "shadow": 0.25, "torch": 0.8, "stars": 0.4, "cloud": 0.5},
    "night":   {"top": (0.02, 0.03, 0.09), "bot": (0.09, 0.11, 0.20), "sun": None, "moon": (0.74, 0.16),
                "sun_c": None, "amb": 0.42, "tint": (0.10, 0.14, 0.30), "tint_a": 0.45,
                "shadow": 0.12, "torch": 1.0, "stars": 1.0, "cloud": 0.0},
}

_rng = random.Random(66)
STARS = [(_rng.random(), _rng.random() * 0.45, _rng.random() * TAU) for _ in range(60)]
CLOUDS = [(_rng.random(), 0.12 + _rng.random() * 0.2, 0.10 + _rng.random() * 0.06) for _ in range(5)]


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _shade(c, k):
    return tuple(min(1.0, v * k) for v in c)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _poly(ctx, pts, rgb, a=1.0, outline=True, lw=1.6):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _c(ctx, rgb, a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE, a)
        ctx.stroke()
    else:
        ctx.fill()


def _rect(ctx, x, y, w, h, rgb, a=1.0, outline=False, lw=1.4):
    _poly(ctx, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], rgb, a, outline, lw)


def _ell(ctx, cx, cy, rx, ry, rgb, a=1.0):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    ctx.fill()


def _circle(ctx, x, y, r, rgb, a=1.0, outline=True):
    ctx.new_path()
    ctx.arc(x, y, r, 0, TAU)
    _c(ctx, rgb, a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(1.5)
        _c(ctx, OUTLINE, a)
        ctx.stroke()
    else:
        ctx.fill()


def _seg(ctx, p, q, w, rgb, a=1.0, outline=True):
    ctx.set_line_cap(1)
    if outline:
        ctx.set_line_width(w + 2.5)
        _c(ctx, OUTLINE, a)
        ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()
    ctx.set_line_width(w)
    _c(ctx, rgb, a)
    ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()


def _glow(ctx, x, y, r, rgb, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, rgb[0], rgb[1], rgb[2], a)
    g.add_color_stop_rgba(1, rgb[0], rgb[1], rgb[2], 0.0)
    ctx.new_path()
    ctx.set_source(g)
    ctx.rectangle(x - r, y - r, 2 * r, 2 * r)
    ctx.fill()


def _hash(i):
    x = (int(i) * 2654435761) & 0xFFFFFFFF
    x ^= x >> 13
    return (x % 1000) / 1000.0


# ---------------------------------------------------------------- bầu trời
def _sky(ctx, W, H, t, L):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *L["top"])
    g.add_color_stop_rgb(1, *L["bot"])
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()
    if L["stars"] > 0:
        _c(ctx, (0.95, 0.96, 1.0), L["stars"] * (0.65 + 0.3 * math.sin(t * 2.2)))
        for sx, sy, ph in STARS:
            ctx.rectangle(sx * W, sy * H, 2.2, 2.2)
        ctx.fill()
    if L["moon"]:
        mx, my = L["moon"][0] * W, L["moon"][1] * H
        _glow(ctx, mx, my, H * 0.22, (0.85, 0.88, 1.0), 0.28)
        _circle(ctx, mx, my, H * 0.035, (0.93, 0.93, 0.82), outline=False)
        _circle(ctx, mx + H * 0.012, my - H * 0.008, H * 0.03, _mix((0.93, 0.93, 0.82), L["top"], 0.25), 0.55, False)
    if L["sun"]:
        sx, sy = L["sun"][0] * W, L["sun"][1] * H
        _glow(ctx, sx, sy, H * 0.35, L["sun_c"], 0.45)
        _circle(ctx, sx, sy, H * 0.05, L["sun_c"], outline=False)
    if L["cloud"] > 0:
        col = _mix(L["bot"], (1, 1, 1), 0.65)
        for fx, fy, sp in CLOUDS:
            cx = ((fx + t * sp * 0.02) % 1.3 - 0.15) * W
            cy = fy * H
            _ell(ctx, cx, cy + H * 0.008, W * 0.08, H * 0.025, _shade(col, 0.88), L["cloud"] * 0.8)
            _ell(ctx, cx, cy, W * 0.08, H * 0.022, col, L["cloud"] * 0.8)
            _ell(ctx, cx + W * 0.03, cy - H * 0.012, W * 0.05, H * 0.02, col, L["cloud"] * 0.8)


# ---------------------------------------------------------------- núi
_RIDGE = ((1, 0.10, 0.3), (2, 0.07, 1.1), (3, 0.05, 2.0), (5, 0.025, 0.4), (9, 0.012, 2.7))


def _ridge_y(xw, P, H, base, amp=1.0):
    s = 0.0
    for k, a, ph in _RIDGE:
        s += a * math.sin(TAU * k * xw / P + ph)
    return H * (base - amp * s)


def _far(ctx, W, H, off, L):
    P = 2.0 * W
    dark = (0.13, 0.17, 0.22) if L["stars"] > 0.5 else (0.36, 0.48, 0.52)
    cols = (_mix(L["bot"], dark, 0.55), _mix(L["bot"], dark, 0.35))
    for i, (b, ph_off) in enumerate(((0.52, 0.0), (0.60, 0.7))):
        pts = [(sx, _ridge_y((sx + off + ph_off * W) % P, P, H, b, 1.0 if i == 0 else 0.6))
               for sx in range(0, W + 9, 10)]
        pts += [(W + 8, H * 0.8), (0, H * 0.8)]
        _poly(ctx, pts, cols[i], outline=False)
    _rect(ctx, 0, H * 0.56, W, H * 0.14, L["bot"], 0.18)


# ---------------------------------------------------------------- thành
def _banner(ctx, x, ytop, h, t, ph):
    _seg(ctx, (x, ytop), (x, ytop + h), 3, (0.30, 0.20, 0.12))
    w = 6 * math.sin(t * 2 + ph)
    _poly(ctx, [(x, ytop + 4), (x + 34, ytop + 6 + w), (x + 30, ytop + h * 0.55 + w),
                (x + 34, ytop + h * 0.8), (x, ytop + h * 0.82)], (0.55, 0.10, 0.08), lw=1.2)
    _rect(ctx, x + 4, ytop + 8, 3, h * 0.6, (0.95, 0.78, 0.25))


def _lantern(ctx, x, y, L, t, ph):
    _seg(ctx, (x, y - 26), (x, y - 14), 1.5, OUTLINE, outline=False)
    _ell(ctx, x, y, 9, 11, (0.80, 0.14, 0.08))
    _ell(ctx, x - 3, y - 3, 2.5, 4, (1.0, 0.7, 0.3), 0.8)
    if L["torch"] > 0:
        _glow(ctx, x, y, 55, (1.0, 0.62, 0.25), 0.45 * L["torch"] * (0.85 + 0.15 * math.sin(t * 6 + ph)))


def _torch(ctx, x, y, L, t, ph):
    _rect(ctx, x - 5, y - 16, 10, 16, (0.28, 0.22, 0.18), outline=True, lw=1.2)
    _rect(ctx, x - 9, y - 19, 18, 4, (0.22, 0.17, 0.14), outline=True, lw=1)
    if L["torch"] > 0:
        f = 0.8 + 0.2 * math.sin(t * 11 + ph)
        _glow(ctx, x, y - 30, 100, (1.0, 0.55, 0.20), 0.55 * L["torch"] * f)
        _ell(ctx, x, y - 28, 6 * f, 11 * f, (1.0, 0.82, 0.35), 0.95 * L["torch"])
        _ell(ctx, x, y - 24, 3.5, 6, (1.0, 0.95, 0.7), 0.9 * L["torch"])


def _courses(ctx, x0, x1, y0, y1, step, col):
    ctx.new_path()
    y = y0 + step
    while y < y1:
        ctx.move_to(x0, y); ctx.line_to(x1, y)
        y += step
    ctx.set_line_width(1); _c(ctx, col, 0.8); ctx.stroke()


def _gate(ctx, cx, H, L, t):
    ty = WALL_TOP * H - 150
    base = WALL_BOT * H
    stone = _shade((0.52, 0.47, 0.40), L["amb"])
    _ell(ctx, cx + 20, base + 4, 150, 9, (0, 0, 0), L["shadow"] + 0.15)
    _rect(ctx, cx - 110, ty + 20, 220, base - ty - 20, stone, outline=True, lw=2)
    _courses(ctx, cx - 110, cx + 110, ty + 20, base, 26, _shade(stone, 0.7))
    _rect(ctx, cx - 110, ty + 20, 22, base - ty - 20, _shade(stone, 0.78))
    _rect(ctx, cx + 92, ty + 20, 18, base - ty - 20, _shade(stone, 1.12), 0.6)
    for k in range(3):   # bậc thềm
        _rect(ctx, cx - 50 - k * 6, base - 6 + k * 0, 100 + k * 12, 6, _shade(stone, 0.9 - k * 0.1), outline=True, lw=1)
    # cổng vòm + cánh gỗ
    ctx.new_path()
    ctx.move_to(cx - 38, base); ctx.line_to(cx - 38, base - 90)
    ctx.arc(cx, base - 90, 38, math.pi, 0); ctx.line_to(cx + 38, base); ctx.close_path()
    _c(ctx, (0.08, 0.05, 0.04)); ctx.fill_preserve(); ctx.set_line_width(2.5); _c(ctx, OUTLINE); ctx.stroke()
    wood = _shade((0.36, 0.22, 0.12), L["amb"] + 0.2)
    for sgn in (-1, 1):
        x0 = cx if sgn < 0 else cx + 1
        _rect(ctx, x0 - (34 if sgn < 0 else 0), base - 92, 34, 92, wood, outline=True, lw=1.2)
        for yy in (base - 70, base - 40, base - 14):
            _circle(ctx, cx + sgn * 18, yy, 2.2, (0.85, 0.65, 0.25), outline=False)
    _seg(ctx, (cx, base - 92), (cx, base), 2, OUTLINE, outline=False)
    _rect(ctx, cx - 28, base - 150, 56, 18, (0.45, 0.10, 0.08), outline=True, lw=1.5)   # biển hiệu
    _rect(ctx, cx - 22, base - 146, 44, 2, (0.95, 0.78, 0.25))
    # mái
    roof = _shade((0.20, 0.13, 0.10), 0.6 + L["amb"] * 0.4)
    _poly(ctx, [(cx - 170, ty + 36), (cx - 120, ty + 6), (cx - 40, ty - 6), (cx + 40, ty - 6),
                (cx + 120, ty + 6), (cx + 170, ty + 36), (cx + 120, ty + 22), (cx, ty + 4),
                (cx - 120, ty + 22)], roof, lw=2)
    _rect(ctx, cx - 120, ty + 22, 240, 6, (0, 0, 0), L["shadow"] + 0.1)   # bóng mái đổ xuống tường
    _poly(ctx, [(cx - 90, ty + 2), (cx - 60, ty - 30), (cx + 60, ty - 30), (cx + 90, ty + 2)], roof, lw=2)
    _seg(ctx, (cx - 60, ty - 30), (cx + 60, ty - 30), 3, (0.88, 0.70, 0.30), outline=False)
    _lantern(ctx, cx - 150, ty + 52, L, t, 0.0)
    _lantern(ctx, cx + 150, ty + 52, L, t, 1.3)
    _banner(ctx, cx - 70, ty - 60, 120, t, 0.0)
    _banner(ctx, cx + 70, ty - 60, 120, t, 2.0)


def _tower(ctx, cx, H, L, t):
    top = 0.30 * H
    base = WALL_BOT * H
    stone = _shade((0.50, 0.45, 0.38), L["amb"])
    _ell(ctx, cx + 25, base + 3, 85, 7, (0, 0, 0), L["shadow"] + 0.15)
    _rect(ctx, cx - 60, top + 30, 120, base - top - 30, stone, outline=True, lw=2)
    _courses(ctx, cx - 60, cx + 60, top + 30, base, 24, _shade(stone, 0.7))
    _rect(ctx, cx - 60, top + 30, 24, base - top - 30, _shade(stone, 0.78))
    for i in range(4):
        _rect(ctx, cx - 60 + i * 32, top + 18, 24, 14, stone, outline=True, lw=1.2)
    _poly(ctx, [(cx - 80, top + 18), (cx, top - 14), (cx + 80, top + 18), (cx + 60, top + 18),
                (cx, top), (cx - 60, top + 18)], _shade((0.20, 0.13, 0.10), 0.6 + L["amb"] * 0.4), lw=1.8)
    _rect(ctx, cx - 14, top + 80, 28, 40, (0.10, 0.07, 0.05))
    if L["torch"] > 0:
        _rect(ctx, cx - 10, top + 96, 20, 20, (1.0, 0.72, 0.30), 0.85 * L["torch"])
        _glow(ctx, cx, top + 106, 60, (1.0, 0.6, 0.25), 0.4 * L["torch"])


def _wall(ctx, W, H, off, L):
    yt, yb = WALL_TOP * H, WALL_BOT * H
    stone = _shade((0.46, 0.42, 0.36), L["amb"])
    # nền đất chân thành, lấp khoảng trống đến mặt đất gần
    _rect(ctx, 0, yb, W, H - yb, _shade((0.30, 0.25, 0.17), L["amb"]))
    _rect(ctx, 0, yt, W, yb - yt, stone)
    rh = H * 0.035
    line = _shade(stone, 0.65)
    ctx.new_path()
    r, yy = 0, yt
    while yy < yb:
        ctx.move_to(0, yy); ctx.line_to(W, yy)
        sx = -((off + (0 if r % 2 == 0 else 20)) % 40)
        while sx < W + 40:
            ctx.move_to(sx, yy); ctx.line_to(sx, min(yy + rh, yb))
            sx += 40
        r += 1; yy += rh
    ctx.set_line_width(1); _c(ctx, line); ctx.stroke()
    ctx.new_path()
    r, yy = 0, yt
    while yy < yb:
        sx = -((off + (0 if r % 2 == 0 else 20)) % 40)
        while sx < W + 40:
            if _hash(math.floor((sx + off) / 40) * 7 + r) > 0.6:
                ctx.rectangle(sx + 1, yy + 1, 38, rh - 2)
            sx += 40
        r += 1; yy += rh
    _c(ctx, _shade(stone, 1.1), 0.5); ctx.fill()
    g = cairo.LinearGradient(0, yb - 40, 0, yb)   # tối dần về chân tường
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0, 0, 0, L["shadow"] + 0.15)
    ctx.set_source(g); ctx.rectangle(0, yb - 40, W, 40); ctx.fill()
    ctx.new_path()
    sx = -(off % 28)
    while sx < W + 28:
        _rect(ctx, sx + 4, yt - 14, 16, 14, stone, outline=True, lw=1.2)
        _rect(ctx, sx + 4, yt - 14, 5, 14, _shade(stone, 0.8))
        sx += 28
    _seg(ctx, (0, yt), (W, yt), 2, OUTLINE, outline=False)
    _seg(ctx, (0, yb), (W, yb), 2, OUTLINE, outline=False)


def _mid(ctx, W, H, off, L, t):
    Pm = PER_MID * W
    _wall(ctx, W, H, off, L)
    for base, fn in ((0.5, "gate"), (0.18, "tower"), (0.82, "tower")):
        for k in (-1, 0, 1):
            sx = base * Pm - off + k * Pm
            if -260 < sx < W + 260:
                if fn == "gate":
                    _gate(ctx, sx, H, L, t)
                else:
                    _tower(ctx, sx, H, L, t)
    for i, frac in enumerate((0.07, 0.31, 0.40, 0.62, 0.90)):
        for k in (-1, 0, 1):
            sx = frac * Pm - off + k * Pm
            if -60 < sx < W + 60 and abs(sx - W * 0.5) > 260:
                _torch(ctx, sx, WALL_TOP * H, L, t, i * 1.7)


# ---------------------------------------------------------------- near
def _banyan(ctx, x, y, s, L, lit_right):
    a = L["amb"]
    _poly(ctx, [(x - 9 * s, y), (x + 9 * s, y), (x + 5 * s, y - 80 * s), (x - 5 * s, y - 80 * s)],
          _shade((0.36, 0.26, 0.16), a + 0.2), lw=1.6)
    d = 1 if lit_right else -1
    _rect(ctx, x - (9 if d > 0 else -2) * s, y - 80 * s, 7 * s, 80 * s, (0.2, 0.13, 0.08), 0.5)
    for dx, dy, r in ((-40, -120, 42), (30, -130, 46), (-6, -160, 50), (60, -100, 34), (-70, -90, 30), (0, -95, 40)):
        cx, cy = x + dx * s, y + dy * s
        _circle(ctx, cx, cy, r * s, _shade((0.15, 0.31, 0.16), a + 0.1))
        _circle(ctx, cx + d * 0.35 * r * s, cy - 0.25 * r * s, r * s * 0.55, _shade((0.26, 0.45, 0.22), a + 0.1), outline=False)


def _palm(ctx, x, y, s, t, ph, L):
    wind = 3 * math.sin(t * 1.3 + ph)
    top = (x + 18 * s + wind, y - 130 * s)
    ctx.new_path()
    ctx.move_to(x, y)
    ctx.curve_to(x + 14 * s, y - 60 * s, x + 6 * s, y - 100 * s, top[0], top[1])
    ctx.set_line_cap(1)
    ctx.set_line_width(11 * s + 3); _c(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(9 * s); _c(ctx, _shade((0.45, 0.33, 0.18), L["amb"] + 0.2)); ctx.stroke()
    for ang in (-170, -130, -80, -30, 20, 160):
        a = math.radians(ang + wind * 0.5)
        ex = top[0] + math.cos(a) * 70 * s
        ey = top[1] + math.sin(a) * 40 * s + 28 * s
        mx = (top[0] + ex) / 2
        my = top[1] + math.sin(a) * 40 * s - 14 * s
        ctx.new_path()
        ctx.move_to(*top)
        ctx.curve_to(mx, my, mx, my, ex, ey)
        ctx.set_line_width(7 * s + 2); _c(ctx, OUTLINE); ctx.stroke_preserve()
        ctx.set_line_width(5 * s); _c(ctx, _shade((0.16, 0.36, 0.18), L["amb"] + 0.2)); ctx.stroke()


def _hut(ctx, x, y, s, L, lit_right):
    w, h = 90 * s, 58 * s
    wall = _shade((0.70, 0.55, 0.32), L["amb"])
    _rect(ctx, x - w / 2, y - h, w, h, wall, outline=True, lw=1.6)
    sx0 = x + w * 0.2 if lit_right else x - w * 0.5
    _rect(ctx, sx0, y - h, w * 0.3, h, _shade(wall, 0.75))
    _poly(ctx, [(x - w * 0.68, y - h + 4 * s), (x, y - h - 52 * s), (x + w * 0.68, y - h + 4 * s)],
          _shade((0.62, 0.50, 0.24), L["amb"]), lw=1.8)
    _rect(ctx, x - 9 * s, y - 34 * s, 18 * s, 34 * s, (0.12, 0.08, 0.05))
    if L["torch"] > 0.3:
        _glow(ctx, x, y - 36 * s, 50 * s, (1.0, 0.6, 0.25), 0.25 * L["torch"])
        _rect(ctx, x - 5 * s, y - 40 * s, 10 * s, 6 * s, (1.0, 0.75, 0.35), 0.8 * L["torch"])


def _shadow_under(ctx, x, y, r, L, sun_x):
    _ell(ctx, x + (0.5 - sun_x) * 1.2 * r, y, r * 1.1, r * 0.22, (0, 0, 0), L["shadow"] + 0.1)


def _near(ctx, W, H, off, L, t):
    y0 = GROUND_Y * H
    sun_x = L["sun"][0] if L["sun"] else L["moon"][0]
    lit_right = sun_x > 0.5
    pts = [(sx, y0 + 5 * math.sin(TAU * (sx + off) / 240.0)) for sx in range(0, W + 13, 12)]
    pts += [(W + 12, H), (0, H)]
    _poly(ctx, pts, _shade((0.24, 0.32, 0.17), L["amb"]), lw=2)
    _rect(ctx, 0, H * 0.94, W, H * 0.06, _shade((0.15, 0.12, 0.09), L["amb"]))
    for i in range(18):
        gx = (i * 97) % W
        gy = H * 0.93 + 4 * _hash(i)
        _poly(ctx, [(gx, gy), (gx + 5, gy - 10), (gx + 9, gy)], _shade((0.20, 0.30, 0.14), L["amb"]), lw=1)
    Pn = PER_NEAR * W
    items = ((0.04, "palm", 1.1), (0.11, "banyan", 1.0), (0.19, "hut", 1.0),
             (0.64, "hut", 0.9), (0.80, "palm", 0.95), (0.93, "banyan", 1.2))
    dl = []
    for frac, kind, s in items:
        for k in (-1, 0, 1):
            sx = frac * Pn - off + k * Pn
            if sx < -150 or sx > W + 150 or 0.22 * W < sx < 0.78 * W:
                continue
            dl.append((sx, kind, s))
    dl.sort(key=lambda it: it[1] != "banyan")
    for sx, kind, s in dl:
        if kind == "palm":
            _shadow_under(ctx, sx, y0 + 10 * s, 40 * s, L, sun_x)
            _palm(ctx, sx, y0 + 12 * s, s, t, sx * 0.01, L)
        elif kind == "banyan":
            _shadow_under(ctx, sx, y0 + 10 * s, 70 * s, L, sun_x)
            _banyan(ctx, sx, y0 + 10 * s, s, L, lit_right)
        else:
            _shadow_under(ctx, sx, y0 + 14 * s, 50 * s, L, sun_x)
            _hut(ctx, sx, y0 + 14 * s, s, L, lit_right)


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC66. Khung W x H pixel. cam_x tính bằng mét (60 m = chiều rộng khung)."""
    L = TOD.get(tod, TOD["morning"])
    ppm = W / PPM_VIEW
    layers = ["sky", "far", "mid", "near"] if layer == "all" else [layer]
    ctx.save()
    for name in layers:
        if name not in FACTOR and name != "sky":
            continue
        off = cam_x * FACTOR.get(name, 0.0) * ppm
        tint_k = 0.0
        if name == "sky":
            _sky(ctx, W, H, t, L)
        elif name == "far":
            _far(ctx, W, H, off, L); tint_k = 0.8
        elif name == "mid":
            _mid(ctx, W, H, off, L, t); tint_k = 1.0
        else:
            _near(ctx, W, H, off, L, t); tint_k = 0.9
        if tint_k and L["tint_a"] > 0:
            _c(ctx, L["tint"], L["tint_a"] * tint_k)
            ctx.rectangle(0, 0, W, H)
            ctx.fill()
    ctx.restore()
