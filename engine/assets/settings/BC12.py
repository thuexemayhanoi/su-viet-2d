# -*- coding: utf-8 -*-
"""BC12 – Núi Tùng – đồng Cửu Chân (bối cảnh cắt giấy 2D, nhiều lớp thị sai).

Quy ước: khung W x H pixel, trục y hướng xuống. Chỉ dùng math, random.Random(seed) và cairo.
Lớp near để trống vùng giữa (x 25–75% W, y 40–90% H) cho nhân vật đứng.
Ánh sáng: một nguồn mặt trời; mặt đối diện nguồn sáng tối đi, bóng đổ ngược hướng sáng."""
import math
import random
import cairo


def _cumulus(ctx, cx, base_y, w, top, bot, a=0.9, outline=None, lw=1.2):
    """Mây một khối: đế dẹt + 3 bướu chồng, tô đặc trong nhóm rồi phủ một lần
    (không lộ các đĩa tròn rời; trước đây lúc hoàng hôn trông như nhiều mặt trời)."""
    def path():
        ctx.new_path()
        ctx.save()
        ctx.translate(cx, base_y - 0.06 * w)
        ctx.scale(0.5 * w, 0.13 * w)
        ctx.arc(0, 0, 1, 0, 2 * math.pi)
        ctx.restore()
        for fx, fr in ((-0.27, 0.20), (-0.02, 0.29), (0.25, 0.21)):
            ctx.new_sub_path()
            ctx.arc(cx + fx * w, base_y - 0.95 * fr * w, fr * w, 0, 2 * math.pi)
    ctx.save()
    ctx.push_group()
    if outline is not None:
        path()
        ctx.set_source_rgb(*outline[:3])
        ctx.set_line_width(2 * lw)
        ctx.stroke()
    path()
    g = cairo.LinearGradient(0, base_y - 0.6 * w, 0, base_y + 0.07 * w)
    g.add_color_stop_rgb(0, *top[:3])
    g.add_color_stop_rgb(1, *bot[:3])
    ctx.set_source(g)
    ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
    ctx.fill()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)
    ctx.restore()

META = {"id": "BC12", "ten": "Núi Tùng – đồng Cửu Chân", "layers": ["sky", "far", "mid", "near"]}

TAU = math.tau
OUT = (0.10, 0.07, 0.05)
HORIZON = 0.56
PX_PER_M = 12.0
PARALLAX = {"far": 0.05, "mid": 0.25, "near": 1.0}
SEED = 12
CLEAR_BAND = (0.25, 0.40, 0.50, 0.50)  # x0, y0, w, h (tỉ lệ)
GROUND_TOP = 0.88
MID_BOT = 0.90  # lớp giữa phủ đến sát lớp đất gần: không còn khe hở

TOD = {
    "dawn":      dict(top=(0.36, 0.42, 0.62), bot=(0.98, 0.70, 0.52), sun=(1.0, 0.66, 0.40), sp=(0.06, 0.52), sh=2.4,
                      haze=(0.90, 0.72, 0.66), grass=(0.36, 0.48, 0.26), night=False),
    "morning":   dict(top=(0.40, 0.66, 0.90), bot=(0.82, 0.92, 0.98), sun=(1.0, 0.95, 0.78), sp=(0.22, 0.30), sh=1.2,
                      haze=(0.78, 0.87, 0.92), grass=(0.42, 0.60, 0.28), night=False),
    "afternoon": dict(top=(0.36, 0.62, 0.90), bot=(0.90, 0.90, 0.80), sun=(1.0, 0.90, 0.66), sp=(0.80, 0.24), sh=1.7,
                      haze=(0.85, 0.86, 0.82), grass=(0.45, 0.60, 0.26), night=False),
    "noon":      dict(top=(0.30, 0.60, 0.92), bot=(0.74, 0.88, 0.98), sun=(1.0, 0.98, 0.90), sp=(0.50, 0.04), sh=0.4,
                      haze=(0.80, 0.88, 0.93), grass=(0.44, 0.62, 0.28), night=False),
    "dusk":      dict(top=(0.26, 0.26, 0.50), bot=(0.98, 0.56, 0.34), sun=(1.0, 0.52, 0.22), sp=(0.94, 0.50), sh=2.8,
                      haze=(0.90, 0.60, 0.50), grass=(0.36, 0.44, 0.22), night=False),
    "night":     dict(top=(0.02, 0.03, 0.09), bot=(0.10, 0.12, 0.24), sun=(0.80, 0.86, 1.0), sp=(0.72, 0.18), sh=1.5,
                      haze=(0.20, 0.24, 0.38), grass=(0.16, 0.22, 0.16), night=True),
}


# ---------------------------------------------------------------- tiện ích
def _clamp(v):
    return 0.0 if v < 0 else (1.0 if v > 1 else v)


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _shade(c, f):
    return tuple(_clamp(v * f) for v in c)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _poly(ctx, pts, rgb, a=1.0, lw=0.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _c(ctx, rgb, a)
    if lw > 0:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUT, a)
        ctx.stroke()
    else:
        ctx.fill()


def _disc(ctx, x, y, r, rgb, a=1.0, lw=0.0):
    ctx.arc(x, y, r, 0, TAU)
    _c(ctx, rgb, a)
    if lw > 0:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUT, a)
        ctx.stroke()
    else:
        ctx.fill()


def _ellipse(ctx, x, y, rx, ry, rgb, a=1.0, lw=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    if lw > 0:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUT, a)
        ctx.stroke()
    else:
        ctx.fill()


def _seg(ctx, p, q, w, rgb, a=1.0, lw=0.0):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if lw > 0:
        ctx.set_line_width(w + lw)
        _c(ctx, OUT, a)
        ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()
    ctx.set_line_width(w)
    _c(ctx, rgb, a)
    ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()


def _sun_left(T):
    return T["sp"][0] < 0.5


def _shadow(ctx, x, y, w, length, T):
    """bóng đổ phẳng trên mặt đất, đổ ngược hướng mặt trời, mép mờ hai lớp."""
    dx = (1 if _sun_left(T) else -1) * length
    _poly(ctx, [(x - w, y), (x + dx, y - 1.5), (x + dx * 1.1, y + 1.5), (x + w, y + 1.5)],
          (0.10, 0.08, 0.06), 0.28)
    _poly(ctx, [(x - w * 0.6, y), (x + dx * 0.6, y - 1.0), (x + w * 0.6, y + 1.0)], (0.10, 0.08, 0.06), 0.18)


def _shadow_len(T, h):
    return T["sh"] * h * 0.5


# ---------------------------------------------------------------- dựng cảnh (xác định)
def _make_peaks(seed):
    rng = random.Random(seed)
    peaks = [(rng.random(), rng.uniform(0.22, 0.42), rng.uniform(0.07, 0.13), rng.randint(2, 4))
             for _ in range(12)]
    return sorted(peaks, key=lambda p: p[1])


def _make_clouds(seed):
    rng = random.Random(seed + 1)
    return [(rng.random(), rng.uniform(0.06, 0.26), rng.uniform(0.6, 1.2), rng.uniform(0.004, 0.012))
            for _ in range(5)]


def _make_stars(seed):
    rng = random.Random(seed + 2)
    return [(rng.random(), rng.uniform(0.0, 0.45), rng.uniform(0.8, 1.8)) for _ in range(50)]


def _make_mid_trees(seed):
    rng = random.Random(seed + 3)
    return [(i / 8.0 + rng.uniform(-0.03, 0.03), rng.uniform(0.09, 0.13), rng.uniform(0.85, 1.15), i % 3 == 0)
            for i in range(8)]


def _make_grass(seed, n):
    rng = random.Random(seed + 4)
    return [(rng.random(), rng.randint(0, 3), rng.uniform(0.8, 1.3)) for _ in range(n)]


PEAKS = _make_peaks(SEED)
CLOUDS = _make_clouds(SEED)
STARS = _make_stars(SEED)
MID_TREES = _make_mid_trees(SEED)
GRASS = _make_grass(SEED, 24)
NEAR_OBJS = [(0.02, "da", 1.0), (0.36, "tre", 0.95), (0.58, "da", 0.8), (0.82, "tre", 1.1), (0.95, "rock", 1.0)]
P_NEAR = 3.0


# ---------------------------------------------------------------- bầu trời
def _sky(ctx, W, H, T, t):
    g = cairo.LinearGradient(0, 0, 0, H * (HORIZON + 0.15))
    g.add_color_stop_rgb(0.0, *T["top"])
    g.add_color_stop_rgb(1.0, *T["bot"])
    ctx.rectangle(0, 0, W, H)
    ctx.set_source(g)
    ctx.fill()

    sx, sy = T["sp"][0] * W, T["sp"][1] * H
    if T["night"]:
        for fx, fy, r in STARS:
            _disc(ctx, fx * W, fy * H, r, (0.95, 0.95, 1.0), 0.85)
        _disc(ctx, sx, sy, W * 0.02, (0.92, 0.93, 1.0), 0.95)
    else:
        glow = cairo.RadialGradient(sx, sy, 0, sx, sy, W * 0.30)
        glow.add_color_stop_rgba(0.0, *T["sun"], 0.6)
        glow.add_color_stop_rgba(1.0, *T["sun"], 0.0)
        ctx.arc(sx, sy, W * 0.30, 0, TAU)
        ctx.set_source(glow)
        ctx.fill()
        _disc(ctx, sx, sy, W * 0.03, T["sun"], 1.0, lw=1.2)

    tint = _mix(T["top"], (1, 1, 1), 0.55)
    edge = _shade(tint, 0.78)
    lit = _mix(tint, T["sun"], 0.35)
    for fx, fy, s, sp in CLOUDS:
        x = ((fx * W + t * sp * W) % (W * 1.4)) - W * 0.2
        y = fy * H
        sc = s * W / 900.0
        _cumulus(ctx, x - 8 * sc, y + 14 * sc, 104 * sc, _mix(lit, (1, 1, 1), 0.2), edge, a=0.92)


# ---------------------------------------------------------------- núi karst (xa)
def _far(ctx, W, H, T, ox):
    P = 2.0 * W
    base = H * HORIZON
    rock = _mix((0.50, 0.56, 0.50), T["haze"], 0.35)
    lit = _mix(_mix(rock, (1, 1, 0.95), 0.22), T["sun"], 0.12)
    dark = _shade(rock, 0.62)
    crevice = _shade(rock, 0.45)
    rim = _mix(T["sun"], (1, 1, 1), 0.3)
    left = _sun_left(T)
    for cf, hf, wf, nt in PEAKS:
        x0 = (cf * P - ox) % P
        h, w = hf * H, wf * W
        for k in (-1, 0):
            x = x0 + k * P
            if x < -w * 1.5 or x > W + w * 1.5:
                continue
            pts = [(x - w, base), (x - w * 0.55, base - h * 0.78), (x - w * 0.2, base - h),
                   (x + w * 0.25, base - h * 0.93), (x + w * 0.6, base - h * 0.6), (x + w, base)]
            _poly(ctx, pts, dark, lw=1.2)
            if left:
                lit_pts = [(x - w, base), (x - w * 0.55, base - h * 0.78), (x - w * 0.2, base - h), (x, base)]
                edge = (x - w * 0.2, base - h), (x - w * 0.55, base - h * 0.78)
            else:
                lit_pts = [(x + w, base), (x + w * 0.6, base - h * 0.6), (x + w * 0.25, base - h * 0.93), (x, base)]
                edge = (x + w * 0.25, base - h * 0.93), (x + w * 0.6, base - h * 0.6)
            _poly(ctx, lit_pts, lit)
            _seg(ctx, edge[0], edge[1], 1.6, rim, 0.8)  # viền sáng cạnh đỉnh
            _seg(ctx, (x - w * 0.05, base - h * 0.95), (x + w * 0.05, base - h * 0.2), 1.2, crevice, 0.7)
            for i in range(nt):
                tx = x + (i - nt / 2.0) * w * 0.12
                ty = base - h * (0.86 + 0.02 * i)
                _ellipse(ctx, tx, ty, w * 0.05, h * 0.035, (0.14, 0.26, 0.20), 0.9)
    g = cairo.LinearGradient(0, base - H * 0.10, 0, base + H * 0.05)
    g.add_color_stop_rgba(0, *T["haze"], 0.0)
    g.add_color_stop_rgba(1, *T["haze"], 0.85)
    ctx.rectangle(0, base - H * 0.10, W, H * 0.15)
    ctx.set_source(g)
    ctx.fill()


# ---------------------------------------------------------------- cây (nhiều dáng)
def _tree(ctx, x, y, h, T, outline, canopy, kind=0):
    trunk = (0.32, 0.22, 0.14)
    side = -1 if _sun_left(T) else 1       # phía đối diện nguồn sáng
    sun_side = -side
    _shadow(ctx, x, y, h * 0.35, _shadow_len(T, h), T)
    _poly(ctx, [(x - h * 0.03, y), (x + h * 0.03, y), (x + h * 0.02, y - h * 0.5), (x - h * 0.02, y - h * 0.5)],
          trunk, lw=outline)
    if kind == 1:   # cây tán dài, dáng dù
        blobs = [(-0.34, 0.02), (0.0, -0.14), (0.34, 0.0)]
        rad = 0.19
    else:           # cây tán tròn
        blobs = [(-0.30, 0.05), (0.00, -0.10), (0.30, 0.02), (-0.10, 0.18), (0.22, 0.20)]
        rad = 0.22
    dark = _shade(canopy, 0.62)
    for bx, by in blobs:
        cx, cy = x + bx * h, y - h * 0.62 + by * h
        r = h * rad
        _disc(ctx, cx, cy, r, dark, 1.0, outline)
        lx = -side * r * 0.30
        _disc(ctx, cx + lx, cy - r * 0.25, r * 0.68, canopy, 1.0)
        _disc(ctx, cx + lx * 1.4, cy - r * 0.45, r * 0.32, _mix(canopy, (1, 1, 0.8), 0.35), 0.9)
        # viền sáng (rim) phía nguồn sáng
        _seg(ctx, (cx + sun_side * r * 0.85, cy - r * 0.2), (cx + sun_side * r * 0.35, cy - r * 0.9),
             1.2, _mix(canopy, (1, 1, 0.85), 0.55), 0.8)


def _house(ctx, x, y, s, T, wall, roof):
    """nhà sàn Cửu Chân: cột sàn, vách có cửa sổ, mái ngói cong."""
    w, hh = 58 * s, 30 * s
    _shadow(ctx, x, y, w * 0.6, _shadow_len(T, hh), T)
    for px in (-w * 0.38, w * 0.38):
        _seg(ctx, (x + px, y), (x + px, y - 8 * s), 2.2 * s, (0.30, 0.20, 0.12), 1.0, 1.0)
    _poly(ctx, [(x - w / 2, y - 8 * s), (x + w / 2, y - 8 * s), (x + w / 2, y - 8 * s - hh), (x - w / 2, y - 8 * s - hh)],
          wall, lw=1.5)
    _poly(ctx, [(x - w * 0.5, y - 8 * s - hh + 2), (x - w * 0.42, y - 8 * s - hh + 2), (x - w * 0.42, y - 8 * s - hh + 8)],
          _shade(wall, 0.6), 0.5)
    _poly(ctx, [(x - w * 0.12, y - 8 * s - 4 * s), (x + w * 0.12, y - 8 * s - 4 * s),
                (x + w * 0.12, y - 8 * s - hh * 0.6), (x - w * 0.12, y - 8 * s - hh * 0.6)], (0.20, 0.14, 0.10), lw=1)
    _poly(ctx, [(x + w * 0.22, y - 8 * s - hh * 0.8), (x + w * 0.38, y - 8 * s - hh * 0.8),
                (x + w * 0.38, y - 8 * s - hh * 0.45), (x + w * 0.22, y - 8 * s - hh * 0.45)], (0.22, 0.16, 0.10), lw=1)
    _poly(ctx, [(x - w * 0.72, y - 8 * s - hh + 2), (x, y - 8 * s - hh - 22 * s), (x + w * 0.72, y - 8 * s - hh + 2)],
          roof, lw=1.5)


def _bamboo(ctx, x, y, h, T, col):
    _shadow(ctx, x, y, h * 0.14, _shadow_len(T, h * 0.5), T)
    for i in range(5):
        sx = x + (i - 2) * h * 0.06
        top = y - h * (0.72 + 0.12 * ((i * 3) % 4) / 3.0)
        _seg(ctx, (sx, y), (sx + (i - 2) * h * 0.02, top), max(2.5, h * 0.028), col, 1.0, 2.0)
        for k in range(-2, 3, 2):
            lx, ly = sx + k * h * 0.05, top + abs(k) * h * 0.03 + 4
            _ellipse(ctx, lx, ly, h * 0.07, h * 0.02, _shade(col, 1.15), 0.95, lw=1.0)


# ---------------------------------------------------------------- đạo cụ
def _haystack(ctx, x, y, s, T):
    _shadow(ctx, x, y, 26 * s, _shadow_len(T, 26 * s), T)
    col = (0.80, 0.68, 0.36)
    _ellipse(ctx, x, y - 14 * s, 24 * s, 16 * s, col, 1.0, lw=1.5)
    _ellipse(ctx, x + 6 * s, y - 15 * s, 12 * s, 11 * s, _shade(col, 0.78), 0.8)
    for i in range(3):
        _seg(ctx, (x - 16 * s + i * 8 * s, y - 24 * s), (x - 10 * s + i * 8 * s, y - 6 * s), 1, _shade(col, 0.6), 0.6)


def _fence(ctx, x0, x1, y, T):
    for x in range(int(x0), int(x1), 18):
        _seg(ctx, (x, y), (x, y - 16), 2.2, (0.45, 0.36, 0.22), 1.0, 1.0)
    _seg(ctx, (x0, y - 11), (x1, y - 11), 2.0, (0.45, 0.36, 0.22), 1.0, 1.0)
    _seg(ctx, (x0, y - 4), (x1, y - 4), 2.0, (0.45, 0.36, 0.22), 1.0, 1.0)


# ---------------------------------------------------------------- lớp giữa: ruộng bậc thang
def _mid(ctx, W, H, T, ox):
    P = 2.0 * W
    top, bot = H * 0.57, H * MID_BOT
    g = _mix(T["grass"], T["haze"], 0.25)
    _poly(ctx, [(0, top), (W, top), (W, bot), (0, bot)], g)
    vx, vy = W * 0.5, top
    # ruộng bậc thang: dải thu hẹp về điểm hội tụ, nước phản chiếu trời
    water = _mix(T["top"], T["bot"], 0.5)
    rice = _mix((0.52, 0.64, 0.30), T["haze"], 0.2)
    y, row = H * 0.60, 0
    while y < bot and row < 12:
        rh = 3.0 + row * 1.2
        _poly(ctx, [(0, y), (W, y), (W, y + rh), (0, y + rh)], water if row % 2 else rice,
              0.45 if row % 2 else 1.0)
        if row % 2:
            _seg(ctx, (0, y + rh * 0.5), (W, y + rh * 0.5), 0.8, T["sun"], 0.25)
        y += rh
        row += 1
    # bờ ruộng hội tụ về điểm xa
    off = (ox * 0.25) % 110
    for i in range(int(W / 110) + 2):
        xx = off + i * 110
        _seg(ctx, (vx + (xx - vx) * 0.12, vy), (xx, bot), 0.9, (0.26, 0.36, 0.18), 0.55)
    # làng: nhà sàn và cây
    cx0 = (ox * 0.25) % P
    for k in (-1, 0):
        for i, (fx, s, sc, is_house) in enumerate(MID_TREES):
            x = (fx * P - cx0) % P + k * P
            if -W * 0.1 < x < W * 1.1:
                y0 = H * (0.66 + 0.02 * (i % 3))
                if is_house:
                    _house(ctx, x, y0, sc * 0.9, T, (0.80, 0.70, 0.52), (0.30, 0.22, 0.16))
                    _fence(ctx, x - 40, x + 40, y0 + 4, T)
                else:
                    _tree(ctx, x, y0, H * 0.18 * sc, T, 1.8, (0.22, 0.40, 0.24), kind=i % 2)


# ---------------------------------------------------------------- lớp gần
def _near_extent(kind, H, sc):
    if kind == "da":
        return H * 0.70 * sc * 0.45
    if kind == "tre":
        return H * 0.52 * sc * 0.25
    return H * 0.05


def _near(ctx, W, H, T, ox):
    P = P_NEAR * W
    ground_top = H * GROUND_TOP
    gcol = T["grass"]
    _poly(ctx, [(0, ground_top), (W, ground_top), (W, H), (0, H)], gcol, lw=2.0)
    for gx_f, var, ln in GRASS:
        gx = (gx_f * W + ox) % W
        yy = ground_top + 6 + var * 8
        _seg(ctx, (gx, yy), (gx + 4 * ln, yy - 5 * ln), 1.2, _shade(gcol, 0.8), 0.9)
    # lối đất: có viền và bóng nhẹ
    _poly(ctx, [(W * 0.48, H), (W * 0.52, H), (W * 0.60, ground_top + 6), (W * 0.40, ground_top + 6)],
          (0.70, 0.56, 0.36), lw=1.0)
    _seg(ctx, (W * 0.40, ground_top + 6), (W * 0.48, H), 1.5, _shade((0.70, 0.56, 0.36), 0.7), 0.6)
    bx0, by0, bw, bh = CLEAR_BAND
    zx0, zx1 = W * bx0, W * (bx0 + bw)
    for k in (-1, 0, 1):
        for fx, kind, sc in NEAR_OBJS:
            x = (fx * P - ox) % P + k * P - P / 3.0
            if x < -W * 0.4 or x > W * 1.4:
                continue
            half = _near_extent(kind, H, sc)
            if x + half > zx0 and x - half < zx1:
                continue
            if kind == "da":
                _tree(ctx, x, H * 0.94, H * 0.70 * sc, T, 2.2, (0.18, 0.34, 0.20), kind=1)
            elif kind == "tre":
                _bamboo(ctx, x, H * 0.95, H * 0.52 * sc, T, (0.42, 0.56, 0.26))
            else:
                _shadow(ctx, x, H * 0.95, H * 0.04, _shadow_len(T, H * 0.04), T)
                _ellipse(ctx, x, H * 0.95, H * 0.05, H * 0.018, (0.40, 0.38, 0.34), 1.0, lw=1.2)
                _ellipse(ctx, x - H * 0.015, H * 0.94, H * 0.02, H * 0.012, _mix((0.40, 0.38, 0.34), (1, 1, 0.9), 0.3), 0.8)
    # đạo cụ ngoài vùng nhân vật: đống rơm và hàng rào tre
    _haystack(ctx, W * 0.07 + ox * 0.0, H * 0.92, H / 260.0, T)
    _fence(ctx, W * 0.84, W * 1.0, H * 0.90, T)


# ---------------------------------------------------------------- điểm vào
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    T = TOD.get(tod, TOD["morning"])
    ox = cam_x * PX_PER_M
    names = ["sky", "far", "mid", "near"] if layer == "all" else [layer]
    for name in names:
        ctx.save()
        if name == "sky":
            _sky(ctx, W, H, T, t)
        elif name == "far":
            _far(ctx, W, H, T, ox * PARALLAX["far"])
        elif name == "mid":
            _mid(ctx, W, H, T, ox * PARALLAX["mid"])
        elif name == "near":
            _near(ctx, W, H, T, ox * PARALLAX["near"])
        ctx.restore()
