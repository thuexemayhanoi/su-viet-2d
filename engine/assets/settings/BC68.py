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


def _cast_poly(ctx, pts, y0, k, ground, a=0.42):
    """Bóng đổ phẳng theo hướng nắng: điểm cao bị kéo ngang theo k*độ cao."""
    out = []
    for x, y in pts:
        hh = max(0.0, y0 - y)
        out.append((x + k * hh, y0 + 0.12 * hh))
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
    peak = pk * math.exp(-((w - w0) / pw) ** 2) * (1.0 - 0.35 * math.exp(-((w - w0) / (pw * 2.2)) ** 2))
    return base - amp * h - peak


def _ridge(ctx, W, base, amp, seed, w0, pk, pw, col, dark, sun_left, off, ybot, step=48.0):
    top = []
    x = -40.0
    while x <= W + 60:
        top.append((x, _prof(x - off, base, amp, seed, w0, pk, pw)))
        x += step
    _poly(ctx, top + [(top[-1][0], ybot), (top[0][0], ybot)], col, outline=False)
    pk_sx = w0 + off
    side = [p for p in top if (p[0] >= pk_sx) == (not sun_left)]
    if len(side) > 1:
        _poly(ctx, side + [(side[-1][0], ybot), (side[0][0], ybot)], dark, outline=False)
    # đường viền sáng phía nắng
    ctx.move_to(*top[0])
    for p in top[1:]:
        ctx.line_to(*p)
    c = mix(col, (1, 1, 1), 0.35)
    ctx.set_source_rgba(c[0], c[1], c[2], 0.6)
    ctx.set_line_width(1.5)
    ctx.stroke()


def _mist(ctx, W, H, y, col, a, t, off, u):
    for i in range(2):
        x = (_h01(i, y) * 1.3 * W + off * 0.5 + t * 6 * u * (1 + i % 2)) % (1.3 * W) - 0.15 * W
        _blob(ctx, x, y + _h01(i, y + 3) * 20 * u, (130 + 80 * _h01(i, 9)) * u, col, a)


def _face(ctx, x, y, s):
    ink = (0.08, 0.05, 0.04)
    ctx.set_source_rgba(*ink, 1)
    ctx.arc(x - 2.2 * s, y, 0.9 * s, 0, TAU); ctx.fill()
    ctx.arc(x + 2.2 * s, y, 0.9 * s, 0, TAU); ctx.fill()
    _seg(ctx, (x - 3.5 * s, y - 2.5 * s), (x - 1 * s, y - 3 * s), 0.8 * s, ink, outline=False)
    _seg(ctx, (x + 1 * s, y - 3 * s), (x + 3.5 * s, y - 2.5 * s), 0.8 * s, ink, outline=False)
    _seg(ctx, (x - 1.5 * s, y + 3 * s), (x + 1.5 * s, y + 3 * s), 0.7 * s, (0.45, 0.2, 0.15), outline=False)


def _soldier(ctx, x, yb, s, cloth, bronze, dark_side, shadow_k):
    """Lính Trần: áo đỏ, mảng tối phía khuất nắng, mũ đồng có mào, mặt đọc được, giáo có tua, bóng chân."""
    _poly(ctx, [(x - 6 * s, yb), (x + 6 * s + shadow_k * 30 * s, yb + 2 * s), (x + 8 * s + shadow_k * 30 * s, yb + 3 * s),
                (x - 6 * s, yb + 3 * s)], (0.05, 0.07, 0.04), outline=False)
    _poly(ctx, [(x - 7 * s, yb), (x + 7 * s, yb), (x + 8 * s, yb - 34 * s), (x - 8 * s, yb - 34 * s)],
          cloth, lw=1.3 * s)
    sx = x + (3 * s if dark_side else -7 * s)
    _poly(ctx, [(sx, yb - 1 * s), (sx + 4 * s, yb - 1 * s), (sx + 4 * s, yb - 33 * s), (sx, yb - 33 * s)],
          shade(cloth, 0.6), outline=False)
    _seg(ctx, (x - 7 * s, yb - 26 * s), (x + 7 * s, yb - 26 * s), 1.6 * s, TRAN_GOLD)
    _circle(ctx, x, yb - 42 * s, 5.5 * s, (0.80, 0.62, 0.46), lw=1.2 * s)
    _face(ctx, x, yb - 42 * s, s)
    _poly(ctx, [(x - 7 * s, yb - 44 * s), (x + 7 * s, yb - 44 * s), (x + 3 * s, yb - 53 * s),
                (x - 3 * s, yb - 53 * s)], bronze, lw=1.2 * s)
    _seg(ctx, (x, yb - 53 * s), (x, yb - 58 * s), 2.2 * s, TRAN_RED)
    _seg(ctx, (x + 7 * s, yb - 6 * s), (x + 7 * s, yb - 110 * s), 1.8 * s, (0.42, 0.30, 0.18))
    _poly(ctx, [(x + 7 * s, yb - 124 * s), (x + 3 * s, yb - 108 * s), (x + 11 * s, yb - 108 * s)],
          (0.80, 0.80, 0.84), lw=1.0 * s)
    _poly(ctx, [(x + 7 * s, yb - 100 * s), (x + 13 * s, yb - 98 * s), (x + 12 * s, yb - 88 * s), (x + 7 * s, yb - 90 * s)],
          TRAN_GOLD, lw=0.8 * s)


def _flag(ctx, x, ytop, ht, u, t, ph):
    w = math.sin(t * 3 + ph) * 5 * u
    _seg(ctx, (x, ytop), (x, ytop + ht), 2.6 * u, TRAN_BROWN)
    _circle(ctx, x, ytop - 3 * u, 3 * u, TRAN_GOLD, lw=1.0)
    ctx.move_to(x, ytop)
    ctx.curve_to(x + 18 * u, ytop + w, x + 36 * u, ytop - w, x + 54 * u, ytop + w)
    ctx.line_to(x + 54 * u, ytop + 44 * u + w)
    ctx.curve_to(x + 36 * u, ytop + 44 * u - w, x + 18 * u, ytop + 44 * u + w, x, ytop + 44 * u)
    ctx.close_path()
    ctx.set_source_rgba(*TRAN_RED, 1)
    ctx.fill_preserve()
    ctx.set_line_width(1.6 * u)
    ctx.set_source_rgba(*TRAN_GOLD, 1)
    ctx.stroke()


def _eave_roof(ctx, cx, rt, half, lift, u, dark, sun_left):
    """Mái ngói hai đầu cong (đao), hàng ngói ngang, nửa mái phía khuất nắng tối hơn."""
    ctx.move_to(cx - half * u, rt + 4 * u)
    ctx.curve_to(cx - half * 0.6 * u, rt + 2 * u, cx - half * 0.9 * u, rt - 6 * u, cx - (half + 14) * u, rt - lift * u)
    ctx.line_to(cx + (half + 14) * u, rt - lift * u)
    ctx.curve_to(cx + half * 0.9 * u, rt - 6 * u, cx + half * 0.6 * u, rt + 2 * u, cx + half * u, rt + 4 * u)
    ctx.close_path()
    ctx.set_source_rgba(*dark, 1)
    ctx.fill_preserve()
    ctx.set_line_width(2.0)
    ctx.set_source_rgba(*OUTLINE, 1)
    ctx.stroke()
    ds = 1 if sun_left else -1
    _poly(ctx, [(cx + ds * 4 * u, rt - lift * u), (cx + ds * (half + 12) * u, rt - lift * u),
                (cx + ds * half * u, rt + 3 * u), (cx + ds * 4 * u, rt + 3 * u)], shade(dark, 0.72), outline=False)
    for j in range(1, 5):
        yy = rt - lift * u * j / 5 + 3 * u
        _seg(ctx, (cx - (half - 6) * u, yy), (cx + (half - 6) * u, yy), 1.2 * u, shade(dark, 0.6), outline=False)
    _seg(ctx, (cx - (half + 6) * u, rt - lift * u), (cx + (half + 6) * u, rt - lift * u), 3.5 * u, TRAN_GOLD)
    for sx in (-1, 1):  # đầu đao
        _circle(ctx, cx + sx * (half + 14) * u, rt - lift * u, 3.2 * u, TRAN_GOLD, lw=1.0)


def _incense(ctx, x, y, u, t, pal, sun_left):
    """Lư hương đồng ba chân, khói bay lên."""
    bz = mix((0.72, 0.5, 0.18), pal["lit"], 0.25)
    for lx in (-9, 9):
        _seg(ctx, (x + lx * u, y - 8 * u), (x + lx * 1.3 * u, y), 3 * u, shade(bz, 0.7))
    _poly(ctx, [(x - 14 * u, y - 24 * u), (x + 14 * u, y - 24 * u), (x + 10 * u, y - 8 * u), (x - 10 * u, y - 8 * u)], bz, lw=1.6)
    _poly(ctx, [(x + (2 if sun_left else -14) * u, y - 24 * u), (x + (14 if sun_left else -2) * u, y - 24 * u),
                (x + (10 if sun_left else -3) * u, y - 8 * u), (x + (2 if sun_left else -10) * u, y - 8 * u)],
          shade(bz, 0.7), outline=False)
    _seg(ctx, (x - 14 * u, y - 25 * u), (x + 14 * u, y - 25 * u), 2.5 * u, TRAN_GOLD)
    ctx.move_to(x, y - 26 * u)
    for i in range(1, 6):
        ctx.line_to(x + math.sin(t * 1.5 + i) * 6 * u * i / 3, y - (26 + i * 12) * u)
    ctx.set_source_rgba(0.92, 0.92, 0.92, 0.55)
    ctx.set_line_width(3 * u)
    ctx.stroke()


def _altar(ctx, cx, y0, u, t, pal, k, sun_left):
    ua = u * 1.3
    tiers = [(290, 42), (220, 38)]
    shade_red = shade(TRAN_RED, 0.78)
    ground = pal["ground"]
    lit = pal["lit"]
    # bóng đổ bệ đàn xuống nền
    _cast_poly(ctx, [(cx - 150 * ua, y0), (cx + 150 * ua, y0), (cx + 110 * ua, y0 - 80 * ua), (cx - 110 * ua, y0 - 80 * ua)],
               y0 + 14 * ua, k, ground, 0.35)
    for i in range(3):  # thềm đá
        hw = (330 - i * 26) * ua / 2
        yb = y0 + i * 6 * ua
        _poly(ctx, [(cx - hw, yb), (cx + hw, yb), (cx + hw + 4 * ua, yb + 6 * ua), (cx - hw - 4 * ua, yb + 6 * ua)],
              shade(lit, 0.78 - 0.08 * i), lw=1.5)
    y = y0 + 6 * ua
    ds = 1 if sun_left else -1
    for w, h in tiers:
        hw = w * ua / 2
        pts = [(cx - hw, y), (cx + hw, y), (cx + hw, y - h * ua), (cx - hw, y - h * ua)]
        _poly(ctx, pts, shade_red, lw=2.0)
        # mảng tối phía khuất nắng, vệt sáng phía nắng
        _poly(ctx, [(cx + ds * hw - ds * 14 * ua, y - 2 * ua), (cx + ds * hw, y - 2 * ua), (cx + ds * hw, y - h * ua),
                    (cx + ds * hw - ds * 14 * ua, y - h * ua)], shade(shade_red, 0.68), outline=False)
        _poly(ctx, [(cx - ds * hw, y - 2 * ua), (cx - ds * hw + ds * 5 * ua, y - 2 * ua),
                    (cx - ds * hw + ds * 5 * ua, y - h * ua), (cx - ds * hw, y - h * ua)],
              mix(shade_red, (1, 0.8, 0.6), 0.3), outline=False)
        # cửa gỗ có khung vàng
        _poly(ctx, [(cx - 22 * ua, y - 3 * ua), (cx + 22 * ua, y - 3 * ua), (cx + 22 * ua, y - h * ua + 5 * ua),
                    (cx - 22 * ua, y - h * ua + 5 * ua)], (0.14, 0.06, 0.05), lw=1.5)
        _seg(ctx, (cx, y - 3 * ua), (cx, y - h * ua + 5 * ua), 1.5 * ua, TRAN_GOLD, outline=False)
        _seg(ctx, (cx - hw, y - h * ua + 1.5 * ua), (cx + hw, y - h * ua + 1.5 * ua), 3 * ua, TRAN_GOLD)
        for lx in (-1, 1):
            for dx in (-0.85, -0.5, 0.5, 0.85):  # cột gỗ
                pass
            _poly(ctx, [(cx + lx * hw - 6 * ua, y), (cx + lx * hw + 6 * ua, y), (cx + lx * hw + 6 * ua, y + 5 * ua),
                        (cx + lx * hw - 6 * ua, y + 5 * ua)], shade(lit, 0.7), lw=1.0)
        y -= h * ua
    rt = y
    _cast_poly(ctx, [(cx - 170 * ua, rt + 2 * ua), (cx + 170 * ua, rt + 2 * ua), (cx, rt - 30 * ua)], y0, k, ground, a=0.25)
    _eave_roof(ctx, cx, rt + 6 * ua, 165, 26, ua, TRAN_RED, sun_left)
    _eave_roof(ctx, cx, rt - 26 * ua, 110, 22, ua, shade(TRAN_RED, 0.9), sun_left)
    _seg(ctx, (cx - 60 * ua, rt - 55 * ua), (cx + 60 * ua, rt - 55 * ua), 2.2 * ua, TRAN_GOLD)
    # đèn lồng treo dưới mái
    for lx in (-120, -60, 60, 120):
        sw = math.sin(t * 2 + lx) * 1.5 * ua
        _seg(ctx, (cx + lx * ua, rt + 8 * ua), (cx + lx * ua + sw, rt + 18 * ua), 1.2 * ua, TRAN_BROWN, outline=False)
        _circle(ctx, cx + lx * ua + sw, rt + 24 * ua, 6 * ua, (0.85, 0.15, 0.1), lw=1.2)
        _seg(ctx, (cx + lx * ua + sw - 4 * ua, rt + 24 * ua), (cx + lx * ua + sw + 4 * ua, rt + 24 * ua), 1.2 * ua,
             TRAN_GOLD, outline=False)
    for sx, ph in ((-150, 0.0), (150, 1.7)):
        _flag(ctx, cx + sx * ua, rt - 150 * ua, 200 * ua, ua, t, ph)
    # bậc giữa dẫn lên đàn và lư hương
    for i in range(3):
        hw = (70 - i * 10) * ua
        yb = y0 + (i * 6 + 6) * ua
        _poly(ctx, [(cx - hw, yb), (cx + hw, yb), (cx + hw, yb + 6 * ua), (cx - hw, yb + 6 * ua)],
              shade(lit, 1.0 - 0.1 * i), lw=1.3)
    _incense(ctx, cx, y0 + 30 * ua, ua, t, pal, sun_left)


def _pine(ctx, x, yb, h, u, col, pal, k, sun_left):
    _cast_poly(ctx, [(x - h * 0.2, yb), (x + h * 0.2, yb), (x, yb - h * 0.9)], yb, k, pal["ground"], a=0.35)
    _seg(ctx, (x, yb), (x, yb - h * 0.45), 3 * u, (0.30, 0.20, 0.12))
    for i in range(3):
        yb_i = yb - h * (0.38 + 0.24 * i)
        apex = yb_i - h * 0.42
        hw = h * (0.23 - 0.03 * i)
        _poly(ctx, [(x - hw, yb_i), (x + hw, yb_i), (x, apex)], col, lw=1.6)
        far = (x + hw) if sun_left else (x - hw)
        _poly(ctx, [(x, apex), (far, yb_i), (x, yb_i)], shade(col, 0.64), outline=False)
        near = (x - hw) if sun_left else (x + hw)
        _seg(ctx, (x, apex + 2), (near * 0.9 + x * 0.1, yb_i - 1), 1.2 * u, mix(col, (1, 1, 0.8), 0.3), outline=False)


def _sky(ctx, W, H, pal, t, u, tod):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *pal["top"])
    g.add_color_stop_rgb(1, *pal["bot"])
    ctx.set_source(g)
    ctx.paint()
    if pal.get("night"):
        for i in range(45):
            a = 0.45 + 0.4 * math.sin(t * 2 + i)
            ctx.set_source_rgba(1, 1, 0.95, max(0.1, a))
            ctx.arc(_h01(i, 1) * W, _h01(i, 2) * H * 0.55, (0.6 + _h01(i, 3) * 1.2) * u, 0, TAU)
            ctx.fill()
        _circle(ctx, 0.80 * W, 0.18 * H, 30 * u, (0.93, 0.93, 0.86), outline=False)
    else:
        sx, sy = pal["sun_f"][0] * W, pal["sun_f"][1] * H
        sc = pal["sun"]
        R = 0.42 * H
        glow = cairo.RadialGradient(sx, sy, 0, sx, sy, R)
        glow.add_color_stop_rgba(0, sc[0], sc[1], sc[2], 0.85)
        glow.add_color_stop_rgba(1, sc[0], sc[1], sc[2], 0.0)
        ctx.set_source(glow)
        ctx.arc(sx, sy, R, 0, TAU)
        ctx.fill()
        _circle(ctx, sx, sy, 22 * u, sc, outline=False)
    cloud_col = mix(pal["bot"], (1, 1, 1), 0.7)
    for i in range(2):
        x = (_h01(i, 5) * 1.4 * W + t * (8 + 3 * i) * u) % (1.4 * W) - 0.2 * W
        y = (0.08 + 0.25 * _h01(i, 6)) * H
        s = (0.9 + 0.6 * _h01(i, 7)) * u
        a = 0.75 if not pal.get("night") else 0.12
        for dx, dy, r in ((0, 0, 26), (30, -8, 34)):
            _blob(ctx, x + dx * s, y + dy * s, r * s, cloud_col, a)


def _far(ctx, W, H, pal, off, t, u):
    sun_left = pal["sun_f"][0] < 0.5
    haze = pal["haze"]
    _ridge(ctx, W, 0.56 * H, 0.22 * H, 1.2, 0.42 * W, 0.22 * H, 0.10 * W,
           mix(pal["lit"], haze, 0.45), mix(pal["dark"], haze, 0.45), sun_left, off, H)
    _mist(ctx, W, H, 0.50 * H, haze, 0.35, t, off, u)
    _ridge(ctx, W, 0.66 * H, 0.16 * H, 4.0, 0.5 * W, 0.0, 1.0,
           pal["lit"], pal["dark"], sun_left, off, H)
    _mist(ctx, W, H, 0.60 * H, haze, 0.28, t, off, u)


def _mid(ctx, W, H, pal, off, t, u):
    yg = 0.56 * H
    g = cairo.LinearGradient(0, yg, 0, H)
    g.add_color_stop_rgb(0, *shade(pal["ground"], 1.05))
    g.add_color_stop_rgb(1, *shade(pal["ground"], 0.85))
    ctx.set_source(g)
    ctx.rectangle(0, yg, W, H - yg)
    ctx.fill()
    sun_left = pal["sun_f"][0] < 0.5
    k = (0.5 - pal["sun_f"][0]) * 2 * pal["sh"] * 0.5
    # vệt sáng nắng trên nền cỏ
    sxp = pal["sun_f"][0] * W
    _blob(ctx, sxp, yg + 0.22 * H, 0.35 * W, mix(pal["sun"], pal["ground"], 0.5), 0.18)
    for i in range(9):
        x = (i + 0.5) * W / 9 + off
        if abs((x - off) - 0.5 * W) < 0.13 * W:
            continue
        h = (80 + 50 * _h01(i, 8)) * u
        _pine(ctx, x, yg + 4 * u, h, u, mix(pal["dark"], pal["lit"], 0.35 + 0.4 * _h01(i, 10)), pal, k, sun_left)
    cx = 0.5 * W + off
    _altar(ctx, cx, yg + 6 * u, u, t, pal, k, sun_left)
    dark_side = not sun_left
    for yb, s, f in ((0.62 * H, 1.25 * u, 0.0), (0.70 * H, 1.55 * u, 0.0)):
        cloth = mix(shade(TRAN_RED, 0.85), pal["haze"], f)
        bronze = mix(TRAN_BROWN, pal["haze"], f)
        for side in (-1, 1):
            for i in range(4):
                x = cx + side * (0.25 * W + i * 0.085 * W)
                _soldier(ctx, x, yb, s, cloth, bronze, dark_side, k * 0.25)


def _near(ctx, W, H, pal, off, t, u):
    trunk = (0.30, 0.20, 0.13)
    leaf = mix(pal["ground"], (0.10, 0.25, 0.12), 0.5)
    sun_left = pal["sun_f"][0] < 0.5
    for x0 in (0.035, 0.965):
        x = x0 * W + off
        for cx_, cy_, r in ((x - 40 * u, 0.08 * H, 70), (x + 30 * u, 0.02 * H, 80), (x + 10 * u, 0.22 * H, 62)):
            _circle(ctx, cx_, cy_, r * u, shade(leaf, 0.8), lw=2.0)
            _circle(ctx, cx_ + (-14 if sun_left else 14) * u, cy_ - 12 * u, r * u * 0.55, shade(leaf, 1.15), outline=False)
        _poly(ctx, [(x - 24 * u, -10), (x + 24 * u, -10), (x + 18 * u, 0.94 * H), (x - 18 * u, 0.94 * H)], trunk, lw=2.2)
        ds = 1 if sun_left else -1
        _poly(ctx, [(x + ds * 6 * u, -10), (x + ds * 24 * u, -10), (x + ds * 18 * u, 0.94 * H), (x + ds * 5 * u, 0.94 * H)],
              shade(trunk, 0.68), outline=False)
        _seg(ctx, (x - ds * 12 * u, 0.1 * H), (x - ds * 11 * u, 0.8 * H), 1.8 * u, shade(trunk, 1.35), outline=False)
        _seg(ctx, (x + ds * 2 * u, 0.3 * H), (x + ds * 3 * u, 0.7 * H), 1.5 * u, shade(trunk, 0.5), outline=False)
    gy = 0.90 * H
    _poly(ctx, [(0, gy), (W, gy - 4 * u), (W, H), (0, H)], shade(pal["ground"], 0.7), outline=False)
    for i in range(5):
        x = _h01(i, 11) * W
        y = gy + 8 * u + _h01(i, 12) * 0.08 * H
        _blob(ctx, x, y + 14 * u, 30 * u, shade(pal["lit"], 0.6), 1.0)
        _blob(ctx, x - 6 * u, y + 8 * u, 16 * u, mix(pal["lit"], (1, 1, 1), 0.2), 0.9)
        for j in range(3):
            gx = x + 36 * u + j * 9 * u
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
