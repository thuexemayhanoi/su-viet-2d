# -*- coding: utf-8 -*-
"""BC47 - Sông Hóa Giang (phim P31, bối cảnh 'Lời thề').
Cắt giấy 2D bằng cairo: trời, núi karst xa, làng nhà sàn và bến bên sông, bờ bùn, bãi và tre-lau gần.
Lớp near chừa trống khoảng 40-90% chiều cao ở giữa cho nhân vật đứng."""
import math
import random
import cairo
from engine.rig import OUTLINE, mix, shade, hex2rgb, _poly, _circle, _seg

META = {"id": "BC47", "ten": "Sông Hóa Giang", "layers": ["sky", "far", "mid", "near"]}

HZ = 0.56           # đường chân trời (tỉ lệ H)
WT, WB = 0.60, 0.84  # vùng nước sông
SHORE = 0.90         # mép bờ bùn (dưới nước)
GROUND = 0.90        # mặt bãi gần (trùng mép bờ để không hở)
PER_K = 2.0
PPM = 20.0

PAL = {
    "dawn": dict(top=(0.28, 0.34, 0.52), bot=(0.99, 0.72, 0.50), sun=(0.18, 0.52), sun_col=(1.0, 0.80, 0.50),
                 sun_r=0.045, amb=(1.0, 0.70, 0.45), amb_k=0.16, shadow=2.0, alpha=0.40,
                 water=(0.62, 0.55, 0.55), mist=(1.0, 0.86, 0.72), cloud=(1.0, 0.85, 0.75), lit=0.30),
    "morning": dict(top=(0.42, 0.66, 0.90), bot=(0.88, 0.94, 0.98), sun=(0.30, 0.28), sun_col=(1, 0.97, 0.85),
                    sun_r=0.04, amb=(1, 0.98, 0.9), amb_k=0.06, shadow=1.4, alpha=0.42,
                    water=(0.45, 0.66, 0.74), mist=(0.95, 0.97, 1.0), cloud=(1, 1, 1), lit=0.22),
    "noon": dict(top=(0.36, 0.62, 0.92), bot=(0.82, 0.92, 1.0), sun=(0.50, 0.08), sun_col=(1, 1, 0.95),
                 sun_r=0.035, amb=(1, 1, 1), amb_k=0.0, shadow=0.5, alpha=0.45,
                 water=(0.38, 0.62, 0.72), mist=(0.95, 0.98, 1.0), cloud=(1, 1, 1), lit=0.15),
    "dusk": dict(top=(0.20, 0.20, 0.40), bot=(0.96, 0.46, 0.26), sun=(0.82, 0.54), sun_col=(1, 0.55, 0.30),
                 sun_r=0.05, amb=(1, 0.5, 0.3), amb_k=0.18, shadow=2.6, alpha=0.40,
                 water=(0.45, 0.33, 0.42), mist=(0.90, 0.55, 0.45), cloud=(1, 0.7, 0.5), lit=0.30),
    "night": dict(top=(0.03, 0.04, 0.10), bot=(0.12, 0.15, 0.26), sun=(0.72, 0.22), sun_col=(0.88, 0.92, 1.0),
                  sun_r=0.03, amb=(0.4, 0.5, 0.8), amb_k=0.45, shadow=0.6, alpha=0.20,
                  water=(0.08, 0.12, 0.20), mist=(0.30, 0.35, 0.50), cloud=(0.40, 0.45, 0.60), lit=0.08),
}

# Bố cục cố định (hạt giống cố định)
_R = random.Random(31)
FAR = [(_R.random(), 0.20 + 0.12 * _R.random(), 0.06 + 0.04 * _R.random()) for _ in range(14)]
HOUSES = [(_R.random(), 0.8 + 0.4 * _R.random()) for _ in range(7)]
TREES = [(_R.random(), 1.0 + 0.5 * _R.random()) for _ in range(8)]
BOATS = [(_R.random(), 0.15 + 0.7 * _R.random()) for _ in range(3)]
CLOUDS = [(_R.random(), 0.12 + 0.2 * _R.random(), 0.10 + 0.05 * _R.random(), 0.02 + 0.01 * _R.random())
          for _ in range(6)]
BAMBOO = [(_R.random(), 0.42 + 0.3 * _R.random(), _R.randint(4, 6)) for _ in range(8)]
REEDS = [(_R.random(), 0.03 + 0.03 * _R.random()) for _ in range(10)]
PEBBLES = [(_R.random(), _R.random(), 2 + 3 * _R.random()) for _ in range(22)]
GLINTS = [(_R.random(), _R.random(), 0.02 + 0.04 * _R.random()) for _ in range(30)]
DOCK_X0, DOCK_LEN = 0.035, 0.24


def _p(tod):
    return PAL.get(tod, PAL["morning"])


def _tint(c, P):
    return mix(c, P["amb"], P["amb_k"])


def _off(cam_x, W, f):
    return (cam_x * (W / PPM) * f) % (PER_K * W)


def _xs(fx, W, off):
    """Bản sao màn hình của phần tử lặp, đã lọc theo khung (cull)."""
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
    """True nếu mặt sáng bên trái (nguồn sáng ở trái)."""
    return P["sun"][0] < 0.5


def _shadow(ctx, x, yb, w, h, P, H, k=1.0):
    """Bóng đổ trên đất/nước, kéo về phía ngược nguồn sáng."""
    dx = (1 if _sun_side(P) else -1) * P["shadow"] * h * 0.5
    ctx.set_source_rgba(0.04, 0.03, 0.02, P["alpha"] * k)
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
    rg = R * 5
    # quầng sáng chỉ vẽ trong hộp quanh mặt trời
    glow = cairo.RadialGradient(sx, sy, 0, sx, sy, rg)
    glow.add_color_stop_rgba(0, *P["sun_col"], 0.5)
    glow.add_color_stop_rgba(0.4, *P["sun_col"], 0.12)
    glow.add_color_stop_rgba(1, *P["sun_col"], 0.0)
    ctx.rectangle(sx - rg, sy - rg, 2 * rg, 2 * rg); ctx.set_source(glow); ctx.fill()
    _circle(ctx, sx, sy, R, P["sun_col"], outline=False)
    cc = P["cloud"]
    for fx, fy, rw, rh in CLOUDS:
        x = (fx * W + t * 10) % W
        y = fy * H
        # mây: lớp đáy tối, lớp trên sáng hơn theo nguồn sáng
        ctx.save(); ctx.translate(x, y); ctx.scale(rw * W, rh * H)
        ctx.arc(0, 0, 1, 0, math.tau); ctx.restore()
        ctx.set_source_rgba(cc[0] * 0.9, cc[1] * 0.9, cc[2] * 0.95, 0.80); ctx.fill()
        ctx.save(); ctx.translate(x - 0.12 * rw * W, y - 0.25 * rh * H); ctx.scale(rw * W * 0.7, rh * H * 0.5)
        ctx.arc(0, 0, 1, 0, math.tau); ctx.restore()
        ctx.set_source_rgba(cc[0], cc[1], cc[2], 0.55); ctx.fill()


# ---------------------------------------------------------------- núi karst xa
def _karst(ctx, x, yb, w, h, P):
    top = yb - h
    base = _tint((0.36, 0.44, 0.40), P)
    dark = shade(base, 0.66)
    ctx.move_to(x - w, yb)
    ctx.curve_to(x - w * 1.05, yb - h * 0.5, x - w * 0.75, top + h * 0.12, x - w * 0.15, top)
    ctx.curve_to(x + w * 0.35, top + h * 0.02, x + w * 0.98, yb - h * 0.45, x + w, yb)
    ctx.close_path()
    _c = ctx.set_source_rgb
    _c(*dark); ctx.fill_preserve()
    lit_side = _sun_side(P)
    # vùng sáng: nửa phía nguồn sáng
    ctx.move_to(x - w, yb)
    ctx.curve_to(x - w * 1.05, yb - h * 0.5, x - w * 0.75, top + h * 0.12, x - w * 0.15, top)
    ctx.line_to(x - w * 0.02, yb); ctx.close_path()
    if lit_side:
        _c(*base); ctx.fill()
    else:
        ctx.new_path()
        ctx.move_to(x + w, yb)
        ctx.curve_to(x + w * 0.98, yb - h * 0.45, x + w * 0.35, top + h * 0.02, x - w * 0.15, top)
        ctx.line_to(x + w * 0.02, yb); ctx.close_path()
        _c(*base); ctx.fill()
    # vách đá: nếp nứt dọc
    _seg(ctx, (x + w * 0.1, top + h * 0.25), (x + w * 0.2, yb - h * 0.2), 1.2, shade(dark, 0.8), outline=False)


def _far(ctx, W, H, P, off):
    yb = HZ * H
    for fx, hf, wf in FAR:
        for x in _xs(fx, W, off):
            _karst(ctx, x, yb, wf * H, hf * H, P)
    g = cairo.LinearGradient(0, (HZ - 0.12) * H, 0, (HZ + 0.05) * H)
    m = P["mist"]
    g.add_color_stop_rgba(0, *m, 0.0)
    g.add_color_stop_rgba(0.5, *m, 0.6)
    g.add_color_stop_rgba(1, *m, 0.0)
    ctx.rectangle(0, (HZ - 0.12) * H, W, 0.17 * H); ctx.set_source(g); ctx.fill()


# ---------------------------------------------------------------- làng nhà sàn
def _house(ctx, x, yb, s, P, H):
    w, wh = 0.9 * s, 0.40 * s
    fl = yb - 0.26 * s                      # sàn nhà
    _shadow(ctx, x, yb + 0.008 * H, w * 1.1, wh, P, H, 0.7)
    # cọc sàn xuống nước
    for dx in (-w / 2 + 4, -w / 6, w / 6, w / 2 - 4):
        _seg(ctx, (x + dx, fl + 4), (x + dx, yb + 0.02 * H), 3, (0.28, 0.20, 0.12))
    wall = _tint((0.64, 0.50, 0.30), P)
    _poly(ctx, [(x - w / 2, fl), (x + w / 2, fl), (x + w / 2, fl - wh), (x - w / 2, fl - wh)], wall, lw=1.6)
    # ván tường và bóng mặt tối
    for i in range(1, 4):
        xx = x - w / 2 + i * w / 4
        _line(ctx, (xx, fl - wh + 2), (xx, fl - 2), 1, (0.30, 0.20, 0.10, 0.7))
    dark_x = (x + w * 0.22, x + w / 2) if not _sun_side(P) else (x - w / 2, x - w * 0.22)
    _poly(ctx, [(dark_x[0], fl), (dark_x[1], fl), (dark_x[1], fl - wh), (dark_x[0], fl - wh)],
          shade(wall, 0.7), outline=False)
    # cửa và cửa sổ
    _poly(ctx, [(x - w * 0.12, fl), (x + w * 0.08, fl), (x + w * 0.08, fl - wh * 0.6), (x - w * 0.12, fl - wh * 0.6)],
          (0.18, 0.12, 0.08), lw=1)
    _poly(ctx, [(x + w * 0.22, fl - wh * 0.7), (x + w * 0.38, fl - wh * 0.7), (x + w * 0.38, fl - wh * 0.4),
                (x + w * 0.22, fl - wh * 0.4)], _tint((1.0, 0.85, 0.5), P), lw=1)
    # mái lợp lá, đầu hồi cong
    roof = _tint((0.50, 0.38, 0.20), P)
    rh = 0.34 * s
    ry = fl - wh
    _poly(ctx, [(x - w * 0.78, ry + 2), (x - w * 0.5, ry - rh * 0.35), (x + w * 0.5, ry - rh * 0.35),
                (x + w * 0.78, ry + 2), (x + w * 0.4, ry - rh), (x - w * 0.4, ry - rh)], roof, lw=1.8)
    _line(ctx, (x - w * 0.36, ry - rh + 2), (x + w * 0.36, ry - rh + 2), 2, (*mix(roof, (1, 1, 0.9), 0.35), 1))


def _tree(ctx, x, yb, s, P, H, t):
    _shadow(ctx, x, yb, 0.7 * s, 1.0 * s, P, H, 0.9)
    trunk = _tint((0.30, 0.22, 0.14), P)
    ctx.move_to(x - 0.05 * s, yb); ctx.line_to(x + 0.05 * s, yb)
    ctx.line_to(x + 0.03 * s, yb - 0.7 * s); ctx.line_to(x - 0.03 * s, yb - 0.7 * s); ctx.close_path()
    ctx.set_source_rgb(*trunk); ctx.fill()
    _seg(ctx, (x, yb - 0.5 * s), (x - 0.2 * s, yb - 0.85 * s), 0.05 * s + 2, trunk, outline=False)
    _seg(ctx, (x, yb - 0.55 * s), (x + 0.22 * s, yb - 0.9 * s), 0.05 * s + 2, trunk, outline=False)
    dark = _tint((0.14, 0.28, 0.16), P)
    mid = _tint((0.24, 0.40, 0.22), P)
    light = _tint((0.40, 0.56, 0.30), P)
    sway = 2 * math.sin(t * 0.8 + x)
    blobs = ((-0.35, -0.95, 0.40), (0.30, -0.92, 0.38), (0.0, -1.22, 0.44), (-0.1, -0.68, 0.34), (0.40, -0.6, 0.28))
    for dx, dy, r in blobs:           # bóng tối đổ khối
        _circle(ctx, x + dx * s + sway, yb + dy * s, r * s, dark, lw=2.0)
    for dx, dy, r in blobs:           # lớp giữa lệch về phía nguồn sáng
        sd = -0.06 if _sun_side(P) else 0.06
        _circle(ctx, x + (dx + sd) * s + sway, yb + (dy - 0.05) * s, r * s * 0.8, mid, outline=False)
    for dx, dy, r in ((-0.22, -1.12, 0.22), (0.12, -1.02, 0.18), (-0.36, -0.98, 0.12)):
        _circle(ctx, x + dx * s + sway, yb + dy * s, r * s, light, outline=False)


def _boat(ctx, x, y, s, P, H):
    _shadow(ctx, x, y + 0.01 * H, s, 0.2 * s, P, H, 0.6)
    wood = _tint((0.42, 0.28, 0.16), P)
    _poly(ctx, [(x - 0.5 * s, y - 0.12 * s), (x + 0.5 * s, y - 0.12 * s), (x + 0.36 * s, y + 0.08 * s),
                (x - 0.36 * s, y + 0.08 * s)], wood, lw=2)
    _seg(ctx, (x - 0.02 * s, y - 0.12 * s), (x - 0.02 * s, y - 0.9 * s), 2.5, wood)
    _poly(ctx, [(x - 0.02 * s, y - 0.9 * s), (x + 0.36 * s, y - 0.5 * s), (x - 0.02 * s, y - 0.45 * s)],
          _tint((0.92, 0.88, 0.78), P), lw=1.5)


def _mid(ctx, W, H, t, P, off):
    top = P["water"]
    # nước
    g = cairo.LinearGradient(0, WT * H, 0, WB * H)
    g.add_color_stop_rgb(0, *mix(top, P["bot"], 0.25))
    g.add_color_stop_rgb(0.5, *top)
    g.add_color_stop_rgb(1, *shade(top, 0.6))
    ctx.rectangle(0, WT * H, W, (WB - WT) * H); ctx.set_source(g); ctx.fill()
    # bờ bùn nối nước với bãi (không hở)
    mud = _tint((0.44, 0.36, 0.22), P)
    gm = cairo.LinearGradient(0, WB * H, 0, SHORE * H + 2)
    gm.add_color_stop_rgb(0, *shade(top, 0.7))
    gm.add_color_stop_rgb(1, *mud)
    ctx.rectangle(0, WB * H, W, (SHORE - WB) * H + 2); ctx.set_source(gm); ctx.fill()
    # bờ xa và ruộng
    _poly(ctx, [(0, (WT - 0.035) * H), (W, (WT - 0.035) * H), (W, WT * H), (0, WT * H)],
          _tint((0.40, 0.46, 0.26), P), outline=False)
    _poly(ctx, [(0, (WT - 0.02) * H), (W, (WT - 0.02) * H), (W, WT * H), (0, WT * H)],
          _tint((0.70, 0.66, 0.30), P), outline=False)
    for fx, sc in HOUSES:
        for x in _xs(fx, W, off):
            _house(ctx, x, (WT - 0.012) * H, 0.07 * H * sc, P, H)
    for fx, sc in TREES:
        for x in _xs(fx, W, off):
            _tree(ctx, x, (WT - 0.015) * H, 0.11 * H * sc, P, H, t)
    # phản chiếu mặt trời trên nước
    sx = P["sun"][0] * W
    for fx, fy, ln in GLINTS:
        yy = (WT + fy * (WB - WT)) * H
        xx = (fx * W + t * (14 + 18 * fy)) % W
        k = 0.22 + 0.2 * math.sin(t * 2 + fx * 9)
        if abs(xx - sx) < 0.18 * W:
            k += 0.25
        _line(ctx, (xx, yy), (xx + ln * W, yy), 2 + 2 * fy, (1, 0.95, 0.8, k))
    _dock(ctx, W, H, P, off)
    for fx, dfr in BOATS:
        y = (WT + (0.25 + 0.5 * dfr) * (WB - WT)) * H
        s = H * 0.055 * (0.8 + 0.4 * dfr)
        for x in _xs(fx, W, off * 0.0):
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
        for i in range(1, 8):
            xx = x0 + i * (x1 - x0) / 8
            _line(ctx, (xx, yd + 1), (xx, yd + 0.018 * H - 1), 1, (0.25, 0.16, 0.08, 0.8))
        # đạo cụ: giỏ tre, cuộn dây, mái chèo gác bến
        bx = x0 + 0.7 * (x1 - x0)
        _poly(ctx, [(bx - 0.012 * W, yd - 0.030 * H), (bx + 0.012 * W, yd - 0.030 * H),
                    (bx + 0.009 * W, yd), (bx - 0.009 * W, yd)], (0.62, 0.50, 0.28), lw=1.5)
        _line(ctx, (bx - 0.012 * W, yd - 0.022 * H), (bx + 0.012 * W, yd - 0.022 * H), 1, (0.35, 0.25, 0.12, 0.9))
        _circle(ctx, x0 + 0.12 * (x1 - x0), yd - 0.006 * H, 0.008 * H, (0.55, 0.42, 0.22), lw=1.2)
        _seg(ctx, (x0 + 0.2 * (x1 - x0), yd - 0.008 * H), (x0 + 0.32 * (x1 - x0), yd + 0.012 * H), 2.5,
             (0.50, 0.34, 0.18))
        _seg(ctx, (x0 + 0.02 * (x1 - x0), yd - 0.004 * H), (x0 + 0.12 * (x1 - x0), yd - 0.04 * H), 2.5,
             (0.50, 0.34, 0.18))


# ---------------------------------------------------------------- gần: bãi, tre, lau
def _bamboo(ctx, x, H, hf, n, P, t, ph):
    base = (GROUND + 0.01) * H
    stalk = _tint((0.34, 0.50, 0.22), P)
    for i in range(n):
        bx = x + (i - n / 2) * 0.012 * H
        h = hf * H * (0.8 + 0.3 * (i % 3) / 2)
        sway = 10 * math.sin(t * 1.2 + ph + i)
        top = (bx + sway, base - h)
        _shadow(ctx, bx, base, 0.012 * H, h, P, H, 0.9)
        _seg(ctx, (bx, base), top, 0.010 * H + 3, stalk)
        for k in range(1, 5):
            yy = base - h * k / 5
            _line(ctx, (bx + sway * k / 5 - 4, yy), (bx + sway * k / 5 + 4, yy), 1.5, (0.2, 0.3, 0.12, 1))
        for ang in (-55, -20, 15, 50):
            a = math.radians(ang)
            p2 = (top[0] + math.sin(a) * 0.12 * H, top[1] + math.cos(a) * 0.12 * H + 0.02 * H)
            _seg(ctx, top, p2, 3, shade(stalk, 1.15), outline=False)


def _near(ctx, W, H, t, P, off):
    g = cairo.LinearGradient(0, GROUND * H, 0, H)
    g.add_color_stop_rgb(0, *_tint((0.52, 0.44, 0.28), P))
    g.add_color_stop_rgb(1, *_tint((0.34, 0.26, 0.16), P))
    ctx.rectangle(0, GROUND * H, W, H - GROUND * H); ctx.set_source(g); ctx.fill()
    for fx, fy, r in PEBBLES:
        x = (fx * W) % W
        yy = (GROUND + 0.02 + fy * 0.09) * H
        if 0.14 * W < x < 0.86 * W:
            continue
        _circle(ctx, x, yy, r, shade((0.55, 0.50, 0.42), 0.85 + 0.3 * fy), lw=1)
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
