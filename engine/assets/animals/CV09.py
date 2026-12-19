# -*- coding: utf-8 -*-
"""CV09 - Trâu (con vật, phe Dân), vẽ kiểu cắt giấy 2D bằng cairo.

Gốc tọa độ = điểm chạm đất, trâu quay mặt sang phải. 100 đơn vị = 1,8 m.
Ánh sáng: nguồn chính trên-trái. Viền sáng ở cạnh trên-trái, mặt dưới và
bụng tối, bóng đổ lệch về phía phải dưới chân.
Chỉ dùng math và cairo (qua engine.rig)."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "CV09", "ten": "Trâu", "height_m": 1.6}

TAU = math.tau
COAT = (0.23, 0.22, 0.21)
HORN = (0.93, 0.90, 0.82)
HOOF = (0.14, 0.12, 0.10)
MUZZLE = (0.42, 0.38, 0.35)
ROPE = (0.45, 0.30, 0.16)
METAL = (0.78, 0.74, 0.60)
RIM = (0.62, 0.59, 0.53)

# Thân: lưng (từ gốc đuôi tới bướu vai), bụng và mông (từ ngực về đuôi)
BACK_SEGS = [
    ((-76, -74), (-62, -98), (-30, -106), (-6, -112)),   # mông -> bướu vai
    ((-6, -112), (14, -116), (34, -106), (50, -98)),     # bướu vai -> cổ
]
BELLY_SEGS = [
    ((62, -46), (40, -40), (-20, -38), (-56, -44)),
    ((-56, -44), (-74, -48), (-80, -60), (-76, -74)),
]
L1 = L2 = 28.0


def _bez(p0, p1, p2, p3, t):
    u = 1.0 - t
    a, b, c, d = u * u * u, 3 * u * u * t, 3 * u * t * t, t * t * t
    return (a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0],
            a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1])


def _quad(p0, c, p2, n):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out.append((u * u * p0[0] + 2 * u * t * c[0] + t * t * p2[0],
                    u * u * p0[1] + 2 * u * t * c[1] + t * t * p2[1]))
    return out


def _ell(cx, cy, rx, ry, rot=0.0, n=18):
    r = math.radians(rot)
    c, s = math.cos(r), math.sin(r)
    pts = []
    for i in range(n):
        t = TAU * i / n
        x, y = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + x * c - y * s, cy + x * s + y * c))
    return pts


def _tr(p, o, rot):
    r = math.radians(rot)
    c, s = math.cos(r), math.sin(r)
    return (o[0] + p[0] * c - p[1] * s, o[1] + p[0] * s + p[1] * c)


def _path(ctx, pts):
    ctx.new_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _fillrect(ctx, x, y, w, h, rgb, a=1.0):
    ctx.rectangle(x, y, w, h)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.fill()


def _chain(ctx, pts, w0, w1, col):
    """Dải thon dần: viền trước rồi tô màu, tránh viền đè lên mối nối."""
    n = len(pts) - 1
    ws = [w0 + (w1 - w0) * i / max(1, n) for i in range(n)]
    ctx.set_line_cap(1)
    for i in range(n):
        ctx.move_to(*pts[i]); ctx.line_to(*pts[i + 1])
        ctx.set_line_width(ws[i] + 3)
        ctx.set_source_rgba(OUTLINE[0], OUTLINE[1], OUTLINE[2], 1)
        ctx.stroke()
    for i in range(n):
        ctx.move_to(*pts[i]); ctx.line_to(*pts[i + 1])
        ctx.set_line_width(ws[i])
        ctx.set_source_rgba(col[0], col[1], col[2], 1)
        ctx.stroke()


def _shadow(ctx, lift=0.0):
    """Bóng đổ lệch phải (nguồn trên-trái), co khi nhấc lên; thêm bóng tiếp xúc."""
    k = max(0.55, 1.0 - lift)
    ctx.save()
    ctx.translate(10 * k, 0)
    _path(ctx, _ell(0, 0, 118 * k, 9 * k, 0, 28))
    ctx.set_source_rgba(0.05, 0.04, 0.03, 0.32)
    ctx.fill()
    for x in (-44, 36):
        _path(ctx, _ell(x, 0, 14 * k, 4 * k, 0, 16))
        ctx.set_source_rgba(0.02, 0.02, 0.02, 0.38)
        ctx.fill()
    _path(ctx, _ell(0, -2, 80 * k, 5 * k, 0, 20))           # bóng tiếp xúc dưới bụng
    ctx.set_source_rgba(0.02, 0.02, 0.02, 0.18)
    ctx.fill()
    ctx.restore()


def _gait(anim):
    """(biên độ sải, độ nhấc chân, tỉ lệ pha đứng, pha 4 chân)."""
    if anim in ("run", "attack"):      # phi chéo: (nf,fb) cùng pha, (nb,ff) lệch nửa nhịp
        return 20, 14, 0.42, dict(nf=0.0, fb=0.0, nb=0.5, ff=0.5)
    if anim == "walk":                 # đi bốn nhịp: nb, nf, fb, ff lệch 1/4
        return 13, 7, 0.62, dict(nb=0.0, nf=0.25, fb=0.5, ff=0.75)
    return 0.0, 0.0, 1.0, dict(nf=0.0, nb=0.0, ff=0.0, fb=0.0)


def _foot(top, amp, lift, sf, u):
    """Pha đứng (u<sf): bàn chân trượt từ trước về sau. Pha đưa: nhấc rồi về trước."""
    if u < sf:
        return (top[0] + amp * (1 - 2 * u / sf), 0.0)
    v = (u - sf) / (1 - sf)
    return (top[0] + amp * (-1 + 2 * v), -lift * math.sin(math.pi * v))


def _knee(top, foot, front):
    """Gối IK: chân trước gập về phía trước, chân sau gập về sau."""
    dx, dy = foot[0] - top[0], foot[1] - top[1]
    d = max(4.0, min(math.hypot(dx, dy), L1 + L2 - 1.0))
    base = math.atan2(dy, dx)
    cosa = max(-1.0, min(1.0, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d)))
    a = math.acos(cosa)
    k1 = (top[0] + L1 * math.cos(base + a), top[1] + L1 * math.sin(base + a))
    k2 = (top[0] + L1 * math.cos(base - a), top[1] + L1 * math.sin(base - a))
    if front:
        return k1 if k1[0] >= k2[0] else k2
    return k1 if k1[0] <= k2[0] else k2


def _leg(ctx, top, foot, col, front, far=False):
    knee = _knee(top, foot, front)
    ankle = foot
    _circle(ctx, top[0], top[1], 8.5, shade(col, 0.85), lw=1.5)
    _seg(ctx, top, knee, 14, col)
    _seg(ctx, knee, ankle, 11, col)
    _circle(ctx, knee[0], knee[1], 5.0, shade(col, 0.88), outline=False)
    if not far:
        _seg(ctx, (knee[0] - 2, knee[1] - 2), (ankle[0] - 2, ankle[1] - 3), 1.2,
             mix(col, (1, 1, 1), 0.18), outline=False)
    _circle(ctx, ankle[0] + 2, ankle[1] - 3, 6.2, HOOF, lw=1.5)
    _seg(ctx, (ankle[0] - 2, ankle[1] - 1), (ankle[0] + 5, ankle[1] - 1), 1.8,
         shade(HOOF, 1.8), outline=False)


def _head_pose(anim, ph, fall, nod):
    s = math.sin(TAU * ph)
    if anim == "idle":
        hx, hy, hr = 94, -56 + 2 * s, 26
    elif anim == "walk":
        hx, hy, hr = 92, -70 + nod, 12
    elif anim == "run":
        hx, hy, hr = 94, -64 + nod, 14
    elif anim == "attack":
        thrust = max(0.0, math.sin(TAU * ph))
        hx, hy, hr = 92 + 18 * thrust, -48 + 8 * thrust, 26 + 6 * thrust
    else:
        hx, hy, hr = 92, -70, 10
    if fall > 0:
        hx = hx + (102 - hx) * fall
        hy = hy + (-14 - hy) * fall
        hr = hr + (62 - hr) * fall
    return hx, hy, hr


def _draw_head(ctx, hx, hy, hr, anim, ph):
    o = (hx, hy)
    W = lambda p: _tr(p, o, hr)
    flick = 8 * math.sin(TAU * ph * 2) if anim == "idle" else 0
    _poly(ctx, [W(p) for p in _ell(-20, -8, 12, 6, -25 + flick)], shade(COAT, 0.9), lw=1.6)
    _poly(ctx, [W(p) for p in _ell(-20, -8, 6, 3, -25 + flick)], shade(COAT, 0.6), outline=False)
    _poly(ctx, [W(p) for p in _ell(0, 0, 24, 19, 0)], COAT, lw=2.2)
    _poly(ctx, [W(p) for p in _ell(4, 8, 18, 10, 0)], shade(COAT, 0.6), outline=False)
    _poly(ctx, [W(p) for p in _ell(-6, -10, 10, 4, 0)], mix(COAT, (1, 1, 1), 0.2), outline=False)
    ctx.set_line_width(1.8)
    ctx.set_source_rgba(RIM[0], RIM[1], RIM[2], 0.95)
    arc = [W(p) for p in _ell(0, 0, 22.5, 17.5, 0, 24)][3:13]
    ctx.move_to(*arc[0])
    for p in arc[1:]:
        ctx.line_to(*p)
    ctx.stroke()
    _poly(ctx, [W(p) for p in _ell(18, 6, 13, 11, 0)], MUZZLE, lw=1.8)
    _poly(ctx, [W(p) for p in _ell(19, 9, 9, 5, 0)], shade(MUZZLE, 0.75), outline=False)
    _circle(ctx, *W((24, 2)), 1.4, (0.08, 0.06, 0.05), outline=False)
    _circle(ctx, *W((21, 3)), 1.2, (0.08, 0.06, 0.05), outline=False)
    ring = W((26, 8))
    _chain(ctx, [ring, W((22, 20)), W((6, 28)), W((-8, 26))], 2.8, 2.2, ROPE)
    _circle(ctx, ring[0], ring[1], 3.6, METAL, lw=1.4)
    ex, ey = W((6, -6))
    _circle(ctx, ex, ey, 4.0, (0.85, 0.82, 0.75), lw=1.0)
    _circle(ctx, ex, ey, 2.6, (0.05, 0.04, 0.03), outline=False)
    _circle(ctx, ex - 0.8, ey - 0.8, 0.9, (1, 1, 1), outline=False)
    _seg(ctx, W((1, -10)), W((12, -11)), 2.4, (0.08, 0.07, 0.06), outline=False)
    horn = _quad((-6, -14), (16, -34), (-18, -44), 8)
    _chain(ctx, [W(p) for p in horn], 9.0, 2.5, HORN)


def draw(ctx, kit, anim="walk", ph=0.0, rider=None):
    """Gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
       anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
       rider: hàm vẽ người cưỡi hoặc None (gọi rider(ctx) sau khi translate tới chỗ ngồi)."""
    kit = kit or {}
    cloth = hex2rgb(kit.get("mau_co", "#B71C1C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    ph = ph % 1.0

    fall = {"die": min(1.0, ph * 1.3), "dead": 1.0}.get(anim, 0.0)
    amp, lift, sf, offs = _gait(anim)
    s_body = math.sin(TAU * ph)
    if anim in ("walk", "run", "attack"):
        bob = (2.0 if anim == "walk" else 3.5) * abs(s_body)   # nhún theo nhịp bước
    elif anim == "idle":
        bob = 0.8 * s_body
    else:
        bob = 0.0
    if fall > 0:
        bob = 0.0
    nod = -1.5 * math.sin(TAU * 2 * ph) if anim in ("walk", "run") else 0.0

    hx, hy, hr = _head_pose(anim, ph, fall, nod)

    ctx.save()
    _shadow(ctx, lift=abs(bob) / 10.0)

    if fall > 0:
        ctx.scale(1.0, 1.0 - 0.5 * fall)
    if anim == "attack":
        ctx.rotate(math.radians(3))
    ctx.translate(0, -bob)

    tops = {"ff": (26, -48), "fb": (-30, -48), "nf": (46, -50), "nb": (-46, -50)}
    front = {"ff": True, "fb": False, "nf": True, "nb": False}

    def foot_of(key):
        top = tops[key]
        if fall > 0:                              # gục: chân duỗi hai bên
            side = 1 if front[key] else -1
            return (top[0] + side * 56 * fall, -4 * fall)
        return _foot(top, amp, lift, sf, (ph + offs[key]) % 1.0)

    far_col = shade(COAT, 0.62)
    near_col = shade(COAT, 0.92)
    for k in ("ff", "fb"):
        _leg(ctx, tops[k], foot_of(k), far_col, front[k], far=True)

    swing = 6 * math.sin(TAU * ph * 2) if anim == "idle" else 4 * math.sin(TAU * ph)
    tail = [_bez((-74, -80), (-92, -80 + swing), (-98, -54), (-88, -30 + swing), i / 6) for i in range(7)]
    _chain(ctx, tail, 5.5, 2.5, shade(COAT, 0.9))
    end = tail[-1]
    _circle(ctx, end[0], end[1] + 1, 5.5, (0.10, 0.09, 0.08), lw=1.5)

    # Một silhouette liền mạch: lưng + bướu vai + cổ + ngực + bụng + mông
    body = []
    for (p0, p1, p2, p3) in BACK_SEGS:
        body += [_bez(p0, p1, p2, p3, i / 8) for i in range(8)]
    body += _quad((50, -98), (hx - 14, hy - 24), (hx - 8, hy - 16), 6)[1:]   # cổ trên
    body += _quad((hx - 8, hy + 14), (70, -38), (62, -46), 6)[1:]            # cổ dưới -> ngực
    for (p0, p1, p2, p3) in BELLY_SEGS:
        body += [_bez(p0, p1, p2, p3, i / 8) for i in range(1, 9)]
    _poly(ctx, body, COAT, lw=2.5)

    ctx.save()
    _path(ctx, body)
    ctx.clip()
    _fillrect(ctx, -100, -64, 220, 70, shade(COAT, 0.60), 0.9)                 # mặt dưới tối
    _poly(ctx, _ell(-6, -40, 74, 5, 0), shade(COAT, 0.35), outline=False)      # khe bụng
    _poly(ctx, _ell(-6, -100, 52, 8, -4), mix(COAT, (1, 1, 1), 0.18), outline=False)  # sáng lưng
    _poly(ctx, _ell(-8, -106, 16, 5, -4), mix(COAT, (1, 1, 1), 0.26), outline=False)  # bướu vai
    _poly(ctx, _ell(56, -62, 10, 16, 0), shade(COAT, 0.78), outline=False)     # bóng ngực
    ctx.restore()
    ctx.set_line_width(2.2)                                                    # viền sáng trên-trái
    ctx.set_source_rgba(RIM[0], RIM[1], RIM[2], 0.9)
    top_edge = [_bez(p0, p1, p2, p3, i / 8) for (p0, p1, p2, p3) in BACK_SEGS for i in range(8)]
    ctx.move_to(*top_edge[0])
    for p in top_edge[1:]:
        ctx.line_to(*p)
    ctx.stroke()

    for k in ("nf", "nb"):
        _leg(ctx, tops[k], foot_of(k), near_col, front[k])

    _draw_head(ctx, hx, hy, hr, anim, ph)

    if rider is not None and fall <= 0:
        blanket = [(-40, -96), (16, -103), (20, -88), (-38, -82)]
        _poly(ctx, blanket, cloth, lw=1.8)
        _seg(ctx, (-38, -84), (20, -90), 2.5, trim, outline=False)
        ctx.save()
        ctx.translate(-6, -100 - bob)
        rider(ctx)
        ctx.restore()

    ctx.restore()
