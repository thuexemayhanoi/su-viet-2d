# -*- coding: utf-8 -*-
"""V32 – Hỏa hổ (Tây Sơn, thế kỷ 18): ống phun lửa cầm tay bằng sắt, cán gỗ quấn vải,
họng làm đầu hổ, ngòi cháy chậm. Gốc (0,0) = chỗ cầm tay, hướng sang phải.
Hình vẽ ở tỉ lệ 1:1 rồi thu 0,6 (100 đơn vị = 1,8 m). Ánh sáng: nguồn trên-trái."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "V32", "ten": "Hỏa hổ", "length_m": 0.72, "kind": "prop"}

TAU = math.tau
WOOD = (0.42, 0.26, 0.13)
WOOD_HI = (0.60, 0.42, 0.24)
IRON = (0.30, 0.31, 0.34)
DARK = (0.12, 0.08, 0.05)
FUR = (0.85, 0.50, 0.16)
FUR_HI = (0.98, 0.72, 0.38)
CREAM = (0.97, 0.94, 0.86)
SCALE = 0.6
MOUTH = (52.0, -2.0)          # tâm miệng hổ = điểm phun lửa


def _fp(ctx, pts, rgb, a=1.0):
    """Tô đa giác không viền, có alpha."""
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.fill()


def _dot(ctx, x, y, r, rgb, a=1.0):
    ctx.arc(x, y, r, 0, TAU)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.fill()


def _fire_strength(anim, ph, state):
    if state == "burning":
        return 1.0
    if state == "broken":
        return 0.0
    if anim == "attack" and 0.45 < ph < 0.8:
        return math.sin(math.pi * (ph - 0.45) / 0.35)
    if anim == "fire":
        return max(0.0, math.sin(math.pi * ph))
    return 0.0


def _silhouette_path(ctx, state):
    """Đường bao thật (cán, nòng, đầu hổ) để dựng bóng đổ."""
    ctx.move_to(-14, -4); ctx.line_to(8, -6); ctx.line_to(8, 4); ctx.line_to(-12, 6); ctx.close_path()
    ctx.rectangle(8, -7.5, 32, 11)
    dy = 2.0 if state == "broken" else 0.0
    ctx.arc(44.0, -2.0 + dy, 8.6, 0, TAU)
    ctx.close_path()


def _shadow(ctx, state):
    """Bóng đổ: đường bao ép phẳng, trượt về phải-dưới; bóng tiếp xúc đậm ở chân."""
    a = 0.32 if state != "broken" else 0.18
    ctx.save()
    ctx.translate(6, 11)
    ctx.transform(cairo.Matrix(1.0, 0.0, -0.12, 0.30, 0.0, 0.0))   # xiên nhẹ theo hướng sáng
    ctx.push_group()
    _silhouette_path(ctx, state)
    ctx.set_source_rgb(0.05, 0.03, 0.02)
    ctx.fill()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)
    ctx.restore()
    # bóng tiếp xúc đậm: chỗ cầm tay và dưới nòng, tách khỏi bóng đổ chính
    ctx.save()
    ctx.translate(-2, 20); ctx.scale(1.0, 0.32)
    ctx.arc(0, 0, 11, 0, TAU)
    ctx.set_source_rgba(0.05, 0.03, 0.02, 0.36)
    ctx.fill()
    ctx.restore()
    ctx.save()
    ctx.translate(30, 15); ctx.scale(1.0, 0.25)
    ctx.arc(0, 0, 16, 0, TAU)
    ctx.set_source_rgba(0.05, 0.03, 0.02, 0.18)
    ctx.fill()
    ctx.restore()


def _glow(ctx, fx, fy, s):
    """Quầng sáng ấm trong không khí và vũng sáng hắt xuống mặt đất."""
    r = 62 * (0.8 + 0.2 * s)
    pat = cairo.RadialGradient(fx, fy, 0, fx, fy, r)
    pat.add_color_stop_rgba(0, 1.0, 0.70, 0.30, 0.55 * s)
    pat.add_color_stop_rgba(0.5, 1.0, 0.55, 0.15, 0.20 * s)
    pat.add_color_stop_rgba(1, 1.0, 0.5, 0.1, 0.0)
    ctx.set_source(pat)
    ctx.arc(fx, fy, r, 0, TAU)
    ctx.fill()
    # vũng sáng trên mặt đất: đặt tại chân dưới họng, nén theo trục y
    ctx.save()
    ctx.translate(fx - 4, 14)
    ctx.scale(1.0, 0.35)
    pg = cairo.RadialGradient(0, 0, 0, 0, 0, 42)
    pg.add_color_stop_rgba(0, 1.0, 0.60, 0.20, 0.48 * s)
    pg.add_color_stop_rgba(1, 1.0, 0.5, 0.1, 0.0)
    ctx.set_source(pg)
    ctx.arc(0, 0, 42, 0, TAU)
    ctx.fill()
    ctx.restore()


def _tassel(ctx, kit, ph):
    red = hex2rgb(kit.get("mau_co", "#B71C1C"))
    sw = 1.5 * math.sin(TAU * ph)
    _seg(ctx, (-12, 5), (-15, 13 + sw), 2.2, red)
    _poly(ctx, [(-19, 13 + sw), (-11, 13 + sw), (-13, 22 + sw), (-17, 22 + sw)], red, lw=1.0)
    _fp(ctx, [(-18, 14 + sw), (-14, 14 + sw), (-15, 17 + sw)], mix(red, (1, 1, 1), 0.35), 0.7)
    for k in range(3):
        xo = -17 + k * 2.2
        _seg(ctx, (xo, 22 + sw), (xo - 0.6, 26 + sw + k * 0.3), 0.8, shade(red, 0.7), outline=False)


def _stock(ctx, kit):
    _poly(ctx, [(-14, -4), (8, -6), (8, 4), (-12, 6)], WOOD)
    _fp(ctx, [(-13.4, -4.0), (7.6, -6.0), (7.6, -4.6), (-13.4, -2.6)], WOOD_HI, 0.85)
    _fp(ctx, [(-12, 3.6), (8, 3.8), (8, 4), (-12, 6)], shade(WOOD, 0.55), 0.9)
    for yy, xs in ((-1.0, (-10, 2)), (1.6, (-3, 6)), (-3.2, (-1, 7))):
        _seg(ctx, (xs[0], yy), (xs[1], yy - 0.4), 0.6, shade(WOOD, 0.62), outline=False)
    _poly(ctx, [(-15, -5), (-12, -5.5), (-11.5, 7), (-14.5, 6.5)], IRON, lw=1.0)
    _fp(ctx, [(-14.6, -4.5), (-12.6, -4.8), (-12.4, -3.6), (-14.4, -3.4)], mix(IRON, (1, 1, 1), 0.5), 0.8)
    red = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    _poly(ctx, [(-6, -6.6), (-1, -6.6), (-2, 6.8), (-7, 6.8)], red, lw=1.2)
    for k in range(4):
        y = -5 + k * 3.8
        _seg(ctx, (-6.5, y), (-1.5, y + 2.5), 1.0, shade(red, 0.6), outline=False)
        _seg(ctx, (-6.2, y + 0.4), (-1.6, y + 2.9), 0.5, mix(red, (1, 1, 1), 0.25), outline=False)


def _barrel(ctx, kit, state):
    x0, x1, top, bot = 8.0, 40.0, -7.5, 3.5
    _poly(ctx, [(x0, top), (x1, top), (x1, bot), (x0, bot)], IRON)
    _fp(ctx, [(x0, top + 1.2), (x1, top + 1.2), (x1, top + 3.6), (x0, top + 3.6)], mix(IRON, (1, 1, 1), 0.38), 0.9)
    _fp(ctx, [(x0, -0.5), (x1, -0.5), (x1, bot), (x0, bot)], shade(IRON, 0.55), 0.9)
    _seg(ctx, (x0 + 1, top + 0.4), (x1 - 1, top + 0.4), 0.9, mix(IRON, (1, 1, 1), 0.65), outline=False)
    for rx in (11.0, 20.0, 30.0, 36.0):
        _dot(ctx, rx, -5.6, 0.7, mix(IRON, (1, 1, 1), 0.45))
        _dot(ctx, rx, 1.6, 0.6, shade(IRON, 0.45))
    _dot(ctx, 22, top + 0.9, 1.7, (0.06, 0.05, 0.05))
    _dot(ctx, 21.6, top + 0.5, 0.6, (0.55, 0.55, 0.6), 0.7)
    brass = hex2rgb(kit.get("mau_vien", "#FFC107"))
    for bx in (14.0, 27.0, 37.0):
        if state == "broken" and bx == 27.0:
            continue
        _poly(ctx, [(bx - 1.5, top - 1.2), (bx + 1.5, top - 1.2), (bx + 1.5, bot + 1.2), (bx - 1.5, bot + 1.2)],
              brass, lw=1.2)
        _seg(ctx, (bx - 0.6, top - 0.8), (bx - 0.6, bot + 0.6), 0.7, mix(brass, (1, 1, 1), 0.5), outline=False)
    _poly(ctx, [(39.0, top - 1.8), (41.2, top - 1.8), (41.2, bot + 1.8), (39.0, bot + 1.8)], shade(IRON, 1.25), lw=1.2)
    if state == "broken":
        pts = [(26, -7.5), (30, -2), (25, 1), (29, 3.5)]
        for i in range(len(pts) - 1):
            _seg(ctx, pts[i], pts[i + 1], 1.2, DARK, outline=False)


def _tiger(ctx, state):
    """Đầu hổ: tai tròn, bờm tối sau đầu, vằn trán-má, mõm trắng, răng nanh."""
    dy = 2.0 if state == "broken" else 0.0
    cx, cy, r = 44.0, -2.0 + dy, 9.0
    # tai tròn hai bên đỉnh đầu, lòng tai tối
    for ex in (cx - 5.6, cx + 5.6):
        _circle(ctx, ex, cy - 6.6, 3.5, FUR, lw=1.2)
        _circle(ctx, ex, cy - 6.4, 1.7, DARK, outline=False)
    # bờm tối phía sau đầu
    _circle(ctx, cx - 0.5, cy + 0.5, r + 2.2, shade(FUR, 0.55), lw=1.4)
    _circle(ctx, cx, cy, r, FUR)
    ctx.save()
    ctx.arc(cx, cy, r, 0, TAU); ctx.clip()
    _dot(ctx, cx + 3.6, cy + 3.8, r * 0.95, shade(FUR, 0.6), 0.55)   # khuất dưới-phải
    _dot(ctx, cx - 3.0, cy - 3.6, 3.2, FUR_HI, 0.6)                  # sáng trên-trái
    ctx.restore()
    # vằn trán (ba nét) và vằn má (hai nét)
    for dx in (-3.0, 0.0, 3.0):
        _seg(ctx, (cx + dx, cy - r + 0.8), (cx + dx * 0.6, cy - r + 4.6), 1.8, DARK, outline=False)
    _seg(ctx, (cx - r + 0.8, cy - 1.0), (cx - r + 4.4, cy + 0.6), 1.7, DARK, outline=False)
    _seg(ctx, (cx - r + 1.2, cy + 3.2), (cx - r + 4.6, cy + 3.6), 1.5, DARK, outline=False)
    # lông mày trắng, mắt vàng có con ngươi, chau mày giận dữ
    _seg(ctx, (cx - 1.6, cy - 4.8), (cx + 4.4, cy - 3.6), 1.3, CREAM, outline=False)
    _seg(ctx, (cx - 2.8, cy - 6.4), (cx + 3.6, cy - 4.4), 1.2, DARK, outline=False)
    _dot(ctx, cx + 1.8, cy - 2.6, 2.1, (1.0, 0.85, 0.2))
    _dot(ctx, cx + 2.3, cy - 2.6, 0.9, DARK)
    # mõm trắng, mũi, miệng há với răng nanh
    _circle(ctx, cx + 4.8, cy + 2.2, 3.0, CREAM, lw=1.0)
    _fp(ctx, [(cx + 5.6, cy - 1.0), (cx + 7.2, cy - 0.4), (cx + 5.6, cy + 0.4)], DARK, 0.95)
    _circle(ctx, cx + 6.4, cy + 0.6, 2.6, DARK, outline=False)
    _fp(ctx, [(cx + 4.6, cy - 2.4), (cx + 6.6, cy - 0.4), (cx + 5.2, cy - 2.0)], CREAM)
    _fp(ctx, [(cx + 4.6, cy + 3.0), (cx + 6.6, cy + 1.2), (cx + 5.2, cy + 2.6)], CREAM)


def _fuse(ctx, lit, ph):
    cord = (0.55, 0.42, 0.25)
    _seg(ctx, (16, -8), (11, -18), 2.6, cord)
    _seg(ctx, (16, -8), (13, -14), 0.8, shade(cord, 0.7), outline=False)
    if lit:
        fl = 0.5 + 0.5 * math.sin(TAU * ph * 4)
        _dot(ctx, 11, -18, 5.5 + fl, (1.0, 0.8, 0.3), 0.42)
        _dot(ctx, 11, -18, 2.4, (1.0, 0.5, 0.1))
        _dot(ctx, 11, -18, 1.1, (1.0, 0.95, 0.7))
        for k in range(3):
            t = (ph * 2 + k / 3.0) % 1.0
            _dot(ctx, 11 + 3 * t + k, -18 - 8 * t, 0.9 * (1 - t) + 0.3, (1.0, 0.85, 0.4), 0.9 * (1 - t))
    else:
        _dot(ctx, 11, -18, 1.9, (0.25, 0.22, 0.20))


def _flame(ctx, fx, fy, s, ph):
    """Lửa lớp: đỏ ngoài, cam giữa, vàng lõi; lớn hơn và rung theo ph."""
    layers = ((1.0, (0.85, 0.18, 0.04), 0.82),
              (0.72, (1.0, 0.55, 0.10), 0.90),
              (0.44, (1.0, 0.92, 0.50), 0.96))
    for li, (rs, col, a) in enumerate(layers):
        for i in range(8):
            fl = math.sin(TAU * ph * 3.0 + i * 1.3 + li * 0.9)
            x = fx + i * (4.6 + 2.6 * s)
            y = fy + fl * 0.6 * i
            r = (9.0 - i * 0.9) * rs * (0.5 + 0.5 * s)
            if r > 0.6:
                _dot(ctx, x, y, r, col, a)
    for k in range(4):
        t = (ph + k * 0.25) % 1.0
        _dot(ctx, fx + 32 * t * s + k, fy - 6 * t + math.sin(TAU * t + k) * 2,
             1.5 * (1 - t) + 0.4, (1.0, 0.7, 0.2), 0.9 * (1 - t) * s)


def _smoke(ctx, x0, y0, ph, a0, spread):
    for k in range(4):
        t = (ph + k * 0.25) % 1.0
        x = x0 + t * spread + math.sin(TAU * t * 2 + k) * 2
        y = y0 - t * 34
        _dot(ctx, x, y, 3.5 + 9 * t, (0.58, 0.56, 0.53), a0 * (1 - t))


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Gốc = chỗ cầm tay. state: normal | burning | broken."""
    ph = ph % 1.0
    s = _fire_strength(anim, ph, state)
    lit = state == "burning" or s > 0
    ctx.save()
    ctx.scale(SCALE, SCALE)
    _shadow(ctx, state)
    if lit:
        _glow(ctx, MOUTH[0], MOUTH[1], max(s, 0.6))
    _tassel(ctx, kit, ph)
    _stock(ctx, kit)
    _barrel(ctx, kit, state)
    _tiger(ctx, state)
    _fuse(ctx, lit, ph)
    if state == "broken":
        _smoke(ctx, 27, -8, ph, 0.22, 14)
    elif lit:
        _flame(ctx, MOUTH[0] + 6, MOUTH[1], max(s, 0.5), ph)
        _smoke(ctx, 58, -4, ph, 0.30 * max(s, 0.5), 30)
    ctx.restore()
