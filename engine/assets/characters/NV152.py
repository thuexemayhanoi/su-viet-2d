# -*- coding: utf-8 -*-
"""NV152 - Bùi Bị, tướng Lam Sơn (1426), cưỡi ngựa cầm giáo.
Vẽ bằng pycairo theo kiểu cắt giấy: viền nâu sẫm, mảng màu phẳng, ánh sáng từ trên-trái."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV152", "ten": "Bùi Bị", "height": 1.0}

TAU = math.tau
IDENT = hex2rgb("#27AE60")
WOOD = (0.45, 0.30, 0.15)
IRON = (0.78, 0.78, 0.80)
BEARD = (0.10, 0.08, 0.07)
BROWC = (0.08, 0.06, 0.05)
MOUTH_IN = (0.22, 0.05, 0.05)
LIP = (0.50, 0.22, 0.18)
TEETH = (0.95, 0.93, 0.85)
EYE_W = (0.97, 0.95, 0.90)
HORSE = (0.36, 0.23, 0.14)
LIGHT = (1.0, 0.95, 0.85)

# expr -> (lông mày sau, lông mày trước, độ sụp mí, độ cong khóe miệng, nếp trán)
EXPR = {
    "neutral":    (-4.8, -4.8, 0.0, 0.0, 0.0),
    "angry":      (-8.4, 0.0, 3.4, 1.2, 1.6),
    "determined": (-7.0, -2.6, 1.8, 0.4, 0.8),
    "sad":        (-2.2, -8.6, -1.2, 2.2, 0.3),
    "shout":      (-8.6, -5.0, 0.4, 0.0, 1.4),
    "smile":      (-5.4, -5.4, -1.0, -2.2, 0.0),
    "fear":       (-9.0, -8.6, -1.6, 0.6, 1.4),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _curve(ctx, pts, w, rgb):
    ctx.move_to(*pts[0])
    ctx.curve_to(*pts[1], *pts[2], *pts[3])
    ctx.set_line_width(w)
    ctx.set_line_cap(1)
    _c(ctx, rgb)
    ctx.stroke()


def _shadow(ctx, cx, w):
    ctx.save()
    ctx.translate(cx + 22, 1)
    ctx.scale(w * 0.9, 0.09)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, (0.05, 0.03, 0.02), 0.35)
    ctx.fill()


# ---------------------------------------------------------------- khuôn mặt
def _eye(ctx, cx, cy, lid, expr, k):
    if expr == "smile":
        ctx.arc(cx, cy + 1.0 * k, 2.2 * k, math.pi * 1.15, math.pi * 1.85)
        ctx.set_line_width(1.3)
        _c(ctx, BROWC)
        ctx.stroke()
        return
    hh = (2.3 if expr in ("fear", "shout") else 1.8) * k
    ww = 2.8 * k
    _poly(ctx, [(cx - ww, cy - hh), (cx + ww, cy - hh), (cx + ww, cy + hh), (cx - ww, cy + hh)],
          EYE_W, outline=False)
    _poly(ctx, [(cx - ww - 0.2, cy - hh - 0.2), (cx + ww + 0.2, cy - hh - 0.2),
                (cx + ww + 0.2, cy - hh + 1.0 * k + lid * 0.5 * k),
                (cx - ww - 0.2, cy - hh + 1.0 * k - lid * 0.5 * k)],
          BROWC, outline=False)
    pr = 0.8 if expr == "fear" else 1.05
    _circle(ctx, cx + 0.6 * k, cy + 0.4 * k, pr * k, BROWC, outline=False)
    _circle(ctx, cx + 0.2 * k, cy - 0.1 * k, 0.3 * k, EYE_W, outline=False)


def _mouth(ctx, mouth, expr):
    mx, my = 3.4, 6.4
    cd = EXPR[expr][3]
    if expr == "shout" and mouth == "X":
        mouth = "A"
    ctx.save()
    ctx.translate(mx, my)
    ctx.scale(1.3, 1.3)
    ctx.translate(-mx, -my)
    if mouth == "X":
        _curve(ctx, [(mx - 2.6, my + cd * 0.6), (mx - 0.6, my + 0.6), (mx + 0.6, my + 0.6),
                     (mx + 2.6, my + cd * 0.6)], 1.8, LIP)
    elif mouth == "A":
        rx, ry = (2.6, 3.4) if expr == "shout" else (2.3, 2.9)
        ctx.save(); ctx.translate(mx, my + 0.8); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _c(ctx, MOUTH_IN); ctx.fill_preserve()
        ctx.set_line_width(1.0); _c(ctx, LIP); ctx.stroke()
        _poly(ctx, [(mx - 1.8, my - 1.4), (mx + 1.8, my - 1.4), (mx + 1.5, my - 0.3), (mx - 1.5, my - 0.3)],
              TEETH, outline=False)
    elif mouth == "E":
        ctx.save(); ctx.translate(mx, my + 0.2); ctx.scale(3.0, 1.5); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _c(ctx, MOUTH_IN); ctx.fill()
        _seg(ctx, (mx - 3.0, my + 0.2 + cd * 0.4), (mx + 3.0, my + 0.2 + cd * 0.4), 1.0, LIP, outline=False)
        _seg(ctx, (mx - 2.2, my - 0.5), (mx + 2.2, my - 0.5), 0.9, TEETH, outline=False)
    elif mouth == "I":
        _poly(ctx, [(mx - 3.2, my - 0.3), (mx, my - 1.0), (mx + 3.2, my - 0.4), (mx, my + 1.0)], MOUTH_IN, outline=False)
        _seg(ctx, (mx - 3.2, my - 0.3), (mx + 3.2, my - 0.4), 1.0, TEETH, outline=False)
    elif mouth == "O":
        ctx.save(); ctx.translate(mx, my + 0.4); ctx.scale(1.8, 2.2); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _c(ctx, MOUTH_IN); ctx.fill_preserve()
        ctx.set_line_width(1.1); _c(ctx, LIP); ctx.stroke()
    elif mouth == "U":
        _circle(ctx, mx + 0.6, my, 2.0, LIP, outline=False)
        _circle(ctx, mx + 0.6, my, 0.9, MOUTH_IN, outline=False)
    elif mouth == "F":
        _curve(ctx, [(mx - 2.6, my + cd * 0.6), (mx - 0.6, my + 0.7), (mx + 0.6, my + 0.7),
                     (mx + 2.6, my + cd * 0.6)], 1.5, LIP)
        _poly(ctx, [(mx - 1.8, my - 0.3), (mx + 1.8, my - 0.3), (mx + 1.6, my + 0.8), (mx - 1.6, my + 0.8)],
              TEETH, outline=False)
    ctx.restore()


def _face(ctx, kit, expr, mouth, skin, lw):
    bb, bf, lid, cd, wrinkle = EXPR.get(expr, EXPR["neutral"])
    _circle(ctx, 0, 0, 10, skin, lw=lw)
    _circle(ctx, -4.5, -4.5, 4.2, mix(skin, LIGHT, 0.32), outline=False)
    _poly(ctx, [(4.0, -2.0), (10.0, -3.0), (10.0, 5.0), (5.5, 6.5)], shade(skin, 0.78), outline=False)
    _poly(ctx, [(-9, -1), (-6, -6), (-6.5, 2), (-9.5, 3)], BEARD, outline=False)
    _circle(ctx, -7.4, 1.8, 1.7, shade(skin, 0.85), outline=False)         # tai (không viền)
    _seg(ctx, (-2.2, bb), (6.6, bf), 2.8, BROWC, outline=False)
    if wrinkle > 0:
        for y in (-8.4, -7.2):
            _seg(ctx, (-2.0, y), (4.5, y - 0.3), 0.6, shade(skin, 0.6), outline=False)
    _eye(ctx, 3.8, -1.8, lid, expr, 1.2)
    _eye(ctx, -0.8, -2.0, lid, expr, 1.0)
    _seg(ctx, (5.2, -1.0), (7.3, 2.6), 1.2, shade(skin, 0.75), outline=False)
    if expr in ("angry", "determined", "sad"):                              # nếp mũi-má
        _curve(ctx, [(1.0, 2.2), (1.8, 4.0), (2.0, 5.0), (1.2, 6.2)], 0.7, shade(skin, 0.6))
    # ria mép + râu cằm: nét nhận dạng
    _poly(ctx, [(0.2, 3.9), (4.0, 3.6), (8.4, 4.4), (5.0, 5.2), (1.5, 5.0)], BEARD, outline=False)
    _poly(ctx, [(-5.5, 8.0), (-1.5, 9.8), (3.0, 10.4), (7.0, 9.0), (5.5, 12.0),
                (1.0, 13.0), (-3.5, 11.0)], BEARD, lw=lw * 0.8)
    _mouth(ctx, mouth, expr)


def _helmet(ctx, kit, lw):
    bronze = mix(hex2rgb(kit.get("mau_giap", "#5D4037")), (0.85, 0.62, 0.25), 0.55)
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    _seg(ctx, (1, -23), (4.5, -14), 2.6, IDENT, outline=False)
    _poly(ctx, [(-10, -8.5), (10, -8.5), (1, -23)], bronze, lw=lw)
    _poly(ctx, [(1, -23), (1, -8.5), (7.5, -8.5)], shade(bronze, 0.7), outline=False)
    _seg(ctx, (-3, -19), (-5, -11), 1.2, mix(bronze, LIGHT, 0.6), outline=False)
    _poly(ctx, [(-11.5, -8.5), (12.5, -8.5), (12, -6.4), (-11, -6.4)], trim, lw=lw * 0.8)


def _head(ctx, kit, expr, mouth, cx, cy, s):
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    lw = 2.0 / s
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(s, s)
    _face(ctx, kit, expr, mouth, skin, lw)
    _helmet(ctx, kit, lw)
    ctx.restore()


# ---------------------------------------------------------------- thân người
def _arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    _seg(ctx, sh, e, 7.5, col)
    _seg(ctx, e, h, 6.5, col)
    _seg(ctx, e, h, 2, mix(col, LIGHT, 0.2), outline=False)
    _circle(ctx, h[0], h[1], 3.4, skin, lw=1)
    return h, a[0] + a[1]


def _spear(ctx, hand, ang, ph=0.0, attacking=False):
    thrust = 10 * math.sin(math.pi * ph) if attacking else 0.0
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    back = (hand[0] - d[0] * 30, hand[1] - d[1] * 30)
    tip = (hand[0] + d[0] * (85 + thrust), hand[1] + d[1] * (85 + thrust))
    _seg(ctx, back, tip, 3.2, WOOD)
    b = (tip[0] - d[0] * 6, tip[1] - d[1] * 6)
    _poly(ctx, [(tip[0] + d[0] * 14, tip[1] + d[1] * 14), (b[0] + n[0] * 4.5, b[1] + n[1] * 4.5),
                (b[0] - n[0] * 4.5, b[1] - n[1] * 4.5)], IRON, lw=1.2)
    c = (hand[0] + d[0] * 70, hand[1] + d[1] * 70)
    _seg(ctx, (c[0] + n[0] * 4, c[1] + n[1] * 4),
         (c[0] - d[0] * 10 + n[0] * 8, c[1] - d[1] * 10 + n[1] * 8), 3, IDENT, outline=False)


def _torso(ctx, kit, hip, sh, n, skin):
    cloth = hex2rgb(kit.get("mau_ao", "#1B5E20"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    _poly(ctx, [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
                (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])], cloth)
    _seg(ctx, (sh[0] - 5 * n[0] - 3, sh[1] + 6), (hip[0] - 5 * n[0] - 3, hip[1] - 4), 3.5, mix(cloth, LIGHT, 0.32), outline=False)
    _seg(ctx, (sh[0] + 7 * n[0], sh[1] + 6), (hip[0] + 8 * n[0], hip[1] - 4), 4, shade(cloth, 0.55), outline=False)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, armor, lw=1.5)
    for i in range(1, 3):
        t = i / 3
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1, shade(armor, 0.6), outline=False)
    _seg(ctx, mix(vest[0], vest[3], 0.2), mix(vest[0], vest[1], 0.25), 1.8, mix(armor, LIGHT, 0.4), outline=False)
    _seg(ctx, (sh[0] - 7 * n[0], sh[1] - 4), (hip[0] + 9 * n[0], hip[1] + 6), 4, IDENT, outline=False)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 15),
                (hip[0] - 15, hip[1] + 15)], shade(cloth, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, trim, outline=False)


def _rider(ctx, kit, anim, ph, p, riding, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#1B5E20"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    pants = shade(cloth, 0.6)
    hip = (-4, -120) if riding else (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, col):
        if riding:
            k = (hip[0] + 16, hip[1] + 8)
            f = (hip[0] + 22, hip[1] + 26)
        else:
            k = _pt(hip, lg[0], 25)
            f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col)
        _seg(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.15, 0.10, 0.07), lw=1)

    leg(p["legB"], shade(pants, 0.7))
    _arm(ctx, sh, p["armB"], shade(cloth, 0.7), shade(skin, 0.8))
    _torso(ctx, kit, hip, sh, n, skin)
    leg(p["legF"], pants)
    hF, aF = _arm(ctx, sh, p["armF"], cloth, skin)
    if anim != "dead":
        _spear(ctx, hF, aF, ph, attacking=(anim == "attack"))
    _head(ctx, kit, expr, mouth, head[0], head[1], 1.05)


def _horse(ctx, kit, anim, ph):
    run = anim in ("run", "attack")
    s = math.sin(TAU * ph)
    bob = (5 if run else 1.5) * abs(s)
    amp = 30 if run else 14
    dark = shade(HORSE, 0.7)
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    cloth = hex2rgb(kit.get("mau_co", "#1B5E20"))

    def legs(xs, col, offs):
        for x, off in zip(xs, offs):
            a = amp * math.sin(TAU * (ph + off))
            top = (x, -72 - bob)
            k = _pt(top, a, 32)
            f = _pt(k, a - (22 if a > 0 else 3), 30)
            _seg(ctx, top, k, 14, col)
            _seg(ctx, k, f, 10, col)
            _poly(ctx, [(f[0] - 5, f[1] - 1), (f[0] + 7, f[1] - 1), (f[0] + 7, f[1] + 3), (f[0] - 5, f[1] + 3)],
                  (0.1, 0.07, 0.05), lw=1)

    legs((-48, 40), dark, (0.5, 0.0))
    ctx.move_to(-70, -92 - bob)
    ctx.curve_to(-88, -84, -92, -56 + 6 * s, -84, -44 + 6 * s)
    ctx.set_line_width(7); _c(ctx, (0.1, 0.07, 0.05)); ctx.stroke()
    ctx.save(); ctx.translate(-5, -88 - bob); ctx.scale(1.0, 0.5); ctx.arc(0, 0, 70, 0, TAU); ctx.restore()
    _c(ctx, HORSE); ctx.fill_preserve(); ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    _seg(ctx, (-55, -116 - bob), (38, -118 - bob), 9, shade(HORSE, 1.4), outline=False)
    _seg(ctx, (-60, -84 - bob), (40, -80 - bob), 8, shade(HORSE, 0.55), outline=False)
    nod = 4 * s if run else 0
    _poly(ctx, [(34, -104 - bob), (58, -146 - bob + nod), (86, -138 - bob + nod), (66, -92 - bob)], HORSE)
    _poly(ctx, [(48, -100 - bob), (66, -92 - bob), (80, -128 - bob + nod), (70, -132 - bob + nod)],
          shade(HORSE, 0.75), outline=False)                                                   # bóng cổ
    _poly(ctx, [(64, -148 - bob + nod), (102, -128 - bob + nod), (98, -112 - bob + nod), (68, -124 - bob + nod)], HORSE)
    _poly(ctx, [(60, -152 - bob + nod), (63, -166 - bob + nod), (68, -150 - bob + nod)], shade(HORSE, 0.8), lw=1.2)
    _seg(ctx, (60, -148 - bob + nod), (36, -104 - bob), 7, BEARD, outline=False)
    _seg(ctx, (74, -140 - bob + nod), (96, -122 - bob + nod), 2, (0.7, 0.15, 0.1), outline=False)   # dây cương
    _seg(ctx, (96, -122 - bob + nod), (20, -108 - bob), 1.2, (0.7, 0.15, 0.1), outline=False)
    _circle(ctx, 98, -120 - bob + nod, 1.5, (0.05, 0.03, 0.02), outline=False)             # lỗ mũi
    _circle(ctx, 86, -134 - bob + nod, 2.4, (0.02, 0.02, 0.02), outline=False)
    legs((-38, 50), HORSE, (0.0, 0.5))
    _poly(ctx, [(-28, -110 - bob), (22, -110 - bob), (18, -94 - bob), (-24, -94 - bob)], cloth)
    _seg(ctx, (-28, -96 - bob), (22, -96 - bob), 3, trim, outline=False)


# ---------------------------------------------------------------- bán thân
def _bust(ctx, kit, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#1B5E20"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    bob = 1.0 * math.sin(TAU * ph)
    ctx.translate(0, bob)
    _poly(ctx, [(-7, -30), (7, -30), (9, -8), (-9, -8)], shade(skin, 0.85), outline=False)
    _poly(ctx, [(-9, -24), (9, -24), (9, -17), (-9, -17)], shade(skin, 0.6), outline=False)
    _poly(ctx, [(-44, -2), (-22, -14), (-20, 2), (-40, 24)], cloth)
    _poly(ctx, [(44, -2), (22, -14), (20, 2), (40, 24)], shade(cloth, 0.85))
    _circle(ctx, -36, 14, 7, armor, lw=2)
    _circle(ctx, 36, 14, 7, shade(armor, 0.8), lw=2)
    _poly(ctx, [(-48, 40), (-44, -6), (-22, -14), (0, -16), (22, -14), (44, -6), (48, 40)], cloth)
    _seg(ctx, (-38, -2), (-30, 30), 4, mix(cloth, LIGHT, 0.32), outline=False)
    _poly(ctx, [(-34, 40), (-30, 0), (0, -4), (30, 0), (34, 40)], armor, lw=2)
    for y in (8, 18, 28):
        _seg(ctx, (-31, y), (31, y), 1.2, shade(armor, 0.65), outline=False)
    _seg(ctx, (-22, -14), (0, -8), 2.5, trim, outline=False)
    _seg(ctx, (0, -8), (22, -14), 2.5, trim, outline=False)
    _seg(ctx, (-30, 22), (30, 30), 7, IDENT, outline=False)
    _head(ctx, kit, expr, mouth, 0, -40, 2.6)


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân cưỡi ngựa (gốc = chạm đất); view="bust": cận cảnh (gốc = giữa ngực)."""
    if expr not in EXPR:
        expr = "neutral"
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, ph % 1.0, expr, mouth)
        ctx.restore()
        return
    if anim in ("die", "dead"):
        p = pose(anim, ph, "thrust")
        _shadow(ctx, 0, 90)
        ctx.save()
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
        ctx.translate(10, 0)
        _rider(ctx, kit, anim, ph, p, False, expr, mouth)
        ctx.restore()
    else:
        mounted_anim = anim if anim in ("idle", "walk", "run", "attack") else "idle"
        p = pose(mounted_anim, ph, "thrust")
        if mounted_anim != "attack":
            sw = 4 * math.sin(TAU * ph)
            p["armF"] = (68 + sw, 16)
            p["armB"] = (22 - sw, 38)
            p["lean"] = 6 if mounted_anim != "idle" else 3
        _shadow(ctx, 0, 125)
        _horse(ctx, kit, mounted_anim, ph)
        _rider(ctx, kit, mounted_anim, ph, p, True, expr, mouth)
    ctx.restore()
