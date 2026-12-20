# -*- coding: utf-8 -*-
"""Bối cảnh BC50 - Bô Cô (Nam Định), loại Sông, preset river, phim P34, giờ Ngày.

Dòng sông uốn qua đồng lúa, đê đất có bụi tre, thuyền buồm, làng nhà tranh
và tháp gạch xa xa (thời Trần). Cắt giấy, cairo thuần, không chữ Latin.
Lớp near chỉ có mép trên (tán đa) và mép dưới (bờ, cọc bến, bến gỗ, thúng, bó rơm).
"""
import math
import random
import cairo
from engine.rig import _poly, _circle, _seg, OUTLINE, hex2rgb, shade, mix

META = {"id": "BC50", "ten": "Bô Cô (Nam Định)", "layers": ["sky", "far", "mid", "near"]}

_RND = random.Random(50)
HORIZON = 0.46
RIVER_Y = 0.60
PAR = {"far": 0.05, "mid": 0.25, "near": 1.0}
PX_PER_M = 18.0
PERIOD_K = 2.0

TOD = {
    "dawn":    dict(top="#4B5A9A", low="#F7B07A", sun="#FFD08A", sun_x=0.10, el=0.12,
                    bright=0.82, amb="#F2A97E", amb_k=0.25, slen=2.0, night=False),
    "morning": dict(top="#6FB6E0", low="#DDF1F5", sun="#FFF1B0", sun_x=0.22, el=0.45,
                    bright=1.00, amb="#FFF4DD", amb_k=0.10, slen=1.2, night=False),
    "noon":    dict(top="#3F9FDB", low="#BFE6F5", sun="#FFFBE0", sun_x=0.50, el=0.95,
                    bright=1.05, amb="#FFFFFF", amb_k=0.00, slen=0.35, night=False),
    "dusk":    dict(top="#3B3F78", low="#F28C4E", sun="#FF9A48", sun_x=0.90, el=0.10,
                    bright=0.78, amb="#F59A5C", amb_k=0.30, slen=2.4, night=False),
    "night":   dict(top="#0E1630", low="#25325A", sun="#DDE6FF", sun_x=0.72, el=0.60,
                    bright=0.42, amb="#5C71A8", amb_k=0.45, slen=1.4, night=True),
}

_STARS = [(_RND.random(), _RND.random() * 0.4, 0.6 + _RND.random() * 1.2) for _ in range(60)]
_CLOUDS = [(_RND.random(), 0.08 + 0.22 * _RND.random(), 0.7 + 0.6 * _RND.random()) for _ in range(6)]
_HOUSES = [(_RND.random(), _RND.uniform(80, 110), _RND.uniform(80, 105)) for _ in range(8)]
_BANYAN_FAR = [(_RND.random(), _RND.uniform(70, 120)) for _ in range(7)]
_BAMBOO_MID = [(_RND.random(), _RND.uniform(0.8, 1.2)) for _ in range(10)]
_PLOTS = [(_RND.random(), _RND.uniform(0.06, 0.14), _RND.randrange(5), _RND.random() < 0.3)
          for _ in range(22)]
_BOATS = [(_RND.random(), _RND.uniform(0.9, 1.25)) for _ in range(2)]
_TUFTS = sorted(_RND.random() for _ in range(26))
_STAKES = sorted(_RND.random() for _ in range(9))
_LEAVES_TOP = [(0.02, 0.0), (0.985, 0.0), (0.5, 0.0)]
TOWER_FX = 0.27
RACK_FX = (0.18, 0.58, 0.88)
BASKET_FX = (0.20, 0.66)
SHEAF_FX = (0.44, 0.80)


def _lit(rgb, p):
    c = mix(rgb, hex2rgb(p["amb"]), p["amb_k"])
    return shade(c, p["bright"])


def _vis(fx, off, W, margin=160):
    P = PERIOD_K * W
    base = (fx * P - off) % P
    return [xx for xx in (base, base - P) if -margin <= xx <= W + margin]


def _scroll(layer, cam_x):
    return cam_x * PX_PER_M * PAR[layer]


def _glow(ctx, x, y, r, rgb, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, rgb[0], rgb[1], rgb[2], a)
    g.add_color_stop_rgba(1, rgb[0], rgb[1], rgb[2], 0.0)
    ctx.set_source(g)
    ctx.arc(x, y, r, 0, math.tau)
    ctx.fill()


def _cast(ctx, x, gy, w, h, p, k=0.5):
    """Bóng đổ phẳng trên mặt đất, hướng ngược nguồn sáng."""
    dx = p["sd"] * p["slen"] * h * k
    a = 0.14 if p["night"] else 0.30
    ctx.move_to(x - w / 2, gy)
    ctx.line_to(x + w / 2, gy)
    ctx.line_to(x + w / 2 + dx, gy + 4)
    ctx.line_to(x - w / 2 + dx, gy + 4)
    ctx.close_path()
    ctx.set_source_rgba(0.08, 0.05, 0.04, a)
    ctx.fill()


def _shadow(ctx, x, gy, h, w, p):
    _cast(ctx, x, gy + 4, w, h, p, 0.5)


def _dark_side(p, x, w, lo=0.28, hi=0.5):
    s = p["sd"]
    return (x + s * w * lo, x + s * w * hi)


def _house(ctx, x, gy, w, h, wall, roof, p):
    _cast(ctx, x, gy + 2, w, h * 0.6, p, 0.6)
    _poly(ctx, [(x - w / 2, gy), (x + w / 2, gy), (x + w / 2, gy - h * 0.55), (x - w / 2, gy - h * 0.55)],
          wall, lw=1.2)
    a, b = _dark_side(p, x, w)
    lo, hi = min(a, b), max(a, b)
    _poly(ctx, [(lo, gy - 1), (hi, gy - 1), (hi, gy - h * 0.55 + 1), (lo, gy - h * 0.55 + 1)],
          shade(wall, 0.7), outline=False)
    _poly(ctx, [(x - w * 0.62, gy - h * 0.5), (x + w * 0.62, gy - h * 0.5), (x, gy - h)], roof, lw=1.2)
    _poly(ctx, [(x + p["sd"] * w * 0.02, gy - h * 0.5), (x + w * 0.62 * p["sd"], gy - h * 0.5), (x, gy - h)],
          shade(roof, 0.75), outline=False)
    _poly(ctx, [(x - 3, gy - 2), (x + 3, gy - 2), (x + 3, gy - h * 0.3), (x - 3, gy - h * 0.3)],
          (0.22, 0.15, 0.09), outline=False)


def _tree(ctx, x, gy, r, light, dark, p):
    _cast(ctx, x, gy, r * 1.6, r * 0.5, p, 0.3)
    _seg(ctx, (x, gy), (x, gy - r * 0.9), max(3.0, r * 0.12), _lit((0.30, 0.20, 0.12), p), outline=False)
    cx, cy = x, gy - r * 1.4
    for dx, dy, rr in ((-0.5, 0.2, 0.55), (0.5, 0.2, 0.55), (0, 0.4, 0.6), (0, -0.2, 0.6)):
        _circle(ctx, cx + dx * r, cy + dy * r, rr * r, dark, outline=False)
    for dx, dy, rr in ((-0.3, -0.45, 0.45), (0.15, -0.5, 0.42), (-0.55, -0.1, 0.4)):
        _circle(ctx, cx + dx * r + p["sd"] * -0.05 * r, cy + dy * r, rr * r, light, outline=False)


def _tower(ctx, x, gy, p, col):
    _cast(ctx, x, gy, 60, 40, p, 0.5)
    for lvl, (w, h) in enumerate(((30, 34), (23, 27), (16, 22))):
        y0 = gy - 6 - lvl * 29
        _poly(ctx, [(x - w / 2, y0), (x + w / 2, y0), (x + w / 2, y0 - h), (x - w / 2, y0 - h)], col, lw=1.0)
        a, b = _dark_side(p, x, w, 0.3, 0.5)
        _poly(ctx, [(min(a, b), y0 - 1), (max(a, b), y0 - 1), (max(a, b), y0 - h + 1), (min(a, b), y0 - h + 1)],
              shade(col, 0.7), outline=False)
        _poly(ctx, [(x - w / 2 - 4, y0 - h), (x + w / 2 + 4, y0 - h), (x, y0 - h - 10)],
              shade(col, 0.8), lw=1.0)
        _poly(ctx, [(x - 2.5, y0 - 3), (x + 2.5, y0 - 3), (x + 2.5, y0 - 12), (x - 2.5, y0 - 12)],
              (0.18, 0.10, 0.06), outline=False)


def _boat(ctx, x, y, s, p):
    _cast(ctx, x, y + 14 * s, 96 * s, 10 * s, p, 0.1)
    hull = [(x - 40 * s, y), (x + 40 * s, y), (x + 30 * s, y + 12 * s), (x - 32 * s, y + 12 * s)]
    _poly(ctx, hull, _lit((0.42, 0.28, 0.16), p))
    _seg(ctx, (x, y), (x, y - 60 * s), 3, _lit((0.35, 0.22, 0.12), p))
    _poly(ctx, [(x + 2, y - 58 * s), (x + 34 * s, y - 14 * s), (x + 2, y - 12 * s)],
          _lit((0.93, 0.88, 0.74), p), lw=1.2)
    _poly(ctx, [(x - 2, y - 50 * s), (x - 2, y - 14 * s), (x - 20 * s, y - 14 * s)],
          shade(_lit((0.93, 0.88, 0.74), p), 0.78), outline=False)


def _rack(ctx, x, gy, h, p):
    _cast(ctx, x, gy, 30, 6, p, 0.2)
    for dx in (-14, 14):
        _seg(ctx, (x + dx, gy), (x + dx, gy - h), 3, _lit((0.36, 0.25, 0.15), p))
    _seg(ctx, (x - 18, gy - h), (x + 18, gy - h), 2.5, _lit((0.36, 0.25, 0.15), p))
    net = _lit((0.70, 0.62, 0.42), p)
    _poly(ctx, [(x - 16, gy - h + 2), (x + 16, gy - h + 2), (x + 12, gy - h * 0.45), (x - 12, gy - h * 0.45)],
          net, lw=1.0)
    for k in range(-2, 3):
        _seg(ctx, (x + k * 6, gy - h + 3), (x + k * 3, gy - h * 0.5), 0.8, shade(net, 0.7), outline=False)


def _basket(ctx, x, gy, p):
    _cast(ctx, x, gy, 26, 8, p, 0.2)
    c = _lit((0.55, 0.42, 0.22), p)
    _poly(ctx, [(x - 10, gy - 14), (x + 10, gy - 14), (x + 7, gy), (x - 7, gy)], c, lw=1.2)
    for k in range(3):
        _seg(ctx, (x - 9, gy - 4 - k * 4), (x + 9, gy - 4 - k * 4), 1, shade(c, 0.7), outline=False)


def _sheaf(ctx, x, gy, p):
    _cast(ctx, x, gy, 36, 8, p, 0.2)
    c = _lit((0.86, 0.74, 0.36), p)
    _poly(ctx, [(x - 16, gy), (x + 16, gy), (x + 14, gy - 12), (x - 14, gy - 12)], c, lw=1.2)
    for k in range(4):
        _seg(ctx, (x - 12 + k * 8, gy - 1), (x - 12 + k * 8, gy - 11), 1, shade(c, 0.75), outline=False)


def _jetty(ctx, x0, x1, y, p):
    wood = _lit((0.50, 0.36, 0.22), p)
    _cast(ctx, (x0 + x1) / 2, y + 6, x1 - x0, 6, p, 0.1)
    for xp in (x0 + 10, x1 - 10):
        _seg(ctx, (xp, y), (xp, y + 26), 5, shade(wood, 0.75))
    _poly(ctx, [(x0, y - 4), (x1, y - 4), (x1, y + 2), (x0, y + 2)], wood, lw=1.2)
    for k in range(1, 6):
        xx = x0 + k * (x1 - x0) / 6
        _seg(ctx, (xx, y - 3), (xx, y + 1), 1, shade(wood, 0.6), outline=False)


# ---------------------------------------------------------------- lớp
def _sky(ctx, W, H, t, p):
    g = cairo.LinearGradient(0, 0, 0, H * (HORIZON + 0.05))
    g.add_color_stop_rgb(0, *hex2rgb(p["top"]))
    g.add_color_stop_rgb(1, *hex2rgb(p["low"]))
    ctx.rectangle(0, 0, W, H)
    ctx.set_source(g)
    ctx.fill()
    if p["night"]:
        for sx, sy, r in _STARS:
            a = 0.45 + 0.35 * math.sin(t * 2.0 + sx * 40)
            ctx.arc(sx * W, sy * H, r, 0, math.tau)
            ctx.set_source_rgba(1, 1, 0.92, a)
            ctx.fill()
    sx = p["sun_x"] * W
    sy = H * HORIZON * (1 - 0.8 * p["el"])
    rs = 0.035 * H
    _glow(ctx, sx, sy, rs * 4.5, hex2rgb(p["sun"]), 0.45 * p["bright"])
    _circle(ctx, sx, sy, rs, hex2rgb(p["sun"]), outline=False)
    cloud = _lit(mix(hex2rgb(p["low"]), (1, 1, 1), 0.7), p)
    for fx, fy, s in _CLOUDS:
        cx = (fx * W + t * 6.0) % (W + 400) - 200
        cy = fy * H
        for dx, dy, r in ((0, 0, 26), (24, -8, 32), (52, 0, 24), (-22, 4, 18)):
            _circle(ctx, cx + dx * s, cy + dy * s, r * s, cloud, outline=False)


def _far(ctx, W, H, t, cam_x, p):
    off = _scroll("far", cam_x)
    base = HORIZON * H
    hz = lambda c: mix(_lit(c, p), hex2rgb(p["low"]), 0.25)
    pts = [(0, base)]
    for i in range(0, int(W) + 61, 40):
        pts.append((i, base - 22 - 10 * math.sin(i * 0.013 + 1.7) - 6 * math.sin(i * 0.05)))
    pts += [(W, base), (W, H), (0, H)]
    _poly(ctx, pts, hz((0.42, 0.52, 0.36)), outline=False)
    for xx in _vis(TOWER_FX, off, W, 60):
        _tower(ctx, xx, base + 2, p, hz((0.55, 0.36, 0.26)))
    for fx, w, h in _HOUSES:
        for xx in _vis(fx, off, W, 90):
            _house(ctx, xx, base + 2, w * 0.7, h * 0.7, hz((0.86, 0.80, 0.62)), hz((0.66, 0.52, 0.30)), p)
    for fx, r in _BANYAN_FAR:
        for xx in _vis(fx, off, W, 120):
            _tree(ctx, xx, base + 2, r * 0.3, hz((0.36, 0.52, 0.30)), hz((0.20, 0.34, 0.20)), p)


def _bamboo(ctx, x, gy, h, col, t, k0):
    lc = mix(col, (1, 1, 1), 0.15)
    for k in range(4):
        bx = x + (k - 2) * 7
        top = gy - h * (0.7 + 0.3 * (((k + k0) * 7) % 3) / 2)
        sway = 2.0 * math.sin(t * 1.3 + k)
        _seg(ctx, (bx, gy), (bx + sway, top), 3, col, outline=False)
        for j in range(3):
            y = top + j * h * 0.12
            dxl = -13 if j % 2 else 13
            _seg(ctx, (bx + sway, y), (bx + sway + dxl, y + 6), 2, lc, outline=False)


def _mid(ctx, W, H, t, cam_x, p):
    off = _scroll("mid", cam_x)
    base = HORIZON * H
    rv = RIVER_Y * H
    rows = 5
    rh = (rv - base - 10) / rows
    # nền ruộng liền mạch: từng hàng ruộng kéo hết chiều ngang
    for row in range(rows):
        y0 = base + 2 + row * rh
        c = _lit((0.45, 0.62, 0.28) if row % 2 else (0.36, 0.54, 0.25), p)
        _poly(ctx, [(-5, y0), (W + 5, y0), (W + 5, y0 + rh + 1), (-5, y0 + rh + 1)], c, outline=False)
        _seg(ctx, (-5, y0 + rh), (W + 5, y0 + rh), 1.2, shade(c, 0.65), outline=False)
    for fx, wf, row, flood in _PLOTS:
        y0 = base + 2 + row * rh
        for xx in _vis(fx, off, W, 80):
            w = wf * W
            if flood:
                _poly(ctx, [(xx, y0 + 3), (xx + w, y0 + 3), (xx + w, y0 + rh - 2), (xx, y0 + rh - 2)],
                      _lit(mix((0.55, 0.75, 0.85), hex2rgb(p["low"]), 0.4), p), lw=1.0)
            else:
                c = _lit((0.62, 0.70, 0.30), p)
                _poly(ctx, [(xx, y0 + 3), (xx + w, y0 + 3), (xx + w, y0 + rh - 2), (xx, y0 + rh - 2)],
                      c, lw=1.0)
                for k in range(1, 4):
                    _seg(ctx, (xx + 3, y0 + k * rh / 4), (xx + w - 3, y0 + k * rh / 4), 1,
                         shade(c, 0.78), outline=False)
    dike_top = rv - 0.035 * H
    pts = [(x, dike_top + 5 * math.sin(x * 0.011 + 0.6)) for x in range(-20, int(W) + 40, 40)]
    pts += [(W + 20, rv + 4), (-20, rv + 4)]
    dk = _lit((0.55, 0.42, 0.28), p)
    _poly(ctx, pts, dk)
    # mặt dưới đê tối (đổ khối)
    _poly(ctx, [(-20, rv - 4), (W + 20, rv - 4), (W + 20, rv + 4), (-20, rv + 4)], shade(dk, 0.75), outline=False)
    gr = _lit((0.36, 0.52, 0.24), p)
    for x in range(-20, int(W) + 40, 40):
        _seg(ctx, (x, dike_top + 3), (x + 8, dike_top - 2), 2, gr, outline=False)
    for fx, s in _BAMBOO_MID:
        for xx in _vis(fx, off, W, 80):
            _bamboo(ctx, xx, dike_top + 4, 90 * s, _lit((0.30, 0.50, 0.24), p), t, int(fx * 10))
    for fx in RACK_FX:
        for xx in _vis(fx, off, W, 40):
            _rack(ctx, xx, dike_top + 6, 44, p)
    yb = (RIVER_Y + 0.10) * H
    g = cairo.LinearGradient(0, rv, 0, yb)
    g.add_color_stop_rgb(0, *_lit(mix(hex2rgb(p["low"]), (0.2, 0.4, 0.6), 0.5), p))
    g.add_color_stop_rgb(1, *_lit((0.18, 0.36, 0.45), p))
    ctx.move_to(-20, rv + 4)
    for x in range(-20, int(W) + 40, 40):
        ctx.line_to(x, rv + 4 + 4 * math.sin(x * 0.008))
    ctx.line_to(W + 20, yb + 6)
    ctx.line_to(-20, yb + 6)
    ctx.close_path()
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_line_width(1.5)
    ctx.set_source_rgba(*OUTLINE, 1.0)
    ctx.stroke()
    # bờ gần: bãi cỏ và ruộng, lấp khoảng trống giữa sông và mép dưới
    gb = cairo.LinearGradient(0, yb, 0, H)
    gb.add_color_stop_rgb(0, *_lit((0.50, 0.62, 0.34), p))
    gb.add_color_stop_rgb(1, *_lit((0.36, 0.50, 0.24), p))
    ctx.move_to(-20, yb + 4)
    for x in range(-20, int(W) + 40, 40):
        ctx.line_to(x, yb + 4 + 3 * math.sin(x * 0.02 + 1))
    ctx.line_to(W + 20, H)
    ctx.line_to(-20, H)
    ctx.close_path()
    ctx.set_source(gb)
    ctx.fill_preserve()
    ctx.set_line_width(1.5)
    ctx.set_source_rgba(*OUTLINE, 1.0)
    ctx.stroke()
    fc = shade(_lit((0.45, 0.58, 0.30), p), 0.8)
    for k in range(1, 5):
        y = yb + 8 + k * (0.9 * H - yb - 8) / 5
        _seg(ctx, (-5, y), (W + 5, y + 2), 1.2, fc, outline=False)
    sx = p["sun_x"] * W
    sc = mix(hex2rgb(p["sun"]), (1, 1, 1), 0.3)
    for k in range(5):
        yy = rv + 10 + k * 7
        ww = 30 + 26 * k
        xx = sx + math.sin(t * 2 + k) * 6
        _seg(ctx, (xx - ww / 2, yy), (xx + ww / 2, yy), 1.6, sc, outline=False)
    wc = mix(_lit((0.6, 0.78, 0.85), p), (1, 1, 1), 0.2)
    for k in range(7):
        y = rv + 14 + k * (yb - rv - 14) / 7
        off_w = (t * 14 * (1 + k * 0.1)) % 80
        for x0 in range(-80, int(W) + 80, 80):
            xa = x0 + off_w + (k % 2) * 30
            _seg(ctx, (xa, y), (xa + 24, y), 1.2, wc, outline=False)
    for fx, s in _BOATS:
        bx = (fx * W + t * 12) % (W + 400) - 200
        _boat(ctx, bx, rv + 0.045 * H + math.sin(t * 1.5 + fx) * 1.5, s, p)


def _near(ctx, W, H, t, cam_x, p):
    off = _scroll("near", cam_x)
    ground = 0.90 * H
    for fx, _ in _LEAVES_TOP:
        for xx in _vis(fx, off, W, 120):
            _seg(ctx, (xx, -4), (xx + 30, 0.10 * H), 9, _lit((0.30, 0.22, 0.14), p))
            base = _lit((0.20, 0.42, 0.20), p)
            hl = _lit((0.36, 0.60, 0.28), p)
            for k in range(8):
                lx = xx + 30 + math.cos(k * 1.1) * 60
                ly = 0.10 * H + math.sin(k * 1.7) * 30 + 0.05 * H * math.sin(t * 0.8 + k)
                _circle(ctx, lx, ly, 22 + (k % 3) * 4, shade(base, 0.8), lw=1.5)
                _circle(ctx, lx - p["sd"] * 5, ly - 6, 12 + (k % 3) * 2, hl, outline=False)
    _poly(ctx, [(0, ground + 6), (W * 0.3, ground - 2), (W * 0.7, ground + 4), (W, ground - 1),
                (W, H), (0, H)], _lit((0.42, 0.31, 0.20), p), lw=2.0)
    tc = _lit((0.32, 0.50, 0.24), p)
    for fx in _TUFTS:
        for xx in _vis(fx, off, W, 30):
            hh = 14 + 6 * math.sin(fx * 90 + t * 1.2)
            for dx in (-6, 0, 6):
                _seg(ctx, (xx, ground + 8), (xx + dx + 2 * math.sin(t + fx * 9), ground + 8 - hh), 2.5,
                     tc, outline=False)
    for fx in _STAKES:
        for xx in _vis(fx, off, W, 40):
            _shadow(ctx, xx, ground + 8, 0.07 * H, 6, p)
            _seg(ctx, (xx, ground + 4), (xx, ground - 0.07 * H), 6, _lit((0.36, 0.25, 0.15), p))
    for fx in BASKET_FX:
        for xx in _vis(fx, off, W, 40):
            _basket(ctx, xx, ground + 14, p)
    for fx in SHEAF_FX:
        for xx in _vis(fx, off, W, 40):
            _sheaf(ctx, xx, ground + 16, p)
    for xx in _vis(0.36, off, W, 120):
        _jetty(ctx, xx - 60, xx + 60, ground + 16, p)


# ---------------------------------------------------------------- vẽ chính
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC50. Khung W x H pixel; layer: sky|far|mid|near|all."""
    p = dict(TOD.get(tod, TOD["morning"]))
    p["sd"] = 1 if p["sun_x"] < 0.5 else -1
    fns = {"sky": lambda: _sky(ctx, W, H, t, p),
           "far": lambda: _far(ctx, W, H, t, cam_x, p),
           "mid": lambda: _mid(ctx, W, H, t, cam_x, p),
           "near": lambda: _near(ctx, W, H, t, cam_x, p)}
    order = ["sky", "far", "mid", "near"] if layer == "all" else [layer]
    for name in order:
        fn = fns.get(name)
        if fn is None:
            continue
        ctx.save()
        ctx.set_line_cap(1)
        ctx.set_line_join(1)
        fn()
        ctx.restore()
