# -*- coding: utf-8 -*-
"""BC07 - Cung điện Lạc Dương (Triều Hán), nội cảnh ban ngày, phong cách cắt giấy có chiều sâu.

Khung W x H pixel, vẽ bằng pycairo. Các lớp: sky, far, mid, near.
Thị sai: far 5%, mid 25%, near 100% của dịch chuyển máy quay (cam_x tính bằng mét, khung rộng 40 m).
Lớp near chừa khoảng giữa dưới (40-90% chiều cao) để nhân vật đứng.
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
CYPRESS = (0.14, 0.32, 0.20)
DOOR = (0.25, 0.14, 0.08)
LANTERN = (0.95, 0.45, 0.18)

# Bảng màu và ánh sáng theo giờ. sun/moon: vị trí theo tỉ lệ (x, y) của khung.
# sk_len: độ dài bóng (lớn = bóng dài); sun_x quyết định hướng bóng và mặt được chiếu sáng.
PAL = {
    "dawn": {"top": (0.30, 0.36, 0.55), "bot": (0.98, 0.72, 0.50), "sun": (0.12, 0.46),
             "sun_c": (1.00, 0.70, 0.40), "sun_on": True, "sk_len": 2.0, "shadow_a": 0.30,
             "tint": (1.0, 0.60, 0.40), "tint_a": 0.10, "haze": (0.70, 0.62, 0.66)},
    "morning": {"top": (0.42, 0.64, 0.86), "bot": (0.92, 0.94, 0.90), "sun": (0.22, 0.18),
                "sun_c": (1.00, 0.96, 0.80), "sun_on": True, "sk_len": 1.0, "shadow_a": 0.26,
                "tint": (1.0, 0.90, 0.70), "tint_a": 0.04, "haze": (0.82, 0.84, 0.86)},
    "noon": {"top": (0.35, 0.62, 0.92), "bot": (0.85, 0.93, 0.98), "sun": (0.50, 0.06),
             "sun_c": (1.00, 1.00, 0.92), "sun_on": True, "sk_len": 0.3, "shadow_a": 0.22,
             "tint": (1.0, 1.0, 0.95), "tint_a": 0.02, "haze": (0.86, 0.90, 0.94)},
    "dusk": {"top": (0.36, 0.30, 0.52), "bot": (0.98, 0.55, 0.32), "sun": (0.88, 0.46),
             "sun_c": (1.00, 0.55, 0.25), "sun_on": True, "sk_len": 2.0, "shadow_a": 0.32,
             "tint": (1.0, 0.50, 0.30), "tint_a": 0.12, "haze": (0.75, 0.50, 0.48)},
    "night": {"top": (0.04, 0.05, 0.12), "bot": (0.12, 0.14, 0.26), "sun": (0.80, 0.14),
              "sun_c": (0.85, 0.90, 1.00), "sun_on": False, "sk_len": 1.2, "shadow_a": 0.14,
              "tint": (0.10, 0.12, 0.30), "tint_a": 0.45, "haze": (0.20, 0.22, 0.34)},
}

_rng = random.Random(1907)
STARS = [(_rng.random(), _rng.random() * 0.45, 0.5 + _rng.random() * 0.5) for _ in range(60)]
_rng2 = random.Random(2024)
CLOUD_SEEDS = [(_rng2.random(), _rng2.random()) for _ in range(6)]


# ---------------------------------------------------------------- tiện ích
def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _pal(tod):
    return PAL.get(tod, PAL["morning"])


def _off(W, cam_x, layer):
    """Dịch chuyển theo pixel của một lớp (đã nhân thị sai)."""
    return cam_x * (W / VIEW_M) * PARALLAX[layer]


def _glow(ctx, x, y, r, rgb, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, rgb[0], rgb[1], rgb[2], a)
    g.add_color_stop_rgba(1, rgb[0], rgb[1], rgb[2], 0.0)
    ctx.set_source(g)
    ctx.arc(x, y, r, 0, TAU)
    ctx.fill()


def _shape(ctx, rgb, sx, outline=True, lw=2.0, dark=0.28):
    """Tô đường đi hiện tại, đổ bóng nửa khối (phía không được chiếu sáng), rồi vẽ viền.
    sx: vị trí x (tỉ lệ) của nguồn sáng chính; sx < 0.5 nghĩa là sáng từ trái, mặt phải tối."""
    path = ctx.copy_path()
    x1, y1, x2, y2 = ctx.path_extents()
    xm = (x1 + x2) / 2
    _c(ctx, rgb)
    ctx.fill_preserve()
    ctx.save()
    ctx.clip()
    if sx < 0.5:
        ctx.rectangle(xm, y1 - 5, x2 - xm + 10, y2 - y1 + 10)
    else:
        ctx.rectangle(x1 - 10, y1 - 5, xm - x1 + 10, y2 - y1 + 10)
    _c(ctx, (0.10, 0.05, 0.10), dark)
    ctx.fill()
    ctx.restore()
    ctx.append_path(path)
    if outline:
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.new_path()


def _rect(ctx, x, y, w, h, rgb, sx, outline=True, lw=1.8):
    ctx.new_path()
    ctx.rectangle(x, y, w, h)
    _shape(ctx, rgb, sx, outline, lw)


def _polyshape(ctx, pts, rgb, sx, outline=True, lw=2.0):
    ctx.new_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _shape(ctx, rgb, sx, outline, lw)


def _roof(ctx, cx, ey, w, h, rgb, sx, outline=True):
    """Mái ngói hai đầu cong: ey là mép mái (đáy), h là chiều cao mái, w là bề rộng tại mép."""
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


def _cast(ctx, x0, x1, gy, h, P):
    """Bóng đổ trên nền: đi theo hướng nắng, dài theo độ cao vật."""
    sk = (0.5 - P["sun"][0]) * 2 * P["sk_len"] * h * 0.8
    ctx.new_path()
    ctx.move_to(x0, gy)
    ctx.line_to(x1, gy)
    ctx.line_to(x1 + sk, gy + h * 0.05)
    ctx.line_to(x0 + sk, gy + h * 0.05)
    ctx.close_path()
    ctx.set_source_rgba(0.08, 0.05, 0.07, P["shadow_a"])
    ctx.fill()


def _tint(ctx, W, H, P):
    ctx.rectangle(0, 0, W, H)
    _c(ctx, P["tint"], P["tint_a"])
    ctx.fill()


def _cypress(ctx, x, gy, h, P):
    sx = P["sun"][0]
    _cast(ctx, x - h * 0.1, x + h * 0.1, gy, h * 0.6, P)
    _seg(ctx, (x, gy), (x, gy - h * 0.25), 6, (0.35, 0.24, 0.16))
    for k in range(4):
        yb = gy - h * (0.22 + k * 0.2)
        r = h * (0.20 - k * 0.035)
        _polyshape(ctx, [(x, yb - h * 0.22), (x + r, yb), (x, yb + h * 0.02), (x - r, yb)],
                   mix(CYPRESS, (0.3, 0.5, 0.3), k * 0.08), sx, lw=1.6)


def _lantern(ctx, x, y, P):
    _seg(ctx, (x, y - 40), (x, y), 2, (0.2, 0.12, 0.08), outline=False)
    _glow(ctx, x, y + 6, 36, LANTERN, 0.35)
    _rect(ctx, x - 9, y, 18, 22, RED, P["sun"][0], lw=1.4)
    _seg(ctx, (x - 9, y + 11), (x + 9, y + 11), 1.5, (0.95, 0.75, 0.3), outline=False)


# ---------------------------------------------------------------- sky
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
        _glow(ctx, sx, sy, H * 0.32, P["sun_c"], 0.55)
        _circle(ctx, sx, sy, 26 * k, P["sun_c"], outline=False)
    else:
        for x, y, b in STARS:
            a = b * (0.6 + 0.4 * math.sin(TAU * (t * 0.2 + x * 7)))
            ctx.arc(x * W, y * H, 1.5 * k, 0, TAU)
            _c(ctx, (1.0, 1.0, 0.95), a)
            ctx.fill()
        _glow(ctx, sx, sy, H * 0.22, P["sun_c"], 0.35)
        _circle(ctx, sx, sy, 22 * k, P["sun_c"], outline=False)
    cc = mix(P["bot"], (1, 1, 1), 0.18 if P["sun_on"] else 0.08)
    for i, (sx0, sy0) in enumerate(CLOUD_SEEDS):
        base = (sx0 + t * 0.003 * (1 + 0.3 * i)) % 1.3 - 0.15
        cx = base * W
        cy = H * (0.12 + 0.09 * sy0)
        for dx, dy, r in ((0, 0, 26), (30, -8, 20), (-28, -4, 18), (8, -18, 16)):
            _circle(ctx, cx + dx * k, cy + dy * k, r * k, cc, outline=False)


# ---------------------------------------------------------------- far
def _far(ctx, W, H, dx, P):
    hy = H * 0.52
    base = mix(P["bot"], (0.42, 0.46, 0.58), 0.55)
    pts = [(-40, H)]
    for x in range(-60, W + 80, 20):
        xw = x + dx
        y = hy - H * (0.05 + 0.04 * math.sin(xw * 0.011 + 0.4) + 0.02 * math.sin(xw * 0.029)
                      + 0.01 * math.sin(xw * 0.071))
        pts.append((x, y))
    pts.append((W + 80, H))
    _poly(ctx, pts, base, outline=False)
    far_col = mix(base, (0.22, 0.22, 0.30), 0.45)
    k = H / 600.0
    for i in range(-1, 7):
        wx = i * W * 0.24 + W * 0.06 - dx
        s = 0.55 + 0.1 * (i % 3)
        _rect(ctx, wx - 26 * s * k, hy - 8 * k - 10 * s * k, 52 * s * k, 40 * s * k, far_col, 0.5, outline=False)
        _roof(ctx, wx, hy - 6 * k - 6 * s * k, 90 * s * k, 22 * s * k, far_col, 0.5, outline=False)
    _tint(ctx, W, H, dict(P, tint=P["haze"], tint_a=0.35))


# ---------------------------------------------------------------- mid
def _hall(ctx, cx, gy, w, h, P):
    sx = P["sun"][0]
    _cast(ctx, cx - w / 2, cx + w / 2, gy, h, P)
    top = gy - h * 0.55
    _rect(ctx, cx - w / 2, top, w, h * 0.55, WALL, sx)
    _rect(ctx, cx - w * 0.12, gy - h * 0.30, w * 0.24, h * 0.30, DOOR, sx, outline=False)
    pw = w * 0.035
    for i in range(7):
        if i == 3:
            continue
        px = cx - w / 2 + w * (i / 6) - pw / 2
        _rect(ctx, px, top, pw, gy - top, RED, sx, lw=1.6)
    ey1 = top + h * 0.03
    _roof(ctx, cx, ey1, w * 1.18, h * 0.36, TILE, sx)
    ey2 = top - h * 0.26
    _rect(ctx, cx - w * 0.22, ey2 - h * 0.12, w * 0.44, h * 0.12, WALL, sx, lw=1.6)
    _roof(ctx, cx, ey2, w * 0.62, h * 0.24, TILE, sx)
    _seg(ctx, (cx, ey2 - h * 0.24), (cx, ey2 - h * 0.26), 4, (0.82, 0.62, 0.22), outline=False)


def _mid(ctx, W, H, dx, P):
    sx = P["sun"][0]
    gy = H * 0.66
    # đài đất nện và lan can đá
    _polyshape(ctx, [(-60, gy), (W + 60, gy), (W + 90, H * 0.72), (-90, H * 0.72)], EARTH, sx, lw=2.0)
    _seg(ctx, (-60, gy - 3), (W + 60, gy - 3), 4, STONE)
    for i in range(23):
        px = -60 + i * (W + 120) / 22
        _rect(ctx, px - 3, gy - 14, 6, 14, STONE, sx, lw=1.0)
    # tường nối và cổng
    cxc = W * 0.5 - dx
    _rect(ctx, -60, gy - H * 0.07, W + 120, H * 0.07, WALL, sx, lw=1.6)
    _hall(ctx, cxc, gy, W * 0.34, H * 0.36, P)
    _hall(ctx, W * 0.18 - dx, gy, W * 0.16, H * 0.24, P)
    _hall(ctx, W * 0.82 - dx, gy, W * 0.16, H * 0.24, P)
    _tint(ctx, W, H, dict(P, tint_a=P["tint_a"] * 0.6))


# ---------------------------------------------------------------- near
def _near(ctx, W, H, dx, P, t):
    sx = P["sun"][0]
    gy = H * 0.84
    # nền lát đá, đường vân hội tụ về điểm tụ
    _rect(ctx, -20, gy, W + 40, H - gy + 20, STONE, sx, outline=False)
    vp = (W * 0.5, H * 0.62)
    for i in range(-8, 9):
        bx = W * 0.5 + i * W * 0.16 - dx % (W * 0.16)
        _seg(ctx, vp, (bx, H), 1.3, shade(STONE, 0.78), outline=False)
    for j in range(1, 5):
        yy = gy + (H - gy) * (j / 5) ** 1.6
        _seg(ctx, (-20, yy), (W + 20, yy), 1.3, shade(STONE, 0.8), outline=False)
    # cột đỏ lớn ở hai mép (đếm theo chu kỳ để lặp khi máy quay di chuyển)
    period = W * 1.2
    ph = dx % period
    for k in range(-1, 3):
        xs = k * period - ph + W * 0.05
        for x in (xs, xs + W * 0.90):
            if -W * 0.12 < x < W * 1.05:
                if x < W * 0.16 or x > W * 0.84:
                    _cast(ctx, x - W * 0.025, x + W * 0.025, H, H * 0.9, P)
                    _rect(ctx, x - W * 0.025, H * 0.04, W * 0.05, H * 0.96, RED, sx, lw=2.2)
                    _rect(ctx, x - W * 0.035, H * 0.02, W * 0.07, H * 0.03, TILE, sx, lw=1.6)
                    _lantern(ctx, x, H * 0.30, P)
    # cây bách hai bên
    for x, h in ((W * 0.02 - dx % (W * 0.06), H * 0.55), (W * 0.97 - dx % (W * 0.06), H * 0.48)):
        if x < W * 0.14 or x > W * 0.86:
            _cypress(ctx, x, H * 0.92, h, P)
    # bóng nhẹ theo gió (cỏ đá)
    sway = 2 * math.sin(TAU * t * 0.3)
    _seg(ctx, (W * 0.5 + sway, H), (W * 0.5 + sway * 0.5, H * 0.95), 1, (0.3, 0.3, 0.3), outline=False)
    _tint(ctx, W, H, dict(P, tint_a=P["tint_a"] * 0.5))


# ---------------------------------------------------------------- API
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
