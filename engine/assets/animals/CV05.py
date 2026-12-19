# -*- coding: utf-8 -*-
"""CV05 - Ngựa Việt (horse_small): ngựa nhỏ con, vẽ kiểu cắt giấy 2D bằng cairo.

Gốc tọa độ = điểm chạm đất, quay mặt sang phải. 100 đơn vị = 1,8 m.
Ánh sáng: một nguồn sáng chính từ phía trên-bên trái (mặt sáng ở trên-trái, mặt tối ở dưới-phải).
"""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "CV05", "ten": "Ngựa Việt", "height_m": 1.35, "engine_type": "horse_small"}

TAU = math.tau
COAT = (0.47, 0.31, 0.18)          # lông hạt dẻ (bay) đặc trưng ngựa ta
COAT_LIGHT = mix(COAT, (1.0, 0.95, 0.85), 0.28)
COAT_SHADOW = shade(COAT, 0.62)
DARK = (0.13, 0.09, 0.06)          # bờm, đuôi, chân đen
HOOF = (0.10, 0.07, 0.05)
EYE = (0.05, 0.03, 0.02)
LEATHER = (0.25, 0.15, 0.08)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, cx, cy, rx, ry, rgb, lw=2.0, outline=True):
    """Ellipse đổ màu phẳng; path dựng trong không gian scale rồi khôi phục transform."""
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


def _pose(anim, ph):
    """Tham số chuyển động. offs theo thứ tự: (trước gần, trước xa, sau gần, sau xa)."""
    s = math.sin(TAU * ph)
    P = dict(bob=0.0, nod=0.0, tail=0.0, rot=0.0, offs=(0.0, 0.0, 0.0, 0.0), amp=0.0, bend=0.0)
    if anim == "walk":
        # bốn nhịp: sau gần -> trước gần -> sau xa -> trước xa (lệch 0.25 mỗi chân)
        P.update(offs=(0.25, 0.75, 0.0, 0.5), amp=20, bend=14,
                 bob=1.6 * abs(s), nod=2.0 * s, tail=4.0 * s)
    elif anim == "run":
        # phi: cặp trước gần nhau, cặp sau lệch pha
        P.update(offs=(0.0, 0.06, 0.42, 0.50), amp=34, bend=26,
                 bob=5.0 * abs(s), nod=3.0 * s, tail=9.0 * s)
    elif anim == "attack":
        P.update(offs=(0.0, 0.06, 0.42, 0.50), amp=38, bend=28,
                 bob=4.0 * abs(s), nod=6.0 + 2.0 * s, tail=8.0 * s)
    elif anim == "die":
        # ngã dần về phía trước; chân quờ quạng, đầu rũ
        k = min(1.0, ph * 1.2)
        P.update(offs=(0.0, 0.06, 0.42, 0.50), amp=26 * (1 - 0.5 * ph), bend=20,
                 rot=88 * k, nod=10 * ph, tail=3.0 * s * (1 - ph))
    elif anim == "dead":
        P.update(rot=88, nod=8, amp=0)
    else:  # idle
        P.update(bob=0.8 * s, nod=1.5 * s, tail=5.0 * s)
    return P


def _hoof(ctx, foot, ang):
    """Móng xoay theo hướng cẳng chân (ang đo từ phương thẳng đứng xuống)."""
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (math.cos(a), -math.sin(a))
    p1 = (foot[0] - n[0] * 4.5, foot[1] - n[1] * 4.5)
    p2 = (foot[0] + n[0] * 4.5, foot[1] + n[1] * 4.5)
    p3 = (p2[0] + d[0] * 5, p2[1] + d[1] * 5)
    p4 = (p1[0] + d[0] * 5, p1[1] + d[1] * 5)
    _poly(ctx, [p1, p2, p3, p4], HOOF, lw=1.0)


def _leg(ctx, top, a, k, col, L):
    """Chân: đùi (a) và cẳng (a - k); k là độ gập khớp khi chân đưa lên."""
    knee = _pt(top, a, L)
    foot_ang = a - k
    foot = _pt(knee, foot_ang, L)
    _seg(ctx, top, knee, 10, col)
    _seg(ctx, knee, foot, 8, shade(col, 0.72))
    _hoof(ctx, foot, foot_ang)


def _tail_path(ctx, t, b):
    ctx.move_to(-46, -66 - b)
    ctx.curve_to(-66 + t * 0.2, -64 - b, -78 + t * 0.5, -46 - b, -70 + t, -24 - b + abs(t) * 0.3)


def _fall_shift(rot_deg):
    """Độ nâng để phần thân/đầu sau khi xoay không chìm dưới mặt đất."""
    r = math.radians(rot_deg)
    c, s = math.cos(r), math.sin(r)
    pts = [(100, -110), (92, -84), (-46, -70), (-40, -40), (40, -40), (0, 0), (40, 0), (-30, 0)]
    ymax = max(x * s + y * c for x, y in pts)
    return max(0.0, ymax)


def draw(ctx, kit, anim="walk", ph=0.0, rider=None):
    ph = ph % 1.0
    P = _pose(anim, ph)
    b = P["bob"]
    nod = P["nod"]
    saddle = hex2rgb(kit.get("mau_co", "#B71C1C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))

    # --- bóng đổ: bóng chính + bóng thân đổ về phải (nguồn sáng trên-trái)
    ctx.save()
    ctx.translate(0, 0)
    ctx.scale(70 if anim != "dead" else 84, 7)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.26)
    ctx.fill()
    ctx.save()
    ctx.translate(18, 0)
    ctx.scale(56, 5)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.16)
    ctx.fill()

    ctx.save()
    if P["rot"]:
        ctx.rotate(math.radians(P["rot"]))
        ctx.translate(0, -_fall_shift(P["rot"]))

    # --- chân (vẽ trước thân để thân che gốc chân)
    L = 28.0 + 0.5 * b
    hips = [  # (x, chỉ số pha, màu)
        (-26, 3, shade(COAT, 0.5)),   # sau xa
        (34, 1, shade(COAT, 0.5)),    # trước xa
        (-30, 2, shade(COAT, 0.85)),  # sau gần
        (28, 0, shade(COAT, 0.85)),   # trước gần
    ]
    for x, idx, col in hips:
        off = P["offs"][idx]
        x_ph = TAU * (ph + off)
        a = P["amp"] * math.sin(x_ph)
        k = P["bend"] * max(0.0, math.cos(x_ph))
        _leg(ctx, (x, -50 - b), a, k, col, L)

    # --- đuôi
    t = P["tail"]
    _tail_path(ctx, t, b)
    ctx.set_line_cap(1)
    ctx.set_line_width(12)
    _c(ctx, OUTLINE)
    ctx.stroke()
    _tail_path(ctx, t, b)
    ctx.set_line_width(8)
    _c(ctx, DARK)
    ctx.stroke()

    # --- thân: mặt tối phía dưới-phải, sáng phía trên-trái
    _ell(ctx, 0, -64 - b, 46, 20, COAT_SHADOW)
    _ell(ctx, -3, -68 - b, 39, 14, COAT, outline=False)
    _ell(ctx, -14, -76 - b, 20, 5, COAT_LIGHT, outline=False)

    # --- cổ (liền mạch với thân, đáy cổ tối)
    neck = [(-14, -78 - b), (14, -90 - b), (48, -102 - b + nod),
            (58, -94 - b + nod), (46, -72 - b), (18, -54 - b)]
    _poly(ctx, neck, COAT)
    _poly(ctx, [(14, -90 - b), (48, -102 - b + nod), (44, -98 - b + nod), (12, -84 - b)],
          COAT_LIGHT, outline=False)
    _poly(ctx, [(18, -56 - b), (46, -74 - b), (40, -74 - b), (18, -62 - b)],
          COAT_SHADOW, outline=False)

    # --- bờm: các nét bắt đầu nằm trong cổ và nhô nhẹ lên đường viền
    for i in range(7):
        tt = i / 6.0
        x0 = 8 + 36 * tt
        y0 = -84 - b + (-14 + nod) * tt
        _seg(ctx, (x0, y0 + 2), (x0 + 3, y0 - 5), 3.6, DARK, outline=False)

    # --- yên, thảm (mau_co) và đai bụng
    _seg(ctx, (-18, -48 - b), (16, -48 - b), 2.5, LEATHER, outline=False)
    _poly(ctx, [(-22, -90 - b), (24, -90 - b), (26, -70 - b), (-24, -70 - b)], saddle, lw=1.5)
    _seg(ctx, (-24, -72 - b), (26, -72 - b), 3, trim, outline=False)
    for i in range(4):
        _circle(ctx, -14 + i * 12, -80 - b, 2, trim, outline=False)

    # --- người cưỡi
    if rider is not None:
        ctx.save()
        ctx.translate(2, -94 - b)
        rider(ctx)
        ctx.restore()

    # --- đầu
    ctx.save()
    ctx.translate(0, -b + nod)
    head = [(54, -104), (66, -120), (78, -121), (91, -104), (99, -93),
            (97, -84), (88, -81), (78, -85), (66, -86), (56, -90)]
    _poly(ctx, head, COAT)
    _poly(ctx, [(70, -86), (88, -81), (97, -84), (86, -80)], COAT_SHADOW, outline=False)
    _poly(ctx, [(63, -116), (65, -133), (72, -119)], shade(COAT, 0.8))
    _poly(ctx, [(56, -106), (64, -120), (60, -118)], DARK, outline=False)  # tóc trán
    _seg(ctx, (60, -114), (70, -117), 2.0, COAT_LIGHT, outline=False)      # ánh sáng trên trán
    _circle(ctx, 72, -107, 2.4, EYE, outline=False)
    _circle(ctx, 72.8, -107.8, 0.8, (1, 1, 1), outline=False)
    _seg(ctx, (66, -111), (77, -112), 1.6, DARK, outline=False)
    _circle(ctx, 95, -92, 1.3, DARK, outline=False)
    _seg(ctx, (68, -110), (94, -94), 1.6, LEATHER, outline=False)   # dây hàm
    _seg(ctx, (72, -108), (74, -98), 1.4, LEATHER, outline=False)   # dây má
    _circle(ctx, 74, -99, 1.8, trim, outline=False)                 # khóa đồng
    ctx.restore()

    ctx.restore()
