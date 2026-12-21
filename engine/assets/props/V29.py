# -*- coding: utf-8 -*-
"""V29 - Máy bắn đá kéo dây (traction trebuchet), Tống/Minh, thế kỷ 11–15.
Vẽ bằng cairo theo kiểu cắt giấy. Gốc tọa độ = điểm chạm đất giữa xe, hướng sang phải.
100 đơn vị = 1,8 m. Không chữ Latin trên trang phục (chỉ có thể có chữ trên cờ theo kit)."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, show_text_upright

META = {"id": "V29", "ten": "Máy bắn đá", "length_m": 4.2, "kind": "vehicle"}

TAU = math.tau
WOOD = (0.52, 0.36, 0.20)
WOOD_HI_MIX = 0.32
ROPE = (0.78, 0.68, 0.45)
STONE = (0.50, 0.48, 0.46)
STONE_HI = (0.80, 0.79, 0.76)
DARK = (0.08, 0.05, 0.03)
LIGHT = (-0.6, -0.8)          # hướng về nguồn sáng (lên trên, lệch trái)
PIVOT = (-10.0, -215.0)       # trục cần ném (đỉnh khung chữ A)
LONG, SHORT = 190.0, 60.0     # cần ném dài, đuôi đối trọng ngắn
WHEEL_R = 28.0
PEG = (178.0, -6.0)           # cọc neo dây kéo trên mặt đất
PILE = [(-176, -10, 10), (-153, -10, 10), (-131, -10, 10),
        (-164, -28, 10), (-142, -28, 10), (-153, -46, 10)]
FLAMES = [(-104, -62, 0.0), (-70, -62, 0.4), (-30, -62, 0.8), (-6, -150, 0.2),
          (-10, -214, 0.6), (30, -190, 0.9), (84, -110, 0.5)]


def _rgba(ctx, rgb, a):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ellipse(ctx, cx, cy, rx, ry, rgb, a):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _rgba(ctx, rgb, a)
    ctx.fill()


def _proj(p):
    """Chiếu một điểm lên mặt đất theo nguồn sáng trên-trái: bóng ngả sang phải."""
    return (p[0] + (-p[1]) * 0.42, -2.0)


def _cast(ctx, p, q, w, a=0.22):
    """Bóng đổ của một thanh lên đất (nét mờ, độ đậm theo a)."""
    s0 = _proj(p)
    s1 = _proj(q)
    ctx.set_line_cap(1)
    ctx.set_line_width(w)
    _rgba(ctx, DARK, a)
    ctx.move_to(*s0)
    ctx.line_to(*s1)
    ctx.stroke()


def _beam(ctx, p, q, w, col, outline=True):
    """Thanh gỗ: thân + dải sáng phía đón nguồn sáng + dải tối phía khuất."""
    _seg(ctx, p, q, w, col, outline)
    dx, dy = q[0] - p[0], q[1] - p[1]
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln, dx / ln
    s = 1.0 if nx * LIGHT[0] + ny * LIGHT[1] > 0 else -1.0
    off = w * 0.26 * s
    hi = mix(col, (1, 1, 1), WOOD_HI_MIX)
    sh = shade(col, 0.6)
    _seg(ctx, (p[0] + nx * off, p[1] + ny * off), (q[0] + nx * off, q[1] + ny * off), w * 0.24, hi, outline=False)
    _seg(ctx, (p[0] - nx * off, p[1] - ny * off), (q[0] - nx * off, q[1] - ny * off), w * 0.26, sh, outline=False)


def _wheel(ctx, cx, cy, iron, ang):
    # bóng tiếp xúc đất
    _ellipse(ctx, cx + 6, -3, WHEEL_R * 1.05, 5.5, DARK, 0.30)
    _circle(ctx, cx, cy, WHEEL_R, WOOD, lw=2.5)
    # mặt tối phía khuất (dưới-phải)
    ctx.arc(cx, cy, WHEEL_R - 2.2, 0.1, 1.9)
    ctx.set_line_width(4.5)
    _rgba(ctx, shade(WOOD, 0.58), 1.0)
    ctx.stroke()
    # vành sáng phía trên-trái
    ctx.arc(cx, cy, WHEEL_R - 2.2, math.pi * 1.08, math.pi * 1.45)
    ctx.set_line_width(3.2)
    _rgba(ctx, mix(WOOD, (1, 1, 1), 0.35), 1.0)
    ctx.stroke()
    # nan hoa: nan phía sáng nhạt hơn, nan phía khuất sẫm
    for k in range(6):
        a = ang + k * TAU / 6
        ex, ey = cx + math.cos(a) * (WHEEL_R - 4), cy + math.sin(a) * (WHEEL_R - 4)
        lit = math.cos(a) * LIGHT[0] + math.sin(a) * LIGHT[1]
        col = mix(WOOD, (1, 1, 1), 0.2) if lit > 0 else shade(WOOD, 0.7)
        _seg(ctx, (cx, cy), (ex, ey), 2.4, col, outline=False)
    _circle(ctx, cx, cy, 5.0, iron, lw=1.2)
    _circle(ctx, cx - 1.2, cy - 1.2, 1.6, mix(iron, (1, 1, 1), 0.5), outline=False)


def _stone(ctx, x, y, r):
    _circle(ctx, x, y, r, STONE, lw=1.8)
    # mặt tối khối đá (dưới-phải)
    ctx.arc(x, y, r - 1.2, 0.2, 2.2)
    ctx.set_line_width(r * 0.5)
    _rgba(ctx, shade(STONE, 0.6), 1.0)
    ctx.stroke()
    _circle(ctx, x - r * 0.35, y - r * 0.35, r * 0.3, STONE_HI, outline=False)


def _ease(k):
    k = min(1.0, max(0.0, k))
    return k * k * (3 - 2 * k)


def _arm_angle(anim, ph, state):
    """Góc cần ném (độ, dương = hướng lên). Cần kéo xuống = cocked (-35)."""
    if state == "broken":
        return -18.0
    if anim == "reload":                       # crew kéo cần xuống dần
        return 50 + (-35 - 50) * _ease(ph)
    if anim in ("fire", "attack"):
        if ph < 0.6:
            return -35.0
        if ph < 0.82:                          # buông dây, cần vung lên
            return -35 + 85 * (((ph - 0.6) / 0.22) ** 2.2)
        t = (ph - 0.82) / 0.18                 # rung giật sau khi ném
        return 50 - 14 * math.sin(math.pi * t)
    return -35 + 3 * math.sin(TAU * ph)        # idle: thở nhẹ


def _flag(ctx, kit, ph, top):
    cloth = hex2rgb(kit.get("mau_co", "#B71C1C"))
    w = 6 * math.sin(TAU * ph)
    x0, y0 = top
    ctx.move_to(x0, y0)
    ctx.curve_to(x0 - 20, y0 + w, x0 - 40, y0 - w, x0 - 62, y0 + w)
    ctx.line_to(x0 - 62, y0 + 36 + w)
    ctx.curve_to(x0 - 40, y0 + 36 - w, x0 - 20, y0 + 36 + w, x0, y0 + 34)
    ctx.close_path()
    _rgba(ctx, cloth, 1.0)
    ctx.fill_preserve()
    ctx.set_line_width(1.5)
    _rgba(ctx, OUTLINE, 1.0)
    ctx.stroke()
    # dải sáng phía trên và dải tối phía dưới để lá cờ có khối
    ctx.move_to(x0 - 1, y0 + 2)
    ctx.line_to(x0 - 60, y0 + 2 + w)
    ctx.line_to(x0 - 60, y0 + 11 + w)
    ctx.line_to(x0 - 1, y0 + 11)
    ctx.close_path()
    _rgba(ctx, mix(cloth, (1, 1, 1), 0.2), 0.8)
    ctx.fill()
    ctx.move_to(x0 - 1, y0 + 26)
    ctx.line_to(x0 - 60, y0 + 26 + w)
    ctx.line_to(x0 - 60, y0 + 34 + w)
    ctx.line_to(x0 - 1, y0 + 34)
    ctx.close_path()
    _rgba(ctx, shade(cloth, 0.6), 0.7)
    ctx.fill()
    txt = kit.get("chu_tren_co") or ""
    if txt:
        ctx.select_font_face("Noto Serif CJK SC", 0, 1)
        ctx.set_font_size(14 if len(txt) <= 2 else 10)
        ext = ctx.text_extents(txt)
        ctx.move_to(x0 - 31 - ext.width / 2, y0 + 22)
        _rgba(ctx, hex2rgb(kit.get("mau_vien", "#FFC107")), 1.0)
        show_text_upright(ctx, txt)


def _smoke(ctx, ph):
    for i in range(4):
        cyc = (i * 40 + ph * 200) % 160
        y = -240 - cyc
        x = -30 + i * 14 + 10 * math.sin(TAU * ph + i)
        a = 0.32 * (1 - cyc / 160)
        _rgba(ctx, (0.25, 0.23, 0.22), a)
        ctx.arc(x, y, 14 + i * 5, 0, TAU)
        ctx.fill()


def _flames(ctx, ph):
    cols = ((1.0, 0.55, 0.12), (1.0, 0.82, 0.30))
    for i, (x, y, o) in enumerate(FLAMES):
        flick = 0.5 + 0.5 * math.sin(TAU * (ph + o))
        r = 9 + 6 * flick
        _circle(ctx, x, y, r * 1.25, cols[0], outline=False)
        _circle(ctx, x + 1, y + 2, r * 0.6, cols[1], outline=False)


def _sling(ctx, a, b, sag):
    """Dây treo bao đá: đường cong võng nhẹ."""
    mx = (a[0] + b[0]) / 2 + sag
    my = (a[1] + b[1]) / 2 + sag * 0.5
    ctx.move_to(*a)
    ctx.curve_to(mx, my, mx, my, b[0], b[1])
    ctx.set_line_cap(1)
    ctx.set_line_width(2.2)
    _rgba(ctx, shade(ROPE, 0.7), 1.0)
    ctx.stroke()


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    ph = ph % 1.0
    iron = hex2rgb(kit.get("mau_giap", "#5D4037"))
    gold = hex2rgb(kit.get("mau_vien", "#FFC107"))
    broken = state == "broken"
    burning = state == "burning"
    wood = WOOD if not burning else mix(WOOD, (0.14, 0.09, 0.06), 0.4)

    a = _arm_angle(anim, ph, state)
    llen = LONG * 0.72 if broken else LONG
    r = math.radians(a)
    u = (math.cos(r), -math.sin(r))                    # hướng cần (màn hình)
    tip = (PIVOT[0] + llen * u[0], PIVOT[1] + llen * u[1])
    sh_end = (PIVOT[0] - SHORT * u[0], PIVOT[1] - SHORT * u[1])
    loaded = (not broken) and not (anim in ("fire", "attack") and ph >= 0.84)

    back_foot = (-95, -52)
    front_foot = (75, -52)
    p1 = (back_foot[0] + (PIVOT[0] - back_foot[0]) * 0.45, back_foot[1] + (PIVOT[1] - back_foot[1]) * 0.45)
    p2 = (front_foot[0] + (PIVOT[0] - front_foot[0]) * 0.45, front_foot[1] + (PIVOT[1] - front_foot[1]) * 0.45)

    ctx.save()

    # 1. bóng đổ: lớp bóng mềm chung ngả sang phải + bóng chiếu từng bộ phận
    _ellipse(ctx, 40, -3, 175, 13, DARK, 0.20)
    _ellipse(ctx, 10, -2, 150, 11, DARK, 0.14)
    for x, y, rr in PILE:
        _ellipse(ctx, x + rr * 0.8, -3, rr * 1.1, 3.2, DARK, 0.25)
    _cast(ctx, back_foot, PIVOT, 9, 0.16)
    _cast(ctx, front_foot, PIVOT, 9, 0.16)
    _cast(ctx, (-118, -52), (102, -52), 10, 0.18)
    _cast(ctx, PIVOT, tip, 11, 0.16)
    _cast(ctx, PIVOT, sh_end, 11, 0.16)

    # 2. đống đá đạn phía sau
    for x, y, rr in PILE:
        _stone(ctx, x, y, rr)

    # 3. bánh xe sau (bánh xa) và bánh xe gần
    _wheel(ctx, -85, -28, iron, 0.2)
    _wheel(ctx, 60, -28, iron, 0.4)

    # 4. chân chữ A
    _beam(ctx, back_foot, PIVOT, 13, wood)
    if not broken:
        _beam(ctx, front_foot, PIVOT, 13, wood)
    else:
        _beam(ctx, front_foot, (92, -30), 12, wood)        # chân gãy
    _beam(ctx, p1, p2, 8, wood)

    # 5. sàn khung ngang
    _beam(ctx, (-118, -52), (102, -52), 13, wood)
    _seg(ctx, (-118, -60), (102, -60), 2, shade(wood, 0.6), outline=False)
    for x in (-70, 30):
        _seg(ctx, (x, -46), (x + 12, -56), 2.5, iron, outline=False)   # đinh sắt / đai

    # 6. trục cần ném
    _circle(ctx, PIVOT[0], PIVOT[1], 9, iron, lw=1.5)
    _circle(ctx, PIVOT[0] - 2, PIVOT[1] - 2, 3, mix(iron, (1, 1, 1), 0.45), outline=False)

    # 7. đuôi đối trọng và cần ném
    if broken:
        _beam(ctx, (-52, -4), (-14, -6), 9, wood)          # đoạn đuôi gãy nằm đất
    else:
        _beam(ctx, PIVOT, sh_end, 13, wood)
        box = [(sh_end[0] - 12, sh_end[1] - 6), (sh_end[0] + 12, sh_end[1] - 6),
               (sh_end[0] + 12, sh_end[1] + 14), (sh_end[0] - 12, sh_end[1] + 14)]
        _poly(ctx, box, shade(STONE, 0.9), lw=1.6)
        _seg(ctx, (sh_end[0] - 9, sh_end[1] + 4), (sh_end[0] + 9, sh_end[1] + 4), 1.2, shade(STONE, 0.6), outline=False)
        # đá chất trong hộp đối trọng: một đường sáng
        _seg(ctx, (sh_end[0] - 6, sh_end[1] - 2), (sh_end[0] + 4, sh_end[1] - 2), 1.5, STONE_HI, outline=False)

    _beam(ctx, PIVOT, tip, 13, wood)
    m0 = (PIVOT[0] + (tip[0] - PIVOT[0]) * 0.80, PIVOT[1] + (tip[1] - PIVOT[1]) * 0.80)
    _seg(ctx, m0, tip, 9, gold, outline=False)
    _seg(ctx, m0, tip, 1.2, shade(gold, 0.6), outline=False)

    # 8. dây kéo tới cọc neo (khi chưa ném)
    if not broken and anim not in ("fire", "attack"):
        _sling(ctx, tip, PEG, 6)
    _circle(ctx, PEG[0], PEG[1], 3.5, iron, lw=1)

    # 9. bao đá (dây treo) và viên đá
    if loaded:
        bx = tip[0] + u[0] * 12
        by = tip[1] + u[1] * 12
        _sling(ctx, tip, (bx, by), -3)
        _stone(ctx, bx, by, 9)

    # 10. cột cờ trên đỉnh chữ A
    top = (PIVOT[0], PIVOT[1] - 80)
    _beam(ctx, PIVOT, top, 3.5, wood)
    if not broken:
        _flag(ctx, kit, ph, top)

    # 11. trạng thái cháy
    if burning:
        _flames(ctx, ph)
        _smoke(ctx, ph)

    # 12. viên đá đang bay
    if anim in ("fire", "attack") and ph >= 0.84 and not broken:
        t = min(1.0, (ph - 0.84) / 0.16)
        tx, ty = tip
        for k in range(1, 5):
            tk = t - 0.06 * k
            if tk > 0:
                px = tx + 430 * tk
                py = ty * (1 - tk) - 4 * 120 * tk * (1 - tk)
                _rgba(ctx, STONE, 0.28 - 0.05 * k)
                ctx.arc(px, py, 7, 0, TAU)
                ctx.fill()
        px = tx + 430 * t
        py = ty * (1 - t) - 4 * 120 * t * (1 - t)
        _stone(ctx, px, py, 9)
        if ph >= 0.98:
            _ellipse(ctx, tx + 430, -2, 26, 5, DARK, 0.3)

    ctx.restore()
