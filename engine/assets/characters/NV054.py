# -*- coding: utf-8 -*-
"""NV054 - Ngô Quyền (Ngô vương, 931–937). Kiểu cắt giấy 2D, vẽ bằng cairo."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV054", "ten": "Ngô Quyền", "height": 1.0}

TAU = math.tau
ARMOR = mix(hex2rgb("#1A5276"), (0.25, 0.55, 0.85), 0.25)
CAPE = (0.72, 0.12, 0.09)
BRONZE = (0.74, 0.53, 0.22)
HAIR = (0.07, 0.05, 0.04)
DARKSHADE = (0.08, 0.05, 0.12)
RIM = (1.0, 0.93, 0.75)
_PAT = {}


def _rgb(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _grad(x0, y0, x1, y1, col, hi=1.18, lo=0.68):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    g.add_color_stop_rgb(0, *tuple(min(1.0, v * hi) for v in col))
    g.add_color_stop_rgb(1, *shade(col, lo))
    return g


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()


def _fill_grad(ctx, pts, col, lw=2.0, light=(1, -1)):
    xs = [q[0] for q in pts]; ys = [q[1] for q in pts]
    cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
    r = max(max(xs) - min(xs), max(ys) - min(ys)) * 0.6 + 1
    _path(ctx, pts)
    ctx.set_source(_grad(cx + light[0] * r, cy + light[1] * r, cx - light[0] * r, cy - light[1] * r, col))
    ctx.fill_preserve(); ctx.set_line_width(lw); _rgb(ctx, OUTLINE); ctx.stroke()


def _scale_pattern(col):
    key = tuple(round(v, 3) for v in col)
    pat = _PAT.get(key)
    if pat is None:
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 20, 15)
        c = cairo.Context(surf)
        _rgb(c, shade(col, 0.55)); c.set_line_width(1.7)
        for (x, y) in ((0, 0), (10, 0), (20, 0), (5, 7.5), (15, 7.5), (0, 15), (10, 15), (20, 15)):
            c.new_sub_path(); c.arc(x, y, 5.5, 0.15, math.pi - 0.15)
        c.stroke()
        pat = cairo.SurfacePattern(surf); pat.set_extend(cairo.EXTEND_REPEAT)
        _PAT[key] = pat
    return pat


def _scales(ctx, pts, step, col):
    pat = _scale_pattern(col)
    k = 10.0 / step
    pat.set_matrix(cairo.Matrix(xx=k, yy=k, x0=-pts[0][0] * k, y0=-pts[0][1] * k))
    _path(ctx, pts); ctx.set_source(pat); ctx.fill()


def _rim(ctx, p, q, w=1.2, a=0.55):
    ctx.move_to(*p); ctx.line_to(*q); ctx.set_line_width(w); _rgb(ctx, RIM, a); ctx.stroke()


def _ellipse(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()


# ---------------------------------------------------------------- đầu & mặt
def _mouth(ctx, mouth, expr):
    mx, my = 6.0, 7.4
    dark = (0.30, 0.06, 0.05); lip = (0.70, 0.33, 0.27)
    if expr == "shout":
        mouth = "SH"
    if mouth == "X":
        curve = {"smile": -2.2, "sad": 2.0, "fear": 1.2, "angry": 1.0, "determined": 0.4}.get(expr, 0.0)
        ctx.move_to(mx - 3.6, my + curve * 0.5)
        ctx.curve_to(mx - 1.2, my - curve * 0.6, mx + 1.2, my - curve * 0.6, mx + 3.4, my + curve)
        ctx.set_line_width(1.4); _rgb(ctx, dark); ctx.stroke()
        _ellipse(ctx, mx, my + 1.9, 2.0, 0.7); _rgb(ctx, lip); ctx.fill()
        return
    if mouth == "F":
        _ellipse(ctx, mx, my + 0.9, 3.4, 1.1); _rgb(ctx, lip); ctx.fill()
        _ellipse(ctx, mx, my - 0.3, 3.0, 0.9); _rgb(ctx, (0.96, 0.94, 0.88)); ctx.fill_preserve()
        ctx.set_line_width(0.5); _rgb(ctx, OUTLINE); ctx.stroke()
        return
    sizes = {"A": (3.7, 3.9), "E": (4.2, 1.9), "I": (4.0, 1.1), "O": (2.5, 3.0),
             "U": (1.6, 1.8), "SH": (4.3, 4.8)}
    rx, ry = sizes.get(mouth, (3.0, 2.2))
    cx = mx + (0.8 if mouth == "U" else 0)
    cy = my + ry * 0.35
    lw = 1.3 if mouth in ("O", "U") else 0.8
    _ellipse(ctx, cx, cy, rx + lw, ry + lw); _rgb(ctx, lip); ctx.fill()
    _ellipse(ctx, cx, cy, rx, ry); _rgb(ctx, dark); ctx.fill_preserve()
    ctx.set_line_width(0.7); _rgb(ctx, OUTLINE); ctx.stroke()
    if mouth in ("E", "I", "A", "SH"):
        ctx.save(); _ellipse(ctx, cx, cy, rx, ry); ctx.clip()
        ctx.rectangle(cx - rx, cy - ry, 2 * rx, ry * (0.75 if mouth == "I" else 0.45))
        _rgb(ctx, (0.96, 0.94, 0.88)); ctx.fill()
        if mouth in ("A", "SH"):
            _ellipse(ctx, cx, cy + ry * 0.7, rx * 0.6, ry * 0.4); _rgb(ctx, (0.85, 0.35, 0.32)); ctx.fill()
        ctx.restore()


def _eye(ctx, x, y, w, expr, ph, near):
    blink = (ph * 3.0) % 1.0 > 0.96 and expr not in ("shout", "fear")
    if expr == "smile" or blink:
        ctx.move_to(x - w, y + 0.2); ctx.curve_to(x - w * 0.3, y - 1.5, x + w * 0.3, y - 1.5, x + w, y + 0.2)
        ctx.set_line_width(1.2); _rgb(ctx, HAIR); ctx.stroke()
        return
    h = {"fear": 2.3, "angry": 0.95, "determined": 1.05, "sad": 1.2, "shout": 1.8}.get(expr, 1.4)
    _ellipse(ctx, x, y, w, h); _rgb(ctx, (0.98, 0.97, 0.93)); ctx.fill_preserve()
    ctx.set_line_width(0.6); _rgb(ctx, OUTLINE); ctx.stroke()
    ir = 0.7 if expr == "fear" else 1.15
    dy = 0.5 if expr == "sad" else 0.1
    ctx.save(); _ellipse(ctx, x, y, w, h); ctx.clip()
    _circle(ctx, x + w * 0.3, y + dy, ir, (0.12, 0.08, 0.05), outline=False)
    _circle(ctx, x + w * 0.3 + 0.35, y + dy - 0.45, 0.4, (1, 1, 1), outline=False)
    if expr in ("sad", "determined", "angry"):
        cut = {"sad": 0.8, "determined": 0.45, "angry": 0.55}[expr]
        ctx.rectangle(x - w, y - h, 2 * w, h * cut); _rgb(ctx, (0.62, 0.42, 0.28)); ctx.fill()
    ctx.restore()
    ctx.move_to(x - w - 0.2, y - 0.2); ctx.curve_to(x - w * 0.4, y - h - 0.3, x + w * 0.4, y - h - 0.3, x + w + 0.2, y)
    ctx.set_line_width(1.1 if near else 0.9); _rgb(ctx, HAIR); ctx.stroke()


def _brow(ctx, x, y, w, expr, near):
    inner, outer = {"angry": (2.2, -1.5), "shout": (2.0, -1.4), "determined": (1.2, -0.6),
                    "sad": (-2.2, 1.3), "fear": (-2.8, -1.2), "smile": (-1.1, -0.6)}.get(expr, (-0.2, -0.3))
    a = (x - w - 0.3, y + outer); b = (x + w + 0.3, y + inner)
    if not near:
        a, b = (x - w, y + inner * 0.6 + outer * 0.4), (x + w, y + inner)
    ctx.move_to(*a); ctx.curve_to(a[0] + 1, a[1] - 0.8, b[0] - 1, b[1] - 0.8, *b)
    ctx.set_line_cap(1); ctx.set_line_width(2.6 if near else 2.0); _rgb(ctx, HAIR); ctx.stroke()


def _helmet(ctx, kit, ph):
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    _fill_grad(ctx, [(-11.5, -8), (-13, 4), (-7, 4.5), (-6.5, -8)], shade(BRONZE, 0.85), 1.0)
    ctx.arc(0, -8, 11.2, math.pi, TAU); ctx.close_path()
    ctx.set_source(_grad(7, -18, -8, -2, BRONZE)); ctx.fill_preserve()
    ctx.set_line_width(1.2); _rgb(ctx, OUTLINE); ctx.stroke()
    ctx.arc(0, -8, 10.0, -1.25, -0.25); ctx.set_line_width(1.3); _rgb(ctx, RIM, 0.7); ctx.stroke()
    _fill_grad(ctx, [(-12, -9.5), (12.5, -9.5), (12.5, -7), (-12, -7)], trim, 0.9)
    _seg(ctx, (0, -19), (0, -23), 1.6, BRONZE)
    sway = 1.5 * math.sin(TAU * ph)
    for dx in (-2.5, -1, 0.5, 2):
        _seg(ctx, (0, -23), (dx * 1.6 - 3 + sway, -15.5), 1.4, CAPE, outline=False)
    _circle(ctx, 0, -23.5, 2.0, CAPE, lw=0.8)


def _head(ctx, x, y, s, kit, expr, mouth, ph, tilt=0.0):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(math.radians(tilt))
    _poly(ctx, [(-10, -6), (-4, -8), (-5, 5), (-10.5, 4)], HAIR, lw=0.8)

    def head_path():
        ctx.move_to(-9, 0)
        ctx.curve_to(-10.5, -10, -2, -13, 5, -11)
        ctx.curve_to(9.5, -9.5, 10, -5, 9.6, -2)
        ctx.line_to(11.8, 3); ctx.line_to(9.4, 4)
        ctx.curve_to(10, 7, 9, 10.5, 4, 11.5)
        ctx.curve_to(-3, 12, -8.5, 7, -9, 0)
        ctx.close_path()
    head_path()
    ctx.set_source(_grad(9, -9, -8, 8, skin, 1.12, 0.78)); ctx.fill_preserve()
    ctx.set_line_width(1.0); _rgb(ctx, OUTLINE); ctx.stroke()
    ctx.save(); head_path(); ctx.clip()
    _ellipse(ctx, -9, 3, 6, 12); _rgb(ctx, DARKSHADE, 0.28); ctx.fill()
    _ellipse(ctx, 2, -6.5, 9, 1.8); _rgb(ctx, DARKSHADE, 0.25); ctx.fill()
    _ellipse(ctx, 8.5, 1, 1.2, 4); _rgb(ctx, RIM, 0.35); ctx.fill()
    ctx.restore()
    _ellipse(ctx, -3.6, 1.0, 2.0, 3.0); _rgb(ctx, shade(skin, 0.85)); ctx.fill_preserve()
    ctx.set_line_width(0.7); _rgb(ctx, OUTLINE); ctx.stroke()
    _poly(ctx, [(-9, -6), (-5.5, -7), (-5.0, 4), (-1, 9), (-8.5, 3)], HAIR, outline=False)
    _eye(ctx, 1.6, -1.6, 1.9, expr, ph, False)
    _eye(ctx, 6.6, -1.8, 2.2, expr, ph, True)
    _brow(ctx, 1.6, -4.8, 2.0, expr, False)
    _brow(ctx, 6.6, -5.0, 2.4, expr, True)
    if expr in ("angry", "shout", "determined"):
        ctx.move_to(4.2, -5.6); ctx.line_to(4.4, -3.6); ctx.set_line_width(0.7); _rgb(ctx, shade(skin, 0.6)); ctx.stroke()
    if expr in ("sad", "fear"):
        ctx.move_to(4.0, -7.2); ctx.line_to(8.0, -7.6); ctx.set_line_width(0.6); _rgb(ctx, shade(skin, 0.6)); ctx.stroke()
    if expr == "fear":
        ctx.move_to(-1.5, -6); ctx.curve_to(-2.8, -3.5, -2.6, -2.4, -1.5, -2.4)
        ctx.curve_to(-0.4, -2.4, -0.2, -3.5, -1.5, -6); _rgb(ctx, (0.75, 0.9, 1.0)); ctx.fill_preserve()
        ctx.set_line_width(0.4); _rgb(ctx, OUTLINE); ctx.stroke()
    ctx.move_to(9.4, 4); ctx.line_to(8.2, 3.4); ctx.set_line_width(0.8); _rgb(ctx, shade(skin, 0.6)); ctx.stroke()
    if expr == "smile":
        _ellipse(ctx, 6.5, 4.0, 1.6, 0.9); _rgb(ctx, (0.85, 0.35, 0.3), 0.35); ctx.fill()
    _mouth(ctx, mouth, expr)
    ctx.move_to(3.0, 5.8); ctx.curve_to(5, 4.4, 8, 4.4, 9.8, 5.4)
    ctx.curve_to(8.5, 6.2, 7, 5.8, 6.4, 5.6); ctx.curve_to(5.5, 6.1, 4.2, 6.8, 3.0, 5.8)
    _rgb(ctx, HAIR); ctx.fill()
    by = 11.0 + (2.0 if mouth in ("A", "O", "SH") or expr == "shout" else 0)
    ctx.move_to(0.5, by - 1.4); ctx.curve_to(4, by - 2.4, 8, by - 2.2, 8.8, by - 1.4)
    ctx.curve_to(8.4, by + 2.5, 6.5, by + 5, 4.4, by + 6.5); ctx.curve_to(3.4, by + 3.5, 1.2, by + 1.5, 0.5, by - 1.4)
    _rgb(ctx, HAIR); ctx.fill()
    ctx.move_to(4.6, by); ctx.line_to(4.6, by + 4.5); ctx.set_line_width(0.5); _rgb(ctx, (0.3, 0.25, 0.22)); ctx.stroke()
    _helmet(ctx, kit, ph)
    ctx.restore()


# ---------------------------------------------------------------- vũ khí
def _dao(ctx, hand, ang, kit):
    a = math.radians(ang); d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    _seg(ctx, (hand[0] - d[0] * 7, hand[1] - d[1] * 7), hand, 3, (0.35, 0.12, 0.08))
    b0 = (hand[0] + d[0] * 3, hand[1] + d[1] * 3)
    tip = (hand[0] + d[0] * 46 + n[0] * 5, hand[1] + d[1] * 46 + n[1] * 5)
    pts = [(b0[0] - n[0] * 2, b0[1] - n[1] * 2), (b0[0] + d[0] * 25 - n[0] * 3, b0[1] + d[1] * 25 - n[1] * 3),
           tip, (b0[0] + d[0] * 26 + n[0] * 4, b0[1] + d[1] * 26 + n[1] * 4), (b0[0] + n[0] * 2, b0[1] + n[1] * 2)]
    _fill_grad(ctx, pts, (0.80, 0.82, 0.86), 1.1)
    _rim(ctx, pts[1], tip, 0.9, 0.8)
    _seg(ctx, (b0[0] - n[0] * 5, b0[1] - n[1] * 5), (b0[0] + n[0] * 5, b0[1] + n[1] * 5), 2.2, trim)


def _bow_back(ctx, sh, hip):
    ctx.save(); ctx.translate(sh[0] - 9, (sh[1] + hip[1]) / 2 - 2); ctx.rotate(0.35)
    a0, a1 = math.pi / 2 + 0.2, 3 * math.pi / 2 - 0.2
    ctx.arc(0, 0, 22, a0, a1)
    ctx.set_line_width(4.5); _rgb(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(2.6); _rgb(ctx, (0.45, 0.28, 0.12)); ctx.stroke()
    ctx.move_to(22 * math.cos(a0), 22 * math.sin(a0)); ctx.line_to(22 * math.cos(a1), 22 * math.sin(a1))
    ctx.set_line_width(0.7); _rgb(ctx, (0.9, 0.88, 0.8)); ctx.stroke()
    ctx.restore()


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    p = pose(anim, ph, "slash")
    cloth = hex2rgb(kit.get("mau_ao", "#1565C0"))
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    pants = shade(cloth, 0.55)
    fall = min(1.0, -p["rot"] / 95.0) if p["rot"] else 0.0
    wide = 1.0 + 1.4 * fall
    cx = -8 - 30 * (wide - 1)
    g = cairo.RadialGradient(cx, 0, 2, cx, 0, 30 * wide)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.45); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.save(); ctx.scale(1, 0.18); ctx.set_source(g)
    ctx.arc(cx, 0, 30 * wide, 0, TAU); ctx.restore(); ctx.fill()

    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 13)
    run = anim in ("run", "attack")
    fl = (6 if run else 2.5) * math.sin(TAU * ph * 2) + (14 if run else (4 if anim == "walk" else 0))
    fl *= (1 - fall)
    cp = [(sh[0] + 3, sh[1] - 2), (sh[0] - 6, sh[1] - 1),
          (hip[0] - 22 - fl, hip[1] + 30 - fl * 0.7 - 8 * fall), (hip[0] - 6 - fl * 0.5, hip[1] + 40 - fl * 0.4)]
    _fill_grad(ctx, cp, CAPE, 1.8)
    if fall < 0.3:
        _bow_back(ctx, sh, hip)

    def leg(lg, col):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9.5, col); _seg(ctx, k, f, 8, col)
        _seg(ctx, mix(k, f, 0.45), f, 8.5, (0.25, 0.15, 0.08))
        _poly(ctx, [(f[0] - 4, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 2), (f[0] - 4, f[1] + 2)],
              (0.18, 0.11, 0.06), lw=1)

    def arm(a, col, near):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 7.5, col); _seg(ctx, e, h, 6.5, col)
        _seg(ctx, mix(e, h, 0.5), h, 7, shade(col, 0.85))
        _circle(ctx, h[0], h[1], 3.4, skin if near else shade(skin, 0.8), lw=1)
        return h, a[0] + a[1]

    arm(p["armF"], shade(ARMOR, 0.7), False)
    leg(p["legB"], shade(pants, 0.8))
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 12 * n[0], hip[1] - 12 * n[1]), (hip[0] + 12 * n[0], hip[1] + 12 * n[1]),
             (sh[0] + 10 * n[0], sh[1] + 10 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])]
    _fill_grad(ctx, torso, ARMOR, 2.0)
    _scales(ctx, torso, 4.2, ARMOR)
    _rim(ctx, (torso[1][0] - 1.5, torso[1][1]), (torso[2][0] - 1.5, torso[2][1] + 1), 1.4)
    _fill_grad(ctx, [(hip[0] - 13, hip[1] - 1), (hip[0] + 13, hip[1] - 1), (hip[0] + 16, hip[1] + 20),
                     (hip[0] - 16, hip[1] + 20)], cloth, 1.4)
    skirt = [(hip[0] - 13, hip[1] - 2), (hip[0] + 13, hip[1] - 2), (hip[0] + 15, hip[1] + 14), (hip[0] - 15, hip[1] + 14)]
    _fill_grad(ctx, skirt, shade(ARMOR, 0.9), 1.4)
    _scales(ctx, skirt, 4.2, ARMOR)
    _seg(ctx, (hip[0] - 13, hip[1] - 2), (hip[0] + 13, hip[1] - 2), 3.5, trim)
    _circle(ctx, hip[0] + 4, hip[1] - 2, 2.6, trim, lw=0.8)
    leg(p["legF"], pants)
    _seg(ctx, sh, _pt(sh, 180 + lean, 5), 6, shade(skin, 0.75))
    _head(ctx, head[0], head[1], 0.92, kit, expr, mouth, ph)
    sp = [(sh[0] - 9, sh[1] - 2), (sh[0] + 7, sh[1] - 3), (sh[0] + 8, sh[1] + 6), (sh[0] - 8, sh[1] + 7)]
    _fill_grad(ctx, sp, ARMOR, 1.3)
    _seg(ctx, (sh[0] - 8, sh[1] - 2), (sh[0] + 7, sh[1] - 3), 3, CAPE)
    hB, aB = arm(p["armB"], ARMOR, True)
    _dao(ctx, hB, aB, kit)
    if 0.35 < ph < 0.6 and anim == "attack":
        k = (ph - 0.35) / 0.25
        a_hand = math.atan2(hB[1] - sh[1], hB[0] - sh[0])
        ctx.arc(sh[0], sh[1], 70, a_hand - 1.3 * (1 - k * 0.3), a_hand)
        ctx.set_line_width(6); _rgb(ctx, (1, 1, 0.9), 0.4 * (1 - k * 0.5)); ctx.stroke()
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, ph, expr, mouth):
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    bob = 1.2 * math.sin(TAU * ph) * (2.0 if expr == "shout" else 1.0)
    lean = {"shout": 5, "angry": 3, "sad": -2, "fear": -5}.get(expr, 0)
    sink = {"sad": 5, "fear": 3, "shout": -2}.get(expr, 0)
    tilt = {"sad": 8, "fear": -5, "shout": -6, "angry": 4, "smile": -3}.get(expr, 0)
    shrug = -4 if expr == "fear" else (3 if expr == "sad" else 0)
    ctx.save(); ctx.translate(lean, bob)
    _fill_grad(ctx, [(-54, -26), (36, -32), (58, 80), (-64, 80)], shade(CAPE, 0.85), 2.2)
    body = [(-44, -18 + shrug), (-30, -28 + shrug), (28, -30 + shrug), (40, -20 + shrug), (48, 80), (-50, 80)]
    _fill_grad(ctx, body, ARMOR, 2.2)
    _scales(ctx, body, 9, ARMOR)
    ctx.save(); _path(ctx, body); ctx.clip()
    _ellipse(ctx, -50, 30, 30, 70); _rgb(ctx, DARKSHADE, 0.3); ctx.fill()
    _ellipse(ctx, 0, -22 + shrug, 26, 14); _rgb(ctx, DARKSHADE, 0.35); ctx.fill()   # bóng đầu đổ xuống ngực
    g = cairo.LinearGradient(0, 30, 0, 80)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, *DARKSHADE, 0.45)
    ctx.rectangle(-60, 30, 120, 50); ctx.set_source(g); ctx.fill()
    ctx.restore()
    _rim(ctx, (38, -18 + shrug), (46, 78), 2.2)
    _fill_grad(ctx, [(-16, -30), (18, -32), (12, -10), (-12, -10)], hex2rgb(kit.get("mau_ao", "#1565C0")), 1.6)
    _seg(ctx, (-30, -27 + shrug), (28, -29 + shrug), 6, trim)
    neck = [(-8, -46), (12, -48), (12, -26), (-10, -24)]
    _fill_grad(ctx, neck, skin, 1.6)
    ctx.save(); _path(ctx, neck); ctx.clip()
    _ellipse(ctx, 6, -42, 15, 9); _rgb(ctx, DARKSHADE, 0.45); ctx.fill()
    ctx.restore()
    for x0, c, s in ((-50, shade(ARMOR, 0.8), -1), (22, ARMOR, 1)):
        y0 = -26 + shrug
        ctx.move_to(x0, y0 + 10); ctx.curve_to(x0 + 4, y0 - 4, x0 + 26, y0 - 6, x0 + 32, y0 + 2)
        ctx.line_to(x0 + 34, y0 + 30); ctx.curve_to(x0 + 18, y0 + 36, x0 + 4, y0 + 34, x0 - 3, y0 + 32)
        ctx.close_path()
        ctx.set_source(_grad(x0 + 30, y0 - 6, x0, y0 + 34, c)); ctx.fill_preserve()
        ctx.set_line_width(1.8); _rgb(ctx, OUTLINE); ctx.stroke()
        _scales(ctx, [(x0 + 2, y0 + 4), (x0 + 30, y0 + 2), (x0 + 31, y0 + 28), (x0 + 2, y0 + 30)], 8, c)
    _rim(ctx, (26, -29 + shrug), (52, -24 + shrug), 1.8)
    _head(ctx, 4, -66 + sink, 2.6, kit, expr, mouth, ph, tilt)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc tọa độ ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
       view="bust": cận cảnh nửa người, gốc ở giữa ngực, đầu cao khoảng 60 đơn vị."""
    kit = kit or {}
    ph = ph % 1.0
    mouth = (mouth or "X").upper()
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        if anim == "dead":
            expr, mouth = "sad", "X"
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
