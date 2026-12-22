# -*- coding: utf-8 -*-
"""NV065 – Phạm Cự Lượng, Đại tướng quân Đại Cồ Việt (979–980).
Vẽ cắt giấy bằng cairo: giáp nâu vàng, mũ đồng nón, râu ngắn, giáo.
Nguồn sáng từ trên-trái (buổi sáng): mặt phải và dưới chân đổ bóng."""
import math
from engine.rig import (pose, _seg, _poly, _circle, _pt, _weapon,
                        hex2rgb, shade, mix, OUTLINE)

_ARMED = [True]     # draw(..., armed=False): cảnh trong nhà / đời thường → cất vũ khí


def _weapon_if(*args, **kw):
    if _ARMED[0]:
        return _weapon(*args, **kw)

META = {"id": "NV065", "ten": "Phạm Cự Lượng", "height": 1.0}

TAU = math.tau
INK = (0.12, 0.08, 0.05)
BEARD = (0.17, 0.11, 0.07)
LIP = (0.50, 0.22, 0.18)
TEETH = (0.96, 0.94, 0.90)
HILITE = (1.0, 0.92, 0.78)

EXPR = {
    "neutral":    dict(brow=(-4.6, -4.0, -4.0, -4.6), ry=1.1, lid=False, happy=False, corner=0.0, rxm=1.0, rym=1.0),
    "angry":      dict(brow=(-6.2, -2.2, -2.2, -6.2), ry=0.7, lid=True, happy=False, corner=-0.6, rxm=0.85, rym=0.7),
    "determined": dict(brow=(-5.0, -3.4, -3.4, -5.0), ry=0.9, lid=True, happy=False, corner=0.1, rxm=0.9, rym=0.8),
    "sad":        dict(brow=(-2.6, -6.0, -6.0, -2.6), ry=1.0, lid=False, happy=False, corner=-1.4, rxm=1.0, rym=0.8),
    "shout":      dict(brow=(-6.8, -6.4, -6.4, -6.8), ry=1.7, lid=False, happy=False, corner=0.0, rxm=1.1, rym=1.5),
    "smile":      dict(brow=(-4.4, -4.8, -4.8, -4.4), ry=0.5, lid=False, happy=True, corner=1.4, rxm=1.1, rym=1.1),
    "fear":       dict(brow=(-5.0, -7.4, -7.4, -5.0), ry=1.7, lid=False, happy=False, corner=-0.3, rxm=0.9, rym=1.3),
}

# Khẩu hình tiếng Việt: (bán kính ngang, bán kính dọc, lệch ngang)
VISEME = {"A": (2.0, 2.2, 0.0), "E": (2.4, 1.0, 0.4), "I": (2.0, 0.55, 0.3),
          "O": (1.2, 1.6, 0.2), "U": (0.9, 1.0, 1.0), "F": (1.8, 0.7, 0.0)}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, lw=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb)
    if lw:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


# ---------------------------------------------------------------- mặt
def _face(ctx, expr, mouth, skin, W):
    E = EXPR[expr]
    skin_dk = shade(skin, 0.6)
    skin_lt = mix(skin, HILITE, 0.35)
    _ell(ctx, 4.8, 2.0, 3.0, 6.5, skin_dk, lw=0)
    _ell(ctx, -4.6, -5.2, 2.6, 1.4, skin_lt, lw=0)
    ctx.set_line_cap(1)
    _seg(ctx, (0.6, -0.6), (1.9, 1.6), W(1.0), skin_dk, outline=False)
    _seg(ctx, (1.9, 1.6), (0.3, 2.0), W(0.9), skin_dk, outline=False)
    beard_pts = [(-7.6, -0.5), (-7.2, 4.0), (-4.2, 7.4), (0.0, 9.8), (4.2, 7.8), (6.0, 4.2),
                 (5.0, 1.8), (3.6, 4.2), (0.0, 5.4), (-3.4, 4.2), (-5.4, 1.0)]
    _poly(ctx, beard_pts, BEARD, outline=False)
    _poly(ctx, [(-2.6, 2.6), (0.0, 1.9), (2.8, 2.5), (2.2, 3.4), (0.0, 3.0), (-2.2, 3.4)], (0.10, 0.07, 0.05), outline=False)
    for ex, ey in ((-3.3, -1.3), (2.6, -1.3)):
        if E["happy"]:
            ctx.new_path()
            ctx.arc(ex, ey + 0.9, 1.6, math.pi * 1.12, math.pi * 1.88)
            _c(ctx, INK)
            ctx.set_line_width(W(1.6))
            ctx.stroke()
        else:
            ry = E["ry"]
            _ell(ctx, ex, ey, 1.6, ry, TEETH, lw=W(0.9))
            pr = min(0.85, ry * 0.75)
            _circle(ctx, ex + 0.5, ey + 0.2, pr, INK, outline=False)
            if E["lid"]:
                _poly(ctx, [(ex - 1.9, ey - 1.4), (ex + 1.9, ey - 1.4), (ex + 1.9, ey - ry * 0.45), (ex - 1.9, ey - ry * 0.45)],
                      skin, outline=False)
                _seg(ctx, (ex - 1.8, ey - ry * 0.45), (ex + 1.8, ey - ry * 0.45), W(1.4), INK, outline=False)
    b = E["brow"]
    _seg(ctx, (-5.2, b[0]), (-0.9, b[1]), W(2.0), INK, outline=False)
    _seg(ctx, (1.0, b[2]), (5.0, b[3]), W(2.0), INK, outline=False)
    if E["corner"] < -0.5 or E["happy"]:
        s = 1 if E["happy"] else -1
        _seg(ctx, (-3.6, 3.6), (-5.2, 5.0 + 0.4 * s), W(0.7), skin_dk, outline=False)
        _seg(ctx, (4.2, 3.6), (5.6, 5.0 + 0.4 * s), W(0.7), skin_dk, outline=False)
    _mouth(ctx, mouth, E, W)


def _mouth(ctx, mouth, E, W):
    mx, my = 1.0, 4.6
    if mouth not in VISEME:
        mouth = "X"
    if mouth == "X":
        c = E["corner"]
        ctx.new_path()
        ctx.move_to(mx - 2.4, my - 0.9 * c)
        ctx.curve_to(mx - 0.9, my + 0.6 + 0.3 * c, mx + 0.9, my + 0.6 + 0.3 * c, mx + 2.4, my - 0.9 * c)
        ctx.set_line_cap(1)
        _c(ctx, LIP)
        ctx.set_line_width(W(1.8))
        ctx.stroke()
        return
    rx, ry, dx = VISEME[mouth]
    rx *= E["rxm"]
    ry *= E["rym"]
    if mouth == "F":
        _poly(ctx, [(mx - 1.5, my - 1.5), (mx + 1.5, my - 1.5), (mx + 1.5, my - 0.4), (mx - 1.5, my - 0.4)],
              TEETH, outline=False)
        _ell(ctx, mx, my + 0.3, 1.8, 0.8, LIP, lw=W(1.0))
        return
    _ell(ctx, mx + dx, my, rx, ry, (0.20, 0.06, 0.05), lw=W(1.3))
    if ry > 0.6:
        _ell(ctx, mx + dx, my - ry * 0.55, rx * 0.7, ry * 0.25, TEETH)
    if ry > 1.2:
        _ell(ctx, mx + dx, my + ry * 0.5, rx * 0.5, ry * 0.25, (0.62, 0.26, 0.24))


def _head(ctx, kit, expr, mouth, sc):
    W = lambda w: w / sc
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    ctx.save()
    ctx.new_path()
    ctx.arc(0, 0, 10, 0, TAU)
    ctx.clip()
    _c(ctx, shade(skin, 0.74))
    ctx.paint()
    _c(ctx, skin)
    ctx.arc(-1.6, -1.6, 9.2, 0, TAU)
    ctx.fill()
    ctx.restore()
    ctx.new_path()
    ctx.arc(0, 0, 10, 0, TAU)
    ctx.set_line_width(W(2.0))
    _c(ctx, OUTLINE)
    ctx.stroke()
    _ell(ctx, -8.6, 0.6, 1.9, 2.6, shade(skin, 0.85), lw=W(1.3))
    _face(ctx, expr, mouth, skin, W)


def _helm(ctx, kit, sc):
    """Mũ đồng hình nón ôm trán, tọa độ cục bộ của đầu; viền đồng bộ với mặt."""
    metal = mix(hex2rgb(kit.get("mau_giap", "#6D4C41")), (0.85, 0.62, 0.22), 0.6)
    trim = hex2rgb(kit.get("mau_vien", "#FFEB3B"))
    lw = 2.0 / sc
    base = [(-11.2, -7.0), (-8.6, -13.0), (-3.0, -20.5), (0.0, -25.0),
            (3.0, -20.5), (8.6, -13.0), (11.2, -7.0)]
    _poly(ctx, base, metal, lw=lw)
    _poly(ctx, [(0.0, -25.0), (3.0, -20.5), (8.6, -13.0), (11.2, -7.0), (1.5, -7.0)],
          shade(metal, 0.68), outline=False)
    _seg(ctx, (-8.0, -9.5), (-2.6, -19.0), 1.2 / sc, mix(metal, HILITE, 0.5), outline=False)
    _seg(ctx, (-11.6, -7.0), (11.6, -7.0), 2.6 / sc, trim)
    _circle(ctx, 0, -25.3, 1.4, trim, lw=1.0 / sc)
    # dải đỏ cam buộc dưới mũ ở thái dương
    red = hex2rgb(kit.get("mau_co", "#E65100"))
    _seg(ctx, (-10.8, -6.2), (-11.6, -2.6), 1.5 / sc, red, outline=False)   # tua ngắn sau thái dương, không đè má


def _helmet_at(ctx, kit, k=1.0, dy=0.0, sc=1.0):
    ctx.save()
    ctx.translate(0, dy)
    ctx.scale(k, k)
    _helm(ctx, kit, sc * k)
    ctx.restore()


def _spear_upright(ctx, hand, tilt=2.0):
    wood = (0.45, 0.30, 0.15)
    back = (hand[0] - tilt, hand[1] + 32)
    tip = (hand[0] + tilt, hand[1] - 95)
    _seg(ctx, back, tip, 3, wood)
    _poly(ctx, [(tip[0], tip[1] - 14), (tip[0] + 3.5, tip[1] + 1), (tip[0] - 3.5, tip[1] + 1)],
          (0.78, 0.78, 0.82), lw=1.2)
    _seg(ctx, (tip[0], tip[1] + 3), (tip[0], tip[1] + 9), 3.2, (0.75, 0.15, 0.1), outline=False)


# ---------------------------------------------------------------- toàn thân
def _draw_full(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#B26A00"))
    armor = hex2rgb(kit.get("mau_giap", "#6D4C41"))
    trim = hex2rgb(kit.get("mau_vien", "#FFEB3B"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    red = hex2rgb(kit.get("mau_co", "#E65100"))
    pants = shade(cloth, 0.55)
    p = pose(anim, ph, "thrust")
    down = anim in ("die", "dead")

    ctx.save()
    ctx.translate(6, 1)
    ctx.scale(34, 5)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.28)
    ctx.fill()

    if down:  # giáo rơi nằm trên đất
        _seg(ctx, (28, -3), (118, -5), 3, (0.45, 0.30, 0.15))
        _poly(ctx, [(132, -5.5), (118, -8), (118, -2)], (0.78, 0.78, 0.82), lw=1.2)

    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    hd = _pt(sh, 180 + lean, 12)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, col):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col)
        _seg(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.15, 0.10, 0.07), lw=1)

    def arm(a, col, o=None):
        o = o or sh
        e = _pt(o, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, o, e, 7, col)
        _seg(ctx, e, h, 6, col)
        _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
        return h, a[0] + a[1]

    _poly(ctx, [(sh[0] - 6, sh[1] - 2), (sh[0] + 3, sh[1]), (hip[0] - 16, hip[1] + 40), (hip[0] - 40, hip[1] + 30)],
          shade(red, 0.8), lw=1.5)
    _seg(ctx, (hip[0] - 16, hip[1] + 40), (hip[0] - 40, hip[1] + 30), 3, trim, outline=False)

    leg(p["legB"], shade(pants, 0.8))
    hB, aB = arm(p["armB"], shade(cloth, 0.75))

    A = (hip[0] - 11 * n[0], hip[1] - 11 * n[1])
    B = (hip[0] + 11 * n[0], hip[1] + 11 * n[1])
    C = (sh[0] + 9 * n[0], sh[1] + 9 * n[1])
    D = (sh[0] - 9 * n[0], sh[1] - 9 * n[1])
    _poly(ctx, [A, B, C, D], cloth)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (C[0] + 2 * n[1], C[1]), D]
    _poly(ctx, vest, armor, lw=1.5)
    _poly(ctx, [mid, vest[1], vest[2], sh], shade(armor, 0.68), outline=False)
    for t in (1 / 3, 2 / 3):
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1.2, shade(armor, 0.6), outline=False)
    _seg(ctx, vest[0], vest[1], 1.2, trim, outline=False)
    _circle(ctx, D[0], D[1] - 2, 6.5, armor, lw=1.3)
    _circle(ctx, C[0], C[1] - 2, 6.5, shade(armor, 0.85), lw=1.3)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, trim, outline=False)
    leg(p["legF"], pants)

    ctx.save()
    ctx.translate(hd[0], hd[1])
    _head(ctx, kit, expr, mouth, 1.0)
    _helmet_at(ctx, kit, 0.9, 0.0, 1.0)
    ctx.restore()

    # tay trước mọc từ vai giáp trước (C), không từ gốc cổ: khung cận không thấy tay vắt ngang cằm
    hF, aF = arm(p["armF"], cloth, (C[0], C[1] + 1))
    if anim == "attack":
        _weapon_if(ctx, "spear", hF, aF, kit, p["flash"], ph)
    elif not down and _ARMED[0]:          # cảnh trong nhà/đời thường: cất cả giáo dựng
        _spear_upright(ctx, hB if anim == "idle" else hF)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _draw_bust(ctx, kit, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#B26A00"))
    armor = hex2rgb(kit.get("mau_giap", "#6D4C41"))
    trim = hex2rgb(kit.get("mau_vien", "#FFEB3B"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    red = hex2rgb(kit.get("mau_co", "#E65100"))
    bob = 1.2 * math.sin(TAU * ph)
    sc = 2.2
    hx, hy = 0.0, -56 + bob

    _poly(ctx, [(-70, -8 + bob), (-40, -20 + bob), (-48, 70), (-80, 70)], shade(red, 0.9), lw=2)
    _poly(ctx, [(70, -8 + bob), (40, -20 + bob), (48, 70), (80, 70)], shade(red, 0.65), lw=2)

    _poly(ctx, [(-62, 0 + bob), (-40, -18 + bob), (40, -18 + bob), (62, 0 + bob), (64, 70), (-64, 70)],
          cloth, lw=2)
    _poly(ctx, [(-46, -10 + bob), (46, -10 + bob), (50, 70), (-50, 70)], armor, lw=2)
    _poly(ctx, [(0, -10 + bob), (46, -10 + bob), (50, 70), (0, 70)], shade(armor, 0.66), outline=False)
    _poly(ctx, [(-46, -10 + bob), (-20, -10 + bob), (-22, 70), (-50, 70)], mix(armor, HILITE, 0.14), outline=False)
    for i in range(4):
        y = 12 + i * 14 + bob
        _seg(ctx, (-48, y), (48, y), 1.6, shade(armor, 0.6), outline=False)
    _seg(ctx, (-46, -2 + bob), (46, -2 + bob), 3, trim, outline=False)
    _seg(ctx, (0, -10 + bob), (0, 70), 1.5, trim, outline=False)

    # vai giáp thấp và rộng hơn, tránh che cổ
    _circle(ctx, -58, 4 + bob, 14, armor, lw=2)
    _circle(ctx, 58, 4 + bob, 14, shade(armor, 0.7), lw=2)
    _circle(ctx, -61, -1 + bob, 4, mix(armor, HILITE, 0.35), outline=False)

    # cổ rộng hơn và bóng cổ dưới cằm
    _poly(ctx, [(-16, -42 + bob), (16, -42 + bob), (20, -12 + bob), (-20, -12 + bob)], shade(skin, 0.8), lw=2)
    _poly(ctx, [(2, -42 + bob), (16, -42 + bob), (20, -12 + bob), (2, -12 + bob)], shade(skin, 0.58), outline=False)
    _ell(ctx, 6, -14 + bob, 26, 4, shade(armor, 0.5))

    ctx.save()
    ctx.translate(hx, hy)
    ctx.scale(sc, sc)
    _head(ctx, kit, expr, mouth, sc)
    _helmet_at(ctx, kit, 0.9, 0.0, sc)
    ctx.restore()


# ---------------------------------------------------------------- API
def _draw_impl(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân; view="bust": cận cảnh nửa người.
    anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
    expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F."""
    kit = kit or {}
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in ("X", "A", "E", "I", "O", "U", "F"):
        mouth = "X"
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _draw_bust(ctx, kit, ph, expr, mouth)
    else:
        if anim not in ("idle", "walk", "run", "attack", "die", "dead"):
            anim = "idle"
        _draw_full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", armed=True):
    """như _draw_impl; armed=False: cất vũ khí (cảnh trong nhà, đời thường)."""
    _ARMED[0] = bool(armed)
    try:
        return _draw_impl(ctx, kit, anim, ph, view, expr, mouth)
    finally:
        _ARMED[0] = True
