# -*- coding: utf-8 -*-
"""CV07 - Ngựa Mông Cổ (horse_mongol), kiểu cắt giấy 2D bằng cairo.

Gốc tọa độ = điểm chạm đất, ngựa quay mặt sang phải.
Đơn vị: 100 = 1,8 m. Ngựa thấp, thân chắc, bờm và đuôi rậm.
Ánh sáng: một nguồn từ phía trên-trái (ánh ban ngày), bóng đổ về phía phải.
"""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "CV07", "ten": "Ngựa Mông Cổ", "height_m": 1.5}

TAU = math.tau
COAT = (0.46, 0.30, 0.18)        # lông hồng sẫm (bay)
MANE = (0.14, 0.10, 0.07)        # bờm, đuôi, chân đen
LEATHER = (0.30, 0.20, 0.12)     # yên gỗ, da
SEAT = (-4.0, -60.0)             # chỗ ngồi của người cưỡi (so với gốc, trước khi nhún)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, cx, cy, rx, ry, rgb, outline=True, lw=2.0):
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


def _leg(ctx, top, ang, lift, col):
    """Một chân: đùi (24) + cẳng (22). ang > 0 là chân đưa về phía trước. lift > 0 gập cẳng khi nhấc chân."""
    k = _pt(top, ang, 24)
    f = _pt(k, ang * 0.5 - lift, 22)
    _seg(ctx, top, k, 10, col)
    _seg(ctx, k, f, 7.5, shade(col, 0.88))
    _poly(ctx, [(f[0] - 4, f[1] - 1), (f[0] + 6, f[1] - 1), (f[0] + 6, f[1] + 5), (f[0] - 4, f[1] + 5)],
          MANE, lw=1.0)


def _mane(ctx, c0, c1, n=8):
    """Bờm rậm dọc theo sống cổ: các chùm nhọn nhô lên, rủ về phía sau."""
    pts = []
    for i in range(n):
        t = i / (n - 1)
        bx = c0[0] + (c1[0] - c0[0]) * t + 3
        by = c0[1] + (c1[1] - c0[1]) * t + 6
        pts.append((bx, by))
    poly = [pts[0]]
    for i, (bx, by) in enumerate(pts):
        tip_h = 9 + 3 * (i % 2)
        poly.append((bx - 4 - (i % 3), by - tip_h))
        poly.append((bx - 1, by - 2))
    poly.append(pts[-1])
    _poly(ctx, poly, MANE, lw=1.5)


def _tail(ctx, ph_sway, anim):
    """Đuôi rậm: nét dày có viền, đầu đuôi là chùm lông tối."""
    x0, y0 = -60, -70
    ctx.move_to(x0, y0)
    ctx.curve_to(-86, -72 + ph_sway * 0.3, -96 + ph_sway, -52, -88 + ph_sway, -26)
    ctx.set_line_cap(1)
    ctx.set_line_width(17)
    _c(ctx, OUTLINE)
    ctx.stroke_preserve()  # giữ đường để tô nét trong
    ctx.set_line_width(13)
    _c(ctx, MANE)
    ctx.stroke()
    _ell(ctx, -88 + ph_sway, -22, 9, 13, MANE, lw=1.5)


def _body(ctx, coat, dark, trim, cloth):
    # thân (hình elip), nửa dưới tối (ánh sáng từ trên-trái)
    _ell(ctx, -4, -52, 62, 22, coat)
    _ell(ctx, -4, -44, 58, 12, shade(coat, 0.72), outline=False)      # bụng tối
    _ell(ctx, -10, -64, 40, 5, mix(coat, (1, 1, 0.9), 0.28), outline=False)  # vệt sáng lưng
    # chi tiết lông ở sườn
    for x in (-30, -12, 8):
        _seg(ctx, (x, -48), (x + 6, -38), 1.2, dark, outline=False)


def _neck_head(ctx, coat, dark, anim, s, ph, trim):
    # cổ
    _poly(ctx, [(12, -58), (22, -74), (56, -100), (66, -88), (50, -56), (24, -44)], coat, lw=2)
    _mane(ctx, (22, -74), (56, -100), n=8)
    # đầu hướng xuống-phải
    _poly(ctx, [(56, -100), (68, -104), (84, -96), (94, -86), (92, -78), (78, -74), (64, -76), (54, -88)],
          coat, lw=2)
    _poly(ctx, [(82, -92), (94, -86), (92, -78), (80, -78)], shade(coat, 0.85), outline=False)  # mõm sáng/tối
    # tai
    _poly(ctx, [(60, -102), (63, -117), (70, -104)], coat, lw=1.5)
    _poly(ctx, [(63, -104), (64.5, -112), (68, -105)], shade(coat, 0.6), outline=False)
    # trán bờm
    _poly(ctx, [(66, -104), (74, -101), (69, -95)], MANE, lw=1)
    # mắt, mũi, miệng
    _circle(ctx, 72, -92, 2.6, (0.05, 0.03, 0.02), outline=False)
    _circle(ctx, 72.8, -92.9, 0.7, (1, 1, 1), outline=False)
    _circle(ctx, 92, -84, 1.3, (0.08, 0.05, 0.03), outline=False)
    _seg(ctx, (80, -79), (90, -80), 1.2, dark, outline=False)
    # dây cương (viền vàng của kit)
    _seg(ctx, (58, -95), (88, -88), 1.3, trim, outline=False)


def _saddle(ctx, cloth, trim):
    # tấm lót màu cờ (kit mau_co)
    _poly(ctx, [(-26, -76), (18, -78), (24, -62), (-22, -56)], cloth, lw=1.5)
    _seg(ctx, (-24, -57), (22, -63), 3, trim, outline=False)
    # yên gỗ
    _poly(ctx, [(-12, -82), (8, -82), (10, -74), (-12, -74)], LEATHER, lw=1.5)
    _seg(ctx, (-10, -80), (6, -80), 1.2, shade(LEATHER, 1.4), outline=False)


def draw(ctx, kit=None, anim="walk", ph=0.0, rider=None):
    """gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
    anim: idle | walk | run | attack | die | dead ; ph: pha 0..1. rider: hàm vẽ người cưỡi hoặc None
    (nếu có, gọi rider(ctx) sau khi translate tới chỗ ngồi)."""
    kit = kit or {}
    ph = ph % 1.0
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    cloth = hex2rgb(kit.get("mau_co", "#B71C1C"))
    coat = COAT
    dark = shade(coat, 0.7)
    s = math.sin(TAU * ph)

    # ---- tham số dáng: biên độ chân, nhún thân, gật đầu, thứ tự pha (hind_near, front_near, hind_far, front_far)
    rot = 0.0
    yo = 0.0
    dy_head = 0.0
    if anim == "idle":
        amp, offs = 3.0, (0.0, 0.0, 0.0, 0.0)
        yo = -0.8 * s
        dy_head = 1.0 * s
    elif anim == "walk":
        amp, offs = 24.0, (0.0, 0.25, 0.5, 0.75)
        yo = -2.0 * abs(s)
        dy_head = 2.0 * s
    elif anim == "run":
        amp, offs = 36.0, (0.0, 0.06, 0.42, 0.48)
        yo = -6.0 * abs(s)
        dy_head = 4.0 * s
    elif anim == "attack":
        amp, offs = 38.0, (0.0, 0.06, 0.42, 0.48)
        yo = -8.0 * abs(s)
        dy_head = -6.0                       # ngẩng đầu khi phi và bắn
    elif anim == "die":
        amp, offs = 0.0, (0.0, 0.0, 0.0, 0.0)
        rot = -90.0 * min(1.0, ph * 1.3)
        yo = 0.0
    else:  # dead
        amp, offs = 0.0, (0.0, 0.0, 0.0, 0.0)
        rot = -90.0

    ctx.save()

    # ---- bóng đổ dưới chân (vẽ trước, không xoay)
    if anim != "dead":
        ctx.save()
        ctx.translate(6, 0)
        ctx.scale(84, 6.5)
        ctx.arc(0, 0, 1, 0, TAU)
        ctx.restore()
        ctx.set_source_rgba(0, 0, 0, 0.28)
        ctx.fill()

    # ---- xoay khi ngã (quanh điểm dưới thân)
    if rot:
        ctx.translate(0, -26)
        ctx.rotate(math.radians(rot))
        ctx.translate(0, 26)

    ctx.translate(0, yo)

    # ---- chân: dáng và biên độ
    def angles(i):
        if anim == "die":
            return 28 * math.sin(TAU * (ph * 2 + i * 0.25)) * (1 - ph * 0.5), 0.0
        if anim == "dead":
            return ((14, -10, 6, -16))[i], 0.0
        a = amp * math.sin(TAU * (ph + offs[i]))
        lift = 20.0 * max(0.0, math.cos(TAU * (ph + offs[i]))) if amp > 0 else 0.0
        return a, lift

    hind_top_n = (-46, -46)
    front_top_n = (26, -46)
    hind_top_f = (-38, -46)
    front_top_f = (34, -46)

    # chân xa (sau thân), tối hơn
    a, l = angles(2); _leg(ctx, hind_top_f, a, l, dark)
    a, l = angles(3); _leg(ctx, front_top_f, a, l, dark)

    # ---- đuôi (phía sau thân)
    sway = 3.5 * math.sin(TAU * ph) if anim in ("walk", "run", "attack") else 0.0
    _tail(ctx, sway, anim)

    # ---- thân
    _body(ctx, coat, dark, trim, cloth)

    # ---- cổ, đầu (xoay nhẹ theo nhịp)
    ctx.save()
    ctx.translate(0, dy_head)
    _neck_head(ctx, coat, dark, anim, s, ph, trim)
    ctx.restore()

    # ---- yên và người cưỡi
    _saddle(ctx, cloth, trim)
    if rider is not None:
        ctx.save()
        ctx.translate(SEAT[0], SEAT[1])
        rider(ctx)
        ctx.restore()

    # ---- chân gần (trước thân)
    a, l = angles(0); _leg(ctx, hind_top_n, a, l, coat)
    a, l = angles(1); _leg(ctx, front_top_n, a, l, coat)

    ctx.restore()
