# -*- coding: utf-8 -*-
"""CV20 - Thuyền chiến Xiêm (boat_thai), vẽ bằng cairo theo phong cách cắt giấy 2D.
Gốc (0, 0) = mặt nước giữa thân thuyền, mũi hướng sang phải. 100 đơn vị = 1,8 m.
Nguồn sáng: trên-trái. Bóng đổ lệch sang phải-dưới; bóng tiếp xúc nằm ngay dưới chân vật."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix, draw_human, OUTLINE

TAU = math.tau
L = 760.0
HL = L / 2
DECK = -62.0
NROW = 12

META = {"id": "CV20", "ten": "Thuyền chiến Xiêm", "length_m": round(L * 0.018, 1), "kind": "vehicle"}

LACQUER = (0.52, 0.16, 0.11)
TEAK = (0.36, 0.22, 0.12)
DECKWOOD = (0.82, 0.62, 0.38)      # sàn sáng hơn để đọc được đạo cụ
HOLD = (0.46, 0.30, 0.17)          # khoang ấm, không đen đặc
GOLD = (0.95, 0.76, 0.26)
RED = (0.78, 0.14, 0.11)
SKIN_DRUM = (0.92, 0.78, 0.52)
IRON = (0.80, 0.80, 0.84)
SHADOW_RGB = (0.04, 0.02, 0.01)
SUNLIT = (1.0, 0.92, 0.74)

XIEM_KIT = {"mau_ao": "#2E4F8A", "mau_giap": "#8D6E3F", "mau_vien": "#E0B341",
            "mau_da": "#B9804F", "mau_co": "#B3261E", "mu": "none", "khien": "rattan_round"}

_SHEER = [(-HL, -118), (-HL + 120, -100), (0, -80), (HL - 60, -92), (HL + 30, -140)]


def _sheer(x, off=0.0):
    for (x0, y0), (x1, y1) in zip(_SHEER, _SHEER[1:]):
        if x <= x1:
            t = max(0.0, min(1.0, (x - x0) / (x1 - x0)))
            return y0 + (y1 - y0) * t + off
    return _SHEER[-1][1] + off


def _stroke(ctx, pts, w, rgb, a=1.0):
    ctx.set_line_cap(1); ctx.set_line_join(1)
    ctx.new_path(); ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.set_line_width(w)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.stroke()


def _polyline(ctx, pts, w, rgb):
    _stroke(ctx, pts, w + 3, OUTLINE)
    _stroke(ctx, pts, w, rgb)


def _curve(ctx, pts, w, rgb):
    for col, lw in ((OUTLINE, w + 3), (rgb, w)):
        ctx.new_path(); ctx.move_to(*pts[0])
        ctx.curve_to(*pts[1], *pts[2], *pts[3])
        ctx.set_line_cap(1); ctx.set_line_width(lw)
        ctx.set_source_rgb(*col); ctx.stroke()


def _ellipse(ctx, x, y, rx, ry, a):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(SHADOW_RGB[0], SHADOW_RGB[1], SHADOW_RGB[2], a)
    ctx.fill()


def _contact(ctx, x, y, w, a=0.45):
    _ellipse(ctx, x + 2, y, w, max(1.8, w * 0.28), a)


def _shadow(ctx, k):
    _ellipse(ctx, 40, 10, HL + 44, 14, 0.40 * k)
    _ellipse(ctx, -8, 8, HL - 40, 5, 0.38 * k)


def _ripples(ctx, ph, rowing):
    ctx.set_line_cap(1)
    for i in range(10):
        x = -HL - 70 + i * (L + 160) / 9 + 8 * math.sin(TAU * ph + i)
        y = 10 + (i % 3) * 5
        ctx.new_path(); ctx.arc(x, y, 16, 0.25, math.pi - 0.25)
        ctx.set_line_width(2); ctx.set_source_rgba(0.9, 0.95, 0.98, 0.55); ctx.stroke()
    if rowing:
        _poly(ctx, [(HL - 80, 3), (HL + 26, -6), (HL + 14, 6)], (0.95, 0.97, 1.0), outline=False)


def _hull_path(ctx):
    ctx.move_to(-HL, -118)
    ctx.curve_to(-HL + 30, -40, -HL + 50, -8, -HL + 95, 6)
    ctx.line_to(HL - 120, 8)
    ctx.curve_to(HL - 40, 4, HL + 8, -60, HL + 40, -150)
    ctx.curve_to(HL - 60, -92, 120, -78, 0, -80)
    ctx.curve_to(-120, -82, -HL + 120, -100, -HL, -118)
    ctx.close_path()


def _hull(ctx):
    g = cairo.LinearGradient(0, -150, 0, 10)
    g.add_color_stop_rgb(0.0, *mix(LACQUER, (0.9, 0.5, 0.3), 0.25))  # mặt trên đón nắng
    g.add_color_stop_rgb(0.5, *LACQUER)
    g.add_color_stop_rgb(1.0, *TEAK)
    _hull_path(ctx)
    ctx.set_source(g); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    ctx.new_path()
    ctx.move_to(-HL - 200, -46)
    ctx.curve_to(-120, -40, 120, -34, HL + 200, -56)
    ctx.line_to(HL + 200, 40); ctx.line_to(-HL - 200, 40); ctx.close_path()
    ctx.set_source_rgba(0.05, 0.02, 0.01, 0.38)   # bụng thân tối (xa nguồn sáng)
    ctx.fill()
    hl = [(x, _sheer(x, 6)) for x in range(-int(HL) + 20, int(HL) - 90, 20)]
    _stroke(ctx, hl, 3, (1.0, 0.85, 0.7), 0.85)  # vệt sáng mạn trên
    for yy in (-70, -50, -30):
        _stroke(ctx, [(-HL + 60, yy), (HL - 110, yy - 4)], 1.2, (0.08, 0.03, 0.02), 0.3)
    ctx.restore()
    _hull_path(ctx)
    ctx.set_line_width(2.5); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    _polyline(ctx, [(x, _sheer(x, 14)) for x in range(-int(HL) + 20, int(HL) - 120, 40)], 4, GOLD)


def _rower_x(i):
    return -260 + i * (460.0 / (NROW - 1))


def _interior(ctx):
    x0, x1 = -HL + 40, HL - 80
    xs = [x0 + i * (x1 - x0) / 12 for i in range(13)]
    top = [(x, _sheer(x, 8)) for x in xs]
    g = cairo.LinearGradient(0, DECK - 60, 0, DECK)
    g.add_color_stop_rgb(0.0, *mix(HOLD, (0.75, 0.5, 0.3), 0.5))
    g.add_color_stop_rgb(1.0, *HOLD)
    ctx.move_to(*top[0])
    for p in top[1:] + [(x1, DECK), (x0, DECK)]:
        ctx.line_to(*p)
    ctx.close_path(); ctx.set_source(g); ctx.fill()
    # sàn gỗ sáng với dải nắng trên mép
    _poly(ctx, [(x0, DECK), (x1, DECK), (x1, DECK + 10), (x0, DECK + 10)], DECKWOOD, outline=False)
    _stroke(ctx, [(x0, DECK + 1), (x1, DECK + 1)], 1.6, SUNLIT, 0.8)
    for x in range(int(x0), int(x1), 26):
        _seg(ctx, (x, DECK + 1), (x + 4, DECK + 9), 1, (0.6, 0.40, 0.22), outline=False)
    _stroke(ctx, [(x, _sheer(x, 12)) for x in range(int(x0), int(x1), 30)], 5, (0.12, 0.06, 0.03), 0.5)
    # bóng mái che lên sàn, lệch phải
    _poly(ctx, [(-HL + 86, DECK), (-HL + 290, DECK), (-HL + 274, DECK - 10), (-HL + 100, DECK - 10)],
          (0.10, 0.05, 0.02), outline=False)
    # băng ghế chèo, viền sáng
    for i in range(NROW):
        x = _rower_x(i)
        _poly(ctx, [(x - 16, DECK - 14), (x + 16, DECK - 14), (x + 16, DECK - 10), (x - 16, DECK - 10)],
              (0.78, 0.55, 0.30), lw=1.2)
        _stroke(ctx, [(x - 14, DECK - 14), (x + 14, DECK - 14)], 1.0, SUNLIT, 0.7)
        _contact(ctx, x + 6, DECK + 2, 14, 0.35)


def _cargo(ctx):
    for bx, bw, bh in ((-90, 26, 18), (-60, 22, 14)):
        _contact(ctx, bx + 4, DECK + 2, bw * 0.6, 0.45)
        _poly(ctx, [(bx, DECK - bh), (bx + bw, DECK - bh), (bx + bw, DECK), (bx, DECK)], (0.66, 0.44, 0.24))
        _seg(ctx, (bx, DECK - bh / 2), (bx + bw, DECK - bh / 2), 1.2, (0.38, 0.22, 0.10), outline=False)
        _seg(ctx, (bx + 2, DECK - bh + 2), (bx + bw * 0.5, DECK - bh + 2), 1.4, SUNLIT, outline=False)
    cx = 40
    _contact(ctx, cx + 4, DECK + 2, 10, 0.45)
    _poly(ctx, [(cx - 9, DECK - 24), (cx + 9, DECK - 24), (cx + 7, DECK), (cx - 7, DECK)], (0.82, 0.48, 0.24))
    _seg(ctx, (cx - 7, DECK - 16), (cx + 7, DECK - 16), 1.4, SUNLIT, outline=False)
    for k in range(3):
        ctx.new_path(); ctx.arc(120, DECK - 4, 9 - k * 2.5, 0, TAU)
        ctx.set_line_width(1.6); ctx.set_source_rgba(0.92, 0.80, 0.52, 1); ctx.stroke()
    _contact(ctx, 122, DECK + 2, 10, 0.4)
    for x in (-150, 170):
        _seg(ctx, (x, DECK), (x, DECK - 18), 3, TEAK)
        _circle(ctx, x, DECK - 18, 2.5, GOLD, lw=1)


def _rail(ctx):
    pts = [(x, _sheer(x, 6)) for x in range(-int(HL) + 20, int(HL) - 60, 20)]
    _polyline(ctx, pts, 6, TEAK)
    _stroke(ctx, [(x, _sheer(x, 4)) for x in range(-int(HL) + 40, int(HL) - 80, 20)], 1.2, SUNLIT, 0.8)


def _shields(ctx):
    x, i = -HL + 70, 0
    while x < HL - 120:
        y = _sheer(x, 14)
        col = RED if i % 2 == 0 else GOLD
        _contact(ctx, x + 2, y + 10, 8, 0.3)
        _circle(ctx, x, y, 9, col)
        _circle(ctx, x, y, 4, (0.22, 0.12, 0.06), outline=False)
        _circle(ctx, x - 3, y - 3, 2, (1, 0.9, 0.7), outline=False)
        x += 34; i += 1


def _rowers(ctx, ph, rowing):
    for i in range(NROW):
        x = _rower_x(i)
        # nền sáng sau người chèo để tách hình khỏi khoang
        _poly(ctx, [(x - 11, DECK - 38), (x + 11, DECK - 38), (x + 11, DECK - 12), (x - 11, DECK - 12)],
              mix(SUNLIT, (0.6, 0.35, 0.15), 0.35), outline=False)
        _contact(ctx, x + 4, DECK + 6, 9, 0.5)
        ctx.save()
        ctx.translate(x, DECK + 4)
        ctx.scale(0.95, 0.95)   # phóng to để đọc được mặt và trang phục
        draw_human(ctx, XIEM_KIT, "rower", "row", ((ph + i * 0.09) % 1) if rowing else 0.0, 1.0)
        ctx.restore()


def _oars(ctx, ph, rowing):
    for i in range(NROW):
        px, py = _rower_x(i) + 6, -36.0
        a = 0.25 + (0.35 * math.sin(TAU * (ph + i * 0.09)) if rowing else 0.0)
        tx = px - 116 * math.cos(a)
        ty = min(6.0, py + 120 * math.sin(a))
        _circle(ctx, px, py, 4, (0.05, 0.03, 0.02), outline=False)
        _seg(ctx, (px, py), (tx, ty), 3, (0.62, 0.44, 0.24))
        _poly(ctx, [(tx - 14, ty - 2), (tx + 2, ty - 4), (tx + 4, ty + 4), (tx - 12, ty + 3)],
              (0.72, 0.52, 0.30), lw=1.2)


def _prow(ctx):
    _curve(ctx, [(HL + 40, -150), (HL + 60, -170), (HL + 72, -190), (HL + 80, -206)], 14, GOLD)
    _poly(ctx, [(HL + 66, -214), (HL + 104, -206), (HL + 98, -190), (HL + 70, -192)], GOLD)
    _circle(ctx, HL + 86, -206, 3, (0.05, 0.03, 0.02), outline=False)


def _stern(ctx):
    _curve(ctx, [(-HL, -118), (-HL - 14, -150), (-HL - 40, -176), (-HL - 26, -206)], 10, GOLD)
    _circle(ctx, -HL - 26, -210, 5, GOLD)
    _seg(ctx, (-HL + 10, -100), (-HL - 20, -30), 5, TEAK)
    _poly(ctx, [(-HL - 20, -30), (-HL - 34, 0), (-HL - 14, 4), (-HL - 8, -26)], TEAK, lw=1.2)


def _canopy(ctx):
    x0, x1 = -HL + 70, -HL + 230
    for x in (x0, x1):
        _contact(ctx, x + 5, _sheer(x) + 4, 5, 0.3)
        _seg(ctx, (x, _sheer(x)), (x, -200), 4, TEAK)
    _poly(ctx, [(x0 - 30, -200), (x1 + 30, -200), (x1 + 40, -184), (x0 - 40, -184)], RED)
    _seg(ctx, (x0 - 28, -197), (x1 + 28, -197), 3, (1.0, 0.75, 0.6), outline=False)
    _poly(ctx, [(x0 - 40, -184), (x1 + 40, -184), (x1 + 40, -172), (x0 - 40, -172)],
          (0.05, 0.02, 0.01), outline=False)
    _ellipse(ctx, (x0 + x1) / 2 + 14, _sheer((x0 + x1) / 2) + 2, 70, 6, 0.30)
    _seg(ctx, (x0 - 40, -184), (x1 + 40, -184), 6, GOLD)
    lx = (x0 + x1) / 2
    ctx.new_path(); ctx.arc(lx, -162, 26, 0, TAU)
    ctx.set_source_rgba(1, 0.85, 0.4, 0.2); ctx.fill()
    _circle(ctx, lx, -160, 8, (1.0, 0.80, 0.30))


def _props(ctx):
    dx, base = -HL + 330, DECK
    _contact(ctx, dx + 4, base + 2, 22, 0.5)
    _poly(ctx, [(dx - 18, base - 34), (dx + 18, base - 34), (dx + 18, base), (dx - 18, base)], (0.55, 0.28, 0.14))
    ctx.save(); ctx.translate(dx, base - 34); ctx.scale(1.0, 0.3)
    ctx.arc(0, 0, 18, 0, TAU); ctx.restore()
    ctx.set_source_rgb(*SKIN_DRUM); ctx.fill_preserve()
    ctx.set_source_rgb(*OUTLINE); ctx.set_line_width(1.5); ctx.stroke()
    _seg(ctx, (dx - 18, base - 22), (dx + 18, base - 22), 2, GOLD, outline=False)
    _seg(ctx, (dx - 18, base - 10), (dx + 18, base - 10), 2, GOLD, outline=False)
    for k in range(4):
        sx = 230 + k * 14
        _contact(ctx, sx + 2, DECK + 2, 3, 0.3)
        _seg(ctx, (sx, DECK), (sx - 8, -232 + k * 3), 2.5, (0.50, 0.34, 0.18))
        _poly(ctx, [(sx - 8, -232 + k * 3), (sx - 13, -220 + k * 3), (sx - 4, -220 + k * 3)], IRON, lw=1.2)
    tx = -HL + 402
    _contact(ctx, tx + 4, DECK, 14, 0.45)
    _poly(ctx, [(tx - 12, DECK - 22), (tx + 12, DECK - 22), (tx + 8, DECK), (tx - 8, DECK)], (0.55, 0.36, 0.20))
    _circle(ctx, tx, DECK - 2, 6, (0.92, 0.82, 0.58))


def _mast(ctx, ph, broken):
    mx = -40
    top_y = -250 if broken else -330
    _seg(ctx, (mx, DECK), (mx, top_y), 5, TEAK)
    if broken:
        _poly(ctx, [(mx - 4, top_y), (mx + 4, top_y), (mx + 2, top_y - 14), (mx - 6, top_y - 6)],
              (0.5, 0.34, 0.2), lw=1.2)
    t = top_y + 4
    w = 6 * math.sin(TAU * ph)
    ctx.new_path(); ctx.move_to(mx, t)
    ctx.curve_to(mx + 30, t + w, mx + 60, t - w, mx + 100, t + w)
    ctx.line_to(mx + 100, t + 50 + w)
    ctx.curve_to(mx + 60, t + 50 - w, mx + 30, t + 50 + w, mx, t + 46)
    ctx.close_path()
    ctx.set_source_rgb(*RED); ctx.fill_preserve()
    ctx.set_line_width(1.5); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    _seg(ctx, (mx + 4, t + 22 + w * 0.5), (mx + 96, t + 22 + w), 3, GOLD, outline=False)


def _fire(ctx, ph):
    for k in range(5):
        fx = -120 + k * 60
        p = (ph + k * 0.2) % 1
        fh = 40 + 25 * math.sin(TAU * (ph + k * 0.2))
        _poly(ctx, [(fx - 14, DECK - 40), (fx + 14, DECK - 40), (fx + 2, DECK - 40 - fh)], (1.0, 0.55, 0.12), outline=False)
        _poly(ctx, [(fx - 7, DECK - 40), (fx + 7, DECK - 40), (fx, DECK - 40 - fh * 0.6)], (1.0, 0.9, 0.35), outline=False)
        _circle(ctx, fx + 6 * math.sin(TAU * p), DECK - 80 - p * 130, 14 + 26 * p, (0.30, 0.30, 0.30), outline=False)


def _bubbles(ctx, ph):
    for k in range(6):
        p = (ph * 2 + k * 0.17) % 1
        _circle(ctx, -80 + k * 50, 14 - p * 60, 2.5 + k % 2, (0.9, 0.95, 1.0), outline=False)


def _breach(ctx):
    pts = [(40, _sheer(40) + 2), (90, _sheer(90) + 2), (80, _sheer(80) + 22), (50, _sheer(50) + 18)]
    _poly(ctx, pts, (0.06, 0.03, 0.02), outline=False)


def draw(ctx, kit=None, anim="idle", ph=0.0, state="normal"):
    """Gốc = mặt nước giữa thân. anim: idle | row | sink. state: normal | burning | broken."""
    ph = ph % 1.0
    rowing = anim in ("row", "walk", "run", "attack")
    sinking = anim == "sink"
    burning = state == "burning"
    broken = state == "broken"

    ctx.save(); _shadow(ctx, 1.0 - (0.5 * ph if sinking else 0.0)); ctx.restore()

    ctx.save()
    if sinking:
        ctx.rectangle(-2000, -900, 4000, 900); ctx.clip()
        ctx.translate(0, 120 * ph); ctx.rotate(0.30 * ph)
    else:
        bob = (1.5 if rowing else 0.8) * math.sin(TAU * ph)
        ctx.translate(0, bob)
        ctx.rotate((0.012 if rowing else 0.004) * math.sin(TAU * ph + 0.6))
    if broken:
        ctx.rotate(-0.05)

    _hull(ctx)
    _interior(ctx)
    _cargo(ctx)
    _mast(ctx, ph, broken)
    _props(ctx)
    _rowers(ctx, ph, rowing and not sinking)
    _rail(ctx)
    _shields(ctx)
    _oars(ctx, ph, rowing and not sinking)
    _prow(ctx)
    _stern(ctx)
    _canopy(ctx)
    if broken:
        _breach(ctx)
    if burning:
        _fire(ctx, ph)
    ctx.restore()

    _ripples(ctx, ph, rowing and not sinking)
    if sinking:
        _bubbles(ctx, ph)
