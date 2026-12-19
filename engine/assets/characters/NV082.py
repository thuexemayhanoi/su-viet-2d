# -*- coding: utf-8 -*-
"""NV082 - Quách Quỳ, chủ tướng nhà Tống (1076-1077). Già, mũ trụ lông đỏ, nhiều mưu."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV082", "ten": "Quách Quỳ", "height": 1.0}
TAU = math.tau
CAPE = hex2rgb("#1C2833")
HAIR = (0.88, 0.87, 0.83)
HAIR_D = (0.58, 0.57, 0.54)
INK = (0.06, 0.04, 0.03)
GOLD = (0.84, 0.68, 0.30)

EXPR = {  # mày trong dy, mày ngoài dy, mở mắt, cong miệng, nghiêng đầu
    "neutral": (0.0, 0.0, 0.60, 0.0, 0), "angry": (2.8, -1.6, 0.50, -1.8, -3),
    "determined": (1.6, -0.7, 0.55, -0.7, -2), "sad": (-2.4, 1.5, 0.40, -1.5, 5),
    "shout": (2.6, -1.6, 0.95, -0.8, -5), "smile": (-0.6, 0.4, 0.28, 2.2, 3),
    "fear": (-2.8, 0.4, 1.10, -1.2, 4)}
MOUTH = {"X": (4.0, 0.0), "A": (4.2, 4.6), "E": (5.0, 2.3), "I": (5.2, 1.3),
         "O": (2.9, 3.8), "U": (2.0, 2.6), "F": (4.2, 1.4)}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()


def _fill_out(ctx, rgb, lw=1.2):
    _c(ctx, rgb); ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _stroke(ctx, rgb, w, a=1.0):
    ctx.set_line_width(w); ctx.set_line_cap(1); _c(ctx, rgb, a); ctx.stroke()


def _line2(ctx, p, q, w, col):
    for ww, cc in ((w + 0.9, OUTLINE), (w, col)):
        ctx.move_to(*p); ctx.line_to(*q); _stroke(ctx, cc, ww)


def _shadowpoly(ctx, pts, a=0.28):
    ctx.move_to(*pts[0]); [ctx.line_to(*q) for q in pts[1:]]; ctx.close_path()
    _c(ctx, (0.05, 0.04, 0.08), a); ctx.fill()


# ------------------------------------------------------------------ đầu
def _head(ctx, kit, expr="neutral", mouth="X", ph=0.0, dead=False, blink=False):
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    metal = hex2rgb(kit.get("mau_giap", "#546E7A"))
    red = hex2rgb(kit.get("mau_vien", "#E53935"))
    bi, bo, eo, cv, _ = EXPR.get(expr, EXPR["neutral"])
    mw, mh = MOUTH.get(mouth, MOUTH["X"])
    if expr == "shout":
        mw, mh = mw * 1.15, max(mh, 2.0) * 1.4
    if dead:
        mh, eo = 0.6, 0.0
    if blink:
        eo = 0.0
    jaw = mh * 0.55
    sw = math.sin(TAU * ph)
    # chùm lông đỏ gọn
    ctx.move_to(0, -20); ctx.curve_to(-5, -25, -10, -21 + sw, -12, -13 + sw * 1.5)
    ctx.curve_to(-9, -17, -5, -19, 0, -18); ctx.close_path(); _fill_out(ctx, red, 0.9)
    ctx.move_to(-2, -20); ctx.curve_to(-6, -22, -9, -19, -10.5, -14 + sw); _stroke(ctx, shade(red, 0.7), 0.6)
    # mặt: nền sáng + mảng tối phẳng phía sau
    ctx.move_to(-9, -2); ctx.line_to(9.5, -2); ctx.line_to(10.2, 4)
    ctx.curve_to(9.6, 10 + jaw, 4, 12.5 + jaw, 0, 12 + jaw)
    ctx.curve_to(-6, 11, -9, 6, -9, -2); ctx.close_path()
    _fill_out(ctx, mix(skin, (1, 0.95, 0.85), 0.12))
    _shadowpoly(ctx, [(-9, -2), (-1, -2), (-2, 6), (0, 12 + jaw), (-6, 11), (-9, 6)], 0.3)
    _ell(ctx, -3.5, 2, 2.0, 3.0); _fill_out(ctx, shade(skin, 0.72), 1.0)
    _shadowpoly(ctx, [(-9, -2), (10, -2), (9.6, 0.6), (-9, 1.0)], 0.35)
    ctx.move_to(-0.6, 0.5); ctx.line_to(-2.2, 0); ctx.move_to(-0.6, 1.6); ctx.line_to(-2.2, 2.4)
    ctx.move_to(8.4, 4.4); ctx.curve_to(6.8, 6, 5.6, 7.5, 4.6, 9 + jaw * 0.4)
    _stroke(ctx, shade(skin, 0.55), 0.55)
    # mắt
    for ex, sc in ((6.8, 1.0), (2.0, 0.82)):
        ey, h = 1.6, 1.8 * eo * sc
        if h < 0.3:
            ctx.move_to(ex - 1.8 * sc, ey); ctx.curve_to(ex - 0.5, ey + 0.8, ex + 0.5, ey + 0.8, ex + 1.8 * sc, ey)
            _stroke(ctx, INK, 0.9)
        else:
            ctx.move_to(ex - 1.9 * sc, ey)
            ctx.curve_to(ex - 0.7, ey - h * 1.2, ex + 0.8, ey - h * 1.2, ex + 1.9 * sc, ey - 0.2)
            ctx.curve_to(ex + 0.7, ey + h * 0.9, ex - 0.7, ey + h * 0.9, ex - 1.9 * sc, ey)
            ctx.close_path(); _c(ctx, (0.96, 0.93, 0.87)); ctx.fill_preserve()
            ctx.save(); ctx.clip()
            pr = 1.2 if expr != "fear" else 0.75
            _circle(ctx, ex + 0.5 * sc, ey - 0.1, pr * sc, (0.12, 0.08, 0.05), outline=False)
            _circle(ctx, ex + 0.9 * sc, ey - 0.6, 0.35 * sc, (1, 1, 1), outline=False)
            ctx.restore()
            ctx.move_to(ex - 2.0 * sc, ey + 0.1)
            ctx.curve_to(ex - 0.7, ey - h * 1.2, ex + 0.8, ey - h * 1.2, ex + 2.0 * sc, ey - 0.2)
            _stroke(ctx, INK, 1.2)
        if ex > 5:
            inner, outer = (ex - 2.2, ey - 3.2 + bi), (ex + 2.4, ey - 3.5 + bo)
        else:
            inner, outer = (ex + 1.8 * sc, ey - 3.2 + bi), (ex - 2.0 * sc, ey - 3.2 + bo)
        ctx.move_to(*inner); ctx.line_to(*outer); _stroke(ctx, OUTLINE, 2.8)
        ctx.move_to(*inner); ctx.line_to(*outer); _stroke(ctx, HAIR, 1.7)
    if abs(bi) > 1.0:
        ctx.move_to(4.3, -1.0); ctx.line_to(4.6, 0.6); _stroke(ctx, shade(skin, 0.5), 0.6)
    # mũi khoằm + bóng dưới mũi
    ctx.move_to(8.6, 0.8); ctx.curve_to(10.8, 2.6, 11.6, 4.2, 10.1, 4.9); ctx.line_to(8.4, 4.6)
    _c(ctx, mix(skin, (1, 0.9, 0.8), 0.2)); ctx.fill_preserve(); _stroke(ctx, OUTLINE, 0.8)
    _ell(ctx, 8.6, 5.4, 1.6, 0.5); _c(ctx, shade(skin, 0.5), 0.5); ctx.fill()
    # râu dài bạc, theo hàm dưới
    by = 10.6 + jaw
    ctx.move_to(2.2, by); ctx.curve_to(4, by + 1.5, 8, by + 1.0, 9.4, by - 0.6)
    ctx.curve_to(9.6, by + 5, 8, by + 10, 4.8 + 0.8 * sw, by + 15)
    ctx.curve_to(2.8, by + 10, 1.0, by + 5, 2.2, by); ctx.close_path()
    _fill_out(ctx, HAIR, 0.9)
    _shadowpoly(ctx, [(2.2, by), (5, by + 1), (4.8, by + 15), (1.4, by + 5)], 0.3)
    # miệng: đặt trước, dưới ria để đọc khẩu hình
    mx, my = 7.0, 8.0 + jaw * 0.5
    if mh <= 0.05:
        ctx.move_to(mx - mw / 2, my - cv * 0.5)
        ctx.curve_to(mx - 0.6, my + cv * 0.8, mx + 0.6, my + cv * 0.8, mx + mw / 2, my - cv * 0.5)
        _stroke(ctx, (0.32, 0.10, 0.08), 1.1)
    else:
        _ell(ctx, mx, my, mw / 2, mh / 2)
        _c(ctx, (0.28, 0.06, 0.05)); ctx.fill_preserve(); ctx.save(); ctx.clip()
        _ell(ctx, mx, my + mh * 0.45, mw * 0.35, mh * 0.3); _c(ctx, (0.80, 0.34, 0.32)); ctx.fill()
        if mouth in ("A", "E", "I", "F") or expr == "shout":
            ctx.rectangle(mx - mw / 2, my - mh / 2, mw, mh * (0.3 if mouth != "I" else 0.5))
            _c(ctx, (0.95, 0.92, 0.82)); ctx.fill()
        ctx.restore(); _ell(ctx, mx, my, mw / 2, mh / 2); _stroke(ctx, OUTLINE, 0.8)
        if mouth == "F":
            ctx.move_to(mx - mw / 2, my + 0.7); ctx.line_to(mx + mw / 2, my + 0.7); _stroke(ctx, shade(skin, 0.7), 1.0)
    # ria rủ hai bên, chừa giữa miệng
    for q in ((4.2, 9.0 + jaw * 0.5), (10.8, 8.6 + jaw * 0.3)):
        ctx.move_to(8.6, 5.8); ctx.curve_to((8.6 + q[0]) / 2, 5.8, q[0], 6.4, q[0], q[1])
        _stroke(ctx, OUTLINE, 2.2)
        ctx.move_to(8.6, 5.8); ctx.curve_to((8.6 + q[0]) / 2, 5.8, q[0], 6.4, q[0], q[1])
        _stroke(ctx, HAIR, 1.2)
    # mũ trụ sắt kiểu Tống
    ctx.move_to(-12, 7); ctx.line_to(-9.5, -2); ctx.line_to(-3, -2); ctx.line_to(-4, 9); ctx.close_path()
    _fill_out(ctx, shade(metal, 0.62), 1.0)
    for k in range(3):
        ctx.move_to(-10.6 + k * 0.5, 1 + k * 2.6); ctx.line_to(-3.8, 1.5 + k * 2.6)
    _stroke(ctx, shade(metal, 0.42), 0.5)
    ctx.move_to(-10.5, -1.5); ctx.arc(0, -2, 10.5, math.pi, TAU); ctx.close_path()
    _fill_out(ctx, mix(metal, (1, 1, 1), 0.12), 1.2)
    ctx.move_to(-10.5, -1.5); ctx.arc(0, -2, 10.5, math.pi, math.pi * 1.45); ctx.line_to(-2, -2); ctx.close_path()
    _c(ctx, (0.05, 0.04, 0.08), 0.3); ctx.fill()
    ctx.move_to(3, -11.5); ctx.curve_to(6.5, -10, 8.5, -7, 9.2, -4); _stroke(ctx, (1, 1, 1), 1.0, 0.65)
    _line2(ctx, (-11, -1.5), (11.5, -1.5), 1.7, red)
    _line2(ctx, (0, -12.5), (0, -19), 1.5, mix(metal, (1, 1, 1), 0.3))
    _circle(ctx, 0, -14, 1.6, GOLD, lw=0.7)
    _circle(ctx, 0, -19.5, 1.7, red, lw=0.7)


# ------------------------------------------------------------------ kiếm
def _sword(ctx, hand, ang, red):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    tip = (hand[0] + d[0] * 44, hand[1] + d[1] * 44)
    b0 = (hand[0] + d[0] * 5, hand[1] + d[1] * 5)
    pts = [(b0[0] + n[0] * 1.8, b0[1] + n[1] * 1.8), (tip[0] - d[0] * 4 + n[0] * 1.6, tip[1] - d[1] * 4 + n[1] * 1.6),
           tip, (tip[0] - d[0] * 4 - n[0] * 1.6, tip[1] - d[1] * 4 - n[1] * 1.6), (b0[0] - n[0] * 1.8, b0[1] - n[1] * 1.8)]
    _poly(ctx, pts, (0.80, 0.82, 0.86), lw=1.2)
    _seg(ctx, b0, (tip[0] - d[0] * 3, tip[1] - d[1] * 3), 0.9, (0.98, 0.98, 1.0), outline=False)
    _seg(ctx, (b0[0] + n[0] * 5, b0[1] + n[1] * 5), (b0[0] - n[0] * 5, b0[1] - n[1] * 5), 2.6, GOLD)
    pm = (hand[0] - d[0] * 6, hand[1] - d[1] * 6)
    _seg(ctx, hand, pm, 2.6, (0.25, 0.15, 0.10))


# ------------------------------------------------------------------ toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#37474F"))
    metal = hex2rgb(kit.get("mau_giap", "#546E7A"))
    red = hex2rgb(kit.get("mau_vien", "#E53935"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    p = pose(anim, ph, "slash")
    if anim == "idle":
        p["lean"] = 3 + 0.6 * math.sin(TAU * ph); p["armB"] = (18, 55)
    if anim == "attack":   # đà vung: thân xoay theo kiếm
        p["lean"] += 6 * math.sin(TAU * ph)
    k = abs(p["rot"]) / 95.0
    ctx.save(); ctx.translate(-6 - 40 * k, 0); ctx.scale(30 + 30 * k, 4.5)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore(); _c(ctx, (0, 0, 0), 0.3); ctx.fill()
    if anim in ("die", "dead") and (anim == "dead" or ph > 0.45):   # kiếm rơi nằm đất
        _sword(ctx, (28, -3), 95, red)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"]); lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 14)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    trous = shade(cloth, 0.55)

    def leg(lg, far):
        kk = _pt(hip, lg[0], 25); f = _pt(kk, lg[0] - lg[1], 24)
        _seg(ctx, hip, kk, 10, shade(trous, 0.7) if far else trous)
        _seg(ctx, kk, f, 9, shade((0.13, 0.11, 0.10), 0.8 if far else 1.0))
        g = _pt(kk, lg[0] - lg[1], 7)
        _seg(ctx, kk, g, 10, shade(metal, 0.6 if far else 0.9))
        _poly(ctx, [(f[0] - 4, f[1] - 4), (f[0] + 10, f[1] - 3), (f[0] + 11, f[1] + 2), (f[0] - 4, f[1] + 2)],
              (0.10, 0.08, 0.07), lw=1)

    def arm(a, far):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 14)
        _seg(ctx, sh, e, 8, shade(metal, 0.62 if far else 0.95))
        _seg(ctx, e, h, 7, shade(cloth, 0.6 if far else 1.0))
        _circle(ctx, h[0], h[1], 3.4, shade(skin, 0.75 if far else 1.0), lw=1)
        return h, a[0] + a[1]

    fl = {"run": 18, "walk": 7, "attack": 12}.get(anim, 2) * (0.7 + 0.3 * math.sin(TAU * ph * 2))
    ctx.move_to(sh[0] - 6, sh[1] - 2); ctx.line_to(sh[0] + 5, sh[1])
    ctx.curve_to(hip[0] - 4, hip[1] + 10, hip[0] - 10 - fl, hip[1] + 30, hip[0] - 20 - fl * 1.6, hip[1] + 40)
    ctx.curve_to(hip[0] - 30 - fl, hip[1] + 30, hip[0] - 24, hip[1], sh[0] - 6, sh[1] - 2)
    ctx.close_path(); _fill_out(ctx, shade(CAPE, 0.8), 1.5)
    arm(p["armF"], True)
    leg(p["legB"], True)
    skirt = [(hip[0] - 13, hip[1] - 3), (hip[0] + 13, hip[1] - 3), (hip[0] + 17, hip[1] + 20), (hip[0] - 16, hip[1] + 20)]
    ctx.move_to(*skirt[0]); [ctx.line_to(*q) for q in skirt[1:]]; ctx.close_path()
    _fill_out(ctx, metal, 1.5)
    for i in range(1, 4):
        y = hip[1] - 3 + i * 5.5
        ctx.move_to(hip[0] - 13 - i, y); ctx.line_to(hip[0] + 13 + i, y)
    _stroke(ctx, shade(metal, 0.45), 0.8)
    _shadowpoly(ctx, [skirt[0], (hip[0] - 4, hip[1] - 3), (hip[0] - 5, hip[1] + 20), skirt[3]])
    _poly(ctx, [(hip[0] - 4, hip[1]), (hip[0] + 5, hip[1]), (hip[0] + 6, hip[1] + 22), (hip[0] - 3, hip[1] + 22)], red, lw=1)
    leg(p["legF"], False)
    torso = [(hip[0] - 12 * n[0], hip[1] - 12 * n[1]), (hip[0] + 12 * n[0], hip[1] + 12 * n[1]),
             (sh[0] + 11 * n[0], sh[1] + 11 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])]
    ctx.move_to(*torso[0]); [ctx.line_to(*q) for q in torso[1:]]; ctx.close_path()
    _fill_out(ctx, mix(metal, (1, 1, 1), 0.1), 1.8)
    for i in range(1, 6):
        t = i / 6.0
        ctx.move_to(*mix(torso[0], torso[3], t)); ctx.line_to(*mix(torso[1], torso[2], t))
    _stroke(ctx, shade(metal, 0.42), 0.8)
    _shadowpoly(ctx, [torso[0], mix(torso[0], torso[1], 0.38), mix(torso[3], torso[2], 0.38), torso[3]])
    _shadowpoly(ctx, [torso[3], torso[2], mix(torso[2], torso[1], 0.25), mix(torso[3], torso[0], 0.25)], 0.22)
    mid = mix(hip, sh, 0.62)
    _circle(ctx, mid[0] + 3 * n[0], mid[1] + 3 * n[1], 4.2, GOLD, lw=1)
    _circle(ctx, mid[0] + 4 * n[0] - 1, mid[1] + 3 * n[1] - 1, 1.3, (1, 0.95, 0.75), outline=False)
    _seg(ctx, (hip[0] - 12 * n[0], hip[1] - 2), (hip[0] + 12 * n[0], hip[1] - 2), 3.4, red)
    _poly(ctx, [(sh[0] - 9, sh[1] - 1), (sh[0] + 9, sh[1] + 1), (sh[0] + 3, sh[1] + 7), (sh[0] - 7, sh[1] + 5)], CAPE, lw=1.2)
    ex = expr
    if anim == "attack" and expr == "neutral":
        ex = "shout" if 0.35 < ph < 0.6 else "determined"
    if anim == "die":
        ex = "fear" if ph < 0.4 else "sad"
    ctx.save(); ctx.translate(*head); ctx.rotate(math.radians(-lean * 0.5 + EXPR.get(ex, EXPR["neutral"])[4] * 0.5))
    ctx.scale(0.92, 0.92)
    _head(ctx, kit, ex, mouth, ph, dead=(anim == "dead" or (anim == "die" and ph > 0.7)),
          blink=(anim == "idle" and 0.92 < ph < 0.97))
    ctx.restore()
    hB, aB = arm(p["armB"], False)
    _seg(ctx, _pt(sh, p["armB"][0], 2), _pt(sh, p["armB"][0], 9), 11, mix(metal, (1, 1, 1), 0.1))
    if not (anim == "dead" or (anim == "die" and ph > 0.45)):
        _sword(ctx, hB, aB, red)
        _circle(ctx, hB[0], hB[1], 3.4, skin, lw=1)
    ctx.restore()


# ------------------------------------------------------------------ cận cảnh
def _bust(ctx, kit, ph, expr, mouth):
    metal = hex2rgb(kit.get("mau_giap", "#546E7A"))
    red = hex2rgb(kit.get("mau_vien", "#E53935"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    br = 1.2 * math.sin(TAU * ph)
    tilt = EXPR.get(expr, EXPR["neutral"])[4]
    if expr == "shout":
        br -= 2
    ctx.save(); ctx.translate(0, br * 0.5)
    ctx.move_to(-70, 70); ctx.curve_to(-72, 10, -55, -22, -20, -30); ctx.line_to(25, -30)
    ctx.curve_to(55, -22, 70, 10, 72, 70); ctx.close_path()
    _fill_out(ctx, CAPE, 2)
    ctx.move_to(-42, 70); ctx.line_to(-40, -18); ctx.curve_to(-20, -28, 25, -28, 44, -18); ctx.line_to(46, 70); ctx.close_path()
    _fill_out(ctx, mix(metal, (1, 1, 1), 0.1), 2)
    for i in range(5):
        y = -10 + i * 15
        for j in range(6):
            ctx.new_sub_path(); ctx.arc(-34 + j * 15 + (i % 2) * 7, y, 7.5, 0.2, math.pi - 0.2)
    _stroke(ctx, shade(metal, 0.4), 1.2)
    _shadowpoly(ctx, [(-42, 70), (-40, -18), (-12, -26), (-14, 70)], 0.3)
    _shadowpoly(ctx, [(-70, 70), (-72, 10), (-55, -22), (-42, -18), (-42, 70)], 0.3)
    _ell(ctx, 6, -12, 24, 11); _c(ctx, (0, 0, 0), 0.28); ctx.fill()
    _circle(ctx, 10, 22, 13, GOLD, lw=1.8)
    _circle(ctx, 13, 18, 4, (1, 0.95, 0.75), outline=False)
    _line2(ctx, (-40, 62), (46, 62), 5, red)
    _poly(ctx, [(-10, -26), (10, -26), (8, -40), (-9, -40)], shade(skin, 0.7), lw=1.5)
    _poly(ctx, [(-24, -28), (-6, -16), (2, -30)], red, lw=1.5)
    _poly(ctx, [(28, -28), (10, -16), (2, -30)], shade(red, 0.85), lw=1.5)
    ctx.restore()
    ctx.save(); ctx.translate(-4, -64 + br * 0.3); ctx.rotate(math.radians(tilt)); ctx.scale(2.75, 2.75)
    _head(ctx, kit, expr, mouth, ph, blink=(0.94 < ph < 0.98))
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 đơn vị = 1,8 m.
       view="bust": nửa người, gốc giữa ngực.
       expr: neutral|angry|determined|sad|shout|smile|fear ; mouth: X|A|E|I|O|U|F."""
    ph = ph % 1.0
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
