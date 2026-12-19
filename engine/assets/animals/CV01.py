# -*- coding: utf-8 -*-
"""CV01 – Voi chiến bọc giáp (cutout 2D, cairo).
Gốc = điểm chạm đất, mặt quay sang phải. 100 đơn vị = 1,8 m.
Ánh sáng: nguồn chính phía trên-trái (buổi sáng), bóng đổ về phía phải-dưới."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, draw_human

TAU = math.tau
META = {"id": "CV01", "ten": "Voi chiến bọc giáp", "height_m": 3.4}

BODY = (0.50, 0.48, 0.47)
IVORY = (0.95, 0.93, 0.85)
DARK = (0.08, 0.06, 0.05)
WOOD = (0.42, 0.28, 0.16)
LINE_ROUND = 1  # cairo.LINE_CAP_ROUND


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, fill, outline=True, lw=2.0, ang=0.0, alpha=1.0):
    """Ellipse đổ bóng: fill có thể là rgb hoặc cairo.Pattern."""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(math.radians(ang))
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    if isinstance(fill, cairo.Pattern):
        ctx.set_source(fill)
    else:
        _c(ctx, fill, alpha)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _grad(x0, y0, x1, y1, base):
    """Gradient khối: sáng ở trên-trái, tối dần về phải-dưới."""
    g = cairo.LinearGradient(x0, y0, x1, y1)
    g.add_color_stop_rgb(0.0, *mix(base, (1.0, 0.97, 0.90), 0.40))
    g.add_color_stop_rgb(0.45, *base)
    g.add_color_stop_rgb(0.85, *shade(base, 0.70))
    g.add_color_stop_rgb(1.0, *shade(base, 0.52))
    return g


def _gait(anim, ph):
    """Tham số chuyển động cho từng khung hình."""
    s = math.sin(TAU * ph)
    c2 = math.cos(TAU * ph * 2)
    g = dict(amp=0.0, bob=0.0, lean=0.0, head=0.0, lift=0.0, sway=0.0,
             flap=6.0 * math.sin(TAU * ph * 2), sy=1.0, rot=0.0,
             lunge=0.0, nod=0.0, tail=0.0, squash=0.0, rider_dip=0.0)
    if anim == "idle":
        g.update(bob=1.5 * abs(s), sway=8 * s, flap=8 * s, tail=10 * s, nod=1.5 * s)
    elif anim == "walk":
        # bước: thân nhấp nhô 2 lần/chu kỳ, đầu gật nhẹ, tai và đuôi đong đưa
        g.update(amp=22, bob=6.0 * abs(s), lean=1.5 * s, sway=14 * s, nod=5.0 * c2,
                 tail=16 * s, flap=12 * math.sin(TAU * ph + 0.6), rider_dip=3.0 * abs(s))
    elif anim == "run":
        g.update(amp=32, bob=11.0 * abs(s), lean=3.0, sway=18 * s, nod=7 * c2,
                 tail=22 * s, flap=16 * math.sin(TAU * ph + 0.6), squash=0.04 * abs(s),
                 rider_dip=5 * abs(s))
    elif anim == "attack":            # húc: lao tới, cúi đầu, ngà chĩa tới
        k = min(1.0, ph / 0.5)
        back = 0.0 if ph < 0.5 else (ph - 0.5) / 0.5
        g.update(amp=24 * (1 - 0.4 * k), bob=6 * abs(s), lean=6 * k,
                 head=22 * k, lift=-40 * k * (1 - ph) if ph > 0.5 else -40 * k,
                 sway=-12 * k * s, flap=14 * s, lunge=18 * k * (1 - back),
                 tail=20 * k, squash=0.05 * k, rider_dip=6 * k)
    elif anim == "die":              # đổ nghiêng sang trái, hông xẹp xuống đất
        k = min(1.0, ph * 1.2)
        g.update(sy=1 - 0.55 * k, rot=-7 * k, head=30 * k, flap=0.0)
    elif anim == "dead":
        g.update(sy=0.45, rot=-7, head=30, flap=0.0)
    return g


def _shadow(ctx, wide, alpha):
    """Bóng đổ mềm dưới chân, lệch nhẹ về phải theo nguồn sáng."""
    ctx.save()
    ctx.translate(8, -2)
    ctx.scale(wide, 20)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, alpha)
    ctx.fill()


def _contact(ctx, x, wide):
    """Bóng tiếp xúc đậm ngay dưới chân để voi bám đất."""
    _ell(ctx, x + 6, -4, wide, 7, (0.05, 0.04, 0.03), outline=False, alpha=0.55)


def _leg(ctx, x, top_y, a, col, lit=True):
    """Chân hai khúc có khớp gối. Pha đứng (a<0): bàn chân bám đất.
    Pha bước (a>0): bàn chân được nhấc lên và gối nâng cao."""
    rad = math.radians(a)
    L0 = -top_y
    fx = x + 0.9 * L0 * math.sin(rad)
    lift = 16 * max(0.0, math.sin(rad))           # chỉ nhấc khi đưa chân tới
    foot = (fx, -lift)
    knee = ((x + fx) / 2 + 4 * math.cos(rad), (top_y + foot[1]) / 2 - 12 * abs(math.sin(rad)))
    top = (x, top_y)
    _seg(ctx, top, knee, 32, shade(col, 0.82))
    _seg(ctx, knee, foot, 28, shade(col, 0.82))
    if lit:
        _seg(ctx, (top[0] - 7, top[1]), (knee[0] - 7, knee[1]), 8,
             mix(col, (1, 1, 1), 0.22), outline=False)
        _seg(ctx, (knee[0] - 6, knee[1]), (foot[0] - 6, foot[1]), 7,
             mix(col, (1, 1, 1), 0.18), outline=False)
        _seg(ctx, (top[0] + 10, top[1]), (knee[0] + 10, knee[1]), 7,
             shade(col, 0.60), outline=False)
    # đệm chân và móng: tối, có điểm sáng trên-trái
    _ell(ctx, foot[0] + 4, foot[1] - 4, 24, 9, shade(col, 0.55), lw=1.5)
    _ell(ctx, foot[0] + 8, foot[1] - 7, 9, 4, mix(col, (1, 1, 1), 0.22), outline=False)
    for k in (-10, 2, 14):
        _circle(ctx, foot[0] + k, foot[1] - 1, 2.2, shade(col, 0.4), outline=False)


def _caparison(ctx, b, cloth, trim):
    """Tấm phủ đỏ có viền vàng, mép dưới hình răng cưa."""
    top = [(-128, -262 - b), (-20, -274 - b), (60, -270 - b), (116, -252 - b)]
    bottom = []
    for i in range(9):
        x = 112 - i * 29
        y = -166 - b + (10 if i % 2 else 0)
        bottom.append((x, y))
    _poly(ctx, top + bottom, cloth, lw=2.2)
    _poly(ctx, [(-110, -258 - b), (-20, -268 - b), (30, -262 - b), (-40, -250 - b)],
          mix(cloth, (1, 0.9, 0.8), 0.18), outline=False)
    for p, q in zip(bottom, bottom[1:]):
        _seg(ctx, p, q, 3, trim, outline=False)
    for i in range(1, len(bottom), 2):
        _circle(ctx, bottom[i][0], bottom[i][1] - 4, 3, trim, outline=False)
    for i in range(3):
        cx = -60 + i * 60
        _poly(ctx, [(cx, -236 - b), (cx + 14, -224 - b), (cx, -212 - b), (cx - 14, -224 - b)],
              mix(cloth, trim, 0.45), outline=False)


def _chest_plate(ctx, b, giap, trim):
    """Giáp ngực bằng đồng, ghép đinh tán."""
    pts = [(62, -246 - b), (116, -232 - b), (118, -176 - b), (90, -140 - b), (62, -170 - b)]
    _poly(ctx, pts, giap, lw=2.0)
    _seg(ctx, (74, -226 - b), (106, -214 - b), 2, shade(giap, 0.6), outline=False)
    _seg(ctx, (68, -236 - b), (84, -150 - b), 3, mix(giap, (1, 1, 0.9), 0.35), outline=False)
    for (x, y) in [(76, -220 - b), (98, -206 - b), (80, -186 - b), (100, -170 - b)]:
        _circle(ctx, x, y, 2.6, trim, outline=False)


def _chanfron(ctx, hx, hy, giap, trim, cloth):
    """Mặt nạ đồng che trán và má voi, có núm trung tâm."""
    bronze = mix(giap, (0.9, 0.74, 0.35), 0.35)
    rel = [(-22, -42), (18, -46), (36, -28), (40, -4), (28, 14), (4, 14), (-26, -8)]
    _poly(ctx, [(hx + dx, hy + dy) for dx, dy in rel], bronze, lw=2.0)
    _poly(ctx, [(hx - 18, hy - 40), (hx + 12, hy - 43), (hx + 2, hy - 30), (hx - 20, hy - 30)],
          mix(bronze, (1, 1, 1), 0.35), outline=False)
    _seg(ctx, (hx + 8, hy - 34), (hx + 10, hy + 6), 2, shade(bronze, 0.6), outline=False)
    _circle(ctx, hx + 8, hy - 18, 6, trim, lw=1.2)
    _circle(ctx, hx + 8, hy - 18, 3, cloth, outline=False)
    _seg(ctx, (hx - 16, hy + 2), (hx + 26, hy + 2), 2, trim, outline=False)


def _howdah(ctx, b, ao, cloth, trim):
    """Bành gỗ có mái cong, cột và cờ nhỏ; lính ngồi bên trong."""
    base = [(-62, -272 - b), (52, -272 - b), (46, -252 - b), (-56, -252 - b)]
    _poly(ctx, [(-50, -250 - b), (60, -250 - b), (66, -240 - b), (-42, -238 - b)],
          mix(cloth, (0, 0, 0), 0.45), outline=False)
    _poly(ctx, base, WOOD, lw=2.0)
    _poly(ctx, [(-62, -252 - b), (52, -252 - b), (50, -236 - b), (-60, -236 - b)], ao, lw=1.8)
    _seg(ctx, (-60, -237 - b), (50, -237 - b), 3, trim, outline=False)
    for x in (-56, 46):
        _seg(ctx, (x, -272 - b), (x - 2, -326 - b), 5, WOOD)
    _seg(ctx, (-56, -300 - b), (46, -300 - b), 2.5, WOOD, outline=False)
    _poly(ctx, [(-76, -322 - b), (-20, -330 - b), (60, -324 - b), (64, -320 - b),
                (50, -336 - b), (-60, -340 - b), (-80, -330 - b)], cloth, lw=2.0)
    _seg(ctx, (-76, -322 - b), (62, -322 - b), 3, trim, outline=False)
    for x in (-66, 56):
        _seg(ctx, (x, -330 - b), (x + 4, -310 - b), 2, trim, outline=False)


def _head(ctx, hx, hy, anim, skin, giap, trim, cloth, flap, lift, sway):
    # tai lớn phía sau, đung đưa theo flap
    _ell(ctx, hx - 38, hy - 2, 40, 56, shade(BODY, 0.90), ang=flap)
    _ell(ctx, hx - 38, hy - 2, 24, 40, shade(BODY, 0.70), outline=False, ang=flap)
    # đầu, ánh sáng trên-trái
    _ell(ctx, hx, hy, 50, 44, _grad(hx - 50, hy - 44, hx + 50, hy + 44, skin))
    _ell(ctx, hx - 14, hy - 22, 18, 9, (1, 1, 1), outline=False, ang=-20, alpha=0.18)
    _chanfron(ctx, hx, hy, giap, trim, cloth)
    _circle(ctx, hx + 40, hy - 18, 4, DARK, outline=False)
    _circle(ctx, hx + 41, hy - 19, 1.2, (1, 1, 1), outline=False)
    dip = 5 if anim == "attack" else 0
    _seg(ctx, (hx + 30, hy - 30), (hx + 46, hy - 26 + dip), 3, DARK, outline=False)
    tip = (hx + 98, hy + 52)
    _seg(ctx, (hx + 36, hy + 14), tip, 9, IVORY)
    _seg(ctx, (hx + 40, hy + 12), (hx + 72, hy + 30), 2.5, (1, 1, 1), outline=False)
    _circle(ctx, tip[0], tip[1], 4, trim, lw=1.2)
    start = (hx + 44, hy + 12)
    c1 = (hx + 80, hy + 40 + lift * 0.4)
    c2 = (hx + 70 + sway * 0.5, hy + 100 + lift * 0.7)
    end = (hx + 52 + sway, hy + 140 + lift)
    ctx.move_to(*start)
    ctx.curve_to(c1[0], c1[1], c2[0], c2[1], end[0], end[1])
    ctx.set_line_cap(LINE_ROUND)
    ctx.set_line_width(26)
    _c(ctx, OUTLINE)
    ctx.stroke_preserve()
    ctx.set_line_width(20)
    _c(ctx, shade(BODY, 0.95))
    ctx.stroke()
    ctx.move_to(*start)
    ctx.curve_to(c1[0] + 4, c1[1] - 2, c2[0] + 4, c2[1] - 2, end[0] + 2, end[1])
    ctx.set_line_width(5)
    _c(ctx, mix(BODY, (1, 1, 1), 0.30))
    ctx.stroke()
    _circle(ctx, end[0], end[1], 6, shade(BODY, 0.9), lw=1.5)


def _tail(ctx, b, col, swish):
    ctx.move_to(-126, -250 - b)
    ctx.curve_to(-152, -226 - b, -156 + swish, -180 - b, -150 + swish, -140)
    ctx.set_line_cap(LINE_ROUND)
    ctx.set_line_width(7)
    _c(ctx, OUTLINE)
    ctx.stroke_preserve()
    ctx.set_line_width(4)
    _c(ctx, col)
    ctx.stroke()
    _circle(ctx, -150 + swish, -136, 8, DARK, outline=False)


def draw(ctx, kit, anim="walk", ph=0.0, rider=None):
    """Vẽ voi bọc giáp. rider: hàm vẽ người cưỡi quản tượng (nhận ctx đã translate) hoặc None."""
    kit = kit or {}
    ph = ph % 1.0
    g = _gait(anim, ph)
    cloth = hex2rgb(kit.get("mau_co", "#B71C1C"))
    ao = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    giap = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    skin = BODY
    b = g["bob"]
    sy = g["sy"]

    ctx.save()
    _shadow(ctx, 230 + 40 * (1 - sy), 0.30)
    ctx.translate(g["lunge"], 0)
    ctx.scale(1.0 + g["squash"], sy * (1 - g["squash"]))
    ctx.rotate(math.radians(g["rot"] + g["lean"]))

    # chân xa (tối hơn, nằm sau thân). Đi chéo: trước-trái + sau-phải cùng pha.
    far_col = shade(BODY, 0.72)
    for x, off in ((-75, 0.5), (65, 0.0)):
        a = g["amp"] * math.sin(TAU * (ph + off))
        _leg(ctx, x, -130 - b, a, far_col, lit=False)

    _tail(ctx, b, shade(BODY, 0.75), g["tail"])

    # thân: ellipse gradient + vùng tối dưới bụng + vệt sáng viền trên
    body_grad = _grad(-110, -290 - b, 120, -110 - b, BODY)
    _ell(ctx, 0, -200 - b, 130, 82, body_grad)
    _ell(ctx, 0, -150 - b, 118, 26, shade(BODY, 0.45), outline=False, alpha=0.45)
    _ell(ctx, -40, -262 - b, 70, 16, (1, 1, 1), outline=False, ang=-6, alpha=0.14)

    # chân gần (cùng pha chéo với chân xa đối diện)
    for x, off in ((-60, 0.0), (82, 0.5)):
        a = g["amp"] * math.sin(TAU * (ph + off))
        _leg(ctx, x, -130 - b, a, BODY)

    _caparison(ctx, b, cloth, trim)
    _chest_plate(ctx, b, giap, trim)

    hx = 152
    hy = -236 - b + g["head"] + g["nod"]
    _head(ctx, hx, hy, anim, skin, giap, trim, cloth,
          g["flap"], g["lift"], g["sway"])

    # bành và lính: cỡ lớn hơn để đọc được mặt và vũ khí; nhấp nhô theo bước
    _howdah(ctx, b, ao, cloth, trim)
    seat_y = -262 - b + g["rider_dip"]
    if anim not in ("dead",):
        for i, (x, unit) in enumerate(((-30, "archer"), (20, "spear"))):
            ctx.save()
            ctx.translate(x, seat_y)
            draw_human(ctx, kit, unit, "idle", (ph + 0.2 * i) % 1, 1.05, seated=True)
            ctx.restore()

    # quản tượng trên cổ
    ctx.save()
    ctx.translate(118, -282 - b + 16 + g["head"] * 0.3 + g["rider_dip"])
    if callable(rider):
        rider(ctx)
    else:
        draw_human(ctx, kit, "spear", "idle", (ph + 0.5) % 1, 1.05, seated=True)
    ctx.restore()

    ctx.restore()
    _contact(ctx, -60, 40)
    _contact(ctx, 82, 40)
