# -*- coding: utf-8 -*-
"""BC34 - Bình Lệ Nguyên (rev3): đồng lúa, đồi xa, làng tre, đống rơm, trâu.
Pycairo, lối cắt giấy: mảng màu phẳng, một nguồn sáng theo giờ, bóng đổ và mặt khuất.
Chỉ dùng math, random.Random(seed) cố định và cairo. Không đọc file, không mạng."""
import math
import random
import cairo

META = {"id": "BC34", "ten": "Bình Lệ Nguyên", "layers": ["sky", "far", "mid", "near"]}

TAU = math.tau
PX_PER_M = 12.0
PARA = {"sky": 0.01, "far": 0.05, "mid": 0.25, "near": 1.0}
HOR = 0.56
FLOOR = 0.90


def _hx(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


PAL = {k: _hx(v) for k, v in {
    "hill": "#7F9A8C", "paddy": "#8DAA6E", "paddy2": "#A3BE7E", "water": "#B5CFD6",
    "dike": "#6E5234", "tree": "#3E5B3A", "tree2": "#5C7F4A", "tree_d": "#24361F",
    "bamboo": "#6E8F3A", "bamboo_d": "#44612A", "straw": "#B89A5A", "straw2": "#D8BC74",
    "wall": "#E8DCC0", "wall_d": "#B9A98A", "roof": "#5A4636", "grass": "#4F6B34",
    "river": "#8FB2BE", "shadow": "#1A1410", "dark": "#2A2118", "buffalo": "#3A3530",
    "fence": "#7A5C3A", "rice": "#6F9A4A", "stone": "#9A9080", "door": "#2E2219",
}.items()}

_TOD = {
    "dawn":    dict(top="#3D4F73", bot="#F2A56B", sun="#FFD08A", light="#FFC9A0", elev=7, ph=0.00, amb=0.62, sh=0.30),
    "morning": dict(top="#7FB6D9", bot="#E9F3E4", sun="#FFF1C4", light="#FFF4DC", elev=28, ph=0.25, amb=0.92, sh=0.38),
    "noon":    dict(top="#5FA8E0", bot="#CFE9F5", sun="#FFFBEA", light="#FFFFFF", elev=72, ph=0.50, amb=1.00, sh=0.46),
    "dusk":    dict(top="#4B3F6B", bot="#F08A4B", sun="#FFB366", light="#FFB58A", elev=8, ph=1.00, amb=0.60, sh=0.30),
    "night":   dict(top="#0F1A33", bot="#2B3A5C", sun="#DDE6FF", light="#8FA6D6", elev=35, ph=0.70, amb=0.36, sh=0.14),
}

_R = random.Random(3401)
_CLOUDS = [(_R.random(), 0.10 + 0.22 * _R.random(), 0.035 + 0.04 * _R.random()) for _ in range(6)]
_STARS = [(_R.random(), 0.02 + 0.45 * _R.random(), 0.6 + 1.2 * _R.random()) for _ in range(40)]
_FAR_TREES = [(_R.random(), 0.010 + 0.014 * _R.random()) for _ in range(40)]
_VILLAGES = [(0.08 + 0.84 * _R.random(), _R.random()) for _ in range(3)]
_MID_BAMBOO = [(_R.random(), _R.random(), 0.7 + 0.6 * _R.random(), 3 + _R.randrange(3), _R.random() * TAU)
               for _ in range(7)]
_PROPS = [(_R.random(), 0.3 + 0.6 * _R.random(), k) for k in
          ("stack", "buffalo", "fence", "stack", "buffalo", "fence")]
_NEAR = [(_R.random(), _R.random() < 0.5, 0.45 + 0.3 * _R.random(), _R.random()) for _ in range(6)]
_TUFTS = [(_R.random(), 0.92 + 0.08 * _R.random(), 0.6 + 0.8 * _R.random()) for _ in range(34)]
_RICE = [(_R.random(), _R.random()) for _ in range(90)]
_HARM = ((1, 0.50, 0.0), (2, 0.30, 1.3), (3, 0.20, 0.4), (5, 0.12, 2.1))
_HAMP = sum(a for _, a, _ in _HARM)


# ---------------------------------------------------------------- tiện ích
def _clamp(v, lo=0.0, hi=1.0):
    return lo if v < lo else hi if v > hi else v


def _sstep(e0, e1, x):
    t = _clamp((x - e0) / (e1 - e0))
    return t * t * (3 - 2 * t)


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _poly(ctx, pts, rgb, a=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _c(ctx, rgb, a)
    ctx.fill()


def _ell(ctx, x, y, rx, ry, rgb, a=1.0, rot=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    ctx.fill()


def _line(ctx, p, q, w, rgb, a=1.0):
    ctx.set_line_width(w)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    _c(ctx, rgb, a)
    ctx.move_to(*p)
    ctx.line_to(*q)
    ctx.stroke()


def _wraps(xs, W, m=120):
    return [x for x in (xs, xs - W) if -m <= x <= W + m]


def _env(tod, W, H):
    d = _TOD.get(tod, _TOD["morning"])
    elev = math.radians(d["elev"])
    yh = HOR * H
    sun_x = W * (0.08 + 0.84 * d["ph"])
    sun_y = yh - 0.8 * yh * math.sin(elev)
    dirk = _clamp((sun_x - W / 2) / (W / 2), -1, 1)
    light = _hx(d["light"])
    amb = d["amb"]
    tint = tuple(light[i] * (0.6 + 0.4 * amb) for i in range(3))
    return dict(top=_hx(d["top"]), bot=_hx(d["bot"]), sun=_hx(d["sun"]), tint=tint, amb=amb,
                sun_x=sun_x, sun_y=sun_y, dirk=dirk, L=min(2.5, 1.0 / math.tan(elev)),
                sh=d["sh"], night=(tod == "night"), yh=yh, tod=tod)


def _lit(env, rgb):
    t = env["tint"]
    return tuple(min(1.0, rgb[i] * t[i]) for i in range(3))


def _shade(env, rgb):
    """Mặt khuất: tối hơn, ngả lạnh nhẹ theo ánh sáng bầu trời."""
    s = _lit(env, rgb)
    k = 0.66 + 0.08 * env["amb"]
    return _mix(tuple(v * k for v in s), (0.25, 0.30, 0.38), 0.08)


def _rim(env, rgb):
    """Mảng sáng phía đối diện mặt khuất (đón nắng)."""
    return _mix(_lit(env, rgb), (1, 0.95, 0.8), 0.22)


def _haze(env, rgb, a):
    """Pha về màu trời thay cho alpha: không ghost khi chồng lớp."""
    return _mix(rgb, env["bot"], 1.0 - a)


def _cast(ctx, env, x, y, h, w, a=1.0):
    dx = -env["dirk"] * h * env["L"] * 0.5
    dy = 0.16 * abs(dx) + 3
    pts = [(x - w / 2, y), (x + w / 2, y), (x + w / 2 + dx, y + dy), (x - w / 2 + dx, y + dy)]
    _poly(ctx, pts, PAL["shadow"], a * env["sh"])


# ---------------------------------------------------------------- bầu trời
def _draw_sky(ctx, W, H, t, off, env):
    g = cairo.LinearGradient(0, 0, 0, env["yh"])
    g.set_extend(cairo.EXTEND_PAD)
    g.add_color_stop_rgb(0, *env["top"])
    g.add_color_stop_rgb(1, *env["bot"])
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()
    if env["night"]:
        for u, v, r in _STARS:
            x = (u * W + off * 0.2) % W
            a = 0.45 + 0.4 * math.sin(TAU * (t * 0.25 + u))
            _ell(ctx, x, v * H, r, r, (0.95, 0.95, 1.0), a)
    sx, sy = env["sun_x"], env["sun_y"]
    if sy < env["yh"]:
        rad = 0.035 * H
        gl = rad * 6
        glow = cairo.RadialGradient(sx, sy, 0, sx, sy, gl)
        gc = env["sun"]
        glow.add_color_stop_rgba(0, gc[0], gc[1], gc[2], 0.55)
        glow.add_color_stop_rgba(1, gc[0], gc[1], gc[2], 0.0)
        ctx.set_source(glow)
        ctx.rectangle(sx - gl, sy - gl, 2 * gl, 2 * gl)
        ctx.fill()
        _ell(ctx, sx, sy, rad, rad, env["sun"], 0.95)
    cloud = _mix(env["bot"], (1, 1, 1), 0.55) if not env["night"] else (0.25, 0.3, 0.42)
    for u, v, s in _CLOUDS:
        base_x = (u * W - off - t * 6) % W
        for xs in _wraps(base_x, W, 2 * s * H * 1.5):
            cy, r = v * H, s * H
            _ell(ctx, xs, cy, r * 1.4, r * 0.45, cloud, 0.85)
            _ell(ctx, xs + r * 0.6, cy - r * 0.25, r * 0.9, r * 0.6, cloud, 0.9)
            _ell(ctx, xs - r * 0.5, cy - r * 0.15, r * 0.7, r * 0.45, cloud, 0.9)


# ---------------------------------------------------------------- lớp xa (đồi)
def _ridge(u):
    v = 0.0
    for k, a, ph in _HARM:
        v += a * math.sin(TAU * k * u + ph)
    return _clamp(0.5 + 0.5 * v / _HAMP)


def _hill_pts(W, off, base, amp, shift):
    pts = []
    for x in range(0, W + 13, 16):
        u = ((x + off) % W) / W
        pts.append((x, base - amp * _ridge((u + shift) % 1.0)))
    return pts


def _draw_far(ctx, W, H, t, off, env):
    yh = env["yh"]
    haze = env["bot"]
    back = _mix(_lit(env, PAL["hill"]), haze, 0.5)
    front = _mix(_lit(env, PAL["hill"]), haze, 0.25)
    pb = _hill_pts(W, off, yh - 0.02 * H, 0.12 * H, 0.37)
    _poly(ctx, pb + [(W + 12, H), (0, H)], back)
    tree_c = _mix(back, _lit(env, PAL["tree"]), 0.5)
    for u, r in _FAR_TREES:
        xs0 = (u * W - off) % W
        y = yh - 0.02 * H - 0.12 * H * _ridge((u + 0.37) % 1.0) + 0.01 * H
        rr = r * H
        for xs in _wraps(xs0, W, rr * 2):
            _ell(ctx, xs, y, rr * 1.2, rr, tree_c)
    pf = _hill_pts(W, off, yh + 0.02 * H, 0.05 * H, 0.0)
    _poly(ctx, pf + [(W + 12, H), (0, H)], front)


# ---------------------------------------------------------------- vật thể lớp giữa
def _house(ctx, env, x, y, sc):
    w, h = 50 * sc, 30 * sc
    _cast(ctx, env, x, y, h, w * 1.1)
    sun_right = env["dirk"] >= 0
    wall = _lit(env, PAL["wall"])
    # bệ đá
    _poly(ctx, [(x - w / 2 - 3 * sc, y), (x + w / 2 + 3 * sc, y), (x + w / 2 + 3 * sc, y - 4 * sc),
                (x - w / 2 - 3 * sc, y - 4 * sc)], _lit(env, PAL["stone"]))
    _poly(ctx, [(x - w / 2, y - 4 * sc), (x + w / 2, y - 4 * sc), (x + w / 2, y - h), (x - w / 2, y - h)], wall)
    # mặt khuất và dải sáng đón nắng
    x0, x1 = (x - w / 2, x - w * 0.12) if sun_right else (x + w * 0.12, x + w / 2)
    _poly(ctx, [(x0, y - 4 * sc), (x1, y - 4 * sc), (x1, y - h), (x0, y - h)], _shade(env, PAL["wall"]), 0.85)
    rx = x + w * 0.2 if sun_right else x - w * 0.3
    _line(ctx, (rx, y - 5 * sc), (rx, y - h + 2), 1.6 * sc, _rim(env, PAL["wall"]), 0.5)
    # mái rơm: hai mái dốc, nóc sẫm, hiên nhô ra
    roof = _lit(env, PAL["straw"])
    rf = _shade(env, PAL["straw"])
    top = y - h - 20 * sc
    _poly(ctx, [(x - w / 2 - 10 * sc, y - h + 3), (x, top), (x + w / 2 + 10 * sc, y - h + 3),
                (x + w / 2 - 6 * sc, y - h + 4), (x, top + 5 * sc), (x - w / 2 + 6 * sc, y - h + 4)], roof)
    _poly(ctx, [(x, top), (x + w / 2 + 10 * sc, y - h + 3), (x + w / 2 - 6 * sc, y - h + 4), (x, top + 5 * sc)], rf, 0.7)
    _line(ctx, (x - w / 2 - 9 * sc, y - h + 1), (x + w / 2 + 9 * sc, y - h + 1), 1.6 * sc, _lit(env, PAL["roof"]))
    for i in range(1, 4):
        yy = top + (y - h - top) * i / 4
        _line(ctx, (x - w / 2 + 3 * sc, yy), (x + w / 2 - 3 * sc, yy), 0.8 * sc, _lit(env, PAL["straw2"]), 0.7)
    # cửa, cửa sổ
    _poly(ctx, [(x - 5 * sc, y - 4 * sc), (x + 5 * sc, y - 4 * sc), (x + 5 * sc, y - 17 * sc), (x - 5 * sc, y - 17 * sc)],
          _lit(env, PAL["door"]))
    _poly(ctx, [(x + w * 0.22, y - 16 * sc), (x + w * 0.36, y - 16 * sc), (x + w * 0.36, y - 22 * sc),
                (x + w * 0.22, y - 22 * sc)], _lit(env, PAL["door"]))


def _stack(ctx, env, x, y, sc):
    w, h = 42 * sc, 34 * sc
    _cast(ctx, env, x, y, h, w * 1.1)
    lit = _lit(env, PAL["straw2"])
    dk = _shade(env, PAL["straw"])
    _poly(ctx, [(x - w / 2, y), (x - w / 2 + 2 * sc, y - h * 0.7), (x, y - h), (x + w / 2, y - h * 0.7), (x + w / 2, y)], lit)
    _ell(ctx, x - w * 0.2, y - h * 0.5, w * 0.22, h * 0.25, _rim(env, PAL["straw2"]), 0.6)
    _poly(ctx, [(x, y - h), (x + w / 2, y - h * 0.7), (x + w / 2, y), (x + w * 0.1, y)], dk, 0.85)
    for i in range(1, 4):
        yy = y - h * i / 4
        _line(ctx, (x - w * 0.4 * (1 - i / 4), yy), (x + w * 0.35 * (1 - i / 4), yy), 1, dk, 0.6)


def _buffalo(ctx, env, x, y, sc):
    col = _lit(env, PAL["buffalo"])
    dk = _shade(env, PAL["buffalo"])
    _cast(ctx, env, x, y, 20 * sc, 62 * sc)
    for lx in (-14, -4, 8, 16):
        _line(ctx, (x + lx * sc, y - 8 * sc), (x + lx * sc, y), 3 * sc, dk)
    _ell(ctx, x, y - 22 * sc, 28 * sc, 14 * sc, col)
    _ell(ctx, x - 6 * sc, y - 20 * sc, 16 * sc, 8 * sc, _rim(env, PAL["buffalo"]), 0.35)
    _ell(ctx, x + 30 * sc, y - 28 * sc, 10 * sc, 9 * sc, col)
    _line(ctx, (x + 32 * sc, y - 35 * sc), (x + 38 * sc, y - 42 * sc), 2.2 * sc, _lit(env, (0.9, 0.88, 0.8)))
    _line(ctx, (x + 26 * sc, y - 35 * sc), (x + 22 * sc, y - 41 * sc), 2.2 * sc, _lit(env, (0.9, 0.88, 0.8)))
    _line(ctx, (x - 26 * sc, y - 26 * sc), (x - 36 * sc, y - 18 * sc), 1.6 * sc, dk)


def _fence(ctx, env, x, y, sc):
    w = 70 * sc
    _cast(ctx, env, x, y, 16 * sc, w)
    col = _lit(env, PAL["fence"])
    _line(ctx, (x - w / 2, y - 14 * sc), (x + w / 2, y - 14 * sc), 2 * sc, col)
    _line(ctx, (x - w / 2, y - 6 * sc), (x + w / 2, y - 6 * sc), 2 * sc, col)
    for i in range(int(w / (6 * sc)) + 1):
        xx = x - w / 2 + i * 6 * sc
        _line(ctx, (xx, y), (xx, y - 18 * sc), 2 * sc, _shade(env, PAL["fence"]))


def _banyan(ctx, env, x, y, h, r, t, sway_ph=0.0, a=1.0):
    """a < 1 được pha về màu trời (haze), không dùng alpha chồng."""
    tr = _haze(env, _lit(env, PAL["dark"]), a)
    sway = math.sin(TAU * t * 0.3 + sway_ph) * r * 0.04
    _cast(ctx, env, x, y, h * 0.6, r * 1.5, a)
    _line(ctx, (x, y), (x + sway, y - h * 0.5), max(3, h * 0.07), tr)
    cx, cy = x + sway, y - h * 0.62
    dk = _haze(env, _shade(env, PAL["tree"]), a)
    md = _haze(env, _lit(env, PAL["tree"]), a)
    lt = _haze(env, _lit(env, PAL["tree2"]), a)
    _ell(ctx, cx, cy, r, r * 0.72, dk)
    _ell(ctx, cx + env["dirk"] * r * 0.22, cy - r * 0.15, r * 0.78, r * 0.56, md)
    _ell(ctx, cx + env["dirk"] * r * 0.45, cy - r * 0.35, r * 0.35, r * 0.25, lt)
    _ell(ctx, cx + env["dirk"] * r * 0.6, cy - r * 0.5, r * 0.18, r * 0.12, _rim(env, PAL["tree2"]), 0.6 * a)


def _bamboo(ctx, env, x, y, h, n, ph, t, sc=1.0, a=1.0):
    col = _haze(env, _lit(env, PAL["bamboo"]), a)
    d = _haze(env, _lit(env, PAL["bamboo_d"]), a)
    _cast(ctx, env, x, y, h * 0.8, 10 * sc * n, a)
    for i in range(n):
        sx = x + (i - n / 2) * 7 * sc
        hi = h * (0.75 + 0.25 * math.sin(i * 1.7 + ph))
        top = (sx + math.sin(TAU * t * 0.25 + ph + i) * h * 0.03, y - hi)
        _line(ctx, (sx, y), top, 3 * sc, col)
        for k in range(3):
            yy = top[1] + k * hi * 0.08 + hi * 0.1
            for sgn in (-1, 1):
                _ell(ctx, sx + sgn * 6 * sc, yy, 8 * sc, 2.5 * sc, d, rot=sgn * 0.5)


def _village(ctx, env, x, y0, depth, t):
    sc = 0.6 + 0.7 * depth
    for ox in (-70, -25, 25, 72):
        _house(ctx, env, x + ox * sc, y0 + (ox % 3) * 3 * sc, sc)
    _banyan(ctx, env, x + 10 * sc, y0 + 4, 150 * sc, 52 * sc, t, depth * TAU)


def _draw_mid(ctx, W, H, t, off, env):
    yh = env["yh"]
    yf = FLOOR * H
    _poly(ctx, [(0, yh), (W, yh), (W, H), (0, H)], _lit(env, PAL["paddy"]))
    N = 10
    s = H / 600.0
    for i in range(N):
        y0 = yh + (yf - yh) * (i / N) ** 1.5
        y1 = yh + (yf - yh) * ((i + 1) / N) ** 1.5
        if i % 2:
            col = _mix(_lit(env, PAL["water"]), env["bot"], 0.35)
        else:
            col = _lit(env, PAL["paddy2"] if i % 4 == 0 else PAL["paddy"])
        _poly(ctx, [(0, y0), (W, y0), (W, y1), (0, y1)], col)
        if i % 2 == 0:
            # hàng lúa: vạch ngắn, nhỏ dần về xa
            step = max(10.0, 26 * (y1 - y0) / s)
            for u, v in _RICE:
                xx = (u * W - off * 0.25) % W
                yy = y0 + (y1 - y0) * (0.2 + 0.7 * v)
                _line(ctx, (xx, yy), (xx, yy - 3 * s - 2), max(1.0, s * 1.2), _lit(env, PAL["rice"]), 0.55)
                if step < 0:
                    break
        _line(ctx, (0, y1), (W, y1), max(1.2, s * 2.2), _lit(env, PAL["dike"]), 0.85)
    rv = yh + 0.11 * H
    top, bot = [], []
    for x in range(0, W + 17, 32):
        u = ((x + off) % W) / W
        y = rv + s * 10 * math.sin(TAU * u + 0.6)
        top.append((x, y - 6 * s)); bot.append((x, y + 6 * s))
    _poly(ctx, top + bot[::-1], _mix(PAL["river"], env["bot"], 0.4) if not env["night"] else (0.2, 0.25, 0.4), 0.9)
    bank = []
    for x in range(0, W + 17, 32):
        u = ((x + off * 0.5) % W) / W
        bank.append((x, yf - 0.05 * H + s * 14 * math.sin(TAU * u * 1.3)))
    _poly(ctx, bank + [(W, H), (0, H)], _lit(env, PAL["dike"]), 0.55)
    for u, depth in _VILLAGES:
        xs0 = (u * W - off) % W
        y0 = yh + 0.06 * H + depth * 0.18 * H
        for xx in _wraps(xs0, W, 200):
            _village(ctx, env, xx, y0, depth, t)
    for u, depth, k in _PROPS:
        xs0 = (u * W - off) % W
        y0 = yh + 0.12 * H + depth * 0.22 * H
        for xx in _wraps(xs0, W, 80):
            if k == "stack":
                _stack(ctx, env, xx, y0, 0.6 + 0.7 * depth)
            elif k == "buffalo":
                _buffalo(ctx, env, xx, y0, 0.6 + 0.6 * depth)
            else:
                _fence(ctx, env, xx, y0, 0.6 + 0.6 * depth)
    for u, depth, hh, n, ph in _MID_BAMBOO:
        xs0 = (u * W - off) % W
        y0 = yh + 0.05 * H + depth * 0.2 * H
        for xx in _wraps(xs0, W, 60):
            _bamboo(ctx, env, xx, y0, 90 * hh * (0.6 + 0.6 * depth), n, ph, t, 0.6 + 0.6 * depth)


# ---------------------------------------------------------------- lớp gần (mép khung)
def _draw_near(ctx, W, H, t, off, env):
    grass = _lit(env, PAL["grass"])
    for u, v, h in _TUFTS:
        xs0 = (u * W - off) % W
        y = v * H
        for xx in _wraps(xs0, W, 20):
            sway = math.sin(TAU * t * 0.5 + u * 20) * 4 * h
            for k in (-1, 0, 1):
                _line(ctx, (xx + k * 4, y), (xx + k * 4 + sway + k * 3, y - 18 * h), 2.2, grass)
    for u, is_tree, sz, ph in _NEAR:
        xs0 = (u * W - off) % W
        d = min(xs0, W - xs0) / W
        a = 1.0 - _sstep(0.14, 0.26, d)
        if a <= 0.01:
            continue
        base_y = 0.95 * H
        for xx in _wraps(xs0, W, 200):
            if is_tree:
                _banyan(ctx, env, xx, base_y, 0.55 * H * sz + 120, 0.10 * H * (0.8 + sz * 0.4), t, ph * TAU, a)
            else:
                _bamboo(ctx, env, xx, base_y, 0.5 * H * sz + 150, 6, ph * TAU, t, 1.3, a)


# ---------------------------------------------------------------- điểm vào
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC34. Không xóa nền: lớp đầu tiên tự phủ bầu trời.
    layer: sky | far | mid | near | all. cam_x tính bằng mét: far dịch 5%, mid 25%, near 100%."""
    env = _env(tod, W, H)
    names = ("sky", "far", "mid", "near") if layer == "all" else (layer,)
    for name in names:
        if name not in PARA:
            continue
        off = cam_x * PX_PER_M * PARA[name]
        if name == "sky":
            _draw_sky(ctx, W, H, t, off, env)
        elif name == "far":
            _draw_far(ctx, W, H, t, off, env)
        elif name == "mid":
            _draw_mid(ctx, W, H, t, off, env)
        else:
            _draw_near(ctx, W, H, t, off, env)
