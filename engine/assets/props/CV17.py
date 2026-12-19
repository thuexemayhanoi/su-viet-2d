# -*- coding: utf-8 -*-
"""CV17 - Lâu thuyền phương Bắc (thuyền lầu nhiều tầng), vẽ kiểu cắt giấy bằng cairo.

Gốc tọa độ = điểm mặt nước giữa thân thuyền, mũi hướng sang phải.
Đơn vị: 100 = 1,8 m. Nguồn sáng chính ở trái-trên: mặt phải/dưới tối hơn.
Không chữ, không đọc file, không random toàn cục."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix, OUTLINE, draw_human

META = {"id": "CV17", "ten": "Lâu thuyền phương Bắc", "length_m": 18.9, "kind": "vehicle"}

TAU = math.tau
LEN = 1050.0
HULL_H = 90.0
WOOD = (0.50, 0.33, 0.19)
WOOD_SH = shade(WOOD, 0.62)
WOOD_HI = mix(WOOD, (1, 1, 1), 0.16)
PLANK = (0.30, 0.19, 0.10)
LACQ = (0.55, 0.13, 0.10)
LACQ_SH = shade(LACQ, 0.62)
LACQ_HI = mix(LACQ, (1, 0.8, 0.6), 0.25)
TILE = (0.20, 0.20, 0.24)
TILE_HI = (0.36, 0.36, 0.42)
TILE_SH = (0.12, 0.12, 0.15)
PAPER = (0.95, 0.90, 0.74)
PAPER_SH = (0.66, 0.58, 0.44)
WIN_DARK = (0.10, 0.07, 0.05)
INNER = (0.30, 0.16, 0.10)
GOLD = (0.86, 0.68, 0.24)
WATER = (0.24, 0.44, 0.54)
FLAME = (1.0, 0.52, 0.12)
FLAME_HI = (1.0, 0.92, 0.45)
SMOKE = (0.33, 0.32, 0.31)
LANTERN = (0.82, 0.12, 0.09)
ROPE = (0.62, 0.52, 0.34)
IRON = (0.30, 0.30, 0.32)
BRONZE = (0.62, 0.45, 0.20)
INK = (0.12, 0.10, 0.09)
DECK_HI = (0.70, 0.52, 0.32)

CREW_UNITS = ["spear", "crossbow", "halberd", "spear", "crossbow", "sword_shield"]
CREW_X = [-410, 250, 318, 388, 452, -330]
TIERS = [(560, 95), (380, 80), (230, 62)]
MAST_STERN = -470
MAST_BOW = 510
LIGHT = (-0.7, -0.7)  # hướng nguồn sáng (từ trái-trên)
SHADOW_DX = 0.7 * 40  # bóng hắt sang phải, theo LIGHT
SHADOW_DY = 0.3 * 40


def _fill(ctx, pts, rgb, a=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.fill()


def _outline(ctx, pts, lw=2.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_line_width(lw)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke()


def _ellipse(ctx, x, y, rx, ry, rgb, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1.0, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.fill()


def _glow(ctx, x, y, r, rgb, a):
    """Quầng sáng gradient tỏa ra từ nguồn sáng (đèn, lửa)."""
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, rgb[0], rgb[1], rgb[2], a)
    g.add_color_stop_rgba(1, rgb[0], rgb[1], rgb[2], 0.0)
    ctx.set_source(g)
    ctx.arc(x, y, r, 0, TAU)
    ctx.fill()


def _deck_y(x):
    t = (x + LEN / 2) / (LEN + 40)
    return -HULL_H - 8 - 22 * max(0.0, min(1.0, t))


def _motion(anim, ph, state):
    s = math.sin(TAU * ph)
    c = math.cos(TAU * ph)
    dx = dy = roll = sink = 0.0
    if anim == "drift":
        dx = 12 * s; dy = 2.0 * abs(s); roll = 2.2 * c
    elif anim == "moor":
        dy = 1.5 * s; roll = 0.6 * s
    elif anim == "tilt":
        e = 0.5 - 0.5 * math.cos(math.pi * min(1.0, ph))
        roll = 14 * e; dy = 4 * e
    elif anim == "sink":
        e = min(1.0, ph * 1.1)
        roll = 20 * e; sink = 80 * e
    else:
        dy = 2.5 * s; roll = 0.8 * s
    if state == "broken":
        roll += 5.0
    return dx, dy, roll, sink


def _shadow(ctx, sink):
    """Bóng trên mặt nước: bóng mềm lệch phải, bóng tiếp xúc sẫm sát mạn."""
    k = max(0.25, 1.0 - sink / 120.0)
    _ellipse(ctx, 60, 6, (LEN / 2 + 40) * k, 22 * k, (0.03, 0.04, 0.05), 0.22 * k)
    _ellipse(ctx, 10, 4, (LEN / 2 - 60) * k, 9 * k, (0.02, 0.02, 0.03), 0.55 * k)


def _hull(ctx, state):
    H = HULL_H
    pts = [(-LEN / 2, -H), (LEN / 2 + 60, -H - 30), (LEN / 2 - 20, 10), (-LEN / 2 + 40, 14)]
    g = cairo.LinearGradient(-LEN / 2, -H, LEN / 2, -H)
    g.add_color_stop_rgb(0, *WOOD_HI)
    g.add_color_stop_rgb(0.55, *WOOD)
    g.add_color_stop_rgb(1, *WOOD_SH)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source(g)
    ctx.fill()
    _fill(ctx, [(-LEN / 2 + 4, -H * 0.42), (LEN / 2 + 46, -H - 20), (LEN / 2 - 20, 10), (-LEN / 2 + 40, 14)],
          WOOD_SH, 0.55)
    for i in range(10):
        x = -LEN / 2 + 70 + i * (LEN - 120) / 9
        _seg(ctx, (x, -H + 14), (x - 40, 24), 2.5, PLANK, outline=False)
    _outline(ctx, pts, 2.5)
    _seg(ctx, (-LEN / 2 + 2, -H + 3), (LEN / 2 + 52, -H - 26), 2, WOOD_HI, outline=False)
    _seg(ctx, (-LEN / 2, -H), (LEN / 2 + 60, -H - 30), 6, GOLD)
    _seg(ctx, (-LEN / 2 - 10, -H + 14), (-LEN / 2 - 10, 46), 8, PLANK)
    _poly(ctx, [(-LEN / 2 - 26, 26), (-LEN / 2 + 6, 22), (-LEN / 2 + 6, 46), (-LEN / 2 - 26, 50)], WOOD_SH, lw=1.5)
    if state == "broken":
        _seg(ctx, (-120, -H + 10), (-70, -H + 44), 3, INK, outline=False)
        _seg(ctx, (-70, -H + 44), (-40, -H + 30), 2, INK, outline=False)


def _deck_props(ctx, ph):
    """Thùng nước, giá giáo, trống, cuộn dây, đại bác trên boong (có viền sáng)."""
    for x in (-380, -350):
        y = _deck_y(x)
        _poly(ctx, [(x - 12, y), (x + 12, y), (x + 13, y - 26), (x - 13, y - 26)], PLANK, lw=1.5)
        _seg(ctx, (x - 13, y - 20), (x + 13, y - 20), 2, IRON, outline=False)
        _seg(ctx, (x - 9, y - 25), (x - 9, y - 2), 2, LACQ_HI, outline=False)
    x = 300
    y = _deck_y(x)
    for k in range(4):
        _seg(ctx, (x + k * 5, y), (x + k * 5 - 3, y - 70), 2.2, WOOD_SH)
        _poly(ctx, [(x + k * 5 - 5, y - 70), (x + k * 5 - 1, y - 70), (x + k * 5 - 3, y - 82)], IRON, lw=1)
    x = -200
    y = _deck_y(x)
    _ellipse(ctx, x, y - 22, 18, 22, (0.55, 0.12, 0.08))
    _ellipse(ctx, x - 4, y - 26, 6, 12, (0.80, 0.30, 0.20), 0.6)
    _ellipse(ctx, x, y - 42, 17, 5, (0.92, 0.82, 0.55))
    _seg(ctx, (x - 16, y - 16), (x + 16, y - 16), 1.5, GOLD, outline=False)
    x = 120
    y = _deck_y(x)
    for r in (10, 6):
        _ellipse(ctx, x, y - 6, r, r * 0.4, ROPE)
    x = 430
    y = _deck_y(x)
    _poly(ctx, [(x - 14, y - 8), (x + 16, y - 8), (x + 14, y - 16), (x - 12, y - 16)], WOOD_SH, lw=1.5)
    _seg(ctx, (x - 6, y - 18), (x + 40, y - 24), 9, BRONZE)
    _seg(ctx, (x - 4, y - 22), (x + 36, y - 27), 2.5, (0.85, 0.70, 0.40), outline=False)
    _circle(ctx, x - 6, y - 18, 6, BRONZE, outline=True, lw=1.5)


def _deck(ctx, ph):
    x0, x1 = -LEN / 2 + 5, LEN / 2 + 40
    d0, d1 = _deck_y(x0), _deck_y(x1)
    pts = [(x0, d0), (x1, d1), (x1, d1 - 10), (x0, d0 - 10)]
    _fill(ctx, pts, WOOD_HI)
    _fill(ctx, [(x0, d0 - 10), (x1, d1 - 10), (x1, d1 - 6), (x0, d0 - 6)], PLANK, 0.5)
    _seg(ctx, (x0, d0 - 10), (x1, d1 - 10), 1.5, DECK_HI, outline=False)
    _outline(ctx, pts, 2.0)
    _deck_props(ctx, ph)
    xs = [x0 + 25 + k * 44 for k in range(int((x1 - x0 - 30) // 44))]
    for x in xs:
        _seg(ctx, (x, _deck_y(x)), (x, _deck_y(x) - 34), 3, LACQ)
    _seg(ctx, (x0 + 25, _deck_y(x0 + 25) - 34), (x1 - 10, _deck_y(x1 - 10) - 34), 4, LACQ)


def _cast(ctx, cx, base, w, hh):
    """Bóng hắt của tầng lầu xuống boong, lệch theo LIGHT (sang phải-xuống)."""
    x0, x1 = cx - w / 2, cx + w / 2
    yb = _deck_y(cx) - 10
    _fill(ctx, [(x0 + 6, yb), (x1 + 6, yb), (x1 + SHADOW_DX + 10, yb + SHADOW_DY), (x0 + SHADOW_DX, yb + SHADOW_DY)],
          (0.05, 0.03, 0.02), 0.32)


def _mast(ctx, x, top):
    _seg(ctx, (x, _deck_y(x)), (x, top), 4, WOOD)


def _flag(ctx, x, top, ph, color):
    w = math.sin(TAU * ph) * 6
    ctx.move_to(x, top)
    ctx.curve_to(x - 22, top + w, x - 44, top - w, x - 64, top + w)
    ctx.line_to(x - 64, top + 44 + w)
    ctx.curve_to(x - 44, top + 44 - w, x - 22, top + 44 + w, x, top + 44)
    ctx.close_path()
    ctx.set_source_rgb(*color)
    ctx.fill_preserve()
    ctx.set_line_width(1.5)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke()
    _circle(ctx, x - 32, top + 22 + w * 0.3, 6, GOLD, outline=False)


def _lantern(ctx, x, y, sway, lit):
    _seg(ctx, (x, y), (x + sway, y + 10), 1.2, (0.2, 0.15, 0.10), outline=False)
    cx, cy = x + sway, y + 22
    if lit:
        _glow(ctx, cx, cy, 34, (1.0, 0.7, 0.3), 0.45)
    _ellipse(ctx, cx, cy, 7, 8.75, LANTERN)
    _ellipse(ctx, cx - 2.5, cy - 3, 2.5, 3.5, (1.0, 0.5, 0.4), 0.55)
    _seg(ctx, (cx, cy + 9), (cx, cy + 15), 2, GOLD, outline=False)


def _interior(ctx, x0, y0, x1, y1, ph):
    """Nội thất nhìn qua cửa: nền son sẫm, cột son, bàn thờ, cuộn thư, đèn dầu."""
    _fill(ctx, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], (0.36, 0.18, 0.11))
    g = cairo.LinearGradient(x0, y0, x1, y0)
    g.add_color_stop_rgba(0, 1, 0.8, 0.5, 0.30)
    g.add_color_stop_rgba(1, 0, 0, 0, 0.0)
    ctx.set_source(g)
    ctx.rectangle(x0, y0, x1 - x0, y1 - y0)
    ctx.fill()
    for cx in (x0 + 2, x1 - 2):
        _seg(ctx, (cx, y0), (cx, y1), 2.5, LACQ_HI, outline=False)
    bx = (x0 + x1) / 2
    _fill(ctx, [(bx - 10, y1 - 14), (bx + 10, y1 - 14), (bx + 12, y1), (bx - 12, y1)], (0.25, 0.10, 0.06))
    _seg(ctx, (bx - 8, y1 - 14), (bx + 8, y1 - 14), 2, GOLD, outline=False)
    _fill(ctx, [(bx - 4, y0 + 5), (bx + 4, y0 + 5), (bx + 4, y0 + 24), (bx - 4, y0 + 24)], PAPER)
    _seg(ctx, (bx - 2, y0 + 9), (bx + 2, y0 + 9), 1, INK, outline=False)
    flick = 1.5 * math.sin(TAU * ph * 2)
    _glow(ctx, bx + flick, y0 + 30, 26, (1.0, 0.75, 0.35), 0.9)
    _ellipse(ctx, bx + flick, y0 + 30, 3.5, 4.5, FLAME_HI)


def _tier(ctx, cx, base, w, hh, ph, idx, burning):
    x0, x1 = cx - w / 2, cx + w / 2
    yt = base - hh
    wall = [(x0, base), (x1, base), (x1, yt), (x0, yt)]
    g = cairo.LinearGradient(x0, 0, x1, 0)
    g.add_color_stop_rgb(0, *LACQ_HI)
    g.add_color_stop_rgb(0.6, *LACQ)
    g.add_color_stop_rgb(1, *LACQ_SH)
    ctx.move_to(x0, base); ctx.line_to(x1, base); ctx.line_to(x1, yt); ctx.line_to(x0, yt); ctx.close_path()
    ctx.set_source(g)
    ctx.fill()
    n = max(2, int(w // 80))
    step = w / n
    wy0, wy1 = yt + hh * 0.2, base - hh * 0.25
    for j in range(n):
        wx = x0 + step * j + step * 0.22
        ww = step * 0.56
        _fill(ctx, [(wx, wy0), (wx + ww, wy0), (wx + ww, wy1), (wx, wy1)], WIN_DARK)
        _interior(ctx, wx + 3, wy0 + 3, wx + ww - 3, wy1 - 3, ph + j * 0.1)
        if burning:
            _fill(ctx, [(wx + 3, wy0 + 3), (wx + ww - 3, wy0 + 3), (wx + ww - 3, wy1 - 3), (wx + 3, wy1 - 3)],
                  PAPER_SH, 0.5)
        _seg(ctx, (wx + ww / 2, wy0 + 3), (wx + ww / 2, wy1 - 3), 1.2, WIN_DARK, outline=False)
    _fill(ctx, [(x0, yt), (x1, yt), (x1, yt + 9), (x0, yt + 9)], (0.08, 0.02, 0.02), 0.45)
    _seg(ctx, (x0, base - 6), (x1, base - 6), 4, GOLD, outline=False)
    _seg(ctx, (x0 + 2, yt + 1), (x1 - 2, yt + 1), 2, LACQ_HI, outline=False)
    _outline(ctx, wall, 2.0)
    ov = 34
    roof = [(x0 - ov, yt + 4), (x1 + ov, yt + 4), (x1 - 12, yt - 24), (x0 + 12, yt - 24)]
    _fill(ctx, roof, TILE)
    _fill(ctx, [(x0 + 12, yt - 24), (x1 - 12, yt - 24), (x1 - 12, yt - 18), (x0 + 12, yt - 18)], TILE_HI)
    _fill(ctx, [(x0 - ov, yt + 4), (x0 + 12, yt - 24), (x0 + 12, yt - 20), (x0 - ov + 4, yt + 4)], TILE_HI, 0.9)
    _fill(ctx, [(x1 + ov, yt + 4), (x1 - 12, yt - 24), (x1 - 12, yt - 20), (x1 + ov - 4, yt + 4)], TILE_SH, 0.8)
    _seg(ctx, (x0 - ov + 2, yt + 3), (x0 + 12, yt - 22), 1.5, (0.55, 0.55, 0.62), outline=False)
    for k in (1, 2, 3):
        f = k / 4.0
        _seg(ctx, mix(roof[0], roof[3], f), mix(roof[1], roof[2], f), 1.2, TILE_HI, outline=False)
    _outline(ctx, roof, 2.0)
    for sgn, ex in ((-1, x0 - ov), (1, x1 + ov)):
        tip = [(ex, yt + 4), (ex + sgn * 14, yt - 10), (ex + sgn * 2, yt + 1)]
        _fill(ctx, tip, TILE)
        _outline(ctx, tip, 1.5)
        sway = 4 * math.sin(TAU * ph + idx + (0.0 if sgn < 0 else 1.3))
        _lantern(ctx, ex + sgn * 6, yt + 6, sway, True)
        _fill(ctx, [(ex + sway * 0.5, yt + 6), (ex + sway * 0.5 + 6, yt + 6), (ex + 8, yt + 14), (ex - 2, yt + 14)],
              (0.0, 0.0, 0.0), 0.0)
    return yt - 24


def _fire(ctx, ph):
    for i in range(7):
        fx = -300 + i * 92
        fy = _deck_y(fx) - 4
        f = 0.5 + 0.5 * math.sin(TAU * ph * 3 + i * 1.7)
        h = 36 + 26 * f
        sway = (f - 0.5) * 8
        _glow(ctx, fx, fy - h / 2, 60, FLAME, 0.30)
        _fill(ctx, [(fx - 14, fy), (fx + 14, fy), (fx + sway, fy - h)], FLAME)
        _fill(ctx, [(fx - 6, fy), (fx + 6, fy), (fx + sway * 0.5, fy - h * 0.6)], FLAME_HI)


def _smoke(ctx, ph):
    for k in range(6):
        t = (ph + k / 6.0) % 1.0
        x = -300 + 120 * t + 30 * math.sin(TAU * (t * 2 + k))
        y = -HULL_H - 240 - 320 * t
        ctx.set_source_rgba(SMOKE[0], SMOKE[1], SMOKE[2], 0.55 * (1 - t))
        ctx.arc(x, y, 18 + 50 * t, 0, TAU)
        ctx.fill()


def _crew(ctx, kit, ph, count):
    for i in range(min(count, len(CREW_X))):
        x = CREW_X[i]
        y = _deck_y(x)
        _ellipse(ctx, x + 6, y + 1, 14, 3.5, (0.05, 0.03, 0.02), 0.45)
        ctx.save()
        ctx.translate(x, y)
        draw_human(ctx, kit, CREW_UNITS[i % len(CREW_UNITS)], "idle", (ph + i * 0.17) % 1.0, 0.75)
        ctx.restore()


def _moor(ctx, ph):
    sx = LEN / 2 + 330
    _seg(ctx, (sx, 12), (sx, -160), 10, WOOD)
    bow = (LEN / 2 + 60, -HULL_H - 30)
    sag = 20 + 4 * math.sin(TAU * ph)
    ctx.move_to(*bow)
    ctx.curve_to(bow[0] + 120, bow[1] + 50 + sag, sx - 80, -120 + sag, sx, -140)
    ctx.set_line_width(7); ctx.set_source_rgb(*OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(4); ctx.set_source_rgb(*ROPE); ctx.stroke()


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Gốc = điểm mặt nước giữa thân thuyền. anim: idle|drift|moor|tilt|sink.
    state: normal|burning|broken."""
    ph = ph % 1.0
    dx, dy, roll, sink = _motion(anim, ph, state)
    flag_col = hex2rgb(kit.get("mau_co", "#AA2222"))
    burning = state == "burning"
    broken = state == "broken"
    crew_n = 3 if broken else len(CREW_X)

    ctx.save()
    _shadow(ctx, sink)
    ctx.save()
    ctx.translate(dx, dy + sink)
    ctx.rotate(math.radians(roll))
    _hull(ctx, state)
    _deck(ctx, ph)
    tiers = TIERS[:2] if broken else TIERS
    base = _deck_y(-60)
    _cast(ctx, -60, base, tiers[0][0], tiers[0][1])
    _mast(ctx, MAST_STERN, -HULL_H - 270)
    _mast(ctx, MAST_BOW, -HULL_H - 310)
    for idx, (w, hh) in enumerate(tiers):
        base = _tier(ctx, -60, base, w, hh, ph, idx, burning)

    _flag(ctx, MAST_STERN, -HULL_H - 270, ph, flag_col)
    _flag(ctx, MAST_BOW, -HULL_H - 310, (ph + 0.3) % 1.0, flag_col)
    if burning:
        _fire(ctx, ph)
        _smoke(ctx, ph)
    _crew(ctx, kit, ph, crew_n)
    if anim == "moor":
        _moor(ctx, ph)
    ctx.restore()

    ctx.save()
    ctx.set_source_rgba(WATER[0], WATER[1], WATER[2], 0.38)
    ctx.rectangle(-LEN / 2 - 260, 0, LEN + 620, 60)
    ctx.fill()
    for i in range(7):
        x = -LEN / 2 - 80 + i * (LEN + 160) / 6
        yo = 3 * math.sin(TAU * (ph + i * 0.13))
        ctx.move_to(x, 4 + yo)
        ctx.curve_to(x + 15, yo, x + 30, 8 + yo, x + 45, 3 + yo)
        ctx.set_line_width(3)
        ctx.set_source_rgba(1, 1, 1, 0.45)
        ctx.stroke()
    ctx.restore()
    ctx.restore()
