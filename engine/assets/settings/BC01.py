# -*- coding: utf-8 -*-
"""BC01 - Thành Cổ Loa (vòng xoắn): bối cảnh cắt giấy 2D bằng pycairo.
Chỉ dùng math, random.Random(seed) cục bộ và cairo. Không đọc file, không mạng."""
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

META = {"id": "BC01", "ten": "Thành Cổ Loa (vòng xoắn)", "layers": ["sky", "far", "mid", "near"]}

PXM = 8.0
PARALLAX = {"sky": 0.01, "far": 0.05, "mid": 0.25, "near": 1.0}
OUTLINE = (0.10, 0.07, 0.05)
TAU = math.tau
EARTH = (0.60, 0.47, 0.32)
STONE = (0.55, 0.52, 0.47)
WOOD = (0.40, 0.27, 0.15)
TILE = (0.26, 0.23, 0.22)
GRASS = (0.44, 0.58, 0.26)
LEAF = (0.24, 0.45, 0.22)
BRONZE = (0.55, 0.42, 0.20)
CLAY = (0.66, 0.42, 0.26)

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

WALLS = [(0.575, 0.12, 0.28), (0.625, 0.15, 0.55), (0.670, 0.17, 0.80)]
_STARS = [(random.Random(42).random(), random.Random(43).random()) for _ in range(0)]


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _mul(c, f):
    return tuple(max(0.0, min(1.0, x * f)) for x in c)


def _light(c, P, face=1.0):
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
    """Bóng đổ trên đất: lệch theo hướng nắng k; đêm nhạt hơn."""
    if P["night"]:
        alpha *= 0.5
    dx = max(-4.0 * h, min(4.0 * h, P["k"] * h)) if h > 0 else 0.0
    dx = dx if abs(dx) > 1 else 0.0
    _poly(ctx, [(x0, gy - 2), (x1, gy - 2), (x1 + dx, gy + 8), (x0 + dx, gy + 8)],
          (0.05, 0.04, 0.03), outline=False, a=alpha)
    _poly(ctx, [(x0 + 4, gy - 1), (x1 - 4, gy - 1), (x1 - 4, gy + 3), (x0 + 4, gy + 3)],
          (0.05, 0.04, 0.03), outline=False, a=alpha * 0.8)


def _hfield(wx, W):
    u = TAU * wx / (2.0 * W)
    v = 0.5 + 0.30 * math.sin(u) + 0.15 * math.sin(2.3 * u + 1.1) + 0.07 * math.sin(5.7 * u + 0.3)
    return max(0.0, min(1.0, v))


def _sky(ctx, W, H, t, cam_x, P):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0.0, *P["top"])
    g.add_color_stop_rgb(0.7, *_mix(P["top"], P["bot"], 0.6))
    g.add_color_stop_rgb(1.0, *P["bot"])
    ctx.set_source(g)
    ctx.paint()
    off = -cam_x * PXM * PARALLAX["sky"]
    if P["night"]:
        rng = random.Random(42)
        for _ in range(45):
            x = rng.random() * W
            y = rng.random() * H * 0.5
            _circle(ctx, (x + off) % W, y, 0.8 + rng.random() * 1.2, (0.95, 0.95, 1.0), a=0.6 + 0.4 * rng.random())
    sx, sy = P["sx"] * W, P["sy"] * H
    r = 0.05 * H if P["night"] else 0.085 * H
    halo = cairo.RadialGradient(sx, sy, r * 0.6, sx, sy, r * 3.6)
    halo.add_color_stop_rgba(0.0, *P["sun"], 0.5)
    halo.add_color_stop_rgba(1.0, *P["sun"], 0.0)
    ctx.set_source(halo)
    ctx.arc(sx, sy, r * 3.6, 0, TAU)
    ctx.fill()
    _circle(ctx, sx, sy, r, P["sun"], outline=True, lw=1.2)
    cloud = _mix((0.97, 0.96, 0.94), P["bot"], 0.25) if not P["night"] else (0.22, 0.25, 0.38)
    for fx, fy, s in ((0.12, 0.14, 1.0), (0.46, 0.09, 0.7), (0.80, 0.19, 1.2)):
        cx = ((fx * W + off * 0.5 + t * 6.0 * s) % (W * 1.3)) - W * 0.15
        cy = fy * H
        _cumulus(ctx, cx + 26 * s, cy + 20 * s, 100 * s, cloud,
                 _mix(cloud, P["bot"] if not P["night"] else (0.10, 0.12, 0.22), 0.35), a=0.9)


def _far(ctx, W, H, t, cam_x, P):
    off = -cam_x * PXM * PARALLAX["far"]
    haze = _mix(P["bot"], P["top"], 0.35)
    for base_k, amp, col, step in ((0.60, 0.40, (0.36, 0.46, 0.46), 16),
                                   (0.62, 0.26, (0.30, 0.38, 0.40), 18)):
        base = base_k * H
        pts = [(0, base)]
        for i in range(0, W + step + 1, step):
            pts.append((i, base - H * amp * _hfield(i - off, W)))
        pts.append((W, base))
        _poly(ctx, pts, _light(_mix(col, haze, 0.45), P, 0.9), outline=True, lw=1.2)


def _merlons(ctx, x0, x1, top, P, rng):
    for xx in range(int(x0 + 40), int(x1 - 40), 34):
        hh = 12 + rng.random() * 3
        _poly(ctx, [(xx, top + 2), (xx + 13, top + 2), (xx + 13, top - hh), (xx, top - hh)],
              _light(STONE, P, 1.05), lw=1.0)


def _gate(ctx, gx, base, th, P, W, H):
    """Cổng thành: thân đá lớn, vòm cửa đá, mái cong hai tầng, bờm bronze."""
    tw = 0.078 * W
    top = base
    body = _light(WOOD, P)
    stone = _light(STONE, P, 0.95)
    _poly(ctx, [(gx - tw * 0.6, top + 2), (gx + tw * 0.6, top + 2), (gx + tw * 0.6, top - th * 0.35),
                (gx - tw * 0.6, top - th * 0.35)], stone)
    _poly(ctx, [(gx - tw / 2, top - th * 0.35), (gx + tw / 2, top - th * 0.35), (gx + tw / 2, top - th),
                (gx - tw / 2, top - th)], body)
    for k in range(1, 4):
        _seg(ctx, (gx - tw / 2, top - th * k / 4), (gx + tw / 2, top - th * k / 4), 1.0, _mul(body, 0.7), a=0.7)
    # vòm cửa đá có khung
    _poly(ctx, [(gx - tw * 0.24, top), (gx + tw * 0.24, top), (gx + tw * 0.24, top - th * 0.36),
                (gx, top - th * 0.50), (gx - tw * 0.24, top - th * 0.36)], (0.14, 0.09, 0.06), outline=False)
    _seg(ctx, (gx - tw * 0.28, top), (gx - tw * 0.28, top - th * 0.36), 1.5, _light(STONE, P, 1.2))
    _seg(ctx, (gx + tw * 0.28, top), (gx + tw * 0.28, top - th * 0.36), 1.5, _light(STONE, P, 1.2))
    for lvl in range(2):
        ey = top - th - lvl * 16
        ew = tw * (1.05 - 0.22 * lvl)
        roof_c = _light(TILE, P, 1.0)
        ctx.move_to(gx - ew, ey - 2)
        ctx.curve_to(gx - ew * 0.6, ey - 4, gx - tw * 0.4, ey - 13, gx, ey - 13)
        ctx.curve_to(gx + tw * 0.4, ey - 13, gx + ew * 0.6, ey - 4, gx + ew, ey - 2)
        ctx.line_to(gx + ew * 0.7, ey + 5)
        ctx.line_to(gx - ew * 0.7, ey + 5)
        ctx.close_path()
        _c(ctx, roof_c); ctx.fill_preserve(); ctx.set_line_width(1.4); _c(ctx, OUTLINE); ctx.stroke()
        _seg(ctx, (gx - ew * 0.6, ey + 2), (gx + ew * 0.6, ey + 2), 1.2, _light((0.45, 0.42, 0.40), P), a=0.8)
        _circle(ctx, gx - ew, ey - 2, 2.4, _light(BRONZE, P), outline=False)
        _circle(ctx, gx + ew, ey - 2, 2.4, _light(BRONZE, P), outline=False)
    _seg(ctx, (gx - tw * 0.4, top - th - 36), (gx + tw * 0.4, top - th - 36), 3, _light((0.85, 0.65, 0.25), P))
    _shadow(ctx, gx - tw * 0.5, gx + tw * 0.5, base + 6, th * 0.5, P, alpha=0.22)


def _wall(ctx, W, H, P, i, off, rng):
    bk, hk, gk = WALLS[i]
    base, h = bk * H, hk * H
    top = base - h
    x0, x1 = -20, W + 20
    split = 0.5 * W
    lit = _light(EARTH, P, 1.0)
    dark = _light(EARTH, P, 0.62)
    _poly(ctx, [(x0, base), (x0 + 30, top), (x1 - 30, top), (x1, base)], lit)
    if P["k"] >= 0:
        _poly(ctx, [(split, top), (x1 - 30, top), (x1, base), (split, base)], dark, outline=False)
        _seg(ctx, (split, top), (split, base), 2.0, _light((0.85, 0.78, 0.6), P), a=0.4)
    else:
        _poly(ctx, [(x0, base), (x0 + 30, top), (split, top), (split, base)], dark, outline=False)
    rows = 5
    for j in range(1, rows):
        yy = top + h * j / rows
        _seg(ctx, (x0 + 30, yy), (x1 - 30, yy), 1.1, _mul(dark, 0.7), a=0.6)
        for k, xx in enumerate(range(int(x0 + 40), int(x1 - 40), 60)):
            xo = xx + (30 if (j + k) % 2 else 0)
            _seg(ctx, (xo, yy), (xo, yy + h / rows), 1.0, _mul(dark, 0.75), a=0.5)
    _seg(ctx, (x0 + 30, top + 1), (x1 - 30, top + 1), 1.6, _light((0.85, 0.78, 0.60), P), a=0.6)
    # chân tường đắp đất và bóng hắt xuống đất
    _poly(ctx, [(x0, base), (x1, base), (x1, base + 12), (x0, base + 12)], _mul(dark, 0.5), outline=False, a=0.4)
    _merlons(ctx, x0, x1, top, P, rng)
    gx = gk * W + off
    _poly(ctx, [(gx - 18, base), (gx - 18, base - h * 0.55), (gx, base - h * 0.7), (gx + 18, base - h * 0.55),
                (gx + 18, base)], (0.16, 0.10, 0.07), outline=False)
    _gate(ctx, gx, top, 0.085 * H, P, W, H)


def _moat(ctx, W, P, y0, y1, t):
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgb(0, *_light((0.22, 0.40, 0.44), P))
    g.add_color_stop_rgb(1, *_light((0.14, 0.26, 0.30), P))
    ctx.set_source(g)
    ctx.rectangle(-20, y0, W + 40, y1 - y0)
    ctx.fill()
    for k in range(3):
        yy = y0 + (y1 - y0) * (0.25 + 0.5 * ((k * 0.37) % 1.0))
        xx = (k * 173 + t * 40) % (W + 80) - 40
        _seg(ctx, (xx, yy), (xx + 30, yy), 1.2, _light((0.85, 0.92, 0.95), P), a=0.45)


def _mid(ctx, W, H, t, cam_x, P):
    off = -cam_x * PXM * PARALLAX["mid"]
    rng = random.Random(7)
    _wall(ctx, W, H, P, 0, off, rng)
    _moat(ctx, W, P, 0.585 * H, 0.612 * H, t)
    _wall(ctx, W, H, P, 1, off, rng)
    _moat(ctx, W, P, 0.636 * H, 0.660 * H, t)
    _wall(ctx, W, H, P, 2, off, rng)
    gy0 = 0.672 * H
    _poly(ctx, [(-20, gy0), (W + 20, gy0), (W + 20, 0.90 * H), (-20, 0.90 * H)], _light(GRASS, P), outline=False)
    # cỏ xa theo hai dải sáng/tối để có chiều sâu
    _poly(ctx, [(-20, gy0 + 0.1 * H), (W + 20, gy0 + 0.1 * H), (W + 20, 0.90 * H), (-20, 0.90 * H)],
          _mul(_light(GRASS, P), 0.9), outline=False, a=0.6)
    for _ in range(14):
        xx = rng.random() * W
        yy = gy0 + rng.random() * (0.2 * H)
        _seg(ctx, (xx, yy), (xx - 2, yy - 5 - 4 * rng.random()), 1.0, _mul(GRASS, 0.7), a=0.7)


def _tree(ctx, x, gy, s, P, rng):
    h = 230 * s
    trunk = _light((0.36, 0.26, 0.17), P)
    trunk_hi = _light((0.52, 0.40, 0.27), P)
    _shadow(ctx, x - 90 * s, x + 90 * s, gy, h, P, alpha=0.34)
    sun = 1 if P["k"] >= 0 else -1
    # thân thon đều, chân loe, mấu gốc
    _poly(ctx, [(x - 20 * s, gy), (x + 20 * s, gy), (x + 11 * s, gy - 30 * s), (x + 6 * s, gy - h),
                (x - 6 * s, gy - h), (x - 11 * s, gy - 30 * s)], trunk)
    _seg(ctx, (x + sun * 5 * s, gy - 12 * s), (x + sun * 4 * s, gy - h + 12 * s), 3 * s, trunk_hi, a=0.7)
    cy = gy - h - 40 * s
    # cành chính, nối thân vào tán
    for ang, ln in ((-55, 95), (-22, 120), (28, 110), (58, 85)):
        a = math.radians(ang)
        tip = (x + math.sin(a) * ln * s, gy - h + math.cos(a) * -ln * 0.55 * s)
        _seg(ctx, (x, gy - h + 12 * s), tip, 6 * s, trunk)
    # tán lá: cụm lớn, bóng đổ phía khuất và điểm sáng phía nắng
    blobs = []
    for _ in range(6):
        a = rng.random() * TAU
        d = rng.random() * 80 * s
        blobs.append((x + math.cos(a) * d, cy + math.sin(a) * d * 0.55, (38 + rng.random() * 18) * s))
    for bx, by, r in blobs:
        _circle(ctx, bx, by, r, _light(LEAF, P, 0.5), outline=True, lw=1.2)
    for bx, by, r in blobs:
        _circle(ctx, bx - sun * r * 0.2, by - r * 0.25, r * 0.72, _light(LEAF, P, 0.95), outline=False)
    for bx, by, r in blobs[:3]:
        _circle(ctx, bx - sun * r * 0.45, by - r * 0.45, r * 0.32, _light(LEAF, P, 1.25), outline=False)


def _props(ctx, W, H, off, P, gy):
    """Đạo cụ tiền cảnh: trống đồng Đông Sơn (mặt, tang, chân), vại có nắp, giá giáo, bia đá khắc."""
    # trống đồng: mặt nổi, tang thon, chân trống trên bệ gỗ thấp
    bx, by = 0.22 * W + off, gy + 24
    _poly(ctx, [(bx - 10, by - 24), (bx + 10, by - 24), (bx + 8, by + 6), (bx - 8, by + 6)],
          _mul(_light(BRONZE, P), 0.85), lw=1.2)
    _poly(ctx, [(bx - 20, by + 6), (bx + 20, by + 6), (bx + 26, by + 12), (bx - 26, by + 12)], _light(WOOD, P), lw=1.0)
    _poly(ctx, [(bx - 30, by + 12), (bx + 30, by + 12), (bx + 26, by + 18), (bx - 26, by + 18)], _mul(WOOD, 0.8), lw=1.0)
    ctx.save(); ctx.translate(bx, by - 26)
    ctx.scale(1.0, 0.36)
    ctx.arc(0, 0, 34, 0, TAU)
    ctx.restore()
    _c(ctx, _light(BRONZE, P)); ctx.fill_preserve(); ctx.set_line_width(1.2); _c(ctx, OUTLINE); ctx.stroke()
    ctx.save(); ctx.translate(bx, by - 26); ctx.scale(1.0, 0.36)
    ctx.arc(0, 0, 22, 0, TAU); ctx.restore()
    _c(ctx, _mul(_light(BRONZE, P), 0.8)); ctx.fill_preserve(); ctx.set_line_width(1.0); _c(ctx, _mul(BRONZE, 0.4)); ctx.stroke()
    for k in range(8):
        a = TAU * k / 8
        _seg(ctx, (bx, by - 26), (bx + math.cos(a) * 11, by - 26 + math.sin(a) * 4), 1.2,
             _light((0.85, 0.7, 0.3), P), a=0.8)
    _circle(ctx, bx, by - 26, 3, _light((0.35, 0.55, 0.45), P), outline=False)
    _shadow(ctx, bx - 34, bx + 34, by + 18, 20, P, alpha=0.24)
    # vại gốm có nắp
    vx, vy = 0.80 * W + off, gy + 40
    _poly(ctx, [(vx - 22, vy - 46), (vx + 22, vy - 46), (vx + 28, vy - 14), (vx + 14, vy), (vx - 14, vy),
                (vx - 28, vy - 14)], _light(CLAY, P), lw=1.3)
    _poly(ctx, [(vx - 26, vy - 46), (vx + 26, vy - 46), (vx + 22, vy - 52), (vx - 22, vy - 52)],
          _light(TILE, P), lw=1.0)
    _seg(ctx, (vx - 18, vy - 30), (vx + 18, vy - 30), 1.5, _mul(CLAY, 0.6), a=0.7)
    _shadow(ctx, vx - 26, vx + 26, vy + 6, 30, P, alpha=0.24)
    # giá giáo
    rx = 0.66 * W + off
    _seg(ctx, (rx - 16, gy + 42), (rx + 26, gy + 42), 3, _light(WOOD, P))
    for i in range(4):
        bxg = rx + i * 8
        _seg(ctx, (bxg, gy + 60), (bxg - 10, gy - 40), 3, _light(WOOD, P))
        _poly(ctx, [(bxg - 14, gy - 40), (bxg - 6, gy - 40), (bxg - 10, gy - 58)],
              _light((0.75, 0.75, 0.78), P), lw=1.0)
        _seg(ctx, (bxg - 10, gy - 36), (bxg - 8, gy - 26), 2, _light((0.7, 0.2, 0.15), P))
    # bia đá khắc
    sx_, sy_ = 0.40 * W + off, gy + 70
    _poly(ctx, [(sx_ - 12, sy_), (sx_ + 12, sy_), (sx_ + 10, sy_ - 42), (sx_, sy_ - 50), (sx_ - 10, sy_ - 42)],
          _light(STONE, P), lw=1.3)
    _poly(ctx, [(sx_ + 2, sy_), (sx_ + 12, sy_), (sx_ + 10, sy_ - 42), (sx_ + 2, sy_ - 44)],
          _mul(_light(STONE, P), 0.8), outline=False, a=0.7)
    _seg(ctx, (sx_ - 5, sy_ - 30), (sx_ + 5, sy_ - 30), 1.5, _mul(STONE, 0.5))
    _shadow(ctx, sx_ - 14, sx_ + 14, sy_ + 2, 40, P, alpha=0.22)


def _near(ctx, W, H, t, cam_x, P):
    off = -cam_x * PXM * PARALLAX["near"]
    rng = random.Random(11)
    gy = 0.92 * H
    _poly(ctx, [(-20, gy), (W + 20, gy), (W + 20, H + 20), (-20, H + 20)], _light(EARTH, P, 0.95), outline=False)
    for _ in range(18):
        xx = rng.random() * W
        yy = gy + rng.random() * (H - gy)
        _seg(ctx, (xx, yy), (xx - 3, yy - 9 - 5 * rng.random()), 1.4, _light(GRASS, P, 1.0), a=0.9)
    _props(ctx, W, H, off, P, gy)
    for xx, yy, r in ((0.08 * W, 0.97 * H, 22), (0.93 * W, 0.95 * H, 16)):
        _shadow(ctx, xx - r, xx + r, yy + r * 0.6, r, P, alpha=0.24)
        _circle(ctx, xx, yy, r, _light((0.52, 0.50, 0.46), P), outline=True)
        _circle(ctx, xx - 6, yy - 6, r * 0.4, _light((0.75, 0.72, 0.66), P), outline=False)
    _tree(ctx, 0.06 * W, 0.93 * H, 1.1, P, random.Random(5))
    _tree(ctx, 0.94 * W, 0.93 * H, 0.9, P, random.Random(9))


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    P = TOD.get(tod, TOD["morning"])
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
