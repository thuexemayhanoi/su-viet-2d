# -*- coding: utf-8 -*-
"""NV050 Đinh Công Trứ – nha tướng thời Ngô (931–937), cưỡi ngựa, cầm giáo.
Cutout 2D bằng cairo. Gốc tọa độ = điểm chạm đất (view full) hoặc giữa ngực (view bust).
Ánh sáng: một nguồn từ phía trên-trái; mặt phải và mặt dưới tối hơn."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose)

META = {"id": "NV050", "ten": "Đinh Công Trứ", "height": 1.0, "mau": "#2874A6"}

TAU = math.tau
CHAR_BLUE = hex2rgb("#2874A6")
DARK_FACE = (0.12, 0.08, 0.06)
HAIR = (0.10, 0.08, 0.07)

VISEME = {"A": (2.1, 2.2), "E": (2.5, 1.5), "I": (3.0, 0.8),
          "O": (1.5, 1.7), "U": (1.2, 1.2)}

EXPR = {
    "neutral":    (1.0, (-4.8, -4.6), 0.0),
    "angry":      (0.6, (-5.4, -2.4), 0.8),
    "determined": (0.7, (-4.9, -3.5), 0.4),
    "sad":        (0.9, (-3.8, -6.6), 1.1),
    "shout":      (1.3, (-5.8, -3.0), 0.3),
    "smile":      (0.5, (-4.8, -4.8), -1.2),
    "fear":       (1.4, (-6.2, -6.8), 0.6),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _lit(ctx, pts, rgb, lw=2.0):
    _poly(ctx, pts, shade(rgb, 0.66), lw=lw)
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    inner = [(cx + (x - cx) * 0.84 - 1.4, cy + (y - cy) * 0.84 - 1.4) for x, y in pts]
    _poly(ctx, inner, rgb, outline=False)
    _poly(ctx, [(cx - 1.0, cy - 1.0), (cx + 2.0, cy - 1.0), (cx + 0.5, cy + 0.5)],
          mix(rgb, (1, 1, 1), 0.18), outline=False)


def _litc(ctx, x, y, r, rgb):
    _circle(ctx, x, y, r, shade(rgb, 0.66))
    _circle(ctx, x - r * 0.18, y - r * 0.2, r * 0.82, rgb, outline=False)


def _leg(ctx, hip, k, f, col):
    _seg(ctx, hip, k, 9, col)
    _seg(ctx, k, f, 8, col)
    _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
          (0.15, 0.10, 0.07), lw=1)


def _arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    _seg(ctx, sh, e, 7, shade(col, 0.85))
    _seg(ctx, e, h, 6, col)
    _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
    return h, a[0] + a[1]


def _spear(ctx, hand, ang, ph):
    a = math.radians(ang - 8)
    f = (math.sin(a), math.cos(a))
    n = (-f[1], f[0])
    back = (hand[0] - f[0] * 40, hand[1] - f[1] * 40)
    tip = (hand[0] + f[0] * 88, hand[1] + f[1] * 88)
    _seg(ctx, back, tip, 3, (0.42, 0.28, 0.14))
    _poly(ctx, [(tip[0] + f[0] * 16, tip[1] + f[1] * 16),
                (tip[0] + n[0] * 4.5, tip[1] + n[1] * 4.5),
                (tip[0] - n[0] * 4.5, tip[1] - n[1] * 4.5)], (0.82, 0.82, 0.85), lw=1.2)
    t0 = (tip[0] - f[0] * 3, tip[1] - f[1] * 3)
    sway = 2.5 * math.sin(TAU * ph)
    _seg(ctx, t0, (t0[0] - f[0] * 9 + n[0] * (5 + sway), t0[1] - f[1] * 9 + n[1] * (5 + sway)),
         3.0, (0.78, 0.10, 0.08), outline=False)


def _horse_leg(ctx, top, a, col, hoof=False):
    k = _pt(top, a, 36)
    f = _pt(k, a - (30 if a > 0 else 5), 34)
    _seg(ctx, top, k, 11, col)
    _seg(ctx, k, f, 7.5, col)
    _poly(ctx, [(f[0] - 4, f[1] - 3), (f[0] + 5, f[1] - 3), (f[0] + 6, f[1] + 3), (f[0] - 5, f[1] + 3)],
          (0.12, 0.09, 0.07), lw=1)


def _horse(ctx, kit, anim, ph, bob):
    coat = (0.38, 0.26, 0.16)
    dark = shade(coat, 0.66)
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    cloth = hex2rgb(kit.get("mau_co", "#0D47A1"))
    run = anim in ("run", "attack")
    amp = 32 if run else (14 if anim == "walk" else 3)
    s = math.sin(TAU * ph)
    for x, off in ((-50, 0.5), (40, 0.0)):
        _horse_leg(ctx, (x, -72 - bob), amp * math.sin(TAU * (ph + off)), dark)
    ctx.move_to(-70, -94 - bob)
    ctx.curve_to(-96, -82, -100, -50 + 6 * s, -92, -38 + 6 * s)
    ctx.set_line_width(7); _c(ctx, HAIR); ctx.stroke()
    ctx.save(); ctx.translate(-5, -88 - bob); ctx.scale(1.0, 0.45); ctx.arc(0, 0, 68, 0, TAU); ctx.restore()
    _c(ctx, dark); ctx.fill_preserve(); ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    ctx.save(); ctx.translate(-8, -97 - bob); ctx.scale(1.0, 0.34); ctx.arc(0, 0, 60, 0, TAU); ctx.restore()
    _c(ctx, coat); ctx.fill()
    ctx.save(); ctx.translate(-22, -104 - bob); ctx.scale(1.0, 0.14); ctx.arc(0, 0, 36, 0, TAU); ctx.restore()
    _c(ctx, mix(coat, (1, 1, 1), 0.2)); ctx.fill()
    nod = 4 * s if run else 0
    _lit(ctx, [(40, -100 - bob), (62, -142 - bob + nod), (80, -136 - bob + nod), (62, -86 - bob)], coat, lw=1.8)
    _lit(ctx, [(62, -146 - bob + nod), (96, -126 - bob + nod), (94, -114 - bob + nod), (66, -124 - bob + nod)], coat, lw=1.8)
    _poly(ctx, [(64, -146 - bob + nod), (68, -158 - bob + nod), (73, -145 - bob + nod)], dark, lw=1.2)  # tai
    _seg(ctx, (60, -146 - bob + nod), (36, -104 - bob), 6, HAIR, outline=False)
    _circle(ctx, 76, -136 - bob + nod, 2.2, (0.02, 0.02, 0.02), outline=False)
    _circle(ctx, 76.6, -136.6 - bob + nod, 0.7, (1, 1, 1), outline=False)
    _circle(ctx, 93, -119 - bob + nod, 1.1, DARK_FACE, outline=False)
    for x, off in ((-38, 0.0), (50, 0.5)):
        _horse_leg(ctx, (x, -72 - bob), amp * math.sin(TAU * (ph + off)), coat)
    _lit(ctx, [(-30, -110 - bob), (22, -110 - bob), (18, -96 - bob), (-26, -96 - bob)], cloth, lw=1.5)
    _seg(ctx, (-30, -97 - bob), (22, -97 - bob), 3, trim, outline=False)
    _seg(ctx, (66, -126 - bob + nod), (34, -104 - bob), 1.6, (0.25, 0.18, 0.10), outline=False)


def _hat(ctx, hx, hy, kit, scale=1.0):
    """Nón đồng Đinh triều Ngô: vành tròn rộng, chóp nhọn vừa phải, dải viền vàng."""
    metal = mix(hex2rgb(kit.get("mau_giap", "#8A6A2E")), (0.85, 0.62, 0.22), 0.4)
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    ctx.save(); ctx.translate(hx, hy); ctx.scale(scale, scale)
    _poly(ctx, [(-14, -4), (14, -4), (5, -15), (-5, -15)], shade(metal, 0.7), lw=1.6)
    _poly(ctx, [(-11, -4.5), (7, -4.5), (3, -13), (-4, -13)], metal, outline=False)
    _poly(ctx, [(-17, -4.5), (17, -4.5), (17, -2.5), (-17, -2.5)], trim, lw=1.2)
    _seg(ctx, (-3, -12), (1, -6), 1.2, (1, 1, 1), outline=False)
    ctx.restore()


def _head(ctx, hx, hy, skin):
    """Đầu có khối: nền tối, mảng sáng lệch lên-trái, tai, tóc mai, bóng vành nón."""
    _circle(ctx, hx - 8.5, hy + 1, 2.4, shade(skin, 0.8), lw=1.2)                 # tai
    _circle(ctx, hx, hy, 9.5, shade(skin, 0.72))
    _circle(ctx, hx - 0.9, hy - 0.8, 8.3, skin, outline=False)
    _circle(ctx, hx - 3.6, hy + 2.5, 3.0, mix(skin, (1, 0.8, 0.7), 0.25), outline=False)  # má
    _poly(ctx, [(hx - 9, hy - 3), (hx - 5, hy - 3), (hx - 6, hy + 5), (hx - 8.4, hy + 3)], HAIR, outline=False)  # tóc mai
    ctx.save(); ctx.translate(hx + 0.5, hy - 5.5); ctx.scale(1.0, 0.3)
    ctx.arc(0, 0, 9, 0, TAU); ctx.restore()
    _c(ctx, (0.1, 0.05, 0.03), 0.28); ctx.fill()                                   # bóng vành nón


def _face(ctx, hx, hy, skin, expr, mouth, beard):
    open_, brows, corner = EXPR.get(expr, EXPR["neutral"])
    P = lambda dx, dy: (hx + dx, hy + dy)
    skin_d = shade(skin, 0.62)
    if beard:
        _poly(ctx, [P(0.4, 3.0), P(5.0, 3.4), P(5.8, 7.8), P(3.0, 10.4), P(0.2, 6.4)], HAIR, lw=0.8)
    for ex in (1.4, 4.8):
        ctx.save(); ctx.translate(*P(ex, -1.6)); ctx.scale(1.0, max(0.3, open_ * 0.75))
        ctx.arc(0, 0, 1.7, 0, TAU); ctx.restore()
        _c(ctx, (0.96, 0.94, 0.88)); ctx.fill_preserve()
        ctx.set_line_width(0.5); _c(ctx, DARK_FACE); ctx.stroke()
        _circle(ctx, hx + ex + 0.3, hy - 1.6, 0.95, DARK_FACE, outline=False)
        lid = -1.6 - 1.3 * max(0.3, open_ * 0.75)                                  # mí trên dày
        _seg(ctx, (hx + ex - 1.8, hy + lid + 0.3), (hx + ex + 1.8, hy + lid + (0.5 if expr == "angry" else 0)),
             1.0, HAIR, outline=False)
    b_out, b_in = brows
    _seg(ctx, P(0.2, b_out), P(3.0, b_out + 0.5), 2.0, HAIR, outline=False)
    _seg(ctx, P(3.6, b_in + 0.5), P(6.6, b_in), 2.0, HAIR, outline=False)
    _seg(ctx, P(4.6, -0.4), P(5.4, 2.4), 1.3, skin_d, outline=False)
    _seg(ctx, P(2.6, 3.6), P(5.8, 3.4), 1.5, HAIR, outline=False)
    _mouth(ctx, hx, hy, mouth, expr, corner, skin)


def _mouth(ctx, hx, hy, mouth, expr, corner, skin):
    cx, cy = hx + 4.0, hy + 5.0
    cy_c = cy + corner * 0.5
    if mouth == "X":
        _seg(ctx, (hx + 2.0, cy_c), (hx + 6.0, cy_c + corner * 0.3), 2.0, (0.62, 0.36, 0.30), outline=False)
        _seg(ctx, (hx + 2.2, cy_c - 0.2), (hx + 5.8, cy_c - 0.2), 0.8, DARK_FACE, outline=False)
        return
    if mouth == "F":
        _poly(ctx, [(cx - 2.0, cy - 1.2), (cx + 2.0, cy - 1.2), (cx + 2.0, cy + 0.1), (cx - 2.0, cy + 0.1)],
              (0.97, 0.96, 0.92), outline=False)
        _poly(ctx, [(cx - 2.1, cy + 0.1), (cx + 1.9, cy + 0.1), (cx + 1.2, cy + 1.6), (cx - 1.5, cy + 1.6)],
              (0.62, 0.30, 0.26), lw=0.8)
        return
    rx, ry = VISEME.get(mouth, VISEME["E"])
    if expr == "shout":
        rx *= 1.1; ry *= 1.4
    elif expr == "fear":
        rx *= 0.85; ry *= 0.85
    if expr == "smile":
        rx *= 1.15
    if mouth == "U":
        _circle(ctx, cx + 0.5, cy, ry + 0.6, (0.55, 0.30, 0.24), outline=True, lw=0.8)
        _circle(ctx, cx + 0.5, cy, max(0.4, ry - 0.3), DARK_FACE, outline=False)
        return
    ctx.save(); ctx.translate(cx, cy + corner * 0.25); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1.0, 0, TAU); ctx.restore()
    _c(ctx, (0.45, 0.12, 0.12)); ctx.fill_preserve()
    ctx.set_line_width(1.0); _c(ctx, DARK_FACE); ctx.stroke()
    if mouth in ("A", "E") and ry > 1.2:
        _seg(ctx, (cx - rx * 0.7, cy - ry * 0.6), (cx + rx * 0.7, cy - ry * 0.6), 1.0, (0.96, 0.95, 0.9), outline=False)


def _robe_and_vest(ctx, kit, sh, hip, lean):
    cloth = hex2rgb(kit.get("mau_ao", "#1565C0"))
    armor = mix(hex2rgb(kit.get("mau_giap", "#5D4037")), CHAR_BLUE, 0.45)
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _lit(ctx, torso, cloth)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _lit(ctx, vest, armor, lw=1.5)
    for i in range(1, 4):
        t = i / 4
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1.0, shade(armor, 0.55), outline=False)
    _seg(ctx, mix(vest[0], vest[1], 0.5), mix(vest[3], vest[2], 0.5), 1.0, trim, outline=False)
    _lit(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
               (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.92), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, trim, outline=False)


def _bust(ctx, kit, expr, mouth, skin, cloth, armor, trim):
    """Cận cảnh nửa người, gốc = giữa ngực; scale ×3,1 bên ngoài."""
    _lit(ctx, [(-22, 14), (22, 14), (20, -6), (14, -9), (-14, -9), (-20, -6)], cloth)
    _lit(ctx, [(-15, -4), (15, -4), (15, 12), (-15, 12)], armor, lw=1.2)
    for i in range(3):
        y = -1 + i * 4.5
        _seg(ctx, (-14, y), (14, y), 0.9, shade(armor, 0.55), outline=False)
    _seg(ctx, (-14, 9.8), (14, 9.8), 1.2, trim, outline=False)
    _litc(ctx, -20, -5, 4.6, cloth)
    _litc(ctx, 20, -5, 4.6, cloth)
    _poly(ctx, [(-5, -14), (5, -14), (6.5, -6), (-6.5, -6)], shade(skin, 0.72), lw=1)
    _poly(ctx, [(-6, -9), (0, -4), (6, -9), (0, -7)], trim, lw=0.8)               # cổ áo
    hx, hy = 0.0, -22.0
    _head(ctx, hx, hy, skin)
    _face(ctx, hx, hy, skin, expr, mouth, True)
    _hat(ctx, hx, hy - 4.2, kit, 0.95)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    cloth = hex2rgb(kit.get("mau_ao", "#1565C0"))
    armor = mix(hex2rgb(kit.get("mau_giap", "#5D4037")), CHAR_BLUE, 0.45)
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    cape_c = hex2rgb(kit.get("mau_co", "#0D47A1"))

    if view == "bust":
        ctx.save()
        ctx.scale(3.1, 3.1)
        _bust(ctx, kit, expr, mouth, skin, cloth, armor, trim)
        ctx.restore()
        return

    p = pose(anim, ph, "thrust")
    mounted = anim in ("idle", "walk", "run", "attack")
    ctx.save()
    ctx.save(); ctx.translate(12, 0); ctx.scale(1.0, 0.16)
    ctx.arc(0, 0, 118 if mounted else 42, 0, TAU); ctx.restore()
    _c(ctx, (0, 0, 0), 0.28); ctx.fill()

    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))

    bob = p["bob"]
    s = math.sin(TAU * ph)
    if mounted:
        _horse(ctx, kit, anim, ph, bob)
        hip = (-6, -128 - bob * 0.5)
        lean = p["lean"] * 0.5
    else:
        hip = (0, -50 - bob)
        lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)

    flut = 4 * s
    _lit(ctx, [(sh[0] - 3, sh[1] - 2), (sh[0] + 4, sh[1]), (hip[0] - 16, hip[1] + 36 + flut),
               (hip[0] - 36, hip[1] + 28 - flut)], cape_c, lw=1.8)

    if mounted:
        k = (hip[0] + 18, hip[1] + 16 + 2 * s)
        f = (hip[0] + 24, hip[1] + 38)
    else:
        k = _pt(hip, p["legB"][0], 25)
        f = _pt(k, p["legB"][0] - p["legB"][1], 24)
    _leg(ctx, hip, k, f, shade(cloth, 0.5))

    hB, aB = _arm(ctx, sh, p["armB"], shade(cloth, 0.8), skin)
    if anim in ("attack", "idle", "walk", "run"):
        _spear(ctx, hB, aB, ph)

    _robe_and_vest(ctx, kit, sh, hip, lean)

    if mounted:
        k2 = (hip[0] + 16, hip[1] + 14 - 2 * s)
        f2 = (hip[0] + 20, hip[1] + 38)
    else:
        k2 = _pt(hip, p["legF"][0], 25)
        f2 = _pt(k2, p["legF"][0] - p["legF"][1], 24)
    _leg(ctx, hip, k2, f2, cloth)

    # đầu luôn được vẽ; khi ngã thì mặt sợ hãi, miệng há
    if anim in ("die", "dead"):
        expr, mouth = "fear", "O"
    _head(ctx, head[0], head[1], skin)
    _face(ctx, head[0], head[1], skin, expr, mouth, True)
    _hat(ctx, head[0], head[1] - 4.2, kit, 0.95)

    _arm(ctx, sh, p["armF"], cloth, skin)
    ctx.restore()
