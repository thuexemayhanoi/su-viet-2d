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
CLOUDS = [(_RNG.random(), 0.06 + 0.22 * _RNG.random(), 0.6 + 0.7 * _RNG.random()) for _ in range(6)]
SMOKE = [(_RNG.uniform(-0.25, 0.25), _RNG.random(), 0.6 + 0.8 * _RNG.random()) for _ in range(7)]
TUFTS = [(i * 55 + _RNG.uniform(-14, 14), _RNG.uniform(0.6, 1.2), _RNG.random()) for i in range(120)]
STAKES = [0.04 + 0.03 * _RNG.random() for _ in range(300)]
HILL_JIT = [_RNG.uniform(0.8, 1.2) for _ in range(40)]

WOOD = (0.42, 0.28, 0.16)
BAMBOO = (0.66, 0.62, 0.30)
EARTH = (0.62, 0.50, 0.34)
ROOF = (0.20, 0.16, 0.14)
QING_YELLOW = (0.92, 0.76, 0.20)
QING_TRIM = (0.45, 0.10, 0.08)
FIELD = (0.50, 0.60, 0.30)
GRASS = (0.38, 0.46, 0.20)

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
    return 1 if p["sun"][0] <= 0.5 else -1


def _glow(p):
    """Cường độ đèn lồng: sáng khi trời tối."""
    return max(0.0, min(1.0, (0.9 - p["amb"]) * 3.0))


def _col(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()


def _poly(ctx, pts, rgb, outline=True, lw=1.4, alpha=1.0):
    _path(ctx, pts)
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
    """Hộp hai mặt: mặt tối phía bóng, viền sáng phía mặt trời, thớ gỗ dọc."""
    _rect(ctx, x, y, w, h, _lit(rgb, p))
    dw = w * 0.24
    dx = x + w - dw if sdir > 0 else x
    _rect(ctx, dx, y, dw, h, _lit(_mix(rgb, (0, 0, 0), 0.32), p), outline=False)
    lx = x + 1.5 if sdir > 0 else x + w - 1.5
    _seg(ctx, (lx, y + 2), (lx, y + h - 1), 1.5, _lit(_mix(rgb, p["sun_c"], 0.45), p), alpha=0.8)
    ctx.set_line_width(0.8)
    _col(ctx, _mix(rgb, (0, 0, 0), 0.4), 0.5)
    n = max(2, int(w / 9))
    for i in range(1, n):
        ctx.move_to(x + w * i / n, y)
        ctx.line_to(x + w * i / n, y + h)
    ctx.stroke()


def _roof(ctx, x, y, w, hh, p, sdir=1):
    """Mái ngói đuôi cong vút, có sống mái và mặt dưới tối."""
    pts = [(x - 0.18 * w, y + 0.2 * hh), (x - 0.05 * w, y + 0.45 * hh), (x + 0.1 * w, y), (x + 0.9 * w, y),
           (x + 1.05 * w, y + 0.45 * hh), (x + 1.18 * w, y + 0.2 * hh), (x + 0.88 * w, y + hh),
           (x + 0.12 * w, y + hh)]
    _poly(ctx, pts, _lit(ROOF, p))
    _seg(ctx, (x + 0.1 * w, y + 1.5), (x + 0.9 * w, y + 1.5), 2, _lit((0.42, 0.32, 0.26), p), alpha=0.8)
    _seg(ctx, (x + 0.12 * w, y + hh - 2), (x + 0.88 * w, y + hh - 2), 2, _lit((0.07, 0.05, 0.04), p))


def _shadow(ctx, x0, x1, gy, height, p, alpha=0.35):
    if not p["sun_on"]:
        alpha *= 0.5
    L = _sdir(p) * height * p["shadow"]
    _poly(ctx, [(x0, gy), (x1, gy), (x1 + L, gy + 7), (x0 + L, gy + 7)], (0.05, 0.04, 0.03),
          outline=False, alpha=alpha)


def _lantern(ctx, x, y, s, p, t):
    g = _glow(p)
    _seg(ctx, (x, y - s * 1.6), (x, y), 1.2, OUTLINE)
    if g > 0:
        gl = cairo.RadialGradient(x, y + s, 0, x, y + s, s * 5)
        gl.add_color_stop_rgba(0, 1.0, 0.75, 0.3, 0.6 * g * (0.9 + 0.1 * math.sin(t * 7 + x)))
        gl.add_color_stop_rgba(1, 1.0, 0.6, 0.2, 0.0)
        ctx.set_source(gl)
        ctx.rectangle(x - s * 5, y - s * 4, s * 10, s * 10)
        ctx.fill()
    ctx.save()
    ctx.translate(x, y + s)
    ctx.scale(0.8, 1.0)
    _circle(ctx, 0, 0, s, _mix((0.75, 0.15, 0.10), (1.0, 0.7, 0.25), g), outline=True)
    ctx.restore()
    _seg(ctx, (x - s * 0.4, y), (x + s * 0.4, y), 2, OUTLINE)


def _flag(ctx, px, py, h, t, p, phase=0.0):
    top = (px, py - h)
    _seg(ctx, (px, py), top, 2.5, WOOD)
    w = math.sin(t * 3.0 + phase) * 5
    pts_top = [(top[0] + i * 6, top[1] + w * math.sin(i * 0.8)) for i in range(7)]
    pts_bot = [(top[0] + i * 6, top[1] + 30 + w * math.cos(i * 0.8)) for i in range(6, -1, -1)]
    _poly(ctx, pts_top + pts_bot, _lit(QING_YELLOW, p))
    _seg(ctx, (top[0], top[1] + 28 + w), (top[0] + 36, top[1] + 28 + w), 2, QING_TRIM)
    _seg(ctx, (top[0], top[1] + 2), (top[0] + 36, top[1] + 2), 2, QING_TRIM)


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
    ctx.rectangle(sx - R * 6, sy - R * 6, R * 12, R * 12)
    ctx.fill()
    _circle(ctx, sx, sy, R, p["sun_c"])

    if not p["sun_on"]:  # sao đêm
        r = random.Random(5)
        _col(ctx, (1, 1, 0.9), 0.8)
        for _ in range(30):
            ctx.rectangle(r.random() * W, r.random() * H * 0.45, 1.6, 1.6)
        ctx.fill()

    _col(ctx, _lit((1.0, 1.0, 1.0), p, fog=0.1), 0.85)
    for u, y, s in CLOUDS:
        span = W * 1.5
        x = (u * span + t * 10 * s) % span - W * 0.25
        yy = y * H
        for dx, dy, r in ((0, 0, 22), (26, -6, 28), (54, 0, 20)):
            ctx.new_sub_path()
            ctx.arc(x + dx * s, yy + dy * s, r * s, 0, math.tau)
        ctx.rectangle(x - 10 * s, yy + 2 * s, 80 * s, 0.1)
    ctx.fill()


# ---------------------------------------------------------------- lớp far
def _far(ctx, W, H, off, p):
    base = 0.56 * H
    for band, (amp, col, dy) in enumerate(((34, (0.40, 0.50, 0.44), 0), (22, (0.34, 0.44, 0.40), 14))):
        pts = []
        x = -40.0
        while x <= W + 40:
            xw = x - off * (1 + band * 0.4)
            h = amp * math.sin(xw * 0.004 + 1.3 + band) + 16 * math.sin(xw * 0.011 + 0.4) \
                + 8 * math.sin(xw * 0.027 + band)
            pts.append((x, base + dy - h - 20))
            x += 16
        pts += [(W + 40, H), (-40, H)]
        _poly(ctx, pts, _lit(col, p, fog=0.7 + 0.1 * band), outline=False)

    # bụi tre làng xa: thân cong + tán lá, gộp một path
    _col(ctx, _lit((0.26, 0.38, 0.26), p, fog=0.5))
    for i in range(0, 40, 2):
        xs = i * 52 + HILL_JIT[i] * 18 + off
        if -40 < xs < W + 40:
            yy = base - 14 - 10 * math.sin(i * 52 * 0.01)
            hh = 26 + 10 * HILL_JIT[i]
            for k in (-1, 0, 1):
                ctx.new_sub_path()
                ctx.move_to(xs + k * 5, yy)
                ctx.curve_to(xs + k * 6, yy - hh * 0.5, xs + k * 10, yy - hh * 0.8, xs + k * 16, yy - hh)
                ctx.line_to(xs + k * 5 + 7, yy - hh * 0.6)
                ctx.line_to(xs + k * 5 + 4, yy)
                ctx.close_path()
            ctx.new_sub_path()
            ctx.arc(xs, yy - hh * 0.6, 9, 0, math.tau)
    ctx.fill()


# ---------------------------------------------------------------- lớp mid (đồn)
def _mid(ctx, W, H, off, t, p):
    sd = _sdir(p)
    cx = W * 0.5 + off
    FW = W * 1.1
    L, R = cx - FW / 2, cx + FW / 2
    GY = 0.74 * H
    YT = 0.60 * H
    WH = 0.06 * H           # chiều cao tường gỗ trên lũy

    # ruộng
    _rect(ctx, L - 60, GY, FW + 120, H - GY, _lit(FIELD, p), outline=False)
    ctx.set_line_width(2)
    _col(ctx, _lit((0.70, 0.78, 0.82), p, fog=0.2), 0.55)
    for i in range(6):
        yy = GY + 0.04 * H + i * 0.035 * H
        x0 = L - 60 + (i * 97) % 200
        ctx.move_to(x0, yy)
        ctx.line_to(x0 + 140, yy + 2)
    ctx.stroke()

    # lũy đất: gradient + thớ đất
    _shadow(ctx, L, R, GY, 0.12 * H, p, alpha=0.25)
    g = cairo.LinearGradient(0, YT, 0, GY)
    g.add_color_stop_rgb(0, *_lit((0.72, 0.60, 0.42), p))
    g.add_color_stop_rgb(1, *_lit((0.48, 0.38, 0.26), p))
    _path(ctx, [(L, GY), (L + 0.05 * W, YT), (R - 0.05 * W, YT), (R, GY)])
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_line_width(1.6)
    _col(ctx, OUTLINE)
    ctx.stroke()
    ctx.set_line_width(1.5)
    _col(ctx, _lit((0.36, 0.27, 0.17), p), 0.5)
    for i in range(3):
        yy = YT + (GY - YT) * (0.3 + 0.25 * i)
        ctx.move_to(L + 0.03 * W + i * 60, yy)
        ctx.line_to(R - 0.03 * W, yy + 3)
    ctx.stroke()
    _seg(ctx, (L + 0.05 * W, YT + 2), (R - 0.05 * W, YT + 2), 4, _lit((0.80, 0.68, 0.48), p))

    # rào chông (cự mã) trước chân lũy
    ctx.set_line_width(2.2)
    _col(ctx, _lit((0.30, 0.20, 0.12), p))
    for xx in range(int(L + 30), int(R - 20), 46):
        ctx.move_to(xx - 9, GY + 6)
        ctx.line_to(xx + 9, GY - 12)
        ctx.move_to(xx + 9, GY + 6)
        ctx.line_to(xx - 9, GY - 12)
    ctx.stroke()
    _seg(ctx, (L + 20, GY - 3), (R - 20, GY - 3), 2, _lit((0.30, 0.20, 0.12), p))

    # tường gỗ + cọc tre nhọn (gộp một path) trên lũy
    xa, xb = L + 0.05 * W, R - 0.05 * W
    _rect(ctx, xa, YT - WH, xb - xa, WH, _lit(_mix(WOOD, BAMBOO, 0.35), p))
    ctx.set_line_width(1)
    _col(ctx, _lit((0.25, 0.17, 0.10), p), 0.7)
    x = xa
    while x < xb:
        ctx.move_to(x, YT - WH)
        ctx.line_to(x, YT)
        x += 9
    ctx.stroke()
    x = xa + 4
    i = 0
    while x < xb:
        hgt = STAKES[i % len(STAKES)] * H
        ctx.move_to(x - 4, YT - WH)
        ctx.line_to(x + 4, YT - WH)
        ctx.line_to(x, YT - WH - hgt)
        ctx.close_path()
        x += 9
        i += 1
    _col(ctx, _lit(BAMBOO, p))
    ctx.fill_preserve()
    ctx.set_line_width(0.9)
    _col(ctx, OUTLINE)
    ctx.stroke()

    # lỗ châu mai có nòng súng đâm ra từ tường gỗ
    flash_idx = int(t * 0.6) % 5
    for i in range(5):
        ex = L + 0.20 * W + i * 0.13 * W
        ey = YT - WH * 0.65
        _rect(ctx, ex, ey, 0.03 * W, WH * 0.45, (0.06, 0.05, 0.04), outline=True)
        _seg(ctx, (ex + 0.012 * W, ey + WH * 0.22), (ex + 0.05 * W, ey + WH * 0.18), 4.5, _lit((0.17, 0.17, 0.18), p))
        if i == flash_idx and (t * 0.6) % 1 < 0.12:
            _circle(ctx, ex + 0.056 * W, ey + WH * 0.18, 0.014 * H, (1.0, 0.85, 0.35), alpha=0.9)
            _circle(ctx, ex + 0.056 * W, ey + WH * 0.18, 0.007 * H, (1.0, 1.0, 0.85))

    # cổng chính: thềm, hai cánh cửa, đinh sắt, mái hai tầng, đèn lồng
    gw = 0.13 * W
    gh = 0.14 * H
    gx = cx - gw / 2
    gy0 = YT
    _shadow(ctx, gx - 10, gx + gw + 10, gy0, gh + 0.1 * H, p, alpha=0.3)
    _rect(ctx, gx - 8, gy0 - 5, gw + 16, 8, _lit((0.50, 0.40, 0.28), p))
    _box(ctx, gx, gy0 - gh, gw, gh - 4, WOOD, p, sd)
    dw = gw * 0.34
    for k in (0, 1):
        _rect(ctx, cx - dw + k * dw, gy0 - gh * 0.62, dw, gh * 0.62 - 4, _lit((0.30, 0.18, 0.10), p))
    _seg(ctx, (cx, gy0 - gh * 0.62), (cx, gy0 - 4), 1.5, OUTLINE)
    _col(ctx, _lit((0.70, 0.62, 0.40), p))
    for k in range(3):
        for s in (-1, 1):
            ctx.new_sub_path()
            ctx.arc(cx + s * dw * 0.5, gy0 - gh * 0.52 + k * gh * 0.14, 1.8, 0, math.tau)
    ctx.fill()
    _roof(ctx, gx - 0.025 * W, gy0 - gh - 0.035 * H, gw * 1.19, 0.04 * H, p)
    _rect(ctx, gx + gw * 0.12, gy0 - gh - 0.075 * H, gw * 0.76, 0.04 * H, _lit(WOOD, p))
    _roof(ctx, gx - 0.005 * W, gy0 - gh - 0.115 * H, gw * 1.05, 0.045 * H, p)
    for s in (0.12, 0.88):
        _lantern(ctx, gx + gw * s, gy0 - gh + 0.005 * H, 5, p, t)

    # đạo cụ cạnh cổng: rọ đá, thùng đạn
    for bx in (gx - 0.05 * W, gx + gw + 0.025 * W):
        _rect(ctx, bx, YT - 0.035 * H, 0.025 * W, 0.035 * H, _lit((0.55, 0.40, 0.22), p))
        _seg(ctx, (bx, YT - 0.018 * H), (bx + 0.025 * W, YT - 0.018 * H), 1.5, OUTLINE)
        _circle(ctx, bx + 0.0125 * W, YT - 0.035 * H, 0.0125 * W, _lit((0.30, 0.20, 0.12), p), outline=True)

    # tháp canh hai bên
    tw = 0.08 * W
    th = 0.26 * H
    for tx in (L + 0.08 * W, R - 0.08 * W - tw):
        _shadow(ctx, tx, tx + tw, YT, th, p, alpha=0.3)
        _box(ctx, tx, YT - th, tw, th, WOOD, p, sd)
        for k in range(2):
            _rect(ctx, tx + tw * 0.3, YT - th + 0.06 * H + k * 0.08 * H, tw * 0.4, 0.04 * H,
                  _lit((0.10, 0.07, 0.05), p), outline=False)
        _seg(ctx, (tx - 4, YT - th + 0.03 * H), (tx + tw + 4, YT - th + 0.03 * H), 4, _lit(WOOD, p))
        _roof(ctx, tx - tw * 0.1, YT - th - 0.04 * H, tw * 1.2, 0.05 * H, p)
        _roof(ctx, tx + tw * 0.05, YT - th - 0.11 * H, tw * 0.9, 0.05 * H, p)
        _lantern(ctx, tx + tw * 0.5, YT - th + 0.035 * H, 4.5, p, t)
        _flag(ctx, tx + tw * 0.5, YT - th - 0.14 * H, 0.09 * H, t, p, phase=tx * 0.01)

    # khói súng: ít, bay lệch khỏi mái cổng
    smoke_col = _lit((0.85, 0.84, 0.82), p, fog=0.1)
    for dxf, phase, size in SMOKE:
        ph = (phase + t * 0.07) % 1.0
        sxp = cx + (dxf * 1.6 + (0.3 if dxf > 0 else -0.3)) * W * 0.5 + ph * 0.10 * W
        syp = YT - WH - 0.03 * H - ph * 0.28 * H
        r = (0.02 + 0.05 * ph) * H * size
        _circle(ctx, sxp, syp, r, smoke_col, alpha=0.5 * (1 - ph))


# ---------------------------------------------------------------- lớp near
def _near(ctx, W, H, off, t, p):
    gy = 0.90 * H
    _rect(ctx, -40, gy, W + 80, H - gy + 4, _lit(GRASS, p), outline=False)
    _seg(ctx, (-40, gy + 0.05 * H), (W + 40, gy + 0.05 * H), 10, _lit((0.42, 0.34, 0.22), p), alpha=0.8)

    # cỏ thấp: gộp một path
    _col(ctx, _lit((0.30, 0.40, 0.16), p))
    ctx.set_line_width(2)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for wx, hs, r in TUFTS:
        xs = wx + off
        if -20 < xs < W + 20:
            yb = gy + 0.015 * H + r * 0.035 * H
            hh = (0.02 + 0.02 * hs) * H
            sway = math.sin(t * 1.5 + r * 6) * 2
            for k in (-1, 1):
                ctx.move_to(xs, yb)
                ctx.line_to(xs + k * 5 + sway, yb - hh)
    ctx.stroke()

    # cỏ cao chỉ ở hai mép
    _col(ctx, _lit((0.28, 0.36, 0.14), p))
    ctx.set_line_width(3)
    for wx, hs, r in TUFTS[::4]:
        xs = wx + off
        if (xs < 0.12 * W or xs > 0.88 * W) and -20 < xs < W + 20:
            hh = (0.12 + 0.14 * hs) * H
            sway = math.sin(t * 1.2 + wx * 0.05) * 6
            ctx.move_to(xs, gy + 0.03 * H)
            ctx.line_to(xs + sway, gy + 0.03 * H - hh)
    ctx.stroke()

    # đá cuội
    for i in range(6):
        xs = (i * 210 + 60) % W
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
