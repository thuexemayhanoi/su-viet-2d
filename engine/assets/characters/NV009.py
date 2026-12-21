# -*- coding: utf-8 -*-
"""NV009 – Trưng Nhị: nữ tướng trẻ, giáp vàng cam, song kiếm, khăn đỏ. Ánh sáng chính từ trên-phải-trước."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV009", "ten": "Trưng Nhị", "height": 0.96}
TAU = math.tau
ARMOR = hex2rgb("#E67E22")
ARMOR_TRIM = hex2rgb("#F5C04A")
HAIR = (0.07, 0.05, 0.05)
HAIR_HI = (0.24, 0.17, 0.15)
WARM = (1.0, 0.95, 0.80)
LIP = (0.66, 0.26, 0.24)
MS = 1.35  # phóng to miệng


def _lit(c, k=0.28):
    return mix(c, WARM, k)


def _grad(x0, y0, x1, y1, col):
    g = cairo.LinearGradient(x0, y1, x1, y0)
    g.add_color_stop_rgb(0, *shade(col, 0.68)); g.add_color_stop_rgb(0.55, *col); g.add_color_stop_rgb(1, *_lit(col))
    return g


def _gpoly(ctx, pts, col, lw=2.0):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source(_grad(min(xs), min(ys), max(xs), max(ys), col)); ctx.fill_preserve()
    ctx.set_source_rgb(*OUTLINE); ctx.set_line_width(lw); ctx.stroke()


def _limb(ctx, p, q, w, col):
    _seg(ctx, p, q, w, col)
    o = (w * 0.22, -w * 0.18)
    _seg(ctx, (p[0] + o[0], p[1] + o[1]), (q[0] + o[0], q[1] + o[1]), w * 0.3, _lit(col, 0.35), outline=False)


def _shadow(ctx, rx):
    ctx.save(); ctx.scale(1, 0.2)
    g = cairo.RadialGradient(-6, 0, 2, -6, 0, rx)
    g.add_color_stop_rgba(0, 0.05, 0.03, 0.02, 0.45); g.add_color_stop_rgba(1, 0.05, 0.03, 0.02, 0)
    ctx.arc(-6, 0, rx, 0, TAU); ctx.set_source(g); ctx.fill(); ctx.restore()


def _pose(anim, ph):
    s = math.sin(TAU * ph)
    p = dict(lean=0, bob=0, legF=(0, 4), legB=(0, 4), armF=(22, 35), armB=(38, 40), rot=0, sway=0)
    if anim == "idle":
        p["bob"] = 0.8 * s; p["sway"] = 1.5 * s
        p["armF"] = (22 + 3 * s, 38); p["armB"] = (36 - 2 * s, 45)
        p["legF"] = (8, 4); p["legB"] = (-6, 4)
    elif anim in ("walk", "run"):
        run = anim == "run"
        amp = 38 if run else 24
        c = math.cos(TAU * ph)
        p["legF"] = (amp * s, 8 + (32 if run else 16) * max(0.0, -c))
        p["legB"] = (-amp * s, 8 + (32 if run else 16) * max(0.0, c))
        p["bob"] = 2.5 * abs(s) * (1.6 if run else 1)
        p["lean"] = 14 if run else 5
        sw = (32 if run else 16) * s
        p["armF"] = (20 - sw, 75 if run else 35); p["armB"] = (30 + sw, 75 if run else 45)
        p["sway"] = (6 if run else 3) * s
    elif anim == "attack":
        p["legF"] = (26, 12); p["legB"] = (-22, 6)
        if ph < 0.3:
            k = ph / 0.3
            p["armB"] = (40 + 125 * k, 25); p["armF"] = (30 + 95 * k, 35); p["lean"] = -5 * k
        elif ph < 0.55:
            k = (ph - 0.3) / 0.25
            p["armB"] = (165 - 115 * k, 25 - 15 * k); p["armF"] = (125 - 20 * k, 35)
            p["lean"] = -5 + 21 * k
        elif ph < 0.75:
            k = (ph - 0.55) / 0.2
            p["armB"] = (50, 10); p["armF"] = (105 - 55 * k, 35 - 20 * k); p["lean"] = 16 + 4 * k
        else:
            k = (ph - 0.75) / 0.25
            p["armB"] = (50 - 12 * k, 10 + 30 * k); p["armF"] = (50 - 28 * k, 15 + 20 * k); p["lean"] = 20 * (1 - k)
        p["sway"] = 6
    elif anim in ("die", "dead"):
        t = 1.0 if anim == "dead" else min(1.0, ph * 1.3)
        p["rot"] = -95 * t
        p["armF"] = (60 + 60 * t, 30); p["armB"] = (80, 20)
        p["legF"] = (20 * t, 20); p["legB"] = (-10, 10)
    return p


def _sword(ctx, hand, ang):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    iron = (0.80, 0.80, 0.84)
    base = (hand[0] + d[0] * 5, hand[1] + d[1] * 5)
    tip = (hand[0] + d[0] * 36, hand[1] + d[1] * 36)
    _poly(ctx, [(base[0] + n[0] * 2, base[1] + n[1] * 2), (tip[0] - d[0] * 4 + n[0] * 1.6, tip[1] - d[1] * 4 + n[1] * 1.6),
                tip, (tip[0] - d[0] * 4 - n[0] * 1.6, tip[1] - d[1] * 4 - n[1] * 1.6),
                (base[0] - n[0] * 2, base[1] - n[1] * 2)], iron, lw=1.2)
    _seg(ctx, base, (tip[0] - d[0] * 5, tip[1] - d[1] * 5), 0.9, (1, 1, 1), outline=False)
    _seg(ctx, (base[0] + n[0] * 4, base[1] + n[1] * 4), (base[0] - n[0] * 4, base[1] - n[1] * 4), 2.2, ARMOR_TRIM)
    _seg(ctx, hand, (hand[0] - d[0] * 6, hand[1] - d[1] * 6), 2.6, (0.35, 0.15, 0.08))
    pm = (hand[0] - d[0] * 7, hand[1] - d[1] * 7)
    _seg(ctx, pm, (pm[0] - 3, pm[1] + 6), 1.6, (0.85, 0.15, 0.12), outline=False)


EXPR = {
    "neutral": (0, 0, 1.0, -0.15), "angry": (1.4, -0.8, 0.8, 0.4), "determined": (0.9, -0.3, 0.85, 0.1),
    "sad": (-1.3, 0.7, 0.8, 0.6), "shout": (1.1, -0.6, 1.1, 0.2), "smile": (-0.3, -0.3, 0.55, -0.9),
    "fear": (-1.4, -0.4, 1.35, 0.4)}


def _mouth(ctx, cx, cy, mouth, expr, lw):
    curve = EXPR.get(expr, EXPR["neutral"])[3]
    if expr == "shout" and mouth in ("X", "F", "U"):
        mouth = "A"
    dims = {"A": (2.6, 2.6), "E": (3.2, 1.5), "I": (3.4, 0.9), "O": (1.9, 2.4), "U": (1.2, 1.3)}
    if expr == "shout":
        dims["A"] = (3.2, 3.3)
    if mouth in dims:
        w, h = dims[mouth]; w *= MS; h *= MS
        ctx.save(); ctx.translate(cx, cy + h * 0.25 + curve * 0.3); ctx.scale(w / 2, h / 2)
        ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        ctx.set_source_rgb(0.28, 0.06, 0.06); ctx.fill_preserve()
        ctx.set_source_rgb(*LIP); ctx.set_line_width(lw * (1.8 if mouth == "U" else 1.1)); ctx.stroke()
        if mouth in ("A", "E", "I"):
            ctx.save(); ctx.translate(cx, cy + h * 0.25); ctx.scale(w / 2, h / 2)
            ctx.arc(0, 0, 0.95, 0, TAU); ctx.restore(); ctx.save(); ctx.clip()
            ctx.rectangle(cx - w, cy - h, 2 * w, h * (0.55 if mouth != "I" else 0.75))
            ctx.set_source_rgb(0.97, 0.95, 0.9); ctx.fill()
            if mouth == "I":
                ctx.rectangle(cx - w, cy + h * 0.55, 2 * w, h); ctx.fill()
            if mouth == "A":
                ctx.arc(cx, cy + h * 0.9, w * 0.35, 0, TAU); ctx.set_source_rgb(0.75, 0.3, 0.3); ctx.fill()
            ctx.restore()
    else:
        w = 2.1
        ctx.move_to(cx - w, cy - curve * 0.9)
        ctx.curve_to(cx - 0.6, cy + curve * 0.6, cx + 0.6, cy + curve * 0.6, cx + w, cy - curve * 0.9)
        ctx.set_source_rgb(*shade(LIP, 0.7)); ctx.set_line_width(lw * 1.4); ctx.stroke()
        if mouth == "F":
            ctx.rectangle(cx - 1.3, cy - 0.3, 2.6, 0.9); ctx.set_source_rgb(0.97, 0.95, 0.9); ctx.fill()
            ctx.move_to(cx - 1.6, cy + 1.0); ctx.curve_to(cx - 0.5, cy + 1.9, cx + 0.5, cy + 1.9, cx + 1.6, cy + 1.0)
            ctx.set_source_rgb(*LIP); ctx.set_line_width(lw * 1.6); ctx.stroke()
        else:
            ctx.move_to(cx - 1.2, cy + 0.8); ctx.curve_to(cx - 0.4, cy + 1.5, cx + 0.4, cy + 1.5, cx + 1.2, cy + 0.8)
            ctx.set_source_rgba(*LIP, 0.8); ctx.set_line_width(lw * 1.2); ctx.stroke()


def _eye(ctx, cx, cy, s, op, inner_right, lw, expr):
    if expr == "smile":
        ctx.move_to(cx - 1.4 * s, cy + 0.3); ctx.curve_to(cx - 0.5 * s, cy - 1.2 * s, cx + 0.5 * s, cy - 1.2 * s, cx + 1.4 * s, cy + 0.3)
        ctx.set_source_rgb(*HAIR); ctx.set_line_width(lw * 1.6); ctx.stroke()
        return
    w, h = 1.5 * s, 1.05 * s * op
    ctx.save(); ctx.translate(cx, cy); ctx.scale(w, h); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgb(0.97, 0.95, 0.92); ctx.fill_preserve(); ctx.save(); ctx.clip()
    ir = 0.82 * s * min(1.0, max(op, 0.8))
    ix = cx + 0.35 * s
    _circle(ctx, ix, cy, ir, (0.30, 0.17, 0.09), outline=False)
    _circle(ctx, ix, cy, ir * 0.55, (0.04, 0.02, 0.02), outline=False)
    _circle(ctx, ix + ir * 0.35, cy - ir * 0.4, ir * 0.3, (1, 1, 1), outline=False)
    ctx.restore()
    ctx.move_to(cx - w * 1.05, cy + 0.1); ctx.curve_to(cx - w * 0.5, cy - h * 1.35, cx + w * 0.5, cy - h * 1.35, cx + w * 1.1, cy - 0.1 * s)
    ctx.set_source_rgb(*HAIR); ctx.set_line_width(lw * 1.7); ctx.stroke()
    ox = cx - w if inner_right else cx + w
    _seg(ctx, (ox, cy - 0.2), (ox + (-0.8 if inner_right else 0.8) * s, cy - 0.9 * s), lw * 1.2, HAIR, outline=False)


def _ponytail(ctx, x, y, k, kit, sway=0.0):
    """đuôi tóc + dải khăn – vẽ TRƯỚC thân để nằm sau lưng."""
    red = hex2rgb(kit.get("mau_vien", "#E53935"))
    lwo = (1.8 if k < 1.5 else 2.6) / k
    lwf = lwo * 0.55
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k)
    ctx.move_to(-7, -6); ctx.curve_to(-16, 0, -15 + sway, 14, -12 + sway * 1.5, 27)
    ctx.line_to(-7 + sway, 25); ctx.curve_to(-9, 12, -6, 2, -3, -4); ctx.close_path()
    ctx.set_source_rgb(*HAIR); ctx.fill_preserve(); ctx.set_source_rgb(*OUTLINE); ctx.set_line_width(lwo); ctx.stroke()
    _seg(ctx, (-11, 2), (-11 + sway, 18), lwf * 2, HAIR_HI, outline=False)
    for i, L in enumerate((15, 11)):
        tx = -10 - L * 0.8 - sway * (1 + i); ty = -4 + L * 0.6 + i * 3
        _poly(ctx, [(-9, -6), (-9, -3), (tx, ty + 1.8), (tx - 0.5, ty - 1)], shade(red, 0.75 - i * 0.08), lw=lwf)
    ctx.restore()


def _head(ctx, x, y, k, kit, expr, mouth):
    skin = mix(hex2rgb(kit.get("mau_da", "#C68E5A")), (1, 0.9, 0.8), 0.12)
    red = hex2rgb(kit.get("mau_vien", "#E53935"))
    lwo = (1.8 if k < 1.5 else 2.6) / k
    lwf = lwo * 0.55
    # mi, mày: nét có trần theo cỡ mặt, mày nâng ở đầu nhỏ — ở toàn thân (k≈0,95) nét cũ dày gần bằng
    # cả con mắt, mi và mày dính thành dải đen như đeo kính (21/12, rà sau P05)
    lfe = min(lwf, 0.62)
    rb = -0.5 if k < 1.5 else 0.0
    bi, bo, op, _ = EXPR.get(expr, EXPR["neutral"])
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k)
    _circle(ctx, -0.8, -1.8, 10.4, HAIR, lw=lwo)
    ctx.move_to(-5, -8); ctx.curve_to(4, -11, 10, -6, 9.6, -1); ctx.line_to(10.9, 2.6); ctx.line_to(9.6, 3.5)
    ctx.curve_to(9.9, 6, 8.6, 9.5, 5.5, 10.6); ctx.curve_to(1.5, 11.5, -4, 8, -5.5, 3); ctx.curve_to(-7, -1, -7, -6, -5, -8)
    ctx.close_path()
    g = cairo.RadialGradient(6, -3, 1, 4, 0, 13)
    g.add_color_stop_rgb(0, *_lit(skin, 0.25)); g.add_color_stop_rgb(0.6, *skin); g.add_color_stop_rgb(1, *shade(skin, 0.72))
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_source_rgb(*OUTLINE); ctx.set_line_width(lwo); ctx.stroke()
    ctx.move_to(-5.5, 3); ctx.curve_to(-4, 8, 1.5, 11.5, 5.5, 10.6); ctx.curve_to(0, 10, -3, 7, -4, 2); ctx.close_path()
    ctx.set_source_rgba(*shade(skin, 0.6), 0.35); ctx.fill()
    ctx.save(); ctx.translate(-3.2, 1.5); ctx.scale(1.6, 2.4); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgb(*shade(skin, 0.85)); ctx.fill_preserve(); ctx.set_source_rgb(*OUTLINE); ctx.set_line_width(lwf); ctx.stroke()
    _circle(ctx, -3.4, 4.6, 0.9, ARMOR_TRIM, lw=lwf * 0.8)
    ctx.move_to(-6, -8.5); ctx.curve_to(0, -11.5, 7, -10, 9, -6.5); ctx.curve_to(5, -7.5, 1, -6.5, -2, -4)
    ctx.curve_to(-4, -3, -5, -1, -6, 0); ctx.close_path()
    ctx.set_source_rgb(*HAIR); ctx.fill_preserve(); ctx.set_source_rgb(*OUTLINE); ctx.set_line_width(lwf); ctx.stroke()
    _seg(ctx, (0, -9.5), (5, -9.2), lwf * 1.6, HAIR_HI, outline=False)
    _circle(ctx, -4.5, -11, 3.6, HAIR, lw=lwo)
    _gpoly(ctx, [(-10, -6.6), (9.2, -8.8), (8.8, -6.0), (-9.6, -3.4)], red, lw=lwf)
    _seg(ctx, (-3, -6.2), (8.5, -7.8), lwf * 1.3, _lit(red, 0.45), outline=False)
    _circle(ctx, -9.8, -5, 1.8, shade(red, 0.8), lw=lwf)
    for ex, s, inner_right in ((3.2, 1.0, True), (7.8, 0.72, False)):
        xi = ex + (1.4 if inner_right else -1.0) * s
        xo = ex - (1.6 if inner_right else -1.4) * s
        ctx.move_to(xo, -3.3 + bo + rb); ctx.curve_to(ex, -4.4 + (bo + bi) / 2 + rb, ex, -4.2 + (bo + bi) / 2 + rb,
                                                    xi, -3.4 + bi + rb)
        ctx.set_source_rgb(*HAIR); ctx.set_line_width(lfe * 1.8 * s); ctx.stroke()
        _eye(ctx, ex, -0.6, s, op, inner_right, lfe, expr)
    ctx.move_to(9.3, -0.6); ctx.line_to(10.6, 2.6); ctx.line_to(9.3, 3.2)
    ctx.set_source_rgb(*shade(skin, 0.6)); ctx.set_line_width(lwf); ctx.stroke()
    ctx.arc(4.0, 3.2, 1.8, 0, TAU); ctx.set_source_rgba(0.95, 0.45, 0.4, 0.28); ctx.fill()
    if expr in ("sad", "fear"):
        _seg(ctx, (3.2, 1.2), (3.0, 3.2), lwf, (0.6, 0.8, 1.0), outline=False)
    _mouth(ctx, 6.6, 6.0, mouth, expr, lwf)
    ctx.restore()


def _torso(ctx, hip, sh, n, kit, lw=2.0):
    cloth = hex2rgb(kit.get("mau_ao", "#8D4925"))
    red = hex2rgb(kit.get("mau_vien", "#E53935"))
    _gpoly(ctx, [(hip[0] - 10 * n[0], hip[1] - 10 * n[1]), (hip[0] + 10 * n[0], hip[1] + 10 * n[1]),
                 (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])], cloth, lw)
    a0 = mix(hip, sh, 0.15)
    arm = [(a0[0] - 10 * n[0], a0[1] - 10 * n[1]), (a0[0] + 11 * n[0], a0[1] + 11 * n[1]),
           (sh[0] + 9.5 * n[0] + 1, sh[1] + 9.5 * n[1] + 2), (sh[0] - 8 * n[0], sh[1] - 8 * n[1] + 2)]
    _gpoly(ctx, arm, ARMOR, lw)
    for i in range(1, 5):
        t = i / 5.0
        p1 = mix(arm[0], arm[3], t); p2 = mix(arm[1], arm[2], t)
        for j in range(4):
            q = mix(p1, p2, (j + 0.5) / 4)
            ctx.arc(q[0], q[1], 2.4, 0.2, math.pi - 0.2)
            ctx.set_source_rgb(*shade(ARMOR, 0.62)); ctx.set_line_width(0.8); ctx.stroke()
    _seg(ctx, mix(arm[3], arm[2], 0.1), mix(arm[3], arm[2], 0.9), 2, ARMOR_TRIM, outline=False)
    _seg(ctx, arm[0], arm[1], 3.5, red)


def _skirt(ctx, hip, kit):
    cloth = hex2rgb(kit.get("mau_ao", "#8D4925"))
    _gpoly(ctx, [(hip[0] - 11, hip[1] - 1), (hip[0] + 11, hip[1] - 1), (hip[0] + 15, hip[1] + 17), (hip[0] - 15, hip[1] + 17)],
           shade(cloth, 0.95), 1.5)
    for dx in (-9, -1, 7):
        _gpoly(ctx, [(hip[0] + dx, hip[1]), (hip[0] + dx + 7, hip[1]), (hip[0] + dx + 8, hip[1] + 12), (hip[0] + dx - 1, hip[1] + 12)],
               ARMOR, 1.0)


def _full(ctx, kit, anim, ph, expr, mouth):
    p = _pose(anim, ph)
    cloth = hex2rgb(kit.get("mau_ao", "#8D4925"))
    skin = mix(hex2rgb(kit.get("mau_da", "#C68E5A")), (1, 0.9, 0.8), 0.12)
    pants = shade(cloth, 0.62)
    _shadow(ctx, 62 if p["rot"] < -60 else 28)
    ctx.save(); ctx.scale(META["height"], META["height"])
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 29)
    head = _pt(sh, 180 + lean, 13)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, col):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 23)
        _limb(ctx, hip, k, 9, col); _limb(ctx, k, f, 7.5, col)
        for t in (0.3, 0.55, 0.8):
            c = mix(k, f, t)
            _seg(ctx, (c[0] - 3.5, c[1] - 1), (c[0] + 3.5, c[1] + 1), 1.2, mix(col, (0.9, 0.85, 0.7), 0.5), outline=False)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 8, f[1] - 1), (f[0] + 8, f[1] + 3), (f[0] - 3, f[1] + 3)], skin, lw=1)
        _seg(ctx, (f[0] - 3, f[1] + 2.5), (f[0] + 8, f[1] + 2.5), 1.4, (0.25, 0.15, 0.08), outline=False)

    def arm(a, col, front):
        e = _pt(sh, a[0], 14); h = _pt(e, a[0] + a[1], 14)
        _limb(ctx, sh, e, 6.5, col); _limb(ctx, e, h, 5.5, skin if front else shade(skin, 0.8))
        _seg(ctx, mix(e, h, 0.25), mix(e, h, 0.7), 6.2, ARMOR if front else shade(ARMOR, 0.75))
        _sword(ctx, h, a[0] + a[1] + 10)
        _circle(ctx, h[0], h[1], 3, skin, lw=1)
        if front:
            _gpoly(ctx, [(sh[0] - 6, sh[1] - 3), (sh[0] + 7, sh[1] - 3), _pt(sh, a[0] + 20, 9), _pt(sh, a[0] - 25, 9)], ARMOR, 1.4)

    _ponytail(ctx, head[0], head[1], 0.95, kit, -p["sway"] * 0.3)
    arm(p["armB"], shade(cloth, 0.75), False)
    leg(p["legB"], shade(pants, 0.82))
    _torso(ctx, hip, sh, n, kit)
    _skirt(ctx, hip, kit)
    leg(p["legF"], pants)
    _limb(ctx, sh, _pt(sh, 180 + lean, 6), 5, skin)
    _head(ctx, head[0], head[1], 0.95, kit, expr, mouth)
    arm(p["armF"], cloth, True)
    ctx.restore()


def _bust(ctx, kit, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#8D4925"))
    red = hex2rgb(kit.get("mau_vien", "#E53935"))
    skin = mix(hex2rgb(kit.get("mau_da", "#C68E5A")), (1, 0.9, 0.8), 0.12)
    br = 0.8 * math.sin(TAU * ph)
    lift = -3 if expr in ("shout", "fear") else (2 if expr == "sad" else 0)
    hy = -60 + lift * 0.5
    ctx.save(); ctx.translate(0, br * 0.5)
    _ponytail(ctx, 1, hy, 2.45, kit, br)
    # cổ ngắn, dày, có bóng đầu đổ xuống
    _gpoly(ctx, [(-6, -40), (11, -40), (13, -16), (-8, -16)], skin, 2.4)
    ctx.move_to(-7, -36); ctx.curve_to(0, -30, 8, -30, 12, -34); ctx.line_to(12, -16); ctx.line_to(-7, -16); ctx.close_path()
    ctx.set_source_rgba(0.25, 0.12, 0.06, 0.25); ctx.fill()
    sy = -22 + lift
    # thân bờ vai tròn
    ctx.move_to(-46, 55); ctx.line_to(-44, sy + 22)
    ctx.curve_to(-44, sy + 4, -30, sy, -10, sy - 1); ctx.line_to(16, sy - 1)
    ctx.curve_to(34, sy, 42, sy + 4, 42, sy + 22); ctx.line_to(44, 55); ctx.close_path()
    ctx.set_source(_grad(-46, sy, 44, 55, cloth)); ctx.fill_preserve()
    ctx.set_source_rgb(*OUTLINE); ctx.set_line_width(2.6); ctx.stroke()
    arm = [(-32, sy + 8), (30, sy + 6), (33, 50), (-35, 52)]
    _gpoly(ctx, arm, ARMOR, 2.6)
    for i in range(1, 6):
        p1 = mix(arm[0], arm[3], i / 6.0); p2 = mix(arm[1], arm[2], i / 6.0)
        for j in range(7):
            q = mix(p1, p2, (j + 0.5) / 7)
            ctx.arc(q[0], q[1] - 2, 4.6, 0.2, math.pi - 0.2)
            ctx.set_source_rgb(*shade(ARMOR, 0.6)); ctx.set_line_width(1.4); ctx.stroke()
    # bóng cằm đổ lên ngực
    ctx.save(); ctx.translate(4, sy + 8); ctx.scale(18, 6); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0.2, 0.08, 0.02, 0.25); ctx.fill()
    _poly(ctx, [(-6, sy + 2), (12, sy + 1), (16, sy + 22), (4, sy + 12)], red, lw=2)
    _seg(ctx, (-30, sy + 9), (28, sy + 7), 4, ARMOR_TRIM)
    # vai giáp tròn đổ khối
    for cx, c in ((-34, shade(ARMOR, 0.78)), (32, ARMOR)):
        ctx.save(); ctx.translate(cx, sy + 12); ctx.scale(15, 11); ctx.arc(0, 0, 1, math.pi * 0.95, TAU * 1.03); ctx.close_path(); ctx.restore()
        ctx.set_source(_grad(cx - 15, sy, cx + 15, sy + 22, c)); ctx.fill_preserve()
        ctx.set_source_rgb(*OUTLINE); ctx.set_line_width(2.4); ctx.stroke()
        _seg(ctx, (cx - 13, sy + 13), (cx + 14, sy + 11), 3, ARMOR_TRIM)
        _seg(ctx, (cx - 2, sy + 4), (cx + 9, sy + 3), 2.5, _lit(c, 0.5), outline=False)
    _head(ctx, 1, hy, 2.45, kit, expr, mouth)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 = 1,8 m.
       view="bust": cận cảnh nửa người, gốc ở giữa ngực, đầu cao ~60 đơn vị."""
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        if expr == "neutral" and anim == "attack":
            expr = "shout" if 0.3 < ph < 0.6 else "determined"
        if anim in ("die", "dead") and expr == "neutral":
            expr = "sad"
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
