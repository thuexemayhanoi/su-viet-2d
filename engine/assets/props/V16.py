# -*- coding: utf-8 -*-
"""V16 - Kiếm cong Mông Cổ (saber, cận chiến), vẽ bằng cairo theo kiểu cắt giấy 2D.

Gốc tọa độ = chỗ cầm tay. Hướng lưỡi sang phải. 100 đơn vị = 1,8 m.
Kiếm mang phong cách Mông Cổ cố định (thép lưỡi cong, chuôi bọc da, tsuba đồng cong,
tua dây chàm), nên không lấy màu quân phục Đại Việt từ kit; kit chỉ được nhận để giữ đúng chữ ký hàm."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "V16", "ten": "Kiếm cong Mông Cổ", "length_m": 0.95, "kind": "weapon"}

TAU = math.tau
BLADE_L = 40.0
BLADE_R = 52.0
BLADE_X0 = 7.0
N_SEG = 20

LIGHT_DIR = (4.0, 6.0)          # bóng đổ xuống-phải cố định trong thế giới (nguồn trên-trái)

STEEL_HI = (0.90, 0.92, 0.94)
STEEL_MID = (0.70, 0.73, 0.77)
STEEL_LO = (0.42, 0.45, 0.50)
BRASS = (0.80, 0.62, 0.30)
BRASS_DK = (0.46, 0.32, 0.12)
LEATHER = (0.27, 0.16, 0.09)
LEATHER_LT = (0.50, 0.33, 0.19)
CORD = (0.18, 0.26, 0.46)
CORD_DK = (0.10, 0.14, 0.28)
SOOT = (0.15, 0.12, 0.10)
SHADOW = (0.05, 0.04, 0.03)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _fill(ctx, pts, rgb, a=1.0):
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    _c(ctx, rgb, a)
    ctx.fill()


def _polyline(ctx, pts, rgb, lw, a=1.0):
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.set_line_cap(1)
    ctx.set_line_join(1)
    ctx.set_line_width(lw)
    _c(ctx, rgb, a)
    ctx.stroke()


def _xf(pts, rot_deg):
    """Xoay điểm quanh gốc (dùng để tính bóng đổ trong thế giới, không phụ thuộc hệ ctx)."""
    if not rot_deg:
        return list(pts)
    a = math.radians(rot_deg)
    c, s = math.cos(a), math.sin(a)
    return [(p[0] * c - p[1] * s, p[0] * s + p[1] * c) for p in pts]


def _taper(t, pointed):
    if not pointed:
        return 1.0 if t < 0.9 else 0.85
    if t < 0.80:
        return 1.0
    return max(0.0, (1.0 - t) / 0.20) ** 0.7


def _geom(L, pointed):
    n = N_SEG
    ds = L / n
    x, y, a = BLADE_X0, 0.0, math.radians(-4.0)
    P, NV, HE, HS = [], [], [], []
    for i in range(n + 1):
        t = i / n
        P.append((x, y))
        NV.append((-math.sin(a), math.cos(a)))
        f = _taper(t, pointed)
        HE.append(3.4 * (1.0 - 0.5 * t) * f)
        HS.append(1.1 * (1.0 - 0.3 * t) * f)
        a -= ds / BLADE_R
        x += ds * math.cos(a)
        y += ds * math.sin(a)
    E = [(p[0] + v[0] * h, p[1] + v[1] * h) for p, v, h in zip(P, NV, HE)]
    S = [(p[0] - v[0] * h, p[1] - v[1] * h) for p, v, h in zip(P, NV, HS)]
    return P, NV, E, S


def _rot(anim, ph):
    if anim == "attack":
        if ph < 0.6:
            e = 0.5 - 0.5 * math.cos(math.pi * ph / 0.6)
            return -40.0 + 95.0 * e
        return 55.0
    if anim == "run":
        return 7.0 * math.sin(TAU * ph)
    if anim == "walk":
        return 4.0 * math.sin(TAU * ph)
    if anim == "idle":
        return 2.0 * math.sin(TAU * ph)
    return 0.0


def _trail(ctx, rot, ph):
    """Vệt quét sáng mờ theo cung chém, vẽ quanh gốc = chỗ cầm tay."""
    r = BLADE_X0 + BLADE_L * 0.95
    a0 = math.radians(-4.0 - 40.0)
    a1 = math.radians(-4.0 + rot)
    if a1 <= a0 + 1e-3:
        return
    ctx.save()
    ctx.arc(0, 0, r, a0, a1)
    ctx.set_line_cap(1)
    ctx.set_line_width(6)
    _c(ctx, (1.0, 0.97, 0.9), 0.16)
    ctx.stroke()
    ctx.arc(0, 0, r, a0, a1)
    ctx.set_line_width(2)
    _c(ctx, (1.0, 1.0, 0.95), 0.35)
    ctx.stroke()
    ctx.restore()


def _shadow(ctx, E, S, rot):
    """Bóng đổ thế giới: hướng cố định (LIGHT_DIR) không quay theo kiếm.
    Đổ bóng lưỡi, chuôi và một bóng tiếp xúc nhỏ ngay dưới tay cầm."""
    base = E + S[::-1]
    dx, dy = LIGHT_DIR
    for off, a in (((dx, dy), 0.12), ((dx - 1.0, dy - 0.8), 0.14)):
        pts = [(p[0] + off[0], p[1] + off[1]) for p in _xf(base, rot)]
        _fill(ctx, pts, SHADOW, a)
    # bóng chuôi (không bị lưỡi che)
    hilt = _xf([(-9, 0), (6, 0)], rot)
    hilt = [(p[0] + dx * 0.8, p[1] + dy * 0.8) for p in hilt]
    _polyline(ctx, hilt, SHADOW, 7.0, 0.16)
    # bóng tiếp xúc dưới chuôi: vết tối nhỏ, giúp tách chuôi khỏi nền
    ctx.save()
    ctx.translate(-2.0, 2.5)
    ctx.scale(1.0, 0.45)
    ctx.arc(0, 0, 6.0, 0, TAU)
    ctx.restore()
    _c(ctx, SHADOW, 0.14)
    ctx.fill()


def _blade(ctx, P, NV, E, S, state, ph):
    soot = state == "burning"
    if soot:
        flick = 0.8 + 0.2 * math.sin(TAU * ph * 3)
        _polyline(ctx, E, (1.0, 0.45, 0.10), 8.0, 0.22 * flick)
        _polyline(ctx, E, (1.0, 0.80, 0.35), 3.5, 0.40 * flick)
    hi = mix(STEEL_HI, SOOT, 0.45) if soot else STEEL_HI
    mid = mix(STEEL_MID, SOOT, 0.45) if soot else STEEL_MID
    lo = mix(STEEL_LO, SOOT, 0.45) if soot else STEEL_LO
    _fill(ctx, P + E[::-1], lo)
    mid_pts = [((p[0] + e[0]) * 0.5, (p[1] + e[1]) * 0.5) for p, e in zip(P, E)]
    _fill(ctx, mid_pts + [((p[0] + s[0]) * 0.5, (p[1] + s[1]) * 0.5) for p, s in zip(P, S)][::-1], mid)
    _fill(ctx, P + S[::-1], hi)
    groove = [(p[0] - v[0] * 0.2, p[1] - v[1] * 0.2) for p, v in zip(P[2:-5], NV[2:-5])]
    if len(groove) > 1:
        _polyline(ctx, groove, (0.30, 0.33, 0.38), 1.0, 0.9)
    spec = [(p[0] - v[0] * 0.7, p[1] - v[1] * 0.7) for p, v in zip(P[1:-4], NV[1:-4])]
    if len(spec) > 1:
        _polyline(ctx, spec, (1.0, 1.0, 1.0), 1.1, 0.9)
    edge_hi = [(p[0] + (e[0] - p[0]) * 0.7, p[1] + (e[1] - p[1]) * 0.7) for p, e in zip(P[1:-3], E[1:-3])]
    if len(edge_hi) > 1:
        _polyline(ctx, edge_hi, (0.97, 0.98, 1.0), 0.8, 0.75)
    ctx.move_to(*E[0])
    for q in E[1:]:
        ctx.line_to(*q)
    for q in S[::-1]:
        ctx.line_to(*q)
    ctx.close_path()
    _c(ctx, OUTLINE)
    ctx.set_line_width(1.6)
    ctx.set_line_join(1)
    ctx.stroke()


def _hilt(ctx):
    # chuôi bọc da, to hơn để đọc ở cỡ nhỏ
    _seg(ctx, (-7, 0), (5, 0), 6.5, LEATHER)
    for x in range(-6, 5, 2):
        _seg(ctx, (x, -3.6), (x + 2.2, 3.6), 1.2, LEATHER_LT, outline=False)
    # vệt sáng trên chuôi (nguồn sáng trên-trái)
    _seg(ctx, (-5, -2.2), (4, -2.2), 0.9, mix(LEATHER_LT, (1, 1, 1), 0.2), outline=False)
    _seg(ctx, (-7.6, -4.0), (-7.6, 4.0), 1.8, BRASS_DK, outline=False)
    # tsuba đồng cong, dày hơn
    _seg(ctx, (5.2, -8.0), (7.8, -2.5), 3.4, BRASS)
    _seg(ctx, (7.8, -2.5), (7.8, 2.5), 3.4, BRASS)
    _seg(ctx, (7.8, 2.5), (5.2, 8.0), 3.4, BRASS)
    _circle(ctx, 5.2, -8.0, 2.0, BRASS_DK, lw=0.9)
    _circle(ctx, 5.2, 8.0, 2.0, BRASS_DK, lw=0.9)
    _seg(ctx, (6.0, -4.5), (7.2, -1.8), 0.9, (0.97, 0.88, 0.60), outline=False)
    # pommel đồng tròn có điểm sáng
    _circle(ctx, -9, 0, 3.8, BRASS, lw=1.2)
    _circle(ctx, -10.1, -1.2, 1.2, (0.97, 0.88, 0.60), outline=False)


def _tassel(ctx, ph, anim):
    """Tua dây chàm: dây, nút và sợi rủ đủ dày để đọc ở cỡ nhỏ."""
    sw = 2.5 * math.sin(TAU * ph + 1.0) * (1.6 if anim == "attack" else 1.0)
    cx, cy = -13 + sw, 12
    _seg(ctx, (-9, 1.5), (cx, cy - 2), 1.6, CORD, outline=False)
    _circle(ctx, cx, cy - 2, 2.2, CORD, lw=0.9)
    for i, dx in enumerate((-2.6, -0.9, 0.9, 2.6)):
        bend = 0.8 * math.sin(TAU * ph + i)
        _seg(ctx, (cx + dx * 0.4, cy), (cx + dx + bend, cy + 9), 1.7, CORD, outline=False)
        _seg(ctx, (cx + dx * 0.4 + 0.5, cy), (cx + dx + bend + 0.5, cy + 9), 0.6, CORD_DK, outline=False)
    _seg(ctx, (cx - 3.0, cy + 1.8), (cx + 3.0, cy + 1.8), 1.2, CORD_DK, outline=False)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ kiếm cong Mông Cổ.
    anim: idle | walk | run | attack (chém trên ngựa, ph 0..1).
    state: normal | burning (lưỡi nóng, ánh lửa) | broken (gãy cụt còn ~60% chiều dài)."""
    pointed = state != "broken"
    L = BLADE_L * (1.0 if pointed else 0.62)
    P, NV, E, S = _geom(L, pointed)
    rot = _rot(anim, ph)

    if anim == "attack" and ph > 0.05:
        _trail(ctx, rot, ph)

    # bóng đổ vẽ trước, ngoài phép xoay, để hướng sáng cố định trong thế giới
    _shadow(ctx, E, S, rot)

    ctx.save()
    if rot:
        ctx.rotate(math.radians(rot))
    _blade(ctx, P, NV, E, S, state, ph)
    _hilt(ctx)
    _tassel(ctx, ph, anim)
    ctx.restore()
