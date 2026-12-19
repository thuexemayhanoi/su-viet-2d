# -*- coding: utf-8 -*-
"""BC66 – Ấp Tây Sơn – thành Quy Nhơn (đêm). Bối cảnh cắt giấy 2D bằng cairo.
Lớp: sky | far (núi, thị sai 5%) | mid (tường thành, cổng, đuốc: 25%) | near (đất, cây, nhà tranh: 100%).
Chỉ dùng math, pycairo và random.Random(seed) cố định. Không đọc file, không mạng."""
import math
import random
import cairo

META = {"id": "BC66", "ten": "Ấp Tây Sơn – thành Quy Nhơn",
        "layers": ["sky", "far", "mid", "near"],
        "loai": "Thành", "preset": "fortress", "phim": "P46",
        "gio_thoi_tiet": "Đêm", "parallax": "núi, thành", "tod_mac_dinh": "night"}

TAU = math.tau
OUTLINE = (0.10, 0.07, 0.05)
PPM_VIEW = 60.0              # số mét nhìn thấy theo chiều ngang khung
FACTOR = {"far": 0.05, "mid": 0.25, "near": 1.0}
PER_MID = 1.5                # chu kỳ lặp của thành (×W)
PER_NEAR = 1.6               # chu kỳ lặp của cây, nhà (×W)
GROUND_Y = 0.86              # đỉnh mặt đất: lớp near để trống 40–90% chiều cao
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
STARS = [(_rng.random(), _rng.random() * 0.45, _rng.random() * TAU) for _ in range(90)]
CLOUDS = [(_rng.random(), 0.12 + _rng.random() * 0.2, 0.10 + _rng.random() * 0.06) for _ in range(5)]


# ---------------------------------------------------------------- tiện ích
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
    ctx.arc(x, y, r, 0, TAU)
    ctx.fill()


def _hash(i):
    """Số giả ngẫu nhiên cố định theo chỉ số nguyên (không dùng random toàn cục)."""
    x = (i * 2654435761) & 0xFFFFFFFF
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
        for sx, sy, ph in STARS:
            tw = 0.55 + 0.45 * math.sin(t * 2.2 + ph)
            _c(ctx, (0.95, 0.96, 1.0), L["stars"] * tw * 0.9)
            ctx.arc(sx * W, sy * H, 1.3, 0, TAU)
            ctx.fill()
    if L["moon"]:
        mx, my = L["moon"][0] * W, L["moon"][1] * H
        _glow(ctx, mx, my, H * 0.22, (0.85, 0.88, 1.0), 0.28)
        _circle(ctx, mx, my, H * 0.035, (0.93, 0.93, 0.82), outline=False)
        _circle(ctx, mx + H * 0.012, my - H * 0.01, H * 0.03, _mix((0.93, 0.93, 0.82), L["top"], 0.08), 0.0, False)
    if L["sun"]:
        sx, sy = L["sun"][0] * W, L["sun"][1] * H
        _glow(ctx, sx, sy, H * 0.35, L["sun_c"], 0.45)
        _circle(ctx, sx, sy, H * 0.05, L["sun_c"], outline=False)
    for fx, fy, sp in CLOUDS:
        cx = ((fx + t * sp * 0.02) % 1.3 - 0.15) * W
        cy = fy * H
        if L["cloud"] > 0:
            col = _mix(L["bot"], (1, 1, 1), 0.65)
            _ell(ctx, cx, cy, W * 0.08, H * 0.025, col, L["cloud"] * 0.8)
            _ell(ctx, cx + W * 0.03, cy - H * 0.012, W * 0.05, H * 0.02, col, L["cloud"] * 0.8)


# ---------------------------------------------------------------- núi (far)
_RIDGE = ((1, 0.10, 0.3), (2, 0.07, 1.1), (3, 0.05, 2.0), (5, 0.025, 0.4), (9, 0.012, 2.7))


def _ridge_y(xw, P, H, base, amp=1.0):
    s = 0.0
    for k, a, ph in _RIDGE:
        s += a * math.sin(TAU * k * xw / P + ph)
    return H * (base - amp * s)


def _far(ctx, W, H, off, L):
    P = 2.0 * W
    dark = (0.13, 0.17, 0.22) if L["stars"] > 0.5 else (0.36, 0.48, 0.52)
    base_col = _mix(L["bot"], dark, 0.55)
    inner = _mix(L["bot"], dark, 0.35)
    for layer_i, (b, col, ph_off) in enumerate(((0.52, base_col, 0.0), (0.60, inner, 0.7))):
        pts = []
        for sx in range(0, W + 9, 8):
            xw = (sx + off + ph_off * W) % P
            pts.append((sx, _ridge_y(xw, P, H, b, 1.0 if layer_i == 0 else 0.6)))
        pts += [(W + 8, H * 0.75), (0, H * 0.75)]
        _poly(ctx, pts, col, outline=False)
    # sương chân núi
    _rect(ctx, 0, H * 0.56, W, H * 0.12, L["bot"], 0.18, outline=False)


# ---------------------------------------------------------------- thành (mid)
def _banner(ctx, x, ytop, h, L, t, ph):
    red = (0.55, 0.10, 0.08)
    gold = (0.95, 0.78, 0.25)
    _seg(ctx, (x, ytop), (x, ytop + h), 3, (0.30, 0.20, 0.12))
    w = 6 * math.sin(t * 2 + ph)
    _poly(ctx, [(x, ytop + 4), (x + 34, ytop + 6 + w), (x + 30, ytop + h * 0.55 + w),
                (x + 34, ytop + h * 0.8), (x, ytop + h * 0.82)], red, lw=1.2)
    _rect(ctx, x + 4, ytop + 8, 3, h * 0.6, gold, outline=False)


def _lantern(ctx, x, y, L, t, ph):
    _seg(ctx, (x, y - 26), (x, y - 14), 1.5, OUTLINE, outline=False)
    _ell(ctx, x, y, 9, 11, (0.80, 0.14, 0.08), 1.0)
    _ell(ctx, x - 3, y - 3, 2.5, 4, (1.0, 0.7, 0.3), 0.8)
    if L["torch"] > 0:
        f = 0.85 + 0.15 * math.sin(t * 6 + ph)
        _glow(ctx, x, y, 60, (1.0, 0.62, 0.25), 0.45 * L["torch"] * f)


def _torch(ctx, x, y, L, t, ph):
    _rect(ctx, x - 5, y - 16, 10, 16, (0.28, 0.22, 0.18), outline=True, lw=1.2)
    _rect(ctx, x - 9, y - 19, 18, 4, (0.22, 0.17, 0.14), outline=True, lw=1)
    if L["torch"] > 0:
        f = 0.8 + 0.2 * math.sin(t * 11 + ph) + 0.05 * math.sin(t * 23 + ph * 2)
        _glow(ctx, x, y - 30, 110, (1.0, 0.55, 0.20), 0.55 * L["torch"] * f)
        _ell(ctx, x, y - 28, 6 * f, 11 * f, (1.0, 0.82, 0.35), 0.95 * L["torch"])
        _ell(ctx, x, y - 24, 3.5, 6, (1.0, 0.95, 0.7), 0.9 * L["torch"])


def _gate(ctx, cx, H, L, t):
    ty = WALL_TOP * H - 150
    base = WALL_BOT * H
    stone = _shade((0.52, 0.47, 0.40), L["amb"])
    _rect(ctx, cx - 110, ty + 20, 220, base - ty - 20, stone, outline=True, lw=2)
    for r in range(int((base - ty) / 26)):
        yy = ty + 20 + r * 26
        _seg(ctx, (cx - 110, yy), (cx + 110, yy), 1, _shade(stone, 0.7), outline=False)
    _rect(ctx, cx - 110, ty + 20, 22, base - ty - 20, _shade(stone, 0.8), outline=False)
    # cổng vòm
    ctx.new_path()
    ctx.move_to(cx - 38, base); ctx.line_to(cx - 38, base - 90)
    ctx.arc(cx, base - 90, 38, math.pi, 0); ctx.line_to(cx + 38, base); ctx.close_path()
    _c(ctx, (0.08, 0.05, 0.04)); ctx.fill_preserve(); ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    # mái hai tầng cong đuôi
    roof = (0.20, 0.13, 0.10)
    _poly(ctx, [(cx - 170, ty + 36), (cx - 120, ty + 6), (cx - 40, ty - 6), (cx + 40, ty - 6),
                (cx + 120, ty + 6), (cx + 170, ty + 36), (cx + 120, ty + 22), (cx, ty + 4),
                (cx - 120, ty + 22)], roof, lw=2)
    _poly(ctx, [(cx - 90, ty + 2), (cx - 60, ty - 30), (cx + 60, ty - 30), (cx + 90, ty + 2)], roof, lw=2)
    _seg(ctx, (cx - 60, ty - 30), (cx + 60, ty - 30), 3, (0.88, 0.70, 0.30), outline=False)
    _lantern(ctx, cx - 150, ty + 52, L, t, 0.0)
    _lantern(ctx, cx + 150, ty + 52, L, t, 1.3)
    _banner(ctx, cx - 70, ty - 60, 120, L, t, 0.0)
    _banner(ctx, cx + 70, ty - 60, 120, L, t, 2.0)


def _tower(ctx, cx, H, L):
    top = 0.30 * H
    base = WALL_BOT * H
    stone = _shade((0.50, 0.45, 0.38), L["amb"])
    _rect(ctx, cx - 60, top + 30, 120, base - top - 30, stone, outline=True, lw=2)
    _poly(ctx, [(cx - 80, top + 34), (cx, top + 4), (cx + 80, top + 34), (cx + 60, top + 34),
                (cx, top + 16), (cx - 60, top + 34)], (0.20, 0.13, 0.10), lw=1.8)
    _rect(ctx, cx - 14, top + 80, 28, 40, (0.10, 0.07, 0.05), outline=False)


def _wall(ctx, W, H, off, L):
    yt, yb = WALL_TOP * H, WALL_BOT * H
    stone = _shade((0.46, 0.42, 0.36), L["amb"])
    _rect(ctx, 0, yt, W, yb - yt, stone)
    rh = H * 0.035
    rows = int((yb - yt) / rh) + 1
    for r in range(rows):
        yy = yt + r * rh
        _seg(ctx, (0, yy), (W, yy), 1, _shade(stone, 0.65), outline=False)
        shift = 0 if r % 2 == 0 else 20
        start = -((off + shift) % 40)
        j = 0
        sx = start
        while sx < W + 40:
            if _hash(int(math.floor((sx + off) / 40)) * 7 + r) > 0.6:
                _rect(ctx, sx + 1, yy + 1, 38, rh - 2, _shade(stone, 1.08), 0.5)
            _seg(ctx, (sx, yy), (sx, yy + rh), 1, _shade(stone, 0.65), outline=False)
            sx += 40
            j += 1
    # lỗ châu mai
    start = -(off % 28)
    sx = start
    while sx < W + 28:
        _rect(ctx, sx + 4, yt - 14, 16, 14, stone, outline=True, lw=1.2)
        sx += 28
    _seg(ctx, (0, yt), (W, yt), 2, OUTLINE, outline=False)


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
                    _tower(ctx, sx, H, L)
    for i, frac in enumerate((0.07, 0.31, 0.40, 0.62, 0.90)):
        for k in (-1, 0, 1):
            sx = frac * Pm - off + k * Pm
            if -60 < sx < W + 60 and abs(sx - W * 0.5) > 260:
                _torch(ctx, sx, WALL_TOP * H, L, t, i * 1.7)


# ---------------------------------------------------------------- vật gần (near)
def _banyan(ctx, x, y, s, L, lit_right):
    trunk = (0.36, 0.26, 0.16)
    _poly(ctx, [(x - 9 * s, y), (x + 9 * s, y), (x + 5 * s, y - 80 * s), (x - 5 * s, y - 80 * s)], trunk, lw=1.6)
    for dx, dy, r in ((-40, -120, 42), (30, -130, 46), (-6, -160, 50), (60, -100, 34), (-70, -90, 30), (0, -95, 40)):
        cx, cy = x + dx * s, y + dy * s
        _circle(ctx, cx, cy, r * s, (0.15, 0.31, 0.16))
        hl = 0.35 if lit_right else -0.35
        _circle(ctx, cx + hl * r * s, cy - 0.25 * r * s, r * s * 0.55, (0.24, 0.42, 0.22), outline=False)


def _palm(ctx, x, y, s, t, ph):
    wind = 3 * math.sin(t * 1.3 + ph)
    top = (x + 18 * s + wind, y - 130 * s)
    ctx.new_path()
    ctx.move_to(x, y)
    ctx.curve_to(x + 14 * s, y - 60 * s, x + 6 * s, y - 100 * s, top[0], top[1])
    ctx.set_line_cap(1)
    ctx.set_line_width(11 * s + 3); _c(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(9 * s); _c(ctx, (0.45, 0.33, 0.18)); ctx.stroke()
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
        ctx.set_line_width(5 * s); _c(ctx, (0.16, 0.36, 0.18)); ctx.stroke()


def _hut(ctx, x, y, s, L, lit_right):
    w, h = 90 * s, 58 * s
    wall = _shade((0.70, 0.55, 0.32), L["amb"])
    _rect(ctx, x - w / 2, y - h, w, h, wall, outline=True, lw=1.6)
    _rect(ctx, x + w * 0.2, y - h, w * 0.3, h, _shade(wall, 0.78), outline=False) if lit_right else \
        _rect(ctx, x - w * 0.5, y - h, w * 0.3, h, _shade(wall, 0.78), outline=False)
    roof = _shade((0.62, 0.50, 0.24), L["amb"])
    _poly(ctx, [(x - w * 0.68, y - h + 4 * s), (x, y - h - 52 * s), (x + w * 0.68, y - h + 4 * s)], roof, lw=1.8)
    _rect(ctx, x - 9 * s, y - 34 * s, 18 * s, 34 * s, (0.12, 0.08, 0.05), outline=False)
    if L["torch"] > 0.3:
        _glow(ctx, x, y - 36 * s, 50 * s, (1.0, 0.6, 0.25), 0.25 * L["torch"])
        _rect(ctx, x - 5 * s, y - 40 * s, 10 * s, 6 * s, (1.0, 0.75, 0.35), 0.8 * L["torch"], outline=False)


def _shadow_under(ctx, x, y, r, L, sun_x):
    lean = (0.5 - sun_x) * 1.2 * r
    _ell(ctx, x + lean, y, r * 1.1, r * 0.22, (0, 0, 0), L["shadow"])


def _near(ctx, W, H, off, L, t):
    y0 = GROUND_Y * H
    sun_x = L["sun"][0] if L["sun"] else L["moon"][0]
    lit_right = sun_x > 0.5
    # mặt đất: mép cỏ gợn theo chu kỳ 240px
    pts = []
    for sx in range(0, W + 13, 12):
        pts.append((sx, y0 + 5 * math.sin(TAU * (sx + off) / 240.0)))
    pts += [(W + 12, H), (0, H)]
    ground = _shade((0.24, 0.32, 0.17), L["amb"])
    _poly(ctx, pts, ground, lw=2)
    _rect(ctx, 0, H * 0.94, W, H * 0.06, _shade((0.15, 0.12, 0.09), L["amb"]), outline=False)
    # cỏ thấp ở mép dưới (ngoài vùng nhân vật)
    for i in range(18):
        gx = ((i * 97 + off * 0.0) % W)
        gy = H * 0.93 + 4 * _hash(i)
        _poly(ctx, [(gx, gy), (gx + 5, gy - 10), (gx + 9, gy)], _shade((0.20, 0.30, 0.14), L["amb"]), lw=1)

    Pn = PER_NEAR * W
    items = ((0.04, "palm", 1.1), (0.11, "banyan", 1.0), (0.19, "hut", 1.0),
             (0.64, "hut", 0.9), (0.80, "palm", 0.95), (0.93, "banyan", 1.2))
    draw_list = []
    for frac, kind, s in items:
        for k in (-1, 0, 1):
            sx = frac * Pn - off + k * Pn
            if sx < -150 or sx > W + 150:
                continue
            if 0.22 * W < sx < 0.78 * W:
                continue  # để trống giữa khung cho nhân vật
            draw_list.append((sx, kind, s))
    draw_list.sort(key=lambda it: it[1] != "banyan")
    for sx, kind, s in draw_list:
        if kind == "palm":
            h = 130 * s
            _shadow_under(ctx, sx, y0 + 10 * s, 40 * s, L, sun_x)
            _palm(ctx, sx, y0 + 12 * s, s, t, sx * 0.01)
        elif kind == "banyan":
            _shadow_under(ctx, sx, y0 + 10 * s, 70 * s, L, sun_x)
            _banyan(ctx, sx, y0 + 10 * s, s, L, lit_right)
        else:
            _shadow_under(ctx, sx, y0 + 14 * s, 50 * s, L, sun_x)
            _hut(ctx, sx, y0 + 14 * s, s, L, lit_right)
        _ell(ctx, sx, y0 + 12 * s, 26 * s, 5 * s, (0, 0, 0), 0.35)
        _ell(ctx, sx, y0 + 12 * s, 8, 2, (0, 0, 0), 0.0)


# ---------------------------------------------------------------- điểm vào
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
        if name == "sky":
            _sky(ctx, W, H, t, L)
            tint_k = 0.0
        elif name == "far":
            _far(ctx, W, H, off, L)
            tint_k = 0.8
        elif name == "mid":
            _mid(ctx, W, H, off, L, t)
            tint_k = 1.0
        else:
            _near(ctx, W, H, off, L, t)
            tint_k = 0.9
        if tint_k and L["tint_a"] > 0:
            _c(ctx, L["tint"], L["tint_a"] * tint_k)
            ctx.rectangle(0, 0, W, H)
            ctx.fill()
    ctx.restore()
