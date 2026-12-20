# -*- coding: utf-8 -*-
"""BC20 - Phủ Đại La (nội cảnh). Bối cảnh cắt giấy 2D, vẽ hoàn toàn bằng cairo.
Lớp sky/far/mid/near; thị sai: far 5%, mid 25%, near 100% của cam_x (m)."""
import math
import random
import cairo
from engine.rig import _poly, _seg, _circle, OUTLINE

META = {"id": "BC20", "ten": "Phủ Đại La", "layers": ["sky", "far", "mid", "near"]}

TAU = math.tau
PX_PER_M = 24.0
PARA = {"far": 0.05, "mid": 0.25, "near": 1.0}
HORIZON = 0.56
MID_BASE = 0.66
GROUND = 0.84

_RNG = random.Random(20)
STARS = [(_RNG.random(), _RNG.random() * 0.5, _RNG.random()) for _ in range(24)]
_RNG2 = random.Random(7)
LEAVES = [(_RNG2.uniform(-1, 1), _RNG2.uniform(-1, 1), _RNG2.uniform(0.8, 1.2)) for _ in range(6)]

TOD = {
    "dawn":    dict(top=(0.22, 0.25, 0.42), bot=(0.90, 0.56, 0.44), lum=0.62, amb=(0.55, 0.50, 0.70),
                    light=(0.10, 0.30), sun=True, moon=False, shadow=1.1, lantern=0.8, stars=0.2),
    "morning": dict(top=(0.42, 0.66, 0.85), bot=(0.88, 0.90, 0.80), lum=1.0, amb=(0.80, 0.80, 0.85),
                    light=(0.12, 0.20), sun=True, moon=False, shadow=0.7, lantern=0.2, stars=0.0),
    "noon":    dict(top=(0.36, 0.62, 0.90), bot=(0.80, 0.88, 0.95), lum=1.05, amb=(0.90, 0.90, 0.95),
                    light=(0.45, 0.08), sun=True, moon=False, shadow=0.15, lantern=0.0, stars=0.0),
    "dusk":    dict(top=(0.25, 0.18, 0.36), bot=(0.96, 0.46, 0.24), lum=0.70, amb=(0.90, 0.50, 0.40),
                    light=(0.88, 0.30), sun=True, moon=False, shadow=1.8, lantern=0.7, stars=0.1),
    "night":   dict(top=(0.02, 0.03, 0.09), bot=(0.10, 0.12, 0.24), lum=0.42, amb=(0.35, 0.40, 0.62),
                    light=(0.18, 0.16), sun=False, moon=True, shadow=0.6, lantern=1.0, stars=1.0),
}


def _mix(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


def _sh(c, k):
    return (c[0] * k, c[1] * k, c[2] * k)


def _tint(c, T):
    l = T["lum"]
    a = T["amb"]
    return (c[0] * l + a[0] * (1 - l) * 0.6, c[1] * l + a[1] * (1 - l) * 0.6, c[2] * l + a[2] * (1 - l) * 0.6)


def _glow(ctx, x, y, r, rgb, a):
    if a <= 0.02:
        return
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, rgb[0], rgb[1], rgb[2], a)
    g.add_color_stop_rgba(1, rgb[0], rgb[1], rgb[2], 0)
    ctx.new_path()
    ctx.set_source(g)
    ctx.arc(x, y, r, 0, TAU)
    ctx.fill()


def _disc(ctx, x, y, r, rgb, a=1.0):
    ctx.new_path()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.arc(x, y, r, 0, TAU)
    ctx.fill()


def _rect(ctx, x0, y0, x1, y1, rgb, outline=True, lw=2.0):
    _poly(ctx, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], rgb, outline=outline, lw=lw)


def _light_pos(T, W, H):
    return T["light"][0] * W, T["light"][1] * H


def _cast(T, W, H, x_obj):
    lx, _ = _light_pos(T, W, H)
    return -(lx - x_obj) / max(1.0, W) * T["shadow"]


def _dark_side(ctx, x0, x1, y0, y1, col, T, W, H, xo):
    """Mặt khuất sáng: nằm phía đối diện nguồn sáng."""
    wd = (x1 - x0) * 0.3
    if _cast(T, W, H, xo) >= 0:
        _rect(ctx, x1 - wd, y0, x1, y1, _sh(col, 0.72), outline=False)
    else:
        _rect(ctx, x0, y0, x0 + wd, y1, _sh(col, 0.72), outline=False)


def _contact(ctx, x, gy, w, h, T, W, H, a=0.35):
    d = _cast(T, W, H, x) * h
    ctx.new_path()
    ctx.set_source_rgba(0.06, 0.04, 0.04, a)
    ctx.move_to(x - w / 2, gy)
    ctx.line_to(x + w / 2, gy)
    ctx.line_to(x + w / 2 + d, gy + 0.02 * H)
    ctx.line_to(x - w / 2 + d, gy + 0.02 * H)
    ctx.close_path()
    ctx.fill()


# ---------------------------------------------------------------- trời
def _sky(ctx, W, H, T, t):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *T["top"])
    g.add_color_stop_rgb(0.6, *_mix(T["top"], T["bot"], 0.6))
    g.add_color_stop_rgb(1, *T["bot"])
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()
    if T["stars"] > 0:
        for u, v, ph in STARS:
            a = T["stars"] * (0.45 + 0.55 * math.sin(t * 2.1 + ph * TAU))
            _disc(ctx, u * W, v * H, 0.9 + ph * 1.1, (1.0, 1.0, 0.95), a)
    lx, ly = _light_pos(T, W, H)
    if T["moon"]:
        _glow(ctx, lx, ly, 110, (0.65, 0.75, 1.0), 0.30)
        _disc(ctx, lx, ly, 26, (0.95, 0.96, 0.86))
        _disc(ctx, lx + 7, ly - 4, 4, (0.80, 0.82, 0.74), 0.5)
    elif T["sun"]:
        warm = (1.0, 0.70, 0.35) if T["lum"] < 0.8 else (1.0, 0.95, 0.75)
        _glow(ctx, lx, ly, 140, warm, 0.40)
        _disc(ctx, lx, ly, 30, warm)
    # mây dài phẳng
    cc = _mix(T["bot"], (1, 1, 1), 0.35)
    for i, (u, v, w) in enumerate(((0.55, 0.12, 150), (0.30, 0.28, 110), (0.85, 0.34, 130))):
        cx = (u * W + t * 3 * (1 + i * 0.4)) % (W + 300) - 150
        ctx.new_path()
        ctx.save(); ctx.translate(cx, v * H); ctx.scale(1, 0.14); ctx.arc(0, 0, w, 0, TAU); ctx.restore()
        ctx.set_source_rgba(cc[0], cc[1], cc[2], 0.22 + 0.2 * T["lum"] * (T["stars"] < 0.5))
        ctx.fill()


# ---------------------------------------------------------------- xa
def _far(ctx, W, H, T, dx):
    M = abs(dx) + 240
    hy = H * HORIZON
    for k, (amp, fr, col) in enumerate(((0.10, 0.0031, (0.30, 0.34, 0.44)),
                                        (0.06, 0.0060, (0.22, 0.26, 0.36)))):
        pts = [(-M, H)]
        x = -M
        while x <= W + M:
            y = hy - H * amp * (math.sin(x * fr + 0.6 + k) * 0.6 + math.sin(x * 0.0097 + 2.1) * 0.3) - k * 0.02 * H
            pts.append((x, y))
            x += 80
        pts.append((W + M, H))
        _poly(ctx, pts, _tint(col, T), outline=False)
    wall = _tint((0.20, 0.22, 0.28), T)
    base = hy + 0.01 * H
    _rect(ctx, -M, base - 0.035 * H, W + M, base, wall, outline=False)
    step = 0.13 * W
    x = math.floor(-M / step) * step
    while x < W + M:
        _rect(ctx, x, base - 0.07 * H, x + 0.03 * W, base - 0.035 * H, wall, outline=False)
        _poly(ctx, [(x - 6, base - 0.07 * H), (x + 0.015 * W, base - 0.10 * H), (x + 0.03 * W + 6, base - 0.07 * H)],
              _sh(wall, 0.8), outline=False)
        x += step


# ---------------------------------------------------------------- mái & nhà
def _roof(ctx, cx, y, w, h, col, T):
    x0, x1 = cx - w / 2, cx + w / 2
    e = w * 0.12
    A = (x0 - e, y - 0.35 * h)
    B = (x1 + e, y - 0.35 * h)
    ctx.new_path()
    ctx.move_to(*A)
    ctx.curve_to(x0 + w * 0.05, y - 0.95 * h, cx - w * 0.2, y - h, cx - w * 0.22, y - h)
    ctx.line_to(cx + w * 0.22, y - h)
    ctx.curve_to(cx + w * 0.2, y - h, x1 - w * 0.05, y - 0.95 * h, *B)
    ctx.line_to(x1, y)
    ctx.line_to(x0, y)
    ctx.close_path()
    c = _tint(col, T)
    ctx.set_source_rgb(*c)
    ctx.fill_preserve()
    ctx.set_source_rgb(*OUTLINE)
    ctx.set_line_width(2)
    ctx.stroke()
    for i in range(1, 4):
        yy = y - h * (0.12 + 0.2 * i)
        _seg(ctx, (x0 + w * 0.07 * i, yy), (x1 - w * 0.07 * i, yy), 1.2, _sh(c, 0.7), outline=False)
    gold = _tint((0.85, 0.62, 0.20), T)
    for i in range(6):
        bx = x0 + w * (0.08 + 0.84 * i / 5)
        _rect(ctx, bx - 3, y - 0.12 * h, bx + 3, y - 0.02 * h, _sh(c, 1.15), lw=1)
    _rect(ctx, x0, y - 0.03 * h, x1, y, _sh(c, 0.6), outline=False)
    _poly(ctx, [(A[0] - 2, A[1] + 4), (A[0] - 2, A[1] - 0.26 * h), (A[0] + 0.06 * w, A[1] + 4)], gold, lw=1.2)
    _poly(ctx, [(B[0] + 2, B[1] + 4), (B[0] + 2, B[1] - 0.26 * h), (B[0] - 0.06 * w, B[1] + 4)], gold, lw=1.2)
    _disc(ctx, cx, y - h + 2, 3.5, gold)


def _hall(ctx, cx, gy, w, h, T, W, H, wall=(0.80, 0.70, 0.52), pil=(0.45, 0.12, 0.10), big=True):
    stone = _tint((0.55, 0.52, 0.48), T)
    ft = gy - 16
    _contact(ctx, cx, gy, w * 1.1, h * 1.2, T, W, H, 0.40)
    _rect(ctx, cx - w / 2 - 18, ft, cx + w / 2 + 18, gy, stone)
    for k in range(3):
        _rect(ctx, cx - w * 0.12 - 6 * k, ft - 4 - 4 * k, cx + w * 0.12 + 6 * k, ft - 4 * k, _sh(stone, 1.05 - 0.05 * k), lw=1)
    wt = ft - h * 0.6
    wc = _tint(wall, T)
    _rect(ctx, cx - w / 2, wt, cx + w / 2, ft, wc)
    _dark_side(ctx, cx - w / 2, cx + w / 2, wt, ft, wc, T, W, H, cx)
    dh = h * 0.42
    _rect(ctx, cx - w * 0.10, ft - dh, cx + w * 0.10, ft, _tint((0.30, 0.14, 0.08), T), lw=1.5)
    for r in range(3):
        for c2 in range(2):
            _disc(ctx, cx - w * 0.05 + c2 * w * 0.10, ft - dh + 8 + r * dh / 3, 1.8, _tint((0.9, 0.7, 0.3), T))
    # cửa sổ song hai bên
    lat = _tint((0.28, 0.14, 0.09), T)
    for sx in (-0.30, 0.30):
        wx = cx + sx * w
        _rect(ctx, wx - w * 0.05, ft - dh * 0.85, wx + w * 0.05, ft - dh * 0.35, lat, lw=1)
        _seg(ctx, (wx, ft - dh * 0.85), (wx, ft - dh * 0.35), 1, _sh(lat, 1.6), outline=False)
        _seg(ctx, (wx - w * 0.05, ft - dh * 0.6), (wx + w * 0.05, ft - dh * 0.6), 1, _sh(lat, 1.6), outline=False)
    _glow(ctx, cx, ft - dh * 0.5, w * 0.30, (1.0, 0.72, 0.35), 0.10 + 0.25 * T["lantern"])
    for fx in (0.03, 0.20, 0.80, 0.97):
        px = cx - w / 2 + w * fx
        _rect(ctx, px - w * 0.012, wt + 4, px + w * 0.012, ft, _tint(pil, T), lw=1.5)
    _roof(ctx, cx, wt + 4, w * 1.35, h * 0.34, (0.22, 0.22, 0.27), T)
    if big:
        ub = wt - h * 0.30
        ut = ub - h * 0.12
        _rect(ctx, cx - w * 0.28, ut, cx + w * 0.28, ub, wc)
        for fx in (0.1, 0.9):
            _rect(ctx, cx - w * 0.28 + w * 0.56 * fx - 4, ut + 3, cx - w * 0.28 + w * 0.56 * fx + 4, ub, _tint(pil, T), lw=1)
        _roof(ctx, cx, ut + 2, w * 0.9, h * 0.26, (0.22, 0.22, 0.27), T)


def _tree(ctx, x, gy, h, T, flip=1):
    trunk = _tint((0.28, 0.20, 0.14), T)
    _seg(ctx, (x, gy), (x + flip * h * 0.05, gy - h * 0.5), h * 0.07, trunk)
    _seg(ctx, (x + flip * h * 0.03, gy - h * 0.35), (x - flip * h * 0.18, gy - h * 0.6), h * 0.03, trunk, outline=False)
    dark = _tint((0.14, 0.26, 0.17), T)
    mid = _tint((0.20, 0.36, 0.22), T)
    lit = _tint((0.34, 0.50, 0.30), T)
    lx = _light_pos(T, 1000, 1000)[0] / 1000.0
    sx = -1 if lx < 0.5 else 1  # mảng sáng quay về phía nguồn sáng
    for dx, dy, r, col in ((0, -0.45, 0.30, dark), (-0.30, -0.42, 0.20, dark), (0.30, -0.44, 0.20, dark),
                           (0, -0.66, 0.26, mid), (-0.22, -0.62, 0.18, mid), (0.22, -0.68, 0.18, mid),
                           (0, -0.84, 0.18, mid), (0.1 * sx, -0.88, 0.12, lit), (0.2 * sx, -0.70, 0.12, lit)):
        _circle(ctx, x + dx * h, gy + dy * h, r * h, col, outline=(r > 0.17), lw=1.5)
    for ux, uy, s in LEAVES:
        _disc(ctx, x + ux * h * 0.32, gy - 0.7 * h + uy * h * 0.3, 2.5 * s, lit, 0.8)


def _mid(ctx, W, H, T, dx):
    M = abs(dx) + 400
    base = H * MID_BASE
    _poly(ctx, [(-M, base), (W + M, base), (W + M, H * GROUND), (-M, H * GROUND)],
          _tint((0.46, 0.44, 0.40), T), outline=False)
    wc = _tint((0.78, 0.70, 0.55), T)
    wt = base - 0.14 * H
    _rect(ctx, -M, wt, W + M, base, wc, lw=2)
    _rect(ctx, -M, base - 0.03 * H, W + M, base, _sh(wc, 0.75), outline=False)
    x = -M
    while x < W + M:
        _rect(ctx, x, wt - 0.02 * H, x + 14, wt, _tint((0.30, 0.25, 0.22), T), outline=False)
        x += 32
    _tree(ctx, 0.05 * W, base + 0.02 * H, 0.40 * H, T, 1)
    _tree(ctx, 0.95 * W, base + 0.02 * H, 0.34 * H, T, -1)
    _hall(ctx, 0.15 * W, base, 0.13 * W, 0.13 * H, T, W, H, big=False)
    _hall(ctx, 0.85 * W, base, 0.13 * W, 0.13 * H, T, W, H, big=False)
    _hall(ctx, 0.5 * W, base, 0.34 * W, 0.22 * H, T, W, H)


# ---------------------------------------------------------------- gần
def _pillar(ctx, x, W, H, T):
    gy = H * GROUND
    top = -0.02 * H
    w = 0.05 * W
    d = _cast(T, W, H, x) * H * 0.35
    ctx.new_path()
    ctx.set_source_rgba(0.08, 0.05, 0.05, 0.32 + 0.1 * (1 - T["lum"]))
    ctx.move_to(x - w / 2, gy)
    ctx.line_to(x + w / 2, gy)
    ctx.line_to(x + w / 2 + d, gy + 0.03 * H)
    ctx.line_to(x - w / 2 + d, gy + 0.03 * H)
    ctx.close_path()
    ctx.fill()
    col = _tint((0.42, 0.12, 0.10), T)
    _rect(ctx, x - w / 2, top, x + w / 2, gy, col)
    _dark_side(ctx, x - w / 2, x + w / 2, top, gy, col, T, W, H, x)
    _rect(ctx, x - w * 0.6, gy - 0.025 * H, x + w * 0.6, gy, _tint((0.40, 0.38, 0.36), T))
    _rect(ctx, x - w * 0.6, top - 0.02 * H, x + w * 0.6, top + 0.02 * H, _tint((0.30, 0.28, 0.30), T))


def _stele(ctx, x, gy, s, T):
    st = _tint((0.62, 0.60, 0.55), T)
    _rect(ctx, x - 10 * s, gy - 10 * s, x + 10 * s, gy, _sh(st, 0.9), lw=1.5)
    _poly(ctx, [(x - 8 * s, gy - 10 * s), (x - 8 * s, gy - 42 * s), (x, gy - 50 * s), (x + 8 * s, gy - 42 * s),
                (x + 8 * s, gy - 10 * s)], st, lw=1.5)
    _seg(ctx, (x, gy - 36 * s), (x, gy - 16 * s), 1.5, _sh(st, 0.6), outline=False)


def _planter(ctx, x, gy, s, T):
    _rect(ctx, x - 12 * s, gy - 14 * s, x + 12 * s, gy, _tint((0.30, 0.38, 0.50), T), lw=1.5)
    _circle(ctx, x, gy - 24 * s, 14 * s, _tint((0.20, 0.36, 0.22), T))
    _circle(ctx, x - 5 * s, gy - 28 * s, 6 * s, _tint((0.34, 0.50, 0.30), T), outline=False)


def _bench(ctx, x, gy, s, T):
    st = _tint((0.58, 0.55, 0.50), T)
    _rect(ctx, x - 28 * s, gy - 10 * s, x + 28 * s, gy - 2 * s, st, lw=1.5)
    for sx in (-24, 18):
        _rect(ctx, x + sx * s, gy - 2 * s, x + (sx + 6) * s, gy, _sh(st, 0.8), outline=False)


def _torch(ctx, x, W, H, T, t, ph):
    gy = H * GROUND
    top = H * 0.42
    _contact(ctx, x, gy, 16, 40, T, W, H, 0.30)
    _rect(ctx, x - 9, gy - 8, x + 9, gy, _tint((0.40, 0.38, 0.36), T), lw=1.5)
    _seg(ctx, (x, gy - 6), (x, top), 7, _tint((0.30, 0.20, 0.12), T))
    _rect(ctx, x - 9, top - 4, x + 9, top + 6, _tint((0.20, 0.16, 0.14), T), lw=1.5)
    flick = math.sin(t * 9.0 + ph) * 3 + math.sin(t * 17.0 + ph * 2) * 1.5
    fh = 26 + flick
    fire = (1.0, 0.55 + 0.2 * math.sin(t * 5 + ph), 0.12)
    _glow(ctx, x, top - 10, 90, (1.0, 0.62, 0.25), 0.35 * T["lantern"] + 0.08)
    _poly(ctx, [(x - 10, top - 4), (x - 4 + flick * 0.2, top - 4 - fh), (x + 10, top - 4)], fire, lw=1.2)
    _poly(ctx, [(x - 5, top - 4), (x + flick * 0.1, top - 4 - fh * 0.55), (x + 5, top - 4)], (1.0, 0.92, 0.55), outline=False)


def _lantern(ctx, x, W, H, T, t, ph):
    cord_end = H * 0.20 + 4 * math.sin(t * 1.2 + ph)
    _seg(ctx, (x, 0), (x, cord_end), 1.5, (0.2, 0.12, 0.08))
    cx, cy = x, cord_end + 22
    _glow(ctx, cx, cy, 60, (1.0, 0.70, 0.35), 0.25 * T["lantern"] + 0.06)
    lc = _tint((0.72, 0.10, 0.08), T)
    ctx.new_path()
    ctx.save(); ctx.translate(cx, cy); ctx.scale(0.8, 1.0); ctx.arc(0, 0, 22, 0, TAU); ctx.restore()
    ctx.set_source_rgb(*lc); ctx.fill_preserve(); ctx.set_source_rgb(*OUTLINE); ctx.set_line_width(2); ctx.stroke()
    gold = _tint((0.85, 0.62, 0.22), T)
    _seg(ctx, (cx - 13, cy - 24), (cx + 13, cy - 24), 3, gold, outline=False)
    _seg(ctx, (cx - 13, cy + 24), (cx + 13, cy + 24), 3, gold, outline=False)
    _seg(ctx, (cx, cy + 25), (cx, cy + 38), 2, gold, outline=False)


def _incense(ctx, x, gy, s, T, t):
    bronze = _tint((0.55, 0.42, 0.18), T)
    _rect(ctx, x - 7 * s, gy - 14 * s, x + 7 * s, gy - 4 * s, bronze, lw=1.5)
    _rect(ctx, x - 10 * s, gy - 18 * s, x + 10 * s, gy - 14 * s, bronze, lw=1.5)
    _disc(ctx, x, gy - 20 * s, 2.5 * s, (1.0, 0.6, 0.2), 0.8 * T["lantern"] + 0.2)
    ctx.new_path()
    ctx.move_to(x, gy - 22 * s)
    ctx.curve_to(x + 6 * math.sin(t), gy - 34 * s, x - 6, gy - 44 * s, x + 4 * math.sin(t + 1), gy - 56 * s)
    ctx.set_source_rgba(0.85, 0.85, 0.85, 0.35)
    ctx.set_line_width(2)
    ctx.stroke()


def _near(ctx, W, H, T, dx, t):
    gy = H * GROUND
    stone = _tint((0.52, 0.48, 0.42), T)
    _rect(ctx, -200, gy, W + 200, H + 10, stone, outline=False)
    _glow(ctx, W * 0.5, gy + 0.05 * H, 0.35 * W, (1.0, 0.6, 0.25), 0.08 * T["lantern"] + 0.02)
    vx, vy = W * 0.5, gy
    for i in range(-4, 6):
        _seg(ctx, (vx, vy), (W * 0.5 + i * W * 0.17, H), 1.5, _sh(stone, 0.75), outline=False)
    for k in (0.15, 0.4, 1.0):
        yy = gy + (H - gy) * k * k
        _seg(ctx, (-200, yy), (W + 200, yy), 1.5, _sh(stone, 0.78), outline=False)
    _bench(ctx, 0.38 * W, gy + 0.075 * H, 1.5, T)
    _incense(ctx, W * 0.5, gy + 0.09 * H, 2.2, T, t)
    _rect(ctx, 0.5 * W - 26, gy + 0.095 * H, 0.5 * W + 26, gy + 0.11 * H, _tint((0.50, 0.48, 0.44), T), lw=1.5)
    _stele(ctx, 0.62 * W, gy + 0.04 * H, 1.6, T)
    _planter(ctx, 0.25 * W, gy + 0.06 * H, 1.5, T)
    _planter(ctx, 0.76 * W, gy + 0.06 * H, 1.3, T)
    for px in (0.03 * W, 0.97 * W):
        _pillar(ctx, px, W, H, T)
    for i, px in enumerate((0.14 * W, 0.86 * W)):
        _torch(ctx, px, W, H, T, t, i * 1.7)
    for i, lx in enumerate((0.30 * W, 0.70 * W)):
        _lantern(ctx, lx, W, H, T, t, i * 2.1)


# ---------------------------------------------------------------- điểm vào
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    T = TOD.get(tod, TOD["morning"])
    off = cam_x * PX_PER_M
    want = META["layers"] if layer == "all" else [layer]
    ctx.save()
    if "sky" in want:
        _sky(ctx, W, H, T, t)
    if "far" in want:
        dx = -off * PARA["far"]
        ctx.save(); ctx.translate(dx, 0); _far(ctx, W, H, T, dx); ctx.restore()
    if "mid" in want:
        dx = -off * PARA["mid"]
        ctx.save(); ctx.translate(dx, 0); _mid(ctx, W, H, T, dx); ctx.restore()
    if "near" in want:
        dx = -off * PARA["near"]
        ctx.save(); ctx.translate(dx, 0); _near(ctx, W, H, T, dx, t); ctx.restore()
    ctx.restore()
