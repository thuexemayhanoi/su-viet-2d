# -*- coding: utf-8 -*-
"""CV20 - Thuyền chiến Xiêm (engine_type boat_thai), phim P47.
Vẽ bằng cairo theo kiểu cắt giấy 2D: viền nâu sẫm, mảng màu phẳng, một nguồn sáng từ trên-trái.
Gốc (0, 0) = điểm giữa mặt nước; thuyền quay mũi sang phải. 100 đơn vị = 1,8 m.
Bảng màu Xiêm được cố định trong module; tham số kit chỉ giữ đúng chữ ký hàm.
Không có chữ Latin trên cờ hay trang phục."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, draw_human

META = {"id": "CV20", "ten": "Thuyền chiến Xiêm", "length_m": 11.0, "kind": "vehicle"}

TAU = math.tau
THAI_RED = (0.72, 0.13, 0.11)
THAI_GOLD = (0.96, 0.74, 0.22)
THAI_WOOD = (0.42, 0.26, 0.14)
THAI_DARK = (0.22, 0.13, 0.07)
WATER = (0.20, 0.42, 0.55)
WATER_LT = (0.55, 0.76, 0.84)
SHADOW_RGB = (0.0, 0.0, 0.0)
LIGHT_RGB = (1.0, 0.95, 0.80)
SHADOW_DX = 26          # bóng đổ lệch sang phải-dưới (nguồn sáng trên-trái)

THAI_KIT = {
    "mu": "thai_pointed", "mau_ao": "#B3261E", "mau_giap": "#8A5A2B",
    "mau_vien": "#F2B705", "mau_da": "#B9804F", "mau_co": "#B3261E",
}

HULL = [(-250, -82), (250, -82), (292, -120), (318, -186), (330, -180),
        (308, -108), (296, -62), (236, -18), (0, 6), (-180, -4), (-262, -40)]
ROWER_X = [-130, -55, 20, 95, 165]
SHIELD_X = [-200 + i * 50 for i in range(9)]
MAST_X = -20
DECK_Y = -84


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _fill(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _cast(ctx, pts, dx, dy, a=0.28):
    """Bóng đổ phẳng của đa giác, lệch theo nguồn sáng (không viền)."""
    ctx.save()
    ctx.translate(dx, dy)
    _path(ctx, pts)
    _fill(ctx, SHADOW_RGB, a)
    ctx.fill()
    ctx.restore()


def _contact_shadow(ctx, x, y, rx, ry, a=0.32):
    """Bóng tiếp xúc dưới chân, lệch nhẹ theo hướng nguồn sáng."""
    ctx.save()
    ctx.translate(x + SHADOW_DX * 0.15, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _fill(ctx, SHADOW_RGB, a)
    ctx.fill()


def _shadow(ctx, k):
    """Bóng đổ trên mặt nước: bóng chính lệch phải, bóng tiếp xúc sát đáy."""
    ctx.save()
    ctx.translate(SHADOW_DX + 30 * k, 10)
    ctx.scale(330, 34 * (1.0 - 0.4 * k))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _fill(ctx, SHADOW_RGB, 0.30 * (1.0 - 0.5 * k))
    ctx.fill()
    _contact_shadow(ctx, 0, 6, 250, 9, 0.40 * (1.0 - 0.5 * k))


def _stern(ctx):
    """Đuôi cong kiểu rắn thần (naga), sơn vàng, có bóng đổ và mặt tối dưới."""
    pts = [(-246, -84), (-268, -130), (-292, -166), (-306, -178),
           (-298, -166), (-282, -140), (-258, -96)]
    _cast(ctx, pts, 8, 6, 0.25)
    _poly(ctx, pts, THAI_GOLD, lw=2)
    _seg(ctx, (-258, -98), (-282, -140), 4, shade(THAI_GOLD, 0.72), outline=False)
    _seg(ctx, (-270, -132), (-296, -170), 2.5, LIGHT_RGB, outline=False)
    _circle(ctx, -300, -174, 4, THAI_RED, lw=1.2)


def _naga_bow(ctx):
    """Đầu rắn thần ở mũi: cổ vàng, mặt tối, mào đỏ, mắt và miệng."""
    head = [(250, -92), (300, -124), (318, -190), (296, -192), (272, -132), (240, -92)]
    jaw = [(312, -196), (345, -214), (372, -204), (360, -188), (330, -182), (308, -184)]
    _cast(ctx, head + jaw, 8, 6, 0.25)
    _poly(ctx, head, THAI_GOLD, lw=2)
    _poly(ctx, jaw, THAI_GOLD, lw=2)
    _seg(ctx, (276, -104), (300, -150), 4, shade(THAI_GOLD, 0.72), outline=False)
    _seg(ctx, (304, -186), (316, -196), 2, LIGHT_RGB, outline=False)
    for i in range(3):
        bx = 306 + i * 8
        _poly(ctx, [(bx, -194), (bx - 6, -218 + i * 2), (bx + 10, -196)], THAI_RED, lw=1.5)
    _circle(ctx, 337, -200, 3, (0.10, 0.05, 0.02), outline=False)
    _seg(ctx, (340, -188), (366, -193), 1.5, THAI_DARK, outline=False)


def _hull(ctx, k, state):
    """Thân gỗ: gradient theo nguồn sáng trên-trái (sáng) -> dưới-phải (tối), có viền sáng mép trên."""
    _cast(ctx, HULL, SHADOW_DX, 8, 0.22)
    _poly(ctx, HULL, THAI_WOOD, lw=2.5)
    ctx.save()
    _path(ctx, HULL)
    ctx.clip()
    g = cairo.LinearGradient(-260, -190, 120, 20)
    g.add_color_stop_rgba(0.0, 1.0, 0.90, 0.68, 0.34)
    g.add_color_stop_rgba(0.35, 1.0, 1.0, 1.0, 0.0)
    g.add_color_stop_rgba(0.75, 0.05, 0.02, 0.0, 0.35)
    g.add_color_stop_rgba(1.0, 0.03, 0.01, 0.0, 0.60)
    ctx.set_source(g)
    ctx.paint()
    ctx.restore()
    for y in (-62, -46):
        _seg(ctx, (-220, y), (220, y), 1.5, THAI_DARK, outline=False)
    _seg(ctx, (-230, -60), (240, -60), 6, THAI_RED, outline=False)
    _seg(ctx, (-252, -86), (252, -86), 5, THAI_GOLD)
    _seg(ctx, (-236, -80), (236, -80), 1.8, LIGHT_RGB, outline=False)   # viền sáng mép trên
    if state == "broken":
        _seg(ctx, (40, -82), (30, -22), 2.5, THAI_DARK, outline=False)
        _seg(ctx, (30, -22), (46, -14), 2, THAI_DARK, outline=False)


def _deck(ctx):
    """Boong ván gỗ có dải sáng trên mép nguồn sáng và bóng mái che đổ xuống."""
    deck = mix(THAI_WOOD, (0.90, 0.70, 0.40), 0.30)
    _poly(ctx, [(-246, -88), (286, -88), (262, -78), (-240, -78)], deck, lw=1.2)
    _seg(ctx, (-240, -88), (280, -88), 1.5, LIGHT_RGB, outline=False)
    for i in range(7):
        x = -220 + i * 75
        _seg(ctx, (x, -87), (x + 10, -79), 1, shade(deck, 0.7), outline=False)
    # bóng mái che đổ xuống boong (nguồn sáng trên-trái)
    _poly(ctx, [(-240, -80), (-70, -80), (-80, -74), (-236, -74)], shade(deck, 0.55), lw=0)
    for x in ROWER_X:
        _poly(ctx, [(x - 22, -77), (x + 22, -77), (x + 22, -72), (x - 22, -72)], THAI_DARK, lw=1)
    for i in range(3):
        bx = 226 + i * 8
        _seg(ctx, (bx, -84), (bx + 6, -176 - i * 4), 2.5, THAI_DARK)
        _seg(ctx, (bx + 6, -176 - i * 4), (bx + 8, -190 - i * 4), 1.5, (0.75, 0.75, 0.78), outline=False)


def _drum(ctx):
    """Trống chiến: thân đỏ có viền tối, mặt trống vàng nhạt, vành vàng sáng."""
    x, y = -180, -92
    _cast(ctx, [(x - 16, y), (x + 16, y), (x + 16, y + 10), (x - 16, y + 10)], 4, 3, 0.25)
    _poly(ctx, [(x - 16, y - 10), (x + 16, y - 10), (x + 16, y + 6), (x - 16, y + 6)], THAI_RED, lw=2)
    _seg(ctx, (x - 16, y + 3), (x + 16, y + 3), 2.5, THAI_GOLD, outline=False)
    ctx.save()
    ctx.translate(x, y - 10)
    ctx.scale(16, 5)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _fill(ctx, (0.96, 0.88, 0.62))
    ctx.fill_preserve()
    ctx.set_line_width(1.5)
    _fill(ctx, OUTLINE)
    ctx.stroke()
    _seg(ctx, (x - 12, y - 12), (x + 6, y - 12), 1.5, LIGHT_RGB, outline=False)


def _gong(ctx):
    """Chiêng treo trên khung gỗ gần cột buồm, viền tối để tách khỏi nền."""
    x0, y0 = 60, -84
    _seg(ctx, (x0 - 20, y0), (x0 - 20, y0 - 100), 3.5, THAI_DARK)
    _seg(ctx, (x0 + 20, y0), (x0 + 20, y0 - 100), 3.5, THAI_DARK)
    _seg(ctx, (x0 - 22, y0 - 100), (x0 + 22, y0 - 100), 4.5, THAI_DARK)
    _seg(ctx, (x0 - 20, y0 - 98), (x0 + 20, y0 - 98), 1.2, LIGHT_RGB, outline=False)
    _circle(ctx, x0, y0 - 60, 15, (0.92, 0.72, 0.26), lw=2)
    _circle(ctx, x0 - 4, y0 - 65, 6, LIGHT_RGB, outline=False)
    ctx.arc(x0 + 3, y0 - 57, 10, 0, TAU)
    _fill(ctx, SHADOW_RGB, 0.20)
    ctx.fill()


def _shields(ctx):
    """Khiên tròn treo mạn: sáng ở trên-trái, bóng tối ở dưới-phải."""
    for i, x in enumerate(SHIELD_X):
        col = THAI_RED if i % 2 == 0 else THAI_GOLD
        _circle(ctx, x, -70, 9.5, col, lw=1.8)
        ctx.arc(x + 2, -68, 7, 0, TAU)
        _fill(ctx, SHADOW_RGB, 0.22)
        ctx.fill()
        _circle(ctx, x, -70, 3.5, THAI_GOLD if i % 2 == 0 else THAI_RED, outline=False)
        _circle(ctx, x - 3, -74, 1.8, LIGHT_RGB, outline=False)


def _oars(ctx, ph, rowing):
    """Mái chèo đi ra từ cửa mái trên mạn; lưỡi chèo chạm mặt nước khi chèo."""
    for i, x in enumerate(ROWER_X):
        th = 0.35 * math.sin(TAU * ph + i * 0.25) if rowing else -0.55
        tip = (x + 70 * th - 25, 6 - 4 * abs(th))
        _seg(ctx, (x, -58), tip, 3, (0.55, 0.38, 0.20))
        tx, ty = tip
        _poly(ctx, [(tx - 6, ty - 2), (tx + 14, ty - 1), (tx + 16, ty + 6), (tx - 4, ty + 6)],
              (0.62, 0.48, 0.28), lw=1.2)


def _crew(ctx, kit, ph, rowing):
    """Người chèo ngồi trên băng và thủy binh đứng ở mũi, đuôi; bóng tiếp xúc hợp lý."""
    spots = [(x, "rower", 0.6) for x in ROWER_X] + [(150, "spear", 0.75), (-150, "spear", 0.75)]
    for i, (x, unit, sc) in enumerate(spots):
        ctx.save()
        _contact_shadow(ctx, x, DECK_Y + 1, 14 * sc, 3, 0.30)
        ctx.translate(x, DECK_Y + 1)
        ctx.scale(sc, sc)
        if unit == "rower":
            rph = (ph + i * 0.13) % 1.0 if rowing else 0.25
            draw_human(ctx, THAI_KIT, "rower", "row", rph, 1.0)
        else:
            draw_human(ctx, THAI_KIT, unit, "idle", (ph + x * 0.001) % 1.0, 1.0)
        ctx.restore()


def _canopy(ctx):
    """Mái che đuôi đỏ-vàng trên hai cột; mặt dưới tối, đèn lồng treo dưới."""
    for x in (-220, -90):
        _seg(ctx, (x, -84), (x, -190), 4, THAI_DARK)
    _cast(ctx, [(-240, -190), (-70, -190), (-56, -202), (-254, -202)], SHADOW_DX, 10, 0.20)
    _poly(ctx, [(-240, -190), (-70, -190), (-56, -202), (-254, -202)], THAI_RED, lw=2)
    _poly(ctx, [(-240, -190), (-70, -190), (-70, -184), (-240, -184)], shade(THAI_RED, 0.6), lw=0)
    _seg(ctx, (-254, -203), (-56, -203), 3, LIGHT_RGB, outline=False)
    _seg(ctx, (-244, -194), (-66, -194), 3, THAI_GOLD)
    for x in (-225, -180, -120, -80):
        _seg(ctx, (x, -190), (x, -180), 1.5, THAI_DARK, outline=False)
        _circle(ctx, x, -176, 4.5, THAI_GOLD, lw=1.2)
        _circle(ctx, x - 1.5, -178, 1.5, LIGHT_RGB, outline=False)


def _mast_flag(ctx, ph, state):
    broken = state == "broken"
    top_y = -250 if broken else -340
    top_x = MAST_X
    _seg(ctx, (MAST_X, DECK_Y), (top_x, top_y), 5, THAI_DARK)
    if broken:
        _seg(ctx, (top_x, top_y), (top_x - 26, top_y - 14), 4, THAI_DARK)
        top_y += 10
    x0, y0 = top_x, top_y
    w = 6 * math.sin(TAU * ph)
    ctx.move_to(x0, y0)
    ctx.curve_to(x0 + 20, y0 + w, x0 + 40, y0 - w, x0 + 62, y0 + w)
    ctx.line_to(x0 + 62, y0 + 42 + w)
    ctx.curve_to(x0 + 40, y0 + 42 - w, x0 + 20, y0 + 42 + w, x0, y0 + 42)
    ctx.close_path()
    _fill(ctx, THAI_RED)
    ctx.fill_preserve()
    ctx.set_line_width(1.5)
    _fill(ctx, OUTLINE)
    ctx.stroke()
    ctx.arc(x0 + 30, y0 + 21 + w * 0.5, 8, 0, TAU)
    ctx.set_line_width(3)
    _fill(ctx, THAI_GOLD)
    ctx.stroke()


def _water_front(ctx, ph, k):
    """Lớp nước phía trước: trong suốt hơn, đậm dần xuống sâu."""
    wy = -6 - 30 * k
    pts = []
    x = -380
    while x <= 380:
        pts.append((x, wy + 2.5 * math.sin(x * 0.03 + TAU * ph)))
        x += 40
    pts += [(380, 60), (-380, 60)]
    g = cairo.LinearGradient(0, wy, 0, 60)
    g.add_color_stop_rgba(0.0, WATER_LT[0], WATER_LT[1], WATER_LT[2], 0.55)
    g.add_color_stop_rgba(0.3, WATER[0], WATER[1], WATER[2], 0.78)
    g.add_color_stop_rgba(1.0, 0.05, 0.14, 0.20, 0.9)
    _path(ctx, pts)
    ctx.set_source(g)
    ctx.fill()
    for i in range(6):
        xx = -340 + i * 120 + 30 * math.sin(TAU * ph + i)
        _seg(ctx, (xx, wy + 8), (xx + 40, wy + 9), 1.5, WATER_LT, outline=False)


def _fire(ctx, ph):
    """Lửa trên boong và khói bốc lên khi thuyền cháy; khói có bóng đổ nhẹ."""
    for i, x in enumerate((-120, -30, 60, 150)):
        h = 30 + 12 * math.sin(TAU * ph + i)
        _circle(ctx, x, DECK_Y - h * 0.5, 14, (1.0, 0.55, 0.12), outline=False)
        _circle(ctx, x + 2, DECK_Y - h * 0.6, 8, (1.0, 0.85, 0.30), outline=False)
        _circle(ctx, x, DECK_Y - h, 5, LIGHT_RGB, outline=False)
        for j in range(2):
            t = (ph + i * 0.25 + j * 0.5) % 1.0
            _circle(ctx, x + SHADOW_DX * 0.2 + 10 * math.sin(TAU * t), DECK_Y - 60 - 120 * t, 10 + 16 * t,
                    (0.12, 0.11, 0.10), outline=False)
            _circle(ctx, x + 10 * math.sin(TAU * t), DECK_Y - 60 - 120 * t, 10 + 16 * t,
                    (0.25, 0.23, 0.22), outline=False)


def _bubbles(ctx, ph):
    for i in range(5):
        t = (ph + i * 0.2) % 1.0
        _circle(ctx, -160 + i * 80 + 6 * math.sin(TAU * t), 10 - 60 * t, 3 + 2 * (1 - t),
                (0.85, 0.92, 0.95), outline=False)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ thuyền chiến Xiêm.
    anim: idle | row | sink. ph: pha trong [0, 1). state: normal | burning | broken.
    Gốc tọa độ = điểm giữa mặt nước; thuyền hướng mũi sang phải."""
    k = ph if anim == "sink" else 0.0
    rowing = anim == "row"
    ctx.save()
    _shadow(ctx, k)
    ctx.save()
    tilt = -5 * k + (-4 if state == "broken" else 0)
    ctx.translate(0, 55 * k)
    ctx.rotate(math.radians(tilt))
    _stern(ctx)
    _hull(ctx, k, state)
    _deck(ctx)
    _naga_bow(ctx)
    _shields(ctx)
    _drum(ctx)
    _gong(ctx)
    _crew(ctx, kit, ph, rowing)
    _canopy(ctx)
    _mast_flag(ctx, ph, state)
    _oars(ctx, ph, rowing)
    if state == "burning":
        _fire(ctx, ph)
    if anim == "sink":
        _bubbles(ctx, ph)
    _water_front(ctx, ph, k)
    ctx.restore()
    ctx.restore()
