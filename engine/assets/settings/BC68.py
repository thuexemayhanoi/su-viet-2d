# -*- coding: utf-8 -*-
"""BC68 - Núi Bân (Phú Xuân): bối cảnh núi và đàn tế lễ lên ngôi (P48).
Phong cách cắt giấy 2D, vẽ hoàn toàn bằng cairo. Khung thiết kế 1280x720, mọi kích thước scale theo u = H/720.
Lớp near để trống vùng giữa 40–90% chiều cao cho nhân vật đứng."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "BC68", "ten": "Núi Bân (Phú Xuân)", "layers": ["sky", "far", "mid", "near"]}

TAU = 2 * math.pi
PXM = 8.0
PARA = {"far": 0.05, "mid": 0.25, "near": 1.0}
TRAN_RED = hex2rgb("#B71C1C")
TRAN_GOLD = hex2rgb("#FFC107")
TRAN_BROWN = hex2rgb("#5D4037")

PAL = {
    "dawn": dict(top=(0.38, 0.42, 0.62), bot=(0.98, 0.66, 0.48), sun=(1.0, 0.78, 0.50),
                 sun_f=(0.10, 0.62), sh=2.0, lit=(0.62, 0.52, 0.52), dark=(0.38, 0.32, 0.38),
                 ground=(0.42, 0.46, 0.30), haze=(0.95, 0.72, 0.60)),
    "morning": dict(top=(0.42, 0.68, 0.92), bot=(0.86, 0.93, 0.98), sun=(1.0, 0.96, 0.78),
                    sun_f=(0.25, 0.22), sh=1.2, lit=(0.56, 0.66, 0.46), dark=(0.30, 0.40, 0.34),
                    ground=(0.44, 0.62, 0.30), haze=(0.82, 0.90, 0.95)),
    "noon": dict(top=(0.35, 0.60, 0.90), bot=(0.80, 0.90, 0.98), sun=(1.0, 1.0, 0.92),
                 sun_f=(0.50, 0.06), sh=0.4, lit=(0.50, 0.66, 0.40), dark=(0.28, 0.38, 0.30),
                 ground=(0.40, 0.62, 0.28), haze=(0.86, 0.92, 0.96)),
    "dusk": dict(top=(0.28, 0.22, 0.42), bot=(0.96, 0.52, 0.30), sun=(1.0, 0.60, 0.30),
                 sun_f=(0.82, 0.50), sh=2.2, lit=(0.66, 0.42, 0.38), dark=(0.30, 0.20, 0.30),
                 ground=(0.40, 0.36, 0.22), haze=(0.90, 0.55, 0.42)),
    "night": dict(top=(0.03, 0.04, 0.10), bot=(0.12, 0.14, 0.26), sun=(0.80, 0.85, 0.95),
                  sun_f=(0.75, 0.18), sh=0.8, lit=(0.20, 0.23, 0.34), dark=(0.07, 0.08, 0.14),
                  ground=(0.12, 0.16, 0.14), haze=(0.20, 0.24, 0.36), night=True),
}


def _pal(tod):
    return PAL.get(tod, PAL["morning"])


def _h01(i, k=0.0):
    v = math.sin(i * 12.9898 + k * 78.233) * 43758.5453
    return v - math.floor(v)


def _blob(ctx, x, y, r, rgb, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(1.0, 0.6)
    ctx.arc(0, 0, r, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.fill()


def _cast(ctx, pts, y0, k, ground, a=0.42):
    """Bóng đổ phẳng theo hướng nắng: đỉnh cao bị kéo ngang theo k*độ cao."""
    out = []
    for x, y in pts:
        hh = max(0.0, y0 - y)
        out.append((x + k * hh, y0 + 0.18 * hh))
    ctx.move_to(*out[0])
    for p in out[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    c = shade(ground, 0.40)
    ctx.set_source_rgba(c[0], c[1], c[2], a)
    ctx.fill()


def _prof(w, base, amp, seed, w0, pk, pw):
    h = 0.5 + 0.28 * math.sin(w * 0.009 + seed) + 0.14 * math.sin(w * 0.023 + seed * 2.1) \
        + 0.07 * math.sin(w * 0.05 + seed * 0.4)
    h = max(0.05, h)
    # đỉnh chính rộng, có vai đá: không còn cột hẹp
    peak = pk * math.exp(-((w - w0) / pw) ** 2) * (1.0 - 0.35 * math.exp(-((w - w0) / (pw * 2.2)) ** 2))
    return base - amp * h - peak


def _ridge(ctx, W, base, amp, seed, w0, pk, pw, col, dark, sun_left, off, ybot, step=28.0):
    top = []
    x = -40.0
    while x <= W + 40:
        top.append((x, _prof(x - off, base, amp, seed, w0, pk, pw)))
        x += step
    _poly(ctx, top + [(top[-1][0], ybot), (top[0][0], ybot)], col, outline=False)
    pk_sx = w0 + off
    side = [p for p in top if (p[0] >= pk_sx) == sun_left]
    if len(side) > 1:
        _poly(ctx, side + [(side[-1][0], ybot), (side[0][0], ybot)], dark, outline=False)


def _mist(ctx, W, H, y, col, a, t, off, u):
    for i in range(3):
        x = (_h01(i, y) * 1.3 * W + off * 0.5 + t * 6 * u * (1 + i % 2)) % (1.3 * W) - 0.15 * W
        _blob(ctx, x, y + _h01(i, y + 3) * 20 * u, (120 + 80 * _h01(i, 9)) * u, col, a)


def _soldier(ctx, x, yb, s, cloth, bronze):
    """Lính Trần: thân áo đỏ viền đen, mũ đồng, giáo cao; có viền để đọc được."""
    _poly(ctx, [(x - 7 * s, yb), (x + 7 * s, yb), (x + 8 * s, yb - 34 * s), (x - 8 * s, yb - 34 * s)],
          cloth, lw=1.3 * s)
    _seg(ctx, (x - 7 * s, yb - 26 * s), (x + 7 * s, yb - 26 * s), 1.6 * s, TRAN_GOLD)
    _circle(ctx, x, yb - 42 * s, 5.5 * s, (0.42, 0.30, 0.22), lw=1.2 * s)
    _poly(ctx, [(x - 7 * s, yb - 44 * s), (x + 7 * s, yb - 44 * s), (x + 3 * s, yb - 53 * s),
                (x - 3 * s, yb - 53 * s)], bronze, lw=1.2 * s)
    _seg(ctx, (x + 7 * s, yb - 6 * s), (x + 7 * s, yb - 110 * s), 1.8 * s, (0.42, 0.30, 0.18))
    _poly(ctx, [(x + 7 * s, yb - 124 * s), (x + 3 * s, yb - 108 * s), (x + 11 * s, yb - 108 * s)],
          (0.80, 0.80, 0.84), lw=1.0 * s)


def _flag(ctx, x, ytop, ht, u, t, ph):
    w = math.sin(t * 3 + ph) * 5 * u
    _seg(ctx, (x, ytop), (x, ytop + ht), 2.6 * u, TRAN_BROWN)
    top = (x, ytop)
    ctx.move_to(*top)
    ctx.curve_to(top[0] + 18 * u, top[1] + w, top[0] + 36 * u, top[1] - w, top[0] + 54 * u, top[1] + w)
    ctx.line_to(top[0] + 54 * u, top[1] + 44 * u + w)
    ctx.curve_to(top[0] + 36 * u, top[1] + 44 * u - w, top[0] + 18 * u, top[1] + 44 * u + w, top[0], top[1] + 44 * u)
    ctx.close_path()
    ctx.set_source_rgba(TRAN_RED[0], TRAN_RED[1], TRAN_RED[2], 1)
    ctx.fill_preserve()
    ctx.set_line_width(1.6 * u)
    ctx.set_source_rgba(TRAN_GOLD[0], TRAN_GOLD[1], TRAN_GOLD[2], 1)
    ctx.stroke()


def _curved_roof(ctx, cx, rt, u):
    """Mái gỗ cong ở hai đầu, viền vàng, đúng kiểu mái đình cung đình."""
    ctx.move_to(cx - 150 * u, rt + 2 * u)
    ctx.curve_to(cx - 110 * u, rt + 2 * u, cx - 100 * u, rt - 20 * u, cx - 156 * u, rt - 22 * u)
    ctx.line_to(cx + 156 * u, rt - 22 * u)
    ctx.curve_to(cx + 100 * u, rt - 20 * u, cx + 110 * u, rt + 2 * u, cx + 150 * u, rt + 2 * u)
    ctx.close_path()
    _c = ctx.set_source_rgba
    _c(TRAN_RED[0], TRAN_RED[1], TRAN_RED[2], 1)
    ctx.fill_preserve()
    ctx.set_line_width(2.0)
    ctx.set_source_rgba(0.10, 0.07, 0.05, 1)
    ctx.stroke()
    _seg(ctx, (cx - 150 * u, rt + 2 * u), (cx + 150 * u, rt + 2 * u), 4 * u, TRAN_GOLD)


def _altar(ctx, cx, y0, u, t, pal, k):
    tiers = [(300, 44), (230, 40), (170, 36)]
    # bóng đổ dưới chân đàn (ellipse tối)
    _blob(ctx, cx + k * 40 * u, y0 + 4 * u, 190 * u, shade(pal["ground"], 0.35), 0.45)
    y = y0
    shade_red = shade(TRAN_RED, 0.78)
    for w, h in tiers:
        hw = w * u / 2
        pts = [(cx - hw, y), (cx + hw, y), (cx + hw, y - h * u), (cx - hw, y - h * u)]
        _cast(ctx, pts, y0, k, pal["ground"])
        _poly(ctx, pts, shade_red, lw=2.0)
        _poly(ctx, [(cx - 22 * u, y - 4 * u), (cx + 22 * u, y - 4 * u), (cx + 22 * u, y - h * u + 4 * u),
                    (cx - 22 * u, y - h * u + 4 * u)], (0.14, 0.06, 0.05), outline=False)
        _seg(ctx, (cx - hw, y - h * u + 1.5 * u), (cx + hw, y - h * u + 1.5 * u), 3 * u, TRAN_GOLD)
        # đèn lồng / bậc đá hai bên
        _poly(ctx, [(cx - hw - 6 * u, y), (cx - hw + 6 * u, y), (cx - hw + 6 * u, y + 5 * u), (cx - hw - 6 * u, y + 5 * u)],
              shade(pal["lit"], 0.7), lw=1.0)
        y -= h * u
    rt = y0 - sum(h for _, h in tiers) * u
    _cast(ctx, [(cx - 150 * u, rt + 2 * u), (cx + 150 * u, rt + 2 * u), (cx, rt - 22 * u)], y0, k, pal["ground"], a=0.30)
    _curved_roof(ctx, cx, rt, u)
    for sx, ph in ((-175, 0.0), (175, 1.7)):
        _flag(ctx, cx + sx * u, rt - 150 * u, 200 * u, u, t, ph)


def _pine(ctx, x, yb, h, u, col, pal, k):
    tris = []
    for i in range(3):
        yb_i = yb - h * (0.38 + 0.24 * i)
        apex = yb_i - h * 0.42
        hw = h * (0.23 - 0.03 * i)
        tris.append([(x - hw, yb_i), (x + hw, yb_i), (x, apex)])
    _cast(ctx, [(x - h * 0.2, yb), (x + h * 0.2, yb), (x, yb - h * 0.9)], yb, k, pal["ground"], a=0.35)
    _seg(ctx, (x, yb), (x, yb - h * 0.45), 3 * u, (0.30, 0.20, 0.12))
    for tr in tris:
        _poly(ctx, tr, col, lw=1.6)
        ax, ay = tr[2]
        # mặt tối đổ khối về phía trái (ngược nắng phải)
        _poly(ctx, [(ax, ay), (tr[0][0], tr[0][1]), (ax, tr[0][1])], shade(col, 0.66), outline=False)


def _sky(ctx, W, H, pal, t, u, tod):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *pal["top"])
    g.add_color_stop_rgb(1, *pal["bot"])
    ctx.set_source(g)
    ctx.paint()
    if pal.get("night"):
        for i in range(70):
            x = _h01(i, 1) * W
            y = _h01(i, 2) * H * 0.55
            a = 0.45 + 0.4 * math.sin(t * 2 + i)
            ctx.set_source_rgba(1, 1, 0.95, max(0.1, a))
            ctx.arc(x, y, (0.6 + _h01(i, 3) * 1.2) * u, 0, TAU)
            ctx.fill()
        mx, my = 0.80 * W, 0.18 * H
        glow = cairo.RadialGradient(mx, my, 0, mx, my, 0.25 * H)
        glow.add_color_stop_rgba(0, 0.9, 0.92, 1.0, 0.45)
        glow.add_color_stop_rgba(1, 0.9, 0.92, 1.0, 0.0)
        ctx.set_source(glow)
        ctx.arc(mx, my, 0.25 * H, 0, TAU)
        ctx.fill()
        _circle(ctx, mx, my, 30 * u, (0.93, 0.93, 0.86), outline=False)
    else:
        sx, sy = pal["sun_f"][0] * W, pal["sun_f"][1] * H
        sc = pal["sun"]
        glow = cairo.RadialGradient(sx, sy, 0, sx, sy, 0.42 * H)
        glow.add_color_stop_rgba(0, sc[0], sc[1], sc[2], 0.85)
        glow.add_color_stop_rgba(1, sc[0], sc[1], sc[2], 0.0)
        ctx.set_source(glow)
        ctx.arc(sx, sy, 0.42 * H, 0, TAU)
        ctx.fill()
        _circle(ctx, sx, sy, 22 * u, sc, outline=False)
    cloud_col = mix(pal["bot"], (1, 1, 1), 0.7)
    for i in range(4):
        x = (_h01(i, 5) * 1.4 * W + t * (8 + 3 * i) * u) % (1.4 * W) - 0.2 * W
        y = (0.08 + 0.25 * _h01(i, 6)) * H
        s = (0.9 + 0.6 * _h01(i, 7)) * u
        for dx, dy, r in ((0, 0, 26), (24, -8, 34), (50, 0, 24)):
            _blob(ctx, x + dx * s, y + dy * s, r * s, cloud_col, 0.75 if not pal.get("night") else 0.12)


def _far(ctx, W, H, pal, off, t, u):
    sun_left = pal["sun_f"][0] < 0.5
    haze = pal["haze"]
    far_col = mix(pal["lit"], haze, 0.45)
    far_dark = mix(pal["dark"], haze, 0.45)
    _ridge(ctx, W, 0.56 * H, 0.22 * H, 1.2, 0.42 * W, 0.22 * H, 0.10 * W,
           far_col, far_dark, sun_left, off, H, step=32.0)
    _mist(ctx, W, H, 0.50 * H, haze, 0.35, t, off, u)
    _ridge(ctx, W, 0.66 * H, 0.16 * H, 4.0, 0.5 * W, 0.0, 1.0,
           pal["lit"], pal["dark"], sun_left, off, H, step=32.0)
    _mist(ctx, W, H, 0.60 * H, haze, 0.28, t, off, u)


def _mid(ctx, W, H, pal, off, t, u):
    yg = 0.56 * H
    g = cairo.LinearGradient(0, yg, 0, H)
    g.add_color_stop_rgb(0, *shade(pal["ground"], 1.05))
    g.add_color_stop_rgb(1, *shade(pal["ground"], 0.85))
    ctx.set_source(g)
    ctx.rectangle(0, yg, W, H - yg)
    ctx.fill()
    k = (0.5 - pal["sun_f"][0]) * 2 * pal["sh"] * 0.5
    for i in range(11):
        x = (i + 0.5) * W / 11 + off
        if abs((x - off) - 0.5 * W) < 0.12 * W:
            continue
        h = (80 + 50 * _h01(i, 8)) * u
        _pine(ctx, x, yg + 4 * u, h, u, mix(pal["dark"], pal["lit"], 0.35 + 0.4 * _h01(i, 10)), pal, k)
    cx = 0.5 * W + off
    _altar(ctx, cx, yg + 6 * u, u, t, pal, k)
    for row, (yb, s, f) in enumerate(((0.61 * H, 1.0 * u, 0.0), (0.655 * H, 1.2 * u, 0.25))):
        cloth = mix(shade(TRAN_RED, 0.85), pal["haze"], f)
        bronze = mix(TRAN_BROWN, pal["haze"], f)
        for side in (-1, 1):
            for i in range(5):
                x = cx + side * (0.24 * W + i * 0.075 * W)
                _soldier(ctx, x, yb, s, cloth, bronze)


def _near(ctx, W, H, pal, off, t, u):
    trunk = (0.30, 0.20, 0.13)
    leaf = mix(pal["ground"], (0.10, 0.25, 0.12), 0.5)
    for x0, side in ((0.035, 1), (0.965, -1)):
        x = x0 * W + off
        # tán cây tối phía sau, sáng phía nắng
        for cx_, cy_, r in ((x - 40 * u, 0.08 * H, 70), (x + 30 * u, 0.02 * H, 80), (x + 10 * u, 0.22 * H, 62)):
            _circle(ctx, cx_, cy_, r * u, shade(leaf, 0.8), lw=2.0)
            _circle(ctx, cx_ + 14 * u, cy_ - 12 * u, r * u * 0.55, shade(leaf, 1.15), outline=False)
        _poly(ctx, [(x - 24 * u, -10), (x + 24 * u, -10), (x + 18 * u, 0.94 * H), (x - 18 * u, 0.94 * H)],
              trunk, lw=2.2)
        _poly(ctx, [(x, -10), (x + 24 * u, -10), (x + 18 * u, 0.94 * H), (x, 0.94 * H)],
              shade(trunk, 0.6), outline=False)
    gy = 0.90 * H
    _poly(ctx, [(0, gy), (W, gy - 4 * u), (W, H), (0, H)], shade(pal["ground"], 0.7), outline=False)
    for i in range(8):
        x = _h01(i, 11) * W
        y = gy + 8 * u + _h01(i, 12) * 0.08 * H
        _blob(ctx, x, y + 14 * u, 30 * u, shade(pal["lit"], 0.6), 1.0)
        _blob(ctx, x - 6 * u, y + 8 * u, 16 * u, mix(pal["lit"], (1, 1, 1), 0.2), 0.9)
        for j in range(5):
            gx = x + 36 * u + j * 7 * u
            _seg(ctx, (gx, y + 20 * u), (gx + 4 * u * math.sin(t + j), y + 2 * u), 2.0 * u,
                 mix(pal["ground"], (0.2, 0.4, 0.15), 0.5), outline=False)


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC68. layer: sky|far|mid|near|all; cam_x (m) cho thị sai; tod: dawn|morning|noon|dusk|night."""
    pal = _pal(tod)
    u = H / 720.0
    layers = ["sky", "far", "mid", "near"] if layer == "all" else [layer]
    for name in layers:
        if name not in META["layers"]:
            continue
        off = -cam_x * PXM * PARA.get(name, 0.0)
        ctx.save()
        if name == "sky":
            _sky(ctx, W, H, pal, t, u, tod)
        elif name == "far":
            _far(ctx, W, H, pal, off, t, u)
        elif name == "mid":
            _mid(ctx, W, H, pal, off, t, u)
        elif name == "near":
            _near(ctx, W, H, pal, off, t, u)
        ctx.restore()
