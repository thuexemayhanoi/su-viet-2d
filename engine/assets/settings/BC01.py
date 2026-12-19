# -*- coding: utf-8 -*-
"""BC01 - Thành Cổ Loa (vòng xoắn): bối cảnh cắt giấy 2D bằng pycairo.
Chỉ dùng math, random.Random(seed) cục bộ và cairo. Không đọc file, không mạng."""
import math
import random
import cairo

META = {"id": "BC01", "ten": "Thành Cổ Loa (vòng xoắn)", "layers": ["sky", "far", "mid", "near"]}

PXM = 8.0  # pixel trên mét, dùng cho cam_x
PARALLAX = {"sky": 0.01, "far": 0.05, "mid": 0.25, "near": 1.0}
OUTLINE = (0.10, 0.07, 0.05)
TAU = math.tau
EARTH = (0.60, 0.47, 0.32)
WOOD = (0.40, 0.27, 0.15)
TILE = (0.26, 0.23, 0.22)
GRASS = (0.44, 0.58, 0.26)
LEAF = (0.24, 0.45, 0.22)

# k > 0: nắng từ trái, bóng đổ sang phải; k < 0: nắng từ phải; k ~ 0: nắng đứng.
TOD = {
    "dawn":    dict(top=(0.42, 0.40, 0.62), bot=(0.98, 0.72, 0.55), sun=(1.0, 0.70, 0.45),
                    sx=0.10, sy=0.50, k=1.6, amb=0.78, tint=(1.0, 0.6, 0.4), night=False),
    "morning": dict(top=(0.42, 0.70, 0.92), bot=(0.86, 0.94, 0.98), sun=(1.0, 0.96, 0.82),
                    sx=0.18, sy=0.20, k=0.9, amb=1.0, tint=(1.0, 1.0, 1.0), night=False),
    "noon":    dict(top=(0.33, 0.60, 0.90), bot=(0.80, 0.91, 1.0), sun=(1.0, 1.0, 0.95),
                    sx=0.50, sy=0.04, k=0.12, amb=1.08, tint=(1.0, 1.0, 1.0), night=False),
    "dusk":    dict(top=(0.28, 0.24, 0.48), bot=(0.95, 0.48, 0.28), sun=(1.0, 0.52, 0.22),
                    sx=0.88, sy=0.46, k=-1.8, amb=0.72, tint=(1.0, 0.5, 0.3), night=False),
    "night":   dict(top=(0.03, 0.04, 0.10), bot=(0.10, 0.13, 0.24), sun=(0.80, 0.86, 1.0),
                    sx=0.76, sy=0.14, k=-0.4, amb=0.36, tint=(0.4, 0.5, 0.9), night=True),
}

# Ba vòng thành: (y chân, chiều cao, vị trí cổng theo tỉ lệ W). Cổng lệch dần -> đường vào hình xoắn.
WALLS = [(0.575, 0.12, 0.28), (0.625, 0.15, 0.55), (0.670, 0.17, 0.80)]


# ------------------------------------------------------------ tiện ích
def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _mul(c, f):
    return tuple(max(0.0, min(1.0, x * f)) for x in c)


def _light(c, P, face=1.0):
    """Màu sau ánh sáng: pha sắc môi trường rồi nhân độ sáng; face<1 là mặt khuất nắng."""
    c = _mix(c, P["tint"], 0.12 if not P["night"] else 0.25)
    return _mul(c, P["amb"] * face)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _poly(ctx, pts, rgb, outline=True, lw=1.4, a=1.0):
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


def _circle(ctx, x, y, r, rgb, outline=False, lw=1.4, a=1.0):
    ctx.arc(x, y, r, 0, TAU)
    _c(ctx, rgb, a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _seg(ctx, p, q, w, rgb, a=1.0):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(w)
    _c(ctx, rgb, a)
    ctx.move_to(*p)
    ctx.line_to(*q)
    ctx.stroke()


def _shadow(ctx, x0, x1, gy, h, P, alpha=0.26):
    """Bóng đổ trên mặt đất: lệch theo k*h, dẹt theo phối cảnh. Đêm nhạt hơn."""
    if P["night"]:
        alpha *= 0.5
    dx = max(-4.0 * h, min(4.0 * h, P["k"] * h))
    dx = dx if abs(dx) > 1 else 0.0
    _poly(ctx, [(x0, gy - 2), (x1, gy - 2), (x1 + dx, gy + 7), (x0 + dx, gy + 7)],
          (0.05, 0.04, 0.03), outline=False, a=alpha)


def _hfield(wx, W):
    """Hàm địa hình tuần hoàn (chu kỳ 2W), trả về khoảng [0, 1]."""
    u = TAU * wx / (2.0 * W)
    v = 0.5 + 0.30 * math.sin(u) + 0.15 * math.sin(2.3 * u + 1.1) + 0.07 * math.sin(5.7 * u + 0.3)
    return max(0.0, min(1.0, v))


# ------------------------------------------------------------ lớp trời
def _sky(ctx, W, H, t, cam_x, P):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0.0, *P["top"])
    g.add_color_stop_rgb(0.7, *_mix(P["top"], P["bot"], 0.6))
    g.add_color_stop_rgb(1.0, *P["bot"])
    ctx.set_source(g)
    ctx.paint()

    off = -cam_x * PXM * PARALLAX["sky"]
    if P["night"]:
        rng = random.Random(42)  # sao cố định
        for _ in range(70):
            x = rng.random() * W
            y = rng.random() * H * 0.5
            _circle(ctx, (x + off) % W, y, 0.8 + rng.random() * 1.2, (0.95, 0.95, 1.0), a=0.6 + 0.4 * rng.random())

    sx, sy = P["sx"] * W, P["sy"] * H
    r = 0.05 * H if P["night"] else 0.085 * H
    halo = cairo.RadialGradient(sx, sy, r * 0.6, sx, sy, r * 4.2)
    halo.add_color_stop_rgba(0.0, P["sun"][0], P["sun"][1], P["sun"][2], 0.55)
    halo.add_color_stop_rgba(1.0, P["sun"][0], P["sun"][1], P["sun"][2], 0.0)
    ctx.set_source(halo)
    ctx.arc(sx, sy, r * 4.2, 0, TAU)
    ctx.fill()
    _circle(ctx, sx, sy, r, P["sun"], outline=True, lw=1.2)

    cloud = _mix((0.97, 0.96, 0.94), P["bot"], 0.25) if not P["night"] else (0.22, 0.25, 0.38)
    for fx, fy, s in ((0.12, 0.14, 1.0), (0.46, 0.09, 0.7), (0.80, 0.19, 1.2)):
        cx = ((fx * W + off * 0.5 + t * 6.0 * s) % (W * 1.3)) - W * 0.15
        cy = fy * H
        for dx, dy, rr in ((0, 0, 1.0), (0.9, -0.3, 0.8), (1.7, 0, 0.9), (-0.9, 0.12, 0.7)):
            _circle(ctx, cx + dx * 30 * s, cy + dy * 30 * s, rr * 22 * s, cloud, a=0.9)


# ------------------------------------------------------------ núi xa
def _far(ctx, W, H, t, cam_x, P):
    off = -cam_x * PXM * PARALLAX["far"]
    haze = _mix(P["bot"], P["top"], 0.35)
    for base_k, amp, col, step in ((0.60, 0.40, (0.36, 0.46, 0.46), 6),
                                   (0.62, 0.26, (0.30, 0.38, 0.40), 8)):
        base = base_k * H
        pts = [(0, base)]
        for i in range(0, W + step + 1, step):
            h = _hfield(i - off, W)
            pts.append((i, base - H * amp * h))
        pts.append((W, base))
        c = _light(_mix(col, haze, 0.45), P, 0.9)
        _poly(ctx, pts, c, outline=True, lw=1.2)
    # sương mờ ở chân núi
    g = cairo.LinearGradient(0, 0.52 * H, 0, 0.64 * H)
    g.add_color_stop_rgba(0, haze[0], haze[1], haze[2], 0.0)
    g.add_color_stop_rgba(1, haze[0], haze[1], haze[2], 0.7)
    ctx.set_source(g)
    ctx.rectangle(0, 0.52 * H, W, 0.12 * H)
    ctx.fill()


# ------------------------------------------------------------ thành đất ba vòng
def _gate(ctx, gx, base, h, P, W):
    """Lầu cổng trên thành: thân gỗ, mái ngói cong, cổng vòm tối."""
    tw, th = 0.055 * W, 0.085 * H_global[0]
    top = base - h
    body = _light(WOOD, P)
    _poly(ctx, [(gx - tw / 2, top), (gx + tw / 2, top), (gx + tw / 2, top - th), (gx - tw / 2, top - th)], body)
    # cửa vòm
    _poly(ctx, [(gx - tw * 0.22, top), (gx + tw * 0.22, top), (gx + tw * 0.22, top - th * 0.4),
                (gx, top - th * 0.52), (gx - tw * 0.22, top - th * 0.4)], (0.14, 0.09, 0.06), outline=False)
    # mái ngói: hai tầng, đầu mái cong
    for lvl in range(2):
        ey = top - th - lvl * 16
        ew = tw * (0.85 + 0.45 * (1 - lvl))
        roof = [(gx - ew, ey + 6), (gx - ew * 0.6, ey - 6), (gx - tw * 0.3, ey - 12), (gx + tw * 0.3, ey - 12),
                (gx + ew * 0.6, ey - 6), (gx + ew, ey + 6), (gx + ew * 0.7, ey + 2), (gx - ew * 0.7, ey + 2)]
        _poly(ctx, roof, _light(TILE, P, 1.0))
        for k in range(1, 5):
            xx = gx - ew * 0.7 + k * ew * 0.35
            _seg(ctx, (xx, ey + 1), (xx, ey - 5), 1, (0.14, 0.12, 0.12), a=0.7)
    _seg(ctx, (gx - tw * 0.4, top - th - 30), (gx + tw * 0.4, top - th - 30), 3, _light((0.85, 0.65, 0.25), P))


H_global = [1.0]  # chiều cao khung hiện tại, dùng trong _gate


def _mid(ctx, W, H, t, cam_x, P):
    H_global[0] = H
    off = -cam_x * PXM * PARALLAX["mid"]
    sun_left = P["k"] >= 0
    split = 0.5 * W  # ranh giới mặt nắng / mặt khuất
    rng = random.Random(7)

    def wall(i):
        bk, hk, gk = WALLS[i]
        base, h = bk * H, hk * H
        lit = _light(EARTH, P, 1.0)
        dark = _light(EARTH, P, 0.62)
        x0, x1 = -20, W + 20
        top = base - h
        pts = [(x0, base), (x0 + 30, top), (x1 - 30, top), (x1, base)]
        _poly(ctx, pts, lit)
        # mặt khuất nắng: phần đối diện nguồn sáng
        if sun_left:
            _poly(ctx, [(split, top), (x1 - 30, top), (x1, base), (split, base)], dark, outline=False)
        else:
            _poly(ctx, [(x0, base), (x0 + 30, top), (split, top), (split, base)], dark, outline=False)
        # vệt đất nện
        for j in range(1, 4):
            yy = top + h * j / 4
            _seg(ctx, (x0 + 40, yy), (x1 - 40, yy + 2), 1.2, _mul(dark, 0.7), a=0.6)
        # hàng cọc gỗ trên đỉnh
        for xx in range(int(x0 + 40), int(x1 - 40), 14):
            jit = rng.random() * 3
            _poly(ctx, [(xx, top - 2), (xx + 4, top - 2), (xx + 4, top - 14 - jit), (xx, top - 14 - jit)],
                  _light(WOOD, P), lw=0.8)
        # cổng: mỗi vòng một cổng, lệch dần tạo đường vào xoắn
        gx = gk * W + off * 0.25 * 0 + off
        _poly(ctx, [(gx - 16, base), (gx - 16, base - h * 0.55), (gx, base - h * 0.7), (gx + 16, base - h * 0.55),
                    (gx + 16, base)], (0.16, 0.10, 0.07), outline=False)
        _gate(ctx, gx, top, 0.0, P, W)
        return base

    def moat(y0, y1):
        g = cairo.LinearGradient(0, y0, 0, y1)
        w0 = _light((0.22, 0.40, 0.44), P)
        w1 = _light((0.14, 0.26, 0.30), P)
        g.add_color_stop_rgb(0, *w0)
        g.add_color_stop_rgb(1, *w1)
        ctx.set_source(g)
        ctx.rectangle(-20, y0, W + 40, y1 - y0)
        ctx.fill()
        for k in range(14):  # gợn nước
            yy = y0 + (y1 - y0) * (0.2 + 0.6 * ((k * 0.37) % 1.0))
            xx = (k * 173 + t * 40) % (W + 80) - 40
            _seg(ctx, (xx, yy), (xx + 36, yy), 1.2, _light((0.85, 0.92, 0.95), P), a=0.45)

    wall(0)
    moat(0.585 * H, 0.612 * H)
    wall(1)
    moat(0.636 * H, 0.660 * H)
    wall(2)
    # cánh đồng giữa: cỏ và đất
    gy0 = 0.672 * H
    _poly(ctx, [(-20, gy0), (W + 20, gy0), (W + 20, 0.90 * H), (-20, 0.90 * H)], _light(GRASS, P), outline=False)
    _shadow(ctx, -20, W + 20, gy0 + 2, 0, P, alpha=0.0)  # giữ chỗ, không bóng
    for _ in range(60):
        xx = rng.random() * W
        yy = gy0 + rng.random() * (0.2 * H)
        _seg(ctx, (xx, yy), (xx - 2, yy - 5 - 4 * rng.random()), 1.0, _mul(GRASS, 0.7), a=0.7)


# ------------------------------------------------------------ cây và cận cảnh
def _tree(ctx, x, gy, s, P, rng, H):
    h = 230 * s
    trunk = _light((0.36, 0.26, 0.17), P)
    _shadow(ctx, x - 60 * s, x + 60 * s, gy, h, P, alpha=0.30)
    _poly(ctx, [(x - 11 * s, gy), (x + 11 * s, gy), (x + 5 * s, gy - h), (x - 5 * s, gy - h)], trunk)
    cy = gy - h - 40 * s
    blobs = []
    for _ in range(11):
        a = rng.random() * TAU
        d = rng.random() * 90 * s
        blobs.append((x + math.cos(a) * d, cy + math.sin(a) * d * 0.6, (30 + rng.random() * 26) * s))
    for bx, by, r in blobs:  # tán lá, phần khuất bên phải
        _circle(ctx, bx, by, r, _light(LEAF, P, 0.7), outline=True, lw=1.2)
    for bx, by, r in blobs:  # điểm sáng ở phía nắng
        _circle(ctx, bx - r * 0.3 if P["k"] >= 0 else bx + r * 0.3, by - r * 0.3, r * 0.55,
                _light(LEAF, P, 1.15), outline=False)
    for k in range(4):  # rễ phụ rủ xuống (cây đa)
        rx = x + (k - 1.5) * 60 * s
        _seg(ctx, (rx, cy + 40 * s), (rx + 3 * s, cy + 40 * s + 110 * s), 3 * s, _light((0.30, 0.22, 0.14), P))


def _near(ctx, W, H, t, cam_x, P):
    off = -cam_x * PXM * PARALLAX["near"]
    rng = random.Random(11)
    gy = 0.92 * H
    _poly(ctx, [(-20, gy), (W + 20, gy), (W + 20, H + 20), (-20, H + 20)], _light(EARTH, P, 0.95), outline=False)
    # đường đá dẫn vào cổng: nằm trên nền, không nằm trong vùng nhân vật
    _poly(ctx, [(0.40 * W + off, gy + 2), (0.52 * W + off, gy + 2), (0.62 * W + off, H), (0.30 * W + off, H)],
          _light((0.68, 0.64, 0.56), P), outline=True, lw=1.0)
    for _ in range(90):  # cỏ tiền cảnh, chỉ ở dải dưới
        xx = rng.random() * W
        yy = gy + rng.random() * (H - gy)
        _seg(ctx, (xx, yy), (xx - 3, yy - 9 - 5 * rng.random()), 1.4, _light(GRASS, P, 1.0), a=0.9)
    # đá ven đường
    for xx, yy, r in ((0.08 * W, 0.97 * H, 22), (0.93 * W, 0.95 * H, 16)):
        _circle(ctx, xx + off * 0.0, yy, r, _light((0.52, 0.50, 0.46), P), outline=True)
    # cây đa hai bên khung, không xâm phạm vùng đứng của nhân vật
    _tree(ctx, 0.06 * W + off * 0.0, 0.93 * H, 1.1, P, random.Random(5), H)
    _tree(ctx, 0.94 * W + off * 0.0, 0.93 * H, 0.9, P, random.Random(9), H)


# ------------------------------------------------------------ điểm vào
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    P = TOD.get(tod, TOD["morning"])
    H_global[0] = H
    layers = ["sky", "far", "mid", "near"] if layer == "all" else [layer]
    ctx.save()
    try:
        for name in layers:
            ctx.save()
            if name == "sky":
                _sky(ctx, W, H, t, cam_x, P)
            elif name == "far":
                _far(ctx, W, H, t, cam_x, P)
            elif name == "mid":
                _mid(ctx, W, H, t, cam_x, P)
            elif name == "near":
                _near(ctx, W, H, t, cam_x, P)
            ctx.restore()
    finally:
        ctx.restore()
