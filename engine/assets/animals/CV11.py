# -*- coding: utf-8 -*-
"""CV11 - Cò, vạc: kiểu cắt giấy 2D bằng cairo.

Gốc tọa độ = điểm chạm đất, quay mặt sang phải. 100 đơn vị = 1,8 m; cò cao ~80 đơn vị.
anim: idle | walk | run | attack | die | dead ; ph trong [0, 1).
Ánh sáng: nguồn chính phía trên-trái; mặt tối ở dưới-phải; bóng đổ lệch phải, nhạt khi cao.
"""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "CV11", "ten": "Cò, vạc", "height_m": 1.0}

TAU = math.tau
BODY = (0.95, 0.94, 0.90)
BODY_LIGHT = (0.99, 0.985, 0.97)
BODY_DARK = (0.68, 0.67, 0.64)
BODY_SHADE = (0.50, 0.49, 0.47)
LEG = (0.18, 0.16, 0.15)
LEG_FAR = (0.32, 0.30, 0.29)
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
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        a, b, c, d = u * u * u, 3 * u * u * t, 3 * u * t * t, t * t * t
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0],
                    a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def _shadow(ctx, alt, rx0, ry0, contact=False, dx=0.0):
    k = 1.0 / (1.0 + alt / 150.0)
    cx = alt * 0.2 + dx
    _ellipse(ctx, cx, 0, rx0 * k * 1.3, ry0 * k * 1.3, SHADOW, a=0.14 * k + 0.04, outline=False)
    _ellipse(ctx, cx * 0.5, 0, rx0 * k * 0.9, ry0 * k * 0.9, SHADOW, a=0.28 * k + 0.04, outline=False)
    if contact:
        _ellipse(ctx, 1.5, 0, rx0 * 0.45, ry0 * 0.5, SHADOW, a=0.45, outline=False)


def _body(ctx, cx, cy, rot):
    """Thân đổ khối: đuôi, lớp tối lệch xuống-phải, chuyển sắc sáng trên-trái, dải bụng, điểm sáng lưng."""
    cr, sr = math.cos(rot), math.sin(rot)

    def R(x, y):
        return (cx + x * cr - y * sr, cy + x * sr + y * cr)
    # đuôi ngắn
    _poly(ctx, [R(-12, -3), R(-30, 1), R(-28, 5), R(-12, 6)], BODY_DARK, lw=1.5)
    _seg(ctx, R(-14, 1.5), R(-27, 3), 0.9, BODY_SHADE, outline=False)
    _ellipse(ctx, cx + 1.6, cy + 1.6, 18.6, 9.0, BODY_SHADE, outline=False, rot=rot)
    g = cairo.LinearGradient(cx - 9, cy - 9, cx + 9, cy + 9)
    g.add_color_stop_rgb(0, *BODY_LIGHT)
    g.add_color_stop_rgb(0.5, *BODY)
    g.add_color_stop_rgb(1, *BODY_DARK)
    ctx.save()
    ctx.translate(cx - 1.2, cy - 1.2)
    ctx.rotate(rot)
    ctx.scale(17.2, 7.9)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_line_width(1.6)
    _c(ctx, OUTLINE)
    ctx.stroke()
    _ellipse(ctx, cx - 4, cy - 3.8, 8.5, 2.3, BODY_LIGHT, outline=False, rot=rot)
    _seg(ctx, R(-8, 3.4), R(10, 3.2), 1.0, BODY_DARK, outline=False)


def _wing(ctx, root, sd, L, w, rgb):
    """Cánh lông xòe: sd là góc hướng (độ, y xuống). Mép sau có 4 đầu lông tròn."""
    a = math.radians(sd)
    d = (math.cos(a), math.sin(a))
    n = (-d[1], d[0])
    if n[1] > 0:
        n = (-n[0], -n[1])

    def P(x, y):
        return (root[0] + d[0] * x + n[0] * y, root[1] + d[1] * x + n[1] * y)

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
    edge = shade(rgb, 0.74)
    for i in range(4):
        tx = L * (0.98 - 0.19 * i)
        _seg(ctx, P(tx - 0.15 * L, -0.05 * w), P(tx - 0.01 * L, -w * (0.5 + 0.09 * i) + 0.5 * w),
             1.0, edge, outline=False)
    # lông phủ (covert) sáng hơn ở nửa gốc cánh
    cov = _bez((-0.1 * L, 0.65 * w), (0.2 * L, 1.1 * w), (0.45 * L, 0.95 * w), (0.58 * L, 0.5 * w), 6)
    cov += [(0.5 * L, 0.0), (0.05 * L, -0.05 * w)]
    _poly(ctx, [P(x, y) for x, y in cov], mix(rgb, BODY_LIGHT, 0.45), lw=1.0)
    _seg(ctx, P(0.12 * L, -0.12 * w), P(0.88 * L, -0.28 * w), 2.2, shade(rgb, 0.86), outline=False)
    _seg(ctx, P(0.25 * L, 0.74 * w), P(0.7 * L, 0.64 * w), 1.2, BODY_LIGHT, outline=False)


def _neck(ctx, base, head, bulge):
    bx, by = base
    hx, hy = head
    c1 = (bx + 12 + bulge * 18, by - 18)
    c2 = (hx - 10 - bulge * 8, hy + 14)
    center = _bez(base, c1, c2, head, 18)
    left, right = [], []
    last = len(center) - 1
    for i, (x, y) in enumerate(center):
        a = center[max(0, i - 1)]
        b = center[min(last, i + 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        L = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / L, tx / L
        t = i / last
        w = 5.6 - 3.0 * t
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    _poly(ctx, left + right[::-1], BODY, lw=1.5)
    for i in range(last // 4, last - 1):
        _seg(ctx, right[i], right[i + 1], 1.8, BODY_DARK, outline=False)
    for i in range(1, last // 2 + 2):
        _seg(ctx, left[i], left[i + 1], 1.0, BODY_LIGHT, outline=False)


def _head(ctx, H, beak_deg):
    p0 = (H[0] - 2, H[1] - 3)
    for dy in (0, 2.4):
        pts = _bez(p0, (H[0] - 8, H[1] - 6 + dy), (H[0] - 15, H[1] - 4 + dy), (H[0] - 23, H[1] - 1 + dy), 6)
        for i in range(len(pts) - 1):
            _seg(ctx, pts[i], pts[i + 1], 2.0, PLUME, outline=False)
    _circle(ctx, H[0], H[1], 6.2, BODY, lw=1.6)
    _circle(ctx, H[0] + 2.5, H[1] + 3, 3.5, BODY_DARK, outline=False)
    _circle(ctx, H[0] - 2, H[1] - 3, 1.8, BODY_LIGHT, outline=False)
    a = math.radians(beak_deg)
    d = (math.cos(a), math.sin(a))
    n = (-d[1], d[0])
    b0 = (H[0] + 3, H[1] - 0.5)
    tip = (b0[0] + d[0] * 22, b0[1] + d[1] * 22)
    _poly(ctx, [(b0[0] + n[0] * 2.8, b0[1] + n[1] * 2.8), (b0[0] - n[0] * 1.6, b0[1] - n[1] * 1.6), tip],
          BEAK, lw=1.2)
    _seg(ctx, (b0[0] + n[0] * 2.2, b0[1] + n[1] * 2.2), (tip[0] - d[0] * 3, tip[1] - d[1] * 3 + 0.3),
         0.9, shade(BEAK, 0.7), outline=False)
    ex, ey = H[0] + 1.9, H[1] - 1.6
    _circle(ctx, ex, ey, 2.5, (0.10, 0.08, 0.06), outline=False)
    _circle(ctx, ex, ey, 1.8, EYE, outline=False)
    _circle(ctx, ex + 0.3, ey + 0.2, 0.9, (0.05, 0.03, 0.02), outline=False)
    _circle(ctx, ex - 0.5, ey - 0.6, 0.3, (1, 1, 0.95), outline=False)


def _leg(ctx, hip, knee, foot, col, toes=True, tdir=1.0, thin=1.0):
    _seg(ctx, hip, knee, 2.8 * thin, col)
    _seg(ctx, knee, foot, 2.3 * thin, col)
    _seg(ctx, (hip[0] - 0.7, hip[1]), (knee[0] - 0.7, knee[1]), 0.7, mix(col, (1, 1, 1), 0.3), outline=False)
    _circle(ctx, knee[0], knee[1], 1.9 * thin, col, lw=1.0)
    if toes:
        _seg(ctx, foot, (foot[0] + 7 * tdir, foot[1] + 0.8), 1.6, col)
        _seg(ctx, foot, (foot[0] + 4 * tdir, foot[1] - 1.5), 1.3, col, outline=False)
        _seg(ctx, foot, (foot[0] - 3 * tdir, foot[1] + 0.6), 1.3, col, outline=False)


def _draw_flight(ctx, anim, ph, rider):
    run = anim == "run"
    k = 2 if run else 1
    f = math.sin(TAU * ph * k)
    g = math.sin(TAU * ph * k - 0.9)
    alt = 92 + (6 if run else 4) * math.sin(TAU * ph * k + 1.2)
    amp = 44 if run else 40
    sd_n = 242 + amp * f
    sd_f = 242 + amp * g
    head_y = -9 + 1.5 * f
    _shadow(ctx, alt, 30, 6, dx=-6 * f)
    ctx.save()
    ctx.translate(0, -alt)
    ctx.rotate(math.radians(-4 + 4 * f))
    _wing(ctx, (-2, -3), sd_f, 50, 11, mix(BODY_DARK, BODY, 0.35))
    # chân duỗi thẳng ra sau, hơi chúc xuống khi cánh đập xuống
    _leg(ctx, (-14, 3), (-28, 5 + 1.5 * f), (-46, 6 + 2 * f), LEG_FAR, tdir=-0.5, thin=0.8)
    # cổ co chữ S khi bay
    _neck(ctx, (12, -2), (29, head_y), -0.35)
    _body(ctx, -2, 0, math.radians(-6))
    _leg(ctx, (-10, 4), (-25, 8 - 1.5 * f), (-43, 9 - 2 * f), LEG, tdir=-0.5, thin=0.8)
    _wing(ctx, (-2, -3), sd_n, 58, 13, BODY)
    _head(ctx, (29, head_y), -6)
    if callable(rider):
        ctx.save()
        ctx.translate(-4, -12)
        rider(ctx)
        ctx.restore()
    ctx.restore()


def _lean(ctx, deg):
    ctx.translate(0, -40)
    ctx.rotate(math.radians(deg))
    ctx.translate(0, 40)


def _draw_ground(ctx, anim, ph, rider):
    s = math.sin(TAU * ph)
    s2 = math.sin(TAU * ph * 2)
    f = 0.0
    rot = 0.0
    lean = 0.0
    breath = 0.8 * s
    head = (23 + 2.0 * s2, -78 + 1.2 * s)
    beak = 24.0 + 4 * s2
    neckb = -0.9
    sd_n, sd_f = 188.0 + 2 * s, 184.0 + 2 * s
    lunge = 0.0
    if anim == "attack":
        k = math.sin(math.pi * min(1.0, ph / 0.6)) if ph < 0.6 else 0.0
        lunge = k
        lean = 14 * k
        head = (23 + 30 * k, -78 + 42 * k)
        beak = 24 + 24 * k
        neckb = -0.9 + 0.9 * k
        sd_n = 188 - 24 * k
        sd_f = 184 - 18 * k
        breath = 0
    elif anim == "die":
        f = min(1.0, ph * 1.2)
        rot = 90 * f
        sd_n = 188 + 20 * f
        sd_f = 184 + 20 * f
        head = (23 - 6 * f, -78 + 38 * f)
    elif anim == "dead":
        f = 1.0
        rot = 90.0
        sd_n, sd_f = 170.0, 160.0
        head = (17, -40)
        beak = 10.0
        neckb = -0.3
        breath = 0
    dy = 22 * f
    _shadow(ctx, 0, 24, 4.5, contact=(f < 0.5), dx=4 * lunge)
    ctx.save()
    ctx.translate(0, dy)
    ctx.translate(-2, -36)
    ctx.rotate(math.radians(rot))
    ctx.translate(2, 36)
    ctx.translate(0, breath)
    ctx.save()
    _lean(ctx, lean)
    _wing(ctx, (-4, -44), sd_f, 34, 10, BODY_DARK)
    ctx.restore()
    st = 3.0 * lunge
    ctx.save()
    ctx.translate(0, -breath)
    _leg(ctx, (-4, -38), (-9, -20), (-8 - st, 0), LEG_FAR)
    _leg(ctx, (0, -38), (3, -19), (6 + st, 0), LEG)
    ctx.restore()
    ctx.save()
    _lean(ctx, lean)
    _neck(ctx, (9, -47), head, neckb)
    _body(ctx, -2, -44, math.radians(-10))
    _wing(ctx, (-4, -48), sd_n, 34, 10, BODY)
    _head(ctx, head, beak)
    if callable(rider) and anim not in ("die", "dead"):
        ctx.save()
        ctx.translate(-4, -54)
        rider(ctx)
        ctx.restore()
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
