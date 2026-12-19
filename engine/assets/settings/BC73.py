# -*- coding: utf-8 -*-
"""BC73 — Cầu phao sông Hồng: bối cảnh cắt giấy 4 lớp (sky/far/mid/near) bằng cairo.
Thị sai: far 5%, mid 25%, near 100% so với cam_x. Lớp near để trống giữa (40–90% H)."""
import math
import random
import cairo

META = {"id": "BC73", "ten": "Cầu phao sông Hồng", "layers": ["sky", "far", "mid", "near"]}

PAR = {"far": 0.05, "mid": 0.25, "near": 1.0}
HOR = 0.50
RIV0, RIV1 = 0.58, 0.80
DECK = 0.645
M_PER_SCREEN = 60.0
OUT = (0.10, 0.07, 0.05)

TOD = {
    "dawn":    dict(top="#7A8FB5", hor="#F6C7A0", sun="#FFB38A", sx=0.10, sy=0.47, elev=0.15, amb=0.82, tint="#8090B0"),
    "morning": dict(top="#8EC5E8", hor="#E6F2F2", sun="#FFF1C2", sx=0.26, sy=0.20, elev=0.50, amb=1.00, tint="#FFFFFF"),
    "noon":    dict(top="#4FA8DE", hor="#BFE3F2", sun="#FFFBE6", sx=0.50, sy=0.05, elev=1.00, amb=1.00, tint="#FFFFFF"),
    "dusk":    dict(top="#4E4478", hor="#F59A5B", sun="#FF8A4C", sx=0.90, sy=0.44, elev=0.15, amb=0.78, tint="#A08090"),
    "night":   dict(top="#0C1630", hor="#25355A", sun="#E8EEF8", sx=0.78, sy=0.14, elev=0.30, amb=0.42, tint="#5070A0"),
}

_RS = random.Random(73)
STARS = [(_RS.random(), _RS.random() * 0.45, 0.5 + 0.5 * _RS.random()) for _ in range(90)]
_RC = random.Random(731)
CLOUDS = [(_RC.random(), 0.08 + 0.22 * _RC.random(), 0.6 + 0.8 * _RC.random()) for _ in range(7)]


# ---------------------------------------------------------------- tiện ích
def _h(i):
    return (math.sin(i * 127.1 + 311.7) * 43758.5453) % 1.0


def _hex(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _sh(c, k):
    return tuple(min(1.0, v * k) for v in c)


def _L(P, c):
    return _mix(_sh(c, P["amb"]), P["tint"], 0.15 * (1.0 - P["amb"]))


def _poly(ctx, P, pts, c, outline=False, lw=1.5):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgb(*_L(P, c))
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        ctx.set_source_rgb(*OUT)
        ctx.stroke()
    else:
        ctx.fill()


def _circ(ctx, P, x, y, r, c, a=1.0, outline=False):
    ctx.arc(x, y, r, 0, math.tau)
    ctx.set_source_rgba(*_L(P, c), a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(1.5); ctx.set_source_rgb(*OUT); ctx.stroke()
    else:
        ctx.fill()


def _line(ctx, P, p, q, w, c, a=1.0):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(w)
    ctx.set_source_rgba(*_L(P, c), a)
    ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()


def _shadow(ctx, P, pts, ground, alpha=None):
    """Bóng đổ: đỉnh cao h lệch theo hướng nắng sun_k*h, dẹt theo phối cảnh."""
    out = []
    for x, y in pts:
        h = max(0.0, ground - y)
        out.append((x + P["sun_k"] * h, ground - 0.3 * h))
    ctx.set_source_rgba(0.05, 0.04, 0.03, P["sha"] if alpha is None else alpha)
    ctx.move_to(*out[0])
    for p in out[1:]:
        ctx.line_to(*p)
    ctx.close_path(); ctx.fill()


def _ellipse_shadow(ctx, P, x, y, rx, ry):
    """Bóng dẹt dưới chân vật thể (đổ về phía nắng ngược)."""
    ctx.save()
    ctx.translate(x + P["sun_k"] * 0.1 * rx, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, math.tau)
    ctx.restore()
    ctx.set_source_rgba(0.04, 0.03, 0.02, P["sha"] + 0.1)
    ctx.fill()


def _params(W, H, t, cam_x, tod):
    T = TOD.get(tod, TOD["morning"])
    ppm = W / M_PER_SCREEN
    el = T["elev"]
    night = tod == "night"
    P = dict(W=W, H=H, t=t, ppm=ppm, top=T["top"], hor=T["hor"], sunc=_hex(T["sun"]),
             sx=T["sx"], sy=T["sy"], elev=el, amb=T["amb"], tint=_hex(T["tint"]),
             sun_k=(0.5 - T["sx"]) * 2.0 * min(1.6, 0.35 / max(el, 0.15)),
             star=1.0 if night else 0.0, moon=night, sha=0.14 if night else 0.36)
    for layer, f in PAR.items():
        P["off_" + layer] = -cam_x * ppm * f
    return P


# ---------------------------------------------------------------- lớp trời
def _sky(ctx, P):
    W, H, t = P["W"], P["H"], P["t"]
    g = cairo.LinearGradient(0, 0, 0, HOR * H)
    g.add_color_stop_rgb(0, *_hex(P["top"]))
    g.add_color_stop_rgb(1, *_hex(P["hor"]))
    ctx.set_source(g); ctx.rectangle(0, 0, W, HOR * H + 2); ctx.fill()
    if P["star"] > 0:
        for i, (u, v, b) in enumerate(STARS):
            a = P["star"] * b * (0.6 + 0.4 * math.sin(t * 2.3 + i))
            ctx.arc(u * W, v * H, 1.3, 0, math.tau)
            ctx.set_source_rgba(0.95, 0.96, 1.0, a); ctx.fill()
    sx, sy = P["sx"] * W, P["sy"] * H
    sc = P["sunc"]
    rg = cairo.RadialGradient(sx, sy, 0, sx, sy, 0.22 * H)
    rg.add_color_stop_rgba(0, *sc, 0.9)
    rg.add_color_stop_rgba(0.25, *sc, 0.35)
    rg.add_color_stop_rgba(1, *sc, 0.0)
    ctx.set_source(rg); ctx.arc(sx, sy, 0.22 * H, 0, math.tau); ctx.fill()
    if P["moon"]:
        ctx.arc(sx, sy, 0.035 * H, 0, math.tau); ctx.set_source_rgb(*sc); ctx.fill()
        for dx, dy, r in ((-0.012, -0.008, 0.008), (0.014, 0.01, 0.006), (0.002, 0.018, 0.004)):
            ctx.arc(sx + dx * H, sy + dy * H, r * H, 0, math.tau)
            ctx.set_source_rgba(0.55, 0.6, 0.7, 0.5); ctx.fill()
    else:
        _circ(ctx, P, sx, sy, 0.035 * H, P["sunc"], outline=True)
    # mây cắt giấy: mặt sáng phía nắng, đáy tối
    base_c = _mix(_hex(P["hor"]), (1, 1, 1), 0.75) if not P["moon"] else (0.30, 0.34, 0.46)
    for u, v, s in CLOUDS:
        cx = ((u * W + t * 6.0 * s) % (W * 1.3)) - W * 0.15
        cy = v * H
        r = 0.035 * H * s
        _poly(ctx, P, [(cx - 2.6 * r, cy + 0.5 * r), (cx + 2.6 * r, cy + 0.5 * r),
                       (cx + 2.2 * r, cy - 0.2 * r), (cx - 2.2 * r, cy - 0.2 * r)], _sh(base_c, 0.78))
        _circ(ctx, P, cx - 0.8 * r, cy, r * 1.1, base_c)
        _circ(ctx, P, cx + 0.6 * r, cy - 0.5 * r, r * 1.4, base_c)
        _circ(ctx, P, cx + 1.9 * r, cy + 0.1 * r, r * 0.9, base_c)
        _circ(ctx, P, cx + 0.6 * r + 0.3 * r, cy - 0.8 * r, r * 0.5, _sh(base_c, 1.08), a=0.6)


# ---------------------------------------------------------------- tháp chuông
def _tower(ctx, P, x, y, h, c):
    n = 3
    for i in range(n):
        yb = y - i * h / n
        w = h * 0.22 * (1 - 0.18 * i)
        seg = h / n
        _poly(ctx, P, [(x - w * 0.5, yb), (x + w * 0.5, yb), (x + w * 0.35, yb - seg * 0.55),
                       (x - w * 0.35, yb - seg * 0.55)], c)
        _poly(ctx, P, [(x - w * 0.95, yb - seg * 0.5), (x + w * 0.95, yb - seg * 0.5),
                       (x + w * 0.6, yb - seg * 0.7), (x, yb - seg * 0.95), (x - w * 0.6, yb - seg * 0.7)],
              _sh(c, 0.8))


def _far(ctx, P):
    W, H = P["W"], P["H"]
    base = HOR * H
    off = P["off_far"]
    pts = []
    x = -20.0
    while x <= W + 20:
        wx = (x - off) / P["ppm"]
        y = base - H * (0.07 + 0.05 * math.sin(wx * 0.23 + 0.7) + 0.025 * math.sin(wx * 0.71 + 2.0)
                        + 0.03 * math.sin(wx * 0.09))
        pts.append((x, y))
        x += 10
    pts += [(W + 20, base + 4), (-20, base + 4)]
    far_c = _mix(_hex(P["hor"]), (0.35, 0.45, 0.6), 0.55)
    _poly(ctx, P, pts, far_c)
    tx = off + 22 * P["ppm"]
    if -60 < tx < W + 60:
        _tower(ctx, P, tx, base - 0.02 * H, 0.14 * H, _mix(far_c, (0.2, 0.2, 0.25), 0.4))


# ---------------------------------------------------------------- lớp giữa
def _village(ctx, P, x, y, s):
    wall = (0.90, 0.84, 0.70)
    _ellipse_shadow(ctx, P, x, y, 9 * s, 1.5 * s)
    _poly(ctx, P, [(x - 7 * s, y), (x + 7 * s, y), (x + 7 * s, y - 6 * s), (x - 7 * s, y - 6 * s)], wall, True, 1.0)
    _poly(ctx, P, [(x - 9 * s, y - 6 * s), (x + 9 * s, y - 6 * s), (x, y - 12 * s)], (0.55, 0.25, 0.18), True, 1.0)


def _bamboo(ctx, P, x, y, hgt):
    """Bụi tre: 5 cây, mỗi cây có đốt sáng."""
    for s in range(5):
        sx = x + (s - 2) * 3.5
        lean = (s - 2) * 2.5
        top = (sx + lean, y - hgt * (0.8 + 0.2 * _h(s + x)))
        _line(ctx, P, (sx, y), top, 2.6, (0.30, 0.46, 0.22))
        for k in range(1, 4):
            t = k / 4
            _line(ctx, P, (sx + lean * t - 1.2, y + (top[1] - y) * t), (sx + lean * t + 1.2, y + (top[1] - y) * t),
                  1.0, (0.62, 0.72, 0.36), 0.8)
        _line(ctx, P, (top[0] - 4, top[1] + 4), (top[0] + 1, top[1] - 3), 1.8, (0.30, 0.46, 0.22), 0.8)


def _bridge(ctx, P):
    W, H = P["W"], P["H"]
    ppm, off = P["ppm"], P["off_mid"]
    dtop = DECK * H
    dth = 0.018 * H
    dbot = dtop + dth
    hull_top = dbot
    hull_bot = dbot + 0.045 * H
    # bóng cầu đổ xuống nước (theo hướng nắng)
    ctx.set_source_rgba(0.03, 0.05, 0.05, P["sha"] + 0.1)
    ctx.rectangle(-10 + P["sun_k"] * 0.07 * H, dbot, W + 20, 0.035 * H); ctx.fill()
    k0 = math.floor((-off) / ppm / 3.0) - 2
    k1 = k0 + int(W / ppm / 3.0) + 5
    for k in range(k0, k1):
        x = k * 3.0 * ppm + off
        hw = 1.2 * ppm
        hull = [(x - hw, hull_top), (x + hw, hull_top), (x + hw * 0.8, hull_bot), (x - hw * 0.8, hull_bot)]
        _poly(ctx, P, hull, (0.42, 0.28, 0.16), True, 1.5)
        # mặt sáng của phao (phía nắng) và đáy phao tối
        _poly(ctx, P, [(x - hw * 0.8, hull_top + 2), (x + hw * 0.8, hull_top + 2), (x + hw * 0.6, hull_top + 6),
                       (x - hw * 0.6, hull_top + 6)], (0.58, 0.40, 0.23))
        _poly(ctx, P, [(x - hw * 0.8, hull_bot - 4), (x + hw * 0.8, hull_bot - 4), (x + hw * 0.8, hull_bot),
                       (x - hw * 0.8, hull_bot)], (0.26, 0.17, 0.09))
        _line(ctx, P, (x - hw * 0.5, hull_top + 14), (x + hw * 0.5, hull_top + 14), 1.2, (0.25, 0.16, 0.08), 0.6)
    _poly(ctx, P, [(-10, dtop), (W + 10, dtop), (W + 10, dbot), (-10, dbot)], (0.62, 0.46, 0.27), True, 1.5)
    _poly(ctx, P, [(-10, dtop), (W + 10, dtop), (W + 10, dtop + 3), (-10, dtop + 3)], (0.84, 0.70, 0.48))
    j0 = math.floor((-off) / ppm) - 2
    for j in range(j0, j0 + int(W / ppm) + 5):
        x = j * ppm + off
        _line(ctx, P, (x, dtop + 3), (x, dbot), 1.0, (0.35, 0.24, 0.13), 0.8)
    rail_y = dtop - 0.06 * H
    for k in range(k0, k1):
        x = k * 2.0 * ppm + off
        _line(ctx, P, (x, dtop), (x, rail_y), 3.0, (0.42, 0.55, 0.25))
    _line(ctx, P, (-10, rail_y), (W + 10, rail_y), 4.0, (0.42, 0.55, 0.25))
    _line(ctx, P, (-10, rail_y + 0.025 * H), (W + 10, rail_y + 0.025 * H), 3.0, (0.36, 0.48, 0.2))


def _boat(ctx, P, x, y, s, c, cargo=False):
    """Thuyền nan đuôi nhọn; mặt sáng trên mui, bóng dẹt dưới đáy."""
    hull = [(x - 60 * s, y - 14 * s), (x + 60 * s, y - 14 * s), (x + 44 * s, y + 2 * s), (x - 46 * s, y + 2 * s)]
    _ellipse_shadow(ctx, P, x, y + 3 * s, 62 * s, 4 * s)
    _poly(ctx, P, hull, c, True, 1.5)
    _poly(ctx, P, [(x - 60 * s, y - 14 * s), (x + 60 * s, y - 14 * s), (x + 58 * s, y - 11 * s),
                   (x - 58 * s, y - 11 * s)], _sh(c, 1.35), False)
    _poly(ctx, P, [(x - 30 * s, y - 14 * s), (x + 30 * s, y - 14 * s), (x + 22 * s, y - 30 * s),
                   (x - 24 * s, y - 30 * s)], (0.80, 0.70, 0.50), True, 1.2)
    # mái chèo gác mạn
    _line(ctx, P, (x - 40 * s, y - 16 * s), (x + 36 * s, y - 40 * s), 2.0, (0.55, 0.38, 0.2))
    if cargo:   # giỏ tre và gánh rau
        _circ(ctx, P, x + 10 * s, y - 24 * s, 9 * s, (0.62, 0.52, 0.28), outline=True)
        _poly(ctx, P, [(x + 2 * s, y - 28 * s), (x + 18 * s, y - 28 * s), (x + 10 * s, y - 36 * s)],
              (0.30, 0.52, 0.22), True, 1.0)


def _stakes(ctx, P, rt, rb):
    """Cọc đăng và bẫy cá tre cắm trong sông."""
    W, ppm = P["W"], P["ppm"]
    for i in range(9):
        x = (0.06 + 0.11 * i) * W
        y = rt + (rb - rt) * (0.55 + 0.35 * _h(i * 2.9))
        _line(ctx, P, (x, y), (x + 2, y - 0.04 * P["H"]), 2.2, (0.32, 0.22, 0.12))
        _line(ctx, P, (x - 3, y - 0.02 * P["H"]), (x + 3, y - 0.02 * P["H"]), 1.0, (0.55, 0.40, 0.22), 0.8)


def _mid(ctx, P):
    W, H, t = P["W"], P["H"], P["t"]
    ppm, off = P["ppm"], P["off_mid"]
    fb = HOR * H
    rt, rb = RIV0 * H, RIV1 * H
    _poly(ctx, P, [(-10, fb), (W + 10, fb), (W + 10, rt + 4), (-10, rt + 4)], (0.30, 0.44, 0.24))
    kv = int(math.floor((-off) / ppm / 9.0))
    for k in range(kv - 1, kv + int(W / ppm / 9.0) + 3):
        x = k * 9.0 * ppm + off + _h(k) * 3 * ppm
        if _h(k + 0.5) > 0.35:
            _village(ctx, P, x, fb + 0.035 * H, 1.1)
    # bụi tre và cỏ bờ xa (bước thưa để giữ < 50 ms)
    kt = int(math.floor((-off) / ppm / 6.0))
    for k in range(kt - 1, kt + int(W / ppm / 6.0) + 3):
        x = k * 6.0 * ppm + off
        if _h(k * 1.3) > 0.45:
            _bamboo(ctx, P, x, fb + 0.04 * H, (0.09 + 0.04 * _h(k)) * H)
    kg = int(math.floor((-off) / ppm / 2.4))
    for k in range(kg - 1, kg + int(W / ppm / 2.4) + 3):
        x = k * 2.4 * ppm + off
        hgt = (0.04 + 0.025 * _h(k)) * H
        _line(ctx, P, (x, fb + 0.04 * H), (x + 2, fb + 0.04 * H - hgt), 2.4, (0.22, 0.42, 0.22))
    # nước sông
    g = cairo.LinearGradient(0, rt, 0, rb)
    g.add_color_stop_rgb(0, *_L(P, _mix((0.43, 0.56, 0.53), _hex(P["hor"]), 0.2)))
    g.add_color_stop_rgb(1, *_L(P, (0.25, 0.37, 0.35)))
    ctx.set_source(g); ctx.rectangle(-10, rt, W + 20, rb - rt + 2); ctx.fill()
    # bờ bùn phía gần lấp dải đen giữa sông và bờ cỏ gần
    _poly(ctx, P, [(-10, rb - 2), (W + 10, rb - 2), (W + 10, 0.92 * H), (-10, 0.92 * H)], (0.27, 0.36, 0.20))
    for k in range(int(W / ppm / 2.5) + 6):
        m = k * 2.5 + (off / ppm) % 2.5 - 2.5
        yy = rt + (rb - rt) * (0.1 + 0.85 * _h(k * 1.7))
        x = m * ppm + 3 * math.sin(t * 0.8 + k)
        _line(ctx, P, (x, yy), (x + 0.9 * ppm, yy), 1.2, (0.85, 0.92, 0.9), 0.35)
    if P["elev"] > 0 or P["moon"]:
        sxp = P["sx"] * W
        for i in range(10):
            yy = rt + (rb - rt) * (0.05 + i * 0.09)
            ww = (30 - 2 * i) * (1 + 0.3 * math.sin(t * 1.2 + i))
            _line(ctx, P, (sxp - ww, yy), (sxp + ww * 0.5, yy), 2.0, P["sunc"], 0.25 * (1 - i / 14))
    _stakes(ctx, P, rt, rb)
    _bridge(ctx, P)
    yb = 0.745 * H
    _boat(ctx, P, 0.14 * W + off * 0.4, yb, 1.0, (0.36, 0.24, 0.14), cargo=True)
    _boat(ctx, P, 0.72 * W + off * 0.4, yb + 0.01 * H, 0.8, (0.40, 0.27, 0.16))


# ---------------------------------------------------------------- lớp gần
def _tree(ctx, P, tx, tb, H):
    """Cây bên phải: thân có vân, tán ba tầng sáng/tối theo hướng nắng."""
    lit_left = P["sx"] < 0.5
    trunk_top = tb - 0.35 * H
    _ellipse_shadow(ctx, P, tx, tb, 0.09 * H, 0.012 * H)
    _poly(ctx, P, [(tx - 10, tb), (tx + 10, tb), (tx + 6, trunk_top), (tx - 6, trunk_top)], (0.36, 0.25, 0.15), True, 2)
    _poly(ctx, P, [(tx - 6, tb), (tx - 1, tb), (tx - 2, trunk_top), (tx - 6, trunk_top)], (0.48, 0.34, 0.2), False)
    _line(ctx, P, (tx + 2, tb - 0.1 * H), (tx + 3, trunk_top + 0.05 * H), 1.0, (0.22, 0.14, 0.08), 0.8)
    dx_l = -0.02 if lit_left else 0.02
    tiers = ((0, -0.42, 0.12), (-0.07, -0.36, 0.09), (0.08, -0.36, 0.09), (0.0, -0.30, 0.08))
    for dx, dy, r in tiers:
        _circ(ctx, P, tx + dx * H, tb + dy * H, r * H, (0.14, 0.30, 0.14), outline=True)
    for dx, dy, r in tiers:
        _circ(ctx, P, tx + (dx + dx_l) * H, tb + (dy - 0.01) * H, r * H * 0.82, (0.26, 0.48, 0.22))
    for dx, dy, r in ((-0.02, -0.46, 0.05), (0.04, -0.40, 0.04), (-0.08, -0.40, 0.03)):
        _circ(ctx, P, tx + (dx + dx_l) * H, tb + dy * H, r * H, (0.40, 0.62, 0.30), a=0.9)


def _near(ctx, P):
    W, H, t = P["W"], P["H"], P["t"]
    ground = 0.86 * H
    pts = [(-10, ground + 0.02 * H)]
    x = -10.0
    while x <= W + 10:
        pts.append((x, ground + 0.012 * H * math.sin(x * 0.02) + 0.01 * H))
        x += 40
    pts += [(W + 10, H + 10), (-10, H + 10)]
    _poly(ctx, P, pts, (0.36, 0.50, 0.22), True, 1.8)
    _poly(ctx, P, [(-10, 0.93 * H), (W + 10, 0.93 * H), (W + 10, H + 10), (-10, H + 10)], (0.70, 0.60, 0.40))
    for side in (0, 1):
        for i in range(36):
            r = _h(i + 100 * side)
            bx = (0.02 + 0.13 * r) * W if side == 0 else (0.98 - 0.13 * r) * W
            by = ground + 0.03 * H + 0.1 * H * _h(i * 3.3 + side)
            hgt = (0.05 + 0.10 * _h(i * 7.1 + side)) * H
            sway = 6 * math.sin(t * 1.6 + i * 0.7 + side)
            _line(ctx, P, (bx, by), (bx + sway, by - hgt), 4 + 2 * _h(i), (0.30, 0.45, 0.18))
    for side in (0, 1):
        for i in range(6):
            bx = (0.04 + 0.09 * _h(i * 5.5 + side * 9)) * W if side == 0 else (0.91 + 0.08 * _h(i * 5.5 + side * 9)) * W
            base = ground + 0.10 * H + 0.04 * H * _h(i + side)
            hgt = (0.28 + 0.1 * _h(i * 2.2)) * H
            tip = (bx + 6 * math.sin(t * 1.3 + i), base - hgt)
            _shadow(ctx, P, [(bx, base), tip], base)
            _line(ctx, P, (bx, base), tip, 3.0, (0.46, 0.56, 0.26))
            _line(ctx, P, (tip[0], tip[1] + 0.03 * H), (tip[0], tip[1] - 0.02 * H), 9, (0.48, 0.32, 0.16))
    _tree(ctx, P, 0.96 * W, 0.99 * H, H)
    # đá cuội rải, có bóng dẹt
    for i in range(7):
        cx = (0.2 + 0.6 * _h(i * 11.3)) * W
        if 0.3 * W < cx < 0.7 * W:
            continue
        cy = H * (0.95 + 0.03 * _h(i))
        _ellipse_shadow(ctx, P, cx, cy, 0.009 * H, 0.003 * H)
        _circ(ctx, P, cx, cy, 0.008 * H, (0.55, 0.50, 0.44), outline=True)


# ---------------------------------------------------------------- API
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC73. layer: sky | far | mid | near | all. Mục tiêu < 50 ms mỗi lần."""
    P = _params(W, H, t, cam_x, tod)
    layers = ("sky", "far", "mid", "near") if layer == "all" else (layer,)
    ctx.save()
    if "sky" in layers:
        _sky(ctx, P)
    if "far" in layers:
        _far(ctx, P)
    if "mid" in layers:
        _mid(ctx, P)
    if "near" in layers:
        _near(ctx, P)
    ctx.restore()
