# -*- coding: utf-8 -*-
"""CV11 - Cò, vạc: con vật bay, kiểu cắt giấy 2D bằng cairo.

Gốc tọa độ = điểm chạm đất, quay mặt sang phải. 100 đơn vị = 1,8 m;
cò đứng cao khoảng 1 m (≈55 đơn vị).
anim:
  idle   : đứng lội nước, cổ đưa nhẹ
  walk   : bay lượn chậm (vỗ cánh thưa, biên độ nhỏ)
  run    : bay nhanh (vỗ cánh mạnh)
  attack : đứng, đâm mỏ về phía trước
  die    : ngã nghiêng xuống đất
  dead   : nằm nghiêng, cánh xòe trên đất
Ánh sáng: nguồn chính phía trên-trái; mặt tối ở phía dưới-phải;
bóng đổ lệch về phải và nhạt, nhỏ dần theo độ cao.
Kit không cần thiết cho loài này (màu lông tự nhiên), nhận vào để giữ đồng nhất API.
"""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "CV11", "ten": "Cò, vạc", "height_m": 1.0}

TAU = math.tau
BODY = (0.95, 0.94, 0.90)     # lông trắng xám
LEG = (0.18, 0.16, 0.15)      # chân đen sẫm
BEAK = (0.92, 0.72, 0.22)     # mỏ vàng cam
EYE = (0.96, 0.86, 0.40)      # mắt vàng
PLUME = (0.30, 0.30, 0.33)    # lông mào đen
SHADOW = (0.05, 0.04, 0.03)
SHADE_K = 0.80                # độ tối của mặt khuất sáng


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


def _shadow(ctx, alt, rx0, ry0):
    """Bóng đổ: lệch phải theo độ cao (nguồn sáng trên-trái), nhạt và nhỏ khi cao."""
    k = 1.0 / (1.0 + alt / 110.0)
    cx = alt * 0.25
    _ellipse(ctx, cx, 0, rx0 * k * 1.15, ry0 * k * 1.15, SHADOW, a=0.14 * k, outline=False)
    _ellipse(ctx, cx * 0.5, 0, rx0 * k * 0.8, ry0 * k * 0.8, SHADOW, a=0.30 * k, outline=False)


def _body(ctx, cx, cy, rot):
    """Thân hai lớp: mặt tối lệch xuống-phải, thân sáng lệch lên-trái, điểm sáng trên lưng."""
    _ellipse(ctx, cx + 1.5, cy + 1.6, 19, 9.2, shade(BODY, SHADE_K), outline=False, rot=rot)
    _ellipse(ctx, cx, cy, 18.5, 8.6, BODY, rot=rot)
    _ellipse(ctx, cx - 4, cy - 4, 9, 2.4, mix(BODY, (1, 1, 1), 0.6), outline=False, rot=rot)


def _wing(ctx, root, ang, L, w, rgb):
    """Cánh lông: ang đo từ phương ngang, dương là hướng lên. Mép trước ở phía trên,
    mép sau có các đầu lông xếp so le."""
    a = math.radians(ang)
    d = (math.cos(a), -math.sin(a))
    n = (d[1], -d[0])                     # n hướng lên (mép trước)

    def P(u, v):
        return (root[0] + d[0] * L * u + n[0] * w * v, root[1] + d[1] * L * u + n[1] * w * v)

    lead = [P(0.0, 0.9), P(0.5, 1.0), P(0.92, 0.5), P(1.0, 0.05)]
    trail = [P(0.80, -0.30), P(0.86, -0.42), P(0.62, -0.60), P(0.68, -0.74),
             P(0.32, -0.82), P(0.0, -0.6)]
    _poly(ctx, lead + trail, rgb, lw=1.5)
    edge = shade(rgb, 0.80)
    for u in (0.45, 0.66, 0.84):          # rãnh lông bay
        _seg(ctx, P(u, -0.5), P(u, 0.35), 1.0, edge, outline=False)


def _neck(ctx, base, head, bulge):
    """Cổ là một dải liền mạch (đa giác), tiết diện thu dần về phía đầu."""
    bx, by = base
    hx, hy = head
    mx, my = (bx + hx) / 2, (by + hy) / 2
    dx, dy = hx - bx, hy - by
    cx, cy = mx - dy * bulge, my + dx * bulge
    N = 8
    pts = []
    for i in range(N + 1):
        t = i / N
        u = 1 - t
        pts.append((u * u * bx + 2 * u * t * cx + t * t * hx,
                    u * u * by + 2 * u * t * cy + t * t * hy, t))
    left, right = [], []
    for i, (x, y, t) in enumerate(pts):
        a = pts[max(0, i - 1)]
        b = pts[min(N, i + 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        L = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / L, tx / L
        w = 3.6 - 1.4 * t
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    _poly(ctx, left + right[::-1], BODY, lw=1.5)
    _seg(ctx, left[1], left[-2], 0.8, shade(BODY, 0.82), outline=False)


def _head(ctx, H, beak_ang):
    # lông mào bay ra phía sau
    _seg(ctx, (H[0] - 3, H[1] - 2), (H[0] - 17, H[1] - 5), 2.0, PLUME, outline=False)
    _circle(ctx, H[0], H[1], 5.5, BODY)
    # mỏ dài, nhọn
    a = math.radians(beak_ang)
    d = (math.cos(a), math.sin(a))
    n = (-d[1], d[0])
    b0 = (H[0] + 3, H[1] - 1)
    tip = (b0[0] + d[0] * 19, b0[1] + d[1] * 19)
    _poly(ctx, [(b0[0] + n[0] * 2.2, b0[1] + n[1] * 2.2), (b0[0] - n[0] * 1.2, b0[1] - n[1] * 1.2), tip],
          BEAK, lw=1.2)
    # mắt: vòng mắt sẫm, lòng vàng, đồng tử và điểm sáng trên-trái
    ex, ey = H[0] + 1.8, H[1] - 1.5
    _circle(ctx, ex, ey, 2.2, (0.10, 0.08, 0.06), outline=False)
    _circle(ctx, ex, ey, 1.6, EYE, outline=False)
    _circle(ctx, ex + 0.3, ey + 0.2, 0.8, (0.05, 0.03, 0.02), outline=False)
    _circle(ctx, ex - 0.4, ey - 0.6, 0.3, (1, 1, 0.95), outline=False)


def _leg_pair(ctx, hip, knee, foot, col_far, col_near):
    # chân xa rồi chân gần, có khớp gối
    _seg(ctx, hip[0], knee[0], 2.6, col_far) if False else None
    _seg(ctx, (hip[0][0] + 1, hip[0][1]), knee[0], 2.6, col_far)
    _seg(ctx, knee[0], foot[0], 2.4, col_far)
    _seg(ctx, hip[1], knee[1], 2.6, col_near)
    _seg(ctx, knee[1], foot[1], 2.4, col_near)


def _draw_flight(ctx, anim, ph, rider):
    run = anim == "run"
    f = math.sin(TAU * ph)
    alt = 92 + 5 * math.sin(TAU * ph * 2)
    amp = 48 if run else 22
    ang_n = 10 + amp * f                                   # cánh gần
    ang_f = 10 + amp * math.sin(TAU * ph - 0.6)            # cánh xa lệch pha
    head_y = -14 + 1.5 * f
    _shadow(ctx, alt, 24, 5)

    ctx.save()
    ctx.translate(0, -alt)
    ctx.rotate(math.radians(-2 + 1.5 * f))
    _wing(ctx, (-3, -3), ang_f, 52, 12, shade(BODY, 0.80))     # cánh xa, tối hơn
    # chân duỗi ra phía sau, có khớp gối gập nhẹ
    _seg(ctx, (-12, 3), (-24, 6), 2.4, LEG)
    _seg(ctx, (-24, 6), (-40, 5), 2.2, LEG)
    # đuôi xòe
    _poly(ctx, [(-14, -2), (-32, -6), (-34, 0), (-14, 4)], shade(BODY, 0.9), lw=1.2)
    _neck(ctx, (13, -2), (34, head_y), -0.12)
    _body(ctx, -2, 0, math.radians(-6))
    _wing(ctx, (-3, -3), ang_n, 58, 14, BODY)                  # cánh gần
    _head(ctx, (34, head_y), -6)
    if callable(rider):
        ctx.save()
        ctx.translate(-4, -12)
        rider(ctx)
        ctx.restore()
    ctx.restore()


def _draw_ground(ctx, anim, ph, rider):
    s = math.sin(TAU * ph)
    k = 0.0
    f = 0.0
    rot = 0.0
    head = (15, -54 + 1.2 * s)
    beak = 25.0
    wing_n, wing_f = 195.0, 191.0          # cánh xếp, chúc về phía sau
    bulge = -0.18
    if anim == "attack":
        k = math.sin(math.pi * min(1.0, ph / 0.6)) if ph < 0.6 else 0.0
        head = (15 + 26 * k, -54 + 16 * k)
        beak = 25 + 8 * k
        wing_n = 195 - 30 * k
        wing_f = 191 - 26 * k
        bulge = -0.18 + 0.12 * k
    elif anim == "die":
        f = min(1.0, ph * 1.2)
        rot = 90 * f
        wing_n = 195 + 20 * f
        wing_f = 191 + 20 * f
    elif anim == "dead":
        f = 1.0
        rot = 90.0
        wing_n, wing_f = 160.0, 150.0
        head = (22, -22)
        beak = 10.0
    else:  # idle: đứng, cổ đưa nhẹ
        head = (15 + 1.0 * s, -54)
    dy = 22 * f

    _shadow(ctx, 0, 22, 4)

    ctx.save()
    ctx.translate(0, dy)
    ctx.translate(-2, -36)
    ctx.rotate(math.radians(rot))
    ctx.translate(2, 36)

    _wing(ctx, (-6, -40), wing_f, 34, 10, shade(BODY, 0.80))   # cánh xa
    # chân xa tối rồi chân gần, có khớp gối
    _leg_pair(ctx, ((-3, -36), (-1, -36)), ((2, -19), (3, -18)), ((-1, 0), (1, 0)),
              shade(LEG, 1.3), LEG)
    _seg(ctx, (-5, 0), (3, 0), 1.6, LEG, outline=False)        # ngón chân
    # đuôi
    _poly(ctx, [(-14, -40), (-26, -34), (-24, -30), (-13, -33)], shade(BODY, 0.9), lw=1.2)
    _neck(ctx, (10, -42), head, bulge)
    _body(ctx, -2, -36, math.radians(-10))
    _wing(ctx, (-6, -40), wing_n, 34, 10, BODY)                # cánh gần
    _head(ctx, head, beak)
    if callable(rider) and anim not in ("die", "dead"):
        ctx.save()
        ctx.translate(-4, -46)
        rider(ctx)
        ctx.restore()
    ctx.restore()


def draw(ctx, kit, anim="walk", ph=0.0, rider=None):
    """gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
    anim: idle | walk | run | attack | die | dead ; ph: pha 0..1. rider: hàm vẽ người cưỡi hoặc None
    (nếu có, gọi rider(ctx) sau khi translate tới chỗ ngồi)."""
    ph = float(ph) % 1.0
    ctx.save()
    ctx.set_line_join(1)
    if anim in ("walk", "run"):
        _draw_flight(ctx, anim, ph, rider)
    else:
        _draw_ground(ctx, anim, ph, rider)
    ctx.restore()
