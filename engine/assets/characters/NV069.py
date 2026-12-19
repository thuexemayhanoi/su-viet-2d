# -*- coding: utf-8 -*-
"""NV069 Trần Khâm Tộ: tướng quân nhà Tống (981), giáp sắt xám, cưỡi ngựa, cầm giáo cắm cờ đỏ.
Kiểu cắt giấy (cutout) bằng cairo. Full: gốc tại điểm chạm đất, quay mặt sang phải. Bust: gốc giữa ngực."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV069", "ten": "Trần Khâm Tộ", "height": 1.0}

TAU = math.tau
COAT_HORSE = (0.42, 0.38, 0.34)
MANE = (0.12, 0.10, 0.09)
WOOD = (0.45, 0.30, 0.15)
IRON = (0.75, 0.75, 0.78)
DARK_MOUTH = (0.22, 0.07, 0.05)
BEARD = hex2rgb("#2C3E50")
LIGHT = (1.0, 0.97, 0.88)
SHADOW_SKIN = (0.10, 0.06, 0.04)

EXPR = {
    "neutral":    dict(brow=0.0,   lift=0.0,  eye=1.0,  lip=0.0,  slant=0.0),
    "angry":      dict(brow=0.7,   lift=0.05, eye=0.7,  lip=-0.6, slant=1.0),
    "determined": dict(brow=0.35,  lift=0.0,  eye=0.85, lip=0.0,  slant=0.5),
    "sad":        dict(brow=-0.5,  lift=0.05, eye=0.9,  lip=-0.7, slant=-0.8),
    "shout":      dict(brow=-0.15, lift=-0.15, eye=1.25, lip=0.0, slant=0.0),
    "smile":      dict(brow=-0.05, lift=0.0,  eye=0.55, lip=0.8,  slant=0.0),
    "fear":       dict(brow=-0.6,  lift=-0.2, eye=1.35, lip=-0.3, slant=-0.4),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, lw=2.0, outline=True):
    ctx.save(); ctx.translate(x, y); ctx.scale(max(rx, 0.1), max(ry, 0.1))
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _plate(ctx, pts, col, lw=2.0):
    _poly(ctx, pts, shade(col, 0.6), outline=False)
    ctx.save(); _path(ctx, pts); ctx.clip()
    _poly(ctx, [(x - 5, y - 5) for x, y in pts], col, outline=False)
    _seg(ctx, (pts[0][0] + 6, pts[0][1] + 4), (pts[0][0] + 6, pts[0][1] + 40), 4, mix(col, LIGHT, 0.45), outline=False)
    ctx.restore()
    _path(ctx, pts); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _shadow(ctx, x, y, rx):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, rx * 0.14)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, (0.08, 0.05, 0.03), 0.3); ctx.fill()


def _bob(anim, ph):
    s = abs(math.sin(TAU * ph))
    if anim in ("run", "attack"):
        return 5 * s
    if anim in ("walk", "idle"):
        return 2 * s
    return 0.0


# ---------------------------------------------------------------- mặt
def _mouth(ctx, mx, my, s, mouth, expr, E, skin):
    if mouth == "X" and expr == "shout":
        mouth, s = "A", s * 1.2
    s = max(s, 3.2)  # khẩu hình tối thiểu để đọc được ở cỡ nhỏ
    if mouth not in ("A", "E", "I", "O", "U", "F"):
        dy = E["lip"] * s * 0.6
        bend = E["lip"] * s * 0.9
        ctx.move_to(mx - s, my - dy)
        ctx.curve_to(mx - 0.3 * s, my + bend, mx + 0.3 * s, my + bend, mx + s, my - dy)
        ctx.set_line_width(max(2.0, s * 0.5)); ctx.set_line_cap(1)
        _c(ctx, DARK_MOUTH); ctx.stroke()
        return
    lw = 1.6
    if mouth == "A":
        _ell(ctx, mx, my, 1.05 * s, 1.3 * s, DARK_MOUTH, lw)
    elif mouth == "E":
        _ell(ctx, mx, my, 1.45 * s, 0.75 * s, DARK_MOUTH, lw)
    elif mouth == "I":
        _ell(ctx, mx, my, 1.65 * s, 0.4 * s, DARK_MOUTH, lw)
    elif mouth == "O":
        _ell(ctx, mx, my, 0.7 * s, 0.8 * s, DARK_MOUTH, lw)
    elif mouth == "U":
        _ell(ctx, mx, my, 0.85 * s, 0.7 * s, mix(skin, (0.6, 0.3, 0.3), 0.4), 1.0)
        _ell(ctx, mx, my, 0.5 * s, 0.45 * s, DARK_MOUTH, lw)
    elif mouth == "F":
        _poly(ctx, [(mx - 1.2 * s, my - 0.5 * s), (mx + 1.2 * s, my - 0.5 * s),
                    (mx + 1.2 * s, my - 0.05 * s), (mx - 1.2 * s, my - 0.05 * s)], (0.95, 0.94, 0.9), lw=1)
        _ell(ctx, mx, my + 0.25 * s, 1.15 * s, 0.4 * s, (0.55, 0.25, 0.2), 1)


def _face(ctx, cx, cy, r, skin, expr, mouth, beard=False):
    E = EXPR[expr]
    _circle(ctx, cx, cy, r, skin)
    _circle(ctx, cx - 0.35 * r, cy - 0.4 * r, r * 0.22, mix(skin, LIGHT, 0.4), outline=False)
    _circle(ctx, cx + 0.3 * r, cy + 0.3 * r, r * 0.45, shade(skin, 0.82), outline=False)
    _circle(ctx, cx + 0.5 * r, cy + 0.1 * r, r * 0.16, mix(skin, (0.9, 0.45, 0.4), 0.45), outline=False)
    # bóng dưới cằm (nguồn sáng từ trên-trái)
    _ell(ctx, cx + 0.1 * r, cy + 0.82 * r, 0.6 * r, 0.14 * r, shade(skin, 0.7), lw=0, outline=False)
    ey = cy - 0.02 * r
    ry = max(2.2, 0.34 * r * E["eye"])
    for ex, sc in ((cx + 0.36 * r, 1.0), (cx + 0.02 * r, 0.9)):
        rx = 0.27 * r * sc
        _ell(ctx, ex, ey, rx, ry, (0.98, 0.96, 0.92), lw=1.5)
        pr = max(1.6, 0.17 * r * sc)
        _circle(ctx, ex + 0.07 * r, ey + 0.03 * r, pr, (0.05, 0.03, 0.02), outline=False)
        _circle(ctx, ex + 0.07 * r - pr * 0.4, ey - pr * 0.4, max(0.8, pr * 0.35), (1, 1, 1), outline=False)
        if expr in ("smile", "angry", "determined"):
            _poly(ctx, [(ex - rx - 1, ey - ry - 1), (ex + rx + 1, ey - ry - 1),
                        (ex + rx + 1, ey - ry * 0.25), (ex - rx - 1, ey - ry * 0.25)], skin, outline=False)
        _seg(ctx, (ex - rx, ey - ry - 0.5), (ex + rx, ey - ry - 0.5), max(1.6, 0.12 * r), (0.1, 0.07, 0.06), outline=False)
    by = cy - 0.28 * r - E["lift"] * r
    t = E["brow"] * r * 0.9
    _seg(ctx, (cx - 0.05 * r, by), (cx + 0.7 * r, by + t), max(2.2, 0.2 * r), (0.12, 0.09, 0.08), outline=False)
    _seg(ctx, (cx - 0.7 * r, by - 0.05 * r), (cx - 0.1 * r, by - 0.05 * r - E["slant"] * 0.12 * r),
         max(1.6, 0.14 * r), (0.12, 0.09, 0.08), outline=False)
    _seg(ctx, (cx + 0.58 * r, cy - 0.02 * r), (cx + 0.76 * r, cy + 0.24 * r), max(1, 0.06 * r), shade(skin, 0.6), outline=False)
    _seg(ctx, (cx + 0.5 * r, cy + 0.3 * r), (cx + 0.78 * r, cy + 0.26 * r), max(1, 0.06 * r), shade(skin, 0.6), outline=False)
    mx, my, s = cx + 0.4 * r, cy + 0.62 * r, 0.22 * r
    if beard:  # ria mép nằm TRÊN khẩu hình; chòm râu nằm DƯỚI cằm miệng
        _poly(ctx, [(mx - 0.5 * r, my - 0.5 * r), (mx + 0.1 * r, my - 0.55 * r),
                    (mx + 0.08 * r, my - 0.44 * r), (mx - 0.45 * r, my - 0.36 * r)], BEARD, outline=False)
        _poly(ctx, [(mx - 0.25 * r, my + 0.5 * r), (mx + 0.25 * r, my + 0.48 * r),
                    (mx + 0.3 * r, my + 0.8 * r), (mx - 0.1 * r, my + 0.92 * r)], BEARD, lw=1)
    _mouth(ctx, mx, my, s, mouth, expr, E, skin)


def _helmet(ctx, cx, cy, r, kit):
    metal = hex2rgb(kit.get("mau_giap", "#546E7A"))
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    # vành mũ hạ thấp vừa phải để không che mắt
    base, R = cy - 0.52 * r, 1.1 * r
    ctx.arc(cx, base, R, math.pi, TAU); ctx.close_path()
    _c(ctx, shade(metal, 0.7)); ctx.fill_preserve()
    ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    ctx.save(); ctx.arc(cx, base, R, math.pi, TAU); ctx.close_path(); ctx.clip()
    _ell(ctx, cx - 0.35 * R, base - 0.6 * R, 0.5 * R, 0.28 * R, mix(metal, LIGHT, 0.5), lw=0, outline=False)
    ctx.restore()
    _seg(ctx, (cx - 0.6 * R, base - 0.7 * R), (cx - 0.2 * R, base - 0.95 * R), max(1, 0.12 * r),
         mix(metal, (1, 1, 1), 0.5), outline=False)
    _poly(ctx, [(cx - R, base), (cx + R * 1.05, base), (cx + R, base + 0.12 * r), (cx - R * 1.05, base + 0.12 * r)],
          shade(metal, 0.85), lw=1.5)
    # bóng vành mũ đổ xuống trán (ánh sáng trên-trái)
    _poly(ctx, [(cx - R * 0.9, base + 0.12 * r), (cx + R * 0.9, base + 0.12 * r),
                (cx + R * 0.9, base + 0.24 * r), (cx - R * 0.9, base + 0.24 * r)], shade(SHADOW_SKIN, 1.0), outline=False)
    _seg(ctx, (cx, base - R + 2), (cx, base - R - 1.2 * r), max(2, 0.12 * r), metal)
    _circle(ctx, cx, base - R - 1.2 * r, max(1.2, 0.14 * r), trim, lw=1)


# ---------------------------------------------------------------- ngựa
def _leg_jointed(ctx, top, a, col, hoof_dark):
    """Chân ngựa có khớp gối (đầu gối gập về trước khi chân đưa lên)."""
    knee = _pt(top, a, 34)
    fetlock = _pt(knee, a * 0.4 - (8 if a > 0 else 0), 30)
    hoof = _pt(fetlock, a * 0.2, 6)
    _seg(ctx, top, knee, 11, col)
    _seg(ctx, knee, fetlock, 7, col)
    _poly(ctx, [(hoof[0] - 6, hoof[1]), (hoof[0] + 7, hoof[1]), (hoof[0] + 8, hoof[1] + 6), (hoof[0] - 6, hoof[1] + 6)],
          hoof_dark, lw=1)


def _horse(ctx, kit, anim, ph):
    run = anim in ("run", "attack")
    s = math.sin(TAU * ph)
    amp = 30 if run else (14 if anim == "walk" else 0)
    bob = _bob(anim, ph) if anim not in ("die", "dead") else 0.0
    dark = shade(COAT_HORSE, 0.6)
    cloth = hex2rgb(kit.get("mau_co", "#B71C1C"))
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    _leg_jointed(ctx, (-56, -74 - bob), amp * math.sin(TAU * (ph + 0.5)), dark, (0.12, 0.09, 0.07))
    _leg_jointed(ctx, (44, -74 - bob), amp * math.sin(TAU * (ph + 0.5)), dark, (0.12, 0.09, 0.07))
    ctx.move_to(-70, -100 - bob); ctx.curve_to(-98, -88, -100, -54 + 5 * s, -90, -40 + 5 * s)
    ctx.set_line_width(9); _c(ctx, MANE); ctx.stroke()
    _ell(ctx, -4, -96 - bob, 74, 30, COAT_HORSE, lw=2.2)
    _ell(ctx, -4, -80 - bob, 66, 12, shade(COAT_HORSE, 0.78), lw=0, outline=False)
    _seg(ctx, (-60, -118 - bob), (50, -118 - bob), 5, mix(COAT_HORSE, LIGHT, 0.4), outline=False)
    _poly(ctx, [(30, -120 - bob), (60, -158 - bob), (84, -150 - bob), (66, -100 - bob)], COAT_HORSE)
    _seg(ctx, (40, -116 - bob), (66, -158 - bob), 7, MANE, outline=False)
    _poly(ctx, [(70, -164 - bob), (98, -150 - bob), (106, -134 - bob), (96, -128 - bob), (74, -134 - bob)], COAT_HORSE)
    _circle(ctx, 88, -144 - bob, 2.6, (0.05, 0.03, 0.02), outline=False)
    _leg_jointed(ctx, (-40, -74 - bob), amp * math.sin(TAU * ph), COAT_HORSE, dark)
    _leg_jointed(ctx, (52, -74 - bob), amp * math.sin(TAU * ph), COAT_HORSE, dark)
    _poly(ctx, [(-34, -124 - bob), (26, -124 - bob), (22, -106 - bob), (-30, -106 - bob)], cloth, lw=1.5)
    _seg(ctx, (-34, -107 - bob), (22, -107 - bob), 3, trim, outline=False)


def _full(ctx, kit, anim, ph, expr, mouth):
    attack = anim == "attack"
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    cloth = hex2rgb(kit.get("mau_ao", "#37474F"))
    armor = hex2rgb(kit.get("mau_giap", "#546E7A"))
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    flag = hex2rgb(kit.get("mau_co", "#B71C1C"))
    rot = -80 * min(1.0, ph * 1.2) if anim == "die" else (-80 if anim == "dead" else 0.0)
    _shadow(ctx, 0, 0, 120)
    ctx.save()
    if anim in ("die", "dead"):
        ctx.translate(-30, 0); ctx.rotate(math.radians(rot)); ctx.translate(30, 0)
    _horse(ctx, kit, anim, ph)

    b = _bob(anim, ph)
    hip, sh, hd, R = (-4, -126 - b), (-6, -158 - b), (-2, -180 - b), 13
    k = math.sin(math.pi * ph) if attack else 0.0
    if attack:
        hand = (sh[0] + 26 + 28 * k, sh[1] + 14 - 6 * k); ang = 92 - 4 * k
    else:
        hand = (sh[0] + 14, sh[1] + 30); ang = 160
    elbow = ((sh[0] + hand[0]) / 2, (sh[1] + hand[1]) / 2 + 6)
    d = (math.sin(math.radians(ang)), math.cos(math.radians(ang)))
    n = (-d[1], d[0])

    _seg(ctx, sh, (sh[0] - 10, sh[1] + 28), 8, shade(cloth, 0.6))
    _seg(ctx, (hip[0] + 18, hip[1] + 6), (hip[0] + 28, hip[1] + 24), 9, shade(cloth, 0.55))
    torso = [(hip[0] - 13, hip[1]), (hip[0] + 13, hip[1]), (sh[0] + 12, sh[1]), (sh[0] - 12, sh[1])]
    _plate(ctx, torso, armor, lw=1.8)
    # đường nối giáp (dải lamellar) và tấm vai
    for i in range(3):
        yy = sh[1] + 8 + i * 9
        _seg(ctx, (sh[0] - 11, yy), (hip[0] + 11, yy + 2), 1.2, shade(armor, 0.65), outline=False)
    _poly(ctx, [(sh[0] - 14, sh[1] - 2), (sh[0] - 4, sh[1] - 4), (sh[0] - 4, sh[1] + 6), (sh[0] - 15, sh[1] + 8)],
          shade(armor, 0.9), lw=1.5)
    _poly(ctx, [(hip[0] - 14, hip[1] - 2), (hip[0] + 14, hip[1] - 2), (hip[0] + 16, hip[1] + 14), (hip[0] - 16, hip[1] + 14)],
          shade(cloth, 0.9), lw=1.5)
    _seg(ctx, (sh[0] - 9, sh[1] + 4), (sh[0] + 9, sh[1] + 4), 2, trim, outline=False)
    _seg(ctx, hip, (hip[0] + 16, hip[1] + 6), 10, cloth)
    _seg(ctx, (hip[0] + 16, hip[1] + 6), (hip[0] + 28, hip[1] + 24), 9, cloth)
    _seg(ctx, (hip[0] + 22, hip[1] + 26), (hip[0] + 34, hip[1] + 26), 4, (0.15, 0.10, 0.07), outline=False)
    _poly(ctx, [(hip[0] + 24, hip[1] + 22), (hip[0] + 33, hip[1] + 22), (hip[0] + 33, hip[1] + 27), (hip[0] + 24, hip[1] + 27)],
          (0.15, 0.10, 0.07), lw=1)
    _face(ctx, hd[0], hd[1], R, skin, expr, mouth, beard=True)
    _helmet(ctx, hd[0], hd[1], R, kit)
    _seg(ctx, sh, elbow, 8, armor)
    _seg(ctx, elbow, hand, 7, cloth)
    _circle(ctx, hand[0], hand[1], 3.6, skin, lw=1)
    butt = (hand[0] - d[0] * 40, hand[1] - d[1] * 40)
    tip = (hand[0] + d[0] * 130, hand[1] + d[1] * 130)
    _seg(ctx, butt, tip, 3.5, WOOD)
    _poly(ctx, [(tip[0] + d[0] * 14, tip[1] + d[1] * 14),
                (tip[0] + n[0] * 4, tip[1] + n[1] * 4), (tip[0] - n[0] * 4, tip[1] - n[1] * 4)], IRON, lw=1.2)
    m = (hand[0] + d[0] * 58, hand[1] + d[1] * 58)
    w = math.sin(TAU * ph) * 4
    pts = [(m[0] + d[0] * 6, m[1] + d[1] * 6),
           (m[0] + n[0] * 40 + d[0] * (w - 2), m[1] + n[1] * 40 + d[1] * (w - 2)),
           (m[0] + n[0] * 36 - d[0] * 16, m[1] + n[1] * 36 - d[1] * 16),
           (m[0] - d[0] * 14, m[1] - d[1] * 14)]
    _poly(ctx, pts, flag, lw=1.2)
    txt = kit.get("chu_tren_co") or ""
    if txt:
        ctx.select_font_face("Noto Serif CJK SC", 0, 1)
        ctx.set_font_size(11)
        ext = ctx.text_extents(txt)
        cx = m[0] + n[0] * 20; cy = m[1] + n[1] * 20
        ctx.move_to(cx - ext.width / 2, cy + ext.height / 2)
        _c(ctx, (1, 0.92, 0.55)); ctx.show_text(txt)
    ctx.restore()


# ---------------------------------------------------------------- bust
def _bust(ctx, kit, expr, mouth, ph):
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    armor = hex2rgb(kit.get("mau_giap", "#546E7A"))
    cloth = hex2rgb(kit.get("mau_ao", "#37474F"))
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    _plate(ctx, [(-60, 34), (-64, -4), (-44, -22), (-16, -30), (16, -30), (44, -22), (64, -4), (60, 34)], armor, lw=2.2)
    for i in range(3):
        _seg(ctx, (-50, 4 + i * 10), (50, 4 + i * 10), 1, shade(armor, 0.7), outline=False)
    _seg(ctx, (-58, -4), (-40, -20), 3, trim, outline=False)
    _seg(ctx, (58, -4), (40, -20), 3, trim, outline=False)
    _poly(ctx, [(-12, -30), (12, -30), (14, -16), (-14, -16)], shade(skin, 0.8), lw=1.5)
    _poly(ctx, [(-24, -30), (24, -30), (12, -14), (-12, -14)], cloth, lw=1.5)
    _face(ctx, 0, -38, 30, skin, expr, mouth, beard=True)
    _helmet(ctx, 0, -38, 30, kit)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc chạm đất, 100 đơn vị = 1,8 m.
       view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
       anim: idle | walk | run | attack | die | dead ; expr: neutral | angry | determined | sad | shout | smile | fear
       mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    if expr not in EXPR:
        expr = "neutral"
    ph = ph % 1.0
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, expr, mouth, ph)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
