# -*- coding: utf-8 -*-
"""V36 - Dùi đục thuyền (Yết Kiêu, thế kỷ 13).
Dùi sắt đầu đục dẹt, cán gỗ bọc vải, dùng để lặn đục đáy thuyền địch.
Vẽ bằng cairo theo kiểu cắt giấy. Gốc tọa độ = chỗ cầm tay, hướng sang phải.
Nguồn sáng: phía trên-trái. Mọi bóng đổ lệch xuống-phải, bóng đất mềm dưới đạo cụ.
Đơn vị: 100 = 1,8 m."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "V36", "ten": "Dùi đục thuyền", "length_m": 0.6, "kind": "weapon"}

TAU = math.tau
IRON = (0.66, 0.68, 0.72)
IRON_HI = (0.95, 0.97, 1.0)
IRON_LO = (0.28, 0.30, 0.34)
WOOD = (0.50, 0.34, 0.20)
WOOD_HI = (0.78, 0.60, 0.40)
WOOD_LO = (0.24, 0.15, 0.08)
BLACK = (0.0, 0.0, 0.0)
BUBBLE = (0.78, 0.92, 1.0)
BUBBLE_EDGE = (0.30, 0.48, 0.62)
BUBBLE_HI = (1.0, 1.0, 1.0)
SHADOW_CUT = (0.18, 0.12, 0.08)   # bóng tối ấm, không đen tuyền


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _path(ctx, pts, dx=0.0, dy=0.0):
    ctx.move_to(pts[0][0] + dx, pts[0][1] + dy)
    for p in pts[1:]:
        ctx.line_to(p[0] + dx, p[1] + dy)
    ctx.close_path()


def _grad_v(y0, y1, stops):
    """Gradient tuyến tính theo trục y: stops = [(offset, rgb), ...]."""
    g = cairo.LinearGradient(0, y0, 0, y1)
    for off, rgb in stops:
        g.add_color_stop_rgb(off, rgb[0], rgb[1], rgb[2])
    return g


def _fill_grad(ctx, pts, grad, lw=1.4):
    """Tô đa giác bằng gradient, rồi viền OUTLINE."""
    _path(ctx, pts)
    ctx.set_source(grad)
    ctx.fill_preserve()
    ctx.set_line_width(lw)
    ctx.set_line_join(1)
    _c(ctx, OUTLINE)
    ctx.stroke()


def _shaft_pts(broken):
    """Thân dùi: đầu đục dẹt, hoặc mũi gãy lởm chởm (broken)."""
    if broken:
        return [(5, -1.8), (16, -1.5), (17.5, -0.9), (19, -1.3), (20.5, 0.2),
                (18.5, 0.6), (19.5, 1.5), (16, 1.6), (5, 1.8)]
    return [(5, -1.8), (20, -1.3), (27, -0.6), (27.5, 0.0), (27, 0.6), (20, 1.3), (5, 1.8)]


def _ground_shadow(ctx, cx, cy, rx, ry, a):
    """Bóng đất mềm: ellipse với radial gradient mờ dần ra mép."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
    g.add_color_stop_rgba(0.0, BLACK[0], BLACK[1], BLACK[2], a)
    g.add_color_stop_rgba(0.6, BLACK[0], BLACK[1], BLACK[2], a * 0.6)
    g.add_color_stop_rgba(1.0, BLACK[0], BLACK[1], BLACK[2], 0.0)
    ctx.set_source(g)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.fill()
    ctx.restore()


def _cast_shadow(ctx, shapes, dx, dy):
    """Bóng đổ lệch xuống-phải: hai lớp, lớp ngoài mờ hơn để mép mềm."""
    for grow, a in ((1.4, 0.10), (0.0, 0.22)):
        for pts in shapes:
            _path(ctx, pts, dx, dy)
            _c(ctx, SHADOW_CUT, a)
            if grow > 0:
                ctx.set_line_width(grow * 2)
                ctx.set_line_join(1)
                ctx.stroke_preserve()
            ctx.fill()


def _bubble(ctx, x, y, r, a):
    """Bọt nước: thân xanh nhạt trong suốt, viền xanh đậm đủ tương phản, điểm sáng trên-trái."""
    ctx.new_path()
    ctx.arc(x, y, r, 0, TAU)
    _c(ctx, BUBBLE, min(1.0, 0.45 * a + 0.2))
    ctx.fill_preserve()
    ctx.set_line_width(0.6)
    _c(ctx, BUBBLE_EDGE, min(1.0, 0.85 * a + 0.1))
    ctx.stroke()
    ctx.new_path()
    ctx.arc(x - r * 0.35, y - r * 0.35, max(0.3, r * 0.28), 0, TAU)
    _c(ctx, BUBBLE_HI, min(1.0, a + 0.1))
    ctx.fill()


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    broken = (state == "broken")
    ph = ph % 1.0
    s = math.sin(TAU * ph)
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    trim_hi = mix(trim, (1, 1, 1), 0.5)
    trim_lo = shade(trim, 0.55)
    cloth_hi = mix(cloth, (1, 1, 1), 0.28)
    cloth_lo = shade(cloth, 0.55)

    dx = dy = rot = 0.0
    drilling = anim in ("drill", "attack")
    if anim == "drill":
        rot = 0.10 * s
        dx = 0.8 * (0.5 + 0.5 * s)
    elif anim == "thrust":
        dx = 5.0 * max(0.0, s)
    elif anim == "idle":
        dy = 0.5 * s

    # bóng đất mềm đứng yên, không theo chuyển động dùi
    _ground_shadow(ctx, 11.0, 4.6, 26.0, 3.2, 0.30)

    ctx.save()
    ctx.translate(dx, dy)
    ctx.rotate(rot)

    shaft = _shaft_pts(broken)
    handle = [(-6.5, -3.4), (3.0, -3.4), (3.0, 3.4), (-6.5, 3.4)]
    guard = [(3.0, -3.0), (4.6, -3.0), (4.6, 3.0), (3.0, 3.0)]
    wrap = [(-4.8, -3.5), (-0.6, -3.5), (-0.6, 3.5), (-4.8, 3.5)]

    # 1) bóng đổ lệch xuống-phải, hai lớp mềm
    _cast_shadow(ctx, [handle, shaft], 1.9, 2.4)

    # 2) quả đào đầu cán: khối cầu có gradient radial (sáng trên-trái)
    kx, ky, kr = -5.2, 0.0, 3.6
    g_knob = cairo.RadialGradient(kx - 1.3, ky - 1.3, 0.4, kx, ky, kr)
    g_knob.add_color_stop_rgb(0.0, WOOD_HI[0], WOOD_HI[1], WOOD_HI[2])
    g_knob.add_color_stop_rgb(0.55, WOOD[0], WOOD[1], WOOD[2])
    g_knob.add_color_stop_rgb(1.0, WOOD_LO[0], WOOD_LO[1], WOOD_LO[2])
    ctx.arc(kx, ky, kr, 0, TAU)
    ctx.set_source(g_knob)
    ctx.fill_preserve()
    ctx.set_line_width(1.4)
    _c(ctx, OUTLINE)
    ctx.stroke()

    # 3) cán gỗ: trụ có gradient dọc (sáng trên, tối dưới) + vân gỗ mảnh
    g_wood = _grad_v(-3.4, 3.4, [(0.0, WOOD_HI), (0.4, WOOD), (0.85, WOOD_LO), (1.0, shade(WOOD_LO, 0.8))])
    _fill_grad(ctx, [(-5.0, -3.3), (3.0, -3.3), (3.0, 3.3), (-5.0, 3.3)], g_wood, lw=1.4)
    _seg(ctx, (-4.2, -2.4), (2.4, -2.4), 0.7, mix(WOOD_HI, (1, 1, 1), 0.25), outline=False)
    for yy, xs in ((-1.4, -3.6), (0.6, -1.2), (-0.1, 1.0)):
        _seg(ctx, (xs, yy), (xs + 2.2, yy + 0.25), 0.35, WOOD_LO, outline=False)

    # 4) băng vải đỏ quấn cán: gradient dọc + nếp gấp theo độ cong
    g_cloth = _grad_v(-3.5, 3.5, [(0.0, cloth_hi), (0.45, cloth), (1.0, cloth_lo)])
    _fill_grad(ctx, wrap, g_cloth, lw=1.1)
    for i in range(5):
        x = -4.6 + i * 0.85
        _seg(ctx, (x, -3.2), (x + 0.9, 3.2), 0.45, shade(cloth, 0.5), outline=False)
    _seg(ctx, (-4.4, -2.4), (-1.0, -2.4), 0.6, mix(cloth, (1, 1, 1), 0.4), outline=False)

    # 5) đốc sắt và vòng đồng (mau_vien) có gradient khối
    g_guard = _grad_v(-3.0, 3.0, [(0.0, IRON_HI), (0.5, IRON), (1.0, IRON_LO)])
    _fill_grad(ctx, guard, g_guard, lw=1.1)
    g_trim = _grad_v(-3.2, 3.2, [(0.0, trim_hi), (0.5, trim), (1.0, trim_lo)])
    _fill_grad(ctx, [(4.6, -3.2), (6.2, -3.2), (6.2, 3.2), (4.6, 3.2)], g_trim, lw=1.2)

    # 6) bóng tiếp xúc: dải tối mềm ngay sát đốc, không phải hình chữ nhật cứng
    for i, a in enumerate((0.30, 0.18, 0.08)):
        _seg(ctx, (6.2 + 0.35 * i, -2.6 + 0.2 * i), (6.2 + 0.35 * i, 2.6 - 0.2 * i),
             0.5, SHADOW_CUT, outline=False)
        ctx.set_source_rgba(SHADOW_CUT[0], SHADOW_CUT[1], SHADOW_CUT[2], a)

    # 7) thân sắt: gradient dọc đảm bảo khối tròn (sáng trên, tối dưới)
    g_iron = _grad_v(-2.0, 2.0, [(0.0, IRON_HI), (0.35, IRON), (0.8, IRON_LO), (1.0, shade(IRON_LO, 0.8))])
    _fill_grad(ctx, shaft, g_iron, lw=1.5)

    # sáng dọc trên thân sắt (mặt lưng hướng nguồn sáng)
    end_hi = 19 if broken else 26
    _seg(ctx, (6.8, -1.0), (end_hi - 0.8, -0.95), 0.8, IRON_HI, outline=False)
    _seg(ctx, (6.8, 0.1), (end_hi - 0.8, 0.1), 0.35, mix(IRON_HI, IRON, 0.4), outline=False)
    _seg(ctx, (6.8, 1.2), (end_hi - 0.8, 1.1), 0.6, IRON_LO, outline=False)
    _seg(ctx, (11.0, -1.1), (15.0, -1.0), 0.7, (1, 1, 1), outline=False)

    # vệt rãnh chuyển động khi đục nước (lấp lánh theo pha)
    if drilling:
        ctx.save()
        _path(ctx, shaft)
        ctx.clip()
        off = ph * 5.0
        for k in range(-1, 10):
            x0 = 7 + ((k * 4.0 + off) % 22)
            _seg(ctx, (x0, -1.8), (x0 + 1.8, 1.8), 0.5, IRON_LO, outline=False)
        ctx.restore()

    # 8) mũi gãy: vết nứt tối và mảnh vỡ rơi xuống
    if broken:
        _seg(ctx, (16.5, -1.6), (17.8, 1.7), 0.6, IRON_LO, outline=False)
        fall = 2.5 * ph
        _poly(ctx, [(22 + fall, 2.6), (24.5 + fall, 1.6), (25.4 + fall, 4.0)], IRON_LO, lw=1.0)
        _poly(ctx, [(27 + 2 * fall, -2.6), (29.6 + 2 * fall, -3.6), (30.4 + 2 * fall, -1.4)], IRON, lw=1.0)
        _seg(ctx, (20.5 + fall, 0.4), (23.0 + fall, 0.9), 0.5, IRON_HI, outline=False)

    # 9) bọt nước khi đục dưới nước
    if drilling or anim == "thrust":
        for i in range(3):
            t = (ph + i / 3.0) % 1.0
            _bubble(ctx, 27 + 5 * t, -2 - 18 * t, 1.3 + 1.5 * t, 1.0 - 0.6 * t)

    ctx.restore()
