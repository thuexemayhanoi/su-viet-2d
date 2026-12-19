# -*- coding: utf-8 -*-
"""NV164 - Nguyễn Huệ (Quang Trung), Tây Sơn. Cutout 2D vẽ bằng cairo.
Ánh sáng chính từ trên-phải, mặt tối đổ về bên trái, bóng đổ dưới chân."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

TAU = math.tau
META = {"id": "NV164", "ten": "Nguyễn Huệ (Quang Trung)", "height": 1.02}

HAIR = (0.08, 0.06, 0.05)
DARKIN = (0.30, 0.06, 0.05)
LIP = (0.58, 0.30, 0.26)
TEETH = (0.97, 0.95, 0.88)
TONGUE = (0.80, 0.36, 0.34)
GOLD = (0.93, 0.76, 0.22)
IRON = (0.80, 0.82, 0.86)
WARM = (1, 0.93, 0.8)
HAIR_BLOBS = ((-7, -3, 5.2), (-9, 2.5, 4.2), (-6, 6.5, 3.6), (-3, -8, 5), (2, -9, 4.5), (-9.5, -4.5, 3.4))


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell_path(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=1.5, a=1.0):
    _ell_path(ctx, x, y, rx, ry)
    _c(ctx, rgb, a)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _line(ctx, pts, w, rgb, a=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.set_line_cap(1); ctx.set_line_join(1); ctx.set_line_width(w); _c(ctx, rgb, a); ctx.stroke()


def _lit_poly(ctx, pts, rgb, x0, x1, lw=2.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    g = cairo.LinearGradient(x0, 0, x1, 0)
    for t, k in ((0, 0.62), (0.45, 0.85), (1, 1.08)):
        c = shade(rgb, k) if k <= 1 else mix(rgb, WARM, 0.12)
        g.add_color_stop_rgb(t, *c)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


# ---------------------------------------------------------------- miệng
def _mouth(ctx, mouth, expr, big=1.3):
    mx, my = 5.0, 7.0
    if expr == "shout" and mouth in ("X", "E", "I", "F"):
        mouth = "A"
    if expr == "fear" and mouth == "X":
        mouth = "O"
    curve = {"smile": -1.6, "sad": 1.8, "angry": 1.0, "fear": 0.8, "determined": 0.4}.get(expr, 0.0)
    _line(ctx, [(mx - 3.8, my - 2.6), (mx - 0.6, my - 3.8), (mx + 0.8, my - 3.6), (mx + 3.6, my - 2.4)], 1.3, HAIR)
    ctx.save(); ctx.translate(mx, my); ctx.scale(big, big)
    sizes = {"A": (3.0, 3.8), "E": (3.5, 2.0), "I": (3.3, 1.3), "O": (2.1, 3.0), "U": (1.4, 1.7)}
    if mouth in sizes:
        w, h = sizes[mouth]
        if expr == "shout":
            w, h = w * 1.15, h * 1.3
        if mouth == "U":
            _ell(ctx, 0.4, 0.6, 2.3, 2.4, LIP, lw=0.8)
            _ell(ctx, 0.4, 0.6, 0.9, 1.1, DARKIN, outline=False)
            _line(ctx, [(-0.6, 2.4), (1.4, 2.4)], 0.6, mix(LIP, WARM, 0.5))
        else:
            cy = h * 0.3
            _ell(ctx, 0, cy, w + 0.5, h * 0.7 + 0.5, LIP, outline=False)
            _ell(ctx, 0, cy, w, h * 0.7, DARKIN, lw=0.8)
            if mouth in ("A", "E", "I"):
                ctx.save(); _ell_path(ctx, 0, cy, w, h * 0.7); ctx.clip()
                ctx.rectangle(-w, cy - h, 2 * w, h * (0.55 if mouth == "A" else 0.78)); _c(ctx, TEETH); ctx.fill()
                if mouth == "A":
                    _ell(ctx, 0, cy + h * 0.55, w * 0.6, h * 0.35, TONGUE, outline=False)
                ctx.restore()
            if mouth == "O":
                _ell(ctx, 0, cy + h * 0.35, w * 0.5, h * 0.25, TONGUE, outline=False)
            _line(ctx, [(-w * 0.4, cy + h * 0.7 + 0.5), (w * 0.5, cy + h * 0.7 + 0.5)], 0.6, mix(LIP, WARM, 0.5))
            if curve and mouth in ("E", "I"):
                _line(ctx, [(-w - 0.7, curve * 0.6), (-w, 0.2)], 0.8, OUTLINE)
                _line(ctx, [(w + 0.7, curve * 0.6), (w, 0.2)], 0.8, OUTLINE)
    elif mouth == "F":
        ctx.rectangle(-2.4, -0.8, 4.6, 1.4); _c(ctx, TEETH); ctx.fill_preserve()
        ctx.set_line_width(0.6); _c(ctx, OUTLINE); ctx.stroke()
        _line(ctx, [(-2.8, 1.0), (0, 1.7), (2.6, 1.0)], 1.6, LIP)
    else:
        ctx.move_to(-3.0, curve)
        ctx.curve_to(-1, -curve * 0.7, 1, -curve * 0.7, 2.9, curve)
        ctx.set_line_width(1.2); _c(ctx, OUTLINE); ctx.stroke()
        _line(ctx, [(-1.3, 1.6), (1.3, 1.6)], 1.0, mix(LIP, WARM, 0.3), 0.9)
    ctx.restore()
    _poly(ctx, [(mx - 1.2, my + 4.8), (mx + 1.6, my + 4.8), (mx + 0.4, my + 7.2)], HAIR, outline=False)


def _eye(ctx, x, y, sc, expr, look):
    ry = {"angry": 1.0, "determined": 1.2, "fear": 2.5, "shout": 1.8, "sad": 1.1}.get(expr, 1.6) * sc
    rx = (2.6 if expr == "fear" else 2.4) * sc
    if expr == "smile":
        ctx.move_to(x - rx, y + 0.4); ctx.curve_to(x - 1, y - 1.9, x + 1, y - 1.9, x + rx, y + 0.4)
        ctx.set_line_width(1.4); _c(ctx, OUTLINE); ctx.stroke()
        return
    _ell(ctx, x, y, rx, ry, (0.98, 0.97, 0.93), lw=0.7)
    ix = x + 0.5 * sc + look
    ir = min(1.35 * sc, ry) * (0.75 if expr == "fear" else 1.0)
    _circle(ctx, ix, y, ir, (0.22, 0.14, 0.07), outline=False)
    _circle(ctx, ix, y, ir * 0.55, (0.02, 0.02, 0.02), outline=False)
    _circle(ctx, ix + 0.45 * sc, y - 0.4 * sc, 0.45 * sc, (1, 1, 1), outline=False)
    lid = {"angry": 0.9, "determined": 0.6, "sad": 0.9}.get(expr, 0.0)
    _line(ctx, [(x - rx - 0.2, y - ry * 0.3 + (lid if expr == "sad" else 0)), (x, y - ry - 0.1 + lid * 0.4),
                (x + rx + 0.2, y - ry * 0.4 + (lid if expr != "sad" else 0))], 1.3, OUTLINE)


def _head(ctx, x, y, s, kit, expr="neutral", mouth="X", ph=0.0, sooty=False, wind=1.0, big=1.3):
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    wrap = hex2rgb(kit.get("mau_ao", "#C62828"))
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    sw = 2.0 * wind * math.sin(TAU * ph)
    _poly(ctx, [(-8, -7), (-18 - wind * 2, -1 + sw), (-20 - wind * 3, 4 + sw), (-15, 3 + sw * 0.5), (-8, -3)],
          shade(wrap, 0.7), lw=1.0)
    for cx, cy, r in HAIR_BLOBS:
        ctx.new_sub_path(); ctx.arc(cx, cy, r, 0, TAU)
    _c(ctx, OUTLINE); ctx.set_line_width(2.4); ctx.stroke_preserve(); _c(ctx, HAIR); ctx.fill()
    _ell(ctx, 1.2, 0.3, 8.6, 10.3, skin, lw=1.6)
    ctx.save(); _ell_path(ctx, 1.2, 0.3, 8.6, 10.3); ctx.clip()
    _ell(ctx, -6.5, 3.0, 6.5, 12.5, shade(skin, 0.76), outline=False)
    _ell(ctx, 4, 13, 9, 3.4, shade(skin, 0.7), outline=False)
    _ell(ctx, 6.5, -2.5, 3.2, 4.2, mix(skin, WARM, 0.28), outline=False)
    # bóng vành khăn đổ lên trán
    _poly(ctx, [(-10, -6), (11, -8.2), (10, -5.4), (-10, -2.8)], shade(skin, 0.6), outline=False)
    # viền sáng ven phía nguồn sáng
    ctx.arc(1.2, 0.3, 9.3, -0.9, 0.9); ctx.set_line_width(1.4); _c(ctx, mix(skin, WARM, 0.55)); ctx.stroke()
    # bóng đổ của mũi
    _poly(ctx, [(7.6, 3.4), (9.0, 4.1), (6.4, 4.6)], shade(skin, 0.62), outline=False)
    if sooty:
        _ell(ctx, 3, 6, 5, 3, (0.15, 0.13, 0.12), outline=False, a=0.25)
    if expr in ("angry", "shout"):
        _line(ctx, [(2.4, -3.6), (3.0, -2.1)], 0.7, shade(skin, 0.55))
    if expr in ("smile", "angry", "shout"):
        _line(ctx, [(8.6, 3.4), (9.0, 6.6)], 0.7, shade(skin, 0.55))
    if expr == "fear":
        _line(ctx, [(1.5, -8.2), (6, -8.6)], 0.6, shade(skin, 0.6))
    ctx.restore()
    _ell(ctx, -6.6, 1.4, 1.6, 2.6, shade(skin, 0.8), lw=0.8)
    _line(ctx, [(-6.4, 0.2), (-6.9, 2.4)], 0.6, shade(skin, 0.55))
    inner, lift = {"angry": (2.8, 0.6), "shout": (2.2, -0.6), "determined": (1.5, 0.2), "sad": (-2.6, -0.2),
                   "fear": (-2.2, -2.4), "smile": (-0.3, -0.9)}.get(expr, (0, 0))
    by = -5.2 + lift
    _line(ctx, [(3.6, by + inner * 0.7), (5.6, by - 0.8), (8.0, by - 0.2 - inner * 0.2)], 2.1, HAIR)
    _line(ctx, [(-1.6, by - 0.2 - inner * 0.2), (0.2, by - 0.7), (2.0, by + inner * 0.6)], 1.9, HAIR)
    look = 0.3 if expr != "fear" else -0.5
    _eye(ctx, 5.6, -1.6, 1.0, expr, look)
    _eye(ctx, 0.4, -1.6, 0.85, expr, look * 0.8)
    _line(ctx, [(7.6, -1.2), (9.9, 3.0), (8.4, 3.7)], 1.1, shade(skin, 0.5))
    _mouth(ctx, mouth, expr, big)
    _poly(ctx, [(-9.5, -3.5), (9.5, -5.8), (9.0, -10.5), (4, -14.5), (-5, -14.0), (-9.6, -10)], wrap, lw=1.5)
    _poly(ctx, [(-9.6, -10), (-5, -14.0), (-3, -9), (-9.5, -6.3)], shade(wrap, 0.7), outline=False)
    _line(ctx, [(-4, -13.2), (5, -12.4)], 0.8, mix(wrap, (1, 1, 1), 0.35))
    _seg(ctx, (-9.3, -4.6), (9.3, -7.0), 1.4, hex2rgb(kit.get("mau_vien", "#FFEB3B")), outline=False)
    _circle(ctx, -9, -6.5, 2.4, shade(wrap, 0.75), lw=1.0)
    ctx.restore()


# ---------------------------------------------------------------- gươm
def _sword(ctx, hand, ang, trail=0.0):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    if trail > 0:
        base_a = math.atan2(d[1], d[0])
        ctx.arc_negative(hand[0], hand[1], 44, base_a, base_a - 1.6)
        ctx.set_line_width(9); _c(ctx, (1, 0.97, 0.85), 0.4 * trail); ctx.stroke()
    tip = (hand[0] + d[0] * 46, hand[1] + d[1] * 46)
    mid = (hand[0] + d[0] * 26 + n[0] * 3.5, hand[1] + d[1] * 26 + n[1] * 3.5)
    base = (hand[0] + d[0] * 5, hand[1] + d[1] * 5)
    ctx.move_to(*base); ctx.curve_to(mid[0], mid[1], mid[0], mid[1], *tip)
    ctx.set_line_width(5.5); _c(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(3.5); _c(ctx, IRON); ctx.stroke()
    _seg(ctx, (base[0] + n[0] * 5, base[1] + n[1] * 5), (base[0] - n[0] * 5, base[1] - n[1] * 5), 2.5, GOLD)
    _seg(ctx, hand, (hand[0] - d[0] * 9, hand[1] - d[1] * 9), 3, (0.25, 0.12, 0.08))


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    robe = hex2rgb(kit.get("mau_ao", "#C62828"))
    vest = hex2rgb(kit.get("mau_giap", "#212121"))
    trim = hex2rgb(kit.get("mau_vien", "#FFEB3B"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    pants = (0.13, 0.11, 0.10)
    p = pose(anim, ph, "slash")
    if anim == "idle":
        p["armF"] = (18, 70); p["armB"] = (20, 40)
    if expr == "neutral" and anim == "attack":
        expr = "shout"
    dying = anim in ("die", "dead")
    if dying:
        expr = "sad"
        mouth = "A" if anim == "die" else "X"
        k0 = 1.0 if anim == "dead" else min(1.0, ph * 1.3)
        p["legF"] = (8 * k0, 6); p["legB"] = (-6 * k0, 4)
        p["armF"] = (150 * k0 + 20 * (1 - k0), 10); p["armB"] = (165 * k0 + 30 * (1 - k0), 5)
    rot = p["rot"]
    k = abs(rot) / 95.0
    moving = anim in ("walk", "run")
    run = 1.6 if anim == "run" else 1.0
    _ell(ctx, -10 - 40 * k, 1, 24 + 34 * k, 4.5 - 1.0 * k, (0, 0, 0), outline=False, a=0.22)
    if not dying:
        _ell(ctx, 3, 0.5, 13, 2.2, (0, 0, 0), outline=False, a=0.3)
    ctx.save()
    if rot:
        ctx.translate(0, -9 * k)
        ctx.rotate(math.radians(rot))
    hip = (0, -51 - p["bob"])
    lean = p["lean"]
    shrug = 1.2 * math.sin(TAU * ph * 2) if moving else 0.0
    sh = _pt(hip, 180 + lean, 31 - shrug)
    hlag = 4 * math.sin(TAU * (ph - 0.2) * 2) * run if moving else 0.0
    head = _pt(sh, 180 + lean + hlag, 14)
    nrm = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, col):
        kn = _pt(hip, lg[0], 25); f = _pt(kn, lg[0] - lg[1], 24)
        _seg(ctx, hip, kn, 9, col); _seg(ctx, kn, f, 8, col)
        _seg(ctx, (kn[0] + (f[0] - kn[0]) * 0.45, kn[1] + (f[1] - kn[1]) * 0.45), f, 9, (0.07, 0.06, 0.06))
        _line(ctx, [(kn[0] + 2.5, kn[1] - 18), (kn[0] + 2.5, kn[1] - 2)], 1.2, mix(col, WARM, 0.25))
        _poly(ctx, [(f[0] - 4, f[1] - 3), (f[0] + 10, f[1] - 2), (f[0] + 10, f[1] + 2.5), (f[0] - 4, f[1] + 2.5)],
              (0.07, 0.06, 0.06), lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 14)
        _seg(ctx, sh, e, 10, col); _seg(ctx, e, h, 8, col)
        _line(ctx, [(sh[0] + 2, sh[1]), (e[0] + 2, e[1])], 1.4, mix(col, WARM, 0.35))
        _seg(ctx, (e[0] + (h[0] - e[0]) * 0.78, e[1] + (h[1] - e[1]) * 0.78), h, 9, trim)
        _circle(ctx, h[0], h[1], 3.4, skin, lw=1)
        return h, a[0] + a[1]

    trail = 1.0 if (anim == "attack" and 0.35 < ph < 0.6) else 0.0
    hB, aB = arm(p["armB"], shade(robe, 0.72))
    if not dying:
        _sword(ctx, hB, aB, trail)
    leg(p["legB"], shade(pants, 0.8))
    sw = p["legF"][0] * 0.25
    lag = (5 * run * math.sin(TAU * (ph - 0.15))) if moving else 0.0
    flare = 4 * run if moving else 0.0
    hem_y = hip[1] + 30
    pts = [(sh[0] - 11 * nrm[0], sh[1] - 11 * nrm[1]), (sh[0] + 11 * nrm[0], sh[1] + 11 * nrm[1]),
           (hip[0] + 14, hip[1]), (hip[0] + 19 + sw + lag, hem_y), (hip[0] - 4 + lag * 0.5, hem_y + 2),
           (hip[0] - 20 - sw * 0.5 - flare, hem_y - 1 - flare * 0.5), (hip[0] - 13, hip[1])]
    _lit_poly(ctx, pts, robe, hip[0] - 20, hip[0] + 18)
    _line(ctx, [(hip[0] + 13, hip[1] + 2), (hip[0] + 17 + sw + lag, hem_y - 2)], 1.4, mix(robe, (1, 0.9, 0.8), 0.4))
    _line(ctx, [(hip[0] - 18 - flare, hem_y - 1), (hip[0] + 18 + sw + lag, hem_y)], 2.4, trim)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vp = [(sh[0] - 9 * nrm[0], sh[1] - 9 * nrm[1]), (sh[0] + 10 * nrm[0], sh[1] + 10 * nrm[1]),
          (hip[0] + 12, hip[1] - 3), (hip[0] - 11, hip[1] - 3)]
    _lit_poly(ctx, vp, mix(vest, (0.3, 0.3, 0.32), 0.25), hip[0] - 11, hip[0] + 12, 1.5)
    _line(ctx, [(sh[0] - 5, sh[1] - 1), (mid[0] + 7, mid[1] + 2)], 2.6, trim)
    _line(ctx, [(sh[0] + 8 * nrm[0], sh[1] + 4), (hip[0] + 11, hip[1] - 6)], 1.0, (0.5, 0.5, 0.5))
    _poly(ctx, [(hip[0] - 13, hip[1] - 6), (hip[0] + 13, hip[1] - 7), (hip[0] + 13, hip[1] - 1), (hip[0] - 13, hip[1])],
          GOLD, lw=1.2)
    _line(ctx, [(hip[0] - 12, hip[1] - 1), (hip[0] - 2, hip[1] - 1)], 1.6, shade(GOLD, 0.6))
    leg(p["legF"], pants)
    _seg(ctx, sh, _pt(sh, 180 + lean, 6), 7, shade(skin, 0.7))
    _head(ctx, head[0], head[1], 1.0, kit, expr, mouth, ph * (2 if anim == "run" else 1),
          sooty=(anim == "attack"), wind=run, big=1.6)
    arm(p["armF"], robe)
    ctx.restore()
    if dying:
        _sword(ctx, (12 + 6 * k, -2), 92 - 30 * (1 - k))


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, ph, expr, mouth):
    robe = hex2rgb(kit.get("mau_ao", "#C62828"))
    vest = hex2rgb(kit.get("mau_giap", "#212121"))
    trim = hex2rgb(kit.get("mau_vien", "#FFEB3B"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    br = math.sin(TAU * ph)
    tilt = {"angry": 3, "shout": -5, "sad": 9, "fear": -6, "determined": 2, "smile": -2}.get(expr, 0)
    dy = {"sad": 3, "fear": 2}.get(expr, 0)
    ctx.save(); ctx.translate(0, br * 0.6)
    pts = [(-52, 40), (-51, -4), (-36, -21), (-10, -27), (12, -27), (36, -21), (51, -4), (52, 40)]
    _lit_poly(ctx, pts, robe, -52, 52, 2.5)
    _line(ctx, [(32, -19), (48, -4)], 2.4, mix(robe, (1, 0.9, 0.8), 0.45))
    _line(ctx, [(-40, 10), (-43, 38)], 1.6, shade(robe, 0.5))
    vp = [(-30, 40), (-26, -14), (-8, -24), (14, -24), (30, -14), (34, 40)]
    _lit_poly(ctx, vp, mix(vest, (0.3, 0.3, 0.32), 0.25), -30, 34)
    # cổ hẹp, ngắn
    _poly(ctx, [(-7, -22), (-6, -42), (11, -42), (12, -22)], shade(skin, 0.85), lw=1.5)
    _poly(ctx, [(-7, -22), (-6, -42), (1, -42), (0, -22)], shade(skin, 0.66), outline=False)
    _poly(ctx, [(-6, -42), (11, -42), (11, -35), (-6, -31)], shade(skin, 0.56), outline=False)
    # cổ áo giao lĩnh trùm lên cổ
    _poly(ctx, [(-4, -28), (14, -28), (8, -12)], (0.95, 0.92, 0.85), lw=1.2)
    _poly(ctx, [(-4, -28), (14, -28), (11, -22), (0, -23)], (0.6, 0.55, 0.5), outline=False)
    _poly(ctx, [(-12, -30), (-4, -30), (16, 14), (8, 18)], trim, lw=1.5)
    _poly(ctx, [(16, -30), (22, -27), (6, 4), (2, 0)], shade(trim, 0.8), lw=1.5)
    _ell(ctx, -26, -18, 16, 5, (0, 0, 0), outline=False, a=0.18)
    for i in range(3):
        _line(ctx, [(20, -6 + i * 12), (28, -2 + i * 12)], 1.0, shade(trim, 0.75), 0.8)
    ctx.save(); ctx.translate(2, -62 + dy); ctx.rotate(math.radians(tilt))
    _head(ctx, 0, 0, 2.3, kit, expr, mouth, ph)
    ctx.restore()
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 = 1,8 m.
       view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao ~60 đơn vị."""
    ph = ph % 1.0
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        ctx.scale(META["height"], META["height"])
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
