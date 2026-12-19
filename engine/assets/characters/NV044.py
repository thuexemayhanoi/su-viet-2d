# -*- coding: utf-8 -*-
"""NV044 – Khúc Thừa Dụ (Tiết độ sứ, 905–930): hào trưởng phúc hậu, khăn xếp, áo bào tím, kiếm thẳng."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

TAU = math.tau
META = {"id": "NV044", "ten": "Khúc Thừa Dụ", "height": 1.0}

ROBE = hex2rgb("#6C3483")
HAIR = (0.30, 0.27, 0.25)
TURBAN = (0.20, 0.11, 0.24)
SHADOW = (0.05, 0.03, 0.08)
TROUSER = (0.88, 0.85, 0.78)
STEEL = (0.82, 0.84, 0.88)
LIGHT = (1.0, 0.93, 0.85)

# (lông mày trong, lông mày ngoài, độ mở mắt, độ cong miệng)
EXPR = {"neutral": (0.0, 0.0, 1.0, 0.3), "smile": (-0.5, 0.5, 0.55, 1.2),
        "angry": (2.0, -1.0, 0.8, -1.0), "determined": (1.1, -0.3, 0.75, -0.5),
        "sad": (-1.8, 1.2, 0.7, -1.2), "shout": (1.8, -0.8, 1.15, -0.6),
        "fear": (-2.0, -1.2, 1.45, -0.6)}
MOUTH = {"A": (4.2, 3.8), "E": (4.6, 2.2), "I": (4.8, 1.3), "O": (3.0, 3.4),
         "U": (2.0, 2.2), "F": (4.0, 1.3)}


def _rgba(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _ell(ctx, x, y, rx, ry, c, outline=True, lw=1.0, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _rgba(ctx, c, a)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _rgba(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()


def _mouth_path(ctx, mx, my, w, h, c):
    ctx.move_to(mx - w / 2, my + c)
    ctx.curve_to(mx - w / 4, my - h * 0.4, mx + w / 4, my - h * 0.4, mx + w / 2, my + c)
    ctx.curve_to(mx + w / 4, my + h * 0.8, mx - w / 4, my + h * 0.8, mx - w / 2, my + c)
    ctx.close_path()


def _mouth(ctx, mouth, expr, cv, skin):
    if mouth == "X" and expr == "shout":
        mouth = "A"
    if mouth == "X" and expr == "fear":
        mouth = "O"
    mx, my = 7.0, 7.4
    lip = shade(skin, 0.62)
    if mouth not in MOUTH:
        ctx.move_to(mx - 2.6, my - 0.8 * cv)
        ctx.curve_to(mx - 0.9, my + 0.7 * cv, mx + 0.9, my + 0.7 * cv, mx + 2.4, my - 0.8 * cv)
        ctx.set_line_width(0.85); _rgba(ctx, OUTLINE); ctx.stroke()
        _ell(ctx, mx, my + 1.4, 1.4, 0.45, lip, outline=False, a=0.6)
        return my - 0.6, my + 0.8
    w, h = MOUTH[mouth]
    if expr == "shout":
        w, h = w * 1.15, h * 1.35
    if mouth == "U":
        mx += 0.7
    c = -0.35 * cv
    ctx.save()
    _mouth_path(ctx, mx, my, w, h, c)
    _rgba(ctx, (0.30, 0.06, 0.07)); ctx.fill_preserve(); ctx.clip()
    if mouth in ("A", "E", "I", "F"):
        _rgba(ctx, (0.97, 0.95, 0.88)); ctx.rectangle(mx - w / 2, my - h * 0.5, w, min(1.1, h * 0.45) + h * 0.1); ctx.fill()
    if mouth in ("A", "O"):
        _ell(ctx, mx, my + h * 0.65, w * 0.33, h * 0.3, (0.82, 0.36, 0.36), outline=False)
    ctx.restore()
    _mouth_path(ctx, mx, my, w, h, c)
    ctx.set_line_width(1.3 if mouth in ("U", "O") else 0.8); _rgba(ctx, lip); ctx.stroke()
    if mouth == "F":
        _ell(ctx, mx, my + h * 0.5, w * 0.42, 0.75, mix(skin, (0.8, 0.4, 0.4), 0.45), outline=False)
    return my - h * 0.4, my + h * 0.8


def _head(ctx, x, y, s, skin, expr="neutral", mouth="X", blink=False, closed=False):
    bi, bo, eo, cv = EXPR.get(expr, EXPR["neutral"])
    if blink or closed:
        eo = 0.0
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _poly(ctx, [(-10.0, -1), (-4, -4.5), (-4.5, 1), (-8.8, 4)], HAIR, lw=0.8)
    _ell(ctx, 0.6, 0.4, 10.0, 10.8, skin, lw=1.1)
    ctx.save(); ctx.translate(0.6, 0.4); ctx.scale(10.0, 10.8); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.save(); ctx.clip()
    _ell(ctx, -7.5, 2.0, 8.0, 13.0, shade(skin, 0.7), outline=False, a=0.55)
    _ell(ctx, 3.0, 11.5, 9.0, 3.0, shade(skin, 0.68), outline=False, a=0.5)
    _ell(ctx, 6.5, -4.0, 3.5, 2.2, LIGHT, outline=False, a=0.3)
    _ell(ctx, 11.5, 0.0, 1.6, 9.0, LIGHT, outline=False, a=0.25)      # viền sáng phía trước
    ctx.restore()
    _ell(ctx, 5.2, 4.0, 2.4, 1.6, (0.88, 0.45, 0.40), outline=False, a=0.35)
    _ell(ctx, -2.5, 1.2, 2.2, 3.0, shade(skin, 0.85), lw=0.8)
    ctx.move_to(-2.6, -0.4); ctx.curve_to(-1.4, 0.4, -1.6, 2.0, -2.6, 2.6)
    ctx.set_line_width(0.5); _rgba(ctx, OUTLINE); ctx.stroke()
    # mắt gần + mắt xa nhỏ, không đè mũi
    for ex, sx in ((4.6, 1.0), (8.2, 0.42)):
        ey = -1.2
        if eo < 0.15:
            ctx.move_to(ex - 1.8 * sx, ey); ctx.curve_to(ex - 0.6 * sx, ey + 0.9, ex + 0.6 * sx, ey + 0.9, ex + 1.8 * sx, ey)
            ctx.set_line_width(0.75); _rgba(ctx, OUTLINE); ctx.stroke()
        else:
            _ell(ctx, ex, ey, 1.9 * sx, 1.25 * eo, (0.98, 0.96, 0.90), lw=0.55)
            pr = 0.75 if expr == "fear" else 1.0
            _ell(ctx, ex + 0.45 * sx, ey + 0.05, pr * sx, min(pr, 1.1 * eo), (0.10, 0.06, 0.04), outline=False)
            _circle(ctx, ex + 0.75 * sx, ey - 0.35, 0.32, (1, 1, 1), outline=False)
            ctx.move_to(ex - 1.9 * sx, ey - 0.9 * eo); ctx.curve_to(ex - 0.6 * sx, ey - 1.6 * eo, ex + 0.6 * sx, ey - 1.6 * eo, ex + 1.9 * sx, ey - 0.6 * eo)
            ctx.set_line_width(0.6); _rgba(ctx, OUTLINE); ctx.stroke()
            if expr == "smile":
                ctx.move_to(ex - 1.6 * sx, ey + 1.4); ctx.curve_to(ex, ey + 2.0, ex, ey + 2.0, ex + 1.6 * sx, ey + 1.4)
                ctx.set_line_width(0.45); _rgba(ctx, shade(skin, 0.6)); ctx.stroke()
    yb = -4.6
    _seg(ctx, (2.4, yb + bo), (6.6, yb + bi), 1.9, HAIR, outline=False)
    _seg(ctx, (7.6, yb + bi + 0.2), (9.0, yb + bo * 0.6 + 0.3), 1.3, HAIR, outline=False)
    if expr in ("angry", "determined", "shout"):
        _seg(ctx, (7.0, -3.8), (7.2, -2.4), 0.5, shade(skin, 0.6), outline=False)
    if expr in ("sad", "fear"):
        _seg(ctx, (4.0, -6.8), (6.4, -6.3), 0.4, shade(skin, 0.65), outline=False)
    # mũi to, tròn
    _poly(ctx, [(9.0, -1.6), (12.0, 3.0), (11.3, 4.1), (9.2, 4.0)], skin, lw=0.7)
    _ell(ctx, 10.4, 3.5, 1.3, 0.8, shade(skin, 0.78), outline=False)
    ctx.move_to(9.2, 4.6); ctx.curve_to(8.8, 5.4, 8.4, 5.9, 7.8, 6.0)
    ctx.set_line_width(0.4); _rgba(ctx, shade(skin, 0.6)); ctx.stroke()
    top, bot = _mouth(ctx, mouth, expr, cv, skin)
    mx = 7.0
    my_ = top - 0.9          # ria mép nằm trên miệng, không che
    _poly(ctx, [(mx, my_ - 1.0), (mx + 2.3, my_ - 0.8), (mx + 3.0, my_ + 0.7), (mx + 1.2, my_ + 0.1),
                (mx - 1.2, my_ + 0.1), (mx - 3.0, my_ + 0.9), (mx - 2.4, my_ - 0.7)], HAIR, lw=0.5)
    cy = max(bot + 0.9, 9.0)
    _poly(ctx, [(mx - 1.6, cy), (mx + 1.7, cy - 0.2), (mx + 0.9, cy + 3.4), (mx + 0.1, cy + 4.4), (mx - 0.8, cy + 3.2)],
          HAIR, lw=0.5)
    _seg(ctx, (mx - 0.3, cy + 0.8), (mx + 0.2, cy + 3.6), 0.4, mix(HAIR, (0.9, 0.9, 0.9), 0.5), outline=False)

    def turban():
        ctx.move_to(-10.6, 1.0)
        ctx.curve_to(-11.8, -9.5, -4.0, -15.0, 2.0, -14.5)
        ctx.curve_to(8.5, -14.0, 11.5, -9.0, 10.4, -4.6)
        ctx.curve_to(4.0, -7.0, -3.5, -5.2, -10.6, 1.0)
        ctx.close_path()
    turban(); _rgba(ctx, TURBAN); ctx.fill_preserve(); ctx.set_line_width(1.1); _rgba(ctx, OUTLINE); ctx.stroke()
    ctx.save(); turban(); ctx.clip()
    for i in range(6):
        ctx.move_to(-14 + i * 4.2, 0); ctx.curve_to(-11 + i * 4.2, -6, -9 + i * 4.2, -10, -6 + i * 4.2, -17)
        ctx.set_line_width(0.7); _rgba(ctx, mix(TURBAN, ROBE, 0.7)); ctx.stroke()
    _ell(ctx, 4.5, -11.5, 6.0, 2.5, (1, 0.9, 1), outline=False, a=0.2)
    _ell(ctx, -8.0, -4.0, 5.0, 8.0, SHADOW, outline=False, a=0.4)
    ctx.restore()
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
    _circle(ctx, hand[0] - d[0] * 8, hand[1] - d[1] * 8, 1.8, trim, lw=0.8)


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
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    nodg = 3 * math.sin(TAU * ph * 2) if anim in ("walk", "run") else 0
    head = _pt(sh, 180 + lean + nodg, 14)

    def leg(lg, dark):
        kn = _pt(hip, lg[0], 25); f = _pt(kn, lg[0] - lg[1], 24)
        col = shade(TROUSER, 0.75 if dark else 1.0)
        _seg(ctx, hip, kn, 9, col); _seg(ctx, kn, f, 8, col)
        _poly(ctx, [(f[0] - 4, f[1] - 3), (f[0] + 8, f[1] - 3), (f[0] + 11, f[1] - 5), (f[0] + 10, f[1] + 2),
                    (f[0] - 4, f[1] + 2)], (0.10, 0.08, 0.07), lw=1)
        return kn

    def arm(a, dark):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 14)
        col = shade(ROBE, 0.68 if dark else 1.0)
        _seg(ctx, sh, e, 9, col); _seg(ctx, e, _pt(e, a[0] + a[1], 10), 9, col)
        c0 = _pt(e, a[0] + a[1], 9.2); c1 = _pt(e, a[0] + a[1], 10.6)
        _seg(ctx, c0, c1, 9, trim, outline=False)          # nẹp tay mỏng
        _seg(ctx, c1, h, 4.5, shade(skin, 0.82 if dark else 1.0))
        _circle(ctx, h[0], h[1], 3.2, shade(skin, 0.82 if dark else 1.0), lw=1)
        return h, a[0] + a[1]

    hB, aB = arm(p["armB"], True)
    if anim == "attack":
        _sword(ctx, hB, aB, trim)
    kB = leg(p["legB"], True)
    kF = leg(p["legF"], False)
    sway = 3 * math.sin(TAU * ph) if anim in ("walk", "run") else 0
    hem = hip[1] + 38
    fx = max(kF[0], kB[0]) + 10 + sway; bx = min(kF[0], kB[0]) - 10 + sway * 0.5
    skirt = [(hip[0] - 13, hip[1] - 2), (hip[0] + 13, hip[1] - 2), (fx, hem), (bx, hem)]
    _poly(ctx, skirt, shade(ROBE, 0.92))
    ctx.save(); _path(ctx, skirt); ctx.clip()
    _path(ctx, [(bx - 5, hip[1] - 5), (hip[0] - 2, hip[1] - 5), ((fx + bx) / 2 - 4, hem + 2), (bx - 5, hem + 2)])
    _rgba(ctx, SHADOW, 0.32); ctx.fill()
    ctx.restore()
    _seg(ctx, (bx + 1, hem - 1.5), (fx - 1, hem - 1.5), 3, trim, outline=False)
    _seg(ctx, (hip[0] + 6, hip[1]), (fx - 4, hem - 2), 2, trim, outline=False)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    torso = [(hip[0] - 13 * n[0], hip[1] - 13 * n[1]), (hip[0] + 13 * n[0], hip[1] + 13 * n[1]),
             (mid[0] + 15 * n[0], mid[1] + 15 * n[1]),
             (sh[0] + 11 * n[0], sh[1] + 11 * n[1]), (sh[0] - 11 * n[0], sh[1] - 11 * n[1])]
    _poly(ctx, torso, ROBE)
    ctx.save(); _path(ctx, torso); ctx.clip()
    _path(ctx, [torso[0], (hip[0] - 3 * n[0], hip[1]), (sh[0] - 3 * n[0], sh[1]), torso[4]])
    _rgba(ctx, SHADOW, 0.32); ctx.fill()
    _seg(ctx, (mid[0] + 13 * n[0], mid[1] - 6), (sh[0] + 9 * n[0], sh[1] + 2), 2, LIGHT, outline=False)
    ctx.restore()
    _seg(ctx, (sh[0] - 4, sh[1]), (mid[0] + 8 * n[0], mid[1] + 2), 3.5, trim)
    _seg(ctx, (sh[0] + 3, sh[1] - 1), (sh[0] - 1, sh[1] + 6), 2.5, (0.95, 0.93, 0.88), outline=False)
    _seg(ctx, (hip[0] - 13, hip[1] - 2), (hip[0] + 14, hip[1] - 2), 4.5, belt)
    _circle(ctx, hip[0] + 8, hip[1] - 2, 2.3, (0.35, 0.65, 0.45), lw=0.8)
    if anim != "attack":
        _seg(ctx, (hip[0] + 1, hip[1] + 1), (hip[0] - 28, hip[1] + 24), 4.5, (0.30, 0.16, 0.10))
        _circle(ctx, hip[0] - 28, hip[1] + 24, 2.2, trim, lw=0.7)
        _seg(ctx, (hip[0] + 3, hip[1] - 1), (hip[0] + 11, hip[1] - 8), 2.6, (0.25, 0.12, 0.08))
    _seg(ctx, sh, _pt(sh, 180 + lean, 6), 7, shade(skin, 0.8))
    if anim in ("die", "dead"):
        expr = "fear" if anim == "die" else "sad"
    elif anim == "attack" and expr == "neutral":
        expr = "shout" if 0.3 < ph < 0.65 else "determined"
    blink = anim == "idle" and (ph % 0.5) > 0.47
    _head(ctx, head[0], head[1] - 1, 1.0, skin, expr, mouth, blink, closed=(anim == "dead"))
    arm(p["armF"], False)
    ctx.restore()


def _bust(ctx, kit, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#c68e5a"))
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    br = math.sin(TAU * ph)
    nod = 0.9 * math.sin(TAU * ph * 2) if mouth != "X" else 0.4 * br
    fwd = {"angry": 3, "shout": 5, "fear": -4, "sad": -1}.get(expr, 0)
    drop = {"sad": 3, "fear": -1, "shout": -2}.get(expr, 0)
    ctx.save()
    ctx.translate(0, -1.0 * br)
    body = [(-54, 52), (-50, -2 - drop * 0.5), (-30, -16), (28, -16), (46, -4 - drop * 0.5), (52, 52)]
    _poly(ctx, body, ROBE, lw=2)
    ctx.save(); _path(ctx, body); ctx.clip()
    _path(ctx, [(-60, -20), (-6, -20), (-14, 60), (-60, 60)]); _rgba(ctx, SHADOW, 0.32); ctx.fill()
    _ell(ctx, 30, 6, 14, 22, LIGHT, outline=False, a=0.14)
    _ell(ctx, 4, -12, 22, 6, SHADOW, outline=False, a=0.3)      # bóng đầu đổ xuống ngực
    ctx.restore()
    _poly(ctx, [(-12, -16), (12, -16), (24, 30), (16, 34)], (0.95, 0.93, 0.88), lw=1.2)
    _seg(ctx, (-14, -15), (22, 36), 6, trim)
    _seg(ctx, (14, -15), (4, 6), 5, trim)
    _seg(ctx, (-40, 48), (44, 48), 7, hex2rgb(kit.get("mau_giap", "#5D4037")))
    _poly(ctx, [(-10 + fwd, -34 + drop), (10 + fwd, -34 + drop), (11, -14), (-11, -14)], shade(skin, 0.78), lw=1.5)
    blink = (ph % 0.5) > 0.47 and expr not in ("fear", "shout")
    _head(ctx, 1 + fwd, -55 + nod + drop, 2.7, skin, expr, mouth, blink)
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
