# -*- coding: utf-8 -*-
"""NV083 - Triệu Tiết, phó tướng quân Tống (1076-1077). Giáp đen, nóng nảy, cầm kích."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV083", "ten": "Triệu Tiết", "height": 1.0}

TAU = math.tau
ARMOR = (0.13, 0.18, 0.235)
HAIR = (0.06, 0.05, 0.05)
LIGHT = (1, 0.96, 0.88)
EXPR = {
    "neutral":    (1.8, 2.8, -0.6, False),
    "angry":      (4.5, 2.0, -2.0, False),
    "determined": (3.0, 2.3, -1.0, False),
    "sad":        (-3.0, 2.2, -2.2, False),
    "shout":      (4.5, 2.6, 0.0, False),
    "smile":      (0.5, 1.5, 2.5, False),
    "fear":       (-4.0, 4.0, -1.0, True),
}
MOUTH = {"X": (8, 0.0), "A": (7, 8), "E": (9, 5), "I": (9.5, 2.6), "O": (6, 7), "U": (4.5, 4.5), "F": (8, 2.2)}


def _rgba(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _gpoly(ctx, pts, rgb, lw=2.0, dark=0.62, light=0.15, grad=True):
    """Mảng lớn: gradient (sáng trên-phải). Mảng nhỏ: tô phẳng (nhanh)."""
    _path(ctx, pts)
    if grad:
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        g = cairo.LinearGradient(min(xs), max(ys), max(xs), min(ys))
        g.add_color_stop_rgb(0, *shade(rgb, dark)); g.add_color_stop_rgb(0.55, *rgb)
        g.add_color_stop_rgb(1, *mix(rgb, LIGHT, light))
        ctx.set_source(g)
    else:
        _rgba(ctx, mix(rgb, LIGHT, light * 0.3) if light > 0.2 else rgb)
    ctx.fill_preserve(); ctx.set_line_width(lw); _rgba(ctx, OUTLINE); ctx.stroke()


def _limb(ctx, p, q, w, rgb):
    _seg(ctx, p, q, w, rgb)
    dx, dy = q[0] - p[0], q[1] - p[1]
    L = math.hypot(dx, dy) or 1
    n = (dy / L, -dx / L)
    if n[0] < 0:
        n = (-n[0], -n[1])
    o = w * 0.22
    ctx.set_line_width(w * 0.28); _rgba(ctx, mix(rgb, LIGHT, 0.25), 0.8)
    ctx.move_to(p[0] + n[0] * o, p[1] + n[1] * o); ctx.line_to(q[0] + n[0] * o, q[1] + n[1] * o); ctx.stroke()


def _shadow(ctx, x, w):
    _rgba(ctx, (0.05, 0.03, 0.02), 0.18)
    ctx.save(); ctx.translate(x, 0); ctx.scale(w, 5); ctx.arc(0, 0, 1, 0, TAU); ctx.restore(); ctx.fill()
    _rgba(ctx, (0.05, 0.03, 0.02), 0.25)
    ctx.save(); ctx.translate(x, 0); ctx.scale(w * 0.6, 3); ctx.arc(0, 0, 1, 0, TAU); ctx.restore(); ctx.fill()


def _head(ctx, cx, cy, r, kit, expr="neutral", mouth="X", bust=False, ph=0.0):
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    metal = mix(hex2rgb(kit.get("mau_giap", "#546E7A")), ARMOR, 0.6)
    bro, eo, curve, small = EXPR.get(expr, EXPR["neutral"])
    ctx.save(); ctx.translate(cx, cy); ctx.scale(r / 20.0, r / 20.0)
    for i in range(3):
        _gpoly(ctx, [(-22 + i * 4, -4), (-13 + i * 4, -4), (-15 + i * 4, 17 - i * 3), (-25 + i * 4, 15 - i * 3)],
               shade(metal, 0.75 + i * 0.12), lw=1.5, grad=False)
    ctx.move_to(-14, -10); ctx.curve_to(-16, 10, -8, 22, 6, 24)
    ctx.curve_to(16, 25, 21, 16, 21, 8); ctx.line_to(23, 4); ctx.line_to(20, -2)
    ctx.curve_to(20, -14, 8, -20, -2, -19); ctx.curve_to(-10, -18, -14, -14, -14, -10); ctx.close_path()
    g = cairo.LinearGradient(-16, 10, 22, -6)
    g.add_color_stop_rgb(0, *shade(skin, 0.7)); g.add_color_stop_rgb(0.55, *skin)
    g.add_color_stop_rgb(1, *mix(skin, LIGHT, 0.12))
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(1.8); _rgba(ctx, OUTLINE); ctx.stroke()
    ctx.save(); ctx.rectangle(-16, -12, 40, 7); ctx.clip()
    ctx.arc(2, 0, 21, 0, TAU); _rgba(ctx, (0.25, 0.12, 0.05), 0.28); ctx.fill(); ctx.restore()
    _poly(ctx, [(-7, -2), (-11, -4), (-12, 4), (-8, 7)], shade(skin, 0.82), lw=1.3)
    _poly(ctx, [(-12, -8), (-6, -8), (-4, 10), (-9, 14)], HAIR, outline=False)
    eyes = [(12.5, -1)] + ([(2.0, -1)] if bust else [])
    for i, (ex, ey) in enumerate(eyes):
        w = 3.6 if i == 0 else 3.0
        h = eo * (1.0 if bust else 0.8)
        if bust:
            ctx.save(); ctx.translate(ex, ey); ctx.scale(w, max(0.4, h)); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
            _rgba(ctx, (0.97, 0.95, 0.9)); ctx.fill_preserve(); ctx.set_line_width(0.9); _rgba(ctx, OUTLINE); ctx.stroke()
            pr = 1.1 if small else 1.8
            _circle(ctx, ex + 0.8, ey, min(pr, h + 0.3), (0.08, 0.05, 0.03), outline=False)
            _circle(ctx, ex + 1.4, ey - 0.6, 0.45, (1, 1, 1), outline=False)
            ctx.set_line_width(1.3); _rgba(ctx, OUTLINE)
            ctx.move_to(ex - w, ey - h * 0.4); ctx.curve_to(ex - 1, ey - h - 0.6, ex + 1, ey - h - 0.6, ex + w, ey - h * 0.3)
            ctx.stroke()
        else:
            _circle(ctx, ex, ey, max(0.9, h * 0.55), (0.05, 0.03, 0.02), outline=False)
        inner_x = ex - 4 if i == 0 else ex + 4
        outer_x = ex + 4.5 if i == 0 else ex - 4.5
        by = ey - h - 3.2
        _seg(ctx, (outer_x, by - 0.5 - bro * 0.25), (inner_x, by + bro * 0.6), 2.8 if bust else 2.4, HAIR, outline=False)
    if expr in ("angry", "shout"):
        ctx.set_line_width(0.8); _rgba(ctx, shade(skin, 0.6))
        ctx.move_to(7, -8); ctx.line_to(8, -5); ctx.stroke()
    _poly(ctx, [(18, -4), (24, 6), (22, 8), (18, 7)], mix(skin, LIGHT, 0.1), lw=1.3)
    _seg(ctx, (18, 7.5), (21, 8.2), 1.2, shade(skin, 0.6), outline=False)
    mw, mh = MOUTH.get(mouth, MOUTH["X"])
    if expr == "shout" and mouth == "X":
        mw, mh = 10, 9
    if expr == "fear" and mouth == "X":
        mw, mh = 6, 3
    mx, my = 13, 14
    if mh <= 0.1:
        ctx.set_line_width(1.6); _rgba(ctx, (0.35, 0.12, 0.08))
        ctx.move_to(mx - mw / 2, my - curve * 0.6)
        ctx.curve_to(mx - 1, my + curve * 0.5, mx + 1, my + curve * 0.5, mx + mw / 2, my - curve * 0.6)
        ctx.stroke()
    else:
        ctx.save(); ctx.translate(mx, my + mh * 0.35)
        ctx.move_to(-mw / 2, -curve * 0.4)
        ctx.curve_to(-mw / 4, -mh * 0.55, mw / 4, -mh * 0.55, mw / 2, -curve * 0.4)
        ctx.curve_to(mw / 3, mh * 0.6, -mw / 3, mh * 0.6, -mw / 2, -curve * 0.4); ctx.close_path()
        _rgba(ctx, (0.25, 0.05, 0.04)); ctx.fill_preserve()
        ctx.set_line_width(1.1); _rgba(ctx, OUTLINE); ctx.stroke_preserve()
        ctx.save(); ctx.clip()
        if mouth in ("A", "E", "I", "F") or expr == "shout":
            ctx.rectangle(-mw / 2, -mh * 0.6, mw, min(2.2, mh * 0.35)); _rgba(ctx, (0.96, 0.94, 0.88)); ctx.fill()
        if mh > 3:
            ctx.arc(0, mh * 0.5, mw * 0.35, 0, TAU); _rgba(ctx, (0.75, 0.25, 0.22)); ctx.fill()
        ctx.restore()
        if mouth == "F":
            _seg(ctx, (-mw / 2 + 1, mh * 0.25), (mw / 2 - 1, mh * 0.25), 1.6, (0.62, 0.32, 0.28), outline=False)
        ctx.restore()
    _poly(ctx, [(9, 10.5), (14, 9), (21, 10), (20, 12), (15, 11.2), (10, 14), (7, 15)], HAIR, outline=False)
    jaw = 4.0 if mh > 5 else (2.0 if mh > 2 else 0)
    _poly(ctx, [(7, 19 + jaw), (16, 19 + jaw), (12, 28 + jaw)], HAIR, outline=False)
    ctx.move_to(-16, -6); ctx.curve_to(-16, -26, 22, -28, 22, -6); ctx.close_path()
    g = cairo.LinearGradient(-16, -6, 20, -26)
    g.add_color_stop_rgb(0, *shade(metal, 0.55)); g.add_color_stop_rgb(1, *mix(metal, LIGHT, 0.3))
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(1.8); _rgba(ctx, OUTLINE); ctx.stroke()
    ctx.set_line_width(1.2); _rgba(ctx, mix(metal, (1, 1, 1), 0.45), 0.7)
    ctx.arc(6, -6, 13, -1.4, -0.5); ctx.stroke()
    _gpoly(ctx, [(-18, -8), (24, -8), (25, -4), (-18, -4)], trim, lw=1.4, grad=False)
    _gpoly(ctx, [(1, -22), (5, -22), (3.5, -36), (2.5, -36)], metal, lw=1.2, grad=False)
    sway = 2.5 * math.sin(TAU * ph)
    _poly(ctx, [(3, -31), (-7 + sway, -26), (-12 + sway, -18), (-3, -22), (3, -27)], trim, lw=1.2)
    _circle(ctx, 3, -37, 2, (0.85, 0.7, 0.2), lw=1)
    ctx.restore()


def _ji(ctx, base, top, kit):
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    iron = (0.74, 0.75, 0.78)
    _seg(ctx, base, top, 3.6, (0.30, 0.14, 0.08))
    dx, dy = top[0] - base[0], top[1] - base[1]
    L = math.hypot(dx, dy) or 1
    f = (dx / L, dy / L); n = (f[1], -f[0])
    if n[0] < 0:
        n = (-n[0], -n[1])

    def P(a, b):
        return (top[0] + f[0] * a + n[0] * b, top[1] + f[1] * a + n[1] * b)
    _poly(ctx, [P(0, 0), P(4, 0), P(0, -4)], trim, lw=1)
    _poly(ctx, [P(0, -4), P(-3, -11), P(-9, -9)], trim, lw=1)
    _poly(ctx, [P(0, -3), P(16, -2.5), P(26, 0), P(16, 2.5), P(0, 3)], iron, lw=1.2)
    _poly(ctx, [P(2, 3), P(-1, 14), P(5, 19), P(9, 15), P(7, 8), P(9, 3)], iron, lw=1.2)
    _seg(ctx, P(2, 0.8), P(22, 0.3), 1.1, (0.97, 0.97, 1), outline=False)


def _full(ctx, kit, anim, ph, expr, mouth):
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    cloth = mix(hex2rgb(kit.get("mau_ao", "#37474F")), ARMOR, 0.5)
    p = pose(anim, ph, "thrust")
    if anim == "idle":
        p["lean"] = 3 + 1.0 * math.sin(TAU * ph)
    dead = anim in ("die", "dead")
    fall = (1.0 if anim == "dead" else min(1.0, ph * 1.3)) if dead else 0.0
    _shadow(ctx, -18 * fall, 30 * (1.0 + 0.9 * fall))
    if dead:
        piv = (14, -2)
        tp = _pt(piv, 180 - 86 * min(1.0, fall * 1.2), 100)
        bs = _pt(piv, -86 * min(1.0, fall * 1.2), 8)
        _ji(ctx, bs, tp, kit)
    ctx.save()
    if p["rot"]:
        # xoay quanh hông rồi hạ hông sát đất khi ngã hẳn
        ctx.translate(-10, -6 * math.sin(math.pi * fall) + 36 * fall)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 13)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    run = 1.0 if anim == "run" else (0.5 if anim == "walk" else 0.0)
    flap = 4 * math.sin(TAU * ph) + run * (10 + 6 * math.sin(TAU * ph * 2))
    lift = run * 6 * abs(math.sin(TAU * ph * 2))
    _gpoly(ctx, [(sh[0] - 6, sh[1] - 2), (sh[0] + 3, sh[1]), (hip[0] - 12, hip[1] + 30 - lift),
                 (hip[0] - 30 - flap, hip[1] + 26 - lift * 2)], shade(trim, 0.7))

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _limb(ctx, sh, e, 8, col); _limb(ctx, e, h, 7, col)
        _circle(ctx, h[0], h[1], 3.4, skin, lw=1)
        return h, a[0] + a[1]

    def leg(lg, col):
        kk = _pt(hip, lg[0], 25); f = _pt(kk, lg[0] - lg[1], 24)
        _limb(ctx, hip, kk, 10, col); _limb(ctx, kk, f, 9, (0.08, 0.07, 0.07))
        _poly(ctx, [(f[0] - 4, f[1] - 4), (f[0] + 10, f[1] - 2), (f[0] + 10, f[1] + 3), (f[0] - 4, f[1] + 3)],
              (0.07, 0.06, 0.06), lw=1)

    hB, aB = arm(p["armB"], shade(ARMOR, 0.75))
    if anim == "attack":
        fa = math.radians(aB - 8)
        f = (math.sin(fa), math.cos(fa))
        _ji(ctx, (hB[0] - f[0] * 45, hB[1] - f[1] * 45), (hB[0] + f[0] * 95, hB[1] + f[1] * 95), kit)
    elif not dead:
        tilt = 4 + p["lean"] * 0.8
        _ji(ctx, (hB[0] - 3, hB[1] + 44), _pt(hB, 180 - tilt, 112), kit)
    leg(p["legB"], shade(cloth, 0.7))
    torso = [(hip[0] - 12 * n[0], hip[1] - 12 * n[1]), (hip[0] + 12 * n[0], hip[1] + 12 * n[1]),
             (sh[0] + 11 * n[0], sh[1] + 11 * n[1]), (sh[0] - 11 * n[0], sh[1] - 11 * n[1])]
    _gpoly(ctx, torso, ARMOR, dark=0.6, light=0.25)
    ctx.set_line_width(1); _rgba(ctx, mix(ARMOR, (0.6, 0.65, 0.7), 0.35))
    for i in range(1, 5):
        t = i / 5.0
        a1 = mix(torso[0], torso[3], t); a2 = mix(torso[1], torso[2], t)
        ctx.move_to(*a1); ctx.line_to(*a2)
    ctx.stroke()
    _poly(ctx, [(sh[0] - 6, sh[1] - 1), (sh[0] + 9, sh[1] - 1), (sh[0] + 6, sh[1] + 5), (sh[0] - 4, sh[1] + 5)],
          (0.03, 0.04, 0.06), outline=False)
    mid = mix(hip, sh, 0.62)
    _circle(ctx, mid[0] + 4 * n[0], mid[1] + 4 * n[1], 5, (0.62, 0.62, 0.6), lw=1.3)
    _circle(ctx, mid[0] + 5.5 * n[0] + 1, mid[1] + 5.5 * n[1] - 1.5, 1.6, (0.95, 0.95, 0.9), outline=False)
    _seg(ctx, (sh[0] - 9 * n[0], sh[1] - 9 * n[1]), (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), 3, trim)
    _gpoly(ctx, [(hip[0] - 13, hip[1] - 3), (hip[0] + 13, hip[1] - 3), (hip[0] + 16, hip[1] + 17),
                 (hip[0] - 16, hip[1] + 17)], ARMOR, lw=1.5, light=0.25)
    ctx.set_line_width(1); _rgba(ctx, (0.3, 0.36, 0.42))
    for x in (-8, 0, 8):
        ctx.move_to(hip[0] + x, hip[1]); ctx.line_to(hip[0] + x * 1.2, hip[1] + 16)
    ctx.stroke()
    _seg(ctx, (hip[0] - 13, hip[1] - 2), (hip[0] + 13, hip[1] - 2), 3.5, trim)
    leg(p["legF"], cloth)
    fe = expr
    if fe == "neutral":
        fe = {"attack": "shout", "run": "determined", "die": "fear", "dead": "sad"}.get(anim, "neutral")
    m = mouth
    if anim == "attack" and m == "X" and ph < 0.55:
        m = "A"
    if anim == "die" and m == "X":
        m = "O"
    _head(ctx, head[0] + 1, head[1], 10.5, kit, fe, m, False, ph)
    _gpoly(ctx, [(sh[0] - 9, sh[1] - 4), (sh[0] + 8, sh[1] - 5), (sh[0] + 10, sh[1] + 6), (sh[0] - 8, sh[1] + 8)],
           ARMOR, lw=1.5, light=0.3, grad=False)
    ctx.set_line_width(1.2); _rgba(ctx, (0.75, 0.8, 0.88), 0.6)
    ctx.move_to(sh[0] - 6, sh[1] - 3.5); ctx.line_to(sh[0] + 7, sh[1] - 4.3); ctx.stroke()
    arm(p["armF"], ARMOR)
    ctx.restore()


def _bust(ctx, kit, ph, expr, mouth):
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    br = 1.2 * math.sin(TAU * ph)
    sh_up = -3 if expr in ("angry", "shout") else (3 if expr in ("sad", "fear") else 0)
    tilt = {"angry": 4, "shout": -6, "sad": 8, "fear": -4, "determined": 2}.get(expr, 0)
    _ji(ctx, (-48, 70), (-40, -118), kit)
    _gpoly(ctx, [(-60, -12 + sh_up), (52, -14 + sh_up), (70, 70), (-78, 70)], shade(trim, 0.7), dark=0.55)
    _gpoly(ctx, [(-8, -40), (12, -40), (14, -14), (-10, -14)], skin, grad=False)
    _poly(ctx, [(-8, -40), (12, -40), (13, -30), (2, -26), (-9, -32)], shade(skin, 0.55), outline=False)
    body = [(-46, -10 + sh_up + br), (44, -12 + sh_up + br), (50, 70), (-54, 70)]
    _gpoly(ctx, body, ARMOR, dark=0.55, light=0.25)
    ctx.save(); _path(ctx, body); ctx.clip()
    for row in range(6):                 # vảy giáp thưa hơn, một lần stroke màu đặc
        y = -4 + row * 13 + br
        for col in range(8):
            x = -54 + col * 14 + (7 if row % 2 else 0)
            ctx.new_sub_path(); ctx.arc(x, y, 7, 0, math.pi)
    _rgba(ctx, mix(ARMOR, (0.65, 0.72, 0.8), 0.25)); ctx.set_line_width(1.2); ctx.stroke()
    # mặt tối bên trái thân (nguồn sáng trên-phải)
    _poly(ctx, [(-54, -20), (-30, -20), (-34, 72), (-56, 72)], (0.02, 0.03, 0.05), outline=False)
    ctx.restore()
    _rgba(ctx, (0.03, 0.02, 0.02), 0.35)
    ctx.rectangle(-55, 62, 16, 8); ctx.fill()   # bóng tiếp xúc gốc cán kích
    _gpoly(ctx, [(-16, -18 + br), (18, -20 + br), (14, -6 + br), (-12, -4 + br)], trim, lw=1.5, grad=False)
    _circle(ctx, 6, 22 + br, 12, (0.6, 0.6, 0.58), lw=1.6)
    _circle(ctx, 10, 18 + br, 5, (0.92, 0.92, 0.88), outline=False)
    _seg(ctx, (-40, 52 + br), (44, 50 + br), 5, trim)
    for sx, d in ((-44, 1), (40, 0)):
        _gpoly(ctx, [(sx - 18, -14 + sh_up + br), (sx + 16, -16 + sh_up + br), (sx + 20, 8 + br), (sx - 20, 12 + br)],
               shade(ARMOR, 0.7) if d else ARMOR, lw=1.8, grad=False)
        _seg(ctx, (sx - 19, 9 + br), (sx + 19, 6 + br), 2.5, trim, outline=False)
    ctx.set_line_width(2); _rgba(ctx, (0.75, 0.82, 0.9), 0.55)
    ctx.move_to(30, -13 + sh_up + br); ctx.line_to(55, -15 + sh_up + br); ctx.stroke()
    ctx.save(); ctx.translate(2, -40 + br * 0.6); ctx.rotate(math.radians(tilt))
    _head(ctx, 0, -24, 27, kit, expr, mouth, True, ph)
    ctx.restore()
    if expr in ("shout", "angry"):
        shake = 1.5 * math.sin(TAU * ph * 4) if expr == "shout" else 0.0
        el = (52, 46 + br); fist = (30 + shake, 14 + br)
        _limb(ctx, (42, -2 + br), el, 15, ARMOR)
        _limb(ctx, el, fist, 13, ARMOR)
        _seg(ctx, (38, 22 + br), (46, 30 + br), 3, trim, outline=False)
        ctx.save(); ctx.translate(*fist); ctx.rotate(-0.5)
        _gpoly(ctx, [(-9, -7), (8, -8), (11, 0), (8, 8), (-8, 8)], skin, lw=1.6, grad=False)
        ctx.set_line_width(1.1); _rgba(ctx, shade(skin, 0.5))
        for yy in (-3.5, 0.5, 4.5):
            ctx.move_to(4, yy); ctx.line_to(10, yy)
        ctx.move_to(-4, -7); ctx.curve_to(2, -4, 3, -1, 4, 2)
        ctx.stroke()
        ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 đơn vị = 1,8 m.
       view="bust": cận cảnh nửa người, gốc ở giữa ngực, đầu cao khoảng 60 đơn vị."""
    kit = kit or {}
    ph = ph % 1.0
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        if anim not in ("idle", "walk", "run", "attack", "die", "dead"):
            anim = "idle"
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
