# -*- coding: utf-8 -*-
"""BC47 - Sông Hóa Giang (phim P31, bối cảnh 'Lời thề').
Cắt giấy 2D bằng cairo: trời, núi karst xa, làng nhà sàn và bến bên sông, bờ bùn, bãi và tre-lau gần.
Lớp near chừa trống khoảng 40-90% chiều cao ở giữa cho nhân vật đứng."""
import math
import random
import cairo
from engine.rig import OUTLINE, mix, shade, hex2rgb, _poly, _circle, _seg

META = {"id": "BC47", "ten": "Sông Hóa Giang", "layers": ["sky", "far", "mid", "near"]}

HZ = 0.56
WT, WB = 0.60, 0.84
SHORE = 0.90
GROUND = 0.90
PER_K = 2.0
PPM = 20.0

PAL = {
    "dawn": dict(top=(0.28, 0.34, 0.52), bot=(0.99, 0.72, 0.50), sun=(0.18, 0.52), sun_col=(1.0, 0.80, 0.50),
                 sun_r=0.045, amb=(1.0, 0.70, 0.45), amb_k=0.16, shadow=2.0, alpha=0.45,
                 water=(0.62, 0.55, 0.55), mist=(1.0, 0.86, 0.72), cloud=(1.0, 0.85, 0.75), lit=0.30),
    "morning": dict(top=(0.42, 0.66, 0.90), bot=(0.88, 0.94, 0.98), sun=(0.30, 0.28), sun_col=(1, 0.97, 0.85),
                    sun_r=0.04, amb=(1, 0.98, 0.9), amb_k=0.06, shadow=1.4, alpha=0.50,
                    water=(0.45, 0.66, 0.74), mist=(0.95, 0.97, 1.0), cloud=(1, 1, 1), lit=0.22),
    "noon": dict(top=(0.36, 0.62, 0.92), bot=(0.82, 0.92, 1.0), sun=(0.50, 0.08), sun_col=(1, 1, 0.95),
                 sun_r=0.035, amb=(1, 1, 1), amb_k=0.0, shadow=0.5, alpha=0.55,
                 water=(0.38, 0.62, 0.72), mist=(0.95, 0.98, 1.0), cloud=(1, 1, 1), lit=0.15),
    "dusk": dict(top=(0.20, 0.20, 0.40), bot=(0.96, 0.46, 0.26), sun=(0.82, 0.54), sun_col=(1, 0.55, 0.30),
                 sun_r=0.05, amb=(1, 0.5, 0.3), amb_k=0.18, shadow=2.6, alpha=0.50,
                 water=(0.45, 0.33, 0.42), mist=(0.90, 0.55, 0.45), cloud=(1, 0.7, 0.5), lit=0.30),
    "night": dict(top=(0.03, 0.04, 0.10), bot=(0.12, 0.15, 0.26), sun=(0.72, 0.22), sun_col=(0.88, 0.92, 1.0),
                  sun_r=0.03, amb=(0.4, 0.5, 0.8), amb_k=0.45, shadow=0.6, alpha=0.30,
                  water=(0.08, 0.12, 0.20), mist=(0.30, 0.35, 0.50), cloud=(0.40, 0.45, 0.60), lit=0.08),
}

_R = random.Random(31)
FAR = [(_R.random(), 0.20 + 0.12 * _R.random(), 0.06 + 0.04 * _R.random()) for _ in range(9)]
HOUSES = [(_R.random(), 0.9 + 0.3 * _R.random()) for _ in range(5)]
TREES = [(_R.random(), 1.0 + 0.4 * _R.random()) for _ in range(5)]
BOATS = [(_R.random(), 0.15 + 0.7 * _R.random()) for _ in range(3)]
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

META = {"id": "BC01", "ten": "Thành Cổ Loa (vòng xoắn)", "layers": ["sky", "far", "mid", "near"]}

PXM = 8.0
PARALLAX = {"sky": 0.01, "far": 0.05, "mid": 0.25, "near": 1.0}
OUTLINE = (0.10, 0.07, 0.05)
TAU = math.tau
EARTH = (0.60, 0.47, 0.32)
STONE = (0.55, 0.52, 0.47)
WOOD = (0.40, 0.27, 0.15)
TILE = (0.26, 0.23, 0.22)
GRASS = (0.44, 0.58, 0.26)
LEAF = (0.24, 0.45, 0.22)
BRONZE = (0.55, 0.42, 0.20)
CLAY = (0.66, 0.42, 0.26)

TOD = {
    "dawn":    dict(top=(0.42, 0.40, 0.62), bot=(0.98, 0.72, 0.55), sun=(1.0, 0.70, 0.45),
                    sx=0.10, sy=0.50, k=1.6, amb=0.78, tint=(1.0, 0.6, 0.4), night=False),
    "morning": dict(top=(0.42, 0.70, 0.92), bot=(0.86, 0.94, 0.98), sun=(1.0, 0.96, 0.82),
                    sx=0.18, sy=0.20, k=0.9, amb=1.0, tint=(1.0, 1.0, 1.0), night=False),
    "noon":    dict(top=(0.33, 0.60, 0.90), bot=(0.80, 0.91, 1.0), sun=(1.0, 1.0, 0.95),
                    sx=0.50, sy=0.04, k=0.12, amb=1.08, tint=(1.0, 1.0, 1.0), night=False),
    "dusk":    dict(top=(0.28, 0.24, 0.48), bot=(0.95, 0.48, 0.28), sun=(1.0, 0.52, 0.22),
                    sx=0.88, sy=0.46, k=-1.8, amb=0.72, tint=(1.0, 0.5, 0.3), night=False),
    "night":   dict(top=(0.03, 0.04, 0.10), bot=(0.10, 0.13, 0.24), sun=(0.80, 0.86, 1.0),
                    sx=0.76, sy=0.14, k=-0.4, amb=0.36, tint=(0.4, 0.5, 0.9), night=True),
}

WALLS = [(0.575, 0.12, 0.28), (0.625, 0.15, 0.55), (0.670, 0.17, 0.80)]
_STARS = [(random.Random(42).random(), random.Random(43).random()) for _ in range(0)]


CLOUDS = [(_R.random(), 0.12 + 0.2 * _R.random(), 0.10 + 0.05 * _R.random(), 0.02 + 0.01 * _R.random())
          for _ in range(4)]
BAMBOO = [(_R.random(), 0.42 + 0.3 * _R.random(), _R.randint(4, 6)) for _ in range(6)]
REEDS = [(_R.random(), 0.03 + 0.03 * _R.random()) for _ in range(6)]
PEBBLES = [(_R.random(), _R.random(), 2 + 3 * _R.random()) for _ in range(10)]
GLINTS = [(_R.random(), _R.random(), 0.02 + 0.04 * _R.random()) for _ in range(14)]
DOCK_X0, DOCK_LEN = 0.035, 0.24


def _p(tod):
    return PAL.get(tod, PAL["morning"])


def _tint(c, P):
    return mix(c, P["amb"], P["amb_k"])


def _off(cam_x, W, f):
    return (cam_x * (W / PPM) * f) % (PER_K * W)


def _xs(fx, W, off):
    per = PER_K * W
    base = fx * per - off
    out = []
    for k in (-1, 0, 1):
        x = base + k * per
        if -0.1 * W < x < 1.1 * W:
            out.append(x)
    return out


def _line(ctx, p, q, w, rgba):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(w)
    ctx.set_source_rgba(*rgba)
    ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()


def _sun_side(P):
    return P["sun"][0] < 0.5


def _shadow(ctx, x, yb, w, h, P, H, k=1.0):
    """Bóng đổ phẳng, kéo về phía ngược nguồn sáng."""
    dx = (1 if _sun_side(P) else -1) * P["shadow"] * h * 0.5
    ctx.set_source_rgba(0.06, 0.04, 0.02, P["alpha"] * k)
    ctx.move_to(x - w / 2, yb); ctx.line_to(x + w / 2, yb)
    ctx.line_to(x + w / 2 + dx, yb + 0.012 * H); ctx.line_to(x - w / 2 + dx, yb + 0.012 * H)
    ctx.close_path(); ctx.fill()


# ---------------------------------------------------------------- trời
def _sky(ctx, W, H, t, P):
    g = cairo.LinearGradient(0, 0, 0, HZ * H)
    g.add_color_stop_rgb(0, *P["top"])
    g.add_color_stop_rgb(1, *P["bot"])
    ctx.rectangle(0, 0, W, HZ * H + 2); ctx.set_source(g); ctx.fill()
    sx, sy = P["sun"][0] * W, P["sun"][1] * H
    R = P["sun_r"] * H
    rg = R * 3.5
    glow = cairo.RadialGradient(sx, sy, R, sx, sy, rg)
    glow.add_color_stop_rgba(0, *P["sun_col"], 0.35)
    glow.add_color_stop_rgba(1, *P["sun_col"], 0.0)
    ctx.rectangle(sx - rg, sy - rg, 2 * rg, 2 * rg); ctx.set_source(glow); ctx.fill()
    _circle(ctx, sx, sy, R, P["sun_col"], outline=True, lw=1.5)
    cc = P["cloud"]
    shade_c = shade(cc, 0.86)
    for fx, fy, rw, rh in CLOUDS:
        x = (fx * W + t * 10) % W
        y = fy * H
        # mây một khối (trước 21/12: dải thang xám + đĩa tròn trắng giữa → đọc như mặt trời/đĩa bay, P31)
        _cumulus(ctx, x, y + rh * H * 0.4, 1.4 * rw * W, cc, shade_c, a=0.92, outline=OUTLINE, lw=0.8)


# ---------------------------------------------------------------- núi karst xa
def _karst(ctx, x, yb, w, h, P):
    top = yb - h
    base = _tint((0.36, 0.44, 0.40), P)
    dark = shade(base, 0.66)
    pts = [(x - w, yb), (x - w * 0.75, top + h * 0.12), (x - w * 0.15, top),
           (x + w * 0.35, top + h * 0.02), (x + w, yb)]
    _poly(ctx, pts, dark, lw=2.0)
    # mảng sáng phẳng phía nguồn sáng
    if _sun_side(P):
        lit = [(x - w, yb), (x - w * 0.75, top + h * 0.12), (x - w * 0.15, top), (x - w * 0.05, yb)]
    else:
        lit = [(x + w, yb), (x + w * 0.35, top + h * 0.02), (x - w * 0.15, top), (x + w * 0.05, yb)]
    _poly(ctx, lit, base, lw=1.6)


def _far(ctx, W, H, P, off):
    yb = HZ * H
    for fx, hf, wf in FAR:
        for x in _xs(fx, W, off):
            _karst(ctx, x, yb, wf * H, hf * H, P)
    m = P["mist"]
    ctx.set_source_rgba(*m, 0.45)
    ctx.rectangle(0, (HZ - 0.06) * H, W, 0.09 * H); ctx.fill()


# ---------------------------------------------------------------- làng nhà sàn
def _house(ctx, x, yb, s, P, H):
    w, wh = 0.9 * s, 0.40 * s
    fl = yb - 0.26 * s
    _shadow(ctx, x, yb + 0.008 * H, w * 1.2, wh, P, H, 0.8)
    for dx in (-w / 2 + 4, w / 2 - 4):
        _seg(ctx, (x + dx, fl + 4), (x + dx, yb + 0.02 * H), 4, (0.28, 0.20, 0.12))
    wall = _tint((0.70, 0.55, 0.32), P)
    _poly(ctx, [(x - w / 2, fl), (x + w / 2, fl), (x + w / 2, fl - wh), (x - w / 2, fl - wh)], wall, lw=2)
    dark_x = (x + w * 0.22, x + w / 2) if not _sun_side(P) else (x - w / 2, x - w * 0.22)
    _poly(ctx, [(dark_x[0], fl), (dark_x[1], fl), (dark_x[1], fl - wh), (dark_x[0], fl - wh)],
          shade(wall, 0.72), outline=False)
    # sàn gỗ hiên và cửa
    _poly(ctx, [(x - w * 0.6, fl + 2), (x + w * 0.6, fl + 2), (x + w * 0.6, fl - 4), (x - w * 0.6, fl - 4)],
          _tint((0.45, 0.31, 0.17), P), lw=1.5)
    _poly(ctx, [(x - w * 0.14, fl - 4), (x + w * 0.10, fl - 4), (x + w * 0.10, fl - wh * 0.62),
                (x - w * 0.14, fl - wh * 0.62)], (0.20, 0.13, 0.08), lw=1.2)
    _poly(ctx, [(x + w * 0.2, fl - wh * 0.75), (x + w * 0.4, fl - wh * 0.75), (x + w * 0.4, fl - wh * 0.45),
                (x + w * 0.2, fl - wh * 0.45)], _tint((1.0, 0.85, 0.5), P), lw=1.2)
    # mái lợp lá, đầu hồi cong
    roof = _tint((0.50, 0.36, 0.18), P)
    rh = 0.34 * s
    ry = fl - wh
    _poly(ctx, [(x - w * 0.8, ry + 3), (x - w * 0.5, ry - rh * 0.35), (x + w * 0.5, ry - rh * 0.35),
                (x + w * 0.8, ry + 3), (x + w * 0.4, ry - rh), (x - w * 0.4, ry - rh)], roof, lw=2)
    _line(ctx, (x - w * 0.36, ry - rh + 3), (x + w * 0.36, ry - rh + 3), 2, (*mix(roof, (1, 1, 0.9), 0.35), 1))


def _tree(ctx, x, yb, s, P, H, t):
    _shadow(ctx, x, yb, 0.8 * s, 1.0 * s, P, H, 1.0)
    trunk = _tint((0.30, 0.22, 0.14), P)
    _poly(ctx, [(x - 0.05 * s, yb), (x + 0.05 * s, yb), (x + 0.03 * s, yb - 0.7 * s),
                (x - 0.03 * s, yb - 0.7 * s)], trunk, lw=1.8)
    dark = _tint((0.14, 0.28, 0.16), P)
    mid = _tint((0.26, 0.42, 0.22), P)
    light = _tint((0.44, 0.60, 0.32), P)
    sway = 2 * math.sin(t * 0.8 + x)
    sd = -0.08 if _sun_side(P) else 0.08
    blobs = ((-0.35, -0.95, 0.40), (0.30, -0.92, 0.38), (0.0, -1.22, 0.44), (-0.1, -0.68, 0.34), (0.40, -0.6, 0.28))
    for dx, dy, r in blobs:
        _circle(ctx, x + dx * s + sway, yb + dy * s, r * s, dark, lw=2.0)
    for dx, dy, r in blobs:
        _circle(ctx, x + (dx + sd) * s + sway, yb + (dy - 0.05) * s, r * s * 0.78, mid, outline=False)
    for dx, dy, r in ((-0.22, -1.12, 0.22), (0.12, -1.02, 0.18)):
        _circle(ctx, x + dx * s + sway, yb + dy * s, r * s, light, outline=False)


def _boat(ctx, x, y, s, P, H):
    _shadow(ctx, x, y + 0.01 * H, s, 0.2 * s, P, H, 0.7)
    wood = _tint((0.42, 0.28, 0.16), P)
    _poly(ctx, [(x - 0.5 * s, y - 0.12 * s), (x + 0.5 * s, y - 0.12 * s), (x + 0.36 * s, y + 0.08 * s),
                (x - 0.36 * s, y + 0.08 * s)], wood, lw=2)
    _seg(ctx, (x - 0.02 * s, y - 0.12 * s), (x - 0.02 * s, y - 0.9 * s), 2.5, wood)
    _poly(ctx, [(x - 0.02 * s, y - 0.9 * s), (x + 0.36 * s, y - 0.5 * s), (x - 0.02 * s, y - 0.45 * s)],
          _tint((0.92, 0.88, 0.78), P), lw=1.5)


def _mid(ctx, W, H, t, P, off):
    top = P["water"]
    g = cairo.LinearGradient(0, WT * H, 0, WB * H)
    g.add_color_stop_rgb(0, *mix(top, P["bot"], 0.25))
    g.add_color_stop_rgb(1, *shade(top, 0.7))
    ctx.rectangle(0, WT * H, W, (WB - WT) * H); ctx.set_source(g); ctx.fill()
    mud = _tint((0.44, 0.36, 0.22), P)
    _poly(ctx, [(0, WB * H), (W, WB * H), (W, SHORE * H + 2), (0, SHORE * H + 2)], mud, lw=2)
    _poly(ctx, [(0, (WT - 0.035) * H), (W, (WT - 0.035) * H), (W, WT * H), (0, WT * H)],
          _tint((0.40, 0.46, 0.26), P), lw=1.5)
    _poly(ctx, [(0, (WT - 0.02) * H), (W, (WT - 0.02) * H), (W, WT * H), (0, WT * H)],
          _tint((0.70, 0.66, 0.30), P), outline=False)
    for fx, sc in HOUSES:
        for x in _xs(fx, W, off):
            _house(ctx, x, (WT - 0.012) * H, 0.09 * H * sc, P, H)
    for fx, sc in TREES:
        for x in _xs(fx, W, off):
            _tree(ctx, x, (WT - 0.015) * H, 0.12 * H * sc, P, H, t)
    sx = P["sun"][0] * W
    for fx, fy, ln in GLINTS:
        yy = (WT + fy * (WB - WT)) * H
        xx = (fx * W + t * (14 + 18 * fy)) % W
        k = 0.25 + 0.2 * math.sin(t * 2 + fx * 9)
        if abs(xx - sx) < 0.15 * W:
            k += 0.25
        _line(ctx, (xx, yy), (xx + ln * W, yy), 2 + 2 * fy, (1, 0.95, 0.8, min(1.0, k)))
    _dock(ctx, W, H, P, off)
    for fx, dfr in BOATS:
        y = (WT + (0.25 + 0.5 * dfr) * (WB - WT)) * H
        s = H * 0.07 * (0.8 + 0.4 * dfr)
        for x in _xs(fx, W, 0.0):
            _boat(ctx, x + math.sin(t * 0.6 + fx) * 6, y, s, P, H)


def _dock(ctx, W, H, P, off):
    yd = (WT + 0.16) * H
    deck = _tint((0.52, 0.38, 0.23), P)
    for x0 in _xs(DOCK_X0, W, off):
        x1 = x0 + DOCK_LEN * W
        for i in range(4):
            xx = x0 + 6 + i * (x1 - x0 - 12) / 3
            _seg(ctx, (xx, yd + 0.018 * H), (xx, yd + 0.085 * H), 4, shade(deck, 0.6))
        _poly(ctx, [(x0, yd), (x1, yd), (x1, yd + 0.018 * H), (x0, yd + 0.018 * H)], deck, lw=2)
        # lưới treo trên cọc, giỏ tre, sào chèo gác bến
        net = [(x0 + 0.10 * (x1 - x0), yd - 0.05 * H), (x0 + 0.30 * (x1 - x0), yd - 0.05 * H),
               (x0 + 0.28 * (x1 - x0), yd - 0.006 * H), (x0 + 0.12 * (x1 - x0), yd - 0.006 * H)]
        _poly(ctx, net, (0.75, 0.70, 0.55), lw=1.2)
        for k in range(1, 4):
            _line(ctx, (net[0][0] + k * 0.05 * (x1 - x0), net[0][1]), (net[3][0] + k * 0.05 * (x1 - x0), net[3][1]),
                  0.8, (0.35, 0.25, 0.12, 0.9))
        bx = x0 + 0.72 * (x1 - x0)
        _poly(ctx, [(bx - 0.012 * W, yd - 0.030 * H), (bx + 0.012 * W, yd - 0.030 * H),
                    (bx + 0.009 * W, yd), (bx - 0.009 * W, yd)], (0.62, 0.50, 0.28), lw=1.5)
        _seg(ctx, (x0 + 0.30 * (x1 - x0), yd - 0.004 * H), (x0 + 0.40 * (x1 - x0), yd - 0.06 * H), 2.5,
             (0.50, 0.34, 0.18))
        _seg(ctx, (x0 + 0.42 * (x1 - x0), yd - 0.006 * H), (x0 + 0.44 * (x1 - x0), yd - 0.06 * H), 2.5,
             (0.50, 0.34, 0.18))
        _seg(ctx, (x0 + 0.06 * (x1 - x0), yd), (x0 + 0.16 * (x1 - x0), yd + 0.02 * H), 1.5,
             (0.35, 0.25, 0.12), outline=False)


# ---------------------------------------------------------------- gần: bãi, tre, lau
def _bamboo(ctx, x, H, hf, n, P, t, ph):
    base = (GROUND + 0.01) * H
    stalk = _tint((0.34, 0.50, 0.22), P)
    for i in range(n):
        bx = x + (i - n / 2) * 0.012 * H
        h = hf * H * (0.8 + 0.3 * (i % 3) / 2)
        sway = 10 * math.sin(t * 1.2 + ph + i)
        top = (bx + sway, base - h)
        _shadow(ctx, bx, base, 0.012 * H, h, P, H, 1.0)
        _seg(ctx, (bx, base), top, 0.010 * H + 3, stalk)
        for k in range(1, 5):
            yy = base - h * k / 5
            _line(ctx, (bx + sway * k / 5 - 4, yy), (bx + sway * k / 5 + 4, yy), 1.5, (0.2, 0.3, 0.12, 1))
        for ang in (-55, -20, 15, 50):
            a = math.radians(ang)
            p2 = (top[0] + math.sin(a) * 0.12 * H, top[1] + math.cos(a) * 0.12 * H + 0.02 * H)
            _seg(ctx, top, p2, 3, shade(stalk, 1.15))


def _near(ctx, W, H, t, P, off):
    g = cairo.LinearGradient(0, GROUND * H, 0, H)
    g.add_color_stop_rgb(0, *_tint((0.52, 0.44, 0.28), P))
    g.add_color_stop_rgb(1, *_tint((0.34, 0.26, 0.16), P))
    ctx.rectangle(0, GROUND * H, W, H - GROUND * H); ctx.set_source(g); ctx.fill()
    # mép bờ cắt giấy có viền
    _poly(ctx, [(0, GROUND * H), (W, GROUND * H), (W, (GROUND + 0.02) * H), (0, (GROUND + 0.02) * H)],
          _tint((0.40, 0.32, 0.20), P), lw=2)
    for fx, fy, r in PEBBLES:
        x = (fx * W) % W
        yy = (GROUND + 0.04 + fy * 0.07) * H
        if 0.14 * W < x < 0.86 * W:
            continue
        _circle(ctx, x, yy, r, shade((0.55, 0.50, 0.42), 0.85 + 0.3 * fy), lw=1.2)
    for fx, hf, n in BAMBOO:
        for x in _xs(fx, W, off):
            if x < 0.14 * W or x > 0.86 * W:
                _bamboo(ctx, x, H, hf, n, P, t, fx * 7)
    for fx, hf in REEDS:
        for x in _xs(fx, W, off):
            if x < 0.14 * W or x > 0.86 * W:
                for i in range(5):
                    xx = x + (i - 2) * 9
                    h = hf * H * (0.7 + 0.1 * i)
                    sw = 6 * math.sin(t * 1.5 + i + fx)
                    _seg(ctx, (xx, GROUND * H + 4), (xx + sw, GROUND * H - h), 3, _tint((0.50, 0.55, 0.30), P))
                    _circle(ctx, xx + sw, GROUND * H - h, 3, _tint((0.45, 0.32, 0.18), P), lw=1)


# ---------------------------------------------------------------- API
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh Sông Hóa Giang. layer: sky|far|mid|near|all. tod: dawn|morning|noon|dusk|night."""
    P = _p(tod)
    layers = ("sky", "far", "mid", "near") if layer == "all" else (layer,)
    for L in layers:
        if L == "sky":
            _sky(ctx, W, H, t, P)
        elif L == "far":
            _far(ctx, W, H, P, _off(cam_x, W, 0.05))
        elif L == "mid":
            _mid(ctx, W, H, t, P, _off(cam_x, W, 0.25))
        elif L == "near":
            _near(ctx, W, H, t, P, _off(cam_x, W, 1.0))
