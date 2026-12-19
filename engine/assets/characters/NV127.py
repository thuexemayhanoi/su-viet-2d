# -*- coding: utf-8 -*-
"""NV127 – Lữ Nghị, tướng nhà Minh (1407–1409): giáp đỏ, cầm kích, cưỡi ngựa.
Vẽ cắt giấy bằng cairo. view="full": gốc chạm đất, mặt quay sang phải, 100 đơn vị = 1,8 m.
view="bust": cận cảnh nửa người, gốc ở giữa ngực. Ánh sáng từ trái trên; nửa phải đổ bóng."""
import math
from engine.rig import pose, _seg, _poly, _circle, _pt, _helmet, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV127", "ten": "Lữ Nghị", "height": 1.0}

TAU = math.tau
MAU = "#A93226"
DEFAULT_KIT = {"mu": "pointed_iron", "khien": "rect_wood", "mau_ao": "#B71C1C", "mau_giap": "#757575",
               "mau_vien": "#212121", "mau_da": "#D9B38C", "mau_co": "#B71C1C", "chu_tren_co": "明"}
HAIR = (0.10, 0.08, 0.07)
LIGHT_SPLIT = -2.0
MOUTH_DARK = (0.25, 0.07, 0.06)
PANTS = (0.42, 0.28, 0.18)
EYE_WHITE = (0.97, 0.95, 0.90)
IRON = (0.80, 0.80, 0.84)
WOOD = (0.45, 0.20, 0.12)

EXPR = {
    "neutral":    dict(brow=0.00, lift=0.00, eye=1.00, corner=0.00, lid=0.00),
    "angry":      dict(brow=0.45, lift=0.00, eye=0.60, corner=-0.06, lid=0.35),
    "determined": dict(brow=0.25, lift=0.00, eye=0.80, corner=-0.03, lid=0.15),
    "sad":        dict(brow=-0.35, lift=0.05, eye=0.80, corner=0.18, lid=-0.10),
    "shout":      dict(brow=0.30, lift=-0.15, eye=1.25, corner=0.00, lid=-0.05),
    "smile":      dict(brow=-0.05, lift=0.00, eye=0.45, corner=-0.22, lid=0.10),
    "fear":       dict(brow=-0.25, lift=-0.25, eye=1.40, corner=0.00, lid=-0.15),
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
    """Khối có ánh sáng: nửa trái sáng, nửa phải tối (hệ số 0.58), viền nâu sẫm."""
    col = _rgb(col)
    path(ctx); _c(ctx, shade(col, 0.58)); ctx.fill()
    ctx.save()
    ctx.rectangle(-900, -900, 900 + sx, 1200); ctx.clip()
    path(ctx); _c(ctx, col); ctx.fill()
    ctx.restore()
    path(ctx); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _lit_poly(ctx, pts, col, lw=2.0):
    _lit(ctx, lambda c: _pathpoly(c, pts), col, lw)


def _eye(ctx, x, y, r, openv, lid):
    """Mắt to, viền đậm, tròng đen lớn; mí và lông mày đọc được ở cỡ nhỏ."""
    h = max(0.4, openv * 0.6)
    ctx.save(); ctx.translate(x, y); ctx.scale(1.0, h); ctx.arc(0, 0, r, 0, TAU); ctx.restore()
    _c(ctx, EYE_WHITE); ctx.fill_preserve()
    ctx.set_line_width(1.4); _c(ctx, OUTLINE); ctx.stroke()
    _circle(ctx, x + 0.2 * r, y + 0.05 * r, 0.7 * r, HAIR, outline=False)
    ly = y - r * h - 0.3 * r + lid * r * 0.9
    _seg(ctx, (x - r * 1.3, ly + 0.35 * r * lid), (x + r * 1.3, ly - 0.15 * r * lid), 2.8, HAIR, outline=False)


def _mouth(ctx, mx, my, r, vis, corner, shout=False):
    """Khẩu hình tiếng Việt: X ngậm, A a/ă/â, E e/ê, I i/y, O o/ô/ơ, U u/ư, F ph/v."""
    r = r * 1.25
    if shout:
        vis = "A"
    if vis in ("A", "E", "O"):
        sx, sy = {"A": (0.26, 0.34), "E": (0.36, 0.18), "O": (0.18, 0.22)}[vis]
        ctx.save(); ctx.translate(mx, my); ctx.scale(sx * r, sy * r); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _c(ctx, MOUTH_DARK); ctx.fill_preserve(); ctx.set_line_width(1.0); _c(ctx, OUTLINE); ctx.stroke()
    elif vis == "I":
        ctx.move_to(mx - 0.4 * r, my - 0.06 * r)
        ctx.curve_to(mx - 0.1 * r, my + 0.18 * r, mx + 0.1 * r, my + 0.18 * r, mx + 0.4 * r, my - 0.06 * r)
        ctx.set_line_width(2.2); _c(ctx, MOUTH_DARK); ctx.stroke()
    elif vis == "U":
        _circle(ctx, mx, my, 0.14 * r, MOUTH_DARK, lw=1.0)
    elif vis == "F":
        _poly(ctx, [(mx - 0.2 * r, my - 0.16 * r), (mx + 0.2 * r, my - 0.16 * r),
                    (mx + 0.2 * r, my - 0.02 * r), (mx - 0.2 * r, my - 0.02 * r)], EYE_WHITE, lw=0.9)
        ctx.move_to(mx - 0.3 * r, my + 0.08 * r)
        ctx.curve_to(mx - 0.1 * r, my + 0.14 * r, mx + 0.1 * r, my + 0.14 * r, mx + 0.3 * r, my + 0.08 * r)
        ctx.set_line_width(1.9); _c(ctx, MOUTH_DARK); ctx.stroke()
    else:  # X: ngậm
        c = corner * r
        ctx.move_to(mx - 0.3 * r, my + c)
        ctx.curve_to(mx - 0.1 * r, my, mx + 0.1 * r, my, mx + 0.3 * r, my + c)
        ctx.set_line_width(2.0); _c(ctx, MOUTH_DARK); ctx.stroke()


def _face(ctx, hx, hy, r, skin, expr, mouth):
    e = EXPR.get(expr, EXPR["neutral"])
    by = hy - 0.42 * r + e["lift"] * r
    _lit(ctx, _ell(hx - 0.22 * r, hy + 0.05 * r, 0.24 * r, 0.3 * r), skin, lw=1.0)   # tai
    b = e["brow"] * r
    _seg(ctx, (hx + 0.06 * r, by - b), (hx + 0.66 * r, by + b), 4.2, HAIR, outline=False)  # lông mày
    for ex, ey in ((hx + 0.24 * r, hy - 0.12 * r), (hx + 0.64 * r, hy - 0.10 * r)):
        _eye(ctx, ex, ey, 0.32 * r, e["eye"], e["lid"])
    _poly(ctx, [(hx + 0.86 * r, hy - 0.05 * r), (hx + 1.04 * r, hy + 0.26 * r), (hx + 0.8 * r, hy + 0.3 * r)],
          shade(_rgb(skin), 0.85), lw=1.0)                                             # mũi
    # ria mép: viền nâu, mỏng, nằm dưới mũi
    _poly(ctx, [(hx + 0.32 * r, hy + 0.40 * r), (hx + 0.9 * r, hy + 0.34 * r),
                (hx + 0.86 * r, hy + 0.44 * r), (hx + 0.4 * r, hy + 0.48 * r)], HAIR, lw=0.8)
    # chòm râu cằm: viền nâu, tách khỏi miệng
    _poly(ctx, [(hx + 0.46 * r, hy + 0.92 * r), (hx + 0.8 * r, hy + 0.88 * r), (hx + 0.66 * r, hy + 1.18 * r)],
          HAIR, lw=0.8)
    mx, my = hx + 0.58 * r, hy + 0.62 * r
    _mouth(ctx, mx, my, r, mouth, e["corner"], shout=(expr == "shout"))


def _horse(ctx, ph, run, kit):
    coat = (0.32, 0.22, 0.14); dark = shade(coat, 0.72); mane = (0.10, 0.07, 0.05)
    s = math.sin(TAU * ph)
    amp = 34 if run else 18
    bob = (6 if run else 2) * abs(s)
    for x, off in ((-48, 0.5), (40, 0.0)):
        a = amp * math.sin(TAU * (ph + off))
        top = (x, -70 - bob); k = _pt(top, a, 36); f = _pt(k, a - (30 if a > 0 else 5), 34)
        _seg(ctx, top, k, 10, dark); _seg(ctx, k, f, 7, dark)
        _poly(ctx, [(f[0] - 5, f[1]), (f[0] + 8, f[1]), (f[0] + 8, f[1] + 4), (f[0] - 5, f[1] + 4)], mane, lw=1)
    ctx.move_to(-70, -92 - bob); ctx.curve_to(-98, -80, -100, -50 + 6 * s, -92, -38 + 6 * s)
    ctx.set_line_width(8); _c(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(5); _c(ctx, mane); ctx.stroke()
    _lit(ctx, _ell(-5, -88 - bob, 68, 31), coat, lw=2)
    nod = (7 if run else 2) * s
    _lit_poly(ctx, [(38, -102 - bob), (62, -142 - bob + nod), (80, -136 - bob + nod), (62, -86 - bob)], coat)
    # đầu ngựa: mõm dài, tai nhọn, bờm
    _lit_poly(ctx, [(62, -146 - bob + nod), (98, -128 - bob + nod), (95, -112 - bob + nod), (66, -122 - bob + nod)], coat)
    _poly(ctx, [(66, -150 - bob + nod), (70, -162 - bob + nod), (76, -146 - bob + nod)], coat, lw=1.5)
    _seg(ctx, (60, -144 - bob + nod), (36, -102 - bob), 8, mane, outline=False)
    _circle(ctx, 88, -130 - bob + nod, 2.2, (0.02, 0.02, 0.02), outline=False)
    for x, off in ((-38, 0.0), (50, 0.5)):
        a = amp * math.sin(TAU * (ph + off))
        top = (x, -70 - bob); k = _pt(top, a, 36); f = _pt(k, a - (30 if a > 0 else 5), 34)
        _seg(ctx, top, k, 10, coat); _seg(ctx, k, f, 7, coat)
        _poly(ctx, [(f[0] - 5, f[1]), (f[0] + 8, f[1]), (f[0] + 8, f[1] + 4), (f[0] - 5, f[1] + 4)], mane, lw=1)
    _lit_poly(ctx, [(-28, -110 - bob), (24, -110 - bob), (20, -94 - bob), (-24, -94 - bob)], _rgb(MAU), lw=1.5)
    _seg(ctx, (-28, -96 - bob), (22, -96 - bob), 3, _rgb(kit["mau_vien"]), outline=False)


def _glaive(ctx, hand, K, ph):
    """Kích cầm chếch lên phía trước: cán gỗ, lưỡi sắt có viền."""
    a = 140.0 + 2.0 * math.sin(TAU * ph)
    tail = _pt(hand, a + 180, 32)
    tip = _pt(hand, a, 92)
    _seg(ctx, tail, tip, 4, WOOD)
    d = (math.sin(math.radians(a)), math.cos(math.radians(a)))
    n = (-d[1], d[0])
    base = (tip[0] - d[0] * 4, tip[1] - d[1] * 4)
    _poly(ctx, [(base[0] + n[0] * 5, base[1] + n[1] * 5),
                (tip[0] + d[0] * 20 + n[0] * 3, tip[1] + d[1] * 20 + n[1] * 3),
                (base[0] - n[0] * 5, base[1] - n[1] * 5)], IRON, lw=1.4)
    _seg(ctx, (base[0] + n[0] * 5, base[1] + n[1] * 5), (base[0] + n[0] * 15 - d[0] * 8, base[1] + n[1] * 15 - d[1] * 8),
         3, IRON, outline=False)
    _seg(ctx, (tip[0] - n[0] * 6, tip[1] - n[1] * 6), (tip[0] + n[0] * 6, tip[1] + n[1] * 6), 2, _rgb(K["mau_vien"]), outline=False)


def _leg(ctx, hip, lg, col, dx=0.0):
    """Chân có gối và bàn chân riêng; dx tách hai chân."""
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


def _hand(sh, a):
    e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
    return e, h, a[0] + a[1]


def _arm(ctx, sh, a, col, skin):
    e, h, ang = _hand(sh, a)
    _seg(ctx, sh, e, 7, _rgb(col)); _seg(ctx, e, h, 6, _rgb(col))
    _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
    return h, ang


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
    _lit(ctx, _ell(head[0], head[1], 10.5, 10.5), skin, lw=2)
    _face(ctx, head[0], head[1], 10.5, skin, expr, mouth)
    _helmet(ctx, K.get("mu", "pointed_iron"), head[0], head[1], K)
    hF, aF = _arm(ctx, sh, p["armF"], cloth, skin)
    _glaive(ctx, hF, K, ph)   # kích cầm ở tay gần, vẽ trước để không bị che
    return None, None


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    K = dict(DEFAULT_KIT)
    K.update(kit or {})
    ph = ph % 1.0
    if expr not in EXPR:
        expr = "neutral"
    ctx.save()
    if view == "bust":
        ctx.scale(2.6, 2.6)
        ctx.translate(0, 30)
        ctx.rectangle(-200, -200, 400, 260); ctx.clip()
        p = pose("idle", ph, "slash")
        hip = (0.0, -50 - p["bob"])
        _body(ctx, K, hip, p, expr, mouth, ph, mounted=False)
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
