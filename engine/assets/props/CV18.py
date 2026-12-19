# -*- coding: utf-8 -*-
"""CV18 - Thuyền lương (thuyền chở lương thực quân Nguyên), kiểu cắt giấy 2D bằng cairo.

Gốc tọa độ = điểm mặt nước giữa thân. Hướng sang phải. 100 đơn vị = 1,8 m.
state: normal | burning | broken. anim: idle | drift | sink (chìm dần theo ph).
Cờ và buồm dùng màu chàm Nguyên cố định; kit chỉ dùng cho thủy thủ.
Ánh sáng: một nguồn từ trên trái; bóng đổ và mặt tối luôn về phải dưới."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, draw_human

META = {"id": "CV18", "ten": "Thuyền lương", "length_m": 16.0, "kind": "vehicle"}

TAU = math.tau
L = 900.0
H = 92.0
HALF = L / 2
WOOD = (0.42, 0.28, 0.16)
WOOD_D = (0.26, 0.17, 0.09)
WOOD_L = (0.58, 0.42, 0.26)
TAR = (0.12, 0.09, 0.07)
SACK = (0.80, 0.70, 0.46)
SACK_D = (0.52, 0.44, 0.27)
ROPE = (0.72, 0.62, 0.44)
SAIL = (0.88, 0.82, 0.64)
YUAN = (0.16, 0.25, 0.42)
YUAN_L = (0.90, 0.86, 0.76)
WATER = (0.16, 0.34, 0.44)
SMOKE = (0.30, 0.29, 0.28)
SHADOW = (0.08, 0.05, 0.03)
MAST_X = -180.0
SAIL_TOP = -H - 380.0
MAST_TOP = -H - 420.0


def _blob(ctx, x, y, r, rgba):
    ctx.set_source_rgba(*rgba)
    ctx.arc(x, y, r, 0, TAU)
    ctx.fill()


def _ell(ctx, x, y, rx, ry):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()


def _contact(ctx, x, y, rx, a=0.35):
    """Bóng tiếp xúc: elip tối dưới chân vật thể đặt trên boong."""
    ctx.set_source_rgba(*SHADOW, a)
    _ell(ctx, x, y, rx, max(2.0, rx * 0.18))
    ctx.fill()


def _cast(ctx, pts, a=0.25, dx=0.0):
    """Bóng đổ lên boong: đa giác đã dịch sang phải theo hướng nguồn sáng."""
    ctx.move_to(pts[0][0] + dx, pts[0][1])
    for p in pts[1:]:
        ctx.line_to(p[0] + dx, p[1])
    ctx.close_path()
    ctx.set_source_rgba(*SHADOW, a)
    ctx.fill()


def _lit_poly(ctx, pts, c_lit, c_dark, x0, x1, outline=True):
    """Đa giác tô gradient ngang: sáng bên trái (nguồn sáng), tối bên phải."""
    g = cairo.LinearGradient(x0, 0, x1, 0)
    g.add_color_stop_rgba(0.0, *c_lit, 1)
    g.add_color_stop_rgba(0.6, *mix(c_lit, c_dark, 0.5), 1)
    g.add_color_stop_rgba(1.0, *c_dark, 1)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source(g)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(2)
        ctx.set_source_rgba(*OUTLINE, 1)
        ctx.stroke()
    else:
        ctx.fill()


def _hull(ctx):
    """Đường bao thân: đuôi nhô cao bên trái, mũi nhọn cong lên bên phải."""
    ctx.new_path()
    ctx.move_to(-HALF - 30, -H - 70)
    ctx.line_to(-HALF + 40, -H)
    ctx.line_to(HALF - 60, -H)
    ctx.curve_to(HALF - 10, -H, HALF + 30, -H - 30, HALF + 70, -H - 60)
    ctx.curve_to(HALF + 20, -40, HALF - 10, 14, HALF - 60, 14)
    ctx.line_to(-HALF + 60, 14)
    ctx.curve_to(-HALF + 20, 14, -HALF - 20, -40, -HALF - 30, -H - 70)
    ctx.close_path()


def _draw_hull(ctx, burning):
    ctx.save()
    _hull(ctx)
    g = cairo.LinearGradient(-HALF, -H - 70, HALF, 14)
    g.add_color_stop_rgba(0.0, *mix(WOOD, (1, 1, 1), 0.22), 1)
    g.add_color_stop_rgba(0.5, *WOOD, 1)
    g.add_color_stop_rgba(1.0, *shade(WOOD_D, 0.8), 1)
    ctx.set_source(g)
    ctx.fill_preserve()
    if burning:
        ctx.set_source_rgba(*SHADOW, 0.45)
        ctx.fill_preserve()
    ctx.set_line_width(3)
    ctx.set_source_rgba(*OUTLINE, 1)
    ctx.stroke_preserve()
    ctx.clip()
    for i in range(1, 5):
        y = -H + i * (H + 14) / 5
        _seg(ctx, (-HALF - 80, y), (HALF + 90, y - 2), 1.6, shade(WOOD, 0.7), outline=False)
        _seg(ctx, (-HALF - 80, y - 3), (HALF + 90, y - 5), 1.0, mix(WOOD, (1, 1, 1), 0.25), outline=False)
    # dải tối mạn dưới (khuất sáng) và viền sáng mép boong (đón nắng từ trên trái)
    _poly(ctx, [(-HALF - 120, -20), (HALF + 120, -30), (HALF + 120, 14), (-HALF - 120, 14)],
          (0.10, 0.07, 0.04, 0.42), outline=False)
    _seg(ctx, (-HALF - 60, -H + 1), (HALF - 80, -H - 4), 2.2, mix(WOOD_L, (1, 1, 1), 0.35), outline=False)
    _poly(ctx, [(-HALF - 120, -6), (HALF + 120, -6), (HALF + 120, 4), (-HALF - 120, 4)], TAR, outline=False)
    _seg(ctx, (-HALF + 40, -H + 3), (HALF - 60, -H + 3), 5, WOOD_L, outline=False)
    # bóng mép boong đổ xuống lòng thuyền
    _seg(ctx, (-HALF + 40, -H + 9), (HALF - 60, -H + 9), 4, (0.12, 0.08, 0.05, 0.35), outline=False)
    ctx.restore()


def _sack(ctx, x, y, w, h, burning=False):
    """Bao hàng: thân phình, cổ thắt, nếp vải; mặt tối đổ về phải dưới."""
    col = SACK_D if burning else SACK
    cx, cy = x, y - h / 2
    _contact(ctx, x + w * 0.12, y + 1, w * 0.58, 0.34)
    # bóng đổ hắt sang phải lên boong
    ctx.set_source_rgba(*SHADOW, 0.22)
    _ell(ctx, x + w * 0.22, y - 1, w * 0.45, 4)
    ctx.fill()
    ctx.save()
    ctx.translate(cx, cy + h * 0.06)
    ctx.scale(w / 2, h / 2 * 0.92)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    g = cairo.RadialGradient(cx - w * 0.24, cy - h * 0.28, 2, cx, cy, max(w, h) * 0.68)
    g.add_color_stop_rgba(0.0, *mix(col, (1, 1, 1), 0.34), 1)
    g.add_color_stop_rgba(0.55, *col, 1)
    g.add_color_stop_rgba(1.0, *shade(col, 0.45), 1)
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_line_width(2)
    ctx.set_source_rgba(*OUTLINE, 1)
    ctx.stroke()
    # mảng tối khuất sáng ở nửa phải dưới (lõm bao)
    ctx.save()
    ctx.translate(cx + w * 0.22, cy + h * 0.20)
    ctx.scale(w * 0.30, h * 0.36)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(*shade(col, 0.5), 0.45)
    ctx.fill()
    # cổ bao thắt lại và miệng buộc dây
    top = y - h
    _poly(ctx, [(x - w * 0.14, top + h * 0.12), (x + w * 0.14, top + h * 0.12),
                (x + w * 0.10, top - 2), (x - w * 0.10, top - 2)], shade(col, 0.92), lw=1.2)
    _seg(ctx, (x - w * 0.16, top + h * 0.12), (x + w * 0.16, top + h * 0.12 + 1), 2.6, ROPE, outline=False)
    # nếp vải đổ dọc, mảng sáng bên trái
    for k in (-0.26, 0.05, 0.30):
        _seg(ctx, (x + w * k, y - h * 0.80), (x + w * (k + 0.06), y - h * 0.22), 1.1,
             shade(col, 0.62), outline=False)
    _seg(ctx, (x - w * 0.36, y - h * 0.62), (x - w * 0.30, y - h * 0.34), 2.2,
         mix(col, (1, 1, 1), 0.5), outline=False)


def _cargo(ctx, burning):
    # bóng buồm và hàng hắt xuống boong về phải
    _cast(ctx, [(-120, -H), (220, -H), (260, -H + 10), (-90, -H + 10)], 0.22)
    # hàng dưới: so le nhịp, mỗi bao lệch nhẹ để tạo cảm giác chất đống thật
    for i, x in enumerate(range(-120, 230, 58)):
        _sack(ctx, x + 6 + (i % 2) * 3, -H + 2, 54, 44, burning)
    for i, x in enumerate(range(-91, 200, 58)):
        _sack(ctx, x + (i % 3 - 1) * 2, -H - 40, 54, 44, burning)
    for i, x in enumerate(range(-62, 150, 58)):
        _sack(ctx, x, -H - 76 + (i % 2) * 2, 52, 40, burning)
    # dây buộc chéo qua hàng bao
    _seg(ctx, (-125, -H - 24), (150, -H - 24), 1.8, ROPE, outline=False)
    _seg(ctx, (-125, -H - 25), (150, -H - 25), 0.8, shade(ROPE, 0.6), outline=False)
    # thùng gỗ: đai sắt, mặt phải tối, bóng hắt sang phải
    for bx in (250.0, 300.0):
        _contact(ctx, bx + 8, -H + 2, 28, 0.36)
        ctx.set_source_rgba(*SHADOW, 0.20)
        ctx.move_to(bx + 22, -H); ctx.line_to(bx + 40, -H); ctx.line_to(bx + 34, -H - 46)
        ctx.line_to(bx + 22, -H - 46); ctx.close_path(); ctx.fill()
        _lit_poly(ctx, [(bx - 22, -H), (bx + 22, -H), (bx + 20, -H - 46), (bx - 20, -H - 46)],
                  WOOD_L, shade(WOOD_L, 0.55), bx - 22, bx + 22)
        for by in (-H - 8, -H - 38):
            _seg(ctx, (bx - 22, by), (bx + 22, by), 3, (0.30, 0.26, 0.20), outline=False)
            _seg(ctx, (bx - 22, by - 1), (bx + 22, by - 1), 1, (0.62, 0.58, 0.50), outline=False)
        _seg(ctx, (bx - 8, -H - 46), (bx - 8, -H), 1.4, (0.22, 0.15, 0.08), outline=False)
        _seg(ctx, (bx + 8, -H - 46), (bx + 8, -H), 1.4, (0.22, 0.15, 0.08), outline=False)
    # cuộn dây thừng
    _contact(ctx, -38, -H + 2, 13, 0.32)
    _circle(ctx, -40, -H - 4, 11, ROPE, lw=1.6)
    _circle(ctx, -40, -H - 4, 6.5, shade(ROPE, 0.78), outline=False)
    _circle(ctx, -40, -H - 4, 2.5, (0.40, 0.31, 0.18), outline=False)
    _seg(ctx, (-37, -H - 9), (-30, -H + 1), 1.4, shade(ROPE, 0.55), outline=False)


def _mast_and_sail(ctx, ph, state):
    broken = state == "broken"
    top = -H - 190 if broken else MAST_TOP
    # bóng cột buồm hắt sang phải theo nguồn sáng
    _cast(ctx, [(MAST_X, -H), (MAST_X + 8, -H), (MAST_X + 160, -H + 12), (MAST_X + 120, -H + 12)], 0.24)
    _seg(ctx, (MAST_X, -H), (MAST_X, top), 10, WOOD)
    _seg(ctx, (MAST_X - 3, -H), (MAST_X - 3, top), 2.2, WOOD_L, outline=False)
    _seg(ctx, (MAST_X + 3, -H), (MAST_X + 3, top), 2.5, shade(WOOD_D, 0.7), outline=False)
    if broken:
        _seg(ctx, (MAST_X, -H - 190), (MAST_X + 240, -H + 24), 9, WOOD_D)
        sail_top = -H - 190
        pts = [(MAST_X - 110, sail_top), (MAST_X + 110, sail_top), (MAST_X + 100, -H - 120),
               (MAST_X + 60, -H - 150), (MAST_X + 20, -H - 110), (MAST_X - 30, -H - 150), (MAST_X - 110, -H - 120)]
        _lit_poly(ctx, pts, SAIL, shade(SAIL, 0.7), MAST_X - 110, MAST_X + 110)
        return
    _seg(ctx, (MAST_X - 150, SAIL_TOP), (MAST_X + 150, SAIL_TOP), 7, WOOD_D)
    _seg(ctx, (MAST_X - 150, SAIL_TOP - 2), (MAST_X + 150, SAIL_TOP - 2), 2, mix(WOOD_D, (1, 1, 1), 0.3), outline=False)
    w = math.sin(TAU * ph) * 8
    bot = -H - 175
    pts = [(MAST_X - 140, SAIL_TOP), (MAST_X + 140, SAIL_TOP), (MAST_X + 128, bot + 10 + w),
           (MAST_X, bot + 16 - w), (MAST_X - 128, bot + 10 + w)]
    _lit_poly(ctx, pts, SAIL, shade(SAIL, 0.7), MAST_X - 140, MAST_X + 140)
    for dx in (-70, 40):
        _seg(ctx, (MAST_X + dx, SAIL_TOP + 8), (MAST_X + dx + 4, bot + 6 - w), 1.2,
             shade(SAIL, 0.62), outline=False)
    _seg(ctx, (MAST_X - 100, SAIL_TOP + 14), (MAST_X - 100, bot + 4), 3, YUAN, outline=False)
    _seg(ctx, (MAST_X + 100, SAIL_TOP + 14), (MAST_X + 100, bot + 4), 3, YUAN, outline=False)
    _seg(ctx, (MAST_X - 134, bot + 14 + w), (MAST_X + 134, bot + 16 - w), 6, (0.20, 0.14, 0.08, 0.35), outline=False)
    _seg(ctx, (MAST_X - 136, bot + 10 + w), (MAST_X + 132, bot + 12 - w), 20, shade(SAIL, 0.85))
    _seg(ctx, (MAST_X - 136, bot + 6 + w), (MAST_X + 132, bot + 8 - w), 4, shade(SAIL, 0.6), outline=False)
    for x in (MAST_X - 110, MAST_X, MAST_X + 110):
        _seg(ctx, (x, SAIL_TOP), (x, bot + 14), 1.2, shade(SAIL, 0.6), outline=False)
    _seg(ctx, (MAST_X, MAST_TOP), (MAST_X, MAST_TOP - 60), 3, WOOD_D)
    fl = math.sin(TAU * ph) * 6
    x0, y0 = MAST_X, MAST_TOP - 60
    ctx.move_to(x0, y0)
    ctx.curve_to(x0 + 20, y0 + fl, x0 + 40, y0 - fl, x0 + 60, y0 + fl)
    ctx.line_to(x0 + 60, y0 + 34 + fl)
    ctx.curve_to(x0 + 40, y0 + 34 - fl, x0 + 20, y0 + 34 + fl, x0, y0 + 34)
    ctx.close_path()
    ctx.set_source_rgba(*YUAN, 1)
    ctx.fill_preserve()
    ctx.set_line_width(1.5)
    ctx.set_source_rgba(*OUTLINE, 1)
    ctx.stroke()
    _circle(ctx, x0 + 28, y0 + 17 + fl * 0.5, 6, YUAN_L, lw=1)


def _rudder(ctx):
    x = -HALF + 6
    _seg(ctx, (x, -H + 4), (x - 60, 80), 6, WOOD_D)
    _seg(ctx, (x - 40, -H + 6), (x - 62, -H + 4), 4, WOOD_D)
    _poly(ctx, [(x - 66, 76), (x - 56, 70), (x - 50, 90), (x - 62, 96)], WOOD_D, lw=1.2)


def _crew(ctx, kit, ph, state):
    spec = [(-340.0, "spear", "idle"), (-270.0, "civilian", "idle"),
            (250.0, "civilian", "idle"), (318.0, "crossbow", "idle"), (372.0, "rower", "row")]
    if state == "broken":
        spec = [spec[0], spec[2], spec[4]]
    for i, (x, unit, anim) in enumerate(spec):
        _contact(ctx, x + 6, -H + 3, 19, 0.40)
        ctx.save()
        ctx.translate(x, -H + 2)
        ctx.scale(0.95, 0.95)
        draw_human(ctx, kit, unit, anim, (ph + i * 0.13) % 1, 1.0)
        ctx.restore()


def _flames(ctx, ph):
    for i in range(8):
        x = -150 + i * 44
        flick = math.sin(TAU * (ph * 2 + i * 0.37))
        hgt = 90 + 40 * flick
        for col, sc in (((0.92, 0.32, 0.06), 1.0), ((1.0, 0.82, 0.25), 0.55)):
            tip_x = x + 5 * flick
            ctx.move_to(x - 18 * sc, -H)
            ctx.curve_to(x - 26 * sc, -H - hgt * 0.4, x + 6 * sc, -H - hgt * 0.6, tip_x, -H - hgt * sc)
            ctx.curve_to(x + 12 * sc, -H - hgt * 0.6, x + 22 * sc, -H - hgt * 0.3, x + 18 * sc, -H)
            ctx.close_path()
            ctx.set_source_rgba(*col, 0.92)
            ctx.fill()


def _smoke(ctx, ph):
    for k in range(6):
        t = (ph + k / 6.0) % 1.0
        x = -150 + k * 55 + 20 * math.sin(TAU * t * 1.5)
        y = -H - 120 - 300 * t
        _blob(ctx, x, y, 22 + 60 * t, (*SMOKE, 0.5 * (1 - t)))


def _reflection(ctx, sink):
    """Phản chiếu mờ của thân thuyền trên mặt nước (lật dọc, nén)."""
    a = 0.22 * (1 - sink)
    ctx.save()
    ctx.translate(0, 14)
    ctx.scale(1.0, -0.16)
    _hull(ctx)
    ctx.restore()
    ctx.set_source_rgba(*WATER, a)
    ctx.fill()


def _water(ctx, sink):
    a = 0.30 + 0.45 * sink
    ctx.save()
    ctx.translate(60, 0)
    ctx.scale(HALF + 150, 110)
    g = cairo.RadialGradient(0, 0, 0.0, 0, 0, 1.0)
    g.add_color_stop_rgba(0.0, *WATER, a)
    g.add_color_stop_rgba(0.7, *WATER, a * 0.5)
    g.add_color_stop_rgba(1.0, *WATER, 0.0)
    ctx.set_source(g)
    ctx.arc(0, 0, 1, 0, math.pi)
    ctx.fill()
    ctx.restore()
    ctx.set_line_width(2)
    for k in range(7):
        x = -HALF - 100 + k * (L + 200) / 6.0
        edge = 1.0 - abs(k - 3) / 3.0
        ctx.set_source_rgba(0.85, 0.92, 0.94, 0.15 + 0.3 * edge)
        ctx.move_to(x, 3)
        ctx.curve_to(x + 14, 0, x + 26, 6, x + 40, 3)
        ctx.stroke()


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    sink = ph if anim == "sink" else 0.0
    broken = state == "broken" or anim == "sink"
    burning = state == "burning"
    if sink:
        roll = 0.16 * sink
        dy = 240.0 * sink
    elif broken:
        roll = 0.07
        dy = 6.0
    else:
        roll = 0.025 * math.sin(TAU * ph) if anim in ("idle", "drift") else 0.0
        dy = 2.5 * math.sin(TAU * ph) if anim in ("idle", "drift") else 0.0

    ctx.save()
    ctx.set_source_rgba(0.05, 0.10, 0.12, 0.18 * (1 - sink))
    _ell(ctx, 60, 6, HALF + 60, 18)
    ctx.fill()
    ctx.set_source_rgba(0.04, 0.08, 0.10, 0.45 * (1 - sink))
    _ell(ctx, 30, 4, HALF * 0.8, 8)
    ctx.fill()
    ctx.restore()

    ctx.save()
    ctx.translate(0, dy)
    ctx.rotate(roll)
    _reflection(ctx, sink)
    _rudder(ctx)
    _draw_hull(ctx, burning)
    _cargo(ctx, burning)
    _mast_and_sail(ctx, ph, state)
    _crew(ctx, kit, ph, state)
    if burning:
        _flames(ctx, ph)
    if broken and not sink:
        _seg(ctx, (-40, -H + 40), (-22, -H + 58), 2, TAR, outline=False)
        _seg(ctx, (-22, -H + 58), (-34, -H + 72), 2, TAR, outline=False)
    ctx.restore()

    if burning:
        ctx.save()
        ctx.translate(0, dy)
        ctx.rotate(roll)
        _smoke(ctx, ph)
        ctx.restore()

    _water(ctx, sink)
