# -*- coding: utf-8 -*-
"""BC53 – Lũng Nhai: rừng núi đêm, đuốc và bàn thề (cắt giấy 2D, cairo).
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
HOR = 0.56      # chân trời (tỉ lệ chiều cao)
GND = 0.82      # mặt đất lớp giữa
NEAR_TOP = 0.90 # mép trên nền đất lớp gần

# top/bot: gradient trời; amb: độ sáng môi trường; light: màu nguồn sáng chính
# sun: độ cao mặt trời/trăng (0..1); sh: tỉ lệ bóng ngang trên chiều cao (dương = sang phải)
# torch: cường độ quầng đuốc; moon: độ sáng trăng; stars: mật độ sao
TODS = {
    "dawn":    dict(top=(0.28, 0.34, 0.50), bot=(0.96, 0.66, 0.48), amb=0.62, light=(1.0, 0.78, 0.55),
                    sun=0.12, sh=1.4, torch=0.55, moon=0.0, stars=0.15, sunc=(1.0, 0.70, 0.40)),
    "morning": dict(top=(0.42, 0.63, 0.84), bot=(0.80, 0.88, 0.92), amb=0.90, light=(1.0, 0.95, 0.85),
                    sun=0.35, sh=0.8, torch=0.15, moon=0.0, stars=0.0, sunc=(1.0, 0.95, 0.80)),
    "noon":    dict(top=(0.34, 0.56, 0.86), bot=(0.78, 0.90, 0.97), amb=1.00, light=(1.0, 1.0, 0.95),
                    sun=0.85, sh=0.25, torch=0.05, moon=0.0, stars=0.0, sunc=(1.0, 1.0, 0.92)),
    "dusk":    dict(top=(0.20, 0.18, 0.36), bot=(0.90, 0.46, 0.30), amb=0.55, light=(1.0, 0.55, 0.30),
                    sun=0.12, sh=-1.3, torch=0.80, moon=0.0, stars=0.30, sunc=(1.0, 0.55, 0.30)),
    "night":   dict(top=(0.02, 0.03, 0.08), bot=(0.09, 0.11, 0.17), amb=0.24, light=(0.55, 0.65, 0.90),
                    sun=0.0, sh=-0.5, torch=1.0, moon=0.9, stars=1.0, sunc=(0.70, 0.80, 1.0)),
}
FAR_COL = (0.20, 0.27, 0.30)
MID_COL = (0.13, 0.24, 0.16)
TRUNK_COL = (0.30, 0.20, 0.12)
EARTH_COL = (0.22, 0.18, 0.12)
PATH_COL = (0.50, 0.40, 0.26)
NEAR_COL = (0.07, 0.13, 0.08)
TORCH_X = (0.10, 0.42, 0.90)     # vị trí đuốc trong một chu kỳ lớp giữa (tỉ lệ)


def _rng(k):
    return random.Random(SEED * 1000 + k)


def _build():
    r = _rng(1)
    trees = [dict(x=r.uniform(0, MID_PER), h=r.uniform(0.26, 0.42), w=r.uniform(0.016, 0.028),
                  cr=r.uniform(0.055, 0.095), v=r.uniform(0.85, 1.15)) for _ in range(34)]
    r = _rng(2)
    leaves = [dict(x=r.uniform(0, NEAR_PER), y=r.uniform(0.0, 0.34), a=r.uniform(-70, 70),
                   L=r.uniform(0.035, 0.07), v=r.uniform(0.8, 1.2)) for _ in range(64)]
    r = _rng(3)
    stars = [(r.random(), r.uniform(0.0, 0.5), r.uniform(0.8, 1.8), r.uniform(0, TAU)) for _ in range(90)]
    r = _rng(4)
    stubs = [dict(x=f * NEAR_PER, w=r.uniform(0.03, 0.045)) for f in (0.08, 0.52, 0.88)]
    rocks = [(r.random(), r.uniform(0.012, 0.03), r.uniform(0.04, 0.09)) for _ in range(14)]
    return trees, leaves, stars, stubs, rocks


TREES, LEAVES, STARS, STUBS, ROCKS = _build()


# ---------------------------------------------------------------- tiện ích
def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _lit(c, P, k=1.0):
    """Màu lớp sau khi nhuộm theo ánh sáng: môi trường + tông nguồn sáng chính."""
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


def _ell(ctx, x, y, rx, ry, rgb, outline=True, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.1), max(ry, 0.1))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _set(ctx, rgb, a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(1.5)
        _set(ctx, OUT, 0.9)
        ctx.stroke()
    else:
        ctx.fill()


def _shadow(ctx, x, yb, hgt, sh, H, strength=0.35):
    """Bóng đổ dài theo hướng ánh sáng, dẹt trên mặt đất."""
    L = abs(sh) * hgt
    cx = x + sh * hgt * 0.5
    _ell(ctx, cx, yb, L * 0.5 + 6, 0.010 * H, (0.02, 0.02, 0.03), outline=False, a=strength)


def _tiles(off, per, W, items, pad=120):
    """Lặp chu kỳ theo chiều ngang, trả về (item, x_màn_hình) đã cắt biên."""
    for k in range(-1, int(W / per) + 3):
        base = k * per - off
        for it in items:
            x = it["x"] + base
            if -pad < x < W + pad:
                yield it, x


def _torch(ctx, x, yb, H, P, t, ph):
    """Cột đuốc, ngọn lửa dao động và quầng sáng ấm."""
    top = yb - 0.20 * H
    _poly(ctx, [(x - 0.004 * H, yb), (x + 0.004 * H, yb), (x + 0.003 * H, top), (x - 0.003 * H, top)],
          _lit(TRUNK_COL, P), outline=True, lw=1.0)
    k = P["torch"]
    if k > 0.01:
        R = (0.16 + 0.10 * k) * H
        g = cairo.RadialGradient(x, top, 0, x, top, R)
        g.add_color_stop_rgba(0, 1.0, 0.70, 0.30, 0.55 * k)
        g.add_color_stop_rgba(1, 1.0, 0.50, 0.10, 0.0)
        ctx.set_source(g)
        ctx.arc(x, top, R, 0, TAU)
        ctx.fill()
    f = 1 + 0.12 * math.sin(t * 9 + ph) + 0.05 * math.sin(t * 17 + ph * 2)
    s = 0.035 * H
    sway = math.sin(t * 5 + ph) * s * 0.3
    ctx.move_to(x - s * 0.5, top)
    ctx.curve_to(x - s * 0.7, top - s * 0.9 * f, x - s * 0.1, top - s * 1.1 * f, x + sway, top - s * 2.0 * f)
    ctx.curve_to(x + s * 0.1, top - s * 1.1 * f, x + s * 0.7, top - s * 0.9 * f, x + s * 0.5, top)
    ctx.close_path()
    _set(ctx, (1.0, 0.45, 0.10))
    ctx.fill()
    ctx.move_to(x - s * 0.25, top)
    ctx.curve_to(x - s * 0.3, top - s * 0.6 * f, x, top - s * 0.8 * f, x + sway * 0.6, top - s * 1.2 * f)
    ctx.curve_to(x + s * 0.1, top - s * 0.6 * f, x + s * 0.3, top - s * 0.6 * f, x + s * 0.25, top)
    ctx.close_path()
    _set(ctx, (1.0, 0.92, 0.55))
    ctx.fill()


def _table(ctx, W, H, P, x, t):
    """Bàn thề: bàn gỗ thấp, khăn đỏ sẫm, chén rượu và ba nén hương."""
    y0 = 0.74 * H
    w = 0.15 * H
    th = 0.02 * H
    leg = _lit(TRUNK_COL, P, 0.8)
    for dx in (-0.38, 0.38):
        _poly(ctx, [(x + dx * w - 3, y0 + th), (x + dx * w + 3, y0 + th),
                    (x + dx * w + 3, GND * H + 0.01 * H), (x + dx * w - 3, GND * H + 0.01 * H)], leg, outline=True, lw=1.0)
    _shadow(ctx, x, GND * H + 0.01 * H, 0.10 * H, P["sh"], H, 0.30)
    cloth = _lit((0.50, 0.12, 0.10), P)
    _poly(ctx, [(x - w * 0.42, y0 + th), (x + w * 0.42, y0 + th), (x + w * 0.46, y0 + 0.08 * H),
                (x - w * 0.46, y0 + 0.08 * H)], cloth, outline=True, lw=1.0)
    _poly(ctx, [(x - w / 2, y0), (x + w / 2, y0), (x + w / 2, y0 + th), (x - w / 2, y0 + th)],
          _lit(TRUNK_COL, P, 1.1), outline=True, lw=1.2)
    _ell(ctx, x - w * 0.18, y0 - 0.006 * H, 0.022 * H, 0.009 * H, _lit((0.55, 0.45, 0.30), P))
    _ell(ctx, x - w * 0.18, y0 - 0.008 * H, 0.016 * H, 0.004 * H, _lit((0.42, 0.06, 0.05), P), outline=False)
    for i, dx in enumerate((0.12, 0.20, 0.28)):
        sx = x + w * dx
        ctx.set_line_width(2)
        _set(ctx, (0.25, 0.20, 0.15))
        ctx.move_to(sx, y0); ctx.line_to(sx + 1, y0 - 0.05 * H); ctx.stroke()
        tip = (sx + 1, y0 - 0.05 * H)
        f = 0.5 + 0.5 * math.sin(t * 7 + i * 2.1)
        _ell(ctx, tip[0], tip[1], 3 + 2 * f, 3 + 2 * f, (1.0, 0.5, 0.15), outline=False, a=0.85)
        if P["torch"] > 0.2:
            R = 0.05 * H
            g = cairo.RadialGradient(tip[0], tip[1], 0, tip[0], tip[1], R)
            g.add_color_stop_rgba(0, 1, 0.6, 0.2, 0.35 * P["torch"])
            g.add_color_stop_rgba(1, 1, 0.5, 0.1, 0.0)
            ctx.set_source(g); ctx.arc(tip[0], tip[1], R, 0, TAU); ctx.fill()


# ---------------------------------------------------------------- lớp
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
            _ell(ctx, fx * W, fy * H, s, s, (0.95, 0.95, 1.0), outline=False, a=a * 0.9)
    if P["moon"] > 0:
        mx, my, mr = 0.82 * W, 0.18 * H, 0.045 * H
        g = cairo.RadialGradient(mx, my, mr * 0.5, mx, my, mr * 4)
        g.add_color_stop_rgba(0, 0.8, 0.85, 1.0, 0.35 * P["moon"])
        g.add_color_stop_rgba(1, 0.8, 0.85, 1.0, 0.0)
        ctx.set_source(g); ctx.arc(mx, my, mr * 4, 0, TAU); ctx.fill()
        _ell(ctx, mx, my, mr, mr, (0.93, 0.94, 0.85), outline=False, a=P["moon"])
    if P["sun"] > 0.01:
        sx = 0.2 * W if P["sh"] > 0 else 0.8 * W
        sy = H * (0.50 - 0.36 * P["sun"])
        R = 0.05 * H
        g = cairo.RadialGradient(sx, sy, 0, sx, sy, R * 4)
        g.add_color_stop_rgba(0, *P["sunc"], 0.5)
        g.add_color_stop_rgba(1, *P["sunc"], 0.0)
        ctx.set_source(g); ctx.arc(sx, sy, R * 4, 0, TAU); ctx.fill()
        _ell(ctx, sx, sy, R, R, P["sunc"], outline=False)
    # sương mù dải ngang ngay trên núi
    m = cairo.LinearGradient(0, H * 0.46, 0, H * 0.64)
    m.add_color_stop_rgba(0, *P["bot"], 0.0)
    m.add_color_stop_rgba(0.5, *P["bot"], 0.28)
    m.add_color_stop_rgba(1, *P["bot"], 0.0)
    ctx.rectangle(0, H * 0.46, W, H * 0.18)
    ctx.set_source(m)
    ctx.fill()


def _far(ctx, W, H, P, off):
    """Dãy núi nền: sóng sin với số chu kỳ nguyên trong một chu kỳ lớn, nên nối liền khi cuộn."""
    pts = []
    for x in range(-12, W + 14, 6):
        u = ((x + off) / FAR_PER) % 1.0
        v = (0.50 * math.sin(TAU * 2 * u + 0.7) + 0.30 * math.sin(TAU * 5 * u + 1.9)
             + 0.20 * math.sin(TAU * 11 * u + 0.3) + 0.12 * math.sin(TAU * 23 * u))
        y = H * (HOR - 0.03) - H * 0.13 * (v + 1.0) / 2.0
        pts.append((x, y))
    col = _lit(_mix(FAR_COL, P["bot"], 0.45), P)
    _poly(ctx, pts + [(W + 14, H), (-12, H)], col, outline=False)
    # rặng cây thấp trên đỉnh núi, ghép cùng nhịp với đường viền
    tcol = _lit(_mix(FAR_COL, P["bot"], 0.3), P, 0.85)
    for i, (x, y) in enumerate(pts[::2]):
        if i % 2:
            _poly(ctx, [(x - 5, y + 2), (x, y - 9), (x + 5, y + 2)], tcol, outline=False)


def _mid(ctx, W, H, t, P, off):
    # đất và lối mòn
    _poly(ctx, [(0, GND * H), (W, GND * H), (W, H), (0, H)], _lit(EARTH_COL, P), outline=False)
    _poly(ctx, [(W * 0.44, GND * H), (W * 0.56, GND * H), (W * 0.98, H), (W * 0.02, H)],
          _lit(PATH_COL, P, 0.9), outline=False)
    # cây rừng: thân, tán ba cụm tròn, bóng đổ theo ánh sáng
    for tr, x in _tiles(off, MID_PER, W, TREES):
        base = GND * H + 0.02 * H
        hgt = tr["h"] * H
        top = base - hgt
        _shadow(ctx, x, base, hgt, P["sh"], H, 0.30)
        _poly(ctx, [(x - tr["w"] * H, base), (x + tr["w"] * H, base),
                    (x + tr["w"] * H * 0.6, top + 0.05 * H), (x - tr["w"] * H * 0.6, top + 0.05 * H)],
              _lit(TRUNK_COL, P, 0.9), outline=True, lw=1.0)
        cr = tr["cr"] * H * tr["v"]
        ccol = _lit(MID_COL, P)
        for dx, dy, k in ((0, 0, 1.0), (-0.6, 0.3, 0.75), (0.6, 0.3, 0.8)):
            _ell(ctx, x + dx * cr, top + dy * cr, cr * k, cr * k * 0.85, ccol, outline=True)
    # bàn thề (một vật cố định, cuộn theo thị sai lớp giữa)
    _table(ctx, W, H, P, 0.70 * W - off, t)
    # đuốc
    for i, f in enumerate(TORCH_X):
        for k in range(-1, int(W / MID_PER) + 3):
            x = f * MID_PER + k * MID_PER - off
            if -80 < x < W + 80:
                _torch(ctx, x, GND * H + 0.03 * H, H, P, t, i * 1.7)


def _near(ctx, W, H, t, P, off):
    # tán lá rủ từ mép trên
    for lf, x in _tiles(off, NEAR_PER, W, LEAVES, pad=60):
        y = lf["y"] * H
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(math.radians(lf["a"]))
        ctx.scale(lf["L"] * H * 0.55, lf["L"] * H * 0.22)
        ctx.arc(0, 0, 1, 0, TAU)
        ctx.restore()
        _set(ctx, _lit(NEAR_COL, P, lf["v"]))
        ctx.fill_preserve()
        ctx.set_line_width(1.5)
        _set(ctx, OUT, 0.9)
        ctx.stroke()
    # thân gần: chỉ đoạn trên, dừng ở 40% chiều cao để không che lối đứng
    for st, x in _tiles(off, NEAR_PER, W, STUBS, pad=80):
        w = st["w"] * H
        _poly(ctx, [(x - w, -2), (x + w, -2), (x + w * 0.7, 0.40 * H), (x - w * 0.7, 0.40 * H)],
              _lit(NEAR_COL, P, 1.1), outline=True, lw=2.0)
    # nền đất gần: mép bằng phẳng ở 90% chiều cao, sỏi và cỏ ở mép dưới
    _poly(ctx, [(0, NEAR_TOP * H), (W * 0.25, NEAR_TOP * H + 4), (W * 0.75, NEAR_TOP * H - 2),
                (W, NEAR_TOP * H + 3), (W, H), (0, H)], _lit((0.12, 0.09, 0.06), P), outline=True, lw=2.0)
    for f, r, pos in ROCKS:
        x = f * W
        y = NEAR_TOP * H + pos * H * 0.6
        _ell(ctx, x, y, r * H, r * H * 0.45, _lit((0.22, 0.20, 0.17), P), outline=True)
    for i in range(0, int(W), 48):
        x = i + 10
        _poly(ctx, [(x - 6, H), (x, H - 0.05 * H), (x + 6, H)], _lit(NEAR_COL, P, 1.2), outline=False)


# ---------------------------------------------------------------- API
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
