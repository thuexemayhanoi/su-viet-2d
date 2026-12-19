# -*- coding: utf-8 -*-
"""Nỏ Việt (V04) - đạo cụ vũ khí tầm xa, vẽ kiểu cắt giấy bằng cairo.
Gốc (0,0) = chỗ cầm tay; hướng sang phải; 100 đơn vị = 1,8 m.
Nguồn sáng: trên-trái. Mặt tối luôn ở dưới-phải.
Chỉ dùng math và engine.rig (pycairo do ctx truyền vào)."""
import math
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix, OUTLINE

META = {"id": "V04", "ten": "Nỏ Việt", "length_m": 1.0, "kind": "weapon"}

TAU = math.tau
WOOD = (0.45, 0.30, 0.15)
IRON = (0.55, 0.55, 0.58)
HEMP = (0.92, 0.89, 0.80)
BLACK = (0.0, 0.0, 0.0)


def _setc(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ease(x):
    x = max(0.0, min(1.0, x))
    return 0.5 - 0.5 * math.cos(math.pi * x)


def _cycle(ph):
    """Chu kỳ bắn: kéo dây (0-0.5), giữ (0.5-0.55), buông (0.55-0.6), tên bay (0.56-0.72),
    nạp tên lại (sau 0.85). Trả về (độ căng d, có tên trên rãnh, tiến độ bay hoặc -1)."""
    t = ph % 1.0
    if t < 0.5:
        d = _ease(t / 0.5)
    elif t < 0.55:
        d = 1.0
    elif t < 0.6:
        d = 1.0 - (t - 0.55) / 0.05
    else:
        d = 0.0
    bolt_on = t < 0.56 or t >= 0.85
    fly = (t - 0.56) / 0.16 if 0.56 <= t < 0.72 else -1.0
    return d, bolt_on, fly


def _tips(d, broken):
    """Hai đầu cung (trên, dưới) theo độ căng d; cung gãy thì đầu trên rủ thấp."""
    tipx = 22 - 8 * d
    up = (28.0, -17.0) if broken else (tipx, -28.0)
    dn = (tipx, 28.0)
    return up, dn


# ---------------------------------------------------------------- hình học cung
def _bez(P, t):
    u = 1.0 - t
    a, b, c, e = u * u * u, 3 * u * u * t, 3 * u * t * t, t * t * t
    return (a * P[0][0] + b * P[1][0] + c * P[2][0] + e * P[3][0],
            a * P[0][1] + b * P[1][1] + c * P[2][1] + e * P[3][1])


def _limb_ctrl(sgn, d, broken):
    up, dn = _tips(d, broken)
    ex, ey = up if sgn < 0 else dn
    return [(30.0, sgn * 3.0), (34.0, sgn * 12.0), (ex + 6, ey - sgn * 6), (ex, ey)]


def _band_w(t):
    """Bán kính nhánh cung theo t (0 ở chân cung, 1 ở đầu): dày giữa, thuôn về đầu."""
    return 3.4 + 0.6 * math.sin(math.pi * t) - 1.9 * t


def _limb_band(P, scale, dx=0.0, dy=0.0, n=14):
    pts = [_bez(P, i / n) for i in range(n + 1)]
    L, R = [], []
    for i, p in enumerate(pts):
        a = pts[max(0, i - 1)]
        b = pts[min(n, i + 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / ln, tx / ln
        w = scale * _band_w(i / n)
        L.append((p[0] + nx * w + dx, p[1] + ny * w + dy))
        R.append((p[0] - nx * w + dx, p[1] - ny * w + dy))
    return L + R[::-1]


def _fill_pts(ctx, pts, rgb, a=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _setc(ctx, rgb, a)
    ctx.fill()


def _stroke_limb(ctx, sgn, d, broken, rgb):
    """Nhánh cung đổ khối: viền nâu sẫm, mặt tối dưới-phải, thân sáng lệch trên-trái, dải sáng hẹp."""
    P = _limb_ctrl(sgn, d, broken)
    _poly(ctx, _limb_band(P, 1.22), shade(rgb, 0.55), outline=True, lw=1.6)
    _poly(ctx, _limb_band(P, 1.0, 0.4, 0.5), shade(rgb, 0.82), outline=False)
    _poly(ctx, _limb_band(P, 0.72, -0.9, -0.9), rgb, outline=False)
    _poly(ctx, _limb_band(P, 0.26, -1.4, -1.4), mix(rgb, (1, 1, 1), 0.40), outline=False)


def _shadow(ctx, d, broken):
    """Bóng đổ mềm lệch xuống phải (nguồn sáng trên-trái), nhiều lớp alpha để mép mờ dần."""
    ctx.save()
    for k, (sc, a) in enumerate(((1.5, 0.05), (1.2, 0.07), (0.9, 0.09))):
        for sgn in (-1, 1):
            P = _limb_ctrl(sgn, d, broken)
            _fill_pts(ctx, _limb_band(P, sc, 2.5 + k * 0.4, 3.8 + k * 0.4), BLACK, a)
    # bóng cung đổ lên thân nỏ phía sau khi căng
    up, dn = _tips(d, broken)
    ctx.set_line_cap(1)
    _setc(ctx, BLACK, 0.16)
    ctx.set_line_width(2.6)
    ctx.move_to(up[0] + 1.5, up[1] + 2.0)
    ctx.line_to(22 - 20 * d + 1.5, -2.5)
    ctx.line_to(dn[0] + 1.5, dn[1] + 2.0)
    ctx.stroke()
    ctx.restore()


# ---------------------------------------------------------------- mũi tên, thân, cò
def _bolt(ctx, nock_x, xoff, trim, burning):
    back = nock_x - 8 + xoff
    front = 46 + xoff
    wood = (0.62, 0.46, 0.26) if not burning else (0.25, 0.16, 0.08)
    _seg(ctx, (back, -6), (front, -6), 2.4, wood)
    # đầu mũi sắt: mặt sáng trên, mặt tối dưới
    _poly(ctx, [(front, -6), (front - 8, -10.5), (front - 8, -2.0)], IRON, lw=1.0)
    _poly(ctx, [(front, -6), (front - 8, -2.0), (front - 8, -4.2)], shade(IRON, 0.62), outline=False)
    # lông đuôi hai bên: trên sáng, dưới tối
    _poly(ctx, [(back, -6), (back + 6, -11.0), (back + 8, -6)], trim, lw=1.0)
    _poly(ctx, [(back, -6), (back + 6, -1.2), (back + 8, -6)], shade(trim, 0.68), lw=1.0)


def _stock(ctx, base, trim, bronze, leather, broken):
    pts = [(-18, -6), (34, -4), (37, 0), (34, 4), (-10, 6), (-18, 2)]
    _poly(ctx, pts, base, lw=2.0)
    # nửa dưới tối (đổ khối)
    _poly(ctx, [(-18, 0), (34, 0), (37, 0), (34, 4), (-10, 6), (-18, 2)], shade(base, 0.66), outline=False)
    # cạnh sáng trên mặt thân
    _seg(ctx, (-16, -4.8), (32, -3.2), 1.4, mix(base, (1, 1, 1), 0.36), outline=False)
    # vân gỗ
    for y, x0 in ((-1.5, -12), (1.2, 0), (2.8, 8)):
        _seg(ctx, (x0, y), (x0 + 18, y + 0.4), 0.7, shade(base, 0.55), outline=False)
    # rãnh đặt tên
    _seg(ctx, (-2, -4), (34, -3.5), 1.1, shade(base, 0.5), outline=False)
    # chốt đồng đầu đuôi: mặt sáng trái, mặt tối phải
    _poly(ctx, [(-19, -7), (-15, -7), (-15, 3), (-19, 2)], bronze, lw=1.2)
    _poly(ctx, [(-15, -7), (-13, -7), (-13, 3), (-15, 3)], shade(bronze, 0.6), outline=False)
    _poly(ctx, [(27, -6.5), (33, -6.5), (33, 6.5), (27, 6.5)], bronze, lw=1.2)
    _poly(ctx, [(31, -6.5), (33, -6.5), (33, 6.5), (31, 6.5)], shade(bronze, 0.6), outline=False)
    # đinh tán đồng giữa thân đỡ cung
    _circle(ctx, 26, 0, 1.6, mix(bronze, (1, 1, 1), 0.35), outline=False)
    # ruồi ngắm sắt
    _poly(ctx, [(17.5, -4), (21.5, -4), (19.5, -10)], IRON, lw=1.0)
    if broken:
        _seg(ctx, (6, -4), (10, 4), 1.2, shade(base, 0.4), outline=False)


def _grip(ctx, leather, bronze):
    _poly(ctx, [(-8, 5), (4, 5), (3, 17), (-7, 17)], leather, lw=1.5)
    _poly(ctx, [(0, 5), (4, 5), (3, 17), (-1, 17)], shade(leather, 0.62), outline=False)
    for y in (8, 11.5, 15):
        _seg(ctx, (-8, y), (3, y + 0.5), 1.0, shade(leather, 0.62), outline=False)
    # cò và cò bảo vệ bằng đồng, có mặt sáng/tối
    _seg(ctx, (3, 5), (9, 12), 2.2, shade(bronze, 0.7))
    _seg(ctx, (9, 12), (14, 6), 2.2, bronze)
    _poly(ctx, [(5, 6), (9, 6), (8, 11), (5, 10)], bronze, lw=1.0)
    _seg(ctx, (5.5, 6.5), (8.5, 6.5), 0.8, mix(bronze, (1, 1, 1), 0.45), outline=False)


def _stirrup(ctx):
    """Bàn đạp sắt phía trước: mặt sáng trên, mặt tối dưới để đổ khối."""
    _seg(ctx, (14, 5), (14, 14), 2.4, IRON)
    _seg(ctx, (14, 14), (24, 14), 2.8, IRON)
    _seg(ctx, (24, 14), (24, 5), 2.4, IRON)
    _seg(ctx, (14.6, 13.2), (23.4, 13.2), 0.8, mix(IRON, (1, 1, 1), 0.4), outline=False)
    _seg(ctx, (14, 15.8), (24, 15.8), 1.2, shade(IRON, 0.5), outline=False)


def _glow(ctx, ph):
    """Quầng sáng ấm hắt ra xung quanh khi cháy (nhiều lớp alpha thấp)."""
    for k in range(3):
        flick = 1.0 + 0.08 * math.sin(TAU * (ph * 2 + k * 0.3))
        ctx.new_path()
        ctx.arc(0, -10, (48 - k * 12) * flick, 0, TAU)
        _setc(ctx, (1.0, 0.55, 0.15), 0.07)
        ctx.fill()
    ctx.new_path()


def _flames(ctx, ph):
    _glow(ctx, ph)
    for i in range(6):
        x = -16 + i * 9 + 2 * math.sin(TAU * (ph + i * 0.17))
        rise = ((ph * 2.0 + i * 0.19) % 1.0)
        y = -8 - 10 * rise
        r = (4.0 + 2.5 * (1 - rise)) * (0.8 + 0.2 * math.sin(TAU * (ph * 3 + i)))
        _circle(ctx, x, y + 4, r + 2, (1.0, 0.45, 0.08), outline=False)
        _circle(ctx, x, y, r, (1.0, 0.78 - 0.2 * rise, 0.2), outline=False)
        _circle(ctx, x - 0.5, y + 0.5, r * 0.45, (1.0, 0.95, 0.7), outline=False)


def _splinter(ctx, limb):
    """Mảnh cung gãy lơ lửng bên cạnh, có mặt sáng và mặt tối."""
    P = [(18.0, -22.0), (17.0, -25.0), (15.5, -28.0), (14.0, -31.0)]
    band = []
    n = 6
    for i in range(n + 1):
        t = i / n
        w = 2.4 * (1 - 0.5 * t)
        x = 18.0 - 4.0 * t
        y = -22.0 - 9.0 * t
        band.append((x - w, y)); band.append((x + w, y))
    _poly(ctx, band[::2] + band[1::2][::-1], shade(limb, 0.6), lw=1.4)
    _seg(ctx, (17.4, -23.0), (14.0, -30.0), 1.2, mix(limb, (1, 1, 1), 0.3), outline=False)


# ---------------------------------------------------------------- vẽ chính
def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    leather = hex2rgb(kit.get("mau_giap", "#5D4037"))
    bronze = shade(trim, 0.72)
    burning = state == "burning"
    broken = state == "broken"
    base = (0.18, 0.11, 0.06) if burning else WOOD
    limb = mix(leather, (0.80, 0.62, 0.38), 0.35)
    if burning:
        limb = mix(limb, (0.15, 0.08, 0.04), 0.5)

    aiming = anim in ("aim", "attack", "shoot")
    if aiming:
        d, bolt_on, fly = _cycle(ph)
    else:
        d, bolt_on, fly = 0.0, True, -1.0

    ctx.save()
    if not aiming:
        ctx.rotate(math.radians(2.0 * math.sin(TAU * ph)))

    _shadow(ctx, d, broken)

    # nhánh cung dưới (phía sau thân)
    _stroke_limb(ctx, 1, d, broken, limb)

    # thân nỏ
    _stock(ctx, base, trim, bronze, leather, broken)

    # tên trên rãnh (kích thước đọc được ở chế độ chờ)
    nock_x = 22 - 20 * d
    if bolt_on:
        _bolt(ctx, nock_x, 0.0, trim, burning)
    if fly >= 0:
        xoff = fly * 220.0
        if fly < 0.5:
            _seg(ctx, (14 + xoff - 40, -6), (14 + xoff, -6), 1.0, (0.9, 0.9, 0.85), outline=False)
        _bolt(ctx, 22, xoff, trim, burning)

    # nhánh cung trên
    _stroke_limb(ctx, -1, d, broken, limb)
    if broken:
        _splinter(ctx, limb)

    # dây cung: bóng nhạt rồi dây chính, điểm sáng nhỏ
    up, dn = _tips(d, broken)
    sag = 1.5 if broken else 0.0
    ctx.set_line_cap(1)
    for (p, q) in ((up, (nock_x, -5.0 + sag)), ((nock_x, -5.0 + sag), dn)):
        _seg(ctx, (p[0] + 1.0, p[1] + 1.2), (q[0] + 1.0, q[1] + 1.2), 2.2, BLACK, outline=False)
    _seg(ctx, up, (nock_x, -5.0 + sag), 1.4, HEMP, outline=False)
    _seg(ctx, (nock_x, -5.0 + sag), dn, 1.4, HEMP, outline=False)
    _seg(ctx, (up[0] - 0.3, up[1] + 1.0), (nock_x - 0.3, -5.6 + sag), 0.5, (1, 1, 1), outline=False)

    _grip(ctx, leather, bronze)
    _stirrup(ctx)

    if burning:
        _flames(ctx, ph)

    ctx.restore()
