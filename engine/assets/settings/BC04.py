# -*- coding: utf-8 -*-
"""BC04 · Làng Mê Linh (preset village · P02 · buổi sáng).
Bối cảnh cắt giấy 2D vẽ bằng cairo: trời, đồi-ruộng (far), nhà sàn-cây đa-tre (mid),
đạo cụ và cây viền mép (near). Thị sai: far 5%, mid 25%, near 100% theo cam_x (m).
Chỉ dùng math, functools, random.Random(seed) cố định và cairo."""
import math
import random
from functools import lru_cache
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

# tán cây đa: (dx, dy, bán kính, tông sáng 0..1)
BANYAN_CANOPY = [(-98, -150, 40, 0.0), (100, -150, 42, 0.0), (-30, -160, 50, 0.3),
                 (40, -160, 52, 0.3), (-70, -200, 60, 0.6), (70, -196, 60, 0.6), (0, -234, 78, 1.0)]


# ---------------------------------------------------------------- tiện ích
@lru_cache(maxsize=64)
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
    """Bóng đổ trên đất: đổ ngược nguồn sáng, kèm bóng tiếp xúc (rẻ, không viền)."""
    alpha = a * (0.5 if e["night"] else 1.0)
    sdx = -e["lx"] * h * e["T"]["shadow"]
    ctx.set_source_rgba(OUTLINE[0], OUTLINE[1], OUTLINE[2], alpha * 0.55)
    ctx.move_to(x - w / 2, gy); ctx.line_to(x + w / 2, gy)
    ctx.line_to(x + w / 2 + sdx, gy + 3); ctx.line_to(x - w / 2 + sdx, gy + 3)
    ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(OUTLINE[0], OUTLINE[1], OUTLINE[2], alpha)
    ctx.save(); ctx.translate(x, gy); ctx.scale(w * 0.55, 0.06 * w + 2); ctx.arc(0, 0, 1, 0, math.tau); ctx.restore()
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
    xs = range(-40, int(W) + 41, 48)

    def band(base, amp, col):
        pts = [(sx, _ridge(sx - ox, base * H, amp * H)) for sx in xs]
        _poly(ctx, pts + [(W + 40, H), (-40, H)], col, lw=1.8)

    band(0.54, 0.06, _L(e, _mix(_hx("#7C9A86"), sky_b, T["haze"])))
    band(0.62, 0.05, _L(e, _hx("#4F7A4A")))

    for i in range(-1, int(W / 130) + 2):
        sx = i * 130 + (ox % 130)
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
    _shadow(ctx, e, x, gy, 150 * S, 230 * S, a=0.32)
    sway = math.sin(t * 1.3 + x * 0.01) * 3 * S
    trunk = _L(e, (0.42, 0.28, 0.16))
    trunk_d = _sh(trunk, 0.7)
    # thân to, phình gốc, bạnh vỏ hai bên
    _poly(ctx, [(x - 44 * S, gy), (x - 34 * S, gy - 26 * S), (x - 20 * S, gy - 60 * S),
                (x - 15 * S, gy - 130 * S), (x + 15 * S, gy - 130 * S), (x + 20 * S, gy - 60 * S),
                (x + 34 * S, gy - 26 * S), (x + 44 * S, gy)], trunk, lw=2.0)
    for dx in (-14, 0, 14):
        _line(ctx, (x + dx * S * 0.5, gy - 110 * S), (x + dx * S * 0.8, gy - 24 * S), 1.3 * S, trunk_d)
    # rễ phụ rủ từ cành, có bóng
    for dx in (-44, -8, 30):
        top = (x + dx * S * 0.7, gy - 150 * S)
        _line(ctx, top, (x + dx * S + sway * 0.5, gy - 56 * S), 3.4 * S, trunk, outline=True)
        _line(ctx, (x + dx * S + sway * 0.5, gy - 56 * S), (x + dx * S + 4 * S, gy - 2 * S), 2.6 * S, trunk_d, outline=True)
    lx = e["lx"]
    for dx, dy, r, tone in BANYAN_CANOPY:
        cx, cy = x + dx * S + sway, gy + dy * S
        base = _mix((0.16, 0.30, 0.16), (0.42, 0.66, 0.32), tone)
        _oval(ctx, cx, cy, r * S, r * S * 0.78, _L(e, base), lw=2.0)
        if tone > 0.2:
            _oval(ctx, cx - lx * 12 * S, cy - 10 * S, r * S * 0.5, r * S * 0.36,
                  _L(e, (0.55, 0.78, 0.40)), lw=0, outline=False, a=0.75)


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
    _poly(ctx, [(x - w / 2, top + 2 * S), (x + w / 2, top + 2 * S), (x + w / 2, top + 14 * S), (x - w / 2, top + 14 * S)],
          _sh(wall, 0.72), lw=0, outline=False)
    for k in range(1, 6):
        xx = x - w / 2 + k * w / 6
        _line(ctx, (xx, top + 16 * S), (xx, fl - 2 * S), 1.2 * S, _sh(wall, 0.8))

    # hiên trước và lan can tre
    _poly(ctx, [(x - w / 2, fl - 4 * S), (x + w / 2, fl - 4 * S), (x + w / 2, fl - 10 * S), (x - w / 2, fl - 10 * S)],
          _sh(wall, 0.85), lw=1.0)
    for k in range(7):
        xx = x - w / 2 + 8 * S + k * (w - 16 * S) / 6
        _line(ctx, (xx, fl - 10 * S), (xx, fl - 26 * S), 2.2 * S, _L(e, (0.45, 0.58, 0.28)))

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
    for k in range(1, 6):
        yy = top - ridge + k * ridge / 6
        half = w * 0.5 * (k / 6) * 0.9 + 18 * S * (k / 6)
        _line(ctx, (x - half, yy + 4 * S), (x + half, yy + 4 * S), 1.2 * S, _sh(thatch, 0.7))
    _line(ctx, (x - w / 2 - 18 * S, eave_y), (x + w / 2 + 18 * S, eave_y), 2.5 * S, _sh(thatch, 0.55), outline=True)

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
                if x < -250 or x > W + 250:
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
    k0 = int(math.floor((-ox - 200) / P_NEAR))
    k1 = int(math.ceil((W - ox + 200) / P_NEAR))
    for k in range(k0, k1 + 1):
        base = k * P_NEAR + ox
        for kind, off in NEAR_ITEMS:
            x = base + off
            if x < -150 or x > W + 150:
                continue
            if kind == "bamboo_edge":
                if not (x < _EDGE * W or x > (1 - _EDGE) * W):
                    continue
                _bamboo(ctx, e, x, H + 12 * S, t, 1.2, stems=2)
            elif kind == "bush":
                if _EDGE * W < x < (1 - _EDGE) * W:
                    continue
                _shadow(ctx, e, x, H, 120 * S, 60 * S, a=0.22)
                for dx, r in ((-40, 34), (0, 44), (40, 36)):
                    _oval(ctx, x + dx * S, H - 22 * S, r * S, r * 0.8 * S, _L(e, (0.26, 0.46, 0.22)), lw=2.0)
            elif kind == "basket":
                gy = 0.93 * H
                _shadow(ctx, e, x, gy, 80 * S, 24 * S, a=0.25)
                _poly(ctx, [(x - 34 * S, gy - 26 * S), (x + 34 * S, gy - 26 * S), (x + 26 * S, gy), (x - 26 * S, gy)],
                      _L(e, (0.70, 0.48, 0.25)), lw=1.8)
                _oval(ctx, x, gy - 26 * S, 34 * S, 9 * S, _L(e, (0.95, 0.85, 0.45)), lw=1.2)
            elif kind == "mortar":
                gy = 0.94 * H
                _shadow(ctx, e, x, gy, 60 * S, 34 * S, a=0.25)
                _poly(ctx, [(x - 20 * S, gy - 44 * S), (x + 20 * S, gy - 44 * S),
                            (x + 24 * S, gy), (x - 24 * S, gy)], _L(e, (0.45, 0.30, 0.18)), lw=1.8)
                _oval(ctx, x, gy - 44 * S, 20 * S, 6 * S, _L(e, (0.30, 0.20, 0.12)), lw=1.2)
                _line(ctx, (x + 14 * S, gy - 46 * S), (x + 44 * S, gy - 60 * S), 4 * S, _L(e, (0.36, 0.24, 0.14)), outline=True)
            elif kind == "jar":
                gy = 0.92 * H
                _shadow(ctx, e, x, gy, 70 * S, 44 * S, a=0.25)
                _oval(ctx, x, gy - 26 * S, 26 * S, 28 * S, _L(e, (0.55, 0.36, 0.22)), lw=1.8)
                _oval(ctx, x, gy - 52 * S, 13 * S, 5 * S, _L(e, (0.30, 0.20, 0.12)), lw=1.2)
            elif kind == "bench":
                gy = 0.90 * H
                _shadow(ctx, e, x, gy, 120 * S, 16 * S, a=0.22)
                _poly(ctx, [(x - 56 * S, gy - 22 * S), (x + 56 * S, gy - 22 * S),
                            (x + 56 * S, gy - 15 * S), (x - 56 * S, gy - 15 * S)], _L(e, (0.60, 0.42, 0.25)), lw=1.4)
                for lx_ in (-48, 46):
                    _line(ctx, (x + lx_ * S, gy - 15 * S), (x + lx_ * S, gy), 5 * S, _L(e, (0.35, 0.24, 0.14)))
            elif kind == "rack":
                gy = 0.88 * H
                _shadow(ctx, e, x, gy, 130 * S, 70 * S, a=0.22)
                for px in (-56, 56):
                    _line(ctx, (x + px * S, gy), (x + px * S, gy - 84 * S), 6 * S, _L(e, (0.35, 0.24, 0.14)), outline=True)
                _line(ctx, (x - 64 * S, gy - 84 * S), (x + 64 * S, gy - 84 * S), 5 * S, _L(e, (0.45, 0.31, 0.18)), outline=True)
                sway = math.sin(t * 2.0 + x) * 3 * S
                _poly(ctx, [(x - 36 * S, gy - 80 * S), (x + 14 * S + sway, gy - 80 * S),
                            (x + 14 * S + sway, gy - 40 * S), (x - 36 * S, gy - 40 * S)], _L(e, (0.75, 0.25, 0.20)), lw=1.4)
            elif kind == "hat":
                gy = 0.91 * H
                _line(ctx, (x, gy), (x, gy - 70 * S), 5 * S, _L(e, (0.40, 0.28, 0.16)), outline=True)
                _poly(ctx, [(x - 44 * S, gy - 62 * S), (x + 44 * S, gy - 62 * S), (x, gy - 88 * S)],
                      _L(e, (0.86, 0.72, 0.42)), lw=1.8)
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
                for j, dx in enumerate((-10, -3, 4, 11)):
                    _line(ctx, (x + dx * S, H), (x + dx * S + math.sin(t * 2 + j) * 4 * S, H - (22 - 3 * abs(j - 1.5)) * S),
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
