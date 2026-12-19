# -*- coding: utf-8 -*-
"""NV037 - Phùng Hưng (Bố Cái Đại Vương). Cắt giấy 2D, ánh sáng từ trên-trái."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV037", "ten": "Phùng Hưng", "height": 1.08}

TAU = math.tau
WRAP = (0.09, 0.08, 0.08)
HAIR = (0.11, 0.08, 0.07)
IRON = (0.24, 0.24, 0.27)
SASH = hex2rgb("#6E2C00")
WARM = (1.0, 0.95, 0.85)
LIP = (0.55, 0.22, 0.16)

EXPR = {  # brow_in_dy, brow_out_dy, eye_open, mouth_curve, extra_open, brow_tilt_scale
    "neutral": (0.0, 0.0, 1.0, 0.0, 0.0),
    "angry": (2.6, -1.8, 0.7, -1.2, 0.0),
    "determined": (1.5, -0.8, 0.85, -0.5, 0.0),
    "sad": (-2.4, 1.6, 0.75, -1.4, 0.0),
    "shout": (2.4, -2.0, 1.15, -0.6, 2.2),
    "smile": (-0.6, -0.8, 0.55, 1.6, 0.0),
    "fear": (-2.4, 0.4, 1.4, -0.9, 1.0),
}
# (độ mở, độ rộng, kiểu)
MOUTH = {"X": (0.0, 5.0, "x"), "A": (5.2, 5.8, "a"), "E": (2.8, 7.0, "e"), "I": (1.4, 7.2, "i"),
         "O": (4.6, 3.8, "o"), "U": (2.2, 2.4, "u"), "F": (1.6, 5.4, "f")}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _grad(ctx, x0, y0, x1, y1, col, k=0.6):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    g.add_color_stop_rgb(0.0, *mix(col, WARM, 0.25))
    g.add_color_stop_rgb(0.42, *col)
    g.add_color_stop_rgb(1.0, *shade(col, k))
    ctx.set_source(g)


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _gpoly(ctx, pts, col, lw=2.0, k=0.6):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    _path(ctx, pts)
    _grad(ctx, min(xs), min(ys), max(xs), max(ys), col, k)
    ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _gell(ctx, x, y, rx, ry, col, lw=2.0, k=0.6):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _grad(ctx, x - rx, y - ry, x + rx, y + ry, col, k)
    ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _limb(ctx, p, q, w, col):
    _seg(ctx, p, q, w, col)
    dx, dy = q[0] - p[0], q[1] - p[1]
    L = math.hypot(dx, dy) or 1.0
    n = (-dy / L, dx / L)
    if n[0] + n[1] < 0:
        n = (-n[0], -n[1])
    o = w * 0.24
    ctx.set_line_cap(1)
    ctx.set_line_width(w * 0.38); _c(ctx, shade(col, 0.68))
    ctx.move_to(p[0] + n[0] * o, p[1] + n[1] * o); ctx.line_to(q[0] + n[0] * o, q[1] + n[1] * o); ctx.stroke()
    ctx.set_line_width(w * 0.2); _c(ctx, mix(col, WARM, 0.32))
    ctx.move_to(p[0] - n[0] * o, p[1] - n[1] * o); ctx.line_to(q[0] - n[0] * o, q[1] - n[1] * o); ctx.stroke()


def _shadow(ctx, w, a=0.32):
    ctx.save(); ctx.translate(6, 1); ctx.scale(w, 5); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0.05, 0.03, 0.02, a); ctx.fill()


# ------------------------------------------------------------------ miệng
def _mouth(ctx, mouth, expr, curve, extra, skin):
    h, w, kind = MOUTH.get(mouth, MOUTH["X"])
    if h > 0 or extra > 0.9:
        h += extra
    cx, cy = 5.4, 8.4
    # khoảng da quanh miệng (cạo ria hai bên) để miệng nổi trên râu
    ctx.save(); ctx.translate(cx, cy + h * 0.2); ctx.scale(w / 2 + 1.6, h / 2 + 2.0)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, shade(skin, 0.85)); ctx.fill()
    cy0 = cy - curve * 0.9
    if h < 0.3:
        ctx.move_to(cx - w / 2, cy0); ctx.curve_to(cx - 1, cy + curve * 0.6, cx + 1, cy + curve * 0.6, cx + w / 2, cy0)
        ctx.set_line_width(1.5); _c(ctx, (0.30, 0.06, 0.05)); ctx.stroke()
        ctx.move_to(cx - w / 3, cy + 1.4); ctx.curve_to(cx, cy + 2.2, cx, cy + 2.2, cx + w / 3, cy + 1.4)
        ctx.set_line_width(1.1); _c(ctx, LIP); ctx.stroke()
    else:
        if kind in ("o", "u"):
            ctx.save(); ctx.translate(cx, cy + h * 0.15); ctx.scale(w / 2, h / 2 + 0.4)
            ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        else:
            ctx.move_to(cx - w / 2, cy0)
            ctx.curve_to(cx - w / 3, cy - h * 0.45, cx + w / 3, cy - h * 0.45, cx + w / 2, cy0)
            ctx.curve_to(cx + w / 3, cy + h * 0.95, cx - w / 3, cy + h * 0.95, cx - w / 2, cy0)
            ctx.close_path()
        _c(ctx, (0.26, 0.04, 0.03)); ctx.fill_preserve()
        ctx.save(); ctx.clip_preserve()
        if kind in ("a", "e", "i", "f") or expr == "shout":
            ctx.rectangle(cx - w, cy - h, w * 2, h * 0.55 + 0.5); _c(ctx, (0.97, 0.95, 0.88)); ctx.fill()
        if kind in ("e", "i"):
            ctx.rectangle(cx - w, cy + h * 0.45, w * 2, h); _c(ctx, (0.9, 0.88, 0.8)); ctx.fill()
        if kind in ("a", "o") or h > 3.5:
            ctx.arc(cx + 0.3, cy + h * 0.75, w * 0.38, 0, TAU); _c(ctx, (0.85, 0.38, 0.34)); ctx.fill()
        ctx.restore()
        lw = 2.0 if kind in ("o", "u") else 1.2
        ctx.set_line_width(lw); _c(ctx, LIP); ctx.stroke()
        if kind == "f":  # răng trên chạm môi dưới
            ctx.move_to(cx - w / 2, cy + 1.0); ctx.curve_to(cx, cy + 2.6, cx, cy + 2.6, cx + w / 2, cy + 1.0)
            ctx.set_line_width(1.8); _c(ctx, mix(LIP, skin, 0.4)); ctx.stroke()
        if kind == "u":  # môi chu ra
            _circle(ctx, cx + w * 0.6 + 0.6, cy + 0.3, 1.0, mix(LIP, skin, 0.4), outline=False)
    # ria mép rủ hai bên miệng
    for sx in (-1, 1):
        ctx.move_to(cx, cy - 2.8 - h * 0.25)
        ctx.curve_to(cx + sx * 2, cy - 3.4 - h * 0.25, cx + sx * 3.6, cy - 2.6, cx + sx * (w / 2 + 1.4), cy + 1.6 - curve * 0.5)
        ctx.set_line_width(1.4); _c(ctx, HAIR); ctx.stroke()


# ------------------------------------------------------------------ đầu
def _head(ctx, kit, expr="neutral", mouth="X", ph=0.0, blink=True):
    """đầu quanh tâm (0,0), bán kính ~10, nhìn 3/4 sang phải."""
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    bi, bo, eo, curve, extra = EXPR.get(expr, EXPR["neutral"])
    if blink and (ph * 2.0) % 1.0 < 0.035:
        eo = 0.1
    _gell(ctx, -3.8, 1.2, 2.2, 3.0, skin, lw=1.2)
    _gell(ctx, 0.3, -0.5, 9.8, 10.4, skin, lw=1.8)
    _gpoly(ctx, [(-5.5, 3), (9.2, 2.5), (9.8, 9.0), (5.5, 13.0), (-1.5, 10.6)], skin, lw=1.6)
    ctx.move_to(-5, 3.4); ctx.line_to(9, 2.9); ctx.set_line_width(4); _c(ctx, skin); ctx.stroke()
    # mặt tối dưới-phải + viền sáng trên-trái
    ctx.save(); ctx.translate(0.3, -0.5); ctx.scale(9.6, 10.2); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.clip()
    ctx.arc(-4.5, -5.5, 12.5, 0, TAU); ctx.arc_negative(9, 10, 30, 0, -TAU)
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    ctx.set_source_rgba(0.25, 0.1, 0.04, 0.3); ctx.fill()
    ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
    ctx.reset_clip()
    ctx.arc(0.3, -0.5, 8.8, math.radians(150), math.radians(215))
    ctx.set_line_width(1.0); _c(ctx, mix(skin, WARM, 0.55), 0.8); ctx.stroke()
    # râu quai nón
    _gpoly(ctx, [(-3.8, 3.2), (-1.5, 7.5), (1.2, 9.6), (2.0, 12.4), (8.6, 12.4), (9.4, 8.6), (10.2, 9.2),
                 (8.0, 14.8), (3.5, 17.4), (-1.0, 14.4), (-4.5, 8.5)], HAIR, lw=1.3, k=0.5)
    for i in range(4):
        x = -1 + i * 2.6
        _seg(ctx, (x, 13 + i * 0.3), (x - 0.6, 16 - abs(i - 1.5)), 0.6, (0.3, 0.23, 0.17), outline=False)
    _mouth(ctx, mouth, expr, curve, extra, skin)
    # mũi
    _gpoly(ctx, [(8.0, -1.4), (11.5, 3.4), (10.3, 4.5), (8.0, 4.1)], skin, lw=1.0)
    _circle(ctx, 9.5, 3.8, 0.6, (0.25, 0.12, 0.06), outline=False)
    if curve > 0.5:
        ctx.move_to(7.4, 4.6); ctx.curve_to(6.6, 6.0, 6.8, 7.0, 7.4, 7.6)
        ctx.set_line_width(0.7); _c(ctx, shade(skin, 0.6)); ctx.stroke()
    # khăn đen: mép dưới cao, chừa trán cho lông mày
    ctx.move_to(-10.6, 0.5)
    ctx.arc(0.3, -1.0, 10.9, math.radians(166), math.radians(328))
    ctx.curve_to(5, -10.2, -2, -10.4, -6.8, -4.0)
    ctx.close_path()
    _grad(ctx, -10, -12, 9, 2, WRAP, 0.55); ctx.fill_preserve()
    ctx.set_line_width(1.6); _c(ctx, OUTLINE); ctx.stroke()
    for i in range(3):
        ctx.move_to(-7 + i * 3, -10.4 + i * 0.4); ctx.curve_to(-3 + i * 3, -11.6, 2 + i * 2, -11, 6 + i, -9.8)
        ctx.set_line_width(0.6); _c(ctx, (0.32, 0.3, 0.28)); ctx.stroke()
    fl = math.sin(ph * TAU) * 1.5
    _seg(ctx, (-10, -3), (-17, 3 + fl), 2.4, WRAP)
    _seg(ctx, (-10, -2), (-15.5, 6.5 - fl), 2.0, shade(WRAP, 1.6))
    _circle(ctx, -10.2, -2.8, 2.3, WRAP, lw=1.0)
    # bóng khăn đổ trên trán
    ctx.move_to(-5, -4.6); ctx.curve_to(0, -8.6, 5, -8.8, 9.6, -6.0)
    ctx.set_line_width(1.2); ctx.set_source_rgba(0.2, 0.08, 0.03, 0.35); ctx.stroke()
    # mắt + lông mày
    for ex, ew, inner in ((1.0, 2.6, 1), (6.3, 3.3, -1)):
        ey = -1.4
        hh = 2.2 * eo
        ctx.save(); ctx.translate(ex, ey); ctx.scale(ew, max(0.2, hh)); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _c(ctx, (0.98, 0.95, 0.88)); ctx.fill_preserve(); ctx.set_line_width(0.9); _c(ctx, OUTLINE); ctx.stroke()
        if eo > 0.3:
            pr = 1.55 if expr != "fear" else 0.95
            _circle(ctx, ex + 0.8, ey + 0.15, min(pr, hh + 0.1), (0.13, 0.07, 0.04), outline=False)
            _circle(ctx, ex + 0.3, ey - 0.5, 0.45, (1, 1, 1), outline=False)
        _seg(ctx, (ex - ew, ey - hh * 0.8), (ex + ew, ey - hh * 0.8), 1.1, OUTLINE, outline=False)
        bx0, bx1 = ex - ew - 0.6, ex + ew + 0.7
        y_in, y_out = -5.6 + bi * 0.9, -5.6 + bo * 0.9
        y0, y1 = (y_out, y_in) if inner == 1 else (y_in, y_out)
        _poly(ctx, [(bx0, y0 - 1.2), (bx1, y1 - 1.2), (bx1, y1 + 0.6), (bx0, y0 + 0.6)], HAIR, lw=0.6)
    if bi > 1.0:
        _seg(ctx, (3.7, -4.6), (3.5, -2.8), 0.7, shade(skin, 0.5), outline=False)
    if bi < -1.0:
        _seg(ctx, (2.0, -8.0), (5.2, -8.2), 0.6, shade(skin, 0.6), outline=False)


# ------------------------------------------------------------------ gậy sắt
def _staff(ctx, a, b, w=4.0):
    _seg(ctx, a, b, w, IRON)
    _seg(ctx, (a[0] - 0.8, a[1] - 0.8), (b[0] - 0.8, b[1] - 0.8), w * 0.3, (0.6, 0.6, 0.64), outline=False)
    for t in (0.0, 0.33, 0.66, 1.0):
        p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        _circle(ctx, p[0], p[1], w * 0.75, (0.32, 0.31, 0.33), lw=1.0)


# ------------------------------------------------------------------ toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#4E342E"))
    armor = hex2rgb(kit.get("mau_giap", "#3E2723"))
    trim = hex2rgb(kit.get("mau_vien", "#FF7043"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    pants = shade(cloth, 0.75)
    wrap = (0.25, 0.2, 0.15)
    p = pose(anim, ph, "thrust")
    if expr == "neutral":
        expr = {"attack": "shout", "run": "determined", "die": "fear", "dead": "sad"}.get(anim, expr)
    if anim == "attack" and mouth == "X" and 0.15 < ph < 0.6:
        mouth = "A"
    nod = 0.0
    if anim == "idle":
        p["legF"] = (12, 4); p["legB"] = (-10, 4)
        p["bob"] = 0.9 * math.sin(TAU * ph)
        p["armB"] = (28 + 3 * math.sin(TAU * ph), 30)
    elif anim == "attack":
        nod = 8 * math.sin(math.pi * min(1.0, ph / 0.55)) if ph < 0.55 else 0
    if anim == "die":
        p["legF"] = (25 * ph, 10 + 30 * ph); p["legB"] = (-5, 10 + 20 * ph)
    H = META["height"]
    ctx.save()
    ctx.scale(H, H)
    _shadow(ctx, 30 + (40 * min(1.0, ph * 1.3) if anim == "die" else (40 if anim == "dead" else 0)))
    drop = anim == "dead" or (anim == "die" and ph > 0.55)
    if drop:
        _staff(ctx, (-20, -3), (85, -5), 4)
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 31)
    head = _pt(sh, 180 + lean, 15)
    nv = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, dim):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _limb(ctx, hip, k, 11, shade(pants, dim))
        _limb(ctx, k, f, 8, shade(skin, dim))
        _limb(ctx, mix(k, f, 0.35), mix(k, f, 0.85), 8.5, shade(wrap, dim))
        _poly(ctx, [(f[0] - 4, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 10, f[1] + 2), (f[0] - 4, f[1] + 2)],
              shade((0.62, 0.5, 0.28), dim), lw=1)

    def arm(a, dim):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _limb(ctx, sh, e, 10, shade(skin, dim))
        _limb(ctx, e, h, 8.5, shade(skin, dim))
        _circle(ctx, h[0], h[1], 4.4, shade(skin, dim * 0.95), lw=1.2)
        return h

    hB = arm(p["armB"], 0.8)
    if anim != "attack" and not drop:
        _staff(ctx, (hB[0] + 3, hB[1] - 70), (hB[0] + 6, hB[1] + 46))
    leg(p["legB"], 0.8)
    _seg(ctx, (hip[0] - 4, hip[1] - 2), (hip[0] - 30, hip[1] + 22), 4.5, (0.3, 0.18, 0.1))
    torso = [(hip[0] - 12 * nv[0], hip[1] - 12 * nv[1]), (hip[0] + 13 * nv[0], hip[1] + 13 * nv[1]),
             (sh[0] + 15 * nv[0], sh[1] + 15 * nv[1]), (sh[0] - 13 * nv[0], sh[1] - 13 * nv[1])]
    _gpoly(ctx, torso, cloth, lw=2.2)
    vest = [mix(torso[0], torso[3], 0.25), mix(torso[1], torso[2], 0.25), torso[2], torso[3]]
    _gpoly(ctx, vest, armor, lw=1.4, k=0.5)
    for i in range(1, 4):
        _seg(ctx, mix(vest[0], vest[3], i / 4), mix(vest[1], vest[2], i / 4), 0.9, shade(armor, 0.62), outline=False)
    _seg(ctx, mix(torso[3], torso[2], 0.45), mix(torso[0], torso[1], 0.75), 2.5, trim)
    _gpoly(ctx, [(hip[0] - 13, hip[1] - 3), (hip[0] + 13, hip[1] - 3), (hip[0] + 16, hip[1] + 14), (hip[0] - 16, hip[1] + 14)],
           shade(cloth, 0.92), lw=1.5)
    _seg(ctx, (hip[0] - 13, hip[1] - 2), (hip[0] + 13, hip[1] - 2), 4.5, SASH)
    _seg(ctx, (hip[0] + 9, hip[1] - 1), (hip[0] + 12, hip[1] + 12), 2.5, SASH)
    leg(p["legF"], 1.0)
    _limb(ctx, sh, _pt(sh, 180 + lean, 6), 9, skin)
    ctx.save(); ctx.translate(*head); ctx.rotate(math.radians(lean * 0.5 - nod))
    _head(ctx, kit, expr, mouth, ph, blink=anim in ("idle", "walk"))
    ctx.restore()
    hF = arm(p["armF"], 1.0)
    if anim == "attack":
        dx, dy = hF[0] - hB[0], hF[1] - hB[1]
        L = math.hypot(dx, dy) or 1.0
        u = (dx / L, dy / L) if L > 4 else (1.0, -0.15)
        _staff(ctx, (hB[0] - u[0] * 40, hB[1] - u[1] * 40), (hF[0] + u[0] * 70, hF[1] + u[1] * 70))
        _circle(ctx, hF[0], hF[1], 4.4, skin, lw=1.2)
    elif anim == "die" and not drop:
        _circle(ctx, hB[0], hB[1], 4.4, shade(skin, 0.8), lw=1.2)
    ctx.restore()


# ------------------------------------------------------------------ cận cảnh
def _bust(ctx, kit, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#4E342E"))
    armor = hex2rgb(kit.get("mau_giap", "#3E2723"))
    trim = hex2rgb(kit.get("mau_vien", "#FF7043"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    br = 1.2 * math.sin(ph * TAU)
    tilt = {"shout": -7, "sad": 8, "fear": -4, "angry": 4, "determined": 2, "smile": -3}.get(expr, 0)
    sq = {"angry": 2, "shout": -2, "fear": 4, "sad": 4}.get(expr, 0)
    ctx.save()
    ctx.translate(-4 if expr == "fear" else 0, 0)
    # gậy chéo sau lưng, đầu dưới chìm sau thân
    _staff(ctx, (-22, 20), (52, -125), 7)
    for sx, dim in ((-1, 0.8), (1, 1.0)):
        x0 = 42 * sx
        y0 = -24 + br + sq
        _gpoly(ctx, [(x0 - 12, y0 + 2), (x0 + 12, y0 + 2), (x0 + 8 * sx + 3, 50), (x0 - 8 + 3 * sx, 50)],
               shade(skin, dim), lw=2)
        _gell(ctx, x0, y0, 14, 14, shade(skin, dim), lw=2)
        _seg(ctx, (x0 + 4, y0 + 6), (x0 + 3, 40), 3.5, shade(skin, 0.68 * dim), outline=False)
    _gpoly(ctx, [(-36, 50), (-40, -18 + br + sq), (-28, -36 + br + sq), (-10, -44 + br), (14, -44 + br),
                 (32, -36 + br + sq), (42, -18 + br + sq), (38, 50)], cloth, lw=2.4)
    # mặt tối bên phải thân
    _path(ctx, [(14, -44 + br), (32, -36 + br + sq), (42, -18 + br + sq), (38, 50), (16, 50)])
    ctx.set_source_rgba(0.1, 0.04, 0.02, 0.3); ctx.fill()
    _gpoly(ctx, [(-36, 50), (-39, -10 + br), (-28, -32 + br), (-14, -38 + br), (-4, 50)], armor, lw=1.4, k=0.5)
    for y in (-18, -2, 14, 30):
        _seg(ctx, (-37, y + br * 0.5), (-6, y + 2), 1.0, shade(armor, 0.6), outline=False)
    _gpoly(ctx, [(-9, -38 + br), (15, -38 + br), (12, -58), (-7, -58)], skin, lw=1.8)
    # bóng cằm đổ xuống cổ và ngực
    ctx.save(); ctx.translate(10, -44 + br); ctx.scale(17, 7); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0.12, 0.05, 0.02, 0.45); ctx.fill()
    _seg(ctx, (-10, -42 + br), (16, 8), 5, trim)
    _seg(ctx, (14, -42 + br), (4, -18), 4, shade(trim, 0.75))
    _seg(ctx, (-38, 38), (38, 38), 9, SASH)
    ctx.move_to(-39, -16 + br + sq); ctx.line_to(-27, -34 + br + sq); ctx.line_to(-10, -42 + br)
    ctx.set_line_width(1.8); _c(ctx, mix(cloth, WARM, 0.55), 0.85); ctx.stroke()
    ctx.save()
    ctx.translate(2, -80 + br * 0.5 + (3 if expr == "sad" else 0))
    ctx.rotate(math.radians(tilt))
    ctx.scale(2.7, 2.7)
    _head(ctx, kit, expr, mouth, ph, blink=True)
    ctx.restore()
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc = điểm chạm đất, quay phải, 100 đơn vị = 1,8 m.
       anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
       view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao ~60 đơn vị.
       expr: neutral | angry | determined | sad | shout | smile | fear
       mouth: X (m,b,p) | A (a,ă,â) | E (e,ê) | I (i,y) | O (o,ô,ơ) | U (u,ư) | F (ph,v)."""
    kit = kit or {}
    ph = ph % 1.0
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in MOUTH:
        mouth = "X"
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
