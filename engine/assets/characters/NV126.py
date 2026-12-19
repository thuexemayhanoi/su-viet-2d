# -*- coding: utf-8 -*-
"""NV126 – Mộc Thạnh (tướng Minh, 1406–1407): thận trọng, giáp đỏ sẫm, kiếm, mũ sắt nhọn tua đỏ."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV126", "ten": "Mộc Thạnh", "height": 1.02}

TAU = math.tau
RED = hex2rgb("#922B21")
GOLD = (0.82, 0.63, 0.26)
HAIR = (0.08, 0.06, 0.05)
STEEL = (0.80, 0.81, 0.84)
BRACER = (0.42, 0.30, 0.24)
LIGHT = (1.0, 0.95, 0.82)
LDIR = (0.55, -0.83)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _lit(c, k=0.22):
    return mix(c, (1.0, 0.97, 0.90), k)


def _gf(ctx, base, p0, p1, lw=2.0, dark=0.62, outline=True):
    g = cairo.LinearGradient(p0[0], p0[1], p1[0], p1[1])
    g.add_color_stop_rgb(0, *_lit(base, 0.18)); g.add_color_stop_rgb(1, *shade(base, dark))
    ctx.set_source(g)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _ell(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()


def _limb(ctx, p, q, w, col):
    _seg(ctx, p, q, w, col)
    dx, dy = q[0] - p[0], q[1] - p[1]
    L = math.hypot(dx, dy) or 1.0
    n = (-dy / L, dx / L)
    if n[0] * LDIR[0] + n[1] * LDIR[1] < 0:
        n = (-n[0], -n[1])
    o = w * 0.26
    _seg(ctx, (p[0] + n[0] * o, p[1] + n[1] * o), (q[0] + n[0] * o, q[1] + n[1] * o), w * 0.28, _lit(col, 0.28), outline=False)
    _seg(ctx, (p[0] - n[0] * o, p[1] - n[1] * o), (q[0] - n[0] * o, q[1] - n[1] * o), w * 0.30, shade(col, 0.62), outline=False)


# ---------------------------------------------------------------- khuôn mặt (R = 10)
EYE_OPEN = {"neutral": 0.85, "angry": 0.62, "determined": 0.72, "sad": 0.70, "shout": 1.05, "smile": 0.45, "fear": 1.4}
BROW = {"neutral": (0.4, 0.0), "angry": (2.6, -1.0), "determined": (1.6, -0.5), "sad": (-2.4, 0.9),
        "shout": (2.2, -1.3), "smile": (-0.8, -0.9), "fear": (-2.6, -1.5)}
CORNER = {"neutral": 0.3, "angry": 1.0, "determined": 0.45, "sad": 1.3, "shout": 0.4, "smile": -1.3, "fear": 0.8}
MOUTHS = {"X": (3.8, 0.0), "A": (3.6, 3.8), "E": (4.4, 2.0), "I": (4.4, 1.1),
          "O": (2.6, 3.3), "U": (1.8, 2.2), "F": (3.4, 0.9)}


def _mouth_path(ctx, mx, my, mw, mh, cr):
    ctx.move_to(mx - mw / 2, my + cr * 0.5)
    ctx.curve_to(mx - mw / 3, my - mh * 0.4, mx + mw / 3, my - mh * 0.4, mx + mw / 2, my + cr * 0.4)
    ctx.curve_to(mx + mw / 3, my + mh, mx - mw / 3, my + mh, mx - mw / 2, my + cr * 0.5)
    ctx.close_path()


def _face(ctx, kit, cx, cy, s, expr="neutral", mouth="X", blink=False, closed=False):
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    metal = hex2rgb(kit.get("mau_giap", "#757575"))
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    L = 2.0 / s
    _ell(ctx, -5.0, 1.2, 2.0, 2.9); _gf(ctx, skin, (-4, -1), (-7, 4), L * 0.7)
    _ell(ctx, 0.3, 0.3, 8.4, 10.0); _gf(ctx, skin, (6, -8), (-7, 7), L)
    ctx.save(); _ell(ctx, 0.3, 0.3, 8.4, 10.0); ctx.clip()
    _ell(ctx, 1.0, -5.6, 10.0, 2.6); _c(ctx, (0.25, 0.12, 0.06), 0.38); ctx.fill()
    _ell(ctx, -6.5, 2.0, 4.5, 11.0); _c(ctx, (0.30, 0.15, 0.08), 0.25); ctx.fill()
    _ell(ctx, 5.5, 9.8, 6.0, 2.2); _c(ctx, (0.30, 0.15, 0.08), 0.22); ctx.fill()
    ctx.restore()
    ctx.new_path(); ctx.save(); ctx.translate(0.3, 0.3); ctx.scale(8.4, 10.0)
    ctx.arc(0, 0, 0.93, -1.0, 0.35); ctx.restore()
    ctx.set_line_width(0.7); _c(ctx, LIGHT, 0.55); ctx.stroke()
    _poly(ctx, [(-6.8, -4.5), (-3.6, -4.5), (-3.9, 3.5), (-6.4, 2.6)], HAIR, outline=False)
    o = EYE_OPEN.get(expr, 0.85)
    if blink or closed:
        o = 0.08
    bi, bo = BROW.get(expr, (0.4, 0.0))
    for ex, ew, inner in ((1.6, 1.55, 1), (6.3, 1.1, -1)):
        ey = -1.0
        if o > 0.15:
            _ell(ctx, ex, ey, ew, 1.15 * o); _c(ctx, (0.97, 0.95, 0.90)); ctx.fill()
            pr = 0.68 if expr != "fear" else 0.45
            _circle(ctx, ex + 0.35 * ew, ey, min(pr, 1.1 * o) * (ew / 1.5), HAIR, outline=False)
            _circle(ctx, ex + 0.55 * ew, ey - 0.3, 0.24, (1, 1, 1), outline=False)
        ctx.set_line_width(0.85); _c(ctx, OUTLINE)
        ctx.move_to(ex - ew, ey + 0.1)
        ctx.curve_to(ex - ew * 0.4, ey - 1.3 * o - 0.1, ex + ew * 0.4, ey - 1.3 * o - 0.1, ex + ew, ey + 0.1)
        ctx.stroke()
        if expr in ("smile", "angry") and o > 0.15:
            ctx.set_line_width(0.5); ctx.move_to(ex - ew, ey + 0.5)
            ctx.curve_to(ex - ew * 0.3, ey + 0.1, ex + ew * 0.3, ey + 0.1, ex + ew, ey + 0.4); ctx.stroke()
        xin, xout = ex + inner * ew * 1.05, ex - inner * ew * 1.25
        yin, yout = -3.5 + bi * 0.8, -3.5 + bo
        ctx.move_to(xout, yout + 0.7); ctx.line_to(xin, yin + 0.5); ctx.line_to(xin, yin - 0.5)
        ctx.line_to(xout, yout - 0.8); ctx.close_path(); _c(ctx, HAIR); ctx.fill()
    ctx.set_line_width(0.45); _c(ctx, shade(skin, 0.55))
    ctx.move_to(0.3, 1.0); ctx.line_to(1.6, 1.5); ctx.stroke()
    if expr in ("angry", "determined", "shout"):
        ctx.move_to(4.0, -3.6); ctx.line_to(3.6, -1.9); ctx.stroke()
        ctx.move_to(4.6, -0.5); ctx.line_to(5.6, 0.2); ctx.stroke()
    if expr in ("sad", "fear"):
        for yy in (-6.0, -7.2):
            ctx.move_to(1.5, yy); ctx.curve_to(3, yy - 0.6, 4.5, yy - 0.6, 6, yy); ctx.stroke()
    if expr == "smile":
        ctx.move_to(1.0, 4.2); ctx.curve_to(1.4, 5.8, 2.2, 6.8, 2.9, 7.2); ctx.stroke()
    _poly(ctx, [(4.2, -1.5), (9.3, 3.3), (6.6, 3.9), (5.2, 3.0)], shade(skin, 0.97), lw=L * 0.6)
    _seg(ctx, (6.6, 3.9), (5.4, 3.3), 0.5, shade(skin, 0.55), outline=False)
    _seg(ctx, (5.6, -0.4), (8.4, 2.9), 0.5, _lit(skin, 0.5), outline=False)
    mw, mh = MOUTHS.get(mouth, MOUTHS["X"])
    if closed:
        mw, mh = 3.2, 0.0
    if expr == "shout":
        mw, mh = max(mw, 3.4) * 1.15, max(mh, 2.8) * 1.4
    if expr == "fear" and mh > 0:
        mh *= 1.2
    cr = CORNER.get(expr, 0.3)
    mx, my = 5.3, 6.9
    if mh < 0.2:
        ctx.set_line_width(0.95); _c(ctx, (0.35, 0.10, 0.08))
        ctx.move_to(mx - mw / 2, my + cr); ctx.curve_to(mx - mw / 4, my - 0.2, mx + mw / 4, my - 0.2, mx + mw / 2, my + cr * 0.8)
        ctx.stroke()
    else:
        _mouth_path(ctx, mx, my, mw, mh, cr)
        _c(ctx, (0.30, 0.06, 0.05)); ctx.fill_preserve()
        ctx.set_line_width(0.6); _c(ctx, OUTLINE); ctx.stroke()
        ctx.save(); _mouth_path(ctx, mx, my, mw, mh, cr); ctx.clip()
        if mouth in ("A", "E", "I", "F") or expr == "shout":
            ctx.rectangle(mx - mw, my - mh, 2 * mw, mh * 0.5 + 0.3); _c(ctx, (0.96, 0.94, 0.86)); ctx.fill()
        if mh > 1.2:
            _ell(ctx, mx, my + mh * 0.75, mw * 0.35, mh * 0.3); _c(ctx, (0.78, 0.32, 0.30)); ctx.fill()
        ctx.restore()
        if mouth == "F":
            _seg(ctx, (mx - mw / 2, my + 0.8), (mx + mw / 2, my + 0.8), 0.8, shade(skin, 0.75), outline=False)
        if mouth in ("O", "U"):
            ctx.set_line_width(0.5); _c(ctx, shade(skin, 0.6)); _mouth_path(ctx, mx, my, mw + 1.2, mh + 0.8, cr); ctx.stroke()
    jaw = mh * 0.6
    ctx.set_line_cap(1)
    for tx, sg in ((mx - mw / 2 - 0.9, -1), (mx + mw / 2 + 0.9, 1)):
        ctx.move_to(5.4, 4.7); ctx.curve_to(5.4 + sg * 1.5, 4.3, tx, 5.2, tx, my + 1.6 + cr * 0.4 + jaw * 0.4)
        ctx.set_line_width(1.1); _c(ctx, HAIR); ctx.stroke()
    _poly(ctx, [(3.8, 9.0 + jaw), (6.8, 8.8 + jaw), (5.6, 14.4 + jaw), (4.6, 13.6 + jaw)], HAIR, lw=L * 0.4)
    if expr == "fear":
        _poly(ctx, [(8.0, -4.6), (8.7, -2.8), (7.3, -2.8)], (0.75, 0.88, 1.0), lw=L * 0.4)
    # mũ sắt nhọn kiểu Minh
    ctx.move_to(-10.4, -2.6); ctx.arc(0.2, -2.6, 10.6, math.pi, TAU); ctx.close_path()
    _gf(ctx, metal, (6, -12), (-9, -2), L)
    ctx.new_path(); ctx.arc(0.2, -2.6, 8.4, math.radians(-75), math.radians(-30))
    ctx.set_line_width(1.3); _c(ctx, LIGHT, 0.75); ctx.stroke()
    _ell(ctx, 4.6, -9.0, 1.6, 0.9); _c(ctx, (1, 1, 0.96), 0.9); ctx.fill()
    for k in (-5.0, 0.2, 5.4):
        _seg(ctx, (k * 0.9, -12.0 + abs(k) * 0.25), (k * 1.45, -2.9), 0.7, GOLD, outline=False)
    _poly(ctx, [(-10.8, -3.6), (11.2, -3.6), (11.2, -1.8), (-10.8, -1.8)], GOLD, lw=L * 0.6)
    _poly(ctx, [(9.0, -2.2), (14.2, -1.4), (9.0, -0.6)], shade(metal, 0.9), lw=L * 0.5)
    _poly(ctx, [(-10.6, -2.0), (-12.6, 9.0), (-4.8, 9.6), (-5.0, -2.0)], RED, lw=L * 0.7)
    _poly(ctx, [(-5.0, -1.8), (-4.8, 9.4), (-7.0, 9.5), (-7.2, -1.8)], shade(RED, 0.6), outline=False)
    for yy in (1.5, 5.0, 8.2):
        for xx in (-9.6, -7.0):
            _circle(ctx, xx - (yy * 0.15), yy, 0.45, GOLD, outline=False)
    _seg(ctx, (0.2, -13.0), (0.2, -20.0), 1.3, GOLD)
    _poly(ctx, [(0.2, -17.6), (-3.4, -12.0), (-1.2, -13.2), (0.2, -11.6), (1.8, -13.0), (3.6, -12.2)], (0.78, 0.10, 0.08), lw=L * 0.5)
    _circle(ctx, 0.2, -20.6, 1.2, GOLD, lw=L * 0.4)
    ctx.restore()


def _sword(ctx, hand, ang):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    butt = (hand[0] - d[0] * 7, hand[1] - d[1] * 7)
    tip = (hand[0] + d[0] * 46, hand[1] + d[1] * 46)
    base = (hand[0] + d[0] * 4, hand[1] + d[1] * 4)
    _seg(ctx, butt, base, 3, (0.25, 0.12, 0.08))
    _circle(ctx, butt[0], butt[1], 2, GOLD, lw=1)
    _poly(ctx, [(base[0] + n[0] * 2.2, base[1] + n[1] * 2.2), (tip[0] - d[0] * 4 + n[0] * 1.4, tip[1] - d[1] * 4 + n[1] * 1.4),
                tip, (tip[0] - d[0] * 4 - n[0] * 1.4, tip[1] - d[1] * 4 - n[1] * 1.4),
                (base[0] - n[0] * 2.2, base[1] - n[1] * 2.2)], STEEL, lw=1.2)
    _seg(ctx, base, (tip[0] - d[0] * 5, tip[1] - d[1] * 5), 0.6, (1, 1, 1), outline=False)
    _seg(ctx, (base[0] - n[0] * 5, base[1] - n[1] * 5), (base[0] + n[0] * 5, base[1] + n[1] * 5), 2.5, GOLD)


def _full(ctx, kit, anim, ph, expr, mouth):
    p = pose(anim, ph, "slash")
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    pants = (0.20, 0.13, 0.12)
    dead = anim in ("die", "dead")
    k = 1.0 if anim == "dead" else (min(1.0, ph * 1.3) if anim == "die" else 0.0)
    s = math.sin(TAU * ph)
    ctx.save(); ctx.translate(-6 - 38 * k, 0); ctx.scale(1.0, 0.16)
    ctx.arc(0, 0, 30 + 42 * k, 0, TAU); ctx.restore()
    _c(ctx, (0.05, 0.03, 0.02), 0.26); ctx.fill()
    if k < 0.5:     # bóng tiếp đất đậm sát bàn chân
        _ell(ctx, 2, 0, 16, 2.4); _c(ctx, (0.04, 0.02, 0.01), 0.35); ctx.fill()
    if dead and k > 0.55:
        _sword(ctx, (40 - 10 * k, -3), 95)
    ctx.save(); ctx.scale(1.02, 1.02)
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    lean = p["lean"]
    if anim == "idle":
        lean += 1.2 * s
    hip = (0, -50 - p["bob"])
    sh = _pt(hip, 180 + lean, 30 + (0.6 * s if anim == "idle" else 0))
    nod = (2.0 * s if anim == "idle" else 3.0 * math.sin(TAU * ph * 2) if anim in ("walk", "run") else 0)
    head = _pt(sh, 180 + lean + nod, 13)
    run = anim == "run"
    fl = math.sin(TAU * ph * (2 if run else 1)) * (5 if anim in ("walk", "run") else 2)
    tr = 14 if run else (6 if anim == "walk" else 0)
    ctx.move_to(sh[0] - 4, sh[1] - 2)
    ctx.curve_to(sh[0] - 16 - tr, sh[1] + 14, hip[0] - 22 - tr, hip[1] + 10 + fl, hip[0] - 26 - tr * 1.6, hip[1] + 30 + fl)
    ctx.line_to(hip[0] - 8 - tr * 0.6, hip[1] + 34 - fl)
    ctx.curve_to(hip[0] - 6, hip[1] + 10, sh[0] + 2, sh[1] + 12, sh[0] + 4, sh[1])
    ctx.close_path(); _gf(ctx, shade(RED, 0.55), (sh[0], sh[1]), (hip[0] - 25, hip[1] + 30), 2)

    def leg(lg, col, near):
        kn = _pt(hip, lg[0], 25); f = _pt(kn, lg[0] - lg[1], 24)
        _limb(ctx, hip, kn, 10 if near else 9, col)
        _limb(ctx, kn, f, 8.5, (0.13, 0.10, 0.09))
        _poly(ctx, [(f[0] - 4, f[1] - 3), (f[0] + 10, f[1] - 2), (f[0] + 10, f[1] + 3), (f[0] - 4, f[1] + 3)],
              (0.10, 0.07, 0.06), lw=1)
        _seg(ctx, mix(kn, f, 0.15), mix(kn, f, 0.15), 6, GOLD, outline=False)

    def arm(a, col, near):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _limb(ctx, sh, e, 8 if near else 7, col)
        _limb(ctx, e, h, 7, shade(col, 0.9))
        _limb(ctx, mix(e, h, 0.55), mix(e, h, 0.95), 7.5, BRACER if near else shade(BRACER, 0.75))
        _circle(ctx, h[0], h[1], 3.4, skin, lw=1)
        return h, a[0] + a[1]

    _seg(ctx, (hip[0] - 6, hip[1] + 2), (hip[0] - 24, hip[1] + 20), 4, (0.12, 0.08, 0.06))
    arm(p["armF"], shade(RED, 0.65), False)
    leg(p["legB"], shade(pants, 0.8), False)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 12 * n[0], hip[1] - 12 * n[1]), (hip[0] + 12 * n[0], hip[1] + 12 * n[1]),
             (sh[0] + 11 * n[0], sh[1] + 11 * n[1]), (sh[0] - 11 * n[0], sh[1] - 11 * n[1])]
    ctx.move_to(*torso[0])
    for q in torso[1:]:
        ctx.line_to(*q)
    ctx.close_path(); _gf(ctx, RED, torso[2], torso[0], 2)
    # đổ khối: mảng tối mép sau, ánh viền mép trước (hướng nguồn sáng)
    _poly(ctx, [torso[0], mix(torso[0], torso[1], 0.28), mix(torso[3], torso[2], 0.28), torso[3]], shade(RED, 0.55), outline=False)
    _seg(ctx, mix(torso[1], torso[2], 0.08), mix(torso[1], torso[2], 0.92), 1.6, _lit(RED, 0.55), outline=False)
    for i in range(1, 4):
        for j in (-1, 0, 1):
            c = mix(hip, sh, i / 4.2)
            _circle(ctx, c[0] + j * 6 * n[0], c[1] + j * 6 * n[1], 0.9, GOLD, outline=False)
    mid = mix(hip, sh, 0.62)
    _circle(ctx, mid[0] + 4 * n[0], mid[1] + 4 * n[1], 4.2, mix(GOLD, STEEL, 0.4), lw=1.2)
    _circle(ctx, mid[0] + 5 * n[0], mid[1] + 3 * n[1] - 1, 1.3, (1, 1, 0.9), outline=False)
    _seg(ctx, torso[0], torso[1], 3.5, GOLD)
    sk = [(hip[0] - 13, hip[1]), (hip[0] + 13, hip[1]), (hip[0] + 17, hip[1] + 19), (hip[0] - 17, hip[1] + 19)]
    ctx.move_to(*sk[0])
    for q in sk[1:]:
        ctx.line_to(*q)
    ctx.close_path(); _gf(ctx, shade(RED, 0.9), (hip[0] + 12, hip[1]), (hip[0] - 14, hip[1] + 18), 1.5)
    _poly(ctx, [(hip[0] - 12, hip[1] + 1), (hip[0] + 12, hip[1] + 1), (hip[0] + 13, hip[1] + 5), (hip[0] - 13, hip[1] + 5)],
          (0.08, 0.03, 0.02), outline=False)
    for t in (0.35, 0.7):
        _seg(ctx, mix(sk[0], sk[3], t), mix(sk[1], sk[2], t), 0.8, shade(RED, 0.5), outline=False)
    _seg(ctx, (hip[0], hip[1] + 1), (hip[0], hip[1] + 19), 0.8, shade(RED, 0.5), outline=False)
    _seg(ctx, sk[3], sk[2], 1.6, GOLD, outline=False)
    leg(p["legF"], pants, True)
    _limb(ctx, sh, mix(sh, head, 0.6), 7, skin)
    ex = expr
    if anim == "attack" and ex == "neutral":
        ex = "shout" if 0.35 < ph < 0.62 else "determined"
    if anim == "die" and ex == "neutral":
        ex = "fear"
    _face(ctx, kit, head[0], head[1], 0.95, ex, mouth, closed=(anim == "dead"))
    _poly(ctx, [(sh[0] - 7, sh[1] - 3), (sh[0] + 7, sh[1] - 4), (sh[0] + 9, sh[1] + 7), (sh[0] - 8, sh[1] + 8)],
          mix(RED, GOLD, 0.15), lw=1.5)
    _seg(ctx, (sh[0] - 5, sh[1] - 2.5), (sh[0] + 6, sh[1] - 3.2), 1.2, LIGHT, outline=False)
    hF, aF = arm(p["armB"], RED, True)
    if not dead or k < 0.55:
        _sword(ctx, hF, aF)
    if anim == "attack" and 0.35 < ph < 0.62:
        t = (ph - 0.35) / 0.27
        ctx.new_path(); ctx.arc(sh[0], sh[1], 52, math.radians(-80 - 20 * t), math.radians(10 + 30 * t))
        ctx.set_line_width(5); _c(ctx, (1, 1, 0.95), 0.35 * (1 - abs(t - 0.5)))
        ctx.stroke()
    ctx.restore()


def _bust(ctx, kit, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    s = math.sin(TAU * ph)
    bob = 1.0 * s
    tilt = {"shout": 5, "angry": 4, "determined": 2, "fear": -5, "sad": -4, "smile": -1}.get(expr, 0)
    tilt += 1.2 * math.sin(TAU * ph * 2)
    shake = 0.8 * math.sin(TAU * ph * 9) if expr == "fear" else 0.0
    hy = {"sad": 3, "fear": 2, "shout": -2}.get(expr, 0)
    ctx.save(); ctx.translate(shake, bob)
    _poly(ctx, [(-40, -14), (30, -20), (40, 48), (-46, 48)], shade(RED, 0.45), lw=2.5)
    ctx.move_to(-34, -16); ctx.curve_to(-20, -24, 20, -26, 34, -16)
    ctx.line_to(30, 48); ctx.line_to(-30, 48); ctx.close_path()
    _gf(ctx, RED, (28, -22), (-30, 40), 2.5)
    _poly(ctx, [(-34, -16), (-22, -20), (-20, 48), (-30, 48)], shade(RED, 0.55), outline=False)
    _seg(ctx, (31, -10), (28, 44), 2.0, _lit(RED, 0.5), outline=False)
    for r in range(5):
        for c in range(-3, 4):
            _circle(ctx, c * 8 + (r % 2) * 4, -6 + r * 10, 1.5, GOLD, outline=False)
    _circle(ctx, 6, 14, 11, mix(GOLD, STEEL, 0.4), lw=2)
    ctx.arc(6, 14, 7, 0, TAU); ctx.set_line_width(1.2); _c(ctx, shade(GOLD, 0.6)); ctx.stroke()
    _ell(ctx, 9, 10, 3.5, 2.2); _c(ctx, (1, 1, 0.92), 0.8); ctx.fill()
    _ell(ctx, -2, -10, 20, 7); _c(ctx, (0.12, 0.04, 0.03), 0.35); ctx.fill()
    # bóng vai giáp đổ xuống ngực
    _ell(ctx, -30, 10, 12, 4); _c(ctx, (0.10, 0.03, 0.02), 0.4); ctx.fill()
    _ell(ctx, 32, 9, 12, 3.5); _c(ctx, (0.10, 0.03, 0.02), 0.3); ctx.fill()
    _poly(ctx, [(-44, -14 - bob * 0.5), (-22, -22), (-18, 4), (-42, 8)], shade(mix(RED, GOLD, 0.12), 0.7), lw=2.2)
    _poly(ctx, [(18, -22), (42, -16 - bob * 0.5), (46, 8), (20, 6)], mix(RED, GOLD, 0.12), lw=2.2)
    _seg(ctx, (22, -20), (41, -15), 1.4, LIGHT, outline=False)
    for y in (-8, 0):
        _seg(ctx, (21, y - 4), (44, y + 1), 1.2, GOLD, outline=False)
        _seg(ctx, (-41, y + 1), (-20, y - 4), 1.2, shade(GOLD, 0.6), outline=False)
    _poly(ctx, [(-6, -36 + hy), (12, -36 + hy), (11, -16), (-7, -16)], skin, lw=2)
    _poly(ctx, [(-6, -36 + hy), (12, -36 + hy), (11, -31 + hy), (-7, -28 + hy)], shade(skin, 0.6), outline=False)
    _seg(ctx, (10, -30 + hy), (10, -18), 1.2, _lit(skin, 0.4), outline=False)
    _poly(ctx, [(-12, -20), (16, -22), (14, -14), (-10, -12)], shade(RED, 0.8), lw=2)
    _seg(ctx, (-11, -19), (15, -21), 1.8, GOLD, outline=False)
    ctx.save(); ctx.translate(3, -50 + hy); ctx.rotate(math.radians(tilt))
    blink = ((ph * 2.3) % 1.0) > 0.94
    _face(ctx, kit, 0, 0, 2.55, expr, mouth, blink=blink)
    ctx.restore()
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 = 1,8 m.
       view="bust": nửa người, gốc giữa ngực, đầu cao ~60 đơn vị."""
    ph = ph % 1.0
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
