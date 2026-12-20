# -*- coding: utf-8 -*-
"""DC03 (mã tạm) - Mái chèo gỗ của thuyền dân (P13-S06 "giọt nước trên mái chèo dân").

Đạo cụ thường ngày, chưa có mã trong Excel: chủ dự án cấp mã chính thức rồi đổi tên file.
Mái chèo gỗ một mảnh, cán tròn, bản chèo dài; dạng ước lệ của thuyền dân vùng sông nước,
không phục dựng hiện vật cụ thể. Cắt giấy 2D bằng cairo, vẽ hoàn toàn bằng code.
Gốc tọa độ = chỗ tay trên nắm (chuôi). Cán chạy sang phải, bản chèo ở đầu phải.
Đơn vị: 100 = 1,8 m (chèo dài ~2 m ≈ 111 đơn vị). Nguồn sáng trên-trái.
state: normal | broken (gãy giữa cán) | burning (bỏ qua, vẽ như normal).
anim: idle (tĩnh, nước nhỏ giọt từ bản chèo), walk/run (nhịp chèo: cán quay quanh tay),
attack (đẩy mạnh một nhịp). Tham số thêm: wet=True vẽ vệt ướt và giọt nước.
"""
import math
import cairo

META = {"id": "DC03", "ten": "Mái chèo gỗ thuyền dân (mã tạm)", "length_m": 2.0, "kind": "prop", "provisional": True}

TAU = math.tau
OUTLINE = (0.10, 0.07, 0.05)
WOOD = (0.55, 0.38, 0.22)
WOOD_D = (0.36, 0.24, 0.13)
WOOD_L = (0.74, 0.56, 0.36)
WET = (0.30, 0.22, 0.15)
DROP = (0.70, 0.86, 0.92)
LW = 0.7


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _shape(ctx, pts, fill, lw=LW):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _c(ctx, fill)
    ctx.fill_preserve()
    ctx.set_line_width(lw)
    _c(ctx, OUTLINE)
    ctx.stroke()


def draw(ctx, kit=None, anim="idle", ph=0.0, state="normal", wet=True):
    ph = ph % 1.0
    ang = 28.0                                     # cán chúi xuống nước như đang cầm chèo
    if anim in ("walk", "run"):
        ang += (16.0 if anim == "walk" else 22.0) * math.sin(TAU * ph)
    elif anim == "attack":
        ang += 26.0 * math.sin(math.pi * ph)
    ctx.save()
    ctx.rotate(math.radians(ang))
    L = 111.0
    broken = state == "broken"
    shaft_end = 62.0
    # chuôi chữ T ngắn sau tay
    _shape(ctx, [(-9, -2.6), (-5, -2.6), (-5, 2.6), (-9, 2.6)], WOOD_D)
    # cán tròn
    if broken:
        _shape(ctx, [(-5, -1.6), (40, -1.6), (43, -0.4), (41, 0.6), (44, 1.6), (-5, 1.6)], WOOD)
    else:
        _shape(ctx, [(-5, -1.6), (shaft_end, -1.9), (shaft_end, 1.9), (-5, 1.6)], WOOD)
        ctx.move_to(-4, -0.9)
        ctx.line_to(shaft_end - 2, -1.1)
        ctx.set_line_width(0.6)
        _c(ctx, WOOD_L, 0.9)
        ctx.stroke()
    # bản chèo (ở phần gãy thì rơi lệch dưới nước)
    ctx.save()
    if broken:
        ctx.translate(52, 10)
        ctx.rotate(math.radians(24))
        ctx.translate(-shaft_end + 6, 0)
    blade = [(shaft_end - 4, -2.0), (shaft_end + 8, -4.8), (L - 3, -5.6), (L, -3.0), (L, 3.0), (L - 3, 5.6),
             (shaft_end + 8, 4.8), (shaft_end - 4, 2.0)]
    if broken:
        _shape(ctx, [(shaft_end - 14, -1.7), (shaft_end - 4, -2.0), (shaft_end - 4, 2.0), (shaft_end - 14, 1.6),
                     (shaft_end - 12, 0.2)], WOOD)
    _shape(ctx, blade, WOOD)
    g = cairo.LinearGradient(0, -5.6, 0, 5.6)
    g.add_color_stop_rgba(0, 1, 0.95, 0.8, 0.25)
    g.add_color_stop_rgba(0.45, 1, 1, 1, 0.0)
    g.add_color_stop_rgba(1, 0.1, 0.06, 0.03, 0.40)
    ctx.move_to(*blade[0])
    for p in blade[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source(g)
    ctx.fill()
    # gân giữa bản chèo
    ctx.move_to(shaft_end, 0)
    ctx.line_to(L - 4, 0)
    ctx.set_line_width(0.8)
    _c(ctx, WOOD_D, 0.8)
    ctx.stroke()
    if wet:
        # vệt ướt sẫm ở nửa ngoài bản chèo
        ctx.save()
        ctx.move_to(*blade[0])
        for p in blade[1:]:
            ctx.line_to(*p)
        ctx.close_path()
        ctx.clip()
        ctx.rectangle(shaft_end + 22, -7, 40, 14)
        _c(ctx, WET, 0.45)
        ctx.fill()
        ctx.restore()
    ctx.restore()
    ctx.restore()
    if wet and not broken:
        # giọt nước rơi thẳng đứng từ mép bản chèo (tính trong hệ chưa xoay)
        a = math.radians(ang)
        tip = (L * math.cos(a) - 3.0 * math.sin(a), L * math.sin(a) + 3.0 * math.cos(a))
        for k in range(3):
            u = (ph + k / 3.0) % 1.0
            y = tip[1] + 1.5 + 26.0 * u * u
            r = 0.9 * (1 - 0.3 * u)
            ctx.save()
            ctx.translate(tip[0] - 0.5 * k, y)
            ctx.scale(r, r * 1.5)
            ctx.arc(0, 0, 1, 0, TAU)
            ctx.restore()
            _c(ctx, DROP, 0.85 * (1 - u * 0.6))
            ctx.fill()
        # giọt đang đọng ở mép
        ctx.save()
        ctx.translate(tip[0], tip[1] + 1.0 + 0.6 * math.sin(TAU * ph))
        ctx.scale(1.0, 1.4)
        ctx.arc(0, 0, 1, 0, TAU)
        ctx.restore()
        _c(ctx, DROP, 0.9)
        ctx.fill()
