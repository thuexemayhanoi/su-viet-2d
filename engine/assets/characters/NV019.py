# -*- coding: utf-8 -*-
"""NV019 Thiều Hoa - nữ tướng khởi nghĩa (năm 42–43), cưỡi ngựa, đeo cung.
Cutout 2D bằng cairo. view="full": gốc tại điểm chạm đất, 100 đơn vị = 1,8 m.
view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao ~60 đơn vị.
Ánh sáng: nguồn sáng ở phía trên-trái; mặt tối là phần ngoài vòng sáng, đổ về bên phải-dưới."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV019", "ten": "Thiều Hoa", "height": 1.0}

TAU = math.tau
CHAR_RGB = hex2rgb("#E91E63")
ROBE = shade(CHAR_RGB, 0.55)
ROBE_HI = shade(CHAR_RGB, 0.75)
HAIR = (0.07, 0.05, 0.04)
HAIR_HI = (0.20, 0.14, 0.10)
LIP = (0.62, 0.22, 0.22)
GOLD = (0.92, 0.76, 0.32)
WOOD = (0.45, 0.30, 0.15)

EXPR = {
    "neutral":    dict(tl=0.0,   tr=0.0,   by=-0.34, eye=0.85, mc=0.00, bend=0.0, slit=0.0),
    "angry":      dict(tl=-0.10, tr=0.12,  by=-0.36, eye=0.40, mc=-0.03, bend=-0.03, slit=0.5),
    "determined": dict(tl=-0.02, tr=0.04,  by=-0.36, eye=0.6,  mc=0.00, bend=0.0, slit=0.3),
    "sad":        dict(tl=0.14,  tr=-0.10, by=-0.31, eye=0.8,  mc=-0.05, bend=-0.05, slit=0.0),
    "shout":      dict(tl=-0.03, tr=-0.03, by=-0.42, eye=1.05, mc=0.0, bend=0.0, slit=0.0),
    "smile":      dict(tl=0.0,   tr=0.0,   by=-0.34, eye=0.45, mc=0.05, bend=0.05, slit=0.0),
    "fear":       dict(tl=-0.08, tr=-0.08, by=-0.42, eye=1.25, mc=0.0, bend=0.0, slit=0.0),
}

VISEME = {
    "A": (0.15, 0.17, "oval"),
    "E": (0.19, 0.10, "spread"),
    "I": (0.15, 0.06, "spread"),
    "O": (0.09, 0.10, "round"),
    "U": (0.06, 0.07, "round"),
    "F": (0.13, 0.05, "teeth"),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _path_poly(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _terminator(ctx, path_fn, lx, ly, lr, strength=0.55):
    """Mặt tối: phủ phần ngoài vòng sáng (lx, ly, lr); đậm hơn ở rìa phải-dưới, kèm dải rim sáng."""
    ctx.save()
    path_fn(); ctx.clip()
    ctx.rectangle(-3000, -3000, 6000, 6000)
    ctx.arc(lx, ly, lr, 0, TAU)
    ctx.set_fill_rule(1)  # EVEN_ODD
    _c(ctx, (0.08, 0.01, 0.04), strength)
    ctx.fill()
    ctx.restore()


def lit_poly(ctx, pts, rgb, lw=2.0):
    _poly(ctx, pts, rgb, lw=lw)
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    w = max(xs) - min(xs); h = max(ys) - min(ys)
    _terminator(ctx, lambda: _path_poly(ctx, pts),
                min(xs) + 0.25 * w, min(ys) + 0.15 * h, 0.7 * max(w, h))
    # điểm sáng nhỏ ở vùng được chiếu sáng
    _circle(ctx, min(xs) + 0.25 * w, min(ys) + 0.2 * h, 0.05 * max(w, h), (1, 0.9, 0.85), outline=False)


def lit_circle(ctx, x, y, r, rgb, lw=2.0):
    _circle(ctx, x, y, r, rgb, lw=lw)
    _terminator(ctx, lambda: ctx.arc(x, y, r, 0, TAU), x - 0.35 * r, y - 0.35 * r, 1.1 * r, 0.5)


def _ground_shadow(ctx, x, w=70):
    ctx.save()
    ctx.translate(x, 0); ctx.scale(1, 0.1)
    ctx.arc(0, 0, w, 0, TAU)
    ctx.restore()
    _c(ctx, (0.05, 0.03, 0.02), 0.40)
    ctx.fill()


def _arm(sh, a):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    return e, h


# ---------------------------------------------------------------- khuôn mặt
def face(ctx, cx, cy, r, expr, mouth, skin, trim):
    def P(dx, dy):
        return (cx + dx * r, cy + dy * r)

    e = EXPR.get(expr, EXPR["neutral"])
    lw = max(1.4, r * 0.085)
    _circle(ctx, *P(0.2, 0.22), r * 0.16, (0.92, 0.45, 0.45), outline=False)
    # mày mảnh, cong nhẹ; giận và sợ vẫn giữ nét đọc được
    _seg(ctx, P(-0.26, e["by"] + e["tl"]), P(0.08, e["by"] + e["tr"]), lw * 1.2, HAIR, outline=False)
    _seg(ctx, P(0.12, e["by"] + e["tr"]), P(0.36, e["by"] + 0.04), lw * 1.0, HAIR, outline=False)
    for ex, sc in ((-0.02, 1.0), (0.34, 0.85)):
        ox, oy = P(ex, -0.10)
        k = max(0.25, e["eye"] * sc)
        ctx.save(); ctx.translate(ox, oy); ctx.scale(1, k)
        ctx.arc(0, 0, r * 0.14, 0, TAU); ctx.restore()
        _c(ctx, (0.97, 0.95, 0.90)); ctx.fill_preserve()
        _c(ctx, OUTLINE); ctx.set_line_width(lw * 0.6); ctx.stroke()
        _circle(ctx, ox + r * 0.03, oy + r * 0.02, r * 0.075, HAIR, outline=False)
        if e["eye"] < 0.7:
            _seg(ctx, (ox - r * 0.15, oy - r * 0.07), (ox + r * 0.15, oy - r * 0.07 + e["slit"] * r * 0.1),
                 lw * 1.5, OUTLINE, outline=False)
    _seg(ctx, P(0.36, -0.02), P(0.42, 0.14), lw, shade(skin, 0.7), outline=False)
    _circle(ctx, *P(-0.18, 0.12), r * 0.08, GOLD, lw=1)
    mx, my = P(0.24, 0.40)
    if mouth in VISEME:
        w, h, kind = VISEME[mouth]
        w, h = w * r, max(h * r, 0.045 * r)
        if kind == "teeth":
            _poly(ctx, [(mx - w, my - h), (mx + w, my - h), (mx + w, my + h * 0.2), (mx - w, my + h * 0.2)],
                  (0.97, 0.96, 0.92), outline=False)
            _seg(ctx, (mx - w, my + h), (mx + w, my + h), lw, LIP, outline=False)
        elif kind == "spread":
            ctx.save(); ctx.translate(mx, my); ctx.scale(w, h)
            ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
            _c(ctx, (0.30, 0.08, 0.08)); ctx.fill_preserve()
            _c(ctx, LIP); ctx.set_line_width(lw); ctx.stroke()
        else:
            if expr == "shout":
                h = 0.19 * r
            ctx.save(); ctx.translate(mx, my); ctx.scale(w, h)
            ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
            _c(ctx, (0.28, 0.07, 0.07)); ctx.fill_preserve()
            _c(ctx, LIP); ctx.set_line_width(lw); ctx.stroke()
    else:
        if expr in ("fear", "shout"):
            ctx.save(); ctx.translate(mx, my); ctx.scale(0.09 * r, 0.10 * r)
            ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
            _c(ctx, (0.28, 0.07, 0.07)); ctx.fill_preserve()
            _c(ctx, LIP); ctx.set_line_width(lw); ctx.stroke()
        else:
            lx, ly = mx - 0.13 * r, my - e["mc"] * r
            rx, ry = mx + 0.13 * r, my - e["mc"] * r
            ctx.move_to(lx, ly)
            ctx.curve_to(mx - 0.05 * r, my + e["bend"] * r + 0.01 * r, mx + 0.05 * r, my + e["bend"] * r + 0.01 * r, rx, ry)
            _c(ctx, LIP); ctx.set_line_width(lw * 1.4); ctx.set_line_cap(1); ctx.stroke()


def _head(ctx, kit, cx, cy, r, expr, mouth, ph):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    back = [(cx - 0.55 * r, cy - 0.85 * r), (cx - 1.2 * r, cy - 0.3 * r), (cx - 1.15 * r, cy + 1.3 * r),
            (cx - 0.5 * r, cy + 1.5 * r), (cx - 0.1 * r, cy + 0.2 * r), (cx + 0.2 * r, cy - 0.85 * r)]
    _poly(ctx, back, HAIR, lw=2)
    _seg(ctx, (cx - 0.9 * r, cy - 0.2 * r), (cx - 0.8 * r, cy + 1.0 * r), 2.2, HAIR_HI, outline=False)
    flut = math.sin(TAU * ph) * r * 0.14
    tail = [(cx - 0.7 * r, cy - 0.78 * r), (cx - 1.5 * r, cy - 0.7 * r + flut),
            (cx - 2.15 * r, cy - 0.35 * r + flut), (cx - 1.7 * r, cy - 0.15 * r + flut * 0.5),
            (cx - 0.9 * r, cy - 0.5 * r)]
    _poly(ctx, tail, shade(trim, 0.85), lw=1.2)
    lit_circle(ctx, cx, cy, r, skin)
    face(ctx, cx, cy, r, expr, mouth, skin, trim)
    ctx.arc(cx, cy, r * 1.02, math.pi * 1.08, math.pi * 1.92)
    ctx.arc_negative(cx + 0.2 * r, cy - 0.15 * r, r * 0.78, math.pi * 1.80, math.pi * 1.25)
    ctx.close_path()
    _c(ctx, HAIR); ctx.fill_preserve(); ctx.set_line_width(1.5); _c(ctx, OUTLINE); ctx.stroke()
    ctx.arc(cx, cy, r * 0.9, math.pi * 1.12, math.pi * 1.88)
    ctx.set_line_width(r * 0.2); _c(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(r * 0.14); _c(ctx, trim); ctx.stroke()
    _seg(ctx, (cx - 0.1 * r, cy - 0.92 * r), (cx + 0.3 * r, cy - 0.92 * r), 1.2, shade(trim, 1.2), outline=False)


def _bow(ctx, hand, draw, flash):
    R, a = 30.0, 1.15
    cx, cy = hand[0] + R, hand[1]
    ctx.arc(cx, cy, R, math.pi - a, math.pi + a)
    ctx.set_line_width(4.8); _c(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(2.8); _c(ctx, WOOD); ctx.stroke()
    t1 = (cx - R * math.cos(a), cy + R * math.sin(a))
    t2 = (cx - R * math.cos(a), cy - R * math.sin(a))
    s = (hand[0] + 17.6 - 14 * draw, hand[1])
    ctx.move_to(*t1); ctx.line_to(*s); ctx.line_to(*t2)
    ctx.set_line_width(0.9); _c(ctx, (0.92, 0.92, 0.86)); ctx.stroke()
    if draw < 0.95 and flash <= 0:
        _seg(ctx, s, (s[0] + 36, s[1]), 1.8, (0.85, 0.80, 0.65))
        _poly(ctx, [(s[0] + 36, s[1]), (s[0] + 30, s[1] - 3), (s[0] + 30, s[1] + 3)], (0.6, 0.6, 0.62), lw=1)
    if flash > 0:
        _circle(ctx, s[0] + 40, s[1], 8 * flash, (1, 0.9, 0.5), outline=False)


def _horse(ctx, kit, ph, run):
    coat = (0.38, 0.23, 0.13)
    dark = shade(coat, 0.7)
    saddle = hex2rgb(kit.get("mau_co", "#C62828"))
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    s = math.sin(TAU * ph)
    bob = (5 if run else 2) * abs(s)
    amp = 30 if run else 14
    # chân: mỗi chân có khớp gối và móng; bob đồng bộ với pha chân
    for x, off, col in ((-60, 0.5, dark), (48, 0.0, dark), (-42, 0.0, coat), (40, 0.5, coat)):
        a = amp * math.sin(TAU * (ph + off))
        top = (x, -62 - bob); k = _pt(top, a, 30); f = _pt(k, a * 0.5, 30)
        _seg(ctx, top, k, 13, col); _seg(ctx, k, f, 10, col)
        _poly(ctx, [(f[0] - 6, f[1]), (f[0] + 10, f[1]), (f[0] + 10, f[1] + 6), (f[0] - 6, f[1] + 6)], HAIR, lw=1)
    # đuôi
    ctx.move_to(-86, -100 - bob); ctx.curve_to(-116, -88, -120, -58 + 8 * s, -104, -38 + 8 * s)
    ctx.set_line_width(9); _c(ctx, HAIR); ctx.stroke()
    # thân
    lit_poly(ctx, [(-90, -92 - bob), (-40, -118 - bob), (40, -116 - bob), (92, -100 - bob),
                   (80, -74 - bob), (-80, -68 - bob)], coat, lw=2)
    # cổ liền thân: đi từ vai lên đầu, không tách rời
    nod = 3 * s if run else 0
    neck = [(40, -112 - bob), (64, -158 - bob + nod), (84, -170 - bob + nod), (98, -158 - bob + nod),
            (88, -138 - bob + nod), (80, -104 - bob)]
    _poly(ctx, neck, coat, lw=2)
    # bờm dọc theo đỉnh cổ (dải tối liền, không móc rời)
    _poly(ctx, [(50, -112 - bob), (62, -156 - bob + nod), (74, -168 - bob + nod), (68, -150 - bob + nod), (58, -112 - bob)],
          HAIR, lw=1)
    # đầu ngựa: hình thoi dài, mũi hướng phải
    _poly(ctx, [(84, -168 - bob + nod), (118, -148 - bob + nod), (114, -132 - bob + nod), (86, -146 - bob + nod)], coat, lw=2)
    _circle(ctx, 110, -144 - bob + nod, 2.0, (0, 0, 0), outline=False)
    # yên và thảm yên đỏ viền vàng
    _poly(ctx, [(-34, -110 - bob), (28, -110 - bob), (24, -92 - bob), (-30, -92 - bob)], saddle, lw=1.5)
    _seg(ctx, (-34, -93 - bob), (28, -93 - bob), 3, trim, outline=False)


def _figure_full(ctx, kit, anim, ph, expr, mouth, mounted, horse_on):
    armor = hex2rgb(kit.get("mau_giap", "#6D4C41"))
    brown = hex2rgb(kit.get("mau_ao", "#8D4925"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    atk = "bow" if anim == "attack" else "idle"
    p = pose(anim if anim in ("idle", "walk", "run", "attack") else "idle", ph, atk)
    s = math.sin(TAU * ph)
    run = anim in ("run", "attack")
    if horse_on:
        _horse(ctx, kit, ph, run)
    if mounted:
        bob = (4 if run else 1.5) * abs(s)
        hip = (-6, -104 - bob)
        lean = 6 if run else 2
        armF, armB = (62 + 5 * s, 35), (55 + 5 * s, 45)
        if anim == "attack":
            armF, armB = p["armF"], p["armB"]
            lean = p["lean"]
    else:
        bob = p["bob"]
        hip = (0, -50 - bob)
        lean = p["lean"]
        armF, armB = p["armF"], p["armB"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 13)
    if anim in ("die", "dead"):
        ctx.save(); ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    eB, hB = _arm(sh, armB)
    _seg(ctx, sh, eB, 7, ROBE_HI); _seg(ctx, eB, hB, 6, ROBE_HI)
    _circle(ctx, hB[0], hB[1], 3.2, skin, lw=1)
    if mounted:
        for ox, col in ((0, shade(brown, 0.7)), (4, brown)):
            kn = (hip[0] + 26 + ox * 0.5, hip[1] + 14)
            ft = (kn[0] - 4, kn[1] + 22)
            _seg(ctx, (hip[0] + ox, hip[1] + 4), kn, 10, col)
            _seg(ctx, kn, ft, 9, col)
            _poly(ctx, [(ft[0] - 3, ft[1]), (ft[0] + 9, ft[1]), (ft[0] + 9, ft[1] + 4), (ft[0] - 3, ft[1] + 4)], HAIR, lw=1)
    else:
        for lg, col in ((p["legB"], shade(brown, 0.7)), (p["legF"], brown)):
            k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
            _seg(ctx, hip, k, 9, col); _seg(ctx, k, f, 8, col)
            _poly(ctx, [(f[0] - 3, f[1] - 2), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)], HAIR, lw=1)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 12 * n[0], hip[1] - 12 * n[1]), (hip[0] + 12 * n[0], hip[1] + 12 * n[1]),
             (sh[0] + 10 * n[0], sh[1] + 10 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])]
    lit_poly(ctx, torso, ROBE)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 9 * n[0] - 4 * n[1], mid[1] - 9 * n[1] + 4 * n[0]),
            (mid[0] + 9 * n[0] - 4 * n[1], mid[1] + 9 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    lit_poly(ctx, vest, armor, lw=1.4)
    _seg(ctx, vest[0], vest[1], 2.4, GOLD, outline=False)
    _poly(ctx, [(hip[0] - 13, hip[1] - 2), (hip[0] + 13, hip[1] - 2), (hip[0] + 17, hip[1] + 18), (hip[0] - 17, hip[1] + 18)],
          shade(ROBE, 1.05), lw=1.5)
    _seg(ctx, (hip[0] - 13, hip[1] - 1), (hip[0] + 13, hip[1] - 1), 3.2, GOLD, outline=False)
    _head(ctx, kit, head[0], head[1], 11.0, expr, mouth, ph)
    eF, hF = _arm(sh, armF)
    _seg(ctx, sh, eF, 7.5, ROBE); _seg(ctx, eF, hF, 6.5, ROBE)
    _circle(ctx, hF[0], hF[1], 3.2, skin, lw=1)
    draw = min(1.0, ph / 0.55) if anim == "attack" else 0.0
    flash = 1.0 if anim == "attack" and 0.58 < ph < 0.7 else 0.0
    _bow(ctx, hF, draw, flash)
    if anim in ("die", "dead"):
        ctx.restore()


def _figure_bust(ctx, kit, expr, mouth, ph):
    armor = hex2rgb(kit.get("mau_giap", "#6D4C41"))
    brown = hex2rgb(kit.get("mau_ao", "#8D4925"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    # cổ dày hơn
    _poly(ctx, [(-12, -46), (12, -46), (13, -30), (-13, -30)], shade(skin, 0.92), lw=1.5)
    _seg(ctx, (-13, -33), (13, -33), 3, shade(skin, 0.7), outline=False)
    # vai tròn: đường cong bằng nhiều điểm
    shoulder = [(-58, 10), (-56, -10), (-48, -24), (-34, -33), (-16, -37), (0, -38),
                (16, -37), (34, -33), (48, -24), (56, -10), (58, 10)]
    lit_poly(ctx, shoulder, ROBE, lw=2.5)
    lit_poly(ctx, [(-30, -6), (-26, -26), (-10, -30), (0, -20), (10, -30), (26, -26), (30, -6)], armor, lw=2)
    _seg(ctx, (-30, -6), (-26, -26), 3, GOLD, outline=False)
    _seg(ctx, (26, -26), (30, -6), 3, GOLD, outline=False)
    _seg(ctx, (-12, -34), (0, -22), 3.5, GOLD); _seg(ctx, (12, -34), (0, -22), 3.5, GOLD)
    # dây ống tên chéo ngực, đặt tách khỏi viền yếm
    _seg(ctx, (-46, -28), (36, 10), 6, brown)
    _seg(ctx, (32, 6), (42, -8), 2, (0.9, 0.88, 0.8), outline=False)
    _head(ctx, kit, 0, -68, 30, expr, mouth, ph)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân (gốc chạm đất). view="bust": cận cảnh nửa người (gốc giữa ngực)."""
    ctx.save()
    if view == "bust":
        _figure_bust(ctx, kit, expr, mouth, ph)
    elif anim in ("die", "dead"):
        _ground_shadow(ctx, 0, 90)
        _figure_full(ctx, kit, anim, ph, expr, mouth, mounted=False, horse_on=True)
    else:
        _ground_shadow(ctx, 0, 110)
        _figure_full(ctx, kit, anim, ph, expr, mouth, mounted=True, horse_on=True)
    ctx.restore()
