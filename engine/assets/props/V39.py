# -*- coding: utf-8 -*-
"""V39 - Trống trận (đạo cụ chỉ huy), vẽ kiểu cắt giấy bằng cairo.

Gốc (0, 0) = điểm chạm đất giữa hai chân giá trống. Mặt trống hướng sang phải.
100 đơn vị = 1,8 m. Không chữ Latin, không máu me.
Nguồn sáng: phía trên-trái; bóng đổ về phía phải.
"""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "V39", "ten": "Trống trận", "length_m": 0.9, "kind": "prop"}

TAU = math.tau
SHADOW_DX = 26
HEAD = (0.90, 0.82, 0.60)
WOOD_LIGHT = (0.62, 0.45, 0.25)
WOOD_DARK = (0.30, 0.19, 0.10)
SKIN = (0.78, 0.56, 0.36)
FLAME = ((1.0, 0.85, 0.30), (1.0, 0.55, 0.12), (0.90, 0.25, 0.05))

CY, R = -84.0, 30.0
X0, X1 = -40.0, 34.0
PIVOT = (92.0, -120.0)              # khớp cổ tay người đánh, nằm trong khung
STICK_L = 62.0
A_UP, A_HIT, A_REST = -75.0, -47.0, -62.0   # góc dùi (độ, 0 = thẳng xuống)
SHOULDER = (150.0, -112.0)          # khớp vai người đánh
ELBOW = (138.0, -52.0)              # khuỷu tay (cánh tay trên + cẳng tay)
TORSO_BACK = (196.0, -4.0)          # đáy thân người đánh (khuất sau trống)


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=2.0, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        ctx.set_source_rgb(*OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _grad(y0, y1, stops):
    g = cairo.LinearGradient(0, y0, 0, y1)
    for t, rgb in stops:
        g.add_color_stop_rgb(t, rgb[0], rgb[1], rgb[2])
    return g


def _hgrad(x0, x1, stops):
    g = cairo.LinearGradient(x0, 0, x1, 0)
    for t, rgba in stops:
        g.add_color_stop_rgba(t, rgba[0], rgba[1], rgba[2], rgba[3])
    return g


def _ease_in(t):
    return t * t


def _ease_out(t):
    return 1 - (1 - t) * (1 - t)


def _lerp(a, b, t):
    return a + (b - a) * t


def _stick_angle(anim, ph):
    """Trả về (góc dùi, cường độ va chạm 0..1)."""
    if anim not in ("attack", "beat"):
        return A_REST, 0.0
    p = ph % 1.0
    impact = max(0.0, 1.0 - abs(p - 0.35) / 0.12)
    if p < 0.35:
        a = _lerp(A_UP, A_HIT, _ease_in(p / 0.35))
    else:
        a = _lerp(A_HIT, A_UP, _ease_out((p - 0.35) / 0.65))
    return a, impact


def _shadow(ctx):
    """Bóng đổ mềm về phải + bóng tiếp xúc đậm dưới chân giá."""
    ctx.save()
    ctx.translate(SHADOW_DX, 0)
    ctx.scale(58, 6.5)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.05, 0.03, 0.02, 0.28)
    ctx.fill()
    ctx.save()
    ctx.translate(2, -0.5)
    ctx.scale(46, 3.8)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.03, 0.02, 0.01, 0.60)
    ctx.fill()
    for fx in (-36.0, 30.0):
        _ell(ctx, fx, -1, 7, 2.2, (0.02, 0.01, 0.01), outline=False, a=0.7)
    # bóng người đánh đổ xuống đất, lệch về phải theo nguồn sáng
    _ell(ctx, 186, -1, 30, 4.0, (0.03, 0.02, 0.01), outline=False, a=0.35)


def _stand(ctx, wood):
    """Giá gỗ hình chữ A, xà ngang đỡ thân trống."""
    back = shade(wood, 0.55)
    front = shade(wood, 1.0)
    _seg(ctx, (26, 0), (6, -52), 8, back)
    _seg(ctx, (-36, 0), (-12, -52), 9, front)
    _seg(ctx, (30, 0), (6, -52), 9, front)
    _seg(ctx, (-25, -22), (19, -22), 4, shade(wood, 0.85))
    _poly(ctx, [(-24, -56), (14, -56), (14, -50), (-24, -50)], shade(wood, 0.8), lw=1.5)
    _seg(ctx, (-22, -55), (12, -55), 1.2, mix(wood, (1, 1, 1), 0.35), outline=False)
    _circle(ctx, -12, -52, 2.5, (0.12, 0.08, 0.05), outline=False)
    _circle(ctx, 6, -52, 2.5, (0.12, 0.08, 0.05), outline=False)
    _seg(ctx, (-24, -49), (14, -49), 2, (0.05, 0.03, 0.02), outline=False)


def _drum_body(ctx, red, gold):
    ctx.rectangle(X0, CY - R, X1 - X0, 2 * R)
    ctx.set_source(_grad(CY - R, CY + R, [
        (0.0, mix(red, (1, 1, 1), 0.30)),
        (0.40, red),
        (1.0, shade(red, 0.45)),
    ]))
    ctx.fill_preserve()
    ctx.set_line_width(2)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke()
    ctx.rectangle(X0, CY - R, X1 - X0, 2 * R)
    ctx.set_source(_hgrad(X0, X1, [
        (0.0, (1, 1, 1, 0.20)),
        (0.30, (1, 1, 1, 0.0)),
        (0.68, (0, 0, 0, 0.0)),
        (1.0, (0.05, 0.02, 0.02, 0.55)),
    ]))
    ctx.fill()
    _seg(ctx, (X0 + 5, CY - R + 5), (X1 - 18, CY - R + 5), 2.6, mix(red, (1, 1, 1), 0.7), outline=False)
    _seg(ctx, (X0 + 4, CY - R + 10), (X0 + 14, CY - R + 10), 1.6, mix(red, (1, 1, 1), 0.5), outline=False)
    _seg(ctx, (X0 + 4, CY + R - 3), (X1 - 6, CY + R - 3), 2.5, shade(red, 0.35), outline=False)
    for bx in (-30.0, 14.0):
        _poly(ctx, [(bx, CY - R), (bx + 7, CY - R), (bx + 7, CY + R), (bx, CY + R)], gold, lw=1.2)
        _seg(ctx, (bx + 1.5, CY - R + 3), (bx + 1.5, CY + R - 3), 1.2, mix(gold, (1, 1, 1), 0.55), outline=False)
        _seg(ctx, (bx + 5.5, CY - R + 3), (bx + 5.5, CY + R - 3), 1.2, shade(gold, 0.6), outline=False)
    for i in range(7):
        x = -22 + i * 6.5
        if -31 < x < -22 or 12 < x < 22:
            continue
        _circle(ctx, x, CY, 2.2, gold, outline=False)
    for i in range(5):
        x = -18 + i * 10
        _seg(ctx, (x, CY + 10), (x + 5, CY + 15), 1.6, shade(red, 0.55), outline=False)
        _seg(ctx, (x + 5, CY + 15), (x + 10, CY + 10), 1.6, shade(red, 0.55), outline=False)


def _drum_bands(ctx, wood):
    _poly(ctx, [(X0 - 5, CY - R - 1), (X0 + 4, CY - R - 1), (X0 + 4, CY + R + 1), (X0 - 5, CY + R + 1)],
          shade(wood, 0.75), lw=1.8)
    _seg(ctx, (X0 - 2, CY - R + 2), (X0 - 2, CY + R - 2), 1.2, mix(wood, (1, 1, 1), 0.3), outline=False)
    for i in range(6):
        x = -20 + i * 9
        _seg(ctx, (x, CY - R + 2), (x + 4, CY + R - 2), 0.9, shade(wood, 0.6), outline=False)


def _drum_face(ctx, gold, wood, state):
    fx = X1
    _ell(ctx, fx, CY, 14, R + 3, shade(wood, 0.9), lw=2)
    _ell(ctx, fx, CY, 12, R - 2, shade(HEAD, 0.6))
    _ell(ctx, fx - 1.5, CY - 2.5, 10, R - 6, HEAD, outline=False)
    _ell(ctx, fx + 3, CY + 6, 6, R - 14, shade(HEAD, 0.8), outline=False, a=0.55)
    _ell(ctx, fx - 4, CY - 12, 3.5, 6, mix(HEAD, (1, 1, 1), 0.6), outline=False, a=0.9)
    for i in range(16):
        a = TAU * i / 16
        if math.cos(a) > -0.3:
            _circle(ctx, fx + 12 * math.cos(a), CY + (R - 2) * math.sin(a), 1.6, gold, outline=False)
    if state == "broken":
        _ell(ctx, fx + 2, CY + 8, 4, 5, (0.18, 0.10, 0.06), outline=False)
        _seg(ctx, (fx + 2, CY + 3), (fx - 4, CY - 10), 1.2, (0.22, 0.14, 0.08), outline=False)
        _seg(ctx, (fx - 4, CY - 10), (fx - 10, CY - 18), 1.2, (0.22, 0.14, 0.08), outline=False)


def _tassels(ctx, red, gold, ph):
    """Tua rủ ngắn dưới mép thân: dải vải mảnh, đầu hạt đồng nhỏ."""
    for i, x in enumerate((-30.0, -6.0, 18.0)):
        sway = 1.8 * math.sin(TAU * ph + i * 0.9)
        top = (x, CY + R - 1)
        bot = (x + sway, CY + R + 9)
        _seg(ctx, top, bot, 2.6, shade(red, 0.8))
        _circle(ctx, bot[0], bot[1] + 1.2, 1.9, gold, outline=False)


def _torso(ctx, sleeve):
    """Thân người đánh (khuất sau trống, tối hơn) và khớp vai."""
    dark = shade(sleeve, 0.62)
    _poly(ctx, [(SHOULDER[0] - 16, SHOULDER[1] + 4), (SHOULDER[0] + 14, SHOULDER[1] + 2),
                (TORSO_BACK[0] + 8, TORSO_BACK[1]), (TORSO_BACK[0] - 22, TORSO_BACK[1])], dark, lw=2)
    # vai sáng: ánh sáng trên-trái chiếu vào vai
    _circle(ctx, SHADOW_DX * 0 + SHOULDER[0], SHOULDER[1], 12, sleeve, lw=2)
    _seg(ctx, (SHOULDER[0] - 6, SHOULDER[1] - 5), (SHOULDER[0] + 2, SHOULDER[1] - 8), 2.2,
         mix(sleeve, (1, 1, 1), 0.4), outline=False)


def _arm(ctx, sleeve, hand):
    """Cánh tay người đánh: cánh tay trên, khuỷu, cẳng tay; bóng ở mặt dưới."""
    _seg(ctx, SHOULDER, ELBOW, 14, sleeve)
    _seg(ctx, ELBOW, hand, 11, shade(sleeve, 0.9))
    # ánh sáng trên-trái trên thân tay áo
    _seg(ctx, (SHOULDER[0] - 4, SHOULDER[1] + 1), (ELBOW[0] - 3, ELBOW[1]), 3,
         mix(sleeve, (1, 1, 1), 0.35), outline=False)
    _seg(ctx, (ELBOW[0] - 3, ELBOW[1] - 1), (hand[0] - 3, hand[1] + 1), 2.2,
         mix(sleeve, (1, 1, 1), 0.25), outline=False)
    # bóng tay áo đổ xuống phía phải
    _seg(ctx, (SHOULDER[0] + 6, SHOULDER[1] + 4), (ELBOW[0] + 6, ELBOW[1] + 2), 3,
         shade(sleeve, 0.55), outline=False)
    # cổ tay có viền áo tối
    _circle(ctx, ELBOW[0], ELBOW[1], 6.5, shade(sleeve, 0.9), outline=False)


def _fist(ctx, hand):
    """Nắm tay da vẽ SAU dùi để ôm lấy cán dùi."""
    _circle(ctx, hand[0], hand[1], 5.6, SKIN)
    _seg(ctx, (hand[0] - 2, hand[1] - 3), (hand[0] + 2, hand[1] - 3), 1.4,
         mix(SKIN, (1, 1, 1), 0.35), outline=False)
    _seg(ctx, (hand[0] - 3, hand[1] + 2), (hand[0] + 3, hand[1] + 2), 1.0,
         shade(SKIN, 0.7), outline=False)


def _stick(ctx, a_deg):
    a = math.radians(a_deg)
    tip = (PIVOT[0] + STICK_L * math.sin(a), PIVOT[1] + STICK_L * math.cos(a))
    _seg(ctx, PIVOT, tip, 4, WOOD_LIGHT)
    _circle(ctx, tip[0], tip[1], 4.5, WOOD_DARK)
    return tip


def _impact_rings(ctx, gold, impact):
    if impact <= 0.01:
        return
    for k in range(2):
        grow = 1.0 - impact + k * 0.35
        ctx.save()
        ctx.translate(X1 + 2, CY)
        ctx.scale(12 + 22 * grow, R + 4 + 10 * grow)
        ctx.arc(0, 0, 1, -1.2, 1.2)
        ctx.restore()
        ctx.set_line_width(2.0)
        ctx.set_source_rgba(gold[0], gold[1], gold[2], 0.7 * impact * (1 - k * 0.4))
        ctx.stroke()


def _flames(ctx, ph):
    for i in range(6):
        x = -30 + i * 12 + 4 * math.sin(TAU * ph + i)
        y = CY - R - 8 - (i % 3) * 8 - 6 * abs(math.sin(TAU * ph * 2 + i))
        _circle(ctx, x, y, 7 + 3 * (i % 2), FLAME[i % 3], outline=False)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ trống trận. Gốc = điểm chạm đất giữa chân giá, mặt trống hướng sang phải."""
    red = hex2rgb(kit.get("mau_co", kit.get("mau_ao", "#B71C1C")))
    gold = hex2rgb(kit.get("mau_vien", "#FFC107"))
    wood = hex2rgb(kit.get("mau_giap", "#5D4037"))
    sleeve = hex2rgb(kit.get("mau_ao", "#884422"))
    ph = ph % 1.0

    ctx.save()
    _shadow(ctx)
    _stand(ctx, wood)
    _ell(ctx, (X0 + X1) / 2, CY + R, (X1 - X0) / 2 + 4, 5, shade(red, 0.35), outline=False, a=0.8)
    _drum_body(ctx, red, gold)
    _drum_bands(ctx, wood)
    _drum_face(ctx, gold, wood, state)
    _tassels(ctx, red, gold, ph)

    angle, impact = _stick_angle(anim, ph)
    if state == "burning":
        _flames(ctx, ph)
    _impact_rings(ctx, gold, impact)
    # người đánh: thân -> cánh tay -> dùi -> nắm tay (ôm cán dùi, vẽ sau cùng)
    _torso(ctx, sleeve)
    _arm(ctx, sleeve, PIVOT)
    _stick(ctx, angle)
    _fist(ctx, PIVOT)
    ctx.restore()
