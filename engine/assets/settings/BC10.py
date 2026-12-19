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
FOL = {"pine": (0.18, 0.38, 0.27), "broad": (0.30, 0.52, 0.26)}
FAR_ROCK = (0.42, 0.44, 0.50)
ROCK_DARK = (0.26, 0.27, 0.32)
MOSS = (0.28, 0.46, 0.22)
MID_HILL = (0.24, 0.39, 0.30)
WATER = (0.30, 0.42, 0.46)
GRASS = (0.26, 0.42, 0.19)
LOG_COL = (0.40, 0.26, 0.14)

TOD = {
    "dawn":    {"top": (0.34, 0.36, 0.52), "bot": (0.96, 0.66, 0.48), "sun": (1.00, 0.62, 0.35),
                "sx": 0.14, "sh": 0.10, "amb": 0.66, "tint": (1.00, 0.86, 0.80), "shadow": 1.4, "moon": False},
    "morning": {"top": (0.40, 0.62, 0.80), "bot": (0.84, 0.90, 0.86), "sun": (1.00, 0.94, 0.72),
                "sx": 0.26, "sh": 0.35, "amb": 0.86, "tint": (1.00, 0.98, 0.94), "shadow": 0.9, "moon": False},
    "noon":    {"top": (0.44, 0.68, 0.86), "bot": (0.90, 0.94, 0.90), "sun": (1.00, 0.98, 0.88),
                "sx": 0.50, "sh": 0.90, "amb": 1.00, "tint": (1.00, 1.00, 1.00), "shadow": 0.35, "moon": False},
    "dusk":    {"top": (0.28, 0.22, 0.40), "bot": (0.92, 0.50, 0.30), "sun": (1.00, 0.55, 0.28),
                "sx": 0.86, "sh": 0.12, "amb": 0.64, "tint": (1.00, 0.84, 0.72), "shadow": 1.5, "moon": False},
    "night":   {"top": (0.03, 0.04, 0.10), "bot": (0.10, 0.13, 0.20), "sun": (0.90, 0.92, 0.84),
                "sx": 0.74, "sh": 0.55, "amb": 0.38, "tint": (0.70, 0.78, 1.00), "shadow": 0.8, "moon": True},
}

_R = random.Random(1288)


def _harm(n, amp):
    return [(k, amp / k * (0.6 + 0.8 * _R.random()), _R.random() * TAU) for k in range(1, n + 1)]


def _scatter(n, h_lo, h_hi, kinds):
    return [(_R.random() * WORLD, _R.uniform(h_lo, h_hi), _R.choice(kinds), _R.random()) for _ in range(n)]


HARM_FAR = _harm(5, 70.0)
HARM_MID = _harm(5, 40.0)
TREES_FAR = _scatter(16, 40, 70, ["pine"])
TREES_MID = _scatter(14, 120, 200, ["pine", "broad"])
TREES_NEAR = _scatter(10, 0.75, 1.05, ["pine", "broad"])
CANOPY = [(_R.random() * WORLD, _R.uniform(60, 110), _R.uniform(0.85, 1.15)) for _ in range(8)]
STARS = [(_R.random(), _R.random() * 0.45, _R.uniform(0.8, 1.6), _R.random()) for _ in range(30)]
CLOUDS = [(_R.random(), _R.uniform(0.08, 0.26), _R.uniform(0.10, 0.18), _R.uniform(0.6, 1.2)) for _ in range(4)]
RAIN = [(_R.random(), _R.random(), _R.uniform(0.9, 1.3), _R.uniform(14, 26)) for _ in range(60)]
RIPPLES = [(_R.random(), _R.random(), _R.random()) for _ in range(8)]
CLIFFS = [(WORLD * 0.35, 170.0, 120.0), (WORLD * 0.82, 120.0, 90.0)]
BOULDERS = [(WORLD * 0.12, 26.0), (WORLD * 0.30, 14.0), (WORLD * 0.47, 18.0), (WORLD * 0.71, 34.0), (WORLD * 0.93, 22.0)]
LOGS = [(WORLD * 0.58, 120.0), (WORLD * 0.20, 70.0)]
FERNS = [(_R.random() * WORLD, _R.uniform(14, 24)) for _ in range(10)]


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


def _disc(ctx, x, y, r, rgb, outline=True, a=1.0, lw=1.6):
    ctx.arc(x, y, r, 0, TAU)
    _c(ctx, rgb, a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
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
    ldir = (TOD[tod]["sx"] - 0.5) * 2.0
    return ldir, (1 if ldir >= 0 else -1)


# ---------------------------------------------------------------- cây & đạo cụ
def _shadow(ctx, x, yb, h, wid, tod, ldir, long=True):
    p = TOD[tod]
    a = 0.20 if tod == "night" else 0.36
    _ellipse(ctx, x, yb, wid * 1.6, max(2.0, wid * 0.35), (0.04, 0.04, 0.03), a=a + 0.1)
    if not long:
        return
    L = h * p["shadow"] * 0.5
    dx = -ldir * L
    ctx.move_to(x - wid * 0.6, yb)
    ctx.line_to(x + wid * 0.6, yb)
    ctx.line_to(x + wid * 0.6 + dx, yb + L * 0.08)
    ctx.line_to(x - wid * 0.6 + dx, yb + L * 0.08)
    ctx.close_path()
    _c(ctx, (0.04, 0.04, 0.03), a)
    ctx.fill()


def _pine(ctx, x, yb, h, col, tod, side, lw, tiers=4):
    tw = max(2.0, h * 0.035)
    _poly(ctx, [(x - tw, yb), (x + tw, yb), (x + tw * 0.6, yb - h * 0.35), (x - tw * 0.6, yb - h * 0.35)],
          _lit(TRUNK, tod, 0.85), lw=lw)
    dark, lit = _lit(col, tod, 0.78), _lit(col, tod, 1.35)
    for i in range(tiers):
        base = yb - h * (0.30 + 0.20 * i)
        hw = h * (0.26 - 0.045 * i)
        apex = base - h * 0.34
        _poly(ctx, [(x, apex), (x + hw, base), (x - hw, base)], dark, lw=lw)
        _poly(ctx, [(x, apex), (x + side * hw, base), (x, base)], lit, outline=False)


def _broad(ctx, x, yb, h, col, tod, side, lw):
    tw = max(2.0, h * 0.04)
    _poly(ctx, [(x - tw, yb), (x + tw, yb), (x + tw * 0.6, yb - h * 0.4), (x - tw * 0.6, yb - h * 0.4)],
          _lit(TRUNK, tod, 0.85), lw=lw)
    cy = yb - h * 0.6
    r = h * 0.24
    dark, lit = _lit(col, tod, 0.75), _lit(col, tod, 1.3)
    for dx, dy, k in ((-0.5, -0.1, 0.9), (0.5, -0.1, 0.9), (0.0, -0.45, 1.0), (0.0, 0.1, 0.95)):
        _disc(ctx, x + dx * r, cy + dy * r, r * k, dark, lw=lw)
    _disc(ctx, x + side * r * 0.40, cy - r * 0.30, r * 0.58, lit, outline=False)
    _disc(ctx, x + side * r * 0.62, cy - r * 0.48, r * 0.22, _mix(lit, (1, 1, 1), 0.2), outline=False)


def _tree(ctx, x, yb, h, kind, col, tod, ldir, side, lw=1.6, wid=None, long=True, tiers=4):
    wid = wid if wid is not None else max(4.0, h * 0.18)
    _shadow(ctx, x, yb, h, wid, tod, ldir, long)
    if kind == "pine":
        _pine(ctx, x, yb, h, col, tod, side, lw, tiers)
    else:
        _broad(ctx, x, yb, h, col, tod, side, lw)


def _cliff(ctx, x, yb, w, h, tod, side):
    top = yb - h
    pts = [(x - w / 2, yb), (x - w * 0.42, top + h * 0.28), (x - w * 0.12, top), (x + w * 0.18, top + h * 0.10),
           (x + w / 2, yb)]
    _poly(ctx, pts, _lit(FAR_ROCK, tod, 0.95), lw=1.5)
    _poly(ctx, [(x + side * w * 0.02, top), (x + w * 0.18, top + h * 0.10), (x + w / 2, yb), (x + side * w * 0.12, yb)],
          _lit(FAR_ROCK, tod, 1.25), outline=False)
    _c(ctx, _lit(ROCK_DARK, tod), 0.8)
    ctx.set_line_width(1.2)
    for i in range(1, 4):
        yy = top + h * i / 4.0
        ctx.move_to(x - w * 0.3, yy)
        ctx.line_to(x + w * 0.25, yy + h * 0.03)
    ctx.stroke()


def _boulder(ctx, x, y, r, tod, side):
    _ellipse(ctx, x, y, r * 1.2, r * 0.25, (0.04, 0.04, 0.03), a=0.38)
    pts = [(x - r, y), (x - r * 0.7, y - r * 0.8), (x, y - r), (x + r * 0.8, y - r * 0.7), (x + r, y)]
    _poly(ctx, pts, _lit(FAR_ROCK, tod, 0.85), lw=1.6)
    _poly(ctx, [(x + side * r * 0.1, y - r * 0.95), (x + r * 0.8, y - r * 0.7), (x + r, y), (x + side * r * 0.2, y)],
          _lit(FAR_ROCK, tod, 1.25), outline=False)
    _poly(ctx, [(x - r * 0.75, y - r * 0.7), (x, y - r), (x + r * 0.5, y - r * 0.8), (x, y - r * 0.6), (x - r * 0.5, y - r * 0.5)],
          _lit(MOSS, tod, 1.0), outline=False)


def _log(ctx, x, y, L, tod, side):
    _ellipse(ctx, x, y, L * 0.58, 5, (0.04, 0.04, 0.03), a=0.38)
    col = _lit(LOG_COL, tod)
    _poly(ctx, [(x - L / 2, y - 12), (x + L / 2, y - 12), (x + L / 2, y), (x - L / 2, y)], col, lw=1.5)
    _poly(ctx, [(x - L / 2, y - 12), (x + L / 2, y - 12), (x + L / 2, y - 8), (x - L / 2, y - 8)],
          _lit(LOG_COL, tod, 1.4), outline=False)
    _c(ctx, OUTLINE, 0.6)
    ctx.set_line_width(1.0)
    for i in range(1, 5):
        xx = x - L / 2 + L * i / 5
        ctx.move_to(xx, y - 7)
        ctx.line_to(xx + 8, y - 6)
    ctx.stroke()
    ctx.arc(x + L / 2, y - 6, 6, 0, TAU)
    _c(ctx, _lit((0.66, 0.48, 0.28), tod))
    ctx.fill_preserve()
    ctx.set_line_width(1.4)
    _c(ctx, OUTLINE)
    ctx.stroke()
    _disc(ctx, x + L / 2, y - 6, 2.5, _lit((0.5, 0.35, 0.2), tod), outline=False)


def _fern(ctx, x, y, s, tod, side):
    _c(ctx, _lit(MOSS, tod, 1.1))
    for a in (-1.0, -0.5, 0.0, 0.5, 1.0):
        ctx.move_to(x, y)
        ctx.line_to(x + math.sin(a) * s * 1.2 - 3, y - math.cos(a) * s)
        ctx.line_to(x + math.sin(a) * s * 1.2 + 3, y - math.cos(a) * s)
        ctx.close_path()
    ctx.fill()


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
    # mây mưa xám phủ phía trên
    cloud = _lit((0.72, 0.74, 0.78), tod, 1.0)
    for bx, by, cw, sp in CLOUDS:
        cx = ((bx * W + t * sp * W * 0.012) % (W * 1.4)) - W * 0.2
        w = cw * W
        for dx, rx in ((-0.3, 0.35), (0.05, 0.45), (0.35, 0.3)):
            _ellipse(ctx, cx + dx * w, by * H, rx * w * 0.5, rx * w * 0.2, cloud, a=0.85)


def _far(ctx, W, H, t, tod, off):
    sxs, sys_ = W / REF_W, H / REF_H
    top = TOD[tod]["top"]
    ldir, side = _light(tod, W)
    pts, x = [], -12.0
    while x <= W + 12:
        pts.append((x, _ridge((x + off) / sxs, HARM_FAR, 300.0) * sys_))
        x += 24
    _poly(ctx, pts + [(W + 12, H * 0.75), (-12, H * 0.75)], _mix(_lit(FAR_ROCK, tod), top, 0.45), lw=1.5)
    for wx, w, h in CLIFFS:
        for b in _screen_copies(wx, off, sxs):
            if -200 < b < W + 200:
                _cliff(ctx, b, _ridge(wx, HARM_FAR, 300.0) * sys_ + 30 * sys_, w * sys_, h * sys_, tod, side)
    fc = _mix(FOL["pine"], top, 0.5)
    for wx, h, kind, v in TREES_FAR:
        for b in _screen_copies(wx, off, sxs):
            if -60 < b < W + 60:
                _tree(ctx, b, _ridge(wx, HARM_FAR, 300.0) * sys_ + 26 * sys_, h * sys_, kind, fc, tod, 0, 1,
                      lw=1.0, wid=3, long=False, tiers=3)
    mist = cairo.LinearGradient(0, H * 0.40, 0, H * 0.62)
    mist.add_color_stop_rgba(0, *top, 0.0)
    mist.add_color_stop_rgba(1, *top, 0.5)
    ctx.set_source(mist)
    ctx.rectangle(0, H * 0.40, W, H * 0.22)
    ctx.fill()


def _mid(ctx, W, H, t, tod, off, ldir, side):
    sxs, sys_ = W / REF_W, H / REF_H
    pts, x = [], -12.0
    while x <= W + 12:
        pts.append((x, _ridge((x + off) / sxs, HARM_MID, 480.0) * sys_))
        x += 20
    _poly(ctx, pts + [(W + 12, H), (-12, H)], _lit(MID_HILL, tod), lw=1.8)
    # vệt sáng ở sườn đồi phía nguồn sáng + sương chân đồi
    sh = cairo.LinearGradient(0, H * 0.55, 0, H * 0.9)
    sh.add_color_stop_rgba(0, *_lit((0.10, 0.18, 0.14), tod), 0.0)
    sh.add_color_stop_rgba(1, *_lit((0.10, 0.18, 0.14), tod), 0.45)
    ctx.set_source(sh)
    ctx.rectangle(0, H * 0.55, W, H * 0.35)
    ctx.fill()
    for wx, h, kind, v in TREES_MID:
        for b in _screen_copies(wx, off, sxs):
            if -120 < b < W + 120:
                _tree(ctx, b, _ridge(wx, HARM_MID, 480.0) * sys_ + 6 * sys_, h * sys_, kind, FOL[kind],
                      tod, ldir, side, lw=1.6)


def _near(ctx, W, H, t, tod, off, ldir, side):
    sxs, sys_ = W / REF_W, H / REF_H
    for wx, r, k in CANOPY:
        for b in _screen_copies(wx, off, sxs):
            if -150 < b < W + 150:
                rr = r * sxs * k
                _disc(ctx, b, -6 * sys_, rr, _lit(FOL["broad"], tod, 0.8))
                ctx.save()
                ctx.rectangle(b - rr, -20, rr * 2, 20 + rr)
                ctx.clip()
                _disc(ctx, b + side * rr * 0.25, -6 * sys_ + rr * 0.18, rr * 0.7, _lit(FOL["broad"], tod, 1.15),
                      outline=False)
                ctx.restore()
    gy = H * 0.90
    _poly(ctx, [(-10, gy), (W + 10, gy), (W + 10, H + 10), (-10, H + 10)], _lit(GRASS, tod, 0.9), lw=2.0)
    wave, x = [], -10.0
    while x <= W + 10:
        wave.append((x, gy + H * 0.012 * math.sin(TAU * (x / W * 2 - t * 0.35))))
        x += 32
    _poly(ctx, wave + [(W + 10, H + 10), (-10, H + 10)], _lit(WATER, tod, 1.0), lw=2.0)
    # ánh phản chiếu trời trên mặt nước ướt
    ctx.save()
    ctx.rectangle(0, gy + 4, W, H - gy)
    ctx.clip()
    _c(ctx, _mix(TOD[tod]["bot"], (1, 1, 1), 0.3), 0.18)
    ctx.set_line_width(2.0)
    for i in range(5):
        yy = gy + H * (0.025 + 0.02 * i)
        ctx.move_to(W * (0.1 + 0.17 * i), yy)
        ctx.line_to(W * (0.1 + 0.17 * i) + 50 * sxs, yy)
    ctx.stroke()
    ctx.restore()
    for wx, s in FERNS:
        for b in _screen_copies(wx, off, sxs):
            if -30 < b < W + 30:
                _fern(ctx, b, gy + 2, s * sys_, tod, side)
    for wx, sz in BOULDERS:
        for b in _screen_copies(wx, off, sxs):
            if -60 < b < W + 60:
                _boulder(ctx, b, gy + H * 0.035, sz * sys_, tod, side)
    for wx, L in LOGS:
        for b in _screen_copies(wx, off, sxs):
            if -150 < b < W + 150:
                _log(ctx, b, gy + H * 0.06, L * sxs, tod, side)
    for wx, hh, kind, v in TREES_NEAR:
        for b in _screen_copies(wx, off, sxs):
            if (-0.12 * W < b < 0.18 * W) or (0.82 * W < b < 1.12 * W):
                _tree(ctx, b, H * 1.03, hh * H, kind, FOL[kind], tod, ldir, side, lw=2.4, wid=H * 0.03)
    # gợn nước (một lần stroke)
    _c(ctx, (0.9, 0.95, 1.0), 0.4)
    ctx.set_line_width(1.0)
    for fx, fy, ph in RIPPLES:
        r = 3 + 7 * ((t * 0.7 + ph) % 1.0)
        cx, cy = fx * W, gy + H * (0.02 + 0.07 * fy)
        ctx.new_sub_path()
        ctx.save()
        ctx.translate(cx, cy)
        ctx.scale(2.2, 1.0)
        ctx.arc(0, 0, r, 0, TAU)
        ctx.restore()
    ctx.stroke()
    # mưa (một lần stroke)
    ctx.set_line_width(1.3)
    _c(ctx, (0.85, 0.90, 0.96), 0.6)
    for rx, ry, sp, ln in RAIN:
        y = (ry * H + t * sp * H * 0.9) % H
        x = rx * W + (y / H) * W * 0.08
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
