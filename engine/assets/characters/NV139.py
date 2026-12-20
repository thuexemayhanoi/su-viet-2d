# -*- coding: utf-8 -*-
"""NV139 - Nguyễn Chích, tướng Lam Sơn (1424), người hiến kế đánh Nghệ An.
Cắt giấy 2D bằng cairo. Áo vải xanh lá, khăn đầu, cưỡi ngựa, cầm giáo, râu dê ngắn."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV139", "ten": "Nguyễn Chích", "height": 1.0}

TAU = math.tau
EYE_W = (0.98, 0.97, 0.94)
DARK = (0.08, 0.05, 0.04)
WOOD = (0.45, 0.30, 0.15)
IRON = (0.75, 0.75, 0.78)
BEARD = (0.12, 0.10, 0.09)
MOUTH_IN = (0.25, 0.08, 0.06)

VISEME = {"X": (0.0, 8.0, "closed"), "A": (10.0, 8.5, "round"), "E": (4.5, 12.0, "wide"),
          "I": (2.5, 13.0, "wide"), "O": (9.0, 5.0, "round"), "U": (5.0, 4.5, "pout"),
          "F": (3.5, 9.0, "teeth")}
CORNER = {"neutral": 0.0, "angry": 1.0, "determined": 0.5, "sad": 2.5,
          "shout": 0.0, "smile": -2.5, "fear": 1.0}
OPEN = {"neutral": 1.0, "angry": 0.75, "determined": 0.85, "sad": 0.8,
        "shout": 1.25, "smile": 1.0, "fear": 1.35}
TILT = {"neutral": 0.0, "angry": 1.3, "determined": 0.5, "sad": -0.9,
        "shout": 0.0, "smile": 0.0, "fear": -0.2}
BROW = {"neutral": (0, 0, 2.2), "angry": (5, -2, 3.0), "determined": (1, 0, 2.8),
        "sad": (-5, 0, 2.2), "shout": (-3, -4, 2.2), "smile": (-1, -2, 2.0), "fear": (-6, -6, 2.0)}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _shadow(ctx, cx, w):
    ctx.save(); ctx.translate(cx, 0); ctx.scale(w, 8)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, (0.0, 0.0, 0.0), 0.38); ctx.fill()


def _disc(ctx, x, y, r, rgb, a=1.0):
    ctx.arc(x, y, r, 0, TAU); _c(ctx, rgb, a); ctx.fill()


def _face(ctx, expr, mouth, skin, wrap):
    """Mặt: bán kính đầu 20, tâm (0,0), nhìn sang phải, sáng từ trên-trái."""
    ctx.save()
    ctx.arc(0, 0, 20, 0, TAU); ctx.clip()
    _disc(ctx, 0, 0, 20, shade(skin, 0.72))
    _disc(ctx, -3.5, -4.5, 15, skin)
    _disc(ctx, -6, -8, 6, mix(skin, (1, 1, 0.95), 0.4), 0.55)
    _poly(ctx, [(6, 4), (22, 4), (22, 22), (6, 22)], shade(skin, 0.62), outline=False)
    ctx.restore()
    ctx.arc(0, 0, 20, 0, TAU); _c(ctx, OUTLINE); ctx.set_line_width(1.6); ctx.stroke()
    _circle(ctx, -3, 3, 4, shade(skin, 0.85), lw=1.2)
    ctx.new_path()
    ctx.arc(0, 0, 21, -math.pi * 0.95, -math.pi * 0.02)
    ctx.arc_negative(0, 0, 12, -math.pi * 0.02, -math.pi * 0.95)
    ctx.close_path(); _c(ctx, wrap); ctx.fill_preserve()
    ctx.set_line_width(1.4); _c(ctx, OUTLINE); ctx.stroke()
    _seg(ctx, (-8, -12), (10, -17), 1.4, mix(wrap, (1, 1, 1), 0.35), outline=False)
    _poly(ctx, [(-15, -14), (-31, -7), (-28, 3), (-13, -6)], shade(wrap, 0.85), lw=1.2)
    bi, bo, bw = BROW.get(expr, BROW["neutral"])
    _seg(ctx, (1, -9 + bo), (8, -9 + bi), bw, DARK, outline=False)
    _seg(ctx, (9, -9 + bi), (16, -9 + bo), bw, DARK, outline=False)
    op, tl = OPEN.get(expr, 1.0), TILT.get(expr, 0.0)
    for x, sg in ((4, 1), (12, -1)):
        if expr == "smile":
            ctx.arc(x, -2, 3.0, math.pi * 1.15, math.pi * 1.85)
            ctx.set_line_width(1.6); _c(ctx, DARK); ctx.stroke()
            continue
        ry = 2.4 * op
        ctx.save(); ctx.translate(x, -3); ctx.scale(2.8, ry)
        ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _c(ctx, EYE_W); ctx.fill()
        _circle(ctx, x + 0.5 * sg, -3, 1.6 if expr != "fear" else 1.0, DARK, outline=False)
        _disc(ctx, x + 0.5 * sg - 0.6, -3.7, 0.5, EYE_W)
        _seg(ctx, (x - 3 * sg, -3 - ry * 0.6 - tl), (x + 3 * sg, -3 - ry * 0.6 + tl), 1.6, DARK, outline=False)
    _seg(ctx, (14, -1), (17, 5), 1.4, shade(skin, 0.6), outline=False)
    _seg(ctx, (13, 6), (17, 6), 1.3, shade(skin, 0.6), outline=False)
    _seg(ctx, (10, 9), (14, 11), 1.0, shade(skin, 0.7), outline=False)
    if expr == "smile":
        _disc(ctx, 8, 6, 3.5, (0.85, 0.45, 0.35), 0.8)
    oh, mw, kind = VISEME.get(mouth, VISEME["X"])
    cy = CORNER.get(expr, 0.0)
    if expr == "angry":
        mw *= 0.9
    cx, cyc = 12, 11 + cy * 0.5
    if kind == "closed":
        L = (cx - mw / 2, 11 + cy); R = (cx + mw / 2, 11 + cy)
        C = (cx, 11 - cy)
        ctx.move_to(*L)
        ctx.curve_to(L[0] + 2 / 3 * (C[0] - L[0]), L[1] + 2 / 3 * (C[1] - L[1]),
                     R[0] + 2 / 3 * (C[0] - R[0]), R[1] + 2 / 3 * (C[1] - R[1]), *R)
        ctx.set_line_width(2.0); _c(ctx, DARK); ctx.stroke()
    elif kind == "pout":
        _circle(ctx, cx + 1, cyc, mw * 0.5 + 1.5, mix(skin, DARK, 0.25), outline=False)
        _circle(ctx, cx + 1, cyc, mw * 0.5, MOUTH_IN, lw=1.4)
    elif kind == "wide":
        ctx.save(); ctx.translate(cx, cyc); ctx.scale(mw / 2, max(oh, 1.5) / 2)
        ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _c(ctx, MOUTH_IN); ctx.fill_preserve()
        ctx.set_line_width(1.4); _c(ctx, OUTLINE); ctx.stroke()
        _seg(ctx, (cx - mw * 0.4, cyc - 0.5), (cx + mw * 0.4, cyc - 0.5), 1.0, (0.96, 0.95, 0.9), outline=False)
    else:
        ctx.save(); ctx.translate(cx, cyc); ctx.scale(mw / 2, max(oh, 1.5) / 2)
        ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _c(ctx, MOUTH_IN); ctx.fill_preserve()
        ctx.set_line_width(1.4); _c(ctx, OUTLINE); ctx.stroke()
        if mouth == "A":
            _circle(ctx, cx, cyc + oh * 0.3, mw * 0.3, (0.75, 0.35, 0.35), outline=False)
        if mouth == "F":
            _poly(ctx, [(cx - mw * 0.35, cyc - oh * 0.5), (cx + mw * 0.35, cyc - oh * 0.5),
                        (cx + mw * 0.35, cyc - oh * 0.1), (cx - mw * 0.35, cyc - oh * 0.1)],
                  (0.96, 0.95, 0.9), outline=False)
    _seg(ctx, (9, 8.5), (16, 8.5), 2.2, BEARD, outline=False)
    _poly(ctx, [(2, 17), (14, 16), (11, 28), (4, 26)], BEARD, outline=False)


def _spear(ctx, hand, ang, flag):
    a = math.radians(ang - 8)
    f = (math.sin(a), math.cos(a))
    back = (hand[0] - f[0] * 40, hand[1] - f[1] * 40)
    tip = (hand[0] + f[0] * 95, hand[1] + f[1] * 95)
    _seg(ctx, back, tip, 3, WOOD)
    n = (-f[1], f[0])
    _poly(ctx, [(tip[0] + f[0] * 14, tip[1] + f[1] * 14), (tip[0] + n[0] * 4, tip[1] + n[1] * 4),
                (tip[0] - n[0] * 4, tip[1] - n[1] * 4)], IRON, lw=1.2)
    b = (hand[0] + f[0] * 70, hand[1] + f[1] * 70)
    _poly(ctx, [b, (b[0] + n[0] * 12 - f[0] * 6, b[1] + n[1] * 12 - f[1] * 6),
                (b[0] - f[0] * 14, b[1] - f[1] * 14)], flag, lw=1.0)


def _horse(ctx, coat, anim, ph, cloth, trim):
    run = anim in ("run", "attack")
    s = math.sin(TAU * ph)
    bob = (6 if run else 2) * abs(s)
    amp = 34 if run else 18
    dark = shade(coat, 0.7)

    def legs(items):
        for x, off, col in items:
            a = amp * math.sin(TAU * (ph + off))
            top = (x, -78 - bob); k = _pt(top, a, 36); f = _pt(k, a - (20 if a > 0 else 5), 34)
            _seg(ctx, top, k, 13, col); _seg(ctx, k, f, 10, col)
            _seg(ctx, (f[0] - 4, f[1] + 1), (f[0] + 5, f[1] + 1), 7, DARK, outline=False)

    legs(((-48, 0.5, dark), (44, 0.0, dark)))
    ctx.move_to(-70, -92 - bob); ctx.curve_to(-95, -80, -98, -50 + 6 * s, -92, -40 + 6 * s)
    ctx.set_line_width(8); _c(ctx, DARK); ctx.stroke()
    ctx.save(); ctx.translate(-5, -88 - bob); ctx.scale(1.0, 0.45); ctx.arc(0, 0, 68, 0, TAU); ctx.restore()
    _c(ctx, coat); ctx.fill_preserve(); ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    ctx.save(); ctx.translate(-5, -88 - bob); ctx.scale(1.0, 0.45)
    ctx.arc(0, 0, 68, 0.05, math.pi - 0.05); ctx.restore()
    _c(ctx, dark, 0.5); ctx.fill()
    ctx.save(); ctx.translate(-14, -100 - bob); ctx.scale(1.0, 0.25); ctx.arc(0, 0, 40, 0, TAU); ctx.restore()
    _c(ctx, mix(coat, (1, 1, 0.9), 0.15), 0.5); ctx.fill()
    legs(((-36, 0.0, coat), (54, 0.5, coat)))
    # cổ + bờm + đầu liền khối
    nod = 4 * s if run else 0
    ny = -bob
    _poly(ctx, [(22, -96 + ny), (52, -104 + ny), (84, -142 + ny + nod), (66, -158 + ny + nod), (34, -124 + ny)], coat)
    _poly(ctx, [(66, -160 + ny + nod), (104, -134 + ny + nod), (102, -118 + ny + nod), (84, -116 + ny + nod),
                (72, -128 + ny + nod)], coat)
    _poly(ctx, [(84, -140 + ny + nod), (100, -128 + ny + nod), (98, -120 + ny + nod), (84, -122 + ny + nod)],
          shade(coat, 0.8), outline=False)
    _poly(ctx, [(34, -124 + ny), (66, -160 + ny + nod), (58, -164 + ny + nod), (26, -126 + ny)], DARK, lw=1.2)
    _poly(ctx, [(66, -160 + ny + nod), (70, -172 + ny + nod), (75, -160 + ny + nod)], dark, lw=1.2)
    _disc(ctx, 82, -139 + ny + nod, 2.2, (0, 0, 0))
    _disc(ctx, 101, -124 + ny + nod, 1.4, DARK)
    _poly(ctx, [(-28, -108 - bob), (22, -108 - bob), (18, -94 - bob), (-24, -94 - bob)], cloth)
    _seg(ctx, (-28, -95 - bob), (22, -95 - bob), 3, trim, outline=False)
    return bob


def _rider_full(ctx, kit, anim, ph, p, bob, cloth, trim, skin, expr, mouth):
    armor = hex2rgb(kit.get("mau_giap", "#4E342E"))
    pants = shade(cloth, 0.6)
    hip = (-4, -106 - bob)
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 14)
    kn = (hip[0] + 20, hip[1] + 2)
    ft = (kn[0] + 4, kn[1] + 20)
    _seg(ctx, hip, kn, 10, pants)
    _seg(ctx, kn, ft, 9, pants)
    _seg(ctx, (ft[0] - 2, ft[1] + 2), (ft[0] + 8, ft[1] + 2), 6, (0.12, 0.08, 0.06), outline=False)
    _seg(ctx, (ft[0] - 1, ft[1] + 6), (ft[0] + 3, ft[1] + 14), 2, IRON, outline=False)

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 8, col); _seg(ctx, e, h, 7, col)
        _circle(ctx, h[0], h[1], 3.6, skin, lw=1)
        return h, a[0] + a[1]

    flag = hex2rgb(kit.get("mau_co", "#1B5E20"))
    hB, aB = arm(p["armB"], shade(cloth, 0.8))
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, cloth)
    _poly(ctx, [(hip[0] + 4, hip[1] - 10), (sh[0] + 6, sh[1] + 2), (sh[0] + 9, sh[1] + 2), (hip[0] + 11, hip[1] - 10)],
          shade(cloth, 0.7), outline=False)
    _poly(ctx, [(sh[0] - 8 * n[0], sh[1] + 2), (sh[0] + 7 * n[0], sh[1] + 2),
                (hip[0] + 8 * n[0], hip[1] + 4), (hip[0] - 8 * n[0], hip[1] + 4)], armor, lw=1.2)
    _seg(ctx, (hip[0] - 12, hip[1] + 10), (hip[0] + 12, hip[1] + 10), 3, trim, outline=False)
    if anim == "attack":
        _spear(ctx, hB, aB, flag)
    ctx.save(); ctx.translate(head[0], head[1]); ctx.scale(0.62, 0.62)
    _face(ctx, expr, mouth, skin, hex2rgb(kit.get("mau_ao", "#2E7D32")))
    ctx.restore()
    hF, aF = arm(p["armF"], cloth)
    if anim != "attack":
        _spear(ctx, hF, aF, flag)


def _full(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#2E7D32"))
    trim = hex2rgb(kit.get("mau_vien", "#A5D6A7"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    coat = (0.42, 0.28, 0.16)
    base = {"idle": "idle", "walk": "walk", "run": "run", "attack": "attack"}.get(anim, "idle")
    p = pose(base, ph, "thrust")
    k = min(1.0, ph * 1.3) if anim == "die" else (1.0 if anim == "dead" else 0.0)
    _shadow(ctx, 0, 150)
    ctx.save()
    if k:  # ngựa gục xuống: nghiêng và lún thấp, vẫn chạm đất
        ctx.translate(40, 0); ctx.rotate(-0.28 * k); ctx.scale(1.0, 1 - 0.45 * k); ctx.translate(-40, 0)
    bob = _horse(ctx, coat, base, ph, cloth, trim)
    _rider_full(ctx, kit, base, ph, p, bob, cloth, trim, skin, expr, mouth)
    ctx.restore()


def _bust(ctx, kit, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#2E7D32"))
    trim = hex2rgb(kit.get("mau_vien", "#A5D6A7"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    armor = hex2rgb(kit.get("mau_giap", "#4E342E"))
    bob = 1.2 * math.sin(TAU * ph)
    _poly(ctx, [(-10, -42 + bob), (10, -42 + bob), (11, -26), (-11, -26)], shade(skin, 0.7), outline=False)
    _poly(ctx, [(-46, 70), (-44, -18 + bob), (-18, -30 + bob), (18, -30 + bob), (44, -18 + bob), (46, 70)], cloth)
    _poly(ctx, [(18, -30 + bob), (44, -18 + bob), (46, 70), (22, 70)], shade(cloth, 0.7), outline=False)
    _poly(ctx, [(-44, -18 + bob), (-18, -30 + bob), (-14, -14), (-40, 0)], mix(cloth, (1, 1, 0.9), 0.15), outline=False)
    _seg(ctx, (-30, -22 + bob), (-22, 20), 1.6, shade(cloth, 0.6), outline=False)
    _seg(ctx, (30, -22 + bob), (24, 20), 1.6, shade(cloth, 0.6), outline=False)
    _poly(ctx, [(-30, -26 + bob), (30, -26 + bob), (26, 0), (-26, 0)], armor, lw=1.5)
    _seg(ctx, (-30, -24 + bob), (30, -24 + bob), 2.5, trim, outline=False)
    _seg(ctx, (-18, -30 + bob), (0, -4), 2, trim, outline=False)
    if expr in ("shout", "determined", "angry"):
        lift = -20 if expr == "shout" else -8
        el = (56, 16 + bob + lift * 0.4)
        _poly(ctx, [(34, -30 + bob), (48, -26 + bob), (el[0] + 4, el[1]), (el[0] - 6, el[1] + 4), (36, -6 + bob)], cloth)
        _poly(ctx, [(el[0] - 8, el[1] - 9), (el[0] + 6, el[1] - 9), (el[0] + 8, el[1] - 2),
                    (el[0] + 7, el[1] + 5), (el[0] - 7, el[1] + 5)], skin, lw=1.2)
        for k in range(3):
            yy = el[1] - 6 + k * 4
            _seg(ctx, (el[0] - 6, yy), (el[0] + 6, yy), 1.0, shade(skin, 0.6), outline=False)
        _poly(ctx, [(el[0] - 8, el[1] - 4), (el[0] - 2, el[1] - 9), (el[0] - 1, el[1] - 2)], skin, lw=0.8)
    ctx.save(); ctx.translate(0, -66 + bob); ctx.scale(1.3, 1.3)
    _face(ctx, expr, mouth, skin, cloth)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân (gốc ở chân); view="bust": nửa người.
    expr: neutral|angry|determined|sad|shout|smile|fear; mouth: X|A|E|I|O|U|F."""
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, ph % 1.0, expr, mouth)
    else:
        _full(ctx, kit, anim, ph % 1.0, expr, mouth)
    ctx.restore()
