# -*- coding: utf-8 -*-
"""NV050 Đinh Công Trứ – nha tướng thời Ngô (931–937), cưỡi ngựa, cầm giáo.
Cutout 2D bằng cairo. Gốc tọa độ = điểm chạm đất (view full) hoặc giữa ngực (view bust).
Ánh sáng: một nguồn từ phía trên-trái."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE,
                        pose, _helmet)

META = {"id": "NV050", "ten": "Đinh Công Trứ", "height": 1.0, "mau": "#2874A6"}

TAU = math.tau
CHAR_BLUE = hex2rgb("#2874A6")
DARK_FACE = (0.12, 0.08, 0.06)

# Khẩu hình: (rx, ry) cho nguyên âm mở; dạng đặc biệt xử lý riêng
VISEME = {"A": (1.5, 1.8), "E": (2.0, 1.0), "I": (2.4, 0.55),
          "O": (1.0, 1.2), "U": (0.9, 0.9)}

# expr -> (độ mở mắt, (y lông mày ngoài, y lông mày trong), độ cong khóe miệng: + xuống, - lên)
EXPR = {
    "neutral":    (1.0, (-4.6, -4.4), 0.0),
    "angry":      (0.6, (-4.8, -3.0), 0.7),
    "determined": (0.7, (-4.6, -3.7), 0.3),
    "sad":        (0.9, (-4.2, -5.9), 1.0),
    "shout":      (1.2, (-5.2, -3.4), 0.2),
    "smile":      (0.45, (-4.8, -4.6), -1.0),
    "fear":       (1.35, (-5.6, -6.1), 0.6),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _lit(ctx, pts, rgb, lw=2.0):
    """Mảng đa giác: tô tối trước, rồi phủ mảng sáng co nhẹ về tâm, lệch lên-trái."""
    _poly(ctx, pts, shade(rgb, 0.74), lw=lw)
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    inner = [(cx + (x - cx) * 0.9 - 1.2, cy + (y - cy) * 0.9 - 1.2) for x, y in pts]
    _poly(ctx, inner, rgb, outline=False)


def _litc(ctx, x, y, r, rgb, outline=True):
    _circle(ctx, x, y, r, shade(rgb, 0.74), outline=outline)
    _circle(ctx, x - r * 0.12, y - r * 0.14, r * 0.88, rgb, outline=False)


def _leg(ctx, hip, k, f, col):
    _seg(ctx, hip, k, 9, col)
    _seg(ctx, k, f, 8, col)
    _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
          (0.15, 0.10, 0.07), lw=1)


def _arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    _seg(ctx, sh, e, 7, col)
    _seg(ctx, e, h, 6, col)
    _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
    return h, a[0] + a[1]


def _spear(ctx, hand, ang, ph):
    """Giáo đồng dài: cán gỗ, mũi sắt, tua đỏ ở cổ mũi."""
    a = math.radians(ang - 8)
    f = (math.sin(a), math.cos(a))
    n = (-f[1], f[0])
    back = (hand[0] - f[0] * 40, hand[1] - f[1] * 40)
    tip = (hand[0] + f[0] * 88, hand[1] + f[1] * 88)
    _seg(ctx, back, tip, 3, (0.42, 0.28, 0.14))
    _poly(ctx, [(tip[0] + f[0] * 16, tip[1] + f[1] * 16),
                (tip[0] + n[0] * 4.5, tip[1] + n[1] * 4.5),
                (tip[0] - n[0] * 4.5, tip[1] - n[1] * 4.5)], (0.78, 0.78, 0.80), lw=1.2)
    t0 = (tip[0] - f[0] * 3, tip[1] - f[1] * 3)
    sway = 2.5 * math.sin(TAU * ph)
    _seg(ctx, t0, (t0[0] - f[0] * 9 + n[0] * (5 + sway), t0[1] - f[1] * 9 + n[1] * (5 + sway)),
         2.5, (0.70, 0.12, 0.10), outline=False)


def _horse(ctx, kit, anim, ph, bob):
    coat = (0.36, 0.25, 0.16)
    dark = shade(coat, 0.72)
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    cloth = hex2rgb(kit.get("mau_co", "#0D47A1"))
    run = anim in ("run", "attack")
    amp = 32 if run else (14 if anim == "walk" else 3)
    # ngựa xa (sau)
    for x, off, col in ((-50, 0.5, dark), (40, 0.0, dark)):
        a = amp * math.sin(TAU * (ph + off))
        top = (x, -72 - bob)
        k = _pt(top, a, 36)
        f = _pt(k, a - (30 if a > 0 else 5), 34)
        _seg(ctx, top, k, 9, col)
        _seg(ctx, k, f, 6, col)
    # đuôi
    s = math.sin(TAU * ph)
    ctx.move_to(-70, -94 - bob)
    ctx.curve_to(-96, -82, -100, -50 + 6 * s, -92, -38 + 6 * s)
    ctx.set_line_width(7); _c(ctx, (0.10, 0.07, 0.05)); ctx.stroke()
    # thân
    ctx.save(); ctx.translate(-5, -88 - bob); ctx.scale(1.0, 0.45); ctx.arc(0, 0, 68, 0, TAU); ctx.restore()
    _c(ctx, coat); ctx.fill_preserve(); ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    _lit(ctx, [(-40, -100 - bob), (36, -104 - bob), (30, -90 - bob), (-40, -82 - bob)], coat, lw=0)
    # cổ, đầu, bờm
    nod = 4 * s if run else 0
    _poly(ctx, [(40, -100 - bob), (62, -142 - bob + nod), (80, -136 - bob + nod), (62, -86 - bob)], coat)
    _poly(ctx, [(62, -146 - bob + nod), (96, -126 - bob + nod), (94, -114 - bob + nod), (66, -124 - bob + nod)], coat)
    _seg(ctx, (60, -146 - bob + nod), (36, -104 - bob), 6, (0.10, 0.07, 0.05), outline=False)
    _circle(ctx, 74, -137 - bob + nod, 1.8, (0, 0, 0), outline=False)
    # ngựa gần (trước)
    for x, off in ((-38, 0.0), (50, 0.5)):
        a = amp * math.sin(TAU * (ph + off))
        top = (x, -72 - bob)
        k = _pt(top, a, 36)
        f = _pt(k, a - (30 if a > 0 else 5), 34)
        _seg(ctx, top, k, 9, coat)
        _seg(ctx, k, f, 6, coat)
        _seg(ctx, (f[0] - 5, f[1] + 2), (f[0] + 5, f[1] + 2), 3, (0.08, 0.06, 0.04), outline=False)
    # yên, đệm mũ và dây cương
    _poly(ctx, [(-30, -110 - bob), (22, -110 - bob), (18, -96 - bob), (-26, -96 - bob)], cloth)
    _seg(ctx, (-30, -97 - bob), (22, -97 - bob), 3, trim, outline=False)
    _seg(ctx, (66, -126 - bob + nod), (34, -104 - bob), 1.6, (0.25, 0.18, 0.10), outline=False)


def _face(ctx, hx, hy, skin, expr, mouth, beard):
    """Vẽ nét mặt trên đầu (bán kính 9,5 đơn vị). Hướng mặt sang phải."""
    open_, brows, corner = EXPR.get(expr, EXPR["neutral"])
    P = lambda dx, dy: (hx + dx, hy + dy)
    skin_d = shade(skin, 0.7)
    # râu ngắn (dưới cằm)
    if beard:
        _poly(ctx, [P(0.8, 3.2), P(4.6, 3.6), P(5.2, 7.2), P(3.0, 9.6), P(0.6, 6.2)], (0.20, 0.18, 0.17), lw=1)
        _seg(ctx, P(2.2, 3.8), P(5.6, 3.6), 1.5, (0.20, 0.18, 0.17), outline=False)
    # mắt: ngoài (gần gáy) và trong (gần mũi)
    for ex in (1.6, 4.9):
        ctx.save(); ctx.translate(*P(ex, -1.5)); ctx.scale(1.0, open_ * 0.8)
        ctx.arc(0, 0, 1.25, 0, TAU); ctx.restore()
        _c(ctx, DARK_FACE); ctx.fill()
    # lông mày: đầu trong có thể xuống (giận) hoặc lên (buồn/sợ)
    b_out, b_in = brows
    _seg(ctx, P(0.6, b_out), P(2.9, b_out + 0.4), 1.3, DARK_FACE, outline=False)
    _seg(ctx, P(3.6, b_in + 0.4), P(5.9, b_in), 1.3, DARK_FACE, outline=False)
    # mũi
    _seg(ctx, P(4.5, -0.6), P(5.1, 2.0), 1.1, skin_d, outline=False)
    # ria mép
    _seg(ctx, P(2.8, 3.4), P(5.4, 3.2), 1.2, (0.20, 0.18, 0.17), outline=False)
    _mouth(ctx, hx, hy, mouth, expr, corner, skin)


def _mouth(ctx, hx, hy, mouth, expr, corner, skin):
    cx, cy = hx + 3.9, hy + 4.7
    smile = -corner if corner < 0 else 0.0
    cy_c = cy + corner * 0.5
    if mouth == "X":                      # ngậm: m, b, p
        ctx.move_to(hx + 2.2, cy_c - corner * 0.3 - smile * 0.4)
        ctx.curve_to(hx + 3.3, cy + 0.5 * corner + 0.5, hx + 4.5, cy + 0.5 * corner + 0.5, hx + 5.7, cy_c - smile * 0.4)
        ctx.set_line_width(1.7); _c(ctx, DARK_FACE); ctx.stroke()
        return
    if mouth == "F":                      # ph, v: môi dưới chạm răng trên
        _poly(ctx, [(cx - 1.6, cy - 1.0), (cx + 1.6, cy - 1.0), (cx + 1.6, cy + 0.1), (cx - 1.6, cy + 0.1)],
              (0.97, 0.96, 0.92), outline=False)
        _poly(ctx, [(cx - 1.7, cy + 0.1), (cx + 1.5, cy + 0.1), (cx + 1.0, cy + 1.2), (cx - 1.3, cy + 1.2)],
              (0.62, 0.30, 0.26), lw=0.8)
        return
    rx, ry = VISEME.get(mouth, VISEME["E"])
    if expr == "shout":
        rx *= 1.1; ry *= 1.5
    elif expr == "fear":
        rx *= 0.85; ry *= 0.8
    if expr == "smile" or mouth == "I":
        rx *= 1.12
    if mouth == "U":                      # u, ư: môi chu tròn, nhô ra
        _circle(ctx, cx + 0.5, cy, ry + 0.5, (0.55, 0.30, 0.24), outline=True, lw=0.8)
        _circle(ctx, cx + 0.5, cy, ry - 0.2, DARK_FACE, outline=False)
        return
    ctx.save(); ctx.translate(cx, cy + corner * 0.25); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1.0, 0, TAU); ctx.restore()
    _c(ctx, (0.40, 0.10, 0.10)); ctx.fill_preserve()
    ctx.set_line_width(1.0); _c(ctx, DARK_FACE); ctx.stroke()
    if mouth in ("A", "E") and ry > 1.2:
        _seg(ctx, (cx - rx * 0.8, cy - ry * 0.6), (cx + rx * 0.8, cy - ry * 0.6), 1.0, (0.96, 0.95, 0.9), outline=False)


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
    for i in range(1, 4):                 # ô giáp lam: dải ngang
        t = i / 4
        a1 = mix(vest[0], vest[3], t); a2 = mix(vest[1], vest[2], t)
        _seg(ctx, a1, a2, 1.0, shade(armor, 0.6), outline=False)
    _seg(ctx, mix(vest[0], vest[1], 0.5), mix(vest[3], vest[2], 0.5), 1.0, trim, outline=False)
    # váy áo và đai
    _lit(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
               (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.92), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, trim, outline=False)


def _bust(ctx, kit, ph, expr, mouth, skin, cloth, armor, trim):
    """Cận cảnh nửa người, đơn vị gốc: giữa ngực. Được scale ×3,1 bên ngoài (đầu cao ~60)."""
    _lit(ctx, [(-22, 14), (22, 14), (20, -8), (-20, -8)], cloth)
    _lit(ctx, [(-15, -4), (15, -4), (15, 12), (-15, 12)], armor, lw=1.2)
    for i in range(3):
        y = -1 + i * 4.5
        _seg(ctx, (-14, y), (14, y), 0.9, shade(armor, 0.6), outline=False)
    _seg(ctx, (-14, 9.8), (14, 9.8), 1.2, trim, outline=False)
    _litc(ctx, -21, -6, 6, cloth)   # vai
    _litc(ctx, 21, -6, 6, cloth)
    _poly(ctx, [(-5, -10), (5, -10), (5, -2), (-5, -2)], skin, lw=1)   # cổ
    hx, hy = 0.0, -22.0
    _circle(ctx, hx, hy, 9.5, skin)
    _helmet(ctx, kit.get("mu", "conical_bronze"), hx, hy, kit)
    _face(ctx, hx, hy, skin, expr, mouth, True)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    cloth = hex2rgb(kit.get("mau_ao", "#1565C0"))
    armor = mix(hex2rgb(kit.get("mau_giap", "#5D4037")), CHAR_BLUE, 0.45)
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    cape_c = hex2rgb(kit.get("mau_co", "#0D47A1"))

    if view == "bust":
        ctx.save()
        ctx.scale(3.1, 3.1)
        _bust(ctx, kit, ph, expr, mouth, skin, cloth, armor, trim)
        ctx.restore()
        return

    p = pose(anim, ph, "thrust")
    mounted = anim in ("idle", "walk", "run", "attack")
    ctx.save()
    # bóng đổ dưới chân/ngựa, nguồn sáng trên-trái nên bóng lệch phải một chút
    ctx.save(); ctx.translate(12, 0); ctx.scale(1.0, 0.16)
    ctx.arc(0, 0, 118 if mounted else 42, 0, TAU); ctx.restore()
    _c(ctx, (0, 0, 0), 0.28); ctx.fill()

    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))

    bob = p["bob"]
    if mounted:
        _horse(ctx, kit, anim, ph, bob)
        hip = (-6, -128 - bob * 0.5)
        lean = p["lean"] * 0.5
    else:
        hip = (0, -50 - bob)
        lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)

    # áo choàng sau lưng
    flut = 4 * math.sin(TAU * ph)
    _lit(ctx, [(sh[0] - 3, sh[1] - 2), (sh[0] + 4, sh[1]), (hip[0] - 16, hip[1] + 36 + flut),
               (hip[0] - 36, hip[1] + 28 - flut)], cape_c, lw=1.8)

    # chân xa
    if mounted:
        s = math.sin(TAU * ph)
        k = (hip[0] + 18, hip[1] + 16 + 2 * s)
        f = (hip[0] + 24, hip[1] + 38)
        _leg(ctx, hip, k, f, shade(cloth, 0.6))
    else:
        k = _pt(hip, p["legB"][0], 25)
        f = _pt(k, p["legB"][0] - p["legB"][1], 24)
        _leg(ctx, hip, k, f, shade(cloth, 0.5))

    # tay xa và giáo
    hB, aB = _arm(ctx, sh, p["armB"], shade(cloth, 0.8), skin) if False else _arm(ctx, sh, p["armB"], shade(cloth, 0.8), skin)
    if anim in ("attack", "idle", "walk", "run"):
        _spear(ctx, hB, aB, ph)

    # thân
    _robe_and_vest(ctx, kit, sh, hip, lean)

    # chân gần
    if mounted:
        k2 = (hip[0] + 16, hip[1] + 14 - 2 * math.sin(TAU * ph))
        f2 = (hip[0] + 20, hip[1] + 38)
        _leg(ctx, hip, k2, f2, cloth)
    else:
        k2 = _pt(hip, p["legF"][0], 25)
        f2 = _pt(k2, p["legF"][0] - p["legF"][1], 24)
        _leg(ctx, hip, k2, f2, shade(cloth, 0.6))

    # đầu, mũ và nét mặt
    if p["rot"] == 0 or anim not in ("die", "dead"):
        _circle(ctx, head[0], head[1], 9.5, skin)
        _helmet(ctx, kit.get("mu", "conical_bronze"), head[0], head[1], kit)
        _face(ctx, head[0], head[1], skin, expr, mouth, True)

    # tay gần
    hF, aF = _arm(ctx, sh, p["armF"], cloth, skin)
    if mounted and anim == "attack":
        _seg(ctx, hF, (hF[0] + 8, hF[1] - 4), 0.1, cloth, outline=False)
    ctx.restore()
