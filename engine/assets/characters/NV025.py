# -*- coding: utf-8 -*-
"""NV025 - Lý Nam Đế (Lý Bí), Vạn Xuân 542-544. Áo bào đỏ thẫm, mũ trụ vàng, kiếm.
Nguồn sáng chính: trên-phải. Bóng đổ ngả về trái-sau."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV025", "ten": "Lý Nam Đế (Lý Bí)", "height": 1.03}

TAU = math.tau
GOLD = (0.88, 0.67, 0.20)
GOLD_D = (0.62, 0.43, 0.10)
HAIR = (0.09, 0.06, 0.05)
IRON = (0.80, 0.82, 0.86)
BOOT = (0.13, 0.09, 0.07)
SHADOW = (0.10, 0.03, 0.06)
RIM = (1.0, 0.92, 0.72)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()


def _lit(ctx, rgb, lw=1.5, dark=0.45, hi=0.25):
    _c(ctx, rgb); ctx.fill_preserve()
    x1, y1, x2, y2 = ctx.fill_extents()
    g = cairo.LinearGradient(x2, y1, x1, y2)
    g.add_color_stop_rgba(0.0, 1.0, 0.95, 0.80, hi)
    g.add_color_stop_rgba(0.38, 0, 0, 0, 0)
    g.add_color_stop_rgba(0.55, SHADOW[0], SHADOW[1], SHADOW[2], dark * 0.75)
    g.add_color_stop_rgba(1.0, SHADOW[0], SHADOW[1], SHADOW[2], dark)
    ctx.set_source(g); ctx.fill_preserve()
    ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _lpoly(ctx, pts, rgb, lw=1.5, dark=0.45):
    _path(ctx, pts); _lit(ctx, rgb, lw, dark)


def _ell(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()


def _rim(ctx, p, q, w=1.4, a=0.55):
    ctx.move_to(*p); ctx.line_to(*q); ctx.set_line_width(w); ctx.set_line_cap(1)
    _c(ctx, RIM, a); ctx.stroke()


# ------------------------------------------------------------ khuôn mặt
EXPR = {  # mở mắt, mày trong, mày ngoài, khóe miệng, sụp mí
    "neutral": (1.0, 0.0, 0.0, 0.0, 0.0),
    "angry": (0.8, 2.4, -1.3, -0.9, 0.35),
    "determined": (0.8, 1.4, -0.5, -0.3, 0.2),
    "sad": (0.85, -2.4, 1.4, -1.3, 0.5),
    "shout": (1.25, 1.9, -1.0, -0.4, 0.0),
    "smile": (0.6, -0.4, 0.3, 1.4, 0.0),
    "fear": (1.5, -2.3, 0.3, -0.8, 0.0),
}
MOUTH = {"X": (4.6, 0.0), "A": (5.4, 5.4), "E": (6.2, 2.6), "I": (5.8, 1.5),
         "O": (3.4, 4.6), "U": (2.4, 3.2), "F": (5.0, 1.2)}


def _mouth(ctx, shape, expr, corner):
    w, h = MOUTH.get(shape, MOUTH["X"])
    if expr == "shout":
        h = 2.2 if shape == "X" else max(h, 2.6) * 1.3
        w *= 1.1
    cx, cy = 6.6, 6.2
    lx, rx = cx - w / 2, cx + w / 2
    cy_c = cy - corner * 0.8
    lip = (0.50, 0.20, 0.18)
    if h < 0.2:
        ctx.move_to(lx, cy_c)
        ctx.curve_to(cx - 0.6, cy + corner * 0.7, cx + 0.6, cy + corner * 0.7, rx, cy_c - 0.2)
        ctx.set_line_width(1.2); _c(ctx, (0.25, 0.08, 0.06)); ctx.stroke()
        return 0.0
    top = cy - h * 0.35
    bot = cy + h * 0.65
    ctx.move_to(lx, cy_c)
    ctx.curve_to(lx + w * 0.2, top, rx - w * 0.2, top, rx, cy_c - 0.2)
    ctx.curve_to(rx - w * 0.15, bot, lx + w * 0.15, bot, lx, cy_c)
    ctx.close_path()
    _c(ctx, (0.22, 0.03, 0.04)); ctx.fill_preserve()
    ctx.save(); ctx.clip_preserve()
    if shape in ("E", "I", "F", "A") or expr in ("shout", "smile"):
        ctx.rectangle(lx, top - 1, w, 1.6 + (0.4 if shape in ("E", "I", "F") else 0))
        _c(ctx, (0.98, 0.96, 0.9)); ctx.fill()
    if shape in ("E", "I"):
        ctx.rectangle(lx, bot - 1.0, w, 1.2); _c(ctx, (0.92, 0.9, 0.84)); ctx.fill()
    if shape in ("A", "O", "U") or (expr == "shout" and h > 1.5):
        _ell(ctx, cx, bot - 0.2, w * 0.36, h * 0.3); _c(ctx, (0.85, 0.38, 0.38)); ctx.fill()
    ctx.restore()
    ctx.set_line_width(1.0); _c(ctx, lip); ctx.stroke()
    if shape in ("O", "U"):
        ctx.arc(cx, (top + bot) / 2, max(w, h) * 0.58, 0, TAU)
        ctx.set_line_width(1.2); _c(ctx, lip); ctx.stroke()
    if shape == "F":
        ctx.move_to(lx + 0.3, cy + 1.0); ctx.curve_to(cx, cy + 2.0, cx, cy + 2.0, rx - 0.3, cy + 0.9)
        ctx.set_line_width(1.3); _c(ctx, lip); ctx.stroke()
    return max(0.0, bot - cy - 0.3)


def _head(ctx, kit, expr="neutral", mouth="X", ph=0.0, dead=False, wind=0.0):
    skin = hex2rgb(kit.get("mau_da", "#c68e5a"))
    tassel = hex2rgb(kit.get("mau_co", "#b71c1c"))
    eo, b_in, b_out, corner, lid = EXPR.get(expr, EXPR["neutral"])
    sw = 1.5 * math.sin(TAU * ph) - wind
    for i in range(4):
        ctx.move_to(0, -20)
        ctx.curve_to(-5, -19 + i, -9 + sw, -14 + i * 2 - wind * 0.5, -12 + sw - i, -6 + i * 3 - wind)
        ctx.set_line_width(1.7); _c(ctx, shade(tassel, 0.8 + 0.07 * i)); ctx.stroke()
    _lpoly(ctx, [(-10, -3), (-12.5, 8.5), (-6, 9.5), (-5.5, -2)], GOLD_D, 1.0)
    _ell(ctx, 0.8, 1.0, 9.8, 10.6)
    _c(ctx, skin); ctx.fill_preserve()
    ctx.save(); ctx.clip_preserve(); ctx.new_path()
    _ell(ctx, -7.5, 6.5, 9.0, 11.0); _c(ctx, SHADOW, 0.32); ctx.fill()
    _ell(ctx, 4, 12.5, 9, 3.5); _c(ctx, SHADOW, 0.22); ctx.fill()
    _ell(ctx, 10.5, -3.5, 2.2, 5.5); _c(ctx, (1, 0.93, 0.78), 0.35); ctx.fill()
    ctx.restore()
    ctx.set_line_width(1.2); _c(ctx, OUTLINE); ctx.stroke()
    _path(ctx, [(-1.5, 3.5), (0.5, 8.5), (4.5, 10.8), (8.5, 9.3), (8.0, 7.5), (3.5, 7.8), (1.0, 3.0)])
    _c(ctx, HAIR, 0.28); ctx.fill()
    # tai + tóc mai thon (dải nhọn xuống, không thành khối vuông)
    _ell(ctx, -1.6, 2.0, 1.8, 2.5); _lit(ctx, shade(skin, 0.9), 0.8, 0.3)
    _path(ctx, [(-4.5, -3), (0.8, -3), (0.6, -1.6), (-2.4, 0.2), (-3.2, 2.6)]); _c(ctx, HAIR); ctx.fill()

    def eye(x, y, rx, ry):
        if dead or eo <= 0.05:
            ctx.move_to(x - rx, y); ctx.curve_to(x - rx * 0.3, y + 1.0, x + rx * 0.3, y + 1.0, x + rx, y)
            ctx.set_line_width(0.9); _c(ctx, HAIR); ctx.stroke(); return
        ry2 = ry * eo
        _ell(ctx, x, y, rx, ry2); _c(ctx, (0.98, 0.96, 0.9)); ctx.fill()
        pr = 0.75 if expr == "fear" else min(1.25, ry2 * 0.95)
        py = y + 0.05 + (0.35 if expr == "sad" else 0)
        _circle(ctx, x + rx * 0.3, py, pr if rx > 1 else 0.6, (0.10, 0.06, 0.03), outline=False)
        _circle(ctx, x + rx * 0.45, py - 0.45, 0.33, (1, 1, 1), outline=False)
        ly = y - ry2 * 1.35 + lid * ry2 * 1.6
        if lid > 0:  # mí sụp
            ctx.move_to(x - rx - 0.4, y - ry2 - 0.6); ctx.line_to(x + rx + 0.4, y - ry2 - 0.6)
            ctx.line_to(x + rx + 0.4, y + (lid - 0.6) * ry2 * (1.2 if expr == "sad" else 0.8))
            ctx.line_to(x - rx - 0.4, y + (lid - 0.6) * ry2 * (0.8 if expr == "sad" else 1.2))
            ctx.close_path(); _c(ctx, shade(skin, 0.85)); ctx.fill()
        ctx.move_to(x - rx - 0.2, y + 0.2)
        ctx.curve_to(x - rx * 0.4, ly, x + rx * 0.5, ly, x + rx + 0.2, y)
        ctx.set_line_width(1.1); _c(ctx, HAIR); ctx.stroke()
    eye(4.6, -0.4, 2.5, 1.6)
    eye(9.6, -0.4, 0.8, 1.3)
    for x0, x1, wd in ((2.0, 7.2, 2.0), (8.8, 10.4, 1.4)):
        ctx.move_to(x0, -3.6 + b_out * 0.7)
        ctx.line_to(x1, -3.9 + b_in * 0.9)
        ctx.set_line_width(wd); ctx.set_line_cap(1); _c(ctx, HAIR); ctx.stroke()
    crease = shade(skin, 0.62)
    if expr in ("angry", "determined", "shout"):
        _seg(ctx, (7.8, -3.4), (8.1, -1.4), 0.6, crease, outline=False)
        _seg(ctx, (3.0, -6.2), (6.5, -6.4), 0.5, crease, outline=False)
    if expr in ("sad", "fear"):
        _seg(ctx, (3.5, -6.0), (6.8, -5.4), 0.5, crease, outline=False)
        _seg(ctx, (3.4, 2.6), (2.6, 5.4), 0.5, crease, outline=False)
    if expr == "smile":
        _seg(ctx, (3.6, 3.6), (5.0, 4.6), 0.6, crease, outline=False)
    _path(ctx, [(9.0, -1.0), (12.2, 3.2), (9.4, 3.8)]); _lit(ctx, skin, 0.9, 0.3, 0.15)
    drop = _mouth(ctx, mouth, expr, corner)
    _path(ctx, [(9.8, 4.0), (7.0, 4.6 - corner * 0.2), (3.8, 6.4 - corner * 0.5),
                (4.8, 4.6), (7.4, 3.6)]); _c(ctx, HAIR); ctx.fill()
    _path(ctx, [(5.4, 9.6 + drop), (8.6, 9.3 + drop), (7.8, 13.8 + drop), (6.3, 12.4 + drop)])
    _c(ctx, HAIR); ctx.fill()
    ctx.arc(0.2, -3.2, 10.8, math.pi, TAU); ctx.close_path(); _lit(ctx, GOLD, 1.2, 0.5, 0.4)
    _seg(ctx, (2, -12.8), (8.0, -10.5), 0.9, (1, 0.95, 0.65), outline=False)
    _lpoly(ctx, [(-11.2, -2.0), (11.4, -3.6), (11.5, -6.2), (-11.0, -5.0)], GOLD_D, 1.0)
    for x in (-6, -1, 4, 9):
        _circle(ctx, x, -4.0 - x * 0.05, 0.6, (1, 0.9, 0.5), outline=False)
    _path(ctx, [(-1, -2.0), (11, -3.2), (10.5, -1.6), (0, -0.6)]); _c(ctx, SHADOW, 0.28); ctx.fill()
    _lpoly(ctx, [(-1.8, -12.8), (2.2, -12.8), (0.3, -21.0)], GOLD, 1.0)
    _circle(ctx, 0.3, -20.6, 1.4, tassel, lw=0.7)


# ------------------------------------------------------------ kiếm
def _sword(ctx, hand, ang, kit):
    tassel = hex2rgb(kit.get("mau_co", "#b71c1c"))
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    P = lambda t, s: (hand[0] + d[0] * t + n[0] * s, hand[1] + d[1] * t + n[1] * s)
    _seg(ctx, P(-9, 0), P(-13, 1), 1, tassel, outline=False)
    _seg(ctx, P(-13, 1), P(-19, 3), 1.6, tassel, outline=False)
    _seg(ctx, P(-8, 0), P(3, 0), 3, (0.35, 0.12, 0.08))
    _circle(ctx, *P(-8.5, 0), 2.0, GOLD, lw=0.8)
    _path(ctx, [P(4, -2), P(4, 2), P(48, 1.3), P(53, 0), P(48, -1.3)]); _lit(ctx, IRON, 1.1, 0.35, 0.6)
    _seg(ctx, P(6, 0), P(47, 0), 0.5, shade(IRON, 0.7), outline=False)
    _lpoly(ctx, [P(2.5, -6), P(5, -5), P(5, 5), P(2.5, 6)], GOLD, 1.0)


# ------------------------------------------------------------ toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    robe = mix(hex2rgb(kit.get("mau_ao", "#A1371B")), (0.69, 0.23, 0.18), 0.7)
    skin = hex2rgb(kit.get("mau_da", "#c68e5a"))
    p = pose(anim, ph, "slash")
    s1 = math.sin(TAU * ph)
    s2 = math.sin(TAU * ph * 2)
    wind = {"walk": 1.5, "run": 4.0}.get(anim, 0.0)
    breath = 0.0
    if anim == "idle":
        p["armB"] = (18 + 2 * s1, 18)
        p["armF"] = (14, 22)
        breath = 0.8 * s1
    elif anim in ("walk", "run"):
        p["armF"] = (p["armF"][0], p["armF"][1] + 10)
        p["armB"] = (40 if anim == "run" else 22, 35 if anim == "run" else 20)
    elif anim in ("die", "dead"):
        t = 1.0 if anim == "dead" else min(1.0, ph * 1.3)
        p["legF"] = (8 + 10 * t, 4 + 26 * t); p["legB"] = (-6 - 4 * t, 10 + 10 * t)
    dead = anim == "dead" or (anim == "die" and ph > 0.7)
    if anim in ("die", "dead"):
        expr = "fear" if anim == "die" and ph < 0.5 else "sad"
    k = abs(p["rot"]) / 95.0
    _ell(ctx, -6 - 38 * k, 1, 30 + 38 * k, 5); _c(ctx, SHADOW, 0.30); ctx.fill()
    _ell(ctx, 2 - 30 * k, 0.5, 15 + 30 * k, 2.6); _c(ctx, SHADOW, 0.45); ctx.fill()
    if anim in ("die", "dead"):
        t = 1.0 if anim == "dead" else min(1.0, ph * 1.5)
        _sword(ctx, (30 + 18 * t, -60 + 58 * t - 30 * math.sin(math.pi * t)), 100 + 160 * t, kit)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10 - 14 * k, -2 * k); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -51 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 31 + breath * 0.4)
    neck = _pt(sh, 180 + lean, 6)
    headc = _pt(sh, 180 + lean, 14)
    nod = 1.2 * s2 if anim in ("walk", "run") else 0.3 * breath
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    pants = (0.28, 0.13, 0.10)

    def leg(lg, col):
        kn = _pt(hip, lg[0], 25); f = _pt(kn, lg[0] - lg[1], 24)
        _seg(ctx, hip, kn, 10, col); _seg(ctx, kn, f, 8.5, col)
        _seg(ctx, mix(kn, f, 0.45), f, 9, BOOT)
        _lpoly(ctx, [(f[0] - 4, f[1] - 4), (f[0] + 10, f[1] - 2), (f[0] + 11, f[1] + 2), (f[0] - 4, f[1] + 2)], BOOT, 1.0)

    def arm(a, col, cuff, rim=False):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 9, col); _seg(ctx, e, h, 8, col)
        if rim:
            _rim(ctx, (sh[0] + 3, sh[1] - 1), (e[0] + 3, e[1] - 1), 1.3, 0.45)
        _seg(ctx, _pt(h, a[0] + a[1] + 180, 4), _pt(h, a[0] + a[1] + 180, 2), 9, cuff, outline=False)
        _circle(ctx, h[0], h[1], 3.6, skin, lw=1)
        return h, a[0] + a[1]

    arm(p["armF"], shade(robe, 0.55), GOLD_D)
    leg(p["legB"], shade(pants, 0.7))
    leg(p["legF"], pants)
    swing = 0.18 * (p["legF"][0] + p["legB"][0]) / 2 + lean * 0.3 - wind
    hem = hip[1] + 33
    skirt = [(hip[0] - 12, hip[1] - 3), (hip[0] + 12, hip[1] - 3), (hip[0] + 17 + swing, hem - 2),
             (hip[0] - 18 + swing * 0.6 - wind, hem + 1)]
    _lpoly(ctx, skirt, shade(robe, 0.92), 1.6)
    _seg(ctx, (hip[0] - 18 + swing * 0.6 - wind, hem), (hip[0] + 17 + swing, hem - 2.5), 2.5, GOLD)
    _seg(ctx, (hip[0] + 6, hip[1]), (hip[0] + 9 + swing, hem - 2), 1, shade(robe, 0.55), outline=False)
    _rim(ctx, (hip[0] + 13, hip[1]), (hip[0] + 16 + swing, hem - 5), 1.2, 0.35)
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 11 * n[0], sh[1] + 11 * n[1]), (sh[0] - 11 * n[0], sh[1] - 11 * n[1])]
    _lpoly(ctx, torso, robe, 1.8)
    _rim(ctx, (sh[0] + 9.5 * n[0], sh[1] + 9.5 * n[1] + 1), (hip[0] + 9.5 * n[0], hip[1] + 9.5 * n[1] - 4))
    _seg(ctx, (sh[0] - 4 * n[0], sh[1] - 4 * n[1]), mix(sh, hip, 0.45), 2, GOLD, outline=False)
    _seg(ctx, (sh[0] + 6 * n[0], sh[1] + 6 * n[1]), mix(sh, hip, 0.45), 2, GOLD, outline=False)
    mid = mix(sh, hip, 0.42)
    _circle(ctx, mid[0] + 3, mid[1], 4.5, GOLD, lw=1)
    _circle(ctx, mid[0] + 3, mid[1], 2.2, GOLD_D, outline=False)
    _seg(ctx, (hip[0] - 11 * n[0], hip[1] - 3), (hip[0] + 11 * n[0], hip[1] - 3 + 11 * n[1] * 0.2), 4, GOLD)
    _circle(ctx, hip[0] + 5, hip[1] - 3, 2, (0.30, 0.65, 0.45), lw=0.8)
    _seg(ctx, sh, neck, 7, shade(skin, 0.75))
    ctx.save(); ctx.translate(headc[0], headc[1] + nod); ctx.rotate(math.radians(-lean * 0.6 + nod))
    ctx.translate(-0.6, -0.6); ctx.scale(0.98, 0.98)
    _head(ctx, kit, expr, mouth, ph, dead, wind)
    ctx.restore()
    _ell(ctx, sh[0] + 2, sh[1] + 3, 7, 5); _lit(ctx, GOLD, 1.2, 0.45, 0.35)
    hS, aS = arm(p["armB"], robe, GOLD, True)
    if anim not in ("die", "dead"):
        _sword(ctx, hS, aS, kit)
    if anim == "attack" and 0.38 < ph < 0.6:
        ctx.arc(sh[0], sh[1], 62, -2.4, 0.3)
        ctx.set_line_width(3); _c(ctx, (1, 0.97, 0.85), 0.55); ctx.stroke()
    ctx.restore()


# ------------------------------------------------------------ cận cảnh (3/4)
def _bust(ctx, kit, ph, expr, mouth):
    robe = mix(hex2rgb(kit.get("mau_ao", "#A1371B")), (0.69, 0.23, 0.18), 0.7)
    skin = hex2rgb(kit.get("mau_da", "#c68e5a"))
    br = 0.8 * math.sin(TAU * ph)
    tilt = {"angry": 5, "shout": -6, "sad": 10, "fear": -4, "determined": 3}.get(expr, 0)
    sh_up = {"fear": -3, "shout": -2, "sad": 3}.get(expr, 0)
    _path(ctx, [(-46, 50), (-60, 2 + br), (-30, -16), (-10, 0), (-10, 50)]); _c(ctx, SHADOW, 0.16); ctx.fill()
    _ell(ctx, -26, 0 + br + sh_up, 13, 9); _lit(ctx, shade(GOLD, 0.62), 1.6, 0.5, 0.1)
    _lpoly(ctx, [(-38, 48), (46, 48), (42, -2 + br + sh_up), (22, -14 + br), (-10, -14 + br),
                 (-34, -2 + br + sh_up)], robe, 2.2, 0.55)
    _rim(ctx, (43, 4 + br), (46, 46), 2.0, 0.4)
    # cổ dài hơn, có bóng cằm
    _lpoly(ctx, [(-1, -34 + br), (15, -34 + br), (13, 4), (1, 4)], shade(skin, 0.82), 1.5, 0.5)
    _path(ctx, [(-1, -30 + br), (15, -30 + br), (14, -22 + br), (0, -24 + br)]); _c(ctx, SHADOW, 0.3); ctx.fill()
    _seg(ctx, (-4, -13 + br), (20, 30), 5, GOLD)
    _seg(ctx, (20, -13 + br), (10, 12), 5, GOLD)
    _seg(ctx, (-30, 46), (38, 46), 7, GOLD)
    _circle(ctx, -8, 24, 6.5, GOLD, lw=1.5)
    _circle(ctx, -8, 24, 3.2, GOLD_D, outline=False)
    _ell(ctx, 34, 0 + br + sh_up, 14, 9); _lit(ctx, GOLD, 1.6, 0.4, 0.4)
    _seg(ctx, (24, 4 + br + sh_up), (43, 4 + br + sh_up), 1.2, GOLD_D, outline=False)
    _seg(ctx, (32, 40), (42, 24), 5, (0.35, 0.12, 0.08))
    _circle(ctx, 43, 22, 3, GOLD, lw=1)
    ctx.save(); ctx.translate(7, -58 + br * 0.5); ctx.rotate(math.radians(tilt)); ctx.scale(2.7, 2.7)
    _head(ctx, kit, expr, mouth, ph, False)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 đơn vị = 1,8 m.
       view="bust": nửa người, gốc ở giữa ngực, đầu cao khoảng 60 đơn vị."""
    ph = ph % 1.0
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        ctx.scale(META["height"], META["height"])
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
