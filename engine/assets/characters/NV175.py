# -*- coding: utf-8 -*-
"""NV175 - Đô đốc Lộc (Tây Sơn, Tết Kỷ Dậu 1789). Cutout cairo.
Nguồn sáng: mặt trời buổi sáng từ trên-trái, bóng đổ về phải-dưới.
Gốc tọa độ: điểm chạm đất (view full) hoặc giữa ngực (view bust)."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

TAU = math.tau
META = {"id": "NV175", "ten": "Đô đốc Lộc", "height": 1.0}

GOLD = hex2rgb("#FFEB3B")
IRON = (0.80, 0.82, 0.86)
WOOD = (0.32, 0.20, 0.10)
DARK = (0.12, 0.08, 0.06)
HAIR = (0.08, 0.06, 0.05)
MOUTH_IN = (0.30, 0.08, 0.06)
TEETH = (0.97, 0.96, 0.92)
LIP_F = (0.62, 0.32, 0.27)
LIGHT_TOP = (1.0, 0.97, 0.85)

CURL = {"neutral": 0.3, "angry": -0.6, "determined": -0.3, "sad": -1.0,
        "shout": -0.2, "smile": 1.0, "fear": -0.3}
OPEN = {"neutral": 1.0, "angry": 0.6, "determined": 0.5, "sad": 0.8,
        "shout": 1.3, "smile": 0.4, "fear": 1.4}
LID = {"neutral": 0.15, "angry": 0.6, "determined": 0.5, "sad": 0.4,
       "shout": 0.0, "smile": 0.2, "fear": 0.0}
GAZE = {"neutral": 0.0, "angry": 0.3, "determined": 0.25, "sad": -0.2,
        "shout": 0.0, "smile": 0.1, "fear": -0.3}
VISEMES = ("X", "A", "E", "I", "O", "U", "F")


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _over(ctx, pts, a=0.34):
    """Vùng khuất sáng: bóng tối phủ lên một đa giác."""
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _c(ctx, (0.10, 0.05, 0.03), a)
    ctx.fill()


def _lit(ctx, pts, a=0.18):
    """Vùng sáng từ nguồn trên-trái."""
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _c(ctx, LIGHT_TOP, a)
    ctx.fill()


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=1.8):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _shadow(ctx, x, y, rx, ry, a=0.42):
    """Bóng đổ dưới chân: lõi đậm lệch về phải-dưới theo nguồn sáng."""
    for k, aa in ((1.0, a * 0.5), (0.75, a * 0.7)):
        ctx.save()
        ctx.translate(x + 8 * (1 - k) + 6, y)
        ctx.scale(rx * k, ry * k)
        ctx.arc(0, 0, 1, 0, TAU)
        ctx.restore()
        ctx.set_source_rgba(0.05, 0.03, 0.02, aa)
        ctx.fill()


# ---------------------------------------------------------------- miệng
def _mouth(ctx, mx, my, R, v, expr, skin):
    cu = CURL[expr]
    s = 1.25 if expr == "shout" else (0.8 if expr == "smile" else 1.0)
    lw = max(0.8, 0.05 * R)
    if expr == "shout" and v == "X":
        v = "A"
    if v == "X":
        if expr == "determined":            # môi mím (m, b, p)
            _seg(ctx, (mx - 0.22 * R, my), (mx + 0.22 * R, my), max(1.2, 0.08 * R), DARK, outline=False)
        else:
            ctx.move_to(mx - 0.24 * R, my - 0.07 * R * cu)
            ctx.curve_to(mx - 0.1 * R, my + 0.03 * R, mx + 0.1 * R, my + 0.03 * R,
                         mx + 0.24 * R, my - 0.07 * R * cu)
            ctx.set_line_width(max(1.2, lw * 1.5))
            _c(ctx, (0.18, 0.07, 0.05))
            ctx.stroke()
        return
    if v == "A":                            # a, ă, â: há miệng rộng, lưỡi đỏ thấp
        _ell(ctx, mx, my + 0.03 * R, 0.30 * R * s, 0.30 * R * s, MOUTH_IN, lw=lw * 1.3)
        _ell(ctx, mx, my + 0.16 * R * s, 0.18 * R * s, 0.09 * R * s, (0.80, 0.30, 0.30), outline=False)
        _seg(ctx, (mx - 0.2 * R, my - 0.02 * R), (mx + 0.2 * R, my - 0.02 * R), max(1.0, 0.05 * R), TEETH, outline=False)
    elif v == "E":                          # e, ê: miệng ngang dẹt
        _ell(ctx, mx, my + 0.02 * R, 0.36 * R * s, 0.12 * R * s, MOUTH_IN, lw=lw * 1.3)
        _seg(ctx, (mx - 0.28 * R, my - 0.02 * R), (mx + 0.28 * R, my - 0.02 * R), max(1.2, 0.06 * R), TEETH, outline=False)
    elif v == "I":                          # i, y: cười hé, răng lộ rõ
        _poly(ctx, [(mx - 0.36 * R, my - 0.06 * R * cu), (mx, my - 0.01 * R),
                    (mx + 0.36 * R, my - 0.06 * R * cu), (mx, my + 0.1 * R * s)], MOUTH_IN, lw=lw * 1.3)
        _seg(ctx, (mx - 0.24 * R, my - 0.03 * R), (mx + 0.24 * R, my - 0.03 * R), max(1.2, 0.07 * R), TEETH, outline=False)
    elif v == "O":                          # o, ô, ơ: tròn đứng, to
        _ell(ctx, mx, my + 0.02 * R, 0.2 * R * s, 0.26 * R * s, mix(skin, DARK, 0.25), lw=lw * 1.3)
        _ell(ctx, mx, my + 0.03 * R, 0.12 * R * s, 0.18 * R * s, MOUTH_IN, outline=False)
    elif v == "U":                          # u, ư: môi chu tròn ngang, rộng hơn
        _ell(ctx, mx, my, 0.18 * R, 0.14 * R, shade(skin, 0.7), lw=lw * 1.3)
        _ell(ctx, mx, my, 0.10 * R, 0.06 * R, MOUTH_IN, outline=False)
    elif v == "F":                          # ph, v: răng trên chạm môi dưới
        _poly(ctx, [(mx - 0.22 * R, my - 0.04 * R), (mx + 0.22 * R, my - 0.04 * R),
                    (mx + 0.22 * R, my + 0.02 * R), (mx - 0.22 * R, my + 0.02 * R)], TEETH, lw=0.8)
        _ell(ctx, mx, my + 0.08 * R, 0.24 * R, 0.08 * R, LIP_F, lw=lw)


def _eye(ctx, ex, ey, R, expr, inner):
    """Mắt: lòng trắng lớn, tròng, con ngươi lệch theo hướng nhìn, điểm sáng, mí."""
    ew, eh = 0.20 * R, 0.11 * R * OPEN[expr]
    _ell(ctx, ex, ey, ew, eh, (0.97, 0.95, 0.9), lw=max(0.8, 0.04 * R))
    gx = GAZE[expr] * R * inner * 0.6
    _circle(ctx, ex + gx, ey, 0.10 * R, (0.22, 0.14, 0.08), outline=False)
    _circle(ctx, ex + gx, ey, 0.06 * R, DARK, outline=False)
    _circle(ctx, ex + gx - 0.03 * R, ey - 0.03 * R, 0.027 * R, (1, 1, 1), outline=False)
    lid = LID[expr] * eh * 2
    if lid > 0:
        ctx.move_to(ex - ew, ey - eh)
        ctx.line_to(ex + ew, ey - eh)
        ctx.line_to(ex + ew, ey - eh + lid)
        ctx.line_to(ex - ew, ey - eh + lid)
        ctx.close_path()
        _c(ctx, (0.69, 0.48, 0.31))
        ctx.fill()
    _seg(ctx, (ex - ew, ey - eh + lid), (ex + ew, ey - eh + lid), max(1.0, 0.05 * R), DARK, outline=False)


# ---------------------------------------------------------------- mặt
def _face(ctx, cx, cy, R, expr, v, beard):
    ey = cy - 0.12 * R
    lw = max(0.8, 0.05 * R)
    skin = (0.69, 0.48, 0.31)
    for ex, inner in ((cx - 0.30 * R, 1), (cx + 0.22 * R, -1)):
        xo, xi = ex - inner * 0.2 * R, ex + inner * 0.2 * R
        by = ey - 0.24 * R
        if expr == "angry":          # mày xệch vào giữa, sâu
            yo, yi = by - 0.12 * R, by + 0.12 * R
        elif expr == "sad":          # mày vặn lên giữa
            yo, yi = by + 0.02 * R, by - 0.16 * R
        elif expr in ("shout", "fear"):
            yo = yi = by - 0.18 * R
        elif expr == "smile":
            yo = yi = by - 0.06 * R
        elif expr == "determined":
            yo = yi = by + 0.05 * R
        else:
            yo = yi = by - 0.02 * R
        _seg(ctx, (xo, yo), (xi, yi), max(1.6, 0.12 * R), HAIR, outline=False)
        if expr == "smile":
            ctx.arc(ex, ey + 0.05 * R, 0.16 * R, math.pi * 1.15, math.pi * 1.85)
            ctx.set_line_width(max(1.2, 0.07 * R))
            _c(ctx, DARK)
            ctx.stroke()
        else:
            _eye(ctx, ex, ey, R, expr, inner)
    # sống mũi, bóng mũi và cánh mũi
    _seg(ctx, (cx + 0.04 * R, cy - 0.05 * R), (cx + 0.1 * R, cy + 0.1 * R), lw, shade(skin, 0.7), outline=False)
    _seg(ctx, (cx + 0.1 * R, cy + 0.1 * R), (cx + 0.0 * R, cy + 0.13 * R), lw * 1.2, shade(skin, 0.55), outline=False)
    _seg(ctx, (cx - 0.02 * R, cy + 0.13 * R), (cx + 0.12 * R, cy + 0.14 * R), lw * 0.9, shade(skin, 0.5), outline=False)
    _lit(ctx, [(cx - 0.02 * R, cy - 0.12 * R), (cx + 0.02 * R, cy - 0.12 * R), (cx + 0.02 * R, cy + 0.02 * R)], 0.35)
    mx, my = cx + 0.06 * R, cy + 0.45 * R
    for sgn in (-1, 1):
        _seg(ctx, (mx + sgn * 0.26 * R, my - 0.09 * R), (mx + sgn * 0.02 * R, my - 0.05 * R),
             max(1.2, 0.1 * R), HAIR, outline=False)
    if beard:
        _poly(ctx, [(cx - 0.5 * R, cy + 0.2 * R), (cx - 0.2 * R, cy + 0.6 * R), (cx + 0.1 * R, cy + 0.9 * R),
                    (cx + 0.4 * R, cy + 0.6 * R), (cx + 0.5 * R, cy + 0.2 * R), (cx + 0.25 * R, cy + 0.5 * R),
                    (cx - 0.25 * R, cy + 0.5 * R)], (0.15, 0.13, 0.12), outline=False)
    _mouth(ctx, mx, my, R, v, expr, skin)


def _head(ctx, kit, cx, cy, R, expr, v, beard):
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    cloth = hex2rgb(kit.get("mau_ao", "#C62828"))
    # đuôi khăn buộc bay ra sau gáy
    _poly(ctx, [(cx - 0.8 * R, cy - 0.7 * R), (cx - 1.9 * R, cy - 0.45 * R),
                (cx - 2.1 * R, cy - 0.05 * R), (cx - 1.5 * R, cy - 0.25 * R),
                (cx - 0.9 * R, cy - 0.45 * R)], shade(cloth, 0.85))
    # tóc đen: phủ đỉnh đầu và gáy, lộ tóc mai
    _poly(ctx, [(cx - 0.95 * R, cy - 0.2 * R), (cx - 0.9 * R, cy - 0.9 * R), (cx, cy - 1.0 * R),
                (cx + 0.95 * R, cy - 0.5 * R), (cx + 0.7 * R, cy - 0.35 * R), (cx - 0.7 * R, cy - 0.6 * R),
                (cx - 0.9 * R, cy + 0.3 * R)], HAIR, outline=False)
    _ell(ctx, cx, cy, 0.9 * R, R, skin)
    _lit(ctx, [(cx - 0.7 * R, cy - 0.6 * R), (cx - 0.1 * R, cy - 0.85 * R), (cx - 0.2 * R, cy - 0.2 * R),
               (cx - 0.6 * R, cy + 0.1 * R)], 0.22)
    # vùng khuất sáng bên phải mặt (nguồn trên-trái)
    _over(ctx, [(cx + 0.35 * R, cy - 0.95 * R), (cx + 0.9 * R, cy - 0.3 * R), (cx + 0.9 * R, cy + 0.6 * R),
                (cx + 0.4 * R, cy + 0.95 * R), (cx + 0.15 * R, cy + 0.3 * R)], 0.34)
    _face(ctx, cx, cy, R, expr, v, beard)
    # khăn đỏ Tây Sơn: dải buộc quanh trán, có nếp gấp và đuôi
    _poly(ctx, [(cx - 0.98 * R, cy - 0.42 * R), (cx - 0.92 * R, cy - 0.8 * R), (cx - 0.3 * R, cy - 1.0 * R),
                (cx + 0.5 * R, cy - 0.96 * R), (cx + 0.98 * R, cy - 0.6 * R), (cx + 0.98 * R, cy - 0.42 * R),
                (cx + 0.4 * R, cy - 0.6 * R), (cx - 0.4 * R, cy - 0.6 * R)], cloth, lw=max(1.0, 0.08 * R))
    _seg(ctx, (cx - 0.3 * R, cy - 0.85 * R), (cx + 0.4 * R, cy - 0.82 * R), max(1.0, 0.04 * R), shade(cloth, 0.6), outline=False)
    _lit(ctx, [(cx - 0.3 * R, cy - 0.95 * R), (cx + 0.4 * R, cy - 0.92 * R), (cx + 0.3 * R, cy - 0.82 * R),
               (cx - 0.3 * R, cy - 0.84 * R)], 0.25)
    _seg(ctx, (cx - 0.95 * R, cy - 0.6 * R), (cx + 0.95 * R, cy - 0.6 * R), max(1.0, 0.06 * R), GOLD, outline=False)


# ---------------------------------------------------------------- đao
def _dao(ctx, hand, ang):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    tip = (hand[0] + d[0] * 74, hand[1] + d[1] * 74)
    belly = (hand[0] + d[0] * 48 + n[0] * 7, hand[1] + d[1] * 48 + n[1] * 7)
    _seg(ctx, (hand[0] - d[0] * 12, hand[1] - d[1] * 12), hand, 3.2, WOOD)
    _seg(ctx, (hand[0] + n[0] * 6, hand[1] + n[1] * 6), (hand[0] - n[0] * 6, hand[1] - n[1] * 6), 3, GOLD)
    _poly(ctx, [(hand[0] + n[0] * 3, hand[1] + n[1] * 3), belly, tip,
                (hand[0] - n[0] * 2, hand[1] - n[1] * 2)], IRON, lw=1.4)
    _seg(ctx, (hand[0] + d[0] * 6 + n[0] * 2, hand[1] + d[1] * 6 + n[1] * 2),
         (hand[0] + d[0] * 46 + n[0] * 3, hand[1] + d[1] * 46 + n[1] * 3), 1.0, (0.95, 0.97, 1.0), outline=False)


# ---------------------------------------------------------------- người
def _person(ctx, kit, anim, ph, expr, v, seated):
    p = pose(anim, ph, "slash")
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    cloth = hex2rgb(kit.get("mau_giap", "#212121"))
    red = hex2rgb(kit.get("mau_co", "#CB4335"))
    pants = shade(cloth, 0.7)
    sleeve = shade(red, 0.8)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -28) if seated else (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)

    def leg(lg, col):
        if seated:
            k = (hip[0] + 20, hip[1])
            f = (hip[0] + 26, hip[1] + 22)
        else:
            k = _pt(hip, lg[0], 25)
            f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col)
        _seg(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)], DARK, lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 7, col)
        _seg(ctx, e, h, 6, col)
        _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
        return h, a[0] + a[1]

    arm(p["armB"], sleeve)
    leg(p["legB"], shade(pants, 0.85))
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    perp = (-n[1], n[0])
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, cloth)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * perp[0], mid[1] - 10 * n[1] - 4 * perp[1]),
            (mid[0] + 10 * n[0] - 4 * perp[0], mid[1] + 10 * n[1] - 4 * perp[1]),
            (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, red, lw=1.5)
    for i in range(1, 3):
        t = i / 3
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1, shade(red, 0.65), outline=False)
    _seg(ctx, vest[3], vest[2], 1.8, GOLD, outline=False)
    _lit(ctx, [(sh[0] - 8, sh[1] - 2), (sh[0] - 2, sh[1] - 4), (mid[0] - 4, mid[1] + 2), (mid[0] - 9, mid[1] + 2)], 0.2)
    _over(ctx, [(sh[0] + 2, sh[1] - 9), (sh[0] + 10, sh[1] + 4), (hip[0] + 11, hip[1] + 4), (hip[0] + 2, hip[1] - 9)], 0.34)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] - 15, hip[1] + 16)], shade(cloth, 1.1), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, GOLD, outline=False)
    leg(p["legF"], pants)
    _head(ctx, kit, head[0], head[1], 9.5, expr, v, beard=False)
    hF, aF = arm(p["armF"], sleeve)
    _dao(ctx, hF, aF)
    ctx.restore()


# ---------------------------------------------------------------- ngựa
def _horse(ctx, kit, anim, ph):
    coat = (0.90, 0.88, 0.84)
    dark = shade(coat, 0.72)
    mane = (0.15, 0.12, 0.10)
    run = anim in ("run", "attack")
    s = math.sin(TAU * ph)
    bob = (6 if run else 2) * abs(s)
    amp = 34 if run else 18

    def legs(xs, col, offs):
        for x, off in zip(xs, offs):
            a = amp * math.sin(TAU * (ph + off))
            top = (x, -70 - bob)
            k = _pt(top, a, 36)
            f = _pt(k, a - (30 if a > 0 else 5), 34)
            _seg(ctx, top, k, 10, col)
            _seg(ctx, k, f, 7, col)

    legs((-48, 40), dark, (0.5, 0.0))
    ctx.move_to(-70, -92 - bob)
    ctx.curve_to(-95, -80, -98, -50 + 6 * s, -92, -40 + 6 * s)
    ctx.set_line_width(7)
    _c(ctx, mane)
    ctx.stroke()
    ctx.save()
    ctx.translate(-5, -88 - bob)
    ctx.scale(1.0, 0.45)
    ctx.arc(0, 0, 70, 0, TAU)
    ctx.restore()
    _c(ctx, coat)
    ctx.fill_preserve()
    ctx.set_line_width(2)
    _c(ctx, OUTLINE)
    ctx.stroke()
    _lit(ctx, [(-40, -128 - bob), (10, -132 - bob), (0, -112 - bob), (-45, -108 - bob)], 0.25)
    _over(ctx, [(-55, -72 - bob), (55, -66 - bob), (60, -56 - bob), (-50, -56 - bob)], 0.3)
    nod = 4 * s if run else 0
    # cổ dày hơn, đầu to hơn để cân đối với thân
    _poly(ctx, [(36, -100 - bob), (60, -148 - bob + nod), (84, -140 - bob + nod), (64, -86 - bob)], coat)
    _poly(ctx, [(60, -150 - bob + nod), (102, -128 - bob + nod), (98, -110 - bob + nod), (66, -124 - bob + nod)], coat)
    _seg(ctx, (60, -148 - bob + nod), (36, -104 - bob), 7, mane, outline=False)
    _circle(ctx, 78, -136 - bob + nod, 2.5, (0, 0, 0), outline=False)
    legs((-38, 50), coat, (0.0, 0.5))
    _poly(ctx, [(-28, -108 - bob), (22, -108 - bob), (18, -94 - bob), (-24, -94 - bob)],
          hex2rgb(kit.get("mau_co", "#C62828")))
    _seg(ctx, (-28, -95 - bob), (22, -95 - bob), 3, hex2rgb(kit.get("mau_vien", "#FFEB3B")), outline=False)
    return bob


# ---------------------------------------------------------------- bán thân
def _bust(ctx, kit, expr, v):
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    cloth = hex2rgb(kit.get("mau_giap", "#212121"))
    red = hex2rgb(kit.get("mau_co", "#CB4335"))
    # cổ dài hơn, đầu nổi trên áo
    _poly(ctx, [(-13, -66), (13, -66), (15, -22), (-15, -22)], skin, lw=1.5)
    _over(ctx, [(4, -66), (13, -66), (15, -22), (6, -22)], 0.34)
    _lit(ctx, [(-13, -64), (-6, -64), (-8, -24), (-13, -24)], 0.2)
    # thân áo giáp đen
    _poly(ctx, [(-58, -22), (58, -22), (64, 72), (-64, 72)], cloth)
    # vai: dải giáp vuông góc
    _poly(ctx, [(-58, -22), (-30, -36), (-18, -22), (-44, -14)], red, lw=2)
    _poly(ctx, [(58, -22), (30, -36), (18, -22), (44, -14)], red, lw=2)
    _poly(ctx, [(-44, -20), (44, -20), (42, 40), (-42, 40)], red, lw=2)
    for i in range(3):
        y = -6 + i * 13
        _seg(ctx, (-42, y), (42, y), 1.2, shade(red, 0.65), outline=False)
    _seg(ctx, (-44, -20), (44, -20), 3, GOLD, outline=False)
    _seg(ctx, (-44, -20), (-42, 40), 2, GOLD, outline=False)
    _seg(ctx, (44, -20), (42, 40), 2, GOLD, outline=False)
    _lit(ctx, [(-40, -16), (-10, -16), (-14, 30), (-38, 30)], 0.14)
    _over(ctx, [(34, -20), (58, -22), (64, 72), (38, 72)], 0.3)
    _poly(ctx, [(-64, 58), (64, 58), (64, 72), (-64, 72)], GOLD, lw=1.2)
    # bóng đổ dưới cằm đổ xuống áo
    _over(ctx, [(-30, -36), (30, -36), (30, -22), (-30, -22)], 0.3)
    _head(ctx, kit, 0, -72, 30, expr, v, beard=True)


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    if expr not in CURL:
        expr = "neutral"
    if mouth not in VISEMES:
        mouth = "X"
    kit = kit or {}
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth)
    elif anim in ("die", "dead"):
        _shadow(ctx, 0, 0, 50, 8)
        _person(ctx, kit, anim, ph, expr, mouth, False)
    else:
        hanim = {"walk": "walk", "run": "run", "attack": "run"}.get(anim, "idle")
        ranim = "attack" if anim == "attack" else "idle"
        _shadow(ctx, 0, 0, 120, 12)
        bob = _horse(ctx, kit, hanim, ph)
        ctx.save()
        ctx.translate(-4, -70 - bob)
        _person(ctx, kit, ranim, ph, expr, mouth, True)
        ctx.restore()
    ctx.restore()
