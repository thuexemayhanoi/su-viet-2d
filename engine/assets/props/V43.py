# -*- coding: utf-8 -*-
"""V43 - Loa truyền (đạo cụ chỉ huy Tây Sơn, 1789, Hà Hồi).
Kiểu cắt giấy 2D bằng cairo. Gốc = điểm chạm đất của bệ gỗ, hướng loa sang phải.
100 đơn vị = 1,8 m. state: normal | burning | broken."""
import math
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix

META = {"id": "V43", "ten": "Loa truyền", "length_m": 0.6, "kind": "prop"}

TAU = math.tau
LIGHT = (-0.6, -0.8)          # nguồn sáng ở trên-trái; bóng đổ rơi về phải-dưới
BRASS = (0.78, 0.60, 0.26)
WOOD = (0.46, 0.30, 0.16)
INK = (0.10, 0.07, 0.05)


def _rgba(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ground_shadow(ctx, cx, cy, rx, ry, a):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _rgba(ctx, (0.05, 0.03, 0.02), a)
    ctx.fill()


def _puff(ctx, x, y, r, a, rgb=(0.3, 0.28, 0.26)):
    _rgba(ctx, rgb, a)
    ctx.arc(x, y, r, 0, TAU)
    ctx.fill()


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
    # bóng đổ: tiếp xúc đậm + bóng chiếu nhạt lệch theo nguồn sáng
    _ground_shadow(ctx, 14, -1.0, 34, 5.0, 0.22)
    _ground_shadow(ctx, 0, -1.2, 22, 3.0, 0.40)

    # bệ gỗ và thanh chống chéo (phía phải nằm trong bóng)
    _poly(ctx, [(-20, -7), (20, -7), (23, 0), (-23, 0)], wood)
    _seg(ctx, (-19, -8.5), (19, -8.5), 1.2, mix(wood, (1, 1, 1), 0.25), outline=False)
    _seg(ctx, (0, -30), (13, -7), 3.5, shade(wood, 0.75))
    _seg(ctx, (0, -30), (-13, -7), 3.5, wood)

    # trụ đứng + đường sáng bên trái
    _seg(ctx, (0, -7), (0, -68), 5, wood)
    _seg(ctx, (-1.4, -9), (-1.4, -62), 1.3, mix(wood, (1, 1, 1), 0.3), outline=False)

    # xà ngang gác loa (hai cọc đỡ phía sau miệng loa)
    _poly(ctx, [(-13, -73), (13, -73), (11, -66), (-11, -66)], wood)
    _seg(ctx, (-11, -72.5), (11, -72.5), 1.0, mix(wood, (1, 1, 1), 0.3), outline=False)
    _seg(ctx, (-12, -70), (-11, -80 + bob), 3.2, wood)
    _seg(ctx, (-4, -70), (-7, -79 + bob), 3.2, shade(wood, 0.8))

    # dải vải đỏ treo bên trái xà (dao động khi gọi, rũ khi hỏng)
    sway = (3 * math.sin(TAU * ph) if call else 0.0) + (6 if broke else 0.0)
    fl = 9 if broke else 14
    _poly(ctx, [(-13, -72), (-27, -70 + sway), (-28, -70 + fl + sway), (-13, -64 + fl * 0.5)], cloth)
    _seg(ctx, (-15, -68), (-26, -62 + sway), 1.2, mix(cloth, (1, 1, 1), 0.25), outline=False)
    _seg(ctx, (-13, -64 + fl * 0.5), (-14, -58 + fl * 0.5), 1.5, trim)

    # ---- loa: nón dẹt nghiêng lên phải (hỏng: rũ xuống)
    a = math.radians(28 if broke else -18)
    u = (math.cos(a), math.sin(a))          # trục loa, từ miệng ra chuông
    n = (-u[1], u[0])                        # pháp tuyến; n hướng xuống = phía tối
    M = (-10.0, -82.0 + bob)                 # miệng loa
    L = 34.0                                 # dài ~0,6 m
    B = (M[0] + u[0] * L, M[1] + u[1] * L)   # chuông loa
    r0, r1 = 2.6, 8.5

    body = [(M[0] + n[0] * r0, M[1] + n[1] * r0), (B[0] + n[0] * r1, B[1] + n[1] * r1),
            (B[0] - n[0] * r1, B[1] - n[1] * r1), (M[0] - n[0] * r0, M[1] - n[1] * r0)]
    _poly(ctx, body, brass, lw=2)
    # ánh sáng phía trên (đối diện nguồn sáng ở trên-trái: sáng hơn mặt trên)
    hl_col = mix(brass, (1, 1, 0.9), 0.45)
    _poly(ctx, [(M[0] - n[0] * r0 * 0.4, M[1] - n[1] * r0 * 0.4),
                (B[0] - n[0] * r1 * 0.55, B[1] - n[1] * r1 * 0.55),
                (B[0] - n[0] * r1 * 0.85, B[1] - n[1] * r1 * 0.85),
                (M[0] - n[0] * r0 * 0.7, M[1] - n[1] * r0 * 0.7)], hl_col, outline=False)
    # mảng tối phía dưới
    _poly(ctx, [(M[0] + n[0] * r0 * 0.4, M[1] + n[1] * r0 * 0.4),
                (B[0] + n[0] * r1 * 0.5, B[1] + n[1] * r1 * 0.5),
                (B[0] + n[0] * r1, B[1] + n[1] * r1),
                (M[0] + n[0] * r0, M[1] + n[1] * r0)], shade(brass, 0.68), outline=False)
    # vành đồng trang trí
    for t in (0.36, 0.72):
        p = (M[0] + u[0] * L * t, M[1] + u[1] * L * t)
        rr = r0 + (r1 - r0) * t
        _seg(ctx, (p[0] + n[0] * rr, p[1] + n[1] * rr), (p[0] - n[0] * rr, p[1] - n[1] * rr),
             2.2, trim, outline=False)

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
         2.6, mix(brass, (1, 1, 1), 0.2))

    # đầu ngậm (miệng thổi)
    _circle(ctx, M[0] - u[0] * 1.5, M[1] - u[1] * 1.5, 3.2, shade(brass, 0.8), lw=1.5)

    # ---- hiệu ứng theo trạng thái
    if call:
        # sóng âm lan ra từ chuông, mờ dần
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
        # vết nứt trên thân và mảnh vỡ rơi xuống đất
        C = (B[0] + n[0] * r1 * 0.5 - u[0] * 5, B[1] + n[1] * r1 * 0.5 - u[1] * 5)
        _seg(ctx, C, (C[0] - u[0] * 6 + n[0] * 2, C[1] - u[1] * 6 + n[1] * 2), 1.2, INK, outline=False)
        _seg(ctx, (C[0] - u[0] * 3, C[1] - u[1] * 3), (C[0] - u[0] * 3 + n[0] * 3, C[1] - u[1] * 3 + n[1] * 3),
             1.0, INK, outline=False)
        _poly(ctx, [(30, -4), (38, -6), (34, -1)], shade(brass, 0.85), lw=1.2)

    if burn:
        # khói bốc lên từ chuông, tàn sém quanh bệ
        for i in range(4):
            k = (ph + i / 4.0) % 1.0
            x = B[0] - 4 + 6 * k + math.sin(i * 2.3 + k * 6) * 3
            y = B[1] - 6 - 32 * k
            _puff(ctx, x, y, 4 + 8 * k, 0.45 * (1 - k))
        for i in range(3):
            _puff(ctx, -15 + i * 14, -2, 2.2, 0.6, (0.9, 0.45, 0.1))

    ctx.restore()
