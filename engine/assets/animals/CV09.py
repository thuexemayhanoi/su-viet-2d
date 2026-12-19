# -*- coding: utf-8 -*-
"""Con trâu nước (CV09) kiểu cắt giấy 2D bằng cairo, dùng cho cảnh làng.

Gốc (0, 0) = điểm chạm đất, quay mặt sang phải. 100 đơn vị = 1,8 m.
Ánh sáng: nguồn chính ở phía trên-trái, nên mảng tối nằm ở phía dưới-phải,
bóng đổ trên đất lệch sang phải. Không dùng random toàn cục, không đọc file."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "CV09", "ten": "Trâu", "height_m": 1.6}

TAU = math.tau
SC = 0.85
COAT = (0.36, 0.32, 0.29)
HORN = (0.90, 0.87, 0.76)
PIVOT = (0.0, -35.0)
WALK = {"NF": 0.0, "FH": 0.25, "NH": 0.5, "FF": 0.75}
TROT = {"NF": 0.0, "FH": 0.0, "NH": 0.5, "FF": 0.5}
LEGS = (("NF", 34, False), ("FF", 42, True), ("NH", -50, False), ("FH", -58, True))
NECK = (40, -86)
ROPE = (0.42, 0.30, 0.16)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _paint(ctx, rgb, outline=True, lw=2.0):
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _ell(ctx, cx, cy, rx, ry, rgb, ang=0.0, outline=True, lw=2.0):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(math.radians(ang))
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _paint(ctx, rgb, outline, lw)


def _curve(ctx, pts, w, rgb):
    ctx.move_to(*pts[0])
    ctx.curve_to(pts[1][0], pts[1][1], pts[2][0], pts[2][1], pts[3][0], pts[3][1])
    ctx.set_line_cap(1)
    ctx.set_line_width(w + 3)
    _c(ctx, OUTLINE)
    ctx.stroke_preserve()
    ctx.set_line_width(w)
    _c(ctx, rgb)
    ctx.stroke()


def _ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def _pose(anim, ph):
    s = math.sin(TAU * ph)
    p = dict(bob=0.0, amp=0.0, liftk=0.0, head=2.0 * s, rot=0.0, splay=0.0,
             fall=0.0, offs=WALK, tail=5.0 * s)
    if anim == "idle":
        p.update(bob=1.0 * s, amp=3.0, head=4.0 * s, tail=8.0 * math.sin(TAU * ph * 2))
    elif anim == "walk":
        p.update(bob=3.0 * abs(s), amp=24, liftk=12, head=-3.0 + 3.0 * s, tail=7.0 * s)
    elif anim == "run":
        p.update(bob=6.0 * abs(s), amp=36, liftk=18, head=8.0 + 3.0 * s,
                 rot=math.radians(4), offs=TROT, tail=12.0 * s)
    elif anim == "attack":
        p.update(bob=7.0 * abs(s), amp=40, liftk=18, head=22.0 + 4.0 * s,
                 rot=math.radians(7), offs=TROT, tail=12.0 * s)
    elif anim == "die":
        t = _ease(ph / 0.8)
        p.update(fall=t, rot=math.radians(82 * t), head=24.0 * t,
                 amp=30 * (1 - 0.5 * t), liftk=8 * (1 - t), offs=TROT, tail=0.0)
    elif anim == "dead":
        p.update(fall=1.0, rot=math.radians(82), head=24.0, amp=0.0, splay=12.0,
                 offs=TROT, tail=0.0)
    return p


def _ground_shift(rot):
    """Dịch để điểm thấp nhất (sau khi xoay quanh PIVOT) chạm y = 0."""
    c, s = math.cos(rot), math.sin(rot)
    rel = [(36, 35), (-58, 35), (-80, -35), (72, -35), (104, -28), (30, -84),
           (60, -92), (44, -138), (110, -40)]
    m = max(x * s + y * c for x, y in rel)
    return 35.0 - m


def _shadow(ctx, fall):
    rx = 96 - 30 * fall
    ctx.save()
    ctx.translate(8 + 10 * fall, -1)
    ctx.scale(rx, 9)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.22)
    ctx.fill_preserve()
    ctx.set_source_rgba(0, 0, 0, 0.14)
    ctx.fill()


def _leg(ctx, top, a, lift, col, low, hi, near):
    knee = _pt(top, a, 34)
    hp = _pt(knee, a * 0.4 - 2, 30)
    hp = (hp[0], hp[1] - lift)
    if lift < 3 and not near is None:                 # bóng tiếp xúc dưới móng
        _ell(ctx, hp[0] + 4, hp[1] + 5, 14, 3.5, (0.0, 0.0, 0.0), outline=False)
        ctx.set_source_rgba(0, 0, 0, 0)
    _seg(ctx, top, knee, 21, col)                    # đùi
    _seg(ctx, knee, hp, 14, low)                     # cẳng
    _ell(ctx, knee[0], knee[1], 8.5, 8.5, col, outline=False)   # khớp gối
    if near:
        _seg(ctx, (top[0] - 5, top[1] + 3), (knee[0] - 5, knee[1]), 3, hi, outline=False)
        _seg(ctx, (top[0] + 6, top[1] + 4), (knee[0] + 5, knee[1]), 3, shade(col, 0.62), outline=False)
        _seg(ctx, (knee[0] + 4, knee[1] + 4), (hp[0] + 3, hp[1] - 4), 2.5, shade(low, 0.65), outline=False)
    # móng chẻ
    _poly(ctx, [(hp[0] - 10, hp[1] - 5), (hp[0] + 10, hp[1] - 5),
                (hp[0] + 11, hp[1] + 5), (hp[0] - 10, hp[1] + 5)], (0.10, 0.08, 0.07), lw=1.2)
    _seg(ctx, (hp[0] + 1, hp[1] - 4), (hp[0] + 1, hp[1] + 5), 1.2, (0.35, 0.30, 0.26), outline=False)
    _seg(ctx, (hp[0] - 8, hp[1] - 9), (hp[0] + 8, hp[1] - 9), 3, mix(low, (0.8, 0.75, 0.6), 0.3), outline=False)


def _legs(ctx, p, ph, far):
    for name, x, is_far in LEGS:
        if is_far != far:
            continue
        th = TAU * (ph + p["offs"][name])
        a = p["amp"] * math.sin(th) + (p["splay"] if x > 0 else -p["splay"])
        lift = p["liftk"] * max(0.0, math.cos(th))
        col = shade(COAT, 0.6) if is_far else COAT
        low = shade(COAT, 0.45) if is_far else shade(COAT, 0.78)
        hi = mix(COAT, (1, 1, 1), 0.24)
        _leg(ctx, (x, -66), a, lift, col, low, hi, not is_far)


def _tail(ctx, p):
    sw = p["tail"]
    ctx.save()
    ctx.translate(0, -p["bob"])
    _curve(ctx, [(-70, -84), (-92 + sw * 0.3, -76), (-98 + sw, -58), (-90 + sw, -38)], 5, shade(COAT, 0.75))
    _ell(ctx, -91 + sw, -32, 6, 10, (0.14, 0.11, 0.09))
    ctx.restore()


def _body(ctx, kit, p):
    dark = shade(COAT, 0.55)
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    ctx.save()
    ctx.translate(0, -p["bob"])
    _ell(ctx, 22, -106, 40, 22, COAT)                    # bướu vai
    _ell(ctx, 0, -68, 76, 34, COAT)                      # thân
    _ell(ctx, 8, -52, 68, 19, dark, outline=False)       # bụng tối phải-dưới
    _ell(ctx, 40, -78, 34, 22, shade(COAT, 0.8), outline=False)   # vai bên phải
    _ell(ctx, -10, -84, 58, 18, mix(COAT, (1, 1, 1), 0.17), outline=False)  # sáng trên-trái
    _ell(ctx, 18, -116, 28, 8, mix(COAT, (1, 1, 1), 0.28), outline=False)   # viền sáng bướu
    for i in range(3):                                   # đường sườn
        x = -30 + i * 16
        _seg(ctx, (x, -78), (x + 6, -56), 1.4, shade(COAT, 0.7), outline=False)
    # đai và yên kéo cày
    _seg(ctx, (-12, -99), (-6, -36), 4, shade(trim, 0.7), outline=False)
    _poly(ctx, [(-26, -100), (6, -104), (8, -92), (-24, -88)], shade(trim, 0.85), lw=1.2)
    _seg(ctx, (-24, -90), (8, -94), 2, shade(trim, 0.55), outline=False)
    _seg(ctx, (30, -106), (52, -64), 4, shade(trim, 0.85), outline=False)
    _seg(ctx, (52, -64), (62, -40), 2.5, ROPE)
    ctx.restore()


def _horn(ctx, dx=0.0, dy=0.0, col=HORN):
    """Sừng trâu: lưỡi liềm cong ra sau rồi hếch lên, gốc sẫm."""
    ctx.save()
    ctx.translate(dx, dy)
    ctx.move_to(78, -88)
    ctx.curve_to(60, -108, 40, -100, 28, -122)
    ctx.curve_to(46, -96, 62, -84, 86, -78)
    ctx.close_path()
    _paint(ctx, col, True, 2.0)
    ctx.move_to(60, -96)
    ctx.curve_to(48, -100, 38, -104, 31, -116)
    ctx.set_line_width(1.6)
    _c(ctx, shade(col, 0.7))
    ctx.stroke()
    _poly(ctx, [(70, -92), (86, -78), (80, -76), (66, -86)], (0.20, 0.16, 0.13), lw=1.2)   # gốc sừng
    ctx.restore()


def _head(ctx, kit, p):
    dark = shade(COAT, 0.55)
    ctx.save()
    ctx.translate(NECK[0], NECK[1])
    ctx.rotate(math.radians(p["head"]))
    ctx.translate(-NECK[0], -NECK[1])
    ctx.translate(0, -p["bob"])
    _horn(ctx, -7, -3, shade(HORN, 0.72))                # sừng xa
    # cổ dày
    _poly(ctx, [(10, -112), (40, -118), (70, -100), (88, -74), (76, -48), (50, -46), (24, -54)], COAT)
    _poly(ctx, [(62, -92), (88, -74), (76, -48), (50, -46), (50, -70)], dark, outline=False)
    _ell(ctx, 34, -102, 24, 7, mix(COAT, (1, 1, 1), 0.2), ang=18, outline=False)
    # nếp da cổ
    _seg(ctx, (40, -84), (56, -62), 1.4, shade(COAT, 0.62), outline=False)
    # đầu: trán rộng, mặt dài cúi
    _ell(ctx, 84, -64, 31, 21, COAT, ang=28)
    _ell(ctx, 90, -56, 24, 11, dark, ang=28, outline=False)
    _ell(ctx, 78, -75, 16, 6, mix(COAT, (1, 1, 1), 0.2), ang=28, outline=False)
    # tai dẹt rũ
    _ell(ctx, 64, -78, 13, 6, shade(COAT, 0.7), ang=22)
    _ell(ctx, 64, -78, 8, 3, (0.42, 0.28, 0.24), ang=22, outline=False)
    # mõm to
    _ell(ctx, 106, -46, 16, 13, (0.27, 0.25, 0.24), ang=20)
    _ell(ctx, 104, -52, 9, 4, (0.40, 0.37, 0.35), ang=20, outline=False)
    _circle(ctx, 110, -52, 2.4, (0.06, 0.05, 0.04), outline=False)  # lỗ mũi
    _circle(ctx, 115, -45, 1.6, (0.08, 0.06, 0.05), outline=False)
    _seg(ctx, (100, -38), (114, -39), 1.5, (0.08, 0.06, 0.05), outline=False)  # miệng
    # mắt to, lông mày nặng
    _ell(ctx, 91, -68, 4.6, 3.8, (0.95, 0.92, 0.82), ang=15, lw=1.2)
    _circle(ctx, 92.2, -68, 2.5, (0.07, 0.05, 0.04), outline=False)
    _circle(ctx, 93, -69, 0.8, (1, 1, 1), outline=False)
    _seg(ctx, (84, -76), (98, -72), 2.6, dark, outline=False)
    _horn(ctx)                                           # sừng gần
    # vòng mũi và dây dắt
    _circle(ctx, 108, -37, 3.5, (0.82, 0.78, 0.55), lw=1.2)
    _seg(ctx, (110, -35), (124, -20), 2.2, ROPE)
    _seg(ctx, (124, -20), (150, -4), 2.2, ROPE)
    ctx.restore()


def draw(ctx, kit, anim="walk", ph=0.0, rider=None):
    """gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
       anim: idle | walk | run | attack | die | dead ; ph: pha 0..1. rider: hàm vẽ người cưỡi hoặc None."""
    ph = ph % 1.0
    p = _pose(anim, ph)
    ctx.save()
    ctx.scale(SC, SC)
    _shadow(ctx, p["fall"])
    ctx.translate(0, _ground_shift(p["rot"]))
    ctx.translate(PIVOT[0], PIVOT[1])
    ctx.rotate(p["rot"])
    ctx.translate(-PIVOT[0], -PIVOT[1])

    _legs(ctx, p, ph, far=True)
    _tail(ctx, p)
    _body(ctx, kit, p)
    if rider and anim not in ("die", "dead"):
        ctx.save()
        ctx.translate(-2, -104 - p["bob"])
        rider(ctx)
        ctx.restore()
    _head(ctx, kit, p)
    _legs(ctx, p, ph, far=False)
    ctx.restore()
