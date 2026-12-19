# -*- coding: utf-8 -*-
"""NV053 – Lưu Cung (Lưu Nghiễm), vua Nam Hán (937–938).
Long bào lục, mũ miện có tua châu, mặt gầy, mắt xếch, ria mảnh, chòm râu nhọn.
Nguồn sáng chính trên cao chếch phía trước (bên phải)."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE
from engine.rig import pose as _rig_pose

META = {"id": "NV053", "ten": "Lưu Cung (Lưu Nghiễm)", "height": 1.0}

TAU = math.tau
ROBE = hex2rgb("#0B5345")
GOLD = (0.93, 0.74, 0.20)
JADE = (0.62, 0.86, 0.70)
HAIR = (0.07, 0.05, 0.04)
BLACK = (0.10, 0.09, 0.09)
RED = (0.72, 0.12, 0.10)
LIGHT = (1.0, 0.95, 0.82)


def _src(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _lin(x0, y0, x1, y1, c0, c1):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    g.add_color_stop_rgb(0, *c0)
    g.add_color_stop_rgb(1, *c1)
    return g


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _fill(ctx, src, lw=2.0):
    ctx.set_source(src)
    ctx.fill_preserve()
    ctx.set_line_width(lw)
    _src(ctx, OUTLINE)
    ctx.stroke()


def _line(ctx, pts, w, rgb, a=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.set_line_width(w)
    ctx.set_line_cap(1)
    _src(ctx, rgb, a)
    ctx.stroke()


def _curve(ctx, p0, c1, c2, p1, w, rgb, a=1.0):
    ctx.move_to(*p0)
    ctx.curve_to(c1[0], c1[1], c2[0], c2[1], p1[0], p1[1])
    ctx.set_line_width(w)
    ctx.set_line_cap(1)
    _src(ctx, rgb, a)
    ctx.stroke()


BROW = {"neutral": (0.6, -0.8), "angry": (2.2, -1.6), "determined": (1.4, -0.6),
        "sad": (-1.8, 1.2), "fear": (-2.4, -0.6), "shout": (2.2, -1.4), "smile": (-0.4, -0.9)}
EYE_OPEN = {"neutral": 0.8, "angry": 0.6, "determined": 0.72, "sad": 0.62,
            "fear": 1.4, "shout": 1.1, "smile": 0.45}
CORNER = {"neutral": 0.2, "angry": 1.0, "determined": 0.4, "sad": 1.3,
          "fear": 0.8, "shout": 0.5, "smile": -1.5}


def _eye(ctx, x, y, w, op, expr, big):
    h = 1.5 * op * (1 if big else 0.85)
    if expr == "smile":
        _curve(ctx, (x - w, y + 0.3), (x - w / 2, y - 1.4), (x + w / 2, y - 1.4), (x + w, y + 0.1), 1.0, OUTLINE)
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(w, max(0.3, h)); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _src(ctx, (0.97, 0.95, 0.90)); ctx.fill_preserve()
    ctx.set_line_width(0.5); _src(ctx, OUTLINE); ctx.stroke()
    pr = min(h, 1.25) * (0.7 if expr == "fear" else 0.95)
    _circle(ctx, x + w * 0.3, y + 0.1, pr, (0.12, 0.07, 0.04), outline=False)
    _circle(ctx, x + w * 0.3 + 0.35, y - 0.35, 0.3, (1, 1, 1), outline=False)
    _line(ctx, [(x - w * 1.05, y - h * 0.2), (x, y - h * 1.05), (x + w * 1.1, y - h * 0.5)], 1.0, OUTLINE)
    if expr in ("sad", "angry"):
        _line(ctx, [(x - w * 0.8, y + h + 0.5), (x + w * 0.8, y + h + 0.3)], 0.4, OUTLINE, 0.5)


MOUTH = {"A": (2.9, 3.4), "E": (3.3, 1.8), "I": (3.4, 0.9), "O": (2.0, 2.9), "U": (1.2, 1.6)}


def _mouth(ctx, mouth, expr, skin):
    cx, cy = 5.3, 7.4
    c = CORNER.get(expr, 0.2)
    lip = shade(skin, 0.6)
    inside = (0.35, 0.08, 0.07)
    teeth = (0.96, 0.94, 0.88)
    if mouth == "X":        # mím môi (M, B, P)
        _curve(ctx, (cx - 2.6, cy + c * 0.5), (cx - 1, cy - 0.2), (cx + 0.8, cy - 0.2), (cx + 2.3, cy + c * 0.5), 1.2, OUTLINE)
        _line(ctx, [(cx - 1.3, cy + 1.2), (cx + 1.1, cy + 1.2)], 0.9, lip, 0.8)
        return
    if mouth == "F":
        _curve(ctx, (cx - 2.4, cy), (cx - 1, cy - 0.5), (cx + 0.8, cy - 0.5), (cx + 2.2, cy), 0.9, OUTLINE)
        _poly(ctx, [(cx - 1.7, cy), (cx + 1.6, cy), (cx + 1.4, cy + 0.9), (cx - 1.5, cy + 0.9)], teeth, lw=0.4)
        _curve(ctx, (cx - 2.1, cy + 1.5), (cx - 0.6, cy + 0.8), (cx + 0.6, cy + 0.8), (cx + 1.9, cy + 1.5), 1.2, lip)
        return
    w, h = MOUTH.get(mouth, (2.4, 1.8))
    if expr == "shout":
        h *= 1.3
    ctx.save(); ctx.translate(cx, cy + h * 0.3); ctx.scale(w, h); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _src(ctx, inside); ctx.fill_preserve()
    ctx.set_line_width(0.8); _src(ctx, OUTLINE); ctx.stroke()
    if mouth in ("A", "E", "I"):
        _poly(ctx, [(cx - w * 0.75, cy - h * 0.55), (cx + w * 0.75, cy - h * 0.55),
                    (cx + w * 0.6, cy - h * 0.1), (cx - w * 0.6, cy - h * 0.1)], teeth, outline=False)
    if mouth == "A":
        _circle(ctx, cx, cy + h * 0.75, w * 0.45, (0.8, 0.32, 0.32), outline=False)
    if mouth in ("O", "U"):
        ctx.save(); ctx.translate(cx, cy + h * 0.3); ctx.scale(w + 0.7, h + 0.7); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        ctx.set_line_width(0.8); _src(ctx, lip); ctx.stroke()
    for sx in (-1, 1):
        ex = cx + sx * (w + 0.3)
        _line(ctx, [(ex, cy + h * 0.3), (ex + sx * 0.5, cy + h * 0.3 + c * 0.6)], 0.7, OUTLINE)


def _face_path(ctx):
    ctx.move_to(-5.5, -6)
    ctx.curve_to(-3, -11, 6, -11, 8.8, -5)
    ctx.curve_to(9.6, -1, 9.4, 3, 8.6, 6)
    ctx.curve_to(7.8, 9.5, 5.5, 11.5, 3.5, 11.3)
    ctx.curve_to(0, 11, -4.5, 7, -6, 2)
    ctx.close_path()


def _face(ctx, skin, expr, mouth):
    _curve(ctx, (-6.5, -6), (-8, 0), (-6, 7), (-2, 10.5), 0.9, GOLD)
    ctx.save(); ctx.translate(-5.0, -2.5); ctx.scale(5.2, 6.6); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _fill(ctx, cairo.SolidPattern(*HAIR), 1.2)
    g = cairo.RadialGradient(6, -3, 1, 2, 1, 13)
    g.add_color_stop_rgb(0, *mix(skin, (1, 0.95, 0.85), 0.28))
    g.add_color_stop_rgb(0.55, *skin)
    g.add_color_stop_rgb(1, *shade(skin, 0.62))
    _face_path(ctx)
    _fill(ctx, g, 1.4)
    ctx.save(); _face_path(ctx); ctx.clip()
    _src(ctx, (0.3, 0.12, 0.05), 0.25)                    # bóng vành mũ
    ctx.move_to(-8, -11); ctx.line_to(11, -11); ctx.line_to(11, -4.4); ctx.line_to(-8, -3.0); ctx.close_path(); ctx.fill()
    _src(ctx, (0.3, 0.12, 0.05), 0.22)                    # má phía sau trong tối
    ctx.move_to(-7, -5); ctx.curve_to(-1, -3, -1, 6, 2, 12); ctx.line_to(-7, 12); ctx.close_path(); ctx.fill()
    _curve(ctx, (9.6, -3), (10.2, 0), (9.8, 4), (8.6, 7.5), 1.4, LIGHT, 0.45)   # viền sáng mép trước
    ctx.restore()
    # tóc mai
    _poly(ctx, [(-5.5, -6), (-1.5, -7.2), (-2.4, -3.5), (-4.4, 0.5), (-5.9, 0.5)], HAIR, outline=False)
    # tai: dời ra sau, sát tóc mai
    ctx.save(); ctx.translate(-4.3, 0.8); ctx.scale(1.2, 2.0); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _fill(ctx, cairo.SolidPattern(*shade(skin, 0.8)), 0.7)
    _curve(ctx, (-4.2, -0.6), (-3.6, 0), (-3.8, 1.3), (-4.4, 1.8), 0.35, shade(skin, 0.5))
    # gò má hóp, nếp mũi má
    _curve(ctx, (7.4, 3.4), (6.2, 4.2), (4.8, 5.6), (3.4, 7.0), 0.5, shade(skin, 0.6))
    _curve(ctx, (1.0, 2.5), (2.5, 4.5), (3.0, 6.0), (2.4, 7.5), 0.6, shade(skin, 0.75), 0.7)
    bi, bo = BROW.get(expr, BROW["neutral"])
    _line(ctx, [(4.4, -4.6 + bi), (2.2, -5.2 + (bi + bo) / 2), (-0.4, -5.1 + bo)], 1.5, HAIR)
    _line(ctx, [(6.3, -4.6 + bi), (7.6, -5.0 + bo * 0.8), (8.6, -4.8 + bo)], 1.2, HAIR)
    if expr in ("angry", "shout"):
        _line(ctx, [(5.3, -5.2), (5.2, -3.6)], 0.5, shade(skin, 0.55))
    op = EYE_OPEN.get(expr, 0.8)
    _eye(ctx, 2.2, -2.0, 1.9, op, expr, True)
    _eye(ctx, 7.6, -2.0, 1.0, op, expr, False)
    ctx.move_to(6.4, -2.5); ctx.line_to(9.9, 2.6); ctx.curve_to(10.2, 3.6, 8.8, 4.0, 7.6, 3.6)
    ctx.set_line_width(0.9); _src(ctx, OUTLINE); ctx.stroke()
    _line(ctx, [(6.4, -1.5), (8.3, 2.6)], 0.8, shade(skin, 0.72))
    _line(ctx, [(7.2, 4.3), (9.2, 4.0)], 0.7, shade(skin, 0.6), 0.8)
    _mouth(ctx, mouth, expr, skin)
    _curve(ctx, (6.8, 5.2), (5.4, 4.9), (3.6, 5.6), (2.4, 8.8), 0.9, HAIR)
    _curve(ctx, (7.1, 5.2), (8.3, 5.1), (8.8, 6.2), (8.9, 8.0), 0.8, HAIR)
    _poly(ctx, [(3.8, 11.0), (6.6, 10.5), (5.4, 16.0)], HAIR, outline=False)
    if expr == "fear":
        _circle(ctx, -0.6, -6.0, 0.9, (0.75, 0.9, 1.0), lw=0.4)


def _crown(ctx, ph):
    _poly(ctx, [(-7.5, -6.5), (8.0, -6.5), (7.0, -15), (-6.5, -15)], BLACK, lw=1.2)
    _line(ctx, [(4, -14), (6.5, -7.5)], 1.2, (0.35, 0.33, 0.3), 0.7)
    _line(ctx, [(-7.4, -7.5), (8.0, -7.5)], 1.6, GOLD)
    _line(ctx, [(-10, -11.5), (10.5, -11.5)], 1.2, GOLD)
    _circle(ctx, -10, -11.5, 1.2, GOLD, lw=0.6)
    _poly(ctx, [(-12, -15.2), (15, -17.6), (15.3, -15.6), (-12, -13.6)], BLACK, lw=1.0)
    _line(ctx, [(-12, -15.4), (15, -17.8)], 0.8, GOLD)
    sw = 0.7 * math.sin(TAU * ph)
    for i, x in enumerate((11.2, 12.8, 14.4)):
        top = -17.2 - (x - 11) * 0.05
        _line(ctx, [(x, top), (x + sw, top + 9)], 0.4, (0.3, 0.25, 0.2))
        for j in range(4):
            col = RED if (i + j) % 2 else (0.95, 0.95, 0.88)
            _circle(ctx, x + sw * (j + 1) / 4, top + 2 + j * 2.3, 0.75, col, lw=0.3)


def _head(ctx, skin, expr, mouth, ph):
    _face(ctx, skin, expr, mouth)
    _crown(ctx, ph)


def _sleeve(ctx, sh, a, skin, col, gesture=False, lag=0.0, lit=True):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 14)
    _seg(ctx, sh, e, 11, col)
    _seg(ctx, e, h, 9, col)
    d = (h[0] - e[0], h[1] - e[1])
    L = math.hypot(*d) or 1
    u = (d[0] / L, d[1] / L)
    m = (e[0] + u[0] * 9, e[1] + u[1] * 9)
    _poly(ctx, [(m[0] - 5, m[1] - 3), (h[0] + 4, h[1] - 3), (h[0] + 2 - lag, h[1] + 13), (m[0] - 3 - lag, m[1] + 10)],
          shade(col, 0.92), lw=1.3)
    if lit:
        _line(ctx, [(sh[0] + 3, sh[1] - 3), (e[0] + 3, e[1] - 2)], 1.4, LIGHT, 0.35)
    _line(ctx, [(h[0] + 4, h[1] - 3), (h[0] + 2 - lag, h[1] + 13)], 1.6, GOLD)
    hand = (h[0] + u[0] * 4, h[1] + u[1] * 4)
    _circle(ctx, hand[0], hand[1], 3.0, skin, lw=1)
    if gesture:
        _seg(ctx, hand, (hand[0] + u[0] * 6, hand[1] + u[1] * 6), 1.6, skin)


def _full(ctx, kit, anim, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    p = _rig_pose(anim if anim != "attack" else "idle", ph, "thrust")
    s = math.sin(TAU * ph)
    nod = 0.0
    if anim == "idle":
        p["armF"] = (28, 80); p["armB"] = (22, 85)
        p["bob"] = 0.8 * s; nod = 2.0 * math.sin(TAU * ph + 0.8)
    if anim in ("walk", "run"):
        sw = (14 if anim == "walk" else 26) * s
        p["armF"] = (18 - sw, 35); p["armB"] = (22 + sw, 45)
        nod = 3.0 * math.sin(2 * TAU * ph)
    if anim == "attack":
        k = math.sin(math.pi * min(1.0, ph / 0.5)) if ph < 0.5 else 1.0
        p["armF"] = (40 + 55 * k, 40 - 40 * k); p["armB"] = (25, 55)
        p["lean"] = 3 + 5 * k; p["legF"] = (10, 4); p["legB"] = (-8, 4)
        nod = -6 * k
        if expr == "neutral":
            expr = "shout"
    if anim == "dead":
        p["legF"] = (0, 0); p["legB"] = (0, 0)
    if anim in ("die", "dead") and expr == "neutral":
        expr = "fear" if anim == "die" else "sad"
    lag = 4 * s if anim in ("walk", "run") else 0.0
    dead_k = min(1.0, abs(p["rot"]) / 95.0)
    ctx.save(); ctx.translate(-6 - 30 * dead_k, 0); ctx.scale(1.0 + 1.8 * dead_k, 0.22)
    ctx.arc(0, 0, 26, 0, TAU); ctx.restore()
    _src(ctx, (0.1, 0.05, 0.02), 0.32); ctx.fill()
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, -11 * dead_k); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 14)
    robe_d = shade(ROBE, 0.62)
    feet = []
    for lg, col in ((p["legB"], shade(BLACK, 1.3)), (p["legF"], BLACK)):
        kn = _pt(hip, lg[0], 25)
        f = _pt(kn, lg[0] - lg[1], 23)
        _seg(ctx, kn, f, 7, shade(ROBE, 0.4))
        _poly(ctx, [(f[0] - 4, f[1] - 4), (f[0] + 8, f[1] - 3), (f[0] + 11, f[1] - 6), (f[0] + 10, f[1] + 1),
                    (f[0] - 4, f[1] + 1)], col, lw=1)
        feet.append(f)
    _sleeve(ctx, sh, p["armB"], shade(skin, 0.8), robe_d, lag=-lag, lit=False)
    fx0 = min(f[0] for f in feet); fx1 = max(f[0] for f in feet)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    hemy = min(f[1] for f in feet) - 7
    sway = -lag * 0.8
    body = [(sh[0] - 11 * n[0], sh[1] - 11 * n[1]), (sh[0] + 10 * n[0], sh[1] + 10 * n[1]),
            (hip[0] + 13, hip[1]), (fx1 + 9 + sway, hemy + 1), (fx0 - 12 + sway, hemy + 2), (hip[0] - 15, hip[1] + 2)]
    _path(ctx, body)
    _fill(ctx, _lin(-18, 0, 16, 0, shade(ROBE, 0.5), mix(ROBE, (0.5, 0.9, 0.7), 0.28)), 2.0)
    for t in (0.35, 0.65):
        x = fx0 - 12 + sway + (fx1 + 21) * t
        _line(ctx, [(hip[0] - 6 + 12 * t, hip[1] + 6), (x, hemy - 1)], 1.2, shade(ROBE, 0.45), 0.7)
    _line(ctx, [(sh[0] + 9 * n[0], sh[1] + 9 * n[1] + 1), (hip[0] + 12, hip[1]), (fx1 + 8 + sway, hemy - 1)],
          1.4, LIGHT, 0.45)
    _line(ctx, [(fx0 - 12 + sway, hemy + 1), (fx1 + 9 + sway, hemy)], 2.6, GOLD)
    _line(ctx, [(fx0 - 11 + sway, hemy - 3), (fx1 + 8 + sway, hemy - 4)], 0.8, GOLD, 0.8)
    mx, my = (sh[0] + hip[0]) / 2, (sh[1] + hip[1]) / 2
    _curve(ctx, (mx - 6, my + 6), (mx - 9, my - 4), (mx + 6, my - 2), (mx + 2, my - 10), 1.6, GOLD)
    _circle(ctx, mx + 2.5, my - 10.5, 1.6, GOLD, lw=0.6)
    _line(ctx, [(sh[0] - 3, sh[1]), (sh[0] + 6 * n[0] + 2, sh[1] + 9), (hip[0] + 9, hip[1] - 6)], 2.0, GOLD)
    _line(ctx, [(sh[0] - 3, sh[1] + 0.5), (sh[0] + 2, sh[1] + 4)], 1.5, (0.95, 0.93, 0.88))
    _seg(ctx, (hip[0] - 14, hip[1] - 3), (hip[0] + 13, hip[1] - 3), 4, RED)
    for i in range(4):
        _circle(ctx, hip[0] - 9 + i * 6, hip[1] - 3, 1.7, JADE, lw=0.6)
    _seg(ctx, sh, _pt(sh, 180 + lean, 6), 6, shade(skin, 0.7), outline=False)
    ctx.save(); ctx.translate(head[0], head[1]); ctx.rotate(math.radians(-lean * 0.6 + nod)); ctx.scale(1.2, 1.2)
    _head(ctx, skin, expr, mouth, ph)
    ctx.restore()
    # bóng tay áo gần đổ lên thân
    e = _pt(sh, p["armF"][0], 15)
    _line(ctx, [(sh[0] - 2, sh[1] + 4), (e[0] - 3, e[1] + 4)], 6, (0.0, 0.05, 0.03), 0.25)
    _sleeve(ctx, sh, p["armF"], skin, ROBE, gesture=(anim == "attack"), lag=lag)
    ctx.restore()


def _bust(ctx, kit, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    br = 1.2 * math.sin(TAU * ph)
    lift = {"shout": -3, "fear": -4, "angry": -1.5, "sad": 2}.get(expr, 0)
    tilt = {"sad": 6, "fear": -4, "shout": -6, "angry": 3, "determined": 2, "smile": -3}.get(expr, 0)
    tilt += 1.2 * math.sin(TAU * ph + 0.8)
    ctx.save()
    ctx.translate(0, br * 0.5)
    body = [(-44, 60), (-46, 12), (-36, -14 + lift), (-12, -24 + lift), (14, -24 + lift), (36, -14 + lift),
            (42, 12), (40, 60)]
    _path(ctx, body)
    _fill(ctx, _lin(-46, 0, 40, -20, shade(ROBE, 0.5), mix(ROBE, (0.55, 0.9, 0.75), 0.3)), 2.4)
    _line(ctx, [(-30, 0), (-34, 55)], 2.0, shade(ROBE, 0.45), 0.8)
    _curve(ctx, (-30, 30), (-38, 0), (-10, 10), (-18, -12 + lift), 3.0, GOLD)
    _curve(ctx, (-18, -12 + lift), (-12, -18), (-4, -14), (-6, -6), 2.0, GOLD)
    for i in range(3):
        _curve(ctx, (10 + i * 8, 40), (12 + i * 8, 34), (18 + i * 8, 34), (18 + i * 8, 40), 1.6, GOLD, 0.85)
    # cổ (thon, có bóng cằm)
    _poly(ctx, [(-5, -40), (11, -40), (10, -22 + lift), (-4, -22 + lift)], mix(shade(skin, 0.75), skin, 0.3), lw=1.6)
    _poly(ctx, [(-5, -40), (11, -40), (10, -32), (-5, -30)], shade(skin, 0.55), outline=False)
    # cổ giao lĩnh: vạt phải đè vạt trái, lót trắng, nẹp vàng
    _poly(ctx, [(-12, -23 + lift), (-4, -23 + lift), (6, 6), (2, 14)], (0.95, 0.93, 0.88), lw=1.2)
    _poly(ctx, [(16, -23 + lift), (8, -23 + lift), (-6, 22), (2, 26)], (0.95, 0.93, 0.88), lw=1.2)
    _line(ctx, [(10, -23 + lift), (-4, 22)], 2.4, GOLD)
    _line(ctx, [(-10, -22 + lift), (3, 12)], 2.0, GOLD)
    _circle(ctx, 24, 18, 3.5, (1, 0.5, 0.2), lw=1)
    _src(ctx, (0.02, 0.08, 0.06), 0.3)        # bóng đầu đổ xuống ngực
    ctx.save(); ctx.translate(-2, -17 + lift); ctx.scale(20, 5); ctx.arc(0, 0, 1, 0, TAU); ctx.restore(); ctx.fill()
    ctx.save()
    ctx.translate(2, -58 + lift * 0.5)
    ctx.rotate(math.radians(tilt))
    ctx.scale(2.35, 2.35)
    _head(ctx, skin, expr, mouth, ph)
    ctx.restore()
    _line(ctx, [(14, -23 + lift), (36, -14 + lift), (41, 10)], 1.8, LIGHT, 0.5)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay mặt sang phải.
       view="bust": cận cảnh nửa người, gốc ở giữa ngực."""
    kit = kit or {}
    ph = ph % 1.0
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
