# -*- coding: utf-8 -*-
"""BC08 - Đường núi biên giới (preset mountain_pass) cho series Sử Việt 2D.
Cắt giấy vẽ bằng cairo thuần. Deterministic nhờ random.Random(seed); không đọc file, không mạng."""
import math
import random
import cairo

META = {"id": "BC08", "ten": "Đường núi biên giới", "layers": ["sky", "far", "mid", "near"]}

PPM = 40.0
PAR = {"far": 0.05, "mid": 0.25, "near": 1.0}
OUT = (0.10, 0.07, 0.05)
TAU = math.tau
TRUNK = (0.30, 0.20, 0.12)


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


KIT = {"red": hex2rgb("#B71C1C"), "gold": hex2rgb("#FFC107"), "iron": hex2rgb("#5D4037")}

TOD = {
    "dawn":    dict(top=(0.36, 0.40, 0.56), bot=(0.98, 0.74, 0.56), sun=(0.16, 0.62), scol=(1.0, 0.72, 0.45),
                    alt=0.15, light=0.78, tint=(1.00, 0.90, 0.84), star=0.0),
    "morning": dict(top=(0.42, 0.64, 0.84), bot=(0.84, 0.90, 0.93), sun=(0.28, 0.28), scol=(1.0, 0.96, 0.85),
                    alt=0.45, light=0.95, tint=(1.0, 1.0, 1.0), star=0.0),
    "noon":    dict(top=(0.30, 0.56, 0.86), bot=(0.78, 0.88, 0.94), sun=(0.50, 0.10), scol=(1.0, 1.0, 0.95),
                    alt=0.90, light=1.00, tint=(1.0, 1.0, 1.0), star=0.0),
    "dusk":    dict(top=(0.22, 0.18, 0.38), bot=(0.95, 0.52, 0.32), sun=(0.86, 0.62), scol=(1.0, 0.60, 0.30),
                    alt=0.20, light=0.66, tint=(1.0, 0.84, 0.74), star=0.0),
    "night":   dict(top=(0.02, 0.04, 0.09), bot=(0.10, 0.14, 0.22), sun=(0.72, 0.16), scol=(0.80, 0.86, 0.96),
                    alt=0.40, light=0.36, tint=(0.70, 0.80, 1.00), star=1.0),
}


def _env(tod):
    e = dict(TOD.get(tod, TOD["morning"]))
    e["light"] *= 0.88
    return e


def _tint(e, c):
    return tuple(min(1.0, c[i] * e["tint"][i]) for i in range(3))


def _lit(e, c, k=1.0):
    return tuple(min(1.0, c[i] * e["tint"][i] * e["light"] * k) for i in range(3))


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _shadow_dx(e, h):
    """Độ lệch bóng trên mặt đất: mặt trời ở phía nào thì bóng đổ về phía ngược lại, thấp thì bóng dài."""
    side = 1 if e["sun"][0] < 0.5 else -1
    return -side * h * (1.6 - e["alt"]) * 0.9


def _fill(ctx, pts, rgb, a=1.0, outline=False, lw=1.6):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        ctx.set_source_rgba(OUT[0], OUT[1], OUT[2], a)
        ctx.stroke()
    else:
        ctx.fill()


def _disc(ctx, x, y, r, rgb, a=1.0, outline=True):
    ctx.arc(x, y, r, 0, TAU)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(1.6)
        ctx.set_source_rgba(OUT[0], OUT[1], OUT[2], a)
        ctx.stroke()
    else:
        ctx.fill()


def _blob(ctx, x, y, rx, ry, rgb, a):
    """Đốm mờ mềm (sương, mây)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.5), max(ry, 0.5))
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
    g.add_color_stop_rgba(0, rgb[0], rgb[1], rgb[2], a)
    g.add_color_stop_rgba(1, rgb[0], rgb[1], rgb[2], 0.0)
    ctx.set_source(g)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.fill()
    ctx.restore()


def _wrap(u, off, P, W):
    s = (u - off) % P
    return s - P if s > W + 80 else s


def _peaks(seed, n, P, hr, wr):
    rng = random.Random(seed)
    return [(rng.random() * P, rng.uniform(*hr), rng.uniform(*wr)) for _ in range(n)]


def _ridge(u, P, peaks):
    y = 0.0
    for px, h, w in peaks:
        d = abs(u - px)
        d = min(d, P - d)
        v = h * math.exp(-(d / w) ** 2)
        if v > y:
            y = v
    if y > 0:
        y += 4 * math.sin(u * 0.031) + 2 * math.sin(u * 0.11 + 0.5)
    return max(0.0, y)


def _mountain(ctx, W, base, P, peaks, off, lit, dark, sx, bottom, step=10.0):
    """Dãy núi: thân sáng tới đáy; sườn khuất nguồn sáng tối một dải mỏng theo đường đỉnh."""
    xs = [x * step - 12 for x in range(int((W + 24) / step) + 1)]
    hs = [_ridge((x + off) % P, P, peaks) for x in xs]
    pts = [(x, base - h) for x, h in zip(xs, hs)]
    _fill(ctx, pts + [(xs[-1], bottom), (xs[0], bottom)], lit, outline=True, lw=1.2)
    n = len(xs)
    flags = [False] * n
    for i in range(1, n - 1):
        flags[i] = (hs[i + 1] - hs[i - 1]) * (0.5 - sx) < 0
    i = 0
    while i < n:
        if flags[i]:
            j = i
            while j + 1 < n and flags[j + 1]:
                j += 1
            upper = pts[i:j + 1]
            lower = [(x, y + (base - y) * 0.35) for x, y in reversed(upper)]
            _fill(ctx, upper + lower, dark)
            i = j + 1
        else:
            i += 1


def _conifer(ctx, x, yb, h, w, lit, dark, sx):
    """Cây kim cắt giấy: hai tầng tán có viền, nửa khuất tối."""
    side = 1 if sx < 0.5 else -1
    for k, (fy, fw) in enumerate(((0.0, 1.0), (0.35, 0.72))):
        ay = yb - h * (1 - fy * 0.5)
        bw = w * fw
        by = yb - h * (0.45 - fy * 0.3)
        _fill(ctx, [(x, ay - h * 0.55), (x + bw, by), (x - bw, by)], lit, outline=True, lw=1.1)
        _fill(ctx, [(x, ay - h * 0.55), (x, by), (x + side * bw, by)], dark, a=0.9)
    _fill(ctx, [(x - w * 0.12, yb), (x + w * 0.12, yb), (x + w * 0.12, yb - h * 0.22), (x - w * 0.12, yb - h * 0.22)],
          TRUNK, outline=True, lw=1.0)


def _stele(ctx, s, yb, H, e, scale=1.0):
    """Bia biên giới: bệ đá, thân đá, dải đỏ, đỉnh vàng, bóng đổ dưới chân."""
    ph, pw = 0.24 * H * scale, 0.02 * H * scale
    stone = _lit(e, (0.66, 0.63, 0.58))
    stone_d = _lit(e, (0.42, 0.40, 0.38))
    _fill(ctx, [(s - pw * 2.4, yb + 2), (s + pw * 2.8, yb + 2), (s + pw * 3.4, yb + 8), (s - pw * 1.6, yb + 8)],
          (0.05, 0.04, 0.03), a=0.3)
    _fill(ctx, [(s - pw * 1.7, yb), (s + pw * 1.7, yb), (s + pw * 1.5, yb - ph * 0.10),
                (s - pw * 1.5, yb - ph * 0.10)], stone_d, outline=True, lw=1.2)
    _fill(ctx, [(s - pw, yb - ph * 0.10), (s + pw, yb - ph * 0.10), (s + pw * 0.85, yb - ph),
                (s - pw * 0.85, yb - ph)], stone, outline=True, lw=1.4)
    _fill(ctx, [(s + pw * 0.25, yb - ph * 0.10), (s + pw * 0.85, yb - ph * 0.10),
                (s + pw * 0.75, yb - ph), (s + pw * 0.25, yb - ph)], stone_d, a=0.6)
    _fill(ctx, [(s - pw * 0.95, yb - ph * 0.48), (s + pw * 0.95, yb - ph * 0.48),
                (s + pw * 0.9, yb - ph * 0.66), (s - pw * 0.9, yb - ph * 0.66)],
          _lit(e, KIT["red"]), outline=True, lw=1.0)
    _fill(ctx, [(s - pw * 1.2, yb - ph), (s + pw * 1.2, yb - ph), (s, yb - ph * 1.16)],
          _lit(e, KIT["gold"]), outline=True, lw=1.0)


def _gate(ctx, x, gy, H, e):
    """Chắn gỗ biên giới: hai trụ, thanh chắn sọc đỏ vàng, bóng dài trên mặt đất."""
    wood = _lit(e, (0.40, 0.26, 0.14))
    red = _lit(e, KIT["red"])
    gold = _lit(e, KIT["gold"])
    ph = 0.30 * H
    dx = _shadow_dx(e, 0.25 * H)
    _fill(ctx, [(x - 10, gy + 4), (x + 30, gy + 4), (x + 30 + dx * 0.2, gy + 14), (x - 10 + dx * 0.2, gy + 14)],
          (0.05, 0.04, 0.03), a=0.28)
    _fill(ctx, [(x - 11, gy + 6), (x - 3, gy + 6), (x - 4, gy - ph), (x - 11, gy - ph)], wood, outline=True, lw=1.4)
    _fill(ctx, [(x + 3, gy + 6), (x + 11, gy + 6), (x + 11, gy - ph), (x + 4, gy - ph)], wood, outline=True, lw=1.4)
    bar = [(x - 6, gy - ph * 0.74), (x + 96, gy - ph * 0.62), (x + 96, gy - ph * 0.50), (x - 6, gy - ph * 0.60)]
    _fill(ctx, bar, red, outline=True, lw=1.2)
    for k in range(1, 5):
        t = k / 5
        a1 = (x - 6 + 102 * t, gy - ph * (0.74 - 0.12 * t))
        _fill(ctx, [a1, (a1[0] + 10, a1[1] + 0.5), (a1[0] + 10, a1[1] + 0.5 + ph * 0.05),
                    (a1[0], a1[1] + ph * 0.05)], gold, a=0.95)


def _cliff(ctx, W, H, e, mirror):
    """Vách đá: mặt sáng bên ngoài, mặt tối đổ khối về phía đối diện nguồn sáng, viền cắt giấy."""
    def m(x):
        return W - x if mirror else x
    rl = _lit(e, (0.46, 0.44, 0.42))
    rd = _lit(e, (0.26, 0.24, 0.23))
    rim = _lit(e, (0.70, 0.64, 0.56))
    outline = [(m(0), 0.32 * H), (m(0.05 * W), 0.28 * H), (m(0.11 * W), 0.40 * H), (m(0.13 * W), 0.60 * H),
               (m(0.10 * W), 0.88 * H), (m(0), 0.92 * H)]
    _fill(ctx, outline, rl, outline=True, lw=2.0)
    _fill(ctx, [(m(0.05 * W), 0.30 * H), (m(0.11 * W), 0.42 * H), (m(0.13 * W), 0.60 * H),
                (m(0.10 * W), 0.72 * H), (m(0.06 * W), 0.48 * H)], rd)
    _fill(ctx, [(m(0.05 * W), 0.29 * H), (m(0.11 * W), 0.41 * H), (m(0.115 * W), 0.42 * H),
                (m(0.055 * W), 0.31 * H)], rim, a=0.8)
    _fill(ctx, [(m(0.0), 0.90 * H), (m(0.10 * W), 0.88 * H), (m(0.12 * W), 0.93 * H), (m(0.0), 0.95 * H)],
          rd, a=0.9)


# ---------------------------------------------------------------- sky
def _sky(ctx, W, H, t, e):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *_tint(e, e["top"]))
    g.add_color_stop_rgb(1, *_tint(e, e["bot"]))
    ctx.rectangle(0, 0, W, H)
    ctx.set_source(g)
    ctx.fill()
    cx, cy = e["sun"][0] * W, e["sun"][1] * H
    glow = cairo.RadialGradient(cx, cy, 0, cx, cy, 0.45 * H)
    glow.add_color_stop_rgba(0, *e["scol"], 0.55)
    glow.add_color_stop_rgba(1, *e["scol"], 0.0)
    ctx.rectangle(0, 0, W, H)
    ctx.set_source(glow)
    ctx.fill()
    if e["star"] > 0:
        rng = random.Random(7)
        for i in range(50):
            x, y = rng.random() * W, rng.random() * H * 0.5
            tw = 0.5 + 0.5 * math.sin(t * 2.3 + i)
            ctx.arc(x, y, 1.2, 0, TAU)
            ctx.set_source_rgba(0.9, 0.93, 1.0, 0.25 + 0.6 * tw)
            ctx.fill()
    _disc(ctx, cx, cy, 0.035 * H, e["scol"], outline=False)
    grey = _tint(e, (0.62, 0.66, 0.70))
    rng = random.Random(21)
    for i in range(5):
        bx = rng.random() * (W + 200)
        by = H * (0.05 + 0.22 * rng.random())
        rx = W * (0.08 + 0.10 * rng.random())
        x = (bx + t * 12 * (0.5 + rng.random())) % (W + 200) - 100
        _blob(ctx, x, by, rx, H * 0.05, grey, 0.5)


# ---------------------------------------------------------------- far
def _far(ctx, W, H, t, e, off):
    P = 2.0 * W
    peaks = _peaks(101, 9, P, (0.18 * H, 0.32 * H), (0.08 * W, 0.16 * W))
    base = 0.56 * H
    haze = _mix(e["top"], e["bot"], 0.5)
    lit = _mix(_lit(e, (0.52, 0.58, 0.68)), haze, 0.45)
    dark = _mix(_lit(e, (0.36, 0.42, 0.52)), haze, 0.5)
    _mountain(ctx, W, base, P, peaks, off, lit, dark, e["sun"][0], H, step=12.0)
    _blob(ctx, W * 0.5, base - 0.05 * H, W * 0.6, 0.05 * H, haze, 0.3)


# ---------------------------------------------------------------- mid
def _mid(ctx, W, H, t, e, off):
    P = 2.0 * W
    peaks = _peaks(202, 10, P, (0.10 * H, 0.20 * H), (0.04 * W, 0.09 * W))
    base = 0.66 * H
    sx = e["sun"][0]
    lit = _lit(e, (0.32, 0.42, 0.30))
    dark = _lit(e, (0.22, 0.30, 0.22))
    _mountain(ctx, W, base, P, peaks, off, lit, dark, sx, H, step=10.0)
    rng = random.Random(303)
    tl = _lit(e, (0.20, 0.36, 0.22))
    td = _lit(e, (0.12, 0.22, 0.14))
    trees = []
    for _ in range(48):
        u = rng.random() * P
        trees.append((u, rng.uniform(0.05 * H, 0.09 * H), rng.uniform(0.02 * H, 0.032 * H)))
    ranked = sorted(((u, h, w, _ridge(u, P, peaks)) for u, h, w in trees), key=lambda z: z[3])
    for u, h, w, r in ranked:
        s = _wrap(u, off, P, W)
        if -60 < s < W + 60:
            _conifer(ctx, s, base - r + 4, h, w, tl, td, sx)
    um = 0.42 * P
    s = _wrap(um, off, P, W)
    if -80 < s < W + 80:
        _stele(ctx, s, base - _ridge(um, P, peaks) + 6, H, e, scale=0.7)
    drift = (t * 16.0) % W
    for k in range(-1, 3):
        _blob(ctx, k * W * 0.8 + drift, 0.62 * H, W * 0.45, 0.04 * H, _tint(e, (0.86, 0.89, 0.90)), 0.35)


# ---------------------------------------------------------------- near
def _near(ctx, W, H, t, e, off):
    P = 2.0 * W
    gy = 0.90 * H
    sx = e["sun"][0]
    _cliff(ctx, W, H, e, mirror=False)
    _cliff(ctx, W, H, e, mirror=True)
    road_c = _lit(e, (0.58, 0.46, 0.32))
    top = []
    x = -10.0
    while x <= W + 10:
        top.append((x, gy + 4 * math.sin((x + off) * 0.013)))
        x += 24.0
    _fill(ctx, top + [(W + 10, H), (-10, H)], road_c, outline=True, lw=1.4)
    rut = _lit(e, (0.44, 0.34, 0.24))
    _fill(ctx, [(0.22 * W, gy + 0.03 * H), (0.36 * W, gy + 0.03 * H), (0.30 * W, gy + 0.02 * H)], rut, a=0.5)
    # đạo cụ: chắn gỗ trên đường và bia phía gần
    gx = _wrap(0.25 * P, off, P, W)
    if -140 < gx < W + 140:
        _gate(ctx, gx, gy + 0.02 * H, H, e)
    sx_st = _wrap(0.62 * P, off, P, W)
    if -60 < sx_st < W + 60:
        _stele(ctx, sx_st, gy + 0.05 * H, H, e, scale=1.0)
    # cây gần: cụm cây cắt giấy đứng trên mép đường, bóng đổ ngả theo mặt trời
    rng = random.Random(41)
    lg = _lit(e, (0.16, 0.34, 0.18))
    dg = _lit(e, (0.08, 0.20, 0.11))
    trees = [(rng.random() * P, rng.uniform(0.9, 1.15)) for _ in range(12)]
    for u, k in trees:
        s = _wrap(u, off, P, W)
        a = 0.0
        if -80 < s < 0.14 * W or 0.86 * W < s < W + 80:
            a = 1.0
        elif 0.14 * W <= s <= 0.20 * W:
            a = (0.20 * W - s) / (0.06 * W)
        elif 0.80 * W <= s <= 0.86 * W:
            a = (s - 0.80 * W) / (0.06 * W)
        if a <= 0.02:
            continue
        dx = _shadow_dx(e, 0.5 * H) * k
        _fill(ctx, [(s - 12 * k, gy + 0.01 * H), (s + 12 * k, gy + 0.01 * H),
                    (s + dx + 20 * k, gy + 0.06 * H), (s + dx - 20 * k, gy + 0.06 * H)],
              (0.05, 0.04, 0.03), a=0.30 * a)
        _fill(ctx, [(s - 6 * k, gy + 6), (s + 6 * k, gy + 6), (s + 3 * k, 0.40 * H), (s - 3 * k, 0.40 * H)],
              TRUNK, a=a, outline=True, lw=1.2)
        for dx_, dy_, r in ((0, 0.20, 0.085), (-0.05, 0.29, 0.075), (0.06, 0.28, 0.075),
                            (-0.01, 0.37, 0.07), (0.03, 0.12, 0.065)):
            cx = s + dx_ * H * k
            cy = dy_ * H
            rr = r * H * k
            _disc(ctx, cx, cy, rr, dg, a=a)
            _disc(ctx, cx - (1 if sx < 0.5 else -1) * 0.25 * rr, cy - 0.25 * rr, rr * 0.6, lg, a=a)
    # sương mặt nước/đất ẩm, rất ít hạt để giữ ngân sách thời gian
    rng = random.Random(31)
    for _ in range(40):
        u = rng.random() * P
        yy = gy + (0.02 + 0.09 * rng.random()) * H
        s = _wrap(u, off, P, W)
        if -20 < s < W + 20:
            _disc(ctx, s, yy, 2.0 + 3.0 * rng.random(), _lit(e, (0.42, 0.36, 0.28)), outline=False)


def _rain(ctx, W, H, t):
    rng = random.Random(55)
    ctx.set_source_rgba(0.82, 0.88, 0.95, 0.20)
    ctx.set_line_width(1.2)
    for _ in range(90):
        x0, y0 = rng.random(), rng.random()
        spd = 0.7 + 0.6 * rng.random()
        x = (x0 * W - t * 60.0) % W
        y = (y0 * H + t * 900.0 * spd) % H
        ctx.move_to(x, y)
        ctx.line_to(x - 6, y + 18)
    ctx.stroke()


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC08. layer: sky|far|mid|near|all; cam_x (m) gây thị sai far 5%, mid 25%, near 100%."""
    e = _env(tod)
    names = META["layers"] if layer == "all" else [layer]
    ctx.save()
    for name in names:
        if name == "sky":
            _sky(ctx, W, H, t, e)
        elif name == "far":
            _far(ctx, W, H, t, e, cam_x * PPM * PAR["far"])
        elif name == "mid":
            _mid(ctx, W, H, t, e, cam_x * PPM * PAR["mid"])
        elif name == "near":
            _near(ctx, W, H, t, e, cam_x * PPM * PAR["near"])
            _rain(ctx, W, H, t)
    ctx.restore()
