# -*- coding: utf-8 -*-
"""Mỵ Châu (NV003) – công chúa Âu Lạc, áo lông ngỗng trắng, tóc búi, cưỡi ngựa sau vua.
Cutout 2D bằng cairo; nguồn sáng từ trái (bóng đổ sang phải), viền nâu sẫm."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV003", "ten": "Mỵ Châu", "height": 1.0}

TAU = math.tau
HAIR = (0.07, 0.05, 0.04)
ROBE = (0.97, 0.96, 0.92)
ROBE_SH = shade(ROBE, 0.84)
FEATHER = shade(ROBE, 0.88)
PINK = hex2rgb("#E6A0B4")
PINK_SH = shade(PINK, 0.8)
LEG = shade(PINK, 0.9)
LIP = (0.72, 0.30, 0.36)
TONGUE = (0.78, 0.38, 0.42)
MOUTH_IN = (0.30, 0.07, 0.08)
TEETH = (0.97, 0.96, 0.90)
DARK = (0.05, 0.03, 0.02)
TEAR = (0.62, 0.82, 0.96)
SHOE = (0.20, 0.12, 0.10)

# khẩu hình: (nửa rộng, nửa cao) theo đơn vị R (bán kính đầu)
VISEME = {"X": (0.18, 0.02), "A": (0.19, 0.28), "E": (0.26, 0.13),
          "I": (0.27, 0.06), "O": (0.14, 0.19), "U": (0.11, 0.11), "F": (0.20, 0.08)}
BEND = {"smile": -0.12, "sad": 0.10, "angry": 0.04, "fear": 0.02, "shout": 0.0,
        "determined": 0.0, "neutral": 0.0}
BROW = {"neutral": (0.0, 0.0), "angry": (0.45, 0.0), "determined": (0.20, 0.0),
        "sad": (-0.40, 0.0), "shout": (-0.10, -0.06), "smile": (-0.05, 0.0),
        "fear": (-0.25, -0.08)}
EYE_RY = {"neutral": 0.13, "angry": 0.07, "determined": 0.08, "sad": 0.11,
          "shout": 0.16, "fear": 0.17, "smile": 0.13}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=1.8, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb, a)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()
    ctx.new_path()


def _lens(ctx, mx, my, w, h, bend):
    ctx.move_to(mx - w, my + bend)
    ctx.curve_to(mx - w * 0.5, my - h, mx + w * 0.5, my - h, mx + w, my + bend)
    ctx.curve_to(mx + w * 0.5, my + h, mx - w * 0.5, my + h, mx - w, my + bend)
    ctx.close_path()


# ---------------------------------------------------------------- mặt
def _eye(ctx, x, y, R, expr):
    w = 0.21 * R
    lw_eye = max(2.0, 0.11 * R)
    if expr == "smile":
        ctx.arc(x, y + 0.05 * R, w, math.pi, TAU)
        ctx.set_line_width(lw_eye); _c(ctx, DARK); ctx.stroke()
        return
    ry = EYE_RY.get(expr, 0.13) * R
    _ell(ctx, x, y, w, ry, DARK, outline=False)
    _circle(ctx, x + 0.06 * R, y - 0.45 * ry, 0.07 * R, (1, 1, 1), outline=False)
    ctx.arc(x, y, w * 1.08, math.pi * 1.05, math.pi * 1.95)
    ctx.set_line_width(max(1.5, 0.09 * R)); _c(ctx, HAIR); ctx.stroke()


def _face(ctx, cx, cy, R, expr, mouth, skin, mscale=1.0):
    _ell(ctx, cx + 0.12 * R, cy + 0.26 * R, 0.22 * R, 0.11 * R, mix(skin, PINK, 0.6), outline=False)
    ey = cy - 0.1 * R
    for ex in (cx - 0.02 * R, cx + 0.42 * R):
        _eye(ctx, ex, ey, R, expr)
        if expr == "sad" and ex > cx:
            _ell(ctx, ex + 0.02 * R, ey + 0.3 * R, 0.06 * R, 0.08 * R, TEAR, lw=1.0)
    ba, bb = BROW.get(expr, (0.0, 0.0))
    for ex in (cx - 0.02 * R, cx + 0.42 * R):
        yl = ey - 0.36 * R + bb * R - ba * 0.4 * R
        yr = ey - 0.36 * R + bb * R + ba * 0.4 * R
        _seg(ctx, (ex - 0.22 * R, yl), (ex + 0.22 * R, yr), max(2.0, 0.11 * R), HAIR, outline=False)
    _seg(ctx, (cx + 0.36 * R, cy), (cx + 0.45 * R, cy + 0.2 * R), max(1.0, 0.06 * R),
         shade(skin, 0.72), outline=False)
    _mouth(ctx, cx + 0.3 * R, cy + 0.45 * R, R, mouth, expr, mscale)


def _mouth(ctx, mx, my, R, mouth, expr, mscale=1.0):
    bend = BEND.get(expr, 0.0) * R
    w, h = VISEME.get(mouth, VISEME["X"])
    # cỡ tối thiểu để khẩu hình đọc được ở kích thước nhỏ
    w = max(w * R * mscale, 0.16 * R); h = max(h * R * mscale, 0.07 * R)
    if expr == "shout":
        h *= 1.2
    lw_m = max(2.0, 0.11 * R)
    if mouth == "X":
        _lens(ctx, mx, my, w, h, bend)
        ctx.set_line_width(lw_m); _c(ctx, DARK); ctx.stroke()
        return
    if mouth == "F":  # răng trên chạm môi dưới
        _lens(ctx, mx, my, w, h, bend)
        _c(ctx, TEETH); ctx.fill_preserve()
        ctx.set_line_width(1.6); _c(ctx, OUTLINE); ctx.stroke()
        _ell(ctx, mx, my + h * 0.6, w * 0.85, h * 0.55, LIP, lw=1.0)
        return
    _lens(ctx, mx, my, w, h, bend)
    _c(ctx, MOUTH_IN); ctx.fill_preserve()
    ctx.set_line_width(1.9); _c(ctx, OUTLINE); ctx.stroke()
    if mouth in ("A", "O") and h > 0.12 * R:  # lưỡi ở đáy miệng mở
        _ell(ctx, mx, my + h * 0.45, w * 0.6, h * 0.4, TONGUE, outline=False)
    if mouth == "U":  # môi chu
        ctx.arc(mx, my, w * 1.35, 0, TAU)
        ctx.set_line_width(max(1.8, 0.08 * R)); _c(ctx, LIP); ctx.stroke()
    if mouth in ("E", "I") and h > 0.06 * R:  # hàm răng trên
        _seg(ctx, (mx - w * 0.7, my - h * 0.3 + bend * 0.2), (mx + w * 0.7, my - h * 0.3 + bend * 0.2),
             max(1.5, 0.07 * R), TEETH, outline=False)


def _cap(ctx, hx, hy, R):
    """Tóc phủ đỉnh đầu; mép tóc mái nằm trên trán, không che mắt."""
    ctx.new_path()
    ctx.arc(hx, hy, R + 0.8, math.pi * 0.95, math.pi * 1.92)
    ctx.line_to(hx + R * 0.62, hy - R * 0.30)
    ctx.curve_to(hx + R * 0.25, hy - R * 0.52, hx - R * 0.2, hy - R * 0.55, hx - R * 0.55, hy - R * 0.35)
    ctx.close_path()
    _c(ctx, HAIR); ctx.fill_preserve()
    ctx.set_line_width(1.6); _c(ctx, OUTLINE); ctx.stroke()


def _head(ctx, hx, hy, R, expr, mouth, skin, trim, mscale=1.0, bun=1.0):
    _circle(ctx, hx - 0.9 * R * bun, hy - 0.8 * R, 0.6 * R * bun, HAIR)
    _circle(ctx, hx, hy, R, shade(skin, 0.78), lw=1.8)
    ctx.save()
    ctx.arc(hx, hy, R, 0, TAU); ctx.clip()
    _circle(ctx, hx - 0.16 * R, hy - 0.06 * R, 0.96 * R, skin, outline=False)
    ctx.restore()
    _cap(ctx, hx, hy, R)
    _seg(ctx, (hx - 1.3 * R, hy - 1.2 * R), (hx - 0.7 * R, hy - 0.8 * R), max(1.5, 0.10 * R), trim, outline=False)
    _circle(ctx, hx - 1.3 * R, hy - 1.25 * R, 0.28 * R, PINK, lw=1.0)
    _face(ctx, hx, hy, R, expr, mouth, skin, mscale)


# ---------------------------------------------------------------- tư thế
def _pose(anim, ph):
    s = math.sin(TAU * ph)
    p = dict(lean=0.0, bob=0.0, aF=(12.0, 18.0), aB=(-14.0, 16.0), step=0.0, rot=0.0, lift=0.0)
    if anim == "idle":
        p["bob"] = 0.8 * s
    elif anim == "walk":
        p.update(step=12 * s, bob=1.6 * abs(s), lean=2, lift=1.0)
        p["aF"] = (14 + 12 * s, 18); p["aB"] = (-14 - 12 * s, 16)
    elif anim == "run":
        p.update(step=20 * s, bob=3 * abs(s), lean=6, lift=1.0)
        p["aF"] = (32 + 18 * s, 30); p["aB"] = (-22 - 18 * s, 25)
    elif anim == "attack":            # tay trái giơ thẳng ra trước, ra lệnh
        p["aF"] = (95, 5); p["aB"] = (-40 + 6 * s, 20); p["lean"] = 3 * s
    elif anim == "die":
        t = min(1.0, ph * 1.3)
        p["rot"] = -92 * t; p["aF"] = (60 + 40 * ph, 30); p["aB"] = (-60, 20)
    elif anim == "dead":
        p["rot"] = -92; p["aF"] = (110, 30); p["aB"] = (-70, 20)
    return p


def _arm(ctx, sh, ang, skin, n):
    """Tay áo: cửa tay loe, lót hồng, bàn tay."""
    a0, a1 = ang
    e = _pt(sh, a0, 20)
    h = _pt(e, a0 + a1, 18)
    _seg(ctx, sh, e, 13, ROBE)
    _seg(ctx, e, h, 12, ROBE)
    _seg(ctx, _pt(e, a0 + a1, 9), h, 17, ROBE)        # cửa tay loe
    _seg(ctx, _pt(e, a0 + a1, 9), h, 3, PINK, outline=False)
    _seg(ctx, e, _pt(e, a0 + a1, 10), 4, ROBE_SH, outline=False)
    _circle(ctx, sh[0], sh[1], 7, ROBE, lw=1.3)
    _circle(ctx, h[0], h[1], 3.8, skin, lw=1.2)
    return h


def _draw_full(ctx, kit, anim, ph, expr, mouth, skin, trim):
    p = _pose(anim, ph)
    if p["rot"] == 0:
        _ell(ctx, 8, 0, 36, 5.5, (0.16, 0.11, 0.07), outline=False, a=0.45)
    else:
        _ell(ctx, 18, 0, 40, 5, (0.16, 0.11, 0.07), outline=False, a=0.35)
    ctx.save()
    if p["rot"]:
        ctx.translate(-14, -4); ctx.rotate(math.radians(p["rot"])); ctx.translate(14, 4)
    lean, bob, st, lf = p["lean"], p["bob"], p["step"], p["lift"]
    hip = (0.0, -46 - bob)
    sh = _pt(hip, 180 + lean, 36)
    head = _pt(sh, 180 + lean, 15)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    # hem váy nâng khi bước để lộ chân và giày
    hem_y = -14 - 6 * lf
    # chân: từ hông xuống cổ chân, bước xen kẽ
    for fx, sw in ((-st * 0.8, -1), (st * 0.8, 1)):
        top = (hip[0] + sw * 3, hip[1] + 4)
        ank = (fx + 2 * sw, -6 - 3 * lf * abs(sw))
        _seg(ctx, top, ank, 9, LEG)
        _poly(ctx, [(ank[0] - 5, ank[1] - 3), (ank[0] + 10, ank[1] - 3), (ank[0] + 11, ank[1] + 4),
                    (ank[0] - 5, ank[1] + 4)], SHOE, lw=1.2)
    _arm(ctx, sh, p["aB"], skin, n)
    shL = (sh[0] - 12 * n[0], sh[1] - 12 * n[1]); shR = (sh[0] + 12 * n[0], sh[1] + 12 * n[1])
    wR = (hip[0] + 11 * n[0], hip[1] + 11 * n[1]); wL = (hip[0] - 11 * n[0], hip[1] - 11 * n[1])
    hemR = (19 + st * 0.3, hem_y); hemL = (-19 + st * 0.3, hem_y)
    _poly(ctx, [shL, shR, wR, hemR, hemL, wL], ROBE)
    _poly(ctx, [sh, shR, wR, hemR, (st * 0.3, hem_y), hip], ROBE_SH, outline=False)
    _poly(ctx, [(sh[0] - 6, sh[1] + 4), (sh[0] + 6, sh[1] + 4), (sh[0], sh[1] + 15)], ROBE_SH, outline=False)
    for i in range(6):
        y = -22 - 9 * i
        xo = -6 + 4 * (i % 2) + (2 if i % 3 == 0 else 0)
        _seg(ctx, (xo - 3, y), (xo + 4, y + 5), 1.4, FEATHER, outline=False)
        _seg(ctx, (xo + 9 + (i % 3), y + 3), (xo + 15, y + 8), 1.4, FEATHER, outline=False)
    _seg(ctx, hemL, hemR, 2.8, trim, outline=False)
    _seg(ctx, wL, wR, 6, PINK)
    _circle(ctx, wR[0] + 2, wR[1] + 3, 2.8, PINK_SH, outline=False)
    _poly(ctx, [(shL[0] + 2 * n[0], shL[1]), (shR[0] - 2 * n[0], shR[1]), (sh[0], sh[1] + 12)], PINK_SH, outline=False)
    # cổ ngắn, có bóng đổ dưới cằm
    _seg(ctx, (sh[0], sh[1] + 2), head, 5, shade(skin, 0.9), outline=False)
    _ell(ctx, head[0] - 1, head[1] + 9, 6, 3, shade(skin, 0.6), outline=False, a=0.7)
    _arm(ctx, sh, p["aF"], skin, n)
    _head(ctx, head[0], head[1], 12, expr, mouth, skin, trim, 1.0)
    ctx.restore()


def _draw_bust(ctx, kit, anim, ph, expr, mouth, skin, trim):
    b = 0.8 * math.sin(TAU * ph)
    ctx.save(); ctx.translate(0, b)
    _poly(ctx, [(-8, -46), (8, -46), (9, -30), (-9, -30)], shade(skin, 0.8), lw=1.5)
    _poly(ctx, [(-12, -42), (12, -42), (48, -26), (54, 46), (-54, 46), (-48, -26)], ROBE)
    _poly(ctx, [(0, -42), (12, -42), (48, -26), (54, 46), (0, 46)], ROBE_SH, outline=False)
    for i in range(6):
        y = -12 + 11 * i
        _seg(ctx, (-30 + (i % 2) * 6, y), (-22 + (i % 2) * 6, y + 5), 1.4, FEATHER, outline=False)
        _seg(ctx, (16 + (i % 2) * 6, y), (24 + (i % 2) * 6, y + 5), 1.4, FEATHER, outline=False)
    _poly(ctx, [(-12, -42), (12, -42), (0, -12)], PINK_SH, outline=False)
    _seg(ctx, (-14, -42), (0, -12), 3, trim, outline=False)
    _seg(ctx, (14, -42), (0, -12), 3, trim, outline=False)
    _seg(ctx, (-46, 40), (46, 40), 3, trim, outline=False)
    _seg(ctx, (-50, 14), (50, 14), 5, PINK)
    _head(ctx, 0, -62, 30, expr, mouth, skin, trim, 1.6, 1.0)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    kit = kit or {}
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    ctx.save()
    if view == "bust":
        _draw_bust(ctx, kit, anim, ph, expr, mouth, skin, trim)
    else:
        h = META["height"]
        ctx.scale(h, h)
        _draw_full(ctx, kit, anim, ph, expr, mouth, skin, trim)
    ctx.restore()
