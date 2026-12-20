# -*- coding: utf-8 -*-
"""CV06 - Ngựa chiến phương Bắc (engine_type: horse_war).

Cắt giấy 2D bằng cairo: viền nâu sẫm, mảng phẳng, nguồn sáng trên-trái,
mặt tối đổ khối, bóng dưới chân. Gốc = điểm chạm đất, ngựa quay sang phải.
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

S = 0.74   # hệ số thu nhỏ để cả đầu/tai nằm trong khung
COAT = (0.42, 0.26, 0.15)
COAT_D = shade(COAT, 0.62)
COAT_DD = shade(COAT, 0.45)
COAT_L = mix(COAT, (1.0, 0.92, 0.78), 0.35)
COAT_LEG = mix(COAT, (1.0, 0.92, 0.78), 0.06)
MANE = (0.12, 0.08, 0.05)
HOOF = (0.11, 0.08, 0.06)
LEATHER = (0.30, 0.19, 0.10)
BRASS = (0.80, 0.65, 0.28)
BLANKET_DEF = (0.16, 0.19, 0.30)
EYE_W = (0.95, 0.92, 0.85)
DARK = (0.05, 0.03, 0.02)
HIP_Y = -82.0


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
             tail=0.0, ear=0.0, shadow=92.0, nod=0.0)
    if anim == "idle":
        g.update(bob=0.8 * s, pitch=1.5 * s, tail=3 * s, ear=1.5 * s)
    elif anim == "walk":
        g.update(amp=15, bend=34, bob=1.6 * abs(s), pitch=2 * s, tail=4 * s,
                 offs=(0.0, 0.5, 0.5, 0.0), ear=1.0 * s, nod=2.5 * s)
    elif anim == "run":
        g.update(amp=28, bend=62, bob=5 * abs(math.sin(TAU * ph * 2)), pitch=-3 * s,
                 tail=8 * s, offs=(0.0, 0.5, 0.25, 0.75), ear=-1.0,
                 shadow=98.0, nod=-4 * s)
    elif anim == "attack":
        g.update(amp=30, bend=66, bob=6 * abs(math.sin(TAU * ph * 2)), pitch=-7,
                 tail=10 * s, offs=(0.0, 0.5, 0.25, 0.75), ear=-3.0,
                 shadow=100.0, nod=-5 * s)
    return g


def _leg_angles(g, ph, off):
    t = TAU * (ph + off)
    a = g["amp"] * math.sin(t)
    swing = max(0.0, math.cos(t))
    return a, g["bend"] * _ease(swing * 1.6 - 0.1)


def _limb(ctx, pts, ws, col, shaded):
    """Chân thon liền một khối: đùi to dần thu nhỏ tới cổ chân; sáng trái, tối phải."""
    n = len(pts)
    L, R, nm = [], [], []
    for i in range(n):
        a = pts[max(0, i - 1)]
        b = pts[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / d, dx / d
        if nx > 0:
            nx, ny = -nx, -ny          # nx<0: phía trái (đón sáng)
        nm.append((nx, ny))
        h = ws[i] / 2.0
        L.append((pts[i][0] + nx * h, pts[i][1] + ny * h))
        R.append((pts[i][0] - nx * h, pts[i][1] - ny * h))
    poly = L + R[::-1]
    ctx.set_line_join(1)
    ctx.new_path()
    ctx.move_to(*poly[0])
    for p in poly[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _c(ctx, col)
    ctx.fill_preserve()
    if shaded:
        ctx.save()
        ctx.clip_preserve()
        for i in range(n - 1):       # mặt tối phía phải
            p, q = pts[i], pts[i + 1]
            k = -0.28
            _seg(ctx, (p[0] - nm[i][0] * ws[i] * k, p[1] - nm[i][1] * ws[i] * k),
                 (q[0] - nm[i + 1][0] * ws[i + 1] * k, q[1] - nm[i + 1][1] * ws[i + 1] * k),
                 ws[i] * 0.5, shade(col, 0.6), outline=False)
            k = 0.26                 # vệt sáng phía trái
            _seg(ctx, (p[0] + nm[i][0] * ws[i] * k, p[1] + nm[i][1] * ws[i] * k),
                 (q[0] + nm[i + 1][0] * ws[i + 1] * k, q[1] + nm[i + 1][1] * ws[i + 1] * k),
                 max(1.4, ws[i] * 0.16), mix(col, (1, .95, .85), .4), outline=False)
        ctx.restore()
    ctx.set_line_width(2.2)
    _c(ctx, OUTLINE)
    ctx.stroke()


def _leg(ctx, top, a, b, col, w, shaded=True, fore=True):
    """Chân liền: đùi - đầu gối/khuỷu - cẳng - cổ chân - móng."""
    knee = _pt(top, a + (6 if fore else -8), 36)
    ang = a - b
    c = max(0.55, math.cos(math.radians(ang)))
    lo = min(62.0, max(34.0, -knee[1] / c))
    fet = _pt(knee, ang, lo - 9)
    hoof = _pt(fet, ang * 0.6 + 12, 9)
    top_w = w + (9 if not fore else 5)
    _limb(ctx, [top, knee, fet, hoof], [top_w, w - 4, w - 8, w - 5], col, shaded)
    # chỗ phình nhẹ ở đầu gối/hock (cùng màu, không viền tròn)
    _ell(ctx, knee[0], knee[1], (w - 4) * .62, (w - 4) * .55, col)
    _ell(ctx, fet[0], fet[1] + 1, (w - 8) * .62, (w - 8) * .5, shade(col, 0.85))
    fx, fy = hoof
    _poly(ctx, [(fx - 5, fy - 5), (fx + 5, fy - 5), (fx + 10, fy + 1), (fx + 8, fy + 3),
                (fx - 7, fy + 3)], HOOF, lw=1.4)
    _seg(ctx, (fx - 4, fy + 1), (fx + 7, fy + 1), 1.0, (0.35, 0.28, 0.22), outline=False)
    if fy > -5:
        _ell(ctx, fx + 2, 0.5, 11, 2.8, (0, 0, 0), a=0.4)


def _neck_head(ctx, g, bob):
    ctx.save()
    ctx.translate(30, -100)
    ctx.rotate(math.radians(g["pitch"]))
    ctx.translate(-30, 100)
    b = bob + g["nod"]
    ctx.new_path()
    ctx.move_to(-12, -118 - b)
    ctx.curve_to(8, -138 - b, 34, -158 - b, 54, -165 - b)
    ctx.curve_to(72, -163 - b, 92, -147 - b, 106, -134 - b)
    ctx.curve_to(113, -128 - b, 112, -120 - b, 104, -117 - b)
    ctx.curve_to(92, -114 - b, 80, -117 - b, 71, -113 - b)
    ctx.curve_to(66, -104 - b, 62, -94 - b, 54, -80 - b)
    ctx.line_to(14, -70 - b)
    ctx.line_to(-16, -92 - b)
    ctx.close_path()
    _c(ctx, COAT)
    ctx.fill_preserve()
    ctx.save()
    ctx.clip_preserve()
    _ell(ctx, 60, -84 - b, 34, 30, COAT_D, a=0.75)
    _ell(ctx, 88, -104 - b, 30, 9, COAT_D, a=0.7)
    _seg(ctx, (6, -124 - b), (46, -156 - b), 9, COAT_L, outline=False)
    _seg(ctx, (60, -154 - b), (100, -133 - b), 6, COAT_L, outline=False)
    _poly(ctx, [(94, -128 - b), (112, -126 - b), (108, -116 - b), (92, -118 - b)], COAT_L, outline=False)
    ctx.restore()
    ctx.set_line_width(2.2)
    _c(ctx, OUTLINE)
    ctx.stroke()
    # bờm
    ctx.move_to(-12, -121 - b)
    ctx.curve_to(8, -141 - b, 34, -161 - b, 52, -168 - b)
    ctx.set_line_width(9); _c(ctx, MANE); ctx.stroke()
    for i in range(5):
        t = i / 4.0
        x = -4 + 54 * t
        y = -126 - 38 * t - b
        _poly(ctx, [(x, y), (x + 5, y + 14), (x - 7, y + 9)], MANE, lw=0.8)
    # tai
    e = g["ear"]
    _poly(ctx, [(50, -163 - b), (55 + e, -184 - b), (66, -162 - b)], COAT, lw=1.6)
    _poly(ctx, [(55, -166 - b), (57 + e, -176 - b), (62, -166 - b)], COAT_DD, outline=False)
    # má, mũi, miệng, mắt
    ctx.move_to(68, -140 - b)
    ctx.curve_to(74, -131 - b, 72, -124 - b, 70, -118 - b)
    ctx.set_line_width(1.6); _c(ctx, COAT_DD); ctx.stroke()
    _circle(ctx, 106, -127 - b, 2.3, COAT_DD, outline=False)
    _seg(ctx, (90, -118 - b), (105, -120 - b), 1.8, DARK, outline=False)
    _circle(ctx, 80, -144 - b, 3.8, EYE_W, lw=1.0)
    _circle(ctx, 81, -144 - b, 2.1, DARK, outline=False)
    _seg(ctx, (73, -151 - b), (87, -149 - b), 2.2, MANE, outline=False)
    # cương
    ctx.move_to(103, -122 - b)
    ctx.curve_to(86, -112 - b, 56, -112 - b, 30, -106 - b)
    ctx.set_line_width(2.0); _c(ctx, LEATHER); ctx.stroke()
    _circle(ctx, 98, -121 - b, 2.2, BRASS, lw=1.0)
    ctx.restore()


def _draw_transform(ctx, anim, ph):
    if anim == "die":
        rot = -90.0 * min(1.0, ph * 1.3)
    elif anim == "dead":
        rot = -90.0
    else:
        return
    k = min(1.0, -rot / 90.0)
    ctx.translate(0, -30)
    ctx.rotate(math.radians(rot))
    ctx.translate(0, 30)
    ctx.translate(0, 12 * k)


def _saddle(ctx, bob, blanket, trim):
    b = bob
    _poly(ctx, [(-28, -116 - b), (20, -118 - b), (26, -94 - b), (-24, -92 - b)], blanket, lw=1.5)
    _poly(ctx, [(8, -117 - b), (20, -118 - b), (26, -94 - b), (14, -93 - b)], shade(blanket, 0.7), outline=False)
    _seg(ctx, (-24, -93 - b), (26, -95 - b), 2, trim, outline=False)
    _poly(ctx, [(-16, -122 - b), (14, -124 - b), (12, -113 - b), (-14, -112 - b)], LEATHER, lw=1.5)
    _circle(ctx, 12, -125 - b, 3, BRASS, lw=1.0)
    _seg(ctx, (-6, -93 - b), (-5, -76 - b), 3, LEATHER, outline=False)
    _poly(ctx, [(-10, -76 - b), (-1, -76 - b), (-1, -70 - b), (-10, -70 - b)], BRASS, lw=1.0)


def draw(ctx, kit, anim="walk", ph=0.0, rider=None):
    """Vẽ ngựa chiến phương Bắc. anim: idle | walk | run | attack | die | dead."""
    kit = kit or {}
    ph = ph % 1.0
    g = _gait(anim, ph)
    bob = g["bob"]
    blanket = hex2rgb(kit["mau_co"]) if "mau_co" in kit else BLANKET_DEF
    trim = hex2rgb(kit["mau_vien"]) if "mau_vien" in kit else BRASS
    ctx.save()
    ctx.translate(10, 0)
    ctx.scale(S, S)

    # bóng đổ dưới chân, kéo dài sang phải (ánh sáng từ trái)
    _ell(ctx, 8, 0, g["shadow"], 8, (0, 0, 0), a=0.28)
    _ell(ctx, 0, 0, 62, 4.5, (0, 0, 0), a=0.2)

    _draw_transform(ctx, anim, ph)

    far_col = shade(COAT, 0.58)
    top_y = HIP_Y - bob
    fh = _leg_angles(g, ph, g["offs"][2])
    ff = _leg_angles(g, ph, g["offs"][3])
    _leg(ctx, (-46, top_y), fh[0], fh[1], far_col, 15, shaded=False, fore=False)
    _leg(ctx, (30, top_y), ff[0], ff[1], far_col, 14, shaded=False)

    # đuôi
    sw = g["tail"]
    ctx.move_to(-62, -100 - bob)
    ctx.curve_to(-80, -96 - bob, -84 + sw, -72 - bob, -80 + sw * 1.1, -42 - bob)
    ctx.set_line_width(10); _c(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(7); _c(ctx, MANE); ctx.stroke()

    # thân
    _ell(ctx, -4, -86 - bob, 64, 27, COAT_D, outline=True)
    _ell(ctx, -4, -95 - bob, 60, 22, COAT)
    _ell(ctx, 38, -90 - bob, 20, 18, COAT)
    _ell(ctx, -44, -90 - bob, 16, 16, COAT_D, a=0.55)
    _ell(ctx, -26, -105 - bob, 26, 6, COAT_L, a=0.6)
    _ell(ctx, 38, -100 - bob, 13, 6, COAT_L, a=0.35)
    _ell(ctx, 8, -68 - bob, 52, 8, COAT_DD, a=0.45)
    _seg(ctx, (-54, -108 - bob), (44, -116 - bob), 1.8, COAT_L, outline=False)

    _neck_head(ctx, g, bob)
    _saddle(ctx, bob, blanket, trim)

    if rider is not None:
        ctx.save()
        ctx.translate(0, -117 - bob)
        ctx.scale(1.0 / S, 1.0 / S)
        rider(ctx)
        ctx.restore()

    nh = _leg_angles(g, ph, g["offs"][0])
    nf = _leg_angles(g, ph, g["offs"][1])
    _leg(ctx, (-38, top_y), nh[0], nh[1], COAT_LEG, 15, fore=False)
    _leg(ctx, (36, top_y), nf[0], nf[1], COAT_LEG, 14)

    ctx.restore()
