# -*- coding: utf-8 -*-
"""Bối cảnh BC54 'Rừng Lam Sơn' – cắt giấy 2D bằng cairo.
Ba lớp thị sai (far 5%, mid 25%, near 100% của cam_x), suối chảy ở lớp mid.
Chỉ dùng math, random.Random(seed) và cairo. Không đọc file, không mạng."""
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

META = {"id": "BC54", "ten": "Rừng Lam Sơn", "layers": ["sky", "far", "mid", "near"]}

TAU = math.tau
OUTLINE = (0.10, 0.07, 0.05)
SEED = 54
PX_PER_M = 30.0
PARALLAX = {"far": 0.05, "mid": 0.25, "near": 1.0}
CLEAR = (0.2, 0.8)
HZ, GY, STREAM_Y = 0.50, 0.64, 0.80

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


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _mul(c, f):
    return tuple(min(1.0, max(0.0, v * f)) for v in c)


def _lit(c, tp, haze=0.0):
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
    m = ctx.get_matrix()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.5), max(ry, 0.5))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.set_matrix(m)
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
    if W in _CACHE:
        return _CACHE[W]
    P = float(max(2 * W, 400))
    rng = random.Random(SEED * 1000 + W)
    w = dict(P=P, ph=[rng.uniform(0, TAU) for _ in range(8)])
    w["trees"] = sorted(
        [dict(x=rng.uniform(0, P), d=rng.uniform(0.67, 0.76), s=rng.uniform(0.8, 1.2), k=rng.random() < 0.35)
         for _ in range(max(12, int(P / 120)))], key=lambda o: o["d"])
    w["stones"] = [dict(x=rng.uniform(0, P), bank=rng.random() < 0.5, r=rng.uniform(0.012, 0.022),
                        v=rng.uniform(-1, 1)) for _ in range(int(P / 100))]
    w["ripples"] = [dict(x=rng.uniform(0, P), yo=rng.random(), ln=rng.uniform(10, 30))
                    for _ in range(int(P / 80))]
    w["trunks"] = [dict(x=rng.uniform(0, P), s=rng.uniform(0.85, 1.25), bam=rng.random() < 0.35)
                   for _ in range(int(P / 170))]
    w["bushes"] = [dict(x=rng.uniform(0, P), s=rng.uniform(0.7, 1.3)) for _ in range(int(P / 120))]
    w["tufts"] = [dict(x=rng.uniform(0, P), h=rng.uniform(0.02, 0.045)) for _ in range(int(P / 80))]
    w["logs"] = [dict(x=rng.uniform(0, P), s=rng.uniform(0.8, 1.2), flip=rng.random() < 0.5)
                 for _ in range(int(P / 330))]
    w["posts"] = [dict(x=rng.uniform(0, P), s=rng.uniform(0.9, 1.1)) for _ in range(int(P / 420))]
    w["steps"] = [dict(x=rng.uniform(0, P), r=rng.uniform(0.018, 0.026), v=rng.uniform(-0.4, 0.4))
                  for _ in range(int(P / 500))]
    w["clouds"] = [dict(x=rng.uniform(0, W), y=rng.uniform(0.08, 0.30), r=rng.uniform(0.6, 1.2))
                   for _ in range(6)]
    w["stars"] = [dict(x=rng.uniform(0, W), y=rng.uniform(0, 0.4), r=rng.uniform(0.8, 1.6),
                       p=rng.uniform(0, TAU)) for _ in range(30)]
    _CACHE[W] = w
    return w


def _objs(x, off, P, W, pad=80):
    sx = (x - off) % P
    return [c for c in (sx, sx - P) if -pad < c < W + pad]


def _copies(off, P, W):
    s0 = -(off % P)
    return [s0 + k * P for k in (0, 1) if s0 + k * P < W and s0 + (k + 1) * P > 0]


def _ridge(x, P, ph, base, amp):
    u = TAU * x / P
    return base - amp * (0.55 * abs(math.sin(3 * u + ph[0])) + 0.30 * abs(math.sin(5 * u + ph[1]))
                         + 0.15 * abs(math.sin(11 * u + ph[2])))


def _stream_top(x, P, ph, H):
    return STREAM_Y * H + 0.012 * H * math.sin(TAU * x / P * 2 + ph[3])


def _stream_bot(x, P, ph, H):
    u = TAU * x / P
    return _stream_top(x, P, ph, H) + 0.045 * H * (1 + 0.25 * math.sin(3 * u + ph[4]))


def _steps(P, step):
    return [i * step for i in range(int(P / step) + 1)]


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
    if tp["shl"] > 0.3:
        tx = W * 0.5 + (W * 0.5 - cx) * 0.4
        for k in range(-2, 3):
            bx = tx + k * 0.11 * W
            _poly(ctx, [(cx, cy), (bx - 0.04 * W, H), (bx + 0.04 * W, H)], tp["scol"], a=0.06, ol=False)
    _ell(ctx, cx, cy, 0.035 * H, 0.035 * H, tp["scol"], ol=False)
    _ell(ctx, cx, cy, 0.022 * H, 0.022 * H, _mix(tp["scol"], (1, 1, 1), 0.5), ol=False)
    # mây nhận màu ấm của mặt trời, mặt dưới tối hơn
    cl = _mix(_mul((0.98, 0.97, 0.94), 0.6 + 0.4 * tp["amb"]), tp["scol"], 0.3 if tp["shl"] > 0.8 else 0.05)
    cl = _mix(cl, (0.25, 0.32, 0.50), tp["night"] * 0.4)
    for c in w["clouds"]:
        for cxx in _objs((c["x"] + t * 8) % W, 0, W, W, pad=0):
            r = c["r"] * 0.07 * H
            _cumulus(ctx, cxx + r * 0.2, c["y"] * H + r * 0.8, r * 4.2, _mix(cl, tp["scol"], 0.15),
                     _mul(cl, 0.82), a=0.94, outline=OUTLINE, lw=1.0)


def _far(ctx, W, H, tp, w, off):
    P, ph = w["P"], w["ph"]
    xs = _steps(P, 48)
    for base, amp, col, hz in ((HZ * H + 0.02 * H, 0.14 * H, (0.55, 0.66, 0.66), 0.45),
                               (GY * H - 0.03 * H, 0.09 * H, (0.32, 0.46, 0.40), 0.20)):
        rgb = _lit(col, tp, haze=hz)
        hi = _mix(_mul(rgb, 1.15), tp["scol"], 0.15)
        for sh in _copies(off, P, W):
            ridge = [(x + sh, _ridge(x, P, ph[:3], base, amp)) for x in xs]
            _poly(ctx, ridge + [(xs[-1] + sh, GY * H), (xs[0] + sh, GY * H)], rgb, lw=1.2)
            band = [(x, y + 7) for x, y in ridge]
            _poly(ctx, ridge + band[::-1], hi, a=0.4, ol=False)


def _tree(ctx, x, yb, s, conifer, H, tp, cols, sdx, ox):
    th = 0.16 * H * s * (0.8 if conifer else 1.0)
    R = 0.07 * H * s
    leaf, dark, light, shade_c, bark = cols
    _ell(ctx, x + sdx * (th + R) * 0.9, yb + 2, R * 1.4, R * 0.24, shade_c, a=0.5 * tp["shd"] + 0.12, ol=False)
    _poly(ctx, [(x - 4 * s, yb), (x + 4 * s, yb), (x + 3 * s, yb - th), (x - 3 * s, yb - th)], bark, lw=1.2)
    if conifer:
        for i in range(3):
            y = yb - th - i * R * 0.9
            wdt = R * (1.0 - i * 0.22)
            _poly(ctx, [(x, y - R * 1.2), (x + wdt, y), (x - wdt, y)], leaf, lw=1.3)
            _poly(ctx, [(x, y - R * 1.2), (x + wdt, y), (x + wdt * 0.35, y)], dark, ol=False)
    else:
        cy = yb - th - R * 0.6
        _ell(ctx, x, cy, R, R * 0.85, leaf)
        _ell(ctx, x - ox * R * 0.3 + R * 0.25, cy + R * 0.25, R * 0.7, R * 0.6, dark, ol=False)
        _ell(ctx, x - ox * R * 0.25 - R * 0.1, cy - R * 0.3, R * 0.45, R * 0.3, light, ol=False)


def _mid(ctx, W, H, t, tp, w, off):
    P, ph = w["P"], w["ph"]
    gcol = _lit((0.42, 0.56, 0.30), tp)
    gg = cairo.LinearGradient(0, GY * H, 0, H)
    gg.add_color_stop_rgb(0, *_mix(gcol, tp["haze"], 0.15))
    gg.add_color_stop_rgb(1, *_mul(gcol, 0.7))
    ctx.set_source(gg)
    ctx.rectangle(0, GY * H, W, H - GY * H)
    ctx.fill()
    sdx = (0.5 - tp["sun"][0]) * 2 * tp["shl"]
    ox = -math.copysign(1.0, tp["sun"][0] - 0.5)
    leaf_c = _lit((0.18, 0.40, 0.22), tp)
    con_c = _lit((0.10, 0.28, 0.18), tp)
    bark = _lit((0.36, 0.25, 0.16), tp)
    shade_c = _lit((0.06, 0.08, 0.05), tp)
    light = _mix(leaf_c, (1, 1, 0.8), 0.25)
    cols_leaf = (leaf_c, _mul(leaf_c, 0.7), light, shade_c, bark)
    cols_con = (con_c, _mul(con_c, 0.7), light, shade_c, bark)
    for tr in w["trees"]:
        cols = cols_con if tr["k"] else cols_leaf
        for c in _objs(tr["x"], off, P, W, pad=H * 0.3):
            _tree(ctx, c, tr["d"] * H, tr["s"], tr["k"], H, tp, cols, sdx, ox)
    xs = _steps(P, 32)
    water = _lit((0.34, 0.56, 0.62), tp, haze=0.1)
    refl = _lit(tp["bot"], tp)
    bank = _lit((0.42, 0.34, 0.22), tp)
    for sh in _copies(off, P, W):
        top = [(x + sh, _stream_top(x, P, ph, H)) for x in xs]
        bot = [(x + sh, _stream_bot(x, P, ph, H)) for x in xs]
        _poly(ctx, [(x, y - 0.006 * H) for x, y in top] + [(x, y + 0.01 * H) for x, y in bot[::-1]], bank, lw=1.4)
        _poly(ctx, top + bot[::-1], water, lw=1.8)
        band = [(x, y + 0.008 * H) for x, y in top]
        _poly(ctx, top + band[::-1], refl, a=0.4, ol=False)
    for r in w["ripples"]:
        for c in _objs(r["x"] - t * 35, off, P, W, pad=40):
            y = _stream_top(r["x"], P, ph, H) + (0.01 + 0.035 * r["yo"]) * H
            _seg(ctx, (c, y), (c + r["ln"], y), 2, (0.92, 0.97, 0.98), a=0.6, ol=False)
    stone_c = _lit((0.50, 0.46, 0.40), tp)
    for st in w["stones"]:
        for c in _objs(st["x"], off, P, W, pad=40):
            yb = STREAM_Y * H + (-0.01 * H if st["bank"] else 0.07 * H) + st["v"] * 0.006 * H
            _ell(ctx, c, yb, st["r"] * H * 1.3, st["r"] * H * 0.8, stone_c)
    for st in w["steps"]:
        for c in _objs(st["x"], off, P, W, pad=40):
            yy = _stream_top(st["x"], P, ph, H) + 0.02 * H
            _ell(ctx, c, yy, st["r"] * H * 1.6, st["r"] * H * 0.9, _mix(stone_c, (0.7, 0.7, 0.66), 0.3))
    wood = _lit((0.45, 0.30, 0.18), tp)
    cut = _mix(wood, (0.9, 0.8, 0.6), 0.4)
    for lg in w["logs"]:
        for c in _objs(lg["x"], off, P, W, pad=120):
            y = 0.76 * H
            L = 0.18 * H * lg["s"]
            _ell(ctx, c + sdx * 12, y + 0.026 * H, L * 0.6, 0.012 * H, shade_c, a=0.4 * tp["shd"] + 0.1, ol=False)
            _seg(ctx, (c - L / 2, y), (c + L / 2, y), 0.05 * H * lg["s"], wood)
            _seg(ctx, (c - L / 2, y + 0.014 * H), (c + L / 2, y + 0.014 * H), 0.02 * H, _mul(wood, 0.7), ol=False)
            _ell(ctx, c + (L / 2 if lg["flip"] else -L / 2), y, 0.025 * H, 0.025 * H, cut, lw=1.2)
    for ps in w["posts"]:
        for c in _objs(ps["x"], off, P, W, pad=60):
            y = 0.74 * H
            h = 0.10 * H * ps["s"]
            _ell(ctx, c + sdx * h * 0.5, y + 1, h * 0.5, 3, shade_c, a=0.4 * tp["shd"] + 0.1, ol=False)
            _poly(ctx, [(c - 3, y), (c + 3, y), (c + 3, y - h), (c - 3, y - h)], wood, lw=1.2)
            _poly(ctx, [(c - 8, y - h + 4), (c + 8, y - h + 4), (c + 8, y - h + 9), (c - 8, y - h + 9)], wood, lw=1.2)


def _near_trunk(ctx, c, H, tp, s, sdx, ox):
    base = H * 1.02
    top = H * 0.12
    wb, wt = 0.055 * H * s, 0.035 * H * s
    bark = _lit((0.36, 0.24, 0.15), tp)
    shade = _mul(bark, 0.62)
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
    _ell(ctx, c - R * 0.5, H * 0.92, R * 0.25, R * 0.15, _mix(g, (1, 1, 0.8), 0.45), ol=False)


def _near(ctx, W, H, tp, w, off):
    P = w["P"]
    sdx = (0.5 - tp["sun"][0]) * 2 * tp["shl"]
    ox = -math.copysign(1.0, tp["sun"][0] - 0.5)
    lo, hi = CLEAR[0] * W, CLEAR[1] * W
    for tr in w["trunks"]:
        for c in _objs(tr["x"], off, P, W, pad=120):
            if lo < c < hi:
                continue
            if tr["bam"]:
                _near_bamboo(ctx, c, H, tp, tr["s"])
            else:
                _near_trunk(ctx, c, H, tp, tr["s"], sdx, ox)
    for b in w["bushes"]:
        for c in _objs(b["x"], off, P, W, pad=120):
            _near_bush(ctx, c, H, tp, b["s"])
    gcol = _lit((0.30, 0.46, 0.22), tp)
    for g in w["tufts"]:
        for c in _objs(g["x"], off, P, W, pad=20):
            hh = g["h"] * H
            _poly(ctx, [(c - 6, H), (c, H - hh), (c + 6, H)], gcol, lw=1.2)
            _poly(ctx, [(c + 2, H), (c + 6, H - hh * 0.7), (c + 9, H)], _mul(gcol, 1.15), ol=False)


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
