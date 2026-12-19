# -*- coding: utf-8 -*-
"""V33 - Súng hỏa mai (engine_type: musket), vẽ bằng cairo theo phong cách cắt giấy Sử Việt 2D.

Gốc tọa độ = chỗ tay cầm (báng/thân súng gần cò). Hướng nòng sang phải.
100 đơn vị = 1,8 m. Nguồn sáng chính từ phía trên-trái: mép trên sáng, mặt dưới tối,
bóng đổ lệch xuống-phải nhiều lớp, cộng bóng tiếp xúc dưới đất. Không chữ, không máu.
Chỉ dùng math, cairo và engine.rig."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix, OUTLINE

META = {"id": "V33", "ten": "Súng hỏa mai", "length_m": 1.44, "kind": "weapon"}

WOOD = (0.50, 0.33, 0.17)
WOOD_DARK = shade(WOOD, 0.62)
WOOD_LIGHT = mix(WOOD, (1.0, 0.90, 0.70), 0.45)
WOOD_RIM = mix(WOOD, (1.0, 0.95, 0.80), 0.70)
WOOD_UNDER = shade(WOOD, 0.45)
IRON = (0.24, 0.23, 0.22)
IRON_HI = (0.62, 0.62, 0.60)
IRON_DARK = (0.09, 0.09, 0.09)
LOCK = (0.36, 0.35, 0.33)
EMBER = (0.95, 0.30, 0.08)
SHADOW = (0.05, 0.04, 0.03)

# Báng: má tựa ở trên, gót báng sau, mũi báng dưới
STOCK = [(-33, -19), (-28, -23), (-18, -20), (-8, -16), (8, -10.5), (11, -4), (3, -1), (-12, 1.5),
         (-27, 2.5), (-33, 0)]
BARREL_Y = -6.0
BORE_X = 50.0


def _rgba(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _grad_poly(ctx, pts, stops, lw=1.4):
    """Đa giác tô gradient dọc (ánh sáng từ trên xuống), có viền nâu sẫm."""
    ys = [p[1] for p in pts]
    pat = cairo.LinearGradient(0, min(ys), 0, max(ys))
    for off, rgb in stops:
        pat.add_color_stop_rgb(off, rgb[0], rgb[1], rgb[2])
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source(pat)
    ctx.fill_preserve()
    ctx.set_line_width(lw)
    _rgba(ctx, OUTLINE)
    ctx.stroke()


def _tube(ctx, x0, x1, w, y=BARREL_Y):
    """Nòng hình trụ: viền, gradient dọc, dải sáng trên mặt trụ và bóng dưới."""
    ctx.set_line_cap(1)
    ctx.set_line_width(w + 2.2)
    _rgba(ctx, OUTLINE)
    ctx.move_to(x0, y); ctx.line_to(x1, y); ctx.stroke()
    pat = cairo.LinearGradient(0, y - w / 2, 0, y + w / 2)
    pat.add_color_stop_rgb(0.0, *IRON_HI)
    pat.add_color_stop_rgb(0.35, *IRON)
    pat.add_color_stop_rgb(1.0, *IRON_DARK)
    ctx.set_line_width(w)
    ctx.set_source(pat)
    ctx.move_to(x0, y); ctx.line_to(x1, y); ctx.stroke()
    # dải phản quang trên đỉnh trụ (nguồn sáng trên-trái)
    _seg(ctx, (x0 + 1, y - w * 0.28), (x1 - 1, y - w * 0.28), 0.9, mix(IRON_HI, (1, 1, 1), 0.4), outline=False)


def _puff(ctx, x, y, r, a):
    _rgba(ctx, (0.82, 0.82, 0.80), a)
    ctx.arc(x, y, r, 0, math.tau)
    ctx.fill()


def _cast_shadow(ctx):
    """Bóng đổ 3 lớp lệch xuống-phải, cộng bóng tiếp xúc mềm dưới báng và nòng."""
    # bóng tiếp xúc: ellipse dẹt dưới gót và đáy báng
    for k, (rx, ry, a) in enumerate(((36, 5.5, 0.10), (30, 3.6, 0.14), (22, 2.2, 0.20))):
        ctx.save()
        ctx.translate(-8 + 2 * k, 5.0)
        ctx.scale(rx, ry)
        ctx.arc(0, 0, 1.0, 0, math.tau)
        ctx.restore()
        _rgba(ctx, SHADOW, a)
        ctx.fill()
    for k, (dx, dy, a) in enumerate(((7.0, 9.0, 0.08), (5.0, 7.0, 0.11), (3.0, 5.0, 0.15))):
        pts = [(x + dx, y + dy) for x, y in STOCK]
        _rgba(ctx, SHADOW, a)
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        ctx.close_path()
        ctx.fill()
        ctx.set_line_cap(1)
        ctx.set_line_width(7.0 - k)
        _rgba(ctx, SHADOW, a)
        ctx.move_to(-4 + dx, BARREL_Y + dy)
        ctx.line_to(BORE_X + dx, BARREL_Y + dy)
        ctx.stroke()


def _stock(ctx, brass):
    # gradient ba đoạn: sáng trên, gỗ giữa, tối dưới (mặt khuất)
    _grad_poly(ctx, STOCK, [(0.0, WOOD_LIGHT), (0.40, WOOD), (0.80, WOOD_DARK), (1.0, WOOD_UNDER)])
    # má tựa sẫm, tách khỏi thân báng
    _poly(ctx, [(-19, -21), (-8, -17.5), (-8, -15), (-20, -18)], WOOD_DARK, lw=1.0)
    # mép trên rim sáng
    _seg(ctx, (-27, -22.5), (-18, -20.0), 1.5, WOOD_RIM, outline=False)
    _seg(ctx, (-18, -20.0), (-8, -16.5), 1.5, WOOD_RIM, outline=False)
    _seg(ctx, (-8, -16.5), (8, -11.2), 1.2, WOOD_RIM, outline=False)
    # vân gỗ
    for a, b in (((-24, -13), (-12, -10)), ((-22, -7), (0, -4)), ((-14, -15), (-2, -12))):
        _seg(ctx, a, b, 0.7, WOOD_DARK, outline=False)
    # bịt đồng gót báng với dải sáng
    _poly(ctx, [(-34, -20), (-28, -20), (-28, 1), (-34, 1)], brass, lw=1.5)
    _seg(ctx, (-31.5, -18), (-31.5, -3), 1.0, mix(brass, (1, 1, 1), 0.45), outline=False)
    # vòng treo dây đeo
    _circle(ctx, -30, -10, 1.8, brass, lw=1.0)
    # đinh tán đồng
    for x, y in ((-22, -16), (-14, -12)):
        _circle(ctx, x, y, 1.0, brass, lw=0.6)


def _trigger_guard(ctx, brass):
    """Cò kéo (vòng cò) bằng đồng: cung dày, có viền, đọc được ở cỡ nhỏ."""
    ctx.set_line_cap(1)
    ctx.set_line_width(4.6); _rgba(ctx, OUTLINE)
    ctx.move_to(3.5, -4.0); ctx.curve_to(3.5, 3.0, 13.5, 3.0, 13.5, -4.0); ctx.stroke()
    ctx.set_line_width(2.6); _rgba(ctx, brass)
    ctx.move_to(3.5, -4.0); ctx.curve_to(3.5, 3.0, 13.5, 3.0, 13.5, -4.0); ctx.stroke()
    _seg(ctx, (9.0, -3.8), (10.2, 0.4), 1.8, IRON, outline=False)


def _lock(ctx, brass, fired, ember, ph):
    # thân khóa
    _grad_poly(ctx, [(-2, -12.5), (10, -12.5), (10, -3.5), (-2, -3.5)],
               [(0.0, IRON_HI), (0.5, LOCK), (1.0, IRON)], lw=1.2)
    # bản thép (frizzen) hình L với điểm sáng
    _poly(ctx, [(6.5, -12.5), (11.5, -12.5), (11.5, -16.5), (9.0, -16.5), (8.6, -14.6), (6.5, -14.6)], IRON_HI, lw=1.0)
    _seg(ctx, (7.6, -15.8), (10.6, -15.8), 0.9, (0.9, 0.9, 0.88), outline=False)
    # chảo mồi và thuốc súng
    _poly(ctx, [(-1.0, -12.5), (4.5, -12.5), (4.5, -15.2), (-1.0, -15.2)], IRON_HI, lw=1.0)
    _poly(ctx, [(-0.2, -14.2), (3.8, -14.2), (3.8, -15.2), (-0.2, -15.2)], (0.12, 0.10, 0.09), outline=False)
    # cò: thân dày hình cổ ngỗng, ngàm đầu cò rõ
    piv = (2.0, -12.5)
    tip = (6.2, -9.5) if fired else (0.6, -22.0)
    mid = ((piv[0] + tip[0]) / 2 - 1.5, (piv[1] + tip[1]) / 2)
    ctx.set_line_cap(1)
    ctx.set_line_width(4.4); _rgba(ctx, OUTLINE)
    ctx.move_to(*piv); ctx.line_to(*mid); ctx.line_to(*tip); ctx.stroke()
    ctx.set_line_width(2.8); _rgba(ctx, IRON)
    ctx.move_to(*piv); ctx.line_to(*mid); ctx.line_to(*tip); ctx.stroke()
    jx, jy = tip
    _poly(ctx, [(jx - 3.2, jy - 0.6), (jx + 3.2, jy - 0.6), (jx + 1.4, jy + 4.2), (jx - 1.4, jy + 4.2)], IRON_HI, lw=1.0)
    _circle(ctx, piv[0], piv[1], 1.4, brass, lw=0.8)
    # vòng cò
    _trigger_guard(ctx, brass)
    # ngòi cháy và lửa đỏ ở đầu cò
    if ember:
        fl = 0.8 * math.sin(ph * math.tau * 5.0)
        _circle(ctx, jx, jy + 1.0, 2.6 + fl * 0.4, EMBER, outline=False)
        _circle(ctx, jx, jy + 1.0, 1.3, (1.0, 0.85, 0.35), outline=False)


def _barrel(ctx, x0, x1, brass):
    _tube(ctx, x0, x1, 5.2)
    # đai đồng quanh nòng gần khóa, có dải sáng
    if x0 <= 12 <= x1:
        _poly(ctx, [(10.5, -10.6), (13.8, -10.6), (13.8, -1.4), (10.5, -1.4)], brass, lw=1.0)
        _seg(ctx, (11.3, -9.8), (11.3, -2.4), 0.8, mix(brass, (1, 1, 1), 0.45), outline=False)


def _front(ctx, brass):
    """Nòng phía trước: đai, ngàm lưỡi lê, loe miệng, bậc ngắm, lỗ nòng."""
    _poly(ctx, [(28.5, -10.8), (32, -10.8), (32, -1.2), (28.5, -1.2)], brass, lw=1.0)
    # ngàm lưỡi lê dưới nòng (nhô rõ)
    _poly(ctx, [(23, -4.2), (30, -4.2), (30, -1.0), (23, -1.0)], IRON, lw=1.0)
    _seg(ctx, (24, -3.4), (29, -3.4), 0.7, IRON_HI, outline=False)
    # loe miệng nòng
    _poly(ctx, [(46, -8.8), (53, -10.8), (53, -1.6), (46, -3.6)], IRON, lw=1.2)
    _seg(ctx, (47, -9.8), (52, -10.6), 0.9, IRON_HI, outline=False)
    _circle(ctx, BORE_X + 2.0, BARREL_Y, 1.8, (0.03, 0.03, 0.03), outline=False)
    # bậc ngắm đầu nòng
    _poly(ctx, [(47.5, -8.8), (49.8, -8.8), (48.6, -12.2)], IRON, lw=1.0)


def _ramrod(ctx, brass, anim, ph):
    """Que thông nòng nằm trong rãnh dưới nòng với các vòng ferrule đồng."""
    if anim in ("load", "reload"):
        k = 0.5 - 0.5 * math.cos(math.tau * ph)
        d = 26.0 * k
        lift = 4.0 * k
        _seg(ctx, (16 + d, -2 - lift), (44 + d, -2 - lift), 1.8, WOOD_LIGHT)
        if k > 0.6:
            _circle(ctx, 44 + d, -2 - lift, 1.1, brass, lw=0.6)
    else:
        _seg(ctx, (16, -2.2), (40, -2.2), 1.8, WOOD_LIGHT, outline=False)
        _seg(ctx, (16, -2.2), (40, -2.2), 0.6, mix(WOOD_LIGHT, (1, 1, 1), 0.4), outline=False)
    _circle(ctx, 18, -2.2, 1.5, brass, lw=0.6)
    _circle(ctx, 32, -2.2, 1.5, brass, lw=0.6)


def _muzzle_flash(ctx, ph):
    k = 1.0 + 0.2 * math.sin(ph * math.tau * 12)
    _circle(ctx, BORE_X + 6, BARREL_Y, 7.5 * k, (1.0, 0.82, 0.30), outline=False)
    _circle(ctx, BORE_X + 9, BARREL_Y - 1, 4.4 * k, (1.0, 0.96, 0.72), outline=False)
    _poly(ctx, [(BORE_X + 2, BARREL_Y - 4), (BORE_X + 17, BARREL_Y - 10), (BORE_X + 13, BARREL_Y - 2)],
          (1.0, 0.70, 0.20), outline=False)


def _smoke_muzzle(ctx, ph):
    t = (ph - 0.55) % 1.0
    for i in range(4):
        u = (t + i * 0.25) % 1.0
        _puff(ctx, BORE_X + 4 + 30 * u, BARREL_Y - 3 - 22 * u, 3.5 + 11 * u, 0.55 * (1.0 - u))


def _burning(ctx, ph):
    """Trạng thái cháy: lưỡi lửa ở báng, khói bốc lên, tia lửa bay ra."""
    for i in range(4):
        bx = -8 + i * 5.0
        h = 11 + 4 * math.sin(math.tau * ph * 3 + i)
        _poly(ctx, [(bx, -14), (bx + 5, -14), (bx + 2.5, -14 - h)], (0.95, 0.42, 0.10), outline=False)
        _poly(ctx, [(bx + 1.2, -14), (bx + 3.8, -14), (bx + 2.5, -14 - h * 0.55)], (1.0, 0.85, 0.30), outline=False)
    for i in range(3):
        u = (ph + i / 3.0) % 1.0
        _puff(ctx, -6 + 10 * u, -22 - 26 * u, 3 + 7 * u, 0.45 * (1.0 - u))
    for i in range(3):
        u = (ph * 2 + i / 3.0) % 1.0
        _circle(ctx, 8 + 14 * u, -16 - 18 * u, 1.2, (1.0, 0.75, 0.25), outline=False)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """gốc tọa độ ở chỗ cầm tay; hướng sang phải; 100 đơn vị = 1,8 m.
    anim: idle | aim | fire | load | reload. state: normal | burning | broken."""
    brass = mix(hex2rgb(kit.get("mau_vien", "#C9A227")), (0.55, 0.40, 0.15), 0.45)
    fire_on = anim in ("aim", "fire") and 0.55 <= ph < 0.70
    ember = anim in ("aim", "fire") or state == "burning"

    ctx.save()
    _cast_shadow(ctx)

    if state == "broken":
        ctx.save()
        ctx.translate(-2, 3)
        ctx.rotate(0.07)
        _stock(ctx, brass)
        _lock(ctx, brass, False, False, ph)
        _barrel(ctx, -6, 22, brass)
        ctx.restore()
        ctx.save()
        ctx.translate(3, -7)
        ctx.translate(22, BARREL_Y)
        ctx.rotate(-0.22)
        ctx.translate(-22, -BARREL_Y)
        _barrel(ctx, 22, BORE_X, brass)
        _front(ctx, brass)
        ctx.restore()
        _poly(ctx, [(18, 4), (22, 2), (24, 5)], WOOD, lw=1.0)
        _poly(ctx, [(27, 7), (31, 5), (33, 8)], WOOD_DARK, lw=1.0)
        _seg(ctx, (14, 6), (17, 7), 1.0, WOOD_DARK, outline=False)
    else:
        _stock(ctx, brass)
        _lock(ctx, brass, fire_on, ember, ph)
        _barrel(ctx, -6, BORE_X, brass)
        _front(ctx, brass)
        _ramrod(ctx, brass, anim, ph)

    if fire_on:
        _muzzle_flash(ctx, ph)
    if fire_on or (anim == "aim" and ph >= 0.70):
        _smoke_muzzle(ctx, ph)
    if state == "burning":
        _burning(ctx, ph)

    ctx.restore()
