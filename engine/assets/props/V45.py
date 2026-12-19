# -*- coding: utf-8 -*-
"""V45 - Bè tre (raft), đạo cụ công trình thủy, kiểu cắt giấy 2D bằng cairo.

Gốc (0, 0) = mặt nước ở giữa bè. Hướng sang phải. 100 đơn vị = 1,8 m.
Nguồn sáng: mặt trời phía trên bên trái -> mép trên-trái sáng, mép dưới-phải tối,
bóng đổ luôn lệch sang phải-dưới (SHADOW_DX, SHADOW_DY) với 2 lớp độ đậm.
Không dùng random; mọi biến thiên đều là hàm của ph."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "V45", "ten": "Bè tre", "length_m": 3.0, "kind": "prop"}

TAU = math.tau
BAMBOO = (0.58, 0.66, 0.32)
POLE_COL = (0.50, 0.56, 0.26)
ROPE = (0.62, 0.48, 0.28)
BASKET = (0.72, 0.56, 0.30)
CHAR = (0.20, 0.14, 0.09)
WATER_LT = (0.66, 0.82, 0.86)
SKIN = (0.78, 0.56, 0.36)
HAIR = (0.08, 0.06, 0.05)
RICE = (0.95, 0.91, 0.66)
RICE_LT = (1.0, 0.98, 0.86)
JAR = (0.62, 0.36, 0.20)
STRAW = (0.80, 0.68, 0.36)

CULM_R = 4.8
CULM_Y = (-22.0, -16.5, -11.0, -5.5)
X_LEFT, X_RIGHT = -84.0, 84.0
POLE_TOP = (-70.0, -80.0)
POLE_LEN = 139.0
SHADOW_DX, SHADOW_DY = 7.0, 3.5   # hướng bóng: sáng từ trên-trái


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _seg_a(ctx, p, q, w, rgb, a):
    ctx.set_line_cap(1)
    ctx.set_line_width(w)
    _c(ctx, rgb, a)
    ctx.move_to(*p)
    ctx.line_to(*q)
    ctx.stroke()


def _ellipse(ctx, cx, cy, rx, ry, rgb, a, fill=True, lw=1.2):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    if fill:
        ctx.fill()
    else:
        ctx.set_line_width(lw)
        ctx.stroke()


def _cast(ctx, pts, dx=SHADOW_DX, dy=SHADOW_DY, a=0.30):
    """Bóng đổ phẳng hai lớp: lớp gần đậm, lớp xa nhạt, cùng hướng sáng."""
    for k, (sx, sy, aa) in enumerate(((0.55, 0.45, a * 0.55), (1.0, 1.0, a * 0.45))):
        ctx.move_to(pts[0][0] + dx * sx, pts[0][1] + dy * sy)
        for p in pts[1:]:
            ctx.line_to(p[0] + dx * sx, p[1] + dy * sy)
        ctx.close_path()
        _c(ctx, CHAR, aa)
        ctx.fill()


def _contact(ctx, x, y, rx, a=0.45):
    """Bóng tiếp xúc đậm sát mặt bè, lệch phải một chút."""
    _ellipse(ctx, x + 1.5, y, rx, 1.6, CHAR, a)


def _lit_edges(ctx, pts, lit_a=0.55, dark_a=0.45):
    """Viền sáng trên-trái và viền tối dưới-phải của một đa giác lồi (đếm theo thứ tự)."""
    n = len(pts)
    for i in range(n):
        p, q = pts[i], pts[(i + 1) % n]
        nx, ny = q[1] - p[1], p[0] - q[0]        # pháp tuyến hướng ra ngoài (chiều kim đồng hồ)
        # chiếu hướng sáng (-1, -1) lên pháp tuyến
        lit = -(nx + ny)
        L = math.hypot(nx, ny) or 1.0
        lit /= L
        if lit > 0.25:
            _seg_a(ctx, p, q, 1.6, (1, 1, 0.92), lit_a * min(1.0, lit))
        elif lit < -0.25:
            _seg_a(ctx, p, q, 1.6, CHAR, dark_a * min(1.0, -lit))


def _culm(ctx, x0, x1, y, r, col, nodes=10, jitter=0.0):
    """Thân tre nằm ngang: viền, dải sáng trên-trái, dải tối dưới-phải, đốt có viền."""
    _seg(ctx, (x0, y), (x1, y), 2 * r, shade(col, 0.8))
    _seg(ctx, (x0 + 3, y - r * 0.45), (x1 - 3, y - r * 0.45), r * 0.75,
         mix(col, (1, 1, 0.9), 0.7), outline=False)
    _seg(ctx, (x0 + 3, y - r * 0.9), (x1 - 3, y - r * 0.9), 0.9,
         mix(col, (1, 1, 0.95), 0.9), outline=False)
    _seg(ctx, (x0 + 3, y + r * 0.55), (x1 - 3, y + r * 0.55), r * 0.7,
         shade(col, 0.42), outline=False)
    span = x1 - x0
    for i in range(nodes):
        t = (i + 0.5 + jitter * math.sin(i * 2.3)) / nodes
        x = x0 + span * t
        _seg(ctx, (x, y - r), (x, y + r), 1.6, shade(col, 0.4), outline=False)
        _seg(ctx, (x + 1.0, y - r * 0.8), (x + 1.0, y + r * 0.2), 0.7,
             mix(col, (1, 1, 0.9), 0.6), outline=False)


def _rope(ctx, x, y_top, y_bot, lean=5.0):
    _seg(ctx, (x, y_top), (x + lean, y_bot), 2.8, ROPE, outline=False)
    _seg(ctx, (x + 1.6, y_top), (x + lean + 1.6, y_bot), 1.0, shade(ROPE, 0.5), outline=False)
    _circle(ctx, x, y_top, 2.4, ROPE, outline=False)


def _basket_pts():
    return [(-44, -27), (-6, -27), (-12, -42), (-38, -42)]


def _basket(ctx, trim, burnt):
    """Thúng đan đựng gạo: thân đan, viền sáng-tối, miệng và đống gạo có đỉnh."""
    body = mix(BASKET, CHAR, 0.4) if burnt else BASKET
    pts = _basket_pts()
    _cast(ctx, pts, 6.0, 2.0, 0.30)                       # bóng đổ thúng
    _poly(ctx, pts, body, lw=1.8)
    ctx.save()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.clip()
    for k in range(-4, 9):                                 # đan chéo
        x0 = -48 + k * 6
        _seg(ctx, (x0, -27), (x0 + 12, -42), 1.0, shade(body, 0.6), outline=False)
        _seg(ctx, (x0 + 12, -27), (x0, -42), 1.0, shade(body, 0.8), outline=False)
    _seg(ctx, (-46, -27), (-4, -27), 3, shade(BASKET, 0.45), outline=False)   # đáy tối
    _seg(ctx, (-46, -41), (-30, -42), 2.2, mix(body, (1, 1, 0.9), 0.5), outline=False)  # sáng trái
    ctx.restore()
    _lit_edges(ctx, pts, lit_a=0.6, dark_a=0.5)
    # miệng thúng: ellipse tối có viền sáng
    _ellipse(ctx, -25, -42, 14, 2.6, shade(BASKET, 0.5), 1.0)
    _seg(ctx, (-38, -43), (-12, -43), 1.0, mix(BASKET, (1, 1, 0.9), 0.6), outline=False)
    if not burnt:
        # đống gạo: đỉnh tròn, sáng bên trái, tối bên phải, bóng đổ xuống dưới-phải
        _ellipse(ctx, -23, -41, 12, 2.2, CHAR, 0.25)      # bóng đống gạo lên miệng
        mound = [(-37, -43.5), (-33, -48), (-25, -51), (-18, -49), (-12, -43.5)]
        _poly(ctx, mound, RICE, lw=1.2)
        _poly(ctx, [(-37, -43.5), (-33, -48), (-27, -50.5), (-28, -44)], RICE_LT, outline=False)
        _poly(ctx, [(-20, -43.5), (-12, -43.5), (-18, -49)], shade(RICE, 0.72), outline=False)
        for i in range(8):                                  # hạt gạo lấm tấm trên đỉnh
            gx = -34 + i * 2.6 + (i % 2) * 0.9
            gy = -49 + 0.22 * abs(gx + 25) - (i % 3) * 0.6
            _circle(ctx, gx, gy, 1.1, RICE_LT, outline=False)
    else:
        _ellipse(ctx, -25, -41, 7, 3, CHAR, 1.0)
    # dải vải điều buộc quanh thúng
    _poly(ctx, [(-41, -35.5), (-9, -35.5), (-10, -31.5), (-40, -31.5)], trim, lw=1.0)
    _seg(ctx, (-40, -33.5), (-10, -33.5), 0.8, shade(trim, 0.6), outline=False)


def _spare_pole(ctx):
    """Sào dự phòng nằm trên bè: bóng đổ rõ, buộc dây hai đầu."""
    p, q = (-6, -29), (66, -32)
    _seg_a(ctx, (p[0] + 5, p[1] + 3), (q[0] + 5, q[1] + 3), 3.6, CHAR, 0.30)  # bóng
    _seg(ctx, p, q, 3.4, shade(POLE_COL, 0.9))
    _seg(ctx, (p[0], p[1] - 0.8), (q[0], q[1] - 0.8), 0.9, mix(POLE_COL, (1, 1, 0.9), 0.6), outline=False)
    _seg(ctx, (q[0] - 1, q[1] + 1), (q[0] + 2, q[1] + 1.2), 1.2, shade(POLE_COL, 0.5), outline=False)
    _rope(ctx, 30, -30.6, -26.0, lean=1.0)


def _jar(ctx, x=56):
    """Chum nước đất nung có nắp đan rơm, bóng đổ và mép sáng trên-trái."""
    body = [(x - 6, -27), (x + 6, -27), (x + 9, -40), (x + 7, -46), (x - 7, -46), (x - 9, -40)]
    _cast(ctx, body, 5.0, 1.6, 0.30)
    _poly(ctx, body, JAR, lw=1.4)
    _lit_edges(ctx, body, lit_a=0.5, dark_a=0.5)
    _seg(ctx, (x - 6, -40), (x - 4, -30), 1.2, mix(JAR, (1, 0.9, 0.8), 0.6), outline=False)
    _seg(ctx, (x + 4, -42), (x + 6, -30), 1.4, shade(JAR, 0.5), outline=False)
    # nắp rơm đan hình nón cụt
    _poly(ctx, [(x - 9, -46), (x + 9, -46), (x + 6, -50), (x - 6, -50)], STRAW, lw=1.1)
    _ellipse(ctx, x, -50, 6, 1.2, shade(STRAW, 0.6), 1.0)
    _seg(ctx, (x - 7, -47.5), (x + 7, -47.5), 0.8, shade(STRAW, 0.6), outline=False)


def _pole_angle(anim, ph):
    if anim != "pole":
        return 30.0
    if ph < 0.6:
        return 30.0 - 6.0 * ph / 0.6
    k = (ph - 0.6) / 0.4
    return 24.0 + 36.0 * math.sin(math.pi * k)


def _backdrop(ctx, ph):
    """Bóng đổ mềm lệch phải-dưới, bóng tiếp xúc đậm và lõi tối dưới đáy bè."""
    _ellipse(ctx, 16, 6, 110, 8, (0.05, 0.10, 0.12), 0.24)
    _ellipse(ctx, 10, 4, 98, 4.6, (0.04, 0.08, 0.10), 0.42)
    _ellipse(ctx, 4, 2.6, 84, 2.6, (0.02, 0.04, 0.05), 0.58)
    _seg(ctx, (-150, 0), (150, 0), 2.0, WATER_LT, outline=False)
    for x, r in ((-120, 16), (118, 11)):
        ctx.save()
        ctx.translate(x, 3)
        ctx.scale(1.0, 0.3)
        ctx.arc(0, 0, r, 0.2, math.pi - 0.2)
        ctx.restore()
        _c(ctx, WATER_LT, 0.55)
        ctx.set_line_width(1.2)
        ctx.stroke()


def _front_wave(ctx, ph):
    ctx.save()
    ctx.move_to(-100, 1.5)
    ctx.curve_to(-50, 5.5 + 0.8 * math.sin(TAU * ph), 50, 5.5 - 0.8 * math.sin(TAU * ph), 100, 1.5)
    ctx.set_line_width(1.8)
    _c(ctx, WATER_LT, 0.7)
    ctx.stroke()
    ctx.restore()


def _poler_body_pts():
    return [(-68, -30), (-52, -30), (-54, -48), (-66, -48)]


def _poler(ctx, kit, ph):
    """Người chống sào đứng đuôi bè: bóng đổ, thân có viền sáng, đầu có mắt-mày-miệng."""
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    body = shade(cloth, 0.95)
    lit = mix(cloth, (1, 0.9, 0.7), 0.35)
    head = (-60.0, -60.0)
    _contact(ctx, -60, -29.5, 11, 0.5)
    _cast(ctx, _poler_body_pts(), 8, 2.5, 0.30)
    _poly(ctx, _poler_body_pts(), body, lw=1.6)
    _lit_edges(ctx, _poler_body_pts(), lit_a=0.5, dark_a=0.45)
    _seg(ctx, (-66, -47), (-53, -47), 1.4, lit, outline=False)
    _seg(ctx, (-53, -30), (-54, -46), 1.4, shade(body, 0.5), outline=False)
    _poly(ctx, [(-67, -31), (-53, -31), (-54, -26), (-66, -26)], shade(body, 0.7), lw=1.2)
    _seg(ctx, (-68, -46), (-70, -72), 5.5, shade(body, 0.85))
    _seg(ctx, (-70, -72), POLE_TOP, 4.2, SKIN)
    _circle(ctx, POLE_TOP[0], POLE_TOP[1], 2.6, SKIN, lw=1.0)
    # đầu: khuôn mặt cỡ lớn để đọc biểu cảm
    _circle(ctx, head[0], head[1], 8.4, SKIN, lw=1.4)
    ctx.arc(head[0], head[1], 8.4, math.pi * 1.05, math.pi * 1.95)
    _c(ctx, HAIR)
    ctx.fill()
    _seg(ctx, (head[0] - 4.8, head[1] - 2.4), (head[0] - 0.8, head[1] - 3.0), 1.1, HAIR, outline=False)  # mày
    _circle(ctx, head[0] + 2.6, head[1] - 0.6, 1.4, (0.05, 0.03, 0.02), outline=False)                   # mắt
    _seg(ctx, (head[0] + 1.8, head[1] + 3.2), (head[0] + 4.2, head[1] + 3.4), 1.1, (0.35, 0.12, 0.08), outline=False)  # miệng
    _circle(ctx, head[0] + 1.0, head[1] + 1.8, 1.5, shade(SKIN, 0.85), outline=False)                     # má
    _seg(ctx, (-68, -46), (-64, -32), 5, shade(body, 0.75), outline=False)


def _fire(ctx, ph):
    for i in range(7):
        x = -46 + i * 12 + 2 * math.sin(TAU * ph + i)
        y = -36 - 5 * math.sin(TAU * ph * 2 + i * 1.7)
        r = 6.0 + 2.0 * math.sin(TAU * ph + i * 0.9)
        _circle(ctx, x, y, r, (1.0, 0.45 + 0.1 * (i % 2), 0.08), outline=False)
        _circle(ctx, x, y + 2, r * 0.55, (1.0, 0.85, 0.35), outline=False)
    for i in range(4):
        t = (ph + i / 4.0) % 1.0
        x = -30 + 22 * t + 6 * math.sin(TAU * t * 2)
        y = -55 - 75 * t
        r = 8 + 14 * t
        _c(ctx, (0.22, 0.20, 0.20), 0.36 * (1 - t))
        ctx.arc(x, y, r, 0, TAU)
        ctx.fill()


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ bè tre. Gốc = mặt nước giữa bè; anim: idle | pole; state: normal | burning | broken."""
    ph = ph % 1.0
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    burnt = state == "burning"
    broken = state == "broken"

    if anim == "pole":
        bob = 1.4 * math.sin(TAU * ph)
        tilt = 1.0 * math.sin(TAU * ph)
    else:
        bob = 1.0 * math.sin(TAU * ph)
        tilt = 0.3 * math.sin(TAU * ph)
    if broken:
        tilt += 3.0

    _backdrop(ctx, ph)

    ctx.save()
    ctx.translate(0, bob)
    ctx.rotate(math.radians(tilt))

    # bóng tiếp xúc của bè lên mặt nước (đậm dưới đáy, lệch phải)
    _contact(ctx, 0, 0.5, 96, 0.38)

    for i, y in enumerate(CULM_Y):
        col = shade(BAMBOO, 0.95 + 0.05 * (i % 2))
        if burnt:
            col = mix(col, CHAR, 0.45)
        if broken and i == 1:
            ctx.save()
            ctx.translate(-20, y + 6)
            ctx.rotate(0.10)
            _culm(ctx, -64, 60, 0, CULM_R, col, nodes=9, jitter=0.1)
            ctx.restore()
        else:
            _culm(ctx, X_LEFT, X_RIGHT, y, CULM_R, col, nodes=10 + (i % 2), jitter=0.12)

    bow_col = mix(BAMBOO, CHAR, 0.45) if burnt else mix(BAMBOO, (1, 1, 0.9), 0.15)
    _seg(ctx, (X_RIGHT - 4, -11), (X_RIGHT + 14, -28), 4.5, bow_col)
    _seg(ctx, (X_RIGHT - 2, -12), (X_RIGHT + 12, -27), 1.2, (0.9, 0.95, 0.65), outline=False)

    for x in (-64, -22, 24, 66):
        if broken and x == -64:
            continue
        _rope(ctx, x, -27.5, -2.0)

    _spare_pole(ctx)
    _jar(ctx)
    _basket(ctx, trim, burnt)

    if anim == "pole" or state == "normal":
        _poler(ctx, kit, ph)

    a = math.radians(_pole_angle(anim, ph))
    top = POLE_TOP
    bottom = (top[0] - POLE_LEN * math.sin(a), top[1] + POLE_LEN * math.cos(a))
    dy = bottom[1] - top[1]
    s = min(1.0, (0.0 - top[1]) / dy) if dy > 0 else 1.0
    w_pt = (top[0] + (bottom[0] - top[0]) * s, top[1] + dy * s)

    # bóng sào lên mặt nước (sáng từ trên-trái -> bóng về phải-dưới)
    if s < 1.0:
        _seg_a(ctx, (w_pt[0] + 4, w_pt[1] + 1.5), (bottom[0] + 4, bottom[1] + 1.5), 3.2, CHAR, 0.22)

    _seg(ctx, top, w_pt, 3.8, POLE_COL)
    _seg(ctx, (top[0] + 0.8, top[1] + 0.5), (w_pt[0] + 0.8, w_pt[1] + 0.5), 1.0,
         mix(POLE_COL, (1, 1, 0.9), 0.6), outline=False)
    if s < 1.0:
        _seg_a(ctx, w_pt, bottom, 3.8, POLE_COL, 0.42)
    tx = top[0] + (bottom[0] - top[0]) * 0.14
    ty = top[1] + (bottom[1] - top[1]) * 0.14
    _seg(ctx, (tx - 4.5, ty), (tx + 4.5, ty), 5.5, cloth, outline=False)
    _seg(ctx, (tx - 4.5, ty + 2.2), (tx + 4.5, ty + 2.2), 1.0, shade(cloth, 0.6), outline=False)

    if s < 1.0 or anim == "pole":
        _ellipse(ctx, w_pt[0], w_pt[1] + 1, 9 + 2 * math.sin(TAU * ph), 2.6,
                 WATER_LT, 0.55, fill=False)

    if burnt:
        _fire(ctx, ph)

    _front_wave(ctx, ph)
    ctx.restore()
