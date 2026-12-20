# -*- coding: utf-8 -*-
"""BC42 – Bến Hàm Tử: bối cảnh sông Hồng rộng, phong cách cắt giấy (cairo).

Chân trời 0.50H; sông/bến 0.50–0.86H; mặt đất gần từ 0.86H.
Lớp near chỉ đặt vật ở mép trái/phải; giữa khung để trống cho nhân vật.
Thị sai: far 5%, mid 25%, near 100% của cam_x (m) nhân W/40 px mỗi mét.
"""
import math
import random

import cairo

META = {"id": "BC42", "ten": "Bến Hàm Tử", "layers": ["sky", "far", "mid", "near"]}

OUT = (0.10, 0.07, 0.05)
PAR = {"far": 0.05, "mid": 0.25, "near": 1.0}
TILE = 1.5

TOD = {
    "dawn": dict(top=(0.40, 0.44, 0.64), bot=(0.98, 0.66, 0.46), sun=(0.12, 0.46), sc=(1.0, 0.72, 0.42),
                 slant=1, ln=2.0, amb=0.86, warm=0.35, moon=False, sun_on=True),
    "morning": dict(top=(0.42, 0.68, 0.90), bot=(0.86, 0.93, 0.97), sun=(0.22, 0.22), sc=(1.0, 0.95, 0.80),
                    slant=1, ln=1.2, amb=1.0, warm=0.20, moon=False, sun_on=True),
    "noon": dict(top=(0.28, 0.60, 0.92), bot=(0.78, 0.90, 0.98), sun=(0.50, 0.07), sc=(1.0, 0.98, 0.90),
                 slant=0, ln=0.3, amb=1.05, warm=0.10, moon=False, sun_on=True),
    "dusk": dict(top=(0.26, 0.22, 0.42), bot=(0.96, 0.50, 0.24), sun=(0.90, 0.46), sc=(1.0, 0.55, 0.25),
                 slant=-1, ln=2.4, amb=0.78, warm=0.45, moon=False, sun_on=True),
    "night": dict(top=(0.03, 0.04, 0.10), bot=(0.10, 0.14, 0.26), sun=(0.72, 0.18), sc=(0.80, 0.86, 1.0),
                  slant=0, ln=0.0, amb=0.40, warm=0.08, moon=True, sun_on=False),
}

_RNG = random.Random(4217)
_CLOUDS = [(_RNG.random(), _RNG.uniform(0.09, 0.20), _RNG.uniform(0.6, 1.3), _RNG.uniform(0.004, 0.012))
           for _ in range(4)]
_RIPPLES = [(_RNG.random(), _RNG.uniform(0.52, 0.78), _RNG.uniform(0.015, 0.035), _RNG.uniform(0.5, 1.0))
            for _ in range(16)]
_FAR_TREES = sorted(_RNG.random() * TILE for _ in range(14))
_FAR_HOUSES = sorted(_RNG.random() * TILE for _ in range(9))
_FAR_BAMBOO = sorted(_RNG.random() * TILE for _ in range(6))
_MID_BOATS = [(0.40, 0.68, 1.0), (0.60, 0.73, -1.0), (1.12, 0.66, 1.0)]
_DIKE_Y = [_RNG.uniform(-0.012, 0.012) for _ in range(16)]


def _col(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _sh(c, f):
    return tuple(min(1.0, max(0.0, v * f)) for v in c)


def _lit(c, P, k=1.0):
    return _sh(_mix(c, P["sc"], P["warm"] * k), P["amb"])


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _poly(ctx, pts, rgb, lw=2.0, ol=True):
    ctx.new_path()
    _path(ctx, pts)
    _col(ctx, rgb)
    if ol and lw > 0:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _col(ctx, OUT)
        ctx.stroke()
    else:
        ctx.fill()


def _circ(ctx, x, y, r, rgb, lw=2.0, ol=True, a=1.0):
    ctx.new_path()
    ctx.arc(x, y, r, 0, math.tau)
    _col(ctx, rgb, a)
    if ol:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _col(ctx, OUT)
        ctx.stroke()
    else:
        ctx.fill()


def _line(ctx, p, q, w, rgb, ol=True):
    ctx.set_line_cap(1)
    if ol:
        ctx.set_line_width(w + 2.5)
        _col(ctx, OUT)
        ctx.move_to(*p)
        ctx.line_to(*q)
        ctx.stroke()
    ctx.set_line_width(w)
    _col(ctx, rgb)
    ctx.move_to(*p)
    ctx.line_to(*q)
    ctx.stroke()


def _gshadow(ctx, x, y, w, P, alpha=0.22):
    sl = P["slant"] * P["ln"] * w * 0.25
    a = alpha * (0.5 if P["moon"] else 1.0)
    ctx.save()
    ctx.translate(x + sl, y + 2)
    ctx.scale(1.0 + min(abs(sl) / max(w, 1), 0.6), 0.14)
    ctx.new_path()
    ctx.arc(0, 0, w * 0.5, 0, math.tau)
    ctx.restore()
    _col(ctx, (0.08, 0.06, 0.04), a)
    ctx.fill()


def _blob(ctx, cx, cy, r, base, P, sun, lw=2):
    dx, dy = sun[0] - cx, sun[1] - cy
    L = math.hypot(dx, dy) or 1.0
    _circ(ctx, cx, cy, r, base, ol=False)
    ctx.save()
    ctx.new_path()
    ctx.arc(cx, cy, r, 0, math.tau)
    ctx.clip()
    _circ(ctx, cx - dx / L * r * 0.42, cy - dy / L * r * 0.42, r * 0.95, _sh(base, 0.66), ol=False)
    _circ(ctx, cx + dx / L * r * 0.55, cy + dy / L * r * 0.55, r * 0.35, _sh(base, 1.25), ol=False, a=0.6)
    ctx.restore()
    ctx.new_path()
    ctx.arc(cx, cy, r, 0, math.tau)
    _col(ctx, OUT)
    ctx.set_line_width(lw)
    ctx.stroke()


def _banyan(ctx, x, yb, h, P, sun):
    _gshadow(ctx, x, yb, h * 0.9, P, 0.26)
    trunk = _lit((0.36, 0.28, 0.20), P)
    for ox in (-0.08, 0.0, 0.08):
        _line(ctx, (x + ox * h, yb), (x + ox * h * 0.4, yb - h * 0.5), h * 0.07, trunk)
    cy, r = yb - h * 0.72, h * 0.36
    base = _lit((0.22, 0.42, 0.22), P)
    for ox, oy, k in ((-1.0, 0.2, 0.8), (-0.4, -0.3, 0.9), (0.4, -0.25, 0.9), (1.0, 0.25, 0.8),
                      (0.0, 0.3, 0.9), (-0.7, 0.55, 0.7), (0.7, 0.55, 0.7)):
        _blob(ctx, x + ox * r, cy + oy * r, r * k * 0.6, base, P, sun)
    for ox in (-0.85, -0.45, 0.4, 0.85):
        rx = x + ox * r
        _line(ctx, (rx, cy + r * 0.35), (rx + 2, yb - h * 0.25), 2.2, trunk)


def _bamboo(ctx, x, yb, h, P, n=4):
    stalk = _lit((0.40, 0.56, 0.30), P)
    for i in range(n):
        sx = x + (i - n / 2) * 9
        hh = h * (0.7 + 0.3 * ((i * 37) % 5) / 4)
        _line(ctx, (sx, yb), (sx + (i % 3 - 1) * 6, yb - hh), 3.0, stalk)
        ctx.new_path()
        for j in range(1, 5):
            yy = yb - hh * j / 5
            ctx.move_to(sx - 2, yy)
            ctx.line_to(sx + 2, yy)
        _col(ctx, OUT)
        ctx.set_line_width(1)
        ctx.stroke()


def _reeds(ctx, x, yb, h, P, n=5):
    c = _lit((0.46, 0.58, 0.30), P)
    for i in range(n):
        sx = x + i * 5
        tx = sx + (i - n / 2) * 4
        _line(ctx, (sx, yb), (tx, yb - h * (0.7 + 0.1 * (i % 3))), 2, c)
    _circ(ctx, x + n * 2.5, yb - h * 0.8, 2.5, _lit((0.50, 0.34, 0.20), P), lw=1)


def _house(ctx, x, yb, w, h, P, wall=(0.88, 0.80, 0.62), roof=(0.40, 0.24, 0.18)):
    l, r_ = x - w / 2, x + w / 2
    _poly(ctx, [(l, yb), (r_, yb), (r_, yb - h), (l, yb - h)], _lit(wall, P), lw=2)
    _poly(ctx, [(x + w * 0.2, yb), (r_, yb), (r_, yb - h), (x + w * 0.2, yb - h)], _lit(_sh(wall, 0.8), P), ol=False)
    rb = yb - h
    ctx.new_path()
    ctx.move_to(l - 12, rb + 2)
    ctx.curve_to(l, rb - 4, l + w * 0.15, rb - w * 0.22, x, rb - w * 0.30)
    ctx.curve_to(r_ - w * 0.15, rb - w * 0.22, r_, rb - 4, r_ + 12, rb + 2)
    ctx.close_path()
    _col(ctx, _lit(roof, P))
    ctx.fill_preserve()
    ctx.set_line_width(2)
    _col(ctx, OUT)
    ctx.stroke()
    _poly(ctx, [(x - w * 0.12, yb), (x + w * 0.12, yb), (x + w * 0.12, yb - h * 0.45),
                (x - w * 0.12, yb - h * 0.45)], _lit((0.30, 0.18, 0.12), P), lw=1.5)


def _dinh(ctx, x, yb, w, P):
    _gshadow(ctx, x, yb, w * 1.1, P, 0.2)
    _poly(ctx, [(x - w * 0.36, yb), (x + w * 0.36, yb), (x + w * 0.36, yb - w * 0.45),
                (x - w * 0.36, yb - w * 0.45)], _lit((0.92, 0.86, 0.70), P))
    for ty, tw in ((yb - w * 0.45, w * 0.62), (yb - w * 0.75, w * 0.46)):
        ctx.new_path()
        ctx.move_to(x - tw, ty + 6)
        ctx.curve_to(x - tw * 0.6, ty - 6, x - tw * 0.3, ty - 10, x - tw * 0.1, ty - tw * 0.12)
        ctx.line_to(x + tw * 0.1, ty - tw * 0.12)
        ctx.curve_to(x + tw * 0.3, ty - 10, x + tw * 0.6, ty - 6, x + tw, ty + 6)
        ctx.close_path()
        _col(ctx, _lit((0.34, 0.20, 0.16), P))
        ctx.fill_preserve()
        ctx.set_line_width(2)
        _col(ctx, OUT)
        ctx.stroke()
    _poly(ctx, [(x - w * 0.08, yb), (x + w * 0.08, yb), (x + w * 0.08, yb - w * 0.3),
                (x - w * 0.08, yb - w * 0.3)], _lit((0.30, 0.18, 0.12), P), lw=1.5)


def _boat(ctx, x, y, L, P, flip=1.0):
    """Thuyền nan có mái che, người chèo, sào, bóng và phản chiếu."""
    d = L * 0.5 * flip
    ctx.save()
    ctx.translate(x, y + L * 0.1)
    ctx.scale(1, 0.12)
    ctx.new_path()
    ctx.arc(0, 0, L * 0.55, 0, math.tau)
    ctx.restore()
    _col(ctx, (0.05, 0.08, 0.10), 0.28)
    ctx.fill()
    _line(ctx, (x - d * 0.2, y - L * 0.12), (x + d * 0.3, y - L * 0.12), 1.2, _lit((0.9, 0.95, 0.95), P, 0.4), ol=False)
    _line(ctx, (x - d * 0.6, y + L * 0.16), (x + d * 0.6, y + L * 0.16), 1.5, _lit((0.4, 0.3, 0.2), P), ol=False)
    _line(ctx, (x + d * 0.8, y - L * 0.1), (x + d * 1.3, y - L * 0.5), 2, _lit((0.5, 0.4, 0.2), P))
    _poly(ctx, [(x - d * 0.3, y - L * 0.10), (x + d * 0.3, y - L * 0.10), (x + d * 0.2, y - L * 0.24),
                (x - d * 0.2, y - L * 0.24)], _lit((0.66, 0.54, 0.30), P), lw=1.5)
    _circ(ctx, x + d * 0.55, y - L * 0.2, L * 0.05, _lit((0.78, 0.55, 0.38), P), lw=1.2)
    _poly(ctx, [(x + d * 0.47, y - L * 0.25), (x + d * 0.63, y - L * 0.25), (x + d * 0.55, y - L * 0.33)],
          _lit((0.74, 0.64, 0.36), P), lw=1.2)
    _poly(ctx, [(x - d, y - L * 0.10), (x + d, y - L * 0.14), (x + d * 0.7, y + L * 0.08),
                (x - d * 0.7, y + L * 0.08)], _lit((0.42, 0.28, 0.16), P), lw=1.8)
    _poly(ctx, [(x - d * 0.7, y + L * 0.02), (x + d * 0.7, y + L * 0.0), (x + d * 0.7, y + L * 0.08),
                (x - d * 0.7, y + L * 0.08)], _lit((0.30, 0.19, 0.11), P), ol=False)


def _landing(ctx, P, x0, yb):
    """Bến đá bậc thang, sàn gỗ nhô ra sông, cọc đóng xuống nước."""
    stone = _lit((0.62, 0.60, 0.56), P)
    for i in range(4):
        w = 170 - i * 24
        yy = yb - i * 12
        _poly(ctx, [(x0 + i * 12, yy), (x0 + i * 12 + w, yy), (x0 + i * 12 + w, yy + 12), (x0 + i * 12, yy + 12)],
              _sh(stone, 0.9 + 0.04 * i), lw=1.5)
        _line(ctx, (x0 + i * 12, yy + 1), (x0 + i * 12 + w, yy + 1), 1.2, _sh(stone, 1.2), ol=False)
        ctx.new_path()
        for j in range(3):
            ctx.move_to(x0 + i * 12 + 30 + j * 45, yy + 2)
            ctx.line_to(x0 + i * 12 + 30 + j * 45, yy + 10)
        _col(ctx, OUT)
        ctx.set_line_width(1)
        ctx.stroke()
    wood = _lit((0.45, 0.30, 0.18), P)
    _poly(ctx, [(x0 + 120, yb + 12), (x0 + 250, yb + 12), (x0 + 250, yb + 20), (x0 + 120, yb + 20)], wood, lw=1.5)
    for k in range(3):
        px = x0 + 130 + k * 55
        _line(ctx, (px, yb + 20), (px, yb + 52), 5, wood)
        _line(ctx, (px - 1.5, yb + 21), (px - 1.5, yb + 50), 1.2, _sh(wood, 1.35), ol=False)
    _circ(ctx, x0 + 240, yb + 8, 5, _lit((0.55, 0.38, 0.2), P), lw=1.3)
    _gshadow(ctx, x0 + 190, yb + 54, 150, P, 0.25)


def _sky(ctx, W, H, t, P, sun):
    g = cairo.LinearGradient(0, 0, 0, H * 0.6)
    g.add_color_stop_rgb(0, *P["top"])
    g.add_color_stop_rgb(1, *P["bot"])
    ctx.set_source(g)
    ctx.paint()
    if P["moon"]:
        for r, a in ((46, 0.10), (30, 0.18)):
            _circ(ctx, sun[0], sun[1], r, (0.9, 0.93, 1.0), ol=False, a=a)
        _circ(ctx, sun[0], sun[1], 20, (0.92, 0.94, 0.98), lw=1.5)
        _circ(ctx, sun[0] + 6, sun[1] - 3, 17, P["bot"], ol=False, a=0.35)
    elif P["sun_on"]:
        for r, a in ((120, 0.10), (70, 0.18), (38, 0.35)):
            _circ(ctx, sun[0], sun[1], r, P["sc"], ol=False, a=a)
        _circ(ctx, sun[0], sun[1], 22, _sh(P["sc"], 1.02), lw=1.5)
    cloud = _lit((0.97, 0.97, 0.95), P, 0.5)
    for fx, fy, sc, sp in _CLOUDS:
        cx = ((fx * W + t * sp * W) % (W * 1.3)) - W * 0.15
        cy = fy * H
        s = sc * H * 0.05
        # đáy mây phẳng: clip bằng nửa trên, bóng ở dưới
        ctx.save()
        ctx.rectangle(cx - 3 * s, cy - 3 * s, 6 * s, 3 * s + 0.7 * s)
        ctx.clip()
        for dx, dy, k in ((-1.2, 0.2, 0.9), (0.0, -0.3, 1.2), (1.2, 0.2, 0.9)):
            _blob(ctx, cx + dx * s, cy + dy * s, s * k, cloud, P, sun, 1.5)
        ctx.restore()


def _far(ctx, W, H, off, P, sun):
    hy = 0.50 * H
    ctx.translate(-off, 0)
    band = [(-W, hy - H * 0.01)]
    for i, dy in enumerate(_DIKE_Y):
        band.append((-W + i * (3 * W) / 15, hy - H * (0.035 + dy)))
    band += [(2 * W, hy), (2 * W, hy + 2), (-W, hy + 2)]
    _poly(ctx, band, _lit((0.40, 0.52, 0.42), P, 0.3), lw=1.5)
    _poly(ctx, [(-W, hy - H * 0.02), (2 * W, hy - H * 0.02), (2 * W, hy + 3), (-W, hy + 3)],
          _lit((0.46, 0.56, 0.40), P, 0.3), lw=1.2)

    def vis(x):
        return -0.1 * W < x - off < 1.1 * W

    for b in _FAR_TREES:
        for k in (-1, 0, 1, 2):
            x = b * W + k * TILE * W
            if vis(x):
                r = W * 0.012 + (int(b * 7) % 3) * 2
                _line(ctx, (x, hy - H * 0.01), (x, hy - H * 0.02), 2, _lit((0.30, 0.22, 0.15), P))
                _blob(ctx, x, hy - H * 0.02 - r * 0.6, r, _lit((0.22, 0.38, 0.22), P), P, sun, 1.2)
    for b in _FAR_BAMBOO:
        for k in (-1, 0, 1, 2):
            x = b * W + k * TILE * W
            if vis(x):
                _bamboo(ctx, x, hy, H * 0.08, P)
    for i, b in enumerate(_FAR_HOUSES):
        for k in (-1, 0, 1, 2):
            x = b * W + k * TILE * W
            if vis(x):
                if i == 4:
                    _dinh(ctx, x, hy + 2, W * 0.07, P)
                else:
                    _house(ctx, x, hy + 4, W * 0.035, H * 0.035, P)
    ctx.translate(off, 0)


def _mid(ctx, W, H, t, off, P, sun):
    hy, by = 0.50 * H, 0.86 * H
    ctx.translate(-off, 0)
    g = cairo.LinearGradient(0, hy, 0, by)
    g.add_color_stop_rgb(0, *_lit((0.52, 0.66, 0.66), P))
    g.add_color_stop_rgb(1, *_lit((0.30, 0.48, 0.52), P))
    ctx.set_source(g)
    ctx.rectangle(-W, hy, 3 * W, by - hy + 2)
    ctx.fill()
    if P["sun_on"]:
        for i in range(6):
            w = W * (0.10 - i * 0.012)
            yy = hy + 10 + i * 14
            _poly(ctx, [(sun[0] - w, yy), (sun[0] + w, yy), (sun[0] + w * 0.6, yy + 3), (sun[0] - w * 0.6, yy + 3)],
                  P["sc"], ol=False)
    ctx.new_path()
    rc = _lit((0.80, 0.88, 0.88), P, 0.5)
    for fx, fy, amp, sp in _RIPPLES:
        x = (fx * W * 1.5 + t * sp * 30) % (W * 1.5) - 0.25 * W
        y = fy * H
        ctx.move_to(x, y)
        ctx.line_to(x + W * amp, y)
    _col(ctx, rc)
    ctx.set_line_width(1.6)
    ctx.stroke()
    bank = _lit((0.56, 0.44, 0.30), P)
    _poly(ctx, [(-W, hy), (0.30 * W, hy), (0.36 * W, hy + 0.07 * H), (0.27 * W, by), (-W, by)], bank, lw=2.5)
    _poly(ctx, [(0.36 * W, hy + 0.07 * H), (0.30 * W, hy + 0.07 * H), (0.22 * W, by), (0.27 * W, by)],
          _sh(bank, 0.75), ol=False)
    _poly(ctx, [(-W, hy + 0.02 * H), (0.30 * W, hy + 0.02 * H), (0.31 * W, hy + 0.04 * H), (-W, hy + 0.04 * H)],
          _lit((0.42, 0.56, 0.32), P), lw=1.2)
    for i in range(5):  # đá kè bờ
        sx = 0.28 * W - i * 0.012 * W
        _circ(ctx, sx, hy + 0.09 * H + i * 0.055 * H, 6 + i % 2 * 2, _lit((0.58, 0.56, 0.52), P), lw=1.3)
    _landing(ctx, P, 0.10 * W, hy + 0.10 * H)
    for rx in (0.05, 0.22, 0.31):
        _reeds(ctx, rx * W, hy + 0.045 * H if rx < 0.3 else hy + 0.07 * H, H * 0.07, P)
    sand = _lit((0.78, 0.68, 0.48), P)
    _poly(ctx, [(0.70 * W, by), (0.78 * W, hy + 0.06 * H), (2 * W, hy + 0.04 * H), (2 * W, by + 6)], sand, lw=2.5)
    _poly(ctx, [(0.70 * W, by), (0.72 * W, by - 0.05 * H), (2 * W, by - 0.05 * H), (2 * W, by + 6)],
          _sh(sand, 0.86), ol=False)
    _line(ctx, (0.78 * W, hy + 0.06 * H + 2), (1.4 * W, hy + 0.045 * H + 2), 2, _sh(sand, 1.15), ol=False)
    ctx.new_path()
    for i in range(5):  # vệt gió trên cát
        yy = hy + 0.10 * H + i * 0.03 * H
        ctx.move_to(0.78 * W + i * 14, yy)
        ctx.curve_to(0.84 * W, yy - 5, 0.88 * W, yy + 4, 0.93 * W + i * 30, yy)
    _col(ctx, _sh(sand, 0.78))
    ctx.set_line_width(1.2)
    ctx.stroke()
    _reeds(ctx, 0.75 * W, by - 2, H * 0.08, P, 6)
    _banyan(ctx, 1.02 * W, hy + 0.05 * H, H * 0.36, P, sun)
    for fx, fy, sc in _MID_BOATS:
        _boat(ctx, fx * W, fy * H, W * 0.09, P, flip=sc)
    _poly(ctx, [(-W, by - 2), (2 * W, by - 2), (2 * W, by + 8), (-W, by + 8)], _lit((0.36, 0.34, 0.22), P), ol=False)
    ctx.translate(off, 0)


def _near(ctx, W, H, off, P, sun):
    gy = 0.86 * H
    ctx.translate(-off, 0)
    g = cairo.LinearGradient(0, gy, 0, H)
    g.add_color_stop_rgb(0, *_lit((0.40, 0.52, 0.28), P))
    g.add_color_stop_rgb(1, *_lit((0.32, 0.36, 0.20), P))
    ctx.set_source(g)
    ctx.rectangle(-W, gy, 3 * W, H - gy + 4)
    ctx.fill()
    _line(ctx, (-W, gy), (2 * W, gy), 3, OUT, ol=False)
    ctx.new_path()
    for i in range(-2, 22):
        x = i * W * 0.1
        ctx.move_to(x, gy + 4)
        ctx.line_to(x + 8, gy + 4)
        ctx.line_to(x + 4, gy - 10)
        ctx.close_path()
    _col(ctx, _lit((0.34, 0.50, 0.26), P))
    ctx.fill_preserve()
    ctx.set_line_width(1.2)
    _col(ctx, OUT)
    ctx.stroke()
    ctx.translate(off, 0)
    wood = _lit((0.42, 0.30, 0.16), P)
    # bóng lưới đổ xuống đất theo hướng nắng
    sl = P["slant"] * P["ln"] * 14
    _poly(ctx, [(0.03 * W, 0.915 * H), (0.13 * W, 0.915 * H), (0.13 * W + sl * 3, 0.95 * H),
                (0.03 * W + sl * 3, 0.95 * H)], (0.08, 0.06, 0.04), ol=False) if not P["moon"] else None
    for px in (0.03 * W, 0.13 * W):
        _line(ctx, (px, 0.92 * H), (px + 2, 0.46 * H), 6, wood)
        _line(ctx, (px - 1, 0.90 * H), (px + 1, 0.48 * H), 1.5, _sh(wood, 1.4), ol=False)
    _line(ctx, (0.03 * W, 0.50 * H), (0.13 * W, 0.47 * H), 4, wood)
    _poly(ctx, [(0.03 * W, 0.52 * H), (0.13 * W, 0.48 * H), (0.12 * W, 0.78 * H), (0.04 * W, 0.80 * H)],
          _lit((0.70, 0.66, 0.50), P, 0.5), lw=1.2)
    ctx.new_path()
    for i in range(8):
        ctx.move_to(0.03 * W + i * 12, 0.52 * H - i * 0.5)
        ctx.line_to(0.04 * W + i * 12, 0.80 * H)
    _col(ctx, OUT)
    ctx.set_line_width(0.8)
    ctx.stroke()
    for jx, jy, jr in ((0.06, 0.90, 0.030), (0.09, 0.93, 0.024), (0.07, 0.84, 0.022)):
        _gshadow(ctx, jx * W, jy * H, jr * W * 2.4, P, 0.2)
        _blob(ctx, jx * W, jy * H - jr * W * 0.7, jr * W, _lit((0.50, 0.30, 0.18), P), P, sun, 2.2)
        _line(ctx, (jx * W - jr * W * 0.8, jy * H - jr * W * 1.5), (jx * W + jr * W * 0.8, jy * H - jr * W * 1.5),
              2.5, _lit((0.35, 0.22, 0.12), P))
    for jx, jy in ((0.92, 0.92), (0.96, 0.90)):
        _gshadow(ctx, jx * W, jy * H, 0.06 * W, P, 0.2)
        _poly(ctx, [(jx * W - 0.03 * W, jy * H - 0.035 * H), (jx * W + 0.03 * W, jy * H - 0.035 * H),
                    (jx * W + 0.026 * W, jy * H + 0.01 * H), (jx * W - 0.026 * W, jy * H + 0.01 * H)],
              _lit((0.66, 0.52, 0.30), P), lw=2)
    _poly(ctx, [(0.80 * W, 0.90 * H), (0.88 * W, 0.90 * H), (0.88 * W, 0.92 * H), (0.80 * W, 0.92 * H)],
          _lit((0.45, 0.30, 0.18), P), lw=1.8)


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh bến Hàm Tử. layer: sky|far|mid|near|all; cam_x tính bằng mét."""
    P = dict(TOD.get(tod, TOD["morning"]))
    sun = (P["sun"][0] * W, P["sun"][1] * H)
    ppm = W / 40.0
    names = ["sky", "far", "mid", "near"] if layer == "all" else [layer]
    for name in names:
        if name not in META["layers"]:
            continue
        ctx.save()
        off = cam_x * ppm * PAR.get(name, 0.0)
        if name == "sky":
            _sky(ctx, W, H, t, P, sun)
        elif name == "far":
            _far(ctx, W, H, off, P, sun)
        elif name == "mid":
            _mid(ctx, W, H, t, off, P, sun)
        elif name == "near":
            _near(ctx, W, H, off, P, sun)
        ctx.restore()
