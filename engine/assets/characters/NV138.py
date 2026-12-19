# -*- coding: utf-8 -*-
"""NV138 – Lê Lai (Lam Sơn, 1416–1418). Tướng vạm vỡ, mặt hiền, khăn xanh, áo vải xanh lá, cầm đao.
Nguồn sáng chính từ trước-trên (bên phải khung): mặt trái tối, viền sáng bên phải, bóng đổ dưới chân."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV138", "ten": "Lê Lai", "height": 1.03}

TAU = math.tau
CHAR = hex2rgb("#196F3D")
HAIR = (0.10, 0.08, 0.06)
LIP = (0.40, 0.12, 0.09)
RIM = (1.0, 0.93, 0.75)
SHD = (0.10, 0.05, 0.04)

EXPR = {
    "neutral":    (0.0, 0.0, 1.0, 0.5),
    "angry":      (1.8, -0.9, 0.8, -0.9),
    "determined": (1.1, 0.2, 0.62, -0.3),
    "sad":        (-1.7, 1.0, 0.7, -1.0),
    "shout":      (1.9, -0.9, 1.1, -0.5),
    "smile":      (-0.4, 0.3, 0.5, 1.8),
    "fear":       (-1.7, -0.6, 1.45, -0.6),
}
# khẩu hình: (rộng, mở) – tách biệt rõ A/E/I/O/U/F
MOUTH = {"X": (4.6, 0.0), "A": (5.0, 5.6), "E": (6.6, 2.6), "I": (6.8, 1.1),
         "O": (3.9, 4.8), "U": (2.1, 1.9), "F": (5.0, 1.5)}


def _lit(ctx, build, x0, x1, dark=0.38, hi=0.14):
    ctx.save(); build(); ctx.clip()
    g = cairo.LinearGradient(x0, 0, x1, 0)
    g.add_color_stop_rgba(0.0, 0.05, 0.03, 0.08, dark)
    g.add_color_stop_rgba(0.5, 0.05, 0.03, 0.08, 0.0)
    g.add_color_stop_rgba(1.0, 1.0, 0.95, 0.80, hi)
    ctx.set_source(g); ctx.paint(); ctx.restore()


def _lpoly(ctx, pts, rgb, lw=2.0):
    def b():
        ctx.move_to(*pts[0])
        for q in pts[1:]:
            ctx.line_to(*q)
        ctx.close_path()
    xs = [q[0] for q in pts]
    _poly(ctx, pts, rgb, outline=False)
    _lit(ctx, b, min(xs), max(xs))
    b(); ctx.set_line_width(lw); ctx.set_source_rgb(*OUTLINE); ctx.stroke()


def _mouth(ctx, skin, mouth, expr, mc):
    w, h = MOUTH.get(mouth, MOUTH["X"])
    if expr == "shout" and mouth in ("A", "X"):
        w, h = 5.4, 6.0
    cx, cy = 5.6 + (0.5 if mouth in ("U", "O") else 0), 7.6
    l, r = cx - w / 2, cx + w / 2
    c = -1.0 * mc
    if h <= 0.01:
        ctx.move_to(l, cy + c * 0.6)
        ctx.curve_to(cx - w / 4, cy - c * 0.3, cx + w / 4, cy - c * 0.3, r, cy + c * 0.6)
        ctx.set_line_width(1.3); ctx.set_source_rgb(*LIP); ctx.stroke()
        _seg(ctx, (cx - 1.2, cy + 1.4), (cx + 1.2, cy + 1.4), 0.7, shade(skin, 0.7), outline=False)
        return h
    top, bot = cy - h * 0.3, cy + h * 0.7
    rnd = mouth in ("O", "U")

    def shape():
        if rnd:
            ctx.save(); ctx.translate(cx, (top + bot) / 2); ctx.scale(w / 2, h / 2)
            ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        else:
            ctx.move_to(l, cy + c * 0.5)
            ctx.curve_to(l + 0.4, top, r - 0.4, top, r, cy + c * 0.5)
            ctx.curve_to(r - 0.3, bot, l + 0.3, bot, l, cy + c * 0.5)
            ctx.close_path()
    if rnd:  # môi chu ra: vành môi dày
        ctx.save(); ctx.translate(cx, (top + bot) / 2); ctx.scale(w / 2 + 1.1, h / 2 + 1.0)
        ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        ctx.set_source_rgb(*mix(LIP, skin, 0.35)); ctx.fill()
    shape(); ctx.set_source_rgb(0.22, 0.04, 0.04); ctx.fill()
    ctx.save(); shape(); ctx.clip()
    if mouth in ("A", "E", "I", "F") or expr == "shout":
        ctx.set_source_rgb(0.97, 0.95, 0.88)
        ctx.rectangle(l - 1, top - 1, w + 2, 1.0 + h * {"F": 0.6, "I": 0.45}.get(mouth, 0.22)); ctx.fill()
    if mouth == "A" or expr == "shout":
        _circle(ctx, cx, bot + 0.4, w * 0.36, (0.80, 0.34, 0.32), outline=False)
    if mouth in ("E", "I"):
        ctx.set_source_rgb(0.90, 0.88, 0.82)
        ctx.rectangle(l - 1, bot - 0.8, w + 2, 1.0); ctx.fill()
    ctx.restore()
    shape(); ctx.set_line_width(1.5 if rnd else 1.1); ctx.set_source_rgb(*LIP); ctx.stroke()
    if not rnd:
        ctx.move_to(cx - w * 0.3, bot + 0.6); ctx.curve_to(cx - 0.5, bot + 1.4, cx + 0.5, bot + 1.4, cx + w * 0.3, bot + 0.6)
        ctx.set_line_width(1.2); ctx.set_source_rgb(*mix(LIP, skin, 0.45)); ctx.stroke()
    if mouth in ("E", "I"):  # mép kéo ngang
        for x in (l - 0.6, r + 0.6):
            _seg(ctx, (x, cy - 0.6), (x, cy + 0.8), 0.6, shade(skin, 0.6), outline=False)
    if mouth == "F":
        _seg(ctx, (l + 0.3, bot + 0.1), (r - 0.3, bot + 0.1), 1.6, mix(LIP, skin, 0.2), outline=False)
    return h


def _head(ctx, kit, expr="neutral", mouth="X", sw=0.0):
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    trim = hex2rgb(kit.get("mau_vien", "#A5D6A7"))
    bi, bo, eo, mc = EXPR.get(expr, EXPR["neutral"])
    w0, h0 = MOUTH.get(mouth, MOUTH["X"])
    jaw = 0.45 * (6.0 if expr == "shout" and mouth in ("A", "X") else h0)
    # đuôi khăn phía sau (chuyển động thứ cấp)
    _seg(ctx, (-9, -6), (-15 - sw, 1 + abs(sw) * 0.3), 2.6, shade(CHAR, 0.8))
    _seg(ctx, (-9, -6), (-13.5 - sw * 1.4, 4.5), 2.2, shade(CHAR, 0.6))
    _poly(ctx, [(-8.5, -4), (-4, -4), (-4.5, 3), (-8, 4)], HAIR, outline=False)
    _circle(ctx, -4.6, 1.2, 2.6, shade(skin, 0.78), lw=1)

    def hp():
        ctx.move_to(-8, -4)
        ctx.curve_to(-9, -12.5, 8.5, -13, 9.6, -4)
        ctx.curve_to(10.8, 0, 10.6, 6, 8.2 + jaw * 0.1, 9.6 + jaw * 0.6)
        ctx.curve_to(5.2, 12.8 + jaw, -0.5, 12.8 + jaw * 0.8, -5, 9.2)
        ctx.curve_to(-8.8, 6, -8.6, 0, -8, -4)
        ctx.close_path()
    hp(); ctx.set_source_rgb(*skin); ctx.fill()
    _lit(ctx, hp, -9, 11, 0.48, 0.18)
    ctx.save(); hp(); ctx.clip()
    ctx.set_source_rgba(*SHD, 0.32)
    ctx.move_to(-10, -3.5); ctx.line_to(11, -5.5); ctx.line_to(11, -3.6); ctx.curve_to(4, -2.4, -3, -1.6, -10, -1.2)
    ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*SHD, 0.2)
    ctx.move_to(4.6, -0.5); ctx.curve_to(4.0, 2, 3.8, 3.5, 4.8, 4.2); ctx.line_to(3.2, 4.5); ctx.line_to(3.4, -0.5); ctx.fill()
    ctx.set_source_rgba(0.12, 0.08, 0.05, 0.22)
    ctx.move_to(-5, 4); ctx.curve_to(-3, 12 + jaw, 7, 13 + jaw, 9.5, 6); ctx.line_to(9.5, 16); ctx.line_to(-6, 16)
    ctx.close_path(); ctx.fill()
    # điểm sáng gò má phía nguồn sáng
    ctx.set_source_rgba(*RIM, 0.25); ctx.arc(8.0, 2.6, 1.8, 0, TAU); ctx.fill()
    ctx.restore()
    hp(); ctx.set_line_width(1.3); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    ctx.move_to(9.9, -2.5); ctx.curve_to(10.6, 1, 10.3, 5, 8.6, 8.4 + jaw * 0.5)
    ctx.set_line_width(0.8); ctx.set_source_rgba(*RIM, 0.8); ctx.stroke()
    # khăn chít đầu
    _lpoly(ctx, [(-9.6, -2.5), (10.2, -4.8), (9.6, -10.5), (3, -14.6), (-5, -13.8), (-9.8, -9)], CHAR, lw=1.3)
    _seg(ctx, (-9.4, -3.6), (10, -5.8), 1.4, trim, outline=False)
    _seg(ctx, (-6, -12), (6, -8), 0.8, shade(CHAR, 0.7), outline=False)
    for ex, sc, inner_right in ((2.0, 1.0, True), (7.3, 0.8, False)):
        ey = -0.6
        rx, ry = 1.7 * sc, 1.25 * sc * eo
        if expr == "smile":
            ctx.move_to(ex - rx, ey + 0.3); ctx.curve_to(ex - rx / 2, ey - 1.4, ex + rx / 2, ey - 1.4, ex + rx, ey + 0.3)
            ctx.set_line_width(1.3); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
        else:
            ctx.save(); ctx.translate(ex, ey); ctx.scale(rx, max(0.25, ry)); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
            ctx.set_source_rgb(0.96, 0.94, 0.88); ctx.fill()
            pr = (0.55 if expr == "fear" else 0.85) * sc
            _circle(ctx, ex + 0.35 * sc, ey + 0.1, pr, (0.08, 0.05, 0.03), outline=False)
            _circle(ctx, ex + 0.6 * sc, ey - 0.3, 0.25 * sc, (1, 1, 1), outline=False)
            ox = ex - rx if inner_right else ex + rx
            ix = ex + rx if inner_right else ex - rx
            ctx.move_to(ox, ey + 0.4 * sc)
            ctx.curve_to(ox, ey - ry - 0.3, ix, ey - ry - 0.3, ix, ey)
            ctx.set_line_width(1.1); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
        by = -3.4
        ox = ex - 2.1 * sc if inner_right else ex + 2.1 * sc
        ix = ex + 1.8 * sc if inner_right else ex - 1.6 * sc
        ctx.move_to(ox, by + bo + 0.6); ctx.curve_to(ox, by + bo - 0.5, ix, by + bi - 0.6, ix, by + bi)
        ctx.set_line_width(2.1 * sc); ctx.set_line_cap(1); ctx.set_source_rgb(*HAIR); ctx.stroke()
    if expr in ("angry", "determined", "shout"):
        _seg(ctx, (4.4, -3.4), (4.6, -1.8), 0.6, shade(skin, 0.55), outline=False)
    if expr == "sad":
        _seg(ctx, (2.6, 0.9), (2.3, 2.8), 0.8, (0.6, 0.8, 0.95), outline=False)
    if expr == "smile":
        for cx in (0.8, 8.4):
            ctx.set_source_rgba(0.85, 0.35, 0.25, 0.45); ctx.arc(cx, 3.0, 1.7, 0, TAU); ctx.fill()
    ctx.move_to(5.3, -1.0); ctx.curve_to(6.0, 1.0, 7.4, 2.6, 7.2, 3.6)
    ctx.curve_to(6.6, 4.4, 5.4, 4.3, 4.9, 3.8)
    ctx.set_line_width(1.0); ctx.set_source_rgb(*shade(skin, 0.5)); ctx.stroke()
    _circle(ctx, 5.9, 3.9, 0.45, shade(skin, 0.45), outline=False)
    _circle(ctx, 6.4, 1.8, 0.5, mix(skin, RIM, 0.5), outline=False)
    cx, cy = 5.6, 7.6
    lift = 0.5 * mc
    _poly(ctx, [(cx - 2.8, cy - 2.4 - lift), (cx - 0.3, cy - 3.5), (cx + 0.3, cy - 3.5),
                (cx + 3.0, cy - 2.5 - lift), (cx + 1.0, cy - 2.8), (cx - 1.0, cy - 2.7)], HAIR, outline=False)
    _mouth(ctx, skin, mouth, expr, mc)
    _poly(ctx, [(3.8, 10.4 + jaw), (7.6, 9.9 + jaw), (6.6, 12.8 + jaw), (4.6, 13.0 + jaw)], HAIR, outline=False)


def _dao(ctx, hand, ang, kit, glow=0.0):
    trim = hex2rgb(kit.get("mau_vien", "#A5D6A7"))
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    P = lambda t, s: (hand[0] + d[0] * t + n[0] * s, hand[1] + d[1] * t + n[1] * s)
    _seg(ctx, P(-11, 0), P(3, 0), 3.2, (0.30, 0.16, 0.08))
    _poly(ctx, [P(4, 2.2), P(40, 1.6), P(50, -0.5), P(44, -5.5), P(26, -6.2), P(4, -3.0)], (0.78, 0.79, 0.82), lw=1.4)
    _seg(ctx, P(6, 1.0), P(42, 0.6), 1.0, (0.95, 0.96, 1.0), outline=False)
    _seg(ctx, P(6, -3.2), P(44, -3.5), 0.8, (0.55, 0.56, 0.60), outline=False)
    _seg(ctx, P(3, 5), P(3, -7), 2.4, trim)
    if glow > 0:
        ctx.set_source_rgba(1, 1, 0.9, 0.35 * glow)
        ctx.set_line_width(8); ctx.move_to(*P(6, -2)); ctx.line_to(*P(48, -2)); ctx.stroke()


def _full(ctx, kit, anim, ph, expr, mouth):
    p = pose(anim, ph, "slash")
    s = math.sin(TAU * ph)
    if anim in ("idle", "walk", "run"):
        amp = {"idle": 2, "walk": 14, "run": 26}[anim]
        p["armB"] = (12 + amp * s, 18 if anim != "run" else 45)
        if anim != "idle":
            a0, a1 = p["armF"]; p["armF"] = (a0 - amp * 0.6 * s, a1)
    if expr == "neutral":
        expr = {"attack": "shout", "run": "determined", "die": "sad", "dead": "sad"}.get(anim, expr)
    cloth = hex2rgb(kit.get("mau_ao", "#2E7D32"))
    leather = hex2rgb(kit.get("mau_giap", "#4E342E"))
    trim = hex2rgb(kit.get("mau_vien", "#A5D6A7"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    pants = shade(cloth, 0.55)
    lying = p["rot"] != 0
    k = min(1.0, abs(p["rot"]) / 95.0)
    ctx.save(); ctx.translate(-20 * k - 6, 1); ctx.scale(30 + 32 * k, 5 + k)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0.05, 0.04, 0.03, 0.34); ctx.fill()
    # đuôi khăn / đầu trễ nhịp sau thân
    sw = {"walk": 2.5, "run": 5.5, "attack": 4.0}.get(anim, 0.8) * math.sin(TAU * ph - 1.2)
    hb = {"walk": 1.0, "run": 1.8}.get(anim, 0.0) * math.sin(2 * TAU * ph - 1.0)
    ctx.save()
    ctx.scale(1.03, 1.03)
    if lying:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    neck = _pt(sh, 180 + lean, 4)
    head = _pt(sh, 180 + lean, 13)
    head = (head[0], head[1] + hb)

    def leg(lg, dk):
        kn = _pt(hip, lg[0], 25); f = _pt(kn, lg[0] - lg[1], 24)
        _seg(ctx, hip, kn, 12, shade(pants, dk))
        _seg(ctx, kn, f, 9, shade(skin, dk))
        _seg(ctx, mix(kn, f, 0.25), mix(kn, f, 0.7), 9.5, shade((0.82, 0.78, 0.66), dk))
        _poly(ctx, [(f[0] - 4, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 10, f[1] + 1.5), (f[0] - 4, f[1] + 1.5)],
              shade(skin, 0.9 * dk), lw=1)

    def arm(a, dk):
        e = _pt(sh, a[0], 15); hnd = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 10, shade(cloth, dk))
        _seg(ctx, e, hnd, 8, shade(skin, dk))
        _seg(ctx, e, mix(e, hnd, 0.15), 10, shade(cloth, dk * 0.9), outline=False)
        if dk >= 1.0:
            _seg(ctx, (e[0] + 2.5, e[1]), (hnd[0] + 2.5, hnd[1]), 1.2, mix(skin, RIM, 0.45), outline=False)
        _circle(ctx, hnd[0], hnd[1], 4.2, shade(skin, dk), lw=1)
        return hnd, a[0] + a[1]

    hB, aB = arm(p["armB"], 0.78)
    _dao(ctx, hB, aB, kit, 1.0 if anim == "attack" and 0.35 < ph < 0.6 else 0.0)
    leg(p["legB"], 0.78)
    nx, ny = math.cos(math.radians(lean)), math.sin(math.radians(lean))
    torso = [(hip[0] - 14 * nx, hip[1] - 14 * ny), (hip[0] + 14 * nx, hip[1] + 14 * ny),
             (sh[0] + 13 * nx, sh[1] + 13 * ny), (sh[0] - 13 * nx, sh[1] - 13 * ny)]
    _lpoly(ctx, torso, cloth)
    mid = mix(hip, sh, 0.55)
    vest = [(mid[0] - 3 * nx, mid[1] - 3 * ny), (hip[0] + 13 * nx, hip[1] + 13 * ny - 2),
            (sh[0] + 12 * nx, sh[1] + 12 * ny), (sh[0] + 1 * nx, sh[1] + 1 * ny)]
    _lpoly(ctx, vest, leather, lw=1.4)
    _seg(ctx, (sh[0] - 2 * nx, sh[1] - 2 * ny), mix(hip, sh, 0.35), 1.6, trim, outline=False)
    _lpoly(ctx, [(hip[0] - 14, hip[1] - 2), (hip[0] + 14, hip[1] - 2), (hip[0] + 17 + sw * 0.4, hip[1] + 17),
                 (hip[0] - 17 + sw * 0.4, hip[1] + 17)], shade(cloth, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 3, hip[1] + 2), (hip[0] - 5, hip[1] + 16), 0.9, shade(cloth, 0.6), outline=False)
    _seg(ctx, (hip[0] - 14, hip[1] - 1), (hip[0] + 14, hip[1] - 1), 4.5, CHAR)
    _seg(ctx, (hip[0] - 10, hip[1]), (hip[0] - 15 - sw * 0.6, hip[1] + 12), 2.5, CHAR)
    leg(p["legF"], 1.0)
    _seg(ctx, sh, neck, 9, shade(skin, 0.75))
    ctx.save(); ctx.translate(*head); ctx.rotate(math.radians(lean * 0.5 + hb * 1.5))
    _head(ctx, kit, expr, mouth, sw)
    ctx.restore()
    arm(p["armF"], 1.0)
    ctx.restore()


def _bust(ctx, kit, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#2E7D32"))
    leather = hex2rgb(kit.get("mau_giap", "#4E342E"))
    trim = hex2rgb(kit.get("mau_vien", "#A5D6A7"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    br = 1.2 * math.sin(TAU * ph)
    talk = 0.0 if mouth == "X" else 1.5 * math.sin(TAU * ph * 2)
    tilt = {"sad": 7, "fear": -5, "angry": -4, "shout": -6, "smile": 3}.get(expr, 0)
    _seg(ctx, (-44, -40 + br), (-20, 10), 6, (0.30, 0.16, 0.08))
    _seg(ctx, (-46, -34 + br), (-38, -46 + br), 4, trim)
    # thân với vai tròn
    ctx.move_to(-50, 70); ctx.line_to(-54, 6 + br)
    ctx.curve_to(-54, -18 + br, -40, -30 + br, -14, -32 + br); ctx.line_to(14, -32 + br)
    ctx.curve_to(42, -30 + br, 56, -18 + br, 56, 6 + br); ctx.line_to(52, 70); ctx.close_path()
    path = ctx.copy_path(); ctx.set_source_rgb(*cloth); ctx.fill()
    _lit(ctx, lambda: ctx.append_path(path), -54, 56, 0.4, 0.16)
    ctx.append_path(path); ctx.set_line_width(2.5); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    # đường nách tách tay áo
    for x0, c in ((-42, shade(cloth, 0.55)), (44, shade(cloth, 0.7))):
        ctx.move_to(x0, -14 + br); ctx.curve_to(x0 - 2, 20, x0, 50, x0 + (2 if x0 > 0 else -2), 70)
        ctx.set_line_width(1.6); ctx.set_source_rgb(*c); ctx.stroke()
    _lpoly(ctx, [(10, -20 + br), (40, -16 + br), (42, 70), (20, 70)], leather, lw=2)
    _lpoly(ctx, [(-40, -16 + br), (-8, -22 + br), (-14, 70), (-40, 70)], shade(leather, 0.85), lw=2)
    for y in (10, 32, 54):
        _seg(ctx, (14 + y * 0.1, y + br * 0.3), (40, y - 2), 1.2, shade(leather, 0.65), outline=False)
        _seg(ctx, (-38, y), (-12, y + 1), 1.2, shade(leather, 0.6), outline=False)
    ctx.move_to(30, -30 + br); ctx.curve_to(50, -24 + br, 56, -10 + br, 56, 6 + br); ctx.line_to(52, 66)
    ctx.set_line_width(2.2); ctx.set_source_rgba(*RIM, 0.6); ctx.stroke()
    _seg(ctx, (-14, -31 + br), (12, 14), 4, trim)
    _seg(ctx, (14, -31 + br), (2, -6), 4, shade(trim, 0.8))
    _seg(ctx, (-50, 50), (52, 50), 7, CHAR)
    _poly(ctx, [(-24, 46), (-16, 50), (-24, 54), (-30, 50)], shade(CHAR, 0.85), lw=1.2)
    _seg(ctx, (-24, 54), (-28, 68), 3, shade(CHAR, 0.75))
    # bóng đầu đổ lên ngực
    ctx.save(); ctx.translate(-2, -26 + br); ctx.scale(20, 7); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(*SHD, 0.28); ctx.fill()
    _lpoly(ctx, [(-12, -26 + br), (16, -26 + br), (16, -44 + br), (-10, -44 + br)], shade(skin, 0.95), lw=2)
    ctx.move_to(-11, -43 + br); ctx.line_to(15, -43 + br); ctx.line_to(15, -36 + br); ctx.curve_to(6, -32 + br, -4, -34 + br, -11, -37 + br)
    ctx.close_path(); ctx.set_source_rgba(*SHD, 0.38); ctx.fill()
    ctx.save(); ctx.translate(4, -66 + br + talk * 0.4); ctx.rotate(math.radians(tilt + talk * 0.6))
    ctx.scale(2.6, 2.6)
    _head(ctx, kit, expr, mouth, 0.8 * math.sin(TAU * ph))
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 đơn vị = 1,8 m.
       view="bust": nửa người, gốc giữa ngực, đầu cao ~60 đơn vị."""
    ph = ph % 1.0
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        if anim not in ("idle", "walk", "run", "attack", "die", "dead"):
            anim = "idle"
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
