# -*- coding: utf-8 -*-
"""CV05 - Ngựa Việt (horse_small): ngựa nhỏ con, vẽ kiểu cắt giấy 2D bằng cairo.

Gốc tọa độ = điểm chạm đất, quay mặt sang phải. 100 đơn vị = 1,8 m.
Ánh sáng: một nguồn sáng chính từ phía trên-bên trái (mặt sáng ở trên-trái, mặt tối ở dưới-phải).
"""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "CV05", "ten": "Ngựa Việt", "height_m": 1.35, "engine_type": "horse_small"}

TAU = math.tau
COAT = (0.47, 0.31, 0.18)
COAT_LIGHT = mix(COAT, (1.0, 0.95, 0.85), 0.30)
COAT_SHADOW = shade(COAT, 0.62)
COAT_DEEP = shade(COAT, 0.45)
DARK = (0.13, 0.09, 0.06)
HOOF = (0.10, 0.07, 0.05)
EYE = (0.05, 0.03, 0.02)
LEATHER = (0.25, 0.15, 0.08)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _quad(p, q, w1, w2):
    dx, dy = q[0] - p[0], q[1] - p[1]
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    return [(p[0] + nx * w1 / 2, p[1] + ny * w1 / 2), (q[0] + nx * w2 / 2, q[1] + ny * w2 / 2),
            (q[0] - nx * w2 / 2, q[1] - ny * w2 / 2), (p[0] - nx * w1 / 2, p[1] - ny * w1 / 2)]


def _fillpoly(ctx, pts, rgb):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _c(ctx, rgb)
    ctx.fill()


def _limb(ctx, pts, ws, col, light=True):
    """Chi tiết chân liền khối: viền một lượt rồi tô một lượt để khớp không bị gãy nét."""
    for i in range(len(pts) - 1):
        _fillpoly(ctx, _quad(pts[i], pts[i + 1], ws[i] + 3.2, ws[i + 1] + 3.2), OUTLINE)
    for p, w in zip(pts, ws):
        ctx.arc(p[0], p[1], w / 2 + 1.6, 0, TAU)
        _c(ctx, OUTLINE)
        ctx.fill()
    for i in range(len(pts) - 1):
        _fillpoly(ctx, _quad(pts[i], pts[i + 1], ws[i], ws[i + 1]), col)
    for p, w in zip(pts, ws):
        ctx.arc(p[0], p[1], w / 2, 0, TAU)
        _c(ctx, col)
        ctx.fill()
    if light:  # vệt sáng phía trước-trái, vệt tối phía sau-phải
        hl = mix(col, (1, 0.93, 0.8), 0.28)
        dk = shade(col, 0.68)
        for i in range(len(pts) - 1):
            q = _quad(pts[i], pts[i + 1], ws[i], ws[i + 1])
            _seg(ctx, mix(q[3], pts[i], 0.35), mix(q[2], pts[i + 1], 0.35), 1.6, hl, outline=False)
            _seg(ctx, mix(q[0], pts[i], 0.3), mix(q[1], pts[i + 1], 0.3), 1.6, dk, outline=False)


def _hoof(ctx, foot, ang):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (math.cos(a), -math.sin(a))
    p1 = (foot[0] - n[0] * 4.4, foot[1] - n[1] * 4.4)
    p2 = (foot[0] + n[0] * 5.4, foot[1] + n[1] * 5.4)
    p3 = (p2[0] + d[0] * 5 + n[0] * 1.2, p2[1] + d[1] * 5 + n[1] * 1.2)
    p4 = (p1[0] + d[0] * 5, p1[1] + d[1] * 5)
    _poly(ctx, [p1, p2, p3, p4], HOOF, lw=1.0)
    _seg(ctx, mix(p1, p4, 0.2), mix(p2, p3, 0.2), 1.0, (0.35, 0.28, 0.24), outline=False)


def _pose(anim, ph):
    s = math.sin(TAU * ph)
    P = dict(bob=0.0, nod=0.0, tail=0.0, rot=0.0, offs=(0.0, 0.0, 0.0, 0.0), amp=0.0, bend=0.0, pitch=0.0)
    if anim == "walk":
        P.update(offs=(0.25, 0.75, 0.0, 0.5), amp=20, bend=22,
                 bob=1.6 * abs(math.sin(2 * math.pi * ph * 2 / 2)) , nod=2.5 * s, tail=4.0 * s, pitch=0.8 * s)
    elif anim == "run":
        P.update(offs=(0.0, 0.5, 0.25, 0.75), amp=34, bend=40,
                 bob=5.0 * abs(s), nod=3.5 * s, tail=10.0 * s, pitch=-2.5 * s)
    elif anim == "attack":
        P.update(offs=(0.0, 0.5, 0.25, 0.75), amp=38, bend=44,
                 bob=4.0 * abs(s), nod=6.0 + 2.0 * s, tail=9.0 * s, pitch=-3 - 2 * s)
    elif anim == "die":
        k = min(1.0, ph * 1.2)
        P.update(offs=(0.0, 0.5, 0.25, 0.75), amp=26 * (1 - 0.5 * ph), bend=20,
                 rot=88 * k, nod=10 * ph, tail=3.0 * s * (1 - ph))
    elif anim == "dead":
        P.update(rot=88, nod=8, amp=0)
    else:
        P.update(bob=0.8 * s, nod=1.5 * s, tail=5.0 * s)
    return P


def _fall_shift(rot_deg):
    r = math.radians(rot_deg)
    c, s = math.cos(r), math.sin(r)
    pts = [(100, -110), (92, -84), (-46, -70), (-40, -40), (40, -40), (0, 0), (40, 0), (-30, 0)]
    return max(0.0, max(x * s + y * c for x, y in pts))


def _torso_path(ctx, b):
    ctx.move_to(-50, -62 - b)
    ctx.curve_to(-47, -84 - b, -30, -91 - b, -8, -89 - b)
    ctx.curve_to(16, -90 - b, 36, -91 - b, 46, -80 - b)
    ctx.curve_to(55, -70 - b, 53, -52 - b, 40, -44 - b)
    ctx.curve_to(20, -37 - b, -20, -36 - b, -38, -43 - b)
    ctx.curve_to(-50, -49 - b, -52, -56 - b, -50, -62 - b)
    ctx.close_path()


def _torso(ctx, b):
    _torso_path(ctx, b)
    _c(ctx, COAT)
    ctx.fill()
    ctx.save()
    _torso_path(ctx, b)
    ctx.clip()
    # bụng và nửa dưới tối
    ctx.save()
    ctx.translate(2, -34 - b)
    ctx.scale(62, 14)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, COAT_SHADOW)
    ctx.fill()
    # mông và vai tối phía phải
    _fillpoly(ctx, [(30, -90 - b), (60, -90 - b), (60, -40 - b), (38, -44 - b), (44, -66 - b)], mix(COAT, COAT_SHADOW, 0.5))
    # đùi sau: khối tròn
    _circle(ctx, -32, -60 - b, 15, shade(COAT, 0.9), outline=False)
    # sáng trên lưng, trên-trái
    ctx.save()
    ctx.translate(-8, -86 - b)
    ctx.rotate(-0.05)
    ctx.scale(36, 6.5)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, COAT_LIGHT)
    ctx.fill()
    ctx.restore()
    _torso_path(ctx, b)
    ctx.set_line_width(2.3)
    _c(ctx, OUTLINE)
    ctx.stroke()
    # đường vai/đùi
    ctx.move_to(24, -80 - b)
    ctx.curve_to(30, -68 - b, 28, -58 - b, 22, -50 - b)
    ctx.set_line_width(1.4)
    _c(ctx, COAT_DEEP)
    ctx.stroke()


def _saddle(ctx, b, kit):
    saddle = hex2rgb(kit.get("mau_co", "#B71C1C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    _poly(ctx, [(-26, -88 - b), (24, -92 - b), (28, -76 - b), (22, -70 - b), (-24, -68 - b), (-28, -78 - b)],
          saddle, lw=1.6)
    _fillpoly(ctx, [(-24, -88 - b), (22, -91 - b), (22, -87 - b), (-24, -84 - b)], mix(saddle, (1, 0.8, 0.7), 0.25))
    _fillpoly(ctx, [(10, -74 - b), (27, -76 - b), (22, -70 - b), (10, -69 - b)], shade(saddle, 0.7))
    _seg(ctx, (-24, -69 - b), (22, -71 - b), 2.5, trim, outline=False)
    for i in range(4):
        _circle(ctx, -16 + i * 11, -80 - b, 1.8, trim, outline=False)
    _seg(ctx, (-18, -46 - b), (16, -46 - b), 2.5, LEATHER, outline=False)


def _neck(ctx, b, nod):
    n = nod
    ctx.move_to(-8, -84 - b)
    ctx.curve_to(12, -96 - b, 34, -112 - b + n, 52, -122 - b + n)
    ctx.line_to(62, -100 - b + n)
    ctx.curve_to(54, -88 - b + n * 0.6, 48, -72 - b, 42, -56 - b)
    ctx.line_to(8, -62 - b)
    ctx.close_path()
    _c(ctx, COAT)
    ctx.fill_preserve()
    ctx.set_line_width(2.3)
    _c(ctx, OUTLINE)
    ctx.stroke()
    # mặt tối dưới cổ + sáng trên-trái
    ctx.move_to(60, -101 - b + n)
    ctx.curve_to(52, -88 - b + n * 0.6, 48, -72 - b, 42, -57 - b)
    ctx.line_to(26, -60 - b)
    ctx.curve_to(36, -74 - b, 44, -88 - b + n * 0.6, 48, -104 - b + n)
    ctx.close_path()
    _c(ctx, COAT_SHADOW)
    ctx.fill()
    _seg(ctx, (6, -84 - b), (40, -110 - b + n), 3, COAT_LIGHT, outline=False)


def _mane(ctx, b, nod):
    for i in range(8):
        t = i / 7.0
        x = -4 + 56 * t
        y = -86 - b + (-36 + nod) * t - 4 * math.sin(math.pi * t) * 0
        tip = (x - 11 - 2 * math.sin(i * 1.7), y + 11 + 2 * (i % 2))
        _poly(ctx, [(x - 4, y + 1), (x + 4, y - 4 - t * 2), (tip[0] + 3, tip[1]), (tip[0], tip[1] + 1)], DARK, lw=1.0)
    _seg(ctx, (2, -90 - b), (46, -122 - b + nod), 2, mix(DARK, (0.6, 0.5, 0.4), 0.3), outline=False)


def _tail(ctx, t, b):
    def path():
        ctx.move_to(-46, -68 - b)
        ctx.curve_to(-70 + t * 0.2, -70 - b, -84 + t * 0.6, -50 - b, -74 + t, -22 - b + abs(t) * 0.3)
    ctx.set_line_cap(1)
    for w, col in ((13, OUTLINE), (9, DARK)):
        path()
        ctx.set_line_width(w)
        _c(ctx, col)
        ctx.stroke()
    ctx.move_to(-52, -69 - b)
    ctx.curve_to(-70 + t * 0.2, -72 - b, -82 + t * 0.6, -52 - b, -76 + t, -30 - b)
    ctx.set_line_width(1.5)
    _c(ctx, (0.45, 0.33, 0.22))
    ctx.stroke()


def _head(ctx, kit, b, nod):
    ctx.save()
    ctx.translate(0, -b + nod)
    # tai xa
    _poly(ctx, [(52, -122), (52, -138), (60, -123)], shade(DARK, 0.8), lw=1.4)
    ctx.move_to(50, -122)
    ctx.curve_to(66, -122, 86, -110, 99, -100)
    ctx.curve_to(104, -97, 105, -90, 101, -86)
    ctx.curve_to(97, -82, 90, -82, 82, -84)
    ctx.curve_to(72, -84, 66, -82, 60, -88)
    ctx.curve_to(54, -96, 52, -110, 50, -122)
    ctx.close_path()
    _c(ctx, COAT)
    ctx.fill_preserve()
    ctx.save()
    ctx.clip_preserve()
    _fillpoly(ctx, [(60, -90), (84, -90), (104, -92), (104, -80), (58, -80)], COAT_SHADOW)   # hàm tối
    _fillpoly(ctx, [(58, -118), (78, -114), (96, -103), (86, -104), (66, -108)], COAT_LIGHT)  # sống mũi sáng
    ctx.restore()
    ctx.set_line_width(2.3)
    _c(ctx, OUTLINE)
    ctx.stroke()
    # tai gần
    _poly(ctx, [(57, -122), (59, -139), (68, -122)], DARK, lw=1.6)
    _fillpoly(ctx, [(59, -124), (60, -134), (63, -124)], (0.55, 0.38, 0.30))
    # mõm: lỗ mũi, miệng
    ctx.save()
    ctx.translate(99, -93)
    ctx.rotate(0.5)
    ctx.scale(2.2, 3.2)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, DARK)
    ctx.fill()
    ctx.move_to(100, -85)
    ctx.curve_to(94, -86, 88, -87, 83, -88)
    ctx.set_line_width(1.3)
    _c(ctx, DARK)
    ctx.stroke()
    # má
    ctx.move_to(62, -100)
    ctx.curve_to(66, -92, 72, -90, 78, -91)
    ctx.set_line_width(1.2)
    _c(ctx, COAT_DEEP)
    ctx.stroke()
    # mắt to, mi và lông mày để đọc được biểu cảm
    _ell_eye(ctx, 71, -108)
    _seg(ctx, (65, -115), (78, -113), 1.8, DARK, outline=False)
    # dây cương
    _seg(ctx, (60, -116), (86, -96), 1.8, LEATHER, outline=False)
    _seg(ctx, (68, -109), (70, -94), 1.5, LEATHER, outline=False)
    _seg(ctx, (86, -96), (88, -86), 1.5, LEATHER, outline=False)
    _circle(ctx, 70, -95, 2.0, hex2rgb(kit.get("mau_vien", "#FFC107")), outline=False)
    ctx.restore()


def _ell_eye(ctx, x, y):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(3.6, 3.0)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, (0.96, 0.92, 0.82))
    ctx.fill()
    _circle(ctx, x + 0.5, y, 2.2, EYE, outline=False)
    _circle(ctx, x + 1.2, y - 0.8, 0.8, (1, 1, 1), outline=False)
    _seg(ctx, (x - 3.6, y - 1.6), (x + 3.6, y - 1.8), 1.2, OUTLINE, outline=False)


def draw(ctx, kit, anim="walk", ph=0.0, rider=None):
    ph = ph % 1.0
    P = _pose(anim, ph)
    b = P["bob"]
    nod = P["nod"]

    # bóng đổ: lệch phải vì nguồn sáng trên-trái
    for (tx, rx, ry, al) in ((0, 70 if anim != "dead" else 84, 7, 0.26), (18, 56, 5, 0.16)):
        ctx.save()
        ctx.translate(tx, 0)
        ctx.scale(rx, ry)
        ctx.arc(0, 0, 1, 0, TAU)
        ctx.restore()
        ctx.set_source_rgba(0, 0, 0, al)
        ctx.fill()

    ctx.save()
    if P["rot"]:
        ctx.rotate(math.radians(P["rot"]))
        ctx.translate(0, -_fall_shift(P["rot"]))
    if P["pitch"]:
        ctx.translate(0, -56)
        ctx.rotate(math.radians(P["pitch"]))
        ctx.translate(0, 56)

    legs = [
        (-26, 3, shade(COAT, 0.48), True, False),    # sau xa
        (34, 1, shade(COAT, 0.48), False, False),    # trước xa
        (-30, 2, shade(COAT, 0.86), True, True),     # sau gần
        (28, 0, shade(COAT, 0.86), False, True),     # trước gần
    ]

    def draw_leg(x, idx, col, hind):
        xp = TAU * (ph + P["offs"][idx])
        sw = P["amp"] * math.sin(xp)
        fl = P["bend"] * max(0.0, math.cos(xp))
        top = (x, -57 - b)
        if hind:
            a1 = 14 + sw * 0.8
            a2 = a1 - 30 - fl
            L1, L2 = 29.0, 27.0
            k = _pt(top, a1, L1)
            f = _pt(k, a2, L2)
            fa = a2 * 0.4 - fl * 0.5
            pts = [top, k, f]
            ws = [17, 9, 7]
        else:
            a1 = sw
            a2 = sw - fl * 1.5
            L1, L2 = 28.0, 26.0
            k = _pt(top, a1, L1)
            f = _pt(k, a2, L2)
            fa = a2 * 0.4
            pts = [top, k, f]
            ws = [14, 9, 7]
        fet = _pt(f, fa, 4)
        _limb(ctx, pts + [fet], ws + [6], col)
        _hoof(ctx, fet, fa)

    for x, idx, col, hind, near in legs:
        if not near:
            draw_leg(x, idx, col, hind)

    _tail(ctx, P["tail"], b)
    _torso(ctx, b)
    _neck(ctx, b, nod)
    _mane(ctx, b, nod)
    _saddle(ctx, b, kit)

    for x, idx, col, hind, near in legs:
        if near:
            draw_leg(x, idx, col, hind)

    if rider is not None:
        ctx.save()
        ctx.translate(2, -94 - b)
        rider(ctx)
        ctx.restore()

    _head(ctx, kit, b, nod)
    ctx.restore()
