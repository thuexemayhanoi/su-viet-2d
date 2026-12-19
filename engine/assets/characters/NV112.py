# -*- coding: utf-8 -*-
"""NV112 - Thoát Hoan (Trấn Nam vương, chủ tướng Nguyên Mông, 1285).
Áo bào xanh sẫm viền vàng, áo choàng, mũ lông chỏm vàng, kiếm cong. Sáng từ trên-phải, bóng ngả trái."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

TAU = math.tau
META = {"id": "NV112", "ten": "Thoát Hoan", "height": 1.0}
ROBE = hex2rgb("#1B4F72")
GOLD = (0.86, 0.68, 0.25)
FUR, FURD, FURL = (0.50, 0.36, 0.22), (0.30, 0.20, 0.12), (0.74, 0.60, 0.42)
HAIR = (0.07, 0.05, 0.04)
BOOT = (0.22, 0.13, 0.07)
IRON = (0.82, 0.84, 0.88)
WARM = (1.0, 0.97, 0.88)
SHD = (0.05, 0.03, 0.02)


def _rgb(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _gpoly(ctx, pts, col, p0, p1, k=0.6, lw=2.0):
    _path(ctx, pts)
    g = cairo.LinearGradient(p0[0], p0[1], p1[0], p1[1])
    g.add_color_stop_rgb(0, *shade(col, k)); g.add_color_stop_rgb(0.45, *col)
    g.add_color_stop_rgb(1, *mix(col, WARM, 0.2))
    ctx.set_source(g); ctx.fill_preserve()
    ctx.set_line_width(lw); _rgb(ctx, OUTLINE); ctx.stroke()


def _ell(ctx, cx, cy, rx, ry, col, lw=0.5, outline=True):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _rgb(ctx, col)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _rgb(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _fur_band(ctx, pts, r):
    for x, y in pts:
        ctx.arc(x, y, r + 1.0, 0, TAU); _rgb(ctx, OUTLINE); ctx.fill()
    for i, (x, y) in enumerate(pts):
        ctx.arc(x, y, r, 0, TAU); _rgb(ctx, FUR if i % 2 else shade(FUR, 0.88)); ctx.fill()
    for x, y in pts:
        ctx.arc(x + r * 0.3, y - r * 0.35, r * 0.4, 0, TAU); _rgb(ctx, FURL, 0.8); ctx.fill()


# (lông mày đầu trong dy, độ mở mắt, cỡ đồng tử, lông mày đuôi dy)
EXPR = {"neutral": (0.0, 1.3, 1.0, 0.0), "angry": (2.4, 1.0, 0.95, -0.8), "determined": (1.3, 1.05, 1.0, -0.3),
        "sad": (-2.4, 0.9, 0.95, 1.4), "shout": (2.2, 1.45, 0.8, -1.0), "smile": (-0.6, 0.8, 1.0, -0.4),
        "fear": (-2.6, 1.9, 0.55, 0.8)}


def _mouth(ctx, mouth, expr, cx, cy):
    dark, lip, teeth, tongue = (0.25, 0.06, 0.05), (0.62, 0.32, 0.28), (0.96, 0.94, 0.88), (0.82, 0.38, 0.36)
    shape = mouth
    if mouth == "X":
        shape = {"shout": "SH", "fear": "FR", "smile": "SM", "angry": "AN"}.get(expr, "X")
    ctx.save(); ctx.translate(cx, cy); ctx.scale(1.45, 1.45); cx = cy = 0
    ctx.set_line_cap(1)
    if shape in ("X", "M", "B", "P"):
        bend = {"sad": 1.6, "determined": 0.5, "smile": -1.0}.get(expr, -0.2)
        ctx.move_to(cx - 2.8, cy + bend * 0.7); ctx.curve_to(cx - 1, cy - 0.4, cx + 1, cy - 0.4, cx + 2.4, cy + bend)
        ctx.set_line_width(1.0 if shape == "X" else 1.4); _rgb(ctx, OUTLINE); ctx.stroke()
    elif shape == "SM":
        ctx.move_to(cx - 3.0, cy - 0.9); ctx.curve_to(cx - 1.2, cy + 2.4, cx + 1.2, cy + 2.4, cx + 2.6, cy - 1.3)
        ctx.close_path(); _rgb(ctx, dark); ctx.fill_preserve(); ctx.set_line_width(0.6); _rgb(ctx, OUTLINE); ctx.stroke()
        ctx.rectangle(cx - 2.2, cy - 0.8, 4.4, 0.9); _rgb(ctx, teeth); ctx.fill()
    elif shape == "AN":
        _ell(ctx, cx, cy + 0.4, 2.8, 1.2, dark, lw=0.6)
        ctx.rectangle(cx - 2.4, cy - 0.2, 4.8, 1.2); _rgb(ctx, teeth); ctx.fill()
        ctx.move_to(cx - 2.4, cy + 0.4); ctx.line_to(cx + 2.4, cy + 0.4); ctx.set_line_width(0.3); _rgb(ctx, OUTLINE); ctx.stroke()
    else:
        rx, ry = {"A": (2.3, 2.6), "E": (3.0, 1.2), "I": (3.1, 0.7), "O": (1.6, 2.1), "U": (1.0, 1.1),
                  "F": (2.5, 0.65), "SH": (2.8, 3.1), "FR": (1.7, 1.5)}.get(shape, (2.0, 1.3))
        oy = cy + ry * 0.35
        _ell(ctx, cx, oy, rx, ry, dark, lw=0.6)
        if shape in ("A", "SH"):
            _ell(ctx, cx + 0.2, oy + ry * 0.55, rx * 0.6, ry * 0.35, tongue, outline=False)
        if shape in ("A", "E", "I", "SH", "F"):
            ctx.save(); ctx.translate(cx, oy); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
            ctx.save(); ctx.clip(); ctx.rectangle(cx - rx, oy - ry, 2 * rx, ry * (0.55 if shape != "I" else 0.9))
            _rgb(ctx, teeth); ctx.fill(); ctx.restore()
        if shape == "F":
            ctx.move_to(cx - 2.4, oy + 0.7); ctx.curve_to(cx - 0.6, oy + 1.5, cx + 0.9, oy + 1.5, cx + 2.4, oy + 0.7)
            ctx.set_line_width(1.1); _rgb(ctx, lip); ctx.stroke()
        if shape in ("O", "U"):
            ctx.save(); ctx.translate(cx, oy); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
            ctx.set_line_width(1.0 if shape == "U" else 0.7); _rgb(ctx, lip); ctx.stroke()
    ctx.restore()


def _head(ctx, x, y, s, skin, expr, mouth, ph, tilt=0.0):
    b_in, opn, pup, b_out = EXPR.get(expr, EXPR["neutral"])
    blink = (ph * 7.3) % 1.0 < 0.04 and expr not in ("fear", "shout")
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(math.radians(tilt))
    for dx in (0.0, 2.2):
        ctx.arc(-7.0 + dx, 6.8, 2.6, 0, TAU); ctx.set_line_width(2.6); _rgb(ctx, OUTLINE); ctx.stroke()
        ctx.arc(-7.0 + dx, 6.8, 2.6, 0, TAU); ctx.set_line_width(1.6); _rgb(ctx, HAIR); ctx.stroke()
    ctx.arc(0, 0, 10, 0, TAU); ctx.save(); ctx.clip()
    _rgb(ctx, shade(skin, 0.7)); ctx.paint()
    ctx.arc(2.8, -1.8, 9.6, 0, TAU); _rgb(ctx, skin); ctx.fill()
    ctx.arc(5.5, -3.5, 3.2, 0, TAU); _rgb(ctx, mix(skin, WARM, 0.35), 0.55); ctx.fill()
    ctx.restore()
    ctx.arc(0, 0, 10, -1.2, 0.6); ctx.set_line_width(1.2); _rgb(ctx, WARM, 0.55); ctx.stroke()   # viền sáng
    ctx.arc(0, 0, 10, 0, TAU); ctx.set_line_width(1.0); _rgb(ctx, OUTLINE); ctx.stroke()
    _poly(ctx, [(3, 5.5), (9.4, 4.5), (8.0, 9.6), (2.5, 9.6)], skin, outline=False)
    ctx.move_to(9.4, 4.5); ctx.line_to(8.0, 9.6); ctx.line_to(2.5, 9.6); ctx.set_line_width(0.9); _rgb(ctx, OUTLINE); ctx.stroke()
    ctx.move_to(2.5, 9.2); ctx.line_to(7.8, 9.2); ctx.set_line_width(1.0); _rgb(ctx, shade(skin, 0.65)); ctx.stroke()
    _ell(ctx, -4.0, 1.4, 1.6, 2.2, shade(skin, 0.82), lw=0.6)
    ctx.arc(-3.8, 1.4, 0.8, -1.2, 1.6); ctx.set_line_width(0.4); _rgb(ctx, OUTLINE); ctx.stroke()
    _circle(ctx, -4.2, 4.3, 0.8, GOLD, lw=0.4)
    _poly(ctx, [(8.6, -1.6), (11.2, 2.7), (8.7, 3.3)], shade(skin, 0.95), outline=False)
    ctx.move_to(8.6, -1.6); ctx.line_to(11.2, 2.7); ctx.line_to(8.7, 3.3); ctx.set_line_width(0.6); _rgb(ctx, OUTLINE); ctx.stroke()
    ctx.arc(3.8, 3.3, 1.8, 0, TAU); _rgb(ctx, (0.85, 0.40, 0.35), 0.0 if expr == "fear" else 0.3); ctx.fill()
    for ex, w in ((2.6, 2.3), (7.3, 1.55)):
        if blink:
            ctx.move_to(ex - w, -1); ctx.line_to(ex + w, -0.8); ctx.set_line_width(0.8); _rgb(ctx, OUTLINE); ctx.stroke()
            continue
        hgt = 1.0 * opn
        _ell(ctx, ex, -1, w, hgt, (0.97, 0.95, 0.90), lw=0.5)
        look = -0.3 if expr == "fear" else (0.0 if expr == "sad" else 0.3)
        py = -0.6 if expr == "sad" else -0.9
        _circle(ctx, ex + look * w, py, min(hgt, 1.0) * pup * 0.95, (0.07, 0.05, 0.04), outline=False)
        _circle(ctx, ex + look * w + 0.35, py - 0.4, 0.32, (1, 1, 1), outline=False)
        lid = 0.15 if expr == "sad" else 0.6
        ctx.move_to(ex - w - 0.2, -1 - lid * hgt); ctx.line_to(ex + w + 0.2, -1 - 0.95 * hgt)
        ctx.set_line_width(1.1); _rgb(ctx, OUTLINE); ctx.stroke()
        if expr in ("fear", "sad"):
            ctx.move_to(ex - w * 0.8, 0.6 + 0.3 * hgt); ctx.line_to(ex + w * 0.8, 0.6 + 0.3 * hgt)
            ctx.set_line_width(0.4); _rgb(ctx, shade(skin, 0.6)); ctx.stroke()
    by = -4.0 - (0.5 if expr in ("fear", "shout") else 0)
    ctx.set_line_cap(1); ctx.set_line_width(1.8); _rgb(ctx, HAIR)
    ctx.move_to(-0.2, by - 0.3 + b_out * 0.5); ctx.curve_to(1.5, by - 1.2, 3.5, by - 0.6, 4.6, by + b_in * 0.6); ctx.stroke()
    ctx.move_to(6.0, by + b_in * 0.6); ctx.curve_to(7.0, by - 0.8, 8.4, by - 0.8, 9.0, by - 0.5 + b_out * 0.4); ctx.stroke()
    if expr in ("angry", "shout"):
        ctx.move_to(5.3, by + 0.3); ctx.line_to(5.4, by + 1.8); ctx.set_line_width(0.45); _rgb(ctx, shade(skin, 0.6)); ctx.stroke()
    mx, my = 6.2, 6.4
    ctx.set_line_width(0.85); _rgb(ctx, HAIR)
    ctx.move_to(mx + 2.0, my - 2.4); ctx.curve_to(mx, my - 3.0, mx - 3.2, my - 2.4, mx - 4.4, my + 1.4); ctx.stroke()
    ctx.move_to(mx + 2.0, my - 2.4); ctx.curve_to(mx + 3.4, my - 2.4, mx + 4.0, my - 0.8, mx + 3.8, my + 0.6); ctx.stroke()
    _mouth(ctx, mouth, expr, mx, my)
    _poly(ctx, [(mx - 0.8, 9.6), (mx + 1.2, 9.6), (mx + 0.2, 12.0)], HAIR, outline=False)
    if expr == "fear":
        _poly(ctx, [(-3, -7), (-2.0, -4.6), (-4.0, -4.6)], (0.75, 0.88, 1.0), lw=0.3)
        _circle(ctx, -3, -4.6, 1.0, (0.75, 0.88, 1.0), lw=0.3)
    ctx.save(); ctx.arc(0, 0, 10, 0, TAU); ctx.clip()
    ctx.rectangle(-10, -6.5, 20, 2.2); _rgb(ctx, SHD, 0.3); ctx.fill(); ctx.restore()
    ctx.save(); ctx.translate(0, -5); ctx.rotate(math.radians(-10 if expr == "fear" else 0))
    _seg(ctx, (-9, -2), (-11, 9), 3.2, FURD)
    ctx.move_to(-8.5, -2); ctx.curve_to(-8, -13, 8, -13, 8.5, -2); ctx.close_path()
    g = cairo.LinearGradient(-8, 0, 8, -8)
    g.add_color_stop_rgb(0, *shade(ROBE, 0.5)); g.add_color_stop_rgb(1, *mix(ROBE, WARM, 0.22))
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(0.9); _rgb(ctx, OUTLINE); ctx.stroke()
    ctx.move_to(4.5, -9); ctx.curve_to(6.5, -7, 7.3, -5, 7.4, -3); ctx.set_line_width(0.8); _rgb(ctx, WARM, 0.5); ctx.stroke()
    ctx.move_to(0, -11.5); ctx.line_to(0, -3); ctx.set_line_width(0.5); _rgb(ctx, GOLD); ctx.stroke()
    ctx.move_to(-1, -13); ctx.curve_to(-6, -19, -12, -18, -15, -14)
    ctx.set_line_width(2.2); _rgb(ctx, OUTLINE); ctx.stroke_preserve(); ctx.set_line_width(1.4); _rgb(ctx, (0.95, 0.93, 0.86)); ctx.stroke()
    _poly(ctx, [(-1.4, -11), (1.4, -11), (0, -16.5)], GOLD, lw=0.5)
    _circle(ctx, 0, -12.2, 0.9, (0.75, 0.10, 0.12), lw=0.3)
    _fur_band(ctx, [(-10 + i * 2.5, -1.6 + (0.4 if i % 2 else 0)) for i in range(9)], 1.9)
    ctx.restore()
    ctx.restore()


def _saber(ctx, hand, ang):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    tip = (hand[0] + d[0] * 46, hand[1] + d[1] * 46)
    mid = (hand[0] + d[0] * 26 + n[0] * 6, hand[1] + d[1] * 26 + n[1] * 6)
    ctx.set_line_cap(1)
    ctx.move_to(*hand); ctx.curve_to(mid[0], mid[1], mid[0], mid[1], *tip)
    ctx.set_line_width(5.5); _rgb(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(3.5); _rgb(ctx, IRON); ctx.stroke()
    ctx.move_to(hand[0] + d[0] * 8, hand[1] + d[1] * 8); ctx.curve_to(mid[0], mid[1], mid[0], mid[1], *tip)
    ctx.set_line_width(1.0); _rgb(ctx, (1, 1, 1), 0.8); ctx.stroke()
    _seg(ctx, (hand[0] - n[0] * 5, hand[1] - n[1] * 5), (hand[0] + n[0] * 5, hand[1] + n[1] * 5), 2.2, GOLD)
    _seg(ctx, hand, (hand[0] - d[0] * 8, hand[1] - d[1] * 8), 3, (0.30, 0.14, 0.08))


def _full(ctx, kit, anim, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#C9A27A"))
    p = pose(anim, ph, "slash")
    run = anim == "run"
    walk = anim in ("walk", "run")
    if run and expr == "neutral":
        expr = "fear"
    dying = anim in ("die", "dead")
    fall = 1.0 if anim == "dead" else min(1.0, ph * 1.3) if anim == "die" else 0.0
    ctx.save(); ctx.translate(-10 - 30 * fall, 1); ctx.scale(1.0, 0.16)
    ctx.arc(0, 0, 30 + 34 * fall, 0, TAU); ctx.restore()
    _rgb(ctx, SHD, 0.32); ctx.fill()
    dropped = dying and (anim == "dead" or ph > 0.3)
    if dropped:
        _saber(ctx, (30, -2), 82)
    ctx.save()
    if dying:                                   # ngã ngửa ra sau, xoay quanh gót
        ctx.translate(-12, -4 * fall); ctx.rotate(math.radians(-88 * fall * fall * (3 - 2 * fall) / fall if fall else 0))
        ctx.translate(12, 0)
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 31)
    head = _pt(sh, 180 + lean, 14)
    nrm = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    s = math.sin(TAU * ph)
    flow = 6 + (16 if run else 5 if walk else 1.5 * math.sin(TAU * ph)) + (3 * abs(s) if walk else 0)
    cape = [(sh[0] - 8, sh[1] - 2), (sh[0] + 2, sh[1]), (hip[0] - 10, hip[1] + 34),
            (hip[0] - 28 - flow, hip[1] + 30 - (4 * abs(s) if run else 0)), (hip[0] - 20 - flow * 0.6, hip[1])]
    _gpoly(ctx, cape, shade(ROBE, 0.7), (hip[0] - 30, hip[1]), (sh[0] + 4, sh[1]), k=0.5)
    _seg(ctx, cape[2], cape[3], 5, FURD)

    def leg(lg, dim):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 10, shade((0.25, 0.20, 0.18), dim)); _seg(ctx, k, f, 9, shade(BOOT, dim))
        _seg(ctx, (k[0] + 2, k[1] + 2), (f[0] + 2, f[1] - 3), 2, mix(BOOT, WARM, 0.25 * dim), outline=False)
        _poly(ctx, [(f[0] - 4, f[1] - 4), (f[0] + 8, f[1] - 3), (f[0] + 13, f[1] - 7), (f[0] + 11, f[1] + 1),
                    (f[0] - 4, f[1] + 1)], shade(BOOT, dim), lw=1.2)
        return k

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 9, col); _seg(ctx, e, h, 8, col)
        _seg(ctx, _pt(e, a[0] + a[1], 11), _pt(e, a[0] + a[1], 13), 8, GOLD, outline=False)
        return h

    aB = p["armF"]
    if walk:
        aB = (10 + (22 if run else 26) * s, 30 if run else 20)
    hB = arm(aB, shade(ROBE, 0.6))
    _circle(ctx, hB[0], hB[1], 3.4, shade(skin, 0.75), lw=1)
    leg(p["legB"], 0.66)
    kF = leg(p["legF"], 1.0)
    hem = max(17, kF[0] + 9)
    skirt = [(hip[0] - 13, hip[1] - 4), (hip[0] + 13, hip[1] - 4), (hip[0] + hem, hip[1] + 26), (hip[0] - 18, hip[1] + 27)]
    _gpoly(ctx, skirt, ROBE, (hip[0] - 18, hip[1]), (hip[0] + hem, hip[1] - 4))
    _seg(ctx, (skirt[3][0] + 1, skirt[3][1] - 2), (skirt[2][0] - 1, skirt[2][1] - 2), 3, GOLD, outline=False)
    torso = [(hip[0] - 12 * nrm[0], hip[1] - 12 * nrm[1]), (hip[0] + 12 * nrm[0], hip[1] + 12 * nrm[1]),
             (sh[0] + 10 * nrm[0], sh[1] + 10 * nrm[1]), (sh[0] - 10 * nrm[0], sh[1] - 10 * nrm[1])]
    _gpoly(ctx, torso, ROBE, torso[0], torso[2], k=0.5)
    _seg(ctx, (sh[0] - 2 * nrm[0], sh[1] - 2), (hip[0] + 11 * nrm[0], hip[1] - 6), 3, GOLD)
    ctx.move_to(*torso[1]); ctx.line_to(*torso[2]); ctx.set_line_width(1.6); _rgb(ctx, WARM, 0.35); ctx.stroke()
    mid = mix(sh, hip, 0.55)
    ctx.arc(mid[0] + 5, mid[1], 2.2, 0, math.pi * 1.5); ctx.set_line_width(1); _rgb(ctx, GOLD, 0.8); ctx.stroke()
    bl = (hip[0] - 12 * nrm[0], hip[1] - 4 - 12 * nrm[1]); br = (hip[0] + 12 * nrm[0], hip[1] - 4 + 12 * nrm[1])
    _seg(ctx, bl, br, 5, (0.32, 0.18, 0.10))
    _circle(ctx, hip[0] + 4, hip[1] - 4, 2.4, GOLD, lw=0.8)
    _seg(ctx, (sh[0] - 9, sh[1] + 6), (sh[0] + 8, sh[1] + 7), 4, SHD, outline=False)
    _fur_band(ctx, [mix((sh[0] - 11, sh[1] + 2), (sh[0] + 9, sh[1] + 3), t / 6.0) for t in range(7)], 3.4)
    sk = skin if expr != "fear" else mix(skin, (0.85, 0.85, 0.8), 0.25)
    if dying:
        expr = "fear" if anim == "die" and ph < 0.5 else "sad"
        mouth = "O" if anim == "die" and ph < 0.5 else mouth
    tilt = lean * 0.5 + (-6 if expr in ("shout", "angry") else 0) + (10 * fall)
    if expr == "fear" and not dying:
        tilt += 2 * math.sin(TAU * ph * 6)
    _head(ctx, head[0], head[1], 0.98, sk, expr, mouth, ph, tilt)
    if anim == "idle":
        a, sab = (22 + 3 * s, 40), 150 + 3 * s                     # kiếm dựng chéo trước ngực, thả lỏng
    elif walk:
        a, sab = (12 - (20 if run else 16) * s, 50 if run else 35), 130
    else:
        a = p["armB"]; sab = a[0] + a[1] + 20
    e = _pt(sh, a[0], 15); hF = _pt(e, a[0] + a[1], 15)
    if not dropped:
        _saber(ctx, hF, sab)
    arm(a, ROBE)
    _circle(ctx, hF[0], hF[1], 3.6, skin, lw=1)
    ctx.restore()


def _bust(ctx, kit, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#C9A27A"))
    br = 1.3 * math.sin(TAU * ph)
    sx = 0.9 * math.sin(TAU * ph * 7) if expr == "fear" else 0.0
    sy = -2.5 if expr in ("shout", "angry") else (3.5 if expr == "sad" else 0)
    if expr == "fear":
        skin = mix(skin, (0.86, 0.86, 0.80), 0.25)
    ctx.save(); ctx.translate(sx, br * 0.5)
    _gpoly(ctx, [(-44, 46), (-40, -10), (-26, -24), (26, -24), (40, -8), (44, 46)], shade(ROBE, 0.7),
           (-44, 0), (40, -20), k=0.5, lw=2.5)
    _gpoly(ctx, [(-36, 46), (-32, -14), (-18, -24 - br), (20, -24 - br), (32, -12), (36, 46)], ROBE,
           (-36, 10), (34, -20), k=0.5, lw=2.5)
    _seg(ctx, (6, -22), (30, 40), 5, GOLD)
    _seg(ctx, (-36, 32), (36, 32), 8, (0.32, 0.18, 0.10))
    _circle(ctx, 10, 32, 4.5, GOLD, lw=1.2)
    for cx, cy in ((18, 4), (-14, 14)):
        ctx.arc(cx, cy, 4, 0, math.pi * 1.5); ctx.set_line_width(1.6); _rgb(ctx, GOLD, 0.7); ctx.stroke()
    ctx.move_to(32, -12); ctx.line_to(36, 46); ctx.set_line_width(2); _rgb(ctx, WARM, 0.35); ctx.stroke()
    ctx.move_to(-32, -6); ctx.curve_to(-10, 2, 14, 2, 32, -4); ctx.line_to(32, -14); ctx.line_to(-32, -14)
    _rgb(ctx, SHD, 0.3); ctx.fill()
    _poly(ctx, [(-6, -24), (12, -24), (11, -36), (-5, -36)], shade(skin, 0.72), lw=1.5)
    _fur_band(ctx, [(-34 + i * 6.6, -20 - 6 * math.sin(math.pi * i / 10.0) - br) for i in range(11)], 6.5)
    ctx.restore()
    tilt = -4 if expr == "shout" else (5 if expr == "sad" else 0)
    _head(ctx, 6 + sx, -52 + sy + br * 0.3, 2.35, skin, expr, mouth, ph, tilt)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 đơn vị = 1,8 m.
       view="bust": nửa người, gốc giữa ngực, đầu cao ~60 đơn vị."""
    kit = kit or {}
    ph = ph % 1.0
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
