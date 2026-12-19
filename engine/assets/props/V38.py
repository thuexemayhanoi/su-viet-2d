# -*- coding: utf-8 -*-
"""V38 - Cờ lệnh (đạo cụ chỉ huy). Vẽ bằng cairo theo kiểu cắt giấy.

Gốc (0,0) = chỗ cầm tay. Cán cờ dựng đứng, cờ ở đỉnh cán, hướng sang phải.
100 đơn vị = 1,8 m. Nguồn sáng chính từ trên trái.
Trạng thái: normal | burning | broken.
Không dùng chữ trên cờ: luôn vẽ triện son để tránh chữ Latin do font fallback."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

TAU = math.tau
META = {"id": "V38", "ten": "Cờ lệnh", "length_m": 2.5, "kind": "prop"}

WOOD = (0.42, 0.28, 0.16)
BRONZE = (0.62, 0.50, 0.22)
GOLD = (1.0, 0.82, 0.30)
W = 84.0
FLAG_H = 52.0
FLAG_H_B = 40.0
FLAG_Y = -116.0
POLE_TOP = -118.0
POLE_TOP_B = -62.0
POLE_BOT = 20.0
LIGHT_DIR = (-0.6, -0.8)   # hướng ánh sáng (từ trên trái)
SHADOW_DX = 0.55           # bóng hắt xuống đất lệch phải, theo nguồn sáng trên trái

AMP = {"idle": 1.3, "wave": 4.6, "run": 5.6, "attack": 6.0, "charge": 6.0, "dead": 0.5}
ROT = {"idle": 2.0, "wave": 7.0, "run": 9.0, "attack": 10.0, "charge": 10.0}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _polyline(ctx, pts, rgb, w, a=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.set_line_width(w)
    _c(ctx, rgb, a)
    ctx.stroke()


def _dy(t, ph, amp):
    """Độ võng dọc tại t (0 ở cán, 1 ở mép tự do)."""
    return amp * (0.3 + t) * math.sin(TAU * (1.3 * t - ph))


def _flag_geom(ph, amp, h, broken):
    n = 14
    top, bot = [], []
    for i in range(n + 1):
        t = i / n
        x = W * t
        dy = _dy(t, ph, amp)
        top.append((x, FLAG_Y + dy))
        bot.append((x, FLAG_Y + h + 0.85 * dy))
    ye = (top[-1][1] + bot[-1][1]) / 2.0
    if broken:
        tail = [(W - 6, ye - 8), (W - 13, ye - 3), (W - 6, ye + 1),
                (W - 12, ye + 6), (W - 5, ye + 10)]
    else:
        tail = [(W - 16, ye)]
    return top, bot, tail


def _shade_folds(ctx, top, bot):
    """Nếp gấp: dốc xuống (quay khỏi sáng) tối, dốc lên sáng nhẹ."""
    for i in range(len(top) - 1):
        x0, y0 = top[i]
        x1, y1 = top[i + 1]
        slope = (y1 - y0) / max(1e-6, x1 - x0)
        if slope >= 0:
            _c(ctx, (0.08, 0.02, 0.02), min(0.16, slope * 0.28))
        else:
            _c(ctx, (1.0, 0.95, 0.80), min(0.10, -slope * 0.15))
        ctx.move_to(x0, y0)
        ctx.line_to(x1, y1)
        ctx.line_to(x1, bot[i + 1][1])
        ctx.line_to(x0, bot[i][1])
        ctx.close_path()
        ctx.fill()


def _draw_flame(ctx, ym, ph):
    for i in range(5):
        fx = W - 2 + 5 * i
        fy = ym + 10 * math.sin(TAU * ph * 2 + i * 1.3) - 6 + 0.6 * i
        r = max(2.0, 7 - 0.8 * i + 2 * math.sin(TAU * ph * 3 + i))
        _circle(ctx, fx, fy, r, (1.0, 0.45, 0.10), outline=False)
        _circle(ctx, fx - 1, fy + 1, max(1.2, r * 0.55), (1.0, 0.90, 0.35), outline=False)


def _draw_seal(ctx, cx, cy, ang, trim):
    """Triện vuông son: nền đỏ sẫm, viền vàng, vạch chữ thập; không có glyph Latin."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(ang)
    ctx.rectangle(-8, -8, 16, 16)
    _c(ctx, (0.62, 0.08, 0.06), 0.92)
    ctx.fill_preserve()
    _c(ctx, trim)
    ctx.set_line_width(1.6)
    ctx.stroke()
    _polyline(ctx, [(-5, 0), (5, 0)], trim, 1.4)
    _polyline(ctx, [(0, -5), (0, 5)], trim, 1.4)
    ctx.restore()


def _ground_shadow(ctx, state, ph, amp):
    """Bóng cán và bóng cờ trên đất, hắt sang phải theo nguồn sáng trên trái."""
    alpha = 0.24 if state != "broken" else 0.15
    top_y = POLE_TOP_B if state == "broken" else POLE_TOP
    length = POLE_BOT - top_y
    # bóng cán: dải mảnh từ chân cán kéo về phải
    _polyline(ctx, [(0.0, POLE_BOT + 1), (length * SHADOW_DX * 0.5, POLE_BOT + 4)],
              (0.05, 0.03, 0.02), 4.0, alpha)
    # bóng cờ: mờ, dẹt, chỉ lộ ở mép phải
    ctx.save()
    ctx.translate(24 + 6 * math.sin(TAU * ph), POLE_BOT + 3)
    ctx.scale(1.0, 0.18)
    ctx.arc(0, 0, 18 + amp, 0, TAU)
    ctx.restore()
    _c(ctx, (0.05, 0.03, 0.02), alpha * 0.8)
    ctx.fill()


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    field = hex2rgb(kit.get("mau_co", kit.get("mau_ao", "#B71C1C")))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    burning = state == "burning"
    broken = state == "broken"
    ph = ph % 1.0
    amp = AMP.get(anim, 2.5)
    if burning:
        amp *= 1.2
    if broken:
        amp *= 0.7

    ctx.save()
    _ground_shadow(ctx, state, ph, amp)

    # cán cờ lắc theo nhịp phất
    ctx.rotate(math.radians(ROT.get(anim, 1.5) * math.sin(TAU * ph)))

    top_y = POLE_TOP_B if broken else POLE_TOP
    # cán: thân gỗ, sáng ở trái, tối ở phải
    _seg(ctx, (0.0, POLE_BOT), (0.0, top_y), 4.2, WOOD)
    _seg(ctx, (-1.2, POLE_BOT - 2), (-1.2, top_y + 4), 1.0,
         mix(WOOD, (1, 1, 1), 0.35), outline=False)
    _seg(ctx, (1.8, POLE_BOT - 2), (1.8, top_y + 4), 1.3,
         shade(WOOD, 0.6), outline=False)
    if broken:
        _poly(ctx, [(-2.4, top_y), (0.5, top_y - 6), (2.4, top_y - 1), (1.0, top_y + 3)], WOOD, lw=1.2)
        _seg(ctx, (1.5, top_y + 2), (3.5, top_y + 9), 1.6, shade(WOOD, 0.5), outline=False)
    else:
        # đầu cán đồng hình thoi, điểm sáng ở trên trái
        _poly(ctx, [(0, top_y - 14), (4.5, top_y - 5), (0, top_y + 1), (-4.5, top_y - 5)], BRONZE, lw=1.5)
        _poly(ctx, [(0, top_y - 14), (-4.5, top_y - 5), (0, top_y + 1)],
              mix(BRONZE, (1, 1, 1), 0.35), outline=False)
        _circle(ctx, -1.4, top_y - 9, 0.9, (1, 1, 0.92), outline=False)
        _seg(ctx, (0, top_y + 1), (0, top_y + 4), 2.0, BRONZE)

    # dải vải buộc tay cầm + occlusion tối ở mép dính cán
    _poly(ctx, [(-4, -7), (4, -7), (4.5, 6), (-4.5, 6)], shade(cloth, 0.85), lw=1.5)
    _seg(ctx, (-4.5, -7), (-4.5, 6), 2.0, (0.10, 0.05, 0.03), outline=False)

    # cờ
    h = FLAG_H_B if broken else FLAG_H
    top, bot, tail = _flag_geom(ph, amp, h, broken)
    outline = list(top) + tail + bot[::-1]

    # bóng đổ mềm của cờ lên nền (hướng xuống phải, ngược nguồn sáng)
    for dx, dy, a in ((6, 8, 0.10), (5, 7, 0.12), (4, 6, 0.10)):
        ctx.save()
        ctx.translate(dx, dy)
        _path(ctx, outline)
        _c(ctx, (0.05, 0.03, 0.02), a)
        ctx.fill()
        ctx.restore()

    # thân cờ: gradient từ sáng (trên trái) sang tối (dưới phải)
    _path(ctx, outline)
    g = cairo.LinearGradient(0, FLAG_Y, W * 0.6, FLAG_Y + h)
    g.add_color_stop_rgba(0.0, *mix(field, (1, 1, 1), 0.22), 1.0)
    g.add_color_stop_rgba(0.55, *field, 1.0)
    g.add_color_stop_rgba(1.0, *shade(field, 0.60), 1.0)
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_line_width(2.0)
    _c(ctx, OUTLINE)
    ctx.stroke()

    # nếp gấp, vệt sáng và vùng cháy, cắt theo hình cờ
    ctx.save()
    _path(ctx, outline)
    ctx.clip()
    _shade_folds(ctx, top, bot)
    hl = [(x, y + 5) for x, y in top]
    _polyline(ctx, hl, (1.0, 0.92, 0.75), 3.0, 0.14)
    # mép dày phía khuất sáng: dải tối sát mép dưới
    dark_edge = [(x, y - 4) for x, y in bot]
    _polyline(ctx, dark_edge, (0.10, 0.02, 0.02), 4.0, 0.35)
    if burning:
        _c(ctx, (0.10, 0.03, 0.0), 0.38)
        ctx.rectangle(W * 0.55, FLAG_Y - 20, W, 120)
        ctx.fill()
    ctx.restore()

    # viền vàng trong mép trên và dưới
    inset_top = [(x, y + 3) for x, y in top[:-1]]
    inset_bot = [(x, y - 3) for x, y in bot[:-1]]
    _polyline(ctx, inset_top, trim, 2.0)
    _polyline(ctx, inset_bot, trim, 2.0)

    # triện son giữa cờ (không chữ, không Latin)
    mid_i = 6
    cx = top[mid_i][0]
    cy = (top[mid_i][1] + bot[mid_i][1]) / 2.0
    ang = math.atan2(top[mid_i + 1][1] - top[mid_i - 1][1], top[mid_i + 1][0] - top[mid_i - 1][0])
    _draw_seal(ctx, cx, cy, ang, trim)

    if burning:
        ym = (top[-1][1] + bot[-1][1]) / 2.0
        _draw_flame(ctx, ym, ph)

    ctx.restore()
