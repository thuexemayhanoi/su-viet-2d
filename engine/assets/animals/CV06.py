# -*- coding: utf-8 -*-
"""CV06 - Ngựa chiến phương Bắc (engine_type: horse_war).

Kiểu cắt giấy 2D bằng cairo: viền nâu sẫm, mảng màu phẳng, một nguồn sáng
phía trên-trái, mặt tối đổ khối, bóng đổ trên đất. Gốc tọa độ = điểm chạm đất,
ngựa quay mặt sang phải. 100 đơn vị = 1,8 m. Không đọc file, không mạng,
không random toàn cục.
"""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

TAU = math.tau

META = {
    "id": "CV06",
    "ten": "Ngựa chiến phương Bắc",
    "loai": "Con vật",
    "engine_type": "horse_war",
    "height_m": 1.45,
}

COAT = (0.42, 0.26, 0.15)
COAT_D = shade(COAT, 0.62)
COAT_DD = shade(COAT, 0.45)
COAT_L = mix(COAT, (1.0, 0.92, 0.78), 0.35)
COAT_LEG = mix(COAT, (1.0, 0.92, 0.78), 0.14)
MANE = (0.12, 0.08, 0.05)
HOOF = (0.11, 0.08, 0.06)
LEATHER = (0.30, 0.19, 0.10)
BRASS = (0.80, 0.65, 0.28)
BLANKET_DEF = (0.16, 0.19, 0.30)
EYE_W = (0.95, 0.92, 0.85)
DARK = (0.05, 0.03, 0.02)
LEG_UP = 40.0
LEG_LO = 40.0


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, cx, cy, rx, ry, rgb, a=1.0, outline=False, lw=2.2):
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


def _ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def _gait(anim, ph):
    s = math.sin(TAU * ph)
    g = dict(amp=0.0, bend=0.0, bob=0.0, pitch=0.0, offs=(0.0, 0.0, 0.0, 0.0),
             tail=0.0, ear=0.0, shadow=118.0, nod=0.0)
    if anim == "idle":
        g.update(bob=0.8 * s, pitch=1.5 * s, tail=3 * s, ear=1.5 * s)
    elif anim == "walk":
        g.update(amp=14, bend=14, bob=1.6 * abs(s), pitch=3 * s, tail=4 * s,
                 offs=(0.0, 0.5, 0.5, 0.0), ear=1.0 * s, nod=2.5 * s)
    elif anim == "run":
        # gallop kiểu hai nhịp: thân nhún theo sải, đầu gật ngược pha
        g.update(amp=26, bend=38, bob=6 * abs(math.sin(TAU * ph * 2)), pitch=-3 * s,
                 tail=8 * s, offs=(0.0, 0.5, 0.25, 0.75), ear=-1.0,
                 shadow=128.0, nod=-4 * s)
    elif anim == "attack":
        g.update(amp=28, bend=42, bob=7 * abs(math.sin(TAU * ph * 2)), pitch=-10,
                 tail=10 * s, offs=(0.0, 0.5, 0.25, 0.75), ear=-3.0,
                 shadow=134.0, nod=-6 * s)
    return g


def _leg_angles(g, ph, off):
    t = TAU * (ph + off)
    a = g["amp"] * math.sin(t)
    lift = _ease(math.cos(t) * 2.0 - 0.2)
    return a, g["bend"] * lift


def _limb(ctx, p, q, w0, w1, col, hi=True):
    """Chi thuôn: đổ khối tối phía khuất, điểm sáng phía đón sáng (trái)."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    pts = [(p[0] + nx * w0 / 2, p[1] + ny * w0 / 2), (q[0] + nx * w1 / 2, q[1] + ny * w1 / 2),
           (q[0] - nx * w1 / 2, q[1] - ny * w1 / 2), (p[0] - nx * w0 / 2, p[1] - ny * w0 / 2)]
    _poly(ctx, pts, col, lw=1.8)
    if hi:
        _seg(ctx, (p[0] - nx * w0 * 0.22, p[1] - ny * w0 * 0.22),
             (q[0] - nx * w1 * 0.22, q[1] - ny * w1 * 0.22), 1.6,
             mix(col, (1, 0.95, 0.85), 0.4), outline=False)
        _seg(ctx, (p[0] + nx * w0 * 0.3, p[1] + ny * w0 * 0.3),
             (q[0] + nx * w1 * 0.3, q[1] + ny * w1 * 0.3), 2.4,
             shade(col, 0.6), outline=False)


def _leg(ctx, top, a, b, sign, col, low, w, contact=True, hi=True):
    """Chân: đùi cơ bắp, khớp (khuỷu/hock), cẳng, khớp cổ chân, móng tròn."""
    knee = _pt(top, a, LEG_UP)
    foot = _pt(knee, a + sign * b, LEG_LO)
    # đùi/cẳng dày hơn ở đầu trên, thắt ở cổ chân
    _limb(ctx, top, knee, w + 6, w + 1, col, hi)
    _limb(ctx, knee, foot, w * 0.9, w * 0.55, low, hi)
    _circle(ctx, knee[0], knee[1], (w - 1) / 2 + 1.5, col, lw=1.2)
    # khớp cổ chân (fetlock) và móng
    fx, fy = foot
    _circle(ctx, fx, fy - 6, w * 0.38, low, lw=1.0)
    _poly(ctx, [(fx - 7, fy - 3), (fx + 9, fy - 3), (fx + 11, fy + 1), (fx + 9, fy + 3),
                (fx - 8, fy + 3), (fx - 9, fy)], HOOF, lw=1.2)
    _seg(ctx, (fx - 5, fy + 1), (fx + 7, fy + 1), 1.0, (0.35, 0.28, 0.22), outline=False)
    if contact and fy > -6:
        _ell(ctx, fx + 2, 0.5, 11, 2.8, (0, 0, 0), a=0.38)


def _neck_head(ctx, g, bob):
    """Cổ thuôn có vòng cung, bờm nối liền sống cổ, đầu có hàm, mũi, mắt, tai."""
    ctx.save()
    ctx.translate(40, -110)
    ctx.rotate(math.radians(g["pitch"]))
    ctx.translate(-40, 110)
    b = bob + g["nod"]
    # cổ: thuôn dần lên đầu, cổ dày ở gốc
    neck = [(8, -126 - b), (52, -164 - b), (74, -150 - b), (66, -112 - b),
            (60, -90 - b), (24, -84 - b), (8, -100 - b)]
    _poly(ctx, neck, COAT)
    # đổ khối: phía dưới (khuất) tối, sống cổ sáng
    _poly(ctx, [(24, -84 - b), (60, -90 - b), (62, -104 - b), (30, -100 - b)], COAT_D, outline=False)
    _seg(ctx, (20, -116 - b), (56, -156 - b), 5, COAT_L, outline=False)
    # bờm: dải liền từ đỉnh đầu dọc sống cổ
    _seg(ctx, (10, -124 - b), (50, -166 - b), 11, MANE, outline=False)
    for i in range(5):
        x = 16 + i * 8
        y = -118 + i * 6 - b * 0.5
        _poly(ctx, [(x, y), (x + 11, y - 5), (x + 6, y + 4)], MANE, lw=0.8)
    # tai
    e = g["ear"]
    _poly(ctx, [(52, -162 - b), (56 + e, -186 - b), (66, -166 - b)], COAT, lw=1.6)
    _poly(ctx, [(56, -166 - b), (58 + e, -178 - b), (63, -168 - b)], COAT_D, outline=False)
    # đầu: trán dài, mõm thuôn, hàm dưới tối
    head = [(50, -160 - b), (90, -150 - b), (108, -134 - b), (110, -122 - b),
            (100, -116 - b), (84, -114 - b), (68, -116 - b), (60, -132 - b)]
    _poly(ctx, head, COAT)
    _poly(ctx, [(66, -116 - b), (98, -116 - b), (84, -110 - b)], COAT_D, outline=False)  # bóng hàm
    _poly(ctx, [(78, -146 - b), (104, -138 - b), (100, -128 - b), (80, -132 - b)], COAT_L, outline=False)
    # mũi (lỗ mũi) và miệng
    _circle(ctx, 105, -128 - b, 2.2, COAT_DD, outline=False)
    _seg(ctx, (92, -118 - b), (104, -120 - b), 1.8, DARK, outline=False)
    # mắt có lông mày
    _circle(ctx, 78, -147 - b, 3.6, EYE_W, outline=False)
    _circle(ctx, 79, -147 - b, 2.1, DARK, outline=False)
    _seg(ctx, (72, -153 - b), (84, -152 - b), 2.0, MANE, outline=False)
    # dây cương và hàm thiếc
    ctx.move_to(104, -124 - b)
    ctx.curve_to(84, -112 - b, 52, -108 - b, 26, -108 - b)
    ctx.set_line_width(2.0)
    _c(ctx, LEATHER)
    ctx.stroke()
    _circle(ctx, 98, -122 - b, 2.2, BRASS, lw=1.0)
    ctx.restore()


def _draw_transform(ctx, anim, ph):
    if anim == "die":
        rot = -90.0 * min(1.0, ph * 1.3)
    elif anim == "dead":
        rot = -90.0
    else:
        return False
    k = min(1.0, -rot / 90.0)
    ctx.translate(0, -30)
    ctx.rotate(math.radians(rot))
    ctx.translate(0, 30)
    ctx.translate(0, 12 * k)
    return True


def _saddle(ctx, bob, blanket, trim):
    b = bob
    _poly(ctx, [(-28, -118 - b), (20, -120 - b), (26, -98 - b), (-24, -96 - b)], blanket, lw=1.5)
    _seg(ctx, (-24, -97 - b), (26, -99 - b), 2, trim, outline=False)
    _poly(ctx, [(-16, -124 - b), (14, -126 - b), (12, -114 - b), (-14, -113 - b)], LEATHER, lw=1.5)
    _circle(ctx, 12, -127 - b, 3, BRASS, lw=1.0)
    _seg(ctx, (-6, -96 - b), (-4, -80 - b), 3, LEATHER, outline=False)
    _seg(ctx, (-6, -110 - b), (-8, -82 - b), 2.5, LEATHER, outline=False)
    _poly(ctx, [(-12, -78 - b), (-4, -78 - b), (-4, -72 - b), (-12, -72 - b)], BRASS, lw=1.0)


def draw(ctx, kit, anim="walk", ph=0.0, rider=None):
    """Vẽ ngựa chiến phương Bắc. anim: idle | walk | run | attack | die | dead."""
    kit = kit or {}
    ph = ph % 1.0
    g = _gait(anim, ph)
    bob = g["bob"]
    blanket = hex2rgb(kit["mau_co"]) if "mau_co" in kit else BLANKET_DEF
    trim = hex2rgb(kit["mau_vien"]) if "mau_vien" in kit else BRASS
    ctx.save()

    # bóng đổ trên đất: dài về phía phải (nguồn sáng trên-trái)
    _ell(ctx, 14, 0, g["shadow"], 9, (0, 0, 0), a=0.30)
    _ell(ctx, 0, 0, 80, 5, (0, 0, 0), a=0.22)

    _draw_transform(ctx, anim, ph)

    # chân xa: tối, khuất sau thân
    far_col, far_low = shade(COAT, 0.55), shade(COAT, 0.42)
    fh = _leg_angles(g, ph, g["offs"][2])
    ff = _leg_angles(g, ph, g["offs"][3])
    _leg(ctx, (-50, -80 - bob), fh[0], fh[1], +1, far_col, far_low, 12, hi=False)
    _leg(ctx, (26, -80 - bob), ff[0], ff[1], -1, far_col, far_low, 13, hi=False)

    # đuôi: neo ở mông (x ≈ -80), cong nhẹ, nằm trong khung
    sw = g["tail"]
    ctx.move_to(-76, -102 - bob)
    ctx.curve_to(-96, -96 - bob, -100 + sw, -70 - bob, -94 + sw * 1.2, -40 - bob)
    ctx.set_line_width(10)
    _c(ctx, OUTLINE)
    ctx.stroke_preserve()
    ctx.set_line_width(7)
    _c(ctx, MANE)
    ctx.stroke()

    # thân: bụng tối, ngực và mông đổ khối, lưng sáng
    _ell(ctx, -4, -86 - bob, 70, 27, COAT_D, outline=True)
    _ell(ctx, -4, -96 - bob, 66, 23, COAT)
    _ell(ctx, 40, -90 - bob, 20, 18, COAT, outline=False)
    _ell(ctx, -46, -92 - bob, 16, 16, COAT_D, a=0.6)
    _ell(ctx, -30, -106 - bob, 28, 6, COAT_L, a=0.6)
    _ell(ctx, 40, -100 - bob, 14, 6, COAT_L, a=0.35)
    _ell(ctx, 10, -68 - bob, 58, 8, COAT_DD, a=0.45)
    _ell(ctx, -4, -60 - bob, 50, 5, (0, 0, 0), a=0.25)
    # rim light mép lưng trên-trái
    _seg(ctx, (-60, -110 - bob), (50, -118 - bob), 1.8, COAT_L, outline=False)

    _saddle(ctx, bob, blanket, trim)
    _neck_head(ctx, g, bob)

    if rider is not None:
        ctx.save()
        ctx.translate(0, -119 - bob)
        rider(ctx)
        ctx.restore()

    # chân gần: sáng nhất, vẽ sau cùng
    nh = _leg_angles(g, ph, g["offs"][0])
    nf = _leg_angles(g, ph, g["offs"][1])
    _leg(ctx, (-42, -80 - bob), nh[0], nh[1], +1, COAT_LEG, (0.18, 0.12, 0.08), 13)
    _leg(ctx, (34, -80 - bob), nf[0], nf[1], -1, COAT_LEG, (0.18, 0.12, 0.08), 13)

    ctx.restore()
