# -*- coding: utf-8 -*-
"""Bối cảnh 'Đền Trương Hống – Trương Hát (đêm)' (BC33) – nội cảnh đền, cắt giấy 2D bằng cairo.

Gọi: draw(ctx, W, H, t, cam_x, layer, tod). Với cảnh đêm nên truyền tod="night".
Thị sai: far 5%, mid 25%, near 100% so với cam_x (m). Sky đứng yên, chỉ mây và sao trôi/nhấp nháy theo t.
Lớp near chỉ vẽ cột biên, đèn treo phía trên, nền đá phía dưới; vùng 40–90% chiều cao để trống.
Chỉ dùng math, random.Random(seed) cố định, cairo và helper của engine.rig."""
import math
import random

import cairo

from engine.rig import _seg, _poly, _circle, hex2rgb, mix, OUTLINE

META = {"id": "BC33", "ten": "Đền Trương Hống – Trương Hát (đêm)", "layers": ["sky", "far", "mid", "near"]}

PAR = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}
PX_PER_M = 14.0
TAU = math.tau
RED = hex2rgb("#B71C1C")     # màu cờ/cột lấy từ kit K15
GOLD = hex2rgb("#FFC107")    # màu viền vàng từ kit K15
HORIZON = 0.66               # đường chân trời (tỉ lệ H)

SKY_TB = {
    "dawn": ((0.36, 0.40, 0.60), (0.98, 0.70, 0.50)),
    "morning": ((0.55, 0.76, 0.92), (0.93, 0.92, 0.84)),
    "noon": ((0.36, 0.64, 0.92), (0.80, 0.90, 0.97)),
    "dusk": ((0.26, 0.20, 0.40), (0.94, 0.50, 0.30)),
    "night": ((0.02, 0.03, 0.09), (0.10, 0.11, 0.22)),
}
SUN = {
    "dawn": (0.08, 0.66, (1.0, 0.78, 0.48)),
    "morning": (0.24, 0.30, (1.0, 0.95, 0.72)),
    "noon": (0.50, 0.10, (1.0, 1.0, 0.92)),
    "dusk": (0.90, 0.62, (1.0, 0.56, 0.30)),
    "night": (0.18, 0.16, (0.92, 0.94, 1.0)),
}
SHADOW = {"dawn": 0.45, "morning": 0.22, "noon": 0.04, "dusk": -0.42, "night": -0.10}
DARK = {"dawn": 0.80, "morning": 0.92, "noon": 1.0, "dusk": 0.78, "night": 0.50}
TINT = {"dawn": (1.0, 0.85, 0.75), "morning": (1.0, 1.0, 1.0), "noon": (1.0, 1.0, 0.98),
        "dusk": (1.0, 0.75, 0.60), "night": (0.45, 0.50, 0.80)}
LANTERN_GLOW = {"dawn": 0.10, "morning": 0.05, "noon": 0.03, "dusk": 0.35, "night": 0.70}
LANTERN_RGB = (1.0, 0.55, 0.2)


def _mk_ridge(seed, n, lo, hi):
    """Đường núi tuần hoàn (làm mượt), tạo một lần khi import, không random toàn cục."""
    r = random.Random(seed)
    v = [r.uniform(lo, hi) for _ in range(n)]
    return [(v[i - 1] + 2 * v[i] + v[(i + 1) % n]) / 4 for i in range(n)]


RIDGE_FAR = _mk_ridge(11, 40, 0.38, 0.52)
RIDGE_NEAR = _mk_ridge(23, 40, 0.44, 0.60)
RIDGE_TILE = 1.5
_r9 = random.Random(9)
STARS = [(_r9.random(), _r9.random() * 0.5, _r9.random() * TAU, 0.6 + _r9.random() * 1.2) for _ in range(70)]
_r5 = random.Random(5)
CLOUDS = [(_r5.random(), 0.12 + _r5.random() * 0.2, 0.06 + _r5.random() * 0.06) for _ in range(5)]
_rg = random.Random(77)
GRASS = [(_rg.random(), 0.02 + _rg.random() * 0.02) for _ in range(14)]   # (vị trí x tỉ lệ, độ cao)
_rp = random.Random(31)
PAVE = [(_rp.random(), _rp.random() * 0.8 + 0.1) for _ in range(24)]      # viên gạch lát sân


def _lit(rgb, tod):
    k, tn = DARK[tod], TINT[tod]
    return tuple(min(1.0, c * k * tn[i]) for i, c in enumerate(rgb))


def _glow(ctx, x, y, r, rgb, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, rgb[0], rgb[1], rgb[2], a)
    g.add_color_stop_rgba(1, rgb[0], rgb[1], rgb[2], 0.0)
    ctx.new_path()
    ctx.set_source(g)
    ctx.arc(x, y, r, 0, TAU)
    ctx.fill()


def _alpha_poly(ctx, pts, rgb, a):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.fill()


def _dot(ctx, x, y, r, rgb, a):
    ctx.new_path()
    ctx.arc(x, y, r, 0, TAU)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.fill()


def _offset(layer, cam_x):
    return -cam_x * PX_PER_M * PAR[layer]


def _light_side(tod):
    return -1 if SUN[tod][0] < 0.5 else 1


def _block(ctx, x0, y0, x1, y1, rgb, tod, lw=1.5):
    """Khối chữ nhật có mặt sáng (phía nguồn sáng) và mặt tối (phía đối diện)."""
    _poly(ctx, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], _lit(rgb, tod), lw=lw)
    w = x1 - x0
    side = _light_side(tod)
    sx0 = x0 if side < 0 else x1 - 0.22 * w
    _alpha_poly(ctx, [(sx0, y0), (sx0 + 0.22 * w, y0), (sx0 + 0.22 * w, y1), (sx0, y1)],
                (1.0, 0.97, 0.9), 0.14 if tod != "night" else 0.08)
    dx0 = x1 - 0.18 * w if side < 0 else x0
    _alpha_poly(ctx, [(dx0, y0), (dx0 + 0.18 * w, y0), (dx0 + 0.18 * w, y1), (dx0, y1)], (0, 0, 0), 0.22)


# ---------------------------------------------------------------- trời
def _sky(ctx, W, H, t, tod):
    top, bot = SKY_TB[tod]
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *top)
    g.add_color_stop_rgb(1, *bot)
    ctx.rectangle(0, 0, W, H)
    ctx.set_source(g)
    ctx.fill()
    if tod == "night":
        for x, y, ph, r in STARS:
            _dot(ctx, x * W, y * H, r, (1.0, 1.0, 0.95), 0.45 + 0.35 * math.sin(t * 1.7 + ph))
    sx, sy, sc = SUN[tod]
    cx, cy = sx * W, sy * H
    _glow(ctx, cx, cy, 0.20 * H, sc, 0.45 if tod != "night" else 0.22)
    if tod == "night":
        # trăng khuyết vẽ bằng vùng cắt (trăng tròn trừ đĩa lệch), không phủ đĩa màu trời lên trăng: đĩa phủ lộ thành
        # "trăng đen" khi Grade đêm đổi màu trời (22/12, báo cáo P19 BC33)
        r = 0.035 * H
        ctx.save()
        ctx.arc(cx, cy, r, 0, TAU)
        ctx.clip()
        ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
        ctx.rectangle(cx - r - 2, cy - r - 2, 2 * r + 4, 2 * r + 4)
        ctx.arc(cx + 0.014 * H, cy - 0.007 * H, 0.032 * H, 0, TAU)
        ctx.set_source_rgb(*sc)
        ctx.fill()
        ctx.restore()
    else:
        _dot(ctx, cx, cy, 0.035 * H, sc, 1.0)
    cc = (0.25, 0.27, 0.40) if tod == "night" else mix(bot, (1, 1, 1), 0.6)
    ca = 0.35 if tod == "night" else 0.7
    for x, y, w in CLOUDS:
        base_x = ((x + t * 0.003) % 1.0) * W
        for xx in (base_x - W, base_x, base_x + W):
            ctx.save()
            ctx.translate(xx, y * H)
            ctx.scale(1.0, 0.35)
            ctx.arc(0, 0, w * W, 0, TAU)
            ctx.restore()
            ctx.set_source_rgba(cc[0], cc[1], cc[2], ca)
            ctx.fill()


# ---------------------------------------------------------------- xa (núi dừng ở chân trời)
def _ridge_layer(ctx, W, H, off, ridge, rgb, base_y):
    TW = RIDGE_TILE * W
    n = len(ridge)
    base = (off % TW) - TW
    bottom = HORIZON * H + 0.02 * H
    k = 0
    while base + k * TW < W + TW:
        x0 = base + k * TW
        pts = [(x0 + i * TW / n, base_y * H + H * ridge[i] * 0.5) for i in range(n)]
        pts.append((x0 + TW, base_y * H + H * ridge[0] * 0.5))
        pts += [(x0 + TW, bottom), (x0, bottom)]
        _poly(ctx, pts, rgb, outline=False)
        k += 1


def _far(ctx, W, H, off, tod):
    _, bot = SKY_TB[tod]
    _ridge_layer(ctx, W, H, off, RIDGE_FAR, _lit(mix(bot, (0.22, 0.25, 0.38), 0.55), tod), 0.20)
    _ridge_layer(ctx, W, H, off * 1.4, RIDGE_NEAR, _lit(mix(bot, (0.10, 0.14, 0.20), 0.70), tod), 0.36)


# ---------------------------------------------------------------- giữa: sân, cây & đền
def _ground(ctx, W, H, tod):
    """Sân đất từ chân trời tới 90% H, có gạch lát xa dần và vệt sáng ở gần đền."""
    top, bot = HORIZON * H, 0.90 * H
    g = cairo.LinearGradient(0, top, 0, bot)
    c0 = _lit((0.46, 0.42, 0.36), tod)
    c1 = _lit((0.30, 0.27, 0.23), tod)
    g.add_color_stop_rgb(0, *c0)
    g.add_color_stop_rgb(1, *c1)
    ctx.rectangle(-0.3 * W, top, 1.6 * W, bot - top)
    ctx.set_source(g)
    ctx.fill()
    for u, d in PAVE:
        x = (u - 0.5) * 1.4 * W + 0.5 * W
        y = top + (bot - top) * (0.15 + d * 0.8)
        w = 0.03 * W * (0.4 + d)
        _alpha_poly(ctx, [(x, y), (x + w, y), (x + w, y + 0.012 * H), (x, y + 0.012 * H)], (0, 0, 0), 0.10)


def _pine(ctx, x, base_y, s, tod):
    """Cây thông ba tầng tán, bóng đổ dưới gốc."""
    col = _lit((0.16, 0.32, 0.20), tod)
    dark = _lit((0.10, 0.20, 0.14), tod)
    _alpha_poly(ctx, [(x - 0.09 * s, base_y), (x + 0.09 * s, base_y), (x + 0.16 * s, base_y + 0.02 * s),
                      (x - 0.02 * s, base_y + 0.02 * s)], (0.03, 0.02, 0.03), 0.35)
    _seg(ctx, (x, base_y), (x, base_y - 0.14 * s), 0.025 * s, _lit((0.30, 0.20, 0.12), tod))
    for yy, hw in ((-0.10, 0.09), (-0.22, 0.075), (-0.34, 0.055)):
        y0 = base_y + yy * s
        tip = base_y + (yy - 0.14) * s
        _poly(ctx, [(x - hw * s, y0), (x + hw * s, y0), (x, tip)], col, lw=1.5)
        _poly(ctx, [(x, tip), (x + hw * s, y0), (x + 0.3 * hw * s, y0)], dark, outline=False)


def _smoke(ctx, ox, oy, W, H, t, tod):
    """khói hương: làn mờ mềm loang dần lên cao (21/12, báo cáo P19-S08: bản cũ là chồng đĩa trắng đặc)."""
    cool = (0.92, 0.90, 0.94) if tod == "night" else (0.85, 0.85, 0.85)
    # rev 3: vài làn mảnh uốn lượn, tan sớm (bản 2 là một cột tròn mờ to lên đến mái — báo cáo P19 22/12)
    for w in range(3):
        ph = w * 2.1
        n = 10
        for i in range(n):
            p = (t * 0.06 + i / n + w * 0.33) % 1.0
            x = ox + (w - 1) * 0.006 * W + math.sin(p * 7 + ph + t * 0.4) * 0.022 * W * p
            y = oy - p * 0.26 * H
            _glow(ctx, x, y, 0.004 * W + p * 0.014 * W, cool, 0.16 * (1 - p) * min(1.0, p * 8.0))


def _lantern(ctx, x, y, r, tod):
    """đèn lồng giấy đỏ: thân bầu dục có nan, chóp và đế gỗ tối, tua dưới, lòng sáng ấm (bản cũ: đĩa đỏ phẳng)."""
    glow = LANTERN_GLOW[tod]
    rx, ry = 0.85 * r, 1.15 * r
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    g = cairo.RadialGradient(x - 0.2 * rx, y - 0.1 * ry, 0, x, y, ry)
    core = tuple(min(1.0, c + 0.35 * glow) for c in (0.95, 0.45, 0.25))
    g.add_color_stop_rgb(0, *core)
    g.add_color_stop_rgb(1, *_lit(RED, tod) if glow < 0.3 else RED)
    ctx.set_source(g); ctx.fill_preserve()
    ctx.set_line_width(max(1.0, 0.08 * r)); ctx.set_source_rgb(0.12, 0.05, 0.04); ctx.stroke()
    for k in (-0.5, 0.0, 0.5):           # nan tre dọc
        ctx.save(); ctx.translate(x, y); ctx.scale(max(0.05, abs(k)) * rx if k else 1, ry)
        if k:
            ctx.arc(0, 0, 1, -math.pi / 2, math.pi / 2) if k > 0 else ctx.arc_negative(0, 0, 1, -math.pi / 2, math.pi / 2 + math.pi)
        else:
            ctx.move_to(0, -1); ctx.line_to(0, 1)
        ctx.restore()
        ctx.set_line_width(max(0.6, 0.05 * r)); ctx.set_source_rgba(0.35, 0.08, 0.05, 0.6); ctx.stroke()
    for yy, w in ((-ry, 0.55), (ry, 0.45)):   # chóp, đế
        ctx.rectangle(x - w * rx, y + yy - 0.12 * r, 2 * w * rx, 0.24 * r)
        ctx.set_source_rgb(0.14, 0.09, 0.06); ctx.fill()
    ctx.move_to(x, y + ry + 0.1 * r); ctx.line_to(x, y + ry + 0.75 * r)
    ctx.set_line_width(max(0.8, 0.09 * r)); ctx.set_source_rgb(0.75, 0.15, 0.10); ctx.stroke()


def _interior(ctx, x0, x1, top, base, tod, center):
    """Bàn thờ, nến và (ở gian giữa) tượng thần bóng mờ."""
    cxb = (x0 + x1) / 2
    _block(ctx, x0 + 0.006 * (x1 - x0), base - 0.045 * (base - top) * 0 - 0.035 * 0.7 * 0 - 0.040 * 1.0 * 0 - 0.0,
           x1 - 0.006 * (x1 - x0), base - 0.012 * 0, (0.34, 0.22, 0.12), tod, lw=1.0) if False else None
    ty = base - 0.05 * 0.7 * 0 - 0.035 * 1.0
    _block(ctx, x0 + 0.1 * (x1 - x0), ty, x1 - 0.1 * (x1 - x0), ty + 0.02 * 1.0, (0.40, 0.26, 0.14), tod, lw=1.0)
    for dx in (-0.25, 0.25):
        nx = cxb + dx * (x1 - x0)
        _seg(ctx, (nx, ty), (nx, ty - 0.02), 2.2, _lit((0.90, 0.85, 0.70), tod), outline=False)
        _glow(ctx, nx, ty - 0.024, 0.02, (1.0, 0.70, 0.30), 0.35 + 0.4 * LANTERN_GLOW[tod])
    if center:
        _poly(ctx, [(cxb - 0.06 * (x1 - x0), ty), (cxb + 0.06 * (x1 - x0), ty),
                    (cxb + 0.04 * (x1 - x0), ty - 0.08), (cxb - 0.04 * (x1 - x0), ty - 0.08)],
              (0.08, 0.05, 0.04), outline=False)
        _circle(ctx, cxb, ty - 0.10, 0.02 * (x1 - x0) + 0.01, (0.10, 0.07, 0.05), outline=False)


def _temple(ctx, W, H, t, tod):
    cx, base = 0.5 * W, 0.70 * H
    hw = 0.30 * W
    eY, rT = 0.52 * H, 0.30 * H
    lE, rE = cx - hw - 0.12 * W, cx + hw + 0.12 * W
    dx = SHADOW[tod] * 0.3 * H
    # cây hai bên (bóng đổ đã vẽ trong _pine)
    for x, s in ((0.06, 0.9), (0.94, 0.9), (0.14, 0.6), (0.86, 0.6)):
        _pine(ctx, x * W, 0.74 * H, s * H, tod)
    # bóng đổ của đền và bệ trên mặt sân
    _alpha_poly(ctx, [(cx - hw, base), (cx + hw, base), (cx + hw + dx * 1.6, base + 0.05 * H),
                      (cx - hw + dx * 1.6, base + 0.05 * H)], (0.04, 0.03, 0.05), 0.45 if tod != "night" else 0.25)
    # bệ đá và bậc thềm
    _block(ctx, cx - hw - 0.05 * W, base - 0.03 * H, cx + hw + 0.05 * W, base + 0.02 * H, (0.55, 0.52, 0.48), tod)
    for i in range(3):
        y = base + 0.02 * H + i * 0.01 * H
        _block(ctx, cx - 0.14 * W - i * 0.02 * W, y - 0.01 * H, cx + 0.14 * W + i * 0.02 * W, y,
               (0.60, 0.56, 0.50), tod, lw=1.2)
    # tường
    _block(ctx, cx - hw, eY, cx + hw, base - 0.03 * H, (0.78, 0.62, 0.40), tod, lw=2)
    # ba gian cửa: nội thất + đèn
    for i, ox in enumerate((-0.12, 0.0, 0.12)):
        x0, x1 = cx + (ox - 0.035) * W, cx + (ox + 0.035) * W
        _poly(ctx, [(x0, 0.58 * H), (x1, 0.58 * H), (x1, base - 0.03 * H), (x0, base - 0.03 * H)], (0.10, 0.06, 0.05))
        _glow(ctx, (x0 + x1) / 2, 0.66 * H, 0.05 * W, (1.0, 0.62, 0.25), 0.6 * (0.25 + 0.35 * LANTERN_GLOW[tod]))
        _interior(ctx, x0, x1, 0.58 * H, base - 0.03 * H, tod, center=(i == 1))
    # cột đỏ
    for ox in (-0.19, -0.065, 0.065, 0.19):
        x0 = cx + (ox - 0.011) * W
        _block(ctx, x0, eY, x0 + 0.022 * W, base - 0.03 * H, RED, tod, lw=1.5)
    # mái hai đầu cong
    roof = [(lE - 0.04 * W, eY - 0.06 * H), (cx - 0.28 * W, rT + 0.04 * H), (cx - 0.08 * W, rT),
            (cx + 0.08 * W, rT), (cx + 0.28 * W, rT + 0.04 * H), (rE + 0.04 * W, eY - 0.06 * H),
            (rE, eY + 0.01 * H), (lE, eY + 0.01 * H)]
    _poly(ctx, roof, _lit((0.22, 0.20, 0.26), tod), lw=2.5)
    _alpha_poly(ctx, [(cx - 0.28 * W, rT + 0.04 * H), (cx + 0.28 * W, rT + 0.04 * H),
                      (cx + 0.28 * W, rT + 0.10 * H), (cx - 0.28 * W, rT + 0.10 * H)], (1.0, 0.9, 0.7),
                0.10 if tod != "night" else 0.05)
    _seg(ctx, (lE, eY), (rE, eY), 4, _lit((0.45, 0.35, 0.20), tod))
    _seg(ctx, (cx - 0.08 * W, rT + 0.01 * H), (cx + 0.08 * W, rT + 0.01 * H), 5, _lit(GOLD, tod))
    # đầu đao cong vút ở hai đầu bờ nóc (bản cũ: đĩa vàng tròn, đêm tối lại thành "trăng đen" cạnh trăng khuyết)
    for sgn in (-1, 1):
        x, y = cx + sgn * 0.28 * W, rT + 0.04 * H
        ctx.move_to(x - sgn * 0.010 * W, y + 0.006 * H)
        ctx.curve_to(x + sgn * 0.006 * W, y + 0.004 * H, x + sgn * 0.016 * W, y - 0.010 * H, x + sgn * 0.013 * W, y - 0.032 * H)
        ctx.curve_to(x + sgn * 0.008 * W, y - 0.016 * H, x + sgn * 0.001 * W, y - 0.006 * H, x - sgn * 0.010 * W, y - 0.004 * H)
        ctx.close_path()
        _c = _lit((0.22, 0.20, 0.26), tod)
        ctx.set_source_rgb(*_c); ctx.fill_preserve()
        ctx.set_source_rgb(*OUTLINE); ctx.set_line_width(1.5); ctx.stroke()
    # đèn lồng dưới mái
    lamp_pts = []
    for ox in (-0.25, 0.25):
        lx, ly = cx + ox * W, eY + 0.05 * H
        lamp_pts.append((lx, ly))
        _seg(ctx, (lx, eY), (lx, ly - 0.012 * H), 1.5, (0.1, 0.07, 0.05), outline=False)
        _glow(ctx, lx, ly, 0.04 * W, LANTERN_RGB, 0.8 * (0.25 + LANTERN_GLOW[tod]))
        _lantern(ctx, lx, ly, 0.012 * W, tod)
    _seg(ctx, lamp_pts[0], lamp_pts[1], 1.0, (0.1, 0.07, 0.05), outline=False)
    # lư hương đồng giữa sân
    _block(ctx, cx - 0.02 * W, base - 0.07 * H, cx + 0.02 * W, base - 0.03 * H, (0.45, 0.36, 0.18), tod, lw=1.2)
    _glow(ctx, cx, base - 0.08 * H, 0.04 * W, (1.0, 0.5, 0.2), 0.25 * (0.5 + LANTERN_GLOW[tod]))
    _smoke(ctx, cx, base - 0.08 * H, W, H, t, tod)


# ---------------------------------------------------------------- gần
def _near(ctx, W, H, tod, t):
    ground = _lit((0.38, 0.33, 0.28), tod)
    _poly(ctx, [(-W, 0.90 * H), (2 * W, 0.90 * H), (2 * W, H), (-W, H)], ground, outline=False)
    for i in range(6):
        y = 0.90 * H + (i + 0.5) * (H - 0.90 * H) / 6
        _seg(ctx, (-W, y), (2 * W, y + 0.01 * H), 1.2, tuple(c * 0.85 for c in ground), outline=False)
    dx = SHADOW[tod] * 0.25 * H
    for x0, x1 in ((0.0, 0.09 * W), (0.91 * W, W)):
        _alpha_poly(ctx, [(x0, H - 0.02 * H), (x1, H - 0.02 * H), (x1 + dx, H - 0.07 * H), (x0 + dx, H - 0.07 * H)],
                    (0.04, 0.03, 0.05), 0.35)
        _block(ctx, x0, 0.10 * H, x1, H, (0.40, 0.14, 0.10), tod, lw=2.5)
        _block(ctx, x0 - 0.02 * W, 0.08 * H, x1 + 0.02 * W, 0.10 * H, (0.22, 0.18, 0.18), tod, lw=2)
    lx, ly = 0.16 * W, 0.16 * H
    _seg(ctx, (lx, 0.0), (lx, ly - 0.03 * H), 2, (0.1, 0.07, 0.05), outline=False)
    _glow(ctx, lx, ly, 0.065 * W, LANTERN_RGB, 0.8 * (0.3 + 0.4 * LANTERN_GLOW[tod]))
    _lantern(ctx, lx, ly, 0.022 * W, tod)
    for u, s in GRASS:
        x = u * W
        if 0.20 * W < x < 0.80 * W:
            continue
        sz = s * H
        _seg(ctx, (x, H), (x + sz * 0.5, H - sz), 3, _lit((0.12, 0.26, 0.14), tod))


# ---------------------------------------------------------------- điểm vào
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh. layer: sky|far|mid|near|all; cam_x (m) gây thị sai; tod: dawn|morning|noon|dusk|night."""
    if tod not in SKY_TB:
        tod = "morning"
    layers = META["layers"] if layer == "all" else [layer]
    for name in layers:
        ctx.save()
        off = _offset(name, cam_x)
        if name == "sky":
            _sky(ctx, W, H, t, tod)
        elif name == "far":
            _far(ctx, W, H, off, tod)
        elif name == "mid":
            ctx.translate(off, 0)
            _ground(ctx, W, H, tod)
            _temple(ctx, W, H, t, tod)
        elif name == "near":
            ctx.translate(off, 0)
            _near(ctx, W, H, tod, t)
        ctx.restore()
