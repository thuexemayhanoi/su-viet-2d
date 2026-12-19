# -*- coding: utf-8 -*-
"""Bối cảnh BC54 'Rừng Lam Sơn' – cắt giấy 2D bằng cairo.
Ba lớp thị sai (far 5%, mid 25%, near 100% của cam_x), suối chảy ở lớp mid.
Chỉ dùng math, random.Random(seed) và cairo. Không đọc file, không mạng."""
import math
import random
import cairo

META = {"id": "BC54", "ten": "Rừng Lam Sơn", "layers": ["sky", "far", "mid", "near"]}

TAU = math.tau
OUTLINE = (0.10, 0.07, 0.05)
SEED = 54
PX_PER_M = 30.0
PARALLAX = {"far": 0.05, "mid": 0.25, "near": 1.0}
CLEAR = (0.2, 0.8)            # dải giữa lớp near để trống cho nhân vật
HZ, GY, STREAM_Y = 0.50, 0.70, 0.80

TOD = {
    "dawn":    dict(top=(0.36, 0.42, 0.62), bot=(0.98, 0.72, 0.52), sun=(0.10, 0.44), scol=(1.0, 0.70, 0.45),
                    amb=0.85, night=0.0, shl=0.90, shd=1.0, haze=(0.90, 0.66, 0.55)),
    "morning": dict(top=(0.52, 0.74, 0.92), bot=(0.97, 0.92, 0.78), sun=(0.22, 0.20), scol=(1.0, 0.93, 0.65),
                    amb=1.0, night=0.0, shl=0.35, shd=0.5, haze=(0.90, 0.91, 0.84)),
    "noon":    dict(top=(0.36, 0.66, 0.95), bot=(0.78, 0.90, 1.0), sun=(0.50, 0.06), scol=(1.0, 1.0, 0.90),
                    amb=1.05, night=0.0, shl=0.08, shd=0.2, haze=(0.82, 0.90, 0.95)),
    "dusk":    dict(top=(0.28, 0.22, 0.42), bot=(0.96, 0.50, 0.30), sun=(0.88, 0.46), scol=(1.0, 0.55, 0.25),
                    amb=0.75, night=0.2, shl=0.90, shd=1.0, haze=(0.85, 0.55, 0.42)),
    "night":   dict(top=(0.04, 0.06, 0.16), bot=(0.10, 0.14, 0.28), sun=(0.75, 0.18), scol=(0.80, 0.85, 1.0),
                    amb=0.40, night=0.7, shl=0.30, shd=0.25, haze=(0.20, 0.25, 0.38)),
}

_CACHE = {}


# ---------------------------------------------------------------- tiện ích
def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _mul(c, f):
    return tuple(min(1.0, max(0.0, v * f)) for v in c)


def _lit(c, tp, haze=0.0):
    """Đổi màu theo giờ: pha sương mù, pha xanh đêm, nhân độ sáng môi trường."""
    c = _mix(c, tp["haze"], haze)
    c = _mix(c, (0.25, 0.32, 0.50), tp["night"] * 0.55)
    return _mul(c, tp["amb"])


def _poly(ctx, pts, rgb, a=1.0, ol=True, lw=1.6):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    if ol:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        ctx.set_source_rgba(OUTLINE[0], OUTLINE[1], OUTLINE[2], a)
        ctx.stroke()
    else:
        ctx.fill()


def _ell(ctx, x, y, rx, ry, rgb, a=1.0, ol=True, lw=1.4):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.5), max(ry, 0.5))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    if ol:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        ctx.set_source_rgba(OUTLINE[0], OUTLINE[1], OUTLINE[2], a)
        ctx.stroke()
    else:
        ctx.fill()


def _seg(ctx, p, q, w, rgb, a=1.0, ol=True):
    ctx.set_line_cap(1)
    if ol:
        ctx.set_line_width(w + 2.5)
        ctx.set_source_rgba(OUTLINE[0], OUTLINE[1], OUTLINE[2], a)
        ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()
    ctx.set_line_width(w)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()


def _world(W):
    """Thế giới ngẫu nhiên tất định, chu kỳ P = 2W để thị sai lặp mượt."""
    if W in _CACHE:
        return _CACHE[W]
    P = float(max(2 * W, 400))
    rng = random.Random(SEED * 1000 + W)
    w = dict(P=P, ph=[rng.uniform(0, TAU) for _ in range(8)])
    w["trees"] = sorted(
        [dict(x=rng.uniform(0, P), d=rng.uniform(0.56, 0.68), s=rng.uniform(0.8, 1.2), k=rng.random() < 0.35)
         for _ in range(max(12, int(P / 110)))], key=lambda o: o["d"])
    w["stones"] = [dict(x=rng.uniform(0, P), bank=rng.random() < 0.5, r=rng.uniform(0.012, 0.022),
                        v=rng.uniform(-1, 1)) for _ in range(int(P / 90))]
    w["ripples"] = [dict(x=rng.uniform(0, P), yo=rng.random(), ln=rng.uniform(10, 30))
                    for _ in range(int(P / 45))]
    w["trunks"] = [dict(x=rng.uniform(0, P), s=rng.uniform(0.85, 1.25), bam=rng.random() < 0.35)
                   for _ in range(int(P / 170))]
    w["bushes"] = [dict(x=rng.uniform(0, P), s=rng.uniform(0.7, 1.3)) for _ in range(int(P / 120))]
    w["tufts"] = [dict(x=rng.uniform(0, P), h=rng.uniform(0.02, 0.045)) for _ in range(int(P / 35))]
    w["clouds"] = [dict(x=rng.uniform(0, W), y=rng.uniform(0.08, 0.30), r=rng.uniform(0.6, 1.2))
                   for _ in range(6)]
    w["stars"] = [dict(x=rng.uniform(0, W), y=rng.uniform(0, 0.4), r=rng.uniform(0.8, 1.6),
                       p=rng.uniform(0, TAU)) for _ in range(45)]
    _CACHE[W] = w
    return w


def _shift0(off, P):
    """Lệch màn hình cho đa giác tuần hoàn: vẽ tại s0 và s0+P."""
    return -(off % P)


def _objs(x, off, P, W, pad=80):
    """Vị trí màn hình của vật thể lặp (hai bản sao, lọc theo khung)."""
    sx = (x - off) % P
    return [c for c in (sx, sx - P) if -pad < c < W + pad]


def _ridge(x, P, ph, base, amp):
    """Đường gờ núi tuần hoàn (abs(sin) cho đỉnh nhọn)."""
    u = TAU * x / P
    return base - amp * (0.55 * abs(math.sin(3 * u + ph[0])) + 0.30 * abs(math.sin(5 * u + ph[1]))
                         + 0.15 * abs(math.sin(11 * u + ph[2])))


def _stream_top(x, P, ph, H):
    u = TAU * x / P
    return STREAM_Y * H + 0.012 * H * math.sin(2 * u + ph[3])


def _stream_bot(x, P, ph, H):
    u = TAU * x / P
    return _stream_top(x, P, ph, H) + 0.045 * H * (1 + 0.25 * math.sin(3 * u + ph[4]))


def _steps(P, step):
    n = int(P / step)
    return [i * step for i in range(n + 1)]


# ---------------------------------------------------------------- lớp sky
def _sky(ctx, W, H, t, tp, w):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *tp["top"])
    g.add_color_stop_rgb(1, *tp["bot"])
    ctx.set_source(g)
    ctx.paint()
    sx, sy = tp["sun"]
    cx, cy = sx * W, sy * H
    if tp["night"] > 0.5:
        for s in w["stars"]:
            a = 0.45 + 0.4 * math.sin(2 * t + s["p"])
            ctx.arc(s["x"], s["y"] * H, s["r"], 0, TAU)
            ctx.set_source_rgba(0.95, 0.95, 0.9, a)
            ctx.fill()
        _ell(ctx, cx, cy, 0.035 * H, 0.035 * H, (0.93, 0.94, 0.86), ol=False)
        return
    glow = cairo.RadialGradient(cx, cy, 0, cx, cy, 0.25 * H)
    glow.add_color_stop_rgba(0, tp["scol"][0], tp["scol"][1], tp["scol"][2], 0.65)
    glow.add_color_stop_rgba(1, tp["scol"][0], tp["scol"][1], tp["scol"][2], 0.0)
    ctx.set_source(glow)
    ctx.arc(cx, cy, 0.25 * H, 0, TAU)
    ctx.fill()
    # tia sáng xuyên tán rừng (chỉ khi mặt trời thấp hoặc vừa mọc)
    if tp["shl"] > 0.3 and tp["night"] < 0.5:
        tx = W * 0.5 + (W * 0.5 - cx) * 0.4
        for k in range(-2, 3):
            bx = tx + k * 0.11 * W
            _poly(ctx, [(cx, cy), (bx - 0.04 * W, H), (bx + 0.04 * W, H)], tp["scol"], a=0.06, ol=False)
    _ell(ctx, cx, cy, 0.035 * H, 0.035 * H, tp["scol"], ol=False)
    cl = _lit((0.98, 0.97, 0.94), tp, haze=0.1)
    for c in w["clouds"]:
        for cxx in _objs((c["x"] + t * 8) % W, 0, W, W, pad=0):
            r = c["r"] * 0.07 * H
            _ell(ctx, cxx, c["y"] * H, r * 2.2, r * 0.7, cl, a=0.9)
            _ell(ctx, cxx - r * 0.3, c["y"] * H - r * 0.3, r * 1.3, r * 0.6, cl, a=0.9)
            _ell(ctx, cxx + r, c["y"] * H + r * 0.2, r * 1.2, r * 0.45, _mul(cl, 0.9), a=0.9)


# ---------------------------------------------------------------- lớp far (núi Lam Sơn)
def _far(ctx, W, H, tp, w, off):
    P, ph = w["P"], w["ph"]
    s0 = _shift0(off * PARALLAX["far"] / PARALLAX["far"] * 1.0, P)
    xs = _steps(P, 24)
    for base, amp, col, hz in ((HZ * H + 0.02 * H, 0.14 * H, (0.55, 0.66, 0.66), 0.45),
                               (GY * H - 0.03 * H, 0.09 * H, (0.32, 0.46, 0.40), 0.20)):
        rgb = _lit(col, tp, haze=hz)
        for k in (0, 1):
            sh = s0 + k * P
            pts = [(x + sh, _ridge(x, P, ph[:3], base, amp)) for x in xs]
            pts += [(xs[-1] + sh, GY * H), (xs[0] + sh, GY * H)]
            _poly(ctx, pts, rgb, lw=1.2)
            # mặt sáng: đường nhạt dọc đỉnh
            top = [(x + sh, _ridge(x, P, ph[:3], base, amp) + 2) for x in xs[::2]]
            _poly(ctx, top[:1] + top[1:] + [(x, y + 6) for x, y in top[::-1]], _mul(rgb, 1.12), a=0.35, ol=False)


# ---------------------------------------------------------------- lớp mid (rừng, đất, suối)
def _tree(ctx, x, yb, s, conifer, H, tp, sdx):
    lsx = tp["sun"][0]
    ox = -math.copysign(1.0, lsx - 0.5)           # hướng bóng (mặt tối)
    th = 0.16 * H * s
    R = 0.07 * H * s
    if conifer:
        th *= 0.8
    shade_c = _lit((0.06, 0.08, 0.05), tp)
    _ell(ctx, x + sdx * (th + R), yb + 3, R * 1.1, R * 0.22, shade_c, a=0.35 * tp["shd"], ol=False)
    _poly(ctx, [(x - 4 * s, yb), (x + 4 * s, yb), (x + 3 * s, yb - th), (x - 3 * s, yb - th)],
          _lit((0.36, 0.25, 0.16), tp), lw=1.2)
    leaf = _lit((0.18, 0.40, 0.22) if not conifer else (0.10, 0.28, 0.18), tp)
    dark = _mul(leaf, 0.7)
    if conifer:
        for i in range(3):
            y = yb - th - i * R * 0.9
            wdt = R * (1.0 - i * 0.22)
            _poly(ctx, [(x, y - R * 1.2), (x + wdt, y), (x - wdt, y)], leaf, lw=1.3)
            _poly(ctx, [(x, y - R * 1.2), (x + wdt, y), (x + wdt * 0.35, y)], dark, ol=False)
    else:
        cy = yb - th - R * 0.6
        _ell(ctx, x, cy, R, R * 0.85, leaf)
        _ell(ctx, x + ox * R * -0.3 + R * 0.25, cy + R * 0.25, R * 0.7, R * 0.6, dark, ol=False)
        _ell(ctx, x - ox * R * 0.25 - R * 0.1, cy - R * 0.3, R * 0.45, R * 0.3, _mix(leaf, (1, 1, 0.8), 0.25), ol=False)


def _mid(ctx, W, H, t, tp, w, off):
    P, ph = w["P"], w["ph"]
    gcol = _lit((0.42, 0.56, 0.30), tp)
    gg = cairo.LinearGradient(0, GY * H, 0, H)
    gg.add_color_stop_rgb(0, *gcol)
    gg.add_color_stop_rgb(1, *_mul(gcol, 0.7))
    ctx.set_source(gg)
    ctx.rectangle(0, GY * H, W, H - GY * H)
    ctx.fill()
    sdx = (0.5 - tp["sun"][0]) * 2 * tp["shl"]
    p_mid = PARALLAX["mid"]
    o = off * p_mid / PARALLAX["mid"] * PARALLAX["mid"]
    for tr in w["trees"]:
        for c in _objs(tr["x"], o, P, W, pad=H * 0.3):
            _tree(ctx, c, tr["d"] * H, tr["s"], tr["k"], H, tp, sdx)
    # suối: hai bản sao tuần hoàn
    s0 = _shift0(o, P)
    xs = _steps(P, 16)
    water = _lit((0.34, 0.56, 0.62), tp, haze=0.1)
    refl = _lit(tp["bot"], tp, haze=0.0)
    for k in (0, 1):
        sh = s0 + k * P
        top = [(x + sh, _stream_top(x, P, ph, H)) for x in xs]
        bot = [(x + sh, _stream_bot(x, P, ph, H)) for x in xs]
        _poly(ctx, top + bot[::-1], water, lw=1.8)
        band = [(x, y + 0.008 * H) for x, y in top]
        _poly(ctx, top + band[::-1], refl, a=0.35, ol=False)
    # gợn nước chảy theo thời gian
    for r in w["ripples"]:
        for c in _objs(r["x"] - t * 35, o, P, W, pad=40):
            y = _stream_top(r["x"], P, ph, H) + (0.01 + 0.035 * r["yo"]) * H
            _seg(ctx, (c, y), (c + r["ln"], y), 2, (0.92, 0.97, 0.98), a=0.6, ol=False)
    # sỏi hai bờ
    for st in w["stones"]:
        for c in _objs(st["x"], o, P, W, pad=40):
            yb = STREAM_Y * H + (-0.01 * H if st["bank"] else 0.07 * H) + st["v"] * 0.006 * H
            _ell(ctx, c, yb, st["r"] * H * 1.3, st["r"] * H * 0.8, _lit((0.50, 0.46, 0.40), tp))


# ---------------------------------------------------------------- lớp near (thân cây, tre, bụi)
def _near_trunk(ctx, c, H, tp, s, sdx):
    base = H * 1.02
    top = H * 0.12
    wb, wt = 0.055 * H * s, 0.035 * H * s
    bark = _lit((0.36, 0.24, 0.15), tp)
    shade = _mul(bark, 0.62)
    lsx = tp["sun"][0]
    ox = -math.copysign(1.0, lsx - 0.5)
    h = base - top
    _ell(ctx, c + sdx * h * 0.5, H * 0.985, wb * 4, H * 0.012, _lit((0.05, 0.08, 0.04), tp),
         a=0.4 * tp["shd"], ol=False)
    _poly(ctx, [(c - wb, base), (c + wb, base), (c + wt, top), (c - wt, top)], bark, lw=2.2)
    sx0 = c + (wb * 0.25 if ox > 0 else -wb * 0.75)
    _poly(ctx, [(sx0, base), (sx0 + wb * 0.75, base), (sx0 + wt * 0.75, top), (sx0 + wt * 0.1, top)], shade, ol=False)
    for i in range(3):
        yy = base - h * (0.2 + 0.25 * i)
        _seg(ctx, (c - wb * 0.3, yy), (c - wb * 0.1, yy - 0.04 * H), 1.2, _mul(bark, 0.5), ol=False)
    R = 0.11 * H * s
    cy = top + R * 0.2
    leaf = _lit((0.20, 0.44, 0.22), tp)
    dark = _mul(leaf, 0.66)
    offs = [(-1.0, -0.2), (0.2, -0.6), (1.0, -0.1), (-0.4, 0.5), (0.6, 0.4), (0.0, 0.0)]
    for dx, dy in offs:
        _ell(ctx, c + dx * R * 0.8, cy + dy * R * 0.5, R * 0.6, R * 0.45, leaf)
    for dx, dy in offs[1:5]:
        _ell(ctx, c + dx * R * 0.8 + ox * R * 0.22, cy + dy * R * 0.5 + R * 0.12, R * 0.4, R * 0.28, dark, ol=False)


def _near_bamboo(ctx, c, H, tp, s):
    cols = [_lit((0.40, 0.56, 0.26), tp), _lit((0.32, 0.48, 0.22), tp)]
    for i in range(4):
        x = c + (i - 1.5) * 0.02 * H * s
        hgt = H * (0.55 + 0.12 * ((i * 7) % 3)) * s
        top = H * 1.02 - hgt
        _seg(ctx, (x, H * 1.02), (x + 0.01 * H, top), 0.016 * H * s + 2, cols[i % 2])
        for j in range(3):
            yy = H * 1.02 - hgt * (0.3 + 0.25 * j)
            _seg(ctx, (x - 3, yy), (x + 3, yy), 1.2, _mul(cols[0], 0.6), ol=False)
        _poly(ctx, [(x, top), (x + 0.07 * H, top - 0.02 * H), (x + 0.01 * H, top + 0.04 * H)],
              _mul(cols[0], 1.1), lw=1.1)


def _near_bush(ctx, c, H, tp, s):
    g = _lit((0.22, 0.46, 0.22), tp)
    R = 0.07 * H * s
    _ell(ctx, c, H * 0.97, R * 1.3, R * 0.6, g)
    _ell(ctx, c + R * 0.35, H * 0.99, R * 0.8, R * 0.35, _mul(g, 0.65), ol=False)
    _ell(ctx, c - R * 0.3, H * 0.94, R * 0.5, R * 0.25, _mix(g, (1, 1, 0.8), 0.2), ol=False)


def _near(ctx, W, H, tp, w, off):
    P = w["P"]
    sdx = (0.5 - tp["sun"][0]) * 2 * tp["shl"]
    lo, hi = CLEAR[0] * W, CLEAR[1] * W
    o = off * PARALLAX["near"]
    for tr in w["trunks"]:
        for c in _objs(tr["x"], o, P, W, pad=120):
            if lo < c < hi:
                continue             # để trống giữa cho nhân vật
            if tr["bam"]:
                _near_bamboo(ctx, c, H, tp, tr["s"])
            else:
                _near_trunk(ctx, c, H, tp, tr["s"], sdx)
    for b in w["bushes"]:
        for c in _objs(b["x"], o, P, W, pad=120):
            if lo < c < hi and False:
                continue
            _near_bush(ctx, c, H, tp, b["s"])
    gcol = _lit((0.30, 0.46, 0.22), tp)
    for g in w["tufts"]:
        for c in _objs(g["x"], o, P, W, pad=20):
            if lo < c < hi and False:
                continue
            hh = g["h"] * H
            _poly(ctx, [(c - 6, H), (c, H - hh), (c + 6, H)], gcol, lw=1.2)
            _poly(ctx, [(c + 2, H), (c + 6, H - hh * 0.7), (c + 9, H)], _mul(gcol, 1.15), ol=False)


# ---------------------------------------------------------------- API
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh; cam_x (m) -> lệch px = cam_x*PX_PER_M*hệ số lớp."""
    tp = TOD.get(tod, TOD["morning"])
    w = _world(int(W))
    layers = META["layers"] if layer == "all" else [layer]
    ctx.save()
    ctx.rectangle(0, 0, W, H)
    ctx.clip()
    for L in layers:
        if L == "sky":
            _sky(ctx, W, H, t, tp, w)
        elif L == "far":
            _far(ctx, W, H, tp, w, cam_x * PX_PER_M * PARALLAX["far"])
        elif L == "mid":
            _mid(ctx, W, H, t, tp, w, cam_x * PX_PER_M * PARALLAX["mid"])
        elif L == "near":
            _near(ctx, W, H, tp, w, cam_x * PX_PER_M * PARALLAX["near"])
    ctx.restore()
