# -*- coding: utf-8 -*-
"""NV125 – Trương Phụ (tướng Minh, 1406–1407): giáp đỏ son, mũ trụ chóp, kiếm thẳng, mặt tàn bạo."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV125", "ten": "Trương Phụ", "height": 1.04}

TAU = math.tau
LACQ = hex2rgb("#7B241C")
GOLD = (0.86, 0.66, 0.22)
HAIR = (0.09, 0.07, 0.06)
TASSEL = (0.80, 0.08, 0.08)
LIGHT = (0.55, -0.83)
WARM = (1, 0.95, 0.85)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _grad(x0, x1, col, y=0.0):
    g = cairo.LinearGradient(x0, y, x1, y)
    g.add_color_stop_rgb(0, *shade(col, 0.62))
    g.add_color_stop_rgb(0.55, *col)
    g.add_color_stop_rgb(1, *mix(col, WARM, 0.22))
    return g


def _vgrad(y0, y1, col):
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgb(0, *mix(col, WARM, 0.12))
    g.add_color_stop_rgb(1, *shade(col, 0.6))
    return g


def _fill_path(ctx, src, lw=1.6):
    ctx.set_source(src) if isinstance(src, cairo.Pattern) else _c(ctx, src)
    ctx.fill_preserve()
    ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()


def _limb(ctx, p, q, w, col, hi=True):
    _seg(ctx, p, q, w, col)
    if hi:
        ox, oy = LIGHT[0] * w * 0.25, LIGHT[1] * w * 0.25
        ctx.set_line_width(w * 0.3); _c(ctx, mix(col, WARM, 0.3), 0.8)
        ctx.move_to(p[0] + ox, p[1] + oy); ctx.line_to(q[0] + ox, q[1] + oy); ctx.stroke()


def _ellipse(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()


# ---------------------------------------------------------------- khuôn mặt
EXPR = {
    "neutral": (0.75, -0.6, 0.3, -0.3), "angry": (0.6, -1.8, 0.9, -0.8),
    "determined": (0.65, -1.1, 0.4, -0.5), "sad": (0.7, 1.3, -0.7, -0.9),
    "shout": (1.0, -1.9, 1.0, -0.4), "smile": (0.5, -0.4, 0.3, 1.1),
    "fear": (1.3, 1.6, 0.8, -0.6), "dead": (0.0, 0.4, 0.0, -0.3),
}
SHAPES = {"A": (3.0, 3.2), "E": (3.7, 1.7), "I": (3.9, 1.0), "O": (2.1, 2.6), "U": (1.4, 1.5)}
LIP = (0.62, 0.30, 0.26)


def _jaw(mouth, expr):
    if expr == "shout" or mouth in ("A", "O"):
        return 2.2
    return 1.0 if mouth in ("E", "U") else 0.0


def _mouth(ctx, mouth, expr, skin):
    mx, my = 7.9, 6.0
    curve = EXPR.get(expr, EXPR["neutral"])[3]
    if expr == "shout" and mouth == "X":
        mouth = "A"
    if mouth in SHAPES:
        w, h = SHAPES[mouth]
        if expr == "shout":
            w, h = w * 1.1, h * 1.2
        cy = my + h * 0.35
        _ellipse(ctx, mx, cy, w + 0.8, h + 0.8)          # môi
        _c(ctx, LIP); ctx.fill_preserve(); ctx.set_line_width(0.7); _c(ctx, OUTLINE); ctx.stroke()
        _ellipse(ctx, mx, cy, w, h)
        _c(ctx, (0.45, 0.10, 0.09)); ctx.fill()
        if mouth in ("A", "E", "I"):
            _poly(ctx, [(mx - w * 0.8, cy - h * 0.85), (mx + w * 0.8, cy - h * 0.85),
                        (mx + w * 0.6, cy - h * 0.35), (mx - w * 0.6, cy - h * 0.35)], (0.98, 0.95, 0.88), outline=False)
        if mouth in ("A", "O"):
            _ellipse(ctx, mx, cy + h * 0.5, w * 0.55, h * 0.35)
            _c(ctx, (0.85, 0.40, 0.38)); ctx.fill()
    elif mouth == "F":
        _poly(ctx, [(mx - 2.6, my - 0.2), (mx + 2.6, my - 0.2), (mx + 2.2, my + 1.1), (mx - 2.2, my + 1.1)],
              (0.98, 0.95, 0.88), lw=0.6)
        ctx.move_to(mx - 2.8, my + 1.4); ctx.curve_to(mx - 1, my + 0.6, mx + 1, my + 0.6, mx + 2.8, my + 1.4)
        ctx.set_line_width(1.5); _c(ctx, LIP); ctx.stroke()
    else:
        ctx.move_to(mx - 3.0, my - curve * 0.7)
        ctx.curve_to(mx - 1, my + curve * 0.6, mx + 1, my + curve * 0.6, mx + 3.0, my - curve * 0.7)
        ctx.set_line_width(1.2); _c(ctx, (0.3, 0.1, 0.08)); ctx.stroke()


def _face(ctx, cx, cy, s, kit, expr="neutral", mouth="X", tilt=0.0):
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    metal = hex2rgb(kit.get("mau_giap", "#757575"))
    eo, bin_, bout, _ = EXPR.get(expr, EXPR["neutral"])
    jaw = _jaw(mouth, expr)
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(math.radians(tilt)); ctx.scale(s, s)
    lw = 1.3
    _path(ctx, [(-11, -3), (-4, -3), (-3, 9), (-13, 11)])            # khăn gáy
    _fill_path(ctx, _grad(-13, -3, LACQ), lw)
    for i in range(3):
        _circle(ctx, -8.5, i * 3.4, 0.8, GOLD, outline=False)
    _path(ctx, [(-8, -4), (6, -9), (10, -3), (11, 3), (10, 7.5 + jaw * 0.5), (5, 10 + jaw), (-1, 9), (-6, 6), (-9, 1)])
    _fill_path(ctx, _grad(-9, 11, skin), lw)
    _poly(ctx, [(-8, -4), (-1, -6), (-2, 8.6), (-6, 6), (-9, 1)], shade(skin, 0.78), outline=False)
    _poly(ctx, [(-1, -4.2), (11, -4.2), (10.6, -1.2), (-1, -2.0)], (0.25, 0.12, 0.08), outline=False)
    _poly(ctx, [(3.5, 2.2), (8.6, 2.6), (6.5, 4.6), (3.2, 4.0)], shade(skin, 0.82), outline=False)  # gò má
    # tai: elip có rãnh trong, không giống mắt
    _ellipse(ctx, -4.2, 1.6, 1.5, 2.6)
    _c(ctx, shade(skin, 0.85)); ctx.fill_preserve(); ctx.set_line_width(0.7); _c(ctx, OUTLINE); ctx.stroke()
    ctx.arc(-4.0, 1.6, 1.0, -1.4, 1.6); ctx.set_line_width(0.5); _c(ctx, shade(skin, 0.5)); ctx.stroke()
    _poly(ctx, [(-1.5, -4), (1.5, -4), (1.2, 3), (-0.6, 2)], HAIR, outline=False)     # tóc mai
    _poly(ctx, [(8.6, -2.4), (12.4, 2.6), (9.4, 3.4)], mix(skin, WARM, 0.15), lw=0.9)  # mũi
    _circle(ctx, 10.0, 2.9, 0.55, shade(skin, 0.5), outline=False)
    for ex, sc in ((1.4, 0.65), (5.4, 1.1)):
        if eo <= 0.05:
            ctx.move_to(ex - 1.6 * sc, -0.4); ctx.line_to(ex + 1.6 * sc, -0.1)
            ctx.set_line_width(0.9); _c(ctx, OUTLINE); ctx.stroke()
            continue
        _ellipse(ctx, ex, -0.4, 1.7 * sc, 1.05 * eo * sc)
        _c(ctx, (0.96, 0.93, 0.86)); ctx.fill_preserve(); ctx.set_line_width(0.6); _c(ctx, OUTLINE); ctx.stroke()
        pr = min(0.95, 0.95 * eo) * sc
        _circle(ctx, ex + 0.5 * sc, -0.4, pr, (0.06, 0.04, 0.03), outline=False)
        _circle(ctx, ex + 0.8 * sc, -0.8, pr * 0.3, (1, 1, 1), outline=False)
        ctx.move_to(ex - 1.8 * sc, -0.4 - 0.9 * eo * sc); ctx.line_to(ex + 1.8 * sc, -0.2 - 1.1 * eo * sc)
        ctx.set_line_width(1.0); _c(ctx, OUTLINE); ctx.stroke()
    ctx.set_line_cap(1)
    for x0, x1, sc in ((-0.3, 2.8, 0.6), (3.2, 7.6, 1.0)):
        ctx.move_to(x0, -3.2 - bout * sc); ctx.line_to(x1, -2.8 - bin_ * sc)
        ctx.set_line_width(1.7 * sc + 0.3); _c(ctx, HAIR); ctx.stroke()
    ctx.set_line_width(0.55); _c(ctx, shade(skin, 0.55))
    if expr in ("angry", "shout", "determined"):
        ctx.move_to(7.8, -2.6); ctx.line_to(8.1, -1.0)
    if expr in ("shout", "angry", "smile"):
        ctx.move_to(9.8, 1.2); ctx.curve_to(8.6, 3.0, 8.4, 4.2, 4.6, 5.2)
    if expr == "shout":
        ctx.move_to(8.4, -1.4); ctx.line_to(10.0, -0.6)
    ctx.stroke()
    # râu cằm: thấp hơn, cách miệng bằng mảng da cằm
    by = 9.4 + jaw * 1.2
    _poly(ctx, [(4.8, by), (9.8, by - 0.6), (8.0, by + 8), (6.2, by + 7)], HAIR, outline=False)
    _mouth(ctx, mouth, expr, skin)
    # ria: chỉ phía trên, rẽ hai bên miệng
    ctx.set_line_width(1.2); _c(ctx, HAIR)
    for side in (-1, 1):
        ctx.move_to(8.0, 4.2)
        ctx.curve_to(8 + side * 2.6, 3.6, 8 + side * 4.2, 4.6, 8 + side * 4.4, 8.0 + jaw * 0.6)
    ctx.stroke()
    # mũ trụ chóp
    g = cairo.LinearGradient(-11, -10, 11, -10)
    g.add_color_stop_rgb(0, *shade(metal, 0.55)); g.add_color_stop_rgb(0.7, *mix(metal, (1, 1, 1), 0.35))
    g.add_color_stop_rgb(1, *metal)
    ctx.arc(0, -3.5, 11, math.pi, TAU); ctx.close_path(); _fill_path(ctx, g, lw)
    ctx.arc(0, -3.5, 9.2, -1.2, -0.35); ctx.set_line_width(1.2); _c(ctx, (1, 1, 0.95), 0.7); ctx.stroke()
    for a in (-0.5, 0.0, 0.5):
        ctx.move_to(0, -14.5); ctx.line_to(11 * math.sin(a), -3.5)
    ctx.set_line_width(0.6); _c(ctx, GOLD); ctx.stroke()
    _poly(ctx, [(-11.5, -4.5), (11.5, -4.5), (11.5, -2.6), (-11.5, -2.6)], GOLD, lw=0.8)
    _poly(ctx, [(9, -3.6), (16, -2.2), (9.5, -1.8)], shade(metal, 0.8), lw=0.8)
    _poly(ctx, [(-1.2, -14), (1.2, -14), (0.4, -27), (-0.4, -27)], mix(metal, GOLD, 0.4), lw=0.8)
    for k in range(5):
        a = math.radians(-150 + k * 30)
        ctx.move_to(0, -20.5); ctx.line_to(4.2 * math.cos(a) - 1, -20.5 + 4.6 * abs(math.sin(a)) + 1.5)
    ctx.set_line_width(2.0); _c(ctx, TASSEL); ctx.stroke()
    _circle(ctx, 0, -21, 1.6, GOLD, lw=0.6)
    ctx.restore()


# ---------------------------------------------------------------- giáp, kiếm
def _armor_torso(ctx, hip, sh, lean, wide=11.0, lw=1.8, taper=0.86):
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    wh, ws = wide * taper, wide + 1
    pts = [(hip[0] - wh * n[0], hip[1] - wh * n[1]), (hip[0] + wh * n[0], hip[1] + wh * n[1]),
           (sh[0] + ws * n[0], sh[1] + ws * n[1]), (sh[0] - ws * n[0], sh[1] - ws * n[1])]
    _path(ctx, pts); _fill_path(ctx, _grad(hip[0] - wide, hip[0] + wide, LACQ, hip[1]), lw)
    _path(ctx, pts); ctx.set_source(_vgrad(sh[1], hip[1], (0, 0, 0)))
    ctx.paint_with_alpha(0) if False else None
    r0 = wide * 0.22
    for r in range(3):
        t = (r + 0.7) / 3.8
        a = mix(pts[3], pts[0], t); b = mix(pts[2], pts[1], t)
        for k in range(3):
            q = mix(a, b, (k + 0.5) / 3)
            ctx.new_sub_path(); ctx.arc(q[0], q[1] - 1, r0, 0.2, math.pi - 0.2)
    ctx.set_line_width(lw * 0.45); _c(ctx, shade(LACQ, 0.55)); ctx.stroke()
    _path(ctx, [mix(pts[0], pts[3], 0.0), pts[1], mix(pts[1], pts[2], 0.35), mix(pts[0], pts[3], 0.35)])
    _c(ctx, (0.1, 0.02, 0.02), 0.25); ctx.fill()                   # bụng dưới tối hơn (sáng từ trên)
    c = mix(sh, hip, 0.35)
    _circle(ctx, c[0] + wide * 0.35, c[1], wide * 0.32, mix(GOLD, (1, 1, 1), 0.15), lw=lw * 0.7)
    _circle(ctx, c[0] + wide * 0.45, c[1] - wide * 0.08, wide * 0.1, (1, 0.97, 0.8), outline=False)
    _seg(ctx, mix(pts[0], pts[3], 0.06), mix(pts[1], pts[2], 0.06), wide * 0.28, (0.12, 0.09, 0.07))
    bk = mix(hip, sh, 0.06)
    _circle(ctx, bk[0] + wide * 0.4, bk[1], wide * 0.17, GOLD, lw=lw * 0.6)
    return pts


def _skirt(ctx, hip, s=1.0):
    for i, dx in enumerate((-13, -4, 5)):
        x = hip[0] + dx * s
        _poly(ctx, [(x, hip[1] - 2 * s), (x + 10 * s, hip[1] - 2 * s), (x + 11 * s, hip[1] + 20 * s), (x - s, hip[1] + 20 * s)],
              shade(LACQ, 0.75 + i * 0.12), lw=1.4)
        _seg(ctx, (x - s, hip[1] + 19 * s), (x + 11 * s, hip[1] + 19 * s), 1.6 * s, GOLD, outline=False)


def _pauldron(ctx, p, s=1.0):
    _ellipse(ctx, p[0] + s, p[1] + 11 * s, 10 * s, 3 * s)            # bóng dưới vai
    _c(ctx, (0, 0, 0), 0.3); ctx.fill()
    for k in (0, 1):                                                   # hai lớp lá giáp cong
        y = p[1] + k * 5 * s; r = (10 - k) * s
        ctx.save(); ctx.translate(p[0] + k * s, y); ctx.scale(r, 6 * s)
        ctx.arc(0, 0.6, 1, math.pi, TAU); ctx.restore(); ctx.close_path()
        _fill_path(ctx, _grad(p[0] - r, p[0] + r, shade(LACQ, 1.0 - 0.12 * k), y), 1.4)
        _seg(ctx, (p[0] - r + k * s, y + 3.4 * s), (p[0] + r + k * s, y + 3.4 * s), 1.6 * s, GOLD, outline=False)


def _sword(ctx, hand, ang, s=1.0, swing=0.0):
    a = math.radians(ang); d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    tip = (hand[0] + d[0] * 46 * s, hand[1] + d[1] * 46 * s)
    base = (hand[0] + d[0] * 5 * s, hand[1] + d[1] * 5 * s)
    if swing > 0:
        ctx.move_to(*hand); ctx.arc(hand[0], hand[1], 46 * s, -a + math.pi / 2 - 1.2, -a + math.pi / 2)
        ctx.close_path(); _c(ctx, (1, 1, 0.95), 0.25 * swing); ctx.fill()
    _poly(ctx, [(base[0] + n[0] * 2 * s, base[1] + n[1] * 2 * s), (tip[0] + n[0] * 0.8 * s, tip[1] + n[1] * 0.8 * s),
                (tip[0] + d[0] * 4 * s, tip[1] + d[1] * 4 * s), (tip[0] - n[0] * 0.8 * s, tip[1] - n[1] * 0.8 * s),
                (base[0] - n[0] * 2 * s, base[1] - n[1] * 2 * s)], (0.82, 0.84, 0.88), lw=1.2)
    _seg(ctx, base, tip, 0.7 * s, (1, 1, 1), outline=False)
    _seg(ctx, (base[0] - n[0] * 5 * s, base[1] - n[1] * 5 * s), (base[0] + n[0] * 5 * s, base[1] + n[1] * 5 * s), 2.2 * s, GOLD)
    _seg(ctx, (hand[0] - d[0] * 6 * s, hand[1] - d[1] * 6 * s), base, 2.6 * s, (0.2, 0.1, 0.08))
    _circle(ctx, hand[0] - d[0] * 7 * s, hand[1] - d[1] * 7 * s, 1.8 * s, GOLD, lw=0.8)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    p = pose(anim if anim in ("idle", "walk", "run", "attack", "die", "dead") else "idle", ph, "slash")
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    pants = (0.20, 0.13, 0.11)
    lying = min(1.0, abs(p["rot"]) / 95.0)
    _ellipse(ctx, 8 - 30 * lying, 0, 22 * (1.0 + 1.6 * lying), 4.8)
    _c(ctx, (0, 0, 0), 0.32); ctx.fill()
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"]); lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30); head = _pt(sh, 180 + lean, 14)

    def leg(lg, col, hi):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _limb(ctx, hip, k, 10, col, hi); _limb(ctx, k, f, 8.5, shade(col, 0.9), hi)
        _poly(ctx, [(f[0] - 4, f[1] - 5), (f[0] + 10, f[1] - 2), (f[0] + 10, f[1] + 2), (f[0] - 4, f[1] + 2)], (0.1, 0.07, 0.05), lw=1)

    def arm(a, col, hi):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _limb(ctx, sh, e, 8, col, hi); _limb(ctx, e, h, 7, shade(LACQ, 0.8), hi)
        _circle(ctx, h[0], h[1], 3.4, skin, lw=1)
        return h, a[0] + a[1]

    sw = math.sin(TAU * ph) * (6 if anim in ("walk", "run") else 2)
    _path(ctx, [(sh[0] - 4, sh[1] - 2), (sh[0] + 3, sh[1]), (hip[0] - 16 - sw, hip[1] + 40), (hip[0] - 34 - sw * 1.5, hip[1] + 32)])
    _fill_path(ctx, _grad(hip[0] - 34, sh[0] + 3, shade(LACQ, 0.75), hip[1]), 1.6)
    swing = 1.0 if anim == "attack" and 0.35 < ph < 0.6 else 0.0
    hB, aB = arm(p["armB"], shade(LACQ, 0.7), False)
    _sword(ctx, hB, aB, 1.0, swing)
    leg(p["legB"], shade(pants, 0.8), False)
    _skirt(ctx, hip)
    _armor_torso(ctx, hip, sh, lean)
    leg(p["legF"], pants, True)
    tilt = 0.0
    if anim in ("die", "dead"):
        expr = "dead" if anim == "dead" or ph > 0.8 else "fear"
        tilt = -18 * (1.0 if anim == "dead" else min(1.0, ph * 1.3))
    elif anim == "attack":
        if expr == "neutral":
            expr = "shout" if 0.3 < ph < 0.65 else "angry"
        tilt = 8 * math.sin(math.pi * min(1.0, ph / 0.6))
    elif anim in ("walk", "run"):
        tilt = 2 * math.sin(TAU * ph * 2)
    _face(ctx, head[0], head[1], 0.95, kit, expr, mouth, tilt)
    _pauldron(ctx, _pt(sh, 0, 2), 0.9)
    arm(p["armF"], LACQ, True)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, anim, ph, expr, mouth):
    br = 1.2 * math.sin(TAU * ph)
    shake = 0.8 * math.sin(TAU * ph * 6) if expr in ("shout", "fear") else 0.0
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    ctx.save(); ctx.translate(shake, -br)
    _path(ctx, [(-62, -30), (40, -34), (58, 70), (-75, 70)])
    _fill_path(ctx, _grad(-75, 58, shade(LACQ, 0.7)), 2)
    _armor_torso(ctx, (0, 75), (0, -26), 0, wide=40, lw=2.4, taper=0.8)
    _poly(ctx, [(-8, -34), (14, -34), (16, -18), (-10, -18)], shade(skin, 0.85), lw=2)
    _poly(ctx, [(-8, -34), (14, -34), (13, -25), (-9, -25)], shade(skin, 0.55), outline=False)   # bóng cằm đổ
    _poly(ctx, [(-24, -26), (26, -26), (22, -16), (-20, -16)], GOLD, lw=1.8)
    _ellipse(ctx, 0, -13, 26, 5); _c(ctx, (0, 0, 0), 0.28); ctx.fill()   # bóng đầu đổ lên ngực
    tilt = 4 * math.sin(TAU * ph) if expr == "shout" else 0.0
    _face(ctx, 2, -66, 3.0, kit, expr, mouth, tilt)
    _pauldron(ctx, (-34, -18), 2.4)
    if expr in ("angry", "shout"):
        lift = 3 * math.sin(TAU * ph)
        _limb(ctx, (34, -4), (26, 36), 17, shade(LACQ, 0.85))
        _limb(ctx, (26, 36), (54, 12 - lift), 15, LACQ)
        _circle(ctx, 57, 9 - lift, 9, skin, lw=2)
        ctx.move_to(53, 4 - lift); ctx.line_to(60, 6 - lift); ctx.set_line_width(1.2); _c(ctx, OUTLINE); ctx.stroke()
    else:
        _sword(ctx, (44, 62), 172, 1.6)
        _limb(ctx, (36, -6), (44, 30), 17, shade(LACQ, 0.85))
        _limb(ctx, (44, 30), (44, 58), 15, LACQ)
        _circle(ctx, 44, 62, 8, skin, lw=2)
    _pauldron(ctx, (36, -18), 2.6)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 đơn vị = 1,8 m.
       view="bust": nửa người, gốc giữa ngực, đầu cao ~60 đơn vị."""
    kit = kit or {}
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, anim, ph, expr, mouth)
    else:
        ctx.scale(META["height"], META["height"])
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
