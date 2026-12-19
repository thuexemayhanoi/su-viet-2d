# -*- coding: utf-8 -*-
"""BC05 — Cửa sông Hát (bến sông, đền bờ xa, lễ tế cờ). Cắt giấy 2D bằng cairo."""
import math
import random
import cairo

META = {"id": "BC05", "ten": "Cửa sông Hát", "loai": "Sông", "preset": "river",
        "layers": ["sky", "far", "mid", "near"]}

REF_W, REF_H = 1600.0, 900.0
PER = 2400.0
PX_PER_M = 24.0
TAU = math.tau
OUTLINE = (0.12, 0.08, 0.05)
FLAG = (0.72, 0.10, 0.09)
GOLD = (1.0, 0.76, 0.12)
WOOD = (0.45, 0.30, 0.17)
TEMPLE_X = 780.0          # đình bờ xa đặt ở khoảng trống, không bị cây che
PARA = {"sky": 0.02, "far": 0.05, "mid": 0.25, "near": 1.0}
LIGHT = {"dawn": 0.86, "morning": 1.0, "noon": 1.06, "dusk": 0.78, "night": 0.36}
TOD = {
    "dawn":    dict(top=(0.36, 0.42, 0.62), bot=(1.00, 0.74, 0.55), sun=(1.0, 0.70, 0.40),
                    sx=0.10, sy=0.46, tint=(1.0, 0.92, 0.85), ldir=-1),
    "morning": dict(top=(0.42, 0.66, 0.90), bot=(0.86, 0.94, 0.98), sun=(1.0, 0.95, 0.80),
                    sx=0.22, sy=0.24, tint=(1.0, 1.0, 1.0), ldir=-1),
    "noon":    dict(top=(0.32, 0.60, 0.90), bot=(0.72, 0.87, 0.98), sun=(1.0, 1.0, 0.94),
                    sx=0.50, sy=0.10, tint=(1.0, 1.0, 1.0), ldir=0),
    "dusk":    dict(top=(0.28, 0.24, 0.44), bot=(0.96, 0.52, 0.30), sun=(1.0, 0.55, 0.24),
                    sx=0.86, sy=0.46, tint=(1.0, 0.85, 0.80), ldir=1),
    "night":   dict(top=(0.04, 0.05, 0.12), bot=(0.12, 0.14, 0.26), sun=(0.82, 0.86, 0.96),
                    sx=0.72, sy=0.20, tint=(0.80, 0.88, 1.0), ldir=1),
}

_rng = random.Random(20250205)
CLOUDS = [(_rng.uniform(0, 1800), _rng.uniform(60, 240), _rng.uniform(0.8, 1.3)) for _ in range(4)]
STARS = [(_rng.uniform(0, 1600), _rng.uniform(20, 300), _rng.uniform(0.8, 2.0), _rng.uniform(0, TAU))
         for _ in range(28)]
TREES = [(_rng.uniform(0, PER), _rng.choice(["da", "da", "bamboo", "tree", "bamboo"]),
          _rng.uniform(0.8, 1.25)) for _ in range(8)]
BOATS = [(_rng.uniform(0, PER), _rng.uniform(0.9, 1.25), _rng.uniform(0, TAU)) for _ in range(2)]
REEDS = [(_rng.uniform(0, PER), _rng.uniform(40, 90), _rng.uniform(-0.3, 0.3)) for _ in range(16)]
NEAR_REEDS = [(_rng.uniform(0, PER), _rng.uniform(50, 110), _rng.uniform(-0.25, 0.25)) for _ in range(10)]

_LIT_CACHE = {}


def _cl(v):
    return 0.0 if v < 0 else (1.0 if v > 1 else v)


def _lit(rgb, tod, k=1.0):
    key = (rgb, tod, k)
    v = _LIT_CACHE.get(key)
    if v is None:
        L = LIGHT[tod] * k
        tn = TOD[tod]["tint"]
        v = tuple(_cl(c * L * t) for c, t in zip(rgb, tn))
        if len(_LIT_CACHE) < 512:
            _LIT_CACHE[key] = v
    return v


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _poly(ctx, pts, rgb, a=1.0, ol=True, lw=1.6):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _c(ctx, rgb, a)
    if ol:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE, a)
        ctx.stroke()
    else:
        ctx.fill()


def _circ(ctx, x, y, r, rgb, a=1.0, ol=False):
    ctx.arc(x, y, r, 0, TAU)
    _c(ctx, rgb, a)
    if ol:
        ctx.fill_preserve()
        ctx.set_line_width(1.4)
        _c(ctx, OUTLINE, a)
        ctx.stroke()
    else:
        ctx.fill()


def _ell(ctx, x, y, rx, ry, rgb, a=1.0, ol=False):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    if ol:
        ctx.fill_preserve()
        ctx.set_line_width(1.4)
        _c(ctx, OUTLINE, a)
        ctx.stroke()
    else:
        ctx.fill()


def _seg(ctx, p, q, w, rgb, a=1.0, ol=False):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if ol:
        ctx.set_line_width(w + 2.5)
        _c(ctx, OUTLINE, a)
        ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()
    ctx.set_line_width(w)
    _c(ctx, rgb, a)
    ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()


def _wrap_xs(wx, off, per, lo, hi):
    base = (wx - off) % per
    out = []
    for k in (-1, 0, 1):
        x = base + k * per
        if lo - 150 <= x <= hi + 150:
            out.append(x)
    return out


def _shadow(ctx, x, y, h, w, tod, k=1.0):
    """Bóng đổ theo hướng mặt trời (bóng tiếp xúc mềm + bóng thân khối)."""
    T = TOD[tod]
    _ell(ctx, x, y + 1, w * 0.7, 4, (0.02, 0.02, 0.04), a=0.38 * k if tod != "night" else 0.18)
    if tod == "night" or T["ldir"] == 0:
        return
    L = -(T["sx"] - 0.5) * 2.0 * h * 0.42
    _poly(ctx, [(x - w * 0.5, y), (x + w * 0.5, y), (x + w * 0.5 + L, y - h * 0.04),
                (x - w * 0.5 + L, y - h * 0.04)], (0.02, 0.02, 0.04), a=0.30 * k, ol=False)


def _sky(ctx, W, H, t, off, tod):
    T = TOD[tod]
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0.0, *_lit(T["top"], tod))
    g.add_color_stop_rgb(0.62, *_lit(T["bot"], tod))
    g.add_color_stop_rgb(1.0, *_lit(T["bot"], tod))
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()
    ctx.save()
    ctx.scale(W / REF_W, H / REF_H)
    sx, sy = T["sx"] * REF_W, T["sy"] * REF_H
    if tod == "night":
        for x, y, r, ph in STARS:
            a = 0.5 + 0.5 * math.sin(t * 2 + ph)
            _circ(ctx, x, y, r, (1, 1, 0.95), a=0.4 + 0.5 * a)
        _circ(ctx, sx, sy, 22, T["sun"], a=0.95)
        _circ(ctx, sx + 7, sy - 4, 19, _lit(T["top"], tod, 1.6), a=0.9)
    else:
        glow = cairo.RadialGradient(sx, sy, 0, sx, sy, 300)
        glow.add_color_stop_rgba(0, *T["sun"], 0.55)
        glow.add_color_stop_rgba(1, *T["sun"], 0.0)
        ctx.set_source(glow)
        ctx.rectangle(max(0, sx - 300), max(0, sy - 300), 600, 600)
        ctx.fill()
        _circ(ctx, sx, sy, 30, T["sun"], a=1.0)
        _circ(ctx, sx, sy, 38, T["sun"], a=0.25)
    cloud_col = _lit((0.98, 0.97, 0.96), tod)
    shade_col = _lit((0.74, 0.74, 0.82), tod)
    for wx, cy, sz in CLOUDS:
        cx = (wx + t * 10 + off * 0.5) % 1800 - 100
        # đáy khối tối, đỉnh sáng: đổ khối theo nguồn sáng
        _poly(ctx, [(cx - 90 * sz, cy), (cx + 90 * sz, cy), (cx + 70 * sz, cy + 14 * sz),
                    (cx - 70 * sz, cy + 14 * sz)], shade_col, ol=False)
        for dx, r in ((-40, 30), (-5, 42), (35, 34), (68, 22)):
            _circ(ctx, cx + dx * sz, cy - 6 * sz, r * sz, cloud_col, ol=True)
    ctx.restore()


def _ridge_y(wx, amp):
    v = 0.0
    for k, a, ph in ((1, 0.5, 0.3), (2, 0.3, 1.1), (3, 0.2, 2.4)):
        v += a * math.sin(TAU * k * wx / PER + ph)
    return amp * v


def _roof(ctx, x, base, rw, rise, s, col, tod):
    """Mái hai đầu đao cong: thân mái võng, hai đầu bật lên."""
    ctx.move_to(x - rw / 2, base - 10 * s)
    ctx.curve_to(x - rw * 0.35, base + 2 * s, x - rw * 0.2, base - rise * s, x, base - rise * s)
    ctx.curve_to(x + rw * 0.2, base - rise * s, x + rw * 0.35, base + 2 * s, x + rw / 2, base - 10 * s)
    ctx.line_to(x + rw / 2 - 4 * s, base + 2 * s)
    ctx.curve_to(x + rw * 0.3, base - rise * s * 0.3, x + rw * 0.15, base - rise * s * 0.55, x, base - rise * s * 0.55)
    ctx.curve_to(x - rw * 0.15, base - rise * s * 0.55, x - rw * 0.3, base - rise * s * 0.3, x - rw / 2 + 4 * s, base + 2 * s)
    ctx.close_path()
    _c(ctx, col)
    ctx.fill_preserve()
    ctx.set_line_width(1.4)
    _c(ctx, OUTLINE)
    ctx.stroke()
    # gờ ngói sáng và tối (một nguồn sáng: mặt trên sáng hơn)
    _seg(ctx, (x - rw * 0.3, base - rise * s * 0.35), (x + rw * 0.3, base - rise * s * 0.35), 1.8,
         _lit((0.62, 0.55, 0.45), tod))
    _seg(ctx, (x - rw * 0.25, base - rise * s * 0.1), (x + rw * 0.25, base - rise * s * 0.1), 1.2,
         _lit((0.18, 0.14, 0.12), tod), a=0.6)


def _temple(ctx, x, yb, s, tod, t):
    """Đình hai tầng: bệ đá, cột son, tường vàng, cửa tối, mái ngói, đèn lồng sáng khi tối."""
    w, h = 150 * s, 86 * s
    wall = _lit((0.90, 0.76, 0.52), tod)
    shade_w = _lit((0.72, 0.58, 0.38), tod)
    dark = _lit((0.20, 0.14, 0.10), tod)
    tile = _lit((0.30, 0.24, 0.22), tod)
    col = _lit((0.62, 0.20, 0.14), tod)
    _poly(ctx, [(x - w / 2 - 10 * s, yb), (x + w / 2 + 10 * s, yb), (x + w / 2 + 10 * s, yb - 8 * s),
                (x - w / 2 - 10 * s, yb - 8 * s)], _lit((0.60, 0.56, 0.50), tod), lw=1.0)
    _poly(ctx, [(x - w / 2, yb - 8 * s), (x - w / 2, yb - h), (x + w / 2, yb - h), (x + w / 2, yb - 8 * s)], wall)
    _poly(ctx, [(x + w * 0.22, yb - 8 * s), (x + w / 2, yb - 8 * s), (x + w / 2, yb - h), (x + w * 0.22, yb - h)],
          shade_w, ol=False)
    _poly(ctx, [(x - w * 0.2, yb - 8 * s), (x - w * 0.2, yb - h * 0.52), (x + w * 0.2, yb - h * 0.52),
                (x + w * 0.2, yb - 8 * s)], dark, ol=False)
    for i in (-1, 0, 1):
        _seg(ctx, (x + i * w * 0.13, yb - 8 * s), (x + i * w * 0.13, yb - h * 0.52), 1, _lit((0.4, 0.3, 0.2), tod))
    for px in (-0.44, 0.44):
        _seg(ctx, (x + px * w, yb - 8 * s), (x + px * w, yb - h + 6 * s), 6 * s, col, ol=True)
        _circ(ctx, x + px * w, yb - h + 2 * s, 2.5 * s, GOLD, ol=True)
    _seg(ctx, (x - w / 2, yb - h + 8 * s), (x + w / 2, yb - h + 8 * s), 3 * s, col, ol=True)
    _roof(ctx, x, yb - h + 4 * s, w * 1.75, 34, s, tile, tod)
    _poly(ctx, [(x - w * 0.36, yb - h - 4 * s), (x + w * 0.36, yb - h - 4 * s),
                (x + w * 0.26, yb - h - 20 * s), (x - w * 0.26, yb - h - 20 * s)], col, lw=1.2)
    _roof(ctx, x, yb - h - 24 * s, w * 1.15, 24, s, tile, tod)
    _seg(ctx, (x, yb - h - 44 * s), (x, yb - h - 58 * s), 2 * s, GOLD, ol=True)
    _circ(ctx, x, yb - h - 60 * s, 4 * s, GOLD, ol=True)
    glow_on = tod in ("dusk", "night")
    for lx in (-0.6, 0.6):
        _seg(ctx, (x + lx * w, yb - h + 22 * s), (x + lx * w, yb - h + 34 * s), 1.4, OUTLINE)
        if glow_on:
            pulse = 0.85 + 0.15 * math.sin(t * 2.2 + lx)
            _circ(ctx, x + lx * w, yb - h + 42 * s, 22 * s, (1.0, 0.7, 0.3), a=0.22 * pulse)
        _ell(ctx, x + lx * w, yb - h + 42 * s, 6 * s, 9 * s, _lit((0.85, 0.22, 0.12), tod), ol=True)


def _far(ctx, W, H, t, off, tod):
    ctx.save()
    ctx.scale(W / REF_W, H / REF_H)
    haze = _lit((0.72, 0.76, 0.82), tod)
    if tod in ("dawn", "dusk"):
        haze = _mix(haze, _lit(TOD[tod]["bot"], tod), 0.35)
    for amp, base, col, step in ((70, 430, _mix(haze, (0.5, 0.55, 0.6), 0.4), 80),
                                 (40, 452, _mix(haze, (0.35, 0.42, 0.40), 0.5), 60)):
        pts = [(-20, 900)]
        for x in range(-20, 1621, step):
            pts.append((x, base - 40 - abs(_ridge_y(x + off, amp))))
        pts.append((1620, 900))
        _poly(ctx, pts, _lit(col, tod), ol=False)
    _poly(ctx, [(-20, 470), (1620, 470), (1620, 490), (-20, 490)],
          _lit((0.30, 0.42, 0.26), tod), ol=False)
    # đình chính đặt ở khoảng trống giữa khung, cố định theo cảnh (không bị cây che)
    tx = (TEMPLE_X - off * 0.0)
    _temple(ctx, tx, 472, 1.05, tod, t)
    ctx.restore()


def _tree(ctx, x, yb, kind, s, tod, lit_side):
    if kind == "bamboo":
        g = _lit((0.34, 0.52, 0.26), tod)
        for dx in (-16, -4, 8, 18):
            top = yb - (160 + 12 * dx / 4) * s
            _seg(ctx, (x + dx, yb), (x + dx + 6, top), 4 * s, g, ol=True)
            for k in range(1, 5):
                yy = yb - k * 36 * s
                _seg(ctx, (x + dx + 2, yy), (x + dx + 6, yy - 1), 1.2, (0.22, 0.34, 0.15))
            _ell(ctx, x + dx + 12, top + 6, 22 * s, 6 * s, g, a=0.9)
            _ell(ctx, x + dx - 9, top + 18, 16 * s, 5 * s, g, a=0.9)
        return
    trunk = _lit((0.40, 0.28, 0.18), tod)
    dark = _lit((0.16, 0.32, 0.18), tod)
    mid = _lit((0.22, 0.42, 0.22), tod)
    light = _lit((0.38, 0.58, 0.32), tod)
    sun_right = lit_side > 0
    if kind == "tree":
        _poly(ctx, [(x - 9 * s, yb), (x - 5 * s, yb - 84 * s), (x + 5 * s, yb - 84 * s), (x + 9 * s, yb)], trunk)
        _seg(ctx, (x, yb - 60 * s), (x + 30 * s, yb - 110 * s), 4 * s, trunk, ol=True)
        clusters = ((-22, -112, 32), (12, -124, 38), (34, -104, 28), (-4, -96, 30))
    else:
        _poly(ctx, [(x - 14 * s, yb), (x - 8 * s, yb - 110 * s), (x + 8 * s, yb - 110 * s), (x + 14 * s, yb)], trunk)
        for dx in (-36, -12, 14, 38):
            _seg(ctx, (x + dx * s * 0.6, yb - 80 * s), (x + dx * s, yb), 3 * s, trunk, ol=True)
        clusters = ((-70, -150, 46), (-20, -178, 56), (40, -170, 52), (85, -140, 40),
                    (0, -130, 60), (-45, -120, 40), (50, -118, 42))
    for dx, dy, r in clusters:
        _circ(ctx, x + dx * s, yb + dy * s, r * s, dark, ol=True)
    # lớp sáng đặt về phía nguồn sáng, lớp giữa để tạo khối
    for dx, dy, r in clusters:
        ox = 0.35 * r if sun_right else -0.35 * r
        _circ(ctx, x + (dx + ox * 0.5) * s, yb + (dy - 0.3 * r) * s, r * s * 0.55,
              light if sun_right else mid, a=0.9)
        _circ(ctx, x + (dx + ox * 0.9) * s, yb + (dy - 0.5 * r) * s, r * s * 0.22, light, a=0.6)


def _boat(ctx, x, y, s, tod, t, ph):
    bob = math.sin(t * 1.4 + ph) * 3
    hull = _lit(WOOD, tod)
    _ell(ctx, x, y + 16 * s, 54 * s, 4, (0.02, 0.02, 0.04), a=0.28)
    _poly(ctx, [(x - 60 * s, y + bob), (x + 60 * s, y + bob), (x + 46 * s, y + 14 * s + bob),
                (x - 46 * s, y + 14 * s + bob)], hull)
    _seg(ctx, (x + 20 * s, y - 2 * s + bob), (x + 20 * s, y - 64 * s + bob), 2.5, WOOD, ol=True)
    sail = _lit((0.80, 0.70, 0.52), tod)
    _poly(ctx, [(x + 22 * s, y - 60 * s + bob), (x + 50 * s, y - 14 * s + bob), (x + 22 * s, y - 14 * s + bob)],
          sail, lw=1.2)


def _mid(ctx, W, H, t, off, tod, lit_side):
    ctx.save()
    ctx.scale(W / REF_W, H / REF_H)
    T = TOD[tod]
    g = cairo.LinearGradient(0, 470, 0, 740)
    g.add_color_stop_rgb(0, *_lit((0.40, 0.56, 0.62), tod))
    g.add_color_stop_rgb(1, *_lit((0.16, 0.30, 0.36), tod))
    ctx.set_source(g)
    ctx.rectangle(-20, 472, 1640, 268)
    ctx.fill()
    sxr = T["sx"] * REF_W
    if tod != "night":
        _poly(ctx, [(sxr - 26, 480), (sxr + 26, 480), (sxr + 14, 700), (sxr - 14, 700)],
              _lit(T["sun"], tod), a=0.18, ol=False)
    for i in range(14):
        y = 480 + i * 14
        x = (i * 263.0 - off + t * (30 + 6 * (i % 4))) % 1600
        _seg(ctx, (x, y), (x + 30 + 20 * (i % 3), y), 1.6, _lit((0.85, 0.92, 0.95), tod), a=0.30)
    for wx, kind, s in TREES:
        for x in _wrap_xs(wx, off, PER, -20, 1620):
            if abs(x - TEMPLE_X) < 130:      # giữ tầm nhìn tới đình
                continue
            _shadow(ctx, x, 478, 120 * s, 60 * s, tod, 0.8)
            _tree(ctx, x, 478, kind, s, tod, lit_side)
    for wx, h, lean in REEDS:
        for x in _wrap_xs(wx, off, PER, -20, 1620):
            sway = math.sin(t * 1.6 + wx) * 4
            _seg(ctx, (x, 668), (x + lean * h + sway, 668 - h), 2.4, _lit((0.42, 0.50, 0.24), tod), ol=True)
    for wx, s, ph in BOATS:
        for x in _wrap_xs(wx, off, PER, -20, 1620):
            _boat(ctx, x, 620, s, tod, t, ph)
    ctx.restore()


def _flag(ctx, x, y, h, t, ph, tod):
    _seg(ctx, (x, y), (x, y - h), 3.5, WOOD, ol=True)
    _circ(ctx, x, y - h - 3, 3, GOLD, ol=True)
    w = 58
    wave = math.sin(t * 3 + ph) * 7
    top = y - h + 6
    ctx.move_to(x, top)
    ctx.curve_to(x + w * 0.35, top + wave, x + w * 0.7, top - wave, x + w, top + wave)
    ctx.line_to(x + w, top + 44 + wave)
    ctx.curve_to(x + w * 0.7, top + 44 - wave, x + w * 0.35, top + 44 + wave, x, top + 44)
    ctx.close_path()
    _c(ctx, _lit(FLAG, tod))
    ctx.fill_preserve()
    ctx.set_line_width(1.4)
    _c(ctx, OUTLINE)
    ctx.stroke()
    ctx.move_to(x + 4, top + 4)
    ctx.line_to(x + w - 4, top + 4 + wave)
    ctx.line_to(x + w - 4, top + 38 + wave)
    ctx.line_to(x + 4, top + 38)
    ctx.close_path()
    _c(ctx, GOLD)
    ctx.set_line_width(1.6)
    ctx.stroke()
    for i in range(3):
        _seg(ctx, (x + w + 1, top + 44 + wave + i * 3), (x + w + 10 + i * 3, top + 52 + wave + i * 3), 1.2, GOLD)


def _altar(ctx, x, yd, t, tod):
    """Bàn thờ: bệ gỗ, khăn đỏ rủ, mâm đồng, quả, hai nén hương khói."""
    wood = _lit((0.52, 0.34, 0.20), tod)
    _poly(ctx, [(x - 56, yd - 34), (x + 56, yd - 34), (x + 60, yd - 16), (x - 60, yd - 16)], wood)
    _poly(ctx, [(x - 48, yd - 16), (x + 48, yd - 16), (x + 44, yd), (x - 44, yd)], _lit((0.36, 0.22, 0.14), tod))
    # khăn đỏ rủ hai bên với viền vàng
    _poly(ctx, [(x - 58, yd - 34), (x + 58, yd - 34), (x + 56, yd - 44), (x - 56, yd - 44)], _lit(FLAG, tod))
    _poly(ctx, [(x - 56, yd - 34), (x - 50, yd - 34), (x - 52, yd - 16), (x - 60, yd - 18)], _lit(FLAG, tod), lw=1.2)
    _poly(ctx, [(x + 50, yd - 34), (x + 56, yd - 34), (x + 60, yd - 18), (x + 52, yd - 16)], _lit(FLAG, tod), lw=1.2)
    _seg(ctx, (x - 56, yd - 35), (x + 56, yd - 35), 1.4, _lit(GOLD, tod), ol=False)
    # mâm đồng và quả
    _poly(ctx, [(x - 26, yd - 44), (x + 26, yd - 44), (x + 22, yd - 50), (x - 22, yd - 50)],
          _lit((0.72, 0.56, 0.26), tod))
    _ell(ctx, x - 10, yd - 54, 6, 3.5, _lit((0.9, 0.35, 0.2), tod), ol=True)
    _ell(ctx, x + 8, yd - 54, 5, 3.5, _lit((0.95, 0.80, 0.30), tod), ol=True)
    # hai nén hương và khói
    for hx in (x + 30, x + 38):
        _seg(ctx, (hx, yd - 44), (hx, yd - 62), 2, _lit((0.9, 0.85, 0.7), tod))
        _circ(ctx, hx, yd - 64, 2.2, _lit((1.0, 0.6, 0.2), tod))
        for i in range(3):
            ph = t * 0.9 + i * 1.7 + hx * 0.1
            px, py = hx, yd - 68
            pts = [(px + math.sin(ph + k * 0.6) * 5 * (k / 6), py - k * 8) for k in range(1, 6)]
            for a, b in zip(pts, pts[1:]):
                _seg(ctx, a, b, 2.2, _lit((0.75, 0.75, 0.75), tod), a=0.35)


def _near(ctx, W, H, t, off, tod):
    ctx.save()
    ctx.scale(W / REF_W, H / REF_H)
    ground = _lit((0.36, 0.44, 0.22), tod)
    edge = [(-20, 760)]
    for x in range(-20, 1621, 40):
        edge.append((x, 742 + 6 * math.sin(x * 0.05 + off * 0.01)))
    edge += [(1620, 900), (-20, 900)]
    _poly(ctx, edge, ground)
    _poly(ctx, [(-20, 790), (1620, 790), (1620, 900), (-20, 900)], _lit((0.26, 0.30, 0.16), tod), ol=False)
    deck = _lit((0.62, 0.46, 0.28), tod)
    _poly(ctx, [(-20, 712), (1620, 712), (1620, 742), (-20, 742)], deck)
    for i in range(0, 1640, 36):
        _seg(ctx, (i - 20, 712), (i - 20, 742), 1.2, _lit((0.42, 0.30, 0.18), tod))
    for x in range(40, 1620, 320):
        _poly(ctx, [(x, 742), (x + 10, 742), (x + 9, 800), (x + 1, 800)], _lit((0.34, 0.24, 0.15), tod))
    base_y = 716
    for x, h in ((120, 300), (214, 260), (62, 230), (1480, 260)):
        _shadow(ctx, x, base_y, h, 10, tod, 1.0)
    _altar(ctx, 150, base_y, t, tod)
    _flag(ctx, 120, base_y, 300, t, 0.0, tod)
    _flag(ctx, 214, base_y, 260, t, 1.2, tod)
    _flag(ctx, 62, base_y, 230, t, 2.1, tod)
    _flag(ctx, 1480, base_y, 260, t, 3.0, tod)
    for wx, h, lean in NEAR_REEDS:
        for x in _wrap_xs(wx, off, PER, -20, 1620):
            if 300 < x < 1300 and h < 80:
                continue
            sway = math.sin(t * 1.8 + wx * 0.01) * 6
            _seg(ctx, (x, 762), (x + lean * h + sway, 762 - h), 2.5, _lit((0.30, 0.42, 0.18), tod), ol=True)
    ctx.restore()


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC05. far 5%, mid 25%, near 100% thị sai."""
    if tod not in TOD:
        tod = "morning"
    if layer not in ("sky", "far", "mid", "near", "all"):
        layer = "all"
    if len(_LIT_CACHE) > 400:
        _LIT_CACHE.clear()
    off = lambda k: cam_x * PX_PER_M * PARA[k]
    lit_side = TOD[tod]["ldir"]
    if layer in ("sky", "all"):
        _sky(ctx, W, H, t, off("sky"), tod)
    if layer in ("far", "all"):
        _far(ctx, W, H, t, off("far"), tod)
    if layer in ("mid", "all"):
        _mid(ctx, W, H, t, off("mid"), tod, lit_side)
    if layer in ("near", "all"):
        _near(ctx, W, H, t, off("near"), tod)
