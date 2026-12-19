# -*- coding: utf-8 -*-
"""NV017 Thánh Thiên - nữ tướng khởi nghĩa, áo tím, mũ trụ nhỏ, cầm giáo, cưỡi ngựa trắng."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV017", "ten": "Thánh Thiên", "height": 1.0}
TAU = math.tau
ROBE = hex2rgb("#8E44AD")
HAIR = (0.08, 0.06, 0.05)
DM = (0.25, 0.07, 0.07)
LIP = (0.62, 0.28, 0.25)
WOOD = (0.45, 0.30, 0.15)
IRON = (0.80, 0.80, 0.83)
METAL = (0.60, 0.62, 0.66)
WHITE = (1.0, 0.98, 0.94)
TEETH = (1.0, 0.97, 0.90)
RED = (0.90, 0.22, 0.20)

_OPEN = {"neutral": 1.0, "angry": 0.65, "determined": 0.75, "sad": 0.85, "shout": 1.3, "smile": 0.2, "fear": 1.4}
_LID = {"angry": 0.9, "determined": 0.5, "sad": -0.9, "fear": -0.3}
_BROW = {"angry": 1.8, "determined": 1.0, "sad": -1.8, "shout": -0.6, "fear": -1.1}
_LIFT = {"fear": -1.3, "shout": -1.0, "sad": -0.3}
_CORNER = {"smile": 1.0, "fear": -0.4, "sad": -1.0, "angry": -0.6, "determined": -0.2}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=1.4):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _shadow(ctx, w):
    for k, a in ((1.0, 0.16), (0.72, 0.24)):
        ctx.save(); ctx.translate(6, 0); ctx.scale(w * k, 6 * k); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _c(ctx, (0, 0, 0), a); ctx.fill()


def _eyes(ctx, expr, front):
    eyes = [(-3.6, 1), (3.6, -1)] if front else [(3.2, 1)]
    ok = _OPEN.get(expr, 1.0)
    for ex, inn in eyes:
        ey = 0.4
        ox, ix = ex - 2.0 * inn, ex + 2.0 * inn
        if expr == "smile":
            ctx.new_path(); ctx.arc(ex, ey + 0.8, 1.7, math.pi * 1.1, math.pi * 1.9)
            ctx.set_line_width(0.9); _c(ctx, HAIR); ctx.stroke()
        else:
            _ell(ctx, ex, ey, 2.1, 1.7 * ok, WHITE, outline=False)
            _ell(ctx, ex + 0.2 * inn, ey + 0.2, 1.15, 1.3 * ok, HAIR, outline=False)
            _circle(ctx, ex + 0.6, ey - 0.5, 0.4, WHITE, outline=False)
            _seg(ctx, (ox, ey - 1.5 * ok), (ix, ey - 1.5 * ok + _LID.get(expr, 0) * 0.9 * inn), 1.0, HAIR, outline=False)
        by = -2.6 + _LIFT.get(expr, 0)
        _seg(ctx, (ox, by), (ix, by + _BROW.get(expr, 0) * inn), 1.3 if expr in ("determined", "angry") else 1.0, HAIR, outline=False)


def _mouth(ctx, code, expr, mx, my, s):
    k = 1.35 if expr == "shout" else 1.0
    if code == "A":
        _ell(ctx, mx, my, 2.2 * s, 2.9 * k * s, DM, lw=0.5)
        _seg(ctx, (mx - 1.4 * s, my - 1.8 * s), (mx + 1.4 * s, my - 1.8 * s), 0.9 * s, TEETH, outline=False)
        _ell(ctx, mx, my + 1.4 * s, 1.2 * s, 0.7 * s, LIP, outline=False)
    elif code == "E":
        _ell(ctx, mx, my, 3.0 * s, 1.6 * k * s, DM, lw=0.5)
        _seg(ctx, (mx - 2.4 * s, my - 0.8 * s), (mx + 2.4 * s, my - 0.8 * s), 0.8 * s, TEETH, outline=False)
    elif code == "I":
        _ell(ctx, mx, my, 3.4 * s, 0.9 * k * s, DM, lw=0.5)
        _seg(ctx, (mx - 2.6 * s, my - 0.3 * s), (mx + 2.6 * s, my - 0.3 * s), 0.6 * s, TEETH, outline=False)
    elif code == "O":
        _ell(ctx, mx, my, 1.8 * s, 2.3 * k * s, LIP, lw=0.7)
        _ell(ctx, mx, my, 1.1 * s, 1.6 * k * s, DM, outline=False)
    elif code == "U":
        _ell(ctx, mx, my, 1.3 * s, 1.3 * k * s, LIP, lw=0.7)
        _ell(ctx, mx, my, 0.6 * s, 0.7 * k * s, DM, outline=False)
    elif code == "F":
        _ell(ctx, mx, my + 0.9 * s, 2.4 * s, 0.9 * s, LIP, lw=0.5)
        _poly(ctx, [(mx - 2.2 * s, my - 0.6 * s), (mx + 2.2 * s, my - 0.6 * s), (mx + 2.0 * s, my + 0.4 * s), (mx - 2.0 * s, my + 0.4 * s)], TEETH, outline=False)
    else:
        _seg(ctx, (mx - 2.6 * s, my), (mx + 2.6 * s, my), 1.3 * s, DM, outline=False)
        _seg(ctx, (mx - 2.4 * s, my - 0.7 * s), (mx + 2.4 * s, my - 0.7 * s), 0.8 * s, LIP, outline=False)
    c = _CORNER.get(expr, 0.0)
    if c and code in ("X", "I", "E"):
        for sg in (-1, 1):
            _seg(ctx, (mx + sg * 2.7 * s, my), (mx + sg * 3.4 * s, my - c * 1.2 * s), 0.8 * s, DM, outline=False)


def _head(ctx, skin, expr, mouth, front):
    blush = mix(skin, (0.9, 0.35, 0.3), 0.4)
    if front:
        for sg in (-1, 1):
            _circle(ctx, sg * 8.2, -3, 3.6, HAIR, lw=0.8)             # tóc hai bên
            _ell(ctx, sg * 9.6, 1.5, 1.5, 2.3, shade(skin, 0.9), lw=0.9)  # tai
    else:
        _circle(ctx, -9.5, -4.5, 4.4, HAIR, lw=0.8)
        _poly(ctx, [(-7, -6), (-12, -2), (-14, 7), (-9, 3)], HAIR, lw=0.7)
    _ell(ctx, 0, 0.5, 9.4, 9.8, shade(skin, 0.80), lw=1.1)
    _ell(ctx, -1.0, -0.2, 8.4, 8.9, skin, lw=0.0)
    _ell(ctx, -3.5, -3.5, 3.2, 2.2, mix(skin, WHITE, 0.35), outline=False)
    if not front:
        _seg(ctx, (-8.2, -4.0), (-7.6, 1.5), 2.4, HAIR, outline=False)
    _eyes(ctx, expr, front)
    if front:
        for sg in (-1, 1):
            _ell(ctx, sg * 5.8, 3.8, 1.8, 1.2, blush, outline=False)
        _seg(ctx, (0.2, 0.8), (0.9, 3.6), 0.9, shade(skin, 0.6), outline=False)
        _seg(ctx, (-1.4, 3.9), (1.8, 3.9), 0.9, shade(skin, 0.6), outline=False)
        _mouth(ctx, mouth, expr, 0.0, 6.4, 1.15)
    else:
        _ell(ctx, 4.8, 3.6, 1.7, 1.1, blush, outline=False)
        _seg(ctx, (8.6, 0.2), (10.2, 3.2), 1.0, shade(skin, 0.65), outline=False)
        _mouth(ctx, mouth, expr, 6.0, 4.8, 1.0)
    ctx.arc(0, -4.5, 10.0, math.pi, TAU); ctx.close_path()
    _c(ctx, METAL); ctx.fill_preserve(); ctx.set_line_width(1.3); _c(ctx, OUTLINE); ctx.stroke()
    _ell(ctx, 5, -9, 4, 3, shade(METAL, 0.75), outline=False)
    _seg(ctx, (0, -14.0), (0, -5.0), 0.9, shade(METAL, 0.6), outline=False)
    _seg(ctx, (-7, -10), (-3, -13), 0.9, (0.92, 0.92, 0.96), outline=False)
    _poly(ctx, [(-10.8, -5.6), (10.8, -5.6), (9.8, -3.8), (-10.2, -3.8)], RED, lw=0.8)
    _seg(ctx, (0, -14.0), (-4.0, -20.5), 2.4, RED)


def _horse(ctx, kit, anim, ph):
    coat = (0.84, 0.82, 0.78)
    dark = shade(coat, 0.66)
    mane = (0.25, 0.22, 0.20)
    run = anim in ("run", "attack")
    s = math.sin(TAU * ph)
    bob = (5 if run else 2) * abs(s)
    amp = 30 if run else 14
    ty = -78 - bob

    def leg(x, off, col):
        a = amp * math.sin(TAU * (ph + off))
        k = _pt((x, ty), a, 30); f = _pt(k, -a * 0.3, 28)
        _seg(ctx, (x, ty), k, 10, col); _seg(ctx, k, f, 7, col)
        _ell(ctx, f[0] + 2, f[1] + 1.5, 4.5, 2.4, (0.12, 0.09, 0.07), outline=False)

    leg(-42, 0.0, dark); leg(36, 0.25, dark)
    ctx.move_to(-58, -104 - bob); ctx.curve_to(-86, -98, -92, -72 + 4 * s, -84, -50 + 4 * s)
    ctx.set_line_width(8); _c(ctx, mane); ctx.stroke()
    _poly(ctx, [(26, -112 - bob), (52, -152 - bob), (72, -144 - bob), (56, -96 - bob)], coat, lw=1.6)
    _seg(ctx, (52, -150 - bob), (30, -108 - bob), 6, mane, outline=False)
    _ell(ctx, -4, -96 - bob, 62, 25, coat, lw=1.8)
    _ell(ctx, -4, -80 - bob, 52, 8, shade(coat, 0.82), outline=False)   # bụng tối
    _ell(ctx, -20, -106 - bob, 30, 9, mix(coat, WHITE, 0.4), outline=False)
    _poly(ctx, [(56, -156 - bob), (98, -130 - bob), (96, -112 - bob), (60, -122 - bob)], coat, lw=1.5)
    _poly(ctx, [(58, -156 - bob), (62, -168 - bob), (70, -156 - bob)], coat, lw=1.0)
    _circle(ctx, 72, -140 - bob, 1.8, (0.05, 0.03, 0.02), outline=False)
    _circle(ctx, 94, -122 - bob, 1.3, dark, outline=False)
    _poly(ctx, [(-26, -122 - bob), (18, -122 - bob), (20, -100 - bob), (-28, -100 - bob)], hex2rgb(kit.get("mau_co", "#C62828")), lw=1.4)
    _seg(ctx, (-27, -101 - bob), (19, -101 - bob), 2.5, hex2rgb(kit.get("mau_vien", "#E53935")), outline=False)
    leg(-28, 0.5, coat); leg(44, 0.75, coat)


def _spear(ctx, hand, d, kit, ln=100):
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    back = (hand[0] - d[0] * 30, hand[1] - d[1] * 30)
    tip = (hand[0] + d[0] * ln, hand[1] + d[1] * ln)
    _seg(ctx, back, tip, 3, WOOD)
    n = (-d[1], d[0])
    b = (tip[0] - d[0] * 14, tip[1] - d[1] * 14)
    _poly(ctx, [(tip[0] + d[0] * 12, tip[1] + d[1] * 12), (b[0] + n[0] * 4, b[1] + n[1] * 4), (b[0] - n[0] * 4, b[1] - n[1] * 4)], IRON, lw=1.2)
    _seg(ctx, b, (b[0] - d[0] * 10, b[1] - d[1] * 10), 2.6, trim)


def _figure(ctx, kit, p, hip, mounted, anim, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    armor = hex2rgb(kit.get("mau_giap", "#6D4C41"))
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    pants = shade(ROBE, 0.55)
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 13)

    def leg(lg, col):
        if mounted:
            k = (hip[0] + 14, hip[1] + 14); f = (hip[0] + 24, hip[1] + 34)
        else:
            k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col); _seg(ctx, k, f, 7.5, col)
        _ell(ctx, f[0] + 3, f[1] + 1, 4.5, 2.2, (0.15, 0.10, 0.07), outline=False)

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 7, col); _seg(ctx, e, h, 6, col)
        _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
        return h, a[0] + a[1]

    hB, aB = arm(p["armB"], shade(ROBE, 0.78))
    if anim in ("die", "dead"):
        d, ln = (0.0, 1.0), 0   # giáo nằm lại: vẽ ngang theo thân
        d = (-1.0, 0.0); ln = 70
    elif anim == "attack":
        r = math.radians(aB + 4); d = (math.sin(r), math.cos(r)); ln = 100
    else:
        d = (0.2, -0.98); ln = 78
    _spear(ctx, hB, d, kit, ln)
    leg(p["legB"], shade(pants, 0.85))
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    T = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
         (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, T, ROBE)
    _poly(ctx, [T[3], T[0], (T[0][0] + 4, T[0][1]), (T[3][0] + 4, T[3][1])], mix(ROBE, WHITE, 0.2), outline=False)
    _poly(ctx, [T[1], T[2], (T[2][0] - 4, T[2][1]), (T[1][0] - 4, T[1][1])], shade(ROBE, 0.7), outline=False)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    V = [(mid[0] - 9 * n[0] - 4 * n[1], mid[1] - 9 * n[1] + 4 * n[0]), (mid[0] + 9 * n[0] - 4 * n[1], mid[1] + 9 * n[1] + 4 * n[0]),
         (sh[0] + 8 * n[0] + 2 * n[1], sh[1] + 8 * n[1]), (sh[0] - 8 * n[0], sh[1] - 8 * n[1])]
    _poly(ctx, V, armor, lw=1.4)
    _seg(ctx, V[3], V[2], 1.2, trim, outline=False)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16), (hip[0] - 15, hip[1] + 16)], shade(ROBE, 0.92), lw=1.4)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 2.6, trim, outline=False)
    leg(p["legF"], pants)
    ctx.save(); ctx.translate(head[0], head[1]); ctx.scale(1.12, 1.12)
    _head(ctx, skin, expr, mouth, False)
    ctx.restore()
    arm(p["armF"], ROBE)


def _full(ctx, kit, anim, ph, expr, mouth):
    dead = anim in ("die", "dead")
    p = pose(anim, ph, "thrust")
    mounted = not dead
    s = math.sin(TAU * ph)
    hb = ((5 if anim in ("run", "attack") else 2) * abs(s)) if mounted else 0.0
    _shadow(ctx, 62 if mounted else 36)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    if mounted:
        _horse(ctx, kit, anim, ph)
        hip = (-4, -122 - hb)
    else:
        hip = (0, -50 - p["bob"])
    _figure(ctx, kit, p, hip, mounted, anim, expr, mouth)
    ctx.restore()


def _bust(ctx, kit, expr, mouth, ph):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    armor = hex2rgb(kit.get("mau_giap", "#6D4C41"))
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    _seg(ctx, (-30, 30), (-84, -152), 4, WOOD)
    _poly(ctx, [(-84, -166), (-91, -143), (-77, -143)], IRON, lw=1.2)
    _seg(ctx, (-82, -143), (-76, -134), 3, trim)
    _poly(ctx, [(-44, -26), (44, -26), (54, 46), (-54, 46)], ROBE, lw=2.0)
    _poly(ctx, [(-44, -26), (-16, -26), (-20, 46), (-54, 46)], mix(ROBE, WHITE, 0.16), outline=False)
    _poly(ctx, [(20, -26), (44, -26), (54, 46), (26, 46)], shade(ROBE, 0.72), outline=False)
    _poly(ctx, [(-54, -20), (-40, -22), (-38, 30), (-50, 34)], ROBE, lw=1.6)
    _circle(ctx, -46, 36, 4.2, skin, lw=1.2)
    _poly(ctx, [(-10, -40), (10, -40), (11, -20), (-11, -20)], shade(skin, 0.85), lw=1.2)
    _poly(ctx, [(-26, -20), (26, -20), (22, 30), (-22, 30)], armor, lw=1.6)
    _seg(ctx, (-26, -20), (-22, 30), 1.8, trim, outline=False)
    _seg(ctx, (26, -20), (22, 30), 1.8, trim, outline=False)
    _poly(ctx, [(-14, -26), (14, -26), (0, -6)], trim, lw=1.0)
    ctx.save(); ctx.translate(0, -60); ctx.scale(3.2, 3.2)
    _head(ctx, skin, expr, mouth, True)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view full|bust; anim idle|walk|run|attack|die|dead; mouth X|A|E|I|O|U|F."""
    ph = ph % 1.0
    if view == "bust":
        _bust(ctx, kit, expr, mouth, ph)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
