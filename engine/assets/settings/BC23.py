# -*- coding: utf-8 -*-
"""BC23 - Cổ Loa thời Ngô (settings, phim P13, giờ sáng).

Bối cảnh cắt giấy 2D bằng cairo: trời, dãy núi xa, ba vòng thành đất Cổ Loa,
cổng tháp có cờ đỏ viền vàng mới dựng, và lớp tiền cảnh có tre, đa, trống đồng, chum.
Thị sai: sky 0%, far 5%, mid 25%, near 100% của cam_x (1 m = 30 px).
Lớp near để trống dải 40-90% chiều cao ở giữa khung cho nhân vật.
"""
import math
import random
import cairo

META = {"id": "BC23", "ten": "Cổ Loa thời Ngô", "layers": ["sky", "far", "mid", "near"]}

OUTLINE = (0.10, 0.07, 0.05)
PX_PER_M = 30.0
PARALLAX = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}
SEED = 23

RED = (0xB7 / 255, 0x1C / 255, 0x1C / 255)
GOLD = (1.0, 0.757, 0.027)
BROWN = (0x5D / 255, 0x40 / 255, 0x37 / 255)

TOD = {
    "dawn":    dict(top=(0.34, 0.40, 0.62), bot=(0.99, 0.73, 0.56), sun=(1.0, 0.78, 0.50),
                    sxy=(0.14, 0.62), lit=0.86, amb=0.55, moon=False, sun_on=True, alpha=0.36),
    "morning": dict(top=(0.50, 0.74, 0.93), bot=(0.90, 0.95, 0.98), sun=(1.0, 0.96, 0.80),
                    sxy=(0.24, 0.24), lit=1.0, amb=0.70, moon=False, sun_on=True, alpha=0.34),
    "noon":    dict(top=(0.36, 0.62, 0.92), bot=(0.80, 0.92, 1.0), sun=(1.0, 1.0, 0.92),
                    sxy=(0.50, 0.07), lit=1.06, amb=0.80, moon=False, sun_on=True, alpha=0.26),
    "dusk":    dict(top=(0.26, 0.22, 0.42), bot=(0.96, 0.52, 0.30), sun=(1.0, 0.56, 0.25),
                    sxy=(0.86, 0.52), lit=0.82, amb=0.50, moon=False, sun_on=True, alpha=0.40),
    "night":   dict(top=(0.03, 0.04, 0.10), bot=(0.10, 0.12, 0.24), sun=(0.80, 0.85, 0.95),
                    sxy=(0.72, 0.18), lit=0.42, amb=0.30, moon=True, sun_on=False, alpha=0.10),
}

_rng = random.Random(SEED)
STARS = [(_rng.random(), _rng.random() * 0.45, 0.6 + _rng.random() * 1.4) for _ in range(40)]
CLOUDS = [(0.10 + 0.22 * i, 0.10 + 0.07 * (i % 3), 0.8 + 0.1 * (i % 2)) for i in range(5)]


# ---------------------------------------------------------------- tiện ích
def _clamp(v):
    return max(0.0, min(1.0, v))


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _shade(c, k):
    return tuple(_clamp(v * k) for v in c)


def _rgb(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _poly(ctx, pts, rgb, outline=True, lw=1.6, alpha=1.0):
    ctx.new_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _rgb(ctx, rgb, alpha)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _rgb(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _circle(ctx, x, y, r, rgb, outline=False, lw=1.4, alpha=1.0):
    ctx.new_path()
    ctx.arc(x, y, r, 0, math.tau)
    _rgb(ctx, rgb, alpha)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _rgb(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _seg(ctx, p, q, w, rgb, outline=True, alpha=1.0):
    ctx.set_line_cap(1)
    if outline:
        ctx.set_line_width(w + 2.5)
        _rgb(ctx, OUTLINE)
        ctx.move_to(*p)
        ctx.line_to(*q)
        ctx.stroke()
    ctx.set_line_width(w)
    _rgb(ctx, rgb, alpha)
    ctx.move_to(*p)
    ctx.line_to(*q)
    ctx.stroke()


def _tiles(bases, period, lo, hi):
    """Các vị trí thế giới x = b + k*period nằm trong [lo, hi]."""
    out = []
    for b in bases:
        k0 = int(math.floor((lo - b) / period)) - 1
        k1 = int(math.ceil((hi - b) / period)) + 1
        for k in range(k0, k1 + 1):
            x = b + k * period
            if lo - 120 <= x <= hi + 120:
                out.append(x)
    return out


class _Light:
    """Một nguồn sáng chính theo giờ: màu, độ sáng, hướng và độ dài bóng."""

    def __init__(self, tod, W, H):
        cfg = TOD.get(tod, TOD["morning"])
        self.cfg = cfg
        self.W, self.H = W, H
        self.tint = tuple(0.62 + 0.38 * v for v in cfg["sun"])
        self.lit = cfg["lit"]
        sx, sy = cfg["sxy"]
        self.dirn = _clamp((0.5 - sx) * 2.0)
        self.len = 0.35 + 1.6 * sy
        self.shadow_a = cfg["alpha"]

    def tone(self, c, k=1.0):
        return tuple(_clamp(c[i] * self.lit * self.tint[i] * k) for i in range(3))

    def face_dark(self, c):
        return self.tone(c, 0.68)

    def rim(self, c):
        """Viền sáng ở mặt đón nguồn sáng."""
        return tuple(_clamp(v * 1.12 + 0.06) for v in self.tone(c))

    def cast(self, ctx, x, y, h, w):
        """Bóng đổ dài theo hướng nguồn sáng, kèm bóng tiếp xúc dưới chân."""
        if self.cfg["moon"] or self.shadow_a <= 0:
            return
        L = h * self.len
        dx = self.dirn * L
        dy = 0.08 * L
        pts = [(x - w / 2, y), (x + w / 2, y), (x + w / 2 + dx, y + dy), (x - w / 2 + dx, y + dy)]
        _poly(ctx, pts, (0.08, 0.05, 0.03), outline=False, alpha=self.shadow_a)
        _poly(ctx, [(x - w * 0.6, y - 1), (x + w * 0.6, y - 1), (x + w * 0.6, y + 4), (x - w * 0.6, y + 4)],
              (0.06, 0.04, 0.02), outline=False, alpha=min(0.6, self.shadow_a * 1.8))


# ---------------------------------------------------------------- trời
def _sky(ctx, W, H, t, L):
    cfg = L.cfg
    lg = cairo.LinearGradient(0, 0, 0, H)
    lg.add_color_stop_rgb(0.0, *cfg["top"])
    lg.add_color_stop_rgb(0.6, *_mix(cfg["top"], cfg["bot"], 0.6))
    lg.add_color_stop_rgb(1.0, *cfg["bot"])
    ctx.set_source(lg)
    ctx.paint()

    sx, sy = cfg["sxy"]
    px, py = sx * W, sy * H
    if cfg["moon"]:
        for fx, fy, r in STARS:
            a = 0.5 + 0.4 * math.sin(t * 2.0 + fx * 40)
            _circle(ctx, fx * W, fy * H, r, (0.95, 0.95, 0.9), alpha=a)
        _circle(ctx, px, py, 26, (0.12, 0.14, 0.26), alpha=0.25)
        _circle(ctx, px, py, 16, (0.92, 0.94, 0.85))
        _circle(ctx, px - 5, py - 3, 3, (0.78, 0.80, 0.74))
        _circle(ctx, px + 6, py + 4, 2, (0.78, 0.80, 0.74))
    elif cfg["sun_on"]:
        rg = cairo.RadialGradient(px, py, 0, px, py, 0.26 * H)
        s = cfg["sun"]
        rg.add_color_stop_rgba(0.0, s[0], s[1], s[2], 0.6)
        rg.add_color_stop_rgba(1.0, s[0], s[1], s[2], 0.0)
        ctx.set_source(rg)
        ctx.arc(px, py, 0.26 * H, 0, math.tau)
        ctx.fill()
        _circle(ctx, px, py, 0.035 * H, s)

    col = _mix((1, 1, 1), cfg["bot"], 0.25)
    for i, (cx, cy, k) in enumerate(CLOUDS):
        x = (cx * W + t * (6 + i * 2)) % (W + 240) - 120
        y = cy * H
        for dx, dy, r in ((0, 0, 26), (30, -8, 22), (-28, -4, 18), (56, 2, 14)):
            _circle(ctx, x + dx * k, y + dy * k, r * k, col, outline=True, lw=1.0, alpha=0.92)


# ---------------------------------------------------------------- xa
def _far(ctx, W, H, t, L, off):
    ctx.save()
    ctx.translate(-off, 0)
    lo, hi = off - 80, off + W + 80
    xs = [lo + i * 16 for i in range(int((hi - lo) / 16) + 1)]
    haze = L.cfg["bot"]
    for amp, freq, ph, base, col in (
        (0.10, 0.0024, 0.4, 0.56, (0.40, 0.48, 0.60)),
        (0.07, 0.0051, 2.1, 0.60, (0.30, 0.40, 0.50)),
    ):
        pts = []
        for x in xs:
            y = H * (base - amp * (0.6 + 0.4 * math.sin(x * freq + ph)) * (0.5 + 0.5 * math.sin(x * freq * 0.37 + ph)))
            pts.append((x, y))
        pts += [(hi, H), (lo, H)]
        _poly(ctx, pts, _mix(L.tone(col), haze, 0.38), outline=False)
    for x in _tiles([i * 40 for i in range(0, 30)], 10000, lo, hi):
        r = 10 + 5 * ((x * 0.013) % 1.0)
        _circle(ctx, x, H * 0.60 - r * 0.4, r, _mix(L.tone((0.22, 0.32, 0.22)), haze, 0.4))
    ctx.restore()


# ---------------------------------------------------------------- giữa: ba vòng thành Cổ Loa
def _crest(wx, H):
    return H * (0.50 + 0.022 * math.sin(wx * 0.0031 + 0.6) + 0.012 * math.sin(wx * 0.0117 + 2.0))


def _ring_crest(wx, H, k=1.0):
    return H * (0.42 + k * (0.018 * math.sin(wx * 0.0027 + 2.4) + 0.010 * math.sin(wx * 0.0093)))


def _battlements(ctx, xs, H, base_top, L, col):
    """Răng lũy: các ô vuông nhỏ lặp đều dọc đỉnh thành."""
    step = 24
    for i in range(0, len(xs) - 2, step):
        x = xs[i]
        y = base_top(x)
        _poly(ctx, [(x, y - 9), (x + 9, y - 9), (x + 9, y), (x, y)], col, lw=1.1)


def _mid(ctx, W, H, t, L, off):
    ctx.save()
    ctx.translate(-off, 0)
    lo, hi = off - 80, off + W + 80
    xs = [lo + i * 12 for i in range(int((hi - lo) / 12) + 1)]
    earth = (0.60, 0.46, 0.30)
    base_y = 0.84 * H

    # vòng thành ngoài nhất: xa, tối, không răng
    _poly(ctx, [(x, _ring_crest(x, H, 1.0)) for x in xs] + [(hi, base_y), (lo, base_y)],
          L.tone(_shade(earth, 0.62)), outline=False)
    # vòng giữa: sáng hơn một chút, có răng lũy
    mid_top = lambda x: _ring_crest(x, H, 1.0) + 0.04 * H
    m_pts = [(x, mid_top(x)) for x in xs]
    _poly(ctx, m_pts + [(hi, base_y), (lo, base_y)], L.tone(_shade(earth, 0.82)), lw=1.8)
    _battlements(ctx, xs, H, lambda x: mid_top(x) + 0.0, L, L.tone(_shade(earth, 0.7)))

    # lũy chính
    top = [(x, _crest(x, H)) for x in xs]
    _poly(ctx, top + [(hi, base_y), (lo, base_y)], L.tone(earth), lw=2.2)
    # mặt đổ bóng dưới đỉnh và viền sáng ở đỉnh đón nguồn sáng
    shade_pts = [(x, _crest(x, H) + 0.05 * H) for x in xs]
    _poly(ctx, shade_pts + [(hi, base_y), (lo, base_y)], L.face_dark(earth), outline=False, alpha=0.45)
    ctx.set_line_width(2.2)
    _rgb(ctx, L.rim(earth))
    ctx.new_path()
    ctx.move_to(*top[0])
    for p in top[1:]:
        ctx.line_to(*p)
    ctx.stroke()
    # đường cỏ trên đỉnh
    grass = [(x, _crest(x, H) + 0.012 * H) for x in xs]
    _poly(ctx, top + grass[::-1], L.tone((0.40, 0.50, 0.24)), lw=1.2)
    # răng lũy trên đỉnh chính
    _battlements(ctx, xs, H, lambda x: _crest(x, H), L, L.tone(_shade(earth, 0.8)))

    gx = 0.62 * W
    _gate(ctx, gx, _crest(gx, H), H, L)

    stake = L.tone((0.52, 0.42, 0.24))
    for x in _tiles([0], 20, lo, hi):
        pass
    for x in range(int(lo), int(hi), 22):
        hgt = 0.055 * H + 4 * math.sin(x * 0.7)
        _seg(ctx, (x, base_y + 6), (x + 2, base_y + 6 - hgt), 3.5, stake)
    ctx.restore()


def _gate(ctx, gx, gy, H, L):
    """Cổng tháp hai tầng, phóng to để đọc được ở khung hình tổng."""
    S = 1.5
    wood = L.tone((0.42, 0.26, 0.16))
    roof = L.tone((0.22, 0.16, 0.13))
    body = L.tone((0.55, 0.42, 0.28))
    bh = 0.07 * H * S
    # thân tháp
    _poly(ctx, [(gx - 46 * S, gy), (gx + 46 * S, gy), (gx + 40 * S, gy - bh), (gx - 40 * S, gy - bh)], body)
    _seg(ctx, (gx - 40 * S, gy - bh + 2), (gx + 40 * S, gy - bh + 2), 1.5, L.rim(body), outline=False)
    # cửa vòm
    _poly(ctx, [(gx - 14 * S, gy), (gx - 14 * S, gy - 0.05 * H * S), (gx + 14 * S, gy - 0.05 * H * S), (gx + 14 * S, gy)], wood)
    # tầng hai
    t2 = gy - bh
    _poly(ctx, [(gx - 28 * S, t2), (gx + 28 * S, t2), (gx + 24 * S, t2 - 0.04 * H * S), (gx - 24 * S, t2 - 0.04 * H * S)], wood)
    ry = t2 - 0.04 * H * S
    roof_pts = [(gx - 70 * S, ry + 6), (gx - 40 * S, ry - 18 * S), (gx, ry - 26 * S), (gx + 40 * S, ry - 18 * S),
                (gx + 70 * S, ry + 6), (gx + 46 * S, ry - 4), (gx, ry - 12 * S), (gx - 46 * S, ry - 4)]
    _poly(ctx, roof_pts, roof)
    _seg(ctx, (gx - 66 * S, ry + 4), (gx + 66 * S, ry + 4), 2, L.tone(GOLD), outline=False)
    # cờ đỏ viền vàng
    px = gx + 58 * S
    top = ry - 110
    _seg(ctx, (px, ry - 10), (px, top), 3, wood)
    flag = [(px, top), (px + 60, top + 4), (px + 56, top + 24), (px + 58, top + 44), (px, top + 40)]
    _poly(ctx, flag, L.tone(RED), lw=1.2)
    _seg(ctx, (px + 2, top + 38), (px + 54, top + 41), 2, L.tone(GOLD), outline=False)


# ---------------------------------------------------------------- gần
def _near(ctx, W, H, t, L, off):
    P = 2.0 * W
    lo, hi = off - 120, off + W + 120
    ground_y = 0.88 * H

    ctx.save()
    ctx.translate(-off, 0)
    _poly(ctx, [(lo, ground_y), (hi, ground_y), (hi, H + 10), (lo, H + 10)], L.tone((0.45, 0.34, 0.22)), lw=2)
    _poly(ctx, [(lo, ground_y), (hi, ground_y), (hi, ground_y + 6), (lo, ground_y + 6)],
          L.tone((0.38, 0.52, 0.26)), outline=False)
    # phiến đá lát: đường ngang và khe dọc so le
    for row in range(3):
        yy = ground_y + 24 + row * 30
        _seg(ctx, (lo, yy), (hi, yy + 3), 1.6, shade_c(L, 0.7), outline=False)
        for x in range(int(lo) + (row % 2) * 40, int(hi), 80):
            _seg(ctx, (x, yy), (x + 4, yy + 28), 1.2, shade_c(L, 0.7), outline=False)
    ctx.restore()

    ctx.save()
    ctx.translate(-off, 0)
    for x in _tiles([0.09 * W], P, lo, hi):
        _banyan(ctx, x, H, L, ground_y)
    for x in _tiles([0.03 * W, 0.12 * W], P, lo, hi):
        _bamboo(ctx, x, H, L, 5, 0.42 * H, ground_y)
    for x in _tiles([0.92 * W, 0.97 * W], P, lo, hi):
        _bamboo(ctx, x, H, L, 4, 0.36 * H, ground_y)
    _drum(ctx, 0.80 * W, ground_y + 8, L)
    for x in _tiles([0.27 * W], P, lo, hi):
        _jar(ctx, x, ground_y + 22, L)
    ctx.restore()


def shade_c(L, k):
    return L.tone((0.5, 0.4, 0.3), k)


def _bamboo(ctx, x, H, L, n, top_off, base):
    col = L.tone((0.32, 0.50, 0.22))
    dark = L.face_dark((0.32, 0.50, 0.22))
    rim = L.rim((0.32, 0.50, 0.22))
    for i in range(n):
        sx = x + (i - n / 2) * 16
        h = top_off * (0.75 + 0.25 * ((i * 37) % 5) / 4.0)
        lean = (i - n / 2) * 6
        top = (sx + lean, base - h)
        L.cast(ctx, sx, base, h * 0.9, 14)
        _seg(ctx, (sx, base), top, 10, col)
        _seg(ctx, (sx + 2, base - 2), (top[0] + 2, top[1] + 4), 1.6, rim, outline=False)
        for k in range(1, 6):
            yy = base - h * k / 6
            _seg(ctx, (sx - 5, yy), (sx + 5, yy), 1.2, dark, outline=False)
        for j in range(3):
            ang = math.radians(-70 + j * 60 + 6 * math.sin(t_ph(i)))
            ex = top[0] + 30 * math.sin(ang)
            ey = top[1] + 12 + 16 * abs(math.cos(ang))
            _poly(ctx, [top, (top[0] + (ex - top[0]) * 0.5 - 4, top[1] + (ey - top[1]) * 0.5),
                        (ex, ey), (top[0] + (ex - top[0]) * 0.5 + 4, top[1] + (ey - top[1]) * 0.5)],
                  L.tone((0.28, 0.48, 0.22)), lw=1.0)


def t_ph(i):
    return (i * 1.7) % 3.0


def _banyan(ctx, x, H, L, base):
    cy = 0.22 * H
    leaf = L.tone((0.20, 0.38, 0.18))
    light = L.rim((0.30, 0.52, 0.26))
    for dx, dy, r in ((0, 0, 0.11 * H), (-0.08 * H, 0.03 * H, 0.08 * H), (0.09 * H, 0.02 * H, 0.09 * H),
                      (0.02 * H, -0.05 * H, 0.07 * H)):
        _circle(ctx, x + dx, cy + dy, r, leaf, outline=True, lw=2)
    for dx, dy, r in ((-0.03 * H, -0.03 * H, 0.05 * H), (0.05 * H, -0.01 * H, 0.04 * H)):
        _circle(ctx, x + dx, cy + dy, r, light, outline=False, alpha=0.9)
    # rễ bám từ tán xuống đất
    for dx in (-0.12, -0.03, 0.06, 0.13):
        xx = x + dx * H
        _seg(ctx, (xx, cy + 0.08 * H), (xx + 0.01 * H, base - 2), 2.5, (0.30, 0.22, 0.14))


def _drum(ctx, x, y, L):
    """Trống đồng Đông Sơn: mặt tròn có sao, thân trụ có dải hoa văn, chân."""
    bronze = L.tone((0.34, 0.50, 0.44))
    dark = L.face_dark((0.34, 0.50, 0.44))
    rim = L.rim((0.34, 0.50, 0.44))
    S = 1.6
    L.cast(ctx, x, y, 60 * S, 90)
    rx, ry = 44 * S, 14 * S
    top_y = y - 62 * S
    # thân trụ
    _poly(ctx, [(x - rx, top_y), (x - rx * 0.9, y - 6), (x + rx * 0.9, y - 6), (x + rx, top_y)], dark, lw=1.8)
    for k in range(3):
        yy = top_y + (k + 1) * 14
        _seg(ctx, (x - rx * 0.97, yy), (x + rx * 0.97, yy), 1.4, L.tone(GOLD), outline=False)
    # chân trống
    _seg(ctx, (x - 26 * S, y - 6), (x - 32 * S, y + 4), 4, L.tone((0.42, 0.26, 0.16)))
    _seg(ctx, (x + 26 * S, y - 6), (x + 32 * S, y + 4), 4, L.tone((0.42, 0.26, 0.16)))
    # mặt trống
    ctx.new_path()
    ctx.save()
    ctx.translate(x, top_y)
    ctx.scale(1.0, ry / rx)
    ctx.arc(0, 0, rx, 0, math.tau)
    ctx.restore()
    _rgb(ctx, bronze)
    ctx.fill_preserve()
    ctx.set_line_width(2)
    _rgb(ctx, OUTLINE)
    ctx.stroke()
    # sao 12 cánh và vòng tròn đồng tâm
    for k in range(12):
        a = math.tau * k / 12
        _seg(ctx, (x, top_y), (x + 24 * math.cos(a), top_y + 8 * math.sin(a)), 1.4, rim, outline=False)
    _seg(ctx, (x - rx * 0.6, top_y - 2), (x + rx * 0.6, top_y - 2), 1, rim, outline=False)
    _circle(ctx, x, top_y, 5, L.tone(GOLD))


def _jar(ctx, x, y, L):
    clay = L.tone((0.62, 0.36, 0.22))
    L.cast(ctx, x, y, 40, 40)
    ctx.new_path()
    ctx.save()
    ctx.translate(x, y - 22)
    ctx.scale(1.0, 1.25)
    ctx.arc(0, 0, 18, 0, math.tau)
    ctx.restore()
    _rgb(ctx, clay)
    ctx.fill_preserve()
    ctx.set_line_width(1.8)
    _rgb(ctx, OUTLINE)
    ctx.stroke()
    _poly(ctx, [(x - 9, y - 44), (x + 9, y - 44), (x + 11, y - 38), (x - 11, y - 38)],
          L.face_dark((0.62, 0.36, 0.22)), lw=1.2)


# ---------------------------------------------------------------- API
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh Cổ Loa thời Ngô. layer: sky|far|mid|near|all."""
    W, H = float(W), float(H)
    L = _Light(tod, W, H)
    if layer not in ("sky", "far", "mid", "near", "all"):
        return
    layers = ["sky", "far", "mid", "near"] if layer == "all" else [layer]
    cam_px = cam_x * PX_PER_M
    for name in layers:
        off = cam_px * PARALLAX[name]
        if name == "sky":
            _sky(ctx, W, H, t, L)
        elif name == "far":
            _far(ctx, W, H, t, L, off)
        elif name == "mid":
            _mid(ctx, W, H, t, L, off)
        elif name == "near":
            _near(ctx, W, H, t, L, off)
