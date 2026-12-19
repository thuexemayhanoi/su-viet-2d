# -*- coding: utf-8 -*-
"""CV01 - Voi chiến bọc giáp (elephant_war). Vẽ cắt giấy 2D bằng cairo.

Gốc (0,0) = điểm chạm đất, quay mặt sang phải. 100 đơn vị = 1,8 m.
Nguồn sáng: mặt trời buổi chiều, chiếu từ trên-trái, mặt tối ở phải-dưới.
Chỉ dùng math và engine.rig; không random, không đọc file, không mạng."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, draw_human

META = {"id": "CV01", "ten": "Voi chiến bọc giáp", "height_m": 4.6}

TAU = math.tau
BODY = (0.50, 0.47, 0.45)
IVORY = (0.95, 0.93, 0.86)
BROWN_WOOD = (0.42, 0.28, 0.16)
DARK_EYE = (0.05, 0.03, 0.02)

HX, HY0 = 130, -205
BODY_CY = -175
BODY_RX, BODY_RY = 130, 80
LEG_TOP_Y = -112
SEAT = (-5, -262)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ellipse_path(ctx, cx, cy, rx, ry):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(1.0, ry / rx)
    ctx.arc(0, 0, rx, 0, TAU)
    ctx.restore()


def _lerp(p, q, t):
    return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)


def _lit_ellipse(ctx, cx, cy, rx, ry, base, lw=2.5):
    """Khối tròn cắt giấy: màu phẳng, bóng tối rõ phải-dưới, dải sáng trên-trái."""
    _ellipse_path(ctx, cx, cy, rx, ry)
    _c(ctx, base); ctx.fill_preserve()
    ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.save()
    ctx.clip()
    # bóng tối: vùng lưỡi liềm phải-dưới, đậm hơn
    ctx.move_to(cx + rx * 0.25, cy - ry * 1.6)
    ctx.line_to(cx + rx * 1.6, cy - ry * 1.6)
    ctx.line_to(cx + rx * 1.6, cy + ry * 1.6)
    ctx.line_to(cx - rx * 0.1, cy + ry * 1.6)
    ctx.close_path()
    ctx.set_source_rgba(0.10, 0.05, 0.03, 0.40); ctx.fill()
    # dải sáng rõ trên-trái (cắt giấy: một mảng sáng phẳng)
    _ellipse_path(ctx, cx - rx * 0.28, cy - ry * 0.42, rx * 0.42, ry * 0.26)
    ctx.set_source_rgba(1.0, 0.96, 0.86, 0.28); ctx.fill()
    ctx.restore()


def _pose(anim, ph):
    s = math.sin(TAU * ph)
    P = dict(bob=0.0, low=0.0, amp=0.0, gait=0.0, lunge=0.0, head_low=0.0,
             roar=0.0, fold=0.0, fall=0.0, flap=s, sway=s, lift=0.0, crew="idle")
    if anim == "idle":
        P["bob"] = 1.2 * abs(s)
    elif anim == "walk":
        P["amp"] = 16.0; P["gait"] = ph; P["lift"] = 1.0
        P["bob"] = 2.5 * abs(math.sin(TAU * ph * 2)); P["flap"] = 0.4 * s
    elif anim == "run":
        P["amp"] = 30.0; P["gait"] = ph * 2; P["lift"] = 1.6
        P["bob"] = 6.0 * abs(math.sin(TAU * ph * 2)); P["flap"] = 1.3 * s
        P["sway"] = 1.6 * s; P["crew"] = "run"
    elif anim == "attack":
        if ph < 0.3:                       # rống: vòi dựng lên
            k = ph / 0.3
            P["roar"] = min(1.0, k * 1.4); P["flap"] = 0.8 * s
            P["head_low"] = 0.0
        elif ph < 0.75:                    # húc lao tới
            k = (ph - 0.3) / 0.45
            P["amp"] = 28.0; P["gait"] = ph * 3; P["lift"] = 1.4
            P["lunge"] = 42.0 * math.sin(math.pi * min(1.0, k * 1.1)) + 12 * k
            P["head_low"] = min(1.0, k * 2.2)
            P["bob"] = 4.0 * abs(s); P["flap"] = 1.5 * s; P["crew"] = "attack"
        else:                              # thu lại
            k = (ph - 0.75) / 0.25
            P["lunge"] = 12.0 * (1 - k); P["head_low"] = 1.0 - k
            P["flap"] = 0.5 * s
    elif anim == "die":
        kn = min(1.0, ph / 0.45)
        fa = max(0.0, (ph - 0.45) / 0.55)
        P["low"] = 40.0 * kn; P["fold"] = kn; P["head_low"] = kn * 0.6
        P["fall"] = fa; P["flap"] = 0.2; P["crew"] = "die"
    elif anim == "dead":
        P["fold"] = 1.0; P["low"] = 40.0; P["fall"] = 1.0
        P["head_low"] = 0.6; P["flap"] = 0.0; P["crew"] = "dead"
    return P


def _rest_dy(theta):
    """Đẩy hình lên để điểm thấp nhất sau khi xoay chạm đất y = 0."""
    if theta == 0:
        return 0.0
    c, sn = math.cos(theta), math.sin(theta)
    pts = []
    for a in range(0, 360, 30):
        r = math.radians(a)
        pts.append((BODY_RX * math.cos(r), BODY_CY + BODY_RY * math.sin(r)))
        pts.append((HX + 52 * math.cos(r), HY0 + 52 * math.sin(r)))
    pts += [(-60, 0), (82, 0), (-75, 0), (65, 0)]
    return -max(x * sn + y * c for x, y in pts)


def _leg(ctx, x, off, P, col, armor, front):
    """Chân có khớp gối, bàn chân rộng; chân nhấc khi bước."""
    low = P["low"]; by = -P["bob"] + low
    top = (x + P["lunge"], LEG_TOP_Y + by)
    L = -LEG_TOP_Y - by
    ph_leg = P["gait"] + off
    a = P["amp"] * math.sin(TAU * ph_leg)
    foot = _pt(top, a, L)
    swing = max(0.0, math.cos(TAU * ph_leg))
    foot = (foot[0], foot[1] - P["lift"] * 6 * swing * (1 if P["amp"] else 0))
    if P["fold"] > 0:
        ff = (top[0] + (38 if front else -22), -2.0)
        foot = _lerp(foot, ff, P["fold"])
    knee = _lerp(top, foot, 0.45)
    _seg(ctx, top, knee, 30, col)
    _seg(ctx, knee, foot, 26, col)
    _circle(ctx, knee[0], knee[1], 14, armor, lw=1.6)            # vòng giáp gối
    _ellipse_path(ctx, foot[0], foot[1] - 6, 22, 14)              # bàn chân rộng
    _c(ctx, shade(col, 0.7)); ctx.fill_preserve()
    ctx.set_line_width(1.6); _c(ctx, OUTLINE); ctx.stroke()


def _trunk(ctx, base, P, col):
    """Vòi là một dải thon dần, tô màu thân, có nếp gấp."""
    k = P["roar"]; sw = 10 * P["sway"]; hl = P["head_low"]
    normal = [(0, 0), (30, 40), (45, 110), (15, 150)]
    up = [(0, 0), (40, -30), (55, -100), (30, -150)]
    ctl = []
    for i, (nx, ny) in enumerate(normal):
        ux, uy = up[i]
        x = nx * (1 - k) + ux * k + sw * (i / 3) ** 2
        y = ny * (1 - k) + uy * k + hl * 10 * i
        ctl.append((base[0] + x, base[1] + y))
    N = 24
    C = []
    for j in range(N + 1):
        t = j / N
        x = ((1 - t) ** 3 * ctl[0][0] + 3 * (1 - t) ** 2 * t * ctl[1][0]
             + 3 * (1 - t) * t * t * ctl[2][0] + t ** 3 * ctl[3][0])
        y = ((1 - t) ** 3 * ctl[0][1] + 3 * (1 - t) ** 2 * t * ctl[1][1]
             + 3 * (1 - t) * t * t * ctl[2][1] + t ** 3 * ctl[3][1])
        C.append((x, y))
    left, right = [], []
    for j, (x, y) in enumerate(C):
        p0 = C[max(0, j - 1)]; p1 = C[min(N, j + 1)]
        tx, ty = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / L, tx / L
        w = (18 - 12 * (j / N)) / 2
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    _poly(ctx, left + right[::-1], col, lw=2.0)
    for j in range(4, N, 4):                                     # nếp gấp vòi
        a, b = left[j], right[j]
        _seg(ctx, a, b, 1.2, shade(col, 0.7), outline=False)
    tip = C[-1]
    _circle(ctx, tip[0], tip[1], 6, shade(col, 0.85), lw=1.2)


def _tusk(ctx, hx, hy, P):
    p0 = (hx + 44, hy + 26)
    c1 = (hx + 78, hy + 48)
    c2 = (hx + 100, hy + 70)
    p1 = (hx + 112, hy + 100 + 12 * P["head_low"])
    ctx.move_to(*p0)
    ctx.curve_to(c1[0], c1[1], c2[0], c2[1], p1[0], p1[1])
    ctx.set_line_width(16); _c(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(11); _c(ctx, IVORY); ctx.stroke()


def _ear(ctx, hx, hy, P, col):
    """Tai lớn ở phía sau đầu, nhìn thấy rõ bên ngoài mép đầu."""
    ctx.save()
    ctx.translate(hx - 40, hy + 12)
    ctx.rotate(math.radians(-10 + 12 * P["flap"]))
    ctx.scale(0.78, 1.0)
    ctx.arc(0, 0, 56, 0, TAU)
    ctx.restore()
    _c(ctx, col); ctx.fill_preserve()
    ctx.set_line_width(2.2); _c(ctx, OUTLINE); ctx.stroke()


def _head_armor(ctx, hx, hy, armor, trim):
    _poly(ctx, [(hx - 30, hy - 8), (hx - 22, hy - 44), (hx + 8, hy - 52),
                (hx + 30, hy - 24), (hx + 26, hy + 2), (hx - 26, hy + 8)], armor, lw=2)
    _seg(ctx, (hx - 20, hy - 30), (hx + 18, hy - 34), 2, shade(armor, 0.7), outline=False)
    for (x, y) in [(hx - 24, hy - 26), (hx - 6, hy - 42), (hx + 16, hy - 40),
                   (hx + 26, hy - 16), (hx - 18, hy + 0), (hx + 8, hy + 2)]:
        _circle(ctx, x, y, 2.6, trim, outline=False)
    _circle(ctx, hx + 2, hy - 20, 6, trim, lw=1.5)
    _poly(ctx, [(hx + 20, hy + 8), (hx + 46, hy + 6), (hx + 40, hy + 34), (hx + 18, hy + 28)], armor, lw=1.8)


def _face(ctx, ex, ey):
    """Mắt, lông mày để đọc biểu cảm ở cỡ nhỏ."""
    _seg(ctx, (ex + 14, ey - 20), (ex + 32, ey - 17), 3, DARK_EYE, outline=False)
    _circle(ctx, ex + 26, ey - 9, 3.6, DARK_EYE, outline=False)
    _circle(ctx, ex + 27, ey - 10, 1.1, (1, 1, 0.95), outline=False)


def _caparison(ctx, cloth, trim):
    top_y, bot_y = -238, -150
    pts = [(-100, top_y), (72, top_y), (84, bot_y)]
    n = 10
    for i in range(n + 1):
        x = 84 - (84 + 100) * i / n
        pts.append((x, bot_y + 8 * abs(math.sin(math.pi * i / n))))
    _poly(ctx, pts, cloth, lw=2.2)
    _seg(ctx, (-100, top_y + 4), (72, top_y + 4), 4, trim, outline=False)
    for dx in (-44, -6, 32):
        _poly(ctx, [(dx, -212), (dx + 9, -200), (dx, -188), (dx - 9, -200)], trim, lw=1.2)


def _chest_armor(ctx, armor, trim):
    _poly(ctx, [(52, -214), (96, -222), (102, -172), (60, -150)], armor, lw=2)
    for (x, y) in [(60, -200), (80, -208), (94, -190), (72, -170), (58, -170)]:
        _circle(ctx, x, y, 2.6, trim, outline=False)


def _howdah(ctx, armor, trim):
    _poly(ctx, [(-62, -258), (52, -258), (46, -232), (-56, -232)], BROWN_WOOD, lw=2)
    _seg(ctx, (-62, -258), (52, -258), 4, trim)
    _poly(ctx, [(-64, -234), (-50, -234), (-50, -220), (-64, -220)], armor, lw=1.5)
    _poly(ctx, [(44, -234), (56, -234), (56, -220), (44, -220)], armor, lw=1.5)


def _default_crew(ctx, kit, anim, ph, bob):
    spec = [(-34, "archer"), (6, "spear"), (40, "spear")]
    for i, (x, unit) in enumerate(spec):
        ctx.save()
        ctx.translate(x, -252 - bob)
        sub = {"attack": "attack", "run": "walk"}.get(anim, "idle")
        draw_human(ctx, kit, unit, sub, (ph + i * 0.21) % 1.0, 0.85)
        ctx.restore()


def draw(ctx, kit, anim="walk", ph=0.0, rider=None):
    """Gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m."""
    P = _pose(anim, ph)
    cloth = hex2rgb(kit.get("mau_co", "#B71C1C"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    body = BODY if kit.get("voi_mau") is None else hex2rgb(kit["voi_mau"])
    dark = shade(body, 0.72)

    theta = math.radians(84.0 * P["fall"]) if P["fall"] > 0 else 0.0
    dy = _rest_dy(theta)
    by = -P["bob"] + P["low"]
    hx = HX + P["lunge"]
    hy = HY0 + 35 * P["head_low"] + by
    ex, ey = hx - P["lunge"], hy - by

    ctx.save()

    # 1. bóng đổ: lệch về phải theo nguồn sáng trên-trái
    sh_w = 170 * (1 - 0.35 * P["fall"])
    _ellipse_path(ctx, 14, 0, sh_w, 14)
    ctx.set_source_rgba(0, 0, 0, 0.26); ctx.fill()
    _ellipse_path(ctx, 22, 0, sh_w * 0.62, 8)
    ctx.set_source_rgba(0, 0, 0, 0.20); ctx.fill()

    ctx.translate(0, dy)
    if theta:
        ctx.rotate(theta)

    # 2. chân xa (tối)
    _leg(ctx, -75, 0.0, P, dark, shade(armor, 0.85), False)
    _leg(ctx, 65, 0.5, P, dark, shade(armor, 0.85), True)

    # 3. đuôi có chùm lông
    tail_top = (-124 + P["lunge"], -185 + by)
    tail_end = (-142 + P["lunge"], -118 + by + 6 * P["sway"])
    _seg(ctx, tail_top, tail_end, 5, dark)
    _circle(ctx, tail_end[0], tail_end[1] + 4, 7, (0.10, 0.07, 0.05), lw=1.2)

    # 4. thân + tấm phủ
    ctx.save()
    ctx.translate(P["lunge"], by)
    _lit_ellipse(ctx, 0, BODY_CY, BODY_RX, BODY_RY, body)
    _caparison(ctx, cloth, trim)
    _chest_armor(ctx, armor, trim)

    # 5. tai, đầu, mắt, ngà
    _ear(ctx, ex, ey, P, dark)
    _lit_ellipse(ctx, ex, ey, 52, 48, body, lw=2)
    _head_armor(ctx, ex, ey, armor, trim)
    _face(ctx, ex, ey)
    _tusk(ctx, ex, ey, P)

    # 6. vòi
    _trunk(ctx, (ex + 30, ey + 14), P, body)

    # 7. bành và người cưỡi
    _howdah(ctx, armor, trim)
    sx, sy = SEAT[0] + P["lunge"], SEAT[1] - by
    ctx.save()
    ctx.translate(sx, sy)
    if rider is not None:
        rider(ctx)
    elif P["crew"] != "dead":
        _default_crew(ctx, kit, anim, ph, 0)
    ctx.restore()
    ctx.restore()

    # 8. chân gần (sáng, vẽ sau thân)
    ctx.save()
    _leg(ctx, -60, 0.5, P, body, armor, False)
    _leg(ctx, 82, 0.0, P, body, armor, True)
    ctx.restore()

    ctx.restore()
