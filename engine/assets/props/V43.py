# -*- coding: utf-8 -*-
"""V43 - Loa truyền (đạo cụ chỉ huy Tây Sơn, 1789, Hà Hồi).
Kiểu cắt giấy 2D bằng cairo. Gốc = điểm chạm đất của bệ gỗ, hướng loa sang phải.
100 đơn vị = 1,8 m. state: normal | burning | broken.
Nguồn sáng: trên-trái. Bóng chiếu đổ về phải-dưới, bám hình dáng thật của đạo cụ."""
import math
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix

META = {"id": "V43", "ten": "Loa truyền", "length_m": 0.6, "kind": "prop"}

TAU = math.tau
BRASS = (0.78, 0.60, 0.26)
WOOD = (0.46, 0.30, 0.16)
INK = (0.10, 0.07, 0.05)
HILITE = (1.0, 0.97, 0.88)


def _rgba(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _hl(rgb, k=0.3):
    return mix(rgb, HILITE, k)


def _cast(p):
    """Chiếu một điểm (x, y) của đạo cụ xuống mặt đất theo nguồn sáng trên-trái."""
    return (p[0] - p[1] * 0.42, -1.0 + p[1] * 0.02)


def _cast_blob(ctx, p, r, a):
    q = _cast(p)
    _rgba(ctx, (0.05, 0.03, 0.02), a)
    ctx.arc(q[0], q[1], r, 0, TAU)
    ctx.fill()


def _cast_seg(ctx, p, q, r, a, steps=8):
    for i in range(steps + 1):
        t = i / steps
        _cast_blob(ctx, (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t), r, a)


def _ground_contact(ctx, cx, cy, rx, ry, a):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _rgba(ctx, (0.05, 0.03, 0.02), a)
    ctx.fill()


def _cylinder(ctx, p, q, w, base, light_from_left=True):
    """Ống gỗ/đồng có mặt sáng bên trái, mặt tối bên phải."""
    _seg(ctx, p, q, w, base)
    dx, dy = q[0] - p[0], q[1] - p[1]
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L  # pháp tuyến trái (hướng sáng)
    off = w * 0.28
    ctx.set_line_cap(1)
    ctx.set_line_width(w * 0.30)
    _rgba(ctx, _hl(base, 0.35))
    ctx.move_to(p[0] + nx * off, p[1] + ny * off)
    ctx.line_to(q[0] + nx * off, q[1] + ny * off)
    ctx.stroke()
    ctx.set_line_width(w * 0.34)
    _rgba(ctx, shade(base, 0.62), 0.9)
    ctx.move_to(p[0] - nx * off * 1.1, p[1] - ny * off * 1.1)
    ctx.line_to(q[0] - nx * off * 1.1, q[1] - ny * off * 1.1)
    ctx.stroke()


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    cloth = hex2rgb(kit.get("mau_co", "#B71C1C"))
    wood = hex2rgb(kit.get("mau_giap", "#5D4037"))
    brass = mix(trim, BRASS, 0.55)
    burn = state == "burning"
    broke = state == "broken"
    if burn:
        wood = mix(wood, (0.12, 0.08, 0.06), 0.6)
        brass = mix(brass, (0.3, 0.2, 0.1), 0.45)
        cloth = mix(cloth, (0.1, 0.05, 0.04), 0.5)
    call = anim == "call"
    bob = 1.2 * math.sin(TAU * ph) if call else 0.0

    ctx.save()

    # ---- hình hình học cơ sở (dùng chung cho bóng và thân)
    a = math.radians(28 if broke else -18)
    u = (math.cos(a), math.sin(a))          # trục loa, từ miệng ra chuông
    n = (-u[1], u[0])                        # pháp tuyến; n hướng xuống = phía tối
    M = (-10.0, -82.0 + bob)                 # miệng loa
    L = 34.0
    B = (M[0] + u[0] * L, M[1] + u[1] * L)   # chuông loa
    r0, r1 = 2.6, 8.5
    sway = (3 * math.sin(TAU * ph) if call else 0.0) + (6 if broke else 0.0)
    fl = 9 if broke else 14

    # ---- bóng đổ: tiếp xúc (đậm) + bóng chiếu theo hình dáng (nhạt)
    _ground_contact(ctx, 0, -1.2, 24, 3.2, 0.42)
    _ground_contact(ctx, 14, -1.0, 30, 4.0, 0.10)
    _cast_seg(ctx, (0, -7), (0, -68), 2.6, 0.16)          # cột
    _cast_seg(ctx, (-13, -72), (-13, -58), 2.0, 0.14)     # xà + vải
    _cast_seg(ctx, M, B, 3.2, 0.18, steps=10)             # thân loa
    _cast_seg(ctx, (-13, -66), (-13, -66 + fl), 2.5, 0.12)  # vải đỏ
    for t in (0.0, 1.0):                                   # khối bệ
        _cast_blob(ctx, (-20 + 40 * t, -4), 3.0, 0.10)

    # ---- bệ gỗ: mặt trên sáng, mặt trước tối, vân gỗ, đai sắt
    top_c = _hl(wood, 0.25)
    _poly(ctx, [(-20, -7), (20, -7), (23, -4), (-23, -4)], top_c, lw=1.5)
    _poly(ctx, [(-23, -4), (23, -4), (23, 0), (-23, 0)], shade(wood, 0.82), lw=1.5)
    _seg(ctx, (-19, -6), (19, -6), 0.9, shade(wood, 0.6), outline=False)
    _seg(ctx, (-14, -1.8), (14, -1.8), 0.9, shade(wood, 0.6), outline=False)
    _seg(ctx, (-21, -4), (21, -4), 1.3, (0.28, 0.28, 0.27), outline=False)  # đai sắt mép bệ

    # ---- chân chống chéo (chân trái sáng, chân phải tối - nằm trong bóng)
    _seg(ctx, (0, -30), (13, -7), 3.5, shade(wood, 0.72))
    _seg(ctx, (0, -30), (-13, -7), 3.5, wood)
    _seg(ctx, (-14, -8), (-12, -7.5), 1.4, shade(wood, 0.5), outline=False)

    # ---- cột đứng (khối trụ có sáng/tối)
    _cylinder(ctx, (0, -7), (0, -68), 5, wood)
    # đai dây buộc da quanh cột (đọc được ở cỡ nhỏ)
    _seg(ctx, (-3.5, -40), (3.5, -40), 3.2, (0.30, 0.20, 0.10), outline=False)
    _seg(ctx, (-3.5, -40), (3.5, -40), 0.9, trim, outline=False)

    # ---- xà ngang gác loa
    _poly(ctx, [(-13, -73), (13, -73), (11, -66), (-11, -66)], shade(wood, 1.05), lw=1.5)
    _seg(ctx, (-11, -72), (11, -72), 1.0, _hl(wood, 0.4), outline=False)
    _seg(ctx, (-12, -70), (-11, -80 + bob), 3.2, wood)
    _seg(ctx, (-4, -70), (-7, -79 + bob), 3.2, shade(wood, 0.72))

    # ---- dải vải đỏ treo bên trái xà: có nếp gấp và mặt tối
    v_top = (-13, -72)
    _poly(ctx, [v_top, (-27, -70 + sway), (-28, -70 + fl + sway), (-13, -64 + fl * 0.5)], cloth, lw=1.5)
    _poly(ctx, [(-18, -70), (-22, -70 + sway * 0.5), (-22, -62 + fl * 0.6 + sway * 0.5),
                (-18, -64 + fl * 0.5)], shade(cloth, 0.72), outline=False)           # nếp gấp tối
    _seg(ctx, (-15, -68), (-25, -63 + sway), 1.2, _hl(cloth, 0.35), outline=False)  # nếp sáng
    _seg(ctx, (-13, -64 + fl * 0.5), (-14, -58 + fl * 0.5), 1.5, trim)               # tua vàng

    # ---- loa: nón dẹt nghiêng lên phải (hỏng: rũ xuống)
    body = [(M[0] + n[0] * r0, M[1] + n[1] * r0), (B[0] + n[0] * r1, B[1] + n[1] * r1),
            (B[0] - n[0] * r1, B[1] - n[1] * r1), (M[0] - n[0] * r0, M[1] - n[1] * r0)]
    _poly(ctx, body, brass, lw=2)
    # mặt trên (phía nguồn sáng) sáng
    _poly(ctx, [(M[0] - n[0] * r0 * 0.4, M[1] - n[1] * r0 * 0.4),
                (B[0] - n[0] * r1 * 0.55, B[1] - n[1] * r1 * 0.55),
                (B[0] - n[0] * r1 * 0.85, B[1] - n[1] * r1 * 0.85),
                (M[0] - n[0] * r0 * 0.7, M[1] - n[1] * r0 * 0.7)], _hl(brass, 0.45), outline=False)
    # vệt sáng gắt dọc thân
    _seg(ctx, (M[0] - n[0] * r0 * 0.75 + u[0] * 2, M[1] - n[1] * r0 * 0.75 + u[1] * 2),
         (B[0] - n[0] * r1 * 0.75 - u[0] * 2, B[1] - n[1] * r1 * 0.75 - u[1] * 2),
         0.9, HILITE, outline=False)
    # mặt dưới (khuất sáng) tối
    _poly(ctx, [(M[0] + n[0] * r0 * 0.4, M[1] + n[1] * r0 * 0.4),
                (B[0] + n[0] * r1 * 0.5, B[1] + n[1] * r1 * 0.5),
                (B[0] + n[0] * r1, B[1] + n[1] * r1),
                (M[0] + n[0] * r0, M[1] + n[1] * r0)], shade(brass, 0.62), outline=False)
    # vành đồng trang trí
    for t in (0.36, 0.72):
        p = (M[0] + u[0] * L * t, M[1] + u[1] * L * t)
        rr = r0 + (r1 - r0) * t
        _seg(ctx, (p[0] + n[0] * rr, p[1] + n[1] * rr), (p[0] - n[0] * rr, p[1] - n[1] * rr),
             2.2, trim, outline=False)
        _seg(ctx, (p[0] + n[0] * rr, p[1] + n[1] * rr + 0.8), (p[0] - n[0] * rr, p[1] - n[1] * rr + 0.8),
             0.8, shade(brass, 0.55), outline=False)

    # lòng chuông (mặt phẳng vuông góc trục) và vành miệng
    ctx.save()
    ctx.translate(B[0], B[1])
    ctx.rotate(a)
    ctx.scale(0.35, 1.0)
    ctx.arc(0, 0, r1 - 1.2, 0, TAU)
    ctx.restore()
    _rgba(ctx, (0.12, 0.08, 0.05))
    ctx.fill()
    _seg(ctx, (B[0] + n[0] * r1, B[1] + n[1] * r1), (B[0] - n[0] * r1, B[1] - n[1] * r1),
         2.6, _hl(brass, 0.2))

    # đầu ngậm (miệng thổi) có dây đồng nối
    _seg(ctx, (M[0] - u[0] * 3, M[1] - u[1] * 3), (M[0] - u[0] * 6 + n[0] * 3, M[1] - u[1] * 6 + n[1] * 3),
         1.4, shade(brass, 0.7), outline=False)
    _circle(ctx, M[0] - u[0] * 1.5, M[1] - u[1] * 1.5, 3.2, shade(brass, 0.8), lw=1.5)
    _circle(ctx, M[0] - u[0] * 2.2, M[1] - u[1] * 2.2 - 0.8, 1.0, HILITE, outline=False)

    # ---- hiệu ứng theo trạng thái
    if call:
        for i in range(3):
            k = (ph * 2 + i / 3.0) % 1.0
            ctx.save()
            ctx.translate(B[0], B[1])
            ctx.rotate(a)
            ctx.arc(0, 0, 10 + 26 * k, -0.7, 0.7)
            ctx.restore()
            _rgba(ctx, (1.0, 0.92, 0.6), 0.7 * (1 - k))
            ctx.set_line_width(2.0)
            ctx.stroke()

    if broke:
        C = (B[0] + n[0] * r1 * 0.5 - u[0] * 5, B[1] + n[1] * r1 * 0.5 - u[1] * 5)
        _seg(ctx, C, (C[0] - u[0] * 6 + n[0] * 2, C[1] - u[1] * 6 + n[1] * 2), 1.2, INK, outline=False)
        _seg(ctx, (C[0] - u[0] * 3, C[1] - u[1] * 3),
             (C[0] - u[0] * 3 + n[0] * 3, C[1] - u[1] * 3 + n[1] * 3), 1.0, INK, outline=False)
        _poly(ctx, [(30, -4), (38, -6), (34, -1)], shade(brass, 0.85), lw=1.2)

    if burn:
        for i in range(4):
            k = (ph + i / 4.0) % 1.0
            x = B[0] - 4 + 6 * k + math.sin(i * 2.3 + k * 6) * 3
            y = B[1] - 6 - 32 * k
            _rgba(ctx, (0.3, 0.28, 0.26), 0.45 * (1 - k))
            ctx.arc(x, y, 4 + 8 * k, 0, TAU)
            ctx.fill()
        for i in range(3):
            _rgba(ctx, (0.9, 0.45, 0.1), 0.6)
            ctx.arc(-15 + i * 14, -2, 2.2, 0, TAU)
            ctx.fill()

    ctx.restore()
