# -*- coding: utf-8 -*-
"""NV128 - Hoàng Phúc, thượng thư cai trị nhà Minh (1409–1414).
Quan văn, mũ cánh chuồn, áo dài tay rộng, đai đỏ sẫm. Vẽ cắt giấy 2D bằng cairo.
view="full": gốc tại điểm chạm đất, nhìn sang phải, 100 đơn vị = 1,8 m.
view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV128", "ten": "Hoàng Phúc", "height": 1.0}

TAU = math.tau
SASH = hex2rgb("#641E16")
INK = (0.12, 0.07, 0.05)
BEARD = (0.82, 0.80, 0.77)
BEARD_DK = (0.50, 0.48, 0.46)
BROWC = (0.30, 0.27, 0.25)
CAPC = (0.09, 0.08, 0.07)
SHOE = (0.10, 0.08, 0.07)
MOUTH_IN = (0.32, 0.08, 0.07)
EXPRS = ("neutral", "angry", "determined", "sad", "shout", "smile", "fear")
VISEMES = "XAEIOUF"
HEM = -14
MS = 2.6


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, lw=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.05), max(ry, 0.05))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb)
    if lw > 0:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, INK)
        ctx.stroke()
    else:
        ctx.fill()


def _shadow(ctx, x, rx):
    ctx.save()
    ctx.translate(x, 0)
    ctx.scale(rx, 5)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.05, 0.03, 0.02, 0.30)
    ctx.fill()


def _pose(anim, ph):
    s = math.sin(TAU * ph)
    p = dict(bob=0.0, lean=0.0, sway=0.0, legs=0.0, rot=0.0,
             armF=(12, 20), armB=(-12, 20))
    if anim == "idle":
        p.update(bob=0.6 * s, sway=0.8 * s, armF=(10 + 2 * s, 16), armB=(-10 - 2 * s, 16))
    elif anim in ("walk", "run"):
        k = 1.0 if anim == "walk" else 1.7
        p.update(bob=2.4 * k * abs(s), lean=2.5 * k, sway=2.2 * s, legs=12 * k * s,
                 armF=(12 + 16 * k * s, 22), armB=(-12 - 16 * k * s, 22))
    elif anim == "attack":
        if ph < 0.35:
            k = ph / 0.35
            armF = (-30 * k, 25 + 10 * k)
            lean = -2 * k
        else:
            k = min(1.0, (ph - 0.35) / 0.25)
            armF = (-30 + 110 * k, 35 - 25 * k)
            lean = -2 + 12 * k
        p.update(lean=lean, sway=2 * k if ph >= 0.35 else 0.0, legs=8 * k,
                 armF=armF, armB=(-10 + 26 * k, 30))
    elif anim == "die":
        t = min(1.0, ph * 1.3)
        p.update(rot=-95 * t, sway=-4 * t, armF=(60 + 60 * ph, 30),
                 armB=(-40 * ph, 30), legs=6 * ph)
    elif anim == "dead":
        p.update(rot=-95, sway=-4, armF=(120, 30), armB=(-60, 25))
    return p


def _sleeve(ctx, sh, a0, a1, cloth, trim, skin=None):
    e = _pt(sh, a0, 15)
    h = _pt(e, a0 + a1, 14)
    _seg(ctx, sh, e, 9, cloth)
    _seg(ctx, e, h, 13, cloth)
    cuff = a0 + a1
    _seg(ctx, _pt(h, cuff + 90, 6), _pt(h, cuff - 90, 6), 2, trim, outline=False)
    if skin is not None:
        _circle(ctx, *_pt(h, cuff, 5), 3.6, skin, lw=0.9)
    return h


# lông mày: (y đầu trong gần mũi, y đầu ngoài); âm = cao hơn
BROW = {"neutral": (-0.30, -0.30), "angry": (-0.14, -0.42), "determined": (-0.20, -0.34),
        "sad": (-0.42, -0.20), "shout": (-0.18, -0.46), "smile": (-0.34, -0.36),
        "fear": (-0.46, -0.50)}


def _eye(ctx, x, y, R, expr, lw):
    if expr == "smile":
        ctx.arc(x, y + 0.06 * R, 0.19 * R, math.pi * 1.1, math.pi * 1.9)
        ctx.set_line_width(max(1.2, lw * 2.0))
        _c(ctx, INK)
        ctx.stroke()
        return
    rx, ry = 0.19 * R, 0.17 * R
    if expr in ("shout", "fear"):
        rx, ry = 0.23 * R, 0.24 * R
    elif expr in ("angry", "determined"):
        ry = 0.10 * R
    elif expr == "sad":
        ry = 0.13 * R
    _ell(ctx, x, y, rx, ry, (0.98, 0.96, 0.92), lw=max(0.6, lw * 0.8))
    pr = 0.10 * R if expr not in ("shout", "fear") else 0.09 * R
    _circle(ctx, x + 0.04 * R, y + 0.01 * R, pr, INK, outline=False)
    if expr in ("angry", "determined"):                   # mí trên phẳng, cắt nửa trên mắt
        _seg(ctx, (x - rx, y - ry * 0.5), (x + rx, y - ry * 0.9), max(1.0, lw * 1.6), INK, outline=False)
    elif expr == "sad":
        _seg(ctx, (x - rx, y - ry * 0.9), (x + rx, y - ry * 0.3), max(1.0, lw * 1.6), INK, outline=False)


def _mouth(ctx, expr, mouth, R, lw):
    cx, cy = 0.40 * R, 0.40 * R
    corner = {"smile": -0.09, "sad": 0.10, "angry": 0.03, "fear": 0.0}.get(expr, 0.0)
    vis = mouth if mouth in VISEMES else "X"
    if vis == "X" and expr in ("shout", "fear"):
        vis = "O"
    g = MS * 0.6
    if vis == "X":
        ctx.move_to(cx - 0.22 * R, cy + corner * R)
        ctx.curve_to(cx - 0.06 * R, cy + corner * R * 0.4 + 0.04 * R,
                     cx + 0.06 * R, cy + corner * R * 0.4 + 0.04 * R,
                     cx + 0.22 * R, cy + corner * R)
        ctx.set_line_width(max(1.3, lw * 2.6))
        ctx.set_line_cap(1)
        _c(ctx, INK)
        ctx.stroke()
        return
    if vis == "A":
        _ell(ctx, cx, cy, 0.15 * R * g, 0.15 * R * g, MOUTH_IN, lw=max(0.6, lw * 0.9))
        _ell(ctx, cx, cy + 0.07 * R * g, 0.08 * R * g, 0.045 * R * g, (0.85, 0.40, 0.38))
    elif vis == "E":
        _ell(ctx, cx, cy, 0.17 * R * g, 0.10 * R * g, MOUTH_IN, lw=max(0.6, lw * 0.9))
        _seg(ctx, (cx - 0.12 * R * g, cy - 0.05 * R * g), (cx + 0.12 * R * g, cy - 0.05 * R * g),
             max(0.8, lw), (0.96, 0.95, 0.9), outline=False)
    elif vis == "I":
        _ell(ctx, cx, cy, 0.20 * R * g, 0.05 * R * g, MOUTH_IN, lw=max(0.6, lw * 0.8))
    elif vis == "O":
        _ell(ctx, cx, cy, 0.09 * R * g, 0.13 * R * g, MOUTH_IN, lw=max(0.6, lw * 0.9))
    elif vis == "U":
        _ell(ctx, cx + 0.03 * R, cy, 0.06 * R * g, 0.06 * R * g, MOUTH_IN, lw=max(0.6, lw * 1.4))
    elif vis == "F":
        _poly(ctx, [(cx - 0.19 * R, cy - 0.05 * R), (cx + 0.19 * R, cy - 0.05 * R),
                    (cx + 0.19 * R, cy + 0.05 * R), (cx - 0.19 * R, cy + 0.05 * R)],
              (0.97, 0.96, 0.91), lw=0.7)
        _seg(ctx, (cx - 0.18 * R, cy + 0.12 * R), (cx + 0.18 * R, cy + 0.12 * R),
             max(1.3, lw * 2.0), (0.62, 0.30, 0.25), outline=False)


def _beard(ctx, hx, hy, R, lw):
    """Chòm râu cằm bắt đầu dưới miệng, hai mai tóc má; miệng ở trên da."""
    _poly(ctx, [(hx - 0.55 * R, hy + 0.10 * R), (hx - 0.30 * R, hy + 0.62 * R),
                (hx + 0.60 * R, hy + 0.66 * R), (hx + 0.64 * R, hy + 0.9 * R),
                (hx + 0.42 * R, hy + 1.40 * R), (hx + 0.12 * R, hy + 1.75 * R),
                (hx - 0.18 * R, hy + 1.2 * R), (hx - 0.62 * R, hy + 0.7 * R)],
          BEARD, lw=max(0.9, lw * 0.9))
    for dx, dy in ((0.0, 0.95), (0.2, 1.15), (0.36, 0.9)):   # sợi râu
        _seg(ctx, (hx + dx * R, hy + dy * R), (hx + (dx + 0.06) * R, hy + (dy + 0.38) * R),
             max(0.8, lw * 0.8), BEARD_DK, outline=False)


def _face(ctx, cx, cy, R, expr, mouth, skin):
    def P(u, v):
        return (cx + u * R, cy + v * R)

    lw = max(0.8, R * 0.10)
    dark = shade(skin, 0.60)
    eyes = ((0.02, -0.10), (0.46, -0.12))
    for (u, v) in eyes:
        _eye(ctx, *P(u, v), R, expr, lw)
    bi, bo = BROW.get(expr, BROW["neutral"])
    for (u, v) in eyes:
        x, y = P(u, v)
        _seg(ctx, (x - 0.20 * R, y + bo * R), (x + 0.20 * R, y + bi * R), max(1.4, lw * 1.7), BROWC, outline=False)
    _seg(ctx, P(0.40, -0.04), P(0.60, 0.14), max(1.0, lw), dark, outline=False)
    # ria mép bạc có viền, hai nhánh rủ hai bên miệng
    for sgn in (-1, 1):
        a = P(0.40, 0.25)
        b = P(0.40 + sgn * 0.30, 0.34)
        _seg(ctx, a, b, max(2.0, lw * 2.2), BEARD)
    _mouth(ctx, expr, mouth, R, lw)


def _cap(ctx, hx, hy, R, trim):
    lw = max(0.6, R * 0.08)
    _poly(ctx, [(hx - 1.6 * R, hy - 1.15 * R), (hx - 0.8 * R, hy - 1.05 * R),
                (hx - 0.8 * R, hy - 0.75 * R), (hx - 2.2 * R, hy - 0.95 * R)], CAPC, lw=lw)
    _poly(ctx, [(hx + 0.8 * R, hy - 1.05 * R), (hx + 1.8 * R, hy - 1.15 * R),
                (hx + 1.7 * R, hy - 0.92 * R), (hx + 0.8 * R, hy - 0.78 * R)], CAPC, lw=lw)
    _poly(ctx, [(hx - 0.95 * R, hy - 0.52 * R), (hx + 0.95 * R, hy - 0.52 * R),
                (hx + 0.80 * R, hy - 1.42 * R), (hx - 0.75 * R, hy - 1.42 * R)], CAPC, lw=lw)
    _seg(ctx, (hx - 0.95 * R, hy - 0.52 * R), (hx + 0.95 * R, hy - 0.52 * R),
         max(1.0, R * 0.12), trim, outline=False)
    _seg(ctx, (hx - 0.75 * R, hy - 1.18 * R), (hx + 0.75 * R, hy - 1.18 * R),
         max(0.8, R * 0.07), trim, outline=False)
    _poly(ctx, [(hx - 0.95 * R, hy - 0.52 * R), (hx + 0.95 * R, hy - 0.52 * R),
                (hx + 0.95 * R, hy - 0.40 * R), (hx - 0.95 * R, hy - 0.40 * R)],
          (0.25, 0.22, 0.20), outline=False)


def _head(ctx, hx, hy, R, expr, mouth, skin, trim, beard=True):
    lw = max(0.6, R * 0.1)
    _circle(ctx, hx - 0.75 * R, hy + 0.1 * R, 0.26 * R, skin, lw=lw)
    _circle(ctx, hx, hy, R, skin, lw=max(0.8, R * 0.15))
    _ell(ctx, hx - 0.38 * R, hy - 0.45 * R, 0.30 * R, 0.18 * R, mix(skin, (1, 1, 1), 0.35))
    _ell(ctx, hx + 0.78 * R, hy + 0.10 * R, 0.18 * R, 0.55 * R, shade(skin, 0.82))
    if beard:
        _beard(ctx, hx, hy, R, lw)
    _face(ctx, hx, hy, R, expr, mouth, skin)
    _cap(ctx, hx, hy, R, trim)


def _full(ctx, kit, anim, ph, expr, mouth):
    p = _pose(anim, ph)
    cloth = hex2rgb(kit.get("mau_ao", "#4E342E"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    pants = shade(cloth, 0.55)
    sw, bob = p["sway"], p["bob"]
    fall = p["rot"] < -60
    _shadow(ctx, 6, 26 + (14 if fall else 0))
    if p["rot"]:
        ctx.rotate(math.radians(p["rot"]))
    hip = (sw * 0.4, -46 - bob)
    sh = (hip[0] + p["lean"] * 0.8 + sw * 0.2, -80 - bob)
    _sleeve(ctx, (sh[0] - 9, sh[1] + 4), *p["armB"], shade(cloth, 0.78), trim, skin)
    feet = [(hip[0] - 9 - p["legs"], -5), (hip[0] + 9 + p["legs"], -5)]
    for f in feet:
        _seg(ctx, (hip[0] + (f[0] - hip[0]) * 0.3, hip[1]), (f[0], f[1] - 4), 10, pants)
    for f in feet:
        _poly(ctx, [(f[0] - 6, -6), (f[0] + 7, -6), (f[0] + 8, -1), (f[0] - 6, -1)], SHOE, lw=1.0)
    robe = [(sh[0] - 10, sh[1]), (sh[0] + 10, sh[1]), (hip[0] + 13, hip[1]),
            (hip[0] + 21, HEM), (hip[0] - 21, HEM), (hip[0] - 13, hip[1])]
    _poly(ctx, robe, cloth, lw=1.6)
    _poly(ctx, [(sh[0] + 3, sh[1]), (sh[0] + 10, sh[1]), (hip[0] + 13, hip[1]),
                (hip[0] + 21, HEM), (hip[0] + 8, HEM), (hip[0] + 4, hip[1])],
          shade(cloth, 0.72), outline=False)
    _poly(ctx, [(sh[0] - 9, sh[1] + 2), (sh[0] - 4, sh[1] + 2), (hip[0] - 8, hip[1]),
                (hip[0] - 15, HEM), (hip[0] - 19, HEM)], mix(cloth, (1, 1, 1), 0.12), outline=False)
    _seg(ctx, (sh[0] - 7, sh[1] + 1), (sh[0] + 7, sh[1] + 1), 2, trim, outline=False)
    _seg(ctx, (sh[0] + 7, sh[1] + 1), (hip[0] + 4, hip[1] + 4), 2, trim, outline=False)
    _seg(ctx, (hip[0] - 21, HEM + 2), (hip[0] + 21, HEM + 2), 3, trim, outline=False)
    _poly(ctx, [(hip[0] - 13, hip[1] - 1), (hip[0] + 13, hip[1] - 1),
                (hip[0] + 14, hip[1] + 4), (hip[0] - 14, hip[1] + 4)], SASH, lw=1.0)
    _seg(ctx, (hip[0] + 8, hip[1] + 4), (hip[0] + 11, hip[1] + 20), 4, SASH)
    _sleeve(ctx, (sh[0] + 9, sh[1] + 4), *p["armF"], cloth, trim, skin)
    hx, hy = sh[0] + 3, sh[1] - 15
    _head(ctx, hx, hy, 11.0, expr, mouth, skin, trim)


def _bust(ctx, kit, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#4E342E"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    breath = 1.2 * math.sin(TAU * ph)
    _poly(ctx, [(-48, -26), (-22, -34), (22, -34), (48, -26), (62, 60), (-62, 60)], cloth, lw=2.0)
    _poly(ctx, [(-48, -26), (-62, 60), (-40, 60), (-28, -20)], mix(cloth, (1, 1, 1), 0.12), lw=1.5)
    _poly(ctx, [(48, -26), (62, 60), (40, 60), (28, -20)], shade(cloth, 0.7), outline=False)
    for x0 in (-14, 14, 26):                                   # nếp áo
        _seg(ctx, (x0, 6), (x0 * 1.4, 56), 1.5, shade(cloth, 0.7), outline=False)
    _poly(ctx, [(-20, -34), (20, -34), (4, 4)], shade(cloth, 0.6), lw=1.2)
    _seg(ctx, (-22, -34), (4, 4), 2.5, trim, outline=False)
    _seg(ctx, (22, -34), (4, 4), 2.5, trim, outline=False)
    _poly(ctx, [(-62, 14), (-40, 4), (-34, 52), (-60, 58)], shade(cloth, 0.85), lw=1.5)
    _circle(ctx, -48, 50, 6, skin, lw=1.0)
    _poly(ctx, [(62, 14), (40, 4), (34, 52), (60, 58)], shade(cloth, 0.7), lw=1.5)
    _circle(ctx, 48, 50, 6, shade(skin, 0.85), lw=1.0)
    _seg(ctx, (-60, 22), (60, 22), 10, SASH, outline=False)
    _seg(ctx, (-60, 30), (60, 30), 2.5, trim, outline=False)
    _ell(ctx, 6, -30, 26, 8, shade(cloth, 0.55))
    _head(ctx, 2, -60 + breath * 0.5, 23, expr, mouth, skin, trim)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Hoàng Phúc. Xem docstring module để biết hệ tọa độ, anim, view, expr, mouth."""
    kit = kit or {}
    if expr not in EXPRS:
        expr = "neutral"
    if mouth not in VISEMES:
        mouth = "X"
    ph = ph % 1.0
    ctx.save()
    try:
        if view == "bust":
            _bust(ctx, kit, ph, expr, mouth)
        else:
            _full(ctx, kit, anim, ph, expr, mouth)
    finally:
        ctx.restore()
