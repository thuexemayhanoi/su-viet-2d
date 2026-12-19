# -*- coding: utf-8 -*-
"""BC10 - Rừng núi Cấm Khê (preset forest, phim P04, thời tiết Mưa).
Bối cảnh cắt giấy 2D bằng cairo: nét viền nâu sẫm, mảng màu phẳng, một nguồn sáng theo giờ.
Thị sai: far 5%, mid 25%, near 100% của cam_x. Lớp near để trống 40–90% chiều cao giữa."""
import math
import random

import cairo

META = {"id": "BC10", "ten": "Rừng núi Cấm Khê", "layers": ["sky", "far", "mid", "near"],
        "preset": "forest", "phim": "P04", "thoi_tiet": "Mưa"}

OUTLINE = (0.10, 0.07, 0.05)
TAU = math.tau
REF_W, REF_H = 1280.0, 720.0
WORLD = 1600.0
PX_PER_M = 30.0
PARALLAX = {"far": 0.05, "mid": 0.25, "near": 1.0}
TRUNK = (0.34, 0.22, 0.13)
FOL = {"pine": (0.16, 0.34, 0.24), "broad": (0.27, 0.50, 0.25)}
FAR_ROCK = (0.42, 0.44, 0.50)
ROCK_DARK = (0.26, 0.27, 0.32)
MID_HILL = (0.22, 0.36, 0.28)
WATER = (0.30, 0.42, 0.46)
GRASS = (0.24, 0.40, 0.18)
LOG_COL = (0.40, 0.26, 0.14)

TOD = {
    "dawn":    {"top": (0.34, 0.36, 0.52), "bot": (0.96, 0.66, 0.48), "sun": (1.00, 0.62, 0.35),
                "sx": 0.14, "sh": 0.10, "amb": 0.60, "tint": (1.00, 0.86, 0.80), "shadow": 1.4, "moon": False},
    "morning": {"top": (0.40, 0.62, 0.80), "bot": (0.84, 0.90, 0.86), "sun": (1.00, 0.94, 0.72),
                "sx": 0.26, "sh": 0.35, "amb": 0.80, "tint": (1.00, 0.98, 0.94), "shadow": 0.9, "moon": False},
    "noon":    {"top": (0.44, 0.68, 0.86), "bot": (0.90, 0.94, 0.90), "sun": (1.00, 0.98, 0.88),
                "sx": 0.50, "sh": 0.90, "amb": 1.00, "tint": (1.00, 1.00, 1.00), "shadow": 0.35, "moon": False},
    "dusk":    {"top": (0.28, 0.22, 0.40), "bot": (0.92, 0.50, 0.30), "sun": (1.00, 0.55, 0.28),
                "sx": 0.86, "sh": 0.12, "amb": 0.58, "tint": (1.00, 0.84, 0.72), "shadow": 1.5, "moon": False},
    "night":   {"top": (0.03, 0.04, 0.10), "bot": (0.10, 0.13, 0.20), "sun": (0.90, 0.92, 0.84),
                "sx": 0.74, "sh": 0.55, "amb": 0.30, "tint": (0.70, 0.78, 1.00), "shadow": 0.8, "moon": True},
}

# ---------------------------------------------------------------- dữ liệu cố định (seed)
_R = random.Random(1288)


def _harm(n, amp):
    return [(k, amp / k * (0.6 + 0.8 * _R.random()), _R.random() * TAU) for k in range(1, n + 1)]


def _scatter(n, h_lo, h_hi, kinds):
    return [(_R.random() * WORLD, _R.uniform(h_lo, h_hi), _R.choice(kinds), _R.random()) for _ in range(n)]


HARM_FAR = _harm(5, 70.0)
HARM_MID = _harm(5, 40.0)
TREES_FAR = _scatter(26, 40, 70, ["pine"])
TREES_MID = _scatter(22, 120, 200, ["pine", "broad"])
TREES_NEAR = _scatter(16, 0.9, 1.3, ["pine", "broad"])
CANOPY = [(_R.random() * WORLD, _R.uniform(60, 110), _R.uniform(0.85, 1.15)) for _ in range(12)]
STARS = [(_R.random(), _R.random() * 0.45, _R.uniform(0.8, 1.6), _R.random()) for _ in range(40)]
CLOUDS = [(_R.random(), _R.uniform(0.08, 0.26), _R.uniform(0.10, 0.18), _R.uniform(0.6, 1.2)) for _ in range(5)]
RAIN = [(_R.random(), _R.random(), _R.uniform(0.9, 1.3), _R.uniform(12, 22)) for _ in range(70)]
RIPPLES = [(_R.random(), _R.random(), _R.random()) for _ in range(10)]
# kiến trúc địa chất: vách đá Cấm Khê (wx, rộng, cao) trong thế giới
CLIFFS = [(WORLD * 0.35, 170.0, 120.0), (WORLD * 0.82, 120.0, 90.0)]
# đạo cụ bờ suối: đá (wx, cỡ) và khúc gỗ đổ (wx, dài)
BOULDERS = [(WORLD * 0.12, 26.0), (WORLD * 0.47, 18.0), (WORLD * 0.71, 34.0), (WORLD * 0.93, 22.0)]
LOGS = [(WORLD * 0.58, 120.0)]


# ---------------------------------------------------------------- tiện ích
def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _lit(rgb, tod, k=1.0):
    p = TOD[tod]
    f = p["amb"] * k
    t = p["tint"]
    return tuple(min(1.0, rgb[i] * t[i] * f) for i in range(3))


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _poly(ctx, pts, rgb, lw=1.6, outline=True):
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _disc(ctx, x, y, r, rgb, outline=True, a=1.0):
    ctx.arc(x, y, r, 0, TAU)
    _c(ctx, rgb, a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(1.6)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _ellipse(ctx, x, y, rx, ry, rgb, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    ctx.fill()


def _ridge(xw, harm, base):
    v = 0.0
    for k, a, ph in harm:
        v += a * math.sin(TAU * k * xw / WORLD + ph)
    return base + v


def _screen_copies(wx, off, sxs):
    P = WORLD * sxs
    b = (wx * sxs - off) % P
    return (b, b - P)


def _light(tod, W):
    p = TOD[tod]
    ldir = (p["sx"] - 0.5) * 2.0
    side = 1 if ldir >= 0 else -1
    return ldir, side


# ---------------------------------------------------------------- cây & đạo cụ
def _shadow(ctx, x, yb, h, wid, tod, ldir):
    """Bóng tiếp xúc dưới chân + bóng đổ dài theo hướng ngược nguồn sáng."""
    p = TOD[tod]
    a = 0.16 if tod == "night" else 0.34
    _ellipse(ctx, x, yb, wid * 1.6, max(2.0, wid * 0.35), (0.04, 0.04, 0.03), a=a + 0.10)
    L = h * p["shadow"] * 0.5
    dx = -ldir * L
    pts = [(x - wid * 0.6, yb), (x + wid * 0.6, yb), (x + wid * 0.6 + dx, yb + L * 0.08), (x - wid * 0.6 + dx, yb + L * 0.08)]
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    _c(ctx, (0.04, 0.04, 0.03), a)
    ctx.fill()


def _pine(ctx, x, yb, h, col, tod, side, lw):
    tw = max(2.0, h * 0.035)
    _poly(ctx, [(x - tw, yb), (x + tw, yb), (x + tw * 0.6, yb - h * 0.35), (x - tw * 0.6, yb - h * 0.35)],
          _lit(TRUNK, tod, 0.8), lw=lw)
    dark, lit = _lit(col, tod, 0.62), _lit(col, tod, 1.3)
    for i in range(4):
        base = yb - h * (0.30 + 0.20 * i)
        hw = h * (0.26 - 0.045 * i)
        apex = base - h * 0.34
        _poly(ctx, [(x, apex), (x + hw, base), (x - hw, base)], dark, lw=lw)
        # mặt sáng: một nửa tam giác phía nguồn sáng, tách bằng đường gân
        _poly(ctx, [(x, apex), (x + side * hw, base), (x, base)], lit, outline=False)
        _poly(ctx, [(x, apex), (x + side * hw * 0.5, base - h * 0.02), (x + side * hw * 0.15, base - h * 0.14)],
              _mix(lit, (1, 1, 1), 0.15), outline=False)


def _broad(ctx, x, yb, h, col, tod, side, lw):
    tw = max(2.0, h * 0.04)
    _poly(ctx, [(x - tw, yb), (x + tw, yb), (x + tw * 0.6, yb - h * 0.4), (x - tw * 0.6, yb - h * 0.4)],
          _lit(TRUNK, tod, 0.8), lw=lw)
    cy = yb - h * 0.6
    r = h * 0.24
    dark, lit = _lit(col, tod, 0.62), _lit(col, tod, 1.3)
    for dx, dy, k in ((-0.5, -0.1, 0.9), (0.5, -0.1, 0.9), (0.0, -0.45, 1.0), (0.0, 0.1, 0.95)):
        _disc(ctx, x + dx * r, cy + dy * r, r * k, dark, outline=True)
    # đổ khối: vầng sáng lệch về phía nguồn sáng, bóng khuất ở phía đối diện
    _disc(ctx, x + side * r * 0.40, cy - r * 0.30, r * 0.58, lit, outline=False)
    _disc(ctx, x + side * r * 0.62, cy - r * 0.48, r * 0.22, _mix(lit, (1, 1, 1), 0.2), outline=False)


def _tree(ctx, x, yb, h, kind, col, tod, ldir, side, lw=1.6, wid=None):
    wid = wid if wid is not None else max(4.0, h * 0.18)
    _shadow(ctx, x, yb, h, wid, tod, ldir)
    if kind == "pine":
        _pine(ctx, x, yb, h, col, tod, side, lw)
    else:
        _broad(ctx, x, yb, h, col, tod, side, lw)


def _cliff(ctx, x, yb, w, h, tod, side):
    """Vách đá cắt giấy: mặt sáng phía nguồn sáng, các vỉa đá nằm ngang."""
    top = yb - h
    pts = [(x - w / 2, yb), (x - w * 0.42, top + h * 0.28), (x - w * 0.12, top), (x + w * 0.18, top + h * 0.10),
           (x + w / 2, yb)]
    base = _lit(FAR_ROCK, tod, 0.95)
    _poly(ctx, pts, base, lw=1.5)
    lit_pts = [(x + side * w * 0.02, top), (x + w * 0.18, top + h * 0.10), (x + w / 2, yb), (x + side * w * 0.12, yb)]
    _poly(ctx, lit_pts, _lit(FAR_ROCK, tod, 1.25), outline=False)
    dk = _lit(ROCK_DARK, tod, 1.0)
    for i in range(1, 4):
        yy = top + h * i / 4.0
        ctx.set_line_width(1.2)
        _c(ctx, dk, 0.8)
        ctx.move_to(x - w * 0.3, yy)
        ctx.line_to(x + w * 0.25, yy + h * 0.03)
        ctx.stroke()


def _boulder(ctx, x, y, r, tod, side):
    pts = [(x - r, y), (x - r * 0.7, y - r * 0.8), (x, y - r), (x + r * 0.8, y - r * 0.7), (x + r, y)]
    _poly(ctx, pts, _lit(FAR_ROCK, tod, 0.85), lw=1.6)
    _poly(ctx, [(x + side * r * 0.1, y - r * 0.95), (x + r * 0.8, y - r * 0.7), (x + r, y), (x + side * r * 0.2, y)],
          _lit(FAR_ROCK, tod, 1.25), outline=False)
    _ellipse(ctx, x, y, r * 1.1, r * 0.22, (0.04, 0.04, 0.03), a=0.35)


def _log(ctx, x, y, L, tod):
    _ellipse(ctx, x, y, L * 0.55, 5, (0.04, 0.04, 0.03), a=0.35)
    _poly(ctx, [(x - L / 2, y - 12), (x + L / 2, y - 12), (x + L / 2, y), (x - L / 2, y)], _lit(LOG_COL, tod, 1.0), lw=1.5)
    _disc(ctx, x + L / 2, y - 6, 6, _lit((0.62, 0.45, 0.26), tod, 1.0), lw=1.2) if False else None
    ctx.arc(x + L / 2, y - 6, 6, 0, TAU)
    _c(ctx, _lit((0.62, 0.45, 0.26), tod))
    ctx.fill_preserve()
    ctx.set_line_width(1.4)
    _c(ctx, OUTLINE)
    ctx.stroke()


# ---------------------------------------------------------------- các lớp
def _sky(ctx, W, H, t, tod):
    p = TOD[tod]
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *p["top"])
    g.add_color_stop_rgb(1, *p["bot"])
    ctx.set_source(g)
    ctx.paint()
    s = H / REF_H
    sx, sy = W * p["sx"], H * (0.16 + 0.35 * (1 - p["sh"]))
    if p["moon"]:
        for fx, fy, r, tw in STARS:
            a = 0.35 + 0.5 * (0.5 + 0.5 * math.sin(TAU * (t * 0.25 + tw)))
            _disc(ctx, fx * W, fy * H, r * s, (0.92, 0.93, 0.86), outline=False, a=a)
        _disc(ctx, sx, sy, 24 * s, (0.92, 0.93, 0.86))
    else:
        rg = cairo.RadialGradient(sx, sy, 0, sx, sy, 180 * s)
        rg.add_color_stop_rgba(0, *p["sun"], 0.55)
        rg.add_color_stop_rgba(1, *p["sun"], 0.0)
        ctx.set_source(rg)
        ctx.arc(sx, sy, 180 * s, 0, TAU)
        ctx.fill()
        _disc(ctx, sx, sy, 22 * s, p["sun"])
    cloud = _lit((0.94, 0.94, 0.92), tod, 1.0)
    for bx, by, cw, sp in CLOUDS:
        cx = ((bx * W + t * sp * W * 0.012) % (W * 1.4)) - W * 0.2
        cy = by * H
        w = cw * W
        for dx, rx in ((-0.3, 0.35), (0.05, 0.45), (0.35, 0.3)):
            _ellipse(ctx, cx + dx * w, cy, rx * w * 0.5, rx * w * 0.2, cloud, a=0.92)


def _far(ctx, W, H, t, tod, off):
    sxs, sys_ = W / REF_W, H / REF_H
    top = TOD[tod]["top"]
    ldir, side = _light(tod, W)
    pts, x = [], -12.0
    while x <= W + 12:
        pts.append((x, _ridge((x + off) / sxs, HARM_FAR, 300.0) * sys_))
        x += 16
    col = _mix(_lit(FAR_ROCK, tod, 1.0), top, 0.45)
    _poly(ctx, pts + [(W + 12, H * 0.75), (-12, H * 0.75)], col, lw=1.5)
    for wx, w, h in CLIFFS:
        for b in _screen_copies(wx, off, sxs):
            if -200 < b < W + 200:
                yb = _ridge(wx, HARM_FAR, 300.0) * sys_ + 30 * sys_
                _cliff(ctx, b, yb, w * sys_, h * sys_, tod, side)
    for wx, h, kind, v in TREES_FAR:
        for b in _screen_copies(wx, off, sxs):
            if -60 < b < W + 60:
                yb = _ridge(wx, HARM_FAR, 300.0) * sys_ + 26 * sys_
                _tree(ctx, b, yb, h * sys_, kind, _mix(FOL["pine"], top, 0.5), tod, 0, 1, lw=1.0, wid=3)
    mist = cairo.LinearGradient(0, H * 0.40, 0, H * 0.62)
    mist.add_color_stop_rgba(0, *top, 0.0)
    mist.add_color_stop_rgba(1, *top, 0.45)
    ctx.set_source(mist)
    ctx.rectangle(0, H * 0.40, W, H * 0.22)
    ctx.fill()


def _mid(ctx, W, H, t, tod, off, ldir, side):
    sxs, sys_ = W / REF_W, H / REF_H
    pts, x = [], -12.0
    while x <= W + 12:
        pts.append((x, _ridge((x + off) / sxs, HARM_MID, 480.0) * sys_))
        x += 12
    _poly(ctx, pts + [(W + 12, H), (-12, H)], _lit(MID_HILL, tod, 1.0), lw=1.8)
    for wx, h, kind, v in TREES_MID:
        for b in _screen_copies(wx, off, sxs):
            if -120 < b < W + 120:
                yb = _ridge(wx, HARM_MID, 480.0) * sys_ + 6 * sys_
                _tree(ctx, b, yb, h * sys_, kind, FOL[kind], tod, ldir, side, lw=1.6)


def _near(ctx, W, H, t, tod, off, ldir, side):
    sxs, sys_ = W / REF_W, H / REF_H
    for wx, r, k in CANOPY:
        for b in _screen_copies(wx, off, sxs):
            if -150 < b < W + 150:
                _disc(ctx, b, -6 * sys_, r * sxs * k, _lit(FOL["broad"], tod, 0.9))
    gy = H * 0.90
    _poly(ctx, [(-10, gy), (W + 10, gy), (W + 10, H + 10), (-10, H + 10)], _lit(GRASS, tod, 1.0), lw=2.0)
    wave = []
    x = -10.0
    while x <= W + 10:
        wave.append((x, gy + H * 0.012 * math.sin(TAU * (x / W * 2 - t * 0.35))))
        x += 20
    _poly(ctx, wave + [(W + 10, H + 10), (-10, H + 10)], _lit(WATER, tod, 1.0), lw=2.0)
    # đạo cụ bờ suối: đá và khúc gỗ theo thị sai near
    for wx, sz in BOULDERS:
        for b in _screen_copies(wx, off, sxs):
            if -60 < b < W + 60:
                _boulder(ctx, b, gy + H * 0.035, sz * sys_, tod, side)
    for wx, L in LOGS:
        for b in _screen_copies(wx, off, sxs):
            if -150 < b < W + 150:
                _log(ctx, b, gy + H * 0.06, L * sxs, tod)
    for wx, hh, kind, v in TREES_NEAR:
        for b in _screen_copies(wx, off, sxs):
            if (-0.12 * W < b < 0.20 * W) or (0.80 * W < b < 1.12 * W):
                _tree(ctx, b, H * 1.03, hh * H, kind, FOL[kind], tod, ldir, side, lw=2.4, wid=H * 0.03)
    for fx, fy, ph in RIPPLES:
        r = 3 + 7 * ((t * 0.7 + ph) % 1.0)
        a = 0.5 * (1 - (r - 3) / 7)
        ctx.save()
        ctx.translate(fx * W, gy + H * (0.02 + 0.07 * fy))
        ctx.scale(2.2, 1.0)
        ctx.arc(0, 0, r, 0, TAU)
        ctx.restore()
        _c(ctx, (0.9, 0.95, 1.0), a)
        ctx.set_line_width(1.0)
        ctx.stroke()
    ctx.set_line_width(1.2)
    for rx, ry, sp, ln in RAIN:
        y = (ry * H + t * sp * H * 0.9) % H
        x = rx * W + (y / H) * W * 0.08
        _c(ctx, (0.78, 0.84, 0.90), 0.55)
        ctx.move_to(x, y)
        ctx.line_to(x - 3 * sxs, y - ln * sys_)
        ctx.stroke()


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ BC10. layer: sky|far|mid|near|all; cam_x (m) gây thị sai; tod: dawn|morning|noon|dusk|night."""
    if tod not in TOD:
        tod = "morning"
    sxs = W / REF_W
    ldir, side = _light(tod, W)
    off = {k: cam_x * PX_PER_M * PARALLAX.get(k, 0.0) * sxs for k in ("far", "mid", "near")}
    ctx.save()
    try:
        want = ("sky", "far", "mid", "near") if layer == "all" else (layer,)
        if "sky" in want:
            _sky(ctx, W, H, t, tod)
        if "far" in want:
            _far(ctx, W, H, t, tod, off["far"])
        if "mid" in want:
            _mid(ctx, W, H, t, tod, off["mid"], ldir, side)
        if "near" in want:
            _near(ctx, W, H, t, tod, off["near"], ldir, side)
    finally:
        ctx.restore()
