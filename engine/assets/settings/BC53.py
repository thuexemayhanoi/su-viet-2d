# -*- coding: utf-8 -*-
"""BC53 – Lũng Nhai: rừng núi, đuốc và bàn thề (cắt giấy 2D, cairo).
Chỉ dùng math, random.Random(seed) cố định và cairo. Không đọc file, không mạng."""
import math
import random
import cairo

META = {"id": "BC53", "ten": "Lũng Nhai", "layers": ["sky", "far", "mid", "near"]}

TAU = math.tau
OUT = (0.10, 0.07, 0.05)
SEED = 53
PX_PER_M = 8.0
PAR = {"far": 0.05, "mid": 0.25, "near": 1.0}
FAR_PER = 3200.0
MID_PER = 1500.0
NEAR_PER = 1100.0
HOR = 0.56
GND = 0.82
NEAR_TOP = 0.90

TODS = {
    "dawn":    dict(top=(0.28, 0.34, 0.50), bot=(0.96, 0.66, 0.48), amb=0.62, light=(1.0, 0.78, 0.55),
                    sun=0.12, sh=1.4, torch=0.55, moon=0.0, stars=0.15, sunc=(1.0, 0.70, 0.40)),
    "morning": dict(top=(0.42, 0.63, 0.84), bot=(0.80, 0.88, 0.92), amb=0.90, light=(1.0, 0.95, 0.85),
                    sun=0.35, sh=0.8, torch=0.15, moon=0.0, stars=0.0, sunc=(1.0, 0.95, 0.80)),
    "noon":    dict(top=(0.34, 0.56, 0.86), bot=(0.78, 0.90, 0.97), amb=1.00, light=(1.0, 1.0, 0.95),
                    sun=0.85, sh=0.25, torch=0.05, moon=0.0, stars=0.0, sunc=(1.0, 1.0, 0.92)),
    "dusk":    dict(top=(0.20, 0.18, 0.36), bot=(0.90, 0.46, 0.30), amb=0.55, light=(1.0, 0.55, 0.30),
                    sun=0.12, sh=-1.3, torch=0.80, moon=0.0, stars=0.30, sunc=(1.0, 0.55, 0.30)),
    "night":   dict(top=(0.02, 0.03, 0.08), bot=(0.09, 0.11, 0.17), amb=0.30, light=(0.55, 0.65, 0.90),
                    sun=0.0, sh=-0.5, torch=1.0, moon=0.9, stars=1.0, sunc=(0.70, 0.80, 1.0)),
}
FAR_COL = (0.20, 0.27, 0.30)
MID_COL = (0.14, 0.27, 0.17)
TRUNK_COL = (0.34, 0.22, 0.13)
EARTH_COL = (0.22, 0.18, 0.12)
PATH_COL = (0.52, 0.42, 0.27)
NEAR_COL = (0.08, 0.15, 0.09)
TORCH_X = (0.10, 0.42, 0.90)


def _rng(k):
    return random.Random(SEED * 1000 + k)


def _build():
    r = _rng(1)
    trees = [dict(x=r.uniform(0, MID_PER), h=r.uniform(0.26, 0.42), w=r.uniform(0.016, 0.028),
                  cr=r.uniform(0.055, 0.095), v=r.uniform(0.85, 1.15)) for _ in range(26)]
    r = _rng(2)
    leaves = [dict(x=r.uniform(0, NEAR_PER), y=r.uniform(0.0, 0.26), a=r.uniform(-70, 70),
                   L=r.uniform(0.035, 0.06), v=r.uniform(0.8, 1.3)) for _ in range(34)]
    r = _rng(3)
    stars = [(r.random(), r.uniform(0.0, 0.5), r.uniform(0.8, 1.6), r.uniform(0, TAU)) for _ in range(55)]
    r = _rng(4)
    stubs = [dict(x=f * NEAR_PER, w=r.uniform(0.03, 0.045)) for f in (0.08, 0.52, 0.88)]
    rocks = [(r.random(), r.uniform(0.012, 0.03), r.uniform(0.04, 0.09)) for _ in range(10)]
    return trees, leaves, stars, stubs, rocks


TREES, LEAVES, STARS, STUBS, ROCKS = _build()


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _lit(c, P, k=1.0):
    a, l = P["amb"] * k, P["light"]
    return tuple(min(1.0, c[i] * a * (0.7 + 0.3 * l[i])) for i in range(3))


def _set(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _poly(ctx, pts, rgb, outline=False, lw=1.5):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _set(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _set(ctx, OUT, 0.9)
        ctx.stroke()
    else:
        ctx.fill()


def _ell(ctx, x, y, rx, ry, rgb, outline=True, a=1.0, lw=1.5):
    m = ctx.get_matrix()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.1), max(ry, 0.1))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.set_matrix(m)
    _set(ctx, rgb, a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _set(ctx, OUT, 0.9)
        ctx.stroke()
    else:
        ctx.fill()


def _glow(ctx, x, y, R, col, a):
    g = cairo.RadialGradient(x, y, 0, x, y, R)
    g.add_color_stop_rgba(0, col[0], col[1], col[2], a)
    g.add_color_stop_rgba(1, col[0], col[1], col[2], 0.0)
    ctx.set_source(g)
    ctx.arc(x, y, R, 0, TAU)
    ctx.fill()


def _shadow(ctx, x, yb, hgt, sh, H, strength=0.35):
    L = abs(sh) * hgt
    _ell(ctx, x + sh * hgt * 0.5, yb, L * 0.5 + 6, 0.010 * H, (0.02, 0.02, 0.03), outline=False, a=strength)


def _tiles(off, per, W, items, pad=120):
    for k in range(-1, int(W / per) + 3):
        base = k * per - off
        for it in items:
            x = it["x"] + base
            if -pad < x < W + pad:
                yield it, x


def _torch(ctx, x, yb, H, P, t, ph):
    """Cột đuốc có đai buộc, ngọn lửa dao động và quầng sáng ấm."""
    top = yb - 0.25 * H
    w = 0.005 * H
    _poly(ctx, [(x - w, yb), (x + w, yb), (x + w * 0.75, top), (x - w * 0.75, top)],
          _lit(TRUNK_COL, P), outline=True, lw=1.2)
    _poly(ctx, [(x - w * 0.6, yb), (x + w, yb), (x + w * 0.75, top), (x + w * 0.1, top)],
          _lit(TRUNK_COL, P, 0.6))
    _poly(ctx, [(x - w * 1.8, top + 0.012 * H), (x + w * 1.8, top + 0.012 * H),
                (x + w * 2.2, top - 0.008 * H), (x - w * 2.2, top - 0.008 * H)], (0.25, 0.16, 0.10), outline=True, lw=1.0)
    k = P["torch"]
    if k > 0.01:
        _glow(ctx, x, top - 0.03 * H, (0.14 + 0.12 * k) * H, (1.0, 0.62, 0.22), 0.45 * k)
    f = 1 + 0.12 * math.sin(t * 9 + ph) + 0.05 * math.sin(t * 17 + ph * 2)
    s = 0.05 * H
    sw = math.sin(t * 5 + ph) * s * 0.3
    ctx.move_to(x - s * 0.5, top)
    ctx.curve_to(x - s * 0.8, top - s * 0.9 * f, x - s * 0.1, top - s * 1.1 * f, x + sw, top - s * 2.0 * f)
    ctx.curve_to(x + s * 0.1, top - s * 1.1 * f, x + s * 0.8, top - s * 0.9 * f, x + s * 0.5, top)
    ctx.close_path()
    _set(ctx, (1.0, 0.45, 0.10)); ctx.fill_preserve()
    ctx.set_line_width(1.2); _set(ctx, OUT, 0.8); ctx.stroke()
    ctx.move_to(x - s * 0.25, top)
    ctx.curve_to(x - s * 0.3, top - s * 0.6 * f, x, top - s * 0.8 * f, x + sw * 0.6, top - s * 1.2 * f)
    ctx.curve_to(x + s * 0.1, top - s * 0.6 * f, x + s * 0.3, top - s * 0.6 * f, x + s * 0.25, top)
    ctx.close_path()
    _set(ctx, (1.0, 0.92, 0.55)); ctx.fill()


def _table(ctx, W, H, P, x, t):
    """Bàn thề: bàn gỗ, khăn đỏ viền vàng, chén rượu, lư hương, ba nén hương và khói."""
    gy = GND * H + 0.02 * H
    y0 = 0.70 * H
    w = 0.26 * H
    th = 0.022 * H
    k = P["torch"]
    wood = _lit(TRUNK_COL, P, 1.1)
    _shadow(ctx, x, gy, 0.12 * H, P["sh"], H, 0.32)
    for dx in (-0.40, 0.40):
        lx = x + dx * w
        _poly(ctx, [(lx - 4, y0 + th), (lx + 4, y0 + th), (lx + 3, gy), (lx - 3, gy)], _lit(TRUNK_COL, P, 0.75), outline=True, lw=1.0)
    _poly(ctx, [(x - w * 0.5, y0 + th), (x + w * 0.5, y0 + th), (x + w * 0.54, y0 + 0.11 * H), (x - w * 0.54, y0 + 0.11 * H)],
          _lit((0.55, 0.12, 0.10), P), outline=True, lw=1.2)
    _poly(ctx, [(x + w * 0.2, y0 + th), (x + w * 0.5, y0 + th), (x + w * 0.54, y0 + 0.11 * H), (x + w * 0.22, y0 + 0.11 * H)],
          _lit((0.55, 0.12, 0.10), P, 0.65))
    _poly(ctx, [(x - w * 0.54, y0 + 0.10 * H), (x + w * 0.54, y0 + 0.10 * H), (x + w * 0.54, y0 + 0.11 * H), (x - w * 0.54, y0 + 0.11 * H)],
          _lit((0.90, 0.70, 0.25), P))
    _poly(ctx, [(x - w / 2, y0), (x + w / 2, y0), (x + w / 2, y0 + th), (x - w / 2, y0 + th)], wood, outline=True, lw=1.4)
    _seg_hi = _lit(TRUNK_COL, P, 1.5)
    ctx.set_line_width(1.5); _set(ctx, _seg_hi); ctx.move_to(x - w / 2 + 3, y0 + 3); ctx.line_to(x + w / 2 - 3, y0 + 3); ctx.stroke()
    # hai chén rượu
    for dx in (-0.34, -0.20):
        cx = x + w * dx
        _poly(ctx, [(cx - 0.016 * H, y0 - 0.020 * H), (cx + 0.016 * H, y0 - 0.020 * H), (cx + 0.009 * H, y0), (cx - 0.009 * H, y0)],
              _lit((0.62, 0.52, 0.34), P), outline=True, lw=1.0)
        _ell(ctx, cx, y0 - 0.020 * H, 0.016 * H, 0.005 * H, _lit((0.45, 0.06, 0.05), P), outline=False)
    # lư hương
    bx, by = x + w * 0.18, y0
    _poly(ctx, [(bx - 0.04 * H, by - 0.03 * H), (bx + 0.04 * H, by - 0.03 * H), (bx + 0.03 * H, by), (bx - 0.03 * H, by)],
          _lit((0.45, 0.33, 0.15), P), outline=True, lw=1.2)
    for i, dx in enumerate((-0.022, 0.0, 0.022)):
        sx = bx + dx * H
        ctx.set_line_width(2); _set(ctx, (0.30, 0.22, 0.15))
        ctx.move_to(sx, by - 0.03 * H); ctx.line_to(sx + 1, by - 0.12 * H); ctx.stroke()
        tip = (sx + 1, by - 0.12 * H)
        f = 0.5 + 0.5 * math.sin(t * 7 + i * 2.1)
        _ell(ctx, tip[0], tip[1], 2.5 + 1.5 * f, 2.5 + 1.5 * f, (1.0, 0.5, 0.15), outline=False, a=0.9)
        # khói bay lên
        ctx.set_line_width(1.2); _set(ctx, (0.85, 0.85, 0.85), 0.35)
        ctx.move_to(*tip)
        ctx.curve_to(tip[0] + 6 * math.sin(t * 2 + i), tip[1] - 14, tip[0] - 6 * math.sin(t * 2 + i), tip[1] - 26,
                     tip[0] + 4 * math.sin(t * 2.5 + i), tip[1] - 40)
        ctx.stroke()
    if k > 0.2:
        _glow(ctx, bx, by - 0.10 * H, 0.10 * H, (1.0, 0.6, 0.2), 0.30 * k)


def _sky(ctx, W, H, t, P):
    g = cairo.LinearGradient(0, 0, 0, H * HOR)
    g.add_color_stop_rgb(0, *P["top"])
    g.add_color_stop_rgb(1, *P["bot"])
    ctx.rectangle(0, 0, W, H)
    ctx.set_source(g)
    ctx.fill()
    if P["stars"] > 0:
        for fx, fy, s, ph in STARS:
            a = P["stars"] * (0.55 + 0.45 * math.sin(t * 2.0 + ph))
            _set(ctx, (0.95, 0.95, 1.0), a * 0.9)
            ctx.rectangle(fx * W - s * 0.5, fy * H - s * 0.5, s, s)
            ctx.fill()
    if P["moon"] > 0:
        mx, my, mr = 0.82 * W, 0.18 * H, 0.045 * H
        _glow(ctx, mx, my, mr * 4, (0.8, 0.85, 1.0), 0.35 * P["moon"])
        _ell(ctx, mx, my, mr, mr, (0.93, 0.94, 0.85), outline=False, a=P["moon"])
        _ell(ctx, mx + mr * 0.3, my - mr * 0.2, mr * 0.2, mr * 0.2, (0.8, 0.82, 0.74), outline=False, a=P["moon"])
    if P["sun"] > 0.01:
        sx = 0.2 * W if P["sh"] > 0 else 0.8 * W
        sy = H * (0.50 - 0.36 * P["sun"])
        R = 0.05 * H
        _glow(ctx, sx, sy, R * 4, P["sunc"], 0.5)
        _ell(ctx, sx, sy, R, R, P["sunc"], outline=False)
    m = cairo.LinearGradient(0, H * 0.46, 0, H * 0.64)
    m.add_color_stop_rgba(0, *P["bot"], 0.0)
    m.add_color_stop_rgba(0.5, *P["bot"], 0.28)
    m.add_color_stop_rgba(1, *P["bot"], 0.0)
    ctx.rectangle(0, H * 0.46, W, H * 0.18)
    ctx.set_source(m)
    ctx.fill()


def _far(ctx, W, H, P, off):
    pts = []
    for x in range(-12, W + 14, 8):
        u = ((x + off) / FAR_PER) % 1.0
        v = (0.50 * math.sin(TAU * 2 * u + 0.7) + 0.30 * math.sin(TAU * 5 * u + 1.9)
             + 0.20 * math.sin(TAU * 11 * u + 0.3) + 0.12 * math.sin(TAU * 23 * u))
        pts.append((x, H * (HOR - 0.03) - H * 0.13 * (v + 1.0) / 2.0))
    _poly(ctx, pts + [(W + 14, H), (-12, H)], _lit(_mix(FAR_COL, P["bot"], 0.45), P))
    tcol = _lit(_mix(FAR_COL, P["bot"], 0.3), P, 0.85)
    for i, (x, y) in enumerate(pts):
        if i % 2:
            _poly(ctx, [(x - 5, y + 2), (x, y - 9), (x + 5, y + 2)], tcol)


def _mid(ctx, W, H, t, P, off):
    _poly(ctx, [(0, GND * H), (W, GND * H), (W, H), (0, H)], _lit(EARTH_COL, P))
    g = cairo.LinearGradient(0, GND * H, 0, GND * H + 0.06 * H)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.35)
    g.add_color_stop_rgba(1, 0, 0, 0, 0.0)
    ctx.rectangle(0, GND * H, W, 0.06 * H); ctx.set_source(g); ctx.fill()
    _poly(ctx, [(W * 0.40, GND * H), (W * 0.60, GND * H), (W * 1.00, H), (W * 0.00, H)], _lit(PATH_COL, P, 0.8))
    _poly(ctx, [(W * 0.44, GND * H), (W * 0.56, GND * H), (W * 0.98, H), (W * 0.02, H)], _lit(PATH_COL, P, 1.0))
    tx = 0.70 * W - off
    sh = P["sh"]
    side = -1 if sh > 0 else 1     # phía có ánh sáng
    for tr, x in _tiles(off, MID_PER, W, TREES):
        if abs(x - tx) < 0.15 * W:
            continue
        base = GND * H + 0.02 * H
        hgt = tr["h"] * H
        top = base - hgt
        tw = tr["w"] * H
        _shadow(ctx, x, base, hgt, sh, H, 0.30)
        tc = _lit(TRUNK_COL, P, 0.9)
        _poly(ctx, [(x - tw, base), (x + tw, base), (x + tw * 0.6, top + 0.05 * H), (x - tw * 0.6, top + 0.05 * H)], tc, outline=True, lw=1.0)
        # mặt tối đổ khối ở phía xa nguồn sáng
        s = -side
        _poly(ctx, [(x, base), (x + s * tw, base), (x + s * tw * 0.6, top + 0.05 * H), (x, top + 0.05 * H)], _lit(TRUNK_COL, P, 0.55))
        cr = tr["cr"] * H * tr["v"]
        cc = _lit(MID_COL, P)
        for dx, dy, k in ((0, 0, 1.0), (-0.6, 0.3, 0.75), (0.6, 0.3, 0.8)):
            _ell(ctx, x + dx * cr, top + dy * cr, cr * k, cr * k * 0.85, cc)
        # bóng dưới tán và mảng sáng phía nguồn sáng
        _ell(ctx, x - s * 0.1 * cr, top + 0.65 * cr, cr * 1.3, cr * 0.3, _lit(MID_COL, P, 0.5), outline=False, a=0.7)
        hl = _mix(MID_COL, P["light"], 0.35)
        _ell(ctx, x + side * 0.35 * cr, top - 0.25 * cr, cr * 0.55, cr * 0.4, _lit(hl, P, 1.5), outline=False, a=0.8)
    _table(ctx, W, H, P, tx, t)
    for i, f in enumerate(TORCH_X):
        for k in range(-1, int(W / MID_PER) + 3):
            x = f * MID_PER + k * MID_PER - off
            if -80 < x < W + 80:
                _shadow(ctx, x, GND * H + 0.03 * H, 0.25 * H, sh, H, 0.25)
                _torch(ctx, x, GND * H + 0.03 * H, H, P, t, i * 1.7)


def _near(ctx, W, H, t, P, off):
    for lf, x in _tiles(off, NEAR_PER, W, LEAVES, pad=60):
        ctx.save()
        ctx.translate(x, lf["y"] * H)
        ctx.rotate(math.radians(lf["a"]))
        ctx.scale(lf["L"] * H * 0.55, lf["L"] * H * 0.22)
        ctx.arc(0, 0, 1, 0, TAU)
        ctx.restore()
        _set(ctx, _lit(NEAR_COL, P, lf["v"] * 1.2))
        ctx.fill_preserve()
        ctx.set_line_width(1.2)
        _set(ctx, OUT, 0.7)
        ctx.stroke()
    for st, x in _tiles(off, NEAR_PER, W, STUBS, pad=80):
        w = st["w"] * H
        _poly(ctx, [(x - w, -2), (x + w, -2), (x + w * 0.7, 0.40 * H), (x - w * 0.7, 0.40 * H)],
              _lit(NEAR_COL, P, 1.2), outline=True, lw=2.0)
        _poly(ctx, [(x + w * 0.1, -2), (x + w, -2), (x + w * 0.7, 0.40 * H), (x + w * 0.2, 0.40 * H)], _lit(NEAR_COL, P, 0.7))
    _poly(ctx, [(0, NEAR_TOP * H), (W * 0.25, NEAR_TOP * H + 4), (W * 0.75, NEAR_TOP * H - 2),
                (W, NEAR_TOP * H + 3), (W, H), (0, H)], _lit((0.12, 0.09, 0.06), P), outline=True, lw=2.0)
    for f, r, pos in ROCKS:
        _ell(ctx, f * W, NEAR_TOP * H + pos * H * 0.6, r * H, r * H * 0.45, _lit((0.24, 0.22, 0.18), P))
    for i in range(0, int(W), 48):
        x = i + 10
        _poly(ctx, [(x - 6, H), (x, H - 0.05 * H), (x + 6, H)], _lit(NEAR_COL, P, 1.2))


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC53. layer: sky | far | mid | near | all. cam_x tính bằng mét.
    Thị sai: far 5%, mid 25%, near 100%. Lớp near để trống 40–90% chiều cao."""
    P = TODS.get(tod, TODS["morning"])
    off = cam_x * PX_PER_M
    ctx.save()
    try:
        if layer in ("sky", "all"):
            _sky(ctx, W, H, t, P)
        if layer in ("far", "all"):
            _far(ctx, W, H, P, off * PAR["far"])
        if layer in ("mid", "all"):
            _mid(ctx, W, H, t, P, off * PAR["mid"])
        if layer in ("near", "all"):
            _near(ctx, W, H, t, P, off * PAR["near"])
    finally:
        ctx.restore()
