# -*- coding: utf-8 -*-
"""V15 - Kích (halberd, cán dài, tầm cận). Đạo cụ cầm tay, gốc tọa độ = điểm cầm.
Hướng sang phải. 100 đơn vị = 1,8 m, kích 2,5 m ~ 139 đơn vị (thu bằng SCALE).
Ánh sáng: nguồn chính trên trái. Mặt sáng hướng trên-trái, mặt tối hướng dưới-phải.
Bóng đổ: hình chiếu dẹt xuống mặt đất, lệch về phải theo hướng ánh sáng, hai lớp penumbra."""
import math
import cairo
from engine.rig import hex2rgb, shade, OUTLINE

TAU = math.tau
META = {"id": "V15", "ten": "Kích", "length_m": 2.5, "kind": "prop"}

SCALE = 0.72
STEEL = (0.74, 0.76, 0.79)
STEEL_HI = (0.98, 0.99, 1.00)
STEEL_MID = (0.60, 0.63, 0.68)
STEEL_SH = (0.30, 0.33, 0.40)
WOOD = (0.46, 0.30, 0.16)
WOOD_HI = (0.80, 0.62, 0.42)
WOOD_SH = (0.18, 0.10, 0.05)
CORD = (0.20, 0.10, 0.06)
# lớp bóng: (alpha, độ dịch dọc thêm) - penumbra mờ rồi lõi đậm
SHADOW_PASSES = ((0.22, 3.0), (0.50, 0.0))
# x' = x - 0.34*y (đỉnh đổ bóng sang phải), y' = 0.26*y + dịch xuống nền
SHADOW_MATRIX = (1.0, 0.0, -0.34, 0.26, 6.0, 20.0)


def _rgba(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _poly(ctx, pts, c, a=1.0, edge=True, lw=1.8):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _rgba(ctx, c, a)
    if edge:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _rgba(ctx, OUTLINE, a)
        ctx.stroke()
    else:
        ctx.fill()


def _line(ctx, p, q, w, c, a=1.0, edge=True):
    ctx.set_line_cap(1)
    if edge:
        ctx.set_line_width(w + 2.4)
        _rgba(ctx, OUTLINE, a)
        ctx.move_to(*p)
        ctx.line_to(*q)
        ctx.stroke()
    ctx.set_line_width(w)
    _rgba(ctx, c, a)
    ctx.move_to(*p)
    ctx.line_to(*q)
    ctx.stroke()


def _motion(ctx, anim, ph):
    """Biến đổi theo động tác quanh điểm cầm (đơn vị gốc, trước SCALE)."""
    if anim == "thrust":
        k = math.sin(math.pi * ph) ** 2
        ctx.translate(18 * k, -1.5 * k)
    elif anim == "hook":
        ctx.rotate(math.radians(-32 * math.sin(TAU * ph)))
    elif anim == "attack":
        k = math.sin(math.pi * ph) ** 2
        ctx.translate(12 * k, 0)
        ctx.rotate(math.radians(-18 * math.sin(TAU * ph)))
    else:  # idle: nhịp thở nhẹ
        ctx.rotate(math.radians(1.5 * math.sin(TAU * ph)))


def _steel_grad(y0, y1):
    """Gradient thép: sáng ở mép trên-trái, tối ở mép dưới-phải (đổ khối)."""
    g = cairo.LinearGradient(100, y0, 150, y1)
    g.add_color_stop_rgb(0.0, *STEEL_HI)
    g.add_color_stop_rgb(0.45, *STEEL)
    g.add_color_stop_rgb(1.0, *STEEL_SH)
    return g


def _wood_grad():
    """Gradient thân gỗ theo tiết diện: trên sáng, dưới tối."""
    g = cairo.LinearGradient(0, -5, 0, 5)
    g.add_color_stop_rgb(0.0, *WOOD_HI)
    g.add_color_stop_rgb(0.5, *WOOD)
    g.add_color_stop_rgb(1.0, *WOOD_SH)
    return g


def _body(ctx, kit, ph, state, sh_alpha):
    """sh_alpha None: vẽ vật thể; số: vẽ bóng đen với alpha đó (không viền)."""
    gold = hex2rgb(kit.get("mau_vien", "#FFC107"))
    red = hex2rgb(kit.get("mau_co", "#B71C1C"))
    is_shadow = sh_alpha is not None
    edge = not is_shadow
    broken = state == "broken"
    burning = state == "burning"
    wood = shade(WOOD, 0.6) if burning else WOOD
    sway = 2.5 * math.sin(TAU * ph)

    def col(c, a=1.0):
        return ((0.0, 0.0, 0.0), sh_alpha) if is_shadow else (c, a)

    def pl(pts, c, lw=1.8):
        rgb, a = col(c)
        _poly(ctx, pts, rgb, a, edge=edge, lw=lw)

    def ln(p, q, w, c, outline=True):
        rgb, a = col(c)
        _line(ctx, p, q, w, rgb, a, edge=edge and outline)

    def cr(build, c, grad=None):
        build(ctx)
        if grad is not None and not is_shadow:
            ctx.set_source(grad)
        else:
            rgb, a = col(c)
            _rgba(ctx, rgb, a)
        if edge:
            ctx.fill_preserve()
            ctx.set_line_width(1.8)
            _rgba(ctx, OUTLINE)
            ctx.stroke()
        else:
            ctx.fill()

    def upper(c):  # lưỡi liềm trên, mũi cong vươn lên
        c.move_to(104, -5)
        c.curve_to(106, -36, 116, -52, 140, -56)
        c.curve_to(126, -46, 118, -32, 112, -6)
        c.close_path()

    def lower(c):  # ngạnh dưới
        c.move_to(104, 5)
        c.curve_to(110, 18, 120, 27, 136, 25)
        c.curve_to(122, 19, 115, 12, 112, 6)
        c.close_path()

    def knot(c):
        c.arc(103, 8, 3.4, 0, TAU)

    def head():
        # cổ đồng (ferrule) + cổ thép + mũi nhọn giữa
        pl([(96, -7), (110, -7), (110, 7), (96, 7)], gold)
        pl([(89, -6), (96, -6), (96, 6), (89, 6)], shade(gold, 0.72), lw=1.3)
        pl([(108, -5), (142, -2), (154, 0), (142, 2), (108, 5)], STEEL)
        if not is_shadow:
            ln((110, -3.8), (146, -1.2), 1.4, STEEL_HI, False)     # sáng mũi
            ln((110, 3.6), (146, 1.4), 1.2, STEEL_SH, False)       # tối mũi
        cr(upper, STEEL, None if is_shadow else _steel_grad(-56, 10))
        cr(lower, STEEL, None if is_shadow else _steel_grad(-10, 26))
        if not is_shadow:
            # cạnh ngoài sáng (trên-trái), lõi tối cạnh trong (dưới-phải)
            ln((107, -24), (118, -46), 2.2, STEEL_HI, False)
            ln((118, -46), (138, -54), 1.6, STEEL_HI, False)
            ln((114, -10), (122, -30), 3.0, STEEL_MID, False)
            ln((114, 9), (128, 21), 2.6, STEEL_SH, False)
            ln((109, 1), (112, -6), 1.4, STEEL_SH, False)
            # đường sống lưỡi và điểm sáng đầu mũi
            ln((120, -34), (136, -50), 0.8, (0.9, 0.92, 0.95), False)
            ln((138, -1), (152, 0), 0.9, (1.0, 1.0, 1.0), False)
        # tua đỏ treo dưới cổ (4 dải, đầu vàng)
        for dx in (-4.5, -1.5, 1.5, 4.5):
            tip = (100 + dx * 1.4 + sway, 30 + abs(sway) * 0.3)
            ln((103, 7), tip, 3.2, red)
            if not is_shadow:
                ln((103, 7), tip, 1.0, shade(red, 1.35), False)
        cr(knot, gold)

    def shaft():
        end = 40 if broken else 98
        if is_shadow:
            ln((-42, 0), (end, 0), 7.5, wood)
        else:
            ctx.set_line_cap(1)
            ctx.set_line_width(9.9)
            _rgba(ctx, OUTLINE)
            ctx.move_to(-42, 0); ctx.line_to(end, 0); ctx.stroke()
            ctx.set_line_width(7.5)
            ctx.set_source(_wood_grad())
            ctx.move_to(-42, 0); ctx.line_to(end, 0); ctx.stroke()
            ln((10, -0.8), (60, -1.2), 0.9, WOOD_SH, False)       # thớ gỗ
            ln((-24, 1.0), (-4, 0.6), 0.9, WOOD_SH, False)
        if broken:
            pl([(40, -4.5), (45, -6.5), (43, -1), (49, 0.5), (42, 4.5)], wood)
        pl([(-45, -5.5), (-38, -6.4), (-38, 6.4), (-45, 5.5)], gold)  # bít đồng đuôi
        pl([(-15, -5.5), (9, -5.5), (9, 5.5), (-15, 5.5)], shade(red, 0.85), lw=1.3)
        if not is_shadow:
            for x in range(-13, 9, 4):
                ln((x, -5), (x + 2, 5), 1.1, CORD, False)

    def flames():
        for i in range(7):
            f = TAU * ph * 2 + i * 1.7
            r = 5 + 4 * abs(math.sin(f))
            cx = 110 + i * 4.5
            cy = -14 - (i % 3) * 9 - 3 * math.sin(f)
            ctx.arc(cx, cy, r, 0, TAU)
            _rgba(ctx, (1.0, 0.45, 0.10), 0.75)
            ctx.fill()
            ctx.arc(cx, cy + 1.5, r * 0.5, 0, TAU)
            _rgba(ctx, (1.0, 0.9, 0.35), 0.9)
            ctx.fill()

    shaft()
    if broken:
        ctx.save()
        ctx.translate(26, 24)
        ctx.rotate(1.1)
        head()
        ctx.restore()
    else:
        head()
    if burning and not is_shadow:
        flames()


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ kích quanh điểm cầm. state: normal | burning | broken."""
    ph = ph % 1.0
    # bóng đổ: hai lớp (penumbra mờ + lõi đậm), hình chiếu dẹt trên nền
    xx, yx, xy, yy, x0, y0 = SHADOW_MATRIX
    for alpha, dy in SHADOW_PASSES:
        ctx.save()
        ctx.transform(cairo.Matrix(xx, yx, xy, yy, x0, y0 + dy))
        ctx.scale(SCALE, SCALE)
        _motion(ctx, anim, ph)
        _body(ctx, kit, ph, state, alpha)
        ctx.restore()
    # vật thể
    ctx.save()
    ctx.scale(SCALE, SCALE)
    _motion(ctx, anim, ph)
    _body(ctx, kit, ph, state, None)
    ctx.restore()
