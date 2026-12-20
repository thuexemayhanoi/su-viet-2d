# -*- coding: utf-8 -*-
"""BC40 – Ải Nội Bàng – Lạng Sơn (preset mountain_pass).

Bối cảnh cắt giấy 2D bằng cairo: 4 lớp thị sai (sky, far, mid, near), mưa,
một nguồn sáng theo giờ. Chỉ dùng math, random (seed cố định) và cairo.
Cổng ải và cờ đỏ viền vàng lấy từ kit K15 (Trần). Không có chữ Latin.
"""
import math
import random
import cairo

META = {"id": "BC40", "ten": "Ải Nội Bàng – Lạng Sơn", "layers": ["sky", "far", "mid", "near"]}
KIT = {"mau_co": (0xB7 / 255, 0x1C / 255, 0x1C / 255), "mau_vien": (0xFF / 255, 0xC1 / 255, 0x07 / 255)}
OUTLINE = (0.10, 0.07, 0.05)
TAU = math.tau
PER = 3000.0
PPM = 6.0
STEP = 16
PAR = {"far": 0.05, "mid": 0.25, "near": 1.0}
_RNG = random.Random(40)

_HARM = [(k, _RNG.uniform(0.5, 1.0) / k ** 0.9, _RNG.uniform(0, TAU)) for k in range(1, 9)]
_HSUM = sum(a for _, a, _ in _HARM)
_CLOUDS = [(_RNG.random(), _RNG.uniform(0.05, 0.22), _RNG.uniform(0.7, 1.4), _RNG.uniform(0.5, 1.0))
           for _ in range(7)]
_TREES_FAR = [_RNG.uniform(-PER / 2, PER / 2) for _ in range(36)]
_TREES_MID = [(_RNG.uniform(-PER / 2, PER / 2), _RNG.uniform(0.6, 1.0)) for _ in range(46)]
_TREES_NEAR = [(_RNG.uniform(-PER / 2, PER / 2), _RNG.uniform(0.8, 1.2)) for _ in range(20)]
_BAMBOO = [(_RNG.uniform(-PER / 2, PER / 2), _RNG.randint(4, 7)) for _ in range(10)]
_ROCKS = [(_RNG.uniform(-PER / 2, PER / 2), _RNG.uniform(0.6, 1.3)) for _ in range(12)]
_TUFTS = [(_RNG.uniform(-PER / 2, PER / 2), _RNG.uniform(0.7, 1.3)) for _ in range(30)]
_DROPS = [(_RNG.random(), _RNG.random(), _RNG.uniform(0.9, 1.4), _RNG.uniform(14, 26)) for _ in range(110)]
_NC = {}

TOD = {
    "dawn":    dict(top=(0.30, 0.36, 0.52), bottom=(0.95, 0.66, 0.48), light=(1.0, 0.82, 0.66),
                    bright=0.92, desat=0.25, shadow=1.6, sun=(0.06, 0.40), glow=(1, 0.7, 0.45), haze=(0.85, 0.62, 0.52)),
    "morning": dict(top=(0.42, 0.56, 0.68), bottom=(0.80, 0.84, 0.84), light=(1.0, 0.97, 0.88),
                    bright=1.0, desat=0.3, shadow=1.0, sun=(0.28, 0.16), glow=(1, 0.97, 0.85), haze=(0.78, 0.82, 0.82)),
    "noon":    dict(top=(0.50, 0.62, 0.72), bottom=(0.86, 0.88, 0.87), light=(1.0, 1.0, 0.96),
                    bright=1.02, desat=0.35, shadow=0.5, sun=(0.5, 0.10), glow=(1, 1, 0.95), haze=(0.84, 0.86, 0.86)),
    "dusk":    dict(top=(0.26, 0.22, 0.40), bottom=(0.92, 0.50, 0.34), light=(1.0, 0.70, 0.46),
                    bright=0.9, desat=0.2, shadow=2.0, sun=(0.90, 0.50), glow=(1, 0.5, 0.25), haze=(0.72, 0.46, 0.40)),
    "night":   dict(top=(0.04, 0.06, 0.13), bottom=(0.14, 0.17, 0.27), light=(0.50, 0.58, 0.85),
                    bright=0.55, desat=0.4, shadow=1.0, sun=(0.75, 0.18), glow=(0.7, 0.8, 1.0), haze=(0.16, 0.19, 0.30)),
}


def _mix(a, b, t):
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))


def _dk(c, f):
    return (c[0] * f, c[1] * f, c[2] * f)


def _palette(tod):
    P = dict(TOD.get(tod, TOD["morning"]))
    grey = (0.45, 0.46, 0.48)
    P["top"] = _mix(P["top"], grey, 0.2)
    P["bottom"] = _mix(P["bottom"], grey, 0.2)
    P["bright"] *= 0.95
    P["desat"] = min(1.0, P["desat"] + 0.12)
    P["night"] = tod == "night"
    return P


def _lit(c, P):
    l = 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
    c2 = _mix(c, (l, l, l), P["desat"])
    return tuple(max(0.0, min(1.0, c2[i] * P["light"][i] * P["bright"])) for i in range(3))


def _col(c, P, haze=0.0):
    return _lit(_mix(c, P["haze"], haze), P)


def _fill(ctx, pts, rgb, outline=False, lw=2.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgb(*rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_source_rgb(*OUTLINE)
        ctx.set_line_width(lw)
        ctx.stroke()
    else:
        ctx.fill()


def _seg(ctx, p, q, w, rgb, a=1.0):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(w)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.move_to(*p)
    ctx.line_to(*q)
    ctx.stroke()


def _disc(ctx, x, y, r, rgb, a=1.0):
    ctx.arc(x, y, r, 0, TAU)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.fill()


def _noise(xw, salt):
    key = (round(xw * 0.5), salt)
    v = _NC.get(key)
    if v is None:
        x = key[0] * 2.0 + salt
        v = sum(a * math.sin(TAU * k * x / PER + p) for k, a, p in _HARM) / _HSUM
        if len(_NC) > 6000:
            _NC.clear()
        _NC[key] = v
    return v


def _peak(xw, salt):
    return 1.0 - min(1.0, abs(_noise(xw, salt)) * 2.2)


def _far_y(xw, W, H):
    return H * 0.46 - H * 0.20 * _peak(xw, 300)


def _mid_y(xw, W, H):
    dip = math.exp(-(xw / (W * 0.13)) ** 2)
    return H * 0.58 - H * 0.26 * _peak(xw, 700) + H * 0.16 * dip


def _near_y(xw, W, H):
    return H * 0.90 + H * 0.015 * _noise(xw, 900)


def _ridge(W, shift, fn, step=STEP):
    pts, x = [], -8.0
    while x <= W + 8:
        pts.append((x, fn(x - W / 2 + shift)))
        x += step
    return pts


def _interp(pts, x, step=STEP):
    if x <= pts[0][0]:
        return pts[0][1]
    if x >= pts[-1][0]:
        return pts[-1][1]
    i = max(0, min(len(pts) - 2, int((x - pts[0][0]) // step)))
    (x0, y0), (x1, y1) = pts[i], pts[i + 1]
    return y0 + (y1 - y0) * ((x - x0) / (x1 - x0) if x1 != x0 else 0.0)


def _sun(W, H, P):
    return W * P["sun"][0], H * P["sun"][1]


def _shade_sign(W, H, P):
    return 1.0 if _sun(W, H, P)[0] < W / 2 else -1.0


def _draw_sky(ctx, W, H, t, cam_x, P):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *P["top"])
    g.add_color_stop_rgb(1, *P["bottom"])
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()
    sx, sy = _sun(W, H, P)
    gr, gg, gb = P["glow"]
    rg = cairo.RadialGradient(sx, sy, 2, sx, sy, W * 0.32)
    rg.add_color_stop_rgba(0, gr, gg, gb, 0.5)
    rg.add_color_stop_rgba(1, gr, gg, gb, 0.0)
    ctx.set_source(rg)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()
    cloud = _col((0.62, 0.64, 0.68), P, 0.0)
    shadow = _dk(cloud, 0.78)
    for fx, fy, sc, spd in _CLOUDS:
        cx = ((fx + t * 0.01 * spd + cam_x * PAR["far"] * 0.002) % 1.0) * (W + 500) - 250
        cy = fy * H
        r = H * 0.07 * sc
        parts = ((-r * 0.9, 0, r * 0.7), (0, -r * 0.2, r * 0.95), (r * 0.9, 0.05 * r, r * 0.7))
        for off, col in ((r * 0.25, shadow), (0, cloud)):
            for dx, dy, rr in parts:
                ctx.new_sub_path()
                ctx.arc(cx + dx, cy + dy + off, rr * (0.92 if off == 0 else 1.0), 0, TAU)
            ctx.set_source_rgb(*col)
            ctx.fill()
    _disc(ctx, sx, sy, H * 0.05, _lit((1.0, 0.95, 0.80), P), 0.35)
    _disc(ctx, sx, sy, H * 0.035, _lit((1.0, 0.97, 0.85), P), 0.95)


def _draw_far(ctx, W, H, t, cam_x, P):
    shift = cam_x * PPM * PAR["far"]
    top = _ridge(W, shift, lambda xw: _far_y(xw, W, H))
    _fill(ctx, top + [(W + 8, H), (-8, H)], _col((0.55, 0.60, 0.66), P, 0.6))
    r2 = _ridge(W, shift + 40, lambda xw: _far_y(xw, W, H) + H * 0.05, step=24)
    _fill(ctx, r2 + [(W + 8, H), (-8, H)], _col((0.48, 0.53, 0.60), P, 0.7))
    col = _col((0.30, 0.38, 0.34), P, 0.65)
    h = H * 0.035
    for xw_t in _TREES_FAR:
        for k in (-1, 0, 1):
            sx = xw_t + k * PER + W / 2 - shift
            if -20 < sx < W + 20:
                b = _interp(top, sx) + H * 0.02
                ctx.move_to(sx - h * 0.3, b); ctx.line_to(sx, b - h); ctx.line_to(sx + h * 0.3, b)
                ctx.close_path()
    ctx.set_source_rgb(*col)
    ctx.fill()


def _pine(ctx, x, base, h, rgb, P, sgn, full=True):
    lit = _col(rgb, P, 0.0)
    dark = _dk(lit, 0.6)
    for i in range(3 if full else 2):
        ya = base - h * (0.42 + 0.27 * i)
        yb = ya + h * 0.36
        hw = h * 0.30 * (1 - 0.22 * i)
        _fill(ctx, [(x - hw, yb), (x, ya), (x + hw, yb), (x, yb - h * 0.04)], lit, outline=full, lw=1.2)
        _fill(ctx, [(x, ya), (x + sgn * hw, yb), (x, yb)], dark)
    _fill(ctx, [(x - h * 0.03, base), (x + h * 0.03, base), (x + h * 0.03, base - h * 0.08),
                (x - h * 0.03, base - h * 0.08)], _dk(lit, 0.4))


def _cast_shadow(ctx, x, y, L, H, sgn, grass):
    _fill(ctx, [(x, y), (x + sgn * L, y + H * 0.006), (x + sgn * L * 0.4, y + H * 0.02), (x - 6, y + H * 0.01)],
          _dk(grass, 0.5))


def _lantern(ctx, x, y, r, P):
    _seg(ctx, (x, y - r * 1.6), (x, y - r * 0.8), 1.2, OUTLINE)
    if P["night"] or P["bright"] < 0.9:
        _disc(ctx, x, y, r * 2.6, (1, 0.7, 0.3), 0.25)
    ctx.save(); ctx.translate(x, y); ctx.scale(1, 1.25)
    _disc(ctx, 0, 0, r, _lit(KIT["mau_co"], P) if not P["night"] else (1, 0.75, 0.35))
    ctx.restore()
    _seg(ctx, (x - r * 0.5, y + r * 1.4), (x + r * 0.5, y + r * 1.4), 1.5, _lit(KIT["mau_vien"], P))


def _gate(ctx, W, H, t, shift, P):
    gx = W / 2 - shift
    gy = _mid_y(0, W, H) + H * 0.02
    gw, gh = W * 0.22, H * 0.32
    sgn = _shade_sign(W, H, P)
    stone = _col((0.66, 0.61, 0.54), P, 0.05)
    stone_d = _dk(stone, 0.70)
    wood = _col((0.46, 0.30, 0.20), P, 0.05)
    tile = _col((0.20, 0.17, 0.17), P, 0.05)
    trim = _lit(KIT["mau_vien"], P)
    flag = _lit(KIT["mau_co"], P)
    sl = gw * 0.55 * P["shadow"]
    _fill(ctx, [(gx - gw * 0.5, gy), (gx + gw * 0.5 + sgn * sl, gy + H * 0.012),
                (gx + gw * 0.5 + sgn * sl * 1.4, gy + H * 0.022), (gx - gw * 0.5, gy + H * 0.012)], _dk(stone, 0.35))
    xs = list(range(int(gx - W * 0.45), int(gx + W * 0.45) + 1, 16))
    by = lambda x: _mid_y(x - gx, W, H)
    _fill(ctx, [(x, by(x) - H * 0.02) for x in xs] + [(x, by(x) + H * 0.05) for x in reversed(xs)],
          stone, outline=True, lw=1.8)
    for x in xs[::2]:
        _seg(ctx, (x, by(x) - H * 0.02), (x, by(x) - H * 0.035), 4, stone)
    for x in xs[::3]:
        _seg(ctx, (x, by(x) + H * 0.01), (x + 6, by(x) + H * 0.01), 1.0, stone_d)
    top = gy - gh
    bt = top + gh * 0.3
    _fill(ctx, [(gx - gw / 2, gy), (gx - gw / 2, bt), (gx + gw / 2, bt), (gx + gw / 2, gy)], stone, outline=True)
    sx0 = gx - gw / 2 if sgn > 0 else gx + gw / 2 - gw * 0.14
    _fill(ctx, [(sx0, gy), (sx0, bt), (sx0 + gw * 0.14, bt), (sx0 + gw * 0.14, gy)], stone_d)
    nrow = 6
    for i in range(1, nrow):  # đường gạch đá
        yy = bt + (gy - bt) * i / nrow
        _seg(ctx, (gx - gw / 2, yy), (gx + gw / 2, yy), 0.8, stone_d, 0.7)
    aw, ah = gw * 0.38, (gy - bt) * 0.78
    ctx.move_to(gx - aw / 2, gy); ctx.line_to(gx - aw / 2, gy - ah)
    ctx.arc(gx, gy - ah, aw / 2, math.pi, 0); ctx.line_to(gx + aw / 2, gy); ctx.close_path()
    ctx.set_source_rgb(0.08, 0.06, 0.05)
    ctx.fill_preserve()
    ctx.set_source_rgb(*OUTLINE); ctx.set_line_width(2.5); ctx.stroke()
    for dx in (-aw * 0.25, 0, aw * 0.25):  # cánh cửa gỗ khép hờ
        _seg(ctx, (gx + dx, gy), (gx + dx, gy - ah * 0.8), 1.2, _dk(wood, 0.5), 0.6)
    if P["bright"] < 0.9:
        rg = cairo.RadialGradient(gx, gy - ah * 0.4, 2, gx, gy - ah * 0.4, aw)
        rg.add_color_stop_rgba(0, *P["glow"], 0.55)
        rg.add_color_stop_rgba(1, *P["glow"], 0.0)
        ctx.set_source(rg)
        ctx.rectangle(gx - aw, gy - ah * 2, aw * 2, ah * 2)
        ctx.fill()
    for s in (-1, 1):  # bậc thềm
        pass
    _fill(ctx, [(gx - gw * 0.3, gy), (gx + gw * 0.3, gy), (gx + gw * 0.36, gy + H * 0.012),
                (gx - gw * 0.36, gy + H * 0.012)], stone_d, outline=True, lw=1.2)
    ty0, ty1 = top + gh * 0.04, top + gh * 0.26
    _fill(ctx, [(gx - gw * 0.36, ty1), (gx - gw * 0.36, ty0), (gx + gw * 0.36, ty0), (gx + gw * 0.36, ty1)],
          wood, outline=True)
    for i in range(-2, 3):
        _seg(ctx, (gx + i * gw * 0.14, ty0), (gx + i * gw * 0.14, ty1), 2.5, _dk(wood, 0.55))
    _seg(ctx, (gx - gw * 0.36, ty1 - 2), (gx + gw * 0.36, ty1 - 2), 2, trim)
    for k, (wd, yy, hh) in enumerate(((0.74, ty0, gh * 0.09), (0.52, ty0 - gh * 0.12, gh * 0.08))):
        roof = [(gx - gw * wd - 8, yy - hh * 0.2), (gx - gw * wd * 0.6, yy - hh * 0.9),
                (gx + gw * wd * 0.6, yy - hh * 0.9), (gx + gw * wd + 8, yy - hh * 0.2),
                (gx + gw * wd * 0.85, yy + hh), (gx - gw * wd * 0.85, yy + hh)]
        _fill(ctx, roof, tile, outline=True, lw=2.0)
        _seg(ctx, (gx - gw * wd * 0.85, yy + hh * 0.9), (gx + gw * wd * 0.85, yy + hh * 0.9), 2.5, trim)
        _seg(ctx, (gx - gw * wd * 0.6, yy - hh * 0.9), (gx + gw * wd * 0.6, yy - hh * 0.9), 2.5, _dk(tile, 1.6))
    for s in (-1, 1):
        _lantern(ctx, gx + s * gw * 0.30, ty1 + gh * 0.07, gw * 0.025, P)
        _lantern(ctx, gx + s * aw * 0.75, gy - ah * 0.85, gw * 0.02, P)
    for side in (-1, 1):
        px = gx + side * gw * 0.62
        pt = ty0 - gh * 0.40
        _seg(ctx, (px, ty0 + gh * 0.1), (px, pt), 3, _dk(wood, 0.6))
        w = math.sin(TAU * (t * 0.8 + (side > 0) * 0.3)) * 5
        fw, fh = gw * 0.26, gh * 0.30
        ctx.move_to(px, pt)
        ctx.curve_to(px + fw * 0.4, pt + w, px + fw * 0.7, pt - w, px + fw, pt + w * 0.5)
        ctx.line_to(px + fw, pt + fh + w * 0.5)
        ctx.curve_to(px + fw * 0.7, pt + fh - w, px + fw * 0.4, pt + fh + w, px, pt + fh)
        ctx.close_path()
        ctx.set_source_rgb(*flag)
        ctx.fill_preserve()
        ctx.set_source_rgb(*trim)
        ctx.set_line_width(2.0)
        ctx.stroke()


def _draw_mid(ctx, W, H, t, cam_x, P):
    shift = cam_x * PPM * PAR["mid"]
    rock = _col((0.46, 0.50, 0.46), P, 0.25)
    top = _ridge(W, shift, lambda xw: _mid_y(xw, W, H))
    _fill(ctx, top + [(W + 8, H), (-8, H)], rock, outline=True, lw=1.8)
    sgn = _shade_sign(W, H, P)
    sh = _ridge(W, shift, lambda xw: _mid_y(xw, W, H) + H * 0.03, step=24)
    _fill(ctx, sh + [(W + 8, H), (-8, H)], _dk(rock, 0.82))
    for xw_t, sc in _TREES_MID:
        for k in (-1, 0, 1):
            sx = xw_t + k * PER + W / 2 - shift
            if -40 < sx < W + 40:
                _pine(ctx, sx, _interp(top, sx) + H * 0.01, H * 0.10 * sc, (0.20, 0.34, 0.24), P, sgn, False)
    _gate(ctx, W, H, t, shift, P)
    # sương mỏng tách lớp
    g = cairo.LinearGradient(0, H * 0.70, 0, H * 0.90)
    hz = P["haze"]
    g.add_color_stop_rgba(0, *hz, 0.0)
    g.add_color_stop_rgba(1, *hz, 0.35)
    ctx.set_source(g)
    ctx.rectangle(0, H * 0.70, W, H * 0.2)
    ctx.fill()


def _draw_near(ctx, W, H, t, cam_x, P):
    shift = cam_x * PPM * PAR["near"]
    sgn = _shade_sign(W, H, P)
    grass = _col((0.22, 0.30, 0.18), P, 0.0)
    ground = _ridge(W, shift, lambda xw: _near_y(xw, W, H))
    _fill(ctx, ground + [(W + 8, H + 4), (-8, H + 4)], grass, outline=True, lw=2)
    road = _col((0.60, 0.50, 0.36), P, 0.0)
    gx = W / 2
    _fill(ctx, [(gx - W * 0.03, H * 0.80), (gx + W * 0.03, H * 0.80), (W * 0.62, H + 4), (W * 0.38, H + 4)],
          road, outline=True, lw=1.2)
    _fill(ctx, [(gx - W * 0.008, H * 0.82), (gx + W * 0.008, H * 0.82), (gx + W * 0.02, H * 0.92),
                (gx - W * 0.02, H * 0.92)], _dk(road, 0.8))
    tuft = _dk(grass, 1.35)
    for xw_t, sc in _TUFTS:
        sx = xw_t + W / 2 - shift
        sx = (sx + W) % (PER) - W
        if 0 < sx < W and abs(sx - gx) > W * 0.1:
            y = _near_y(xw_t, W, H) + H * 0.03 * sc
            for d in (-3, 0, 3):
                _seg(ctx, (sx + d, y), (sx + d * 1.8, y - 7 * sc), 1.3, tuft)
    rock_c = _col((0.42, 0.44, 0.42), P, 0.0)
    for xw_t, sc in _ROCKS:
        for k in (-1, 0, 1):
            sx = xw_t + k * PER + W / 2 - shift
            if -60 < sx < W + 60 and (sx < W * 0.2 or sx > W * 0.8):
                y = _near_y(xw_t, W, H) + H * 0.01
                r = H * 0.035 * sc
                _fill(ctx, [(sx - r * 1.6, y), (sx - r * 0.4, y - r * 1.2), (sx + r * 0.9, y - r * 0.9),
                            (sx + r * 1.7, y)], rock_c, outline=True)
                _fill(ctx, [(sx + sgn * r * 0.2, y), (sx + sgn * r * 0.2, y - r * 1.0), (sx + sgn * r * 1.7, y)],
                      _dk(rock_c, 0.7))
    trunk = _dk(_col((0.36, 0.24, 0.16), P), 0.9)
    for xw_t, sc in _TREES_NEAR:
        for k in (-1, 0, 1):
            sx = xw_t + k * PER + W / 2 - shift
            if -120 < sx < W + 120 and (sx < W * 0.22 or sx > W * 0.78):
                y = _near_y(xw_t, W, H)
                h = H * 0.55 * sc
                _seg(ctx, (sx, y), (sx, y - h * 0.12), H * 0.012, trunk)
                _cast_shadow(ctx, sx, y, h * 0.25 * P["shadow"], H, sgn, grass)
                _pine(ctx, sx, y - h * 0.08, h, (0.16, 0.30, 0.20), P, sgn)
    sway = math.sin(TAU * t * 0.4)
    bam, bam_hi = _col((0.34, 0.50, 0.22), P), _col((0.44, 0.60, 0.30), P)
    bam_d = _dk(bam, 0.6)
    for xw_t, n in _BAMBOO:
        for k in (-1, 0, 1):
            sx = xw_t + k * PER + W / 2 - shift
            if -80 < sx < W + 80 and (sx < W * 0.16 or sx > W * 0.84):
                y0 = _near_y(xw_t, W, H)
                for j in range(n):
                    bx = sx + (j - n / 2) * 10
                    hh = H * (0.42 + 0.06 * ((j * 7) % 3))
                    ln = sway * H * 0.01 * (1 + j % 2)
                    mid = (bx + ln * 0.5, y0 - hh * 0.5)
                    _seg(ctx, (bx, y0), mid, 6, bam)
                    _seg(ctx, mid, (bx + ln, y0 - hh), 5, bam_hi)
                    _seg(ctx, (bx - 3, y0 - hh * 0.25), (bx + 3, y0 - hh * 0.25), 1.5, bam_d)
                    _seg(ctx, (bx - 3, y0 - hh * 0.6), (bx + 3, y0 - hh * 0.6), 1.5, bam_d)
    lc = _lit((0.85, 0.90, 0.96), P)
    ctx.set_line_width(1.6)
    ctx.set_source_rgba(lc[0], lc[1], lc[2], 0.6)
    for rx, ry, spd, ln in _DROPS:
        y = ((ry + t * 0.7 * spd) % 1.0) * (H + 40) - 20
        x = ((rx + t * 0.12 * spd) % 1.0) * (W + 80) - 40
        ctx.move_to(x, y)
        ctx.line_to(x - ln * 0.18, y - ln)
    ctx.stroke()


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh cổng ải Nội Bàng. layer: sky | far | mid | near | all."""
    P = _palette(tod)
    ctx.save()
    try:
        if layer in ("sky", "all"):
            _draw_sky(ctx, W, H, t, cam_x, P)
        if layer in ("far", "all"):
            _draw_far(ctx, W, H, t, cam_x, P)
        if layer in ("mid", "all"):
            _draw_mid(ctx, W, H, t, cam_x, P)
        if layer in ("near", "all"):
            _draw_near(ctx, W, H, t, cam_x, P)
    finally:
        ctx.restore()
