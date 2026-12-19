# -*- coding: utf-8 -*-
"""V37 – Lao, phóng lao (javelin) cho series "Sử Việt 2D".

Kiểu cắt giấy: cán gỗ, đốt quấn dây màu cờ, cổ bọc đồng, mũi sắt hình lá.
Gốc tọa độ = chỗ cầm tay. Hướng sang phải. 100 đơn vị = 1,8 m.
Ánh sáng: nguồn chính phía trên-trái cố định; mặt cán và mũi hướng về nguồn được
tô sáng rõ, mặt đối diện tối đậm; bóng đổ lệch xuống-phải.
Chỉ dùng math và các hàm tiện ích của engine.rig; không đọc file, không ngẫu nhiên.
"""
import math
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix, OUTLINE

META = {"id": "V37", "ten": "Lao, phóng lao", "length_m": 2.2, "kind": "weapon"}

TAU = math.tau

# ---- kích thước (s dọc theo trục lao, 0 = chỗ cầm, + về phía mũi)
S_BUTT = -45.0
SHAFT_END = 58.0
S_TIP = 77.0
BROKEN_END = 30.0

# ---- ánh sáng: nguồn phía trên-trái, cố định
_LX, _LY = -0.6, -0.8
_LN = math.hypot(_LX, _LY)
LIGHT = (_LX / _LN, _LY / _LN)
SHADOW_DX, SHADOW_DY = 5.0, 7.0

# ---- màu cố định (tương phản sáng/tối tăng rõ)
WOOD = (0.62, 0.45, 0.25)
WOOD_LIT = (0.93, 0.79, 0.55)
WOOD_HI = (1.00, 0.93, 0.76)
WOOD_DARK = (0.30, 0.19, 0.10)
CHAR = (0.12, 0.07, 0.04)
IRON = (0.80, 0.81, 0.84)
IRON_LIT = (0.98, 0.99, 1.00)
IRON_DARK = (0.30, 0.31, 0.36)

# ---- động tác ném
REL = 0.45
THROW_BACK = 200.0
THROW_FWD = 95.0

HEAD_PTS = [(S_TIP, 0.0), (71.0, 3.8), (62.0, 3.2), (58.0, 1.4),
            (58.0, -1.4), (62.0, -3.2), (71.0, -3.8)]


def _smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def _angle(anim, ph):
    """Góc trục lao (độ). 90 = nằm ngang về phải, 180 = chĩa xuống, 0 = chĩa lên."""
    if anim in ("throw", "attack"):
        if ph < REL:
            return THROW_BACK + (THROW_FWD - THROW_BACK) * _smooth(ph / REL)
        return THROW_FWD - 6.0 * min(1.0, (ph - REL) / (1.0 - REL))
    if anim in ("walk", "run", "carry"):
        return 150.0 + 4.0 * math.sin(TAU * ph)
    if anim in ("idle", "row"):
        return 112.0 + 3.0 * math.sin(TAU * ph)
    return 100.0


def _frame(ang):
    """(d, n): d hướng trục; n pháp tuyến hướng về nguồn sáng.
    Dùng hàm mượt thay vì lật dấu đột ngột: hệ số k = clamp(n·L) giữ mặt sáng
    trượt đều khi trục đi gần song song với ánh sáng."""
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (d[1], -d[0])
    dot = n[0] * LIGHT[0] + n[1] * LIGHT[1]
    if dot < 0:
        n = (-n[0], -n[1])
    return d, n


def _shadow(ctx, d, n, broken):
    """Bóng đổ ba lớp: vùng mờ rộng, lõi đậm sát vật, và bóng tiếp xúc đậm."""
    P = lambda s, w=0.0: (d[0] * s + n[0] * w, d[1] * s + n[1] * w)
    end_s = BROKEN_END if broken else SHAFT_END
    b, e = P(S_BUTT), P(end_s)
    ctx.save()
    ctx.set_line_cap(1)
    layers = ((SHADOW_DX + 3.0, SHADOW_DY + 4.0, 10.0, 0.08),
              (SHADOW_DX + 1.0, SHADOW_DY + 2.0, 6.5, 0.18),
              (SHADOW_DX, SHADOW_DY, 4.2, 0.36))
    for dx, dy, lw, alpha in layers:
        ctx.save()
        ctx.translate(dx, dy)
        ctx.set_source_rgba(0.04, 0.02, 0.01, alpha)
        ctx.set_line_width(lw)
        ctx.move_to(*b)
        ctx.line_to(*e)
        ctx.stroke()
        if not broken:
            pts = [P(s, w) for s, w in HEAD_PTS]
            ctx.move_to(*pts[0])
            for q in pts[1:]:
                ctx.line_to(*q)
            ctx.close_path()
            ctx.fill()
        ctx.restore()
    # bóng tiếp xúc đất ngay dưới đầu cán (hẹp, đậm)
    ctx.save()
    ctx.set_line_cap(1)
    ctx.translate(SHADOW_DX * 0.5, SHADOW_DY * 0.5)
    ctx.set_source_rgba(0.03, 0.02, 0.01, 0.40)
    ctx.set_line_width(2.4)
    ctx.move_to(*P(S_BUTT + 4))
    ctx.line_to(*P(S_BUTT + 22))
    ctx.stroke()
    ctx.restore()
    ctx.restore()


def _embers(ctx, d, n, ph):
    """Tàn lửa và vết cháy rải dọc cán, không đều để tự nhiên."""
    P = lambda s, w=0.0: (d[0] * s + n[0] * w, d[1] * s + n[1] * w)
    for i in range(6):
        s = -30.0 + i * 14.0 + 3.0 * math.sin(i * 2.3)
        x, y = P(s, 1.0 * math.sin(i * 1.7))
        _circle(ctx, x, y, 1.6, (0.25, 0.10, 0.04), outline=False)
    for i in range(3):
        s = -20.0 + i * 20.0
        x, y = P(s, 1.8)
        glow = 1.2 + 0.6 * abs(math.sin(TAU * ph * 2 + i))
        _circle(ctx, x, y, glow, (1.0, 0.45, 0.10), outline=False)


def _flames(ctx, d, n, ph):
    """Lửa bám quanh mũi khi state = burning, kèm quầng sáng ấm."""
    P = lambda s, w=0.0: (d[0] * s + n[0] * w, d[1] * s + n[1] * w)
    gx, gy = P(64.0, 0.0)
    ctx.save()
    ctx.set_source_rgba(1.0, 0.6, 0.2, 0.16)
    ctx.arc(gx, gy, 16.0, 0, TAU)
    ctx.fill()
    ctx.restore()
    for i in range(5):
        s = 60.0 + i * 4.0
        flick = math.sin(TAU * ph * 3.0 + i * 1.7)
        r = 4.0 + 2.0 * abs(flick) + (1.5 if i % 2 else 0.0)
        x, y = P(s, 2.5 * math.sin(i * 2.1))
        col = mix((1.0, 0.85, 0.30), (0.90, 0.20, 0.05), i / 4.0)
        _circle(ctx, x, y, r, col, outline=False)
    x, y = P(S_TIP + 4, 0.0)
    _circle(ctx, x, y, 3.2 + abs(math.sin(TAU * ph * 4)), (1.0, 0.95, 0.7), outline=False)


def _shaft(ctx, P, end_s, wood, wood_lit, wood_dark, burning, ph, d, n):
    """Cán khối trụ: nền giữa, mặt tối rõ phía bóng, mặt sáng rộng phía nguồn,
    dải phản quang hẹp và đường bóng (rim) sát mép sáng."""
    b, e = P(S_BUTT), P(end_s)
    _seg(ctx, b, e, 5.6, wood)
    # mặt tối (đối diện nguồn sáng): rộng, đậm
    _seg(ctx, P(S_BUTT + 2, -1.8), P(end_s - 2, -1.8), 2.6, wood_dark, outline=False)
    # mặt sáng: rộng, phía nguồn
    _seg(ctx, P(S_BUTT + 2, 1.4), P(end_s - 2, 1.4), 2.6, wood_lit, outline=False)
    # dải phản quang hẹp
    _seg(ctx, P(S_BUTT + 6, 2.2), P(end_s - 6, 2.2), 0.8, WOOD_HI, outline=False)
    # rim tối sát mép bóng
    _seg(ctx, P(S_BUTT + 2, -2.5), P(end_s - 2, -2.5), 0.6, shade(wood_dark, 0.7), outline=False)
    if burning:
        _embers(ctx, d, n, ph)
    else:
        for k in (-22.0, 2.0, 26.0):
            _seg(ctx, P(k, -0.6), P(k + 10.0, -0.6), 0.7, shade(WOOD, 0.55), outline=False)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ lao. Gốc = chỗ cầm tay. state: normal | burning | broken."""
    ang = _angle(anim, ph)
    d, n = _frame(ang)
    P = lambda s, w=0.0: (d[0] * s + n[0] * w, d[1] * s + n[1] * w)

    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    cord = hex2rgb(kit.get("mau_co", "#B71C1C"))

    broken = state == "broken"
    burning = state == "burning"
    end_s = BROKEN_END if broken else SHAFT_END
    wood = mix(WOOD, CHAR, 0.55) if burning else WOOD
    wood_lit = mix(WOOD_LIT, CHAR, 0.55) if burning else WOOD_LIT
    wood_dark = mix(WOOD_DARK, CHAR, 0.3) if burning else WOOD_DARK

    ctx.save()

    # 1. bóng đổ
    _shadow(ctx, d, n, broken)

    # 2. cán gỗ khối trụ
    _shaft(ctx, P, end_s, wood, wood_lit, wood_dark, burning, ph, d, n)

    # 3. đốt quấn dây màu cờ tại chỗ cầm, có dải sáng/tối và khe quấn
    band = [P(-9, -3.2), P(9, -3.2), P(9, 3.2), P(-9, 3.2)]
    _poly(ctx, band, cord, lw=1.2)
    _seg(ctx, P(-8, 1.9), P(8, 1.9), 1.2, mix(cord, (1, 1, 1), 0.45), outline=False)
    _seg(ctx, P(-8, -2.2), P(8, -2.2), 1.2, shade(cord, 0.45), outline=False)
    for s in range(-8, 9, 3):
        _seg(ctx, P(s, -3.2), P(s + 2, 3.2), 1.0, shade(cord, 0.55), outline=False)
    # bóng đốt quấn đổ xuống cán (phía tối)
    _seg(ctx, P(9.5, -3.2), P(14, -3.2), 1.6, shade(WOOD, 0.35), outline=False)

    # 4. tua dây rủ theo trọng lực
    base = P(-9, 0.0)
    sway = 1.8 * math.sin(TAU * ph)
    tip_tua = (base[0] + 2.0 + sway, base[1] + 13.0)
    _seg(ctx, base, tip_tua, 2.2, cord)
    _seg(ctx, (base[0] + 0.6, base[1] + 1.0), (tip_tua[0] - 0.4, tip_tua[1] - 2.0),
         0.8, mix(cord, (1, 1, 1), 0.3), outline=False)
    _circle(ctx, tip_tua[0], tip_tua[1], 2.7, cord)

    if not broken:
        # 5. cổ bọc đồng: nền, dải sáng phía nguồn, bóng tối phía dưới
        _poly(ctx, [P(53.0, -3.0), P(SHAFT_END, -3.0), P(SHAFT_END, 3.0), P(53.0, 3.0)],
              trim, lw=1.2)
        _seg(ctx, P(54.0, 1.8), P(SHAFT_END - 1.0, 1.8), 1.1, mix(trim, (1, 1, 1), 0.6), outline=False)
        _seg(ctx, P(54.0, -2.4), P(SHAFT_END - 1.0, -2.4), 1.0, shade(trim, 0.45), outline=False)
        # bóng cổ đồng đổ lên cán
        _seg(ctx, P(SHAFT_END + 0.5, -3.0), P(SHAFT_END + 5.0, -3.0), 1.8, shade(WOOD, 0.4), outline=False)

        # 6. mũi sắt hình lá: nửa tối (w<0) rõ, nửa sáng (w>0) rõ, sống mũi ở giữa
        pts = [P(s, w) for s, w in HEAD_PTS]
        _poly(ctx, pts, IRON, lw=1.6)
        dark_half = [P(S_TIP, 0.0), P(58.0, 0.0), P(58.0, -1.4), P(62.0, -3.2),
                     P(71.0, -3.8)]
        _poly(ctx, dark_half, IRON_DARK, outline=False)
        lit_half = [P(S_TIP, 0.0), P(71.0, 3.8), P(62.0, 3.2), P(58.0, 1.4), P(58.0, 0.0)]
        _poly(ctx, lit_half, IRON_LIT, outline=False)
        _seg(ctx, P(74.0, 0.0), P(60.0, 0.0), 1.0, IRON_DARK, outline=False)
        _seg(ctx, P(73.0, 1.8), P(63.0, 1.8), 1.0, (1, 1, 1), outline=False)
        _seg(ctx, P(69.0, 2.9), P(64.0, 2.6), 0.6, (1, 1, 1), outline=False)
        # viền sắt tối đậm mép dưới
        _seg(ctx, P(71.0, -3.6), P(62.0, -3.0), 0.7, shade(IRON_DARK, 0.6), outline=False)
    else:
        # cán gãy: đầu nhọn tước, mặt sáng và tối rõ
        _seg(ctx, P(end_s, 0.7), P(end_s + 7.0, 3.2), 1.6, wood_dark)
        _seg(ctx, P(end_s, -0.8), P(end_s + 5.0, -3.4), 1.4, wood_dark)
        _seg(ctx, P(end_s, 1.4), P(end_s + 6.0, 3.8), 0.7, wood_lit, outline=False)
        _poly(ctx, [P(end_s + 10.0, 6.0), P(end_s + 16.0, 8.0), P(end_s + 12.0, 4.0)],
              IRON_DARK, lw=1.2)
        _seg(ctx, P(end_s + 11.0, 5.4), P(end_s + 14.0, 6.6), 0.8, IRON_LIT, outline=False)

    # 7. lửa khi cháy
    if burning:
        _flames(ctx, d, n, ph)

    ctx.restore()
