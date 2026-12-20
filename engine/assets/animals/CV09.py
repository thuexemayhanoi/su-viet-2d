# -*- coding: utf-8 -*-
"""Con trâu nước (CV09) kiểu cắt giấy 2D bằng cairo, dùng cho cảnh làng.

Gốc (0, 0) = điểm chạm đất, quay mặt sang phải. 100 đơn vị = 1,8 m.
Ánh sáng: nguồn chính ở phía trên-trái, mảng tối ở dưới-phải, bóng đổ lệch phải."""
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
LEGS = (("NF", 38, False), ("FF", 46, True), ("NH", -50, False), ("FH", -58, True))
NECK = (44, -88)
EYE_W = (0.95, 0.92, 0.82)
BLK = (0.07, 0.05, 0.04)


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


def _ell(ctx, cx, cy, rx, ry, rgb, ang=0.0, outline=True, lw=2.0, a=1.0):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(math.radians(ang))
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    if a < 1.0:
        _c(ctx, rgb, a)
        ctx.fill()
    else:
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
             fall=0.0, offs=WALK, tail=5.0 * s, breath=0.0)
    if anim == "idle":
        p.update(bob=1.0 * s, amp=3.0, head=4.0 * s, tail=8.0 * math.sin(TAU * ph * 2), breath=1.2 * s)
    elif anim == "walk":
        p.update(bob=2.5 * abs(s), amp=22, liftk=12, head=-3.0 + 4.0 * math.sin(TAU * ph * 2), tail=7.0 * s,
                 rot=math.radians(1.2 * s))
    elif anim == "run":
        p.update(bob=5.0 * abs(s), amp=34, liftk=18, head=-6.0 + 4.0 * s,
                 rot=math.radians(4), offs=TROT, tail=12.0 * s)
    elif anim == "attack":
        p.update(bob=6.0 * abs(s), amp=36, liftk=16, head=-14.0 + 5.0 * s,
                 rot=math.radians(6), offs=TROT, tail=12.0 * s)
    elif anim == "die":
        t = _ease(ph / 0.8)
        p.update(fall=t, rot=math.radians(82 * t), head=20.0 * t,
                 amp=28 * (1 - 0.5 * t), liftk=8 * (1 - t), offs=TROT, tail=0.0)
    elif anim == "dead":
        p.update(fall=1.0, rot=math.radians(82), head=20.0, amp=0.0, splay=12.0,
                 offs=TROT, tail=0.0)
    return p


def _ground_shift(rot):
    c, s = math.cos(rot), math.sin(rot)
    rel = [(38, 35), (-58, 35), (-80, -35), (72, -35), (120, -40), (40, -100)]
    m = max(x * s + y * c for x, y in rel)
    return 35.0 - m


def _shadow(ctx, fall):
    ctx.save()
    ctx.translate(10 + 10 * fall, -1)
    ctx.scale(98 - 30 * fall, 9)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.05, 0.03, 0.02, 0.24)
    ctx.fill()


def _leg(ctx, top, a, lift, col, low, hi, near, hind):
    if hind:      # chân sau: đùi hướng trước-xuống, khuỷu gập ngược ra sau
        knee = _pt(top, a + 14, 30)
        hp = _pt(knee, a * 0.5 - 16, 32.7)
    else:
        knee = _pt(top, a, 32)
        hp = _pt(knee, a * 0.4 - 2 - (lift * 0.8 if lift > 3 else 0), 30)
    hp = (hp[0], hp[1] - lift)
    if lift < 3:                                      # bóng tiếp xúc dưới móng
        _ell(ctx, hp[0] + 4, hp[1] + 4, 14, 3.2, (0.05, 0.03, 0.02), outline=False, a=0.6)
    _seg(ctx, top, knee, 21 if hind else 19, col)
    _seg(ctx, knee, hp, 11, low)
    _ell(ctx, knee[0], knee[1], 7.0, 7.0, col, outline=False)
    if near:
        _seg(ctx, (top[0] - 6, top[1] + 4), (knee[0] - 5, knee[1] - 1), 3, hi, outline=False)
        _seg(ctx, (top[0] + 7, top[1] + 4), (knee[0] + 5, knee[1]), 3.5, shade(col, 0.6), outline=False)
        _seg(ctx, (knee[0] - 2, knee[1] + 4), (hp[0] - 2, hp[1] - 8), 2, mix(low, (1, 1, 1), 0.18), outline=False)
    # vòng lông trên móng + móng chẻ
    _seg(ctx, (hp[0] - 6, hp[1] - 8), (hp[0] + 6, hp[1] - 8), 3.5,
         mix(low, (0.8, 0.75, 0.6), 0.3), outline=False)
    _poly(ctx, [(hp[0] - 7, hp[1] - 6), (hp[0] + 7, hp[1] - 6),
                (hp[0] + 10, hp[1] + 3), (hp[0] - 8, hp[1] + 3)], (0.12, 0.09, 0.08), lw=1.2)
    _seg(ctx, (hp[0] + 1, hp[1] - 3), (hp[0] + 1, hp[1] + 3), 1.0, (0.40, 0.35, 0.30), outline=False)


def _legs(ctx, p, ph, far):
    for name, x, is_far in LEGS:
        if is_far != far:
            continue
        th = TAU * (ph + p["offs"][name])
        a = p["amp"] * math.sin(th) + (p["splay"] if x > 0 else -p["splay"])
        lift = p["liftk"] * max(0.0, math.cos(th))
        col = shade(COAT, 0.62) if is_far else COAT
        low = shade(COAT, 0.5) if is_far else shade(COAT, 0.78)
        _leg(ctx, (x, -64), a, lift, col, low, mix(COAT, (1, 1, 1), 0.24), not is_far, x < 0)


def _tail(ctx, p):
    sw = p["tail"]
    ctx.save()
    ctx.translate(0, -p["bob"])
    _curve(ctx, [(-68, -88), (-94 + sw * 0.3, -84), (-100 + sw, -62), (-91 + sw, -42)], 5, shade(COAT, 0.75))
    _ell(ctx, -91 + sw, -34, 6, 10, (0.14, 0.11, 0.09))
    ctx.restore()


def _body_path(ctx, br):
    ctx.move_to(-76, -86)
    ctx.curve_to(-62, -108, -30, -104, 0, -106 - br)
    ctx.curve_to(26, -122 - br, 52, -118 - br, 66, -98)
    ctx.curve_to(78, -78, 62, -48 + br, 20, -40 + br)
    ctx.curve_to(-24, -34 + br, -78, -46, -76, -86)
    ctx.close_path()


def _body(ctx, kit, p):
    dark = shade(COAT, 0.5)
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    br = p["breath"]
    ctx.save()
    ctx.translate(0, -p["bob"])
    # bóng thân đổ xuống bụng chân xa
    _ell(ctx, 10, -38, 62, 6, (0.04, 0.03, 0.02), outline=False, a=0.25)
    ctx.save()
    _body_path(ctx, br)
    _c(ctx, COAT)
    ctx.fill_preserve()
    ctx.clip()
    _ell(ctx, 14, -34, 90, 28, dark, outline=False, a=1.0)          # mảng tối dưới-phải
    _ell(ctx, 52, -60, 30, 36, shade(COAT, 0.78), outline=False)    # vai phải tối
    _ell(ctx, -78, -62, 22, 36, shade(COAT, 0.75), outline=False)   # mông phía sau tối nhẹ
    _ell(ctx, -18, -102, 62, 15, mix(COAT, (1, 1, 1), 0.2), outline=False)   # sáng trên-trái
    _ell(ctx, 22, -116, 24, 7, mix(COAT, (1, 1, 1), 0.3), outline=False)
    _ell(ctx, -54, -88, 10, 8, mix(COAT, (1, 1, 1), 0.14), outline=False)    # xương hông
    for i in range(3):                                    # đường sườn
        x = -34 + i * 14
        _seg(ctx, (x, -82), (x + 6, -58), 1.3, shade(COAT, 0.66), outline=False)
    ctx.restore()
    _body_path(ctx, br)
    ctx.set_line_width(2.4)
    _c(ctx, OUTLINE)
    ctx.stroke()
    # bóng tấm yên đổ lên lưng
    _ell(ctx, 0, -86, 20, 5, (0.04, 0.03, 0.02), outline=False, a=0.3)
    # tấm yên vải ôm lưng, rủ hai bên
    ctx.move_to(-24, -103)
    ctx.curve_to(-8, -110, 6, -110, 14, -106)
    ctx.line_to(17, -82)
    ctx.curve_to(4, -78, -10, -78, -22, -80)
    ctx.close_path()
    _paint(ctx, shade(trim, 0.92), True, 1.4)
    _seg(ctx, (-22, -98), (12, -102), 2.2, mix(trim, (1, 1, 1), 0.35), outline=False)
    _seg(ctx, (14, -104), (16, -83), 3, shade(trim, 0.6), outline=False)    # mặt tối phải
    for i in range(4):                                    # tua rua
        _seg(ctx, (-20 + i * 8, -80), (-20 + i * 8, -74), 1.6, shade(trim, 0.65), outline=False)
    _curve(ctx, [(-2, -80), (-1, -66), (2, -52), (6, -40)], 3.5, shade(trim, 0.7))
    ctx.restore()


def _horn(ctx, col, base_dark):
    """Sừng lưỡi liềm (tọa độ đầu): từ trán quặp ra sau rồi hếch lên."""
    ctx.move_to(-2, -13)
    ctx.curve_to(-18, -16, -34, -10, -44, -22)
    ctx.curve_to(-38, -2, -20, 0, 4, -4)
    ctx.close_path()
    _paint(ctx, col, True, 1.8)
    ctx.move_to(-4, -6)
    ctx.curve_to(-18, -6, -30, -5, -38, -14)
    ctx.set_line_width(2.0)
    _c(ctx, shade(col, 0.66))
    ctx.stroke()
    _poly(ctx, [(-3, -14), (6, -10), (4, -3), (-8, -3), (-9, -9)], base_dark, lw=1.2)


def _head(ctx, kit, p):
    dark = shade(COAT, 0.5)
    ctx.save()
    ctx.translate(0, -p["bob"])
    ctx.translate(NECK[0], NECK[1])
    ctx.rotate(math.radians(p["head"]))
    ctx.translate(-NECK[0], -NECK[1])
    # cổ dày liền mạch từ bướu vai xuống đầu
    ctx.move_to(14, -108)
    ctx.curve_to(46, -118, 82, -100, 106, -74)
    ctx.line_to(100, -42)
    ctx.curve_to(80, -42, 56, -40, 24, -52)
    ctx.close_path()
    _paint(ctx, COAT, True, 2.2)
    ctx.save()
    ctx.move_to(14, -108)
    ctx.curve_to(46, -118, 82, -100, 106, -74)
    ctx.line_to(100, -42)
    ctx.curve_to(80, -42, 56, -40, 24, -52)
    ctx.close_path()
    ctx.clip()
    _ell(ctx, 90, -52, 36, 24, dark, outline=False)
    _ell(ctx, 40, -106, 34, 7, mix(COAT, (1, 1, 1), 0.24), ang=18, outline=False)
    ctx.restore()
    for i in range(3):                                    # nếp da cổ
        _seg(ctx, (46 + i * 8, -78 + i * 6), (58 + i * 8, -62 + i * 6), 1.3, shade(COAT, 0.6), outline=False)
    # đầu: hệ tọa độ cục bộ, cúi xuống 35°
    ctx.save()
    ctx.translate(94, -62)
    ctx.rotate(math.radians(35))
    _ctx_far = shade(HORN, 0.7)
    ctx.save(); ctx.translate(-4, -3); _horn(ctx, _ctx_far, (0.16, 0.12, 0.10)); ctx.restore()   # sừng xa
    _ell(ctx, 0, 0, 33, 19, COAT)                          # mặt dài
    _ell(ctx, 6, 9, 26, 8, dark, outline=False)            # má dưới tối
    _ell(ctx, -2, -11, 21, 4.5, mix(COAT, (1, 1, 1), 0.24), outline=False)
    _ell(ctx, 30, 3, 14, 12, (0.27, 0.25, 0.24))           # mõm
    _ell(ctx, 28, -3, 8, 4, (0.44, 0.41, 0.39), outline=False)
    _circle(ctx, 35, -2, 2.2, BLK, outline=False)          # lỗ mũi
    _seg(ctx, (24, 11), (37, 10), 1.5, BLK, outline=False) # miệng
    # tai dẹt rũ ngang, nằm sau mắt, dưới sừng
    _ell(ctx, -17, 3, 13, 5.5, shade(COAT, 0.7), ang=20)
    _ell(ctx, -17, 3, 8, 2.8, (0.50, 0.32, 0.28), ang=20, outline=False)
    # mắt và lông mày
    _ell(ctx, 8, -6, 4.6, 3.8, EYE_W, lw=1.2)
    _circle(ctx, 9.2, -6, 2.4, BLK, outline=False)
    _circle(ctx, 10, -7, 0.8, (1, 1, 1), outline=False)
    _seg(ctx, (1, -12), (14, -10), 2.6, dark, outline=False)
    _horn(ctx, HORN, (0.22, 0.17, 0.14))                   # sừng gần
    _circle(ctx, 33, 8, 3.4, (0.82, 0.78, 0.55), lw=1.2)   # vòng mũi
    ctx.restore()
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
