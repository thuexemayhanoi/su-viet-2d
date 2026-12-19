# -*- coding: utf-8 -*-
"""BC35 – Thảo nguyên Mông Cổ (settings, preset steppe, phim P21).
Bối cảnh cắt giấy 2D có chiều sâu, ngày gió: cỏ đung đưa, mây trôi,
lều nỉ và cờ đuôi ngựa phấp phới. Chỉ dùng math, random.Random cục bộ
(seed cố định) và ctx cairo truyền vào. Không đọc file, không mạng.
Thị sai theo cam_x (m): far 5%, mid 25%, near 100%."""
import math
import random

META = {"id": "BC35", "ten": "Thảo nguyên Mông Cổ", "layers": ["sky", "far", "mid", "near"]}

TAU = math.tau
PPM = 6.0                                   # pixel trên mét
PARALLAX = {"far": 0.05, "mid": 0.25, "near": 1.0}
PW = {"far": 2400.0, "mid": 1600.0, "near": 1200.0}   # chu kỳ lặp từng lớp (px)
OUTLINE = (0.10, 0.07, 0.05)
WIND = 1.0                                  # ngày gió: hệ số gió

# sky: (màu trên, màu dưới); sx: vị trí mặt trời/trăng theo chiều ngang (0..1)
# elev: độ cao mặt trời (0 chân trời .. 1 đỉnh); amb/a_amb: ánh sáng môi trường
TOD = {
    "dawn":    dict(sky=((0.98, 0.78, 0.62), (0.66, 0.74, 0.88)), sun=(1.0, 0.70, 0.42),
                    sx=0.10, elev=0.12, amb=(1.0, 0.75, 0.60), a_amb=0.10, moon=False),
    "morning": dict(sky=((0.55, 0.75, 0.95), (0.90, 0.94, 0.98)), sun=(1.0, 0.95, 0.80),
                    sx=0.25, elev=0.40, amb=(1.0, 1.0, 1.0), a_amb=0.0, moon=False),
    "noon":    dict(sky=((0.36, 0.64, 0.95), (0.86, 0.93, 1.0)), sun=(1.0, 1.0, 0.92),
                    sx=0.50, elev=0.95, amb=(1.0, 1.0, 1.0), a_amb=0.0, moon=False),
    "dusk":    dict(sky=((0.42, 0.34, 0.60), (0.98, 0.62, 0.38)), sun=(1.0, 0.60, 0.28),
                    sx=0.88, elev=0.12, amb=(1.0, 0.55, 0.35), a_amb=0.12, moon=False),
    "night":   dict(sky=((0.03, 0.04, 0.13), (0.15, 0.19, 0.34)), sun=(0.80, 0.85, 0.96),
                    sx=0.72, elev=0.55, amb=(0.25, 0.32, 0.60), a_amb=0.55, moon=True),
}

# Dữ liệu cố định, sinh một lần bằng Random(seed) cục bộ
_FAR = ((1, 0.55, 0.3), (2, 0.28, 1.7), (3, 0.14, 0.2), (7, 0.05, 2.4))
_MID = ((1, 0.50, 2.0), (2, 0.30, 0.7), (4, 0.12, 1.1))


def _gen():
    r = random.Random(1135)
    return {
        "stars": [(r.random(), r.random() * 0.5, 0.6 + r.random() * 1.4, r.random() * TAU)
                  for _ in range(90)],
        "clouds": [(r.uniform(0, 2400), r.uniform(0.07, 0.30), r.uniform(0.8, 1.3),
                    r.uniform(4.0, 9.0)) for _ in range(7)],
        "mid_tufts": [(r.uniform(0, PW["mid"]), r.uniform(0.7, 1.2)) for _ in range(160)],
        "yurts": [(240.0, 1.00), (720.0, 0.80), (1150.0, 1.10)],          # (wx, tỉ lệ)
        "banners": [(520.0, 0.95, 0.0), (1400.0, 0.80, 1.7)],             # (wx, tỉ lệ, pha)
        "blades": [(r.uniform(0, PW["near"]), r.uniform(0.92, 1.02),
                    r.uniform(14, 34), r.uniform(0, TAU)) for _ in range(120)],
    }


DATA = _gen()


# ---------------------------------------------------------------- tiện ích màu
def _clamp(v):
    return 0.0 if v < 0 else (1.0 if v > 1 else v)


def _lit(col, cfg):
    """Pha màu với ánh sáng môi trường của giờ trong ngày (đêm xanh và tối hơn)."""
    a = cfg["a_amb"]
    am = cfg["amb"]
    return tuple(_clamp(c * (1 - a) + c * am[i] * a * 1.15) for i, c in enumerate(col))


def _mix(a, b, t):
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))


def _rgb(ctx, c, al=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], al)


def _poly(ctx, pts, col, al=1.0, edge=None, lw=1.6):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _rgb(ctx, col, al)
    if edge is not None:
        ctx.fill_preserve()
        _rgb(ctx, edge)
        ctx.set_line_width(lw)
        ctx.stroke()
    else:
        ctx.fill()


def _circle(ctx, x, y, r, col, al=1.0):
    ctx.arc(x, y, r, 0, TAU)
    _rgb(ctx, col, al)
    ctx.fill()


def _copies(wx, off, pw, W, m=160):
    """Các bản sao lặp của một vật thể trong khung nhìn (cuộn vô hạn)."""
    base = (wx - off) % pw
    for k in (-1, 0, 1, 2):
        sx = base + k * pw
        if -m <= sx <= W + m:
            yield sx


def _offset(cam_x, layer):
    return cam_x * PPM * PARALLAX[layer]


# ---------------------------------------------------------------- địa hình
def _ridge(xw, pw, terms):
    return sum(a * math.sin(TAU * n * xw / pw + ph) for n, a, ph in terms)


def _far_y(xw, H):
    return H * 0.56 - H * 0.20 * min(1.0, max(0.0, 0.5 + _ridge(xw, PW["far"], _FAR)))


def _mid_y(xw, H):
    return H * 0.66 - H * 0.05 * _ridge(xw, PW["mid"], _MID)


# ---------------------------------------------------------------- trời
def _draw_sky(ctx, W, H, t, cfg):
    top, bot = cfg["sky"]
    n = 24
    band_h = H * 0.62 / n
    for i in range(n):
        c = _mix(top, bot, i / (n - 1))
        _rgb(ctx, c)
        ctx.rectangle(0, i * band_h, W, band_h + 1)
        ctx.fill()
    _rgb(ctx, _mix(bot, (1, 1, 1), 0.1))
    ctx.rectangle(0, H * 0.62, W, H * 0.4)
    ctx.fill()

    if cfg["moon"]:
        for sx, sy, sz, ph in DATA["stars"]:
            al = 0.55 + 0.35 * math.sin(t * 2.0 + ph)
            _circle(ctx, sx * W, sy * H * 1.2, sz, (1, 1, 0.95), al)
        mx, my = cfg["sx"] * W, H * 0.20
        _circle(ctx, mx, my, 44, (0.9, 0.9, 0.8), 0.10)
        _circle(ctx, mx, my, 30, (0.93, 0.93, 0.86))
        _circle(ctx, mx + 11, my - 7, 26, top, 1.0)   # khuyết để thành trăng lưỡi liềm
    else:
        sun = cfg["sun"]
        sxp = cfg["sx"] * W
        syp = H * (0.60 - 0.52 * cfg["elev"])
        for r, al in ((120, 0.08), (80, 0.14), (50, 0.25)):
            _circle(ctx, sxp, syp, r, sun, al)
        _circle(ctx, sxp, syp, 26, sun)

    # mây cắt giấy trôi theo gió (tái sử dụng hình tròn, viền nâu sẫm)
    cloud_fill = _lit((0.98, 0.97, 0.94), cfg)
    cloud_low = _lit((0.80, 0.80, 0.84), cfg)
    span = W + 600
    for cx, cy, sc, spd in DATA["clouds"]:
        x = (cx + t * spd * WIND) % span - 300
        y = cy * H
        parts = ((0, 0, 34), (34, -10, 26), (-30, -6, 24), (62, 4, 18))
        for ox, oy, r in parts:
            _circle(ctx, x + ox * sc, y + oy * sc, r * sc + 1.6, OUTLINE, 0.9)
        for ox, oy, r in parts:
            _circle(ctx, x + ox * sc, y + oy * sc, r * sc, cloud_fill)
        _poly(ctx, [(x - 30 * sc, y + 8 * sc), (x + 70 * sc, y + 8 * sc), (x + 70 * sc, y + 16 * sc),
                    (x - 30 * sc, y + 16 * sc)], cloud_low, al=0.9)


# ---------------------------------------------------------------- lớp xa
def _draw_far(ctx, W, H, cam_x, cfg):
    off = _offset(cam_x, "far")
    haze = cfg["sky"][1]
    col_a = _lit(_mix((0.52, 0.48, 0.55), haze, 0.45), cfg)
    col_b = _lit(_mix((0.62, 0.58, 0.62), haze, 0.60), cfg)
    for layer_col, shift, step in ((col_b, 0.0, 14), (col_a, 300.0, 18)):
        pts = []
        x = -20.0
        while x <= W + 20:
            pts.append((x, _far_y(x + off + shift, H)))
            x += step
        pts += [(W + 20, H), (-20, H)]
        _poly(ctx, pts, layer_col, edge=OUTLINE, lw=1.2)


# ---------------------------------------------------------------- lớp giữa
def _yurt(ctx, x, y, s, cfg, shade_right):
    felt = _lit((0.95, 0.93, 0.87), cfg)
    felt_sh = _lit((0.76, 0.72, 0.66), cfg)
    w, h = 130 * s, 92 * s
    # bóng đổ dài theo độ thấp của mặt trời
    if not cfg["moon"]:
        k = 0.4 + 1.3 * (1 - cfg["elev"])
        dx = (0.5 - cfg["sx"]) * 2 * h * k
        dark = _lit((0.20, 0.16, 0.10), cfg)
        _poly(ctx, [(x - w / 2, y), (x + w / 2, y), (x + w / 2 + dx, y + 0.10 * h),
                    (x - w / 2 + dx, y + 0.10 * h)], dark, al=0.30)

    def dome():
        ctx.move_to(x - w / 2, y)
        ctx.line_to(x - w / 2, y - h * 0.42)
        ctx.curve_to(x - w / 2, y - h * 0.95, x - w * 0.2, y - h, x, y - h)
        ctx.curve_to(x + w * 0.2, y - h, x + w / 2, y - h * 0.95, x + w / 2, y - h * 0.42)
        ctx.line_to(x + w / 2, y)
        ctx.close_path()

    dome()
    _rgb(ctx, felt)
    ctx.fill()
    ctx.save()
    dome()
    ctx.clip()
    sx0 = x + w * 0.02 if shade_right else x - w / 2 - 10
    _rgb(ctx, felt_sh)
    ctx.rectangle(sx0, y - h - 10, w / 2 + 10, h + 20)
    ctx.fill()
    # dải hoa văn nỉ: đỏ và xanh lam
    _rgb(ctx, _lit((0.72, 0.15, 0.12), cfg))
    ctx.rectangle(x - w, y - h * 0.34, 2 * w, 6 * s)
    ctx.fill()
    _rgb(ctx, _lit((0.15, 0.34, 0.60), cfg))
    ctx.rectangle(x - w, y - h * 0.34 + 8 * s, 2 * w, 3 * s)
    ctx.fill()
    ctx.restore()
    dome()
    _rgb(ctx, OUTLINE)
    ctx.set_line_width(2.0)
    ctx.stroke()
    # vành mái và lỗ khói
    _circle(ctx, x, y - h * 0.97, 7 * s, _lit((0.45, 0.32, 0.20), cfg))
    _circle(ctx, x, y - h * 0.97, 3 * s, _lit((0.20, 0.14, 0.08), cfg))
    # cửa
    door = _lit((0.30, 0.18, 0.10), cfg)
    _poly(ctx, [(x - 14 * s, y), (x - 14 * s, y - h * 0.40), (x, y - h * 0.48),
                (x + 14 * s, y - h * 0.40), (x + 14 * s, y)], door, edge=OUTLINE, lw=1.2)


def _banner(ctx, x, y, s, t, ph, cfg):
    """Cờ đuôi ngựa (sulde): cán gỗ, mũi giáo, bờm lông ngựa phấp phới."""
    top_y = y - 185 * s
    wood = _lit((0.42, 0.27, 0.14), cfg)
    metal = _lit((0.80, 0.78, 0.72), cfg)
    gold = _lit((0.95, 0.75, 0.25), cfg)
    _rgb(ctx, OUTLINE)
    ctx.set_line_width(5.5 * s)
    ctx.move_to(x, y)
    ctx.line_to(x, top_y)
    ctx.stroke()
    _rgb(ctx, wood)
    ctx.set_line_width(3.5 * s)
    ctx.move_to(x, y)
    ctx.line_to(x, top_y)
    ctx.stroke()
    _poly(ctx, [(x - 5 * s, top_y + 2 * s), (x + 5 * s, top_y + 2 * s), (x, top_y - 14 * s)],
          metal, edge=OUTLINE, lw=1.0)
    _circle(ctx, x, top_y + 8 * s, 3.2 * s, gold)
    gust = WIND * 6 * math.sin(t * 0.9 + ph) * s
    ctx.set_line_cap(1)
    for i in range(9):
        sway = math.sin(t * 2.4 + ph + i * 0.35) * 14 * s * WIND + gust
        j = i - 4
        p0 = (x, top_y + 10 * s)
        c1 = (x + j * 3 * s + sway * 0.4, top_y + 50 * s)
        c2 = (x + j * 5 * s + sway, top_y + 80 * s)
        p1 = (x + j * 6 * s + sway * 1.3, top_y + 112 * s)
        ctx.move_to(*p0)
        ctx.curve_to(c1[0], c1[1], c2[0], c2[1], p1[0], p1[1])
        ctx.set_line_width(3.4 * s)
        col = (0.86, 0.82, 0.72) if i % 3 == 0 else (0.16, 0.11, 0.07)
        _rgb(ctx, _lit(col, cfg))
        ctx.stroke()


def _draw_mid(ctx, W, H, t, cam_x, cfg):
    off = _offset(cam_x, "mid")
    pw = PW["mid"]
    base_col = _lit((0.70, 0.64, 0.38), cfg)
    pts = []
    x = -20.0
    while x <= W + 20:
        pts.append((x, _mid_y(x + off, H)))
        x += 16
    pts += [(W + 20, H), (-20, H)]
    _poly(ctx, pts, base_col)
    _rgb(ctx, OUTLINE, 0.8)
    ctx.set_line_width(2.0)
    ctx.move_to(pts[0][0], pts[0][1])
    for p in pts[1:-2]:
        ctx.line_to(*p)
    ctx.stroke()

    # cụm cỏ khô trên đồi (gió thổi nghiêng)
    tuft_col = _lit((0.46, 0.42, 0.22), cfg)
    for wx, sc in DATA["mid_tufts"]:
        for sx in _copies(wx, off, pw, W, m=10):
            gy = _mid_y(sx + off, H)
            sway = math.sin(t * 2.2 + wx * 0.05) * 4 * WIND
            _poly(ctx, [(sx - 4 * sc, gy), (sx + 4 * sc, gy), (sx + sway, gy - 13 * sc)], tuft_col)

    for wx, sc in DATA["yurts"]:
        for sx in _copies(wx, off, pw, W):
            _yurt(ctx, sx, _mid_y(sx + off, H) + 2, 0.55 * sc, cfg, cfg["sx"] <= 0.5)

    for wx, sc, ph in DATA["banners"]:
        for sx in _copies(wx, off, pw, W):
            _banner(ctx, sx, _mid_y(sx + off, H) + 2, 0.55 * sc, t, ph, cfg)


# ---------------------------------------------------------------- lớp gần
def _draw_near(ctx, W, H, t, cam_x, cfg):
    """Cỏ ở đáy khung; vùng giữa 40–90% chiều cao để trống cho nhân vật."""
    off = _offset(cam_x, "near")
    pw = PW["near"]
    dark = _lit((0.34, 0.38, 0.16), cfg)
    light = _lit((0.46, 0.48, 0.22), cfg)
    for wx, fy, hh, ph in DATA["blades"]:
        for sx in _copies(wx, off, pw, W, m=40):
            by = fy * H
            sway = math.sin(t * 2.6 + ph + sx * 0.01) * hh * 0.35 * WIND
            tip = (sx + sway, by - hh)
            _poly(ctx, [(sx - 3.5, by + 2), (sx + 3.5, by + 2), tip], dark, edge=OUTLINE, lw=0.8)
            _poly(ctx, [(sx - 1.5, by + 2), (sx + 1.5, by + 2), (tip[0] * 0.5 + sx * 0.5, by - hh * 0.6)],
                  light, al=0.7)


# ---------------------------------------------------------------- điểm vào
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC35. layer: sky|far|mid|near|all; cam_x (m); tod: dawn|morning|noon|dusk|night."""
    cfg = TOD.get(tod, TOD["morning"])
    names = META["layers"] if layer == "all" else [layer]
    for name in names:
        if name not in META["layers"]:
            continue
        ctx.save()
        ctx.rectangle(0, 0, W, H)
        ctx.clip()
        if name == "sky":
            _draw_sky(ctx, W, H, t, cfg)
        elif name == "far":
            _draw_far(ctx, W, H, cam_x, cfg)
        elif name == "mid":
            _draw_mid(ctx, W, H, t, cam_x, cfg)
        elif name == "near":
            _draw_near(ctx, W, H, t, cam_x, cfg)
        ctx.restore()
