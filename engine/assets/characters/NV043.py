# -*- coding: utf-8 -*-
"""NV043 · Phu gánh vải (dân phu, hư cấu) – vẽ cutout bằng cairo.
Gầy, áo rách, nón lá (riêng nhân vật), gánh hai bọc vải trên đòn gánh tre.
Ánh sáng: một nguồn từ trái-trên (buổi sáng); mặt phải và nửa phải thân tối hơn; bóng đổ dưới chân."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV043", "ten": "Phu gánh vải", "height": 1.0}

TAU = math.tau
HAIR = (0.10, 0.08, 0.07)
STRAW = (0.84, 0.70, 0.40)
WOOD = (0.45, 0.30, 0.15)
ROPE = (0.30, 0.22, 0.12)
EYE_W = (0.95, 0.93, 0.87)
LIP = (0.62, 0.32, 0.27)
DARK = (0.22, 0.07, 0.05)
SANDAL = (0.55, 0.42, 0.25)
VISEMES = ("X", "A", "E", "I", "O", "U", "F")

# expr -> (độ cao chân mày, độ hạ đầu mày phía mũi, độ mở mắt, độ cong miệng)
EXPR = {
    "neutral":    (-3.4, 0.0, 0.55, 0.0),
    "angry":      (-3.2, 1.1, 0.45, -0.5),
    "determined": (-3.4, 0.5, 0.33, 0.0),
    "sad":        (-3.2, -1.0, 0.5, -0.9),
    "shout":      (-4.0, 0.0, 0.95, 0.0),
    "smile":      (-3.5, -0.2, 0.22, 1.0),
    "fear":       (-4.2, -0.6, 1.0, -0.3),
}


def _col(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=1.0):
    ctx.save()
    ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _col(ctx, rgb)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _col(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _rot(p, c, deg):
    a = math.radians(deg)
    dx, dy = p[0] - c[0], p[1] - c[1]
    return (c[0] + dx * math.cos(a) - dy * math.sin(a), c[1] + dx * math.sin(a) + dy * math.cos(a))


def _ik(a, b, l1, l2, side):
    """Khớp hai đoạn: trả về điểm khuỷu tay từ vai a tới tay b."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = max(1e-3, min(math.hypot(dx, dy), l1 + l2 - 1e-3))
    ang = math.atan2(dy, dx)
    cos_a = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)
    t = ang + side * math.acos(max(-1.0, min(1.0, cos_a)))
    return (a[0] + l1 * math.cos(t), a[1] + l1 * math.sin(t))


def _swing(ph):
    """Góc đòn gánh khi phu quật ngang (độ)."""
    if ph < 0.35:
        return -35 * ph / 0.35
    if ph < 0.6:
        return -35 + 90 * (ph - 0.35) / 0.25
    return 55 * (1 - (ph - 0.6) / 0.4)


def _shadow(ctx, rx=44):
    ctx.save()
    ctx.translate(0, 1); ctx.scale(rx, 6); ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _col(ctx, (0, 0, 0), 0.28); ctx.fill()


def _leg(ctx, hip, a_deg, k_deg, pants, skin):
    a, k = math.radians(a_deg), math.radians(k_deg)
    knee = (hip[0] + 27 * math.sin(a), hip[1] + 27 * math.cos(a))
    foot = (knee[0] + 25 * math.sin(a - k), knee[1] + 25 * math.cos(a - k))
    _seg(ctx, hip, knee, 8.5, pants)
    _seg(ctx, knee, foot, 5.5, skin)
    _poly(ctx, [(foot[0] - 4, foot[1] - 2), (foot[0] + 7, foot[1] - 2), (foot[0] + 8, foot[1] + 1),
                (foot[0] - 4, foot[1] + 1)], SANDAL, lw=0.9)


def _arm(ctx, s, g, side, cloth, skin):
    e = _ik(s, g, 13, 12, side)
    _seg(ctx, s, e, 6.5, cloth)
    _seg(ctx, e, g, 5, skin)
    _circle(ctx, g[0], g[1], 2.8, skin, lw=1.0)


def _bundle(ctx, e, deg, bundle, trim):
    a = math.radians(deg)
    B = (e[0] + 38 * math.sin(a), e[1] + 38 * math.cos(a))
    _seg(ctx, e, (B[0], B[1] - 11), 1.1, ROPE, outline=False)
    _ell(ctx, B[0], B[1], 13, 11, bundle)
    _ell(ctx, B[0] + 6, B[1] + 2, 6, 9, shade(bundle, 0.72), outline=False)
    _seg(ctx, (B[0] - 7, B[1] - 4), (B[0] - 4, B[1] + 6), 1.0, mix(bundle, (1, 1, 1), 0.35), outline=False)
    _seg(ctx, (B[0] - 12, B[1] - 4), (B[0] + 12, B[1] - 4), 2.0, trim, outline=False)


def _torso(ctx, sh, hip, cloth):
    """Áo the rách: vai hẹp, gấu có các mép rách."""
    hem_y = hip[1] + 6
    zig = [(hip[0] - 10, hem_y + 4), (hip[0] - 7, hem_y + 9), (hip[0] - 3, hem_y + 5), (hip[0] + 1, hem_y + 10),
           (hip[0] + 5, hem_y + 5), (hip[0] + 10, hem_y + 8)]
    pts = [(sh[0] - 11, sh[1]), (sh[0] + 11, sh[1]), (hip[0] + 10, hem_y)] + zig[::-1]
    _poly(ctx, pts, cloth, lw=1.4)
    # mảng tối phía phải (ánh sáng từ trái)
    _poly(ctx, [(sh[0] + 3, sh[1] + 1), (sh[0] + 11, sh[1]), (hip[0] + 10, hem_y), (hip[0] + 3, hem_y)],
          shade(cloth, 0.7), outline=False)
    # miếng vá sáng màu và vết rách
    _poly(ctx, [(sh[0] - 6, sh[1] + 8), (sh[0] - 1, sh[1] + 8), (sh[0] - 1, sh[1] + 13), (sh[0] - 6, sh[1] + 13)],
          mix(cloth, (0.9, 0.85, 0.7), 0.35), lw=0.8)
    _seg(ctx, (sh[0] + 4, sh[1] + 16), (sh[0] + 6, sh[1] + 22), 0.9, shade(cloth, 0.5), outline=False)
    _seg(ctx, (sh[0] - 10, sh[1] + 2), (sh[0] - 9, sh[1] + 16), 1.6, mix(cloth, (1, 1, 1), 0.2), outline=False)


def _hat(ctx, trim):
    """Nón lá (đặc trưng nhân vật)."""
    _poly(ctx, [(-8, -7.5), (10, -7.5), (1, -21)], shade(STRAW, 0.95), lw=1.0)
    _ell(ctx, 1, -7.5, 19, 4.5, STRAW, lw=1.0)
    _seg(ctx, (-6, -9.5), (9, -9.5), 1.6, trim, outline=False)


def _mouth(ctx, v, curve, expr):
    """Khẩu hình tiếng Việt. X: môi khép (m, b, p); các nguyên âm khác mở theo độ mở."""
    mx, my = 5.9, 5.0
    k = 1.25 if expr == "shout" else 1.0
    if v == "X":
        c = curve
        ctx.move_to(mx - 1.5, my - 0.5 * c)
        ctx.curve_to(mx - 0.6, my + 0.5 * c + 0.3, mx + 0.6, my + 0.5 * c + 0.3, mx + 1.5, my - 0.5 * c)
        ctx.set_line_width(0.5); _col(ctx, DARK); ctx.stroke()
    elif v == "A":
        _ell(ctx, mx, my + 0.3, 1.1 * k, 1.7 * k, DARK, outline=False)
        _ell(ctx, mx, my + 1.4 * k, 0.6 * k, 0.3 * k, LIP, outline=False)
    elif v == "E":
        _ell(ctx, mx + 0.2, my + 0.2, 1.6 * k, 0.9 * k, DARK, outline=False)
    elif v == "I":
        _ell(ctx, mx + 0.3, my, 1.9, 0.4, DARK, outline=False)
    elif v == "O":
        _ell(ctx, mx - 0.2, my + 0.2, 0.9 * k, 1.1 * k, DARK, outline=False)
        _ell(ctx, mx - 0.2, my + 0.2, 1.1 * k, 1.3 * k, LIP, outline=False)
        _ell(ctx, mx - 0.2, my + 0.2, 0.9 * k, 1.1 * k, DARK, outline=False)
    elif v == "U":
        _ell(ctx, mx + 0.5, my + 0.2, 0.8, 0.8, LIP, lw=0.5)
        _ell(ctx, mx + 0.5, my + 0.2, 0.4, 0.4, DARK, outline=False)
    elif v == "F":
        _poly(ctx, [(mx - 1.1, my - 0.2), (mx + 1.1, my - 0.2), (mx + 1.1, my + 0.3), (mx - 1.1, my + 0.3)],
              (0.96, 0.95, 0.90), outline=False)
        _ell(ctx, mx, my + 0.6, 1.3, 0.5, LIP, lw=0.5)


def _head(ctx, skin, expr, mouth):
    """Đầu cục bộ: tâm (0,0), bán kính 10, mặt hướng phải."""
    brow_y, drop, eye_h, curve = EXPR.get(expr, EXPR["neutral"])
    # búi tóc và tóc phía sau
    ctx.arc(0, 0, 8.6, math.radians(190), math.radians(300))
    ctx.set_line_width(3.2); _col(ctx, HAIR); ctx.stroke()
    _circle(ctx, -8, -9, 3.4, HAIR, lw=0.8)
    _circle(ctx, 0, 0, 10, skin, lw=1.0)
    _ell(ctx, -1.2, 0.8, 1.6, 2.2, skin, lw=0.8)                      # tai
    _ell(ctx, 3.6, 3.2, 1.8, 1.6, shade(skin, 0.88), outline=False)   # hõm má (gầy)
    for x in (2.4, 5.4):
        if eye_h > 0.4:
            _ell(ctx, x, -1.2, 1.0, eye_h * 0.8, EYE_W, lw=0.5)
            _circle(ctx, x + 0.2, -1.2, 0.5, DARK, outline=False)
        else:
            _seg(ctx, (x - 1.0, -1.2), (x + 1.0, -1.2), 0.5, DARK, outline=False)
        _seg(ctx, (x - 1.4, brow_y - 0.3 * drop), (x + 1.4, brow_y + drop), 0.8, HAIR, outline=False)
    _seg(ctx, (7.4, -0.8), (7.9, 1.6), 0.9, shade(skin, 0.75), outline=False)   # mũi
    _seg(ctx, (7.9, 1.6), (7.0, 2.0), 0.6, shade(skin, 0.7), outline=False)
    _mouth(ctx, mouth, curve, expr)
    _poly(ctx, [(4.5, 7.8), (6.2, 7.6), (5.6, 9.4)], HAIR, outline=False)     # râu cằm thưa


def _full(ctx, c, anim, ph, expr, mouth):
    skin, cloth, trim, bundle, pants = c
    bob, pr, bd, rot = 0.0, 0.0, 0.0, 0.0
    fa, fk, ba, bk = 4, 4, -4, 2
    if anim in ("walk", "run"):
        walk = anim == "walk"
        amp, kn = (20, 30) if walk else (34, 48)
        s, co = math.sin(TAU * ph), math.cos(TAU * ph)
        bob = (2.5 if walk else 4.0) * abs(s)
        fa, ba = amp * s, -amp * s
        fk, bk = kn * max(0.0, -co), kn * max(0.0, co)
        bd = (10 if walk else 18) * s
    elif anim == "attack":
        pr = _swing(ph); fa, fk, ba, bk = 16, 6, -14, 4; bd = 0.45 * pr
    elif anim == "die":
        rot = -95 * min(1.0, ph * 1.3); fa, fk, ba, bk = 20 * ph, 20, -10, 10; bd = 25
    elif anim == "dead":
        rot = -95; fa, fk, ba, bk = 20, 20, -10, 10; bd = 25
    else:
        bob = 0.8 * math.sin(TAU * ph); bd = 2.5 * math.sin(TAU * ph)

    shy, hipy = -78 - bob, -52 - bob
    sh, hip = (0.0, shy), (0.0, hipy)
    hc = (sh[0] + 1, sh[1] - 14)
    pole = [_rot((sh[0] - 56, sh[1] - 8), sh, pr), _rot((sh[0] + 56, sh[1] - 8), sh, pr)]
    gL = _rot((sh[0] - 16, sh[1] - 7), sh, pr)
    gR = _rot((sh[0] + 16, sh[1] - 7), sh, pr)
    sL, sR = (sh[0] - 9, sh[1] + 3), (sh[0] + 9, sh[1] + 3)

    ctx.save()
    if rot:
        ctx.translate(-10, 0); ctx.rotate(math.radians(rot))
    _leg(ctx, hip, ba, bk, shade(pants, 0.85), shade(skin, 0.85))      # chân xa
    _arm(ctx, sL, gL, -1, shade(cloth, 0.8), shade(skin, 0.85))        # tay xa
    _torso(ctx, sh, hip, cloth)
    _seg(ctx, pole[0], pole[1], 3.2, WOOD)                             # đòn gánh
    _circle(ctx, pole[0][0], pole[0][1], 2.2, WOOD, outline=False)
    _circle(ctx, pole[1][0], pole[1][1], 2.2, WOOD, outline=False)
    _bundle(ctx, pole[0], bd, bundle, trim)
    _bundle(ctx, pole[1], -bd, bundle, trim)
    _leg(ctx, hip, fa, fk, pants, skin)                                # chân gần
    _circle(ctx, hc[0], hc[1], 0, skin, lw=0)
    _seg(ctx, (sh[0] + 0.5, sh[1]), (sh[0] + 1.5, sh[1] - 5), 4.0, skin)  # cổ
    ctx.save()
    ctx.translate(hc[0], hc[1])
    _head(ctx, skin, expr, mouth)
    _hat(ctx, trim)
    ctx.restore()
    _arm(ctx, sR, gR, 1, cloth, skin)                                  # tay gần (trên đòn gánh)
    ctx.restore()


def _bust(ctx, c, ph, expr, mouth):
    skin, cloth, trim, bundle, _ = c
    breath = 1.5 * math.sin(TAU * ph)
    _poly(ctx, [(-40, 40), (-36, -12 + breath), (-16, -22 + breath), (16, -22 + breath),
                (36, -12 + breath), (40, 40)], cloth, lw=2.0)
    _poly(ctx, [(4, -14), (36, -12), (40, 40), (10, 40)], shade(cloth, 0.7), outline=False)
    _poly(ctx, [(-12, 6), (-6, 6), (-6, 12), (-12, 12)], mix(cloth, (0.9, 0.85, 0.7), 0.35), lw=0.8)
    _seg(ctx, (-26, -8 + breath), (-24, 20), 2.5, mix(cloth, (1, 1, 1), 0.2), outline=False)
    _poly(ctx, [(-9, -16), (9, -16), (10, -28), (-10, -28)], skin, lw=1.2)     # cổ
    _poly(ctx, [(-9, -16), (9, -16), (10, -18), (-10, -18)], shade(skin, 0.8), outline=False)
    ctx.save()
    ctx.translate(0, -48 + breath); ctx.scale(2.8, 2.8)
    _head(ctx, skin, expr, mouth)
    _hat(ctx, trim)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc ở giữa ngực, đầu cao khoảng 60 đơn vị.
    anim: idle | walk | run | attack | die | dead. expr: neutral | angry | determined | sad | shout | smile | fear.
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    if mouth not in VISEMES:
        mouth = "X"
    if expr not in EXPR:
        expr = "neutral"
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    cloth = hex2rgb(kit.get("mau_ao", "#795548"))
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    bundle = hex2rgb("#A0522D")          # màu vải trong bọc (META)
    pants = shade(cloth, 0.6)
    c = (skin, cloth, trim, bundle, pants)
    ctx.save()
    if view == "bust":
        _bust(ctx, c, ph, expr, mouth)
    else:
        _shadow(ctx)
        _full(ctx, c, anim, ph, expr, mouth)
    ctx.restore()
