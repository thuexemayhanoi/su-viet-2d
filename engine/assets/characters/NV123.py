# -*- coding: utf-8 -*-
"""NV123 – Hồ Nguyên Trừng (Nhà Hồ, 1406–1407): tướng, người chế súng thần cơ.
Nguồn sáng chính: trên-phải (phía trước mặt), bóng đổ ra sau lưng."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV123", "ten": "Hồ Nguyên Trừng", "height": 1.0}
TAU = math.tau
PERSONAL = hex2rgb("#5B2C6F")
INK = (0.30, 0.18, 0.10)
BRONZE = (0.72, 0.52, 0.22)
HAIR = (0.07, 0.05, 0.05)
PAPER = (0.93, 0.87, 0.70)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _lit(c, k=0.18):
    return mix(c, (1.0, 0.95, 0.85), k)


def _gfill(ctx, pts, col, x0, x1, lw=2.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    g = cairo.LinearGradient(x0, 0, x1, 0)
    g.add_color_stop_rgb(0, *shade(col, 0.62)); g.add_color_stop_rgb(0.55, *col); g.add_color_stop_rgb(1, *_lit(col))
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _ellipse(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()


def _ground_shadow(ctx, w=34, dx=-14):
    for k, a in ((1.0, 0.14), (0.65, 0.18)):
        _ellipse(ctx, dx, 0, w * k, w * k * 0.16); _c(ctx, (0, 0, 0), a); ctx.fill()


EXPR = {  # (lông mày trong, ngoài, độ mở mắt, khóe miệng, nhìn)
    "neutral": (0.6, 0.0, 0.85, 0.0, 0.2), "angry": (1.8, -0.8, 0.85, 0.6, 0.4),
    "determined": (1.1, -0.3, 0.8, 0.1, 0.5), "sad": (-1.6, 0.9, 0.65, 0.8, -0.3),
    "shout": (1.6, -0.8, 1.15, 0.3, 0.5), "smile": (-0.4, 0.3, 0.6, -0.9, 0.3),
    "fear": (-1.7, -0.8, 1.3, 0.6, 0.0),
}
MDIM = {"A": (2.6, 3.6), "E": (3.1, 1.7), "I": (3.2, 0.9), "O": (1.8, 2.9), "U": (1.2, 1.7), "F": (2.6, 1.0)}


def _mouth(ctx, mx, my, shape, corner, big):
    lip = (0.55, 0.28, 0.24)
    if shape == "X":
        ctx.move_to(mx - 2.8, my + corner)
        ctx.curve_to(mx - 1.0, my + 0.2, mx + 0.8, my + 0.2, mx + 1.9, my + corner * 0.6)
        ctx.set_line_width(1.0); _c(ctx, OUTLINE); ctx.stroke()
        return
    dw, dh = MDIM.get(shape, (2.0, 1.3))
    w, h = dw * big, dh * big
    cy = my + 0.2 + h * 0.4
    ctx.move_to(mx - w, my + corner * 0.7)
    ctx.curve_to(mx - w * 0.5, my - 0.4, mx + w * 0.5, my - 0.4, mx + w * 0.8, my + corner * 0.5)
    ctx.curve_to(mx + w * 0.7, cy + h * 0.9, mx - w * 0.6, cy + h * 0.9, mx - w, my + corner * 0.7)
    ctx.close_path()
    _c(ctx, (0.30, 0.07, 0.07)); ctx.fill_preserve(); ctx.set_line_width(0.9); _c(ctx, OUTLINE); ctx.stroke()
    if shape in ("A", "E", "I", "F"):
        t = min(0.8, h * 0.4)
        _poly(ctx, [(mx - w * 0.7, my + 0.05), (mx + w * 0.6, my + 0.05), (mx + w * 0.55, my + 0.15 + t),
                    (mx - w * 0.65, my + 0.15 + t)], (0.97, 0.95, 0.88), outline=False)
    if shape == "A":
        _ellipse(ctx, mx, cy + h * 0.55, w * 0.55, h * 0.3); _c(ctx, (0.80, 0.34, 0.34)); ctx.fill()
    if shape == "F":
        ctx.move_to(mx - w * 0.8, my + 1.1); ctx.curve_to(mx - 0.3, my + 1.9, mx + 0.6, my + 1.9, mx + w * 0.7, my + 1.0)
        ctx.set_line_width(1.2); _c(ctx, lip); ctx.stroke()
    if shape in ("O", "U"):
        _ellipse(ctx, mx - 0.1, cy, w * 1.1, h * 0.95 + 0.45); ctx.set_line_width(1.0); _c(ctx, lip); ctx.stroke()


def _face(ctx, hx, hy, s, skin, expr="neutral", mouth="X", blink=False, detail=True):
    bi, bo, eo, corner, look = EXPR.get(expr, EXPR["neutral"])
    if expr == "shout" and mouth == "X":
        mouth = "A"
    jd = 1.8 if mouth in ("A", "O") or expr == "shout" else (0.9 if mouth in ("E", "U") else 0.0)
    ctx.save(); ctx.translate(hx, hy); ctx.scale(s, s)
    _circle(ctx, -6.5, -6.5, 4.2, HAIR, lw=1.2)                       # búi tóc
    # đầu: mảng phẳng + mảng tối phía gáy (đổ khối)
    ctx.save(); ctx.scale(0.96, 1.1); ctx.arc(0, 0, 10, 0, TAU); ctx.restore()
    _c(ctx, skin); ctx.fill_preserve(); ctx.save(); ctx.clip()
    _ellipse(ctx, -6.5, 2.5, 7.5, 12); _c(ctx, shade(skin, 0.72)); ctx.fill()
    _ellipse(ctx, 5.5, -5, 3.5, 2.5); _c(ctx, _lit(skin, 0.25)); ctx.fill()
    ctx.restore()
    ctx.save(); ctx.scale(0.96, 1.1); ctx.arc(0, 0, 10, 0, TAU); ctx.restore()
    ctx.set_line_width(1.6 / max(s, 1) ** 0.5); _c(ctx, OUTLINE); ctx.stroke()
    _poly(ctx, [(3, 7.5), (8.6, 6.4), (8.2, 9.8 + jd * 0.6), (4, 11.2 + jd * 0.6)], skin, lw=0.9)    # cằm vuông
    _seg(ctx, (3.8, 10.8 + jd * 0.6), (7.8, 9.6 + jd * 0.6), 0.9, shade(skin, 0.6), outline=False)
    # tóc mai + tai
    _poly(ctx, [(-3.8, -4.2), (-1.0, -4.6), (-0.4, -0.6), (-2.0, 0.2)], HAIR, outline=False)
    _ellipse(ctx, -2.8, 1.4, 1.7, 2.4); _c(ctx, shade(skin, 0.85)); ctx.fill_preserve()
    ctx.set_line_width(0.6); _c(ctx, OUTLINE); ctx.stroke()
    # khăn vấn đen, viền tím đậm
    ctx.move_to(-9.8, -1.5); ctx.curve_to(-11, -12, 7, -15.5, 9.4, -4.5)
    ctx.line_to(8.4, -3.8); ctx.curve_to(4, -6.6, -3, -5.8, -9.8, -1.5); ctx.close_path()
    _c(ctx, (0.10, 0.08, 0.10)); ctx.fill_preserve(); ctx.set_line_width(1.2); _c(ctx, OUTLINE); ctx.stroke()
    ctx.move_to(-8.5, -4.5); ctx.curve_to(-3, -8.5, 4, -9, 8.6, -5.5)
    ctx.set_line_width(1.4); _c(ctx, mix(PERSONAL, (1, 1, 1), 0.25)); ctx.stroke()
    _circle(ctx, 6.5, -8.6, 1.1, (1.0, 0.84, 0.31), outline=False)
    _ellipse(ctx, 4.6, -2.0, 2.6, 1.0); _c(ctx, shade(skin, 0.75), 0.4); ctx.fill()
    ex, ey = 4.6, -0.4
    if blink:
        ctx.move_to(ex - 2.2, ey + 0.2); ctx.curve_to(ex - 0.6, ey + 1.0, ex + 0.8, ey + 1.0, ex + 2.1, ey + 0.1)
        ctx.set_line_width(1.0); _c(ctx, OUTLINE); ctx.stroke()
    else:
        h = 1.7 * eo
        ctx.move_to(ex - 2.3, ey); ctx.curve_to(ex - 1.0, ey - h * 1.1, ex + 1.0, ey - h * 1.1, ex + 2.3, ey - 0.1)
        ctx.curve_to(ex + 1.0, ey + h * 0.8, ex - 1.0, ey + h * 0.8, ex - 2.3, ey); ctx.close_path()
        _c(ctx, (0.97, 0.95, 0.90)); ctx.fill_preserve(); ctx.save(); ctx.clip()
        py = ey + (0.3 if expr in ("neutral", "sad") else 0.0)
        pr = 0.85 if expr == "fear" else 1.15
        _circle(ctx, ex + 0.6 + look * 0.7, py, pr, (0.12, 0.07, 0.04), outline=False)
        _circle(ctx, ex + 1.0 + look * 0.7, py - 0.45, 0.35, (1, 1, 1), outline=False)
        ctx.restore()
        ctx.move_to(ex - 2.4, ey + 0.05); ctx.curve_to(ex - 1.0, ey - h * 1.15, ex + 1.0, ey - h * 1.15, ex + 2.4, ey - 0.1)
        ctx.set_line_width(1.2); _c(ctx, OUTLINE); ctx.stroke()
    _ellipse(ctx, 8.8, -0.4, 0.5, 1.0 * eo); _c(ctx, (0.12, 0.07, 0.04)); ctx.fill()
    ctx.move_to(ex - 2.6, ey - 3.0 - bo); ctx.curve_to(ex - 0.8, ey - 4.0 - bo, ex + 1.0, ey - 3.8, ex + 2.6, ey - 2.8 + bi * 0.9)
    ctx.set_line_width(1.8); _c(ctx, HAIR); ctx.stroke()
    _seg(ctx, (8.1, -3.0 + bi * 0.5), (9.4, -3.1), 1.1, HAIR, outline=False)
    if expr in ("angry", "determined", "shout"):
        _seg(ctx, (7.4, -2.9), (7.7, -1.5), 0.5, shade(skin, 0.55), outline=False)
    if detail:
        _seg(ctx, (ex - 2.9, ey + 0.6), (ex - 3.4, ey + 1.7), 0.4, shade(skin, 0.65), outline=False)
        _seg(ctx, (6.0, 3.4), (5.2, 5.6), 0.45, shade(skin, 0.65), outline=False)
    _poly(ctx, [(8.3, -1.6), (11.0, 2.6), (9.6, 3.3), (8.4, 3.0)], _lit(skin, 0.12), lw=0.8)
    _seg(ctx, (9.6, 3.0), (8.9, 3.1), 0.5, shade(skin, 0.55), outline=False)
    big = (1.3 if expr == "shout" else 1.1) * (1.15 if detail else 1.0)
    _mouth(ctx, 7.0, 5.4, mouth, corner, big)
    ctx.move_to(9.0, 4.1); ctx.curve_to(7.5, 3.6, 5.6, 4.0, 4.3, 6.2)
    ctx.set_line_width(1.0); _c(ctx, HAIR); ctx.stroke()
    _poly(ctx, [(5.8, 9.2 + jd), (8.4, 8.8 + jd), (7.2, 13.8 + jd), (6.0, 12.6 + jd)], HAIR, outline=False)
    if expr == "fear":
        ctx.move_to(1.8, -3.6); ctx.curve_to(2.6, -2.2, 2.8, -1.4, 1.8, -1.2); ctx.curve_to(0.8, -1.4, 1.0, -2.2, 1.8, -3.6)
        _c(ctx, (0.75, 0.88, 1.0)); ctx.fill()
    ctx.restore()


def _gun(ctx, hand, ang, flash=0.0, ph=0.0, s=1.0):
    a = math.radians(ang)
    f = (math.sin(a), math.cos(a)); n = (-f[1], f[0])
    back = (hand[0] - f[0] * 26 * s, hand[1] - f[1] * 26 * s)
    br = (hand[0] + f[0] * 4 * s, hand[1] + f[1] * 4 * s)
    tip = (hand[0] + f[0] * 36 * s, hand[1] + f[1] * 36 * s)
    _seg(ctx, back, br, 3.2 * s, (0.42, 0.27, 0.14))
    w0, w1 = 3.6 * s, 2.6 * s
    _poly(ctx, [(br[0] + n[0] * w0, br[1] + n[1] * w0), (tip[0] + n[0] * w1, tip[1] + n[1] * w1),
                (tip[0] - n[0] * w1, tip[1] - n[1] * w1), (br[0] - n[0] * w0, br[1] - n[1] * w0)], BRONZE, lw=1.4)
    _seg(ctx, (br[0] - n[0] * w0 * 0.4, br[1] - n[1] * w0 * 0.4), (tip[0] - n[0] * w1 * 0.4, tip[1] - n[1] * w1 * 0.4),
         1.0 * s, (0.95, 0.80, 0.45), outline=False)
    for t in (0.05, 0.4, 0.95):
        c = (br[0] + (tip[0] - br[0]) * t, br[1] + (tip[1] - br[1]) * t)
        ww = w0 + (w1 - w0) * t + 0.9 * s
        ctx.move_to(c[0] + n[0] * ww, c[1] + n[1] * ww); ctx.line_to(c[0] - n[0] * ww, c[1] - n[1] * ww)
    ctx.set_line_width(1.6 * s); _c(ctx, shade(BRONZE, 0.7)); ctx.stroke()
    if flash > 0:
        for i, (r, col) in enumerate(((9, (1, 0.6, 0.15)), (6, (1, 0.85, 0.35)), (3.5, (1, 1, 0.85)))):
            _circle(ctx, tip[0] + f[0] * (7 - i) * s, tip[1] + f[1] * (7 - i) * s, r * s, col, outline=False)
        _circle(ctx, tip[0] + f[0] * 22 * s, tip[1] + f[1] * 22 * s - 4 * s, 7 * s, (0.6, 0.58, 0.55), outline=False)


def _scroll(ctx, x, y, w, h, s=1.0, open_=True):
    rod = (0.45, 0.25, 0.12)
    if open_:
        _gfill(ctx, [(x, y), (x + w, y - h * 0.08), (x + w, y + h * 0.92), (x, y + h)], PAPER, x, x + w, lw=1.3 * s)
        cx, cy, L = x + w * 0.2, y + h * 0.45, w * 0.6
        ctx.move_to(cx, cy - h * 0.10); ctx.line_to(cx + L, cy - h * 0.06)
        ctx.line_to(cx + L, cy + h * 0.06); ctx.line_to(cx, cy + h * 0.10); ctx.close_path()
        for t in (0.15, 0.5, 0.85):
            ctx.move_to(cx + L * t, cy - h * 0.13); ctx.line_to(cx + L * t, cy + h * 0.13)
        ctx.move_to(cx + L * 0.3, cy + h * 0.3); ctx.line_to(cx + L * 0.7, cy + h * 0.3)
        ctx.set_line_width(0.9 * s); _c(ctx, INK); ctx.stroke()
        _seg(ctx, (x - 1.5 * s, y - 2 * s), (x - 1.5 * s, y + h + 2 * s), 3.2 * s, rod)
        _seg(ctx, (x + w + 1.5 * s, y - h * 0.08 - 2 * s), (x + w + 1.5 * s, y + h * 0.92 + 2 * s), 3.2 * s, rod)
    else:  # cuộn giấy dựng đứng, hai đầu trục gỗ
        _seg(ctx, (x, y - 7 * s), (x + 1 * s, y + 7 * s), 5 * s, PAPER)
        _circle(ctx, x, y - 8 * s, 1.6 * s, rod, lw=0.6)
        _circle(ctx, x + 1 * s, y + 8 * s, 1.6 * s, rod, lw=0.6)


def _full(ctx, kit, anim, ph, expr, mouth):
    p = pose(anim, ph, "aim")
    if anim == "idle":
        p["armF"] = (35, 95 + 3 * math.sin(TAU * ph)); p["armB"] = (20, 25); p["lean"] = 2
    robe = PERSONAL
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    capec = hex2rgb(kit.get("mau_co", "#4A148C"))
    pants = (0.20, 0.14, 0.12)
    dying = anim in ("die", "dead")
    fall = min(1.0, ph * 1.3) if anim == "die" else (1.0 if anim == "dead" else 0.0)
    _ground_shadow(ctx, 32 + 22 * fall, -12 - 40 * fall)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10 - 8 * fall, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 13)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, col):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col); _seg(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 4, f[1] - 6), (f[0] + 3, f[1] - 6), (f[0] + 10, f[1] - 1), (f[0] + 10, f[1] + 3), (f[0] - 4, f[1] + 3)],
              (0.10, 0.07, 0.06), lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 14)
        _seg(ctx, sh, e, 7.5, col); _seg(ctx, e, h, 6.5, col)
        _seg(ctx, _pt(e, a[0] + a[1], 10), h, 7, trim, outline=False)
        _circle(ctx, h[0], h[1], 3.3, skin, lw=1)
        return h, a[0] + a[1]

    moving = anim in ("walk", "run")
    flut = (6 + 6 * math.sin(TAU * ph * 2)) * (1.8 if anim == "run" else 1.0) if moving else 2 * math.sin(TAU * ph)
    _poly(ctx, [(sh[0] - 6, sh[1] - 2), (sh[0] + 2, sh[1]), (hip[0] - 10 - flut * 0.4, hip[1] + 40 - flut * 0.5),
                (hip[0] - 30 - flut, hip[1] + 34 - flut * 0.9)], shade(capec, 0.7))
    hB, aB = arm(p["armB"], shade(robe, 0.7))
    if anim == "attack":
        _gun(ctx, hB, 92, p["flash"], ph)
    else:
        _gun(ctx, hB, aB - 140 if anim == "idle" else aB - 120, 0, ph, 0.85)
    leg(p["legB"], shade(pants, 0.8))
    hem = 30
    _gfill(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 17 + p["legF"][0] * 0.2, hip[1] + hem),
                 (hip[0] - 17 + p["legB"][0] * 0.2, hip[1] + hem)], shade(robe, 0.95), hip[0] - 17, hip[0] + 17, lw=1.5)
    _seg(ctx, (hip[0] - 16 + p["legB"][0] * 0.2, hip[1] + hem - 2), (hip[0] + 16 + p["legF"][0] * 0.2, hip[1] + hem - 2), 2.5, trim, outline=False)
    leg(p["legF"], pants)
    torso = [(hip[0] - 12 * n[0], hip[1] - 12 * n[1]), (hip[0] + 12 * n[0], hip[1] + 12 * n[1]),
             (sh[0] + 10 * n[0], sh[1] + 10 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])]
    _gfill(ctx, torso, robe, sh[0] - 12, sh[0] + 12)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0], mid[1] - 10 * n[1] + 3), (mid[0] + 11 * n[0], mid[1] + 11 * n[1] + 3),
            (sh[0] + 9 * n[0], sh[1] + 4), (sh[0] - 9 * n[0], sh[1] + 4)]
    _gfill(ctx, vest, armor, sh[0] - 10, sh[0] + 10, lw=1.3)
    for i in range(1, 4):
        a1 = mix(vest[0], vest[3], i / 4); a2 = mix(vest[1], vest[2], i / 4)
        ctx.move_to(*a1); ctx.line_to(*a2)
    ctx.set_line_width(0.9); _c(ctx, shade(armor, 0.6)); ctx.stroke()
    _seg(ctx, (sh[0] - 4, sh[1] + 1), (sh[0] + 6, sh[1] + 9), 2.2, trim)
    _seg(ctx, (hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), 3.5, trim)
    _circle(ctx, hip[0] + 6, hip[1] - 2, 2.2, (0.85, 0.65, 0.2), lw=0.8)
    _seg(ctx, sh, _pt(sh, 180 + lean, 6), 6, shade(skin, 0.65))
    blink = anim == "idle" and 0.90 < ph < 0.95
    e = "fear" if anim == "die" else ("sad" if anim == "dead" else expr)
    tilt = {"sad": 6, "shout": -6, "fear": -5, "angry": -3}.get(e, 0)
    ctx.save(); ctx.translate(*head); ctx.rotate(math.radians(tilt))
    _face(ctx, 0, 0, 0.95, skin, e, mouth if not dying else "X", blink or anim == "dead", detail=False)
    ctx.restore()
    hF, aF = arm(p["armF"], robe)
    if anim == "idle":
        _scroll(ctx, hF[0] - 2, hF[1] - 9, 18, 13, 0.8)
        _circle(ctx, hF[0], hF[1], 3.3, skin, lw=1)
    elif anim != "attack" and not dying:
        _scroll(ctx, hF[0] + 1, hF[1] - 1, 0, 0, 0.8, open_=False)
        _circle(ctx, hF[0], hF[1], 3.3, skin, lw=1)
    ctx.restore()


def _bust(ctx, kit, ph, expr, mouth):
    robe = PERSONAL
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    capec = hex2rgb(kit.get("mau_co", "#4A148C"))
    br = 1.2 * math.sin(TAU * ph)
    tilt = {"sad": 6, "neutral": 2, "fear": -5, "shout": -7, "angry": -4}.get(expr, 0)
    ctx.save(); ctx.translate(0, -br * 0.5)
    _poly(ctx, [(-62, -18), (50, -22), (70, 90), (-80, 90)], shade(capec, 0.7), lw=2.5)
    _gfill(ctx, [(-52, -22), (48, -24), (60, 90), (-62, 90)], robe, -60, 60, lw=2.5)
    _gfill(ctx, [(-40, -6), (40, -8), (46, 90), (-46, 90)], armor, -46, 46, lw=2)
    for r in range(6):
        y = 2 + r * 15
        for j in range(7):
            x = -40 + j * 13 + (6 if r % 2 else 0)
            ctx.new_sub_path(); ctx.arc(x, y, 6.5, 0.1, math.pi - 0.1)
    ctx.set_line_width(1.1); _c(ctx, shade(armor, 0.6)); ctx.stroke()
    _seg(ctx, (-40, -6), (40, -8), 4, trim)
    for x, k in ((-48, 0.7), (42, 1.0)):
        _gfill(ctx, [(x - 14, -26), (x + 14, -28), (x + 18, 2), (x - 18, 4)], shade(armor, k), x - 18, x + 18, lw=2)
        _seg(ctx, (x - 18, 3), (x + 18, 1), 3, trim)
    _gfill(ctx, [(-10, -45), (14, -45), (16, -16), (-12, -16)], shade(skin, 0.85), -12, 16, lw=2)
    _poly(ctx, [(-10, -45), (14, -45), (14, -36), (-10, -32)], shade(skin, 0.6), outline=False)   # bóng cằm đổ xuống cổ
    _poly(ctx, [(-16, -24), (-6, -24), (22, 8), (12, 10)], robe, lw=1.8)
    _poly(ctx, [(20, -26), (10, -24), (-4, 4), (4, 6)], shade(robe, 0.8), lw=1.8)
    _seg(ctx, (-14, -23), (16, 8), 2.5, trim, outline=False)
    _ellipse(ctx, 0, -30, 14, 4); _c(ctx, (0, 0, 0), 0.22); ctx.fill()
    ctx.save(); ctx.translate(4, -66); ctx.rotate(math.radians(tilt))
    blink = 0.93 < ph < 0.97
    _face(ctx, 0, 0, 3.0, skin, expr, mouth, blink and expr not in ("shout", "fear"))
    ctx.restore()
    if expr not in ("shout", "angry"):
        _seg(ctx, (44, -14), (58, 16), 15, robe)
        _seg(ctx, (58, 16), (46, 40 + br), 14, robe)
        _scroll(ctx, 8, 28 + br, 44, 32, 1.5)
        _seg(ctx, (50, 34 + br), (46, 40 + br), 14, trim, outline=False)
        _circle(ctx, 42, 44 + br, 7, skin, lw=1.6)
        _seg(ctx, (37, 42 + br), (46, 41 + br), 1.2, shade(skin, 0.6), outline=False)
    else:  # tay chỉ thẳng về phía trước, nắm tay rõ
        sk = 2 * math.sin(TAU * ph * 3) if expr == "shout" else 0
        _seg(ctx, (44, -14), (62, 10 + sk), 16, robe)
        _seg(ctx, (62, 10 + sk), (84, -2 + sk), 13, robe)
        _seg(ctx, (78, 1 + sk), (84, -2 + sk), 13, trim, outline=False)
        _circle(ctx, 90, -5 + sk, 7.5, skin, lw=1.6)
        _seg(ctx, (92, -10 + sk), (93, 0 + sk), 1.2, shade(skin, 0.55), outline=False)
    ctx.move_to(48, -24); ctx.line_to(60, 90)
    ctx.set_line_width(2.5); _c(ctx, (1.0, 0.92, 0.75), 0.35); ctx.stroke()
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải. view="bust": nửa người, gốc giữa ngực."""
    ph = ph % 1.0
    if mouth not in ("X", "A", "E", "I", "O", "U", "F"):
        mouth = "X"
    ctx.save(); ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        if anim not in ("idle", "walk", "run", "attack", "die", "dead"):
            anim = "idle"
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
