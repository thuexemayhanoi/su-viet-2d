# -*- coding: utf-8 -*-
"""V25 - Cọc gỗ bịt sắt (bãi cọc sông Bạch Đằng 938, 981, 1288).
Kiểu cắt giấy 2D bằng cairo. Gốc tọa độ = điểm cọc chạm mặt nước (tâm cụm cọc).
Đơn vị: 100 = 1,8 m. Hướng y của cairo đi xuống. Một nguồn sáng chính từ trên-trái."""
import math
import random
from engine.rig import _poly, _seg, hex2rgb, shade, mix, OUTLINE, show_text_upright

META = {"id": "V25", "ten": "Cọc gỗ bịt sắt", "length_m": 2.4, "kind": "prop"}

TAU = math.tau
WOOD = (0.44, 0.29, 0.15)
WOOD_DARK = (0.26, 0.16, 0.08)
WOOD_LIGHT = (0.60, 0.42, 0.24)
IRON = (0.62, 0.64, 0.68)
IRON_DARK = (0.30, 0.31, 0.34)
IRON_LIGHT = (0.90, 0.92, 0.95)
WATER_DEEP = (0.12, 0.26, 0.30)
WATER = (0.22, 0.42, 0.46)
LIGHT_WARM = (1.0, 0.93, 0.72)
SHADOW = (0.02, 0.04, 0.05)
RIVER_RX, RIVER_RY = 170, 24
DEPTH = 28          # độ sâu phần cọc chìm dưới nước
CAP = 24            # chiều dài mũi bịt sắt
SUN_LEN = 0.55      # bóng đổ dài theo chiều cao, hướng về phải

# (x chân cọc, góc nghiêng độ (+ = nghiêng phải), chiều cao trên nước, bề rộng gốc, có băng sắt)
STAKES = [
    (-92, -14, 96, 13, False),
    (-60, 6, 122, 14, True),
    (-30, -4, 135, 15, True),    # cọc cao nhất, treo cờ
    (2, 12, 112, 13, False),
    (34, 22, 84, 12, True),      # nghiêng mạnh về phía quân địch
    (62, -8, 120, 14, False),
    (92, 4, 102, 13, True),
]
BROKEN_GONE = (1, 5)            # cọc bị gãy đổ hẳn khi state = broken
PENNANT_IDX = 2


def _ellipse(ctx, cx, cy, rx, ry, rgb, a=1.0):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(1.0, ry / rx)
    ctx.arc(0, 0, rx, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.fill()


def _line(ctx, p, q, w, rgb, a=1.0):
    ctx.set_line_cap(1)
    ctx.set_line_width(w)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.move_to(*p)
    ctx.line_to(*q)
    ctx.stroke()


def _fill_poly(ctx, pts, rgb, a=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.fill()


def _ell_c(ctx, x, y, r, rgb, a):
    ctx.arc(x, y, r, 0, TAU)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.fill()


def _eff(st, broken):
    """Thông số hiệu dụng của một cọc (đã tính trạng thái gãy)."""
    bx, ang, h, w, wrap = st
    if broken:
        h = h * 0.6
    return bx, ang, h, w, wrap


def _frame(ang):
    """Trục cọc: d hướng lên, n pháp tuyến hướng phải."""
    a = math.radians(ang)
    d = (math.sin(a), -math.cos(a))
    n = (math.cos(a), math.sin(a))
    return d, n


def _P(bx, d, n, s, o):
    """Điểm cách chân cọc s dọc trục và lệch o theo pháp tuyến."""
    return (bx + d[0] * s + n[0] * o, d[1] * s + n[1] * o)


def _stake(ctx, idx, st, wood, broken, ph):
    bx, ang, h, w, wrap = _eff(st, broken)
    d, n = _frame(ang)
    P = lambda s, o: _P(bx, d, n, s, o)
    base = -DEPTH
    cap = 0 if broken else CAP
    hs = h - cap
    top_s = h if broken else hs
    rng = random.Random(31 + idx * 7)          # vân gỗ cố định theo cọc
    lit = mix(wood, WOOD_LIGHT, 0.45)          # dải sáng sát cạnh trái
    dark = shade(wood, 0.55)                   # mặt khuất bên phải

    # thân
    if broken:
        jag = [P(h + 7, 0.10 * w), P(h - 5, -0.22 * w), P(h + 2, -0.41 * w), P(h - 9, -0.25 * w)]
        right_top = [P(h - 2, 0.41 * w), P(h + 3, 0.22 * w)]
        _poly(ctx, [P(base, -w / 2), P(base, w / 2)] + right_top + jag, wood, lw=2)
    else:
        _poly(ctx, [P(base, -w / 2), P(base, w / 2), P(hs, w * 0.41), P(hs, -w * 0.41)], wood, lw=2)
    # khối tối (mặt không đón sáng) và dải sáng (đón sáng từ trên-trái)
    _fill_poly(ctx, [P(base, 0), P(base, w / 2), P(top_s - 2, w * 0.41), P(top_s - 2, 0)], dark, 0.85)
    _fill_poly(ctx, [P(base, -w * 0.44), P(base, -w * 0.16), P(top_s - 4, -w * 0.10), P(top_s - 4, -w * 0.40)],
               lit, 0.95)
    _line(ctx, P(base + 4, -w * 0.36), P(top_s - 8, -w * 0.34), 1.1, LIGHT_WARM, 0.6)

    # vân gỗ và mắt gỗ (seed cố định)
    for _ in range(3):
        o = rng.uniform(-0.3, 0.3) * w
        s0 = base + 10 + rng.uniform(0, 20)
        mid = P(s0 + (top_s - s0) * 0.5, o + rng.uniform(-1.5, 1.5))
        _line(ctx, P(s0, o), mid, 1.0, WOOD_DARK, 0.5)
        _line(ctx, mid, P(top_s - 12, o + rng.uniform(-1, 1)), 1.0, WOOD_DARK, 0.45)
    kx, ky = P(base + (top_s - base) * rng.uniform(0.3, 0.6), w * rng.uniform(-0.1, 0.2))
    _ellipse(ctx, kx, ky, 2.6, 4.2, WOOD_DARK, 0.55)
    _ellipse(ctx, kx - 0.8, ky - 0.5, 1.0, 1.6, WOOD_LIGHT, 0.5)

    if broken:
        # thớ gỗ tách sợi ở đầu gãy
        for k in range(3):
            o = (-0.3 + 0.3 * k) * w
            _line(ctx, P(h - 2, o), P(h + 4 + k * 2, o * 0.8), 1.2, WOOD_DARK, 0.7)
        return P, h

    # mũi bịt sắt: bao sắt có đinh tán, mũi nhọn sáng bên trái, tối bên phải
    _poly(ctx, [P(hs, -w * 0.47), P(hs, w * 0.47), P(hs + 8, w * 0.47), P(hs + 8, -w * 0.47)], IRON_DARK, lw=1.5)
    _poly(ctx, [P(hs + 8, -w * 0.45), P(hs + 8, w * 0.45), P(h, 0)], IRON, lw=1.5)
    _fill_poly(ctx, [P(hs + 8, 0), P(hs + 8, w * 0.45), P(h, 0)], shade(IRON, 0.6))
    _fill_poly(ctx, [P(hs + 8, -w * 0.45), P(hs + 8, -w * 0.05), P(h, 0)], IRON_LIGHT, 0.75)
    _line(ctx, P(hs + 10, -w * 0.25), P(h - 5, 0), 1.2, (0.97, 0.97, 0.99), 0.9)
    _ell_c(ctx, *P(hs + 4, w * 0.30), 1.1, IRON_DARK, 0.9)
    _ell_c(ctx, *P(hs + 4, -w * 0.30), 1.1, IRON_LIGHT, 0.9)

    # đai sắt: có đinh tán và cạnh sáng
    if wrap:
        for f in (0.38, 0.72):
            s = hs * f
            _seg(ctx, P(s, -w * 0.52), P(s, w * 0.52), 3.5, IRON_DARK)
            _line(ctx, P(s + 1, -w * 0.40), P(s + 1, -w * 0.10), 0.9, IRON_LIGHT, 0.7)
            _ell_c(ctx, *P(s, w * 0.52), 1.0, IRON_LIGHT, 0.8)
    return P, h


def _pennant(ctx, q, flag, trim, txt, ph):
    w = math.sin(TAU * ph) * 5
    x0, y0 = q
    # dây buộc cờ vào thân cọc
    _line(ctx, (x0 + 2, y0 - 6), (x0 - 2, y0 + 8), 2.0, (0.25, 0.18, 0.10))
    ctx.move_to(x0, y0)
    ctx.curve_to(x0 - 18, y0 + w, x0 - 34, y0 - w, x0 - 52, y0 + 2 + w)
    ctx.line_to(x0 - 50, y0 + 24 + w)
    ctx.curve_to(x0 - 34, y0 + 22 - w, x0 - 18, y0 + 26 + w, x0, y0 + 20)
    ctx.close_path()
    ctx.set_source_rgba(flag[0], flag[1], flag[2], 1)
    ctx.fill_preserve()
    ctx.set_line_width(1.5)
    ctx.set_source_rgba(OUTLINE[0], OUTLINE[1], OUTLINE[2], 1)
    ctx.stroke()
    # dải sáng trên cùng (nguồn trên-trái) và mảng tối phía dưới
    hi = mix(flag, (1, 1, 1), 0.30)
    _fill_poly(ctx, [(x0 - 2, y0 + 1), (x0 - 18, y0 + w + 1), (x0 - 34, y0 - w + 1), (x0 - 50, y0 + 3 + w),
                     (x0 - 50, y0 + 8 + w), (x0 - 34, y0 + 6 - w), (x0 - 18, y0 + 6 + w), (x0 - 2, y0 + 6)], hi, 0.45)
    ctx.move_to(x0 - 2, y0 + 20)
    ctx.curve_to(x0 - 18, y0 + 26 + w, x0 - 34, y0 + 22 - w, x0 - 50, y0 + 24 + w)
    ctx.line_to(x0 - 50, y0 + 18 + w)
    ctx.close_path()
    ctx.set_source_rgba(0.0, 0.0, 0.0, 0.22)
    ctx.fill()
    if txt:
        ctx.select_font_face("Noto Serif CJK SC", 0, 1)
        ctx.set_font_size(11)
        ext = ctx.text_extents(txt)
        ctx.move_to(x0 - 26 - ext.width / 2, y0 + 14 + w * 0.3)
        ctx.set_source_rgba(trim[0] * 0.6 + 0.4, trim[1] * 0.6 + 0.35, trim[2] * 0.6 + 0.2, 1)
        show_text_upright(ctx, txt)


def _flames(ctx, tip, ph, k):
    """Lửa bùng trên đầu cọc cháy."""
    for j in range(3):
        fl = 0.5 + 0.5 * math.sin(TAU * ph * 3 + k * 1.7 + j * 2.1)
        fx = tip[0] + (j - 1) * 5 + math.sin(TAU * ph * 2 + j) * 2
        fy = tip[1] - 6 - j * 4 - fl * 4
        r = 7 - j * 1.6 + fl * 2
        _ell_c(ctx, fx, fy, r, (1.0, 0.45 + 0.1 * j, 0.1), 0.9)
        _ell_c(ctx, fx, fy + 2, r * 0.55, (1.0, 0.92, 0.45), 0.95)


def _cast_shadow(ctx, bx, ang, h, w, broken):
    """Bóng đổ trên mặt nước: nguồn trên-trái nên bóng dài về phải, dẹt theo mặt nước."""
    L = h * SUN_LEN
    x0, x1 = bx - w * 0.45, bx + w * 0.45
    y = 3
    _fill_poly(ctx, [(x0, y), (x1, y), (bx + L + w * 0.35, y + 6), (bx + L - w * 0.35, y + 6)], SHADOW, 0.42)
    _ellipse(ctx, bx + 2, y + 1, w * 0.62, 4.0, SHADOW, 0.55)


def _reflection(ctx, bx, ang, h, w, broken, ph):
    """Phản chiếu mờ của cọc ngay dưới mặt nước (chỉ vài vệt, không lộ rõ)."""
    for k in range(3):
        xx = bx + (k - 1) * w * 0.28
        _line(ctx, (xx, 8 + k * 2), (xx + math.sin(TAU * ph + k) * 2, 14 + k * 3), 1.2,
              (0.70, 0.80, 0.78), 0.25)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ cụm cọc. anim không ảnh hưởng (cọc đứng yên); ph điều khiển gợn nước, cờ, lửa."""
    burning = state == "burning"
    broken = state == "broken"
    flag = hex2rgb(kit.get("mau_co", "#B71C1C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    txt = kit.get("chu_tren_co") or ""
    wood = mix(WOOD, (0.10, 0.07, 0.05), 0.55) if burning else WOOD

    items = [(i, st) for i, st in enumerate(STAKES) if not (broken and i in BROKEN_GONE)]

    ctx.save()
    # bóng tiếp xúc dưới cụm cọc
    _ellipse(ctx, 0, 4, 132, 12, (0.03, 0.04, 0.04), 0.45)
    _ellipse(ctx, 0, 3, 110, 8, (0.02, 0.03, 0.03), 0.35)
    # nền mặt nước
    _ellipse(ctx, 0, 2, RIVER_RX, RIVER_RY, WATER_DEEP, 1.0)
    # bóng đổ trên mặt nước và bóng tiếp xúc đậm ở chân
    for i, st in items:
        bx, ang, h, w, wrap = _eff(st, broken)
        _cast_shadow(ctx, bx, ang, h, w, broken)

    # phản chiếu dưới nước
    for i, st in items:
        bx, ang, h, w, wrap = _eff(st, broken)
        _reflection(ctx, bx, ang, h, w, broken, ph)

    # thân cọc
    tips = {}
    for i, st in items:
        P, h = _stake(ctx, i, st, wood, broken, ph)
        tips[i] = P(h, 0)

    # lớp nước phủ phần chìm
    ctx.save()
    ctx.scale(1.0, RIVER_RY / RIVER_RX)
    ctx.arc(0, 0, RIVER_RX, 0, math.pi)
    ctx.restore()
    ctx.set_source_rgba(WATER[0], WATER[1], WATER[2], 0.55)
    ctx.fill()

    # gợn sóng quanh chân cọc
    alive = [j for j, _ in items]
    for k, i in enumerate((1, 3, 5)):
        if i not in alive:
            continue
        bx = STAKES[i][0]
        f = (ph + k * 0.33) % 1.0
        r = 10 + 24 * f
        ctx.save()
        ctx.translate(bx, 2)
        ctx.scale(1.0, 0.3)
        ctx.arc(0, 0, r, 0, TAU)
        ctx.restore()
        ctx.set_line_width(1.6)
        ctx.set_source_rgba(0.85, 0.93, 0.93, 0.55 * (1 - f))
        ctx.stroke()

    # ánh nước lấp lánh ở nửa trái mặt nước
    for k in range(3):
        x = -110 + k * 110
        a = 0.30 + 0.2 * math.sin(TAU * ph + k * 1.3)
        _line(ctx, (x - 9, 5 + k * 2), (x + 7, 5 + k * 2), 2.2, (0.90, 0.97, 0.96), a)

    # cờ đỏ buộc trên cọc cao
    if not broken:
        for i, st in items:
            if i == PENNANT_IDX:
                bx, ang, h, w, wrap = _eff(st, broken)
                d, n = _frame(ang)
                q = _P(bx, d, n, h * 0.72, 0)
                _pennant(ctx, q, flag, trim, txt, ph)

    # lửa khi cháy
    if burning:
        _ellipse(ctx, 0, 2, 130, 14, (1.0, 0.5, 0.1), 0.22)
        for k, (i, st) in enumerate(items):
            if i in tips:
                _flames(ctx, tips[i], ph, k)

    ctx.restore()
