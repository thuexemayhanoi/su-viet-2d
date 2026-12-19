# -*- coding: utf-8 -*-
"""NV137 – Nguyễn Trãi (Quân sư Lam Sơn, 1416–1418).
Áo giao lĩnh lam ngọc, khăn vấn đen, râu thưa, quạt giấy, tráp thư sơn son; 'attack' = giương bút thảo hịch.
Nguồn sáng chính phía trước-trên (bên phải); mặt sau đổ khối; bóng dưới chân lệch trái."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE
from engine.rig import pose as rig_pose

TAU = math.tau
META = {"id": "NV137", "ten": "Nguyễn Trãi", "height": 1.0}

ROBE = hex2rgb("#117A65")
INNER = (0.93, 0.90, 0.80)
KHAN = (0.08, 0.07, 0.07)
HAIR = (0.12, 0.10, 0.09)
SHOE = (0.10, 0.08, 0.07)
TROUSER = (0.86, 0.83, 0.74)
LACQ = (0.55, 0.12, 0.08)
PAPER = (0.95, 0.91, 0.78)
INK = (0.15, 0.13, 0.12)
LIP = (0.32, 0.07, 0.06)
RIM = (1.0, 0.93, 0.75)


def _sh(rgb, k):
    return tuple(max(0.0, min(1.0, c * k)) for c in rgb)


def _src(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _grad(rgb, x0, x1, dark=0.68, hi=1.12):
    g = cairo.LinearGradient(x0, 0, x1, 0)
    g.add_color_stop_rgb(0.0, *_sh(rgb, dark))
    g.add_color_stop_rgb(0.55, *rgb)
    g.add_color_stop_rgb(1.0, *_sh(rgb, hi))
    return g


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _gpoly(ctx, pts, rgb, lw=2.0, dark=0.68, hi=1.12):
    xs = [p[0] for p in pts]
    _path(ctx, pts)
    ctx.set_source(_grad(rgb, min(xs), max(xs), dark, hi))
    ctx.fill_preserve()
    ctx.set_line_width(lw); _src(ctx, OUTLINE); ctx.stroke()


def _ell(ctx, x, y, rx, ry, rgb=None, src=None, lw=1.5, outline=True, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    if src is not None:
        ctx.set_source(src)
    else:
        _src(ctx, rgb, a)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _src(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


# ------------------------------------------------------------ đạo cụ
def _fan(ctx, x, y, ang, r=16, open_=1.0):
    a0 = math.radians(ang - 55 * open_); a1 = math.radians(ang + 55 * open_)
    pts = [(x, y)] + [(x + r * math.sin(a0 + (a1 - a0) * i / 8), y + r * math.cos(a0 + (a1 - a0) * i / 8)) for i in range(9)]
    _gpoly(ctx, pts, PAPER, lw=1.3, dark=0.8, hi=1.05)
    for i in range(1, 8):
        a = a0 + (a1 - a0) * i / 8
        ctx.move_to(x + 0.3 * r * math.sin(a), y + 0.3 * r * math.cos(a))
        ctx.line_to(x + r * math.sin(a), y + r * math.cos(a))
    ctx.set_line_width(0.5); _src(ctx, (0.55, 0.42, 0.25)); ctx.stroke()
    _circle(ctx, x, y, max(1.2, r * 0.08), (0.45, 0.30, 0.15), lw=0.8)


def _brush(ctx, hand, ang, L=20):
    a = math.radians(ang)
    tip = (hand[0] + L * math.sin(a), hand[1] + L * math.cos(a))
    _seg(ctx, (hand[0] - 6 * math.sin(a), hand[1] - 6 * math.cos(a)), tip, 2.2, (0.55, 0.40, 0.18))
    _seg(ctx, tip, (tip[0] + 4 * math.sin(a), tip[1] + 4 * math.cos(a)), 3, INK)


def _trap(ctx, x, y, w=20, h=11):
    _gpoly(ctx, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], LACQ, lw=1.5)
    _poly(ctx, [(x - 1, y - 3), (x + w + 1, y - 3), (x + w, y + 1), (x, y + 1)], _sh(LACQ, 0.8), lw=1.2)
    _seg(ctx, (x + 2, y + h * 0.55), (x + w - 2, y + h * 0.55), 1, hex2rgb("#FFE082"), outline=False)


# ------------------------------------------------------------ đầu (bán kính ~10)
# (rộng, mở): A há hàm, O tròn, U chu nhỏ, E/I bè ngang, F răng trên cắn môi dưới
MOUTHS = {"X": (4.2, 0.0), "A": (4.8, 6.2), "E": (6.4, 3.0), "I": (6.6, 1.6),
          "O": (3.8, 5.0), "U": (2.6, 3.2), "F": (5.0, 1.3)}


def draw_head(ctx, cx, cy, s, skin, expr="neutral", mouth="X", blink=False, ph=0.0):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    lw = 1.6 / max(1.0, s * 0.6)
    w, h = MOUTHS.get(mouth, MOUTHS["X"])
    if expr == "shout" and mouth == "X":
        w, h = 4.8, 5.6
    if expr == "dead":
        w, h = 2.6, 0.0
    jaw = h * 0.4
    _circle(ctx, -8.5, -6, 4.2, KHAN, lw=lw)
    sway = 1.2 * math.sin(TAU * ph)
    _poly(ctx, [(-10, -4), (-14.5, 5 + sway), (-12, 6 + sway), (-8, -2)], _sh(KHAN, 1.6), lw=lw)
    _ell(ctx, 0, 0, 9.2, 10.6, src=_grad(skin, -9, 10, 0.66, 1.14), lw=lw)
    _poly(ctx, [(5.0, 5), (8.6, 5.8), (6.6, 9.6 + jaw), (2, 10.2 + jaw)], skin, outline=False)
    ctx.move_to(8.4, 5.6); ctx.line_to(6.8, 9.4 + jaw); ctx.line_to(2, 10.4 + jaw)
    ctx.set_line_width(lw); _src(ctx, OUTLINE); ctx.stroke()
    # viền sáng phía nguồn sáng
    ctx.arc(0, 0, 8.2, -0.9, 0.35); ctx.set_line_width(0.9); _src(ctx, RIM, 0.55); ctx.stroke()
    _ell(ctx, -4.5, 3, 3.5, 5, (0.25, 0.10, 0.04), outline=False, a=0.2)
    _ell(ctx, -5.6, 1.2, 1.5, 2.3, _sh(skin, 0.8), lw=lw * 0.6)
    _seg(ctx, (-3.4, -2), (-3.0, 2.6), 1.2, HAIR, outline=False)
    _poly(ctx, [(8.2, -2.5), (11.2, 2.6), (8.4, 3.4)], _sh(skin, 1.06), lw=lw * 0.8)
    _poly(ctx, [(8.6, 2.8), (10.6, 2.6), (8.6, 3.3)], _sh(skin, 0.7), outline=False)
    # khăn vấn
    ctx.move_to(-10, -1); ctx.curve_to(-11, -13, 5, -16, 10, -5.5)
    ctx.line_to(9.6, -4.2); ctx.curve_to(4, -6.4, -4, -6, -8, -1.5); ctx.close_path()
    ctx.set_source(_grad(KHAN, -11, 10, 0.9, 2.6)); ctx.fill_preserve()
    ctx.set_line_width(lw); _src(ctx, OUTLINE); ctx.stroke()
    for k in (0.35, 0.65):
        ctx.move_to(-9 + 2 * k, -3 - 6 * k); ctx.curve_to(-2, -9 - 4 * k, 4, -10 + 3 * k, 8.5, -6 + k)
        ctx.set_line_width(0.6); _src(ctx, (0.3, 0.3, 0.32)); ctx.stroke()
    ctx.move_to(-7, -1.6); ctx.curve_to(-2, -5.6, 5, -5.8, 9.6, -4.2)
    ctx.line_to(9.4, -2.8); ctx.curve_to(4, -4.4, -2, -4.0, -7, 0); ctx.close_path()
    _src(ctx, (0.2, 0.08, 0.02), 0.3); ctx.fill()
    # mắt
    ex, ey = 4.6, -1.2
    eye_h = {"fear": 2.1, "angry": 0.8, "determined": 0.95, "shout": 1.7, "sad": 1.0}.get(expr, 1.3)
    if blink or expr == "dead":
        ctx.move_to(ex - 2.2, ey); ctx.curve_to(ex - 1, ey + 0.9, ex + 1, ey + 0.9, ex + 2.2, ey)
        ctx.set_line_width(1.0); _src(ctx, OUTLINE); ctx.stroke()
    elif expr == "smile":
        ctx.move_to(ex - 2.2, ey + 0.4); ctx.curve_to(ex - 1, ey - 1.3, ex + 1, ey - 1.3, ex + 2.2, ey + 0.4)
        ctx.set_line_width(1.1); _src(ctx, OUTLINE); ctx.stroke()
    else:
        _ell(ctx, ex, ey, 2.3, eye_h, (0.97, 0.95, 0.9), lw=0.7)
        pr = 1.05 if expr != "fear" else 0.7
        _circle(ctx, ex + 0.9, ey + 0.1, min(pr, eye_h), (0.06, 0.04, 0.03), outline=False)
        _circle(ctx, ex + 1.2, ey - 0.3, 0.32, (1, 1, 1), outline=False)
        ctx.move_to(ex - 2.3, ey - 0.3); ctx.curve_to(ex - 1, ey - eye_h - 0.4, ex + 1, ey - eye_h - 0.4, ex + 2.4, ey - 0.2)
        ctx.set_line_width(1.0); _src(ctx, OUTLINE); ctx.stroke()
    # lông mày: (đầu trong, đuôi ngoài) – nghiêng rõ theo cảm xúc
    by = {"angry": (-5.8, -1.8), "determined": (-4.9, -2.9), "sad": (-3.0, -6.2),
          "fear": (-5.6, -6.8), "shout": (-5.6, -2.2), "smile": (-5.0, -5.2)}.get(expr, (-4.4, -4.6))
    ctx.move_to(1.8, by[0]); ctx.curve_to(3.8, by[0] - 0.9, 5.8, by[1] - 0.6, 7.8, by[1])
    ctx.set_line_width(2.1); ctx.set_line_cap(1); _src(ctx, HAIR); ctx.stroke()
    if expr in ("angry", "shout", "determined"):
        _seg(ctx, (7.6, -3.6), (8.2, -1.6), 0.7, _sh(skin, 0.5), outline=False)
        _seg(ctx, (6.6, -4.0), (7.0, -2.2), 0.5, _sh(skin, 0.6), outline=False)
    if expr in ("sad", "fear"):
        _seg(ctx, (7.0, -6.6), (8.2, -5.6), 0.5, _sh(skin, 0.6), outline=False)
    # miệng (hạ thấp, tránh râu mép)
    mx, my = 5.7, 6.6
    if h <= 0.01:
        cv = {"smile": -1.6, "sad": 1.4, "angry": 1.1, "fear": 0.6, "determined": 0.4}.get(expr, 0.0)
        ctx.move_to(mx - w / 2, my + cv * 0.3); ctx.curve_to(mx - w / 4, my - cv * 0.5, mx + w / 4, my - cv * 0.5, mx + w / 2, my + cv)
        ctx.set_line_width(1.3); _src(ctx, LIP); ctx.stroke()
    elif mouth == "F" and expr != "shout":
        _ell(ctx, mx, my + 0.8, w / 2, 1.1, LIP, lw=0.7)
        _seg(ctx, (mx - w / 2 + 0.6, my + 0.2), (mx + w / 2 - 0.6, my + 0.2), 1.3, (0.98, 0.97, 0.92), outline=False)
    else:
        _ell(ctx, mx, my + h / 2 - 0.2, w / 2, h / 2 + 0.2, (0.18, 0.03, 0.03), lw=0.9)
        if mouth in ("A", "E", "I") or expr == "shout":
            _seg(ctx, (mx - w / 2 + 0.7, my + 0.2), (mx + w / 2 - 0.7, my + 0.2), 1.2, (0.98, 0.97, 0.92), outline=False)
        if h > 2.0:
            _ell(ctx, mx, my + h - 0.9, w / 2.6, 0.9, (0.85, 0.38, 0.35), outline=False)
        if mouth in ("O", "U"):
            ctx.arc(mx, my + h / 2 - 0.2, w / 2 + 0.7, 0, TAU)
            ctx.set_line_width(0.9); _src(ctx, LIP); ctx.stroke()
    # râu mép mảnh (trên môi) + chòm râu thưa theo hàm
    _seg(ctx, (7.8, 4.6), (4.0, 5.4), 0.8, HAIR, outline=False)
    _seg(ctx, (8.0, 4.7), (8.8, 6.2), 0.7, HAIR, outline=False)
    by0 = 10.0 + jaw
    _poly(ctx, [(3.0, by0 - 0.6), (6.0, by0 - 0.8), (4.3, by0 + 7.5), (3.5, by0 + 7.0)], HAIR, outline=False)
    if expr == "smile":
        _ell(ctx, 3.2, 3.2, 1.8, 1.0, (0.9, 0.45, 0.35), outline=False, a=0.7)
    if expr == "angry":
        _ell(ctx, 3.0, 3.0, 2.0, 1.0, (0.85, 0.3, 0.22), outline=False, a=0.6)
    if expr == "sad":
        _ell(ctx, 4.6, 1.6 + 2 * (ph % 1), 0.6, 0.9, (0.6, 0.8, 1.0), lw=0.4)
    if expr == "fear":
        _ell(ctx, -1.0, -3.0, 0.8, 1.3, (0.7, 0.88, 1.0), lw=0.4)
    ctx.restore()


# ------------------------------------------------------------ toàn thân
def _pose(anim, ph):
    if anim == "attack":
        s = math.sin(TAU * ph * 2)
        p = rig_pose("idle", ph)
        p.update(lean=6 + 2 * s, legF=(10, 4), legB=(-6, 4),
                 armF=(72 + 18 * s, 22 + 10 * math.cos(TAU * ph * 2)), armB=(50, 55))
        return p
    p = rig_pose(anim, ph, "slash")
    if anim == "idle":
        p["armF"] = (35 + 4 * math.sin(TAU * ph), 70); p["armB"] = (25, 50)
        p["lean"] = 1.5 * math.sin(TAU * ph)
    elif anim in ("walk", "run"):
        k = 0.5 if anim == "walk" else 0.6
        p["legF"] = (p["legF"][0] * k, p["legF"][1] * 0.6)
        p["legB"] = (p["legB"][0] * k, p["legB"][1] * 0.6)
        p["armB"] = (22 + 14 * math.sin(TAU * ph), 50)
        p["lean"] = min(p["lean"], 6)
    elif anim == "die":
        e = min(1.0, ph * 1.3) ** 2                     # gia tốc khi ngã
        p["rot"] = -95 * e
    return p


def _draw_full(ctx, kit, anim, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    p = _pose(anim, ph)
    k = 1.0 if anim != "dead" else 2.4
    ctx.save(); ctx.translate(-8 * k, 0); ctx.scale(24 * k, 4.2); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _src(ctx, (0.05, 0.03, 0.02), 0.3); ctx.fill()
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0.0, -50 - p["bob"])
    ln = math.radians(p["lean"])
    sh = (hip[0] + 30 * math.sin(ln), hip[1] - 30 * math.cos(ln))
    head = (sh[0] + 13 * math.sin(ln) + 1, sh[1] - 13 * math.cos(ln))

    def arm(a, near):
        e = _pt(sh, a[0], 15); hd = _pt(e, a[0] + a[1], 14)
        col = ROBE if near else _sh(ROBE, 0.7)
        _seg(ctx, sh, e, 11, col); _seg(ctx, e, hd, 11, col)
        # ống tay rộng rủ xuống dưới cẳng tay
        _poly(ctx, [(e[0] - 3, e[1] + 3), (hd[0] + 2, hd[1] + 3), (hd[0] - 2, hd[1] + 10)], _sh(col, 0.8), lw=1.2)
        _seg(ctx, (hd[0] - 1, hd[1] - 1), (hd[0] + 1, hd[1] + 1), 5, INNER, outline=False)
        _circle(ctx, hd[0], hd[1], 3.4, skin if near else _sh(skin, 0.8), lw=1)
        return hd, a[0] + a[1]

    def leg(lg, col):
        kn = _pt(hip, lg[0], 25); f = _pt(kn, lg[0] - lg[1], 24)
        _seg(ctx, kn, f, 7, col)
        _poly(ctx, [(f[0] - 4, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 10, f[1] + 2), (f[0] - 4, f[1] + 2)], SHOE, lw=1)
        return kn, f

    hB, aB = arm(p["armB"], False)
    if anim == "attack":
        _fan(ctx, hB[0], hB[1], aB - 160, 15, 1.0)
    elif anim not in ("die", "dead"):
        _trap(ctx, hB[0] - 14, hB[1] - 10)
    kB, fB = leg(p["legB"], _sh(TROUSER, 0.75))
    kF, fF = leg(p["legF"], TROUSER)
    n = (math.cos(ln), math.sin(ln))
    hsw = 2.5 * math.sin(TAU * ph + 0.8) if anim in ("walk", "run") else 0.6 * math.sin(TAU * ph)
    hy = min(-7.0, max(fF[1], fB[1]) - 8)
    hemF = (max(kF[0], fF[0] - 2, kB[0]) + 10 + hsw, hy - p["bob"] * 0.3)
    hemB = (min(kB[0], fB[0] + 2, kF[0]) - 12 + hsw, hy + 1 - p["bob"] * 0.3)
    robe = [(sh[0] - 10 * n[0], sh[1] - 10 * n[1]), (sh[0] + 10 * n[0], sh[1] + 10 * n[1]),
            (hip[0] + 13, hip[1] + 2), hemF, (hemF[0] - 6, hemF[1] + 2), (hemB[0] + 4, hemB[1] + 2), hemB,
            (hip[0] - 14, hip[1] + 2)]
    _gpoly(ctx, robe, ROBE, lw=2, dark=0.6, hi=1.15)
    # viền sáng mép trước áo
    _seg(ctx, (sh[0] + 9 * n[0], sh[1] + 9 * n[1] + 2), (hip[0] + 12, hip[1]), 1.4, _sh(ROBE, 1.5), outline=False)
    _seg(ctx, (hemB[0] + 3, hemB[1] - 3), (hemF[0] - 4, hemF[1] - 2), 3, _sh(ROBE, 0.62), outline=False)
    for t in (0.35, 0.7):
        a = (hip[0] - 10 + 22 * t, hip[1] + 4); b = (mix(hemB, hemF, t)[0], hemB[1] - 2)
        _seg(ctx, a, b, 1, _sh(ROBE, 0.6), outline=False)
    c0 = (sh[0] - 3, sh[1] + 1); c1 = (sh[0] + 7 * n[0] + 0.45 * (hip[0] - sh[0]) + 3, sh[1] + 0.45 * (hip[1] - sh[1]))
    _seg(ctx, c0, c1, 3.5, INNER, outline=False)
    _seg(ctx, (c0[0] - 2, c0[1] + 1), (c1[0] - 2, c1[1] + 1.5), 1.6, _sh(ROBE, 0.45), outline=False)
    _seg(ctx, (hip[0] - 13, hip[1] - 1), (hip[0] + 13 + 2 * n[1], hip[1] - 1), 3.5, _sh(ROBE, 0.5))
    _seg(ctx, (hip[0] + 6, hip[1]), (hip[0] + 4, hip[1] + 14), 2, trim, outline=False)
    _seg(ctx, (sh[0] + 1, sh[1] + 2), (head[0] - 1, head[1] + 6), 6, _sh(skin, 0.7), outline=False)
    _ell(ctx, sh[0] - 1, sh[1] + 3, 8, 2.5, (0.02, 0.05, 0.04), outline=False, a=0.3)   # bóng đầu xuống ngực
    blink = (anim in ("idle", "walk") and (ph % 0.5) > 0.47)
    e = expr
    if anim in ("die", "dead"):
        e = "dead" if anim == "dead" or ph > 0.6 else "fear"
    draw_head(ctx, head[0], head[1], 0.95, skin, e, mouth, blink, ph)
    hF, aF = arm(p["armF"], True)
    if anim == "attack":
        _brush(ctx, hF, aF + 20)
    elif anim not in ("die", "dead"):
        _fan(ctx, hF[0], hF[1], aF - 150, 13, 0.25 if anim in ("walk", "run") else 0.9)
    ctx.restore()


# ------------------------------------------------------------ cận cảnh
def _draw_bust(ctx, kit, anim, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    br = 1.2 * math.sin(TAU * ph)
    tilt = {"angry": 7, "shout": 10, "sad": -10, "fear": -12, "determined": 5, "smile": 4}.get(expr, 0)
    sh_up = {"fear": -4, "shout": -2, "sad": 3}.get(expr, 0)
    ctx.save()
    ctx.translate(0, br * 0.5)
    if expr == "fear":
        ctx.translate(-3, 2)
    body = [(-40, 62), (-38, 4), (-30, -14 + sh_up), (-10, -22), (12, -22), (32, -12 + sh_up), (40, 6), (44, 62)]
    _gpoly(ctx, body, ROBE, lw=2.5, dark=0.6, hi=1.15)
    _ell(ctx, -4, -16, 16, 7, (0.02, 0.05, 0.04), outline=False, a=0.32)
    ctx.save(); ctx.translate(2, -20); ctx.rotate(math.radians(tilt * 0.4))
    _poly(ctx, [(-7, 2), (8, 2), (7, -16), (-6, -16)], _sh(skin, 0.85), lw=1.5)
    _poly(ctx, [(-7, 2), (8, 2), (7, -8), (-6, -6)], _sh(skin, 0.58), outline=False)
    ctx.restore()
    _poly(ctx, [(-10, -22), (-3, -22), (24, 30), (16, 34)], INNER, lw=1.5)
    _poly(ctx, [(-6, -22), (-1, -22), (22, 34), (18, 36)], _sh(ROBE, 0.45), outline=False)
    _poly(ctx, [(8, -22), (13, -22), (4, -6), (0, -10)], INNER, lw=1.2)
    _seg(ctx, (-30, 10), (-28, 60), 1.2, _sh(ROBE, 0.55), outline=False)
    _seg(ctx, (14, -21), (31, -12 + sh_up), 1.8, _sh(ROBE, 1.5), outline=False)
    ctx.save(); ctx.translate(2 + tilt * 0.2, -46); ctx.rotate(math.radians(tilt))
    blink = expr not in ("fear", "shout") and (ph % 0.5) > 0.47
    draw_head(ctx, 0, 0, 2.4, skin, expr, mouth, blink, ph)
    ctx.restore()
    hx, hy, fang, op = {
        "angry": (36, 0, 70, 0.2), "shout": (38, -6, 80, 0.2), "determined": (28, 18, 120, 0.3),
        "sad": (18, 34, 175, 0.15), "fear": (14, 14, 200, 0.5), "smile": (24, 12, 150, 1.0),
    }.get(expr, (22, 20, 160, 0.9))
    hy += 2 * math.sin(TAU * ph + 1)
    # ống tay áo liền từ vai tới cổ tay, mép rủ mềm phía dưới
    ctx.move_to(26, -8 + sh_up)
    ctx.curve_to(40, -2, 44, 14, hx + 6, hy + 2)
    ctx.line_to(hx + 2, hy + 12)
    ctx.curve_to(hx - 6, hy + 22, 22, 46, 18, 56)
    ctx.curve_to(14, 36, 18, 10, 26, -8 + sh_up)
    ctx.close_path()
    ctx.set_source(_grad(ROBE, 14, hx + 8, 0.7, 1.18)); ctx.fill_preserve()
    ctx.set_line_width(2); _src(ctx, OUTLINE); ctx.stroke()
    ctx.move_to(30, 0); ctx.curve_to(38, 12, hx, hy + 4, hx + 4, hy + 3)
    ctx.set_line_width(1.6); _src(ctx, _sh(ROBE, 1.5)); ctx.stroke()
    _seg(ctx, (hx - 2, hy + 8), (hx + 4, hy + 5), 5, INNER, outline=False)
    _fan(ctx, hx, hy, fang + 6 * math.sin(TAU * ph), 30, op)
    _ell(ctx, hx, hy, 6, 5, src=_grad(skin, hx - 6, hx + 6, 0.75, 1.1), lw=1.5)
    _seg(ctx, (-34, 58), (40, 58), 3, trim, outline=False)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 đv = 1,8 m.
       view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao ~60 đv."""
    kit = kit or {}
    ph = ph % 1.0
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _draw_bust(ctx, kit, anim, ph, expr, mouth)
    else:
        _draw_full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
