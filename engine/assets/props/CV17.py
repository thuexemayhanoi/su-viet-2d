# -*- coding: utf-8 -*-
"""CV17 - Lâu thuyền phương Bắc (thuyền lầu nhiều tầng), vẽ bằng cairo theo kiểu cắt giấy.

Gốc tọa độ = mặt nước tại giữa thân thuyền. Hướng sang phải, y đi xuống.
100 đơn vị = 1,8 m. Thân dài khoảng 1110 đơn vị ≈ 20 m.
Thuyền thuộc phe phương Bắc nên dùng bảng màu cố định; tham số kit giữ để đồng bộ chữ ký.
Ánh sáng: một nguồn chính từ bên trái phía trên. Mép trái mmỗi khối có dải sáng,
mặt phải tối; bóng đổ hắt sang phải trên boong và bóng mờ dưới nước."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, OUTLINE, draw_human

TAU = math.tau
META = {"id": "CV17", "ten": "Lâu thuyền phương Bắc", "length_m": 20.0, "kind": "vehicle"}

WOOD_D = (0.30, 0.19, 0.10)
WOOD = (0.46, 0.31, 0.17)
WOOD_L = (0.66, 0.48, 0.29)
WALL = (0.88, 0.82, 0.68)
WALL_D = (0.66, 0.60, 0.48)
PILLAR = (0.55, 0.16, 0.12)
PILLAR_L = (0.76, 0.32, 0.22)
ROOF = (0.24, 0.29, 0.35)
ROOF_L = (0.42, 0.49, 0.55)
WIN = (0.10, 0.08, 0.07)
GLOW = (0.95, 0.62, 0.24)
FLAG = (0.12, 0.36, 0.35)
GOLD = (0.95, 0.78, 0.25)
ROPE = (0.82, 0.72, 0.50)
SHADOW = (0.0, 0.0, 0.0)
SEA = (0.10, 0.28, 0.34)
SEA_L = (0.62, 0.78, 0.80)
SACK = (0.78, 0.70, 0.48)

NORTH_KIT = {"mau_ao": "#2F4F6F", "mau_giap": "#6B5B45", "mau_vien": "#C9A227",
             "mau_da": "#D0A070", "mau_co": "#1F5F5B", "mu": "han_cap", "khien": "rattan_round"}

HULL = [(-520, -95), (560, -125), (535, -42), (470, 12), (-470, 14), (-515, -42)]
CREW = [(-455, "spear", 0.05), (-395, "crossbow", 0.35), (-335, "spear", 0.6),
        (315, "crossbow", 0.2), (375, "spear", 0.5), (430, "archer", 0.75), (490, "spear", 0.9)]


def _col(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def shade_c(rgb, k):
    return (min(1.0, rgb[0] * k), min(1.0, rgb[1] * k), min(1.0, rgb[2] * k))


def _deck_y(x):
    """Độ cao mặt boong tại hoành độ x (boong dốc theo thân)."""
    return -95 - (x + 520) * 30.0 / 1080.0


def _lit(ctx, x0, x1, yt, yb, dark=0.42, hi=0.22):
    """Nguồn sáng bên trái: dải sáng rõ ở mép trái, mặt phải tối. Gọi trong vùng clip."""
    g = cairo.LinearGradient(x0, 0, x1, 0)
    g.add_color_stop_rgba(0.0, 1, 0.96, 0.82, hi + 0.12)
    g.add_color_stop_rgba(0.12, 1, 0.96, 0.82, hi)
    g.add_color_stop_rgba(0.30, 1, 0.95, 0.8, 0.0)
    g.add_color_stop_rgba(0.55, 0.05, 0.02, 0.0, dark * 0.5)
    g.add_color_stop_rgba(1.0, 0.06, 0.02, 0.0, dark)
    ctx.set_source(g)
    ctx.rectangle(x0, yt, x1 - x0, yb - yt)
    ctx.fill()


def _box(ctx, x0, x1, yt, yb, col, lw=2.2, dark=0.5):
    pts = [(x0, yt), (x1, yt), (x1, yb), (x0, yb)]
    _poly(ctx, pts, col, lw=lw)
    ctx.save()
    _path(ctx, pts)
    ctx.clip()
    _lit(ctx, x0, x1, yt, yb, dark, 0.24)
    _seg(ctx, (x0, yb - 3), (x1, yb - 3), 4, shade_c(col, 0.6), outline=False)  # chân tường tối
    _seg(ctx, (x0 + 2, yt + 2), (x0 + 2, yb - 4), 2.5, (1, 0.97, 0.85), outline=False)  # rìa sáng mép trái
    ctx.restore()


def _lantern(ctx, x, y):
    _seg(ctx, (x, y - 10), (x, y), 1.2, WOOD_D, outline=False)
    _circle(ctx, x, y + 7, 7, PILLAR_L, lw=1.2)
    _circle(ctx, x, y + 7, 4, GOLD, outline=False)
    _circle(ctx, x - 2, y + 5, 1.5, (1, 1, 0.9), outline=False)


def _roof(ctx, cx, yb, w, h):
    """Mái cong: đuôi vểnh, mặt trái có sống mái sáng (rim light), mặt phải tối."""
    xl, xr = cx - w / 2, cx + w / 2
    ctx.move_to(xl - 50, yb - 14)
    ctx.curve_to(xl - 18, yb - 6, xl - 6, yb - h, xl + 16, yb - h)
    ctx.line_to(xr - 16, yb - h)
    ctx.curve_to(xr + 6, yb - h, xr + 18, yb - 6, xr + 50, yb - 14)
    ctx.line_to(xr + 6, yb)
    ctx.line_to(xl - 6, yb)
    ctx.close_path()
    _col(ctx, ROOF)
    ctx.fill_preserve()
    p = ctx.copy_path()
    ctx.save()
    ctx.clip()
    _lit(ctx, xl - 50, xr + 50, yb - h, yb, 0.55, 0.28)
    ctx.restore()
    ctx.append_path(p)
    ctx.set_line_width(2)
    _col(ctx, OUTLINE)
    ctx.stroke()
    _seg(ctx, (xl + 16, yb - h + 3), (xr - 16, yb - h + 3), 3.5, ROOF_L, outline=False)
    _seg(ctx, (xl - 30, yb - 12), (xl + 10, yb - h + 6), 2, ROOF_L, outline=False)  # viền sáng cạnh trái
    for i in range(1, 4):
        yy = yb - h + 3 + i * (h - 6) / 4.0
        _seg(ctx, (xl + 6 + i * 4, yy), (xr - 6 - i * 4, yy), 1.2, shade_c(ROOF, 0.7), outline=False)
    for xx in (xl - 50, xr + 50):
        _circle(ctx, xx, yb - 14, 3, PILLAR_L, outline=False)


def _window(ctx, x, y, w, h, lamp=True, seated=True):
    """Ô cửa: trong khoang tối có ánh đèn ấm, bàn thấp, người ngồi và khung gỗ."""
    ctx.save()
    _path(ctx, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)])
    ctx.clip()
    g = cairo.LinearGradient(0, y, 0, y + h)
    g.add_color_stop_rgba(0.0, WIN[0], WIN[1], WIN[2], 1.0)
    if lamp:
        g.add_color_stop_rgba(1.0, GLOW[0] * 0.6, GLOW[1] * 0.45, GLOW[2] * 0.35, 1.0)
    else:
        g.add_color_stop_rgba(1.0, WIN[0] * 2, WIN[1] * 2, WIN[2] * 2, 1.0)
    ctx.set_source(g)
    ctx.paint()
    if lamp:
        _circle(ctx, x + w * 0.5, y + h * 0.45, w * 0.35, GLOW, outline=False)  # quầng đèn
    _poly(ctx, [(x + 2, y + h - 11), (x + w - 2, y + h - 11), (x + w - 2, y + h - 7), (x + 2, y + h - 7)],
          WOOD_D, outline=False)  # bàn thấp
    if seated:
        _circle(ctx, x + w * 0.35, y + h - 17, 3.2, (0.2, 0.12, 0.08), outline=False)  # đầu người ngồi
        _seg(ctx, (x + w * 0.35, y + h - 14), (x + w * 0.35, y + h - 9), 3, (0.25, 0.15, 0.10), outline=False)
    _lit(ctx, x, x + w, y, y + h, 0.3, 0.12)
    ctx.restore()
    _poly(ctx, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], PILLAR, lw=1.4)
    _seg(ctx, (x + w / 2, y), (x + w / 2, y + h), 1.2, PILLAR, outline=False)


def _crate(ctx, x):
    y = _deck_y(x)
    _box(ctx, x - 22, x + 22, y - 34, y + 2, WOOD_L, lw=2.0, dark=0.45)
    _seg(ctx, (x - 22, y - 17), (x + 22, y - 17), 2, WOOD_D, outline=False)
    _seg(ctx, (x - 9, y - 34), (x - 9, y + 2), 2, WOOD_D, outline=False)
    _seg(ctx, (x - 20, y - 30), (x - 12, y - 22), 1.2, shade_c(WOOD, 1.3), outline=False)


def _sacks(ctx, x, n):
    """Bao lúa/hàng gối lên nhau trên boong."""
    for i in range(n):
        y = _deck_y(x + i * 24) + 2
        _circle(ctx, x + i * 24, y - 14, 13, SACK, lw=1.8)
        _seg(ctx, (x + i * 24 - 6, y - 24), (x + i * 24 + 4, y - 26), 1.5, shade_c(SACK, 0.7), outline=False)
        _circle(ctx, x + i * 24 - 4, y - 19, 3.5, (1, 0.97, 0.85), outline=False)


def _barrel(ctx, x):
    y = _deck_y(x)
    _circle(ctx, x, y - 16, 15, WOOD, lw=2.0)
    for dy in (-8, 6):  # đai thùng
        _seg(ctx, (x - 14, y - 16 + dy), (x + 14, y - 16 + dy), 2, (0.22, 0.2, 0.18), outline=False)
    _circle(ctx, x - 5, y - 21, 4, WOOD_L, outline=False)


def _rails(ctx):
    x0, x1 = -500, 540
    for i in range(14):
        x = x0 + i * (x1 - x0) / 13.0
        y = _deck_y(x)
        _seg(ctx, (x, y), (x, y - 26), 3.5, WOOD)
        if i % 4 == 0:
            _seg(ctx, (x + 1, y - 2), (x + 1, y - 24), 1.0, WOOD_L, outline=False)
    _seg(ctx, (x0, _deck_y(x0) - 26), (x1, _deck_y(x1) - 26), 3.5, WOOD_L)
    _seg(ctx, (x0, _deck_y(x0) - 27), (x1, _deck_y(x1) - 27), 1.2, shade_c(WOOD_L, 1.2), outline=False)


def _flag(ctx, ph):
    w = 6 * math.sin(TAU * ph)
    _seg(ctx, (0, -380), (0, -500), 4, WOOD_D)
    _poly(ctx, [(0, -498), (-78, -496 + w), (-80, -456 + w * 0.5), (0, -452)], FLAG, lw=1.5)
    _circle(ctx, -38 + w * 0.2, -476 + w * 0.1, 9, GOLD, lw=1.0)


def _fire(ctx, ph, top_y):
    for i in range(9):
        x = -230 + i * 58
        k = math.sin(TAU * (ph + i * 0.17))
        y = top_y - 10 - (i % 3) * 14
        r = 16 + 10 * (0.5 + 0.5 * k)
        _circle(ctx, x, y, r, (1.0, 0.45 + 0.25 * (i % 2), 0.08), outline=False)
        _circle(ctx, x, y + 6, r * 0.55, (1.0, 0.9, 0.4), outline=False)
    for i in range(4):
        t = (ph + i * 0.25) % 1.0
        y = top_y - 80 - t * 220
        _circle(ctx, -40 + i * 40 + 12 * math.sin(TAU * t), y, 22 + 30 * t, (0.36, 0.34, 0.33), outline=False)


def _rope(ctx, a, b, sag):
    dxr = b[0] - a[0]
    ctx.move_to(*a)
    ctx.curve_to(a[0] + dxr * 0.33, a[1] + sag, a[0] + dxr * 0.66, b[1] + sag, b[0], b[1])
    ctx.set_line_cap(1)
    ctx.set_line_width(5)
    _col(ctx, OUTLINE)
    ctx.stroke_preserve()
    ctx.set_line_width(3)
    _col(ctx, ROPE)
    ctx.stroke()


def _hull(ctx, oy, broken):
    _poly(ctx, HULL, WOOD, lw=2.5)
    ctx.save()
    _path(ctx, HULL)
    ctx.clip()
    _lit(ctx, -520, 560, -125, 14, 0.45, 0.22)
    for yy in (-80, -62, -44, -26, -8):  # ván gỗ
        _seg(ctx, (-520, yy - 10), (560, yy - 22), 1.6, WOOD_D, outline=False)
        _seg(ctx, (-520, yy - 11), (560, yy - 23), 0.8, shade_c(WOOD, 1.35), outline=False)
    _seg(ctx, (-520, -95), (560, -125), 7, WOOD_L, outline=False)
    _seg(ctx, (-515, -98), (555, -128), 1.5, (1, 0.9, 0.7), outline=False)  # mép sáng phía trên
    _col(ctx, SEA, 0.6)
    ctx.rectangle(-560, -oy, 1200, 60)
    ctx.fill()
    if broken:
        _seg(ctx, (-120, -100), (-100, 10), 3, WOOD_D, outline=False)
    ctx.restore()
    _seg(ctx, (-520, -95), (-560, -150), 5, WOOD_D)
    _seg(ctx, (560, -125), (610, -165), 6, WOOD_D)
    _circle(ctx, 612, -168, 4, GOLD, lw=1.0)


def _superstructure(ctx, ph, state):
    """Bóng đổ đậm hắt sang phải trên boong (nguồn sáng trái trên), rồi hai tầng lầu."""
    ctx.save()
    _path(ctx, [(-520, -95), (560, -125), (560, 0), (-520, 0)])
    ctx.clip()
    _poly(ctx, [(-270, -110), (300, -110), (360, -96), (-210, -96)], SHADOW, outline=False)
    ctx.set_source_rgba(0, 0, 0, 0.35)
    ctx.fill()
    ctx.restore()
    _box(ctx, -280, 280, -200, -110, WALL, dark=0.5)
    for x in (-280, -140, 0, 140, 280):
        _seg(ctx, (x, -200), (x, -110), 9, PILLAR, outline=False)
        _seg(ctx, (x - 3, -200), (x - 3, -110), 2, PILLAR_L, outline=False)
    for x in (-230, -190, 190):
        _window(ctx, x, -182, 30, 44, lamp=(x > -200), seated=True)
    _poly(ctx, [(-30, -160), (30, -160), (30, -110), (-30, -110)], WIN, lw=1.5)
    _seg(ctx, (-30, -160), (30, -160), 3, PILLAR_L, outline=False)
    for x in (-200, 0, 200):
        _lantern(ctx, x, -196)
    _roof(ctx, 0, -200, 600, 28)
    _box(ctx, -190, 190, -300, -228, WALL, dark=0.5)
    for x in (-160, -90, 90, 160):
        _seg(ctx, (x, -300), (x, -228), 8, PILLAR, outline=False)
    for x in (-130, -60, 60, 130):
        _window(ctx, x - 14, -286, 28, 40, lamp=True, seated=True)
    _lantern(ctx, -110, -224)
    _lantern(ctx, 110, -224)
    _roof(ctx, 0, -300, 420, 26)
    if state == "broken":
        for pts in ([(60, -300), (120, -300), (108, -322), (92, -308), (74, -326)],
                    [(140, -300), (180, -300), (176, -314), (160, -310)]):
            _poly(ctx, pts, WOOD, lw=1.5)
    else:
        _box(ctx, -100, 100, -360, -326, WALL, dark=0.5)
        _window(ctx, -40, -350, 26, 20, lamp=True, seated=False)
        _window(ctx, 14, -350, 26, 20, lamp=False, seated=False)
        _roof(ctx, 0, -360, 260, 22)
        _flag(ctx, ph)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """anim: idle | drift | tilt | sink | moor. state: normal | burning | broken."""
    _ = kit  # thuyền phương Bắc: bảng màu cố định
    ph = ph % 1.0
    s = math.sin(TAU * ph)
    dx, bob, roll, sink = 0.0, 2.5 * s, math.sin(TAU * ph + 0.5), 0.0
    moor = False
    if anim == "drift":
        dx = 25 * s
        bob = 3 * s
        roll = 2.0 * math.sin(TAU * ph + 0.8)
    elif anim == "tilt":
        bob = 1.0
        roll = 9 * min(1.0, ph * 1.25)
    elif anim == "sink":
        bob = 0.0
        sink = 90 * ph
        roll = 12 * ph
    elif anim == "moor":
        moor = True
        bob = 1.5 * s
        roll = 0.8 * s
    broken = state == "broken"
    burning = state == "burning"
    if broken:
        roll += 4.0
    oy = bob + sink

    # 1. bóng dưới nước
    alpha = 0.42 * (1.0 - 0.5 * sink / 90.0)
    ctx.save()
    ctx.translate(dx + 20, 6)
    ctx.scale(1.0, 0.06)
    ctx.arc(0, 0, 560, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, alpha)
    ctx.fill()
    for i in range(3):
        y = 8 + i * 9
        _seg(ctx, (-640 + dx + i * 30, y), (-520 + dx + i * 30, y), 2, SEA_L, outline=False)
        _seg(ctx, (600 + dx, y + 4), (690 + dx - i * 20, y + 4), 2, SEA_L, outline=False)

    # 2. cọc gỗ
    if moor:
        _seg(ctx, (700, 10), (700, -120), 7, WOOD_D)
        _seg(ctx, (690, -110), (710, -110), 3, WOOD_L, outline=False)

    # 3. thân và boong
    ctx.save()
    ctx.translate(dx, oy)
    ctx.rotate(math.radians(roll))
    _hull(ctx, oy, broken)

    dl, dr = _deck_y(-505), _deck_y(540)
    _poly(ctx, [(-505, dl), (540, dr), (540, dr + 8), (-505, dl + 8)], WOOD_L, lw=1.5)
    _seg(ctx, (-505, dl + 1), (540, dr + 1), 1.5, shade_c(WOOD_L, 1.3), outline=False)
    _rails(ctx)
    _crate(ctx, -430)
    _barrel(ctx, -370)
    _crate(ctx, 382)
    _sacks(ctx, 402, 3)
    _barrel(ctx, 470)

    _superstructure(ctx, ph, state)
    if burning:
        _fire(ctx, ph, -300)

    for x, unit, off in CREW:
        ctx.save()
        ctx.translate(x, _deck_y(x) + 2)
        draw_human(ctx, NORTH_KIT, unit, "idle", (ph + off) % 1.0, 0.7)
        ctx.restore()
    ctx.restore()

    # 4. dây neo (tọa độ thế giới)
    if moor:
        sway = 3 * s
        a = (545 + dx, -70 + oy)
        b = (700, -100 + sway)
        _rope(ctx, a, b, 18 + 4 * s)
