# -*- coding: utf-8 -*-
"""V25 - Cọc gỗ bịt sắt (Bạch Đằng 938 / 981 / 1288): cụm cọc cắm dưới lòng sông.
Gốc tọa độ = mặt nước tại chân cọc gần nhất. Hướng sang phải, 100 đơn vị = 1,8 m.
Ánh sáng: mặt trời giữa ngày từ trên-trái; bóng đổ hình thang dài hướng phải-dưới trên mặt nước,
phản chiếu mờ dưới mỗi cọc, vùng nước chìm pha xanh, vệt nắng rơi phía trái.
Không đọc file, không mạng, không random toàn cục."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix, OUTLINE

META = {"id": "V25", "ten": "Cọc gỗ bịt sắt", "length_m": 2.4, "kind": "prop"}

TAU = math.tau
WOOD_LIT = (0.74, 0.56, 0.35)
IRON_LIT = (0.86, 0.87, 0.89)
RATTAN = (0.55, 0.40, 0.22)
HAZE = (0.60, 0.70, 0.72)
SUN_DX, SUN_DY = 0.62, 0.14          # bóng trên nước: dài sang phải, nén theo chiều sâu
WATER_TINT = (0.14, 0.30, 0.34)
SHADOW_RGB = (0.03, 0.06, 0.07)

BACK_ROW = [
    (-118, -4, -6, 74, 7.0), (-86, -2, 5, 82, 6.5), (-52, -5, -4, 68, 7.5),
    (-18, -2, 6, 80, 6.5), (16, -6, -5, 76, 7.0), (50, -3, 4, 84, 6.5),
    (84, -5, -6, 70, 7.0), (116, -2, 3, 78, 6.5),
]
FRONT_ROW = [
    (-100, 10, 4, 108, 10.0), (-58, 12, -7, 116, 10.5), (-14, 9, 5, 104, 10.0),
    (30, 11, -6, 118, 11.0), (74, 10, 6, 106, 10.0), (112, 12, -3, 100, 9.5),
]
BROKEN_IDX = (1, 4)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _poly_path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _fill(ctx, pts, rgb, a=1.0):
    _poly_path(ctx, pts)
    _c(ctx, rgb, a)
    ctx.fill()


def _stroke_pts(ctx, pts, lw=1.8):
    _poly_path(ctx, pts)
    _c(ctx, OUTLINE)
    ctx.set_line_width(lw)
    ctx.stroke()


def _tone(x):
    """Biến thể tông gỗ theo vị trí (tất định, không random)."""
    return 0.92 + 0.08 * math.sin(x * 0.37) + 0.04 * math.cos(x * 1.9)


def _local_frame(ctx, b, lean):
    """Hệ cục bộ: gốc = chân cọc, trục -y là hướng lên, đã xoay theo nghiêng."""
    ctx.translate(b[0], b[1])
    ctx.rotate(math.radians(lean))


def _shadow(ctx, b, L, w, alpha):
    """Bóng hình thang đổ sang phải-dưới: đậm ở chân, nhạt dần về đầu bóng; có vệt tiếp xúc."""
    x, y = b
    sx, sy = SUN_DX * L, SUN_DY * L
    near = [(x - w * 0.9, y), (x + w * 0.9, y)]
    far = [(x + sx + w * 0.2, y + sy), (x + sx - w * 0.2, y + sy)]
    grad = cairo.LinearGradient(x, y, x + sx, y + sy)
    grad.add_color_stop_rgba(0.0, *SHADOW_RGB, min(0.85, alpha + 0.30))
    grad.add_color_stop_rgba(0.6, *SHADOW_RGB, alpha * 0.7)
    grad.add_color_stop_rgba(1.0, *SHADOW_RGB, 0.0)
    _poly_path(ctx, near + far[::-1])
    ctx.set_source(grad)
    ctx.fill()
    # vệt tiếp xúc tối ở chân cọc
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(1.0, 0.24)
    ctx.arc(0, 0, w * 1.7, 0, TAU)
    ctx.restore()
    _c(ctx, SHADOW_RGB, min(0.9, alpha + 0.35))
    ctx.fill()


def _silhouette(L, w, broken, Ls):
    """Đường bao cọc trong hệ cục bộ (gốc ở chân, lên là -y)."""
    wt = w * 0.46
    if broken:
        top = -L
        return [(-w, 0), (-wt * 1.05, -L * 0.55), (-wt * 0.8, top * 0.9 + 4), (-wt * 0.1, top + 3),
                (wt * 0.2, top + 9), (wt * 0.6, top + 5), (wt * 0.9, top + 13), (wt * 0.9, -L * 0.52),
                (w, 0)]
    return [(-w, 0), (-wt, -Ls), (-wt * 1.15, -Ls - 2), (0, -L), (wt * 1.15, -Ls - 2), (wt, -Ls), (w, 0)]


def _stake(ctx, b, lean, L, w, wood, iron, broken=False, burn=False):
    """Cọc: thân gỗ thon, ba dải tông (sáng trái, giữa, tối phải), vân gỗ theo vị trí,
    đai sắt đậm bịt đầu, mũi sắt hai mặt; broken: đầu gãy; burn: thân cháy đen, mép cam."""
    cap = 0.0 if broken else min(26.0, L * 0.24)
    Ls = L - cap
    wt = w * 0.46
    t = _tone(b[0])
    wood = shade(wood, t)
    wood_d = shade(wood, 0.58)
    wood_m = shade(wood, 0.82)
    iron_d = shade(iron, 0.55)
    lit_w, dark_w = (wood, wood_d) if not burn else ((0.24, 0.16, 0.10), (0.10, 0.07, 0.05))
    if burn:
        wood_m = (0.18, 0.12, 0.08)
    sil = _silhouette(L, w, broken, Ls)
    ctx.save()
    _local_frame(ctx, b, lean)

    # phản chiếu mờ dưới mặt nước (lật dọc)
    ctx.save()
    ctx.scale(1.0, -0.30)
    _poly_path(ctx, sil)
    _c(ctx, (0.55, 0.72, 0.74), 0.22)
    ctx.fill()
    ctx.restore()

    if broken:
        _fill(ctx, sil, lit_w)
        _fill(ctx, [(0, 0), (0, -L), (w, -L * 0.52), (w, 0)], dark_w)
        _fill(ctx, [(-w * 0.55, -2), (-w * 0.55, -L * 0.5), (-w * 0.25, -L * 0.52), (-w * 0.25, -2)], wood_m, 0.8)
        # thớ gỗ lộ ra ở mặt gãy
        _c(ctx, (0.92, 0.80, 0.58), 0.9); ctx.set_line_width(1.4)
        ctx.move_to(-wt * 0.4, -L * 0.52); ctx.line_to(wt * 0.2, -L * 0.56); ctx.stroke()
        _stroke_pts(ctx, sil)
        ctx.restore()
        return

    shaft_l = [(-w, 0), (-wt, -Ls), (0, -Ls), (0, 0)]
    shaft_r = [(0, 0), (0, -Ls), (wt, -Ls), (w, 0)]
    _fill(ctx, shaft_l, lit_w)
    _fill(ctx, shaft_r, dark_w)
    # dải tông giữa (ánh phản xạ từ mặt nước)
    _fill(ctx, [(-w * 0.62, 0), (-wt * 0.7, -Ls), (-wt * 0.25, -Ls), (-w * 0.35, 0)], wood_m, 0.6)
    # vân gỗ dọc, mắt gỗ
    _c(ctx, wood_d, 0.9); ctx.set_line_width(1.1)
    for k, f in ((-0.55, 0.30), (0.25, 0.55), (-0.15, 0.78), (0.45, 0.20)):
        x = w * k
        ctx.move_to(x, -Ls * f); ctx.line_to(x * 0.9, -Ls * (f + 0.20)); ctx.stroke()
    _circle(ctx, -w * 0.2, -Ls * 0.45, 1.8, wood_d, outline=False)
    _circle(ctx, w * 0.3, -Ls * 0.72, 1.4, wood_d, outline=False)
    # đai sắt bịt đầu cọc (ferrule) đậm, có đinh tán
    _fill(ctx, [(-wt * 1.2, -Ls - 3), (wt * 1.2, -Ls - 3), (wt * 1.2, -Ls + 4), (-wt * 1.2, -Ls + 4)], iron_d)
    _fill(ctx, [(-wt * 1.2, -Ls - 3), (0, -Ls - 3), (0, -Ls + 4), (-wt * 1.2, -Ls + 4)], iron)
    _circle(ctx, wt * 0.6, -Ls + 0.5, 1.2, (0.25, 0.25, 0.27), outline=False)
    _c(ctx, OUTLINE); ctx.set_line_width(1.0)
    ctx.move_to(-wt * 1.2, -Ls - 3); ctx.line_to(wt * 1.2, -Ls - 3); ctx.stroke()
    # mũi sắt nhọn hai mặt
    tip = [(-wt * 1.15, -Ls - 2), (0, -L), (wt * 1.15, -Ls - 2)]
    _fill(ctx, [tip[0], tip[1], (0, -Ls - 2)], iron)
    _fill(ctx, [(0, -Ls - 2), tip[1], tip[2]], iron_d)
    _c(ctx, (1.0, 1.0, 1.0), 0.9); ctx.set_line_width(1.4)
    ctx.move_to(-wt * 0.5, -Ls - 3); ctx.line_to(-wt * 0.05, -L * 0.98 + 2); ctx.stroke()
    if burn:
        _c(ctx, (1.0, 0.55, 0.15), 0.85); ctx.set_line_width(1.6)
        ctx.move_to(-w * 0.8, -Ls * 0.25); ctx.line_to(-w * 0.5, -Ls * 0.6); ctx.stroke()
    _stroke_pts(ctx, sil, 1.8)
    ctx.restore()


def _binding(ctx, b, lean, h, w, col):
    """Dây mây quấn 3 vòng chéo (đường xoắn) quanh cọc ở độ cao h, có đầu dây thừa."""
    ctx.save()
    _local_frame(ctx, b, lean)
    k = w * 1.25
    for j in range(3):
        y0 = -h - j * 5.0
        _fill(ctx, [(-k, y0), (k, y0 + 1.8), (k, y0 + 5.0), (-k, y0 + 3.2)], col)
        _fill(ctx, [(0, y0 + 1.0), (k, y0 + 1.8), (k, y0 + 5.0), (0, y0 + 4.0)], shade(col, 0.68), 0.9)
        # đường xoắn chéo tối
        _c(ctx, shade(col, 0.5), 0.8); ctx.set_line_width(0.7)
        for s in (-0.5, 0.0, 0.5):
            xx = k * s
            ctx.move_to(xx - 1.5, y0 + 0.3); ctx.line_to(xx + 1.5, y0 + 4.6); ctx.stroke()
    _c(ctx, OUTLINE, 0.7); ctx.set_line_width(0.9)
    ctx.move_to(-k, -h); ctx.line_to(k, -h + 1.8); ctx.stroke()
    # đầu dây thừa rủ xuống
    _seg(ctx, (k * 0.4, -h + 6), (k * 0.2 - 3, -h + 18), 2.4, col, outline=False)
    ctx.restore()


def _beam(ctx, p, q, col):
    """Thanh mây nối các cọc: võng nhẹ, bóng nhạt bên dưới, vệt sáng trên."""
    mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + 3.0
    for (off, lw, rgb, a) in ((3.5, 4.4, (0.05, 0.07, 0.08), 0.35), (0, 4.2, OUTLINE, 1.0), (0, 3.2, col, 1.0),
                              (-1.0, 1.0, mix(col, (1, 1, 1), 0.35), 0.8)):
        ctx.move_to(p[0], p[1] + off)
        ctx.curve_to(p[0] + (q[0] - p[0]) * 0.33, my + off, p[0] + (q[0] - p[0]) * 0.66, my + off, q[0], q[1] + off)
        _c(ctx, rgb, a); ctx.set_line_width(lw); ctx.stroke()
    # nút thắt tại điểm nối
    _circle(ctx, p[0], p[1], 2.6, shade(col, 0.7), lw=1.0)


def _ripples(ctx, pts, ph):
    """Gợn sóng: cung ellipse mảnh, mờ, chỉ phát ra từ chân cọc."""
    for i, (x, y) in enumerate(pts):
        f = (ph + i * 0.17) % 1.0
        ctx.save()
        ctx.translate(x, y + 1.0)
        ctx.scale(1.0, 0.26)
        ctx.arc(0, 0, 10 + 22 * f, 0.15 * math.pi, 0.85 * math.pi)
        ctx.restore()
        _c(ctx, (0.80, 0.92, 0.92), 0.30 * (1 - f))
        ctx.set_line_width(1.0)
        ctx.stroke()


def _water_back(ctx):
    """Dải nước xa: chuyển mờ dần từ không khí lên mặt nước, không có mép cứng."""
    grad = cairo.LinearGradient(0, -22, 0, 0)
    grad.add_color_stop_rgba(0.0, WATER_TINT[0], WATER_TINT[1], WATER_TINT[2], 0.0)
    grad.add_color_stop_rgba(1.0, WATER_TINT[0], WATER_TINT[1], WATER_TINT[2], 0.42)
    ctx.set_source(grad)
    ctx.rectangle(-240, -22, 480, 22)
    ctx.fill()


def _water_front(ctx, ph):
    grad = cairo.LinearGradient(0, 0, 0, 52)
    grad.add_color_stop_rgba(0.0, WATER_TINT[0], WATER_TINT[1], WATER_TINT[2], 0.42)
    grad.add_color_stop_rgba(0.5, 0.10, 0.22, 0.26, 0.68)
    grad.add_color_stop_rgba(1.0, 0.05, 0.13, 0.16, 0.86)
    ctx.set_source(grad)
    ctx.rectangle(-240, 0, 480, 52)
    ctx.fill()
    # vệt nắng rơi trên mặt nước phía trái (đồng hướng nguồn sáng trên-trái)
    for i, x in enumerate((-196, -160, -124, -90, -58)):
        a = 0.30 - 0.04 * i
        _c(ctx, (0.92, 0.98, 0.95), a)
        ctx.save(); ctx.translate(x, 3 + 0.5 * math.sin(TAU * (ph + i * 0.2)))
        ctx.scale(1.0, 0.25); ctx.arc(0, 0, 10 - i, 0, TAU); ctx.restore()
        ctx.fill()
    # đường mép mặt nước: sóng nhẹ, không liền thẳng cứng
    _c(ctx, (0.80, 0.92, 0.92), 0.5)
    ctx.set_line_width(1.1)
    ctx.move_to(-240, 0)
    for x in range(-240, 241, 12):
        ctx.line_to(x, 0.7 * math.sin(TAU * (x / 120.0 + ph)))
    ctx.stroke()


def _smoke(ctx, ph):
    for i in range(4):
        f = (ph + i * 0.25) % 1.0
        x = -60 + i * 40 + 10 * math.sin(TAU * (f + i * 0.2))
        y = -150 - 90 * f
        ctx.arc(x, y, 10 + 30 * f, 0, TAU)
        _c(ctx, (0.25, 0.24, 0.23), 0.40 * (1 - f))
        ctx.fill()


def _embers(ctx, tops, ph):
    for i, (x, y) in enumerate(tops):
        flick = 0.5 + 0.5 * math.sin(TAU * ph * 3 + i * 1.7)
        ctx.arc(x, y, 9 + 4 * flick, 0, TAU)
        _c(ctx, (1.0, 0.55, 0.15), 0.18)
        ctx.fill()
        ctx.arc(x, y, 2.5 + 1.5 * flick, 0, TAU)
        _c(ctx, (1.0, 0.75, 0.30), 0.9)
        ctx.fill()


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ cụm cọc gỗ bịt sắt. Gốc = mặt nước tại chân cọc.
    state: normal | burning (cọc cháy xém, khói, tàn lửa) | broken (vài cọc gãy, một mảnh trôi)."""
    ph = ph % 1.0
    burning = state == "burning"
    broken = state == "broken"
    rattan = RATTAN if not burning else (0.22, 0.15, 0.09)
    if burning:
        wood, iron = (0.17, 0.12, 0.09), (0.32, 0.30, 0.30)
    else:
        wood, iron = WOOD_LIT, IRON_LIT
    back_w = mix(wood, HAZE, 0.40)
    back_i = mix(iron, HAZE, 0.40)

    ctx.save()
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)

    # 1) nước xa + bóng đổ (xa nhạt, gần đậm, hướng phải-dưới)
    _water_back(ctx)
    for (x, y, lean, L, w) in BACK_ROW:
        _shadow(ctx, (x, y), L * 0.8, w, 0.22)
    for (x, y, lean, L, w) in FRONT_ROW:
        _shadow(ctx, (x, y), L, w, 0.50)

    # 2) hàng xa (nhạt do sương mù)
    for (x, y, lean, L, w) in BACK_ROW:
        _stake(ctx, (x, y), lean, L * 0.92, w * 0.92, back_w, back_i, burn=burning)

    # 3) hàng gần; cọc gãy ở trạng thái broken
    front_tops = []
    for i, (x, y, lean, L, w) in enumerate(FRONT_ROW):
        brk = broken and i in BROKEN_IDX
        Lr = L * 0.6 if brk else L
        _stake(ctx, (x, y), lean, Lr, w, wood, iron, broken=brk, burn=burning)
        front_tops.append((x + Lr * math.sin(math.radians(lean)), y - Lr * math.cos(math.radians(lean))))

    # 4) dây mây quấn và thanh mây nối các cọc
    bind_pts = []
    for i, (x, y, lean, L, w) in enumerate(FRONT_ROW):
        h = 44 if not (broken and i in BROKEN_IDX) else 34
        d = (math.sin(math.radians(lean)), -math.cos(math.radians(lean)))
        bind_pts.append((x + d[0] * h, y + d[1] * h))
        _binding(ctx, (x, y), lean, h, w, rattan)
    for i in range(len(bind_pts) - 1):
        _beam(ctx, bind_pts[i], bind_pts[i + 1], rattan)

    # 5) mảnh cọc gãy trôi trên mặt nước + bóng của nó
    if broken:
        _shadow(ctx, (-6, 6), 34, 7.0, 0.40)
        _stake(ctx, (-6, 6), 82, 34, 7.0, wood, iron, broken=True)

    # 6) nước phủ phần chìm, vệt nắng, gợn sóng
    _water_front(ctx, ph)
    pts = [(x, y) for (x, y, *_r) in FRONT_ROW] + [(x, y) for (x, y, *_r) in BACK_ROW]
    _ripples(ctx, pts, ph)

    # 7) hiệu ứng cháy
    if burning:
        _embers(ctx, front_tops, ph)
        _smoke(ctx, ph)

    ctx.restore()
