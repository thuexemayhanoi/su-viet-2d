# -*- coding: utf-8 -*-
"""V30 - Xe phá cổng (xe húc) kiểu cắt giấy 2D, vẽ bằng cairo.

Gốc tọa độ = điểm chạm đất giữa hai bánh gần, hướng sang phải.
100 đơn vị = 1,8 m. Chiều cao mái khoảng 2,6 m, dài khoảng 6 m.
Nguồn sáng ở trên bên trái: mặt trái và mặt trên sáng, mặt phải và đáy tối.
Bóng đổ hướng về phía phải; ánh sáng hắt qua khe mái vào khoang.
"""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, draw_human

META = {"id": "V30", "ten": "Xe phá cổng", "length_m": 6.0, "kind": "prop"}

TAU = math.tau
WOOD = (0.46, 0.32, 0.18)
WOOD_D = shade(WOOD, 0.7)
HIDE = (0.52, 0.38, 0.24)
IRON = (0.46, 0.46, 0.49)
IRON_HI = (0.70, 0.70, 0.73)
INTERIOR = (0.14, 0.10, 0.07)
STRAW = (0.80, 0.68, 0.36)
LIGHT = (1.0, 0.93, 0.66)
GROUND_Y = 0.0
LOG_Y = -88.0          # thanh húc treo trong khoang, nằm giữa cửa sổ


def _rgba(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ram_phase(ph):
    """Trả về (dx, rung) của đầu húc theo pha: kéo lùi, húc, thu về."""
    ph = ph % 1.0
    if ph < 0.45:
        k = ph / 0.45
        return -22.0 * math.sin(k * math.pi / 2), 0.0
    if ph < 0.6:
        k = (ph - 0.45) / 0.15
        return -22.0 + 52.0 * k, 4.0 * math.sin(k * math.pi)
    k = (ph - 0.6) / 0.4
    return 30.0 * (1.0 - k), 0.0


def _shadow(ctx, dx):
    # bóng đổ dài về phía phải, đậm dần sát gầm xe
    g = cairo.LinearGradient(-150, 0, 260, 0)
    g.add_color_stop_rgba(0.0, 0.05, 0.03, 0.02, 0.10)
    g.add_color_stop_rgba(0.5, 0.05, 0.03, 0.02, 0.34)
    g.add_color_stop_rgba(1.0, 0.05, 0.03, 0.02, 0.0)
    pts = [(-150, -1), (-40, -8), (120, -7), (260 + 0.2 * dx, -2), (230, 4), (-80, 8), (-150, 3)]
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source(g)
    ctx.fill()
    # bóng tiếp xúc đậm dưới mỗi bánh
    for x in (-92, -74, 72, 90):
        ctx.save()
        ctx.translate(x + 8, GROUND_Y)
        ctx.scale(1.4, 0.18)
        ctx.arc(0, 0, 26, 0, TAU)
        _rgba(ctx, (0.04, 0.02, 0.01), 0.5)
        ctx.fill()
        ctx.restore()


def _wheel(ctx, x, y, r, rot=0.0, dark=False):
    rim = shade(WOOD, 0.6) if dark else WOOD
    _circle(ctx, x, y, r, rim, lw=2.2)
    ctx.set_line_width(2.5)
    _rgba(ctx, IRON_HI if not dark else shade(IRON_HI, 0.7), 0.6)
    ctx.arc(x, y, r - 2.0, math.pi * 1.1, math.pi * 1.5)
    ctx.stroke()
    ctx.set_line_width(2.2)
    _rgba(ctx, shade(WOOD, 0.5))
    ctx.arc(x, y, r - 4, 0, TAU)
    ctx.stroke()
    for i in range(6):
        a = rot + TAU * i / 6
        _seg(ctx, (x, y), (x + math.cos(a) * (r - 4), y + math.sin(a) * (r - 4)), 2,
             shade(WOOD, 0.55), outline=False)
    _circle(ctx, x, y, 4, IRON, lw=1.2)


def _chassis(ctx):
    _poly(ctx, [(-130, -48), (118, -48), (118, -38), (-130, -38)], WOOD, lw=2.0)
    _seg(ctx, (-128, -44), (116, -44), 1.5, shade(WOOD, 1.15), outline=False)
    _seg(ctx, (-128, -40), (116, -40), 2.0, WOOD_D, outline=False)
    for x in (-124, -60, 4, 110):
        _circle(ctx, x, -43, 2.2, IRON, lw=0.8)
    _seg(ctx, (-92, -24), (72, -24), 5, WOOD_D)


def _interior_back(ctx):
    """Vách sau khoang: trần tối, sàn ấm hơn; khoang có độ sâu rõ."""
    grad = cairo.LinearGradient(0, -108, 0, -48)
    grad.add_color_stop_rgb(0.0, *shade(INTERIOR, 0.6))
    grad.add_color_stop_rgb(0.7, *mix(INTERIOR, (0.36, 0.25, 0.15), 0.35))
    grad.add_color_stop_rgb(1.0, *mix(INTERIOR, (0.55, 0.40, 0.22), 0.5))
    ctx.rectangle(-124, -108, 236, 60)
    ctx.set_source(grad)
    ctx.fill()
    # bóng mái đổ xuống trần khoang
    sg = cairo.LinearGradient(0, -108, 0, -80)
    sg.add_color_stop_rgba(0.0, 0, 0, 0, 0.7)
    sg.add_color_stop_rgba(1.0, 0, 0, 0, 0.0)
    ctx.rectangle(-124, -108, 236, 28)
    ctx.set_source(sg)
    ctx.fill()
    # vách trái đón sáng: dải sáng nhạt
    ctx.rectangle(-124, -108, 14, 60)
    _rgba(ctx, LIGHT, 0.22)
    ctx.fill()


def _light_shafts(ctx, ph):
    """Chùm sáng hắt qua khe mái, xiên từ trên-trái xuống sàn khoang."""
    flick = 0.92 + 0.08 * math.sin(TAU * ph)
    for x0, w in ((-108, 22), (-44, 16), (22, 24)):
        g = cairo.LinearGradient(x0, -104, x0 + 40, -50)
        g.add_color_stop_rgba(0.0, LIGHT[0], LIGHT[1], LIGHT[2], 0.62 * flick)
        g.add_color_stop_rgba(0.8, LIGHT[0], LIGHT[1], LIGHT[2], 0.18 * flick)
        g.add_color_stop_rgba(1.0, LIGHT[0], LIGHT[1], LIGHT[2], 0.0)
        ctx.move_to(x0, -106)
        ctx.line_to(x0 + w, -106)
        ctx.line_to(x0 + w + 40, -50)
        ctx.line_to(x0 + 40, -50)
        ctx.close_path()
        ctx.set_source(g)
        ctx.fill()
    # vệt sáng loang trên sàn khoang
    _poly(ctx, [(-100, -52), (-30, -52), (-12, -44), (-96, -44)], LIGHT, outline=False)
    ctx.save()
    _poly(ctx, [(-100, -52), (-30, -52), (-12, -44), (-96, -44)], LIGHT, outline=False)
    ctx.restore()


def _log_shadow(ctx, dx):
    """Bóng thanh húc đổ lên vách sau, hướng về phải."""
    g = cairo.LinearGradient(0, LOG_Y + 10, 0, LOG_Y + 26)
    g.add_color_stop_rgba(0.0, 0, 0, 0, 0.0)
    g.add_color_stop_rgba(1.0, 0, 0, 0, 0.55)
    ctx.rectangle(-118 + dx * 0.2, LOG_Y + 10, 230, 14)
    ctx.set_source(g)
    ctx.fill()


def _interior_props(ctx, kit):
    """Đạo cụ bên trong, tách lớp rõ: giá giáo trái, khiên treo, giỏ rơm phải."""
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    # giá giáo dọc bên trái, thân cao và sáng đầu giáo
    for x in (-118, -104):
        _seg(ctx, (x, -102), (x, -62), 3.0, WOOD_D)
    _seg(ctx, (-120, -86), (-100, -86), 3.0, WOOD_D)
    for x in (-115, -110, -106):
        _seg(ctx, (x, -102), (x + 2, -100 - 10), 2.2, IRON_HI)
    # khiên tròn treo vách
    for x in (34, 60, 86):
        _circle(ctx, x, -74, 12, (0.62, 0.48, 0.25), lw=1.8)
        ctx.arc(x, -74, 7, 0, TAU)
        ctx.set_line_width(1.2)
        _rgba(ctx, (0.40, 0.28, 0.12))
        ctx.stroke()
        _circle(ctx, x, -74, 2.8, trim, outline=False)
    # giỏ rơm góc phải
    _poly(ctx, [(98, -64), (124, -64), (120, -54), (102, -54)], STRAW, lw=1.5)
    for i in range(4):
        _seg(ctx, (102 + i * 6, -62), (104 + i * 6, -56), 1.0, shade(STRAW, 0.6), outline=False)


def _crew(ctx, kit, ph):
    units = ("spear", "sword_shield", "spear")
    for i, x in enumerate((-86, -44, -2)):
        ctx.save()
        ctx.translate(x, -50)
        ctx.scale(0.62, 0.62)
        draw_human(ctx, kit, units[i], "idle", (ph + i * 0.25) % 1.0, 1.0)
        ctx.restore()


def _log(ctx, dx, bob, broken, trim):
    px, py = -132 + dx, LOG_Y + bob
    ctx.save()
    ctx.translate(px, py)
    if broken:
        ctx.rotate(0.22)
    _seg(ctx, (0, 0), (300, 0), 26, WOOD)
    _seg(ctx, (2, -8), (296, -8), 3, mix(WOOD, (1, 1, 1), 0.3), outline=False)
    _seg(ctx, (2, 8), (296, 8), 3, WOOD_D, outline=False)
    for x in (30, 150, 255):
        _seg(ctx, (x, -13), (x, 13), 1.5, shade(WOOD, 0.6), outline=False)
    for x in (70, 200):
        _seg(ctx, (x, -13), (x, 13), 6, IRON, outline=False)
    _poly(ctx, [(240, -13), (250, -13), (250, 13), (240, 13)], trim, lw=1.0)
    # đầu húc sắt
    _poly(ctx, [(298, -17), (330, -10), (336, 0), (330, 10), (298, 17)], IRON, lw=2.0)
    _seg(ctx, (300, -13), (326, -7), 2, IRON_HI, outline=False)
    for x, y in ((310, -8), (310, 8), (322, 0)):
        _circle(ctx, x, y, 2.2, (0.22, 0.22, 0.24), lw=0.8)
    ctx.restore()


def _ropes(ctx, dx, bob, broken):
    if broken:
        return
    rope = (0.85, 0.76, 0.55)
    for x_roof, x_log in ((-70, -110), (30, 10)):
        _seg(ctx, (x_roof, -106), (x_log + dx, LOG_Y + bob - 6), 2.4, rope, outline=False)


def _roof(ctx, kit, broken):
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    flag = hex2rgb(kit.get("mau_co", "#B71C1C"))
    ctx.save()
    if broken:
        ctx.translate(-138, -108)
        ctx.rotate(0.12)
        ctx.translate(138, 108)
    _poly(ctx, [(-138, -108), (-122, -146), (108, -146), (134, -108)], HIDE, lw=2.2)
    _poly(ctx, [(-138, -108), (-122, -146), (-98, -146), (-116, -108)],
          mix(HIDE, (1, 1, 0.9), 0.35), outline=False)
    _poly(ctx, [(108, -146), (134, -108), (112, -108), (96, -146)],
          shade(HIDE, 0.5), outline=False)
    for row in range(3):
        y = -132 + row * 10
        for j in range(9):
            x = -116 + j * 26 + (row % 2) * 13
            ctx.arc(x, y, 7, 0, math.pi)
            ctx.set_line_width(1.1)
            _rgba(ctx, shade(HIDE, 0.6))
            ctx.stroke()
    _seg(ctx, (-138, -108), (134, -108), 6, trim)
    _seg(ctx, (-120, -145), (104, -145), 3, mix(HIDE, (1, 1, 1), 0.55), outline=False)
    _seg(ctx, (30, -146), (30, -196), 3, WOOD_D)
    _poly(ctx, [(30, -196), (-4, -190), (0, -178), (30, -180)], flag, lw=1.2)
    ctx.restore()


def _rails(ctx):
    # lan can thấp và hai cột đứng; giữa để hở cửa sổ cho khán giả thấy khoang
    _poly(ctx, [(-128, -108), (108, -108), (108, -102), (-128, -102)], shade(HIDE, 0.85), lw=1.5)
    _poly(ctx, [(-128, -62), (108, -62), (108, -54), (-128, -54)], shade(HIDE, 0.7), lw=1.5)
    for x in (-128, -40, 48, 108):
        _seg(ctx, (x, -102), (x, -54), 3.0, shade(HIDE, 0.55), outline=False)


def _front_flap(ctx):
    _poly(ctx, [(112, -108), (134, -108), (136, -84), (116, -82), (110, -92)],
          shade(HIDE, 0.85), lw=1.8)


def _flames(ctx, ph, base_x, base_y, n, w, h):
    for i in range(n):
        f = 0.6 + 0.4 * math.sin(TAU * (ph * 2 + i * 0.37))
        x = base_x + i * w
        _poly(ctx, [(x, base_y), (x + w * 0.25, base_y - h * 0.6 * f), (x + w * 0.5, base_y - h * f),
                    (x + w * 0.75, base_y - h * 0.5 * f), (x + w, base_y)], (1.0, 0.45, 0.1), outline=False)
        _poly(ctx, [(x + w * 0.2, base_y), (x + w * 0.5, base_y - h * 0.5 * f), (x + w * 0.8, base_y)],
              (1.0, 0.9, 0.35), outline=False)


def _smoke(ctx, ph):
    for k in range(5):
        t = (ph + k / 5.0) % 1.0
        x = -60 + k * 50 + 20 * t
        y = -160 - 120 * t
        r = 14 + 40 * t
        ctx.arc(x, y, r, 0, TAU)
        _rgba(ctx, (0.25, 0.23, 0.22), 0.45 * (1 - t))
        ctx.fill()


def _ram_sparks(ctx, dx, ph):
    tip = (204.0 + dx, LOG_Y)
    for i in range(5):
        a = math.radians(-60 + i * 30 + 10 * math.sin(TAU * ph))
        ex = tip[0] + 14 * math.cos(a)
        ey = tip[1] + 14 * math.sin(a)
        _seg(ctx, tip, (ex, ey), 1.5, (1.0, 0.85, 0.4), outline=False)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ xe phá cổng. Gốc tọa độ = điểm chạm đất giữa hai bánh gần.
    anim: idle | ram (húc). state: normal | burning | broken."""
    kit = kit or {}
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    broken = state == "broken"
    burning = state == "burning"

    dx, rung = _ram_phase(ph) if anim == "ram" else (0.0, 0.0)
    ph_loop = ph % 1.0

    ctx.save()
    _shadow(ctx, dx)
    ctx.translate(0, -rung * 0.5)

    _wheel(ctx, -74, GROUND_Y - 24, 24, rot=ph_loop * TAU, dark=True)
    _wheel(ctx, 90, GROUND_Y - 24, 24, rot=ph_loop * TAU, dark=True)

    _chassis(ctx)
    _interior_back(ctx)
    _light_shafts(ctx, ph_loop)
    _log_shadow(ctx, dx)
    _interior_props(ctx, kit)
    _ropes(ctx, dx, 0.0, broken)
    _log(ctx, dx, 0.0, broken, trim)
    _crew(ctx, kit, ph_loop)

    _wheel(ctx, -92, GROUND_Y - 24, 24, rot=ph_loop * TAU)
    if not broken:
        _wheel(ctx, 72, GROUND_Y - 24, 24, rot=ph_loop * TAU)
    else:
        _seg(ctx, (72, -24), (60, -4), 4, WOOD_D)

    _rails(ctx)
    _roof(ctx, kit, broken)
    _front_flap(ctx)

    if burning:
        _flames(ctx, ph_loop, -120, -120, 8, 28, 36)
        _flames(ctx, ph_loop + 0.3, 20, -140, 6, 24, 28)
        _smoke(ctx, ph_loop)
    elif broken:
        _smoke(ctx, ph_loop)

    if rung > 0.5:
        _ram_sparks(ctx, dx, ph_loop)

    ctx.restore()
