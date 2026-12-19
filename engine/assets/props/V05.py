# -*- coding: utf-8 -*-
"""V05 - Nỏ Hán (prop, đạp dây bắn).
Gốc (0, 0) = chỗ tay cầm (giữa báng), hướng sang phải. 100 đơn vị = 1,8 m.
Chu kỳ: lên dây (đạp bàn đạp đồng) -> ngắm -> bắn -> nạp lại.
Ánh sáng: nguồn trên-trái; dải sáng mép trên, tối dần xuống dưới;
bóng đổ hai lớp lệch xuống-phải, cung dưới có bóng riêng, bóng nền mềm dưới đáy."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

TAU = math.tau
META = {"id": "V05", "ten": "Nỏ Hán", "length_m": 0.86, "kind": "prop"}

WOOD = (0.50, 0.33, 0.18)
WOOD_DARK = (0.33, 0.20, 0.10)
WOOD_LIGHT = (0.68, 0.50, 0.30)
STRING = (0.93, 0.90, 0.80)
IRON = (0.75, 0.75, 0.78)
FLAME_OUT = (1.00, 0.55, 0.10)
FLAME_IN = (1.00, 0.92, 0.45)
SMOKE = (0.88, 0.86, 0.80)
SHADOW_RGB = (0.05, 0.03, 0.01)
HILITE = (1.00, 0.96, 0.82)
FEATHER_A = (0.94, 0.90, 0.80)
FEATHER_B = (0.78, 0.66, 0.46)

LIGHT_STOPS = [
    (0.00, (1.00, 0.95, 0.80, 0.50)),
    (0.30, (1.00, 0.95, 0.80, 0.10)),
    (0.55, (0.05, 0.02, 0.00, 0.00)),
    (1.00, (0.05, 0.02, 0.00, 0.50)),
]
METAL_STOPS = [
    (0.00, (1.00, 0.97, 0.85, 0.55)),
    (0.45, (1.00, 0.97, 0.85, 0.00)),
    (1.00, (0.05, 0.02, 0.00, 0.50)),
]

STOCK = [(-16, -7), (-18, -4), (-18, 4), (-16, 7), (0, 6), (12, 5), (26, 4), (32, 3),
         (33, -3), (26, -5), (12, -6), (0, -7)]
GRIP = [(2, 5), (12, 5), (10, 17), (4, 17)]
TRIGGER_GUARD = [(-2, 5), (14, 5), (13, 9), (9, 11), (4, 11), (-1, 9)]
LIMB_CX, LIMB_CY = 27, -4
TIP_UP, TIP_LO = (22, -28), (22, 20)
SHIFT = (-6, -9)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _bbox(pts):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return min(xs), max(xs), min(ys), max(ys)


def _grad_clip(ctx, pts, stops):
    x0, x1, y0, y1 = _bbox(pts)
    ctx.save()
    _path(ctx, pts)
    ctx.clip()
    pat = cairo.LinearGradient(0, y0, 0, max(y1, y0 + 1e-3))
    for off, c in stops:
        pat.add_color_stop_rgba(off, c[0], c[1], c[2], c[3])
    ctx.set_source(pat)
    ctx.rectangle(x0 - 4, y0 - 4, x1 - x0 + 8, y1 - y0 + 8)
    ctx.fill()
    ctx.restore()


def _lit(ctx, pts, base, lw=1.8):
    _poly(ctx, pts, base, lw=lw)
    _grad_clip(ctx, pts, LIGHT_STOPS)


def _metal(ctx, pts, base, lw=1.2):
    _poly(ctx, pts, base, lw=lw)
    _grad_clip(ctx, pts, METAL_STOPS)


def _metal_circle(ctx, x, y, r, base, lw=1.2):
    _circle(ctx, x, y, r, base, lw=lw)
    ctx.save()
    ctx.arc(x, y, r - 0.5, 0, TAU)
    ctx.clip()
    pat = cairo.RadialGradient(x - r * 0.35, y - r * 0.35, r * 0.1, x, y, r)
    pat.add_color_stop_rgba(0.0, 1.0, 0.97, 0.85, 0.6)
    pat.add_color_stop_rgba(0.5, 1.0, 0.97, 0.85, 0.0)
    pat.add_color_stop_rgba(1.0, 0.05, 0.02, 0.0, 0.45)
    ctx.set_source(pat)
    ctx.paint()
    ctx.restore()


def _shadow(ctx, pts, dx=3.0, dy=4.0, a=0.22):
    ctx.save()
    _path(ctx, [(x + dx * 1.6, y + dy * 1.6) for x, y in pts])
    _c(ctx, SHADOW_RGB, a * 0.45)
    ctx.fill()
    _path(ctx, [(x + dx, y + dy) for x, y in pts])
    _c(ctx, SHADOW_RGB, a)
    ctx.fill()
    ctx.restore()


def _ground_shadow(ctx):
    """Bóng nền mềm dưới đạo cụ, lệch xuống-phải theo nguồn sáng trên-trái."""
    ctx.save()
    ctx.translate(18, 24)
    ctx.scale(1.0, 0.16)
    pat = cairo.RadialGradient(0, 0, 4, 0, 0, 44)
    pat.add_color_stop_rgba(0.0, SHADOW_RGB[0], SHADOW_RGB[1], SHADOW_RGB[2], 0.30)
    pat.add_color_stop_rgba(0.6, SHADOW_RGB[0], SHADOW_RGB[1], SHADOW_RGB[2], 0.14)
    pat.add_color_stop_rgba(1.0, SHADOW_RGB[0], SHADOW_RGB[1], SHADOW_RGB[2], 0.0)
    ctx.set_source(pat)
    ctx.arc(0, 0, 44, 0, TAU)
    ctx.fill()
    ctx.restore()


def _line(ctx, p, q, w, rgb, a=1.0):
    ctx.set_line_cap(1)
    ctx.set_line_width(w)
    _c(ctx, rgb, a)
    ctx.move_to(*p)
    ctx.line_to(*q)
    ctx.stroke()


def _colors(kit):
    giap = hex2rgb(kit.get("mau_giap", "#5D4037"))
    vien = hex2rgb(kit.get("mau_vien", "#FFC107"))
    bronze = mix(giap, (0.80, 0.60, 0.25), 0.55)
    band = mix(vien, WOOD, 0.35)
    return bronze, band


def _phase(anim, ph):
    if anim in ("fire", "attack", "reload"):
        if ph < 0.50:
            return ph / 0.50, True, 0.0, 0.0
        if ph < 0.58:
            return 1.0, True, 0.0, 0.0
        if ph < 0.64:
            t = (ph - 0.58) / 0.06
            return 1.0 - t, False, 0.0, 0.0
        flash = 1.0 if ph < 0.74 else 0.0
        return 0.0, False, flash, 0.0
    if anim == "aim":
        sway = 0.6 * math.sin(TAU * ph * 3)
        return 1.0, True, 0.0, sway
    return 1.0, True, 0.0, 0.0


def _limb_path(ctx, s, broken):
    def P(dx, m):
        return (LIMB_CX + dx, LIMB_CY + s * m)
    ctx.move_to(LIMB_CX, LIMB_CY)
    if broken and s < 0:
        ctx.curve_to(*P(3, 6), *P(1, 10), *P(-1, 13))
    else:
        ctx.curve_to(*P(3, 6), *P(1, 16), *P(-5, 24))


def _limb_stroke(ctx, s, broken, dx, dy, w, rgb, a=1.0):
    ctx.save()
    ctx.translate(dx, dy)
    _limb_path(ctx, s, broken)
    ctx.set_line_cap(1)
    ctx.set_line_width(w)
    _c(ctx, rgb, a)
    ctx.stroke()
    ctx.restore()


def _limb_shadow(ctx, s, broken):
    _limb_stroke(ctx, s, broken, 3.0, 4.0, 8.5, SHADOW_RGB, 0.18)
    _limb_stroke(ctx, s, broken, 2.0, 3.0, 7.5, SHADOW_RGB, 0.22)


def _limb(ctx, s, broken, bronze):
    # cung dày hơn: viền, mặt tối, thân gỗ, mặt sáng, cạnh sáng
    _limb_stroke(ctx, s, broken, 0, 0, 9.0, OUTLINE)
    _limb_stroke(ctx, s, broken, 1.2, 1.2, 6.4, WOOD_DARK)
    _limb_stroke(ctx, s, broken, 0, 0, 5.2, WOOD)
    _limb_stroke(ctx, s, broken, -1.2, -1.2, 2.2, WOOD_LIGHT, 0.95)
    _limb_stroke(ctx, s, broken, -1.8, -2.0, 0.8, HILITE, 0.6)
    if s < 0 and broken:
        _poly(ctx, [(25, -17), (27, -15), (28, -10), (24, -12)], WOOD_DARK, lw=1.2)
    else:
        tip = TIP_UP if s < 0 else TIP_LO
        _metal_circle(ctx, tip[0], tip[1], 3.2, bronze, lw=1.2)


def _bolt(ctx, xs):
    y = -6.0
    _line(ctx, (xs - 13, y + 2), (xs + 22, y + 2), 3.0, SHADOW_RGB, 0.3)
    _seg(ctx, (xs - 14, y), (xs + 20, y), 2.8, (0.60, 0.44, 0.25))
    _line(ctx, (xs - 13, y - 0.9), (xs + 18, y - 0.9), 0.8, HILITE, 0.5)
    # đầu mũi sắt lớn hơn, có cạnh sáng
    _poly(ctx, [(xs + 19, y - 4.4), (xs + 31, y), (xs + 19, y + 4.4)], IRON, lw=1.0)
    _line(ctx, (xs + 21, y - 1.8), (xs + 28, y), 0.8, HILITE, 0.8)
    # lông đuôi hai lớp, dài và rõ
    _poly(ctx, [(xs - 13, y), (xs - 25, y - 7.5), (xs - 20, y), (xs - 25, y + 7.5)], FEATHER_A, lw=1.1)
    _poly(ctx, [(xs - 13, y), (xs - 21, y - 4.5), (xs - 17, y), (xs - 21, y + 4.5)], FEATHER_B, lw=0.8)
    _line(ctx, (xs - 14, y), (xs - 23, y - 5.5), 0.7, OUTLINE, 0.5)


def _flames(ctx, ph):
    for i in range(5):
        x = -12 + i * 8
        t = math.sin(TAU * (ph * 3) + i * 1.7)
        h = 8 + 5 * t
        _poly(ctx, [(x - 3, -7), (x + 3, -7), (x, -7 - h)], FLAME_OUT, outline=False)
        _poly(ctx, [(x - 1.5, -7), (x + 1.5, -7), (x, -7 - h * 0.55)], FLAME_IN, outline=False)


def _grain(ctx):
    """Vân gỗ dài theo thân, vệt không đều để tránh phẳng."""
    for y, x0, x1, a in ((-3.4, -14, -2, 0.30), (-2.0, -2, 14, 0.24), (-0.4, 14, 24, 0.22),
                         (1.0, -12, 6, 0.26), (2.6, 4, 27, 0.20), (3.8, -15, -8, 0.18)):
        _line(ctx, (x0, y), (x1, y + 0.25), 0.7, WOOD_DARK, a)
    _line(ctx, (-14, -5.6), (24, -5.6), 0.8, HILITE, 0.35)
    _line(ctx, (-6, -1.0), (2, -0.6), 0.9, WOOD_LIGHT, 0.45)     # đốm sáng do chế tác
    _circle(ctx, -4, 1.5, 0.9, WOOD_DARK, outline=False)        # mắt gỗ


def _rivet(ctx, x, y, bronze):
    _metal_circle(ctx, x, y, 1.6, bronze, lw=0.7)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    bronze, band = _colors(kit)
    draw_k, loaded, flash, sway = _phase(anim, ph)
    broken = state == "broken"
    burning = state == "burning"
    if broken:
        loaded = False
    xs = 22 + (4 - 22) * draw_k
    if broken:
        xs = 22.0
    tip_u = (26, -17) if broken else TIP_UP

    ctx.save()
    ctx.translate(SHIFT[0], SHIFT[1] + sway)

    _ground_shadow(ctx)

    _shadow(ctx, STOCK, 3.5, 4.5, 0.24)
    _shadow(ctx, GRIP, 3.5, 4.5, 0.20)
    _limb_shadow(ctx, +1, False)

    # cung dưới (sau báng)
    _limb(ctx, +1, False, bronze)

    # báng
    _lit(ctx, STOCK, WOOD, lw=1.8)
    _grain(ctx)
    _metal(ctx, [(-19, -5.5), (-15, -6.5), (-15, 5.5), (-19, 5.5)], bronze, lw=1.5)
    _rivet(ctx, -8, -4.5, bronze)
    _rivet(ctx, 18, -4.5, bronze)
    _poly(ctx, [(24, -5.5), (28, -6), (28, 5.5), (24, 5)], band, lw=1.2)
    _line(ctx, (25.2, -4), (25.2, 4), 0.7, HILITE, 0.4)
    _seg(ctx, (-12, -5.5), (22, -5.5), 1.0, WOOD_DARK, outline=False)
    _seg(ctx, (-12, -4.2), (22, -4.2), 0.8, (0.85, 0.70, 0.45), outline=False)

    # cán cầm và cò bảo vệ
    _lit(ctx, GRIP, WOOD_DARK, lw=1.6)
    _poly(ctx, TRIGGER_GUARD, bronze, lw=1.0)

    # cò
    _seg(ctx, (7, 5), (6, 10), 2.4, bronze)
    _metal_circle(ctx, 6, 10, 1.6, bronze, lw=0.8)

    # bàn đạp đồng
    _seg(ctx, (22, 6), (20, 15), 3.6, bronze)
    _seg(ctx, (20, 15), (30, 15), 3.6, bronze)
    _seg(ctx, (30, 15), (30, 6), 3.6, bronze)
    _seg(ctx, (21, 15.8), (29, 15.8), 1.1, shade(bronze, 0.6), outline=False)
    _seg(ctx, (21, 13.2), (29, 13.2), 1.0, HILITE, outline=False)

    # cung trên
    _limb_shadow(ctx, -1, broken)
    _limb(ctx, -1, broken, bronze)

    # dây + bóng dây
    _line(ctx, (tip_u[0] + 1.2, tip_u[1] + 1.2), (xs + 1.2, 0.2), 1.4, SHADOW_RGB, 0.18)
    _seg(ctx, tip_u, (xs, -1), 1.4, STRING, outline=False)
    _seg(ctx, (xs, -1), TIP_LO, 1.4, STRING, outline=False)

    _metal_circle(ctx, xs, -1, 2.2, bronze, lw=0.8)

    if loaded:
        _bolt(ctx, xs)

    if flash > 0:
        t = flash
        _circle(ctx, 30, -4, 7 + 6 * t, SMOKE, outline=False)
        _circle(ctx, 36, -6, 3 + 4 * t, FLAME_IN, outline=False)

    if burning:
        _flames(ctx, ph)

    ctx.restore()
