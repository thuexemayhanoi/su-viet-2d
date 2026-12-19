# -*- coding: utf-8 -*-
"""CV13 - Ngỗng (Mỵ Châu) - cutout 2D vẽ bằng cairo.

Gốc tọa độ = điểm chạm đất, quay mặt sang phải. 100 đơn vị = 1,8 m.
Nguồn sáng chính ở phía trên-trái (buổi sáng): vùng sáng lệch trên-trái,
vùng tối ở dưới-phải, bóng đổ và bóng cánh lệch về phía phải-dưới.
"""
import math
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix, OUTLINE

TAU = math.tau

META = {
    "id": "CV13",
    "ten": "Ngỗng",
    "height_m": 0.8,
    "engine_type": "goose",
    "phe": "-",
    "phim": "P01",
}

BODY = (0.97, 0.96, 0.93)
WING = (0.92, 0.91, 0.87)
TIP = (0.45, 0.42, 0.38)
ORANGE = (0.93, 0.55, 0.18)
LEG = (0.90, 0.48, 0.14)
EYE = (0.06, 0.04, 0.03)
CAST = (0.40, 0.34, 0.28)
RIM = (1.0, 0.99, 0.95)
BODY_CY = -48
SHOULDER = (4, -52)
HIP_Y = -30


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, cx, cy, rx, ry):
    """Thêm đường elip vào path (không tô)."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()


def _fo(ctx, rgb, lw=2.0):
    """Tô path hiện tại rồi viền nâu sẫm."""
    _c(ctx, rgb)
    ctx.fill_preserve()
    ctx.set_line_width(lw)
    _c(ctx, OUTLINE)
    ctx.stroke()


def _bez(p0, c1, c2, p3, t):
    u = 1 - t
    a, b, c, d = u * u * u, 3 * u * u * t, 3 * u * t * t, t * t * t
    return (a * p0[0] + b * c1[0] + c * c2[0] + d * p3[0],
            a * p0[1] + b * c1[1] + c * c2[1] + d * p3[1])


def _curve_pts(p0, c1, c2, p3, n):
    return [_bez(p0, c1, c2, p3, i / n) for i in range(n + 1)]


def _rot_pts(pts, origin, deg):
    """Xoay danh sách điểm quanh origin; dương = nâng cánh lên trên."""
    t = math.radians(deg)
    c, s = math.cos(t), math.sin(t)
    return [(origin[0] + x * c - y * s, origin[1] + x * s + y * c) for x, y in pts]


# ---------------------------------------------------------------- tư thế
def _pose(anim, ph):
    s = math.sin(TAU * ph)
    c = math.cos(TAU * ph)
    p = dict(bob=0.0, tilt=0.0, rot=0.0, lift=0.0, legamp=0.0, legl=0.0,
             wing=0.0, hdx=0.0, hdy=0.0, beak=0.0, closed=False, shadow=1.0,
             alive=True, neck=0.0)
    if anim == "idle":
        p["bob"] = 1.0 * s
        p["hdy"] = 2.0 * s
        p["neck"] = 1.5 * s
        p["wing"] = 3.0 * s
    elif anim == "walk":
        p["legamp"] = 12
        p["legl"] = 7
        p["bob"] = 3.0 * abs(s)
        p["tilt"] = 3.5 * s                # thân lắc theo nhịp bước
        p["hdx"] = 6.5 * c                 # đầu gật tới-lui
        p["hdy"] = 4.0 * abs(s)
        p["neck"] = 6.0 * c                # cổ rướn theo đầu
        p["wing"] = 10.0 + 10.0 * s        # cánh vỗ nhẹ theo nhịp
    elif anim == "run":
        p["legamp"] = 22
        p["legl"] = 12
        p["bob"] = 4.0 + 5.0 * abs(s)
        p["tilt"] = -6.0 + 3.0 * s
        p["hdx"] = 8.0 + 4.0 * c
        p["hdy"] = -4.0 + 3.0 * s
        p["neck"] = 8.0 * c
        p["wing"] = 30 + 45 * math.sin(TAU * 2 * ph)
        p["shadow"] = 1 - 0.2 * (p["bob"] / 9.0)
    elif anim == "attack":
        k = math.sin(math.pi * min(1.0, ph / 0.5)) if ph < 0.5 else 0.0
        p["legamp"] = 4
        p["legl"] = 2
        p["hdx"] = 28 * k
        p["hdy"] = 14 * k
        p["neck"] = 8 * k
        p["beak"] = 10 * k
        p["wing"] = 10 + 30 * k
        p["tilt"] = -4 * k
    elif anim == "die":
        t = min(1.0, ph / 0.8)
        e = t * t * (3 - 2 * t)
        p["rot"] = -90 * e
        p["legamp"] = 10 * (1 - t)
        p["legl"] = 6 * (1 - t)
        p["wing"] = 30 * e
        p["hdy"] = 10 * e
        p["lift"] = 40 * e
        p["shadow"] = 1 - 0.5 * e
        p["alive"] = False
        p["closed"] = ph > 0.6
    elif anim == "dead":
        p["rot"] = -90
        p["wing"] = 35
        p["lift"] = 40
        p["shadow"] = 0.5
        p["alive"] = False
        p["closed"] = True
    return p


# ---------------------------------------------------------------- bộ phận
def _shadow(ctx, p):
    """Bóng đổ lệch về phía phải; thêm bóng tiếp xúc đậm dưới chân."""
    w = p["shadow"]
    ctx.save()
    ctx.translate(8, 0)
    ctx.scale(60 * w, 7.5 * w)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, (0.10, 0.07, 0.05), 0.30 * w)
    ctx.fill()
    # bóng tiếp xúc: đậm và hẹp ngay dưới hai chân
    ctx.save()
    ctx.translate(-2, 0)
    ctx.scale(24 * w, 3.5 * w)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, (0.08, 0.05, 0.03), 0.35 * w)
    ctx.fill()


def _foot(ctx, bx, by, col):
    """Bàn chân màng bơi: ba ngón xòe về trước, khía màng giữa các ngón."""
    _poly(ctx, [(bx - 6, by - 1), (bx + 4, by - 3), (bx + 15, by - 5), (bx + 9, by - 1),
                (bx + 14, by + 2), (bx + 4, by + 3), (bx + 9, by + 5), (bx - 4, by + 4)],
          col, lw=1.3)
    _seg(ctx, (bx + 1, by + 1), (bx + 8, by + 0), 1, shade(col, 0.6), outline=False)


def _legs(ctx, p, ph):
    for xt, off, col in ((-9, 0.5, shade(LEG, 0.70)), (6, 0.0, LEG)):
        th = TAU * ph + off * TAU
        fx = xt + 5 + p["legamp"] * math.sin(th)
        fy = -p["legl"] * max(0.0, math.cos(th))
        top = (xt, BODY_CY + 20 - p["bob"])
        _seg(ctx, top, (fx, fy - 4), 7.5, col)
        # đầu gối nhỏ để chân có khớp
        _circle(ctx, (top[0] + fx) / 2, (top[1] + fy) / 2, 1.2, shade(col, 0.6), outline=False)
        _foot(ctx, fx, fy - 1, col)


def _tail(ctx):
    """Đuôi: bốn chùm lông xếp lớp, mảng sáng ở mép trên-trái."""
    feathers = [
        [(-34, -58), (-60, -80), (-56, -66), (-40, -52)],
        [(-36, -54), (-68, -64), (-63, -50), (-40, -46)],
        [(-36, -48), (-62, -50), (-56, -38), (-39, -40)],
        [(-34, -42), (-54, -40), (-48, -30), (-36, -34)],
    ]
    for i, f in enumerate(feathers):
        col = BODY if i < 2 else shade(BODY, 0.9)
        _poly(ctx, f, col, lw=1.8)
        _seg(ctx, f[0], mix(f[1], f[2], 0.5), 1.2, shade(BODY, 0.72), outline=False)
        _seg(ctx, mix(f[0], f[1], 0.5), mix(f[2], f[3], 0.4), 0.8, shade(BODY, 0.82), outline=False)


def _body(ctx):
    cy = BODY_CY
    _ell(ctx, 0, cy, 42, 24)
    _fo(ctx, shade(BODY, 0.66))              # bụng tối (ánh sáng từ trên)
    ctx.save()
    _ell(ctx, 0, cy, 42, 24)
    ctx.clip()
    _ell(ctx, -5, cy - 6, 37, 19)            # vùng được nắng (lệch trên-trái)
    _c(ctx, BODY)
    ctx.fill()
    _ell(ctx, -14, cy - 12, 14, 6)           # điểm sáng nhỏ
    _c(ctx, (1, 1, 0.98), 0.85)
    ctx.fill()
    # bóng cạnh dưới-phải: dải tối đậm ôm mép thân
    _ell(ctx, 6, cy + 10, 46, 22)
    _ell(ctx, 2, cy - 2, 34, 17)
    ctx.set_fill_rule(0)
    _c(ctx, shade(BODY, 0.55), 0.35)
    ctx.fill()
    ctx.restore()
    # rim sáng trên-trái (cạnh nhận nắng)
    ctx.save()
    ctx.translate(0, cy)
    ctx.scale(41, 23)
    ctx.arc(0, 0, 1, math.pi * 1.08, math.pi * 1.45)
    ctx.restore()
    ctx.set_line_width(2.2)
    _c(ctx, RIM, 0.9)
    ctx.stroke()
    # gợn lông ở vùng tối dưới bụng
    ctx.set_line_width(1.2)
    _c(ctx, shade(BODY, 0.86))
    for i in range(3):
        x = -18 + i * 12
        ctx.move_to(x, cy + 12)
        ctx.curve_to(x + 3, cy + 15, x + 6, cy + 15, x + 8, cy + 12)
        ctx.stroke()


def _wing_shape(p):
    top = _curve_pts(SHOULDER, (-14, -66), (-34, -56), (-50, -34), 10)
    bot = _curve_pts((-50, -34), (-34, -28), (-16, -26), (-2, -30), 8)
    return top + bot


def _wing_cast(ctx, p):
    """Bóng cánh đổ lên thân, lệch về phải-dưới, đậm hơn để đọc được."""
    ctx.save()
    _ell(ctx, 0, BODY_CY, 42, 24)
    ctx.clip()
    ctx.translate(6, 5)
    _poly(ctx, _rot_pts(_wing_shape(p), SHOULDER, p["wing"]), CAST, outline=False)
    ctx.restore()
    ctx.save()
    _ell(ctx, 0, BODY_CY, 42, 24)
    ctx.clip()
    ctx.translate(6, 5)
    _poly(ctx, _rot_pts(_wing_shape(p), SHOULDER, p["wing"]), (0.25, 0.20, 0.15), outline=False)
    ctx.restore()


def _wing(ctx, p):
    """Cánh: nền, lớp lông che sáng, lông bay tối, ba lông chính có khe tách."""
    R = lambda pts: _rot_pts(pts, SHOULDER, p["wing"])
    _poly(ctx, R(_wing_shape(p)), WING, lw=2)
    # lớp lông che (covert) sáng ở mép trên
    _poly(ctx, R([(-10, -52), (-30, -54), (-42, -44), (-30, -42), (-14, -44)]),
          mix(WING, (1, 1, 1), 0.55), outline=False)
    # lông bay (secondary) đổ bóng nhẹ
    _poly(ctx, R([(-14, -38), (-34, -38), (-42, -34), (-30, -30), (-12, -30)]),
          shade(WING, 0.88), lw=1.2)
    # khe giữa các lông bay
    ctx.set_line_width(1)
    _c(ctx, (0.55, 0.52, 0.48))
    for a, b in (((-16, -36), (-32, -36)), ((-18, -33), (-34, -31)), ((-20, -30), (-30, -29))):
        pa = R([a, b])
        ctx.move_to(*pa[0]); ctx.line_to(*pa[1]); ctx.stroke()
    # lông chính: bốn chiếc nhọn ở mép sau, mút sẫm
    for f in ([(-34, -40), (-58, -34), (-49, -29), (-32, -33)],
              [(-30, -36), (-52, -30), (-43, -24), (-27, -29)],
              [(-26, -33), (-44, -27), (-38, -22), (-24, -27)],
              [(-22, -31), (-36, -25), (-31, -20), (-19, -25)]):
        _poly(ctx, R(f), TIP, lw=1.2)


def _neck_head(ctx, kit, p):
    hx = 58 + p["hdx"]
    hy = -110 + p["hdy"]
    p0, c1 = (24, -56), (40, -76 + p["neck"])
    c2, p3 = (hx - 10, hy + 26), (hx - 2, hy + 4)
    ctx.set_line_cap(1)
    ctx.move_to(*p0)
    ctx.curve_to(c1[0], c1[1], c2[0], c2[1], p3[0], p3[1])
    ctx.set_line_width(17)
    _c(ctx, OUTLINE)
    ctx.stroke_preserve()
    ctx.set_line_width(13)
    _c(ctx, BODY)
    ctx.stroke()
    # mảng tối phía phải cổ (ánh sáng từ trên-trái)
    ctx.move_to(p0[0] + 4, p0[1])
    ctx.curve_to(c1[0] + 4, c1[1], c2[0] + 4, c2[1], p3[0] + 4, p3[1])
    ctx.set_line_width(4)
    _c(ctx, shade(BODY, 0.78), 0.95)
    ctx.stroke()
    # rim sáng cạnh trái cổ
    ctx.move_to(p0[0] - 3, p0[1])
    ctx.curve_to(c1[0] - 3, c1[1], c2[0] - 3, c2[1], p3[0] - 3, p3[1])
    ctx.set_line_width(1.5)
    _c(ctx, RIM, 0.85)
    ctx.stroke()
    # dải lụa đỏ + nơ vàng (màu kit)
    red = hex2rgb(kit.get("mau_co", "#B71C1C"))
    gold = hex2rgb(kit.get("mau_vien", "#FFC107"))
    cp = _bez(p0, c1, c2, p3, 0.22)
    _seg(ctx, (cp[0] - 6, cp[1] + 1), (cp[0] + 6, cp[1] - 1), 5, red)
    _circle(ctx, cp[0] + 5, cp[1] + 3, 3, gold, lw=1.0)
    # đầu lớn hơn, có mặt sáng và bóng dưới cằm
    _circle(ctx, hx, hy, 11, BODY)
    _ell(ctx, hx - 3.5, hy - 4.5, 6, 3.5)
    _c(ctx, (1, 1, 0.98), 0.85)
    ctx.fill()
    _ell(ctx, hx + 3, hy + 6, 8, 4.5)
    _c(ctx, shade(BODY, 0.8), 0.6)
    ctx.fill()
    ob = p["beak"]
    _poly(ctx, [(hx + 8, hy - 3), (hx + 24, hy + 1), (hx + 8, hy + 2)], ORANGE, lw=1.2)
    _poly(ctx, [(hx + 8, hy + 2), (hx + 22, hy + 4 + ob), (hx + 8, hy + 5)],
          shade(ORANGE, 0.85), lw=1.2)
    if p["closed"]:
        _seg(ctx, (hx + 1, hy - 2), (hx + 5, hy - 2), 1.4, EYE, outline=False)
    else:
        _circle(ctx, hx + 3.5, hy - 2.5, 2.1, EYE, outline=False)
        _circle(ctx, hx + 4.2, hy - 3.2, 0.6, (1, 1, 1), outline=False)
    # lông mày nhỏ để đọc biểu cảm
    if not p["closed"]:
        _seg(ctx, (hx + 1, hy - 6), (hx + 5, hy - 5), 1.1, EYE, outline=False)


# ---------------------------------------------------------------- vẽ chính
def draw(ctx, kit, anim="walk", ph=0.0, rider=None):
    """Gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
    anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
    rider: hàm vẽ người cưỡi hoặc None (gọi rider(ctx) sau khi dịch tới chỗ ngồi)."""
    ph = ph % 1.0
    p = _pose(anim, ph)
    ctx.save()
    _shadow(ctx, p)
    ctx.translate(0, -p["lift"])
    ctx.rotate(math.radians(p["rot"]))
    _legs(ctx, p, ph)
    ctx.save()
    ctx.translate(0, -p["bob"] - HIP_Y)
    ctx.rotate(math.radians(p["tilt"]))
    ctx.translate(0, HIP_Y)
    _tail(ctx)
    _body(ctx)
    _wing_cast(ctx, p)
    _wing(ctx, p)
    _neck_head(ctx, kit, p)
    ctx.restore()
    if rider is not None and p["alive"]:
        ctx.save()
        ctx.translate(-8, -74 - p["bob"])
        rider(ctx)
        ctx.restore()
    ctx.restore()
