# -*- coding: utf-8 -*-
"""NV037 - Phùng Hưng (Bố Cái Đại Vương). Nghĩa quân thế kỷ 8, to khỏe, gậy sắt."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV037", "ten": "Phùng Hưng", "height": 1.08}
TAU = math.tau
WRAP = (0.09, 0.08, 0.08)
HAIR = (0.10, 0.07, 0.06)
IRON = (0.33, 0.33, 0.36)
SASH = hex2rgb("#6E2C00")
TEETH = (0.95, 0.92, 0.84)
MOUTHC = (0.28, 0.05, 0.05)
LIGHT = (1, 0.95, 0.85)

EXPR = {
    "neutral": (0.0, 1.0, 0.0, 0.0, 0, 0),
    "angry": (1.0, 0.8, -0.6, 0.1, 2, 1),
    "determined": (0.6, 0.85, -0.25, 0.0, 0, 0),
    "sad": (-0.9, 0.65, -0.7, 0.0, -4, 4),
    "shout": (1.0, 1.1, -0.3, 0.8, -5, -4),
    "smile": (-0.15, 0.7, 0.85, 0.0, 3, -1),
    "fear": (-0.9, 1.35, -0.45, 0.3, -2, 2),
}
MOUTH = {"X": (0.0, 1.0), "A": (1.0, 1.0), "E": (0.5, 1.15), "I": (0.22, 1.3),
         "O": (0.75, 0.7), "U": (0.4, 0.42), "F": (0.15, 1.0)}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()


def _shade_clip(ctx, path_fn, dx, dy, a=0.32, col=(0.12, 0.05, 0.02)):
    """phủ phần hình nằm ngoài bản sao lệch (dx,dy): mặt tối/sáng theo nguồn sáng trên-trái."""
    ctx.save(); path_fn(); ctx.clip()
    ctx.set_fill_rule(1)
    ctx.rectangle(-2000, -2000, 4000, 4000)
    ctx.translate(-dx, -dy); path_fn()
    _c(ctx, col, a); ctx.fill()
    ctx.restore()
    ctx.set_fill_rule(0)


def _limb(ctx, p, q, w, col):
    _seg(ctx, p, q, w, col)
    _seg(ctx, (p[0] - w * 0.18, p[1] - w * 0.18), (q[0] - w * 0.18, q[1] - w * 0.18), w * 0.28,
         mix(col, LIGHT, 0.22), outline=False)


def _staff(ctx, hand, ang, back=42, front=72):
    d = (math.sin(math.radians(ang)), math.cos(math.radians(ang)))
    a = (hand[0] - d[0] * back, hand[1] - d[1] * back)
    b = (hand[0] + d[0] * front, hand[1] + d[1] * front)
    _seg(ctx, a, b, 5, IRON)
    _seg(ctx, (a[0] - 1, a[1] - 1), (b[0] - 1, b[1] - 1), 1.3, (0.62, 0.62, 0.66), outline=False)
    for t in (0.0, 1.0):
        e = mix(a, b, t)
        _circle(ctx, e[0], e[1], 4.2, (0.22, 0.22, 0.25), lw=1.2)
    for t in (0.3, 0.7):
        e = mix(a, b, t)
        _circle(ctx, e[0], e[1], 3.3, (0.25, 0.25, 0.28), outline=False)
    return a, b


# ------------------------------------------------------------------ tư thế
def _pose(anim, ph):
    s = math.sin(TAU * ph)
    p = dict(lean=0.0, bob=0.0, legF=(8, 4), legB=(-8, 4), armF=(35, 60), armB=(14, 22),
             sa=178.0, rot=0.0, dust=0.0, back=44, front=70)
    if anim == "idle":
        p["bob"] = 0.9 * s; p["armB"] = (12 + 2 * s, 24)
    elif anim in ("walk", "run"):
        run = anim == "run"
        amp = 38 if run else 24
        p["legF"] = (amp * s, 8 + (32 if run else 16) * max(0.0, -math.cos(TAU * ph)))
        p["legB"] = (-amp * s, 8 + (32 if run else 16) * max(0.0, math.cos(TAU * ph)))
        p["bob"] = 2.6 * abs(s) * (1.6 if run else 1.0)
        p["lean"] = 14 if run else 4
        p["armF"] = (55 if run else 40, 55 if run else 50)
        p["armB"] = (20 + (34 if run else 18) * s, 50 if run else 30)
        p["sa"] = (115 if run else 155) + 4 * s
        p["back"], p["front"] = (55, 60) if run else (50, 65)
    elif anim == "attack":
        p["legF"] = (26, 12); p["legB"] = (-22, 6)
        e = lambda u: u * u * (3 - 2 * u)
        if ph < 0.35:
            u = e(ph / 0.35)
            up, fo, sa, ln = 40 + 125 * u, 25 - 15 * u, 165 + 50 * u, -7 * u
        elif ph < 0.55:
            u = e((ph - 0.35) / 0.2)
            up, fo, sa, ln = 165 - 85 * u, 10, 215 - 120 * u, -7 + 27 * u
        else:
            u = e((ph - 0.55) / 0.45)
            up, fo, sa, ln = 80 - 40 * u, 10 + 15 * u, 95 + 70 * u, 20 - 20 * u
        p["armF"] = (up, fo); p["armB"] = (up - 12, fo + 14); p["sa"] = sa; p["lean"] = ln
        p["back"], p["front"] = 30, 80
        p["dust"] = max(0.0, 1 - abs(ph - 0.56) / 0.08)
    elif anim == "die":
        k = min(1.0, ph * 1.4); k = k * k * (3 - 2 * k)
        p["rot"] = -90 * k
        p["armF"] = (60 + 70 * k, 30); p["armB"] = (90 + 40 * k, 20)
        p["legF"] = (20 * k, 20); p["legB"] = (-8, 10)
        p["sa"] = 178 + 4 * k          # gậy rơi theo thân, sau xoay nằm ngang trên đất
    elif anim == "dead":
        p["rot"] = -90; p["armF"] = (130, 30); p["armB"] = (125, 15)
        p["legF"] = (20, 20); p["legB"] = (-8, 10); p["sa"] = 182
    return p


# ------------------------------------------------------------------ mặt nghiêng (toàn thân)
def _head_side(ctx, hx, hy, skin, expr, mouth, closed=False):
    br, eo, cv, ex, _, _ = EXPR.get(expr, EXPR["neutral"])
    mo, mw = MOUTH.get(mouth, MOUTH["X"])
    mo = max(mo, ex)
    _circle(ctx, hx - 5, hy + 1, 7, HAIR, outline=False)
    _circle(ctx, hx, hy, 10.5, skin)
    _shade_clip(ctx, lambda: ctx.arc(hx, hy, 10.5, 0, TAU), -3.5, -3, 0.3)
    _circle(ctx, hx - 2, hy + 1, 2.6, shade(skin, 0.85), lw=1)
    _poly(ctx, [(hx + 8, hy - 2), (hx + 13.5, hy + 4), (hx + 8.5, hy + 5)], skin, lw=1.2)
    _poly(ctx, [(hx - 3, hy + 2), (hx + 2, hy + 6), (hx + 9, hy + 9), (hx + 7, hy + 16),
                (hx + 1, hy + 18), (hx - 4, hy + 10)], HAIR, outline=False)
    mx, my = hx + 8.5, hy + 8
    if mo < 0.05:
        _seg(ctx, (mx - 3, my + 0.5 - cv), (mx + 1.5, my), 1.4, (0.35, 0.12, 0.08), outline=False)
    else:
        _ell(ctx, mx - 1, my + 1.5 * mo, 1.2 + 1.6 * mw, 0.6 + 3.0 * mo)
        _c(ctx, MOUTHC); ctx.fill()
        if mouth in ("E", "I", "A", "F"):
            _seg(ctx, (mx - 2.5, my + 0.2), (mx + 0.8, my + 0.2), 1.0, TEETH, outline=False)
    _seg(ctx, (mx - 4, my - 2), (mx + 3, my - 1.5), 2.2, HAIR, outline=False)
    ex_, ey_ = hx + 5.5, hy - 1
    if closed:
        _seg(ctx, (ex_ - 2, ey_), (ex_ + 2, ey_ + 0.5), 1.2, OUTLINE, outline=False)
    else:
        _ell(ctx, ex_, ey_, 2.2, 1.6 * eo); _c(ctx, (0.97, 0.94, 0.88)); ctx.fill()
        _circle(ctx, ex_ + 0.8, ey_, 1.2, (0.05, 0.03, 0.02), outline=False)
    _seg(ctx, (ex_ - 3, ey_ - 3.5 - 1.2 * br), (ex_ + 3.5, ey_ - 3.5 + 1.5 * br), 2.4, HAIR, outline=False)
    _poly(ctx, [(hx - 11, hy - 1), (hx + 9, hy - 4), (hx + 8, hy - 11), (hx - 1, hy - 13.5), (hx - 9, hy - 11)], WRAP, lw=1.5)
    _seg(ctx, (hx - 9, hy - 4), (hx + 8, hy - 7), 1.2, (0.25, 0.22, 0.22), outline=False)
    _seg(ctx, (hx - 10, hy - 3), (hx - 17, hy + 5), 3, WRAP)


# ------------------------------------------------------------------ toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#4E342E"))
    trim = hex2rgb(kit.get("mau_vien", "#FF7043"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    p = _pose(anim, ph)
    if anim == "dead":
        expr = "sad"
    elif anim == "die":
        expr = "fear"
    elif anim == "attack" and expr == "neutral":
        expr = "shout" if 0.3 < ph < 0.62 else "angry"
    lying = p["rot"] < -45
    sw = 58 if lying else 30
    ctx.save(); ctx.translate(-30 if lying else 4, 0); ctx.scale(sw, 6)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore(); _c(ctx, (0, 0, 0), 0.28); ctx.fill()
    S = META["height"]
    ctx.save(); ctx.scale(S, S)
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    ln = p["lean"]
    sh = _pt(hip, 180 + ln, 31)
    head = _pt(sh, 180 + ln, 14)
    pants = shade(cloth, 0.72)

    def leg(lg, col):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _limb(ctx, hip, k, 11, col); _limb(ctx, k, f, 9, mix(col, skin, 0.55))
        _seg(ctx, (k[0] - 5, k[1] + 3), (k[0] + 5, k[1] + 3), 2, trim, outline=False)
        _poly(ctx, [(f[0] - 4, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 4, f[1] + 3)],
              shade(skin, 0.75), lw=1)

    def hand_of(a):
        return _pt(_pt(sh, a[0], 16), a[0] + a[1], 15)

    def arm(a, col):
        e = _pt(sh, a[0], 16); h = hand_of(a)
        _limb(ctx, sh, e, 10, col); _limb(ctx, e, h, 8.5, skin)
        _seg(ctx, mix(e, h, 0.55), mix(e, h, 0.75), 9.5, (0.35, 0.22, 0.12), outline=False)
        _circle(ctx, h[0], h[1], 4.2, skin, lw=1)
        return h

    arm(p["armB"], shade(cloth, 0.7))
    leg(p["legB"], shade(pants, 0.78))
    n = (math.cos(math.radians(ln)), math.sin(math.radians(ln)))
    torso = [(hip[0] - 13 * n[0], hip[1] - 13 * n[1]), (hip[0] + 13 * n[0], hip[1] + 13 * n[1]),
             (sh[0] + 14 * n[0], sh[1] + 14 * n[1]), (sh[0] - 13 * n[0], sh[1] - 13 * n[1])]
    _poly(ctx, torso, cloth)

    def tpath():
        ctx.move_to(*torso[0])
        for q in torso[1:]:
            ctx.line_to(*q)
        ctx.close_path()
    _shade_clip(ctx, tpath, -6, -2, 0.3)
    _seg(ctx, (sh[0] - 6 * n[0], sh[1] - 6 * n[1]), mix(sh, hip, 0.45), 2.5, trim, outline=False)
    _seg(ctx, (sh[0] + 8 * n[0], sh[1] + 8 * n[1]), mix(sh, hip, 0.3), 2, shade(trim, 0.7), outline=False)
    _poly(ctx, [(hip[0] - 14, hip[1] - 3), (hip[0] + 14, hip[1] - 3), (hip[0] + 17, hip[1] + 17), (hip[0] - 17, hip[1] + 17)],
          shade(cloth, 0.88), lw=1.5)
    _seg(ctx, (hip[0] - 14, hip[1] - 2), (hip[0] + 14, hip[1] - 2), 5, SASH)
    _seg(ctx, (hip[0] - 8, hip[1]), (hip[0] - 12, hip[1] + 15), 3, SASH)
    leg(p["legF"], pants)
    _seg(ctx, sh, mix(sh, head, 0.55), 9, skin)
    _head_side(ctx, head[0], head[1], skin, expr, mouth, closed=(anim == "dead"))
    a, b = _staff(ctx, hand_of(p["armF"]), p["sa"], p["back"], p["front"])
    arm(p["armF"], cloth)
    if p["dust"] > 0:
        for i in range(5):
            r = (4 + i * 2.5) * p["dust"]
            _circle(ctx, b[0] - 12 + i * 6, -3 - (i % 2) * 4, r, (0.72, 0.64, 0.50), outline=False)
    ctx.restore()


# ------------------------------------------------------------------ miệng cận cảnh
def _bust_mouth(ctx, skin, mouth, expr, mo, mw, cv, mx, my):
    lip = shade(skin, 0.62)
    if mouth == "U":                                      # chu môi tròn nhỏ
        _ell(ctx, mx + 1, my + 1, 4.6, 4.2); _c(ctx, lip); ctx.fill_preserve()
        ctx.set_line_width(1.5); _c(ctx, OUTLINE); ctx.stroke()
        _ell(ctx, mx + 1, my + 1, 2.0, 2.2); _c(ctx, MOUTHC); ctx.fill()
        return
    if mouth == "O":                                      # tròn dọc
        _ell(ctx, mx + 1, my + 3, 6.5, 7.5); _c(ctx, lip); ctx.fill_preserve()
        ctx.set_line_width(1.5); _c(ctx, OUTLINE); ctx.stroke()
        _ell(ctx, mx + 1, my + 3, 4.3, 5.6); _c(ctx, MOUTHC); ctx.fill()
        _ell(ctx, mx + 1, my + 6.5, 2.8, 1.6); _c(ctx, (0.75, 0.30, 0.30)); ctx.fill()
        return
    w = 9 * mw
    if mo < 0.05:
        ctx.move_to(mx - w, my - 2 * cv); ctx.curve_to(mx - w / 2, my + 2 * cv, mx + w / 2, my + 2 * cv, mx + w, my - 2 * cv)
        ctx.set_line_width(2.4); _c(ctx, (0.30, 0.08, 0.06)); ctx.stroke()
        _seg(ctx, (mx - 3, my + 3.5), (mx + 4, my + 3.5), 2, lip, outline=False)       # môi dưới mím
        return
    h = 2 + 11 * mo
    ctx.move_to(mx - w, my - cv * 2)
    ctx.curve_to(mx - w * 0.6, my - 3, mx + w * 0.6, my - 3, mx + w, my - cv * 2)
    ctx.curve_to(mx + w * 0.7, my + h, mx - w * 0.7, my + h, mx - w, my - cv * 2)
    ctx.close_path()
    _c(ctx, MOUTHC); ctx.fill_preserve(); ctx.set_line_width(1.6); _c(ctx, OUTLINE); ctx.stroke()
    if mouth in ("A", "E", "I", "F") or expr == "shout":
        _poly(ctx, [(mx - w * 0.75, my - 1.8), (mx + w * 0.75, my - 1.8), (mx + w * 0.62, my + 1.4), (mx - w * 0.62, my + 1.4)],
              TEETH, outline=False)
    if mouth in ("E", "I"):                               # hàm dưới lộ răng
        _poly(ctx, [(mx - w * 0.55, my + h * 0.62), (mx + w * 0.55, my + h * 0.62), (mx + w * 0.45, my + h * 0.82), (mx - w * 0.45, my + h * 0.82)],
              TEETH, outline=False)
    if mouth == "A" or expr == "shout":
        _ell(ctx, mx, my + h * 0.6, w * 0.45, h * 0.2); _c(ctx, (0.75, 0.30, 0.30)); ctx.fill()
    if mouth == "F":                                      # răng trên cắn môi dưới
        _seg(ctx, (mx - w * 0.7, my + 2.5), (mx + w * 0.7, my + 2.5), 3.5, lip, outline=False)


# ------------------------------------------------------------------ cận cảnh
def _bust(ctx, kit, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#4E342E"))
    trim = hex2rgb(kit.get("mau_vien", "#FF7043"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    br, eo, cv, ex, tilt, nod = EXPR.get(expr, EXPR["neutral"])
    mo, mw = MOUTH.get(mouth, MOUTH["X"])
    mo = max(mo, ex)
    breath = math.sin(TAU * ph)
    if expr == "shout":
        tilt += 2 * breath
    sy = -1.2 * breath
    # thân: vai tròn, ngực rộng
    def bpath():
        ctx.move_to(-80, 70); ctx.line_to(80, 70); ctx.line_to(78, 8 + sy)
        ctx.curve_to(78, -18 + sy, 62, -30 + sy, 40, -31 + sy)
        ctx.line_to(-40, -31 + sy)
        ctx.curve_to(-62, -30 + sy, -78, -18 + sy, -78, 8 + sy)
        ctx.close_path()
    bpath(); _c(ctx, cloth); ctx.fill_preserve(); ctx.set_line_width(2.5); _c(ctx, OUTLINE); ctx.stroke()
    _shade_clip(ctx, bpath, -18, -6, 0.32)
    _shade_clip(ctx, bpath, 4, 4, 0.18, LIGHT)            # viền sáng vai trái
    for x in (-30, 30, 54):
        _seg(ctx, (x, 10), (x + 4, 60), 1.4, shade(cloth, 0.75), outline=False)
    # cổ + bóng dưới cằm
    _poly(ctx, [(-15, -30 + sy), (15, -30 + sy), (17, -48), (-17, -48)], skin, lw=2)
    _poly(ctx, [(-15, -38), (17, -42), (17, -48), (-17, -48)], shade(skin, 0.7), outline=False)
    _poly(ctx, [(-26, -30 + sy), (-14, -30 + sy), (14, 30), (4, 38)], shade(cloth, 1.15), lw=1.5)
    _seg(ctx, (-14, -30 + sy), (14, 30), 4, trim)
    _seg(ctx, (24, -30 + sy), (0, 8), 4, shade(trim, 0.75))
    _poly(ctx, [(-80, 48), (80, 48), (80, 64), (-80, 64)], SASH, lw=2)
    # cánh tay trái co lên nắm gậy trước ngực
    _limb(ctx, (-66, -10 + sy), (-62, 36), 22, shade(cloth, 0.92))
    _limb(ctx, (-62, 36), (-46, 12), 15, skin)
    _seg(ctx, (-58, 31), (-52, 22), 16, (0.35, 0.22, 0.12), outline=False)    # bao cổ tay
    _staff(ctx, (-44, 8), 200, 50, 108)
    _ell(ctx, -44, 8, 11, 9.5); _c(ctx, skin); ctx.fill_preserve(); ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    for k in range(3):
        _seg(ctx, (-37, 1 + k * 5), (-50, 2 + k * 5), 1.2, shade(skin, 0.6), outline=False)
    _seg(ctx, (-50, 1), (-40, -2), 2.5, mix(skin, LIGHT, 0.3), outline=False)
    # ---- đầu
    ctx.save()
    ctx.translate(0, -62 + nod + 0.6 * breath)
    ctx.rotate(math.radians(tilt))
    W, H = 25, 29
    _ell(ctx, -21, 4, 7, 9); _c(ctx, skin); ctx.fill_preserve(); ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    _ell(ctx, -21, 5, 3, 5); _c(ctx, shade(skin, 0.7)); ctx.fill()
    _ell(ctx, 0, 0, W, H); _c(ctx, skin); ctx.fill_preserve(); ctx.set_line_width(2.5); _c(ctx, OUTLINE); ctx.stroke()
    _shade_clip(ctx, lambda: _ell(ctx, 0, 0, W, H), -9, -5, 0.28)
    _ell(ctx, -8, 4, 6, 3.5); _c(ctx, mix(skin, LIGHT, 0.25), 0.8); ctx.fill()           # gò má sáng
    _ell(ctx, 16, 6, 5, 3); _c(ctx, (0.75, 0.30, 0.25), 0.25); ctx.fill()
    # râu quai nón rậm + ánh sáng râu
    _poly(ctx, [(-24, 0), (-20, 18), (-8, 30), (6, 34), (20, 26), (25, 8), (22, 2), (18, 18),
                (8, 24), (-4, 24), (-14, 16), (-19, 2)], HAIR, lw=1.5)
    _seg(ctx, (-19, 12), (-8, 25), 1.5, (0.28, 0.22, 0.18), outline=False)
    mx, my = 4, 17
    _bust_mouth(ctx, skin, mouth, expr, mo, mw, cv, mx, my)
    sag = 2 * max(0, -cv)
    ctx.move_to(mx - 12, my - 1 + sag); ctx.curve_to(mx - 6, my - 7, mx + 6, my - 7, mx + 13, my - 1 + sag)
    ctx.set_line_width(4); _c(ctx, HAIR); ctx.stroke()
    # mũi to
    ctx.move_to(4, -6); ctx.curve_to(10, 2, 13, 6, 9, 8); ctx.curve_to(5, 9, 1, 8, 0, 6)
    ctx.set_line_width(2); _c(ctx, shade(skin, 0.6)); ctx.stroke()
    _circle(ctx, 3, 4, 2.5, mix(skin, LIGHT, 0.3), outline=False)
    # mắt
    blink = (ph % 1.0) > 0.95
    for x0, sc in ((-9, 0.85), (13, 1.0)):
        ey = -6
        if blink:
            _seg(ctx, (x0 - 5 * sc, ey), (x0 + 5 * sc, ey), 1.6, OUTLINE, outline=False)
        else:
            _ell(ctx, x0, ey, 5.6 * sc, 3.6 * eo); _c(ctx, (0.97, 0.94, 0.88)); ctx.fill_preserve()
            ctx.set_line_width(1.4); _c(ctx, OUTLINE); ctx.stroke()
            pr = 2.6 if expr != "fear" else 1.6
            _circle(ctx, x0 + 1.2, ey, pr, (0.12, 0.07, 0.04), outline=False)
            _circle(ctx, x0 + 0.4, ey - 1, 0.8, (1, 1, 1), outline=False)
            _seg(ctx, (x0 - 5 * sc, ey - 3.2 * eo), (x0 + 5 * sc, ey - 3.2 * eo), 1.6, OUTLINE, outline=False)  # mí trên
            if expr == "smile":
                _seg(ctx, (x0 - 4, ey + 4), (x0 + 4, ey + 4), 1.2, shade(skin, 0.65), outline=False)
        inner = x0 + (4 if x0 < 0 else -4) * sc
        outer = x0 + (-6 if x0 < 0 else 7) * sc
        _poly(ctx, [(outer, -13 - 1.5 * br), (inner, -12 + 3.5 * br), (inner, -15 + 3.5 * br), (outer, -16.5 - 1.5 * br)],
              HAIR, outline=False)
    if br > 0.5:
        _seg(ctx, (2, -16), (2, -11), 1.2, shade(skin, 0.65), outline=False)
    if expr == "sad":
        _seg(ctx, (-6, -20), (10, -20), 1, shade(skin, 0.7), outline=False)
    # khăn đen chít đầu
    _poly(ctx, [(-27, -4), (-24, -22), (-10, -32), (8, -33), (22, -25), (27, -8), (16, -15), (-2, -18), (-18, -13)],
          WRAP, lw=2)
    _seg(ctx, (-20, -12), (22, -20), 1.5, (0.26, 0.23, 0.23), outline=False)
    _seg(ctx, (-14, -27), (4, -30), 2, (0.3, 0.28, 0.28), outline=False)
    _seg(ctx, (-22, -18), (-34, -5), 6, WRAP)
    _seg(ctx, (-24, -16), (-38, 0), 4, WRAP)
    if expr in ("fear", "sad"):
        _circle(ctx, 22, -14, 2, (0.75, 0.88, 0.95), outline=False)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 đơn vị = 1,8 m.
       anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
       view="bust": cận cảnh nửa người, gốc giữa ngực.
       expr: neutral | angry | determined | sad | shout | smile | fear
       mouth: X (m,b,p) | A (a,ă,â) | E (e,ê) | I (i,y) | O (o,ô,ơ) | U (u,ư) | F (ph,v)."""
    ph = (ph or 0.0) % 1.0
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in MOUTH:
        mouth = "X"
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
