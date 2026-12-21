# -*- coding: utf-8 -*-
"""NV048 – Dương Đình Nghệ, Tiết độ sứ (931–937). Vạm vỡ, giáp lam, đao, mũ trụ đồng tua đỏ.
Ánh sáng chính từ trên-phải (trước mặt), mặt tối phía lưng, bóng đổ ngả về trái."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV048", "ten": "Dương Đình Nghệ", "height": 1.04}

TAU = math.tau
ARMOR = hex2rgb("#1F618D")
BRONZE = (0.72, 0.52, 0.22)
HAIR = (0.09, 0.07, 0.06)
BOOT = (0.22, 0.14, 0.09)
TASSEL = (0.78, 0.12, 0.10)
CAPE = (0.50, 0.11, 0.09)
LIP = (0.66, 0.34, 0.28)
LX, LY = 0.6, -0.8


def _rgba(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _grad(ctx, rgb, x0, x1, y=0.0):
    g = cairo.LinearGradient(x0, y, x1, y)
    g.add_color_stop_rgb(0, *shade(rgb, 0.62))
    g.add_color_stop_rgb(0.5, *rgb)
    g.add_color_stop_rgb(1, *mix(rgb, (1, 0.97, 0.88), 0.22))
    return g


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _ell(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(max(rx, 0.05), max(ry, 0.05)); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()


def gpoly(ctx, pts, rgb, lw=2.0, rim=False):
    xs = [p[0] for p in pts]
    _path(ctx, pts)
    ctx.set_source(_grad(ctx, rgb, min(xs), max(xs)))
    ctx.fill_preserve()
    ctx.set_line_width(lw); _rgba(ctx, OUTLINE); ctx.stroke()
    if rim:
        i = max(range(len(pts)), key=lambda k: pts[k][0] - 0.3 * pts[k][1])
        a, b = pts[i], pts[(i - 1) % len(pts)]
        ctx.move_to(a[0] - 1.5, a[1]); ctx.line_to(b[0] - 1.5, b[1])
        ctx.set_line_width(lw * 0.9); _rgba(ctx, (1, 0.96, 0.85), 0.5); ctx.stroke()


def limb(ctx, p, q, w, rgb):
    _seg(ctx, p, q, w, shade(rgb, 0.70))
    ox, oy = 0.2 * w * LX, 0.2 * w * LY
    _seg(ctx, (p[0] + ox, p[1] + oy), (q[0] + ox, q[1] + oy), w * 0.55, rgb, outline=False)


# (lông mày trong, lông mày ngoài, độ mở mắt, khóe miệng)
EXPR = {
    "neutral": (0.0, 0.0, 1.0, 0.0),
    "angry": (2.4, -1.4, 0.75, -0.9),
    "determined": (1.2, -0.4, 0.85, -0.3),
    "sad": (-2.4, 1.2, 0.65, -1.2),
    "shout": (2.2, -1.2, 1.1, -0.4),
    "smile": (-0.7, -0.7, 0.6, 1.3),
    "fear": (-2.6, 0.2, 1.6, -0.8),
}
# viseme tiếng Việt: (độ mở, bề rộng, tròn môi)
VIS = {"X": (0.0, 5.4, 0), "A": (5.6, 5.6, 0), "E": (2.6, 7.0, 0), "I": (1.4, 7.0, 0),
       "O": (4.8, 3.6, 1), "U": (2.6, 2.4, 1), "F": (1.2, 5.4, 0)}


def _mouth(ctx, expr, mouth):
    corner = EXPR.get(expr, EXPR["neutral"])[3]
    h, w, rnd = VIS.get(mouth, VIS["X"])
    if expr == "shout":
        h, w = max(h, 5.0), max(w, 6.0)
    if expr == "fear":
        h = max(h, 1.8)
    cx, cy = 7.6, 8.4
    cl = -corner * 1.3
    my = cy + h * 0.35
    # vùng da quanh miệng (cạo râu) để miệng nổi khỏi râu
    _ell(ctx, cx, my + 0.4, w / 2 + 2.2, h / 2 + 2.2)
    _rgba(ctx, shade(LIP, 1.15)); ctx.fill()
    if h < 0.3:
        ctx.move_to(cx - w / 2, cy + cl)
        ctx.curve_to(cx - w / 4, cy + 0.7 * corner, cx + w / 4, cy + 0.7 * corner, cx + w / 2, cy + cl * 0.8)
        ctx.set_line_width(1.4); _rgba(ctx, (0.2, 0.05, 0.04)); ctx.stroke()
        _ell(ctx, cx, cy + 1.6, w * 0.3, 0.7); _rgba(ctx, LIP); ctx.fill()
        return
    if rnd:  # môi tròn chu ra: viền môi dày
        _ell(ctx, cx + 0.4, my, w / 2 + 1.3, h / 2 + 1.1); _rgba(ctx, LIP); ctx.fill_preserve()
        ctx.set_line_width(0.8); _rgba(ctx, OUTLINE); ctx.stroke()
    _ell(ctx, cx, my, w / 2, h / 2)
    _rgba(ctx, (0.22, 0.04, 0.04)); ctx.fill_preserve()
    ctx.set_line_width(1.0); _rgba(ctx, OUTLINE); ctx.stroke()
    top = my - h / 2
    if mouth in ("A", "E", "I", "F") or expr == "shout":
        _poly(ctx, [(cx - w * 0.36, top + 0.2), (cx + w * 0.36, top + 0.2),
                    (cx + w * 0.3, top + min(1.5, h * 0.4)), (cx - w * 0.3, top + min(1.5, h * 0.4))],
              (0.97, 0.94, 0.86), outline=False)
    if mouth in ("A", "O") or expr == "shout":
        _ell(ctx, cx, my + h * 0.3, w * 0.28, h * 0.17); _rgba(ctx, (0.82, 0.36, 0.36)); ctx.fill()
    if mouth == "F":
        _seg(ctx, (cx - w * 0.4, my + h * 0.3), (cx + w * 0.4, my + h * 0.3), 1.4, (0.97, 0.94, 0.86), outline=False)
    # ánh môi dưới
    ctx.move_to(cx - w * 0.25, my + h / 2 + 1.0); ctx.line_to(cx + w * 0.2, my + h / 2 + 1.0)
    ctx.set_line_width(0.8); _rgba(ctx, (1, 0.8, 0.7), 0.7); ctx.stroke()


def head(ctx, kit, expr="neutral", mouth="X", ph=0.0, blink=True):
    skin = hex2rgb(kit.get("mau_da", "#c68e5a"))
    trim = hex2rgb(kit.get("mau_vien", "#ffca28"))
    ib, ob, eo, corner = EXPR.get(expr, EXPR["neutral"])
    if blink and (ph % 1.0) > 0.93:
        eo = 0.12
    jaw = max(0.0, VIS.get(mouth, VIS["X"])[0] - 1.0) * 0.45 + (1.3 if expr == "shout" else 0)
    sw = 2.5 * math.sin(TAU * ph)
    for i in range(5):
        _seg(ctx, (0.5, -16), (-7 - i * 1.8 + sw, -5 + i * 1.4), 2.6, shade(TASSEL, 0.85 + 0.04 * i), outline=(i == 0))
    gpoly(ctx, [(-10, -5), (-12.5, 9), (-3, 11), (-1, -3)], shade(ARMOR, 0.9), 1.5)

    def face_path():
        _ell(ctx, 0.5, 0.2, 9.4, 10.4)
        _path(ctx, [(-6, 4), (9.4, 2.5), (10.2, 8.5 + jaw), (4, 12.6 + jaw), (-4, 9.5)])
    face_path(); ctx.set_line_width(3.2); _rgba(ctx, OUTLINE); ctx.stroke()
    face_path(); ctx.set_source(_grad(ctx, skin, -9, 10)); ctx.fill()
    ctx.save(); face_path(); ctx.clip()
    ctx.rectangle(-12, -5.5, 26, 2.8); _rgba(ctx, (0.15, 0.05, 0.02), 0.4); ctx.fill()
    _ell(ctx, -7.5, 3, 4.5, 11); _rgba(ctx, (0.2, 0.06, 0.03), 0.3); ctx.fill()   # mặt tối gáy
    _ell(ctx, 7.5, 2.6, 2.0, 1.2); _rgba(ctx, (1, 0.6, 0.5), 0.25); ctx.fill()     # má hồng
    ctx.restore()
    _circle(ctx, -3.2, 1.6, 2.6, shade(skin, 0.85), lw=1.0)
    ctx.arc(-3.0, 1.6, 1.2, -1.2, 1.6); ctx.set_line_width(0.7); _rgba(ctx, shade(skin, 0.55)); ctx.stroke()
    # râu quai nón ôm cằm, chừa khoảng cho miệng
    _poly(ctx, [(-1.5, 4.5), (2, 9.5 + jaw * 0.5), (3.6, 12.6 + jaw), (11.4, 12.0 + jaw),
                (8.5, 15.4 + jaw), (3, 15.2 + jaw), (-2.5, 10.5), (-4, 6)], shade(HAIR, 1.3), lw=1.0)
    for i in range(4):
        _seg(ctx, (1 + i * 2.2, 13 + jaw), (1.6 + i * 2.2, 14.6 + jaw), 0.5, (0.45, 0.43, 0.40), outline=False)
    ctx.move_to(8.4, 3.2); ctx.curve_to(6.8, 4.6, 5.4, 6.0, 4.8, 7.6 - corner * 0.5)
    ctx.set_line_width(0.7); _rgba(ctx, shade(skin, 0.6)); ctx.stroke()
    _poly(ctx, [(9.2, -1.8), (12.8, 3.6), (11.6, 4.6), (9.2, 4.0)], shade(skin, 0.92), lw=0.9)
    _circle(ctx, 10.9, 3.9, 0.5, shade(skin, 0.45), outline=False)
    _mouth(ctx, expr, mouth)
    # ria mép mảnh, cong theo khóe miệng
    _poly(ctx, [(4.4, 7.4 - corner * 0.8), (8.0, 5.4), (11.8, 5.3), (11.6, 6.2), (8.4, 6.4), (5.0, 8.4 - corner * 0.8)], HAIR, lw=0.5)
    for ex, rx, far in ((5.8, 2.4, False), (10.1, 1.35, True)):
        ry = min(1.7 * eo, rx * 0.82)       # mắt mở to vẫn là hạnh nhân, không tròn như gọng kính
        _ell(ctx, ex, -0.8, rx, max(0.15, ry))
        _rgba(ctx, (0.97, 0.95, 0.89)); ctx.fill_preserve(); ctx.set_line_width(0.6); _rgba(ctx, OUTLINE); ctx.stroke()
        if eo > 0.2:
            pr = (1.2 if not far else 0.72) * (0.6 if expr == "fear" else 1.0)
            _circle(ctx, ex + rx * 0.35, -0.8, pr, (0.08, 0.05, 0.03), outline=False)
            _circle(ctx, ex + rx * 0.5, -1.2, 0.38, (1, 1, 1), outline=False)
        ctx.move_to(ex - rx, -1.0); ctx.curve_to(ex - rx * 0.3, -0.8 - ry * 1.3, ex + rx * 0.4, -0.8 - ry * 1.3, ex + rx, -0.9)
        ctx.set_line_width(0.9); _rgba(ctx, OUTLINE); ctx.stroke()
        if expr == "smile":
            ctx.arc(ex, 0.8, rx, 3.6, 5.8); ctx.set_line_width(0.6); _rgba(ctx, shade(skin, 0.55)); ctx.stroke()
    # lông mày rậm, biên độ lớn
    _poly(ctx, [(2.8, -3.6 + ob), (8.2, -4.4 + ib), (8.4, -2.7 + ib), (3.0, -2.0 + ob)], HAIR, lw=0.6)
    _poly(ctx, [(9.3, -4.0 + ib * 0.8), (11.8, -3.6 + ob * 0.5), (11.7, -2.6 + ob * 0.5), (9.3, -2.6 + ib * 0.8)], HAIR, outline=False)
    if expr in ("angry", "determined", "shout"):
        _seg(ctx, (8.6, -2.4), (8.9, -0.9), 0.7, shade(skin, 0.5), outline=False)
    if expr in ("sad", "fear"):
        _seg(ctx, (6.5, -5.6), (9, -5.4), 0.5, shade(skin, 0.55), outline=False)
    # mũ trụ đồng
    ctx.arc(0.3, -5.2, 10.6, math.pi, TAU); ctx.close_path()
    ctx.set_source(_grad(ctx, BRONZE, -10, 11)); ctx.fill_preserve()
    ctx.set_line_width(1.6); _rgba(ctx, OUTLINE); ctx.stroke()
    for a in (-0.6, 0.0, 0.6):
        ctx.move_to(0.3 + 10.6 * math.sin(a), -5.2); ctx.line_to(0.3 + 2 * math.sin(a), -15.2)
        ctx.set_line_width(0.7); _rgba(ctx, shade(BRONZE, 0.6)); ctx.stroke()
    ctx.arc(0.3, -5.2, 9.6, -1.2, -0.15); ctx.set_line_width(1.3); _rgba(ctx, (1, 0.95, 0.75), 0.6); ctx.stroke()
    ctx.arc(4.5, -11, 3.2, 3.6, 4.6); ctx.set_line_width(1.2); _rgba(ctx, (1, 0.93, 0.7), 0.7); ctx.stroke()
    _poly(ctx, [(-11.5, -6.6), (12.6, -6.6), (13.4, -4.4), (-11.8, -4.4)], trim, lw=1.1)
    _circle(ctx, 0.3, -16.2, 2.0, trim, lw=1.0)


def saber(ctx, hand, ang, trim, swoosh=0.0):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    P = lambda t, s: (hand[0] + d[0] * t + n[0] * s, hand[1] + d[1] * t + n[1] * s)
    _seg(ctx, P(-9, 0), P(3, 0), 3.4, (0.30, 0.12, 0.08))
    _circle(ctx, *P(-10, 0), 1.9, trim, lw=0.8)
    gpoly(ctx, [P(4, 2.0), P(30, 2.8), P(50, 4.0), P(44, -3.0), P(24, -4.4), P(4, -2.0)], (0.80, 0.82, 0.86), 1.4)
    _seg(ctx, P(6, 0.8), P(42, 2.6), 0.9, (1, 1, 1), outline=False)
    _seg(ctx, P(3, -5), P(3, 5), 3.0, trim)
    if swoosh > 0:
        ctx.arc(hand[0], hand[1], 46, math.radians(-170), math.radians(-20))
        ctx.set_line_width(8); _rgba(ctx, (1, 1, 0.92), 0.35 * swoosh); ctx.stroke()


def _full(ctx, kit, anim, ph, expr, mouth):
    p = pose(anim, ph, "slash")
    s = math.sin(TAU * ph)
    if anim == "attack":
        if ph < 0.35:
            k = ph / 0.35
            p["lean"] = -10 * k; p["legF"] = (22 - 8 * k, 10 + 8 * k)
        elif ph < 0.6:
            k = (ph - 0.35) / 0.25
            p["lean"] = -10 + 30 * k; p["armF"] = (40 - 30 * k, 70 - 40 * k)
        else:
            k = (ph - 0.6) / 0.4
            p["lean"] = 20 * (1 - k); p["armB"] = (30 - 20 * (1 - k), 5)
    elif anim in ("walk", "idle"):
        amp = 14 if anim == "walk" else 0
        p["armB"] = (12 - amp * s, 22 + 3 * s)
        if anim == "idle":
            p["armF"] = (8, 24 + 2 * s)
    elif anim == "run":
        p["armB"] = (20 + 30 * s, 60)
    cloth = hex2rgb(kit.get("mau_ao", "#1565C0"))
    trim = hex2rgb(kit.get("mau_vien", "#ffca28"))
    leather = mix(hex2rgb(kit.get("mau_giap", "#5D4037")), (0.75, 0.55, 0.35), 0.35)
    skin = hex2rgb(kit.get("mau_da", "#c68e5a"))
    dead = anim in ("die", "dead")
    k = 1.0 if anim == "dead" else (min(1.0, ph * 1.3) if dead else 0.0)
    _ell(ctx, -14 - 25 * k, 0, 36 + 40 * k, 5.5); _rgba(ctx, (0.05, 0.03, 0.02), 0.26); ctx.fill()
    if not dead:
        _ell(ctx, -3, 0, 16, 2.6); _rgba(ctx, (0.05, 0.03, 0.02), 0.36); ctx.fill()
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -51 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 31)
    hd = _pt(sh, 180 + lean, 13)
    run = anim in ("walk", "run")
    flut = s * (6 if run else 2) + (8 if anim == "run" else 0)

    def leg(lg, col):
        kn = _pt(hip, lg[0], 25); f = _pt(kn, lg[0] - lg[1], 24)
        limb(ctx, hip, kn, 11, col)
        limb(ctx, kn, f, 9.5, BOOT)
        _seg(ctx, (kn[0] - 3, kn[1] + 1), (kn[0] + 4, kn[1] + 1), 2, trim, outline=False)
        _poly(ctx, [(f[0] - 4, f[1] - 4), (f[0] + 10, f[1] - 3), (f[0] + 11, f[1] + 3), (f[0] - 4, f[1] + 3)], shade(BOOT, 0.8), lw=1)

    def arm(a, near):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        limb(ctx, sh, e, 10 if near else 9, ARMOR if near else shade(ARMOR, 0.82))
        limb(ctx, e, h, 9, leather if near else shade(leather, 0.85))
        _seg(ctx, _pt(e, a[0] + a[1], 10), _pt(e, a[0] + a[1], 12), 9.5, trim, outline=False)
        _circle(ctx, h[0], h[1], 4.3, skin if near else shade(skin, 0.85), lw=1.2)
        return h, a[0] + a[1]

    gpoly(ctx, [(sh[0] - 7, sh[1] - 3), (sh[0] + 5, sh[1]), (hip[0] - 8, hip[1] + 42),
                (hip[0] - 38 - flut, hip[1] + 38), (hip[0] - 30 - flut * 0.6, hip[1] + 8)], CAPE, 1.8)
    _seg(ctx, (hip[0] - 8, hip[1] + 42), (hip[0] - 38 - flut, hip[1] + 38), 2, trim, outline=False)
    hB, aB = arm(p["armB"], False)
    sw = 1.0 if anim == "attack" and 0.33 < ph < 0.62 else 0.0
    saber(ctx, hB, aB, trim, sw)
    leg(p["legB"], shade(cloth, 0.5))
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    W = lambda c, w, s=1: (c[0] + s * w * n[0], c[1] + s * w * n[1])
    top = _pt(sh, 180 + lean, 3)
    gpoly(ctx, [W(hip, 12, -1), W(hip, 12), W(sh, 14), W(top, 9), W(top, 11, -1), W(sh, 14, -1)], ARMOR, 2.0, rim=True)
    for i in range(1, 6):
        _seg(ctx, mix(W(hip, 12, -1), W(sh, 14, -1), i / 6), mix(W(hip, 12), W(sh, 14), i / 6), 0.9, shade(ARMOR, 0.6), outline=False)
    c = mix(sh, hip, 0.12); _ell(ctx, c[0] - 2, c[1], 9, 3.5); _rgba(ctx, (0.02, 0.03, 0.08), 0.32); ctx.fill()
    chest = mix(hip, sh, 0.68)
    _circle(ctx, chest[0] + 3 * n[0], chest[1] + 3 * n[1], 5.5, BRONZE, lw=1.4)
    _circle(ctx, chest[0] + 4.5 * n[0], chest[1] + 2 * n[1] - 1.5, 1.8, (1, 0.92, 0.65), outline=False)
    _seg(ctx, W(hip, 12.5, -1), W(hip, 12.5), 4, shade(leather, 0.7))
    _circle(ctx, hip[0] + 3, hip[1], 2.2, trim, lw=0.8)
    for dx in (-13, 1):
        gpoly(ctx, [(hip[0] + dx, hip[1] + 1), (hip[0] + dx + 13, hip[1] + 1),
                    (hip[0] + dx + 14 + (2 if dx > 0 else 0), hip[1] + 20), (hip[0] + dx - 1, hip[1] + 20)], shade(ARMOR, 0.92), 1.4)
        _seg(ctx, (hip[0] + dx - 1, hip[1] + 19), (hip[0] + dx + 14, hip[1] + 19), 1.8, trim, outline=False)
    leg(p["legF"], shade(cloth, 0.62))
    limb(ctx, _pt(sh, 180 + lean, -2), _pt(sh, 180 + lean, 7), 8, shade(skin, 0.8))
    lag = 3 * math.sin(TAU * ph - 0.8) if (run or anim == "attack") else 0.0
    ctx.save(); ctx.translate(*hd); ctx.rotate(math.radians(lean * 0.6 + lag)); ctx.scale(1.12, 1.12)
    head(ctx, kit, expr if not dead else "sad", mouth, ph, blink=not dead)
    ctx.restore()
    arm(p["armF"], True)
    ctx.save(); ctx.translate(*sh); ctx.rotate(math.radians(-p["armF"][0] * 0.3))
    gpoly(ctx, [(-8, -3), (-2, -7), (7, -6), (10, 4), (-8, 6)], ARMOR, 1.5, rim=True)
    _seg(ctx, (-8, 6), (10, 4), 1.6, trim, outline=False)
    ctx.restore()
    ctx.restore()


def _bust(ctx, kit, ph, expr, mouth):
    trim = hex2rgb(kit.get("mau_vien", "#ffca28"))
    leather = hex2rgb(kit.get("mau_giap", "#5D4037"))
    skin = hex2rgb(kit.get("mau_da", "#c68e5a"))
    br = 1.2 * math.sin(TAU * ph)
    tilt = {"sad": 8, "shout": -8, "fear": -5, "angry": 4, "determined": 2, "smile": -2}.get(expr, 0)
    sink = {"sad": 3, "fear": -2, "shout": -2}.get(expr, 0)
    jit = 0.8 * math.sin(TAU * ph * 6) if expr in ("shout", "fear") else 0.0
    gpoly(ctx, [(-40, -20 + br), (24, -22 + br), (34, 70), (-56, 70)], CAPE, 2.0)
    body = [(-32, -14 + br), (28, -16 + br), (34, 70), (-38, 70)]
    gpoly(ctx, body, ARMOR, 2.4, rim=True)
    ctx.save(); _path(ctx, body); ctx.clip()
    for r in range(7):
        y = -6 + r * 11 + br
        for c in range(8):
            x = -32 + c * 9 + (4.5 if r % 2 else 0)
            ctx.arc(x, y + 5, 4.5, 0.3, 2.8); ctx.set_line_width(0.8); _rgba(ctx, shade(ARMOR, 0.68)); ctx.stroke()
    _ell(ctx, -2, -10 + br, 22, 9); _rgba(ctx, (0.02, 0.03, 0.08), 0.38); ctx.fill()
    ctx.restore()
    _path(ctx, body); ctx.set_line_width(2.4); _rgba(ctx, OUTLINE); ctx.stroke()
    limb(ctx, (2, -14 + br), (4, -36 + br + sink), 19, shade(skin, 0.85))
    _poly(ctx, [(-12, -18 + br), (14, -20 + br), (9, -6 + br), (-7, -6 + br)], hex2rgb(kit.get("mau_ao", "#1565C0")), lw=1.6)
    _circle(ctx, 6, 22 + br, 12, BRONZE, lw=2)
    _circle(ctx, 6, 22 + br, 7.5, shade(BRONZE, 0.85), lw=1)
    ctx.arc(8, 18 + br, 6.5, 3.7, 5.2); ctx.set_line_width(2); _rgba(ctx, (1, 0.94, 0.7), 0.7); ctx.stroke()
    _seg(ctx, (-32, 55), (31, 54), 7, leather)
    for x, sd in ((-29, 0.8), (26, 1.0)):   # giáp vai bo tròn
        pts = [(x - 14, -12 + br), (x - 6, -22 + br), (x + 8, -23 + br), (x + 15, -12 + br), (x + 13, 6 + br), (x - 14, 8 + br)]
        gpoly(ctx, pts, shade(ARMOR, sd), 2, rim=(sd == 1.0))
        _seg(ctx, (x - 14, 7 + br), (x + 13, 5 + br), 3, trim, outline=False)
    ctx.save(); ctx.translate(4 + jit, -60 + br + sink); ctx.rotate(math.radians(tilt)); ctx.scale(2.85, 2.85)
    head(ctx, kit, expr, mouth, ph)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 = 1,8 m.
       view="bust": nửa người, gốc giữa ngực, đầu cao ~60 đơn vị."""
    ph = ph % 1.0
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        if anim == "attack" and expr == "neutral":
            expr = "shout" if 0.3 < ph < 0.65 else "angry"
        if anim == "run" and expr == "neutral":
            expr = "determined"
        ctx.scale(META["height"], META["height"])
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
