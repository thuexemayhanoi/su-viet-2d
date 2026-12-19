# -*- coding: utf-8 -*-
"""BC03 - Bờ biển Mộ Dạ (preset sea), hoàng hôn, phim P01.
Bối cảnh cắt giấy 2D bằng pycairo. Chỉ dùng math, random.Random(seed) cố định và cairo.
Không đọc file, không mạng, không random toàn cục. Lớp near để trống vùng giữa (x 20%-80%)
cho nhân vật đứng. Rùa vàng (mau_vien của K15 = #FFC107) hiện lên từ mặt biển ở lớp mid."""
import math
import random
import cairo

META = {"id": "BC03", "ten": "Bờ biển Mộ Dạ", "layers": ["sky", "far", "mid", "near"]}

PX_M = 24.0                                   # 1 m cảnh thực = 24 px (dùng cho cam_x)
PARALLAX = {"far": 0.05, "mid": 0.25, "near": 1.0}
TILE = 900                                    # chu kỳ lặp của ghềnh đá và đá tiền cảnh
OUTLINE = (0.10, 0.07, 0.05)
GOLD = (1.0, 0.757, 0.027)                    # #FFC107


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


# Cấu hình ánh sáng theo giờ: một nguồn mặt trời (hoặc trăng) chính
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

CLOUDS = [(0.12, 0.16, 1.0), (0.46, 0.09, 0.7), (0.78, 0.21, 1.2), (0.30, 0.28, 0.6)]


def _hz(H):
    return H * 0.52


def _lx(c):
    """hướng nguồn sáng theo trục x: >0 nắng từ phải, bóng đổ sang trái."""
    return (c["sun_x"] - 0.5) * 2.0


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


def _rock(ctx, cx, by, w, h, col, lx, rng, sh=1.0, outline=True):
    """Đá dạng vòm cắt giấy: mặt sáng + mặt tối đối diện nguồn sáng + bóng đổ trên mặt đất."""
    n = 8
    if abs(lx) > 0.05:
        dx = -lx * h * 0.9 * sh
        ground = [(cx - w / 2, by), (cx + w / 2, by), (cx + w / 2 + dx, by + 0.10 * h),
                  (cx - w / 2 + dx * 0.8, by + 0.10 * h)]
        _poly(ctx, ground, (0.12, 0.08, 0.05), outline=False)
    pts = []
    for k in range(n + 1):
        a = math.pi * k / n
        j = 0.82 + 0.30 * rng.random()
        pts.append((cx + w / 2 * math.cos(a), by - h * math.sin(a) * j))
    pts[0] = (cx + w / 2, by)
    pts[-1] = (cx - w / 2, by)
    _poly(ctx, pts, col, outline)
    if abs(lx) > 0.05:
        half = [p for k, p in enumerate(pts) if (k >= n // 2 if lx > 0 else k <= n // 2)]
        _poly(ctx, half, _shade(col, 0.62), outline=False)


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
        for _ in range(70):
            x = rng.random() * W
            y = rng.random() * hz * 0.85
            tw = 0.6 + 0.4 * math.sin(t * 2 + x)
            _set(ctx, (1, 1, 0.95), c["stars"] * tw * rng.uniform(0.4, 1.0))
            ctx.arc(x, y, 1.2 + rng.random() * 0.8, 0, math.tau)
            ctx.fill()
    # mây trôi chậm
    cloud_c = _mix((1, 1, 1), c["hz"], 0.35)
    for fx, fy, s in CLOUDS:
        x = ((fx * W + t * 14 * s) % (W * 1.4)) - W * 0.2
        y = fy * H
        ctx.new_sub_path()
        for dx, dy, r in ((0, 0, 26), (28, -10, 32), (60, 0, 24), (-26, 4, 18)):
            ctx.new_sub_path()
            ctx.arc(x + dx * s, y + dy * s, r * s, 0, math.tau)
        _set(ctx, cloud_c, 0.75 if c["stars"] < 0.5 else 0.25)
        ctx.fill()
    # mặt trời / mặt trăng: nguồn sáng chính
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
    # hai dãy núi ven biển (xa hơn thì nhạt và mờ hơn)
    for amp, ph, k in ((0.10, 0.4, 0.55), (0.075, 2.1, 1.0)):
        col = _mix(c["far"], c["hz"], 0.25 if k < 1 else 0.05)
        col = _shade(col, 0.9 if k < 1 else 1.0)
        pts = [(-40, hz + 2)]
        x = -40.0
        while x <= W + 40:
            pts.append((x, hz - _ridge(x + ox * k, H, amp, ph)))
            x += 14
        pts.append((W + 40, hz + 2))
        _poly(ctx, pts, col, lw=1.2)


def _draw_mid(ctx, W, H, c, t, ox):
    hz = _hz(H)
    bot = H * 0.80
    lx = _lx(c)
    # sóng: các dải từ xa đến gần, dải dưới che dải trên
    N = 7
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
            x += 12
        _poly(ctx, top + [(W + 20, H + 10), (-20, H + 10)], col, outline=False)
        ctx.move_to(*top[0])
        for p in top[1:]:
            ctx.line_to(*p)
        _set(ctx, _mix(col, c["hz"], 0.5), 0.55)
        ctx.set_line_width(1.4 + f)
        ctx.stroke()
    # vệt phản chiếu mặt trời trên mặt nước
    if c["sun_on"]:
        rng = random.Random(11)
        sx = c["sun_x"] * W
        for _ in range(45):
            fr = rng.random() ** 1.5
            y = hz + (bot - hz) * fr
            w = (6 + 30 * fr) * rng.uniform(0.5, 1.0)
            x = sx + rng.uniform(-1, 1) * (10 + 70 * fr)
            ctx.save()
            ctx.translate(x, y)
            ctx.scale(w, 1.6)
            ctx.arc(0, 0, 1, 0, math.tau)
            ctx.restore()
            _set(ctx, c["sun"], 0.55 * c["glow"] * (1 - fr * 0.6))
            ctx.fill()
    # ghềnh đá xa (lặp theo chu kỳ TILE, nhân thị sai 25%)
    for i in range(math.floor(ox / TILE) - 1, math.floor((ox + W) / TILE) + 2):
        r = random.Random(900 + i)
        for _ in range(2):
            sx = i * TILE + r.uniform(0, TILE) - ox
            if -300 < sx < W + 300:
                by = hz + H * (0.04 + 0.03 * r.random())
                _rock(ctx, sx, by, 120 + r.uniform(0, 140), H * (0.05 + 0.04 * r.random()),
                      _stone(c, 0.9), lx, r, 0.3)
    _draw_turtle(ctx, W, H, c, t, ox)


def _draw_turtle(ctx, W, H, c, t, ox):
    """Rùa vàng trồi lên mặt biển theo nhịp chậm; ẩn hoàn toàn khi e thấp."""
    e = 0.5 + 0.5 * math.sin(t * 0.5)
    if e < 0.04:
        return
    sx = 0.64 * W - ox
    base = _hz(H) + H * 0.07
    rise = 40 * _sm(e)
    cy = base - rise
    alpha = _sm((e - 0.04) * 4)
    ctx.save()
    ctx.push_group()
    # hào quang vàng
    gl = cairo.RadialGradient(sx, cy - 20, 5, sx, cy - 20, 110)
    gl.add_color_stop_rgba(0, *GOLD, 0.45)
    gl.add_color_stop_rgba(1, *GOLD, 0.0)
    ctx.arc(sx, cy - 20, 110, 0, math.tau)
    ctx.set_source(gl)
    ctx.fill()
    # vòng sóng dưới chân
    ctx.save()
    ctx.translate(sx, base + 2)
    ctx.scale(1, 0.25)
    ctx.arc(0, 0, 60 + 8 * math.sin(t * 2), 0, math.tau)
    ctx.restore()
    _set(ctx, (1, 1, 0.95), 0.5)
    ctx.set_line_width(2)
    ctx.stroke()
    # chân chèo
    _poly(ctx, [(sx - 20, cy - 2), (sx - 44, cy + 10), (sx - 32, cy + 15), (sx - 8, cy + 4)],
          _shade(GOLD, 0.85))
    _poly(ctx, [(sx + 20, cy - 2), (sx + 40, cy + 10), (sx + 30, cy + 14), (sx + 8, cy + 4)],
          _shade(GOLD, 0.85))
    # mai rùa (nửa elip) + họa tiết lục giác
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
    # đầu
    _circle_fill(ctx, sx + 42, cy - 4, 9, _shade(GOLD, 0.92))
    _circle_fill(ctx, sx + 45, cy - 6, 1.6, OUTLINE)
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


def _circle_fill(ctx, x, y, r, col):
    ctx.arc(x, y, r, 0, math.tau)
    _set(ctx, col)
    ctx.fill_preserve()
    _set(ctx, OUTLINE)
    ctx.set_line_width(1.4)
    ctx.stroke()


def _draw_near(ctx, W, H, c, t, ox):
    lx = _lx(c)
    sand_y = H * 0.90
    sand = _sand(c)
    # bãi cát phía dưới
    pts = []
    x = -20.0
    while x <= W + 20:
        pts.append((x, sand_y + 5 * math.sin(x * 0.011 + 0.5)))
        x += 40
    _poly(ctx, pts + [(W + 20, H + 10), (-20, H + 10)], sand)
    # bọt sóng liếm mép cát
    ctx.move_to(-20, sand_y - 6)
    for xx in range(-20, int(W) + 40, 40):
        ctx.line_to(xx, sand_y - 6 + 2 * math.sin(t * 1.5 + xx * 0.02))
    _set(ctx, (1, 1, 0.97), 0.6)
    ctx.set_line_width(3)
    ctx.stroke()
    # đá tiền cảnh: chỉ ở hai mép (x < 20% và x > 80%), giữa trống cho nhân vật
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
    for sx, by, w, h, _r in rocks:
        _rock(ctx, sx, by, w, h, _stone(c, 1.0), lx, random.Random(int(sx) & 0xFFFF), 1.0, False)
    for sx, by, w, h, r in rocks:
        _rock(ctx, sx, by, w, h, _stone(c, 1.0), lx, r, 1.0)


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
