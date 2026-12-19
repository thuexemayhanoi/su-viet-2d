# -*- coding: utf-8 -*-
"""NV178 – Tôn Sĩ Nghị (Tổng đốc Lưỡng Quảng, chủ tướng quân Thanh, 1788).
Béo, mặc áo bào quan nhất phẩm, mũ quan Thanh có hoa linh, tóc đuôi sam.
Nguồn sáng chính ở trên, bên phải."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV178", "ten": "Tôn Sĩ Nghị", "height": 1.0}

TAU = math.tau
ROBE = hex2rgb("#1F3A93")
HAIR = (0.08, 0.06, 0.05)
BOOT = (0.10, 0.09, 0.09)
GOLD = (0.85, 0.68, 0.22)
CORAL = (0.80, 0.12, 0.10)


def _ell(ctx, x, y, rx, ry, rgb=None, lw=2.0, a=1.0, outline=True):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    if rgb is None:
        return
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _lgrad(x0, x1, light, dark):
    g = cairo.LinearGradient(x0, 0, x1, 0)
    g.add_color_stop_rgb(0, *dark); g.add_color_stop_rgb(1, *light)
    return g


def _shadow(ctx, w):
    _ell(ctx, 4, 0, w, w * 0.16, (0.05, 0.04, 0.03), a=0.25, outline=False)
    _ell(ctx, 2, 0, w * 0.6, w * 0.1, (0.05, 0.04, 0.03), a=0.35, outline=False)


def _hat(ctx, hx, hy, s, tilt=0.0):
    ctx.save(); ctx.translate(hx, hy - 5.5 * s); ctx.rotate(math.radians(tilt))
    ctx.move_to(-3 * s, -4 * s); ctx.curve_to(-12 * s, -4 * s, -20 * s, 2 * s, -23 * s, 10 * s)
    ctx.set_line_width(3.5 * s); ctx.set_source_rgb(*OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(2.2 * s); ctx.set_source_rgb(0.15, 0.45, 0.35); ctx.stroke()
    _ell(ctx, -23 * s, 10 * s, 3.2 * s, 2.2 * s, (0.10, 0.50, 0.42), lw=1.0 * s)
    _ell(ctx, -23 * s, 10 * s, 1.4 * s, 1.0 * s, (0.15, 0.20, 0.55), outline=False)
    _poly(ctx, [(-9 * s, -3 * s), (9 * s, -3 * s), (5 * s, -10 * s), (-5 * s, -10 * s)], (0.72, 0.10, 0.08), lw=1.2 * s)
    for dx in (-5, -1, 3):
        _seg(ctx, (0, -10 * s), (dx * 1.6 * s, -3.5 * s), 0.8 * s, (0.95, 0.30, 0.25), outline=False)
    ctx.move_to(-12.5 * s, 2 * s); ctx.line_to(12.5 * s, 2 * s); ctx.line_to(11 * s, -4 * s); ctx.line_to(-11 * s, -4 * s)
    ctx.close_path()
    ctx.set_source(_lgrad(-13 * s, 13 * s, (0.32, 0.30, 0.32), (0.06, 0.05, 0.06))); ctx.fill_preserve()
    ctx.set_line_width(1.5 * s); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    _circle(ctx, 0, -12 * s, 2.6 * s, CORAL, lw=1.0 * s)
    _circle(ctx, 0.8 * s, -12.8 * s, 0.8 * s, (1, 0.7, 0.65), outline=False)
    ctx.restore()


_BROW = {"neutral": (0, 0), "angry": (2.0, -1.4), "determined": (1.0, -0.4), "sad": (-1.8, 0.7),
         "shout": (1.6, -1.6), "smile": (-0.8, -0.9), "fear": (-2.0, 0.2), "closed": (0.2, 0.4)}
_EYE = {"neutral": 1.5, "angry": 0.8, "determined": 1.0, "sad": 1.1, "shout": 1.9, "smile": 0.0,
        "fear": 2.4, "closed": 0.0}
# khẩu hình phóng to để đọc được ở cỡ nhỏ
_SHAPES = {"X": (3.6, 0.0), "A": (3.9, 5.2), "E": (5.0, 2.6), "I": (5.2, 1.5),
           "O": (3.0, 4.4), "U": (2.0, 2.8), "F": (4.0, 1.3)}


def _mouth(ctx, mx, my, s, expr, mouth):
    lip = (0.62, 0.28, 0.25); dark = (0.28, 0.05, 0.06)
    if expr == "shout" and mouth in ("X", "F"):
        mouth = "A"
    w, h = _SHAPES.get(mouth, _SHAPES["X"])
    if expr == "shout":
        w, h = w * 1.15, h * 1.2
    if h <= 0.01:
        curve = {"smile": -1.8, "sad": 1.6, "angry": 1.0, "fear": 1.2, "determined": 0.4}.get(expr, 0.5)
        ctx.move_to(mx - w * s, my); ctx.curve_to(mx - w * 0.3 * s, my - curve * s, mx + w * 0.3 * s, my - curve * s, mx + w * s, my)
        ctx.set_line_width(1.3 * s); ctx.set_source_rgb(*dark); ctx.stroke()
        ctx.move_to(mx - w * 0.5 * s, my + 1.6 * s); ctx.line_to(mx + w * 0.5 * s, my + 1.6 * s)
        ctx.set_line_width(0.7 * s); ctx.set_source_rgb(*lip); ctx.stroke()
        return
    cy, ry = my + h * 0.35 * s, h * 0.55 * s
    _ell(ctx, mx, cy, w * s, ry, dark, lw=1.0 * s)
    if mouth in ("E", "I", "F", "A"):
        _ell(ctx, mx, cy - ry * 0.62, w * 0.78 * s, min(1.4, h * 0.3) * s * 0.6, (0.97, 0.94, 0.86), outline=False)
    if mouth in ("A", "O", "E"):
        _ell(ctx, mx, cy + ry * 0.55, w * 0.55 * s, ry * 0.35, (0.82, 0.35, 0.35), outline=False)
    if mouth == "F":
        _seg(ctx, (mx - w * 0.8 * s, cy + ry * 0.6), (mx + w * 0.8 * s, cy + ry * 0.6), 1.3 * s, lip, outline=False)
    if mouth in ("O", "U"):
        _ell(ctx, mx, cy, w * s, ry); ctx.set_line_width(1.4 * s); ctx.set_source_rgb(*lip); ctx.stroke()


def _queue(ctx, hx, hy, s, ph):
    """đuôi sam – vẽ TRƯỚC thân để buông sau lưng."""
    w = math.sin(TAU * ph)
    ctx.move_to(hx - 8 * s, hy + 1 * s)
    ctx.curve_to(hx - 17 * s, hy + 10 * s, hx - 13 * s + 2 * s * w, hy + 24 * s, hx - 19 * s + 3 * s * w, hy + 36 * s)
    ctx.set_line_width(4.2 * s); ctx.set_source_rgb(*OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(2.8 * s); ctx.set_source_rgb(*HAIR); ctx.stroke()


def _face(ctx, hx, hy, s, expr, mouth, skin, ph=0.0, hat_tilt=0.0):
    dark = shade(skin, 0.68)
    _ell(ctx, hx - 8.5 * s, hy + 2 * s, 2.4 * s, 3.4 * s, shade(skin, 0.8), lw=1.0 * s)
    # một đường viền duy nhất: đầu tròn, má xị béo (không còn vệt viền cắt ngang mặt)
    ctx.move_to(hx - 1 * s, hy - 11 * s)
    ctx.curve_to(hx + 7 * s, hy - 11 * s, hx + 11 * s, hy - 6 * s, hx + 10.5 * s, hy + 1 * s)
    ctx.curve_to(hx + 12.8 * s, hy + 7 * s, hx + 10 * s, hy + 13.5 * s, hx + 3 * s, hy + 14.8 * s)
    ctx.curve_to(hx - 5 * s, hy + 15.8 * s, hx - 11.5 * s, hy + 11 * s, hx - 10.5 * s, hy + 2 * s)
    ctx.curve_to(hx - 11 * s, hy - 6 * s, hx - 7 * s, hy - 11 * s, hx - 1 * s, hy - 11 * s)
    ctx.close_path()
    g = cairo.LinearGradient(hx - 11 * s, hy - 8 * s, hx + 11 * s, hy + 4 * s)
    g.add_color_stop_rgb(0, *dark); g.add_color_stop_rgb(0.45, *skin)
    g.add_color_stop_rgb(1, *mix(skin, (1, 0.95, 0.85), 0.3))
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(1.6 * s); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    # bóng vành mũ trên trán
    _ell(ctx, hx, hy - 7.6 * s, 9.5 * s, 2.4 * s, (0.25, 0.12, 0.10), a=0.3, outline=False)
    # nọng cằm
    ctx.move_to(hx - 2 * s, hy + 12.5 * s); ctx.curve_to(hx + 3 * s, hy + 14 * s, hx + 8 * s, hy + 13 * s, hx + 10 * s, hy + 10.5 * s)
    ctx.set_line_width(0.9 * s); ctx.set_source_rgb(*shade(skin, 0.55)); ctx.stroke()
    flush = 0.6 if expr in ("angry", "shout") else 0.28
    _ell(ctx, hx + 5 * s, hy + 5 * s, 3 * s, 2 * s, (0.90, 0.35, 0.30), a=flush, outline=False)
    op = _EYE.get(expr, 1.5)
    bi, bo = _BROW.get(expr, (0, 0))
    for ex, sc, inner_right in ((hx + 3.2 * s, 1.0, True), (hx + 8.6 * s, 0.72, False)):
        ey = hy + 0.5 * s
        if op > 0:
            _ell(ctx, ex, ey, 2.0 * s * sc, op * 0.75 * s, (0.97, 0.95, 0.9), lw=0.7 * s)
            _circle(ctx, ex + 0.6 * s * sc, ey, 0.95 * s * min(1, op / 1.2), (0.06, 0.04, 0.03), outline=False)
            _circle(ctx, ex + 0.9 * s * sc, ey - 0.4 * s, 0.3 * s, (1, 1, 1), outline=False)
            ctx.move_to(ex - 2.1 * s * sc, ey - op * 0.65 * s); ctx.line_to(ex + 2.1 * s * sc, ey - op * 0.65 * s)
            ctx.set_line_width(0.9 * s); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
        else:
            k = -1 if expr == "smile" else 1
            ctx.move_to(ex - 1.9 * s * sc, ey); ctx.curve_to(ex, ey - 1.4 * k * s, ex, ey - 1.4 * k * s, ex + 1.9 * s * sc, ey)
            ctx.set_line_width(0.9 * s); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
        xi, xo = (ex + 2.0 * s * sc, ex - 2.1 * s * sc) if inner_right else (ex - 2.0 * s * sc, ex + 2.1 * s * sc)
        by = ey - 3.3 * s
        _seg(ctx, (xo, by + bo * s), (xi, by + bi * s), 1.3 * s, HAIR, outline=False)
    # mũi, bóng mũi phía trái (ánh sáng từ phải)
    _ell(ctx, hx + 10.3 * s, hy + 3 * s, 2.0 * s, 1.8 * s, mix(skin, (0.85, 0.5, 0.4), 0.25), lw=0.9 * s)
    _ell(ctx, hx + 7.6 * s, hy + 5.2 * s, 2.2 * s, 0.6 * s, (0.3, 0.12, 0.1), a=0.25, outline=False)
    mx, my = hx + 6.8 * s, hy + 7.8 * s
    _mouth(ctx, mx, my, s, expr, mouth)
    oh = _SHAPES.get(mouth, (0, 0))[1]
    lift = 0.6 * s if oh > 1.5 else 0.0
    for side in (-1, 1):                       # ria mép tách hai bên
        x0 = hx + (6.8 + 1.2 * side) * s
        ctx.move_to(x0, hy + 6.0 * s - lift)
        ctx.curve_to(x0 + 3 * side * s, hy + 5.6 * s - lift, x0 + 5 * side * s, hy + 7.5 * s, x0 + 5.4 * side * s, hy + 11 * s)
        ctx.set_line_width(1.2 * s); ctx.set_source_rgb(*HAIR); ctx.stroke()
    if expr == "fear":
        for dx, dy in ((-1, -2), (5, -4)):
            _ell(ctx, hx + dx * s, hy + dy * s + 2 * s * ph, 0.8 * s, 1.3 * s, (0.75, 0.88, 1.0), lw=0.4 * s)
    _hat(ctx, hx, hy, s, hat_tilt)


def _robe_torso(ctx, s, trim, breathe=0.0):
    ctx.move_to(-11 * s, -30 * s)
    ctx.curve_to(-20 * s, -18 * s, -20 * s, -2 * s, -16 * s, 4 * s)
    ctx.line_to(17 * s, 4 * s)
    ctx.curve_to((27 + breathe) * s, -2 * s, (26 + breathe) * s, -22 * s, 12 * s, -30 * s)
    ctx.close_path()
    ctx.set_source(_lgrad(-20 * s, 26 * s, mix(ROBE, (0.6, 0.7, 1.0), 0.25), shade(ROBE, 0.5)))
    ctx.fill_preserve(); ctx.set_line_width(2 * s); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    _ell(ctx, 0, -28 * s, 10 * s, 3 * s, (0.02, 0.02, 0.08), a=0.3, outline=False)
    _seg(ctx, (2 * s, -29 * s), (12 * s, -16 * s), 2 * s, trim, outline=False)
    bx, by = 4 * s, -19 * s
    _poly(ctx, [(bx - 7 * s, by - 6 * s), (bx + 8 * s, by - 6 * s), (bx + 8 * s, by + 7 * s), (bx - 7 * s, by + 7 * s)],
          (0.12, 0.12, 0.25), lw=1.0 * s)
    _circle(ctx, bx + 2 * s, by - 2 * s, 1.5 * s, (0.95, 0.95, 0.9), outline=False)
    _poly(ctx, [(bx - 4 * s, by + 3 * s), (bx + 1 * s, by - 1 * s), (bx + 5 * s, by + 4 * s)], (0.95, 0.95, 0.9), outline=False)
    _seg(ctx, (-17 * s, -3 * s), (24 * s, -4 * s), 3 * s, GOLD)
    _ell(ctx, 18 * s, -4 * s, 2.6 * s, 2 * s, (0.40, 0.70, 0.50), lw=0.8 * s)
    ctx.move_to(-6 * s, -30 * s); ctx.curve_to(4 * s, -10 * s, 14 * s, -12 * s, 13 * s, -29 * s)
    ctx.set_line_width(1.4 * s); ctx.set_source_rgb(0.55, 0.30, 0.15); ctx.stroke()
    ctx.move_to(14 * s, -28 * s); ctx.curve_to(24 * s, -20 * s, 25 * s, -5 * s, 18 * s, 2 * s)
    ctx.set_line_width(1.2 * s); ctx.set_source_rgba(0.8, 0.88, 1.0, 0.55); ctx.stroke()


def _arm(ctx, sh, a, skin, trim, col):
    e = _pt(sh, a[0], 13); h = _pt(e, a[0] + a[1], 13)
    _seg(ctx, sh, e, 10, col); _seg(ctx, e, h, 9, col)
    c = _pt(e, a[0] + a[1], 10.5)
    _seg(ctx, c, _pt(c, a[0] + a[1], 2.5), 10, trim, outline=False)
    _circle(ctx, h[0], h[1], 3.6, skin, lw=1)
    return h, a[0] + a[1]


def _jian(ctx, hand, ang):
    a = math.radians(ang); d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    tip = (hand[0] + d[0] * 44, hand[1] + d[1] * 44)
    _seg(ctx, (hand[0] + d[0] * 4, hand[1] + d[1] * 4), tip, 3.2, (0.82, 0.84, 0.88))
    _seg(ctx, (hand[0] + n[0] * 5, hand[1] + n[1] * 5), (hand[0] - n[0] * 5, hand[1] - n[1] * 5), 2.5, GOLD)
    _seg(ctx, hand, (hand[0] - d[0] * 7, hand[1] - d[1] * 7), 2.5, (0.3, 0.15, 0.08))


def _scabbard(ctx, x, y, swing):
    a = 60 + swing; end = _pt((x, y), a, 34)
    _seg(ctx, (x, y), end, 4.5, (0.25, 0.12, 0.08))
    _seg(ctx, end, _pt(end, a, 3), 4.5, GOLD, outline=False)


def _draw_full(ctx, kit, anim, ph, expr, mouth):
    trim = hex2rgb(kit.get("mau_vien", "#FFFFFF"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    p = pose(anim, ph, "slash")
    hat_tilt = 0.0
    if anim == "run":
        expr = "fear"
        mouth = "A" if (ph * 4) % 1 < 0.5 else "O"
        s = math.sin(TAU * ph)
        p["armF"] = (130 + 35 * s, 50 + 20 * s); p["armB"] = (100 - 45 * s, 20)
        hat_tilt = -18 + 6 * s
    elif anim == "attack":
        expr = "shout" if expr == "neutral" else expr
    elif anim == "die":
        expr = "fear"; mouth = "O"
    elif anim == "dead":
        expr = "closed"; mouth = "X"
    lying = anim in ("die", "dead")
    k = min(1.0, ph * 1.3) if anim == "die" else (1.0 if anim == "dead" else 0.0)
    _shadow(ctx, 30 + 28 * k)
    ctx.save()
    if p["rot"]:
        ctx.translate(-12 * k, -14 * k)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -48 - p["bob"])
    lean = p["lean"]

    def leg(lg, col):
        kk = _pt(hip, lg[0], 22); f = _pt(kk, lg[0] - lg[1], 21)
        _seg(ctx, hip, kk, 12, col); _seg(ctx, kk, f, 10, BOOT)
        _poly(ctx, [(f[0] - 5, f[1] - 4), (f[0] + 9, f[1] - 3), (f[0] + 10, f[1] + 1), (f[0] - 5, f[1] + 1)], BOOT, lw=1)
        _seg(ctx, (f[0] - 5, f[1] + 1.5), (f[0] + 10, f[1] + 1.5), 2, (0.92, 0.9, 0.85), outline=False)

    pants = shade(ROBE, 0.45)
    leg(p["legB"], shade(pants, 0.8))
    ctx.save(); ctx.translate(*hip); ctx.rotate(math.radians(lean))
    _queue(ctx, 3, -42, 1.0, ph)               # đuôi sam sau lưng
    hB, aB = _arm(ctx, (-6, -28), p["armB"], shade(skin, 0.8), shade(trim, 0.8), shade(ROBE, 0.55))
    if anim == "attack":
        _jian(ctx, hB, aB)
    ctx.restore()
    sw = 6 * math.sin(math.radians(p["legF"][0]))
    ctx.move_to(hip[0] - 17, hip[1] - 2); ctx.line_to(hip[0] + 19, hip[1] - 2)
    ctx.line_to(hip[0] + 22 + sw, hip[1] + 32); ctx.line_to(hip[0] - 21 + sw * 0.5, hip[1] + 33); ctx.close_path()
    ctx.set_source(_lgrad(hip[0] - 21, hip[0] + 22, ROBE, shade(ROBE, 0.5))); ctx.fill_preserve()
    ctx.set_line_width(2); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    _seg(ctx, (hip[0] - 21 + sw * 0.5, hip[1] + 32), (hip[0] + 22 + sw, hip[1] + 31), 2.5, trim, outline=False)
    _seg(ctx, (hip[0] + 2, hip[1]), (hip[0] + 3 + sw, hip[1] + 32), 1, shade(ROBE, 0.45), outline=False)
    leg(p["legF"], pants)
    ctx.save(); ctx.translate(*hip); ctx.rotate(math.radians(lean))
    _robe_torso(ctx, 1.0, trim, 0.8 * math.sin(TAU * ph) if anim == "idle" else 0.0)
    if anim != "attack":
        _scabbard(ctx, -12, -2, 10 * math.sin(TAU * ph) * (3 if anim == "run" else 1))
    _face(ctx, 3, -42, 1.0, expr, mouth, skin, ph, hat_tilt if not lying else 10)
    _arm(ctx, (6, -27), p["armF"], skin, trim, ROBE)
    ctx.restore()
    ctx.restore()


def _draw_bust(ctx, kit, ph, expr, mouth):
    trim = hex2rgb(kit.get("mau_vien", "#FFFFFF"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    br = 1.2 * math.sin(TAU * ph)
    shake = 1.5 * math.sin(TAU * ph * 6) if expr in ("fear", "shout") else 0.0
    hx, hy = -6 + shake, -56 + br
    _queue(ctx, hx, hy, 2.6, ph)               # sau vai
    ctx.move_to(-62, 50); ctx.curve_to(-66, 10, -52, -18 + br, -20, -24 + br)
    ctx.line_to(22, -24 + br); ctx.curve_to(54, -18 + br, 72, 10, 66, 50); ctx.close_path()
    ctx.set_source(_lgrad(-64, 66, mix(ROBE, (0.6, 0.7, 1.0), 0.28), shade(ROBE, 0.45)))
    ctx.fill_preserve(); ctx.set_line_width(2.5); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    _seg(ctx, (-14, -22 + br), (16, -22 + br), 5, trim)
    _seg(ctx, (6, -20 + br), (34, 14), 4.5, trim, outline=False)
    _poly(ctx, [(-22, 5), (16, 5), (16, 42), (-22, 42)], (0.12, 0.12, 0.25), lw=1.5)
    _circle(ctx, 2, 15, 3.5, (0.95, 0.95, 0.9), outline=False)
    _poly(ctx, [(-12, 30), (0, 20), (10, 32)], (0.95, 0.95, 0.9), outline=False)
    _circle(ctx, 4, 13.5, 1.3, CORAL, outline=False)
    ctx.move_to(-30, -18); ctx.curve_to(-20, 40, 30, 40, 36, -16)
    ctx.set_line_width(3.5); ctx.set_source_rgb(0.55, 0.30, 0.15); ctx.stroke()
    ctx.move_to(40, -16 + br); ctx.curve_to(60, -6, 68, 20, 64, 46)
    ctx.set_line_width(2.5); ctx.set_source_rgba(0.8, 0.88, 1.0, 0.45); ctx.stroke()
    _ell(ctx, -6, -20 + br, 30, 8, (0.02, 0.02, 0.08), a=0.35, outline=False)
    _poly(ctx, [(-14, -38), (14, -38), (16, -22 + br), (-16, -22 + br)], shade(skin, 0.7), lw=2)
    _face(ctx, hx, hy, 2.6, expr, mouth, skin, ph, -6 if expr == "fear" else 0)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 đơn vị = 1,8 m.
       view="bust": nửa người, gốc giữa ngực."""
    ph = ph % 1.0
    ctx.save(); ctx.set_line_join(1)
    if view == "bust":
        _draw_bust(ctx, kit, ph, expr, mouth)
    else:
        _draw_full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
