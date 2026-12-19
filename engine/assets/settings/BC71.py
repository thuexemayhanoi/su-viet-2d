# -*- coding: utf-8 -*-
"""Bối cảnh 'Đồn Ngọc Hồi' (BC71): đồn lũy phía Thanh giữ Ngọc Hồi, 1789.
Phong cách cắt giấy 2D bằng cairo, ba lớp thị sai (far 5%, mid 25%, near 100%).
Không đọc file, không mạng, không random toàn cục: mọi ngẫu nhiên đi qua Random(seed) cố định."""
import math
import random

import cairo

META = {"id": "BC71", "ten": "Đồn Ngọc Hồi", "layers": ["sky", "far", "mid", "near"]}

OUTLINE = (0.10, 0.07, 0.05)
PX_PER_M = 30.0
PARALLAX = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}

_RNG = random.Random(71)
CLOUDS = [(_RNG.random(), 0.06 + 0.22 * _RNG.random(), 0.6 + 0.7 * _RNG.random()) for _ in range(7)]
SMOKE = [(_RNG.uniform(-0.25, 0.25), _RNG.random(), 0.6 + 0.8 * _RNG.random()) for _ in range(12)]
TUFTS = [(i * 34 + _RNG.uniform(-12, 12), _RNG.uniform(0.6, 1.2), _RNG.random()) for i in range(200)]
STAKES = [0.05 + 0.035 * _RNG.random() for _ in range(500)]
HILL_JIT = [_RNG.uniform(0.8, 1.2) for _ in range(40)]

WOOD = (0.42, 0.28, 0.16)
BAMBOO = (0.66, 0.62, 0.30)
EARTH = (0.62, 0.50, 0.34)
ROOF = (0.20, 0.16, 0.14)
QING_YELLOW = (0.92, 0.76, 0.20)
QING_TRIM = (0.45, 0.10, 0.08)
FIELD = (0.50, 0.60, 0.30)
GRASS = (0.38, 0.46, 0.20)

# Bảng ánh sáng theo giờ: trời (trên, dưới), vị trí mặt trời (x, độ cao), màu nắng,
# ambient, tint, hệ số dài bóng, màu sương mù xa.
TOD = {
    "dawn": dict(top=(0.30, 0.34, 0.50), bot=(0.98, 0.72, 0.52), sun=(0.12, 0.10), sun_c=(1.0, 0.70, 0.45),
                 sun_on=True, amb=0.80, tint=(1.0, 0.90, 0.85), shadow=2.4, fog=(0.90, 0.72, 0.60)),
    "morning": dict(top=(0.42, 0.64, 0.86), bot=(0.86, 0.90, 0.90), sun=(0.25, 0.30), sun_c=(1.0, 0.96, 0.85),
                    sun_on=True, amb=0.95, tint=(1.0, 1.0, 0.97), shadow=1.5, fog=(0.82, 0.86, 0.86)),
    "noon": dict(top=(0.36, 0.60, 0.90), bot=(0.78, 0.88, 0.96), sun=(0.50, 0.08), sun_c=(1.0, 1.0, 0.95),
                 sun_on=True, amb=1.0, tint=(1.0, 1.0, 1.0), shadow=0.45, fog=(0.76, 0.84, 0.90)),
    "dusk": dict(top=(0.24, 0.20, 0.40), bot=(0.95, 0.50, 0.28), sun=(0.88, 0.12), sun_c=(1.0, 0.55, 0.25),
                 sun_on=True, amb=0.75, tint=(1.0, 0.80, 0.70), shadow=2.6, fog=(0.85, 0.52, 0.40)),
    "night": dict(top=(0.04, 0.06, 0.14), bot=(0.12, 0.14, 0.26), sun=(0.50, 0.18), sun_c=(0.75, 0.82, 0.95),
                  sun_on=False, amb=0.38, tint=(0.70, 0.78, 1.0), shadow=1.0, fog=(0.16, 0.18, 0.30)),
}


# ---------------------------------------------------------------- tiện ích
def _tod(name):
    return TOD.get(name, TOD["morning"])


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _lit(rgb, p, fog=0.0):
    c = tuple(min(1.0, rgb[i] * p["amb"] * p["tint"][i]) for i in range(3))
    return _mix(c, p["fog"], fog) if fog else c


def _sdir(p):
    """Bóng đổ đi ngược phía mặt trời: nắng từ trái -> bóng sang phải (+1)."""
    return 1 if p["sun"][0] <= 0.5 else -1


def _col(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _poly(ctx, pts, rgb, outline=True, lw=1.4, alpha=1.0):
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    _col(ctx, rgb, alpha)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _col(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _rect(ctx, x, y, w, h, rgb, outline=True, alpha=1.0):
    _poly(ctx, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], rgb, outline, alpha=alpha)


def _seg(ctx, p, q, w, rgb, alpha=1.0):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(w)
    _col(ctx, rgb, alpha)
    ctx.move_to(*p)
    ctx.line_to(*q)
    ctx.stroke()


def _circle(ctx, x, y, r, rgb, alpha=1.0, outline=False):
    ctx.arc(x, y, r, 0, math.tau)
    _col(ctx, rgb, alpha)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(1.2)
        _col(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _box(ctx, x, y, w, h, rgb, p, sdir):
    """Hộp phẳng hai mặt: mặt tối nằm phía bóng đổ."""
    _rect(ctx, x, y, w, h, _lit(rgb, p))
    dw = w * 0.22
    dx = x + w - dw if sdir > 0 else x
    _rect(ctx, dx, y, dw, h, _lit(_mix(rgb, (0, 0, 0), 0.28), p), outline=False)


def _roof(ctx, x, y, w, hh, p):
    """Mái hai tầng đơn giản, đuôi cong nhẹ."""
    pts = [(x - 0.15 * w, y + 0.4 * hh), (x + 0.1 * w, y), (x + 0.9 * w, y),
           (x + 1.15 * w, y + 0.4 * hh), (x + 0.85 * w, y + hh), (x + 0.15 * w, y + hh)]
    _poly(ctx, pts, _lit(ROOF, p))


def _shadow(ctx, x0, x1, gy, height, p, alpha=0.35):
    """Bóng đổ phẳng trên mặt đất / mặt sàn, dài theo độ cao và giờ trong ngày."""
    if not p["sun_on"]:
        alpha *= 0.5
    L = _sdir(p) * height * p["shadow"]
    _poly(ctx, [(x0, gy), (x1, gy), (x1 + L, gy + 6), (x0 + L, gy + 6)], (0.05, 0.04, 0.03),
          outline=False, alpha=alpha)


def _flag(ctx, px, py, h, t, p, phase=0.0):
    """Cờ vàng Thanh có viền đỏ sẫm, phất theo t."""
    top = (px, py - h)
    _seg(ctx, (px, py), top, 2.5, WOOD)
    w = math.sin(t * 3.0 + phase) * 5
    pts_top = [(top[0] + i * 6, top[1] + w * math.sin(i * 0.8)) for i in range(7)]
    pts_bot = [(top[0] + i * 6, top[1] + 30 + w * math.cos(i * 0.8)) for i in range(6, -1, -1)]
    _poly(ctx, pts_top + pts_bot, _lit(QING_YELLOW, p))
    _seg(ctx, (top[0], top[1] + 28 + w), (top[0] + 36, top[1] + 28 + w), 2, QING_TRIM)


# ---------------------------------------------------------------- lớp sky
def _sky(ctx, W, H, t, p):
    g = cairo.LinearGradient(0, 0, 0, H * 0.75)
    g.add_color_stop_rgb(0, *_lit(p["top"], p))
    g.add_color_stop_rgb(1, *_lit(p["bot"], p))
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()

    sx = p["sun"][0] * W
    sy = H * (0.52 - p["sun"][1] * 0.45)
    R = H * (0.06 if p["sun_on"] else 0.035)
    glow = cairo.RadialGradient(sx, sy, 0, sx, sy, R * 6)
    glow.add_color_stop_rgba(0, *p["sun_c"], 0.55 if p["sun_on"] else 0.25)
    glow.add_color_stop_rgba(1, *p["sun_c"], 0.0)
    ctx.set_source(glow)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()
    _circle(ctx, sx, sy, R, p["sun_c"], alpha=1.0)

    cloud_col = _lit((1.0, 1.0, 1.0), p, fog=0.1)
    for u, y, s in CLOUDS:
        span = W * 1.5
        x = (u * span + t * 10 * s) % span - W * 0.25
        yy = y * H
        for dx, dy, r in ((0, 0, 22), (26, -6, 28), (54, 0, 20)):
            _circle(ctx, x + dx * s, yy + dy * s, r * s, cloud_col, alpha=0.8)


# ---------------------------------------------------------------- lớp far
def _far(ctx, W, H, off, p):
    base = 0.56 * H
    fog = 0.55
    for band, (amp, col, dy) in enumerate(((34, (0.40, 0.50, 0.44), 0), (22, (0.34, 0.44, 0.40), 14))):
        pts = []
        x = -40.0
        while x <= W + 40:
            xw = x - off * (1 + band * 0.4)
            h = amp * math.sin(xw * 0.004 + 1.3 + band) + 16 * math.sin(xw * 0.011 + 0.4) \
                + 8 * math.sin(xw * 0.027 + band)
            pts.append((x, base + dy - h - 20))
            x += 12
        pts += [(W + 40, H), (-40, H)]
        _poly(ctx, pts, _lit(col, p, fog=fog + 0.15 * band), outline=False)

    # cụm cây xa, khoảng đều theo thế giới
    for i in range(40):
        xw = i * 52 + HILL_JIT[i % 40] * 18
        xs = xw + off * 1.0
        if -30 < xs < W + 30:
            yy = base - 20 - 10 * math.sin(xw * 0.01)
            _circle(ctx, xs, yy - 6, 9 + (i % 3) * 2, _lit((0.28, 0.38, 0.30), p, fog=0.6))


# ---------------------------------------------------------------- lớp mid (đồn)
def _mid(ctx, W, H, off, t, p):
    sd = _sdir(p)
    cx = W * 0.5 + off
    FW = W * 1.1
    L, R = cx - FW / 2, cx + FW / 2
    GY = 0.74 * H          # chân lũy
    YT = 0.60 * H          # mặt trên lũy đất

    # ruộng đồng phía trước đồn
    _rect(ctx, L - 60, GY, FW + 120, H - GY, _lit(FIELD, p), outline=False)
    for i in range(6):
        yy = GY + 0.04 * H + i * 0.035 * H
        _seg(ctx, (L - 60 + (i * 97) % 200, yy), (L - 60 + (i * 97) % 200 + 140, yy + 2), 2,
             _lit((0.70, 0.78, 0.82), p, fog=0.2), alpha=0.6)

    # lũy đất nện (hình thang) với bóng đổ
    _shadow(ctx, L, R, GY, 0.12 * H, p, alpha=0.25)
    _poly(ctx, [(L, GY), (L + 0.05 * W, YT), (R - 0.05 * W, YT), (R, GY)], _lit(EARTH, p))
    _seg(ctx, (L + 0.05 * W, YT + 2), (R - 0.05 * W, YT + 2), 4, _lit((0.78, 0.66, 0.46), p))
    _seg(ctx, (L + 0.02 * W, GY - 6), (R - 0.02 * W, GY - 6), 6, _lit((0.45, 0.36, 0.24), p), alpha=0.5)

    # hàng rào tre nhọn trên mặt lũy
    x = L + 0.05 * W
    i = 0
    while x < R - 0.05 * W:
        hgt = STAKES[i % len(STAKES)] * H
        _poly(ctx, [(x - 3, YT), (x + 3, YT), (x, YT - hgt)], _lit(BAMBOO, p), lw=1.0)
        x += 9
        i += 1

    # cổng gỗ có mái ở giữa
    gw = 0.10 * W
    gx = cx - gw / 2
    _shadow(ctx, gx - 10, gx + gw + 10, YT, 0.16 * H, p, alpha=0.3)
    _box(ctx, gx, YT - 0.12 * H, gw, 0.12 * H, WOOD, p, sd)
    _rect(ctx, gx + gw * 0.35, YT - 0.07 * H, gw * 0.30, 0.07 * H, _lit((0.12, 0.08, 0.05), p), outline=False)
    _roof(ctx, gx - 0.04 * W, YT - 0.16 * H, gw * 1.08, 0.04 * H, p)
    _roof(ctx, gx + 0.02 * W, YT - 0.23 * H, gw * 0.85, 0.05 * H, p)

    # tháp canh hai bên
    tw = 0.07 * W
    th = 0.22 * H
    for tx in (L + 0.08 * W, R - 0.08 * W - tw):
        _shadow(ctx, tx, tx + tw, YT, th, p, alpha=0.3)
        _box(ctx, tx, YT - th, tw, th, WOOD, p, sd)
        for k in range(2):
            _rect(ctx, tx + tw * 0.3, YT - th + 0.06 * H + k * 0.07 * H, tw * 0.4, 0.035 * H,
                  _lit((0.10, 0.07, 0.05), p), outline=False)
        _roof(ctx, tx - tw * 0.1, YT - th - 0.04 * H, tw * 1.2, 0.05 * H, p)
        _roof(ctx, tx + tw * 0.05, YT - th - 0.11 * H, tw * 0.9, 0.05 * H, p)
        _flag(ctx, tx + tw * 0.5, YT - th - 0.14 * H, 0.09 * H, t, p, phase=tx * 0.01)

    # lỗ châu mai và nòng súng
    flash_idx = int(t * 0.6) % 5
    for i in range(5):
        ex = L + 0.20 * W + i * 0.13 * W
        ey = YT + 0.07 * H
        _rect(ctx, ex, ey, 0.035 * W, 0.03 * H, (0.08, 0.06, 0.05), outline=False)
        _seg(ctx, (ex + 0.03 * W, ey + 0.012 * H), (ex + 0.07 * W, ey + 0.006 * H), 5, _lit((0.15, 0.15, 0.16), p))
        if i == flash_idx and p["sun_on"] is not None and (t * 0.6) % 1 < 0.12:
            _circle(ctx, ex + 0.08 * W, ey + 0.008 * H, 0.012 * H, (1.0, 0.85, 0.35), alpha=0.9)

    # khói súng bốc lên, trôi theo thời gian
    smoke_col = _lit((0.85, 0.84, 0.82), p, fog=0.1)
    for dxf, phase, size in SMOKE:
        ph = (phase + t * 0.07) % 1.0
        sxp = cx + dxf * W * 0.6 + ph * 0.12 * W
        syp = YT - 0.05 * H - ph * 0.30 * H
        r = (0.025 + 0.06 * ph) * H * size
        _circle(ctx, sxp, syp, r, smoke_col, alpha=0.55 * (1 - ph))


# ---------------------------------------------------------------- lớp near
def _near(ctx, W, H, off, t, p):
    gy = 0.90 * H
    _rect(ctx, -40, gy, W + 80, H - gy + 4, _lit(GRASS, p), outline=False)
    _seg(ctx, (-40, gy + 0.05 * H), (W + 40, gy + 0.05 * H), 10, _lit((0.42, 0.34, 0.22), p), alpha=0.8)

    # bụi cỏ đều theo thế giới (chỉ phía dưới 0.90H)
    for wx, hs, r in TUFTS:
        xs = wx + off
        if -20 < xs < W + 20:
            yb = gy + 0.015 * H + (r * 0.035 * H)
            hh = (0.02 + 0.02 * hs) * H
            sway = math.sin(t * 1.5 + r * 6) * 2
            for k in (-1, 0, 1):
                _seg(ctx, (xs, yb), (xs + k * 5 + sway, yb - hh), 2, _lit((0.30, 0.40, 0.16), p))

    # cỏ cao chỉ ở hai mép màn hình, không chắn vùng nhân vật
    for wx, hs, r in TUFTS[::3]:
        xs = wx + off
        if xs < 0.12 * W or xs > 0.88 * W:
            if -20 < xs < W + 20:
                hh = (0.12 + 0.14 * hs) * H
                sway = math.sin(t * 1.2 + wx * 0.05) * 6
                _seg(ctx, (xs, gy + 0.03 * H), (xs + sway, gy + 0.03 * H - hh), 3,
                     _lit((0.28, 0.36, 0.14), p))

    # vài hòn đá cuội ở đường đất phía trước
    for i in range(6):
        xs = (i * 210 + 60) % W + off * 0.0
        _circle(ctx, xs, H * 0.97, 0.012 * H, _lit((0.50, 0.46, 0.40), p), outline=True)


# ---------------------------------------------------------------- điểm vào
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC71. layer: sky|far|mid|near|all; cam_x: độ lệch máy quay (m); tod: giờ trong ngày."""
    p = _tod(tod)
    names = META["layers"] if layer == "all" else ([layer] if layer in META["layers"] else [])
    for name in names:
        ctx.save()
        off = -cam_x * PX_PER_M * PARALLAX[name]
        if name == "sky":
            _sky(ctx, W, H, t, p)
        elif name == "far":
            _far(ctx, W, H, off, p)
        elif name == "mid":
            _mid(ctx, W, H, off, t, p)
        elif name == "near":
            _near(ctx, W, H, off, t, p)
        ctx.restore()
