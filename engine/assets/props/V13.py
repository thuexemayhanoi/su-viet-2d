# -*- coding: utf-8 -*-
"""V13 - Đao: kiếm cong một lưỡi của lính đao khiên Đại Việt.
Vẽ bằng cairo theo phong cách cắt giấy. Gốc (0, 0) là chỗ cầm tay, lưỡi hướng sang phải.
100 đơn vị = 1,8 m (đao dài khoảng 0,94 m).
Ánh sáng: một nguồn sáng cố định ở trên-trái trong hệ THẾ GIỚI. Mọi hình được xoay bằng toán
học (không dùng ctx.rotate) để gradient khối và bóng đổ không xoay theo lưỡi."""
import math
import cairo
from engine.rig import _poly, _seg, _circle, hex2rgb, shade, mix, OUTLINE

META = {"id": "V13", "ten": "Đao", "length_m": 0.94, "kind": "weapon"}

TAU = math.tau
IRON = (0.78, 0.79, 0.82)
IRON_DARK = (0.40, 0.42, 0.47)
IRON_LIGHT = (0.97, 0.98, 0.99)
FIRE_DEEP = (1.0, 0.45, 0.10)
FIRE_HOT = (1.0, 0.85, 0.30)

# Hình học (đơn vị cục bộ, lưỡi dọc trục x)
HANDLE_X0 = -11.0
GUARD_X0 = 3.0
BLADE_X0 = 7.0
BLADE_LEN = 45.0
BOW = 4.0
POMMEL = (-12.5, 0.0, 3.0)   # cx, cy, r

# Nguồn sáng trên-trái: bóng rơi về dưới-phải (hệ thế giới)
SHADOW_DX, SHADOW_DY = 2.2, 3.4
SHADOW_A = 0.26


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _xf(p, a):
    """Xoay điểm cục bộ quanh gốc (0, 0) một góc a (rad) -> tọa độ thế giới."""
    ca, sa = math.cos(a), math.sin(a)
    return (p[0] * ca - p[1] * sa, p[0] * sa + p[1] * ca)


def _T(pts, a):
    return [_xf(p, a) for p in pts]


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _polyline(ctx, pts, rgb, alpha, width):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.set_line_width(width)
    ctx.set_line_cap(1)
    ctx.set_line_join(1)
    _c(ctx, rgb, alpha)
    ctx.stroke()


def _fill_shape(ctx, pts, src, lw=1.6):
    """Tô đa giác (tọa độ thế giới) bằng màu phẳng hoặc gradient rồi viền nâu sẫm."""
    _path(ctx, pts)
    if isinstance(src, tuple):
        _c(ctx, src)
    else:
        ctx.set_source(src)
    ctx.fill_preserve()
    ctx.set_line_width(lw)
    _c(ctx, OUTLINE)
    ctx.stroke()


def _disc(cx, cy, r, n=14):
    return [(cx + r * math.cos(TAU * i / n), cy + r * math.sin(TAU * i / n)) for i in range(n)]


def _grad_v(cx, cy, half, stops):
    """Gradient dọc theo trục y THẾ GIỚI (trên = sáng, nguồn sáng từ trên-trái)."""
    g = cairo.LinearGradient(cx, cy - half, cx, cy + half)
    for t, rgb in stops:
        g.add_color_stop_rgb(t, *rgb)
    return g


def _angle(anim, ph):
    """Góc xoay lưỡi (độ). Dương = xoay theo chiều kim đồng hồ (lưỡi chúc xuống)."""
    s = math.sin(TAU * ph)
    if anim in ("attack", "slash"):
        if ph < 0.35:
            return -20 - 80 * (ph / 0.35)
        if ph < 0.6:
            k = (ph - 0.35) / 0.25
            return -100 + 140 * k
        return 40 - 60 * (ph - 0.6) / 0.4
    if anim == "run":
        return -8 + 12 * s
    if anim == "walk":
        return -4 + 7 * s
    return -6 + 2.5 * s


def _blade_geom(state):
    """Trả về (sống, cạnh, rãnh máu, mẻ) trong tọa độ cục bộ.
    Sống ở phía âm y (trên), cạnh ở phía dương y (dưới)."""
    t_end = 0.62 if state == "broken" else 1.0
    n = 16
    spine, edge, fuller = [], [], []
    for i in range(n + 1):
        t = t_end * i / n
        x = BLADE_X0 + BLADE_LEN * t
        yc = -BOW * t * t
        w = (3.6 + 2.4 * math.sin(0.5 * math.pi * t)) * max(0.0, 1.0 - t) ** 0.3
        spine.append((x, yc - w * 0.42))
        edge.append((x, yc + w * 0.58))
        if i <= int(n * 0.75):
            fuller.append((x, yc - w * 0.05))
    jag = []
    if state == "broken":
        xe, ys = spine[-1]
        ye = edge[-1][1]
        jag = [(xe + 2.6, ys + 1.0), (xe + 1.0, ys + 2.4), (xe + 3.4, (ys + ye) / 2 - 0.2),
               (xe + 1.2, ye - 0.9)]
    return spine, edge, fuller, jag


def _guard_pts():
    return [(GUARD_X0, -5.2), (BLADE_X0 + 1.0, -4.4), (BLADE_X0 + 1.0, 4.4), (GUARD_X0, 5.2)]


def _handle_pts():
    return [(HANDLE_X0, -2.6), (GUARD_X0 + 0.5, -2.6), (GUARD_X0 + 0.5, 2.6), (HANDLE_X0, 2.6)]


def _shadow(ctx, shapes):
    """Bóng đổ mờ: toàn bộ hình (thế giới) dịch theo vector cố định của nguồn sáng."""
    ctx.save()
    ctx.translate(SHADOW_DX, SHADOW_DY)
    for pts in shapes:
        ctx.new_path()
        _path(ctx, pts)
        _c(ctx, (0.05, 0.03, 0.02), SHADOW_A)
        ctx.fill()
    ctx.restore()


def _blade(ctx, outline, spine, edge, fuller, burning, cen):
    base = mix(IRON, FIRE_DEEP, 0.35) if burning else IRON
    # khối: sống sáng (trên), thân trung tính, cạnh tối (dưới), theo trục y thế giới
    grad = _grad_v(cen[0], cen[1], 7.5, [
        (0.0, mix(IRON_LIGHT, base, 0.2)),
        (0.45, base),
        (1.0, mix(IRON_DARK, base, 0.3)),
    ])
    _fill_shape(ctx, outline, grad, lw=1.8)
    _polyline(ctx, edge, IRON_DARK, 0.8, 1.2)
    hi = [(x, y + 0.9) for x, y in spine]
    _polyline(ctx, hi, IRON_LIGHT, 0.95, 1.0)
    _polyline(ctx, fuller, IRON_DARK, 0.5, 0.7)


def _flames(ctx, base, ph, shift=0.0):
    """Lửa bốc LÊN theo trục thế giới (không xoay theo lưỡi)."""
    bx, by = base
    _c(ctx, FIRE_DEEP, 0.28)
    ctx.arc(bx, by, 15, 0, TAU)
    ctx.fill()
    _c(ctx, FIRE_HOT, 0.25)
    ctx.arc(bx, by, 8, 0, TAU)
    ctx.fill()
    for i in range(4):
        x = bx - 9 + i * 6
        h = 9 + 4 * math.sin(TAU * (ph + shift) * 2 + i * 1.7)
        pts = [(x - 2.5, by), (x + 0.2, by - h), (x + 2.5, by)]
        col = FIRE_HOT if i % 2 else FIRE_DEEP
        _poly(ctx, pts, col, outline=False)


def _tassel(ctx, pom, red, ph, anim):
    """Tua đỏ treo ở đốc, rủ theo trọng lực thế giới."""
    px, py = pom
    amp = 3.5 if anim == "run" else 2.2
    for i in range(3):
        sway = amp * math.sin(TAU * ph + i * 0.7)
        end = (px - 2.0 + i * 2.0 + sway, py + 10 + i * 1.5)
        _seg(ctx, (px, py + 1), end, 1.8, red, outline=False)
    _circle(ctx, px, py + 1, 1.4, red, outline=False)


def _guard(ctx, pts, trim, cen):
    grad = _grad_v(cen[0], cen[1], 5.2, [
        (0.0, mix(trim, (1, 1, 1), 0.5)),
        (0.5, trim),
        (1.0, shade(trim, 0.55)),
    ])
    _fill_shape(ctx, pts, grad, lw=1.6)
    # vệt sáng dọc mép trên cầu đao (thế giới)
    hl = [(pts[0][0] + 1.0, pts[0][1] + 1.6), (pts[1][0] - 1.5, pts[1][1] + 0.8)]
    _polyline(ctx, hl, mix(trim, (1, 1, 1), 0.55), 0.9, 0.9)


def _handle(ctx, pts, dark_cloth, cen, a):
    grad = _grad_v(cen[0], cen[1], 2.6, [
        (0.0, mix(dark_cloth, (1, 1, 1), 0.28)),
        (0.5, dark_cloth),
        (1.0, shade(dark_cloth, 0.45)),
    ])
    _fill_shape(ctx, pts, grad, lw=1.5)
    # vân quấn chéo, lấy theo trục lưỡi (xoay cùng chuôi)
    for i in range(6):
        x = -9.5 + i * 2.4
        p0 = _xf((x, -2.6), a)
        p1 = _xf((x + 1.4, 2.6), a)
        _seg(ctx, p0, p1, 0.9, shade(dark_cloth, 0.5), outline=False)


def _pommel(ctx, trim, pom):
    """Đốc tròn: highlight cố định ở trên-trái thế giới."""
    cx, cy = pom
    r = POMMEL[2]
    grad = cairo.RadialGradient(cx - 1.0, cy - 1.1, 0.3, cx, cy, r + 0.5)
    grad.add_color_stop_rgb(0.0, *mix(trim, (1, 1, 1), 0.6))
    grad.add_color_stop_rgb(0.55, *trim)
    grad.add_color_stop_rgb(1.0, *shade(trim, 0.55))
    ctx.arc(cx, cy, r, 0, TAU)
    ctx.set_source(grad)
    ctx.fill_preserve()
    ctx.set_line_width(1.5)
    _c(ctx, OUTLINE)
    ctx.stroke()
    # cung tối phía dưới-phải (bóng khối của đốc, thế giới)
    ctx.arc(cx, cy, r - 0.5, 0.2, 2.1)
    ctx.set_line_width(0.8)
    _c(ctx, shade(trim, 0.4), 0.9)
    ctx.stroke()


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    ph = ph % 1.0
    cloth = hex2rgb(kit.get("mau_ao", "#884422"))
    trim = hex2rgb(kit.get("mau_vien", "#ffcc00"))
    red = hex2rgb(kit.get("mau_co", "#aa2222"))
    dark_cloth = shade(cloth, 0.5)
    burning = state == "burning"
    broken = state == "broken"

    a = math.radians(_angle(anim, ph))
    spine, edge, fuller, jag = _blade_geom("broken" if broken else "normal")

    # Toàn bộ hình học đưa về tọa độ THẾ GIỚI; không dùng ctx.rotate.
    outline = _T(spine + jag + edge[::-1], a)
    spine_w = _T(spine, a)
    edge_w = _T(edge, a)
    fuller_w = _T(fuller, a)
    guard_w = _T(_guard_pts(), a)
    handle_w = _T(_handle_pts(), a)
    pom = _xf((POMMEL[0], POMMEL[1]), a)
    pom_disc = _disc(pom[0], pom[1], POMMEL[2])
    blade_cen = (sum(x for x, _ in outline) / len(outline), sum(y for _, y in outline) / len(outline))
    guard_cen = (sum(x for x, _ in guard_w) / 4, sum(y for _, y in guard_w) / 4)
    handle_cen = (sum(x for x, _ in handle_w) / 4, sum(y for _, y in handle_w) / 4)
    fire_base = _xf((BLADE_X0 + BLADE_LEN * 0.45, -2.0), a)

    shapes = [outline, guard_w, handle_w, pom_disc]

    ctx.save()
    _tassel(ctx, pom, red, ph, anim)
    _shadow(ctx, shapes)

    if burning:
        _flames(ctx, fire_base, ph)
    _blade(ctx, outline, spine_w, edge_w, fuller_w, burning, blade_cen)
    if burning:
        _flames(ctx, fire_base, ph, shift=0.5)

    _guard(ctx, guard_w, trim, guard_cen)
    _handle(ctx, handle_w, dark_cloth, handle_cen, a)
    _pommel(ctx, trim, pom)

    ctx.restore()
