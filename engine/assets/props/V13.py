# -*- coding: utf-8 -*-
"""V13 - Đao: kiếm cong một lưỡi của lính đao khiên Đại Việt.
Gốc (0, 0) là chỗ cầm tay, lưỡi hướng sang phải. 100 đơn vị = 1,8 m (đao dài khoảng 0,94 m).
Ánh sáng: một nguồn cố định ở trên-trái trong hệ THẾ GIỚI. Hình được xoay bằng toán học
(không dùng ctx.rotate) nên gradient khối và bóng đổ không xoay theo lưỡi."""
import math
import cairo
from engine.rig import _poly, _seg, _circle, hex2rgb, shade, mix, OUTLINE

META = {"id": "V13", "ten": "Đao", "length_m": 0.94, "kind": "weapon"}

TAU = math.tau
IRON = (0.78, 0.79, 0.82)
IRON_DARK = (0.34, 0.36, 0.43)
IRON_LIGHT = (0.98, 0.98, 1.0)
FIRE_DEEP = (1.0, 0.45, 0.10)
FIRE_HOT = (1.0, 0.85, 0.30)

HANDLE_X0 = -11.0
GUARD_X0 = 3.0
BLADE_X0 = 7.0
BLADE_LEN = 45.0
BOW = 4.0
POMMEL = (-12.5, 0.0, 3.0)
SHADOW_DX, SHADOW_DY = 3.2, 4.6


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _xf(p, a):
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
    _path(ctx, pts)
    if isinstance(src, tuple):
        _c(ctx, src)
    else:
        ctx.set_source(src)
    ctx.fill_preserve()
    ctx.set_line_width(lw)
    ctx.set_line_join(1)
    _c(ctx, OUTLINE)
    ctx.stroke()


def _ellipse(cx, cy, rx, ry, n=16):
    return [(cx + rx * math.cos(TAU * i / n), cy + ry * math.sin(TAU * i / n)) for i in range(n)]


def _grad_v(cx, cy, half, stops):
    g = cairo.LinearGradient(cx, cy - half, cx, cy + half)
    for t, rgb in stops:
        g.add_color_stop_rgb(t, *rgb)
    return g


def _angle(anim, ph):
    s = math.sin(TAU * ph)
    if anim in ("attack", "slash"):
        if ph < 0.35:
            return -20 - 80 * (ph / 0.35)
        if ph < 0.6:
            return -100 + 140 * (ph - 0.35) / 0.25
        return 40 - 60 * (ph - 0.6) / 0.4
    if anim == "run":
        return -8 + 12 * s
    if anim == "walk":
        return -4 + 7 * s
    return -6 + 2.5 * s


def _blade_geom(state):
    t_end = 0.62 if state == "broken" else 1.0
    n = 16
    spine, edge, fuller = [], [], []
    for i in range(n + 1):
        t = t_end * i / n
        x = BLADE_X0 + BLADE_LEN * t
        yc = -BOW * t * t
        w = (4.4 + 2.8 * math.sin(0.5 * math.pi * t)) * max(0.0, 1.0 - t) ** 0.3
        spine.append((x, yc - w * 0.42))
        edge.append((x, yc + w * 0.58))
        if i <= int(n * 0.75):
            fuller.append((x, yc - w * 0.06))
    jag = []
    if state == "broken":
        xe, ys = spine[-1]
        ye = edge[-1][1]
        jag = [(xe + 2.6, ys + 1.0), (xe + 1.0, ys + 2.4), (xe + 3.4, (ys + ye) / 2 - 0.2),
               (xe + 1.2, ye - 0.9)]
    return spine, edge, fuller, jag


def _handle_pts():
    return [(HANDLE_X0, -2.8), (GUARD_X0 + 0.5, -2.8), (GUARD_X0 + 0.5, 2.8), (HANDLE_X0, 2.8)]


def _collar_pts():
    return [(BLADE_X0 - 0.6, -4.2), (BLADE_X0 + 3.4, -4.0), (BLADE_X0 + 3.4, 4.2), (BLADE_X0 - 0.6, 4.4)]


def _tassel_geom(pom, ph, anim):
    """Dây tua cong rủ theo trọng lực (thế giới), chụm tua phía dưới."""
    px, py = pom
    r = POMMEL[2]
    amp = 3.2 if anim in ("run", "attack", "slash") else 1.6
    sw = amp * math.sin(TAU * ph)
    start = (px - 0.4, py + r - 0.2)
    c1 = (px - 3.0 + sw * 0.2, py + r + 3.5)
    c2 = (px + 1.5 + sw * 0.4, py + r + 7.0)
    end = (px - 0.8 + sw * 0.6, py + r + 11.0)
    bot = (end[0] + sw * 0.5, end[1] + 13.0)
    body = [(end[0] - 1.5, end[1]), (end[0] + 1.5, end[1]), (bot[0] + 4.2, bot[1] - 1.0),
            (bot[0] + 3.0, bot[1] + 1.4), (bot[0] - 3.0, bot[1] + 1.4), (bot[0] - 4.2, bot[1] - 1.0)]
    return start, c1, c2, end, bot, body


def _shadow(ctx, shapes, cord):
    ctx.save()
    for k, al in ((1.0, 0.11), (0.72, 0.14), (0.4, 0.18)):
        ctx.save()
        ctx.translate(SHADOW_DX * k, SHADOW_DY * k)
        for pts in shapes:
            ctx.new_path()
            _path(ctx, pts)
            _c(ctx, (0.20, 0.11, 0.04), al)
            ctx.fill()
        s, c1, c2, e = cord
        ctx.new_path()
        ctx.move_to(*s)
        ctx.curve_to(*c1, *c2, *e)
        ctx.set_line_width(2.0)
        _c(ctx, (0.20, 0.11, 0.04), al)
        ctx.stroke()
        ctx.restore()
    ctx.restore()


def _blade(ctx, outline, spine, edge, fuller, burning, cen, tip, n_guard_shadow):
    base = mix(IRON, FIRE_DEEP, 0.35) if burning else IRON
    grad = _grad_v(cen[0], cen[1], 8.0, [
        (0.0, mix(IRON_LIGHT, base, 0.15)),
        (0.40, mix(IRON_LIGHT, base, 0.5)),
        (0.47, base),
        (0.62, mix(IRON_DARK, base, 0.45)),
        (1.0, IRON_DARK),
    ])
    _fill_shape(ctx, outline, grad, lw=1.8)
    m = len(fuller)
    # mặt vát dưới (phía lưỡi) tối hơn: giữ khối của lưỡi
    lower = fuller + edge[m - 1::-1] if m > 1 else None
    if lower:
        _path(ctx, lower)
        _c(ctx, IRON_DARK, 0.30)
        ctx.fill()
    # mặt vát trên (sống) sáng hơn
    upper = spine[:m] + fuller[::-1]
    _path(ctx, upper)
    _c(ctx, IRON_LIGHT, 0.28)
    ctx.fill()
    _polyline(ctx, edge, IRON_LIGHT, 0.9, 0.7)
    _polyline(ctx, [(x, y + 0.9) for x, y in spine], IRON_LIGHT, 0.95, 1.0)
    _polyline(ctx, fuller, IRON_DARK, 0.6, 0.8)
    # bóng của hộ thủ đổ lên gốc lưỡi
    sh = spine[:n_guard_shadow] + edge[n_guard_shadow - 1::-1]
    _path(ctx, sh)
    _c(ctx, (0.10, 0.08, 0.14), 0.30)
    ctx.fill()
    _circle(ctx, tip[0] - 0.6, tip[1] + 0.6, 1.0, IRON_LIGHT, outline=False)


def _flames(ctx, base, ph, shift=0.0):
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
        col = FIRE_HOT if i % 2 else FIRE_DEEP
        _poly(ctx, [(x - 2.5, by), (x + 0.2, by - h), (x + 2.5, by)], col, outline=False)


def _tassel(ctx, geom, red, trim):
    s, c1, c2, e, bot, body = geom
    ctx.new_path()
    ctx.move_to(*s)
    ctx.curve_to(*c1, *c2, *e)
    ctx.set_line_width(3.0)
    ctx.set_line_cap(1)
    _c(ctx, OUTLINE)
    ctx.stroke_preserve()
    ctx.set_line_width(1.6)
    _c(ctx, shade(red, 0.85))
    ctx.stroke()
    _poly(ctx, body, red, lw=1.3)
    # mặt phải tối (xa nguồn sáng), mép trái sáng
    _poly(ctx, [(e[0] + 0.2, e[1] + 1), (e[0] + 1.5, e[1]), (body[2][0], body[2][1]),
                (body[3][0], body[3][1]), (bot[0] + 0.5, bot[1] + 1.4)], shade(red, 0.6), outline=False)
    for k in (-2.4, -0.8, 0.8, 2.4):
        _seg(ctx, (e[0] + k * 0.35, e[1] + 5), (bot[0] + k * 1.3, bot[1] + 0.8), 0.5,
             mix(red, (1, 1, 1), 0.35) if k < 0 else shade(red, 0.5), outline=False)
    _seg(ctx, (e[0] - 2.2, e[1] + 2.2), (e[0] + 2.2, e[1] + 2.2), 2.0, trim)
    _circle(ctx, e[0], e[1] - 0.3, 1.8, red, lw=1.1)
    _circle(ctx, e[0] - 0.5, e[1] - 0.9, 0.5, (1, 0.8, 0.8), outline=False)


def _guard(ctx, pts, trim, cen):
    grad = _grad_v(cen[0], cen[1], 6.4, [
        (0.0, mix(trim, (1, 1, 1), 0.55)),
        (0.45, trim),
        (1.0, shade(trim, 0.45)),
    ])
    _fill_shape(ctx, pts, grad, lw=1.6)
    _polyline(ctx, [pts[3], pts[4]], mix(trim, (1, 1, 1), 0.6), 0.8, 0.8)


def _collar(ctx, pts, trim, cen):
    grad = _grad_v(cen[0], cen[1], 4.4, [(0.0, mix(trim, (1, 1, 1), 0.3)), (0.5, shade(trim, 0.8)),
                                         (1.0, shade(trim, 0.45))])
    _fill_shape(ctx, pts, grad, lw=1.3)


def _handle(ctx, pts, dark_cloth, cen, a, trim):
    grad = _grad_v(cen[0], cen[1], 3.0, [
        (0.0, mix(dark_cloth, (1, 1, 1), 0.3)),
        (0.45, dark_cloth),
        (0.55, shade(dark_cloth, 0.7)),
        (1.0, shade(dark_cloth, 0.4)),
    ])
    _fill_shape(ctx, pts, grad, lw=1.5)
    for i in range(5):
        x = -10.4 + i * 2.8
        _seg(ctx, _xf((x, -2.6), a), _xf((x + 1.9, 2.6), a), 1.0, shade(dark_cloth, 0.3), outline=False)
        _seg(ctx, _xf((x + 1.9, -2.6), a), _xf((x, 2.6), a), 0.7, mix(dark_cloth, trim, 0.45), outline=False)


def _pommel(ctx, trim, pom):
    cx, cy = pom
    r = POMMEL[2]
    grad = cairo.RadialGradient(cx - 1.0, cy - 1.1, 0.3, cx, cy, r + 0.5)
    grad.add_color_stop_rgb(0.0, *mix(trim, (1, 1, 1), 0.65))
    grad.add_color_stop_rgb(0.5, *trim)
    grad.add_color_stop_rgb(1.0, *shade(trim, 0.5))
    ctx.arc(cx, cy, r, 0, TAU)
    ctx.set_source(grad)
    ctx.fill_preserve()
    ctx.set_line_width(1.5)
    _c(ctx, OUTLINE)
    ctx.stroke()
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

    outline = _T(spine + jag + edge[::-1], a)
    spine_w = _T(spine, a)
    edge_w = _T(edge, a)
    fuller_w = _T(fuller, a)
    guard_w = _T(_ellipse(GUARD_X0 + 2.0, 0.0, 2.4, 6.6), a)
    collar_w = _T(_collar_pts(), a)
    handle_w = _T(_handle_pts(), a)
    pom = _xf((POMMEL[0], POMMEL[1]), a)
    pom_disc = _ellipse(pom[0], pom[1], POMMEL[2], POMMEL[2], 14)
    mean = lambda ps: (sum(x for x, _ in ps) / len(ps), sum(y for _, y in ps) / len(ps))
    blade_cen, guard_cen = mean(outline), mean(guard_w)
    handle_cen, collar_cen = mean(handle_w), mean(collar_w)
    fire_base = _xf((BLADE_X0 + BLADE_LEN * 0.45, -2.0), a)
    tip = spine_w[-1]
    tg = _tassel_geom(pom, ph, anim)

    ctx.save()
    _shadow(ctx, [outline, guard_w, handle_w, pom_disc, tg[5]], (tg[0], tg[1], tg[2], tg[3]))
    _tassel(ctx, tg, red, trim)

    if burning:
        _flames(ctx, fire_base, ph)
    _blade(ctx, outline, spine_w, edge_w, fuller_w, burning, blade_cen, tip, 3)
    if burning:
        _flames(ctx, fire_base, ph, shift=0.5)

    _collar(ctx, collar_w, trim, collar_cen)
    _handle(ctx, handle_w, dark_cloth, handle_cen, a, trim)
    _guard(ctx, guard_w, trim, guard_cen)
    gc = _xf((GUARD_X0 + 2.0, 0.0), a)
    _circle(ctx, gc[0], gc[1], 1.1, shade(trim, 0.6), lw=0.8)
    _pommel(ctx, trim, pom)
    ctx.restore()
