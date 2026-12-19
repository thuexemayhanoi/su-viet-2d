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
    """Bóng đổ ngả theo hướng đối diện nguồn sáng; mặt trời thấp thì bóng dài."""
    sx = e["sun"][0]
    return h * (0.5 - sx) * 2 * 0.6 * (1.6 - e["alt"])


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


def _mountain(ctx, W, H, base, P, peaks, off, lit, dark, sx, bottom):
    """Dãy núi: thân sáng tới đáy; sườn khuất nguồn sáng chỉ tối một lớp mỏng theo đường đỉnh."""
    step = 8.0
    xs = [x * step - 12 for x in range(int((W + 24) / step) + 1)]
    hs = [_ridge((x + off) % P, P, peaks) for x in xs]
    pts = [(x, base - h) for x, h in zip(xs, hs)]
    _fill(ctx, pts + [(xs[-1], bottom), (xs[0], bottom)], lit)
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
            # dải tối có bề dày 35% chiều cao núi, không kéo xuống đáy
            lower = [(x, y + (base - y) * 0.35) for x, y in reversed(upper)]
            _fill(ctx, upper + lower, dark)
            i = j + 1
        else:
            i += 1


def _conifer(ctx, x, yb, h, w, lit, dark, sx):
    apex = (x, yb - h)
    _fill(ctx, [apex, (x + w, yb), (x - w, yb)], lit)
    side = 1 if sx < 0.5 else -1
    _fill(ctx, [apex, (x, yb), (x + side * w, yb)], dark)


def _stele(ctx, s, yb, H, e):
    """Bia biên giới: bệ đá, thân đá, dải đỏ, đỉnh vàng."""
    ph, pw = 0.15 * H, 0.014 * H
    stone = _lit(e, (0.66, 0.63, 0.58))
    stone_d = _lit(e, (0.42, 0.40, 0.38))
    _fill(ctx, [(s - pw * 1.7, yb), (s + pw * 1.7, yb), (s + pw * 1.5, yb - ph * 0.10),
                (s - pw * 1.5, yb - ph * 0.10)], stone_d, outline=True, lw=1.2)
    _fill(ctx, [(s - pw, yb - ph * 0.10), (s + pw, yb - ph * 0.10), (s + pw * 0.85, yb - ph),
                (s - pw * 0.85, yb - ph)], stone, outline=True, lw=1.4)
    _fill(ctx, [(s + pw * 0.25, yb - ph * 0.10), (s + pw * 0.85, yb - ph * 0.10),
                (s + pw * 0.75, yb - ph), (s + pw * 0.25, yb - ph)], stone_d, a=0.55)
    _fill(ctx, [(s - pw * 0.95, yb - ph * 0.48), (s + pw * 0.95, yb - ph * 0.48),
                (s + pw * 0.9, yb - ph * 0.66), (s - pw * 0.9, yb - ph * 0.66)],
          _lit(e, KIT["red"]), outline=True, lw=1.0)
    _fill(ctx, [(s - pw * 1.2, yb - ph), (s + pw * 1.2, yb - ph), (s, yb - ph * 1.16)],
          _lit(e, KIT["gold"]), outline=True, lw=1.0)


def _gate(ctx, x, gy, H, e):
    """Chắn gỗ biên giới: hai trụ, thanh chắn sọc đỏ vàng."""
    wood = _lit(e, (0.40, 0.26, 0.14))
    red = _lit(e, KIT["red"])
    gold = _lit(e, KIT["gold"])
    ph = 0.20 * H
    _fill(ctx, [(x - 9, gy + 6), (x - 3, gy + 6), (x - 4, gy - ph), (x - 9, gy - ph)], wood, outline=True, lw=1.4)
    _fill(ctx, [(x + 3, gy + 6), (x + 9, gy + 6), (x + 9, gy - ph), (x + 4, gy - ph)], wood, outline=True, lw=1.4)
    _fill(ctx, [(x - 6, gy - ph * 0.45), (x + 6, gy - ph * 0.45), (x + 6, gy - ph * 0.75), (x - 6, gy - ph * 0.75)],
          wood, outline=True, lw=1.2)
    ctx.save()
    ctx.set_source_rgba(0, 0, 0, 0)
    ctx.restore()
    bar = [(x - 6, gy - ph * 0.72), (x + 82, gy - ph * 0.62), (x + 82, gy - ph * 0.50), (x - 6, gy - ph * 0.60)]
    _fill(ctx, bar, red, outline=True, lw=1.2)
    for k in range(1, 4):
        t = k / 4
        a1 = (x - 6 + 88 * t, gy - ph * (0.72 - 0.12 * t))
        _fill(ctx, [a1, (a1[0] + 9, a1[1] + 0.5), (a1[0] + 9, a1[1] + 0.5 + ph * 0.04),
                    (a1[0], a1[1] + ph * 0.04)], gold, a=0.9)
    _fill(ctx, [(x - 14, gy + 6), (x + 14, gy + 6), (x + 20, gy + 10), (x - 20, gy + 10)],
          (0.05, 0.04, 0.03), a=0.25)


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
        for i in range(90):
            x, y = rng.random() * W, rng.random() * H * 0.5
            tw = 0.5 + 0.5 * math.sin(t * 2.3 + i)
            ctx.arc(x, y, 1.2, 0, TAU)
            ctx.set_source_rgba(0.9, 0.93, 1.0, 0.25 + 0.6 * tw)
            ctx.fill()
        _disc(ctx, cx, cy, 0.035 * H, e["scol"], outline=False)
        _disc(ctx, cx + 0.012 * H, cy - 0.008 * H, 0.03 * H, e["top"], outline=False)
    else:
        _disc(ctx, cx, cy, 0.035 * H, e["scol"], outline=False)
    grey = _tint(e, (0.62, 0.66, 0.70))
    rng = random.Random(21)
    for i in range(8):
        bx = rng.random() * (W + 200)
        by = H * (0.05 + 0.22 * rng.random())
        rx = W * (0.08 + 0.10 * rng.random())
        x = (bx + t * 12 * (0.5 + rng.random())) % (W + 200) - 100
        _blob(ctx, x, by, rx, H * 0.05, grey, 0.55)


# ---------------------------------------------------------------- far
def _far(ctx, W, H, t, e, off):
    P = 2.0 * W
    peaks = _peaks(101, 9, P, (0.18 * H, 0.32 * H), (0.08 * W, 0.16 * W))
    base = 0.56 * H
    haze = _mix(e["top"], e["bot"], 0.5)
    lit = _mix(_lit(e, (0.52, 0.58, 0.68)), haze, 0.45)
    dark = _mix(_lit(e, (0.36, 0.42, 0.52)), haze, 0.5)
    _mountain(ctx, W, H, base, P, peaks, off, lit, dark, e["sun"][0], H)
    _blob(ctx, W * 0.5, base - 0.05 * H, W * 0.6, 0.05 * H, haze, 0.35)


# ---------------------------------------------------------------- mid
def _mid(ctx, W, H, t, e, off):
    P = 2.0 * W
    peaks = _peaks(202, 10, P, (0.10 * H, 0.20 * H), (0.04 * W, 0.09 * W))
    base = 0.66 * H
    sx = e["sun"][0]
    lit = _lit(e, (0.32, 0.42, 0.30))
    dark = _lit(e, (0.22, 0.30, 0.22))
    _mountain(ctx, W, H, base, P, peaks, off, lit, dark, sx, H)
    rng = random.Random(303)
    trees = []
    for _ in range(80):
        u = rng.random() * P
        trees.append((u, rng.uniform(0.045 * H, 0.085 * H), rng.uniform(0.018 * H, 0.03 * H)))
    tl = _lit(e, (0.20, 0.36, 0.22))
    td = _lit(e, (0.12, 0.22, 0.14))
    ranked = [(u, h, w, _ridge(u, P, peaks)) for u, h, w in trees]
    ranked.sort(key=lambda z: z[3])
    for u, h, w, r in ranked:
        s = _wrap(u, off, P, W)
        if -60 < s < W + 60:
            _conifer(ctx, s, base - r + 4, h, w, tl, td, sx)
    um = 0.42 * P
    s = _wrap(um, off, P, W)
    if -80 < s < W + 80:
        _stele(ctx, s, base - _ridge(um, P, peaks) + 6, H, e)
    drift = (t * 16.0) % W
    for k in range(-1, 3):
        for yy, a in ((0.60 * H, 0.42), (0.68 * H, 0.30)):
            _blob(ctx, k * W * 0.8 + drift, yy, W * 0.45, 0.04 * H, _tint(e, (0.86, 0.89, 0.90)), a)


# ---------------------------------------------------------------- near
def _near(ctx, W, H, t, e, off):
    P = 2.0 * W
    gy = 0.90 * H
    sx = e["sun"][0]
    rl = _lit(e, (0.42, 0.40, 0.38))
    rd = _lit(e, (0.28, 0.26, 0.25))
    left = [(0, 0.32 * H), (0.05 * W, 0.28 * H), (0.11 * W, 0.40 * H), (0.13 * W, 0.60 * H),
            (0.10 * W, 0.88 * H), (0, 0.92 * H)]
    _fill(ctx, left, rl, outline=True)
    _fill(ctx, [(0.05 * W, 0.30 * H), (0.11 * W, 0.42 * H), (0.13 * W, 0.60 * H),
                (0.10 * W, 0.72 * H), (0.07 * W, 0.50 * H)], rd)
    _fill(ctx, [(0.04 * W, 0.90 * H), (0.10 * W, 0.88 * H), (0.12 * W, 0.92 * H)], rd, a=0.9)
    right = [(W - x, y) for x, y in left]
    _fill(ctx, right, rl, outline=True)
    _fill(ctx, [(W - 0.05 * W, 0.30 * H), (W - 0.11 * W, 0.42 * H), (W - 0.13 * W, 0.60 * H),
                (W - 0.10 * W, 0.72 * H), (W - 0.07 * W, 0.50 * H)], rd)
    road_c = _lit(e, (0.58, 0.46, 0.32))
    top = []
    x = -10.0
    while x <= W + 10:
        top.append((x, gy + 4 * math.sin((x + off) * 0.013)))
        x += 20.0
    _fill(ctx, top + [(W + 10, H), (-10, H)], road_c, outline=True, lw=1.4)
    # vết bánh xe / lối mòn đất ẩm
    rut = _lit(e, (0.44, 0.34, 0.24))
    _fill(ctx, [(0.22 * W, gy + 0.03 * H), (0.36 * W, gy + 0.03 * H), (0.30 * W, gy + 0.02 * H)], rut, a=0.5, outline=False)
    # chắn biên giới
    gx = _wrap(0.25 * P, off * 0.0 + off, P, W)
    if -120 < gx < W + 120:
        _gate(ctx, gx, gy + 0.02 * H, H, e)
    sky_c = _tint(e, _mix(e["top"], e["bot"], 0.6))
    rng = random.Random(404)
    for _ in range(8):
        u = rng.random() * P
        yy = gy + (0.03 + 0.06 * rng.random()) * H
        s = _wrap(u, off, P, W)
        if -60 < s < W + 60:
            _blob(ctx, s, yy, 0.05 * W, 0.006 * H, sky_c, 0.6)
            ripple = (t * 22 + rng.random() * 20) % 20
            ctx.arc(s, yy, ripple, 0, TAU)
            ctx.set_source_rgba(0.9, 0.95, 1.0, 0.25 * (1 - ripple / 20))
            ctx.set_line_width(1)
            ctx.stroke()
    rng = random.Random(31)
    for _ in range(120):
        u = rng.random() * P
        yy = gy + (0.02 + 0.09 * rng.random()) * H
        r = 2.0 + 4.0 * rng.random()
        s = _wrap(u, off, P, W)
        if -20 < s < W + 20:
            _disc(ctx, s, yy, r, _lit(e, (0.42, 0.36, 0.28), 0.75 + 0.35 * rng.random()), outline=False)
    rng = random.Random(41)
    trees = [(rng.random() * P, rng.uniform(0.9, 1.15)) for _ in range(14)]
    lg = _lit(e, (0.16, 0.34, 0.18))
    dg = _lit(e, (0.08, 0.20, 0.11))
    side = 1 if sx < 0.5 else -1
    for u, k in trees:
        s = _wrap(u, off, P, W)
        a = 0.0
        if -80 < s < 0.14 * W:
            a = 1.0
        elif 0.86 * W < s < W + 80:
            a = 1.0
        if 0.14 * W < s < 0.20 * W:
            a = max(a, (0.20 * W - s) / (0.06 * W))
        if 0.80 * W < s < 0.86 * W:
            a = max(a, (s - 0.80 * W) / (0.06 * W))
        if a <= 0.02:
            continue
        dx = _shadow_dx(e, 0.6 * H) * k
        _fill(ctx, [(s - 10 * k, gy + 0.01 * H), (s + 10 * k, gy + 0.01 * H),
                    (s + dx + 18 * k, gy + 0.07 * H), (s + dx - 18 * k, gy + 0.07 * H)],
              (0.10, 0.07, 0.05), a=0.35 * a, outline=False)
        # thân thon, nhánh tối phía khuất sáng, gốc loe
        _fill(ctx, [(s - 6 * k, gy + 6), (s + 6 * k, gy + 6), (s + 3 * k, 0.26 * H), (s - 3 * k, 0.26 * H)],
              TRUNK, a=a, outline=True)
        _fill(ctx, [(s + side * 1 * k, gy + 4), (s + side * 4 * k, gy + 4), (s + side * 2 * k, 0.26 * H),
                    (s + side * 0.5 * k, 0.26 * H)], (0.18, 0.12, 0.07), a=a * 0.8, outline=False)
        for dx_, dy_, r in ((0, 0.12, 0.07), (-0.04, 0.20, 0.06), (0.05, 0.19, 0.06), (0, 0.27, 0.05)):
            cx = s + dx_ * H * k
            cy = dy_ * H
            rr = r * H * k
            _disc(ctx, cx, cy, rr, dg, a=a)
            _disc(ctx, cx - side * 0.22 * rr, cy - 0.22 * rr, rr * 0.7, lg, a=a)


def _rain(ctx, W, H, t):
    rng = random.Random(55)
    ctx.set_source_rgba(0.82, 0.88, 0.95, 0.22)
    ctx.set_line_width(1.2)
    for _ in range(140):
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
