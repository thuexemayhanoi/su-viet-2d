# -*- coding: utf-8 -*-
"""V31 - Súng thần cơ (hỏa khí, thế kỷ 15, Hồ Nguyên Trừng chế).
Vẽ bằng cairo theo phong cách cắt giấy Sử Việt 2D.
Gốc tọa độ = chỗ cầm tay, hướng sang phải. 100 đơn vị = 1,8 m.
Ánh sáng: nguồn chính từ trên-trái; bóng đổ xuống-phải; mặt dưới tối (terminator), rim light nhẹ phía dưới-phải.
Chỉ dùng math, pycairo và engine.rig (tiện ích tô màu/đường)."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "V31", "ten": "Súng thần cơ", "length_m": 1.44, "kind": "weapon"}

TAU = math.tau
WOOD = (0.44, 0.28, 0.14)
WOOD_DK = (0.28, 0.17, 0.08)
WOOD_LT = (0.68, 0.48, 0.28)
BRONZE = (0.60, 0.42, 0.20)
BRONZE_LT = (1.0, 0.92, 0.72)
IRON = (0.34, 0.34, 0.36)
IRON_LT = (0.70, 0.70, 0.74)
CORD = (0.20, 0.14, 0.09)
SMOKE = (0.62, 0.60, 0.58)
RIM = (0.95, 0.80, 0.55)
SHADOW_OFF = (4.0, 6.0)
MUZZLE_X = 58.0
BREECH_X = 8.0
BRK_X = 36.0
# báng gỗ: thân thuôn, mũi báng cong, gót báng tròn
STOCK = [(-25, -3), (-14, -6.5), (4, -6.5), (12, -3.5), (11, 1), (7, 5.5),
         (0, 7.8), (-9, 9.8), (-19, 10.2), (-25, 6.0)]
BUTT_PLATE = [(-26, -3.6), (-21.5, -4.0), (-21.0, 7.2), (-25.8, 6.6)]
SIGHT_X = MUZZLE_X - 3.0


# ---------------------------------------------------------------- tiện ích nội bộ
def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _pulse(ph, a, b):
    if a < ph < b:
        return math.sin(math.pi * (ph - a) / (b - a))
    return 0.0


def _xp(p, xf):
    """Biến đổi một điểm: xf = (cx, cy, góc rad, dx, dy)."""
    if xf is None:
        return p
    cx, cy, a, dx, dy = xf
    c, s = math.cos(a), math.sin(a)
    x, y = p[0] - cx, p[1] - cy
    return (cx + x * c - y * s + dx, cy + x * s + y * c + dy)


def _xfs(pts, xf):
    return [_xp(p, xf) for p in pts]


def _r(x):
    """Bán kính nòng: thu nhỏ về phía họng."""
    return 5.2 + 1.1 * (x - BREECH_X) / (MUZZLE_X - BREECH_X)


def _band(x0, x1, a, b, n=8):
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    top = [(x, a * _r(x)) for x in xs]
    bot = [(x, b * _r(x)) for x in xs[::-1]]
    return top + bot


def _shadow(ctx, shapes):
    """Bóng đổ hắt xuống-phải, nhiều lớp mờ dần."""
    for alpha, spread in ((0.22, 0.8), (0.12, 1.3), (0.06, 2.0)):
        for pts in shapes:
            _path(ctx, [(x + SHADOW_OFF[0] * spread, y + SHADOW_OFF[1] * spread) for x, y in pts])
        _c(ctx, (0.05, 0.03, 0.02), alpha)
        ctx.fill()


def _occlusion(ctx, x, y, rx, ry, a):
    """Bóng tiếp xúc mềm (ambient occlusion) dạng elip."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
    g.add_color_stop_rgba(0.0, 0.05, 0.03, 0.02, a)
    g.add_color_stop_rgba(1.0, 0.05, 0.03, 0.02, 0.0)
    ctx.set_source(g)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.fill()
    ctx.restore()


def _glow(ctx, x, y, r, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0.0, 1.0, 0.80, 0.35, a)
    g.add_color_stop_rgba(0.5, 1.0, 0.55, 0.15, a * 0.4)
    g.add_color_stop_rgba(1.0, 1.0, 0.45, 0.10, 0.0)
    ctx.set_source(g)
    ctx.arc(x, y, r, 0, TAU)
    ctx.fill()


def _puff(ctx, x, y, r, a):
    ctx.arc(x, y, r, 0, TAU)
    _c(ctx, SMOKE, a)
    ctx.fill()


# ---------------------------------------------------------------- các bộ phận
def _stock(ctx, cord):
    """Báng gỗ: gradient đổ khối, cạnh sáng phía trên, mặt dưới tối, vân gỗ cong."""
    g = cairo.LinearGradient(0, -6.5, 0, 10.2)
    g.add_color_stop_rgb(0.0, *mix(WOOD, (1.0, 0.9, 0.7), 0.42))
    g.add_color_stop_rgb(0.40, *WOOD)
    g.add_color_stop_rgb(0.80, *shade(WOOD, 0.55))
    g.add_color_stop_rgb(1.0, *shade(WOOD, 0.35))
    _path(ctx, STOCK)
    ctx.set_source(g)
    ctx.fill_preserve()
    _c(ctx, OUTLINE)
    ctx.set_line_width(2.0)
    ctx.stroke()
    # cạnh sáng phía trên (rim hướng ánh sáng)
    _seg(ctx, (-13, -5.0), (3, -5.2), 1.2, WOOD_LT, outline=False)
    # chuyển tiếp terminator: mặt dưới tối và rim light ở mép dưới
    _seg(ctx, (-17, 8.6), (3, 8.4), 1.8, WOOD_DK, outline=False)
    _seg(ctx, (-14, 10.8), (2, 9.6), 0.7, RIM, outline=False)
    # vân gỗ cong
    for i in range(3):
        y = -2.0 + 3 * i
        ctx.move_to(-20, y)
        ctx.curve_to(-12, y - 0.8, -3, y + 0.8, 7, y + 0.4)
        ctx.set_line_width(0.6)
        _c(ctx, WOOD_DK, 0.8)
        ctx.stroke()
    # dây quấn chỗ cầm
    for x in (-8, -4, 0, 4):
        _seg(ctx, (x + 0.8, -4.5), (x - 0.4, 8.6), 1.2, shade(cord, 0.5), outline=False)
        _seg(ctx, (x, -5.2), (x - 1.2, 8.5), 1.5, cord, outline=False)
        _seg(ctx, (x + 0.5, -4.8), (x - 0.7, 8.0), 0.5, mix(cord, (1, 1, 1), 0.28), outline=False)
    # bản đệm sắt ở gót báng
    _poly(ctx, BUTT_PLATE, IRON, lw=1.2)
    _seg(ctx, (-24.5, -2.5), (-22.5, -2.8), 0.6, IRON_LT, outline=False)


def _tube(ctx, x0, x1, xf=None):
    """Nòng đồng: gradient hình trụ, vệt phản quang, rim light dưới-phải."""
    full = _xfs(_band(x0, x1, -1.0, 1.0), xf)
    xm = (x0 + x1) / 2
    r = _r(xm)
    p0 = _xp((xm, -r), xf)
    p1 = _xp((xm, r), xf)
    g = cairo.LinearGradient(p0[0], p0[1], p1[0], p1[1])
    g.add_color_stop_rgb(0.0, *mix(BRONZE, BRONZE_LT, 0.55))
    g.add_color_stop_rgb(0.30, *BRONZE)
    g.add_color_stop_rgb(0.78, *shade(BRONZE, 0.55))
    g.add_color_stop_rgb(1.0, *shade(BRONZE, 0.30))
    _path(ctx, full)
    ctx.set_source(g)
    ctx.fill_preserve()
    _c(ctx, OUTLINE)
    ctx.set_line_width(2.0)
    ctx.stroke()
    a = (x0 + 2, -0.66 * _r(x0 + 2))
    b = (x1 - 2, -0.66 * _r(x1 - 2))
    _seg(ctx, _xp(a, xf), _xp(b, xf), 1.1, BRONZE_LT, outline=False)
    c = (x0 + 2, 0.86 * _r(x0 + 2))
    d = (x1 - 2, 0.86 * _r(x1 - 2))
    _seg(ctx, _xp(c, xf), _xp(d, xf), 0.6, RIM, outline=False)


def _breech_details(ctx, broken):
    """Đai sắt có đinh tán, lỗ châm và chảo mồi."""
    for x in (22.0, 40.0, 52.0):
        if broken and x > BRK_X - 2:
            continue
        hw = 1.7
        r = _r(x)
        _poly(ctx, [(x - hw, -r - 1.4), (x + hw, -r - 1.4), (x + hw, r + 1.4), (x - hw, r + 1.4)], IRON, lw=1.0)
        _seg(ctx, (x - hw + 0.5, -r - 0.6), (x - hw + 0.5, r - 0.6), 0.6, IRON_LT, outline=False)
        _circle(ctx, x, -r * 0.45, 0.8, IRON_LT, outline=False)
        _circle(ctx, x, r * 0.45, 0.8, IRON_LT, outline=False)
    _circle(ctx, 16.0, -5.6, 1.5, (0.08, 0.05, 0.03), outline=False)
    _poly(ctx, [(13, -6), (20, -6), (19, -9.5), (14, -9.5)], IRON, lw=1.2)
    _seg(ctx, (13.5, -9.0), (19.0, -9.0), 0.6, IRON_LT, outline=False)


def _muzzle(ctx, xf=None):
    """Họng súng: một elip tối duy nhất, có vành sáng."""
    cx, cy = _xp((MUZZLE_X, 0.0), xf)
    a = xf[2] if xf else 0.0
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(a)
    ctx.scale(0.35, 1.0)
    ctx.arc(0, 0, _r(MUZZLE_X), 0, TAU)
    ctx.restore()
    _c(ctx, (0.10, 0.08, 0.06))
    ctx.fill_preserve()
    _c(ctx, OUTLINE)
    ctx.set_line_width(1.5)
    ctx.stroke()
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(a)
    ctx.scale(0.35, 1.0)
    ctx.arc(0, 0, _r(MUZZLE_X) * 0.62, 0, TAU)
    ctx.restore()
    _c(ctx, (0.30, 0.22, 0.14))
    ctx.set_line_width(1.0)
    ctx.stroke()


def _front_sight(ctx, xf):
    """Ruồi ngắm bằng đồng: thân đậm hơn để đọc được ở cỡ nhỏ."""
    base = _xp((SIGHT_X, -_r(MUZZLE_X) - 0.5), xf)
    tip = _xp((SIGHT_X, -_r(MUZZLE_X) - 3.6), xf)
    _seg(ctx, base, tip, 2.0, BRONZE)
    _circle(ctx, tip[0], tip[1], 1.2, BRONZE_LT, outline=False)


def _match_and_lever(ctx, k, ph, lit_glow):
    """Cò đòn bẩy kẹp ngòi cháy; bóp cò thì ngòi hạ xuống chảo mồi."""
    pivot = (10.0, -10.0)
    tip = (16.0 + 3.0 * k, -6.0 + 2.5 * k)
    # cần cò hình chữ L, có bóng và vệt sáng
    _seg(ctx, pivot, (pivot[0] + 3, pivot[1] - 3.5), 2.2, IRON)
    _seg(ctx, pivot, tip, 1.8, IRON)
    _seg(ctx, (pivot[0], pivot[1] - 0.4), tip, 0.6, IRON_LT, outline=False)
    _circle(ctx, pivot[0], pivot[1], 1.8, IRON, lw=1.0)
    # kẹp ngòi cháy
    _poly(ctx, [(tip[0] - 1.6, tip[1] - 0.8), (tip[0] + 1.6, tip[1] - 0.8),
                (tip[0] + 1.0, tip[1] + 1.0), (tip[0] - 1.0, tip[1] + 1.0)], IRON, lw=0.8)
    flicker = 0.4 * math.sin(TAU * ph * 3)
    if lit_glow > 0:
        _glow(ctx, tip[0], tip[1], 18 + 10 * k, lit_glow)
    _circle(ctx, tip[0], tip[1], 1.9 + flicker, (1.0, 0.60, 0.18), outline=False)
    return tip


def _ramrod(ctx, ph):
    """Cần thông nòng: đẩy thuốc và đạn vào họng."""
    rod_x = 30.0 + 34.0 * (0.5 + 0.5 * math.sin(TAU * ph))
    _seg(ctx, (-4, 9.5), (rod_x, 9.5), 2.0, WOOD_DK)
    _circle(ctx, rod_x, 9.5, 1.8, WOOD_DK, outline=False)
    for i in range(4):
        t = (ph * 2 + i / 4) % 1
        _circle(ctx, 16.5 + i * 0.8, -9.0 + 5.0 * t, 0.9, (0.12, 0.10, 0.08), outline=False)


def _tassel(ctx, ph, trim, tassel_c):
    """Tua đỏ đung đưa nhẹ: có cán, cụm sợi và điểm sáng."""
    sway = 1.2 * math.sin(TAU * ph)
    tx = -9.0 + sway
    _seg(ctx, (-9, 11), (tx, 16), 1.8, CORD, outline=False)
    _circle(ctx, -9, 10, 1.8, trim, lw=1.0)
    for dx in (-1.6, 0.0, 1.6):
        _seg(ctx, (tx, 16.5), (tx + dx + sway * 0.4, 22.5), 1.0, tassel_c, outline=False)
    _circle(ctx, tx, 18.0, 2.2, tassel_c)
    _circle(ctx, tx - 0.6, 17.2, 0.8, mix(tassel_c, (1, 1, 1), 0.4), outline=False)


def _sparks_and_smoke(ctx, ph, burning, shoot_k, broken):
    if shoot_k > 0:
        for i in range(3):
            t = (ph * 3 + i * 0.25) % 1
            _puff(ctx, MUZZLE_X + 4 + 14 * t, -6 - 16 * t, 3 + 6 * t, 0.35 * (1 - t) * shoot_k + 0.1)
    if burning or broken:
        for i in range(3):
            t = (ph + i / 3) % 1
            _puff(ctx, MUZZLE_X + 2 + 18 * t, -6 - 26 * t, 3 + 9 * t, 0.35 * (1 - t))
    if burning:
        for i in range(5):
            t = (ph * 3 + i * 0.2) % 1
            sx = 17 + 10 * t * math.cos(i * 1.3)
            sy = -6 - 14 * t
            _circle(ctx, sx, sy, 1.4 * (1 - t) + 0.3, (1.0, 0.72, 0.25), outline=False)


# ---------------------------------------------------------------- hàm chính
def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    tassel_c = hex2rgb(kit.get("mau_co", "#B71C1C"))
    shoot = anim in ("aim", "attack", "fire")
    k = _pulse(ph, 0.50, 0.62) if shoot else 0.0
    broken = state == "broken"
    burning = state == "burning"

    xf_tip = (BRK_X, 0.0, math.radians(10), 2.0, 4.0) if broken else None
    pieces = [(BREECH_X, BRK_X if broken else MUZZLE_X, None)]
    if broken:
        pieces.append((BRK_X, MUZZLE_X, xf_tip))

    ctx.save()
    ctx.translate(-3.0 * k, 0.0)
    ctx.rotate(math.radians(-3.0 * k))

    # 1. bóng đổ + bóng tiếp xúc (AO) dưới báng và dưới nòng
    shapes = [STOCK] + [_xfs(_band(a, b, -1.0, 1.0), xf) for a, b, xf in pieces]
    _shadow(ctx, shapes)
    _occlusion(ctx, -8.0, 12.8, 12.0, 2.2, 0.40)
    _occlusion(ctx, 30.0, 6.6, 26.0, 1.6, 0.18)

    # 2. báng gỗ và tua đỏ
    _stock(ctx, CORD)
    _tassel(ctx, ph, trim, tassel_c)
    _occlusion(ctx, 11.0, -3.0, 4.0, 5.0, 0.45)

    # 3. nòng đồng
    for a, b, xf in pieces:
        _tube(ctx, a, b, xf)
    _breech_details(ctx, broken)
    _muzzle(ctx, xf_tip)
    if not broken:
        _front_sight(ctx, None)
    else:
        _seg(ctx, (BRK_X, -7.5), (BRK_X - 2.0, 7.5), 1.3, (0.10, 0.07, 0.05), outline=False)

    # 4. cò và ngòi cháy (nguồn sáng ấm thứ cấp)
    glow = 0.60 if burning else (0.25 + 0.5 * k if k > 0 else 0.0)
    if not broken:
        _match_and_lever(ctx, k, ph, glow)

    # 5. cần thông khi nạp đạn
    if anim == "reload" and not broken:
        _ramrod(ctx, ph)

    # 6. khói, tia lửa
    _sparks_and_smoke(ctx, ph, burning, k, broken)

    ctx.restore()
