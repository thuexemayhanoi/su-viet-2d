# -*- coding: utf-8 -*-
"""V41 - Kiếm Thuận Thiên (biểu tượng, truyền thuyết hồ Gươm), kiểu cắt giấy 2D bằng cairo.

Gốc tọa độ = chỗ cầm chuôi. Khi góc = 0 lưỡi hướng sang phải (+x).
100 đơn vị = 1,8 m; kiếm dài ~0,95 m ≈ 53 đơn vị (tính cả đốc).
Nguồn sáng: trên-trái (mép trên/trái sáng, mép dưới/phải tối, bóng đổ lệch xuống-phải).
state: normal | burning (quầng vàng truyền thuyết) | broken (gãy đầu lưỡi)."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "V41", "ten": "Kiếm Thuận Thiên", "length_m": 0.95, "kind": "weapon"}

TAU = math.tau
STEEL = (0.80, 0.82, 0.86)
STEEL_DARK = (0.50, 0.54, 0.60)
STEEL_HI = (0.97, 0.98, 1.00)
BRONZE = (0.72, 0.55, 0.22)
BRONZE_HI = (0.95, 0.84, 0.50)
BRONZE_DK = (0.42, 0.28, 0.10)
JADE = (0.20, 0.55, 0.42)
JADE_HI = (0.66, 0.92, 0.80)
JADE_DK = (0.10, 0.30, 0.22)
CORD = (0.22, 0.13, 0.07)
WRAP = (0.66, 0.47, 0.26)
WRAP_DK = (0.22, 0.12, 0.05)
WRAP_HI = (0.86, 0.68, 0.42)
LACQUER = (0.30, 0.12, 0.08)
SHADOW = (0.08, 0.05, 0.03)
GLOW = (1.00, 0.84, 0.35)
BOUNCE = (0.62, 0.66, 0.74)

BASE_X = 7.0     # lưỡi bắt đầu sau cổ kiếm
BL = 38.0        # chiều dài lưỡi đầy đủ (đơn vị)
PX = -7.0        # tâm vòng đốc
RING_R = 3.9     # đốc ngọc lớn hơn để đọc được ở cỡ nhỏ


def _smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def _pose(anim, ph):
    """Trả về (góc độ, tỉ lệ lưỡi đã rút [0..1], cường độ chớp sáng)."""
    if anim == "draw":
        if ph < 0.45:
            return 15.0, _smooth(ph / 0.45), 0.0
        u = _smooth((ph - 0.45) / 0.35)
        return 15.0 - 120.0 * u, 1.0, (1.0 if ph > 0.85 else 0.0)
    if anim == "raise":
        u = _smooth(ph / 0.6)
        return 15.0 - 120.0 * u, 1.0, (1.0 if ph > 0.75 else 0.0)
    if anim == "slash":
        u = _smooth(ph)
        return -100.0 + 170.0 * u, 1.0, (1.0 if 0.45 < ph < 0.6 else 0.0)
    if anim in ("walk", "run"):
        return -20.0 + 6.0 * math.sin(TAU * ph), 1.0, 0.0
    return -10.0 + 3.0 * math.sin(TAU * ph), 1.0, 0.0


def _rot(x, y, th):
    c, s = math.cos(th), math.sin(th)
    return (x * c - y * s, x * s + y * c)


def _blade_pts(L, broken):
    """Lưỡi dài L: gốc rộng, thon dần về mũi; gãy thì mũi cụt có răng cưa."""
    n = 8
    up, lo = [], []
    for i in range(n + 1):
        t = i / n
        x = BASE_X + L * t
        w = 3.5 if broken else 3.5 * (1.0 - t ** 3)
        up.append((x, -w))
        lo.append((x, w))
    if broken:
        xe = BASE_X + L
        jag = [(xe + 1.5, -1.0), (xe + 0.2, 0.5), (xe + 1.8, 2.0)]
        return up + jag + lo[::-1]
    return up + lo[::-1]


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _fill(ctx, pts, rgb, a=1.0):
    _path(ctx, pts)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.fill()


def _shadow(ctx, th, L, broken):
    """Bóng đổ hai lớp, lệch xuống-phải theo nguồn sáng trên-trái."""
    ctx.save()
    for dx, dy, a in ((5.5, 6.5, 0.10), (3.8, 4.6, 0.20)):
        ctx.save()
        ctx.translate(dx, dy)
        ctx.rotate(th)
        if L > 1.0:
            _fill(ctx, _blade_pts(L, broken), SHADOW, a)
        _fill(ctx, [(4.5, -9), (7.5, -9), (7.5, 9), (4.5, 9)], SHADOW, a)
        _fill(ctx, [(-4, -3), (4.5, -3), (4.5, 3), (-4, 3)], SHADOW, a)
        ctx.restore()
    ctx.restore()


def _tassel_shadow(ctx, ph, ax, ay):
    """Bóng tua đỏ đổ xuống-phải, mờ 30%, cùng nguồn sáng với kiếm."""
    ctx.save()
    ctx.translate(4.0, 5.5)
    ctx.push_group()
    _tassel(ctx, ph, ax, ay, SHADOW)
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(0.30)
    ctx.restore()


def _glow(ctx, L):
    """Quầng vàng truyền thuyết, gradient tỏa tròn mềm."""
    mid = BASE_X + L * 0.5
    pat = cairo.RadialGradient(mid, 0, 0, mid, 0, 30)
    pat.add_color_stop_rgba(0.0, GLOW[0], GLOW[1], GLOW[2], 0.55)
    pat.add_color_stop_rgba(0.5, GLOW[0], GLOW[1], GLOW[2], 0.22)
    pat.add_color_stop_rgba(1.0, GLOW[0], GLOW[1], GLOW[2], 0.0)
    ctx.set_source(pat)
    ctx.arc(mid, 0, 30, 0, TAU)
    ctx.fill()


def _blade(ctx, L, broken):
    """Lưỡi: nửa trên sáng, nửa dưới khuất sáng có chuyển sắc, rãnh giữa, bounce mép dưới."""
    pts = _blade_pts(L, broken)
    _path(ctx, pts)
    ctx.set_source_rgb(*STEEL)
    ctx.fill_preserve()
    ctx.save()
    ctx.clip()
    g = cairo.LinearGradient(0, -3.5, 0, 3.5)
    g.add_color_stop_rgb(0.0, *STEEL_HI)
    g.add_color_stop_rgb(0.45, *STEEL)
    g.add_color_stop_rgb(0.75, *shade(STEEL, 0.70))
    g.add_color_stop_rgb(1.0, *shade(STEEL, 0.55))
    ctx.set_source(g)
    ctx.rectangle(BASE_X - 2, -4, L + 6, 8)
    ctx.fill()
    # rãnh (fuller) giữa lưỡi
    ctx.set_line_width(0.9)
    ctx.move_to(BASE_X + 3.0, 0.2)
    ctx.line_to(BASE_X + L * 0.72, 0.2)
    ctx.set_source_rgba(STEEL_DARK[0], STEEL_DARK[1], STEEL_DARK[2], 0.9)
    ctx.stroke()
    # dải sáng mép trên đón nguồn sáng
    ctx.set_line_width(1.1)
    ctx.move_to(BASE_X + 1.5, -2.0)
    ctx.line_to(BASE_X + L * 0.65, -1.2)
    ctx.set_source_rgb(*STEEL_HI)
    ctx.stroke()
    # ánh phản xạ (bounce) mờ ở mép dưới
    ctx.set_line_width(0.7)
    ctx.move_to(BASE_X + 2.0, 2.9)
    ctx.line_to(BASE_X + L * 0.55, 2.2)
    ctx.set_source_rgba(BOUNCE[0], BOUNCE[1], BOUNCE[2], 0.7)
    ctx.stroke()
    # bóng tiếp xúc (AO) sát bát kiếm
    ag = cairo.LinearGradient(BASE_X, 0, BASE_X + 4.0, 0)
    ag.add_color_stop_rgba(0.0, SHADOW[0], SHADOW[1], SHADOW[2], 0.55)
    ag.add_color_stop_rgba(1.0, SHADOW[0], SHADOW[1], SHADOW[2], 0.0)
    ctx.set_source(ag)
    ctx.rectangle(BASE_X, -4, 4.0, 8)
    ctx.fill()
    ctx.restore()
    _path(ctx, pts)
    ctx.set_line_width(1.5)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke()


def _guard(ctx, trim):
    """Bát kiếm đồng: thân cong nhẹ, mặt sáng trên-trái, mặt tối dưới-phải, hai đầu cầu."""
    pts = [(4.2, -9.0), (5.6, -8.2), (7.6, -7.4), (8.2, 0.0), (7.6, 7.4), (5.6, 8.2), (4.2, 9.0), (4.6, 0.0)]
    _path(ctx, pts)
    g = cairo.LinearGradient(4.2, -9.0, 8.2, 9.0)
    g.add_color_stop_rgb(0.0, *BRONZE_HI)
    g.add_color_stop_rgb(0.45, *BRONZE)
    g.add_color_stop_rgb(1.0, *BRONZE_DK)
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_line_width(1.5)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke()
    _seg(ctx, (5.0, -7.6), (5.0, 7.6), 0.9, BRONZE_HI, outline=False)
    _seg(ctx, (6.7, -6.8), (6.7, 6.8), 0.8, shade(BRONZE, 0.55), outline=False)
    _seg(ctx, (5.9, -5.0), (5.9, 5.0), 0.7, mix(BRONZE, trim, 0.5), outline=False)
    for y in (-9.2, 9.2):
        _circle(ctx, 6.0, y, 2.6, BRONZE, lw=1.4)
        _circle(ctx, 5.2, y - 0.9, 0.9, BRONZE_HI, outline=False)
        ctx.arc(6.3, y + 0.6, 1.6, 0.3, 1.5)
        ctx.set_source_rgba(BRONZE_DK[0], BRONZE_DK[1], BRONZE_DK[2], 0.8)
        ctx.set_line_width(0.6)
        ctx.stroke()


def _grip(ctx):
    """Chuôi gỗ quấn dây: dải quấn chéo sáng/tối rõ, rìa trên sáng, rìa dưới tối."""
    _poly(ctx, [(-4.2, -3.2), (4.6, -3.2), (4.6, 3.2), (-4.2, 3.2)], CORD, lw=1.5)
    _seg(ctx, (-3.6, -2.2), (4.0, -2.2), 0.9, mix(CORD, (1, 1, 1), 0.22), outline=False)
    for i in range(5):
        x = -3.6 + i * 1.8
        _seg(ctx, (x, -3.2), (x + 1.2, 3.2), 1.2, WRAP, outline=False)
        _seg(ctx, (x + 0.5, -3.0), (x + 1.4, -1.0), 0.6, WRAP_HI, outline=False)
        _seg(ctx, (x + 1.2, -3.2), (x + 1.8, 3.2), 0.7, WRAP_DK, outline=False)
    _seg(ctx, (-4.0, 2.6), (4.4, 2.6), 1.0, shade(CORD, 0.5), outline=False)


def _ring(ctx, cx, cy, r, rgb, hi, dk):
    """Đốc tròn ngọc bích: khối tròn, sáng trên-trái, tối dưới-phải, viền đậm."""
    ctx.arc(cx, cy, r, 0, TAU)
    g = cairo.RadialGradient(cx - r * 0.4, cy - r * 0.4, 0.5, cx, cy, r)
    g.add_color_stop_rgb(0.0, *hi)
    g.add_color_stop_rgb(0.5, *rgb)
    g.add_color_stop_rgb(1.0, *dk)
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_source_rgb(*OUTLINE)
    ctx.set_line_width(1.6)
    ctx.stroke()
    ctx.arc(cx, cy, r - 0.9, math.pi * 1.05, math.pi * 1.45)
    ctx.set_source_rgba(1.0, 1.0, 0.95, 0.85)
    ctx.set_line_width(0.8)
    ctx.stroke()
    # điểm sáng nhỏ (specular) trên-trái
    _circle(ctx, cx - r * 0.45, cy - r * 0.45, r * 0.22, (1.0, 1.0, 0.95), outline=False)


def _tassel(ctx, ph, ax, ay, tassel_col):
    """Tua đỏ rủ từ đốc: dải thon, sáng trái, tối phải, quả cầu cuối có khối."""
    sway = 2.0 * math.sin(TAU * ph)
    mx, my = ax + sway * 0.4, ay + 7.0
    ex, ey = ax + sway, ay + 14.0
    base = shade(tassel_col, 0.7)
    ctx.move_to(ax - 1.4, ay)
    ctx.curve_to(mx - 1.6, my, ex - 1.4, ey - 4, ex - 1.2, ey)
    ctx.line_to(ex + 1.2, ey)
    ctx.curve_to(ex + 1.4, ey - 4, mx + 1.6, my, ax + 1.4, ay)
    ctx.close_path()
    ctx.set_source_rgb(*base)
    ctx.fill_preserve()
    ctx.set_source_rgb(*OUTLINE)
    ctx.set_line_width(1.2)
    ctx.stroke()
    _seg(ctx, (ax - 0.4, ay + 1.0), (ex - 0.4, ey - 1.0), 0.8,
         mix(tassel_col, (1, 0.9, 0.8), 0.28), outline=False)
    _circle(ctx, ex, ey + 1.6, 3.0, tassel_col, lw=1.3)
    _circle(ctx, ex - 1.0, ey + 0.4, 1.0, (1.0, 0.85, 0.8), outline=False)
    _seg(ctx, (ex + 1.2, ey + 1.4), (ex + 1.2, ey + 3.2), 1.0, shade(tassel_col, 0.5), outline=False)


def _sheath_mouth(ctx, trim, ext):
    """Miệng vỏ ôm cổ lưỡi khi đang rút; độ mờ tỉ lệ với mức rút (ext)."""
    a = max(0.25, min(1.0, 1.2 - ext))
    ctx.save()
    ctx.push_group()
    _poly(ctx, [(7.5, -4.8), (10.5, -4.8), (10.5, 4.8), (7.5, 4.8)], LACQUER, lw=1.2)
    _seg(ctx, (7.8, -3.4), (10.2, -3.4), 0.8, shade(trim, 1.1), outline=False)
    _seg(ctx, (7.8, 3.6), (10.2, 3.6), 0.9, shade(LACQUER, 0.5), outline=False)
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)
    ctx.restore()


def _glint(ctx, x, y, k):
    """Tia sáng bốn cánh tại mũi kiếm khi chớp."""
    r = 6.0 * k
    _seg(ctx, (x - r, y), (x + r, y), 1.4, (1.0, 1.0, 0.92), outline=False)
    _seg(ctx, (x, y - r), (x, y + r), 1.4, (1.0, 1.0, 0.92), outline=False)
    d = r * 0.6
    _seg(ctx, (x - d, y - d), (x + d, y + d), 0.9, (1.0, 0.97, 0.80), outline=False)
    _seg(ctx, (x - d, y + d), (x + d, y - d), 0.9, (1.0, 0.97, 0.80), outline=False)
    ctx.arc(x, y, 2.4 * k, 0, TAU)
    ctx.set_source_rgba(1.0, 1.0, 0.95, 0.9)
    ctx.fill()


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ kiếm Thuận Thiên. Gốc = chỗ cầm chuôi, hướng sang phải khi góc 0."""
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    tassel_col = hex2rgb(kit.get("mau_co", "#B71C1C"))
    broken = state == "broken"
    L = BL * (0.62 if broken else 1.0)
    theta, ext, flash = _pose(anim, ph)
    L_vis = L * ext
    th = math.radians(theta)
    ctx.save()

    # 1. bóng đổ của kiếm và tua trên nền
    _shadow(ctx, th, L_vis, broken)
    ax, ay = _rot(PX, 3.4, th)
    _tassel_shadow(ctx, ph, ax, ay)

    # 2. tua đỏ treo từ đốc (toạ độ thế giới)
    _tassel(ctx, ph, ax, ay, tassel_col)

    # 3. phần kiếm trong hệ quay quanh chuôi
    ctx.save()
    ctx.rotate(th)

    if state == "burning":
        _glow(ctx, L_vis if L_vis > 1 else BL * 0.5)

    if L_vis > 1.0:
        _blade(ctx, L_vis, broken)

    if anim == "draw" and ext < 0.98:
        _sheath_mouth(ctx, trim, ext)

    _guard(ctx, trim)
    _grip(ctx)
    _ring(ctx, PX, 0.0, RING_R, JADE, JADE_HI, JADE_DK)
    _circle(ctx, PX - RING_R - 0.6, 0.0, 1.3, trim, outline=False)
    _circle(ctx, PX - RING_R - 0.9, -0.4, 0.45, (1.0, 0.97, 0.85), outline=False)

    ctx.restore()

    # 4. chớp sáng khi giơ cao (toạ độ thế giới tại mũi kiếm)
    if flash > 0 and L_vis > 1.0:
        tx, ty = _rot(BASE_X + L_vis, 0.0, th)
        _glint(ctx, tx, ty, flash)

    ctx.restore()
