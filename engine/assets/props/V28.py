# -*- coding: utf-8 -*-
"""V28 - Thang mây (ladder), đạo cụ công thành, vẽ cắt giấy 2D bằng cairo.
Gốc (0,0) = điểm chân thang chạm đất, thang nghiêng sang phải.
100 đơn vị = 1,8 m. Ánh sáng từ trên-trái, bóng đổ sang phải.
Animation: idle | raise (dựng) | climb (leo). state: normal | burning | broken."""
import math
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix, OUTLINE, draw_human

META = {"id": "V28", "ten": "Thang mây", "length_m": 6.0, "kind": "prop"}

TAU = math.tau
LEN = 333.0            # 6 m ~ 333 đơn vị
ALPHA_REST = 64.0      # góc nghiêng khi đã dựng xong (độ)
ALPHA_LOW = 12.0       # góc lúc bắt đầu dựng
DEPTH = (-9.0, -5.0)   # ray sau lệch lên-trái (xa người xem)
RUNG_N = 8
BREAK_T = 0.6          # vị trí gãy khi state == broken
SHADOW_K = 0.8         # độ dài bóng đổ theo chiều cao (nguồn sáng trên-trái)

WOOD = (0.56, 0.39, 0.21)
WOOD_LIT = mix(WOOD, (1.0, 0.97, 0.85), 0.38)
WOOD_DARK = shade(WOOD, 0.58)
WOOD_BACK = shade(WOOD, 0.70)
ROPE = (0.86, 0.78, 0.56)
ROPE_DARK = shade(ROPE, 0.66)
IRON = (0.40, 0.41, 0.45)
CHAR = (0.15, 0.11, 0.09)
SHADOW = (0.08, 0.05, 0.03)

ANIM_ALIASES = {"raise": "raise", "deploy": "raise", "dung": "raise",
                "climb": "climb", "leo": "climb"}


def _lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3.0 - 2.0 * x)


def _rgba(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _hook(ctx, p1):
    """Móc sắt ở đỉnh thang, cong sang phải để bám mép tường thành."""
    h = (p1[0] + 22, p1[1] - 13)
    tip = (h[0] + 6, h[1] + 20)
    ctx.set_line_cap(1)
    ctx.move_to(p1[0], p1[1])
    ctx.curve_to(p1[0] + 2, p1[1] - 22, p1[0] + 15, p1[1] - 24, h[0], h[1])
    ctx.curve_to(h[0] + 11, h[1] - 2, h[0] + 11, h[1] + 11, tip[0], tip[1])
    ctx.set_line_width(9)
    _rgba(ctx, OUTLINE)
    ctx.stroke_preserve()
    ctx.set_line_width(6)
    _rgba(ctx, IRON)
    ctx.stroke()
    # dải sáng trên móc (ánh sáng từ trên-trái)
    _seg(ctx, (p1[0] + 3, p1[1] - 17), (h[0] - 3, h[1] - 6), 1.8,
         mix(IRON, (1, 1, 1), 0.55), outline=False)


def _banner(ctx, kit, R, ph, anim):
    """Cờ buộc trên ray trước; kích thước đủ lớn để đọc màu và chữ."""
    flag = hex2rgb(kit.get("mau_co", "#B71C1C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    txt = kit.get("chu_tren_co") or ""
    amp = 2.0 if anim == "raise" else 4.0
    w = amp * math.sin(TAU * ph)
    # dây buộc từ ray xuống đỉnh cờ
    x0, y0 = R[0] - 1, R[1] + 2
    _seg(ctx, (x0 + 2, y0 - 3), (x0, y0), 2.5, ROPE_DARK, outline=False)
    pts = [(x0, y0), (x0 - 58, y0 - 6 + w), (x0 - 66, y0 + 36 + w), (x0 - 6, y0 + 34)]
    _poly(ctx, pts, flag, lw=1.8)
    # nửa dưới tối (khối đổ bóng) và mép vàng kit
    _poly(ctx, [(x0 - 6, y0 + 17), (x0 - 62, y0 + 17 + w), (x0 - 66, y0 + 36 + w), (x0 - 6, y0 + 34)],
          shade(flag, 0.74), outline=False)
    _seg(ctx, (x0 - 5, y0 + 33), (x0 - 63, y0 + 35 + w), 3, trim, outline=False)
    if txt:
        ctx.select_font_face("Noto Serif CJK SC", 0, 1)
        ctx.set_font_size(22 if len(txt) <= 2 else 14)
        ext = ctx.text_extents(txt)
        ctx.move_to(x0 - 36 - ext.width / 2, y0 + 23 + w)
        _rgba(ctx, (1.0, 0.92, 0.55))
        ctx.show_text(txt)


def _flames(ctx, P0, P1, ph):
    """Lửa bốc dọc các ray phần dưới, nhấp nháy theo ph."""
    for i in range(12):
        t = 0.05 + ((i * 0.29) % 0.55)
        bx, by = _lerp(P0, P1, t)
        flick = math.sin(TAU * ph * 2 + i * 1.7)
        r = 9 + 4 * flick + (i % 3) * 2
        px = bx + (i % 2) * 6 - 3
        py = by - 5 - (i % 4) * 2
        _circle(ctx, px, py - r * 0.4, r * 1.3, (1.0, 0.45, 0.10), outline=False)
        _circle(ctx, px, py - r * 0.3, r * 0.65, (1.0, 0.85, 0.30), outline=False)
    for i in range(3):
        t = 0.55 + 0.1 * i
        sx, sy = _lerp(P0, P1, t)
        drift = 6 * math.sin(TAU * ph + i)
        _circle(ctx, sx + 10 + drift, sy - 14 - i * 6, 7 + i * 2, (0.35, 0.33, 0.32), outline=False)


def _rail(ctx, a, b, w, col, nl):
    """Ray gỗ: thân màu chính, dải sáng ở mép phía ánh sáng, dải tối ở mép khuất,
    và một vệt thớ gỗ chạy dọc để tăng chiều sâu."""
    _seg(ctx, a, b, w, col)
    off_l = w * 0.30
    off_d = w * 0.32
    _seg(ctx, (a[0] + nl[0] * off_l, a[1] + nl[1] * off_l),
         (b[0] + nl[0] * off_l, b[1] + nl[1] * off_l), w * 0.24, WOOD_LIT, outline=False)
    _seg(ctx, (a[0] - nl[0] * off_d, a[1] - nl[1] * off_d),
         (b[0] - nl[0] * off_d, b[1] - nl[1] * off_d), w * 0.24, WOOD_DARK, outline=False)
    _seg(ctx, (a[0] + nl[0] * w * 0.05, a[1] + nl[1] * w * 0.05),
         (b[0] + nl[0] * w * 0.05, b[1] + nl[1] * w * 0.05), 0.9, shade(col, 0.82), outline=False)


def _cast_shadow(ctx, top, ph_unused=0.0):
    """Bóng đổ: vệt dài trên mặt đất (nguồn sáng trên-trái đẩy bóng sang phải)
    và bóng tiếp xúc đậm ở chân. Dùng nét dày thay vì đa giác suy biến."""
    H = max(0.0, -top[1])
    tip_x = top[0] + SHADOW_K * H
    ctx.set_line_cap(1)
    # bóng dài: lớp mờ ngoài + lớp đậm trong
    _rgba(ctx, SHADOW, 0.16)
    ctx.set_line_width(16)
    ctx.move_to(-2, 1.5); ctx.line_to(tip_x, 1.5); ctx.stroke()
    _rgba(ctx, SHADOW, 0.28)
    ctx.set_line_width(8)
    ctx.move_to(0, 1.0); ctx.line_to(tip_x, 1.0); ctx.stroke()
    # bóng tiếp xúc quanh chân thang (đậm)
    ctx.save()
    ctx.translate(0, 1)
    ctx.scale(24, 5)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _rgba(ctx, SHADOW, 0.45)
    ctx.fill()
    # chân thang: hai bệt gỗ nhỏ nổi lên khỏi mặt đất
    _poly(ctx, [(-9, 0), (-1, -3), (3, -3), (-5, 1)], WOOD_DARK, lw=1.2)
    _poly(ctx, [(-3, 0), (5, -3), (9, -3), (1, 1)], WOOD_DARK, lw=1.2)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    anim = ANIM_ALIASES.get(anim, anim)
    ph = ph % 1.0
    if anim == "raise":
        alpha = ALPHA_LOW + (ALPHA_REST - ALPHA_LOW) * _ease(ph)
    else:
        alpha = ALPHA_REST
    a = math.radians(alpha)
    ux, uy = math.cos(a), -math.sin(a)       # hướng dọc thang (lên-phải)
    nl = (uy, -ux)                           # pháp tuyến hướng về phía sáng (trên-trái)

    P0 = (0.0, 0.0)
    P1 = (LEN * ux, LEN * uy)
    Q0 = DEPTH
    Q1 = (P1[0] + DEPTH[0], P1[1] + DEPTH[1])

    broken = state == "broken"
    burning = state == "burning"
    if burning:
        wood_c = mix(WOOD, CHAR, 0.6)
        wood_back = mix(WOOD_BACK, CHAR, 0.5)
        wood_dark = mix(WOOD_DARK, CHAR, 0.5)
        wood_lit = mix(WOOD_LIT, CHAR, 0.4)
    else:
        wood_c, wood_back, wood_dark, wood_lit = WOOD, WOOD_BACK, WOOD_DARK, WOOD_LIT

    if broken:
        B = _lerp(P0, P1, BREAK_T)
        v0, v1 = P1[0] - B[0], P1[1] - B[1]
        c, s = math.cos(-0.61), math.sin(-0.61)
        top = (B[0] + (v0 * c - v1 * s) * 0.8, B[1] + (v0 * s + v1 * c) * 0.8)
        back_end = _lerp(Q0, Q1, BREAK_T)
        rung_limit = BREAK_T - 0.02
    else:
        B = None
        top = P1
        back_end = Q1
        rung_limit = 1.0

    ctx.save()
    ctx.set_line_cap(1)
    ctx.set_line_join(1)

    # ---- bóng đổ trên mặt đất
    _cast_shadow(ctx, top)

    # ---- ray sau (khuất, tối)
    _rail(ctx, Q0, back_end, 12, wood_back, nl)

    # ---- nấc ngang: nhô ra khỏi cả hai ray, có viền, bóng đổ và dây buộc
    for k in range(RUNG_N):
        t = 0.08 + k * (0.84 / (RUNG_N - 1))
        if t > rung_limit:
            continue
        pa = _lerp(P0, P1, t)
        pb = _lerp(Q0, Q1, t)
        ext = 7.0
        ea = (pa[0] + nl[0] * ext, pa[1] + nl[1] * ext)
        eb = (pb[0] - nl[0] * ext * 0.3, pb[1] - nl[1] * ext * 0.3)
        _seg(ctx, ea, eb, 7, wood_lit)
        # mép dưới nấc (khối tối)
        _seg(ctx, (ea[0] - nl[0] * 2.4, ea[1] - nl[1] * 2.4),
             (pa[0] - nl[0] * 2.4, pa[1] - nl[1] * 2.4), 1.6, wood_dark, outline=False)
        # bóng nấc đổ xuống ray sau (ánh sáng trên-trái)
        _seg(ctx, (pa[0] + 3.0, pa[1] + 4.0), (pb[0] + 3.0, pb[1] + 4.0), 2.2, shade(wood_dark, 0.8), outline=False)
        # dây buộc quấn nấc ở ray trước: vòng rơm sáng với vệt tối
        mid = (pa[0] - nl[0] * 1.0, pa[1] - nl[1] * 1.0)
        _seg(ctx, (mid[0] - ux * 4.0, mid[1] - uy * 4.0), (mid[0] + ux * 4.0, mid[1] + uy * 4.0),
             4.0, ROPE, outline=False)
        _seg(ctx, (mid[0] - ux * 4.0 - nl[0] * 1.6, mid[1] - uy * 4.0 - nl[1] * 1.6),
             (mid[0] + ux * 4.0 - nl[0] * 1.6, mid[1] + uy * 4.0 - nl[1] * 1.6), 1.2, ROPE_DARK, outline=False)

    # ---- đòn đầu nối hai ray (khi còn nguyên)
    if not broken:
        _seg(ctx, top, Q1, 8, wood_dark)

    # ---- ray trước (chính diện, sáng)
    if broken:
        _rail(ctx, P0, B, 14, wood_c, nl)
        _rail(ctx, B, top, 12, wood_c, nl)
        # mặt gãy: vết gỗ sẫm
        _seg(ctx, (B[0] - 3, B[1] + 3), (B[0] + 4, B[1] - 4), 2.4, CHAR, outline=False)
    else:
        _rail(ctx, P0, P1, 14, wood_c, nl)

    # ---- đầu thang: móc sắt (luôn vẽ, cả khi gãy)
    _hook(ctx, top)

    # ---- cờ buộc trên ray trước (màu kit) - chỉ khi ray còn đủ đoạn
    if not broken:
        R = _lerp(P0, P1, 0.80)
        _banner(ctx, kit, R, ph, anim)

    # ---- lửa khi cháy
    if burning:
        _flames(ctx, P0, _lerp(P0, P1, 0.6), ph)

    # ---- người leo
    if anim == "climb":
        tc = 0.10 + 0.72 * (1.0 - abs(2.0 * ph - 1.0))   # lên rồi xuống
        M = _lerp(_lerp(P0, P1, tc), _lerp(Q0, Q1, tc), 0.5)
        ctx.save()
        ctx.translate(M[0], M[1] + 2)
        ctx.rotate(math.radians(90.0 - alpha))            # đầu người hướng dọc theo thang
        ctx.scale(0.55, 0.55)
        draw_human(ctx, kit, "civilian", "walk", (ph * 2.0) % 1.0, 1.0)
        ctx.restore()

    ctx.restore()
