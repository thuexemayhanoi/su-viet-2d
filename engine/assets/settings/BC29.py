# -*- coding: utf-8 -*-
"""BC29 - Ải Côn Lôn (đèo núi). Cắt giấy 2D bằng cairo. Chỉ vẽ phần nằm trong khung để dưới 50 ms."""
import math
import cairo

META = {"id": "BC29", "ten": "Ải Côn Lôn", "layers": ["sky", "far", "mid", "near"]}
OUTLINE = (0.10, 0.07, 0.05)
RED = (0.718, 0.110, 0.110)
GOLD = (1.0, 0.757, 0.027)
WOOD_DARK = (0.29, 0.20, 0.15)
WOOD = (0.45, 0.30, 0.18)
PX_PER_M = 12.0
PARALLAX = {"far": 0.05, "mid": 0.25, "near": 1.0}
TOD = {
    "dawn": {"top": "#2B3A67", "mid": "#E7A29A", "low": "#FFD9A0", "sun": "#FFB37A", "sx": 0.10, "sy": 0.50, "light": 0.72, "shadow": 2.0, "haze": "#E9B9B0", "star": 0.25},
    "morning": {"top": "#6FAEDC", "mid": "#BFE0F2", "low": "#FFF1C9", "sun": "#FFE7A8", "sx": 0.18, "sy": 0.22, "light": 1.0, "shadow": 1.3, "haze": "#E6EEF0", "star": 0.0},
    "noon": {"top": "#4E9BD6", "mid": "#A9D8F0", "low": "#E9F6FB", "sun": "#FFF6D5", "sx": 0.50, "sy": 0.02, "light": 1.1, "shadow": 0.35, "haze": "#DDEBEF", "star": 0.0},
    "dusk": {"top": "#3B3561", "mid": "#E07A5F", "low": "#FFB56B", "sun": "#FFC48A", "sx": 0.90, "sy": 0.45, "light": 0.8, "shadow": 2.4, "haze": "#E8A88A", "star": 0.0},
    "night": {"top": "#0B1230", "mid": "#1D2750", "low": "#2F3B66", "sun": "#D8E2FF", "sx": 0.72, "sy": 0.20, "light": 0.35, "shadow": 0.9, "haze": "#3A4A78", "star": 1.0},
}
FAR_PEAKS = [(0.08, 0.30, 0.20), (0.36, 0.22, 0.30), (0.64, 0.22, 0.31), (0.92, 0.28, 0.22),
             (1.25, 0.26, 0.25), (1.55, 0.30, 0.21), (1.85, 0.24, 0.27)]
CLOUDS = [(0.15, 0.16, 1.0), (0.48, 0.11, 0.8), (0.80, 0.20, 1.2)]
NEAR_OBJ = [(0.02, "pine", 0.62), (0.09, "rock", 0.10), (0.15, "bamboo", 0.34),
            (0.30, "pine", 0.40), (0.86, "sign", 0.30), (1.02, "pine", 0.58), (1.10, "bamboo", 0.36),
            (1.16, "rock", 0.12), (1.20, "stele", 0.26), (1.28, "pine", 0.45), (1.42, "bamboo", 0.30),
            (1.52, "rock", 0.09), (1.70, "pine", 0.52), (1.86, "bamboo", 0.34), (1.94, "rock", 0.11)]
SHADOW_A = 0.45


def _rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _shade(c, k):
    return tuple(min(1.0, v * k) for v in c)


def _hash(i):
    return ((i * 2654435761 + 1013904223) & 0xFFFFFFFF) / 4294967296.0


def _set(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _poly(ctx, pts, c, outline=True, lw=1.5, a=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _set(ctx, c, a)
    if outline:
        ctx.fill_preserve()
        _set(ctx, OUTLINE)
        ctx.set_line_width(lw)
        ctx.stroke()
    else:
        ctx.fill()


def _ell(ctx, x, y, rx, ry, c):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, math.tau)
    ctx.restore()
    _set(ctx, c)
    ctx.fill()


def _seg(ctx, p, q, w, c, outline=False):
    ctx.set_line_cap(1)
    if outline:
        ctx.set_line_width(w + 2)
        _set(ctx, OUTLINE)
        ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()
    ctx.set_line_width(w)
    _set(ctx, c)
    ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()


def _dot(ctx, x, y, r, c):
    _set(ctx, c)
    ctx.arc(x, y, r, 0, math.tau)
    ctx.fill()


def _tp(tod):
    d = TOD.get(tod, TOD["morning"])
    out = dict(d)
    for k in ("top", "mid", "low", "sun", "haze"):
        out[k] = _rgb(d[k])
    return out


def _ks(W, off):
    P = 2.0 * W
    return range(int(math.floor((off - 2.4 * W) / P)), int(math.ceil((off + 1.4 * W) / P)) + 1)


def _shadow(ctx, x, yb, w, length, sdir, tp):
    L = length * tp["shadow"]
    _poly(ctx, [(x - w * 0.5, yb), (x + w * 0.5, yb), (x + sdir * L + w * 0.3, yb + 7),
                (x + sdir * L - w * 0.3, yb + 7)], OUTLINE, outline=False, a=SHADOW_A)


def _sky(ctx, W, H, t, tp):
    g = cairo.LinearGradient(0, 0, 0, H * 0.85)
    g.add_color_stop_rgb(0.0, *tp["top"]); g.add_color_stop_rgb(0.55, *tp["mid"]); g.add_color_stop_rgb(1.0, *tp["low"])
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
    if tp["star"] > 0:
        for i in range(50):
            tw = 0.5 + 0.5 * math.sin(t * 2.0 + i)
            _set(ctx, (1, 1, 0.95), tp["star"] * (0.35 + 0.65 * tw))
            ctx.arc(_hash(i) * W, _hash(i + 900) * H * 0.55, 1.0 + _hash(i + 7) * 1.2, 0, math.tau)
            ctx.fill()
    sx, sy = tp["sx"] * W, tp["sy"] * H
    R = W * 0.3
    s = tp["sun"]
    rg = cairo.RadialGradient(sx, sy, 0, sx, sy, R)
    rg.add_color_stop_rgba(0.0, s[0], s[1], s[2], 0.7)
    rg.add_color_stop_rgba(1.0, s[0], s[1], s[2], 0.0)
    ctx.set_source(rg)
    ctx.rectangle(sx - R, sy - R, 2 * R, 2 * R); ctx.fill()
    _dot(ctx, sx, sy, W * 0.03, s)
    col = _mix(tp["low"], (1, 1, 1), 0.6)
    under = _mix(col, tp["mid"], 0.5)
    for u, yf, sc in CLOUDS:
        x = ((u * W + t * 8.0 * sc) % (1.6 * W)) - 0.3 * W
        y = yf * H
        _ell(ctx, x, y + 4 * sc, 44 * sc, 7 * sc, under)
        _ell(ctx, x - 18 * sc, y - 6 * sc, 24 * sc, 16 * sc, col)
        _ell(ctx, x + 14 * sc, y - 9 * sc, 28 * sc, 19 * sc, col)
        _ell(ctx, x, y, 46 * sc, 14 * sc, col)


def _far(ctx, W, H, off, tp):
    P = 2.0 * W
    base = 0.62 * H
    sun_px = tp["sx"] * W
    col = _shade(_mix(_rgb("#5E7F86"), tp["haze"], 0.45), tp["light"])
    dark, lit = _shade(col, 0.66), _shade(col, 1.15)
    for k in _ks(W, off):
        for u, hw, top in FAR_PEAKS:
            x = u * W + k * P - off
            hwp, ty = hw * W, top * H
            if x + hwp < -10 or x - hwp > W + 10:
                continue
            side = 1 if sun_px < x else -1
            _poly(ctx, [(x - hwp, base), (x - hwp * 0.45, ty + (base - ty) * 0.35), (x - hwp * 0.3, ty + (base - ty) * 0.2),
                        (x, ty), (x + hwp * 0.35, ty + (base - ty) * 0.3), (x + hwp * 0.5, ty + (base - ty) * 0.42),
                        (x + hwp, base)], col)
            _poly(ctx, [(x, ty), (x + side * hwp, base), (x + side * 0.2 * hwp, base), (x + side * 0.1 * hwp, ty + (base - ty) * 0.5)],
                  dark, outline=False)
            _seg(ctx, (x, ty), (x - side * 0.12 * hwp, base), 1.5, lit)
    g = cairo.LinearGradient(0, 0.42 * H, 0, base)
    g.add_color_stop_rgba(0, *tp["haze"], 0.0); g.add_color_stop_rgba(1, *tp["haze"], 0.6)
    ctx.set_source(g); ctx.rectangle(0, 0.42 * H, W, base - 0.42 * H); ctx.fill()


def _ridge_y(H, wx, P):
    ph = math.tau * wx / P
    return 0.70 * H - H * (0.035 * (1 + math.sin(2 * ph + 0.6)) + 0.02 * math.sin(3 * ph + 1.9) + 0.015 * math.sin(5 * ph))


def _wall(ctx, x1, x2, W, H, stone):
    top, bot = 0.65 * H, 0.72 * H
    a, b = max(x1, -4), min(x2, W + 4)
    if b <= a:
        return
    _poly(ctx, [(a, top), (b, top), (b, bot), (a, bot)], stone)
    _poly(ctx, [(a, bot - 0.016 * H), (b, bot - 0.016 * H), (b, bot), (a, bot)], _shade(stone, 0.6), outline=False)
    _seg(ctx, (a, top + 0.004 * H), (b, top + 0.004 * H), 2.0, _shade(stone, 1.2))
    step = 0.045 * W
    for i in range(max(0, int((a - x1) / step)), int((b - x1) / step) + 1):
        mx = x1 + i * step + step * 0.2
        h = 0.04 * H
        _poly(ctx, [(mx, top - h), (mx + step * 0.55, top - h), (mx + step * 0.55, top), (mx, top)], _shade(stone, 1.08), lw=1.0)
        _poly(ctx, [(mx + step * 0.3, top - h), (mx + step * 0.55, top - h), (mx + step * 0.55, top), (mx + step * 0.3, top)],
              _shade(stone, 0.64), outline=False)
    for j in range(max(0, int((a - x1) / (0.09 * W))), int((b - x1) / (0.09 * W)) + 1):
        _seg(ctx, (x1 + j * 0.09 * W, top + 0.02 * H), (x1 + j * 0.09 * W, bot - 0.016 * H), 1.0, _shade(stone, 0.7))


def _flag(ctx, px, py, W, H, t, ph):
    fw, fh = 0.05 * W, 0.12 * H
    w = math.sin(t * 3.0 + ph) * fh * 0.12
    ctx.move_to(px, py)
    ctx.curve_to(px + fw * 0.35, py + w, px + fw * 0.7, py - w, px + fw, py + w * 0.6)
    ctx.line_to(px + fw, py + fh + w * 0.6)
    ctx.curve_to(px + fw * 0.7, py + fh - w, px + fw * 0.35, py + fh + w, px, py + fh)
    ctx.close_path()
    _set(ctx, RED); ctx.fill_preserve(); _set(ctx, OUTLINE); ctx.set_line_width(1.2); ctx.stroke()
    _poly(ctx, [(px, py + fh * 0.42), (px + fw, py + fh * 0.42 + w * 0.6), (px + fw, py + fh * 0.5 + w * 0.6), (px, py + fh * 0.5)],
          GOLD, outline=False)


def _gate(ctx, gx, W, H, t, stone, sun_px, tp):
    gw = 0.20 * W
    base, top = 0.72 * H, 0.44 * H
    sdir = 1 if sun_px < gx else -1
    L = 0.22 * W * tp["shadow"]
    _poly(ctx, [(gx - gw * 0.5, base), (gx + gw * 0.5, base), (gx + gw * 0.5 + sdir * L, base + 0.035 * H),
                (gx - gw * 0.5 + sdir * L, base + 0.035 * H)], OUTLINE, outline=False, a=SHADOW_A)
    _poly(ctx, [(gx - gw * 0.6, base), (gx + gw * 0.6, base), (gx + gw * 0.6, base - 0.03 * H), (gx - gw * 0.6, base - 0.03 * H)],
          _shade(stone, 0.85))
    _poly(ctx, [(gx - gw * 0.5, base - 0.03 * H), (gx + gw * 0.5, base - 0.03 * H), (gx + gw * 0.5, top), (gx - gw * 0.5, top)], stone)
    shx0, shx1 = (gx + gw * 0.15, gx + gw * 0.5) if sdir > 0 else (gx - gw * 0.5, gx - gw * 0.15)
    _poly(ctx, [(shx0, base - 0.03 * H), (shx1, base - 0.03 * H), (shx1, top), (shx0, top)], _shade(stone, 0.6), outline=False)
    for r in range(1, 5):
        yy = top + (base - top) * r / 5
        _seg(ctx, (gx - gw * 0.5, yy), (gx + gw * 0.5, yy), 1.0, _shade(stone, 0.72))
    aw = 0.05 * W
    _poly(ctx, [(gx - aw, base), (gx - aw, base - 0.10 * H), (gx, base - 0.135 * H), (gx + aw, base - 0.10 * H), (gx + aw, base)],
          (0.16, 0.11, 0.08))
    _poly(ctx, [(gx - aw * 0.8, base), (gx - aw * 0.8, base - 0.09 * H), (gx - 2, base - 0.09 * H), (gx - 2, base)], WOOD, lw=1.0)
    _poly(ctx, [(gx + 2, base), (gx + 2, base - 0.09 * H), (gx + aw * 0.8, base - 0.09 * H), (gx + aw * 0.8, base)],
          _shade(WOOD, 0.8), lw=1.0)
    for sx in (-1, 1):
        _dot(ctx, gx + sx * aw * 0.4, base - 0.045 * H, 1.8, GOLD)
    ey = top - 0.01 * H
    _poly(ctx, [(gx - gw * 1.0, ey - 0.04 * H), (gx - gw * 0.55, ey - 0.012 * H), (gx + gw * 0.55, ey - 0.012 * H),
                (gx + gw * 1.0, ey - 0.04 * H), (gx + gw * 0.8, ey + 0.008 * H), (gx - gw * 0.8, ey + 0.008 * H)], WOOD_DARK)
    _seg(ctx, (gx - gw * 0.85, ey - 0.018 * H), (gx + gw * 0.85, ey - 0.018 * H), 2.5, GOLD)
    ty = ey - 0.07 * H
    _poly(ctx, [(gx - gw * 0.4, ey - 0.012 * H), (gx + gw * 0.4, ey - 0.012 * H), (gx + gw * 0.36, ty), (gx - gw * 0.36, ty)],
          _shade(stone, 0.95))
    _poly(ctx, [(gx + sdir * gw * 0.1, ey - 0.012 * H), (gx + sdir * gw * 0.4, ey - 0.012 * H), (gx + sdir * gw * 0.36, ty),
                (gx + sdir * gw * 0.1, ty)], _shade(stone, 0.62), outline=False)
    _poly(ctx, [(gx - gw * 0.65, ty + 0.008 * H), (gx - gw * 0.2, ty - 0.025 * H), (gx + gw * 0.2, ty - 0.025 * H),
                (gx + gw * 0.65, ty + 0.008 * H), (gx + gw * 0.45, ty + 0.025 * H), (gx - gw * 0.45, ty + 0.025 * H)], WOOD_DARK)
    _poly(ctx, [(gx - gw * 0.3, ty - 0.025 * H), (gx + gw * 0.3, ty - 0.025 * H), (gx, ty - 0.055 * H)], WOOD_DARK)
    _seg(ctx, (gx - gw * 0.5, ty + 0.008 * H), (gx + gw * 0.5, ty + 0.008 * H), 2.0, GOLD)
    for j, dx in enumerate((-0.5, 0.5)):
        px = gx + dx * gw
        _seg(ctx, (px, top), (px, top - 0.26 * H), 2.5, WOOD_DARK)
        _flag(ctx, px, top - 0.26 * H, W, H, t, j * 1.7)


def _mid(ctx, W, H, off, tp, t):
    P = 2.0 * W
    sun_px = tp["sx"] * W
    hill = _shade(_mix(_rgb("#5B6B4A"), tp["haze"], 0.25), tp["light"])
    stone = _shade(_mix(_rgb("#9A8A74"), tp["haze"], 0.15), tp["light"])
    n = 96
    for k in _ks(W, off):
        x0 = k * P - off
        if x0 > 1.3 * W or x0 + P < -0.3 * W:
            continue
        i0 = max(0, int((-20 - x0) / P * n))
        i1 = min(n, int((W + 20 - x0) / P * n) + 1)
        if i1 > i0:
            pts = [(x0 + P * i / n, _ridge_y(H, P * i / n, P)) for i in range(i0, i1 + 1)]
            pts += [(pts[-1][0], H), (pts[0][0], H)]
            _poly(ctx, pts, hill, lw=1.5)
        gx = 0.5 * W + k * P - off
        if gx + 0.9 * W < 0 or gx - 0.9 * W > W:
            continue
        _wall(ctx, gx - 0.9 * W, gx + 0.9 * W, W, H, stone)
        _gate(ctx, gx, W, H, t, stone, sun_px, tp)


def _pine(ctx, x, yb, h, sdir, col, tp, var):
    _shadow(ctx, x, yb, h * 0.35, h * 0.5, sdir, tp)
    tw = h * 0.035
    _poly(ctx, [(x - tw, yb), (x + tw, yb), (x + tw * 0.6, yb - h * 0.42), (x - tw * 0.6, yb - h * 0.42)], (0.36, 0.24, 0.15), lw=1.2)
    tiers = 4 + int(var * 2)
    lean = (var - 0.5) * 0.12 * h
    for i in range(tiers):
        f = i / max(1, tiers - 1)
        ty = yb - h * (0.28 + f * 0.48)
        r = h * (0.27 - f * 0.17)
        cx = x + lean * f
        apex = (cx, ty - h * 0.20)
        _poly(ctx, [apex, (cx + r, ty), (cx, ty + h * 0.03), (cx - r, ty)], col)
        _poly(ctx, [apex, (cx + sdir * r, ty), (cx + sdir * r * 0.3, ty + h * 0.02)], _shade(col, 1.3), outline=False)
        _poly(ctx, [(cx - sdir * r * 0.2, ty + h * 0.01), (cx - sdir * r, ty), (cx - sdir * r * 0.5, ty + h * 0.02)],
              _shade(col, 0.55), outline=False)


def _bamboo(ctx, x, yb, h, sdir, col, tp):
    _shadow(ctx, x, yb, h * 0.2, h * 0.4, sdir, tp)
    for j, dx in enumerate((-8, 0, 8)):
        hh = h * (1.0 - 0.08 * j)
        _poly(ctx, [(x + dx - 3.5, yb), (x + dx + 3.5, yb), (x + dx + 3.5, yb - hh), (x + dx - 3.5, yb - hh)], col, lw=1.2)
        _poly(ctx, [(x + dx + 0.5, yb), (x + dx + 3.5, yb), (x + dx + 3.5, yb - hh), (x + dx + 0.5, yb - hh)], _shade(col, 0.7), outline=False)
        for s in range(1, 6):
            yy = yb - hh * s / 6
            _seg(ctx, (x + dx - 3.5, yy), (x + dx + 3.5, yy), 1.4, OUTLINE)
        for i in range(3):
            ly = yb - hh * (0.66 + 0.1 * i)
            _poly(ctx, [(x + dx, ly), (x + dx + sdir * 20, ly - 10), (x + dx + sdir * 5, ly - 2)], _shade(col, 1.12), lw=1.0)


def _rock(ctx, x, yb, r, sdir, tp):
    _shadow(ctx, x, yb, r * 1.8, r * 0.8, sdir, tp)
    col = _shade(_mix(_rgb("#7D7266"), tp["haze"], 0.15), tp["light"])
    pts = []
    for i in range(9):
        a = math.pi * i / 8
        f = 1 + 0.1 * math.sin(3 * a + x * 0.01)
        pts.append((x - r * math.cos(a) * f, yb - 0.7 * r * math.sin(a) * f))
    _poly(ctx, pts, col)
    _poly(ctx, [(x, yb - 0.9 * r), (x + sdir * r, yb), (x + sdir * 0.3 * r, yb)], _shade(col, 0.6), outline=False)


def _stele(ctx, x, yb, h, sdir, tp):
    _shadow(ctx, x, yb, h * 0.4, h * 0.4, sdir, tp)
    st = _shade(_mix(_rgb("#A89A84"), tp["haze"], 0.1), tp["light"])
    w = h * 0.2
    _poly(ctx, [(x - w * 1.2, yb), (x + w * 1.2, yb), (x + w * 1.2, yb - h * 0.08), (x - w * 1.2, yb - h * 0.08)], _shade(st, 0.85))
    _poly(ctx, [(x - w, yb - h * 0.08), (x + w, yb - h * 0.08), (x + w, yb - h * 0.85), (x - w, yb - h * 0.85)], st)
    _poly(ctx, [(x + w * 0.3, yb - h * 0.08), (x + w, yb - h * 0.08), (x + w, yb - h * 0.85), (x + w * 0.3, yb - h * 0.85)],
          _shade(st, 0.66), outline=False)
    ctx.arc(x, yb - h * 0.85, w, math.pi, 0)
    _set(ctx, st); ctx.fill_preserve(); _set(ctx, OUTLINE); ctx.set_line_width(1.5); ctx.stroke()


def _sign(ctx, x, yb, h, sdir, tp):
    _shadow(ctx, x, yb, h * 0.3, h * 0.5, sdir, tp)
    wood = _shade(WOOD, tp["light"])
    for s in (-1, 1):
        _seg(ctx, (x + s * h * 0.18, yb), (x + s * h * 0.18, yb - h), 3.0, WOOD_DARK, outline=True)
    _poly(ctx, [(x - h * 0.4, yb - h * 0.8), (x + h * 0.4, yb - h * 0.8), (x + h * 0.4, yb - h * 0.6), (x - h * 0.4, yb - h * 0.6)], wood)
    _seg(ctx, (x - h * 0.34, yb - h * 0.74), (x + h * 0.34, yb - h * 0.74), 1.2, _shade(wood, 0.6))
    for s in (-1, 1):
        _dot(ctx, x + s * h * 0.3, yb - h * 0.7, 1.6, GOLD)
    _poly(ctx, [(x + h * 0.2, yb - h * 0.95), (x + h * 0.36, yb - h * 0.95), (x + h * 0.36, yb - h * 1.05), (x + h * 0.2, yb - h * 1.05)], RED, lw=1.0)


def _near(ctx, W, H, off, tp):
    P = 2.0 * W
    sun_px = tp["sx"] * W
    pine_c = _shade(_mix(_rgb("#2F5D3A"), tp["haze"], 0.1), tp["light"])
    bam_c = _shade(_rgb("#6E8F4E"), tp["light"])
    for k in _ks(W, off):
        for idx, (u, kind, size) in enumerate(NEAR_OBJ):
            sx = u * W + k * P - off
            if sx < -0.3 * W or sx > 1.3 * W or 0.18 * W < sx < 0.82 * W:
                continue
            sdir = 1 if sun_px < sx else -1
            yb = 0.97 * H
            if kind == "pine":
                _pine(ctx, sx, yb, size * H, sdir, pine_c, tp, _hash(idx * 31 + k))
            elif kind == "bamboo":
                _bamboo(ctx, sx, yb, size * H, sdir, bam_c, tp)
            elif kind == "stele":
                _stele(ctx, sx, yb, size * H, sdir, tp)
            elif kind == "sign":
                _sign(ctx, sx, yb, size * H, sdir, tp)
            else:
                _rock(ctx, sx, yb, size * H * 0.35, sdir, tp)
    gc = _shade(_mix(_rgb("#4F6B3A"), tp["haze"], 0.08), tp["light"])
    g = cairo.LinearGradient(0, 0.935 * H, 0, H)
    g.add_color_stop_rgb(0.0, *_shade(gc, 1.08)); g.add_color_stop_rgb(1.0, *_shade(gc, 0.7))
    pts = [(0, H)] + [(i, 0.935 * H + 0.012 * H * math.sin(0.02 * (i + off))) for i in range(0, int(W) + 1, 32)] + [(W, H)]
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source(g); ctx.fill_preserve(); _set(ctx, OUTLINE); ctx.set_line_width(2); ctx.stroke()
    for i in range(0, int(W), 72):
        gx = i + 24 * _hash(i + int(off))
        gy = 0.955 * H + 0.01 * H * _hash(i + 3)
        _poly(ctx, [(gx - 5, gy), (gx, gy - 9), (gx + 5, gy)], _shade(gc, 1.2), lw=1.0)
    path = _shade(_mix(_rgb("#C9B48A"), tp["haze"], 0.1), tp["light"])
    _poly(ctx, [(0.30 * W, H), (0.70 * W, H), (0.60 * W, 0.955 * H), (0.40 * W, 0.955 * H)], path)
    _poly(ctx, [(0.30 * W, H), (0.36 * W, H), (0.45 * W, 0.955 * H), (0.40 * W, 0.955 * H)], _shade(path, 0.78), outline=False, a=0.7)
    _seg(ctx, (0.40 * W, 0.955 * H), (0.60 * W, 0.955 * H), 2.0, _shade(path, 1.12))


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    tp = _tp(tod)
    for L in (META["layers"] if layer == "all" else [layer]):
        ctx.save()
        off = cam_x * PX_PER_M * PARALLAX.get(L, 0.0)
        if L == "sky":
            _sky(ctx, W, H, t, tp)
        elif L == "far":
            _far(ctx, W, H, off, tp)
        elif L == "mid":
            _mid(ctx, W, H, off, tp, t)
        elif L == "near":
            _near(ctx, W, H, off, tp)
        ctx.restore()
