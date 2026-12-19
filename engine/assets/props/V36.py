# -*- coding: utf-8 -*-
"""V36 - Dùi đục thuyền (đạo cụ đặc chủng, Yết Kiêu, thế kỷ 13).

Gốc tọa độ = chỗ cầm tay; mũi dùi hướng sang phải.
Ánh sáng: một nguồn sáng chính theo giờ trong ngày (LIGHTS). Mặt sáng quay về nguồn,
bóng đổ lệch ngược hướng nguồn sáng.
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
IRON_HI = (0.88, 0.89, 0.93)
IRON_LO = (0.30, 0.31, 0.35)
BRASS = (0.80, 0.66, 0.30)

# Hướng về phía nguồn sáng (x, y); y âm = phía trên. Mặc định: mặt trời trên-trái.
LIGHTS = {
    "morning": (-0.90, -0.42),   # mặt trời mọc, thấp bên trái
    "noon":    (-0.45, -0.89),   # trưa, phía trên-trái
    "afternoon": (-0.70, -0.70), # chiều, nghiêng hơn
    "dusk":    (-0.97, -0.25),   # hoàng hôn, rất thấp
}


def _rgba(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _disc(ctx, x, y, r, rgb, a=1.0):
    ctx.new_path()
    ctx.arc(x, y, r, 0, TAU)
    _rgba(ctx, rgb, a)
    ctx.fill()


def _handle_path(ctx, ox=0.0, oy=0.0):
    """Cán gỗ: thân chữ nhật x từ -15 đến -2, đầu tròn bán kính 5 tại x=-15 (tới x=-20)."""
    ctx.new_path()
    ctx.move_to(ox - 2, oy - 5)
    ctx.line_to(ox - 15, oy - 5)
    ctx.arc_negative(ox - 15, oy, 5, -math.pi / 2, -3 * math.pi / 2)
    ctx.line_to(ox - 2, oy + 5)
    ctx.close_path()


def _shank_pts(state):
    """Thân sắt: thon dần về mũi tại TIP_X; bản gãy có mép lởm chởm."""
    if state == "broken":
        return [(0, -3.2), (12, -2.6), (14, -3.6), (15.5, -1.2), (13.5, 0.2),
                (15.8, 1.8), (13, 2.8), (0, 3.2)]
    return [(0, -3.2), (22, -1.6), (TIP_X, 0), (22, 1.6), (0, 3.2)]


def _light_vec(light):
    lx, ly = LIGHTS.get(light, LIGHTS["noon"])
    n = math.hypot(lx, ly) or 1.0
    return lx / n, ly / n


def _shadow(ctx, state, light):
    """Bóng đổ phẳng lệch ngược hướng nguồn sáng, độ dài tỉ lệ với góc thấp của mặt trời."""
    lx, ly = _light_vec(light)
    k = 5.0 if ly > -0.5 else 4.0
    ctx.save()
    ctx.translate(-lx * k, -ly * k)
    _rgba(ctx, (0.0, 0.0, 0.0), 0.22)
    _handle_path(ctx)
    ctx.fill()
    pts = _shank_pts(state)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.fill()
    ctx.restore()


def _draw_handle(ctx, kit, drilling, ph):
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    hi = mix(WOOD, (1.0, 0.9, 0.7), 0.35)
    lo = shade(WOOD, 0.6)
    core = shade(WOOD, 0.8)

    _handle_path(ctx)
    _rgba(ctx, WOOD)
    ctx.fill()

    ctx.save()
    _handle_path(ctx)
    ctx.clip()
    # khối tròn: dải tối ở đáy, sáng ở đỉnh, đầu cán (x<-15) cũng được đổ bóng
    _seg(ctx, (-21, -2.6), (-3, -2.6), 1.8, hi, outline=False)
    _seg(ctx, (-21, 0.2), (-3, 0.2), 1.6, core, outline=False)
    _seg(ctx, (-21, 3.6), (-3, 3.6), 2.2, lo, outline=False)
    _poly(ctx, [(-21, 5), (-3, 5), (-3, 7), (-21, 7)], shade(WOOD, 0.45), outline=False)
    # vân gỗ: khi khoan, vân lệch dần cho cảm giác cán xoay
    shift = (ph * 3.2) % 3.2 if drilling else 0.0
    for k in range(7):
        x0 = -19 + k * 2.6 + shift
        _seg(ctx, (x0, -5), (x0 + 1.6, 5), 0.7, shade(WOOD, 0.62), outline=False)
    # bọc dây vải (màu áo)
    _poly(ctx, [(-13, -5), (-9, -5), (-9, 5), (-13, 5)], cloth, outline=False)
    for k in range(4):
        x0 = -13.5 + k * 1.3
        _seg(ctx, (x0, -5), (x0 + 1.6, 5), 0.7, shade(cloth, 0.6), outline=False)
    _seg(ctx, (-13, -2.8), (-9, -2.8), 0.8, mix(cloth, (1, 1, 1), 0.35), outline=False)
    _poly(ctx, [(-6, -5), (-4.6, -5), (-4.6, 5), (-6, 5)], armor, outline=False)
    ctx.restore()

    _handle_path(ctx)
    ctx.set_line_width(1.8)
    _rgba(ctx, OUTLINE)
    ctx.stroke()

    # nắp đồng ở đuôi
    _seg(ctx, (-19.5, -4.5), (-19.5, 4.5), 2.0, trim)
    _circle(ctx, -19.5, 0, 1.1, BRASS, outline=False)


def _draw_tassel(ctx, kit, drilling, ph):
    """Tua dây: cuống mảnh, nút gút, cụm sợi xòe ra (không đọc như chiếc cốc)."""
    flag = hex2rgb(kit.get("mau_co", "#B71C1C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    s = math.sin(TAU * ph)
    sway = (1.6 if drilling else 0.6) * s
    x0, y0 = -19.5, 4.5
    kx, ky = -21.0 + sway, 9.0          # nút gút
    _seg(ctx, (x0, y0), (kx, ky), 1.0, shade(flag, 0.7), outline=False)
    _circle(ctx, kx, ky, 2.2, trim, lw=0.9)
    # cụm sợi xòe
    for k in range(-3, 4):
        fx = kx + k * 0.9
        _seg(ctx, (kx + k * 0.4, ky + 2.0), (fx + k * 0.5 + sway * 0.4, ky + 12.5), 1.0,
             flag if k % 2 else shade(flag, 0.75), outline=False)
    _poly(ctx, [(kx - 1.4, ky + 2.0), (kx + 1.4, ky + 2.0), (kx + 2.2, ky + 6.5), (kx - 2.2, ky + 6.5)],
          flag, lw=0.9)
    _seg(ctx, (kx - 1.2, ky + 3.5), (kx + 1.2, ky + 3.5), 0.8, trim, outline=False)


def _draw_ferrule(ctx):
    """Cổ đồng nối thân sắt với cán, có mặt sáng."""
    metal = mix(IRON, BRASS, 0.4)
    _poly(ctx, [(-2.4, -4.4), (0.2, -4.4), (0.2, 4.4), (-2.4, 4.4)], metal, lw=1.2)
    _seg(ctx, (-2.0, -3.0), (-0.4, -3.0), 0.8, mix(metal, (1, 1, 1), 0.45), outline=False)
    _seg(ctx, (-0.6, -3.0), (-0.6, 3.0), 0.7, shade(metal, 0.6), outline=False)


def _draw_shank(ctx, state, ph, s):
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

    if state == "broken":
        _seg(ctx, (2, -1.8), (12, -1.4), 0.9, IRON_HI, outline=False)
        _seg(ctx, (2, 2.0), (12, 1.6), 0.9, IRON_LO, outline=False)
        return
    # mặt sáng trên, mặt tối dưới, cạnh mũi có ánh phản chiếu
    _seg(ctx, (1, -1.4), (20, -0.7), 1.0, IRON_HI, outline=False)
    _seg(ctx, (1, 1.8), (20, 0.9), 1.0, IRON_LO, outline=False)
    _seg(ctx, (4, 0.2), (17, 0.5), 0.5, mix(IRON, (1, 1, 1), 0.2), outline=False)
    # đầu mũi: một mặt sáng nhỏ để nhọn rõ
    _poly(ctx, [(TIP_X - 5, -0.8), (TIP_X - 0.6, 0.0), (TIP_X - 5, 0.6)], IRON_HI, outline=False)


def _draw_bubbles(ctx, ph):
    """Bọt khí bốc lên khi khoan dưới nước; viền mảnh để đọc được trên nền sáng."""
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


def draw(ctx, kit, anim="idle", ph=0.0, state="normal", light="noon"):
    kit = kit or {}
    drilling = anim in ("drill", "thrust", "attack")
    s = math.sin(TAU * ph)
    press = 3.0 * max(0.0, s) if drilling else 0.0       # đẩy tới khi khoan
    bob = 0.6 * s if anim == "idle" else 0.0
    rot = 4.0 * s if drilling else 0.0                   # xoay nhẹ quanh trục cán

    ctx.save()
    ctx.translate(press, bob)
    ctx.rotate(math.radians(rot))

    _shadow(ctx, state, light)
    _draw_shank(ctx, state, ph, s)
    _draw_ferrule(ctx)
    _draw_handle(ctx, kit, drilling, ph)
    _draw_tassel(ctx, kit, drilling, ph)

    if drilling and state != "broken":
        _draw_bubbles(ctx, ph)

    ctx.restore()
