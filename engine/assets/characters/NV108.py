# -*- coding: utf-8 -*-
"""NV108 – Ngột Lương Hợp Thai (Uriyangkhadai), chủ tướng Mông Cổ lần 1 (1257–1258)."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV108", "ten": "Ngột Lương Hợp Thai", "height": 1.0}
TAU = math.tau
FUR = (0.47, 0.34, 0.22); FUR_D = (0.30, 0.21, 0.13)
GRAY = (0.82, 0.80, 0.76); GRAY_D = (0.52, 0.50, 0.47)
LEATHER = (0.36, 0.22, 0.12); SCAR = (0.66, 0.38, 0.33)


def _rgb(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _sp(ctx, pts, col, k=0.68, cut=0.38, lw=2.0):
    xs = [p[0] for p in pts]; x0, x1 = min(xs), max(xs) + 0.01
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    g = cairo.LinearGradient(x0, 0, x1, 0); d = shade(col, k)
    g.add_color_stop_rgb(0, *d); g.add_color_stop_rgb(cut, *d)
    g.add_color_stop_rgb(cut + 0.001, *col); g.add_color_stop_rgb(0.9, *mix(col, (1, 1, 0.92), 0.12))
    g.add_color_stop_rgb(1, *mix(col, (1, 1, 0.92), 0.3))
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(lw); _rgb(ctx, OUTLINE); ctx.stroke()


def _ell(ctx, x, y, rx, ry, col, outline=True, lw=2.0, shadow=True):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    if shadow:
        g = cairo.LinearGradient(x - rx, y - ry, x + rx, y + ry); d = shade(col, 0.72)
        g.add_color_stop_rgb(0, *d); g.add_color_stop_rgb(0.33, *d)
        g.add_color_stop_rgb(0.331, *col); g.add_color_stop_rgb(1, *mix(col, (1, 1, 0.9), 0.15))
        ctx.set_source(g)
    else:
        _rgb(ctx, col)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _rgb(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _limb(ctx, p, q, w, col):
    _seg(ctx, p, q, w, col)
    _seg(ctx, (p[0] + w * .18, p[1] - w * .12), (q[0] + w * .18, q[1] - w * .12), w * .35,
         mix(col, (1, 1, 0.9), 0.18), outline=False)


def _line(ctx, pts, w, col, curve=False):
    ctx.move_to(*pts[0])
    if curve and len(pts) == 4:
        ctx.curve_to(*pts[1], *pts[2], *pts[3])
    else:
        for p in pts[1:]:
            ctx.line_to(*p)
    ctx.set_line_cap(1); ctx.set_line_width(w); _rgb(ctx, col); ctx.stroke()


EXPR = {"neutral": (0.2, 0.0, 1.0, 0.0), "angry": (2.0, 1.2, 0.6, -1.2),
        "determined": (1.0, 0.5, 0.8, -0.4), "sad": (-1.8, -0.2, 0.65, -1.2),
        "shout": (1.8, 0.6, 1.25, 0.0), "smile": (0.0, -0.5, 0.6, 1.3),
        "fear": (-1.5, -1.5, 1.6, -0.7)}
MOUTH = {"X": (0.0, 4.0), "A": (5.0, 4.4), "E": (2.6, 5.4), "I": (1.6, 5.6),
         "O": (4.2, 3.0), "U": (2.8, 2.0), "F": (1.4, 4.4)}


def _head(ctx, kit, hx, hy, s, expr="neutral", mouth="X", ph=0.0):
    skin = hex2rgb(kit.get("mau_da", "#C9A27A")); coat = hex2rgb(kit.get("mau_ao", "#1F3A5F"))
    trim = hex2rgb(kit.get("mau_vien", "#90CAF9"))
    bt, bdy, eo, mc = EXPR.get(expr, EXPR["neutral"])
    if expr == "shout" and mouth == "X":
        mouth = "A"
    mo, mw = MOUTH.get(mouth, MOUTH["X"])
    if expr == "shout":
        mo *= 1.3
    P = lambda x, y: (hx + x * s, hy + y * s)
    _sp(ctx, [P(-10, -6), P(-4, -6), P(-5, 9), P(-12, 11)], FUR, lw=1.6)
    _ell(ctx, hx + .8 * s, hy + .5 * s, 9.3 * s, 10.6 * s, skin, lw=1.8)
    _ell(ctx, hx - 4.5 * s, hy + 1.5 * s, 2.2 * s, 3.0 * s, shade(skin, .85), lw=1.3, shadow=False)
    ctx.save(); ctx.translate(*P(1, -5.2)); ctx.scale(9.5 * s, 2.4 * s); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _rgb(ctx, shade(skin, .5), .35); ctx.fill()
    _poly(ctx, [P(7.5, -2), P(11.8, 4.2), P(10.6, 5.2), P(7.8, 4.6)], shade(skin, .95), lw=1.3)
    wk = shade(skin, .6)
    _line(ctx, [P(0, -3.2), P(3, -3.8), P(6.5, -3.4)], .5 * s, wk)
    _line(ctx, [P(7.6, 5.2), P(6.0, 8.2), P(5.6, 11)], .6 * s, wk)
    blink = 0.12 if (ph * 3.0) % 1.0 > 0.96 else 1.0
    for ex, rx in ((2.4, 2.0), (7.3, 1.6)):
        eh = max(.25, 1.35 * eo * blink)
        _ell(ctx, hx + ex * s, hy - s, rx * s, eh * s, (.96, .93, .86), outline=False, shadow=False)
        if blink > .5:
            pr = min(eh, 1.15) * (0.65 if expr == "fear" else 1.0)
            _circle(ctx, hx + (ex + .45) * s, hy - s, pr * s, (.08, .05, .03), outline=False)
            _circle(ctx, hx + (ex + .85) * s, hy - 1.5 * s, .3 * s, (1, 1, 1), outline=False)
        _line(ctx, [P(ex - rx - .3, -1 - eh * .4), P(ex, -1.2 - eh * 1.05), P(ex + rx + .3, -1 - eh * .5)], .9 * s, OUTLINE)
        _line(ctx, [P(ex - rx, .8), P(ex + rx * .6, 1.2)], .4 * s, wk)
    for ex, w in ((2.4, 2.6), (7.3, 2.1)):
        inner = ex + w if ex < 5 else ex - w; outer = ex - w if ex < 5 else ex + w
        yi = -3.7 + bdy + bt * 1.2; yo = -4.5 + bdy - bt * 0.6
        _line(ctx, [P(outer, yo), P(inner, yi)], 2.4 * s, GRAY_D)
        _line(ctx, [P(outer, yo - .35), P(inner, yi - .35)], 1.4 * s, GRAY)
    if bt > 0.8:
        _line(ctx, [P(4.9, -3.6), P(5.2, -2.0)], .55 * s, wk)
    if bt < -0.8:
        _line(ctx, [P(3.5, -6.5), P(6.5, -6.8)], .45 * s, wk)
    _line(ctx, [P(5.6, -6.8), P(7.0, -2.0), P(8.6, 4.6)], .95 * s, SCAR)
    for t in (.25, .55, .85):
        cx, cy = 5.6 + 3 * t, -6.8 + 11.4 * t
        _line(ctx, [P(cx - .9, cy + .2), P(cx + .9, cy - .2)], .35 * s, shade(SCAR, .7))
    mx, my = 6.0, 7.8
    jaw = mo * .55
    w = mw / 2
    # ria vén sang hai bên khóe miệng
    for sd in (-1, 1):
        ox = mx + sd * (w + .6)
        ctx.move_to(*P(mx + sd * .4, my - 2.2)); ctx.curve_to(*P(ox, my - 2.6), *P(ox + sd * 1.4, my), *P(ox + sd * 1.0, my + 6 + jaw))
        ctx.curve_to(*P(ox + sd * .2, my + 2.5), *P(ox - sd * .4, my - .8), *P(mx + sd * .3, my - 1.2))
        ctx.close_path(); _rgb(ctx, GRAY); ctx.fill_preserve(); ctx.set_line_width(.55 * s); _rgb(ctx, GRAY_D); ctx.stroke()
    _poly(ctx, [P(mx - 1.3, my + 3.6 + jaw), P(mx + 1.3, my + 3.6 + jaw), P(mx + .2, my + 8.6 + jaw)], GRAY, lw=.6 * s)
    if mo < .5:
        c = mc * 1.6
        _line(ctx, [P(mx - w, my - c * .5), P(mx - .6, my + c * .4), P(mx + .6, my + c * .4),
                    P(mx + w, my - c * .5)], 1.0 * s, (.30, .12, .10), curve=True)
    else:
        ctx.save(); ctx.translate(*P(mx, my + mo * .3)); ctx.scale(w * s, mo * .55 * s); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _rgb(ctx, (.25, .06, .05)); ctx.fill_preserve(); ctx.set_line_width(.7 * s); _rgb(ctx, OUTLINE); ctx.stroke()
        if mouth in ("A", "E", "I", "F") or expr == "shout":
            _poly(ctx, [P(mx - w * .75, my - mo * .2 + .15), P(mx + w * .75, my - mo * .2 + .15),
                        P(mx + w * .6, my + .5), P(mx - w * .6, my + .5)], (.93, .90, .80), outline=False)
        if mouth == "A" or expr == "shout":
            _ell(ctx, hx + mx * s, hy + (my + mo * .6) * s, w * .6 * s, mo * .2 * s, (.80, .32, .30), outline=False, shadow=False)
        if mouth in ("O", "U"):
            ctx.save(); ctx.translate(*P(mx, my + mo * .3)); ctx.scale(w * 1.2 * s, mo * .72 * s); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
            ctx.set_line_width(1.0 * s); _rgb(ctx, shade(skin, .5)); ctx.stroke()
        if mouth == "F":
            _line(ctx, [P(mx - w, my + 1.2), P(mx + w, my + 1.2)], 1.0 * s, shade(skin, .7))
    _sp(ctx, [P(-8.5, -8), P(8.5, -8), P(5, -19), P(0, -21.5), P(-5, -19)], coat, lw=1.6)
    _line(ctx, [P(0, -21), P(.5, -9)], .7 * s, trim)
    _circle(ctx, *P(0, -22.5), 1.8 * s, trim, lw=1.0)
    sw = math.sin(ph * TAU) * 1.2
    _line(ctx, [P(0, -22.5), P(-3.5, -20 + sw), P(-6, -16 + sw)], 1.0 * s, trim)
    ctx.move_to(*P(-11, -5))
    for i in range(9):
        x = -11 + i * 2.75
        ctx.curve_to(*P(x + .5, -12.2), *P(x + 1.3, -12.2), *P(x + 2.75, -10.6 + (i % 2) * .6))
    ctx.line_to(*P(13.5, -6.5)); ctx.curve_to(*P(8, -4.6), *P(-4, -4.4), *P(-11, -5)); ctx.close_path()
    g = cairo.LinearGradient(hx, hy - 12 * s, hx, hy - 4.5 * s)
    g.add_color_stop_rgb(0, *mix(FUR, (1, .95, .8), .2)); g.add_color_stop_rgb(1, *FUR_D)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(1.5); _rgb(ctx, OUTLINE); ctx.stroke()
    for i in range(6):
        x = -8 + i * 3.6
        _line(ctx, [P(x, -10), P(x + .8, -6.5)], .4 * s, FUR_D)


def _pose(anim, ph):
    s, c = math.sin(TAU * ph), math.cos(TAU * ph)
    p = dict(lean=3, bob=0.0, legF=(6, 6), legB=(-6, 6), armF=(14, 28), armB=(-12, 22), rot=0.0, draw=0.0, bow=False)
    if anim == "idle":
        p["bob"] = .8 * s; p["armF"] = (14 + 2 * s, 30); p["lean"] = 3 + .8 * s
    elif anim in ("walk", "run"):
        r = anim == "run"; amp = 36 if r else 22
        p["legF"] = (amp * s, 8 + (32 if r else 16) * max(0.0, -c))
        p["legB"] = (-amp * s, 8 + (32 if r else 16) * max(0.0, c))
        p["bob"] = 2.5 * abs(s) * (1.6 if r else 1.0); p["lean"] = 12 if r else 5
        sw = (32 if r else 18) * s
        p["armF"] = (10 - sw, 70 if r else 28); p["armB"] = (-6 + sw, 60 if r else 22)
    elif anim == "attack":
        p["legF"] = (24, 10); p["legB"] = (-20, 6); p["lean"] = -3
        k = min(1.0, ph / .6) if ph < .68 else 0.0
        p["armF"] = (90, -2); p["armB"] = (98, -150 * k - 10); p["draw"] = k; p["bow"] = True
        if ph >= .68:
            p["armB"] = (75, 40); p["lean"] = -6 + 3 * (ph - .68) / .32
    elif anim == "die":
        t = min(1.0, ph * 1.3); e = t * t * (3 - 2 * t)
        p["rot"] = -90 * e; p["legF"] = (25 * t + 10 * (1 - t), 30 * (1 - t) + 10)
        p["legB"] = (-8, 10 + 20 * (1 - t)); p["armF"] = (40 + 100 * t, 30); p["armB"] = (60 + 60 * t, 20)
        p["bob"] = 10 * math.sin(math.pi * t) * (1 - t)
    elif anim == "dead":
        p["rot"] = -90; p["armF"] = (140, 25); p["armB"] = (120, 15); p["legF"] = (25, 10); p["legB"] = (-8, 10)
    return p


def _bow(ctx, hx, hy, h, pull, ang=0.0, string_to=None):
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(ang)
    top, bot = (-3, -h), (-3, h)
    ctx.move_to(-7, -h - 4); ctx.curve_to(-2, -h + 2, 9, -h * .55, 5, 0); ctx.curve_to(9, h * .55, -2, h - 2, -7, h + 4)
    ctx.set_line_cap(1); ctx.set_line_width(5); _rgb(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(3); _rgb(ctx, (.40, .24, .12)); ctx.stroke()
    _seg(ctx, (4, -3), (4, 3), 4, (.75, .6, .35), outline=False)
    ctx.restore()
    ca, sa = math.cos(ang), math.sin(ang)
    T = lambda q: (hx + q[0] * ca - q[1] * sa, hy + q[0] * sa + q[1] * ca)
    _line(ctx, [T(top), string_to if string_to else T((-3 - pull, 0)), T(bot)], .9, (.92, .9, .82))


def _scabbard(ctx, hip, trim):
    a = (hip[0] + 2, hip[1] - 2)
    ctx.move_to(*a); ctx.curve_to(a[0] - 10, a[1] + 14, a[0] - 22, a[1] + 22, a[0] - 34, a[1] + 26)
    ctx.set_line_cap(1); ctx.set_line_width(6); _rgb(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(4); _rgb(ctx, LEATHER); ctx.stroke()
    _seg(ctx, (a[0] + 1, a[1] - 1), (a[0] + 8, a[1] - 6), 3, (.25, .15, .1))
    _seg(ctx, (a[0] - 3, a[1] + 3), (a[0] + 4, a[1] - 3), 2, trim)


def _full(ctx, kit, anim, ph, expr, mouth):
    coat = hex2rgb(kit.get("mau_ao", "#1F3A5F")); armor = hex2rgb(kit.get("mau_giap", "#6D4C41"))
    trim = hex2rgb(kit.get("mau_vien", "#90CAF9")); skin = hex2rgb(kit.get("mau_da", "#C9A27A"))
    p = _pose(anim, ph)
    lk = min(1.0, abs(p["rot"]) / 90)
    for rr, a in ((34, .14), (24, .3)):
        ctx.save(); ctx.translate(-8 - 30 * lk, 1); ctx.scale(1 + .9 * lk, .16); ctx.arc(0, 0, rr, 0, TAU); ctx.restore()
        _rgb(ctx, (.05, .04, .03), a); ctx.fill()
    ctx.save()
    if p["rot"]:
        ctx.translate(-4, -6 * lk); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"]); lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30); head = _pt(sh, 180 + lean, 14)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, col):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _limb(ctx, hip, k, 10, col); _limb(ctx, k, f, 9, LEATHER)
        _poly(ctx, [(f[0] - 5, f[1] - 5), (f[0] + 8, f[1] - 3), (f[0] + 12, f[1] - 4), (f[0] + 10, f[1] + 2),
                    (f[0] - 5, f[1] + 2)], shade(LEATHER, .8), lw=1.2)
        return k

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 14)
        _limb(ctx, sh, e, 8, col); _limb(ctx, e, h, 7, col)
        _seg(ctx, _pt(e, a[0] + a[1], 10), _pt(e, a[0] + a[1], 12.5), 8, FUR, outline=False)
        _circle(ctx, h[0], h[1], 3.4, skin, lw=1)
        return h

    _sp(ctx, [(sh[0] - 6, sh[1] - 3), (sh[0] + 3, sh[1] - 1), (hip[0] - 10, hip[1] + 30), (hip[0] - 26, hip[1] + 26)],
        shade(FUR, .85), lw=1.6)
    q0 = (hip[0] - 13, hip[1] - 4)
    _poly(ctx, [(q0[0] - 4, q0[1] - 26), (q0[0] + 3, q0[1] - 24), (q0[0] + 5, q0[1] + 2), (q0[0] - 2, q0[1] + 2)], LEATHER, lw=1.4)
    for i in range(3):
        _seg(ctx, (q0[0] - 2 + i * 2, q0[1] - 25), (q0[0] - 4 + i * 3, q0[1] - 32), 1.2, (.9, .88, .8), outline=False)
    hB = arm(p["armB"], shade(coat, .75))
    kB = leg(p["legB"], shade(coat, .55))
    kF = _pt(hip, p["legF"][0], 25)
    hem_f = (max(kF[0], kB[0]) + 6, hip[1] + 32); hem_b = (min(kF[0], kB[0]) - 8, hip[1] + 30)
    _sp(ctx, [(hip[0] - 12, hip[1] - 4), (hip[0] + 12, hip[1] - 4), hem_f, hem_b], coat)
    _seg(ctx, (hem_b[0] + 1, hem_b[1]), (hem_f[0] - 1, hem_f[1]), 4, FUR)
    torso = [(hip[0] - 12 * n[0], hip[1] - 12 * n[1]), (hip[0] + 12 * n[0], hip[1] + 12 * n[1]),
             (sh[0] + 10 * n[0], sh[1] + 10 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])]
    _sp(ctx, torso, coat)
    vest = [mix(torso[0], torso[3], .15), mix(torso[1], torso[2], .15), mix(torso[1], torso[2], .85), mix(torso[0], torso[3], .85)]
    _sp(ctx, vest, armor, lw=1.4)
    for i in range(1, 5):
        _seg(ctx, mix(vest[0], vest[3], i / 5), mix(vest[1], vest[2], i / 5), .8, shade(armor, .6), outline=False)
    _seg(ctx, torso[0], torso[1], 4, LEATHER)
    _seg(ctx, mix(torso[0], torso[1], .4), mix(torso[0], torso[1], .6), 3, trim, outline=False)
    _seg(ctx, mix(torso[2], torso[3], .2), mix(torso[0], torso[1], .85), 2, trim, outline=False)
    _scabbard(ctx, (hip[0] + 4, hip[1]), trim)
    if not p["bow"] and anim not in ("die", "dead"):
        _bow(ctx, hB[0] + 1, hB[1] - 4, 22, 0, ang=.25)
    leg(p["legF"], shade(coat, .7))
    _ell(ctx, sh[0], sh[1] - 1, 11, 4.5, FUR, lw=1.6)
    _head(ctx, kit, head[0], head[1], .92, expr, mouth, ph)
    hF = arm(p["armF"], coat)
    if p["bow"]:
        if p["draw"] > 0:
            _bow(ctx, hF[0], hF[1], 24, 0, string_to=hB)
            _seg(ctx, hB, (hF[0] + 12, hF[1]), 1.2, (.55, .40, .25), outline=False)
            _poly(ctx, [(hF[0] + 16, hF[1]), (hF[0] + 11, hF[1] - 2), (hF[0] + 11, hF[1] + 2)], (.7, .7, .72), lw=.8)
        else:
            _bow(ctx, hF[0], hF[1], 24, 0)
            vib = math.sin(ph * 60) * 2 * (1 - ph)
            _line(ctx, [(hF[0] - 3, hF[1] - 24), (hF[0] - 3 + vib, hF[1]), (hF[0] - 3, hF[1] + 24)], .9, (.92, .9, .82))
    ctx.restore()


def _bust(ctx, kit, ph, expr, mouth):
    coat = hex2rgb(kit.get("mau_ao", "#1F3A5F")); armor = hex2rgb(kit.get("mau_giap", "#6D4C41"))
    trim = hex2rgb(kit.get("mau_vien", "#90CAF9")); skin = hex2rgb(kit.get("mau_da", "#C9A27A"))
    br = .8 * math.sin(TAU * ph)
    drop = {"sad": 4, "fear": -3, "shout": -2, "angry": -1}.get(expr, 0)
    lean = {"shout": 3, "angry": 2, "fear": -3, "sad": -1}.get(expr, 0)
    y0 = drop - br
    ctx.save(); ctx.rectangle(-80, -140, 160, 211); ctx.clip()
    _sp(ctx, [(-46, 8 + y0), (40, 8 + y0), (54, 70), (-56, 70)], shade(FUR, .9))
    _sp(ctx, [(-36, -14 + y0), (30, -14 + y0), (44, 70), (-44, 70)], coat, cut=.3)
    _sp(ctx, [(-26, y0), (22, y0), (30, 70), (-30, 70)], armor, lw=1.6, cut=.3)
    for i in range(6):
        yy = 10 + y0 + i * 10
        _seg(ctx, (-27 - i * .5, yy), (24 + i * 1.2, yy), 1.2, shade(armor, .6), outline=False)
        for j in range(5):
            _circle(ctx, -18 + j * 10, yy - 4, .9, (.75, .65, .45), outline=False)
    _seg(ctx, (6, -12 + y0), (18, 70), 4, trim, outline=False)
    hx, hy = 3 + lean, -48 + y0 * .6
    _sp(ctx, [(hx - 9, hy + 14), (hx + 9, hy + 14), (hx + 10, -8 + y0), (hx - 11, -8 + y0)], shade(skin, .85), lw=1.6)
    ctx.move_to(-40, -8 + y0)
    for i in range(10):
        x = -40 + i * 8
        ctx.curve_to(x + 2, -22 + y0, x + 6, -22 + y0, x + 8, -10 + y0 + (i % 2) * 2)
    ctx.line_to(42, 4 + y0); ctx.curve_to(10, 10 + y0, -20, 10 + y0, -44, 4 + y0); ctx.close_path()
    g = cairo.LinearGradient(0, -22 + y0, 0, 8 + y0)
    g.add_color_stop_rgb(0, *mix(FUR, (1, .95, .8), .25)); g.add_color_stop_rgb(1, *FUR_D)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(2); _rgb(ctx, OUTLINE); ctx.stroke()
    # bóng đầu đổ lên cổ áo lông (nguồn sáng trên-phải)
    ctx.save(); ctx.translate(hx - 6, -9 + y0); ctx.scale(20, 5); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _rgb(ctx, (.05, .03, .02), .28); ctx.fill()
    _head(ctx, kit, hx, hy, 2.35, expr, mouth, ph)
    if expr in ("angry", "shout", "determined"):
        fx, fy = 30, 30 + y0 - (14 if expr == "shout" else 0)
        el = (40, 52 + y0)
        _limb(ctx, (34, 70), el, 16, shade(coat, .85))
        _limb(ctx, el, (fx + 3, fy + 7), 14, coat)
        _ell(ctx, fx + 3, fy + 8, 9, 5, FUR, lw=1.4)
        _ell(ctx, fx, fy, 8, 7.5, skin, lw=1.6)
        for k in range(3):
            _line(ctx, [(fx + 2, fy - 4 + k * 3), (fx + 7, fy - 4 + k * 3)], .9, shade(skin, .55))
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 = 1,8 m.
       view="bust": nửa người, gốc giữa ngực, đầu cao ~60 đơn vị."""
    ph = ph % 1.0
    ctx.save(); ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        if anim in ("die", "dead") and expr == "neutral":
            expr = "fear" if anim == "die" else "sad"
        if anim == "attack" and expr == "neutral":
            expr = "determined"
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
