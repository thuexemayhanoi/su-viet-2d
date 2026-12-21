# -*- coding: utf-8 -*-
"""NV060 - Thái hậu Dương Vân Nga (Đại Cồ Việt, 979–980). Áo phượng vàng, búi tóc cài trâm phượng, nét quyết đoán."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV060", "ten": "Thái hậu Dương Vân Nga", "height": 0.95}

TAU = math.tau
GOLD = hex2rgb("#D4AC0D")
GOLD_DK = shade(GOLD, 0.68)
GOLD_LT = mix(GOLD, (1.0, 0.97, 0.8), 0.45)
RED = (0.62, 0.12, 0.10)
RED_DK = shade(RED, 0.7)
HAIR = (0.07, 0.05, 0.05)
METAL = (0.95, 0.78, 0.25)
LIPS = (0.70, 0.22, 0.20)
TRIM = hex2rgb("#FFE082")


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell_path(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=0.6, a=1.0):
    _ell_path(ctx, x, y, rx, ry)
    _c(ctx, rgb, a)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _shaded_poly(ctx, pts, base, dark, split_x, lw=1.6, hl=None, rim=None):
    _path(ctx, pts); _c(ctx, base); ctx.fill()
    ctx.save(); _path(ctx, pts); ctx.clip()
    ctx.rectangle(split_x - 400, -400, 400, 800); _c(ctx, dark, 0.55); ctx.fill()
    if hl:
        ctx.rectangle(hl[0], -400, hl[1], 800); _c(ctx, GOLD_LT, 0.45); ctx.fill()
    if rim:
        _path(ctx, [(x - rim, y) for x, y in pts]); ctx.rectangle(-400, -400, 800, 800)
        ctx.set_fill_rule(1); _c(ctx, (1, 0.97, 0.85), 0.5); ctx.fill(); ctx.set_fill_rule(0)
    ctx.restore()
    _path(ctx, pts); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _phoenix(ctx, x, y, s, col, lw=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_line_cap(1); ctx.set_line_width(lw); _c(ctx, col)
    ctx.move_to(6, -6); ctx.curve_to(3, -9, -1, -6, 1, -2); ctx.curve_to(3, 2, -2, 5, -6, 4); ctx.stroke()
    ctx.move_to(1, -2); ctx.curve_to(4, -4, 8, -1, 7, 3); ctx.stroke()
    for k in range(3):
        ctx.move_to(-6, 4); ctx.curve_to(-10, 6 + k * 2, -12, 2 + k * 4, -15 + k, 8 + k * 3); ctx.stroke()
    ctx.arc(6.3, -6.2, 0.9, 0, TAU); ctx.fill()
    ctx.restore()


# ---------------------------------------------------------------- mặt
BROW = {"neutral": (0, 0), "angry": (1.5, 0.3), "determined": (0.8, 0.0), "sad": (-1.3, -0.3),
        "shout": (1.1, -0.4), "smile": (-0.2, -0.6), "fear": (-1.2, -1.2)}
LID = {"neutral": 0.6, "angry": 0.0, "determined": 0.25, "sad": 0.3, "shout": 0.35, "smile": 0.5, "fear": 1.0}
MOUTH = {"X": (4.0, 0.0), "A": (4.2, 4.6), "E": (5.8, 2.3), "I": (6.2, 1.2),
         "O": (3.2, 3.8), "U": (2.2, 2.2), "F": (4.4, 0.8)}
CURVE = {"smile": 1.3, "sad": -1.1, "angry": -0.7, "determined": -0.3, "fear": -0.5, "shout": 0.0, "neutral": 0.15}


def _eye(ctx, x, y, sx, expr, lw):
    rx, ry = 1.75 * sx, (1.5 if expr == "fear" else 1.15)
    if expr == "smile":
        ctx.set_line_width(lw * 1.5); _c(ctx, HAIR)
        ctx.move_to(x - rx, y + 0.3); ctx.curve_to(x - rx * 0.4, y - 1.1, x + rx * 0.4, y - 1.1, x + rx, y + 0.2)
        ctx.line_to(x + rx + 0.7 * sx, y - 0.5); ctx.stroke()
        return
    _ell(ctx, x, y, rx, ry, (0.97, 0.95, 0.9), outline=False)
    ctx.save(); _ell_path(ctx, x, y, rx, ry); ctx.clip()
    ir = 0.5 if expr == "fear" else 0.9
    dx = -0.1 if expr in ("sad", "fear") else 0.45
    _circle(ctx, x + dx * sx, y + (0.3 if expr == "sad" else 0.1), ir, (0.12, 0.07, 0.05), outline=False)
    _circle(ctx, x + (dx + 0.25) * sx, y - 0.25, 0.28, (1, 1, 1), outline=False)
    lid = LID.get(expr, 0.6)
    top = y - ry + (1 - lid) * ry * 1.1
    tilt = -0.6 if expr == "sad" else (0.6 if expr in ("angry", "determined") else 0)
    _c(ctx, (0.3, 0.2, 0.15), 0.3); ctx.rectangle(x - rx, top, 2 * rx, 0.5); ctx.fill()
    ctx.move_to(x - rx - 1, y - ry - 2); ctx.line_to(x + rx + 1, y - ry - 2)
    ctx.line_to(x + rx + 1, top - tilt); ctx.line_to(x - rx - 1, top + tilt); ctx.close_path()
    _c(ctx, (0.80, 0.58, 0.42)); ctx.fill()
    ctx.restore()
    ctx.set_line_width(lw * 1.5); _c(ctx, HAIR)
    ctx.move_to(x - rx, top + tilt + 0.1); ctx.line_to(x + rx, top - tilt)
    ctx.line_to(x + rx + 0.8 * sx, top - tilt - 0.6); ctx.stroke()


def _mouth(ctx, mx, my, mouth, expr, lw):
    w, o = MOUTH.get(mouth, MOUTH["X"])
    if expr == "shout":
        o = max(o, 2.4) * 1.4 + 0.6; w *= 1.15
    elif expr == "fear":
        o = o * 1.2 + 0.6; w *= 0.9
    c = CURVE.get(expr, 0.0)
    l, r = (mx - w / 2, my - c), (mx + w / 2, my - c * 0.8)
    if o < 0.3:
        ctx.set_line_width(lw * 1.8); _c(ctx, shade(LIPS, 0.6))
        ctx.move_to(*l); ctx.curve_to(mx - w / 4, my + c * 0.3, mx + w / 4, my + c * 0.3, *r); ctx.stroke()
        _ell(ctx, mx + 0.2, my + 1.1, w * 0.3, 0.6, LIPS, outline=False, a=0.85)
        return

    def mpath():
        ctx.move_to(*l)
        ctx.curve_to(mx - w / 4, my - o * 0.4, mx + w / 4, my - o * 0.4, *r)
        ctx.curve_to(mx + w / 3, my + o, mx - w / 3, my + o, *l); ctx.close_path()
    if mouth in ("O", "U"):
        _ell(ctx, mx, my + o * 0.3, w * 0.62 + 1.3, o * 0.7 + 1.3, LIPS, lw=lw * 0.8)
    mpath(); _c(ctx, (0.28, 0.06, 0.06)); ctx.fill()
    ctx.save(); mpath(); ctx.clip()
    if mouth in ("A", "E", "I", "F") or expr == "shout":
        ctx.rectangle(mx - w, my - o, 2 * w, 0.5 + o * 0.3); _c(ctx, (0.96, 0.94, 0.88)); ctx.fill()
    if mouth in ("A", "O") or expr == "shout":
        _ell(ctx, mx, my + o * 0.8, w * 0.3, o * 0.35, (0.80, 0.32, 0.32), outline=False)
    ctx.restore()
    mpath(); ctx.set_line_width(lw * 1.4); _c(ctx, shade(LIPS, 0.75)); ctx.stroke()
    if mouth == "F":
        _ell(ctx, mx, my + o + 0.2, w * 0.45, 0.6, LIPS, outline=False)


def _head(ctx, kit, expr="neutral", mouth="X", ph=0.0, lw=0.6):
    skin = mix(hex2rgb(kit.get("mau_da", "#C68E5A")), (1.0, 0.88, 0.78), 0.28)
    skin_dk = shade(skin, 0.78)
    sw = 1.2 * math.sin(TAU * ph)
    _poly(ctx, [(-9.5, -2), (-6, 10), (-1, 8), (-2, 0)], HAIR, lw=lw)
    _ell(ctx, -1.6, -0.8, 9.8, 10.4, HAIR, lw=lw)
    _ell(ctx, -2.5, -11.5, 6.8, 4.8, HAIR, lw=lw)
    _ell(ctx, -0.5, -15.2, 4.2, 3.4, HAIR, lw=lw)
    ctx.set_line_width(lw * 0.8); _c(ctx, (0.3, 0.25, 0.25))
    ctx.arc(-2.5, -11.5, 3.5, math.pi * 1.1, math.pi * 1.8); ctx.stroke()
    _seg(ctx, (-8, -10), (3, -15.5), 0.9, METAL, outline=False)
    for i, x0 in enumerate((-7.5, -5.0)):
        tip = (x0 + sw * 0.6, -5.5 + i * 0.8)
        _seg(ctx, (x0, -10.5), tip, 0.35, METAL, outline=False)
        _circle(ctx, tip[0], tip[1], 0.75, (0.85, 0.15, 0.12), lw=0.3)
    _poly(ctx, [(0.5, -17.2), (4.8, -20.5), (3.2, -16.8), (7.2, -17.6), (3.0, -14.2)], METAL, lw=lw * 0.8)
    _circle(ctx, 2.2, -16.4, 0.9, RED, lw=0.3)
    _ell(ctx, -2.6, 1.6, 1.6, 2.4, skin_dk, lw=lw)
    _circle(ctx, -2.6, 4.9, 0.9, METAL, lw=0.3)
    fx, fy, rx, ry = 1.6, 0.9, 8.6, 9.9
    _ell_path(ctx, fx, fy, rx, ry); _c(ctx, skin); ctx.fill()
    ctx.save(); _ell_path(ctx, fx, fy, rx, ry); ctx.clip()
    # terminator rõ: nửa sau mặt tối
    ctx.move_to(-10, -12); ctx.curve_to(-1, -6, -2, 6, 3, 12); ctx.line_to(-10, 12); ctx.close_path()
    _c(ctx, skin_dk, 0.8); ctx.fill()
    _ell(ctx, 6.0, -2.5, 3.0, 4.0, (1, 0.95, 0.88), outline=False, a=0.35)
    blush = {"smile": 0.6, "angry": 0.55, "shout": 0.55, "fear": 0.1, "sad": 0.2}.get(expr, 0.35)
    cy = 3.4 if expr == "smile" else 4.2
    _ell(ctx, 6.5, cy, 2.0, 1.2, (0.92, 0.42, 0.38), outline=False, a=blush)
    _ell(ctx, 1.0, 10.5, 7, 2.2, skin_dk, outline=False, a=0.5)
    _ell(ctx, 7.2, 3.6, 1.2, 0.6, skin_dk, outline=False, a=0.7)   # bóng mũi đổ
    if expr == "fear":
        _ell(ctx, 3, 2, 9, 9, (0.75, 0.8, 0.85), outline=False, a=0.18)
    ctx.restore()
    _ell_path(ctx, fx, fy, rx, ry); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    _poly(ctx, [(-7.2, 3), (-7.6, -5), (-1, -10), (6.5, -9), (9.3, -5.2), (5.6, -6.4), (1.5, -6.9),
                (-2.5, -5.2), (-4.6, -1)], HAIR, lw=lw)
    ctx.set_line_width(lw * 1.5); _c(ctx, METAL)
    ctx.move_to(-6.5, -6.2); ctx.curve_to(-2, -9.6, 4, -9.8, 8.0, -7.2); ctx.stroke()
    _circle(ctx, 3.0, -9.3, 0.8, RED, lw=0.3)
    din, dup = BROW.get(expr, (0, 0))
    # mi, mày: nét có trần theo cỡ mặt, mày nâng ở toàn thân (lw 1,1) — nét cũ làm mi và mày dính thành
    # dải đen như đeo kính (21/12, rà sau P05)
    lf = min(lw, 0.6)
    if lw > 0.8:
        dup -= 0.5
    ctx.set_line_width(lf * 1.9); ctx.set_line_cap(1); _c(ctx, HAIR)
    # lông mày: nét gần thẳng, đầu trong hạ khi giận, nâng khi buồn
    ctx.move_to(3.2, -3.8 + dup + din); ctx.line_to(5.2, -4.5 + dup); ctx.line_to(7.0, -4.1 + dup - din * 0.2); ctx.stroke()
    ctx.move_to(-1.8, -4.0 + dup - din * 0.2); ctx.line_to(-0.2, -4.4 + dup); ctx.line_to(1.2, -3.8 + dup + din); ctx.stroke()
    _eye(ctx, 4.9, -0.6, 1.0, expr, lf)
    _eye(ctx, -0.1, -0.7, 0.78, expr, lf)
    ctx.set_line_width(lw * 1.2); _c(ctx, shade(skin, 0.55))
    ctx.move_to(7.6, -0.6); ctx.curve_to(9.0, 1.5, 9.8, 2.8, 8.0, 3.5); ctx.stroke()
    ctx.set_line_width(lw * 0.8); _c(ctx, shade(skin, 0.62))
    if expr in ("determined", "angry", "shout"):
        ctx.move_to(2.2, -3.6); ctx.line_to(2.4, -2.2); ctx.stroke()
    if expr in ("smile", "shout"):
        ctx.move_to(8.6, 4.0); ctx.curve_to(9.2, 5.5, 9.0, 6.5, 8.6, 7.4); ctx.stroke()
    if expr in ("sad", "fear"):
        ctx.move_to(1.5, -5.6); ctx.line_to(3.0, -5.2); ctx.stroke()
    _mouth(ctx, 5.8, 6.4, mouth, expr, lw)


# ---------------------------------------------------------------- tư thế
def _pose(anim, ph):
    s = math.sin(TAU * ph)
    p = dict(bob=0.6 * s, lean=0.0, stride=0.0, armF=(25, 70), armB=(20, 80), rot=0.0, sway=0.6 * s, nod=0.0, lift=0.0)
    if anim == "walk":
        p.update(bob=1.6 * abs(s), lean=4, stride=11 * s, armF=(18 - 22 * s, 40), armB=(18 + 22 * s, 45), sway=4 * s)
    elif anim == "run":
        p.update(bob=3.2 * abs(s), lean=12, stride=16 * s, armF=(45 - 30 * s, 80), armB=(35 + 30 * s, 85), sway=7 * s)
    elif anim == "attack":
        k = min(1.0, ph / 0.35); k = k * k * (3 - 2 * k)
        if ph > 0.8:
            k *= 1 - (ph - 0.8) / 0.2 * 0.4
        p.update(lean=5 * k, stride=6 * k, armF=(25 + 70 * k, 70 - 65 * k), armB=(20, 80), sway=2 * k, nod=-4 * k)
    elif anim in ("die", "dead"):
        t = 1.0 if anim == "dead" else min(1.0, ph * 1.3)
        e = t * t * (3 - 2 * t)
        p.update(rot=-90 * e, armF=(25 + 40 * t, 20 + 40 * t), armB=(40 + 30 * t, 10), bob=0,
                 sway=-3 * t, nod=8 * t, lean=-4 * t, lift=13 * e)
    return p


def _arm(ctx, sh, a, sleeve, skin, wide=True):
    e = _pt(sh, a[0], 14)
    h = _pt(e, a[0] + a[1], 12)
    _seg(ctx, sh, e, 8, sleeve)
    d = (h[0] - e[0], h[1] - e[1]); L = math.hypot(*d) or 1.0
    n = (-d[1] / L, d[0] / L)
    cuff = (e[0] + d[0] * 0.85, e[1] + d[1] * 0.85)
    pts = [(e[0] + n[0] * 4, e[1] + n[1] * 4), (cuff[0] + n[0] * 7, cuff[1] + n[1] * 7),
           (cuff[0] + 3, cuff[1] + (12 if wide else 5)), (cuff[0] - n[0] * 7, cuff[1] - n[1] * 7),
           (e[0] - n[0] * 4, e[1] - n[1] * 4)]
    _poly(ctx, pts, sleeve, lw=1.4)
    _seg(ctx, pts[1], pts[3], 2.2, TRIM, outline=False)
    _circle(ctx, h[0], h[1], 3.0, skin, lw=1)
    return h


def _full(ctx, kit, anim, ph, expr, mouth):
    p = _pose(anim, ph)
    skin = mix(hex2rgb(kit.get("mau_da", "#C68E5A")), (1.0, 0.88, 0.78), 0.28)
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    rot = p["rot"]
    f = abs(rot) / 90
    _ell(ctx, -f * 42 - 3, 0, 16 + 42 * f, 4.5, (0, 0, 0), outline=False, a=0.22)
    _ell(ctx, -f * 42 - 2, 0, 9 + 34 * f, 2.2, (0, 0, 0), outline=False, a=0.3)
    ctx.save()
    ctx.scale(0.95, 0.95)
    if rot:
        ctx.translate(-8, -p["lift"]); ctx.rotate(math.radians(rot))
    b = p["bob"]; lean = p["lean"]
    hip = (0, -48 - b)
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean + p["nod"], 13)
    st, sy = p["stride"], p["sway"]
    for fx, col in ((-st, (0.30, 0.08, 0.06)), (st, (0.55, 0.12, 0.08))):
        lift = max(0.0, -fx) * 0.3 if anim in ("walk", "run") else 0
        _poly(ctx, [(fx - 3, -2 - lift), (fx + 9, -2.5 - lift), (fx + 10, 0.5 - lift), (fx - 3, 0.5 - lift)], col, lw=1)
    idle = anim == "idle"
    if not idle:
        _arm(ctx, sh, p["armB"], GOLD_DK, shade(skin, 0.8))
    _seg(ctx, (hip[0] - 6, hip[1] + 2), (hip[0] - 12 - sy, hip[1] + 34), 3, RED_DK)
    hemL, hemR = -18 + min(0, st) - sy, 19 + max(0, st) - sy * 0.5
    _shaded_poly(ctx, [(hip[0] - 6, hip[1]), (hip[0] + 9, hip[1]), (hemR + 1, -2), (hemL + 8, -2)],
                 RED, RED_DK, hip[0], lw=1.4)
    robe = [(sh[0] - 10, sh[1] + 1), (sh[0] + 9, sh[1] + 1), (hip[0] + 11, hip[1] + 2), (hemR - 3, -3),
            (hip[0] + 6 + st * 0.3, -2.5), (hip[0] + 2, hip[1] + 18), (hemL + 6, -3), (hemL, -3), (hip[0] - 12, hip[1] + 4)]
    _shaded_poly(ctx, robe, GOLD, GOLD_DK, hip[0] - 3, hl=(hip[0] + 5, 4), rim=1.5)
    _seg(ctx, (hemL, -4), (hemL + 7, -4), 3, trim, outline=False)
    _seg(ctx, (hip[0] + 6 + st * 0.3, -3.5), (hemR - 3, -4), 3, trim, outline=False)
    _seg(ctx, (hip[0] + 2, hip[1] + 18), (hip[0] + 6 + st * 0.3, -3), 2, trim, outline=False)
    nv = (sh[0] + 2, sh[1] + 1)
    _poly(ctx, [(nv[0] - 3, nv[1] - 1), (nv[0] + 6, nv[1] - 1), (nv[0] + 4, nv[1] + 11)], RED, lw=1)
    _seg(ctx, (nv[0] - 4, nv[1]), (hip[0] + 9, hip[1] - 6), 2.4, trim, outline=False)
    _phoenix(ctx, hip[0] - 2, hip[1] - 14, 0.55, shade(RED, 1.1), 1.6)
    _phoenix(ctx, hip[0] - 3, hip[1] + 24, 0.7, shade(GOLD, 0.55), 1.4)
    _poly(ctx, [(hip[0] - 12, hip[1] - 6), (hip[0] + 11, hip[1] - 6), (hip[0] + 11, hip[1] - 1), (hip[0] - 12, hip[1] - 1)], RED, lw=1.2)
    _circle(ctx, hip[0] + 6, hip[1] - 3.5, 2, METAL, lw=0.8)
    _seg(ctx, (hip[0] + 6, hip[1] - 2), (hip[0] + 8 - sy * 0.6, hip[1] + 16), 1.8, RED)
    _seg(ctx, sh, (head[0] - 1, head[1] + 6), 6, shade(skin, 0.85))
    _ell(ctx, sh[0] + 1, sh[1] + 1.5, 6, 2, (0, 0, 0), outline=False, a=0.25)
    ctx.save(); ctx.translate(head[0], head[1] - 1); ctx.rotate(math.radians(p["nod"] * 0.6)); ctx.scale(1.18, 1.18)
    _head(ctx, kit, expr, mouth, ph, lw=1.1)
    ctx.restore()
    if idle:
        c = (hip[0] + 7, hip[1] - 12)
        _seg(ctx, sh, (c[0] - 4, c[1] - 6), 8, GOLD_DK)
        _poly(ctx, [(c[0] - 9, c[1] - 7), (c[0] + 8, c[1] - 8), (c[0] + 10, c[1] + 8), (c[0] - 7, c[1] + 12)], GOLD, lw=1.4)
        _seg(ctx, (c[0] + 8, c[1] - 7), (c[0] + 10, c[1] + 7), 2.2, TRIM, outline=False)
        _circle(ctx, c[0] + 11, c[1], 2.6, skin, lw=1)
    else:
        h = _arm(ctx, sh, p["armF"], GOLD, skin)
        if anim == "attack" and ph < 0.85:
            _seg(ctx, h, (h[0] + 5, h[1] - 0.5), 1.6, skin)
    ctx.restore()


def _bust(ctx, kit, anim, ph, expr, mouth):
    skin = mix(hex2rgb(kit.get("mau_da", "#C68E5A")), (1.0, 0.88, 0.78), 0.28)
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    b = 0.8 * math.sin(TAU * ph)
    tilt = {"angry": 4, "determined": 3, "shout": 6, "sad": -6, "fear": -8, "smile": 2}.get(expr, 0)
    # cổ thuôn, nằm gọn trong cổ áo
    neck = [(0, -32 + b), (10, -32 + b), (12, -13), (-2, -13)]
    _shaded_poly(ctx, neck, skin, shade(skin, 0.7), 4, lw=1.2)
    ctx.save(); _path(ctx, neck); ctx.clip()
    _ell(ctx, 6, -29 + b, 9, 4, shade(skin, 0.55), outline=False, a=0.7)   # bóng cằm ôm tròn
    ctx.restore()
    body = [(-38, 44), (-36, 4), (-24, -10 + b), (-6, -15 + b), (14, -15 + b), (26, -9 + b), (36, 6), (38, 44)]
    _shaded_poly(ctx, body, GOLD, GOLD_DK, -6, lw=1.8, hl=(22, 10), rim=2.5)
    _poly(ctx, [(-3, -15 + b), (13, -15 + b), (4, 10)], RED, lw=1.2)
    _ell(ctx, 4, -12 + b, 12, 3.5, (0, 0, 0), outline=False, a=0.22)
    _seg(ctx, (-5, -15 + b), (18, 30), 5, trim)
    _seg(ctx, (14, -15 + b), (5, 8), 4, trim)
    _phoenix(ctx, -20, 16, 1.0, shade(GOLD, 0.5), 1.4)
    _phoenix(ctx, 26, 24, 0.7, shade(RED, 1.1), 1.3)
    ctx.set_line_width(1.2); _c(ctx, GOLD_DK)
    ctx.move_to(-28, 0); ctx.curve_to(-30, 16, -28, 30, -30, 44); ctx.stroke()
    ctx.save(); ctx.translate(4, -44 + b); ctx.rotate(math.radians(tilt * 0.5)); ctx.scale(2.4, 2.4)
    _head(ctx, kit, expr, mouth, ph, lw=0.55)
    ctx.restore()
    if expr in ("shout", "determined", "angry") or anim == "attack":
        k = 0.5 + 0.5 * math.sin(TAU * ph) if anim != "attack" else 1.0
        shp, el = (24, 4), (30, 30)
        hx, hy = 48 + 4 * k, 14 - 8 * k
        _seg(ctx, shp, el, 13, GOLD)
        d = (hx - el[0], hy - el[1]); L = math.hypot(*d) or 1.0; n = (-d[1] / L, d[0] / L)
        cf = (el[0] + d[0] * 0.78, el[1] + d[1] * 0.78)
        sl = [(el[0] + n[0] * 6.5, el[1] + n[1] * 6.5), (cf[0] + n[0] * 8, cf[1] + n[1] * 8),
              (cf[0] - n[0] * 8, cf[1] - n[1] * 8), (el[0] - n[0] * 6.5, el[1] - n[1] * 6.5)]
        _shaded_poly(ctx, sl, GOLD, GOLD_DK, el[0] - 2, lw=1.5)
        _seg(ctx, sl[1], sl[2], 3, trim, outline=False)
        _circle(ctx, hx, hy, 4.2, skin, lw=1.2)
        _seg(ctx, (hx + 2, hy - 1), (hx + 10, hy - 3), 2.2, skin)
        _seg(ctx, (hx + 1, hy + 2), (hx + 3, hy + 3), 2, shade(skin, 0.8), outline=False)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 đơn vị = 1,8 m.
       view="bust": nửa người, gốc giữa ngực, đầu cao ~60 đơn vị."""
    kit = kit or {}
    ph = ph % 1.0
    if expr not in BROW:
        expr = "neutral"
    if mouth not in MOUTH:
        mouth = "X"
    if anim in ("die", "dead") and expr == "neutral":
        expr = "sad"
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, anim, ph, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
