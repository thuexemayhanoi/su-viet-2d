# -*- coding: utf-8 -*-
"""NV041 - Dương Tư Húc, tướng hoạn quan nhà Đường cầm quân, mặt lạnh.
Vẽ cắt giấy 2D bằng cairo. Gốc (0,0) là điểm chạm đất (view full) hoặc giữa ngực (view bust).
Quay mặt sang phải. 100 đơn vị = 1,8 m. Nguồn sáng: trên-trái."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV041", "ten": "Dương Tư Húc", "height": 1.0}

TAU = math.tau
CLOAK_HEX = "#7B7D7D"
IRON = (0.80, 0.80, 0.82)
DARK = (0.12, 0.08, 0.06)
BROW = (0.10, 0.07, 0.05)
LIP = (0.62, 0.25, 0.22)
LIP_DK = (0.42, 0.14, 0.14)
MOUTH_IN = (0.14, 0.04, 0.04)
TEETH = (0.97, 0.95, 0.90)
BOOT = (0.15, 0.10, 0.07)
HILT = (0.30, 0.18, 0.10)
WHITE = (0.96, 0.95, 0.92)

EXPR = {
    "neutral":    dict(tilt=0.3,  lift=0.0,  eye=0.65, curve=-0.3, mo=1.0),
    "angry":      dict(tilt=2.4,  lift=0.0,  eye=0.42, curve=-1.4, mo=1.0),
    "determined": dict(tilt=1.0,  lift=0.0,  eye=0.55, curve=-0.5, mo=1.0),
    "sad":        dict(tilt=-2.0, lift=0.0,  eye=0.70, curve=-1.6, mo=1.0),
    "shout":      dict(tilt=1.4,  lift=-1.4, eye=0.95, curve=-0.4, mo=1.5),
    "smile":      dict(tilt=-0.4, lift=0.0,  eye=0.40, curve=1.8,  mo=1.0),
    "fear":       dict(tilt=-1.6, lift=-2.0, eye=1.00, curve=-0.6, mo=0.8),
}

# khẩu hình: (nửa rộng, nửa cao, độ dồn môi sang phải)
MOUTH = {
    "X": (2.8, 0.0, 0.0),
    "A": (3.0, 3.2, 0.0),
    "E": (3.6, 1.6, 0.0),
    "I": (4.0, 0.8, 0.0),
    "O": (1.8, 2.4, 0.4),
    "U": (1.2, 1.3, 1.6),
}


def _colors(kit):
    return dict(
        cloth=hex2rgb(kit.get("mau_ao", "#6D4C41")),
        armor=hex2rgb(kit.get("mau_giap", "#9E9E9E")),
        trim=hex2rgb(kit.get("mau_vien", "#F44336")),
        skin=hex2rgb(kit.get("mau_da", "#D9B38C")),
        cloak=hex2rgb(CLOAK_HEX),
        metal=hex2rgb(kit.get("mau_giap", "#9E9E9E")),
    )


def _arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    _seg(ctx, sh, e, 7, shade(col, 0.82))
    _seg(ctx, e, h, 6, col)
    _seg(ctx, (sh[0] + 1.2, sh[1] + 1), (e[0] + 1.2, e[1] + 1), 2, shade(col, 0.6), outline=False)
    _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
    return h, a[0] + a[1]


def _leg(ctx, hip, lg, col):
    k = _pt(hip, lg[0], 25)
    f = _pt(k, lg[0] - lg[1], 24)
    _seg(ctx, hip, k, 9, col)
    _seg(ctx, k, f, 8, shade(col, 0.9))
    _seg(ctx, (hip[0] + 2.5, hip[1] + 1), (k[0] + 2.5, k[1]), 2.5, shade(col, 0.6), outline=False)
    _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)], BOOT, lw=1)


def _sword(ctx, hand, ang, trim):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    g = (-d[1], d[0])
    tip = (hand[0] + d[0] * 46, hand[1] + d[1] * 46)
    pommel = (hand[0] - d[0] * 8, hand[1] - d[1] * 8)
    _seg(ctx, pommel, hand, 2.6, HILT)
    _seg(ctx, (hand[0] + g[0] * 6, hand[1] + g[1] * 6), (hand[0] - g[0] * 6, hand[1] - g[1] * 6), 2.2, trim)
    _seg(ctx, hand, tip, 3.2, IRON)
    _seg(ctx, (hand[0] + d[0] * 3, hand[1] + d[1] * 3), (tip[0] - d[0] * 2, tip[1] - d[1] * 2), 0.8,
         WHITE, outline=False)
    _circle(ctx, pommel[0], pommel[1], 2.0, trim, outline=False)


def _armor_plate(ctx, pts, c):
    _poly(ctx, pts, c["armor"], lw=1.5)
    r1 = mix(pts[1], pts[0], 0.45)
    r2 = mix(pts[2], pts[3], 0.45)
    _poly(ctx, [pts[1], pts[2], r2, r1], shade(c["armor"], 0.62), outline=False)
    for i in range(1, 3):
        t = i / 3
        _seg(ctx, mix(pts[0], pts[3], t), mix(pts[1], pts[2], t), 1, shade(c["armor"], 0.6), outline=False)
    l1 = mix(pts[0], pts[1], 0.25)
    l2 = mix(pts[3], pts[2], 0.25)
    _seg(ctx, l1, l2, 1.8, mix(c["armor"], WHITE, 0.55), outline=False)
    _seg(ctx, pts[0], pts[3], 1.2, c["trim"], outline=False)
    _seg(ctx, pts[1], pts[2], 1.2, c["trim"], outline=False)


def _helmet(ctx, c):
    m = c["metal"]
    cy = -8.5
    ctx.arc(0, cy, 10.0, math.pi, TAU)
    ctx.close_path()
    ctx.set_source_rgb(*m)
    ctx.fill_preserve()
    ctx.set_line_width(2)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke()
    # mặt tối bên phải (đổ khối)
    ctx.arc(0, cy, 9.0, -1.0, 0.0)
    ctx.arc_negative(0, cy, 4.0, 0.0, -1.0)
    ctx.close_path()
    ctx.set_source_rgb(*shade(m, 0.72))
    ctx.fill()
    ctx.arc(0, cy, 6.8, math.pi * 1.12, math.pi * 1.45)
    ctx.set_line_width(1.3)
    ctx.set_source_rgb(*mix(m, WHITE, 0.6))
    ctx.stroke()
    _poly(ctx, [(-9.8, cy), (-11.6, cy + 6), (-7.6, cy + 6.4), (-7.6, cy)], shade(m, 0.72), lw=1.2)
    _seg(ctx, (-10.0, cy - 0.2), (10.0, cy - 0.2), 2.4, c["trim"], outline=False)
    _seg(ctx, (0, cy - 10), (3.0, cy - 15), 1.5, c["trim"], outline=False)
    _circle(ctx, 3.0, cy - 15.5, 1.7, c["trim"], outline=False)


def _eye(ctx, ex, ey, o, skin):
    """Mắt phượng dài, mí trên dày, bọng mắt nhẹ."""
    hh = 1.1 + 1.5 * o
    ctx.move_to(ex - 2.6, ey + 0.3)
    ctx.curve_to(ex - 1.2, ey - hh, ex + 1.2, ey - hh, ex + 2.6, ey - 0.2)
    ctx.curve_to(ex + 1.2, ey + 0.9, ex - 1.2, ey + 0.9, ex - 2.6, ey + 0.3)
    ctx.set_source_rgb(*WHITE)
    ctx.fill()
    _circle(ctx, ex + 0.7, ey - 0.2, 0.9 + 0.5 * o, DARK, outline=False)
    _circle(ctx, ex + 1.0, ey - 0.6, 0.35, WHITE, outline=False)
    ctx.move_to(ex - 2.8, ey + 0.4)
    ctx.curve_to(ex - 1.2, ey - hh - 0.4, ex + 1.2, ey - hh - 0.4, ex + 2.8, ey - 0.3)
    ctx.set_line_width(1.2)
    ctx.set_source_rgb(*BROW)
    ctx.stroke()
    _seg(ctx, (ex - 1.8, ey + 1.5), (ex + 1.8, ey + 1.6), 0.6, shade(skin, 0.6), outline=False)


def _mouth(ctx, vis, e):
    mx, my = 5.4, 5.0
    if vis == "F":
        _poly(ctx, [(mx - 2.6, my - 1.0), (mx + 2.6, my - 1.0), (mx + 2.6, my + 0.7), (mx - 2.6, my + 0.7)],
              TEETH, outline=False)
        _poly(ctx, [(mx - 2.8, my + 0.7), (mx + 2.6, my + 0.7), (mx + 1.8, my + 2.4), (mx - 1.6, my + 2.4)],
              LIP, lw=0.8)
        return
    w, h, dx = MOUTH.get(vis, MOUTH["X"])
    h *= e["mo"]
    cl = -e["curve"] * 0.7
    if h < 0.3:
        ctx.move_to(mx - w, my + cl)
        ctx.curve_to(mx - w * 0.3, my + 0.6, mx + w * 0.3, my + 0.6, mx + w, my + cl)
        ctx.set_line_width(1.5)
        ctx.set_source_rgb(*LIP_DK)
        ctx.stroke()
        return
    cx = mx + dx
    ctx.save()
    ctx.translate(cx, my + cl * 0.3)
    ctx.scale(w, h)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgb(*MOUTH_IN)
    ctx.fill_preserve()
    ctx.set_line_width(1.1)
    ctx.set_source_rgb(*LIP)
    ctx.stroke()
    if h > 1.2 and vis in ("A", "E", "I"):
        _poly(ctx, [(cx - w * 0.7, my - h * 0.7 + cl * 0.3), (cx + w * 0.7, my - h * 0.7 + cl * 0.3),
                    (cx + w * 0.6, my - h * 0.2 + cl * 0.3), (cx - w * 0.6, my - h * 0.2 + cl * 0.3)],
              TEETH, outline=False)
    if vis == "A":
        _seg(ctx, (cx - 1.2, my + h * 0.55), (cx + 1.2, my + h * 0.55), 1.0, (0.75, 0.30, 0.30), outline=False)


def _face(ctx, c, e, vis):
    skin = c["skin"]
    dark = shade(skin, 0.72)
    _circle(ctx, -9.6, 1.2, 2.3, shade(skin, 0.9), lw=1.2)
    _circle(ctx, 0, 0, 10, dark, lw=1.8)
    _circle(ctx, -0.9, -0.9, 9.0, skin, outline=False)
    _circle(ctx, 7.8, 3.0, 2.6, mix(skin, dark, 0.5), outline=False)
    ctx.arc(0, 0, 8.6, math.pi * 1.08, math.pi * 1.45)
    ctx.set_line_width(1.0)
    ctx.set_source_rgb(*mix(skin, WHITE, 0.45))
    ctx.stroke()
    _seg(ctx, (2.0, 7.4), (7.0, 7.6), 1.0, dark, outline=False)    # cằm nhọn đổ bóng
    eyes = ((1.5, -1.8), (6.0, -1.6))
    for ex, ey in eyes:
        _eye(ctx, ex, ey, e["eye"], skin)
    by = -4.8 + e["lift"]
    t = e["tilt"]
    for ex, _ in eyes:
        _seg(ctx, (ex + 2.2, by + t), (ex - 2.8, by - t * 0.5), 2.0, BROW, outline=False)
    # mũi: sống + cánh mũi
    _seg(ctx, (7.4, -0.8), (8.8, 2.2), 1.0, dark, outline=False)
    ctx.move_to(8.9, 2.2)
    ctx.curve_to(8.6, 3.4, 7.2, 3.4, 6.9, 2.6)
    ctx.set_line_width(1.1)
    ctx.set_source_rgb(*dark)
    ctx.stroke()
    _circle(ctx, 7.6, 2.5, 0.5, shade(skin, 0.45), outline=False)
    if e["curve"] < -0.9:
        _seg(ctx, (7.2, 3.8), (7.9, 6.4), 0.8, dark, outline=False)
    _mouth(ctx, vis, e)


def _head(ctx, c, e, vis):
    _face(ctx, c, e, vis)
    _helmet(ctx, c)


def _full(ctx, c, anim, ph, e, vis):
    p = pose(anim, ph, "slash")
    down = bool(p["rot"])
    ctx.save()
    ctx.translate(-14 if down else 0, 1.5)
    ctx.scale(60 if down else 44, 6)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.2 if anim == "dead" else 0.28)
    ctx.fill()

    ctx.save()
    if down:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    lean = p["lean"]
    hip = (0, -50 - p["bob"])
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    lr = math.radians(lean)
    n = (math.cos(lr), math.sin(lr))

    _poly(ctx, [(sh[0] - 4, sh[1] - 2), (sh[0] + 4, sh[1]), (hip[0] - 14, hip[1] + 38),
                (hip[0] - 36, hip[1] + 30)], shade(c["cloak"], 0.6))
    _poly(ctx, [(sh[0] - 3, sh[1]), (sh[0] + 2, sh[1] + 1), (hip[0] - 18, hip[1] + 30),
                (hip[0] - 30, hip[1] + 26)], c["cloak"], lw=1)

    hB, aB = _arm(ctx, sh, p["armB"], shade(c["cloth"], 0.7), shade(c["skin"], 0.75))
    _sword(ctx, hB, aB, c["trim"])
    _leg(ctx, hip, p["legB"], shade(c["cloth"], 0.45))

    _poly(ctx, [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
                (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])], shade(c["cloth"], 0.8))
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _armor_plate(ctx, vest, c)
    skirt = [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
             (hip[0] - 15, hip[1] + 16)]
    _poly(ctx, skirt, shade(c["cloth"], 0.9), lw=1.5)
    _poly(ctx, [(hip[0] + 4, hip[1] - 2), skirt[1], skirt[2], (hip[0] + 5, hip[1] + 16)],
          shade(c["cloth"], 0.62), outline=False)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3.5, c["cloak"], outline=False)
    _seg(ctx, (hip[0] - 12, hip[1] + 1.5), (hip[0] + 12, hip[1] + 1.5), 1.0, shade(c["cloak"], 0.6), outline=False)

    _leg(ctx, hip, p["legF"], shade(c["cloth"], 0.55))

    _seg(ctx, head, sh, 5, shade(c["skin"], 0.8), outline=False)
    ctx.save()
    ctx.translate(head[0], head[1])
    ctx.scale(1.12, 1.12)
    _head(ctx, c, e, vis)
    ctx.restore()

    _arm(ctx, sh, p["armF"], c["cloth"], c["skin"])
    ctx.restore()


def _bust(ctx, c, e, vis):
    ctx.scale(2.5, 2.5)
    _poly(ctx, [(-24, -14), (24, -14), (29, 30), (-29, 30)], shade(c["cloak"], 0.6), lw=1.5)
    _poly(ctx, [(-19, -8), (19, -8), (21, 30), (-21, 30)], c["cloth"], lw=1.5)
    _armor_plate(ctx, [(-15, -10), (15, -10), (13, 18), (-13, 18)], c)
    _circle(ctx, -18, -10, 5.5, c["armor"], lw=1.5)
    _circle(ctx, 18, -10, 5.5, shade(c["armor"], 0.7), lw=1.5)
    _seg(ctx, (-18, -10), (-15, -10), 1.2, c["trim"], outline=False)
    _seg(ctx, (18, -10), (15, -10), 1.2, c["trim"], outline=False)
    _seg(ctx, (0, -12), (0, -7), 6, shade(c["skin"], 0.8), outline=False)
    _seg(ctx, (-21, 26), (21, 26), 3.5, c["cloak"], outline=False)
    ctx.save()
    ctx.translate(0, -20)
    _head(ctx, c, e, vis)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full" | "bust"; anim: idle|walk|run|attack|die|dead; expr: xem EXPR; mouth: X|A|E|I|O|U|F."""
    c = _colors(kit or {})
    e = EXPR.get(expr, EXPR["neutral"])
    vis = mouth if (mouth in MOUTH or mouth == "F") else "X"
    ph = float(ph) % 1.0
    ctx.save()
    try:
        if view == "bust":
            _bust(ctx, c, e, vis)
        else:
            _full(ctx, c, anim, ph, e, vis)
    finally:
        ctx.restore()
