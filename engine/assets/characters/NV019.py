# -*- coding: utf-8 -*-
"""NV019 – Thiều Hoa, nữ tướng khởi nghĩa (năm 42–43), cưỡi ngựa bắn cung.
Cutout cairo, quay mặt sang phải. view="full": gốc = điểm chạm đất (100 đv = 1,8 m).
view="bust": gốc = giữa ngực, đầu cao ~60 đv. Ánh sáng từ trên-trái (nhất quán cho mọi hạng mục)."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV019", "ten": "Thiều Hoa", "height": 1.0}

TAU = math.tau
PINK = hex2rgb("#E91E63")
ROBE = mix(PINK, (0.25, 0.04, 0.14), 0.5)
HAIR = (0.07, 0.05, 0.04)
DARK_MOUTH = (0.30, 0.06, 0.07)
LIP = (0.74, 0.25, 0.30)
WOOD = (0.42, 0.28, 0.16)
HORSE = (0.40, 0.26, 0.16)
LINE = (0.20, 0.12, 0.08)
GOLD = (0.95, 0.80, 0.30)
HILITE = (1.0, 0.92, 0.80)   # viền sáng từ nguồn trên-trái

# brow: (dy đầu trong, dy đầu ngoài); lid: sụp mí (+ = che nhiều); smile: khóe miệng; eyeR: mở mắt
EXPR = {
    "neutral":    dict(brow=(0.0, 0.0), lid=0.0, smile=0.0, eyeR=1.0),
    "angry":      dict(brow=(1.8, -1.0), lid=0.55, smile=-1.2, eyeR=0.75),
    "determined": dict(brow=(1.0, -0.5), lid=0.3, smile=-0.3, eyeR=0.9),
    "sad":        dict(brow=(-1.6, 0.9), lid=-0.1, smile=-1.1, eyeR=1.0),
    "shout":      dict(brow=(-1.4, -1.0), lid=-0.5, smile=-0.2, eyeR=1.3),
    "smile":      dict(brow=(-0.4, -0.3), lid=0.15, smile=1.0, eyeR=0.7),
    "fear":       dict(brow=(-2.0, 0.6), lid=-0.6, smile=-0.6, eyeR=1.45),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, a=1.0, edge=None, lw=0.8):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb, a)
    if edge is None:
        ctx.fill(); return
    ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, edge); ctx.stroke()


def _kit_colors(kit):
    return dict(
        skin=hex2rgb(kit.get("mau_da", "#C68E5A")),
        cloth=hex2rgb(kit.get("mau_ao", "#8D4925")),
        armor=hex2rgb(kit.get("mau_giap", "#6D4C41")),
        trim=hex2rgb(kit.get("mau_vien", "#E53935")),
        red=hex2rgb(kit.get("mau_co", "#C62828")),
    )


# ---------------------------------------------------------------- khuôn mặt
def _mouth(ctx, vis, e):
    cx, cy = 3.2, 6.0
    sm = e["smile"]
    if vis == "A":          # a, ă, â: mở lớn, có lưỡi
        _ell(ctx, cx, cy + 0.2, 2.1, 2.4, DARK_MOUTH, edge=OUTLINE, lw=0.5)
        _ell(ctx, cx, cy + 1.3, 1.2, 0.6, (0.85, 0.42, 0.42), a=0.9)
    elif vis == "E":        # e, ê: mở vừa, kéo ngang
        _ell(ctx, cx, cy, 2.7, 1.4, DARK_MOUTH, edge=OUTLINE, lw=0.5)
    elif vis == "I":        # i, y: hé dẹt
        _ell(ctx, cx, cy - 0.2 * sm, 2.9, 0.8, DARK_MOUTH, edge=OUTLINE, lw=0.5)
    elif vis == "O":        # o, ô, ơ: tròn
        _ell(ctx, cx, cy, 1.5, 1.8, DARK_MOUTH, edge=OUTLINE, lw=0.5)
    elif vis == "U":        # u, ư: chu môi nhô ra
        _ell(ctx, cx + 0.8, cy, 1.1, 1.3, DARK_MOUTH, edge=LIP, lw=1.0)
    elif vis == "F":        # ph, v: răng trên chạm môi dưới
        _poly(ctx, [(cx - 1.8, cy - 1.4), (cx + 1.8, cy - 1.4), (cx + 1.8, cy - 0.6), (cx - 1.8, cy - 0.6)],
              (0.97, 0.95, 0.90), outline=False)
        _ell(ctx, cx, cy + 0.2, 2.0, 0.9, LIP, edge=OUTLINE, lw=0.5)
    else:                   # X: m, b, p – môi khép, khối môi dày
        cl = (cx - 2.3, cy - 0.6 * sm); cr = (cx + 2.3, cy - 0.6 * sm)
        _ell(ctx, cx, cy + 0.1, 2.3, 1.0, LIP, edge=OUTLINE, lw=0.4)
        ctx.move_to(*cl); ctx.curve_to(cx - 1.0, cy + 0.4, cx + 1.0, cy + 0.4, *cr)
        _c(ctx, (0.35, 0.12, 0.10)); ctx.set_line_width(0.6); ctx.stroke()


def _head(ctx, cx, cy, r, kit, expr, vis):
    """Đầu tại (cx, cy), bán kính r. Hệ cục bộ: bán kính đầu = 10."""
    e = EXPR.get(expr, EXPR["neutral"])
    k = r / 10.0
    col = _kit_colors(kit)
    skin, red = col["skin"], col["red"]
    lw = 2.0 / k
    ctx.save(); ctx.translate(cx, cy); ctx.scale(k, k)
    # búi tóc sau gáy, đuôi khăn đỏ bay về sau
    _circle(ctx, -9.5, -4, 4.8, HAIR, outline=False)
    _circle(ctx, -10.5, -7, 2.4, HAIR, outline=False)
    _seg(ctx, (-9, -6), (-18, -1), 2.6, red, outline=False)
    _seg(ctx, (-18, -1), (-23, 5), 2.2, red, outline=False)
    # tóc mai bên thái dương, chải gọn
    _poly(ctx, [(-9.5, -2), (-7.5, -8), (-4.5, -7), (-8, 1)], HAIR, outline=False)
    _circle(ctx, 0, 0, 10, skin, lw=lw)
    # viền sáng trên-trái (nguồn sáng)
    ctx.arc(0, 0, 9.2, math.pi * 1.05, math.pi * 1.45); _c(ctx, HILITE, 0.55); ctx.set_line_width(0.6); ctx.stroke()
    # khăn đỏ quấn trán + trâm vàng cài tóc
    _poly(ctx, [(-9.5, -4), (9.5, -6), (8.5, -9.5), (-9, -8)], red, lw=lw)
    _seg(ctx, (-9, -8), (9, -10.5), 0.6, shade(red, 0.7), outline=False)
    _seg(ctx, (5.5, -9.6), (8.5, -13.5), 0.7, GOLD, outline=False)
    _circle(ctx, 8.6, -13.8, 0.8, GOLD, outline=False)
    # lông mày thanh, cong nhẹ
    bi, bo = e["brow"]
    _seg(ctx, (-1.0, -3.8 + bi), (-3.4, -4.1), 0.45, HAIR, outline=False)
    _seg(ctx, (-3.4, -4.1), (-5.4, -3.4 + bo), 0.45, HAIR, outline=False)
    _seg(ctx, (1.6, -3.8 + bi), (3.6, -4.2), 0.45, HAIR, outline=False)
    _seg(ctx, (3.6, -4.2), (5.8, -3.4 + bo), 0.45, HAIR, outline=False)
    # mắt: lòng trắng, con ngươi, mi trên dày, đuôi mắt hơi xếch
    for ex, ey, er in ((-3.0, -1.2, 1.25), (3.2, -1.0, 1.1)):
        ry = 1.05 * e["eyeR"]
        _ell(ctx, ex, ey, 1.5 * er, ry, (0.96, 0.94, 0.90), edge=LINE, lw=lw * 0.35)
        _circle(ctx, ex + 0.3, ey + 0.1, 0.8, HAIR, outline=False)
        _circle(ctx, ex + 0.1, ey - 0.3, 0.25, (1, 1, 1), outline=False)
        lidy = ey - 0.3 * ry + e["lid"] * ry * 1.2
        _poly(ctx, [(ex - 2, ey - ry - 1), (ex + 2, ey - ry - 1), (ex + 2, lidy), (ex - 2, lidy)], skin, outline=False)
        _seg(ctx, (ex - 1.7, lidy), (ex + 1.7, lidy), 0.7, HAIR, outline=False)
        _seg(ctx, (ex - 1.8, lidy), (ex - 2.6, lidy - 0.3), 0.35, HAIR, outline=False)  # đuôi mi
    # mũi: sống sáng + cánh mũi tối, má hồng khi vui
    _seg(ctx, (3.6, 0.0), (4.8, 2.6), 0.5, shade(skin, 0.72), outline=False)
    _seg(ctx, (4.0, 3.0), (3.2, 3.3), 0.4, shade(skin, 0.6), outline=False)
    if e["smile"] > 0.5:
        _ell(ctx, 1.8, 3.0, 1.8, 1.1, (0.9, 0.35, 0.4), a=0.4)
    # cằm: bóng nhẹ dưới môi
    _ell(ctx, 1.5, 8.4, 3.0, 1.0, shade(skin, 0.85), a=0.6)
    _mouth(ctx, vis, e)
    ctx.restore()


# ---------------------------------------------------------------- ngựa
def _horse(ctx, kit, anim, ph):
    col = _kit_colors(kit)
    run = anim == "run"
    atk = anim == "attack"
    s = math.sin(TAU * ph)
    bob = (5 if run else 2) * abs(s)
    amp = 30 if run else (4 if (atk or anim == "idle") else 16)
    dark = shade(HORSE, 0.72)

    def leg(x, off):
        a = amp * math.sin(TAU * (ph + off))
        top = (x, -72 - bob); k = _pt(top, a, 36); f = _pt(k, a - (20 if a > 0 else 4), 34)
        _seg(ctx, top, k, 9, dark); _seg(ctx, k, f, 6, dark)
        _poly(ctx, [(f[0] - 3, f[1]), (f[0] + 5, f[1]), (f[0] + 5, f[1] + 3), (f[0] - 3, f[1] + 3)], HAIR, lw=0.8)

    leg(-44, 0.5); leg(36, 0.0)
    _seg(ctx, (-68, -94 - bob), (-94, -60 + 6 * s), 5, (0.10, 0.07, 0.05))      # đuôi
    _ell(ctx, -4, -88 - bob, 68, 31, HORSE, edge=OUTLINE, lw=2)                 # thân
    ctx.arc(-4, -88 - bob, 60, math.pi * 1.1, math.pi * 1.4); _c(ctx, HILITE, 0.35); ctx.set_line_width(2); ctx.stroke()
    _poly(ctx, [(40, -100 - bob), (62, -142 - bob), (80, -136 - bob), (62, -86 - bob)], HORSE)
    _poly(ctx, [(62, -146 - bob), (96, -126 - bob), (94, -114 - bob), (66, -124 - bob)], HORSE)
    _circle(ctx, 74, -136 - bob, 2, (0, 0, 0), outline=False)
    leg(-36, 0.5); leg(50, 0.0)
    _poly(ctx, [(-28, -110 - bob), (22, -110 - bob), (18, -96 - bob), (-24, -96 - bob)], col["red"])
    _seg(ctx, (-28, -97 - bob), (22, -97 - bob), 3, col["trim"], outline=False)


# ---------------------------------------------------------------- người cưỡi
def _rider(ctx, kit, anim, ph, expr, vis):
    """Người cưỡi, gốc = hông. Mặt quay phải."""
    col = _kit_colors(kit)
    skin, cloth, armor, trim = col["skin"], col["cloth"], col["armor"], col["trim"]
    pants = shade(cloth, 0.7)
    atk = anim == "attack"
    dr = min(1.0, ph / 0.55) if atk else 0.0
    released = atk and ph >= 0.58
    # nhịp thân theo ngựa
    bounce = (3.0 * abs(math.sin(TAU * ph)) if anim in ("walk", "run") else 0.0)
    sh = (4.0, -40.0 - bounce)
    hc = (7.0, -55.0 - bounce)

    # chân gần
    knee = (20.0, 8.0); ankle = (18.0, 30.0)
    _seg(ctx, (0, 0), knee, 9, pants)
    _seg(ctx, knee, ankle, 8, pants)
    _poly(ctx, [(ankle[0] - 3, ankle[1] - 3), (ankle[0] + 9, ankle[1] - 2), (ankle[0] + 9, ankle[1] + 3),
                (ankle[0] - 3, ankle[1] + 3)], HAIR, lw=1)

    # tay kéo dây (xa) – vẽ trước thân
    if atk:
        D = (sh[0] - 2 + (1 - dr) * 22, sh[1] + 14 + (1 - dr) * 20)
        if released:
            D = (sh[0] + 6, sh[1] + 16)
    else:
        D = (sh[0] + 10, sh[1] + 30)
    elb_b = (sh[0] - 4, sh[1] + 18)
    _seg(ctx, sh, elb_b, 6, shade(cloth, 0.8))
    _seg(ctx, elb_b, D, 5, shade(cloth, 0.8))

    # váy áo hồng sẫm
    _poly(ctx, [(-10, 0), (12, -2), (26, 12), (-12, 14)], ROBE, lw=1.5)
    _poly(ctx, [(-10, 0), (12, -2), (26, 12), (-12, 14)], shade(ROBE, 0.7), outline=False)
    torso = [(-7, 2), (7, 2), (sh[0] + 8, sh[1]), (sh[0] - 8, sh[1])]
    _poly(ctx, torso, ROBE)
    _poly(ctx, [(sh[0] + 1, sh[1]), (sh[0] + 8, sh[1]), (7, 2), (1, 2)], shade(ROBE, 0.7), outline=False)
    _seg(ctx, (sh[0] - 7, sh[1] - 0.5), (sh[0] - 1, sh[1] - 11), 0.8, HILITE, outline=False)  # viền sáng
    # giáp ngực + viền đỏ
    _poly(ctx, [(sh[0] - 6, sh[1] + 1), (sh[0] + 6, sh[1] + 1), (3, -12 - bounce), (-4, -12 - bounce)], armor, lw=1.2)
    _seg(ctx, (sh[0] - 6, sh[1] + 2), (sh[0] + 6, sh[1] + 2), 1.6, trim, outline=False)
    _seg(ctx, (sh[0], sh[1] + 1), (hc[0] - 1, hc[1] + 8), 5, skin, outline=False)

    # cung (lớn hơn) và tay gần
    F = (sh[0] + 34, sh[1] + 6) if atk else (sh[0] + 30, sh[1] + 16)
    elb_f = ((sh[0] + F[0]) / 2, (sh[1] + F[1]) / 2 + 8)
    _seg(ctx, sh, elb_f, 7, cloth)
    _seg(ctx, elb_f, F, 6, cloth)
    _circle(ctx, F[0], F[1], 3, skin, lw=1)
    ang = 0.95
    R = 24
    cc = (F[0] - 20, F[1])
    p1 = (cc[0] + R * math.cos(-ang), cc[1] + R * math.sin(-ang))
    p2 = (cc[0] + R * math.cos(ang), cc[1] + R * math.sin(ang))
    ctx.move_to(*p1)
    ctx.arc(cc[0], cc[1], R, -ang, ang)
    ctx.set_line_width(5); _c(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(3); _c(ctx, WOOD); ctx.stroke()
    _seg(ctx, p1, D, 0.9, (0.92, 0.90, 0.85), outline=False)
    _seg(ctx, D, p2, 0.9, (0.92, 0.90, 0.85), outline=False)
    if released:
        tip = (F[0] + 78, F[1] - 2)
        _seg(ctx, (F[0] - 14, F[1]), tip, 1.8, WOOD, outline=False)
        _poly(ctx, [tip, (tip[0] - 7, tip[1] - 3), (tip[0] - 7, tip[1] + 3)], (0.75, 0.75, 0.78), lw=0.8)

    _head(ctx, hc[0], hc[1], 9.5, kit, expr, vis)


# ---------------------------------------------------------------- bố cục
def _shadow(ctx, x, y, rx, a):
    _ell(ctx, x, y, rx, 6, HAIR, a=a)
    _ell(ctx, x, y, rx * 0.5, 3, HAIR, a=a * 0.8)   # bóng tiếp xúc đậm hơn


def _draw_full(ctx, kit, anim, ph, expr, vis):
    ctx.save()
    if anim == "dead":
        _shadow(ctx, 0, 0, 80, 0.3)
        ctx.translate(-8, -6); ctx.rotate(math.pi / 2)
        _rider(ctx, kit, "idle", 0.0, expr, vis)
        ctx.restore()
        return
    _shadow(ctx, 0, 0, 95, 0.3)
    horse_anim = {"walk": "walk", "run": "run", "attack": "attack"}.get(anim, "idle")
    hp = 0.0 if anim == "die" else ph
    bob = 0.0 if anim == "die" else ((5 if anim == "run" else 2) * abs(math.sin(TAU * ph)) if anim in ("walk", "run") else 0.0)
    _horse(ctx, kit, horse_anim, hp)
    ctx.save()
    ctx.translate(-4, -118 - bob)
    if anim == "die":
        ctx.rotate(math.radians(-95 * min(1.0, ph * 1.3)))
        _rider(ctx, kit, "idle", 0.0, expr, vis)
    else:
        _rider(ctx, kit, anim if anim in ("walk", "run") else "attack" if anim == "attack" else "idle",
               ph, expr, vis)
    ctx.restore()
    ctx.restore()


def _draw_bust(ctx, kit, expr, vis):
    col = _kit_colors(kit)
    skin, cloth, armor, trim = col["skin"], col["cloth"], col["armor"], col["trim"]
    # vai và cánh tay (tay xuôi, bàn tay ở trước ngực)
    _poly(ctx, [(-44, -12), (-22, -22), (-14, -4), (-46, 30)], ROBE, lw=2.0)
    _poly(ctx, [(44, -12), (22, -22), (14, -4), (46, 30)], shade(ROBE, 0.72), lw=2.0)
    _circle(ctx, -40, 34, 6, skin, lw=1.5)
    # thân áo hồng sẫm, ánh sáng trái trên, mặt phải tối
    _poly(ctx, [(-50, -14), (50, -14), (60, 100), (-60, 100)], ROBE, lw=2.0)
    _poly(ctx, [(18, -14), (50, -14), (60, 100), (20, 100)], shade(ROBE, 0.72), outline=False)
    _seg(ctx, (-46, -10), (-54, 80), 1.6, HILITE, outline=False)
    # áo trong nâu, giáp và viền đỏ
    _poly(ctx, [(-16, -14), (16, -14), (0, 40)], cloth, lw=1.5)
    _poly(ctx, [(-30, -10), (-10, -10), (-14, 60), (-36, 40)], armor, lw=1.5)
    _poly(ctx, [(30, -10), (10, -10), (14, 60), (36, 40)], shade(armor, 0.85), lw=1.5)
    _seg(ctx, (-30, -10), (-36, 40), 2.4, trim, outline=False)
    _seg(ctx, (30, -10), (36, 40), 2.4, trim, outline=False)
    # cổ + bóng cằm đổ xuống cổ
    _poly(ctx, [(-10, -34), (10, -34), (10, -14), (-10, -14)], skin, lw=1.2)
    _poly(ctx, [(-10, -34), (-3, -34), (-3, -14), (-10, -14)], shade(skin, 0.85), outline=False)
    _ell(ctx, 0, -33, 10, 3, shade(skin, 0.7), a=0.6)
    _head(ctx, 0, -62, 30, kit, expr, vis)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân (gốc = chạm đất). view="bust": cận cảnh nửa người (gốc = giữa ngực).
    anim: idle | walk | run | attack | die | dead ; expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X (m,b,p) | A (a,ă,â) | E (e,ê) | I (i,y) | O (o,ô,ơ) | U (u,ư) | F (ph,v)."""
    if expr not in EXPR:
        expr = "neutral"
    ph = float(ph) % 1.0
    ctx.save()
    if view == "bust":
        _draw_bust(ctx, kit, expr, mouth)
    else:
        _draw_full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
