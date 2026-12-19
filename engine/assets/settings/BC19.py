# -*- coding: utf-8 -*-
"""BC19 – Ái Châu, trại luyện quân (settings, cắt giấy 2D bằng cairo).

Chỉ dùng math, random.Random(seed) cố định và ctx của pycairo. Không đọc file, không mạng.
Thị sai: far 5%, mid 25%, near 100% của cam_x (m) nhân PX_PER_M.
Lớp near chỉ đặt chi tiết ở hai mép (ngoài 14%–86% chiều rộng) để giữa màn trống cho nhân vật.
"""
import math
import random

META = {"id": "BC19", "ten": "Ái Châu – trại luyện quân", "layers": ["sky", "far", "mid", "near"]}

_RNG = random.Random(1085)
_SKY_RNG = random.Random(2024)
TAU = math.tau
OUTLINE = (0.10, 0.07, 0.05)
REF_H = 720.0
PX_PER_M = 48.0


def _hex(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


RED = _hex("#B71C1C")
GOLD = _hex("#FFC107")
ARMOR = _hex("#5D4037")

WOOD = (0.50, 0.34, 0.19)
WOOD_D = (0.33, 0.22, 0.12)
CANVAS = (0.87, 0.79, 0.60)
THATCH = (0.76, 0.63, 0.34)
EARTH = (0.80, 0.68, 0.46)
HILL = (0.40, 0.50, 0.44)
TREE = (0.20, 0.34, 0.23)
TRUNK = (0.36, 0.25, 0.15)
IRON = (0.74, 0.74, 0.77)

TOD = {
    "dawn":    dict(top=(0.34, 0.40, 0.60), bot=(0.98, 0.70, 0.52), sun=(1.0, 0.72, 0.42),
                    sx=0.10, sy=0.74, sh=1.6, amb=0.86, tint=(1.0, 0.90, 0.84), sa=0.30, lamp=0.0),
    "morning": dict(top=(0.42, 0.66, 0.88), bot=(0.80, 0.90, 0.96), sun=(1.0, 0.97, 0.86),
                    sx=0.22, sy=0.30, sh=0.9, amb=1.0, tint=(1.0, 1.0, 1.0), sa=0.36, lamp=0.0),
    "noon":    dict(top=(0.30, 0.58, 0.90), bot=(0.72, 0.87, 0.98), sun=(1.0, 1.0, 0.95),
                    sx=0.50, sy=0.08, sh=0.25, amb=1.05, tint=(1.0, 1.0, 0.98), sa=0.30, lamp=0.0),
    "dusk":    dict(top=(0.30, 0.22, 0.42), bot=(0.96, 0.52, 0.30), sun=(1.0, 0.58, 0.30),
                    sx=0.90, sy=0.70, sh=2.0, amb=0.80, tint=(1.0, 0.84, 0.74), sa=0.34, lamp=0.5),
    "night":   dict(top=(0.04, 0.05, 0.12), bot=(0.12, 0.14, 0.26), sun=(0.84, 0.88, 0.96),
                    sx=0.75, sy=0.20, sh=0.35, amb=0.42, tint=(0.80, 0.86, 1.0), sa=0.16, lamp=1.0),
}

P_FAR = 1400.0
P_MID = 1700.0
P_NEAR = 1000.0
FAR_TREES = [(_RNG.uniform(0, P_FAR), _RNG.uniform(0.7, 1.3), _RNG.uniform(12, 20)) for _ in range(46)]
MID_TENTS = [(_RNG.uniform(60, P_MID - 60), _RNG.uniform(0.9, 1.15), _RNG.random() < 0.5) for _ in range(10)]
MID_BARRACKS = [(_RNG.uniform(200, P_MID - 200), _RNG.uniform(0.95, 1.1)) for _ in range(3)]
MID_RACKS = [(_RNG.uniform(60, P_MID - 60),) for _ in range(4)]
MID_FLAGS = [(_RNG.uniform(60, P_MID - 60), _RNG.uniform(0.0, 1.0)) for _ in range(6)]
MID_TOWER = [(P_MID * 0.5,)]
MID_TREES = [(_RNG.uniform(30, P_MID - 30), _RNG.uniform(0.85, 1.25)) for _ in range(7)]
STAKE_X = [i * 30.0 for i in range(int(P_MID / 30))]
STAKE_H = [_RNG.uniform(0.9, 1.15) for _ in STAKE_X]
NEAR_DUMMY = [(_RNG.uniform(60, P_NEAR - 60),) for _ in range(3)]
NEAR_TARGET = [(_RNG.uniform(60, P_NEAR - 60),) for _ in range(2)]
NEAR_HAY = [(_RNG.uniform(60, P_NEAR - 60), _RNG.uniform(0.8, 1.2)) for _ in range(3)]
NEAR_STONE = [(_RNG.uniform(0, P_NEAR), _RNG.uniform(0.0, 1.0), _RNG.uniform(3, 7)) for _ in range(40)]
CLOUDS = [(_RNG.uniform(0, 1.0), _RNG.uniform(0.08, 0.30), _RNG.uniform(0.8, 1.3)) for _ in range(6)]
STARS = [(_SKY_RNG.random(), _SKY_RNG.random() * 0.45, _SKY_RNG.random()) for _ in range(24)]


# ---------------------------------------------------------------- tiện ích
def _clamp(v):
    return 0.0 if v < 0 else (1.0 if v > 1 else v)


def _mix(a, b, t):
    """Nội suy tuyến tính cho tuple bất kỳ số chiều (màu RGB hoặc điểm 2D)."""
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(len(a)))


def _shade(c, f):
    return tuple(_clamp(v * f) for v in c)


def _lit(env, c):
    return tuple(_clamp(c[i] * env["amb"] * env["tint"][i]) for i in range(3))


def _set(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _poly(ctx, pts, c, outline=True, lw=1.8, a=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _set(ctx, c, a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _set(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _line(ctx, p, q, w, c, outline=False):
    ctx.set_line_cap(1)
    if outline:
        ctx.set_line_width(w + 2.5)
        _set(ctx, OUTLINE)
        ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()
    ctx.set_line_width(w)
    _set(ctx, c)
    ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()


def _circle(ctx, x, y, r, c, a=1.0, outline=False):
    ctx.arc(x, y, r, 0, TAU)
    _set(ctx, c, a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(1.6)
        _set(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _env(W, H, t, cam_x, tod):
    p = dict(TOD.get(tod, TOD["morning"]))
    s = H / REF_H
    p.update(W=W, H=H, s=s, t=t, cam=cam_x, tod=tod)
    p["light_left"] = p["sx"] < 0.5
    p["sign"] = 2.0 * (0.5 - p["sx"])
    p["ppm"] = PX_PER_M * s
    p["off_far"] = cam_x * p["ppm"] * 0.05
    p["off_mid"] = cam_x * p["ppm"] * 0.25
    p["off_near"] = cam_x * p["ppm"] * 1.00
    p["base_far"] = 0.60 * H
    p["base_mid"] = 0.70 * H
    return p


def _tile(ctx, off, period, W, items, fn, env):
    o = off % period
    for k in range(-1, int(W // period) + 2):
        b = k * period - o
        for it in items:
            x = it[0] + b
            if -260 < x < W + 260:
                fn(ctx, env, x, it)


def _edge(env, x):
    return x < env["W"] * 0.14 or x > env["W"] * 0.86


def _shadow(ctx, env, x, base, h, w):
    """Bóng đổ phẳng trên mặt đất, hướng ngược nguồn sáng."""
    if env["sh"] <= 0 or env["sa"] <= 0:
        return
    dx = h * env["sh"] * env["sign"]
    dy = 5 * env["s"]
    pts = [(x - w / 2, base), (x + w / 2, base), (x + w / 2 + dx, base + dy), (x - w / 2 + dx, base + dy)]
    _poly(ctx, pts, (0.08, 0.05, 0.03), outline=False, a=env["sa"])


def _ground_shadow(ctx, env, x, base, w):
    s = env["s"]
    ctx.save()
    ctx.translate(x, base + 2 * s)
    ctx.scale(w / 2, 6 * s)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _set(ctx, (0.08, 0.05, 0.03), 0.28 * env["sa"] / 0.36)
    ctx.fill()


# ---------------------------------------------------------------- bầu trời
def _sky(ctx, env):
    W, H, s = env["W"], env["H"], env["s"]
    top, bot = env["top"], env["bot"]
    bands = 6
    for i in range(bands):
        ctx.rectangle(0, H * i / bands, W, H / bands + 1)
        _set(ctx, _mix(top, bot, i / (bands - 1)))
        ctx.fill()
    cloud_c = _mix(bot, (1, 1, 1), 0.55 if env["tod"] != "night" else 0.05)
    for cx0, cy, sc in CLOUDS:
        x = (cx0 * (W + 300) + env["t"] * 6 * s + env["off_far"] * 0.2) % (W + 300) - 150
        y = cy * H
        k = 40 * s * sc
        for dx, dy, r in ((0, 0, 1.0), (1.0, -0.4, 0.8), (-0.9, -0.2, 0.7), (1.9, 0.1, 0.6)):
            _circle(ctx, x + dx * k, y + dy * k, r * k, _lit(env, cloud_c), a=0.92)
    sx, sy = env["sx"] * W, env["sy"] * H
    sc = _lit(env, env["sun"])
    rr = 34 * s if env["tod"] != "night" else 22 * s
    for k, a in ((3.2, 0.08), (2.2, 0.14), (1.5, 0.22)):
        _circle(ctx, sx, sy, rr * k, sc, a=a)
    _circle(ctx, sx, sy, rr, sc, a=1.0, outline=True)
    if env["tod"] == "night":
        _circle(ctx, sx + rr * 0.35, sy - rr * 0.1, rr * 0.85, _shade(env["top"], 1.6), a=0.55)
        for fx, fy, fr in STARS:
            _circle(ctx, fx * W, fy * H, (0.8 + fr) * s, (0.95, 0.95, 1.0), a=0.6)


# ---------------------------------------------------------------- xa
def _far_hill_h(wx, s):
    u = wx / P_FAR * TAU
    return s * (70 * (0.6 + 0.4 * math.sin(u)) + 28 * math.sin(3 * u + 1.2) + 14 * math.sin(5 * u + 0.4))


def _far_tree(ctx, env, x, it):
    s = env["s"]
    r = it[2] * s
    base = env["base_far"] + 6 * s
    _circle(ctx, x, base - r * 0.6 * it[1], r, _lit(env, _shade(TREE, 0.9)), outline=True)


def _far(ctx, env):
    W, H, s = env["W"], env["H"], env["s"]
    base = env["base_far"]
    off = env["off_far"]
    haze = _mix(env["bot"], HILL, 0.55)
    step = 24 * s
    pts, ridge = [], []
    x = -40.0
    while x <= W + 40:
        h = _far_hill_h(x + off, s)
        pts.append((x, base - h))
        ridge.append((x, base - h + 10 * s))
        x += step
    _poly(ctx, pts + [(W + 40, H), (-40, H)], _lit(env, haze), outline=False)
    _poly(ctx, ridge + [(W + 40, base + 60 * s), (-40, base + 60 * s)],
          _lit(env, _shade(HILL, 0.9)), outline=False, a=0.85)
    _tile(ctx, off, P_FAR, W, FAR_TREES, _far_tree, env)
    for k, wx in enumerate((W * 0.18, W * 0.62, W * 0.88)):
        for j in range(4):
            ph = (env["t"] * 0.08 + j * 0.25 + k * 0.17) % 1.0
            yy = base - 40 * s - ph * 180 * s
            xx = wx + math.sin(ph * 6 + k) * 14 * s + ph * 12 * s
            _circle(ctx, xx, yy, (8 + 18 * ph) * s, _lit(env, (0.85, 0.85, 0.85)), a=0.45 * (1 - ph))


# ---------------------------------------------------------------- giữa
def _tree(ctx, env, x, it):
    """Cổ thụ: thân nâu, tán ba lớp tròn có viền, mảng tối đổ khối phía khuất nắng."""
    s = env["s"]
    sc = it[1]
    base = env["base_mid"] + 12 * s
    th = 110 * s * sc
    _line(ctx, (x, base), (x, base - th), 12 * s * sc, _lit(env, TRUNK), outline=True)
    cy = base - th
    lit_dx = -1 if env["light_left"] else 1
    for dx, dy, r in ((0, 0, 58), (-40, 12, 40), (40, 10, 42), (6, -30, 36)):
        cx, cyy, rr = x + dx * s * sc, cy + dy * s * sc, r * s * sc
        _circle(ctx, cx, cyy, rr, _lit(env, _shade(TREE, 1.0 + 0.08 * dy / 10)), outline=True)
        # mảng tối ở nửa khuất nắng
        _circle(ctx, cx - lit_dx * rr * 0.35, cyy + rr * 0.15, rr * 0.7, _lit(env, _shade(TREE, 0.7)), a=0.55)
    _ground_shadow(ctx, env, x, base, 150 * s * sc)
    _shadow(ctx, env, x, base, th * 0.6, 40 * s)


def _tent(ctx, env, x, it):
    """Lều: mái hai mặt, mặt khuất nắng tối; đỉnh và chân mái làm mốc cho dải đỏ-vàng."""
    s = env["s"]
    base = env["base_mid"] + 10 * s
    w = 120 * s * it[1]
    h = 80 * s * it[1]
    apex = (x, base - h)
    L, R = (x - w / 2, base), (x + w / 2, base)
    body = _lit(env, CANVAS)
    dark = _lit(env, _shade(CANVAS, 0.66))
    _poly(ctx, [apex, R, L], body)
    # mặt khuất: tam giác giữa đỉnh và chân khuất
    if env["light_left"]:
        _poly(ctx, [apex, (x, base), R], dark, outline=False)
        dsd = R
    else:
        _poly(ctx, [apex, L, (x, base)], dark, outline=False)
        dsd = L
    # cửa lều
    _poly(ctx, [(x - w * 0.12, base), (x, base - h * 0.45), (x + w * 0.12, base)],
          _lit(env, (0.18, 0.12, 0.08)), outline=False)
    # dải đỏ viền vàng bám sát hai cạnh mái
    a1, a2 = _mix(apex, L, 0.80), _mix(apex, R, 0.80)
    a3, a4 = _mix(apex, R, 0.72), _mix(apex, L, 0.72)
    _poly(ctx, [a1, a2, a3, a4], _lit(env, RED), lw=1.2)
    _line(ctx, a4, a3, 2, _lit(env, GOLD))
    _ground_shadow(ctx, env, x, base, w * 1.05)
    _shadow(ctx, env, x, base, h, w * 0.9)


def _barrack(ctx, env, x, it):
    s = env["s"]
    base = env["base_mid"] + 8 * s
    w = 170 * s * it[1]
    h = 70 * s * it[1]
    x0, x1 = x - w / 2, x + w / 2
    wall_top = base - h
    lit, dark = _lit(env, WOOD), _lit(env, WOOD_D)
    _poly(ctx, [(x0, base), (x1, base), (x1, wall_top), (x0, wall_top)], lit)
    if env["light_left"]:
        _poly(ctx, [(x, base), (x1, base), (x1, wall_top), (x, wall_top)], dark, outline=False)
    else:
        _poly(ctx, [(x0, base), (x, base), (x, wall_top), (x0, wall_top)], dark, outline=False)
    roof = [(x0 - 14 * s, wall_top + 2 * s), (x, wall_top - 46 * s), (x1 + 14 * s, wall_top + 2 * s)]
    _poly(ctx, roof, _lit(env, THATCH))
    _line(ctx, (x0 - 10 * s, wall_top + 6 * s), (x1 + 10 * s, wall_top + 6 * s), 3 * s, _lit(env, _shade(THATCH, 0.7)))
    # cửa
    _poly(ctx, [(x - 14 * s, base), (x + 14 * s, base), (x + 14 * s, base - 36 * s), (x - 14 * s, base - 36 * s)],
          _lit(env, (0.12, 0.08, 0.05)), outline=False)
    for k in (-0.4, 0.4):
        _line(ctx, (x + k * w, base), (x + k * w, wall_top), 2 * s, _lit(env, WOOD_D))
    if env["lamp"] > 0:
        _circle(ctx, x - 24 * s, base - 46 * s, 12 * s, (1.0, 0.8, 0.35), a=0.25 * env["lamp"])
        _circle(ctx, x - 24 * s, base - 46 * s, 4 * s, (1.0, 0.85, 0.4), a=0.9 * env["lamp"])
    _ground_shadow(ctx, env, x, base, w * 1.05)
    _shadow(ctx, env, x, base, h * 1.1, w)


def _tower(ctx, env, x, it):
    s = env["s"]
    base = env["base_mid"] + 4 * s
    hh = 230 * s
    w = 70 * s
    top = base - hh
    for dx in (-w / 2, w / 2):
        _line(ctx, (x + dx, base), (x + dx, top), 7 * s, _lit(env, WOOD), outline=True)
    _line(ctx, (x - w * 0.5, top + 80 * s), (x + w * 0.5, top + 80 * s), 4 * s, _lit(env, WOOD_D))
    _poly(ctx, [(x - w * 0.8, top + 20 * s), (x + w * 0.8, top + 20 * s),
                (x + w * 0.8, top + 34 * s), (x - w * 0.8, top + 34 * s)], _lit(env, WOOD))
    _line(ctx, (x - w * 0.8, top + 2 * s), (x - w * 0.8, top + 20 * s), 3 * s, _lit(env, WOOD_D))
    _line(ctx, (x + w * 0.8, top + 2 * s), (x + w * 0.8, top + 20 * s), 3 * s, _lit(env, WOOD_D))
    _poly(ctx, [(x - w * 1.1, top + 4 * s), (x, top - 40 * s), (x + w * 1.1, top + 4 * s)], _lit(env, THATCH))
    _flag(ctx, env, x, top - 40 * s, 110 * s, 0.1, 1.0)
    _ground_shadow(ctx, env, x, base, w * 1.4)
    _shadow(ctx, env, x, base, hh, w * 1.4)


def _rack(ctx, env, x, it):
    s = env["s"]
    base = env["base_mid"] + 14 * s
    w = 56 * s
    for k in range(4):
        xx = x - w / 2 + k * w / 3
        _line(ctx, (xx, base), (xx + 2 * s, base - 70 * s), 3 * s, _lit(env, WOOD), outline=True)
    _line(ctx, (x - w / 2, base - 58 * s), (x + w / 2, base - 58 * s), 3 * s, _lit(env, WOOD_D))
    for k in range(3):
        xx = x - w * 0.3 + k * w * 0.3
        _line(ctx, (xx, base - 58 * s), (xx + 8 * s, base - 118 * s), 2 * s, _lit(env, WOOD_D))
        _poly(ctx, [(xx + 8 * s, base - 118 * s), (xx + 5 * s, base - 110 * s), (xx + 11 * s, base - 110 * s)],
              _lit(env, IRON), lw=1.0)
    _ground_shadow(ctx, env, x, base, w * 1.1)


def _flag(ctx, env, x, top_y, pole_h, phase, sc):
    s = env["s"]
    w = 44 * s * sc
    fh = 26 * s * sc
    wave = math.sin(env["t"] * 3.0 + phase * TAU) * 5 * s
    _line(ctx, (x, top_y + pole_h), (x, top_y), 2.6 * s, _lit(env, WOOD_D), outline=True)
    pts = [(x, top_y + 2 * s), (x + w * 0.5, top_y + wave * 0.3), (x + w, top_y + 2 * s + wave),
           (x + w, top_y + fh + wave), (x + w * 0.5, top_y + fh - wave * 0.3), (x, top_y + fh)]
    _poly(ctx, pts, _lit(env, RED), lw=1.3)
    _line(ctx, (x + 2, top_y + fh - 3 * s), (x + w - 2, top_y + fh - 3 * s + wave), 2.2 * s, _lit(env, GOLD))


def _mid_flags(ctx, env, x, it):
    _flag(ctx, env, x, env["base_mid"] - 170 * env["s"], 170 * env["s"], it[1], 0.9)


def _stake(ctx, env, x, idx):
    s = env["s"]
    base = env["base_mid"] + 4 * s
    w = 22 * s
    hgt = 120 * s * STAKE_H[idx]
    lit, dark = _lit(env, WOOD), _lit(env, WOOD_D)
    pts = [(x - w / 2, base), (x + w / 2, base), (x + w / 2, base - hgt + 6 * s), (x, base - hgt), (x - w / 2, base - hgt + 6 * s)]
    _poly(ctx, pts, lit, lw=1.2)
    if env["light_left"]:
        _poly(ctx, [(x, base), (x + w / 2, base), (x + w / 2, base - hgt + 6 * s), (x, base - hgt)],
              dark, outline=False, a=0.7)


def _mid_palisade(ctx, env):
    W, s = env["W"], env["s"]
    off = env["off_mid"]
    o = off % P_MID
    for idx, x0 in enumerate(STAKE_X):
        for k in range(-1, int(W // P_MID) + 2):
            x = x0 + k * P_MID - o
            if -40 < x < W + 40:
                _stake(ctx, env, x, idx)
    _poly(ctx, [(0, env["base_mid"] + 4 * s), (W, env["base_mid"] + 4 * s), (W, env["H"]), (0, env["H"])],
          _lit(env, EARTH), outline=False)


def _mid(ctx, env):
    W, s = env["W"], env["s"]
    off = env["off_mid"]
    _mid_palisade(ctx, env)
    _tile(ctx, off, P_MID, W, MID_TREES, _tree, env)
    _tile(ctx, off, P_MID, W, MID_TENTS, _tent, env)
    _tile(ctx, off, P_MID, W, MID_BARRACKS, _barrack, env)
    _tile(ctx, off, P_MID, W, MID_TOWER, _tower, env)
    _tile(ctx, off, P_MID, W, MID_RACKS, _rack, env)
    _tile(ctx, off, P_MID, W, MID_FLAGS, _mid_flags, env)
    yb = env["base_mid"] + 60 * s
    for k in (0, 1):
        _line(ctx, (0, yb + k * 16 * s), (W, yb + k * 16 * s), 1.2 * s, _lit(env, _shade(EARTH, 0.82)))


# ---------------------------------------------------------------- gần
def _near_dummy(ctx, env, x, it):
    if not _edge(env, x):
        return
    s = env["s"]
    base = env["H"] * 0.90 + 6 * s
    hgt = 190 * s
    _ground_shadow(ctx, env, x, base, 60 * s)
    _line(ctx, (x, base), (x, base - hgt), 9 * s, _lit(env, WOOD), outline=True)
    _line(ctx, (x - 34 * s, base - hgt * 0.72), (x + 34 * s, base - hgt * 0.72), 7 * s, _lit(env, WOOD_D), outline=True)
    _circle(ctx, x, base - hgt * 0.92, 10 * s, _lit(env, THATCH), outline=True)
    # mắt và vai bù nhìn để đọc được hướng mặt
    _circle(ctx, x + 3 * s, base - hgt * 0.93, 1.3 * s, OUTLINE)
    _shadow(ctx, env, x, base, hgt, 14 * s)


def _near_target(ctx, env, x, it):
    if not _edge(env, x):
        return
    s = env["s"]
    base = env["H"] * 0.90 + 6 * s
    cy = base - 110 * s
    _line(ctx, (x - 14 * s, base), (x, cy), 6 * s, _lit(env, WOOD_D), outline=True)
    _line(ctx, (x + 14 * s, base), (x, cy), 6 * s, _lit(env, WOOD_D), outline=True)
    _ground_shadow(ctx, env, x, base, 50 * s)
    for r, c in ((34, RED), (24, GOLD), (14, RED), (6, GOLD)):
        _circle(ctx, x, cy, r * s, _lit(env, c), outline=True)


def _near_hay(ctx, env, x, it):
    if not _edge(env, x):
        return
    s = env["s"]
    base = env["H"] * 0.90 + 6 * s
    w = 56 * s * it[1]
    _ground_shadow(ctx, env, x, base, w * 1.2)
    _poly(ctx, [(x - w / 2, base), (x + w / 2, base), (x + w * 0.42, base - 30 * s), (x - w * 0.42, base - 30 * s)],
          _lit(env, THATCH))
    # mảng tối bên khuất nắng để bó rơm có khối
    dx0 = w * 0.25 if env["light_left"] else -w * 0.42
    _poly(ctx, [(x + dx0, base), (x + w * 0.42 if env["light_left"] else x - w * 0.25, base - 30 * s),
                (x + w * 0.42 if env["light_left"] else x - w * 0.25, base - 30 * s)],
          _lit(env, _shade(THATCH, 0.7)), outline=False, a=0.6)
    for k in range(3):
        yy = base - 10 * s - k * 9 * s
        _line(ctx, (x - w * 0.45, yy), (x + w * 0.45, yy - 2 * s), 1.2 * s, _lit(env, _shade(THATCH, 0.7)))


def _grass(ctx, env, x, y, sc, ph):
    s = env["s"]
    col = _lit(env, (0.42, 0.50, 0.26))
    sway = math.sin(env["t"] * 1.6 + ph * TAU) * 3 * s
    for dx, h in ((-5, 14), (0, 20), (5, 12)):
        _line(ctx, (x + dx * s * sc, y), (x + dx * s * sc + sway, y - h * s * sc), 2 * s, col)


def _near(ctx, env):
    W, H, s = env["W"], env["H"], env["s"]
    off = env["off_near"]
    y0 = H * 0.90
    _poly(ctx, [(0, y0), (W, y0), (W, H), (0, H)], _lit(env, _shade(EARTH, 0.85)), outline=False)
    _line(ctx, (0, y0), (W, y0), 2 * s, _lit(env, _shade(EARTH, 0.6)))
    for wx, ph, r in NEAR_STONE:
        sx = (wx - off) % P_NEAR
        for k in (-1, 0, 1):
            x = sx + k * P_NEAR
            if _edge(env, x) and -20 < x < W + 20:
                y = y0 + (H - y0) * (0.2 + 0.7 * ph)
                _circle(ctx, x, y, r * s * 0.8, _lit(env, _shade(EARTH, 0.7)), outline=True)
    _tile(ctx, off, P_NEAR, W, NEAR_DUMMY, _near_dummy, env)
    _tile(ctx, off, P_NEAR, W, NEAR_TARGET, _near_target, env)
    _tile(ctx, off, P_NEAR, W, NEAR_HAY, _near_hay, env)
    for k in range(0, int(W / (60 * s)) + 2):
        x = k * 60 * s
        if not _edge(env, x):
            continue
        _grass(ctx, env, x, y0 + 6 * s + (k % 3) * 4 * s, 1.0, k * 0.13)
    for k in range(0, int(W / (60 * s)) + 2):
        x = W - k * 60 * s
        if not _edge(env, x):
            continue
        _grass(ctx, env, x, y0 + 16 * s + (k % 2) * 3 * s, 1.1, k * 0.21 + 0.5)


# ---------------------------------------------------------------- điểm vào
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh trại Ái Châu. layer: sky | far | mid | near | all."""
    env = _env(W, H, t, cam_x, tod)
    layers = {"sky": _sky, "far": _far, "mid": _mid, "near": _near}
    order = ["sky", "far", "mid", "near"] if layer == "all" else ([layer] if layer in layers else [])
    ctx.save()
    try:
        for name in order:
            layers[name](ctx, env)
    finally:
        ctx.restore()
