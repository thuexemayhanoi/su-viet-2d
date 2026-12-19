# -*- coding: utf-8 -*-
"""CV08 - Ngựa giáp Minh (horse_armored), cắt giấy 2D bằng cairo.

Gốc tọa độ = điểm chạm đất, ngựa quay mặt sang phải. 100 đơn vị = 1,8 m.
Nguồn sáng chính ở trên-trái: mặt sáng ở trên-trái, bụng và mông tối,
bóng đổ kéo dài sang phải.
"""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "CV08", "ten": "Ngựa giáp Minh", "height_m": 1.9}

TAU = math.tau
COAT = (0.66, 0.64, 0.60)
COAT_LIT = mix(COAT, (1, 1, 1), 0.30)
COAT_DK = shade(COAT, 0.60)
COAT_FAR = shade(COAT, 0.72)
MANE = (0.14, 0.11, 0.09)
MANE_LIT = (0.30, 0.25, 0.22)
HOOF = (0.10, 0.08, 0.06)
IRON = (0.27, 0.28, 0.31)
IRON_DARK = (0.13, 0.14, 0.16)
IRON_HI = (0.55, 0.56, 0.60)
GOLD = (0.86, 0.68, 0.24)
CAPARISON = (0.17, 0.25, 0.44)
CAPARISON_DK = shade(CAPARISON, 0.6)
TASSEL = (0.72, 0.14, 0.10)
LEATHER = (0.22, 0.14, 0.09)
LEG_UP = 46.0      # đùi (thân -> khớp gối)
LEG_LO = 42.0      # cẳng (gối -> móng), cộng thêm bob để chạm đất


def _set(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell_path(ctx, cx, cy, rx, ry):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()


def _ell(ctx, cx, cy, rx, ry, rgb, a=1.0):
    _ell_path(ctx, cx, cy, rx, ry)
    _set(ctx, rgb, a)
    ctx.fill()


def _curve_seg(ctx, pts, w, rgb, outline=True):
    p0, c1, c2, p1 = pts
    if outline:
        ctx.move_to(*p0); ctx.curve_to(*c1, *c2, *p1)
        ctx.set_line_cap(1); ctx.set_line_width(w + 3); _set(ctx, OUTLINE); ctx.stroke()
    ctx.move_to(*p0); ctx.curve_to(*c1, *c2, *p1)
    ctx.set_line_cap(1); ctx.set_line_width(w); _set(ctx, rgb); ctx.stroke()


def _taper(ctx, p, q, w0, w1, rgb, lw=1.8):
    """Đoạn thon: rộng w0 tại p, w1 tại q, có viền."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    _poly(ctx, [(p[0] + nx * w0 / 2, p[1] + ny * w0 / 2), (q[0] + nx * w1 / 2, q[1] + ny * w1 / 2),
                (q[0] - nx * w1 / 2, q[1] - ny * w1 / 2), (p[0] - nx * w0 / 2, p[1] - ny * w0 / 2)],
          rgb, lw=lw)


def _ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def _params(anim, ph):
    s = math.sin(TAU * ph)
    p = dict(gait="stand", amp=0.0, bob=0.0, head=(0.0, 0.0), neck_fwd=0.0,
             tail=0.0, sy=1.0)
    if anim == "idle":
        p["bob"] = 0.8 * s
        p["tail"] = 4 * s
        p["head"] = (0.0, 3 * s)
    elif anim == "walk":
        p["gait"] = "walk"
        p["amp"] = 20.0
        p["bob"] = 2.0 * abs(math.sin(TAU * ph * 2))
        p["tail"] = 6 * s
        p["head"] = (0.0, 2 * math.sin(TAU * ph * 2))
    elif anim in ("run", "attack"):
        p["gait"] = "run"
        p["amp"] = 34.0
        p["bob"] = 5.0 * abs(s)
        p["tail"] = 10 * s
        if anim == "attack":
            p["neck_fwd"] = 6.0
            p["head"] = (6.0, 4 * s)
    elif anim == "die":
        e = _ease(ph * 1.25)
        p["sy"] = 1.0 - 0.68 * e
        p["amp"] = 28.0 * (1 - e) * s
        p["gait"] = "kick"
        p["head"] = (12 * e, 26 * e)
        p["tail"] = 10 * e
    elif anim == "dead":
        p["sy"] = 0.32
        p["head"] = (12.0, 26.0)
        p["tail"] = 10.0
    return p


def _leg(ctx, top, amp, off, ph, col, gait, bob, hind=False):
    """Chân ngựa: khối cơ đùi, khớp gối, cẳng thon, khớp cổ chân và móng.
    Pha nhấc chân (cos > 0): cẳng gập, móng nhấc khỏi đất; pha chống (cos < 0): duỗi thẳng."""
    th = TAU * (ph + off)
    s, c = math.sin(th), math.cos(th)
    if gait == "stand":
        a, flex = 0.0, 0.0
    elif gait == "kick":
        a, flex = amp * s, 0.0
    else:
        a = amp * s
        lift = max(0.0, c)
        flex = (-24.0 if gait == "run" else -14.0) * lift   # gập cẳng khi nhấc
    knee = _pt(top, a, LEG_UP)
    hock_a = a * 0.35 + flex
    foot = _pt(knee, hock_a, LEG_LO + bob)
    low = shade(col, 0.9)
    # khối cơ đùi (mông/vai) để chân không như ống
    cx, cy = top
    _circle(ctx, cx + (6 if hind else -2), cy + 2, 13 if hind else 10, shade(col, 0.95), lw=1.4)
    _taper(ctx, top, knee, 18, 12, col)
    _taper(ctx, knee, foot, 12, 7.5, low)
    _circle(ctx, knee[0], knee[1], 5.5, col, lw=1.6)
    if hind:  # khớp hock ở đoạn sau
        hk = _pt(knee, a - 14, 10)
        _circle(ctx, hk[0], hk[1], 3.2, col, lw=1.2)
    fx, fy = foot
    _poly(ctx, [(fx - 7, fy - 5), (fx + 7, fy - 5), (fx + 9, fy + 1), (fx + 8, fy + 2),
                (fx - 8, fy + 2)], HOOF, lw=1.2)
    return foot


def _leg_offsets(gait):
    if gait == "walk":
        return dict(hn=0.0, fn=0.25, hf=0.5, ff=0.75)
    if gait == "run":
        return dict(hn=0.42, fn=0.0, hf=0.48, ff=0.06)
    return dict(hn=0.0, fn=0.0, hf=0.0, ff=0.0)


def draw(ctx, kit, anim="walk", ph=0.0, rider=None):
    """Gốc ở điểm chạm đất, quay mặt sang phải.
    anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
    rider: hàm vẽ người cưỡi (gọi sau khi translate tới chỗ ngồi) hoặc None."""
    ph = ph % 1.0
    P = _params(anim, ph)
    b = -P["bob"]
    bob = P["bob"]
    amp = P["amp"]
    off = _leg_offsets(P["gait"])
    e_die = 1.0 - P["sy"] if P["sy"] < 1.0 else 0.0
    ctx.save()
    ctx.scale(1.0, P["sy"])

    # bóng: tiếp xúc đậm dưới chân + bóng đổ kéo dài sang phải (nguồn trên-trái)
    _ell_path(ctx, 0, 0, 70, 5)
    _set(ctx, (0, 0, 0), 0.30)
    ctx.fill()
    _ell_path(ctx, 40 + 8 * e_die, 1, 104 + 8 * e_die, 8)
    _set(ctx, (0, 0, 0), 0.16)
    ctx.fill()

    # chân xa (khuất ánh sáng, tối hơn)
    _leg(ctx, (-54, -92 + b), amp, off["hf"], ph, COAT_FAR, P["gait"], bob, hind=True)
    _leg(ctx, (42, -92 + b), amp, off["ff"], ph, COAT_FAR, P["gait"], bob)

    # đuôi: dày ở gốc, xòa xuống
    tx = 6 * P["tail"] / 10
    _curve_seg(ctx, [(-70, -108 + b), (-104 + tx, -102 + b), (-112 + tx, -60 + b), (-100 + tx, -26 + b)],
               9, MANE)
    _curve_seg(ctx, [(-72, -106 + b), (-100 + tx, -100 + b), (-106 + tx, -66 + b), (-96 + tx, -40 + b)],
               3, MANE_LIT, outline=False)

    # thân: nền tối, khối sáng nhiều lớp trên-trái, bụng và mông tối
    cx, cy = -4, -104 + b
    _ell_path(ctx, cx, cy, 78, 36)
    _set(ctx, COAT_DK)
    ctx.fill_preserve()
    ctx.set_line_width(2.2); _set(ctx, OUTLINE); ctx.stroke()
    ctx.save()
    _ell_path(ctx, cx, cy, 78, 36)
    ctx.clip()
    _ell(ctx, cx - 6, cy - 8, 70, 27, COAT)
    _ell(ctx, cx - 12, cy - 13, 58, 19, COAT_LIT)              # khối sáng
    _ell(ctx, cx - 22, cy - 19, 34, 8, (1, 1, 1), 0.35)        # vệt sáng lưng
    _ell(ctx, cx + 6, cy + 24, 76, 16, COAT_DK, 0.80)          # bụng tối
    _ell(ctx, cx + 56, cy + 8, 22, 34, COAT_DK, 0.60)          # mông tối
    _ell(ctx, cx + 70, cy - 2, 6, 30, OUTLINE, 0.25)           # viền tối mép phải
    for r in range(3):
        y0 = cy - 12 + r * 12
        for i in range(6):
            x = -40 + i * 15 + (r % 2) * 7
            ctx.move_to(x - 2, y0)
            ctx.arc(x + 6, y0, 7, math.pi, TAU)
            ctx.line_to(x + 13, y0 + 7)
            ctx.arc_negative(x + 6, y0 + 4, 7, 0.0, math.pi)
            ctx.close_path()
            _set(ctx, IRON)
            ctx.fill_preserve()
            ctx.set_line_width(1.2); _set(ctx, IRON_DARK); ctx.stroke()
            ctx.arc(x + 6, y0, 4.5, math.pi * 1.15, math.pi * 1.55)
            ctx.set_line_width(1.2); _set(ctx, IRON_HI, 0.9); ctx.stroke()
    ctx.restore()
    _ell_path(ctx, cx, cy, 78, 36)
    ctx.set_line_width(2.2); _set(ctx, OUTLINE); ctx.stroke()

    # cổ: cong lên, dày; bờm đậm dọc đỉnh cổ
    nf = P["neck_fwd"]
    hdx, hdy = P["head"]
    top_ = (92 + nf, -186 + b + hdy * 0.5)
    _curve_seg(ctx, [(26, -118 + b), (48 + nf * 0.3, -150 + b), (70 + nf, -168 + b), top_], 30, COAT)
    _curve_seg(ctx, [(36, -132 + b), (56 + nf * 0.3, -160 + b), (76 + nf, -178 + b), (top_[0] - 6, top_[1] - 10)],
               7, COAT_LIT, outline=False)
    _curve_seg(ctx, [(30, -124 + b), (50 + nf * 0.3, -158 + b), (72 + nf, -176 + b), (top_[0] - 2, top_[1] - 16)],
               9, MANE)
    for i in range(5):
        t = 0.2 + i * 0.16
        x = 30 + (top_[0] - 2 - 30) * t + nf * t * 0.3
        y = -124 + b + (top_[1] - 16 - (-124 + b)) * t
        _seg(ctx, (x, y), (x - 6, y + 8), 3, MANE_LIT, outline=False)

    # đầu: mõm dài, tai, trán, hàm
    hx, hy = top_[0] + 2 + hdx, top_[1] + 6 + hdy * 0.3
    head = [(hx - 16, hy - 10), (hx + 2, hy - 18), (hx + 20, hy - 8), (hx + 34, hy + 4),
            (hx + 36, hy + 12), (hx + 22, hy + 14), (hx + 4, hy + 12), (hx - 12, hy + 8)]
    _poly(ctx, [(hx - 10, hy - 14), (hx - 4, hy - 30), (hx + 4, hy - 16)], COAT, lw=1.6)
    _poly(ctx, [(hx - 2, hy - 14), (hx + 2, hy - 26), (hx + 8, hy - 14)], COAT_DK, lw=1.2)
    _poly(ctx, head, COAT, lw=2.0)
    _seg(ctx, (hx + 4, hy + 12), (hx + 22, hy + 14), 1.4, COAT_DK, outline=False)  # đường hàm
    _circle(ctx, hx + 6, hy - 1, 3.0, (0.07, 0.05, 0.04), outline=False)
    _circle(ctx, hx + 5, hy - 2, 1.0, (1, 1, 1), outline=False)
    _seg(ctx, (hx + 8, hy - 9), (hx + 14, hy - 7), 1.4, (0.20, 0.12, 0.10), outline=False)  # lông mày
    _circle(ctx, hx + 30, hy + 8, 1.6, (0.25, 0.14, 0.12), outline=False)

    # giáp đầu (chanfron) + tua đỏ + dây cương
    _poly(ctx, [(hx - 12, hy - 12), (hx + 6, hy - 16), (hx + 24, hy - 6), (hx + 38, hy + 6),
                (hx + 34, hy + 13), (hx + 10, hy + 11), (hx - 8, hy + 6)], IRON, lw=1.8)
    _seg(ctx, (hx - 8, hy - 10), (hx + 6, hy - 13), 1.4, IRON_HI, outline=False)
    _seg(ctx, (hx - 6, hy - 2), (hx + 30, hy + 9), 1.6, GOLD, outline=False)
    for i in range(3):
        _circle(ctx, hx + i * 9 - 2, hy - 1 + i * 3, 1.6, GOLD, outline=False)
    _seg(ctx, (hx - 6, hy - 16), (hx - 8, hy - 32), 3, TASSEL)
    _circle(ctx, hx - 8, hy - 33, 3.4, TASSEL)
    _seg(ctx, (hx + 22, hy + 10), (-4, -150 + b), 1.2, LEATHER, outline=False)  # dây cương

    # giáp cổ (crinet): các dải sắt có viền vàng trên
    up0, up1 = (28, -124 + b), (76 + nf, -170 + b)
    lo0, lo1 = (34, -96 + b), (66 + nf, -140 + b)
    _poly(ctx, [up0, up1, lo1, lo0], IRON, lw=1.8)
    for i in range(1, 6):
        t = i / 6
        _seg(ctx, mix(up0, up1, t), mix(lo0, lo1, t), 1.3, IRON_DARK, outline=False)
    _seg(ctx, up0, up1, 1.8, GOLD, outline=False)
    _seg(ctx, mix(up0, up1, 0.1), mix(up0, up1, 0.9), 1.1, IRON_HI, outline=False)

    # giáp ngực (peytral)
    _poly(ctx, [(44, -106 + b), (72, -114 + b), (80, -84 + b), (64, -64 + b), (42, -72 + b)], IRON, lw=1.8)
    _seg(ctx, (50, -96 + b), (74, -100 + b), 1.4, IRON_DARK, outline=False)
    _seg(ctx, (48, -84 + b), (70, -86 + b), 1.4, IRON_DARK, outline=False)
    _seg(ctx, (44, -72 + b), (64, -64 + b), 2, GOLD, outline=False)
    _seg(ctx, (60, -64 + b), (62, -54 + b), 3, TASSEL)

    # vải phủ lưng xanh chàm, mép vàng, mép đuôi lượn sóng
    top = [(34, -132 + b), (10, -138 + b), (-20, -136 + b), (-50, -130 + b), (-66, -122 + b)]
    hem = [(-70, -102 + b), (-50, -95 + b), (-30, -103 + b), (-10, -96 + b), (10, -103 + b),
           (30, -98 + b), (40, -106 + b)]
    _poly(ctx, top + hem, CAPARISON, lw=2.0)
    _ell(ctx, -12, -116 + b, 70, 5, CAPARISON_DK, 0.55)
    _seg(ctx, (-70, -102 + b), (40, -106 + b), 3.5, GOLD, outline=False)
    for i in range(6):
        _circle(ctx, -58 + i * 16, -118 + b, 1.6, GOLD, outline=False)

    # yên, bàn đạp và chỗ ngồi
    _poly(ctx, [(-18, -140 + b), (22, -144 + b), (25, -133 + b), (-16, -129 + b)], LEATHER, lw=1.5)
    _seg(ctx, (-14, -135 + b), (20, -137 + b), 1.5, GOLD, outline=False)
    if rider is not None:
        ctx.save()
        ctx.translate(-6, -146 + b)
        rider(ctx)
        ctx.restore()
    else:  # bàn đạp treo khi không có người cưỡi
        _seg(ctx, (6, -128 + b), (8, -102 + b), 1.6, LEATHER)
        _poly(ctx, [(4, -100 + b), (12, -100 + b), (12, -96 + b), (4, -96 + b)], IRON, lw=1.2)

    # chân gần (trước thân)
    _leg(ctx, (-48, -92 + b), amp, off["hn"], ph, COAT, P["gait"], bob, hind=True)
    _leg(ctx, (48, -90 + b), amp, off["fn"], ph, COAT, P["gait"], bob)

    ctx.restore()
