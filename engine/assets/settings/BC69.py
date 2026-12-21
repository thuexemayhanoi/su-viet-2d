# -*- coding: utf-8 -*-
"""Bối cảnh BC69: Đèo Tam Điệp – sông Gián Khẩu (cắt giấy 2D, ban đêm là mặc định của bible).

Ba thị sai: far 5%, mid 25%, near 100% của cam_x (m) quy đổi sang pixel.
Lớp near chỉ đặt khung cây/đá/bia/cột ở hai mép; vùng giữa dưới (40–90% H) được chừa trống cho nhân vật.
Chỉ dùng cairo và math; không đọc file, không mạng, không random toàn cục."""
import math
from random import Random

import cairo

META = {"id": "BC69", "ten": "Đèo Tam Điệp – sông Gián Khẩu",
        "layers": ["sky", "far", "mid", "near"]}

TAU = math.tau
TILE = 2400            # chu kỳ lặp địa hình (px), dùng cho cuộn thị sai liền mạch
STEP = 4               # bước lấy mẫu đường núi (px)
NS = TILE // STEP
PX_PER_M = 40.0        # 1 m máy quay = 40 px
PARALLAX = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}
DRIFT = {"sky": 0.0, "far": 1.0, "mid": 3.0, "near": 6.0}   # px/s gió nhẹ / trôi
_CACHE = {}

# ------------------------------------------------------------ bảng màu theo thời điểm
_MORNING = dict(
    top=(0.42, 0.62, 0.85), bot=(0.84, 0.90, 0.96), sun=(1.0, 0.97, 0.85),
    light=(-0.6, 0.6), star=0.0, cloud=(1.0, 1.0, 1.0),
    far_lit=(0.66, 0.76, 0.80), far_shd=(0.42, 0.56, 0.66),
    mid_lit=(0.48, 0.62, 0.52), mid_shd=(0.24, 0.36, 0.33),
    valley=(0.34, 0.50, 0.36), river=(0.52, 0.72, 0.78), road=(0.85, 0.80, 0.68),
    tree=(0.16, 0.32, 0.20), tree_hi=(0.36, 0.56, 0.32),
    ground=(0.26, 0.36, 0.22), rock=(0.40, 0.40, 0.36), rock_hi=(0.72, 0.70, 0.62),
    wood=(0.42, 0.30, 0.18), stone=(0.56, 0.54, 0.48),
    shadow=0.35, haze=(0.8, 0.86, 0.9))
PALETTES = {
    "morning": _MORNING,
    "dawn": dict(_MORNING, top=(0.30, 0.36, 0.56), bot=(0.98, 0.62, 0.45), sun=(1.0, 0.8, 0.5),
                 light=(-0.9, 0.2), star=0.15, cloud=(1.0, 0.8, 0.7),
                 far_lit=(0.62, 0.45, 0.52), far_shd=(0.40, 0.32, 0.45),
                 mid_lit=(0.45, 0.38, 0.40), mid_shd=(0.22, 0.22, 0.30), valley=(0.25, 0.25, 0.25),
                 river=(0.55, 0.50, 0.52), road=(0.75, 0.65, 0.55), tree=(0.14, 0.18, 0.14),
                 tree_hi=(0.32, 0.40, 0.28), ground=(0.14, 0.14, 0.14), rock=(0.28, 0.24, 0.26),
                 rock_hi=(0.60, 0.50, 0.44), wood=(0.30, 0.20, 0.14), stone=(0.36, 0.32, 0.32),
                 shadow=0.4, haze=(0.95, 0.75, 0.7)),
    "noon": dict(_MORNING, top=(0.28, 0.52, 0.82), bot=(0.74, 0.86, 0.95), light=(0.0, 1.0),
                 sun=(1.0, 1.0, 0.95), shadow=0.25),
    "dusk": dict(_MORNING, top=(0.22, 0.18, 0.38), bot=(0.92, 0.48, 0.32), sun=(1.0, 0.6, 0.3),
                 light=(0.9, 0.15), star=0.4, cloud=(1.0, 0.7, 0.5),
                 far_lit=(0.55, 0.36, 0.46), far_shd=(0.32, 0.24, 0.38),
                 mid_lit=(0.40, 0.30, 0.32), mid_shd=(0.18, 0.16, 0.24), valley=(0.20, 0.20, 0.22),
                 river=(0.60, 0.40, 0.42), road=(0.60, 0.50, 0.46), tree=(0.12, 0.14, 0.14),
                 tree_hi=(0.40, 0.30, 0.22), ground=(0.12, 0.11, 0.12), rock=(0.26, 0.20, 0.24),
                 rock_hi=(0.62, 0.40, 0.32), wood=(0.28, 0.16, 0.12), stone=(0.36, 0.28, 0.30),
                 shadow=0.5, haze=(0.9, 0.6, 0.5)),
    "night": dict(_MORNING, top=(0.03, 0.05, 0.12), bot=(0.12, 0.16, 0.27), sun=(0.92, 0.95, 1.0),
                  light=(-0.55, 0.8), star=1.0, cloud=(0.35, 0.40, 0.52),
                  far_lit=(0.30, 0.34, 0.44), far_shd=(0.16, 0.19, 0.28),
                  mid_lit=(0.22, 0.27, 0.36), mid_shd=(0.09, 0.12, 0.18),
                  valley=(0.10, 0.13, 0.17), river=(0.20, 0.28, 0.36), road=(0.42, 0.45, 0.50),
                  tree=(0.07, 0.11, 0.10), tree_hi=(0.20, 0.27, 0.26),
                  ground=(0.08, 0.09, 0.11), rock=(0.16, 0.18, 0.22), rock_hi=(0.32, 0.36, 0.44),
                  wood=(0.14, 0.10, 0.08), stone=(0.20, 0.22, 0.27),
                  shadow=0.55, haze=(0.2, 0.25, 0.36)),
}


# ------------------------------------------------------------ tiện ích
def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _shade(c, f):
    return tuple(min(1.0, v * f) for v in c)


def _fillpoly(ctx, pts, col, alpha=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgba(col[0], col[1], col[2], alpha)
    ctx.fill()


def _ellipse(ctx, x, y, rx, ry, col, alpha=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(col[0], col[1], col[2], alpha)
    ctx.fill()


def _palette(tod):
    return PALETTES.get(tod, _MORNING)


def _seeded(name, seed, n, fn):
    key = (name, seed, n)
    if key not in _CACHE:
        rnd = Random(seed)
        _CACHE[key] = [fn(rnd) for _ in range(n)]
    return _CACHE[key]


def _wrap_xs(wx, off, W, m=160):
    """Các vị trí x trên màn hình (có thể hai bản sao) của phần tử lặp chu kỳ TILE."""
    x = (wx - off) % TILE
    return [c for c in (x - TILE, x) if -m <= c <= W + m]


# ------------------------------------------------------------ địa hình
def _ridge_table(seed, octaves):
    key = ("ridge", seed, octaves)
    if key in _CACHE:
        return _CACHE[key]
    rnd = Random(seed)
    tab = [0.0] * NS
    for wl, amp in octaves:
        c = max(1, TILE // wl)
        ctrl = [rnd.uniform(-1.0, 1.0) for _ in range(c)]
        for k in range(NS):
            u = (k * STEP) / wl
            i = int(u)
            f = u - i
            tt = (1 - math.cos(math.pi * f)) / 2
            v = ctrl[i % c] * (1 - tt) + ctrl[(i + 1) % c] * tt
            tab[k] += amp * (1.0 - abs(v))          # ridged: đỉnh nhọn, thung sâu
    _CACHE[key] = tab
    return tab


def _ridge_pts(seed, octaves, W, off, base_y, amp_px, saddle=0.0, saddle_xs=()):
    tab = _ridge_table(seed, octaves)
    pts = []
    x = -2 * STEP
    while x <= W + 2 * STEP:
        h = tab[int((x + off) // STEP) % NS]
        y = base_y - amp_px * h
        for sx in saddle_xs:                          # yên ngựa đèo Tam Điệp, neo theo toạ độ thế giới
            d = (x - sx) / (W * 0.13)
            y += saddle * math.exp(-d * d)
        pts.append((x, y))
        x += STEP
    return pts


def _fill_ridge(ctx, pts, base_y, lit, shd, light, prom=12.0):
    """Khối núi cắt giấy: nền chuyển sắc theo độ cao + mặt khuất nắng của từng đỉnh là một mảng xiên
    (không còn dải dọc thẳng đứng)."""
    top = min(p[1] for p in pts)
    g = cairo.LinearGradient(0, top, 0, base_y)
    g.add_color_stop_rgb(0.0, *lit)
    g.add_color_stop_rgb(1.0, *_mix(lit, shd, 0.45))
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.line_to(pts[-1][0], base_y); ctx.line_to(pts[0][0], base_y); ctx.close_path()
    ctx.set_source(g); ctx.fill()
    d = 1 if light[0] < 0 else -1                     # phía khuất nắng
    ys = [p[1] for p in pts]
    n = len(pts)
    i = 6
    while i < n - 6:
        if ys[i] <= min(ys[i - 6:i + 7]):
            j = i
            while 0 < j + d < n - 1 and ys[j + d] >= ys[j] - 0.3:
                j += d
            if ys[j] - ys[i] > prom:
                seg = pts[i:j + 1] if d > 0 else pts[j:i + 1][::-1]
                foot = (pts[i][0] + d * (base_y - ys[i]) * 0.20, base_y)
                _fillpoly(ctx, seg + [foot], shd, 0.78)
            i = max(i + 7, j + 1) if d > 0 else i + 7
        else:
            i += 1
    # viền sáng mảnh trên sống núi
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.set_source_rgba(*_mix(lit, (1, 1, 1), 0.35), 0.45)
    ctx.set_line_width(1.2)
    ctx.stroke()


def _mist(ctx, W, y0, y1, col, a):
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgba(0.0, col[0], col[1], col[2], 0.0)
    g.add_color_stop_rgba(0.5, col[0], col[1], col[2], a)
    g.add_color_stop_rgba(1.0, col[0], col[1], col[2], 0.0)
    ctx.set_source(g)
    ctx.rectangle(0, y0, W, y1 - y0)
    ctx.fill()


def _cast_shadow(ctx, x, gy, h, lx, P, w=0.5):
    """Bóng đổ dài theo hướng ngược nguồn sáng, co theo độ cao nguồn sáng (ly)."""
    ly = P["light"][1]
    slen = h * (0.5 + 0.8 * (1 - ly)) * 0.6
    _fillpoly(ctx, [(x - w * 6, gy), (x + w * 6, gy),
                    (x - lx * slen, gy + 6), (x - lx * slen - 8, gy + 6)],
              (0, 0, 0), P["shadow"] * 0.45)


# ------------------------------------------------------------ các lớp
def _sky(ctx, W, H, t, P):
    g = cairo.LinearGradient(0, 0, 0, H * 0.8)
    g.add_color_stop_rgb(0.0, *P["top"])
    g.add_color_stop_rgb(1.0, *P["bot"])
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()

    lx, ly = P["light"]
    sx, sy = W * (0.5 + 0.36 * lx), H * (0.42 - 0.30 * ly)
    R = min(W, H) * 0.09
    if P["star"] > 0.05:
        for fx, fy, s, ph in _seeded("star", 11, 90, lambda r: (r.random(), r.random() * 0.6, 0.6 + r.random() * 1.6, r.random() * TAU)):
            a = P["star"] * (0.45 + 0.55 * math.sin(t * 2.0 + ph)) * 0.9
            _ellipse(ctx, fx * W, fy * H, s, s, (1, 1, 1), a)
    glow = cairo.RadialGradient(sx, sy, 0, sx, sy, R * 4)
    glow.add_color_stop_rgba(0.0, *P["sun"], 0.55)
    glow.add_color_stop_rgba(1.0, *P["sun"], 0.0)
    ctx.set_source(glow)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()
    _ellipse(ctx, sx, sy, R, R, P["sun"], 0.97)
    for i, (fx, fy, s) in enumerate(_seeded("cloud", 9, 6, lambda r: (r.random(), 0.12 + r.random() * 0.22, 0.8 + r.random()))):
        x = (fx * W + t * (5 + 3 * i)) % (W + 400) - 200
        _ellipse(ctx, x, fy * H, 120 * s, 22 * s, P["cloud"], 0.22)
        _ellipse(ctx, x + 40 * s, fy * H - 8, 70 * s, 16 * s, P["cloud"], 0.18)


def _far(ctx, W, H, off, t, P):
    pts = _ridge_pts(3, ((700, 0.9), (300, 0.45), (120, 0.15)), W, off, 0.50 * H, 0.26 * H)
    _fill_ridge(ctx, pts, 0.64 * H, P["far_lit"], P["far_shd"], P["light"])
    _mist(ctx, W, 0.40 * H, 0.62 * H, P["haze"], 0.35)


def _stele(ctx, x, base, h, P, lx):
    """Bia đá ven đèo: thân đá đỉnh vòm trên bệ, một mặt sáng phía nguồn sáng, viền khắc trơn (không chữ)."""
    w = h * 0.24
    _cast_shadow(ctx, x, base, h, lx, P, w * 0.5)
    stone = P["stone"]
    _fillpoly(ctx, [(x - w * 0.72, base + 4), (x + w * 0.72, base + 4), (x + w * 0.62, base - h * 0.08),
                    (x - w * 0.62, base - h * 0.08)], _shade(stone, 0.62))          # bệ
    top = base - h

    def body_path():
        ctx.move_to(x - w / 2, base - h * 0.08)
        ctx.line_to(x - w / 2, top + w * 0.5)
        ctx.arc(x, top + w * 0.5, w / 2, math.pi, 2 * math.pi)
        ctx.line_to(x + w / 2, base - h * 0.08)
        ctx.close_path()
    body_path()
    ctx.set_source_rgb(*_shade(stone, 0.82)); ctx.fill_preserve()
    ctx.set_source_rgba(0.06, 0.05, 0.05, 0.8); ctx.set_line_width(1.4); ctx.stroke()
    ctx.save(); body_path(); ctx.clip()
    sgn = -1 if lx < 0 else 1                       # mặt quay về nguồn sáng
    ctx.rectangle(x + (sgn * w / 2 if sgn > 0 else -w / 2) - (w * 0.28 if sgn > 0 else 0), top - 2, w * 0.28, h + 4)
    ctx.set_source_rgba(*_shade(stone, 1.3), 0.75); ctx.fill()
    ctx.restore()
    ctx.rectangle(x - w * 0.32, top + w * 0.55, w * 0.64, h * 0.70)        # khung khắc trơn
    ctx.set_source_rgba(*_shade(stone, 0.45), 0.85); ctx.set_line_width(1.2); ctx.stroke()


def _post(ctx, x, base, h, P, lx):
    """Cột bến đò bằng gỗ, có xà ngang và dây buộc thuyền xuống mặt nước."""
    wood = P["wood"]
    _cast_shadow(ctx, x, base, h, lx, P, 3)
    _fillpoly(ctx, [(x - 5, base), (x + 5, base), (x + 4, base - h), (x - 4, base - h)], _shade(wood, 0.8))
    _fillpoly(ctx, [(x + 1, base), (x + 5, base), (x + 4, base - h), (x + 1, base - h)], _shade(wood, 0.6), 0.9)
    _fillpoly(ctx, [(x - 22, base - h * 0.75), (x + 22, base - h * 0.75), (x + 22, base - h * 0.75 + 4),
                    (x - 22, base - h * 0.75 + 4)], wood)
    ctx.set_source_rgba(0.12, 0.10, 0.08, 0.9)
    ctx.set_line_width(1.2)
    ctx.move_to(x + 22, base - h * 0.75 + 2)
    ctx.curve_to(x + 40, base - h * 0.45, x + 60, base - h * 0.2, x + 70, base - h * 0.1)
    ctx.stroke()


def _mid(ctx, W, H, off, t, P):
    base = 0.73 * H
    sxs = _wrap_xs(W * 0.5, off, W, int(W * 0.4))
    pts = _ridge_pts(7, ((620, 1.0), (260, 0.5), (110, 0.2)), W, off, 0.55 * H, 0.30 * H,
                     saddle=0.17 * H, saddle_xs=sxs)
    _fill_ridge(ctx, pts, base, P["mid_lit"], P["mid_shd"], P["light"])
    yc = lambda x: H * (0.755 + 0.010 * math.sin((x + off) * 0.005))
    hw = lambda x: H * 0.024 * (0.80 + 0.20 * math.cos((x + off) * 0.0037))
    # đường đèo: từ bến sông ngoằn ngoèo lên yên ngựa đèo
    road_col = P["road"]
    for sx in sxs:
        k = min(range(len(pts)), key=lambda i: abs(pts[i][0] - sx))
        top_y = pts[k][1] + 3
        ry0 = yc(sx - 30) - hw(sx - 30)
        zz = [(sx - 30, ry0), (sx + 46, ry0 - (ry0 - top_y) * 0.22), (sx - 52, ry0 - (ry0 - top_y) * 0.45),
              (sx + 34, ry0 - (ry0 - top_y) * 0.68), (sx - 18, ry0 - (ry0 - top_y) * 0.86), (sx, top_y)]
        ctx.move_to(*zz[0])
        for i in range(1, len(zz)):
            p, q = zz[i - 1], zz[i]
            ctx.curve_to(p[0] + (q[0] - p[0]) * 0.7, p[1], q[0] - (q[0] - p[0]) * 0.3, q[1], q[0], q[1])
        ctx.set_line_cap(1); ctx.set_line_join(1)
        ctx.set_source_rgba(*_shade(road_col, 0.45), 0.8); ctx.set_line_width(6.5); ctx.stroke_preserve()
        ctx.set_source_rgba(*road_col, 0.95); ctx.set_line_width(4.0); ctx.stroke()
        # lũy gỗ chắn ngang yên đèo (phòng tuyến Tam Điệp)
        for i in range(-7, 8):
            px = sx + i * 7
            kk = min(range(len(pts)), key=lambda j: abs(pts[j][0] - px))
            py = pts[kk][1] + 4
            _fillpoly(ctx, [(px - 1.6, py + 2), (px + 1.6, py + 2), (px + 1.2, py - 9), (px, py - 11.5), (px - 1.2, py - 9)],
                      P["wood"], 0.95)
        _fillpoly(ctx, [(sx - 52, top_y - 4), (sx + 52, top_y - 4), (sx + 52, top_y - 2.4), (sx - 52, top_y - 2.4)],
                  _shade(P["wood"], 0.7), 0.9)
    valley = [(x, 0.715 * H + 4 * math.sin(x * 0.01 + off * 0.002)) for x in range(-20, W + 21, 20)]
    _fillpoly(ctx, valley + [(W + 20, H + 10), (-20, H + 10)], P["valley"])
    for wx in _seeded("plot", 13, 12, lambda r: (r.random() * TILE, 0.80 + r.random() * 0.07, 40 + r.random() * 70)):
        for x in _wrap_xs(wx[0], off, W, 120):
            if abs(x - W * 0.5) < W * 0.18:
                continue
            _fillpoly(ctx, [(x - wx[2] / 2, H * wx[1]), (x + wx[2] / 2, H * wx[1] - 3),
                            (x + wx[2] * 0.4, H * wx[1] + 4), (x - wx[2] * 0.6, H * wx[1] + 6)],
                      _shade(P["valley"], 1.25), 0.6)
    for wx, h in _seeded("ftree", 21, 22, lambda r: (r.random() * TILE, 22 + r.random() * 30)):
        for x in _wrap_xs(wx, off, W, 80):
            y = 0.715 * H + 4 * math.sin(wx * 0.03)
            _ellipse(ctx, x, y - h * 0.45, h * 0.33, h * 0.45, P["tree"], 0.9)
            _ellipse(ctx, x - 3 * P["light"][0] * 2, y - h * 0.62, h * 0.16, h * 0.14, P["tree_hi"], 0.5)
    # sông Gián Khẩu: dòng rộng có bờ
    xs = range(-20, W + 21, 16)
    top = [(x, yc(x) - hw(x)) for x in xs]
    bot = [(x, yc(x) + hw(x)) for x in reversed(list(xs))]
    _fillpoly(ctx, [(p[0], p[1] - 2.5) for p in top] + [(p[0], p[1] + 3) for p in bot], _shade(P["valley"], 0.7), 0.9)
    _fillpoly(ctx, top + bot, P["river"])
    _fillpoly(ctx, top + [(p[0], p[1] + hw(p[0]) * 0.55) for p in reversed(top)], _mix(P["river"], (1, 1, 1), 0.18), 0.5)
    lx, ly = P["light"]
    sxm = W * (0.5 + 0.36 * lx)
    _ellipse(ctx, sxm, yc(sxm), 70, 5, P["sun"], 0.12 + 0.12 * P["star"])
    for fx, fy, ln in _seeded("glint", 5, 30, lambda r: (r.random() * TILE, r.random(), 8 + r.random() * 14)):
        for x in _wrap_xs(fx, off, W, 20):
            a = 0.25 + 0.25 * math.sin(t * 3 + fx)
            y = yc(x) + (fy - 0.5) * hw(x) * 1.4
            ctx.set_source_rgba(1, 1, 1, a * (0.5 + 0.5 * P["star"]))
            ctx.set_line_width(1.4)
            ctx.move_to(x, y); ctx.line_to(x + ln, y); ctx.stroke()
    # bến đò hai bờ + con đò chờ, nối đường đèo xuống sông
    for sx in sxs:
        bx = sx - 30
        y0 = yc(bx) - hw(bx)
        _fillpoly(ctx, [(bx - 14, y0 - 1), (bx + 12, y0 - 1), (bx + 10, y0 + 4), (bx - 12, y0 + 4)], P["wood"], 0.95)
        y1 = yc(bx - 26) + hw(bx - 26)
        _fillpoly(ctx, [(bx - 42, y1 - 3), (bx - 14, y1 - 3), (bx - 16, y1 + 2), (bx - 40, y1 + 2)], P["wood"], 0.95)
        by = yc(bx + 30) + 1 + 1.2 * math.sin(t * 1.5)
        ctx.move_to(bx + 14, by - 3); ctx.curve_to(bx + 22, by + 4, bx + 44, by + 4, bx + 52, by - 3)
        ctx.line_to(bx + 46, by - 1); ctx.line_to(bx + 20, by - 1); ctx.close_path()
        ctx.set_source_rgb(*_shade(P["wood"], 0.85)); ctx.fill()
        _fillpoly(ctx, [(bx + 26, by - 2), (bx + 40, by - 2), (bx + 38, by - 7), (bx + 28, by - 7)],
                  _shade(P["road"], 0.7), 0.9)
        ctx.move_to(bx - 28, y1 + 2); ctx.curve_to(bx - 60, y1 + 30, bx - 140, H * 0.86, bx - 230, H * 0.93)
        ctx.set_source_rgba(*_shade(road_col, 0.45), 0.7); ctx.set_line_width(8); ctx.stroke_preserve()
        ctx.set_source_rgba(*road_col, 0.85); ctx.set_line_width(5); ctx.stroke()
    _mist(ctx, W, 0.60 * H + 6 * math.sin(t * 0.4), 0.74 * H, P["haze"], 0.22)


def _tree(ctx, x, base, h, P, lx):
    """Cây cổ thụ cắt giấy: thân nhiều nhánh, tán nhiều lớp, mảng sáng phía nguồn sáng."""
    dark, hi = P["tree"], P["tree_hi"]
    trunk = _shade(dark, 0.6)
    _fillpoly(ctx, [(x - h * 0.04, base), (x + h * 0.04, base), (x + h * 0.02, base - h * 0.6),
                    (x - h * 0.02, base - h * 0.6)], trunk)
    for side in (-1, 1):
        _fillpoly(ctx, [(x + side * h * 0.02, base - h * 0.45), (x + side * h * 0.16, base - h * 0.72),
                        (x + side * h * 0.12, base - h * 0.74), (x + side * h * 0.01, base - h * 0.5)], trunk)
    canopy = [(0, -0.55, 0.20), (-0.20, -0.66, 0.18), (0.20, -0.66, 0.18),
              (-0.14, -0.86, 0.15), (0.12, -0.90, 0.15), (0, -0.78, 0.22)]
    for dx, dy, r in canopy:
        _ellipse(ctx, x + dx * h, base + dy * h, r * h, r * h * 0.9, dark, 1.0)
    for dx, dy, r in canopy[1:5]:
        _ellipse(ctx, x + dx * h - lx * 0.05 * h, base + dy * h - 0.05 * h, r * h * 0.55, r * h * 0.45, hi, 0.55)


def _bamboo(ctx, x, base, h, P):
    col = _shade(P["tree"], 1.4)
    for i, dx in enumerate((-12, -4, 5, 13)):
        hh = h * (0.8 + 0.2 * ((i * 37) % 5) / 4)
        _fillpoly(ctx, [(x + dx - 2, base), (x + dx + 2, base), (x + dx + 2, base - hh), (x + dx - 2, base - hh)], col)
        for j in range(1, 6):
            yy = base - hh * j / 6
            _fillpoly(ctx, [(x + dx - 2.5, yy), (x + dx + 2.5, yy), (x + dx + 2.5, yy - 2), (x + dx - 2.5, yy - 2)],
                      _shade(col, 0.6), 0.8)


def _near(ctx, W, H, off, t, P):
    lx, ly = P["light"]
    gy = 0.91 * H
    ground = [(x, gy + 5 * math.sin(x * 0.012 + 0.5)) for x in range(-20, W + 21, 20)]
    _fillpoly(ctx, ground + [(W + 20, H + 10), (-20, H + 10)], P["ground"])
    _mist(ctx, W, gy - 30, gy + 10, P["haze"], 0.12)

    for wx, fy, rw in _seeded("stone", 44, 26, lambda r: (r.random() * TILE, 0.93 + r.random() * 0.06, 14 + r.random() * 30)):
        for x in _wrap_xs(wx, off, W, 40):
            _ellipse(ctx, x, fy * H, rw, rw * 0.35, P["rock"], 1.0)
            _ellipse(ctx, x - rw * 0.25, fy * H - rw * 0.15, rw * 0.5, rw * 0.15, P["rock_hi"], 0.6)

    edge_l, edge_r = 0.16 * W, 0.84 * W
    items = _seeded("frame", 33, 16, lambda r: (r.random() * TILE, r.random(), 150 + r.random() * 120))
    for wx, kind, h in items:
        for x in _wrap_xs(wx, off, W, 120):
            if not (x < edge_l or x > edge_r):
                continue
            if kind < 0.45:
                _cast_shadow(ctx, x, gy + 4, h * 0.6, lx, P, 10)
                _tree(ctx, x, gy + 4, h, P, lx)
            elif kind < 0.75:
                _ellipse(ctx, x + 10, gy + 6, 40, 5, (0, 0, 0), P["shadow"] * 0.4)
                _bamboo(ctx, x, gy + 4, h * 0.9, P)
            else:
                rw = 35 + h * 0.2
                _ellipse(ctx, x - lx * 20, gy + 8, rw * 1.3, 8, (0, 0, 0), P["shadow"] * 0.5)
                _ellipse(ctx, x, gy - rw * 0.35, rw, rw * 0.55, P["rock"], 1.0)
                _ellipse(ctx, x - lx * rw * 0.3, gy - rw * 0.6, rw * 0.5, rw * 0.2, P["rock_hi"], 0.8)

    # đạo cụ: bia đá và cột bến đò xen kẽ ở mép, không đặt giữa khung nhân vật
    for wx, kind, h in _seeded("prop", 55, 6, lambda r: (r.random() * TILE, r.random(), 150 + r.random() * 60)):
        for x in _wrap_xs(wx, off, W, 60):
            if not (x < edge_l - 20 or x > edge_r + 20):
                continue
            if kind < 0.5:
                _stele(ctx, x, gy + 6, h * 0.7, P, lx)
            else:
                _post(ctx, x, gy + 8, h * 0.8, P, lx)


# ------------------------------------------------------------ điểm vào
_DRAWERS = {"far": _far, "mid": _mid, "near": _near}


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh đèo Tam Điệp. layer: sky|far|mid|near|all; cam_x tính bằng mét."""
    P = _palette(tod)
    names = META["layers"] if layer == "all" else [layer]
    for name in names:
        if name not in PARALLAX:
            continue
        off = cam_x * PX_PER_M * PARALLAX[name] + t * DRIFT[name]
        ctx.save()
        if name == "sky":
            _sky(ctx, W, H, t, P)
        else:
            _DRAWERS[name](ctx, W, H, off, t, P)
        ctx.restore()
