# -*- coding: utf-8 -*-
"""BC09 – Đồng Lãng Bạc: bãi chiến trường voi bên hồ, trời âm u (thế kỷ 13, nhà Trần).

Phong cách cắt giấy: mảng màu phẳng, viền nâu sẫm mỏng, bóng đổ theo hướng nắng.
Thị sai: far 5%, mid 25%, near 100% của cam_x * PX_PER_M.
Kiến trúc: hàng rào cọc gỗ liền mạch và cổng tháp hai tầng mái kiểu Trần.
Không chữ, không máu. Lớp near giữ trống vùng giữa để nhân vật đứng.
"""
import math
import random

import cairo

META = {"id": "BC09", "ten": "Đồng Lãng Bạc", "layers": ["sky", "far", "mid", "near"]}

TAU = math.tau
_SEED = 9009
WORLD = 2400.0
PX_PER_M = 12.0
PARALLAX = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}
HORIZON = 0.50
LAKE_TOP, LAKE_BOT = 0.55, 0.645
OVERCAST = 0.7
OUTLINE = (0.10, 0.07, 0.05)
GATE_STEP = 780.0
TOOTH = 20.0

TOD = {
    "dawn":    dict(top=(0.50, 0.56, 0.68), bot=(0.92, 0.76, 0.66), sun=(0.12, 0.44), sun_col=(1.0, 0.80, 0.60),
                    light=(1.0, 0.84, 0.70), shadow=1.4, sun_on=0.5),
    "morning": dict(top=(0.60, 0.68, 0.76), bot=(0.86, 0.88, 0.84), sun=(0.25, 0.30), sun_col=(1.0, 0.97, 0.85),
                    light=(1.0, 0.97, 0.90), shadow=0.9, sun_on=0.6),
    "noon":    dict(top=(0.62, 0.70, 0.76), bot=(0.88, 0.90, 0.86), sun=(0.50, 0.08), sun_col=(1.0, 1.0, 0.95),
                    light=(1.0, 1.0, 0.97), shadow=0.4, sun_on=0.7),
    "dusk":    dict(top=(0.40, 0.38, 0.50), bot=(0.88, 0.60, 0.46), sun=(0.88, 0.42), sun_col=(1.0, 0.60, 0.35),
                    light=(1.0, 0.70, 0.50), shadow=1.6, sun_on=0.5),
    "night":   dict(top=(0.05, 0.07, 0.13), bot=(0.16, 0.19, 0.27), sun=(0.80, 0.16), sun_col=(0.75, 0.82, 1.0),
                    light=(0.45, 0.52, 0.72), shadow=0.8, sun_on=0.18),
}

_rng = random.Random(_SEED)
FAR_TREES = [(_rng.uniform(0, WORLD), _rng.uniform(0.8, 1.25), _rng.random() < 0.55) for _ in range(16)]
MID_TREES = [(_rng.uniform(0, WORLD), _rng.uniform(0.85, 1.15)) for _ in range(6)]
REEDS = [(_rng.uniform(0, WORLD), _rng.uniform(0.6, 1.0)) for _ in range(26)]
LAKE_STREAKS = [(_rng.uniform(0, WORLD), _rng.uniform(0.565, 0.635), _rng.uniform(30, 90)) for _ in range(12)]
PRINTS = [(_rng.uniform(0, WORLD), _rng.uniform(0.72, 0.86), _rng.uniform(14, 22)) for _ in range(12)]
GATES = [(GATE_STEP * k + 180.0 + _rng.uniform(-60, 60), _rng.uniform(0.9, 1.1)) for k in range(4)]
PROPS = [(GATE_STEP * k + 430.0 + _rng.uniform(-40, 40), _rng.choice(("banner", "spears", "shield", "drum")))
         for k in range(4)]
TUFTS = [(_rng.uniform(0, WORLD), _rng.uniform(0.90, 0.99), _rng.randint(3, 4), _rng.uniform(0, 1)) for _ in range(34)]
EDGE_GRASS = [(_rng.uniform(0, WORLD), _rng.uniform(0.35, 0.6)) for _ in range(16)]
CLOUDS = [(_rng.uniform(0, 1.2), _rng.uniform(0.04, 0.30), _rng.uniform(0.28, 0.55),
           _rng.uniform(0.05, 0.10), _rng.uniform(0.82, 1.0)) for _ in range(8)]


def _mix(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


def _dk(c, k):
    return (c[0] * k, c[1] * k, c[2] * k)


def _lit(c, L, haze=0.0):
    lum = 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
    c = _mix(c, (lum, lum, lum), OVERCAST * 0.25)
    tint = _mix((1, 1, 1), L["light"], L["sun_on"])
    c = (c[0] * tint[0], c[1] * tint[1], c[2] * tint[2])
    return _mix(c, L["bot"], haze)


def _setc(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _poly(ctx, pts, c, edge=None, lw=1.2, a=1.0):
    ctx.new_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _setc(ctx, c, a)
    if edge:
        ctx.fill_preserve()
        _setc(ctx, edge, 0.9)
        ctx.set_line_width(lw)
        ctx.stroke()
    else:
        ctx.fill()


def _ellipse(ctx, x, y, rx, ry, c, a=1.0, edge=None, lw=1.2):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _setc(ctx, c, a)
    if edge:
        ctx.fill_preserve()
        _setc(ctx, edge, 0.9)
        ctx.set_line_width(lw)
        ctx.stroke()
    else:
        ctx.fill()


def _line(ctx, p, q, w, c, a=1.0):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(w)
    _setc(ctx, c, a)
    ctx.move_to(*p)
    ctx.line_to(*q)
    ctx.stroke()


def _wrap(wx, off, W, margin=60):
    base = (wx - off) % WORLD
    out = []
    for k in (-WORLD, 0.0, WORLD):
        x = base + k
        if -margin <= x <= W + margin:
            out.append(x)
    return out


def _ridge(xw, H, base, amp, ph):
    v = 0.6 * math.sin(TAU * 3 * xw / WORLD + ph) + 0.4 * math.sin(TAU * 7 * xw / WORLD + ph * 1.7)
    return H * (base + amp * v)


def _sdir(L):
    return (0.5 - L["sun"][0]) * 2.0


def _shadow(ctx, x, y, h, w, L, strength=1.0):
    dx = _sdir(L) * L["shadow"] * h * 0.55
    a = (0.22 + 0.22 * L["sun_on"]) * strength
    _poly(ctx, [(x - w / 2, y), (x + w / 2, y), (x + dx + w * 0.2, y + h * 0.05), (x + dx - w * 0.2, y + h * 0.05)],
          (0.0, 0.0, 0.0), a=a)


# ---------------------------------------------------------------- bầu trời
def _sky(ctx, W, H, t, L):
    g = cairo.LinearGradient(0, 0, 0, H * HORIZON)
    g.add_color_stop_rgb(0, *L["top"])
    g.add_color_stop_rgb(1, *L["bot"])
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, H * HORIZON + 2)
    ctx.fill()
    sx, sy = L["sun"][0] * W, L["sun"][1] * H
    glow = cairo.RadialGradient(sx, sy, 2, sx, sy, W * 0.34)
    ga = 0.34 * (0.5 + 0.5 * L["sun_on"])
    glow.add_color_stop_rgba(0, *L["sun_col"], ga)
    glow.add_color_stop_rgba(1, *L["sun_col"], 0.0)
    ctx.set_source(glow)
    ctx.rectangle(0, 0, W, H * HORIZON)
    ctx.fill()
    _ellipse(ctx, sx, sy, W * 0.036, W * 0.036, L["sun_col"], a=0.6)
    for fx, fy, fw, fh, tone in CLOUDS:
        x = ((fx + t * 0.004) % 1.35 - 0.2) * W
        y = fy * H
        c = _lit((0.80 * tone, 0.80 * tone, 0.82 * tone), L, haze=0.2)
        _ellipse(ctx, x, y + fh * H * 0.35, fw * W * 0.5, fh * H * 0.8, _dk(c, 0.88), a=0.85)  # đáy mây tối
        _ellipse(ctx, x, y, fw * W * 0.5, fh * H, c, a=0.88)
        _ellipse(ctx, x + fw * W * 0.12, y - fh * H * 0.25, fw * W * 0.3, fh * H * 0.7, _mix(c, (1, 1, 1), 0.2), a=0.8)


# ---------------------------------------------------------------- lớp xa
def _far(ctx, W, H, off, L):
    bottom = H * LAKE_BOT
    for base, amp, ph, col, haze in ((0.40, 0.025, 1.0, (0.52, 0.60, 0.62), 0.55),
                                     (0.465, 0.022, 3.0, (0.38, 0.48, 0.40), 0.30)):
        pts = [(x, _ridge((x + off) % WORLD, H, base, amp, ph)) for x in range(-14, int(W) + 15, 16)]
        c = _lit(col, L, haze)
        _poly(ctx, pts + [(W + 14, bottom), (-14, bottom)], c)
    for wx, sc, bamboo in FAR_TREES:
        for sx in _wrap(wx, off, W):
            gy = _ridge((sx + off) % WORLD, H, 0.465, 0.022, 3.0)
            if bamboo:
                for k in range(-1, 2):
                    h = H * 0.13 * sc * (0.85 + 0.08 * (k % 2))
                    _line(ctx, (sx + k * 5, gy), (sx + k * 5 + 1.5, gy - h), 2.4, _lit((0.30, 0.46, 0.30), L, 0.3))
            else:
                _ellipse(ctx, sx, gy - H * 0.05 * sc, 15 * sc, 11 * sc, _lit((0.28, 0.42, 0.30), L, 0.3))
    g = cairo.LinearGradient(0, H * (LAKE_TOP - 0.06), 0, H * (LAKE_TOP + 0.02))
    g.add_color_stop_rgba(0, *L["bot"], 0.0)
    g.add_color_stop_rgba(1, *L["bot"], 0.55)
    ctx.set_source(g)
    ctx.rectangle(0, H * (LAKE_TOP - 0.06), W, H * 0.08)
    ctx.fill()


# ---------------------------------------------------------------- vật thể
def _reed(ctx, x, y, h, L):
    _line(ctx, (x, y), (x + 4, y - h), 1.6, _lit((0.30, 0.40, 0.22), L))
    _ellipse(ctx, x + 4, y - h * 1.02, 2.2, 5.0, _lit((0.42, 0.30, 0.18), L), edge=OUTLINE, lw=0.8)


def _banyan(ctx, x, base, h, L):
    sd = _sdir(L)
    _shadow(ctx, x, base, h, h * 0.6, L, 1.1)
    _poly(ctx, [(x - 7, base), (x + 7, base), (x + 3, base - h * 0.5), (x - 3, base - h * 0.5)],
          _lit((0.36, 0.27, 0.18), L), edge=OUTLINE, lw=1.0)
    _poly(ctx, [(x + 1, base), (x + 7, base), (x + 3, base - h * 0.5), (x + 1, base - h * 0.5)],
          _lit((0.24, 0.17, 0.11), L))
    crown = _lit((0.28, 0.43, 0.27), L)
    dark = _lit((0.16, 0.28, 0.19), L)
    lite = _lit((0.38, 0.54, 0.31), L)
    cy = base - h * 0.7
    blobs = ((-0.30, 0.05, 0.28), (0.25, 0.02, 0.30), (0.0, -0.18, 0.32), (-0.08, 0.14, 0.24), (0.22, 0.18, 0.2))
    for dx, dy, r in blobs:
        _ellipse(ctx, x + dx * h, cy + dy * h, r * h, r * h * 0.8, crown, edge=OUTLINE, lw=1.0)
    for dx, dy, r in blobs[2:]:      # mảng tối đổ khối phía khuất sáng
        _ellipse(ctx, x + dx * h - sd * 0.06 * h, cy + dy * h + 0.09 * h, r * h * 0.7, r * h * 0.45, dark, a=0.7)
    _ellipse(ctx, x + sd * 0.12 * h, cy - 0.24 * h, 0.17 * h, 0.1 * h, lite, a=0.85)


def _palisade(ctx, W, off, yb, hpx, L):
    wood = _lit((0.62, 0.50, 0.33), L)
    shift = off % TOOTH
    pts = [(-TOOTH, yb)]
    n = int((W + 2 * TOOTH) / TOOTH) + 1
    ticks = []
    for i in range(n):
        x = -TOOTH + i * TOOTH - shift
        k = int((x + off) // TOOTH)
        tip = hpx * (0.82 + 0.18 * ((k * 7919) % 5) / 4.0)
        pts.append((x + TOOTH / 2, yb - tip))
        pts.append((x + TOOTH, yb - tip * 0.8))
        ticks.append(x + TOOTH)
    pts.append((W + TOOTH, yb))
    _poly(ctx, pts, wood, edge=OUTLINE, lw=1.0)
    _poly(ctx, [(0, yb - hpx * 0.3), (W, yb - hpx * 0.3), (W, yb), (0, yb)], _dk(wood, 0.78), a=0.6)
    ctx.new_path()
    for x in ticks:
        ctx.move_to(x, yb)
        ctx.line_to(x, yb - hpx * 0.75)
    _setc(ctx, _dk(wood, 0.55), 0.8)
    ctx.set_line_width(1.0)
    ctx.stroke()
    _line(ctx, (0, yb - hpx * 0.45), (W, yb - hpx * 0.45), 2.0, _lit((0.40, 0.30, 0.19), L), 0.8)
    _poly(ctx, [(0, yb), (W, yb), (W, yb + 4), (0, yb + 4)], (0.0, 0.0, 0.0), a=0.3)


def _gate(ctx, x, y, s, L):
    """Cổng tháp hai tầng mái cong kiểu Trần."""
    sd = _sdir(L)
    _shadow(ctx, x, y, 150 * s, 100 * s, L, 1.0)
    pil = _lit((0.42, 0.29, 0.18), L)
    _poly(ctx, [(x - 36 * s, y), (x - 27 * s, y - 100 * s), (x + 27 * s, y - 100 * s), (x + 36 * s, y)],
          pil, edge=OUTLINE, lw=1.1)
    sx0 = x if sd > 0 else x - 36 * s       # nửa khuất sáng tối hơn
    ox = 0 if sd > 0 else 0
    side = [(x, y), (x, y - 100 * s), (x + 27 * s, y - 100 * s), (x + 36 * s, y)] if sd > 0 else \
           [(x - 36 * s, y), (x - 27 * s, y - 100 * s), (x, y - 100 * s), (x, y)]
    _poly(ctx, side, _dk(pil, 0.72), a=0.8)
    _poly(ctx, [(x - 14 * s, y), (x - 14 * s, y - 50 * s), (x - 7 * s, y - 58 * s), (x + 7 * s, y - 58 * s),
                (x + 14 * s, y - 50 * s), (x + 14 * s, y)], _lit((0.15, 0.10, 0.07), L), edge=OUTLINE, lw=1.0)
    roof = _lit((0.22, 0.17, 0.14), L)
    for yy, w in ((100, 62), (136, 46)):
        _poly(ctx, [(x - w * s - 8 * s, yy * s * -1 + 0 + y - 2 * s), (x - w * 0.5 * s, y - (yy + 16) * s),
                    (x + w * 0.5 * s, y - (yy + 16) * s), (x + w * s + 8 * s, y - yy * s + 0 - 2 * s),
                    (x + w * 0.7 * s, y - (yy + 4) * s), (x - w * 0.7 * s, y - (yy + 4) * s)],
              roof, edge=OUTLINE, lw=1.1)
    _poly(ctx, [(x - 20 * s, y - 104 * s), (x + 20 * s, y - 104 * s), (x + 17 * s, y - 132 * s),
                (x - 17 * s, y - 132 * s)], _lit((0.46, 0.32, 0.20), L), edge=OUTLINE, lw=1.0)
    _ellipse(ctx, x, y - 118 * s, 4 * s, 6 * s, _lit((0.9, 0.7, 0.3), L, 0.1), a=0.9)   # đèn lồng
    _line(ctx, (x, y - 152 * s), (x, y - 184 * s), 2.4 * s, pil)
    _poly(ctx, [(x, y - 184 * s), (x + 26 * s, y - 179 * s), (x + 24 * s, y - 167 * s), (x, y - 169 * s)],
          _lit((0.55, 0.18, 0.14), L), edge=OUTLINE, lw=0.9)


def _spears(ctx, x, y, s, L):
    _shadow(ctx, x + 30 * s, y + 2, 20 * s, 70 * s, L, 0.6)
    for dx, dy in ((0, 0), (8, -4), (-6, 3)):
        x0, y0 = x + dx * s, y + dy * s
        _line(ctx, (x0, y0), (x0 + 90 * s, y0 - 50 * s), 2.8 * s, _lit((0.45, 0.33, 0.20), L))
        _poly(ctx, [(x0 + 90 * s, y0 - 50 * s), (x0 + 101 * s, y0 - 59 * s), (x0 + 96 * s, y0 - 46 * s)],
              _lit((0.72, 0.72, 0.74), L), edge=OUTLINE, lw=0.8)


def _banner(ctx, x, y, s, L):
    _shadow(ctx, x, y, 110 * s, 12 * s, L, 0.8)
    _line(ctx, (x, y), (x + 4 * s, y - 120 * s), 3.4 * s, _lit((0.42, 0.30, 0.18), L))
    flag = _lit((0.50, 0.16, 0.13), L)
    _poly(ctx, [(x + 4 * s, y - 120 * s), (x + 50 * s, y - 112 * s), (x + 47 * s, y - 80 * s), (x + 4 * s, y - 90 * s)],
          flag, edge=OUTLINE, lw=0.9)
    _poly(ctx, [(x + 4 * s, y - 100 * s), (x + 48 * s, y - 96 * s), (x + 47 * s, y - 80 * s), (x + 4 * s, y - 90 * s)],
          _dk(flag, 0.75), a=0.8)


def _shield(ctx, x, y, s, L):
    _ellipse(ctx, x + 3 * s, y + 3 * s, 18 * s, 8 * s, (0, 0, 0), a=0.25)
    _ellipse(ctx, x, y, 18 * s, 9 * s, _lit((0.68, 0.56, 0.30), L), edge=OUTLINE, lw=1.0)
    _ellipse(ctx, x, y, 11 * s, 5 * s, _lit((0.50, 0.38, 0.20), L), a=0.8)
    _ellipse(ctx, x, y, 4 * s, 2 * s, _lit((0.85, 0.70, 0.35), L), a=0.9)


def _drum(ctx, x, y, s, L):
    _ellipse(ctx, x + 4 * s, y + 6 * s, 24 * s, 7 * s, (0, 0, 0), a=0.25)
    _poly(ctx, [(x - 22 * s, y - 16 * s), (x + 22 * s, y - 16 * s), (x + 22 * s, y), (x - 22 * s, y)],
          _lit((0.40, 0.28, 0.18), L), edge=OUTLINE, lw=1.0)
    _ellipse(ctx, x, y, 22 * s, 9 * s, _lit((0.40, 0.28, 0.18), L), edge=OUTLINE, lw=1.0)
    _ellipse(ctx, x, y - 16 * s, 22 * s, 9 * s, _lit((0.74, 0.62, 0.44), L), edge=OUTLINE, lw=0.9)


def _print(ctx, x, y, r, L):
    _ellipse(ctx, x, y, r, r * 0.55, _lit((0.36, 0.28, 0.20), L), a=0.55)


# ---------------------------------------------------------------- lớp giữa
def _mid(ctx, W, H, t, off, L):
    y0, y1 = H * LAKE_TOP, H * LAKE_BOT
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgb(0, *_lit((0.24, 0.36, 0.40), L, 0.2))
    g.add_color_stop_rgb(1, *_lit((0.38, 0.48, 0.48), L, 0.1))
    ctx.set_source(g)
    ctx.rectangle(0, y0, W, y1 - y0)
    ctx.fill()
    for wx, yf, ln in LAKE_STREAKS:
        for sx in _wrap(wx, off, W, 100):
            sx += 3 * math.sin(t * 1.6 + wx)
            _line(ctx, (sx, H * yf), (sx + ln, H * yf), 1.4, _mix((1, 1, 1), L["bot"], 0.4), 0.22 * (0.4 + L["sun_on"]))
    for wx, hs in REEDS:
        for sx in _wrap(wx, off, W):
            _reed(ctx, sx, y0 + 6, H * 0.12 * hs, L)
    for wx, sc in MID_TREES:
        for sx in _wrap(wx, off, W, 120):
            _banyan(ctx, sx, y1 + 2, H * 0.30 * sc, L)
    _poly(ctx, [(0, y1), (W, y1), (W, H), (0, H)], _lit((0.56, 0.46, 0.33), L, 0.05))
    for wx, yf, r in PRINTS:
        for sx in _wrap(wx, off, W, 40):
            _print(ctx, sx, H * yf, r * (0.7 + 0.5 * yf), L)
    _palisade(ctx, W, off, H * 0.655, H * 0.060, L)
    _palisade(ctx, W, off, H * 0.690, H * 0.078, L)
    for wx, s in GATES:
        for sx in _wrap(wx, off, W, 140):
            _gate(ctx, sx, H * 0.685, s * 1.0, L)
    for wx, kind in PROPS:
        for sx in _wrap(wx, off, W, 90):
            yy = H * 0.74
            if kind == "banner":
                _banner(ctx, sx, yy, 1.2, L)
            elif kind == "spears":
                _spears(ctx, sx, yy, 1.1, L)
            elif kind == "shield":
                for j in range(3):
                    _shield(ctx, sx + j * 34, yy + j * 3, 1.3, L)
            else:
                _drum(ctx, sx, yy, 1.3, L)


# ---------------------------------------------------------------- lớp gần
def _near(ctx, W, H, off, L):
    _poly(ctx, [(0, H * 0.90), (W, H * 0.90), (W, H), (0, H)], _lit((0.40, 0.31, 0.22), L, 0.0))
    for wx, yf, nb, ph in TUFTS:
        for sx in _wrap(wx, off, W, 30):
            base_y = H * yf
            for k in range(nb):
                ang = math.radians(-35 + 70 * (k / max(1, nb - 1)) + 10 * math.sin(ph * TAU))
                h = H * (0.025 + 0.012 * ((k * 53 + int(ph * 100)) % 4) / 4)
                tip = (sx + math.sin(ang) * h, base_y - math.cos(ang) * h)
                _line(ctx, (sx + k * 2 - nb, base_y), tip, 2.2, _lit((0.30, 0.40, 0.22), L, 0.0))
    for wx, hf in EDGE_GRASS:
        for sx in _wrap(wx, off, W, 40):
            if -20 <= sx <= 0.14 * W or 0.86 * W <= sx <= W + 20:
                h = H * hf
                for k in range(3):
                    tip = (sx + 10 + 8 * k, H - h * (0.8 + 0.1 * k))
                    _line(ctx, (sx + k * 4 - 4, H), tip, 3.0, _lit((0.26, 0.36, 0.20), L, 0.0))
    for wx, kind in PROPS[:3]:
        for sx in _wrap(wx, off, W, 40):
            if sx < 0.12 * W or sx > 0.88 * W:
                _shield(ctx, sx, H * 0.95, 2.2, L)


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC09. Khung W x H pixel. layer: sky | far | mid | near | all."""
    if tod not in TOD:
        tod = "morning"
    L = TOD[tod]
    names = META["layers"] if layer == "all" else [layer]
    for name in names:
        if name not in META["layers"]:
            continue
        off = cam_x * PX_PER_M * PARALLAX[name]
        ctx.save()
        if name == "sky":
            _sky(ctx, W, H, t, L)
        elif name == "far":
            _far(ctx, W, H, off, L)
        elif name == "mid":
            _mid(ctx, W, H, t, off, L)
        elif name == "near":
            _near(ctx, W, H, off, L)
        ctx.restore()
