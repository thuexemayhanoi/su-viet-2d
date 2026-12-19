# -*- coding: utf-8 -*-
"""Prop CV16 - Thuyền độc mộc (dugout), vẽ kiểu cắt giấy 2D bằng cairo.

Gốc (0, 0) = điểm mặt nước dưới giữa thân thuyền, mũi quay sang phải.
100 đơn vị = 1,8 m; thân thuyền dài khoảng 4,5 m (250 đơn vị).
Chỉ dùng math, cairo và các hàm tiện ích của engine.rig.
Không đọc file, không mạng, không random toàn cục.
"""
import math
import cairo

from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, draw_human

META = {"id": "CV16", "ten": "Thuyền độc mộc", "length_m": 4.5, "kind": "prop"}

TAU = math.tau
WOOD = (0.58, 0.40, 0.23)
WOOD_DARK = (0.30, 0.19, 0.10)
CHAR = (0.13, 0.10, 0.08)
STRAW = (0.74, 0.62, 0.36)
ROPE = (0.86, 0.78, 0.55)
WATER_LINE = (0.10, 0.12, 0.13)
SHADOW_RGB = (0.05, 0.03, 0.02)
RIM_LIGHT = (0.92, 0.74, 0.50)

# Nguồn sáng duy nhất: phía trên-bên trái. Bóng đổ lệch về phải và xuống dưới.
CAST = (7.0, 3.0)


# ---------------------------------------------------------------- tiện ích nội bộ
def _ellipse(ctx, x, y, rx, ry, rgb, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.fill()


def _shadow(ctx, x, y, rx, ry, a=0.35):
    """Bóng đổ mờ: lệch theo CAST, alpha được tôn trọng (không đặc)."""
    _ellipse(ctx, x + CAST[0] * 0.5, y + CAST[1] * 0.4, rx, ry, SHADOW_RGB, a)


def _arc_pts(cx, cy, rx, ry, a0, a1, n=12):
    out = []
    for i in range(n + 1):
        t = a0 + (a1 - a0) * i / n
        out.append((cx + rx * math.cos(t), cy + ry * math.sin(t)))
    return out


def _hull_path(ctx):
    ctx.move_to(-125, -46)
    ctx.curve_to(-70, -40, 70, -40, 128, -52)
    ctx.curve_to(112, -18, 80, 4, 30, 3)
    ctx.curve_to(-30, 2, -90, 6, -112, -10)
    ctx.curve_to(-120, -22, -126, -34, -125, -46)
    ctx.close_path()


def _opening_path(ctx):
    ctx.move_to(-108, -46)
    ctx.curve_to(-40, -36, 40, -36, 118, -50)
    ctx.curve_to(40, -42, -40, -42, -108, -46)
    ctx.close_path()


def _hull_gradient(state):
    g = cairo.LinearGradient(-120, -50, 110, 10)
    if state == "burning":
        c0, c1, c2 = mix(CHAR, (0.4, 0.2, 0.08), 0.3), CHAR, (0.07, 0.05, 0.04)
    else:
        c0 = mix(WOOD, (1.0, 0.9, 0.7), 0.35)
        c1, c2 = WOOD, WOOD_DARK
    g.add_color_stop_rgb(0.0, *c0)
    g.add_color_stop_rgb(0.5, *c1)
    g.add_color_stop_rgb(1.0, *c2)
    return g


def _interior_gradient(state):
    """Lòng thuyền: vách xa sáng, đáy tối dần; mép trên bắt sáng."""
    g = cairo.LinearGradient(0, -48, 0, -6)
    if state == "burning":
        g.add_color_stop_rgb(0.0, 0.10, 0.06, 0.03)
        g.add_color_stop_rgb(1.0, 0.04, 0.02, 0.01)
    else:
        g.add_color_stop_rgb(0.0, 0.36, 0.24, 0.13)
        g.add_color_stop_rgb(0.5, 0.22, 0.14, 0.08)
        g.add_color_stop_rgb(1.0, 0.12, 0.07, 0.04)
    return g


def _grain(ctx, state):
    col = shade(WOOD_DARK, 0.9) if state != "burning" else (0.05, 0.04, 0.03)
    ctx.set_line_cap(1)
    for i in range(4):
        y0 = -34 + i * 6.5
        ctx.move_to(-108, y0 + 2)
        ctx.curve_to(-50, y0 - 3 + i, 20, y0 + 3 - i, 104, y0 - 2)
        ctx.set_line_width(1.0)
        ctx.set_source_rgba(col[0], col[1], col[2], 0.45)
        ctx.stroke()


def _draw_shadow(ctx, state):
    """Bóng đổ của thân trên mặt nước, lệch phải theo nguồn sáng trái."""
    sx = 14 if state != "broken" else 22
    _shadow(ctx, sx, 4, 150, 9, 0.30)
    _shadow(ctx, sx - 10, 3, 120, 5, 0.28)


def _draw_water(ctx, ph):
    ctx.set_line_cap(1)
    _seg(ctx, (-150, 2), (150, 2), 2.0, WATER_LINE, outline=False)
    for i in range(6):
        span = 40 + (i * 37) % 60
        x = -140 + ((i * 53 + ph * 60) % 280)
        y = 9 + (i % 3) * 5
        ctx.set_line_width(1.6)
        ctx.set_source_rgba(0.85, 0.95, 1.0, 0.35)
        ctx.move_to(x, y)
        ctx.line_to(x + span * 0.5, y)
        ctx.stroke()
    _circle(ctx, 118 + 2 * math.sin(TAU * ph), 6, 3.5, (0.95, 0.98, 1.0), outline=False)


def _draw_hull(ctx, state):
    _hull_path(ctx)
    ctx.set_source(_hull_gradient(state))
    ctx.fill_preserve()
    ctx.set_line_width(2.6)
    ctx.set_source_rgba(OUTLINE[0], OUTLINE[1], OUTLINE[2], 1.0)
    ctx.stroke()
    _grain(ctx, state)


def _draw_opening(ctx, state):
    _opening_path(ctx)
    ctx.set_source(_interior_gradient(state))
    ctx.fill_preserve()
    ctx.set_line_width(1.5)
    ctx.set_source_rgba(OUTLINE[0], OUTLINE[1], OUTLINE[2], 1.0)
    ctx.stroke()
    # bóng mép xa đổ xuống lòng thuyền (tối dưới mép phía trên)
    ctx.set_line_cap(1)
    ctx.move_to(-104, -44)
    ctx.curve_to(-40, -35, 40, -35, 114, -47)
    ctx.set_line_width(3.5)
    ctx.set_source_rgba(0.02, 0.01, 0.0, 0.45 if state != "burning" else 0.2)
    ctx.stroke()
    # mép sáng phía trên (bắt ánh sáng từ trên-trái)
    ctx.move_to(-106, -48)
    ctx.curve_to(-40, -39, 40, -39, 116, -52)
    ctx.set_line_width(2.2)
    ctx.set_source_rgba(RIM_LIGHT[0], RIM_LIGHT[1], RIM_LIGHT[2], 0.85 if state != "burning" else 0.3)
    ctx.stroke()


def _rect(ctx, x, y, w, h):
    ctx.rectangle(x, y, w, h)
    ctx.fill()


def _clip_interior(ctx):
    """Mọi bóng bên trong lòng thuyền đều bị cắt theo mép lòng."""
    ctx.save()
    _opening_path(ctx)
    ctx.clip()


def _draw_thwarts(ctx, xs):
    """Ghế ngang: mặt sáng phía trên, bóng đổ xuống phía dưới bên phải."""
    for x in xs:
        _poly(ctx, [(x - 22, -30), (x + 22, -30), (x + 22, -25), (x - 22, -25)], WOOD_DARK, lw=1.2)
        _seg(ctx, (x - 20, -29), (x + 20, -29), 1.2, shade(WOOD, 1.1), outline=False)
        ctx.set_source_rgba(SHADOW_RGB[0], SHADOW_RGB[1], SHADOW_RGB[2], 0.35)
        _rect(ctx, x - 20 + CAST[0] * 0.5, -24, 40, 2.5)


def _draw_props(ctx, state):
    """Đạo cụ nằm trên sàn lòng thuyền: gàu, giỏ tre, chiếu rơm, cuộn dây."""
    _clip_interior(ctx)
    # gàu múc nước: thân gỗ, vành sáng, dây buộc
    _shadow(ctx, -88, -14, 11, 3, 0.40)
    _seg(ctx, (-96, -46), (-92, -36), 1.4, ROPE)
    _poly(ctx, [(-100, -33), (-80, -33), (-82, -20), (-98, -20)], (0.46, 0.30, 0.16), lw=1.5)
    _seg(ctx, (-98, -31), (-82, -31), 1.4, RIM_LIGHT, outline=False)
    _seg(ctx, (-94, -22), (-86, -22), 2.5, (0.25, 0.16, 0.08), outline=False)
    # giỏ đan tre
    _shadow(ctx, -30, -18, 14, 3.5, 0.40)
    _poly(ctx, _arc_pts(-30, -22, 13, 11, math.pi, 2 * math.pi, 12), STRAW, lw=1.5)
    for k in (-8, -3, 2, 7):
        _seg(ctx, (-30 + k, -24), (-30 + k * 0.9, -30), 0.9, (0.45, 0.36, 0.18), outline=False)
    _seg(ctx, (-38, -23), (-22, -23), 0.9, (0.45, 0.36, 0.18), outline=False)
    _seg(ctx, (-36, -31), (-24, -31), 1.2, (0.92, 0.84, 0.55), outline=False)  # mép sáng
    # chiếu rơm trải sàn
    _shadow(ctx, -40, -16, 34, 3, 0.28)
    _poly(ctx, [(-70, -22), (-14, -23), (-8, -15), (-66, -14)], (0.70, 0.58, 0.32), outline=False)
    for k in range(1, 5):
        _seg(ctx, (-70 + k * 4, -22), (-66 + k * 4, -14), 0.8, (0.45, 0.36, 0.18), outline=False)
    # cuộn dây thừng ở mũi
    _shadow(ctx, 92, -12, 11, 3, 0.40)
    for r, col in ((10, (0.45, 0.35, 0.18)), (6.5, ROPE)):
        ctx.arc(90, -22, r, 0, TAU)
        ctx.set_source_rgba(col[0], col[1], col[2], 1.0)
        ctx.set_line_width(3.0)
        ctx.stroke()
    ctx.arc(90, -22, 2.5, 0, TAU)
    ctx.set_source_rgba(0.45, 0.35, 0.18, 1.0)
    ctx.fill()
    ctx.restore()


def _draw_crew(ctx, kit, ph, xs):
    _clip_interior(ctx)
    for i, x in enumerate(xs):
        _shadow(ctx, x, -13, 16, 3.5, 0.42)
    ctx.restore()
    for i, x in enumerate(xs):
        ctx.save()
        ctx.translate(x, -10)
        draw_human(ctx, kit, "civilian", "row", (ph + i * 0.11) % 1.0, 0.75)
        ctx.restore()


def _draw_paddles(ctx, xs, ph):
    """Mái chèo: cán từ tay xuống nước; lưỡi có bóng trên mặt nước."""
    for i, x in enumerate(xs):
        s = math.sin(TAU * ((ph + i * 0.11) % 1.0))
        pivot = (x + 6, -42)
        blade = (x + 6 + 46 * s, 4)
        _seg(ctx, pivot, blade, 3.0, WOOD)
        _shadow(ctx, blade[0], 4, 8, 2.2, 0.30)
        _ellipse(ctx, blade[0], blade[1] - 1, 6, 3.5, (0.62, 0.45, 0.26))
        ctx.set_source_rgba(OUTLINE[0], OUTLINE[1], OUTLINE[2], 1.0)
        ctx.set_line_width(1.2)
        ctx.arc(blade[0], blade[1] - 1, 6, 0, TAU)
        ctx.stroke()


def _draw_pennant(ctx, kit, ph, state):
    flag = hex2rgb(kit.get("mau_co", "#B71C1C"))
    top = (-122, -118)
    _seg(ctx, (-122, -46), top, 2.5, WOOD_DARK)
    w = math.sin(TAU * ph) * 5 if state != "broken" else 0.0
    ctx.move_to(top[0], top[1])
    ctx.curve_to(top[0] - 18, top[1] + w, top[0] - 34, top[1] - w, top[0] - 52, top[1] + w)
    ctx.line_to(top[0] - 46, top[1] + 16 + w)
    ctx.curve_to(top[0] - 30, top[1] + 16 - w, top[0] - 16, top[1] + 16 + w, top[0], top[1] + 22)
    ctx.close_path()
    ctx.set_source_rgba(flag[0], flag[1], flag[2], 1.0)
    ctx.fill_preserve()
    ctx.set_source_rgba(OUTLINE[0], OUTLINE[1], OUTLINE[2], 1.0)
    ctx.set_line_width(1.2)
    ctx.stroke()


def _draw_burning(ctx, ph):
    _ellipse(ctx, 0, -10, 150, 26, (1.0, 0.45, 0.1), 0.18)
    for i in range(8):
        fx = -112 + i * 28
        fl = 0.8 + 0.2 * math.sin(TAU * (ph * 2 + i * 0.27))
        h = (34 + 14 * ((i * 7) % 3) / 2) * fl
        base = -44 + 2 * math.sin(i)
        ctx.move_to(fx - 9, base)
        ctx.curve_to(fx - 12, base - h * 0.5, fx - 3, base - h * 0.8, fx + 1, base - h)
        ctx.curve_to(fx + 4, base - h * 0.7, fx + 11, base - h * 0.4, fx + 9, base)
        ctx.close_path()
        ctx.set_source_rgba(1.0, 0.42, 0.08, 0.95)
        ctx.fill_preserve()
        ctx.set_source_rgba(OUTLINE[0], OUTLINE[1], OUTLINE[2], 1.0)
        ctx.set_line_width(1.0)
        ctx.stroke()
    for j in range(4):
        t = (ph + j * 0.25) % 1.0
        x = -60 + j * 40 + 10 * math.sin(TAU * t)
        y = -95 - 120 * t
        _circle(ctx, x, y, 10 + 22 * t, (0.35, 0.35, 0.36), outline=False)


def _draw_broken_extras(ctx, ph):
    ctx.set_line_cap(1)
    ctx.move_to(-22, -46)
    ctx.line_to(-6, -30)
    ctx.line_to(8, -12)
    ctx.set_source_rgba(OUTLINE[0], OUTLINE[1], OUTLINE[2], 1.0)
    ctx.set_line_width(2.2)
    ctx.stroke()
    _poly(ctx, [(60, 2), (92, -6), (96, -2), (64, 6)], shade(WOOD, 0.85), lw=1.5)
    r = 14 + 6 * math.sin(TAU * ph)
    ctx.arc(-6, 2, r, math.pi * 1.05, math.pi * 1.95)
    ctx.set_source_rgba(0.9, 0.96, 1.0, 0.7)
    ctx.set_line_width(2.0)
    ctx.stroke()


# ---------------------------------------------------------------- hàm chính
def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ thuyền độc mộc tại gốc tọa độ (điểm chạm mặt nước).

    anim: "idle" | "row" (nhịp chèo nhanh hơn).
    state: "normal" | "burning" | "broken".
    """
    ph = ph % 1.0
    ctx.save()
    rowing_ph = ph * (1.0 if anim == "row" else 0.5)

    _draw_shadow(ctx, state)
    _draw_water(ctx, ph)

    if state == "broken":
        ctx.rotate(math.radians(6))

    _draw_hull(ctx, state)
    _draw_opening(ctx, state)

    crew_xs = [-62, -4, 54]
    if state == "normal":
        _draw_props(ctx, state)
        _draw_thwarts(ctx, crew_xs)
        _draw_crew(ctx, kit, rowing_ph, crew_xs)
        _draw_pennant(ctx, kit, ph, state)
        _draw_paddles(ctx, crew_xs, rowing_ph)
    elif state == "burning":
        _draw_props(ctx, state)
        _draw_burning(ctx, ph)
    elif state == "broken":
        _draw_props(ctx, state)
        _draw_broken_extras(ctx, ph)
    else:
        _draw_props(ctx, state)
        _draw_thwarts(ctx, crew_xs)
        _draw_crew(ctx, kit, rowing_ph, crew_xs)
        _draw_paddles(ctx, crew_xs, rowing_ph)

    # mép trên sau cùng: bắt sáng và che chân người chèo
    if state != "burning":
        ctx.move_to(-106, -48)
        ctx.curve_to(-40, -39, 40, -39, 116, -52)
        ctx.set_source_rgba(RIM_LIGHT[0], RIM_LIGHT[1], RIM_LIGHT[2], 0.6)
        ctx.set_line_width(1.6)
        ctx.stroke()

    _seg(ctx, (-112, 2), (112, 2), 3.0, WATER_LINE, outline=False)
    ctx.restore()
