# -*- coding: utf-8 -*-
"""Con trâu nước (CV09) kiểu cắt giấy 2D bằng cairo, dùng cho cảnh làng.

Gốc (0, 0) = điểm chạm đất, quay mặt sang phải. 100 đơn vị = 1,8 m.
Ánh sáng: nguồn chính ở phía trên-trái, nên mảng tối nằm ở phía dưới-phải,
bóng đổ trên đất lệch sang phải. Không dùng random toàn cục, không đọc file."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "CV09", "ten": "Trâu", "height_m": 1.6}

TAU = math.tau
SC = 0.85                       # tỉ lệ tổng: vai trâu ~1,6 m
COAT = (0.36, 0.32, 0.29)       # lông nâu xám
HORN = (0.90, 0.87, 0.76)       # sừng ngà
PIVOT = (0.0, -35.0)            # tâm xoay khi ngã
WALK = {"NF": 0.0, "FH": 0.25, "NH": 0.5, "FF": 0.75}   # nhịp bốn chân
TROT = {"NF": 0.0, "FH": 0.0, "NH": 0.5, "FF": 0.5}     # nhịp chạy chéo
# (tên, x gốc chân trên, là chân xa?)
LEGS = (("NF", 34, False), ("FF", 42, True), ("NH", -50, False), ("FH", -58, True))
NECK = (40, -86)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _paint(ctx, rgb, outline=True, lw=2.0):
    """Tô hình đang có path, có viền nâu sẫm tùy chọn."""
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
    """Nét cong có viền (dùng cho đuôi)."""
    ctx.move_to(*pts[0])
    ctx.curve_to(pts[1][0], pts[1][1], pts[2][0], pts[2][1], pts[3][0], pts[3][1])
    ctx.set_line_cap(1)
    ctx.set_line_width(w + 3)
    _c(ctx, OUTLINE)
    ctx.stroke_preserve()
    ctx.set_line_width(w)
    _c(ctx, rgb)
    ctx.stroke()


# ---------------------------------------------------------------- tư thế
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
        p.update(bob=7.0 * abs(s), amp=40, liftk=18, head=26.0 + 4.0 * s,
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
    """Dịch cả con vật lên để điểm thấp nhất chạm đất (y = 0) sau khi xoay."""
    c, s = math.cos(rot), math.sin(rot)
    rel = [(36, 35), (-58, 35), (-80, -35), (72, -35), (104, -28), (30, -84),
           (60, -92), (44, -138), (110, -40)]
    m = max(x * s + y * c for x, y in rel)
    return -m


# ---------------------------------------------------------------- phần vẽ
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
    _seg(ctx, top, knee, 19, col)                    # đùi
    _seg(ctx, knee, hp, 14, low)                     # cẳng
    if near:                                         # mép sáng phía trên-trái
        _seg(ctx, (top[0] - 4, top[1] + 2), (knee[0] - 4, knee[1]), 3, hi, outline=False)
    _poly(ctx, [(hp[0] - 10, hp[1] - 4), (hp[0] + 10, hp[1] - 4),
                (hp[0] + 9, hp[1] + 5), (hp[0] - 9, hp[1] + 5)], (0.10, 0.08, 0.07), lw=1.2)


def _legs(ctx, p, ph, far):
    for name, x, is_far in LEGS:
        if is_far != far:
            continue
        th = TAU * (ph + p["offs"][name])
        a = p["amp"] * math.sin(th) + (p["splay"] if x > 0 else -p["splay"])
        lift = p["liftk"] * max(0.0, math.cos(th))
        col = shade(COAT, 0.6) if is_far else COAT
        low = shade(COAT, 0.45) if is_far else shade(COAT, 0.78)
        hi = mix(COAT, (1, 1, 1), 0.22)
        _leg(ctx, (x, -66), a, lift, col, low, hi, not is_far)


def _tail(ctx, p):
    sw = p["tail"]
    ctx.save()
    ctx.translate(0, -p["bob"])
    _curve(ctx, [(-70, -84), (-92 + sw * 0.3, -76), (-98 + sw, -58), (-90 + sw, -38)], 5, shade(COAT, 0.75))
    _ell(ctx, -91 + sw, -32, 6, 9, (0.14, 0.11, 0.09))
    ctx.restore()


def _body(ctx, kit, p):
    dark = shade(COAT, 0.6)
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    ctx.save()
    ctx.translate(0, -p["bob"])
    _ell(ctx, 22, -106, 40, 22, COAT)                    # bướu vai đặc trưng
    _ell(ctx, 0, -68, 76, 34, COAT)                      # thân
    _ell(ctx, 8, -54, 66, 20, dark, outline=False)       # bóng phía dưới-phải
    _ell(ctx, -8, -82, 58, 20, mix(COAT, (1, 1, 1), 0.16), outline=False)  # sáng trên-trái
    _ell(ctx, 24, -114, 28, 9, mix(COAT, (1, 1, 1), 0.14), outline=False)
    # yên kéo cày: dây mối và mảnh yên màu kit
    _poly(ctx, [(-26, -96), (6, -100), (8, -90), (-24, -86)], shade(trim, 0.8), lw=1.2)
    _seg(ctx, (30, -104), (50, -64), 4, shade(trim, 0.85), outline=False)
    _seg(ctx, (50, -64), (60, -40), 2.5, (0.30, 0.20, 0.12))
    ctx.restore()


def _horn(ctx):
    """Sừng trâu: lưỡi liềm đặc, cong ra sau rồi chĩa lên."""
    ctx.move_to(68, -100)
    ctx.curve_to(56, -116, 42, -124, 38, -140)
    ctx.curve_to(54, -126, 66, -114, 88, -102)
    ctx.close_path()
    _paint(ctx, HORN, True, 2.0)


def _head(ctx, kit, p):
    dark = shade(COAT, 0.6)
    ctx.save()
    ctx.translate(NECK[0], NECK[1])
    ctx.rotate(math.radians(p["head"]))
    ctx.translate(-NECK[0], -NECK[1])
    ctx.translate(0, -p["bob"])
    # cổ dày nối bướu với đầu
    _poly(ctx, [(14, -112), (62, -110), (86, -82), (72, -50), (26, -52)], COAT)
    _poly(ctx, [(60, -70), (86, -82), (72, -50), (48, -56)], dark, outline=False)
    _horn(ctx)
    # đầu thấp, trán rộng
    _ell(ctx, 82, -66, 30, 20, COAT, ang=10)
    _ell(ctx, 88, -56, 22, 10, dark, ang=10, outline=False)
    # tai dẹt sau đầu
    _ell(ctx, 62, -84, 9, 5, shade(COAT, 0.75), ang=-25)
    # mõm to
    _ell(ctx, 104, -52, 15, 13, (0.26, 0.24, 0.23))
    _circle(ctx, 108, -56, 2.2, (0.08, 0.06, 0.05), outline=False)  # lỗ mũi
    _circle(ctx, 112, -51, 1.4, (0.12, 0.10, 0.08), outline=False)
    # mắt có lông mày nặng để đọc biểu cảm
    _circle(ctx, 90, -74, 3.0, (0.07, 0.05, 0.04), outline=False)
    _circle(ctx, 91, -75, 0.9, (0.95, 0.93, 0.88), outline=False)
    _seg(ctx, (84, -80), (96, -79), 2.0, dark, outline=False)
    # vòng mũi và dây dắt
    _circle(ctx, 104, -40, 3.5, (0.82, 0.78, 0.55), lw=1.2)
    _seg(ctx, (106, -38), (122, -20), 2.2, (0.42, 0.30, 0.16))
    _seg(ctx, (122, -20), (150, -4), 2.2, (0.42, 0.30, 0.16))
    ctx.restore()


def draw(ctx, kit, anim="walk", ph=0.0, rider=None):
    """gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
       anim: idle | walk | run | attack | die | dead ; ph: pha 0..1. rider: hàm vẽ người cưỡi hoặc None
       (nếu có, gọi rider(ctx) sau khi translate tới chỗ ngồi)."""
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
