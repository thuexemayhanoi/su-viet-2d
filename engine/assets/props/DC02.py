# -*- coding: utf-8 -*-
"""DC02 (mã tạm) - Giỏ tre đan có hai quai (giỏ của ông lão NV057, motif "nối quai giỏ").

Đạo cụ thường ngày, chưa có mã trong Excel: chủ dự án cấp mã chính thức rồi đổi tên file.
Giỏ tre đan lóng mốt, vành tre cật, hai quai dây xoắn; dạng ước lệ, không phục dựng hiện vật.
Cắt giấy 2D bằng cairo, vẽ hoàn toàn bằng code. Gốc tọa độ = tâm đáy giỏ chạm đất.
Đơn vị: 100 = 1,8 m (giỏ cao ~40 cm ≈ 22 đơn vị). Nguồn sáng trên-trái, bóng lệch phải.
state: normal | broken (quai phải đứt, hai đầu thõng) | burning (bỏ qua, vẽ như normal).
anim: idle, walk/run (đung đưa nhẹ khi xách/gánh), attack (đặt xuống: nảy nhẹ).
Tham số thêm: quai_moi=True -> quai phải là quai mới nối, màu tre tươi, có nút buộc.
"""
import math
import cairo

META = {"id": "DC02", "ten": "Giỏ tre đan hai quai (mã tạm)", "length_m": 0.45, "kind": "prop", "provisional": True}

TAU = math.tau
OUTLINE = (0.10, 0.07, 0.05)
BAMBOO = (0.72, 0.58, 0.34)        # tre già đã ngả màu
BAMBOO_D = (0.48, 0.36, 0.20)
BAMBOO_L = (0.88, 0.78, 0.52)
FRESH = (0.70, 0.74, 0.40)         # tre mới, còn xanh vàng
CORD = (0.52, 0.40, 0.26)
LW = 0.55


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _body_path(ctx, top_w, bot_w, h):
    ctx.move_to(-bot_w / 2, 0)
    ctx.curve_to(-bot_w / 2 - 1.6, -h * 0.35, -top_w / 2 - 0.6, -h * 0.75, -top_w / 2, -h)
    ctx.line_to(top_w / 2, -h)
    ctx.curve_to(top_w / 2 + 0.6, -h * 0.75, bot_w / 2 + 1.6, -h * 0.35, bot_w / 2, 0)
    ctx.close_path()


def _cord(ctx, pts, col, w):
    """Dây xoắn: nét chính + các vạch xoắn chéo."""
    ctx.move_to(*pts[0])
    ctx.curve_to(*pts[1], *pts[2], *pts[3])
    ctx.set_line_cap(1)
    ctx.set_line_width(w + 0.6)
    _c(ctx, OUTLINE)
    ctx.stroke_preserve()
    ctx.set_line_width(w)
    _c(ctx, col)
    ctx.stroke()
    for i in range(1, 12):
        u = i / 12
        a = [(1 - u) ** 3 * pts[0][k] + 3 * (1 - u) ** 2 * u * pts[1][k] + 3 * (1 - u) * u * u * pts[2][k] + u ** 3 * pts[3][k]
             for k in (0, 1)]
        ctx.move_to(a[0] - w * 0.35, a[1] - w * 0.35)
        ctx.line_to(a[0] + w * 0.35, a[1] + w * 0.35)
    ctx.set_line_width(0.22)
    _c(ctx, OUTLINE, 0.55)
    ctx.stroke()


def draw(ctx, kit=None, anim="idle", ph=0.0, state="normal", quai_moi=False):
    ph = ph % 1.0
    top_w, bot_w, h = 20.0, 15.0, 22.0
    ctx.save()
    # bóng dưới đáy
    ctx.save()
    ctx.translate(2.5, 0.4)
    ctx.scale(12.0, 1.8)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.28)
    ctx.fill()
    if anim in ("walk", "run"):
        ctx.rotate(math.radians((3.0 if anim == "walk" else 5.0) * math.sin(TAU * ph)))
    elif anim == "attack":
        ctx.translate(0, -1.5 * max(0.0, math.sin(math.pi * min(1.0, ph * 2.0))))
    # quai trái (sau thân một phần)
    lq = [(-top_w / 2 + 1.5, -h + 0.5), (-top_w / 2 - 2.0, -h - 13), (-3.5, -h - 15), (-2.6, -h + 1.0)]
    _cord(ctx, lq, CORD, 1.1)
    # thân giỏ
    _body_path(ctx, top_w, bot_w, h)
    _c(ctx, BAMBOO)
    ctx.fill_preserve()
    ctx.save()
    ctx.clip()
    # nan đan chéo: hai lớp sọc, xen sáng tối
    for d, col in ((1, BAMBOO_L), (-1, BAMBOO_D)):
        for i in range(-14, 15):
            x = i * 2.2
            ctx.move_to(x - d * 14, 2)
            ctx.line_to(x + d * 14, -h - 2)
            ctx.set_line_width(0.9)
            _c(ctx, col, 0.75 if d > 0 else 0.55)
            ctx.stroke()
    # nan ngang (lóng)
    for j in range(1, 8):
        y = -j * h / 8
        ctx.move_to(-top_w, y)
        ctx.line_to(top_w, y)
        ctx.set_line_width(0.35)
        _c(ctx, BAMBOO_D, 0.6)
        ctx.stroke()
    # khối sáng tối theo nguồn sáng trên-trái
    g = cairo.LinearGradient(-top_w / 2, 0, top_w / 2, 0)
    g.add_color_stop_rgba(0, 1, 0.97, 0.85, 0.22)
    g.add_color_stop_rgba(0.45, 1, 1, 1, 0.0)
    g.add_color_stop_rgba(1, 0.12, 0.08, 0.04, 0.45)
    ctx.rectangle(-top_w, -h - 2, top_w * 2, h + 4)
    ctx.set_source(g)
    ctx.fill()
    ctx.restore()
    _body_path(ctx, top_w, bot_w, h)
    ctx.set_line_width(LW)
    _c(ctx, OUTLINE)
    ctx.stroke()
    # đáy viền tre
    ctx.move_to(-bot_w / 2, 0)
    ctx.line_to(bot_w / 2, 0)
    ctx.set_line_width(1.3)
    _c(ctx, BAMBOO_D)
    ctx.stroke()
    # vành miệng: tre cật quấn
    ctx.save()
    ctx.translate(0, -h)
    ctx.scale(top_w / 2 + 0.4, 1.7)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, BAMBOO_D)
    ctx.fill_preserve()
    ctx.set_line_width(LW)
    _c(ctx, OUTLINE)
    ctx.stroke()
    ctx.save()
    ctx.translate(0, -h - 0.2)
    ctx.scale(top_w / 2 - 0.8, 1.0)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, (0.22, 0.15, 0.08))
    ctx.fill()
    for i in range(10):                                   # dây quấn vành
        x = -top_w / 2 + 1 + i * (top_w - 2) / 9
        ctx.move_to(x - 0.5, -h - 1.4)
        ctx.line_to(x + 0.5, -h + 1.4)
    ctx.set_line_width(0.35)
    _c(ctx, BAMBOO_L, 0.9)
    ctx.stroke()
    # quai phải: cũ / mới / đứt
    if state == "broken":
        _cord(ctx, [(top_w / 2 - 1.5, -h + 0.5), (top_w / 2 + 1.5, -h - 4), (top_w / 2 + 2.5, -h - 3), (top_w / 2 + 3.0, -h + 3)],
              CORD, 1.1)
        _cord(ctx, [(2.6, -h + 1.0), (2.4, -h - 6), (3.6, -h - 9), (4.2, -h - 6)], CORD, 1.1)
        for (x, y) in ((top_w / 2 + 3.0, -h + 3), (4.2, -h - 6)):   # đầu dây xơ
            for k in (-1, 0, 1):
                ctx.move_to(x, y)
                ctx.line_to(x + 0.8 * k, y + 1.4)
            ctx.set_line_width(0.25)
            _c(ctx, CORD)
            ctx.stroke()
    else:
        col = FRESH if quai_moi else CORD
        rq = [(top_w / 2 - 1.5, -h + 0.5), (top_w / 2 + 2.0, -h - 13), (3.5, -h - 15), (2.6, -h + 1.0)]
        _cord(ctx, rq, col, 1.1)
        if quai_moi:                                       # nút buộc chỗ nối quai mới
            for (x, y) in ((top_w / 2 - 0.4, -h - 3.2), (2.9, -h - 4.5)):
                ctx.save()
                ctx.translate(x, y)
                ctx.scale(1.3, 0.9)
                ctx.arc(0, 0, 1, 0, TAU)
                ctx.restore()
                _c(ctx, mixc(FRESH, BAMBOO_D, 0.4))
                ctx.fill_preserve()
                ctx.set_line_width(0.3)
                _c(ctx, OUTLINE)
                ctx.stroke()
    ctx.restore()


def mixc(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
