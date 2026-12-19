# -*- coding: utf-8 -*-
"""BC05 — Cửa sông Hát (bến sông, đền bờ xa, lễ tế cờ), bình minh.
Phong cách cắt giấy 2D, vẽ hoàn toàn bằng cairo. Không đọc file, không mạng, không random toàn cục.
Lớp: sky (trời, mặt trời, mây; thị sai 2%), far (núi, đền bờ xa; 5%),
mid (sông, cây, thuyền; 25%), near (bến gỗ, bàn thờ cờ, cỏ; 100%, giữa dưới để trống).
Tọa độ nội bộ theo khung tham chiếu 1600x900, được scale theo W, H."""
import math
import random
import cairo

META = {"id": "BC05", "ten": "Cửa sông Hát", "loai": "Sông", "preset": "river",
        "layers": ["sky", "far", "mid", "near"]}

REF_W, REF_H = 1600.0, 900.0
PER = 2400.0            # chu kỳ lặp thế giới (px tham chiếu)
PX_PER_M = 24.0         # 1 m máy quay = 24 px tham chiếu
TAU = math.tau
OUTLINE = (0.12, 0.08, 0.05)
FLAG = (0.72, 0.10, 0.09)      # đỏ cờ Đại Việt (kit K15)
GOLD = (1.0, 0.76, 0.12)       # viền vàng cờ (kit K15)
WOOD = (0.45, 0.30, 0.17)
PARA = {"sky": 0.02, "far": 0.05, "mid": 0.25, "near": 1.0}
LIGHT = {"dawn": 0.86, "morning": 1.0, "noon": 1.06, "dusk": 0.78, "night": 0.36}
TOD = {
    "dawn":    dict(top=(0.36, 0.42, 0.62), bot=(1.00, 0.74, 0.55), sun=(1.0, 0.70, 0.40),
                    sx=0.10, sy=0.46, sh=2.0, tint=(1.0, 0.92, 0.85)),
    "morning": dict(top=(0.42, 0.66, 0.90), bot=(0.86, 0.94, 0.98), sun=(1.0, 0.95, 0.80),
                    sx=0.22, sy=0.24, sh=1.1, tint=(1.0, 1.0, 1.0)),
    "noon":    dict(top=(0.32, 0.60, 0.90), bot=(0.72, 0.87, 0.98), sun=(1.0, 1.0, 0.94),
                    sx=0.50, sy=0.10, sh=0.25, tint=(1.0, 1.0, 1.0)),
    "dusk":    dict(top=(0.28, 0.24, 0.44), bot=(0.96, 0.52, 0.30), sun=(1.0, 0.55, 0.24),
                    sx=0.86, sy=0.46, sh=2.0, tint=(1.0, 0.85, 0.80)),
    "night":   dict(top=(0.04, 0.05, 0.12), bot=(0.12, 0.14, 0.26), sun=(0.82, 0.86, 0.96),
                    sx=0.72, sy=0.20, sh=1.0, tint=(0.80, 0.88, 1.0)),
}

# ---- dữ liệu sinh một lần, cố định seed
_rng = random.Random(20250205)
CLOUDS = [(_rng.uniform(0, 1800), _rng.uniform(60, 240), _rng.uniform(0.8, 1.3)) for _ in range(6)]
STARS = [(_rng.uniform(0, 1600), _rng.uniform(20, 300), _rng.uniform(0.8, 2.0), _rng.uniform(0, TAU))
         for _ in range(60)]
TREES = [(_rng.uniform(0, PER), _rng.choice(["da", "da", "bamboo", "tree", "bamboo"]),
          _rng.uniform(0.8, 1.25)) for _ in range(12)]
BOATS = [(_rng.uniform(0, PER), _rng.uniform(0.9, 1.25), _rng.uniform(0, TAU)) for _ in range(3)]
REEDS = [(_rng.uniform(0, PER), _rng.uniform(40, 90), _rng.uniform(-0.3, 0.3)) for _ in range(70)]
NEAR_REEDS = [(_rng.uniform(0, PER), _rng.uniform(50, 110), _rng.uniform(-0.25, 0.25)) for _ in range(30)]


# ---- tiện ích
def _cl(v):
    return 0.0 if v < 0 else (1.0 if v > 1 else v)


def _lit(rgb, tod, k=1.0):
    L = LIGHT[tod] * k
    tn = TOD[tod]["tint"]
    return tuple(_cl(c * L * t) for c, t in zip(rgb, tn))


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


def _ell(ctx, cx, cy, rx, ry, rgb, a=1.0):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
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
    """Trả về các vị trí x (ref) của một vật thể lặp, nằm trong [lo, hi]."""
    base = (wx - off) % per
    out = []
    for k in (-1, 0, 1):
        x = base + k * per
        if lo - 150 <= x <= hi + 150:
            out.append(x)
    return out


def _sun_dir(tod):
    """Hướng bóng: mặt trời bên trái thì bóng đổ sang phải. Trả về (độ dài/độ cao, hệ số)."""
    T = TOD[tod]
    return (0.5 - T["sx"]) * 2.0 * T["sh"], T["sh"]


def _shadow(ctx, x, y, h, w, tod, k=1.0):
    dx, _ = _sun_dir(tod)
    a = (0.10 if tod == "night" else 0.26) * k
    L = dx * h / 100.0 * 0.5
    _poly(ctx, [(x - w * 0.5, y), (x + w * 0.5, y), (x + w * 0.5 + L, y + w * 0.12),
                (x - w * 0.5 + L, y + w * 0.12)], (0.02, 0.02, 0.04), a=a, ol=False)


# ---- bầu trời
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
        glow = cairo.RadialGradient(sx, sy, 0, sx, sy, 380)
        glow.add_color_stop_rgba(0, *T["sun"], 0.55)
        glow.add_color_stop_rgba(1, *T["sun"], 0.0)
        ctx.set_source(glow)
        ctx.rectangle(0, 0, REF_W, REF_H)
        ctx.fill()
        _circ(ctx, sx, sy, 34, T["sun"], a=1.0)
    cloud_col = _lit((0.98, 0.97, 0.96), tod)
    for wx, cy, sz in CLOUDS:
        cx = (wx + t * 10 + off * 0.5) % 1800 - 100
        base = cy
        _poly(ctx, [(cx - 90 * sz, base), (cx + 90 * sz, base), (cx + 70 * sz, base + 14 * sz),
                    (cx - 70 * sz, base + 14 * sz)], cloud_col, ol=False)
        for dx, r in ((-40, 30), (-5, 42), (35, 34), (68, 22)):
            _circ(ctx, cx + dx * sz, base - 6 * sz, r * sz, cloud_col)
    ctx.restore()


# ---- đền và núi
def _ridge_y(wx, amp):
    """Hàm tuần hoàn theo PER nên lặp liền mạch khi cuộn."""
    v = 0.0
    for k, a, ph in ((1, 0.5, 0.3), (2, 0.3, 1.1), (3, 0.2, 2.4), (5, 0.12, 0.7)):
        v += a * math.sin(TAU * k * wx / PER + ph)
    return amp * v


def _roof(ctx, x, base, rw, rise, s, col, tod):
    pts = []
    n = 14
    for i in range(n + 1):
        u = -1 + 2 * i / n
        pts.append((x + u * rw / 2, base - rise * s * (1 - u * u) - 8 * s * u ** 8))
    pts.append((x + rw / 2 + 6 * s, base + 6 * s))
    pts.append((x - rw / 2 - 6 * s, base + 6 * s))
    _poly(ctx, pts, col)
    _seg(ctx, (x - rw * 0.3, base - rise * s * 0.8), (x + rw * 0.3, base - rise * s * 0.8), 2,
         _lit((0.5, 0.40, 0.33), tod))


def _temple(ctx, x, yb, s, tod):
    w, h = 150 * s, 80 * s
    wall = _lit((0.88, 0.74, 0.50), tod)
    dark = _lit((0.22, 0.15, 0.11), tod)
    tile = _lit((0.30, 0.24, 0.22), tod)
    _poly(ctx, [(x - w / 2, yb), (x - w / 2, yb - h), (x + w / 2, yb - h), (x + w / 2, yb)], wall)
    _poly(ctx, [(x - w * 0.16, yb), (x - w * 0.16, yb - h * 0.6), (x + w * 0.16, yb - h * 0.6),
                (x + w * 0.16, yb)], dark, ol=False)
    for px in (-0.38, 0.38):
        _seg(ctx, (x + px * w, yb), (x + px * w, yb - h), 4 * s, _lit((0.6, 0.45, 0.30), tod))
    _roof(ctx, x, yb - h + 4 * s, w * 1.6, 24, s, tile, tod)
    _roof(ctx, x, yb - h - 30 * s, w * 1.05, 18, s, tile, tod)
    _circ(ctx, x, yb - h - 56 * s, 4 * s, GOLD, ol=True)


def _far(ctx, W, H, t, off, tod):
    ctx.save()
    ctx.scale(W / REF_W, H / REF_H)
    haze = _lit((0.72, 0.76, 0.82), tod)
    if tod in ("dawn", "dusk"):
        haze = _mix(haze, _lit(TOD[tod]["bot"], tod), 0.35)
    # dãy núi xa
    for amp, base, col, step in ((70, 430, _mix(haze, (0.5, 0.55, 0.6), 0.4), 20),
                                 (40, 452, _mix(haze, (0.35, 0.42, 0.40), 0.5), 16)):
        pts = [(-20, 900)]
        for x in range(-20, 1621, step):
            pts.append((x, base - 40 - abs(_ridge_y(x + off, amp))))
        pts.append((1620, 900))
        _poly(ctx, pts, _lit(col, tod), ol=False)
    # bờ xa + đền
    _poly(ctx, [(-20, 470), (1620, 470), (1620, 490), (-20, 490)],
          _lit((0.30, 0.42, 0.26), tod), ol=False)
    for x in _wrap_xs(600, off, PER, -20, 1620):
        _temple(ctx, x, 472, 1.0, tod)
    for x in _wrap_xs(1900, off, PER, -20, 1620):
        _temple(ctx, x, 472, 0.7, tod)
    ctx.restore()


# ---- cây, thuyền, sông
def _tree(ctx, x, yb, kind, s, tod):
    if kind == "bamboo":
        g = _lit((0.34, 0.52, 0.26), tod)
        for i, dx in enumerate((-16, -4, 8, 18)):
            top = yb - (150 + 25 * i) * s
            _seg(ctx, (x + dx, yb), (x + dx + 6, top), 4 * s, g, ol=True)
            for j in range(1, 6):
                yy = yb - j * 28 * s - 30 * i
                _seg(ctx, (x + dx, yy), (x + dx + 6, yy - 2), 1.2, (0.22, 0.34, 0.15), ol=False)
            _ell(ctx, x + dx + 12, top + 6, 22 * s, 6 * s, g, a=0.9)
            _ell(ctx, x + dx - 10, top + 18, 18 * s, 5 * s, g, a=0.85)
        return
    if kind == "tree":
        trunk = _lit((0.40, 0.28, 0.18), tod)
        _poly(ctx, [(x - 9 * s, yb), (x - 5 * s, yb - 80 * s), (x + 5 * s, yb - 80 * s), (x + 9 * s, yb)], trunk)
        for dx, dy, r in ((-20, -110, 34), (10, -120, 40), (30, -100, 30), (-2, -90, 28)):
            _circ(ctx, x + dx * s, yb + dy * s, r * s, _lit((0.22, 0.42, 0.22), tod), ol=True)
        return
    # cây đa: thân lớn, tán rộng, rễ phụ
    trunk = _lit((0.36, 0.26, 0.20), tod)
    crown = _lit((0.20, 0.40, 0.22), tod)
    light = _lit((0.34, 0.56, 0.30), tod)
    _ell(ctx, x, yb + 2, 95 * s, 8 * s, (0.02, 0.02, 0.04), a=0.0)
    _poly(ctx, [(x - 14 * s, yb), (x - 8 * s, yb - 110 * s), (x + 8 * s, yb - 110 * s), (x + 14 * s, yb)], trunk)
    for dx in (-36, -12, 14, 38):
        _seg(ctx, (x + dx * s * 0.6, yb - 80 * s), (x + dx * s, yb), 3 * s, trunk, ol=False)
    for dx, dy, r in ((-70, -150, 46), (-20, -178, 56), (40, -170, 52), (85, -140, 40),
                      (0, -130, 60), (-45, -120, 40), (50, -118, 42)):
        _circ(ctx, x + dx * s, yb + dy * s, r * s, crown, ol=True)
    for dx, dy, r in ((-30, -186, 30), (20, -196, 28), (60, -152, 24)):
        _circ(ctx, x + dx * s, yb + dy * s, r * s, light)


def _boat(ctx, x, y, s, tod, t, ph):
    bob = math.sin(t * 1.4 + ph) * 3
    hull = _lit(WOOD, tod)
    _poly(ctx, [(x - 60 * s, y + bob), (x + 60 * s, y + bob), (x + 46 * s, y + 14 * s + bob),
                (x - 46 * s, y + 14 * s + bob)], hull)
    _poly(ctx, [(x - 40 * s, y + bob - 4 * s), (x + 40 * s, y + bob - 4 * s), (x + 30 * s, y - 22 * s + bob),
                (x - 30 * s, y - 22 * s + bob)], _lit((0.60, 0.48, 0.30), tod), lw=1.2)
    _seg(ctx, (x + 20 * s, y - 22 * s + bob), (x + 20 * s, y - 60 * s + bob), 2.5, WOOD)
    ang = 0.3 * math.sin(t * 2 + ph)
    _seg(ctx, (x - 30 * s, y + 4 * s + bob), (x - 30 * s + 60 * s * math.cos(ang), y + 30 * s + bob), 2.5,
         WOOD)


def _mid(ctx, W, H, t, off, tod):
    ctx.save()
    ctx.scale(W / REF_W, H / REF_H)
    T = TOD[tod]
    top_c = _lit((0.40, 0.56, 0.62), tod)
    bot_c = _lit((0.16, 0.30, 0.36), tod)
    g = cairo.LinearGradient(0, 470, 0, 740)
    g.add_color_stop_rgb(0, *top_c)
    g.add_color_stop_rgb(1, *bot_c)
    _poly(ctx, [(-20, 472), (1620, 472), (1620, 740), (-20, 740)], (0, 0, 0), ol=False)
    ctx.set_source(g)
    ctx.rectangle(-20, 472, 1640, 268)
    ctx.fill()
    # phản chiếu mặt trời và gợn sóng
    sxr = T["sx"] * REF_W
    if tod != "night":
        _poly(ctx, [(sxr - 26, 480), (sxr + 26, 480), (sxr + 14, 700), (sxr - 14, 700)],
              _lit(T["sun"], tod), a=0.22, ol=False)
    for i in range(30):
        y = 480 + i * 7.5
        x = (i * 263.0 - off + t * (30 + 6 * (i % 4))) % 1600
        w = 30 + 20 * (i % 3)
        _seg(ctx, (x, y), (x + w, y), 1.6, _lit((0.85, 0.92, 0.95), tod), a=0.30 + 0.1 * (i % 2), ol=False)
    # bờ xa cây cối
    for wx, kind, s in TREES:
        for x in _wrap_xs(wx, off, PER, -20, 1620):
            _shadow(ctx, x, 474, 120 * s, 60 * s, tod, 0.7)
            _tree(ctx, x, 476, kind, s, tod)
    # lau sậy bờ gần mặt nước
    for wx, h, lean in REEDS:
        for x in _wrap_xs(wx, off, PER, -20, 1620):
            sway = math.sin(t * 1.6 + wx) * 4
            _seg(ctx, (x, 668), (x + lean * h + sway, 668 - h), 2.2, _lit((0.42, 0.50, 0.24), tod))
    # thuyền đậu/trôi
    for wx, s, ph in BOATS:
        for x in _wrap_xs(wx, off, PER, -20, 1620):
            _boat(ctx, x, 620, s, tod, t, ph)
    ctx.restore()


# ---- bến gỗ, bàn thờ cờ, cỏ (lớp gần)
def _flag(ctx, x, y, h, t, ph, tod):
    _seg(ctx, (x, y), (x, y - h), 3.5, WOOD, ol=True)
    _circ(ctx, x, y - h - 3, 3, GOLD, ol=True)
    w = 58
    wave = math.sin(t * 3 + ph) * 7
    col = _lit(FLAG, tod)
    ctx.move_to(x, y - h + 6)
    ctx.curve_to(x + w * 0.35, y - h + 6 + wave, x + w * 0.7, y - h + 6 - wave, x + w, y - h + 6 + wave)
    ctx.line_to(x + w, y - h + 6 + 44 + wave)
    ctx.curve_to(x + w * 0.7, y - h + 50 - wave, x + w * 0.35, y - h + 50 + wave, x, y - h + 50)
    ctx.close_path()
    _c(ctx, col)
    ctx.fill_preserve()
    ctx.set_line_width(1.4)
    _c(ctx, OUTLINE)
    ctx.stroke()
    # viền vàng trong cờ
    ctx.move_to(x + 4, y - h + 10)
    ctx.line_to(x + w - 4, y - h + 10 + wave)
    ctx.line_to(x + w - 4, y - h + 44 + wave)
    ctx.line_to(x + 4, y - h + 44)
    ctx.close_path()
    _c(ctx, GOLD)
    ctx.set_line_width(1.6)
    ctx.stroke()


def _altar(ctx, x, yd, t, tod):
    wood = _lit((0.52, 0.34, 0.20), tod)
    _poly(ctx, [(x - 42, yd - 26), (x + 42, yd - 26), (x + 46, yd - 14), (x - 46, yd - 14)], wood)
    _poly(ctx, [(x - 38, yd - 14), (x + 38, yd - 14), (x + 34, yd), (x - 34, yd)],
          _lit((0.36, 0.22, 0.14), tod))
    _poly(ctx, [(x - 14, yd - 30), (x + 14, yd - 30), (x + 10, yd - 40), (x - 10, yd - 40)],
          _lit((0.70, 0.55, 0.25), tod))
    _seg(ctx, (x + 30, yd - 26), (x + 30, yd - 46), 2, _lit((0.9, 0.85, 0.7), tod))
    _circ(ctx, x + 30, yd - 49, 2.5, _lit((1.0, 0.6, 0.2), tod))
    for i in range(3):
        ph = t * 0.9 + i * 1.7
        px, py = x - 30 + i * 2, yd - 48
        pts = [(px + math.sin(ph + k * 0.6) * 5 * (k / 6), py - k * 8) for k in range(1, 7)]
        for a, b in zip(pts, pts[1:]):
            _seg(ctx, a, b, 2.4 * (1 - 0.1 * i), _lit((0.75, 0.75, 0.75), tod), a=0.35, ol=False)


def _near(ctx, W, H, t, off, tod):
    ctx.save()
    ctx.scale(W / REF_W, H / REF_H)
    # bờ đất và cỏ
    ground = _lit((0.36, 0.44, 0.22), tod)
    edge = [(-20, 760)]
    for x in range(-20, 1621, 40):
        edge.append((x, 742 + 6 * math.sin(x * 0.05 + off * 0.01)))
    edge += [(1620, 900), (-20, 900)]
    _poly(ctx, edge, ground)
    _poly(ctx, [(-20, 790), (1620, 790), (1620, 900), (-20, 900)],
          _lit((0.26, 0.30, 0.16), tod), ol=False)
    # bến gỗ: mặt sàn và cọc
    deck = _lit((0.62, 0.46, 0.28), tod)
    _poly(ctx, [(-20, 712), (1620, 712), (1620, 742), (-20, 742)], deck)
    for i in range(0, 1640, 36):
        _seg(ctx, (i - 20, 712), (i - 20, 742), 1.2, _lit((0.42, 0.30, 0.18), tod), ol=False)
    for x in range(40, 1620, 320):
        _poly(ctx, [(x, 742), (x + 10, 742), (x + 9, 800), (x + 1, 800)], _lit((0.34, 0.24, 0.15), tod))
    # đổ bóng bến lên mặt sông (nhẹ)
    _poly(ctx, [(-20, 742), (1620, 742), (1620, 752), (-20, 752)], (0.02, 0.02, 0.04), a=0.15, ol=False)
    # lễ tế cờ: ba cột cờ, bàn thờ
    base_y = 716
    for x, h, ph in ((120, 300, 0.0), (210, 260, 1.2), (72, 230, 2.1)):
        _shadow(ctx, x, base_y, h, 10, tod, 0.9)
    _altar(ctx, 150, base_y, t, tod)
    _flag(ctx, 120, base_y, 300, t, 0.0, tod)
    _flag(ctx, 214, base_y, 260, t, 1.2, tod)
    _flag(ctx, 62, base_y, 230, t, 2.1, tod)
    # cột và cờ phía phải (đối trọng, sát mép)
    _shadow(ctx, 1480, base_y, 260, 10, tod, 0.9)
    _flag(ctx, 1480, base_y, 260, t, 3.0, tod)
    _poly(ctx, [(1500, 690), (1560, 690), (1556, 716), (1504, 716)], _lit((0.66, 0.60, 0.48), tod))
    # sậy bờ gần (chỉ ở hai mép và đáy)
    for wx, h, lean in NEAR_REEDS:
        for x in _wrap_xs(wx, off, PER, -20, 1620):
            if 300 < x < 1300 and h < 80:
                continue
            sway = math.sin(t * 1.8 + wx * 0.01) * 6
            col = _lit((0.30, 0.42, 0.18), tod)
            _seg(ctx, (x, 762), (x + lean * h + sway, 762 - h), 2.5, col)
            _seg(ctx, (x + 4, 762), (x + 4 + lean * h * 0.7 + sway, 762 - h * 0.75), 2.0, col)
    ctx.restore()


# ---- API
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC05. cam_x (m) dịch lớp theo thị sai: far 5%, mid 25%, near 100%.
    tod: dawn | morning | noon | dusk | night. Lớp near để trống giữa dưới (40–90% H)."""
    if tod not in TOD:
        tod = "morning"
    if layer not in ("sky", "far", "mid", "near", "all"):
        layer = "all"
    off = lambda k: cam_x * PX_PER_M * PARA[k]
    if layer in ("sky", "all"):
        _sky(ctx, W, H, t, off("sky"), tod)
    if layer in ("far", "all"):
        _far(ctx, W, H, t, off("far"), tod)
    if layer in ("mid", "all"):
        _mid(ctx, W, H, t, off("mid"), tod)
    if layer in ("near", "all"):
        _near(ctx, W, H, t, off("near"), tod)
