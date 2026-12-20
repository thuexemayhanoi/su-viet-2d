# -*- coding: utf-8 -*-
"""DC08 (mã tạm) - Lưới đánh cá (lưới của ông lão NV057: "Mai nước lên, tôi lại thả lưới").

Đạo cụ thường ngày, chưa có mã trong Excel: chủ dự án cấp mã chính thức rồi đổi tên file.
Lưới sợi gai/đay ước lệ, mép dưới đeo chì lưới bằng đất nung (loại hiện vật gặp ở nhiều di chỉ
miền Bắc); dạng minh họa, không phục dựng một hiện vật cụ thể.
Cắt giấy 2D bằng cairo, vẽ hoàn toàn bằng code. Gốc tọa độ = điểm giữa chạm đất.
Đơn vị: 100 = 1,8 m. Nguồn sáng trên-trái, bóng lệch phải.
form: "phoi" (lưới vắt trên sào tre gác hai cọc chạc, đang phơi; rộng ~1,6 m)
      "dong" (lưới gom thành đống dưới đất, chì lưới lộ ra; rộng ~0,7 m)
state: normal | broken (lưới rách một mảng) | burning (vẽ như normal).
anim: idle (gió lay nhẹ), walk/run (đung đưa mạnh hơn), attack (giũ lưới: lắc một nhịp).
"""
import math
import cairo

META = {"id": "DC08", "ten": "Lưới đánh cá (mã tạm)", "length_m": 1.6, "kind": "prop", "provisional": True}

TAU = math.tau
OUTLINE = (0.10, 0.07, 0.05)
TWINE = (0.62, 0.52, 0.36)
TWINE_D = (0.42, 0.33, 0.21)
BAMBOO = (0.70, 0.58, 0.32)
WOOD = (0.42, 0.29, 0.17)
CLAY = (0.66, 0.36, 0.22)
LW = 0.55


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _shadow(ctx, w):
    ctx.save()
    ctx.translate(3.0, 0.4)
    ctx.scale(w, 1.8)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, OUTLINE, 0.22)
    ctx.fill()


def _stick(ctx, x0, y0, x1, y1, w, col):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x0, y0)
    ctx.line_to(x1, y1)
    ctx.set_line_width(w + LW * 2)
    _c(ctx, OUTLINE)
    ctx.stroke_preserve()
    ctx.set_line_width(w)
    _c(ctx, col)
    ctx.stroke()


def _mesh(ctx, x0, y0, x1, y1, step, sway, hole=None):
    """Mắt lưới hình thoi trong vùng clip hiện tại; hole=(cx, cy, r) để chừa mảng rách."""
    ctx.save()
    if hole:
        cx, cy, r = hole
        ctx.new_path()
        ctx.rectangle(x0 - 50, y0 - 50, (x1 - x0) + 100, (y1 - y0) + 100)
        ctx.arc(cx, cy, r, 0, TAU)
        ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
        ctx.clip()
        ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
    ctx.new_path()
    n = int((x1 - x0 + (y1 - y0)) / step) + 2
    for i in range(-n, n + 1):
        bx = x0 + i * step
        ctx.move_to(bx, y0)
        ctx.line_to(bx + (y1 - y0) + sway, y1)
        ctx.move_to(bx, y0)
        ctx.line_to(bx - (y1 - y0) + sway, y1)
    ctx.set_line_width(0.45)
    _c(ctx, TWINE_D, 0.9)
    ctx.stroke()
    ctx.restore()


def _sinkers(ctx, pts):
    for x, y in pts:
        ctx.save()
        ctx.translate(x, y)
        ctx.scale(1.0, 0.62)
        ctx.arc(0, 0, 1.25, 0, TAU)
        ctx.restore()
        _c(ctx, CLAY)
        ctx.fill_preserve()
        ctx.set_line_width(0.35)
        _c(ctx, OUTLINE)
        ctx.stroke()


def _phoi(ctx, sw, broken):
    h_pole = 58.0
    half = 44.0
    _shadow(ctx, 40)
    for sx in (-half, half):                                   # cọc chạc
        _stick(ctx, sx, 0, sx + (0.8 if sx < 0 else -0.8), -h_pole, 1.8, WOOD)
        _stick(ctx, sx, -h_pole + 2.5, sx - 3.0, -h_pole - 4.0, 1.1, WOOD)
        _stick(ctx, sx, -h_pole + 2.5, sx + 3.0, -h_pole - 4.0, 1.1, WOOD)
    top = -h_pole - 0.5
    hem = [(-half + 4 + (2 * half - 8) * k / 10, top + 30 + 3.5 * math.sin(k * 1.3) + sw * (0.6 + 0.4 * (k % 2)))
           for k in range(11)]
    ctx.new_path()                                             # tấm lưới vắt sào
    ctx.move_to(-half + 2, top)
    ctx.line_to(half - 2, top)
    ctx.line_to(hem[-1][0], hem[-1][1])
    for x, y in reversed(hem[:-1]):
        ctx.line_to(x, y)
    ctx.close_path()
    path = ctx.copy_path()
    _c(ctx, TWINE, 0.28)
    ctx.fill()
    ctx.save()
    ctx.append_path(path)
    ctx.clip()
    _mesh(ctx, -half, top, half, top + 40, 2.6, sw * 0.5, hole=(10.0, top + 17.0, 6.0) if broken else None)
    ctx.restore()
    ctx.new_path()                                             # dây giềng mép dưới
    ctx.move_to(*hem[0])
    for x, y in hem[1:]:
        ctx.line_to(x, y)
    ctx.set_line_width(0.9)
    _c(ctx, TWINE_D)
    ctx.stroke()
    if broken:                                                 # sợi đứt thõng quanh lỗ rách
        ctx.new_path()
        for k in range(6):
            a = k * TAU / 6
            ctx.move_to(10 + math.cos(a) * 6, top + 17 + math.sin(a) * 6)
            ctx.line_to(10 + math.cos(a) * 4.2, top + 17 + math.sin(a) * 4.2 + 2.2)
        ctx.set_line_width(0.45)
        _c(ctx, TWINE_D)
        ctx.stroke()
    _sinkers(ctx, hem[::2])
    _stick(ctx, -half - 4, top, half + 4, top, 2.0, BAMBOO)    # sào tre
    ctx.new_path()
    for k in range(1, 6):
        x = -half - 4 + (2 * half + 8) * k / 6
        ctx.move_to(x, top - 1.0)
        ctx.line_to(x, top + 1.0)
    ctx.set_line_width(0.4)
    _c(ctx, OUTLINE, 0.7)
    ctx.stroke()


def _dong(ctx, sw, broken):
    _shadow(ctx, 20)
    ctx.new_path()
    ctx.move_to(-19, 0)
    ctx.curve_to(-20, -7, -12, -13 + sw * 0.2, -3, -12)
    ctx.curve_to(4, -16, 14, -11, 18, -5)
    ctx.curve_to(21, -2, 20, 0, 18, 0)
    ctx.close_path()
    path = ctx.copy_path()
    _c(ctx, TWINE)
    ctx.fill_preserve()
    ctx.set_line_width(LW)
    _c(ctx, OUTLINE)
    ctx.stroke()
    ctx.save()
    ctx.append_path(path)
    ctx.clip()
    _mesh(ctx, -22, -18, 22, 2, 2.2, 0.0, hole=(6.0, -7.0, 3.2) if broken else None)
    ctx.new_path()                                             # nếp gấp tối
    for x0, y0, x1, y1 in ((-14, -2, -6, -10), (-2, -1, 6, -12), (8, -1, 14, -8)):
        ctx.move_to(x0, y0)
        ctx.curve_to(x0 + 2, y0 - 4, x1 - 2, y1 + 3, x1, y1)
    ctx.set_line_width(1.2)
    _c(ctx, TWINE_D, 0.7)
    ctx.stroke()
    ctx.restore()
    _sinkers(ctx, [(-16, -1.2), (-10, -2.0), (-4, -0.8), (3, -1.6), (10, -1.0), (15, -1.8)])
    ctx.new_path()                                             # mối dây thòng
    ctx.move_to(18, -4)
    ctx.curve_to(23, -3, 24, -1, 27, -0.5)
    ctx.set_line_width(0.8)
    _c(ctx, TWINE_D)
    ctx.stroke()


def draw(ctx, kit, anim="idle", ph=0.0, state="normal", form="phoi"):
    amp = {"walk": 1.6, "run": 2.6, "attack": 3.0}.get(anim, 0.8)
    sw = amp * math.sin(ph * TAU)
    if anim == "attack":
        sw = 3.0 * math.sin(ph * TAU) * math.exp(-2.0 * (ph % 1.0))
    broken = state == "broken"
    ctx.save()
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    if form == "dong":
        _dong(ctx, sw, broken)
    else:
        _phoi(ctx, sw, broken)
    ctx.restore()
