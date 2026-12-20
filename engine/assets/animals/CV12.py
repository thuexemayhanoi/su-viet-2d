# -*- coding: utf-8 -*-
"""CV12 - Quạ chiến trường (bird_crow), cutout 2D vẽ bằng cairo.
Gốc tọa độ = điểm chạm đất, mặt quay sang phải. 100 đơn vị = 1,8 m.
Nguồn sáng chính ở trên-trái: mảng sáng lệch trái-trên, mảng tối lệch phải-dưới,
viền sáng (rim) ở cạnh trên-trái, bóng đổ lệch về phải và đậm ở tiếp xúc.
Quạ được phóng to (SCALE) để đọc được trong khung; kit chỉ giữ đúng giao diện chung."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

TAU = math.tau
META = {"id": "CV12", "ten": "Quạ chiến trường", "height_m": 0.5}

BLACK = (0.14, 0.13, 0.16)
SHEEN = (0.30, 0.29, 0.46)
RIM = (0.78, 0.76, 0.95)
BEAK = (0.36, 0.31, 0.22)
LEG = (0.40, 0.30, 0.20)
TOE = (0.22, 0.18, 0.14)
EYE = (0.98, 0.82, 0.22)
SCALE = 2.1
BODY_C = (-2.0, -19.0)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _cr_path(ctx, pts, dx=0.0, dy=0.0):
    n = len(pts)
    P = [(x + dx, y + dy) for x, y in pts]
    ctx.move_to(*P[0])
    for i in range(n):
        p0, p1, p2, p3 = P[(i - 1) % n], P[i], P[(i + 1) % n], P[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        ctx.curve_to(c1[0], c1[1], c2[0], c2[1], p2[0], p2[1])
    ctx.close_path()


def _lit(ctx, pts, base, lw=1.0):
    """Mảng cắt giấy: tối lệch phải-dưới, sáng lệch trái-trên, rim sáng, viền nâu."""
    _cr_path(ctx, pts, 1.0, 1.1)
    _c(ctx, shade(base, 0.45)); ctx.fill()
    _cr_path(ctx, pts, -0.6, -0.7)
    _c(ctx, base); ctx.fill()
    _cr_path(ctx, pts, -0.35, -0.45)
    ctx.set_line_width(0.8); _c(ctx, RIM, 0.65); ctx.stroke()
    _cr_path(ctx, pts)
    ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _feather(ctx, root, ang, L, w, col, lw=1.0):
    a = math.radians(ang)
    u = (math.cos(a), math.sin(a))
    n = (-u[1], u[0])

    def P(t, o):
        return (root[0] + u[0] * L * t + n[0] * o, root[1] + u[1] * L * t + n[1] * o)

    pts = [P(0.0, w * 0.5), P(0.4, w * 0.85), P(0.8, w * 0.55), P(1.0, 0.0),
           P(0.78, -w * 0.6), P(0.35, -w * 0.9), P(0.0, -w * 0.5)]
    _lit(ctx, pts, col, lw)
    _seg(ctx, P(0.08, 0), P(0.85, 0), 0.5, mix(col, RIM, 0.5), outline=False)


def _wing(ctx, root, wing_deg):
    """Cánh: lông bay gọn xếp tầng (xòe thêm khi nâng cánh), lông phủ lớn có vảy, vệt sheen."""
    up = max(0.0, min(1.0, (wing_deg - 170.0) / 70.0))
    spread = 4.5 + 7.0 * up
    for i in range(6):
        k = i - 2.5
        ang = wing_deg + 6 + k * spread
        L = 33.0 - abs(k) * 2.0 + 4 * up
        col = BLACK if i % 2 else mix(BLACK, SHEEN, 0.3)
        _feather(ctx, (root[0] + i * 0.3, root[1] + i * 0.25), ang, L, 6.0, col)
    a = math.radians(wing_deg + 4)
    u = (math.cos(a), math.sin(a)); n = (-u[1], u[0])
    cov = [(root[0] + u[0] * 24 * t + n[0] * 7.0, root[1] + u[1] * 24 * t + n[1] * 7.0) for t in (0.0, 0.4, 0.8, 1.0)]
    cov += [(root[0] + u[0] * 24 * t - n[0] * 4.0, root[1] + u[1] * 24 * t - n[1] * 4.0) for t in (1.0, 0.6, 0.0)]
    _lit(ctx, cov, mix(BLACK, SHEEN, 0.55), 1.1)
    for off in (4.0, 1.5, -1.0):
        s0 = (root[0] + u[0] * 4 + n[0] * off, root[1] + u[1] * 4 + n[1] * off)
        s1 = (root[0] + u[0] * 21 + n[0] * off, root[1] + u[1] * 21 + n[1] * off)
        _seg(ctx, s0, s1, 0.8, RIM, outline=False)


def _leg(ctx, hip, foot, col):
    knee = ((hip[0] + foot[0]) / 2 - 1.5, (hip[1] + foot[1]) / 2 - 0.8)
    fx, fy = foot
    if fy > -1.5:   # bóng tiếp xúc dưới bàn chân
        ctx.save(); ctx.translate(fx + 2.5, 0.4); ctx.scale(7.0, 1.3); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _c(ctx, (0.03, 0.02, 0.02), 0.5); ctx.fill()
    _seg(ctx, hip, knee, 4.0, col)
    _seg(ctx, knee, foot, 3.0, col)
    for dx, dy in ((7.0, 0.8), (5.0, 1.8), (-4.0, 1.0), (1.5, -0.4)):
        _seg(ctx, (fx, fy - 0.3), (fx + dx, fy + dy), 1.8, TOE)


def _legs(anim, ph):
    hipF, hipN = (-4.0, -14.0), (1.0, -14.0)
    if anim in ("walk", "run"):
        amp = 7.0 if anim == "walk" else 12.0
        lift = 5.0 if anim == "walk" else 11.0
        out = []
        for hip, off in ((hipF, 0.5), (hipN, 0.0)):
            a = math.sin(TAU * ph + off * TAU)
            c = math.cos(TAU * ph + off * TAU)
            out.append((hip, (hip[0] + 2.0 + amp * a, -lift * max(0.0, c))))
        return out
    if anim == "attack":
        return [(hipF, (-9.0, 0.0)), (hipN, (6.0, 0.0))]
    if anim == "idle":
        s = math.sin(TAU * ph)
        return [(hipF, (-1.5, 0.0)), (hipN, (2.0 + 0.3 * s, 0.0))]
    if anim == "die":
        t = min(1.0, ph)
        return [(hipF, (-3.0 - 7.0 * t, -2.0 * t)), (hipN, (2.0 - 4.0 * t, -1.0 * t))]
    return [(hipF, (-10.0, -1.0)), (hipN, (-2.0, -1.0))]


def _pose(anim, ph):
    s = math.sin(TAU * ph)
    p = dict(hop=0.0, tilt=-14.0, head=(0.0, 0.0), beak=0.0, wing=168.0,
             tail=0.0, dx=0.0, rot=0.0, eyes=1.0, breathe=0.0, brow=0.0)
    if anim == "idle":
        peck = math.sin(math.pi * (ph - 0.55) / 0.25) if 0.55 < ph < 0.8 else 0.0
        peck = max(0.0, peck)
        p["head"] = (5.0 * peck + 1.5 * math.sin(TAU * ph * 2), 12.0 * peck + 1.2 * s)
        p["tilt"] = -14.0 + 18.0 * peck
        p["tail"] = 6.0 * math.sin(TAU * ph)
        p["eyes"] = 0.0 if 0.10 < ph < 0.16 else 1.0
        p["wing"] = 168 + 7 * s + (14 if 0.0 < ph < 0.3 else 0)
        p["beak"] = 0.8 if 0.2 < ph < 0.45 else 0.0
        p["head"] = (p["head"][0] + (2.0 if p["beak"] else 0), p["head"][1] - (2.5 if p["beak"] else 0))
        p["breathe"] = 1.0 * s
    elif anim == "walk":
        p["hop"] = 2.6 * abs(math.sin(TAU * ph * 2))
        p["head"] = (4.0 * math.cos(TAU * ph * 2), -2.0 * abs(s))
        p["tail"] = 6.0 * s
        p["wing"] = 168 + 14 * s
        p["dx"] = 1.2 * s
        p["tilt"] = -18.0 + 3 * math.cos(TAU * ph * 2)
        p["breathe"] = 0.8 * math.cos(TAU * ph * 2)
    elif anim == "run":
        p["hop"] = 7.0 * abs(s)
        p["head"] = (4.5, 2.5 * s)
        p["tilt"] = -28.0
        p["wing"] = 195 + 55 * s
        p["tail"] = -5.0 + 3 * s
        p["dx"] = 2.0 * s
        p["beak"] = 0.4
        p["brow"] = 1.0
    elif anim == "attack":
        k = min(1.0, ph / 0.5)
        p["wing"] = 160 + 80 * math.sin(math.pi * k)
        lunge = max(0.0, 10.0 * math.sin(math.pi * (ph - 0.2) / 0.4)) if 0.2 < ph < 0.6 else 0.0
        p["head"] = (lunge, -lunge * 0.3)
        p["beak"] = 1.0 if 0.25 < ph < 0.6 else 0.0
        p["tilt"] = -14.0 - 1.5 * lunge
        p["dx"] = 3.5 * lunge / 10.0
        p["tail"] = 9.0 * lunge / 10.0
        p["brow"] = 1.0
    elif anim == "die":
        t = min(1.0, ph)
        p["rot"] = 88.0 * t
        p["wing"] = 165 + 70 * math.sin(TAU * ph * 3) * (1 - t) + 25 * t
        p["eyes"] = 1.0 if ph < 0.5 else 0.0
        p["tilt"] = -14.0 + 8.0 * t
    elif anim == "dead":
        p["rot"] = 88.0
        p["wing"] = 200 + 2.0 * s
        p["eyes"] = 0.0
        p["tilt"] = -6.0
    return p


def _body_pts(breathe):
    b = breathe
    return [(-17, -20), (-10, -30), (0, -35 + b), (9, -36 + b), (15, -29), (18, -19 + b),
            (13, -9), (0, -6), (-11, -9)]


def _shadow(ctx, hop):
    sc = max(0.45, 1.0 - hop / 10.0)
    ctx.save(); ctx.translate(7.0, 0.6); ctx.scale(28.0 * sc, 4.6 * sc); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, (0.05, 0.04, 0.03), 0.30 * sc); ctx.fill()
    ctx.save(); ctx.translate(1.5, 0.3); ctx.scale(12.0 * sc, 2.2 * sc); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, (0.03, 0.02, 0.02), 0.55 * sc); ctx.fill()


def draw(ctx, kit, anim="walk", ph=0.0, rider=None):
    """anim: idle | walk | run | attack | die | dead ; ph: pha 0..1."""
    ph = ph % 1.0
    p = _pose(anim, ph)
    ctx.save()
    ctx.scale(SCALE, SCALE)

    _shadow(ctx, p["hop"])

    ctx.translate(p["dx"], -p["hop"])
    k = p["rot"] / 88.0
    ctx.translate(BODY_C[0], BODY_C[1] + 13.0 * k)
    ctx.rotate(math.radians(p["rot"]))
    ctx.translate(-BODY_C[0], -BODY_C[1])

    legs = _legs(anim, ph)
    _leg(ctx, legs[0][0], legs[0][1], shade(LEG, 0.7))
    _leg(ctx, legs[1][0], legs[1][1], LEG)

    ctx.save()
    ctx.translate(BODY_C[0], BODY_C[1])
    ctx.rotate(math.radians(p["tilt"]))
    ctx.translate(-BODY_C[0], -BODY_C[1])

    tl = p["tail"]
    for ang, col in ((156 + tl, shade(BLACK, 0.8)), (166 + tl, mix(BLACK, SHEEN, 0.25)), (176 + tl, BLACK)):
        _feather(ctx, (-13.0, -15.0), ang, 23.0, 5.0, col)

    _lit(ctx, _body_pts(p["breathe"]), BLACK, 1.2)
    # mảng tối đổ khối phía bụng dưới-phải
    _cr_path(ctx, [(4, -8), (13, -11), (17, -19), (12, -8), (3, -6)])
    _c(ctx, (0.03, 0.03, 0.05), 0.45); ctx.fill()
    # lông đùi (chân gắn vào thân)
    _lit(ctx, [(-8, -17), (2, -18), (5, -12), (-1, -8), (-8, -10)], shade(BLACK, 0.9), 1.0)
    # mảng ngực sáng
    _lit(ctx, [(5, -18), (12, -21), (15, -15), (10, -10), (3, -11)], mix(BLACK, SHEEN, 0.35), 1.0)

    hx = 13.0 + p["head"][0]
    hy = -33.0 + p["head"][1] + p["breathe"]
    # cổ nối đầu và thân
    _lit(ctx, [(hx - 8, hy + 1), (hx + 4, hy + 2), (hx + 8, hy + 8), (10, -25), (0, -27), (-3, -31)],
         BLACK, 1.1)

    _wing(ctx, (1.5, -24.0), p["wing"])

    head_pts = [(hx + 7.8 * math.cos(TAU * i / 9), hy + 7.4 * math.sin(TAU * i / 9)) for i in range(9)]
    _lit(ctx, head_pts, BLACK, 1.2)

    b = p["beak"]
    bx = hx + 6.5
    _lit(ctx, [(bx - 1, hy - 3.6 - 0.8 * b), (bx + 6, hy - 2.8 - 1.8 * b), (bx + 14, hy + 0.2 - 2.4 * b),
               (bx + 5, hy + 0.8 - 0.5 * b), (bx - 1, hy + 1.2)], BEAK, 1.1)
    _lit(ctx, [(bx - 1, hy + 0.8), (bx + 5, hy + 1.3 + 4.0 * b), (bx + 11, hy + 2.6 + 5.5 * b),
               (bx + 10, hy + 4.4 + 5.5 * b), (bx + 3, hy + 4.2 + 2.0 * b), (bx - 1, hy + 3.6)],
         shade(BEAK, 0.8), 1.0)
    if b > 0.3:  # lưỡi đỏ khi há mỏ
        _poly(ctx, [(bx + 0.5, hy + 1.0), (bx + 6, hy + 1.8 + 2.0 * b), (bx + 1, hy + 3.0 + 1.5 * b)],
              (0.65, 0.18, 0.18), outline=False)
    _circle(ctx, bx + 1.6, hy - 1.8, 0.6, OUTLINE, outline=False)

    ex, ey = hx + 3.6, hy - 2.2
    if p["eyes"] > 0.5:
        _circle(ctx, ex, ey, 2.8, EYE, lw=0.9)
        _circle(ctx, ex + 0.6, ey + 0.2, 1.4, (0.05, 0.04, 0.03), outline=False)
        _circle(ctx, ex - 0.6, ey - 0.9, 0.5, (1.0, 0.97, 0.85), outline=False)
        if p["brow"] > 0:
            _seg(ctx, (ex - 3.2, ey - 4.0), (ex + 3.2, ey - 1.8), 1.6, OUTLINE, outline=False)
        else:
            _seg(ctx, (ex - 3.0, ey - 3.2), (ex + 3.0, ey - 3.6), 1.1, OUTLINE, outline=False)
    else:
        _seg(ctx, (ex - 2.4, ey), (ex + 2.4, ey), 1.1, OUTLINE, outline=False)

    if rider is not None:
        ctx.save()
        ctx.translate(-4.0, -29.0)
        rider(ctx)
        ctx.restore()

    ctx.restore()
    ctx.restore()
