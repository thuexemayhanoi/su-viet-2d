# -*- coding: utf-8 -*-
"""BC03 - Bờ biển Mộ Dạ (preset sea), hoàng hôn, phim P01.
Bối cảnh cắt giấy 2D bằng pycairo. Chỉ dùng math, random.Random(seed) cố định và cairo.
Lớp near để trống vùng giữa (x 20%-80%) cho nhân vật đứng. Rùa vàng (#FFC107) trồi lên ở lớp mid."""
import math
import random
import cairo

META = {"id": "BC03", "ten": "Bờ biển Mộ Dạ", "layers": ["sky", "far", "mid", "near"]}

PX_M = 24.0
PARALLAX = {"far": 0.05, "mid": 0.25, "near": 1.0}
TILE = 900
OUTLINE = (0.10, 0.07, 0.05)
GOLD = (1.0, 0.757, 0.027)
WOOD = (0.48, 0.33, 0.20)
THATCH = (0.74, 0.62, 0.32)
LEAF = (0.20, 0.42, 0.22)
COCO = (0.42, 0.30, 0.14)
LANTERN = (1.0, 0.72, 0.30)


def _hex(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _shade(c, f):
    return tuple(min(1.0, v * f) for v in c)


def _clamp(x, lo=0.0, hi=1.0):
    return lo if x < lo else hi if x > hi else x


def _sm(x):
    x = _clamp(x)
    return x * x * (3 - 2 * x)


def _set(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _poly(ctx, pts, c, outline=True, lw=1.4):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _set(ctx, c)
    if outline:
        ctx.fill_preserve()
        _set(ctx, OUTLINE)
        ctx.set_line_width(lw)
        ctx.stroke()
    else:
        ctx.fill()


def _line(ctx, p, q, w, c, outline=True):
    ctx.set_line_cap(1)
    if outline:
        ctx.move_to(*p); ctx.line_to(*q)
        _set(ctx, OUTLINE); ctx.set_line_width(w + 2.5); ctx.stroke()
    ctx.move_to(*p); ctx.line_to(*q)
    _set(ctx, c); ctx.set_line_width(w); ctx.stroke()


def _circle_fill(ctx, x, y, r, col, outline=True):
    ctx.arc(x, y, r, 0, math.tau)
    _set(ctx, col)
    if outline:
        ctx.fill_preserve()
        _set(ctx, OUTLINE)
        ctx.set_line_width(1.4)
        ctx.stroke()
    else:
        ctx.fill()


def _shadow(ctx, x, y, rx, ry, c, a=0.35):
    """Bóng đổ thống nhất, lệch theo nguồn sáng chính (c['lx'])."""
    x = x - c["lx"] * ry * 1.6
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, math.tau)
    ctx.restore()
    _set(ctx, (0.05, 0.03, 0.03), a)
    ctx.fill()


TOD = {
    "dawn": dict(top=_hex("#4A5A86"), bot=_hex("#F6B98A"), hz=_hex("#F8C9A0"),
                 sea_a=_hex("#3E5C7A"), sea_b=_hex("#1F3550"), sun=_hex("#FFD59A"),
                 sun_x=0.18, sun_h=0.10, sun_on=True, light=0.55, glow=0.7,
                 far=_hex("#6D7A99"), stars=0.2, moon=False),
    "morning": dict(top=_hex("#5C9BD6"), bot=_hex("#D8ECF7"), hz=_hex("#E9F4F8"),
                    sea_a=_hex("#3F8FB8"), sea_b=_hex("#1E5E80"), sun=_hex("#FFF2C2"),
                    sun_x=0.28, sun_h=0.55, sun_on=True, light=0.8, glow=0.4,
                    far=_hex("#7D9AAE"), stars=0.0, moon=False),
    "noon": dict(top=_hex("#3F86CC"), bot=_hex("#BFE3F2"), hz=_hex("#DDF0F5"),
                 sea_a=_hex("#2F86B0"), sea_b=_hex("#17557A"), sun=_hex("#FFFBE6"),
                 sun_x=0.5, sun_h=0.95, sun_on=True, light=1.0, glow=0.3,
                 far=_hex("#7796AA"), stars=0.0, moon=False),
    "dusk": dict(top=_hex("#2E2450"), bot=_hex("#F27B3D"), hz=_hex("#FFB36B"),
                 sea_a=_hex("#B0573A"), sea_b=_hex("#3B2A4A"), sun=_hex("#FFD27A"),
                 sun_x=0.80, sun_h=0.06, sun_on=True, light=0.5, glow=0.9,
                 far=_hex("#5A4A6E"), stars=0.15, moon=False),
    "night": dict(top=_hex("#05071A"), bot=_hex("#1C2448"), hz=_hex("#2A3560"),
                  sea_a=_hex("#1B2A4A"), sea_b=_hex("#080D1E"), sun=_hex("#E8ECF8"),
                  sun_x=0.70, sun_h=0.70, sun_on=False, light=0.25, glow=0.2,
                  far=_hex("#1E2846"), stars=1.0, moon=True),
}
for _c in TOD.values():
    _c["lx"] = (_c["sun_x"] - 0.5) * 2.0

CLOUDS = [(0.12, 0.16, 1.0), (0.46, 0.09, 0.7), (0.78, 0.21, 1.2), (0.30, 0.28, 0.6)]


def _hz(H):
    return H * 0.52


def _stone(c, k=1.0):
    base = _mix(_hex("#7A6A5C"), c["hz"], 0.12)
    return _shade(base, (0.40 + 0.60 * c["light"]) * k)


def _sand(c):
    return _shade(_mix(_hex("#E3CFA4"), c["bot"], 0.25), 0.35 + 0.65 * c["light"])


def _ridge(wx, H, amp, ph):
    v = 0.55 + 0.25 * math.sin(math.tau * wx / 1100 + ph) \
        + 0.2 * math.sin(math.tau * wx / 430 + ph * 0.7) \
        + 0.12 * math.sin(math.tau * wx / 170 + 1.3 + ph)
    return max(0.0, H * amp * v)


def _rim(c):
    """Viền sáng phía nguồn sáng: ấm hơn khi mặt trời thấp."""
    warm = 1.0 - _clamp(c["light"] * 1.4 - 0.2)
    return _mix((1.0, 0.95, 0.8), (1.0, 0.6, 0.3), warm)


def _rock(ctx, cx, by, w, h, col, c, rng):
    """Đá vòm: mặt tối quay khỏi nguồn sáng, viền sáng ở mép đón sáng, bóng đổ chung."""
    n = 8
    _shadow(ctx, cx - c["lx"] * h * 0.4, by + 0.02 * h, w * 0.55, 0.08 * h, c, 0.45)
    pts = []
    for k in range(n + 1):
        a = math.pi * k / n
        j = 0.82 + 0.30 * rng.random()
        pts.append((cx + w / 2 * math.cos(a), by - h * math.sin(a) * j))
    pts[0] = (cx + w / 2, by)
    pts[-1] = (cx - w / 2, by)
    _poly(ctx, pts, col)
    if abs(c["lx"]) > 0.05:
        half = [p for k, p in enumerate(pts) if (k >= n // 2 if c["lx"] > 0 else k <= n // 2)]
        _poly(ctx, half, _shade(col, 0.62), outline=False)
        lit = [p for k, p in enumerate(pts) if (k <= n // 2 if c["lx"] > 0 else k >= n // 2)]
        ctx.move_to(*lit[0])
        for p in lit[1:]:
            ctx.line_to(*p)
        _set(ctx, _rim(c), 0.5 * c["glow"] + 0.15)
        ctx.set_line_width(2.2)
        ctx.stroke()


def _palm(ctx, x, by, h, lean, c, rng):
    """Dừa cắt giấy: thân có đốt, tán 7 lá cong với biến thiên, viền sáng, chùm dừa."""
    top = (x + lean, by - h)
    ctx.move_to(x, by)
    ctx.curve_to(x + lean * 0.2, by - h * 0.4, x + lean * 0.8, by - h * 0.7, *top)
    _set(ctx, OUTLINE); ctx.set_line_width(10); ctx.stroke_preserve()
    _set(ctx, _shade(WOOD, c["light"] * 0.9 + 0.1)); ctx.set_line_width(7); ctx.stroke()
    ctx.move_to(x, by)
    ctx.curve_to(x + lean * 0.2, by - h * 0.4, x + lean * 0.8, by - h * 0.7, *top)
    _set(ctx, _rim(c), 0.35 * c["glow"]); ctx.set_line_width(1.5)
    ctx.translate(2.5, 0); ctx.stroke(); ctx.translate(-2.5, 0)
    for k in range(1, 6):
        t = k / 6
        _line(ctx, (x + lean * (0.2 * t + 0.6 * t * t) * 0.5 - 4, by - h * t),
              (x + lean * (0.2 * t + 0.6 * t * t) * 0.5 + 4, by - h * t), 1.0, _shade(WOOD, 0.6), outline=False)
    col = _shade(LEAF, 0.45 + 0.6 * c["light"])
    col2 = _shade(LEAF, 0.30 + 0.5 * c["light"])
    for ang, ln in ((-165, 0.6), (-130, 0.62), (-95, 0.5), (-60, 0.58),
                    (-20, 0.62), (15, 0.5), (-110, 0.42)):
        ln *= 0.85 + 0.3 * rng.random()
        a = math.radians(ang)
        tip = (top[0] + math.cos(a) * h * ln, top[1] + math.sin(a) * h * ln * 0.6 + h * 0.14)
        mid = (top[0] + math.cos(a) * h * ln * 0.5, top[1] + math.sin(a) * h * ln * 0.5 - h * 0.05)
        nx, ny = -math.sin(a) * 10, math.cos(a) * 10
        _poly(ctx, [top, (mid[0] + nx, mid[1] + ny), tip, (mid[0] - nx, mid[1] - ny)],
              col if ang % 20 else col2, lw=1.2)
        _line(ctx, top, tip, 0.8, _shade(col, 0.6), outline=False)
    for dx, dy in ((-4, 6), (3, 8), (-1, 11)):
        _circle_fill(ctx, top[0] + dx, top[1] + dy, 4.5, COCO)


def _bush(ctx, x, y, s, c, rng):
    _shadow(ctx, x, y + 2 * s, 22 * s, 4 * s, c, 0.3)
    for dx, rr in ((-12, 9), (0, 13), (12, 10), (-4, 7)):
        _circle_fill(ctx, x + dx * s, y - rr * 0.6 * s, rr * s,
                     _shade(LEAF, (0.55 + 0.35 * c["light"]) * (0.9 + 0.2 * rng.random())))


def _hut(ctx, x, by, w, c):
    """Nhà sàn lợp tranh: cọc có bóng, sàn, vách tre, mái hồi, đèn lồng sáng ban đêm/hoàng hôn."""
    h = w * 0.55
    _shadow(ctx, x + 10, by + 4, w * 0.6, 8, c, 0.35)
    for dx in (-w * 0.38, -w * 0.12, w * 0.14, w * 0.40):
        _line(ctx, (x + dx, by), (x + dx, by - h * 0.5), 5, _shade(WOOD, 0.7))
    floor_y = by - h * 0.5
    wall = _shade(WOOD, 0.9 * c["light"] + 0.2)
    _poly(ctx, [(x - w / 2, floor_y), (x + w / 2, floor_y),
                (x + w / 2, floor_y - h * 0.55), (x - w / 2, floor_y - h * 0.55)], wall)
    for k in range(1, 6):
        xx = x - w / 2 + w * k / 6
        _line(ctx, (xx, floor_y - h * 0.5), (xx, floor_y - 2), 1.0, _shade(WOOD, 0.55), outline=False)
    _poly(ctx, [(x - w * 0.18, floor_y - h * 0.22), (x + w * 0.06, floor_y - h * 0.22),
                (x + w * 0.06, floor_y - h * 0.46), (x - w * 0.18, floor_y - h * 0.46)],
          _shade(THATCH, 0.4), lw=1.0)
    roof_y = floor_y - h * 0.55
    _poly(ctx, [(x - w * 0.62, roof_y + 4), (x + w * 0.62, roof_y + 4), (x, roof_y - h * 0.55)],
          _shade(THATCH, 0.5 + 0.5 * c["light"]))
    _line(ctx, (x - w * 0.5, roof_y + 4), (x + w * 0.5, roof_y + 4), 2, _shade(THATCH, 0.5), outline=False)
    for k in range(-3, 4):
        _line(ctx, (x + k * w * 0.1, roof_y + 2), (x + k * w * 0.04, roof_y - h * 0.45),
              0.8, _shade(THATCH, 0.7), outline=False)
    _poly(ctx, [(x - w * 0.12, floor_y), (x + w * 0.12, floor_y),
                (x + w * 0.12, floor_y - h * 0.35), (x - w * 0.12, floor_y - h * 0.35)],
          _shade(WOOD, 0.45), lw=1.0)
    _line(ctx, (x + w * 0.2, by), (x + w * 0.32, floor_y + h * 0.2), 3, _shade(WOOD, 0.6))
    lx, ly = x + w * 0.42, floor_y - h * 0.62
    _line(ctx, (lx, ly - 6), (lx, ly), 1.2, OUTLINE, outline=False)
    if c["light"] < 0.7:  # đèn lồng ấm khi trời tối
        gl = cairo.RadialGradient(lx, ly + 4, 1, lx, ly + 4, 26)
        gl.add_color_stop_rgba(0, *LANTERN, 0.6)
        gl.add_color_stop_rgba(1, *LANTERN, 0.0)
        ctx.arc(lx, ly + 4, 26, 0, math.tau)
        ctx.set_source(gl); ctx.fill()
    _circle_fill(ctx, lx, ly + 4, 4, _mix(LANTERN, (1, 0.3, 0.1), 0.3 * (1 - c["light"])))


def _draw_sky(ctx, W, H, c, t):
    hz = _hz(H)
    g = cairo.LinearGradient(0, 0, 0, hz)
    g.add_color_stop_rgb(0, *c["top"])
    g.add_color_stop_rgb(1, *c["bot"])
    ctx.rectangle(0, 0, W, hz + 2)
    ctx.set_source(g)
    ctx.fill()
    if c["stars"] > 0:
        rng = random.Random(77)
        for _ in range(40):
            x = rng.random() * W
            y = rng.random() * hz * 0.85
            tw = 0.6 + 0.4 * math.sin(t * 2 + x)
            _set(ctx, (1, 1, 0.95), c["stars"] * tw * rng.uniform(0.4, 1.0))
            ctx.arc(x, y, 1.2 + rng.random() * 0.8, 0, math.tau)
            ctx.fill()
    cloud_c = _mix((1, 1, 1), c["hz"], 0.35)
    for fx, fy, s in CLOUDS:
        x = ((fx * W + t * 14 * s) % (W * 1.4)) - W * 0.2
        y = fy * H
        for dx, dy, r in ((0, 0, 26), (28, -10, 32), (60, 0, 24), (-26, 4, 18)):
            ctx.arc(x + dx * s, y + dy * s, r * s, 0, math.tau)
        _set(ctx, cloud_c, 0.75 if c["stars"] < 0.5 else 0.25)
        ctx.fill()
    sx = c["sun_x"] * W
    sy = hz - c["sun_h"] * H * 0.42
    if c["sun_on"]:
        r = H * 0.20
        gl = cairo.RadialGradient(sx, sy, 0, sx, sy, r)
        gl.add_color_stop_rgba(0, *c["sun"], 0.55 * c["glow"] + 0.1)
        gl.add_color_stop_rgba(1, *c["sun"], 0.0)
        ctx.arc(sx, sy, r, 0, math.tau)
        ctx.set_source(gl)
        ctx.fill()
        ctx.arc(sx, sy, H * 0.035, 0, math.tau)
        _set(ctx, c["sun"])
        ctx.fill()
    if c["moon"]:
        mx, my = 0.72 * W, 0.18 * H
        ctx.arc(mx, my, H * 0.04, 0, math.tau)
        _set(ctx, c["sun"])
        ctx.fill()
        ctx.arc(mx + H * 0.015, my - H * 0.01, H * 0.035, 0, math.tau)
        _set(ctx, c["top"])
        ctx.fill()


def _draw_far(ctx, W, H, c, ox):
    hz = _hz(H)
    g = cairo.LinearGradient(0, hz, 0, H)
    g.add_color_stop_rgb(0, *_mix(c["sea_a"], c["hz"], 0.45))
    g.add_color_stop_rgb(1, *c["sea_b"])
    ctx.rectangle(0, hz, W, H - hz + 2)
    ctx.set_source(g)
    ctx.fill()
    for amp, ph, k in ((0.10, 0.4, 0.55), (0.075, 2.1, 1.0)):
        col = _mix(c["far"], c["hz"], 0.25 if k < 1 else 0.05)
        col = _shade(col, 0.9 if k < 1 else 1.0)
        pts = [(-40, hz + 2)]
        x = -40.0
        while x <= W + 40:
            pts.append((x, hz - _ridge(x + ox * k, H, amp, ph)))
            x += 48
        pts.append((W + 40, hz + 2))
        _poly(ctx, pts, col, lw=1.2)
        if k >= 1:
            for i in range(math.floor(ox / 180) - 1, math.floor((ox + W) / 180) + 2):
                r = random.Random(5000 + i)
                bx = i * 180 + r.uniform(0, 180) - ox
                if -40 < bx < W + 40:
                    by = hz - _ridge(bx + ox, H, amp, ph) + 4
                    _bush(ctx, bx, by, 0.8, c, r)


def _draw_mid(ctx, W, H, c, t, ox):
    hz = _hz(H)
    bot = H * 0.80
    N = 6
    for i in range(N):
        f = i / (N - 1)
        y0 = hz + H * 0.02 + (bot - hz - H * 0.02) * f ** 1.35
        amp = 1.5 + 7 * f
        k = math.tau / (70 + 170 * f)
        ph = t * (0.9 - 0.5 * f)
        col = _mix(c["sea_a"], c["sea_b"], f)
        top = []
        x = -20.0
        while x <= W + 20:
            wx = x + ox
            y = y0 + amp * math.sin(k * wx + ph) + 0.35 * amp * math.sin(k * 2.7 * wx - ph * 1.3)
            top.append((x, y))
            x += 50
        _poly(ctx, top + [(W + 20, H + 10), (-20, H + 10)], col, outline=False)
        ctx.move_to(*top[0])
        for p in top[1:]:
            ctx.line_to(*p)
        _set(ctx, _mix(col, c["hz"], 0.5), 0.55)
        ctx.set_line_width(1.4 + f)
        ctx.stroke()
    if c["sun_on"]:
        # đường phản chiếu mặt trời: cột ánh sáng dọc gộp một path, một lần fill
        rng = random.Random(11)
        sx = c["sun_x"] * W
        ctx.save()
        for _ in range(16):
            fr = rng.random() ** 1.5
            y = hz + (bot - hz) * fr
            w = (6 + 30 * fr) * rng.uniform(0.5, 1.0)
            x = sx + rng.uniform(-1, 1) * (10 + 70 * fr)
            ctx.save()
            ctx.translate(x, y)
            ctx.scale(w, 1.6)
            ctx.arc(0, 0, 1, 0, math.tau)
            ctx.restore()
        _set(ctx, c["sun"], 0.45 * c["glow"])
        ctx.fill()
        ctx.restore()
    _hut(ctx, 0.36 * W, hz + H * 0.09, 150, c)
    for i in range(math.floor(ox / TILE) - 1, math.floor((ox + W) / TILE) + 2):
        r = random.Random(900 + i)
        for _ in range(2):
            sx = i * TILE + r.uniform(0, TILE) - ox
            if -300 < sx < W + 300:
                by = hz + H * (0.04 + 0.03 * r.random())
                _rock(ctx, sx, by, 120 + r.uniform(0, 140), H * (0.05 + 0.04 * r.random()),
                      _stone(c, 0.9), c, r)
    _draw_turtle(ctx, W, H, c, t, ox)


def _draw_turtle(ctx, W, H, c, t, ox):
    e = 0.5 + 0.5 * math.sin(t * 0.5)
    if e < 0.04:
        return
    sx = 0.64 * W - ox
    base = _hz(H) + H * 0.07
    cy = base - 40 * _sm(e)
    alpha = _sm((e - 0.04) * 4)
    ctx.save()
    ctx.push_group()
    gl = cairo.RadialGradient(sx, cy - 20, 5, sx, cy - 20, 110)
    gl.add_color_stop_rgba(0, *GOLD, 0.45)
    gl.add_color_stop_rgba(1, *GOLD, 0.0)
    ctx.arc(sx, cy - 20, 110, 0, math.tau)
    ctx.set_source(gl)
    ctx.fill()
    _shadow(ctx, sx, base + 3, 58, 9, c, 0.35)
    ctx.save()
    ctx.translate(sx, base + 2)
    ctx.scale(1, 0.25)
    ctx.arc(0, 0, 60 + 8 * math.sin(t * 2), 0, math.tau)
    ctx.restore()
    _set(ctx, (1, 1, 0.95), 0.5)
    ctx.set_line_width(2)
    ctx.stroke()
    _poly(ctx, [(sx - 20, cy - 2), (sx - 44, cy + 10), (sx - 32, cy + 15), (sx - 8, cy + 4)], _shade(GOLD, 0.85))
    _poly(ctx, [(sx + 20, cy - 2), (sx + 40, cy + 10), (sx + 30, cy + 14), (sx + 8, cy + 4)], _shade(GOLD, 0.85))
    ctx.save()
    ctx.translate(sx, cy)
    ctx.scale(1, 0.6)
    ctx.arc(0, 0, 40, math.pi, math.tau)
    ctx.restore()
    _set(ctx, GOLD)
    ctx.fill_preserve()
    _set(ctx, OUTLINE)
    ctx.set_line_width(2)
    ctx.stroke()
    for dx in (-16, 0, 16):
        hx, hy = sx + dx, cy - 14
        hexp = [(hx + 9 * math.cos(math.radians(a)), hy + 9 * math.sin(math.radians(a)) * 0.6)
                for a in range(0, 360, 60)]
        _poly(ctx, hexp, _shade(GOLD, 0.78), lw=1.0)
    _circle_fill(ctx, sx + 42, cy - 4, 9, _shade(GOLD, 0.92))
    _circle_fill(ctx, sx + 45, cy - 6, 1.6, OUTLINE, outline=False)
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


def _draw_near(ctx, W, H, c, t, ox):
    sand_y = H * 0.90
    sand = _sand(c)
    pts = []
    x = -20.0
    while x <= W + 20:
        pts.append((x, sand_y + 5 * math.sin(x * 0.011 + 0.5)))
        x += 50
    _poly(ctx, pts + [(W + 20, H + 10), (-20, H + 10)], sand)
    ctx.move_to(-20, sand_y - 6)
    for xx in range(-20, int(W) + 50, 50):
        ctx.line_to(xx, sand_y - 6 + 2 * math.sin(t * 1.5 + xx * 0.02))
    _set(ctx, (1, 1, 0.97), 0.6)
    ctx.set_line_width(3)
    ctx.stroke()
    # đạo cụ trái: khúc gỗ, mái chèo, lưới cuộn, phao
    sx, sy = 0.07 * W, sand_y + 40
    _shadow(ctx, sx, sy + 12, 70, 8, c, 0.4)
    _poly(ctx, [(sx - 60, sy - 4), (sx + 60, sy - 6), (sx + 62, sy + 14), (sx - 58, sy + 16)],
          _shade(WOOD, 0.75 + 0.25 * c["light"]), lw=1.5)
    _circle_fill(ctx, sx + 60, sy + 5, 10, _shade(WOOD, 0.5 + 0.5 * c["light"]))
    _line(ctx, (sx - 90, sy + 18), (sx - 20, sy - 6), 5, _shade(WOOD, 0.8))
    _poly(ctx, [(sx - 92, sy + 20), (sx - 110, sy + 24), (sx - 96, sy + 30), (sx - 80, sy + 22)],
          _shade(WOOD, 0.6), lw=1.2)
    _circle_fill(ctx, sx + 20, sy + 16, 6, _shade((1, 0.5, 0.2), 0.5 + 0.5 * c["light"]))
    for k in range(4):
        _line(ctx, (sx + 80 + k * 10, sy + 14), (sx + 84 + k * 10, sy + 22), 1.0, _shade(WOOD, 0.5), outline=False)
    # đạo cụ phải: giỏ cá lợp tranh, lưới, cá rải cát
    sx, sy = 0.93 * W, sand_y + 30
    _shadow(ctx, sx, sy + 6, 36, 6, c, 0.4)
    _poly(ctx, [(sx - 30, sy - 26), (sx + 30, sy - 26), (sx + 22, sy + 4), (sx - 22, sy + 4)],
          _shade(THATCH, 0.5 + 0.5 * c["light"]))
    for yy in (-16, -6):
        _line(ctx, (sx - 27 + (yy + 26) * 0.1, sy + yy), (sx + 27 - (yy + 26) * 0.1, sy + yy),
              1.2, _shade(WOOD, 0.6), outline=False)
    for k in range(3):
        _circle_fill(ctx, sx - 12 + k * 12, sy - 14, 4, _shade(GOLD, 0.8), outline=False)
    for k in range(5):
        _line(ctx, (sx + 40 + k * 6, sy - 8), (sx + 40 + k * 6, sy + 6), 0.9, _shade(WOOD, 0.5), outline=False)
    rocks = []
    for i in range(math.floor(ox / TILE) - 1, math.floor((ox + W) / TILE) + 2):
        r = random.Random(4000 + i)
        for _ in range(3):
            sx = i * TILE + r.uniform(0, TILE) - ox
            w = 260 + r.uniform(0, 200)
            h = H * (0.22 + 0.22 * r.random())
            by = H * (1.0 + 0.02 * r.random())
            if sx + w / 2 <= 0.20 * W or sx - w / 2 >= 0.80 * W:
                rocks.append((sx, by, w, h, r))
    for sx, by, w, h, r in rocks:
        _rock(ctx, sx, by, w, h, _stone(c, 1.0), c, r)
    for i, (px, ph_) in enumerate(((0.10 * W, 0.62 * H), (0.90 * W, 0.56 * H))):
        _shadow(ctx, px, H * 0.93, 30, 7, c, 0.4)
        _palm(ctx, px, H * 0.90, ph_, -22 if i == 0 else 22, c, random.Random(31 + i))
    for bx in (0.02 * W, 0.98 * W):
        _bush(ctx, bx, H * 0.89, 1.4, c, random.Random(int(bx)))


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC03 (hoàng hôn: dùng tod='dusk').
    layer: sky | far | mid | near | all ; cam_x: lệch máy (m) -> far 5%, mid 25%, near 100%."""
    c = TOD.get(tod, TOD["morning"])
    layers = META["layers"] if layer == "all" else [layer]
    ctx.save()
    try:
        for name in layers:
            if name == "sky":
                _draw_sky(ctx, W, H, c, t)
            elif name == "far":
                _draw_far(ctx, W, H, c, cam_x * PX_M * PARALLAX["far"])
            elif name == "mid":
                _draw_mid(ctx, W, H, c, t, cam_x * PX_M * PARALLAX["mid"])
            elif name == "near":
                _draw_near(ctx, W, H, c, t, cam_x * PX_M * PARALLAX["near"])
    finally:
        ctx.restore()
