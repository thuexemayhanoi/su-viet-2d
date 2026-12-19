# -*- coding: utf-8 -*-
"""NV154 – Vương Thông, Tổng binh quân Minh (1426). Kiêu ngạo rồi suy sụp."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV154", "ten": "Vương Thông", "height": 1.02}
TAU = math.tau
LIGHT = (0.75, -0.66)
WARM = (1.0, 0.93, 0.78)
HAIR = (0.09, 0.07, 0.06)
CHAR = hex2rgb("#7B241C")
BRASS = (0.80, 0.63, 0.28)
BOOT = (0.12, 0.09, 0.08)
SHD = (0.25, 0.1, 0.05)


def _rgb(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _grad(pts, rgb, k=0.3, d=0.55):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
    r = max(max(xs) - min(xs), max(ys) - min(ys)) * 0.5 + 1
    g = cairo.LinearGradient(cx + LIGHT[0] * r, cy + LIGHT[1] * r, cx - LIGHT[0] * r, cy - LIGHT[1] * r)
    g.add_color_stop_rgb(0, *mix(rgb, WARM, k)); g.add_color_stop_rgb(0.45, *rgb); g.add_color_stop_rgb(1, *shade(rgb, d))
    return g


def _gpoly(ctx, pts, rgb, lw=2.0, k=0.3, d=0.55):
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    ctx.set_source(_grad(pts, rgb, k, d)); ctx.fill_preserve()
    ctx.set_line_width(lw); _rgb(ctx, OUTLINE); ctx.stroke()


def _gseg(ctx, p, q, w, rgb):
    _seg(ctx, p, q, w, rgb)
    o = (-LIGHT[0] * w * 0.25, -LIGHT[1] * w * 0.25)
    _seg(ctx, (p[0] + o[0], p[1] + o[1]), (q[0] + o[0], q[1] + o[1]), w * 0.45, shade(rgb, 0.68), outline=False)


def _gell(ctx, cx, cy, rx, ry, rgb, lw=2.0, k=0.35):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    g = cairo.LinearGradient(cx + LIGHT[0] * rx, cy + LIGHT[1] * ry, cx - LIGHT[0] * rx, cy - LIGHT[1] * ry)
    g.add_color_stop_rgb(0, *mix(rgb, WARM, k)); g.add_color_stop_rgb(0.5, *rgb); g.add_color_stop_rgb(1, *shade(rgb, 0.58))
    ctx.set_source(g); ctx.fill_preserve()
    ctx.set_line_width(lw); _rgb(ctx, OUTLINE); ctx.stroke()


OPEN = dict(neutral=0.75, angry=0.8, determined=0.7, sad=0.6, shout=1.1, smile=0.5, fear=1.35, dead=0.0)
BROW = dict(neutral=(-0.3, -1.2), angry=(1.4, -0.7), determined=(0.8, -0.2), sad=(-1.4, 0.8),
            shout=(1.6, -0.9), smile=(-0.5, -0.6), fear=(-1.7, -0.3), dead=(-0.4, 0.4))
# viseme tiếng Việt: (rộng, mở)
VIS = dict(X=(3.4, 0.0), A=(4.6, 4.4), E=(5.2, 2.2), I=(5.4, 1.1), O=(2.9, 3.8), U=(1.7, 1.9), F=(4.0, 0.8))


def _helmet(ctx, lw, kit):
    metal = hex2rgb(kit.get("mau_giap", "#757575"))
    tas = hex2rgb(kit.get("mau_co", "#B71C1C"))
    _gpoly(ctx, [(-10.5, -3), (-6, -3), (-5, 8), (-12.5, 9.5)], shade(metal, 0.8), lw)
    for i in range(4):
        y = -1 + i * 2.6
        ctx.move_to(-11 + i * 0.3, y); ctx.line_to(-5.6, y)
    ctx.set_line_width(lw * 0.4); _rgb(ctx, shade(metal, 0.5)); ctx.stroke()
    for i, a in enumerate((150, 165, 180, 140)):
        e = _pt((0, -18), a + 40, 7 + i % 2 * 2)
        _seg(ctx, (0, -18), (e[0] - 4, e[1]), lw * 0.9, mix(tas, WARM, 0.15 * (i % 2)), outline=False)
    _seg(ctx, (0, -12), (0, -19), lw * 1.3, metal)
    _circle(ctx, 0, -19.5, 1.6, BRASS, lw=lw * 0.6)
    ctx.move_to(-10.8, -3); ctx.arc(0, -3, 10.8, math.pi, TAU); ctx.close_path()
    ctx.set_source(_grad([(-10.8, -3), (10.8, -3), (0, -14)], metal, 0.45, 0.45)); ctx.fill_preserve()
    ctx.set_line_width(lw); _rgb(ctx, OUTLINE); ctx.stroke()
    _seg(ctx, (2, -12.5), (7, -8), lw * 0.8, mix(metal, (1, 1, 1), 0.6), outline=False)
    _poly(ctx, [(-11.5, -4.2), (12.5, -4.2), (13.5, -1.6), (-11, -1.6)], shade(BRASS, 0.85), lw=lw * 0.8)
    _poly(ctx, [(7, -2), (14.5, -1.6), (11, 0.2), (7, 0.2)], shade(metal, 0.7), lw=lw * 0.7)
    ctx.rectangle(-9, -1.6, 18, 2.4); _rgb(ctx, SHD, 0.3); ctx.fill()


def _face(ctx, cx, cy, s, expr, mouth, ph, kit, tilt=0.0):
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    lw = 2.2 / s + 0.25
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s); ctx.rotate(math.radians(tilt))
    _gell(ctx, -4.2, 1.5, 2.0, 3.0, shade(skin, 0.85), lw)
    _gell(ctx, 0.5, 0.5, 9.2, 11.0, skin, lw, k=0.4)
    # mặt tối phía sau (không clip: hình lưỡi liềm)
    ctx.move_to(-3.5, -7); ctx.curve_to(-8.5, -2, -8, 8, -1, 11.2); ctx.curve_to(-4, 6, -4.5, -2, -3.5, -7)
    _rgb(ctx, SHD, 0.28); ctx.fill()
    ctx.save(); ctx.translate(0.5, 0.5); ctx.scale(9.2, 11.0)
    ctx.arc(0, 0, 0.93, math.radians(-60), math.radians(20)); ctx.restore()
    ctx.set_line_width(lw * 0.9); _rgb(ctx, WARM, 0.7); ctx.stroke()
    if expr in ("angry", "shout"):
        ctx.arc(6, 3, 2.4, 0, TAU); _rgb(ctx, (0.85, 0.2, 0.15), 0.28); ctx.fill()
    if expr in ("sad", "fear", "dead"):
        ctx.arc(5.5, 3, 2.6, 0, TAU); _rgb(ctx, (0.55, 0.65, 0.6), 0.18); ctx.fill()
    op = OPEN.get(expr, 0.75)
    blink = 0.15 if (ph > 0.94 and expr not in ("fear", "dead")) else 1.0
    for ex, rx in ((1.4, 1.4), (6.3, 1.9)):
        if op == 0:
            ctx.move_to(ex - rx, -0.6); ctx.curve_to(ex - 0.5, 0.4, ex + 0.5, 0.4, ex + rx, -0.6)
            ctx.set_line_width(lw * 0.8); _rgb(ctx, HAIR); ctx.stroke()
        else:
            ry = max(0.15, 1.2 * op * blink)
            ctx.save(); ctx.translate(ex, -1); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
            _rgb(ctx, (0.97, 0.95, 0.9)); ctx.fill()
            if blink > 0.5:
                pr = 0.55 if expr == "fear" else 0.85
                dx = -0.5 if expr in ("sad", "fear") else 0.35
                _circle(ctx, ex + dx, -1 + (0.3 if expr == "sad" else 0), min(pr, ry + 0.1), (0.06, 0.04, 0.03), outline=False)
                _circle(ctx, ex + dx + 0.35, -1.35, 0.25, (1, 1, 1), outline=False)
            _seg(ctx, (ex - rx - 0.2, -1 - ry * 0.5), (ex + rx + 0.2, -1 - ry), lw * 0.75, HAIR, outline=False)
        if expr in ("sad", "fear", "dead"):
            _seg(ctx, (ex - rx * 0.8, 0.9), (ex + rx * 0.8, 1.2), lw * 0.35, (0.45, 0.25, 0.2), outline=False)
    di, do = BROW.get(expr, (0, 0))
    for (xi, xo) in ((2.8, -0.4), (4.9, 8.4)):
        _seg(ctx, (xi, -3.4 + di), (xo, -3.6 + do + (0.6 if xo < 0 else 0)), lw * 1.2, HAIR, outline=False)
    _gpoly(ctx, [(7.6, -2.2), (10.9, 3.0), (10.0, 3.9), (8.0, 3.6)], skin, lw * 0.8, k=0.45)
    ctx.move_to(8.0, 3.9); ctx.line_to(10.0, 4.0); ctx.line_to(8.6, 5.0); ctx.close_path()
    _rgb(ctx, SHD, 0.35); ctx.fill()
    # miệng
    w, h = VIS.get(mouth, VIS["X"])
    if expr == "dead":
        w, h = 3.0, 1.0
    curve = {"smile": -1.1, "sad": 1.0, "fear": 0.8, "angry": 0.7, "neutral": -0.3, "determined": 0.2}.get(expr, 0.0)
    if expr == "shout":
        w, h = w * 1.2, h * 1.3 + 1.8
    elif expr == "fear":
        h = h * 1.15 + 0.5
    mx, my = 6.2, 7.0
    l, r = (mx - w * 0.45, my + curve), (mx + w * 0.55, my + curve * 0.8)
    if h < 0.3:
        ctx.move_to(*l); ctx.curve_to(mx - 0.5, my - curve * 0.3, mx + 0.5, my - curve * 0.3, *r)
        ctx.set_line_width(lw * 0.9); _rgb(ctx, (0.35, 0.12, 0.08)); ctx.stroke()
    else:
        round_ = mouth in ("O", "U") and expr != "shout"
        if round_:
            ctx.save(); ctx.translate(mx + 0.3, my + h * 0.3); ctx.scale(w * 0.5, h * 0.55)
            ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        else:
            ctx.move_to(*l)
            ctx.curve_to(mx - w * 0.3, my - h * 0.4, mx + w * 0.3, my - h * 0.4, *r)
            ctx.curve_to(mx + w * 0.35, my + h * 0.95, mx - w * 0.35, my + h * 0.95, *l)
            ctx.close_path()
        _rgb(ctx, (0.22, 0.04, 0.04)); ctx.fill_preserve()
        ctx.set_line_width(lw * (1.3 if round_ else 0.7)); _rgb(ctx, (0.55, 0.25, 0.2) if round_ else OUTLINE); ctx.stroke()
        if mouth in ("A", "E", "I", "F") or expr == "shout":
            ctx.rectangle(mx - w * 0.35, my - h * 0.3, w * 0.7, min(1.0, h * 0.35)); _rgb(ctx, (0.96, 0.94, 0.88)); ctx.fill()
        if mouth == "F":
            _seg(ctx, (l[0] + 0.4, my + 0.8), (r[0] - 0.4, my + 0.8), lw, (0.72, 0.38, 0.32), outline=False)
        if mouth == "A" or expr == "shout":
            ctx.save(); ctx.translate(mx, my + h * 0.6); ctx.scale(w * 0.3, h * 0.2)
            ctx.arc(0, 0, 1, 0, TAU); ctx.restore(); _rgb(ctx, (0.78, 0.32, 0.3)); ctx.fill()
    for end in ((2.8, 6.2), (11.4, 5.8)):
        ctx.move_to(8.2, 4.6); ctx.curve_to(7.0, 4.9, end[0] + 1, end[1] - 1.2, end[0], end[1] + 1.6)
    ctx.set_line_width(lw * 0.8); _rgb(ctx, HAIR); ctx.stroke()
    cy0 = 9.6 + h * 0.6
    _poly(ctx, [(4.6, cy0), (7.8, cy0 - 0.4), (6.2, cy0 + 5.5)], HAIR, outline=False)
    if expr == "fear":
        ctx.move_to(-2, -6); ctx.curve_to(-3.2, -3.5, -0.8, -3.5, -2, -6)
        _rgb(ctx, (0.75, 0.88, 1.0)); ctx.fill()
    _helmet(ctx, lw, kit)
    ctx.restore()


def _sword(ctx, hand, ang, s=1.0):
    a = math.radians(ang); d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    tip = (hand[0] + d[0] * 44 * s, hand[1] + d[1] * 44 * s)
    base = (hand[0] + d[0] * 5 * s, hand[1] + d[1] * 5 * s)
    _seg(ctx, base, tip, 3.6 * s, (0.80, 0.82, 0.86))
    _seg(ctx, mix(base, tip, 0.1), mix(base, tip, 0.9), 0.9 * s, (1, 1, 0.95), outline=False)
    _seg(ctx, (base[0] - n[0] * 6 * s, base[1] - n[1] * 6 * s), (base[0] + n[0] * 6 * s, base[1] + n[1] * 6 * s), 2.5 * s, BRASS)
    pm = (hand[0] - d[0] * 6 * s, hand[1] - d[1] * 6 * s)
    _seg(ctx, hand, pm, 2.5 * s, (0.25, 0.1, 0.06))
    _circle(ctx, pm[0], pm[1], 2 * s, BRASS, lw=1)


def _full(ctx, kit, anim, ph, expr, mouth):
    p = pose(anim, ph, "slash")
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    metal = hex2rgb(kit.get("mau_giap", "#757575"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    if anim == "idle":
        p["lean"] = -3; p["armF"] = (35, 95)
    dying = anim in ("die", "dead")
    dead = anim == "dead" or (anim == "die" and ph > 0.6)
    if dying:
        expr = "dead" if dead else "fear"
    ctx.save(); ctx.translate(-10 - (40 if dead else 0), 0); ctx.scale(30 + (32 if dead else 0), 5)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore(); _rgb(ctx, (0.05, 0.03, 0.02), 0.32); ctx.fill()
    if dying:   # kiếm rơi xuống đất, không dính tay
        drop = min(1.0, ph * 1.6) if anim == "die" else 1.0
        _sword(ctx, (25 + 20 * drop, -40 * (1 - drop) - 2), 90 + 0 * drop)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -51 - p["bob"]); lean = p["lean"]
    sh = _pt(hip, 180 + lean, 31); head = _pt(sh, 180 + lean, 13)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    sw = 3 * math.sin(TAU * ph) + {"run": 14, "walk": 5}.get(anim, 0)
    _gpoly(ctx, [(sh[0] - 6, sh[1] - 2), (sh[0] + 3, sh[1]), (hip[0] - 10 - sw, hip[1] + 40 - sw * 0.4),
                 (hip[0] - 30 - sw * 1.4, hip[1] + 34 - sw * 0.8)], CHAR, d=0.45)

    def leg(lg, dk):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _gseg(ctx, hip, k, 10, shade(cloth, 0.55 * dk)); _gseg(ctx, k, f, 8.5, shade(BOOT, dk))
        _poly(ctx, [(f[0] - 4, f[1] - 3), (f[0] + 10, f[1] - 2), (f[0] + 10, f[1] + 2), (f[0] - 4, f[1] + 2)], BOOT, lw=1)

    def arm(a, dk):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _gseg(ctx, sh, e, 8, shade(cloth, dk)); _gseg(ctx, e, h, 7, shade(metal, dk))
        _circle(ctx, h[0], h[1], 3.4, shade(skin, dk), lw=1)
        return h, a[0] + a[1]

    hB, aB = arm(p["armB"], 0.72)
    if not dying:
        _sword(ctx, hB, aB)
    leg(p["legB"], 0.75)
    torso = [(hip[0] - 12 * n[0], hip[1] - 12 * n[1]), (hip[0] + 12 * n[0], hip[1] + 12 * n[1]),
             (sh[0] + 11 * n[0], sh[1] + 11 * n[1]), (sh[0] - 11 * n[0], sh[1] - 11 * n[1])]
    _gpoly(ctx, torso, cloth)
    vest = [mix(torso[0], torso[3], 0.08), mix(torso[1], torso[2], 0.08), mix(torso[2], torso[3], 0.15), mix(torso[3], torso[2], 0.15)]
    _gpoly(ctx, vest, metal, 1.5, k=0.45, d=0.45)
    for i in range(1, 5):
        t = i / 5
        ctx.move_to(*mix(vest[0], vest[3], t)); ctx.line_to(*mix(vest[1], vest[2], t))
    ctx.set_line_width(0.8); _rgb(ctx, shade(metal, 0.6)); ctx.stroke()
    # rim light phía nguồn sáng
    _seg(ctx, mix(vest[1], vest[2], 0.1), mix(vest[1], vest[2], 0.9), 1.2, WARM, outline=False)
    c = mix(sh, hip, 0.35)
    _gell(ctx, c[0] + 3, c[1], 4.6, 4.6, BRASS, 1.2, k=0.6)
    _seg(ctx, (hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), 4, (0.15, 0.1, 0.08))
    _circle(ctx, hip[0] + 3, hip[1] - 2, 2, BRASS, lw=0.8)
    _gpoly(ctx, [(hip[0] - 13, hip[1]), (hip[0] + 13, hip[1]), (hip[0] + 17, hip[1] + 22), (hip[0] - 17, hip[1] + 22)], cloth, 1.5)
    for x0 in (-14, -4, 6):
        _poly(ctx, [(hip[0] + x0, hip[1] + 1), (hip[0] + x0 + 9, hip[1] + 1), (hip[0] + x0 + 10, hip[1] + 15), (hip[0] + x0 - 1, hip[1] + 15)],
              shade(metal, 0.8 + 0.08 * (x0 > 0)), lw=1)
    leg(p["legF"], 1.0)
    _gell(ctx, sh[0] + 1, sh[1] + 2, 9, 5.5, metal, 1.5, k=0.45)
    _seg(ctx, (sh[0] - 7, sh[1] + 5), (sh[0] + 8, sh[1] + 5), 1.4, BRASS, outline=False)
    _gseg(ctx, sh, _pt(sh, 180 + lean, 6), 7, shade(skin, 0.85))
    # bóng đầu đổ xuống vai
    ctx.save(); ctx.translate(sh[0] - 2, sh[1] + 1); ctx.scale(8, 3); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _rgb(ctx, SHD, 0.3); ctx.fill()
    tilt = {"neutral": -6, "smile": -6, "sad": 10, "fear": 6}.get(expr, 0) if not dying else 8
    _face(ctx, head[0], head[1] - 2, 1.05, expr, mouth, ph, kit, tilt)
    arm(p["armF"], 1.0)
    ctx.restore()


def _bust(ctx, kit, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    metal = hex2rgb(kit.get("mau_giap", "#757575"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    br = math.sin(TAU * ph)
    slump = {"sad": 7, "fear": 5}.get(expr, 0)
    proud = -3 if expr in ("neutral", "smile") else 0
    sy = -30 + slump + proud + br * 0.8
    shake = 0.8 * math.sin(TAU * ph * 6) if expr == "fear" else 0.0
    _gpoly(ctx, [(-60, sy + 2), (52, sy), (64, 75), (-70, 75)], CHAR, 2.5, d=0.45)
    _gpoly(ctx, [(-50, sy), (46, sy - 2), (54, 75), (-56, 75)], cloth, 2.5)
    _gpoly(ctx, [(-38, sy + 10), (36, sy + 8), (40, 75), (-42, 75)], metal, 2.2, k=0.45, d=0.45)
    for i in range(1, 7):
        y = sy + 10 + i * (75 - sy - 10) / 7
        for j in range(6):
            x = -33 + j * 12 + (i % 2) * 6
            ctx.move_to(x + 4.2 * math.cos(0.2), y + 4.2 * math.sin(0.2))
            ctx.arc(x, y, 4.2, 0.2, math.pi - 0.2)
    ctx.set_line_width(1.0); _rgb(ctx, shade(metal, 0.6)); ctx.stroke()
    _seg(ctx, (35, sy + 12), (39, 72), 2, WARM, outline=False)
    _poly(ctx, [(-18, sy - 2), (18, sy - 3), (2, sy + 22)], shade(cloth, 0.8), lw=2)
    _seg(ctx, (-18, sy - 2), (2, sy + 22), 3, hex2rgb(kit.get("mau_vien", "#212121")), outline=False)
    mcx, mcy = 6 - slump * 0.4, 22 + slump
    _gell(ctx, mcx, mcy, 15, 15, BRASS, 2.2, k=0.65)
    ctx.arc(mcx, mcy, 9, 0, TAU); ctx.set_line_width(1.5); _rgb(ctx, shade(BRASS, 0.6)); ctx.stroke()
    ctx.arc(mcx + 4, mcy - 5, 3.5, 0, TAU); _rgb(ctx, (1, 0.97, 0.85), 0.7); ctx.fill()
    for x, y in ((-48, sy + 8), (44, sy + 6)):
        _gell(ctx, x, y + slump * 0.3, 18, 11, metal, 2.2, k=0.45)
        _seg(ctx, (x - 15, y + 7), (x + 15, y + 7), 2.5, BRASS, outline=False)
    hx, hy = 6 + shake, -76 + slump * 1.6 + proud * 1.5 + br * 0.6
    _gpoly(ctx, [(-6, sy + 4), (16, sy + 2), (18, hy + 26), (-4, hy + 26)], shade(skin, 0.85), 2)
    ctx.move_to(-5, hy + 26); ctx.line_to(17, hy + 26); ctx.line_to(14, hy + 36); ctx.line_to(-5, hy + 33); ctx.close_path()
    _rgb(ctx, SHD, 0.38); ctx.fill()
    ctx.rectangle(-5, sy - 6, 22, 8); _rgb(ctx, SHD, 0.3); ctx.fill()
    tilt = {"neutral": -5, "smile": -6, "sad": 11, "fear": 6, "shout": -3}.get(expr, 0)
    _face(ctx, hx, hy, 2.85, expr, mouth, ph, kit, tilt)
    if expr in ("angry", "shout", "determined"):
        # nắm tay giơ ngang vai bên phải, khuỷu bẻ ra ngoài, không đè huy hiệu
        up = (-14 if expr == "shout" else 0) + 3 * br
        sp, el, fi = (44, sy + 10), (66, 30), (58, sy - 4 + up)
        _gseg(ctx, sp, el, 15, cloth)
        _gseg(ctx, el, fi, 13, metal)
        _seg(ctx, mix(el, fi, 0.25), mix(el, fi, 0.3), 13, BRASS)
        _gell(ctx, fi[0], fi[1] - 4, 8, 7.5, skin, 2.2)
        for k in range(3):
            ctx.move_to(fi[0] - 5 + k * 4, fi[1] - 9); ctx.line_to(fi[0] - 5 + k * 4, fi[1] - 4)
        ctx.set_line_width(1); _rgb(ctx, shade(skin, 0.6)); ctx.stroke()
        _gell(ctx, 44, sy + 6, 18, 11, metal, 2.2, k=0.45)
    elif expr in ("sad", "fear"):
        sp, el = (-44, sy + 14), (-46, 58)
        hd = (mcx - 4, mcy + 2) if expr == "sad" else (-6, mcy - 18 + shake)
        _gseg(ctx, sp, el, 15, shade(cloth, 0.85))
        _gseg(ctx, el, hd, 13, shade(metal, 0.9))
        _gell(ctx, hd[0], hd[1], 7.5, 6.5, skin, 2.2)
        for k in range(3):
            ctx.move_to(hd[0] + 1 + k * 2, hd[1] - 5); ctx.line_to(hd[0] + 3 + k * 2, hd[1] + 3)
        ctx.set_line_width(1); _rgb(ctx, shade(skin, 0.6)); ctx.stroke()
        _gell(ctx, -48, sy + 8 + slump * 0.3, 18, 11, metal, 2.2, k=0.45)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc = điểm chạm đất, quay phải, 100 = 1,8 m.
       view="bust": nửa người, gốc ở giữa ngực, đầu cao ~60 đơn vị."""
    ph = ph % 1.0
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        ctx.scale(META["height"], META["height"])
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
