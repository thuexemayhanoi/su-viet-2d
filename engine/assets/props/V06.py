# -*- coding: utf-8 -*-
"""V06 - Nỏ thần tý (nỏ mạnh của quân Tống, thế kỷ 11). Đạo cụ cầm tay vẽ bằng cairo.
Gốc (0,0) = chỗ cầm tay; nòng nỏ hướng sang phải. 100 đơn vị = 1,8 m.
Nguồn sáng: trên-trái. Mọi mảng sáng nằm trên-trái, mảng tối dưới-phải, bóng đổ lệch xuống-phải.
Có hộp tên xếp nhiều mũi (magazine) đặc trưng của nỏ thần tý."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, mix, shade, OUTLINE

META = {"id": "V06", "ten": "Nỏ thần tý", "length_m": 0.95, "kind": "prop"}

TAU = math.tau
WOOD = (0.40, 0.20, 0.10)
WOOD_HI = mix(WOOD, (1.0, 0.9, 0.7), 0.35)
WOOD_SH = shade(WOOD, 0.55)
WOOD_DK = shade(WOOD, 0.40)
HORN = (0.86, 0.72, 0.45)
HORN_HI = mix(HORN, (1.0, 0.98, 0.9), 0.5)
HORN_SH = shade(HORN, 0.7)
BRONZE = (0.74, 0.58, 0.28)
BRONZE_HI = mix(BRONZE, (1.0, 0.95, 0.7), 0.5)
BRONZE_SH = shade(BRONZE, 0.7)
IRON = (0.55, 0.56, 0.60)
IRON_HI = (0.88, 0.89, 0.92)
STRING = (0.93, 0.90, 0.84)
BOLT = (0.80, 0.70, 0.52)
BOLT_HI = mix(BOLT, (1.0, 1.0, 0.9), 0.4)
FEATHER = (0.86, 0.83, 0.76)
SHADOW = (0.06, 0.04, 0.03)
FLAME_HOT = (1.0, 0.92, 0.35)
FLAME_MID = (1.0, 0.55, 0.12)
SMOKE = (0.25, 0.23, 0.22)

STOCK = [(-14, -6), (28, -5), (31, -3), (31, 3), (28, 5), (-12, 6), (-14, 2)]
BUTT = [(-17, -8), (-10, -8), (-10, 8), (-17, 6)]
MAG = [(-6, -16), (20, -16), (21, -7), (-6, -7)]
BOLT_Y = -4
BOLT_TAIL, BOLT_TIP = -4, 42
UPPER_LIMB = [(32, -4), (40, -10), (42, -22), (33, -30)]
LOWER_LIMB = [(32, 4), (40, 10), (42, 22), (33, 30)]
UPPER_BROKEN = [(32, -4), (39, -9), (40, -15), (38, -16)]
SHADOW_OFF = (4.0, 6.0)   # một hướng bóng cho mọi vật


def _rgba(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _fillpath(ctx, pts, rgb, a=1.0, dx=0.0, dy=0.0):
    ctx.move_to(pts[0][0] + dx, pts[0][1] + dy)
    for p in pts[1:]:
        ctx.line_to(p[0] + dx, p[1] + dy)
    ctx.close_path()
    _rgba(ctx, rgb, a)
    ctx.fill()


def _shadow_seg(ctx, p, q, w, a):
    """Bóng nét thẳng, lệch theo SHADOW_OFF, alpha thấp để mép mềm."""
    ctx.new_path()
    ctx.set_line_cap(1)
    ctx.set_line_width(w)
    _rgba(ctx, SHADOW, a)
    ctx.move_to(p[0] + SHADOW_OFF[0], p[1] + SHADOW_OFF[1])
    ctx.line_to(q[0] + SHADOW_OFF[0], q[1] + SHADOW_OFF[1])
    ctx.stroke()


def _ease(k):
    k = max(0.0, min(1.0, k))
    return k * k * (3 - 2 * k)


def _state(anim, ph):
    """Trả về (độ căng dây 0..1, có mũi tên trên nỏ, tiến độ bay 0..1 hoặc None, góc xoay độ)."""
    if anim == "reload":
        return _ease(ph / 0.8), ph >= 0.85, None, 0.0
    if anim in ("aim", "attack", "fire", "shoot"):
        fly = (ph - 0.45) / 0.35 if 0.45 <= ph < 0.80 else None
        if ph < 0.45:
            return 1.0, True, None, -6 + 4 * (ph / 0.45)
        if ph < 0.55:
            return 1.0 - (ph - 0.45) / 0.10, False, fly, -2.0
        return _ease((ph - 0.55) / 0.45), ph >= 0.9, fly, 0.0
    if anim == "idle":
        return 1.0, True, None, 1.5 * math.sin(TAU * ph)
    return 1.0, True, None, 0.0


def _cpath(ctx, p, dx=0.0, dy=0.0):
    ctx.new_path()
    ctx.move_to(p[0][0] + dx, p[0][1] + dy)
    ctx.curve_to(p[1][0] + dx, p[1][1] + dy, p[2][0] + dx, p[2][1] + dy, p[3][0] + dx, p[3][1] + dy)


def _curve(ctx, p, col, w=4.5, hi=None, sh=None, shadow_a=0.0):
    """Nét cong có viền: bóng mềm (2 lớp) -> viền -> bóng tối -> màu gốc -> dải sáng trên-trái."""
    ctx.set_line_cap(1)
    if shadow_a > 0:
        for k, a in ((1.0, 0.5), (2.5, 0.5)):
            _cpath(ctx, p, SHADOW_OFF[0] * 0.6 + k * 0.4, SHADOW_OFF[1] * 0.6 + k * 0.4)
            ctx.set_line_width(w + 1.5 + k)
            _rgba(ctx, SHADOW, shadow_a * a)
            ctx.stroke()
    _cpath(ctx, p)
    ctx.set_line_width(w + 2.5)
    _rgba(ctx, OUTLINE)
    ctx.stroke()
    if sh is not None:
        _cpath(ctx, p, 0.9, 0.9)
        ctx.set_line_width(w)
        _rgba(ctx, sh)
        ctx.stroke()
    _cpath(ctx, p)
    ctx.set_line_width(w)
    _rgba(ctx, col)
    ctx.stroke()
    if hi is not None:
        _cpath(ctx, p, -0.9, -0.9)
        ctx.set_line_width(w * 0.3)
        _rgba(ctx, hi, 0.85)
        ctx.stroke()


def _limbs(ctx, broken):
    if broken:
        _curve(ctx, UPPER_BROKEN, HORN, w=4.5, hi=HORN_HI, sh=HORN_SH, shadow_a=0.16)
        _poly(ctx, [(38, -16), (45, -13), (47, -7), (43, -9)], HORN_SH, lw=1.8)
    else:
        _curve(ctx, UPPER_LIMB, HORN, w=4.5, hi=HORN_HI, sh=HORN_SH, shadow_a=0.16)
        _curve(ctx, [(34, -3), (39, -9), (40, -20), (34, -26)], HORN_SH, w=1.0)
        _circle(ctx, 33, -30, 2.4, BRONZE, lw=1.0)
        _circle(ctx, 32.4, -30.8, 0.9, BRONZE_HI, outline=False)
    _curve(ctx, LOWER_LIMB, HORN, w=4.5, hi=HORN_HI, sh=HORN_SH, shadow_a=0.16)
    _circle(ctx, 33, 30, 2.4, BRONZE, lw=1.0)
    _circle(ctx, 32.4, 29.2, 0.9, BRONZE_HI, outline=False)
    # đai đồng gắn cung vào thân
    _poly(ctx, [(30, -7), (35, -7), (35, 7), (30, 7)], BRONZE, lw=1.2)
    _seg(ctx, (30.6, -6.2), (30.6, 6.2), 0.8, BRONZE_HI, outline=False)
    _seg(ctx, (34.2, -6.2), (34.2, 6.2), 0.8, BRONZE_SH, outline=False)


def _string(ctx, draw, broken):
    """Dây có bóng mờ lệch xuống-phải, lớp sáng nhỏ trên-trái."""
    ctx.set_line_cap(1)
    if broken:
        ctx.new_path()
        ctx.set_line_width(1.3)
        _rgba(ctx, STRING)
        ctx.move_to(33, 30)
        ctx.curve_to(22, 12, 24, -6, 36, -14)
        ctx.stroke()
        return
    nx = 33 - 22 * draw
    for dx, dy, col, w, a in ((SHADOW_OFF[0] * 0.5, SHADOW_OFF[1] * 0.5, SHADOW, 1.4, 0.22),
                              (0, 0, STRING, 1.3, 1.0), (-0.4, -0.4, (1, 1, 1), 0.5, 1.0)):
        ctx.new_path()
        ctx.set_line_width(w)
        _rgba(ctx, col, a)
        ctx.move_to(33 + dx, -30 + dy); ctx.line_to(nx + dx, 0 + dy); ctx.line_to(33 + dx, 30 + dy)
        ctx.stroke()
    _circle(ctx, nx, 0, 2.2, WOOD_SH, outline=False)
    _circle(ctx, nx - 0.6, -0.6, 0.8, WOOD_HI, outline=False)


def _stirrup(ctx):
    """Bàn đạp đồng nối vào đáy thân qua một thanh giằng, chỗ chân đạp."""
    _seg(ctx, (24, 5), (24, 9), 2.2, BRONZE)
    _seg(ctx, (21, 5), (21, 15), 2.4, BRONZE)
    _seg(ctx, (21, 15), (33, 15), 2.4, BRONZE)
    _seg(ctx, (33, 15), (33, 5), 2.4, BRONZE)
    _seg(ctx, (20.4, 5), (20.4, 14), 0.8, BRONZE_HI, outline=False)
    _seg(ctx, (22, 15.8), (32, 15.8), 0.8, BRONZE_SH, outline=False)


def _stock(ctx, broken):
    _poly(ctx, STOCK, WOOD, lw=2.0)
    _poly(ctx, BUTT, WOOD_SH, lw=2.0)
    # ánh sáng trên-trái: dải sáng mép trên, rồi dải sáng mờ ở giữa thân
    _poly(ctx, [(-12, -5.8), (28, -4.8), (28, -3.6), (-12, -4.6)], WOOD_HI, outline=False)
    _seg(ctx, (-12, -5.2), (28, -4.2), 0.9, mix(WOOD_HI, (1, 1, 1), 0.3), outline=False)
    # chuyển tối mép dưới-phải để thân có khối
    _poly(ctx, [(-12, 2.6), (28, 1.6), (28, 5), (-12, 6)], WOOD_SH, outline=False)
    _poly(ctx, [(-12, 4.6), (28, 3.8), (28, 5), (-12, 6)], WOOD_DK, outline=False)
    _seg(ctx, (-8, BOLT_Y + 0.5), (28, BOLT_Y + 0.5), 1.4, WOOD_SH, outline=False)
    _seg(ctx, (-10, 1.5), (26, 1.8), 0.6, WOOD_SH, outline=False)
    # khối gắn cung bọc đồng
    _poly(ctx, [(27, -7), (34, -7), (34, 7), (27, 7)], BRONZE, lw=1.5)
    _poly(ctx, [(27.8, -6.2), (33, -6.2), (33, -4.6), (27.8, -4.6)], BRONZE_HI, outline=False)
    _poly(ctx, [(27.8, 4.6), (33, 4.6), (33, 6.2), (27.8, 6.2)], BRONZE_SH, outline=False)
    _circle(ctx, 30, -3, 1.0, BRONZE_SH, outline=False)
    _circle(ctx, 30, 3, 1.0, BRONZE_SH, outline=False)
    if broken:
        _seg(ctx, (8, -5), (12, 4), 1.0, OUTLINE, outline=False)


def _magazine(ctx, broken):
    """Hộp tên xếp nhiều mũi đặt trên thân nỏ, đặc trưng của nỏ thần tý."""
    if broken:
        return
    _fillpath(ctx, MAG, SHADOW, 0.18, SHADOW_OFF[0] * 0.5, SHADOW_OFF[1] * 0.5)
    # đuôi lông mũi tên ló ra khỏi miệng hộp (xếp so le)
    for i in range(4):
        x = -3 + i * 6
        _poly(ctx, [(x - 1.6, -16), (x + 1.6, -16), (x, -21)], FEATHER, lw=0.9)
    _poly(ctx, MAG, WOOD, lw=1.8)
    # ánh sáng trên-trái và bóng dưới-phải của hộp
    _poly(ctx, [(-5.2, -15.2), (19, -15.2), (19, -13.6), (-5.2, -13.6)], WOOD_HI, outline=False)
    _poly(ctx, [(-5.2, -8.4), (20, -8.4), (20, -7.2), (-5.2, -7.2)], WOOD_SH, outline=False)
    for x in (-1.5, 7.5, 16):
        _seg(ctx, (x, -15.5), (x, -7.5), 0.9, WOOD_SH, outline=False)
    # hai nẹp đồng ôm hộp
    for x in (-3.2, 15.6):
        _poly(ctx, [(x, -16.4), (x + 2.2, -16.4), (x + 2.2, -6.6), (x, -6.6)], BRONZE, lw=1.0)
        _seg(ctx, (x + 0.5, -15.6), (x + 0.5, -7.6), 0.6, BRONZE_HI, outline=False)


def _bolt(ctx, dx=0.0, alpha=1.0):
    ctx.save()
    ctx.translate(dx, 0)
    if alpha < 1.0:
        ctx.push_group()
    _shadow_seg(ctx, (BOLT_TAIL, BOLT_Y), (BOLT_TIP - 4, BOLT_Y), 3.4, 0.22)
    _seg(ctx, (BOLT_TAIL, BOLT_Y), (BOLT_TIP - 4, BOLT_Y), 2.4, BOLT)
    _seg(ctx, (BOLT_TAIL, BOLT_Y - 0.8), (BOLT_TIP - 4, BOLT_Y - 0.8), 0.7, BOLT_HI, outline=False)
    _seg(ctx, (BOLT_TAIL, BOLT_Y + 0.9), (BOLT_TIP - 4, BOLT_Y + 0.9), 0.7, WOOD_SH, outline=False)
    _poly(ctx, [(BOLT_TIP - 5, BOLT_Y - 3), (BOLT_TIP + 2, BOLT_Y), (BOLT_TIP - 5, BOLT_Y + 3)], IRON, lw=1.0)
    _poly(ctx, [(BOLT_TIP - 4, BOLT_Y - 2), (BOLT_TIP + 1, BOLT_Y - 0.4), (BOLT_TIP - 4, BOLT_Y - 0.8)], IRON_HI, outline=False)
    _poly(ctx, [(BOLT_TAIL, BOLT_Y), (BOLT_TAIL + 7, BOLT_Y - 5), (BOLT_TAIL + 9, BOLT_Y),
                (BOLT_TAIL + 7, BOLT_Y + 3)], FEATHER, lw=1.0)
    if alpha < 1.0:
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(max(0.0, alpha))
    ctx.restore()


def _glow(ctx, cx, cy, r, rgb, a):
    """Vầng sáng lan tỏa do lửa phát ra, không phải bóng."""
    g = cairo.RadialGradient(cx, cy, 0, cx, cy, r)
    g.add_color_stop_rgba(0, rgb[0], rgb[1], rgb[2], a)
    g.add_color_stop_rgba(1, rgb[0], rgb[1], rgb[2], 0.0)
    ctx.new_path()
    ctx.set_source(g)
    ctx.arc(cx, cy, r, 0, TAU)
    ctx.fill()


def _guard_and_trigger(ctx):
    """Vòng bảo vệ cò bằng đồng bao quanh cò, rồi tới cò gỗ."""
    _seg(ctx, (-2, 3), (-2, 12), 1.8, BRONZE)
    _seg(ctx, (-2, 12), (10, 12), 1.8, BRONZE)
    _seg(ctx, (10, 12), (10, 4), 1.8, BRONZE)
    _seg(ctx, (-2.6, 3), (-2.6, 11), 0.6, BRONZE_HI, outline=False)
    _poly(ctx, [(0, 5), (7, 5), (9, 19), (3, 21)], WOOD, lw=1.8)
    _seg(ctx, (0.8, 7), (2.2, 18), 1.0, WOOD_HI, outline=False)
    _seg(ctx, (6.2, 8), (7.8, 18), 1.0, WOOD_SH, outline=False)
    _seg(ctx, (3, 9), (4, 14), 2.0, BRONZE)
    _circle(ctx, 3.6, 9.6, 0.7, BRONZE_HI, outline=False)


def _stock_shadow(ctx):
    """Bóng thân nỏ ba lớp alpha giảm dần, lệch cùng SHADOW_OFF: mép mềm, không bậc."""
    for k, a in ((0.4, 0.10), (0.7, 0.10), (1.0, 0.08)):
        dx, dy = SHADOW_OFF[0] * k, SHADOW_OFF[1] * k
        _fillpath(ctx, STOCK, SHADOW, a, dx, dy)
        _fillpath(ctx, BUTT, SHADOW, a, dx, dy)


def _flames(ctx, ph):
    """Ngọn lửa cháy trên mũi tên và thân nỏ, có khói bay lên."""
    flick = math.sin(TAU * ph * 3)
    for i in range(4):
        x = 2 + i * 8
        r = 3.5 + 1.8 * math.sin(TAU * ph * 3 + i * 1.7)
        y = -9 - (i % 2) * 3
        _circle(ctx, x, y, r, FLAME_MID, outline=False)
        _circle(ctx, x, y + 1.5, r * 0.5, FLAME_HOT, outline=False)
        _circle(ctx, x + 2 * flick, y - 9 - i, 3 + i * 0.5, SMOKE, outline=False)
    _circle(ctx, BOLT_TIP + 6, BOLT_Y, 5 + 1.5 * flick, FLAME_MID, outline=False)
    _circle(ctx, BOLT_TIP + 8, BOLT_Y - 1, 2.5 + flick, FLAME_HOT, outline=False)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ nỏ thần tý. Gốc = chỗ cầm; state: normal | burning | broken."""
    ph = ph % 1.0
    draw_amt, loaded, fly, rot = _state(anim, ph)
    broken = state == "broken"
    burning = state == "burning"

    ctx.save()
    ctx.rotate(math.radians(rot))

    _stock_shadow(ctx)
    _stirrup(ctx)
    _limbs(ctx, broken)
    _string(ctx, draw_amt, broken)
    _stock(ctx, broken)
    _magazine(ctx, broken)
    if loaded and not broken:
        _bolt(ctx)
    if fly is not None and fly < 1.0 and not broken:
        _bolt(ctx, 240 * fly, 1.0 - fly)
    _guard_and_trigger(ctx)
    if burning:
        flick = 0.85 + 0.15 * math.sin(TAU * ph * 3)
        _glow(ctx, BOLT_TIP, BOLT_Y, 34 * flick, FLAME_MID, 0.30)
        _glow(ctx, 14, -6, 26 * flick, FLAME_MID, 0.18)
        _flames(ctx, ph)

    ctx.restore()
