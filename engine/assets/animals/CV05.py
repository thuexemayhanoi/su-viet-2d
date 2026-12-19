# -*- coding: utf-8 -*-
"""CV05 - Ngựa Việt (horse_small): ngựa nhỏ con, vẽ kiểu cắt giấy 2D bằng cairo.

Gốc tọa độ = điểm chạm đất, quay mặt sang phải. 100 đơn vị = 1,8 m.
Ánh sáng: một nguồn sáng chính từ phía trên-bên trái (mặt sáng ở trên-trái, mặt tối ở dưới-phải).
"""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "CV05", "ten": "Ngựa Việt", "height_m": 1.35, "engine_type": "horse_small"}

TAU = math.tau
COAT = (0.47, 0.31, 0.18)          # lông hạt dẻ đặc trưng ngựa ta
COAT_LIGHT = mix(COAT, (1.0, 0.95, 0.85), 0.30)
COAT_SHADOW = shade(COAT, 0.62)
COAT_DEEP = shade(COAT, 0.45)
DARK = (0.13, 0.09, 0.06)          # bờm, đuôi, chân đen
HOOF = (0.10, 0.07, 0.05)
EYE = (0.05, 0.03, 0.02)
LEATHER = (0.25, 0.15, 0.08)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, cx, cy, rx, ry, rgb, lw=2.0, outline=True):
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


def _taper(ctx, p, q, w1, w2, rgb, outline=True):
    """Đoạn côn: rộng w1 ở p, w2 ở q (dùng cho đùi, cẳng, bờm)."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    pts = [(p[0] + nx * w1 / 2, p[1] + ny * w1 / 2), (q[0] + nx * w2 / 2, q[1] + ny * w2 / 2),
           (q[0] - nx * w2 / 2, q[1] - ny * w2 / 2), (p[0] - nx * w1 / 2, p[1] - ny * w1 / 2)]
    _poly(ctx, pts, rgb, outline=outline, lw=1.6)


def _pose(anim, ph):
    """Tham số chuyển động. offs theo thứ tự: (trước gần, trước xa, sau gần, sau xa)."""
    s = math.sin(TAU * ph)
    P = dict(bob=0.0, nod=0.0, tail=0.0, rot=0.0, offs=(0.0, 0.0, 0.0, 0.0), amp=0.0, bend=0.0, lift=0.0)
    if anim == "walk":
        P.update(offs=(0.25, 0.75, 0.0, 0.5), amp=20, bend=16,
                 bob=1.6 * abs(s), nod=2.0 * s, tail=4.0 * s)
    elif anim == "run":
        P.update(offs=(0.0, 0.5, 0.25, 0.75), amp=34, bend=30,
                 bob=5.0 * abs(s), nod=3.0 * s, tail=9.0 * s)
    elif anim == "attack":
        P.update(offs=(0.0, 0.5, 0.25, 0.75), amp=38, bend=32,
                 bob=4.0 * abs(s), nod=6.0 + 2.0 * s, tail=8.0 * s)
    elif anim == "die":
        k = min(1.0, ph * 1.2)
        P.update(offs=(0.0, 0.5, 0.25, 0.75), amp=26 * (1 - 0.5 * ph), bend=20,
                 rot=88 * k, nod=10 * ph, tail=3.0 * s * (1 - ph))
    elif anim == "dead":
        P.update(rot=88, nod=8, amp=0)
    else:  # idle
        P.update(bob=0.8 * s, nod=1.5 * s, tail=5.0 * s)
    return P


def _hoof(ctx, foot, ang):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (math.cos(a), -math.sin(a))
    p1 = (foot[0] - n[0] * 4.5, foot[1] - n[1] * 4.5)
    p2 = (foot[0] + n[0] * 4.5, foot[1] + n[1] * 4.5)
    p3 = (p2[0] + d[0] * 5, p2[1] + d[1] * 5)
    p4 = (p1[0] + d[0] * 5, p1[1] + d[1] * 5)
    _poly(ctx, [p1, p2, p3, p4], HOOF, lw=1.0)


def _leg(ctx, top, a, k, col, L):
    """Chân: đùi (a), khớp gối, cẳng (a - k). k là độ gập khi chân đưa lên."""
    knee = _pt(top, a, L)
    foot_ang = a - k
    foot = _pt(knee, foot_ang, L)
    _taper(ctx, top, knee, 15, 11, col)
    _circle(ctx, knee[0], knee[1], 5.5, col, lw=1.4)          # khớp gối tròn
    _taper(ctx, knee, foot, 10, 7, shade(col, 0.82))
    _hoof(ctx, foot, foot_ang)


def _tail_path(ctx, t, b):
    ctx.move_to(-46, -66 - b)
    ctx.curve_to(-66 + t * 0.2, -64 - b, -78 + t * 0.5, -46 - b, -70 + t, -24 - b + abs(t) * 0.3)


def _fall_shift(rot_deg):
    r = math.radians(rot_deg)
    c, s = math.cos(r), math.sin(r)
    pts = [(100, -110), (92, -84), (-46, -70), (-40, -40), (40, -40), (0, 0), (40, 0), (-30, 0)]
    return max(0.0, max(x * s + y * c for x, y in pts))


def _torso(ctx, b):
    """Thân có ngực, lưng, mông và bụng; viền ngoài, mặt tối dưới, vệt sáng trên lưng."""
    pts = [(-48, -62 - b), (-44, -80 - b), (-22, -88 - b), (14, -90 - b), (34, -84 - b),
           (46, -70 - b), (46, -54 - b), (24, -42 - b), (-20, -41 - b), (-40, -47 - b), (-50, -54 - b)]
    _poly(ctx, pts, COAT, lw=2.2)
    # mặt tối: bụng và phía dưới-phải
    _poly(ctx, [(-44, -56 - b), (44, -58 - b), (40, -46 - b), (20, -40 - b), (-20, -39 - b), (-40, -47 - b)],
          COAT_SHADOW, outline=False)
    # vệt sáng trên lưng (nguồn sáng trên-trái)
    _poly(ctx, [(-36, -80 - b), (-10, -86 - b), (18, -86 - b), (-6, -80 - b), (-30, -74 - b)],
          COAT_LIGHT, outline=False)


def _saddle(ctx, b, kit):
    saddle = hex2rgb(kit.get("mau_co", "#B71C1C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    # thảm ôm theo lưng, mép dưới cong xuống bụng
    _poly(ctx, [(-26, -88 - b), (24, -92 - b), (28, -76 - b), (22, -70 - b), (-24, -68 - b), (-28, -78 - b)],
          saddle, lw=1.6)
    _seg(ctx, (-24, -69 - b), (22, -71 - b), 2.5, trim, outline=False)
    for i in range(4):
        _circle(ctx, -16 + i * 11, -80 - b, 1.8, trim, outline=False)
    _seg(ctx, (-18, -46 - b), (16, -46 - b), 2.5, LEATHER, outline=False)   # đai bụng


def _mane(ctx, b, nod):
    """Bờm là dải lông liền theo sống cổ, các chùm đen rủ xuống."""
    top = [(16, -90 - b), (30, -104 - b + nod), (46, -114 - b + nod)]
    for i in range(6):
        t = i / 5.0
        x = 16 + 30 * t
        y = -90 - b + (-24 + nod) * t
        _taper(ctx, (x - 2, y + 3), (x + 3 + 2 * t, y - 6 - 2 * t), 6 - 2 * t, 2, DARK, outline=False)
    _poly(ctx, [top[0], top[1], top[2], (44, -110 - b + nod), (28, -98 - b + nod), (14, -84 - b)],
          DARK, outline=False)


def draw(ctx, kit, anim="walk", ph=0.0, rider=None):
    ph = ph % 1.0
    P = _pose(anim, ph)
    b = P["bob"]
    nod = P["nod"]

    # --- bóng đổ: bóng chính + bóng thân lệch về phải (nguồn sáng trên-trái)
    ctx.save()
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

    L = 28.0 + 0.5 * b
    # (x hông/vai, chỉ số pha, màu, gần hay xa)
    legs = [
        (-26, 3, shade(COAT, 0.5), False),   # sau xa
        (34, 1, shade(COAT, 0.5), False),    # trước xa
        (-30, 2, shade(COAT, 0.85), True),   # sau gần
        (28, 0, shade(COAT, 0.85), True),    # trước gần
    ]

    def draw_leg(x, idx, col):
        x_ph = TAU * (ph + P["offs"][idx])
        a = P["amp"] * math.sin(x_ph)
        k = P["bend"] * max(0.0, math.cos(x_ph))
        _leg(ctx, (x, -56 - b), a, k, col, L)

    # chân xa nằm sau thân
    for x, idx, col, near in legs:
        if not near:
            draw_leg(x, idx, col)

    # đuôi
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

    # thân, cổ, bờm, yên
    _torso(ctx, b)
    neck = [(-10, -80 - b), (14, -92 - b), (40, -108 - b + nod), (54, -114 - b + nod),
            (54, -94 - b + nod), (44, -76 - b), (20, -60 - b)]
    _poly(ctx, neck, COAT, lw=2.2)
    _poly(ctx, [(20, -62 - b), (44, -78 - b), (40, -78 - b), (20, -68 - b)], COAT_DEEP, outline=False)
    _mane(ctx, b, nod)
    _saddle(ctx, b, kit)

    # chân gần vẽ sau thân để thấy khớp và tách lớp
    for x, idx, col, near in legs:
        if near:
            draw_leg(x, idx, col)

    # người cưỡi
    if rider is not None:
        ctx.save()
        ctx.translate(2, -94 - b)
        rider(ctx)
        ctx.restore()

    # --- đầu: mõm, hàm, tai, mắt, dây cương
    ctx.save()
    ctx.translate(0, -b + nod)
    head = [(50, -110), (56, -130), (66, -116), (80, -110), (100, -98),
            (100, -88), (92, -83), (78, -85), (66, -86), (54, -94)]
    _poly(ctx, head, COAT, lw=2.2)
    _poly(ctx, [(66, -86), (92, -83), (100, -88), (92, -84), (78, -84)], COAT_DEEP, outline=False)  # hàm tối
    _poly(ctx, [(60, -112), (74, -112), (86, -104), (70, -104)], COAT_LIGHT, outline=False)        # sáng trán
    _poly(ctx, [(56, -120), (60, -130), (64, -118)], DARK, outline=False)                          # tai đen
    _circle(ctx, 98, -92, 1.5, DARK, outline=False)                                                # lỗ mũi
    _circle(ctx, 73, -105, 2.6, EYE, outline=False)
    _circle(ctx, 73.9, -106, 0.9, (1, 1, 1), outline=False)
    _seg(ctx, (67, -110), (79, -111), 1.8, DARK, outline=False)                                    # lông mày
    _seg(ctx, (62, -112), (92, -95), 1.8, LEATHER, outline=False)                                  # dây hàm
    _seg(ctx, (70, -106), (72, -96), 1.5, LEATHER, outline=False)                                  # dây má
    _circle(ctx, 73, -98, 1.9, hex2rgb(kit.get("mau_vien", "#FFC107")), outline=False)             # khóa đồng
    ctx.restore()

    ctx.restore()
