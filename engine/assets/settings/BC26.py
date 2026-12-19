# -*- coding: utf-8 -*-
"""BC26 — Ải Chi Lăng (thung lũng hẹp), preset mountain_pass, phim P15, sương sớm.
Bối cảnh cắt giấy 2D bằng cairo: trời, dãy núi xa, hai vách đá kẹp đường hẹp có cổng ải,
chòi canh, hàng rào tre, tiền cảnh cây thông, đá và đường đất.
Vùng giữa dưới (40–90% chiều cao) để trống cho nhân vật.
Không đọc file, không mạng, không random toàn cục."""
import math
import random
import cairo

META = {"id": "BC26", "ten": "Ải Chi Lăng (thung lũng hẹp)", "layers": ["sky", "far", "mid", "near"]}

PX_PER_M = 40.0
PARALLAX = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}
OUTLINE = (0.10, 0.07, 0.05)
TRAN_RED = "#B71C1C"
TRAN_GOLD = "#FFC107"

TOD = {
    "dawn":    dict(top="#2c3e5c", bot="#f2a66b", sun=(0.08, 0.40), sun_col="#ffb070", side=-1,
                    shadow=0.9, fog=0.55, dim=0.82, tint="#c9b6b0"),
    "morning": dict(top="#7fa6c9", bot="#e9f0f0", sun=(0.22, 0.30), sun_col="#fff1c4", side=-1,
                    shadow=0.6, fog=0.60, dim=1.0, tint="#d8e4e6"),
    "noon":    dict(top="#5f9ad6", bot="#dbe9f2", sun=(0.50, 0.08), sun_col="#fffbe8", side=0,
                    shadow=0.15, fog=0.20, dim=1.04, tint="#e6eef2"),
    "dusk":    dict(top="#4a3d68", bot="#f07f4f", sun=(0.88, 0.40), sun_col="#ffa060", side=1,
                    shadow=1.0, fog=0.40, dim=0.86, tint="#c79a92"),
    "night":   dict(top="#0b1326", bot="#26334f", sun=(0.82, 0.22), sun_col="#cfdcff", side=1,
                    shadow=0.7, fog=0.25, dim=0.45, tint="#3a4a66"),
}

_RNG = random.Random(1427)
_FREQ = [tuple(_RNG.uniform(lo, hi) for lo, hi in ((0.0025, 0.006), (0.007, 0.013), (0.015, 0.03)))
         + tuple(_RNG.uniform(0, math.tau) for _ in range(3)) for _ in range(2)]
_SPURS = {s: [(_RNG.uniform(0.0, 1.0), _RNG.uniform(0.05, 0.11)) for _ in range(10)] for s in (-1, 1)}
_TREES = [(_RNG.uniform(0.0, 2.4), _RNG.uniform(0.45, 0.85), _RNG.uniform(0.0, 1.0)) for _ in range(16)]
_ROCKS = [(_RNG.uniform(0.0, 2.4), _RNG.uniform(0.03, 0.06)) for _ in range(16)]
_PEBBLES = [(_RNG.uniform(0.0, 1.0), _RNG.uniform(0.0, 1.0)) for _ in range(60)]


# ---------------------------------------------------------------- tiện ích
def _hex(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _shade(c, f):
    return tuple(min(1.0, max(0.0, v * f)) for v in c)


def _col(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _poly(ctx, pts, c, a=1.0, line=None, lw=1.5):
    _path(ctx, pts)
    _col(ctx, c, a)
    if line is not None:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _col(ctx, line)
        ctx.stroke()
    else:
        ctx.fill()


def _seg(ctx, p, q, w, c, a=1.0):
    ctx.set_line_cap(1)
    ctx.set_line_width(w)
    _col(ctx, c, a)
    ctx.move_to(*p)
    ctx.line_to(*q)
    ctx.stroke()


def _atm(c, cfg, depth):
    """Phối cảnh khí quyển: vật càng xa càng ngả về màu sương, rồi áp độ sáng theo giờ."""
    c = _mix(c, _hex(cfg["tint"]), cfg["fog"] * depth)
    return _shade(c, cfg["dim"])


def _facet(ctx, apex, bl, br, side, lit, dk, line=None):
    """Chia tam giác thành mặt sáng/tối theo nguồn sáng (side: -1 trái, 0 trên, +1 phải)."""
    mx = apex[0] if side != 0 else apex[0] + 0.5 * (br[0] - apex[0])
    mid = (mx, bl[1])
    if side == 1:
        L, D = (apex, mid, br), (apex, bl, mid)
    else:
        L, D = (apex, bl, mid), (apex, mid, br)
    _poly(ctx, list(L), lit, line=line, lw=1.0)
    _poly(ctx, list(D), dk, line=line, lw=1.0)


def _shadow(ctx, x, y, w, cfg):
    """Bóng đổ dưới chân: dải mờ lệch theo hướng nguồn sáng."""
    dx = -cfg["side"] * cfg["shadow"] * w * 1.2
    _poly(ctx, [(x - w, y), (x + w, y), (x + w + dx, y + 6), (x - w + dx, y + 6)],
          (0.10, 0.08, 0.06), a=0.5)


def _wave(x, k):
    a, b, c, pa, pb, pc = _FREQ[k]
    return 0.55 * math.sin(x * a + pa) + 0.3 * math.sin(x * b + pb) + 0.15 * math.sin(x * c + pc)


def _mist(ctx, W, y, h, alpha, t, cfg):
    tint = _hex(cfg["tint"])
    drift = (t * 18.0) % W
    for ox in (drift - W, drift, drift + W):
        g = cairo.LinearGradient(0, y - h, 0, y + h)
        g.add_color_stop_rgba(0, tint[0], tint[1], tint[2], 0.0)
        g.add_color_stop_rgba(0.5, tint[0], tint[1], tint[2], alpha)
        g.add_color_stop_rgba(1, tint[0], tint[1], tint[2], 0.0)
        ctx.set_source(g)
        ctx.rectangle(ox - 40, y - h, W * 1.0 + 80, 2 * h)
        ctx.fill()


# ---------------------------------------------------------------- lớp trời
def _sky(ctx, W, H, cfg):
    g = cairo.LinearGradient(0, 0, 0, H)
    top, bot = _hex(cfg["top"]), _hex(cfg["bot"])
    g.add_color_stop_rgb(0, *top)
    g.add_color_stop_rgb(1, *bot)
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()
    sx, sy = cfg["sun"][0] * W, cfg["sun"][1] * H
    r = 0.045 * H
    sc = _hex(cfg["sun_col"])
    rg = cairo.RadialGradient(sx, sy, 2, sx, sy, r * 4.5)
    rg.add_color_stop_rgba(0, sc[0], sc[1], sc[2], 0.8)
    rg.add_color_stop_rgba(1, sc[0], sc[1], sc[2], 0.0)
    ctx.set_source(rg)
    ctx.arc(sx, sy, r * 4.5, 0, math.tau)
    ctx.fill()
    _poly(ctx, [(sx + r * math.cos(a), sy + r * math.sin(a)) for a in
                [i * math.tau / 20 for i in range(20)]], sc)


# ---------------------------------------------------------------- lớp xa
def _far(ctx, W, H, off, cfg, t):
    hz = H * 0.52
    step = max(6.0, W / 90.0)
    pts = [(-40.0, hz + 4)]
    x = -40.0
    while x <= W + 40:
        y = hz - H * (0.10 + 0.18 * (0.5 + 0.5 * _wave(x + off, 0)))
        pts.append((x, y))
        x += step
    pts.append((W + 40.0, hz + 4))
    _poly(ctx, pts, _atm((0.50, 0.56, 0.60), cfg, 0.9))
    _mist(ctx, W, hz - H * 0.04, H * 0.10, 0.55 * cfg["fog"] + 0.1, t, cfg)


# ---------------------------------------------------------------- lớp giữa
def _top_y(x, off, W, H, hz):
    cx = W * 0.5
    d = min(1.0, abs(x - cx) / (0.5 * W))
    return hz - H * (0.02 + 0.70 * d ** 1.2) + H * 0.05 * _wave(x + off, 1)


def _tower(ctx, x, y, s, cfg):
    """Chòi canh gỗ trên đỉnh vách, s = tỉ lệ."""
    wood = _atm((0.29, 0.20, 0.13), cfg, 0.0)
    roof = _atm((0.23, 0.19, 0.17), cfg, 0.0)
    _poly(ctx, [(x - 10 * s, y), (x + 10 * s, y), (x + 9 * s, y - 40 * s), (x - 9 * s, y - 40 * s)],
          wood, line=OUTLINE, lw=1.2)
    _poly(ctx, [(x - 16 * s, y - 40 * s), (x + 16 * s, y - 40 * s), (x, y - 56 * s)], roof, line=OUTLINE, lw=1.2)
    _poly(ctx, [(x - 6 * s, y - 14 * s), (x + 6 * s, y - 14 * s), (x + 6 * s, y - 24 * s), (x - 6 * s, y - 24 * s)],
          (0.10, 0.08, 0.06))
    _seg(ctx, (x, y - 56 * s), (x, y - 70 * s), 1.4, wood)


def _gate(ctx, gx, gy, H, cfg):
    k = H * 0.26 / 150.0
    ctx.save()
    ctx.translate(gx, gy)
    ctx.scale(k, k)
    ctx.set_line_width(1.0)
    stone = _atm((0.48, 0.45, 0.43), cfg, 0.0)
    wood = _atm((0.29, 0.20, 0.13), cfg, 0.0)
    roof = _atm((0.23, 0.19, 0.17), cfg, 0.0)
    gold = _atm(_hex(TRAN_GOLD), cfg, 0.0)
    red = _atm(_hex(TRAN_RED), cfg, 0.0)
    # tường đá thấp hai bên, nối vào vách núi
    _poly(ctx, [(-125, -40), (-48, -40), (-48, 0), (-125, 0)], stone, line=OUTLINE, lw=2)
    _poly(ctx, [(48, -40), (125, -40), (125, 0), (48, 0)], stone, line=OUTLINE, lw=2)
    _poly(ctx, [(-125, -40), (-48, -40), (-48, -36), (-125, -36)], _shade(stone, 1.15))
    _poly(ctx, [(48, -40), (125, -40), (125, -36), (48, -36)], _shade(stone, 1.15))
    # lỗ châu mai trên tường
    for x0 in (-112, -92, -72, 60, 80, 100):
        _poly(ctx, [(x0, -48), (x0 + 8, -48), (x0 + 8, -40), (x0, -40)], _shade(stone, 0.6))
    # cửa ải tối và trụ gỗ
    _poly(ctx, [(-40, -62), (40, -62), (40, 0), (-40, 0)], (0.12, 0.09, 0.07))
    _poly(ctx, [(-48, -70), (-38, -70), (-38, 0), (-48, 0)], wood, line=OUTLINE, lw=1.5)
    _poly(ctx, [(38, -70), (48, -70), (48, 0), (38, 0)], wood, line=OUTLINE, lw=1.5)
    # mái ngói cong hai tầng
    _poly(ctx, [(-70, -70), (-46, -84), (-18, -98), (18, -98), (46, -84), (70, -70), (52, -66), (-52, -66)],
          roof, line=OUTLINE, lw=1.8)
    _seg(ctx, (-18, -98), (18, -98), 2.5, _shade(roof, 1.6))
    _poly(ctx, [(-44, -84), (-22, -92), (22, -92), (44, -84), (40, -80), (-40, -80)], _shade(roof, 1.3))
    _seg(ctx, (-60, -70), (60, -70), 2.0, _shade(roof, 0.6))
    _poly(ctx, [(-56, -70), (56, -70), (56, -63), (-56, -63)], wood, line=OUTLINE, lw=1.2)
    # cờ đỏ viền vàng trên cổng
    _seg(ctx, (0, -98), (0, -152), 2.2, wood)
    _poly(ctx, [(0, -150), (26, -145), (24, -126), (0, -128)], red, line=OUTLINE, lw=1.0)
    _seg(ctx, (0, -150), (26, -145), 1.2, gold)
    _seg(ctx, (0, -128), (24, -126), 1.2, gold)
    ctx.restore()


def _mid(ctx, W, H, off, cfg, t):
    hz = H * 0.52
    cx = W * 0.5
    ld = cfg["side"]
    rock_base = _atm((0.36, 0.40, 0.44), cfg, 0.45)
    rock_lit = _atm((0.49, 0.54, 0.57), cfg, 0.45)
    rock_dk = _atm((0.24, 0.28, 0.31), cfg, 0.45)
    floor = _atm((0.44, 0.49, 0.34), cfg, 0.55)
    _poly(ctx, [(cx - 0.04 * W, hz), (cx + 0.04 * W, hz), (cx + 0.40 * W, H + 10), (cx - 0.40 * W, H + 10)], floor)
    _mist(ctx, W, hz + H * 0.02, H * 0.05, 0.6 * cfg["fog"], t, cfg)
    for s in (-1, 1):
        outer = -40.0 if s < 0 else W + 40.0
        inner = cx + s * 0.04 * W
        x_bot = cx + s * 0.40 * W
        n = max(8, int(abs(inner - outer) / max(6.0, W / 90.0)))
        xs = [outer + (inner - outer) * i / n for i in range(n + 1)]
        pts = [(x, _top_y(x, off, W, H, hz)) for x in xs] + [(x_bot, H + 10), (outer, H + 10)]
        _poly(ctx, pts, rock_base)
        ctx.save()
        _path(ctx, pts)
        ctx.clip()
        for u, wf in _SPURS[s]:
            sx = cx + s * (0.04 + 0.40 * u) * W - off
            py = _top_y(sx, off, W, H, hz)
            hw = wf * W
            _facet(ctx, (sx, py), (sx - hw, H + 10), (sx + hw, H + 10), ld, rock_lit, rock_dk)
        ctx.restore()
        # chòi canh trên đỉnh vách
        tx = cx + s * 0.20 * W - off * 0.5
        _tower(ctx, tx, _top_y(tx, off, W, H, hz) + 4, 0.9 + 0.1 * (s > 0), cfg)
    _gate(ctx, cx - off, hz + H * 0.05, H, cfg)


# ---------------------------------------------------------------- tiền cảnh
def _pine(ctx, x, y, h, cfg):
    dk = _atm((0.18, 0.29, 0.20), cfg, 0.0)
    lt = _atm((0.31, 0.43, 0.27), cfg, 0.0)
    trunk = _atm((0.29, 0.20, 0.13), cfg, 0.0)
    _shadow(ctx, x, y, h * 0.16, cfg)
    _poly(ctx, [(x - 3, y), (x + 3, y), (x + 3, y - h * 0.28), (x - 3, y - h * 0.28)], trunk, line=OUTLINE, lw=1.2)
    for i in range(3):
        ty = y - h * (0.28 + 0.24 * i)
        apex = (x, ty - h * 0.34)
        hw = h * (0.30 - 0.07 * i)
        _facet(ctx, apex, (x - hw, ty), (x + hw, ty), cfg["side"], lt, dk, line=OUTLINE)


def _rock(ctx, x, y, w, cfg):
    """Tảng đá: elip sáng ở phía nguồn sáng, mặt tối đổ về phía đối diện."""
    lt = _atm((0.55, 0.58, 0.60), cfg, 0.0)
    dk = _atm((0.30, 0.33, 0.36), cfg, 0.0)
    _shadow(ctx, x, y, w, cfg)
    hx = x - cfg["side"] * 0.25 * w
    ctx.save()
    ctx.translate(x, y - w * 0.45)
    ctx.scale(w, w * 0.5)
    ctx.arc(0, 0, 1.0, 0, math.tau)
    ctx.restore()
    _col(ctx, dk)
    ctx.fill_preserve()
    ctx.set_line_width(1.2)
    _col(ctx, OUTLINE)
    ctx.stroke()
    ctx.save()
    ctx.translate(hx, y - w * 0.55)
    ctx.scale(w * 0.6, w * 0.3)
    ctx.arc(0, 0, 1.0, 0, math.tau)
    ctx.restore()
    _col(ctx, lt)
    ctx.fill()


def _fence(ctx, W, H, cfg):
    """Hàng rào tre hai bên đường, nằm sát tiền cảnh."""
    bamboo = _atm((0.62, 0.62, 0.36), cfg, 0.0)
    hz = H * 0.52
    for s in (-1, 1):
        for i in range(1, 9):
            u = i / 9.0
            x0 = W * 0.5 + s * (0.06 + 0.40 * u) * W
            y0 = hz + 0.06 * H + u * (H - hz - 0.06 * H) * 0.92
            h = 6 + 22 * u
            _seg(ctx, (x0, y0), (x0, y0 - h), 1.6 + 2 * u, bamboo)
        for k in (0.35, 0.75):
            ua = 0.2 + 0.7 * k
            ya = hz + 0.06 * H + ua * (H - hz - 0.06 * H) * 0.92
            xa = W * 0.5 + s * (0.06 + 0.40 * ua) * W
            xb = W * 0.5 + s * (0.06 + 0.40 * (ua + 0.07)) * W
            yb = hz + 0.06 * H + (ua + 0.07) * (H - hz - 0.06 * H) * 0.92
            _seg(ctx, (xa, ya - 6 - 12 * ua), (xb, yb - 6 - 12 * (ua + 0.07)), 1.4, _shade(bamboo, 0.8))


def _near(ctx, W, H, off, cfg, t):
    hz = H * 0.52
    cx = W * 0.5
    grass = _atm((0.43, 0.54, 0.31), cfg, 0.0)
    earth = _atm((0.54, 0.46, 0.32), cfg, 0.0)
    road = _atm((0.73, 0.61, 0.42), cfg, 0.0)
    rut = _atm((0.55, 0.44, 0.28), cfg, 0.0)
    stone = _atm((0.52, 0.50, 0.46), cfg, 0.0)
    # nền đất trung tính dưới đường để không lộ màu lạ ở mép
    _poly(ctx, [(-40, H * 0.84), (W + 40, H * 0.84), (W + 40, H + 10), (-40, H + 10)], grass)
    _poly(ctx, [(-40, H * 0.93), (W + 40, H * 0.93), (W + 40, H + 10), (-40, H + 10)], earth)
    _poly(ctx, [(cx - 0.08 * W, hz + 0.05 * H), (cx + 0.08 * W, hz + 0.05 * H),
                (cx + 0.50 * W, H + 10), (cx - 0.50 * W, H + 10)], earth)
    _poly(ctx, [(cx - 0.06 * W, hz + 0.06 * H), (cx + 0.06 * W, hz + 0.06 * H),
                (cx + 0.46 * W, H + 10), (cx - 0.46 * W, H + 10)], road)
    for s in (-1, 1):
        _seg(ctx, (cx + s * 0.06 * W, hz + 0.06 * H), (cx + s * 0.46 * W, H), 2, rut)
    for u, v in _PEBBLES:
        px = cx + (u - 0.5) * 0.8 * W
        py = hz + 0.06 * H + v * (H - hz - 0.06 * H)
        if abs(px - cx) < 0.46 * W * (py - hz) / (H - hz) + 2:
            c = stone if int(u * 10) % 2 else rut
            _poly(ctx, [(px - 2, py), (px + 2, py - 1), (px + 3, py + 1), (px, py + 2)], c)
    _fence(ctx, W, H, cfg)
    _mist(ctx, W, H * 0.86, H * 0.05, 0.25 * cfg["fog"], t, cfg)
    P = 2.4 * W
    for wx, h, _ in _TREES:
        base = ((wx * W - off) % P)
        for cand in (base - P, base, base + P):
            if -150 < cand < W + 150 and not (0.22 * W < cand < 0.78 * W):
                _pine(ctx, cand, H * 0.92, h * H, cfg)
    for wx, wf in _ROCKS:
        base = ((wx * W - off) % P)
        for cand in (base - P, base, base + P):
            if -150 < cand < W + 150 and not (0.24 * W < cand < 0.76 * W):
                _rock(ctx, cand, H * 0.97, wf * W, cfg)


# ---------------------------------------------------------------- API
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh Ải Chi Lăng. layer: sky|far|mid|near|all. cam_x: độ lệch máy (m).
    tod: dawn|morning|noon|dusk|night. Thị sai: far 5%, mid 25%, near 100%."""
    cfg = TOD.get(tod, TOD["morning"])
    names = META["layers"] if layer == "all" else [layer]
    for name in names:
        off = cam_x * PX_PER_M * PARALLAX.get(name, 0.0)
        ctx.save()
        ctx.set_antialias(cairo.ANTIALIAS_BEST)
        if name == "sky":
            _sky(ctx, W, H, cfg)
        elif name == "far":
            _far(ctx, W, H, off, cfg, t)
        elif name == "mid":
            _mid(ctx, W, H, off, cfg, t)
        elif name == "near":
            _near(ctx, W, H, off, cfg, t)
        ctx.restore()
