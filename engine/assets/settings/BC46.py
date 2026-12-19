# -*- coding: utf-8 -*-
"""BC46 · Chiêu Lăng (bản 2): bối cảnh lăng mộ cắt giấy 2D, 4 lớp thị sai (sky/far/mid/near).

Ánh sáng: một nguồn chính theo tod (sun_xy quyết định hướng sáng và độ dài bóng).
Lớp near để trống vùng giữa 40–90% chiều cao. Chỉ dùng cairo, math, random.Random(seed) cố định.
Tối ưu: mọi phần tử lặp theo wrap chỉ vẽ khi nằm trong khung (cull), giảm số nét vẽ."""
import math
import random

import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

TAU = math.tau
META = {"id": "BC46", "ten": "Chiêu Lăng", "layers": ["sky", "far", "mid", "near"]}
PX_PER_M = 14.0
PARALLAX = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}
_RNG = random.Random(4611)

GREY = (0.52, 0.52, 0.54)
STONE = (0.74, 0.72, 0.67)
STONE_D = (0.56, 0.54, 0.50)
GRASS = (0.34, 0.42, 0.27)
GRASS_D = (0.20, 0.26, 0.18)
BARK = (0.26, 0.19, 0.13)
CANOPY = (0.20, 0.30, 0.21)
CANOPY_L = (0.34, 0.46, 0.30)
ROOF = (0.22, 0.20, 0.19)
SHADOW = (0.05, 0.04, 0.03)

# ---- dữ liệu cố định (tạo một lần khi nạp module)
_CLOUDS = [(_RNG.random(), _RNG.uniform(0.04, 0.26), _RNG.uniform(0.12, 0.22),
            _RNG.uniform(0.03, 0.06), _RNG.uniform(0.5, 0.9), _RNG.uniform(0.004, 0.012))
           for _ in range(10)]
_STARS = [(_RNG.random(), _RNG.uniform(0.02, 0.42), _RNG.uniform(0.6, 1.4)) for _ in range(50)]
_LEAVES = [(_RNG.random(), _RNG.random(), _RNG.uniform(0.3, 0.7)) for _ in range(7)]
_TUFTS = [(i / 48.0 + _RNG.uniform(-0.005, 0.005), _RNG.uniform(0.5, 1.0)) for i in range(48)]
_FAR_COMPS = [(1, 0.055, 0.3), (2, 0.03, 1.7), (5, 0.014, 0.4), (9, 0.006, 2.2)]
STATUES_L = [(0.14, "gate"), (0.24, "lion"), (0.33, "civil")]
STATUES_R = [(0.67, "military"), (0.76, "horse"), (0.86, "elephant"), (0.94, "stele")]
SHADOW_DIM = {"civil": (30, 150), "military": (30, 150), "gate": (170, 190), "stele": (40, 110),
              "lion": (90, 50), "elephant": (120, 85), "horse": (110, 100)}

TOD = {
    "dawn": dict(top=(0.36, 0.42, 0.56), bot=(0.88, 0.72, 0.62), sun=(1.0, 0.70, 0.45),
                 sun_xy=(0.10, 0.66), sun_a=0.35, light=0.82, tint=(1.0, 0.86, 0.76),
                 skew=1.6, len=1.0, shadow_a=0.42, moon=0.0, cloud=0.8),
    "morning": dict(top=(0.46, 0.56, 0.66), bot=(0.80, 0.82, 0.78), sun=(1.0, 0.95, 0.82),
                    sun_xy=(0.22, 0.22), sun_a=0.30, light=0.95, tint=(1.0, 0.98, 0.92),
                    skew=0.7, len=1.0, shadow_a=0.42, moon=0.0, cloud=0.9),
    "noon": dict(top=(0.52, 0.62, 0.72), bot=(0.84, 0.86, 0.82), sun=(1.0, 0.98, 0.90),
                 sun_xy=(0.48, 0.06), sun_a=0.25, light=1.05, tint=(1.0, 1.0, 0.97),
                 skew=0.12, len=1.0, shadow_a=0.50, moon=0.0, cloud=1.0),
    "dusk": dict(top=(0.30, 0.28, 0.40), bot=(0.72, 0.44, 0.36), sun=(1.0, 0.50, 0.30),
                 sun_xy=(0.90, 0.66), sun_a=0.35, light=0.72, tint=(1.0, 0.78, 0.66),
                 skew=-1.4, len=1.0, shadow_a=0.42, moon=0.0, cloud=0.9),
    "night": dict(top=(0.05, 0.06, 0.10), bot=(0.14, 0.15, 0.20), sun=(0.6, 0.7, 0.9),
                  sun_xy=(0.80, 0.16), sun_a=0.0, light=0.38, tint=(0.7, 0.78, 1.0),
                  skew=0.3, len=1.0, shadow_a=0.20, moon=1.0, cloud=0.5),
}


# ---------------------------------------------------------------- tiện ích
def _tone(c, P, k=0.22):
    g = mix(c, GREY, k)
    return shade(mix(g, P["tint"], 0.12), P["light"])


def _fillc(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ellipse(ctx, cx, cy, rx, ry):
    ctx.new_path()
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()


def _ellipse_shape(ctx, cx, cy, rx, ry, rgb, lw=1.6):
    _ellipse(ctx, cx, cy, rx, ry)
    _fillc(ctx, rgb)
    ctx.fill_preserve()
    ctx.set_line_width(lw)
    _fillc(ctx, OUTLINE)
    ctx.stroke()


def _apoly(ctx, pts, rgb, a=1.0):
    """Đa giác mờ không viền (bóng, sương)."""
    ctx.new_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _fillc(ctx, rgb, a)
    ctx.fill()


def _visible(x, W, pad):
    return -pad <= x <= W + pad


def _wrap_copies(x, W, pad):
    """Các bản sao theo chiều ngang nằm trong khung (cull trước khi vẽ)."""
    return [x + off for off in (-W, 0, W) if _visible(x + off, W, pad)]


def _solid(ctx, cx, y0, y1, hw, P, col=STONE):
    """Khối đá: mặt sáng bên trái, mặt tối bên phải, viền sáng nhỏ ở mép trên (rim)."""
    lit = _tone(col, P)
    _poly(ctx, [(cx - hw, y0), (cx + hw, y0), (cx + hw, y1), (cx - hw, y1)], lit, lw=1.6)
    _poly(ctx, [(cx + 0.2 * hw, y0), (cx + hw, y0), (cx + hw, y1), (cx + 0.2 * hw, y1)],
          shade(lit, 0.72), outline=False)
    _seg(ctx, (cx - hw * 0.8, y0 + 2), (cx + hw * 0.5, y0 + 2), 1.2, _tone(col, P, 0.0), outline=False)


def _contact(ctx, x, y, w, P):
    """Bóng tiếp xúc đậm dưới chân vật: giữ vật khỏi cảm giác lơ lửng."""
    _ellipse(ctx, x, y + 1, w * 0.55, 3.5 * P["light"] + 1.5)
    _fillc(ctx, SHADOW, 0.55 * P["shadow_a"] + 0.2)
    ctx.fill()


def _cast(ctx, x, y, w, h, P):
    """Bóng đổ trên đất: lệch theo hướng nguồn sáng, đậm hơn để đọc rõ."""
    k = P["skew"] * P["len"]
    dx = k * h
    pts = [(x - w / 2, y), (x + w / 2, y), (x + w / 2 + dx, y + 0.05 * h), (x - w / 2 + dx, y + 0.05 * h)]
    _apoly(ctx, pts, SHADOW, min(0.7, P["shadow_a"] * 1.4))


# ---------------------------------------------------------------- trời
def _sky(ctx, W, H, P, dx, t):
    gr = cairo.LinearGradient(0, 0, 0, H)
    gr.add_color_stop_rgb(0, *P["top"])
    gr.add_color_stop_rgb(0.8, *P["bot"])
    gr.add_color_stop_rgb(1, *P["bot"])
    ctx.set_source(gr)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()
    sx, sy = P["sun_xy"][0] * W, P["sun_xy"][1] * H
    if P["moon"] > 0:
        for fx, fy, r in _STARS:
            ctx.arc(fx * W, fy * H, r, 0, TAU)
            _fillc(ctx, (0.9, 0.92, 1.0), 0.7)
            ctx.fill()
        ctx.arc(sx, sy, 0.035 * H, 0, TAU)
        _fillc(ctx, (0.92, 0.93, 0.98), 0.95)
        ctx.fill()
    if P["sun_a"] > 0:
        rg = cairo.RadialGradient(sx, sy, 0, sx, sy, 0.5 * H)
        c = P["sun"]
        rg.add_color_stop_rgba(0, c[0], c[1], c[2], P["sun_a"])
        rg.add_color_stop_rgba(1, c[0], c[1], c[2], 0.0)
        ctx.set_source(rg)
        ctx.rectangle(0, 0, W, H)
        ctx.fill()
    cloud_col = mix(P["bot"], (0.42, 0.44, 0.46), 0.55)
    for xf, yf, rx, ry, a, sp in _CLOUDS:
        x = ((xf + t * sp) % 1.0) * W
        for xx in _wrap_copies(x, W, rx * W):
            _ellipse(ctx, xx, yf * H, rx * W, ry * H)
            _fillc(ctx, cloud_col, a * P["cloud"])
            ctx.fill()


# ---------------------------------------------------------------- núi xa
def _per(u):
    return sum(a * math.sin(TAU * k * u + ph) for k, a, ph in _FAR_COMPS)


def _far(ctx, W, H, P, dx, t):
    n = 60
    pts = [(-W + dx + 3.0 * W * i / n, H * (0.50 + _per(-1.0 + 3.0 * i / n))) for i in range(n + 1)]
    pts += [(2 * W + dx, H), (-W + dx, H)]
    col = _tone(mix(P["bot"], (0.36, 0.42, 0.44), 0.5), P, 0.15)
    _poly(ctx, pts, col, outline=False)
    gr = cairo.LinearGradient(0, 0.46 * H, 0, 0.72 * H)
    b = P["bot"]
    gr.add_color_stop_rgba(0, b[0], b[1], b[2], 0.0)
    gr.add_color_stop_rgba(0.5, b[0], b[1], b[2], 0.55)
    gr.add_color_stop_rgba(1, b[0], b[1], b[2], 0.0)
    ctx.set_source(gr)
    ctx.rectangle(0, 0.46 * H, W, 0.26 * H)
    ctx.fill()


# ---------------------------------------------------------------- cây tiền cảnh giữa
def _cypress(ctx, x, y, h, P):
    """Bách: thân thon, tán nhọn gồm nhiều lớp lá có mặt sáng (trái) và mặt tối (phải)."""
    _seg(ctx, (x, y), (x, y - h * 0.2), 5, BARK)
    base = _tone(CANOPY, P)
    _poly(ctx, [(x - 0.13 * h, y - 0.12 * h), (x + 0.13 * h, y - 0.12 * h),
                (x + 0.06 * h, y - 0.55 * h), (x, y - h), (x - 0.06 * h, y - 0.55 * h)], base, lw=1.5)
    _poly(ctx, [(x + 0.02 * h, y - 0.12 * h), (x + 0.13 * h, y - 0.12 * h), (x + 0.06 * h, y - 0.55 * h),
                (x, y - h), (x + 0.02 * h, y - 0.55 * h)], shade(base, 0.68), outline=False)
    for fy in (0.35, 0.6, 0.8):
        _seg(ctx, (x - 0.1 * h, y - fy * h), (x + 0.1 * h, y - fy * h - 0.04 * h), 1.2, shade(base, 0.5), outline=False)


# ---------------------------------------------------------------- đạo cụ, tượng
def _guan(ctx, x, y, s, P, mil):
    """Tượng quan văn/võ: thân áo dài, tay buông hốt (quan văn) hoặc tay cầm giáo (võ)."""
    _solid(ctx, x, y - 8 * s, y, 14 * s, P, STONE)
    _poly(ctx, [(x - 11 * s, y - 92 * s), (x + 11 * s, y - 92 * s), (x + 14 * s, y - 8 * s), (x - 14 * s, y - 8 * s)],
          _tone(STONE, P), lw=1.5)
    _poly(ctx, [(x + 2 * s, y - 92 * s), (x + 11 * s, y - 92 * s), (x + 14 * s, y - 8 * s), (x + 2 * s, y - 8 * s)],
          shade(_tone(STONE, P), 0.72), outline=False)
    _seg(ctx, (x - 10 * s, y - 86 * s), (x - 18 * s, y - 58 * s), 5 * s, _tone(STONE, P))
    if mil:
        _seg(ctx, (x + 10 * s, y - 86 * s), (x + 22 * s, y - 60 * s), 5 * s, _tone(STONE, P, 0.12))
        _seg(ctx, (x + 22 * s, y - 60 * s), (x + 22 * s, y - 150 * s), 2.2 * s, (0.30, 0.22, 0.14))
        _poly(ctx, [(x + 19 * s, y - 150 * s), (x + 25 * s, y - 150 * s), (x + 22 * s, y - 162 * s)], (0.75, 0.75, 0.78), lw=1)
    else:
        _poly(ctx, [(x + 10 * s, y - 86 * s), (x + 16 * s, y - 86 * s), (x + 8 * s, y - 62 * s), (x + 4 * s, y - 64 * s)],
              (0.82, 0.78, 0.66), lw=1)
    _circle(ctx, x, y - 104 * s, 10 * s, _tone(STONE, P, 0.15))
    for dx in (-3.5, 3.5):
        _circle(ctx, x + dx * s, y - 105 * s, 1.2 * s, OUTLINE, outline=False)
    hat = _tone(ROOF, P)
    if mil:
        _poly(ctx, [(x - 12 * s, y - 110 * s), (x + 12 * s, y - 110 * s), (x + 7 * s, y - 122 * s),
                    (x - 7 * s, y - 122 * s)], hat)
        _seg(ctx, (x, y - 122 * s), (x - 5 * s, y - 140 * s), 3 * s, _tone((0.55, 0.12, 0.10), P))
    else:
        _poly(ctx, [(x - 14 * s, y - 110 * s), (x + 14 * s, y - 110 * s), (x + 8 * s, y - 122 * s),
                    (x - 8 * s, y - 122 * s)], hat)
        _seg(ctx, (x - 14 * s, y - 110 * s), (x - 22 * s, y - 116 * s), 2 * s, hat)
        _seg(ctx, (x + 14 * s, y - 110 * s), (x + 22 * s, y - 116 * s), 2 * s, hat)


def _gate(ctx, x, y, s, P):
    """Cổng đền: hai trụ đá, mái hai tầng, bậu cửa tối bên trong."""
    _solid(ctx, x - 52 * s, y - 150 * s, y, 8 * s, P)
    _solid(ctx, x + 52 * s, y - 150 * s, y, 8 * s, P)
    rc = _tone(ROOF, P)
    _poly(ctx, [(x - 85 * s, y - 165 * s), (x - 40 * s, y - 182 * s), (x + 40 * s, y - 182 * s),
                (x + 85 * s, y - 165 * s), (x + 70 * s, y - 152 * s), (x - 70 * s, y - 152 * s)], rc)
    _poly(ctx, [(x - 60 * s, y - 152 * s), (x + 60 * s, y - 152 * s), (x + 52 * s, y - 140 * s), (x - 52 * s, y - 140 * s)],
          shade(rc, 0.85), lw=1.2)
    _apoly(ctx, [(x - 30 * s, y - 110 * s), (x + 30 * s, y - 110 * s), (x + 30 * s, y), (x - 30 * s, y)],
           (0.08, 0.07, 0.06), 0.85)


def _urn(ctx, x, y, s, P):
    """Lư hương đá với khói mảnh."""
    st = _tone(STONE, P, 0.25)
    _ellipse_shape(ctx, x, y - 14 * s, 14 * s, 7 * s, st)
    _solid(ctx, x, y - 26 * s, y - 14 * s, 7 * s, P, STONE)
    _seg(ctx, (x, y - 26 * s), (x, y - 36 * s), 3 * s, _tone(STONE, P, 0.1))
    for k in range(3):
        _circle(ctx, x + (k - 1) * 3 * s, y - 40 * s - k * 5 * s, 3 * s, _tone((0.8, 0.8, 0.82), P), outline=False)


def _stele(ctx, x, y, s, P):
    """Bia rùa: đế rùa (ellipse + đầu rùa), thân bia có khắc chữ (vạch ngang)."""
    st = _tone(STONE, P, 0.2)
    _ellipse_shape(ctx, x, y - 8 * s, 38 * s, 11 * s, st)
    _circle(ctx, x + 40 * s, y - 10 * s, 6 * s, st)
    _solid(ctx, x, y - 100 * s, y - 12 * s, 16 * s, P)
    _circle(ctx, x, y - 100 * s, 16 * s, _tone(STONE, P))
    for k in range(4):
        yy = y - (75 - k * 14) * s
        _seg(ctx, (x - 8 * s, yy), (x + 8 * s, yy), 2 * s, _tone(STONE, P, 0.5), outline=False)


def _lion(ctx, x, y, s, P):
    body = _tone(STONE, P)
    _poly(ctx, [(x - 44 * s, y), (x + 40 * s, y), (x + 42 * s, y - 40 * s), (x - 38 * s, y - 44 * s)], body)
    _circle(ctx, x + 32 * s, y - 60 * s, 27 * s, _tone(STONE, P, 0.3))
    _circle(ctx, x + 32 * s, y - 60 * s, 19 * s, body)
    _circle(ctx, x + 38 * s, y - 62 * s, 1.5 * s, OUTLINE, outline=False)
    _circle(ctx, x + 14 * s, y - 6 * s, 5 * s, _tone(STONE, P, 0.3))  # quả cầu dưới chân


def _beast(ctx, x, y, s, P, kind):
    st = _tone(STONE, P)
    dk = shade(st, 0.7)
    if kind == "elephant":
        for ox in (-36, -18, 18, 36):
            _poly(ctx, [(x + (ox - 5) * s, y - 30 * s), (x + (ox + 5) * s, y - 30 * s),
                        (x + (ox + 5) * s, y), (x + (ox - 5) * s, y)], dk, outline=False)
        _ellipse_shape(ctx, x, y - 48 * s, 52 * s, 30 * s, st)
        _poly(ctx, [(x - 46 * s, y - 70 * s), (x + 46 * s, y - 70 * s), (x + 40 * s, y - 56 * s),
                    (x - 40 * s, y - 56 * s)], _tone((0.7, 0.3, 0.25), P, 0.2), lw=1.2)  # vải phủ lưng
        _ellipse_shape(ctx, x + 46 * s, y - 70 * s, 26 * s, 24 * s, st)
        _seg(ctx, (x + 60 * s, y - 62 * s), (x + 74 * s, y - 20 * s), 10 * s, st)
    else:
        _seg(ctx, (x - 50 * s, y - 66 * s), (x - 66 * s, y - 40 * s), 6 * s, dk)
        for ox in (-30, -18, 18, 30):
            _seg(ctx, (x + ox * s, y - 44 * s), (x + (ox + (-4 if ox < 0 else 4)) * s, y), 7 * s, dk)
        _seg(ctx, (x + 38 * s, y - 70 * s), (x + 56 * s, y - 104 * s), 16 * s, st)
        _seg(ctx, (x - 20 * s, y - 80 * s), (x + 30 * s, y - 84 * s), 2 * s, (0.3, 0.22, 0.14), outline=False)  # dây cương
        _ellipse_shape(ctx, x, y - 62 * s, 50 * s, 24 * s, st)
        _ellipse_shape(ctx, x + 62 * s, y - 108 * s, 14 * s, 10 * s, st)


def _statue(ctx, x, y, s, kind, P):
    w, h = SHADOW_DIM[kind]
    _cast(ctx, x, y, w * s, h * s, P)
    _contact(ctx, x, y, w * s, P)
    if kind == "gate":
        _gate(ctx, x, y, s, P)
    elif kind == "stele":
        _stele(ctx, x, y, s, P)
    elif kind == "lion":
        _lion(ctx, x, y, s, P)
    elif kind in ("elephant", "horse"):
        _beast(ctx, x, y, s, P, kind)
    else:
        _guan(ctx, x, y, s, P, kind == "military")


def _mid(ctx, W, H, P, dx, t):
    s = H / 540.0
    gy = 0.70 * H
    _poly(ctx, [(-W + dx, gy), (2 * W + dx, gy), (2 * W + dx, H), (-W + dx, H)], _tone(GRASS, P), outline=False)
    # ụ mộ: vòm đất; mặt sáng bên trái, mặt tối bên phải theo đường cong
    cx, rx, ry = 0.5 * W + dx, 0.24 * W, 0.30 * H
    arc = [(cx - rx * math.cos(k * math.pi / 36), gy - ry * math.sin(k * math.pi / 36)) for k in range(37)]
    _poly(ctx, arc, _tone(mix(GRASS, (0.5, 0.6, 0.4), 0.3), P))
    ctx.save()
    ctx.new_path()
    ctx.move_to(*arc[0])
    for p in arc[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.clip()
    _apoly(ctx, [(cx + 0.05 * rx, 0), (cx + rx * 2, 0), (cx + rx * 2, H), (cx + 0.05 * rx, H)], (0.08, 0.08, 0.07), 0.38)
    ctx.restore()
    # bậc đất trên ụ (ba vòng, mỗi vòng viền bóng nhẹ)
    for k in (0.42, 0.62, 0.8):
        prev = None
        for j in range(19):
            a = j * math.pi / 18
            q = (cx - rx * k * math.cos(a), gy - ry * k * math.sin(a))
            if prev:
                _seg(ctx, prev, q, 2 * s, _tone(GRASS_D, P), outline=False)
            prev = q
    # cửa mộ đá nhỏ ở chân ụ
    _solid(ctx, cx, gy - 40 * s, gy, 10 * s, P, STONE_D)
    for xf in (0.22, 0.78):
        _cypress(ctx, xf * W + dx, gy + 0.01 * H, 230 * s, P)
    for xf, kind in STATUES_L + STATUES_R:
        x = xf * W + dx
        for xx in _wrap_copies(x, W, 200 * s):
            _statue(ctx, xx, gy + 0.02 * H, s, kind, P)
    _urn(ctx, 0.5 * W + dx - 0.07 * W, gy + 0.03 * H, s, P)


# ---------------------------------------------------------------- tiền cảnh (near)
def _near_tree(ctx, x, H, s, P):
    """Cây viền: thân nghiêng, tán nhiều thùy; thùy phía trên-trái sáng, phía dưới-phải tối."""
    _seg(ctx, (x, H), (x + 6 * s, 0.15 * H), 26 * s, BARK)
    _seg(ctx, (x + 4 * s, 0.40 * H), (x - 60 * s, 0.25 * H), 10 * s, BARK)
    for cx, cy, r in ((-10, 0.20, 80), (40, 0.12, 70), (-60, 0.10, 60), (10, 0.02, 60)):
        _circle(ctx, x + cx * s, cy * H, r * s, _tone(CANOPY, P, 0.12))
        _circle(ctx, x + (cx - 14) * s, (cy - 0.03) * H, r * s * 0.6, _tone(CANOPY_L, P, 0.12), outline=False)


def _near(ctx, W, H, P, dx, t):
    s = H / 540.0
    path_col = _tone((0.60, 0.58, 0.54), P)
    _poly(ctx, [(0.30 * W + dx, 0.91 * H), (0.70 * W + dx, 0.91 * H),
                (0.92 * W + dx, H), (0.08 * W + dx, H)], path_col, lw=1.6)
    for i in range(1, 4):
        f = i / 4.0
        _seg(ctx, (0.30 * W + f * 0.40 * W + dx, 0.91 * H), (0.08 * W + f * 0.84 * W + dx, H),
             1.5, shade(path_col, 0.75), outline=False)
    for xf, h in _TUFTS:
        x = (xf * W + dx) % W
        sway = math.sin(t * 1.6 + xf * 30) * 4 * s
        for j in (-1, 1):
            tip = (x + j * 6 * s + sway, H - h * 40 * s * (1 - 0.2 * abs(j)))
            _seg(ctx, (x + j * 4 * s, H), tip, 3 * s, _tone(GRASS_D, P), outline=False)
    for side in (0.04, 0.96):
        x0 = (side * W + dx) % W
        for xx in _wrap_copies(x0, W, 120 * s):
            _near_tree(ctx, xx, H, s, P)
    for a, b, sp in _LEAVES:
        x = ((a + t * sp * 0.05) % 1.0) * W
        y = (0.05 + ((b + t * sp * 0.03) % 1.0) * 0.3) * H
        _ellipse(ctx, x, y, 4 * s, 2 * s)
        _fillc(ctx, _tone((0.55, 0.38, 0.18), P), 0.9)
        ctx.fill()


_LAYERS = {"sky": _sky, "far": _far, "mid": _mid, "near": _near}


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC46. cam_x (m) -> thị sai: far 5%, mid 25%, near 100%."""
    P = TOD.get(tod, TOD["morning"])
    names = META["layers"] if layer == "all" else [layer]
    for name in names:
        fn = _LAYERS.get(name)
        if fn is None:
            continue
        ctx.save()
        dx = -cam_x * PX_PER_M * PARALLAX[name]
        fn(ctx, W, H, P, dx, t)
        ctx.restore()
