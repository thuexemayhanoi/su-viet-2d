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
GOLD = hex2rgb("#FFE082")
HAIR = (0.07, 0.05, 0.04)
BEARD = (0.15, 0.12, 0.10)
MOUTH_IN = (0.20, 0.10, 0.08)
LIP = (0.45, 0.26, 0.18)
TEETH = (0.96, 0.95, 0.91)
SHOE = (0.12, 0.08, 0.06)
HORSE = (0.42, 0.28, 0.16)
HORSE_D = shade(HORSE, 0.70)

# bi/bo: độ cao mày trong/ngoài (âm = cao); eye: độ mở mắt; c: khóe miệng (>0 cười);
# w: nửa rộng miệng; h: độ mở miệng
EXPR = {
    "neutral":    dict(bi=-3.4, bo=-3.8, eye=0.8, c=0.1, w=1.9, h=0.0),
    "angry":      dict(bi=0.4, bo=-6.6, eye=0.30, c=-2.8, w=2.1, h=0.0),
    "determined": dict(bi=-1.6, bo=-5.4, eye=0.40, c=-0.8, w=2.0, h=0.0),
    "sad":        dict(bi=-7.4, bo=-2.0, eye=0.6, c=-2.6, w=1.6, h=0.0),
    "shout":      dict(bi=-5.8, bo=-5.8, eye=1.2, c=0.0, w=2.6, h=3.4),
    "smile":      dict(bi=-3.8, bo=-4.4, eye=0.3, c=2.4, w=2.8, h=0.0),
    "fear":       dict(bi=-7.6, bo=-7.4, eye=1.4, c=0.0, w=1.2, h=1.6),
}

# Khẩu hình tiếng Việt: (nửa rộng, độ mở) - tăng kích thước để đọc được ở cỡ nhỏ
VISEME = {
    "A": (3.0, 3.4),
    "E": (3.2, 1.8),
    "I": (3.0, 0.9),
    "O": (1.8, 2.8),
    "U": (1.5, 1.5),
    "F": (2.6, 1.0),
}

MOUTH_C = (6.4, 5.6)   # tâm miệng: dời lên, tránh chồng râu dê (y≥10)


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
    """Đầu quay sang phải. Tọa độ theo đầu bán kính 10, co giãn theo R."""
    e = EXPR.get(expr, EXPR["neutral"])
    k = R / 10.0
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(k, k)

    # tai và đầu
    _circle(ctx, -8.6, 0.8, 2.1, shade(skin, 0.92), lw=0.8)
    _circle(ctx, 0, 0, 10, skin, lw=1.0)
    # bóng đổ hình lưỡi liềm ở má phải dưới (nguồn sáng từ trên trái)
    ctx.move_to(*_pt((0, 0), 40, 9.4))
    for ang in range(40, 165, 10):
        ctx.line_to(*_pt((0, 0), ang, 9.4))
    for ang in range(165, 40, -10):
        ctx.line_to(*_pt((0, 0), ang, 7.6))
    ctx.close_path()
    sh = shade(skin, 0.80)
    ctx.set_source_rgba(sh[0], sh[1], sh[2], 0.35)
    ctx.fill()

    # tóc: chỉ phủ đỉnh và gáy, để trán lộ; búi lùi về sau
    _poly(ctx, [(-10.2, 2.0), (-9.6, -4.6), (-5.2, -10.2), (1.0, -10.6), (5.2, -8.6), (6.4, -6.6),
                (3.2, -7.4), (-1.6, -6.4), (-6.2, -2.4), (-7.6, 4.8)], HAIR, lw=0.6)
    _circle(ctx, -4.2, -12.6, 3.2, HAIR, lw=0.7)
    _seg(ctx, (-6.6, -15.2), (-1.2, -16.0), 0.9, gold, outline=False)

    # mắt: có viền mí để đọc ở cỡ nhỏ
    op = e["eye"]
    for ex, ey in ((2.6, -1.4), (6.2, -1.2)):
        if expr == "smile":
            _seg(ctx, (ex - 1.2, ey + 0.2), (ex + 1.2, ey - 0.6), 0.8, HAIR, outline=False)
        else:
            _poly(ctx, [(ex - 1.5, ey), (ex, ey - op), (ex + 1.5, ey), (ex, ey + op * 0.6)],
                  (0.96, 0.94, 0.90), lw=0.5)
            _seg(ctx, (ex - 1.6, ey - op * 0.4), (ex + 1.6, ey - op * 0.4), 0.45, HAIR, outline=False)
            _circle(ctx, ex + 0.35, ey + 0.05, 0.6 * min(1.0, op + 0.2), HAIR, outline=False)

    # lông mày: dày hơn, chênh rõ theo biểu cảm
    mid_y = (e["bi"] + e["bo"]) / 2 - 0.5
    _seg(ctx, (1.2, e["bo"]), (4.6, mid_y), 1.3, HAIR, outline=False)
    _seg(ctx, (4.6, mid_y), (8.0, e["bi"]), 1.3, HAIR, outline=False)

    # nếp nhăn trán cho giận/quyết, nếp mũi-mép cho cười/buồn
    if expr in ("angry", "determined", "shout"):
        _seg(ctx, (0.8, -5.9), (3.6, -4.8), 0.5, HAIR, outline=False)
        _seg(ctx, (0.6, -4.2), (3.2, -3.4), 0.5, HAIR, outline=False)
    if expr in ("smile", "sad"):
        dark = shade(skin, 0.6)
        _seg(ctx, (7.2, 0.4), (9.2, 4.4), 0.5, dark, outline=False)

    # mũi
    _poly(ctx, [(8.6, -1.2), (10.1, 1.4), (8.4, 1.9)], shade(skin, 0.82), lw=0.5)

    # râu mép: nằm trên miệng
    _seg(ctx, (4.2, 1.8), (8.2, 1.8), 0.9, BEARD, outline=False)
    # râu dê: nằm dưới miệng, lùi xuống để không đè lên khẩu hình
    _poly(ctx, [(5.4, 10.9), (7.6, 10.4), (6.8, 13.0)], BEARD, lw=0.4)

    # miệng
    mx, my = MOUTH_C
    if mouth in VISEME:
        w, h = VISEME[mouth]
        c = 0.0
    else:
        w, h, c = e["w"], e["h"], e["c"]
    if h > 0.05:
        ctx.save()
        ctx.translate(mx, my)
        ctx.scale(w, h)
        ctx.arc(0, 0, 1, 0, TAU)
        ctx.restore()
        ctx.set_source_rgb(*MOUTH_IN)
        ctx.fill_preserve()
        ctx.set_source_rgb(*LIP)
        ctx.set_line_width(0.7)
        ctx.stroke()
        if mouth == "F":   # răng trên chạm môi dưới
            _poly(ctx, [(mx - 1.5, my - h * 0.6), (mx + 1.5, my - h * 0.6), (mx + 1.5, my - h * 0.1),
                        (mx - 1.5, my - h * 0.1)], TEETH, outline=False)
    else:
        ctx.move_to(mx - w, my - c)
        ctx.curve_to(mx - w * 0.4, my + 0.8 * c, mx + w * 0.4, my + 0.8 * c, mx + w, my - c)
        ctx.set_source_rgb(0.18, 0.08, 0.06)
        ctx.set_line_width(1.0)
        ctx.stroke()

    ctx.restore()


# ---------------------------------------------------------------- ngựa
def _horse(ctx, anim, ph):
    """Vẽ ngựa quay mặt sang phải. Trả về độ nhấp lên xuống để người cưỡi bám theo."""
    run = anim in ("run", "attack")
    amp = {"idle": 0, "walk": 14, "run": 30, "attack": 28}.get(anim, 0)
    s = math.sin(TAU * ph)
    bob = (4.0 if run else 1.0) * abs(s) if amp else 0.0

    def legs(xs, offs, col):
        for x, off in zip(xs, offs):
            a = amp * math.sin(TAU * (ph + off))
            top = (x, -72 - bob)
            kn = _pt(top, a, 36)
            # khớp gối gập về sau khi chân nhấc lên
            ft = _pt(kn, a - (26 if a > 0 else 4), 34)
            _seg(ctx, top, kn, 10, col)
            _seg(ctx, kn, ft, 7, col)
            _circle(ctx, kn[0], kn[1], 3.4, col, outline=False)
            _circle(ctx, ft[0], ft[1] + 1, 2.6, (0.10, 0.07, 0.05), outline=False)

    legs((-46, 40), (0.5, 0.0), HORSE_D)
    ctx.move_to(-66, -100 - bob)
    ctx.curve_to(-96, -92, -100, -60 + 5 * s, -90, -44 + 5 * s)
    ctx.set_line_width(7)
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
    nod = 4 * s if run else 0.0
    _poly(ctx, [(40, -112 - bob), (62, -150 - bob + nod), (80, -144 - bob + nod), (62, -96 - bob)], HORSE)
    _poly(ctx, [(62, -152 - bob + nod), (96, -132 - bob + nod), (94, -118 - bob + nod), (66, -130 - bob + nod)], HORSE)
    _seg(ctx, (60, -150 - bob + nod), (36, -108 - bob), 6, (0.12, 0.08, 0.05), outline=False)
    _circle(ctx, 74, -138 - bob + nod, 2, (0, 0, 0), outline=False)
    legs((-38, 50), (0.0, 0.5), HORSE)
    # yên và thảm tím, viền vàng
    _poly(ctx, [(-30, -118 - bob), (24, -118 - bob), (20, -100 - bob), (-26, -100 - bob)], ROBE)
    _seg(ctx, (-30, -101 - bob), (20, -101 - bob), 3, GOLD, outline=False)
    return bob


# ---------------------------------------------------------------- người
def _figure(ctx, anim, ph, dy, on_horse, expr, mouth, skin, gold):
    p = pose(anim, ph, "wave")
    lean = p["lean"]
    sw = 3.0 * math.sin(TAU * ph) if on_horse else 0.0   # chân người theo nhịp ngựa
    if on_horse:
        # cưỡi ngựa: thân nghiêng tới trước, hai tay cầm cương kéo về ngực
        p["armF"] = (62, 40)
        p["armB"] = (70, 46)
        lean = 8
        hip = (0.0, -122.0 - dy)
    else:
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
        # xoay quanh chân: ngã ra sau, đầu chạm đất
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
        _figure(ctx, anim, ph, 0.0, False, expr, mouth, skin, gold)
        ctx.restore()
        return
    _shadow(ctx, 10, 2, 78, 13)
    dy = _horse(ctx, anim, ph)
    _shadow(ctx, 6, -116 - dy, 22, 3, 0.22)
    _figure(ctx, anim, ph, dy, True, expr, mouth, skin, gold)


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, expr, mouth, skin, gold):
    _shadow(ctx, 6, 22, 50, 6, 0.18)
    # cổ dày, đủ để đỡ đầu
    _poly(ctx, [(-11, -38), (11, -38), (11, -20), (-11, -20)], shade(skin, 0.92), lw=1.2)
    _poly(ctx, [(-48, 24), (-46, -14), (-30, -26), (-12, -34), (12, -34), (30, -26), (46, -14), (48, 24)], ROBE)
    _poly(ctx, [(26, -22), (46, -14), (48, 24), (30, 24)], ROBE_D, outline=False)
    _poly(ctx, [(-12, -34), (12, -34), (0, -12)], shade(ROBE, 0.5), lw=0.8)
    _seg(ctx, (-13, -35), (0, -12), 3, gold, outline=True)
    _seg(ctx, (13, -35), (0, -12), 3, gold, outline=True)
    _seg(ctx, (-44, 2), (44, 2), 3, gold, outline=False)
    _face(ctx, 0, -56, 22, expr, mouth, skin, gold)


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân cưỡi ngựa, gốc ở điểm chạm đất, 100 đơn vị = 1,8 m.
       view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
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
