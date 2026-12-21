# -*- coding: utf-8 -*-
"""Bối cảnh BC59 'Ninh Kiều' (P41): đồng ruộng, kênh nước, làng nhà tranh vách tre.
Phong cách cắt giấy 2D bằng cairo. Chỉ dùng math, random.Random(seed) cố định và cairo."""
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

META = {"id": "BC59", "ten": "Ninh Kiều", "layers": ["sky", "far", "mid", "near"]}

OUTLINE = (0.10, 0.07, 0.05)
TAU = math.tau
PX_PER_M = 12.0
PARALLAX = {"sky": 0.01, "far": 0.05, "mid": 0.25, "near": 1.0}
PERIOD = 2400.0
HORIZON = 0.44
MID_BASE = 0.64
GROUND_TOP = 0.90

BASE = {
    "field": (0.56, 0.64, 0.30), "field_d": (0.36, 0.44, 0.20),
    "water": (0.40, 0.56, 0.62), "leaf": (0.26, 0.54, 0.24), "leaf_d": (0.12, 0.34, 0.16),
    "trunk": (0.46, 0.33, 0.20), "wall": (0.82, 0.68, 0.46), "roof": (0.80, 0.68, 0.36),
    "roof_d": (0.50, 0.38, 0.20), "soil": (0.62, 0.50, 0.32), "path": (0.78, 0.66, 0.46),
    "door": (0.20, 0.12, 0.07), "bamboo": (0.58, 0.56, 0.26), "straw": (0.84, 0.72, 0.38),
    "boat": (0.44, 0.28, 0.16), "jar": (0.62, 0.34, 0.20),
}

TOD = {
    "dawn": dict(top=(0.42, 0.50, 0.70), bot=(0.98, 0.74, 0.55), haze=(0.96, 0.80, 0.66),
                 sun=(1.0, 0.78, 0.50), sun_xy=(0.12, 0.42), bright=0.78, tint=(0.9, 0.6, 0.5),
                 tint_a=0.12, shk=1.5, sha=0.38, stars=0.0),
    "morning": dict(top=(0.45, 0.70, 0.92), bot=(0.82, 0.92, 0.98), haze=(0.90, 0.94, 0.90),
                    sun=(1.0, 0.96, 0.78), sun_xy=(0.22, 0.22), bright=1.0, tint=(0.6, 0.8, 1.0),
                    tint_a=0.0, shk=0.9, sha=0.46, stars=0.0),
    "noon": dict(top=(0.30, 0.62, 0.92), bot=(0.75, 0.90, 1.0), haze=(0.85, 0.92, 0.95),
                 sun=(1.0, 1.0, 0.92), sun_xy=(0.50, 0.06), bright=1.05, tint=(1.0, 1.0, 1.0),
                 tint_a=0.0, shk=0.2, sha=0.48, stars=0.0),
    "dusk": dict(top=(0.30, 0.28, 0.50), bot=(0.96, 0.52, 0.32), haze=(0.98, 0.62, 0.40),
                 sun=(1.0, 0.55, 0.30), sun_xy=(0.86, 0.40), bright=0.72, tint=(0.7, 0.4, 0.5),
                 tint_a=0.18, shk=1.6, sha=0.40, stars=0.2),
    "night": dict(top=(0.04, 0.05, 0.14), bot=(0.14, 0.16, 0.30), haze=(0.18, 0.20, 0.32),
                  sun=(0.85, 0.88, 0.95), sun_xy=(0.78, 0.18), bright=0.35, tint=(0.4, 0.5, 0.9),
                  tint_a=0.35, shk=1.0, sha=0.22, stars=1.0),
}


def _mix(a, b, t):
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))


def _palette(tod):
    p = dict(TOD.get(tod, TOD["morning"]))
    sx, sy = p["sun_xy"]
    p["lx"] = max(-1.0, min(1.0, (sx - 0.5) * 2.0))
    p["sun_y"] = sy
    return p


def _col(pal, key, f=1.0):
    rgb = BASE[key] if isinstance(key, str) else key
    b = pal["bright"] * f
    a = pal["tint_a"]
    t = pal["tint"]
    return tuple(max(0.0, min(1.0, rgb[i] * b * (1 - a) + t[i] * a * b)) for i in range(3))


def _fill(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _poly(ctx, pts, rgb, a=1.0, outline=True, lw=1.6):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _fill(ctx, rgb, a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _fill(ctx, OUTLINE, a)
        ctx.stroke()
    else:
        ctx.fill()


def _disc(ctx, x, y, r, rgb, a=1.0, outline=True):
    ctx.arc(x, y, r, 0, TAU)
    _fill(ctx, rgb, a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(1.6)
        _fill(ctx, OUTLINE, a)
        ctx.stroke()
    else:
        ctx.fill()


def _seg(ctx, pts, rgb, w, outline=True):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    if outline:
        ctx.set_line_width(w + 3)
        _fill(ctx, OUTLINE)
        ctx.stroke_preserve()
        ctx.stroke()
    ctx.set_line_width(w)
    _fill(ctx, rgb)
    ctx.stroke()


def _inst(x, cam, layer, W, m=180):
    s = -cam * PX_PER_M * PARALLAX[layer]
    b = (x + s) % PERIOD
    return [v for v in (b - PERIOD, b, b + PERIOD) if -m < v < W + m]


def _shadow(ctx, pal, x, y, w, h, a=None):
    dx = -pal["lx"] * pal["shk"] * h * 0.5
    dy = 0.10 * h
    pts = [(x - w / 2, y), (x + w / 2, y), (x + w / 2 + dx, y + dy), (x - w / 2 + dx, y + dy)]
    _poly(ctx, pts, (0.05, 0.04, 0.03), a=pal["sha"] if a is None else a, outline=False)


_LAYOUT = None


def _layout():
    global _LAYOUT
    if _LAYOUT is None:
        r = random.Random(4141)
        L = {"clouds": [], "stars": [], "far_trees": [], "far_smoke": [], "dikes": [],
             "round": [], "palms": [], "areca": [], "houses": [], "clumps": [], "tufts": [],
             "ripples": [], "props": []}
        for _ in range(6):
            L["clouds"].append((r.uniform(0, PERIOD), r.uniform(0.08, 0.30), r.uniform(0.8, 1.4)))
        for _ in range(30):
            L["stars"].append((r.uniform(0, PERIOD), r.uniform(0.02, 0.36), r.uniform(0, TAU)))
        x = 0.0
        while x < PERIOD:
            L["far_trees"].append((x, r.uniform(16, 26), r.randint(3, 4), r.uniform(0, TAU)))
            x += r.uniform(100, 150)
        for _ in range(3):
            L["far_smoke"].append((r.uniform(0, PERIOD), r.uniform(0, 1)))
        for _ in range(8):
            L["dikes"].append((r.uniform(0, PERIOD), r.uniform(0.50, 0.62), r.uniform(120, 260)))
        for _ in range(7):
            L["ripples"].append((r.uniform(0, PERIOD), r.uniform(0.0, 1.0)))
        x = 60.0
        while x < PERIOD:
            kind = r.random()
            if kind < 0.45:
                w = r.uniform(150, 190)
                L["houses"].append((x, w, r.uniform(92, 116), r.random() < 0.6, r.uniform(0, TAU)))
                L["props"].append((x + w * 0.9, "fence", r.uniform(0, TAU)))
                L["props"].append((x - w * 0.62, "jar", r.uniform(0, TAU)))
                x += w + r.uniform(110, 180)
            elif kind < 0.75:
                L["round"].append((x, r.uniform(34, 52), r.uniform(0, TAU)))
                x += r.uniform(90, 150)
            else:
                L["palms"].append((x, r.uniform(200, 260), r.uniform(-30, 30), r.uniform(0, TAU)))
                x += r.uniform(120, 190)
        x = 30.0
        while x < PERIOD:
            L["areca"].append((x, r.uniform(160, 220), r.uniform(0, TAU)))
            x += r.uniform(260, 360)
        for _ in range(5):
            L["props"].append((r.uniform(0, PERIOD), "straw", r.uniform(0, TAU)))
        for _ in range(3):
            L["props"].append((r.uniform(0, PERIOD), "boat", r.uniform(0, TAU)))
        for _ in range(9):
            L["clumps"].append((r.uniform(0, PERIOD), r.choice(["banana", "reed"]), r.uniform(0.8, 1.2), r.uniform(0, TAU)))
        for _ in range(16):
            L["tufts"].append((r.uniform(0, PERIOD), r.uniform(1.0, 1.8)))
        _LAYOUT = L
    return _LAYOUT


def _sky(ctx, W, H, pal, t, cam):
    L = _layout()
    top_y = H * HORIZON + 2
    g = cairo.LinearGradient(0, 0, 0, top_y)
    g.add_color_stop_rgb(0, *pal["top"])
    g.add_color_stop_rgb(1, *pal["bot"])
    ctx.rectangle(0, 0, W, top_y)
    ctx.set_source(g)
    ctx.fill()
    if pal["stars"] > 0:
        for (x, yf, ph) in L["stars"]:
            for sx in _inst(x, cam, "sky", W, 10):
                a = pal["stars"] * (0.55 + 0.45 * math.sin(t * 2.0 + ph))
                _disc(ctx, sx, yf * H, 1.4, (1, 1, 0.95), a=a, outline=False)
    sx, sy = pal["sun_xy"][0] * W, pal["sun_y"] * H
    rg = cairo.RadialGradient(sx, sy, 0, sx, sy, 230)
    c = pal["sun"]
    rg.add_color_stop_rgba(0, c[0], c[1], c[2], 0.55)
    rg.add_color_stop_rgba(1, c[0], c[1], c[2], 0.0)
    ctx.arc(sx, sy, 230, 0, TAU)
    ctx.set_source(rg)
    ctx.fill()
    _disc(ctx, sx, sy, 34 if pal["stars"] == 0 else 28, c, outline=False)
    cloud_lit = _mix(pal["bot"], (1, 1, 1), 0.75)
    cloud_dk = _mix(pal["bot"], (0.7, 0.72, 0.78), 0.35)
    for (x, yf, s) in L["clouds"]:
        for cx in _inst(x, cam, "sky", W, 60):
            cy = yf * H
            _cumulus(ctx, cx, cy + 30 * s, 92 * s, cloud_lit, cloud_dk, a=0.93)


def _far(ctx, W, H, pal, t, cam):
    L = _layout()
    yh = H * HORIZON
    haze = pal["haze"]
    ctx.rectangle(0, yh, W, H * 0.12)
    _fill(ctx, _mix(haze, _col(pal, "field"), 0.35))
    ctx.fill()
    tree_c = _mix(haze, _col(pal, "leaf_d"), 0.55)
    tree_l = _mix(haze, _col(pal, "leaf"), 0.45)
    for (x, r, n, ph) in L["far_trees"]:
        for sx in _inst(x, cam, "far", W, 60):
            for k in range(n):
                dx = (k - (n - 1) / 2) * r * 0.9
                dy = -r * (0.4 + 0.25 * math.sin(ph + k))
                _disc(ctx, sx + dx, yh + 2 + dy, r * 0.8, tree_c, outline=False)
            _disc(ctx, sx - r * 0.25, yh + 2 - r * 0.6, r * 0.5, tree_l, a=0.8, outline=False)
    for (x, ph) in L["far_smoke"]:
        for sx in _inst(x, cam, "far", W, 40):
            k = (t * 12.0 + ph * 80.0) % 80.0
            _disc(ctx, sx + k * 0.3, yh - 30 - k, 6 + k * 0.15, (0.85, 0.85, 0.85),
                  a=0.30 * (1 - k / 80.0), outline=False)


def _house(ctx, pal, x, base, w, h, smoke, ph, t):
    lx = pal["lx"]
    sgn = pal["shade_sgn"]
    _shadow(ctx, pal, x, base, w * 1.05, h)
    wall_t = base - h * 0.55
    _poly(ctx, [(x - w / 2, wall_t), (x + w / 2, wall_t), (x + w / 2, base), (x - w / 2, base)],
          _col(pal, "wall"))
    d = w * 0.22 * sgn
    _poly(ctx, [(x + w / 2 * sgn, wall_t), (x + w / 2 * sgn + d, wall_t - 6),
                (x + w / 2 * sgn + d, base - 4), (x + w / 2 * sgn, base)], _col(pal, "wall", 0.62))
    n = int(w // 9)
    for i in range(1, n):
        xx = x - w / 2 + i * w / n
        _seg(ctx, [(xx, wall_t + 4), (xx, base - 3)], _col(pal, "wall", 0.72), 1.0, outline=False)
    for yy in (wall_t + 16, base - 14):
        _seg(ctx, [(x - w / 2, yy), (x + w / 2, yy)], _col(pal, "bamboo", 0.85), 2.0, outline=False)
    # bóng mái hắt lên vách
    _poly(ctx, [(x - w / 2, wall_t), (x + w / 2, wall_t), (x + w / 2, wall_t + 12), (x - w / 2, wall_t + 12)],
          (0.05, 0.04, 0.03), a=pal["sha"] * 0.8, outline=False)
    # cửa có khung, bậc thềm
    _poly(ctx, [(x - 16, base - 42), (x + 8, base - 42), (x + 8, base), (x - 16, base)], _col(pal, "bamboo", 0.8), lw=1.2)
    _poly(ctx, [(x - 13, base - 39), (x + 5, base - 39), (x + 5, base), (x - 13, base)], _col(pal, "door"), lw=1.0)
    _poly(ctx, [(x - 20, base), (x + 12, base), (x + 14, base + 5), (x - 22, base + 5)], _col(pal, "soil", 0.8), lw=1.2)
    # cửa sổ có cánh chống
    wx, wy = x + 22, wall_t + 16
    _poly(ctx, [(wx, wy), (wx + 20, wy), (wx + 20, wy + 16), (wx, wy + 16)], _col(pal, "door", 1.5), lw=1.2)
    _seg(ctx, [(wx + 10, wy), (wx + 10, wy + 16)], _col(pal, "bamboo", 0.8), 1.2, outline=False)
    _poly(ctx, [(wx - 2, wy - 2), (wx + 22, wy - 2), (wx + 24, wy - 14), (wx, wy - 12)], _col(pal, "straw", 0.85), lw=1.0)
    rx, ry = w / 2 + w * 0.14, h * 0.55
    ridge = (x - w * 0.02, wall_t - ry)
    left_lit = lx <= 0
    left_c = _col(pal, "roof") if left_lit else _col(pal, "roof_d")
    right_c = _col(pal, "roof_d") if left_lit else _col(pal, "roof")
    mx = x - rx * 0.1 + w * 0.02
    _poly(ctx, [(x - rx, wall_t + 4), ridge, (mx, wall_t + 4)], left_c)
    _poly(ctx, [ridge, (x + rx, wall_t + 4), (mx, wall_t + 4)], right_c)
    # diềm tranh răng cưa
    fr = _col(pal, "roof_d", 0.75)
    pts = [(x - rx, wall_t + 4)]
    m = 14
    for i in range(m):
        pts.append((x - rx + (i + 0.5) * 2 * rx / m, wall_t + 11))
        pts.append((x - rx + (i + 1) * 2 * rx / m, wall_t + 4))
    pts.append((x - rx, wall_t + 4))
    _poly(ctx, pts, fr, lw=1.0)
    for i in range(1, 6):
        yy = wall_t + 4 - ry * i / 6
        half = rx * (1 - i / 6)
        _seg(ctx, [(ridge[0] - half, yy), (ridge[0] + half, yy)], _col(pal, "roof_d", 0.9), 1.0, outline=False)
    _seg(ctx, [(ridge[0] - 5, ridge[1] + 1), (ridge[0] + 5, ridge[1] + 1)], _col(pal, "roof_d", 0.7), 3.0)
    if smoke:
        for k in range(3):
            tt = (t * 18.0 + ph * 50.0 + k * 22.0) % 66.0
            _disc(ctx, ridge[0] + 10 + tt * 0.25, ridge[1] - 4 - tt, 5 + tt * 0.12,
                  (0.92, 0.92, 0.90), a=0.55 * (1 - tt / 66.0), outline=False)


def _round_tree(ctx, pal, x, base, r, ph):
    lx = pal["lx"]
    _shadow(ctx, pal, x, base, r * 1.6, r * 2.0, a=pal["sha"] * 0.8)
    _seg(ctx, [(x, base), (x, base - r * 0.9)], _col(pal, "trunk"), max(3.0, r * 0.16))
    cx, cy = x, base - r * 1.6
    _disc(ctx, cx, cy, r, _col(pal, "leaf_d"))
    _disc(ctx, cx + lx * r * 0.3, cy - r * 0.15, r * 0.78, _col(pal, "leaf"))
    _disc(ctx, cx + lx * r * 0.5 - r * 0.1, cy - r * 0.35, r * 0.35, _col(pal, "leaf", 1.2), outline=False)


def _palm(ctx, pal, x, base, h, lean, ph, t, n, lenf, droop):
    sw = math.sin(t * 1.3 + ph) * 6.0
    top = (x + lean + sw, base - h)
    mid = (x + (lean + sw) * 0.4, base - h * 0.5)
    _shadow(ctx, pal, x, base, 40, h * 0.9, a=pal["sha"] * 0.8)
    tr = _col(pal, "trunk")
    _poly(ctx, [(x - 6, base), (mid[0] - 4, mid[1]), (top[0] - 3, top[1]), (top[0] + 3, top[1]),
                (mid[0] + 4, mid[1]), (x + 6, base)], tr, lw=1.6)
    side = -1 if pal["lx"] > 0 else 1
    _seg(ctx, [(x + side * 3, base - 4), (mid[0] + side * 2, mid[1]), (top[0] + side * 1.5, top[1] + 4)],
         _col(pal, "trunk", 0.7), 2.0, outline=False)
    for i in range(1, 9):
        f = i / 9.0
        px = x + (mid[0] - x) * f * 2 if f < 0.5 else mid[0] + (top[0] - mid[0]) * (f - 0.5) * 2
        py = base + (top[1] - base) * f
        _seg(ctx, [(px - 5 + 2 * f, py), (px + 5 - 2 * f, py + 1)], _col(pal, "trunk", 0.65), 1.0, outline=False)
    L = h * lenf
    for i in range(n):
        a = -math.pi / 2 + (i / max(1, n - 1) - 0.5) * 2.7 + 0.08 * math.sin(t * 2 + ph + i)
        dx, dy = math.cos(a), math.sin(a)
        tip = (top[0] + dx * L, top[1] + dy * L + droop * L * (0.5 + abs(dx) * 0.6))
        m = (top[0] + (tip[0] - top[0]) * 0.5, top[1] + (tip[1] - top[1]) * 0.5)
        nx, ny = -(tip[1] - top[1]), (tip[0] - top[0])
        ln = math.hypot(nx, ny) or 1.0
        wl = L * 0.13
        nx, ny = nx / ln * wl, ny / ln * wl
        lit = (dx * -pal["lx"]) > 0 or dy < -0.3
        col = _col(pal, "leaf") if lit else _col(pal, "leaf_d")
        _poly(ctx, [top, (m[0] + nx, m[1] + ny), tip, (m[0] - nx, m[1] - ny)], col, lw=1.2)
        _seg(ctx, [top, tip], _col(pal, "leaf_d", 0.7), 1.0, outline=False)
    for k in (-4, 3):
        _disc(ctx, top[0] + k, top[1] + 7, 4.5, _col(pal, "bamboo", 0.9))


def _prop(ctx, pal, kind, x, base, ph):
    if kind == "fence":
        _shadow(ctx, pal, x, base + 2, 70, 12, a=pal["sha"] * 0.6)
        for i in range(6):
            px = x - 30 + i * 12
            _seg(ctx, [(px, base), (px, base - 26)], _col(pal, "bamboo"), 2.2)
        _seg(ctx, [(x - 32, base - 18), (x + 40, base - 16)], _col(pal, "bamboo", 0.8), 2.0)
    elif kind == "straw":
        _shadow(ctx, pal, x, base + 2, 60, 14, a=pal["sha"] * 0.7)
        _poly(ctx, [(x - 30, base), (x - 22, base - 22), (x + 22, base - 22), (x + 30, base)], _col(pal, "straw"))
        for i in range(4):
            _seg(ctx, [(x - 18 + i * 12, base - 20), (x - 16 + i * 12, base - 5)], _col(pal, "straw", 0.75), 1.0, outline=False)
    elif kind == "jar":
        _shadow(ctx, pal, x, base + 2, 26, 12, a=pal["sha"] * 0.7)
        ctx.save()
        ctx.translate(x, base - 12)
        ctx.scale(0.8, 1.0)
        _disc(ctx, 0, 0, 12, _col(pal, "jar"))
        ctx.restore()
        _poly(ctx, [(x - 6, base - 22), (x + 6, base - 22), (x + 5, base - 27), (x - 5, base - 27)], _col(pal, "jar", 0.8), lw=1.2)
        _disc(ctx, x - pal["lx"] * 4 - 2, base - 15, 3, _col(pal, "jar", 1.3), outline=False)
    elif kind == "boat":
        bob = 1.5 * math.sin(TAU * ph)
        _poly(ctx, [(x - 36, base - 8 + bob), (x + 36, base - 8 + bob), (x + 26, base + 2 + bob), (x - 26, base + 2 + bob)],
              _col(pal, "boat"), lw=1.4)
        _seg(ctx, [(x - 6, base - 8 + bob), (x - 6, base - 34 + bob)], _col(pal, "boat", 0.8), 2.0)


def _mid(ctx, W, H, pal, t, cam):
    L = _layout()
    yh = H * HORIZON
    yb = H * MID_BASE
    gy = H * GROUND_TOP
    _rect = ctx.rectangle
    _rect(0, yh + 6, W, yb - yh)
    _fill(ctx, _col(pal, "field"))
    ctx.fill()
    y, gap = yh + 8, 5.0
    refl = _mix(pal["haze"], _col(pal, "water"), 0.6)
    while y < yb:
        _rect(0, y, W, gap * 0.35)
        _fill(ctx, refl, 0.35)
        ctx.fill()
        y += gap
        gap *= 1.12
    _rect(0, yb, W, gy - yb + 6)
    _fill(ctx, _col(pal, "field"))
    ctx.fill()
    _rect(0, yb + 4, W, 8)
    _fill(ctx, _col(pal, "soil", 0.9))
    ctx.fill()
    for (x, yf, ln) in L["dikes"]:
        for sx in _inst(x, cam, "mid", W, 260):
            yy = yf * H
            _seg(ctx, [(sx, yy), (sx + ln, yy + 3)], _col(pal, "field_d"), 4.0, outline=False)
    ky0, ky1 = H * 0.56, H * 0.60
    _rect(0, ky0, W, ky1 - ky0)
    _fill(ctx, _col(pal, "water"))
    ctx.fill()
    for (x, ph) in L["ripples"]:
        rx = (x - cam * PX_PER_M * PARALLAX["mid"] + t * 18.0 * (0.6 + ph)) % (PERIOD * 0.5)
        for k in range(3):
            rx2 = rx + k * PERIOD * 0.5
            if rx2 < W + 40:
                yy = ky0 + (ky1 - ky0) * (0.25 + 0.25 * k + 0.1 * ph)
                _seg(ctx, [(rx2 - 18, yy), (rx2 + 18, yy)], (0.95, 0.97, 1.0), 1.3, outline=False)
    for p in L["props"]:
        if p[1] == "boat":
            for sx in _inst(p[0], cam, "mid", W, 60):
                _prop(ctx, pal, "boat", sx, ky1 - 6, (p[2] + t * 0.2) % 1)
    for (x, r, ph) in L["round"]:
        for sx in _inst(x, cam, "mid", W, 70):
            _round_tree(ctx, pal, sx, yb + 10, r, ph)
    for (x, w, h, smoke, ph) in L["houses"]:
        for sx in _inst(x, cam, "mid", W, w):
            _house(ctx, pal, sx, yb + 14, w, h, smoke, ph, t)
    for (x, kind, ph) in L["props"]:
        if kind != "boat":
            for sx in _inst(x, cam, "mid", W, 80):
                _prop(ctx, pal, kind, sx, yb + 22, ph)
    for (x, h, ph) in L["areca"]:
        for sx in _inst(x, cam, "mid", W, 120):
            _palm(ctx, pal, sx, yb + 18, h, 6, ph, t, 6, 0.36, 0.10)
    for (x, h, lean, ph) in L["palms"]:
        for sx in _inst(x, cam, "mid", W, 140):
            _palm(ctx, pal, sx, yb + 20, h, lean, ph, t, 7, 0.48, 0.30)


def _banana(ctx, pal, x, base, s, ph, t):
    for i in range(5):
        a = -math.pi / 2 + (i - 2) * 0.42 + 0.06 * math.sin(t * 1.6 + ph + i)
        L = 150 * s
        tip = (x + math.cos(a) * L, base + math.sin(a) * L * 0.9)
        m = (x + math.cos(a) * L * 0.5, base + math.sin(a) * L * 0.45)
        nx, ny = -(math.sin(a)) * L * 0.16, math.cos(a) * L * 0.16
        col = _col(pal, "leaf") if i % 2 == 0 else _col(pal, "leaf_d")
        _poly(ctx, [(x, base), (m[0] + nx, m[1] + ny), tip, (m[0] - nx, m[1] - ny)], col, lw=2.0)
        _seg(ctx, [(x, base), tip], _col(pal, "leaf_d", 0.6), 1.0, outline=False)


def _reed(ctx, pal, x, base, s, ph, t):
    for i in range(7):
        h = (120 + 40 * math.sin(ph + i)) * s
        bx = x + (i - 3) * 9
        sw = math.sin(t * 1.5 + ph + i * 0.7) * 5
        _seg(ctx, [(bx, base), (bx + sw, base - h)], _col(pal, "leaf", 1.1), 3.0)


def _near(ctx, W, H, pal, t, cam):
    L = _layout()
    gy = H * GROUND_TOP
    ctx.rectangle(0, gy - 4, W, H - gy + 4)
    _fill(ctx, _col(pal, "field_d"))
    ctx.fill()
    _poly(ctx, [(W * 0.30, gy), (W * 0.70, gy), (W * 0.98, H), (W * 0.02, H)], _col(pal, "path"), lw=2.0)
    for fx in (0.42, 0.58):
        _seg(ctx, [(W * (0.5 + (fx - 0.5) * 0.5), gy + 4), (W * (0.5 + (fx - 0.5) * 2.4), H - 3)],
             _col(pal, "soil", 0.8), 2.0, outline=False)
    g = cairo.LinearGradient(0, gy, 0, H)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.0)
    g.add_color_stop_rgba(1, 0.03, 0.03, 0.02, 0.28)
    ctx.rectangle(0, gy, W, H - gy)
    ctx.set_source(g)
    ctx.fill()
    for (x, s) in L["tufts"]:
        for sx in _inst(x, cam, "near", W, 20):
            if W * 0.16 < sx < W * 0.84:
                _shadow(ctx, pal, sx, gy + 8, 22 * s, 10)
            _poly(ctx, [(sx - 7 * s, gy + 6), (sx, gy - 13 * s), (sx + 7 * s, gy + 6)],
                  _col(pal, "leaf_d"), lw=1.0)
    for (x, kind, s, ph) in L["clumps"]:
        for sx in _inst(x, cam, "near", W, 120):
            if W * 0.16 < sx < W * 0.84:
                continue
            base = gy + 12
            if kind == "banana":
                _banana(ctx, pal, sx, base, s, ph, t)
            else:
                _reed(ctx, pal, sx, base, s, ph, t)


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh Ninh Kiều. layer: sky|far|mid|near|all; cam_x tính bằng m; tod: dawn|morning|noon|dusk|night."""
    pal = _palette(tod)
    pal["shade_sgn"] = 1.0 if pal["lx"] < 0 else -1.0
    funcs = {"sky": _sky, "far": _far, "mid": _mid, "near": _near}
    names = META["layers"] if layer == "all" else [layer]
    for name in names:
        fn = funcs.get(name)
        if fn is None:
            continue
        ctx.save()
        fn(ctx, W, H, pal, t, cam_x)
        ctx.restore()
