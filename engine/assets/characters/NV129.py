# -*- coding: utf-8 -*-
"""NV129 - Giản Định Đế (Trần Ngỗi), Hậu Trần 1407-1409. Áo bào vàng sờn, kiếm, kim quan nhỏ, râu mảnh."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV129", "ten": "Giản Định Đế (Trần Ngỗi)", "height": 1.0}
TAU = math.tau
ROBE = mix(hex2rgb("#B9770E"), (0.62, 0.58, 0.50), 0.18)
HAIR = (0.07, 0.05, 0.04)
GOLD = (0.95, 0.76, 0.25)
LIGHT = (0.55, -0.83)
RIM = (1.0, 0.93, 0.72)

EXPR = {  # brow_tilt, brow_raise, eye_open, mouth_curve, mouth_open
    "neutral": (0.0, 0.0, 1.0, 0.0, 0.0), "angry": (2.8, -0.9, 0.8, -0.8, 0.0),
    "determined": (1.6, -0.5, 0.78, -0.3, 0.0), "sad": (-2.8, 0.9, 0.62, -1.2, 0.0),
    "shout": (3.0, -0.6, 1.15, -0.4, 1.6), "smile": (-0.4, 0.5, 0.6, 1.4, 0.0),
    "fear": (-2.0, 2.0, 1.4, -0.5, 0.8)}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=1.6, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb, a)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _limb(ctx, p, q, w, col):
    _seg(ctx, p, q, w, col)
    dx, dy = q[0] - p[0], q[1] - p[1]
    L = math.hypot(dx, dy) or 1.0
    n = (-dy / L, dx / L)
    if n[0] * LIGHT[0] + n[1] * LIGHT[1] < 0:
        n = (-n[0], -n[1])
    o = w * 0.28
    _seg(ctx, (p[0] - n[0] * o, p[1] - n[1] * o), (q[0] - n[0] * o, q[1] - n[1] * o), w * 0.35, shade(col, 0.72), False)
    _seg(ctx, (p[0] + n[0] * o, p[1] + n[1] * o), (q[0] + n[0] * o, q[1] + n[1] * o), w * 0.2, mix(col, RIM, 0.3), False)


# ---------------------------------------------------------------- mặt
def _mouth(ctx, shape, curve, extra, x, y, skin):
    if extra > 1.0 and shape == "X":
        shape = "A"
    w, h = {"X": (6.0, 0), "A": (6.0, 5.2), "E": (7.0, 2.8), "I": (7.6, 1.5),
            "O": (4.2, 4.6), "U": (3.0, 3.0), "F": (6.0, 1.6)}.get(shape, (6.0, 0))
    h += extra * (1.6 if h > 0 else 0)
    lip = shade(mix(skin, (0.75, 0.3, 0.28), 0.45), 0.9)
    cy = -curve * 1.2
    if h <= 0.01:
        ctx.move_to(x - w / 2, y + cy); ctx.curve_to(x - w / 6, y + 0.6, x + w / 6, y + 0.6, x + w / 2, y + cy)
        ctx.set_line_width(1.4); _c(ctx, OUTLINE); ctx.stroke()
        _ell(ctx, x, y + 1.8, w * 0.28, 0.7, lip, outline=False)   # môi dưới
        return
    if shape in ("O", "U"):   # chu môi: viền môi dày tròn
        _ell(ctx, x + 0.4, y + 0.6, w / 2 + 1.3, h / 2 + 1.2, lip, lw=1.0)
        _ell(ctx, x + 0.4, y + 0.6, w / 2, h / 2, (0.28, 0.06, 0.05), outline=False)
        return
    ctx.move_to(x - w / 2, y + cy)
    ctx.curve_to(x - w / 3, y - h * 0.45, x + w / 3, y - h * 0.45, x + w / 2, y + cy)
    ctx.curve_to(x + w / 3, y + h * 0.8, x - w / 3, y + h * 0.8, x - w / 2, y + cy)
    ctx.close_path(); _c(ctx, (0.28, 0.06, 0.05)); ctx.fill_preserve()
    ctx.set_line_width(1.3); _c(ctx, lip); ctx.stroke_preserve()
    ctx.set_line_width(0.6); _c(ctx, OUTLINE); ctx.stroke()
    th = min(1.6, h * 0.4)
    _poly(ctx, [(x - w * 0.34, y - h * 0.3), (x + w * 0.34, y - h * 0.3), (x + w * 0.3, y - h * 0.3 + th),
                (x - w * 0.3, y - h * 0.3 + th)], (0.96, 0.94, 0.87), outline=False)
    if shape == "A":
        _ell(ctx, x, y + h * 0.42, w * 0.26, h * 0.16, (0.80, 0.36, 0.36), outline=False)
    if shape == "F":
        _seg(ctx, (x - w / 2 + 0.5, y + h * 0.35), (x + w / 2 - 0.5, y + h * 0.35), 1.8, lip, False)
    _seg(ctx, (x - w * 0.25, y + h * 0.8 + 1.0), (x + w * 0.25, y + h * 0.8 + 1.0), 0.8, shade(skin, 0.7), False)


def _head(ctx, expr="neutral", mouth="X", blink=False, skin=(0.78, 0.56, 0.35)):
    bt, br, eo, mc, mo = EXPR.get(expr, EXPR["neutral"])
    _ell(ctx, -2, -1, 9.8, 10.5, HAIR)
    _ell(ctx, -4, -10.5, 5.0, 3.8, HAIR)
    ctx.save(); ctx.translate(1, 0.6); ctx.scale(9, 10.6); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.move_to(9.6, 1.0); ctx.line_to(11.8, 4.0); ctx.line_to(9.4, 5.0); ctx.close_path()
    _c(ctx, skin); ctx.fill_preserve(); ctx.set_line_width(1.6); _c(ctx, OUTLINE); ctx.stroke()
    ctx.save()
    ctx.arc(1, 0.6, 9, 0, TAU); ctx.clip()
    _ell(ctx, -6.5, 3, 7.5, 13, shade(skin, 0.72), outline=False)
    _ell(ctx, 1, 10.5, 9, 3.2, shade(skin, 0.8), outline=False)            # bóng cằm
    _ell(ctx, 5.5, -3.5, 3.2, 2.2, mix(skin, RIM, 0.35), outline=False)
    _ell(ctx, 6.0, 3.6, 2.2, 1.4, mix(skin, (0.85, 0.35, 0.3), 0.22), outline=False)
    ctx.restore()
    ctx.move_to(9.7, 1.2); ctx.line_to(11.5, 4.0); ctx.set_line_width(0.8); _c(ctx, mix(skin, (1, 1, 1), 0.3)); ctx.stroke()
    _ell(ctx, -6.2, 1.5, 2.2, 3.2, shade(skin, 0.85), lw=1.2)
    for ex, rx, inner in ((2.6, 2.4, 1), (8.2, 1.5, -1)):
        ey = -0.6
        oh = 0.15 if blink else 1.5 * eo
        _ell(ctx, ex, ey, rx, max(0.25, oh), (0.97, 0.95, 0.9), lw=0.9)
        if not blink:
            _circle(ctx, ex + rx * 0.35, ey + 0.1, min(1.15, oh), (0.12, 0.07, 0.04), outline=False)
            _circle(ctx, ex + rx * 0.5, ey - 0.3, 0.32, (1, 1, 1), outline=False)
        ctx.move_to(ex - rx, ey); ctx.curve_to(ex - rx * 0.4, ey - oh * 1.25, ex + rx * 0.4, ey - oh * 1.25, ex + rx, ey)
        ctx.set_line_width(1.4); _c(ctx, OUTLINE); ctx.stroke()
        if expr == "smile":   # mí dưới cong lên khi cười
            ctx.move_to(ex - rx, ey + 0.6); ctx.curve_to(ex, ey - 0.4, ex, ey - 0.4, ex + rx, ey + 0.6)
            ctx.set_line_width(1.0); _c(ctx, OUTLINE); ctx.stroke()
        ctx.move_to(ex - rx * 0.7, ey + 1.9); ctx.curve_to(ex, ey + 2.6, ex + rx * 0.4, ey + 2.4, ex + rx * 0.8, ey + 1.8)
        ctx.set_line_width(0.6); _c(ctx, shade(skin, 0.7)); ctx.stroke()
        by = ey - 3.3 - br
        xi, xo = (ex + rx, ex - rx - 0.6) if inner == 1 else (ex - rx, ex + rx + 0.4)
        ctx.move_to(xo, by - bt * 0.35); ctx.line_to(xi, by + bt * 0.55)
        ctx.set_line_cap(1); ctx.set_line_width(2.0 if inner == 1 else 1.6); _c(ctx, HAIR); ctx.stroke()
    if expr in ("sad", "fear"):
        _seg(ctx, (4.4, -5.0), (5.8, -5.9), 0.6, shade(skin, 0.6), False)
        _seg(ctx, (4.6, -6.2), (5.8, -6.8), 0.5, shade(skin, 0.65), False)
    if expr in ("angry", "shout", "determined"):
        _seg(ctx, (5.3, -3.6), (5.3, -2.0), 0.7, shade(skin, 0.6), False)
    if expr == "smile":
        ctx.move_to(3.0, 4.2); ctx.curve_to(2.6, 6.0, 3.2, 7.2, 4.0, 7.8)
        ctx.set_line_width(0.7); _c(ctx, shade(skin, 0.62)); ctx.stroke()
    _mouth(ctx, mouth, mc, mo, 6.4, 7.0, skin)
    ctx.move_to(3.2, 6.2); ctx.curve_to(5.0, 4.6, 7.8, 4.6, 9.6, 5.6)
    ctx.curve_to(8.2, 5.4, 5.5, 5.3, 3.2, 6.2); _c(ctx, HAIR); ctx.fill()
    _seg(ctx, (3.4, 6.0), (2.6, 8.8), 0.9, HAIR, False)
    jaw = min(2.5, mo * 1.2) + (1.2 if mouth == "A" else 0)
    _poly(ctx, [(5.0, 10.6 + jaw), (8.0, 10.4 + jaw), (6.2, 15.0 + jaw)], HAIR, outline=False)
    # khăn đen + kim quan ôm búi tóc
    ctx.move_to(-10.2, -1.5); ctx.curve_to(-10, -11.5, 8, -13, 9.8, -4.2)
    ctx.curve_to(6, -6.5, -2, -6.2, -10.2, -1.5); ctx.close_path()
    _c(ctx, (0.10, 0.09, 0.09)); ctx.fill_preserve(); ctx.set_line_width(1.4); _c(ctx, OUTLINE); ctx.stroke()
    ctx.move_to(-9.6, -3.2); ctx.curve_to(-2, -7.2, 5, -7.4, 9.6, -5.0)
    ctx.set_line_width(1.2); _c(ctx, shade(GOLD, 0.8)); ctx.stroke()
    ctx.move_to(-8.2, -9.0); ctx.curve_to(-8.0, -16.5, 0.5, -17.5, 1.2, -9.6); ctx.close_path()
    _c(ctx, shade(GOLD, 0.88)); ctx.fill_preserve(); ctx.set_line_width(1.2); _c(ctx, OUTLINE); ctx.stroke()
    ctx.move_to(-3.0, -15.6); ctx.curve_to(-0.6, -15.0, 0.6, -12.5, 0.8, -10.0)
    ctx.set_line_width(1.2); _c(ctx, mix(GOLD, (1, 1, 1), 0.4)); ctx.stroke()
    _seg(ctx, (-8.4, -10.0), (1.4, -10.4), 1.4, GOLD)
    _seg(ctx, (-11.0, -12.8), (4.5, -13.4), 1.0, (0.85, 0.82, 0.75))   # trâm cài
    _circle(ctx, -3.6, -17.3, 1.3, (0.8, 0.15, 0.1), lw=0.8)


# ---------------------------------------------------------------- kiếm
def _sword(ctx, hand, ang):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    tip = (hand[0] + d[0] * 44, hand[1] + d[1] * 44)
    base = (hand[0] + d[0] * 5, hand[1] + d[1] * 5)
    _poly(ctx, [(base[0] + n[0] * 1.8, base[1] + n[1] * 1.8), (tip[0] - d[0] * 4 + n[0] * 1.5, tip[1] - d[1] * 4 + n[1] * 1.5),
                tip, (tip[0] - d[0] * 4 - n[0] * 1.5, tip[1] - d[1] * 4 - n[1] * 1.5),
                (base[0] - n[0] * 1.8, base[1] - n[1] * 1.8)], (0.72, 0.74, 0.78), lw=1.1)
    _seg(ctx, base, (tip[0] - d[0] * 5, tip[1] - d[1] * 5), 0.7, (0.95, 0.96, 1.0), False)
    _seg(ctx, (base[0] - n[0] * 5, base[1] - n[1] * 5), (base[0] + n[0] * 5, base[1] + n[1] * 5), 2.4, GOLD)
    _seg(ctx, (hand[0] - d[0] * 7, hand[1] - d[1] * 7), base, 2.6, (0.30, 0.12, 0.08))
    _circle(ctx, hand[0] - d[0] * 8, hand[1] - d[1] * 8, 1.8, GOLD, lw=0.8)


# ---------------------------------------------------------------- áo bào
def _patch(ctx, x, y, w, h):
    _poly(ctx, [(x, y), (x + w, y + 0.6), (x + w - 0.4, y + h), (x + 0.3, y + h - 0.4)], mix(ROBE, (0.6, 0.5, 0.35), 0.35), lw=0.8)
    ctx.set_dash([1.2, 1.0]); ctx.set_line_width(0.5); _c(ctx, shade(ROBE, 0.5))
    ctx.rectangle(x + 0.8, y + 0.8, w - 1.6, h - 1.6); ctx.stroke(); ctx.set_dash([])


def _hem(ctx, x0, x1, y, step=3.0):
    ctx.set_line_width(0.7); _c(ctx, shade(ROBE, 0.55))
    x, i = x0, 0
    while x < x1:
        ctx.move_to(x, y); ctx.line_to(x + 0.6, y + 2.0 + (i % 3) * 0.7); x += step; i += 1
    ctx.stroke()


def _full(ctx, kit, anim, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#c68e5a"))
    sash = hex2rgb(kit.get("mau_ao", "#1565C0"))
    p = pose(anim, ph, "slash")
    dead = anim in ("dead", "die")
    k = min(1.0, ph * 1.3) if anim == "die" else (1.0 if anim == "dead" else 0.0)
    sc = 1.0 - 0.012 * p["bob"]
    ctx.save(); ctx.translate(-6 - 30 * k, 1); ctx.scale((24 + 30 * k) * sc, 4.5)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore(); _c(ctx, (0, 0, 0), 0.32); ctx.fill()
    ctx.save(); ctx.translate(-4 - 30 * k, 1); ctx.scale((12 + 20 * k) * sc, 2.4)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore(); _c(ctx, (0, 0, 0), 0.25); ctx.fill()
    if dead:   # kiếm rơi xuống đất
        _sword(ctx, (30 + 10 * k, -2), 95)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"]); lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 14)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, col):
        kn = _pt(hip, lg[0], 25); f = _pt(kn, lg[0] - lg[1], 24)
        _limb(ctx, hip, kn, 10, col); _limb(ctx, kn, f, 8, (0.16, 0.12, 0.10))
        _poly(ctx, [(f[0] - 4, f[1] - 3), (f[0] + 10, f[1] - 2), (f[0] + 10, f[1] + 2), (f[0] - 4, f[1] + 2)], (0.10, 0.08, 0.07), lw=1)
        return kn

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _limb(ctx, sh, e, 10, col); _limb(ctx, e, h, 9, col)
        cuff = _pt(e, a[0] + a[1], 12)
        _seg(ctx, cuff, h, 9.5, shade(ROBE, 0.75), False)
        _circle(ctx, h[0], h[1], 3.3, skin, lw=1)
        return h, a[0] + a[1]

    arm(p["armF"], shade(ROBE, 0.7))
    _seg(ctx, (hip[0] - 4, hip[1] + 2), (hip[0] - 26, hip[1] + 22), 3.5, (0.22, 0.12, 0.08))
    _seg(ctx, (hip[0] - 23, hip[1] + 19), (hip[0] - 27, hip[1] + 23), 4, GOLD, False)
    kB = leg(p["legB"], shade(ROBE, 0.6))
    kF = leg(p["legF"], shade(ROBE, 0.7))
    sw = (kF[0] - kB[0]) * 0.25
    hy = hip[1] + 32
    body = [(sh[0] - 10 * n[0], sh[1] - 10 * n[1]), (sh[0] + 10 * n[0], sh[1] + 10 * n[1]),
            (hip[0] + 12, hip[1]), (hip[0] + 18 + sw, hy), (hip[0] - 17 + sw * 0.5, hy + 1), (hip[0] - 12, hip[1])]
    _poly(ctx, body, ROBE, lw=2)
    _poly(ctx, [body[0], (sh[0] - 1, sh[1]), (hip[0] - 2, hip[1]), (hip[0] - 3 + sw, hy + 1), body[4], body[5]],
          shade(ROBE, 0.74), outline=False)
    _poly(ctx, [(hip[0] - 14, hy - 5), (hip[0] + 17 + sw, hy - 5), body[3], body[4]], shade(ROBE, 0.82), outline=False)
    for t in (0.35, 0.7):
        x = hip[0] - 14 + 30 * t
        _seg(ctx, (x, hip[1] + 6), (x + sw * 0.6 + 2, hy - 1), 0.8, shade(ROBE, 0.6), False)
    _seg(ctx, (sh[0] + 8 * n[0], sh[1] + 2), (hip[0] + 11, hip[1] - 3), 1.6, mix(ROBE, RIM, 0.45), False)
    _hem(ctx, hip[0] - 16 + sw * 0.5, hip[0] + 17 + sw, hy)
    _patch(ctx, hip[0] - 9, hip[1] + 12, 6, 6)
    _patch(ctx, sh[0] - 6, sh[1] + 8, 5, 5)
    _seg(ctx, (sh[0] - 2, sh[1] - 1), (hip[0] + 8, hip[1] - 8), 3, shade(ROBE, 0.55))
    _seg(ctx, (sh[0] + 5, sh[1] - 1), (sh[0] + 1, sh[1] + 6), 2.2, shade(ROBE, 0.55), False)
    _seg(ctx, (hip[0] - 12, hip[1] - 3), (hip[0] + 12, hip[1] - 3), 4.5, sash)
    _seg(ctx, (hip[0] - 12, hip[1] - 4.3), (hip[0] + 12, hip[1] - 4.3), 1.0, mix(sash, (1, 1, 1), 0.35), False)
    _seg(ctx, (hip[0] + 4, hip[1] - 2), (hip[0] + 6 + sw * 0.3, hip[1] + 14), 2.5, sash)
    _limb(ctx, sh, _pt(sh, 180 + lean, 6), 6, shade(skin, 0.85))
    ctx.save(); ctx.translate(*head); ctx.rotate(math.radians(lean * 0.6))
    if dead:
        _head(ctx, "sad", "X", True, skin)
    else:
        _head(ctx, expr, mouth, (ph * 3.1) % 1 > 0.94 and anim == "idle", skin)
    ctx.restore()
    if dead:
        arm((60 + 40 * k, 20), ROBE)
    else:
        hS, aS = arm(p["armB"], ROBE)
        _sword(ctx, hS, aS)
        if anim == "attack" and 0.35 < ph < 0.6:
            ctx.arc(hS[0], hS[1], 46, -1.9, 0.6); ctx.set_line_width(2); _c(ctx, (1, 1, 0.9), 0.35); ctx.stroke()
    ctx.restore()


def _bust(ctx, kit, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#c68e5a"))
    sash = hex2rgb(kit.get("mau_ao", "#1565C0"))
    br = 1.2 * math.sin(TAU * ph)
    sag = {"sad": 6, "fear": 3, "angry": -3, "shout": -4, "determined": -2}.get(expr, 0)
    sy = -26 + br * 0.5 + sag * 0.5
    # thân: vai tròn, tay áo rộng rủ xuống
    ctx.move_to(-74, 90); ctx.line_to(-70, 30); ctx.curve_to(-68, sy + 10, -50, sy - 2, -30, sy - 4)
    ctx.line_to(30, sy - 6); ctx.curve_to(54, sy - 2, 70, sy + 12, 72, 30); ctx.line_to(74, 90); ctx.close_path()
    _c(ctx, ROBE); ctx.fill_preserve(); ctx.set_line_width(2.5); _c(ctx, OUTLINE); ctx.stroke()
    _poly(ctx, [(-70, 30), (-56, sy + 4), (-30, sy - 4), (-6, sy - 4), (-14, 90), (-74, 90)], shade(ROBE, 0.74), outline=False)
    ctx.move_to(32, sy - 4); ctx.curve_to(54, sy + 2, 66, 30, 68, 88)
    ctx.set_line_width(3.5); _c(ctx, mix(ROBE, RIM, 0.45)); ctx.stroke()
    for x0, x1 in ((-58, -62), (58, 62)):   # đường nách tay áo
        ctx.move_to(x0, sy + 20); ctx.curve_to(x0 + (x1 - x0) * 2, 40, x1, 60, x1, 90)
        ctx.set_line_width(1.6); _c(ctx, shade(ROBE, 0.55)); ctx.stroke()
    for x in (-40, 22, 44):
        _seg(ctx, (x, 30), (x + 4, 86), 1.5, shade(ROBE, 0.62), False)
    _patch(ctx, -48, 30, 16, 14)
    _patch(ctx, 34, 4, 12, 11)
    _poly(ctx, [(-14, sy - 4), (-4, sy - 4), (34, 52), (22, 58)], shade(ROBE, 0.55), lw=1.5)
    _poly(ctx, [(4, sy - 6), (16, sy - 6), (2, 20), (-6, 14)], shade(ROBE, 0.6), lw=1.5)
    _poly(ctx, [(-10, sy - 4), (8, sy - 6), (0, 12)], (0.92, 0.88, 0.78), lw=1.2)
    _poly(ctx, [(-72, 58), (70, 56), (71, 70), (-73, 72)], sash, lw=2)
    _seg(ctx, (-72, 60), (70, 58), 2, mix(sash, (1, 1, 1), 0.35), False)
    _seg(ctx, (-46, 64), (-66, 34), 6, (0.30, 0.12, 0.08))
    _seg(ctx, (-52, 70), (-38, 58), 4, GOLD)
    _circle(ctx, -67, 32, 4, GOLD, lw=1.2)
    # cổ + bóng đầu đổ xuống cổ áo
    _poly(ctx, [(-10, sy - 2), (12, sy - 2), (14, sy - 22), (-8, sy - 22)], shade(skin, 0.8), lw=2)
    _poly(ctx, [(-10, sy - 2), (0, sy - 2), (-1, sy - 22), (-8, sy - 22)], shade(skin, 0.65), outline=False)
    _poly(ctx, [(-8, sy - 22), (14, sy - 22), (12, sy - 12), (-8, sy - 8)], shade(skin, 0.58), outline=False)
    _ell(ctx, -6, sy + 2, 26, 6, (0, 0, 0), outline=False, a=0.22)
    tilt = {"sad": 8, "fear": -4, "angry": 4, "shout": -6, "determined": 3}.get(expr, 0)
    nod = 1.5 * math.sin(TAU * ph * 2) if mouth != "X" else 0
    ctx.save(); ctx.translate(2, sy - 46 + sag * 0.3); ctx.rotate(math.radians(tilt + nod)); ctx.scale(2.7, 2.7)
    _head(ctx, expr, mouth, (ph * 2.3) % 1 > 0.95, skin)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 = 1,8 m. anim: idle|walk|run|attack|die|dead.
       view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao ~60. expr: neutral|angry|determined|sad|shout|smile|fear.
       mouth: X (m,b,p) | A (a,ă,â) | E (e,ê) | I (i,y) | O (o,ô,ơ) | U (u,ư) | F (ph,v)."""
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
