# -*- coding: utf-8 -*-
"""NV044 – Khúc Thừa Dụ (Tiết độ sứ, 905–930): hào trưởng phúc hậu, khăn xếp, áo bào tím, kiếm thẳng."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

TAU = math.tau
META = {"id": "NV044", "ten": "Khúc Thừa Dụ", "height": 1.0}

ROBE = hex2rgb("#6C3483")
HAIR = (0.22, 0.19, 0.17)
TURBAN = (0.20, 0.11, 0.24)
SHADOW = (0.05, 0.03, 0.08)
TROUSER = (0.88, 0.85, 0.78)
STEEL = (0.82, 0.84, 0.88)
LIGHT = (1.0, 0.93, 0.85)

# (lông mày trong, lông mày ngoài, độ mở mắt, độ cong miệng)
EXPR = {"neutral": (0.0, 0.0, 1.0, 0.3), "smile": (-0.8, 0.8, 0.5, 1.4),
        "angry": (2.6, -1.4, 0.8, -1.2), "determined": (1.4, -0.4, 0.7, -0.6),
        "sad": (-2.2, 1.6, 0.65, -1.4), "shout": (2.4, -1.1, 1.15, -0.6),
        "fear": (-2.4, -1.6, 1.5, -0.6)}
MOUTH = {"A": (7.0, 6.6), "E": (8.0, 3.6), "I": (8.2, 2.2), "O": (4.6, 5.8),
         "U": (3.0, 3.4), "F": (6.8, 2.0)}


def _rgba(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _ell(ctx, x, y, rx, ry, c, outline=True, lw=1.0, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _rgba(ctx, c, a)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _rgba(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _crescent(ctx, x, y, rx, ry, a0, a1, inset, c, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, math.radians(a0), math.radians(a1))
    m = math.radians((a0 + a1) / 2)
    ctx.curve_to(inset * math.cos(m) + 0.2 * math.sin(m), inset * math.sin(m) - 0.2 * math.cos(m),
                 inset * math.cos(m) - 0.2 * math.sin(m), inset * math.sin(m) + 0.2 * math.cos(m),
                 math.cos(math.radians(a0)), math.sin(math.radians(a0)))
    ctx.restore()
    _rgba(ctx, c, a); ctx.fill()


def _mouth(ctx, mouth, expr, cv, skin):
    if mouth == "X" and expr == "shout":
        mouth = "A"
    if mouth == "X" and expr == "fear":
        mouth = "O"
    mx, my = 6.6, 8.6
    lip = shade(skin, 0.5)
    if mouth not in MOUTH:
        ctx.move_to(mx - 3.4, my - 0.9 * cv)
        ctx.curve_to(mx - 1.2, my + 0.9 * cv, mx + 1.2, my + 0.9 * cv, mx + 3.2, my - 0.9 * cv)
        ctx.set_line_width(1.1); _rgba(ctx, OUTLINE); ctx.stroke()
        return my - 0.6, my + 0.9
    w, h = MOUTH[mouth]
    if expr == "shout":
        w, h = w * 1.1, h * 1.2
    c = -0.35 * cv
    top, bot = my - h * 0.4, my + h * 0.6
    ctx.move_to(mx - w / 2, my + c)
    ctx.curve_to(mx - w / 4, top - 0.5, mx + w / 4, top - 0.5, mx + w / 2, my + c)
    ctx.curve_to(mx + w / 4, bot + 0.7, mx - w / 4, bot + 0.7, mx - w / 2, my + c)
    ctx.close_path()
    _rgba(ctx, (0.30, 0.06, 0.07)); ctx.fill_preserve()
    ctx.set_line_width(1.6 if mouth in ("U", "O") else 1.1); _rgba(ctx, lip); ctx.stroke()
    if mouth in ("A", "E", "I", "F"):
        th = min(1.6, h * 0.45)
        ctx.move_to(mx - w * 0.36, top + 0.2); ctx.line_to(mx + w * 0.36, top + 0.2)
        ctx.line_to(mx + w * 0.3, top + th); ctx.line_to(mx - w * 0.3, top + th)
        ctx.close_path(); _rgba(ctx, (0.97, 0.95, 0.88)); ctx.fill()
    if mouth in ("A", "O"):
        _ell(ctx, mx, bot - h * 0.2, w * 0.3, h * 0.18, (0.85, 0.38, 0.38), outline=False)
    if mouth == "F":
        _ell(ctx, mx, my + h * 0.55, w * 0.42, 0.9, mix(skin, (0.8, 0.4, 0.4), 0.5), outline=False)
    return top, bot


def _head(ctx, x, y, s, skin, expr="neutral", mouth="X", blink=False, closed=False):
    bi, bo, eo, cv = EXPR.get(expr, EXPR["neutral"])
    if blink or closed:
        eo = 0.0
    dark = shade(skin, 0.66)
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _poly(ctx, [(-10.0, -1), (-4, -4.5), (-4.5, 1), (-8.8, 4)], HAIR, lw=0.8)
    _ell(ctx, 0.6, 0.6, 10.0, 11.2, skin, lw=1.1)
    _crescent(ctx, 0.6, 0.6, 10.0, 11.2, 95, 250, -0.25, dark, 0.75)
    _crescent(ctx, 0.6, 0.6, 10.0, 11.2, -60, 20, 0.75, LIGHT, 0.35)
    _ell(ctx, 4.4, -4.6, 6.5, 1.3, dark, outline=False, a=0.45)          # bóng khăn đổ lên trán
    _ell(ctx, 4.6, 4.2, 2.3, 1.5, (0.88, 0.45, 0.40), outline=False, a=0.35)
    _ell(ctx, -3.0, 1.2, 2.0, 2.8, shade(skin, 0.85), lw=0.8)
    ctx.move_to(-3.1, -0.3); ctx.curve_to(-2.0, 0.4, -2.2, 1.9, -3.1, 2.5)
    ctx.set_line_width(0.5); _rgba(ctx, OUTLINE); ctx.stroke()
    for ex, sx in ((4.2, 1.0), (7.9, 0.4)):
        ey = -1.0
        if eo < 0.15:
            ctx.move_to(ex - 1.8 * sx, ey); ctx.curve_to(ex - 0.6 * sx, ey + 0.9, ex + 0.6 * sx, ey + 0.9, ex + 1.8 * sx, ey)
            ctx.set_line_width(0.9); _rgba(ctx, OUTLINE); ctx.stroke()
            continue
        _ell(ctx, ex, ey, 1.9 * sx, 1.25 * eo, (0.98, 0.96, 0.90), lw=0.55)
        pr = 0.7 if expr == "fear" else 1.0
        _ell(ctx, ex + 0.45 * sx, ey + 0.05, pr * sx, min(pr, 1.1 * eo), (0.10, 0.06, 0.04), outline=False)
        _circle(ctx, ex + 0.7 * sx, ey - 0.35, 0.32, (1, 1, 1), outline=False)
        ctx.move_to(ex - 1.9 * sx, ey - 0.9 * eo)
        ctx.curve_to(ex - 0.6 * sx, ey - 1.6 * eo, ex + 0.6 * sx, ey - 1.6 * eo, ex + 1.9 * sx, ey - 0.6 * eo)
        ctx.set_line_width(0.75); _rgba(ctx, OUTLINE); ctx.stroke()
        if expr == "smile":
            ctx.move_to(ex - 1.6 * sx, ey + 1.4); ctx.curve_to(ex, ey + 2.0, ex, ey + 2.0, ex + 1.6 * sx, ey + 1.4)
            ctx.set_line_width(0.5); _rgba(ctx, shade(skin, 0.6)); ctx.stroke()
    yb = -3.9
    _seg(ctx, (1.8, yb - 0.4 + bo * 0.6), (6.2, yb + bi * 0.6), 2.5, HAIR, outline=False)
    _seg(ctx, (7.3, yb + bi * 0.6 + 0.1), (8.8, yb + bo * 0.4), 1.6, HAIR, outline=False)
    if expr in ("angry", "determined", "shout"):
        _seg(ctx, (6.8, -3.4), (7.0, -2.0), 0.6, shade(skin, 0.55), outline=False)
    if expr in ("sad", "fear"):
        _seg(ctx, (3.6, -6.0), (6.0, -5.6), 0.45, shade(skin, 0.6), outline=False)
    _poly(ctx, [(9.4, -1.2), (12.4, 3.0), (11.6, 4.2), (9.5, 4.1)], skin, lw=0.7)
    _ell(ctx, 10.7, 3.6, 1.3, 0.8, shade(skin, 0.75), outline=False)
    top, bot = _mouth(ctx, mouth, expr, cv, skin)
    mx = 6.6
    my_ = min(top - 1.3, 5.6)                 # ria mảnh nằm hẳn trên môi
    _poly(ctx, [(mx, my_ - 0.6), (mx + 2.0, my_ - 0.5), (mx + 3.0, my_ + 0.5), (mx + 1.0, my_ + 0.1),
                (mx - 1.0, my_ + 0.1), (mx - 2.8, my_ + 0.6), (mx - 2.1, my_ - 0.4)], HAIR, lw=0.4)
    cy = max(bot + 2.0, 11.0)                 # chòm râu tách xa môi dưới
    _poly(ctx, [(mx - 1.2, cy), (mx + 1.3, cy - 0.2), (mx + 0.8, cy + 3.0), (mx + 0.1, cy + 4.0), (mx - 0.7, cy + 2.8)],
          HAIR, lw=0.5)
    _seg(ctx, (mx - 0.2, cy + 0.8), (mx + 0.2, cy + 3.2), 0.4, mix(HAIR, (0.9, 0.9, 0.9), 0.5), outline=False)
    # khăn xếp: mép trước nâng lên để lộ lông mày
    ctx.move_to(-10.6, 1.0)
    ctx.curve_to(-11.8, -9.5, -4.0, -15.6, 2.0, -15.0)
    ctx.curve_to(8.5, -14.5, 11.5, -10.0, 10.4, -6.0)
    ctx.curve_to(4.0, -8.0, -3.5, -6.0, -10.6, 1.0)
    ctx.close_path()
    _rgba(ctx, TURBAN); ctx.fill_preserve(); ctx.set_line_width(1.1); _rgba(ctx, OUTLINE); ctx.stroke()
    ctx.move_to(-10.2, -1.0); ctx.curve_to(-10.5, -8.5, -6.0, -12.5, -2.5, -13.6)
    ctx.curve_to(-6.0, -9.5, -7.5, -5.0, -9.6, 0.2); ctx.close_path()
    _rgba(ctx, SHADOW, 0.55); ctx.fill()
    ctx.move_to(-1.0, -14.0); ctx.curve_to(4.0, -14.7, 8.5, -12.5, 9.6, -8.8)
    ctx.curve_to(6.5, -11.0, 2.5, -12.0, -1.0, -14.0); ctx.close_path()
    _rgba(ctx, mix(TURBAN, (1, 0.9, 1), 0.35)); ctx.fill()
    _rgba(ctx, mix(TURBAN, ROBE, 0.75)); ctx.set_line_width(0.7)
    for i in range(3):
        ctx.move_to(-8.0 + i * 4.0, -4.6 - i * 1.0)
        ctx.curve_to(-5.0 + i * 4.5, -8.6, -1.0 + i * 4.0, -10.6, 3.0 + i * 3.0, -11.6 + i * 0.5)
        ctx.stroke()
    ctx.restore()


def _sword(ctx, hand, ang, trim):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    tip = (hand[0] + d[0] * 46, hand[1] + d[1] * 46)
    base = (hand[0] + d[0] * 5, hand[1] + d[1] * 5)
    _seg(ctx, base, tip, 3.4, STEEL)
    _seg(ctx, (base[0] + n[0] * 0.6, base[1] + n[1] * 0.6), (tip[0] + n[0] * 0.6, tip[1] + n[1] * 0.6), 0.8,
         (1, 1, 1), outline=False)
    _seg(ctx, (hand[0] - d[0] * 7, hand[1] - d[1] * 7), base, 2.8, (0.25, 0.12, 0.08))
    _seg(ctx, (base[0] - n[0] * 5, base[1] - n[1] * 5), (base[0] + n[0] * 5, base[1] + n[1] * 5), 2.2, trim)


def _full(ctx, kit, anim, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#c68e5a"))
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    belt = hex2rgb(kit.get("mau_giap", "#5D4037"))
    p = pose(anim, ph, "slash")
    k = 1.0 if anim == "dead" else (min(1.0, ph * 1.3) if anim == "die" else 0.0)
    _ell(ctx, -30 * k + 3, 0, 24 + 36 * k, 4 + 2 * k, SHADOW, outline=False, a=0.3)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    walk = anim in ("walk", "run")
    s = math.sin(TAU * ph)
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    shrug = 1.2 * abs(s) if walk else (0.6 * s if anim == "idle" else 0)
    sh = _pt(hip, 180 + lean, 30 + shrug)
    head = _pt(sh, 180 + lean - (2 * s if walk else 0), 14)
    armF, armB = p["armF"], p["armB"]
    if walk:
        armF = (10 + 24 * s, 22)
        armB = (10 - 24 * s, 28)

    def leg(lg, dark):
        kn = _pt(hip, lg[0], 25); f = _pt(kn, lg[0] - lg[1], 24)
        col = shade(TROUSER, 0.72 if dark else 1.0)
        _seg(ctx, hip, kn, 9, col); _seg(ctx, kn, f, 8, col)
        _poly(ctx, [(f[0] - 4, f[1] - 3), (f[0] + 8, f[1] - 3), (f[0] + 11, f[1] - 5), (f[0] + 10, f[1] + 2),
                    (f[0] - 4, f[1] + 2)], (0.10, 0.08, 0.07), lw=1)
        return kn

    def arm(a, dark):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 14)
        col = shade(ROBE, 0.66 if dark else 1.0)
        _seg(ctx, sh, e, 9, col); _seg(ctx, e, _pt(e, a[0] + a[1], 10), 9, col)
        _seg(ctx, _pt(e, a[0] + a[1], 9.2), _pt(e, a[0] + a[1], 10.6), 9, trim, outline=False)
        sk = shade(skin, 0.8 if dark else 1.0)
        _seg(ctx, _pt(e, a[0] + a[1], 10.6), h, 4.5, sk)
        _circle(ctx, h[0], h[1], 3.2, sk, lw=1)
        return h, a[0] + a[1]

    flut = 4 * s if walk else 0
    if anim != "attack":                 # bao kiếm treo gần thẳng sau đùi
        sb = (hip[0] - 9, hip[1] + 2)
        st = (hip[0] - 17 - 0.5 * flut, hip[1] + 30)
        _seg(ctx, sb, st, 4.2, (0.30, 0.16, 0.10))
        _seg(ctx, _pt(st, 180 - 15, 0.1), _pt(st, 180 - 15, 4), 4.6, trim)
    hB, aB = arm(armB, True)
    if anim == "attack":
        _sword(ctx, hB, aB, trim)
    kB = leg(p["legB"], True)
    kF = leg(p["legF"], False)
    hem = hip[1] + 38 + (abs(s) * 1.5 if walk else 0)
    fx = max(kF[0], kB[0]) + 10 + flut; bx = min(kF[0], kB[0]) - 10 - abs(flut)
    midh = ((fx + bx) / 2, hem + (1.5 * s if walk else 0))
    _poly(ctx, [(hip[0] - 13, hip[1] - 2), (hip[0] + 13, hip[1] - 2), (fx, hem), midh, (bx, hem)], shade(ROBE, 0.92))
    _poly(ctx, [(hip[0] - 12, hip[1] - 1), (hip[0] - 2, hip[1] - 1), (midh[0] - 3, midh[1] - 1), (bx + 1, hem - 1)],
          shade(ROBE, 0.62), outline=False)
    _seg(ctx, (bx + 1, hem - 1.5), midh, 3, trim, outline=False)
    _seg(ctx, midh, (fx - 1, hem - 1.5), 3, trim, outline=False)
    _seg(ctx, (hip[0] + 6, hip[1]), (fx - 4, hem - 2), 2, trim, outline=False)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    torso = [(hip[0] - 13 * n[0], hip[1] - 13 * n[1]), (hip[0] + 13 * n[0], hip[1] + 13 * n[1]),
             (mid[0] + 15 * n[0], mid[1] + 15 * n[1]),
             (sh[0] + 11 * n[0], sh[1] + 11 * n[1]), (sh[0] - 11 * n[0], sh[1] - 11 * n[1])]
    _poly(ctx, torso, ROBE)
    _poly(ctx, [(torso[0][0] + 1, torso[0][1] - 1), (hip[0] - 3 * n[0], hip[1] - 1),
                (sh[0] - 3 * n[0], sh[1] + 1), (torso[4][0] + 1, torso[4][1] + 1)], shade(ROBE, 0.66), outline=False)
    _seg(ctx, (mid[0] + 12 * n[0], mid[1] - 6), (sh[0] + 8 * n[0], sh[1] + 3), 2, mix(ROBE, LIGHT, 0.45), outline=False)
    _seg(ctx, (sh[0] - 4, sh[1]), (mid[0] + 8 * n[0], mid[1] + 2), 3.5, trim)
    _seg(ctx, (sh[0] + 3, sh[1] - 1), (sh[0] - 1, sh[1] + 6), 2.5, (0.95, 0.93, 0.88), outline=False)
    _seg(ctx, (hip[0] - 13, hip[1] - 2), (hip[0] + 14, hip[1] - 2), 4.5, belt)
    _circle(ctx, hip[0] + 8, hip[1] - 2, 2.3, (0.35, 0.65, 0.45), lw=0.8)
    if anim != "attack":
        _seg(ctx, (hip[0] - 5, hip[1] - 1), (hip[0] - 9, hip[1] - 7), 2.6, (0.25, 0.12, 0.08))
    _seg(ctx, sh, _pt(sh, 180 + lean, 6), 7, shade(skin, 0.75))
    if anim in ("die", "dead"):
        expr = "fear" if anim == "die" else "sad"
    elif anim == "attack" and expr == "neutral":
        expr = "shout" if 0.3 < ph < 0.65 else "determined"
    blink = anim == "idle" and (ph % 0.5) > 0.47
    _head(ctx, head[0], head[1] - 1, 1.0, skin, expr, mouth, blink, closed=(anim == "dead"))
    arm(armF, False)
    ctx.restore()


def _bust(ctx, kit, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#c68e5a"))
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    br = math.sin(TAU * ph)
    nod = 0.9 * math.sin(TAU * ph * 2) if mouth != "X" else 0.4 * br
    fwd = {"angry": 3, "shout": 5, "fear": -4, "sad": -1}.get(expr, 0)
    drop = {"sad": 3, "fear": -1, "shout": -2}.get(expr, 0)
    sq = {"fear": 3, "shout": 1}.get(expr, 0)
    ctx.save()
    ctx.translate(0, -1.0 * br)
    body = [(-54, 52), (-50, -2 - drop * 0.5 - sq), (-30, -16), (28, -16), (46, -4 - drop * 0.5 - sq), (52, 52)]
    _poly(ctx, body, ROBE, lw=2)
    _poly(ctx, [(-53, 51), (-49, -1 - drop * 0.5 - sq), (-30, -15), (-7, -15), (-14, 51)], shade(ROBE, 0.68),
          outline=False)
    _seg(ctx, (20, -14), (44, -3 - drop * 0.5 - sq), 2.5, mix(ROBE, LIGHT, 0.4), outline=False)
    _ell(ctx, 28, 8, 12, 20, LIGHT, outline=False, a=0.14)
    _poly(ctx, [(-12, -16), (12, -16), (24, 30), (16, 34)], (0.95, 0.93, 0.88), lw=1.2)
    _seg(ctx, (-14, -15), (22, 36), 6, trim)
    _seg(ctx, (14, -15), (4, 6), 5, trim)
    _seg(ctx, (-40, 48), (44, 48), 7, hex2rgb(kit.get("mau_giap", "#5D4037")))
    _poly(ctx, [(-10 + fwd, -34 + drop), (10 + fwd, -34 + drop), (11, -14), (-11, -14)], shade(skin, 0.78), lw=1.5)
    _poly(ctx, [(-9 + fwd, -33 + drop), (2 + fwd, -33 + drop), (-1, -15), (-10, -15)], shade(skin, 0.6), outline=False)
    _ell(ctx, 4 + fwd, -31 + drop, 9, 3, shade(skin, 0.5), outline=False, a=0.6)   # bóng cằm đổ xuống cổ
    blink = (ph % 0.5) > 0.47 and expr not in ("fear", "shout")
    _head(ctx, 1 + fwd, -56 + nod + drop, 2.7, skin, expr, mouth, blink)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 = 1,8 m.
       view="bust": nửa người, gốc giữa ngực, đầu cao ~60 đơn vị."""
    ph = ph % 1.0
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
