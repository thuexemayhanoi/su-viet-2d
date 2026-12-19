# -*- coding: utf-8 -*-
"""CV11 - Cò, vạc: kiểu cắt giấy 2D bằng cairo.

Gốc tọa độ = điểm chạm đất, quay mặt sang phải. 100 đơn vị = 1,8 m; cò cao ~55 đơn vị.
anim: idle | walk | run | attack | die | dead ; ph trong [0, 1).
Ánh sáng: nguồn chính phía trên-trái; mặt tối ở dưới-phải; bóng đổ lệch phải, nhạt khi cao.
"""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "CV11", "ten": "Cò, vạc", "height_m": 1.0}

TAU = math.tau
BODY = (0.95, 0.94, 0.90)
BODY_LIGHT = (0.99, 0.985, 0.97)
BODY_DARK = (0.66, 0.65, 0.62)
BODY_SHADE = (0.50, 0.49, 0.47)
LEG = (0.18, 0.16, 0.15)
LEG_FAR = (0.30, 0.28, 0.27)
BEAK = (0.92, 0.72, 0.22)
EYE = (0.96, 0.86, 0.40)
PLUME = (0.30, 0.30, 0.33)
SHADOW = (0.05, 0.04, 0.03)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ellipse(ctx, x, y, rx, ry, rgb, a=1.0, outline=True, lw=1.6, rot=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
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


def _bez(p0, p1, p2, p3, n):
    """Lấy mẫu đường cubic bezier, trả về n+1 điểm."""
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        a, b, c, d = u * u * u, 3 * u * u * t, 3 * u * t * t, t * t * t
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0],
                    a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def _shadow(ctx, alt, rx0, ry0, contact=False):
    """Bóng đổ lệch phải theo độ cao. Khi đứng (contact) có thêm bóng tiếp xúc đậm dưới chân."""
    k = 1.0 / (1.0 + alt / 130.0)
    cx = alt * 0.22
    _ellipse(ctx, cx, 0, rx0 * k * 1.2, ry0 * k * 1.2, SHADOW, a=0.12 * k, outline=False)
    _ellipse(ctx, cx * 0.5, 0, rx0 * k * 0.85, ry0 * k * 0.85, SHADOW, a=0.26 * k, outline=False)
    if contact:
        _ellipse(ctx, 1.5, 0, rx0 * 0.45, ry0 * 0.5, SHADOW, a=0.45, outline=False)


def _body(ctx, cx, cy, rot):
    """Thân đổ khối: lớp tối lệch xuống-phải, lớp sáng lệch lên-trái, dải bụng và điểm sáng lưng."""
    _ellipse(ctx, cx + 1.6, cy + 1.4, 18.6, 9.0, BODY_SHADE, outline=False, rot=rot)
    _ellipse(ctx, cx, cy, 18.4, 9.0, BODY_DARK, outline=False, rot=rot)
    _ellipse(ctx, cx - 1.2, cy - 1.2, 17.0, 7.8, BODY, rot=rot, lw=1.6)
    _ellipse(ctx, cx - 3.5, cy - 3.6, 9.0, 2.6, BODY_LIGHT, outline=False, rot=rot)
    _seg(ctx, (cx - 9, cy + 2.6), (cx + 9, cy + 2.6), 1.0, shade(BODY_DARK, 0.95), outline=False)


def _wing(ctx, root, sd, L, w, rgb):
    """Cánh lông xòe: sd là góc hướng (độ, y xuống). Mép trước ở phía trên;
    mép sau có 4 đầu lông tròn, notch nông để đọc như lông vũ."""
    a = math.radians(sd)
    d = (math.cos(a), math.sin(a))
    n = (-d[1], d[0])
    if n[1] > 0:
        n = (-n[0], -n[1])

    def P(x, y):
        return (root[0] + d[0] * x + n[0] * y, root[1] + d[1] * x + n[1] * y)

    # lề trước: cong từ gốc (lồng vào thân) tới đầu cánh
    lead = _bez((-0.15 * L, 0.7 * w), (0.35 * L, 1.25 * w), (0.75 * L, 0.85 * w), (L, 0.15 * w), 10)
    cur = (L, 0.15 * w)
    trail = []
    for i in range(4):
        tx = L * (0.98 - 0.19 * i)
        ty = -w * (0.55 + 0.09 * i)
        trail += _bez(cur, (cur[0] - 0.02 * L, ty * 0.7), (tx + 0.05 * L, ty), (tx, ty), 4)[1:]
        cur = (tx, ty)
        if i < 3:
            nx_, ny_ = tx - 0.1 * L, -w * 0.22
            trail += _bez(cur, (tx - 0.04 * L, ty * 0.4), (nx_ + 0.02 * L, ny_), (nx_, ny_), 3)[1:]
            cur = (nx_, ny_)
    trail.append((0.0, -0.25 * w))
    _poly(ctx, [P(x, y) for x, y in lead + trail], rgb, lw=1.5)
    edge = shade(rgb, 0.80)
    for i in range(1, 4):
        tx = L * (0.98 - 0.19 * i)
        _seg(ctx, P(tx - 0.16 * L, -0.05 * w), P(tx - 0.01 * L, -w * (0.5 + 0.09 * i) + 0.5 * w),
             0.9, edge, outline=False)
    _seg(ctx, P(0.25 * L, 0.45 * w), P(0.7 * L, 0.3 * w), 0.9, BODY_LIGHT, outline=False)


def _neck(ctx, base, head, bulge):
    """Cổ cong S, dày ở gốc (~5) thon về đầu (~2.4); nửa phải tối để có khối."""
    bx, by = base
    hx, hy = head
    c1 = (bx + 12 + bulge * 18, by - 18)
    c2 = (hx - 10 - bulge * 8, hy + 14)
    center = _bez(base, c1, c2, head, 14)
    left, right = [], []
    last = len(center) - 1
    for i, (x, y) in enumerate(center):
        a = center[max(0, i - 1)]
        b = center[min(last, i + 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        L = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / L, tx / L
        t = i / last
        w = 5.0 - 2.6 * t
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    _poly(ctx, left + right[::-1], BODY, lw=1.5)
    shadow_side = [(x - 0.5 * 0, y) for x, y in right[len(right) // 3:]]
    _seg(ctx, right[len(right) // 3], right[-2], 1.6, BODY_DARK, outline=False)


def _head(ctx, H, beak_deg):
    # lông mào: hai sợi cong ra phía sau
    p0 = (H[0] - 2, H[1] - 3)
    for dy in (0, 2.4):
        pts = _bez(p0, (H[0] - 8, H[1] - 6 + dy), (H[0] - 15, H[1] - 4 + dy), (H[0] - 22, H[1] - 1 + dy), 6)
        for i in range(len(pts) - 1):
            _seg(ctx, pts[i], pts[i + 1], 2.0, PLUME, outline=False)
    _circle(ctx, H[0], H[1], 6.0, BODY, lw=1.6)
    _circle(ctx, H[0] + 2.5, H[1] + 3, 3.5, BODY_DARK, outline=False)
    a = math.radians(beak_deg)
    d = (math.cos(a), math.sin(a))
    n = (-d[1], d[0])
    b0 = (H[0] + 3, H[1] - 0.5)
    tip = (b0[0] + d[0] * 21, b0[1] + d[1] * 21)
    _poly(ctx, [(b0[0] + n[0] * 2.8, b0[1] + n[1] * 2.8), (b0[0] - n[0] * 1.6, b0[1] - n[1] * 1.6), tip],
          BEAK, lw=1.2)
    ex, ey = H[0] + 1.9, H[1] - 1.6
    _circle(ctx, ex, ey, 2.4, (0.10, 0.08, 0.06), outline=False)
    _circle(ctx, ex, ey, 1.7, EYE, outline=False)
    _circle(ctx, ex + 0.3, ey + 0.2, 0.9, (0.05, 0.03, 0.02), outline=False)
    _circle(ctx, ex - 0.5, ey - 0.6, 0.3, (1, 1, 0.95), outline=False)


def _leg(ctx, hip, knee, foot, col):
    _seg(ctx, hip, knee, 2.8, col)
    _seg(ctx, knee, foot, 2.4, col)
    _seg(ctx, (foot[0] - 2, foot[1]), (foot[0] + 4, foot[1]), 1.6, col, outline=False)


def _draw_flight(ctx, anim, ph, rider):
    run = anim == "run"
    f = math.sin(TAU * ph)
    alt = 92 + 5 * math.sin(TAU * ph * 2)
    amp = 44 if run else 26
    sd_n = 200 + amp * f
    sd_f = 200 + amp * math.sin(TAU * ph - 0.7)
    head_y = -14 + 1.5 * f
    _shadow(ctx, alt, 24, 5)
    ctx.save()
    ctx.translate(0, -alt)
    ctx.rotate(math.radians(-2 + 1.5 * f))
    _wing(ctx, (-2, -3), sd_f, 50, 11, BODY_DARK)
    # chân xa: gập gối về sau
    kn = (-24, 9 + 2 * f)
    _leg(ctx, (-12, 3), kn, (-40, 6 + 2 * f), LEG_FAR)
    _neck(ctx, (13, -3), (34, head_y), -0.12)
    _body(ctx, -2, 0, math.radians(-6))
    _leg(ctx, (-8, 4), (-16, 12 - 2 * f), (-30, 9 - 2 * f), LEG)
    _wing(ctx, (-2, -3), sd_n, 58, 13, BODY)
    _head(ctx, (34, head_y), -6)
    if callable(rider):
        ctx.save()
        ctx.translate(-4, -12)
        rider(ctx)
        ctx.restore()
    ctx.restore()


def _draw_ground(ctx, anim, ph, rider):
    s = math.sin(TAU * ph)
    f = 0.0
    rot = 0.0
    head = (15 + 1.0 * s, -54)
    beak = 25.0
    sd_n, sd_f = 188.0, 184.0
    lunge = 0.0
    if anim == "attack":
        k = math.sin(math.pi * min(1.0, ph / 0.6)) if ph < 0.6 else 0.0
        lunge = k
        head = (15 + 26 * k, -54 + 16 * k)
        beak = 25 + 10 * k
        sd_n = 188 - 24 * k
        sd_f = 184 - 18 * k
    elif anim == "die":
        f = min(1.0, ph * 1.2)
        rot = 90 * f
        sd_n = 188 + 20 * f
        sd_f = 184 + 20 * f
    elif anim == "dead":
        f = 1.0
        rot = 90.0
        sd_n, sd_f = 170.0, 160.0
        head = (22, -22)
        beak = 10.0
    dy = 22 * f
    _shadow(ctx, 0, 22, 4, contact=(f < 0.5))
    ctx.save()
    ctx.translate(0, dy)
    ctx.translate(-2, -36)
    ctx.rotate(math.radians(rot))
    ctx.translate(2, 36)
    _wing(ctx, (-4, -40), sd_f, 34, 10, BODY_DARK)
    _leg(ctx, (-3, -36), (-1, -19), (-1, 0), LEG_FAR)
    _leg(ctx, (-1, -36), (2, -18), (1, 0), LEG)
    _neck(ctx, (10, -42), head, -0.18 + 0.12 * lunge)
    _body(ctx, -2, -36, math.radians(-10))
    _wing(ctx, (-4, -40), sd_n, 34, 10, BODY)
    _head(ctx, head, beak)
    if callable(rider) and anim not in ("die", "dead"):
        ctx.save()
        ctx.translate(-4, -46)
        rider(ctx)
        ctx.restore()
    ctx.restore()


def draw(ctx, kit, anim="walk", ph=0.0, rider=None):
    """Gốc ở điểm chạm đất, quay mặt sang phải.
    anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
    rider: hàm vẽ người cưỡi (gọi sau khi translate tới chỗ ngồi) hoặc None."""
    ph = float(ph) % 1.0
    ctx.save()
    ctx.set_line_join(1)
    if anim in ("walk", "run"):
        _draw_flight(ctx, anim, ph, rider)
    else:
        _draw_ground(ctx, anim, ph, rider)
    ctx.restore()
