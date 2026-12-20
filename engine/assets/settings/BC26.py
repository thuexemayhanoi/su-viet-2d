# -*- coding: utf-8 -*-
"""BC26 — Ải Chi Lăng (thung lũng hẹp), preset mountain_pass, phim P15, sương sớm.
Bối cảnh cắt giấy 2D bằng cairo: trời, núi xa, hai vách đá kẹp đường hẹp có cổng ải,
chòi canh, hàng rào tre, chông, trống, đuốc, cây thông, bụi cây, đá và đường đất.
Vùng giữa dưới (40–90% chiều cao) để trống cho nhân vật."""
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
                    shadow=0.9, fog=0.55, dim=0.82, tint="#c9b6b0", lamp=0.5),
    "morning": dict(top="#7fa6c9", bot="#e9f0f0", sun=(0.22, 0.30), sun_col="#fff1c4", side=-1,
                    shadow=0.6, fog=0.60, dim=1.0, tint="#d8e4e6", lamp=0.0),
    "noon":    dict(top="#5f9ad6", bot="#dbe9f2", sun=(0.50, 0.08), sun_col="#fffbe8", side=0,
                    shadow=0.15, fog=0.20, dim=1.04, tint="#e6eef2", lamp=0.0),
    "dusk":    dict(top="#4a3d68", bot="#f07f4f", sun=(0.88, 0.40), sun_col="#ffa060", side=1,
                    shadow=1.0, fog=0.40, dim=0.86, tint="#c79a92", lamp=0.8),
    "night":   dict(top="#0b1326", bot="#26334f", sun=(0.82, 0.22), sun_col="#cfdcff", side=1,
                    shadow=0.7, fog=0.25, dim=0.45, tint="#3a4a66", lamp=1.0),
}

_RNG = random.Random(1427)
_FREQ = [tuple(_RNG.uniform(lo, hi) for lo, hi in ((0.0025, 0.006), (0.007, 0.013), (0.015, 0.03)))
         + tuple(_RNG.uniform(0, math.tau) for _ in range(3)) for _ in range(2)]
_SPURS = {s: [(_RNG.uniform(0.0, 1.0), _RNG.uniform(0.05, 0.11)) for _ in range(9)] for s in (-1, 1)}
_TREES = [(_RNG.uniform(0.0, 2.4), _RNG.uniform(0.45, 0.85), _RNG.uniform(0.0, 1.0)) for _ in range(14)]
_ROCKS = [(_RNG.uniform(0.0, 2.4), _RNG.uniform(0.03, 0.06)) for _ in range(12)]
_BUSH = [(_RNG.uniform(0.0, 2.4), _RNG.uniform(0.03, 0.06)) for _ in range(14)]
_PEBBLES = [(_RNG.uniform(0.0, 1.0), _RNG.uniform(0.0, 1.0)) for _ in range(40)]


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
    c = _mix(c, _hex(cfg["tint"]), cfg["fog"] * depth)
    return _shade(c, cfg["dim"])


def _facet(ctx, apex, bl, br, side, lit, dk, line=None):
    mx = apex[0] if side != 0 else apex[0] + 0.5 * (br[0] - apex[0])
    mid = (mx, bl[1])
    if side == 1:
        L, D = (apex, mid, br), (apex, bl, mid)
    else:
        L, D = (apex, bl, mid), (apex, mid, br)
    _poly(ctx, list(L), lit, line=line, lw=1.0)
    _poly(ctx, list(D), dk, line=line, lw=1.0)


def _shadow(ctx, x, y, w, cfg):
    dx = -cfg["side"] * cfg["shadow"] * w * 1.2
    _poly(ctx, [(x - w, y), (x + w, y), (x + w + dx, y + 6), (x - w + dx, y + 6)],
          (0.10, 0.08, 0.06), a=0.5)


def _glow(ctx, x, y, r, cfg, k=1.0):
    """Ánh đèn/đuốc phát sáng khi sáng sớm, chiều, đêm."""
    a = cfg["lamp"] * k
    if a <= 0.01:
        return
    g = cairo.RadialGradient(x, y, 1, x, y, r)
    g.add_color_stop_rgba(0, 1.0, 0.78, 0.35, 0.75 * a)
    g.add_color_stop_rgba(1, 1.0, 0.6, 0.2, 0.0)
    ctx.set_source(g)
    ctx.arc(x, y, r, 0, math.tau)
    ctx.fill()


def _wave(x, k):
    a, b, c, pa, pb, pc = _FREQ[k]
    return 0.55 * math.sin(x * a + pa) + 0.3 * math.sin(x * b + pb) + 0.15 * math.sin(x * c + pc)


def _mist(ctx, W, y, h, alpha, t, cfg):
    tint = _hex(cfg["tint"])
    g = cairo.LinearGradient(0, y - h, 0, y + h)
    g.add_color_stop_rgba(0, tint[0], tint[1], tint[2], 0.0)
    g.add_color_stop_rgba(0.5, tint[0], tint[1], tint[2], alpha)
    g.add_color_stop_rgba(1, tint[0], tint[1], tint[2], 0.0)
    ctx.set_source(g)
    ctx.rectangle(-10, y - h, W + 20, 2 * h)
    ctx.fill()
    # vài dải sương trôi chậm
    d = (t * 14.0) % W
    for i in range(3):
        x = (d + i * W / 3.0) % (W + 200) - 100
        ctx.save()
        ctx.translate(x, y + (i - 1) * h * 0.25)
        ctx.scale(1.0, 0.12)
        ctx.arc(0, 0, W * 0.11, 0, math.tau)
        ctx.restore()
        _col(ctx, tint, alpha * 0.5)
        ctx.fill()


def _sky(ctx, W, H, cfg):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *_hex(cfg["top"]))
    g.add_color_stop_rgb(1, *_hex(cfg["bot"]))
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


def _far(ctx, W, H, off, cfg, t):
    hz = H * 0.52
    step = max(8.0, W / 70.0)
    pts = [(-40.0, hz + 4)]
    x = -40.0
    while x <= W + 40:
        pts.append((x, hz - H * (0.10 + 0.18 * (0.5 + 0.5 * _wave(x + off, 0)))))
        x += step
    pts.append((W + 40.0, hz + 4))
    _poly(ctx, pts, _atm((0.50, 0.56, 0.60), cfg, 0.9))
    _mist(ctx, W, hz - H * 0.04, H * 0.10, 0.55 * cfg["fog"] + 0.1, t, cfg)


def _top_y(x, off, W, H, hz):
    d = min(1.0, abs(x - W * 0.5) / (0.5 * W))
    return hz - H * (0.02 + 0.70 * d ** 1.2) + H * 0.05 * _wave(x + off, 1)


def _lantern(ctx, x, y, s, cfg):
    _seg(ctx, (x, y - 8 * s), (x, y - 2 * s), 1.0, OUTLINE)
    _poly(ctx, [(x - 4 * s, y - 2 * s), (x + 4 * s, y - 2 * s), (x + 5 * s, y + 8 * s), (x - 5 * s, y + 8 * s)],
          _mix(_atm(_hex(TRAN_RED), cfg, 0.0), (1.0, 0.7, 0.3), cfg["lamp"] * 0.6), line=OUTLINE, lw=0.8)
    _glow(ctx, x, y + 3 * s, 14 * s, cfg)


def _tower(ctx, x, y, s, cfg):
    wood = _atm((0.29, 0.20, 0.13), cfg, 0.0)
    roof = _atm((0.23, 0.19, 0.17), cfg, 0.0)
    _poly(ctx, [(x - 10 * s, y), (x + 10 * s, y), (x + 9 * s, y - 40 * s), (x - 9 * s, y - 40 * s)],
          wood, line=OUTLINE, lw=1.2)
    _poly(ctx, [(x + 2 * s, y), (x + 10 * s, y), (x + 9 * s, y - 40 * s), (x + 2 * s, y - 40 * s)],
          _shade(wood, 0.7))
    _poly(ctx, [(x - 16 * s, y - 40 * s), (x + 16 * s, y - 40 * s), (x, y - 56 * s)], roof, line=OUTLINE, lw=1.2)
    _poly(ctx, [(x - 6 * s, y - 14 * s), (x + 6 * s, y - 14 * s), (x + 6 * s, y - 24 * s), (x - 6 * s, y - 24 * s)],
          _mix((0.10, 0.08, 0.06), (1.0, 0.7, 0.3), cfg["lamp"] * 0.7))
    _seg(ctx, (x, y - 56 * s), (x, y - 70 * s), 1.4, wood)


def _gate(ctx, gx, gy, H, cfg):
    k = H * 0.30 / 150.0
    ctx.save()
    ctx.translate(gx, gy)
    ctx.scale(k, k)
    stone = _atm((0.48, 0.45, 0.43), cfg, 0.0)
    wood = _atm((0.29, 0.20, 0.13), cfg, 0.0)
    roof = _atm((0.23, 0.19, 0.17), cfg, 0.0)
    gold = _atm(_hex(TRAN_GOLD), cfg, 0.0)
    red = _atm(_hex(TRAN_RED), cfg, 0.0)
    sd = cfg["side"]
    for sgn in (-1, 1):
        x0, x1 = (-125, -48) if sgn < 0 else (48, 125)
        _poly(ctx, [(x0, -40), (x1, -40), (x1, 0), (x0, 0)], stone, line=OUTLINE, lw=2)
        _poly(ctx, [(x0, -40), (x1, -40), (x1, -36), (x0, -36)], _shade(stone, 1.18))
        for yy in (-27, -14):  # mạch gạch đá
            _seg(ctx, (x0, yy), (x1, yy), 0.8, _shade(stone, 0.6))
        for i in range(5):
            bx = x0 + 8 + i * 16 + (8 if int(i) % 2 else 0)
            _seg(ctx, (bx, -36), (bx, -27), 0.8, _shade(stone, 0.6))
            _seg(ctx, (bx + 6, -27), (bx + 6, -14), 0.8, _shade(stone, 0.6))
        # mặt tối phía xa nguồn sáng
        if sd * sgn <= 0:
            _poly(ctx, [(x0, -36), (x1, -36), (x1, 0), (x0, 0)], (0.05, 0.04, 0.05), a=0.12 * cfg["shadow"] + 0.05)
    for x0 in (-112, -92, -72, 60, 80, 100):
        _poly(ctx, [(x0, -48), (x0 + 8, -48), (x0 + 8, -40), (x0, -40)], _shade(stone, 0.7), line=OUTLINE, lw=0.8)
    _poly(ctx, [(-40, -62), (40, -62), (40, 0), (-40, 0)], (0.12, 0.09, 0.07))
    for dx in (-24, -8, 8, 24):  # ván cửa mở, thấy hậu cảnh tối
        _seg(ctx, (dx, -60), (dx, 0), 0.8, (0.2, 0.15, 0.1), 0.6)
    _poly(ctx, [(-48, -70), (-38, -70), (-38, 0), (-48, 0)], wood, line=OUTLINE, lw=1.5)
    _poly(ctx, [(38, -70), (48, -70), (48, 0), (38, 0)], wood, line=OUTLINE, lw=1.5)
    _poly(ctx, [(-56, -4), (56, -4), (62, 4), (-62, 4)], _shade(stone, 1.1), line=OUTLINE, lw=1.2)  # bậc đá
    # mái ngói hai tầng
    _poly(ctx, [(-56, -70), (56, -70), (56, -63), (-56, -63)], wood, line=OUTLINE, lw=1.2)
    _poly(ctx, [(-70, -70), (-46, -84), (-18, -98), (18, -98), (46, -84), (70, -70), (52, -66), (-52, -66)],
          roof, line=OUTLINE, lw=1.8)
    for i in range(7):
        xx = -54 + i * 18
        _seg(ctx, (xx, -68), (xx * 0.6, -92 + abs(xx) * 0.1), 0.9, _shade(roof, 0.65))
    _poly(ctx, [(-44, -84), (-22, -92), (22, -92), (44, -84), (40, -80), (-40, -80)], _shade(roof, 1.3))
    _poly(ctx, [(-26, -98), (26, -98), (14, -112), (-14, -112)], roof, line=OUTLINE, lw=1.5)  # tầng trên
    _seg(ctx, (-14, -112), (14, -112), 2.5, _shade(roof, 1.6))
    _lantern(ctx, -34, -60, 1.0, cfg)
    _lantern(ctx, 34, -60, 1.0, cfg)
    _seg(ctx, (0, -112), (0, -158), 2.2, wood)
    _poly(ctx, [(0, -156), (26, -151), (24, -132), (0, -134)], red, line=OUTLINE, lw=1.0)
    _seg(ctx, (0, -156), (26, -151), 1.2, gold)
    _seg(ctx, (0, -134), (24, -132), 1.2, gold)
    _poly(ctx, [(9, -146), (12, -142), (16, -146), (12, -149)], gold)  # ngôi sao nhỏ trên cờ
    ctx.restore()


def _mid(ctx, W, H, off, cfg, t):
    hz = H * 0.52
    cx = W * 0.5
    ld = cfg["side"]
    rock_base = _atm((0.36, 0.40, 0.44), cfg, 0.45)
    rock_lit = _atm((0.49, 0.54, 0.57), cfg, 0.45)
    rock_dk = _atm((0.24, 0.28, 0.31), cfg, 0.45)
    floor = _atm((0.44, 0.49, 0.34), cfg, 0.55)
    # nền kín toàn bề ngang: không còn kẽ hở lộ trời
    _poly(ctx, [(-40, hz), (W + 40, hz), (W + 40, H + 10), (-40, H + 10)], floor)
    _mist(ctx, W, hz + H * 0.02, H * 0.05, 0.6 * cfg["fog"], t, cfg)
    for s in (-1, 1):
        outer = -40.0 if s < 0 else W + 40.0
        inner = cx + s * 0.04 * W
        x_bot = cx + s * 0.40 * W
        n = max(8, int(abs(inner - outer) / max(8.0, W / 70.0)))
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
            _seg(ctx, (sx, py), (sx - ld * hw * 0.5, py + (H - py) * 0.5), 1.0, _shade(rock_dk, 0.6), 0.7)
        # vách phía sau nguồn sáng tối hơn
        if s != ld:
            _poly(ctx, pts, (0.03, 0.03, 0.06), a=0.14 * cfg["shadow"])
        ctx.restore()
        tx = cx + s * 0.20 * W - off * 0.5
        _tower(ctx, tx, _top_y(tx, off, W, H, hz) + 4, 0.9 + 0.1 * (s > 0), cfg)
    _gate(ctx, cx - off, hz + H * 0.05, H, cfg)


def _pine(ctx, x, y, h, cfg):
    dk = _atm((0.18, 0.29, 0.20), cfg, 0.0)
    lt = _atm((0.31, 0.43, 0.27), cfg, 0.0)
    trunk = _atm((0.29, 0.20, 0.13), cfg, 0.0)
    _shadow(ctx, x, y, h * 0.16, cfg)
    _poly(ctx, [(x - 4, y), (x + 4, y), (x + 2.5, y - h * 0.28), (x - 2.5, y - h * 0.28)], trunk, line=OUTLINE, lw=1.2)
    _seg(ctx, (x + 1.5, y), (x + 1, y - h * 0.26), 1.5, _shade(trunk, 0.65))
    for i in range(4):
        ty = y - h * (0.24 + 0.19 * i)
        apex = (x, ty - h * 0.30)
        hw = h * (0.30 - 0.055 * i)
        _facet(ctx, apex, (x - hw, ty), (x + hw, ty), cfg["side"], lt, dk, line=OUTLINE)
        _seg(ctx, (x - hw * 0.8, ty - 2), (x + hw * 0.8, ty - 2), 1.0, _shade(dk, 0.6), 0.6)


def _bush(ctx, x, y, w, cfg):
    dk = _atm((0.20, 0.34, 0.20), cfg, 0.0)
    lt = _atm((0.36, 0.50, 0.28), cfg, 0.0)
    _shadow(ctx, x, y, w, cfg)
    for dx, r in ((-0.5, 0.55), (0.45, 0.5), (0.0, 0.7)):
        _col(ctx, dk)
        ctx.arc(x + dx * w, y - r * w * 0.6, r * w, 0, math.tau)
        ctx.fill_preserve()
        ctx.set_line_width(1.0)
        _col(ctx, OUTLINE)
        ctx.stroke()
    _col(ctx, lt)
    ctx.arc(x - cfg["side"] * 0.2 * w, y - 0.75 * w, 0.45 * w, 0, math.tau)
    ctx.fill()


def _rock(ctx, x, y, w, cfg):
    lt = _atm((0.55, 0.58, 0.60), cfg, 0.0)
    dk = _atm((0.30, 0.33, 0.36), cfg, 0.0)
    _shadow(ctx, x, y, w, cfg)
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
    ctx.translate(x - cfg["side"] * 0.25 * w, y - w * 0.55)
    ctx.scale(w * 0.6, w * 0.3)
    ctx.arc(0, 0, 1.0, 0, math.tau)
    ctx.restore()
    _col(ctx, lt)
    ctx.fill()


def _torch(ctx, x, y, s, cfg):
    wood = _atm((0.29, 0.20, 0.13), cfg, 0.0)
    _seg(ctx, (x, y), (x, y - 34 * s), 3 * s, wood)
    _seg(ctx, (x, y - 34 * s), (x, y - 38 * s), 4.5 * s, OUTLINE)
    _glow(ctx, x, y - 42 * s, 38 * s, cfg, 1.0 if cfg["lamp"] > 0 else 0.0)
    _poly(ctx, [(x - 4 * s, y - 38 * s), (x + 4 * s, y - 38 * s), (x, y - 52 * s)], (1.0, 0.55, 0.15), line=OUTLINE, lw=0.8)
    _poly(ctx, [(x - 2 * s, y - 38 * s), (x + 2 * s, y - 38 * s), (x, y - 46 * s)], (1.0, 0.9, 0.4))


def _stakes(ctx, x, y, s, cfg):
    """Hàng chông tre nhọn chắn đường."""
    b = _atm((0.62, 0.58, 0.34), cfg, 0.0)
    for i in range(4):
        xx = x + i * 9 * s
        _poly(ctx, [(xx - 2.5 * s, y), (xx + 2.5 * s, y), (xx + 0.5 * s * (i % 2), y - 22 * s - (i % 2) * 5 * s)],
              b, line=OUTLINE, lw=1.0)


def _drum(ctx, x, y, s, cfg):
    red = _atm(_hex(TRAN_RED), cfg, 0.0)
    wood = _atm((0.40, 0.27, 0.16), cfg, 0.0)
    _shadow(ctx, x, y, 16 * s, cfg)
    _poly(ctx, [(x - 14 * s, y), (x + 14 * s, y), (x + 16 * s, y - 14 * s), (x - 16 * s, y - 14 * s)], red, line=OUTLINE, lw=1.2)
    _poly(ctx, [(x + 2 * s, y), (x + 14 * s, y), (x + 16 * s, y - 14 * s), (x + 2 * s, y - 14 * s)], _shade(red, 0.7))
    ctx.save()
    ctx.translate(x, y - 14 * s)
    ctx.scale(16 * s, 5 * s)
    ctx.arc(0, 0, 1, 0, math.tau)
    ctx.restore()
    _col(ctx, _atm((0.85, 0.72, 0.5), cfg, 0.0))
    ctx.fill_preserve()
    ctx.set_line_width(1.0)
    _col(ctx, OUTLINE)
    ctx.stroke()
    _seg(ctx, (x - 8 * s, y), (x - 10 * s, y + 4 * s), 2, wood)
    _seg(ctx, (x + 8 * s, y), (x + 10 * s, y + 4 * s), 2, wood)


def _fence(ctx, W, H, cfg):
    bamboo = _atm((0.62, 0.62, 0.36), cfg, 0.0)
    hz = H * 0.52
    y_a = hz + 0.06 * H
    for s in (-1, 1):
        for i in range(1, 9):
            u = i / 9.0
            x0 = W * 0.5 + s * (0.06 + 0.40 * u) * W
            y0 = y_a + u * (H - y_a) * 0.92
            h = 6 + 22 * u
            _seg(ctx, (x0, y0), (x0, y0 - h), 1.6 + 2 * u, bamboo)
            _seg(ctx, (x0 + 0.6 * u, y0), (x0 + 0.6 * u, y0 - h), 0.6 + 0.8 * u, _shade(bamboo, 0.7))
        for k in (0.35, 0.75):
            ua = 0.2 + 0.7 * k
            ya = y_a + ua * (H - y_a) * 0.92
            xa = W * 0.5 + s * (0.06 + 0.40 * ua) * W
            xb = W * 0.5 + s * (0.06 + 0.40 * (ua + 0.07)) * W
            yb = y_a + (ua + 0.07) * (H - y_a) * 0.92
            _seg(ctx, (xa, ya - 6 - 12 * ua), (xb, yb - 6 - 12 * (ua + 0.07)), 1.4, _shade(bamboo, 0.8))


def _near(ctx, W, H, off, cfg, t):
    hz = H * 0.52
    cx = W * 0.5
    grass = _atm((0.43, 0.54, 0.31), cfg, 0.0)
    earth = _atm((0.54, 0.46, 0.32), cfg, 0.0)
    road = _atm((0.73, 0.61, 0.42), cfg, 0.0)
    rut = _atm((0.55, 0.44, 0.28), cfg, 0.0)
    stone = _atm((0.52, 0.50, 0.46), cfg, 0.0)
    y_a = hz + 0.06 * H
    _poly(ctx, [(-40, H * 0.84), (W + 40, H * 0.84), (W + 40, H + 10), (-40, H + 10)], grass)
    _poly(ctx, [(-40, H * 0.93), (W + 40, H * 0.93), (W + 40, H + 10), (-40, H + 10)], earth)
    _poly(ctx, [(cx - 0.08 * W, hz + 0.05 * H), (cx + 0.08 * W, hz + 0.05 * H),
                (cx + 0.50 * W, H + 10), (cx - 0.50 * W, H + 10)], earth)
    _poly(ctx, [(cx - 0.06 * W, y_a), (cx + 0.06 * W, y_a),
                (cx + 0.46 * W, H + 10), (cx - 0.46 * W, H + 10)], road)
    # bóng vách núi đổ lên đường (phía đối diện nguồn sáng) + ánh sáng ấm phía mặt trời
    sd = cfg["side"]
    if sd != 0:
        e = -sd
        _poly(ctx, [(cx + e * 0.06 * W, y_a), (cx + e * 0.06 * W + (-sd) * 0.0 + e * -0.05 * W * 0, y_a),
                    (cx + e * 0.46 * W - e * 0.30 * W, H + 10), (cx + e * 0.46 * W, H + 10)],
              (0.05, 0.04, 0.08), a=0.16 + 0.2 * cfg["shadow"] * 0.5)
        sc = _hex(cfg["sun_col"])
        _poly(ctx, [(cx, y_a), (cx + sd * 0.06 * W, y_a), (cx + sd * 0.46 * W, H + 10), (cx, H + 10)], sc, a=0.08)
    for s in (-1, 1):
        _seg(ctx, (cx + s * 0.06 * W, y_a), (cx + s * 0.46 * W, H), 2, rut)
    for u, v in _PEBBLES:
        px = cx + (u - 0.5) * 0.8 * W
        py = y_a + v * (H - y_a)
        if abs(px - cx) < 0.46 * W * (py - hz) / (H - hz) + 2:
            c = stone if int(u * 10) % 2 else rut
            _poly(ctx, [(px - 2, py), (px + 2, py - 1), (px + 3, py + 1), (px, py + 2)], c)
    _fence(ctx, W, H, cfg)
    # đạo cụ bên đường: chông, trống, đuốc
    _stakes(ctx, cx - 0.27 * W, H * 0.80, 1.0, cfg)
    _stakes(ctx, cx + 0.19 * W, H * 0.80, 1.0, cfg)
    _drum(ctx, cx + 0.31 * W, H * 0.86, 1.0, cfg)
    _torch(ctx, cx - 0.12 * W, y_a + 0.02 * H, 0.7, cfg)
    _torch(ctx, cx + 0.12 * W, y_a + 0.02 * H, 0.7, cfg)
    _mist(ctx, W, H * 0.86, H * 0.05, 0.25 * cfg["fog"], t, cfg)
    P = 2.4 * W
    for wx, h, _ in _TREES:
        base = ((wx * W - off) % P)
        for cand in (base - P, base, base + P):
            if -150 < cand < W + 150 and not (0.22 * W < cand < 0.78 * W):
                _pine(ctx, cand, H * 0.92, h * H, cfg)
    for wx, wf in _BUSH:
        base = ((wx * W - off) % P)
        for cand in (base - P, base, base + P):
            if -150 < cand < W + 150 and not (0.2 * W < cand < 0.8 * W):
                _bush(ctx, cand, H * 0.95, wf * W, cfg)
    for wx, wf in _ROCKS:
        base = ((wx * W - off) % P)
        for cand in (base - P, base, base + P):
            if -150 < cand < W + 150 and not (0.24 * W < cand < 0.76 * W):
                _rock(ctx, cand, H * 0.97, wf * W, cfg)


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh Ải Chi Lăng. layer: sky|far|mid|near|all. tod: dawn|morning|noon|dusk|night."""
    cfg = TOD.get(tod, TOD["morning"])
    names = META["layers"] if layer == "all" else [layer]
    for name in names:
        off = cam_x * PX_PER_M * PARALLAX.get(name, 0.0)
        ctx.save()
        if name == "sky":
            _sky(ctx, W, H, cfg)
        elif name == "far":
            _far(ctx, W, H, off, cfg, t)
        elif name == "mid":
            _mid(ctx, W, H, off, cfg, t)
        elif name == "near":
            _near(ctx, W, H, off, cfg, t)
        ctx.restore()
