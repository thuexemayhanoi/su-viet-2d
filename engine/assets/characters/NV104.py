# -*- coding: utf-8 -*-
"""NV104 - Trần Ích Tắc: hoàng thân hàng giặc (1285). Áo tím, nho nhã nhưng hèn, cưỡi ngựa.
Vẽ kiểu cắt giấy 2D bằng cairo. Chỉ dùng math, cairo và engine.rig.
Màu áo lấy từ series bible (#5B2C6F); da, viền, nền lấy từ kit K28."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV104", "ten": "Trần Ích Tắc", "height": 1.0}

TAU = math.tau
ROBE = hex2rgb("#5B2C6F")
ROBE_D = shade(ROBE, 0.68)
ROBE_L = mix(ROBE, (1, 1, 1), 0.22)
GOLD = hex2rgb("#FFE082")
HAIR = (0.07, 0.05, 0.04)
BEARD = (0.15, 0.12, 0.10)
MOUTH_IN = (0.30, 0.09, 0.08)
TONGUE = (0.78, 0.32, 0.30)
TEETH = (0.97, 0.96, 0.92)
SHOE = (0.12, 0.08, 0.06)
HORSE = (0.42, 0.28, 0.16)
HORSE_D = shade(HORSE, 0.70)
LINE = (0.16, 0.07, 0.05)

EXPR = {
    "neutral":    dict(bi=-3.8, bo=-4.2, eye=1.1, c=0.1, w=2.2, h=0.0),
    "angry":      dict(bi=-0.6, bo=-6.8, eye=0.55, c=-2.8, w=2.4, h=0.0),
    "determined": dict(bi=-2.0, bo=-5.6, eye=0.7, c=-0.8, w=2.3, h=0.0),
    "sad":        dict(bi=-7.6, bo=-2.4, eye=0.9, c=-2.6, w=1.9, h=0.0),
    "shout":      dict(bi=-6.0, bo=-6.0, eye=1.5, c=0.0, w=2.9, h=3.4),
    "smile":      dict(bi=-4.0, bo=-4.6, eye=0.4, c=2.4, w=3.0, h=0.0),
    "fear":       dict(bi=-7.8, bo=-7.4, eye=1.7, c=0.0, w=1.5, h=1.8),
}

# khẩu hình tiếng Việt: (nửa rộng, độ mở)
VISEME = {"A": (3.0, 3.6), "E": (3.2, 1.9), "I": (3.1, 1.0), "O": (1.8, 3.0), "U": (1.4, 1.6), "F": (2.7, 1.1)}

MOUTH_C = (4.8, 5.8)


def _shadow(ctx, cx, cy, rx, ry, a=0.25):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.05, 0.03, 0.02, a)
    ctx.fill()


# ---------------------------------------------------------------- khuôn mặt
def _face(ctx, cx, cy, R, expr, mouth, skin, gold):
    e = EXPR.get(expr, EXPR["neutral"])
    k = R / 10.0
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(k, k)
    _circle(ctx, -8.6, 0.8, 2.1, shade(skin, 0.92), lw=0.8)
    _circle(ctx, 0, 0, 10, skin, lw=1.0)
    # bóng đổ lưỡi liềm má phải dưới (sáng từ trên trái)
    ctx.move_to(*_pt((0, 0), 40, 9.4))
    for ang in range(40, 165, 10):
        ctx.line_to(*_pt((0, 0), ang, 9.4))
    for ang in range(165, 40, -10):
        ctx.line_to(*_pt((0, 0), ang, 7.2))
    ctx.close_path()
    sh = shade(skin, 0.78)
    ctx.set_source_rgba(sh[0], sh[1], sh[2], 0.45)
    ctx.fill()
    # má hồng nhẹ
    _circle(ctx, 3.4, 3.6, 1.8, mix(skin, (0.9, 0.4, 0.3), 0.25), outline=False)
    # tóc + búi
    _poly(ctx, [(-10.2, 2.0), (-9.6, -4.6), (-5.2, -10.2), (1.0, -10.6), (5.2, -8.6), (6.4, -6.6),
                (3.2, -7.4), (-1.6, -6.4), (-6.2, -2.4), (-7.6, 4.8)], HAIR, lw=0.6)
    _seg(ctx, (-6.0, -8.0), (-1.0, -9.4), 0.7, mix(HAIR, (1, 1, 1), 0.35), outline=False)
    _circle(ctx, -4.2, -12.6, 3.2, HAIR, lw=0.7)
    _seg(ctx, (-6.6, -15.2), (-1.2, -16.0), 0.9, gold, outline=False)
    # mắt
    op = e["eye"]
    for ex, ey in ((1.8, -1.4), (6.0, -1.3)):
        if expr == "smile":
            ctx.move_to(ex - 1.7, ey + 0.5)
            ctx.curve_to(ex - 0.6, ey - 1.3, ex + 0.6, ey - 1.3, ex + 1.7, ey + 0.5)
            ctx.set_source_rgb(*HAIR)
            ctx.set_line_width(0.9)
            ctx.stroke()
        else:
            _poly(ctx, [(ex - 2.0, ey), (ex, ey - op * 1.3), (ex + 2.0, ey), (ex, ey + op * 0.8)],
                  (0.97, 0.95, 0.91), lw=0.6)
            _circle(ctx, ex + 0.5, ey, 0.5 + 0.55 * min(1.0, op), HAIR, outline=False)
            _circle(ctx, ex + 0.8, ey - 0.3, 0.25, (1, 1, 1), outline=False)
            _seg(ctx, (ex - 2.1, ey - op * 0.9), (ex + 2.1, ey - op * 0.9), 0.55, HAIR, outline=False)
    # lông mày
    mid_y = (e["bi"] + e["bo"]) / 2 - 0.5
    _seg(ctx, (0.0, e["bo"]), (3.8, mid_y), 1.5, HAIR, outline=False)
    _seg(ctx, (3.8, mid_y), (7.8, e["bi"]), 1.5, HAIR, outline=False)
    if expr in ("angry", "determined", "shout"):
        _seg(ctx, (0.4, -7.8), (3.4, -7.2), 0.5, HAIR, outline=False)
        _seg(ctx, (6.0, -4.6), (7.6, -3.2), 0.5, shade(skin, 0.6), outline=False)
    if expr in ("smile", "sad", "angry"):
        _seg(ctx, (7.4, 1.6), (8.6, 5.0), 0.5, shade(skin, 0.6), outline=False)
    # mũi
    _poly(ctx, [(8.4, -1.4), (10.3, 1.6), (8.2, 2.0)], shade(skin, 0.82), lw=0.5)
    # râu dê (dưới cằm, thò ra ngoài đầu)
    _poly(ctx, [(2.6, 9.4), (7.2, 8.6), (5.8, 14.6), (3.8, 12.6)], BEARD, lw=0.5)
    # miệng
    mx, my = MOUTH_C
    if mouth in VISEME:
        w, h = VISEME[mouth]
        c = 0.0
    else:
        w, h, c = e["w"], e["h"], e["c"]

    def ell():
        ctx.save()
        ctx.translate(mx, my)
        ctx.scale(w, h)
        ctx.arc(0, 0, 1, 0, TAU)
        ctx.restore()

    if h > 0.05:
        ell()
        ctx.set_source_rgb(*MOUTH_IN)
        ctx.fill()
        ctx.save()
        ell()
        ctx.clip()
        if mouth in ("A", "E", "I", "F") or expr in ("shout", "fear"):
            _poly(ctx, [(mx - w, my - h), (mx + w, my - h), (mx + w, my - h * 0.35), (mx - w, my - h * 0.35)],
                  TEETH, outline=False)
        if mouth in ("A", "E", "O") or expr == "shout":
            _circle(ctx, mx, my + h * 0.7, w * 0.55, TONGUE, outline=False)
        ctx.restore()
        ell()
        ctx.set_source_rgb(*LINE)
        ctx.set_line_width(0.8)
        ctx.stroke()
    else:
        ctx.move_to(mx - w, my - c)
        ctx.curve_to(mx - w * 0.4, my + 0.8 * c, mx + w * 0.4, my + 0.8 * c, mx + w, my - c)
        ctx.set_source_rgb(*LINE)
        ctx.set_line_width(1.1)
        ctx.stroke()
    # ria mép rủ hai bên, vẽ sau miệng
    for sx in (1, -1):
        ctx.move_to(mx + sx * 0.3, my - 2.2)
        ctx.curve_to(mx + sx * 2.5, my - 3.2, mx + sx * 4.0, my - 2.4, mx + sx * 4.4, my - 0.6)
        ctx.set_source_rgb(*BEARD)
        ctx.set_line_width(0.95)
        ctx.stroke()
    ctx.restore()


# ---------------------------------------------------------------- ngựa
def _horse(ctx, anim, ph):
    run = anim in ("run", "attack")
    amp = {"idle": 0, "walk": 14, "run": 30, "attack": 28}.get(anim, 0)
    s = math.sin(TAU * ph)
    bob = (4.0 if run else 1.0) * abs(s) if amp else 0.0

    def legs(xs, offs, col):
        for x, off in zip(xs, offs):
            a = amp * math.sin(TAU * (ph + off))
            top = (x, -76 - bob)
            kn = _pt(top, a, 36)
            ft = _pt(kn, a - (28 if a > 0 else 4), 34)
            _seg(ctx, top, kn, 14, col)
            _seg(ctx, kn, ft, 9, col)
            _circle(ctx, kn[0], kn[1], 4.6, col, lw=1.2)
            _poly(ctx, [(ft[0] - 5, ft[1] - 3), (ft[0] + 6, ft[1] - 3), (ft[0] + 8, ft[1] + 4), (ft[0] - 6, ft[1] + 4)],
                  (0.10, 0.07, 0.05), lw=1)

    legs((-46, 40), (0.5, 0.0), HORSE_D)
    ctx.move_to(-66, -100 - bob)
    ctx.curve_to(-98, -92, -104, -60 + 6 * s, -92, -40 + 6 * s)
    ctx.set_line_width(8)
    ctx.set_source_rgb(0.12, 0.08, 0.05)
    ctx.stroke()
    ctx.save()
    ctx.translate(-4, -92 - bob)
    ctx.scale(1.0, 0.42)
    ctx.arc(0, 0, 68, 0, TAU)
    ctx.restore()
    ctx.set_source_rgb(*HORSE)
    ctx.fill_preserve()
    ctx.set_source_rgb(*OUTLINE)
    ctx.set_line_width(2)
    ctx.stroke()
    # bóng bụng (mặt tối phía dưới) và ánh sáng trên lưng
    ctx.save()
    ctx.translate(-4, -86 - bob)
    ctx.scale(1.0, 0.34)
    ctx.arc(0, 0, 62, 0.2, math.pi - 0.2)
    ctx.restore()
    ctx.set_source_rgba(0.1, 0.05, 0.02, 0.35)
    ctx.set_line_width(7)
    ctx.stroke()
    _seg(ctx, (-40, -116 - bob), (30, -120 - bob), 3, mix(HORSE, (1, 1, 1), 0.3), outline=False)
    nod = 4 * s if run else 0.0
    _poly(ctx, [(34, -112 - bob), (60, -152 - bob + nod), (84, -142 - bob + nod), (66, -90 - bob)], HORSE)
    _poly(ctx, [(60, -156 - bob + nod), (100, -134 - bob + nod), (98, -116 - bob + nod), (66, -128 - bob + nod)], HORSE)
    _poly(ctx, [(94, -134 - bob + nod), (104, -130 - bob + nod), (102, -118 - bob + nod), (94, -118 - bob + nod)],
          shade(HORSE, 1.25), lw=1)
    _poly(ctx, [(62, -156 - bob + nod), (66, -170 - bob + nod), (72, -154 - bob + nod)], HORSE_D, lw=1.2)
    _seg(ctx, (60, -152 - bob + nod), (34, -108 - bob), 8, (0.12, 0.08, 0.05), outline=False)
    _circle(ctx, 78, -140 - bob + nod, 2.4, (0, 0, 0), outline=False)
    legs((-38, 50), (0.0, 0.5), HORSE)
    _poly(ctx, [(-30, -118 - bob), (24, -118 - bob), (20, -100 - bob), (-26, -100 - bob)], ROBE)
    _seg(ctx, (-30, -101 - bob), (20, -101 - bob), 3, GOLD, outline=False)
    return bob


# ---------------------------------------------------------------- người
def _figure(ctx, anim, ph, dy, on_horse, expr, mouth, skin, gold):
    p = pose(anim, ph, "wave")
    lean = p["lean"]
    sw = 3.0 * math.sin(TAU * ph) if on_horse else 0.0
    if on_horse:
        p["armF"] = (62, 40)
        p["armB"] = (70, 46)
        lean = 8
        hip = (0.0, -122.0 - dy)
    else:
        if anim in ("die", "dead"):   # tay buông xuôi theo thân
            p["armF"] = (10, 12)
            p["armB"] = (16, 10)
        hip = (0.0, -54.0 - p["bob"])
    sh = _pt(hip, 180 + lean, 36)
    head = _pt(sh, 180 + lean, 13)

    def leg(key):
        ang, bend = p[key]
        if on_horse:
            kick = sw if key == "legF" else -sw
            kn = (hip[0] + 10, hip[1] + 14 + kick * 0.5)
            ft = (hip[0] + 16, hip[1] + 30 + kick)
        else:
            kn = _pt(hip, ang, 26)
            ft = _pt(kn, ang - bend, 24)
        _seg(ctx, hip, kn, 9, ROBE_D)
        _seg(ctx, kn, ft, 8, ROBE_D)
        _poly(ctx, [(ft[0] - 3, ft[1] - 3), (ft[0] + 9, ft[1] - 2), (ft[0] + 9, ft[1] + 3), (ft[0] - 3, ft[1] + 3)],
              SHOE, lw=1)

    def arm(key):
        a0, a1 = p[key]
        el = _pt(sh, a0, 16)
        hd = _pt(el, a0 + a1, 15)
        _seg(ctx, sh, el, 9, ROBE)
        _seg(ctx, el, hd, 8, ROBE)
        _circle(ctx, hd[0], hd[1], 3.2, skin, lw=1)
        return hd

    leg("legB")
    arm("armB")
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, ROBE)
    _seg(ctx, (sh[0] + 7 * n[0] + 4, sh[1] + 7 * n[1]), (hip[0] + 8 * n[0] + 4, hip[1] + 8 * n[1]),
         5, ROBE_D, outline=False)
    _seg(ctx, (sh[0] - 8 * n[0] + 1, sh[1] - 8 * n[1] + 2), (hip[0] - 9 * n[0] + 1, hip[1] - 9 * n[1]),
         2.5, ROBE_L, outline=False)
    _seg(ctx, (sh[0] - 4, sh[1] + 1), (sh[0] + 2, sh[1] + 12), 2, gold, outline=False)
    _seg(ctx, (sh[0] + 6, sh[1] + 1), (sh[0] + 2, sh[1] + 12), 2, gold, outline=False)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, gold, outline=False)
    if on_horse:
        skirt = [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 16, hip[1] + 22),
                 (hip[0] - 14, hip[1] + 24)]
    else:
        skirt = [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 16, hip[1] + 46),
                 (hip[0] - 16, hip[1] + 46)]
    _poly(ctx, skirt, shade(ROBE, 0.9), lw=1.5)
    leg("legF")
    _circle(ctx, head[0], head[1], 9.5, skin)
    _face(ctx, head[0], head[1], 9.5, expr, mouth, skin, gold)
    arm("armF")


# ---------------------------------------------------------------- toàn thân
def _full(ctx, anim, ph, expr, mouth, skin, gold):
    if anim in ("die", "dead"):
        _shadow(ctx, 14, 2, 60, 10)
        p = pose(anim, ph)
        ctx.save()
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
        _figure(ctx, anim, ph, 0.0, False, expr, mouth, skin, gold)
        ctx.restore()
        return
    _shadow(ctx, 10, 2, 78, 13)
    dy = _horse(ctx, anim, ph)
    _shadow(ctx, 6, -116 - dy, 22, 3, 0.30)
    _figure(ctx, anim, ph, dy, True, expr, mouth, skin, gold)


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, expr, mouth, skin, gold):
    _shadow(ctx, 6, 22, 50, 6, 0.18)
    _poly(ctx, [(-11, -38), (11, -38), (11, -20), (-11, -20)], shade(skin, 0.92), lw=1.2)
    _poly(ctx, [(-48, 24), (-46, -14), (-30, -26), (-12, -34), (12, -34), (30, -26), (46, -14), (48, 24)], ROBE)
    _poly(ctx, [(26, -22), (46, -14), (48, 24), (30, 24)], ROBE_D, outline=False)
    _poly(ctx, [(-46, -14), (-30, -26), (-34, -10), (-44, 4)], ROBE_L, outline=False)
    _poly(ctx, [(-12, -34), (12, -34), (0, -12)], shade(ROBE, 0.5), lw=0.8)
    _poly(ctx, [(-11, -36), (11, -36), (11, -28), (-11, -28)], shade(skin, 0.75), outline=False)
    _seg(ctx, (-13, -35), (0, -12), 3, gold, outline=True)
    _seg(ctx, (13, -35), (0, -12), 3, gold, outline=True)
    _seg(ctx, (-44, 2), (44, 2), 3, gold, outline=False)
    _face(ctx, 0, -56, 22, expr, mouth, skin, gold)


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân cưỡi ngựa; view="bust": cận cảnh nửa người.
       anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
       expr: neutral | angry | determined | sad | shout | smile | fear
       mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    kit = kit or {}
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    gold = hex2rgb(kit.get("mau_vien", "#FFE082"))
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, expr, mouth, skin, gold)
    else:
        _full(ctx, anim, ph, expr, mouth, skin, gold)
    ctx.restore()
