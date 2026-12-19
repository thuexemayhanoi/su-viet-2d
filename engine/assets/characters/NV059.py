# -*- coding: utf-8 -*-
"""NV059 – Lê Hoàn (Lê Đại Hành), Hoàng đế Đại Cồ Việt.
Giáp vàng đồng, áo choàng đỏ, mắt sắc, ria mép mỏng, chòm râu cằm, đao lớn.
Nguồn sáng chính: trên bên phải (trước mặt), mặt sau đổ khối tối."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV059", "ten": "Lê Hoàn (Lê Đại Hành)", "height": 1.03}

TAU = math.tau
GOLD = hex2rgb("#B9770E")
CAPE = (0.70, 0.10, 0.08)
HAIR = (0.07, 0.05, 0.04)
LIP = (0.62, 0.22, 0.18)
MOUTH_IN = (0.28, 0.04, 0.04)
# độ mở mắt, nghiêng mày (+ = cau), nâng mày, khóe miệng
EXPR = {"neutral": (1.0, 0.2, 0.0, 0.0), "angry": (0.55, 3.2, -1.4, -1.8),
        "determined": (0.75, 1.6, -0.7, -0.6), "sad": (0.60, -2.8, 1.2, -2.0),
        "shout": (1.25, 2.8, -0.8, 0.0), "smile": (0.40, -0.3, 0.8, 2.0),
        "fear": (1.60, -2.4, 2.2, -1.2)}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()


def _grad(ctx, x0, y0, x1, y1, c0, c1):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    g.add_color_stop_rgb(0, *c0); g.add_color_stop_rgb(1, *c1)
    ctx.set_source(g)


def _fill_out(ctx, lw=1.5):
    ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _path(ctx, pts):
    ctx.new_path(); ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()


def _gpoly(ctx, pts, c_lit, c_dark, lw=1.5):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    _path(ctx, pts)
    _grad(ctx, max(xs), min(ys), min(xs), max(ys), c_lit, c_dark)
    _fill_out(ctx, lw)


# ---------------------------------------------------------------- mặt (r = 10)
def _face(ctx, cx, cy, s, skin, expr="neutral", mouth="X", ph=0.0, blink=False):
    o, tilt, raise_, curve = EXPR.get(expr, EXPR["neutral"])
    if blink:
        o = 0.08
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    ctx.new_path()
    _ell(ctx, -2.2, -1.5, 9.2, 9.0); _c(ctx, HAIR); _fill_out(ctx, 0.9)
    _ell(ctx, 0.8, 0.3, 9.2, 10.2)
    _grad(ctx, 8, -7, -8, 7, mix(skin, (1, 0.95, 0.85), 0.35), shade(skin, 0.62))
    _fill_out(ctx, 0.9)
    ctx.save(); _ell(ctx, 0.8, 0.3, 9.2, 10.2); ctx.clip()
    _ell(ctx, -6.5, 2, 5.5, 10); _c(ctx, shade(skin, 0.5), 0.55); ctx.fill()
    _ell(ctx, 3, 11.8, 8.5, 2.8); _c(ctx, shade(skin, 0.5), 0.5); ctx.fill()
    ctx.rectangle(-12, -12, 26, 6.2); _c(ctx, (0.2, 0.08, 0.02), 0.35); ctx.fill()   # bóng vành mũ
    _ell(ctx, 8.6, -0.5, 1.5, 6.5); _c(ctx, (1, 0.95, 0.8), 0.6); ctx.fill()          # rim light
    _ell(ctx, 4.5, 3.6, 2.0, 1.3); _c(ctx, (0.85, 0.35, 0.3), 0.18); ctx.fill()       # má
    ctx.restore()
    _ell(ctx, -3.4, 1.0, 1.8, 2.6); _c(ctx, shade(skin, 0.78)); _fill_out(ctx, 0.7)
    _poly(ctx, [(-1.6, -5), (0.6, -5), (-0.4, 2.5), (-1.8, 1.5)], HAIR, outline=False)
    for ex, w in ((0.6, 1.8), (5.0, 2.5)):
        ey = -1.3
        ctx.new_path(); ctx.move_to(ex - w, ey)
        ctx.curve_to(ex - w / 2, ey - 2.3 * o, ex + w / 2, ey - 2.3 * o, ex + w, ey - 0.5)
        ctx.curve_to(ex + w / 2, ey + 1.5 * o, ex - w / 2, ey + 1.5 * o, ex - w, ey)
        ctx.close_path()
        ctx.save(); _c(ctx, (0.97, 0.95, 0.90)); ctx.fill_preserve(); ctx.clip()
        ix = ex + 0.3 * w - (0.3 if expr == "fear" else 0)
        pr = 0.9 if expr == "fear" else 1.35
        _circle(ctx, ix, ey - 0.3, pr, (0.24, 0.14, 0.07), outline=False)
        _circle(ctx, ix, ey - 0.3, pr * 0.55, (0.02, 0.02, 0.02), outline=False)
        _circle(ctx, ix + 0.45, ey - 0.8, 0.35, (1, 1, 1), outline=False)
        ctx.restore()
        ctx.new_path(); ctx.move_to(ex - w - 0.2, ey + 0.1)
        ctx.curve_to(ex - w / 2, ey - 2.35 * o, ex + w / 2, ey - 2.35 * o, ex + w + 0.5, ey - 0.9)
        ctx.set_line_width(1.1); _c(ctx, OUTLINE); ctx.stroke()
        base = -4.4 - raise_
        if ex < 2:
            inner, outer = (ex + w + 0.3, base + 0.6 * tilt), (ex - w - 0.4, base - 0.4 * tilt + 0.3)
        else:
            inner, outer = (ex - w - 0.2, base + 0.6 * tilt), (ex + w + 0.6, base - 0.4 * tilt - 0.2)
        ctx.new_path(); ctx.move_to(inner[0], inner[1] - 0.6)
        ctx.line_to(outer[0], outer[1] - 0.5); ctx.line_to(outer[0], outer[1] + 0.5)
        ctx.line_to(inner[0], inner[1] + 0.8); ctx.close_path()
        ctx.set_line_width(0.6); ctx.set_line_join(1); _c(ctx, HAIR); ctx.fill_preserve(); ctx.stroke()
    if tilt > 1.0:
        _seg(ctx, (2.7, -4.4), (2.9, -2.4), 0.5, shade(skin, 0.45), outline=False)
        _seg(ctx, (3.4, -4.2), (3.5, -2.6), 0.4, shade(skin, 0.45), outline=False)
    if tilt < -1.0:
        _seg(ctx, (1.5, -7.0), (4.5, -7.3), 0.4, shade(skin, 0.55), outline=False)
        _seg(ctx, (2.0, -8.0), (4.2, -8.2), 0.35, shade(skin, 0.55), outline=False)
    ctx.new_path(); ctx.move_to(6.0, -1.4)
    ctx.curve_to(7.4, 0.5, 9.9, 2.8, 8.4, 4.3); ctx.line_to(6.7, 4.1)
    _c(ctx, shade(skin, 0.88)); ctx.fill_preserve(); ctx.set_line_width(0.65); _c(ctx, OUTLINE); ctx.stroke()
    _circle(ctx, 7.4, 3.7, 0.45, shade(skin, 0.4), outline=False)
    if curve > 0.5:
        ctx.new_path(); ctx.move_to(4.0, 4.5); ctx.curve_to(3.4, 6.5, 3.8, 8, 4.6, 8.6)
        ctx.set_line_width(0.55); _c(ctx, shade(skin, 0.5)); ctx.stroke()
    mx, my = 6.3, 7.4
    m = mouth
    if expr == "shout" and m == "X":
        m = "A"
    big = 1.4 if expr == "shout" else 1.15
    drop = 0.0
    ctx.new_path()
    if m == "X":
        ctx.move_to(mx - 2.4, my - 0.7 * curve)
        ctx.curve_to(mx - 0.7, my + 0.6 * curve, mx + 0.7, my + 0.6 * curve, mx + 2.4, my - 0.7 * curve)
        ctx.set_line_width(1.1); _c(ctx, OUTLINE); ctx.stroke()
        _seg(ctx, (mx - 1.1, my + 1.1), (mx + 1.1, my + 1.1), 0.8, LIP, outline=False)
    elif m == "F":
        _poly(ctx, [(mx - 2.1, my - 0.6), (mx + 2.1, my - 0.6), (mx + 2.0, my + 0.5), (mx - 2.0, my + 0.5)],
              (0.97, 0.95, 0.9), lw=0.5)
        ctx.new_path(); ctx.move_to(mx - 2.1, my + 0.9)
        ctx.curve_to(mx - 0.5, my + 0.1, mx + 0.5, my + 0.1, mx + 2.1, my + 0.9)
        ctx.set_line_width(1.4); _c(ctx, LIP); ctx.stroke()
        drop = 0.5
    else:
        w, h = {"A": (2.3, 2.3), "E": (2.7, 1.2), "I": (2.8, 0.6), "O": (1.6, 1.9), "U": (1.0, 1.1)}.get(m, (1.8, 1.2))
        w *= big; h *= big
        cy2 = my + h * 0.45 - 0.25 * curve
        _ell(ctx, mx, cy2, w, h); _c(ctx, MOUTH_IN); ctx.fill_preserve()
        ctx.save(); ctx.clip()
        if m in ("A", "E", "I"):
            ctx.rectangle(mx - w, cy2 - h, 2 * w, h * (0.5 if m != "I" else 1.2))
            _c(ctx, (0.97, 0.95, 0.9)); ctx.fill()
        if m in ("A", "O"):
            _ell(ctx, mx, cy2 + h * 0.75, w * 0.6, h * 0.4); _c(ctx, (0.85, 0.35, 0.35)); ctx.fill()
        ctx.restore()
        _ell(ctx, mx, cy2, w, h)
        ctx.set_line_width(1.0 if m not in ("O", "U") else 1.6)
        _c(ctx, LIP if m in ("O", "U") else OUTLINE); ctx.stroke()
        drop = max(0.0, h * 1.3 - 0.7)
    for sx, ex2 in ((-1, mx - 3.0), (1, mx + 2.7)):
        ctx.new_path(); ctx.move_to(mx + 0.2 * sx, my - 2.1)
        ctx.curve_to(mx + 1.4 * sx, my - 2.3, ex2, my - 1.7, ex2 - 0.2 * sx, my + 0.4)
        ctx.set_line_width(0.8); _c(ctx, HAIR); ctx.stroke()
    _poly(ctx, [(mx - 1.0, my + 2.5 + drop), (mx + 1.0, my + 2.5 + drop), (mx + 0.2, my + 5.5 + drop)],
          HAIR, outline=False)
    ctx.restore()


# ---------------------------------------------------------------- mũ trụ
def _helm(ctx, cx, cy, s, ph=0.0, flutter=0.0):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    for i in range(4):
        sw = math.sin(TAU * ph + i) * 1.2 + flutter
        ctx.new_path(); ctx.move_to(1.5, -21)
        ctx.curve_to(-3, -23 + i, -7 - sw, -18 + i * 1.5, -10 - sw * 1.5, -13 + i * 2)
        ctx.set_line_width(1.6); _c(ctx, shade(CAPE, 0.8 + 0.08 * i)); ctx.stroke()
    _gpoly(ctx, [(-11, -4.2), (12.5, -5.0), (6, -14), (1.5, -21.5), (-6, -14)],
           mix(GOLD, (1, 0.9, 0.5), 0.5), shade(GOLD, 0.5), lw=1.0)
    _poly(ctx, [(-10, -4.5), (-1, -4.8), (-0.5, -19), (-6, -14)], shade(GOLD, 0.45), outline=False)
    _poly(ctx, [(-12, -3.6), (13, -4.6), (12.5, -6.6), (-11.5, -5.6)], (1.0, 0.85, 0.3), lw=0.8)
    _poly(ctx, [(-10.5, -4), (-12.5, 4.5), (-6.5, 4), (-5.5, -4)], shade(GOLD, 0.6), lw=0.8)
    _seg(ctx, (4, -15), (8.5, -6.5), 0.9, (1, 0.97, 0.75), outline=False)
    _circle(ctx, 1.5, -22, 1.6, (1.0, 0.85, 0.3), lw=0.6)
    _circle(ctx, 3.5, -9.5, 1.5, CAPE, lw=0.5)
    ctx.restore()


def _glaive(ctx, hand, ang):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    back = (hand[0] - d[0] * 32, hand[1] - d[1] * 32)
    tip = (hand[0] + d[0] * 70, hand[1] + d[1] * 70)
    _seg(ctx, back, tip, 3.6, (0.38, 0.12, 0.08))
    _seg(ctx, (tip[0] - d[0] * 3, tip[1] - d[1] * 3), (tip[0] + d[0] * 2, tip[1] + d[1] * 2), 5, GOLD)
    p = lambda k, m: (tip[0] + d[0] * k + n[0] * m, tip[1] + d[1] * k + n[1] * m)
    ctx.new_path(); ctx.move_to(*p(0, -2))
    ctx.curve_to(*p(10, -4), *p(24, -2), *p(34, 8))
    ctx.curve_to(*p(24, 11), *p(12, 12), *p(2, 9))
    ctx.close_path()
    _grad(ctx, *p(0, -2), *p(10, 12), (0.94, 0.95, 0.98), (0.45, 0.47, 0.53)); _fill_out(ctx, 1.2)
    _seg(ctx, p(4, 0), p(28, 4), 0.8, (1, 1, 1), outline=False)
    _circle(ctx, p(-6, 0)[0], p(-6, 0)[1], 2.5, CAPE, outline=False)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    cloth = hex2rgb(kit.get("mau_ao", "#B26A00"))
    trim = hex2rgb(kit.get("mau_vien", "#FFEB3B"))
    a2 = anim if anim in ("idle", "walk", "run", "attack", "die", "dead") else "idle"
    p = pose(a2, ph, "slash")
    if a2 == "idle":
        p["armB"] = (25, 70)
    if a2 == "attack":   # tay trước kéo về, thân xoay theo đòn chém
        k = math.sin(math.pi * min(1.0, ph / 0.6))
        p["armF"] = (40 - 30 * k, 70 + 20 * k)
        p["lean"] = p["lean"] - 6 * (1 - k) if ph < 0.35 else p["lean"]
    dropped = a2 == "dead" or (a2 == "die" and ph > 0.3)
    lying = a2 == "dead" or (a2 == "die" and ph > 0.6)
    ctx.save(); ctx.new_path()
    sc = 1.0 - 0.04 * p["bob"]
    _ell(ctx, -18 if lying else -8, 0, (52 if lying else 26) * sc, 4.5 * sc)
    _c(ctx, (0, 0, 0), 0.3); ctx.fill(); ctx.restore()
    if dropped:
        _glaive(ctx, (40, -3), 92)
    ctx.save()
    ctx.scale(1.03, 1.03)
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"]); lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 14)
    fl = (14 if a2 == "run" else 6 if a2 == "walk" else 0) + 3 * math.sin(TAU * ph)
    w2 = 4 * math.sin(TAU * ph * 2)
    cp = [(sh[0] + 4, sh[1] - 2), (sh[0] - 6, sh[1] - 3), (hip[0] - 30 - fl * 1.6, hip[1] + 40 - fl + w2),
          (hip[0] - 19 - fl * 1.3, hip[1] + 44 - fl * 0.8 - w2), (hip[0] - 8 - fl, hip[1] + 46 - fl * 0.6)]
    _gpoly(ctx, cp, mix(CAPE, (1, 0.4, 0.3), 0.25), shade(CAPE, 0.5))

    def leg(lg, dk):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9.5, shade((0.30, 0.16, 0.10), dk)); _seg(ctx, k, f, 8, shade((0.22, 0.13, 0.09), dk))
        _poly(ctx, [(f[0] - 4, f[1] - 6), (f[0] + 10, f[1] - 2), (f[0] + 10, f[1] + 3), (f[0] - 4, f[1] + 3)],
              shade((0.18, 0.11, 0.07), dk), lw=1)

    def arm(a, dk):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 7.5, shade(GOLD, 0.8 * dk)); _seg(ctx, e, h, 6.5, shade(cloth, dk))
        _seg(ctx, mix(e, h, 0.45), mix(e, h, 0.9), 7, shade(GOLD, 0.9 * dk))
        _circle(ctx, h[0], h[1], 3.3, shade(skin, dk), lw=1)
        return h, a[0] + a[1]

    hB, aB = arm(p["armB"], 0.7)
    if not dropped:
        _glaive(ctx, hB, aB)
    leg(p["legB"], 0.68)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    t = [(hip[0] - 12 * n[0], hip[1] - 12 * n[1]), (hip[0] + 12 * n[0], hip[1] + 12 * n[1]),
         (sh[0] + 11 * n[0], sh[1] + 11 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])]
    _gpoly(ctx, t, mix(GOLD, (1, 0.92, 0.55), 0.45), shade(GOLD, 0.5))
    for i in range(1, 5):
        k = i / 5
        _seg(ctx, mix(t[0], t[3], k), mix(t[1], t[2], k), 0.8, shade(GOLD, 0.5), outline=False)
    c = mix(mix(t[0], t[3], 0.68), mix(t[1], t[2], 0.68), 0.62)
    _circle(ctx, c[0], c[1], 5, mix(GOLD, (1, 0.95, 0.7), 0.5), lw=1)
    _circle(ctx, c[0] + 1.2, c[1] - 1.2, 1.6, (1, 1, 0.9), outline=False)
    _seg(ctx, t[2], mix(t[2], t[1], 0.15), 1.6, (1, 0.95, 0.7), outline=False)
    _poly(ctx, [(hip[0] - 14, hip[1] - 1), (hip[0] + 14, hip[1] - 1), (hip[0] + 17, hip[1] + 17),
                (hip[0] - 17, hip[1] + 17)], cloth, lw=1.5)
    for i in range(4):
        x0 = hip[0] - 15 + i * 7.5
        _gpoly(ctx, [(x0, hip[1]), (x0 + 7, hip[1]), (x0 + 7.5, hip[1] + 13), (x0 - 0.5, hip[1] + 13)],
               mix(GOLD, (1, 0.9, 0.5), 0.2 + 0.08 * i), shade(GOLD, 0.55), lw=0.8)
    _seg(ctx, (hip[0] - 13, hip[1] - 1), (hip[0] + 13, hip[1] - 1), 3.5, trim)
    leg(p["legF"], 1.0)
    _seg(ctx, sh, head, 6.5, shade(skin, 0.7), outline=False)
    _poly(ctx, [(sh[0] - 7, sh[1] + 1), (sh[0] + 7, sh[1] - 1), (sh[0] + 3, sh[1] - 4), (sh[0] - 5, sh[1] - 3)],
          CAPE, lw=1)
    blink = a2 == "idle" and (ph * 2) % 1 > 0.95
    _face(ctx, head[0], head[1], 1.1, skin, expr, mouth, ph, blink)
    _helm(ctx, head[0], head[1], 1.1, ph, fl * 0.4)
    arm(p["armF"], 1.0)
    ctx.new_path(); _ell(ctx, sh[0] + 1, sh[1] + 2, 7, 5)
    _grad(ctx, sh[0] + 6, sh[1] - 3, sh[0] - 5, sh[1] + 6, mix(GOLD, (1, 0.9, 0.5), 0.5), shade(GOLD, 0.55))
    _fill_out(ctx, 1.2)
    if a2 == "attack" and 0.35 < ph < 0.6:
        for i, wd in enumerate((7, 4)):
            ctx.new_path(); ctx.arc(sh[0], sh[1], 72 - i * 8, -1.2, 0.6)
            ctx.set_line_width(wd); _c(ctx, (1, 0.97, 0.8), 0.45 - 0.15 * i); ctx.stroke()
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    trim = hex2rgb(kit.get("mau_vien", "#FFEB3B"))
    b = 0.9 * math.sin(TAU * ph) + (1.2 if expr == "shout" else 0)
    sl = {"sad": 6, "fear": -5}.get(expr, 0)
    _gpoly(ctx, [(-52, -4 + sl), (44, -10 + sl), (56, 60), (-62, 60)], mix(CAPE, (1, 0.4, 0.3), 0.2),
           shade(CAPE, 0.5), lw=2)
    body = [(-26, -22 + b * 0.4), (22, -25 + b * 0.4), (40, -12 + sl), (46, 60), (-50, 60), (-44, -9 + sl)]
    _gpoly(ctx, body, mix(GOLD, (1, 0.92, 0.55), 0.45), shade(GOLD, 0.5), lw=2)
    ctx.save(); _path(ctx, body); ctx.clip()
    for r in range(7):
        y = -14 + r * 11 + b * 0.3
        for k in range(9):
            x = -48 + k * 11 + (r % 2) * 5.5
            ctx.new_path(); ctx.arc(x, y, 5.5, 0, math.pi)
            ctx.set_line_width(1.0); _c(ctx, shade(GOLD, 0.5)); ctx.stroke()
    ctx.new_path(); _ell(ctx, -40, 30, 24, 55); _c(ctx, (0.2, 0.08, 0.0), 0.38); ctx.fill()
    ctx.new_path(); _ell(ctx, 4, -14, 26, 10); _c(ctx, (0.2, 0.08, 0.0), 0.38); ctx.fill()
    ctx.new_path(); _ell(ctx, 44, 20, 5, 45); _c(ctx, (1, 0.95, 0.7), 0.5); ctx.fill()
    ctx.restore()
    _circle(ctx, 6, 22 + b * 0.3, 12, mix(GOLD, (1, 0.95, 0.7), 0.45), lw=1.8)
    _circle(ctx, 6, 22 + b * 0.3, 7, shade(GOLD, 0.7), lw=1)
    _circle(ctx, 10, 17 + b * 0.3, 2.8, (1, 1, 0.92), outline=False)
    for x, dk in ((-36, 0.62), (32, 1.0)):
        y = -8 + sl + b * 0.4
        ctx.new_path(); _ell(ctx, x, y, 15, 10)
        _grad(ctx, x + 12, y - 10, x - 12, y + 12, shade(mix(GOLD, (1, 0.9, 0.5), 0.4), dk), shade(GOLD, 0.5 * dk))
        _fill_out(ctx, 1.8)
        _seg(ctx, (x - 12, y + 6), (x + 12, y + 5), 2.2, trim, outline=False)
    tilt = {"shout": -6, "sad": 9, "fear": -5, "angry": 4, "determined": 2, "smile": -2}.get(expr, 0)
    _poly(ctx, [(-6, -38 + b), (15, -38 + b), (14, -20), (-8, -20)], shade(skin, 0.78), lw=1.5)
    _poly(ctx, [(-8, -33 + b), (14, -33 + b), (14, -26 + b), (-8, -26 + b)], shade(skin, 0.48), outline=False)
    _poly(ctx, [(-18, -24), (24, -26), (20, -14), (-16, -12)], CAPE, lw=1.5)
    _seg(ctx, (-17, -23), (23, -25), 1.8, trim, outline=False)
    ctx.save(); ctx.translate(4, -60 + b); ctx.rotate(math.radians(tilt))
    blink = (ph * 3) % 1 > 0.96 and expr not in ("fear", "shout")
    _face(ctx, 0, 0, 2.9, skin, expr, mouth, ph, blink)
    _helm(ctx, 0, 0, 2.9, ph)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 đơn vị = 1,8 m.
       anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
       view="bust": cận cảnh nửa người, gốc giữa ngực.
       expr: neutral | angry | determined | sad | shout | smile | fear
       mouth: X (m,b,p) | A (a,ă,â) | E (e,ê) | I (i,y) | O (o,ô,ơ) | U (u,ư) | F (ph,v)."""
    kit = kit or {}
    ph = (ph or 0.0) % 1.0
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth or "X")
    else:
        if anim == "attack" and expr == "neutral":
            expr = "angry"
        if anim in ("die", "dead") and expr == "neutral":
            expr = "sad"
        _full(ctx, kit, anim, ph, expr, mouth or "X")
    ctx.restore()
