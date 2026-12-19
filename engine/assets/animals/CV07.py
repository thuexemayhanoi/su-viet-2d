# -*- coding: utf-8 -*-
"""CV07 - Ngựa Mông Cổ (engine_type: horse_mongol), vẽ bằng cairo theo kiểu cắt giấy.
Thân thấp, chắc; cổ cong nối liền thân; bờm và đuôi thành sợi; nỉ yên chàm ôm lưng.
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
BODY_CX, BODY_CY, BODY_RX, BODY_RY = -4.0, -52.0, 62.0, 23.0
LEG_TOP_F, LEG_TOP_H, LEG_TOP_Y = 34.0, -42.0, -36.0


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _lerp(p, q, t):
    return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)


def _ell_path(ctx, cx, cy, rx, ry):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()


def _ell(ctx, cx, cy, rx, ry, rgb, outline=False, lw=2.0):
    _ell_path(ctx, cx, cy, rx, ry)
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


def _leg_pose(anim, ph, off, front, k):
    """Trả (góc thượng cẳng độ, độ gập khớp độ) cho một chân."""
    if k > 0:                        # đang đổ: chân duỗi ra hai bên
        return (46.0 * k if front else -46.0 * k), 0.0
    th = TAU * (ph + off)
    if anim == "idle":
        return 2.0 * math.sin(th), 0.0
    if anim == "walk":
        # chân nâng: gập khớp; chân chạm: thẳng
        lift = max(0.0, math.cos(th))
        return 14.0 * math.sin(th), 34.0 * lift * lift
    if anim in ("run", "attack"):
        lift = max(0.0, math.cos(th))
        return 34.0 * math.sin(th), 58.0 * lift
    return 0.0, 0.0


def _leg(ctx, top, col, a, b, hi):
    """Chân gồm thượng cẳng, cẳng, móng; hi = mức sáng mặt trước (0..1)."""
    knee = _pt(top, a, 18)
    foot = _pt(knee, a - b, 16)
    _seg(ctx, top, knee, 10, col)
    _seg(ctx, knee, foot, 7.5, col)
    # cạnh sáng bên trước (nguồn trái-trên)
    _seg(ctx, _pt(top, a, 3), _pt(knee, a, -2), 2.0, mix(col, (1, 0.95, 0.85), 0.3 * hi), outline=False)
    fx, fy = foot
    _poly(ctx, [(fx - 4.5, fy - 3), (fx + 5.5, fy - 3), (fx + 5, fy + 2), (fx - 4.5, fy + 2)], MANE, lw=1.0)


def _neck_and_head(ctx, hx, hy, B, anim, trim):
    attack = anim == "attack"
    # cổ cong: sống lưng cổ lên, bụng cổ xuống; nối vào vai
    crest = [(14, -72 + B), (30, -100 + B), (hx - 18, hy - 14)]
    under = [(hx - 8, hy + 12), (60, -88 + B), (46, -56 + B), (28, -46 + B)]
    _poly(ctx, [(14, -72 + B), (30, -100 + B), (hx - 18, hy - 14), (hx - 8, hy + 12),
                (60, -88 + B), (46, -56 + B), (28, -46 + B)], COAT)
    # bóng cổ: dải tối phía bụng cổ (ánh sáng từ trái-trên)
    _poly(ctx, [(34, -58 + B), (hx - 10, hy + 4), (hx - 8, hy + 12), (60, -88 + B), (46, -56 + B)],
          shade(COAT, 0.80), outline=False)
    # bờm: sợi tóc cong xuôi về sau theo gió
    p0, p1 = _lerp(crest[0], crest[1], 0.2), _lerp(crest[1], crest[2], 0.9)
    for i in range(7):
        t = i / 6.0
        sx, sy = _lerp(p0, p1, t)
        drift = (-10 - 2 * i) if not attack else (-6 - i)
        _curve(ctx, (sx, sy), (sx + drift * 0.4, sy - 4), (sx + drift, sy - 2), (sx + drift * 1.4, sy + 6 + i * 0.6),
               3.6 - 0.25 * i, MANE, outline=False)
    # đầu ngựa: dài, mõm thon, hàm dưới
    head = [(hx - 12, hy - 10), (hx - 2, hy - 12), (hx + 10, hy - 7), (hx + 22, hy - 1),
            (hx + 27, hy + 4), (hx + 23, hy + 9), (hx + 8, hy + 10), (hx - 4, hy + 13), (hx - 12, hy + 6)]
    _poly(ctx, head, COAT)
    _poly(ctx, [(hx + 4, hy + 1), (hx + 24, hy + 1), (hx + 22, hy + 9), (hx + 8, hy + 10)], shade(COAT, 0.85), outline=False)
    # mũi, mắt, tai
    _circle(ctx, hx + 25, hy + 4, 1.3, DARK, outline=False)
    _circle(ctx, hx + 6, hy - 3, 2.0, (0.95, 0.92, 0.85), outline=False)
    _circle(ctx, hx + 6, hy - 3, 1.2, DARK, outline=False)
    if attack:
        _seg(ctx, (hx + 2, hy - 7), (hx + 10, hy - 6), 1.3, DARK, outline=False)
    tipy = hy - 16 if attack else hy - 24
    tipx = hx - 14 if attack else hx - 10
    _poly(ctx, [(hx - 9, hy - 10), (tipx, tipy), (hx - 2, hy - 13)], COAT, lw=1.5)
    _seg(ctx, (hx - 7, hy - 11), (tipx + 1, tipy + 3), 1.2, MANE, outline=False)
    # bờm trán
    _circle(ctx, hx - 5, hy - 13, 4.0, MANE, outline=False)
    _circle(ctx, hx - 1, hy - 14, 3.0, MANE, outline=False)
    # dây cương đồng (màu mau_vien)
    _seg(ctx, (hx - 8, hy - 1), (hx + 14, hy + 5), 1.6, MANE, outline=False)
    _circle(ctx, hx + 12, hy + 3, 1.8, trim, outline=False)


def draw(ctx, kit, anim="walk", ph=0.0, rider=None):
    """Gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
    anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
    rider: hàm vẽ người cưỡi (gọi sau khi dịch tới yên) hoặc None; bỏ qua khi đổ/đã chết."""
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

    hx = 80 + (8 if anim == "attack" else 0)
    hy = -94 + (8 if anim == "attack" else 0) + nod + B

    # bóng đổ: nguồn trái-trên nên bóng lệch về phải, co khi đổ
    ctx.save()
    ctx.set_source_rgba(0, 0, 0, 0.28)
    _ell_path(ctx, 8 + 6 * k, 0, 80 + 14 * k, 7 + 2 * k)
    ctx.fill()
    ctx.restore()

    ctx.save()
    if k > 0:
        ctx.scale(1.0, 1.0 - 0.68 * k)

    far_col = shade(COAT, 0.62)
    near_col = shade(COAT, 0.98)
    # nhịp bước: chéo (front-near với hind-far) như ngựa đi thật
    if run:
        offs = {"nf": 0.00, "nh": 0.10, "ff": 0.50, "fh": 0.60}
    else:
        offs = {"nf": 0.00, "nh": 0.50, "ff": 0.25, "fh": 0.75}

    for key, top, front in (
        ("ff", (LEG_TOP_F - 5, LEG_TOP_Y + B), True),
        ("fh", (LEG_TOP_H - 3, LEG_TOP_Y + B), False),
    ):
        a, b = _leg_pose(anim, ph, offs[key], front, k)
        _leg(ctx, top, far_col, a, b, 0.0)

    # đuôi: nhiều sợi bay theo nhịp
    _curve(ctx, (-58, -66 + B), (-86, -54 + B), (-88 + sway, -36), (-78 + sway, -18), 12, MANE)
    _curve(ctx, (-60, -62 + B), (-80, -44 + B), (-84 + sway * 1.3, -26), (-70 + sway * 1.3, -8), 5, shade(MANE, 1.4), outline=False)

    _neck_and_head(ctx, hx, hy, B, anim, trim)

    # thân: tô phẳng, sáng trái-trên, bóng bụng tối phía phải-dưới
    _ell_path(ctx, BODY_CX, BODY_CY + B, BODY_RX, BODY_RY)
    _c(ctx, COAT); ctx.fill()
    ctx.save()
    _ell_path(ctx, BODY_CX, BODY_CY + B, BODY_RX, BODY_RY)
    ctx.clip()
    _ell(ctx, BODY_CX + 8, BODY_CY + 14 + B, BODY_RX * 1.05, BODY_RY * 0.75, shade(COAT, 0.62))
    _ell(ctx, BODY_CX - 16, BODY_CY - 10 + B, BODY_RX * 0.55, BODY_RY * 0.36, mix(COAT, (1.0, 0.95, 0.8), 0.28))
    _seg(ctx, (BODY_CX - 44, BODY_CY - BODY_RY + 5 + B), (BODY_CX + 34, BODY_CY - BODY_RY + 5 + B),
         2.5, shade(COAT, 0.72), outline=False)
    ctx.restore()
    _ell_path(ctx, BODY_CX, BODY_CY + B, BODY_RX, BODY_RY)
    ctx.set_line_width(2.0); _c(ctx, OUTLINE); ctx.stroke()

    # nỉ yên chàm ôm lưng: bóng đổ dưới nỉ, mặt trên sáng hơn
    _ell(ctx, -6, -74 + B, 36, 8, shade(COAT, 0.5))
    pad = [(-36, -84 + B), (-4, -88 + B), (26, -84 + B), (30, -62 + B), (-38, -60 + B)]
    _poly(ctx, pad, FELT, lw=1.5)
    _poly(ctx, [(-34, -83 + B), (-4, -87 + B), (24, -83 + B), (-16, -78 + B)],
          mix(FELT, (1, 1, 1), 0.18), outline=False)
    _seg(ctx, (-38, -60 + B), (30, -62 + B), 3.2, trim, outline=False)
    _poly(ctx, [(-18, -90 + B), (10, -90 + B), (14, -83 + B), (-20, -83 + B)], LEATHER, lw=1.5)
    _seg(ctx, (-2, -84 + B), (-4, -62 + B), 2, shade(LEATHER, 0.85), outline=False)

    # chân gần (sáng hơn)
    for key, top, front in (
        ("nf", (LEG_TOP_F, LEG_TOP_Y + B), True),
        ("nh", (LEG_TOP_H, LEG_TOP_Y + B), False),
    ):
        a, b = _leg_pose(anim, ph, offs[key], front, k)
        _leg(ctx, top, near_col, a, b, 1.0)

    if rider is not None and k < 0.3:
        ctx.save()
        ctx.translate(-2, -86 + B)
        rider(ctx)
        ctx.restore()

    ctx.restore()
