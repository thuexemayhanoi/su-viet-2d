# -*- coding: utf-8 -*-
"""V36 - Dùi đục thuyền (đạo cụ đặc chủng, Yết Kiêu, thế kỷ 13).

Gốc tọa độ = chỗ cầm tay; mũi dùi hướng sang phải.
Ánh sáng: một nguồn sáng chính theo giờ trong ngày (LIGHTS). Mặt sáng quay về nguồn,
bóng đổ lệch ngược hướng nguồn sáng, mặt tối đổ khối.
state: normal | burning | broken.
"""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "V36", "ten": "Dùi đục thuyền", "length_m": 0.8, "kind": "prop"}

TAU = math.tau
TIP_X = 26.0
WOOD = (0.42, 0.27, 0.14)
IRON = (0.62, 0.63, 0.67)
IRON_HI = (0.90, 0.91, 0.95)
IRON_LO = (0.27, 0.28, 0.33)
BRASS = (0.80, 0.66, 0.30)

LIGHTS = {
    "morning": (-0.90, -0.42),
    "noon": (-0.45, -0.89),
    "afternoon": (-0.70, -0.70),
    "dusk": (-0.97, -0.25),
}


def _rgba(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _disc(ctx, x, y, r, rgb, a=1.0):
    ctx.new_path()
    ctx.arc(x, y, r, 0, TAU)
    _rgba(ctx, rgb, a)
    ctx.fill()


def _light_vec(light):
    lx, ly = LIGHTS.get(light, LIGHTS["noon"])
    n = math.hypot(lx, ly) or 1.0
    return lx / n, ly / n


def _handle_path(ctx, ox=0.0, oy=0.0):
    ctx.new_path()
    ctx.move_to(ox - 2, oy - 5)
    ctx.line_to(ox - 15, oy - 5)
    ctx.arc_negative(ox - 15, oy, 5, -math.pi / 2, -3 * math.pi / 2)
    ctx.line_to(ox - 2, oy + 5)
    ctx.close_path()


def _shank_pts(state):
    if state == "broken":
        return [(0, -3.2), (12, -2.6), (14, -3.6), (15.5, -1.2), (13.5, 0.2),
                (15.8, 1.8), (13, 2.8), (0, 3.2)]
    return [(0, -3.2), (22, -1.6), (TIP_X, 0), (22, 1.6), (0, 3.2)]


def _trace(ctx, pts):
    ctx.new_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _shadow(ctx, state, light):
    """Bóng đổ hai lớp (bán dạ + lõi) lệch ngược nguồn sáng; có cả bóng tua dây."""
    lx, ly = _light_vec(light)
    k = 7.5 if ly > -0.5 else 5.5
    pts = _shank_pts(state)
    for kk, a in ((k, 0.15), (k * 0.65, 0.20)):
        ctx.save()
        ctx.translate(-lx * kk, -ly * kk)
        _rgba(ctx, (0.10, 0.06, 0.04), a)
        _handle_path(ctx)
        ctx.fill()
        _trace(ctx, pts)
        ctx.fill()
        # bóng tua dây
        ctx.new_path()
        ctx.arc(-21, 9, 2.6, 0, TAU)
        ctx.fill()
        _trace(ctx, [(-23, 11), (-19, 11), (-18.5, 21), (-23.5, 21)])
        ctx.fill()
        ctx.restore()


def _draw_handle(ctx, kit, drilling, ph, light):
    lx, ly = _light_vec(light)
    sg = -1.0 if ly < 0 else 1.0            # sgn của phía sáng theo trục y (âm = trên)
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    wood = mix(WOOD, (0.55, 0.38, 0.20), 0.5)   # sáng hơn một chút để đọc ở cỡ nhỏ
    hi = mix(wood, (1.0, 0.9, 0.65), 0.45)
    lo = shade(wood, 0.55)
    mid = shade(wood, 0.82)

    _handle_path(ctx)
    _rgba(ctx, wood)
    ctx.fill()

    ctx.save()
    _handle_path(ctx)
    ctx.clip()
    # khối trụ: sáng ở phía nguồn sáng, tối ở phía đối diện
    yl = sg * 3.0
    _poly(ctx, [(-21, yl - 1.1), (-1, yl - 1.1), (-1, yl + 1.1), (-21, yl + 1.1)], hi, outline=False)
    _seg(ctx, (-21, sg * 1.0), (-1, sg * 1.0), 1.4, mix(wood, hi, 0.4), outline=False)
    _seg(ctx, (-21, -sg * 1.8), (-1, -sg * 1.8), 2.2, mid, outline=False)
    _poly(ctx, [(-21, -sg * 3.2), (-1, -sg * 3.2), (-1, -sg * 6), (-21, -sg * 6)], lo, outline=False)
    shift = (ph * 3.2) % 3.2 if drilling else 0.0
    for k in range(7):
        x0 = -19 + k * 2.6 + shift
        _seg(ctx, (x0, -5), (x0 + 1.6, 5), 0.6, shade(wood, 0.62), outline=False)
    # bọc dây vải màu áo, có mặt sáng/tối
    _poly(ctx, [(-13, -5), (-9, -5), (-9, 5), (-13, 5)], cloth, outline=False)
    for k in range(4):
        x0 = -13.5 + k * 1.3
        _seg(ctx, (x0, -5), (x0 + 1.6, 5), 0.7, shade(cloth, 0.55), outline=False)
    _seg(ctx, (-13, sg * 2.8), (-9, sg * 2.8), 0.9, mix(cloth, (1, 1, 1), 0.4), outline=False)
    _poly(ctx, [(-13, -sg * 3.2), (-9, -sg * 3.2), (-9, -sg * 5), (-13, -sg * 5)], shade(cloth, 0.55), outline=False)
    # vòng giáp gần cổ đồng
    _poly(ctx, [(-6.2, -5), (-4.4, -5), (-4.4, 5), (-6.2, 5)], armor, outline=False)
    _seg(ctx, (-6.0, sg * 3.0), (-4.6, sg * 3.0), 0.7, mix(armor, (1, 1, 1), 0.4), outline=False)
    # bóng tiếp xúc dưới cổ đồng
    _poly(ctx, [(-4.4, -5), (-2, -5), (-2, 5), (-4.4, 5)], (0.08, 0.04, 0.02), outline=False)
    ctx.restore()

    # cạnh sáng bên nguồn sáng ngang (đầu cán)
    if lx < -0.6:
        ctx.new_path()
        ctx.arc(-15, 0, 4.2, math.pi * 0.62, math.pi * 1.38)
        ctx.set_line_width(0.9)
        _rgba(ctx, hi, 0.85)
        ctx.stroke()

    _handle_path(ctx)
    ctx.set_line_width(1.8)
    _rgba(ctx, OUTLINE)
    ctx.stroke()

    # nắp đồng ở đuôi
    _seg(ctx, (-19.5, -4.5), (-19.5, 4.5), 2.2, trim)
    _seg(ctx, (-20.2, -3.6), (-20.2, 3.6), 0.6, mix(trim, (1, 1, 1), 0.5), outline=False)
    _circle(ctx, -19.5, 0, 1.1, BRASS, outline=False)


def _draw_tassel(ctx, kit, drilling, ph, light):
    flag = hex2rgb(kit.get("mau_co", "#B71C1C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    lx, ly = _light_vec(light)
    s = math.sin(TAU * ph)
    sway = (1.6 if drilling else 0.6) * s
    x0, y0 = -19.5, 4.5
    kx, ky = -21.0 + sway, 9.5
    _seg(ctx, (x0, y0), (kx, ky), 1.2, shade(flag, 0.6))
    # sợi xòe: phía tối đậm hơn
    for k in range(-3, 4):
        fx = kx + k * 0.9
        col = mix(flag, (1, 0.6, 0.5), 0.25) if (k < 0) == (lx < 0) else shade(flag, 0.62)
        _seg(ctx, (kx + k * 0.4, ky + 2.0), (fx + k * 0.5 + sway * 0.4, ky + 13.0), 1.1, col, outline=False)
    _poly(ctx, [(kx - 1.5, ky + 2.0), (kx + 1.5, ky + 2.0), (kx + 2.3, ky + 6.5), (kx - 2.3, ky + 6.5)], flag, lw=1.0)
    _seg(ctx, (kx - 1.2, ky + 3.6), (kx + 1.2, ky + 3.6), 0.8, trim, outline=False)
    _circle(ctx, kx, ky, 2.4, trim, lw=1.0)
    _disc(ctx, kx + (-0.8 if lx < 0 else 0.8), ky - 0.8, 0.7, (1, 0.96, 0.7), 0.9)


def _draw_ferrule(ctx, light):
    lx, ly = _light_vec(light)
    sg = -1.0 if ly < 0 else 1.0
    metal = mix(IRON, BRASS, 0.45)
    _poly(ctx, [(-2.4, -4.6), (0.4, -4.6), (0.4, 4.6), (-2.4, 4.6)], metal, lw=1.3)
    _poly(ctx, [(-2.2, -sg * 1.2), (0.2, -sg * 1.2), (0.2, -sg * 4.4), (-2.2, -sg * 4.4)],
          shade(metal, 0.6), outline=False)
    _seg(ctx, (-2.0, sg * 3.2), (0.0, sg * 3.2), 1.0, mix(metal, (1, 1, 1), 0.55), outline=False)


def _draw_shank(ctx, state, ph, s, light):
    lx, ly = _light_vec(light)
    sg = -1.0 if ly < 0 else 1.0
    pts = _shank_pts(state)
    if state == "burning":
        hot = mix(IRON, (1.0, 0.45, 0.10), 0.72 + 0.08 * s)
        _poly(ctx, pts, hot, lw=1.4)
        ctx.save()
        pat = cairo.RadialGradient(TIP_X - 4, 0, 0, TIP_X - 4, 0, 16 + 2 * s)
        pat.add_color_stop_rgba(0.0, 1.0, 0.75, 0.30, 0.85)
        pat.add_color_stop_rgba(0.5, 1.0, 0.45, 0.10, 0.35)
        pat.add_color_stop_rgba(1.0, 1.0, 0.30, 0.05, 0.0)
        ctx.set_source(pat)
        ctx.new_path()
        ctx.arc(TIP_X - 4, 0, 16 + 2 * s, 0, TAU)
        ctx.fill()
        ctx.restore()
        for i in range(3):
            t = (ph + i / 3.0) % 1.0
            _disc(ctx, TIP_X - 2 + 4 * math.sin(TAU * (t + i * 0.3)), -3 - 22 * t,
                  0.9 + 1.0 * (1 - t), (1.0, 0.55 + 0.2 * (1 - t), 0.15), 0.8 * (1 - t))
    else:
        _poly(ctx, pts, IRON, lw=1.4)
        # hai mặt chia theo gờ sống giữa: mặt hướng sáng và mặt tối
        ctx.save()
        _trace(ctx, pts)
        ctx.clip()
        _poly(ctx, [(-1, sg * 0.2), (30, sg * 0.0), (30, sg * 5), (-1, sg * 5)],
              mix(IRON, IRON_HI, 0.55), outline=False)
        _poly(ctx, [(-1, -sg * 0.2), (30, -sg * 0.0), (30, -sg * 5), (-1, -sg * 5)],
              mix(IRON, IRON_LO, 0.75), outline=False)
        # bóng cổ đồng đổ lên thân sắt
        _poly(ctx, [(0, -4), (2.2, -4), (2.2, 4), (0, 4)], (0.10, 0.10, 0.14), outline=False)
        ctx.restore()
        _trace(ctx, pts)
        ctx.set_line_width(1.4)
        _rgba(ctx, OUTLINE)
        ctx.stroke()

    if state == "broken":
        _seg(ctx, (3, sg * 1.8), (12, sg * 1.4), 0.9, IRON_HI, outline=False)
        _seg(ctx, (3, -sg * 2.0), (12, -sg * 1.6), 0.9, IRON_LO, outline=False)
        return
    # vệt sáng dọc cạnh về phía nguồn sáng, ánh phản chiếu ở mũi
    _seg(ctx, (3, sg * 2.0), (20, sg * 0.9), 0.9, IRON_HI, outline=False)
    _seg(ctx, (4, -sg * 0.1), (18, 0.0), 0.5, mix(IRON, (1, 1, 1), 0.25), outline=False)
    _disc(ctx, TIP_X - 3.2, sg * 0.3, 0.8, (1, 1, 1), 0.9)


def _draw_bubbles(ctx, ph):
    for i in range(3):
        t = (ph + i / 3.0) % 1.0
        x = TIP_X + 2 + 2.0 * math.sin(TAU * (t + i * 0.37))
        y = -2 - 26 * t
        r = 1.2 + 1.4 * t
        a = 0.9 * (1 - t) + 0.1
        _disc(ctx, x, y, r, (0.80, 0.92, 1.0), a)
        ctx.new_path()
        ctx.arc(x, y, r, 0, TAU)
        _rgba(ctx, (0.25, 0.40, 0.50), 0.7 * a)
        ctx.set_line_width(0.6)
        ctx.stroke()
        _disc(ctx, x - r * 0.3, y - r * 0.3, r * 0.3, (1, 1, 1), 0.8 * a)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal", light="noon"):
    kit = kit or {}
    drilling = anim in ("drill", "thrust", "attack")
    s = math.sin(TAU * ph)
    press = 3.0 * max(0.0, s) if drilling else 0.0
    bob = 0.6 * s if anim == "idle" else 0.0
    rot = 4.0 * s if drilling else 0.0

    ctx.save()
    ctx.translate(press, bob)
    ctx.rotate(math.radians(rot))

    _shadow(ctx, state, light)
    _draw_shank(ctx, state, ph, s, light)
    _draw_ferrule(ctx, light)
    _draw_handle(ctx, kit, drilling, ph, light)
    _draw_tassel(ctx, kit, drilling, ph, light)

    if drilling and state != "broken":
        _draw_bubbles(ctx, ph)

    ctx.restore()
