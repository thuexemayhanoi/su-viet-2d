# -*- coding: utf-8 -*-
"""DC07 (mã tạm) - Đèn dầu đĩa gốm có chân (P13-S09 "đèn trong phòng nhẹ").

Đèn đĩa gốm đốt dầu thực vật, bấc sợi; dạng ước lệ của đồ gốm dân dụng, không phục dựng hiện vật cụ thể.
Chưa có mã trong Excel: chủ dự án cấp mã chính thức rồi đổi tên file. Vẽ hoàn toàn bằng code (cairo).
Gốc tọa độ = tâm đáy chân đèn chạm mặt bàn. Đơn vị: 100 = 1,8 m (đèn cao ~13 cm ≈ 7 đơn vị).
Ngọn lửa là nguồn sáng: quầng sáng ấm (tắt bằng glow=False khi engine tự chiếu sáng).
state: normal (đang cháy) | broken (đã tắt, khói mảnh) | burning (lửa to hơn, chập chờn).
anim: idle/walk/run/attack chỉ đổi nhịp lửa lay (walk/run nghiêng ngọn lửa ra sau).
"""
import math
import cairo

META = {"id": "DC07", "ten": "Đèn dầu đĩa gốm (mã tạm)", "length_m": 0.13, "kind": "prop", "provisional": True}

TAU = math.tau
OUTLINE = (0.10, 0.07, 0.05)
CLAY = (0.62, 0.44, 0.30)
CLAY_D = (0.40, 0.27, 0.18)
GLAZE = (0.52, 0.46, 0.30)
OIL = (0.45, 0.33, 0.10)
LW = 0.25


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _fs(ctx, col, lw=LW):
    _c(ctx, col)
    ctx.fill_preserve()
    ctx.set_line_width(lw)
    _c(ctx, OUTLINE)
    ctx.stroke()


def _ell(ctx, x, y, rx, ry):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()


def draw(ctx, kit=None, anim="idle", ph=0.0, state="normal", glow=True):
    ph = ph % 1.0
    lit = state != "broken"
    big = 1.35 if state == "burning" else 1.0
    ctx.save()
    fx, fy = 2.6, -7.4                                   # chân ngọn lửa trên mép đĩa
    if lit and glow:
        rg = cairo.RadialGradient(fx, fy - 1.5, 0.5, fx, fy - 1.5, 26.0 * big)
        rg.add_color_stop_rgba(0, 1.0, 0.82, 0.45, 0.45)
        rg.add_color_stop_rgba(0.35, 1.0, 0.70, 0.30, 0.16)
        rg.add_color_stop_rgba(1, 1.0, 0.60, 0.20, 0.0)
        ctx.arc(fx, fy - 1.5, 26.0 * big, 0, TAU)
        ctx.set_source(rg)
        ctx.fill()
    # bóng đổ: nguồn sáng là chính ngọn lửa -> bóng mềm ngắn hai bên; nếu tắt thì bóng lệch phải
    _ell(ctx, 0.6 if lit else 1.4, 0.2, 4.4, 0.7)
    ctx.set_source_rgba(0, 0, 0, 0.22)
    ctx.fill()
    # đế
    _ell(ctx, 0, -0.3, 3.2, 0.7)
    _fs(ctx, CLAY_D)
    ctx.move_to(-3.2, -0.3)
    ctx.line_to(-2.4, -1.4)
    ctx.line_to(2.4, -1.4)
    ctx.line_to(3.2, -0.3)
    ctx.close_path()
    _fs(ctx, CLAY)
    # thân chân đèn
    ctx.move_to(-0.9, -1.4)
    ctx.curve_to(-1.4, -3.0, -0.6, -4.6, -0.8, -5.8)
    ctx.line_to(0.8, -5.8)
    ctx.curve_to(0.6, -4.6, 1.4, -3.0, 0.9, -1.4)
    ctx.close_path()
    _fs(ctx, CLAY)
    ctx.move_to(0.3, -1.6)
    ctx.curve_to(0.9, -3.0, 0.3, -4.6, 0.5, -5.6)
    ctx.set_line_width(0.3)
    _c(ctx, CLAY_D, 0.7)
    ctx.stroke()
    # đĩa dầu men
    ctx.move_to(-3.6, -6.6)
    ctx.curve_to(-3.2, -5.4, 3.2, -5.4, 3.6, -6.6)
    ctx.close_path()
    _fs(ctx, GLAZE)
    _ell(ctx, 0, -6.6, 3.6, 0.75)
    _fs(ctx, CLAY_D)
    _ell(ctx, 0, -6.55, 3.1, 0.52)
    _c(ctx, OIL)
    ctx.fill()
    # bấc gác lên mép phải
    ctx.move_to(0.4, -6.5)
    ctx.line_to(fx, fy + 0.3)
    ctx.set_line_width(0.35)
    _c(ctx, (0.25, 0.20, 0.14))
    ctx.stroke()
    if lit:
        fl = 1.0 + 0.12 * math.sin(TAU * ph * 2.0) + 0.06 * math.sin(TAU * ph * 5.0 + 1.3)
        lean = 0.5 * math.sin(TAU * ph * 3.0)
        if anim in ("walk", "run"):
            lean -= 1.2 if anim == "walk" else 2.0
        h = 3.6 * fl * big
        for k, (w, col, a) in enumerate(((1.05, (1.0, 0.55, 0.12), 0.85), (0.7, (1.0, 0.80, 0.30), 0.95),
                                          (0.35, (1.0, 0.97, 0.80), 1.0))):
            hh = h * (1.0 - 0.22 * k)
            ctx.move_to(fx - w * big, fy)
            ctx.curve_to(fx - w * big, fy - hh * 0.45, fx + lean * 0.6, fy - hh * 0.75, fx + lean, fy - hh)
            ctx.curve_to(fx + lean * 0.5 + w * 0.4, fy - hh * 0.6, fx + w * big, fy - hh * 0.35, fx + w * big, fy)
            ctx.close_path()
            _c(ctx, col, a)
            ctx.fill()
    else:
        for k in range(3):
            u = (ph + k / 3.0) % 1.0
            ctx.move_to(fx, fy)
            ctx.curve_to(fx + 1.2 * math.sin(u * 6), fy - 4 - 6 * u, fx - 1.0, fy - 6 - 8 * u, fx + 0.6, fy - 9 - 10 * u)
            ctx.set_line_width(0.3)
            ctx.set_source_rgba(0.75, 0.75, 0.78, 0.35 * (1 - u))
            ctx.stroke()
    ctx.restore()
