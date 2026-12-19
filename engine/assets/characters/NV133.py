# -*- coding: utf-8 -*-
"""NV133 – Đặng Dung (tướng Hậu Trần, 1407–1409). Gươm, áo lam sẫm, giáp da nâu, râu dài điểm bạc."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV133", "ten": "Đặng Dung", "height": 1.02}
TAU = math.tau
ROBE = hex2rgb("#154360")
HAIR = (0.10, 0.08, 0.07)
GREY = (0.66, 0.64, 0.60)
LIGHT = (1.0, 0.96, 0.85)
SHADOW = (0.08, 0.05, 0.10)
EXPR = {
    "neutral": (0.3, 0.85, 0.0), "angry": (1.8, 0.75, -0.7), "determined": (1.1, 0.7, -0.25),
    "sad": (-2.0, 0.55, -1.2), "shout": (1.6, 1.1, 0.0), "smile": (-0.4, 0.55, 1.1),
    "fear": (-1.9, 1.35, -0.5),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _grad_fill(ctx, base, x0, x1, outline=True, lw=2.0):
    g = cairo.LinearGradient(x0, 0, x1, 0)
    g.add_color_stop_rgb(0, *shade(base, 0.6))
    g.add_color_stop_rgb(0.6, *base)
    g.add_color_stop_rgb(1, *mix(base, LIGHT, 0.2))
    ctx.set_source(g)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _flat(ctx, base, outline=True, lw=1.5):
    _c(ctx, base)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _ellipse(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()


def _face_path(ctx):
    ctx.move_to(-8, -2)
    ctx.curve_to(-8, -10, 6, -12, 8.5, -4)
    ctx.curve_to(10.5, -1, 10, 6, 8, 9)
    ctx.curve_to(6, 12, -1, 12, -5, 8)
    ctx.curve_to(-8, 5, -8.5, 2, -8, -2)
    ctx.close_path()


def _head(ctx, kit, expr="neutral", mouth="X", ph=0.0, blink=False):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    bronze = mix(hex2rgb(kit.get("mau_giap", "#4E342E")), (0.85, 0.62, 0.22), 0.6)
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    bi, eo, mc = EXPR.get(expr, EXPR["neutral"])
    if blink:
        eo = 0.08
    _path(ctx, [(-9, -4), (-3, -6), (-2, 8), (-8, 9), (-10, 3)]); _c(ctx, HAIR); ctx.fill()
    _ellipse(ctx, -3.2, 1.5, 2.0, 2.8); _flat(ctx, shade(skin, 0.85), lw=0.8)
    _face_path(ctx); _grad_fill(ctx, skin, -8, 10, lw=1.2)
    ctx.save(); _face_path(ctx); ctx.clip()
    ctx.rectangle(-10, -6, 22, 3.4); _c(ctx, SHADOW, 0.28); ctx.fill()
    _ellipse(ctx, -6, 3, 4, 9); _c(ctx, SHADOW, 0.18); ctx.fill()
    ctx.restore()
    _ellipse(ctx, -3.2, 1.5, 1.0, 1.6); _c(ctx, shade(skin, 0.7)); ctx.fill()
    _ellipse(ctx, 4.2, 3.6, 2.2, 1.3); _c(ctx, (0.85, 0.42, 0.32), 0.2 + (0.12 if expr == "smile" else 0)); ctx.fill()
    _path(ctx, [(-7.5, -4), (-1, -7), (-2.5, -1), (-6, 1)]); _c(ctx, HAIR); ctx.fill()
    _seg(ctx, (-5.5, -3.5), (-3.5, 0), 0.7, GREY, outline=False)
    for ex, sc, inner in ((0.6, 1.0, 1), (6.3, 0.8, -1)):
        ey = -0.8
        rx, ry = 1.9 * sc, max(0.15, 1.3 * eo * sc)
        _ellipse(ctx, ex, ey, rx, ry); _c(ctx, (0.96, 0.94, 0.88)); ctx.fill()
        if eo > 0.2:
            look = -0.2 if expr == "sad" else 0.5
            _circle(ctx, ex + look * sc, ey + (0.3 if expr == "sad" else 0.1), min(0.9 * sc, ry), (0.08, 0.05, 0.03), outline=False)
            _circle(ctx, ex + 0.85 * sc, ey - 0.3, 0.3 * sc, (1, 1, 1), outline=False)
        ctx.move_to(ex - rx - 0.2, ey); ctx.curve_to(ex - 0.6, ey - ry - 0.5, ex + 0.6, ey - ry - 0.5, ex + rx + 0.2, ey)
        ctx.set_line_width(1.0); _c(ctx, OUTLINE); ctx.stroke()
        if expr == "smile" and not blink:
            ctx.move_to(ex - rx, ey + ry + 0.2); ctx.curve_to(ex - 0.5, ey + ry - 0.6, ex + 0.5, ey + ry - 0.6, ex + rx, ey + ry + 0.2)
            ctx.set_line_width(0.7); ctx.stroke()
        ix, ox, by = ex + inner * 1.9 * sc, ex - inner * 2.2 * sc, -3.6
        ctx.move_to(ox, by + 0.4)
        ctx.curve_to(ox + (ix - ox) * 0.4, by - 0.8, ix - (ix - ox) * 0.2, by - 0.3 + bi * 0.5, ix, by + bi * 0.8)
        ctx.set_line_width(1.4 * sc); ctx.set_line_cap(1); _c(ctx, HAIR); ctx.stroke()
    if expr in ("angry", "determined", "sad", "fear"):
        _seg(ctx, (3.4, -3.2), (3.6, -1.6), 0.45, shade(skin, 0.55), outline=False)
    ctx.move_to(7.2, -1.5); ctx.line_to(10.0, 2.8); ctx.curve_to(9.6, 4.0, 8.4, 4.1, 7.4, 3.6)
    ctx.set_line_width(0.9); _c(ctx, shade(skin, 0.5)); ctx.stroke()
    mx, my = 5.2, 7.2
    m = "A" if expr == "shout" and mouth in ("X", "A") else mouth
    big = 1.35 if expr == "shout" else 1.15
    inside, teeth, lip = (0.38, 0.08, 0.07), (0.96, 0.94, 0.88), shade(skin, 0.62)
    shapes = {"A": (2.3, 2.4), "E": (2.9, 1.2), "I": (3.0, 0.7), "O": (1.7, 2.1), "U": (1.0, 1.1), "L": (2.0, 1.6)}
    jaw = 0.0
    if m in shapes:
        w, h = shapes[m]; w *= big; h *= big
        jaw = h * 0.7
        cy = my + h * 0.35
        _ellipse(ctx, mx, cy, w, h); _flat(ctx, inside, lw=0.8)
        ctx.save(); _ellipse(ctx, mx, cy, w, h); ctx.clip()
        if m in ("A", "E", "I", "L"):
            ctx.rectangle(mx - w, cy - h, 2 * w, h * 0.5); _c(ctx, teeth); ctx.fill()
        if m in ("A", "L"):
            _ellipse(ctx, mx, cy + h * (0.3 if m == "A" else -0.1), w * 0.6, h * 0.45); _c(ctx, (0.80, 0.35, 0.35)); ctx.fill()
        ctx.restore()
        if m in ("O", "U"):
            _ellipse(ctx, mx, cy, w + 0.6, h + 0.6); ctx.set_line_width(1.0 if m == "U" else 0.8); _c(ctx, lip); ctx.stroke()
    elif m == "F":
        ctx.move_to(mx - 2.2, my); ctx.line_to(mx + 2.2, my); ctx.set_line_width(0.9); _c(ctx, OUTLINE); ctx.stroke()
        ctx.rectangle(mx - 1.4, my - 0.1, 2.8, 0.9); _c(ctx, teeth); ctx.fill()
        _seg(ctx, (mx - 1.8, my + 1.2), (mx + 1.8, my + 1.2), 0.9, lip, outline=False)
    elif m in ("M", "B", "P"):
        _seg(ctx, (mx - 2.2, my + 0.2), (mx + 2.2, my + 0.2), 1.4, lip, outline=False)
        ctx.move_to(mx - 2.3, my + 0.2); ctx.line_to(mx + 2.3, my + 0.2); ctx.set_line_width(0.7); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.move_to(mx - 2.4, my - mc * 0.9); ctx.curve_to(mx - 0.8, my + mc * 0.6, mx + 0.8, my + mc * 0.6, mx + 2.2, my - mc * 0.9)
        ctx.set_line_width(0.9); _c(ctx, OUTLINE); ctx.stroke()
    for sx in (-1, 1):
        ctx.move_to(mx + 0.3, my - 1.9)
        ctx.curve_to(mx + sx * 2.2, my - 2.6, mx + sx * 3.4, my - 1.0, mx + sx * 3.6, my + 1.8 + jaw * 0.5)
        ctx.set_line_width(1.0); _c(ctx, HAIR); ctx.stroke()
    # râu cằm: chòm rộng, thuôn, điểm bạc – không còn là que mảnh
    sway = 0.6 * math.sin(TAU * ph)
    by0 = my + 2.2 + jaw
    ctx.move_to(mx - 3.0, by0 - 0.4)
    ctx.curve_to(mx - 1, by0 + 0.6, mx + 1, by0 + 0.6, mx + 2.8, by0 - 0.4)
    ctx.curve_to(mx + 2.6, by0 + 3.5, mx + 1.4 + sway, by0 + 6, mx + 0.4 + sway, by0 + 7.5)
    ctx.curve_to(mx - 0.8 + sway, by0 + 5.5, mx - 2.6, by0 + 3, mx - 3.0, by0 - 0.4)
    ctx.close_path(); _flat(ctx, HAIR, lw=0.6)
    for dx in (-1.0, 0.9):
        _seg(ctx, (mx + dx, by0 + 1), (mx + dx * 0.4 + sway, by0 + 5.8), 0.5, GREY, outline=False)
    ctx.move_to(-10, -3.5); ctx.curve_to(-9, -14, 9, -14, 10, -3.5); ctx.close_path()
    _grad_fill(ctx, bronze, -10, 10, lw=1.2)
    _ellipse(ctx, 4, -9, 3, 1.4); _c(ctx, LIGHT, 0.4); ctx.fill()
    _path(ctx, [(-11.5, -2.5), (11.5, -2.5), (10.5, -5), (-10.5, -5)]); _flat(ctx, shade(bronze, 0.9), lw=1.0)
    _seg(ctx, (-10.5, -3.8), (10.5, -3.8), 0.6, trim, outline=False)
    _seg(ctx, (0, -11), (0, -16), 1.4, bronze)
    for i, a in enumerate((-30, -12, 8)):
        q = _pt((0, -16), 180 + a + 8 * math.sin(TAU * ph + i), 6 + i % 2)
        _seg(ctx, (0, -16), q, 1.8, (0.75, 0.12, 0.10), outline=False)
    _circle(ctx, 0, -16, 1.3, trim, lw=0.6)
    _path(ctx, [(-10, -2.5), (-11.5, 5), (-7, 5), (-7, -2.5)]); _flat(ctx, shade(bronze, 0.72), lw=0.9)
    ctx.move_to(8.5, -4); ctx.curve_to(10.5, -1, 10, 6, 8, 9)
    ctx.set_line_width(0.6); _c(ctx, LIGHT, 0.55); ctx.stroke()
    ctx.move_to(3, -11.5); ctx.curve_to(7, -11, 9.5, -8, 10, -4)
    ctx.set_line_width(0.6); ctx.stroke()


def _sword(ctx, hand, ang, kit, glint=0.0, L=46):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    g0 = (hand[0] + d[0] * 4, hand[1] + d[1] * 4)
    tip = (hand[0] + d[0] * L, hand[1] + d[1] * L)
    t5 = (tip[0] - d[0] * 5, tip[1] - d[1] * 5)
    pts = [(g0[0] + n[0] * 2, g0[1] + n[1] * 2), (t5[0] + n[0] * 2, t5[1] + n[1] * 2), tip,
           (t5[0] - n[0] * 2, t5[1] - n[1] * 2), (g0[0] - n[0] * 2, g0[1] - n[1] * 2)]
    _poly(ctx, pts, (0.80, 0.82, 0.86), lw=1.2)
    _seg(ctx, g0, t5, 0.8, (1, 1, 1), outline=False)
    _seg(ctx, (g0[0] - n[0] * 5, g0[1] - n[1] * 5), (g0[0] + n[0] * 5, g0[1] + n[1] * 5), 2.2, trim)
    _seg(ctx, hand, (hand[0] - d[0] * 9, hand[1] - d[1] * 9), 3, (0.30, 0.12, 0.08))
    _circle(ctx, hand[0] - d[0] * 10, hand[1] - d[1] * 10, 1.8, trim, lw=0.8)
    if glint > 0.05:
        c = (hand[0] + d[0] * L * 0.65, hand[1] + d[1] * L * 0.65)
        r = 7 * glint
        _c(ctx, (1, 1, 0.92), 0.9 * glint); ctx.set_line_width(1.0)
        ctx.move_to(c[0] - r, c[1]); ctx.line_to(c[0] + r, c[1]); ctx.move_to(c[0], c[1] - r); ctx.line_to(c[0], c[1] + r)
        ctx.stroke()


def _full(ctx, kit, anim, ph, expr, mouth):
    p = pose(anim, ph, "slash")
    armor = hex2rgb(kit.get("mau_giap", "#4E342E"))
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    flagc = hex2rgb(kit.get("mau_co", "#0D47A1"))
    pants = (0.16, 0.14, 0.13)
    lying = p["rot"] != 0
    k = min(1, abs(p["rot"]) / 95) if lying else 0
    _ellipse(ctx, -6 - 25 * k, 0, 34 + 40 * k, 5.0); _c(ctx, SHADOW, 0.4); ctx.fill()
    ctx.save()
    if lying:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -51 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 31)
    neck = _pt(sh, 180 + lean, 4)
    head = _pt(sh, 180 + lean, 14)
    nrm = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, dark):
        kn = _pt(hip, lg[0], 25); f = _pt(kn, lg[0] - lg[1], 24)
        col = shade(pants, 0.8) if dark else pants
        _seg(ctx, hip, kn, 10, col); _seg(ctx, kn, f, 8.5, col)
        bt = (0.14, 0.09, 0.06) if dark else (0.20, 0.13, 0.08)
        _seg(ctx, _pt(kn, lg[0] - lg[1], 12), f, 9, bt)
        _poly(ctx, [(f[0] - 4, f[1] - 3), (f[0] + 10, f[1] - 2), (f[0] + 10, f[1] + 2), (f[0] - 4, f[1] + 2)], bt, lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 8, col); _seg(ctx, e, h, 7, col)
        _seg(ctx, _pt(e, a[0] + a[1], 5), _pt(e, a[0] + a[1], 12), 7.5, shade(armor, 0.9))
        _circle(ctx, h[0], h[1], 3.4, skin, lw=1)
        return h, a[0] + a[1]

    sw = 4 * math.sin(TAU * ph) + (8 if anim == "run" else 0)
    _path(ctx, [(sh[0] - 2, sh[1] - 3), (sh[0] + 5, sh[1]), (hip[0] - 10, hip[1] + 40), (hip[0] - 30 - sw, hip[1] + 34)])
    _flat(ctx, shade(flagc, 0.7), lw=2)
    arm((70, 40) if anim == "idle" else p["armF"], shade(ROBE, 0.7))
    leg(p["legB"], True)
    _path(ctx, [(hip[0] - 12, hip[1] - 3), (hip[0] + 12, hip[1] - 3), (hip[0] + 17 + lean * 0.2, hip[1] + 24), (hip[0] - 17, hip[1] + 24)])
    _grad_fill(ctx, ROBE, hip[0] - 17, hip[0] + 17, lw=1.5)
    leg(p["legF"], False)
    torso = [(hip[0] - 12 * nrm[0], hip[1] - 12 * nrm[1]), (hip[0] + 12 * nrm[0], hip[1] + 12 * nrm[1]),
             (sh[0] + 10 * nrm[0], sh[1] + 10 * nrm[1]), (sh[0] - 10 * nrm[0], sh[1] - 10 * nrm[1])]
    _path(ctx, torso); _flat(ctx, ROBE, lw=2)
    mid = mix(hip, sh, 0.45)
    vest = [mix(torso[0], torso[3], 0.08), mix(torso[1], torso[2], 0.08), mix(torso[1], torso[2], 0.85), mix(torso[0], torso[3], 0.85)]
    _path(ctx, vest); _grad_fill(ctx, armor, mid[0] - 12, mid[0] + 12, lw=1.4)
    for i in range(1, 5):
        ctx.move_to(*mix(vest[0], vest[3], i / 5)); ctx.line_to(*mix(vest[1], vest[2], i / 5))
    ctx.set_line_width(0.9); _c(ctx, shade(armor, 0.65)); ctx.stroke()
    _circle(ctx, *mix(mid, sh, 0.4), 3.2, mix(armor, (0.85, 0.62, 0.22), 0.6), lw=1)
    _seg(ctx, (sh[0] - 4, sh[1] - 1), (sh[0] + 4, sh[1] + 7), 2.2, trim, outline=False)
    _seg(ctx, (hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), 3.5, trim)
    _seg(ctx, (hip[0] - 4, hip[1] + 1), (hip[0] - 26, hip[1] + 18), 4, (0.22, 0.12, 0.08))
    _seg(ctx, neck, sh, 6, skin)
    _seg(ctx, neck, mix(neck, sh, 0.6), 6, shade(skin, 0.7), outline=False)
    ctx.save(); ctx.translate(*head); ctx.rotate(math.radians(-lean * 0.5)); ctx.scale(1.15, 1.15)
    blink = anim == "idle" and (ph % 0.5) > 0.47
    if anim in ("die", "dead"):
        e2, blink = "sad", anim == "dead" or ph > 0.6
    elif anim == "attack":
        e2 = "shout" if expr == "neutral" else expr
    else:
        e2 = expr
    _head(ctx, kit, e2, mouth, ph, blink)
    ctx.restore()
    a = (62 + 3 * math.sin(TAU * ph), 30) if anim == "idle" else p["armB"]
    hF, aF = arm(a, ROBE)
    glint = max(0.0, math.sin(TAU * ph * 2)) ** 6 if anim == "idle" else 0.0
    if not lying:
        _sword(ctx, hF, aF if anim != "idle" else 100, kit, glint)
    _seg(ctx, mix(torso[1], torso[2], 0.1), mix(torso[1], torso[2], 0.9), 0.9, LIGHT, outline=False)
    ctx.restore()
    if lying:      # gươm rơi xuống đất cạnh thân
        _sword(ctx, (-30 - 30 * k, -2 - 6 * (1 - k)), 95 - 20 * (1 - k), kit, 0.0, 40)


def _bust(ctx, kit, anim, ph, expr, mouth):
    armor = hex2rgb(kit.get("mau_giap", "#4E342E"))
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    flagc = hex2rgb(kit.get("mau_co", "#0D47A1"))
    br = 0.9 * math.sin(TAU * ph)
    tilt = {"sad": 6, "shout": -5, "angry": -2, "fear": -3, "smile": -2}.get(expr, 0)
    dy = {"sad": 2.5, "shout": -1.5, "fear": 1.0}.get(expr, 0)
    ctx.save(); ctx.translate(0, br * 0.4)
    _path(ctx, [(-44, -14), (36, -18), (46, 60), (-52, 60)]); _flat(ctx, shade(flagc, 0.7), lw=2)
    _path(ctx, [(-36, -20), (32, -22), (40, 60), (-42, 60)]); _grad_fill(ctx, ROBE, -42, 40)
    _path(ctx, [(-28, -10), (26, -12), (30, 60), (-32, 60)]); _grad_fill(ctx, armor, -32, 30, lw=1.6)
    for r in range(5):
        y = 0 + r * 12
        for c in range(5):
            x = -24 + c * 12 + (6 if r % 2 else 0)
            ctx.new_sub_path(); ctx.arc(x, y, 6, 0.2, math.pi - 0.2)
    ctx.set_line_width(1.0); _c(ctx, shade(armor, 0.6)); ctx.stroke()
    _circle(ctx, 2, 12, 7, mix(armor, (0.85, 0.62, 0.22), 0.6), lw=1.4)
    _circle(ctx, 4, 10, 2.5, mix((0.95, 0.85, 0.5), LIGHT, 0.5), outline=False)
    for x, kk in ((-34, 0.72), (30, 1.0)):
        _ellipse(ctx, x, -14, 13, 9); _flat(ctx, shade(armor, kk), lw=1.5)
        _seg(ctx, (x - 11, -10), (x + 11, -10), 1.4, trim, outline=False)
    _ellipse(ctx, 34, -18, 6, 3); _c(ctx, LIGHT, 0.3); ctx.fill()
    _path(ctx, [(-8, -36), (8, -36), (10, -16), (-9, -16)]); _flat(ctx, skin, lw=1.4)
    _path(ctx, [(-8, -36), (8, -36), (9, -26), (-9, -24)]); _c(ctx, SHADOW, 0.35); ctx.fill()
    _path(ctx, [(-12, -20), (-2, -6), (12, -22), (15, -18), (-2, 2), (-15, -17)]); _flat(ctx, ROBE, lw=1.2)
    _seg(ctx, (-12, -19), (-2, -5), 1.6, trim, outline=False); _seg(ctx, (13, -20), (-2, -5), 1.6, trim, outline=False)
    _seg(ctx, (-30, -30), (-40, -56), 4, (0.30, 0.12, 0.08)); _seg(ctx, (-36, -30), (-24, -34), 3, trim)
    ctx.save(); ctx.translate(2, -54 + dy); ctx.rotate(math.radians(tilt)); ctx.scale(2.6, 2.6)
    blink = (ph % 0.5) > 0.47 and expr != "shout"
    _head(ctx, kit, expr, mouth, ph, blink)
    ctx.restore()
    ctx.move_to(32, -22); ctx.line_to(40, 60); ctx.set_line_width(1.5); _c(ctx, LIGHT, 0.6); ctx.stroke()
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 đơn vị = 1,8 m.
       view="bust": nửa người, gốc giữa ngực, đầu cao ~60 đơn vị.
       mouth: X (nghỉ), A, E, I, O, U, L, F, M/B/P."""
    ph = ph % 1.0
    ctx.save()
    ctx.set_line_join(1)
    ctx.set_tolerance(0.3)
    if view == "bust":
        _bust(ctx, kit, anim, ph, expr, mouth)
    else:
        ctx.scale(META["height"], META["height"])
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
