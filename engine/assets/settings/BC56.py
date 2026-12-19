# -*- coding: utf-8 -*-
"""BC56 – Đa Căng – Trà Lân (Thành, P39, ngày): thành nhỏ bên sông Lam.
Lớp sky/far/mid/near, thị sai theo cam_x, ánh sáng theo tod.
Chỉ dùng math và random.Random(seed) cố định; vẽ bằng ctx (pycairo) không cần import cairo."""
import math
from random import Random

TAU = math.tau
META = {"id": "BC56", "ten": "Đa Căng – Trà Lân", "layers": ["sky", "far", "mid", "near"]}

OUT = (0.10, 0.07, 0.05)
RED = (0.718, 0.110, 0.110)      # mau_co / mau_ao K15 (#B71C1C)
GOLD = (1.000, 0.757, 0.027)     # mau_vien (#FFC107)
BRONZE = (0.365, 0.251, 0.216)   # mau_giap (#5D4037)
PAR = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}
PX_PER_M = 9.0                   # ở khung cao 540 px

TOD = {
    "dawn":    dict(top=(0.80, 0.52, 0.50), bot=(0.99, 0.80, 0.58), sun=(1.0, 0.72, 0.42),
                    sx=0.10, sy=0.62, shear=1.5, lit=0.78, haze=(0.98, 0.74, 0.62), night=False),
    "morning": dict(top=(0.42, 0.66, 0.88), bot=(0.86, 0.93, 0.97), sun=(1.0, 0.95, 0.80),
                    sx=0.30, sy=0.30, shear=0.9, lit=0.92, haze=(0.80, 0.88, 0.92), night=False),
    "noon":    dict(top=(0.30, 0.58, 0.90), bot=(0.78, 0.90, 0.98), sun=(1.0, 0.99, 0.92),
                    sx=0.50, sy=0.08, shear=0.2, lit=1.0, haze=(0.82, 0.90, 0.95), night=False),
    "dusk":    dict(top=(0.36, 0.30, 0.50), bot=(0.98, 0.56, 0.36), sun=(1.0, 0.56, 0.30),
                    sx=0.90, sy=0.60, shear=-1.5, lit=0.74, haze=(0.90, 0.56, 0.48), night=False),
    "night":   dict(top=(0.03, 0.05, 0.12), bot=(0.12, 0.16, 0.28), sun=(0.80, 0.85, 0.95),
                    sx=0.72, sy=0.22, shear=0.0, lit=0.32, haze=(0.18, 0.22, 0.36), night=True),
}

_r = Random(56)
STARS = [(_r.random(), _r.random() * 0.5, 0.6 + _r.random() * 1.4) for _ in range(60)]
_r = Random(57)
CLOUDS = [(_r.random(), 0.08 + _r.random() * 0.22, 0.7 + _r.random() * 0.6) for _ in range(5)]


def _gen(seed, specs):
    rng = Random(seed)
    out = []
    for kind, n in specs:
        for _ in range(n):
            out.append((rng.random(), kind, rng.random(), rng.random(), rng.random()))
    out.sort(key=lambda it: it[0])
    return out


MID_ITEMS = _gen(561, [("tower", 5), ("hut", 7), ("bamboo", 6)])
NEAR_ITEMS = _gen(562, [("da", 3), ("pillar", 4), ("stake", 22), ("grass", 40),
                        ("bamboo", 4), ("basket", 3)])
# tán đa: (dx, dy, rx, ry) theo bán kính R; nhiều thùy để tạo cụm lá
CANOPY = [(-0.60, 0.12, 0.46, 0.36), (0.60, 0.14, 0.46, 0.36), (0.0, -0.10, 0.60, 0.42),
          (-0.30, 0.40, 0.42, 0.28), (0.32, 0.42, 0.40, 0.27), (0.0, 0.56, 0.58, 0.24),
          (-0.78, 0.30, 0.26, 0.20), (0.80, 0.32, 0.26, 0.20)]
# rễ phụ: (dx gốc tán, độ dài buông xuống)
AERIAL = [(-0.55, 0.70), (-0.25, 0.95), (0.05, 0.60), (0.35, 0.88), (0.62, 0.66), (-0.80, 0.50)]


# ---------------------------------------------------------------- tiện ích
def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _sh(c, f):
    return tuple(min(1.0, v * f) for v in c)


def _lit(c, cfg):
    return _mix(_sh(c, cfg["lit"]), cfg["haze"], 0.12)


def _set(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _poly(ctx, pts, c, a=1.0, ln=False):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _set(ctx, c, a)
    if ln:
        ctx.fill_preserve()
        ctx.set_line_width(1.4)
        _set(ctx, OUT, a)
        ctx.stroke()
    else:
        ctx.fill()


def _ell(ctx, x, y, rx, ry, c, a=1.0):
    if rx <= 0.3 or ry <= 0.3:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _set(ctx, c, a)
    ctx.fill()


def _line(ctx, p, q, w, c, a=1.0):
    ctx.set_line_cap(1)
    ctx.set_line_width(w)
    _set(ctx, c, a)
    ctx.move_to(*p)
    ctx.line_to(*q)
    ctx.stroke()


def _shadow(ctx, bx, by, h, w, cfg, H):
    """Bóng đổ trên mặt đất: dài theo góc nắng (shear); đêm thì gần như mất."""
    a = 0.12 if cfg["night"] else 0.30
    L = cfg["shear"] * h * 0.5
    _ell(ctx, bx + L * 0.5, by + 2, abs(L) * 0.5 + w * 0.5, max(3.0, H * 0.008), (0.05, 0.03, 0.02), a)


def _sun_side(cfg):
    """+1 nếu mặt trời ở bên phải, -1 nếu bên trái (dùng cho mảng sáng/tối)."""
    return 1 if cfg["sx"] >= 0.5 else -1


def _edge_ok(sx, r, W):
    """Vật cao chỉ vẽ ở hai mép, giữ khoảng giữa dưới trống cho nhân vật."""
    return sx + r < 0.24 * W or sx - r > 0.76 * W


def _tiled(W, P, shift, u):
    base = (u * P + shift) % P
    for k in (-1, 0, 1):
        sx = base + k * P
        if -220 < sx < W + 220:
            yield sx


# ---------------------------------------------------------------- lớp
def _sky(ctx, W, H, t, cfg):
    n = 24
    for i in range(n):
        f = i / n
        ctx.rectangle(0, H * f, W, H / n + 1)
        _set(ctx, _mix(cfg["top"], cfg["bot"], f ** 1.4))
        ctx.fill()
    sx, sy = W * cfg["sx"], H * cfg["sy"]
    if cfg["night"]:
        for u, v, r in STARS:
            _ell(ctx, u * W, v * H, r * 1.2, r * 1.2, (0.95, 0.95, 1.0), 0.8)
        _ell(ctx, sx, sy, 0.085 * H, 0.085 * H, (0.90, 0.92, 0.98), 0.12)
        _ell(ctx, sx, sy, 0.040 * H, 0.040 * H, (0.92, 0.94, 0.98), 1.0)
        return
    for i, rr in enumerate((0.30, 0.20, 0.12, 0.07)):
        _ell(ctx, sx, sy, rr * H, rr * H, cfg["sun"], 0.10 + 0.04 * i)
    _ell(ctx, sx, sy, 0.045 * H, 0.045 * H, cfg["sun"], 1.0)
    lit_cloud = _lit((0.98, 0.98, 0.98), cfg)
    for u, v, s in CLOUDS:
        x0 = (u * W + t * 12.0 * s) % W
        for k in (-1, 0, 1):
            cx, cy = x0 + k * W, v * H
            for dx, rx in ((0, 0.07), (0.06, 0.05), (-0.06, 0.05)):
                _ell(ctx, cx + dx * W * s, cy, rx * W * s, 0.018 * H * s, lit_cloud, 0.85)


def _ridge(xw, P, H, amp, ph, base):
    a = TAU * xw / P
    return H * base - H * amp * ((1 + math.sin(3 * a + ph)) / 2 * 0.6 + (1 + math.sin(7 * a + 2.1 * ph)) / 2 * 0.3
                                  + (1 + math.sin(13 * a)) / 2 * 0.1)


def _far(ctx, W, H, shift, P, cfg):
    for amp, ph, base, f in ((0.30, 0.7, 0.56, 0.55), (0.20, 2.0, 0.60, 0.25)):
        c = _mix(_lit((0.36, 0.44, 0.44), cfg), cfg["haze"], f)
        pts = [(x, _ridge(x - shift, P, H, amp, ph, base)) for x in range(-16, int(W) + 24, 8)]
        pts += [(W + 24, H), (-16, H)]
        _poly(ctx, pts, c)


def _tower(ctx, x, by, tw, th, cfg, t, ph, H):
    stone = _lit((0.62, 0.52, 0.40), cfg)
    dark = _sh(stone, 0.68)
    sd = _sun_side(cfg)
    _poly(ctx, [(x - tw / 2, by), (x + tw / 2, by), (x + tw / 2, by - th), (x - tw / 2, by - th)], stone, ln=True)
    # mặt tối khuất nắng và dải sáng trên mép đón nắng
    if sd > 0:
        _poly(ctx, [(x + tw * 0.22, by), (x + tw / 2, by), (x + tw / 2, by - th), (x + tw * 0.22, by - th)], dark, 0.55)
        _line(ctx, (x - tw / 2 + 2, by - th + 2), (x - tw / 2 + 2, by - 2), 3, _sh(stone, 1.12), 0.8)
    else:
        _poly(ctx, [(x - tw / 2, by), (x - tw * 0.22, by), (x - tw * 0.22, by - th), (x - tw / 2, by - th)], dark, 0.55)
        _line(ctx, (x + tw / 2 - 2, by - th + 2), (x + tw / 2 - 2, by - 2), 3, _sh(stone, 1.12), 0.8)
    # gạch xây theo hàng ngang
    for j in range(1, 5):
        yy = by - th * j / 5
        _line(ctx, (x - tw / 2, yy), (x + tw / 2, yy), 1.0, _sh(stone, 0.7), 0.45)
    _ell(ctx, x, by - th * 0.12, tw * 0.22, th * 0.09, (0.08, 0.05, 0.04))
    _poly(ctx, [(x - tw * 0.10, by), (x + tw * 0.10, by), (x + tw * 0.10, by - th * 0.2), (x - tw * 0.10, by - th * 0.2)],
          (0.10, 0.07, 0.05))
    roof = _lit((0.30, 0.20, 0.16), cfg)
    ry = by - th
    _poly(ctx, [(x - tw * 0.62, ry), (x + tw * 0.62, ry), (x + tw * 0.45, ry - th * 0.12),
                (x - tw * 0.45, ry - th * 0.12)], roof, ln=True)
    _line(ctx, (x - tw * 0.62, ry + 1), (x + tw * 0.62, ry + 1), 2, _sh(roof, 1.4), 0.7)
    _flag(ctx, x, ry - th * 0.12, th * 0.42, tw * 0.85, t, ph)


def _flag(ctx, x, base_y, ph_len, fw, t, ph):
    top = base_y - ph_len
    _line(ctx, (x, base_y), (x, top), 2.0, BRONZE)
    fh = ph_len * 0.42
    xs = [x + fw * i / 4 for i in range(5)]
    top_pts, bot_pts = [], []
    for i, fx in enumerate(xs):
        wv = math.sin(t * 4.0 + ph + i * 0.9) * fh * 0.08 * (i / 4)
        top_pts.append((fx, top + wv))
        bot_pts.append((fx, top + fh + wv))
    _poly(ctx, top_pts + bot_pts[::-1], RED, ln=True)
    _line(ctx, bot_pts[0], bot_pts[-1], 2.0, GOLD, 0.9)


def _hut(ctx, x, by, s, cfg):
    w, h = 60 * s, 34 * s
    wall = _lit((0.86, 0.80, 0.62), cfg)
    thatch = _lit((0.70, 0.55, 0.30), cfg)
    _poly(ctx, [(x - w / 2, by), (x + w / 2, by), (x + w / 2, by - h), (x - w / 2, by - h)], wall, ln=True)
    # bóng nhà sàn đổ về phía khuất nắng
    _poly(ctx, [(x + w * 0.2 * _sun_side(cfg), by), (x + w / 2 * _sun_side(cfg), by),
                (x + w / 2 * _sun_side(cfg), by - h), (x + w * 0.2 * _sun_side(cfg), by - h)], _sh(wall, 0.7), 0.35)
    _poly(ctx, [(x - w * 0.62, by - h), (x + w * 0.62, by - h), (x, by - h - h * 0.8)], thatch, ln=True)
    for k in range(1, 5):  # sọc tranh lợp
        f = k / 5
        _line(ctx, (x - w * 0.62 * (1 - f), by - h - h * 0.8 * f), (x + w * 0.62 * (1 - f), by - h - h * 0.8 * f),
              1.0, _sh(thatch, 0.7), 0.5)
    _poly(ctx, [(x - 6 * s, by), (x + 6 * s, by), (x + 6 * s, by - h * 0.5), (x - 6 * s, by - h * 0.5)],
          (0.18, 0.12, 0.08))
    _line(ctx, (x - w / 2, by + 1), (x - w / 2 - 6 * s, by - 6 * s), 2, (0.35, 0.25, 0.14))  # thang đứng


def _bamboo_clump(ctx, x, by, s, cfg):
    g = _lit((0.30, 0.50, 0.22), cfg)
    for i in range(5):
        dx = (i - 2) * 7 * s
        hh = (120 + 25 * ((i * 7) % 3)) * s
        _line(ctx, (x + dx, by), (x + dx + 3 * s, by - hh), 4 * s, g)
        _line(ctx, (x + dx, by - hh * 0.6), (x + dx + 25 * s, by - hh * 0.75), 2 * s, g)
        for j in range(3):  # lá tre
            yy = by - hh * (0.75 + 0.07 * j)
            _line(ctx, (x + dx + 3 * s, yy), (x + dx + 3 * s + 14 * s, yy - 6 * s), 1.2 * s, _sh(g, 1.15), 0.8)


def _mid(ctx, W, H, shift, P, cfg, t):
    base = 0.64 * H
    wt = 0.52 * H
    stone = _lit((0.70, 0.62, 0.50), cfg)
    for u, kind, a, b, c in MID_ITEMS:
        for sx in _tiled(W, P, shift, u):
            if kind == "tower":
                _tower(ctx, sx, base, 70 + 40 * a, 0.14 * H * (0.8 + 0.4 * b), cfg, t, c * TAU, H)
            elif kind == "hut":
                _hut(ctx, sx, base - 2, 0.7 + 0.5 * a, cfg)
            elif kind == "bamboo":
                _bamboo_clump(ctx, sx, base, 0.8 + 0.5 * a, cfg)
    # tường thành đất nện (liền mạch) với lỗ châu mai
    _poly(ctx, [(-10, wt + 0.04 * H), (W + 10, wt + 0.04 * H), (W + 10, base), (-10, base)], stone, ln=False)
    cell = 22.0
    off = (shift % cell)
    x = -cell + off
    while x < W + cell:
        _poly(ctx, [(x, wt), (x + cell * 0.55, wt), (x + cell * 0.55, wt + 0.04 * H), (x, wt + 0.04 * H)], stone)
        x += cell
    # mép trên tường đón nắng
    _line(ctx, (0, wt + 0.5), (W, wt + 0.5), 2, _sh(stone, 1.15), 0.6)
    _line(ctx, (0, base - 2), (W, base - 2), 3, _sh(stone, 0.6), 0.5)
    # sông Lam
    river_top, river_bot = base, base + 0.08 * H
    _poly(ctx, [(0, river_top), (W, river_top), (W, river_bot), (0, river_bot)],
          _mix(_lit((0.30, 0.52, 0.60), cfg), cfg["haze"], 0.25))
    for i in range(14):
        yy = river_top + (i + 0.5) * (river_bot - river_top) / 14
        xx = (i * 137.0 + t * 30.0 * (1 + i % 3)) % (W + 120) - 60
        _line(ctx, (xx, yy), (xx + 60, yy), 1.5, (0.92, 0.96, 1.0), 0.35)
    if not cfg["night"]:
        for i in range(5):
            xx = cfg["sx"] * W + (i - 2) * 18
            _line(ctx, (xx, river_top + 6), (xx + 26, river_top + 6), 2, cfg["sun"], 0.7)


def _banyan(ctx, bx, by, s, cfg, H):
    h = 0.50 * H * s
    R = 0.15 * H * (0.8 + 0.4 * s)
    bark = _lit((0.30, 0.22, 0.16), cfg)
    _shadow(ctx, bx, by, h + R, R, cfg, H)
    # rễ phụ buông xuống từ tán (vẽ trước để nằm sau thân)
    cy = by - h - 0.2 * R
    for dx, ln_ in AERIAL:
        x0 = bx + dx * R
        _line(ctx, (x0, cy + 0.2 * R), (x0 + dx * 0.08 * R, cy + ln_ * R), 2.2, _sh(bark, 1.1), 0.85)
    _poly(ctx, [(bx - R * 0.12, by), (bx + R * 0.12, by), (bx + R * 0.06, by - h), (bx - R * 0.06, by - h)], bark, ln=True)
    for dx in (-0.25, 0.25):
        _line(ctx, (bx + dx * R, by), (bx + dx * R * 1.5, by - 0.12 * h), 4, bark)
    leaf = _lit((0.20, 0.42, 0.18), cfg)
    lit_leaf = _lit((0.42, 0.66, 0.30), cfg)
    lx = _sun_side(cfg)
    for dx, dy, rx, ry in CANOPY:
        ex, ey, erx, ery = bx + dx * R, cy + dy * R, rx * R, ry * R
        _ell(ctx, ex, ey, erx, ery, _sh(leaf, 0.6), 1.0)                       # mảng tối
        _ell(ctx, ex + lx * erx * 0.25, ey - ery * 0.22, erx * 0.72, ery * 0.66, leaf, 1.0)
        _ell(ctx, ex + lx * erx * 0.40, ey - ery * 0.40, erx * 0.30, ery * 0.26, lit_leaf, 0.85)  # điểm nắng


def _near_ground(ctx, W, H, cfg):
    gy = 0.88 * H
    c = _lit((0.36, 0.50, 0.22), cfg)
    _poly(ctx, [(-10, gy), (W + 10, gy), (W + 10, H + 10), (-10, H + 10)], c)
    _poly(ctx, [(-10, 0.94 * H), (W + 10, 0.94 * H), (W + 10, H + 10), (-10, H + 10)], _sh(c, 0.8))
    _line(ctx, (0, gy), (W, gy), 3, _sh(c, 0.7), 0.8)


def _near(ctx, W, H, shift, P, cfg):
    _near_ground(ctx, W, H, cfg)
    gy = 0.90 * H
    for u, kind, a, b, c in NEAR_ITEMS:
        for sx in _tiled(W, P, shift, u):
            if kind == "da":
                R = 0.15 * H * (0.8 + 0.4 * a)
                if _edge_ok(sx, R, W):
                    _banyan(ctx, sx, gy, a, cfg, H)
            elif kind == "pillar":
                if _edge_ok(sx, 0.05 * H, W):
                    ph_ = 0.22 * H * (0.8 + 0.4 * a)
                    st = _lit((0.66, 0.60, 0.50), cfg)
                    _shadow(ctx, sx, gy, ph_, 0.04 * H, cfg, H)
                    _poly(ctx, [(sx - 0.02 * H, gy), (sx + 0.02 * H, gy), (sx + 0.015 * H, gy - ph_),
                                (sx - 0.015 * H, gy - ph_)], st, ln=True)
                    _line(ctx, (sx + 0.012 * H * _sun_side(cfg), gy - ph_), (sx + 0.012 * H * _sun_side(cfg), gy - 2),
                          2, _sh(st, 1.12), 0.7)
                    _poly(ctx, [(sx - 0.03 * H, gy - ph_), (sx + 0.03 * H, gy - ph_), (sx + 0.03 * H, gy - ph_ - 0.012 * H),
                                (sx - 0.03 * H, gy - ph_ - 0.012 * H)], _sh(st, 1.05), ln=True)
            elif kind == "bamboo":
                if _edge_ok(sx, 0.07 * H, W):
                    _bamboo_clump(ctx, sx, gy + 0.02 * H, 1.2 + 0.4 * a, cfg)
            elif kind == "basket":
                # thúng tre đựng lúa, đặt ở mép đường
                if _edge_ok(sx, 0.03 * H, W):
                    bw = (0.03 + 0.01 * a) * H
                    _ell(ctx, sx, gy + 0.005 * H, bw * 1.1, 0.008 * H, (0.05, 0.03, 0.02), 0.3)
                    _poly(ctx, [(sx - bw, gy), (sx + bw, gy), (sx + bw * 0.7, gy - bw * 0.9), (sx - bw * 0.7, gy - bw * 0.9)],
                          _lit((0.66, 0.52, 0.30), cfg), ln=True)
                    _ell(ctx, sx, gy - bw * 0.9, bw * 0.7, bw * 0.18, _lit((0.86, 0.74, 0.36), cfg), 1.0)
            elif kind == "stake":
                # hàng chông gỗ nhọn sát mặt đất (đạo cụ phòng thủ)
                yy = 0.93 * H + 0.02 * H * b
                s_ = 0.8 + 0.4 * a
                _poly(ctx, [(sx - 4 * s_, yy), (sx + 4 * s_, yy), (sx + 1, yy - 26 * s_), (sx - 1, yy - 26 * s_)],
                      _lit((0.45, 0.32, 0.20), cfg), ln=True)
                _line(ctx, (sx + 1 * _sun_side(cfg), yy - 24 * s_), (sx + 1, yy - 2), 1.0, _sh(_lit((0.45, 0.32, 0.20), (cfg)), 1.3), 0.7)
            elif kind == "grass":
                g = _lit((0.28, 0.44, 0.18), cfg)
                for k in range(3):
                    _line(ctx, (sx + k * 3, 0.9 * H + 2), (sx + k * 3 + (k - 1) * 4 * a, 0.9 * H - 12 * (0.6 + b)), 2, g)


# ---------------------------------------------------------------- API
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC56 trên khung W x H.
    layer: sky | far | mid | near | all ; cam_x (m) tạo thị sai: far 5%, mid 25%, near 100%.
    tod: dawn | morning | noon | dusk | night."""
    cfg = TOD.get(tod, TOD["morning"])
    layers = META["layers"] if layer == "all" else [layer]
    P = 2.0 * W
    k = H / 540.0
    for L in layers:
        if L not in PAR:
            continue
        shift = -cam_x * PX_PER_M * k * PAR[L]
        if L == "sky":
            _sky(ctx, W, H, t, cfg)
        elif L == "far":
            _far(ctx, W, H, shift, P, cfg)
        elif L == "mid":
            _mid(ctx, W, H, shift, P, cfg, t)
        elif L == "near":
            _near(ctx, W, H, shift, P, cfg)
