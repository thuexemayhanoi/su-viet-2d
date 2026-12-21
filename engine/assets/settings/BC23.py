# -*- coding: utf-8 -*-
"""BC23 - Cổ Loa thời Ngô (settings, phim P13, giờ sáng).

Cắt giấy 2D bằng cairo: trời, núi xa, ba vòng thành Cổ Loa tách lớp (có hào nước),
cổng tháp hai tầng mái cong, và tiền cảnh có tre, đa, trống đồng, chum.
Thị sai: sky 0%, far 5%, mid 25%, near 100% của cam_x (1 m = 30 px).
Lớp near để trống dải 40-90% chiều cao ở giữa khung cho nhân vật.
"""
import math
import random
import cairo


def _cumulus(ctx, cx, base_y, w, top, bot, a=0.9, outline=None, lw=1.2):
    """Mây một khối: đế dẹt + 3 bướu chồng, tô đặc trong nhóm rồi phủ một lần
    (không lộ các đĩa tròn rời; trước đây lúc hoàng hôn trông như nhiều mặt trời)."""
    def path():
        ctx.new_path()
        ctx.save()
        ctx.translate(cx, base_y - 0.06 * w)
        ctx.scale(0.5 * w, 0.13 * w)
        ctx.arc(0, 0, 1, 0, 2 * math.pi)
        ctx.restore()
        for fx, fr in ((-0.27, 0.20), (-0.02, 0.29), (0.25, 0.21)):
            ctx.new_sub_path()
            ctx.arc(cx + fx * w, base_y - 0.95 * fr * w, fr * w, 0, 2 * math.pi)
    ctx.save()
    ctx.push_group()
    if outline is not None:
        path()
        ctx.set_source_rgb(*outline[:3])
        ctx.set_line_width(2 * lw)
        ctx.stroke()
    path()
    g = cairo.LinearGradient(0, base_y - 0.6 * w, 0, base_y + 0.07 * w)
    g.add_color_stop_rgb(0, *top[:3])
    g.add_color_stop_rgb(1, *bot[:3])
    ctx.set_source(g)
    ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
    ctx.fill()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)
    ctx.restore()

META = {"id": "BC23", "ten": "Cổ Loa thời Ngô", "layers": ["sky", "far", "mid", "near"]}

OUTLINE = (0.10, 0.07, 0.05)
PX_PER_M = 30.0
PARALLAX = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}
SEED = 23

RED = (0xB7 / 255, 0x1C / 255, 0x1C / 255)
GOLD = (1.0, 0.757, 0.027)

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
        self.len = 0.5 + 1.4 * sy
        # bóng phải đủ đậm để đọc được ở khung hình tổng
        self.shadow_a = max(0.30, cfg["alpha"] * 1.3) if not cfg["moon"] else 0.0

    def tone(self, c, k=1.0):
        return tuple(_clamp(c[i] * self.lit * self.tint[i] * k) for i in range(3))

    def face_dark(self, c):
        return self.tone(c, 0.66)

    def rim(self, c):
        """Viền sáng ở mặt đón nguồn sáng."""
        return tuple(_clamp(v * 1.12 + 0.06) for v in self.tone(c))

    def cast(self, ctx, x, y, h, w):
        """Bóng đổ dài theo hướng nguồn sáng, kèm bóng tiếp xúc dưới chân."""
        if self.shadow_a <= 0:
            return
        L = h * self.len
        dx = self.dirn * L
        dy = 0.10 * L
        pts = [(x - w / 2, y), (x + w / 2, y), (x + w / 2 + dx, y + dy), (x - w / 2 + dx, y + dy)]
        _poly(ctx, pts, (0.08, 0.05, 0.03), outline=False, alpha=self.shadow_a)
        _poly(ctx, [(x - w * 0.6, y - 1), (x + w * 0.6, y - 1), (x + w * 0.6, y + 4), (x - w * 0.6, y + 4)],
              (0.06, 0.04, 0.02), outline=False, alpha=min(0.7, self.shadow_a * 2.0))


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
        _cumulus(ctx, x + 12 * k, y + 22 * k, 116 * k, col, _mix(col, cfg["bot"], 0.35), a=0.92,
                 outline=OUTLINE, lw=1.0)


# ---------------------------------------------------------------- xa
def _far(ctx, W, H, t, L, off):
    ctx.save()
    ctx.translate(-off, 0)
    lo, hi = off - 80, off + W + 80
    xs = [lo + i * 24 for i in range(int((hi - lo) / 24) + 1)]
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
    for x in _tiles([i * 60 for i in range(0, 16)], 10000, lo, hi):
        r = 10 + 5 * ((x * 0.013) % 1.0)
        _circle(ctx, x, H * 0.60 - r * 0.4, r, _mix(L.tone((0.22, 0.32, 0.22)), haze, 0.4))
    ctx.restore()


# ---------------------------------------------------------------- giữa: ba vòng thành Cổ Loa
def _crest_main(wx, H):
    return H * (0.54 + 0.012 * math.sin(wx * 0.0031 + 0.6) + 0.006 * math.sin(wx * 0.0117 + 2.0))


def _crest_mid(wx, H):
    return H * (0.475 + 0.010 * math.sin(wx * 0.0027 + 2.4))


def _crest_outer(wx, H):
    return H * (0.405 + 0.008 * math.sin(wx * 0.0021 + 1.1))


def _battlements(ctx, pts, step, L, col, h=9):
    """Răng lũy: ô vuông nhỏ đều dọc đỉnh thành."""
    for i in range(0, len(pts) - 1, step):
        x, y = pts[i]
        _poly(ctx, [(x, y - h), (x + h, y - h), (x + h, y), (x, y)], col, lw=1.0)


def _mid(ctx, W, H, t, L, off):
    ctx.save()
    ctx.translate(-off, 0)
    lo, hi = off - 80, off + W + 80
    xs = [lo + i * 20 for i in range(int((hi - lo) / 20) + 1)]
    earth = (0.60, 0.46, 0.30)
    base_y = 0.84 * H

    # vòng ngoài: xa, tối, không răng
    outer = [(x, _crest_outer(x, H)) for x in xs]
    _poly(ctx, outer + [(hi, base_y), (lo, base_y)], L.tone(_shade(earth, 0.58)), lw=1.8)

    # hào nước giữa vòng ngoài và vòng giữa
    moat = [(x, _crest_mid(x, H) - 0.012 * H) for x in xs]
    _poly(ctx, moat + [(x, _crest_outer(x, H) + 0.010 * H) for x in xs[::-1]],
          L.tone((0.42, 0.56, 0.60)), lw=1.0)

    # vòng giữa: có răng lũy
    mid = [(x, _crest_mid(x, H)) for x in xs]
    _poly(ctx, mid + [(hi, base_y), (lo, base_y)], L.tone(_shade(earth, 0.82)), lw=2.0)
    _battlements(ctx, mid, 40, L, L.tone(_shade(earth, 0.66)))

    # lũy chính: đỉnh cao nhất, mặt đổ bóng và viền sáng
    top = [(x, _crest_main(x, H)) for x in xs]
    _poly(ctx, top + [(hi, base_y), (lo, base_y)], L.tone(earth), lw=2.4)
    face = [(x, _crest_main(x, H) + 0.06 * H) for x in xs]
    _poly(ctx, face + [(hi, base_y), (lo, base_y)], L.face_dark(earth), outline=False, alpha=0.5)
    ctx.set_line_width(2.4)
    _rgb(ctx, L.rim(earth))
    ctx.new_path()
    ctx.move_to(*top[0])
    for p in top[1:]:
        ctx.line_to(*p)
    ctx.stroke()
    grass = [(x, _crest_main(x, H) + 0.014 * H) for x in xs]
    _poly(ctx, top + grass[::-1], L.tone((0.40, 0.50, 0.24)), lw=1.2)
    _battlements(ctx, top, 40, L, L.tone(_shade(earth, 0.8)), h=10)

    gx = 0.62 * W
    _gate(ctx, gx, _crest_main(gx, H), H, L)

    # cọc gỗ dưới chân lũy (thưa, nghiêng nhẹ)
    stake = L.tone((0.52, 0.42, 0.24))
    for x in range(int(lo), int(hi), 36):
        hgt = 0.05 * H + 4 * math.sin(x * 0.7)
        _seg(ctx, (x, base_y + 6), (x + 2, base_y + 6 - hgt), 3.5, stake)
    ctx.restore()


def _gate(ctx, gx, gy, H, L):
    """Cổng tháp hai tầng, mái cong đầu đao, cờ đỏ viền vàng."""
    S = 1.5
    wood = L.tone((0.42, 0.26, 0.16))
    roof = L.tone((0.30, 0.20, 0.14))
    body = L.tone((0.66, 0.52, 0.36))
    tier = 0.06 * H * S
    # bệ đá
    _poly(ctx, [(gx - 52 * S, gy + 4), (gx + 52 * S, gy + 4), (gx + 52 * S, gy - 6), (gx - 52 * S, gy - 6)],
          L.tone((0.50, 0.44, 0.36)))
    # tầng một: thân và cửa vòm
    _poly(ctx, [(gx - 42 * S, gy - 6), (gx + 42 * S, gy - 6), (gx + 38 * S, gy - tier), (gx - 38 * S, gy - tier)], body)
    _poly(ctx, [(gx - 13 * S, gy - 6), (gx - 13 * S, gy - 0.04 * H * S), (gx, gy - 0.05 * H * S),
                (gx + 13 * S, gy - 0.04 * H * S), (gx + 13 * S, gy - 6)], wood)
    # mái tầng một: đầu đao cong lên
    t1 = gy - tier
    _poly(ctx, [(gx - 64 * S, t1 - 2), (gx - 36 * S, t1 - 14 * S), (gx, t1 - 18 * S),
                (gx + 36 * S, t1 - 14 * S), (gx + 64 * S, t1 - 2), (gx + 40 * S, t1 + 2), (gx - 40 * S, t1 + 2)], roof)
    # tầng hai
    t2 = t1 - 18 * S
    _poly(ctx, [(gx - 26 * S, t2), (gx + 26 * S, t2), (gx + 22 * S, t2 - 0.03 * H * S), (gx - 22 * S, t2 - 0.03 * H * S)], wood)
    ry = t2 - 0.03 * H * S
    _poly(ctx, [(gx - 52 * S, ry + 4), (gx - 30 * S, ry - 12 * S), (gx, ry - 18 * S), (gx + 30 * S, ry - 12 * S),
                (gx + 52 * S, ry + 4), (gx + 32 * S, ry + 1), (gx - 32 * S, ry + 1)], roof)
    _seg(ctx, (gx - 48 * S, ry + 3), (gx + 48 * S, ry + 3), 2, L.tone(GOLD), outline=False)
    # cờ đỏ viền vàng dựng trên mái
    px = gx + 58 * S
    top = ry - 110
    _seg(ctx, (px, ry - 4), (px, top), 3, wood)
    flag = [(px, top), (px + 60, top + 4), (px + 56, top + 24), (px + 58, top + 44), (px, top + 40)]
    _poly(ctx, flag, L.tone(RED), lw=1.2)
    _seg(ctx, (px + 2, top + 38), (px + 54, top + 41), 2, L.tone(GOLD), outline=False)


# ---------------------------------------------------------------- gần
def _near(ctx, W, H, t, L, off):
    P = 2.0 * W
    lo, hi = off - 120, off + W + 120
    ground_y = 0.88 * H
    earth = L.tone((0.45, 0.34, 0.22))
    ctx.save()
    ctx.translate(-off, 0)
    _poly(ctx, [(lo, ground_y), (hi, ground_y), (hi, H + 10), (lo, H + 10)], earth, lw=2)
    _poly(ctx, [(lo, ground_y), (hi, ground_y), (hi, ground_y + 6), (lo, ground_y + 6)],
          L.tone((0.38, 0.52, 0.26)), outline=False)
    # phiến đá lát: đường ngang và khe dọc so le
    for row in range(3):
        yy = ground_y + 24 + row * 30
        _seg(ctx, (lo, yy), (hi, yy + 3), 1.8, shade_c(L, 0.66), outline=False)
        for x in range(int(lo) + (row % 2) * 40, int(hi), 80):
            _seg(ctx, (x, yy), (x + 4, yy + 28), 1.4, shade_c(L, 0.66), outline=False)
    # cỏ điểm nền
    for x in range(int(lo), int(hi), 52):
        for k in range(3):
            _seg(ctx, (x + k * 4, ground_y + 6), (x + k * 4 + (k - 1) * 3, ground_y - 6 - k * 2), 1.6,
                 L.tone((0.30, 0.46, 0.20)), outline=False)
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
    leaf = L.tone((0.28, 0.48, 0.22))
    for i in range(n):
        sx = x + (i - n / 2) * 18
        h = top_off * (0.75 + 0.25 * ((i * 37) % 5) / 4.0)
        lean = (i - n / 2) * 6
        top = (sx + lean, base - h)
        L.cast(ctx, sx, base, h * 0.9, 16)
        _seg(ctx, (sx, base), top, 11, col)
        _seg(ctx, (sx + 2, base - 2), (top[0] + 2, top[1] + 4), 1.6, rim, outline=False)
        for k in range(1, 6):
            yy = base - h * k / 6
            _seg(ctx, (sx - 6, yy), (sx + 6, yy), 1.4, dark, outline=False)
        # hai cụm lá dài, mỗi cụm 2 lá: giảm số đa giác để tiết kiệm thời gian vẽ
        for side in (-1, 1):
            tip = (top[0] + side * 34, top[1] + 16)
            mid = (top[0] + side * 16, top[1] - 6)
            _poly(ctx, [top, mid, tip, (mid[0], mid[1] + 8)], leaf, lw=1.0)


def _banyan(ctx, x, H, L, base):
    cy = 0.22 * H
    leaf = L.tone((0.20, 0.38, 0.18))
    light = L.rim((0.30, 0.52, 0.26))
    trunk = L.tone((0.30, 0.22, 0.14))
    for dx in (-0.12, -0.03, 0.06, 0.13):
        xx = x + dx * H
        _seg(ctx, (xx, cy + 0.06 * H), (xx + 0.01 * H, base - 2), 3, trunk)
    for dx, dy, r in ((0, 0, 0.11 * H), (-0.08 * H, 0.03 * H, 0.08 * H), (0.09 * H, 0.02 * H, 0.09 * H),
                      (0.02 * H, -0.05 * H, 0.07 * H)):
        _circle(ctx, x + dx, cy + dy, r, leaf, outline=True, lw=2)
    for dx, dy, r in ((-0.03 * H, -0.04 * H, 0.05 * H), (0.05 * H, -0.02 * H, 0.04 * H)):
        _circle(ctx, x + dx, cy + dy, r, light, outline=False, alpha=0.9)
    L.cast(ctx, x, base, 0.4 * H, 0.3 * H)


def _drum(ctx, x, y, L):
    """Trống đồng Đông Sơn: mặt tròn có sao, thân trụ có dải hoa văn, chân."""
    bronze = L.tone((0.40, 0.56, 0.48))
    dark = L.face_dark((0.40, 0.56, 0.48))
    rim = L.rim((0.40, 0.56, 0.48))
    S = 1.6
    L.cast(ctx, x, y, 60 * S, 90)
    rx, ry = 44 * S, 14 * S
    top_y = y - 62 * S
    _poly(ctx, [(x - rx, top_y), (x - rx * 0.9, y - 6), (x + rx * 0.9, y - 6), (x + rx, top_y)], dark, lw=1.8)
    for k in range(3):
        yy = top_y + (k + 1) * 14
        _seg(ctx, (x - rx * 0.97, yy), (x + rx * 0.97, yy), 2, L.tone(GOLD), outline=False)
    _seg(ctx, (x - 26 * S, y - 6), (x - 32 * S, y + 4), 4, L.tone((0.42, 0.26, 0.16)))
    _seg(ctx, (x + 26 * S, y - 6), (x + 32 * S, y + 4), 4, L.tone((0.42, 0.26, 0.16)))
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
    # mặt trống: vòng đồng tâm và sao 12 cánh rõ hơn
    ctx.new_path()
    ctx.save()
    ctx.translate(x, top_y)
    ctx.scale(1.0, ry / rx)
    ctx.arc(0, 0, rx * 0.55, 0, math.tau)
    ctx.restore()
    _rgb(ctx, rim)
    ctx.set_line_width(1.2)
    ctx.stroke()
    for k in range(12):
        a = math.tau * k / 12
        _seg(ctx, (x, top_y), (x + 22 * math.cos(a), top_y + 7 * math.sin(a)), 1.6, rim, outline=False)
    _circle(ctx, x, top_y, 5, L.tone(GOLD))


def _jar(ctx, x, y, L):
    clay = L.tone((0.62, 0.36, 0.22))
    L.cast(ctx, x, y, 40, 44)
    ctx.new_path()
    ctx.save()
    ctx.translate(x, y - 24)
    ctx.scale(1.0, 1.25)
    ctx.arc(0, 0, 20, 0, math.tau)
    ctx.restore()
    _rgb(ctx, clay)
    ctx.fill_preserve()
    ctx.set_line_width(1.8)
    _rgb(ctx, OUTLINE)
    ctx.stroke()
    _poly(ctx, [(x - 10, y - 48), (x + 10, y - 48), (x + 12, y - 40), (x - 12, y - 40)],
          L.face_dark((0.62, 0.36, 0.22)), lw=1.2)


# ---------------------------------------------------------------- API
# ---------------------------------------------------------------- biến thể "noi_that" (thêm cho P13-S09)
# Nội thất nhà gỗ ước lệ thời Ngô: vách khung gỗ, cửa sổ song gỗ có mành tre, cửa lớn mở ra sân và lũy.
# Không phục dựng một công trình cụ thể; không chữ. variant=None giữ nguyên cảnh ngoài thành như cũ.
WALL_IN = (0.62, 0.50, 0.36)
TIMBER = (0.40, 0.25, 0.14)
FLOOR_IN = (0.56, 0.41, 0.27)
RAMPART = (0.38, 0.54, 0.30)
YARD = (0.66, 0.56, 0.40)
DOOR_IN = (0.56, 0.17, 0.82, 0.70)        # x0, y0, x1, y1 theo tỉ lệ khung
WIN_IN = (0.10, 0.24, 0.30, 0.47)
FLOOR_Y = 0.70


def _in_k(L):
    return 0.80 if not L.cfg["moon"] else 0.70


def _rect(fr, W, H, dx=0.0):
    return (fr[0] * W + dx, fr[1] * H, fr[2] * W + dx, fr[3] * H)


def _yard_view(ctx, W, H, t, L, box, s):
    """Cảnh sân và lũy đất nhìn qua ô cửa (đã có trời từ lớp sky)."""
    x0, y0, x1, y1 = box
    ctx.save()
    ctx.rectangle(x0, y0, x1 - x0, y1 - y0)
    ctx.clip()
    crest = []
    n = 12
    for i in range(n + 1):
        x = x0 - 20 + (x1 - x0 + 40) * i / n
        crest.append((x, H * 0.47 + 10 * s * math.sin(x * 0.011) + 6 * s * math.sin(x * 0.029 + 1.0)))
    _poly(ctx, crest + [(x1 + 20, H), (x0 - 20, H)], L.tone(RAMPART), lw=1.6 * s)
    _poly(ctx, [(p[0], p[1] + 14 * s) for p in crest] + [(x1 + 20, H), (x0 - 20, H)],
          L.face_dark(RAMPART), outline=False, alpha=0.45)
    _poly(ctx, [(x0 - 20, H * 0.585), (x1 + 20, H * 0.575), (x1 + 20, H), (x0 - 20, H)], L.tone(YARD), lw=1.4 * s)
    tx = x0 + (x1 - x0) * 0.72                       # một cây xa ngoài sân
    _seg(ctx, (tx, H * 0.58), (tx, H * 0.47), 5 * s, L.tone(TIMBER))
    for dx, dy, r in ((-14, -4, 22), (12, -8, 24), (0, -22, 24)):
        _circle(ctx, tx + dx * s, H * 0.46 + dy * s, r * s, L.tone((0.30, 0.48, 0.24)), outline=True, lw=1.2 * s)
    ctx.restore()


def _far_in(ctx, W, H, t, L, off):
    s = H / 1080.0
    k = _in_k(L)
    fy = FLOOR_Y * H
    door = _rect(DOOR_IN, W, H, -off)
    win = _rect(WIN_IN, W, H, -off)
    for box in (door, win):
        _yard_view(ctx, W, H, t, L, box, s)
    # vách với hai ô trống (even-odd)
    ctx.new_path()
    ctx.rectangle(-10, -10, W + 20, fy + 10)
    for x0, y0, x1, y1 in (door, win):
        ctx.rectangle(x0, y0, x1 - x0, y1 - y0)
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    _rgb(ctx, L.tone(WALL_IN, k))
    ctx.fill()
    ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
    ctx.new_path()                                   # thớ vách đất trộn rơm
    for i in range(1, 14):
        y = fy * i / 14
        for x0 in range(-int(off) % 160 - 160, int(W) + 160, 160):
            if door[0] - 4 < x0 + 60 < door[2] + 4 and door[1] < y < door[3]:
                continue
            if win[0] - 4 < x0 + 60 < win[2] + 4 and win[1] < y < win[3]:
                continue
            ctx.move_to(x0 + 20 + (i % 3) * 30, y)
            ctx.line_to(x0 + 90 + (i % 3) * 30, y + 2)
    ctx.set_line_width(1.2 * s)
    _rgb(ctx, L.face_dark(WALL_IN), 0.45)
    ctx.stroke()
    wood = L.tone(TIMBER, k)
    wood_d = L.face_dark(TIMBER)
    for fx in (0.36, 0.90):                           # cột vách
        x = fx * W - off
        _poly(ctx, [(x - 14 * s, 0), (x + 14 * s, 0), (x + 14 * s, fy), (x - 14 * s, fy)], wood, lw=1.6 * s)
        _poly(ctx, [(x + 4 * s, 0), (x + 14 * s, 0), (x + 14 * s, fy), (x + 4 * s, fy)], wood_d, outline=False, alpha=0.6)
    _poly(ctx, [(-10, 0.08 * H), (W + 10, 0.08 * H), (W + 10, 0.11 * H), (-10, 0.11 * H)], wood, lw=1.6 * s)  # xà vách
    _poly(ctx, [(-10, fy - 12 * s), (W + 10, fy - 12 * s), (W + 10, fy), (-10, fy)], wood_d, lw=1.2 * s)       # bậu chân vách
    # khung cửa lớn + hai cánh mở áp vào vách
    x0, y0, x1, y1 = door
    for xa, xb in ((x0 - 16 * s, x0), (x1, x1 + 16 * s)):
        _poly(ctx, [(xa, y0 - 16 * s), (xb, y0 - 16 * s), (xb, y1), (xa, y1)], wood, lw=1.4 * s)
    _poly(ctx, [(x0 - 26 * s, y0 - 22 * s), (x1 + 26 * s, y0 - 22 * s), (x1 + 26 * s, y0), (x0 - 26 * s, y0)], wood, lw=1.4 * s)
    leaf_w = (x1 - x0) * 0.42
    for xa in (x0 - 16 * s - leaf_w, x1 + 16 * s):
        _poly(ctx, [(xa, y0 + 4 * s), (xa + leaf_w, y0 + 4 * s), (xa + leaf_w, y1 - 4 * s), (xa, y1 - 4 * s)],
              L.tone((0.47, 0.30, 0.17), k), lw=1.4 * s)
        ctx.new_path()
        for j in range(1, 5):
            xx = xa + leaf_w * j / 5
            ctx.move_to(xx, y0 + 8 * s)
            ctx.line_to(xx, y1 - 8 * s)
        ctx.set_line_width(1.2 * s)
        _rgb(ctx, wood_d, 0.7)
        ctx.stroke()
    # cửa sổ: khung, song gỗ, mành tre buông nửa trên
    x0, y0, x1, y1 = win
    _poly(ctx, [(x0 - 12 * s, y0 - 12 * s), (x1 + 12 * s, y0 - 12 * s), (x1 + 12 * s, y0), (x0 - 12 * s, y0)], wood, lw=1.2 * s)
    _poly(ctx, [(x0 - 12 * s, y1), (x1 + 12 * s, y1), (x1 + 12 * s, y1 + 12 * s), (x0 - 12 * s, y1 + 12 * s)], wood, lw=1.2 * s)
    for xa in (x0 - 12 * s, x1):
        _poly(ctx, [(xa, y0), (xa + 12 * s, y0), (xa + 12 * s, y1), (xa, y1)], wood, lw=1.2 * s)
    blind_h = (y1 - y0) * (0.36 + 0.02 * math.sin(t * 0.5))
    _poly(ctx, [(x0, y0), (x1, y0), (x1, y0 + blind_h), (x0, y0 + blind_h)], L.tone((0.74, 0.62, 0.38), k), lw=1.0 * s)
    ctx.new_path()
    for j in range(1, 24):
        xx = x0 + (x1 - x0) * j / 24
        ctx.move_to(xx, y0)
        ctx.line_to(xx, y0 + blind_h)
    ctx.set_line_width(0.9 * s)
    _rgb(ctx, L.face_dark((0.74, 0.62, 0.38)), 0.6)
    ctx.stroke()
    _seg(ctx, (x0, y0 + blind_h), (x1, y0 + blind_h), 4 * s, L.tone((0.70, 0.58, 0.34), k))
    for j in range(1, 6):
        xx = x0 + (x1 - x0) * j / 6
        _seg(ctx, (xx, y0 + blind_h), (xx, y1), 6 * s, wood)


def _lamp_glow(ctx, W, H, t, L, x, y, amount):
    r = 0.42 * W
    fl = 1.0 + 0.05 * math.sin(t * 9.0) + 0.03 * math.sin(t * 13.7)
    g = cairo.RadialGradient(x, y, 0, x, y, r * fl)
    g.add_color_stop_rgba(0.0, 1.0, 0.76, 0.42, 0.55 * amount)
    g.add_color_stop_rgba(0.35, 1.0, 0.66, 0.30, 0.22 * amount)
    g.add_color_stop_rgba(1.0, 1.0, 0.60, 0.25, 0.0)
    ctx.rectangle(0, 0, W, H)
    ctx.set_source(g)
    ctx.fill()


def _mid_in(ctx, W, H, t, L, off, den):
    s = H / 1080.0
    k = _in_k(L)
    fy = FLOOR_Y * H
    g = cairo.LinearGradient(0, fy, 0, H)
    g.add_color_stop_rgb(0, *L.tone(FLOOR_IN, k * 0.85))
    g.add_color_stop_rgb(1, *L.tone(FLOOR_IN, k * 1.05))
    ctx.rectangle(-10, fy, W + 20, H - fy + 10)
    ctx.set_source(g)
    ctx.fill()
    ctx.new_path()                                   # ván sàn, giãn dần về phía người xem
    y = fy
    step = 10 * s
    while y < H:
        y += step
        step *= 1.22
        ctx.move_to(0, y)
        ctx.line_to(W, y)
    ctx.set_line_width(1.3 * s)
    _rgb(ctx, L.face_dark(FLOOR_IN), 0.55)
    ctx.stroke()
    door = _rect(DOOR_IN, W, H, -off * 0.2)
    win = _rect(WIN_IN, W, H, -off * 0.2)
    _poly(ctx, [(door[0] - 26 * s, fy - 4 * s), (door[2] + 26 * s, fy - 4 * s), (door[2] + 30 * s, fy + 10 * s),
                (door[0] - 30 * s, fy + 10 * s)], L.tone(TIMBER, k), lw=1.4 * s)       # ngưỡng cửa
    if not L.cfg["moon"]:                             # vệt nắng qua cửa và cửa sổ
        sun = L.cfg["sun"]
        dx = (L.dirn - 0.5) * 0.30 * W
        for (x0, y0, x1, y1), a in ((door, 0.20), (win, 0.14)):
            yb = H * 0.97
            pts = [(x0, y1), (x1, y1), (x1 + dx * 1.2, yb), (x0 + dx * 1.2 - (x1 - x0) * 0.1, yb)]
            lg = cairo.LinearGradient(0, y1, 0, yb)
            lg.add_color_stop_rgba(0, sun[0], sun[1], sun[2], a)
            lg.add_color_stop_rgba(1, sun[0], sun[1], sun[2], a * 0.25)
            ctx.new_path()
            ctx.move_to(*pts[0])
            for p in pts[1:]:
                ctx.line_to(*p)
            ctx.close_path()
            ctx.set_source(lg)
            ctx.fill()
    # chiếu cói + án thư thấp ở bên trái (giữa khung để trống cho nhân vật)
    mx = -off
    mat = [(0.08 * W + mx, 0.79 * H), (0.36 * W + mx, 0.79 * H), (0.40 * W + mx, 0.88 * H), (0.04 * W + mx, 0.88 * H)]
    _poly(ctx, mat, L.tone((0.78, 0.68, 0.44), k), lw=1.2 * s)
    ctx.new_path()
    for j in range(1, 9):
        f = j / 9
        ctx.move_to(0.08 * W + mx - 0.04 * W * f, 0.79 * H + 0.09 * H * f)
        ctx.line_to(0.36 * W + mx + 0.04 * W * f, 0.79 * H + 0.09 * H * f)
    ctx.set_line_width(1.0 * s)
    _rgb(ctx, L.face_dark((0.78, 0.68, 0.44)), 0.5)
    ctx.stroke()
    _poly(ctx, [(0.07 * W + mx, 0.80 * H), (0.37 * W + mx, 0.80 * H), (0.37 * W + mx, 0.81 * H), (0.07 * W + mx, 0.81 * H)],
          L.tone((0.80, 0.24, 0.20), k), outline=False, alpha=0.7)                      # viền chiếu
    tw = L.tone((0.36, 0.20, 0.11), k)
    tx0, tx1, ty = 0.13 * W + mx, 0.31 * W + mx, 0.755 * H
    L.cast(ctx, (tx0 + tx1) / 2, 0.83 * H, 40 * s, tx1 - tx0)
    for lx in (tx0 + 10 * s, tx1 - 10 * s):
        _poly(ctx, [(lx - 6 * s, ty), (lx + 6 * s, ty), (lx + 8 * s, 0.83 * H), (lx - 8 * s, 0.83 * H)], tw, lw=1.2 * s)
    _poly(ctx, [(tx0 - 8 * s, ty - 14 * s), (tx1 + 8 * s, ty - 14 * s), (tx1 + 8 * s, ty), (tx0 - 8 * s, ty)], tw, lw=1.4 * s)
    _poly(ctx, [(tx0 - 8 * s, ty - 14 * s), (tx1 + 8 * s, ty - 14 * s), (tx1 + 2 * s, ty - 18 * s), (tx0 - 2 * s, ty - 18 * s)],
          L.rim((0.36, 0.20, 0.11)), lw=1.0 * s)
    if den:                                          # đèn dầu đĩa gốm nhỏ trên án thư
        lx, ly = tx1 - 30 * s, ty - 18 * s
        _poly(ctx, [(lx - 16 * s, ly), (lx + 16 * s, ly), (lx + 10 * s, ly - 7 * s), (lx - 10 * s, ly - 7 * s)],
              L.tone((0.62, 0.42, 0.26), 1.0), lw=1.0 * s)
        fl = 1.0 + 0.12 * math.sin(t * 11.0) + 0.06 * math.sin(t * 17.3)
        ctx.new_path()
        ctx.move_to(lx + 4 * s, ly - 7 * s)
        ctx.curve_to(lx + 12 * s, ly - 12 * s, lx + 8 * s, ly - 22 * s * fl, lx + 6 * s, ly - 26 * s * fl)
        ctx.curve_to(lx + 2 * s, ly - 18 * s, lx - 2 * s, ly - 11 * s, lx + 4 * s, ly - 7 * s)
        _rgb(ctx, (1.0, 0.80, 0.35))
        ctx.fill()
        amt = {"night": 1.0, "dusk": 0.6}.get(L.tod, 0.30)
        _lamp_glow(ctx, W, H, t, L, lx + 6 * s, ly - 16 * s, amt)
    if L.cfg["moon"]:                                # đêm: tối dần ra xa nguồn đèn
        _poly(ctx, [(-10, -10), (W + 10, -10), (W + 10, H + 10), (-10, H + 10)], (0.03, 0.04, 0.10),
              outline=False, alpha=0.18 if den else 0.30)


def _near_in(ctx, W, H, t, L, off):
    s = H / 1080.0
    k = _in_k(L) * 0.8
    wood = L.tone(TIMBER, k)
    wood_d = L.face_dark(TIMBER)
    _poly(ctx, [(-10, -10), (W + 10, -10), (W + 10, 0.045 * H), (-10, 0.045 * H)], wood, lw=2.0 * s)   # xà tiền cảnh
    per = 1.3 * W
    for base in (0.015 * W, 0.985 * W):              # cột tiền cảnh trên chân tảng đá
        for kk in range(-2, 3):
            x = base + kk * per - off
            if not (-60 * s < x < W + 60 * s):
                continue
            cw = 42 * s
            _poly(ctx, [(x - cw, -10), (x + cw, -10), (x + cw, H * 0.94), (x - cw, H * 0.94)], wood, lw=2.0 * s)
            _poly(ctx, [(x + cw * 0.3, -10), (x + cw, -10), (x + cw, H * 0.94), (x + cw * 0.3, H * 0.94)], wood_d,
                  outline=False, alpha=0.6)
            _poly(ctx, [(x - cw * 1.5, H * 0.94), (x + cw * 1.5, H * 0.94), (x + cw * 1.8, H + 10), (x - cw * 1.8, H + 10)],
                  L.tone((0.55, 0.53, 0.50), k), lw=2.0 * s)
    ctx.new_path()                                   # tua mành tre rủ hai bên xà
    for i in range(60):
        f = i / 59.0
        x = f * W
        if 0.30 * W < x < 0.70 * W:
            continue
        ln = (26 + 10 * ((i * 7) % 3)) * s + 3 * s * math.sin(t * 0.8 + i)
        ctx.move_to(x, 0.045 * H)
        ctx.line_to(x + 1.5 * s, 0.045 * H + ln)
    ctx.set_line_width(3.0 * s)
    _rgb(ctx, L.tone((0.72, 0.60, 0.36), k))
    ctx.stroke()


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning", variant=None, den=None):
    """Vẽ bối cảnh Cổ Loa thời Ngô. layer: sky|far|mid|near|all.
    variant=None: ngoài thành như cũ; "noi_that": nội thất nhà gỗ ước lệ nhìn ra sân.
    den (chỉ với noi_that): đèn dầu trên án thư; None = tự bật lúc chiều tối và đêm."""
    W, H = float(W), float(H)
    L = _Light(tod, W, H)
    if layer not in ("sky", "far", "mid", "near", "all"):
        return
    layers = ["sky", "far", "mid", "near"] if layer == "all" else [layer]
    cam_px = cam_x * PX_PER_M
    inside = variant == "noi_that"
    if inside:
        L.tod = tod if tod in TOD else "morning"
        if den is None:
            den = L.tod in ("dusk", "night")
    for name in layers:
        off = cam_px * PARALLAX[name]
        if name == "sky":
            _sky(ctx, W, H, t, L)
        elif name == "far":
            (_far_in if inside else _far)(ctx, W, H, t, L, off)
        elif name == "mid":
            if inside:
                _mid_in(ctx, W, H, t, L, off, den)
            else:
                _mid(ctx, W, H, t, L, off)
        elif name == "near":
            (_near_in if inside else _near)(ctx, W, H, t, L, off)
