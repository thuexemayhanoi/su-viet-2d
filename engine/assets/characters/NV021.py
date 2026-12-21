# -*- coding: utf-8 -*-
"""NV021 - Bà Triệu (Triệu Thị Trinh), nữ chủ tướng khởi nghĩa năm 248.
Áo giáp vàng, guốc ngà, trâm, khăn đỏ, song kiếm. Nguồn sáng chính: trước-trên (bên phải)."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

TAU = math.tau
META = {"id": "NV021", "ten": "Bà Triệu (Triệu Thị Trinh)", "height": 1.0}
HAIR = (0.08, 0.05, 0.05)
IVORY = (0.95, 0.91, 0.80)
IRON = (0.80, 0.82, 0.86)
WHITE = (1.0, 1.0, 0.95)
SHADE = (0.30, 0.13, 0.05)


def _ell(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()


def _gfill(ctx, col, x0, y0, x1, y1, outline=True, lw=2.0):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    g.add_color_stop_rgb(0, *shade(col, 0.5))
    g.add_color_stop_rgb(0.5, *col)
    g.add_color_stop_rgb(1, *mix(col, (1, 1, 0.92), 0.3))
    ctx.set_source(g)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _gpoly(ctx, pts, col, lw=2.0, core=True):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    _path(ctx, pts)
    _gfill(ctx, col, min(xs), max(ys), max(xs), min(ys), lw=lw)
    if core:   # mảng tối đổ khối phía xa nguồn sáng (bên trái)
        ctx.save(); _path(ctx, pts); ctx.clip()
        w = max(xs) - min(xs)
        ctx.rectangle(min(xs) - 2, min(ys) - 2, w * 0.3 + 2, max(ys) - min(ys) + 4)
        ctx.set_source_rgba(*SHADE, 0.28); ctx.fill()
        ctx.restore()


def _limb(ctx, p, q, w, col):
    _seg(ctx, p, q, w, col)
    o = (w * 0.2, -w * 0.12)
    _seg(ctx, (p[0] + o[0], p[1] + o[1]), (q[0] + o[0], q[1] + o[1]), w * 0.3, mix(col, (1, 1, 0.9), 0.3), outline=False)


def _shadow(ctx, w, a=0.32):
    ctx.save(); ctx.translate(-5, 0); ctx.scale(w, 4.5); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0.05, 0.03, 0.02, a); ctx.fill()


def _sword(ctx, hand, ang, red, gold, L=34):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    b0 = (hand[0] + d[0] * 5, hand[1] + d[1] * 5)
    tip = (hand[0] + d[0] * (L + 6), hand[1] + d[1] * (L + 6))
    e1 = (b0[0] + n[0] * 2.4, b0[1] + n[1] * 2.4); e2 = (b0[0] - n[0] * 2.4, b0[1] - n[1] * 2.4)
    t1 = (tip[0] - d[0] * 5 + n[0] * 2.2, tip[1] - d[1] * 5 + n[1] * 2.2)
    t2 = (tip[0] - d[0] * 5 - n[0] * 2.2, tip[1] - d[1] * 5 - n[1] * 2.2)
    _poly(ctx, [e1, t1, tip, t2, e2], IRON, lw=1.4)
    _poly(ctx, [b0, tip, t2, e2], shade(IRON, 0.72), outline=False)
    _seg(ctx, (hand[0] - d[0] * 7, hand[1] - d[1] * 7), b0, 3, (0.35, 0.15, 0.08))
    _seg(ctx, (b0[0] + n[0] * 5, b0[1] + n[1] * 5), (b0[0] - n[0] * 5, b0[1] - n[1] * 5), 2.4, gold)
    pm = (hand[0] - d[0] * 8, hand[1] - d[1] * 8)
    _seg(ctx, pm, (pm[0] - 3, pm[1] + 9), 2, red, outline=False)


def _hair_back(ctx, cx, cy, R, sway=0.0):
    ctx.move_to(cx - 0.6 * R, cy - 0.7 * R)
    ctx.curve_to(cx - 1.25 * R, cy + 0.2 * R, cx - 1.2 * R + sway, cy + 1.6 * R, cx - 0.9 * R + sway, cy + 2.2 * R)
    ctx.line_to(cx - 0.45 * R + sway * 0.6, cy + 1.3 * R)
    ctx.curve_to(cx - 0.55 * R, cy + 0.6 * R, cx - 0.5 * R, cy, cx - 0.3 * R, cy - 0.5 * R)
    ctx.close_path()
    _gfill(ctx, HAIR, cx - R, cy + R, cx, cy - R, lw=max(1.2, R * 0.12))


def _mouth(ctx, mx, my, R, mouth, expr, lw):
    if expr == "shout":
        mouth = "A"
    corner = {"smile": -0.09, "sad": 0.08, "fear": 0.05, "angry": 0.04}.get(expr, 0.0) * R
    shapes = {"A": (0.36, 0.42), "E": (0.40, 0.22), "I": (0.36, 0.12), "O": (0.24, 0.32),
              "U": (0.16, 0.18), "F": (0.28, 0.04), "X": (0.28, 0.0)}
    w, h = shapes.get(mouth, shapes["X"])
    if expr == "shout":
        w, h = 0.38, 0.48
    w *= R; h *= R
    lip = (0.66, 0.24, 0.22)
    if h <= 0.05 * R:
        sm = 0.08 * R if expr == "smile" else 0.03 * R
        ctx.move_to(mx - w / 2, my + corner)
        ctx.curve_to(mx - w / 4, my + sm, mx + w / 4, my + sm, mx + w / 2, my + corner)
        ctx.set_line_width(lw * 1.3); ctx.set_source_rgb(0.35, 0.12, 0.10); ctx.stroke()
        if mouth == "F":
            ctx.rectangle(mx - w * 0.3, my - 0.07 * R, w * 0.6, 0.07 * R); ctx.set_source_rgb(*WHITE); ctx.fill()
        return

    def path():
        ctx.move_to(mx - w / 2, my + corner)
        ctx.curve_to(mx - w / 4, my - h * 0.45, mx + w / 4, my - h * 0.45, mx + w / 2, my + corner)
        ctx.curve_to(mx + w / 3, my + h, mx - w / 3, my + h, mx - w / 2, my + corner)
        ctx.close_path()

    if mouth in ("O", "U"):
        _ell(ctx, mx, my + h * 0.25, w * 0.6 + lw, h * 0.6 + lw); ctx.set_source_rgb(*lip); ctx.fill()
    path(); ctx.set_source_rgb(0.28, 0.05, 0.06); ctx.fill_preserve()
    ctx.set_line_width(lw * 1.2); ctx.set_source_rgb(*lip); ctx.stroke()
    ctx.save(); path(); ctx.clip()
    if mouth in ("A", "E", "I"):
        ctx.rectangle(mx - w / 2, my - h, w, h * (0.62 if mouth != "I" else 0.95))
        ctx.set_source_rgb(*WHITE); ctx.fill()
    if mouth in ("A", "O", "E"):
        _ell(ctx, mx, my + h * 0.8, w * 0.36, h * 0.32); ctx.set_source_rgb(0.85, 0.35, 0.35); ctx.fill()
    ctx.restore()


def _face(ctx, cx, cy, R, skin, red, gold, expr="neutral", mouth="X", blink=False, dead=False):
    lw = max(1.0, R * 0.11)
    _ell(ctx, cx - 0.3 * R, cy + 0.12 * R, 0.17 * R, 0.25 * R)
    ctx.set_source_rgb(*shade(skin, 0.75)); ctx.fill_preserve(); ctx.set_line_width(lw); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    _circle(ctx, cx - 0.3 * R, cy + 0.5 * R, 0.08 * R, gold, lw=lw * 0.6)

    def head():
        ctx.move_to(cx - 0.1 * R, cy - 1.05 * R)
        ctx.curve_to(cx + 0.6 * R, cy - 1.1 * R, cx + 0.95 * R, cy - 0.6 * R, cx + 0.95 * R, cy - 0.1 * R)
        ctx.curve_to(cx + 1.02 * R, cy + 0.3 * R, cx + 0.9 * R, cy + 0.62 * R, cx + 0.55 * R, cy + 0.93 * R)
        ctx.curve_to(cx + 0.3 * R, cy + 1.1 * R, cx - 0.25 * R, cy + 0.95 * R, cx - 0.55 * R, cy + 0.6 * R)
        ctx.curve_to(cx - 1.0 * R, cy + 0.2 * R, cx - 0.95 * R, cy - 1.0 * R, cx - 0.1 * R, cy - 1.05 * R)
        ctx.close_path()
    head()
    _gfill(ctx, skin, cx - R, cy + 0.6 * R, cx + R, cy - 0.6 * R, lw=lw * 1.4)
    ctx.save(); head(); ctx.clip()
    _ell(ctx, cx - 0.75 * R, cy + 0.25 * R, 0.55 * R, 1.1 * R); ctx.set_source_rgba(*SHADE, 0.38); ctx.fill()
    _ell(ctx, cx + 0.2 * R, cy + 1.15 * R, 0.8 * R, 0.25 * R); ctx.set_source_rgba(*SHADE, 0.32); ctx.fill()
    _ell(ctx, cx + 0.2 * R, cy - 0.72 * R, 0.9 * R, 0.16 * R); ctx.set_source_rgba(*SHADE, 0.25); ctx.fill()
    ctx.restore()
    _ell(ctx, cx + 0.52 * R, cy + 0.36 * R, 0.17 * R, 0.1 * R); ctx.set_source_rgba(0.9, 0.4, 0.35, 0.35); ctx.fill()
    ctx.move_to(cx + 0.86 * R, cy - 0.02 * R); ctx.line_to(cx + 1.05 * R, cy + 0.28 * R); ctx.line_to(cx + 0.84 * R, cy + 0.34 * R)
    ctx.set_line_width(lw); ctx.set_source_rgb(*shade(skin, 0.45)); ctx.stroke()
    open_k = {"fear": 1.35, "angry": 0.75, "determined": 0.82, "sad": 0.85, "shout": 1.0}.get(expr, 1.0)
    # nét mi và mày theo tỉ lệ đầu, mày cao hơn: nét cũ (≥1 px, ×1,4–1,5) làm mi và mày dính nhau thành
    # một dải đen như đeo kính ở mọi cỡ (21/12, P05)
    lid_w = 0.09 * R
    brow_w = 0.10 * R
    for i, (ex, s) in enumerate(((cx + 0.14 * R, 0.82), (cx + 0.6 * R, 1.0))):
        ey = cy + 0.02 * R
        ew, eh = 0.19 * R * s, 0.14 * R * open_k
        if blink or expr == "smile":
            up = eh if expr == "smile" else -eh * 0.3
            ctx.move_to(ex - ew, ey); ctx.curve_to(ex - ew / 2, ey - up, ex + ew / 2, ey - up, ex + ew, ey)
            ctx.set_line_width(lw * 1.3); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
        else:
            _ell(ctx, ex, ey, ew, eh); ctx.set_source_rgb(*WHITE); ctx.fill()
            ir = min(eh * 0.95, 0.11 * R * s)
            look = 0.05 * R if expr != "fear" else 0.0
            _circle(ctx, ex + look, ey, ir, (0.12, 0.07, 0.04), outline=False)
            _circle(ctx, ex + look + ir * 0.35, ey - ir * 0.4, ir * 0.32, WHITE, outline=False)
            ctx.move_to(ex - ew, ey); ctx.curve_to(ex - ew / 2, ey - eh * 1.4, ex + ew / 2, ey - eh * 1.4, ex + ew * 1.15, ey - eh * 0.2)
            ctx.set_line_width(lid_w); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
        inner = 0.0 if dead else {"angry": 0.14, "determined": 0.09, "shout": 0.1, "sad": -0.12,
                                   "fear": -0.13, "smile": -0.04}.get(expr, 0.0) * R
        by = cy - 0.33 * R - (0.06 * R if expr == "fear" else 0)
        if i == 1:
            o, n_ = (ex + 0.22 * R, by + 0.02 * R), (ex - 0.14 * R, by + inner)
        else:
            o, n_ = (ex - 0.2 * R, by + 0.03 * R), (ex + 0.13 * R, by + inner)
        _seg(ctx, o, n_, brow_w, HAIR, outline=False)
    _mouth(ctx, cx + 0.56 * R, cy + 0.58 * R, R, "X" if dead else mouth, expr, lw)
    ctx.move_to(cx - 1.0 * R, cy + 0.35 * R)
    ctx.curve_to(cx - 1.05 * R, cy - 0.9 * R, cx - 0.1 * R, cy - 1.35 * R, cx + 0.6 * R, cy - 0.98 * R)
    ctx.curve_to(cx + 0.85 * R, cy - 0.85 * R, cx + 0.9 * R, cy - 0.7 * R, cx + 0.86 * R, cy - 0.62 * R)
    ctx.curve_to(cx + 0.5 * R, cy - 0.7 * R, cx + 0.1 * R, cy - 0.66 * R, cx - 0.1 * R, cy - 0.45 * R)
    ctx.curve_to(cx - 0.25 * R, cy - 0.15 * R, cx - 0.38 * R, cy + 0.15 * R, cx - 0.55 * R, cy + 0.4 * R)
    ctx.close_path()
    _gfill(ctx, HAIR, cx - R, cy, cx + 0.5 * R, cy - R, lw=lw)
    ctx.arc(cx - 0.1 * R, cy - 0.4 * R, 0.62 * R, -2.4, -1.3)
    ctx.set_line_width(lw * 1.2); ctx.set_source_rgba(0.45, 0.35, 0.32, 0.7); ctx.stroke()
    _poly(ctx, [(cx - 0.98 * R, cy - 0.5 * R), (cx + 0.84 * R, cy - 0.72 * R), (cx + 0.8 * R, cy - 0.88 * R),
                (cx - 0.98 * R, cy - 0.68 * R)], red, lw=lw)
    _poly(ctx, [(cx - 0.95 * R, cy - 0.6 * R), (cx - 1.55 * R, cy - 0.15 * R), (cx - 1.4 * R, cy + 0.05 * R),
                (cx - 0.9 * R, cy - 0.4 * R)], shade(red, 0.7), lw=lw)
    _circle(ctx, cx - 0.5 * R, cy - 1.05 * R, 0.42 * R, HAIR, lw=lw)
    ctx.arc(cx - 0.42 * R, cy - 1.1 * R, 0.25 * R, -2.2, -0.6)
    ctx.set_line_width(lw); ctx.set_source_rgba(0.45, 0.35, 0.32, 0.8); ctx.stroke()
    p0, p1 = (cx - 1.15 * R, cy - 0.75 * R), (cx + 0.1 * R, cy - 1.45 * R)
    _seg(ctx, p0, p1, max(1.2, 0.08 * R), gold)
    _circle(ctx, p1[0], p1[1], 0.1 * R + 0.6, gold, lw=lw * 0.6)
    _seg(ctx, p1, (p1[0] + 0.04 * R, p1[1] + 0.35 * R), max(1, 0.06 * R), red, outline=False)


def _full(ctx, kit, anim, ph, expr, mouth):
    gold = hex2rgb("#F1C40F")
    cloth = hex2rgb(kit.get("mau_ao", "#8D4925"))
    red = hex2rgb(kit.get("mau_vien", "#E53935"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    p = pose(anim, ph, "slash")
    s = math.sin(TAU * ph)
    walking = anim in ("walk", "run")
    if anim == "attack":
        p["armF"] = pose(anim, (ph + 0.5) % 1, "slash")["armB"]
        if expr == "neutral":
            expr = "shout"
    elif walking:
        k = 1.0 if anim == "walk" else 1.6
        p["armF"] = (8 - 16 * k * s, 30 + 10 * k)
        p["armB"] = (14 + 16 * k * s, 22)
        if expr == "neutral":
            expr = "determined"
    elif anim == "idle":
        p["armF"] = (18, 40); p["armB"] = (8, 18)
    if anim == "die":
        expr = "sad"
    dead = anim == "dead" or (anim == "die" and ph > 0.7)
    drop = anim == "dead" or (anim == "die" and ph > 0.45)
    _shadow(ctx, 42 if p["rot"] else 22 + (3 * abs(s) if walking else 0), 0.3)
    if drop:
        for x in (18, 34):
            _sword(ctx, (x, -3), 95 - x * 0.3, red, gold, 30)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hsw = 1.5 * s if walking else 0.0          # lắc hông
    hip = (hsw, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    sh = (sh[0] - hsw * 0.6, sh[1])
    nod = (1.2 * math.cos(TAU * ph * 2)) if walking else 0.0   # đầu nảy trễ nhịp
    head = _pt(sh, 180 + lean, 14)
    head = (head[0], head[1] + nod)
    leg_c = shade(cloth, 0.75)
    sway = -7 * math.sin(TAU * ph - 0.8) if walking else -2 * s

    def arm(a, col, back):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _limb(ctx, sh, e, 7, col); _limb(ctx, e, h, 6, col)
        _seg(ctx, _pt(e, a[0] + a[1], 4), _pt(e, a[0] + a[1], 11), 6.5, shade(gold, 0.6 if back else 0.85))
        _circle(ctx, h[0], h[1], 3.2, shade(skin, 0.75 if back else 1.0), lw=1)
        return h, a[0] + a[1]

    def leg(lg, col, back):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 23)
        _limb(ctx, hip, k, 9, col); _limb(ctx, k, f, 8, col)
        for t in (0.3, 0.65):
            q = mix(k, f, t)
            _seg(ctx, (q[0] - 4, q[1] - 1), (q[0] + 4, q[1] + 1.5), 1, shade(col, 0.6), outline=False)
        iv = shade(IVORY, 0.78 if back else 1.0)
        _poly(ctx, [(f[0] - 4, f[1] - 3), (f[0] + 10, f[1] - 2), (f[0] + 10, f[1] + 1), (f[0] - 4, f[1] + 1)], iv, lw=1)
        _poly(ctx, [(f[0] - 3, f[1] + 1), (f[0] + 9, f[1] + 1), (f[0] + 9, f[1] + 4), (f[0] - 3, f[1] + 4)], shade(iv, 0.8), lw=0.8)

    _hair_back(ctx, head[0], head[1], 10, sway * 0.5)
    hB, aB = arm(p["armB"], shade(cloth, 0.65), True)
    if not drop:
        _sword(ctx, hB, aB, red, shade(gold, 0.75))
    leg(p["legB"], shade(leg_c, 0.72), True)
    _poly(ctx, [(sh[0] - 6, sh[1] + 4), (sh[0] - 2, sh[1] + 6), (hip[0] - 18 + sway, hip[1] + 34), (hip[0] - 28 + sway, hip[1] + 28)],
          shade(red, 0.7), lw=1.5)
    _gpoly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 17 + sway * 0.2, hip[1] + 24),
                 (hip[0] - 17 + sway * 0.3, hip[1] + 24)], cloth, 1.5)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 10 * n[0], hip[1] - 10 * n[1]), (hip[0] + 10 * n[0], hip[1] + 10 * n[1]),
             (sh[0] + 11 * n[0], sh[1] + 11 * n[1]), (sh[0] - 11 * n[0], sh[1] - 11 * n[1])]
    _gpoly(ctx, torso, gold)
    for i in (1, 2, 3):
        a1 = mix(torso[0], torso[3], i / 4); a2 = mix(torso[1], torso[2], i / 4)
        ctx.move_to(*a1); ctx.line_to(*a2)
    ctx.set_line_width(0.9); ctx.set_source_rgb(*shade(gold, 0.55)); ctx.stroke()
    _seg(ctx, mix(torso[1], torso[2], 0.15), mix(torso[1], torso[2], 0.85), 1.6, (1, 0.97, 0.75), outline=False)
    _ell(ctx, sh[0] + 1, sh[1] + 4, 9, 3); ctx.set_source_rgba(0.3, 0.15, 0.02, 0.4); ctx.fill()
    cm = mix(torso[2], torso[0], 0.38)
    _circle(ctx, cm[0] + 3, cm[1], 4, mix(gold, WHITE, 0.4), lw=1.2)
    _seg(ctx, torso[0], torso[1], 3.5, red)
    for dx in (-11, -3, 5):
        _gpoly(ctx, [(hip[0] + dx, hip[1]), (hip[0] + dx + 8, hip[1]), (hip[0] + dx + 9, hip[1] + 13), (hip[0] + dx - 1, hip[1] + 13)],
               shade(gold, 0.9), 1.2, core=False)
    leg(p["legF"], leg_c, False)
    _seg(ctx, sh, _pt(sh, 180 + lean, 6), 6, shade(skin, 0.8))
    _seg(ctx, (sh[0] - 5, sh[1] - 1), (sh[0] + 4, sh[1] + 4), 2.5, red, outline=False)
    blink = (not dead) and ((ph * 2.0) % 1.0) > 0.93 and anim == "idle"
    _face(ctx, head[0] + 1, head[1], 10, skin, red, gold, expr, mouth, blink or dead, dead)
    ctx.arc(sh[0], sh[1] + 2, 7, math.pi, TAU); ctx.close_path()
    _gfill(ctx, gold, sh[0] - 7, sh[1] + 2, sh[0] + 7, sh[1] - 5, lw=1.4)
    hF, aF = arm(p["armF"], cloth, False)
    if not drop:
        _sword(ctx, hF, aF, red, gold)
    ctx.restore()


def _bust(ctx, kit, ph, expr, mouth):
    gold = hex2rgb("#F1C40F")
    cloth = hex2rgb(kit.get("mau_ao", "#8D4925"))
    red = hex2rgb(kit.get("mau_vien", "#E53935"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    breath = 1.2 * math.sin(TAU * ph)
    lean = {"shout": 4, "angry": 2, "fear": -4, "sad": -1}.get(expr, 0)
    ctx.save()
    ctx.translate(lean, breath * 0.5)
    hx, hy = 6 + lean * 0.5, -60
    # song kiếm sau lưng: lưỡi thép, chắn tay vàng, chuôi bọc đỏ, đốc tròn
    for dx, ang in ((-4, -28), (8, -16)):
        a = math.radians(ang)
        d = (math.sin(a), -math.cos(a))
        base = (-24 + dx, 0)
        guard = (base[0] + d[0] * 18, base[1] + d[1] * 18)
        top = (base[0] + d[0] * 40, base[1] + d[1] * 40)
        _seg(ctx, base, guard, 6, shade(IRON, 0.75))
        _seg(ctx, guard, top, 4.5, (0.45, 0.12, 0.08))
        _seg(ctx, (guard[0] - 7 * d[1], guard[1] + 7 * d[0]), (guard[0] + 7 * d[1], guard[1] - 7 * d[0]), 3.5, gold)
        _circle(ctx, top[0], top[1], 3.5, gold, lw=1.2)
        _seg(ctx, top, (top[0] - 7, top[1] + 14), 2.5, red, outline=False)
    _hair_back(ctx, hx, hy, 24, -3 * math.sin(TAU * ph))
    # cánh tay (tay áo) hai bên, thon dần xuống
    for sx, k in ((-1, 0.7), (1, 1.0)):
        _gpoly(ctx, [(sx * 30, -24), (sx * 46, -14), (sx * 44, 70), (sx * 30, 70)], shade(cloth, k), 2)
    # thân giáp: vai rộng, eo thon
    body = [(-36, -26), (38, -26), (34, 10), (26, 70), (-24, 70), (-32, 10)]
    _gpoly(ctx, body, gold, 2.2)
    ctx.save(); _path(ctx, body); ctx.clip()
    for r in range(5):
        y = -8 + r * 14
        for j in range(5):
            x = -26 + j * 13 + (6 if r % 2 else 0)
            ctx.new_sub_path(); ctx.arc(x, y, 6.5, 0.25, math.pi - 0.25)
    ctx.set_line_width(1.3); ctx.set_source_rgb(*shade(gold, 0.55)); ctx.stroke()
    _ell(ctx, 4, -20, 24, 9); ctx.set_source_rgba(0.3, 0.15, 0.02, 0.4); ctx.fill()
    ctx.restore()
    _seg(ctx, (36, -20), (32, 8), 2, (1, 0.97, 0.75), outline=False)
    _circle(ctx, 8, 14, 11, mix(gold, WHITE, 0.35), lw=2)
    _circle(ctx, 11, 11, 4, mix(gold, WHITE, 0.75), outline=False)
    _seg(ctx, (-25, 58), (27, 58), 7, red)
    _poly(ctx, [(-16, -28), (-4, -28), (10, 2), (4, 6)], red, lw=1.5)
    _poly(ctx, [(16, -28), (6, -28), (2, -6), (8, -2)], shade(red, 0.85), lw=1.5)
    for sx, k in ((-36, 0.72), (38, 1.0)):
        ctx.arc(sx, -16, 13, math.pi, TAU); ctx.close_path()
        _gfill(ctx, shade(gold, k), sx - 13, -16, sx + 13, -29, lw=2)
    _gpoly(ctx, [(-8, -46), (14, -46), (13, -26), (-7, -26)], skin, 1.8)
    _ell(ctx, 4, -40, 12, 4); ctx.set_source_rgba(0.2, 0.08, 0.04, 0.45); ctx.fill()
    blink = (ph % 1.0) > 0.94 and expr not in ("shout", "fear")
    _face(ctx, hx, hy, 24, skin, red, gold, expr, mouth, blink)
    ctx.arc(hx + 2, hy - 2, 23, -1.2, 0.3)
    ctx.set_line_width(1.6); ctx.set_source_rgba(1, 0.95, 0.75, 0.45); ctx.stroke()
    if expr == "fear":
        _ell(ctx, hx + 20, hy - 22, 2, 3.5); ctx.set_source_rgba(0.7, 0.85, 1.0, 0.8); ctx.fill()
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 = 1,8 m.
       view="bust": cận cảnh nửa người, gốc ở giữa ngực, đầu cao ~60 đơn vị."""
    kit = kit or {}
    ph = ph % 1.0
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
