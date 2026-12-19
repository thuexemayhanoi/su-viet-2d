# -*- coding: utf-8 -*-
"""BC15 - Đầm Dạ Trạch (đầm lầy, đêm trăng, sương). Bối cảnh cắt giấy 2D bằng cairo.
Chỉ dùng math, random.Random(seed) cố định và pycairo. Không đọc file, không mạng."""
import math
import random

import cairo

META = {"id": "BC15", "ten": "Đầm Dạ Trạch", "layers": ["sky", "far", "mid", "near"]}

TAU = math.tau
PX_PER_M = 36.0
PARALLAX = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}
OUTLINE = (0.10, 0.07, 0.05)
HORIZON = 0.50
WATER_Y = 0.66
GROUND_Y = 0.84
BOAT_WX = 1100.0
HOUSE_WX = 520.0                                  # nhà sàn (world)
TRAP_WX = 1500.0                                  # đó bắt cá (world)

TOD = {
    "dawn":    dict(top=(0.30, 0.32, 0.50), bot=(0.95, 0.60, 0.46), lc=(1.0, 0.72, 0.50),
                    lx=0.10, ly=0.42, kind="sun", sk=1.5, amb=0.50, stars=0.0, fog=0.22),
    "morning": dict(top=(0.46, 0.66, 0.82), bot=(0.86, 0.90, 0.86), lc=(1.0, 0.96, 0.84),
                    lx=0.22, ly=0.18, kind="sun", sk=0.8, amb=0.78, stars=0.0, fog=0.18),
    "noon":    dict(top=(0.40, 0.64, 0.88), bot=(0.80, 0.87, 0.90), lc=(1.0, 1.0, 0.94),
                    lx=0.50, ly=0.02, kind="sun", sk=0.25, amb=0.90, stars=0.0, fog=0.10),
    "dusk":    dict(top=(0.24, 0.20, 0.40), bot=(0.92, 0.46, 0.30), lc=(1.0, 0.60, 0.34),
                    lx=0.92, ly=0.40, kind="sun", sk=1.5, amb=0.48, stars=0.2, fog=0.25),
    "night":   dict(top=(0.02, 0.03, 0.09), bot=(0.09, 0.12, 0.20), lc=(0.66, 0.76, 0.96),
                    lx=0.24, ly=0.17, kind="moon", sk=1.1, amb=0.24, stars=1.0, fog=0.32),
}

PAL = {
    "far":   (0.26, 0.32, 0.36),
    "tree":  (0.10, 0.13, 0.12),
    "mound": (0.34, 0.38, 0.27),
    "water": (0.12, 0.20, 0.26),
    "mud":   (0.22, 0.17, 0.11),
    "reed":  (0.34, 0.45, 0.28),
    "plume": (0.70, 0.66, 0.50),
    "wood":  (0.34, 0.22, 0.13),
}

_R = random.Random(15)
STARS = [(_R.random(), _R.random() * 0.55, 0.6 + _R.random() * 1.2, _R.random() * TAU) for _ in range(90)]
CLOUDS = [(_R.random(), 0.10 + 0.05 * i, 130 + _R.random() * 90, 7 + _R.random() * 5) for i in range(6)]
FAR_TREES = [(_R.uniform(-400, 2600), _R.uniform(0.12, 0.20), _R.uniform(0.8, 1.2)) for _ in range(16)]
MOUNDS = [(_R.uniform(-600, 2800), _R.uniform(80, 170), _R.uniform(28, 58)) for _ in range(12)]
# sắp sẵn theo độ sâu một lần khi nạp module (không sort mỗi khung)
MID_REEDS = sorted([(_R.uniform(-600, 2800), _R.random(), _R.uniform(0.12, 0.26),
                     _R.uniform(-8, 8), _R.uniform(2.0, 3.4)) for _ in range(190)], key=lambda r: r[1])
NEAR_REEDS = [(_R.uniform(0, 2000), _R.uniform(0.45, 0.80), _R.uniform(-10, 10),
               _R.uniform(3.5, 6.0)) for _ in range(34)]
FIREFLIES = [(_R.random(), _R.uniform(0.45, 0.80), _R.uniform(0, TAU), _R.uniform(-1, 1)) for _ in range(16)]


def _clamp(v, lo=0.0, hi=1.0):
    return lo if v < lo else hi if v > hi else v


def _env(tod):
    E = dict(TOD.get(tod, TOD["morning"]))
    E["tod"] = tod
    E["sdir"] = (0.5 - E["lx"]) * 2.0
    return E


def _lit(c, E):
    k = 0.35 + 0.65 * E["amb"]
    return tuple(_clamp(c[i] * E["lc"][i] * k) for i in range(3))


def _shade(c, f):
    return tuple(_clamp(v * f) for v in c)


def _rgb(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _poly(ctx, pts, c, outline=True, lw=1.4):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _rgb(ctx, c)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _rgb(ctx, OUTLINE, 0.8)
        ctx.stroke()
    else:
        ctx.fill()


def _dome(ctx, cx, yb, rx, ry, n=18):
    ctx.move_to(cx - rx, yb)
    for i in range(1, n + 1):
        th = math.pi + math.pi * i / n
        ctx.line_to(cx + rx * math.cos(th), yb + ry * math.sin(th))
    ctx.close_path()


def _ellipse(ctx, x, y, rx, ry, c, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1.0, 0, TAU)
    ctx.restore()
    _rgb(ctx, c, a)
    ctx.fill()


def _reed(ctx, x, yb, h, lean, w, col, plume=True):
    lx = math.sin(math.radians(lean)) * h
    tx, ty = x + lx, yb - h
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x, yb)
    ctx.curve_to(x + lx * 0.2, yb - h * 0.5, x + lx * 0.6, yb - h * 0.75, tx, ty)
    ctx.set_line_width(w)
    _rgb(ctx, col)
    ctx.stroke()
    if plume and h > 40:
        ctx.save()
        ctx.translate(tx, ty)
        ctx.scale(1.0, 3.0 + w * 0.3)
        ctx.arc(0, 0, w * 1.1 + 1.0, 0, TAU)
        ctx.restore()
        _rgb(ctx, PAL["plume"])
        ctx.fill()


def _fog(ctx, x0, y0, w, h, E, alpha):
    g = cairo.LinearGradient(0, y0, 0, y0 + h)
    fc = _lit((0.80, 0.84, 0.88), E)
    g.add_color_stop_rgba(0.0, fc[0], fc[1], fc[2], 0.0)
    g.add_color_stop_rgba(0.5, fc[0], fc[1], fc[2], alpha)
    g.add_color_stop_rgba(1.0, fc[0], fc[1], fc[2], 0.0)
    ctx.rectangle(x0, y0, w, h)
    ctx.set_source(g)
    ctx.fill()


def _halo(ctx, x, y, r, c, a):
    g = cairo.RadialGradient(x, y, r * 0.8, x, y, r * 5)
    g.add_color_stop_rgba(0.0, c[0], c[1], c[2], a)
    g.add_color_stop_rgba(1.0, c[0], c[1], c[2], 0.0)
    ctx.arc(x, y, r * 5, 0, TAU)
    ctx.set_source(g)
    ctx.fill()


def _sky(ctx, W, H, t, E):
    g = cairo.LinearGradient(0, 0, 0, (HORIZON + 0.15) * H)
    g.add_color_stop_rgb(0.0, *E["top"])
    g.add_color_stop_rgb(1.0, *E["bot"])
    ctx.rectangle(0, 0, W, H)
    ctx.set_source(g)
    ctx.fill()

    if E["stars"] > 0:
        for fx, fy, s, ph in STARS:
            tw = 0.55 + 0.45 * math.sin(t * 2.0 + ph)
            a = _clamp(E["stars"] * tw * (1.0 - fy / 0.6))
            _ellipse(ctx, fx * W, fy * H, s, s, (0.95, 0.95, 1.0), a)

    lx, ly = E["lx"] * W, E["ly"] * H
    if E["kind"] == "moon":
        r = 0.055 * H
        _halo(ctx, lx, ly, r, E["lc"], 0.35)
        _ellipse(ctx, lx, ly, r, r, (0.96, 0.95, 0.84))
        for dx, dy, rr in ((-0.3, -0.2, 0.22), (0.25, 0.3, 0.16), (0.1, -0.45, 0.12)):
            _ellipse(ctx, lx + dx * r, ly + dy * r, rr * r, rr * r, (0.80, 0.80, 0.72), 0.5)
    else:
        r = 0.04 * H
        _halo(ctx, lx, ly, r, E["lc"], 0.45)
        _ellipse(ctx, lx, ly, r, r, E["lc"])

    for fx, fy, w, h in CLOUDS:
        x = (fx * (W + 400) + t * 6.0) % (W + 400) - 200
        _ellipse(ctx, x, fy * H, w, h, _lit((0.85, 0.87, 0.90), E), 0.16 + 0.10 * E["fog"])


def _far(ctx, W, H, t, cam, E):
    off = cam * PX_PER_M * PARALLAX["far"]
    base = HORIZON * H + 0.02 * H
    amp = 0.12 * H

    def ridge(wx):
        return 0.5 + 0.5 * (math.sin(wx * 0.0041 + 1.1) * 0.6 + math.sin(wx * 0.0117 + 0.3) * 0.3
                            + math.sin(wx * 0.0263) * 0.1)

    pts = [(-20, WATER_Y * H)]
    for sx in range(-20, W + 21, 12):
        pts.append((sx, base - amp * ridge(sx + off)))
    pts.append((W + 20, WATER_Y * H))
    _poly(ctx, pts, _lit(PAL["far"], E), outline=False)

    # cây đầm xa: thân nghiêng, tán lá rậm đa cụm, bóng về phía đối diện nguồn sáng
    tc = _lit(PAL["tree"], E)
    for wx, hf, sc in FAR_TREES:
        x = wx - off
        if x < -60 or x > W + 60:
            continue
        h = hf * H * sc
        yb = base - amp * ridge(wx) * 0.5 + 0.02 * H
        lean = 0.15 * h * math.sin(wx * 0.01)
        ctx.move_to(x, yb); ctx.curve_to(x, yb - h * 0.4, x + lean * 0.5, yb - h * 0.6, x + lean, yb - h * 0.7)
        ctx.set_line_width(3); _rgb(ctx, tc); ctx.stroke()
        for dx, dy, rx, ry in ((0.0, 0.78, 0.30, 0.14), (-0.20, 0.66, 0.20, 0.11), (0.22, 0.70, 0.22, 0.12)):
            _ellipse(ctx, x + lean + dx * h, yb - h * dy, h * rx, h * ry, tc, 0.9)

    _fog(ctx, 0, HORIZON * H, W, 0.22 * H, E, E["fog"])


def _house(ctx, x, yb, s, E):
    """Nhà sàn: cọc, sàn, tường gỗ, mái tranh, đèn khi thiếu sáng."""
    dh = 46 * s
    wl = _lit((0.36, 0.25, 0.15), E)
    th = _lit((0.52, 0.44, 0.24), E)
    top = yb - dh - 42 * s
    _ellipse(ctx, x + E["sdir"] * 40 * s, yb + 3, 95 * s, 7 * s, (0, 0, 0), 0.25 * E["amb"] + 0.05)
    for px in (-48, -18, 14, 44):
        _poly(ctx, [(x + px * s - 3 * s, yb + 4 * s), (x + px * s + 3 * s, yb + 4 * s),
                    (x + px * s + 3 * s, yb - dh), (x + px * s - 3 * s, yb - dh)], _shade(wl, 0.7), lw=1.0)
    _poly(ctx, [(x - 62 * s, yb - dh), (x + 62 * s, yb - dh), (x + 62 * s, yb - dh + 7 * s),
                (x - 62 * s, yb - dh + 7 * s)], wl)
    _poly(ctx, [(x - 50 * s, top), (x + 50 * s, top), (x + 50 * s, yb - dh), (x - 50 * s, yb - dh)], wl)
    # nửa tối phía đối diện nguồn sáng
    sx0 = x + 2 * s if E["sdir"] > 0 else x - 50 * s
    _poly(ctx, [(sx0, top), (sx0 + 48 * s, top), (sx0 + 48 * s, yb - dh), (sx0, yb - dh)], _shade(wl, 0.6), outline=False)
    _poly(ctx, [(x - 66 * s, top + 2 * s), (x, top - 34 * s), (x + 66 * s, top + 2 * s)], th)
    _poly(ctx, [(x - 66 * s, top + 2 * s), (x + 66 * s, top + 2 * s), (x + 60 * s, top + 10 * s),
                (x - 60 * s, top + 10 * s)], _shade(th, 0.7), outline=False)
    _poly(ctx, [(x - 12 * s, yb - dh - 30 * s), (x + 8 * s, yb - dh - 30 * s), (x + 8 * s, yb - dh),
                (x - 12 * s, yb - dh)], _shade(wl, 0.3), outline=False)
    ctx.set_line_width(2 * s); _rgb(ctx, _shade(wl, 0.6))
    ctx.move_to(x + 36 * s, yb + 2 * s); ctx.line_to(x + 36 * s, yb - dh + 4 * s); ctx.stroke()
    if E["stars"] > 0.3:
        lx, ly = x + 28 * s, top + 16 * s
        _halo(ctx, lx, ly, 5 * s, (1.0, 0.75, 0.35), 0.5 * E["stars"])
        _ellipse(ctx, lx, ly, 5 * s, 5 * s, (1.0, 0.82, 0.45), E["stars"])


def _trap(ctx, x, yb, E):
    """Đó bắt cá bằng tre, phao nổi, bóng dưới nước."""
    c = _lit((0.40, 0.31, 0.16), E)
    _ellipse(ctx, x, yb + 4, 34, 4, (0, 0, 0), 0.22 * E["amb"] + 0.05)
    _poly(ctx, [(x - 22, yb - 14), (x + 22, yb - 14), (x + 16, yb), (x - 16, yb)], c, lw=1.2)
    ctx.set_line_width(1.2); _rgb(ctx, _shade(c, 0.6), 0.9)
    for i in range(1, 4):
        xx = x - 22 + i * 11
        ctx.move_to(xx, yb - 14); ctx.line_to(xx - 4, yb); ctx.stroke()
    _ellipse(ctx, x + 30, yb + 4, 5, 3, (0.85, 0.25, 0.15))
    _ellipse(ctx, x - 34, yb + 3, 3, 2, (0.95, 0.92, 0.80))


def _mid(ctx, W, H, t, cam, E):
    off = cam * PX_PER_M * PARALLAX["mid"]
    wy0, wy1 = WATER_Y * H, GROUND_Y * H

    # mặt nước kéo xuống đáy khung để không hở khoảng sáng
    g = cairo.LinearGradient(0, wy0, 0, wy1)
    w0, w1 = _lit(PAL["water"], E), _shade(_lit(PAL["water"], E), 0.7)
    g.add_color_stop_rgb(0.0, *w0)
    g.add_color_stop_rgb(1.0, *w1)
    ctx.rectangle(0, wy0, W, H - wy0)
    ctx.set_source(g)
    ctx.fill()

    for k in range(10):
        y = wy0 + 6 + k * (wy1 - wy0) / 10.0 + 2 * math.sin(t * 1.5 + k)
        x = ((k * 173.0 + t * 14.0 * (1 + k % 3)) % (W + 160)) - 80
        ctx.set_line_width(1.2)
        _rgb(ctx, _lit((0.6, 0.7, 0.8), E), 0.18)
        ctx.move_to(x, y); ctx.line_to(x + 60 + 12 * (k % 4), y)
        ctx.stroke()

    rx = E["lx"] * W
    for k in range(14):
        y = wy0 + 6 + k * (wy1 - wy0) / 15.0
        wdt = 60 * (1 - k / 14.0) + 6
        x = rx + 4 * math.sin(t * 3 + k)
        _rgb(ctx, E["lc"], 0.45 * (1 - k / 16.0))
        ctx.rectangle(x - wdt / 2, y, wdt, 2.2)
        ctx.fill()

    lx_dir = E["sdir"]
    for wx, rx_, h in MOUNDS:
        cx = wx - off
        if cx < -rx_ - 20 or cx > W + rx_ + 20:
            continue
        yb = wy0 + 0.02 * H
        _ellipse(ctx, cx + lx_dir * h * E["sk"] * 0.5, yb + 2, rx_ * 1.05, 6, (0, 0, 0), 0.22 * E["amb"] + 0.05)
        lit = _lit(PAL["mound"], E)
        ctx.save(); _dome(ctx, cx, yb, rx_, h); _rgb(ctx, lit); ctx.fill(); ctx.restore()
        ctx.save()
        ctx.rectangle(cx if lx_dir < 0 else cx - rx_ - 2, yb - h - 2, rx_ + 2, h + 4)
        ctx.clip()
        _dome(ctx, cx, yb, rx_, h)
        _rgb(ctx, _shade(lit, 0.6), 0.8)
        ctx.fill()
        ctx.restore()
        _dome(ctx, cx, yb, rx_, h)
        ctx.set_line_width(1.5); _rgb(ctx, OUTLINE, 0.8); ctx.stroke()

    # nhà sàn và đó bắt cá
    hx = HOUSE_WX - off
    if -220 < hx < W + 220:
        _house(ctx, hx, wy0 + 0.05 * H, H / 480.0, E)
    tx = TRAP_WX - off
    if -100 < tx < W + 100:
        _trap(ctx, tx, wy0 + 0.10 * H, E)

    # thuyền độc mộc, có bóng tiếp xúc nước và mái chèo
    by = wy0 + 0.06 * H + 2 * math.sin(t * 1.2)
    bx = BOAT_WX - off
    if -200 < bx < W + 200:
        hull = _lit(PAL["wood"], E)
        _ellipse(ctx, bx + E["sdir"] * 30, by + 12, 150, 6, (0, 0, 0), 0.25 * E["amb"] + 0.05)
        _poly(ctx, [(bx - 150, by - 10), (bx + 150, by - 16), (bx + 128, by + 6), (bx - 128, by + 8)], hull, lw=1.6)
        _poly(ctx, [(bx - 136, by - 9), (bx + 136, by - 14), (bx + 120, by - 4), (bx - 120, by - 2)],
              _shade(hull, 0.55), outline=False)
        ctx.set_line_width(3); _rgb(ctx, _shade(hull, 0.8))
        ctx.move_to(bx + 40, by - 6); ctx.line_to(bx + 118, by - 70); ctx.stroke()
        _ellipse(ctx, bx + 122, by - 76, 8, 4, _shade(hull, 1.2))

    for wx, dep, hf, lean, w in MID_REEDS:
        x = wx - off
        if x < -30 or x > W + 30:
            continue
        yb = wy0 + 0.04 * H + dep * (wy1 - wy0) * 0.25
        h = hf * H * (0.7 + 0.5 * dep)
        sway = lean + 4 * math.sin(t * 1.4 + wx * 0.02)
        col = _shade(_lit(PAL["reed"], E), 0.75 + 0.35 * dep)
        _reed(ctx, x, yb, h, sway, w, col)

    if E["stars"] > 0:
        for fx, fy, ph, sp in FIREFLIES:
            x = (fx * W + sp * t * 22.0) % W
            y = fy * H + 8 * math.sin(t * 0.8 + ph)
            a = _clamp(0.5 + 0.5 * math.sin(t * 3.0 + ph)) * E["stars"]
            _ellipse(ctx, x, y, 2.6, 2.6, (0.85, 1.0, 0.45), 0.25 * a)
            _ellipse(ctx, x, y, 1.6, 1.6, (0.95, 1.0, 0.55), a)

    _fog(ctx, -40 + (t * 10.0) % 80, 0.64 * H, W + 120, 0.14 * H, E, E["fog"] * 0.9)
    _fog(ctx, 60 - (t * 7.0) % 80, 0.76 * H, W + 120, 0.10 * H, E, E["fog"] * 0.7)


def _near(ctx, W, H, t, cam, E):
    off = cam * PX_PER_M * PARALLAX["near"]
    top = 0.90 * H
    pts = [(-10, H + 10)]
    for sx in range(-10, W + 11, 40):
        pts.append((sx, top + 4 * math.sin(sx * 0.02)))
    pts.append((W + 10, H + 10))
    _poly(ctx, pts, _lit(PAL["mud"], E), lw=2.0)
    _rgb(ctx, _lit((0.42, 0.36, 0.26), E), 0.55)
    ctx.set_line_width(2)
    ctx.move_to(0, top + 2); ctx.line_to(W, top + 2 + 3 * math.sin(t)); ctx.stroke()

    band_l, band_r = 0.28 * W, 0.72 * W
    for wx, hf, lean, w in NEAR_REEDS:
        sx = (wx - off) % W
        if band_l < sx < band_r:
            sx = sx % band_l
        h = hf * H
        sway = lean + 3 * math.sin(t * 1.6 + wx * 0.03)
        col = _shade(_lit(PAL["reed"], E), 0.55)
        # bóng sậy đổ xuống bùn theo hướng nguồn sáng
        _ellipse(ctx, sx + E["sdir"] * 0.12 * h, H * 1.02 + 2, 6 + w, 2.5, (0, 0, 0), 0.25 * E["amb"] + 0.05)
        _reed(ctx, sx, H * 1.02, h, sway, w, col)


_LAYER_FN = {"sky": _sky, "far": _far, "mid": _mid, "near": _near}


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC15 theo lớp. layer: sky|far|mid|near|all. tod: dawn|morning|noon|dusk|night.
    cam_x (m) gây thị sai: far 5%, mid 25%, near 100%. Lớp near để trống 40–90% chiều cao giữa."""
    E = _env(tod)
    names = META["layers"] if layer == "all" else [layer]
    ctx.save()
    for name in names:
        fn = _LAYER_FN.get(name)
        if fn is None:
            continue
        ctx.save()
        fn(ctx, W, H, t, cam_x, E) if name != "sky" else fn(ctx, W, H, t, E)
        ctx.restore()
    ctx.restore()
