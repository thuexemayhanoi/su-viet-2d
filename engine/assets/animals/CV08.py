# -*- coding: utf-8 -*-
"""CV08 - Ngựa giáp Minh (horse_armored).

Ngựa cắt giấy, đắp giáp sắt (chanfron, giáp cổ vảy, giáp hông, giáp ngực),
thảm yên chàm viền vàng, tua đỏ. Gốc ở điểm chạm đất, đầu quay sang phải.
100 đơn vị = 1,8 m.
Ánh sáng: nguồn từ trên-trái (buổi sáng). Mặt lit là trên-trái, mặt tối là dưới-phải,
bóng đổ lệch về phải. Mọi bộ phận (thân, chân, cổ, vảy) dùng cùng một quy tắc sáng.
"""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "CV08", "ten": "Ngựa giáp Minh", "height_m": 2.1}

TAU = math.tau
COAT = (0.36, 0.25, 0.16)
COAT_DK = shade(COAT, 0.55)
COAT_HI = mix(COAT, (1.0, 0.92, 0.75), 0.25)
BELLY = shade(COAT, 0.42)
IRON = (0.50, 0.52, 0.55)
IRON_HI = mix(IRON, (1.0, 1.0, 1.0), 0.45)
IRON_DK = shade(IRON, 0.55)
LAC = (0.12, 0.17, 0.30)
GOLD = (0.88, 0.72, 0.30)
RED = (0.74, 0.14, 0.10)
LEATHER = (0.34, 0.20, 0.10)
LEATHER_HI = mix(LEATHER, (1.0, 0.9, 0.7), 0.25)
HOOF = (0.12, 0.09, 0.07)
LIGHT = (-0.7071, -0.7071)          # hướng tới nguồn sáng trên-trái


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


def _shadow(ctx, cx, cy, rx, ry, alpha):
    """Bóng đổ mềm: đặt alpha TRƯỚC khi fill (sửa lỗi bóng đen đặc)."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, alpha)
    ctx.fill()


def _gait(anim, ph):
    """offs = (near_hind, near_front, far_hind, far_front)."""
    s = math.sin(TAU * ph)
    g = dict(amp=0.0, bend=0.0, bob=0.0, drop=0.0, tail=0.0, rot=0.0,
             head=0.0, arch=0.0, offs=(0.0, 0.25, 0.5, 0.75))
    if anim == "idle":
        g.update(bob=0.8 * s, tail=4 * s, head=1.5 * s, arch=0.5 * s)
    elif anim == "walk":
        g.update(amp=18, bend=12, bob=2.4 * abs(s), drop=1.5 * math.sin(TAU * 2 * ph),
                 tail=6 * s, head=3 * s, arch=1.2 * math.cos(TAU * 2 * ph))
    elif anim == "run":
        g.update(amp=34, bend=30, bob=7 * abs(s), drop=2 * s, tail=10 * s, head=4 * s,
                 arch=2.5 * math.cos(TAU * 2 * ph), offs=(0.0, 0.12, 0.40, 0.52))
    elif anim == "attack":
        g.update(amp=28, bend=24, bob=5 * abs(s), drop=18 + 3 * s, tail=12 * s, head=8,
                 arch=2.0, offs=(0.0, 0.12, 0.40, 0.52))
    elif anim == "die":
        t = min(1.0, ph * 1.3)
        g.update(amp=8 * (1 - t), bend=0, drop=24 * t, rot=88 * t, head=10 * t,
                 offs=(0.0, 0.1, 0.2, 0.3))
    elif anim == "dead":
        g.update(amp=0, drop=24, rot=88, head=10)
    return g


def _limb(ctx, a, b, wa, wb, col, far=False):
    """Đoạn chi thon (rộng wa ở a, wb ở b) với mặt sáng trên-trái và mặt tối dưới-phải."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    if nx * LIGHT[0] + ny * LIGHT[1] < 0:      # đưa n về phía sáng
        nx, ny = -nx, -ny
    pts = [(a[0] + nx * wa, a[1] + ny * wa), (b[0] + nx * wb, b[1] + ny * wb),
           (b[0] - nx * wb, b[1] - ny * wb), (a[0] - nx * wa, a[1] - ny * wa)]
    _poly(ctx, pts, col, lw=1.8)
    if not far:
        # mặt tối (phía đối diện nguồn sáng)
        _seg(ctx, (a[0] - nx * wa * 0.5, a[1] - ny * wa * 0.5), (b[0] - nx * wb * 0.5, b[1] - ny * wb * 0.5),
             max(1.0, (wa + wb) * 0.25), shade(col, 0.72), outline=False)
        # vệt sáng
        _seg(ctx, (a[0] + nx * wa * 0.45, a[1] + ny * wa * 0.45), (b[0] + nx * wb * 0.45, b[1] + ny * wb * 0.45),
             max(1.0, (wa + wb) * 0.18), mix(col, (1, 1, 1), 0.22), outline=False)


def _leg(ctx, top, off, g, ph, col, front, far=False, greave=False):
    """Chân thon có đùi, cẳng, móng. Khuỷu (trước) gập ra sau, khuỳnh (sau) gập ra trước."""
    t = (ph + off) % 1.0
    sw = math.sin(TAU * t)
    lift = max(0.0, -math.cos(TAU * t))
    thigh = g["amp"] * sw * 0.7
    sign = -1.0 if front else 1.0
    shank = g["amp"] * sw * 0.35 + sign * g["bend"] * lift
    knee = _pt(top, thigh, 30)
    hoof = _pt(knee, shank, 28)
    if far:
        _limb(ctx, top, knee, 6.5, 5.0, col, far=True)
        _limb(ctx, knee, hoof, 5.0, 3.6, col, far=True)
    else:
        _limb(ctx, top, knee, 8.0, 5.2, col)
        _limb(ctx, knee, hoof, 5.2, 3.6, col)
    _circle(ctx, knee[0], knee[1], 3.6, col, lw=1.2)
    if greave:
        gp = mix(knee, hoof, 0.5)
        _limb(ctx, gp, hoof, 5.6, 4.2, IRON, far=far)
        if not far:
            _seg(ctx, (gp[0] - 1.5, gp[1]), (hoof[0] - 1.5, hoof[1]), 1.2, IRON_HI, outline=False)
    # móng: hình thang lớn hơn, dưới cùng sẫm, có viền sáng nhỏ
    _poly(ctx, [(hoof[0] - 6, hoof[1] - 3), (hoof[0] + 6, hoof[1] - 3),
                (hoof[0] + 7, hoof[1] + 4), (hoof[0] - 7, hoof[1] + 4)], HOOF, lw=1.2)
    if not far:
        _seg(ctx, (hoof[0] - 4, hoof[1] - 1.5), (hoof[0] + 4, hoof[1] - 1.5), 1.0, mix(HOOF, (1, 1, 1), 0.3), outline=False)
    return hoof


def _lamella(ctx, quad, rows, cols):
    """Vảy sắt xếp hàng trong tứ giác quad = [trái-trên, phải-trên, phải-dưới, trái-dưới].
    Sáng bên trái (phía nguồn sáng), tối bên phải."""
    def P(u, v):
        return mix(mix(quad[0], quad[1], u), mix(quad[3], quad[2], u), v)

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
            uc = min(1.0, max(0.0, (u0 + u1) / 2))
            col = mix(IRON_DK, IRON_HI, 0.85 - 0.6 * uc - 0.15 * v0)
            vb = v1 - 0.10 / rows
            _poly(ctx, [P(u0, v0), P(u1, v0), P(u1, vb), P(u0, vb)], col, lw=1.0)
            _seg(ctx, P(u0 + 0.1 / cols, v0 + 0.12 / rows), P(u1 - 0.1 / cols, v0 + 0.12 / rows),
                 1.2, IRON_HI, outline=False)
    ctx.restore()


def _ground_shift(rot):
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
    ctx.set_line_width(2)
    _c(ctx, COAT_HI)
    ctx.move_to(-72, -100 - b)
    ctx.curve_to(-96, -94, -100, -66 + t, -92, -46 + 2 * t)
    ctx.stroke()


def _head(ctx, oy, nod):
    """Đầu và chanfron. oy = độ hạ đầu; nod = gật nhẹ theo nhịp."""
    def Y(pts):
        return [(x, y + oy + nod) for x, y in pts]

    _poly(ctx, Y([(82, -152), (79, -170), (92, -156)]), COAT_DK)                    # tai
    _poly(ctx, Y([(76, -150), (92, -148), (108, -132), (116, -122), (110, -110),
                  (92, -108), (78, -116)]), COAT)                                   # đầu
    _poly(ctx, Y([(90, -148), (108, -132), (116, -122), (110, -112), (98, -118)]), COAT_HI, outline=False)
    _poly(ctx, Y([(80, -152), (94, -149), (110, -134), (118, -124), (112, -113),
                  (96, -116), (84, -124)]), IRON)                                   # chanfron
    _seg(ctx, (84, -147 + oy + nod), (112, -127 + oy + nod), 1.4, IRON_HI, outline=False)
    _seg(ctx, (96, -116 + oy + nod), (84, -124 + oy + nod), 1.2, IRON_DK, outline=False)
    for (x, y) in ((90, -140), (100, -132), (106, -124)):
        _circle(ctx, x, y + oy + nod, 1.5, GOLD, outline=False)
    _circle(ctx, 95, -137 + oy + nod, 2.4, (0.06, 0.04, 0.03), outline=False)
    _circle(ctx, 95.7, -137.8 + oy + nod, 0.8, (0.95, 0.95, 0.9), outline=False)
    _circle(ctx, 113, -124 + oy + nod, 1.9, (0.08, 0.05, 0.04), outline=False)
    _poly(ctx, Y([(84, -151), (86, -164), (94, -158), (90, -150)]), RED, lw=1.2)     # tua đỏ
    _seg(ctx, (98, -116 + oy + nod), (102, -101 + oy + nod), 3, RED)                 # dây cương
    _seg(ctx, (86, -116 + oy + nod), (80, -104 + oy + nod), 2.5, LEATHER)


def draw(ctx, kit, anim="walk", ph=0.0, rider=None):
    g = _gait(anim, ph)
    b = g["bob"]
    oy = g["drop"] - b
    rot = g["rot"]
    nod = g["head"]
    arch = g["arch"]

    ctx.save()
    # bóng đổ: vùng bóng mềm rộng + bóng tiếp xúc đậm dưới thân; lệch về phải (ánh sáng trên-trái)
    _shadow(ctx, 14, 0, 128, 11, 0.18)
    _shadow(ctx, 10, 0, 100, 7, 0.22)
    _shadow(ctx, 0, 0, 80, 4, 0.40)

    shift = _ground_shift(rot)
    ctx.translate(0, -shift)
    if rot:
        ctx.translate(38, 0)
        ctx.rotate(math.radians(rot))
        ctx.translate(-38, 0)

    hind_off, front_off, far_hind_off, far_front_off = g["offs"]
    hip_b, sh_f = (-50, -72 - b), (36, -72 - b)

    # chân xa (tối hơn, nằm sau thân)
    _leg(ctx, hip_b, far_hind_off, g, ph, shade(COAT, 0.5), front=False, far=True)
    _leg(ctx, sh_f, far_front_off, g, ph, shade(COAT, 0.5), front=True, far=True, greave=True)
    _tail(ctx, g, b)

    # thân: viền tối, bụng tối (dưới-phải), lưng sáng (trên-trái), độ cong lưng nhẹ
    _ellipse(ctx, -6, -96 - b + arch, 74, 31, COAT_DK)
    _ellipse(ctx, -6, -88 - b + arch, 66, 14, BELLY, outline=False)
    _ellipse(ctx, -10, -101 - b + arch, 62, 22, COAT, outline=False)
    _ellipse(ctx, -22, -110 - b + arch, 32, 9, COAT_HI, outline=False)

    # giáp hông
    _lamella(ctx, [(-56, -86 - b), (32, -86 - b), (32, -66 - b), (-50, -64 - b)], 3, 7)

    # thảm yên chàm viền vàng
    _poly(ctx, [(-44, -124 - b), (34, -124 - b), (42, -88 - b), (36, -64 - b),
                (-38, -64 - b), (-50, -90 - b)], LAC, lw=2.0)
    _seg(ctx, (-40, -121 - b), (30, -121 - b), 1.6, mix(LAC, (1, 1, 1), 0.2), outline=False)
    for i in range(3):
        yy = -112 - b + i * 12
        _seg(ctx, (-40, yy), (36, yy + 1), 1, shade(LAC, 1.3), outline=False)
    _seg(ctx, (-38, -66 - b), (36, -66 - b), 2.5, GOLD, outline=False)
    for x in (-30, -6, 18):
        _seg(ctx, (x, -65 - b), (x, -54 - b), 3, RED)

    # yên da có mép sáng
    _poly(ctx, [(-20, -130 - b), (14, -130 - b), (16, -121 - b), (-22, -121 - b)], LEATHER, lw=1.5)
    _seg(ctx, (-18, -128 - b), (12, -128 - b), 1.3, LEATHER_HI, outline=False)
    if rider:
        ctx.save()
        ctx.translate(-4, -128 - b)
        rider(ctx)
        ctx.restore()

    # giáp ngực
    _lamella(ctx, [(34, -110 - b), (60, -102 - b), (58, -70 - b), (36, -72 - b)], 4, 3)

    # chân gần
    _leg(ctx, hip_b, hind_off, g, ph, COAT, front=False)
    _leg(ctx, sh_f, front_off, g, ph, COAT, front=True, greave=True)

    # cổ: nối vào ngực
    neck = [(18, -118 - b), (80, -150 + oy + nod), (94, -128 + oy + nod), (48, -80 - b)]
    _poly(ctx, neck, COAT)
    _seg(ctx, (30, -110 - b), (72, -140 + oy + nod), 2, COAT_HI, outline=False)
    _seg(ctx, (44, -92 - b), (88, -124 + oy + nod), 3, COAT_DK, outline=False)
    _lamella(ctx, [(22, -118 - b), (80, -148 + oy + nod), (90, -126 + oy + nod), (48, -86 - b)], 4, 5)

    # đầu
    _head(ctx, oy, nod)

    ctx.restore()
