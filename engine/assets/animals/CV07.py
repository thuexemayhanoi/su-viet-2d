# -*- coding: utf-8 -*-
"""CV07 - Ngựa Mông Cổ (engine_type: horse_mongol), vẽ bằng cairo theo kiểu cắt giấy.
Thân thấp, chắc; chân có khớp; cổ cong dày; bờm tua, đuôi sợi; nỉ yên chàm phủ ôm lưng.
Ánh sáng: nguồn trái-trên. Gốc (0,0) = điểm chạm đất, quay mặt sang phải. 100 đơn vị = 1,8 m.
Không đọc file, không mạng, không random toàn cục."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

TAU = math.tau
META = {"id": "CV07", "ten": "Ngựa Mông Cổ", "height_m": 1.35}

COAT = (0.60, 0.46, 0.30)
MANE = (0.15, 0.10, 0.07)
FELT = (0.20, 0.25, 0.42)
LEATHER = (0.34, 0.22, 0.12)
DARK = (0.05, 0.03, 0.02)
BODY_CX, BODY_CY, BODY_RX, BODY_RY = -4.0, -56.0, 62.0, 21.0
LEG_TOP_F, LEG_TOP_H, LEG_TOP_Y = 36.0, -40.0, -40.0
UP, LO = 20.0, 20.0
LIGHT = (1.0, 0.95, 0.8)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell_path(ctx, cx, cy, rx, ry, rot=0.0):
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(rot); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()


def _ell(ctx, cx, cy, rx, ry, rgb, outline=False, lw=2.0, rot=0.0):
    _ell_path(ctx, cx, cy, rx, ry, rot)
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _ease(t):
    return t * t * (3 - 2 * t)


def _curve(ctx, p0, c1, c2, p3, w, rgb, outline=True):
    ctx.set_line_cap(1)
    if outline:
        ctx.set_line_width(w + 3); _c(ctx, OUTLINE)
        ctx.move_to(*p0); ctx.curve_to(*c1, *c2, *p3); ctx.stroke()
    ctx.set_line_width(w); _c(ctx, rgb)
    ctx.move_to(*p0); ctx.curve_to(*c1, *c2, *p3); ctx.stroke()


def _limb(ctx, p, q, w0, w1, col):
    dx, dy = q[0] - p[0], q[1] - p[1]
    L = math.hypot(dx, dy) or 1.0
    n = (-dy / L, dx / L)
    a = (p[0] + n[0] * w0 / 2, p[1] + n[1] * w0 / 2)
    b = (q[0] + n[0] * w1 / 2, q[1] + n[1] * w1 / 2)
    c = (q[0] - n[0] * w1 / 2, q[1] - n[1] * w1 / 2)
    d = (p[0] - n[0] * w0 / 2, p[1] - n[1] * w0 / 2)
    _poly(ctx, [a, b, c, d], col, lw=1.8)
    _poly(ctx, [p, q, c, d], shade(col, 0.78), outline=False)
    _circle(ctx, p[0], p[1], w0 / 2 - 0.3, col, outline=False)
    return n, (dx / L, dy / L)


def _leg_pose(anim, ph, off, front, k):
    if k > 0:
        return (46.0 * k if front else -46.0 * k), 0.0
    th = TAU * (ph + off)
    if anim == "idle":
        return 2.0 * math.sin(th), 0.0
    if anim == "walk":
        lift = max(0.0, math.cos(th))
        return 18.0 * math.sin(th), 44.0 * lift * lift
    if anim in ("run", "attack"):
        lift = max(0.0, math.cos(th))
        return 38.0 * math.sin(th), 64.0 * lift
    return 0.0, 0.0


def _leg(ctx, top, col, a, b):
    f = 1.0 + min(0.22, 1.0 / max(0.7, math.cos(math.radians(a))) - 1.0) * (1.0 - min(1.0, b / 25.0))
    knee = _pt(top, a, UP * f)
    foot = _pt(knee, a - b, LO * f)
    _limb(ctx, top, knee, 13, 8.5, col)
    n, d = _limb(ctx, knee, foot, 7.6, 5.8, col)
    _circle(ctx, knee[0], knee[1], 4.4, col, outline=False)
    _seg(ctx, (knee[0] - n[0] * 3, knee[1] - n[1] * 3), (knee[0] - n[0] * 3 + d[0] * 3, knee[1] - n[1] * 3 + d[1] * 3),
         1.2, mix(col, LIGHT, 0.35), outline=False)
    hp = (foot[0] + d[0] * 1.5, foot[1] + d[1] * 1.5)
    _poly(ctx, [(hp[0] - n[0] * 3.8 - d[0] * 3, hp[1] - n[1] * 3.8 - d[1] * 3),
                (hp[0] + n[0] * 3.8 - d[0] * 3, hp[1] + n[1] * 3.8 - d[1] * 3),
                (hp[0] + n[0] * 5 + d[0] * 2.5, hp[1] + n[1] * 5 + d[1] * 2.5),
                (hp[0] - n[0] * 5 + d[0] * 2.5, hp[1] - n[1] * 5 + d[1] * 2.5)], MANE, lw=1.0)
    return foot


def _bez3(p0, p1, p2, p3, t):
    u = 1 - t
    return (u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
            u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1])


def _neck_path(ctx, hx, hy, B):
    ctx.move_to(6, -72 + B)
    ctx.curve_to(26, -104 + B, hx - 44, hy - 24, hx - 16, hy - 15)
    ctx.line_to(hx - 3, hy + 12)
    ctx.curve_to(hx - 16, hy + 28, 80, -84 + B, 64, -58 + B)
    ctx.curve_to(56, -44 + B, 40, -38 + B, 18, -42 + B)
    ctx.close_path()


def _neck_and_head(ctx, hx, hy, B, anim, trim, s):
    attack = anim == "attack"
    _neck_path(ctx, hx, hy, B)
    _c(ctx, COAT); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    _ell(ctx, 66, -52 + B, 40, 40, shade(COAT, 0.74))      # nửa dưới/phải cổ tối
    _ell(ctx, 30, -84 + B, 26, 10, mix(COAT, LIGHT, 0.25), rot=-0.6)  # sáng sống cổ
    ctx.restore()
    _neck_path(ctx, hx, hy, B)
    ctx.set_line_width(2.0); _c(ctx, OUTLINE); ctx.stroke()
    # bờm tua trên sống cổ
    P = [(6, -72 + B), (26, -104 + B), (hx - 44, hy - 24), (hx - 16, hy - 15)]
    wind = -3 * s if not attack else -5
    outer, inner = [], []
    for i in range(11):
        t = i / 10.0
        b = _bez3(*P, t)
        ln = 6 + (i % 2) * 5
        outer.append((b[0] - ln * 0.7 + wind, b[1] - ln * 0.7 + 2 * math.sin(s + i)))
        inner.append((b[0] + 1, b[1] + 2))
    _poly(ctx, outer + inner[::-1], MANE, lw=1.2)
    _seg(ctx, outer[2], outer[7], 1.2, mix(MANE, LIGHT, 0.25), outline=False)
    # đầu
    def H(dx, dy):
        return (hx + dx * 1.2, hy + dy * 1.2)
    head = [H(-12, -10), H(-2, -12), H(10, -7), H(22, -2), H(28, 3), H(25, 9), H(10, 10), H(-2, 14), H(-12, 8)]
    _poly(ctx, head, COAT)
    _poly(ctx, [H(0, 4), H(25, 2), H(25, 9), H(10, 10), H(-2, 14), H(-8, 8)], shade(COAT, 0.8), outline=False)
    _ell(ctx, *H(-4, 6), 7, 5.5, shade(COAT, 0.88))            # má
    _seg(ctx, H(-8, -8), H(16, -4), 1.6, mix(COAT, LIGHT, 0.35), outline=False)
    _seg(ctx, H(-6, 10), H(6, 11), 1.2, shade(COAT, 0.6), outline=False)  # đường hàm
    nx, ny = H(26, 4)
    _circle(ctx, nx, ny, 1.6, DARK, outline=False)
    ex, ey = H(5, -4)
    _circle(ctx, ex, ey, 2.8, (0.97, 0.94, 0.85), outline=False)
    _circle(ctx, ex + 0.4, ey, 1.6, DARK, outline=False)
    if attack:
        _seg(ctx, (ex - 3, ey - 3.5), (ex + 4, ey - 2), 1.6, DARK, outline=False)
    tipy = hy - 18 if attack else hy - 27
    tipx = hx - 18 if attack else hx - 12
    _poly(ctx, [(hx - 10, hy - 11), (tipx, tipy), (hx - 1, hy - 15)], COAT, lw=1.5)
    _seg(ctx, (hx - 8, hy - 12), (tipx + 1, tipy + 3), 1.4, MANE, outline=False)
    _circle(ctx, hx - 6, hy - 14, 4.4, MANE, outline=False)
    _circle(ctx, hx - 1, hy - 15, 3.4, MANE, outline=False)
    _seg(ctx, H(-8, -1), H(16, 6), 1.6, MANE, outline=False)
    cx, cy = H(15, 4)
    _circle(ctx, cx, cy, 2.0, trim, outline=False)


def _saddle(ctx, B, trim):
    """Nỉ chàm phủ ôm theo sống lưng, rủ hai bên."""
    top = BODY_CY - BODY_RY + B
    # bóng nỉ đổ lên thân
    _ell(ctx, -4, -52 + B, 33, 5, shade(COAT, 0.5))
    ctx.move_to(-36, top + 5)
    ctx.curve_to(-22, top - 3, 12, top - 3, 28, top + 5)
    ctx.line_to(31, -54 + B)
    ctx.curve_to(10, -51 + B, -18, -51 + B, -38, -54 + B)
    ctx.close_path()
    _c(ctx, FELT); ctx.fill_preserve(); ctx.set_line_width(1.6); _c(ctx, OUTLINE); ctx.stroke()
    ctx.move_to(-36, top + 5)
    ctx.curve_to(-22, top - 3, 12, top - 3, 28, top + 5)
    ctx.line_to(14, top + 9); ctx.line_to(-20, top + 10); ctx.close_path()
    _c(ctx, mix(FELT, (1, 1, 1), 0.2)); ctx.fill()
    _poly(ctx, [(31, -54 + B), (28, top + 5), (12, -66 + B)], shade(FELT, 0.72), outline=False)
    _seg(ctx, (-38, -54 + B), (31, -54 + B), 3.2, trim, outline=False)
    # yên da nhỏ trên nỉ
    _poly(ctx, [(-16, top - 5), (8, top - 5), (12, top + 1), (-18, top + 1)], LEATHER, lw=1.5)
    _seg(ctx, (-3, top + 2), (-4, -56 + B), 2, shade(LEATHER, 0.85), outline=False)


def draw(ctx, kit, anim="walk", ph=0.0, rider=None):
    """anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
    rider: hàm vẽ người cưỡi (gọi sau khi dịch tới yên) hoặc None."""
    ph = ph % 1.0
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    run = anim in ("run", "attack")
    moving = anim in ("walk", "run", "attack")
    s = math.sin(TAU * ph)
    k = 0.0
    if anim == "die":
        k = _ease(min(1.0, ph / 0.85))
    elif anim == "dead":
        k = 1.0
    if k > 0:
        bob = 0.0
    elif anim == "idle":
        bob = 0.8 * s
    elif moving:
        bob = (4.0 if run else 1.6) * abs(s)
    else:
        bob = 0.0
    B = -bob
    nod = 2.5 * math.cos(TAU * 2 * ph) if moving else 1.0 * s
    sway = (7.0 if run else 3.0) * s if anim != "idle" else 1.5 * s
    hx = 84 + (8 if anim == "attack" else 0)
    hy = -96 + (8 if anim == "attack" else 0) + nod + B

    ctx.save()
    ctx.set_source_rgba(0, 0, 0, 0.28)
    _ell_path(ctx, 8 + 6 * k, 0, 82 + 14 * k, 7 + 2 * k)
    ctx.fill()
    ctx.restore()

    ctx.save()
    if k > 0:
        ctx.scale(1.0, 1.0 - 0.68 * k)

    far_col = shade(COAT, 0.6)
    near_col = shade(COAT, 0.98)
    if run:
        offs = {"nf": 0.00, "nh": 0.10, "ff": 0.50, "fh": 0.60}
    else:
        offs = {"nf": 0.00, "nh": 0.50, "ff": 0.25, "fh": 0.75}

    feet = []
    for key, top, front in (("ff", (LEG_TOP_F - 8, LEG_TOP_Y + B), True),
                            ("fh", (LEG_TOP_H - 6, LEG_TOP_Y + B), False)):
        a, b = _leg_pose(anim, ph, offs[key], front, k)
        feet.append(_leg(ctx, top, far_col, a, b))

    _curve(ctx, (-58, -70 + B), (-88, -60 + B), (-90 + sway, -36), (-80 + sway, -10), 11, MANE)
    _curve(ctx, (-60, -66 + B), (-82, -52 + B), (-86 + sway * 1.3, -30), (-74 + sway * 1.3, -8), 4.5,
           mix(MANE, LIGHT, 0.3), outline=False)

    _neck_and_head(ctx, hx, hy, B, anim, trim, s)

    # thân
    _ell_path(ctx, BODY_CX, BODY_CY + B, BODY_RX, BODY_RY)
    _c(ctx, COAT); ctx.fill()
    ctx.save()
    _ell_path(ctx, BODY_CX, BODY_CY + B, BODY_RX, BODY_RY)
    ctx.clip()
    _ell(ctx, BODY_CX + 8, BODY_CY + 14 + B, BODY_RX * 1.05, BODY_RY * 0.75, shade(COAT, 0.62))
    _ell(ctx, BODY_CX - 16, BODY_CY - 9 + B, BODY_RX * 0.55, BODY_RY * 0.34, mix(COAT, LIGHT, 0.28))
    _seg(ctx, (BODY_CX - 46, BODY_CY - BODY_RY + 4 + B), (BODY_CX + 36, BODY_CY - BODY_RY + 4 + B),
         2.5, mix(COAT, LIGHT, 0.4), outline=False)
    ctx.restore()
    _ell_path(ctx, BODY_CX, BODY_CY + B, BODY_RX, BODY_RY)
    ctx.set_line_width(2.0); _c(ctx, OUTLINE); ctx.stroke()

    _saddle(ctx, B, trim)

    # chân gần + đùi/vai thon nối vào thân
    for key, top, front in (("nf", (LEG_TOP_F, LEG_TOP_Y + B), True),
                            ("nh", (LEG_TOP_H, LEG_TOP_Y + B), False)):
        a, b = _leg_pose(anim, ph, offs[key], front, k)
        feet.append(_leg(ctx, top, near_col, a, b))
        rot = 0.5 if front else -0.5
        _ell(ctx, top[0] + (2 if front else -2), top[1] - 6, 14, 11, near_col, rot=rot)
        _ell(ctx, top[0] + 3, top[1] - 1, 10, 7, shade(near_col, 0.82), rot=rot)
        _seg(ctx, (top[0] - 8, top[1] - 12), (top[0] + 2, top[1] - 15), 1.5, mix(near_col, LIGHT, 0.3), outline=False)
    for fx, fy in feet:
        if fy > -6 and k == 0:
            ctx.set_source_rgba(0, 0, 0, 0.22)
            _ell_path(ctx, fx + 3, 0, 8, 2.2); ctx.fill()

    if rider is not None and k < 0.3:
        ctx.save()
        ctx.translate(-2, -82 + B)
        rider(ctx)
        ctx.restore()

    ctx.restore()
