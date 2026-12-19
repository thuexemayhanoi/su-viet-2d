# -*- coding: utf-8 -*-
"""NV140 - Lê Sát, tướng Lam Sơn (1420–1423). Cưỡi ngựa trắng, cầm đao, giáp lục.
Vẽ bằng cairo theo kiểu cắt giấy 2D. Gốc full: điểm chạm đất; bust: giữa ngực."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV140", "ten": "Lê Sát", "height": 1.0}
TAU = math.tau
SKIN_DEF = (0.69, 0.48, 0.31)
BEARD = (0.12, 0.09, 0.07)
BRONZE = (0.66, 0.50, 0.22)
IRON = (0.78, 0.78, 0.80)
HORSE = (0.86, 0.84, 0.79)
DARK_MOUTH = (0.25, 0.08, 0.07)
EYE = (0.08, 0.05, 0.04)
KEY_LIGHT_SHADE = 0.22
_GRAD_CACHE = {}

VISEME = {"X": (1.6, 0.0), "A": (1.7, 1.9), "E": (2.1, 0.9), "I": (1.6, 0.4),
          "O": (1.0, 1.3), "U": (0.8, 0.8), "F": (1.5, 0.35), "M": (1.4, 0.0),
          "S": (1.7, 0.35), "D": (1.5, 0.3), "N": (1.6, 0.25), "L": (1.9, 0.5),
          "K": (1.4, 0.6)}
CURVE = {"neutral": 0.0, "angry": -0.7, "determined": -0.2, "sad": -0.9,
         "shout": -0.3, "smile": 0.9, "fear": 0.0}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _grad(rgb, x0, y0, x1, y1):
    """Ánh sáng chính từ trái-trên. Gradient được cache theo khóa để tiết kiệm thời gian vẽ."""
    key = (rgb, x0, y0, x1, y1)
    g = _GRAD_CACHE.get(key)
    if g is None:
        g = cairo.LinearGradient(x0, y0, x1, y1)
        g.add_color_stop_rgb(0.0, *mix(rgb, (1, 1, 1), 0.28))
        g.add_color_stop_rgb(0.5, *rgb)
        g.add_color_stop_rgb(1.0, *shade(rgb, 0.55))
        if len(_GRAD_CACHE) > 256:
            _GRAD_CACHE.clear()
        _GRAD_CACHE[key] = g
    return g


def _fill_path(ctx, pts, src, lw=2.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    if isinstance(src, cairo.Pattern):
        ctx.set_source(src)
    else:
        _c(ctx, src)
    ctx.fill_preserve()
    ctx.set_line_width(lw)
    _c(ctx, OUTLINE)
    ctx.stroke()


def _clip_fill(ctx, pts, x_split, rgb, alpha):
    ctx.save()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.clip()
    _c(ctx, rgb, alpha)
    ctx.rectangle(x_split, -600, 600, 800)
    ctx.fill()
    ctx.restore()


def _shadow_side(ctx, pts, x_split, alpha=KEY_LIGHT_SHADE):
    """Mặt khuất (bên phải x_split) đổ tối theo nguồn sáng trái-trên."""
    _clip_fill(ctx, pts, x_split, (0.05, 0.03, 0.02), alpha)


def _rim(ctx, pts, alpha=0.35):
    """Viền sáng mỏng bên trái, tách khối khỏi nền."""
    ctx.save()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.clip()
    _c(ctx, (1.0, 0.95, 0.8), alpha)
    ctx.rectangle(-600, -600, 14, 1200)
    ctx.fill()
    ctx.restore()


def _ground(ctx, rx=95.0, ry=9.0):
    """Bóng đổ hai lớp: lõi dưới chân, quầng nhạt lệch phải."""
    for k in (1.0, 0.7):
        ctx.save()
        ctx.translate(6, 2)
        ctx.scale(1.0, ry / rx)
        ctx.arc(0, 0, rx * k, 0, TAU)
        ctx.restore()
        _c(ctx, (0.05, 0.04, 0.03), 0.18)
        ctx.fill()


def _stroke(ctx, p, q, w, rgb, cap=1):
    ctx.set_line_cap(cap)
    ctx.set_line_width(w)
    _c(ctx, rgb)
    ctx.move_to(*p)
    ctx.line_to(*q)
    ctx.stroke()


def _arm(ctx, sh, a0, a1, col, skin, hand_r=3.2):
    e = _pt(sh, a0, 15)
    h = _pt(e, a0 + a1, 15)
    _seg(ctx, sh, e, 7, col)
    _seg(ctx, e, h, 6, col)
    _circle(ctx, h[0], h[1], hand_r, skin, lw=1)
    return h


def _glaive(ctx, hand, ang, trim):
    """Đao Lam Sơn: cán dài, lưỡi cong, tua vàng dưới lưỡi."""
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    back = (hand[0] - d[0] * 34, hand[1] - d[1] * 34)
    tip = (hand[0] + d[0] * 92, hand[1] + d[1] * 92)
    _seg(ctx, back, tip, 3.5, (0.36, 0.22, 0.12))
    b0 = (tip[0] - d[0] * 6, tip[1] - d[1] * 6)
    b1 = (tip[0] + d[0] * 22 + n[0] * 16, tip[1] + d[1] * 22 + n[1] * 16)
    b2 = (tip[0] + d[0] * 26 + n[0] * 2, tip[1] + d[1] * 26 + n[1] * 2)
    ctx.move_to(*b0)
    ctx.curve_to(b1[0] + n[0] * 4, b1[1] + n[1] * 4, b1[0], b1[1], b2[0], b2[1])
    ctx.line_to(tip[0] + d[0] * 6 - n[0] * 2, tip[1] + d[1] * 6 - n[1] * 2)
    ctx.close_path()
    ctx.set_source(_grad(IRON, tip[0] - 10, tip[1] - 10, tip[0] + 10, tip[1] + 10))
    ctx.fill_preserve()
    ctx.set_line_width(1.4)
    _c(ctx, OUTLINE)
    ctx.stroke()
    _seg(ctx, (tip[0] - d[0] * 2, tip[1] - d[1] * 2),
         (tip[0] + d[0] * 12, tip[1] + d[1] * 12), 2.2, trim, outline=False)


def _mouth(ctx, mouth, expr, ph):
    """Khẩu hình trong hệ tọa độ mặt (đầu bán kính 10)."""
    mx, my = 5.2, 4.6
    w, h = VISEME.get(mouth, VISEME["X"])
    c = CURVE.get(expr, 0.0)
    if expr == "shout":
        h = max(h, 0.5) * 1.5 + 0.3 * math.sin(TAU * ph)
    if expr == "fear":
        h = max(h, 0.4) * 1.2
    if h < 0.1:
        ctx.move_to(mx - w, my - c * 0.8)
        ctx.curve_to(mx - w * 0.4, my + 0.5, mx + w * 0.4, my + 0.5, mx + w, my - c * 0.8)
        ctx.set_line_width(1.0)
        _c(ctx, DARK_MOUTH)
        ctx.stroke()
        return
    dx = 0.6 if mouth == "U" else 0.0
    ctx.save()
    ctx.translate(mx + dx, my - c * 0.3)
    ctx.scale(w, h)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, DARK_MOUTH)
    ctx.fill_preserve()
    ctx.set_line_width(0.7)
    _c(ctx, OUTLINE)
    ctx.stroke()
    if mouth in ("F", "S", "D"):  # răng trên chạm môi dưới
        _poly(ctx, [(mx - w * 0.7, my - h * 0.8), (mx + w * 0.7, my - h * 0.8),
                    (mx + w * 0.7, my - h * 0.2), (mx - w * 0.7, my - h * 0.2)],
              (0.95, 0.94, 0.9), outline=False)
    if mouth in ("A", "E", "L", "N"):  # lưỡi gợi ý
        _circle(ctx, mx + 0.2, my + h * 0.45, w * 0.45, (0.72, 0.25, 0.25), outline=False)


EXPR = {
    "neutral": (((1.2, -3.6), (7.2, -3.5)), 0.9),
    "angry": (((0.8, -5.2), (7.2, -2.0)), 0.7),
    "determined": (((1.2, -3.6), (7.2, -3.2)), 0.5),
    "sad": (((1.2, -2.6), (7.2, -5.2)), 0.75),
    "shout": (((0.8, -4.8), (7.2, -1.8)), 1.0),
    "smile": (((1.2, -3.8), (7.0, -3.9)), 0.3),
    "fear": (((1.2, -5.4), (7.0, -5.6)), 1.4),
}


def _face(ctx, cx, cy, s, expr, mouth, ph, trim):
    """Đầu và mặt. Tâm (0,0), bán kính 10, nhìn sang phải."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(s, s)
    lw = lambda w: w / s
    skin = SKIN_DEF
    _circle(ctx, -1.5, 1.2, 2.3, shade(skin, 0.9), lw=lw(1.0))
    ctx.arc(0, 0, 10, 0, TAU)
    ctx.set_source(_grad(skin, -8, -8, 8, 8))
    ctx.fill_preserve()
    ctx.set_line_width(lw(2.0))
    _c(ctx, OUTLINE)
    ctx.stroke()
    ctx.save(); ctx.arc(0, 0, 10, 0, TAU); ctx.clip()
    _c(ctx, (0.05, 0.03, 0.02), 0.22); ctx.rectangle(4, -12, 12, 24); ctx.fill()
    ctx.restore()
    _circle(ctx, 4.8, 1.8, 1.6, mix(skin, (0.9, 0.4, 0.3), 0.35), outline=False)
    _stroke(ctx, (-3.2, -1.5), (-2.0, 3.2), lw(2.0), BEARD)
    _poly(ctx, [(-2.2, 3.2), (2.6, 5.0), (6.4, 8.4), (8.4, 6.0), (5.8, 3.9), (2.4, 3.6)],
          BEARD, lw=lw(0.9))
    _stroke(ctx, (4.2, 2.6), (8.0, 2.9), lw(1.5), BEARD)
    ctx.move_to(5.6, -0.8); ctx.line_to(7.9, 1.2); ctx.line_to(6.0, 1.8)
    ctx.set_line_width(lw(1.0)); _c(ctx, shade(skin, 0.6)); ctx.stroke()
    brows, eye_h = EXPR.get(expr, EXPR["neutral"])
    for (ox, oy), (ix, iy) in [brows]:
        _stroke(ctx, (ox, oy), (ix, iy), lw(2.2), BEARD)
    for ex in (2.6, 6.0):
        ey = -1.6
        if expr == "smile":
            ctx.move_to(ex - 1.0, ey + 0.4)
            ctx.arc(ex, ey + 0.4, 1.0, math.pi * 1.15, math.pi * 1.85)
            ctx.set_line_width(lw(1.0)); _c(ctx, BEARD); ctx.stroke()
        else:
            ctx.save(); ctx.translate(ex, ey); ctx.scale(1.3, eye_h * 1.1)
            ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
            _c(ctx, (0.96, 0.94, 0.88)); ctx.fill_preserve()
            ctx.set_line_width(lw(0.6)); _c(ctx, OUTLINE); ctx.stroke()
            ctx.arc(ex + 0.2, ey, 0.6, 0, TAU); _c(ctx, EYE); ctx.fill()
    _mouth(ctx, mouth, expr, ph)
    cone = mix(BRONZE, (0.5, 0.35, 0.1), 0.2)
    _poly(ctx, [(-12.5, -6.5), (12.5, -6.5), (0.0, -24.0)], cone, lw=lw(2.0))
    _poly(ctx, [(-12.5, -6.5), (0.0, -24.0), (-4.0, -6.5)], shade(cone, 1.15), outline=False)
    _poly(ctx, [(-12.5, -6.5), (12.5, -6.5), (11.0, -9.5), (-11.0, -9.5)], trim, lw=lw(1.0))
    _stroke(ctx, (-8.5, -6.5), (-9.0, 2.5), lw(1.1), (0.12, 0.09, 0.07))
    _stroke(ctx, (-9.0, 2.5), (3.5, 8.5), lw(1.1), (0.12, 0.09, 0.07))
    _circle(ctx, 0, -19, 1.3, trim, outline=False)
    ctx.restore()


def _torso_bust(ctx, kit):
    """Giáp lục lamellar: lá giáp bo tròn, đai da, vai và cổ áo vàng."""
    armor = hex2rgb(kit.get("mau_ao", "#1B5E20"))
    leather = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    pts = [(-50, -8), (50, -8), (62, 20), (70, 70), (-70, 70), (-62, 20)]
    _fill_path(ctx, pts, _grad(armor, -60, -20, 60, 70), lw=2.4)
    lam = shade(armor, 0.82)
    for row in range(5):
        y = 4 + row * 12
        ctx.set_line_width(0.9)
        for x in range(-56 + (row % 2) * 8, 60, 16):
            ctx.move_to(x - 7, y); ctx.curve_to(x - 8, y + 6, x + 8, y + 6, x + 7, y)
            ctx.line_to(x + 7, y + 4); ctx.curve_to(x + 8, y + 9, x - 8, y + 9, x - 7, y + 4)
            ctx.close_path()
        _c(ctx, lam); ctx.fill_preserve(); _c(ctx, OUTLINE); ctx.stroke()
    _shadow_side(ctx, pts, 0, KEY_LIGHT_SHADE + 0.04)
    _rim(ctx, pts, 0.3)
    _fill_path(ctx, [(-58, -6), (-30, -12), (-24, 6), (-64, 14)],
               _grad(armor, -60, -10, -24, 14), lw=2.2)
    _fill_path(ctx, [(58, -6), (30, -12), (24, 6), (64, 14)],
               _grad(shade(armor, 0.8), 24, -10, 64, 14), lw=2.2)
    _poly(ctx, [(-12, -8), (12, -8), (0, 14)], trim, lw=1.6)
    _poly(ctx, [(-70, 36), (70, 36), (70, 46), (-70, 46)], leather, lw=2.0)
    _circle(ctx, 0, 41, 5.5, trim, lw=1.6)


def _draw_bust(ctx, kit, ph, expr, mouth):
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    _torso_bust(ctx, kit)
    _poly(ctx, [(-8, -40), (8, -40), (9, -6), (-9, -6)], shade(skin, 0.92), lw=2.0)
    _face(ctx, 0, -60, 2.6, expr, mouth, ph, trim)


def _horse(ctx, anim, ph, mounted, trim, green):
    """Ngựa trắng; ph điều khiển nhịp chân (có khớp gối), đầu và đuôi."""
    run = anim in ("run", "attack")
    s = math.sin(TAU * ph)
    bob = (6 if run else 2) * abs(s) if mounted else 0
    amp = 34 if run else (18 if anim == "walk" else 0)
    dark = shade(HORSE, 0.72)
    shadow = (0.06, 0.04, 0.03)

    def legpair(xs, col, offs):
        for x, off in zip(xs, offs):
            a = amp * math.sin(TAU * (ph + off))
            top = (x, -70 - bob)
            k = _pt(top, a, 36)
            kn = _pt(k, a * 0.5 - (18 if a > 0 else 0), 4)  # khớp gối gập nhẹ
            f = _pt(kn, a - (30 if a > 0 else 5), 34)
            _seg(ctx, top, k, 9, col)
            _seg(ctx, k, kn, 7, col)
            _seg(ctx, kn, f, 6, col)
            _poly(ctx, [(f[0] - 4, f[1] - 2), (f[0] + 7, f[1] - 2), (f[0] + 6, f[1] + 3),
                        (f[0] - 4, f[1] + 3)], shadow, lw=0.8)

    legpair((-48, 40), dark, (0.5, 0.0))
    ctx.move_to(-70, -92 - bob); ctx.curve_to(-95, -80, -98, -50 + 6 * s, -92, -40 + 6 * s)
    ctx.set_line_width(7); _c(ctx, (0.2, 0.17, 0.14)); ctx.stroke()
    ctx.save(); ctx.translate(-5, -88 - bob); ctx.scale(1.0, 0.45); ctx.arc(0, 0, 68, 0, TAU); ctx.restore()
    ctx.set_source(_grad(HORSE, -60, -120, 60, -40)); ctx.fill_preserve()
    ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    nod = 4 * s if run else 0
    _poly(ctx, [(40, -100 - bob), (62, -142 - bob + nod), (80, -136 - bob + nod), (62, -86 - bob)], HORSE, lw=2)
    _poly(ctx, [(62, -146 - bob + nod), (96, -126 - bob + nod), (94, -114 - bob + nod), (66, -124 - bob + nod)], HORSE, lw=2)
    _seg(ctx, (60, -144 - bob + nod), (36, -102 - bob), 6, (0.3, 0.22, 0.14), outline=False)
    _circle(ctx, 74, -136 - bob + nod, 2, (0.05, 0.03, 0.02), outline=False)
    legpair((-38, 50), HORSE, (0.0, 0.5))
    if mounted:
        _poly(ctx, [(-30, -110 - bob), (24, -110 - bob), (18, -94 - bob), (-26, -94 - bob)], green, lw=1.8)
        _seg(ctx, (-28, -95 - bob), (22, -95 - bob), 3, trim, outline=False)


def _rider(ctx, kit, anim, ph, expr, mouth, bob):
    """Tướng cưỡi ngựa. Gốc tại hông; thân hướng lên (-y)."""
    armor = hex2rgb(kit.get("mau_ao", "#1B5E20"))
    leather = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    pants = shade(armor, 0.5)
    s = math.sin(TAU * ph)
    cyc = anim in ("walk", "run")
    k = min(1.0, ph / 0.6) if anim == "attack" else 0.0
    sh = (0, -30)
    head = (2, -46)
    if anim == "attack":
        hB = _arm(ctx, sh, 150 - 150 * k, 25 - 10 * k, shade(armor, 0.8), skin)
        _glaive(ctx, hB, 175 - 150 * k, trim)
    else:
        hB = _arm(ctx, sh, 150 + 8 * s, 25, shade(armor, 0.8), skin)
        _glaive(ctx, hB, 175 + 4 * s, trim)
    # chân cưỡi: nhịp đạp lên bàn đạp khi di chuyển
    lf = 6 * s if cyc else 0.0
    for col, sw in ((pants, -lf), (shade(pants, 0.8), lf)):
        _seg(ctx, (0, 0), (20, 0), 9, col)
        _seg(ctx, (20, 0), (26 + sw, 22), 8, col)
    body = [(-11, 0), (11, 0), (10, -28), (-10, -28)]
    _fill_path(ctx, body, _grad(armor, -12, -30, 12, 0), lw=1.8)
    for row in range(3):
        y = -22 + row * 7
        _seg(ctx, (-9, y), (9, y), 1.0, shade(armor, 0.5), outline=False)
    _shadow_side(ctx, body, 0, KEY_LIGHT_SHADE + 0.04)
    _rim(ctx, body, 0.3)
    _poly(ctx, [(-12, -2), (12, -2), (15, 14), (-15, 14)], leather, lw=1.6)
    _stroke(ctx, (-11, -2), (11, -2), 3, trim)
    _face(ctx, head[0], head[1], 1.35, expr, mouth, ph, trim)
    _arm(ctx, sh, 68 + (4 * s if cyc else 0), 22, armor, skin)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    kit = dict(kit or {})
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    green = hex2rgb(kit.get("mau_co", "#1B5E20"))
    ctx.save()
    if view == "bust":
        _draw_bust(ctx, kit, ph, expr, mouth)
        ctx.restore()
        return
    _ground(ctx)
    bob = 4 * abs(math.sin(TAU * ph)) if anim in ("walk", "run") else 0.0
    if anim == "dead":
        _horse(ctx, "idle", 0.0, False, trim, green)
        ctx.translate(-10, -8)
        ctx.rotate(-math.pi / 2)
        _rider(ctx, kit, "idle", 0.0, "fear", "X", 0)
    elif anim == "die":
        r = -95 * min(1.0, ph * 1.3)
        _horse(ctx, "idle", 0.0, True, trim, green)
        ctx.translate(-4, -100)
        ctx.rotate(math.radians(r))
        _rider(ctx, kit, "idle", ph, "fear", mouth, 0)
    else:
        _horse(ctx, anim, ph, True, trim, green)
        ctx.translate(-4, -100 - bob)
        if anim == "run":
            ctx.rotate(math.radians(4))
        _rider(ctx, kit, anim, ph, expr, mouth, bob)
    ctx.restore()
