# -*- coding: utf-8 -*-
"""V21 - Khiên mây tròn (shield_round), prop kiểu cắt giấy 2D bằng cairo.

Khiên đan bằng mây hình tròn, viền vàng có gradient theo nguồn sáng, vòng sơn đỏ,
bốn cuộn mây vàng (có bóng đổ lên thân), đinh tán viền, núm sắt ở giữa.
Gốc tọa độ = điểm cắm xuống đất. Tâm khiên cao 24 đơn vị.
Ánh sáng chính từ trên-trái: bóng đổ về phía phải, bóng tiếp xúc tối dưới chân,
mặt tối đổ khối ở góc dưới-phải, ánh phản xạ mờ ở mép khuất.
"""
import math
import cairo
from engine.rig import OUTLINE, hex2rgb, shade, mix, _seg, _circle

TAU = math.tau

META = {"id": "V21", "ten": "Khiên mây tròn", "length_m": 0.72, "kind": "prop"}

R = 20.0
CY = -(R + 4.0)
RATTAN = (0.66, 0.50, 0.28)
WOOD = (0.40, 0.27, 0.14)
DARK_WOOD = (0.20, 0.12, 0.06)
SHADOW_INK = (0.12, 0.05, 0.02)
GOLD_DEFAULT = "#FFC107"
RED_DEFAULT = "#B71C1C"
IRON_DEFAULT = "#5D4037"
LIGHT_DIR = (-0.70, -0.71)


def _st(ctx, rgb, lw, a=1.0):
    ctx.set_line_width(lw)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.stroke()


def _p(r, deg):
    a = math.radians(deg)
    return (r * math.cos(a), r * math.sin(a))


def _lit_grad(r, stops):
    lx, ly = LIGHT_DIR
    g = cairo.LinearGradient(lx * r, ly * r, -lx * r, -ly * r)
    for off, col, a in stops:
        g.add_color_stop_rgba(off, col[0], col[1], col[2], a)
    return g


def _ellipse_shadow(ctx, cx, cy, rx, ry, alpha):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    g = cairo.RadialGradient(0, 0, 0.0, 0, 0, 1.0)
    g.add_color_stop_rgba(0.0, *SHADOW_INK, alpha)
    g.add_color_stop_rgba(0.7, *SHADOW_INK, alpha * 0.75)
    g.add_color_stop_rgba(1.0, *SHADOW_INK, 0.0)
    ctx.arc(0, 0, 1.0, 0, TAU)
    ctx.set_source(g)
    ctx.fill()
    ctx.restore()


def _shadow_ground(ctx, dx, state):
    """bóng đổ hai lớp (penumbra + lõi) lệch về phải, vệt tiếp xúc đậm dưới chân cọc."""
    alpha = 0.22 if state == "burning" else 0.36
    _ellipse_shadow(ctx, 15.0 + 0.5 * dx, 1.0, 28.0, 6.0, alpha * 0.55)
    _ellipse_shadow(ctx, 12.5 + 0.5 * dx, 0.8, 20.0, 3.8, alpha)
    _ellipse_shadow(ctx, 0.0, 0.6, 6.0, 1.6, 0.55)


def _glow(ctx, ph):
    g = cairo.RadialGradient(0, 0, R * 0.6, 0, 0, R * 2.2)
    flick = 0.85 + 0.15 * math.sin(TAU * ph * 3)
    g.add_color_stop_rgba(0.0, 1.0, 0.60, 0.20, 0.38 * flick)
    g.add_color_stop_rgba(0.6, 1.0, 0.40, 0.05, 0.18 * flick)
    g.add_color_stop_rgba(1.0, 1.0, 0.30, 0.02, 0.0)
    ctx.arc(0, 0, R * 2.2, 0, TAU)
    ctx.set_source(g)
    ctx.fill()


def _body(ctx):
    g = cairo.RadialGradient(-0.35 * R, -0.40 * R, 1.5, 0, 0, R * 1.05)
    hi = mix(RATTAN, (1.0, 0.95, 0.80), 0.30)
    g.add_color_stop_rgb(0.0, *hi)
    g.add_color_stop_rgb(0.7, *RATTAN)
    g.add_color_stop_rgb(1.0, *shade(RATTAN, 0.78))
    ctx.arc(0, 0, R, 0, TAU)
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_line_width(2.0)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke()


def _weave(ctx):
    """đan mây: cuộn xoắn ốc, vòng đồng tâm, nan xiên theo góc và vân sáng đan chéo."""
    dark = shade(RATTAN, 0.60)
    n = 260
    ctx.new_path()
    for i in range(n + 1):
        t = i / n
        th = t * 6.0 * TAU
        r = (R - 2.8) * (1 - t) + 3.0 * t
        x, y = r * math.cos(th), r * math.sin(th)
        if i == 0:
            ctx.move_to(x, y)
        else:
            ctx.line_to(x, y)
    _st(ctx, dark, 2.1, 0.95)
    for rr in (7.0, 12.0, 16.5):
        ctx.new_path()
        ctx.arc(0, 0, rr, 0, TAU)
        _st(ctx, shade(RATTAN, 0.66), 1.4, 0.9)
    for k in range(12):
        a = k * 30.0 + 7.5
        ctx.new_path()
        ctx.move_to(*_p(3.0, a))
        ctx.line_to(*_p(R - 3.0, a + 6.0))
        _st(ctx, shade(RATTAN, 0.72), 1.2, 0.85)
        # vân sáng đan chéo, mỏng, đặt lệch để tạo cảm giác nan mây
        ctx.new_path()
        ctx.move_to(*_p(4.5, a + 2.0))
        ctx.line_to(*_p(R - 4.5, a + 8.0))
        _st(ctx, mix(RATTAN, (1.0, 0.95, 0.8), 0.45), 0.7, 0.5)


def _scroll(ctx, x, y, s, gold):
    """cuộn mây có bóng đổ nhẹ lên thân (lệch về phải-dưới theo nguồn sáng)."""
    a0, a1 = 0.3, 4.2
    ex, ey = x + s * math.cos(a1), y + s * math.sin(a1)
    sx, sy = x + s * math.cos(a0), y + s * math.sin(a0)
    rr = s * 0.42
    off = (1.3, 1.5)
    shadow = (0.22, 0.10, 0.04)
    ctx.new_path()
    ctx.arc(x + off[0], y + off[1], s, a0, a1)
    _st(ctx, shadow, 3.6, 0.55)
    _circle(ctx, ex + off[0], ey + off[1], rr, shadow, outline=False)
    ctx.new_path()
    ctx.arc(x, y, s, a0, a1)
    _st(ctx, OUTLINE, 4.2)
    ctx.new_path()
    ctx.arc(x, y, s, a0, a1)
    _st(ctx, gold, 2.4)
    _circle(ctx, ex, ey, rr, gold, outline=True, lw=1.2)
    _circle(ctx, ex - rr * 0.25, ey - rr * 0.25, rr * 0.45, mix(gold, (1, 1, 0.9), 0.6), outline=False)
    _circle(ctx, sx, sy, rr * 0.55, gold, outline=True, lw=0.9)


def _shade_side(ctx):
    """đổ khối: phía khuất sáng (dưới-phải) sẫm dần, có vùng bóng lõi đậm hơn ở mép."""
    ctx.save()
    ctx.arc(0, 0, R - 0.5, 0, TAU)
    ctx.clip()
    g = _lit_grad(R, [
        (0.0, (1, 1, 1), 0.0),
        (0.45, (1, 1, 1), 0.0),
        (0.72, SHADOW_INK, 0.14),
        (1.0, SHADOW_INK, 0.46),
    ])
    ctx.rectangle(-R - 2, -R - 2, 2 * R + 4, 2 * R + 4)
    ctx.set_source(g)
    ctx.fill()
    ctx.restore()


def _rim(ctx, gold):
    lit = mix(gold, (1.0, 0.97, 0.80), 0.35)
    dk = shade(gold, 0.55)
    ctx.new_path()
    ctx.arc(0, 0, R - 0.8, 0, TAU)
    _st(ctx, OUTLINE, 4.6)
    g = _lit_grad(R, [(0.0, lit, 1.0), (0.5, gold, 1.0), (1.0, dk, 1.0)])
    ctx.new_path()
    ctx.arc(0, 0, R - 0.8, 0, TAU)
    ctx.set_source(g)
    ctx.set_line_width(3.2)
    ctx.stroke()


def _bounce(ctx):
    """ánh phản xạ từ nền (bounce light) ở mép khuất phía dưới-phải, rất nhẹ."""
    ctx.new_path()
    ctx.arc(0, 0, R - 1.8, math.radians(20), math.radians(70))
    _st(ctx, (0.95, 0.78, 0.45), 1.1, 0.45)


def _rivets(ctx):
    for k in range(16):
        x, y = _p(R - 1.6, k * 22.5)
        _circle(ctx, x, y, 1.3, (0.25, 0.16, 0.08), outline=False)
        _circle(ctx, x - 0.45, y - 0.45, 0.55, (1.0, 0.95, 0.75), outline=False)


def _highlight(ctx):
    ctx.new_path()
    ctx.arc(0, 0, R - 3.0, math.pi * 1.08, math.pi * 1.50)
    _st(ctx, (1.0, 0.97, 0.88), 2.2, 0.60)
    ctx.new_path()
    ctx.arc(0, 0, R - 4.5, math.pi * 1.16, math.pi * 1.36)
    _st(ctx, (1.0, 1.0, 0.95), 1.0, 0.50)


def _red_band_and_scrolls(ctx, red, gold):
    ctx.new_path()
    ctx.arc(0, 0, R - 5.2, 0, TAU)
    _st(ctx, OUTLINE, 4.2, 0.9)
    ctx.new_path()
    ctx.arc(0, 0, R - 5.2, 0, TAU)
    _st(ctx, red, 2.8)
    # đường sáng mỏng trên vòng sơn đỏ để đọc được ở cỡ nhỏ
    ctx.new_path()
    ctx.arc(0, 0, R - 6.4, math.pi * 1.1, math.pi * 1.5)
    _st(ctx, mix(red, (1, 0.7, 0.5), 0.45), 0.9, 0.7)
    for a in (-135, -45, 45, 135):
        x, y = _p(R * 0.60, a)
        _scroll(ctx, x, y, 4.2, gold)


def _boss(ctx, iron, gold):
    # bóng đổ của núm lên thân khiên (lệch phải-dưới)
    _circle(ctx, 1.2, 1.4, 6.8, (0.22, 0.10, 0.04), outline=False)
    g = cairo.RadialGradient(-1.8, -2.2, 0.8, 0, 0, 7.0)
    g.add_color_stop_rgb(0.0, *mix(iron, (1, 1, 1), 0.55))
    g.add_color_stop_rgb(0.6, *iron)
    g.add_color_stop_rgb(1.0, *shade(iron, 0.6))
    ctx.arc(0, 0, 6.6, 0, TAU)
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_line_width(1.4)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke()
    ctx.new_path()
    ctx.arc(0, 0, 9.5, 0, TAU)
    _st(ctx, OUTLINE, 0.9)
    ctx.new_path()
    ctx.arc(0, 0, 9.0, 0, TAU)
    _st(ctx, gold, 1.2)
    _circle(ctx, -2.2, -2.6, 1.3, (1.0, 1.0, 0.95), outline=False)


def _stake(ctx, dx):
    """cọc gỗ: đầu trên nghiêng theo dx khi khiên đỡ, nên khiên và cọc luôn liền mạch."""
    top = (dx * 0.5, CY)
    _seg(ctx, (0.0, 0.0), top, 4.0, WOOD)
    ctx.save()
    ctx.set_line_cap(cairo.LINE_CAP_BUTT)
    _seg(ctx, (-0.9, -1.0), (-0.9 + top[0] * 0.8, CY + R - 1.0), 1.0,
         mix(WOOD, (1, 0.9, 0.7), 0.35), outline=False)
    _seg(ctx, (1.4, -1.0), (1.4 + top[0] * 0.8, CY + R - 1.0), 1.0,
         shade(WOOD, 0.6), outline=False)
    ctx.restore()
    # bóng khiên hắt xuống cọc và khối AO dưới mép khiên
    _seg(ctx, (0.6, CY + R + 0.5), (0.6, CY + R + 3.5), 2.6, (0.10, 0.05, 0.02), outline=False)
    _circle(ctx, top[0], CY + R + 1.2, 2.4, (0.08, 0.04, 0.02), outline=False)


def _burning(ctx, ph):
    ctx.new_path()
    ctx.arc(0, 0, R, 0, TAU)
    ctx.set_source_rgba(0.12, 0.06, 0.03, 0.38)
    ctx.fill()
    for i, a in enumerate((-150, -125, -100, -75, -50, -28)):
        flick = math.sin(TAU * ph * 2 + i * 1.3)
        base = _p(R - 1.0, a)
        tip = _p(R + 7.0 + 4.0 * flick, a + 3.0 * flick)
        tx, ty = math.cos(math.radians(a + 90)), math.sin(math.radians(a + 90))
        b1 = (base[0] + 3.2 * tx, base[1] + 3.2 * ty)
        b2 = (base[0] - 3.2 * tx, base[1] - 3.2 * ty)
        ctx.move_to(*b1)
        ctx.line_to(*tip)
        ctx.line_to(*b2)
        ctx.close_path()
        ctx.set_source_rgba(1.0, 0.45, 0.10, 0.95)
        ctx.fill()
        inner = _p(R + 2.0 + 2.0 * flick, a + 2.0 * flick)
        ctx.move_to(b1[0] * 0.7 + b2[0] * 0.3, b1[1] * 0.7 + b2[1] * 0.3)
        ctx.line_to(*inner)
        ctx.line_to(b2[0] * 0.7 + b1[0] * 0.3, b2[1] * 0.7 + b1[1] * 0.3)
        ctx.close_path()
        ctx.set_source_rgba(1.0, 0.88, 0.35, 0.95)
        ctx.fill()


def _broken(ctx):
    """mép trên vỡ: lõi gỗ tối có mặt sáng-tối theo nguồn sáng và vài thớ xơ."""
    a1, a2 = -42.0, -14.0
    mid = (a1 + a2) / 2
    poly = [_p(R + 1.5, a1), _p(R - 7.0, a1 + 4.0), _p(R - 8.5, mid), _p(R - 6.5, a2 - 2.0), _p(R + 1.5, a2)]
    ctx.move_to(*poly[0])
    for q in poly[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    g = _lit_grad(R, [(0.0, mix(DARK_WOOD, (1, 0.8, 0.5), 0.35), 1.0), (1.0, shade(DARK_WOOD, 0.5), 1.0)])
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_line_width(1.2)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke()
    _seg(ctx, _p(R - 7.0, mid), _p(R - 19.0, mid + 9.0), 1.3, shade(RATTAN, 0.55), outline=False)
    _seg(ctx, _p(R - 9.0, a2 - 2.0), _p(R - 15.0, a2 - 12.0), 1.1, shade(RATTAN, 0.5), outline=False)
    _seg(ctx, _p(R - 12.0, a1 + 2.0), _p(R - 18.0, a1 - 6.0), 0.9, shade(RATTAN, 0.6), outline=False)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ khiên mây tròn.

    Gốc (0, 0) là điểm cắm cọc xuống đất. anim: idle | block | khác (đứng yên).
    ph: pha trong [0, 1). state: normal | burning | broken.
    """
    gold = hex2rgb(kit.get("mau_vien", GOLD_DEFAULT))
    red = hex2rgb(kit.get("mau_ao", RED_DEFAULT))
    iron = mix(hex2rgb(kit.get("mau_giap", IRON_DEFAULT)), (0.62, 0.62, 0.64), 0.55)

    s = math.sin(TAU * ph)
    if anim == "block":
        k = math.sin(math.pi * min(1.0, max(0.0, ph)))
        rot, dx = -16.0 * k, 6.0 * k
    elif anim == "idle":
        rot, dx = 3.0 * s, 0.0
    else:
        rot, dx = 0.0, 0.0

    _shadow_ground(ctx, dx, state)
    _stake(ctx, dx)

    ctx.save()
    ctx.translate(dx, CY)
    ctx.rotate(math.radians(rot))

    if state == "burning":
        _glow(ctx, ph)

    _body(ctx)
    _weave(ctx)
    _red_band_and_scrolls(ctx, red, gold)
    _shade_side(ctx)
    _rim(ctx, gold)
    _bounce(ctx)
    _rivets(ctx)

    if state == "burning":
        _burning(ctx, ph)
    elif state == "broken":
        _broken(ctx)

    _highlight(ctx)
    _boss(ctx, iron, gold)

    ctx.restore()
