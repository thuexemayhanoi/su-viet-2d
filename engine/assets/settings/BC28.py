# -*- coding: utf-8 -*-
"""BC28 - Thành Liêm Châu (bản sửa 2). Bối cảnh cắt giấy 2D, vẽ bằng cairo.

Bố cục: trời -> núi xa (thị sai 5%) -> thành đất, tháp, kho, cổng, đạo cụ (thị sai 25%)
-> cây viền, cỏ và tàn lửa (thị sai 100%). Mọi khối có viền nâu, mặt tối đổ khối.
Không chữ Latin, không máu me. Cờ quân Trần từ KIT K15, không chữ."""
import math
import random
import cairo
from engine.rig import _poly, _circle, _seg, hex2rgb, shade, mix, OUTLINE

META = {"id": "BC28", "ten": "Thành Liêm Châu", "layers": ["sky", "far", "mid", "near"]}
KIT = {"mau_co": hex2rgb("#B71C1C"), "mau_vien": hex2rgb("#FFC107"), "mau_giap": hex2rgb("#5D4037")}

PX_PER_M = 6.0
FACTOR = {"far": 0.05, "mid": 0.25, "near": 1.0}
GROUND = 0.70
RIDGE = 0.56
PERIOD = 1.6

_RNG = random.Random(2801)
STARS = [(_RNG.random(), _RNG.random() * 0.5, 0.6 + _RNG.random() * 1.4, _RNG.random() * 6.28) for _ in range(40)]
EMBERS = [(_RNG.random(), _RNG.random(), 0.4 + _RNG.random() * 0.8) for _ in range(14)]
GRASS = [(_RNG.random(), 0.8 + _RNG.random() * 0.4) for _ in range(50)]
TUFTS = [(_RNG.random(), _RNG.random()) for _ in range(30)]

TOD = {
    "dawn":    dict(top=(0.20, 0.22, 0.38), bot=(0.92, 0.55, 0.38), amb=0.70, tint=(0.95, 0.70, 0.60),
                    sun=(0.12, 0.62), sunc=(1.0, 0.66, 0.40), shadow=0.22, stars=0.25, moon=False, fire=0.5),
    "morning": dict(top=(0.45, 0.66, 0.86), bot=(0.90, 0.90, 0.80), amb=1.0, tint=(1, 1, 1),
                    sun=(0.18, 0.30), sunc=(1, 0.95, 0.80), shadow=0.45, stars=0.0, moon=False, fire=0.3),
    "noon":    dict(top=(0.40, 0.66, 0.92), bot=(0.85, 0.93, 0.98), amb=1.05, tint=(1, 1, 1),
                    sun=(0.50, 0.08), sunc=(1, 1, 0.92), shadow=0.12, stars=0.0, moon=False, fire=0.25),
    "dusk":    dict(top=(0.22, 0.18, 0.36), bot=(0.90, 0.42, 0.22), amb=0.62, tint=(0.9, 0.6, 0.5),
                    sun=(0.86, 0.66), sunc=(1, 0.5, 0.25), shadow=0.6, stars=0.3, moon=False, fire=0.6),
    "night":   dict(top=(0.03, 0.04, 0.10), bot=(0.12, 0.12, 0.22), amb=0.42, tint=(0.45, 0.5, 0.75),
                    sun=(0.78, 0.20), sunc=(0.85, 0.90, 1.0), shadow=0.35, stars=1.0, moon=True, fire=1.0),
}


# ---------------------------------------------------------------- ánh sáng & tiện ích
def _lit(rgb, L, fire=0.0):
    c = [min(1.0, rgb[i] * L["tint"][i] * L["amb"]) for i in range(3)]
    if fire > 0:
        c = [min(1.0, v) for v in mix(tuple(c), (1.0, 0.55, 0.20), 0.22 * fire * L["fire"])]
    return tuple(c)


def _fill(ctx, pts, rgb, a=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.fill()


def _rim(ctx, pts, L, rgb_lit):
    """Viền sáng mỏng ở cạnh đón mặt trời (cạnh trên-trái khi mặt trời ở trái)."""
    a = 0.55 * (1.0 - abs(L["sun"][0] - 0.5)) * L["amb"]
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.set_source_rgba(rgb_lit[0], rgb_lit[1], rgb_lit[2], a)
    ctx.set_line_width(1.2)
    ctx.stroke()


def _box(ctx, x0, x1, yb, yt, rgb, L):
    """Khối hộp: mặt chính sáng, mặt bên phía xa mặt trời tối, có viền nâu và rim light."""
    side = 0.68 if L["sun"][0] < 0.5 else 0.82
    lit_side = L["sun"][0] < 0.5
    sx = x1 + 11 if lit_side else x0 - 11
    edge_x = x1 if lit_side else x0
    _poly(ctx, [(edge_x, yb), (edge_x, yt), (sx, yt + 5), (sx, yb - 3)], shade(rgb, side), lw=2)
    _poly(ctx, [(x0, yb), (x1, yb), (x1, yt), (x0, yt)], rgb, lw=2.2)
    _seg(ctx, (x0 + 2, yt + 2), (x1 - 2, yt + 2), 1.2, mix(rgb, (1, 1, 0.9), 0.35), outline=False)


def _cast(ctx, x, yb, w, h, L):
    """Bóng đổ dài theo hướng mặt trời, cộng bóng tiếp xúc đậm dưới chân."""
    sdx = -(L["sun"][0] - 0.5) * 2.0 * L["shadow"] * h
    _fill(ctx, [(x - w / 2, yb), (x + w / 2, yb), (x + w / 2 + sdx, yb + 9), (x - w / 2 + sdx, yb + 9)],
          (0.04, 0.03, 0.02), 0.36)
    _fill(ctx, [(x - w * 0.6, yb - 2), (x + w * 0.6, yb - 2), (x + w * 0.6, yb + 5), (x - w * 0.6, yb + 5)],
          (0.04, 0.03, 0.02), 0.5)


def _glow(ctx, x, y, r, rgb, a):
    if a <= 0.01:
        return
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, rgb[0], rgb[1], rgb[2], a)
    g.add_color_stop_rgba(1, rgb[0], rgb[1], rgb[2], 0.0)
    ctx.set_source(g)
    ctx.arc(x, y, r, 0, math.tau)
    ctx.fill()


def _flame(ctx, x, yb, t, s, seed):
    for i in range(3):
        hgt = (30 + 10 * math.sin(t * 9 + i * 1.7 + seed)) * s
        dx = (i - 1) * 10 * s
        _poly(ctx, [(x + dx - 8 * s, yb), (x + dx + 8 * s, yb), (x + dx + 2 * math.sin(t * 7 + i), yb - hgt)],
              (1.0, 0.45 + 0.1 * i, 0.08), outline=False)
        _poly(ctx, [(x + dx - 4 * s, yb), (x + dx + 4 * s, yb), (x + dx, yb - hgt * 0.6)],
              (1.0, 0.9, 0.35), outline=False)


def _smoke(ctx, x, y, t, s, L):
    col = _lit((0.30, 0.30, 0.33), L, 0.3)
    for i in range(2):
        k = (t * 0.15 + i * 0.5) % 1.0
        _circle(ctx, x + math.sin(t * 0.7 + i) * 10 + k * 20, y - k * 140 * s,
                (10 + i * 6) * s * (0.6 + k), col, outline=False)


# ---------------------------------------------------------------- trời
def draw_sky(ctx, W, H, L, t):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *L["top"])
    g.add_color_stop_rgb(1, *L["bot"])
    ctx.set_source(g)
    ctx.paint()
    if L["stars"] > 0:
        for fx, fy, r, ph in STARS:
            ctx.set_source_rgba(1, 0.97, 0.9, L["stars"] * (0.55 + 0.45 * math.sin(t * 2.0 + ph)))
            ctx.arc(fx * W, fy * H, r, 0, math.tau)
            ctx.fill()
    sx, sy = L["sun"][0] * W, L["sun"][1] * H
    if L["moon"]:
        _glow(ctx, sx, sy, 90, L["sunc"], 0.35)
        _circle(ctx, sx, sy, 24, (0.92, 0.93, 0.85), outline=False)
        _circle(ctx, sx + 7, sy - 5, 5, (0.80, 0.82, 0.74), outline=False)
    else:
        _glow(ctx, sx, sy, 110, L["sunc"], 0.45)
        _circle(ctx, sx, sy, 22, L["sunc"], outline=False)


# ---------------------------------------------------------------- núi xa
def _ridge_h(u):
    return (60 * (0.5 + 0.5 * math.sin(3 * u + 0.7)) + 35 * (0.5 + 0.5 * math.sin(7 * u + 2.1))
            + 18 * (0.5 + 0.5 * math.sin(13 * u)))


def draw_far(ctx, W, H, L, dx, t):
    P = W * PERIOD
    base = 0.60 * H
    pts = [(-40, H)] + [(x, base - _ridge_h(math.tau * (x - dx) / P)) for x in range(-40, W + 41, 32)] + [(W + 40, H)]
    _fill(ctx, pts, _lit((0.22, 0.26, 0.34), L))
    pts = [(-40, H)] + [(x, base + 30 - 0.5 * _ridge_h(math.tau * (x - dx * 0.6) / P + 1.3))
                        for x in range(-40, W + 41, 32)] + [(W + 40, H)]
    _fill(ctx, pts, _lit((0.30, 0.32, 0.40), L, 0.1), 0.9)


# ---------------------------------------------------------------- thành (mid)
def _stake_row(ctx, W, H, L, dx):
    top = RIDGE * H
    wood = _lit((0.38, 0.26, 0.14), L, 0.3)
    step = 22
    off = dx % step
    for i in range(-2, int(W / step) + 3):
        x = i * step + off
        h = 26 + 8 * math.sin(i * 1.9)
        _seg(ctx, (x, top + 4), (x + 2 * math.sin(i), top - h), 4, wood)


def _tower(ctx, x, yb, L, t, fk):
    stone = _lit((0.50, 0.46, 0.42), L, fk)
    wood = _lit((0.42, 0.28, 0.16), L, fk)
    roof = _lit((0.20, 0.18, 0.17), L, fk)
    w, h = 70, 200
    _cast(ctx, x, yb, w, h, L)
    _box(ctx, x - w / 2, x + w / 2, yb, yb - h, stone, L)
    for r in range(1, 6):
        yy = yb - r * 34
        _seg(ctx, (x - w / 2 + 3, yy), (x + w / 2 - 3, yy), 1.5, shade(stone, 0.72), outline=False)
    for j in range(3):
        yy = yb - 40 - j * 48
        _poly(ctx, [(x - 12, yy), (x + 12, yy), (x + 12, yy + 20), (x - 12, yy + 20)], (0.12, 0.09, 0.07), lw=1.2)
    top = yb - h
    _poly(ctx, [(x - w / 2 - 12, top), (x + w / 2 + 12, top), (x + w / 2 + 12, top + 14), (x - w / 2 - 12, top + 14)],
          wood, lw=2)
    # mái hai tầng với đầu đao cong ở hai góc
    _poly(ctx, [(x - w / 2 - 22, top + 2), (x + w / 2 + 22, top + 2), (x + w / 2 + 10, top - 14),
                (x + 10, top - 36), (x - 10, top - 36), (x - w / 2 - 10, top - 14)], roof, lw=2.2)
    fx, fy = x + 6, top - 36
    _seg(ctx, (fx, fy), (fx, fy - 70), 3, wood)
    wv = math.sin(t * 3.0) * 5
    _poly(ctx, [(fx, fy - 70), (fx + 48, fy - 64 + wv), (fx + 44, fy - 44 - wv), (fx, fy - 42)],
          _lit(KIT["mau_co"], L, fk), lw=1.5)
    _circle(ctx, fx + 22, fy - 56, 4.5, _lit(KIT["mau_vien"], L, fk), outline=False)


def _granary(ctx, x, yb, L, t, fk):
    wall = _lit((0.52, 0.36, 0.20), L, fk)
    tile = _lit((0.22, 0.22, 0.25), L, fk)
    _cast(ctx, x, yb, 170, 90, L)
    _box(ctx, x - 75, x + 75, yb, yb - 80, wall, L)
    for i in range(1, 4):
        _seg(ctx, (x - 75 + i * 37.5, yb - 78), (x - 75 + i * 37.5, yb - 2), 1.5, shade(wall, 0.75), outline=False)
    _poly(ctx, [(x - 22, yb), (x + 22, yb), (x + 22, yb - 50), (x - 22, yb - 50)], (0.14, 0.09, 0.06), lw=1.5)
    _poly(ctx, [(x - 118, yb - 80), (x + 118, yb - 80), (x + 136, yb - 96), (x + 70, yb - 132),
                (x - 70, yb - 132), (x - 136, yb - 96)], tile, lw=2.2)
    _seg(ctx, (x - 70, yb - 132), (x + 70, yb - 132), 3, _lit((0.36, 0.34, 0.32), L, fk), outline=False)
    _smoke(ctx, x - 40, yb - 140, t, 1.0, L)


def _props(ctx, x, yb, L, fk):
    """Đạo cụ phía trước kho và cổng: xe đẩy, thùng gỗ, bao lúa, giá giáo. Kích thước đọc được."""
    wood = _lit((0.42, 0.28, 0.16), L, fk)
    iron = _lit((0.62, 0.62, 0.66), L, fk)
    sack = _lit((0.80, 0.72, 0.50), L, fk)
    # xe đẩy hai bánh
    _poly(ctx, [(x + 60, yb - 36), (x + 130, yb - 36), (x + 126, yb - 22), (x + 64, yb - 22)], wood, lw=2)
    _seg(ctx, (x + 130, yb - 28), (x + 170, yb - 16), 4, wood)
    _circle(ctx, x + 76, yb - 12, 12, (0.30, 0.20, 0.10), lw=2)
    _circle(ctx, x + 76, yb - 12, 3.5, wood, outline=False)
    # thùng gỗ đôi
    for bx in (-112, -88):
        _poly(ctx, [(x + bx, yb - 40), (x + bx + 22, yb - 40), (x + bx + 23, yb), (x + bx - 1, yb)], wood, lw=2)
        _seg(ctx, (x + bx, yb - 28), (x + bx + 22, yb - 28), 1.6, (0.2, 0.14, 0.08), outline=False)
    # bao lúa chồng hình tháp
    for bx, by in ((-150, 0), (-132, 0), (-141, -16), (-124, -4)):
        _circle(ctx, x + bx, yb + by - 9, 11, sack, lw=1.8)
    # giá giáo dựng nghiêng
    for i in range(3):
        gx = x + 170 + i * 9
        _seg(ctx, (gx, yb - 4), (gx - 6, yb - 92 - i * 4), 3, wood)
        _poly(ctx, [(gx - 6, yb - 92 - i * 4), (gx - 10, yb - 110 - i * 4), (gx - 2, yb - 100 - i * 4)], iron, lw=1.2)


def _gate(ctx, x, yb, L, fk):
    wood = _lit((0.35, 0.22, 0.12), L, fk)
    stone = _lit((0.46, 0.38, 0.30), L, fk)
    _cast(ctx, x, yb, 120, 150, L)
    _box(ctx, x - 60, x + 60, yb, yb - 150, stone, L)
    for r in range(1, 5):
        _seg(ctx, (x - 56, yb - r * 30), (x + 56, yb - r * 30), 1.2, shade(stone, 0.72), outline=False)
    _poly(ctx, [(x - 36, yb), (x - 36, yb - 100), (x + 36, yb - 100), (x + 36, yb)], (0.10, 0.07, 0.05), lw=2)
    _circle(ctx, x, yb - 100, 36, (0.10, 0.07, 0.05), outline=False)
    _poly(ctx, [(x - 30, yb), (x - 30, yb - 96), (x - 4, yb - 96), (x - 4, yb)], wood, lw=1.2)
    _poly(ctx, [(x + 4, yb), (x + 4, yb - 96), (x + 30, yb - 96), (x + 30, yb)], wood, lw=1.2)
    for dx in (-22, 22):
        _circle(ctx, x + dx, yb - 60, 2, _lit((0.6, 0.6, 0.6), L, fk), outline=False)
    for dx in (-30, 30):
        _poly(ctx, [(x + dx - 10, yb - 150), (x + dx + 10, yb - 150), (x + dx + 9, yb - 60), (x + dx, yb - 52),
                    (x + dx - 9, yb - 60)], _lit(KIT["mau_co"], L, fk), lw=1.5)
        _seg(ctx, (x + dx - 9, yb - 146), (x + dx + 9, yb - 146), 2, _lit(KIT["mau_vien"], L, fk), outline=False)
    # hai đuốc cắm hai bên cổng, lửa đặt đúng vị trí đuốc
    for dx in (-52, 52):
        _seg(ctx, (x + dx, yb - 4), (x + dx, yb - 40), 3, wood)
        _flame(ctx, x + dx, yb - 40, 0.0, 0.5, dx)


def draw_mid(ctx, W, H, L, dx, t):
    P = W * PERIOD
    yg, yr = GROUND * H, RIDGE * H
    _fill(ctx, [(-40, yg), (W + 40, yg), (W + 40, H), (-40, H)], _lit((0.30, 0.24, 0.17), L, 0.4))
    rampart = _lit((0.50, 0.40, 0.28), L, 0.5)
    _poly(ctx, [(-40, yg), (-40, yr + 8), (W * 0.25, yr), (W * 0.5, yr + 6), (W * 0.75, yr - 2),
                (W + 40, yr + 6), (W + 40, yg)], rampart, lw=2.5)
    for j in range(4):
        yy = yr + 24 + j * 22
        _seg(ctx, (-40, yy), (W + 40, yy + 2), 2, shade(rampart, 0.78), outline=False)
    _stake_row(ctx, W, H, L, dx)
    # chỉ vẽ các bản sao nằm trong khung hình (cull trước khi vẽ)
    for fx, kind in ((0.18, "tower"), (0.32, "granary"), (0.50, "gate"), (0.66, "granary"), (0.84, "tower")):
        for k in (-1, 0, 1):
            x = fx * P + dx + k * P
            if x < -300 or x > W + 300:
                continue
            if kind == "tower":
                _tower(ctx, x, yg + 8, L, t, 0.6)
            elif kind == "granary":
                _granary(ctx, x, yg + 10, L, t, 0.8)
                _props(ctx, x, yg + 10, L, 0.6)
            else:
                _gate(ctx, x, yg + 8, L, 0.6)


# ---------------------------------------------------------------- tiền cảnh (near)
def _tree(ctx, x, yb, s, L):
    trunk = _lit((0.25, 0.17, 0.10), L)
    leaf = _lit((0.16, 0.26, 0.14), L)
    hi = _lit((0.28, 0.42, 0.24), L)
    _cast(ctx, x, yb, 26 * s, 60 * s, L)
    _seg(ctx, (x, yb), (x + 4 * s, yb - 70 * s), 9 * s, trunk)
    # tán nhiều lớp: lớp sau tối, lớp trước sáng ở phía đón nắng
    for dx, dy, r in ((-30, -88, 30), (32, -92, 32), (0, -118, 36)):
        _circle(ctx, x + dx * s, yb + dy * s, r * s, shade(leaf, 0.8), lw=2)
    for dx, dy, r in ((0, -100, 40), (-6, -128, 28)):
        _circle(ctx, x + dx * s, yb + dy * s, r * s, leaf, lw=2)
        _circle(ctx, x + (dx - 10) * s, yb + (dy - 10) * s, r * s * 0.42, hi, outline=False)


def _bush(ctx, x, yb, s, L):
    leaf = _lit((0.20, 0.30, 0.16), L)
    _circle(ctx, x, yb - 20 * s, 26 * s, leaf, lw=2)
    _circle(ctx, x + 26 * s, yb - 12 * s, 20 * s, shade(leaf, 0.8), lw=2)


def draw_near(ctx, W, H, L, dx, t):
    # đường đất và điểm nhấn mặt đất ở tiền cảnh
    for fx, fy in TUFTS:
        y = H * (0.74 + fy * 0.25)
        x = (fx * W + dx * 0.9) % W
        _seg(ctx, (x, y), (x + 14, y), 1.6, shade((0.30, 0.24, 0.17), 0.8), outline=False)
    for x0, s, kind in ((0.02, 1.25, "tree"), (0.08, 0.8, "bush"), (0.95, 1.2, "tree"), (0.90, 0.75, "bush")):
        lo, hi = (-0.10 * W, 0.14 * W) if x0 < 0.5 else (0.86 * W, 1.10 * W)
        x = lo + ((x0 * W + dx - lo) % (hi - lo))
        yb = H * 1.02
        if kind == "tree":
            _tree(ctx, x, yb, s, L)
        else:
            _bush(ctx, x, yb, s, L)
    grass = _lit((0.22, 0.33, 0.16), L)
    for fx, h in GRASS:
        x = (fx * W + dx * 0.9) % W
        yb = H * 1.01
        _seg(ctx, (x, yb), (x + 6 * math.sin(t + fx * 9), yb - 26 * h), 2.5, grass, outline=False)
    for fx, fy, sp in EMBERS:
        y = H * (0.92 - ((fy + t * sp * 0.04) % 1.0) * 0.85)
        x = (fx * W + dx * 0.3 + math.sin(t * 1.3 + fy * 9) * 8) % W
        a = 0.35 + 0.5 * (1 - (y / H))
        _circle(ctx, x, y, 2.0 + sp, (1.0, 0.6, 0.15), outline=False)
        ctx.set_source_rgba(1.0, 0.75, 0.3, a * 0.5)
        ctx.arc(x, y, 5 + sp * 2, 0, math.tau)
        ctx.fill()


# ---------------------------------------------------------------- điểm vào
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC28. cam_x (m) tạo thị sai: far 5%, mid 25%, near 100%."""
    L = TOD.get(tod, TOD["night"])
    layers = ["sky", "far", "mid", "near"] if layer == "all" else [layer]

    def dx_of(name):
        return -cam_x * PX_PER_M * FACTOR.get(name, 0.0)

    ctx.save()
    for name in layers:
        if name == "sky":
            draw_sky(ctx, W, H, L, t)
        elif name == "far":
            draw_far(ctx, W, H, L, dx_of("far"), t)
        elif name == "mid":
            draw_mid(ctx, W, H, L, dx_of("mid"), t)
        elif name == "near":
            draw_near(ctx, W, H, L, dx_of("near"), t)
    ctx.restore()
