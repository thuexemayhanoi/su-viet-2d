# -*- coding: utf-8 -*-
"""DC06 (mã tạm) - Hốt / thẻ quan chức để trắng (P13-S08 "cận thẻ quan chức, không văn bản giả").

Ước lệ: tấm hốt cầm tay của quan lại kiểu Đông Á, KHÔNG khẳng định đây là hiện vật triều Ngô 939.
Không có chữ hay ấn triện giả. Chưa có mã trong Excel: chủ dự án cấp mã chính thức rồi đổi tên file.
Vẽ hoàn toàn bằng code (cairo, cắt giấy 2D). Gốc tọa độ = chỗ tay nắm (1/3 dưới tấm hốt).
Tấm hốt dựng đứng, đầu trên hơi cong về phía trước (sang phải). Đơn vị: 100 = 1,8 m (~45 cm ≈ 25 đơn vị).
form: "hot" (hốt ngà/gỗ, mặc định) | "the" (thẻ bài gỗ nhỏ có dây đeo, ~12 cm).
state: normal | broken (nứt dọc) | burning (bỏ qua, vẽ như normal).
anim: idle (khẽ nghiêng theo nhịp thở), walk/run (lắc nhẹ), attack (giơ lên ngang ngực).
"""
import math
import cairo

META = {"id": "DC06", "ten": "Hốt / thẻ quan chức để trắng (mã tạm)", "length_m": 0.45, "kind": "prop",
        "provisional": True, "no_text": True}

TAU = math.tau
OUTLINE = (0.10, 0.07, 0.05)
IVORY = (0.92, 0.88, 0.76)
IVORY_D = (0.72, 0.66, 0.52)
WOOD = (0.52, 0.34, 0.20)
CORD = (0.66, 0.16, 0.12)
LW = 0.4


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _hot_path(ctx):
    ctx.move_to(-1.9, 8.0)
    ctx.curve_to(-2.1, 0.0, -2.0, -9.0, -1.2, -15.6)
    ctx.curve_to(-0.6, -17.2, 1.6, -17.4, 2.4, -16.0)
    ctx.curve_to(2.4, -9.0, 2.2, 0.0, 1.9, 8.0)
    ctx.curve_to(1.4, 9.0, -1.4, 9.0, -1.9, 8.0)
    ctx.close_path()


def _hot(ctx, state):
    _hot_path(ctx)
    _c(ctx, IVORY)
    ctx.fill_preserve()
    ctx.set_line_width(LW)
    _c(ctx, OUTLINE)
    ctx.stroke()
    _hot_path(ctx)
    g = cairo.LinearGradient(-2.2, 0, 2.4, 0)
    g.add_color_stop_rgba(0, 1, 1, 0.95, 0.35)
    g.add_color_stop_rgba(0.4, 1, 1, 1, 0.0)
    g.add_color_stop_rgba(1, 0.25, 0.18, 0.08, 0.40)
    ctx.set_source(g)
    ctx.fill()
    # vân ngà dọc rất mờ
    for x in (-0.9, 0.2, 1.1):
        ctx.move_to(x, 7.0)
        ctx.curve_to(x, 0.0, x + 0.1, -8.0, x + 0.4, -14.5)
    ctx.set_line_width(0.1)
    _c(ctx, IVORY_D, 0.6)
    ctx.stroke()
    if state == "broken":
        ctx.move_to(0.6, -16.6)
        ctx.line_to(0.2, -12.0)
        ctx.line_to(0.7, -9.5)
        ctx.line_to(0.3, -6.0)
        ctx.set_line_width(0.25)
        _c(ctx, OUTLINE, 0.85)
        ctx.stroke()


def _the(ctx, state):
    # dây đeo
    ctx.move_to(-1.2, -8.2)
    ctx.curve_to(-1.0, -11.0, 1.0, -11.0, 1.2, -8.2)
    ctx.set_line_width(0.35)
    _c(ctx, CORD)
    ctx.stroke()
    pts = [(-2.6, -8.0), (2.6, -8.0), (2.6, -1.4), (0.0, 0.0), (-2.6, -1.4)]
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _c(ctx, WOOD)
    ctx.fill_preserve()
    ctx.set_line_width(LW)
    _c(ctx, OUTLINE)
    ctx.stroke()
    ctx.rectangle(-1.8, -7.2, 3.6, 5.2)                   # ô trống, không chữ
    _c(ctx, (0.62, 0.44, 0.28))
    ctx.fill()
    ctx.arc(0, -8.6, 0.5, 0, TAU)
    _c(ctx, OUTLINE)
    ctx.fill()
    if state == "broken":
        ctx.move_to(-0.5, -8.0)
        ctx.line_to(0.4, -5.0)
        ctx.line_to(-0.2, -2.0)
        ctx.set_line_width(0.2)
        _c(ctx, OUTLINE)
        ctx.stroke()


def draw(ctx, kit=None, anim="idle", ph=0.0, state="normal", form="hot"):
    ph = ph % 1.0
    ctx.save()
    tilt = 0.0
    if anim == "idle":
        tilt = 1.2 * math.sin(TAU * ph)
    elif anim in ("walk", "run"):
        tilt = (4.0 if anim == "walk" else 7.0) * math.sin(TAU * ph)
    elif anim == "attack":
        ctx.translate(0, -6.0 * math.sin(math.pi * ph))
        tilt = 10.0 * math.sin(math.pi * ph)
    ctx.rotate(math.radians(8.0 + tilt))
    (_the if form == "the" else _hot)(ctx, state)
    ctx.restore()
