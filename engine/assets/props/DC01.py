# -*- coding: utf-8 -*-
"""DC01 (mã tạm) - Bát nước gốm (motif bát nước P11–P13).

Đạo cụ thường ngày, chưa có mã trong Excel: chủ dự án cấp mã chính thức rồi đổi tên file.
Bát gốm men nâu xanh ước lệ kiểu đồ gốm dân dụng thế kỷ 10, không phục dựng một hiện vật cụ thể.
Cắt giấy 2D bằng cairo, vẽ hoàn toàn bằng code (không dùng ảnh). Gốc tọa độ = tâm đáy chân bát
chạm mặt đất/bàn. Đơn vị: 100 = 1,8 m (bát rộng ~14 cm ≈ 8 đơn vị). Nguồn sáng trên-trái.
state: normal | broken (mẻ miệng, nước cạn) | burning (không dùng; vẽ như normal, không lửa trên nước).
anim: idle (mặt nước tĩnh), walk/run (nước sóng sánh khi bưng), attack (đặt xuống: gợn tròn).
"""
import math
import cairo

META = {"id": "DC01", "ten": "Bát nước gốm (mã tạm)", "length_m": 0.14, "kind": "prop", "provisional": True}

TAU = math.tau
OUTLINE = (0.10, 0.07, 0.05)
GLAZE = (0.46, 0.50, 0.36)        # men nâu xanh
GLAZE_DARK = (0.27, 0.30, 0.22)
GLAZE_LIGHT = (0.70, 0.74, 0.58)
CLAY = (0.66, 0.52, 0.38)         # đất nung lộ ở chân đế
WATER = (0.42, 0.62, 0.66)
WATER_DEEP = (0.22, 0.40, 0.46)
LW = 0.26


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 1e-3), max(ry, 1e-3))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()


def _fill_stroke(ctx, rgb, a=1.0, lw=LW):
    _c(ctx, rgb, a)
    ctx.fill_preserve()
    ctx.set_line_width(lw)
    _c(ctx, OUTLINE)
    ctx.stroke()


def draw(ctx, kit=None, anim="idle", ph=0.0, state="normal"):
    ph = ph % 1.0
    ctx.save()
    # bóng đổ trên mặt bàn (nắng trên-trái -> bóng lệch phải)
    _ell(ctx, 1.2, 0.15, 5.2, 0.9)
    ctx.set_source_rgba(0, 0, 0, 0.25)
    ctx.fill()
    # chân đế đất nung
    ctx.move_to(-1.9, 0.0)
    ctx.line_to(1.9, 0.0)
    ctx.line_to(1.6, -0.9)
    ctx.line_to(-1.6, -0.9)
    ctx.close_path()
    _fill_stroke(ctx, CLAY)
    # thân bát: miệng rộng y=-4.6, đáy hẹp y=-0.9
    rim_y, rx, ry = -4.6, 4.0, 0.95
    ctx.move_to(-rx, rim_y)
    ctx.curve_to(-rx + 0.2, -2.2, -2.6, -0.9, -1.6, -0.9)
    ctx.line_to(1.6, -0.9)
    ctx.curve_to(2.6, -0.9, rx - 0.2, -2.2, rx, rim_y)
    ctx.close_path()
    _fill_stroke(ctx, GLAZE)
    # mảng tối bên phải + vệt sáng men bên trái
    ctx.save()
    ctx.move_to(-rx, rim_y)
    ctx.curve_to(-rx + 0.2, -2.2, -2.6, -0.9, -1.6, -0.9)
    ctx.line_to(1.6, -0.9)
    ctx.curve_to(2.6, -0.9, rx - 0.2, -2.2, rx, rim_y)
    ctx.close_path()
    ctx.clip()
    g = cairo.LinearGradient(-1.0, 0, 4.0, 0)
    g.add_color_stop_rgba(0, *GLAZE_DARK, 0.0)
    g.add_color_stop_rgba(0.55, *GLAZE_DARK, 0.45)
    g.add_color_stop_rgba(1, *GLAZE_DARK, 0.75)
    ctx.rectangle(-1.0, -5.0, 5.2, 4.4)
    ctx.set_source(g)
    ctx.fill()
    ctx.move_to(-3.2, -4.0)
    ctx.curve_to(-3.0, -2.6, -2.4, -1.6, -1.6, -1.3)
    ctx.set_line_width(0.45)
    _c(ctx, GLAZE_LIGHT, 0.8)
    ctx.stroke()
    # men chảy dừng trước chân đế (đặc trưng gốm men dân dụng)
    ctx.move_to(-3.0, -1.8)
    for i in range(7):
        x = -3.0 + i * 1.0
        ctx.line_to(x + 0.5, -1.5 + 0.25 * math.sin(i * 1.7))
    ctx.set_line_width(0.22)
    _c(ctx, GLAZE_DARK, 0.7)
    ctx.stroke()
    ctx.restore()
    # miệng bát (vành trong)
    _ell(ctx, 0, rim_y, rx, ry)
    _fill_stroke(ctx, GLAZE_DARK)
    # nước trong bát
    level = 0.0 if state != "broken" else 0.55          # broken: nước cạn hơn
    wrx, wry = rx * (0.86 - 0.18 * level), ry * (0.72 - 0.15 * level)
    wy = rim_y + 0.35 + 0.8 * level
    tilt = 0.0
    if anim in ("walk", "run"):
        tilt = (0.5 if anim == "walk" else 0.9) * math.sin(TAU * ph)
    ctx.save()
    _ell(ctx, 0, rim_y, rx - 0.25, ry - 0.12)
    ctx.clip()
    ctx.save()
    ctx.translate(0, wy)
    ctx.rotate(0.10 * tilt)
    _ell(ctx, 0, 0, wrx, wry)
    _c(ctx, WATER)
    ctx.fill()
    _ell(ctx, 0.7, 0.15, wrx * 0.55, wry * 0.5)
    _c(ctx, WATER_DEEP, 0.55)
    ctx.fill()
    # phản chiếu trời trên mặt nước (trên-trái)
    _ell(ctx, -1.2 + 0.3 * tilt, -0.15, wrx * 0.32, wry * 0.22)
    ctx.set_source_rgba(1, 1, 1, 0.55)
    ctx.fill()
    if anim == "attack":                                  # gợn tròn khi vừa đặt xuống
        for k in range(2):
            r = ((ph + k * 0.5) % 1.0)
            _ell(ctx, 0.3, 0.05, wrx * (0.2 + 0.75 * r), wry * (0.2 + 0.75 * r))
            ctx.set_source_rgba(1, 1, 1, 0.45 * (1 - r))
            ctx.set_line_width(0.18)
            ctx.stroke()
    elif anim == "idle":                                  # gợn rất nhẹ theo thời gian
        r = ph
        _ell(ctx, 0.0, 0.0, wrx * (0.3 + 0.5 * r), wry * (0.3 + 0.5 * r))
        ctx.set_source_rgba(1, 1, 1, 0.18 * (1 - r))
        ctx.set_line_width(0.14)
        ctx.stroke()
    ctx.restore()
    ctx.restore()
    # viền miệng sáng phía nắng
    ctx.save()
    ctx.translate(0, rim_y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, math.pi * 0.95, math.pi * 1.55)
    ctx.restore()
    ctx.set_line_width(0.35)
    _c(ctx, GLAZE_LIGHT)
    ctx.stroke()
    if state == "broken":                                 # vết mẻ miệng bên phải
        ctx.move_to(2.4, rim_y - 0.75)
        ctx.line_to(3.1, rim_y + 0.05)
        ctx.line_to(2.7, rim_y + 0.9)
        ctx.line_to(3.5, rim_y + 0.6)
        ctx.line_to(3.9, rim_y - 0.2)
        ctx.close_path()
        _fill_stroke(ctx, CLAY, lw=0.22)
        ctx.move_to(2.9, rim_y + 0.7)
        ctx.line_to(2.4, -2.4)
        ctx.set_line_width(0.16)
        _c(ctx, OUTLINE, 0.8)
        ctx.stroke()
    ctx.restore()
