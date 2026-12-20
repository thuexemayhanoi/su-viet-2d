# -*- coding: utf-8 -*-
"""DC04 (mã tạm) - Tay nải / khăn vải (bọc đồ của dân, vạt vải ướt).

Đạo cụ thường ngày, chưa có mã trong Excel: chủ dự án cấp mã chính thức rồi đổi tên file.
Vải nhuộm chàm (mặc định) hoặc màu áo của kit; dạng ước lệ, không hoa văn cụ thể.
Cắt giấy 2D bằng cairo, vẽ hoàn toàn bằng code. Đơn vị: 100 = 1,8 m. Nguồn sáng trên-trái.
form="tay_nai": bọc vải buộc túm, gốc = nút buộc chỗ tay xách, bọc treo phía dưới (~30 cm).
form="khan": khăn gấp đặt trên mặt bàn/đất, gốc = tâm đáy chạm mặt (~25 cm), một mép buông.
state: normal | broken (vải rách sổ một góc) | burning (bỏ qua, vẽ như normal).
anim: idle, walk/run (đung đưa), attack (đặt xuống). Tham số thêm: uot=True (vải ướt, sẫm, có giọt),
color="#RRGGBB" để đổi màu vải; mặc định chàm.
"""
import math
import cairo

META = {"id": "DC04", "ten": "Tay nải / khăn vải (mã tạm)", "length_m": 0.32, "kind": "prop", "provisional": True}

TAU = math.tau
OUTLINE = (0.10, 0.07, 0.05)
INDIGO = (0.20, 0.27, 0.42)
LW = 0.45


def _hex(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def _sh(c, k):
    return tuple(max(0.0, min(1.0, v * k)) for v in c)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _stroke(ctx, lw=LW):
    ctx.set_line_width(lw)
    _c(ctx, OUTLINE)
    ctx.stroke()


def _light(ctx, x0, x1, y0, y1):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    g.add_color_stop_rgba(0, 1, 0.97, 0.88, 0.22)
    g.add_color_stop_rgba(0.5, 1, 1, 1, 0.0)
    g.add_color_stop_rgba(1, 0.05, 0.04, 0.08, 0.45)
    ctx.set_source(g)
    ctx.fill()


def _tay_nai(ctx, col, anim, ph, state, uot):
    sway = 0.0
    if anim in ("walk", "run"):
        sway = (6.0 if anim == "walk" else 10.0) * math.sin(TAU * ph)
    ctx.save()
    ctx.rotate(math.radians(sway))
    # hai tai nút buộc
    for d in (-1, 1):
        ctx.move_to(0, 0.5)
        ctx.curve_to(d * 2.5, -3.0, d * 5.5, -2.5, d * 5.0, 0.5)
        ctx.curve_to(d * 4.0, 1.5, d * 2.0, 1.5, 0, 1.5)
        ctx.close_path()
        _c(ctx, _sh(col, 0.85 if d > 0 else 1.0))
        ctx.fill_preserve()
        _stroke(ctx)
    # bọc chính
    body = lambda: (ctx.move_to(-2.2, 1.8), ctx.curve_to(-9.5, 3.0, -10.5, 14.0, -6.0, 16.5),
                    ctx.curve_to(-2.0, 18.0, 4.0, 18.0, 7.0, 15.8), ctx.curve_to(10.5, 12.5, 9.0, 3.0, 2.2, 1.8),
                    ctx.close_path())
    body()
    _c(ctx, col)
    ctx.fill_preserve()
    _stroke(ctx)
    body()
    _light(ctx, -9, 9, 2, 16)
    # nếp vải tỏa từ nút
    for x1, y1 in ((-6.5, 12.0), (-2.0, 14.5), (3.5, 13.5), (6.5, 9.5)):
        ctx.move_to(0, 2.2)
        ctx.curve_to(x1 * 0.3, 6.0, x1 * 0.8, y1 - 3.0, x1, y1)
        ctx.set_line_width(0.35)
        _c(ctx, _sh(col, 0.6), 0.8)
        ctx.stroke()
    # nút thắt
    ctx.arc(0, 1.4, 1.6, 0, TAU)
    _c(ctx, _sh(col, 0.75))
    ctx.fill_preserve()
    _stroke(ctx, 0.35)
    if state == "broken":
        ctx.move_to(4.5, 15.0)
        ctx.line_to(6.8, 19.0)
        ctx.line_to(7.6, 16.0)
        ctx.line_to(8.4, 18.6)
        ctx.line_to(8.0, 14.0)
        ctx.close_path()
        _c(ctx, _sh(col, 0.7))
        ctx.fill_preserve()
        _stroke(ctx, 0.3)
    ctx.restore()
    return (0.5, 17.5)


def _khan(ctx, col, anim, ph, state, uot):
    ctx.save()
    if anim == "attack":
        ctx.translate(0, -1.2 * max(0.0, math.sin(math.pi * min(1.0, ph * 2.0))))
    # bóng
    ctx.save()
    ctx.translate(1.5, 0.3)
    ctx.scale(10.5, 1.2)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.25)
    ctx.fill()
    # ba lớp gấp nhìn nghiêng 3/4
    for i, (y0, k) in enumerate(((0.0, 0.8), (-1.6, 0.9), (-3.2, 1.0))):
        ctx.move_to(-9.0, y0)
        ctx.line_to(8.5, y0)
        ctx.line_to(9.5, y0 - 1.8)
        ctx.line_to(-8.0, y0 - 1.8)
        ctx.close_path()
        _c(ctx, _sh(col, k))
        ctx.fill_preserve()
        _stroke(ctx, 0.35)
    # mặt trên + viền sọc dệt
    top = [(-8.0, -5.0), (9.5, -5.0), (7.0, -8.0), (-10.0, -8.0)]
    ctx.move_to(*top[0])
    for p in top[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _c(ctx, _sh(col, 1.08))
    ctx.fill_preserve()
    _stroke(ctx)
    ctx.move_to(*top[0])
    for p in top[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _light(ctx, -10, 9, -8, -5)
    for dy in (0.7, 1.3):
        ctx.move_to(-8.0 - dy * 0.6, -5.0 - dy)
        ctx.line_to(9.5 - dy * 0.8, -5.0 - dy)
        ctx.set_line_width(0.25)
        _c(ctx, (0.85, 0.78, 0.62), 0.7)
        ctx.stroke()
    # một mép buông xuống phía phải
    flut = 0.6 * math.sin(TAU * ph) if anim == "idle" else 0.0
    edge = [(8.5, -1.0), (11.5 + flut, 1.0), (12.5 + flut, -0.2), (9.5, -3.0)]
    if state == "broken":
        edge = [(8.5, -1.0), (11.0, 1.6), (11.6, 0.2), (12.6, 1.0), (9.5, -3.0)]
    ctx.move_to(*edge[0])
    for p in edge[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _c(ctx, _sh(col, 0.75))
    ctx.fill_preserve()
    _stroke(ctx, 0.35)
    ctx.restore()
    return (12.0, 1.0)


def draw(ctx, kit=None, anim="idle", ph=0.0, state="normal", form="tay_nai", uot=False, color=None):
    ph = ph % 1.0
    col = _hex(color) if color else INDIGO
    if uot:
        col = _sh(col, 0.72)
    ctx.save()
    drip_at = (_khan if form == "khan" else _tay_nai)(ctx, col, anim, ph, state, uot)
    if uot:
        for k in range(2):
            u = (ph + k * 0.5) % 1.0
            ctx.save()
            ctx.translate(drip_at[0] + 0.3 * k, drip_at[1] + 1.0 + 14.0 * u * u)
            ctx.scale(0.55, 0.85)
            ctx.arc(0, 0, 1, 0, TAU)
            ctx.restore()
            ctx.set_source_rgba(0.70, 0.86, 0.92, 0.85 * (1 - 0.5 * u))
            ctx.fill()
    ctx.restore()
