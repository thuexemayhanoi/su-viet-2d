# -*- coding: utf-8 -*-
"""BC37 – Bến Thiên Mạc (sông, buổi chiều). Bối cảnh cắt giấy 2D ba lớp + trời, vẽ bằng cairo.

Quy ước: khung W x H pixel, gốc (0,0) góc trên trái. Kích thước dọc tỉ lệ theo H/720.
Thị sai: far 5 %, mid 25 %, near 100 % của cam_x * PX_PER_M.
Không đọc file, không mạng, không random toàn cục: mọi ngẫu nhiên đi qua Random(37).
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

META = {"id": "BC37", "ten": "Bến Thiên Mạc", "layers": ["sky", "far", "mid", "near"]}

PX_PER_M = 24.0
PAR = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}
OUT = (0.10, 0.07, 0.05)
TAU = math.tau
RED = "#B71C1C"
WOOD = "#7A5230"
BROWN = "#5D4037"

_RNG = random.Random(37)
FAR_TREES = [(_RNG.random(), 0.8 + 0.5 * _RNG.random()) for _ in range(10)]
FAR_HOUSES = [(_RNG.random(), 0.8 + 0.4 * _RNG.random()) for _ in range(7)]
NEAR_STONES = [_RNG.random() for _ in range(10)]
STARS = [(_RNG.random(), _RNG.random() * 0.45, 0.5 + _RNG.random()) for _ in range(50)]
CLOUDS = [(_RNG.random(), 0.06 + 0.22 * _RNG.random(), 0.7 + 0.6 * _RNG.random()) for _ in range(6)]
BAMBOO_H = [0.75 + 0.25 * _RNG.random() for _ in range(6)]

PALETTES = {
    "dawn": dict(sky_top="#2E3A6E", sky_bot="#F6B77A", haze="#E9A27A", far="#5E6F78",
                 water_top="#4F6C8A", water_bot="#A98A78", tint="#F0A070", tint_a=0.16, amb=0.6,
                 elev=0.2, sun=(0.16, 0.74), sun_col="#FFD59A", sun_r=0.065, glow=0.5, shadow=0.30),
    "morning": dict(sky_top="#6FB7E6", sky_bot="#EAF6FB", haze="#D6EAF2", far="#7E9C8A",
                    water_top="#4E88A8", water_bot="#8DC0D4", tint="#FFF0C8", tint_a=0.06, amb=0.9,
                    elev=0.45, sun=(0.22, 0.28), sun_col="#FFF3C4", sun_r=0.05, glow=0.35, shadow=0.40),
    "noon": dict(sky_top="#3F8FD8", sky_bot="#D6EEF8", haze="#E2F1F7", far="#6E9080",
                 water_top="#3D7FA6", water_bot="#7FB8D0", tint="#FFFFFF", tint_a=0.0, amb=1.0,
                 elev=0.92, sun=(0.5, 0.07), sun_col="#FFFBEA", sun_r=0.045, glow=0.3, shadow=0.45),
    "dusk": dict(sky_top="#3B3A72", sky_bot="#F08A3C", haze="#E88B5A", far="#5B5A6E",
                 water_top="#3F4C78", water_bot="#E9925A", tint="#FF9A50", tint_a=0.18, amb=0.65,
                 elev=0.3, sun=(0.84, 0.6), sun_col="#FFB060", sun_r=0.06, glow=0.6, shadow=0.55),
    "night": dict(sky_top="#0B1230", sky_bot="#1F2E55", haze="#2A3558", far="#1E2844",
                  water_top="#0E1A36", water_bot="#25365E", tint="#7088C0", tint_a=0.25, amb=0.25,
                  elev=0.1, sun=(0.7, 0.2), sun_col="#D8E4FF", sun_r=0.035, glow=0.15, shadow=0.15),
}


# ---------------------------------------------------------------- tiện ích
def _rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0)


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _shade(c, f):
    return tuple(max(0.0, min(1.0, v * f)) for v in c)


def _set(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _grade(c, pal):
    lit = _shade(c, 0.6 + 0.4 * pal["amb"])
    return _mix(lit, _rgb(pal["tint"]), pal["tint_a"])


def _px(u, off, W):
    x = (u * 2.0 * W - off) % (2.0 * W) - W * 0.5
    return x if -200 <= x <= W + 200 else None


def _poly(ctx, pts, col, lw=0.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _set(ctx, col)
    if lw > 0:
        ctx.fill_preserve()
        _set(ctx, OUT)
        ctx.set_line_width(lw)
        ctx.stroke()
    else:
        ctx.fill()


def _blob(ctx, x, y, r, col, pal, dark=0.6):
    """Khối tròn cắt giấy: vành tối đổ khối, lõi sáng hướng nắng (không clip)."""
    sx = pal["sun"][0]
    lx = 1.0 if sx > 0.55 else (-1.0 if sx < 0.45 else 0.0)
    _set(ctx, _shade(col, dark))
    ctx.arc(x, y, r, 0, TAU)
    ctx.fill_preserve()
    _set(ctx, OUT)
    ctx.set_line_width(1.4)
    ctx.stroke()
    _set(ctx, _shade(col, 1.08))
    ctx.arc(x + lx * 0.22 * r, y - 0.22 * r, r * 0.72, 0, TAU)
    ctx.fill()


def _shadow(ctx, x, y, h, w, pal, s):
    """Bóng đổ trên đất, lệch ngược hướng mặt trời."""
    if pal["shadow"] <= 0 or h <= 0:
        return
    L = 0.25 + (1.0 - pal["elev"]) * 1.3
    k = (0.5 - pal["sun"][0]) * 2.0 * L
    d = max(2.0, 4 * s)
    ctx.set_source_rgba(0.06, 0.04, 0.02, pal["shadow"])
    ctx.move_to(x - w / 2, y)
    ctx.line_to(x + w / 2, y)
    ctx.line_to(x + w / 2 + k * h, y + d)
    ctx.line_to(x - w / 2 + k * h, y + d)
    ctx.close_path()
    ctx.fill()


def _contact(ctx, x, y, w):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(w, max(2.0, w * 0.08))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.06, 0.04, 0.02, 0.35)
    ctx.fill()


# ---------------------------------------------------------------- trời
def _sky(ctx, W, H, pal, t, tod, s):
    g = cairo.LinearGradient(0, 0, 0, H * 0.62)
    g.add_color_stop_rgb(0.0, *_rgb(pal["sky_top"]))
    g.add_color_stop_rgb(1.0, *_rgb(pal["sky_bot"]))
    ctx.rectangle(0, 0, W, H)
    ctx.set_source(g)
    ctx.fill()

    sx, sy = pal["sun"]
    cx, cy = sx * W, sy * H
    r = pal["sun_r"] * H
    gc = _rgb(pal["sun_col"])
    R = r * 5.0
    glow = cairo.RadialGradient(cx, cy, r * 0.5, cx, cy, R)
    glow.add_color_stop_rgba(0.0, gc[0], gc[1], gc[2], pal["glow"])
    glow.add_color_stop_rgba(1.0, gc[0], gc[1], gc[2], 0.0)
    ctx.rectangle(cx - R, cy - R, 2 * R, 2 * R)
    ctx.set_source(glow)
    ctx.fill()
    _set(ctx, gc)
    ctx.arc(cx, cy, r, 0, TAU)
    ctx.fill()

    if tod == "night":
        for u, v, tw in STARS:
            a = 0.5 + 0.5 * math.sin(t * tw * 2.0 + u * 20.0)
            ctx.set_source_rgba(0.95, 0.95, 1.0, 0.35 + 0.5 * a)
            ctx.arc(u * W, v * H, 1.3 * s, 0, TAU)
            ctx.fill()
        return

    cloud_col = _mix(_rgb(pal["sky_bot"]), (1, 1, 1), 0.72)
    cloud_bot = _mix(cloud_col, _rgb(pal["sky_bot"]), 0.35)
    for u, v, sc in CLOUDS:
        x = ((u * W * 1.6 + t * 18.0 * sc) % (1.6 * W)) - 0.3 * W
        y = v * H
        k = s * sc
        _cumulus(ctx, x, y + 14 * k, 120 * k, cloud_col, cloud_bot, a=0.85)


# ---------------------------------------------------------------- xa (far)
def _pagoda(ctx, tx, ty, s, base):
    """Tháp chuông 3 tầng mái cong kiểu Lý–Trần, có nền bệ và đỉnh."""
    ctx.save()
    _poly(ctx, [(tx - 18 * s, ty), (tx + 18 * s, ty), (tx + 20 * s, ty + 6 * s), (tx - 20 * s, ty + 6 * s)],
          _shade(base, 0.6))
    for lvl, (w, hh) in enumerate(((30, 26), (23, 21), (16, 16))):
        y0 = ty - lvl * 30 * s
        _poly(ctx, [(tx - w * s / 2, y0), (tx + w * s / 2, y0),
                    (tx + w * s / 2 - 3 * s, y0 - hh * s), (tx - w * s / 2 + 3 * s, y0 - hh * s)],
              _shade(base, 0.82))
        _poly(ctx, [(tx - (w / 2 + 10) * s, y0 - hh * s + 4 * s), (tx + (w / 2 + 10) * s, y0 - hh * s + 4 * s),
                    (tx + w / 2 * s, y0 - hh * s - 2 * s), (tx - w / 2 * s, y0 - hh * s - 2 * s)],
              _shade(base, 0.55), lw=1.0)
        ctx.set_source_rgba(0.9, 0.8, 0.5, 0.5)
        ctx.arc(tx, y0 - hh * s - 6 * s, 1.6 * s, 0, TAU)
        ctx.fill()
    _poly(ctx, [(tx - 1.5 * s, ty - 92 * s), (tx + 1.5 * s, ty - 92 * s), (tx + 1.5 * s, ty - 112 * s),
                (tx - 1.5 * s, ty - 112 * s)], _shade(base, 0.6))
    ctx.restore()


def _far(ctx, W, H, pal, off, s):
    yh = 0.50 * H
    base = _mix(_rgb(pal["far"]), _rgb(pal["haze"]), 0.45)
    pts = [(-40, H * 0.5 + 50 * s)]
    for x in range(-40, int(W) + 41, 40):
        xw = x + off
        yy = yh - (6 + 4 * math.sin(xw * 0.011)) * s - (3 + 2 * math.sin(xw * 0.037)) * s
        pts.append((x, yy))
    pts.append((W + 40, H * 0.5 + 50 * s))
    _poly(ctx, pts, base)

    tx = _px(0.62, off, W)
    if tx is not None:
        _pagoda(ctx, tx, yh - 4 * s, s, base)

    for u, k in FAR_HOUSES:
        x = _px(u, off * 0.9, W)
        if x is None:
            continue
        w = 36 * s * k
        y0 = yh + 6 * s
        _poly(ctx, [(x - w / 2, y0), (x + w / 2, y0), (x + w / 2, y0 - 10 * s), (x - w / 2, y0 - 10 * s)],
              _shade(base, 0.9))
        _poly(ctx, [(x - w * 0.7, y0 - 9 * s), (x + w * 0.7, y0 - 9 * s), (x, y0 - 22 * s * k)],
              _shade(base, 0.7), lw=0.8)
    for u, k in FAR_TREES:
        x = _px(u, off * 0.9, W)
        if x is None:
            continue
        r = 14 * s * k
        # cây xa đứng trên đường chân trời: thân ngắn + tán hai khối (trước đây là đĩa tròn lơ lửng)
        col = _shade(base, 0.8)
        ctx.set_source_rgb(*_shade(col, 0.75))
        ctx.set_line_width(max(1.0, 0.22 * r))
        ctx.move_to(x, yh + 1)
        ctx.line_to(x, yh - 0.9 * r)
        ctx.stroke()
        _blob(ctx, x - 0.35 * r, yh - 1.25 * r, 0.75 * r, col, pal, dark=0.7)
        _blob(ctx, x + 0.2 * r, yh - 1.55 * r, 0.85 * r, col, pal, dark=0.7)


# ---------------------------------------------------------------- giữa (mid)
def _bamboo_clump(ctx, x, base_y, height, pal, s, n=3):
    green = _grade(_rgb("#5E8C3A"), pal)
    for i in range(n):
        sx_ = x + (i - n / 2) * 14 * s
        hh = height * (0.85 + 0.15 * ((i * 7) % 3) / 2)
        w = 5 * s
        _poly(ctx, [(sx_ - w, base_y), (sx_ + w, base_y), (sx_ + w, base_y - hh), (sx_ - w, base_y - hh)],
              green, lw=1.2)
        for k in range(1, 6):
            yn = base_y - hh * k / 6
            _poly(ctx, [(sx_ - w, yn - 1 * s), (sx_ + w, yn - 1 * s), (sx_ + w, yn + 1 * s), (sx_ - w, yn + 1 * s)],
                  _shade(green, 0.7))
        for j, side in enumerate((-1, 1)):
            lx = sx_ + side * 4 * s
            ly = base_y - hh * 0.82
            _poly(ctx, [(sx_, ly), (lx + side * 22 * s, ly - 6 * s), (lx, ly + 4 * s)],
                  _grade(_rgb("#4F7A2E"), pal), lw=0.8)


def _mid(ctx, W, H, pal, off, t, s):
    y_top, y_bot = 0.56 * H, 0.80 * H
    g = cairo.LinearGradient(0, y_top, 0, y_bot)
    g.add_color_stop_rgb(0.0, *_grade(_rgb(pal["water_top"]), pal))
    g.add_color_stop_rgb(1.0, *_grade(_rgb(pal["water_bot"]), pal))
    ctx.rectangle(-10, y_top, W + 20, y_bot - y_top)
    ctx.set_source(g)
    ctx.fill()

    sand = _grade(_rgb("#D9B979"), pal)
    sand_dk = _shade(sand, 0.72)
    sx0 = -off
    bank = [(sx0 - 200 * s, y_top + 40 * s)]
    for i in range(13):
        bank.append((sx0 - 200 * s + i * 60 * s + 200 * s, y_top + (40 + 14 * math.sin(i * 0.9)) * s + i * 4 * s))
    bank.append((sx0 - 200 * s, y_bot))
    _poly(ctx, bank, sand, lw=1.6)
    _poly(ctx, [(p[0], p[1] + 10 * s) for p in bank[1:-1]][::-1] + [(sx0 - 200 * s, y_top + 52 * s)],
          sand_dk)

    for u, hh in zip((0.04, 0.09, 0.14), BAMBOO_H):
        x = _px(u, off, W)
        if x is not None:
            _bamboo_clump(ctx, x, y_top + 60 * s, 150 * s * hh, pal, s, n=3)

    for u in (0.66, 0.72, 0.78):
        x = _px(u, off, W)
        if x is not None:
            _poly(ctx, [(x - 4 * s, y_top + 62 * s), (x + 4 * s, y_top + 62 * s),
                        (x + 3 * s, y_top + 130 * s), (x - 3 * s, y_top + 130 * s)],
                  _grade(_rgb(WOOD), pal), lw=1.2)

    bx = _px(0.46, off, W)
    if bx is not None:
        by = y_top + 58 * s
        _poly(ctx, [(bx - 70 * s, by), (bx + 70 * s, by), (bx + 52 * s, by + 14 * s), (bx - 52 * s, by + 14 * s)],
              _grade(_rgb(BROWN), pal), lw=1.4)
        _poly(ctx, [(bx - 56 * s, by + 2 * s), (bx + 56 * s, by + 2 * s), (bx + 46 * s, by + 5 * s),
                    (bx - 46 * s, by + 5 * s)], _shade(_grade(_rgb(BROWN), pal), 0.7))
        _poly(ctx, [(bx - 2 * s, by), (bx - 2 * s, by - 90 * s), (bx + 3 * s, by - 90 * s), (bx + 3 * s, by)],
              _grade(_rgb(WOOD), pal), lw=1.0)
        flag = [(bx + 3 * s, by - 90 * s), (bx + 40 * s, by - 80 * s + 3 * s * math.sin(t * 3)),
                (bx + 3 * s, by - 62 * s)]
        _poly(ctx, flag, _grade(_rgb(RED), pal), lw=1.0)
        _shadow(ctx, bx, by + 14 * s, 0, 0, pal, s)

    sun_x, _ = pal["sun"]
    gc = _grade(_rgb(pal["sun_col"]), pal)
    ctx.set_line_width(max(1.0, 2.2 * s))
    for i in range(12):
        yy = y_top + (10 + i * 14) * s
        spread = (30 + i * 16) * s
        xx = sun_x * W + math.sin(t * 1.3 + i * 1.7) * spread * 0.4
        ctx.set_source_rgba(gc[0], gc[1], gc[2], 0.5 * pal["glow"])
        ctx.move_to(xx - spread * 0.5, yy)
        ctx.line_to(xx + spread * 0.5, yy)
        ctx.stroke()


# ---------------------------------------------------------------- gần (near)
def _near(ctx, W, H, pal, off, t, tod, s):
    GY = 0.93 * H
    earth = _grade(_rgb("#6B4E2E"), pal)
    grass = _grade(_rgb("#4F7A2E"), pal)

    pts = [(-20, H + 10)]
    for x in range(-20, int(W) + 41, 40):
        pts.append((x, GY + (4 + 3 * math.sin((x + off) * 0.02)) * s))
    pts.append((W + 40, H + 10))
    _poly(ctx, pts, earth, lw=2.0)
    _poly(ctx, [(p[0], p[1] + 5 * s) for p in pts[1:-1]], grass)

    for i, u in enumerate(NEAR_STONES):
        x = _px(u, off, W)
        if x is None:
            continue
        y = GY + (0.45 + 0.4 * ((i * 5) % 3) / 2) * H * 0.07
        _shadow(ctx, x, y, 8 * s, 14 * s, pal, s)
        _blob(ctx, x, y, (6 + (i % 3) * 3) * s, _grade(_rgb("#8A8178"), pal), pal, dark=0.6)

    deck_x0 = 0.62 * W - off
    deck_y = 0.905 * H
    deck = _grade(_rgb("#9B6B3E"), pal)
    for j in range(5):
        xx = deck_x0 + j * 0.06 * W
        _poly(ctx, [(xx, deck_y), (xx + 0.07 * W, deck_y), (xx + 0.07 * W, deck_y + 14 * s),
                    (xx, deck_y + 14 * s)], deck, lw=1.5)
    for j in range(5):
        xx = deck_x0 + 0.04 * W + j * 0.1 * W
        _shadow(ctx, xx, deck_y + 14 * s, H * 0.09, 12 * s, pal, s)
        _poly(ctx, [(xx - 6 * s, deck_y + 14 * s), (xx + 6 * s, deck_y + 14 * s),
                    (xx + 5 * s, H + 10), (xx - 5 * s, H + 10)], _grade(_rgb(WOOD), pal), lw=1.5)
    coil_x = deck_x0 + 0.35 * W
    _poly(ctx, [(coil_x - 14 * s, deck_y - 2 * s), (coil_x + 16 * s, deck_y - 2 * s),
                (coil_x + 12 * s, deck_y - 12 * s), (coil_x - 10 * s, deck_y - 12 * s)],
          _grade(_rgb("#B9A27A"), pal), lw=1.5)
    for k in range(3):
        ctx.arc(coil_x + (k - 1) * 5 * s, deck_y - 7 * s, 3 * s, 0, TAU)
        _set(ctx, _shade(_rgb("#B9A27A"), 0.6))
        ctx.set_line_width(1.0)
        ctx.stroke()

    bx = _px(0.02, off, W)
    if bx is not None:
        bh = H * 0.98
        _shadow(ctx, bx, GY + 6 * s, bh * 0.85, 60 * s, pal, s)
        _bamboo_clump(ctx, bx, GY + 6 * s, bh * 0.85, pal, s * 1.4, n=5)

    tx = 0.93 * W
    trunk_h = GY - 0.06 * H
    _shadow(ctx, tx, GY + 4 * s, trunk_h, 36 * s, pal, s)
    _poly(ctx, [(tx - 22 * s, GY), (tx + 22 * s, GY), (tx + 14 * s, GY - trunk_h),
                (tx - 14 * s, GY - trunk_h)], _grade(_rgb(BROWN), pal), lw=2.0)
    _poly(ctx, [(tx + 4 * s, GY), (tx + 22 * s, GY), (tx + 14 * s, GY - trunk_h), (tx + 6 * s, GY - trunk_h)],
          _shade(_grade(_rgb(BROWN), pal), 0.7))
    tc = _grade(_rgb("#3E5B2E"), pal)
    for dx, dy, r in ((-30, -0.12, 70), (10, -0.2, 90), (55, -0.05, 60), (-5, -0.3, 55)):
        _blob(ctx, tx + dx * s, 0.12 * H + dy * H * 0.5 + 0.06 * H, r * s, tc, pal, dark=0.6)
    _contact(ctx, tx, GY + 4 * s, 60 * s)


# ---------------------------------------------------------------- điểm vào
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC37. layer: sky | far | mid | near | all."""
    pal = PALETTES.get(tod, PALETTES["morning"])
    s = H / 720.0
    cam_px = cam_x * PX_PER_M
    off = {k: cam_px * PAR[k] for k in PAR}
    passes = (("sky", lambda: _sky(ctx, W, H, pal, t, tod, s)),
              ("far", lambda: _far(ctx, W, H, pal, off["far"], s)),
              ("mid", lambda: _mid(ctx, W, H, pal, off["mid"], t, s)),
              ("near", lambda: _near(ctx, W, H, pal, off["near"], t, tod, s)))
    for name, fn in passes:
        if layer == "all" or layer == name:
            ctx.save()
            fn()
            ctx.restore()
