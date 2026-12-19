# -*- coding: utf-8 -*-
"""CV19 - Thuyền chiến Tây Sơn (boat_cannon), vẽ kiểu cắt giấy 2D bằng cairo.

Gốc tọa độ = điểm mặt nước giữa thân thuyền, thuyền quay mũi sang phải.
Đơn vị: 100 = 1,8 m. Nguồn sáng ở trên-trái. Chỉ dùng cairo, math và engine.rig."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix, OUTLINE, draw_human

META = {"id": "CV19", "ten": "Thuyền chiến Tây Sơn", "length_m": 11.0, "kind": "vehicle"}

TAU = math.tau
WOOD = (0.46, 0.31, 0.18)
WOOD_DARK = (0.30, 0.19, 0.10)
BRONZE = (0.62, 0.48, 0.22)
IRON = (0.28, 0.28, 0.30)
DECK_Y = -46.0
MAST_X = -30.0
CANNON_X = (40.0, 130.0, 220.0)
ROW_X = (-200.0, -160.0, -120.0, -80.0)
SHIELD_X = (-150.0, -100.0, -50.0, 10.0, 70.0, 130.0, 190.0, 250.0)
CABIN = (-292.0, -228.0)
SHADOW_DX, SHADOW_DY = 10.0, 5.0   # bóng đổ lệch sang phải-xuống (nguồn sáng trên-trái)
SHADE_RGB = (0.08, 0.05, 0.03)

HULL = [(-300, -84), (-270, -46), (282, -46), (352, -104), (340, -30),
        (292, 4), (-236, 4), (-296, -30)]


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _hull_path(ctx):
    ctx.move_to(*HULL[0])
    for p in HULL[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _cast(ctx, pts, a, soft=2.0):
    """Vùng bóng đổ có alpha thật, mép mềm bằng hai lớp chồng nhau."""
    for k, aa in ((1.0, a * 0.55), (0.0, a * 0.45)):
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        ctx.close_path()
        _c(ctx, SHADE_RGB, aa * (1.0 - 0.3 * k))
        ctx.set_line_width(soft * k)
        ctx.fill_preserve()
        ctx.stroke()
    ctx.new_path()


def _ellipse(ctx, x, y, rx, ry, rgb, a):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1.0, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    ctx.fill()


def _shadow(ctx, ph):
    # bóng đổ trên mặt nước: nguồn sáng trên-trái nên bóng kéo về bên phải
    _ellipse(ctx, 46, 6, 380, 0.12 * 380, (0, 0, 0), 0.20)
    _ellipse(ctx, 40, 5, 350, 0.06 * 350, (0, 0, 0), 0.14)
    _ellipse(ctx, 0, 4, 330, 0.05 * 330, (0, 0, 0), 0.40)


def _waves(ctx, ph, moving):
    pale = mix((0.45, 0.62, 0.70), (1, 1, 1), 0.3)
    shift = ph * TAU if moving else 0.0
    for i in range(3):
        y = 10 + i * 7
        ctx.set_line_width(1.6)
        _c(ctx, pale, 0.75 - i * 0.2)
        ctx.move_to(-380, y)
        for k in range(0, 61):
            x = -380 + k * 12.7
            ctx.line_to(x, y + 2.2 * math.sin(x / 42.0 + shift + i * 0.9))
        ctx.stroke()


def _hull(ctx, kit, state):
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    ctx.save()
    _hull_path(ctx)
    g = cairo.LinearGradient(-300, 0, 352, 0)           # ánh sáng từ trái
    g.add_color_stop_rgb(0.0, *mix(WOOD, (1, 0.95, 0.85), 0.18))
    g.add_color_stop_rgb(0.6, *WOOD)
    g.add_color_stop_rgb(1.0, *shade(WOOD, 0.8))
    ctx.set_source(g)
    ctx.fill_preserve()
    _c(ctx, OUTLINE)
    ctx.set_line_width(2.5)
    ctx.stroke()
    _hull_path(ctx)
    ctx.clip()
    _poly(ctx, [(-400, -26), (400, -26), (400, 10), (-400, 10)], shade(WOOD, 0.62), outline=False)
    _poly(ctx, [(-400, -46), (400, -46), (400, -40), (-400, -40)], mix(WOOD, (1, 0.9, 0.7), 0.3), outline=False)
    dg = cairo.LinearGradient(-300, 0, 300, 0)
    dg.add_color_stop_rgba(0.0, 1, 0.92, 0.75, 0.22)
    dg.add_color_stop_rgba(0.7, 0, 0, 0, 0.0)
    dg.add_color_stop_rgba(1.0, 0, 0, 0, 0.18)
    ctx.set_source(dg)
    ctx.rectangle(-320, -46, 660, 22)
    ctx.fill()
    for y in (-34, -22, -10):
        _seg(ctx, (-320, y), (330, y), 1.2, shade(WOOD, 0.45), outline=False)
    for x in (-150, -20, 110, 240):
        _seg(ctx, (x, -26), (x + 3, 4), 1.0, shade(WOOD, 0.45), outline=False)
    if state == "broken":
        _poly(ctx, [(-120, -34), (-92, -38), (-86, -14), (-114, -8)], (0.05, 0.04, 0.03), outline=False)
        _seg(ctx, (-110, -30), (-98, -12), 1.2, (0.2, 0.12, 0.06), outline=False)
        _seg(ctx, (-100, -10), (-80, -36), 1.0, OUTLINE, outline=False)
    if state == "burning":
        _poly(ctx, [(-400, -50), (400, -50), (400, 10), (-400, 10)], (0.12, 0.05, 0.02), outline=False)
    ctx.restore()
    _seg(ctx, (-270, -46), (282, -46), 4, trim)
    _seg(ctx, (-268, -44), (280, -44), 1.2, mix(trim, (1, 1, 0.9), 0.5), outline=False)
    _seg(ctx, (-268, -86), (300, -106), 1.4, mix(WOOD, (1, 1, 0.85), 0.45), outline=False)  # viền sáng mép trên
    _circle(ctx, 352, -104, 6, trim, lw=1.5)
    _seg(ctx, (-296, -84), (-270, -46), 3, shade(WOOD, 0.7))


def _contact(ctx, x, y, rx):
    """Bóng tiếp xúc hai lớp, lệch về phải."""
    _ellipse(ctx, x + SHADOW_DX * 0.5, y + 2, rx * 1.1, rx * 0.3, SHADE_RGB, 0.16)
    _ellipse(ctx, x + SHADOW_DX * 0.5, y + 2, rx, rx * 0.22, SHADE_RGB, 0.30)


def _barrel(ctx, x, y, r):
    _contact(ctx, x, y + r - 1, r * 1.1)
    _circle(ctx, x, y, r, (0.52, 0.36, 0.20), lw=1.5)
    _ellipse(ctx, x + r * 0.45, y, r * 0.55, r * 0.95, SHADE_RGB, 0.30)
    _seg(ctx, (x - r * 0.8, y - 4), (x + r * 0.8, y - 4), 1.2, shade(WOOD, 0.5), outline=False)
    _seg(ctx, (x - r * 0.8, y + 4), (x + r * 0.8, y + 4), 1.2, shade(WOOD, 0.5), outline=False)
    _ellipse(ctx, x - r * 0.35, y - r * 0.35, r * 0.28, r * 0.18, (1, 0.92, 0.7), 0.45)


def _crate(ctx, x, y, w, h):
    """Kiện hàng gỗ: khối sáng-tối, nẹp sắt ngang."""
    _contact(ctx, x + w / 2, y + h, w * 0.6)
    _poly(ctx, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], (0.55, 0.40, 0.22), lw=1.5)
    _poly(ctx, [(x + w * 0.55, y), (x + w, y), (x + w, y + h), (x + w * 0.55, y + h)], SHADE_RGB, outline=False)
    _seg(ctx, (x + 1, y + h * 0.3), (x + w - 1, y + h * 0.3), 1.2, shade(WOOD, 0.5), outline=False)
    _seg(ctx, (x + 1, y + h * 0.7), (x + w - 1, y + h * 0.7), 1.2, shade(WOOD, 0.5), outline=False)
    _seg(ctx, (x + w * 0.5, y + 1), (x + w * 0.5, y + h - 1), 1.0, IRON, outline=False)


def _cannonballs(ctx, x, y):
    ball = (0.20, 0.20, 0.22)
    for row, n in enumerate((3, 2, 1)):
        for j in range(n):
            bx = x + j * 9 + (3 - n) * 4.5
            by = y - row * 8
            _contact(ctx, bx, by + 4, 5)
            _circle(ctx, bx, by, 4.5, ball, lw=1.2)
            _ellipse(ctx, bx + 1.6, by + 1.6, 2.4, 2.4, SHADE_RGB, 0.35)
            _circle(ctx, bx - 1.4, by - 1.4, 1.2, (0.55, 0.55, 0.58), outline=False)


def _spear_rack(ctx, x, y):
    """Giá giáo: hai cọc gỗ và bốn cán giáo nghiêng, mũi sắt."""
    _seg(ctx, (x, y), (x, y - 40), 3, WOOD_DARK)
    _seg(ctx, (x + 26, y), (x + 26, y - 40), 3, WOOD_DARK)
    _seg(ctx, (x - 4, y - 30), (x + 30, y - 30), 2, WOOD_DARK)
    for k in range(4):
        sx = x + 4 + k * 6
        _seg(ctx, (sx, y - 30), (sx + 6, y - 68), 1.6, shade(WOOD, 0.8), outline=False)
        _poly(ctx, [(sx + 6, y - 68), (sx + 4, y - 74), (sx + 8, y - 74)], IRON, outline=False)


def _props(ctx, kit):
    """Đạo cụ nội thất: thùng gỗ, kiện hàng, chồng đạn đá, đạn sắt, giá giáo, cuộn dây."""
    _barrel(ctx, -262.0, -24.0, 10.0)
    _barrel(ctx, -246.0, -22.0, 9.0)
    _crate(ctx, 268.0, -34.0, 20.0, 12.0)
    _crate(ctx, 290.0, -36.0, 14.0, 10.0)
    _spear_rack(ctx, -10.0, -24.0)
    stone = (0.42, 0.42, 0.40)
    for row, n in enumerate((3, 2, 1)):
        for j in range(n):
            x = -66 + j * 9 + (3 - n) * 4.5
            y = -22 - row * 8
            _contact(ctx, x, y + 4, 5)
            _circle(ctx, x, y, 4.5, stone, lw=1.2)
            _ellipse(ctx, x + 1.5, y + 1.5, 2.8, 2.6, SHADE_RGB, 0.30)
            _circle(ctx, x - 1.5, y - 1.5, 1.4, (0.72, 0.72, 0.70), outline=False)
    _cannonballs(ctx, 4.0, -22.0)
    _contact(ctx, 232.0, -19.0, 8)
    _circle(ctx, 232.0, -26.0, 7.0, (0.70, 0.58, 0.34), lw=1.2)
    _ellipse(ctx, 234.0, -24.0, 5.0, 4.5, SHADE_RGB, 0.25)
    _circle(ctx, 232.0, -26.0, 3.0, (0.42, 0.30, 0.16), outline=False)


def _lantern(ctx, x, y, ph):
    """Đèn lồng treo từ dây trên mái cabin, quầng sáng mềm."""
    _seg(ctx, (x, -122), (x, y - 6), 1.0, OUTLINE, outline=False)
    glow = cairo.RadialGradient(x, y, 2, x, y, 34)
    flick = 0.85 + 0.15 * math.sin(TAU * ph * 2)
    glow.add_color_stop_rgba(0.0, 1.0, 0.72, 0.30, 0.45 * flick)
    glow.add_color_stop_rgba(1.0, 1.0, 0.72, 0.30, 0.0)
    ctx.set_source(glow)
    ctx.arc(x, y, 34, 0, TAU)
    ctx.fill()
    _poly(ctx, [(x - 5, y - 6), (x + 5, y - 6), (x + 4, y + 6), (x - 4, y + 6)], (0.95, 0.55, 0.15), lw=1.2)
    _circle(ctx, x, y, 2.2, (1.0, 0.95, 0.6), outline=False)


def _shields(ctx, kit):
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    for i, x in enumerate(SHIELD_X):
        y = -28 - (i % 2) * 2
        _contact(ctx, x, y + 12, 11)
        _circle(ctx, x, y, 12, (0.62, 0.48, 0.25), lw=1.6)
        _circle(ctx, x - 2, y - 3, 6, (0.74, 0.60, 0.36), outline=False)
        _ellipse(ctx, x + 4, y + 3, 7, 7, SHADE_RGB, 0.25)
        _circle(ctx, x, y, 2.5, trim, outline=False)


def _cabin(ctx, kit, burn):
    x0, x1 = CABIN
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    tile = shade(hex2rgb(kit.get("mau_giap", "#5D4037")), 0.9)
    _poly(ctx, [(x0, DECK_Y), (x0 + 4, -104), (x1 - 4, -104), (x1, DECK_Y)], mix(WOOD, (0.8, 0.7, 0.5), 0.2))
    vg = cairo.LinearGradient(x0, 0, x1, 0)
    vg.add_color_stop_rgba(0.0, 1, 0.9, 0.7, 0.25)
    vg.add_color_stop_rgba(1.0, 0, 0, 0, 0.25)
    ctx.set_source(vg)
    ctx.rectangle(x0, -104, x1 - x0, DECK_Y + 104)
    ctx.fill()
    _poly(ctx, [(x0 - 10, -102), (x1 + 10, -102), (x1 - 8, -122), (x0 + 6, -122)], tile)
    _seg(ctx, (x0 - 8, -103), (x0 + 4, -121), 1.5, mix(tile, (1, 1, 0.9), 0.35), outline=False)
    for k in range(4):
        _seg(ctx, (x0 - 4 + k * 4, -106 - k * 3), (x1 + 4 - k * 4, -106 - k * 3), 1.0, shade(tile, 0.6), outline=False)
    # cửa sổ có khung và song chắn
    _poly(ctx, [(x0 + 12, -88), (x0 + 36, -88), (x0 + 36, -64), (x0 + 12, -64)], (0.10, 0.07, 0.05), lw=1.5)
    _seg(ctx, (x0 + 12, -76), (x0 + 36, -76), 1.5, trim, outline=False)
    _seg(ctx, (x0 + 24, -88), (x0 + 24, -64), 1.2, trim, outline=False)
    if burn:
        _circle(ctx, x0 + 24, -76, 10, (1.0, 0.6, 0.2), outline=False)


def _oars(ctx, kit, ph, moving):
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    for i, x in enumerate(ROW_X):
        s = math.sin(TAU * (ph + i * 0.07)) if moving else 0.0
        lock = (x + 4, -40)
        blade = (x + 34 + 22 * s, 8)
        _seg(ctx, lock, blade, 3.4, (0.55, 0.38, 0.20))
        _poly(ctx, [(blade[0] - 3, blade[1] - 1), (blade[0] + 10, blade[1] + 2), (blade[0] + 6, blade[1] + 6),
                    (blade[0] - 4, blade[1] + 4)], (0.50, 0.35, 0.18), lw=1.0)
        _circle(ctx, lock[0], lock[1], 2.2, trim, lw=1.0)


def _rowers(ctx, kit_t, ph, moving):
    for i, x in enumerate(ROW_X):
        ctx.save()
        ctx.translate(x, DECK_Y + 2)
        pi = (ph + i * 0.07) % 1 if moving else 0.0
        draw_human(ctx, kit_t, "civilian", "row" if moving else "idle", pi, 0.62, seated=True)
        ctx.restore()


def _deck_cast_shadows(ctx, firing, ph):
    x0, x1 = CABIN
    _cast(ctx, [(x0 + SHADOW_DX, DECK_Y), (x1 + SHADOW_DX + 8, DECK_Y),
                (x1 + SHADOW_DX + 4, -100), (x0 + SHADOW_DX + 4, -100)], 0.28, soft=3.0)
    _cast(ctx, [(MAST_X + SHADOW_DX - 2.5, DECK_Y), (MAST_X + SHADOW_DX + 2.5, DECK_Y),
                (MAST_X + SHADOW_DX + 2.5, -240), (MAST_X + SHADOW_DX - 2.5, -240)], 0.22, soft=1.5)
    for cx in CANNON_X:
        _ellipse(ctx, cx + SHADOW_DX, DECK_Y + 2, 44, 44 * 0.18, SHADE_RGB, 0.30)


def _cannon(ctx, x, ang, recoil, flash):
    ctx.save()
    ctx.translate(x - recoil, DECK_Y)
    ctx.rotate(math.radians(ang))
    _poly(ctx, [(-22, -20), (22, -20), (18, -16), (-18, -16)], WOOD_DARK, lw=1.5)
    _poly(ctx, [(-16, -16), (16, -16), (12, -4), (-12, -4)], WOOD_DARK, lw=1.5)
    _circle(ctx, -6, -11, 10, WOOD_DARK, lw=1.8)
    _circle(ctx, -8, -14, 4, (0.45, 0.30, 0.16), outline=False)
    for k in range(4):
        a = k * math.pi / 2 + 0.3
        _seg(ctx, (-6, -11), (-6 + 8 * math.cos(a), -11 + 8 * math.sin(a)), 1.2, shade(WOOD, 0.6), outline=False)
    _poly(ctx, [(-32, -22), (48, -20), (58, -16), (58, -10), (48, -6), (-32, -8)], BRONZE, lw=1.8)
    _seg(ctx, (-28, -20), (46, -19), 1.8, mix(BRONZE, (1, 1, 0.85), 0.55), outline=False)
    _seg(ctx, (-30, -8), (46, -7), 1.4, shade(BRONZE, 0.6), outline=False)
    _poly(ctx, [(-36, -24), (-26, -24), (-26, -6), (-36, -6)], shade(BRONZE, 0.8), lw=1.2)
    _circle(ctx, 57, -13, 3.2, (0.06, 0.05, 0.04), outline=False)
    if flash > 0:
        _c(ctx, (1, 0.9, 0.35), 0.9 * flash)
        ctx.arc(66, -13, 10 * flash + 4, 0, TAU); ctx.fill()
        _c(ctx, (1, 0.97, 0.75), flash)
        ctx.arc(72, -14, 5 * flash + 2, 0, TAU); ctx.fill()
    ctx.restore()


def _smoke(ctx, x, t):
    for k in range(3):
        u = min(1.0, t + k * 0.08)
        if u <= 0 or u >= 1:
            continue
        cx = x + 64 + u * 46
        cy = DECK_Y - 22 - u * 70
        _c(ctx, (0.55, 0.53, 0.50), 0.45 * (1 - u))
        ctx.arc(cx, cy, 8 + 28 * u, 0, TAU); ctx.fill()


def _gunners_and_cannons(ctx, kit_t, ph, firing):
    for i, cx in enumerate(CANNON_X):
        ft = (ph * 2 + i * 0.37) % 1 if firing else 0.0
        recoil = 10 * (1 - ft / 0.25) if (firing and ft < 0.25) else 0.0
        flash = (1 - ft / 0.08) if (firing and ft < 0.08) else 0.0
        ang = -6 if firing else -3
        ctx.save()
        ctx.translate(cx - 64, DECK_Y)
        ctx.scale(0.75, 0.75)
        draw_human(ctx, kit_t, "crossbow", "attack" if firing else "idle", ft if firing else 0.0, 1.0)
        ctx.restore()
        _cannon(ctx, cx, ang, recoil, flash)
        if firing:
            _smoke(ctx, cx, ft)


def _mast_flag(ctx, kit, ph, broken):
    flag = hex2rgb(kit.get("mau_co", "#B71C1C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    top = (MAST_X, -250 if not broken else -226)
    _seg(ctx, (MAST_X, DECK_Y), top, 5, WOOD_DARK)
    _seg(ctx, (MAST_X - 1.5, DECK_Y), (top[0] - 1.5, top[1]), 1.2, mix(WOOD_DARK, (1, 1, 0.9), 0.3), outline=False)
    w = 2.0 if broken else 6.0 * math.sin(TAU * ph)
    x0 = top[0]
    y0 = top[1]
    ctx.move_to(x0, y0)
    ctx.curve_to(x0 - 26, y0 + w, x0 - 50, y0 - w, x0 - 78, y0 + w)
    ctx.line_to(x0 - 78, y0 + 54 + w)
    ctx.curve_to(x0 - 50, y0 + 54 - w, x0 - 26, y0 + 54 + w, x0, y0 + 52)
    ctx.close_path()
    _c(ctx, flag)
    ctx.fill_preserve()
    _c(ctx, OUTLINE)
    ctx.set_line_width(1.5)
    ctx.stroke()
    _seg(ctx, (x0 - 78, y0 + 2 + w), (x0 - 78, y0 + 52 + w), 2, trim, outline=False)
    _circle(ctx, x0 - 36, y0 + 26, 7, trim, lw=1.2)
    _circle(ctx, x0 - 36, y0 + 26, 3, flag, outline=False)


def _bow_pennant(ctx, kit, ph):
    flag = hex2rgb(kit.get("mau_co", "#B71C1C"))
    base = (352, -104)
    top = (base[0] + 2, -150)
    _seg(ctx, base, top, 2.5, WOOD_DARK)
    w = 4 * math.sin(TAU * ph)
    _poly(ctx, [top, (top[0] - 34, top[1] + 6 + w), (top[0] - 30, top[1] + 16 - w), (top[0], top[1] + 18)], flag, lw=1.2)


def _fire(ctx, ph):
    glow = cairo.RadialGradient(60, -70, 10, 60, -70, 340)
    glow.add_color_stop_rgba(0.0, 1.0, 0.55, 0.15, 0.30)
    glow.add_color_stop_rgba(1.0, 1.0, 0.55, 0.15, 0.0)
    ctx.set_source(glow)
    ctx.rectangle(-400, -200, 800, 220)
    ctx.fill()
    # ánh lửa hắt lên boong và mạn
    _poly(ctx, [(-300, -46), (282, -46), (282, -30), (-300, -30)], (1.0, 0.5, 0.15), outline=False)
    for i, x in enumerate((-150, -20, 110, 200)):
        f = 0.6 + 0.4 * math.sin(TAU * (ph * 2 + i * 0.25))
        _circle(ctx, x, -88, 16 * f, (1.0, 0.45, 0.10), outline=False)
        _circle(ctx, x, -92, 9 * f, (1.0, 0.85, 0.35), outline=False)
    for k in range(6):
        t = (ph + k / 6.0) % 1.0
        _c(ctx, (0.18, 0.16, 0.15), 0.42 * (1 - t))
        ctx.arc(-80 + 60 * t + 20 * math.sin(k), -160 - 180 * t, 12 + 30 * t, 0, TAU)
        ctx.fill()


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ thuyền chiến Tây Sơn. anim: idle | row | fire | attack.
    state: normal | burning | broken."""
    kit = kit or {}
    moving = anim != "idle"
    firing = anim in ("fire", "attack")
    burning = state == "burning"
    broken = state == "broken"
    kit_t = dict(kit)
    kit_t["mu"] = "headwrap"
    kit_t["chu_tren_co"] = None
    ctx.save()
    if broken:
        ctx.rotate(math.radians(-4))
    _shadow(ctx, ph)
    _waves(ctx, ph, moving)
    _hull(ctx, kit, state)
    _deck_cast_shadows(ctx, firing, ph)
    _props(ctx, kit)
    _shields(ctx, kit)
    _cabin(ctx, kit, burning)
    _lantern(ctx, CABIN[1] + 8, -128, ph)
    _oars(ctx, kit, ph, moving)
    _rowers(ctx, kit_t, ph, moving)
    _gunners_and_cannons(ctx, kit_t, ph, firing)
    _mast_flag(ctx, kit, ph, broken)
    _bow_pennant(ctx, kit, ph)
    if burning:
        _fire(ctx, ph)
    ctx.restore()
