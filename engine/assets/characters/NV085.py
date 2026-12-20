# -*- coding: utf-8 -*-
"""NV085 - Vương An Thạch (Tống, 1075), tể tướng cải cách.
Vẽ bằng pycairo theo kiểu cắt giấy 2D. Chỉ dùng math và cairo (qua engine.rig)."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV085", "ten": "Vương An Thạch", "height": 1.0}

TAU = math.tau
INK = (0.08, 0.06, 0.05)
SLATE = hex2rgb("#5D6D7E")
BEARD = (0.62, 0.60, 0.58)
PAPER = (0.93, 0.89, 0.78)
WOOD = (0.42, 0.28, 0.16)
VIS = "XAEIOUF"

EYE_H = {"neutral": 1.1, "angry": 0.6, "determined": 0.75, "sad": 0.9,
         "shout": 1.5, "smile": 0.35, "fear": 1.8}
BROW = {"neutral": (-4.4, -4.6), "angry": (-1.8, -6.6), "determined": (-3.0, -5.4),
        "sad": (-6.4, -3.0), "shout": (-3.6, -7.0), "smile": (-5.0, -5.4), "fear": (-6.8, -6.0)}
MOUTH_CORNER = {"neutral": 0.0, "angry": -0.8, "determined": -0.3, "sad": -1.3,
                "shout": 0.0, "smile": 1.3, "fear": -0.5}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    ctx.fill()


def _kit(kit):
    def g(k, d):
        return hex2rgb(kit.get(k) or d)
    return {"robe": g("mau_ao", "#5A3E33"), "armor": g("mau_giap", "#4E342E"),
            "trim": g("mau_vien", "#FFC107"), "skin": g("mau_da", "#D9B38C"),
            "cap": g("mau_co", "#4E342E")}


# ---------------------------------------------------------------- tư thế
def _pose(anim, ph):
    s = math.sin(TAU * ph)
    c = math.cos(TAU * ph)
    p = dict(bob=0.0, lean=0.0, legA=0.0, legB=0.0, liftA=0.0, liftB=0.0, hem=0.0,
             armF=(14.0, 24.0), armB=(26.0, 40.0), rot=0.0, shout=0.0, drop=0.0, step=0.0)
    if anim == "idle":
        p["bob"] = 0.8 * s
    elif anim in ("walk", "run"):
        amp = 22 if anim == "walk" else 34
        lift = 4 if anim == "walk" else 9
        p["legA"] = amp * s
        p["legB"] = -amp * s
        p["liftA"] = lift * max(0.0, -c)
        p["liftB"] = lift * max(0.0, c)
        p["bob"] = 1.8 * abs(s) * (1.5 if anim == "run" else 1.0)
        p["lean"] = 3 if anim == "walk" else 9
        p["hem"] = 3.5 * s
        p["step"] = 1.0
        sw = (12 if anim == "walk" else 26) * s
        p["armF"] = (10 - sw, 30)
        p["armB"] = (14 + sw, 36)
    elif anim == "attack":
        k = math.sin(math.pi * min(1.0, ph / 0.6)) if ph < 0.6 else 0.0
        p["lean"] = 8 + 14 * k
        p["legA"] = 24
        p["legB"] = -22
        p["liftB"] = 2 * k
        p["armF"] = (44 + 62 * k, 40 - 26 * k)
        p["armB"] = (26 + 10 * k, 40)
        p["shout"] = k
    elif anim == "die":
        t = min(1.0, ph * 1.2)
        p["rot"] = -86 * t
        p["armF"] = (60 + 60 * t, 30)
        p["armB"] = (80, 20)
    elif anim == "dead":
        p["rot"] = -86
        p["armF"] = (120, 30)
        p["armB"] = (90, 10)
    return p


# ---------------------------------------------------------------- mặt
def _mouth(ctx, vis, expr, skin):
    mx, my = 4.9, 4.6
    lip = shade(skin, 0.62)
    corner = MOUTH_CORNER.get(expr, 0.0)
    ctx.save()
    ctx.translate(mx, my)
    ctx.scale(1.6, 1.6)
    ctx.translate(-mx, -my)
    tongue = (0.70, 0.28, 0.24)
    if vis == "X":
        _seg(ctx, (mx - 2.0, my), (mx + 2.0, my + corner * 0.5), 0.9, INK, outline=False)
        _seg(ctx, (mx - 2.0, my), (mx - 2.9, my + corner), 0.8, INK, outline=False)
        _seg(ctx, (mx + 2.0, my + corner * 0.5), (mx + 2.9, my + corner * 1.2), 0.8, INK, outline=False)
    elif vis == "A":
        rx, ry = (2.5, 3.4) if expr == "shout" else (2.0, 2.8)
        _ell(ctx, mx + 0.3, my + 0.3, rx + 0.5, ry + 0.4, lip)
        _ell(ctx, mx + 0.3, my + 0.3, rx, ry, INK)
        _ell(ctx, mx + 0.3, my + ry - 0.6, rx * 0.65, 0.9, tongue)
    elif vis == "E":
        _ell(ctx, mx, my + 0.2, 3.4, 1.9, lip)
        _ell(ctx, mx, my + 0.2, 3.0, 1.4, INK)
        _poly(ctx, [(mx - 2.6, my - 0.6), (mx + 2.6, my - 0.6), (mx + 2.4, my + 0.1), (mx - 2.4, my + 0.1)],
              (0.97, 0.95, 0.9), outline=False)
    elif vis == "I":
        _ell(ctx, mx, my, 3.5, 1.4, lip)
        _ell(ctx, mx, my, 3.1, 0.9, INK)
        _seg(ctx, (mx - 2.6, my - 0.35), (mx + 2.6, my - 0.35), 0.7, PAPER, outline=False)
    elif vis == "O":
        _ell(ctx, mx + 0.2, my + 0.2, 2.3, 2.5, lip)
        _ell(ctx, mx + 0.2, my + 0.2, 1.6, 1.8, INK)
        _ell(ctx, mx + 0.2, my + 0.8, 0.9, 0.6, tongue)
    elif vis == "U":
        _ell(ctx, mx + 0.9, my + 0.2, 1.9, 1.9, lip)
        _ell(ctx, mx + 0.9, my + 0.2, 0.8, 0.8, INK)
        _seg(ctx, (mx - 1.2, my - 0.2), (mx + 3.0, my - 0.2), 0.4, shade(lip, 0.7), outline=False)
    elif vis == "F":
        _ell(ctx, mx, my + 0.9, 2.5, 1.0, lip)
        _poly(ctx, [(mx - 2.0, my - 1.0), (mx + 2.2, my - 1.0), (mx + 2.2, my + 0.5), (mx - 2.0, my + 0.5)],
              (0.97, 0.95, 0.9), lw=0.5)
        _seg(ctx, (mx - 2.0, my + 0.5), (mx + 2.2, my + 0.5), 0.6, INK, outline=False)
    if vis in ("E", "I", "A") and corner:
        _seg(ctx, (mx - 3.2, my), (mx - 3.9, my + corner), 0.7, INK, outline=False)
    ctx.restore()


def _head(ctx, cx, cy, k, pal, expr, mouth):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(k, k)
    skin = pal["skin"]
    _circle(ctx, -1.8, 0.8, 2.0, shade(skin, 0.8), outline=False)
    _circle(ctx, 0, 0, 10, shade(skin, 0.78), outline=False)
    _circle(ctx, -0.8, -0.8, 8.9, skin, outline=False)
    _ell(ctx, 4.8, 1.0, 2.6, 5.0, shade(skin, 0.84), 0.8)
    _ell(ctx, -3.0, -4.0, 2.6, 1.6, mix(skin, (1, 1, 1), 0.25), 0.55)
    _ell(ctx, 0, -6.6, 9.0, 2.2, shade(skin, 0.6), 0.55)               # bóng mũ đổ lên trán
    if expr == "smile":
        _ell(ctx, 2.0, 3.4, 1.6, 0.9, (0.85, 0.45, 0.4), 0.45)         # má hồng
    ctx.arc(0, 0, 10, 0, TAU)
    _c(ctx, INK)
    ctx.set_line_width(1.0)
    ctx.stroke()
    beard = [(2.4, 5.6), (6.6, 6.2), (6.0, 11.0), (4.6, 14.4), (3.0, 12.0)]
    _poly(ctx, beard, BEARD, lw=0.8)
    _poly(ctx, [(4.6, 7.0), (6.3, 7.0), (6.0, 11.0), (4.9, 13.6)], shade(BEARD, 0.8), outline=False)
    _seg(ctx, (4.2, 8.6), (4.4, 12.6), 0.5, shade(BEARD, 0.6), outline=False)
    eh = EYE_H.get(expr, 1.1)
    for ex in (3.0, 6.4):
        _ell(ctx, ex, -1.8, 1.3, eh, (0.97, 0.95, 0.9))
        _ell(ctx, ex + 0.25, -1.8, 0.9, min(eh, 1.25), INK)
        if expr in ("angry", "determined"):
            _seg(ctx, (ex - 1.7, -3.0), (ex + 1.7, -2.1), 1.2, INK, outline=False)
        elif expr == "sad":
            _seg(ctx, (ex - 1.6, -2.4), (ex + 1.6, -3.0), 0.9, shade(skin, 0.55), outline=False)
        elif expr == "smile":
            _seg(ctx, (ex - 1.4, -1.6), (ex + 1.4, -1.6), 0.6, INK, outline=False)
    bi, bo = BROW.get(expr, BROW["neutral"])
    bw = 2.0 if expr in ("determined", "angry", "shout") else 1.5
    _seg(ctx, (1.8, bi), (8.0, bo), bw, INK, outline=False)
    if expr in ("angry", "shout", "fear", "determined"):
        _seg(ctx, (3.6, -6.0), (4.2, -4.6), 0.6, shade(skin, 0.6), outline=False)
    if expr == "sad":
        _ell(ctx, 6.6, 0.6, 0.6, 1.0, (0.55, 0.75, 0.9), 0.9)           # giọt lệ
    if expr == "fear":
        _ell(ctx, -3.5, -4.5, 0.8, 1.3, (0.6, 0.8, 0.95), 0.9)          # giọt mồ hôi
    _seg(ctx, (4.4, -0.8), (6.0, 2.0), 0.8, shade(skin, 0.7), outline=False)
    _circle(ctx, 5.8, 2.1, 0.5, shade(skin, 0.6), outline=False)
    _seg(ctx, (3.4, 3.0), (3.6, 5.2), 0.6, shade(skin, 0.7), outline=False)
    _mouth(ctx, mouth, expr, skin)
    cap = (0.12, 0.10, 0.09)
    _poly(ctx, [(-8, -6.5), (-21, -9.5), (-23, -7.2), (-8, -5.2)], cap, outline=False)
    _poly(ctx, [(8, -6.5), (21, -9.5), (23, -7.2), (8, -5.2)], cap, outline=False)
    _seg(ctx, (-21.5, -8.6), (-8, -5.6), 0.8, pal["trim"], outline=False)
    _seg(ctx, (21.5, -8.6), (8, -5.6), 0.8, pal["trim"], outline=False)
    ctx.arc(0, -7, 8.4, math.pi, TAU)
    ctx.close_path()
    _c(ctx, cap)
    ctx.fill()
    _ell(ctx, -3.5, -12.5, 3.0, 1.2, (0.4, 0.36, 0.32), 0.7)           # ánh sáng trên mũ
    _poly(ctx, [(-8.6, -7.6), (8.6, -7.6), (8.6, -6.0), (-8.6, -6.0)], pal["cap"], outline=False)
    _seg(ctx, (-8.4, -6.0), (8.4, -6.0), 0.7, pal["trim"], outline=False)
    ctx.restore()


# ---------------------------------------------------------------- tay, tay áo, cuộn
def _arm(ctx, sh, a, col, skin, w=6.5):
    e = _pt(sh, a[0], 14)
    h = _pt(e, a[0] + a[1], 13)
    _seg(ctx, sh, e, w + 1.5, col)
    _seg(ctx, e, h, w, col)
    _circle(ctx, h[0], h[1], 2.8, skin, lw=1)
    return h, a[0] + a[1], e


def _sleeve(ctx, sh, e, h, col):
    def perp(p, q):
        dx, dy = q[0] - p[0], q[1] - p[1]
        L = math.hypot(dx, dy) or 1.0
        return (-dy / L, dx / L)
    n1 = perp(sh, e)
    n2 = perp(e, h)
    pts = [(sh[0] + n1[0] * 4.5, sh[1] + n1[1] * 4.5), (e[0] + n1[0] * 6, e[1] + n1[1] * 6),
           (h[0] + n2[0] * 8, h[1] + n2[1] * 8), (h[0] - n2[0] * 6, h[1] - n2[1] * 6),
           (e[0] - n1[0] * 6, e[1] - n1[1] * 6), (sh[0] - n1[0] * 4.5, sh[1] - n1[1] * 4.5)]
    _poly(ctx, pts, col, lw=1.4)
    _seg(ctx, (h[0] + n2[0] * 7, h[1] + n2[1] * 7), (h[0] - n2[0] * 5, h[1] - n2[1] * 5), 1.2,
         shade(col, 0.6), outline=False)


def _scroll(ctx, hand, trim):
    x0, y0 = hand[0] - 11, hand[1] - 3
    x1, y1 = hand[0] + 9, hand[1] + 2
    _poly(ctx, [(x0, y0 - 3), (x1, y1 - 3), (x1, y1 + 3), (x0, y0 + 3)], PAPER, lw=1.0)
    _seg(ctx, (x0 - 1, y0), (x0 - 1, y0 - 0.1), 6.0, WOOD)
    _seg(ctx, (x1 + 1, y1), (x1 + 1, y1), 6.0, WOOD)
    _seg(ctx, (x0 + 4, y0 - 2), (x0 + 4, y0 + 2), 1.4, trim, outline=False)
    _seg(ctx, (hand[0] - 4, hand[1] - 4), (hand[0] - 4, hand[1] + 4), 0.5, shade(PAPER, 0.6), outline=False)


def _brush(ctx, hand, ang, shout):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    tip = (hand[0] + d[0] * 32, hand[1] + d[1] * 32)
    _seg(ctx, hand, tip, 1.8, WOOD, outline=False)
    _seg(ctx, (hand[0] + d[0] * 22, hand[1] + d[1] * 22), tip, 2.8, INK, outline=False)
    _circle(ctx, tip[0], tip[1], 1.8, INK, outline=False)
    if shout > 0.4:
        _seg(ctx, (tip[0] + 1, tip[1] + 1), (tip[0] + 7, tip[1] + 4), 0.8, INK, outline=False)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, pal, anim, ph, expr, mouth):
    p = _pose(anim, ph)
    robe, skin, trim = pal["robe"], pal["skin"], pal["trim"]
    dark = shade(robe, 0.72)
    ctx.save()
    if p["rot"]:
        ctx.translate(0, -9)             # xoay quanh gót chân, lưng chạm đất
        ctx.rotate(math.radians(p["rot"]))
        ctx.translate(0, 9)
    hip = (0.0, -44 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 34)
    head = _pt(sh, 180 + lean, 14)

    def shoe(x, y, col):
        _poly(ctx, [(x - 4, y - 3), (x + 7, y - 3), (x + 8, y + 1), (x - 4, y + 1)], col, lw=1)

    def leg(off, lift, col):
        # chân thấp thoáng dưới gấu áo khi bước
        if p["step"]:
            top = (hip[0], -12)
            ft = (off * 0.9 - 1, -2 - lift)
            _seg(ctx, top, ft, 6, col)

    hB, aB, eB = _arm(ctx, sh, p["armB"], dark, skin)
    _sleeve(ctx, sh, eB, hB, shade(robe, 0.6))
    leg(p["legB"], p["liftB"], shade(INK, 1.4))
    shoe(p["legB"] * 0.9 - 2, -2 - p["liftB"], INK)
    hs = p["hem"]
    body = [(sh[0] - 9, sh[1]), (sh[0] + 9, sh[1]), (hip[0] + 12, hip[1] + 10),
            (hip[0] + 17, -3 + hs), (hip[0] - 17, -3 - hs), (hip[0] - 12, hip[1] + 10)]
    _poly(ctx, body, robe, lw=2.0)
    lit = [(sh[0] - 9, sh[1]), (sh[0] + 1, sh[1]), (hip[0] + 1, -3), (hip[0] - 17, -3 - hs), (hip[0] - 12, hip[1] + 10)]
    _poly(ctx, lit, mix(robe, (1, 1, 1), 0.16), outline=False)
    dark_side = [(sh[0] + 3, sh[1]), (sh[0] + 9, sh[1]), (hip[0] + 17, -3 + hs), (hip[0] + 6, -3 + hs)]
    _poly(ctx, dark_side, shade(robe, 0.65), outline=False)
    for fx in (-8, -2, 8):               # nếp gấp áo
        _seg(ctx, (hip[0] + fx * 0.6, hip[1] + 16), (hip[0] + fx * 1.4, -4 + hs * fx / 16.0), 0.9,
             shade(robe, 0.62), outline=False)
    _seg(ctx, (hip[0] - 16, -4 - hs), (hip[0] - 12, hip[1] + 12), 1.0, shade(robe, 0.6), outline=False)
    _poly(ctx, [(sh[0] - 4, sh[1] + 1), (sh[0] + 4, sh[1] + 1), (sh[0], sh[1] + 16)], SLATE, lw=1.2)
    _seg(ctx, (hip[0] - 11, hip[1] + 2), (hip[0] + 11, hip[1] + 2), 2.4, trim, outline=False)
    leg(p["legA"], p["liftA"], shade(INK, 1.4))
    shoe(p["legA"] * 0.9 - 2, -2 - p["liftA"], INK)
    _seg(ctx, sh, head, 4.0, shade(skin, 0.85), outline=False)
    _seg(ctx, (sh[0] - 1, sh[1] - 4), (head[0] + 2, head[1] + 6), 2.0, shade(skin, 0.6), outline=False)
    _head(ctx, head[0], head[1], 1.0, pal, expr, mouth)
    hF, aF, eF = _arm(ctx, sh, p["armF"], robe, skin)
    _sleeve(ctx, sh, eF, hF, robe)
    if anim == "attack":
        _brush(ctx, hF, aF, p["shout"])
    else:
        _scroll(ctx, hF, trim)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, pal, ph, expr, mouth):
    robe, skin, trim = pal["robe"], pal["skin"], pal["trim"]
    bob = 1.0 * math.sin(TAU * ph)
    ctx.save()
    ctx.translate(0, bob)
    _poly(ctx, [(-8, -10), (8, -10), (9, -20), (-9, -20)], shade(skin, 0.7), lw=1.2)
    body = [(-50, 70), (-46, -4), (-14, -16), (14, -16), (46, -4), (50, 70)]
    _poly(ctx, body, robe, lw=2.5)
    _poly(ctx, [(-50, 70), (-46, -4), (-14, -16), (-2, -16), (-6, 70)], mix(robe, (1, 1, 1), 0.14), outline=False)
    _poly(ctx, [(14, -16), (46, -4), (50, 70), (20, 70)], shade(robe, 0.65), outline=False)
    _poly(ctx, [(-16, -16), (16, -16), (0, 22)], SLATE, lw=1.5)
    _poly(ctx, [(-16, -16), (16, -16), (12, -8), (-12, -8)], shade(SLATE, 0.7), outline=False)  # bóng cằm
    _seg(ctx, (-50, 30), (50, 30), 5, trim, outline=False)
    _seg(ctx, (22, 44), (46, 36), 9, PAPER)
    _seg(ctx, (38, 37), (46, 36), 9, WOOD, outline=False)
    _circle(ctx, 22, 44, 4.5, skin, lw=1.2)
    _head(ctx, 0, -34, 2.4, pal, expr, mouth)
    ctx.restore()


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc tại điểm chạm đất, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
    anim: idle | walk | run | attack | die | dead. ph: pha 0..1.
    expr: neutral | angry | determined | sad | shout | smile | fear.
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    pal = _kit(kit)
    if expr not in EYE_H:
        expr = "neutral"
    if mouth not in VIS:
        mouth = "X"
    ph = ph % 1.0
    if view == "bust":
        _bust(ctx, pal, ph, expr, mouth)
        return
    if anim not in ("idle", "walk", "run", "attack", "die", "dead"):
        anim = "idle"
    ctx.save()
    alpha = 0.22 if anim == "dead" else 0.3
    wide = 46 if anim in ("die", "dead") else 34
    _ell(ctx, 6 if anim not in ("die", "dead") else -22, 1, wide, 5, (0, 0, 0), alpha)
    ctx.restore()
    _full(ctx, pal, anim, ph, expr, mouth)
