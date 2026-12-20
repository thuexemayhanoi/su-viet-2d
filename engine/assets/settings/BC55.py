# -*- coding: utf-8 -*-
"""BC55 - Núi Chí Linh: đèo núi rừng hiểm, sương mù. Cắt giấy 2D bằng cairo.

Khung W x H pixel. Lớp: sky, far (thị sai 5%), mid (25%), near (100%).
Lớp near có hai vách đá khung hai bên; giữa khoảng 40-90% chiều cao để trống cho nhân vật.
Không đọc file, không mạng, không random toàn cục: mọi ngẫu nhiên dùng random.Random(SEED)."""
import math
import random

import cairo

from engine.rig import _poly, hex2rgb, shade, mix

META = {"id": "BC55", "ten": "Núi Chí Linh", "layers": ["sky", "far", "mid", "near"]}

TAU = math.tau
SEED = 55
PER = 2400.0
PX_PER_M = 40.0
PARA = {"far": 0.05, "mid": 0.25, "near": 1.0}

TOD = {
    "dawn":    dict(top=(0.30, 0.36, 0.52), bot=(0.98, 0.72, 0.52), sun=(1.0, 0.72, 0.45),
                    sx=0.12, sy=0.44, sh=1.8, tint=(1.0, 0.6, 0.4), ta=0.22, fog=0.50, moon=False),
    "morning": dict(top=(0.52, 0.70, 0.88), bot=(0.88, 0.92, 0.92), sun=(1.0, 0.96, 0.82),
                    sx=0.22, sy=0.16, sh=1.0, tint=(1.0, 0.9, 0.7), ta=0.08, fog=0.45, moon=False),
    "noon":    dict(top=(0.42, 0.66, 0.90), bot=(0.82, 0.90, 0.96), sun=(1.0, 1.0, 0.92),
                    sx=0.50, sy=0.05, sh=0.35, tint=(1.0, 1.0, 1.0), ta=0.0, fog=0.30, moon=False),
    "dusk":    dict(top=(0.28, 0.22, 0.42), bot=(0.96, 0.52, 0.34), sun=(1.0, 0.55, 0.25),
                    sx=0.86, sy=0.40, sh=1.9, tint=(1.0, 0.5, 0.3), ta=0.25, fog=0.50, moon=False),
    "night":   dict(top=(0.03, 0.05, 0.12), bot=(0.10, 0.13, 0.22), sun=(0.80, 0.85, 0.95),
                    sx=0.70, sy=0.18, sh=0.5, tint=(0.25, 0.32, 0.50), ta=0.55, fog=0.38, moon=True),
}

FAR_ROCK = (0.46, 0.54, 0.60)
MID_ROCK = (0.27, 0.40, 0.34)
NEAR_ROCK = (0.36, 0.33, 0.29)
NEAR_DK = (0.22, 0.19, 0.17)
PINE = (0.16, 0.30, 0.22)
EARTH = (0.56, 0.45, 0.32)
EARTH_DK = (0.40, 0.31, 0.22)
GRASS = (0.30, 0.42, 0.20)
WOOD = (0.38, 0.27, 0.17)


def _gen():
    rng = random.Random(SEED)
    far = [(rng.uniform(0, PER), rng.uniform(0.26, 0.42), rng.uniform(170, 300)) for _ in range(12)]
    mid = [(rng.uniform(0, PER), rng.uniform(0.42, 0.56), rng.uniform(220, 380)) for _ in range(10)]
    trees = [(rng.uniform(0, PER), rng.uniform(0.80, 0.86), rng.uniform(0.05, 0.09),
              rng.uniform(0.85, 1.05)) for _ in range(34)]
    stars = [(rng.random(), rng.uniform(0.0, 0.45), rng.uniform(0.6, 1.6), rng.random()) for _ in range(40)]
    rocks = [(rng.uniform(0, PER), rng.uniform(0.92, 0.985), rng.uniform(0.012, 0.03),
              [rng.uniform(0.75, 1.1) for _ in range(5)]) for _ in range(14)]
    tufts = [(rng.uniform(0, PER), rng.uniform(0.925, 0.99), rng.uniform(0.018, 0.035)) for _ in range(16)]
    return dict(far=far, mid=mid, trees=sorted(trees, key=lambda r: r[1]), stars=stars, rocks=rocks, tufts=tufts)


_ST = _gen()


def _wrap(x, off, m, W):
    xs = (x - off) % PER
    out = []
    for k in (-1, 0, 1):
        v = xs + k * PER
        if -m < v < W + m:
            out.append(v)
    return out


def _env(tod):
    T = TOD.get(tod, TOD["morning"])
    side = -1 if T["sx"] < 0.5 else 1
    aer_c = mix(T["top"], T["bot"], 0.5)

    def col(c, aer=0.0):
        c2 = mix(c, T["tint"], T["ta"])
        if aer:
            c2 = mix(c2, aer_c, aer)
        return c2
    return T, side, col


def _rgba(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _pfill(ctx, pts, rgb, a=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _rgba(ctx, rgb, a)
    ctx.fill()


def _rect(ctx, x0, y0, x1, y1, rgb, a=1.0):
    _rgba(ctx, rgb, a)
    ctx.rectangle(x0, y0, x1 - x0, y1 - y0)
    ctx.fill()


def _mist(ctx, W, H, y, amt, rgb, off, phase):
    """Sương: dải mờ bằng polygon phẳng, trôi ngang; gộp một lần fill."""
    if amt <= 0.01:
        return
    for i in range(3):
        x = (i * 0.36 * W + phase * 0.5 * W - off * 0.5) % (1.3 * W) - 0.15 * W
        yy = y + H * 0.02 * math.sin(i * 1.7 + phase * TAU)
        hw, hh = 0.28 * W, 0.04 * H
        a = amt * (0.40 + 0.25 * (i % 2))
        _pfill(ctx, [(x - hw, yy), (x - hw * 0.4, yy - hh), (x + hw * 0.4, yy - hh),
                     (x + hw, yy), (x + hw * 0.4, yy + hh), (x - hw * 0.4, yy + hh)], rgb, a)


def _sky(ctx, W, H, T, t, tod):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0.0, *T["top"])
    g.add_color_stop_rgb(0.7, *mix(T["top"], T["bot"], 0.6))
    g.add_color_stop_rgb(1.0, *T["bot"])
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()
    sx, sy = T["sx"] * W, T["sy"] * H
    R = 0.38 * W
    glow = cairo.RadialGradient(sx, sy, 0, sx, sy, R)
    glow.add_color_stop_rgba(0, T["sun"][0], T["sun"][1], T["sun"][2], 0.7 if not T.get("moon") else 0.3)
    glow.add_color_stop_rgba(1, T["sun"][0], T["sun"][1], T["sun"][2], 0.0)
    ctx.set_source(glow)
    ctx.rectangle(max(0, sx - R), max(0, sy - R), min(W, 2 * R), min(H, 2 * R))
    ctx.fill()
    if T.get("moon"):
        _rgba(ctx, (0.95, 0.95, 1.0), 0.65)
        for xf, yf, r, ph in _ST["stars"]:
            ctx.rectangle(xf * W, yf * H, r * 1.6, r * 1.6)
        ctx.fill()
    _rgba(ctx, T["sun"])
    ctx.arc(sx, sy, 0.035 * W if not T.get("moon") else 0.025 * W, 0, TAU)
    ctx.fill()


def _mtn(ctx, x, base, py, hw, lit, dk, side):
    apex = (x, py)
    L = (x - hw, base)
    R = (x + hw, base)
    shl = (x - hw * 0.45, py + 0.38 * (base - py))
    shr = (x + hw * 0.50, py + 0.30 * (base - py))
    _pfill(ctx, [L, shl, apex, shr, R], lit)
    if side < 0:
        _pfill(ctx, [apex, shr, R, (x + hw * 0.05, base)], dk)
    else:
        _pfill(ctx, [apex, shl, L, (x - hw * 0.05, base)], dk)
    ctx.set_line_width(1.2)
    _rgba(ctx, mix(lit, (1, 1, 1), 0.25), 0.7)
    ctx.move_to(*apex)
    ctx.line_to(*shl if side > 0 else shr)
    ctx.stroke()


def _pines(ctx, items, lit, dk, side):
    """Thông ba tầng; gộp theo màu: sáng, tối, thân -> 3 lần fill cho cả nhóm."""
    for part in (0, 1):
        for x, y, s in items:
            for k in range(3):
                yt = y - s * (0.28 + 0.27 * k)
                ht = s * 0.52
                half = s * 0.24 * (1.0 + 0.35 * (2 - k))
                if part == 0:
                    ctx.move_to(x, yt - ht); ctx.line_to(x - half, yt); ctx.line_to(x + half, yt); ctx.close_path()
                elif side < 0:
                    ctx.move_to(x, yt - ht); ctx.line_to(x + half, yt); ctx.line_to(x, yt); ctx.close_path()
                else:
                    ctx.move_to(x, yt - ht); ctx.line_to(x - half, yt); ctx.line_to(x, yt); ctx.close_path()
        _rgba(ctx, lit if part == 0 else dk)
        ctx.fill()
    for x, y, s in items:
        ctx.rectangle(x - s * 0.03, y - s * 0.12, s * 0.06, s * 0.12)
    _rgba(ctx, dk, 0.9)
    ctx.fill()


def _far(ctx, W, H, off, T, side, col, t):
    base = 0.66 * H
    lit = col(FAR_ROCK, 0.45)
    dk = shade(lit, 0.78)
    for x, pf, hw in _ST["far"]:
        for xx in _wrap(x, off * PARA["far"], hw * 1.3, W):
            _mtn(ctx, xx, base, pf * H, hw, lit, dk, side)
    _mist(ctx, W, H, 0.60 * H, T["fog"] * 0.7, col((0.85, 0.88, 0.90)),
          off * PARA["far"], (t * 0.02) % 1.0)


def _mid(ctx, W, H, off, T, side, col, t):
    base = 0.84 * H
    lit = col(MID_ROCK, 0.18)
    dk = shade(lit, 0.70)
    _rect(ctx, 0, 0.70 * H, W, 0.93 * H, shade(col(PINE, 0.1), 0.85))
    for x, pf, hw in _ST["mid"]:
        for xx in _wrap(x, off * PARA["mid"], hw * 1.3, W):
            _mtn(ctx, xx, base, pf * H, hw, lit, dk, side)
    tl = col(PINE, 0.10)
    td = shade(tl, 0.65)
    items = []
    for x, yf, sf, tone in _ST["trees"]:
        for xx in _wrap(x, off * PARA["mid"], 60, W):
            items.append((xx, yf * H, sf * H * tone))
    half = len(items) // 2
    _pines(ctx, items[:half], shade(tl, 0.9), shade(td, 0.9), side)   # hàng sau, tối hơn
    _pines(ctx, items[half:], tl, td, side)
    _mist(ctx, W, H, 0.76 * H, T["fog"] * 0.85, col((0.88, 0.90, 0.90)), off * PARA["mid"], (t * 0.035 + 0.5) % 1.0)


def _cliff(ctx, W, H, pts, lit, dk, inner_lit):
    P = [(x * W, y * H) for x, y in pts]
    _pfill(ctx, P, dk)
    inner = [(x * W, y * H) for x, y in pts[:len(pts) // 2 + 1]]
    _pfill(ctx, inner, lit if inner_lit else shade(dk, 0.85))
    edge = [(x * W, y * H) for x, y in pts[1:len(pts) // 2 + 1]]
    ctx.set_line_width(2.5)
    _rgba(ctx, mix(lit, (1, 1, 1), 0.3), 0.8 if inner_lit else 0.2)
    ctx.move_to(*edge[0])
    for p in edge[1:]:
        ctx.line_to(*p)
    ctx.stroke()
    ctx.set_line_width(2)
    _rgba(ctx, NEAR_DK, 0.9)
    for (x0, y0), (x1, y1) in (((0.06, 0.18), (0.13, 0.30)), ((0.05, 0.52), (0.11, 0.60)),
                               ((0.04, 0.76), (0.10, 0.80))):
        ctx.move_to(x0 * W, y0 * H)
        ctx.line_to(x1 * W, y1 * H)
    ctx.stroke()


def _ledge(ctx, x0, x1, y, th, lit, dk, grass):
    """Gờ đá nhô ra có thảm cỏ để cây đứng vững."""
    _pfill(ctx, [(x0, y), (x1, y), (x1 - th * 0.6, y + th * 1.6), (x0 + th * 0.8, y + th * 1.3)], dk)
    _pfill(ctx, [(x0, y), (x1, y), (x1 - th * 0.3, y + th * 0.5), (x0 + th * 0.3, y + th * 0.5)], grass)


def _rock(ctx, cx, cy, r, jit, base, side):
    _rect(ctx, cx - r * 1.1, cy + r * 0.2, cx + r * 1.2, cy + r * 0.45, NEAR_DK, 0.35)
    pts = []
    for i in range(5):
        a = math.pi + math.pi * i / 4.0
        pts.append((cx + 1.6 * r * jit[i] * math.cos(a), cy + r * jit[i] * math.sin(a)))
    _pfill(ctx, pts, shade(base, 0.7))
    lit_pts = [(cx - 1.2 * r, cy), (cx - 0.1 * r, cy - 1.0 * r), (cx + 0.6 * r, cy - 0.2 * r)]
    if side < 0:
        lit_pts = [(cx + 1.2 * r, cy), (cx + 0.1 * r, cy - 1.0 * r), (cx - 0.6 * r, cy - 0.2 * r)]
    _pfill(ctx, lit_pts, mix(base, (1, 1, 1), 0.18), 0.9)


def _tuft(ctx, x, y, s, lit, dk, side):
    """Bụi cỏ/dương xỉ: năm lá nhọn, một nửa tối."""
    for i, a in enumerate((-0.9, -0.45, 0.0, 0.45, 0.9)):
        tx, ty = x + math.sin(a) * s * 1.1, y - math.cos(a) * s * (1.0 - 0.15 * abs(a))
        ctx.move_to(x - s * 0.12, y); ctx.line_to(tx, ty); ctx.line_to(x + s * 0.12, y); ctx.close_path()
        _rgba(ctx, lit if (a * side) <= 0.1 else dk)
        ctx.fill()


def _near(ctx, W, H, off, T, side, col, t):
    lit = col(NEAR_ROCK)
    dk = shade(lit, 0.62)
    _rect(ctx, 0, 0.90 * H, W, H, shade(col(EARTH), 0.85))
    _pfill(ctx, [(0.22 * W, 0.90 * H), (0.78 * W, 0.90 * H), (W, H), (0, H)], col(EARTH))
    _rect(ctx, 0, 0.90 * H, W, 0.915 * H, col(EARTH_DK), 0.9)
    _pfill(ctx, [(0.45 * W, 0.92 * H), (0.55 * W, 0.92 * H), (0.62 * W, H), (0.38 * W, H)], EARTH_DK, 0.5)
    dx = -side * T["sh"] * 0.10 * W
    night = T.get("moon")
    if not night:
        _pfill(ctx, [(0, 0.90 * H), (0.20 * W, 0.90 * H), (0.20 * W + dx, H), (dx, H)], NEAR_DK, 0.35)
        _pfill(ctx, [(W, 0.90 * H), (0.80 * W, 0.90 * H), (0.80 * W + dx, H), (W + dx, H)], NEAR_DK, 0.35)
        # tia nắng xuyên khe núi (từ nguồn sáng xuống lối đi)
        sx, sy = T["sx"] * W, T["sy"] * H
        for k, (gx, gw) in enumerate(((0.36, 0.05), (0.48, 0.07), (0.62, 0.04))):
            tx = gx * W
            _pfill(ctx, [(sx - 6, sy), (sx + 8, sy), (tx + gw * W + dx * 0.4, 0.90 * H), (tx + dx * 0.4, 0.90 * H)],
                   T["sun"], 0.07 if T["sh"] < 1.5 else 0.10)
    # đạo cụ trên lối: khúc gỗ đổ
    lx = (0.30 * W - off) % (1.2 * W) - 0.1 * W
    ly = 0.955 * H
    _pfill(ctx, [(lx, ly), (lx + 0.09 * W, ly - 0.012 * H), (lx + 0.09 * W, ly + 0.018 * H), (lx, ly + 0.02 * H)],
           shade(col(WOOD), 0.9))
    _pfill(ctx, [(lx, ly), (lx + 0.09 * W, ly - 0.012 * H), (lx + 0.09 * W, ly), (lx, ly + 0.006 * H)],
           mix(col(WOOD), (1, 1, 1), 0.15))
    tr = col(NEAR_ROCK, 0.0)
    for x, yf, rf, jit in _ST["rocks"]:
        for xx in _wrap(x, off * PARA["near"], 0.05 * W, W):
            _rock(ctx, xx, yf * H, rf * H, jit, tr, side)
    gl, gd = col(GRASS), shade(col(GRASS), 0.6)
    for x, yf, sf in _ST["tufts"]:
        for xx in _wrap(x, off * PARA["near"], 0.05 * W, W):
            _tuft(ctx, xx, yf * H, sf * H, gl, gd, side)
    cl = [(0, 0), (0.17, 0), (0.23, 0.22), (0.26, 0.50), (0.21, 0.70), (0.25, 0.90), (0, 0.90)]
    _cliff(ctx, W, H, cl, lit, dk, side > 0)
    _cliff(ctx, W, H, [(1 - x, y) for x, y in cl], lit, dk, side < 0)
    # thông trên gờ đá (đứng trên đất, không lơ lửng)
    lit_p = shade(col(PINE), 1.1)
    dk_p = shade(col(PINE), 0.6)
    _ledge(ctx, 0.05 * W, 0.20 * W, 0.345 * H, 0.03 * H, lit, dk, gl)
    _ledge(ctx, 0.82 * W, 0.96 * W, 0.305 * H, 0.03 * H, lit, dk, gl)
    _pines(ctx, [(0.12 * W, 0.348 * H, 0.18 * H), (0.90 * W, 0.308 * H, 0.16 * H)], lit_p, dk_p, side)
    _tuft(ctx, 0.17 * W, 0.347 * H, 0.025 * H, gl, gd, side)
    _tuft(ctx, 0.85 * W, 0.307 * H, 0.025 * H, gl, gd, side)


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh Núi Chí Linh.
    layer: sky | far | mid | near | all ; cam_x: độ lệch máy (m) -> thị sai far 5%, mid 25%, near 100%.
    tod: dawn | morning | noon | dusk | night."""
    T, side, col = _env(tod)
    off = cam_x * PX_PER_M
    layers = ("sky", "far", "mid", "near") if layer == "all" else (layer,)
    ctx.save()
    for L in layers:
        if L == "sky":
            _sky(ctx, W, H, T, t, tod)
        elif L == "far":
            _far(ctx, W, H, off, T, side, col, t)
        elif L == "mid":
            _mid(ctx, W, H, off, T, side, col, t)
        elif L == "near":
            _near(ctx, W, H, off, T, side, col, t)
    ctx.restore()
