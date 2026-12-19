# -*- coding: utf-8 -*-
"""NV046 – Khúc Thừa Mỹ (905–930), Tiết độ sứ trẻ, kiêu ngạo.
Áo choàng tím #884EA0 khoác ngoài áo lam (kit K10), nón đồng, kiếm, khiên mây, cưỡi ngựa.
Nguồn sáng: trên-trái. view="full": gốc = điểm chạm đất. view="bust": gốc = giữa ngực."""
import math
from engine.rig import (pose, _seg, _poly, _circle, _pt, _weapon,
                        _shield, hex2rgb, shade, mix, OUTLINE)

META = {"id": "NV046", "ten": "Khúc Thừa Mỹ", "height": 1.0}

TAU = math.tau
PURPLE = hex2rgb("#884EA0")
HORSE = (0.36, 0.25, 0.16)
HOOF = (0.12, 0.09, 0.07)
DARK = (0.12, 0.08, 0.06)
LIP = (0.56, 0.28, 0.25)
MOUTH_IN = (0.22, 0.07, 0.06)
TEETH = (0.95, 0.93, 0.88)
BROW = (0.14, 0.09, 0.06)
HAIR = (0.08, 0.06, 0.05)
WHITE = (0.96, 0.94, 0.90)
BRONZE = mix(hex2rgb("#B8862B"), (0.8, 0.6, 0.2), 0.4)
LIGHT = (1.0, 0.95, 0.80)

# bi/bo: mày trong/ngoài (dương = xuống); o: mở mắt; lid: sụp mí (ngoài, trong);
# wr: nếp nhăn trán 0..1; cheek: nếp má; smile: mắt cong; mc: khóe miệng (dương = xệ)
EXPR = {
    "neutral":    dict(bi=0.0, bo=0.0, o=0.8, lid=(0.0, 0.0), wr=0.0, cheek=0.0, smile=False, mc=0.1),
    "angry":      dict(bi=3.4, bo=-1.6, o=0.45, lid=(-0.4, 1.4), wr=0.8, cheek=0.6, smile=False, mc=1.2),
    "determined": dict(bi=1.2, bo=0.1, o=0.6, lid=(0.0, 0.8), wr=0.4, cheek=0.3, smile=False, mc=0.3),
    "sad":        dict(bi=-2.4, bo=1.2, o=0.75, lid=(1.2, -0.5), wr=0.6, cheek=0.0, smile=False, mc=1.8),
    "shout":      dict(bi=-2.8, bo=-3.0, o=1.0, lid=(-0.5, -0.5), wr=1.0, cheek=0.5, smile=False, mc=0.3),
    "smile":      dict(bi=-0.5, bo=-0.5, o=0.0, lid=(0.0, 0.0), wr=0.0, cheek=0.9, smile=True, mc=-1.6),
    "fear":       dict(bi=-2.8, bo=-2.8, o=1.0, lid=(-1.4, -1.4), wr=0.7, cheek=0.0, smile=False, mc=0.6),
}
# nguyên âm: (bán trục ngang, dọc, độ chu môi 0..1)
VIS = {"A": (2.4, 2.1, 0.0), "E": (2.6, 1.0, 0.0), "I": (2.8, 0.6, 0.0),
       "O": (1.2, 1.9, 0.8), "U": (0.9, 0.9, 1.0)}


def _curve(ctx, pts, w, rgb):
    ctx.set_line_cap(1)
    ctx.set_line_join(1)
    ctx.set_line_width(w)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], 1.0)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.stroke()


def _ell(ctx, x, y, rx, ry, rgb):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], 1.0)
    ctx.fill()


def _ground(ctx, lean=0.0):
    """Bóng đổ: nguồn sáng trên-trái nên bóng dài và lệch sang phải."""
    ctx.save()
    ctx.translate(14, 0)
    ctx.scale(1.12, 0.1)
    ctx.arc(0, 0, 100, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.12)
    ctx.fill()
    ctx.save()
    ctx.scale(1.0, 0.07)
    ctx.arc(-4, 0, 88, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.30)
    ctx.fill()


# ---------------------------------------------------------------- đầu / mặt
def _head(ctx, kit, expr, mouth, skin):
    """Gốc = tâm đầu, bán kính 10, mặt hướng phải. Sáng trên-trái, tối dưới-phải."""
    ex = EXPR.get(expr, EXPR["neutral"])
    sh_skin = shade(skin, 0.74)
    _circle(ctx, -2.4, 1.0, 2.5, shade(skin, 0.9), lw=1.0)          # tai
    _circle(ctx, 0, 0, 10, sh_skin, lw=1.4)                          # khối đầu tối
    _circle(ctx, -0.9, -0.9, 9.1, skin, lw=1.2)                      # mặt sáng
    _ell(ctx, -3.8, -5.0, 2.8, 1.2, mix(skin, LIGHT, 0.5))           # vệt sáng trán
    # gò má và cằm: nếp tối đổ khối
    _ell(ctx, 4.0, 3.2, 2.4, 1.3, shade(skin, 0.82))
    _ell(ctx, 1.5, 8.6, 3.2, 0.9, shade(skin, 0.8))

    # nếp trán
    for i in range(2):
        if ex["wr"] > 0.2:
            yy = -6.6 + i * 1.6
            _curve(ctx, [(-1.6, yy + 0.3), (1.6, yy - 0.2 * ex["wr"]), (4.2, yy + 0.2)], 0.7, shade(skin, 0.6))

    ey = 0.6
    lb_base = ey - 1.5 + (1 - ex["o"]) * 2.2
    for x in (1.4, 5.0):
        _curve(ctx, [(x - 2.2, -3.2 + ex["bo"]), (x + 2.2, -3.2 + ex["bi"])], 1.5, BROW)
        if ex["smile"]:
            _curve(ctx, [(x - 1.8, ey + 0.6), (x, ey - 1.2), (x + 1.8, ey + 0.6)], 1.2, DARK)
            continue
        o = ex["o"]
        _ell(ctx, x, ey, 1.9, 0.7 + 0.8 * o, WHITE)
        pr = 0.65 if expr == "fear" else 0.9
        _circle(ctx, x + 0.4, ey + 0.1, pr, DARK, outline=False)
        _circle(ctx, x + 0.1, ey - 0.3, 0.3, WHITE, outline=False)  # ánh mắt
        lbL = lb_base + ex["lid"][0]
        lbR = lb_base + ex["lid"][1]
        _poly(ctx, [(x - 2.2, ey - 2.4), (x + 2.2, ey - 2.4), (x + 2.2, lbR), (x - 2.2, lbL)], skin, outline=False)
        _curve(ctx, [(x - 2.1, lbL), (x + 2.1, lbR)], 0.9, DARK)

    # nếp cười / nếp má theo cảm xúc
    if ex["cheek"] > 0:
        _curve(ctx, [(8.6, 1.2), (9.2, 3.4 + 0.5 * ex["cheek"]), (8.0, 4.6)], 0.8, shade(skin, 0.6))

    _curve(ctx, [(7.9, -0.6), (8.8, 2.2), (7.6, 2.8)], 1.0, shade(skin, 0.6))   # mũi

    # khẩu hình tiếng Việt: nguyên âm có độ mở và độ chu môi khác nhau
    mx, my = 6.0, 5.6
    c = ex["mc"]
    if mouth == "X":          # m, b, p: môi khép
        _curve(ctx, [(3.6, my + c), (mx, my + 0.1), (8.4, my + c * 0.8)], 1.4, (0.35, 0.14, 0.12))
    elif mouth == "F":        # ph, v: răng trên chạm môi dưới
        _poly(ctx, [(mx - 2.0, my - 0.6), (mx + 2.0, my - 0.6), (mx + 2.0, my + 0.4), (mx - 2.0, my + 0.4)],
              TEETH, outline=False)
        _ell(ctx, mx, my + 1.1 + c * 0.3, 2.2, 0.8, LIP)
    else:
        rx, ry, pout = VIS.get(mouth, VIS["A"])
        if expr == "shout":
            ry += 1.0
        elif expr == "fear":
            ry += 0.4
        cy = my + c * 0.4
        if pout > 0:              # chu môi: đẩy môi ra trước, miệng tròn nhỏ
            _ell(ctx, mx + 1.0, cy, rx + 1.2, ry + 1.2, LIP)
            _ell(ctx, mx + 1.0, cy, rx + 0.3, ry + 0.3, MOUTH_IN)
        else:
            _ell(ctx, mx, cy, rx + 0.5, ry + 0.5, LIP)
            _ell(ctx, mx, cy, rx, ry, MOUTH_IN)
        if mouth in ("E", "I") and expr != "shout":
            _poly(ctx, [(mx - rx + 0.4, cy - ry * 0.25), (mx + rx - 0.4, cy - ry * 0.25),
                        (mx + rx - 0.4, cy + 0.1), (mx - rx + 0.4, cy + 0.1)], TEETH, outline=False)

    _curve(ctx, [(4.6, 3.1), (6.5, 3.2), (8.4, 3.0)], 0.9, HAIR)   # ria

    # nón đồng: đáy y=-4.2, đỉnh -21, có mặt sáng và mặt tối
    _poly(ctx, [(-11, -4.2), (11, -4.2), (0, -21)], BRONZE, lw=1.6)
    _poly(ctx, [(0, -4.2), (11, -4.2), (0, -21)], shade(BRONZE, 0.75), outline=False)
    _poly(ctx, [(-3.5, -4.2), (3.5, -4.2), (0, -17)], mix(BRONZE, LIGHT, 0.35), outline=False)
    _seg(ctx, (-12, -4.4), (12, -4.4), 2.2, PURPLE, outline=False)
    _seg(ctx, (-4, -14), (-7, -8), 1.6, PURPLE, outline=False)


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, ph, expr, mouth):
    b = 1.0 * math.sin(TAU * ph)
    cloth = hex2rgb(kit.get("mau_ao", "#1565C0"))
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    _poly(ctx, [(-40, 2), (-36, -34 + b), (36, -34 + b), (40, 2)], shade(PURPLE, 0.8), lw=2.2)
    _seg(ctx, (-30, -30 + b), (-34, 0), 2.4, mix(PURPLE, LIGHT, 0.45), outline=False)
    _poly(ctx, [(-30, 4), (-28, -22 + b), (-12, -30 + b), (12, -30 + b), (28, -22 + b), (30, 4)], cloth, lw=2.2)
    _poly(ctx, [(4, -29 + b), (28, -22 + b), (30, 4), (4, 4)], shade(cloth, 0.62), outline=False)
    _seg(ctx, (-26, -18 + b), (-14, -27 + b), 2.4, mix(cloth, LIGHT, 0.5), outline=False)
    _poly(ctx, [(-7, -34 + b), (7, -34 + b), (7, -20), (-7, -20)], shade(skin, 0.8))
    _poly(ctx, [(-12, -30 + b), (12, -30 + b), (0, -14)], (0.92, 0.90, 0.85), lw=1.5)
    _seg(ctx, (-28, -2), (28, -2), 5, trim)
    _ell(ctx, 5, -34 + b, 10, 2.6, shade(skin, 0.55))    # bóng đầu đổ xuống vai
    ctx.save()
    ctx.translate(0, -54 + b * 0.3)
    ctx.scale(2.6, 2.6)
    _head(ctx, kit, expr, mouth, skin)
    ctx.restore()


# ---------------------------------------------------------------- ngựa
def _bob(anim, ph):
    s = abs(math.sin(TAU * ph))
    if anim in ("walk", "run"):
        return (5 if anim == "run" else 2.5) * s
    if anim == "attack":
        return 4 * s
    return 1.0 * s


def _leg(ctx, x, amp, phase, b, col):
    a = amp * math.sin(TAU * phase)
    top = (x, -72 - b)
    k = _pt(top, a, 34)
    f = _pt(k, a - (28 if a > 0 else 4), 32)
    _seg(ctx, top, k, 12, col)
    _seg(ctx, k, f, 9, col)
    _poly(ctx, [(f[0] - 5, f[1] + 1), (f[0] + 6, f[1] + 1), (f[0] + 6, f[1] + 7), (f[0] - 5, f[1] + 7)], HOOF, lw=1.0)


def _horse(ctx, kit, anim, ph):
    run = anim in ("run", "attack")
    s = math.sin(TAU * ph)
    b = _bob(anim, ph)
    amp = 34 if run else (18 if anim == "walk" else 3)
    dark = shade(HORSE, 0.68)
    nod = 4 * s if run else 0
    for x, off in ((-48, 0.5), (40, 0.0)):
        _leg(ctx, x, amp, ph + off, b, dark)
    ctx.move_to(-72, -92 - b)                                    # đuôi
    ctx.curve_to(-98, -82, -100, -52 + 5 * s, -94, -40 + 5 * s)
    ctx.set_line_width(8)
    ctx.set_source_rgba(0.12, 0.08, 0.05, 1.0)
    ctx.stroke()
    # thân: khối cong, bụng tối, lưng sáng
    ctx.save()
    ctx.translate(-5, -90 - b)
    ctx.scale(1.0, 0.5)
    ctx.arc(0, 0, 70, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(HORSE[0], HORSE[1], HORSE[2], 1.0)
    ctx.fill_preserve()
    ctx.set_line_width(2.2)
    ctx.set_source_rgba(OUTLINE[0], OUTLINE[1], OUTLINE[2], 1.0)
    ctx.stroke()
    _ell(ctx, -16, -116 - b, 32, 5, mix(HORSE, LIGHT, 0.3))      # ánh sáng lưng
    _ell(ctx, -4, -66 - b, 52, 7, shade(HORSE, 0.6))             # bóng bụng
    # cổ, đầu to hơn và có mõm
    _poly(ctx, [(38, -102 - b), (60, -146 - b + nod), (82, -140 - b + nod), (64, -86 - b)], HORSE, lw=2.2)
    _poly(ctx, [(64, -150 - b + nod), (100, -128 - b + nod), (96, -110 - b + nod), (68, -124 - b + nod)], HORSE, lw=2.2)
    _poly(ctx, [(84, -130 - b + nod), (102, -124 - b + nod), (96, -112 - b + nod)], shade(HORSE, 0.7), outline=False)
    _circle(ctx, 76, -138 - b + nod, 2.2, (0, 0, 0), outline=False)
    _circle(ctx, 77, -139 - b + nod, 0.7, WHITE, outline=False)
    for x, off in ((-38, 0.0), (50, 0.5)):
        _leg(ctx, x, amp, ph + off, b, HORSE)
    _poly(ctx, [(-28, -110 - b), (22, -110 - b), (18, -94 - b), (-24, -94 - b)],
          hex2rgb(kit.get("mau_co", "#0D47A1")))
    _seg(ctx, (-28, -95 - b), (22, -95 - b), 3, hex2rgb(kit.get("mau_vien", "#FFCA28")), outline=False)


# ---------------------------------------------------------------- người cưỡi
def _rider(ctx, kit, anim, ph, expr, mouth):
    """Gốc = hông người cưỡi (ngồi trên yên)."""
    robe = hex2rgb(kit.get("mau_ao", "#1565C0"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    pants = shade(robe, 0.6)
    akey = anim if anim in ("idle", "walk", "run", "attack") else "idle"
    p = pose(akey, ph, "slash")
    lean = p["lean"]
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    hip = (0.0, 0.0)
    sh = _pt(hip, 180 + lean, 34)
    hd = _pt(sh, 180 + lean, 14)

    def arm(a):
        e = _pt(sh, a[0], 16)
        h = _pt(e, a[0] + a[1], 16)
        return e, h, a[0] + a[1]

    def draw_arm(e, h, col):
        _seg(ctx, sh, e, 8.5, col)
        _seg(ctx, e, h, 7.5, col)
        _circle(ctx, h[0], h[1], 3.4, skin, lw=1.0)

    _poly(ctx, [(sh[0] - 4, sh[1] - 2), (sh[0] + 3, sh[1] + 1), (-20, 16), (-44, 20), (-40, 2)],
          shade(PURPLE, 0.8), lw=1.8)
    _seg(ctx, (sh[0] - 2, sh[1] + 2), (-30, 12), 2.2, mix(PURPLE, LIGHT, 0.45), outline=False)

    eB, hB, aB = arm(p["armB"])
    draw_arm(eB, hB, shade(robe, 0.7))
    _weapon(ctx, "saber", hB, aB, kit, 0.0, ph)

    _seg(ctx, hip, (22, 0), 10, shade(pants, 0.75))
    _seg(ctx, (22, 0), (28, 24), 9, shade(pants, 0.75))

    torso = [(hip[0] - 13 * n[0], hip[1] - 13 * n[1]), (hip[0] + 13 * n[0], hip[1] + 13 * n[1]),
             (sh[0] + 11 * n[0], sh[1] + 11 * n[1]), (sh[0] - 11 * n[0], sh[1] - 11 * n[1])]
    _poly(ctx, torso, robe, lw=2.0)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    _poly(ctx, [(mid[0] + 10 * n[0], mid[1] + 10 * n[1] + 1), (sh[0] + 11 * n[0], sh[1] + 11 * n[1]),
                (sh[0] - 11 * n[0], sh[1] - 11 * n[1]), (mid[0] - 10 * n[0], mid[1] - 10 * n[1] + 1)],
          shade(robe, 0.65), outline=False)
    _seg(ctx, (mid[0] - 11 * n[0], mid[1] - 11 * n[1] + 1), (mid[0] + 11 * n[0], mid[1] + 11 * n[1] + 1),
         3.5, armor, outline=False)
    _poly(ctx, [(-13, -2), (13, -2), (16, 17), (-16, 17)], shade(robe, 0.85), lw=1.5)
    _seg(ctx, (-13, -1), (13, -1), 3, trim, outline=False)
    _seg(ctx, hip, (22, 0), 10, pants)
    _seg(ctx, (22, 0), (28, 24), 9, pants)
    _poly(ctx, [(25, 21), (38, 22), (38, 27), (25, 27)], (0.15, 0.10, 0.07), lw=1)

    ctx.save()
    ctx.translate(hd[0], hd[1])
    _head(ctx, kit, expr, mouth, skin)
    ctx.restore()

    eF, hF, aF = arm(p["armF"])
    draw_arm(eF, hF, robe)
    if kit.get("khien"):
        _shield(ctx, kit.get("khien"), hF, kit)


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân cưỡi ngựa; view="bust": cận cảnh nửa người.
    anim: idle | walk | run | attack | die | dead. expr: neutral | angry | determined |
    sad | shout | smile | fear. mouth: X | A | E | I | O | U | F."""
    kit = kit or {}
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    elif anim == "dead":
        _ground(ctx)
        ctx.translate(-14, -14)
        ctx.rotate(-math.pi / 2)
        _rider(ctx, kit, "idle", 0.0, expr, mouth)
    elif anim == "die":
        k = min(1.0, ph * 1.3)
        _ground(ctx)
        _horse(ctx, kit, "idle", 0.0)
        ctx.translate(-4 - 30 * k, -100 + 86 * k)
        ctx.rotate(math.radians(-95 * k))
        _rider(ctx, kit, "die", ph, expr, mouth)
    else:
        _ground(ctx)
        _horse(ctx, kit, anim, ph)
        ctx.translate(-4, -100 - _bob(anim, ph))
        _rider(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
