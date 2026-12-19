# -*- coding: utf-8 -*-
"""V29 – Máy bắn đá (catapult), đạo cụ công thành kiểu tời kéo, vẽ bằng cairo.

Gốc tọa độ = điểm chạm đất giữa hai bánh xe, máy hướng sang phải.
100 đơn vị = 1,8 m. Ánh sáng: một nguồn chính ở trên-trái (buổi chiều),
nên mặt tối quay xuống-phải, bóng đổ hướng sang phải và nằm trên mặt đất.
Không đọc file, không mạng, không random toàn cục."""
import math
import random

from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix, draw_human

META = {"id": "V29", "ten": "Máy bắn đá", "length_m": 4.5, "kind": "vehicle"}

TAU = math.tau
WOOD = (0.44, 0.30, 0.17)
WOOD_DK = (0.27, 0.18, 0.10)
ROPE = (0.80, 0.72, 0.52)
STONE = (0.46, 0.45, 0.43)
SACK = (0.72, 0.62, 0.42)
SHADOW = (0.05, 0.03, 0.02)
OUTLINE_C = (0.10, 0.07, 0.05)
IRON_HI = (0.92, 0.92, 0.90)
LIGHT_DIR = (-0.45, -0.89)          # hướng ánh sáng (từ vật tới nguồn): trên-trái

PIVOT = (-25.0, -200.0)             # trục ném trên giá chữ A
LT, LS = 190.0, 60.0                # chiều dài đầu ném / đầu đối trọng
WINCH = (-70.0, -112.0)             # tang tời
WHEEL_R = 42.0


def _rgba(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _dir(d):
    """hướng từ trục: 0° = thẳng lên, dương = về phía trước (phải)."""
    a = math.radians(d)
    return (math.sin(a), -math.cos(a))


def _ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def _angle(anim, ph, broken):
    if broken:
        return -168.0
    if anim == "wind":
        return -145.0 + 60.0 * _ease(ph / 0.9)
    if anim in ("fire", "attack"):
        if ph < 0.55:
            return -145.0 + 60.0 * _ease(ph / 0.55)
        if ph < 0.68:
            t = (ph - 0.55) / 0.13
            return -85.0 + 130.0 * t * t
        if ph < 0.9:
            return 45.0
        return 45.0 - 190.0 * _ease((ph - 0.9) / 0.1)
    return -145.0  # idle / load: tay ném kéo xuống sau, đá nằm trong túi


# ---------------------------------------------------------------- bóng đổ
def _ground_shadow(ctx, p, q, w, a=0.3):
    """bóng đoạn p-q chiếu xuống mặt đất theo hướng sáng (lệch sang phải)."""
    k = 0.45
    g1 = (p[0] + k * max(0.0, -p[1]), 0.0)
    g2 = (q[0] + k * max(0.0, -q[1]), 0.0)
    ctx.set_line_cap(1)
    ctx.set_line_width(w)
    _rgba(ctx, SHADOW, a)
    ctx.move_to(*g1)
    ctx.line_to(*g2)
    ctx.stroke()


def _contact_shadow(ctx, x, y, rx, ry, a=0.38):
    """bóng tiếp xúc mềm dưới vật, lệch sang phải."""
    ctx.save()
    _rgba(ctx, SHADOW, a)
    ctx.translate(x + 0.35 * rx, y)
    ctx.scale(1.0, ry / max(rx, 1e-6))
    ctx.arc(0, 0, rx, 0, TAU)
    ctx.restore()
    ctx.fill()


def _ao(ctx, x, y, r, a=0.30):
    """tối tiếp giáp (ambient occlusion) tại chỗ gỗ gặp gỗ/bánh xe."""
    ctx.save()
    _rgba(ctx, SHADOW, a)
    ctx.translate(x, y)
    ctx.scale(1.0, 0.7)
    ctx.arc(0, 0, r, 0, TAU)
    ctx.restore()
    ctx.fill()


# ---------------------------------------------------------------- vật liệu có khối
def _lit(ctx, p, q, w, col, outline=True):
    """thanh gỗ: mặt tối bên dưới-phải, dải sáng lệch về phía nguồn sáng."""
    _seg(ctx, p, q, w, shade(col, 0.56), outline=outline)
    mid = mix(col, (1.0, 0.92, 0.78), 0.26)
    ox, oy = LIGHT_DIR[0] * w * 0.22, LIGHT_DIR[1] * w * 0.22
    _seg(ctx, (p[0] + ox, p[1] + oy), (q[0] + ox, q[1] + oy), max(1.0, w * 0.5), mid, outline=False)
    hl = mix(col, (1.0, 0.97, 0.9), 0.55)
    _seg(ctx, (p[0] + ox * 1.6, p[1] + oy * 1.6), (q[0] + ox * 1.6, q[1] + oy * 1.6),
         max(0.8, w * 0.14), hl, outline=False)


def _bolt(ctx, x, y, r=2.4):
    """đinh sắt/bu-lông: đĩa kim loại có điểm sáng trên-trái."""
    _circle(ctx, x, y, r, (0.30, 0.28, 0.26), lw=1.0)
    _circle(ctx, x + LIGHT_DIR[0] * r * 0.35, y + LIGHT_DIR[1] * r * 0.35, r * 0.45, IRON_HI, outline=False)


def _shaded_disc(ctx, x, y, r, col, lw=2.0):
    """đĩa tròn: nửa tối dưới-phải, nửa sáng trên-trái (clip theo đường tròn)."""
    _circle(ctx, x, y, r, shade(col, 0.58), lw=lw)
    ctx.save()
    ctx.arc(x, y, r, 0, TAU)
    ctx.clip()
    ctx.arc(x + LIGHT_DIR[0] * r * 0.25, y + LIGHT_DIR[1] * r * 0.25, r * 0.84, 0, TAU)
    _rgba(ctx, mix(col, (1.0, 0.95, 0.85), 0.24))
    ctx.fill()
    ctx.restore()
    ctx.arc(x, y, r, 0, TAU)
    ctx.set_line_width(lw)
    _rgba(ctx, OUTLINE_C)
    ctx.stroke()


def _wheel(ctx, c, rot, band, broken=False):
    x, y = c
    R = WHEEL_R
    # bóng tiếp xúc nằm trên MẶT ĐẤT (y = 0), dưới tâm bánh
    _contact_shadow(ctx, x, 0.0, R * 1.05, 6.0, 0.45)
    _shaded_disc(ctx, x, y, R, WOOD, lw=2.5)
    # mép sắt: cung sáng trên-trái rõ, cung tối dưới-phải
    ctx.arc(x, y, R - 3, math.pi * 1.05, math.pi * 1.95)
    ctx.set_line_width(3.2)
    _rgba(ctx, shade(band, 0.72))
    ctx.stroke()
    ctx.arc(x, y, R - 3, math.pi * 1.1, math.pi * 1.5)
    ctx.set_line_width(2.2)
    _rgba(ctx, mix(band, (1, 1, 1), 0.45))
    ctx.stroke()
    _circle(ctx, x, y, R - 7, shade(WOOD, 0.9), outline=False)
    spokes = 4 if broken else 6
    for i in range(spokes):
        a = rot + TAU * i / spokes
        p = (x + (R - 7) * math.cos(a), y + (R - 7) * math.sin(a))
        _seg(ctx, c, p, 4, WOOD_DK, outline=False)
        q = (x + (R - 7) * math.cos(a + 0.5) * 0.98, y + (R - 7) * math.sin(a + 0.5) * 0.98)
        _seg(ctx, c, q, 1.0, mix(WOOD, (1, 0.9, 0.7), 0.35), outline=False)
    _shaded_disc(ctx, x, y, 5, mix(WOOD, (0.7, 0.6, 0.4), 0.3), lw=1.5)


def _rock(ctx, x, y, r=8.0):
    _circle(ctx, x, y, r, shade(STONE, 0.6), lw=1.5)
    ctx.save()
    ctx.arc(x, y, r, 0, TAU)
    ctx.clip()
    ctx.arc(x - 0.25 * r, y - 0.25 * r, r * 0.84, 0, TAU)
    _rgba(ctx, mix(STONE, (1, 1, 1), 0.08))
    ctx.fill()
    ctx.restore()
    _circle(ctx, x - 0.38 * r, y - 0.38 * r, r * 0.28, mix(STONE, (1, 1, 1), 0.5), outline=False)


def _stone_pile(ctx):
    """kho đá: bao vải có khối sáng-tối, dây buộc miệng và đá lăn ra ngoài."""
    _contact_shadow(ctx, 150, 0, 46, 6, 0.36)
    # bao vải: thân sáng bên trái, mảng tối bên phải (nguồn trên-trái)
    _poly(ctx, [(122, -26), (176, -26), (172, -4), (126, -4)], SACK, lw=1.6)
    ctx.save()
    ctx.move_to(150, -26); ctx.line_to(176, -26); ctx.line_to(172, -4); ctx.line_to(150, -4); ctx.close_path()
    ctx.clip()
    _poly(ctx, [(150, -26), (176, -26), (172, -4), (150, -4)], shade(SACK, 0.62), outline=False)
    ctx.restore()
    _seg(ctx, (124, -20), (174, -20), 1.2, shade(SACK, 0.7), outline=False)
    # dây buộc miệng bao
    _seg(ctx, (122, -27), (176, -27), 2.2, ROPE, outline=False)
    _seg(ctx, (148, -29), (150, -22), 1.6, shade(ROPE, 0.6), outline=False)
    # đá lăn (sắp theo tầng, đổ bóng)
    for (x, y, r) in ((132, -34, 9), (150, -40, 10), (168, -32, 8), (142, -46, 7), (160, -52, 6)):
        _contact_shadow(ctx, x, y + r, r * 1.05, 2.2, 0.30)
        _rock(ctx, x, y, r)


def _sling(ctx, tip):
    """túi đá: hai dây treo từ đầu ném, túi da lớn chứa đá phía dưới."""
    _seg(ctx, (tip[0] - 2, tip[1] - 2), (tip[0] - 12, tip[1] + 9), 1.8, ROPE, outline=False)
    _seg(ctx, (tip[0] + 2, tip[1] - 2), (tip[0] + 12, tip[1] + 9), 1.8, ROPE, outline=False)
    _circle(ctx, tip[0], tip[1] + 11, 14, shade(ROPE, 0.82), lw=1.6)
    # mảng tối bên phải túi da
    _circle(ctx, tip[0] + 4, tip[1] + 13, 9, shade(ROPE, 0.6), outline=False)
    _rock(ctx, tip[0] - 1, tip[1] + 8, 10)
    _seg(ctx, (tip[0] - 8, tip[1] + 17), (tip[0] + 8, tip[1] + 17), 1.4, shade(ROPE, 0.5), outline=False)


def _crank(ctx, wx, wy):
    """tay quay tời: trục thẳng đứng nhô ra bên trái và tay cầm có nắm tròn."""
    _seg(ctx, (wx - 14, wy - 2), (wx - 34, wy - 16), 3.2, WOOD_DK)
    _seg(ctx, (wx - 34, wy - 16), (wx - 34, wy - 34), 3.2, WOOD_DK)
    _circle(ctx, wx - 34, wy - 37, 4.2, shade(WOOD, 0.85), lw=1.2)
    _circle(ctx, wx - 35.5, wy - 38.5, 1.4, mix(WOOD, (1, 1, 1), 0.5), outline=False)


def _flames(ctx, ph):
    """lửa cố định vị trí (seed), chỉ nhấp nháy theo ph."""
    rng = random.Random(29)
    for i in range(12):
        x = rng.uniform(-150, 110)
        y = rng.uniform(-120, -70)
        h = rng.uniform(22, 40) * (0.85 + 0.15 * math.sin(TAU * ph * 2 + i * 1.7))
        col = mix((1.0, 0.85, 0.30), (0.90, 0.25, 0.05), rng.random())
        _poly(ctx, [(x - 9, y), (x + 9, y), (x + 1, y - h)], col, outline=False)
        _poly(ctx, [(x - 4, y), (x + 4, y), (x, y - h * 0.5)], (1.0, 0.95, 0.6), outline=False)


def _smoke(ctx, ph):
    for j in range(9):
        t = (ph + j / 9.0) % 1.0
        x = -60 + 40 * t + 12 * math.sin(TAU * (t * 2 + j))
        y = -150 - 220 * t
        r = 14 + 26 * t
        _rgba(ctx, (0.30, 0.30, 0.30), 0.45 * (1.0 - t))
        ctx.arc(x, y, r, 0, TAU)
        ctx.fill()


# ---------------------------------------------------------------- hàm chính
def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    kit = kit or {}
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    band = mix(hex2rgb(kit.get("mau_giap", "#5D4037")), (0.45, 0.45, 0.47), 0.5)
    red = hex2rgb(kit.get("mau_co", "#B71C1C"))
    burning = state == "burning"
    broken = state == "broken"
    P = PIVOT
    d = _angle(anim, ph, broken)
    tip_dir = _dir(d)
    tip = (P[0] + LT * tip_dir[0], P[1] + LT * tip_dir[1])
    butt = (P[0] - LS * tip_dir[0], P[1] - LS * tip_dir[1])

    ctx.save()

    # 1) bóng đất tổng thể (mềm, rộng, lệch phải theo ánh sáng)
    ctx.save()
    _rgba(ctx, SHADOW, 0.26)
    ctx.translate(-4, 0)
    ctx.scale(1.0, 0.07)
    ctx.arc(0, 0, 195, 0, TAU)
    ctx.restore()
    ctx.fill()

    # 2) bóng đổ của khung, tay ném và đối trọng lên mặt đất
    _ground_shadow(ctx, (-150, -92), (120, -92), 14, 0.30)
    _ground_shadow(ctx, (-40, -92), (-40, -210), 12, 0.24)
    _ground_shadow(ctx, (-10, -92), (-10, -200), 12, 0.24)
    if not broken:
        _ground_shadow(ctx, butt, tip, 12, 0.30)
        # bóng mềm riêng của đối trọng trên đất
        _contact_shadow(ctx, butt[0] + 10, 0, 22, 3.5, 0.18)
    else:
        _ground_shadow(ctx, PIVOT, (PIVOT[0] - 40, PIVOT[1] + 30), 12, 0.30)

    # 3) người vận hành tời (có bóng dưới chân)
    if not broken:
        crew_anim = "carry" if anim in ("wind", "fire", "attack") else "idle"
        _contact_shadow(ctx, -205, 0, 22, 4.5, 0.38)
        ctx.save()
        ctx.translate(-205, 0)
        draw_human(ctx, kit, "civilian", crew_anim, ph if crew_anim != "idle" else 0.0, 0.85)
        ctx.restore()

    # 4) kho đá và bao đựng đá (đạo cụ)
    _stone_pile(ctx)

    # 5) bánh xe, kèm tối tiếp giáp tại trục
    if broken:
        _wheel(ctx, (-95, -42), 0.0, band)
        _wheel(ctx, (50, -34), 0.5, band, broken=True)
    else:
        _wheel(ctx, (-95, -42), 0.0, band)
        _wheel(ctx, (45, -42), 0.35, band)
    _ao(ctx, -95, -90, 16, 0.22)
    _ao(ctx, 45, -90, 16, 0.22)

    # 6) khung gỗ, dầm đáy, nêm chắn
    if broken:
        _lit(ctx, (-150, -92), (-20, -92), 14, WOOD)
        _lit(ctx, (-20, -92), (120, -86), 14, WOOD)
        _seg(ctx, (-8, -98), (-4, -86), 1.4, WOOD_DK, outline=False)  # vết nứt
    else:
        _lit(ctx, (-150, -92), (120, -92), 14, WOOD)
    _poly(ctx, [(-22, -106), (6, -106), (2, -92), (-26, -92)], shade(WOOD, 0.8))
    _bolt(ctx, -18, -100)
    _bolt(ctx, 2, -100)

    # 7) giá chữ A hai cột và dầm đỉnh
    if broken:
        _lit(ctx, (-40, -92), (-66, -198), 12, WOOD)
    else:
        _lit(ctx, (-40, -92), (-40, -210), 12, WOOD)
    _lit(ctx, (-10, -92), (-10, -210), 12, WOOD)
    _lit(ctx, (-10, -150), (-72, -92), 7, WOOD_DK)          # thanh chéo
    _lit(ctx, (-52, -204), (4, -204), 10, WOOD)              # dầm đỉnh
    _ao(ctx, -25, -94, 14, 0.28)                             # tiếp giáp chân A với khung
    _ao(ctx, -10, -204, 8, 0.22)
    _bolt(ctx, -40, -150)
    _bolt(ctx, -10, -150)
    _bolt(ctx, -52, -204)
    _bolt(ctx, 4, -204)

    # 8) cờ đỏ (màu kit) trên đỉnh
    flag_top = (P[0], P[1] - 62)
    _lit(ctx, P, flag_top, 3, WOOD)
    w = math.sin(TAU * ph) * 5 if not broken else 0.0
    _poly(ctx, [flag_top, (flag_top[0] - 40, flag_top[1] + 6 + w),
                (flag_top[0] - 44, flag_top[1] + 26), (flag_top[0], flag_top[1] + 22)], red)
    _poly(ctx, [(flag_top[0] - 2, flag_top[1] + 16), (flag_top[0] - 40, flag_top[1] + 19 + w),
                (flag_top[0] - 40, flag_top[1] + 26), (flag_top[0] - 2, flag_top[1] + 24)],
          shade(red, 0.62), outline=False)
    _seg(ctx, (flag_top[0] - 1, flag_top[1] + 8), (flag_top[0] - 40, flag_top[1] + 10 + w), 2, trim, outline=False)

    # 9) tời: tang, tay quay, dây
    if not broken:
        _seg(ctx, (WINCH[0] - 14, WINCH[1] - 2), (WINCH[0] + 14, WINCH[1] - 2), 4, WOOD_DK)
        _shaded_disc(ctx, WINCH[0], WINCH[1], 13, WOOD, lw=2)
        _shaded_disc(ctx, WINCH[0], WINCH[1], 3, band, lw=1)
        _crank(ctx, WINCH[0], WINCH[1])
        _seg(ctx, WINCH, butt, 2.2, ROPE, outline=False)

    # 10) tay ném (cánh tay dài) và đầu đối trọng
    if broken:
        _lit(ctx, PIVOT, (PIVOT[0] - 60, PIVOT[1] - 6), 11, WOOD)
        _lit(ctx, (PIVOT[0] - 60, PIVOT[1] - 6), (PIVOT[0] - 80, PIVOT[1] + 40), 6, WOOD_DK)
    else:
        _lit(ctx, butt, tip, 12, WOOD)
        _ao(ctx, PIVOT[0] + 4, PIVOT[1] + 6, 10, 0.20)
        _seg(ctx, (butt[0] - 6, butt[1] - 6), (butt[0] + 6, butt[1] + 6), 8, band, outline=False)
        _shaded_disc(ctx, butt[0], butt[1], 4.5, band, lw=1.2)

    # 11) trục và chốt sắt
    _shaded_disc(ctx, P[0], P[1], 8, band, lw=2)
    _bolt(ctx, P[0], P[1], 2.2)

    # 12) đá trong túi (lúc chờ hoặc trước khi bắn)
    in_sling = (not broken) and (
        anim in ("idle", "load", "wind") or (anim in ("fire", "attack") and ph < 0.68))
    if in_sling:
        _sling(ctx, tip)

    # 13) đá đang bay (sau khi thả) kèm bóng trên đất
    if anim in ("fire", "attack") and 0.68 <= ph < 0.95 and not broken:
        t = (ph - 0.68) / 0.27
        x0, y0 = P[0] + LT * _dir(45.0)[0], P[1] + LT * _dir(45.0)[1]
        rx = x0 + 320 * t
        ry = y0 - 220 * t + 260 * t * t
        _contact_shadow(ctx, rx + 12, 0, 8, 2, 0.12 + 0.12 * (1 - t))
        _rock(ctx, rx, ry, 8)
        if ph < 0.72:  # bụi lúc thả
            _rgba(ctx, (0.85, 0.80, 0.70), 0.5)
            ctx.arc(x0 + 6, y0 + 4, 9, 0, TAU)
            ctx.fill()

    # 14) trạng thái cháy
    if burning:
        _flames(ctx, ph)
        _smoke(ctx, ph)

    ctx.restore()
