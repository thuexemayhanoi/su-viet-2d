# -*- coding: utf-8 -*-
"""NV113 - Toa Đô (Sogetu), tướng Nguyên Mông đánh từ Chiêm Thành, năm 1285.
Nguồn sáng chính: trên-phải -> mặt tối bên trái, viền sáng bên phải, bóng đổ lệch trái."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV113", "ten": "Toa Đô (Sogetu)", "height": 1.03}
TAU = math.tau
SIG = hex2rgb("#154360")
HAIR = (0.09, 0.07, 0.06)
LIP = (0.50, 0.26, 0.20)
FUR = (0.40, 0.29, 0.19)
IRON = (0.55, 0.55, 0.58)
RIM = (1.0, 0.93, 0.78)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=1.2, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb, a)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()


def _limb(ctx, p, q, w, col):
    _seg(ctx, p, q, w, col)
    _seg(ctx, (p[0] - w * .22, p[1] + w * .1), (q[0] - w * .22, q[1] + w * .1), w * .4, shade(col, .72), outline=False)
    _seg(ctx, (p[0] + w * .26, p[1] - w * .1), (q[0] + w * .26, q[1] - w * .1), w * .16, mix(col, RIM, .35), outline=False)


def _hand(ctx, x, y, r, skin, fist=True, lw=1.0):
    _ell(ctx, x, y, r * 1.1, r, skin, lw=lw)
    _ell(ctx, x - r * .3, y + r * .25, r * .6, r * .5, shade(skin, .75), outline=False, a=.7)
    _circle(ctx, x + r * .35, y - r * .35, r * .3, mix(skin, RIM, .5), outline=False)
    ctx.set_line_width(max(.5, r * .12)); _c(ctx, shade(skin, .45))
    if fist:
        for i in range(3):
            yy = y - r * .45 + i * r * .42
            ctx.move_to(x + r * .1, yy); ctx.line_to(x + r * .95, yy + r * .05)
    else:
        for i in range(3):
            xx = x - r * .4 + i * r * .45
            ctx.move_to(xx, y - r * .9); ctx.line_to(xx + r * .1, y - r * 1.6)
    ctx.stroke()


EXPR = {"neutral": (1.0, 0, 0, 0, 0), "angry": (.75, 2.4, -.9, -.7, 4),
        "determined": (.7, 1.4, -.3, -.3, 3), "sad": (.75, -2.2, 1.1, -1.0, -6),
        "shout": (1.15, 2.2, -1.0, 0, 6), "smile": (.55, -.4, 0, 1.4, -2),
        "fear": (1.45, -2.2, -.8, -.8, -7), "dead": (0, 0, 0, -.3, 0)}
VIS = {"X": (4.2, 0), "M": (3.8, 0), "A": (5.2, 5.0), "E": (5.8, 2.6), "I": (5.4, 1.5),
       "O": (3.4, 4.4), "U": (2.4, 3.0), "F": (4.4, 1.2)}


def _head(ctx, cx, cy, R, kit, expr="neutral", mouth="X", ph=0.0, tilt=0.0):
    skin = mix(hex2rgb(kit.get("mau_da", "#C9A27A")), (0.55, 0.33, 0.18), 0.28)
    dark = shade(skin, .70)
    metal = hex2rgb(kit.get("mau_giap", "#6D4C41"))
    trim = hex2rgb(kit.get("mau_vien", "#90CAF9"))
    op, bi, bo, cu, tl = EXPR.get(expr, EXPR["neutral"])
    mw, mh = VIS.get(mouth, VIS["X"])
    if expr == "shout":
        mh = max(mh * 1.3, 4.8); mw *= 1.1
    if expr == "fear":
        mh = max(mh, 2.0)
    jaw = mh * 0.45
    ctx.save(); ctx.translate(cx, cy); ctx.scale(R / 10., R / 10.); ctx.rotate(math.radians(tl + tilt))
    _poly(ctx, [(-9, -6), (-4, -6), (-5, 6), (-11, 7)], shade(FUR, .8), lw=1.2)
    ctx.move_to(-7.5, 1); ctx.curve_to(-10.5, 5, -6.5, 9, -8.5, 12 + 0.8 * math.sin(TAU * ph))
    ctx.set_line_width(3.2); _c(ctx, OUTLINE); ctx.stroke_preserve(); ctx.set_line_width(2); _c(ctx, HAIR); ctx.stroke()
    _poly(ctx, [(-3.5, 7), (4, 7), (4.5, 15), (-4.5, 15)], dark, lw=1.2)
    _poly(ctx, [(-3.5, 7), (4.5, 7), (4.5, 10.5), (-3.5, 11.5)], shade(skin, .5), outline=False)
    pts = [(-8, -5), (-1, -10.5), (6, -9.5), (9, -4), (10.5, .5), (11.6, 2.6), (10, 3.6), (10, 6.5 + jaw * .5),
           (7.8, 9.8 + jaw), (3.5, 11.6 + jaw), (-1.5, 10.6 + jaw * .5), (-6.5, 7), (-8.6, 1)]
    _path(ctx, pts); _c(ctx, skin); ctx.fill_preserve(); ctx.save(); ctx.clip()
    _poly(ctx, [(-12, -12), (-2, -12), (-3.5, 0), (-1, 16), (-12, 16)], dark, outline=False)
    _poly(ctx, [(-12, -12), (14, -12), (14, -6.3), (-12, -5.3)], shade(skin, .55), outline=False)
    _seg(ctx, (9.6, -3.5), (10.6, 6), 0.9, mix(skin, RIM, .55), outline=False)
    _ell(ctx, 6.5, 4.6, 2.4, 1.5, mix(skin, (.75, .3, .2), .3), outline=False, a=.6)
    ctx.restore()
    ctx.set_line_width(1.3); _c(ctx, OUTLINE); _path(ctx, pts); ctx.stroke()
    _ell(ctx, -5.5, .5, 1.8, 2.8, dark, lw=1.0)
    _circle(ctx, -5.5, 3.6, .8, (.8, .65, .2), outline=False)
    _seg(ctx, (.6, 1.2), (2.4, 4.6), .5, shade(skin, .5), outline=False)
    _poly(ctx, [(7.2, -3), (10.4, 2.4), (11.6, 3.2), (9.4, 4.2), (8, 3.6)], skin, lw=1.0)
    _seg(ctx, (8.6, -1.5), (10.2, 2), .55, mix(skin, RIM, .5), outline=False)
    if expr in ("smile", "shout", "angry") or mh > 2.5:
        ctx.move_to(8.4, 4.4); ctx.curve_to(7.0, 6.0, 7.2, 7.5, 7.6, 8.5 + jaw * .4)
        ctx.set_line_width(.6); _c(ctx, shade(skin, .5)); ctx.stroke()
    for ex, s in ((5.0, 1.0), (-.4, .8)):
        ey = -2.3
        if op <= .05:
            _seg(ctx, (ex - 2 * s, ey), (ex + 2 * s, ey + .4), .8, OUTLINE, outline=False)
        else:
            h = 1.5 * op
            _ell(ctx, ex, ey, 2.2 * s, h, (.96, .93, .86), lw=.7)
            pr = min(h, 1.2) * s * (.75 if expr == "fear" else 1)
            _circle(ctx, ex + .6 * s, ey + .1, pr, (.12, .07, .04), outline=False)
            _circle(ctx, ex + .95 * s, ey - .4, .35 * s, (1, 1, 1), outline=False)
            _seg(ctx, (ex - 2.3 * s, ey - h * .8), (ex + 2.3 * s, ey - h * .65), .9, OUTLINE, outline=False)
            if expr == "smile":
                _seg(ctx, (ex - 1.8 * s, ey + h + .4), (ex + 1.8 * s, ey + h + .2), .45, shade(skin, .5), outline=False)
        yi, yo = ey - 3.0 + bi * .7, ey - 3.2 + bo * .7
        xi, xo = (ex - 2.6, ex + 2.7) if s == 1 else (ex + 2.2 * s, ex - 2.4 * s)
        _poly(ctx, [(xi, yi + .2), (xo, yo), (xo, yo - 1.3), (xi, yi - 2.0)], HAIR, outline=False)
    if expr in ("angry", "shout", "determined"):
        _seg(ctx, (2.4, -6.2), (2.8, -4.2), .55, shade(skin, .5), outline=False)
    mx, my = 5.6, 7.2 + jaw * .35
    c = cu * 1.1
    if mh < .3:
        lw = 1.3 if mouth == "M" else .9
        ctx.move_to(mx - mw / 2, my - c); ctx.curve_to(mx - .6, my + .5 - c * .2, mx + .6, my + .5 - c * .2, mx + mw / 2, my - c * .8)
        ctx.set_line_width(lw); _c(ctx, shade(LIP, .55)); ctx.stroke()
        if mouth == "M":
            _seg(ctx, (mx - 1.2, my + 1.3), (mx + 1.2, my + 1.3), .7, shade(skin, .6), outline=False)
    else:
        ctx.move_to(mx - mw / 2, my - c)
        ctx.curve_to(mx - mw / 4, my - mh * .5, mx + mw / 4, my - mh * .5, mx + mw / 2, my - c * .8)
        ctx.curve_to(mx + mw / 3, my + mh * .75, mx - mw / 3, my + mh * .75, mx - mw / 2, my - c)
        ctx.close_path(); _c(ctx, (.24, .05, .05)); ctx.fill_preserve()
        ctx.save(); ctx.clip()
        if mouth in ("A", "E", "I", "F") or expr == "shout":
            _poly(ctx, [(mx - mw, my - mh), (mx + mw, my - mh), (mx + mw, my - mh * .28), (mx - mw, my - mh * .28)],
                  (.95, .92, .84), outline=False)
        if mh > 1.6:
            _ell(ctx, mx, my + mh * .45, mw * .32, mh * .24, (.78, .34, .32), outline=False)
        ctx.restore()
        ctx.set_line_width(.9); _c(ctx, OUTLINE); ctx.stroke()
        ctx.move_to(mx - mw / 2, my - c)
        ctx.curve_to(mx - mw / 4, my - mh * .5, mx + mw / 4, my - mh * .5, mx + mw / 2, my - c * .8)
        ctx.set_line_width(.8); _c(ctx, LIP); ctx.stroke()
        ctx.move_to(mx - mw / 3, my + mh * .62); ctx.line_to(mx + mw / 3, my + mh * .62)
        ctx.set_line_width(.6); _c(ctx, shade(LIP, .8)); ctx.stroke()
    _poly(ctx, [(4.0, 4.9), (7.6, 4.5), (9.6, 6.0), (9.4, 9.4 + jaw * .6), (8.4, 6.8), (6.6, 5.8), (4.6, 6.2),
                (2.8, 9.0 + jaw * .6), (2.8, 5.8)], HAIR, outline=False)
    _poly(ctx, [(4.4, 10.2 + jaw), (7.4, 9.8 + jaw), (6.5, 14 + jaw), (5.2, 14.4 + jaw)], HAIR, outline=False)
    _poly(ctx, [(-8, -8.5), (9, -8.5), (3, -21), (-1.5, -21)], metal, lw=1.2)
    _poly(ctx, [(-8, -8.5), (-1, -8.5), (.5, -21), (-1.5, -21)], shade(metal, .68), outline=False)
    _seg(ctx, (6, -10), (2.6, -19.5), .9, mix(metal, RIM, .45), outline=False)
    ctx.set_line_width(.5); _c(ctx, shade(metal, .55))
    for i in range(4):
        y = -11 - i * 2.6
        ctx.move_to(-7 + i * 1.6, y); ctx.line_to(8 - i * 1.6, y)
    ctx.stroke()
    _seg(ctx, (.8, -21), (.8, -24.5), 1.0, IRON)
    sw = math.sin(TAU * ph) * 1.4
    _poly(ctx, [(.8, -24.5), (-1.5 + sw, -23), (-3.8 + sw, -18), (-.8, -21.5)], SIG, lw=.8)
    _poly(ctx, [(-10, -5.8), (11, -6.2), (11.4, -9.8), (-9.6, -10.2)], FUR, lw=1.2)
    _poly(ctx, [(-10, -5.8), (-2, -6), (-2, -10), (-9.6, -10.2)], shade(FUR, .68), outline=False)
    _seg(ctx, (-9.6, -9.9), (11.2, -9.9), 1.0, trim, outline=False)
    ctx.restore()


def _saber(ctx, hand, ang):
    a = math.radians(ang); d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    tip = (hand[0] + d[0] * 44 - n[0] * 7, hand[1] + d[1] * 44 - n[1] * 7)
    mid = (hand[0] + d[0] * 24 - n[0], hand[1] + d[1] * 24 - n[1])
    ctx.move_to(*hand); ctx.curve_to(mid[0], mid[1], mid[0], mid[1], *tip)
    ctx.set_line_width(5); _c(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(3.2); _c(ctx, (.72, .74, .78)); ctx.stroke_preserve()
    ctx.set_line_width(1); _c(ctx, (.98, .98, 1)); ctx.stroke()
    _seg(ctx, (hand[0] - n[0] * 5, hand[1] - n[1] * 5), (hand[0] + n[0] * 5, hand[1] + n[1] * 5), 2.2, (.8, .62, .2))
    _seg(ctx, hand, (hand[0] - d[0] * 7, hand[1] - d[1] * 7), 2.6, (.25, .14, .08))


def _bowcase(ctx, hip):
    x, y = hip[0] - 12, hip[1] - 4
    _poly(ctx, [(x, y), (x - 8, y + 6), (x - 18, y + 30), (x - 6, y + 32), (x + 3, y + 8)], (.42, .26, .14), lw=1.5)
    _seg(ctx, (x - 3, y + 2), (x - 14, y + 26), 1, (.8, .62, .2), outline=False)
    ctx.move_to(x - 2, y + 2); ctx.curve_to(x - 14, y - 8, x - 20, y + 10, x - 14, y + 26)
    ctx.set_line_width(3.4); _c(ctx, OUTLINE); ctx.stroke_preserve(); ctx.set_line_width(2); _c(ctx, (.5, .33, .16)); ctx.stroke()


def _lamellar(ctx, x0, y0, rows, cols, w, h, armor):
    """vảy giáp: tô theo cột (1 lần fill/cột), viền và ánh sáng vẽ gộp -> nhanh."""
    for cc in range(cols):
        lit = cc / max(1, cols - 1)
        _c(ctx, mix(shade(armor, .7), mix(armor, IRON, .4), lit))
        for r in range(rows):
            ctx.rectangle(x0 + cc * w + (r % 2) * w * .35, y0 + r * h, w * .85, h * .9)
        ctx.fill()
    for r in range(rows):
        for cc in range(cols):
            ctx.rectangle(x0 + cc * w + (r % 2) * w * .35, y0 + r * h, w * .85, h * .9)
    ctx.set_line_width(.5); _c(ctx, OUTLINE); ctx.stroke()
    for r in range(rows):
        for cc in range(cols):
            x = x0 + cc * w + (r % 2) * w * .35 + w * .7; y = y0 + r * h
            ctx.move_to(x, y + 1); ctx.line_to(x, y + h * .6)
    _c(ctx, mix(armor, RIM, .3)); ctx.stroke()


def _full(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#1F3A5F"))
    armor = hex2rgb(kit.get("mau_giap", "#6D4C41"))
    trim = hex2rgb(kit.get("mau_vien", "#90CAF9"))
    skin = mix(hex2rgb(kit.get("mau_da", "#C9A27A")), (.55, .33, .18), .28)
    p = pose(anim, ph, "slash")
    dying = anim in ("die", "dead")
    if dying:
        _ell(ctx, -45, 2, 55, 6, (0, 0, 0), outline=False, a=.28)
    else:
        _ell(ctx, -10, 1, 30 - p["bob"], 5, (0, 0, 0), outline=False, a=.32)
        _ell(ctx, -6, 1, 16, 3, (0, 0, 0), outline=False, a=.2)
    ctx.save()
    tilt = 0.0
    if dying:
        expr = "dead" if anim == "dead" or ph > .6 else "fear"
        mouth = "X" if expr == "dead" else "O"
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    elif anim == "attack" and expr == "neutral":
        expr, mouth = "shout", "A"
    elif anim == "run" and expr == "neutral":
        expr = "determined"
    lean = p["lean"]
    if anim in ("walk", "run"):
        tilt = -2.5 * math.sin(TAU * ph * 2)
    elif anim == "attack":
        tilt = lean * .5
    hip = (0, -51 - p["bob"])
    sh = _pt(hip, 180 - lean, 30); head = _pt(sh, 180 - lean, 14)

    def leg(lg, col):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _limb(ctx, hip, k, 10, col); _limb(ctx, k, f, 9, (.22, .15, .10))
        _poly(ctx, [(f[0] - 4, f[1] - 4), (f[0] + 10, f[1] - 3), (f[0] + 11, f[1] + 2), (f[0] - 4, f[1] + 2)], (.16, .10, .07), lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _limb(ctx, sh, e, 8, col); _limb(ctx, e, h, 7, shade(armor, .9))
        _hand(ctx, h[0], h[1], 3.6, skin, lw=1)
        return h, a[0] + a[1]

    wv = math.sin(TAU * (ph - .15)) * (5 if anim in ("walk", "run") else 1.5) - (8 if anim == "run" else 0)
    cape = [(sh[0] - 6, sh[1] - 3), (sh[0] + 3, sh[1]), (hip[0] - 10, hip[1] + 32),
            (hip[0] - 30 + wv, hip[1] + 30), (hip[0] - 24 + wv * .6, hip[1] + 4)]
    _poly(ctx, cape, shade(SIG, .8), lw=1.6)
    _poly(ctx, [cape[0], cape[4], cape[3], (hip[0] - 20 + wv * .5, hip[1] + 31)], shade(SIG, .55), outline=False)
    hB, aB = arm(p["armB"], shade(cloth, .75))
    _saber(ctx, hB, aB)
    leg(p["legB"], shade(cloth, .55))
    _bowcase(ctx, hip)
    ctx.save(); ctx.translate(*hip); ctx.rotate(math.radians(lean))
    _poly(ctx, [(-13, 2), (13, 2), (12, -31), (-11, -31)], cloth, lw=2)
    _poly(ctx, [(-12, -2), (12, -2), (11, -28), (-10, -28)], armor, lw=1.5)
    _lamellar(ctx, -10, -26, 5, 5, 4.2, 5, armor)
    _seg(ctx, (11.5, -27), (12.2, -3), 1.2, mix(armor, RIM, .4), outline=False)
    _poly(ctx, [(-14, -32), (-2, -33), (-4, -24), (-15, -25)], shade(armor, .78), lw=1.3)
    _seg(ctx, (-13, -1), (13, -1), 4, SIG)
    _circle(ctx, 4, -1, 2.2, (.82, .65, .22), lw=.8)
    _poly(ctx, [(-14, 1), (-1, 1), (-3, 20), (-16, 18)], shade(armor, .72), lw=1.4)
    _poly(ctx, [(1, 1), (14, 1), (16, 18), (3, 20)], armor, lw=1.4)
    _seg(ctx, (-15, 17), (-3, 19), 1.4, shade(trim, .7), outline=False)
    _seg(ctx, (3, 19), (15, 17), 1.4, trim, outline=False)
    ctx.restore()
    leg(p["legF"], shade(cloth, .7))
    _head(ctx, head[0], head[1], 9.5, kit, expr, mouth, ph, tilt)
    arm(p["armF"], cloth)
    _poly(ctx, [(sh[0] - 6, sh[1] - 3), (sh[0] + 8, sh[1] - 4), (sh[0] + 9, sh[1] + 6), (sh[0] - 5, sh[1] + 7)],
          mix(armor, IRON, .3), lw=1.3)
    _seg(ctx, (sh[0] - 5, sh[1] + 6), (sh[0] + 8, sh[1] + 5), 1.2, trim, outline=False)
    ctx.restore()


def _bust_arm(ctx, s, e, h, cloth, armor, trim, skin, fist):
    _limb(ctx, s, e, 17, cloth)
    _limb(ctx, e, h, 14, shade(armor, .9))
    d = (h[0] - e[0], h[1] - e[1]); L = math.hypot(*d) or 1; d = (d[0] / L, d[1] / L)
    b = (h[0] - d[0] * 9, h[1] - d[1] * 9)
    _seg(ctx, (b[0] - d[1] * 8, b[1] + d[0] * 8), (b[0] + d[1] * 8, b[1] - d[0] * 8), 3, trim)
    _hand(ctx, h[0], h[1], 8.5, skin, fist, lw=1.5)


def _bust(ctx, kit, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#1F3A5F"))
    armor = hex2rgb(kit.get("mau_giap", "#6D4C41"))
    trim = hex2rgb(kit.get("mau_vien", "#90CAF9"))
    skin = mix(hex2rgb(kit.get("mau_da", "#C9A27A")), (.55, .33, .18), .28)
    br = 1.2 * math.sin(TAU * ph)
    lean = {"shout": 5, "angry": 3, "fear": -5, "sad": -2}.get(expr, 0)
    ctx.save(); ctx.translate(0, br * .5)
    _ell(ctx, -10, 82, 80, 7, (0, 0, 0), outline=False, a=.22)
    _poly(ctx, [(-72, 80), (-62, -16), (-30, -40), (40, -40), (66, -12), (72, 80)], shade(SIG, .82), lw=2.5)
    _poly(ctx, [(-72, 80), (-62, -16), (-40, -34), (-46, 80)], shade(SIG, .55), outline=False)
    _poly(ctx, [(-50, 80), (-46, -24), (-20, -36), (26, -36), (50, -22), (54, 80)], cloth, lw=2.5)
    _poly(ctx, [(-36, 80), (-34, -14), (36, -14), (40, 80)], armor, lw=2)
    _lamellar(ctx, -34, -12, 8, 7, 10.2, 11, armor)
    ctx.set_source_rgba(.04, .02, .02, .3)
    ctx.move_to(-50, 80); ctx.line_to(-46, -24); ctx.line_to(-20, -36); ctx.line_to(-8, -36); ctx.line_to(-14, 80)
    ctx.close_path(); ctx.fill()
    _seg(ctx, (51, -20), (54, 78), 2, mix(cloth, RIM, .4), outline=False)
    _poly(ctx, [(-22, -36), (-8, -14), (8, -14), (24, -36), (12, -38), (0, -22), (-10, -38)], trim, lw=1.5)
    _ell(ctx, 2, -30, 18, 6, (0, 0, 0), outline=False, a=.25)          # bóng cằm đổ cổ áo
    _circle(ctx, 4, 22, 11, (.72, .55, .25), lw=1.8)
    _circle(ctx, 7, 19, 4, (.95, .85, .55), outline=False)
    _poly(ctx, [(-66, -10), (-44, -32), (-28, -24), (-36, 4), (-60, 10)], shade(mix(armor, IRON, .3), .72), lw=2)
    _poly(ctx, [(64, -8), (46, -30), (30, -24), (38, 6), (62, 12)], mix(armor, IRON, .3), lw=2)
    _seg(ctx, (47, -28), (63, -9), 1.5, RIM, outline=False)
    _seg(ctx, (38, 5), (62, 11), 2.5, trim, outline=False)
    _head(ctx, 2 + lean, -64 + br * .3 + (3 if expr == "sad" else 0), 24.0, kit, expr, mouth, ph)
    k = math.sin(TAU * ph * 2)
    if expr == "shout":        # giơ nắm đấm ra lệnh
        _bust_arm(ctx, (48, -14), (70, 18), (66, -26 + 4 * k), cloth, armor, trim, skin, True)
    elif expr == "angry":      # nắm đấm nện trước ngực
        _bust_arm(ctx, (48, -14), (66, 34), (34, 12 + 3 * k), cloth, armor, trim, skin, True)
    elif expr == "fear":       # bàn tay xòe che chắn
        _bust_arm(ctx, (46, -12), (60, 30), (44, -20 + 2 * k), cloth, armor, trim, skin, False)
    elif expr == "sad":        # tay ôm ngực
        _bust_arm(ctx, (46, -12), (52, 40), (16, 34), cloth, armor, trim, skin, False)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 = 1,8 m.
       view="bust": nửa người, gốc giữa ngực, đầu cao ~60 đơn vị."""
    kit = kit or {}
    ph = ph % 1.0
    ctx.save(); ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        ctx.scale(META["height"], META["height"])
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
