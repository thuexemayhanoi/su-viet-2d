# -*- coding: utf-8 -*-
"""BC67 - Sông Mỹ Tho – Rạch Gầm, Xoài Mút (P47, sáng sớm).
Bối cảnh sông cắt giấy có chiều sâu: trời, xa, giữa, gần. Chỉ dùng math, random.Random(seed) và cairo."""
import math
import random

import cairo

META = {"id": "BC67", "ten": "Sông Mỹ Tho – Rạch Gầm, Xoài Mút", "layers": ["sky", "far", "mid", "near"],
        "loai": "Sông", "preset": "river", "phim": "P47", "gio_thoi_tiet": "Sáng sớm",
        "parallax": "sông rộng, cù lao, dừa nước", "ghi_chu": None}

TAU = math.tau
OUTLINE = (0.10, 0.07, 0.05)
PX_PER_M = 1.0 / 300.0
PARALLAX = {"far": 0.05, "mid": 0.25, "near": 1.0}
PERIOD_U = 3.0

TOD = {
    "dawn":    dict(top=(0.30, 0.36, 0.58), bot=(0.98, 0.70, 0.50), sun=(0.14, 0.36), scol=(1.0, 0.62, 0.35),
                    light=(1.0, 0.72, 0.55), amb=0.50, slen=1.6, moon=False, sh=0.36),
    "morning": dict(top=(0.42, 0.64, 0.86), bot=(0.93, 0.92, 0.80), sun=(0.18, 0.30), scol=(1.0, 0.93, 0.72),
                    light=(1.0, 0.92, 0.78), amb=0.62, slen=0.9, moon=False, sh=0.38),
    "noon":    dict(top=(0.36, 0.62, 0.90), bot=(0.86, 0.94, 0.96), sun=(0.50, 0.12), scol=(1.0, 0.98, 0.90),
                    light=(1.0, 1.0, 0.96), amb=0.70, slen=0.35, moon=False, sh=0.30),
    "dusk":    dict(top=(0.26, 0.22, 0.42), bot=(0.95, 0.48, 0.30), sun=(0.82, 0.38), scol=(1.0, 0.55, 0.25),
                    light=(1.0, 0.60, 0.35), amb=0.45, slen=1.5, moon=False, sh=0.34),
    "night":   dict(top=(0.04, 0.06, 0.16), bot=(0.14, 0.18, 0.30), sun=(0.78, 0.20), scol=(0.85, 0.90, 1.0),
                    light=(0.50, 0.58, 0.80), amb=0.30, slen=0.6, moon=True, sh=0.15),
}

_cache = {}


def _clamp(v, a=0.0, b=1.0):
    return a if v < a else (b if v > b else v)


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _shade(c, k):
    return tuple(_clamp(v * k) for v in c)


def _hex(h):
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5))


def _lit(c, env):
    a, L = env["tp"]["amb"], env["tp"]["light"]
    return tuple(_clamp(c[i] * (a + (1 - a) * L[i])) for i in range(3))


def _poly(ctx, pts, rgb, lw=1.2, outline=True):
    ctx.new_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgb(*rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        ctx.set_source_rgb(*OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _circ(ctx, x, y, r, rgb, outline=True, lw=1.2, alpha=1.0):
    ctx.new_path()
    ctx.arc(x, y, r, 0, TAU)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], alpha)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        ctx.set_source_rgb(*OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _spots(x, P):
    b = x % P
    return (b, b - P, b + P)


def _ell(ctx, x, y, w, h, rgb, a):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(w, h)
    ctx.new_path()
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.fill()


def _shadow(ctx, x, y, h, env, wid=None):
    """Bóng đổ dẹt trên mặt nước/đất, lệch theo hướng nắng."""
    a = env["tp"]["sh"]
    dxs = env["sdir"] * env["slen"] * h * 0.35
    w = wid if wid is not None else max(8.0, h * 0.35)
    _ell(ctx, x + dxs, y, w, max(2.0, h * 0.05), (0.05, 0.04, 0.03), a)


def _canopy(ctx, x, y, r, base, env):
    _circ(ctx, x, y, r, _lit(_shade(base, 0.68), env))
    _circ(ctx, x - env["sdir"] * r * 0.22, y - r * 0.12, r * 0.86, _lit(base, env), outline=False)
    _circ(ctx, x - env["sdir"] * r * 0.5, y - r * 0.45, r * 0.30, _lit(_shade(base, 1.3), env), outline=False, alpha=0.55)


def _frond(ctx, top, a, L, rgb, env):
    dx, dy = math.cos(a), math.sin(a)
    tip = (top[0] + dx * L, top[1] + dy * L + 0.45 * L)
    c1 = (top[0] + dx * L * 0.45, top[1] + dy * L * 0.55 - 0.10 * L)
    c2 = (top[0] + dx * L * 0.85, top[1] + dy * L * 0.85 - 0.02 * L)
    nx, ny = -dy * 0.10 * L, dx * 0.10 * L
    ctx.new_path()
    ctx.move_to(*top)
    ctx.curve_to(c1[0] + nx, c1[1] + ny, c2[0] + nx, c2[1] + ny, *tip)
    ctx.curve_to(c2[0] - nx, c2[1] - ny, c1[0] - nx, c1[1] - ny, *top)
    ctx.close_path()
    ctx.set_source_rgb(*_lit(rgb, env))
    ctx.fill_preserve()
    ctx.set_line_width(1.1)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke()
    ctx.set_line_width(0.8)
    ctx.set_source_rgb(*_lit(_shade(rgb, 0.65), env))
    ctx.move_to(*top)
    ctx.curve_to(c1[0], c1[1], c2[0], c2[1], *tip)
    ctx.stroke()


def _palm(ctx, x, y, h, lean, env, var=0, shadow_w=None):
    _shadow(ctx, x, y, h, env, wid=shadow_w)
    top = (x + lean * h * 0.25, y - h)
    w = max(2.0, h * 0.05)
    ctx.set_line_cap(1)
    ctx.new_path()
    ctx.move_to(x, y)
    ctx.curve_to(x + lean * h * 0.10, y - h * 0.35, top[0] - lean * h * 0.05, top[1] + h * 0.30, *top)
    ctx.set_line_width(w + 2.2)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke_preserve()
    ctx.set_line_width(w)
    ctx.set_source_rgb(*_lit((0.45, 0.31, 0.18), env))
    ctx.stroke_preserve()
    # sườn tối phía đối diện nắng
    ctx.save()
    ctx.translate(-env["sdir"] * w * 0.28, 0)
    ctx.set_line_width(w * 0.35)
    ctx.set_source_rgba(0.12, 0.07, 0.04, 0.45)
    ctx.stroke()
    ctx.restore()
    for i in range(1, 5):
        yy = y - h * i * 0.2
        xx = x + lean * h * 0.25 * (i * 0.2) ** 1.4
        ctx.set_line_width(1.0)
        ctx.set_source_rgba(0.15, 0.09, 0.05, 0.6)
        ctx.move_to(xx - w * 0.5, yy)
        ctx.line_to(xx + w * 0.5, yy + 1)
        ctx.stroke()
    leaf = (0.22, 0.42, 0.22) if var % 2 == 0 else (0.28, 0.46, 0.20)
    for k, deg in enumerate((-170, -120, -70, -15, 35)):
        _frond(ctx, top, math.radians(deg + lean * 10), h * (0.42 + 0.06 * ((k + var) % 2)), leaf, env)
    for dx in (-3, 3):
        _circ(ctx, top[0] + dx, top[1] + 4, max(2.0, h * 0.03), _lit((0.40, 0.50, 0.18), env), lw=0.8)


def _nipa(ctx, x, y, h, n, seed_k, env):
    base = (0.26, 0.44, 0.24)
    for i in range(n):
        a = math.radians(-80 + 160 * (i + 0.5) / n + 10 * math.sin(seed_k + i))
        L = h * (0.7 + 0.3 * abs(math.sin(i * 2.3 + seed_k)))
        sx, sy = math.sin(a), -math.cos(a)
        tip = (x + sx * L, y + sy * L + 0.25 * L * abs(sx))
        mid = (x + sx * L * 0.55, y + sy * L * 0.6)
        nx, ny = -sy, sx
        wd = 0.05 * h
        _poly(ctx, [(x - wd, y), (mid[0] + nx * wd * 2, mid[1] + ny * wd * 2), tip,
                    (mid[0] - nx * wd * 2, mid[1] - ny * wd * 2), (x + wd, y)],
              _lit(_shade(base, 0.85 if i % 2 else 1.0), env), lw=1.0)


def _person(ctx, x, y, s, env, rgb):
    _poly(ctx, [(x - 6 * s, y - 14 * s), (x + 6 * s, y - 14 * s), (x + 5 * s, y - 2 * s), (x - 5 * s, y - 2 * s)],
          _lit(rgb, env), lw=0.9)
    _circ(ctx, x, y - 19 * s, 4.5 * s, _lit((0.78, 0.55, 0.36), env), lw=0.9)
    _poly(ctx, [(x - 9 * s, y - 22 * s), (x + 9 * s, y - 22 * s), (x, y - 28 * s)], _lit((0.85, 0.70, 0.40), env), lw=0.9)


def _sampan(ctx, x, y, s, env):
    wood = _lit((0.42, 0.28, 0.16), env)
    _shadow(ctx, x, y + 4 * s, 60 * s, env, wid=70 * s)
    _ell(ctx, x, y + 8 * s, 52 * s, 3 * s, (0.05, 0.1, 0.1), 0.25)
    _poly(ctx, [(x - 60 * s, y - 14 * s), (x + 60 * s, y - 14 * s), (x + 46 * s, y + 4 * s), (x - 46 * s, y + 4 * s)], wood)
    _poly(ctx, [(x - 30 * s, y - 14 * s), (x + 30 * s, y - 14 * s), (x + 22 * s, y - 20 * s), (x - 22 * s, y - 20 * s)],
          _lit((0.90, 0.80, 0.50), env), lw=1.0)
    for k in range(3):
        _poly(ctx, [(x + (20 + k * 9) * s, y - 14 * s), (x + (26 + k * 9) * s, y - 14 * s),
                    (x + (26 + k * 9) * s, y - 24 * s), (x + (20 + k * 9) * s, y - 24 * s)],
              _lit((0.62, 0.45, 0.22), env), lw=0.8)
    _person(ctx, x - 36 * s, y - 14 * s, s, env, (0.25, 0.42, 0.55))
    ctx.set_line_width(max(2.0, 3.0 * s))
    ctx.set_source_rgb(*_lit((0.55, 0.38, 0.20), env))
    ctx.move_to(x - 40 * s, y - 14 * s)
    ctx.line_to(x - 96 * s, y + 26 * s)
    ctx.stroke()


def _hut(ctx, x, y, s, env):
    stilt = _lit((0.36, 0.24, 0.14), env)
    _shadow(ctx, x, y + 6 * s, 90 * s, env, wid=60 * s)
    for dx in (-30, -10, 14, 32):
        ctx.set_line_width(max(1.5, 3 * s)); ctx.set_source_rgb(*stilt)
        ctx.move_to(x + dx * s, y + 10 * s); ctx.line_to(x + dx * s, y - 26 * s); ctx.stroke()
    _poly(ctx, [(x - 44 * s, y - 26 * s), (x + 44 * s, y - 26 * s), (x + 44 * s, y - 2 * s), (x - 44 * s, y - 2 * s)],
          _lit((0.45, 0.32, 0.20), env), lw=1.2)
    _poly(ctx, [(x - 40 * s, y - 26 * s), (x + 40 * s, y - 26 * s), (x + 40 * s, y - 56 * s), (x - 40 * s, y - 56 * s)],
          _lit((0.55, 0.40, 0.24), env), lw=1.2)
    _poly(ctx, [(x - 52 * s, y - 54 * s), (x + 52 * s, y - 54 * s), (x, y - 92 * s)], _lit((0.66, 0.54, 0.28), env), lw=1.4)
    _poly(ctx, [(x, y - 90 * s), (x + 52 * s, y - 54 * s), (x + 2 * s, y - 54 * s)], _lit((0.80, 0.68, 0.36), env), outline=False)
    _poly(ctx, [(x - 9 * s, y - 26 * s), (x + 9 * s, y - 26 * s), (x + 9 * s, y - 40 * s), (x - 9 * s, y - 40 * s)],
          _lit((0.20, 0.13, 0.08), env), lw=1.0)


def _dang(ctx, x, y, s, env):
    stake = _lit((0.55, 0.42, 0.22), env)
    net = _lit((0.86, 0.84, 0.74), env)
    tops = []
    for i in range(7):
        xx = x + i * 14 * s
        yt = y - (50 - 4 * abs(i - 3)) * s
        ctx.set_line_width(max(1.6, 2.5 * s)); ctx.set_source_rgb(*stake)
        ctx.move_to(xx, y + 4 * s); ctx.line_to(xx, yt); ctx.stroke()
        tops.append((xx, yt))
    ctx.set_line_width(max(1.0, 1.4 * s)); ctx.set_source_rgba(net[0], net[1], net[2], 0.9)
    for k in range(3):
        ctx.move_to(tops[0][0], tops[0][1] + k * 10 * s); ctx.line_to(tops[6][0], tops[6][1] + k * 10 * s)
        ctx.stroke()
    for i in range(0, 7, 3):
        _circ(ctx, tops[i][0], y + 2 * s, 3.2 * s, _lit((0.92, 0.86, 0.45), env), lw=0.8)


def _layout():
    if _cache:
        return _cache["L"]
    r = random.Random(67)
    L = {
        "far_trees": [(r.uniform(0, PERIOD_U), r.uniform(0.025, 0.045)) for _ in range(10)],
        "far_isl": [(r.uniform(0, PERIOD_U), r.uniform(0.25, 0.40), r.uniform(0.04, 0.07)) for _ in range(4)],
        "isl": [(0.55, 0.95, 0.22), (1.50, 0.60, 0.14), (2.30, 1.10, 0.26)],
        "palms": [],
        "ripples": [(r.uniform(0, PERIOD_U), r.uniform(0.05, 0.95), r.uniform(0.02, 0.07)) for _ in range(10)],
        "glitter": [(r.uniform(-0.06, 0.06), r.uniform(0.0, 1.0), r.uniform(0.01, 0.03)) for _ in range(8)],
        "mid_nipa": [(r.uniform(0, PERIOD_U), r.uniform(0.10, 0.16), r.randint(4, 6)) for _ in range(5)],
        # rev 2 (22/12, báo cáo P47 máy 5): dứa nước/cau tiền cảnh cao 0,30–0,44 H, máy cận 1,6–2,5 lần phóng thành
        # một bụi lá che giữa mọi khung (18/18 khung P47-S11) → thấp còn ~0,6 lần, mép bờ vẫn có cây
        "near_nipa": [(0.05, 0.17, 6), (1.2, 0.21, 5), (2.1, 0.18, 7), (2.7, 0.22, 5)],
        "near_palm": [(0.12, 0.25, 0.2), (1.05, 0.21, -0.25), (2.0, 0.27, 0.15)],
        "clouds": [(r.uniform(0, PERIOD_U), r.uniform(0.08, 0.26), r.uniform(0.05, 0.09)) for _ in range(6)],
        "stars": [(r.uniform(0, PERIOD_U), r.uniform(0.02, 0.40), r.uniform(0.6, 1.6)) for _ in range(24)],
        "props": [(0.62, "sampan", 0.70, 1.3), (2.05, "dang", 0.78, 1.4), (1.55, "sampan", 0.86, 1.1),
                  (2.70, "dang", 0.88, 1.2)],
    }
    for k in range(len(L["isl"])):
        for _ in range(3):
            L["palms"].append((k, r.uniform(-0.35, 0.35), r.uniform(0.14, 0.22), r.uniform(-0.4, 0.4)))
    _cache["L"] = L
    return L


def _sky(ctx, W, H, env, t, L):
    tp = env["tp"]
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *tp["top"])
    g.add_color_stop_rgb(1, *tp["bot"])
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()
    sx, sy = tp["sun"][0] * W, tp["sun"][1] * H
    if tp["moon"]:
        for u, v, s in L["stars"]:
            for xx in _spots(u * H, PERIOD_U * H):
                if -4 < xx < W + 4:
                    _circ(ctx, xx, v * H, s * 1.2, (1, 1, 0.92), outline=False, alpha=0.55)
        _circ(ctx, sx, sy, 0.035 * H, (0.95, 0.96, 0.98), outline=False)
    else:
        for k in range(4, 0, -1):
            _circ(ctx, sx, sy, 0.04 * H * k * 1.6, tp["scol"], outline=False, alpha=0.09)
        _circ(ctx, sx, sy, 0.05 * H, tp["scol"], outline=False)
    cl = _lit((1.0, 0.99, 0.97), env)
    for u, v, s in L["clouds"]:
        for xx in _spots(u * H + t * 10.0, PERIOD_U * H):
            if -0.3 * W < xx < 1.3 * W:
                y = v * H
                for dx, dy, rr in ((0, 0, 1.0), (0.9, 0.15, 0.75), (-0.9, 0.2, 0.7)):
                    _circ(ctx, xx + dx * s * H, y + dy * s * H, rr * s * H, cl, outline=False, alpha=0.85)
                _ell(ctx, xx, y + 0.5 * s * H, 1.7 * s * H, 0.22 * s * H, _shade(cl, 0.8), 0.35)


def _island_top(cx, ys, w, h, dx):
    r = max(1e-6, w / 2.0)
    return ys - h * math.sqrt(max(0.0, 1.0 - (dx / r) ** 2))


def _far(ctx, W, H, env, off, L):
    yh = 0.50 * H
    P = PERIOD_U * H
    haze = _lit(_mix(_hex("#3E6B66"), env["tp"]["bot"], 0.45), env)
    for u, w, h in L["far_isl"]:
        for xx in _spots(u * H - off, P):
            if xx + w * H < 0 or xx - w * H > W:
                continue
            pts = [(xx - w * H / 2 + i * w * H / 8, _island_top(xx, yh, w * H, h * H, -w * H / 2 + i * w * H / 8))
                   for i in range(9)]
            pts += [(xx + w * H / 2, yh + 0.02 * H), (xx - w * H / 2, yh + 0.02 * H)]
            _poly(ctx, pts, haze, lw=0.8)
    ctx.set_source_rgb(*haze)
    ctx.rectangle(0, yh - 0.01 * H, W, 0.03 * H)
    ctx.fill()
    tree = _lit(_mix(_hex("#2E5A4C"), env["tp"]["bot"], 0.40), env)
    for u, s in L["far_trees"]:
        for xx in _spots(u * H - off, P):
            rad = s * H * 1.3
            if -rad < xx < W + rad:
                _circ(ctx, xx, yh - rad * 0.3, rad, tree, outline=False)


def _mid(ctx, W, H, env, off, L):
    yw0, yw1 = 0.50 * H, 0.92 * H
    P = PERIOD_U * H
    tp = env["tp"]
    g = cairo.LinearGradient(0, yw0, 0, yw1)
    g.add_color_stop_rgb(0, *_lit(_hex("#9CC0C8"), env))
    g.add_color_stop_rgb(1, *_lit(_hex("#2F5D62"), env))
    ctx.set_source(g)
    ctx.rectangle(0, yw0, W, yw1 - yw0)
    ctx.fill()
    g2 = cairo.LinearGradient(0, yw0 - 0.02 * H, 0, yw0 + 0.06 * H)
    g2.add_color_stop_rgba(0, tp["bot"][0], tp["bot"][1], tp["bot"][2], 0.0)
    g2.add_color_stop_rgba(0.3, tp["bot"][0], tp["bot"][1], tp["bot"][2], 0.45)
    g2.add_color_stop_rgba(1, tp["bot"][0], tp["bot"][1], tp["bot"][2], 0.0)
    ctx.set_source(g2)
    ctx.rectangle(0, yw0 - 0.02 * H, W, 0.08 * H)
    ctx.fill()
    if not tp["moon"]:
        sxp = tp["sun"][0] * W
        sc = _lit(tp["scol"], env)
        for dx, v, ln in L["glitter"]:
            y = yw0 + v * (yw1 - yw0) * 0.5 + 0.03 * H
            ctx.set_source_rgba(*sc, 0.8)
            ctx.set_line_width(max(1.0, 0.006 * H))
            ctx.move_to(sxp + dx * W, y)
            ctx.line_to(sxp + dx * W + ln * H, y)
            ctx.stroke()
    for u, v, ln in L["ripples"]:
        y = yw0 + v * (yw1 - yw0)
        for xx in _spots(u * H - off, P):
            if xx < -ln * H or xx > W:
                continue
            ctx.set_line_width(max(1.0, 0.004 * H))
            ctx.set_source_rgba(*_lit((0.80, 0.90, 0.90), env), 0.30)
            ctx.move_to(xx, y)
            ctx.line_to(xx + ln * H, y)
            ctx.stroke()
    ys = 0.56 * H
    for k, (u, w, h) in enumerate(L["isl"]):
        for xx in _spots(u * H - off, P):
            wp, hp = w * H, h * H
            if xx + wp / 2 < -0.05 * W or xx - wp / 2 > 1.05 * W:
                continue
            _ell(ctx, xx - env["sdir"] * wp * 0.05, ys + 0.03 * H, wp * 0.55, 0.018 * H, (0.03, 0.07, 0.07), 0.35)
            pts = [(xx - wp / 2 + i * wp / 8, _island_top(xx, ys, wp, hp, -wp / 2 + i * wp / 8)) for i in range(9)]
            pts += [(xx + wp / 2, ys + 0.015 * H), (xx - wp / 2, ys + 0.015 * H)]
            _poly(ctx, pts, _lit((0.30, 0.46, 0.25), env), lw=1.6)
            # mặt tối phía đối diện nắng + dải bờ ẩm
            sd = env["sdir"]
            side = [p for p in pts[:9] if (p[0] - xx) * sd < 0] if sd != 0 else []
            if len(side) > 1:
                _poly(ctx, side + [(side[-1][0], ys + 0.015 * H), (side[0][0], ys + 0.015 * H)],
                      _lit((0.18, 0.30, 0.17), env), outline=False)
            ctx.set_source_rgba(*_lit((0.35, 0.25, 0.15), env), 0.8)
            ctx.rectangle(xx - wp / 2, ys + 0.008 * H, wp, 0.007 * H)
            ctx.fill()
            for dx_c, cr in ((-0.25, 0.10), (0.0, 0.12), (0.28, 0.09)):
                _canopy(ctx, xx + dx_c * wp, _island_top(xx, ys, wp, hp, dx_c * wp) - cr * H * 0.5, cr * H,
                        (0.24, 0.40, 0.22), env)
            for j, (kk, dfrac, ph, lean) in enumerate(L["palms"]):
                if kk == k:
                    _palm(ctx, xx + dfrac * wp, _island_top(xx, ys, wp, hp, dfrac * wp) + 0.01 * H, ph * H, lean,
                          env, var=j, shadow_w=ph * H * 0.2)
            if k == 0:
                _hut(ctx, xx - 0.05 * wp, _island_top(xx, ys, wp, hp, -0.05 * wp) + 0.06 * H, 1.3, env)
    for u, h, n in L["mid_nipa"]:
        for xx in _spots(u * H - off, P):
            if -0.2 * W < xx < 1.2 * W:
                _nipa(ctx, xx, 0.64 * H, h * H, n, u, env)
    for u, kind, v, s in L["props"]:
        y = yw0 + v * (yw1 - yw0) * 0.5 + 0.2 * H
        for xx in _spots(u * H - off, P):
            if -0.2 * W < xx < 1.2 * W:
                if kind == "sampan":
                    _sampan(ctx, xx, y, s, env)
                else:
                    _dang(ctx, xx, y, s, env)


def _near(ctx, W, H, env, off, L):
    P = PERIOD_U * H
    top = []
    step = max(8, W // 40)
    for i in range(0, W + 1, step):
        y = 0.90 * H + 0.012 * H * math.sin(TAU * (i + off) / (0.9 * H)) \
            + 0.008 * H * math.sin(TAU * (i + off) / (0.37 * H))
        top.append((i, y))
    _poly(ctx, top + [(W, H), (0, H)], _lit(_hex("#6D4C2E"), env), lw=2.0)
    ctx.set_source_rgb(*_lit(_hex("#4E3520"), env))
    ctx.rectangle(0, 0.975 * H, W, 0.025 * H)
    ctx.fill()
    for u, h, n in L["near_nipa"]:
        for xx in _spots(u * H - off, P):
            if -0.2 * W < xx < 1.2 * W:
                _nipa(ctx, xx, 0.93 * H, h * H, n, u, env)
    for u, h, lean in L["near_palm"]:
        for xx in _spots(u * H - off, P):
            if -0.2 * W < xx < 1.2 * W:
                _palm(ctx, xx, 0.93 * H, h * H, lean, env)


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="dawn"):
    """Vẽ bối cảnh BC67 trên khung W x H.
    layer: sky | far | mid | near | all ; cam_x: độ lệch máy (m) -> far 5%, mid 25%, near 100%.
    tod: dawn (mặc định) | morning | noon | dusk | night."""
    tp = TOD.get(tod, TOD["dawn"])
    L = _layout()
    env = {"tp": tp, "sdir": (0.5 - tp["sun"][0]) * 2.0, "slen": tp["slen"]}
    base_off = cam_x * PX_PER_M * H
    names = ["sky", "far", "mid", "near"] if layer == "all" else [layer]
    ctx.save()
    ctx.set_line_join(1)
    for nm in names:
        if nm == "sky":
            _sky(ctx, W, H, env, t, L)
        elif nm == "far":
            _far(ctx, W, H, env, base_off * PARALLAX["far"], L)
        elif nm == "mid":
            _mid(ctx, W, H, env, base_off * PARALLAX["mid"], L)
        elif nm == "near":
            _near(ctx, W, H, env, base_off * PARALLAX["near"], L)
    ctx.restore()
