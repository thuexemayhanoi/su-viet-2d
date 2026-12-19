# -*- coding: utf-8 -*-
"""NV166 - Ngô Thì Nhậm (Tây Sơn, 1788): mưu sĩ, văn nhân Bắc Hà, áo lam, khăn vấn đen, cầm bút lông."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV166", "ten": "Ngô Thì Nhậm", "height": 0.98}

TAU = math.tau
ROBE = hex2rgb("#1A5276")
TURBAN = (0.09, 0.09, 0.11)
HAIR = (0.07, 0.06, 0.06)
BEARD = (0.20, 0.18, 0.17)
INNER = (0.93, 0.91, 0.84)
PANTS = (0.86, 0.84, 0.78)
SHOE = (0.12, 0.09, 0.07)
BAMBOO = (0.72, 0.58, 0.32)
PAPER = (0.95, 0.91, 0.78)
LIGHT = (1.0, 0.95, 0.82)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()


def _fill(ctx, src, lw=1.5):
    if isinstance(src, tuple):
        _c(ctx, src)
    else:
        ctx.set_source(src)
    if lw:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _grad(x0, x1, col):
    """nắng chính từ trên-phải: phía sau tối, phía trước sáng."""
    g = cairo.LinearGradient(x0, 0, x1, 0)
    g.add_color_stop_rgb(0, *shade(col, 0.5))
    g.add_color_stop_rgb(0.55, *col)
    g.add_color_stop_rgb(1, *mix(col, (1, 1, 1), 0.25))
    return g


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


# ---------------------------------------------------------------- đầu (tâm mặt = 0,0)
def _head(ctx, skin, expr="neutral", mouth="X", blink=False):
    sk_d = shade(skin, 0.7)
    m = mouth if mouth in ("A", "E", "I", "O", "U", "F") else "X"
    if expr == "shout" and m == "X":
        m = "A"
    jaw = {"A": 1.6, "O": 1.2, "E": 0.5, "U": 0.5, "I": 0.2}.get(m, 0.0) * (1.3 if expr == "shout" else 1)
    _ell(ctx, -3, -2, 8.5, 8); _fill(ctx, HAIR, 0)
    _ell(ctx, -6.2, 1.5, 1.9, 2.7); _fill(ctx, sk_d, 0.6)
    _ell(ctx, 0.8, 0.5 + jaw * 0.3, 8.3, 10 + jaw * 0.3); _fill(ctx, skin, 0)
    ctx.save(); _ell(ctx, 0.8, 0.5 + jaw * 0.3, 8.3, 10 + jaw * 0.3); ctx.clip()
    ctx.arc(-10, 3, 10.5, 0, TAU); _c(ctx, sk_d, 0.6); ctx.fill()              # mặt khuất nắng
    _ell(ctx, 3.5, -2.2, 3.5, 1.6); _c(ctx, sk_d, 0.35); ctx.fill()            # hốc mắt dưới khăn
    _ell(ctx, 6.0, -4.0, 3.2, 2.0); _c(ctx, LIGHT, 0.25); ctx.fill()           # trán sáng
    cheek = 1.0 if expr == "smile" else 0.0
    _ell(ctx, 6.0, 2.8 - cheek, 2.2, 1.4); _c(ctx, (0.85, 0.40, 0.30), 0.18 + 0.15 * cheek); ctx.fill()
    ctx.restore()
    _ell(ctx, 0.8, 0.5 + jaw * 0.3, 8.3, 10 + jaw * 0.3); ctx.set_line_width(1.0); _c(ctx, OUTLINE); ctx.stroke()
    ctx.arc(0.8, 0.5, 7.6, -1.2, 0.5); ctx.set_line_width(0.7); _c(ctx, LIGHT, 0.5); ctx.stroke()  # viền sáng
    wide = {"fear": 1.45, "shout": 1.25, "angry": 0.9, "determined": 0.85}.get(expr, 1.0)
    tilt = {"angry": 2.0, "determined": 1.1, "shout": 1.4, "sad": -1.7, "fear": -1.9, "smile": -0.5}.get(expr, 0.0)
    for ex, w in ((0.8, 1.7), (5.5, 2.1)):
        ey = -0.8
        if blink:
            _seg(ctx, (ex - w, ey), (ex + w, ey), 0.8, OUTLINE, outline=False)
        elif expr == "smile":
            ctx.arc(ex, ey + 0.9, w * 0.9, math.pi * 1.15, math.pi * 1.85)
            ctx.set_line_width(0.9); _c(ctx, OUTLINE); ctx.stroke()
        else:
            _ell(ctx, ex, ey, w, 1.35 * wide); _fill(ctx, (0.97, 0.95, 0.9), 0.5)
            r = 0.6 if expr == "fear" else 0.95
            _circle(ctx, ex + 0.45, ey + 0.1, r, (0.06, 0.04, 0.03), outline=False)
            _circle(ctx, ex + 0.7, ey - 0.3, 0.3, (1, 1, 1), outline=False)
            if expr in ("angry", "determined"):
                inner = ex + w if ex < 3 else ex - w
                _poly(ctx, [(ex - w, ey - 1.6), (ex + w, ey - 1.6), (inner, ey - 0.1)], sk_d, outline=False)
            _seg(ctx, (ex - w, ey - 1.15 * wide), (ex + w, ey - 1.25 * wide), 0.65, OUTLINE, outline=False)
        if expr in ("sad", "fear"):
            _seg(ctx, (ex - w * 0.6, ey + 2.0), (ex + w * 0.6, ey + 1.8), 0.4, sk_d, outline=False)
    by = -3.9 - (0.8 if expr in ("fear", "sad") else 0) - (0.6 if expr == "shout" else 0)
    _seg(ctx, (-1.2, by - 0.2), (2.5, by + tilt), 1.7, HAIR, outline=False)
    _seg(ctx, (3.9, by + tilt), (7.8, by - 0.4), 1.8, HAIR, outline=False)
    if expr in ("angry", "determined", "shout"):
        _seg(ctx, (3.0, -3.2), (3.3, -1.7), 0.5, sk_d, outline=False)
    # mũi gọn, không vượt quá viền mặt nhiều
    _poly(ctx, [(6.8, -1.0), (9.0, 2.7), (7.4, 3.5), (6.5, 3.0)], skin, lw=0.6)
    _seg(ctx, (6.0, 3.9), (7.9, 3.9), 0.7, sk_d, outline=False)
    # miệng
    mx, my = 4.6, 6.8
    smile = {"smile": 1.6, "sad": -1.4, "angry": -0.9, "fear": -0.7, "determined": -0.4}.get(expr, 0.0)
    shapes = {"A": (3.2, 4.0), "E": (3.5, 2.2), "I": (3.4, 1.4), "O": (2.3, 3.4), "U": (1.5, 2.0), "F": (2.8, 1.1)}
    if m == "X":
        ctx.move_to(mx - 2.9, my - 0.5 * smile)
        ctx.curve_to(mx - 1, my + 0.9 * smile, mx + 1, my + 0.9 * smile, mx + 2.6, my - 0.6 * smile)
        ctx.set_line_width(1.0); _c(ctx, (0.35, 0.12, 0.10)); ctx.stroke()
        _seg(ctx, (mx - 1, my + 1.7), (mx + 1.2, my + 1.7), 0.5, shade(skin, 0.82), outline=False)
    else:
        w, h = shapes[m]
        if expr == "shout":
            w, h = w * 1.15, h * 1.3
        _ell(ctx, mx, my + h * 0.4, w, h * 0.6 + 0.3); _fill(ctx, (0.30, 0.07, 0.06), 0.7)
        ctx.save(); _ell(ctx, mx, my + h * 0.4, w, h * 0.6 + 0.3); ctx.clip()
        if m in ("A", "E", "I", "F"):
            ctx.rectangle(mx - w, my - 1, 2 * w, 1.0 + (0.4 if m == "I" else 0)); _c(ctx, (0.96, 0.94, 0.88)); ctx.fill()
        if m in ("A", "O", "E"):
            _ell(ctx, mx, my + h * 0.9, w * 0.6, h * 0.3); _c(ctx, (0.80, 0.35, 0.32)); ctx.fill()
        ctx.restore()
        if m == "F":
            _seg(ctx, (mx - 2.4, my + 1.5), (mx + 2.4, my + 1.4), 1.2, (0.72, 0.42, 0.36), outline=False)
        if m in ("O", "U"):
            _ell(ctx, mx, my + h * 0.4, w + 0.5, h * 0.6 + 0.8); ctx.set_line_width(0.9); _c(ctx, (0.66, 0.34, 0.28)); ctx.stroke()
    # ria mép + chòm râu nhọn
    for p, q in (((6.3, 4.4), (2.0, 6.0)), ((6.9, 4.4), (8.5, 6.3))):
        ctx.move_to(*p); ctx.curve_to(p[0] - 0.4, p[1] + 0.6, q[0] + 0.6, q[1] - 0.8, *q)
        ctx.set_line_width(0.95); _c(ctx, BEARD); ctx.stroke()
    jb = jaw * 1.6
    _poly(ctx, [(3.0, 9.8 + jb), (6.4, 9.6 + jb), (5.0, 16.5 + jb)], BEARD, lw=0.5)
    _seg(ctx, (4.6, 10.7 + jb), (4.9, 15 + jb), 0.4, (0.42, 0.40, 0.38), outline=False)
    # khăn xếp đen Bắc Hà
    _path(ctx, [(-8.6, -3.2), (9.4, -4.6), (9.0, -10.4), (-8.0, -11.2)]); _fill(ctx, _grad(-9, 9, TURBAN), 1.0)
    for i in range(4):
        y = -4.6 - i * 1.6
        _seg(ctx, (-8.2, y + 1.0), (9.0, y - 0.4), 0.5, (0.30, 0.30, 0.34), outline=False)
    _ell(ctx, 0.2, -11.0, 8.4, 2.6); _fill(ctx, (0.14, 0.14, 0.17), 0.8)
    _seg(ctx, (2.0, -12.4), (6.5, -11.6), 0.7, (0.45, 0.45, 0.50), outline=False)


# ---------------------------------------------------------------- tư thế
def _pose(anim, ph):
    s = math.sin(TAU * ph)
    p = dict(bob=0.6 * s, lean=2, legF=(4, 3), legB=(-3, 3), armF=(30, 70), armB=(12, 25), rot=0.0, blink=False)
    if anim == "idle":
        p["armF"] = (28 + 3 * s, 75); p["armB"] = (10 - 2 * s, 25)
        p["blink"] = 0.90 < ph < 0.95
    elif anim in ("walk", "run"):
        run = anim == "run"
        amp = 34 if run else 22
        c = math.cos(TAU * ph)
        p["legF"] = (amp * s, 6 + (26 if run else 14) * max(0.0, -c))
        p["legB"] = (-amp * s, 6 + (26 if run else 14) * max(0.0, c))
        p["bob"] = (3.5 if run else 2.0) * abs(s)
        p["lean"] = 11 if run else 4
        sw = (34 if run else 24) * s
        p["armF"] = (35 - sw * 0.4, 75 if run else 70)
        p["armB"] = (10 + sw, 50 if run else 22)
    elif anim == "attack":
        p["legF"] = (18, 8); p["legB"] = (-14, 4)
        if ph < 0.4:
            k = ph / 0.4
            p["armF"] = (30 + 110 * k, 70 - 60 * k); p["lean"] = -3 * k
        elif ph < 0.6:
            k = (ph - 0.4) / 0.2
            p["armF"] = (140 - 50 * k, 10 - 10 * k); p["lean"] = -3 + 13 * k
        else:
            k = (ph - 0.6) / 0.4
            p["armF"] = (90 - 20 * k, 20 * k); p["lean"] = 10 - 6 * k
        p["armB"] = (-10, 30)
    elif anim == "die":
        k = min(1.0, ph * 1.3)
        p["rot"] = -90 * k * k
        p["armF"] = (30 + 90 * k, 40); p["armB"] = (20 + 60 * k, 20)
        p["legF"] = (20 * k, 15); p["legB"] = (-8, 8); p["blink"] = ph > 0.5
    elif anim == "dead":
        p["rot"] = -90; p["armF"] = (120, 40); p["armB"] = (80, 20)
        p["legF"] = (20, 15); p["legB"] = (-8, 8); p["blink"] = True
    return p


def _brush(ctx, hand, ang, L=17):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    tip = (hand[0] + d[0] * L, hand[1] + d[1] * L)
    _seg(ctx, (hand[0] - d[0] * 5, hand[1] - d[1] * 5), tip, 1.8, BAMBOO)
    _poly(ctx, [(tip[0] + n[0] * 1.3, tip[1] + n[1] * 1.3), (tip[0] + d[0] * 6, tip[1] + d[1] * 6),
                (tip[0] - n[0] * 1.3, tip[1] - n[1] * 1.3)], (0.06, 0.05, 0.05), lw=0.6)


def _arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 14)
    h = _pt(e, a[0] + a[1], 13)
    _seg(ctx, sh, e, 9, col); _seg(ctx, e, h, 8, col)
    ang = math.radians(a[0] + a[1]); d = (math.sin(ang), math.cos(ang)); n = (-d[1], d[0])
    c0 = (h[0] - d[0] * 8, h[1] - d[1] * 8)
    # ống tay áo giao lĩnh loe rộng
    _poly(ctx, [(c0[0] + n[0] * 4, c0[1] + n[1] * 4), (h[0] - d[0] * 2 + n[0] * 8, h[1] - d[1] * 2 + n[1] * 8),
                (h[0] - d[0] * 1 - n[0] * 7, h[1] - d[1] * 1 - n[1] * 7), (c0[0] - n[0] * 4, c0[1] - n[1] * 4)],
          shade(col, 0.92), lw=1.2)
    _circle(ctx, h[0], h[1], 3.0, skin, lw=1)
    return h, a[0] + a[1]


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    trim = mix(hex2rgb(kit.get("mau_vien", "#FFE082")), INNER, 0.4)
    p = _pose(anim, ph)
    lying = abs(p["rot"]) / 90.0
    ctx.save(); ctx.translate(-6 - 38 * lying, 0); ctx.scale(20 + 30 * lying, 4.5)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore(); _c(ctx, (0, 0, 0), 0.28); ctx.fill()
    ctx.save()
    if p["rot"]:
        # xoay quanh hông, hạ dần thân xuống để nằm sát đất
        ctx.translate(0, -48 + 38 * lying); ctx.rotate(math.radians(p["rot"])); ctx.translate(0, 48)
    hip = (0, -48 - p["bob"]); lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    neck = _pt(sh, 180 + lean, 5)
    head = _pt(sh, 180 + lean, 15)
    hB, aB = _arm(ctx, sh, p["armB"], shade(ROBE, 0.72), shade(skin, 0.82))
    ctx.save(); ctx.translate(*hB); ctx.rotate(-math.radians(aB) + math.pi / 2 + 0.3)
    ctx.rectangle(-9, -2.6, 18, 5.2); _fill(ctx, shade(PAPER, 0.92), 1.0)
    _seg(ctx, (-10, 0), (10, 0), 1.4, (0.55, 0.22, 0.12), outline=False)
    ctx.restore()

    def leg(lg, col):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 8, col); _seg(ctx, k, f, 7, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2.5), (f[0] + 10, f[1] + 2), (f[0] - 3, f[1] + 2)], SHOE, lw=1)
    leg(p["legB"], shade(PANTS, 0.75))
    leg(p["legF"], PANTS)
    nx, ny = math.cos(math.radians(lean)), math.sin(math.radians(lean))
    sway = 0.09 * (p["legF"][0] - p["legB"][0])
    hemy = hip[1] + 32
    front = [(sh[0] + 10 * nx, sh[1] + 10 * ny), (hip[0] + 12, hip[1]), (hip[0] + 15 + sway, hemy - 1)]
    robe = [(sh[0] - 9.5 * nx, sh[1] - 9.5 * ny)] + front + [(hip[0] - 14 + sway * 0.5, hemy + 1), (hip[0] - 12, hip[1])]
    _path(ctx, robe); _fill(ctx, _grad(hip[0] - 15, hip[0] + 15, ROBE), 1.6)
    ctx.move_to(*front[0]); ctx.line_to(*front[1]); ctx.line_to(*front[2])
    ctx.set_line_width(1.2); _c(ctx, LIGHT, 0.45); ctx.stroke()
    for dx in (-7, 3):
        _seg(ctx, (hip[0] + dx, hip[1] + 4), (hip[0] + dx * 1.2 + sway * 0.6, hemy - 2), 0.8, shade(ROBE, 0.6), outline=False)
    cx, cy = neck
    _poly(ctx, [(cx - 4, cy), (cx + 3, cy), (hip[0] + 6, hip[1] - 12), (hip[0] + 3, hip[1] - 12)], INNER, lw=0.8)
    _seg(ctx, (hip[0] + 6, hip[1] - 12), (hip[0] + 12 + sway, hemy - 2), 0.9, shade(ROBE, 0.5), outline=False)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3.2, trim)
    _seg(ctx, (hip[0] + 4, hip[1]), (hip[0] + 6 + sway, hip[1] + 15), 2, trim)
    _seg(ctx, sh, neck, 6, shade(skin, 0.75))
    _ell(ctx, sh[0] - 1, sh[1] + 1, 7, 2.2); _c(ctx, (0, 0, 0), 0.25); ctx.fill()
    ctx.save(); ctx.translate(head[0] + 1, head[1]); ctx.rotate(math.radians(lean) * 0.5); ctx.scale(0.95, 0.95)
    _head(ctx, skin, expr, mouth, p["blink"])
    ctx.restore()
    hF, aF = _arm(ctx, sh, p["armF"], ROBE, skin)
    _brush(ctx, hF, aF if anim == "attack" else aF + 80)
    if anim == "attack" and 0.4 < ph < 0.75:
        ctx.arc(hF[0], hF[1], 20, -0.9, 0.3); ctx.set_line_width(1.5); _c(ctx, (0.1, 0.1, 0.12), 0.45); ctx.stroke()
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    trim = mix(hex2rgb(kit.get("mau_vien", "#FFE082")), INNER, 0.4)
    br = 1.2 * math.sin(TAU * ph)
    ctx.save(); ctx.translate(0, -br * 0.5)
    # thân: vai dốc, ngực thu dần
    ctx.move_to(-48, 70); ctx.curve_to(-47, 30, -46, 4, -40, -6)
    ctx.curve_to(-32, -20, -18, -25, -6, -27); ctx.line_to(14, -27)
    ctx.curve_to(28, -25, 40, -16, 44, -2); ctx.curve_to(47, 20, 48, 45, 49, 70); ctx.close_path()
    _fill(ctx, _grad(-48, 49, ROBE), 2.2)
    ctx.move_to(14, -26); ctx.curve_to(28, -24, 39, -15, 43, -2); ctx.curve_to(46, 20, 47, 45, 48, 68)
    ctx.set_line_width(2.0); _c(ctx, LIGHT, 0.4); ctx.stroke()
    for x0, x1 in ((-30, -36), (-14, -20)):
        _seg(ctx, (x0, 8), (x1, 68), 1.4, shade(ROBE, 0.55), outline=False)
    # cổ + bóng cằm
    _poly(ctx, [(-5, -36), (12, -36), (12, -22), (-5, -20)], shade(skin, 0.8), lw=1.5)
    _ell(ctx, 3, -32, 11, 5); _c(ctx, (0, 0, 0), 0.3); ctx.fill()
    # cổ áo giao lĩnh
    _poly(ctx, [(-12, -26), (-3, -27), (18, 26), (11, 28)], INNER, lw=1.3)
    _poly(ctx, [(20, -27), (11, -25), (8, 6), (13, 4)], INNER, lw=1.3)
    _ell(ctx, 3, -20, 13, 3.5); _c(ctx, (0, 0, 0), 0.2); ctx.fill()
    _seg(ctx, (18, 26), (36, 68), 1.2, shade(ROBE, 0.5), outline=False)
    _seg(ctx, (-47, 60), (48, 60), 5, trim)
    tilt = {"sad": 0.08, "shout": -0.08, "angry": 0.04, "fear": -0.05}.get(expr, 0.0)
    ctx.save(); ctx.translate(4, -58); ctx.rotate(tilt); ctx.scale(2.3, 2.3)
    _head(ctx, skin, expr, mouth, 0.93 < ph < 0.97 and expr in ("neutral", "determined"))
    ctx.restore()
    # tay cầm bút trước ngực: ống tay rộng, nắm tay bọc cán bút
    up = {"shout": 20, "determined": 10, "angry": 14, "fear": 6}.get(expr, 0) + 2 * br
    hx, hy = 24, 32 - up
    _ell(ctx, hx - 4, hy + 22, 20, 7); _c(ctx, (0, 0, 0), 0.22); ctx.fill()          # bóng tay đổ lên áo
    ctx.move_to(34, -4); ctx.curve_to(46, 10, 44, hy, hx + 14, hy + 12)
    ctx.curve_to(hx + 4, hy + 26, hx - 14, hy + 26, hx - 18, hy + 14)
    ctx.curve_to(hx - 8, hy + 4, 18, 10, 34, -4); ctx.close_path()
    _fill(ctx, _grad(hx - 18, hx + 22, ROBE), 1.8)
    ctx.move_to(hx - 15, hy + 14); ctx.curve_to(hx - 6, hy + 8, hx + 6, hy + 8, hx + 13, hy + 12)
    ctx.set_line_width(2.2); _c(ctx, trim); ctx.stroke()
    ctx.save(); ctx.translate(hx, hy + 4); ctx.scale(2.0, 2.0)
    _brush(ctx, (0, 0), 168, 16)
    ctx.restore()
    _ell(ctx, hx, hy + 6, 6, 5.2); _fill(ctx, skin, 1.5)
    _ell(ctx, hx + 3.5, hy + 3, 2.4, 1.8); _fill(ctx, mix(skin, LIGHT, 0.2), 1.0)      # ngón cái
    for i in range(3):
        _seg(ctx, (hx - 3, hy + 5 + i * 2.2), (hx + 2, hy + 5 + i * 2.2), 0.8, shade(skin, 0.65), outline=False)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc = điểm chạm đất, quay phải, 100 đv = 1,8 m.
       view="bust": cận cảnh, gốc giữa ngực, đầu cao ~60 đv. expr/mouth: biểu cảm và khẩu hình."""
    kit = kit or {}
    ph = ph % 1.0
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        ctx.scale(META["height"], META["height"])
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
