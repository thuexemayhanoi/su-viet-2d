# -*- coding: utf-8 -*-
"""NV171 Phan Văn Lân - tướng Tây Sơn (1788), cưỡi ngựa, cầm đao.
Vẽ bằng cairo theo kiểu cắt giấy. full: gốc ở chạm đất, bust: gốc giữa ngực.
Nguồn sáng ở trên-trái: mặt phải, thân phải và vùng dưới cằm tối hơn; bóng đổ lệch về phải."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV171", "ten": "Phan Văn Lân", "height": 1.0}

TAU = math.tau
HORSE = (0.36, 0.22, 0.13)
STEEL = (0.80, 0.80, 0.83)
WOOD = (0.42, 0.28, 0.16)
SKIN_SH = 0.80
BASE = {"mau_ao": "#C62828", "mau_giap": "#212121", "mau_vien": "#FFEB3B",
        "mau_da": "#B07A4F", "mau_co": "#C62828", "chu_tren_co": "Tây Sơn"}

# khẩu hình: (nửa rộng, cao) theo đơn vị R; O/U giới hạn để không thành khối đen
VISEME = {"X": (0.20, 0.0), "A": (0.13, 0.26), "E": (0.24, 0.12),
          "I": (0.20, 0.05), "O": (0.10, 0.16), "U": (0.08, 0.09), "F": (0.17, 0.06)}

EXPR = {
    "neutral":    dict(brow_y=-0.38, slope=0.0,  eye="open",   c=0.0),
    "angry":      dict(brow_y=-0.40, slope=1.0,  eye="narrow", c=0.05),
    "determined": dict(brow_y=-0.39, slope=0.40, eye="narrow", c=0.0),
    "sad":        dict(brow_y=-0.36, slope=-0.9, eye="droop",  c=0.07),
    "shout":      dict(brow_y=-0.46, slope=-0.3, eye="wide",   c=0.0),
    "smile":      dict(brow_y=-0.40, slope=-0.1, eye="smile",  c=-0.08),
    "fear":       dict(brow_y=-0.50, slope=-0.9, eye="round",  c=0.02),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=1.5, rot=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _shadow(ctx, w, y=2):
    """bóng đổ dưới chân, lệch về phải theo nguồn sáng trên-trái."""
    ctx.save(); ctx.translate(0.06 * w, y); ctx.scale(w, 6); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0.05, 0.03, 0.02, 0.32); ctx.fill()


def _mouth(ctx, mx, my, R, expr, vis):
    ex = EXPR[expr]
    w, h = VISEME.get(vis, VISEME["X"])
    w *= R; h *= R
    c = ex["c"] * R
    if expr == "shout":
        h = max(h, 0.30 * R); w = max(w, 0.18 * R)
    if expr == "fear":
        h = max(h, 0.16 * R); w = max(w, 0.13 * R)
    lw = max(1.0, R * 0.10)
    if h < 0.05 * R:                     # môi khép (m, b, p)
        _seg(ctx, (mx - w, my + c), (mx + w, my + c), lw * 1.1, (0.22, 0.08, 0.06), outline=False)
        return
    top = my - h / 2 + c * 0.5
    bot = my + h / 2 + c * 0.5
    _poly(ctx, [(mx - w, my + c), (mx - 0.35 * w, top), (mx + 0.35 * w, top), (mx + w, my + c),
                (mx + 0.35 * w, bot), (mx - 0.35 * w, bot)], (0.25, 0.10, 0.08), lw=max(0.8, lw * 0.5))
    if vis == "F":                       # răng trên chạm môi dưới
        _poly(ctx, [(mx - 0.7 * w, top), (mx + 0.7 * w, top),
                    (mx + 0.7 * w, top + 0.06 * R), (mx - 0.7 * w, top + 0.06 * R)],
              (0.97, 0.95, 0.90), lw=0.5)
    elif vis in ("A", "E") and h > 0.14 * R:   # lưỡi nhỏ khi mở
        _ell(ctx, mx + 0.04 * R, bot - 0.05 * R, 0.4 * w, 0.2 * h, (0.58, 0.26, 0.24), outline=False)


def _head(ctx, hx, hy, R, kit, expr, vis, beard=True):
    skin = hex2rgb(kit["mau_da"])
    red = hex2rgb(kit["mau_co"])
    gold = hex2rgb(kit["mau_vien"])
    scarf_dk = shade(red, 0.72)
    lw = max(1.0, R * 0.12)
    e = EXPR[expr]
    # đuôi khăn bay về sau
    _poly(ctx, [(hx - 0.5 * R, hy - 0.55 * R), (hx - 1.9 * R, hy - 0.95 * R),
                (hx - 2.1 * R, hy - 0.35 * R), (hx - 0.9 * R, hy - 0.2 * R)], scarf_dk, lw=lw * 0.8)
    _ell(ctx, hx - 0.92 * R, hy + 0.08 * R, 0.22 * R, 0.30 * R, shade(skin, 0.7), lw=lw * 0.7)
    ctx.save()
    ctx.arc(hx, hy, R, 0, TAU); ctx.clip()
    _c(ctx, shade(skin, SKIN_SH)); ctx.paint()
    _c(ctx, skin); ctx.arc(hx - 0.18 * R, hy - 0.2 * R, 0.92 * R, 0, TAU); ctx.fill()
    ctx.move_to(hx - 2 * R, hy - 0.42 * R)
    ctx.curve_to(hx - 0.5 * R, hy - 0.22 * R, hx + 0.5 * R, hy - 0.58 * R, hx + 2 * R, hy - 0.36 * R)
    ctx.line_to(hx + 2 * R, hy - 3 * R); ctx.line_to(hx - 2 * R, hy - 3 * R); ctx.close_path()
    _c(ctx, scarf_dk); ctx.fill()
    ctx.restore()
    ctx.arc(hx, hy, R, 0, TAU); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    _seg(ctx, (hx - 0.85 * R, hy - 0.40 * R), (hx + 0.85 * R, hy - 0.42 * R),
         max(1.2, R * 0.09), gold, outline=False)
    ey = hy - 0.06 * R
    by = hy + e["brow_y"] * R
    for i, ex in enumerate((hx + 0.05 * R, hx + 0.40 * R)):
        sg = e["slope"] if i == 0 else -e["slope"]
        _seg(ctx, (ex - 0.17 * R, by - sg * 0.09 * R), (ex + 0.17 * R, by + sg * 0.09 * R),
             max(1.6, R * 0.15), (0.08, 0.05, 0.03), outline=False)
        if e["eye"] == "smile":
            ctx.arc(ex, ey + 0.05 * R, 0.15 * R, math.pi * 1.15, math.pi * 1.85)
            ctx.set_line_width(max(1.2, R * 0.12)); _c(ctx, OUTLINE); ctx.stroke()
            continue
        ry = {"open": 0.13, "narrow": 0.08, "droop": 0.11, "wide": 0.17, "round": 0.20}[e["eye"]] * R
        rx = 0.16 * R if e["eye"] != "round" else 0.12 * R
        _ell(ctx, ex, ey, rx, ry, (0.98, 0.96, 0.93), outline=False)
        _circle(ctx, ex + 0.04 * R, ey + 0.01 * R, max(1.4, 0.09 * R), (0.05, 0.03, 0.02), outline=False)
        if e["eye"] == "narrow":
            _seg(ctx, (ex - 0.16 * R, ey - 0.07 * R), (ex + 0.16 * R, ey + 0.0 * R),
                 max(1.2, R * 0.13), OUTLINE, outline=False)
        elif e["eye"] == "droop":
            _seg(ctx, (ex - 0.16 * R, ey - 0.02 * R), (ex + 0.16 * R, ey - 0.09 * R),
                 max(1.2, R * 0.11), OUTLINE, outline=False)
    # mũi: sống mũi tối và cánh mũi bên phải
    _seg(ctx, (hx + 0.26 * R, hy - 0.02 * R), (hx + 0.36 * R, hy + 0.17 * R),
         max(1.1, R * 0.10), shade(skin, 0.62), outline=False)
    _seg(ctx, (hx + 0.20 * R, hy + 0.20 * R), (hx + 0.34 * R, hy + 0.20 * R),
         max(1.0, R * 0.07), shade(skin, 0.6), outline=False)
    # ria mép mỏng sát trên miệng
    _seg(ctx, (hx + 0.16 * R, hy + 0.29 * R), (hx + 0.42 * R, hy + 0.28 * R),
         max(1.3, R * 0.10), (0.08, 0.06, 0.05), outline=False)
    _mouth(ctx, hx + 0.28 * R, hy + 0.40 * R, R, expr, vis)
    # râu chòm nằm dưới cằm, không đè lên môi
    if beard:
        _poly(ctx, [(hx + 0.22 * R, hy + 0.62 * R), (hx + 0.44 * R, hy + 0.60 * R),
                    (hx + 0.36 * R, hy + 0.92 * R), (hx + 0.24 * R, hy + 0.94 * R)],
              (0.30, 0.22, 0.16), lw=max(0.8, lw * 0.4))


def _dao(ctx, hand, ang, kit):
    """đao: cán gỗ nắm ở tay, chuôi vàng, lưỡi cong dày."""
    gold = hex2rgb(kit["mau_vien"])
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    grip = (hand[0] - d[0] * 8, hand[1] - d[1] * 8)
    _seg(ctx, grip, hand, 3.5, WOOD)
    _seg(ctx, (hand[0] + n[0] * 6, hand[1] + n[1] * 6), (hand[0] - n[0] * 6, hand[1] - n[1] * 6), 2.5, gold)
    tip = (hand[0] + d[0] * 66, hand[1] + d[1] * 66)
    mid = (hand[0] + d[0] * 40 + n[0] * 4, hand[1] + d[1] * 40 + n[1] * 4)
    _poly(ctx, [(hand[0] + n[0] * 3.5, hand[1] + n[1] * 3.5), (mid[0] + n[0] * 7, mid[1] + n[1] * 7),
                tip, (mid[0] - n[0] * 2.5, mid[1] - n[1] * 2.5), (hand[0] - n[0] * 3.5, hand[1] - n[1] * 3.5)],
          STEEL, lw=1.5)
    _seg(ctx, (mid[0] + n[0] * 3, mid[1] + n[1] * 3), (tip[0] + n[0] * 0.5, tip[1] + n[1] * 0.5),
         1.2, (0.95, 0.95, 0.97), outline=False)


def _bob(anim, ph):
    s = math.sin(TAU * ph)
    if anim in ("walk", "run", "attack"):
        return (5 if anim != "walk" else 2) * abs(s)
    return 0.8 * s


def _horse(ctx, anim, ph, kit):
    run = anim in ("run", "attack")
    moving = anim in ("walk", "run", "attack")
    s = math.sin(TAU * ph)
    bob = _bob(anim, ph)
    amp = (30 if run else 16) if moving else 0.0
    dark = shade(HORSE, 0.7)

    def leg(x, off, col):
        a = amp * math.sin(TAU * (ph + off))
        top = (x, -78 - bob); k = _pt(top, a, 30); f = _pt(k, a * 0.6 - (6 if a > 0 else 0), 30)
        _seg(ctx, top, k, 9, col); _seg(ctx, k, f, 6.5, col)
        _poly(ctx, [(f[0] - 4, f[1] - 1), (f[0] + 7, f[1] - 1), (f[0] + 7, f[1] + 4), (f[0] - 4, f[1] + 4)],
              (0.12, 0.08, 0.06), lw=1)

    leg(-48, 0.5, dark)
    ctx.move_to(-70, -92 - bob)
    ctx.curve_to(-96, -80, -100, -50 + 6 * s, -92, -38 + 6 * s)
    ctx.set_line_width(7); _c(ctx, (0.12, 0.08, 0.05)); ctx.stroke()
    _ell(ctx, -5, -90 - bob, 68, 30, HORSE, lw=2)
    _ell(ctx, 18, -84 - bob, 40, 14, shade(HORSE, 0.8), outline=False)
    nod = 3 * s if run else 0
    # cổ nối liền thân, đầu là ellipse nghiêng nối với cổ
    neck = [(30, -106 - bob), (56, -130 - bob + nod), (74, -128 - bob + nod), (60, -84 - bob)]
    _poly(ctx, neck, HORSE, lw=2)
    _ell(ctx, 82, -126 - bob + nod, 22, 13, HORSE, lw=2, rot=math.radians(-20))
    _poly(ctx, [(94, -136 - bob + nod), (104, -132 - bob + nod), (96, -126 - bob + nod)], dark, lw=1)
    _ell(ctx, 74, -140 - bob + nod, 4, 6, dark, lw=1.2, rot=math.radians(10))
    _circle(ctx, 88, -128 - bob + nod, 2.2, (0.05, 0.03, 0.02), outline=False)
    leg(-40, 0.0, HORSE)
    leg(44, 0.5, HORSE)
    # yên và thảm đỏ
    _poly(ctx, [(-28, -110 - bob), (22, -110 - bob), (18, -96 - bob), (-24, -96 - bob)], hex2rgb(kit["mau_co"]))
    _seg(ctx, (-28, -97 - bob), (22, -97 - bob), 3, hex2rgb(kit["mau_vien"]), outline=False)


def _rider(ctx, kit, anim, ph, expr, vis):
    cloth = hex2rgb(kit["mau_ao"])
    trim = hex2rgb(kit["mau_vien"])
    skin = hex2rgb(kit["mau_da"])
    pants = shade(cloth, 0.55)
    bob = _bob(anim, ph)
    s = math.sin(TAU * ph)
    lean = 12 if anim == "attack" else (8 if anim == "run" else 4)
    ctx.save()
    ctx.translate(-4, -110 - bob)
    hip = (0, 0)
    sh = _pt(hip, 180 + lean, 34)
    hd = _pt(sh, 180 + lean, 11.5)
    _seg(ctx, hip, (10, 16), 9, shade(pants, 0.8)); _seg(ctx, (10, 16), (4, 34), 8, shade(pants, 0.8))
    _seg(ctx, (4, 34), (8, 40), 4, (0.15, 0.10, 0.07), outline=False)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    armor = hex2rgb(kit["mau_giap"])
    _poly(ctx, [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
                (sh[0] + 10 * n[0], sh[1] + 10 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])], cloth)
    _poly(ctx, [(hip[0] - 9 * n[0] + 3, hip[1] - 9 * n[1] + 3), (hip[0] + 9 * n[0], hip[1] + 9 * n[1]),
                (sh[0] + 8 * n[0], sh[1] + 8 * n[1]), (sh[0] - 8 * n[0] + 2, sh[1] - 8 * n[1])], armor, lw=1.5)
    _seg(ctx, (hip[0] + 2, hip[1] - 5), (sh[0] + 2, sh[1] + 3), 1.4, trim, outline=False)
    _head(ctx, hd[0], hd[1], 9.5, kit, expr, vis, beard=True)
    # tay: chém thì quét cung từ sau ra trước, đao theo đúng góc tay
    if anim == "attack":
        if ph < 0.5:
            a1 = 150 - 120 * (ph / 0.5); a2 = 40
        else:
            a1 = 30; a2 = 40
    elif anim in ("walk", "run"):
        a1 = 40 + 10 * s; a2 = 30
    elif anim == "idle":
        a1 = 60 + 3 * s; a2 = 20
    else:
        a1 = 70; a2 = 30
    e2 = _pt(sh, a1, 15); h2 = _pt(e2, a1 + a2, 14)
    _seg(ctx, sh, e2, 7, shade(cloth, 0.85)); _seg(ctx, e2, h2, 6, shade(cloth, 0.85))
    _circle(ctx, h2[0], h2[1], 3.2, skin, lw=1)
    if anim not in ("die", "dead"):
        _dao(ctx, h2, a1 + a2, kit)
    ctx.restore()


def _flag(ctx, kit, anim, ph, bob):
    """cờ đỏ cắm trên yên, nằm trong khung hình; biểu tượng vàng thay chữ."""
    flag = hex2rgb(kit["mau_co"])
    gold = hex2rgb(kit["mau_vien"])
    w = math.sin(TAU * ph) * 4
    px = -44
    base = -112 - bob
    top = -210 - bob
    _seg(ctx, (px, base), (px, top), 3, WOOD)
    _poly(ctx, [(px, top), (px - 48, top + 7 + w), (px - 48, top + 36 + w), (px, top + 34)], flag)
    _seg(ctx, (px - 6, top + 12 + w * 0.5), (px - 42, top + 12 + w * 0.5), 2, gold, outline=False)
    _seg(ctx, (px - 6, top + 28 + w * 0.5), (px - 42, top + 28 + w * 0.5), 2, gold, outline=False)


def _full(ctx, kit, anim, ph, expr, vis):
    _shadow(ctx, 125)
    ctx.save()
    if anim in ("die", "dead"):
        p = min(1.0, ph * 1.3) if anim == "die" else 1.0
        ctx.translate(-30, 0)
        ctx.rotate(math.radians(-95 * p))
        ctx.translate(30, 0)
    ph_h = 0.0 if anim == "dead" else ph
    _horse(ctx, anim, ph_h, kit)
    if anim != "dead":
        _flag(ctx, kit, anim, ph_h, _bob(anim, ph_h))
    _rider(ctx, kit, anim, ph_h, expr, vis)
    ctx.restore()


def _bust(ctx, kit, expr, vis):
    cloth = hex2rgb(kit["mau_ao"])
    armor = hex2rgb(kit["mau_giap"])
    trim = hex2rgb(kit["mau_vien"])
    skin = hex2rgb(kit["mau_da"])
    _shadow(ctx, 62, y=72)
    _poly(ctx, [(-10, -46), (10, -46), (12, -30), (-12, -30)], shade(skin, 0.85), lw=1.5)
    _poly(ctx, [(-12, -48), (12, -48), (12, -36), (-12, -36)], shade(skin, 0.6), outline=False)
    _ell(ctx, -44, -26, 16, 12, shade(cloth, 0.9), lw=2.2)
    _ell(ctx, 44, -26, 16, 12, shade(cloth, 0.7), lw=2.2)
    _poly(ctx, [(-52, -30), (-30, -42), (30, -42), (52, -30), (56, 70), (-56, 70)], cloth, lw=2.5)
    _poly(ctx, [(-52, -30), (-30, -42), (-18, -42), (-30, 70), (-56, 70)], mix(cloth, (1, 1, 1), 0.12), outline=False)
    _poly(ctx, [(26, -42), (52, -30), (56, 70), (22, 70)], shade(cloth, 0.7), outline=False)
    _poly(ctx, [(-40, -30), (40, -30), (38, 40), (0, 52), (-38, 40)], armor, lw=2)
    _seg(ctx, (-38, -26), (38, -26), 3, trim, outline=False)
    _seg(ctx, (-36, 12), (36, 12), 2, trim, outline=False)
    _seg(ctx, (-30, 26), (30, 26), 1.4, shade(armor, 1.6), outline=False)
    _head(ctx, 0, -74, 30, kit, expr, vis, beard=True)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    k = dict(BASE)
    k.update(kit or {})
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in VISEME:
        mouth = "X"
    ph = float(ph) % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, k, expr, mouth)
    else:
        _full(ctx, k, anim, ph, expr, mouth)
    ctx.restore()
