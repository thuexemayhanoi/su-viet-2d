# -*- coding: utf-8 -*-
"""V43 - Loa truyền (loa gọi hàng), thời Tây Sơn, trận Hà Hồi 1789.

Đạo cụ đặt trên giá gỗ ba chân. Gốc tọa độ = điểm chạm đất ở chân giá giữa,
hướng miệng loa sang phải. 100 đơn vị = 1,8 m.
Thân loa gỗ sơn đỏ nâu loe mạnh về miệng, ba đai đồng sẫm, đầu thổi đồng.
Nguồn sáng từ trên-trái: mặt trên thân loa sáng, nửa dưới và mặt sau của
chân giá khuất sáng, bóng đổ nằm về phía phải.
Không chữ, không máu, không random toàn cục."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

TAU = math.tau
META = {"id": "V43", "ten": "Loa truyền", "length_m": 0.9, "kind": "prop"}

WOOD = (0.44, 0.28, 0.15)
LACQ = (0.58, 0.20, 0.12)      # sơn đỏ nâu
BRONZE = (0.70, 0.55, 0.26)
BRONZE_DK = (0.42, 0.30, 0.12)  # đồng sẫm cho đai
RIM_DARK = (0.10, 0.06, 0.04)
CHAR = (0.16, 0.10, 0.07)
HILITE = (1.0, 0.92, 0.75)
CORD = (0.30, 0.20, 0.10)


def _set(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _outline(ctx, pts, lw=1.8):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_line_width(lw)
    _set(ctx, OUTLINE)
    ctx.stroke()


def _ground_shadow(ctx, burning=False):
    # bóng đổ dưới đất lệch về phải (nguồn sáng trên-trái): bóng khối + bóng tiếp xúc
    for cx, rx, ry, a in ((14, 48, 7, 0.22), (6, 30, 4.5, 0.38), (2, 14, 2.5, 0.55)):
        ctx.save()
        ctx.translate(cx, 1)
        ctx.scale(rx, ry)
        ctx.arc(0, 0, 1, 0, TAU)
        ctx.restore()
        _set(ctx, RIM_DARK, a)
        ctx.fill()


def _stand(ctx, char=False):
    """Giá gỗ ba chân, chốt ở PV, trục ngang và hai cữ đỡ thân loa."""
    PV = (0.0, -34.0)
    wood = CHAR if char else WOOD
    lit = mix(wood, (0.85, 0.62, 0.35), 0.22)
    dark = shade(wood, 0.55)
    # chân phía sau (khuất sáng, tối nhất)
    _seg(ctx, PV, (-22, 0), 5, dark)
    # chân giữa
    _seg(ctx, PV, (-1, 0), 5.5, shade(wood, 0.85))
    # chân phía trước (đón sáng)
    _seg(ctx, PV, (24, 0), 5.5, lit)
    # trục ngang và viền sáng trên trục
    _seg(ctx, (-9, -34), (12, -34), 5, wood)
    _seg(ctx, (-8, -36.5), (11, -36.5), 1.4, mix(wood, HILITE, 0.35), outline=False)
    # hai cữ đỡ thân loa, cữ trước đón sáng
    _seg(ctx, (-4, -34), (-1, -58), 4, shade(wood, 0.7))
    _seg(ctx, (10, -34), (19, -62), 4, lit)
    # chốt đồng
    _circle(ctx, PV[0], PV[1], 3, BRONZE, lw=1.2)


def _flared(ctx, M, ang, L, r0, r1, body, hoop, hoops=(), p=2.2):
    """Thân loa loe mạnh về miệng (r0 -> r1 theo t**p).
    Trả về (điểm cuối trục, góc trục). Nửa trên sáng, nửa dưới tối rõ."""
    a = math.radians(ang)
    d = (math.cos(a), math.sin(a))
    n = (-d[1], d[0])                 # n hướng xuống: phía khuất sáng
    N = 14
    cen, top, bot = [], [], []
    for i in range(N + 1):
        t = i / N
        r = r0 + (r1 - r0) * (t ** p)
        c = (M[0] + d[0] * L * t, M[1] + d[1] * L * t)
        cen.append(c)
        top.append((c[0] - n[0] * r, c[1] - n[1] * r))
        bot.append((c[0] + n[0] * r, c[1] + n[1] * r))
    outer = top + bot[::-1]
    _poly(ctx, outer, body, outline=False)
    # nửa dưới khuất sáng: tối rõ để tách khối
    lower = cen + bot[::-1]
    ctx.move_to(*lower[0])
    for q in lower[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    _set(ctx, shade(body, 0.52))
    ctx.fill()
    _outline(ctx, outer, lw=2.2)
    # vệt sáng dọc phía trên, bám theo đường loe
    ctx.move_to(*mix(cen[1], top[1], 0.45))
    for i in range(2, N - 1):
        ctx.line_to(*mix(cen[i], top[i], 0.45))
    ctx.set_line_cap(1)
    ctx.set_line_width(2.6)
    _set(ctx, mix(body, HILITE, 0.42))
    ctx.stroke()
    # đai đồng sẫm: dày, có viền sáng ở mép trên
    for t in hoops:
        i = int(round(t * N))
        tp, bt = top[i], bot[i]
        ext = 1.6
        q1 = (tp[0] - n[0] * ext, tp[1] - n[1] * ext)
        q2 = (bt[0] + n[0] * ext, bt[1] + n[1] * ext)
        _seg(ctx, q1, q2, 3.4, hoop, outline=False)
        _seg(ctx, (q1[0] + n[0] * 0.5, q1[1] + n[1] * 0.5), (q2[0] - 0.5, q2[1]),
             0.9, mix(hoop, HILITE, 0.4), outline=False)
    # đầu thổi đồng ở cuống
    _circle(ctx, M[0], M[1], r0 + 1.0, BRONZE, lw=1.2)
    return cen[-1], ang


def _bell(ctx, B, a, r, hoop):
    """Miệng loa: vành đồng dày, lòng tối có chiều sâu, vệt sáng trên vành.
    Nhìn xiên nên dẹt theo trục (scale 0.45 dọc trục)."""
    def ell(rr):
        ctx.save()
        ctx.translate(B[0], B[1])
        ctx.rotate(a)
        ctx.scale(0.45, 1.0)
        ctx.arc(0, 0, rr, 0, TAU)
        ctx.restore()
    ell(r + 3.2)
    _set(ctx, hoop)
    ctx.fill()
    ell(r + 1.0)
    _set(ctx, mix(hoop, RIM_DARK, 0.5))
    ctx.fill()
    ell(r - 2.0)
    _set(ctx, RIM_DARK)
    ctx.fill()
    # vệt sáng trên vành (phía trên-trái)
    ctx.save()
    ctx.translate(B[0], B[1])
    ctx.rotate(a)
    ctx.scale(0.45, 1.0)
    ctx.arc(0, 0, r + 2.2, math.pi * 1.12, math.pi * 1.88)
    ctx.restore()
    ctx.set_line_width(1.6)
    _set(ctx, mix(hoop, HILITE, 0.6))
    ctx.stroke()


def _sound(ctx, B, ang, ph):
    """Ba vòng sóng âm lan ra từ miệng loa, mờ dần."""
    a = math.radians(ang)
    cx = B[0] + math.cos(a) * 3
    cy = B[1] + math.sin(a) * 3
    for i in range(3):
        f = (ph + i / 3.0) % 1.0
        r = 12 + 46 * f
        ctx.new_path()
        ctx.arc(cx, cy, r, a - 0.55, a + 0.55)
        ctx.set_line_width(2.4)
        _set(ctx, (1.0, 0.96, 0.82), 0.85 * (1.0 - f))
        ctx.stroke()


def _fire(ctx, ph):
    """Lửa nhỏ bén chân giá và khói bốc lên (trạng thái burning)."""
    for i in range(5):
        x = -20 + i * 10.5
        h = 10 + 7 * abs(math.sin(TAU * ph * 1.5 + i * 1.3))
        ctx.move_to(x - 4, 0)
        ctx.curve_to(x - 6, -h * 0.5, x - 1, -h * 0.7, x, -h)
        ctx.curve_to(x + 1, -h * 0.7, x + 6, -h * 0.5, x + 4, 0)
        ctx.close_path()
        _set(ctx, mix((1.0, 0.65, 0.18), (0.85, 0.18, 0.05), i / 5.0))
        ctx.fill()
        ctx.move_to(x - 2, 0)
        ctx.curve_to(x - 2.5, -h * 0.4, x, -h * 0.5, x + 0.5, -h * 0.6)
        ctx.curve_to(x + 1, -h * 0.4, x + 2.5, -h * 0.3, x + 2, 0)
        ctx.close_path()
        _set(ctx, (1.0, 0.92, 0.55), 0.9)
        ctx.fill()
    for k in range(3):
        f = (ph + k / 3.0) % 1.0
        x = 8 + 6 * math.sin(TAU * (f + k))
        y = -92 - 60 * f
        _circle(ctx, x, y, 5 + 8 * f, (0.30, 0.28, 0.27), outline=False)


def _cord(ctx, M, d, n, t, L, r_at):
    """Dây buộc từ thân loa xuống trục ngang giá, đọc được là loa được cố định."""
    c = (M[0] + d[0] * L * t, M[1] + d[1] * L * t)
    p = (c[0] - n[0] * r_at, c[1] - n[1] * r_at)
    _seg(ctx, p, (-1.0, -34.0), 1.8, CORD, outline=False)


def draw(ctx, kit=None, anim="idle", ph=0.0, state="normal"):
    """Gốc = điểm chạm đất chân giá giữa; miệng loa hướng phải.
    anim: idle | call (loa rung, phát sóng âm). state: normal | burning | broken."""
    kit = kit or {}
    trim = hex2rgb(kit.get("mau_vien", "#C9A227"))
    body = mix(LACQ, trim, 0.06)
    hoop = mix(trim, BRONZE_DK, 0.45)

    ang = -14.0
    if anim == "call":
        ang += 1.5 * math.sin(TAU * ph)
    M = (-26.0, -60.0)
    L, r0, r1 = 52.0, 6.0, 20.0          # loa ngắn, loe mạnh, miệng rộng
    burning = state == "burning"
    broken = state == "broken"

    ctx.save()
    ctx.set_line_cap(1)
    ctx.set_line_join(1)

    _ground_shadow(ctx, burning)
    if burning:
        _fire(ctx, ph)
    _stand(ctx, char=burning)

    if not broken:
        B, ang_out = _flared(ctx, M, ang, L, r0, r1, body, hoop,
                             hoops=(0.26, 0.55, 0.82))
        a = math.radians(ang)
        d = (math.cos(a), math.sin(a))
        n = (-d[1], d[0])
        _cord(ctx, M, d, n, 0.55, L, 0.0)
        _bell(ctx, B, math.radians(ang_out), r1, hoop)
        if anim == "call":
            _sound(ctx, B, ang_out, ph)
    else:
        # thân gãy: khúc gốc giữ trên giá, khúc miệng rơi chệch hướng
        L1 = L * 0.56
        rm = r0 + (r1 - r0) * (0.56 ** 2.2)
        K, _ = _flared(ctx, M, ang, L1, r0, rm, body, hoop, hoops=(0.40,))
        a = math.radians(ang)
        d = (math.cos(a), math.sin(a))
        n = (-d[1], d[0])
        # vết nứt đen ngang qua thân
        _seg(ctx, (K[0] - n[0] * rm - 0.5, K[1] - n[1] * rm),
             (K[0] + n[0] * rm + 0.5, K[1] + n[1] * rm), 2.2, RIM_DARK, outline=False)
        ang2 = ang + 34
        K2 = (K[0] + 3.0, K[1] + 6.0)
        B, ang_out = _flared(ctx, K2, ang2, L - L1 - 3, rm, r1, body, hoop,
                             hoops=(0.55,), p=1.4)
        _bell(ctx, B, math.radians(ang_out), r1, hoop)

    ctx.restore()
