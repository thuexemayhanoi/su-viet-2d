# -*- coding: utf-8 -*-
"""V40 v3 - Tù và, chiêng (đạo cụ chỉ huy) vẽ bằng cairo theo kiểu cắt giấy.

Gốc tọa độ = điểm cầm tay. Hướng sang phải. 100 đơn vị = 1,8 m.
Nguồn sáng: phía trên bên trái (cố định). Bóng đổ mỏng lệch về phía dưới bên phải.
anim: "idle" | "blow" (tù và thổi) | "strike" (đánh chiêng).
state: "normal" | "burning" (xỉn, muội) | "broken" (tù và gãy chuông, chiêng nứt).
Không đọc file, không mạng, không random toàn cục."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "V40", "ten": "Tù và, chiêng", "length_m": 1.2, "kind": "prop"}

TAU = math.tau
BRASS = (0.80, 0.62, 0.26)
BRONZE = (0.62, 0.46, 0.22)
SOOT = (0.18, 0.14, 0.12)
WOOD = (0.42, 0.28, 0.14)
HILITE = (1.0, 0.97, 0.85)
SHADOW_RGB = (0.05, 0.03, 0.02)
SHADOW_OFF = (2.0, 3.0)   # nguồn sáng trên trái -> bóng mỏng về dưới phải
RMAX = 16.0


# ---------------------------------------------------------------- tiện ích ánh sáng
def _shadow(ctx, pts, a=0.16):
    """Bóng mỏng phẳng của một mảnh, lệch nhỏ theo SHADOW_OFF (sát vật thể)."""
    dx, dy = SHADOW_OFF
    ctx.move_to(pts[0][0] + dx, pts[0][1] + dy)
    for p in pts[1:]:
        ctx.line_to(p[0] + dx, p[1] + dy)
    ctx.close_path()
    ctx.set_source_rgba(SHADOW_RGB[0], SHADOW_RGB[1], SHADOW_RGB[2], a)
    ctx.fill()


def _soft_shadow(ctx, cx, cy, rx, ry, a=0.25):
    """Bóng mềm dạng ellipse: tâm đậm, mép mờ dần."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    pat = cairo.RadialGradient(0, 0, 0, 0, 0, 1.0)
    pat.add_color_stop_rgba(0.0, *SHADOW_RGB, a)
    pat.add_color_stop_rgba(0.7, *SHADOW_RGB, a * 0.7)
    pat.add_color_stop_rgba(1.0, *SHADOW_RGB, 0.0)
    ctx.arc(0, 0, 1.0, 0, TAU)
    ctx.set_source(pat)
    ctx.fill()
    ctx.restore()


def _rim_light(ctx, pts, a=0.55, w=1.2):
    """Đường phản xạ dọc mép trên, nơi ánh sáng chiếu trực tiếp."""
    if len(pts) < 2:
        return
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.set_line_width(w)
    ctx.set_line_cap(1)
    ctx.set_source_rgba(HILITE[0], HILITE[1], HILITE[2], a)
    ctx.stroke()


def _ellipse(ctx, x, y, rx, ry):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1.0, 0, TAU)
    ctx.restore()


def _cyl_grad(base):
    """Gradient tiết diện tròn theo trục y cục bộ: sáng đỉnh, dải phản xạ,
    bóng đổ dưới, và ánh bật nhẹ ở đáy (ánh sáng phản từ mặt bàn)."""
    g = cairo.LinearGradient(0, -RMAX, 0, RMAX)
    g.add_color_stop_rgb(0.0, *mix(base, HILITE, 0.20))
    g.add_color_stop_rgb(0.22, *mix(base, HILITE, 0.55))   # dải phản xạ chính
    g.add_color_stop_rgb(0.40, *mix(base, HILITE, 0.10))
    g.add_color_stop_rgb(0.62, *base)
    g.add_color_stop_rgb(0.86, *shade(base, 0.52))
    g.add_color_stop_rgb(0.95, *mix(shade(base, 0.5), BRASS, 0.25))  # ánh bật
    g.add_color_stop_rgb(1.0, *shade(base, 0.40))
    return g


def _fill_grad(ctx, pts, grad, lw=2.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source(grad)
    ctx.fill_preserve()
    ctx.set_line_width(lw)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke()


# ---------------------------------------------------------------- hình học thân loa
def _r(x):
    """Bán kính thân loa tại vị trí x (mũi nhạc x=-10, chuông x=64)."""
    t = min(1.0, max(0.0, (x + 10.0) / 74.0))
    return 3.2 + 11.8 * t ** 1.7


def _tube(x0, x1, n=10):
    top, bot = [], []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        r = _r(x)
        top.append((x, -r))
        bot.append((x, r))
    return top + bot[::-1]


def _xs(x0, x1, n=10):
    return [x0 + (x1 - x0) * i / n for i in range(n + 1)]


# ---------------------------------------------------------------- tù và
def _draw_bell(ctx, x1, body, burn):
    """Chuông loe: thân loe, thành miệng dày, lòng chuông có bóng trong."""
    r = _r(x1)
    mx = x1 + 5.0
    flare = [(x1 - 2, -r), (mx, -(r + 3.5)), (mx, r + 3.5), (x1 - 2, r)]
    _shadow(ctx, flare, a=0.14)
    _fill_grad(ctx, flare, _cyl_grad(body), lw=2.0)
    # thành miệng dày (vành) có mặt tối bên phải
    _ellipse(ctx, mx, 0, 3.2, r + 3.5)
    ctx.set_source_rgb(*mix(body, HILITE, 0.22))
    ctx.fill_preserve()
    ctx.set_line_width(2)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke()
    # lòng chuông: radial tối, đáy sáng mờ do phản xạ trong lòng
    inner = cairo.RadialGradient(mx - 1.0, -r * 0.3, 0.5, mx + 0.8, 0, r + 0.8)
    base = (0.07, 0.05, 0.04) if burn else SOOT
    inner.add_color_stop_rgb(0.0, *mix(base, BRASS, 0.18))
    inner.add_color_stop_rgb(0.6, *base)
    inner.add_color_stop_rgb(1.0, *shade(base, 0.6))
    _ellipse(ctx, mx + 0.8, 0, 2.2, r + 0.8)
    ctx.set_source(inner)
    ctx.fill()
    # ánh sáng trên vành
    ctx.set_line_width(1.2)
    ctx.set_source_rgba(HILITE[0], HILITE[1], HILITE[2], 0.75)
    ctx.arc(mx, 0, r + 2.4, math.pi * 1.08, math.pi * 1.42)
    ctx.stroke()


def _draw_band(ctx, bx, r, trim):
    """Dải viền kit: gradient tròn, mặt tối bên phải, sóng phản xạ bên trái."""
    box = [(bx - 2.5, -r - 1.5), (bx + 2.5, -r - 1.5), (bx + 2.5, r + 1.5), (bx - 2.5, r + 1.5)]
    _shadow(ctx, box, a=0.14)
    g = cairo.LinearGradient(bx - 2.5, 0, bx + 2.5, 0)
    g.add_color_stop_rgb(0.0, *mix(trim, HILITE, 0.35))
    g.add_color_stop_rgb(0.55, *trim)
    g.add_color_stop_rgb(1.0, *shade(trim, 0.55))
    _fill_grad(ctx, box, g, lw=1.0)


def _draw_horn_segment(ctx, x0, x1, body, trim, bell, burn):
    pts = _tube(x0, x1)
    _shadow(ctx, pts)
    _fill_grad(ctx, pts, _cyl_grad(body), lw=2.0)
    xs = _xs(x0, x1)
    _rim_light(ctx, [(x, -_r(x) * 0.72) for x in xs], a=0.6, w=1.4)
    # bóng cạnh dưới: đường tối dọc mép dưới
    _rim_light(ctx, [(x, _r(x) * 0.80) for x in xs], a=0.0)
    for bx in (2.0, 24.0, 46.0):
        if x0 + 2 < bx < x1 - 2:
            _draw_band(ctx, bx, _r(bx), trim)
    if bell:
        _draw_bell(ctx, x1, body, burn)


def _draw_horn(ctx, kit, anim, ph, state):
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    cloth = hex2rgb(kit.get("mau_co", "#B71C1C"))
    burn = state == "burning"
    broken = state == "broken"
    body = mix(BRASS, SOOT, 0.45) if burn else BRASS

    tilt = -16 if broken else (-10 if anim == "blow" else -4)
    bob = 1.5 * math.sin(TAU * ph) if anim == "blow" else 0.0

    ctx.save()
    ctx.translate(0, bob)
    ctx.rotate(math.radians(tilt))

    if broken:
        segs = [(-10.0, 40.0, (0.0, 0.0), 0.0), (44.0, 64.0, (5.0, -7.0), 0.2)]
    else:
        segs = [(-10.0, 64.0, (0.0, 0.0), 0.0)]

    for x0, x1, off, rot in segs:
        ctx.save()
        ctx.translate(*off)
        ctx.rotate(rot)
        _draw_horn_segment(ctx, x0, x1, body, trim, bell=(x1 == 64.0), burn=burn)
        ctx.restore()

    if broken:
        zz = [(40.0 + (2.0 if i % 2 else -2.0), -_r(40) + i * (2 * _r(40) / 6)) for i in range(7)]
        for a, b in zip(zz, zz[1:]):
            _seg(ctx, a, b, 1.6, SOOT, outline=False)

    # bóng tiếp xúc (AO) dưới cổ, rồi cổ kim loại
    _ellipse(ctx, -9.0 + SHADOW_OFF[0] * 0.5, 4.5 + SHADOW_OFF[1] * 0.4, 4.0, 2.0)
    ctx.set_source_rgba(SHADOW_RGB[0], SHADOW_RGB[1], SHADOW_RGB[2], 0.25)
    ctx.fill()
    collar = [(-11, -3.8), (-7.5, -3.8), (-7.5, 3.8), (-11, 3.8)]
    _shadow(ctx, collar, a=0.12)
    _fill_grad(ctx, collar, _cyl_grad(shade(BRONZE, 0.95)), lw=1.2)
    mouth = [(-18, -5.5), (-11, -5.5), (-11, 5.5), (-18, 5.5)]
    _shadow(ctx, mouth, a=0.14)
    _fill_grad(ctx, mouth, _cyl_grad(BRONZE if not burn else SOOT), lw=1.5)
    _ellipse(ctx, -18, 0, 2.2, 4.8)
    ctx.set_source_rgb(0.12, 0.09, 0.07)
    ctx.fill()
    _rim_light(ctx, [(-17.5, -4.8), (-11.5, -4.8)], a=0.6)

    # khoen và tua vải đỏ
    rr = _r(24)
    _circle(ctx, 24, rr + 2.5, 2.4, shade(BRONZE, 1.05), lw=1.2)
    _seg(ctx, (24, rr + 4.5), (24, rr + 11), 1.6, shade(cloth, 0.8))
    tassel = [(21.0, rr + 11), (27.0, rr + 11), (29.5, rr + 26), (18.5, rr + 26)]
    _shadow(ctx, tassel, a=0.14)
    tg = cairo.LinearGradient(18, 0, 30, 0)
    tg.add_color_stop_rgb(0.0, *shade(cloth, 0.7))
    tg.add_color_stop_rgb(0.35, *mix(cloth, HILITE, 0.2))
    tg.add_color_stop_rgb(0.7, *cloth)
    tg.add_color_stop_rgb(1.0, *shade(cloth, 0.5))
    _fill_grad(ctx, tassel, tg, lw=1.2)
    for dx in (-4.0, -1.5, 1.5, 4.0):
        _seg(ctx, (24 + dx * 0.6, rr + 26), (24 + dx * 1.2, rr + 36), 1.8,
             shade(cloth, 0.75), outline=False)

    # sóng âm khi thổi (mờ dần theo thời gian)
    if anim == "blow" and 0.2 < ph < 0.9:
        k = (ph - 0.2) / 0.7
        for i in range(3):
            alpha = (0.75 - i * 0.22) * (1.0 - 0.4 * k)
            rad = 26 + i * 12 + k * 14
            ctx.arc(74, 0, rad, -0.7, 0.7)
            ctx.set_line_width(2.5)
            ctx.set_line_cap(1)
            ctx.set_source_rgba(trim[0], trim[1], trim[2], alpha)
            ctx.stroke()

    ctx.restore()


# ---------------------------------------------------------------- chiêng
def _mallet_ang(ph):
    """Góc dùi (độ, đo từ phương thẳng xuống). Chạm chiêng ở ph = 0.6."""
    if ph < 0.6:
        t = ph / 0.6
        return -40 + 105 * t * t
    t2 = (ph - 0.6) / 0.4
    return 65 - 105 * math.sin(t2 * math.pi / 2)


def _draw_gong(ctx, kit, ph, state):
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    cloth = hex2rgb(kit.get("mau_co", "#B71C1C"))
    burn = state == "burning"
    broken = state == "broken"
    bronze = mix(BRONZE, SOOT, 0.45) if burn else BRONZE

    G = (42.0, -6.0)
    R = 26.0
    decay = math.exp(-max(0.0, ph - 0.6) * 14)
    sh = 2.0 * decay * math.sin((ph - 0.6) * 70) if ph >= 0.6 else 0.0
    Gs = (G[0] + sh, G[1])

    ctx.save()

    # dây treo (sau mặt chiêng)
    for a in (-125, -55):
        rad = math.radians(a)
        rim = (Gs[0] + R * math.cos(rad), Gs[1] + R * math.sin(rad))
        _seg(ctx, (0, 0), rim, 2.2, WOOD)

    # bóng mềm trên nền, lệch dưới phải
    _soft_shadow(ctx, Gs[0] + SHADOW_OFF[0] + 2, Gs[1] + SHADOW_OFF[1] + 3, R * 1.08, R * 1.02, a=0.28)

    # mặt chiêng: radial sáng lệch trên trái, mép tối đổ khối
    face = cairo.RadialGradient(Gs[0] - R * 0.3, Gs[1] - R * 0.35, R * 0.1, Gs[0], Gs[1], R)
    face.add_color_stop_rgb(0.0, *mix(bronze, HILITE, 0.4))
    face.add_color_stop_rgb(0.5, *bronze)
    face.add_color_stop_rgb(0.9, *shade(bronze, 0.6))
    face.add_color_stop_rgb(1.0, *shade(bronze, 0.42))
    ctx.arc(Gs[0], Gs[1], R, 0, TAU)
    ctx.set_source(face)
    ctx.fill_preserve()
    ctx.set_line_width(2.5)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke()

    # vòng vải đỏ, viền vàng
    ctx.arc(Gs[0], Gs[1], R * 0.82, 0, TAU)
    ctx.set_line_width(3.2)
    ctx.set_source_rgb(*cloth)
    ctx.stroke()
    ctx.arc(Gs[0], Gs[1], R * 0.92, 0, TAU)
    ctx.set_line_width(1.4)
    ctx.set_source_rgb(*trim)
    ctx.stroke()

    # mâm giữa và núm (núm có bóng đổ)
    _circle(ctx, Gs[0], Gs[1], R * 0.55, mix(bronze, HILITE, 0.12), outline=False)
    _circle(ctx, Gs[0] + 1, Gs[1] + 1.5, R * 0.2, shade(bronze, 0.6), outline=False)
    _circle(ctx, Gs[0], Gs[1], R * 0.2, mix(bronze, HILITE, 0.4), lw=1.5)

    # dải phản xạ phía trên trái
    ctx.arc(Gs[0], Gs[1], R * 0.72, -math.pi * 0.95, -math.pi * 0.6)
    ctx.set_line_width(2.5)
    ctx.set_source_rgba(HILITE[0], HILITE[1], HILITE[2], 0.5)
    ctx.stroke()

    if broken:
        _seg(ctx, (Gs[0] - 12, Gs[1] - 14), (Gs[0] + 4, Gs[1] + 6), 1.6, SOOT, outline=False)

    # dùi đánh
    P = (-14.0, -40.0)
    ang = _mallet_ang(ph)
    tip = _pt(P, ang, 44)
    _seg(ctx, P, tip, 3.5, WOOD)
    _circle(ctx, tip[0] + SHADOW_OFF[0] * 0.5, tip[1] + SHADOW_OFF[1] * 0.5, 6.0,
            (0.05, 0.03, 0.02), outline=False)
    _circle(ctx, tip[0], tip[1], 6.0, (0.25, 0.18, 0.12), lw=1.5)
    _circle(ctx, tip[0] - 2, tip[1] - 2, 2.0, mix((0.25, 0.18, 0.12), HILITE, 0.4), outline=False)

    # tia lửa khi chạm
    if 0.6 <= ph < 0.78:
        hx, hy = Gs[0] - 18, Gs[1] - 16
        alpha = 1.0 - (ph - 0.6) / 0.18
        for i in range(6):
            a = i * TAU / 6 + ph * 9
            d = 6 + (i % 3) * 4
            ctx.arc(hx + math.cos(a) * d, hy + math.sin(a) * d, 1.8, 0, TAU)
            ctx.set_source_rgba(1.0, 0.85, 0.3, max(0.0, alpha))
            ctx.fill()

    ctx.restore()


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ V40. anim == 'strike' -> chiêng; còn lại -> tù và."""
    ph = ph % 1.0
    ctx.save()
    if anim == "strike":
        _draw_gong(ctx, kit, ph, state)
    else:
        _draw_horn(ctx, kit, anim, ph, state)
    ctx.restore()
