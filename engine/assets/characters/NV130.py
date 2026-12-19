# -*- coding: utf-8 -*-
"""NV130 – Đặng Tất (tướng Hậu Trần, 1407–1409). Kiểu cắt giấy 2D, cairo."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV130", "ten": "Đặng Tất", "height": 1.03}
TAU = math.tau
CAPE = hex2rgb("#1F618D")
HAIR = (0.10, 0.08, 0.07)
GREY = (0.55, 0.53, 0.50)
BRONZE = (0.72, 0.52, 0.22)
TASSEL = (0.78, 0.12, 0.10)
SHADOW = (0.12, 0.06, 0.04)
LIP = (0.62, 0.30, 0.26)
RIM = (1.0, 0.95, 0.78)


def _src(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _cel(x0, x1, base, k=0.45, dark=0.72):
    g = cairo.LinearGradient(x0, 0, x1, 0)
    d = shade(base, dark); hi = mix(base, RIM, 0.16)
    for t, c in ((0, d), (k, d), (k + 0.001, base), (0.86, base), (0.861, hi), (1, hi)):
        g.add_color_stop_rgb(t, *c)
    return g


def _fillpath(ctx, src, lw=1.8):
    ctx.set_source(src) if isinstance(src, cairo.Pattern) else _src(ctx, src)
    ctx.fill_preserve(); ctx.set_line_width(lw); _src(ctx, OUTLINE); ctx.stroke()


def _polyg(ctx, pts, base, k=0.45, lw=1.8):
    xs = [p[0] for p in pts]
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _fillpath(ctx, _cel(min(xs), max(xs), base, k), lw)


def _limb(ctx, p, q, w, col):
    _seg(ctx, p, q, w, col)
    o = w * 0.27
    ctx.set_line_width(w * 0.42); _src(ctx, shade(col, 0.7))
    ctx.move_to(p[0] - o, p[1]); ctx.line_to(q[0] - o, q[1]); ctx.stroke()


# độ rộng, độ mở, độ chu môi
MOUTHS = {"X": (4.2, 0.0, 0), "A": (5.2, 6.2, 0), "E": (6.4, 3.0, 0), "I": (6.6, 1.5, 0),
          "O": (3.6, 5.0, 0.8), "U": (2.6, 3.4, 1.2), "F": (4.8, 1.2, 0)}
# (trong, ngoài, nâng) – độ lệch lông mày
BROWS = {"angry": (3.4, -1.8, 0.8), "determined": (2.0, -0.6, 0.6), "sad": (-3.0, 1.6, 0.2),
         "fear": (-2.6, -1.0, -2.6), "shout": (3.6, -2.0, 0.4), "smile": (-0.8, -0.8, -1.0)}


def _head(ctx, kit, expr="neutral", mouth="X", ph=0.0, closed=False):
    skin = hex2rgb(kit.get("mau_da", "#c68e5a"))
    trim = hex2rgb(kit.get("mau_vien", "#ffcc00"))
    ow, oh, rnd = MOUTHS.get(mouth, MOUTHS["X"])
    if expr == "shout":
        ow, oh = max(ow, 6.0), max(oh, 6.6)
    elif expr == "fear":
        oh = max(oh, 2.4)
    jaw = oh * 0.55
    _poly(ctx, [(-10, -4), (-4, -4), (-5, 6), (-10.5, 4.5)], HAIR, lw=1.2)
    _poly(ctx, [(-4, 6), (3, 7), (2.5, 14), (-4.5, 14)], shade(skin, 0.72), lw=1.2)
    ctx.move_to(-8.5, -4)
    ctx.curve_to(-9.5, 4, -6, 9 + jaw, 0, 10.5 + jaw)
    ctx.curve_to(5, 12 + jaw, 9.5, 10 + jaw, 10.2, 6 + jaw * 0.5)
    ctx.line_to(10.6, 1)
    ctx.curve_to(11.2, -3, 10.5, -7, 8, -8)
    ctx.curve_to(3, -11, -7, -10, -8.5, -4)
    ctx.close_path()
    _fillpath(ctx, _cel(-9, 11, skin, 0.38), 1.6)
    # viền sáng má phải
    ctx.move_to(10.3, 0.5); ctx.curve_to(10.2, 4, 9.6, 7, 8.6, 8.5)
    ctx.set_line_width(0.9); _src(ctx, RIM, 0.55); ctx.stroke()
    _circle(ctx, -2.6, 1.2, 2.4, shade(skin, 0.85), lw=1.1)
    ctx.arc(-2.4, 1.3, 1.1, 0.5, 4.5); ctx.set_line_width(0.7); _src(ctx, shade(skin, 0.55)); ctx.stroke()
    bi, bo, bl = BROWS.get(expr, (0.4, 0, 0))
    eh = {"fear": 1.7, "angry": 0.7, "determined": 0.85, "sad": 0.8, "shout": 1.3}.get(expr, 1.0)
    for ex, ey, sc in ((4.2, -1.0, 1.15), (8.9, -1.2, 0.9)):
        if closed or expr == "smile":
            cu = -1.4 if (expr == "smile" and not closed) else 0.6
            ctx.move_to(ex - 1.7 * sc, ey); ctx.curve_to(ex - 0.5, ey + cu, ex + 0.5, ey + cu, ex + 1.7 * sc, ey)
            ctx.set_line_width(1.2); _src(ctx, OUTLINE); ctx.stroke()
            continue
        ctx.save(); ctx.translate(ex, ey); ctx.scale(1.8 * sc, 1.3 * eh * sc); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _src(ctx, (0.98, 0.96, 0.9)); ctx.fill_preserve(); ctx.set_line_width(0.6); _src(ctx, OUTLINE); ctx.stroke()
        _circle(ctx, ex + 0.5 * sc, ey + 0.1, 1.05 * sc * (0.65 if expr == "fear" else 1), (0.06, 0.04, 0.03), outline=False)
        _circle(ctx, ex + 0.85 * sc, ey - 0.4, 0.35 * sc, (1, 1, 1), outline=False)
        ctx.move_to(ex - 2.0 * sc, ey - 0.2)
        ctx.curve_to(ex - 0.5, ey - 1.8 * eh * sc, ex + 0.8, ey - 1.7 * eh * sc, ex + 2.0 * sc, ey - 0.5)
        ctx.set_line_width(1.2); _src(ctx, OUTLINE); ctx.stroke()
    yb = -4.8 + bl
    for p0, p1, w in (((1.6, yb + bo), (6.4, yb + bi), 2.5), ((7.7, yb + bi * 0.8), (10.6, yb + bo * 0.7), 2.0)):
        ctx.set_line_width(w); _src(ctx, HAIR); ctx.move_to(*p0); ctx.line_to(*p1); ctx.stroke()
    ctx.set_line_width(0.7); _src(ctx, shade(skin, 0.55))
    if expr in ("angry", "shout", "determined"):
        ctx.move_to(7.0, -5.6); ctx.line_to(7.2, -3.0); ctx.stroke()
    if expr in ("sad", "fear"):
        ctx.move_to(4.8, -7.0); ctx.line_to(7.6, -7.3); ctx.stroke()
    _poly(ctx, [(7.0, -1.8), (11.4, 3.3), (8.2, 4.1)], mix(skin, (0, 0, 0), 0.08), lw=1.0)
    _poly(ctx, [(7.0, -1.8), (8.2, 4.1), (7.2, 3.6)], shade(skin, 0.72), outline=False)
    if expr == "smile":
        ctx.move_to(2.6, 3.0); ctx.curve_to(2.0, 4.5, 2.2, 6.0, 3.0, 7.0); ctx.stroke()
    if expr == "fear":
        _circle(ctx, -4.5, -5.5, 1.1, (0.75, 0.88, 1.0), lw=0.5)
    # ria mảnh cao, để lộ miệng
    _poly(ctx, [(4.4, 5.0), (7.0, 4.4), (10.2, 4.9), (10.8, 6.8), (9.2, 5.7), (7.0, 5.5), (4.8, 5.8), (3.2, 7.2)], HAIR, lw=0.7)
    mx, my = 7.0, 8.0
    up = {"smile": -1.4, "sad": 1.2, "fear": 0.7, "angry": 0.6}.get(expr, 0.0)
    if oh < 0.2:
        ctx.move_to(mx - ow / 2, my + up); ctx.curve_to(mx - 1, my + 0.4, mx + 1, my + 0.4, mx + ow / 2, my + up * 0.6)
        ctx.set_line_width(1.3); _src(ctx, (0.30, 0.10, 0.08)); ctx.stroke()
    else:
        top = my - 0.4
        ctx.move_to(mx - ow / 2, my + up * 0.5)
        ctx.curve_to(mx - ow / 3, top - rnd, mx + ow / 3, top - rnd, mx + ow / 2, my + up * 0.3)
        ctx.curve_to(mx + ow / 2.2, my + oh, mx - ow / 2.2, my + oh, mx - ow / 2, my + up * 0.5)
        ctx.close_path()
        _src(ctx, (0.25, 0.06, 0.05)); ctx.fill_preserve()
        if rnd:
            ctx.set_line_width(1.0 + rnd); _src(ctx, LIP); ctx.stroke()
        else:
            ctx.set_line_width(1.1); _src(ctx, OUTLINE); ctx.stroke()
        if mouth in ("A", "E", "I", "F") or expr == "shout":
            _poly(ctx, [(mx - ow / 2.5, my - 0.3), (mx + ow / 2.5, my - 0.3), (mx + ow / 2.7, my + 0.9), (mx - ow / 2.7, my + 0.9)],
                  (0.97, 0.94, 0.86), outline=False)
        if oh > 2.4:
            _circle(ctx, mx, my + oh * 0.68, ow * 0.27, (0.80, 0.34, 0.32), outline=False)
        if mouth == "F":
            ctx.move_to(mx - ow / 2, my + 1.2); ctx.line_to(mx + ow / 2, my + 1.2)
            ctx.set_line_width(1.4); _src(ctx, LIP); ctx.stroke()
    by = 10.8 + jaw
    _poly(ctx, [(5.0, by - 0.4), (8.6, by - 0.6), (8.0, by + 4.0), (6.6, by + 8.0), (5.3, by + 3.6)], HAIR, lw=0.8)
    ctx.set_line_width(0.5); _src(ctx, GREY)
    ctx.move_to(6.2, by + 0.6); ctx.line_to(6.5, by + 6); ctx.move_to(7.5, by + 0.6); ctx.line_to(7.2, by + 4); ctx.stroke()
    # mũ trụ đồng chóp nhọn
    _poly(ctx, [(-11, -6), (-13.5, 5), (-5.5, 5.5), (-6, -6)], (0.30, 0.20, 0.13), lw=1.3)
    ctx.move_to(-11, -5.5); ctx.curve_to(-11.5, -15, -4, -18, 0, -19)
    ctx.curve_to(4, -18, 11.5, -15, 11.2, -5.5); ctx.close_path()
    _fillpath(ctx, _cel(-11, 11, BRONZE, 0.42), 1.6)
    ctx.set_line_width(0.8); _src(ctx, shade(BRONZE, 0.6))
    for dx in (-5, 0, 5):
        ctx.move_to(dx * 0.4, -18.5); ctx.line_to(dx, -6.5)
    ctx.stroke()
    ctx.move_to(4.5, -15.5); ctx.curve_to(7.5, -13.5, 9, -11, 9.4, -8.2)
    ctx.set_line_width(1.4); _src(ctx, RIM, 0.9); ctx.stroke()
    _poly(ctx, [(-12, -3.6), (12.5, -3.6), (12.2, -6.6), (-11.8, -6.6)], trim, lw=1.2)
    ctx.set_line_width(0.8); _src(ctx, (1, 1, 0.85)); ctx.move_to(2, -6.0); ctx.line_to(11.5, -6.0); ctx.stroke()
    _seg(ctx, (0, -18.5), (0.5, -25), 1.8, BRONZE)
    sway = 1.5 * math.sin(TAU * ph)
    for i, dx in enumerate((-3.5, -1.5, 0.5, 2.5)):
        _seg(ctx, (0.5, -24), (dx - 3 + sway, -17 + (i % 2) * 2), 1.6, TASSEL, outline=False)
    _circle(ctx, 0.5, -24.5, 2.4, TASSEL, lw=1.0)
    ctx.rectangle(-8.5, -3.6, 19.5, 2.0); _src(ctx, SHADOW, 0.32); ctx.fill()


def _dao(ctx, hand, ang, trim, ph=0.0, swoosh=0.0, center=None):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    back = (hand[0] - d[0] * 32, hand[1] - d[1] * 32)
    tip = (hand[0] + d[0] * 62, hand[1] + d[1] * 62)
    if swoosh > 0 and center:
        bm = (tip[0] + d[0] * 26, tip[1] + d[1] * 26)
        r = math.hypot(bm[0] - center[0], bm[1] - center[1])
        ca = math.atan2(bm[1] - center[1], bm[0] - center[0])
        for i, w in enumerate((12, 7)):
            ctx.new_path(); ctx.arc_negative(center[0], center[1], r - i * 6, ca, ca - 1.3)
            ctx.set_line_width(w); _src(ctx, (1, 1, 0.95), 0.25 + 0.2 * i); ctx.stroke()
    _seg(ctx, back, tip, 3.2, (0.38, 0.14, 0.08))
    _circle(ctx, back[0], back[1], 2.4, BRONZE, lw=1)
    c = (tip[0] - d[0] * 2, tip[1] - d[1] * 2)
    _seg(ctx, (c[0] - n[0] * 4, c[1] - n[1] * 4), (c[0] + n[0] * 4, c[1] + n[1] * 4), 2.4, trim)
    P = lambda s, t: (tip[0] + d[0] * s + n[0] * t, tip[1] + d[1] * s + n[1] * t)
    _poly(ctx, [tip, P(30, 2), P(38, -6), P(22, -9), P(4, -7)], (0.78, 0.80, 0.84), lw=1.4)
    _seg(ctx, P(4, -5), P(30, -3), 1.2, (1, 1, 1), outline=False)
    w = 3 * math.sin(TAU * ph)
    _seg(ctx, c, (c[0] - n[0] * 3 + w, c[1] + 10), 2.5, TASSEL, outline=False)


def _full(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#1565C0"))
    armor = hex2rgb(kit.get("mau_giap", "#4E342E"))
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    skin = hex2rgb(kit.get("mau_da", "#c68e5a"))
    pants = shade(cloth, 0.55)
    p = pose(anim, ph, "slash")
    s = math.sin(TAU * ph)
    if anim == "idle":
        p["armB"] = (25 + 3 * s, 55)
    elif anim in ("walk", "run"):
        big = anim == "run"
        lf, lb = p["legF"], p["legB"]
        p["legF"] = (lf[0] * 1.15, lf[1] * 1.4)
        p["legB"] = (lb[0] * 1.15, lb[1] * 1.4)
        p["armF"] = ((30 if big else 18) * s + 15, 40 if big else 25)
    rotk = abs(p["rot"]) / 95.0
    ctx.save(); ctx.translate(-10 - 30 * rotk, 0); ctx.scale(1.0 + 1.6 * rotk, 0.22)
    ctx.arc(0, 0, 26, 0, TAU); ctx.restore()
    _src(ctx, (0.08, 0.05, 0.03), 0.35); ctx.fill()
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -51 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 31)
    nod = {"walk": 1.2, "run": 2.0}.get(anim, 0.4) * abs(s)
    head = _pt(sh, 180 + lean, 13 - nod * 0.4)

    def leg(lg, col):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _limb(ctx, hip, k, 10, col); _limb(ctx, k, f, 8.5, col)
        _seg(ctx, (k[0], k[1] + 6), (f[0], f[1] - 4), 7, shade(armor, 0.9), outline=False)
        _poly(ctx, [(f[0] - 4, f[1] - 4), (f[0] + 10, f[1] - 2), (f[0] + 10, f[1] + 2), (f[0] - 4, f[1] + 2)], (0.16, 0.10, 0.07), lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _limb(ctx, sh, e, 8, col); _limb(ctx, e, h, 7, col)
        _seg(ctx, mix(e, h, 0.4), mix(e, h, 0.9), 7.5, armor, outline=False)
        _circle(ctx, h[0], h[1], 3.4, skin, lw=1)
        return h, a[0] + a[1]

    fl = {"run": 24, "walk": 10, "attack": 12}.get(anim, 2) * (0.6 + 0.4 * s)
    _polyg(ctx, [(sh[0] - 4, sh[1] - 2), (sh[0] + 6, sh[1]), (hip[0] - 6, hip[1] + 40 - fl * 0.3),
                 (hip[0] - 26 - fl, hip[1] + 34 - fl * 0.5), (hip[0] - 22 - fl * 0.6, hip[1] + 8)], CAPE, 0.55)
    arm(p["armF"], shade(cloth, 0.78))
    leg(p["legB"], shade(pants, 0.85))
    nx, ny = math.cos(math.radians(lean)), math.sin(math.radians(lean))
    _polyg(ctx, [(hip[0] - 12 * nx, hip[1] - 12 * ny), (hip[0] + 12 * nx, hip[1] + 12 * ny),
                 (sh[0] + 11 * nx, sh[1] + 11 * ny), (sh[0] - 11 * nx, sh[1] - 11 * ny)], cloth, 0.4)
    ch = mix(hip, sh, 0.15)
    vest = [(ch[0] - 11 * nx, ch[1] - 11 * ny), (ch[0] + 11.5 * nx, ch[1] + 11.5 * ny),
            (sh[0] + 10 * nx, sh[1] + 10 * ny + 3), (sh[0] - 10 * nx, sh[1] - 10 * ny + 3)]
    _polyg(ctx, vest, armor, 0.42, 1.5)
    ctx.set_line_width(0.9); _src(ctx, shade(armor, 0.6))
    for i in range(1, 5):
        ctx.move_to(*mix(vest[0], vest[3], i / 5)); ctx.line_to(*mix(vest[1], vest[2], i / 5))
    ctx.stroke()
    _circle(ctx, *mix(vest[2], vest[3], 0.3), 3.6, trim, lw=1)
    _seg(ctx, (hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), 3.5, trim)
    _polyg(ctx, [(hip[0] - 13, hip[1]), (hip[0] + 13, hip[1]), (hip[0] + 16, hip[1] + 18), (hip[0] - 16, hip[1] + 18)],
           shade(cloth, 0.9), 0.45, 1.5)
    for i in range(4):
        x = hip[0] - 12 + i * 8
        _poly(ctx, [(x, hip[1] + 1), (x + 7, hip[1] + 1), (x + 8, hip[1] + 13), (x + 1, hip[1] + 13)],
              shade(armor, 1.05 - 0.1 * (i == 0)), lw=1)
    leg(p["legF"], pants)
    ctx.save(); ctx.translate(sh[0] - 1, sh[1] + 2); ctx.scale(1.0, 0.45); ctx.arc(0, 0, 9, 0, TAU); ctx.restore()
    _src(ctx, SHADOW, 0.32); ctx.fill()
    if anim in ("die", "dead"):
        e = "fear" if anim == "die" else "sad"
        closed = anim == "dead" or ph > 0.7
        m = "O" if anim == "die" else "X"
    else:
        e, closed, m = expr, (anim == "idle" and ph > 0.94), mouth
        if anim == "attack" and 0.3 < ph < 0.65:
            e, m = "shout", "A"
        elif anim == "run" and expr == "neutral":
            e = "determined"
    ctx.save(); ctx.translate(*head); ctx.rotate(math.radians(lean * 0.3)); ctx.scale(1.12, 1.12)
    _head(ctx, kit, e, m, ph, closed)
    ctx.restore()
    hB, aB = arm(p["armB"], cloth)
    if anim != "dead":
        sw = 1.0 if (anim == "attack" and 0.35 < ph < 0.6) else 0.0
        wang = aB if anim == "attack" else 160 + {"walk": 6, "run": 12}.get(anim, 1.5) * s
        _dao(ctx, hB, wang, trim, ph, sw, sh)
        _circle(ctx, hB[0], hB[1], 3.4, skin, lw=1)
    ctx.restore()


def _bust(ctx, kit, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#1565C0"))
    armor = hex2rgb(kit.get("mau_giap", "#4E342E"))
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    br = math.sin(TAU * ph)
    ctx.save(); ctx.translate(0, -br * 0.6)
    _polyg(ctx, [(-46, -10), (30, -14), (44, 60), (-56, 60)], CAPE, 0.5)
    _polyg(ctx, [(-38, -14), (32, -16), (40, 60), (-44, 60)], cloth, 0.42)
    _polyg(ctx, [(-32, -4), (30, -6), (34, 60), (-36, 60)], armor, 0.45, 1.6)
    ctx.set_line_width(1.0); _src(ctx, shade(armor, 0.55))
    for r in range(6):
        y = 4 + r * 9
        for c in range(7):
            x = -32 + c * 10 + (5 if r % 2 else 0)
            ctx.move_to(x, y); ctx.curve_to(x + 2, y + 5, x + 8, y + 5, x + 10, y)
    ctx.stroke()
    _circle(ctx, 4, 18, 9, trim, lw=1.4)
    _circle(ctx, 4, 18, 5.5, shade(trim, 0.75), outline=False)
    _circle(ctx, 6.5, 15.5, 2.2, (1, 1, 0.9), outline=False)
    _poly(ctx, [(-14, -18), (-4, -18), (12, 2), (4, 6)], shade(cloth, 1.08), lw=1.4)
    _seg(ctx, (-4, -18), (12, 2), 2.5, trim, outline=False)
    _polyg(ctx, [(-50, -6), (-22, -18), (-18, 8), (-46, 14)], shade(armor, 0.95), 0.6, 1.6)
    _polyg(ctx, [(22, -18), (44, -8), (46, 12), (24, 8)], shade(armor, 1.08), 0.3, 1.6)
    ctx.move_to(25, -16); ctx.line_to(43, -7.5); ctx.set_line_width(1.6); _src(ctx, RIM, 0.6); ctx.stroke()
    ctx.save(); ctx.translate(-4, -12); ctx.scale(1.0, 0.5); ctx.arc(0, 0, 24, 0, TAU); ctx.restore()
    _src(ctx, SHADOW, 0.34); ctx.fill()
    ctx.save(); ctx.translate(-2, -42); ctx.rotate(0.03 * br); ctx.scale(2.35, 2.35)
    _head(ctx, kit, expr, mouth, ph, ph > 0.95)
    ctx.restore()
    ctx.move_to(-50, -6); ctx.line_to(-56, 60)
    ctx.set_line_width(2); _src(ctx, mix(CAPE, (1, 1, 1), 0.45)); ctx.stroke()
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 đơn vị = 1,8 m.
       view="bust": nửa người, gốc giữa ngực, đầu cao ~60 đơn vị."""
    ph = ph % 1.0
    ctx.save()
    ctx.set_line_join(1); ctx.set_line_cap(1)
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        ctx.scale(META["height"], META["height"])
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
