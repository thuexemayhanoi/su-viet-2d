# -*- coding: utf-8 -*-
"""CV17 - Lâu thuyền phương Bắc (thuyền lầu ba tầng, buồm và cờ phương Bắc).

Gốc tọa độ = đường nước giữa thân thuyền. Đơn vị: 100 = 1,8 m. Mũi thuyền hướng sang phải.
Cờ và buồm dùng bảng màu phương Bắc cố định, không có chữ trên trang phục hay cờ.
Ánh sáng: một nguồn sáng từ phía trên bên trái. Bóng đổ lệch sang phải, bóng cột buồm
đi theo hướng sáng, đèn lồng treo trên cột rọi xuống boong, bóng thân xoay cùng thân khi nghiêng.
Chỉ dùng math, random.Random(seed), cairo và engine.rig."""
import math
import random
import cairo
from engine.rig import _seg, _poly, _circle, draw_human, shade, mix, OUTLINE

TAU = math.tau

META = {"id": "CV17", "ten": "Lâu thuyền phương Bắc", "length_m": 19.0, "kind": "vehicle"}

# ---------------------------------------------------------------- bảng màu
WOOD = (0.42, 0.28, 0.16)
WOOD_LIT = (0.55, 0.39, 0.23)
WOOD_DK = shade(WOOD, 0.62)
WALL = (0.63, 0.45, 0.28)
WALL_EDGE = mix(WALL, (1.0, 0.95, 0.85), 0.35)
ROOF = (0.20, 0.19, 0.20)
SAIL = (0.82, 0.74, 0.56)
WATER = (0.22, 0.42, 0.52)
N_FLAG = (0.55, 0.14, 0.10)
N_TRIM = (0.86, 0.68, 0.26)
CHAR = (0.10, 0.07, 0.05)
IRON = (0.20, 0.20, 0.22)
LANTERN = (0.80, 0.14, 0.10)
WARM = (1.0, 0.72, 0.36)
SHADOW = (0.02, 0.02, 0.03)
WIN_DARK = (0.13, 0.09, 0.06)

NORTH_KIT = {"mu": "han_cap", "mau_ao": "#3B4A6B", "mau_giap": "#4A4036", "mau_vien": "#C9A227",
             "mau_da": "#D9A679", "mau_co": "#7A2E22", "khien": "rattan_round"}

# ---------------------------------------------------------------- hình học
HULL = [(-500, -92), (440, -92), (545, -118), (505, -40), (420, 8), (-470, 8), (-500, -30)]
TIERS = [(-60, -92, 520, 78), (-60, -196, 380, 66), (-60, -286, 240, 54)]
ROOF_H = [26, 24, 22]
RAIL_X = list(range(-480, 431, 45))
CREW = [(-455, "spear", 0.00), (-405, "crossbow", 0.20), (252, "spear", 0.45), (320, "archer", 0.70)]
FIRE = [(-250, -230, 22), (-120, -300, 20), (-20, -200, 18), (90, -250, 22),
        (30, -340, 16), (-330, -250, 14), (395, -230, 14)]
CRATES = [(-300, 46, 36, 2), (-246, 40, 30, 1), (160, 44, 34, 2)]
BARRELS = [(-200, 22, 34), (-176, 22, 34), (120, 22, 34)]
# đèn lồng: (x, y_đèn) treo trên cột cao từ boong
LANTERNS = [(-300, -160), (-60, -176), (180, -150), (-180, -132)]
MAST_X = (-420, 400)

_RNG = random.Random(17)
SMOKE = [(_RNG.uniform(-200.0, 150.0), _RNG.random()) for _ in range(8)]
RIPPLE = [(_RNG.uniform(-480.0, 380.0), _RNG.uniform(14.0, 52.0), _RNG.uniform(40.0, 110.0)) for _ in range(7)]


# ---------------------------------------------------------------- tiện ích
def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _alpha_poly(ctx, pts, rgb, a):
    _path(ctx, pts)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.fill()


def _motion(anim, ph):
    """Trả về (góc nghiêng độ, độ nhấp nhô, độ chìm)."""
    s = math.sin(TAU * ph)
    if anim == "drift":
        return 1.8 * s, 3.0 * s, 0.0
    if anim == "list":
        t = min(1.0, ph * 1.25)
        return 9.0 * (1 - math.cos(math.pi * t)) / 2, 0.0, 0.0
    if anim == "sink":
        return 4.0 * ph, 0.0, 120.0 * ph
    if anim == "stuck":
        return 2.2 * s, 1.5 * s, 0.0
    return 1.0 * s, 2.0 * s, 0.0


def _soft_ellipse(ctx, cx, cy, rx, ry, rgb, a_center, a_edge=0.0):
    """Ellipse mờ dần từ tâm ra mép bằng gradient tỏa tròn."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
    g.add_color_stop_rgba(0.0, rgb[0], rgb[1], rgb[2], a_center)
    g.add_color_stop_rgba(0.7, rgb[0], rgb[1], rgb[2], a_center * 0.6)
    g.add_color_stop_rgba(1.0, rgb[0], rgb[1], rgb[2], a_edge)
    ctx.set_source(g)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.fill()
    ctx.restore()


def _shadow(ctx, sink, ang):
    """Bóng đổ trên mặt nước: bóng tiếp xúc dưới đáy và bóng xa lệch phải."""
    a = max(0.0, 0.5 * (1 - sink / 160.0))
    ctx.save()
    ctx.translate(0, sink)
    ctx.rotate(math.radians(ang * 0.3))
    _soft_ellipse(ctx, 50, 10, 360, 20, SHADOW, a)
    _soft_ellipse(ctx, -10, 8, 470, 14, SHADOW, 0.55 * a)
    ctx.restore()


def _stakes(ctx):
    for x, h in ((-528, 170), (575, 150)):
        _seg(ctx, (x, 60), (x, -h), 12, WOOD_DK)
        _seg(ctx, (x - 2, -h + 6), (x - 2, -h + 30), 3, WOOD_LIT, outline=False)
        _poly(ctx, [(x - 6, -h), (x + 6, -h), (x, -h - 12)], WOOD_DK, lw=1.2)


def _water(ctx, ph):
    """Nước: vùng nước tỏa tròn, chỉ phủ mép dưới thân, và gợn sóng trôi chậm."""
    _soft_ellipse(ctx, 0, 24, 600, 52, WATER, 0.55, 0.0)
    ctx.save()
    ctx.set_line_cap(1)
    for i, (x0, y0, ln) in enumerate(RIPPLE):
        k = (ph + i / len(RIPPLE)) % 1.0
        x = x0 + 60 * k
        fade = math.sin(math.pi * k)
        ctx.move_to(x, y0)
        ctx.line_to(x + ln * 0.5, y0)
        ctx.set_line_width(2)
        ctx.set_source_rgba(0.85, 0.95, 1.0, 0.45 * fade)
        ctx.stroke()
    ctx.restore()


# ---------------------------------------------------------------- thân
def _hull_body(ctx, state):
    ctx.save()
    _path(ctx, HULL)
    ctx.clip()
    ctx.set_source_rgb(*WOOD)
    ctx.paint()
    _poly(ctx, [(-520, -40), (530, -40), (530, 20), (-520, 20)], shade(WOOD, 0.72), outline=False)
    # gradient sáng từ trên (nguồn sáng trên-trái) xuống tối ở đáy
    g = cairo.LinearGradient(0, -92, 0, 8)
    g.add_color_stop_rgba(0.0, 1.0, 0.92, 0.75, 0.22)
    g.add_color_stop_rgba(0.45, 0.0, 0.0, 0.0, 0.0)
    g.add_color_stop_rgba(1.0, 0.02, 0.02, 0.03, 0.42)
    _path(ctx, HULL)
    ctx.set_source(g)
    ctx.fill()
    _seg(ctx, (-495, -89), (440, -89), 4, WOOD_LIT, outline=False)
    _seg(ctx, (-495, -86), (-120, -86), 2, mix(WOOD_LIT, (1, 1, 0.9), 0.4), outline=False)
    for y in (-74, -58, -26):
        _seg(ctx, (-495, y), (420, y), 1.3, WOOD_DK, outline=False)
    for x in range(-440, 420, 90):
        _seg(ctx, (x, -36), (x + 30, -36), 1.2, WOOD_DK, outline=False)
    if state == "burning":
        _poly(ctx, [(-520, -60), (530, -60), (530, 20), (-520, 20)], CHAR, outline=False)
    ctx.restore()
    ctx.save()
    _path(ctx, HULL)
    ctx.set_line_width(2.6)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke()
    ctx.restore()
    if state == "broken":
        _poly(ctx, [(-90, -62), (-40, -66), (-30, -30), (-80, -24)], (0.07, 0.04, 0.03), lw=1.5)
        _seg(ctx, (-88, -64), (-70, -40), 3, WOOD_LIT)
        _seg(ctx, (-40, -64), (-52, -36), 2.5, WOOD_LIT)


def _oar_ports(ctx):
    for x in range(-430, 400, 110):
        _poly(ctx, [(x, -66), (x + 16, -66), (x + 16, -50), (x, -50)], (0.08, 0.05, 0.03), lw=1)
        _seg(ctx, (x + 8, -52), (x - 34, -24), 3, WOOD_LIT)


def _railing(ctx):
    _seg(ctx, (-485, -108), (432, -108), 3.5, WOOD_LIT)
    for x in RAIL_X:
        _seg(ctx, (x, -92), (x, -108), 2.5, WOOD)


# ---------------------------------------------------------------- đạo cụ boong
def _crate(ctx, x, w, h, stack):
    for k in range(stack):
        bx, by = x, -92 - h * (k + 1)
        _poly(ctx, [(bx, by), (bx + w, by), (bx + w, by + h), (bx, by + h)], WOOD_LIT, lw=1.6)
        _poly(ctx, [(bx + w * 0.72, by), (bx + w, by), (bx + w, by + h), (bx + w * 0.72, by + h)],
              shade(WOOD_LIT, 0.62), outline=False)
        _seg(ctx, (bx + 3, by + h * 0.5), (bx + w - 3, by + h * 0.5), 1.4, WOOD_DK, outline=False)
        _seg(ctx, (bx + 4, by + 3), (bx + 4, by + h - 3), 1.2, mix(WOOD_LIT, (1, 1, 0.9), 0.4), outline=False)


def _barrel(ctx, x, w, h):
    base = -92
    _poly(ctx, [(x, base - h), (x + w, base - h), (x + w, base), (x, base)], shade(WOOD, 1.1), lw=1.6)
    _poly(ctx, [(x + w * 0.7, base - h), (x + w, base - h), (x + w, base), (x + w * 0.7, base)],
          shade(WOOD, 0.7), outline=False)
    for hy in (base - h * 0.2, base - h * 0.8):
        _seg(ctx, (x, hy), (x + w, hy), 2, IRON, outline=False)


def _spear_rack(ctx, x):
    """Giá giáo dựng sát mạn: hai cọc và ba ngọn giáo nghiêng."""
    _seg(ctx, (x, -92), (x, -128), 3, WOOD_DK)
    _seg(ctx, (x + 26, -92), (x + 26, -128), 3, WOOD_DK)
    for i in range(3):
        bx = x + 4 + i * 8
        _seg(ctx, (bx, -92), (bx + 14, -150), 2, WOOD_LIT, outline=False)
        _poly(ctx, [(bx + 12, -150), (bx + 16, -150), (bx + 14, -158)], IRON, lw=0.8)


def _shield_rack(ctx, x):
    for i in range(3):
        _circle(ctx, x + 12 + i * 14, -106, 8, (0.55, 0.42, 0.22), lw=1.2)
        _circle(ctx, x + 12 + i * 14, -106, 2.5, N_TRIM, outline=False)


def _sandbags(ctx, x):
    for dx, dy in ((0, 0), (14, 0), (7, -8)):
        _circle(ctx, x + dx, -98 + dy, 7, (0.62, 0.55, 0.36), lw=1.2)


def _cannon(ctx, x, y):
    _seg(ctx, (x - 14, y - 4), (x + 30, y - 6), 9, IRON)
    _circle(ctx, x - 4, y + 2, 7, WOOD_DK, lw=1.5)
    _seg(ctx, (x + 30, y - 6), (x + 36, y - 6), 5, (0.12, 0.12, 0.13), outline=False)
    _poly(ctx, [(x - 16, y + 4), (x + 12, y + 4), (x + 8, y + 12), (x - 12, y + 12)], WOOD_DK, lw=1.2)


def _drum(ctx, x, y):
    _poly(ctx, [(x - 9, y), (x + 9, y), (x + 9, y + 14), (x - 9, y + 14)], (0.55, 0.12, 0.08), lw=1.5)
    _circle(ctx, x, y, 9, (0.85, 0.72, 0.45), lw=1.2)
    _seg(ctx, (x - 9, y + 5), (x + 9, y + 5), 1.2, N_TRIM, outline=False)


def _rope_coil(ctx, x, y):
    _circle(ctx, x, y, 8, (0.60, 0.50, 0.30), lw=1.2)
    for r in (5, 2.5):
        ctx.arc(x, y, r, 0, TAU)
        ctx.set_line_width(1)
        ctx.set_source_rgb(0.35, 0.28, 0.16)
        ctx.stroke()


def _lantern(ctx, x, y, ph, i):
    """Đèn lồng treo trên cột gỗ cắm xuống boong (không lơ lửng)."""
    _seg(ctx, (x, -92), (x, y - 14), 3, WOOD_DK)
    _seg(ctx, (x - 10, y - 14), (x + 10, y - 14), 2, WOOD_DK)
    glow = 0.30 + 0.08 * math.sin(TAU * ph + i)
    _soft_ellipse(ctx, x, y + 8, 24, 24, WARM, glow)
    _poly(ctx, [(x - 6, y + 2), (x + 6, y + 2), (x + 7, y + 14), (x - 7, y + 14)], LANTERN, lw=1.2)
    _seg(ctx, (x - 5, y + 8), (x + 5, y + 8), 1, N_TRIM, outline=False)


def _lamp_spill(ctx, ph):
    """Ánh đèn lồng rọi xuống boong: vệt sáng ấm, trải dưới mỗi đèn."""
    for i, (x, y) in enumerate(LANTERNS):
        a = 0.16 + 0.04 * math.sin(TAU * ph + i)
        _soft_ellipse(ctx, x + 10, -96, 64, 10, WARM, a)


def _deck_props(ctx, ph):
    _lamp_spill(ctx, ph)
    for x, w, h, n in CRATES:
        _crate(ctx, x, w, h, n)
    for x, w, h in BARRELS:
        _barrel(ctx, x, w, h)
    _spear_rack(ctx, -120)
    _shield_rack(ctx, -90)
    _sandbags(ctx, 40)
    _drum(ctx, 230, -92)
    _rope_coil(ctx, -40, -100)
    _rope_coil(ctx, 300, -100)
    _cannon(ctx, 452, -100)
    for i, (x, y) in enumerate(LANTERNS):
        _lantern(ctx, x, y, ph, i)


# ---------------------------------------------------------------- nội thất khoang
def _cabin_interior(ctx, x0, x1, top, bottom, ph):
    """Nội thất ấm trong khoang: bàn gỗ, bình trà, ánh đèn. Vẽ sau nền cửa tối."""
    tbl_y = bottom - 14
    _seg(ctx, (x0 + 3, tbl_y), (x1 - 3, tbl_y), 3, WOOD_DK, outline=False)
    _poly(ctx, [(x0 + 7, tbl_y), (x0 + 11, tbl_y), (x0 + 10, bottom - 2), (x0 + 8, bottom - 2)],
          WOOD_DK, outline=False)
    _poly(ctx, [(x1 - 12, tbl_y - 5), (x1 - 8, tbl_y - 5), (x1 - 7, tbl_y), (x1 - 13, tbl_y)],
          (0.55, 0.42, 0.20), outline=False)
    _circle(ctx, x1 - 10, tbl_y - 7, 2.2, N_TRIM, outline=False)
    _soft_ellipse(ctx, (x0 + x1) / 2, top + (bottom - top) * 0.5, 22, 18, WARM,
                  0.30 + 0.06 * math.sin(TAU * ph))


def _tier(ctx, cx, bottom, w, h, burning, ph):
    top = bottom - h
    x0, x1 = cx - w / 2, cx + w / 2
    _poly(ctx, [(x0, top), (x1, top), (x1, bottom), (x0, bottom)], WALL, lw=2.2)
    sw = w * 0.22
    _poly(ctx, [(x1 - sw, top), (x1, top), (x1, bottom), (x1 - sw, bottom)], shade(WALL, 0.66), outline=False)
    _seg(ctx, (x0 + 3, top + 6), (x0 + 3, bottom - 4), 3, WALL_EDGE, outline=False)
    ctx.rectangle(x0, top, w, 9)
    ctx.set_source_rgba(0.05, 0.03, 0.02, 0.38)
    ctx.fill()
    n = max(2, int(w // 120))
    for i in range(n):
        wx = x0 + w * (i + 0.5) / n - 14
        wy = top + h * 0.28
        # 1) nền cửa tối (đặc)  2) nội thất ấm  3) viền khung
        _poly(ctx, [(wx, wy), (wx + 28, wy), (wx + 28, wy + 30), (wx, wy + 30)],
              WIN_DARK, outline=False)
        _cabin_interior(ctx, wx, wx + 28, wy, wy + 30, ph + i * 0.17)
        _seg(ctx, (wx + 14, wy), (wx + 14, wy + 30), 1.5, WOOD_DK, outline=False)
        _seg(ctx, (wx, wy + 15), (wx + 28, wy + 15), 1.5, WOOD_DK, outline=False)
        ctx.rectangle(wx, wy, 28, 30)
        ctx.set_line_width(1.5)
        ctx.set_source_rgb(*OUTLINE)
        ctx.stroke()
    if burning:
        ctx.rectangle(x0, top + h * 0.55, w, h * 0.45)
        ctx.set_source_rgba(CHAR[0], CHAR[1], CHAR[2], 0.5)
        ctx.fill()


def _roof(ctx, cx, yb, w, h, burning):
    def P(dx, dy):
        return (cx + dx, yb + dy)
    pts = [P(-w / 2 - 46, -14), P(-w / 2 - 30, 0), P(w / 2 + 30, 0), P(w / 2 + 46, -14),
           P(w / 2 - 20, -h), P(-w / 2 + 20, -h)]
    _poly(ctx, pts, ROOF, lw=2.2)
    _poly(ctx, [P(w * 0.1, -h), P(w / 2 - 20, -h), P(w / 2 + 46, -14), P(w / 2 + 30, 0), P(w * 0.1, 0)],
          shade(ROOF, 0.55), outline=False)
    _seg(ctx, P(-w / 2 - 30, -12), P(-w / 2 + 20, -h + 2), 2, mix(ROOF, (1, 1, 1), 0.25), outline=False)
    for k in range(1, 4):
        _seg(ctx, P(-w / 2 + 10, -h * k / 4), P(w / 2 - 10, -h * k / 4), 1.2, shade(ROOF, 0.6), outline=False)
    _seg(ctx, P(-w / 2 + 20, -h), P(w / 2 - 20, -h), 3.5, (0.12, 0.11, 0.11), outline=False)
    if burning:
        ctx.rectangle(cx - w / 2 - 40, yb - h - 2, w + 80, 6)
        ctx.set_source_rgba(CHAR[0], CHAR[1], CHAR[2], 0.4)
        ctx.fill()


# ---------------------------------------------------------------- buồm, cờ, bóng cột
def _mast(ctx, mx, top):
    _seg(ctx, (mx, -92), (mx, top), 5, WOOD)


def _mast_shadow(ctx, mx, top, yard_y, w):
    """Bóng cột và buồm đổ xuống boong theo hướng sáng trên-trái: lệch phải, đậm hơn gần chân cột."""
    a = 0.38
    _alpha_poly(ctx, [(mx + 3, -92), (mx + 9, -92), (mx + 34, -90), (mx + 28, -86)], SHADOW, a)
    span = w * 0.55
    _alpha_poly(ctx, [(mx + 8, -92), (mx + 16, -92), (mx + 16 + span, -92), (mx + span, -92)], SHADOW, a * 0.8)
    _alpha_poly(ctx, [(mx + 14, -92), (mx + 40, -92), (mx + 40 + span * 0.8, -84), (mx + 20, -84)], SHADOW, a * 0.5)


def _sail(ctx, mx, yard, bottom, w):
    _seg(ctx, (mx - w / 2 - 10, yard), (mx + w / 2 + 10, yard), 5, WOOD)
    _poly(ctx, [(mx - w / 2, yard), (mx + w / 2, yard), (mx + w / 2 + 6, bottom), (mx - w / 2 + 6, bottom)], SAIL, lw=2)
    _poly(ctx, [(mx + w * 0.1, yard), (mx + w / 2, yard), (mx + w / 2 + 6, bottom), (mx + w * 0.1, bottom)],
          shade(SAIL, 0.72), outline=False)
    _seg(ctx, (mx - w / 2 + 4, yard + 4), (mx - w / 2 + 4, bottom - 4), 3, mix(SAIL, (1, 1, 1), 0.35), outline=False)
    for k in range(1, 4):
        y = yard + (bottom - yard) * k / 4
        _seg(ctx, (mx - w / 2 + 4, y), (mx + w / 2 + 2, y + 2), 1.5, shade(SAIL, 0.6), outline=False)


def _flag(ctx, x, top, ph):
    w = math.sin(TAU * ph) * 6
    ctx.move_to(x, top)
    ctx.curve_to(x - 20, top + w, x - 36, top - w, x - 52, top + w)
    ctx.line_to(x - 52, top + 30 + w)
    ctx.curve_to(x - 36, top + 30 - w, x - 20, top + 30 + w, x, top + 26)
    ctx.close_path()
    ctx.set_source_rgb(*N_FLAG)
    ctx.fill_preserve()
    ctx.set_line_width(1.5)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke()
    _seg(ctx, (x - 52, top + 30 + w), (x - 2, top + 26), 2.5, N_TRIM, outline=False)


# ---------------------------------------------------------------- lửa, khói
def _fire(ctx, ph):
    for i, (fx, fy, s) in enumerate(FIRE):
        r = s * (0.8 + 0.2 * math.sin(TAU * ph + i * 1.3))
        y = fy - 4 * math.sin(TAU * ph * 2 + i)
        ctx.arc(fx, y, r, 0, TAU)
        ctx.set_source_rgb(*mix((1.0, 0.45, 0.10), (0.85, 0.15, 0.05), (i % 3) / 2.0))
        ctx.fill()
        ctx.arc(fx, y + 3, r * 0.55, 0, TAU)
        ctx.set_source_rgb(1.0, 0.85, 0.35)
        ctx.fill()
        _soft_ellipse(ctx, fx, fy, r * 2.4, r * 2.0, (1.0, 0.5, 0.15), 0.22)


def _smoke(ctx, ph):
    for sx, phase in SMOKE:
        f = (ph + phase) % 1.0
        x = sx + 25 * f
        y = -330 - 170 * f
        r = 16 + 40 * f
        ctx.arc(x, y, r, 0, TAU)
        ctx.set_source_rgba(0.22, 0.20, 0.19, 0.5 * (1 - f))
        ctx.fill()


# ---------------------------------------------------------------- thân thuyền đầy đủ
def _body(ctx, ph, state):
    burning = state == "burning"
    broken = state == "broken"
    _hull_body(ctx, state)
    _oar_ports(ctx)
    _railing(ctx)
    _deck_props(ctx, ph)
    _mast(ctx, MAST_X[0], -400)
    _mast_shadow(ctx, MAST_X[0], -400, -330, 150)
    _sail(ctx, MAST_X[0], -330, -190, 150)
    if broken:
        _mast(ctx, MAST_X[1], -250)
        _seg(ctx, (MAST_X[1], -250), (MAST_X[1] + 10, -268), 3, WOOD, outline=False)
    else:
        _mast(ctx, MAST_X[1], -390)
        _mast_shadow(ctx, MAST_X[1], -390, -300, 130)
        _sail(ctx, MAST_X[1], -300, -180, 130)
    for i, (cx, bottom, w, h) in enumerate(TIERS):
        if broken and i == 2:
            continue
        _tier(ctx, cx, bottom, w, h, burning, ph)
        _roof(ctx, cx, bottom - h, w, ROOF_H[i], burning)
    for x, unit, off in CREW:
        ctx.save()
        ctx.translate(x, -92)
        draw_human(ctx, NORTH_KIT, unit, "idle", (ph + off) % 1.0, 0.7)
        ctx.restore()
    _flag(ctx, MAST_X[0], -400, ph)
    if not broken:
        _flag(ctx, MAST_X[1], -390, ph + 0.25)
    if burning:
        _fire(ctx, ph)
        _smoke(ctx, ph)


# ---------------------------------------------------------------- hàm chính
def draw(ctx, kit=None, anim="idle", ph=0.0, state="normal"):
    """Vẽ lâu thuyền phương Bắc. Gốc = đường nước giữa thân, hướng mũi sang phải.
    anim: idle | drift | list | sink | stuck. state: normal | burning | broken.
    kit không dùng cho màu thuyền (bảng màu phương Bắc cố định); giữ tham số để đồng bộ API."""
    ph = ph % 1.0
    ang, bob, sink = _motion(anim, ph)
    ctx.save()
    _shadow(ctx, sink, ang)
    if anim == "stuck":
        _stakes(ctx)
    ctx.save()
    ctx.translate(0, bob + sink)
    ctx.rotate(math.radians(ang))
    _body(ctx, ph, state)
    ctx.restore()
    _water(ctx, ph)
    ctx.restore()
