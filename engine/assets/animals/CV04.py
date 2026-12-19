# -*- coding: utf-8 -*-
"""CV04 - Voi thồ (engine_type: elephant_cargo).

Voi chở lương (bao gạo trên thùng gỗ) và giáo/súng bó trên lưng, có nài voi ngồi cổ.
Quy ước: gốc = điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
Ánh sáng: mặt trời phía trên-trái (buổi sáng), bóng đổ về phía phải.
Không chữ Latin trên trang phục, không máu me.
"""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, draw_human

TAU = math.tau
META = {"id": "CV04", "ten": "Voi thồ", "height_m": 3.0}

BODY_C = (-5.0, -135.0)
SEAT = (28.0, -184.0)
LEG_TOP = -108.0
LEG_LEN = 108.0


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell_path(ctx, x, y, rx, ry):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=2.0):
    _ell_path(ctx, x, y, rx, ry)
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _wash(ctx, pts, rgb, a):
    """Lớp bóng tối bán trong suốt, không che kín màu gốc."""
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _c(ctx, rgb, a)
    ctx.fill()


def _bez(p0, p1, p2, p3, n):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out.append((u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
                    u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1]))
    return out


def _tube(ctx, pts, widths, rgb, lw=2.0):
    """Ống thon dọc theo đường pts với bề rộng widths[i]."""
    n = len(pts)
    left, right = [], []
    for i in range(n):
        p = pts[i]
        if i == 0:
            d = (pts[1][0] - p[0], pts[1][1] - p[1])
        elif i == n - 1:
            d = (p[0] - pts[i - 1][0], p[1] - pts[i - 1][1])
        else:
            d = (pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1])
        L = math.hypot(d[0], d[1]) or 1.0
        nx, ny = -d[1] / L, d[0] / L
        w = max(0.5, widths[i]) / 2.0
        left.append((p[0] + nx * w, p[1] + ny * w))
        right.append((p[0] - nx * w, p[1] - ny * w))
    _poly(ctx, left + right[::-1], rgb, lw=lw)


def _shaded_body(ctx, cx, cy, rx, ry, base, lit):
    """Đổ khối: tối phía phải-dưới, sáng phía trên-trái, có viền sáng (rim) ở mép trên."""
    ctx.save()
    _ell_path(ctx, cx, cy, rx, ry)
    ctx.clip()
    _c(ctx, shade(base, 0.6))
    ctx.paint()
    _ell(ctx, cx - 8, cy - 9, rx - 5, ry - 7, base, outline=False)
    _ell(ctx, cx - 22, cy - 24, rx * 0.55, ry * 0.36, lit, outline=False)
    _ell(ctx, cx - 4, cy - ry + 3, rx * 0.8, 5, mix(lit, (1, 1, 0.95), 0.4), outline=False)
    ctx.restore()
    _ell_path(ctx, cx, cy, rx, ry)
    _c(ctx, OUTLINE)
    ctx.set_line_width(2.5)
    ctx.stroke()


def _leg(ctx, x, a, lift, col, near):
    """Chân voi 2 khúc IK; bàn chân có 3 móng, gối nối liền bằng ống (không vòng nổi)."""
    top = (x, LEG_TOP)
    L1 = LEG_LEN / 2.0
    f0 = _pt(top, a, LEG_LEN)
    f = (f0[0], f0[1] - lift)
    dx, dy = f[0] - top[0], f[1] - top[1]
    D = math.hypot(dx, dy) or 1.0
    reach = min(D, 2 * L1 * 0.985)
    ux, uy = dx / D, dy / D
    f = (top[0] + ux * reach, top[1] + uy * reach)
    h = math.sqrt(max(0.0, L1 * L1 - (reach / 2) ** 2))
    mx, my = top[0] + ux * reach / 2, top[1] + uy * reach / 2
    knee = (mx + uy * h, my - ux * h)
    tw, kw = (24, 19) if near else (21, 17)
    _tube(ctx, [top, knee, f], [tw, (tw + kw) / 2, kw], col, lw=2.0)
    # bàn chân: đế ellipse và 3 móng nhỏ phía trước
    _ell(ctx, f[0] + 3, f[1] - 3, 15, 7, shade(col, 0.72), lw=1.5)
    for j in (-6, 0, 6):
        _circle(ctx, f[0] + 9 + j * 0.2, f[1] - 2 + j * 0.3, 1.6, (0.92, 0.9, 0.84), outline=False)
    # bóng tiếp xúc nhẹ bên phải chân (nguồn sáng trái-trên)
    _ell(ctx, f[0] + 6, f[1] + 1, 6, 2.5, (0.12, 0.10, 0.08), outline=False)


def _load(ctx, bob, cols):
    """Yên gỗ, chăn đỏ viền vàng, hòm gỗ, bao gạo và bó giáo buộc dây."""
    cloth, trim, leather, wood, sack = cols
    ctx.save()
    ctx.translate(0, -bob * 0.8)
    _poly(ctx, [(-62, -176), (34, -178), (38, -170), (-66, -168)], wood, lw=1.5)
    _poly(ctx, [(-70, -184), (40, -186), (46, -150), (40, -124), (20, -128), (0, -118),
                (-20, -126), (-40, -116), (-62, -126), (-80, -142)], cloth, lw=2.0)
    _wash(ctx, [(18, -184), (40, -186), (46, -150), (40, -124), (20, -128)], (0, 0, 0), 0.20)
    # hắt bóng hòm lên chăn (nguồn sáng trái-trên)
    _wash(ctx, [(-70, -184), (40, -186), (40, -176), (-70, -174)], (0, 0, 0), 0.18)
    hem = [(-80, -142), (-62, -126), (-40, -116), (-20, -126), (0, -118), (20, -128), (40, -124), (46, -150)]
    for i in range(len(hem) - 1):
        _seg(ctx, hem[i], hem[i + 1], 4, trim, outline=False)
    for i in range(0, len(hem), 2):
        _circle(ctx, hem[i][0], hem[i][1] + 5, 2.5, trim, outline=False)
    _seg(ctx, (48, -172), (60, -112), 5, leather, outline=False)
    _circle(ctx, 54, -116, 4.5, trim)
    _seg(ctx, (-44, -88), (34, -86), 4, leather, outline=False)
    # hòm gỗ
    _poly(ctx, [(-46, -190), (26, -190), (26, -224), (-46, -224)], wood, lw=2.0)
    _wash(ctx, [(10, -190), (26, -190), (26, -224), (10, -224)], (0, 0, 0), 0.24)
    _seg(ctx, (-46, -200), (26, -200), 3, leather, outline=False)
    _seg(ctx, (-46, -214), (26, -214), 3, leather, outline=False)
    _circle(ctx, -36, -207, 2.2, trim, outline=False)
    _circle(ctx, 16, -207, 2.2, trim, outline=False)
    # bó giáo/súng: gốc cắm vào dây buộc trên hòm (không lơ lửng)
    for i, (x0, dx) in enumerate(((-6, 40), (4, 46), (12, 36))):
        y0 = -226
        tip = (x0 + dx, y0 - 66 - 4 * i)
        _seg(ctx, (x0, y0 + 4), tip, 3, (0.42, 0.28, 0.14))
        _poly(ctx, [(tip[0] - 4, tip[1] + 4), (tip[0] + 9, tip[1] - 9), (tip[0] + 3, tip[1] - 2)],
              (0.75, 0.75, 0.78), lw=1.0)
    _seg(ctx, (-14, -222), (24, -222), 3, leather, outline=False)
    # bao gạo
    for cx, cy, rx, ry in ((-30, -238, 22, 15), (8, -236, 22, 14)):
        _ell(ctx, cx, cy, rx, ry, shade(sack, 0.78), lw=1.8)
        _ell(ctx, cx - 5, cy - 4, rx - 6, ry - 5, sack, outline=False)
    _seg(ctx, (-44, -248), (-16, -248), 3, leather, outline=False)
    _seg(ctx, (-8, -246), (18, -246), 3, leather, outline=False)
    ctx.restore()


def _ground_shadow(ctx, k, dying):
    """Bóng đổ trên đất lệch về phải; co lại khi đổ."""
    ctx.save()
    alpha = 0.30 * (1.0 - 0.5 * k)
    _ell_path(ctx, 34 + 20 * k, 0, 140 + 10 * k, 14 + 6 * k)
    ctx.set_source_rgba(0, 0, 0, alpha)
    ctx.fill()
    if not dying:
        for x in (-68, -44, 52, 74):
            _ell_path(ctx, x + 14, 0, 16, 5)
            ctx.set_source_rgba(0, 0, 0, 0.22)
            ctx.fill()
    ctx.restore()


def _default_rider(ctx, kit, ph):
    """Nài voi ngồi cổ (dùng khi không truyền rider)."""
    ctx.save()
    ctx.scale(0.55, 0.55)
    draw_human(ctx, kit, "civilian", "row", ph, 1.0, seated=True)
    ctx.restore()


def draw(ctx, kit, anim="walk", ph=0.0, rider=None):
    """Gốc ở điểm chạm đất, quay mặt sang phải. anim: idle | walk | run | attack | die | dead.
    rider: hàm vẽ người cưỡi (gọi sau khi translate tới SEAT). None -> nài voi mặc định.
    Hàm cân bằng save/restore."""
    body = (0.49, 0.47, 0.46)
    far = shade(body, 0.74)
    lit = mix(body, (1.0, 0.98, 0.92), 0.38)
    ivory = (0.95, 0.93, 0.85)
    cloth = hex2rgb(kit.get("mau_co", "#B71C1C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    leather = hex2rgb(kit.get("mau_giap", "#5D4037"))
    wood = (0.50, 0.34, 0.18)
    sack = (0.86, 0.80, 0.58)
    cols = (cloth, trim, leather, wood, sack)

    t = TAU * ph
    s = math.sin(t)
    dying = anim in ("die", "dead")
    k = min(1.0, ph * 1.3) if anim == "die" else (1.0 if anim == "dead" else 0.0)

    if anim == "run":
        amp, bob = 22.0, 5.0 * abs(s)
    elif anim == "walk":
        amp, bob = 13.0, 2.8 * abs(s)
    elif anim == "attack":
        amp, bob = 9.0, 2.5 * abs(s)
    elif anim == "idle":
        amp, bob = 0.0, 0.8 * abs(s)
    else:
        amp, bob = 0.0, 0.0
    if dying:
        amp *= (1.0 - k)
        bob *= (1.0 - k)
    raise_k = 1.0 if anim == "attack" else 0.0
    # tai đập theo nhịp bước; nhịp nhanh hơn khi chạy
    flap = (7.0 if anim == "run" else 3.5) * math.sin(t * 2 if anim == "run" else t)
    if anim == "attack":
        flap = 10.0 * math.sin(math.pi * min(1.0, ph / 0.5))
    sway = 7.0 * s
    nod = (4.0 * math.sin(t * 2) if anim in ("walk", "run") else 0.0)
    pitch = (2.0 * math.sin(t * 2) if amp > 0 else 0.0)   # thân nhún nghiêng theo bước
    if dying:
        pitch = 0.0

    ctx.save()
    _ground_shadow(ctx, k, dying)

    if dying:
        ctx.translate(BODY_C[0], BODY_C[1])
        ctx.rotate(math.radians(-90.0 * k))
        ctx.translate(-BODY_C[0], -BODY_C[1])
        ctx.translate(0, 85.0 * k)

    def leg_args(off):
        tt = t + TAU * off
        a = amp * math.sin(tt) if amp > 0 else 0.0
        lift = 9.0 * max(0.0, math.cos(tt)) if amp > 0 else 0.0
        return a, lift

    # ---- chân xa (tối hơn); nhịp chéo: (-44, 74) cùng pha, (52, -68) đối pha
    a, lf = leg_args(0.0); _leg(ctx, -44, a, lf, far, False)
    a, lf = leg_args(0.5); _leg(ctx, 74, a, lf, far, False)

    # ---- đuôi đung đưa
    tail = _bez((-92, -168), (-112, -150), (-116 + sway * 0.4, -110), (-108 + sway, -80), 8)
    _tube(ctx, tail, [6 - 3 * i / 8 for i in range(9)], shade(body, 0.8), lw=1.5)
    _ell(ctx, -108 + sway, -76, 5, 5, (0.10, 0.08, 0.06), outline=False)

    # ---- thân (có nghiêng nhẹ theo nhịp)
    ctx.save()
    bx, by = BODY_C
    ctx.translate(bx, by)
    ctx.rotate(math.radians(pitch))
    ctx.translate(-bx, -by)
    _shaded_body(ctx, bx, by, 92, 50, body, lit)

    # ---- chân gần
    a, lf = leg_args(0.5); _leg(ctx, -68, a, lf, body, True)
    a, lf = leg_args(0.0); _leg(ctx, 52, a, lf, body, True)

    # ---- yên, chăn, hàng hóa
    _load(ctx, bob, cols)
    ctx.restore()

    # ---- người cưỡi ở SEAT
    ctx.save()
    ctx.translate(SEAT[0], SEAT[1] - bob * 0.8)
    if rider is not None:
        rider(ctx)
    else:
        _default_rider(ctx, kit, ph)
    ctx.restore()

    # ---- tai
    ctx.save()
    ctx.translate(66, -150)
    ctx.rotate(math.radians(flap))
    _ell(ctx, 0, 0, 26, 40, shade(body, 0.82), lw=2.0)
    _seg(ctx, (-6, -24), (-10, 20), 2, shade(body, 0.6), outline=False)
    ctx.restore()

    # ---- đầu (gật theo nhịp bước)
    head_y = -158 - 8 * raise_k + nod
    _ell(ctx, 108, head_y, 40, 42, shade(body, 0.9))
    _ell(ctx, 102, head_y - 6, 32, 34, body, outline=False)
    _ell(ctx, 96, head_y - 16, 20, 12, lit, outline=False)
    _seg(ctx, (96, head_y - 36), (120, head_y - 33), 5, trim, outline=False)
    _circle(ctx, 108, head_y - 38, 4, trim)
    _circle(ctx, 122, head_y - 8, 4.6, (0.08, 0.06, 0.05), outline=False)
    _circle(ctx, 123.6, head_y - 9.6, 1.4, (1, 1, 1), outline=False)
    _seg(ctx, (114, head_y - 19), (127, head_y - 16), 2.2, (0.15, 0.10, 0.07), outline=False)

    # ---- ngà
    tusk = _bez((126, head_y + 32), (150, head_y + 42), (166, head_y + 56),
                (172, head_y + 62 - 30 * raise_k), 6)
    _tube(ctx, tusk, [9 - 1.2 * i for i in range(7)], ivory, lw=1.4)

    # ---- vòi: thõng xuống, hoặc vểnh lên khi attack
    base = (126, head_y + 14)
    p1 = (148, head_y + 24)
    p2a = (150 + sway * 0.5, head_y + 90)
    p3a = (134 + sway, head_y + 132)
    p2b = (176, head_y - 10)
    p3b = (168, head_y - 46)
    p2 = (p2a[0] + (p2b[0] - p2a[0]) * raise_k, p2a[1] + (p2b[1] - p2a[1]) * raise_k)
    p3 = (p3a[0] + (p3b[0] - p3a[0]) * raise_k, p3a[1] + (p3b[1] - p3a[1]) * raise_k)
    trunk = _bez(base, p1, p2, p3, 14)
    curl = _bez(p3, (p3[0] - 6, p3[1] + 10), (p3[0] - 12, p3[1] + 14), (p3[0] - 4, p3[1] + 18), 4)
    trunk = trunk + curl[1:]
    widths = [30 - 20 * (i / (len(trunk) - 1)) for i in range(len(trunk))]
    _tube(ctx, trunk, widths, shade(body, 0.92), lw=2.0)
    _circle(ctx, trunk[-1][0], trunk[-1][1], 3, shade(body, 0.7), outline=False)

    ctx.restore()
