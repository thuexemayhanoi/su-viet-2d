# -*- coding: utf-8 -*-
"""NV056 - Lưu Hoằng Tháo (Giao vương Nam Hán, chủ tướng thủy quân, 937-938).
Trẻ, kiêu căng, mũ trụ sắt chóp nhọn, giáp vảy lục sẫm, áo choàng lục ngọc, kiếm thẳng.
Ánh sáng chính từ trên-trái; mặt phải tối dần, bóng đổ dưới chân lệch phải."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV056", "ten": "Lưu Hoằng Tháo", "height": 1.0}

TAU = math.tau
ACCENT = hex2rgb("#117A65")
HAIR = (0.07, 0.05, 0.04)
WHITE = (1, 1, 1)
IRON = (0.70, 0.72, 0.76)

# (mày trong, mày ngoài, độ mở mắt, cong miệng, liếc dọc)
EXPR = {
    "neutral":    (0.0, -0.6, 0.70, 0.25, 0.0),
    "angry":      (3.6, -1.6, 0.85, -1.2, 0.0),
    "determined": (1.6, 0.4, 0.60, -0.5, 0.0),
    "sad":        (-3.2, 1.8, 0.55, -1.6, 0.5),
    "shout":      (3.4, -1.4, 1.15, -0.5, 0.0),
    "smile":      (-0.4, -1.4, 0.45, 1.6, 0.0),
    "fear":       (-3.4, 0.4, 1.45, -0.8, -0.4),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _gfill(ctx, rgb, x0, y0, x1, y1, lw=2.0, outline=True):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    g.add_color_stop_rgb(0, *mix(rgb, WHITE, 0.25)); g.add_color_stop_rgb(0.45, *rgb)
    g.add_color_stop_rgb(1, *shade(rgb, 0.55))
    ctx.set_source(g)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _ell(ctx, x, y, rx, ry, rgb=None, outline=True, lw=1.0, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    if rgb is None:
        return
    _c(ctx, rgb, a)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


# ------------------------------------------------------------------ miệng
def _mouth(ctx, mouth, expr, curve):
    mx, my = 5.4, 6.2
    lip = (0.66, 0.30, 0.27); dark = (0.25, 0.04, 0.05); teeth = (0.97, 0.95, 0.9); tongue = (0.85, 0.38, 0.38)
    if expr == "shout" and mouth in ("X", "E", "I", "F"):
        mouth = "A"
    if mouth == "X" and expr == "fear":
        mouth = "O"
    sizes = {"A": (3.0, 4.0), "E": (4.0, 1.9), "I": (3.8, 1.1), "O": (2.4, 2.9), "U": (1.3, 1.4)}
    if expr == "shout":
        sizes["A"] = (3.6, 4.6)
    if mouth in sizes:
        rx, ry = sizes[mouth]
        x = mx + (1.3 if mouth == "U" else 0.3 if mouth == "O" else 0); y = my + ry * 0.35
        if mouth in ("O", "U"):          # môi tròn chu ra
            _ell(ctx, x, y, rx + 1.3, ry + 1.2, lip, True, 0.9)
        _ell(ctx, x, y, rx, ry, dark, True, 1.0)
        ctx.save(); _ell(ctx, x, y, rx, ry); ctx.clip()
        if mouth in ("A", "E", "I"):     # răng trên
            ctx.rectangle(x - rx, y - ry, 2 * rx, ry * (0.55 if mouth == "A" else 0.85)); _c(ctx, teeth); ctx.fill()
        if mouth == "I":                 # răng dưới, khe hẹp
            ctx.rectangle(x - rx, y + ry * 0.25, 2 * rx, ry); _c(ctx, teeth); ctx.fill()
        if mouth in ("A", "O"):
            _ell(ctx, x, y + ry * 0.8, rx * 0.65, ry * 0.45, tongue, False)
        ctx.restore()
        if mouth in ("A", "E", "I"):
            ctx.move_to(x - rx * 0.8, y + ry + 0.6); ctx.curve_to(x - 0.5, y + ry + 1.8, x + 0.5, y + ry + 1.8,
                                                                  x + rx * 0.8, y + ry + 0.6)
            ctx.set_line_width(1.2); _c(ctx, lip); ctx.stroke()
        if mouth == "U":                 # nếp nhăn chu môi
            _seg(ctx, (x - 3.2, y - 0.6), (x - 2.6, y + 1.2), 0.5, OUTLINE, outline=False)
    elif mouth == "F":                   # răng trên cắn môi dưới
        ctx.rectangle(mx - 2.6, my - 0.6, 5.2, 1.8); _c(ctx, teeth); ctx.fill_preserve()
        ctx.set_line_width(0.7); _c(ctx, OUTLINE); ctx.stroke()
        ctx.move_to(mx - 3.0, my + 1.6); ctx.curve_to(mx - 1, my + 2.8, mx + 1, my + 2.8, mx + 3.0, my + 1.6)
        ctx.set_line_width(2.0); _c(ctx, lip); ctx.stroke()
    elif expr == "angry":                # nghiến răng
        _path(ctx, [(mx - 3.2, my - 0.2), (mx + 3.2, my - 0.4), (mx + 2.8, my + 1.8), (mx - 2.8, my + 1.9)])
        _c(ctx, teeth); ctx.fill_preserve(); ctx.set_line_width(0.9); _c(ctx, OUTLINE); ctx.stroke()
        _seg(ctx, (mx - 2.9, my + 0.8), (mx + 2.9, my + 0.7), 0.5, OUTLINE, outline=False)
        for xx in (-1.2, 0.8):
            _seg(ctx, (mx + xx, my), (mx + xx, my + 1.7), 0.4, OUTLINE, outline=False)
    else:
        c = curve
        ctx.move_to(mx - 3.0, my + 0.6 - 1.1 * c)
        ctx.curve_to(mx - 1, my + 0.6 + 1.2 * c, mx + 1, my + 0.6 + 1.2 * c, mx + 3.0, my + 0.6 - 1.1 * c)
        ctx.set_line_width(1.3); _c(ctx, OUTLINE); ctx.stroke()
        ctx.move_to(mx - 1.4, my + 2.3 - 0.2 * c); ctx.line_to(mx + 1.4, my + 2.3 - 0.2 * c)
        ctx.set_line_width(0.9); _c(ctx, lip, 0.8); ctx.stroke()
        if expr == "smile":
            _seg(ctx, (mx + 3.0, my - 1.2), (mx + 3.6, my - 0.2), 0.6, OUTLINE, outline=False)


# ------------------------------------------------------------------ đầu
def _head(ctx, hx, hy, s, kit, expr, mouth, tilt=-5.0):
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    metal = hex2rgb(kit.get("mau_giap", "#2E7D32"))
    trim = hex2rgb(kit.get("mau_vien", "#C8E6C9"))
    bi, bo, eo, curve, edy = EXPR.get(expr, EXPR["neutral"])
    ctx.save(); ctx.translate(hx, hy); ctx.scale(s, s); ctx.rotate(math.radians(tilt))
    _path(ctx, [(-4, 6), (4, 6), (4.5, 14), (-4.5, 14)]); _gfill(ctx, shade(skin, 0.85), -5, 6, 5, 14, 1.2)
    _ell(ctx, 1.5, 9.5, 5, 2.6, (0.2, 0.1, 0.05), False, a=0.45)
    _path(ctx, [(-10.5, -2), (-4, -6), (-3, 6), (-9, 7)]); _c(ctx, HAIR); ctx.fill()
    face = lambda: (ctx.move_to(-8, -6), ctx.curve_to(-4, -12, 8, -12, 9.5, -3), ctx.line_to(11.2, 2.5),
                    ctx.line_to(9.4, 3.6), ctx.curve_to(9.8, 7.5, 8, 10.5, 4.5, 10.6),
                    ctx.curve_to(0, 10.8, -6, 8, -8, 3), ctx.close_path())
    face(); _gfill(ctx, skin, -8, -9, 10, 10, 1.4)
    ctx.save(); face(); ctx.clip()      # mảng tối phía sau má + bóng vành mũ
    _ell(ctx, -6, 4, 4.5, 8, shade(skin, 0.6), False, a=0.55)
    _ell(ctx, 6.5, 8.0, 4.0, 2.6, shade(skin, 0.7), False, a=0.5)
    ctx.rectangle(-9, -6, 22, 3.2); _c(ctx, (0.15, 0.08, 0.05), 0.35); ctx.fill()
    ctx.restore()
    _ell(ctx, 2.5, 3.2, 2.2, 1.3, (0.85, 0.45, 0.40), False, a=0.35 if expr != "fear" else 0.1)
    _ell(ctx, -4.2, 1.2, 1.8, 2.6, shade(skin, 0.8), True, 0.9)
    _path(ctx, [(-7.5, -5), (-2.5, -6), (-2.2, 0.5), (-4.5, -1)]); _c(ctx, HAIR); ctx.fill()
    for i, ex in enumerate((1.2, 6.8)):
        ey = -0.6; rw = 1.8 if i == 0 else 2.0; rh = 1.35 * eo
        _ell(ctx, ex, ey, rw, rh, (0.97, 0.96, 0.92), False)
        pr = 0.75 if expr == "fear" else 1.0
        _ell(ctx, ex + 0.5, ey + edy * rh, pr, min(pr * 1.05, rh), (0.12, 0.08, 0.05), False)
        _circle(ctx, ex + 0.2, ey - 0.4 + edy * rh, 0.35, WHITE, outline=False)
        ctx.move_to(ex - rw - 0.3, ey + 0.1)
        ctx.curve_to(ex - rw * 0.5, ey - rh - 0.4, ex + rw * 0.6, ey - rh - 0.4, ex + rw + 0.4, ey - 0.2)
        ctx.set_line_width(1.2); _c(ctx, OUTLINE); ctx.stroke()
        if expr in ("fear", "shout", "smile", "sad"):
            ctx.move_to(ex - rw, ey + rh * 0.6); ctx.curve_to(ex, ey + rh + 0.4, ex + rw * 0.6, ey + rh + 0.3, ex + rw, ey + rh * 0.4)
            ctx.set_line_width(0.7 if expr != "smile" else 1.0); _c(ctx, OUTLINE, 0.75); ctx.stroke()
        inner = ex + (rw if i == 0 else -rw)
        outer = ex + (-rw - 0.6 if i == 0 else rw + 0.8)
        _seg(ctx, (outer, -4.0 - bo * 0.9), (inner, -3.8 + bi * 0.75), 1.9, HAIR, outline=False)
    if bi > 1.4:
        _seg(ctx, (3.9, -5.0), (4.2, -2.4), 0.7, shade(skin, 0.5), outline=False)
    if bi < -1.0:
        for yy in (-6.6, -5.6):
            _seg(ctx, (2.3, yy), (5.7, yy + 0.2), 0.5, shade(skin, 0.55), outline=False)
    _path(ctx, [(8.6, -1.2), (11.4, 3.2), (8.8, 4.0)]); _gfill(ctx, skin, 8, -1, 11, 4, 0.9)
    _seg(ctx, (9.0, 4.0), (10.6, 3.6), 0.6, shade(skin, 0.5), outline=False)
    if mouth in ("X", "F") and expr not in ("shout", "fear", "angry"):   # ria mép mảnh
        droop = 0.8 if expr == "sad" else 0.0
        ctx.move_to(3.6, 4.9 + droop); ctx.curve_to(5.0, 4.2, 7.4, 4.2, 8.8, 4.8 + droop)
        ctx.set_line_width(0.8); _c(ctx, HAIR, 0.85); ctx.stroke()
    _mouth(ctx, mouth, expr, curve)
    if expr == "fear":
        _ell(ctx, -1.5, -6.2, 0.8, 1.2, (0.75, 0.88, 1.0), True, 0.4)
    # mũ trụ chóp nhọn
    ctx.move_to(-11, -3); ctx.curve_to(-11, -15, 11, -15, 11, -3); ctx.close_path()
    _gfill(ctx, metal, -10, -14, 10, -2, 1.4)
    for dx in (-5, 0, 5):
        _seg(ctx, (dx * 0.9, -12.5), (dx * 1.6, -3.5), 0.6, shade(metal, 0.65), outline=False)
    _path(ctx, [(-12, -4.5), (11.5, -4.5), (11.5, -2), (-12, -2)]); _gfill(ctx, trim, -12, -5, 11, -2, 0.9)
    _path(ctx, [(-11.5, -2.5), (-13.5, 7), (-6.5, 7.5), (-6, -2.5)]); _gfill(ctx, shade(metal, 0.85), -13, -2, -6, 8, 1.1)
    for yy in (1.0, 4.0):
        _seg(ctx, (-12.8, yy), (-6.3, yy), 0.5, shade(metal, 0.55), outline=False)
    _path(ctx, [(-2, -12.6), (2, -12.6), (0.4, -25)]); _gfill(ctx, IRON, -2, -25, 2, -12, 1.0)
    _circle(ctx, 0, -13, 1.8, trim, lw=0.8)
    for k, a in enumerate((-40, -25, -10)):
        p = _pt((0.2, -20), 180 + a, 7 + k)
        _seg(ctx, (0.2, -20), (p[0] - 3, p[1] + 6), 1.3, ACCENT if k != 1 else shade(ACCENT, 0.7), outline=False)
    ctx.move_to(-7, -9); ctx.curve_to(-5, -12, -1, -13, 1, -13)
    ctx.set_line_width(1.0); _c(ctx, WHITE, 0.6); ctx.stroke()
    ctx.restore()


# ------------------------------------------------------------------ kiếm
def _sword(ctx, hand, ang, trim):
    a = math.radians(ang); d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    tip = (hand[0] + d[0] * 46, hand[1] + d[1] * 46)
    pom = (hand[0] - d[0] * 7, hand[1] - d[1] * 7)
    _seg(ctx, pom, hand, 3, (0.25, 0.12, 0.08))
    _circle(ctx, pom[0], pom[1], 1.8, trim, lw=0.8)
    b0 = (hand[0] + d[0] * 3, hand[1] + d[1] * 3)
    _poly(ctx, [(b0[0] + n[0] * 2.1, b0[1] + n[1] * 2.1), (tip[0] - d[0] * 4 + n[0] * 1.8, tip[1] - d[1] * 4 + n[1] * 1.8),
                tip, (tip[0] - d[0] * 4 - n[0] * 1.8, tip[1] - d[1] * 4 - n[1] * 1.8),
                (b0[0] - n[0] * 2.1, b0[1] - n[1] * 2.1)], IRON, lw=1.2)
    _seg(ctx, b0, (tip[0] - d[0] * 5, tip[1] - d[1] * 5), 0.7, WHITE, outline=False)
    _seg(ctx, (b0[0] + n[0] * 5, b0[1] + n[1] * 5), (b0[0] - n[0] * 5, b0[1] - n[1] * 5), 2.5, trim)


# ------------------------------------------------------------------ toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    p = pose(anim, ph, "slash")
    cloth = hex2rgb(kit.get("mau_ao", "#1B5E20"))
    armor = hex2rgb(kit.get("mau_giap", "#2E7D32"))
    trim = hex2rgb(kit.get("mau_vien", "#C8E6C9"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    s = math.sin(TAU * ph)
    swordA, offA = p["armB"], p["armF"]
    tilt = -6.0
    if anim == "idle":
        swordA = (14 + 3 * s, 14); offA = (-28, 120); p["lean"] = -3 + 1.2 * s; p["bob"] = 1.0 * s
        tilt = -8 + 2 * s
    elif anim in ("walk", "run"):
        sw = (18 if anim == "walk" else 32) * s
        swordA = (12 - sw, 12 if anim == "walk" else 40)
        offA = (25 + sw, 30 if anim == "walk" else 65)
        tilt = -5 + 2 * s if anim == "walk" else 2
    elif anim == "attack":
        tilt = -2
    if anim in ("die", "dead"):
        tilt = 10
    k = 1.0 if anim == "dead" else (min(1.0, ph * 1.3) if anim == "die" else 0.0)
    # bóng đổ: khi ngã, bóng trải dọc theo thân nằm phía sau (x âm)
    _ell(ctx, 8 - 45 * k, 1, 22 + 30 * k, 4.5 + 1.5 * k, (0.15, 0.1, 0.05), False, a=0.32)
    _ell(ctx, 6 - 45 * k, 1, 11 + 20 * k, 2.4, (0.1, 0.06, 0.03), False, a=0.25)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 13)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, col):
        kn = _pt(hip, lg[0], 25); f = _pt(kn, lg[0] - lg[1], 24)
        _seg(ctx, hip, kn, 10, col); _seg(ctx, kn, f, 8.5, shade(col, 0.95))
        _poly(ctx, [(f[0] - 4, f[1] - 9), (f[0] + 3, f[1] - 9), (f[0] + 4, f[1] - 3), (f[0] + 11, f[1] - 1),
                    (f[0] + 11, f[1] + 2), (f[0] - 4, f[1] + 2)], (0.16, 0.10, 0.07), lw=1.1)

    def arm(a, col, near):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 8, col); _seg(ctx, e, h, 6.5, shade(col, 0.92))
        _seg(ctx, mix(e, h, 0.55), mix(e, h, 0.95), 7.5, shade(armor, 0.9))
        if near:
            _seg(ctx, (sh[0] - 2, sh[1] + 1), (e[0] - 2, e[1]), 1.2, mix(col, WHITE, 0.35), outline=False)
        _circle(ctx, h[0], h[1], 3.4, skin if near else shade(skin, 0.8), lw=1)
        return h, a[0] + a[1]

    fl = (6 if anim in ("walk", "run") else 2) * s - (8 if anim == "run" else 0)
    _path(ctx, [(sh[0] - 6, sh[1] - 2), (sh[0] + 5, sh[1]), (hip[0] - 8, hip[1] + 40),
                (hip[0] - 30 + fl, hip[1] + 36), (hip[0] - 24 + fl * 0.5, hip[1] + 10)])
    _gfill(ctx, shade(ACCENT, 0.8), sh[0] - 30, sh[1], sh[0] + 5, hip[1] + 40, 1.6)
    arm(offA, shade(cloth, 0.72), False)
    leg(p["legB"], shade(cloth, 0.5))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 10 * n[0], sh[1] + 10 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])]
    _path(ctx, torso); _gfill(ctx, armor, sh[0] - 10, sh[1], hip[0] + 12, hip[1], 2)
    for i in range(1, 6):
        t = i / 6
        _seg(ctx, mix(torso[3], torso[0], t), mix(torso[2], torso[1], t), 0.8, shade(armor, 0.6), outline=False)
    _seg(ctx, mix(torso[2], torso[1], 0.1), mix(torso[2], torso[1], 0.9), 2.5, shade(armor, 0.5), outline=False)
    _seg(ctx, mix(torso[3], torso[0], 0.08), mix(torso[3], torso[0], 0.7), 1.4, mix(armor, WHITE, 0.4), outline=False)
    mid = mix(sh, hip, 0.32)
    _circle(ctx, mid[0] + 3 * n[0], mid[1] + 3 * n[1], 5, mix(IRON, trim, 0.3), lw=1.2)
    _circle(ctx, mid[0] + 2, mid[1] - 2, 1.4, WHITE, outline=False)
    _seg(ctx, (sh[0] - 7 * n[0], sh[1] - 7 * n[1]), (sh[0] + 8 * n[0], sh[1] + 8 * n[1]), 3, trim)
    _seg(ctx, (hip[0] - 12, hip[1] - 3), (hip[0] + 12, hip[1] - 3), 3.5, trim)
    _circle(ctx, hip[0] + 3, hip[1] - 3, 2.2, (0.85, 0.7, 0.3), lw=0.8)
    _path(ctx, [(hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), (hip[0] + 16, hip[1] + 18), (hip[0] - 16, hip[1] + 18)])
    _gfill(ctx, shade(cloth, 0.95), hip[0] - 16, hip[1], hip[0] + 16, hip[1] + 18, 1.5)
    for xx in (-8, 0, 8):
        _seg(ctx, (hip[0] + xx * 0.8, hip[1] + 1), (hip[0] + xx * 1.1, hip[1] + 17), 0.7, shade(cloth, 0.6), outline=False)
    leg(p["legF"], shade(cloth, 0.7))
    _head(ctx, head[0], head[1] - 1, 1.05, kit, expr, mouth, tilt)
    hS, aS = arm(swordA, cloth, True)
    _sword(ctx, hS, aS, trim)
    ctx.arc(sh[0], sh[1] + 1, 7, math.pi * 0.95, math.pi * 2.05); ctx.close_path()
    _gfill(ctx, armor, sh[0] - 7, sh[1] - 6, sh[0] + 7, sh[1] + 2, 1.3)
    if anim == "attack" and 0.35 < ph < 0.62:
        ctx.arc(sh[0], sh[1], 60, -1.3, 0.6); ctx.set_line_width(4); _c(ctx, WHITE, 0.45); ctx.stroke()
    ctx.restore()


# ------------------------------------------------------------------ cận cảnh
def _bust(ctx, kit, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#1B5E20"))
    armor = hex2rgb(kit.get("mau_giap", "#2E7D32"))
    trim = hex2rgb(kit.get("mau_vien", "#C8E6C9"))
    br = 1.2 * math.sin(TAU * ph)
    sway = {"shout": 3.0, "angry": 1.5, "fear": -2.5, "sad": -1.0}.get(expr, 0.0)
    shrug = {"fear": -3.0, "sad": 2.5}.get(expr, 0.0)
    ctx.save(); ctx.translate(sway, -br * 0.5)
    _path(ctx, [(-50, 45), (-44, -14), (-22, -26), (-6, -20), (-30, 45)])
    _gfill(ctx, shade(ACCENT, 0.8), -50, -26, -6, 45, 2)
    body = [(-40, 45), (-37, -10), (-20, -22), (26, -22), (42, -8), (46, 45)]
    _path(ctx, body); _gfill(ctx, armor, -40, -22, 46, 45, 2.2)
    ctx.save(); _path(ctx, body); ctx.clip()
    for r in range(7):
        y = -12 + r * 8
        for c in range(9):
            x = -38 + c * 10 + (5 if r % 2 else 0)
            ctx.arc(x, y, 5, 0.15 * math.pi, 0.85 * math.pi)
            ctx.set_line_width(0.8); _c(ctx, shade(armor, 0.55)); ctx.stroke()
    _ell(ctx, 8, -18, 24, 9, (0.1, 0.05, 0.02), False, a=0.4)
    _path(ctx, [(34, -20), (48, -20), (52, 46), (38, 46)]); _c(ctx, (0.05, 0.08, 0.05), 0.3); ctx.fill()
    ctx.restore()
    _path(ctx, [(-8, -22), (14, -22), (4, -4)]); _gfill(ctx, cloth, -8, -22, 14, -4, 1.5)
    _seg(ctx, (-10, -22), (4, -3), 3, trim); _seg(ctx, (16, -22), (4, -3), 3, trim)
    _circle(ctx, 8, 14, 10, mix(IRON, trim, 0.3), lw=1.8)
    _circle(ctx, 8, 14, 6.5, shade(mix(IRON, trim, 0.3), 0.8), outline=False)
    _circle(ctx, 4.5, 10.5, 2.3, WHITE, outline=False)
    for x0, kk in ((-32, 0.8), (36, 1.0)):
        y0 = -8 + shrug
        _ell(ctx, x0 + 2, y0 + 3, 13, 3, (0.05, 0.08, 0.05), False, a=0.35)
        ctx.arc(x0, y0, 13, math.pi, TAU); ctx.close_path()
        _gfill(ctx, shade(armor, kk), x0 - 13, y0 - 13, x0 + 13, y0, 1.8)
        _seg(ctx, (x0 - 12, y0), (x0 + 12, y0), 2.5, trim)
        _seg(ctx, (x0 - 8, y0 - 7), (x0 - 2, y0 - 11), 1.5, WHITE, outline=False)
    tilt = {"neutral": -7, "smile": -10, "angry": 0, "shout": -5, "sad": 9, "fear": 4, "determined": -2}.get(expr, -6)
    if mouth in ("A", "O") and expr != "sad":
        tilt -= 1.5
    dy = {"angry": 2.0, "sad": 3.0, "fear": -1.5}.get(expr, 0.0)
    _head(ctx, 4, -54 - br * 0.3 + dy, 2.55, kit, expr, mouth, tilt)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 = 1,8 m.
       view="bust": nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị."""
    kit = kit or {}
    ph = ph % 1.0
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in ("X", "A", "E", "I", "O", "U", "F"):
        mouth = "X"
    ctx.save()
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        if anim not in ("idle", "walk", "run", "attack", "die", "dead"):
            anim = "idle"
        if anim == "attack" and expr == "neutral":
            expr = "shout" if 0.3 < ph < 0.62 else "angry"
        if anim in ("die", "dead") and expr == "neutral":
            expr = "fear" if anim == "die" else "sad"
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
