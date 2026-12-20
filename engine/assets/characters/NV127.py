# -*- coding: utf-8 -*-
"""NV127 – Lữ Nghị, tướng nhà Minh (1407–1409): giáp đỏ, cầm kích, cưỡi ngựa.
view="full": gốc chạm đất, mặt quay sang phải, 100 đơn vị = 1,8 m.
view="bust": cận cảnh nửa người, gốc ở giữa ngực."""
import math
from engine.rig import pose, _seg, _poly, _circle, _pt, _helmet, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV127", "ten": "Lữ Nghị", "height": 1.0}

TAU = math.tau
MAU = "#A93226"
DEFAULT_KIT = {"mu": "pointed_iron", "khien": "rect_wood", "mau_ao": "#B71C1C", "mau_giap": "#757575",
               "mau_vien": "#212121", "mau_da": "#D9B38C", "mau_co": "#B71C1C", "chu_tren_co": "明"}
HAIR = (0.10, 0.08, 0.07)
LIGHT_SPLIT = -2.0
MOUTH_DARK = (0.45, 0.10, 0.08)
PANTS = (0.42, 0.28, 0.18)
EYE_WHITE = (0.97, 0.95, 0.90)
IRON = (0.80, 0.80, 0.84)
WOOD = (0.45, 0.20, 0.12)

EXPR = {
    "neutral":    dict(brow=0.00, lift=0.00, eye=1.00, corner=0.00, lid=0.00),
    "angry":      dict(brow=0.30, lift=0.00, eye=0.70, corner=-0.06, lid=0.35),
    "determined": dict(brow=0.18, lift=0.00, eye=0.85, corner=-0.03, lid=0.15),
    "sad":        dict(brow=-0.25, lift=0.03, eye=0.85, corner=0.18, lid=-0.10),
    "shout":      dict(brow=0.22, lift=-0.08, eye=1.20, corner=0.00, lid=-0.05),
    "smile":      dict(brow=-0.05, lift=0.00, eye=0.55, corner=-0.22, lid=0.10),
    "fear":       dict(brow=-0.20, lift=-0.10, eye=1.30, corner=0.00, lid=-0.15),
}


def _rgb(col):
    return hex2rgb(col) if isinstance(col, str) else tuple(col)


def _c(ctx, rgb, a=1.0):
    rgb = _rgb(rgb)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _pathpoly(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _ell(x, y, rx, ry):
    def f(ctx):
        ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    return f


def _lit(ctx, path, col, lw=2.0, sx=LIGHT_SPLIT):
    col = _rgb(col)
    path(ctx); _c(ctx, shade(col, 0.58)); ctx.fill()
    ctx.save()
    ctx.rectangle(-900, -900, 900 + sx, 1800); ctx.clip()
    path(ctx); _c(ctx, col); ctx.fill()
    ctx.restore()
    path(ctx); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _lit_poly(ctx, pts, col, lw=2.0, sx=LIGHT_SPLIT):
    _lit(ctx, lambda c: _pathpoly(c, pts), col, lw, sx)


def _eye(ctx, x, y, r, openv, lid):
    h = max(0.45, openv * 0.6)
    ctx.save(); ctx.translate(x, y); ctx.scale(1.0, h); ctx.arc(0, 0, r, 0, TAU); ctx.restore()
    _c(ctx, EYE_WHITE); ctx.fill_preserve()
    ctx.set_line_width(0.9); _c(ctx, OUTLINE); ctx.stroke()
    _circle(ctx, x + 0.25 * r, y + 0.05 * r, 0.55 * r, HAIR, outline=False)
    ly = y - r * h - 0.1 * r + lid * r * 0.5
    _seg(ctx, (x - r * 1.1, ly + 0.25 * r * lid), (x + r * 1.1, ly - 0.1 * r * lid), 1.5, HAIR, outline=False)


def _mouth(ctx, mx, my, r, vis, corner, shout=False):
    """Khẩu hình: X ngậm, A, E, I, O, U, F (ph/v)."""
    r = r * 1.1
    if shout:
        vis = "A"
    if vis in ("A", "E", "O"):
        sx, sy = {"A": (0.30, 0.36), "E": (0.40, 0.17), "O": (0.18, 0.24)}[vis]
        ctx.save(); ctx.translate(mx, my); ctx.scale(sx * r, sy * r); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _c(ctx, MOUTH_DARK); ctx.fill_preserve(); ctx.set_line_width(0.9); _c(ctx, OUTLINE); ctx.stroke()
    elif vis == "I":
        ctx.move_to(mx - 0.4 * r, my - 0.04 * r)
        ctx.curve_to(mx - 0.1 * r, my + 0.14 * r, mx + 0.1 * r, my + 0.14 * r, mx + 0.4 * r, my - 0.04 * r)
        ctx.set_line_width(1.6); _c(ctx, MOUTH_DARK); ctx.stroke()
    elif vis == "U":
        _circle(ctx, mx, my, 0.13 * r, MOUTH_DARK, lw=0.9)
    elif vis == "F":
        _poly(ctx, [(mx - 0.22 * r, my - 0.14 * r), (mx + 0.22 * r, my - 0.14 * r),
                    (mx + 0.22 * r, my), (mx - 0.22 * r, my)], EYE_WHITE, lw=0.7)
        ctx.move_to(mx - 0.3 * r, my + 0.08 * r)
        ctx.curve_to(mx - 0.1 * r, my + 0.14 * r, mx + 0.1 * r, my + 0.14 * r, mx + 0.3 * r, my + 0.08 * r)
        ctx.set_line_width(1.5); _c(ctx, MOUTH_DARK); ctx.stroke()
    else:
        c = corner * r
        ctx.move_to(mx - 0.3 * r, my + c)
        ctx.curve_to(mx - 0.1 * r, my, mx + 0.1 * r, my, mx + 0.3 * r, my + c)
        ctx.set_line_width(1.6); _c(ctx, MOUTH_DARK); ctx.stroke()


def _face(ctx, hx, hy, r, skin, expr, mouth):
    e = EXPR.get(expr, EXPR["neutral"])
    sk = _rgb(skin)
    by = hy - 0.10 * r + e["lift"] * r
    b = e["brow"] * r * 0.5
    _lit(ctx, _ell(hx - 0.25 * r, hy + 0.35 * r, 0.22 * r, 0.3 * r), shade(sk, 1.0), lw=0.0, sx=hx + 8)
    _poly(ctx, [(hx + 0.38 * r, hy + 0.80 * r), (hx + 0.80 * r, hy + 0.74 * r), (hx + 0.62 * r, hy + 1.22 * r)],
          HAIR, lw=0.7)
    _seg(ctx, (hx + 0.10 * r, by - b), (hx + 0.42 * r, by + b), 2.6, HAIR, outline=False)
    _seg(ctx, (hx + 0.52 * r, by + b), (hx + 0.88 * r, by - b), 2.6, HAIR, outline=False)
    for ex, ey in ((hx + 0.26 * r, hy + 0.16 * r), (hx + 0.70 * r, hy + 0.16 * r)):
        _eye(ctx, ex, ey, 0.20 * r, e["eye"], e["lid"])
    _poly(ctx, [(hx + 0.88 * r, hy + 0.12 * r), (hx + 1.02 * r, hy + 0.40 * r), (hx + 0.80 * r, hy + 0.44 * r)],
          shade(sk, 0.82), lw=0.8)
    _poly(ctx, [(hx + 0.36 * r, hy + 0.58 * r), (hx + 0.84 * r, hy + 0.54 * r),
                (hx + 0.80 * r, hy + 0.64 * r), (hx + 0.42 * r, hy + 0.68 * r)], HAIR, lw=0.5)
    _mouth(ctx, hx + 0.60 * r, hy + 0.84 * r, r, mouth, e["corner"], shout=(expr == "shout"))


def _horse(ctx, ph, run, kit):
    coat = (0.32, 0.22, 0.14); dark = shade(coat, 0.72); mane = (0.10, 0.07, 0.05)
    s = math.sin(TAU * ph)
    amp = 34 if run else 18
    bob = (6 if run else 2) * abs(s)

    def legs(spec, col):
        for x, off in spec:
            a = amp * math.sin(TAU * (ph + off))
            top = (x, -70 - bob); k = _pt(top, a, 36); f = _pt(k, a - (30 if a > 0 else 5), 34)
            _seg(ctx, top, k, 10, col); _seg(ctx, k, f, 7, col)
            _poly(ctx, [(f[0] - 5, f[1]), (f[0] + 8, f[1]), (f[0] + 8, f[1] + 4), (f[0] - 5, f[1] + 4)], mane, lw=1)
    legs(((-48, 0.5), (40, 0.0)), dark)
    ctx.move_to(-70, -92 - bob); ctx.curve_to(-98, -80, -100, -50 + 6 * s, -92, -38 + 6 * s)
    ctx.set_line_width(8); _c(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(5); _c(ctx, mane); ctx.stroke()
    _lit(ctx, _ell(-5, -88 - bob, 68, 31), coat, lw=2)
    nod = (7 if run else 2) * s
    _lit_poly(ctx, [(38, -102 - bob), (62, -142 - bob + nod), (80, -136 - bob + nod), (62, -86 - bob)], coat)
    _lit_poly(ctx, [(62, -146 - bob + nod), (98, -128 - bob + nod), (95, -112 - bob + nod), (66, -122 - bob + nod)], coat)
    _poly(ctx, [(66, -150 - bob + nod), (70, -162 - bob + nod), (76, -146 - bob + nod)], coat, lw=1.5)
    _seg(ctx, (60, -144 - bob + nod), (36, -102 - bob), 8, mane, outline=False)
    _circle(ctx, 88, -130 - bob + nod, 2.2, (0.02, 0.02, 0.02), outline=False)
    legs(((-38, 0.0), (50, 0.5)), coat)
    _lit_poly(ctx, [(-28, -110 - bob), (24, -110 - bob), (20, -94 - bob), (-24, -94 - bob)], _rgb(MAU), lw=1.5)
    _seg(ctx, (-28, -96 - bob), (22, -96 - bob), 3, _rgb(kit["mau_vien"]), outline=False)


def _blade(ctx, tip, d, K):
    n = (-d[1], d[0])
    base = (tip[0] - d[0] * 4, tip[1] - d[1] * 4)
    _poly(ctx, [(base[0] + n[0] * 5, base[1] + n[1] * 5),
                (tip[0] + d[0] * 20 + n[0] * 3, tip[1] + d[1] * 20 + n[1] * 3),
                (base[0] - n[0] * 5, base[1] - n[1] * 5)], IRON, lw=1.4)
    _seg(ctx, (base[0] + n[0] * 5, base[1] + n[1] * 5),
         (base[0] + n[0] * 15 - d[0] * 8, base[1] + n[1] * 15 - d[1] * 8), 3, IRON, outline=False)
    _seg(ctx, (tip[0] - n[0] * 6, tip[1] - n[1] * 6), (tip[0] + n[0] * 6, tip[1] + n[1] * 6), 2,
         _rgb(K["mau_vien"]), outline=False)


def _glaive(ctx, hand, K, ph):
    a = 140.0 + 2.0 * math.sin(TAU * ph)
    tail = _pt(hand, a + 180, 32)
    tip = _pt(hand, a, 92)
    _seg(ctx, tail, tip, 4, WOOD)
    _blade(ctx, tip, (math.sin(math.radians(a)), math.cos(math.radians(a))), K)


def _leg(ctx, hip, lg, col, dx=0.0):
    k = _pt((hip[0] + dx, hip[1]), lg[0], 25)
    f = _pt(k, lg[0] - lg[1], 24)
    _seg(ctx, (hip[0] + dx, hip[1]), k, 9, col); _seg(ctx, k, f, 8, col)
    _poly(ctx, [(f[0] - 4, f[1] - 3), (f[0] + 11, f[1] - 2), (f[0] + 11, f[1] + 3), (f[0] - 4, f[1] + 3)],
          (0.12, 0.09, 0.07), lw=1)


def _mounted_leg(ctx, hip, col, dx, ph, phase):
    sw = 3.0 * math.sin(TAU * (ph + phase))
    k = (hip[0] + 22 + dx, hip[1] + 8 + sw)
    f = (hip[0] + 26 + dx, hip[1] + 34 + sw * 1.5)
    _seg(ctx, hip, k, 9, col); _seg(ctx, k, f, 8, col)
    _poly(ctx, [(f[0] - 4, f[1] - 2), (f[0] + 10, f[1] - 2), (f[0] + 10, f[1] + 4), (f[0] - 4, f[1] + 4)],
          (0.12, 0.09, 0.07), lw=1)


def _arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
    _seg(ctx, sh, e, 7, _rgb(col)); _seg(ctx, e, h, 6, _rgb(col))
    _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
    return h, a[0] + a[1]


def _body(ctx, K, hip, p, expr, mouth, ph, mounted):
    cloth = hex2rgb(K["mau_ao"]); armor = hex2rgb(K["mau_giap"]); trim = hex2rgb(K["mau_vien"])
    skin = hex2rgb(K["mau_da"]); cape = shade(_rgb(MAU), 0.85)
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 13)
    _lit_poly(ctx, [(sh[0] - 3, sh[1] - 1), (sh[0] + 2, sh[1] + 1), (hip[0] - 4, hip[1] + 22),
                    (hip[0] - 16, hip[1] + 16)], cape, lw=1.6)
    if mounted:
        _mounted_leg(ctx, hip, shade(PANTS, 0.7), -6, ph, 0.5)
    else:
        _leg(ctx, hip, p["legB"], shade(PANTS, 0.7), dx=-4)
    _arm(ctx, sh, p["armB"], shade(cloth, 0.8), skin)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _lit_poly(ctx, torso, cloth)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _lit_poly(ctx, vest, armor, lw=1.5)
    for i in range(1, 4):
        t = i / 4
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1, shade(armor, 0.6), outline=False)
    _lit_poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                    (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.95), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, trim, outline=False)
    if mounted:
        _mounted_leg(ctx, hip, PANTS, 4, ph, 0.0)
    else:
        _leg(ctx, hip, p["legF"], PANTS, dx=5)
    _lit(ctx, _ell(head[0], head[1], 10.5, 10.5), skin, lw=2, sx=head[0] + 7)
    _helmet(ctx, K.get("mu", "pointed_iron"), head[0], head[1], K)
    _face(ctx, head[0], head[1], 10.5, skin, expr, mouth)
    hF, aF = _arm(ctx, sh, p["armF"], cloth, skin)
    _glaive(ctx, hF, K, ph)


def _bust(ctx, K, ph, expr, mouth):
    cloth = hex2rgb(K["mau_ao"]); armor = hex2rgb(K["mau_giap"]); trim = hex2rgb(K["mau_vien"])
    skin = hex2rgb(K["mau_da"])
    br = 0.6 * math.sin(TAU * ph)
    # giáo ngắn, nằm gọn trong khung
    _seg(ctx, (-35, 40), (-36, -26), 3.0, WOOD)
    _blade(ctx, (-36, -26), (0.03, -1.0), K)
    _lit_poly(ctx, [(-24, 6), (-8, -6), (10, -6), (20, 8), (24, 40), (-30, 40)], shade(_rgb(MAU), 0.85), lw=1.6)
    _lit_poly(ctx, [(-34, 40 + br), (-31, 6 + br), (-17, -2 + br), (17, -2 + br), (31, 6 + br), (35, 40 + br)],
              cloth, lw=2)
    vest = [(-24, 40), (-22, 8 + br), (-12, 1 + br), (14, 1 + br), (23, 8 + br), (25, 40)]
    _lit_poly(ctx, vest, armor, lw=1.6)
    for i in range(1, 5):
        y = 8 + i * 6.5 + br
        _seg(ctx, (-23, y), (24, y), 1, shade(armor, 0.55), outline=False)
    _seg(ctx, (0, 3 + br), (0, 40), 1.6, shade(armor, 0.5), outline=False)
    for sx_ in (-1, 1):
        _lit(ctx, _ell(sx_ * 30, 9 + br, 9, 7), armor, lw=1.8)
        _seg(ctx, (sx_ * 30 - 7, 9 + br), (sx_ * 30 + 7, 9 + br), 1.6, trim, outline=False)
    _lit_poly(ctx, [(-6, 4 + br), (7, 4 + br), (6, -8 + br), (-4, -8 + br)], shade(skin, 0.8), lw=1.6, sx=9)
    _seg(ctx, (-11, 1 + br), (13, 1 + br), 3, trim, outline=False)
    # đầu phóng to 1,2 lần; mũ nâng cao để lộ trán, lông mày, mắt
    ctx.save()
    ctx.translate(-3.0, -19.0 + br)
    ctx.scale(1.2, 1.2)
    _lit(ctx, _ell(0, 0, 10.5, 10.5), skin, lw=1.8, sx=7)
    _face(ctx, 0, 0, 10.5, skin, expr, mouth)
    _helmet(ctx, K.get("mu", "pointed_iron"), 0, -5.5, K)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    K = dict(DEFAULT_KIT)
    K.update(kit or {})
    ph = ph % 1.0
    if expr not in EXPR:
        expr = "neutral"
    ctx.save()
    if view == "bust":
        ctx.scale(2.4, 2.4)
        ctx.rectangle(-44, -58, 88, 88); ctx.clip()
        _bust(ctx, K, ph, expr, mouth)
    else:
        dead = anim in ("die", "dead")
        mounted = not dead
        ctx.save(); ctx.translate(6, 0); ctx.scale(70 if mounted else 36, 7)
        ctx.arc(0, 0, 1, 0, TAU); ctx.restore(); _c(ctx, (0, 0, 0), 0.36); ctx.fill()
        p = pose(anim, ph, "slash")
        if mounted:
            _horse(ctx, ph, anim in ("run", "attack"), K)
            hip = (-4.0, -100.0 - 0.5 * p["bob"])
        else:
            hip = (0.0, -50.0 - p["bob"])
        if p["rot"]:
            ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
        _body(ctx, K, hip, p, expr, mouth, ph, mounted=mounted)
    ctx.restore()
