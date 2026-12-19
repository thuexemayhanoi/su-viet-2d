# -*- coding: utf-8 -*-
"""NV125 - Trương Phụ (chủ tướng quân Minh, 1406–1407). Giáp đỏ son, mũ trụ chóp, kiếm thẳng.
Ánh sáng chính từ phía trước-trên (bên phải), mặt tối ở phía lưng (bên trái)."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV125", "ten": "Trương Phụ", "height": 1.04}

TAU = math.tau
LACQ = hex2rgb("#7B241C")
GOLD = (0.82, 0.63, 0.22)
HAIR = (0.08, 0.06, 0.05)
DARK = (0.05, 0.03, 0.02)
IRON = (0.80, 0.82, 0.86)
LIGHT = (1.0, 0.93, 0.80)
SHADOW = (0.12, 0.03, 0.05)

# expr -> (nghiêng mày, hạ mày, mở mắt, cong miệng, mở thêm)
EXPR = {
    "neutral":    (0.2, 0.0, 0.85, -0.2, 0.0),
    "angry":      (1.3, 1.0, 0.55, -1.0, 0.35),
    "determined": (0.7, 0.5, 0.68, -0.5, 0.0),
    "sad":        (-1.3, -0.3, 0.5, -1.2, 0.0),
    "shout":      (1.2, 0.7, 1.0, -0.4, 1.3),
    "smile":      (0.5, 0.2, 0.5, 1.3, 0.0),
    "fear":       (-1.4, -1.6, 1.4, -0.6, 0.6),
}
# mouth -> (rộng, mở, kiểu: 0 thường, 1 tròn, 2 răng-môi)
MOUTH = {"X": (4.2, 0.0, 0), "A": (4.4, 4.6, 0), "E": (5.6, 2.2, 0), "I": (6.0, 1.1, 0),
         "O": (3.4, 3.8, 1), "U": (2.2, 2.2, 1), "F": (4.4, 0.9, 2)}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, lw=2.0, a=1.0, outline=True):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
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


def _shade_poly(ctx, pts, a=0.38):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path(); _c(ctx, SHADOW, a); ctx.fill()


# ---------------------------------------------------------------- khuôn mặt + mũ trụ
def _face(ctx, x, y, s, kit, expr="neutral", mouth="X", ph=0.0, blink=False):
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    metal = hex2rgb(kit.get("mau_giap", "#757575"))
    bt, bl, eo, mc, extra = EXPR.get(expr, EXPR["neutral"])
    mw, mo, rnd = MOUTH.get(mouth, MOUTH["X"])
    mo += extra * 2.6
    mw *= 1 + 0.2 * extra
    if expr == "smile":
        mw *= 1.3
    lw = max(0.8, 2.0 / s)
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    jaw = mo * 0.4
    _ell(ctx, -3.2, 1.0, 1.9, 2.6, shade(skin, 0.85), lw * 0.8)
    ctx.move_to(-8.8, -1)
    ctx.curve_to(-9.0, 7, -4, 11 + jaw, 3, 11.5 + jaw)
    ctx.curve_to(7, 11.5 + jaw, 9.2, 8, 9.0, 2)
    ctx.curve_to(9.4, -6, 5, -10.5, 0, -10.5)
    ctx.curve_to(-6, -10.5, -8.8, -6, -8.8, -1)
    ctx.close_path()
    path = ctx.copy_path()
    _c(ctx, skin); ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    ctx.save(); ctx.append_path(path); ctx.clip()
    _ell(ctx, -7.5, 3, 6.0, 13, shade(skin, 0.72), outline=False, a=0.85)
    _ell(ctx, 2, -4.2, 12, 1.6, shade(skin, 0.7), outline=False, a=0.6)
    _ell(ctx, 4.5, 11 + jaw, 6, 1.6, shade(skin, 0.75), outline=False, a=0.6)
    if expr == "fear":
        _ell(ctx, 3, 2, 8, 8, (0.75, 0.80, 0.85), outline=False, a=0.18)
    ctx.restore()
    ctx.arc(0, 0.5, 9.0, -0.9, 0.5); ctx.set_line_width(lw * 0.7); _c(ctx, LIGHT, 0.55); ctx.stroke()
    _line(ctx, [(0.3, 1.0), (1.6, 3.2), (3.0, 5.2)], lw * 0.55, (0.55, 0.28, 0.22))
    if expr == "smile":   # gò má nhô khi nhếch cười
        _line(ctx, [(6.0, 4.4), (8.2, 5.6)], lw * 0.45, shade(skin, 0.6))
    k = 0.08 if blink else eo
    for ex, sc in ((4.7, 1.0), (0.2, 0.78)):
        ey = -1.0
        ry = 1.35 * k
        _ell(ctx, ex, ey, 1.6 * sc, max(0.15, ry), (0.97, 0.94, 0.88), lw * 0.4)
        if k > 0.2:
            pr = (0.7 if expr == "fear" else 0.95)
            _circle(ctx, ex + 0.55 * sc, ey + 0.05, min(pr, ry + 0.1) * sc, DARK, outline=False)
            _circle(ctx, ex + 0.85 * sc, ey - 0.35, 0.28 * sc, (1, 1, 1), outline=False)
        lid = 0.5 * bt * (1 if ex > 2 else -1)
        _line(ctx, [(ex - 1.8 * sc, ey - ry * 0.7 - lid * 0.3), (ex + 1.8 * sc, ey - ry * 0.7 + lid * 0.3)],
              lw * 0.75, HAIR)
    if bt > 0.6:
        _line(ctx, [(2.4, -3.6), (2.9, -2.0)], lw * 0.45, shade(skin, 0.5))
    if bt < -0.6:
        _line(ctx, [(1.0, -6.2), (4.5, -6.4)], lw * 0.35, shade(skin, 0.6))
    by = -3.9 + 0.55 * bl
    for (xi, xo) in ((3.0, 7.0), (1.6, -2.4)):
        yi = by + 1.1 * bt
        yo = by - 0.5 * bt + (0.4 if xo < 0 else 0)
        _line(ctx, [(xi, yi), ((xi + xo) / 2, min(yi, yo) - 0.5), (xo, yo)], lw * 1.35, HAIR)
    _poly(ctx, [(6.4, -2.0), (10.4, 3.4), (9.6, 4.4), (7.4, 4.4)], skin, lw=lw * 0.6)
    _line(ctx, [(7.6, 4.3), (9.4, 4.3)], lw * 0.5, shade(skin, 0.55))
    cx, cy = 5.7, 7.1 + jaw * 0.4
    cy_c = cy - mc * 1.1
    L, R = (cx - mw / 2, cy_c), (cx + mw / 2, cy_c - (0.9 if expr == "smile" else 0))
    if mo < 0.3:
        ctx.move_to(*L); ctx.curve_to(cx - 1, cy + mc * 0.6, cx + 1, cy + mc * 0.6, *R)
        ctx.set_line_width(lw * 0.85); _c(ctx, (0.30, 0.12, 0.10)); ctx.stroke()
    elif rnd == 1:
        _ell(ctx, cx, cy + mo * 0.2, mw / 2, mo / 2, (0.28, 0.07, 0.07), lw * 0.6)
        _ell(ctx, cx, cy + mo * 0.45, mw / 3.2, mo / 5, (0.70, 0.30, 0.30), outline=False)
        ctx.arc(cx, cy + mo * 0.2, mw / 2 + 0.5, 0, TAU); ctx.set_line_width(lw * 0.5)
        _c(ctx, (0.62, 0.36, 0.30)); ctx.stroke()
    else:
        ctx.move_to(*L)
        ctx.curve_to(cx - 1, cy - mo * 0.25, cx + 1, cy - mo * 0.25, *R)
        ctx.curve_to(cx + 1, cy + mo * 1.05, cx - 1, cy + mo * 1.05, *L)
        ctx.close_path()
        mp = ctx.copy_path()
        _c(ctx, (0.28, 0.07, 0.07)); ctx.fill_preserve(); ctx.set_line_width(lw * 0.6); _c(ctx, OUTLINE); ctx.stroke()
        ctx.save(); ctx.append_path(mp); ctx.clip()
        _ell(ctx, cx, cy - mo * 0.2, mw * 0.5, 0.8 + (0.5 if rnd == 2 else 0), (0.96, 0.94, 0.86), outline=False)
        if mo > 1.5:
            _ell(ctx, cx, cy + mo * 0.85, mw * 0.32, mo * 0.22, (0.72, 0.32, 0.30), outline=False)
        ctx.restore()
        if rnd == 2:
            _line(ctx, [(cx - mw / 2.2, cy + 0.6), (cx + mw / 2.2, cy + 0.6)], lw * 1.0, (0.55, 0.25, 0.22))
    _line(ctx, [(7.2, 5.0), (5.0, 5.4), (3.6, 7.0), (3.0, 9.6 + jaw * 0.5)], lw * 0.9, HAIR)
    _line(ctx, [(7.8, 5.0), (8.9, 6.2), (9.2, 8.6)], lw * 0.8, HAIR)
    by2 = 11.0 + jaw
    _poly(ctx, [(4.0, by2 - 0.8), (7.2, by2 - 0.8), (5.0, by2 + 5.5 + 0.4 * math.sin(ph * TAU))], HAIR, lw=lw * 0.4)
    # mũ trụ
    sway = math.sin(ph * TAU) * 1.2
    ctx.move_to(-14.5, -10); ctx.curve_to(-16, -4 + sway, -17, 2, -16 + sway, 8)
    ctx.curve_to(-13, 4, -11, -2, -10, -8)
    ctx.close_path(); _c(ctx, (0.78, 0.10, 0.08)); ctx.fill_preserve(); ctx.set_line_width(lw * 0.6); _c(ctx, OUTLINE); ctx.stroke()
    _poly(ctx, [(-9.6, -3), (-13.2, 9), (-4.5, 9.5), (-4.0, -3)], LACQ, lw=lw)
    for yy in (1.5, 5.5):
        _line(ctx, [(-11.5, yy), (-4.5, yy + 0.3)], lw * 0.5, GOLD)
    ctx.arc(0, -3.2, 10.6, math.pi, TAU); ctx.close_path()
    _c(ctx, metal); ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    ctx.save(); ctx.arc(0, -3.2, 10.6, math.pi, TAU); ctx.close_path(); ctx.clip()
    _ell(ctx, -8, -5, 6, 9, shade(metal, 0.65), outline=False)
    _ell(ctx, 5, -10, 2.5, 4, mix(metal, (1, 1, 1), 0.5), outline=False, a=0.8)
    ctx.restore()
    for xx in (-5, 0, 5):
        _line(ctx, [(xx * 0.6, -13.6), (xx, -3.5)], lw * 0.4, shade(metal, 0.55))
    _poly(ctx, [(-11.2, -2.6), (11.2, -2.6), (13.6, -1.0), (11.2, -4.6), (-11.2, -4.6)], LACQ, lw=lw * 0.8)
    _line(ctx, [(-10.5, -3.6), (11, -3.6)], lw * 0.4, GOLD)
    _poly(ctx, [(-1.3, -13.5), (1.3, -13.5), (0.5, -21), (-0.5, -21)], GOLD, lw=lw * 0.6)
    _circle(ctx, 0, -14.2, 1.6, GOLD, lw=lw * 0.5)
    ctx.move_to(0, -19); ctx.curve_to(-3, -19, -5.5, -17 + sway, -6 + sway, -13)
    ctx.curve_to(-3, -15, -1, -16, 0, -17.5); ctx.close_path()
    _c(ctx, (0.85, 0.12, 0.10)); ctx.fill_preserve(); ctx.set_line_width(lw * 0.5); _c(ctx, OUTLINE); ctx.stroke()
    ctx.restore()


# ---------------------------------------------------------------- kiếm thẳng
def _sword(ctx, hand, ang, alpha_trail=0.0):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    b0 = (hand[0] + d[0] * 5, hand[1] + d[1] * 5)
    tip = (hand[0] + d[0] * 46, hand[1] + d[1] * 46)
    if alpha_trail > 0:
        ctx.arc(hand[0], hand[1], 44, -2.6, 0.4); ctx.set_line_width(8); _c(ctx, (1, 1, 1), 0.22 * alpha_trail); ctx.stroke()
    _poly(ctx, [(b0[0] + n[0] * 1.8, b0[1] + n[1] * 1.8), (tip[0] - d[0] * 4 + n[0] * 1.4, tip[1] - d[1] * 4 + n[1] * 1.4),
                tip, (tip[0] - d[0] * 4 - n[0] * 1.4, tip[1] - d[1] * 4 - n[1] * 1.4),
                (b0[0] - n[0] * 1.8, b0[1] - n[1] * 1.8)], IRON, lw=1.2)
    _seg(ctx, b0, (tip[0] - d[0] * 5, tip[1] - d[1] * 5), 0.7, (1, 1, 1), outline=False)
    _seg(ctx, (b0[0] + n[0] * 5, b0[1] + n[1] * 5), (b0[0] - n[0] * 5, b0[1] - n[1] * 5), 2.6, GOLD)
    pm = (hand[0] - d[0] * 8, hand[1] - d[1] * 8)
    _seg(ctx, hand, pm, 3, (0.25, 0.10, 0.08))
    _circle(ctx, pm[0], pm[1], 2.2, GOLD, lw=1)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    pants = shade(cloth, 0.45)
    p = pose(anim if anim in ("idle", "walk", "run", "attack", "die", "dead") else "idle", ph, "slash")
    if expr == "neutral":
        expr = {"attack": "shout", "run": "angry", "die": "fear", "dead": "sad"}.get(anim, "neutral")
    falling = bool(p["rot"])
    if falling:
        k = min(1.0, -p["rot"] / 95)
        _ell(ctx, -30 * k, 0, 26 + 30 * k, 4 + 1.5 * k, (0, 0, 0), outline=False, a=0.28)
        # kiếm rơi xuống đất
        _sword(ctx, (28 + 10 * k, -2 - 30 * (1 - k)), 90 + 10 * (1 - k))
    else:
        _ell(ctx, 3, 0, 28 - p["bob"], 4.2, (0, 0, 0), outline=False, a=0.3)
    ctx.save()
    if falling:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -53 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 31)
    head = _pt(sh, 180 + lean, 16)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    flap = math.sin(TAU * ph) * (8 if anim in ("walk", "run") else 2)
    _poly(ctx, [(sh[0] - 9, sh[1] - 2), (sh[0] + 3, sh[1]), (hip[0] - 12, hip[1] + 40),
                (hip[0] - 30 - flap, hip[1] + 36), (hip[0] - 24 - flap * 0.5, hip[1] + 10)], shade(LACQ, 0.62))

    def leg(lg, dk):
        kn = _pt(hip, lg[0], 26); f = _pt(kn, lg[0] - lg[1], 25)
        _seg(ctx, hip, kn, 10, shade(pants, dk)); _seg(ctx, kn, f, 8.5, shade((0.16, 0.11, 0.08), dk))
        _poly(ctx, [(f[0] - 4, f[1] - 4), (f[0] + 10, f[1] - 2), (f[0] + 10, f[1] + 2), (f[0] - 4, f[1] + 2)], (0.12, 0.08, 0.06), lw=1)

    def arm(a, dk):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 8, shade(cloth, dk)); _seg(ctx, e, h, 7, shade(LACQ, dk))
        _seg(ctx, mix(e, h, 0.55), mix(e, h, 0.6), 7.5, shade(GOLD, dk), outline=False)
        _circle(ctx, h[0], h[1], 3.4, shade(skin, dk), lw=1)
        return h, a[0] + a[1]

    hB, aB = arm(p["armB"], 0.78)
    if not falling:
        trail = 1.0 if anim == "attack" and 0.35 < ph < 0.6 else 0.0
        _sword(ctx, hB, aB, trail)
    leg(p["legB"], 0.75)
    leg(p["legF"], 1.0)
    _poly(ctx, [(hip[0] - 13, hip[1] - 2), (hip[0] + 13, hip[1] - 2), (hip[0] + 18 + flap * 0.3, hip[1] + 30),
                (hip[0] - 17 - flap * 0.3, hip[1] + 30)], cloth, lw=1.5)
    _poly(ctx, [(hip[0] - 13, hip[1] - 3), (hip[0] + 13, hip[1] - 3), (hip[0] + 16, hip[1] + 20), (hip[0] - 15, hip[1] + 20)], LACQ, lw=1.5)
    for i in range(1, 4):
        yy = hip[1] - 3 + i * 5.5
        _seg(ctx, (hip[0] - 13 - i * 0.6, yy), (hip[0] + 14 + i * 0.6, yy), 0.9, GOLD, outline=False)
    _shade_poly(ctx, [(hip[0] - 17, hip[1] + 30), (hip[0] - 5, hip[1] + 30), (hip[0] - 4, hip[1] - 2), (hip[0] - 13, hip[1] - 2)], 0.3)
    torso = [(hip[0] - 12 * n[0], hip[1] - 12 * n[1]), (hip[0] + 12 * n[0], hip[1] + 12 * n[1]),
             (sh[0] + 11 * n[0], sh[1] + 11 * n[1]), (sh[0] - 11 * n[0], sh[1] - 11 * n[1])]
    _poly(ctx, torso, LACQ)
    for i in range(1, 5):
        t = i / 5
        _seg(ctx, mix(torso[0], torso[3], t), mix(torso[1], torso[2], t), 0.9, GOLD, outline=False)
    _shade_poly(ctx, [torso[0], mix(torso[0], torso[1], 0.3), mix(torso[3], torso[2], 0.3), torso[3]], 0.42)
    _line(ctx, [mix(torso[1], torso[2], 0.1), mix(torso[1], torso[2], 0.9)], 1.4, LIGHT, 0.35)
    mid = mix(hip, sh, 0.62)
    _circle(ctx, mid[0] + 4 * n[0], mid[1] + 4 * n[1], 4.5, GOLD, lw=1.2)
    _circle(ctx, mid[0] + 5 * n[0], mid[1] + 5 * n[1] - 1.2, 1.4, (1, 0.95, 0.75), outline=False)
    _seg(ctx, (hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), 3.5, GOLD)
    _seg(ctx, sh, mix(sh, head, 0.6), 7, shade(skin, 0.8))
    _face(ctx, head[0], head[1], 0.95, kit, expr, mouth, ph, blink=(anim == "idle" and 0.9 < ph < 0.96))
    _ell(ctx, sh[0] + 1, sh[1] + 3, 8, 6, LACQ, 1.5)
    _seg(ctx, (sh[0] - 6, sh[1] + 6), (sh[0] + 8, sh[1] + 6), 1.2, GOLD, outline=False)
    arm(p["armF"], 1.0)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    br = 1.2 * math.sin(TAU * ph)
    up = {"fear": -5, "sad": 3}.get(expr, 0)
    lean = {"shout": 5, "angry": 4, "determined": 2, "fear": -4, "sad": -1}.get(expr, 0)
    tilt = {"sad": 4, "fear": -2, "shout": -3}.get(expr, 0)
    ctx.save(); ctx.translate(0, br * 0.4)
    _poly(ctx, [(-56, 60), (-50, -8 + up), (46, -8 + up), (54, 60)], shade(LACQ, 0.55))
    body = [(-48, 60), (-42, -12 + up), (44, -12 + up), (50, 60)]
    _poly(ctx, body, LACQ, lw=2.5)
    for i in range(1, 7):                       # hàng vảy: một path cho mỗi màu
        yy = -12 + up + i * 10
        ctx.move_to(-44, yy); ctx.line_to(46, yy)
    ctx.set_line_width(1.6); _c(ctx, GOLD); ctx.stroke()
    for i in range(1, 7):
        yy = -12 + up + i * 10
        for j in range(-4, 5):
            xx = j * 10 + (i % 2) * 5
            ctx.move_to(xx, yy - 9); ctx.line_to(xx, yy - 1)
    ctx.set_line_width(0.8); _c(ctx, shade(LACQ, 0.7)); ctx.stroke()
    _shade_poly(ctx, [(-48, 60), (-42, -12 + up), (-20, -12 + up), (-24, 60)], 0.45)
    _line(ctx, [(42, -8 + up), (48, 58)], 2.5, LIGHT, 0.3)
    _poly(ctx, [(-16, -14 + up), (20, -14 + up), (8, 6), (-6, 6)], cloth, lw=2)
    _poly(ctx, [(-16, -14 + up), (-6, 6), (2, -8)], shade(cloth, 0.7), lw=1.5)
    _circle(ctx, 16, 22, 11, GOLD, lw=2)
    _circle(ctx, 16, 22, 7, shade(GOLD, 0.8), lw=1)
    _circle(ctx, 19, 18, 3, (1, 0.96, 0.8), outline=False)
    _seg(ctx, (2, -14), (4 + lean * 0.5, -32), 20, shade(skin, 0.78))
    _ell(ctx, 6, -16, 12, 4, (0, 0, 0), outline=False, a=0.25)
    for sx, dk in ((-40, 0.7), (42, 1.0)):
        _ell(ctx, sx, -4 + up, 20, 14, shade(LACQ, dk), 2.5)
        _seg(ctx, (sx - 16, 2 + up), (sx + 16, 2 + up), 2, GOLD, outline=False)
        _circle(ctx, sx, -10 + up, 3, GOLD, lw=1)
    ctx.save(); ctx.translate(2 + lean, -46 + br * 0.3); ctx.rotate(math.radians(tilt))
    _face(ctx, 0, 0, 2.6, kit, expr, mouth, ph, blink=(0.93 < ph < 0.97))
    ctx.restore()
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc tọa độ ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
       anim: idle | walk | run | attack | die | dead ; ph: pha 0..1 của chu kỳ động tác.
       view="bust": cận cảnh nửa người cho cảnh thoại, gốc ở giữa ngực, đầu cao khoảng 60 đơn vị,
       expr: neutral | angry | determined | sad | shout | smile | fear
       mouth (khẩu hình tiếng Việt): X (ngậm: m, b, p) | A (a, ă, â) | E (e, ê) | I (i, y) | O (o, ô, ơ) | U (u, ư) | F (ph, v)."""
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
