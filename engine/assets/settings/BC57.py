# -*- coding: utf-8 -*-
"""BC57 – Khả Lưu – Bồ Ải (v2): sông Lam, núi, nhà sàn Tày, lửa trại. Cắt giấy 2D bằng cairo.
Chỉ dùng math, random.Random(seed) cố định và pycairo. Không đọc file, không mạng."""
import math
import random
import cairo

META = {"id": "BC57", "ten": "Khả Lưu – Bồ Ải", "layers": ["sky", "far", "mid", "near"]}

TAU = math.tau
OUTLINE = (0.10, 0.07, 0.05)
PX_PER_M = 30.0
PARALLAX = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}
HORIZON = 0.60
RIVER_TOP, RIVER_BOT = 0.67, 0.80
GROUND = 0.86

TOD = {
    "dawn":    dict(top="#2c3e6e", bot="#f4b183", sun=(0.12, 0.62), sc="#ffb27a", si=0.75,
                    tint="#c9a0a8", moon=False, stars=0.3, fire=0.5),
    "morning": dict(top="#7db8dc", bot="#e9f2d6", sun=(0.22, 0.22), sc="#fff0c2", si=1.0,
                    tint="#c8d8b0", moon=False, stars=0.0, fire=0.15),
    "noon":    dict(top="#4f9fd6", bot="#c4e6f2", sun=(0.50, 0.05), sc="#ffffff", si=1.05,
                    tint="#d5e6e0", moon=False, stars=0.0, fire=0.0),
    "dusk":    dict(top="#4b3b6e", bot="#f0884b", sun=(0.88, 0.30), sc="#ffb060", si=0.8,
                    tint="#d89a78", moon=False, stars=0.2, fire=0.7),
    "night":   dict(top="#060b1c", bot="#1d2a4a", sun=(0.72, 0.18), sc="#b8c8ff", si=0.32,
                    tint="#4a5a80", moon=True, stars=1.0, fire=1.0),
}


# ---------------------------------------------------------------- màu / hình
def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def shade(c, f):
    return tuple(max(0.0, min(1.0, v * f)) for v in c)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _poly(ctx, pts, rgb, outline=True, lw=1.6):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _circle(ctx, x, y, r, rgb, outline=True, lw=1.4):
    ctx.arc(x, y, r, 0, TAU)
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _seg(ctx, p, q, w, rgb, outline=False):
    ctx.set_line_cap(1)
    if outline:
        ctx.set_line_width(w + 2.5)
        _c(ctx, OUTLINE)
        ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()
    ctx.set_line_width(w)
    _c(ctx, rgb)
    ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()


def _glow(ctx, x, y, r, rgb, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, rgb[0], rgb[1], rgb[2], a)
    g.add_color_stop_rgba(1, rgb[0], rgb[1], rgb[2], 0.0)
    ctx.set_source(g)
    ctx.arc(x, y, r, 0, TAU)
    ctx.fill()


def _lit(cfg, base, haze=0.0, k=1.0):
    """Màu theo ánh sáng hiện tại; haze pha về màu không khí (thị sai chiều sâu)."""
    c = mix(base, cfg["tint"], haze)
    return shade(c, k * (0.42 + 0.58 * cfg["si"]))


def _cfg(tod, W, H):
    c = TOD.get(tod, TOD["morning"])
    sx, sy = c["sun"]
    return dict(
        top=hex2rgb(c["top"]), bot=hex2rgb(c["bot"]), sc=hex2rgb(c["sc"]),
        tint=hex2rgb(c["tint"]), si=c["si"], moon=c["moon"], stars=c["stars"],
        fire=c["fire"], night=tod == "night", fade=0.45 if tod == "night" else 1.0,
        sx=sx * W, sy=sy * H, dir=1.0 if sx < 0.5 else -1.0,
        slen=0.35 + 1.4 * min(1.0, max(0.0, (sy - 0.05) / 0.6)),
    )


def _shadow(ctx, x, yb, w, cfg, a=0.35):
    """Bóng đổ dẹt dưới chân, lệch theo hướng ngược nguồn sáng."""
    ctx.save()
    ctx.translate(x + cfg["dir"] * w * 0.3 * cfg["slen"], yb + 1)
    ctx.scale(max(4.0, w * 0.6), 3.5)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, (0.02, 0.02, 0.03), a * cfg["fade"])
    ctx.fill()


def _copies(off, P, W, xn):
    x0 = xn * P
    for k in (-1, 0, 1):
        x = x0 - off + k * P
        if -0.3 * W <= x <= 1.3 * W:
            yield x


def _ridge_pts(seed, amp, base, P, N=56, terms=4):
    """Đường núi tuần hoàn theo P; ít điểm hơn để nhẹ CPU."""
    rng = random.Random(seed)
    ts = [(rng.randint(1, 6), rng.uniform(0, TAU), rng.uniform(0.4, 1.0)) for _ in range(terms)]
    norm = sum(t[2] for t in ts)
    pts = []
    for i in range(N + 1):
        x = P * i / N
        s = sum(w * abs(math.sin(math.pi * k * x / P + ph)) for k, ph, w in ts)
        pts.append((x, base - amp * s / norm))
    return pts


def _ridge(ctx, pts, bottom, P, W, off, cfg, col, haze):
    """Núi hai mặt: mặt đón nắng sáng, mặt khuất tối. Các đoạn cùng mặt được gộp thành một polygon."""
    lit = _lit(cfg, col, haze, 1.15)
    dark = _lit(cfg, col, haze, 0.66)
    # gộp đoạn liên tiếp cùng mặt
    runs, cur = [], None
    for i in range(len(pts) - 1):
        rising = pts[i + 1][1] < pts[i][1]
        face = rising == (cfg["dir"] > 0)           # True = đón nắng
        if cur is None or cur[0] != face:
            cur = [face, i, i + 1]
            runs.append(cur)
        else:
            cur[2] = i + 1
    for k in (-1, 0, 1):
        dx = -off + k * P
        if dx > W or dx + P < 0:
            continue
        ctx.save()
        ctx.translate(dx, 0)
        full = pts + [(pts[-1][0], bottom), (pts[0][0], bottom)]
        _poly(ctx, full, lit, outline=False)
        for face, a, b in runs:
            if face:
                continue
            seg = pts[a:b + 1]
            _poly(ctx, seg + [(seg[-1][0], bottom), (seg[0][0], bottom)], dark, outline=False)
        ctx.restore()


# ---------------------------------------------------------------- vật thể
def _tree(ctx, x, yb, h, cfg, col):
    lit = _lit(cfg, col, 0.1, 1.25)
    dk = _lit(cfg, col, 0.1, 0.62)
    trunk = _lit(cfg, (0.29, 0.20, 0.14), 0.1, 1.0)
    _shadow(ctx, x, yb, h * 0.5, cfg, 0.3)
    _poly(ctx, [(x - h * 0.03, yb), (x + h * 0.03, yb), (x + h * 0.02, yb - h * 0.45),
                (x - h * 0.02, yb - h * 0.45)], trunk, lw=1.4)
    cy, r = yb - h * 0.68, h * 0.26
    for dx, dy, rr in ((-0.14, 0.06, 0.9), (0.14, 0.02, 1.0), (0.0, -0.14, 1.1)):
        _circle(ctx, x + dx * h, cy + dy * h, r * rr, dk)
    # khối sáng đón nguồn sáng
    _circle(ctx, x + cfg["dir"] * r * 0.35, cy - r * 0.3, r * 0.7, lit, outline=False)


def _bamboo(ctx, x, yb, h, cfg, col, seed):
    rng = random.Random(seed)
    stalk = _lit(cfg, col, 0.05, 1.0)
    dk = _lit(cfg, col, 0.05, 0.7)
    _shadow(ctx, x, yb, h * 0.25, cfg, 0.25)
    for i in range(3):
        sx = x + (i - 1) * h * 0.06 + rng.uniform(-3, 3)
        top = yb - h * rng.uniform(0.85, 1.0)
        _seg(ctx, (sx, yb), (sx + rng.uniform(-5, 5), top), 5.5, stalk, outline=True)
        for j in range(1, 5):                        # đốt tre
            ny = yb - (yb - top) * j / 5
            _seg(ctx, (sx - 3, ny), (sx + 3, ny), 1.2, dk)
        for j in range(2):                           # lá dài, bên đón sáng
            ly = top + (yb - top) * (0.12 + 0.18 * j)
            d = cfg["dir"] * (1 if j == 0 else -1)
            _poly(ctx, [(sx, ly), (sx + d * h * 0.16, ly - h * 0.05),
                        (sx + d * h * 0.04, ly + h * 0.03)], dk, lw=0.9)


def _rock(ctx, x, yb, w, cfg, col):
    pts = [(x - w, yb), (x - w * 0.7, yb - w * 0.45), (x - w * 0.1, yb - w * 0.6),
           (x + w * 0.6, yb - w * 0.4), (x + w, yb)]
    _shadow(ctx, x, yb, w, cfg, 0.3)
    _poly(ctx, pts, _lit(cfg, col), lw=1.4)
    _poly(ctx, [(x - w * 0.1, yb - w * 0.6), (x + w * 0.6, yb - w * 0.4), (x + w, yb), (x + w * 0.1, yb)],
          _lit(cfg, col, 0.0, 0.7), outline=False)


def _stilt(ctx, x, yb, s, cfg):
    """Nhà sàn Tày: cột, sàn, vách gỗ, mái lá hai mái, cửa sổ và cầu thang."""
    wood = _lit(cfg, (0.45, 0.31, 0.18), 0.05)
    wood_d = _lit(cfg, (0.30, 0.20, 0.12), 0.05)
    thatch = _lit(cfg, (0.62, 0.52, 0.30), 0.05)
    thatch_d = _lit(cfg, (0.42, 0.34, 0.20), 0.05)
    _shadow(ctx, x, yb, 60 * s, cfg, 0.35)
    for px in (-34, -14, 14, 34):
        _seg(ctx, (x + px * s, yb), (x + px * s, yb - 32 * s), 3.2 * s, wood_d, outline=True)
    _poly(ctx, [(x - 42 * s, yb - 32 * s), (x + 42 * s, yb - 32 * s),
                (x + 42 * s, yb - 28 * s), (x - 42 * s, yb - 28 * s)], wood)
    _poly(ctx, [(x - 36 * s, yb - 28 * s), (x + 36 * s, yb - 28 * s),
                (x + 36 * s, yb - 58 * s), (x - 36 * s, yb - 58 * s)], wood)
    for i in range(1, 5):                            # ván vách
        xx = x - 36 * s + i * 72 * s / 5
        _seg(ctx, (xx, yb - 28 * s), (xx, yb - 58 * s), 1.0 * s, wood_d)
    _poly(ctx, [(x - 14 * s, yb - 42 * s), (x + 4 * s, yb - 42 * s),
                (x + 4 * s, yb - 52 * s), (x - 14 * s, yb - 52 * s)], (0.15, 0.10, 0.07), lw=1.0)
    # cầu thang xiên
    _seg(ctx, (x + 40 * s, yb), (x + 28 * s, yb - 28 * s), 3 * s, wood_d, outline=True)
    # mái lá: hai mái dốc, mép đón sáng
    _poly(ctx, [(x - 56 * s, yb - 56 * s), (x + 56 * s, yb - 56 * s),
                (x + 24 * s, yb - 90 * s), (x - 24 * s, yb - 90 * s)], thatch)
    _poly(ctx, [(x + 24 * s, yb - 90 * s), (x + 56 * s, yb - 56 * s),
                (x + 40 * s, yb - 56 * s), (x + 12 * s, yb - 90 * s)], thatch_d, outline=False)
    _seg(ctx, (x - 26 * s, yb - 90 * s), (x + 26 * s, yb - 90 * s), 3 * s, thatch_d, outline=True)


def _boat(ctx, x, yw, L, cfg):
    wood = _lit(cfg, (0.42, 0.28, 0.16))
    hull = [(x - L / 2, yw - L * 0.06), (x + L / 2, yw - L * 0.08),
            (x + L / 2 - L * 0.12, yw + L * 0.05), (x - L / 2 + L * 0.12, yw + L * 0.06)]
    _poly(ctx, [(p[0], p[1] + L * 0.22) for p in hull], _lit(cfg, (0.2, 0.2, 0.25)), outline=False)
    _poly(ctx, hull, wood, lw=1.8)
    _seg(ctx, (x - L * 0.3, yw - L * 0.07), (x + L * 0.3, yw - L * 0.09), 3, _lit(cfg, (0.2, 0.12, 0.07)))
    lx = x + L * 0.22
    _seg(ctx, (lx, yw - L * 0.08), (lx, yw - L * 0.48), 3, _lit(cfg, (0.3, 0.2, 0.1)), outline=True)
    lamp = (1.0, 0.75, 0.35)
    if cfg["fire"] > 0.3:
        _glow(ctx, lx, yw - L * 0.5, L * 0.35, lamp, 0.35 * cfg["fire"])
    _circle(ctx, lx, yw - L * 0.5, 4, lamp, outline=False)
    _shadow(ctx, x, yw, L * 0.4, cfg, 0.2)


def _fire(ctx, x, yb, u, t, cfg, W):
    """Lửa trại: củi, lưỡi lửa ba lớp, tia lửa bay lên, ánh cam lan trên bờ."""
    _glow(ctx, x, yb - 14 * u, W * 0.12, (1.0, 0.6, 0.2), 0.45 * max(cfg["fire"], 0.4))
    _seg(ctx, (x - 16 * u, yb - 2 * u), (x + 14 * u, yb - 6 * u), 3.5 * u, (0.25, 0.15, 0.08), outline=True)
    _seg(ctx, (x + 16 * u, yb - 2 * u), (x - 14 * u, yb - 6 * u), 3.5 * u, (0.22, 0.13, 0.07), outline=True)
    f = 1 + 0.12 * math.sin(t * 9 + x) + 0.06 * math.sin(t * 23)
    sway = math.sin(t * 7 + x * 0.01) * 2 * u
    for col, wdt, hgt in (((0.85, 0.22, 0.08), 14, 36), ((1.0, 0.6, 0.12), 9, 25), ((1.0, 0.92, 0.35), 5, 14)):
        h = hgt * u * f
        _poly(ctx, [(x - wdt * u, yb - 4 * u), (x + sway, yb - h), (x + wdt * u, yb - 4 * u)], col, lw=1.0)
    for i in range(5):                               # tia lửa
        ph = (t * 0.5 + i * 0.2) % 1.0
        sx = x + math.sin(i * 2.7 + t) * 8 * u
        _circle(ctx, sx, yb - 40 * u - ph * 60 * u, 1.3 * u, (1.0, 0.8, 0.4), outline=False)


# ---------------------------------------------------------------- các lớp
def _sky(ctx, W, H, t, off, cfg):
    g = cairo.LinearGradient(0, 0, 0, H * 0.75)
    g.add_color_stop_rgb(0, *cfg["top"])
    g.add_color_stop_rgb(1, *cfg["bot"])
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()
    rng = random.Random(57)
    for _ in range(60):                               # sao (chỉ đêm / bình minh)
        x, y = rng.random() * W, rng.random() * H * 0.5
        r, ph = rng.uniform(0.8, 2.0), rng.random()
        if cfg["stars"] > 0:
            a = cfg["stars"] * (0.55 + 0.45 * math.sin(t * 2 + ph * TAU))
            ctx.set_source_rgba(1, 1, 0.95, a)
            ctx.arc(x, y, r, 0, TAU); ctx.fill()
    if not cfg["night"]:
        crng = random.Random(11)
        for _ in range(3):
            cx, cy = crng.random() * W, H * (0.08 + 0.12 * crng.random())
            for dx, dy, rr in ((0, 0, 40), (45, 6, 30), (-40, 8, 28)):
                _circle(ctx, cx + dx * W / 900, cy + dy, rr * H / 600,
                        mix(cfg["bot"], (1, 1, 1), 0.6), outline=False)
    sx, sy = cfg["sx"], cfg["sy"]
    if cfg["moon"]:
        _glow(ctx, sx, sy, H * 0.22, cfg["sc"], 0.35)
        _circle(ctx, sx, sy, H * 0.035, (0.93, 0.94, 0.98), outline=False)
        _circle(ctx, sx - H * 0.01, sy - H * 0.01, H * 0.008, (0.78, 0.8, 0.86), outline=False)
    else:
        _glow(ctx, sx, sy, H * 0.3, cfg["sc"], 0.5 * cfg["si"])
        _circle(ctx, sx, sy, H * 0.045, cfg["sc"], outline=False)
    hz = mix(cfg["bot"], cfg["tint"], 0.5)           # sương chân trời
    g2 = cairo.LinearGradient(0, H * 0.45, 0, H * HORIZON)
    g2.add_color_stop_rgba(0, hz[0], hz[1], hz[2], 0.0)
    g2.add_color_stop_rgba(1, hz[0], hz[1], hz[2], 0.7)
    ctx.set_source(g2); ctx.rectangle(0, H * 0.45, W, H * (HORIZON - 0.45)); ctx.fill()


def _far(ctx, W, H, t, off, cfg):
    P = 2 * W
    back = _ridge_pts(21, 0.30 * H, HORIZON * H, P)
    front = _ridge_pts(33, 0.17 * H, HORIZON * H + 0.04 * H, P, terms=3)
    _ridge(ctx, back, HORIZON * H + 0.5 * H, P, W, off, cfg, (0.24, 0.34, 0.42), 0.55)
    _ridge(ctx, front, HORIZON * H + 0.5 * H, P, W, off, cfg, (0.20, 0.30, 0.30), 0.3)


def _mid(ctx, W, H, t, off, cfg):
    P = 2 * W
    rt, rb = RIVER_TOP * H, RIVER_BOT * H
    rng = random.Random(5)
    trees = [(rng.random(), rng.uniform(0.13, 0.22) * H) for _ in range(7)]
    for xn, h in trees:                              # cây bờ xa
        for x in _copies(off, P, W, xn):
            _tree(ctx, x, rt + 0.01 * H, h, cfg, (0.18, 0.30, 0.20))
    g = cairo.LinearGradient(0, rt, 0, rb)           # dải sông Lam
    g.add_color_stop_rgb(0, *_lit(cfg, (0.16, 0.30, 0.38)))
    g.add_color_stop_rgb(1, *_lit(cfg, (0.07, 0.16, 0.22)))
    ctx.set_source(g); ctx.rectangle(0, rt, W, rb - rt); ctx.fill()
    srng = random.Random(8)                          # ánh phản chiếu lấp lánh
    hl = _lit(cfg, (0.6, 0.72, 0.78), 0.2, 1.0)
    for _ in range(14):
        xn, yn, ln = srng.random(), rt + srng.random() * (rb - rt), srng.uniform(0.02, 0.07)
        a = 0.15 + 0.15 * math.sin(t * 3 + xn * 40)
        for x in _copies((t * 18) % P, P, W, xn):
            ctx.set_source_rgba(hl[0], hl[1], hl[2], a)
            ctx.rectangle(x, yn, ln * W, 2); ctx.fill()
    for x in _copies(off, P, W, 0.33):               # thuyền giữa sông
        _boat(ctx, x, rt + 0.08 * H, 0.14 * W, cfg)
    bank = rb + 0.02 * H
    bpts = _ridge_pts(44, 0.025 * H, bank, P, terms=3)
    _ridge(ctx, bpts, bank + 0.3 * H, P, W, off, cfg, (0.27, 0.40, 0.22), 0.1)
    for x in _copies(off, P, W, 0.36):               # nhà sàn trên bờ
        _stilt(ctx, x, bank + 0.02 * H, H / 260.0, cfg)
    for xn, h, sd in ((0.05, 0.16, 11), (0.58, 0.14, 12), (0.70, 0.18, 13)):
        for x in _copies(off, P, W, xn):
            _bamboo(ctx, x, bank + 0.01 * H, h * H, cfg, (0.36, 0.52, 0.22), sd)
    u = H / 380.0                                    # lửa trại
    for x in _copies(off, P, W, 0.80):
        _fire(ctx, x, bank + 0.035 * H, u, t, cfg, W)


def _near(ctx, W, H, t, off, cfg):
    P = W
    gy = GROUND * H
    g = cairo.LinearGradient(0, gy, 0, H)
    g.add_color_stop_rgb(0, *_lit(cfg, (0.30, 0.42, 0.20)))
    g.add_color_stop_rgb(1, *_lit(cfg, (0.16, 0.22, 0.12)))
    ctx.set_source(g); ctx.rectangle(0, gy, W, H - gy); ctx.fill()
    rng = random.Random(9)
    for _ in range(40):                              # cỏ tuft
        xn, hh = rng.random(), rng.uniform(0.012, 0.03) * H
        for x in _copies(off, P, W, xn):
            _seg(ctx, (x, gy + 2), (x + rng.uniform(-6, 6), gy + 2 - hh), 2, _lit(cfg, (0.30, 0.48, 0.20)))
    for _ in range(5):                               # đá
        xn, w = rng.random(), rng.uniform(0.02, 0.04) * W
        for x in _copies(off, P, W, xn):
            if 0.12 * W < x < 0.88 * W:
                _rock(ctx, x, gy + 0.05 * H, w, cfg, (0.48, 0.44, 0.40))
    brng = random.Random(19)                         # tre cao hai mép
    for xn in (0.02, 0.07, 0.11, 0.90, 0.95, 0.98):
        h = brng.uniform(0.6, 0.85) * H
        for x in _copies(off, P, W, xn):
            if x < 0.14 * W or x > 0.86 * W:
                _bamboo(ctx, x, gy + 0.10 * H, h, cfg, (0.30, 0.46, 0.20), int(xn * 1e4))
    for x in _copies(off, P, W, 0.0):                # bến gỗ mép trái
        if -0.2 * W < x < 0.12 * W:
            y0 = RIVER_BOT * H + 0.01 * H
            for i in range(4):
                _poly(ctx, [(x + i * 0.03 * W, y0), (x + (i + 1) * 0.03 * W, y0),
                            (x + (i + 1) * 0.03 * W, y0 + 0.012 * H), (x + i * 0.03 * W, y0 + 0.012 * H)],
                      _lit(cfg, (0.43, 0.31, 0.19)), lw=1.3)
            for px in (0.02, 0.10):
                _seg(ctx, (x + px * W, y0 + 0.012 * H), (x + px * W, y0 + 0.07 * H), 5,
                     _lit(cfg, (0.30, 0.20, 0.12)), outline=True)


FUNCS = {"sky": _sky, "far": _far, "mid": _mid, "near": _near}


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC57. layer: sky|far|mid|near|all. cam_x (m) -> thị sai far 5%, mid 25%, near 100%."""
    cfg = _cfg(tod, W, H)
    names = ["sky", "far", "mid", "near"] if layer == "all" else [layer]
    for name in names:
        fn = FUNCS.get(name)
        if fn is None:
            continue
        ctx.save()
        period = 2 * W if name in ("far", "mid", "sky") else W
        off = (cam_x * PX_PER_M * PARALLAX[name]) % period
        fn(ctx, W, H, t, off, cfg)
        ctx.restore()
