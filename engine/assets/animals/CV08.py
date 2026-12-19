# -*- coding: utf-8 -*-
"""CV08 - Ngựa giáp Minh (horse_armored).

Ngựa cắt giấy, đắp giáp sắt (chanfron, giáp cổ vảy, giáp hông, giáp ngực),
thảm yên chàm viền vàng, tua đỏ. Gốc ở điểm chạm đất, đầu quay sang phải.
100 đơn vị = 1,8 m. Bảng màu Minh cố định; kit được nhận để đồng bộ giao diện.
Ánh sáng: nguồn từ trên bên trái (buổi sáng); mặt dưới và bên phải tối hơn.
"""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "CV08", "ten": "Ngựa giáp Minh", "height_m": 2.1}

TAU = math.tau
COAT = (0.36, 0.25, 0.16)
COAT_DK = shade(COAT, 0.62)
IRON = (0.50, 0.52, 0.55)
IRON_HI = mix(IRON, (1.0, 1.0, 1.0), 0.35)
IRON_DK = shade(IRON, 0.62)
LAC = (0.12, 0.17, 0.30)          # thảm yên chàm
GOLD = (0.88, 0.72, 0.30)
RED = (0.74, 0.14, 0.10)
LEATHER = (0.34, 0.20, 0.10)
HOOF = (0.12, 0.09, 0.07)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ellipse(ctx, cx, cy, rx, ry, rgb, outline=True, lw=2.0):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _gait(anim, ph):
    """Tham số chuyển động cho từng anim. offs = (near_hind, near_front, far_hind, far_front)."""
    s = math.sin(TAU * ph)
    g = dict(amp=0.0, bend=0.0, bob=0.0, drop=0.0, tail=0.0, rot=0.0,
             offs=(0.0, 0.25, 0.5, 0.75))
    if anim == "idle":
        g["bob"] = 0.8 * s
        g["tail"] = 4 * s
    elif anim == "walk":
        g.update(amp=20, bend=14, bob=2.2 * abs(s), drop=3 * math.sin(TAU * 2 * ph), tail=6 * s)
    elif anim == "run":
        g.update(amp=36, bend=38, bob=6 * abs(s), drop=2 * s, tail=10 * s,
                 offs=(0.0, 0.12, 0.40, 0.52))
    elif anim == "attack":            # lao tới, đầu cúi, thân nhô
        g.update(amp=30, bend=30, bob=5 * abs(s), drop=26 + 3 * s, tail=12 * s,
                 offs=(0.0, 0.12, 0.40, 0.52))
    elif anim == "die":
        t = min(1.0, ph * 1.3)
        g.update(amp=10 * (1 - t), bend=0, drop=24 * t, rot=88 * t, offs=(0.0, 0.1, 0.2, 0.3))
    elif anim == "dead":
        g.update(amp=0, drop=24, rot=88)
    return g


def _leg(ctx, top, off, g, ph, col, greave=False):
    a = g["amp"] * math.sin(TAU * (ph + off))
    lift = max(0.0, -math.cos(TAU * (ph + off)))
    bend = g["bend"] * lift
    knee = _pt(top, a, 36)
    hoof = _pt(knee, a - bend, 34)
    _seg(ctx, top, knee, 10, col)
    _seg(ctx, knee, hoof, 8, col)
    if greave:
        _seg(ctx, mix(knee, hoof, 0.25), hoof, 10, IRON)
        _seg(ctx, mix(knee, hoof, 0.30), mix(knee, hoof, 0.32), 1.5, IRON_HI, outline=False)
    _circle(ctx, hoof[0], hoof[1], 4, HOOF, outline=False)


def _lamella(ctx, quad, rows, cols):
    """Vảy sắt xếp hàng trong tứ giác quad = [trái-trên, phải-trên, phải-dưới, trái-dưới]."""
    def P(u, v):
        top = mix(quad[0], quad[1], u)
        bot = mix(quad[3], quad[2], u)
        return mix(top, bot, v)

    ctx.save()
    ctx.move_to(*quad[0])
    for p in quad[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.clip()
    for i in range(rows):
        v0, v1 = i / rows, (i + 1) / rows
        shift = 0.5 if i % 2 else 0.0
        for j in range(-1, cols + 1):
            u0 = (j + shift) / cols
            u1 = u0 + 1.0 / cols
            vb = v1 - 0.10 / rows
            pts = [P(u0, v0), P(u1, v0), P(u1, vb), P(u0, vb)]
            _poly(ctx, pts, IRON, lw=1.0)
            _seg(ctx, P(u0 + 0.1 / cols, v0 + 0.12 / rows), P(u1 - 0.1 / cols, v0 + 0.12 / rows),
                 1.2, IRON_HI, outline=False)
    ctx.restore()


def _ground_shift(rot):
    """Đẩy hình lên để điểm thấp nhất khi ngã chạm y = 0 (pivot là móng trước)."""
    if not rot:
        return 0.0
    r = math.radians(rot)
    s, c = math.sin(r), math.cos(r)
    pts = [(-78, -100), (64, -100), (-50, -62), (40, -62), (-48, 0), (38, 0), (112, -120), (-100, -70)]
    return max((x - 38) * s + y * c for x, y in pts)


def _tail(ctx, g, b):
    t = g["tail"]
    ctx.new_path()
    ctx.move_to(-70, -100 - b)
    ctx.curve_to(-98, -92, -106, -62 + t, -94, -40 + 2 * t)
    ctx.set_line_cap(1)
    ctx.set_line_width(11)
    _c(ctx, OUTLINE)
    ctx.stroke_preserve()
    ctx.set_line_width(7)
    _c(ctx, COAT_DK)
    ctx.stroke()


def _head(ctx, oy):
    """Đầu và chanfron (mặt giáp sắt). oy = độ hạ đầu trừ độ nhún thân."""
    def Y(pts):
        return [(x, y + oy) for x, y in pts]

    # tai, đầu
    _poly(ctx, Y([(82, -152), (79, -168), (90, -155)]), COAT_DK)
    _poly(ctx, Y([(78, -150), (92, -148), (106, -132), (114, -124), (108, -114), (92, -110), (80, -118)]), COAT)
    # chanfron: mặt giáp sắt phủ từ trán tới mũi
    _poly(ctx, Y([(80, -152), (94, -149), (110, -134), (116, -124), (110, -114), (96, -116), (84, -124)]), IRON)
    _seg(ctx, (82 + 0, -147 + oy), (112, -127 + oy), 1.3, IRON_HI, outline=False)
    _seg(ctx, (96, -116 + oy), (84, -124 + oy), 1.2, IRON_DK, outline=False)
    # đinh tán
    for (x, y) in ((90, -140), (100, -132), (106, -124)):
        _circle(ctx, x, y + oy, 1.4, GOLD, outline=False)
    # mắt và lỗ mũi
    _circle(ctx, 95, -136 + oy, 2.2, (0.06, 0.04, 0.03), outline=False)
    _circle(ctx, 95.6, -136.8 + oy, 0.7, (0.95, 0.95, 0.9), outline=False)
    _circle(ctx, 112, -124 + oy, 1.8, (0.08, 0.05, 0.04), outline=False)
    # tua đỏ đầu và dây cương
    _poly(ctx, Y([(84, -151), (86, -163), (93, -158), (90, -150)]), RED, lw=1.2)
    _seg(ctx, (98, -116 + oy), (102, -102 + oy), 3, RED)
    _seg(ctx, (86, -116 + oy), (80, -104 + oy), 2.5, LEATHER)


def draw(ctx, kit, anim="walk", ph=0.0, rider=None):
    g = _gait(anim, ph)
    b = g["bob"]
    dy = g["drop"]
    oy = dy - b
    rot = g["rot"]

    ctx.save()
    # bóng đổ dưới chân (không xoay theo ngựa)
    ctx.save()
    ctx.translate(0, 0)
    ctx.scale(118, 11)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.28)
    ctx.fill()

    shift = _ground_shift(rot)
    ctx.translate(0, -shift)
    if rot:
        ctx.translate(38, 0)
        ctx.rotate(math.radians(rot))
        ctx.translate(-38, 0)

    hind_off, front_off, far_hind_off, far_front_off = g["offs"]
    hip_b, sh_f = (-50, -72 - b), (36, -72 - b)

    # chân xa (tối hơn)
    _leg(ctx, hip_b, far_hind_off, g, ph, shade(COAT, 0.6))
    _leg(ctx, sh_f, far_front_off, g, ph, shade(COAT, 0.6))
    # đuôi
    _tail(ctx, g, b)

    # thân: bóng tối phía dưới, vùng sáng phía trên
    _ellipse(ctx, -6, -96 - b, 72, 30, COAT_DK)
    _ellipse(ctx, -10, -102 - b, 56, 17, COAT, outline=False)

    # giáp hông bằng vảy (dưới thảm yên)
    _lamella(ctx, [(-56, -86 - b), (32, -86 - b), (32, -66 - b), (-50, -64 - b)], 3, 7)

    # thảm yên chàm viền vàng
    _poly(ctx, [(-44, -124 - b), (34, -124 - b), (42, -88 - b), (36, -64 - b), (-38, -64 - b), (-50, -90 - b)],
          LAC, lw=2.0)
    for i in range(3):   # đường khâu thảm
        yy = -112 - b + i * 12
        _seg(ctx, (-40, yy), (36, yy + 1), 1, shade(LAC, 1.3), outline=False)
    _seg(ctx, (-38, -66 - b), (36, -66 - b), 2.5, GOLD, outline=False)
    for x in (-30, -6, 18):   # tua đỏ
        _seg(ctx, (x, -65 - b), (x, -54 - b), 3, RED)

    # yên và người cưỡi
    _poly(ctx, [(-20, -130 - b), (14, -130 - b), (16, -121 - b), (-22, -121 - b)], LEATHER, lw=1.5)
    if rider:
        ctx.save()
        ctx.translate(-4, -128 - b)
        rider(ctx)
        ctx.restore()

    # giáp ngực
    _lamella(ctx, [(34, -110 - b), (60, -102 - b), (58, -70 - b), (36, -72 - b)], 4, 3)

    # chân gần (có giáp ống chân trước)
    _leg(ctx, hip_b, hind_off, g, ph, COAT)
    _leg(ctx, sh_f, front_off, g, ph, COAT, greave=True)

    # cổ, giáp cổ
    neck = [(22, -122 - b), (82, -150 + oy), (92, -130 + oy), (50, -82 - b)]
    _poly(ctx, neck, COAT)
    _lamella(ctx, [(24, -120 - b), (80, -148 + oy), (88, -128 + oy), (48, -86 - b)], 4, 5)

    # đầu
    _head(ctx, oy)

    ctx.restore()
