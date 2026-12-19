# -*- coding: utf-8 -*-
"""CV01 - Voi chiến bọc giáp (armored war elephant), cutout 2D bằng cairo.

Gốc tọa độ = điểm chạm đất, quay mặt sang phải. 100 đơn vị = 1,8 m.
Ánh sáng: một nguồn chính từ phía trên-bên trái (buổi sáng); mặt phải và bụng tối hơn,
bóng đổ lệch về bên phải. Bành có 3 chỗ ngồi; chỗ đầu tiên dành cho rider() nếu được truyền vào.
Không dùng chữ Latin, không máu me, không random toàn cục.
"""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, draw_human

META = {"id": "CV01", "ten": "Voi chiến bọc giáp", "height_m": 3.4}

TAU = math.tau
BODY = (0.49, 0.47, 0.46)
IVORY = (0.95, 0.93, 0.85)
WOOD = (0.45, 0.25, 0.10)
SKIN_IN = (0.62, 0.45, 0.42)       # trong tai, lòng vòi


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=2.5, a=1.0, rot=0.0):
    """Ellipse qua transform tạm; nét không bị co giãn."""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(math.radians(rot))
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


def _pose(anim, ph):
    """Tham số chuyển động một khung hình. ph trong [0, 1)."""
    s = math.sin(TAU * ph)
    c = math.cos(TAU * ph)
    p = dict(bob=0.0, amp=0.0, lift=0.0, ram=0.0, roar=0.0, trunk=0.2,
             ears=6.0 * s, tail=10.0 * math.sin(TAU * ph * 2), fall=0.0,
             lean=0.0, step=0.0)
    if anim == "idle":
        p["bob"] = 1.2 * abs(s)
        p["trunk"] = 0.2 + 0.08 * s
        p["ears"] = 4.0 * s
    elif anim in ("walk", "run"):
        run = anim == "run"
        p["amp"] = 30.0 if run else 15.0
        p["lift"] = 16.0 if run else 7.0
        p["bob"] = (7.0 if run else 3.0) * abs(s)
        p["lean"] = 2.0 if run else 0.0
        p["trunk"] = 0.25 + 0.12 * s
        p["ears"] = (12.0 if run else 6.0) * s
        p["tail"] = (16.0 if run else 10.0) * s
    elif anim == "attack":
        # 0..0.5: hạ đầu lao tới (húc); 0.55..0.95: rống vòi lên
        k = math.sin(math.pi * min(1.0, ph / 0.5)) ** 2 if ph < 0.5 else 0.0
        p["ram"] = k
        p["lean"] = 6.0 * k
        p["amp"] = 10.0 * k + 3.0
        p["lift"] = 10.0 * k
        if 0.55 < ph < 0.95:
            p["roar"] = math.sin(math.pi * (ph - 0.55) / 0.4)
        p["trunk"] = 0.1
        p["ears"] = 14.0 * math.sin(TAU * ph * 3)
        p["tail"] = 14.0 * s
    elif anim == "die":
        p["fall"] = min(1.0, ph * 1.3)
        p["trunk"] = 0.1
        p["ears"] = 0.0
    elif anim == "dead":
        p["fall"] = 1.0
        p["trunk"] = 0.0
        p["ears"] = 0.0
        p["tail"] = 0.0
    return p


def _trunk(ctx, hx, hy, r, sway, col):
    """Vòi cong; r = 0 cuộn xuống, r = 1 vươn thẳng lên."""
    base = (hx + 35, hy + 20)
    c1 = (hx + 70, hy + 60 - 100 * r)
    c2 = (hx + 60 + sway, hy + 120 - 180 * r)
    tip = (hx + 75 + sway, hy + 160 - 200 * r)
    ctx.move_to(*base)
    ctx.curve_to(c1[0], c1[1], c2[0], c2[1], tip[0], tip[1])
    ctx.set_line_cap(1)
    ctx.set_line_width(27)
    _c(ctx, OUTLINE)
    ctx.stroke_preserve()
    ctx.set_line_width(23)
    _c(ctx, col)
    ctx.stroke()
    # vệt sáng ở mặt trên-trái (nguồn sáng) và nếp vòi
    ctx.move_to(*base)
    ctx.curve_to(c1[0] - 5, c1[1] - 3, c2[0] - 5, c2[1] - 3, tip[0] - 5, tip[1] - 3)
    ctx.set_line_width(5)
    _c(ctx, mix(col, (1, 1, 1), 0.25), 0.9)
    ctx.stroke()
    for t in (0.35, 0.6, 0.85):
        x = base[0] * (1 - t) ** 2 + 2 * c1[0] * t * (1 - t) + 2 * c2[0] * t * t * 0 + tip[0] * t
        y = base[1] * (1 - t) + tip[1] * t
        _seg(ctx, (x - 6, y), (x + 6, y), 1.2, shade(col, 0.6), outline=False)
    _ell(ctx, tip[0], tip[1], 7, 6, shade(col, 0.6), lw=1.5)
    return tip


def _leg(ctx, top, swing, lift, col, far=False):
    """Chân trụ có khớp gối, bàn chân ellipse và móng."""
    foot = (top[0] + swing, -lift)
    knee = ((top[0] + foot[0]) / 2 + (-5 if not far else 5), (top[1] + foot[1]) / 2 - 2)
    _seg(ctx, top, knee, 30, col)
    _seg(ctx, knee, foot, 24, shade(col, 0.96))
    # nếp da gối nhạt ở mặt trên-trái
    _seg(ctx, (knee[0] - 6, knee[1]), (knee[0] - 6, knee[1] + 10), 2, mix(col, (1, 1, 1), 0.2), outline=False)
    _ell(ctx, foot[0] + 4, foot[1] - 3, 21, 9, shade(col, 0.88), lw=2)
    for dx in (-10, -2, 6):
        _circle(ctx, foot[0] + dx, foot[1] - 1, 1.8, (0.18, 0.15, 0.13), outline=False)


def _armor_plates(ctx, hx, hy, metal, gold):
    """Mảng giáp trán hình khiên, đinh đồng, mặt tối bên phải."""
    pts = [(hx - 8, hy - 48), (hx + 22, hy - 40), (hx + 38, hy - 10),
           (hx + 30, hy + 14), (hx + 5, hy + 6), (hx - 14, hy - 22)]
    _poly(ctx, pts, metal, lw=2)
    _poly(ctx, [(hx + 22, hy - 40), (hx + 38, hy - 10), (hx + 30, hy + 14), (hx + 18, hy - 6)],
          shade(metal, 0.7), outline=False)
    _seg(ctx, (hx - 6, hy - 40), (hx + 14, hy - 34), 2, mix(metal, (1, 1, 1), 0.35), outline=False)
    _circle(ctx, hx + 12, hy - 18, 4.5, gold, lw=1.5)
    for (x, y) in ((hx + 4, hy - 36), (hx + 24, hy - 26), (hx + 30, hy - 4), (hx - 4, hy - 8)):
        _circle(ctx, x, y, 1.8, gold, outline=False)


def _chest_plate(ctx, hx, hy, metal, gold):
    """Giáp ngực (peytral): hàng vảy hình cung, viền đồng."""
    pts = [(hx - 2, hy - 44), (hx + 28, hy - 40), (hx + 34, hy + 10), (hx + 12, hy + 40), (hx - 16, hy + 20)]
    _poly(ctx, pts, metal, lw=2)
    for row in range(4):
        for col in range(3):
            x = hx + 6 + col * 9 + (row % 2) * 4.5
            y = hy - 28 + row * 14
            ctx.arc(x, y, 5, 0, math.pi)
            ctx.set_line_width(1.2)
            _c(ctx, shade(metal, 0.62))
            ctx.stroke()
    _seg(ctx, (hx - 2, hy - 42), (hx + 12, hy + 38), 2, gold, outline=False)


def _caparison(ctx, cloth, gold, bob):
    """Tấm phủ đỏ: mặt phải tối, hoa văn thoi và vảy vàng viền dưới."""
    y0, y1 = -242 - bob, -158 - bob
    _poly(ctx, [(-86, y0), (62, y0), (78, y1), (-96, y1)], cloth, lw=2.5)
    _poly(ctx, [(20, y0), (62, y0), (78, y1), (20, y1)], shade(cloth, 0.72), outline=False)
    _seg(ctx, (-88, y0 + 6), (66, y0 + 6), 4, gold, outline=False)
    for i in range(4):
        cx, cy = -62 + i * 36, y0 + 36
        _poly(ctx, [(cx, cy - 10), (cx + 7, cy), (cx, cy + 10), (cx - 7, cy)], gold, outline=False)
    for i in range(8):
        _circle(ctx, -82 + i * 20, y1 - 2, 5, gold, outline=False)
        _circle(ctx, -82 + i * 20, y1 - 2, 2.2, shade(cloth, 0.6), outline=False)


def _bulge(ctx, body_col, bob):
    """Thân: nền tối, khối sáng lệch trái-trên, bụng tối."""
    _ell(ctx, 0, -175 - bob, 130, 80, shade(body_col, 0.82), lw=2.5)
    _ell(ctx, -10, -182 - bob, 118, 66, body_col, outline=False)
    _ell(ctx, -26, -212 - bob, 84, 15, mix(body_col, (1, 1, 1), 0.3), outline=False)
    _ell(ctx, 40, -128 - bob, 80, 14, shade(body_col, 0.6), outline=False, a=0.55)


def _howdah(ctx, kit, bob, rider, anim, ph):
    """Bành gỗ 3 chỗ; chỗ đầu gọi rider(), các chỗ khác là lính."""
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    yb = -258 - bob
    _poly(ctx, [(-64, yb), (58, yb), (52, yb + 26), (-58, yb + 26)], WOOD, lw=2)
    _seg(ctx, (-64, yb), (58, yb), 4, trim)
    for x in (-64, 58):
        _seg(ctx, (x, yb), (x, yb - 22), 5, WOOD)
    _seg(ctx, (-60, yb - 22), (54, yb - 22), 3, trim, outline=False)
    for i, sx in enumerate((-48, -2, 44)):
        ctx.save()
        ctx.translate(sx, yb - 3)
        ctx.scale(0.9, 0.9)
        if i == 0 and rider is not None:
            rider(ctx)
        else:
            unit = "archer" if i == 0 else "spear"
            act = "attack" if anim == "attack" else "idle"
            draw_human(ctx, kit, unit, act, (ph + i * 0.3) % 1, 1.0, seated=True)
        ctx.restore()
    # bóng đổ của người cưỡi trên sàn bành
    _ell(ctx, -2, yb + 24, 70, 5, (0, 0, 0), outline=False, a=0.3)
    _poly(ctx, [(-64, yb + 26), (58, yb + 26), (52, yb + 40), (-58, yb + 40)], shade(WOOD, 0.8), lw=2)
    _seg(ctx, (-58, yb + 32), (52, yb + 32), 2, armor, outline=False)


def draw(ctx, kit, anim="walk", ph=0.0, rider=None):
    """Gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
       anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
       rider: hàm rider(ctx) vẽ người cưỡi ở chỗ ngồi đầu tiên, hoặc None."""
    ph = ph % 1.0
    p = _pose(anim, ph)
    bob, fall = p["bob"], p["fall"]
    cloth = hex2rgb(kit.get("mau_co", "#B71C1C"))
    gold = hex2rgb(kit.get("mau_vien", "#FFC107"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    metal = mix(armor, (0.55, 0.55, 0.58), 0.35)
    dark = shade(BODY, 0.78)

    ctx.save()
    # bóng đổ: lệch về phải (nguồn sáng trái), co lại khi ngã
    _ell(ctx, 30 + 20 * fall, 1, 170 * (1 - 0.3 * fall), 15 * (1 - 0.4 * fall), (0, 0, 0), outline=False, a=0.28)

    if fall > 0:
        ctx.translate(60, 0)
        ctx.rotate(-fall * math.pi / 2 * 0.98)
        ctx.translate(-60, 0)
    if p["lean"]:
        ctx.translate(0, -60)
        ctx.rotate(math.radians(p["lean"]))
        ctx.translate(0, 60)

    # đuôi có chùm lông
    tail_end = (-142, -120 - bob + p["tail"])
    _seg(ctx, (-125, -185 - bob), tail_end, 5, dark)
    _circle(ctx, tail_end[0], tail_end[1], 5, (0.12, 0.09, 0.08), outline=False)

    # hai chân xa (tối hơn), pha lệch 0.5 so với chân gần
    for x, off in ((-75, 0.5), (65, 0.0)):
        t = TAU * (ph + off)
        swing = p["amp"] * math.sin(t)
        lift = p["lift"] * max(0.0, -math.cos(t))
        _leg(ctx, (x, -120 - bob), swing, lift, dark, far=True)

    _bulge(ctx, BODY, bob)
    _caparison(ctx, cloth, gold, bob)
    _chest_plate(ctx, 78, -186 - bob, metal, gold)

    # hai chân gần: đường chéo (trái-trước + phải-sau)
    for x, off in ((-60, 0.0), (82, 0.5)):
        t = TAU * (ph + off)
        swing = p["amp"] * math.sin(t) + (6 * p["ram"] if x > 0 else 0)
        lift = p["lift"] * max(0.0, -math.cos(t))
        _leg(ctx, (x, -120 - bob), swing, lift, BODY)

    # đầu: hạ thấp và tiến tới khi húc
    hx = 130 + 24 * p["ram"]
    hy = -205 - bob + 36 * p["ram"]
    # tai quạt, lật theo nhịp
    ear_x, ear_y = hx - 26, hy + 8
    _ell(ctx, ear_x, ear_y, 34, 46, dark, lw=2, rot=p["ears"])
    _ell(ctx, ear_x + 4, ear_y, 22, 34, SKIN_IN, outline=False, a=0.55, rot=p["ears"])
    _ell(ctx, hx, hy, 56, 50, BODY, lw=2.5)
    _ell(ctx, hx - 8, hy - 16, 36, 20, mix(BODY, (1, 1, 1), 0.28), outline=False)
    _ell(ctx, hx + 14, hy + 30, 40, 10, shade(BODY, 0.6), outline=False, a=0.5)
    _armor_plates(ctx, hx, hy, metal, gold)
    # mắt có mí và lông mày
    _circle(ctx, hx + 22, hy - 12, 4, (0.05, 0.03, 0.02), outline=False)
    _circle(ctx, hx + 21, hy - 13, 1.2, (0.95, 0.95, 0.9), outline=False)
    _seg(ctx, (hx + 16, hy - 21), (hx + 28, hy - 19), 1.8, (0.2, 0.15, 0.12), outline=False)
    # ngà bọc đồng
    _seg(ctx, (hx + 35, hy + 20), (hx + 80, hy + 55), 7, IVORY)
    _seg(ctx, (hx + 40, hy + 30), (hx + 70, hy + 48), 2, mix(IVORY, (0.6, 0.55, 0.45), 0.4), outline=False)
    _circle(ctx, hx + 76, hy + 53, 5, gold, lw=1.5)

    # vòi: cuộn xuống khi đi, vươn lên khi rống
    r = max(p["trunk"], p["roar"])
    sway = 14 * math.sin(TAU * ph * (2 if anim == "run" else 1)) * (1 - r)
    _trunk(ctx, hx, hy, r, sway, BODY)

    _howdah(ctx, kit, bob, rider, anim, ph)
    ctx.restore()
