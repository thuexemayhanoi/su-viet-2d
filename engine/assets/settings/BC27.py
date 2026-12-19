# -*- coding: utf-8 -*-
"""BC27 – Khâm Châu, bến biển (preset sea, ban ngày).
Bối cảnh cắt giấy 2 chiều sâu bằng pycairo. Lớp: sky (trời), far (đồi xa),
mid (biển, thành Khâm Châu, thuyền), near (bến gỗ, đạo cụ hai mép).
Chỉ dùng math, random.Random(seed) cố định và cairo. Không đọc file, không mạng."""
import math
import random
import cairo

META = {"id": "BC27", "ten": "Khâm Châu – bến biển", "layers": ["sky", "far", "mid", "near"]}

TAU = math.tau
OUTLINE = (0.10, 0.07, 0.05)
PARALLAX = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}
PERIOD = 1.8

TOD = {
    "dawn": dict(top=(0.30, 0.38, 0.56), bot=(0.98, 0.72, 0.55), sun=(1.0, 0.62, 0.36),
                 sx=0.10, sy=0.46, r=0.045, glow=0.55, k=1.5, sh_a=0.22,
                 sea=((0.36, 0.48, 0.52), (0.20, 0.30, 0.38)), hill=(0.40, 0.48, 0.48),
                 wall=(0.66, 0.58, 0.48), roof=(0.22, 0.24, 0.30), cloud=(1.0, 0.86, 0.76),
                 leaf=(0.30, 0.40, 0.32), tint=None, ta=0.0),
    "morning": dict(top=(0.42, 0.66, 0.86), bot=(0.88, 0.93, 0.95), sun=(1.0, 0.94, 0.74),
                    sx=0.18, sy=0.20, r=0.045, glow=0.45, k=0.7, sh_a=0.22,
                    sea=((0.30, 0.56, 0.66), (0.14, 0.34, 0.46)), hill=(0.36, 0.52, 0.46),
                    wall=(0.80, 0.74, 0.64), roof=(0.20, 0.24, 0.30), cloud=(1.0, 1.0, 0.98),
                    leaf=(0.26, 0.46, 0.30), tint=None, ta=0.0),
    "noon": dict(top=(0.34, 0.62, 0.90), bot=(0.80, 0.90, 0.96), sun=(1.0, 0.98, 0.90),
                 sx=0.50, sy=0.07, r=0.040, glow=0.40, k=0.25, sh_a=0.26,
                 sea=((0.26, 0.58, 0.68), (0.12, 0.36, 0.48)), hill=(0.34, 0.52, 0.44),
                 wall=(0.84, 0.78, 0.68), roof=(0.20, 0.24, 0.30), cloud=(1.0, 1.0, 1.0),
                 leaf=(0.24, 0.44, 0.28), tint=None, ta=0.0),
    "dusk": dict(top=(0.28, 0.27, 0.46), bot=(0.96, 0.52, 0.30), sun=(1.0, 0.50, 0.22),
                 sx=0.88, sy=0.46, r=0.050, glow=0.60, k=1.6, sh_a=0.24,
                 sea=((0.42, 0.36, 0.44), (0.20, 0.22, 0.32)), hill=(0.36, 0.34, 0.42),
                 wall=(0.70, 0.56, 0.46), roof=(0.22, 0.20, 0.28), cloud=(1.0, 0.70, 0.52),
                 leaf=(0.26, 0.30, 0.28), tint=(0.40, 0.25, 0.30), ta=0.10),
    "night": dict(top=(0.03, 0.05, 0.13), bot=(0.10, 0.14, 0.26), sun=(0.82, 0.86, 0.96),
                  sx=0.80, sy=0.16, r=0.030, glow=0.20, k=0.5, sh_a=0.10,
                  sea=((0.10, 0.18, 0.28), (0.04, 0.08, 0.14)), hill=(0.14, 0.18, 0.24),
                  wall=(0.46, 0.44, 0.44), roof=(0.12, 0.14, 0.20), cloud=(0.36, 0.40, 0.52),
                  leaf=(0.10, 0.16, 0.16), tint=(0.08, 0.12, 0.28), ta=0.42),
}


# ---------------------------------------------------------------- tiện ích
def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _shade(rgb, f):
    return tuple(max(0.0, min(1.0, v * f)) for v in rgb)


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _poly(ctx, pts, rgb, outline=True, lw=1.8, a=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _c(ctx, rgb, a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _rect(ctx, x, y, w, h, rgb, outline=True, lw=1.8, a=1.0):
    _poly(ctx, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], rgb, outline, lw, a)


def _circle(ctx, x, y, r, rgb, outline=False, lw=1.5, a=1.0):
    ctx.arc(x, y, r, 0, TAU)
    _c(ctx, rgb, a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _line(ctx, p, q, w, rgb, a=1.0):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(w)
    _c(ctx, rgb, a)
    ctx.move_to(*p)
    ctx.line_to(*q)
    ctx.stroke()


def _shift(cam, W, f):
    """Độ lệch thị sai (px). 40 m trên bề rộng màn hình là hệ quy chiếu cam."""
    return cam * W / 40.0 * f


def _copies(ctx, fn, dx, period, W, *args):
    """Vẽ cụm lặp ở k = -1, 0, 1; bỏ qua bản sao nằm ngoài khung (tiết kiệm thời gian)."""
    for k in (-1, 0, 1):
        x = dx + k * period
        if x < -1.0 * W or x > 2.0 * W:
            continue
        ctx.save()
        ctx.translate(x, 0)
        fn(ctx, *args)
        ctx.restore()


def _light(pal):
    """-1: nguồn sáng bên trái (mặt tối ở phải); +1: bên phải."""
    return -1.0 if pal["sx"] < 0.5 else 1.0


def _cast(ctx, pal, x, y, w, h, W, u):
    """Bóng đổ trên mặt đất (y là đường chân), hướng ngược nguồn sáng."""
    dx = -_light(pal) * min(pal["k"] * h, W * 0.22)
    _poly(ctx, [(x - w / 2, y), (x + w / 2, y), (x + w / 2 + dx, y + 5 * u), (x - w / 2 + dx, y + 5 * u)],
          (0, 0, 0), outline=False, a=pal["sh_a"])
    _poly(ctx, [(x - w / 2, y), (x + w / 2, y), (x + w / 2 + 0.3 * dx, y + 2.5 * u), (x - w / 2 + 0.3 * dx, y + 2.5 * u)],
          (0, 0, 0), outline=False, a=pal["sh_a"] * 1.4)


def _block(ctx, pal, x, y, w, h, rgb, lw=1.8):
    """Khối đứng (x trái, y đáy). Dải tối ở phía khuất sáng, mặt sáng là màu gốc."""
    d = w * 0.22
    _rect(ctx, x, y - h, w, h, rgb, outline=False)
    if _light(pal) < 0:
        _rect(ctx, x + w - d, y - h, d, h, _shade(rgb, 0.68), outline=False)
    else:
        _rect(ctx, x, y - h, d, h, _shade(rgb, 0.68), outline=False)
    _rect(ctx, x, y - h, w, h, rgb, outline=True, lw=lw, a=0.0)


def _roof(ctx, cx, y, w, hh, rgb):
    """Mái ngói cong hai đầu đao. y là đường gối mái, đỉnh nóc ở y - hh."""
    hw = w / 2
    ctx.move_to(cx - hw - 0.20 * w, y - 0.45 * hh)
    ctx.curve_to(cx - hw, y - 0.85 * hh, cx - hw * 0.6, y - hh, cx, y - hh)
    ctx.curve_to(cx + hw * 0.6, y - hh, cx + hw, y - 0.85 * hh, cx + hw + 0.20 * w, y - 0.45 * hh)
    ctx.line_to(cx + hw, y - 0.30 * hh)
    ctx.curve_to(cx + hw * 0.6, y - 0.68 * hh, cx - hw * 0.6, y - 0.68 * hh, cx - hw, y - 0.30 * hh)
    ctx.close_path()
    _c(ctx, rgb)
    ctx.fill_preserve()
    ctx.set_line_width(1.8)
    _c(ctx, OUTLINE)
    ctx.stroke()
    _line(ctx, (cx - hw * 0.5, y - hh * 0.97), (cx + hw * 0.5, y - hh * 0.97), 2.0, _shade(rgb, 1.5), 0.8)
    for i in range(1, 4):
        xx = cx - hw + i * w / 4
        _line(ctx, (xx, y - 0.35 * hh), (xx, y - 0.62 * hh), 1.0, _shade(rgb, 0.6), 0.6)


def _tree(ctx, pal, x, base, h, u, kind=0):
    """Cây: kind 0 = bách (tháp nhọn), 1 = đa (tán tròn có thân)."""
    leaf = pal["leaf"]
    trunk = (0.30, 0.20, 0.12)
    _line(ctx, (x, base), (x, base - 0.35 * h), 3 * u, trunk)
    if kind == 0:
        _poly(ctx, [(x - 0.22 * h, base - 0.25 * h), (x + 0.22 * h, base - 0.25 * h), (x, base - h)], leaf)
        _poly(ctx, [(x - 0.14 * h, base - 0.5 * h), (x + 0.14 * h, base - 0.5 * h), (x, base - 0.85 * h)],
              _shade(leaf, 1.12), lw=1.2)
        _poly(ctx, [(x, base - h), (x + 0.22 * h, base - 0.25 * h), (x + 0.04 * h, base - 0.25 * h)],
              _shade(leaf, 0.66), outline=False)
    else:
        for dx, dy, r in ((-0.22, -0.55, 0.26), (0.20, -0.58, 0.24), (0.0, -0.78, 0.28), (0.02, -0.42, 0.30)):
            _circle(ctx, x + dx * h, base + dy * h, r * h, leaf, outline=True, lw=1.4)
        _circle(ctx, x + 0.12 * h, base - 0.62 * h, 0.14 * h, _shade(leaf, 0.66), outline=False, a=0.5)
    _cast(ctx, pal, x, base, 0.5 * h, h, 1600, u)


def _tower(ctx, pal, x, base, w, h, u):
    """Lầu cổng hai tầng mái, cờ đỏ viền vàng (phong cách phương Bắc, không chữ)."""
    wall, roof = pal["wall"], pal["roof"]
    _cast(ctx, pal, x + w / 2, base, w * 1.3, h, 1600, u)
    _block(ctx, pal, x, base, w, h, wall)
    _rect(ctx, x + w * 0.30, base - h * 0.62, w * 0.40, h * 0.42, (0.10, 0.07, 0.05), lw=1.2)
    _rect(ctx, x + w * 0.30, base - h * 0.30, w * 0.40, h * 0.12, (0.10, 0.07, 0.05), lw=1.2)
    _rect(ctx, x + w * 0.08, base - h * 0.80, w * 0.14, h * 0.12, (0.16, 0.12, 0.09), lw=1.0)
    _rect(ctx, x + w * 0.78, base - h * 0.80, w * 0.14, h * 0.12, (0.16, 0.12, 0.09), lw=1.0)
    _roof(ctx, x + w / 2, base - h, w * 1.45, h * 0.20, roof)
    _roof(ctx, x + w / 2, base - h - h * 0.20, w * 1.05, h * 0.16, roof)
    pole = (x + w / 2, base - h - h * 0.36)
    _line(ctx, pole, (pole[0], pole[1] - 46 * u), 2.5 * u, (0.30, 0.20, 0.12))
    flag = [(pole[0], pole[1] - 44 * u), (pole[0] + 34 * u, pole[1] - 40 * u),
            (pole[0] + 30 * u, pole[1] - 24 * u), (pole[0], pole[1] - 26 * u)]
    _poly(ctx, flag, (0.62, 0.12, 0.10), lw=1.2)
    _line(ctx, flag[1], flag[2], 1.4, (0.95, 0.75, 0.25))


def _wall(ctx, pal, x0, x1, base, h):
    """Tường thành gạch: lỗ châu mai, mạch gạch, cổng vòm ở giữa."""
    wall = pal["wall"]
    _cast(ctx, pal, (x0 + x1) / 2, base, x1 - x0, h * 0.4, 1600, 1.0)
    _rect(ctx, x0, base - h, x1 - x0, h, wall)
    for r in range(1, 6):
        yy = base - h + r * h / 6
        _line(ctx, (x0, yy), (x1, yy), 1.0, _shade(wall, 0.70), 0.7)
    n = max(2, int((x1 - x0) / (h * 0.30)))
    step = (x1 - x0) / n
    for i in range(0, n, 2):
        _rect(ctx, x0 + i * step, base - h - h * 0.12, step, h * 0.12, wall)
    for i in range(1, n, 3):
        _rect(ctx, x0 + i * step + step * 0.3, base - h * 0.80, step * 0.4, h * 0.18, (0.16, 0.12, 0.09), outline=False)
    cx = (x0 + x1) / 2
    _rect(ctx, cx - h * 0.12, base - h * 0.42, h * 0.24, h * 0.42, (0.16, 0.12, 0.09), outline=False)
    _circle(ctx, cx, base - h * 0.42, h * 0.12, (0.16, 0.12, 0.09))


def _houses(ctx, pal, x0, base, n, seed, u):
    rng = random.Random(seed)
    for i in range(n):
        w = (34 + rng.random() * 24) * u
        h = (40 + rng.random() * 40) * u
        x = x0 + i * 52 * u
        _cast(ctx, pal, x + w / 2, base, w, h, 1600, u)
        _block(ctx, pal, x, base, w, h, _shade(pal["wall"], 0.92 + 0.1 * rng.random()), lw=1.4)
        _rect(ctx, x + w * 0.35, base - h * 0.45, w * 0.3, h * 0.25, (0.12, 0.09, 0.07), outline=False)
        _roof(ctx, x + w / 2, base - h, w * 1.3, h * 0.30, pal["roof"])


def _junk(ctx, pal, x, base, s):
    """Thuyền buồm Hán: thân gỗ, cột buồm, buồm đỏ nâu có nẹp."""
    hull = (0.36, 0.22, 0.14)
    L = 120 * s
    _poly(ctx, [(x - L / 2, base - 18 * s), (x + L / 2, base - 22 * s),
                (x + L / 2 - 14 * s, base + 6 * s), (x - L / 2 + 14 * s, base + 6 * s)], hull)
    _line(ctx, (x, base - 20 * s), (x, base - 150 * s), 3 * s, hull)
    sail = (0.70, 0.22, 0.14)
    _poly(ctx, [(x + 2 * s, base - 140 * s), (x + 58 * s, base - 42 * s),
                (x + 50 * s, base - 26 * s), (x + 2 * s, base - 26 * s)], sail, lw=1.4)
    for j in range(1, 4):
        yy = base - 140 * s + j * 28 * s
        _line(ctx, (x + 2 * s, yy), (x + 52 * s, yy + 14 * s), 1.0 * s, _shade(sail, 0.6), 0.8)


# ---------------------------------------------------------------- lớp
def _layer_sky(ctx, W, H, t, cam, pal, u):
    g = cairo.LinearGradient(0, 0, 0, H * 0.6)
    g.add_color_stop_rgb(0, *pal["top"])
    g.add_color_stop_rgb(1, *pal["bot"])
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()
    sx, sy, R = pal["sx"] * W, pal["sy"] * H, pal["r"] * H
    if pal is TOD["night"]:
        rng = random.Random(5)
        for _ in range(70):
            x, y = rng.random() * W, rng.random() * H * 0.5
            tw = 0.6 + 0.4 * math.sin(t * 2.0 + x)
            _circle(ctx, x, y, (0.8 + rng.random()) * u, (1, 1, 0.95), a=0.8 * tw)
    gl = cairo.RadialGradient(sx, sy, R * 0.5, sx, sy, R * 7)
    gl.add_color_stop_rgba(0, pal["sun"][0], pal["sun"][1], pal["sun"][2], pal["glow"])
    gl.add_color_stop_rgba(1, pal["sun"][0], pal["sun"][1], pal["sun"][2], 0.0)
    ctx.set_source(gl)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()
    _circle(ctx, sx, sy, R, pal["sun"])
    rng = random.Random(21)
    for _ in range(6):
        bx, by = rng.random(), 0.06 + rng.random() * 0.26
        sc, spd = (0.8 + rng.random() * 0.8) * u, 4 + rng.random() * 6
        x = (bx * W + t * spd * u) % (1.4 * W) - 0.2 * W
        body = pal["cloud"]
        under = _shade(body, 0.82)
        for dx, dy, r in ((-40, 0, 26), (0, -12, 34), (38, 2, 24)):
            _circle(ctx, x + dx * sc, by * H + dy * sc, r * sc, body, outline=True, lw=1.4)
        _rect(ctx, x - 60 * sc, by * H + 4 * sc, 120 * sc, 10 * sc, under, outline=False)
    if pal is not TOD["night"]:
        for i in range(3):
            bx = (0.2 + 0.25 * i + 0.02 * t * (1 + i * 0.2)) % 1.0 * W
            by = (0.14 + 0.04 * i) * H
            _line(ctx, (bx - 12 * u, by), (bx - 4 * u, by + 4 * u), 1.6 * u, OUTLINE)
            _line(ctx, (bx - 4 * u, by + 4 * u), (bx, by), 1.6 * u, OUTLINE)


def _layer_far(ctx, W, H, t, cam, pal, u):
    dx = _shift(cam, W, PARALLAX["far"])
    hz = 0.52 * H
    haze = _mix(pal["hill"], pal["bot"], 0.38)
    rng = random.Random(27)
    ph1, ph2 = rng.random() * TAU, rng.random() * TAU
    ctx.save()
    ctx.translate(dx, 0)
    for layer, (amp, col, ph, base_y) in enumerate(((0.10, haze, ph1, hz), (0.06, _mix(haze, pal["top"], 0.3), ph2, hz - 0.03 * H))):
        pts = [(-W, base_y)]
        for i in range(0, int(W * 2.4) + 1, 24):
            x = -W * 0.7 + i
            y = base_y - amp * H * (0.5 + 0.5 * math.sin(x / (W * 0.23) + ph) * math.cos(x / (W * 0.11) + layer))
            pts.append((x, y))
        pts.append((2 * W, base_y))
        _poly(ctx, pts, col, outline=False)
    for i in range(5):
        x = (0.05 + i * 0.19) * W
        _block(ctx, pal, x, 0.50 * H, 18 * u, 26 * u, _shade(pal["wall"], 0.75), lw=1.0)
        _roof(ctx, x + 9 * u, 0.50 * H - 26 * u, 30 * u, 8 * u, _shade(pal["roof"], 1.2))
    for i in range(9):
        x = (0.02 + i * 0.12) * W
        _tree(ctx, pal, x, 0.53 * H, (18 + 6 * (i % 3)) * u, u, kind=i % 2)
    ctx.restore()
    _ambient(ctx, W, H, pal)


def _sea(ctx, W, H, t, pal, y0, y1, u):
    top, bot = pal["sea"]
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgb(0, *top)
    g.add_color_stop_rgb(1, *bot)
    ctx.set_source(g)
    ctx.rectangle(-W, y0, 3 * W, y1 - y0)
    ctx.fill()
    rng = random.Random(33)
    for i in range(90):
        fy = rng.random()
        y = y0 + (y1 - y0) * fy ** 1.3
        x = rng.random() * 2 * W - 0.5 * W
        ln = (10 + 40 * fy) * u
        x += math.sin(t * 1.5 + i) * 4 * u
        _line(ctx, (x, y), (x + ln, y), (1.0 + fy) * u, _shade(bot, 1.35), 0.55)
    sx = pal["sx"] * W
    for j in range(16):
        y = y0 + j * (y1 - y0) / 16 + 6 * u
        a = 0.35 + 0.35 * math.sin(t * 3 + j * 1.7)
        w = (30 - j * 1.4) * u
        _line(ctx, (sx - w / 2 + math.sin(t + j) * 5 * u, y), (sx + w / 2, y), 2.0 * u, pal["sun"], max(0.0, a) * 0.6)


def _layer_mid(ctx, W, H, t, cam, pal, u):
    dx = _shift(cam, W, PARALLAX["mid"])
    ctx.save()
    ctx.translate(dx, 0)
    _sea(ctx, W, H, t, pal, 0.52 * H, 0.90 * H, u)
    _copies(ctx, _city, 0, PERIOD * W, W, pal, W, H, u)
    _copies(ctx, _harbor_ships, 0, PERIOD * W, W, pal, W, H, u, t)
    ctx.restore()
    _ambient(ctx, W, H, pal)


def _city(ctx, pal, W, H, u):
    base = 0.60 * H
    _houses(ctx, pal, -0.12 * W, base - 4 * u, 9, 44, u)
    _wall(ctx, pal, -0.12 * W, 0.46 * W, base, 62 * u)
    _tower(ctx, pal, -0.10 * W, base - 4 * u, 70 * u, 110 * u, u)
    _tower(ctx, pal, 0.22 * W, base - 4 * u, 84 * u, 128 * u, u)
    _tree(ctx, pal, 0.50 * W, base + 2 * u, 90 * u, u, kind=1)
    _tree(ctx, pal, 0.56 * W, base + 4 * u, 70 * u, u, kind=0)


def _harbor_ships(ctx, pal, W, H, u, t):
    bob = math.sin(t * 1.1) * 2 * u
    _junk(ctx, pal, 0.60 * W, 0.74 * H + bob, 1.0 * u)
    _junk(ctx, pal, 0.84 * W, 0.70 * H - bob, 0.7 * u)


def _layer_near(ctx, W, H, t, cam, pal, u):
    dx = _shift(cam, W, PARALLAX["near"])
    yd = 0.90 * H
    ctx.save()
    ctx.translate(dx, 0)
    _rect(ctx, -W, 0.955 * H, 3 * W, 0.045 * H, (0.10, 0.22, 0.26), outline=False)
    for i in range(8):
        _line(ctx, (-W + i * 0.31 * W, 0.97 * H + math.sin(t + i) * 2 * u),
              (-W + i * 0.31 * W + 60 * u, 0.97 * H), 1.2 * u, (0.20, 0.36, 0.40), 0.6)
    for i in range(-2, 16):
        x = i * 0.13 * W
        _rect(ctx, x, yd + 0.035 * H, 0.022 * W, 0.92 * H - yd, (0.24, 0.17, 0.11), lw=1.4)
    _rect(ctx, -W, yd, 3 * W, 0.035 * H, (0.52, 0.37, 0.22), lw=2.0)
    for i in range(-2, 40):
        _line(ctx, (-W + i * 0.025 * W, yd + 3 * u), (-W + i * 0.025 * W + 8 * u, yd + 3 * u), 1, (0.34, 0.24, 0.14), 0.6)
    _mooring_left(ctx, pal, W, H, u, yd)
    _mooring_right(ctx, pal, W, H, u, yd)
    _barrels(ctx, pal, W, H, u, yd)
    ctx.restore()
    _ambient(ctx, W, H, pal)


def _barrel(ctx, pal, x, base, r, u):
    """Thùng gỗ đứng, có hai đai sắt."""
    _cast(ctx, pal, x, base, 2 * r, 2 * r, 1600, u)
    wood = (0.50, 0.36, 0.22)
    _poly(ctx, [(x - r, base), (x - r * 1.08, base - r), (x - r, base - 2 * r), (x + r, base - 2 * r),
                (x + r * 1.08, base - r), (x + r, base)], wood, lw=1.4)
    for yy in (base - 0.3 * r, base - 1.7 * r):
        _line(ctx, (x - r * 1.05, yy), (x + r * 1.05, yy), 1.6 * u, (0.30, 0.30, 0.32))


def _barrels(ctx, pal, W, H, u, yd):
    """Đạo cụ bến giữa: thùng, bao hàng, cuộn dây neo, thang gỗ."""
    _barrel(ctx, pal, 0.28 * W, yd, 12 * u, u)
    _barrel(ctx, pal, 0.295 * W, yd, 10 * u, u)
    _sack = (0.74, 0.66, 0.46)
    _poly(ctx, [(0.36 * W, yd), (0.36 * W + 30 * u, yd), (0.36 * W + 28 * u, yd - 26 * u),
                (0.36 * W + 4 * u, yd - 24 * u)], _sack, lw=1.4)
    _line(ctx, (0.36 * W + 6 * u, yd - 14 * u), (0.36 * W + 26 * u, yd - 13 * u), 1.0, _shade(_sack, 0.6), 0.8)
    for i in range(4):
        cx, cy = 0.66 * W + 14 * u * (i % 2), yd - 5 * u - i * 6 * u
        _circle(ctx, cx, cy, 10 * u, (0.72, 0.62, 0.40), outline=True, lw=1.2)
        _circle(ctx, cx, cy, 4 * u, (0.45, 0.34, 0.20), outline=False)
    _line(ctx, (0.50 * W, yd), (0.50 * W + 4 * u, yd - 60 * u), 2 * u, (0.30, 0.22, 0.14))
    _line(ctx, (0.50 * W + 4 * u, yd - 60 * u), (0.53 * W, yd - 58 * u), 2 * u, (0.30, 0.22, 0.14))
    _cast(ctx, pal, 0.52 * W, yd, 40 * u, 60 * u, W, u)


def _mooring_left(ctx, pal, W, H, u, yd):
    """Cụm bến trái (chỉ ở mép 0–18% W): thùng gỗ, cột đèn lồng."""
    x0 = 0.03 * W
    _cast(ctx, pal, x0 + 0.07 * W / 2, yd, 0.07 * W, 0.09 * H, W, u)
    _block(ctx, pal, x0, yd, 0.07 * W, 0.09 * H, (0.56, 0.40, 0.24))
    _block(ctx, pal, x0 + 0.01 * W, yd - 0.09 * H, 0.055 * W, 0.07 * H, (0.48, 0.34, 0.20))
    _line(ctx, (0.015 * W, yd), (0.015 * W, 0.30 * H), 4 * u, (0.26, 0.18, 0.11))
    _line(ctx, (0.015 * W, 0.30 * H), (0.045 * W, 0.30 * H), 3 * u, (0.26, 0.18, 0.11))
    _circle(ctx, 0.045 * W, 0.30 * H + 26 * u, 16 * u, (0.70, 0.12, 0.10), outline=True, lw=1.5)
    _circle(ctx, 0.045 * W, 0.30 * H + 26 * u, 6 * u, (1.0, 0.78, 0.30), a=0.9)


def _mooring_right(ctx, pal, W, H, u, yd):
    """Cụm bến phải (mép 84–98% W): thùng, cuộn dây thừng, cọc neo."""
    x0 = 0.87 * W
    _cast(ctx, pal, x0 + 0.04 * W, yd, 0.08 * W, 0.07 * H, W, u)
    _block(ctx, pal, x0, yd, 0.08 * W, 0.07 * H, (0.60, 0.44, 0.26))
    for i in range(3):
        cx, cy = 0.935 * W, yd - 6 * u - i * 5 * u
        _poly(ctx, [(cx - 22 * u, cy), (cx + 22 * u, cy), (cx + 22 * u, cy - 4 * u), (cx - 22 * u, cy - 4 * u)],
              (0.82, 0.74, 0.52), lw=1.2)
    _rect(ctx, 0.815 * W, yd - 26 * u, 10 * u, 26 * u, (0.24, 0.18, 0.12))


def _ambient(ctx, W, H, pal):
    if pal["tint"] is not None:
        _c(ctx, pal["tint"], pal["ta"])
        ctx.rectangle(-W, -H, 3 * W, 3 * H)
        ctx.fill()


# ---------------------------------------------------------------- API
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC27 vào ctx (cairo), khung W x H pixel.
    layer: sky | far | mid | near | all. cam_x: độ lệch máy quay (m).
    tod: dawn | morning | noon | dusk | night."""
    pal = TOD.get(tod, TOD["morning"])
    pal = dict(pal, tod=tod)
    u = H / 720.0
    fns = {"sky": _layer_sky, "far": _layer_far, "mid": _layer_mid, "near": _layer_near}
    order = ["sky", "far", "mid", "near"] if layer == "all" else [layer]
    for name in order:
        if name not in fns:
            continue
        ctx.save()
        ctx.rectangle(0, 0, W, H)
        ctx.clip()
        fns[name](ctx, W, H, t, cam_x, pal, u)
        ctx.restore()
