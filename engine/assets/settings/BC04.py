# -*- coding: utf-8 -*-
"""BC04 · Làng Mê Linh (preset village · P02 · buổi sáng).
Bối cảnh cắt giấy 2D vẽ bằng cairo: trời, đồi-ruộng (far), nhà sàn-cây đa-tre (mid),
đạo cụ và cây viền mép (near). Thị sai: far 5%, mid 25%, near 100% theo cam_x (m).
Chỉ dùng math, random.Random(seed) cố định và cairo."""
import math
import random
import cairo

META = {"id": "BC04", "ten": "Làng Mê Linh", "layers": ["sky", "far", "mid", "near"]}

OUTLINE = (0.10, 0.07, 0.05)
PX_PER_M = 40.0
PARALLAX = {"sky": 0.02, "far": 0.05, "mid": 0.25, "near": 1.0}
GROUND = 0.84
P_HILL, P_MID, P_NEAR = 1200.0, 960.0, 1400.0
_SEED = 20240604

TOD = {
    "dawn":    dict(top="#8FA6C8", bot="#F2B38A", sun="#FFD3A0", sx=0.06, sy=0.80, shadow=0.55, haze=0.28, amb=0.82, moon=False),
    "morning": dict(top="#7FB8E0", bot="#CFE8F2", sun="#FFF1C4", sx=0.22, sy=0.30, shadow=0.40, haze=0.12, amb=1.00, moon=False),
    "noon":    dict(top="#4E9BD6", bot="#BFE3F2", sun="#FFFBEA", sx=0.50, sy=0.06, shadow=0.12, haze=0.08, amb=1.05, moon=False),
    "dusk":    dict(top="#4A4E7A", bot="#F08A4B", sun="#FFB060", sx=0.92, sy=0.72, shadow=0.60, haze=0.30, amb=0.70, moon=False),
    "night":   dict(top="#0E1630", bot="#2A3558", sun="#DDE6FF", sx=0.78, sy=0.20, shadow=0.25, haze=0.35, amb=0.40, moon=True),
}

_rng = random.Random(_SEED)
CLOUDS = [(_rng.random(), 0.10 + 0.25 * _rng.random(), 0.7 + 0.6 * _rng.random()) for _ in range(6)]
CLOUD_PARTS = [(-50, 4, 30, 16), (-10, -6, 38, 22), (30, 2, 34, 18), (64, 8, 24, 12)]

# Tán đa phân lớp: (dx, dy, bán kính, sắc độ 0 tối – 1 sáng)
BANYAN_CANOPY = [(-98, -150, 40, 0.0), (100, -150, 42, 0.0), (-30, -160, 50, 0.3),
                 (40, -160, 52, 0.3), (-70, -200, 60, 0.6), (70, -196, 60, 0.6), (0, -234, 78, 1.0)]


# ---------------------------------------------------------------- tiện ích
def _hx(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _sh(c, k):
    return tuple(min(1.0, v * k) for v in c)


def _env(W, H, tod):
    T = TOD.get(tod, TOD["morning"])
    return {"W": W, "H": H, "S": H / 720.0, "T": T,
            "lx": (T["sx"] - 0.5) * 2.0,
            "amb": T["amb"],
            "tint": (0.66, 0.76, 1.0) if T["moon"] else (1.0, 1.0, 1.0),
            "night": T["amb"] < 0.85}


def _L(e, c):
    k, tr = e["amb"], e["tint"]
    return tuple(min(1.0, c[i] * k * tr[i]) for i in range(3))


def _ox(e, cam_x, layer):
    return -cam_x * PX_PER_M * PARALLAX[layer]


def _poly(ctx, pts, c, lw=1.6, outline=True):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgb(*c)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        ctx.set_source_rgb(*OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _line(ctx, p, q, w, c, outline=False):
    ctx.set_line_cap(1)
    if outline:
        ctx.set_line_width(w + 2.5)
        ctx.set_source_rgb(*OUTLINE)
        ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()
    ctx.set_line_width(w)
    ctx.set_source_rgb(*c)
    ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()


def _oval(ctx, x, y, rx, ry, c, lw=1.6, outline=True, a=1.0):
    ctx.save()
    ctx.translate(x, y); ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, math.tau)
    ctx.restore()
    if outline:
        ctx.set_source_rgba(*c, a); ctx.fill_preserve()
        ctx.set_line_width(lw); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    else:
        ctx.set_source_rgba(*c, a); ctx.fill()


def _shadow(ctx, e, x, gy, w, h, a=0.28):
    """Bóng đổ trên đất: đổ ra phía ngược nguồn sáng, dài theo chiều cao vật."""
    sdx = -e["lx"] * h * e["T"]["shadow"]
    alpha = a * (0.5 if e["night"] else 1.0)
    pts = [(x - w / 2, gy), (x + w / 2, gy), (x + w / 2 + sdx, gy + 4), (x - w / 2 + sdx, gy + 4)]
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgba(OUTLINE[0], OUTLINE[1], OUTLINE[2], alpha)
    ctx.fill()


# ---------------------------------------------------------------- trời
def _sky(ctx, e, t, cam_x):
    W, H, S, T = e["W"], e["H"], e["S"], e["T"]
    g = cairo.LinearGradient(0, 0, 0, H * 0.8)
    g.add_color_stop_rgb(0, *_hx(T["top"]))
    g.add_color_stop_rgb(1, *_hx(T["bot"]))
    ctx.set_source(g); ctx.rectangle(0, 0, W, H); ctx.fill()

    sx, sy = T["sx"] * W, T["sy"] * H
    sun = _hx(T["sun"])
    for r, a in ((110 * S, 0.10), (50 * S, 0.20)):
        ctx.set_source_rgba(sun[0], sun[1], sun[2], a)
        ctx.arc(sx, sy, r, 0, math.tau); ctx.fill()
    if T["moon"]:
        ctx.set_source_rgb(*sun); ctx.arc(sx, sy, 22 * S, 0, math.tau); ctx.fill()
        ctx.set_source_rgb(*_hx(T["top"])); ctx.arc(sx + 9 * S, sy - 5 * S, 19 * S, 0, math.tau); ctx.fill()
    else:
        _oval(ctx, sx, sy, 24 * S, 24 * S, sun, lw=1.2)

    ox = _ox(e, cam_x, "sky")
    if not e["night"]:
        for u, y, sc in CLOUDS:
            cx = ((u * W * 1.6 + ox + t * 12) % (W * 1.6)) - W * 0.3
            for dx, dy, rx, ry in CLOUD_PARTS:
                _oval(ctx, cx + dx * sc * S, y * H + dy * S, rx * sc * S, ry * sc * S,
                      _L(e, (0.97, 0.97, 0.98)), lw=1.4)
        for i in range(3):
            bx = (W * (0.36 + 0.12 * i) + t * 20 + i * 30) % W
            by = H * (0.18 + 0.03 * i)
            _line(ctx, (bx - 7 * S, by), (bx, by + 3 * S), 2 * S, OUTLINE)
            _line(ctx, (bx, by + 3 * S), (bx + 7 * S, by), 2 * S, OUTLINE)


# ---------------------------------------------------------------- xa: đồi, ruộng
def _ridge(wx, base, amp):
    w = math.tau * wx / P_HILL
    return base - amp * (0.55 * math.sin(w) + 0.3 * math.sin(3 * w + 1.1) + 0.15 * math.sin(5 * w + 0.4))


def _far(ctx, e, t, cam_x):
    W, H, S, T = e["W"], e["H"], e["S"], e["T"]
    ox = _ox(e, cam_x, "far")
    sky_b = _hx(T["bot"])
    xs = range(-40, int(W) + 41, 36)

    def band(base, amp, col):
        pts = [(sx, _ridge(sx - ox, base * H, amp * H)) for sx in xs]
        _poly(ctx, pts + [(W + 40, H), (-40, H)], col, lw=1.8)

    band(0.54, 0.06, _L(e, _mix(_hx("#7C9A86"), sky_b, T["haze"])))
    band(0.62, 0.05, _L(e, _hx("#4F7A4A")))

    for i in range(-1, int(W / 110) + 2):
        sx = i * 110 + (ox % 110)
        y = _ridge(sx - ox, 0.62 * H, 0.05 * H)
        _oval(ctx, sx, y - 8 * S, (12 + 3 * abs(math.sin(i * 2.3))) * S, 11 * S,
              _L(e, (0.25, 0.42, 0.28)), lw=1.2)

    y0, y1, n = 0.66 * H, GROUND * H, 6
    water = _L(e, _mix(sky_b, _hx(T["top"]), 0.4))
    rice = _L(e, _hx("#7DA64A"))
    for k in range(n):
        ya = y0 + (y1 - y0) * ((k / n) ** 1.6)
        yb = y0 + (y1 - y0) * (((k + 1) / n) ** 1.6)
        is_water = (k % 2 == 0)
        _poly(ctx, [(-20, ya), (W + 20, ya), (W + 20, yb), (-20, yb)], water if is_water else rice, lw=1.2)
        _line(ctx, (-20, ya), (W + 20, ya), 2.0, OUTLINE)
        if is_water:
            for j in range(3):
                sx = ((j * 210 + ox + t * 15) % W)
                _line(ctx, (sx, (ya + yb) / 2), (sx + 40 * S, (ya + yb) / 2), 1.5, _sh(water, 1.2))


# ---------------------------------------------------------------- giữa: nhà sàn, cây đa, tre
MID_ITEMS = [("banyan", 470, 1.0), ("house", 150, 1.0), ("house", 700, 0.8),
             ("bamboo", 330, 1.0), ("bamboo", 880, 0.9)]


def _banyan(ctx, e, x, gy, t):
    S = e["S"]
    _shadow(ctx, e, x, gy, 170 * S, 230 * S, a=0.30)
    sway = math.sin(t * 1.3 + x * 0.01) * 3 * S
    trunk = _L(e, (0.42, 0.28, 0.16))
    _poly(ctx, [(x - 16 * S, gy), (x + 16 * S, gy), (x + 9 * S, gy - 120 * S), (x - 9 * S, gy - 120 * S)], trunk)
    for dx in (-44, -20, 14, 36):   # rễ phụ rủ từ cành xuống đất
        _line(ctx, (x + dx * S * 0.6, gy - 150 * S), (x + dx * S, gy - 4 * S), 3 * S, trunk, outline=True)
    lx = e["lx"]
    for dx, dy, r, tone in BANYAN_CANOPY:
        cx, cy = x + dx * S + sway, gy + dy * S
        c = _L(e, _mix((0.18, 0.34, 0.18), (0.42, 0.66, 0.32), tone))
        _oval(ctx, cx, cy, r * S, r * S * 0.82, c, lw=2.0)
        if tone > 0.2:
            _oval(ctx, cx - lx * 10 * S, cy - 8 * S, r * S * 0.55, r * S * 0.4,
                  _L(e, (0.50, 0.74, 0.38)), lw=0, outline=False, a=0.8)


def _bamboo(ctx, e, x, gy, t, sc=1.0, stems=5):
    S = e["S"] * sc
    green = _L(e, (0.36, 0.55, 0.24))
    dark = _L(e, (0.22, 0.36, 0.16))
    offs = ((-30, 280), (-12, 330), (0, 260), (14, 300), (30, 240))[:stems]
    for i, (dx, h) in enumerate(offs):
        top_x = x + dx * S + math.sin(t * 1.6 + i) * 8 * S
        top_y = gy - h * S
        _line(ctx, (x + dx * S, gy), (top_x, top_y), 9 * S, green, outline=True)
        for k in (2, 4):
            yk = gy - h * S * k / 5
            _line(ctx, (x + dx * S * (1 - k / 5) + top_x * (k / 5) - 4 * S, yk),
                  (x + dx * S * (1 - k / 5) + top_x * (k / 5) + 4 * S, yk), 2 * S, dark)
        for side in (-1, 1):
            _oval(ctx, top_x + side * 16 * S, top_y + 12 * S, 16 * S, 4 * S, dark, lw=1.2)


def _house(ctx, e, x, gy, sc, t):
    S = e["S"] * sc
    w = 210 * S
    fl = gy - 70 * S
    wall_h = 85 * S
    top = fl - wall_h
    ridge = 80 * S
    d = 34 * S
    s = -1 if e["lx"] > 0 else 1
    _shadow(ctx, e, x, gy, w * 1.1, ridge + wall_h + 70 * S)

    post = _L(e, (0.30, 0.20, 0.12))
    for px in (-w / 2 + 14 * S, -w * 0.33, w * 0.33, w / 2 - 14 * S):
        _poly(ctx, [(x + px - 5 * S, gy), (x + px + 5 * S, gy), (x + px + 5 * S, fl), (x + px - 5 * S, fl)], post, lw=1.4)
    _poly(ctx, [(x - w / 2, fl), (x + w / 2, fl), (x + w / 2, fl + 10 * S), (x - w / 2, fl + 10 * S)],
          _L(e, (0.55, 0.38, 0.22)))

    wall = _L(e, (0.78, 0.62, 0.42))
    _poly(ctx, [(x - w / 2, fl), (x + w / 2, fl), (x + w / 2, top), (x - w / 2, top)], wall)
    _poly(ctx, [(x + s * w / 2, top), (x + s * (w / 2 + d), top - 0.35 * d),
                (x + s * (w / 2 + d), fl - 0.35 * d), (x + s * w / 2, fl)], _sh(wall, 0.62), lw=1.4)
    for k in range(1, 6):
        xx = x - w / 2 + k * w / 6
        _line(ctx, (xx, top + 6 * S), (xx, fl - 2 * S), 1.2 * S, _sh(wall, 0.8))

    door = _L(e, (0.20, 0.13, 0.08))
    _poly(ctx, [(x - 18 * S, fl), (x + 18 * S, fl), (x + 18 * S, top + 30 * S), (x - 18 * S, top + 30 * S)], door, lw=1.2)
    win = (1.0, 0.82, 0.45) if e["night"] else _L(e, (0.30, 0.36, 0.42))
    _poly(ctx, [(x + w * 0.27, top + 22 * S), (x + w * 0.27 + 22 * S, top + 22 * S),
                (x + w * 0.27 + 22 * S, top + 44 * S), (x + w * 0.27, top + 44 * S)], win, lw=1.2)

    thatch = _L(e, (0.84, 0.68, 0.36))
    left_c = thatch if e["lx"] < 0 else _sh(thatch, 0.66)
    right_c = thatch if e["lx"] > 0 else _sh(thatch, 0.66)
    eave_y = top + 6 * S
    _poly(ctx, [(x - w / 2 - 18 * S, eave_y), (x, top - ridge), (x, eave_y)], left_c)
    _poly(ctx, [(x, top - ridge), (x + w / 2 + 18 * S, eave_y), (x, eave_y)], right_c)
    for k in range(1, 4):
        yy = top - ridge + k * ridge / 4
        _line(ctx, (x - w * 0.2, yy + 4 * S), (x + w * 0.2, yy + 4 * S), 1.2 * S, _sh(thatch, 0.7))

    _line(ctx, (x + w / 2 - 30 * S, fl + 4 * S), (x + w / 2 - 6 * S, gy), 5 * S, post, outline=True)
    _oval(ctx, x - w / 2 - 36 * S, gy - 12 * S, 14 * S, 12 * S, _L(e, (0.45, 0.32, 0.22)), lw=1.4)


def _mid(ctx, e, t, cam_x):
    W, H, S = e["W"], e["H"], e["S"]
    ox = _ox(e, cam_x, "mid")
    gy = GROUND * H
    _poly(ctx, [(-20, gy), (W + 20, gy), (W + 20, H + 10), (-20, H + 10)], _L(e, (0.48, 0.62, 0.30)), lw=1.8)
    _poly(ctx, [(-20, gy + 6 * S), (W + 20, gy + 6 * S), (W + 20, gy + 46 * S), (-20, gy + 46 * S)],
          _L(e, (0.79, 0.66, 0.43)), lw=1.4)

    k0 = int(math.floor((-ox - 500) / P_MID))
    k1 = int(math.ceil((W - ox + 500) / P_MID))
    for kind in ("banyan", "bamboo", "house"):
        for k in range(k0, k1 + 1):
            base = k * P_MID + ox
            for name, off, sc in MID_ITEMS:
                if name != kind:
                    continue
                x = base + off
                if x < -400 or x > W + 400:
                    continue
                if kind == "banyan":
                    _banyan(ctx, e, x, gy + 4 * S, t)
                elif kind == "bamboo":
                    _bamboo(ctx, e, x, gy + 6 * S, t, sc, stems=3)
                else:
                    _house(ctx, e, x, gy + 8 * S, sc, t)


# ---------------------------------------------------------------- gần: đạo cụ, cây viền mép
NEAR_ITEMS = [("bamboo_edge", 60), ("basket", 300), ("tuft", 480), ("mortar", 700),
              ("stone", 900), ("bush", 1150), ("jar", 1010), ("bench", 560),
              ("rack", 1300), ("hat", 240), ("fence", 820), ("lantern", 1080)]
_EDGE = 0.14


def _near(ctx, e, t, cam_x):
    W, H, S = e["W"], e["H"], e["S"]
    ox = _ox(e, cam_x, "near")
    k0 = int(math.floor((-ox - 300) / P_NEAR))
    k1 = int(math.ceil((W - ox + 300) / P_NEAR))
    for k in range(k0, k1 + 1):
        base = k * P_NEAR + ox
        for kind, off in NEAR_ITEMS:
            x = base + off
            if x < -300 or x > W + 300:
                continue
            tall = kind in ("bamboo_edge", "bush")
            if tall and _EDGE * W < x < (1 - _EDGE) * W:
                continue
            if kind == "bamboo_edge":
                _bamboo(ctx, e, x, H + 12 * S, t, 1.4, stems=3)
            elif kind == "bush":
                _shadow(ctx, e, x, H, 120 * S, 60 * S, a=0.22)
                for dx, r in ((-40, 34), (0, 44), (40, 36)):
                    _oval(ctx, x + dx * S, H - 22 * S, r * S, r * 0.8 * S, _L(e, (0.26, 0.46, 0.22)), lw=2.0)
            elif kind == "basket":
                gy = 0.93 * H
                _shadow(ctx, e, x, gy, 70 * S, 20 * S, a=0.25)
                _oval(ctx, x, gy - 6 * S, 40 * S, 14 * S, _L(e, (0.70, 0.48, 0.25)), lw=1.8)
                _oval(ctx, x, gy - 10 * S, 30 * S, 8 * S, _L(e, (0.95, 0.85, 0.45)), lw=1.2)
            elif kind == "mortar":
                gy = 0.94 * H
                _shadow(ctx, e, x, gy, 50 * S, 30 * S, a=0.25)
                _poly(ctx, [(x - 14 * S, gy - 30 * S), (x + 14 * S, gy - 30 * S),
                            (x + 18 * S, gy), (x - 18 * S, gy)], _L(e, (0.45, 0.30, 0.18)), lw=1.8)
                _oval(ctx, x, gy - 30 * S, 16 * S, 5 * S, _L(e, (0.30, 0.20, 0.12)), lw=1.2)
            elif kind == "jar":
                gy = 0.92 * H
                _shadow(ctx, e, x, gy, 60 * S, 40 * S, a=0.25)
                _oval(ctx, x, gy - 22 * S, 22 * S, 24 * S, _L(e, (0.55, 0.36, 0.22)), lw=1.8)
                _oval(ctx, x, gy - 44 * S, 12 * S, 4 * S, _L(e, (0.30, 0.20, 0.12)), lw=1.2)
            elif kind == "bench":
                gy = 0.90 * H
                _shadow(ctx, e, x, gy, 110 * S, 16 * S, a=0.22)
                _poly(ctx, [(x - 50 * S, gy - 18 * S), (x + 50 * S, gy - 18 * S),
                            (x + 50 * S, gy - 13 * S), (x - 50 * S, gy - 13 * S)], _L(e, (0.60, 0.42, 0.25)), lw=1.4)
                for lx_ in (-42, 40):
                    _line(ctx, (x + lx_ * S, gy - 13 * S), (x + lx_ * S, gy), 4 * S, _L(e, (0.35, 0.24, 0.14)))
            elif kind == "rack":
                gy = 0.88 * H
                _shadow(ctx, e, x, gy, 120 * S, 60 * S, a=0.22)
                for px in (-50, 50):
                    _line(ctx, (x + px * S, gy), (x + px * S, gy - 70 * S), 5 * S, _L(e, (0.35, 0.24, 0.14)))
                _line(ctx, (x - 56 * S, gy - 70 * S), (x + 56 * S, gy - 70 * S), 4 * S, _L(e, (0.45, 0.31, 0.18)), outline=True)
                sway = math.sin(t * 2.0 + x) * 3 * S
                _poly(ctx, [(x - 30 * S, gy - 68 * S), (x + 10 * S + sway, gy - 68 * S),
                            (x + 10 * S + sway, gy - 36 * S), (x - 30 * S, gy - 36 * S)], _L(e, (0.75, 0.25, 0.20)), lw=1.2)
            elif kind == "hat":
                gy = 0.91 * H
                _line(ctx, (x, gy), (x, gy - 60 * S), 4 * S, _L(e, (0.40, 0.28, 0.16)), outline=True)
                _poly(ctx, [(x - 34 * S, gy - 54 * S), (x + 34 * S, gy - 54 * S), (x, gy - 74 * S)],
                      _L(e, (0.86, 0.72, 0.42)), lw=1.6)
                _line(ctx, (x - 30 * S, gy - 54 * S), (x + 30 * S, gy - 54 * S), 1.2 * S, _sh(_L(e, (0.86, 0.72, 0.42)), 0.7))
            elif kind == "fence":
                gy = 0.97 * H
                for px in range(0, 6):
                    xx = x + px * 26 * S
                    _line(ctx, (xx, gy), (xx, gy - 44 * S), 5 * S, _L(e, (0.42, 0.56, 0.26)), outline=True)
                _line(ctx, (x, gy - 34 * S), (x + 130 * S, gy - 34 * S), 3 * S, _L(e, (0.30, 0.42, 0.20)))
            elif kind == "lantern":
                gy = 0.90 * H
                _line(ctx, (x, gy), (x, gy - 90 * S), 4 * S, _L(e, (0.40, 0.28, 0.16)), outline=True)
                glow = (1.0, 0.80, 0.42) if e["night"] else _L(e, (0.96, 0.58, 0.30))
                _oval(ctx, x, gy - 100 * S, 14 * S, 18 * S, glow, lw=1.4)
            elif kind == "tuft":
                gy = H
                for j, dx in enumerate((-10, -3, 4, 11)):
                    _line(ctx, (x + dx * S, gy), (x + dx * S + math.sin(t * 2 + j) * 4 * S, gy - (22 - 3 * abs(j - 1.5)) * S),
                          2.2 * S, _L(e, (0.30, 0.50, 0.22)), outline=True)
            elif kind == "stone":
                _oval(ctx, x, 0.955 * H, 26 * S, 7 * S, _L(e, (0.55, 0.55, 0.52)), lw=1.4)


# ---------------------------------------------------------------- điểm vào
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC04. layer: sky | far | mid | near | all."""
    e = _env(W, H, tod)
    todo = META["layers"] if layer == "all" else [layer]
    ctx.save()
    try:
        for name in todo:
            if name == "sky":
                _sky(ctx, e, t, cam_x)
            elif name == "far":
                _far(ctx, e, t, cam_x)
            elif name == "mid":
                _mid(ctx, e, t, cam_x)
            elif name == "near":
                _near(ctx, e, t, cam_x)
    finally:
        ctx.restore()
