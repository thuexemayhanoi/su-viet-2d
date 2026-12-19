# -*- coding: utf-8 -*-
"""NV169 - Võ Văn Dũng, Đô đốc Tây Sơn (1784–1785).
Giáp đỏ đen, khăn đỏ, cầm giáo, đứng trên thuyền. Vẽ bằng cairo, kiểu cắt giấy.
Ánh sáng từ trên-trái: mảng sáng bên trái, mảng tối đổ bên phải, bóng dưới chân."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV169", "ten": "Võ Văn Dũng", "height": 1.0}

TAU = math.tau
BLACK = (0.13, 0.12, 0.12)
HAIR = (0.08, 0.06, 0.05)
TEETH = (0.96, 0.94, 0.88)
MOUTH_IN = (0.30, 0.09, 0.08)
WOOD = (0.42, 0.28, 0.15)
IRON = (0.80, 0.80, 0.82)
RED_DARK = (0.48, 0.14, 0.11)

EYE_H = {"neutral": 0.085, "angry": 0.055, "determined": 0.045, "sad": 0.07,
         "shout": 0.13, "smile": 0.03, "fear": 0.15}
# (lệch đầu lông mày trong, ngoài) theo r; âm = cao lên
BROW = {"neutral": (0.0, 0.0), "angry": (0.22, -0.10), "determined": (0.08, 0.02),
        "sad": (-0.20, 0.02), "shout": (-0.16, -0.16), "smile": (-0.05, -0.06),
        "fear": (-0.20, -0.18)}
VIS = {"A": (0.16, 0.17), "E": (0.20, 0.09), "I": (0.24, 0.04), "O": (0.10, 0.12), "U": (0.07, 0.07)}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _mv(p, d, s):
    return (p[0] + d[0] * s, p[1] + d[1] * s)


def _ell(ctx, x, y, rx, ry, rgb, a=1.0, outline=False, lw=1.2):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _kit(kit):
    k = dict(kit or {})
    return {
        "cloth": hex2rgb(k.get("mau_ao", "#C62828")),
        "armor": hex2rgb(k.get("mau_giap", "#212121")),
        "trim": hex2rgb(k.get("mau_vien", "#FFEB3B")),
        "skin": hex2rgb(k.get("mau_da", "#B07A4F")),
        "flag": hex2rgb(k.get("mau_co", "#C62828")),
        "sash": RED_DARK,
    }


# ---------------------------------------------------------------- khuôn mặt
def _eye(ctx, x, y, r, expr):
    if expr == "smile":                      # mắt cười: vòng cung ∩
        ctx.set_line_width(max(1.2, 0.04 * r))
        ctx.set_line_cap(1)
        _c(ctx, BLACK)
        ctx.arc(x, y + 0.02 * r, 0.10 * r, math.pi * 1.15, math.pi * 1.85)
        ctx.stroke()
        return
    h = EYE_H.get(expr, EYE_H["neutral"])
    _ell(ctx, x, y, 0.09 * r, h * r, BLACK)
    _ell(ctx, x + 0.035 * r, y - h * 0.4 * r, 0.024 * r, 0.024 * r, (1, 1, 1), 0.85)
    if expr in ("angry", "determined", "sad"):   # mí mắt nặng
        _seg(ctx, (x - 0.11 * r, y - 0.02 * r - h * 0.6 * r), (x + 0.10 * r, y - 0.02 * r - h * 0.6 * r),
             max(1.2, 0.05 * r), HAIR, outline=False)


def _brow(ctx, ex, cy, r, expr):
    inn, out = BROW.get(expr, BROW["neutral"])
    w = max(1.8, 0.09 * r) * (1.3 if expr in ("determined", "angry") else 1.0)
    _seg(ctx, (ex - 0.14 * r, cy - 0.25 * r + inn * r), (ex + 0.13 * r, cy - 0.25 * r + out * r),
         w, HAIR, outline=False)


def _nose(ctx, cx, cy, r, skin):
    # sống mũi sáng bên trái, cánh mũi tối bên phải
    _seg(ctx, (cx + 0.30 * r, cy - 0.02 * r), (cx + 0.36 * r, cy + 0.22 * r),
         max(1.0, 0.04 * r), shade(skin, 0.7), outline=False)
    _poly(ctx, [(cx + 0.26 * r, cy + 0.24 * r), (cx + 0.36 * r, cy + 0.26 * r),
                (cx + 0.40 * r, cy + 0.22 * r), (cx + 0.28 * r, cy + 0.20 * r)], shade(skin, 0.55), outline=False)


def _mouth(ctx, mx, my, r, expr, mouth, skin):
    lip = mix(skin, (0.45, 0.18, 0.14), 0.5)
    if mouth in VIS:                          # khẩu hình tiếng Việt
        rx, ry = VIS[mouth]
        if mouth == "U":
            _ell(ctx, mx, my, rx * r * 1.35, ry * r * 1.35, lip, outline=True, lw=1.2)
            _ell(ctx, mx, my, rx * r, ry * r, MOUTH_IN)
            return
        _ell(ctx, mx, my, rx * r * 1.12, ry * r * 1.12, lip, outline=True, lw=1.2)
        _ell(ctx, mx, my, rx * r, ry * r, MOUTH_IN)
        if mouth in ("A", "E", "I"):
            _ell(ctx, mx, my - ry * r * 0.55, rx * r * 0.8, ry * r * 0.25, TEETH)
        return
    if mouth == "F":                          # răng trên chạm môi dưới
        _poly(ctx, [(mx - 0.13 * r, my - 0.06 * r), (mx + 0.13 * r, my - 0.06 * r),
                    (mx + 0.13 * r, my + 0.01 * r), (mx - 0.13 * r, my + 0.01 * r)], TEETH, lw=1.0)
        _ell(ctx, mx, my + 0.04 * r, 0.12 * r, 0.06 * r, lip, outline=True, lw=1.0)
        return
    if expr == "shout":
        _ell(ctx, mx, my, 0.14 * r, 0.18 * r, MOUTH_IN, outline=True, lw=1.2)
        return
    if expr == "fear":
        _ell(ctx, mx, my, 0.08 * r, 0.10 * r, MOUTH_IN, outline=True, lw=1.2)
        return
    ce, cc = {"smile": (-0.04, 0.08), "sad": (0.03, -0.06), "angry": (0.02, -0.02),
              "determined": (0.0, 0.0), "neutral": (0.0, 0.0)}.get(expr, (0.0, 0.0))
    ctx.set_line_width(max(1.6, 0.05 * r))
    ctx.set_line_cap(1)
    _c(ctx, BLACK)
    ctx.move_to(mx - 0.13 * r, my + ce * r)
    ctx.curve_to(mx - 0.05 * r, my + cc * r, mx + 0.05 * r, my + cc * r, mx + 0.13 * r, my + ce * r)
    ctx.stroke()


def _wrap(ctx, cx, cy, r, K):
    cloth, trim = K["cloth"], K["trim"]
    pts = []
    for i in range(13):
        a = math.pi + math.pi * i / 12
        pts.append((cx + 1.04 * r * math.cos(a), cy - 0.3 * r + 1.0 * r * math.sin(a)))
    # đuôi khăn bay ra phía sau (bên trái)
    _poly(ctx, [(cx - 0.8 * r, cy - 0.75 * r), (cx - 1.9 * r, cy - 0.6 * r),
                (cx - 2.05 * r, cy - 0.05 * r), (cx - 1.1 * r, cy - 0.4 * r)], shade(cloth, 0.8), lw=1.5)
    _poly(ctx, pts, cloth)
    _poly(ctx, [(cx - 0.9 * r, cy - 0.55 * r), (cx - 1.7 * r, cy - 0.25 * r),
                (cx - 1.5 * r, cy + 0.25 * r), (cx - 0.9 * r, cy - 0.2 * r)], cloth, lw=1.5)
    _seg(ctx, (cx - 0.98 * r, cy - 0.31 * r), (cx + 1.0 * r, cy - 0.31 * r),
         max(1.4, 0.09 * r), trim, outline=False)


def _head(ctx, cx, cy, r, K, expr, mouth):
    skin = K["skin"]
    # tóc đen phía sau đầu (dưới khăn)
    _ell(ctx, cx - 0.35 * r, cy - 0.45 * r, 0.55 * r, 0.42 * r, HAIR)
    ctx.save()
    ctx.arc(cx, cy, r, 0, TAU)
    ctx.clip()
    _c(ctx, shade(skin, 0.7))
    ctx.paint()
    ctx.arc(cx - 0.08 * r, cy - 0.06 * r, 0.98 * r, 0, TAU)
    _c(ctx, skin)
    ctx.fill()
    _ell(ctx, cx - 0.55 * r, cy + 0.05 * r, 0.25 * r, 0.6 * r, mix(skin, (1, 1, 0.9), 0.25), 0.7)  # ánh sáng má trái
    ctx.restore()
    ctx.arc(cx, cy, r, 0, TAU)
    ctx.set_line_width(2)
    _c(ctx, OUTLINE)
    ctx.stroke()
    _wrap(ctx, cx, cy, r, K)
    # tai bên phải
    _ell(ctx, cx + 0.92 * r, cy + 0.08 * r, 0.16 * r, 0.22 * r, shade(skin, 0.85), outline=True, lw=1.2)
    # râu dê và ria
    _poly(ctx, [(cx + 0.05 * r, cy + 0.46 * r), (cx + 0.62 * r, cy + 0.42 * r),
                (cx + 0.45 * r, cy + 0.92 * r), (cx + 0.2 * r, cy + 1.08 * r),
                (cx - 0.1 * r, cy + 0.8 * r)], HAIR, outline=False)
    _poly(ctx, [(cx + 0.2 * r, cy + 0.25 * r), (cx + 0.72 * r, cy + 0.2 * r),
                (cx + 0.66 * r, cy + 0.31 * r), (cx + 0.22 * r, cy + 0.34 * r)], HAIR, outline=False)
    _nose(ctx, cx, cy, r, skin)
    _eye(ctx, cx + 0.38 * r, cy - 0.12 * r, r, expr)
    _eye(ctx, cx + 0.06 * r, cy - 0.12 * r, r, expr)
    _brow(ctx, cx + 0.38 * r, cy, r, expr)
    _brow(ctx, cx + 0.06 * r, cy, r, expr)
    _mouth(ctx, cx + 0.36 * r, cy + 0.38 * r, r, expr, mouth, skin)


# ---------------------------------------------------------------- thân và tay
def _arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    _seg(ctx, sh, e, 7, col)
    _seg(ctx, e, h, 6, col)
    _circle(ctx, h[0], h[1], 3.4, skin, lw=1)
    return h, a[0] + a[1]


def _spear(ctx, hand, ang, K, flash=0.0):
    fa = math.radians(ang - 8)
    f = (math.sin(fa), math.cos(fa))
    n = (-f[1], f[0])
    back = _mv(hand, f, -40)
    tip = _mv(hand, f, 88)
    _seg(ctx, back, tip, 3, WOOD)
    head_base = _mv(tip, f, -2)
    _poly(ctx, [_mv(tip, f, 16), _mv(head_base, n, 4.5), _mv(head_base, n, -4.5)], IRON, lw=1.2)
    t = _mv(hand, f, 6)                       # tua đỏ viền vàng ở cán
    _poly(ctx, [_mv(t, n, 2.5), _mv(_mv(t, n, 9), f, -8), _mv(t, f, -6),
                _mv(_mv(t, n, -9), f, -8), _mv(t, n, -2.5)], K["flag"], lw=1)
    _seg(ctx, _mv(t, f, -2), _mv(t, f, -6), 2, K["trim"], outline=False)


def _torso(ctx, K, hip, sh, lean):
    cloth, armor, trim = K["cloth"], K["armor"], K["trim"]
    rad = math.radians(lean)
    n = (math.cos(rad), math.sin(rad))
    perp = (-n[1], n[0])
    _poly(ctx, [(hip[0] - 12 * n[0], hip[1] - 12 * n[1]), (hip[0] + 12 * n[0], hip[1] + 12 * n[1]),
                (sh[0] + 10 * n[0], sh[1] + 10 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])], cloth)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * perp[0], mid[1] - 10 * n[1] - 4 * perp[1]),
            (mid[0] + 10 * n[0] - 4 * perp[0], mid[1] + 10 * n[1] - 4 * perp[1]),
            (sh[0] + 9 * n[0] + 2 * perp[0], sh[1] + 9 * n[1] + 2 * perp[1]),
            (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, armor, lw=1.5)
    lam = mix(armor, (0.55, 0.5, 0.45), 0.3)
    for i in range(1, 3):
        t = i / 3
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1.2, lam, outline=False)
    # ánh sáng từ trái
    _poly(ctx, [vest[3], vest[0], mix(vest[0], vest[1], 0.4), mix(vest[3], vest[2], 0.4)],
          mix(armor, (1, 0.9, 0.85), 0.18), outline=False)
    # mảng tối bên phải
    ctx.save()
    ctx.move_to(*mix(vest[0], vest[1], 0.6))
    ctx.line_to(*vest[1]); ctx.line_to(*vest[2])
    ctx.line_to(*mix(vest[3], vest[2], 0.6))
    ctx.close_path()
    ctx.set_source_rgba(0, 0, 0, 0.25)
    ctx.fill()
    ctx.restore()
    _seg(ctx, (sh[0] - 9 * n[0], sh[1] - 9 * n[1]), (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), 2, trim, outline=False)
    _seg(ctx, (hip[0] - 12 * n[0], hip[1] - 2), (hip[0] + 12 * n[0], hip[1] - 2), 4, K["sash"])
    _circle(ctx, hip[0], hip[1] - 2, 2.5, trim, lw=0.8)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2),
                (hip[0] + 15, hip[1] + 16), (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.55), lw=1.5)


def _leg(ctx, hip, lg, col, sit):
    if sit:
        k = (hip[0] + 20, hip[1])
        f = (hip[0] + 26, hip[1] + 22)
    else:
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
    _seg(ctx, hip, k, 9, col)
    _seg(ctx, k, f, 8, col)
    _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
          (0.15, 0.10, 0.07), lw=1)


def _ground(ctx, alpha):
    # bóng đổ dưới chân lệch về phải (ánh sáng từ trên-trái)
    ctx.save()
    ctx.translate(14, 0)
    ctx.scale(60, 7)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, (0, 0, 0), 0.30 * alpha)
    ctx.fill()


# ---------------------------------------------------------------- bust
def _bust(ctx, K, ph, expr, mouth):
    s = math.sin(TAU * ph)
    ctx.save()
    ctx.translate(0, 1.5 * s)
    armor, cloth, trim = K["armor"], K["cloth"], K["trim"]
    _poly(ctx, [(-52, 8), (52, 8), (44, -36), (-44, -36)], cloth)
    _poly(ctx, [(-40, 6), (40, 6), (36, -30), (-36, -30)], armor, lw=2)
    for y in (-20, -8):
        _seg(ctx, (-36, y), (36, y), 1.4, mix(armor, (0.6, 0.55, 0.5), 0.3), outline=False)
    _poly(ctx, [(-40, 6), (-40, -30), (-30, -30), (-22, 6)], mix(armor, (1, 0.9, 0.85), 0.16), outline=False)
    # bóng đầu hắt xuống ngực bên phải
    _poly(ctx, [(4, -30), (30, -30), (30, 6), (14, 6)], (0, 0, 0), outline=False)
    ctx.save()
    _poly(ctx, [(4, -30), (30, -30), (30, 6), (14, 6)], (0, 0, 0), outline=False)
    ctx.restore()
    _seg(ctx, (-36, -29), (36, -29), 3, trim, outline=False)
    _poly(ctx, [(-14, -36), (14, -36), (0, -20)], cloth, lw=1.5)
    _poly(ctx, [(-12, -44), (12, -44), (12, -30), (-12, -30)], shade(K["skin"], 0.8), lw=1.5)
    _circle(ctx, -46, -34, 16, armor, lw=2)
    _circle(ctx, 46, -34, 16, armor, lw=2)
    _seg(ctx, (-54, -40), (-38, -26), 2.5, trim, outline=False)
    _seg(ctx, (38, -26), (54, -40), 2.5, trim, outline=False)
    _head(ctx, 2, -74, 29, K, expr, mouth)
    ctx.restore()


# ---------------------------------------------------------------- toàn thân
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    K = _kit(kit)
    if expr not in EYE_H:
        expr = "neutral"
    if view == "bust":
        _bust(ctx, K, ph, expr, mouth)
        return
    p = pose(anim, ph, "thrust")
    ctx.save()
    _ground(ctx, 0.4 if anim == "dead" else 1.0)
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    sit = p["sit"]
    hip = (0, -28) if sit else (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    pants = shade(K["cloth"], 0.45)

    hB, aB = _arm(ctx, sh, p["armB"], shade(K["cloth"], 0.75), K["skin"])
    _leg(ctx, hip, p["legB"], shade(pants, 0.85), sit)
    _torso(ctx, K, hip, sh, lean)
    _leg(ctx, hip, p["legF"], pants, sit)
    _head(ctx, head[0], head[1], 11, K, expr, mouth)
    hF, aF = _arm(ctx, sh, p["armF"], K["cloth"], K["skin"])
    _spear(ctx, hF, aF, K, p["flash"])
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    _circle(ctx, sh[0] + 6 * n[0], sh[1] - 3, 5.5, K["armor"], lw=1.5)
    ctx.restore()
