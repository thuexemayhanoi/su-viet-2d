# -*- coding: utf-8 -*-
"""CV22 - Xe chở súng (gun cart), Tây Sơn - Nguyễn Thanh, phim P48–P50.
Phương tiện kéo bằng càng và dây. Gốc (0,0) = điểm chạm đất giữa hai bánh, hướng sang phải.
100 đơn vị = 1,8 m. state: normal | burning | broken.
Nguồn sáng: trên-trái. Mặt tối ở phải/dưới, bóng đổ hắt về phải."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, show_text_upright

META = {"id": "CV22", "ten": "Xe chở súng", "length_m": 2.6, "kind": "vehicle"}

TAU = math.tau
WOOD = (0.47, 0.32, 0.18)
WOOD_DK = shade(WOOD, 0.62)
WOOD_LT = mix(WOOD, (1.0, 0.92, 0.72), 0.30)
IRON = (0.27, 0.26, 0.25)
IRON_LT = mix(IRON, (1.0, 1.0, 1.0), 0.35)
IRON_DK = shade(IRON, 0.45)
ROPE = (0.86, 0.78, 0.58)
ROPE_DK = (0.52, 0.44, 0.26)
BALL = (0.22, 0.21, 0.20)
SMOKE = (0.35, 0.35, 0.36)
CLOTH = (0.80, 0.74, 0.60)
INNER = (0.20, 0.13, 0.08)
WHEEL_R = 32.0
WHEEL_C = (-12.0, -32.0)  # tâm bánh gần; đáy bánh chạm y = 0


def _rgba(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ellipse(ctx, cx, cy, rx, ry, rgb, a=1.0):
    ctx.save()
    ctx.new_path()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _rgba(ctx, rgb, a)
    ctx.fill()


def _arc(ctx, cx, cy, r, a0, a1):
    ctx.new_path()
    ctx.arc(cx, cy, r, a0, a1)


def _fillpoly(ctx, pts, rgb, a=1.0):
    ctx.new_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _rgba(ctx, rgb, a)
    ctx.fill()


def _circ(ctx, x, y, r, rgb, lw=2.0, outline=True):
    ctx.new_path()
    ctx.arc(x, y, r, 0, TAU)
    _rgba(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _rgba(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _gpoly(ctx, pts, c0, c1, x0, x1, lw=2.0, y0=0.0, y1=0.0):
    pat = cairo.LinearGradient(x0, y0, x1, y1)
    pat.add_color_stop_rgb(0.0, *c0)
    pat.add_color_stop_rgb(1.0, *c1)
    ctx.new_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source(pat)
    ctx.fill_preserve()
    ctx.set_line_width(lw)
    _rgba(ctx, OUTLINE)
    ctx.stroke()


def _wheel(ctx, cx, cy, rot, k=1.0):
    r = WHEEL_R
    _arc(ctx, cx, cy, r, 0, TAU)
    ctx.set_line_width(8); _rgba(ctx, OUTLINE); ctx.stroke()
    _arc(ctx, cx, cy, r, 0, TAU)
    ctx.set_line_width(5); _rgba(ctx, shade(WOOD, k)); ctx.stroke()
    # nan: phía đón sáng (trên-trái) sáng, phía khuất (dưới-phải) tối rõ
    for i in range(8):
        a = rot + i * TAU / 8
        lit = math.cos(a + math.pi * 0.75) > 0
        col = shade(WOOD, (1.05 if lit else 0.45) * k)
        _seg(ctx, (cx, cy), (cx + math.cos(a) * (r - 3), cy + math.sin(a) * (r - 3)),
             2.5, col, outline=False)
    # vành sáng trên-trái, bóng khuất dưới-phải đậm
    _arc(ctx, cx, cy, r - 2.5, math.pi * 1.05, math.pi * 1.5)
    ctx.set_line_width(1.6); _rgba(ctx, WOOD_LT, 0.95); ctx.stroke()
    _arc(ctx, cx, cy, r - 2.5, math.pi * 0.0, math.pi * 0.55)
    ctx.set_line_width(3.0); _rgba(ctx, INNER, 0.75 * k); ctx.stroke()
    _circ(ctx, cx, cy, 5.5, IRON, lw=1.5)
    _circ(ctx, cx - 1.5, cy - 1.5, 1.6, IRON_LT, outline=False)


def _cradle(ctx, x0, x1, y_bot):
    _gpoly(ctx, [(x0, -74), (x1, -74), (x1 + 2, y_bot), (x0 - 2, y_bot)],
           WOOD, WOOD_DK, x0, x1, lw=1.5)


def _barrel_y(x, lower):
    t = (x + 34.0) / 110.0
    return (-82.0 if lower else -96.0) - 8.0 * t


def _shadow(ctx):
    _fillpoly(ctx, [(-74, -1.0), (-40, -2.8), (158, -2.8), (168, -0.5), (60, 2.0), (-74, 2.0)], (0, 0, 0), 0.16)
    _fillpoly(ctx, [(-64, -1.2), (-30, -2.4), (136, -2.4), (146, -0.4), (50, 1.2), (-64, 1.2)], (0, 0, 0), 0.22)
    _ellipse(ctx, 118, -1.5, 36, 4.0, (0, 0, 0), 0.10)
    _ellipse(ctx, WHEEL_C[0], -1.2, 38, 5, (0, 0, 0), 0.42)
    _ellipse(ctx, 0, -1.0, 46, 3.5, (0, 0, 0), 0.35)
    # bóng cột cờ hắt về phải trên đất
    _fillpoly(ctx, [(-58, -0.6), (-56, -0.6), (-30, -1.6), (-32, -2.2)], (0, 0, 0), 0.28)


def _cargo(ctx, trim):
    # lòng thùng tối và nắp mở nghiêng bên trái
    _fillpoly(ctx, [(-56, -96), (-40, -96), (-40, -92), (-56, -92)], INNER, 0.9)
    _gpoly(ctx, [(-58, -98), (-38, -98), (-38, -94), (-58, -94)],
           mix(WOOD, (1, 0.95, 0.8), 0.25), WOOD_DK, -58, -38, lw=1.2, y0=-98, y1=-94)
    # hòm đạn gỗ: mặt sáng trái, tối phải
    _gpoly(ctx, [(-56, -92), (-40, -92), (-40, -74), (-56, -74)],
           mix(WOOD, (1, 0.9, 0.7), 0.12), WOOD_DK, -56, -40, lw=1.5, y0=-92, y1=-74)
    _seg(ctx, (-48, -92), (-48, -74), 1.2, WOOD_DK, outline=False)
    for yy in (-89, -78):
        _seg(ctx, (-56, yy), (-40, yy), 1.8, IRON, outline=False)
        _seg(ctx, (-56, yy - 0.6), (-40, yy - 0.6), 0.7, IRON_LT, outline=False)
    _circ(ctx, -53, -86, 1.0, IRON_DK, outline=False)
    _circ(ctx, -43, -86, 1.0, IRON_DK, outline=False)
    # bao thuốc súng vải, buộc dây đỏ
    _poly(ctx, [(-34, -74), (-22, -74), (-20, -86), (-35, -88)], CLOTH, lw=1.2)
    _seg(ctx, (-35, -82), (-21, -82), 1.6, trim, outline=False)
    _ellipse(ctx, 12, -58, 8, 4, WOOD_DK, 1.0)


def _cannonballs(ctx):
    # chồng đạn đá 6 quả (3-2-1), r lớn để đọc được
    balls = [(16, -80), (27, -80), (38, -80), (21, -91), (32, -91), (26, -101)]
    for (x, y) in balls:
        _circ(ctx, x, y, 6.0, BALL, lw=1.4)
        _circ(ctx, x - 2.0, y - 2.2, 1.9, (0.62, 0.61, 0.58), outline=False)
        _arc(ctx, x, y, 5.0, math.pi * 0.15, math.pi * 0.65)
        ctx.set_line_width(1.4); _rgba(ctx, (0.04, 0.04, 0.04), 0.85); ctx.stroke()


def _tools(ctx, trim):
    _seg(ctx, (40, -74), (50, -128), 2.2, WOOD_DK)
    _circ(ctx, 50, -130, 2.8, CLOTH, lw=1.0)
    _seg(ctx, (-2, -74), (-14, -116), 2.0, WOOD)
    _poly(ctx, [(-18, -116), (-10, -117), (-8, -122), (-16, -121)], ROPE, lw=1)
    # cuộn dây dự phòng nằm trước nòng, bên trái, viền đậm để đọc được
    for i in range(3):
        _circ(ctx, -30 + i * 0.5, -72 - i * 1.6, 6.2 - i * 0.8, ROPE, lw=1.4)
    _arc(ctx, -30, -72, 3.6, 0.3, 4.2)
    ctx.set_line_width(1.2); _rgba(ctx, ROPE_DK, 0.95); ctx.stroke()


def _wedge(ctx):
    _gpoly(ctx, [(-40, -6), (-22, -6), (-22, -14), (-40, -10)], WOOD_LT, WOOD_DK,
           -40, -22, lw=1.5, y0=-14, y1=-6)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    flag = hex2rgb(kit.get("mau_co", "#B71C1C"))
    moving = anim in ("walk", "run", "pull", "roll")
    spd = 2.0 if anim == "run" else 1.0
    roll = TAU * ph * spd if moving else 0.0
    bob = 1.2 * abs(math.sin(TAU * ph)) if moving else 0.0
    burning = state == "burning"
    broken = state == "broken"

    ctx.save()
    ctx.new_path()
    _shadow(ctx)

    if broken:
        ctx.translate(-12, 0)
        ctx.rotate(math.radians(-7))
        ctx.translate(12, 0)

    if not broken:
        _wheel(ctx, WHEEL_C[0] + 6, WHEEL_C[1], roll, 0.6)

    ctx.save()
    ctx.translate(0, -bob)
    _gpoly(ctx, [(-62, -56), (44, -56), (44, -49), (-62, -49)],
           WOOD_DK, shade(WOOD, 0.45), -62, 44, lw=2.0, y0=-56, y1=-49)
    _gpoly(ctx, [(-58, -74), (40, -74), (40, -56), (-58, -56)],
           mix(WOOD, (1, 0.9, 0.7), 0.15), shade(WOOD, 0.55), -58, 40, lw=2.0, y0=-74, y1=-56)
    for x in range(-50, 40, 15):
        _seg(ctx, (x, -73), (x, -57), 1.2, WOOD_DK, outline=False)
        _seg(ctx, (x + 1.4, -72), (x + 1.4, -58), 0.8, WOOD_LT, outline=False)
    _seg(ctx, (-58, -66), (40, -66), 1.6, trim, outline=False)
    _seg(ctx, (-58, -74), (40, -74), 3.5, WOOD_LT, outline=False)
    _seg(ctx, (-58, -57), (40, -57), 2.0, shade(WOOD, 0.4), outline=False)

    _cargo(ctx, trim)
    _cannonballs(ctx)
    _tools(ctx, trim)

    _cradle(ctx, -12, 10, -86)
    _cradle(ctx, 34, 50, -88)

    barrel = [(-34, -96), (76, -104), (86, -102), (86, -92), (76, -90), (-34, -82)]
    pat = cairo.LinearGradient(0, -104, 0, -82)
    pat.add_color_stop_rgb(0.0, *IRON_LT)
    pat.add_color_stop_rgb(0.45, *IRON)
    pat.add_color_stop_rgb(1.0, *IRON_DK)
    ctx.new_path(); ctx.move_to(*barrel[0])
    for p in barrel[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source(pat); ctx.fill_preserve()
    ctx.set_line_width(2.2); _rgba(ctx, OUTLINE); ctx.stroke()
    for xr in (-14, 18, 50):
        _seg(ctx, (xr, _barrel_y(xr, False)), (xr, _barrel_y(xr, True)), 2.5, trim, outline=False)
        _seg(ctx, (xr + 1, _barrel_y(xr, False) + 1), (xr + 1, _barrel_y(xr, True) - 1), 0.8,
             mix(trim, (1, 1, 1), 0.4), outline=False)
    _circ(ctx, -34, -89, 6, IRON, lw=1.5)
    _ellipse(ctx, 86, -97, 3.0, 5.5, (0.07, 0.06, 0.05))

    _gpoly(ctx, [(40, -64), (92, -46), (92, -40), (40, -58)], WOOD, WOOD_DK, 40, 92, lw=1.5, y0=-64, y1=-40)
    _seg(ctx, (40, -52), (92, -36), 4, WOOD_DK)
    _circ(ctx, 92, -40, 3, IRON, lw=1.2)
    _seg(ctx, (92, -40), (120, -32), 1.6, ROPE)
    _seg(ctx, (120, -32), (126, -30), 1.2, ROPE)

    # cột cờ đuôi, dây giằng đậm hơn để đọc được
    _seg(ctx, (-58, -74), (-58, -168), 3.5, WOOD)
    _seg(ctx, (-59.5, -74), (-59.5, -166), 1.0, WOOD_LT, outline=False)
    _seg(ctx, (-58, -150), (-40, -74), 1.3, ROPE_DK, outline=False)
    wave = 4 * math.sin(TAU * ph) if moving else 0.0
    _poly(ctx, [(-58, -166), (-98, -156 + wave), (-58, -142)], flag, lw=1.2)
    txt = kit.get("chu_tren_co") or ""
    if txt:
        ctx.select_font_face("Noto Serif CJK SC", 0, 1)
        size = 8 if len(txt) <= 3 else 6
        ctx.set_font_size(size)
        ext = ctx.text_extents(txt)
        ctx.move_to(-78 - ext.width / 2, -153 + wave * 0.5)
        _rgba(ctx, (1.0, 0.92, 0.55))
        show_text_upright(ctx, txt)

    if burning:
        for i in range(7):
            x = -54 + i * 14
            h = 12 + 9 * abs(math.sin(TAU * ph * 2 + i * 1.7))
            _poly(ctx, [(x - 6, -94), (x + 6, -94), (x + 1, -94 - h)], (1.0, 0.45, 0.10), outline=False)
            _poly(ctx, [(x - 3, -94), (x + 3, -94), (x, -94 - h * 0.55)], (1.0, 0.90, 0.35), outline=False)
        for i in range(4):
            t = (ph + i / 4.0) % 1.0
            cx, cy = -50 + 30 * t, -100 - 110 * t
            _arc(ctx, cx, cy, 6 + 14 * t, 0, TAU)
            _rgba(ctx, SMOKE, 0.45 * (1 - t))
            ctx.fill()
    ctx.restore()

    if not broken:
        _wheel(ctx, WHEEL_C[0], WHEEL_C[1], roll, 1.0)
        _wedge(ctx)
    else:
        _wheel(ctx, WHEEL_C[0], WHEEL_C[1], roll * 0.3, 0.85)
        _seg(ctx, (-20, -60), (2, -44), 4, WOOD_DK)

    ctx.restore()
