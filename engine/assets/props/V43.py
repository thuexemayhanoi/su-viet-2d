# -*- coding: utf-8 -*-
"""V43 - Loa truyền (đạo cụ chỉ huy Tây Sơn, 1789, Hà Hồi).
Kiểu cắt giấy 2D bằng cairo. Gốc = điểm chạm đất của bệ gỗ, hướng loa sang phải.
100 đơn vị = 1,8 m. state: normal | burning | broken.
Nguồn sáng: trên-trái. Bóng chiếu đổ về phải-sau, vẽ một lần trong group rồi paint alpha."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix

META = {"id": "V43", "ten": "Loa truyền", "length_m": 0.6, "kind": "prop"}

TAU = math.tau
BRASS = (0.78, 0.60, 0.26)
INK = (0.10, 0.07, 0.05)
HILITE = (1.0, 0.97, 0.88)
SHADOW = (0.16, 0.10, 0.07)


def _rgba(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _hl(rgb, k=0.3):
    return mix(rgb, HILITE, k)


def _cast(p):
    """Chiếu điểm lên mặt đất: nguồn sáng trên-trái -> bóng đổ sang phải và hơi lùi ra sau."""
    return (p[0] - p[1] * 0.55, -1.0 + p[1] * 0.10)


def _shadow(ctx, segs, polys, a):
    ctx.push_group()
    _rgba(ctx, SHADOW, 1.0)
    ctx.set_line_cap(1)
    ctx.set_line_join(1)
    for p, q, w in segs:
        P, Q = _cast(p), _cast(q)
        ctx.set_line_width(w)
        ctx.move_to(*P)
        ctx.line_to(*Q)
        ctx.stroke()
    for pts in polys:
        c = [_cast(p) for p in pts]
        ctx.move_to(*c[0])
        for x in c[1:]:
            ctx.line_to(*x)
        ctx.close_path()
        ctx.fill()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def _ellipse(ctx, cx, cy, rx, ry, a):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _rgba(ctx, SHADOW, a)
    ctx.fill()


def _cylinder(ctx, p, q, w, base):
    """Ống gỗ: mặt sáng bên trái, mặt tối bên phải, vệt sáng gắt."""
    _seg(ctx, p, q, w, base)
    dx, dy = q[0] - p[0], q[1] - p[1]
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    off = w * 0.28
    ctx.set_line_cap(1)
    ctx.set_line_width(w * 0.30)
    _rgba(ctx, _hl(base, 0.4))
    ctx.move_to(p[0] + nx * off, p[1] + ny * off)
    ctx.line_to(q[0] + nx * off, q[1] + ny * off)
    ctx.stroke()
    ctx.set_line_width(w * 0.36)
    _rgba(ctx, shade(base, 0.55), 0.92)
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

    a = math.radians(30 if broke else -20)
    u = (math.cos(a), math.sin(a))
    n = (-u[1], u[0])                        # n hướng xuống = phía tối
    M = (-12.0, -84.0 + bob)                 # miệng thổi
    L = 44.0
    B = (M[0] + u[0] * L, M[1] + u[1] * L)   # chuông loa
    r0, r1 = 3.0, 11.5
    sway = (2.5 * math.sin(TAU * ph) if call else 0.0) + (5 if broke else 0.0)
    fl = 17 if not broke else 11

    def cp(t, k=1.0):
        """điểm trên thân loa tại t, lệch k*bán kính theo n (k=1: mặt dưới)."""
        rr = r0 + (r1 - r0) * t
        return (M[0] + u[0] * L * t + n[0] * rr * k, M[1] + u[1] * L * t + n[1] * rr * k)

    # ---- bóng: tiếp xúc đậm + bóng chiếu bám hình
    _ellipse(ctx, 0, -1.0, 27, 3.6, 0.40)
    cone_poly = [cp(0, 1), cp(1, 1), cp(1, -1), cp(0, -1)]
    cloth_poly = [(-14, -71), (-31, -71 + sway * 0.3), (-31, -71 + fl + sway), (-14, -71 + fl)]
    _shadow(ctx, [
        ((-23, -2), (23, -2), 3.0),
        ((0, -7), (0, -68), 5.0),
        ((0, -30), (13, -7), 3.4), ((0, -30), (-13, -7), 3.4), ((0, -30), (3, -9), 3.0),
        ((-14, -70), (14, -70), 5.0),
        (cp(0.3), (0, -68), 2.5), (cp(0.7), (0, -68), 2.5),
    ], [cone_poly, cloth_poly], 0.30)

    # ---- bệ gỗ
    _poly(ctx, [(-20, -8), (20, -8), (24, -4), (-24, -4)], _hl(wood, 0.28), lw=1.5)
    _poly(ctx, [(-24, -4), (24, -4), (24, 0), (-24, 0)], shade(wood, 0.70), lw=1.5)
    _seg(ctx, (-18, -6.5), (18, -6.5), 0.9, shade(wood, 0.6), outline=False)
    _seg(ctx, (-14, -1.8), (14, -1.8), 0.9, shade(wood, 0.5), outline=False)
    _seg(ctx, (-22, -4), (22, -4), 1.3, (0.28, 0.28, 0.27), outline=False)
    _seg(ctx, (-23, -3.2), (-19, -3.2), 0.8, _hl(wood, 0.6), outline=False)
    for sx in (-20, 20):
        _circle(ctx, sx, -2.0, 0.9, (0.3, 0.3, 0.3), outline=False)

    # ---- chân chống: ba chân (một chân sau mờ)
    _seg(ctx, (0, -32), (4, -9), 3.2, shade(wood, 0.5))
    _seg(ctx, (0, -32), (14, -8), 3.8, shade(wood, 0.62))
    _seg(ctx, (0, -32), (-14, -8), 3.8, wood)
    _seg(ctx, (-1.5, -30), (-12.5, -10), 0.9, _hl(wood, 0.45), outline=False)
    _seg(ctx, (-9, -17), (9, -17), 1.6, shade(wood, 0.8))   # thanh giằng
    _seg(ctx, (-9, -17.6), (-2, -17.6), 0.6, _hl(wood, 0.4), outline=False)

    # ---- cột
    _cylinder(ctx, (0, -7), (0, -69), 6.0, wood)
    _seg(ctx, (-4.2, -40), (4.2, -40), 3.6, (0.30, 0.20, 0.10), outline=False)
    _seg(ctx, (-4.2, -40.6), (4.2, -40.6), 1.0, trim, outline=False)
    _seg(ctx, (-4.2, -39.2), (4.2, -39.2), 0.7, shade(brass, 0.5), outline=False)

    # ---- xà ngang
    _seg(ctx, (-4, -66), (4, -66), 3.0, (0.08, 0.05, 0.04), outline=False)  # bóng dưới xà
    _poly(ctx, [(-15, -74), (15, -74), (13, -67), (-13, -67)], shade(wood, 1.05), lw=1.5)
    _seg(ctx, (-13, -73), (13, -73), 1.0, _hl(wood, 0.5), outline=False)
    _seg(ctx, (-13, -68), (13, -68), 1.0, shade(wood, 0.6), outline=False)

    # ---- ngàm chữ Y đỡ thân loa
    _seg(ctx, (0, -72), cp(0.30, 1.0), 3.4, shade(wood, 0.7))
    _seg(ctx, (0, -72), cp(0.66, 1.0), 3.4, wood)
    _seg(ctx, (-1, -72), cp(0.30, 1.15), 0.8, _hl(wood, 0.4), outline=False)
    for t in (0.30, 0.66):
        c = cp(t, 1.0)
        _circle(ctx, c[0], c[1], 1.5, trim, lw=1.0)

    # ---- dải vải đỏ treo trên thanh nhỏ ở đầu xà
    _seg(ctx, (-14, -72), (-31, -72 + sway * 0.3), 1.8, shade(wood, 0.8))
    _circle(ctx, -31, -72 + sway * 0.3, 1.8, trim, lw=1.0)
    ban = [(-16, -71), (-30, -71 + sway * 0.3), (-30 + sway * 0.2, -53 + sway),
           (-23, -58 + sway * 0.7), (-16, -53)]
    _poly(ctx, ban, cloth, lw=1.5)
    _poly(ctx, [(-23, -71), (-16, -71), (-16, -53), (-23, -58 + sway * 0.7)], shade(cloth, 0.62), outline=False)
    _seg(ctx, (-17, -69.5), (-29, -69.5 + sway * 0.3), 1.2, trim, outline=False)
    _seg(ctx, (-18, -65), (-28, -63 + sway * 0.4), 1.0, _hl(cloth, 0.45), outline=False)
    _seg(ctx, (-27, -60), (-21, -61 + sway * 0.3), 0.8, _hl(cloth, 0.35), outline=False)
    for fx in (-27, -22, -17):
        _circle(ctx, fx, -54.5 + sway * 0.4, 1.0, trim, outline=False)

    # ---- loa nón, tô gradient ngang thân
    mid = cp(0.5, 0)
    nn = r0 + (r1 - r0) * 0.5
    g = cairo.LinearGradient(mid[0] - n[0] * nn, mid[1] - n[1] * nn, mid[0] + n[0] * nn, mid[1] + n[1] * nn)
    g.add_color_stop_rgb(0.0, *_hl(brass, 0.6))
    g.add_color_stop_rgb(0.22, *_hl(brass, 0.25))
    g.add_color_stop_rgb(0.58, *brass)
    g.add_color_stop_rgb(0.62, *shade(brass, 0.62))
    g.add_color_stop_rgb(1.0, *shade(brass, 0.45))
    body = [cp(0, -1), cp(1, -1), cp(1, 1), cp(0, 1)]
    ctx.move_to(*body[0])
    for p in body[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_line_width(2.2)
    ctx.set_line_join(1)
    _rgba(ctx, INK)
    ctx.stroke()
    # vệt sáng gắt trên mặt sáng
    _seg(ctx, (cp(0.1, -0.62)[0], cp(0.1, -0.62)[1]), (cp(0.9, -0.62)[0], cp(0.9, -0.62)[1]),
         1.0, HILITE, outline=False)
    # đai vàng
    for t in (0.34, 0.68):
        p, q = cp(t, -1.0), cp(t, 1.0)
        _seg(ctx, p, q, 2.6, trim, outline=False)
        _seg(ctx, (p[0] + u[0] * 1.5, p[1] + u[1] * 1.5), (q[0] + u[0] * 1.5, q[1] + u[1] * 1.5),
             0.8, shade(brass, 0.5), outline=False)

    # miệng loa
    Bc = B
    ctx.save()
    ctx.translate(Bc[0], Bc[1])
    ctx.rotate(a)
    ctx.scale(0.35, 1.0)
    ctx.arc(0, 0, r1 - 1.3, 0, TAU)
    ctx.restore()
    _rgba(ctx, (0.12, 0.08, 0.05))
    ctx.fill()
    _seg(ctx, cp(1, 1.0), cp(1, -1.0), 2.8, _hl(brass, 0.25))
    _seg(ctx, (Bc[0] - n[0] * r1 * 0.8, Bc[1] - n[1] * r1 * 0.8),
         (Bc[0] - n[0] * r1 * 0.2, Bc[1] - n[1] * r1 * 0.2), 0.9, HILITE, outline=False)

    # đầu ngậm
    _circle(ctx, M[0] - u[0] * 1.5, M[1] - u[1] * 1.5, 3.4, shade(brass, 0.8), lw=1.5)
    _circle(ctx, M[0] - u[0] * 2.2, M[1] - u[1] * 2.2 - 0.9, 1.0, HILITE, outline=False)

    # ---- trạng thái
    if call:
        for i in range(3):
            k = (ph * 2 + i / 3.0) % 1.0
            ctx.save()
            ctx.translate(B[0], B[1])
            ctx.rotate(a)
            ctx.arc(0, 0, 12 + 26 * k, -0.7, 0.7)
            ctx.restore()
            _rgba(ctx, (1.0, 0.92, 0.6), 0.7 * (1 - k))
            ctx.set_line_width(2.0)
            ctx.stroke()

    if broke:
        C = cp(0.95, 0.5)
        _seg(ctx, C, (C[0] - u[0] * 7 + n[0] * 2, C[1] - u[1] * 7 + n[1] * 2), 1.2, INK, outline=False)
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
