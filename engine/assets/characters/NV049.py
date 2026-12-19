# -*- coding: utf-8 -*-
"""NV049 Kiều Công Tiễn – nha tướng phản chủ (Việt), 931–937.
Cutout 2D bằng cairo. Áo xám #4D5656, mắt hẹp, râu dê thưa, cưỡi ngựa, kiếm.
Ánh sáng: một nguồn sáng từ trên-trái (buổi sáng), mặt phải đổ bóng."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV049", "ten": "Kiều Công Tiễn", "height": 1.0}

TAU = math.tau
ROBE = hex2rgb("#4D5656")
INK = (0.12, 0.08, 0.06)
TEETH = (0.95, 0.93, 0.88)
MOUTH = (0.30, 0.07, 0.06)
IRON = (0.78, 0.80, 0.82)
COAT = (0.36, 0.25, 0.17)
HAIR = (0.10, 0.07, 0.05)
LIGHT_K = 0.80
MOUTH_K = 1.35          # phóng khẩu hình cho dễ đọc ở cỡ nhỏ


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, cx, cy, rx, ry, rgb, outline=False, lw=0.8, a=1.0):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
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


def _shadow(ctx, rx):
    """bóng mềm dưới chân, nguồn sáng trên-trái nên bóng lệch về phải-dưới."""
    _ell(ctx, 14, 0.0, rx, 6, (0.10, 0.08, 0.06), a=0.30)
    _ell(ctx, 12, 0.0, rx * 0.7, 4, (0.10, 0.08, 0.06), a=0.22)


def _pose(anim, ph):
    s = math.sin(TAU * ph)
    p = dict(bob=0.0, lean=0.0, armF=(55, 25), armB=(45, 35), rot=0.0)
    if anim == "idle":
        p["bob"] = 0.8 * s
    elif anim in ("walk", "run"):
        p["bob"] = (2.0 if anim == "run" else 1.0) * abs(s)
        p["lean"] = 6 if anim == "run" else 2
        p["armF"] = (55 + 4 * s, 25)
        p["armB"] = (45 - 6 * s, 35)
    elif anim == "attack":
        if ph < 0.4:
            k = ph / 0.4
            p["armB"] = (-120 + 240 * k, 30)
            p["lean"] = 4 + 14 * k
        else:
            k = (ph - 0.4) / 0.6
            p["armB"] = (120 - 170 * k, 20)
            p["lean"] = 18 * (1 - k) - 4 * k
        p["armF"] = (60, 25)
        p["bob"] = 2.0 * math.sin(math.pi * min(1.0, ph / 0.4))
    elif anim == "die":
        t = min(1.0, ph * 1.3)
        p["rot"] = -95 * t
        p["armF"] = (60 + 60 * ph, 30)
        p["armB"] = (80, 20)
    elif anim == "dead":
        p["rot"] = -95
        p["armF"] = (120, 30)
        p["armB"] = (90, 10)
    return p


def _arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    _seg(ctx, sh, e, 7.5, col)
    _seg(ctx, e, h, 6.5, col)
    _circle(ctx, h[0], h[1], 3.4, skin, lw=1)
    return h, a[0] + a[1]


def _sword(ctx, hand, ang, trim):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    tip = (hand[0] + d[0] * 44, hand[1] + d[1] * 44)
    _seg(ctx, (hand[0] - d[0] * 5, hand[1] - d[1] * 5), hand, 3.0, (0.30, 0.18, 0.10))
    _seg(ctx, (hand[0] - n[0] * 5, hand[1] - n[1] * 5), (hand[0] + n[0] * 5, hand[1] + n[1] * 5), 2, trim, outline=False)
    _seg(ctx, hand, tip, 2.6, IRON, outline=True)
    _seg(ctx, (hand[0] + d[0] * 38, hand[1] + d[1] * 38), tip, 1.2, (0.92, 0.92, 0.94), outline=False)


def _hat(ctx, kit, hx, hy):
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    cloth = hex2rgb(kit.get("mau_ao", "#1565C0"))
    mu = kit.get("mu", "conical_bronze")
    if mu == "conical_bronze":
        bronze = mix(hex2rgb("#B08040"), (0.55, 0.42, 0.18), 0.4)
        _poly(ctx, [(hx - 13, hy - 8), (hx + 13, hy - 8), (hx + 1, hy - 24)], bronze)
        _poly(ctx, [(hx + 1, hy - 24), (hx + 13, hy - 8), (hx + 4, hy - 8)], shade(bronze, LIGHT_K), outline=False)
        _seg(ctx, (hx - 13, hy - 8), (hx + 13, hy - 8), 2, trim, outline=False)
        # viền sáng tách mũ khỏi tóc
        _seg(ctx, (hx - 12, hy - 9.5), (hx + 12, hy - 9.5), 0.8, mix(bronze, (1, 1, 1), 0.5), outline=False)
    else:
        _poly(ctx, [(hx - 9, hy - 5), (hx + 9, hy - 5), (hx + 7, hy - 12), (hx - 8, hy - 12)], cloth)


def _face(ctx, k, kit, expr, mouth, beard=True):
    """Mặt trong hệ đầu: tâm (0,0), r=10 trước scale k."""
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    ctx.save()
    ctx.scale(k, k)
    _circle(ctx, 0, 0, 10, skin, lw=0.9)
    ctx.arc(0, 0, 10, -math.pi / 2, math.pi / 2)
    ctx.close_path()
    _c(ctx, shade(skin, LIGHT_K))
    ctx.fill()
    ctx.arc(0, 0, 10, 0, TAU)
    ctx.set_line_width(0.9)
    _c(ctx, OUTLINE)
    ctx.stroke()
    _poly(ctx, [(-10, -1), (-7, -9), (0, -10.5), (5, -8), (2, -5), (-4, -4), (-8, 2)], HAIR, outline=False)
    _poly(ctx, [(-10, -1), (-8, 2), (-10, 4), (-11.5, 1)], HAIR, outline=False)
    _circle(ctx, -9, 1.6, 2.0, shade(skin, 0.9), lw=0.6)

    # mắt đậm hơn để đọc ở cỡ nhỏ
    o = {"neutral": 0.6, "angry": 0.35, "determined": 0.45, "sad": 0.6,
         "shout": 1.1, "smile": 0.2, "fear": 1.2}.get(expr, 0.6)
    for ex, ey, w in ((2.6, 0.0, 2.4), (6.2, -0.2, 1.9)):
        _poly(ctx, [(ex - w, ey), (ex, ey - o * 1.2), (ex + w, ey - 0.1), (ex, ey + o * 0.8)],
              TEETH, outline=False)
        _circle(ctx, ex + 0.3, ey - 0.05, 1.0 if o > 0.3 else 0.7, INK, outline=False)
        _seg(ctx, (ex - w, ey), (ex + w, ey - 0.1), 1.3, INK, outline=False)

    brows = {"neutral": ((1.0, -4.0), (6.8, -4.2), 1.6),
             "angry": ((0.6, -6.6), (6.8, -2.2), 2.0),
             "determined": ((0.8, -4.8), (6.8, -3.0), 1.8),
             "sad": ((1.0, -2.8), (6.8, -6.4), 1.5),
             "shout": ((0.6, -6.8), (6.8, -6.8), 1.7),
             "smile": ((1.2, -4.6), (6.8, -4.8), 1.4),
             "fear": ((0.8, -6.0), (6.8, -7.8), 1.5)}
    b0, b1, bw = brows.get(expr, brows["neutral"])
    _seg(ctx, b0, b1, bw, INK, outline=False)

    _poly(ctx, [(7.8, -1.2), (11.4, 2.0), (8.0, 2.8)], shade(skin, 0.80), outline=False)
    _seg(ctx, (8.0, 2.8), (8.6, 4.0), 0.6, INK, outline=False)

    _seg(ctx, (2.6, 4.4), (4.8, 4.2), 0.6, INK, outline=False)
    if beard:
        _seg(ctx, (4.2, 4.3), (9.2, 4.6), 1.0, INK, outline=False)
        _poly(ctx, [(6.0, 7.4), (8.8, 7.2), (7.4, 12.8)], INK, outline=False)
    _mouth(ctx, mouth, expr)
    ctx.restore()


def _mouth(ctx, v, expr):
    cx, cy = 6.6, 6.4
    m = MOUTH_K
    big = (1.6 if expr in ("shout", "fear") else 1.25) * m
    ends, mid = {"smile": (-0.9, 0.5), "sad": (1.0, -0.4), "angry": (0.4, 0.0)}.get(expr, (0.0, 0.0))
    if v == "A":
        _ell(ctx, cx, cy, 1.5 * m, 2.4 * big / m, MOUTH, outline=True, lw=0.6)
        _poly(ctx, [(cx - 1.3 * m, cy - 2.1 * big), (cx + 1.3 * m, cy - 2.1 * big),
                    (cx + 1.0 * m, cy - 0.9 * m), (cx - 1.0 * m, cy - 0.9 * m)], TEETH, outline=False)
    elif v == "E":
        _ell(ctx, cx, cy, 2.2 * m, 1.4 * big / m, MOUTH, outline=True, lw=0.6)
        _seg(ctx, (cx - 1.8 * m, cy - 0.7 * m), (cx + 1.8 * m, cy - 0.7 * m), 1.0, TEETH, outline=False)
    elif v == "I":
        _ell(ctx, cx + 0.2, cy, 2.3 * m, 0.8 * m, MOUTH, outline=True, lw=0.6)
        _seg(ctx, (cx - 2.2 * m, cy - 0.3 * m), (cx + 2.2 * m, cy - 0.3 * m), 1.0, TEETH, outline=False)
    elif v == "O":
        _ell(ctx, cx, cy, 1.5 * big / m * m, 1.8 * big / m * m, MOUTH, outline=True, lw=0.6)
    elif v == "U":
        _ell(ctx, cx + 0.5, cy, 1.6 * m, 1.3 * m, (0.62, 0.36, 0.32), outline=True, lw=0.8)
        _ell(ctx, cx + 0.5, cy, 0.7 * m, 0.55 * m, INK)
    elif v == "F":
        _poly(ctx, [(cx - 1.8 * m, cy - 1.3 * m), (cx + 1.9 * m, cy - 1.3 * m),
                    (cx + 1.9 * m, cy - 0.1), (cx - 1.8 * m, cy - 0.1)], TEETH, outline=False)
        _poly(ctx, [(cx - 1.8 * m, cy - 0.1), (cx + 1.9 * m, cy - 0.1),
                    (cx + 1.7 * m, cy + 1.3 * m), (cx - 1.7 * m, cy + 1.3 * m)], (0.62, 0.36, 0.32), outline=False)
    else:
        ctx.move_to(cx - 1.6 * m, cy + ends * m)
        ctx.curve_to(cx - 0.5 * m, cy + mid * m, cx + 0.5 * m, cy + mid * m, cx + 1.6 * m, cy + ends * m)
        ctx.set_line_cap(1)
        ctx.set_line_width(1.6)
        _c(ctx, INK)
        ctx.stroke()


def _rider(ctx, kit, p, anim, ph, expr, mouth):
    """Tọa độ cục bộ: gốc = hông."""
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    pants = shade(ROBE, 0.65)
    lean = p["lean"]
    sh = _pt((0, 0), 180 + lean, 30)
    head = _pt(sh, 180 + lean, 17)
    # hông và đùi: khối nối thân với chân ngồi trên yên
    _poly(ctx, [(-12, -4), (8, -6), (10, 8), (-12, 8)], pants, lw=1.2)
    _seg(ctx, (0, 2), (20, 4), 9, pants)
    _seg(ctx, (20, 4), (24, 26), 8, pants)
    _poly(ctx, [(22, 24), (32, 25), (32, 29), (22, 29)], INK, lw=0.8)
    hB, aB = _arm(ctx, sh, p["armB"], shade(ROBE, 0.8), skin)
    _sword(ctx, hB, aB, trim)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(-11 * n[0], -11 * n[1]), (11 * n[0], 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, ROBE)
    _poly(ctx, [(5 * n[0], 5 * n[1]), (11 * n[0], 11 * n[1]), (sh[0] + 9 * n[0], sh[1] + 9 * n[1]),
                (sh[0] + 2 * n[0], sh[1] + 2 * n[1])], shade(ROBE, LIGHT_K), outline=False)
    # nếp áo dọc
    _seg(ctx, (-3, 2), (-5, 12), 1.0, shade(ROBE, 0.7), outline=False)
    _poly(ctx, [(-12, 0), (12, 0), (15, 14), (-15, 14)], shade(ROBE, 0.92), lw=1.2)
    _seg(ctx, (-12, 1), (12, 1), 3, trim, outline=False)
    _seg(ctx, (sh[0] - 6, sh[1] + 1), (sh[0] + 4, sh[1] + 1), 1.8, trim, outline=False)
    _seg(ctx, sh, head, 5, skin, outline=False)
    ctx.save()
    ctx.translate(head[0], head[1])
    _hat(ctx, kit, 0, 0)
    _face(ctx, 1.25, kit, expr, mouth, beard=True)
    ctx.restore()
    hF, aF = _arm(ctx, sh, p["armF"], ROBE, skin)
    _seg(ctx, hF, _pt(hF, aF + 40, 10), 1.5, (0.25, 0.16, 0.10))


def _horse(ctx, kit, anim, ph):
    run = anim in ("run", "attack")
    s = math.sin(TAU * ph)
    bob = (5 if run else 2) * abs(s)
    amp = 30 if run else (12 if anim == "walk" else 3)
    dark = shade(COAT, 0.72)
    saddle = hex2rgb(kit.get("mau_co", "#0D47A1"))
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))

    def leg(x, off, col):
        a = amp * math.sin(TAU * (ph + off))
        top = (x, -70 - bob)
        k = _pt(top, a, 44)
        f = _pt(k, a - (28 if a > 0 else 4), 40)
        _seg(ctx, top, k, 10, col)
        _seg(ctx, k, f, 7, col)
        _poly(ctx, [(f[0] - 3, f[1] - 2), (f[0] + 7, f[1] - 2), (f[0] + 7, f[1] + 3), (f[0] - 3, f[1] + 3)], INK, lw=0.8)

    leg(-48, 0.5, dark)
    leg(40, 0.0, dark)
    ctx.move_to(-70, -92 - bob)
    ctx.curve_to(-95, -80, -98, -50 + 6 * s, -92, -40 + 6 * s)
    ctx.set_line_width(7)
    _c(ctx, INK)
    ctx.stroke()
    ctx.save()
    ctx.translate(-5, -88 - bob)
    ctx.scale(1.0, 0.45)
    ctx.arc(0, 0, 68, 0, TAU)
    ctx.restore()
    _c(ctx, COAT)
    ctx.fill_preserve()
    ctx.set_line_width(2)
    _c(ctx, OUTLINE)
    ctx.stroke()
    # sóng lưng sáng theo nhịp nhún, bụng tối
    _ell(ctx, 6, -80 - bob + 2 * s, 50, 11, shade(COAT, LIGHT_K))
    _ell(ctx, -5, -72 - bob, 56, 6, shade(COAT, 0.6), a=0.6)
    _seg(ctx, (-40, -96 - bob), (30, -96 - bob + 2 * s), 1.6, mix(COAT, (1, 1, 1), 0.3), outline=False)
    nod = 4 * s if run else 0
    _poly(ctx, [(40, -100 - bob), (62, -142 - bob + nod), (80, -136 - bob + nod), (62, -86 - bob)], COAT)
    _poly(ctx, [(62, -146 - bob + nod), (98, -128 - bob + nod), (96, -114 - bob + nod), (66, -124 - bob + nod)], COAT)
    _seg(ctx, (60, -144 - bob + nod), (36, -102 - bob), 6, INK, outline=False)
    _circle(ctx, 80, -134 - bob + nod, 2, (0, 0, 0), outline=False)
    leg(-38, 0.5, COAT)
    leg(50, 0.0, COAT)
    _poly(ctx, [(-28, -108 - bob), (22, -108 - bob), (18, -94 - bob), (-24, -94 - bob)], saddle)
    _seg(ctx, (-28, -95 - bob), (22, -95 - bob), 3, trim, outline=False)


def _horse_dead(ctx, kit):
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    _ell(ctx, -5, -16, 68, 22, COAT, outline=True, lw=2)
    _poly(ctx, [(50, -22), (92, -18), (90, -10), (48, -12)], COAT)
    _poly(ctx, [(-28, -28), (22, -28), (18, -14), (-24, -14)], hex2rgb(kit.get("mau_co", "#0D47A1")))
    _seg(ctx, (-28, -15), (22, -15), 3, trim, outline=False)


def _full(ctx, kit, anim, ph, expr, mouth):
    p = _pose(anim, ph)
    dead = anim == "dead"
    _shadow(ctx, 90)
    if dead:
        _horse_dead(ctx, kit)
    else:
        _horse(ctx, kit, anim, ph)
    ctx.save()
    if dead:
        ctx.translate(-10, -12)
        ctx.rotate(-math.pi / 2)
    else:
        ctx.translate(-4, -112 - p["bob"])
        if p["rot"]:
            ctx.rotate(math.radians(p["rot"]))
    _rider(ctx, kit, p, anim, ph, expr, mouth)
    ctx.restore()


def _bust(ctx, kit, anim, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    raise_arm = expr in ("angry", "shout", "determined")
    bob = 0.8 * math.sin(TAU * ph) if anim == "idle" else 0.0
    ctx.save()
    ctx.translate(0, bob)
    _poly(ctx, [(-30, -14), (30, -14), (44, -6), (48, 14), (50, 60), (-50, 60), (-48, 14), (-44, -6)], ROBE)
    _poly(ctx, [(4, -14), (30, -14), (44, -6), (48, 14), (50, 60), (4, 60)], shade(ROBE, LIGHT_K), outline=False)
    # nếp vai và gấp áo để có khối
    _seg(ctx, (-40, -8), (-30, -13), 2, mix(ROBE, (1, 1, 1), 0.35), outline=False)
    _seg(ctx, (-30, 20), (-26, 58), 1.2, shade(ROBE, 0.7), outline=False)
    _seg(ctx, (-16, -16), (0, 6), 3, trim, outline=False)
    _seg(ctx, (16, -16), (0, 6), 3, trim, outline=False)
    _poly(ctx, [(-6, -22), (6, -22), (6, -8), (-6, -8)], skin, lw=1)
    if raise_arm:
        # tay áo nối từ vai phải, chồng lên thân có viền để liền mạch
        sh = (34, -12)
        el = (46, -30)
        hd = (46, -48)
        _seg(ctx, sh, el, 14, ROBE)
        _seg(ctx, el, hd, 11, ROBE)
        _seg(ctx, (sh[0] - 1, sh[1] + 2), sh, 5, shade(ROBE, LIGHT_K), outline=False)
        _seg(ctx, (el[0] + 2, el[1]), (hd[0] + 2, hd[1]), 2, shade(ROBE, 0.7), outline=False)
        _circle(ctx, hd[0], hd[1] - 4, 6, skin, lw=1.2)
    ctx.save()
    ctx.translate(0, -38)
    _hat(ctx, kit, 0, 0)
    _face(ctx, 1.8, kit, expr, mouth, beard=True)
    ctx.restore()
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view='full': toàn thân cưỡi ngựa, gốc ở điểm chạm đất, 100 đơn vị = 1,8 m.
    view='bust': cận cảnh nửa người, gốc ở giữa ngực, đầu cao khoảng 60 đơn vị."""
    kit = kit or {}
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, anim, ph, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
