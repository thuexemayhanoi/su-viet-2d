# -*- coding: utf-8 -*-
"""NV046 – Khúc Thừa Mỹ (905–930), Tiết độ sứ trẻ, kiêu ngạo.
Áo choàng tím #884EA0 khoác ngoài áo lam (kit K10), nón đồng, kiếm, khiên mây, cưỡi ngựa.
Nguồn sáng: trên-trái. view="full": gốc = điểm chạm đất. view="bust": gốc = giữa ngực."""
import math
from engine.rig import (pose, _seg, _poly, _circle, _pt, _weapon,
                        _shield, hex2rgb, shade, mix, OUTLINE)

_ARMED = [True]     # draw(..., armed=False): cảnh trong nhà / đời thường → cất vũ khí


def _weapon_if(*args, **kw):
    if _ARMED[0]:
        return _weapon(*args, **kw)

META = {"id": "NV046", "ten": "Khúc Thừa Mỹ", "height": 1.0}

TAU = math.tau
PURPLE = hex2rgb("#884EA0")
HORSE = (0.36, 0.25, 0.16)
HOOF = (0.12, 0.09, 0.07)
DARK = (0.12, 0.08, 0.06)
LIP = (0.56, 0.28, 0.25)
MOUTH_IN = (0.22, 0.07, 0.06)
TONGUE = (0.70, 0.30, 0.30)
TEETH = (0.95, 0.93, 0.88)
BROW = (0.14, 0.09, 0.06)
HAIR = (0.08, 0.06, 0.05)
WHITE = (0.96, 0.94, 0.90)
BRONZE = mix(hex2rgb("#B8862B"), (0.8, 0.6, 0.2), 0.4)
LIGHT = (1.0, 0.95, 0.80)

EXPR = {
    "neutral":    dict(bi=0.0, bo=0.0, o=0.8, lid=(0.0, 0.0), wr=0.0, cheek=0.0, smile=False, mc=0.1),
    "angry":      dict(bi=3.0, bo=-1.4, o=0.45, lid=(-0.4, 1.4), wr=0.8, cheek=0.6, smile=False, mc=1.2),
    "determined": dict(bi=1.2, bo=0.1, o=0.6, lid=(0.0, 0.8), wr=0.4, cheek=0.3, smile=False, mc=0.3),
    "sad":        dict(bi=-2.0, bo=1.2, o=0.75, lid=(1.2, -0.5), wr=0.6, cheek=0.0, smile=False, mc=1.8),
    "shout":      dict(bi=-1.8, bo=-2.0, o=1.0, lid=(-0.5, -0.5), wr=1.0, cheek=0.5, smile=False, mc=0.3),
    "smile":      dict(bi=-0.5, bo=-0.5, o=0.0, lid=(0.0, 0.0), wr=0.0, cheek=0.9, smile=True, mc=-1.6),
    "fear":       dict(bi=-2.0, bo=-2.2, o=1.0, lid=(-1.4, -1.4), wr=0.7, cheek=0.0, smile=False, mc=0.6),
}
# nguyên âm: (bán trục ngang, dọc, độ chu môi 0..1) – đã phóng đại để đọc được ở cỡ nhỏ
VIS = {"A": (3.0, 3.2, 0.0), "E": (3.6, 1.4, 0.0), "I": (3.7, 0.8, 0.0),
       "O": (1.7, 2.8, 0.8), "U": (1.1, 1.2, 1.0)}


def _curve(ctx, pts, w, rgb):
    ctx.set_line_cap(1)
    ctx.set_line_join(1)
    ctx.set_line_width(w)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], 1.0)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.stroke()


def _ell(ctx, x, y, rx, ry, rgb, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.fill()


def _ground(ctx):
    """Bóng đổ: nguồn sáng trên-trái nên bóng dài và lệch sang phải."""
    _ell(ctx, 14, 0, 112, 10, (0, 0, 0), 0.12)
    _ell(ctx, -4, 0, 88, 6, (0, 0, 0), 0.30)


# ---------------------------------------------------------------- đầu / mặt
def _head(ctx, kit, expr, mouth, skin):
    """Gốc = tâm đầu, bán kính 10, mặt hướng phải. Sáng trên-trái, tối dưới-phải."""
    ex = EXPR.get(expr, EXPR["neutral"])
    _circle(ctx, -2.6, 1.0, 2.5, shade(skin, 0.9), lw=1.0)          # tai
    _circle(ctx, 0, 0, 10, shade(skin, 0.8), lw=1.4)
    _circle(ctx, -0.5, -0.5, 9.4, skin, outline=False)               # mảng sáng, chừa viền bóng mỏng
    _ell(ctx, -3.8, -3.6, 2.8, 1.2, mix(skin, LIGHT, 0.5))
    _ell(ctx, 4.8, 4.2, 2.2, 1.2, shade(skin, 0.88))
    _ell(ctx, 1.5, 8.4, 3.2, 0.8, shade(skin, 0.85))
    # mũi: nhỏ, cùng màu da, viền mảnh
    _poly(ctx, [(8.6, -0.6), (10.8, 2.6), (8.2, 3.0)], mix(skin, LIGHT, 0.12), lw=0.9)

    if ex["wr"] > 0.2:
        _curve(ctx, [(-2.0, -5.6), (1.0, -5.9 + 0.3 * ex["wr"]), (3.4, -5.5)], 0.7, shade(skin, 0.6))

    ey = 0.6
    lb_base = ey - 1.7 + (1 - ex["o"]) * 2.4
    for x in (0.4, 4.8):
        _curve(ctx, [(x - 2.5, -3.2 + ex["bo"]), (x + 2.5, -3.2 + ex["bi"])], 1.9, BROW)
        if ex["smile"]:
            _curve(ctx, [(x - 2.1, ey + 0.8), (x, ey - 1.5), (x + 2.1, ey + 0.8)], 1.4, DARK)
            continue
        o = ex["o"]
        _ell(ctx, x, ey, 2.4, 1.0 + 1.0 * o, WHITE)
        pr = 0.8 if expr == "fear" else 1.25
        _circle(ctx, x + 0.6, ey + 0.1, pr, DARK, outline=False)
        _circle(ctx, x + 0.2, ey - 0.4, 0.4, WHITE, outline=False)
        lbL = lb_base + ex["lid"][0]
        lbR = lb_base + ex["lid"][1]
        _poly(ctx, [(x - 2.7, ey - 3.2), (x + 2.7, ey - 3.2), (x + 2.7, lbR), (x - 2.7, lbL)], skin, outline=False)
        _curve(ctx, [(x - 2.6, lbL), (x + 2.6, lbR)], 1.1, DARK)

    if ex["cheek"] > 0:
        _curve(ctx, [(7.2, 2.6), (8.2, 4.4 + 0.4 * ex["cheek"]), (7.0, 5.6)], 0.8, shade(skin, 0.6))

    # khẩu hình tiếng Việt
    mx, my = 5.0, 6.2
    c = ex["mc"]
    if mouth == "X":          # m, b, p: môi khép
        _curve(ctx, [(1.8, my + c), (mx, my + 0.3), (8.2, my + c * 0.8)], 1.7, (0.35, 0.14, 0.12))
    elif mouth == "F":        # ph, v: răng trên chạm môi dưới
        _poly(ctx, [(mx - 2.8, my - 1.1), (mx + 2.8, my - 1.1), (mx + 2.8, my + 0.6), (mx - 2.8, my + 0.6)],
              TEETH, outline=False)
        _ell(ctx, mx, my + 1.5 + c * 0.3, 3.0, 1.0, LIP)
    else:
        rx, ry, pout = VIS.get(mouth, VIS["A"])
        if expr == "shout":
            ry += 1.0
        elif expr == "fear":
            ry += 0.4
        cy = my + c * 0.3 + ry * 0.3
        px = mx + (1.0 if pout > 0 else 0.0)
        _ell(ctx, px, cy, rx + 0.7, ry + 0.7, LIP)
        _ell(ctx, px, cy, rx, ry, MOUTH_IN)
        if mouth in ("A", "O") and ry > 1.8:
            _ell(ctx, px, cy + ry * 0.55, rx * 0.6, ry * 0.4, TONGUE)
        if mouth in ("A", "E", "I") and expr != "shout":
            _poly(ctx, [(px - rx + 0.3, cy - ry), (px + rx - 0.3, cy - ry),
                        (px + rx - 0.3, cy - ry + 1.0 + ry * 0.2), (px - rx + 0.3, cy - ry + 1.0 + ry * 0.2)],
                  TEETH, outline=False)

    _curve(ctx, [(2.8, 3.9), (5.4, 4.1), (8.0, 3.7)], 1.0, HAIR)    # ria mép
    _poly(ctx, [(3.0, 9.4), (7.0, 8.6), (5.0, 12.0)], HAIR, outline=False)  # râu cằm

    # nón đồng: đáy y=-5.2, đỉnh -22
    _poly(ctx, [(-11, -5.2), (11, -5.2), (0, -22)], BRONZE, lw=1.6)
    _poly(ctx, [(0, -5.2), (11, -5.2), (0, -22)], shade(BRONZE, 0.75), outline=False)
    _poly(ctx, [(-3.5, -5.2), (3.5, -5.2), (0, -18)], mix(BRONZE, LIGHT, 0.35), outline=False)
    _seg(ctx, (-12, -5.4), (12, -5.4), 2.2, PURPLE, outline=False)
    _seg(ctx, (-4, -15), (-7, -9), 1.6, PURPLE, outline=False)
    _seg(ctx, (-9.5, -6.8), (-1, -19.5), 0.9, mix(BRONZE, LIGHT, 0.7), outline=False)


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, ph, expr, mouth):
    b = 1.0 * math.sin(TAU * ph)
    cloth = hex2rgb(kit.get("mau_ao", "#1565C0"))
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    _poly(ctx, [(-40, 2), (-36, -34 + b), (36, -34 + b), (40, 2)], shade(PURPLE, 0.8), lw=2.2)
    _seg(ctx, (-30, -30 + b), (-34, 0), 2.4, mix(PURPLE, LIGHT, 0.45), outline=False)
    _poly(ctx, [(-30, 4), (-28, -22 + b), (-12, -30 + b), (12, -30 + b), (28, -22 + b), (30, 4)], cloth, lw=2.2)
    _poly(ctx, [(4, -29 + b), (28, -22 + b), (30, 4), (4, 4)], shade(cloth, 0.62), outline=False)
    _seg(ctx, (-26, -18 + b), (-14, -27 + b), 2.4, mix(cloth, LIGHT, 0.5), outline=False)
    _poly(ctx, [(-7, -34 + b), (7, -34 + b), (7, -20), (-7, -20)], shade(skin, 0.8))
    _poly(ctx, [(-12, -30 + b), (12, -30 + b), (0, -14)], (0.92, 0.90, 0.85), lw=1.5)
    _seg(ctx, (-28, -2), (28, -2), 5, trim)
    _ell(ctx, 5, -34 + b, 10, 2.6, shade(skin, 0.55))
    ctx.save()
    ctx.translate(0, -54 + b * 0.3)
    ctx.scale(2.6, 2.6)
    _head(ctx, kit, expr, mouth, skin)
    ctx.restore()


# ---------------------------------------------------------------- ngựa
def _bob(anim, ph):
    s = abs(math.sin(TAU * ph))
    if anim in ("walk", "run"):
        return (5 if anim == "run" else 2.5) * s
    if anim == "attack":
        return 4 * s
    return 1.0 * s


def _leg(ctx, x, amp, phase, b, col):
    a = amp * math.sin(TAU * phase)
    top = (x, -72 - b)
    k = _pt(top, a, 34)
    f = _pt(k, a - (28 if a > 0 else 4), 32)
    _seg(ctx, top, k, 12, col)
    _seg(ctx, k, f, 9, col)
    _poly(ctx, [(f[0] - 5, f[1] + 1), (f[0] + 6, f[1] + 1), (f[0] + 6, f[1] + 7), (f[0] - 5, f[1] + 7)], HOOF, lw=1.0)


def _horse(ctx, kit, anim, ph):
    run = anim in ("run", "attack")
    s = math.sin(TAU * ph)
    b = _bob(anim, ph)
    amp = 34 if run else (18 if anim == "walk" else 3)
    dark = shade(HORSE, 0.68)
    nod = 4 * s if run else (2 * s if anim == "walk" else 1.2 * s)
    for x, off in ((-48, 0.5), (40, 0.0)):
        _leg(ctx, x, amp, ph + off, b, dark)
    ctx.move_to(-72, -92 - b)                                    # đuôi
    ctx.curve_to(-98, -82, -100, -52 + 7 * s, -94, -40 + 7 * s)
    ctx.set_line_width(8)
    ctx.set_source_rgba(0.12, 0.08, 0.05, 1.0)
    ctx.stroke()
    ctx.save()
    ctx.translate(-5, -90 - b)
    ctx.scale(1.0, 0.5)
    ctx.arc(0, 0, 70, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(HORSE[0], HORSE[1], HORSE[2], 1.0)
    ctx.fill_preserve()
    ctx.set_line_width(2.2)
    ctx.set_source_rgba(OUTLINE[0], OUTLINE[1], OUTLINE[2], 1.0)
    ctx.stroke()
    _ell(ctx, -16, -116 - b, 32, 5, mix(HORSE, LIGHT, 0.3))
    _ell(ctx, -4, -66 - b, 52, 7, shade(HORSE, 0.6))
    _ell(ctx, 0, -92 - b, 34, 9, (0, 0, 0), 0.16)                # bóng người cưỡi đổ lên thân
    _poly(ctx, [(38, -102 - b), (60, -146 - b + nod), (82, -140 - b + nod), (64, -86 - b)], HORSE, lw=2.2)
    _poly(ctx, [(64, -150 - b + nod), (100, -128 - b + nod), (96, -110 - b + nod), (68, -124 - b + nod)], HORSE, lw=2.2)
    _poly(ctx, [(84, -130 - b + nod), (102, -124 - b + nod), (96, -112 - b + nod)], shade(HORSE, 0.7), outline=False)
    mane = [(36, -104 - b), (58, -152 - b + nod), (66, -150 - b + nod), (52, -128 - b + 3 * s), (46, -100 - b)]
    _poly(ctx, mane, DARK, lw=1.2)
    _poly(ctx, [(66, -150 - b + nod), (70, -166 - b + nod), (76, -148 - b + nod)], dark, lw=1.4)
    _seg(ctx, (80, -134 - b + nod), (94, -116 - b + nod), 2, hex2rgb(kit.get("mau_vien", "#FFCA28")), outline=False)
    _circle(ctx, 76, -138 - b + nod, 2.2, (0, 0, 0), outline=False)
    _circle(ctx, 77, -139 - b + nod, 0.7, WHITE, outline=False)
    _circle(ctx, 99, -118 - b + nod, 1.2, (0.05, 0.03, 0.02), outline=False)
    for x, off in ((-38, 0.0), (50, 0.5)):
        _leg(ctx, x, amp, ph + off, b, HORSE)
    _poly(ctx, [(-28, -110 - b), (22, -110 - b), (18, -94 - b), (-24, -94 - b)],
          hex2rgb(kit.get("mau_co", "#0D47A1")))
    _seg(ctx, (-28, -95 - b), (22, -95 - b), 3, hex2rgb(kit.get("mau_vien", "#FFCA28")), outline=False)


# ---------------------------------------------------------------- người cưỡi
def _rider(ctx, kit, anim, ph, expr, mouth, cape=True):
    """Gốc = hông người cưỡi (ngồi trên yên)."""
    robe = hex2rgb(kit.get("mau_ao", "#1565C0"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    pants = shade(robe, 0.6)
    akey = anim if anim in ("idle", "walk", "run", "attack", "die") else "idle"
    p = pose(akey, ph, "slash")
    lean = p["lean"] + (2.5 * math.sin(TAU * ph + 1.0) if akey in ("walk", "run") else 0)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    hip = (0.0, 0.0)
    sh = _pt(hip, 180 + lean, 34)
    hd = _pt(sh, 180 + lean, 15)
    fl = (8 if akey == "run" else 4 if akey == "walk" else 1.5) * math.sin(TAU * ph * 2)

    def arm(a):
        e = _pt(sh, a[0], 16)
        h = _pt(e, a[0] + a[1], 16)
        return e, h, a[0] + a[1]

    def draw_arm(e, h, col):
        _seg(ctx, sh, e, 8.5, col)
        _seg(ctx, e, h, 7.5, col)
        _circle(ctx, h[0], h[1], 3.4, skin, lw=1.0)

    if cape:
        _poly(ctx, [(sh[0] - 4, sh[1] - 2), (sh[0] + 3, sh[1] + 1), (-20, 16), (-44 - fl, 20 + fl * 0.6), (-40 - fl, 2)],
              shade(PURPLE, 0.8), lw=1.8)
        _seg(ctx, (sh[0] - 2, sh[1] + 2), (-30, 12), 2.2, mix(PURPLE, LIGHT, 0.45), outline=False)

    eB, hB, aB = arm(p["armB"])
    draw_arm(eB, hB, shade(robe, 0.7))
    _weapon_if(ctx, "saber", hB, aB, kit, 0.0, ph)

    _seg(ctx, hip, (22, 0), 10, shade(pants, 0.75))
    _seg(ctx, (22, 0), (28, 24), 9, shade(pants, 0.75))

    torso = [(hip[0] - 13 * n[0], hip[1] - 13 * n[1]), (hip[0] + 13 * n[0], hip[1] + 13 * n[1]),
             (sh[0] + 11 * n[0], sh[1] + 11 * n[1]), (sh[0] - 11 * n[0], sh[1] - 11 * n[1])]
    _poly(ctx, torso, robe, lw=2.0)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    _poly(ctx, [(mid[0] + 10 * n[0], mid[1] + 10 * n[1] + 1), (sh[0] + 11 * n[0], sh[1] + 11 * n[1]),
                (sh[0] - 11 * n[0], sh[1] - 11 * n[1]), (mid[0] - 10 * n[0], mid[1] - 10 * n[1] + 1)],
          shade(robe, 0.65), outline=False)
    _seg(ctx, (mid[0] - 11 * n[0], mid[1] - 11 * n[1] + 1), (mid[0] + 11 * n[0], mid[1] + 11 * n[1] + 1),
         3.5, armor, outline=False)
    _poly(ctx, [(-13, -2), (13, -2), (16, 17), (-16, 17)], shade(robe, 0.85), lw=1.5)
    _seg(ctx, (-13, -1), (13, -1), 3, trim, outline=False)
    _seg(ctx, hip, (22, 0), 10, pants)
    _seg(ctx, (22, 0), (28, 24), 9, pants)
    _poly(ctx, [(25, 21), (38, 22), (38, 27), (25, 27)], (0.15, 0.10, 0.07), lw=1)

    ctx.save()                                   # đầu phóng to 1.2 để đọc được nét mặt ở toàn cảnh
    ctx.translate(hd[0], hd[1])
    ctx.scale(1.2, 1.2)
    _head(ctx, kit, expr, mouth, skin)
    ctx.restore()

    eF, hF, aF = arm(p["armF"])
    draw_arm(eF, hF, robe)
    if kit.get("khien"):
        _shield(ctx, kit.get("khien"), hF, kit)


# ---------------------------------------------------------------- API
def _draw_impl(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân cưỡi ngựa; view="bust": cận cảnh nửa người.
    anim: idle | walk | run | attack | die | dead. expr: neutral | angry | determined |
    sad | shout | smile | fear. mouth: X | A | E | I | O | U | F."""
    kit = kit or {}
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    elif anim == "dead":
        _ground(ctx)
        _ell(ctx, -78, -2, 44, 6, (0, 0, 0), 0.25)
        _ell(ctx, -70, -3, 40, 5, shade(PURPLE, 0.8))
        ctx.translate(-30, -14)                  # nằm sau đuôi ngựa, đầu hướng trái
        ctx.rotate(-math.pi / 2)
        _rider(ctx, kit, "idle", 0.0, expr, mouth, cape=False)
    elif anim == "die":
        k = min(1.0, ph * 1.3)
        _ground(ctx)
        _horse(ctx, kit, "idle", 0.0)
        if k > 0.7:
            _ell(ctx, -70, -3, 40 * (k - 0.7) / 0.3, 5, shade(PURPLE, 0.8))
        # ngã ngửa ra sau: vòng cung qua đuôi ngựa rồi nằm xuống đất
        ctx.translate(-4 - 26 * k, -100 + 86 * k - 28 * math.sin(math.pi * k))
        ctx.rotate(math.radians(-90 * k))
        _rider(ctx, kit, "die", ph, expr, mouth, cape=k < 0.4)
    else:
        _ground(ctx)
        _horse(ctx, kit, anim, ph)
        ctx.translate(-4, -100 - _bob(anim, ph))
        _rider(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", armed=True):
    """như _draw_impl; armed=False: cất vũ khí (cảnh trong nhà, đời thường)."""
    _ARMED[0] = bool(armed)
    try:
        return _draw_impl(ctx, kit, anim, ph, view, expr, mouth)
    finally:
        _ARMED[0] = True
