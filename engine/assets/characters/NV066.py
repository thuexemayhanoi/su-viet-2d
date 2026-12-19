# -*- coding: utf-8 -*-
"""NV066 - Hầu Nhân Bảo (Tống, năm 981): chủ tướng bộ binh, giáp sắt xám, mũ đầu hổ, kiếm thẳng."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, OUTLINE, pose

META = {"id": "NV066", "ten": "Hầu Nhân Bảo", "height": 1.04}
TAU = math.tau
GOLD = (0.86, 0.66, 0.22)
HAIR = (0.16, 0.13, 0.12)
BEARD = (0.24, 0.21, 0.20)
LIP = (0.30, 0.08, 0.06)
NAVY = hex2rgb("#1B2631")
LIGHT = (0.55, -0.83)


def _sh(c, k):
    return tuple(max(0.0, min(1.0, v * k)) for v in c)


def _lerp(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _gpoly(ctx, pts, rgb, lw=2.0):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
    r = max(max(xs) - min(xs), max(ys) - min(ys)) / 2 + 1
    g = cairo.LinearGradient(cx - LIGHT[0] * r, cy - LIGHT[1] * r, cx + LIGHT[0] * r, cy + LIGHT[1] * r)
    g.add_color_stop_rgb(0, *_sh(rgb, 0.62)); g.add_color_stop_rgb(0.55, *rgb); g.add_color_stop_rgb(1, *_sh(rgb, 1.25))
    _path(ctx, pts); ctx.set_source(g); ctx.fill_preserve()
    ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _limb(ctx, p, q, w, rgb):
    _seg(ctx, p, q, w, rgb)
    dx, dy = q[0] - p[0], q[1] - p[1]
    L = math.hypot(dx, dy) or 1
    n = (-dy / L, dx / L)
    if n[0] * LIGHT[0] + n[1] * LIGHT[1] > 0:
        n = (-n[0], -n[1])
    o = w * 0.28
    _seg(ctx, (p[0] + n[0] * o, p[1] + n[1] * o), (q[0] + n[0] * o, q[1] + n[1] * o), w * 0.4, _sh(rgb, 0.68), outline=False)
    _seg(ctx, (p[0] - n[0] * o, p[1] - n[1] * o), (q[0] - n[0] * o, q[1] - n[1] * o), w * 0.18, _sh(rgb, 1.35), outline=False)


def _ground_shadow(ctx, w, a=0.34, dx=-6):
    ctx.save(); ctx.translate(dx, 0); ctx.scale(1.0, 0.2)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, w)
    g.add_color_stop_rgba(0, 0.05, 0.04, 0.03, a); g.add_color_stop_rgba(1, 0.05, 0.04, 0.03, 0)
    ctx.arc(0, 0, w, 0, TAU); ctx.set_source(g); ctx.fill(); ctx.restore()


def _sword(ctx, hand, ang, trim, scale=1.0):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    L = 46 * scale; w = 2.2 * scale
    gd = (hand[0] + d[0] * 4 * scale, hand[1] + d[1] * 4 * scale)
    tip = (hand[0] + d[0] * L, hand[1] + d[1] * L)
    b = (gd[0] + d[0] * 2, gd[1] + d[1] * 2)
    _poly(ctx, [(b[0] + n[0] * w, b[1] + n[1] * w), (tip[0] - d[0] * 5 + n[0] * w, tip[1] - d[1] * 5 + n[1] * w), tip,
                (tip[0] - d[0] * 5 - n[0] * w, tip[1] - d[1] * 5 - n[1] * w), (b[0] - n[0] * w, b[1] - n[1] * w)],
          (0.80, 0.82, 0.86), lw=1.3)
    _seg(ctx, b, (tip[0] - d[0] * 6, tip[1] - d[1] * 6), 0.8, (0.97, 0.98, 1.0), outline=False)
    _seg(ctx, (gd[0] + n[0] * 6 * scale, gd[1] + n[1] * 6 * scale), (gd[0] - n[0] * 6 * scale, gd[1] - n[1] * 6 * scale),
         2.6 * scale, GOLD)
    _seg(ctx, hand, (hand[0] - d[0] * 9 * scale, hand[1] - d[1] * 9 * scale), 2.4 * scale, (0.30, 0.12, 0.08))


def _head_profile(ctx, hx, hy, kit, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    metal = hex2rgb(kit.get("mau_giap", "#546E7A"))
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    _seg(ctx, (hx - 6, hy - 12), (hx - 16, hy - 4), 3.5, trim)
    _circle(ctx, hx, hy, 10, skin)
    ctx.save(); ctx.arc(hx, hy, 10, 0, TAU); ctx.clip()
    _c(ctx, _sh(skin, 0.7)); ctx.arc(hx - 8, hy + 3, 9, 0, TAU); ctx.fill()
    _c(ctx, _sh(skin, 0.6), 0.8); ctx.rectangle(hx - 12, hy - 6, 24, 3.2); ctx.fill()   # bóng vành mũ
    ctx.restore()
    _circle(ctx, hx - 2, hy + 1, 2.4, _sh(skin, 0.8), lw=0.8)
    _poly(ctx, [(hx + 8.5, hy - 2.5), (hx + 12.5, hy + 2.4), (hx + 8.8, hy + 2.8)], skin, lw=1)
    op = {"angry": 0.65, "fear": 1.35, "sad": 0.75, "shout": 1.15, "smile": 0.55}.get(expr, 1.0)
    ctx.save(); ctx.translate(hx + 5, hy - 1); ctx.scale(1, op)
    ctx.arc(0, 0, 2.4, 0, TAU); _c(ctx, (0.97, 0.95, 0.9)); ctx.fill_preserve()
    ctx.set_line_width(0.7); _c(ctx, OUTLINE); ctx.stroke()
    _c(ctx, (0.05, 0.03, 0.02)); ctx.arc(0.9 if expr != "fear" else 0.3, 0, 1.4, 0, TAU); ctx.fill(); ctx.restore()
    bt = {"angry": 2.6, "determined": 1.6, "shout": 2.4, "sad": -1.8, "fear": -2.0}.get(expr, 0)
    _seg(ctx, (hx + 1.5, hy - 5 - bt * 0.4), (hx + 8.5, hy - 5 + bt), 2.3, HAIR, outline=False)
    mo = {"A": 3.4, "E": 2.0, "I": 1.2, "O": 3.0, "U": 2.0, "F": 0.9}.get(mouth, 0.0)
    if expr == "shout":
        mo = max(mo, 3.6)
    jaw = mo * 0.8
    _poly(ctx, [(hx - 1, hy + 5 + jaw), (hx + 3, hy + 7.5 + jaw), (hx + 8, hy + 7.5 + jaw), (hx + 6, hy + 19 + jaw),
                (hx + 1, hy + 16 + jaw)], BEARD, lw=1)
    _seg(ctx, (hx + 9.5, hy + 3.6), (hx + 5, hy + 4.2), 1.5, BEARD, outline=False)
    if mo > 0:
        _poly(ctx, [(hx + 5.5, hy + 5), (hx + 9.5, hy + 4.8), (hx + 9, hy + 5 + mo), (hx + 6, hy + 5 + mo * 0.85)], LIP, lw=0.8)
    else:
        cy = {"smile": -0.9, "sad": 1.0}.get(expr, 0)
        _seg(ctx, (hx + 5.5, hy + 5.8 + cy), (hx + 9.2, hy + 5.6), 1.2, LIP, outline=False)
    ctx.arc(hx, hy - 2.5, 11.5, math.pi, TAU); ctx.close_path()
    _c(ctx, metal); ctx.fill_preserve(); ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    ctx.save(); ctx.arc(hx, hy - 2.5, 11.5, math.pi, TAU); ctx.clip()
    _c(ctx, _sh(metal, 0.65)); ctx.arc(hx - 9, hy + 2, 10, 0, TAU); ctx.fill()
    _c(ctx, _sh(metal, 1.45)); ctx.arc(hx + 6, hy - 10, 3, 0, TAU); ctx.fill(); ctx.restore()
    for k in (-4, 0, 4):
        _seg(ctx, (hx + k - 1, hy - 13), (hx + k + 1, hy - 8.5), 1.2, (0.15, 0.12, 0.10), outline=False)
    _poly(ctx, [(hx - 3, hy - 11.5), (hx - 1, hy - 17.5), (hx + 2, hy - 12.5)], metal, lw=1.2)
    _poly(ctx, [(hx + 3, hy - 11.5), (hx + 6, hy - 16.5), (hx + 8, hy - 10.5)], metal, lw=1.2)
    _poly(ctx, [(hx + 4, hy - 8.5), (hx + 13, hy - 6.5), (hx + 13.5, hy - 4.5), (hx + 3, hy - 5)], _sh(metal, 1.1), lw=1.4)
    _circle(ctx, hx + 8, hy - 6.8, 1.3, GOLD, lw=0.6)
    _poly(ctx, [(hx - 11.5, hy - 2.5), (hx - 3, hy - 2.5), (hx - 4, hy + 8), (hx - 13, hy + 7)], _sh(metal, 0.75), lw=1.4)


def _full(ctx, kit, anim, ph, expr, mouth):
    p = pose(anim, ph, "slash")
    cloth = hex2rgb(kit.get("mau_ao", "#37474F"))
    metal = hex2rgb(kit.get("mau_giap", "#546E7A"))
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    s = math.sin(TAU * ph)
    lying = anim in ("dead", "die")
    down = anim == "dead" or (anim == "die" and ph > 0.6)
    if lying:   # ngã ngửa áp sát đất, chân duỗi
        k = 1.0 if anim == "dead" else min(1.0, ph / 0.75) ** 1.6
        p["rot"] = -90 * k
        p["legF"] = (8 * (1 - k) + 4, 6); p["legB"] = (-6, 4)
        p["armF"] = (40 + 60 * k, 20); p["armB"] = (60 + 70 * k, 15)
    if anim in ("idle", "walk", "run"):
        sw = {"idle": 3, "walk": 14, "run": 26}[anim] * s
        p["armB"] = (18 + sw, 22 + (20 if anim == "run" else 0))
        if anim == "idle":
            p["bob"] = 0.9 * s; p["armF"] = (14 + 2 * s, 30)
    if anim == "attack":
        if ph < 0.2:      # lấy đà: lùi người, hạ trọng tâm
            p["lean"] = -6 * (ph / 0.2); p["bob"] = -2 * (ph / 0.2)
        elif ph > 0.6:    # dư âm: vung quá đà rồi thu về
            p["lean"] = 18 * (1 - (ph - 0.6) / 0.4); p["armB"] = (20 + 10 * (1 - ph), 0)
        if expr == "neutral":
            expr = "shout" if 0.3 < ph < 0.65 else "angry"
    if lying and expr == "neutral":
        expr = "sad"
    _ground_shadow(ctx, 62 if down else 30, dx=-30 if down else -6)
    if down:
        _sword(ctx, (40, -2), 100, trim)
    ctx.save(); ctx.set_line_join(1)
    if p["rot"]:
        k = abs(p["rot"]) / 90
        ctx.translate(-14 * k, -10 * k); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"]); lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30); head = _pt(sh, 180 + lean, 13)
    if anim in ("walk", "run"):
        head = (head[0], head[1] - abs(s) * 0.8)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, col):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _limb(ctx, hip, k, 10, col); _limb(ctx, k, f, 8.5, _sh(col, 0.9))
        _poly(ctx, [(k[0] - 5, k[1] - 3), (k[0] + 5, k[1] - 3), (k[0] + 4, k[1] + 7), (k[0] - 4, k[1] + 7)], metal, lw=1)
        _poly(ctx, [(f[0] - 4, f[1] - 4), (f[0] + 10, f[1] - 2), (f[0] + 10, f[1] + 3), (f[0] - 4, f[1] + 3)],
              (0.13, 0.09, 0.07), lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _limb(ctx, sh, e, 8, col); _limb(ctx, e, h, 7, _sh(metal, 0.95))
        _circle(ctx, h[0], h[1], 3.4, skin, lw=1)
        return h, a[0] + a[1]

    sway = 4 * s + (8 if anim == "run" else 0)
    _gpoly(ctx, [(sh[0] - 6, sh[1] - 3), (sh[0] + 3, sh[1] - 1), (hip[0] - 8, hip[1] + 40), (hip[0] - 30 - sway, hip[1] + 34)], NAVY)
    _seg(ctx, (hip[0] - 8, hip[1] + 40), (hip[0] - 30 - sway, hip[1] + 34), 2, trim, outline=False)
    arm(p["armF"], _sh(cloth, 0.75))
    leg(p["legB"], _sh(cloth, 0.7))
    torso = [(hip[0] - 12 * n[0], hip[1] - 12 * n[1]), (hip[0] + 12 * n[0], hip[1] + 12 * n[1]),
             (sh[0] + 10 * n[0], sh[1] + 10 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])]
    _gpoly(ctx, torso, metal)
    for i in range(1, 6):
        t = i / 6
        _seg(ctx, _lerp(torso[0], torso[3], t), _lerp(torso[1], torso[2], t), 0.9, _sh(metal, 0.62), outline=False)
    _seg(ctx, _lerp(torso[2], torso[1], 0.05), _lerp(torso[2], torso[1], 0.6), 1.2, _sh(metal, 1.45), outline=False)
    hm = _lerp(torso[0], torso[3], 0.62); hm2 = _lerp(torso[1], torso[2], 0.62)
    _circle(ctx, (hm[0] + hm2[0]) / 2 + 2, (hm[1] + hm2[1]) / 2, 4.2, GOLD, lw=1)
    _seg(ctx, (hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), 3.5, trim)
    _gpoly(ctx, [(hip[0] - 13, hip[1]), (hip[0] + 13, hip[1]), (hip[0] + 17, hip[1] + 20), (hip[0] - 17, hip[1] + 20)],
           _sh(metal, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 16, hip[1] + 11), (hip[0] + 16, hip[1] + 11), 0.9, _sh(metal, 0.6), outline=False)
    leg(p["legF"], cloth)
    _gpoly(ctx, [(sh[0] - 8, sh[1] - 3), (sh[0] + 7, sh[1] - 4), (sh[0] + 9, sh[1] + 8), (sh[0] - 9, sh[1] + 9)], metal, lw=1.5)
    _head_profile(ctx, head[0], head[1], kit, expr, mouth)
    hF, aF = arm(p["armB"], cloth)
    if not down:
        _sword(ctx, hF, aF, trim)
    if anim == "attack" and 0.35 < ph < 0.6:
        ctx.set_line_width(3); _c(ctx, (1, 1, 0.95), 0.5)
        ctx.arc(sh[0], sh[1], 58, -1.2, 0.6); ctx.stroke()
    ctx.restore()


def _bust(ctx, kit, ph, expr, mouth):
    metal = hex2rgb(kit.get("mau_giap", "#546E7A"))
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    ctx.set_line_join(1)
    br = 1.2 * math.sin(TAU * ph)
    _gpoly(ctx, [(-74, 70), (-68, -4 + br), (-36, -22 + br), (36, -22 + br), (70, -4 + br), (76, 70)], NAVY, lw=2.5)
    _gpoly(ctx, [(-54, 70), (-50, -12 + br), (-24, -22 + br), (24, -22 + br), (52, -12 + br), (56, 70)], metal, lw=2.5)
    for i in range(6):
        y = -8 + i * 13 + br
        _seg(ctx, (-48, y), (50, y), 1.2, _sh(metal, 0.62), outline=False)
        for j in range(-4, 5):
            x = j * 12 + (i % 2) * 6
            _seg(ctx, (x, y), (x, y + 12), 0.8, _sh(metal, 0.72), outline=False)
    _c(ctx, (0.05, 0.04, 0.03), 0.28)                       # bóng cằm/râu đổ xuống ngực
    ctx.save(); ctx.translate(-6, -14 + br); ctx.scale(1.6, 0.6); ctx.arc(0, 0, 16, 0, TAU); ctx.restore(); ctx.fill()
    _circle(ctx, 4, 22 + br, 12, GOLD, lw=2)
    _circle(ctx, 7, 18 + br, 4, (1.0, 0.92, 0.65), outline=False)
    for sx in (-1, 1):
        _gpoly(ctx, [(sx * 26, -24 + br), (sx * 62, -14 + br), (sx * 72, 18 + br), (sx * 44, 12 + br)], _sh(metal, 1.05))
        _seg(ctx, (sx * 30, -10 + br), (sx * 64, -2 + br), 1, _sh(metal, 0.6), outline=False)
        _seg(ctx, (sx * 44, 12 + br), (sx * 72, 18 + br), 3, trim, outline=False)
    _seg(ctx, (48, -10 + br), (68, 10 + br), 1.6, (1, 0.95, 0.85), outline=False)   # viền sáng vai phải
    _gpoly(ctx, [(-11, -22), (13, -22), (12, -36), (-10, -36)], skin, lw=1.8)
    _poly(ctx, [(-10, -36), (12, -36), (11, -29), (-9, -31)], _sh(skin, 0.6), outline=False)
    _seg(ctx, (-24, -22 + br), (24, -22 + br), 4, trim)
    tilt = {"sad": 3, "fear": -2, "shout": -3, "angry": 1}.get(expr, 0)
    ctx.save(); ctx.translate(2, -66 + br * 0.5); ctx.rotate(math.radians(tilt))
    _face(ctx, skin, metal, trim, expr, mouth, ph)
    ctx.restore()


def _face(ctx, skin, metal, trim, expr, mouth, ph):
    ctx.save(); ctx.scale(0.82, 1.0); ctx.arc(0, 2, 27, 0, TAU); ctx.restore()
    g = cairo.LinearGradient(-24, -10, 24, 10)
    g.add_color_stop_rgb(0, *_sh(skin, 0.7)); g.add_color_stop_rgb(0.55, *skin); g.add_color_stop_rgb(1, *_sh(skin, 1.12))
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(2.2); _c(ctx, OUTLINE); ctx.stroke()
    ctx.save(); ctx.scale(0.82, 1.0); ctx.arc(0, 2, 25, -1.2, 0.5); ctx.restore()
    ctx.set_line_width(2); _c(ctx, (1, 0.93, 0.78), 0.7); ctx.stroke()
    _c(ctx, (0.1, 0.06, 0.04), 0.32); ctx.rectangle(-24, -16, 48, 5); ctx.fill()     # bóng vành mũ trên trán
    _circle(ctx, -22, 2, 5, _sh(skin, 0.75), lw=1.5)
    op = {"angry": 0.62, "determined": 0.8, "fear": 1.35, "sad": 0.72, "shout": 1.15, "smile": 0.5}.get(expr, 1.0)
    blink = 0.15 if ph > 0.94 else 1.0
    pdx = -1.2 if expr == "fear" else 0.8
    for ex, w in ((-7, 4.8), (11, 5.2)):
        ctx.save(); ctx.translate(ex, -2); ctx.scale(1, op * blink)
        ctx.arc(0, 0, w, 0, TAU); _c(ctx, (0.97, 0.95, 0.9)); ctx.fill_preserve()
        ctx.set_line_width(1.2); _c(ctx, OUTLINE); ctx.stroke()
        _c(ctx, (0.18, 0.11, 0.07)); ctx.arc(pdx, 0, 2.7, 0, TAU); ctx.fill()
        _c(ctx, (0.02, 0.01, 0.01)); ctx.arc(pdx, 0, 1.5, 0, TAU); ctx.fill()
        ctx.restore()
        _seg(ctx, (ex - w, -2 - w * op * blink * 0.9), (ex + w, -2 - w * op * blink * 0.9), 1.4, OUTLINE, outline=False)
        _c(ctx, (1, 1, 1)); ctx.arc(ex + 1.6, -3.4, 0.9, 0, TAU); ctx.fill()
    b = {"angry": 3.4, "determined": 2.0, "shout": 3.0, "sad": -3.0, "fear": -3.4, "smile": -0.8}.get(expr, 0.3)
    _seg(ctx, (-14, -10 - b * 0.3), (-2, -9 + b), 3.4, HAIR, outline=False)
    _seg(ctx, (5, -9 + b), (18, -10 - b * 0.3), 3.4, HAIR, outline=False)
    if expr in ("angry", "shout", "determined"):
        _seg(ctx, (1, -9), (2.5, -4), 1.1, _sh(skin, 0.62), outline=False)
    if expr == "sad":
        _seg(ctx, (-3, -14), (6, -14), 1, _sh(skin, 0.65), outline=False)
    _poly(ctx, [(3, -3), (9, 8), (3, 10), (1, 8)], _sh(skin, 0.92), lw=1.2)
    _seg(ctx, (-15, 7), (-11, 13), 1, _sh(skin, 0.7), outline=False)
    shapes = {"X": (13, 0.6), "A": (14, 12), "E": (18, 6), "I": (19, 3), "O": (10, 10), "U": (7, 6.5), "F": (15, 2.6)}
    mw, mh = shapes.get(mouth, (13, 0.6))
    if expr == "shout":
        mw, mh = max(mw, 15), max(mh, 12)
    my = 17; mx = 4
    # ria mép nằm trên môi, hai đầu rủ xuống hai bên khóe
    _poly(ctx, [(-5, my - 6.5), (4, my - 7.5), (13, my - 6.5), (mx + mw / 2 + 2, my + 1), (11, my - 3.5), (4, my - 4.5),
                (-3, my - 3.5), (mx - mw / 2 - 2, my + 1)], BEARD, lw=1)
    cu = {"smile": -2.5, "sad": 2.4, "fear": 1.4, "angry": 1.2}.get(expr, 0)
    if mh < 1.5:
        ctx.move_to(mx - mw / 2, my + cu); ctx.curve_to(mx - 2, my + 1.2, mx + 2, my + 1.2, mx + mw / 2, my + cu)
        ctx.set_line_width(2.6); _c(ctx, LIP); ctx.stroke()
    else:
        ctx.save(); ctx.translate(mx, my + mh / 2 - 1); ctx.scale(mw / 2, mh / 2); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _c(ctx, (0.25, 0.05, 0.04)); ctx.fill_preserve(); ctx.set_line_width(2); _c(ctx, (0.55, 0.22, 0.18)); ctx.stroke()
        if mouth in ("E", "I", "F", "A") or expr == "shout":
            t = min(3.0, mh * 0.4)
            _poly(ctx, [(mx - mw * 0.36, my - 0.8), (mx + mw * 0.36, my - 0.8), (mx + mw * 0.3, my + t), (mx - mw * 0.3, my + t)],
                  (0.97, 0.95, 0.9), outline=False)
        if mouth in ("A", "O") or expr == "shout":
            _c(ctx, (0.80, 0.34, 0.30)); ctx.arc(mx, my + mh - 2, mw * 0.28, math.pi, TAU); ctx.fill()
        if mouth == "F":
            _seg(ctx, (mx - mw / 2, my + 2.6), (mx + mw / 2, my + 2.6), 2.4, _sh(skin, 0.78), outline=False)
        if mouth == "U":
            ctx.save(); ctx.translate(mx, my + mh / 2 - 1); ctx.scale(mw / 2 + 2.2, mh / 2 + 2.2); ctx.arc(0, 0, 1, 0, TAU)
            ctx.restore(); ctx.set_line_width(1.8); _c(ctx, _sh(skin, 0.68)); ctx.stroke()
    beard_y = my + max(mh, 1.5) + 2.5
    _poly(ctx, [(-5, beard_y), (0, beard_y + 1.5), (8, beard_y + 1.5), (13, beard_y), (9, beard_y + 20), (4, beard_y + 26),
                (-1, beard_y + 19)], BEARD, lw=1.4)
    for k in (0, 4, 8):
        _seg(ctx, (k, beard_y + 5), (k + 0.5, beard_y + 18), 0.8, (0.42, 0.38, 0.36), outline=False)
    if expr == "fear":
        _circle(ctx, 19, -13, 2, (0.75, 0.88, 1.0), lw=0.8)
    # mũ đầu hổ
    ctx.move_to(-27, -15); ctx.curve_to(-30, -48, 30, -50, 27, -15); ctx.close_path()
    g = cairo.LinearGradient(-20, -16, 22, -44)
    g.add_color_stop_rgb(0, *_sh(metal, 0.65)); g.add_color_stop_rgb(0.6, *metal); g.add_color_stop_rgb(1, *_sh(metal, 1.35))
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(2.4); _c(ctx, OUTLINE); ctx.stroke()
    for ex in (-14, 15):
        _poly(ctx, [(ex - 6, -38), (ex, -50), (ex + 6, -38)], metal, lw=1.6)
        _poly(ctx, [(ex - 3, -39), (ex, -46), (ex + 3, -39)], trim, outline=False)
    for k in (-10, -3, 4, 11):
        _seg(ctx, (k, -44), (k + 2, -37), 1.8, (0.14, 0.12, 0.11), outline=False)
    for ex in (-8, 10):
        _poly(ctx, [(ex - 5, -29), (ex + 5, -31), (ex + 3, -26), (ex - 4, -26)], GOLD, lw=1.2)
        _seg(ctx, (ex, -30), (ex, -26.5), 1.4, (0.05, 0.03, 0.02), outline=False)
    _seg(ctx, (-28, -18), (28, -18), 4.5, _sh(metal, 0.85))
    for fx in (-18, -12, 14, 20):
        _poly(ctx, [(fx - 2, -17), (fx + 2, -17), (fx, -14)], (0.95, 0.93, 0.85), lw=0.8)
    _seg(ctx, (-28, -18), (28, -18), 1.2, trim, outline=False)
    _seg(ctx, (0, -48), (-2, -55), 3, metal)
    for dx in (-6, -2, 2):
        _seg(ctx, (-2, -55), (-2 + dx * 2.2, -47 + abs(dx)), 2.4, trim, outline=False)
    for sx in (-1, 1):
        x0 = sx * 25
        _gpoly(ctx, [(x0, -16), (x0 + sx * 5, -16), (x0 + sx * 4, 10), (x0 - sx, 6)], _sh(metal, 0.9), lw=1.4)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải; anim idle|walk|run|attack|die|dead.
       view="bust": cận cảnh, gốc giữa ngực. expr: neutral|angry|determined|sad|shout|smile|fear.
       mouth: X|A|E|I|O|U|F (khẩu hình tiếng Việt)."""
    ph = (ph or 0.0) % 1.0
    mouth = (mouth or "X").upper()[:1]
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        ctx.scale(META["height"], META["height"])
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
