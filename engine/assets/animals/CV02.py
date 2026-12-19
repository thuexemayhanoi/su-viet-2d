# -*- coding: utf-8 -*-
"""CV02 – Voi tướng (có lọng). Cutout 2D bằng cairo.
Gốc = điểm chạm đất, mặt quay sang phải. 100 đơn vị = 1,8 m.
rider(ctx): gọi sau khi đã translate tới chỗ ngồi trên bành (gốc = sàn bành).
Nếu rider=None, tự vẽ người cưỡi (draw_human) để bành không trống.
Nguồn sáng chính: phía trên-trái (chiếu xuống-phải), bóng đổ lệch sang phải."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, draw_human

META = {"id": "CV02", "ten": "Voi tướng (có lọng)", "height_m": 4.6}

TAU = math.tau
WOOD = (0.42, 0.26, 0.13)
IVORY = (0.94, 0.92, 0.84)
BODY = (0.49, 0.47, 0.46)
LIGHT_DIR = (-0.6, -0.8)  # hướng tới nguồn sáng (trên-trái)


def _lerp(a, b, t):
    return a + (b - a) * t


def _ease(t):
    return t * t * (3 - 2 * t)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _epath(ctx, x, y, rx, ry):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=2.5, a=1.0):
    _epath(ctx, x, y, rx, ry)
    _c(ctx, rgb, a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _shadow(ctx, x, y, rx, ry):
    """Bóng đổ trên mặt đất: lõi đậm, vùng ngoài nhạt, lệch sang phải theo nguồn sáng."""
    _epath(ctx, x + 24, y, rx * 1.05, ry * 1.1)
    _c(ctx, (0.12, 0.08, 0.05), 0.18)
    ctx.fill()
    _epath(ctx, x + 10, y, rx * 0.95, ry)
    _c(ctx, (0.12, 0.08, 0.05), 0.30)
    ctx.fill()
    _epath(ctx, x - 4, y, rx * 0.7, ry * 0.7)
    _c(ctx, (0.12, 0.08, 0.05), 0.22)
    ctx.fill()


def _body_gradient(by, ry):
    """Gradient một nguồn sáng: sáng trên-trái, tối dưới-phải."""
    g = cairo.LinearGradient(-130, by - ry, 130, by + ry)
    hi = mix(BODY, (1, 1, 1), 0.28)
    g.add_color_stop_rgb(0.0, *hi)
    g.add_color_stop_rgb(0.45, *BODY)
    g.add_color_stop_rgb(1.0, *shade(BODY, 0.48))
    return g


def _canopy_path(ctx, cx, cy):
    """Hình lọng: vòm mềm, mép dưới xếp tua (scallop) 6 múi."""
    ctx.move_to(cx - 100, cy + 40)
    ctx.curve_to(cx - 90, cy - 6, cx - 50, cy - 30, cx, cy - 30)
    ctx.curve_to(cx + 50, cy - 30, cx + 90, cy - 6, cx + 100, cy + 40)
    step = 200 / 6
    for i in range(6):
        x0 = cx + 100 - i * step
        x1 = x0 - step
        ctx.curve_to(x0 - 10, cy + 56, x1 + 10, cy + 56, x1, cy + 40)
    ctx.close_path()


def _leg(ctx, top, ang, ln, col, dk, w=30, lit=None, lift=0.0):
    """Chân voi: đùi + cẳng thon dần, nếp da, bàn chân có 3 móng. lift: nhấc gót (px)."""
    foot = _pt(top, ang, ln)
    knee = _pt(top, ang, ln * 0.55)
    foot = (foot[0], foot[1] - lift)
    _seg(ctx, top, knee, w, col)
    _seg(ctx, knee, foot, w * 0.78, col)
    _seg(ctx, (knee[0] + 9, knee[1]), (foot[0] + 7, foot[1] - 12), w * 0.3, dk, outline=False)
    _seg(ctx, (knee[0] - 6, knee[1] + 2), (knee[0] + 6, knee[1] + 4), 1.4, dk, outline=False)
    if lit is not None:
        _seg(ctx, (knee[0] - 8, knee[1] + 4), (foot[0] - 7, foot[1] - 10), w * 0.22, lit, outline=False)
    _ell(ctx, foot[0] + 4, foot[1] - 6, 20, 11, dk, lw=2)
    _ell(ctx, foot[0] + 2, foot[1] - 10, 14, 4, mix(dk, (1, 1, 1), 0.12), outline=False, a=0.6)
    for k in (-8, 0, 8):
        _circle(ctx, foot[0] + 12 + k * 0.4, foot[1] - 3, 2.2, IVORY, outline=False)
    return foot


def _howdah_back(ctx, bx0, bx1, bt, bb):
    _poly(ctx, [(bx0, bt + 4), (bx1, bt + 4), (bx1, bb), (bx0, bb)], shade(WOOD, 0.7))


def _howdah_front(ctx, bx0, bx1, bt, bb, cloth, trim):
    _poly(ctx, [(bx0, bt + 14), (bx1, bt + 14), (bx1, bb), (bx0, bb)], WOOD, lw=2)
    _seg(ctx, (bx0 + 2, bt + 22), (bx1 - 2, bt + 22), 3, trim, outline=False)
    for x in (bx0 + 2, bx1 - 2):
        _seg(ctx, (x, bb), (x, bt - 2), 5, WOOD)
    _poly(ctx, [(bx0 - 8, bt + 2), (bx1 + 8, bt + 2), (bx1 - 4, bt - 10), (bx0 + 4, bt - 10)], cloth, lw=2)
    _seg(ctx, (bx0 - 6, bt + 3), (bx1 + 6, bt + 3), 3, trim, outline=False)


def _canopy(ctx, cx, cy, bt, cloth, trim):
    """Cán lọng (dưới) + tán lọng (sáng trái, tối phải) + tua vàng + núm."""
    wood_d = shade(WOOD, 0.8)
    _seg(ctx, (cx, bt - 10), (cx, cy - 30), 5, wood_d)
    _canopy_path(ctx, cx, cy)
    _c(ctx, cloth)
    ctx.fill_preserve()
    ctx.set_line_width(2.2)
    _c(ctx, OUTLINE)
    ctx.stroke()
    ctx.save()
    _canopy_path(ctx, cx, cy)
    ctx.clip()
    ctx.rectangle(cx + 10, cy - 40, 120, 120)
    _c(ctx, shade(cloth, 0.62), 0.85)
    ctx.fill()
    ctx.rectangle(cx - 120, cy - 40, 110, 40)
    _c(ctx, mix(cloth, (1, 1, 0.9), 0.25), 0.55)
    ctx.fill()
    ctx.restore()
    step = 200 / 6
    for i in range(6):
        x = cx + 100 - (i + 0.5) * step
        _seg(ctx, (x, cy + 48), (x, cy + 64), 2.2, trim)
        _circle(ctx, x, cy + 66, 2.5, trim, outline=False)
    _circle(ctx, cx, cy - 36, 5, trim)


def _head(ctx, hx, hy, anim, ph, trim, moving=False):
    dark = shade(BODY, 0.72)
    _ell(ctx, hx, hy, 52, 50, BODY)
    _ell(ctx, hx + 18, hy + 20, 26, 18, dark, outline=False, a=0.35)
    flap = 4 * math.sin(TAU * ph * 2) if anim != "dead" else 0.0
    _ell(ctx, hx - 22, hy + 6 + flap, 36, 44, BODY)
    _ell(ctx, hx - 34, hy + 2 + flap, 14, 30, mix(BODY, (1, 1, 1), 0.18), outline=False, a=0.6)
    _ell(ctx, hx - 10, hy + 10 + flap, 8, 30, dark, outline=False, a=0.55)
    ex, ey = hx + 22, hy - 12
    _circle(ctx, ex, ey, 4.4, (0.06, 0.04, 0.03), outline=False)
    _circle(ctx, ex + 1.5, ey - 1.5, 1.3, (1, 1, 1), outline=False)
    if anim == "attack":
        _seg(ctx, (hx + 10, hy - 26), (hx + 32, hy - 20), 3, OUTLINE, outline=False)
    else:
        _seg(ctx, (ex - 7, ey - 9), (ex + 7, ey - 8), 2.5, OUTLINE, outline=False)


def draw(ctx, kit, anim="walk", ph=0.0, rider=None):
    """gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
       anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
       rider: hàm vẽ người cưỡi (gọi sau translate tới sàn bành). None -> dùng người mặc định."""
    cloth = hex2rgb(kit.get("mau_co", "#B71C1C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    dark = shade(BODY, 0.72)
    ph = ph % 1.0
    lie = 0.0
    if anim == "die":
        lie = _ease(min(1.0, ph * 1.25))
    elif anim == "dead":
        lie = 1.0
    s = math.sin(TAU * ph)
    c2 = math.cos(TAU * ph)
    moving = anim in ("walk", "run", "attack")
    amp = {"walk": 34, "run": 48, "attack": 40}.get(anim, 0)
    bob = (6.0 if anim in ("run", "attack") else (4.5 if anim == "walk" else 1.0)) * abs(s)
    bob *= (1 - lie)
    roll = (4.0 * s if moving else 0.0) * (1 - lie)
    atk_k = 0.0
    if anim == "attack":
        atk_k = math.sin(math.pi * min(1.0, ph / 0.6)) if ph < 0.6 else 0.0
    lift = -150 * atk_k                                   # vòi nhấc rõ khi rống
    nod = 14 * atk_k * (1 - lie)                          # đầu ngẩng khi rống
    ride = 3.5 * abs(c2) * (1 - lie) if moving else 0.0   # bành + người nhún theo bước

    by = _lerp(-175, -62, lie) - bob
    ry = _lerp(80, 56, lie)
    rx = 130
    legtop = _lerp(-120, -58, lie) - bob * 0.5
    hx = _lerp(130, 150, lie) + roll * 0.4
    hy = _lerp(-205, -38, lie) - bob - 22 * atk_k * (1 - lie) - nod + (2.5 * s if moving else 0.0) * (1 - lie)

    _shadow(ctx, 0, 4, rx + 40 + 50 * lie, 14 + 6 * lie)

    def leg_ang(off, back):
        a = amp * math.sin(TAU * (ph + off)) if amp else 2.0 * s
        return _lerp(a, -78 if back else 78, lie)

    def leg_lift(off):
        # gót nhấc lên khi chân đang đưa về trước
        return max(0.0, math.sin(TAU * (ph + off))) * 10 * (1 - lie) if moving else 0.0

    # chân xa (tối hơn)
    for x, off, back in ((-76, 0.5, True), (64, 0.0, False)):
        _leg(ctx, (x, legtop), leg_ang(off, back), 118, dark, shade(dark, 0.85), w=28,
             lift=leg_lift(off))

    # đuôi đung đưa mạnh theo bước
    tail_sw = 18 * c2 if moving else 0.0
    tail_end = (_lerp(-142, -158, lie), _lerp(-120, -70, lie) - bob + tail_sw)
    _seg(ctx, (-124, by - 15), (tail_end[0], tail_end[1] - 10), 6, shade(BODY, 0.8))
    _seg(ctx, (-124, by - 15), tail_end, 5, shade(BODY, 0.8))
    _circle(ctx, tail_end[0], tail_end[1] + 6, 6, dark)

    # thân: gradient một nguồn sáng + khối tối
    _epath(ctx, 0, by, rx, ry)
    ctx.set_source(_body_gradient(by, ry))
    ctx.fill_preserve()
    ctx.set_line_width(2.5)
    _c(ctx, OUTLINE)
    ctx.stroke()
    ctx.save()
    _epath(ctx, 0, by, rx, ry)
    ctx.clip()
    _ell(ctx, 0, by + ry * 0.62, rx * 1.0, ry * 0.5, shade(BODY, 0.55), outline=False, a=0.55)
    _ell(ctx, 120, by, 60, ry * 1.2, shade(BODY, 0.5), outline=False, a=0.6)
    _ell(ctx, -60, by - ry * 0.5, 60, ry * 0.22, (0.78, 0.76, 0.74), outline=False, a=0.5)
    ctx.restore()

    # chân gần
    for x, off, back in ((-56, 0.0, True), (84, 0.5, False)):
        _leg(ctx, (x, legtop), leg_ang(off, back), 118, BODY, dark, w=30,
             lit=mix(BODY, (1, 1, 1), 0.28), lift=leg_lift(off))

    # tấm phủ (gradient sáng trái, tối phải)
    cap_top = by - ry + 8
    cap_bot = by + ry * 0.42
    n = 6
    span = 156 / n
    pts = [(-80, cap_top), (66, cap_top), (76, cap_bot - 6)]
    for i in range(n):
        xa = 76 - i * span
        pts.append((xa - span, cap_bot + (12 if i % 2 == 0 else 3)))
    _poly(ctx, pts, cloth, lw=2.2)
    ctx.save()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.clip()
    _ell(ctx, 80, by, 60, ry * 1.2, dark, outline=False, a=0.45)
    _ell(ctx, -60, cap_top + 6, 70, 14, mix(cloth, (1, 1, 0.9), 0.3), outline=False, a=0.35)
    ctx.restore()
    _seg(ctx, (-80, cap_top + 4), (66, cap_top + 4), 5, trim)
    _seg(ctx, (76, cap_bot - 6), (-80, cap_bot - 6), 2.5, trim)
    for x in (-50, -20, 10, 40):
        cy_ = by + 6
        _poly(ctx, [(x, cy_ - 9), (x + 8, cy_), (x, cy_ + 9), (x - 8, cy_)], trim, lw=1.2)

    # bành (lùi) -> người cưỡi -> bành (trước); tất cả nhún theo ride
    bx0, bx1 = -58, 42
    bt = cap_top - 26 - ride
    bb = cap_top + 4 - ride
    _howdah_back(ctx, bx0, bx1, bt, bb)
    ctx.save()
    ctx.translate(-8, bb - 2)
    ctx.scale(1.18, 1.18)                     # người cưỡi lớn hơn để đọc được
    if rider is not None:
        rider(ctx)
    else:
        rk = "attack" if anim == "attack" else ("walk" if moving else "idle")
        draw_human(ctx, kit, "archer", rk, ph, 1.0, seated=True)
    ctx.restore()
    _howdah_front(ctx, bx0, bx1, bt, bb, cloth, trim)

    # lọng che
    _canopy(ctx, -30, bt - 150, bt, cloth, trim)

    # đầu + vòi + ngà
    roaring = anim == "attack" and 0.25 < ph < 0.8
    if roaring:
        _ell(ctx, hx + 44, hy + 26, 13, 8, (0.28, 0.06, 0.06), lw=1.5)
        _ell(ctx, hx + 44, hy + 30, 7, 3.5, (0.85, 0.45, 0.45), outline=False)
    _head(ctx, hx, hy, anim, ph, trim, moving)

    # vòi: đung đưa theo bước, nhấc hẳn khi tấn công
    sway = (20 * math.sin(TAU * ph) if moving else 4 * math.sin(TAU * ph)) if lie < 0.5 else 0.0
    p0 = (hx + 36, hy + 22)
    p1 = (hx + 74, hy + 60 + lift * 0.3)
    p2 = (hx + 62 + sway, hy + 125 + lift * 0.6)
    p3 = (hx + 78 + sway * 1.4, hy + 170 + lift)
    ctx.move_to(*p0)
    ctx.curve_to(p1[0], p1[1], p2[0], p2[1], p3[0], p3[1])
    ctx.set_line_width(26)
    _c(ctx, OUTLINE)
    ctx.stroke_preserve()
    ctx.set_line_width(21)
    _c(ctx, BODY)
    ctx.stroke()
    ctx.move_to(*mix(p2, p3, 0.6))
    ctx.curve_to(p3[0] - 2, p3[1] - 30, p3[0] - 1, p3[1] - 15, p3[0], p3[1])
    ctx.set_line_width(15)
    _c(ctx, OUTLINE)
    ctx.stroke_preserve()
    ctx.set_line_width(11)
    _c(ctx, BODY)
    ctx.stroke()
    _ell(ctx, p3[0], p3[1], 10, 9, dark)
    _ell(ctx, p3[0] + 0.5, p3[1] + 2, 5, 3, dark, outline=False)
    for t in (0.35, 0.6, 0.8):
        a = mix(p0, p3, t)
        _seg(ctx, (a[0] - 9, a[1]), (a[0] + 9, a[1] + 2), 1.4, dark, outline=False)

    # ngà: có viền, cong lên nhẹ, gốc giấu sau má
    t0 = (hx + 30, hy + 24)
    tm = (hx + 74, hy + 36)
    t1 = (hx + 108, hy + 46)
    ctx.move_to(*t0)
    ctx.curve_to(tm[0], tm[1], tm[0] + 14, tm[1] - 2, t1[0], t1[1])
    ctx.set_line_width(10)
    _c(ctx, OUTLINE)
    ctx.stroke_preserve()
    ctx.set_line_width(6.5)
    _c(ctx, IVORY)
    ctx.stroke()
    ctx.move_to(t0[0] + 4, t0[1] + 2)
    ctx.curve_to(tm[0], tm[1] + 1, tm[0] + 14, tm[1] - 3, t1[0] - 2, t1[1] - 1)
    ctx.set_line_width(1.6)
    _c(ctx, (0.78, 0.74, 0.66))
    ctx.stroke()

    # sóng âm khi rống
    if roaring:
        for k in range(3):
            a = 0.55 - 0.15 * k
            ctx.set_line_width(3)
            _c(ctx, (1, 1, 1), a)
            ctx.arc(hx + 66, hy + 20, 26 + k * 16, -0.55, 0.55)
            ctx.stroke()
