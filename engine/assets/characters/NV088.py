# -*- coding: utf-8 -*-
"""NV088 - Trần Thủ Độ, Thái sư (1257-1258). Già, mắt sắc, áo tím thẫm."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV088", "ten": "Trần Thủ Độ", "height": 0.97}
TAU = math.tau
ROBE = hex2rgb("#4A235A")
ROBE_D = shade(ROBE, 0.55)
ROBE_L = mix(ROBE, (0.85, 0.70, 0.95), 0.30)
CAP = (0.07, 0.06, 0.07)
HAIR = (0.82, 0.81, 0.78)
HAIR_D = (0.55, 0.54, 0.52)
INNER = (0.93, 0.90, 0.82)
BELT = (0.16, 0.10, 0.08)
WARM = (1.0, 0.92, 0.75)
LIP = (0.42, 0.14, 0.12)
EXPR = {"neutral": (0.8, 0.70, -0.3), "angry": (4.8, 0.45, -2.4), "determined": (2.6, 0.60, -0.6),
        "sad": (-3.4, 0.48, -2.0), "shout": (4.6, 1.05, -1.0), "smile": (-0.6, 0.38, 2.8),
        "fear": (-3.8, 1.2, -1.4)}
MOUTHS = {"X": (4.4, 0.0, 0), "A": (4.8, 5.0, 0), "E": (5.6, 2.8, 0), "I": (6.0, 1.5, 0),
          "O": (3.4, 4.2, 1), "U": (2.4, 2.8, 1), "F": (4.4, 1.2, 0)}


def _rgba(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _ell(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1.0, 0, TAU); ctx.restore()


def _shadow(ctx, w, a=0.32):
    for k, al in ((1.0, 0.35), (0.7, 0.5), (0.4, 0.8)):
        _ell(ctx, 4, 0, w * k, w * k * 0.2); _rgba(ctx, (0.05, 0.03, 0.05), a * al); ctx.fill()


def _head(ctx, kit, x, y, k, expr="neutral", mouth="X", ph=0.0, closed=False):
    skin = mix(hex2rgb(kit.get("mau_da", "#C68E5A")), (0.78, 0.68, 0.60), 0.18)
    skin_d = shade(skin, 0.68)
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    brow, lid, curve = EXPR.get(expr, EXPR["neutral"])
    if expr == "shout" and mouth in ("X", "F", "U"):
        mouth = "A"
    mw, mh, rnd = MOUTHS.get(mouth, MOUTHS["X"])
    if expr == "shout":
        mw, mh = 5.2, 6.0
    jaw = mh * 0.45
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k)
    lw = 1.6
    sw = 1.5 * math.sin(TAU * ph)
    for dx, L in ((-9, 17), (-7, 14)):
        _poly(ctx, [(dx, -4), (dx + 2.4, -4), (dx - 2 + sw, L), (dx - 4.4 + sw, L - 1)], CAP, lw=1.0)
    _poly(ctx, [(-6, 2), (2, 9), (1, 14), (-5, 14)], skin_d, lw=lw)
    face = [(-8.5, -6), (-2, -10.5), (6, -9.5), (9.5, -4), (10.5, 0), (13.0, 3.4), (10.4, 4.8),
            (10.8, 8.0 + jaw * 0.6), (8.6, 12.0 + jaw), (2.5, 12.6 + jaw), (-4, 9.5), (-8.8, 3)]
    _path(ctx, face); _rgba(ctx, skin); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    _path(ctx, [(-12, -12), (2.0, -12), (0.5, 4), (3.5, 16), (-12, 16)]); _rgba(ctx, skin_d); ctx.fill()
    _rgba(ctx, skin_d, 0.45); _ell(ctx, 4.5, 4.5, 2.6, 3.2); ctx.fill()
    _circle(ctx, 8.6, -3, 3.0, mix(skin, WARM, 0.5), outline=False)
    _circle(ctx, 7.8, 2.8, 1.6, mix(skin, WARM, 0.35), outline=False)
    _rgba(ctx, skin_d, 0.6); _ell(ctx, 6, 12.5 + jaw, 5, 2.4); ctx.fill()
    _rgba(ctx, shade(skin, 0.5), 0.55); _ell(ctx, 9.2, -1.6, 2.4, 1.2); ctx.fill()
    ctx.restore()
    _path(ctx, face); ctx.set_line_width(lw); _rgba(ctx, OUTLINE); ctx.stroke()
    _ell(ctx, -2.5, 1.5, 2.3, 3.0)
    _rgba(ctx, mix(skin, skin_d, 0.5)); ctx.fill_preserve(); ctx.set_line_width(1.1); _rgba(ctx, OUTLINE); ctx.stroke()
    # tóc mai bạc: mép răng cưa, có nét tóc
    _poly(ctx, [(-8.5, -6), (-3, -6.5), (-1.5, -2), (-3, 1), (-2.5, 3.5), (-4.5, 5.5), (-6, 3.5), (-8.8, 3)], HAIR, lw=1.0)
    ctx.set_line_width(0.5); _rgba(ctx, HAIR_D)
    for i in range(4):
        ctx.move_to(-7.6 + i * 1.4, -5.5); ctx.curve_to(-7 + i * 1.3, -2, -7.6 + i * 1.2, 1, -6.8 + i * 1.1, 3.5); ctx.stroke()
    _poly(ctx, [(-10.5, -4), (-9.5, -10), (-3, -14), (5, -14), (10, -10.5), (10.2, -6.5), (-3, -5.5)], CAP, lw=lw)
    _poly(ctx, [(-8, -11.5), (-6, -16.5), (2, -18), (4, -13.5)], shade(CAP, 1.6), lw=1.2)
    _seg(ctx, (-9.5, -6.2), (10.1, -7.6), 1.3, trim, outline=False)
    ctx.move_to(-3, -15); ctx.curve_to(1, -17, 5, -15, 8, -11)
    ctx.set_line_width(0.9); _rgba(ctx, (0.48, 0.44, 0.52)); ctx.stroke()
    _circle(ctx, -10.5, -4.5, 1.6, CAP, lw=0.8)
    ctx.set_line_width(0.45); _rgba(ctx, shade(skin, 0.58))
    for i in range(2):
        yy = -5.0 + i * 1.1 - 0.25 * max(0, -brow)
        ctx.move_to(3, yy); ctx.curve_to(5, yy - 0.6, 7, yy - 0.6, 8.6, yy + 0.2); ctx.stroke()
    blink = closed or (expr not in ("fear", "shout") and (ph * 4.0) % 1.0 > 0.95)
    for ex, sc in ((7.4, 1.0), (3.0, 0.72)):
        ey, w = -0.6, 2.5 * sc
        if blink:
            ctx.move_to(ex - w, ey + 0.4); ctx.curve_to(ex - w * 0.3, ey + 1.3, ex + w * 0.3, ey + 1.3, ex + w, ey + 0.2)
            ctx.set_line_width(0.9); _rgba(ctx, OUTLINE); ctx.stroke()
        else:
            h = 2.1 * lid
            ctx.move_to(ex - w, ey + 0.2)
            ctx.curve_to(ex - w * 0.4, ey - h, ex + w * 0.5, ey - h, ex + w, ey - 0.4)
            ctx.curve_to(ex + w * 0.3, ey + h * 0.6, ex - w * 0.4, ey + h * 0.7, ex - w, ey + 0.2)
            _rgba(ctx, (0.97, 0.94, 0.86)); ctx.fill_preserve()
            ctx.save(); ctx.clip()
            ir = (0.8 if expr == "fear" else 1.25) * sc
            _circle(ctx, ex + 0.6 * sc, ey - 0.1, ir, (0.22, 0.13, 0.07), outline=False)
            _circle(ctx, ex + 0.6 * sc, ey - 0.1, ir * 0.55, (0.02, 0.01, 0.01), outline=False)
            _circle(ctx, ex + 1.0 * sc, ey - 0.6, 0.38 * sc, (1, 1, 1), outline=False)
            ctx.restore()
            ctx.move_to(ex - w, ey + 0.2); ctx.curve_to(ex - w * 0.4, ey - h, ex + w * 0.5, ey - h, ex + w, ey - 0.4)
            ctx.set_line_width(1.2); _rgba(ctx, OUTLINE); ctx.stroke()
        ctx.set_line_width(0.45); _rgba(ctx, shade(skin, 0.58))
        ctx.move_to(ex - w * 0.8, ey + 1.7); ctx.curve_to(ex, ey + 2.5, ex + w * 0.6, ey + 2.1, ex + w, ey + 1.4); ctx.stroke()
        if sc == 1.0:
            for d in (-0.6, 0.5):
                ctx.move_to(ex + w + 0.3, ey + d * 0.5); ctx.line_to(ex + w + 1.6, ey + d * 1.6); ctx.stroke()
        inner_x = ex - w * 1.1 if ex > 5 else ex + w * 1.2
        outer_x = ex + w * 1.3 if ex > 5 else ex - w * 1.1
        base = ey - 2.8 - 0.4 * (lid - 0.7) * 3
        pin = (inner_x, base + 0.55 * brow * sc)
        pout = (outer_x, base - 0.25 * brow * sc - (0.6 if expr == "smile" else 0))
        _seg(ctx, pin, pout, 2.1 * sc + 0.4, HAIR, outline=False)
        ctx.set_line_width(0.7); _rgba(ctx, OUTLINE); ctx.move_to(*pin); ctx.line_to(*pout); ctx.stroke()
    if brow > 1.5:
        ctx.set_line_width(0.6); _rgba(ctx, shade(skin, 0.5))
        ctx.move_to(4.8, -4.0); ctx.line_to(5.2, -1.6); ctx.stroke()
        ctx.move_to(5.6, -3.8); ctx.line_to(5.8, -2.0); ctx.stroke()
    elif brow < -1.5:
        ctx.set_line_width(0.5); _rgba(ctx, shade(skin, 0.5))
        ctx.move_to(4, -5.8); ctx.curve_to(5, -6.6, 6.4, -6.6, 7.2, -5.8); ctx.stroke()
    _poly(ctx, [(9.6, -1.0), (13.0, 3.4), (10.4, 4.8), (9.2, 3.8)], mix(skin, skin_d, 0.25), lw=1.0)
    _circle(ctx, 11.9, 2.3, 0.65, mix(skin, WARM, 0.65), outline=False)
    ctx.set_line_width(0.6); _rgba(ctx, shade(skin, 0.52))
    ctx.move_to(9.2, 4.6); ctx.curve_to(8.0, 6.2, 7.0 - curve * 0.3, 7.8, 6.6 - curve * 0.4, 9.2 + jaw * 0.5); ctx.stroke()
    mx, my = 8.2, 8.0
    cy = my + mh * 0.35
    if mh < 0.3:
        ctx.move_to(mx - mw * 0.55, my - curve * 0.45)
        ctx.curve_to(mx - mw * 0.2, my + 0.3 + curve * 0.2, mx + mw * 0.2, my + 0.3 + curve * 0.2, mx + mw * 0.5, my - curve * 0.45)
        ctx.set_line_width(1.2); _rgba(ctx, LIP); ctx.stroke()
    else:
        _ell(ctx, mx, cy, mw / 2.0, mh / 2.0)
        _rgba(ctx, (0.22, 0.05, 0.05)); ctx.fill_preserve()
        ctx.save(); ctx.clip()
        if not rnd:
            ctx.rectangle(mx - mw, cy - mh / 2.0 - 0.1, mw * 2, 1.0); _rgba(ctx, (0.94, 0.90, 0.80)); ctx.fill()
        if mh > 2.5:
            _ell(ctx, mx, cy + mh * 0.42, mw * 0.4, mh * 0.25); _rgba(ctx, (0.75, 0.32, 0.32)); ctx.fill()
        ctx.restore()
        _ell(ctx, mx, cy, mw / 2.0, mh / 2.0)
        ctx.set_line_width(1.3 if rnd else 1.0); _rgba(ctx, LIP); ctx.stroke()
        if mouth == "F":
            _seg(ctx, (mx - mw * 0.45, cy + 0.4), (mx + mw * 0.45, cy + 0.4), 1.0, (0.60, 0.32, 0.28), outline=False)
    # râu mép gọn, nằm trên môi
    for sgn in (-1, 1):
        ex2 = my + 1.6 - curve * 0.5
        ctx.move_to(mx + 0.2, my - 2.4)
        ctx.curve_to(mx + sgn * 2.2, my - 2.8, mx + sgn * 3.2, my - 1.6, mx + sgn * 3.6 - 0.4, ex2)
        ctx.curve_to(mx + sgn * 2.6, my - 1.2, mx + sgn * 1.4, my - 1.8, mx + 0.2, my - 1.6)
        ctx.close_path(); _rgba(ctx, HAIR); ctx.fill_preserve(); ctx.set_line_width(0.5); _rgba(ctx, HAIR_D); ctx.stroke()
    swy = 0.8 * math.sin(TAU * ph)
    by = my + 2.4 + mh * 0.8
    bt = [(mx - 2.4, by), (mx + 2.0, by - 0.2), (mx + 1.0 + swy, by + 6.6),
          (mx - 1.0 + swy * 1.5, by + 12.6), (mx - 2.2 + swy, by + 6.6)]
    _poly(ctx, bt, HAIR, lw=0.8)
    ctx.set_line_width(0.45); _rgba(ctx, HAIR_D)
    for d in (-1.0, 0.2):
        ctx.move_to(mx + d, by + 1.1); ctx.line_to(mx + d * 0.6 + swy, by + 9.6); ctx.stroke()
    ctx.restore()


def _pose(anim, ph):
    s = math.sin(TAU * ph)
    p = dict(lean=2, bob=0.0, fF=6, fB=-6, armF=(25, 55), armB=(-30, 70), rot=0.0, head=0.0, open=0.0)
    if anim == "idle":
        p["bob"] = 0.6 * s; p["head"] = 1.5 * math.sin(TAU * ph * 0.5)
        p["armF"] = (28 + 3 * s, 75); p["armB"] = (-35, 85)
    elif anim in ("walk", "run"):
        run = anim == "run"
        amp = 24 if run else 16
        p["fF"] = amp * s; p["fB"] = -amp * s
        p["bob"] = (3.0 if run else 1.8) * abs(math.cos(TAU * ph))
        p["lean"] = (11 if run else 5) + 1.5 * abs(s)
        p["head"] = -1.5 * abs(s)
        p["armF"] = (12 - (30 if run else 16) * s, 45 if run else 30)
        p["armB"] = (-35, 85) if not run else (10 + 30 * s, 50)
        p["open"] = 1.0 if run else 0.7
    elif anim == "attack":
        k = math.sin(math.pi * min(1.0, ph / 0.45)) if ph < 0.45 else max(0.0, 1 - (ph - 0.45) / 0.55) * 0.9
        k = max(k, 0.5)
        p["fF"] = 12; p["fB"] = -8; p["lean"] = 3 + 10 * k
        p["armF"] = (40 + 52 * k, 30 - 32 * k); p["armB"] = (-35, 85); p["head"] = 4 * k
        p["open"] = 0.5; p["bob"] = -1.5 * k
    elif anim == "die":
        t = min(1.0, ph * 1.25)
        p["rot"] = -90 * t * t; p["armF"] = (40 + 80 * t, 20); p["armB"] = (60 * t, 20)
        p["fF"] = 10 * t; p["head"] = -6 * t
    elif anim == "dead":
        p["rot"] = -90; p["armF"] = (120, 20); p["armB"] = (70, 15); p["fF"] = 10; p["head"] = -6
    return p


def _sleeve(ctx, sh, a1, a2, col, skin, front):
    e = _pt(sh, a1, 15); h = _pt(e, a1 + a2, 14)
    _seg(ctx, sh, e, 11, col); _seg(ctx, e, h, 10, col)
    v = (h[0] - e[0], h[1] - e[1]); L = math.hypot(*v) or 1
    n = (-v[1] / L, v[0] / L)
    cuff = [(e[0] + n[0] * 3, e[1] + n[1] * 3), (h[0] + n[0] * 5, h[1] + n[1] * 5),
            (h[0] - n[0] * 5, h[1] + 9), (e[0] - n[0] * 2, e[1] + 7)]
    _poly(ctx, cuff, col, lw=1.5)
    _seg(ctx, (h[0] + n[0] * 5, h[1] + n[1] * 5), (h[0] - n[0] * 5, h[1] + 9), 1.6, ROBE_L if front else ROBE, outline=False)
    _circle(ctx, h[0] + v[0] / L * 3, h[1] + v[1] / L * 3, 3.4, skin, lw=1.2)
    return h


def _full(ctx, kit, anim, ph, expr, mouth):
    p = _pose(anim, ph)
    skin = mix(hex2rgb(kit.get("mau_da", "#C68E5A")), (0.78, 0.68, 0.60), 0.18)
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    if anim in ("dead", "die"):
        t = 1.0 if anim == "dead" else min(1.0, ph * 1.25)
        ctx.save(); ctx.translate(-30 * t, 0); ctx.scale(1.0 + 1.4 * t, 1.0); _shadow(ctx, 26, 0.45); ctx.restore()
    else:
        _shadow(ctx, 26 + 4 * abs(p["fF"]) / 10.0, 0.45)
    ctx.save()
    if p["rot"]:
        r = p["rot"] / -90.0
        # nâng thân trước khi xoay để lưng áo nằm trên mặt đất
        ctx.translate(-8, -18 * r); ctx.rotate(math.radians(p["rot"]))
    lean = p["lean"]
    hip = (0, -50 - p["bob"])
    sh = _pt(hip, 180 + lean, 30)
    neck = _pt(sh, 180 + lean, 6)
    head = _pt(sh, 180 + lean + p["head"], 14)
    lift = lambda v: -3 - 6 * max(0.0, v) / 20.0
    fF = (p["fF"] * 1.3 + 4, lift(p["fF"])); fB = (p["fB"] * 1.3 - 2, lift(p["fB"]))
    _sleeve(ctx, (sh[0] - 3, sh[1] + 2), p["armB"][0], p["armB"][1], ROBE_D, shade(skin, 0.75), False)
    for f, col in ((fB, (0.10, 0.08, 0.08)), (fF, (0.18, 0.14, 0.14))):
        _poly(ctx, [(f[0] - 5, f[1] - 3), (f[0] + 7, f[1] - 3), (f[0] + 10, f[1] - 6), (f[0] + 9, f[1] + 3), (f[0] - 5, f[1] + 3)], col, lw=1.2)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    hemL = min(fB[0], fF[0]) - 12 - 3 * p["open"]; hemR = max(fB[0], fF[0]) + 13 + 4 * p["open"]
    hemy = -8 - 4 * p["open"]
    sw = 2.0 * math.sin(TAU * ph)
    robe = [(sh[0] - 11 * n[0], sh[1] - 11 * n[1]), (sh[0] + 11 * n[0], sh[1] + 11 * n[1]),
            (hip[0] + 15, hip[1]), (hemR + sw, hemy), (hemL + sw, hemy + 1), (hip[0] - 15, hip[1])]
    _path(ctx, robe); _rgba(ctx, ROBE); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    _path(ctx, [(sh[0] - 20, sh[1] - 5), (sh[0] - 2, sh[1]), (hip[0] - 3, hip[1]), (hemL + 9 + sw, hemy + 2), (hemL - 10, hemy + 2)])
    _rgba(ctx, ROBE_D); ctx.fill()
    _rgba(ctx, shade(ROBE, 0.4), 0.6); ctx.rectangle(hip[0] - 20, hip[1] - 4, 40, 6); ctx.fill()
    _rgba(ctx, shade(ROBE, 0.35), 0.5); _ell(ctx, sh[0] + 2, sh[1] - 1, 10, 4); ctx.fill()   # bóng đầu đổ lên vai
    _seg(ctx, (sh[0] + 9 * n[0], sh[1] + 3), (hemR + sw - 2, hemy - 2), 3, ROBE_L, outline=False)
    ctx.set_line_width(1.0); _rgba(ctx, shade(ROBE, 0.5))
    for t in (0.25, 0.6):
        x0 = hip[0] - 6 + 14 * t
        ctx.move_to(x0, hip[1] + 6); ctx.curve_to(x0 + 1, hip[1] + 20, x0 - 2 + sw, hip[1] + 30, x0 + sw * 1.5 + (fF[0] - 4) * t, hemy); ctx.stroke()
    ctx.restore()
    _path(ctx, robe); ctx.set_line_width(2.0); _rgba(ctx, OUTLINE); ctx.stroke()
    _seg(ctx, (hemL + sw, hemy), (hemR + sw, hemy - 1), 2.4, trim, outline=False)
    _poly(ctx, [(neck[0] - 3, neck[1] + 1), (neck[0] + 5, neck[1] + 2), (hip[0] + 9, hip[1] - 6), (hip[0] + 5, hip[1] - 6)], INNER, lw=1.0)
    _seg(ctx, (neck[0] + 5, neck[1] + 3), (hip[0] + 9, hip[1] - 4), 2.4, trim, outline=False)
    _seg(ctx, (hip[0] + 9, hip[1] - 2), (hemR + sw - 6, hemy - 1), 1.6, shade(trim, 0.85), outline=False)
    _poly(ctx, [(hip[0] - 14, hip[1] - 10), (hip[0] + 14, hip[1] - 10), (hip[0] + 14, hip[1] - 4), (hip[0] - 14, hip[1] - 4)], BELT, lw=1.2)
    _poly(ctx, [(hip[0] + 5, hip[1] - 11), (hip[0] + 11, hip[1] - 11), (hip[0] + 11, hip[1] - 3), (hip[0] + 5, hip[1] - 3)], trim, lw=1.0)
    _seg(ctx, (hip[0] + 4, hip[1] - 4), (hip[0] + 2 + sw, hip[1] + 14), 2, BELT, outline=False)
    _seg(ctx, neck, (head[0] - 1, head[1] + 6), 6, shade(skin, 0.75))
    closed = anim == "dead" or (anim == "die" and ph > 0.6)
    e = expr if anim not in ("die", "dead") else "sad"
    _head(ctx, kit, head[0], head[1], 1.18, e, mouth if anim != "dead" else "X", ph, closed)
    _sleeve(ctx, (sh[0] + 2, sh[1] + 2), p["armF"][0], p["armF"][1], ROBE, skin, True)
    if anim == "attack":
        h = _pt(_pt((sh[0] + 2, sh[1] + 2), p["armF"][0], 15), sum(p["armF"]), 14)
        _seg(ctx, h, _pt(h, sum(p["armF"]), 7), 1.8, skin)
    ctx.restore()


def _bust(ctx, kit, ph, expr, mouth):
    skin = mix(hex2rgb(kit.get("mau_da", "#C68E5A")), (0.78, 0.68, 0.60), 0.18)
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    br = 0.8 * math.sin(TAU * ph)
    talk = 0.0 if mouth == "X" else 0.8 * math.sin(TAU * ph * 2)
    if expr == "shout":
        talk += 1.5
    sw = {"angry": 2.5, "determined": 1.2, "sad": -4.5, "fear": -3.0, "smile": -1.0}.get(expr, 0.0)
    dy = 3.0 if expr == "sad" else 0.0
    body = [(-44, 70), (-42, 0 - br), (-30, -14 - br), (-10, -20 - br), (12, -20 - br), (32, -14 - br), (44, 0 - br), (46, 70)]
    _path(ctx, body); _rgba(ctx, ROBE); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    _path(ctx, [(-50, -30), (-14, -30), (-6, 80), (-50, 80)]); _rgba(ctx, ROBE_D); ctx.fill()
    _seg(ctx, (36, -10 - br), (46, 70), 4, ROBE_L, outline=False)
    _seg(ctx, (14, -19 - br), (34, -13 - br), 2.5, ROBE_L, outline=False)
    ctx.set_line_width(1.6); _rgba(ctx, shade(ROBE, 0.5))
    for x in (-30, 26):
        ctx.move_to(x, 8); ctx.curve_to(x + 3, 30, x - 2, 50, x + 2, 72); ctx.stroke()
    ctx.restore()
    _path(ctx, body); ctx.set_line_width(2.5); _rgba(ctx, OUTLINE); ctx.stroke()
    _poly(ctx, [(-14, -20 - br), (14, -20 - br), (22, 10), (8, 46), (-4, 22)], INNER, lw=1.5)
    _poly(ctx, [(-16, -20 - br), (-8, -20 - br), (14, 40), (6, 50)], trim, lw=1.2)
    _poly(ctx, [(8, -20 - br), (16, -20 - br), (-2, 22), (-8, 16)], shade(trim, 0.8), lw=1.2)
    _rgba(ctx, (0.08, 0.04, 0.08), 0.35); _ell(ctx, -2, -12 - br, 22, 9); ctx.fill()
    _poly(ctx, [(-44, 52), (46, 52), (46, 62), (-44, 62)], BELT, lw=1.5)
    _poly(ctx, [(10, 50), (24, 50), (24, 64), (10, 64)], trim, lw=1.2)
    _poly(ctx, [(-8, -12), (10, -12), (12, -34), (-10, -34)], shade(skin, 0.75), lw=1.8)
    _poly(ctx, [(-8, -12), (10, -12), (11, -24), (-9, -26)], shade(skin, 0.55), outline=False)
    tilt = 2.0 * math.sin(TAU * ph * 0.5) + talk * 1.2
    ctx.save(); ctx.translate(0, -40 - br + dy); ctx.rotate(math.radians(-tilt * 0.6 + sw))
    _head(ctx, kit, -6, 0, 2.45, expr, mouth, ph)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 = 1,8 m.
       view="bust": nửa người, gốc ở giữa ngực, đầu cao khoảng 60 đơn vị."""
    kit = kit or {}
    ph = ph % 1.0
    mouth = mouth if mouth in MOUTHS else "X"
    expr = expr if expr in EXPR else "neutral"
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        ctx.scale(META["height"], META["height"])
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
