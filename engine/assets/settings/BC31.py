# -*- coding: utf-8 -*-
"""BC31 - Phòng tuyến sông Như Nguyệt (1077): bối cảnh cắt giấy, 4 lớp thị sai.
Chỉ dùng math, random (Random cục bộ có seed), cairo. Không đọc file, không mạng."""
import math
import random
import cairo

META = {"id": "BC31", "ten": "Phòng tuyến sông Như Nguyệt", "layers": ["sky", "far", "mid", "near"]}

SEED = 1077
TAU = math.tau
OUTLINE = (0.10, 0.07, 0.05)
PPM = 55.0
PAR = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}
PER = {"far": 2000.0, "mid": 2400.0, "near": 1800.0}


def _hex(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


KIT_RED = _hex("#B71C1C")     # mau_ao / mau_co
KIT_GOLD = _hex("#FFC107")    # mau_vien
KIT_BROWN = _hex("#5D4037")   # mau_giap
KIT_SKIN = _hex("#C68E5A")    # mau_da
KIT_NAVY = _hex("#37474F")
EARTH = (0.56, 0.42, 0.27)
WOOD = (0.42, 0.28, 0.16)
BAMBOO = (0.52, 0.62, 0.28)
LEAF = (0.24, 0.45, 0.20)
ROOF = (0.30, 0.18, 0.14)
HILL = (0.42, 0.52, 0.46)
HILL_NEAR = (0.30, 0.40, 0.36)
STONE = (0.55, 0.53, 0.50)
WHITE = (1.0, 1.0, 1.0)

TOD = {
    "dawn": dict(top=(0.28, 0.33, 0.50), bot=(0.96, 0.66, 0.50), sun=(1.0, 0.66, 0.38),
                 sun_x=0.12, sun_y=0.52, elev=0.15, amb=0.80, tint=(1.0, 0.85, 0.75),
                 water=(0.45, 0.50, 0.60), night=False),
    "morning": dict(top=(0.45, 0.67, 0.86), bot=(0.90, 0.94, 0.97), sun=(1.0, 0.92, 0.72),
                    sun_x=0.25, sun_y=0.28, elev=0.5, amb=1.0, tint=(1, 1, 1),
                    water=(0.35, 0.55, 0.62), night=False),
    "noon": dict(top=(0.36, 0.62, 0.90), bot=(0.80, 0.90, 0.98), sun=(1.0, 0.97, 0.88),
                 sun_x=0.5, sun_y=0.10, elev=1.0, amb=1.05, tint=(1, 1, 1),
                 water=(0.30, 0.56, 0.66), night=False),
    "dusk": dict(top=(0.36, 0.24, 0.42), bot=(0.98, 0.45, 0.27), sun=(1.0, 0.50, 0.22),
                 sun_x=0.88, sun_y=0.50, elev=0.12, amb=0.75, tint=(1.0, 0.75, 0.60),
                 water=(0.55, 0.35, 0.35), night=False),
    "night": dict(top=(0.03, 0.04, 0.10), bot=(0.12, 0.16, 0.28), sun=(0.80, 0.85, 0.95),
                  sun_x=0.72, sun_y=0.18, elev=0.0, amb=0.38, tint=(0.55, 0.65, 1.0),
                  water=(0.08, 0.12, 0.22), night=True),
}

_RNG = random.Random(SEED)
_CLOUDS = [(_RNG.random(), 0.10 + 0.20 * _RNG.random(), 0.7 + 0.6 * _RNG.random()) for _ in range(6)]
_STARS = [(_RNG.random(), 0.02 + 0.5 * _RNG.random(), 0.8 + 1.2 * _RNG.random(), 0.3 + 0.7 * _RNG.random())
          for _ in range(60)]
_RIP = [(_RNG.uniform(0, 2400), 0.64 + 0.15 * _RNG.random(), 14 + 30 * _RNG.random()) for _ in range(14)]
_RSTAKE = sorted(_RNG.uniform(0, 2400) for _ in range(6))
_GRASS = [i * 100 + _RNG.uniform(-10, 10) for i in range(18)]
_CHONG = [(i * 130 + _RNG.uniform(-4, 4), 1 if i % 2 else -1) for i in range(14)]
_CRATE = [(_RNG.uniform(0, 1800), _RNG.uniform(0.9, 1.2)) for _ in range(5)]
_RIDGE = [(x, 0.40 + 0.030 * math.sin(2 * TAU * x / 2000) + 0.018 * math.sin(5 * TAU * x / 2000 + 1.3)
           + 0.010 * math.sin(9 * TAU * x / 2000)) for x in range(0, 2001, 200)]
_NEAR_HILL = [(x, 0.47 + 0.02 * math.sin(3 * TAU * x / 2000 + 0.5) + 0.012 * math.sin(7 * TAU * x / 2000))
              for x in range(0, 2001, 200)]
H_REF = 1080.0


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _sh(c, k):
    return tuple(min(1.0, max(0.0, v * k)) for v in c)


def _lit(c, T):
    return tuple(min(1.0, c[i] * T["amb"] * T["tint"][i]) for i in range(3))


def _fill(ctx, pts, rgb, lw=2.0, sc=1.0, outline=True, alpha=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], alpha)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw * sc)
        ctx.set_source_rgba(OUTLINE[0], OUTLINE[1], OUTLINE[2], alpha)
        ctx.stroke()
    else:
        ctx.fill()


def _line(ctx, p, q, w, rgb, alpha=1.0):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(w)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], alpha)
    ctx.move_to(*p)
    ctx.line_to(*q)
    ctx.stroke()


def _disc(ctx, x, y, r, rgb, alpha=1.0):
    ctx.arc(x, y, r, 0, TAU)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], alpha)
    ctx.fill()


def _ell(ctx, x, y, rx, ry, rgb, alpha=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], alpha)
    ctx.fill()


def _xs(wx, off, P, W, pad):
    x = ((wx - off) % P) - P
    while x <= W + pad:
        if x >= -pad:
            yield x
        x += P


def _sundir(T):
    """Hướng bóng hắt theo nguồn sáng: -1 (sang trái) .. +1 (sang phải)."""
    return -(T["sun_x"] - 0.5) * 2.0


def _shadow(ctx, x, y, w, h, T, sc, alpha_k=1.0):
    """Bóng đổ trên đất: dài theo hướng ngược mặt trời, ngắn khi nắng cao."""
    L = 0.3 + 1.6 * (1.0 - T["elev"])
    dx = _sundir(T) * L * h * 0.6
    a = (0.45 if T["night"] else 0.55) * alpha_k
    _fill(ctx, [(x - w, y), (x + w, y), (x + w + dx, y + 0.03 * h), (x - w + dx, y + 0.03 * h)],
          (0.06, 0.04, 0.02), outline=False, alpha=a)


def _rim(ctx, pts, T, sc):
    """Cạnh sáng dọc đỉnh đồi phía mặt trời: tạo khối cho núi."""
    lit = _lit(WHITE, T)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(2.0 * sc)
    ctx.set_source_rgba(lit[0], lit[1], lit[2], 0.28 if T["elev"] > 0.1 else 0.08)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.stroke()


def _flag(ctx, px, py, sc, t, ph, T):
    _line(ctx, (px, py), (px, py + 110 * sc), 3 * sc, WOOD)
    w = math.sin(t * 4 + ph) * 5 * sc
    pts = [(px + 2 * sc, py + 2 * sc), (px + 52 * sc, py + 6 * sc + w),
           (px + 50 * sc, py + 34 * sc - w), (px + 2 * sc, py + 36 * sc)]
    _fill(ctx, pts, _lit(KIT_RED, T), 1.5, sc)
    _line(ctx, (px + 3 * sc, py + 32 * sc), (px + 48 * sc, py + 32 * sc), 3 * sc, _lit(KIT_GOLD, T))


def _sky(ctx, W, H, T, t, sc):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *T["top"])
    g.add_color_stop_rgb(1, *T["bot"])
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()
    sx, sy = T["sun_x"] * W, T["sun_y"] * H
    if T["night"]:
        for fx, fy, r, a in _STARS:
            _disc(ctx, fx * W, fy * H, r * sc, (0.92, 0.94, 1.0), a * 0.8)
        _disc(ctx, sx, sy, 38 * sc, (0.92, 0.92, 0.86))
        _disc(ctx, sx + 14 * sc, sy - 6 * sc, 34 * sc, T["top"])
    else:
        rg = cairo.RadialGradient(sx, sy, 8 * sc, sx, sy, 0.42 * H)
        rg.add_color_stop_rgba(0, T["sun"][0], T["sun"][1], T["sun"][2], 0.85)
        rg.add_color_stop_rgba(1, T["sun"][0], T["sun"][1], T["sun"][2], 0.0)
        ctx.set_source(rg)
        ctx.rectangle(0, 0, W, H)
        ctx.fill()
        _disc(ctx, sx, sy, 34 * sc, T["sun"])
    cl, cd = _lit(WHITE, T), _lit((0.80, 0.83, 0.88), T)
    span = W + 400 * sc
    for fx, fy, k in _CLOUDS:
        cx = (fx * W + t * 12 * sc) % span - 200 * sc
        cy = fy * H
        rx = 90 * sc * k
        _ell(ctx, cx, cy + 6 * sc, rx, 22 * sc * k, cd, 0.9)
        _ell(ctx, cx, cy, rx, 24 * sc * k, cl, 0.95)
        _ell(ctx, cx - rx * 0.35, cy - 12 * sc * k, rx * 0.45, 20 * sc * k, cl, 0.95)


def _palisade(ctx, bx, ytop, H, T, sc):
    """Lũy gỗ: cọc nhọn có mặt sáng/tối, cổng đá có mái, tháp canh gỗ."""
    lit_face = _lit(_sh(WOOD, 1.25), T)
    dark_face = _lit(_sh(WOOD, 0.75), T)
    sd = _sundir(T)
    for x in range(0, 2001, 80):
        xx = bx + x * sc
        _fill(ctx, [(xx - 4 * sc, ytop + 2 * sc), (xx + 4 * sc, ytop + 2 * sc), (xx, ytop - 22 * sc)],
              lit_face if sd > 0 else dark_face, 0.9, sc)
        _fill(ctx, [(xx, ytop + 2 * sc), (xx + 4 * sc, ytop + 2 * sc), (xx, ytop - 22 * sc)],
              dark_face if sd > 0 else lit_face, 0.5, sc, outline=False)
    # bóng hắt của lũy xuống mặt đất
    _fill(ctx, [(bx, ytop + 2 * sc), (bx + 2000 * sc, ytop + 2 * sc),
                (bx + 2000 * sc + sd * 40 * sc, ytop + 14 * sc), (bx + sd * 40 * sc, ytop + 14 * sc)],
          (0.06, 0.04, 0.02), outline=False, alpha=0.35 if not T["night"] else 0.2)
    tx = bx + 900 * sc
    _fill(ctx, [(tx - 48 * sc, ytop), (tx + 48 * sc, ytop), (tx + 44 * sc, ytop - 60 * sc),
                (tx - 44 * sc, ytop - 60 * sc)], _lit(STONE, T), 1.5, sc)
    _fill(ctx, [(tx - 16 * sc, ytop), (tx + 16 * sc, ytop), (tx + 16 * sc, ytop - 26 * sc),
                (tx - 16 * sc, ytop - 26 * sc)], _sh(STONE, 0.45), 1.0, sc)
    _fill(ctx, [(tx - 58 * sc, ytop - 60 * sc), (tx + 58 * sc, ytop - 60 * sc),
                (tx + 50 * sc, ytop - 72 * sc), (tx - 50 * sc, ytop - 72 * sc)], _lit(ROOF, T), 1.5, sc)
    _fill(ctx, [(tx - 60 * sc, ytop - 72 * sc), (tx + 60 * sc, ytop - 72 * sc), (tx, ytop - 100 * sc)],
          _lit(ROOF, T), 1.5, sc)
    _line(ctx, (tx, ytop - 100 * sc), (tx, ytop - 112 * sc), 2 * sc, _lit(KIT_GOLD, T))
    tx2 = bx + 1500 * sc
    for dx in (-22, 22):
        _line(ctx, (tx2 + dx * sc, ytop), (tx2 + dx * sc, ytop - 52 * sc), 4 * sc, _sh(WOOD, 0.8))
    _fill(ctx, [(tx2 - 36 * sc, ytop - 52 * sc), (tx2 + 36 * sc, ytop - 52 * sc),
                (tx2 + 30 * sc, ytop - 58 * sc), (tx2 - 30 * sc, ytop - 58 * sc)], _sh(EARTH, 1.05), 1.2, sc)
    _fill(ctx, [(tx2 - 46 * sc, ytop - 58 * sc), (tx2 + 46 * sc, ytop - 58 * sc), (tx2, ytop - 92 * sc)],
          _lit(ROOF, T), 1.5, sc)


def _far(ctx, W, H, T, off, t, sc):
    P = PER["far"] * sc
    base_hill = _lit(_mix(HILL, T["bot"], 0.35), T)
    near_hill = _lit(_mix(HILL_NEAR, T["bot"], 0.25), T)
    wall = _lit(EARTH, T)
    ytop = H * 0.545
    for bx in _xs(0.0, off, P, W, P):
        pts = [(bx + x * sc, H * y) for x, y in _RIDGE]
        _fill(ctx, pts + [(bx + 2000 * sc, H * 0.62), (bx, H * 0.62)], base_hill, 1.5, sc)
        _rim(ctx, pts, T, sc)
        pts2 = [(bx + x * sc, H * y) for x, y in _NEAR_HILL]
        _fill(ctx, pts2 + [(bx + 2000 * sc, H * 0.62), (bx, H * 0.62)], near_hill, 1.5, sc)
        _fill(ctx, [(bx, ytop), (bx + 2000 * sc, ytop), (bx + 2000 * sc, H * 0.62), (bx, H * 0.62)],
              _sh(wall, 0.72), 1.5, sc)
        _fill(ctx, [(bx, ytop), (bx + 2000 * sc, ytop), (bx + 2000 * sc, ytop + 4 * sc), (bx, ytop + 4 * sc)],
              _sh(wall, 1.15), 1.0, sc, outline=False)
        _palisade(ctx, bx, ytop, H, T, sc)
        for wx in (300, 1500):
            _flag(ctx, bx + wx * sc, ytop - 110 * sc, sc, t, wx * 0.01, T)
        for wx, hh in ((120, 80), (760, 95)):
            sx0 = bx + wx * sc
            for k, dx in enumerate((-10, -2, 7)):
                h = (hh + 8 * (k % 2)) * sc
                _line(ctx, (sx0 + dx * sc, H * 0.62), (sx0 + (dx + 3) * sc, H * 0.62 - h), 4 * sc, _sh(LEAF, 0.9))
                yl = H * 0.62 - h * 0.6
                _fill(ctx, [(sx0 + (dx + 3) * sc, yl), (sx0 + (dx + 16) * sc, yl + 6 * sc),
                            (sx0 + (dx + 3) * sc, yl + 12 * sc)], LEAF, 0.8, sc)


def _soldier(ctx, x, y, sc, T, k):
    """Lính xa: thân áo, đầu, mũ vàng viền, giáo ngắn."""
    cloth = _lit(KIT_RED if k % 2 else KIT_NAVY, T)
    _fill(ctx, [(x - 4 * sc, y - 18 * sc), (x + 4 * sc, y - 18 * sc), (x + 5 * sc, y), (x - 5 * sc, y)],
          cloth, 1.0, sc)
    _disc(ctx, x, y - 22 * sc, 4.5 * sc, _lit(KIT_SKIN, T))
    _fill(ctx, [(x - 5 * sc, y - 24 * sc), (x + 5 * sc, y - 24 * sc), (x + 3 * sc, y - 30 * sc),
                (x - 3 * sc, y - 30 * sc)], _lit(KIT_GOLD, T), 0.8, sc)
    _line(ctx, (x + 6 * sc, y), (x + 6 * sc, y - 56 * sc), 1.6 * sc, WOOD)


def _mid(ctx, W, H, T, off, t, sc):
    P = PER["mid"] * sc
    y0, y1 = H * 0.62, H * 0.80
    wcol = _lit(_mix(T["water"], T["bot"], 0.30), T)
    wdeep = _lit(T["water"], T)
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgb(0, *wcol)
    g.add_color_stop_rgb(1, *wdeep)
    ctx.set_source(g)
    ctx.rectangle(0, y0, W, y1 - y0)
    ctx.fill()
    light = _lit(WHITE, T)
    for wx, yf, L in _RIP:
        for bx in _xs(wx * sc, off, P, W, 40 * sc):
            yy = H * yf + math.sin(t * 1.5 + wx) * 1.5 * sc
            _line(ctx, (bx, yy), (bx + L * sc, yy), 2 * sc, light, 0.30)
    if not T["night"]:
        sx = T["sun_x"] * W
        for k in range(3):
            w = (60 - 14 * k) * sc
            _line(ctx, (sx - w, 0.64 * H + k * 0.03 * H), (sx + w, 0.64 * H + k * 0.03 * H), 2 * sc,
                  T["sun"], 0.40)
    for wx in _RSTAKE:
        for bx in _xs(wx * sc, off, P, W, 30 * sc):
            by = H * 0.725
            _ell(ctx, bx, by, 12 * sc, 3 * sc, light, 0.30)
            _line(ctx, (bx, by), (bx, by - 0.035 * H), 5 * sc, _sh(WOOD, 0.8))
    for wx in (520, 1700):
        for bx in _xs(wx * sc, off, P, W, 160 * sc):
            yb = H * 0.71 + 2 * sc * math.sin(t * 1.3 + wx)
            L = 240 * sc
            _ell(ctx, bx + 10 * sc, yb + 6 * sc, L * 0.55, 7 * sc, OUTLINE, 0.50)
            hull = _lit(WOOD, T)
            _fill(ctx, [(bx - L / 2, yb - 40 * sc), (bx + L / 2, yb - 46 * sc),
                        (bx + L * 0.38, yb), (bx - L * 0.36, yb)], hull, 2.0, sc)
            # mép sáng phía mặt trời trên mạn thuyền
            _line(ctx, (bx - L / 2 + 4 * sc, yb - 40 * sc), (bx + L / 2 - 4 * sc, yb - 46 * sc),
                  5 * sc, _lit(KIT_GOLD, T))
            _fill(ctx, [(bx - 60 * sc, yb - 84 * sc), (bx + 40 * sc, yb - 90 * sc),
                        (bx + 40 * sc, yb - 70 * sc), (bx - 60 * sc, yb - 64 * sc)], _lit(KIT_RED, T), 1.2, sc)
            for i in range(3):
                _soldier(ctx, bx - L * 0.3 + i * L * 0.2, yb - 42 * sc, sc, T, i + int(wx))
            _flag(ctx, bx - L * 0.2, yb - 46 * sc - 60 * sc, sc, t, wx, T)


def _crate(ctx, x, y, s, T, sc):
    """Thùng gỗ: mặt sáng phía mặt trời, mặt tối phía đối diện, bóng hắt."""
    c = _lit(_sh(WOOD, 1.1), T)
    w = 16 * s * sc
    _shadow(ctx, x, y, w + 2 * sc, 0.2 * H_REF, T, sc, 0.8)
    _fill(ctx, [(x - w, y), (x + w, y), (x + w, y - 24 * s * sc), (x - w, y - 24 * s * sc)], c, 1.5, sc)
    side = _sh(c, 0.7) if _sundir(T) > 0 else _sh(c, 1.25)
    _fill(ctx, [(x + w - 6 * sc, y), (x + w, y), (x + w, y - 24 * s * sc), (x + w - 6 * sc, y - 24 * s * sc)],
          side, 0.8, sc, outline=False)
    _line(ctx, (x - w, y - 12 * s * sc), (x + w, y - 12 * s * sc), 2 * sc, _sh(c, 0.6))


def _near(ctx, W, H, T, off, t, sc):
    P = PER["near"] * sc
    gr = cairo.LinearGradient(0, H * 0.92, 0, H)
    gr.add_color_stop_rgb(0, *_lit(_sh(EARTH, 1.1), T))
    gr.add_color_stop_rgb(1, *_lit(_sh(EARTH, 0.7), T))
    ctx.set_source(gr)
    ctx.rectangle(0, H * 0.92, W, H * 0.08)
    ctx.fill()
    for gx in _GRASS:
        for bx in _xs(gx * sc, off, P, W, 20 * sc):
            _fill(ctx, [(bx - 7 * sc, H * 0.93), (bx - 1 * sc, H * 0.90), (bx + 2 * sc, H * 0.93)],
                  LEAF, 0.8, sc)
            _fill(ctx, [(bx + 1 * sc, H * 0.93), (bx + 4 * sc, H * 0.895), (bx + 8 * sc, H * 0.93)],
                  _sh(LEAF, 1.2), 0.6, sc)
    for cx, d in _CHONG:
        for bx in _xs(cx * sc, off, P, W, 30 * sc):
            tipx = bx + d * 14 * sc
            _fill(ctx, [(bx - 6 * sc, H * 0.99), (bx + 6 * sc, H * 0.99), (tipx, H * 0.912)],
                  _lit(BAMBOO, T), 1.5, sc)
    for cx, s in _CRATE:
        for bx in _xs(cx * sc, off, P, W, 40 * sc):
            if 0.05 * W < bx < 0.95 * W:
                _crate(ctx, bx, H * 0.975, s, T, sc)
    # bụi tre rìa: thân tròn có dải sáng/tối, đốt, lá hai tông
    sd = _sundir(T)
    for cx in (150, 1050):
        for bx in _xs(cx * sc, off, P, W, 80 * sc):
            if not (bx < 0.2 * W or bx > 0.8 * W):
                continue
            _ell(ctx, bx + sd * 60 * sc, H * 0.99, 80 * sc, 9 * sc, (0.06, 0.04, 0.02), 0.35)
            for k, dx in enumerate((-40, -10, 22)):
                sx0 = bx + dx * sc
                lean = (dx * 0.3 + math.sin(t * 0.8 + k) * 3) * sc
                top = (sx0 + lean, -0.05 * H)
                base = _lit(BAMBOO, T)
                _line(ctx, (sx0, H * 0.93), top, 16 * sc, _sh(base, 0.7))
                _line(ctx, (sx0 - 3 * sc, H * 0.93), (top[0] - 3 * sc, top[1]), 6 * sc, _sh(base, 1.2))
                for n in range(1, 7):
                    yy = H * 0.93 - n * H * 0.15
                    _line(ctx, (sx0 - 8 * sc, yy), (sx0 + 8 * sc, yy), 2.5 * sc, _sh(BAMBOO, 0.5), 0.9)
                for j in range(3):
                    ly = H * (0.05 + 0.13 * j)
                    lx = sx0 + lean * (1 - 0.1 * j)
                    _fill(ctx, [(lx, ly), (lx + 60 * sc, ly + 14 * sc), (lx + 4 * sc, ly + 34 * sc)],
                          _lit(LEAF, T), 1.2, sc)
                    _fill(ctx, [(lx, ly), (lx + 30 * sc, ly + 8 * sc), (lx + 4 * sc, ly + 18 * sc)],
                          _sh(_lit(LEAF, T), 1.3), 0.6, sc, outline=False)


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    T = TOD.get(tod, TOD["morning"])
    sc = H / 1080.0
    if layer == "all":
        names = ["sky", "far", "mid", "near"]
    elif layer in PAR:
        names = [layer]
    else:
        names = []
    painters = {"far": _far, "mid": _mid, "near": _near}
    ctx.save()
    for n in names:
        if n == "sky":
            _sky(ctx, W, H, T, t, sc)
        else:
            off = cam_x * PPM * sc * PAR[n]
            painters[n](ctx, W, H, T, off, t, sc)
    ctx.restore()
