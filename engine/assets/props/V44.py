# -*- coding: utf-8 -*-
"""V44 - Cầu phao (pontoon bridge) kiểu cắt giấy 2D bằng cairo.

Gốc tọa độ = mặt nước ở giữa cầu. Hướng sang phải, y đi xuống.
100 đơn vị = 1,8 m. Cầu dài khoảng 19,7 m (1096 đơn vị).
state: normal (bắc cầu) | burning (cháy) | broken (đứt giữa, phao trôi).
Nguồn sáng chính: phía trên-trái (mặt trời buổi chiều).
Mọi bóng đổ dùng chung offset: lệch phải (+SHX) và xuống (+SHY).
"""
import math
import cairo
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix, OUTLINE

META = {
    "id": "V44", "ten": "Cầu phao", "length_m": 19.7, "kind": "prop",
    "engine_type": "pontoon", "phe": "Tống, Thanh", "thoi_ky": "1077, 1789",
    "dong_tac": "bắc, đứt", "states": ["normal", "burning", "broken"],
}

TAU = math.tau
N = 11
PITCH = 100
HULL_HW = 50
DECK_TOP, DECK_BOT = -26.0, -14.0
PIVOT_Y = -20.0
BANK_X = 552.0
SHX, SHY = 14.0, 5.0
LIGHT_RGB = (1.0, 0.96, 0.85)

WOOD = (0.50, 0.33, 0.19)
DECK = (0.66, 0.47, 0.28)
BAMBOO = (0.70, 0.64, 0.34)
ROPE = (0.52, 0.42, 0.26)
EARTH = (0.42, 0.32, 0.20)
GRASS = (0.36, 0.52, 0.24)
STONE = (0.55, 0.53, 0.49)
WATER = (0.27, 0.49, 0.60)
WATER_DK = (0.12, 0.26, 0.36)
SMOKE = (0.25, 0.24, 0.23)
FLAME_O = (1.0, 0.50, 0.10)
FLAME_Y = (1.0, 0.88, 0.35)
SCORCH = (0.09, 0.06, 0.04)
BLACK = (0.0, 0.0, 0.0)


def _rgba(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _fill(ctx, pts, rgb, a=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _rgba(ctx, rgb, a)
    ctx.fill()


def _rect(ctx, x0, y0, x1, y1, rgb, a=1.0):
    _fill(ctx, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], rgb, a)


def _ellipse(ctx, x, y, rx, ry, rgb, a):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _rgba(ctx, rgb, a)
    ctx.fill()


def _glow(ctx, x, y, r, rgb, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, rgb[0], rgb[1], rgb[2], a)
    g.add_color_stop_rgba(1, rgb[0], rgb[1], rgb[2], 0.0)
    ctx.arc(x, y, r, 0, TAU)
    ctx.set_source(g)
    ctx.fill()


def _enter(ctx, pivot, ang):
    ctx.save()
    ctx.translate(*pivot)
    ctx.rotate(ang)
    ctx.translate(-pivot[0], -pivot[1])


# ---------------------------------------------------------------- nước & bờ
def _water(ctx, ph):
    g = cairo.LinearGradient(0, 0, 0, 90)
    g.add_color_stop_rgb(0, *WATER)
    g.add_color_stop_rgb(1, *WATER_DK)
    ctx.rectangle(-800, 0, 1600, 90)
    ctx.set_source(g)
    ctx.fill()
    # gợn sóng: vệt sáng ngắn, lệch theo thời gian
    for k in range(12):
        x = -780 + ((k * 191 + ph * 300.0) % 1560.0)
        y = 10 + (k * 31) % 66
        ctx.move_to(x, y)
        ctx.line_to(x + 40, y)
        _rgba(ctx, LIGHT_RGB, 0.45)
        ctx.set_line_width(2.5)
        ctx.stroke()
    # vệt phản chiếu mặt trời ngay sát mặt nước
    _rect(ctx, -800, -1.5, 800, 1.0, LIGHT_RGB, 0.7)


def _bank(ctx, s):
    pts = [(-800, DECK_TOP), (-BANK_X, DECK_TOP), (-540, -4), (-526, 30), (-526, 90), (-800, 90)]
    _poly(ctx, [(s * x, y) for x, y in pts], EARTH, lw=2.5)
    # mặt đất sáng trên-trái, cỏ phủ mép
    _poly(ctx, [(s * -800, DECK_TOP), (s * -BANK_X, DECK_TOP),
                (s * -BANK_X, DECK_TOP + 9), (s * -800, DECK_TOP + 9)], GRASS, lw=2)
    _rect(ctx, min(s * -800, s * -BANK_X), DECK_TOP + 9, max(s * -800, s * -BANK_X),
          DECK_TOP + 14, shade(EARTH, 0.6), 0.7)
    # cọc gỗ đầu bờ
    for x in (-536, -518):
        _seg(ctx, (s * x, -2), (s * x, 46), 7, WOOD)
        _rect(ctx, s * x - 3, -2, s * x + 1, 46, LIGHT_RGB, 0.18)
    # đá neo: bóng tiếp xúc đậm, khối đá sáng trên-trái
    for x, w in ((-500, 28), (-468, 22)):
        sx = s * x
        _ellipse(ctx, sx + SHX, -3 + SHY * 0.5, w * 0.7, 3.5, BLACK, 0.40)
        _poly(ctx, [(sx - w / 2, -4), (sx + w / 2, -4), (sx + w / 2 - 3, -17), (sx - w / 2 + 3, -17)],
              shade(STONE, 1.08), lw=1.8)
        _rect(ctx, min(sx - w / 2 + 3, sx + w / 2 - 3), -16.5, max(sx - w / 2 + 3, sx + w / 2 - 3),
              -14, LIGHT_RGB, 0.35)
        _rect(ctx, sx + w / 6, -15, sx + w / 2 - 3, -4, shade(STONE, 0.7), 0.5)


# ---------------------------------------------------------------- phao
def _pontoon(ctx, cx, cy=0.0, rot=0.0, scorch=0.0):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(rot)
    # bóng tiếp xúc đậm dưới thân phao
    _ellipse(ctx, SHX * 0.6, 7 + SHY * 0.3, HULL_HW + 4, 4, BLACK, 0.40)
    top = [(-HULL_HW, -16), (HULL_HW, -16), (HULL_HW - 6, -6), (-HULL_HW + 6, -6)]
    side = [(-HULL_HW + 6, -6), (HULL_HW - 6, -6), (HULL_HW - 12, 5), (-HULL_HW + 12, 5)]
    _poly(ctx, side, shade(WOOD, 0.62))
    _poly(ctx, top, WOOD)
    # mặt trên sáng ở mép trên-trái
    _rect(ctx, -HULL_HW + 2, -16, HULL_HW - 2, -13.5, mix(WOOD, LIGHT_RGB, 0.45), 0.9)
    # vân gỗ thân phao
    for y in (-10.0,):
        _seg(ctx, (-HULL_HW + 10, y), (HULL_HW - 10, y), 0.9, shade(WOOD, 0.7), outline=False)
    # đinh tán và dây buộc
    for x in (-30, -10, 10, 30):
        _circle(ctx, x, -11, 1.3, shade(WOOD, 0.55), outline=False)
    for x in (-34, 34):
        _seg(ctx, (x, -16), (x + 5, 3), 2.0, ROPE, outline=False)
    # đường nước sẫm
    _rect(ctx, -HULL_HW + 10, 2, HULL_HW - 10, 5, WATER_DK, 0.55)
    if scorch > 0:
        _poly(ctx, top, SCORCH, outline=False)
        _rect(ctx, -HULL_HW, -16, HULL_HW, -6, SCORCH, 0.55 * scorch)
    ctx.restore()


def _anchors(ctx, cxs, ph):
    for i, cx in enumerate(cxs):
        sway = 3.0 * math.sin(TAU * ph + i * 0.7)
        _seg(ctx, (cx + 34, -6), (cx + 52 + sway, 56), 3.2, ROPE, outline=True)


# ---------------------------------------------------------------- mặt cầu
def _rails(ctx, x0, x1, dy, rgb, front):
    top_y = DECK_TOP - 30 + dy
    x = x0 + 10
    while x < x1 - 8:
        _seg(ctx, (x, DECK_TOP + dy), (x, top_y), 4.5, rgb, outline=front)
        if front:
            _circle(ctx, x, top_y - 1.5, 2.6, mix(rgb, LIGHT_RGB, 0.3), lw=1)
        x += 60
    _seg(ctx, (x0, top_y), (x1, top_y), 4, rgb, outline=front)
    # dây căng giữa các cọc
    pts = []
    for i in range(25):
        t = i / 24
        pts.append((x0 + (x1 - x0) * t, DECK_TOP - 16 + dy + 4 * (1 - (2 * t - 1) ** 2)))
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.set_line_width(2.2)
    _rgba(ctx, ROPE)
    ctx.stroke()


def _span_shadow(ctx, x0, x1, pivot, ang):
    _enter(ctx, pivot, ang)
    _rect(ctx, x0 + SHX, SHY - 5, x1 + SHX, SHY + 5, BLACK, 0.36)
    ctx.restore()


def _span(ctx, x0, x1, pivot, ang, burn, rails=True, sid=0):
    _enter(ctx, pivot, ang)
    if rails:
        _rails(ctx, x0, x1, -2.5, shade(BAMBOO, 0.62), False)
    # mặt ván: sáng trên, tối dưới
    g = cairo.LinearGradient(0, DECK_TOP, 0, DECK_BOT)
    g.add_color_stop_rgb(0, *mix(DECK, LIGHT_RGB, 0.40))
    g.add_color_stop_rgb(0.5, *DECK)
    g.add_color_stop_rgb(1, *shade(DECK, 0.55))
    ctx.rectangle(x0, DECK_TOP, x1 - x0, DECK_BOT - DECK_TOP)
    ctx.set_source(g)
    ctx.fill()
    ctx.rectangle(x0, DECK_TOP, x1 - x0, DECK_BOT - DECK_TOP)
    _rgba(ctx, OUTLINE)
    ctx.set_line_width(1.6)
    ctx.stroke()
    # khe ván
    x = x0 + 22
    while x < x1 - 4:
        _seg(ctx, (x, DECK_TOP + 2), (x, DECK_BOT), 1.4, shade(DECK, 0.5), outline=False)
        x += 22
    # vệt cháy: mép đen và lửa nhỏ, deterministic theo sid
    if burn:
        x = x0 + 30 + 17 * sid
        while x < x1 - 20:
            _ellipse(ctx, x, DECK_TOP + 6, 28, 7, SCORCH, 0.65)
            _ellipse(ctx, x + 6, DECK_TOP + 4, 12, 4, FLAME_O, 0.35)
            x += 150
    if rails:
        _rails(ctx, x0, x1, 0, BAMBOO, True)
    ctx.restore()


def _plank_debris(ctx, x, y, ang, ln):
    _ellipse(ctx, x + SHX, y + SHY + 3, ln * 0.5, 4, BLACK, 0.36)
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    _poly(ctx, [(-ln / 2, -7), (ln / 2, -7), (ln / 2, 1), (-ln / 2, 1)], DECK, lw=1.8)
    _rect(ctx, -ln / 2, -7, ln / 2, -5, LIGHT_RGB, 0.35)
    ctx.restore()


# ---------------------------------------------------------------- cờ, lửa, khói
def _flag(ctx, x, kit, ph):
    flag = hex2rgb(kit.get("mau_co", "#B71C1C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    top_y = -175.0
    _seg(ctx, (x, DECK_TOP), (x, top_y), 4.5, WOOD)
    _circle(ctx, x, top_y - 3, 3.2, trim, lw=1)
    w = 7 * math.sin(TAU * ph + x * 0.01)
    ctx.move_to(x + 2, top_y)
    ctx.curve_to(x + 25, top_y + w, x + 45, top_y - w, x + 70, top_y + w)
    ctx.line_to(x + 70, top_y + 46 + w)
    ctx.curve_to(x + 45, top_y + 46 - w, x + 25, top_y + 46 + w, x + 2, top_y + 46)
    ctx.close_path()
    _rgba(ctx, flag)
    ctx.fill_preserve()
    ctx.set_line_width(1.8)
    _rgba(ctx, OUTLINE)
    ctx.stroke()
    _seg(ctx, (x + 2, top_y + 3), (x + 66, top_y + 3 + w * 0.5), 4, trim, outline=False)


def _fire(ctx, x, y, s, ph, i):
    f = 0.5 + 0.5 * math.sin(TAU * ph * 2 + i * 1.7)
    _glow(ctx, x, y, 120 * s, FLAME_O, 0.40)
    _circle(ctx, x, y - 14 * f * s, 22 * s, FLAME_O, outline=False)
    _circle(ctx, x + 4, y - 8 * f * s, 13 * s, FLAME_Y, outline=False)
    _circle(ctx, x - 7, y - 5 * s, 10 * s, FLAME_O, outline=False)


def _smoke(ctx, x, ph):
    for k in range(5):
        t = (ph + k / 5.0) % 1.0
        px = x + 14 * math.sin(TAU * t * 1.5 + k) + 40 * t
        py = -40 - t * 140
        ctx.new_path()
        ctx.arc(px, py, 12 + 30 * t, 0, TAU)
        _rgba(ctx, SMOKE, 0.5 * (1 - t))
        ctx.fill()


# ---------------------------------------------------------------- vẽ chính
def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    ph = ph % 1.0
    burning = state == "burning"
    broken = state == "broken"
    ctx.save()

    _water(ctx, ph)
    _bank(ctx, 1)
    _bank(ctx, -1)

    cxs_all = [(i - N // 2) * PITCH for i in range(N)]
    keep = [i for i in range(N) if not (broken and i in (5, 6))]
    cxs = [cxs_all[i] for i in keep]
    scorch_idx = {2: 0.6, 3: 0.8, 4: 0.6} if burning else {}

    if burning:
        for fx in (-260.0, -40.0, 330.0):
            _glow(ctx, fx, 6, 170, FLAME_O, 0.22)

    for cx in cxs:
        _ellipse(ctx, cx + SHX, 4 + SHY * 0.4, 52, 6, BLACK, 0.36)

    if not broken:
        _span_shadow(ctx, -BANK_X, BANK_X, (0, PIVOT_Y), 0.0)
    else:
        _span_shadow(ctx, -BANK_X, -160, (-BANK_X, PIVOT_Y), 0.0)
        _span_shadow(ctx, -160, -52, (-160, PIVOT_Y), 0.30)
        _span_shadow(ctx, 160, 250, (250, PIVOT_Y), -0.30)
        _span_shadow(ctx, 250, BANK_X, (250, PIVOT_Y), 0.0)
        _plank_debris(ctx, 40, 12, 0.22, 90)
        _plank_debris(ctx, 150, 22, -0.30, 70)

    _anchors(ctx, cxs, ph)
    for i in keep:
        _pontoon(ctx, cxs_all[i], 0.0, 0.0, scorch_idx.get(i, 0.0))
    if broken:
        _pontoon(ctx, 14, 10, 0.22, 0.0)
        _pontoon(ctx, 112, 24, -0.30, 0.0)

    _flag(ctx, -660, kit, ph)
    _flag(ctx, 660, kit, ph)

    if not broken:
        _span(ctx, -BANK_X, BANK_X, (0, PIVOT_Y), 0.0, burning, sid=0)
    else:
        _span(ctx, -BANK_X, -160, (-BANK_X, PIVOT_Y), 0.0, burning, sid=0)
        _span(ctx, -160, -52, (-160, PIVOT_Y), 0.30, burning, rails=False, sid=1)
        _span(ctx, 160, 250, (250, PIVOT_Y), -0.30, burning, rails=False, sid=2)
        _span(ctx, 250, BANK_X, (250, PIVOT_Y), 0.0, burning, sid=3)

    if burning:
        fire_x = [-260.0, -40.0, 330.0]
        for i, fx in enumerate(fire_x):
            if broken and -60 < fx < 200:
                continue
            _fire(ctx, fx, DECK_TOP - 2, 1.2 + 0.15 * (i % 2), ph, i)
            _smoke(ctx, fx, (ph + i * 0.23) % 1.0)

    ctx.restore()
