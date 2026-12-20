# -*- coding: utf-8 -*-
"""BC07 - Cung điện Lạc Dương (Triều Hán), nội cảnh ban ngày, phong cách cắt giấy có chiều sâu.

Khung W x H pixel, vẽ bằng pycairo. Các lớp: sky, far, mid, near.
Thị sai: far 5%, mid 25%, near 100% của dịch chuyển máy quay (cam_x tính bằng mét, khung rộng 40 m).
Chỉ dùng math, cairo, random.Random(seed) cố định. Không đọc file, không mạng, không chữ Latin."""
import math
import random
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "BC07", "ten": "Cung điện Lạc Dương", "layers": ["sky", "far", "mid", "near"]}

VIEW_M = 40.0
TAU = math.tau
PARALLAX = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}

RED = (0.72, 0.14, 0.10)
WALL = (0.90, 0.85, 0.74)
TILE = (0.27, 0.31, 0.36)
STONE = (0.66, 0.63, 0.58)
EARTH = (0.62, 0.50, 0.36)
CYPRESS = (0.16, 0.34, 0.22)
DOOR = (0.25, 0.14, 0.08)
LANTERN = (0.95, 0.45, 0.18)
BRONZE = (0.45, 0.42, 0.22)
GOLD = (0.85, 0.65, 0.25)
SILK = (0.70, 0.12, 0.10)

PAL = {
    "dawn": {"top": (0.30, 0.36, 0.55), "bot": (0.98, 0.72, 0.50), "sun": (0.12, 0.46),
             "sun_c": (1.00, 0.70, 0.40), "sun_on": True, "sk_len": 2.0, "shadow_a": 0.42,
             "tint": (1.0, 0.60, 0.40), "tint_a": 0.08, "haze": (0.70, 0.62, 0.66)},
    "morning": {"top": (0.42, 0.64, 0.86), "bot": (0.92, 0.94, 0.90), "sun": (0.22, 0.18),
                "sun_c": (1.00, 0.96, 0.80), "sun_on": True, "sk_len": 1.0, "shadow_a": 0.46,
                "tint": (1.0, 0.90, 0.70), "tint_a": 0.03, "haze": (0.82, 0.84, 0.86)},
    "noon": {"top": (0.35, 0.62, 0.92), "bot": (0.85, 0.93, 0.98), "sun": (0.50, 0.06),
             "sun_c": (1.00, 1.00, 0.92), "sun_on": True, "sk_len": 0.3, "shadow_a": 0.40,
             "tint": (1.0, 1.0, 0.95), "tint_a": 0.02, "haze": (0.86, 0.90, 0.94)},
    "dusk": {"top": (0.36, 0.30, 0.52), "bot": (0.98, 0.55, 0.32), "sun": (0.88, 0.46),
             "sun_c": (1.00, 0.55, 0.25), "sun_on": True, "sk_len": 2.0, "shadow_a": 0.48,
             "tint": (1.0, 0.50, 0.30), "tint_a": 0.10, "haze": (0.75, 0.50, 0.48)},
    "night": {"top": (0.04, 0.05, 0.12), "bot": (0.12, 0.14, 0.26), "sun": (0.80, 0.14),
              "sun_c": (0.85, 0.90, 1.00), "sun_on": False, "sk_len": 1.2, "shadow_a": 0.22,
              "tint": (0.10, 0.12, 0.30), "tint_a": 0.40, "haze": (0.20, 0.22, 0.34)},
}

_rng = random.Random(1907)
STARS = [(_rng.random(), _rng.random() * 0.45, 0.5 + _rng.random() * 0.5) for _ in range(30)]
_rng2 = random.Random(2024)
CLOUD_SEEDS = [(_rng2.random(), _rng2.random()) for _ in range(4)]
_rng3 = random.Random(77)
BUSH_SEEDS = [(_rng3.random(), _rng3.random()) for _ in range(14)]


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _pal(tod):
    return PAL.get(tod, PAL["morning"])


def _off(W, cam_x, layer):
    return cam_x * (W / VIEW_M) * PARALLAX[layer]


def _glow(ctx, x, y, r, rgb, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, rgb[0], rgb[1], rgb[2], a)
    g.add_color_stop_rgba(1, rgb[0], rgb[1], rgb[2], 0.0)
    ctx.set_source(g)
    ctx.arc(x, y, r, 0, TAU)
    ctx.fill()


def _shape(ctx, rgb, sx, outline=True, lw=2.0, dark=0.30):
    """Tô hình, viền, rồi phủ mảng tối phẳng ở phía khuất nắng (clip, không gradient)."""
    x1, y1, x2, y2 = ctx.path_extents()
    _c(ctx, rgb)
    ctx.fill_preserve()
    if outline:
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke_preserve()
    if dark > 0 and x2 - x1 > 6:
        ctx.save()
        ctx.clip()
        bw = (x2 - x1) * 0.32
        ctx.rectangle(x1 if sx >= 0.5 else x2 - bw, y1, bw, y2 - y1)
        ctx.set_source_rgba(0.10, 0.05, 0.10, dark)
        ctx.fill()
        ctx.restore()
    ctx.new_path()


def _rect(ctx, x, y, w, h, rgb, sx, outline=True, lw=1.8, dark=0.30):
    ctx.new_path()
    ctx.rectangle(x, y, w, h)
    _shape(ctx, rgb, sx, outline, lw, dark)


def _polyshape(ctx, pts, rgb, sx, outline=True, lw=2.0, dark=0.30):
    ctx.new_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _shape(ctx, rgb, sx, outline, lw, dark)


def _roof(ctx, cx, ey, w, h, rgb, sx, outline=True, detail=True):
    """Mái hai đầu cong, đầu đao vểnh, hàng ngói, dougong và linh thú trên nóc."""
    x0, x1 = cx - w / 2, cx + w / 2
    rg = ey - h
    ctx.new_path()
    ctx.move_to(x0 - 0.12 * w, ey - 0.22 * h)
    ctx.curve_to(x0 + 0.06 * w, ey - 0.04 * h, cx - 0.38 * w, rg + 0.10 * h, cx - 0.18 * w, rg)
    ctx.line_to(cx + 0.18 * w, rg)
    ctx.curve_to(cx + 0.38 * w, rg + 0.10 * h, x1 - 0.06 * w, ey - 0.04 * h, x1 + 0.12 * w, ey - 0.22 * h)
    ctx.line_to(x1 - 0.02 * w, ey)
    ctx.line_to(x0 + 0.02 * w, ey)
    ctx.close_path()
    _shape(ctx, rgb, sx, outline)
    _seg(ctx, (cx - 0.18 * w, rg + 2), (cx + 0.18 * w, rg + 2), 3, shade(rgb, 0.6), outline=False)
    if not detail:
        return
    dk = shade(rgb, 0.68)
    for k in (-0.40, -0.30, -0.20, -0.10, 0.0, 0.10, 0.20, 0.30, 0.40):
        _seg(ctx, (cx + k * w * 1.1, ey - 0.03 * h), (cx + k * w * 0.62, rg + 0.14 * h), 1.0, dk, outline=False)
    for sgn in (-1, 1):
        _seg(ctx, (cx + sgn * 0.12 * w, rg + 2), (cx + sgn * 0.21 * w, rg - 0.07 * h), 3, GOLD, outline=False)
        _seg(ctx, (cx + sgn * 0.56 * w, ey - 0.20 * h), (cx + sgn * 0.60 * w, ey - 0.28 * h), 2.5, GOLD, outline=False)
    n = 6
    for i in range(n):
        xx = x0 + (x1 - x0) * (i + 0.5) / n
        _rect(ctx, xx - 2.5, ey + 1, 5, 4, shade(rgb, 0.85), sx, lw=0.8, dark=0)


def _cast(ctx, x0, x1, gy, h, P, L=None):
    """Bóng đổ trên nền, kéo dài và lệch theo hướng nắng."""
    sk = (0.5 - P["sun"][0]) * 2 * P["sk_len"] * h * 0.6
    d = h * 0.05 if L is None else L
    ctx.new_path()
    ctx.move_to(x0, gy)
    ctx.line_to(x1, gy)
    ctx.line_to(x1 + sk, gy + d)
    ctx.line_to(x0 + sk, gy + d)
    ctx.close_path()
    ctx.set_source_rgba(0.08, 0.05, 0.07, P["shadow_a"])
    ctx.fill()
    ctx.set_source_rgba(0.05, 0.03, 0.05, P["shadow_a"] * 0.8)
    ctx.rectangle(x0 - 2, gy - 1.5, x1 - x0 + 4, 3)
    ctx.fill()


def _tint(ctx, W, H, rgb, a):
    ctx.rectangle(0, 0, W, H)
    _c(ctx, rgb, a)
    ctx.fill()


def _cypress(ctx, x, gy, h, P):
    """Cây bách Đông Á: thân cột thon, tán hình thoi dài, có bóng và điểm sáng."""
    sx = P["sun"][0]
    _cast(ctx, x - h * 0.06, x + h * 0.06, gy, h, P)
    _seg(ctx, (x, gy), (x, gy - h * 0.12), 5, (0.35, 0.24, 0.16))
    top, base = gy - h, gy - h * 0.10
    r = h * 0.09
    left, right = [], []
    for i in range(9):
        t = i / 8
        y = base + (top - base) * t
        w = r * math.sin(math.pi * min(1.0, t * 0.95 + 0.05)) ** 0.8
        left.append((x - w, y))
        right.append((x + w, y))
    pts = left + [(x, top - h * 0.02)] + right[::-1]
    _polyshape(ctx, pts, mix(CYPRESS, (0.35, 0.52, 0.30), 0.15), sx, lw=1.5)
    for k in (0.3, 0.55, 0.8):
        yy = base + (top - base) * k
        _seg(ctx, (x - r * 0.4, yy), (x + r * 0.2, yy + 4), 1.1, shade(CYPRESS, 0.7), outline=False)
        _seg(ctx, (x + r * 0.1, yy - 2), (x + r * 0.5, yy + 2), 1.0, mix(CYPRESS, (0.6, 0.8, 0.5), 0.4), outline=False)


def _lantern(ctx, x, y, P):
    _seg(ctx, (x, y - 40), (x, y), 2, (0.2, 0.12, 0.08), outline=False)
    _glow(ctx, x, y + 6, 30, LANTERN, 0.30)
    _rect(ctx, x - 9, y, 18, 22, RED, P["sun"][0], lw=1.4)
    _seg(ctx, (x - 9, y + 11), (x + 9, y + 11), 1.5, (0.95, 0.75, 0.3), outline=False)


def _throne(ctx, cx, gy, w, h, sx):
    wood = (0.34, 0.20, 0.10)
    _rect(ctx, cx - w * 0.6, gy - h * 0.45, w * 1.2, h * 0.02, GOLD, sx, lw=0.8, dark=0)
    _rect(ctx, cx - w / 2, gy - h * 0.18, w, h * 0.18, wood, sx, lw=1.2, dark=0)
    _rect(ctx, cx - w * 0.36, gy - h * 0.62, w * 0.72, h * 0.46, wood, sx, lw=1.2, dark=0)
    _rect(ctx, cx - w * 0.28, gy - h * 0.40, w * 0.56, h * 0.10, SILK, sx, lw=1.0, dark=0)
    _rect(ctx, cx - w * 0.44, gy - h * 0.92, w * 0.88, h * 0.12, wood, sx, lw=1.2, dark=0)
    _seg(ctx, (cx - w * 0.44, gy - h * 0.86), (cx + w * 0.44, gy - h * 0.86), 1.5, GOLD, outline=False)


def _curtain(ctx, x, y, w, h, sx):
    _polyshape(ctx, [(x, y), (x + w, y), (x + w * 0.85, y + h), (x + w * 0.15, y + h)], SILK, sx, lw=1.2, dark=0)
    _seg(ctx, (x + w * 0.1, y + h * 0.1), (x + w * 0.2, y + h * 0.9), 1.0, GOLD, outline=False)


def _incense(ctx, x, gy, s, sx):
    _polyshape(ctx, [(x - 8 * s, gy - 8 * s), (x + 8 * s, gy - 8 * s), (x + 5 * s, gy - 22 * s),
                     (x - 5 * s, gy - 22 * s)], BRONZE, sx, lw=1.4)
    _rect(ctx, x - 10 * s, gy - 26 * s, 20 * s, 4 * s, BRONZE, sx, lw=1.2, dark=0)
    _rect(ctx, x - 3 * s, gy - 4 * s, 6 * s, 4 * s, BRONZE, sx, lw=1.0, dark=0)
    for i in range(3):
        _circle(ctx, x + (i - 1) * 3 * s, gy - 32 * s - i * 6 * s, 3.5 * s, (0.85, 0.85, 0.85), outline=False)


def _stele(ctx, x, gy, h, sx):
    _rect(ctx, x - h * 0.08, gy - h, h * 0.16, h, STONE, sx, lw=1.4)
    _rect(ctx, x - h * 0.10, gy - h - h * 0.06, h * 0.20, h * 0.06, STONE, sx, lw=1.2, dark=0)
    for i in range(4):
        _seg(ctx, (x - h * 0.04, gy - h * (0.8 - i * 0.18)), (x + h * 0.04, gy - h * (0.8 - i * 0.18)),
             1.0, (0.40, 0.38, 0.34), outline=False)


def _sky(ctx, W, H, t, P):
    g = cairo.LinearGradient(0, 0, 0, H * 0.75)
    g.add_color_stop_rgb(0, *P["top"])
    g.add_color_stop_rgb(1, *P["bot"])
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()
    sx, sy = P["sun"][0] * W, P["sun"][1] * H
    k = H / 600.0
    if P["sun_on"]:
        _glow(ctx, sx, sy, H * 0.30, P["sun_c"], 0.50)
        _circle(ctx, sx, sy, 24 * k, P["sun_c"], outline=False)
    else:
        for x, y, b in STARS:
            a = b * (0.6 + 0.4 * math.sin(TAU * (t * 0.2 + x * 7)))
            ctx.arc(x * W, y * H, 1.4 * k, 0, TAU)
            _c(ctx, (1.0, 1.0, 0.95), a)
            ctx.fill()
        _circle(ctx, sx, sy, 20 * k, P["sun_c"], outline=False)
    cc = mix(P["bot"], (1, 1, 1), 0.18 if P["sun_on"] else 0.08)
    for i, (sx0, sy0) in enumerate(CLOUD_SEEDS):
        base = (sx0 + t * 0.003 * (1 + 0.3 * i)) % 1.3 - 0.15
        cx = base * W
        cy = H * (0.12 + 0.09 * sy0)
        for dx, dy, r in ((0, 0, 24), (28, -8, 18), (-26, -4, 16)):
            _circle(ctx, cx + dx * k, cy + dy * k, r * k, cc, outline=False)


def _far(ctx, W, H, dx, P):
    hy = H * 0.52
    base = mix(P["bot"], (0.42, 0.46, 0.58), 0.55)
    pts = [(-40, H)]
    for x in range(-60, W + 80, 30):
        xw = x + dx
        y = hy - H * (0.05 + 0.04 * math.sin(xw * 0.011 + 0.4) + 0.02 * math.sin(xw * 0.029))
        pts.append((x, y))
    pts.append((W + 80, H))
    _poly(ctx, pts, base, outline=False)
    far_col = mix(base, (0.22, 0.22, 0.30), 0.45)
    k = H / 600.0
    for i in range(0, 4):
        wx = i * W * 0.3 + W * 0.08 - dx
        s = 0.55 + 0.1 * (i % 3)
        _rect(ctx, wx - 26 * s * k, hy - 8 * k - 10 * s * k, 52 * s * k, 40 * s * k, far_col, 0.5, outline=False, dark=0)
        _roof(ctx, wx, hy - 6 * k - 6 * s * k, 90 * s * k, 22 * s * k, far_col, 0.5, outline=False, detail=False)
    tree = mix(base, CYPRESS, 0.55)
    for i, (u, v) in enumerate(BUSH_SEEDS):
        x = (u * (W + 200) - 100 - dx * 0.5) % (W + 200) - 100
        y = hy - H * 0.02 - v * H * 0.03
        r = H * (0.028 + 0.02 * v)
        _circle(ctx, x, y - r * 1.4, r, tree, outline=False)
        _circle(ctx, x + r * 0.5, y - r, r * 0.8, tree, outline=False)
    _tint(ctx, W, H, P["haze"], 0.35)


def _hall(ctx, cx, gy, w, h, P, throne=False):
    sx = P["sun"][0]
    _cast(ctx, cx - w / 2 - 6, cx + w / 2 + 6, gy, h, P, h * 0.12)
    _rect(ctx, cx - w * 0.62, gy - h * 0.06, w * 1.24, h * 0.06, STONE, sx, lw=1.4)
    for i in range(3):
        _rect(ctx, cx - w * (0.18 + 0.02 * i), gy - h * (0.07 + 0.025 * i), w * (0.36 + 0.04 * i), h * 0.025,
              shade(STONE, 1.12 - 0.05 * i), sx, lw=0.9, dark=0.15)
    top = gy - h * 0.55
    _rect(ctx, cx - w / 2, top, w, gy - top - h * 0.06, WALL, sx)
    for i in range(4):
        xx = cx - w * 0.42 + i * w * 0.28
        if abs(xx - cx) < w * 0.14:
            continue
        _rect(ctx, xx, top + h * 0.10, w * 0.12, h * 0.10, shade(WALL, 0.85), sx, lw=1.0, dark=0)
        _seg(ctx, (xx + w * 0.06, top + h * 0.10), (xx + w * 0.06, top + h * 0.20), 1, shade(WALL, 0.6), outline=False)
    dw, dh = w * 0.28, h * 0.36
    _rect(ctx, cx - dw / 2, gy - dh - h * 0.06, dw, dh, DOOR, sx, outline=True, lw=1.4, dark=0)
    if throne:
        _throne(ctx, cx, gy - h * 0.08, w * 0.20, h * 0.34, sx)
        _curtain(ctx, cx - dw / 2 + 2, gy - dh - h * 0.06, dw * 0.22, dh * 0.8, sx)
        _curtain(ctx, cx + dw / 2 - dw * 0.22 - 2, gy - dh - h * 0.06, dw * 0.22, dh * 0.8, sx)
    pw = w * 0.035
    for i in range(7):
        if i == 3:
            continue
        px = cx - w / 2 + w * (i / 6) - pw / 2
        _rect(ctx, px, top, pw, gy - top - h * 0.06, RED, sx, lw=1.6, dark=0.22)
    ey1 = top + h * 0.03
    _roof(ctx, cx, ey1, w * 1.18, h * 0.36, TILE, sx)
    ey2 = top - h * 0.26
    _rect(ctx, cx - w * 0.22, ey2 - h * 0.12, w * 0.44, h * 0.12, WALL, sx, lw=1.6)
    _roof(ctx, cx, ey2, w * 0.62, h * 0.24, TILE, sx)
    _seg(ctx, (cx, ey2 - h * 0.24), (cx, ey2 - h * 0.26), 4, GOLD, outline=False)


def _mid(ctx, W, H, dx, P):
    sx = P["sun"][0]
    gy = H * 0.66
    _polyshape(ctx, [(-60, gy), (W + 60, gy), (W + 90, H * 0.72), (-90, H * 0.72)], EARTH, sx, lw=2.0, dark=0.15)
    # sân đá lát liền khối từ nền đất tới mép khung (che dải trời hở)
    _rect(ctx, -60, H * 0.72, W + 120, H * 0.30, mix(STONE, P["tint"], 0.06), sx, outline=False, dark=0)
    _rect(ctx, -60, H * 0.72, W + 120, H * 0.03, shade(STONE, 0.72), sx, outline=False, dark=0)
    _seg(ctx, (-60, gy - 3), (W + 60, gy - 3), 4, STONE)
    for i in range(12):
        px = -60 + i * (W + 120) / 11
        _rect(ctx, px - 3, gy - 14, 6, 14, STONE, sx, lw=1.0, dark=0.2)
    cxc = W * 0.5 - dx
    _rect(ctx, -60, gy - H * 0.07, W + 120, H * 0.07, WALL, sx, lw=1.6, dark=0.1)
    for x in (W * 0.05 - dx * 0.3, W * 0.95 - dx * 0.3):
        _cypress(ctx, x, gy, H * 0.42, P)
    _hall(ctx, cxc, gy, W * 0.34, H * 0.36, P, throne=True)
    _hall(ctx, W * 0.18 - dx, gy, W * 0.16, H * 0.24, P)
    _hall(ctx, W * 0.82 - dx, gy, W * 0.16, H * 0.24, P)
    _incense(ctx, cxc - W * 0.22, gy, 1.0, sx)
    _incense(ctx, cxc + W * 0.22, gy, 1.0, sx)
    _tint(ctx, W, H, P["tint"], P["tint_a"] * 0.6)


def _near(ctx, W, H, dx, P, t):
    sx = P["sun"][0]
    gy = H * 0.84
    _rect(ctx, -20, gy, W + 40, H - gy + 20, shade(STONE, 0.9), sx, outline=False, dark=0.25)
    _glow(ctx, P["sun"][0] * W, gy + (H - gy) * 0.3, W * 0.45, P["sun_c"], 0.14 if P["sun_on"] else 0.0)
    vy = H * 0.66
    ly = H * 0.73
    lc = shade(STONE, 0.76)
    for i in range(-6, 7):
        bx = W * 0.5 + i * W * 0.22 - dx % (W * 0.22)
        k = (ly - vy) / (H - vy)
        _seg(ctx, (W * 0.5 + (bx - W * 0.5) * k, ly), (bx, H), 1.2, lc, outline=False)
    for j in range(0, 5):
        yy = ly + (H - ly) * (j / 4) ** 1.7
        _seg(ctx, (-20, yy), (W + 20, yy), 1.2, lc, outline=False)
    period = W * 1.2
    ph = dx % period
    for k in range(-1, 2):
        xs = k * period - ph + W * 0.05
        for x in (xs, xs + W * 0.90):
            if -W * 0.12 < x < W * 1.05 and (x < W * 0.16 or x > W * 0.84):
                _cast(ctx, x - W * 0.025, x + W * 0.025, H * 0.97, H * 0.5, P, H * 0.03)
                _rect(ctx, x - W * 0.025, H * 0.04, W * 0.05, H * 0.96, RED, sx, lw=2.2)
                _rect(ctx, x - W * 0.035, H * 0.02, W * 0.07, H * 0.03, TILE, sx, lw=1.6)
                _lantern(ctx, x, H * 0.30, P)
    for u, v in BUSH_SEEDS[:6]:
        x = (u * W * 1.4 - W * 0.2 - dx * 0.2) % (W * 1.4) - W * 0.2
        if W * 0.2 < x < W * 0.8 or x < W * 0.08 or x > W * 0.92:
            continue
        r = H * (0.03 + 0.02 * v)
        _circle(ctx, x, H * 0.94, r, shade(CYPRESS, 0.9), outline=True, lw=1.2)
    _stele(ctx, W * 0.30 - dx % (W * 0.04), H * 0.90, H * 0.14, sx)
    _stele(ctx, W * 0.70 + dx % (W * 0.04), H * 0.90, H * 0.12, sx)
    # bách cận cảnh nằm trong khoảng giữa cột và sân, không đè lên cột
    for x, h in ((W * 0.15 - dx % (W * 0.05), H * 0.50), (W * 0.85 + dx % (W * 0.05), H * 0.44)):
        _cypress(ctx, x, H * 0.93, h, P)
    sway = 2 * math.sin(TAU * t * 0.3)
    _seg(ctx, (W * 0.5 + sway, H), (W * 0.5 + sway * 0.5, H * 0.95), 1, (0.3, 0.3, 0.3), outline=False)
    _tint(ctx, W, H, P["tint"], P["tint_a"] * 0.5)


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh Cung điện Lạc Dương.
    layer: sky | far | mid | near | all ; cam_x: dịch máy (m) ; tod: dawn|morning|noon|dusk|night."""
    P = _pal(tod)
    names = META["layers"] if layer == "all" else [layer]
    for name in META["layers"]:
        if name not in names:
            continue
        dx = _off(W, cam_x, name)
        ctx.save()
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        if name == "sky":
            _sky(ctx, W, H, t, P)
        elif name == "far":
            _far(ctx, W, H, dx, P)
        elif name == "mid":
            _mid(ctx, W, H, dx, P)
        elif name == "near":
            _near(ctx, W, H, dx, P, t)
        ctx.restore()
