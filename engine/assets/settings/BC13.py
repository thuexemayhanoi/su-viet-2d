# -*- coding: utf-8 -*-
"""BC13 - Thành Long Biên (preset fortress), bối cảnh buổi sáng, cắt giấy 2D bằng cairo.

Quy ước: gốc (0,0) ở góc trên trái, khung W x H px. Chân trời ~50% H, mặt đất lớp near từ ~78% H.
Thị sai: far 5%, mid 25%, near 100% của cam_x (1 m = PX_PER_M px).
Lớp near chừa trống vùng giữa để nhân vật đứng."""
import math
import random
import cairo

META = {"id": "BC13", "ten": "Thành Long Biên", "layers": ["sky", "far", "mid", "near"]}

PX_PER_M = 6.0
PAR = {"far": 0.05, "mid": 0.25, "near": 1.0}
OUTLINE = (0.10, 0.07, 0.05)
NIGHT_TINT = (0.10, 0.12, 0.26)
TAU = math.tau

TOD = {
    "dawn":    dict(top=(0.36, 0.40, 0.62), bot=(0.98, 0.72, 0.52), sx=0.12, sy=0.44,
                    sun=(1.0, 0.80, 0.50), slen=1.5, dark=0.18, star=0.15),
    "morning": dict(top=(0.42, 0.67, 0.91), bot=(0.84, 0.93, 0.98), sx=0.24, sy=0.22,
                    sun=(1.0, 0.96, 0.80), slen=1.1, dark=0.0, star=0.0),
    "noon":    dict(top=(0.30, 0.58, 0.88), bot=(0.72, 0.87, 0.98), sx=0.50, sy=0.05,
                    sun=(1.0, 1.0, 0.94), slen=0.35, dark=0.0, star=0.0),
    "dusk":    dict(top=(0.26, 0.22, 0.46), bot=(0.95, 0.50, 0.30), sx=0.86, sy=0.42,
                    sun=(1.0, 0.58, 0.28), slen=1.8, dark=0.28, star=0.2),
    "night":   dict(top=(0.03, 0.05, 0.12), bot=(0.12, 0.14, 0.26), sx=0.72, sy=0.18,
                    sun=None, slen=0.6, dark=0.65, star=1.0),
}

# Dữ liệu ngẫu nhiên cố định (Random(seed) cục bộ, không dùng random toàn cục)
_RNG = random.Random(1313)
CLOUDS = [(_RNG.random(), _RNG.uniform(0.06, 0.28), _RNG.uniform(0.6, 1.4), _RNG.uniform(0.5, 1.5))
          for _ in range(7)]
STARS = [(_RNG.random(), _RNG.random() * 0.45, _RNG.uniform(0.6, 1.5)) for _ in range(45)]
GRASS = [(_RNG.random() * 1.2 - 0.1, _RNG.uniform(0.03, 0.09), _RNG.uniform(-1, 1)) for _ in range(140)]
RIPPLE = [(_RNG.random(), _RNG.random()) for _ in range(26)]
BANYAN_BLOBS = [(_RNG.uniform(-1, 1), _RNG.uniform(-0.5, 0.4), _RNG.uniform(0.7, 1.0)) for _ in range(9)]


# ---------------------------------------------------------------- tiện ích
def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _sh(c, k):
    return tuple(min(1.0, max(0.0, v * k)) for v in c)


def _col(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _light(tod):
    p = dict(TOD.get(tod, TOD["morning"]))
    p["lean"] = (p["sx"] - 0.5) * 2.0          # -1 (sáng từ trái) .. 1 (sáng từ phải)
    return p


def _lit(c, L, side=0):
    """side 0: mặt được nắng; side 1: mặt khuất (đổ khối)."""
    c = _mix(c, NIGHT_TINT, L["dark"] * 0.7)
    return _sh(c, 1.0 if side == 0 else 0.74)


def _poly(ctx, pts, c, outline=True, lw=1.8):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _col(ctx, c)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _col(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _rect(ctx, x, y, w, h, c, outline=True, lw=1.8):
    _poly(ctx, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], c, outline, lw)


def _circ(ctx, x, y, r, c, outline=False, lw=1.5):
    ctx.arc(x, y, r, 0, TAU)
    _col(ctx, c)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _col(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _seg(ctx, p, q, w, c, outline=False):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if outline:
        ctx.set_line_width(w + 2.5)
        _col(ctx, OUTLINE)
        ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()
    ctx.set_line_width(w)
    _col(ctx, c)
    ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()


def _cast(ctx, L, x0, x1, base, h, k=1.0):
    """Bóng đổ phẳng trên mặt đất; độ dài theo góc nắng và chiều cao vật."""
    dx = -L["lean"] * h * 0.5 * L["slen"] * k
    dy = h * 0.05
    a = 0.30 * (1.0 - L["dark"] * 0.6)
    ctx.move_to(x0, base); ctx.line_to(x1, base)
    ctx.line_to(x1 + dx, base + dy); ctx.line_to(x0 + dx, base + dy)
    ctx.close_path()
    ctx.set_source_rgba(0.08, 0.05, 0.03, a)
    ctx.fill()


def _ridge(x, ph):
    return (0.6 * math.sin(x * 0.0031 + ph) + 0.25 * math.sin(x * 0.0097 + ph * 2.1)
            + 0.08 * math.sin(x * 0.023 + ph * 0.7))


# ---------------------------------------------------------------- bầu trời
def _sky(ctx, W, H, t, L):
    g = cairo.LinearGradient(0, 0, 0, H * 0.62)
    g.add_color_stop_rgb(0, *L["top"])
    g.add_color_stop_rgb(1, *L["bot"])
    ctx.rectangle(0, 0, W, H)
    ctx.set_source(g)
    ctx.fill()

    if L["star"] > 0:
        for fx, fy, s in STARS:
            _circ(ctx, fx * W, fy * H, 1.3 * s, (0.95, 0.95, 1.0, ) if False else (0.95, 0.95, 1.0))
    cx, cy = W * L["sx"], H * L["sy"]
    if L["sun"]:
        sc = L["sun"]
        halo = cairo.RadialGradient(cx, cy, 0, cx, cy, H * 0.38)
        halo.add_color_stop_rgba(0, sc[0], sc[1], sc[2], 0.55)
        halo.add_color_stop_rgba(1, sc[0], sc[1], sc[2], 0.0)
        ctx.arc(cx, cy, H * 0.38, 0, TAU)
        ctx.set_source(halo)
        ctx.fill()
        _circ(ctx, cx, cy, H * 0.045, sc)
    else:
        _circ(ctx, cx, cy, H * 0.035, (0.93, 0.93, 0.86))
        _circ(ctx, cx + H * 0.012, cy - H * 0.008, H * 0.032, L["top"])

    cloud_c = _mix((1.0, 1.0, 1.0), L["bot"], 0.2)
    cloud_c = _mix(cloud_c, NIGHT_TINT, L["dark"] * 0.6)
    span = W * 1.5
    for cf, cyf, sc, spd in CLOUDS:
        x = ((cf * span + t * spd * 8.0) % span) - W * 0.25
        y = H * cyf
        w = W * 0.10 * sc
        _circ(ctx, x, y, w * 0.30, _sh(cloud_c, 0.9))
        for dx, dy, r in ((-0.5, 0.0, 0.32), (0.0, -0.22, 0.42), (0.45, -0.05, 0.34), (0.9, 0.05, 0.26)):
            _circ(ctx, x + dx * w, y + dy * w, r * w, cloud_c)
        _seg(ctx, (x - w * 0.8, y + w * 0.22), (x + w * 1.1, y + w * 0.22), 2, _sh(cloud_c, 0.8))


# ---------------------------------------------------------------- xa (far)
def _far(ctx, W, H, L):
    base = H * 0.52
    haze = _mix((0.30, 0.42, 0.42), L["bot"], 0.45)
    x0, x1 = -W * 0.3, W * 1.3
    step = W / 40.0
    pts = []
    x = x0
    while x <= x1:
        pts.append((x, base - H * 0.12 - H * 0.09 * _ridge(x, 0.4)))
        x += step
    _poly(ctx, pts + [(x1, base + H * 0.1), (x0, base + H * 0.1)], _lit(haze, L, 0), outline=False)

    pts2 = []
    x = x0
    while x <= x1:
        pts2.append((x, base - H * 0.04 - H * 0.05 * _ridge(x * 1.4, 2.0)))
        x += step
    _poly(ctx, pts2 + [(x1, base + H * 0.1), (x0, base + H * 0.1)],
          _lit(_mix(haze, (0.2, 0.3, 0.3), 0.4), L, 1), outline=False)

    # mái làng xa (silhouette)
    roof = _lit(_mix(haze, (0.45, 0.3, 0.25), 0.5), L, 1)
    for i in range(14):
        rx = -W * 0.2 + i * W * 0.1 + (i % 3) * 14
        ry = base + H * 0.005
        _poly(ctx, [(rx, ry), (rx + 22, ry), (rx + 11, ry - 9)], roof, outline=False)
        _rect(ctx, rx + 4, ry - 2, 14, 8, roof, outline=False)


# ---------------------------------------------------------------- tháp, cổng, cây
def _tower(ctx, L, x, base, w, h, tiers=2):
    wall = _lit((0.62, 0.44, 0.30), L, 0)
    wall_d = _lit((0.62, 0.44, 0.30), L, 1)
    roof = _lit((0.55, 0.20, 0.14), L, 0)
    roof_d = _lit((0.55, 0.20, 0.14), L, 1)
    th = h / tiers
    for i in range(tiers):
        ww = w * (1.0 - 0.14 * i)
        yb = base - i * th
        yt = yb - th * 0.8
        _rect(ctx, x - ww / 2, yt, ww, th * 0.8, wall)
        _rect(ctx, x, yt, ww / 2, th * 0.8, wall_d, outline=False)
        _seg(ctx, (x - ww / 2, yt + th * 0.4), (x + ww / 2, yt + th * 0.4), 2, _sh(wall, 0.7))
        # mái ngói hai tầng: đỉnh cong nhẹ, góc đuôi vểnh
        ry = yt
        rl, rr = x - ww / 2 - 16, x + ww / 2 + 16
        _poly(ctx, [(rl, ry + 2), (x - ww / 2 + 2, ry - 12), (x + ww / 2 - 2, ry - 12), (rr, ry + 2),
                    (x + ww / 2 - 6, ry - 3), (x - ww / 2 + 6, ry - 3)], roof)
        _poly(ctx, [(x, ry - 12), (x + ww / 2 - 2, ry - 12), (rr, ry + 2), (x, ry + 2)], roof_d, outline=False)
        if i == tiers - 1:
            _seg(ctx, (x, ry - 12), (x, ry - 22), 2.5, _sh(roof, 1.3))


def _banyan(ctx, L, x, y, s, t, sway=0.0):
    trunk = _lit((0.34, 0.24, 0.16), L, 0)
    leaf = _lit((0.20, 0.40, 0.20), L, 0)
    leaf_d = _lit((0.20, 0.40, 0.20), L, 1)
    for dx, dy, r in BANYAN_BLOBS:
        _circ(ctx, x + dx * 90 * s, y + dy * 60 * s, r * 62 * s, leaf_d if dy > 0 else leaf, outline=True, lw=1.5)
    _rect(ctx, x - 9 * s, y + 20 * s, 18 * s, 120 * s, trunk, outline=True, lw=1.5)
    for k in range(-2, 3):
        rx = x + k * 42 * s
        sw = 3 * math.sin(t * 1.3 + k) * s
        _seg(ctx, (rx, y + 40 * s), (rx + sw, y + 150 * s), 2 * s, trunk, outline=True)
    return


# ---------------------------------------------------------------- giữa (mid)
def _mid(ctx, W, H, t, L):
    wall_top, bank = H * 0.40, H * 0.60
    water_top, water_bot = H * 0.61, H * 0.76
    x0, x1 = -W * 0.3, W * 1.3

    # sông Hồng
    wc = _mix((0.25, 0.45, 0.55), L["bot"], 0.35)
    g = cairo.LinearGradient(0, water_top, 0, water_bot)
    g.add_color_stop_rgb(0, *_lit(wc, L, 0))
    g.add_color_stop_rgb(1, *_lit(_mix(wc, (0.1, 0.2, 0.3), 0.4), L, 1))
    ctx.rectangle(x0, water_top, x1 - x0, water_bot - water_top)
    ctx.set_source(g)
    ctx.fill()
    for fx, fy in RIPPLE:
        rx = ((fx * W * 1.5 + t * 18) % (W * 1.5)) - W * 0.25
        ry = water_top + fy * (water_bot - water_top)
        _seg(ctx, (rx, ry), (rx + 26, ry), 1.5, _lit((0.8, 0.9, 0.95), L, 0))

    # tường thành đất nện, gạch viền
    earth = _lit((0.58, 0.45, 0.32), L, 0)
    earth_d = _lit((0.58, 0.45, 0.32), L, 1)
    brick = _lit((0.66, 0.34, 0.22), L, 0)
    _rect(ctx, x0, wall_top + H * 0.03, x1 - x0, bank - wall_top - H * 0.03, earth, outline=False)
    _rect(ctx, x0, bank - H * 0.06, x1 - x0, H * 0.06, earth_d, outline=False)
    # hàng gạch
    rows = 7
    for r in range(rows):
        yy = wall_top + H * 0.03 + r * (bank - wall_top - H * 0.03) / rows
        _seg(ctx, (x0, yy), (x1, yy), 1.2, _lit((0.45, 0.32, 0.22), L, 1))
        off = (r % 2) * 22
        for xx in range(int(x0) - 40, int(x1), 44):
            _seg(ctx, (xx + off, yy), (xx + off, yy + (bank - wall_top) / rows), 1.0,
                 _lit((0.45, 0.32, 0.22), L, 1))
    # răng cưa trên đỉnh
    cren = _lit((0.62, 0.48, 0.36), L, 0)
    x = x0
    while x < x1:
        _rect(ctx, x, wall_top, 14, H * 0.035, cren, lw=1.3)
        x += 26
    _rect(ctx, x0, wall_top + H * 0.035, x1 - x0, H * 0.012, brick, lw=1.2)
    # bóng tường đổ xuống bờ sông
    _cast(ctx, L, x0, x1, bank, H * 0.12, k=0.6)

    # cây đa sau thành
    _banyan(ctx, L, W * 0.10, wall_top - H * 0.05, 0.9, t)
    _banyan(ctx, L, W * 0.66, wall_top - H * 0.08, 0.75, t)

    # cổng và lầu chính
    gx = W * 0.40
    _tower(ctx, L, gx, wall_top + H * 0.03, W * 0.13, H * 0.20, tiers=2)
    arch_w, arch_h = W * 0.05, H * 0.11
    base_g = bank
    _poly(ctx, [(gx - arch_w / 2, base_g), (gx - arch_w / 2, base_g - arch_h * 0.7),
                (gx, base_g - arch_h), (gx + arch_w / 2, base_g - arch_h * 0.7),
                (gx + arch_w / 2, base_g)], (0.12, 0.08, 0.05), lw=2.0)
    _rect(ctx, gx - arch_w * 0.36, base_g - arch_h * 0.62, arch_w * 0.72, arch_h * 0.62,
          _lit((0.42, 0.26, 0.14), L, 0), outline=False)
    for dy in (0.25, 0.55):
        _circ(ctx, gx - arch_w * 0.18, base_g - arch_h * dy, 1.6, (0.75, 0.70, 0.55), outline=False)
        _circ(ctx, gx + arch_w * 0.18, base_g - arch_h * dy, 1.6, (0.75, 0.70, 0.55), outline=False)
    _cast(ctx, L, gx - W * 0.07, gx + W * 0.07, bank, H * 0.2, k=0.8)
    if L["dark"] > 0.3:
        for lx in (gx - arch_w * 0.7, gx + arch_w * 0.7):
            _circ(ctx, lx, base_g - arch_h * 0.9, 16, (1.0, 0.75, 0.3, 0.0), outline=False)
            glow = cairo.RadialGradient(lx, base_g - arch_h * 0.9, 0, lx, base_g - arch_h * 0.9, 40)
            glow.add_color_stop_rgba(0, 1.0, 0.75, 0.3, 0.6)
            glow.add_color_stop_rgba(1, 1.0, 0.75, 0.3, 0.0)
            ctx.arc(lx, base_g - arch_h * 0.9, 40, 0, TAU)
            ctx.set_source(glow); ctx.fill()

    # tháp phụ bên phải và cờ
    tx = W * 0.82
    _tower(ctx, L, tx, wall_top + H * 0.03, W * 0.08, H * 0.13, tiers=1)
    for fx in (tx, gx):
        top = (fx, wall_top - H * 0.10 if fx == tx else wall_top - H * 0.20)
        _seg(ctx, (fx + 0, top[1] + 4), (fx, top[1] - H * 0.05), 3, (0.30, 0.20, 0.12), outline=True)
        w = math.sin(t * 3.0 + fx * 0.01) * 6
        ctx.move_to(fx, top[1] - H * 0.05)
        ctx.curve_to(fx - 14, top[1] - H * 0.05 + w, fx - 28, top[1] - H * 0.05 - w, fx - 42, top[1] - H * 0.05 + w)
        ctx.line_to(fx - 42, top[1] - H * 0.05 + 22 + w)
        ctx.curve_to(fx - 28, top[1] - H * 0.05 + 22 - w, fx - 14, top[1] - H * 0.05 + 22 + w, fx, top[1] - H * 0.05 + 22)
        ctx.close_path()
        _col(ctx, (0.72, 0.10, 0.10)); ctx.fill_preserve()
        ctx.set_line_width(1.2); _col(ctx, OUTLINE); ctx.stroke()


# ---------------------------------------------------------------- gần (near)
def _near(ctx, W, H, t, L):
    gtop = H * 0.78
    x0, x1 = -W * 0.5, W * 1.5
    grass = _lit((0.35, 0.52, 0.25), L, 0)
    grass_d = _lit((0.35, 0.52, 0.25), L, 1)
    path = _lit((0.62, 0.50, 0.35), L, 0)
    _rect(ctx, x0, gtop, x1 - x0, H - gtop, grass, outline=False)
    _poly(ctx, [(x0, H * 0.92), (x1, H * 0.92), (x1, H), (x0, H)], path, outline=False)
    _seg(ctx, (x0, H * 0.92), (x1, H * 0.92), 2, _sh(path, 0.7))

    # cỏ lay động ở mép
    for gx, gh, lean in GRASS:
        bx = gx * W
        by = H * 0.99
        if W * 0.14 < bx < W * 0.86:
            continue
        sway = lean * 6 * math.sin(t * 2.0 + gx * 9)
        _seg(ctx, (bx, by), (bx + sway, by - gh * H), 2.2, grass_d if lean < 0 else grass)

    # tre hai mép (không tràn vào vùng nhân vật)
    stalk = _lit((0.40, 0.55, 0.28), L, 0)
    stalk_d = _lit((0.40, 0.55, 0.28), L, 1)
    for bx0, hgt in ((W * 0.02, 0.62), (W * 0.07, 0.55), (W * 0.93, 0.66), (W * 0.97, 0.52)):
        for k in range(4):
            x = bx0 + k * 9 - 12
            sw = 4 * math.sin(t * 1.4 + k + bx0 * 0.01)
            _seg(ctx, (x, H * 0.98), (x + sw, H * (0.98 - hgt) + k * 6), 4, stalk, outline=True)
            _seg(ctx, (x + sw + 1, H * (0.98 - hgt) + k * 6), (x + sw + 1, H * (0.90 - hgt) + k * 6), 1.2, stalk_d)
            for j in range(1, 6):
                yy = H * (0.98 - hgt * j / 6.0) + k * 6
                _seg(ctx, (x + sw * j / 6.0, yy), (x + sw * j / 6.0 - 14, yy - 7), 2, stalk)

    # đa phía trên góc phải, rễ phụ treo xuống mép
    _banyan(ctx, L, W * 0.97, H * 0.02, 1.15, t, sway=1.0)

    # đạo cụ mép trái: trống trận trên giá gỗ
    dx, dy = W * 0.05, H * 0.90
    wood = _lit((0.40, 0.26, 0.15), L, 0)
    wood_d = _lit((0.40, 0.26, 0.15), L, 1)
    _cast(ctx, L, dx - 40, dx + 40, dy + 4, H * 0.08, k=0.5)
    _seg(ctx, (dx - 26, dy), (dx - 34, dy + 34), 5, wood_d, outline=True)
    _seg(ctx, (dx + 26, dy), (dx + 34, dy + 34), 5, wood_d, outline=True)
    _poly(ctx, [(dx - 40, dy - 34), (dx + 40, dy - 34), (dx + 38, dy - 22), (dx - 38, dy - 22)], wood)
    _circ(ctx, dx, dy - 40, 0, wood)
    drum = _lit((0.62, 0.20, 0.14), L, 0)
    _rect(ctx, dx - 36, dy - 64, 72, 30, drum)
    for k in range(-2, 3):
        _seg(ctx, (dx - 36, dy - 64 + 5 + abs(k) * 0), (dx + 36, dy - 64 + 5 + abs(k) * 0), 0.8,
             _sh(drum, 1.4), outline=False)
    _seg(ctx, (dx - 36, dy - 64), (dx + 36, dy - 64), 4, _sh((0.9, 0.8, 0.5), 1.0), outline=True)
    _seg(ctx, (dx - 18, dy - 60), (dx + 18, dy - 40), 1.4, (0.95, 0.9, 0.7))

    # đạo cụ mép phải: giàn giáo cắm giáo
    rx = W * 0.94
    rb = H * 0.90
    _cast(ctx, L, rx - 30, rx + 30, rb + 4, H * 0.12, k=0.5)
    _seg(ctx, (rx - 28, rb + 2), (rx - 28, rb - H * 0.18), 4, wood, outline=True)
    _seg(ctx, (rx + 28, rb + 2), (rx + 28, rb - H * 0.18), 4, wood, outline=True)
    _seg(ctx, (rx - 28, rb - H * 0.10), (rx + 28, rb - H * 0.10), 3, wood_d, outline=True)
    iron = (0.78, 0.78, 0.80)
    for k in range(-2, 3):
        sx_ = rx + k * 11
        _seg(ctx, (sx_, rb - H * 0.10), (sx_, rb - H * 0.10 - H * 0.12), 1.8, wood, outline=True)
        _poly(ctx, [(sx_ - 3, rb - H * 0.22), (sx_ + 3, rb - H * 0.22), (sx_, rb - H * 0.25)], iron, lw=1.0)


# ---------------------------------------------------------------- điểm vào
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC13. layer: sky|far|mid|near|all. cam_x (m) gây thị sai.
    tod: dawn|morning|noon|dusk|night."""
    L = _light(tod)
    names = ["sky", "far", "mid", "near"] if layer == "all" else [layer]
    for name in names:
        ctx.save()
        if name == "sky":
            _sky(ctx, W, H, t, L)
        else:
            ctx.translate(-cam_x * PX_PER_M * PAR.get(name, 0.0), 0)
            if name == "far":
                _far(ctx, W, H, L)
            elif name == "mid":
                _mid(ctx, W, H, t, L)
            elif name == "near":
                _near(ctx, W, H, t, L)
        ctx.restore()
