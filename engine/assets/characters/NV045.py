# -*- coding: utf-8 -*-
"""NV045 – Khúc Hạo, Tiết độ sứ, nhà cải cách (năm 905–930).
Vẽ kiểu cắt giấy (cutout) bằng cairo. Chỉ dùng math, cairo và engine.rig."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV045", "ten": "Khúc Hạo", "height": 1.0,
        "phe": "Việt", "vai_tro": "Tiết độ sứ, nhà cải cách",
        "vu_khi": "Bút", "cuoi": "Ngựa", "mau": "#76448A"}

TAU = math.tau
INK = (0.10, 0.07, 0.05)
WOOD = (0.45, 0.30, 0.15)
PAPER = (0.95, 0.92, 0.82)
LIP_RED = (0.60, 0.25, 0.22)
MOUTH_IN = (0.30, 0.09, 0.09)
CAP_BLACK = (0.05, 0.05, 0.05)
BEARD = (0.16, 0.13, 0.12)


def _rgba(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _ell(ctx, x, y, rx, ry, col, outline=False, lw=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.05), max(ry, 0.05))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _rgba(ctx, col)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _rgba(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _curve(ctx, pts, w, col):
    ctx.move_to(*pts[0])
    ctx.curve_to(*pts[1], *pts[2], *pts[3])
    ctx.set_line_cap(1)
    ctx.set_line_width(w)
    _rgba(ctx, col)
    ctx.stroke()


# ---------------------------------------------------------------- khuôn mặt
def _brows_eyes(ctx, x, y, expr):
    inn, lift, r_eye = 0.0, 0.0, 1.5
    if expr == "angry":
        inn = 2.0
    elif expr == "determined":
        inn = 0.9
    elif expr == "sad":
        inn = -1.8
    elif expr == "fear":
        lift, r_eye, inn = -1.8, 1.9, -0.6
    elif expr == "shout":
        inn = 2.2
    elif expr == "smile":
        inn = -0.3
    by = y - 4.2 + lift
    _seg(ctx, (x + 0.2, by - 0.4 * inn), (x + 3.6, by + inn), 1.6, INK, outline=False)
    _seg(ctx, (x + 4.6, by + inn), (x + 8.0, by - 0.4 * inn), 1.6, INK, outline=False)
    if expr == "smile":
        _curve(ctx, [(x + 0.8, y - 0.6), (x + 1.6, y - 2.8), (x + 2.8, y - 2.8), (x + 3.4, y - 0.6)], 1.1, INK)
        _curve(ctx, [(x + 4.8, y - 0.6), (x + 5.6, y - 2.8), (x + 6.8, y - 2.8), (x + 7.4, y - 0.6)], 1.1, INK)
    else:
        sq = 0.75 if expr in ("angry", "determined") else 1.0
        for ex in (x + 2.2, x + 6.2):
            _ell(ctx, ex, y - 1.2, r_eye * 1.15, r_eye * 1.1 * sq, (0.97, 0.95, 0.9), outline=True, lw=0.5)
            _ell(ctx, ex + 0.5, y - 1.2, r_eye * 0.6, r_eye * 0.7 * sq, INK)


def _mouth(ctx, mx, my, mouth, expr, skin):
    c = {"smile": 1.0, "angry": -0.9, "sad": -1.0, "fear": -0.4,
         "shout": -0.2, "determined": -0.3}.get(expr, 0.0)
    big = 1.3 if expr in ("shout", "fear") else 1.0
    m = (mouth or "X").upper()
    teeth = lambda w, yy: _poly(ctx, [(mx - w, yy), (mx + w, yy), (mx + w, yy + 0.9), (mx - w, yy + 0.9)],
                                PAPER, outline=False)
    if m == "X":
        _curve(ctx, [(mx - 2.6, my - 1.4 * c), (mx - 1.0, my + 0.8), (mx + 1.0, my + 0.8),
                     (mx + 2.6, my - 1.4 * c)], 1.3, INK)
    elif m == "A":
        _ell(ctx, mx, my + 0.4, 2.5 * big, 2.7 * big, MOUTH_IN, outline=True, lw=0.7)
        _ell(ctx, mx, my + 1.8 * big, 1.5 * big, 0.8 * big, (0.85, 0.42, 0.40))
    elif m == "E":
        _ell(ctx, mx, my, 3.0, 1.5 * big, MOUTH_IN, outline=True, lw=0.7)
        teeth(2.3, my - 1.2)
    elif m == "I":
        _ell(ctx, mx, my, 3.2, 0.95 * big, MOUTH_IN, outline=True, lw=0.7)
        teeth(2.6, my - 0.8)
    elif m == "O":
        _ell(ctx, mx, my + 0.3, 1.6, 2.2 * big, MOUTH_IN, outline=True, lw=0.8)
    elif m == "U":
        _ell(ctx, mx + 0.5, my, 1.2, 1.2, MOUTH_IN, outline=True, lw=0.8)
    elif m == "F":
        _ell(ctx, mx, my + 0.6, 2.4, 1.1, LIP_RED, outline=True, lw=0.6)
        teeth(2.0, my - 0.6)


def _face(ctx, x, y, expr, mouth, skin):
    _brows_eyes(ctx, x, y, expr)
    dk = shade(skin, 0.68)
    _seg(ctx, (x + 4.4, y - 0.6), (x + 5.8, y + 2.6), 1.0, dk, outline=False)
    _seg(ctx, (x + 5.6, y + 2.9), (x + 3.8, y + 3.0), 1.0, dk, outline=False)
    _ell(ctx, x + 1.2, y + 3.0, 1.8, 1.1, mix(skin, (0.9, 0.3, 0.25), 0.3))   # má hồng
    _seg(ctx, (x + 2.6, y + 3.9), (x + 7.0, y + 3.9), 1.5, BEARD, outline=False)  # ria mép
    _poly(ctx, [(x + 3.0, y + 8.0), (x + 7.0, y + 8.0), (x + 5.8, y + 13.5), (x + 4.0, y + 13.5)],
          BEARD, outline=False)                                                    # râu dê dưới cằm
    _mouth(ctx, x + 4.8, y + 6.0, mouth, expr, skin)


def _hat(ctx, x, y, kit):
    """Nón đồng hình nón: sáng bên trái, tối bên phải."""
    metal = mix(hex2rgb(kit["mau_giap"]), (0.8, 0.6, 0.2), 0.5)
    trim = hex2rgb(kit["mau_vien"])
    _poly(ctx, [(x - 14, y - 4), (x + 14, y - 4), (x, y - 21)], metal, lw=1.8)
    _poly(ctx, [(x - 12, y - 4.5), (x - 1, y - 4.5), (x - 0.5, y - 19)], mix(metal, (1, 1, 1), 0.3), outline=False)
    _poly(ctx, [(x + 3, y - 4.5), (x + 13, y - 4.5), (x + 1, y - 20)], shade(metal, 0.7), outline=False)
    _poly(ctx, [(x - 15, y - 5), (x + 15, y - 5), (x + 15, y - 2.6), (x - 15, y - 2.6)], trim, lw=1.2)
    _circle(ctx, x, y - 22, 1.8, trim, lw=1.0)


def _head(ctx, hx, hy, kit, expr, mouth, skin):
    hair = (0.08, 0.06, 0.05)
    _circle(ctx, hx - 6, hy - 6, 4.2, hair, outline=False)
    _circle(ctx, hx - 7.8, hy + 1.5, 2.3, shade(skin, 0.92), lw=1.0)        # tai
    _circle(ctx, hx, hy, 9.5, skin)
    ctx.save()
    ctx.arc(hx, hy, 9.3, 0, TAU)
    ctx.clip()
    _circle(ctx, hx + 6.5, hy + 6.5, 9.5, shade(skin, 0.84), outline=False)  # khối tối dưới phải
    ctx.restore()
    ctx.arc(hx, hy, 9.5, 0, TAU)
    ctx.set_line_width(1.8)
    _rgba(ctx, OUTLINE)
    ctx.stroke()
    _face(ctx, hx, hy, expr, mouth, skin)
    _hat(ctx, hx, hy, kit)


# ---------------------------------------------------------------- vật phẩm
def _brush(ctx, hand, ang):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    tip = (hand[0] + d[0] * 34, hand[1] + d[1] * 34)
    _seg(ctx, (hand[0] - d[0] * 4, hand[1] - d[1] * 4), tip, 2.2, WOOD)
    _circle(ctx, tip[0] + d[0] * 2, tip[1] + d[1] * 2, 2.8, CAP_BLACK, outline=False)
    mid = (hand[0] + d[0] * 6, hand[1] + d[1] * 6)
    _seg(ctx, mid, (mid[0] - d[1] * 2.5, mid[1] + d[0] * 2.5), 2.2, PAPER, outline=False)


def _notebook(ctx, cx, cy, purple, kit):
    trim = hex2rgb(kit["mau_vien"])
    _poly(ctx, [(cx - 8, cy - 6), (cx + 8, cy - 6), (cx + 8, cy + 6), (cx - 8, cy + 6)], purple, lw=1.4)
    _poly(ctx, [(cx - 6.5, cy - 4.5), (cx + 6.5, cy - 4.5), (cx + 6.5, cy + 4.5), (cx - 6.5, cy + 4.5)], PAPER, outline=False)
    for i in range(3):
        yy = cy - 2.5 + i * 2.5
        _seg(ctx, (cx - 4.5, yy), (cx + 4.5, yy), 0.5, (0.45, 0.40, 0.30), outline=False)
    _seg(ctx, (cx - 8, cy - 6), (cx - 8, cy + 6), 1.5, trim, outline=False)


def _arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    _seg(ctx, sh, e, 8, col)
    _seg(ctx, e, h, 7, col)
    _circle(ctx, h[0], h[1], 3.2, skin, lw=1.0)
    return h


def _leg(ctx, hip, lg, col, shoe):
    k = _pt(hip, lg[0], 25)
    f = _pt(k, lg[0] - lg[1], 24)
    _seg(ctx, hip, k, 9, col)
    _seg(ctx, k, f, 8, col)
    _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)], shoe, lw=1)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit["mau_ao"])
    armor = hex2rgb(kit["mau_giap"])
    trim = hex2rgb(kit["mau_vien"])
    skin = hex2rgb(kit["mau_da"])
    purple = hex2rgb(META["mau"])
    pants = shade(cloth, 0.6)
    shoe = (0.12, 0.09, 0.07)
    s = math.sin(TAU * ph)
    p = pose(anim if anim in ("walk", "run", "die", "dead", "attack") else "idle", ph, "wave")
    # bóng đổ dưới đất (sáng từ trên trái → bóng lệch phải)
    ctx.save()
    ctx.translate(8 if not p["rot"] else 30, 0)
    ctx.scale(1.0, 0.13)
    ctx.arc(0, 0, 44 if not p["rot"] else 70, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.28)
    ctx.fill()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    if anim == "attack":
        k = 0.5 - 0.5 * math.cos(TAU * min(ph, 0.6) / 0.6)
        armB = (70 + 15 * k, 10 - 10 * k)
        armF = (30, 70)
    elif anim in ("walk", "run"):
        armB = (30 + 30 * s, 40)
        armF = (25, 70)
    elif anim in ("die", "dead"):
        armB, armF = p["armB"], (30, 70)
    else:
        armB = (26 + 6 * s, 30)
        armF = (25, 70)
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    hB = _arm(ctx, sh, armB, shade(cloth, 0.78), skin)
    if anim == "attack":
        _brush(ctx, hB, armB[0])
    _leg(ctx, hip, p["legB"], shade(pants, 0.8), shoe)

    torso = [(hip[0] - 12 * n[0], hip[1] - 12 * n[1]), (hip[0] + 12 * n[0], hip[1] + 12 * n[1]),
             (sh[0] + 10 * n[0], sh[1] + 10 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])]
    skirt = [(hip[0] - 13, hip[1] - 2), (hip[0] + 13, hip[1] - 2), (hip[0] + 21, hip[1] + 44), (hip[0] - 21, hip[1] + 44)]
    _poly(ctx, skirt, shade(cloth, 0.92), lw=2)
    _poly(ctx, [(hip[0] + 4, hip[1] + 4), (hip[0] + 13, hip[1] - 2), (hip[0] + 21, hip[1] + 44), (hip[0] + 8, hip[1] + 44)],
          shade(cloth, 0.7), outline=False)
    _poly(ctx, torso, cloth, lw=2.2)
    _poly(ctx, [(sh[0] - 9 * n[0], sh[1] - 9 * n[1]), (sh[0] - 3 * n[0], sh[1] - 3 * n[1]),
                (hip[0] - 4 * n[0], hip[1] - 4 * n[1]), (hip[0] - 9 * n[0], hip[1] - 9 * n[1])],
          mix(cloth, (1, 1, 1), 0.16), outline=False)
    _poly(ctx, [(sh[0] + 4 * n[0], sh[1] + 4 * n[1]), (sh[0] + 10 * n[0], sh[1] + 10 * n[1]),
                (hip[0] + 12 * n[0], hip[1] + 12 * n[1]), (hip[0] + 4 * n[0], hip[1] + 4 * n[1])],
          shade(cloth, 0.72), outline=False)
    collar = [(sh[0] + 6 * n[0], sh[1] + 6 * n[1]), (sh[0] - 4 * n[0], sh[1] - 4 * n[1]),
              (hip[0] + 2 * n[0] - 2 * n[1], hip[1] + 2 * n[1] + 2 * n[0] - 2 * n[1])]
    _poly(ctx, collar, mix(cloth, (1, 1, 1), 0.35), outline=False)
    _seg(ctx, (sh[0] + 6 * n[0], sh[1] + 6 * n[1]), (hip[0] + n[0], hip[1] + n[1]), 1.3, trim, outline=False)
    _poly(ctx, [(hip[0] - 13, hip[1] - 1), (hip[0] + 13, hip[1] - 1), (hip[0] + 13, hip[1] + 3), (hip[0] - 13, hip[1] + 3)],
          armor, lw=1.2)
    _seg(ctx, (hip[0] - 12, hip[1] + 1), (hip[0] + 12, hip[1] + 1), 3, purple, outline=False)
    _seg(ctx, (hip[0] + 8, hip[1] + 4), (hip[0] + 14, hip[1] + 22), 2.2, purple)
    _seg(ctx, (hip[0] - 1, hip[1] + 3), (hip[0] + 2, hip[1] + 14), 1.8, shade(purple, 0.8), outline=False)
    _leg(ctx, hip, p["legF"], pants, shoe)

    hF = _arm(ctx, sh, armF, cloth, skin)
    _notebook(ctx, hF[0] + 3, hF[1] - 1, purple, kit)
    _circle(ctx, hF[0], hF[1], 3.2, skin, lw=1.0)
    _head(ctx, head[0], head[1], kit, expr, mouth, skin)


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, ph, expr, mouth):
    cloth = hex2rgb(kit["mau_ao"])
    armor = hex2rgb(kit["mau_giap"])
    trim = hex2rgb(kit["mau_vien"])
    skin = hex2rgb(kit["mau_da"])
    purple = hex2rgb(META["mau"])
    breath = 0.6 * math.sin(TAU * ph)
    shake = 0.8 * math.sin(TAU * ph * 3) if expr == "shout" else 0.0
    ctx.scale(2.0, 2.0)
    hB = _arm(ctx, (15, -12 + breath), (-40, 0), shade(cloth, 0.78), skin)
    _brush(ctx, hB, 40)
    torso = [(-17, -14 + breath), (17, -14 + breath), (21, 36), (-21, 36)]
    _poly(ctx, torso, cloth, lw=1.8)
    _poly(ctx, [(9, -14 + breath), (17, -14 + breath), (21, 36), (12, 36)], shade(cloth, 0.72), outline=False)
    _poly(ctx, [(-17, -14 + breath), (-12, -14 + breath), (-14, 36), (-21, 36)], mix(cloth, (1, 1, 1), 0.14), outline=False)
    _poly(ctx, [(-6, -14 + breath), (6, -14 + breath), (0, 6)], mix(cloth, (1, 1, 1), 0.35), outline=False)
    _seg(ctx, (-6, -14 + breath), (0, 6), 1.2, trim, outline=False)
    _seg(ctx, (6, -14 + breath), (0, 6), 1.2, trim, outline=False)
    _poly(ctx, [(-21, 19), (21, 19), (21, 23), (-21, 23)], armor, lw=1.2)
    _seg(ctx, (-20, 21), (20, 21), 2.6, purple, outline=False)
    hF = _arm(ctx, (-15, -12 + breath), (45, 30), cloth, skin)
    _notebook(ctx, hF[0] - 3, hF[1], purple, kit)
    _circle(ctx, hF[0] + 1, hF[1] + 1, 2.8, skin, lw=0.8)
    # cổ + đầu (thu nhỏ cho cân đối với thân)
    _poly(ctx, [(-4, -20 + breath), (4, -20 + breath), (5, -12 + breath), (-5, -12 + breath)], shade(skin, 0.85), lw=1.2)
    ctx.save()
    ctx.translate(shake, -28 + breath * 0.5)
    ctx.scale(0.85, 0.85)
    _head(ctx, 0, 0, kit, expr, mouth, skin)
    ctx.restore()


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở chạm đất. view="bust": cận cảnh nửa người.
    anim: idle | walk | run | attack | die | dead. expr: neutral | angry | determined |
    sad | shout | smile | fear. mouth: X | A | E | I | O | U | F."""
    ctx.save()
    try:
        if view == "bust":
            _bust(ctx, kit, ph % 1.0, expr, mouth)
        else:
            _full(ctx, kit, anim, ph % 1.0, expr, mouth)
    finally:
        ctx.restore()
