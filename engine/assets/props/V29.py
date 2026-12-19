# -*- coding: utf-8 -*-
"""V29 - Máy bắn đá (catapult), đạo cụ công thành kiểu cắt giấy 2D bằng cairo.

Gốc tọa độ = điểm chạm đất giữa khung gỗ; máy quay mặt sang phải.
100 đơn vị = 1,8 m. anim: idle | wind | throw. state: normal | burning | broken.
Chỉ dùng math, cairo và các tiện ích của engine.rig.
"""
import math
import cairo
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix, OUTLINE

META = {"id": "V29", "ten": "Máy bắn đá", "length_m": 4.2, "kind": "vehicle"}

TAU = math.tau
WOOD = (0.50, 0.34, 0.19)
WOOD_DARK = (0.34, 0.22, 0.12)
ROPE = (0.85, 0.76, 0.55)
STONE = (0.55, 0.53, 0.50)
LIGHT = (-0.6, -0.8)          # hướng tới nguồn sáng (trên-trái)
GROUND_Y = -2.0
SUN_K = 0.45                  # độ dài bóng theo chiều cao (nguồn sáng trên-trái -> bóng về phải)
P = (-10.0, -178.0)           # trục quay của tay ném
L_ARM = 150.0
REST, COCK = 62.0, -32.0
RELEASE = 0.15
FLIGHT_T = 1.68


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _lerp(a, b, t):
    return a + (b - a) * t


def _ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def _dirv(th):
    a = math.radians(th)
    return (math.cos(a), -math.sin(a))


def _beam(ctx, p, q, w, rgb, lit=True):
    """Thanh gỗ hai mặt: mặt sáng (hướng nguồn) và mặt tối, đường phân cách rõ."""
    _seg(ctx, p, q, w, shade(rgb, 0.62))
    if not lit:
        return
    dx, dy = q[0] - p[0], q[1] - p[1]
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln, dx / ln
    if nx * LIGHT[0] + ny * LIGHT[1] < 0:
        nx, ny = -nx, -ny
    o = w * 0.22
    lit_c = mix(rgb, (1.0, 0.97, 0.85), 0.35)
    _seg(ctx, (p[0] + nx * o, p[1] + ny * o), (q[0] + nx * o, q[1] + ny * o),
         w * 0.42, lit_c, outline=False)
    _seg(ctx, (p[0] + nx * o * 1.3, p[1] + ny * o * 1.3), (q[0] + nx * o * 1.3, q[1] + ny * o * 1.3),
         max(1.0, w * 0.12), mix(lit_c, (1, 1, 1), 0.3), outline=False)
    # bóng AO nhẹ dọc mép tối
    _seg(ctx, (p[0] - nx * w * 0.42, p[1] - ny * w * 0.42), (q[0] - nx * w * 0.42, q[1] - ny * w * 0.42),
         max(1.0, w * 0.18), shade(rgb, 0.4), outline=False)


def _cast(ctx, segs, a=0.34):
    """Bóng đổ phẳng trên đất: mỗi điểm chiếu xuống mặt đất theo hướng nguồn sáng.
    Điểm cao h được đẩy sang phải một đoạn h*SUN_K; độ dày nét giữ nguyên trong không gian thật."""
    ctx.save()
    ctx.set_line_cap(1)
    _c(ctx, (0.06, 0.04, 0.02), a)
    for p, q, w in segs:
        sp = (p[0] + max(0.0, -p[1]) * SUN_K, GROUND_Y)
        sq = (q[0] + max(0.0, -q[1]) * SUN_K, GROUND_Y)
        ctx.set_line_width(max(2.0, w * 0.7))
        ctx.move_to(*sp)
        ctx.line_to(*sq)
        ctx.stroke()
    ctx.restore()


def _wheel(ctx, cx, cy, r, ang, iron):
    _circle(ctx, cx, cy, r, WOOD, lw=2.5)
    ctx.arc(cx, cy, r - 2, math.pi * 0.1, math.pi * 0.9)
    ctx.set_line_width(4)
    _c(ctx, shade(WOOD, 0.6))
    ctx.stroke()
    ctx.arc(cx, cy, r - 2, math.pi * 1.05, math.pi * 1.5)
    ctx.set_line_width(2.2)
    _c(ctx, mix(WOOD, (1, 1, 0.9), 0.4))
    ctx.stroke()
    ctx.arc(cx, cy, r - 4, 0, TAU)
    ctx.set_line_width(1.2)
    _c(ctx, WOOD_DARK)
    ctx.stroke()
    for i in range(6):
        a = ang + i * math.pi / 3
        p = (cx + math.cos(a) * (r - 4), cy + math.sin(a) * (r - 4))
        _seg(ctx, (cx, cy), p, 2.8, WOOD_DARK, outline=False)
    _circle(ctx, cx, cy, 4.5, iron, lw=1.2)
    _circle(ctx, cx - 1, cy - 1, 1.5, mix(iron, (1, 1, 1), 0.5), outline=False)


def _stone(ctx, x, y, r=7.0):
    _circle(ctx, x, y, r, STONE, lw=1.5)
    ctx.arc(x, y, r - 1.2, math.pi * 0.05, math.pi * 0.85)
    ctx.set_line_width(2.2)
    _c(ctx, shade(STONE, 0.6))
    ctx.stroke()
    _circle(ctx, x - r * 0.3, y - r * 0.35, r * 0.32, mix(STONE, (1, 1, 1), 0.5), outline=False)


def _flame(ctx, x, y, s, ph, k):
    fl = 0.8 + 0.2 * math.sin(TAU * ph * 3 + k)
    for col, sc in (((1.0, 0.45, 0.10), 1.0), ((1.0, 0.80, 0.25), 0.6), ((1.0, 0.97, 0.70), 0.3)):
        h = 26 * s * sc * fl
        _poly(ctx, [(x - 7 * s * sc, y), (x + 7 * s * sc, y), (x + 2 * math.sin(k) * s, y - h)],
              col, outline=False)


def _smoke(ctx, x, y, r, a):
    ctx.arc(x, y, r, 0, TAU)
    ctx.set_source_rgba(0.30, 0.29, 0.28, a)
    ctx.fill()


def _contact(ctx, x, y, rx, ry, a):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.04, 0.02, 0.01, a)
    ctx.fill()


def _ground(ctx, cast_segs, stones_rest):
    # bóng mềm nền
    _contact(ctx, 20, GROUND_Y, 150, 9, 0.18)
    # bóng chiếu của khung, tay ném và đá
    _cast(ctx, cast_segs, 0.30)
    # bóng tiếp xúc đậm dưới bánh và đống đá
    for wx in (-72, 56):
        _contact(ctx, wx, GROUND_Y, 30, 5, 0.50)
    for sx, sy in stones_rest:
        _contact(ctx, sx, GROUND_Y, 9, 2.5, 0.45)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    ph = ph % 1.0
    iron = mix(hex2rgb(kit.get("mau_giap", "#5D4037")), (0.55, 0.55, 0.55), 0.45)
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    flag_c = hex2rgb(kit.get("mau_co", "#B71C1C"))
    text = kit.get("chu_tren_co") or ""
    broken = state == "broken"
    burning = state == "burning"

    theta, drum, stone_loaded, stone_fly, L = REST, 0.0, not broken, None, L_ARM
    if broken:
        theta, L = -55.0, 100.0
    elif anim == "wind":
        theta = _lerp(REST, COCK, _ease(ph / 0.9))
        drum = ph * 6.0
    elif anim == "throw":
        if ph < RELEASE:
            theta = _lerp(COCK, REST + 12, _ease(ph / RELEASE))
            drum = 6.0
        else:
            stone_loaded = False
            u = (ph - RELEASE) / (1.0 - RELEASE)
            theta = REST + 12 * max(0.0, 1.0 - u / 0.25)
            stone_fly = u * FLIGHT_T

    u_arm = _dirv(theta)
    tip = (P[0] + u_arm[0] * L, P[1] + u_arm[1] * L)
    rear = (P[0] - u_arm[0] * 42, P[1] - u_arm[1] * 42)
    Q = (P[0] + u_arm[0] * 70, P[1] + u_arm[1] * 70)

    frame_segs = [((-62, -54), P, 8), ((40, -54), P, 8), ((-108, -42), (-108, -110), 6),
                  ((-88, -42), (-88, -110), 6), ((-120, -40), (100, -40), 12),
                  ((-66, -54), (-66, -210), 3)]
    arm_segs = [(rear, tip, 9)]
    stones_rest = ((118, -7), (134, -7), (126, -19), (142, -18))
    _ground(ctx, frame_segs + arm_segs, stones_rest)

    # khung sàn và cột tời
    _beam(ctx, (-120, -40), (100, -40), 12, WOOD)
    _seg(ctx, (-120, -34), (100, -34), 2, WOOD_DARK, outline=False)
    _beam(ctx, (-72, -22), (56, -22), 6, WOOD_DARK)
    _beam(ctx, (-108, -42), (-108, -110), 6, WOOD)
    _beam(ctx, (-88, -42), (-88, -110), 6, WOOD)
    _beam(ctx, (-108, -110), (-88, -110), 5, WOOD_DARK)
    for jx, jy in ((-108, -40), (-88, -40), (-72, -22), (56, -22)):
        _circle(ctx, jx, jy, 3.5, shade(WOOD_DARK, 0.5), outline=False)

    # bánh xe
    wang = drum * 1.2 if anim in ("wind", "throw") and not broken else 0.0
    _wheel(ctx, -72, -22, 22, wang, iron)
    if not broken:
        _wheel(ctx, 56, -22, 22, wang, iron)

    # đống đá dự trữ
    for sx, sy in stones_rest:
        _stone(ctx, sx, sy, 7.5)

    # cột chữ A phía sau
    _beam(ctx, (-62, -54), P, 8, WOOD_DARK)
    _beam(ctx, (40, -54), P, 8, WOOD_DARK)

    # tời: trống quấn dây, cóc hãm và tay quay
    _poly(ctx, [(-106, -96), (-90, -96), (-90, -76), (-106, -76)], WOOD, lw=1.8)
    _seg(ctx, (-106, -96), (-106, -76), 2, mix(WOOD, (1, 1, 0.9), 0.35), outline=False)
    for i in range(4):
        yy = -94 + ((i * 5 + drum * 4.0) % 18)
        _seg(ctx, (-105, yy), (-91, yy), 1.4, WOOD_DARK, outline=False)
    # bánh răng cóc hãm
    _circle(ctx, -100, -66, 5, iron, lw=1.2)
    _seg(ctx, (-100, -66), (-96, -60), 2, iron, outline=False)
    _beam(ctx, (-88, -86), (-76, -98), 3, WOOD)
    _circle(ctx, -75, -99, 3.5, iron, lw=1.2)

    # dây kéo
    D = (-98, -106)
    mid = ((D[0] + Q[0]) / 2, (D[1] + Q[1]) / 2 + 10)
    for a_, b_ in ((D, mid), (mid, Q)):
        _seg(ctx, a_, b_, 4.0, OUTLINE, outline=False)
        _seg(ctx, a_, b_, 2.6, shade(ROPE, 0.7), outline=False)
        _seg(ctx, a_, b_, 1.4, ROPE, outline=False)

    # tay ném
    if broken:
        mid_arm = (P[0] + u_arm[0] * 60, P[1] + u_arm[1] * 60)
        _beam(ctx, P, mid_arm, 9, WOOD)
        _beam(ctx, mid_arm, tip, 8, WOOD)
        cx_, cy_ = mid_arm
        _seg(ctx, (cx_ - 5, cy_ - 4), (cx_ + 5, cy_ + 4), 1.8, (0.1, 0.07, 0.05), outline=False)
    else:
        _beam(ctx, rear, tip, 9, WOOD)
        bx, by = rear[0] - 6, rear[1] + 2
        _poly(ctx, [(bx - 9, by - 8), (bx + 9, by - 8), (bx + 9, by + 8), (bx - 9, by + 8)], iron, lw=1.5)
        _seg(ctx, (bx - 9, by), (bx + 9, by), 1.2, (0.2, 0.2, 0.2), outline=False)

    # cột chữ A phía trước và trục
    _beam(ctx, (-62, -54), P, 8, WOOD)
    _beam(ctx, (40, -54), P, 8, WOOD)
    _beam(ctx, (-62, -54), (40, -54), 5, WOOD_DARK, lit=False)
    _circle(ctx, P[0], P[1], 6, iron, lw=1.5)
    _circle(ctx, P[0] - 1.5, P[1] - 1.5, 2, mix(iron, (1, 1, 1), 0.5), outline=False)
    if not broken:
        _beam(ctx, rear, tip, 3, WOOD, lit=False)

    # cốc da và đá nạp
    if not broken:
        n = (-u_arm[1], u_arm[0])
        cup = [(tip[0] + n[0] * 9, tip[1] + n[1] * 9),
               (tip[0] - n[0] * 9, tip[1] - n[1] * 9),
               (tip[0] - n[0] * 6 - u_arm[0] * 12, tip[1] - n[1] * 6 - u_arm[1] * 12),
               (tip[0] + n[0] * 6 - u_arm[0] * 12, tip[1] + n[1] * 6 - u_arm[1] * 12)]
        if stone_loaded:
            sx, sy = tip[0] + u_arm[0] * 4, tip[1] + u_arm[1] * 4
            _stone(ctx, sx, sy, 7.5)
            if burning:
                _flame(ctx, sx, sy - 6, 0.9, ph, 0.0)
                _flame(ctx, sx + 3, sy - 6, 0.7, ph, 1.7)
        _poly(ctx, cup, (0.42, 0.28, 0.15), lw=1.5)
        _seg(ctx, cup[0], cup[1], 1.2, mix((0.42, 0.28, 0.15), (1, 1, 0.9), 0.4), outline=False)
        # bóng đá trong cốc
        _seg(ctx, (cup[2][0] + 2, cup[2][1]), (cup[3][0] - 2, cup[3][1]), 2, shade((0.42, 0.28, 0.15), 0.45), outline=False)
        if burning:
            _flame(ctx, tip[0], tip[1] - 2, 0.6, ph, 2.4)

    # viên đá đang bay
    if stone_fly is not None:
        R0 = (P[0] + _dirv(REST + 12)[0] * L_ARM, P[1] + _dirv(REST + 12)[1] * L_ARM)

        def pos(t):
            return (R0[0] + 170 * t, R0[1] - 160 * t + 210 * t * t)

        for k in range(1, 9):
            tk = stone_fly * k / 9.0
            x, y = pos(tk)
            if y < 0 and tk < stone_fly:
                ctx.arc(x, y, 1.6, 0, TAU)
                ctx.set_source_rgba(0.95, 0.95, 0.9, 0.35)
                ctx.fill()
        sx, sy = pos(min(stone_fly, FLIGHT_T))
        if sy > 0:
            sy = 0.0
        if stone_fly >= FLIGHT_T:
            _circle(ctx, sx, 0, 7.5, STONE, outline=False)
            _contact(ctx, sx, GROUND_Y, 22, 4, 0.35)
        else:
            # bóng chiếu của viên đá đang bay
            _cast(ctx, [((sx, sy), (sx, sy), 7.5)], 0.25)
            _stone(ctx, sx, sy, 7.5)
            if burning:
                _flame(ctx, sx, sy - 6, 0.9, ph, 0.5)
                _smoke(ctx, sx - 8, sy - 20, 6, 0.25)

    # vết gãy và bánh rời
    if broken:
        _seg(ctx, (P[0] + 14, P[1] + 8), (P[0] + 20, P[1] + 14), 2, (0.95, 0.85, 0.6), outline=False)
        ctx.save()
        ctx.translate(92, -14)
        ctx.rotate(0.5)
        _wheel(ctx, 0, 0, 22, 0.3, iron)
        ctx.restore()
        _contact(ctx, 92, GROUND_Y, 26, 5, 0.40)

    # lửa và khói ở khung
    if burning:
        for i in range(3):
            yy = (ph * 2 + i / 3.0) % 1.0
            _smoke(ctx, -20 + i * 12, -200 - yy * 70, 8 + 6 * yy, 0.30 * (1 - yy))
        _flame(ctx, -40, -58, 0.6, ph, 3.1)

    # cờ
    if not broken:
        top = (-66, -210)
        _beam(ctx, (-66, -54), top, 3, WOOD_DARK, lit=False)
        w = math.sin(TAU * ph) * 4.0
        ctx.move_to(top[0], top[1])
        ctx.curve_to(top[0] - 14, top[1] + w, top[0] - 28, top[1] - w, top[0] - 40, top[1] + w)
        ctx.line_to(top[0] - 40, top[1] + 26 + w)
        ctx.curve_to(top[0] - 28, top[1] + 26 - w, top[0] - 14, top[1] + 26 + w, top[0], top[1] + 26)
        ctx.close_path()
        _c(ctx, flag_c)
        ctx.fill_preserve()
        ctx.set_line_width(1.5)
        _c(ctx, OUTLINE)
        ctx.stroke()
        # nếp gấp tối và dải sáng phía trên lá cờ
        _seg(ctx, (top[0] - 40, top[1] + 26 + w), (top[0], top[1] + 26), 3, shade(flag_c, 0.6), outline=False)
        _seg(ctx, (top[0] - 4, top[1] + 3), (top[0] - 36, top[1] + 3 + w), 2, mix(flag_c, (1, 0.9, 0.7), 0.3), outline=False)
        if text:
            ctx.select_font_face("serif", 0, 1)
            ctx.set_font_size(12)
            ext = ctx.text_extents(text)
            ctx.move_to(top[0] - 20 - ext.width / 2, top[1] + 17 + w * 0.5)
            _c(ctx, trim)
            ctx.show_text(text)
