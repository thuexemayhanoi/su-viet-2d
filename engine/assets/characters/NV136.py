# -*- coding: utf-8 -*-
"""NV136 - Lê Lợi (Bình Định Vương, 1416-1418): khăn vấn, áo vải xanh lục, râu ba chòm, kiếm Thuận Thiên."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV136", "ten": "Lê Lợi", "height": 1.0}

TAU = math.tau
HAIR = (0.08, 0.06, 0.05)
IRON = (0.80, 0.82, 0.86)
GOLD = (0.78, 0.62, 0.22)
SUN = (1.0, 0.94, 0.78)
BOUNCE = (0.62, 0.55, 0.42)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _grad(x0, x1, rgb, y0=0, y1=0):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    g.add_color_stop_rgb(0, *shade(rgb, 0.62))
    g.add_color_stop_rgb(0.55, *rgb)
    g.add_color_stop_rgb(1, *[min(1, v) for v in shade(rgb, 1.18)])
    return g


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _gpoly(ctx, pts, rgb, lw=2.0):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    _path(ctx, pts)
    ctx.set_source(_grad(min(xs), max(xs), rgb, max(ys), min(ys)))
    ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _limb(ctx, p, q, w, rgb):
    _seg(ctx, p, q, w, rgb)
    ctx.set_line_width(w * 0.35); _c(ctx, shade(rgb, 0.62))
    ctx.move_to(p[0] - w * 0.3, p[1] + 0.5); ctx.line_to(q[0] - w * 0.3, q[1] + 0.5); ctx.stroke()
    ctx.set_line_width(w * 0.18); _c(ctx, mix(rgb, SUN, 0.35))
    ctx.move_to(p[0] + w * 0.28, p[1]); ctx.line_to(q[0] + w * 0.28, q[1]); ctx.stroke()


def _ground_shadow(ctx, w=34, x=0):
    ctx.save(); ctx.translate(x - 6, 0); ctx.scale(1, 0.22)
    ctx.arc(0, 0, w, 0, TAU); ctx.restore()
    _c(ctx, (0.05, 0.04, 0.03), 0.30); ctx.fill()
    ctx.save(); ctx.translate(x - 3, 0); ctx.scale(1, 0.18)
    ctx.arc(0, 0, w * 0.55, 0, TAU); ctx.restore()
    _c(ctx, (0.05, 0.04, 0.03), 0.25); ctx.fill()        # bóng tiếp xúc đậm sát chân


def _sword(ctx, hand, ang, trim):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    tip = (hand[0] + d[0] * 44, hand[1] + d[1] * 44)
    g0 = (hand[0] + d[0] * 5, hand[1] + d[1] * 5)
    blade = [(g0[0] + n[0] * 1.8, g0[1] + n[1] * 1.8), (tip[0] - d[0] * 4 + n[0] * 1.6, tip[1] - d[1] * 4 + n[1] * 1.6),
             tip, (tip[0] - d[0] * 4 - n[0] * 1.6, tip[1] - d[1] * 4 - n[1] * 1.6), (g0[0] - n[0] * 1.8, g0[1] - n[1] * 1.8)]
    _poly(ctx, blade, IRON, lw=1.2)
    _seg(ctx, g0, (tip[0] - d[0] * 5, tip[1] - d[1] * 5), 0.7, (1, 1, 1), outline=False)
    _seg(ctx, (g0[0] - n[0] * 5, g0[1] - n[1] * 5), (g0[0] + n[0] * 5, g0[1] + n[1] * 5), 2.6, GOLD)
    back = (hand[0] - d[0] * 8, hand[1] - d[1] * 8)
    _seg(ctx, hand, back, 2.8, (0.30, 0.16, 0.08))
    _circle(ctx, back[0], back[1], 2.2, GOLD, lw=1)
    _seg(ctx, back, (back[0] - d[0] * 3 + n[0] * 4, back[1] - d[1] * 3 + n[1] * 4), 1, trim, outline=False)


BROWS = {"neutral": (0, 0), "angry": (-2.4, 3.2), "determined": (-1.2, 1.8), "sad": (2.0, -2.8),
         "shout": (-2.6, 3.4), "smile": (-1.2, -1.2), "fear": (-3.0, -3.6)}
EYE_H = {"neutral": 2.2, "angry": 1.2, "determined": 1.6, "sad": 1.5, "shout": 2.2, "smile": 0.9, "fear": 3.3}
MO = {"X": 0.0, "A": 7.0, "E": 3.0, "I": 1.2, "O": 5.4, "U": 3.4, "F": 0.9}
MW = {"X": 4.0, "A": 5.0, "E": 6.6, "I": 7.0, "O": 3.8, "U": 1.6, "F": 4.4}


def _eye(ctx, x, y, w, h, closed, smile, pup=0.0):
    if closed or h < 0.5:
        ctx.move_to(x - w / 2, y); ctx.curve_to(x - w / 4, y + 0.8, x + w / 4, y + 0.8, x + w / 2, y)
        ctx.set_line_width(0.9); _c(ctx, OUTLINE); ctx.stroke(); return
    if smile:
        ctx.move_to(x - w / 2, y + 0.4); ctx.curve_to(x - w / 4, y - 1.4, x + w / 4, y - 1.4, x + w / 2, y + 0.4)
        ctx.set_line_width(1.0); _c(ctx, OUTLINE); ctx.stroke(); return
    ctx.move_to(x - w / 2, y)
    ctx.curve_to(x - w / 4, y - h, x + w / 4, y - h, x + w / 2, y)
    ctx.curve_to(x + w / 4, y + h * 0.6, x - w / 4, y + h * 0.6, x - w / 2, y)
    _c(ctx, (0.95, 0.92, 0.86)); ctx.fill_preserve()
    ctx.set_line_width(0.7); _c(ctx, OUTLINE); ctx.stroke()
    r = min(h * 0.55, w * 0.3)
    _circle(ctx, x + w * 0.18 + pup, y - h * 0.15, r, (0.10, 0.06, 0.04), outline=False)
    _circle(ctx, x + w * 0.18 + pup + r * 0.35, y - h * 0.15 - r * 0.4, r * 0.3, (1, 1, 1), outline=False)
    ctx.move_to(x - w / 2, y - 0.1); ctx.curve_to(x - w / 4, y - h - 0.2, x + w / 4, y - h - 0.2, x + w / 2, y - 0.1)
    ctx.set_line_width(1.1); _c(ctx, OUTLINE); ctx.stroke()       # mí trên đậm
    ctx.move_to(x - w / 2, y - h * 0.9 - 0.6); ctx.curve_to(x, y - h - 1.4, x + w / 3, y - h - 1.2, x + w / 2, y - h * 0.5 - 0.6)
    ctx.set_line_width(0.5); _c(ctx, (0.35, 0.20, 0.14)); ctx.stroke()  # nếp mí, bóng hốc mắt


def _mouth(ctx, expr, mouth):
    mo, mw = MO.get(mouth, 0.0), MW.get(mouth, 4.0)
    if expr == "shout":
        mo, mw = max(mo, 7.0), max(mw, 5.0)
    cu = {"smile": -1.5, "sad": 1.5, "fear": 1.0, "angry": 1.0, "shout": 0.3}.get(expr, 0.0)
    cx, cy = 6.8, 6.4
    lip = (0.66, 0.30, 0.25)
    if mouth in ("O", "U") and expr != "shout":
        ox = 0.3 if mouth == "O" else 1.4
        if mouth == "U":                                         # môi chu ra trước
            _poly(ctx, [(cx + ox - 2.6, cy - 1.6), (cx + ox + 3.0, cy - 0.8), (cx + ox + 3.0, cy + 3.4),
                        (cx + ox - 2.6, cy + 3.8)], lip, lw=0.8)
        ctx.save(); ctx.translate(cx + ox, cy + mo * 0.4); ctx.scale(mw / 2 + 1.0, mo / 2 + 0.8)
        ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _c(ctx, lip); ctx.fill_preserve(); ctx.set_line_width(0.8); _c(ctx, OUTLINE); ctx.stroke()
        ctx.save(); ctx.translate(cx + ox, cy + mo * 0.4); ctx.scale(mw / 2, mo / 2)
        ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _c(ctx, (0.22, 0.05, 0.04)); ctx.fill()
        return mo
    l, r = (cx - mw / 2, cy + cu), (cx + mw / 2, cy + cu * 0.7)
    if mo < 0.3:
        ctx.move_to(*l); ctx.curve_to(cx - 0.5, cy - cu * 0.3, cx + 0.5, cy - cu * 0.3, *r)
        ctx.set_line_width(1.4); _c(ctx, (0.30, 0.12, 0.09)); ctx.stroke()
        _seg(ctx, (cx - 1.2, cy + 1.4), (cx + 1.2, cy + 1.4), 1.0, lip, outline=False)
        return 0.0

    def mpath():
        ctx.move_to(*l); ctx.curve_to(cx - 0.7, cy - 0.7, cx + 0.7, cy - 0.7, *r)
        ctx.curve_to(cx + 1.0, cy + mo + 0.4, cx - 1.0, cy + mo + 0.4, *l); ctx.close_path()
    mpath(); _c(ctx, (0.24, 0.06, 0.04)); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    th = {"I": 3.0, "E": 2.0}.get(mouth, 1.6)
    ctx.rectangle(cx - mw, cy - 1.2, mw * 2, th); _c(ctx, (0.97, 0.95, 0.88)); ctx.fill()
    if mouth == "I":
        ctx.rectangle(cx - mw, cy + mo - 0.6, mw * 2, 1.4); ctx.fill()
    if mouth == "A" or expr == "shout":
        _circle(ctx, cx, cy + mo + 0.8, mo * 0.42, (0.80, 0.36, 0.34), outline=False)
    ctx.restore()
    mpath(); ctx.set_line_width(0.9); _c(ctx, OUTLINE); ctx.stroke()
    if mouth == "F":
        _seg(ctx, (cx - 2.2, cy + 1.1), (cx + 2.4, cy + 1.0), 1.8, lip, outline=False)
    return mo


def _head(ctx, kit, expr="neutral", mouth="X", closed=False, sw=0.0):
    skin = hex2rgb(kit.get("mau_da", "#b07a4f"))
    wrap = shade(hex2rgb(kit.get("mau_co", "#1b5e20")), 0.85)
    _poly(ctx, [(-12, -5), (-17 - sw * 5, 2 + abs(sw) * 2), (-14 - sw * 4, 3.5), (-11, -4)], shade(wrap, 0.6), lw=1)
    _poly(ctx, [(-9.5, -3), (-10.5, 3), (-7, 6), (-5, 0)], HAIR, lw=1)
    mo0 = MO.get(mouth, 0.0) if not (expr == "shout") else 7.0
    jaw = mo0 * 0.55

    def path():
        ctx.move_to(-9.5, -2); ctx.curve_to(-10, -13, 9, -14, 10, -3)
        ctx.curve_to(11, 1, 10.5, 4, 10, 7); ctx.curve_to(9, 11 + jaw, 4, 12.5 + jaw, 1, 10.5 + jaw * 0.6)
        ctx.curve_to(-4, 9, -9, 6, -9.5, -2); ctx.close_path()
    path(); ctx.set_source(_grad(-10, 10, skin)); ctx.fill_preserve()
    ctx.set_line_width(1.3); _c(ctx, OUTLINE); ctx.stroke()
    ctx.save(); path(); ctx.clip()
    _circle(ctx, -12, 1, 9.5, shade(skin, 0.55), outline=False)
    ctx.move_to(-8.6, -4); ctx.curve_to(-9.6, 1, -8, 5, -5, 8)
    ctx.set_line_width(1.2); _c(ctx, mix(shade(skin, 0.6), BOUNCE, 0.5)); ctx.stroke()   # phản xạ phía tối
    _poly(ctx, [(-10, -6), (11, -7), (11, -3.0), (3, -4.2), (-10, -2.3)], shade(skin, 0.68), outline=False)
    _poly(ctx, [(1, 8.5 + jaw * 0.6), (9.5, 7.5 + jaw), (9, 14 + jaw), (0, 14)], shade(skin, 0.75), outline=False)
    ctx.move_to(10.6, -2); ctx.curve_to(11.4, 2, 10.8, 5, 10.2, 7.5)
    ctx.set_line_width(1.1); _c(ctx, mix(skin, SUN, 0.6)); ctx.stroke()
    ctx.restore()
    _circle(ctx, 7.2, 2.8, 1.7, mix(skin, (0.85, 0.45, 0.35), 0.3), outline=False)
    # tai: vành tai + hõm trong
    ctx.save(); ctx.translate(-3.4, 1.4); ctx.scale(1.0, 1.4)
    ctx.arc(0, 0, 1.9, 0, TAU); ctx.restore()
    _c(ctx, shade(skin, 0.88)); ctx.fill_preserve(); ctx.set_line_width(0.8); _c(ctx, OUTLINE); ctx.stroke()
    ctx.move_to(-2.6, -0.8); ctx.curve_to(-4.2, -0.4, -4.2, 2.8, -2.8, 3.2)
    ctx.set_line_width(0.6); _c(ctx, shade(skin, 0.5)); ctx.stroke()
    bl, br = BROWS.get(expr, (0, 0))
    eh = EYE_H.get(expr, 2.2)
    _eye(ctx, 4.0, -0.6, 4.2, eh, closed, expr == "smile")
    _eye(ctx, 9.0, -0.6, 2.0, eh * 0.9, closed, expr == "smile", -0.2)
    for (x0, x1, y0, y1, w) in ((1.7, 6.4, -4.0 + bl, -4.2 + br, 2.4), (7.9, 10.1, -4.2 + br, -4.0 + br * 0.5, 1.9)):
        _seg(ctx, (x0, y0), (x1, y1), w, HAIR, outline=False)
    if expr in ("angry", "shout", "determined"):
        _seg(ctx, (6.9, -3.2), (7.2, -1.4), 0.7, shade(skin, 0.5), outline=False)
    if expr in ("sad", "fear"):
        _seg(ctx, (3.0, -5.6), (6.5, -5.4), 0.6, shade(skin, 0.5), outline=False)
    _poly(ctx, [(9.6, -0.6), (11.8, 3.4), (9.2, 3.9)], shade(skin, 0.95), lw=0.8)
    _seg(ctx, (9.4, 3.8), (8.6, 3.6), 0.6, shade(skin, 0.55), outline=False)
    _mouth(ctx, expr, mouth)
    for (a, b, c) in (((7.4, 4.6), (4.0, 5.2), (3.4, 8.6 + jaw)), ((8.6, 4.6), (11.6, 5.4), (11.4, 8.8 + jaw))):
        ctx.move_to(*a); ctx.curve_to(b[0], b[1], b[0] - 0.2, b[1] + 1.5, *c)
        ctx.set_line_width(1.2); _c(ctx, HAIR); ctx.stroke()
    bs = sw * 1.8
    by = 10.6 + jaw * 1.25
    _poly(ctx, [(5.4, by), (8.6, by), (7.4 - bs * 0.5, by + 5), (6.0 - bs, by + 9.5), (5.2 - bs * 0.5, by + 4)], HAIR, lw=0.6)
    _seg(ctx, (6.4, by + 1), (6.0 - bs, by + 7), 0.4, (0.32, 0.27, 0.24), outline=False)
    wp = [(-10.4, -1.0), (-11.2, -7), (-6, -12.8), (2, -14), (8.2, -11.6), (10.8, -5.6), (9.6, -4.0),
          (3, -5.8), (-4, -4.6)]
    _gpoly(ctx, wp, wrap, lw=1.3)
    for k in (0.35, 0.65):
        ctx.move_to(-10.6, -2 - k * 7); ctx.curve_to(-4, -5 - k * 7, 3, -6 - k * 6, 10, -5 - k * 6)
        ctx.set_line_width(0.6); _c(ctx, shade(wrap, 0.6)); ctx.stroke()
    ctx.move_to(-5, -12.4); ctx.curve_to(0, -13.6, 5, -12.8, 8, -11)
    ctx.set_line_width(0.9); _c(ctx, shade(wrap, 1.4)); ctx.stroke()
    _circle(ctx, -11, -6, 2.4, shade(wrap, 0.8), lw=1)


def _full(ctx, kit, anim, ph, expr, mouth):
    p = pose(anim, ph, "slash")
    cloth = hex2rgb(kit.get("mau_ao", "#2e7d32"))
    trim = hex2rgb(kit.get("mau_vien", "#a5d6a7"))
    skin = hex2rgb(kit.get("mau_da", "#b07a4f"))
    belt = hex2rgb(kit.get("mau_giap", "#4e342e"))
    pants = (0.20, 0.17, 0.13)
    s = math.sin(TAU * ph)
    if anim == "idle":
        p["armB"] = (18, -2); p["armF"] = (8 + 3 * s, 25)
    elif anim in ("walk", "run"):
        k = 1.0 if anim == "run" else 0.6
        p["armB"] = (20 - 22 * s * k, 30 if anim == "run" else 8)
        p["armF"] = (10 + 28 * s * k, 30 + 40 * k)
    if anim in ("die", "dead"):
        _ground_shadow(ctx, 30 + 30 * (1.0 if anim == "dead" else min(1, ph * 1.3)), -40 if anim == "dead" else -20 * ph)
    else:
        _ground_shadow(ctx, 30 if anim != "run" else 26 + 4 * abs(s))
    sp = {"walk": 0.8, "run": 1.4, "attack": 1.0}.get(anim, 0.25)
    sw = sp * math.sin(TAU * ph - 0.8)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    nod = 1.2 * abs(s) if anim in ("walk", "run") else 0.0
    head = _pt(sh, 180 + lean, 13 - nod)

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _limb(ctx, sh, e, 9, col); _limb(ctx, e, h, 8, col)
        _seg(ctx, _pt(e, a[0] + a[1], 11), _pt(e, a[0] + a[1], 13), 8, trim, outline=False)
        _circle(ctx, h[0], h[1], 3.4, skin, lw=1)
        return h, a[0] + a[1]

    def leg(lg, col):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _limb(ctx, hip, k, 9, col); _limb(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.30, 0.20, 0.10), lw=1)
        return k

    hB, aB = arm(p["armB"], shade(cloth, 0.72))
    if anim != "dead":
        _sword(ctx, hB, aB, trim)
    kB = leg(p["legB"], shade(pants, 0.8))
    kF = leg(p["legF"], pants)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    hemF = max(kB[0], kF[0]) + 8 - sw * 3; hemB = min(kB[0], kF[0]) - 9 - sw * 5
    robe = [(sh[0] - 10 * n[0], sh[1] - 10 * n[1]), (sh[0] + 10 * n[0], sh[1] + 10 * n[1]),
            (hip[0] + 12, hip[1]), (hemF, hip[1] + 27 - abs(sw)), (hemB, hip[1] + 28 - abs(sw) * 2), (hip[0] - 13, hip[1])]
    _gpoly(ctx, robe, cloth)
    ctx.save(); _path(ctx, robe); ctx.clip()
    _poly(ctx, [(hip[0] - 13, hip[1]), (hip[0] - 5, hip[1] + 2), (hemB + 6, hip[1] + 30), (hemB - 4, hip[1] + 30)],
          shade(cloth, 0.6), outline=False)
    _poly(ctx, [(hemB - 5, hip[1] + 23), (hemF + 5, hip[1] + 22), (hemF + 5, hip[1] + 32), (hemB - 5, hip[1] + 32)],
          shade(cloth, 0.7), outline=False)
    _poly(ctx, [(sh[0] - 12, sh[1] - 2), (sh[0] + 2, sh[1]), (sh[0] - 4, sh[1] + 14), (sh[0] - 12, sh[1] + 12)],
          shade(cloth, 0.68), outline=False)
    ctx.restore()
    ctx.move_to(sh[0] + 10 * n[0] - 1, sh[1] + 10 * n[1] + 1); ctx.line_to(hip[0] + 11, hip[1])
    ctx.line_to(hemF - 1, hip[1] + 26 - abs(sw))
    ctx.set_line_width(1.4); _c(ctx, mix(cloth, SUN, 0.5)); ctx.stroke()
    _seg(ctx, (sh[0] - 3 * n[0], sh[1] - 3 * n[1]), (hip[0] + 8, hip[1] - 4), 2.2, trim, outline=False)
    _seg(ctx, (hip[0] - 1, hip[1] + 4), ((hemF + hemB) / 2 + 2 - sw * 2, hip[1] + 27), 1, shade(cloth, 0.6), outline=False)
    _seg(ctx, (hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), 4, belt)
    _poly(ctx, [(hip[0] + 4, hip[1] - 2), (hip[0] + 7 - sw * 3, hip[1] + 11), (hip[0] + 2 - sw * 3, hip[1] + 11)], belt, lw=1)
    _seg(ctx, (sh[0] + 1, sh[1] + 2), (sh[0] + 1, sh[1] + 8), 7, skin, outline=False)
    _seg(ctx, (sh[0] - 1, sh[1] + 1), (sh[0] + 3, sh[1] + 1), 3, shade(skin, 0.55), outline=False)
    _seg(ctx, (sh[0] - 2, sh[1] - 1), (sh[0] - 2, sh[1] - 4), 3, shade(skin, 0.5), outline=False)  # bóng cằm lên cổ
    closed = anim == "dead" or (anim == "die" and ph > 0.6) or (anim == "idle" and 0.46 < ph < 0.52)
    ex = "fear" if anim == "die" else ("shout" if anim == "attack" and 0.3 < ph < 0.65 else expr)
    if anim in ("run", "attack") and ex == "neutral":
        ex = "determined"
    mo = "A" if ex == "shout" else ("X" if anim == "dead" else mouth)
    ctx.save(); ctx.translate(head[0], head[1]); ctx.rotate(math.radians(lean * 0.5 + nod * 2)); ctx.scale(0.95, 0.95)
    _head(ctx, kit, ex, mo, closed, sw)
    ctx.restore()
    arm(p["armF"], cloth)
    ctx.restore()


def _bust(ctx, kit, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#2e7d32"))
    trim = hex2rgb(kit.get("mau_vien", "#a5d6a7"))
    skin = hex2rgb(kit.get("mau_da", "#b07a4f"))
    belt = hex2rgb(kit.get("mau_giap", "#4e342e"))
    br = math.sin(TAU * ph) * 1.0
    tilt = {"sad": 7, "fear": -6, "shout": -7, "angry": 4, "determined": 2}.get(expr, 0) + 1.2 * math.sin(TAU * ph)
    hs = 0.6 if expr in ("fear", "shout") else 0.0
    body = [(-44, 42), (-40, -6 - hs * 4 + br), (-16, -16 + br), (20, -16 + br), (44, -4 - hs * 4 + br), (48, 42)]
    _gpoly(ctx, body, cloth, lw=2.5)
    ctx.save(); _path(ctx, body); ctx.clip()
    _poly(ctx, [(-48, 42), (-42, -10), (-20, 10), (-24, 42)], shade(cloth, 0.6), outline=False)
    _poly(ctx, [(-16, -16 + br), (20, -16 + br), (12, -2 + br), (-12, 0 + br)], shade(cloth, 0.66), outline=False)
    _seg(ctx, (-46, 30), (50, 30), 9, belt)
    ctx.restore()
    ctx.move_to(21, -15 + br); ctx.line_to(43, -4 - hs * 4 + br); ctx.line_to(47, 26)
    ctx.set_line_width(1.8); _c(ctx, mix(cloth, SUN, 0.5)); ctx.stroke()
    _seg(ctx, (-44, 30), (48, 30), 1.2, OUTLINE, outline=False)
    _gpoly(ctx, [(-6, -30 + br), (12, -30 + br), (14, -12 + br), (-8, -12 + br)], skin, lw=1.5)
    _poly(ctx, [(-6, -30 + br), (12, -30 + br), (13, -20 + br), (-7, -17 + br)], shade(skin, 0.5), outline=False)
    _seg(ctx, (-16, -16 + br), (14, 26), 5, trim)
    _seg(ctx, (20, -16 + br), (2, 4), 5, shade(trim, 0.9))
    if expr in ("angry", "determined", "shout"):
        _seg(ctx, (20, 18), (24, 46), 5, (0.22, 0.12, 0.06))
        _seg(ctx, (19, -6 + br), (20, 16), 3.2, (0.30, 0.16, 0.08))
        _seg(ctx, (13, 16), (27, 16), 3, GOLD)
        _circle(ctx, 19, -8 + br, 2.6, GOLD, lw=1)
        _limb(ctx, (40, -4 + br), (44, 20), 13, cloth)
        _limb(ctx, (44, 20), (24, 6 + br), 11, cloth)
        _seg(ctx, (28, 8 + br), (26, 7 + br), 11, trim, outline=False)
        _circle(ctx, 20, 5 + br, 5.5, skin, lw=1.3)
        for k in range(3):
            _seg(ctx, (16, 2.5 + k * 2.2 + br), (22, 2.5 + k * 2.2 + br), 0.6, shade(skin, 0.6), outline=False)
    elif expr == "fear":
        _limb(ctx, (40, -4 + br), (46, 20), 13, cloth)
        _limb(ctx, (46, 20), (34, 2), 11, cloth)
        _seg(ctx, (37, 6), (36, 5), 11, trim, outline=False)
        _poly(ctx, [(30, 2), (28, -10), (32, -11), (36, -2)], skin, lw=1.2)
        for k in range(3):
            _seg(ctx, (28.5 + k * 2, -9), (29.5 + k * 2, -3), 0.5, shade(skin, 0.6), outline=False)
    ctx.save(); ctx.translate(2, -44 + br - hs * 3); ctx.rotate(math.radians(tilt)); ctx.scale(2.05, 2.05)
    _head(ctx, kit, expr, mouth, 0.47 < ph < 0.52, 0.3 * math.sin(TAU * ph))
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
       anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
       view="bust": cận cảnh nửa người, gốc ở giữa ngực, đầu cao khoảng 60 đơn vị.
       expr: neutral | angry | determined | sad | shout | smile | fear
       mouth: X (m, b, p) | A (a, ă, â) | E (e, ê) | I (i, y) | O (o, ô, ơ) | U (u, ư) | F (ph, v)."""
    kit = kit or {}
    ph = (ph or 0.0) % 1.0
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
