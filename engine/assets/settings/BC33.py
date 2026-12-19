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

SKY_TB = {  # (màu đỉnh, màu chân trời)
    "dawn": ((0.36, 0.40, 0.60), (0.98, 0.70, 0.50)),
    "morning": ((0.55, 0.76, 0.92), (0.93, 0.92, 0.84)),
    "noon": ((0.36, 0.64, 0.92), (0.80, 0.90, 0.97)),
    "dusk": ((0.26, 0.20, 0.40), (0.94, 0.50, 0.30)),
    "night": ((0.02, 0.03, 0.09), (0.10, 0.11, 0.22)),
}
SUN = {  # vị trí (tỉ lệ khung) và màu nguồn sáng chính; đêm là trăng
    "dawn": (0.08, 0.66, (1.0, 0.78, 0.48)),
    "morning": (0.24, 0.30, (1.0, 0.95, 0.72)),
    "noon": (0.50, 0.10, (1.0, 1.0, 0.92)),
    "dusk": (0.90, 0.62, (1.0, 0.56, 0.30)),
    "night": (0.18, 0.16, (0.92, 0.94, 1.0)),
}
SHADOW = {"dawn": 0.45, "morning": 0.22, "noon": 0.04, "dusk": -0.42, "night": -0.10}
DARK = {"dawn": 0.80, "morning": 0.92, "noon": 1.0, "dusk": 0.78, "night": 0.42}
TINT = {"dawn": (1.0, 0.85, 0.75), "morning": (1.0, 1.0, 1.0), "noon": (1.0, 1.0, 0.98),
        "dusk": (1.0, 0.75, 0.60), "night": (0.45, 0.50, 0.80)}
LANTERN_GLOW = {"dawn": 0.10, "morning": 0.05, "noon": 0.03, "dusk": 0.35, "night": 0.60}
LANTERN_RGB = (1.0, 0.55, 0.2)


def _mk_ridge(seed, n, lo, hi):
    """Đường núi tuần hoàn (làm mượt), tạo một lần khi import, không random toàn cục."""
    r = random.Random(seed)
    v = [r.uniform(lo, hi) for _ in range(n)]
    return [(v[i - 1] + 2 * v[i] + v[(i + 1) % n]) / 4 for i in range(n)]


RIDGE_FAR = _mk_ridge(11, 40, 0.38, 0.52)     # núi xa, sáng
RIDGE_NEAR = _mk_ridge(23, 40, 0.44, 0.60)    # núi gần hơn, tối hơn
RIDGE_TILE = 1.5                              # chiều rộng một đoạn lặp của núi, theo W
_r9 = random.Random(9)
STARS = [(_r9.random(), _r9.random() * 0.5, _r9.random() * TAU, 0.6 + _r9.random() * 1.2) for _ in range(70)]
_r5 = random.Random(5)
CLOUDS = [(_r5.random(), 0.12 + _r5.random() * 0.2, 0.06 + _r5.random() * 0.06) for _ in range(5)]


def _lit(rgb, tod):
    """Áp ánh sáng theo giờ: hệ số sáng và tông màu nguồn sáng."""
    k, tn = DARK[tod], TINT[tod]
    return tuple(min(1.0, c * k * tn[i]) for i, c in enumerate(rgb))


def _shade_dark(rgb):
    return tuple(c * 0.85 for c in rgb)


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
    """-1: nguồn sáng bên trái khung, +1: bên phải. Dùng để đặt mặt sáng/tối của khối."""
    return -1 if SUN[tod][0] < 0.5 else 1


def _block(ctx, x0, y0, x1, y1, rgb, tod, lw=1.5):
    """Khối chữ nhật có mặt sáng (phía nguồn sáng) và mặt tối (phía đối diện)."""
    _poly(ctx, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], _lit(rgb, tod), lw=lw)
    w = x1 - x0
    side = _light_side(tod)
    sx0 = x0 if side < 0 else x1 - 0.22 * w
    _alpha_poly(ctx, [(sx0, y0), (sx0 + 0.22 * w, y0), (sx0 + 0.22 * w, y1), (sx0, y1)],
                (1.0, 0.97, 0.9), 0.14 if tod != "night" else 0.06)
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
    _glow(ctx, cx, cy, 0.20 * H, sc, 0.45)
    _dot(ctx, cx, cy, 0.035 * H, sc, 1.0)
    if tod == "night":  # trăng khuyết: che bớt bằng màu trời
        _dot(ctx, cx + 0.012 * H, cy - 0.006 * H, 0.033 * H, top, 1.0)
    cc = (0.25, 0.27, 0.40) if tod == "night" else mix(bot, (1, 1, 1), 0.6)
    ca = 0.35 if tod == "night" else 0.7
    for x, y, w in CLOUDS:
        base_x = ((x + t * 0.003) % 1.0) * W
        for xx in (base_x - W, base_x, base_x + W):   # wrap để mây không bị cắt ở mép
            ctx.save()
            ctx.translate(xx, y * H)
            ctx.scale(1.0, 0.35)
            ctx.arc(0, 0, w * W, 0, TAU)
            ctx.restore()
            ctx.set_source_rgba(cc[0], cc[1], cc[2], ca)
            ctx.fill()


# ---------------------------------------------------------------- xa (hai lớp núi)
def _ridge_layer(ctx, W, H, off, ridge, rgb, base_y):
    TW = RIDGE_TILE * W
    n = len(ridge)
    base = (off % TW) - TW
    k = 0
    while base + k * TW < W + TW:
        x0 = base + k * TW
        pts = [(x0 + i * TW / n, base_y * H + H * ridge[i] * 0.5) for i in range(n)]
        pts.append((x0 + TW, base_y * H + H * ridge[0] * 0.5))
        pts += [(x0 + TW, H), (x0, H)]
        _poly(ctx, pts, rgb, outline=False)
        k += 1


def _far(ctx, W, H, off, tod):
    _, bot = SKY_TB[tod]
    _ridge_layer(ctx, W, H, off, RIDGE_FAR, _lit(mix(bot, (0.22, 0.25, 0.38), 0.55), tod), 0.20)
    _ridge_layer(ctx, W, H, off * 1.4, RIDGE_NEAR, _lit(mix(bot, (0.10, 0.14, 0.20), 0.70), tod), 0.36)


# ---------------------------------------------------------------- giữa: cây & đền
def _pine(ctx, x, base_y, s, tod):
    """Cây thông dạng ba tầng tán, có mặt sáng và bóng đổ."""
    col = _lit((0.16, 0.32, 0.20), tod)
    dark = _lit((0.10, 0.20, 0.14), tod)
    _seg(ctx, (x, base_y), (x, base_y - 0.10 * s), 0.02 * s, _lit((0.30, 0.20, 0.12), tod))
    for i, (yy, hw) in enumerate(((-0.10, 0.09), (-0.22, 0.075), (-0.34, 0.055))):
        y0 = base_y + yy * s
        tip = base_y + (yy - 0.14) * s
        _poly(ctx, [(x - hw * s, y0), (x + hw * s, y0), (x, tip)], col, lw=1.5)
        _poly(ctx, [(x, tip), (x + hw * s, y0), (x + 0.3 * hw * s, y0)], dark, outline=False)


def _tree(ctx, x, base_y, s, tod):
    _pine(ctx, x, base_y, s, tod)


def _smoke(ctx, ox, oy, W, H, t, tod):
    cool = (0.92, 0.90, 0.94) if tod == "night" else (0.85, 0.85, 0.85)
    n = 16
    for i in range(n):
        p = (t * 0.09 + i / n) % 1.0
        x = ox + math.sin(p * 6 + i) * 0.02 * W * (0.5 + p)
        y = oy - p * 0.42 * H
        _dot(ctx, x, y, 0.008 * W + p * 0.05 * W, cool, 0.30 * (1 - p) + 0.02)


def _steps(ctx, cx, base, hw, tod):
    """Ba bậc thềm đá lùi dần về phía trước đền."""
    for i in range(3):
        y = base - 0.03 * H_REF + i * 0.012 * H_REF
        _block(ctx, cx - hw - (3 - i) * 0.02 * H_REF * 3, y, cx + hw + (3 - i) * 0.02 * H_REF * 3,
               y + 0.012 * H_REF, (0.62, 0.58, 0.52), tod, lw=1.2)


H_REF = 720.0  # tham chiếu cho kích thước nhỏ; các hàm dùng H thực qua tham số khi cần


def _temple(ctx, W, H, t, tod):
    cx, base = 0.5 * W, 0.70 * H
    hw = 0.30 * W
    eY, rT = 0.52 * H, 0.30 * H
    lE, rE = cx - hw - 0.12 * W, cx + hw + 0.12 * W
    dx = SHADOW[tod] * 0.3 * H
    side = _light_side(tod)
    # cây hai bên
    _tree(ctx, 0.06 * W, 0.74 * H, 0.9 * H, tod)
    _tree(ctx, 0.94 * W, 0.74 * H, 0.9 * H, tod)
    _tree(ctx, 0.14 * W, 0.74 * H, 0.6 * H, tod)
    _tree(ctx, 0.86 * W, 0.74 * H, 0.6 * H, tod)
    # bóng đổ của đền trên đất
    _alpha_poly(ctx, [(cx - hw, base), (cx + hw, base), (cx + hw + dx, base + 0.03 * H),
                      (cx - hw + dx, base + 0.03 * H)], (0.05, 0.04, 0.06), 0.3 if tod != "night" else 0.15)
    # bệ đá và bậc thềm
    _block(ctx, cx - hw - 0.05 * W, base - 0.03 * H, cx + hw + 0.05 * W, base + 0.02 * H, (0.55, 0.52, 0.48), tod)
    for i in range(3):
        y = base + 0.02 * H + i * 0.01 * H
        _block(ctx, cx - 0.14 * W - i * 0.02 * W, y - 0.01 * H, cx + 0.14 * W + i * 0.02 * W, y,
               (0.60, 0.56, 0.50), tod, lw=1.2)
    # tường
    _block(ctx, cx - hw, eY, cx + hw, base - 0.03 * H, (0.78, 0.62, 0.40), tod, lw=2)
    # cửa, ánh đèn trong đền
    for ox in (-0.12, 0.0, 0.12):
        x0, x1 = cx + (ox - 0.035) * W, cx + (ox + 0.035) * W
        _poly(ctx, [(x0, 0.58 * H), (x1, 0.58 * H), (x1, base - 0.03 * H), (x0, base - 0.03 * H)], (0.10, 0.06, 0.05))
        _glow(ctx, (x0 + x1) / 2, 0.66 * H, 0.09 * W, (1.0, 0.62, 0.25), 0.25 + 0.35 * LANTERN_GLOW[tod])
    # cột đỏ (có mặt sáng/tối)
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
                0.10 if tod != "night" else 0.04)
    _seg(ctx, (lE, eY), (rE, eY), 4, _lit((0.45, 0.35, 0.20), tod))
    _seg(ctx, (cx - 0.08 * W, rT + 0.01 * H), (cx + 0.08 * W, rT + 0.01 * H), 5, _lit(GOLD, tod))
    for sgn in (-1, 1):   # đầu đao, bờm bạc
        _circle(ctx, cx + sgn * 0.28 * W, rT + 0.04 * H, 0.012 * W, _lit(GOLD, tod), lw=1.5)
    # đèn lồng dưới mái, nối bằng dây
    lamp_pts = []
    for ox in (-0.25, 0.25):
        lx, ly = cx + ox * W, eY + 0.05 * H
        lamp_pts.append((lx, ly))
        _seg(ctx, (lx, eY), (lx, ly - 0.012 * H), 1.5, (0.1, 0.07, 0.05), outline=False)
        _glow(ctx, lx, ly, 0.06 * W, LANTERN_RGB, LANTERN_GLOW[tod])
        _circle(ctx, lx, ly, 0.012 * W, _lit(RED, tod) if tod != "night" else RED, lw=1.5)
    _seg(ctx, lamp_pts[0], lamp_pts[1], 1.0, (0.1, 0.07, 0.05), outline=False)
    # lư hương đồng giữa bệ
    _block(ctx, cx - 0.02 * W, base - 0.07 * H, cx + 0.02 * W, base - 0.03 * H, (0.45, 0.36, 0.18), tod, lw=1.2)
    _glow(ctx, cx, base - 0.08 * H, 0.04 * W, (1.0, 0.5, 0.2), 0.25 * (0.5 + LANTERN_GLOW[tod]))
    _smoke(ctx, cx, base - 0.08 * H, W, H, t, tod)


# ---------------------------------------------------------------- gần
def _near(ctx, W, H, tod, t):
    # nền đá từ 90% chiều cao, kéo dài ngoài khung để không lộ mép khi thị sai
    ground = _lit((0.38, 0.33, 0.28), tod)
    _poly(ctx, [(-W, 0.90 * H), (2 * W, 0.90 * H), (2 * W, H), (-W, H)], ground, outline=False)
    for i in range(6):
        y = 0.90 * H + (i + 0.5) * (H - 0.90 * H) / 6
        _seg(ctx, (-W, y), (2 * W, y + 0.01 * H), 1.2, _shade_dark(ground), outline=False)
    # cột biên trái/phải + bóng đổ trên nền
    dx = SHADOW[tod] * 0.25 * H
    for x0, x1 in ((0.0, 0.09 * W), (0.91 * W, W)):
        _alpha_poly(ctx, [(x0, H - 0.02 * H), (x1, H - 0.02 * H), (x1 + dx, H - 0.07 * H), (x0 + dx, H - 0.07 * H)],
                    (0.04, 0.03, 0.05), 0.35)
        _block(ctx, x0, 0.10 * H, x1, H, (0.40, 0.14, 0.10), tod, lw=2.5)
        _block(ctx, x0 - 0.02 * W, 0.08 * H, x1 + 0.02 * W, 0.10 * H, (0.22, 0.18, 0.18), tod, lw=2)
    # đèn treo góc trên trái
    lx, ly = 0.16 * W, 0.16 * H
    _seg(ctx, (lx, 0.0), (lx, ly - 0.03 * H), 2, (0.1, 0.07, 0.05), outline=False)
    _glow(ctx, lx, ly, 0.12 * W, LANTERN_RGB, 0.3 + 0.4 * LANTERN_GLOW[tod])
    _circle(ctx, lx, ly, 0.022 * W, RED, lw=2)
    # cỏ lướt biên dưới, chỉ ở hai mép
    r = random.Random(77)
    for _ in range(14):
        x = r.random() * W
        s = 0.02 * H + r.random() * 0.02 * H
        if 0.20 * W < x < 0.80 * W:
            continue
        _seg(ctx, (x, H), (x + s * 0.5, H - s), 3, _lit((0.12, 0.26, 0.14), tod))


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
            _temple(ctx, W, H, t, tod)
        elif name == "near":
            ctx.translate(off, 0)
            _near(ctx, W, H, tod, t)
        ctx.restore()
