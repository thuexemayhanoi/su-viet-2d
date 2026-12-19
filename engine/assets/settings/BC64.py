# -*- coding: utf-8 -*-
"""Bối cảnh 'Lê Hoa (biên giới Vân Nam)': đèo núi cao, phong cách cắt giấy có chiều sâu.

Chỉ dùng math, random và ctx của cairo. Không đọc file, không mạng, không random toàn cục.
Địa hình/cây/đá được sinh một lần khi nạp module bằng random.Random(seed) cố định."""
import math
import random
import cairo

META = {"id": "BC64", "ten": "Lê Hoa (biên giới Vân Nam)", "layers": ["sky", "far", "mid", "near"]}

TAU = math.tau
OUTLINE = (0.20, 0.14, 0.10)
PARALLAX = {"sky": 0.01, "far": 0.05, "mid": 0.25, "near": 1.0}
HZ = 0.66
FAR_BASE = 0.70
MID_BASE = 0.80
GROUND = 0.90

TOD = {
    "dawn":    dict(top=(0.36, 0.42, 0.62), bot=(0.98, 0.74, 0.56), sun=(1.0, 0.72, 0.45),
                    sx=0.14, se=0.12, shadow=1.7, haze=(0.92, 0.72, 0.66), amb=0.80, stars=0.0),
    "morning": dict(top=(0.42, 0.64, 0.86), bot=(0.84, 0.92, 0.96), sun=(1.0, 0.96, 0.82),
                    sx=0.30, se=0.40, shadow=1.0, haze=(0.80, 0.87, 0.92), amb=1.0, stars=0.0),
    "noon":    dict(top=(0.30, 0.56, 0.88), bot=(0.72, 0.87, 0.98), sun=(1.0, 1.0, 0.94),
                    sx=0.50, se=0.92, shadow=0.35, haze=(0.78, 0.86, 0.93), amb=1.05, stars=0.0),
    "dusk":    dict(top=(0.30, 0.26, 0.50), bot=(0.96, 0.56, 0.36), sun=(1.0, 0.60, 0.30),
                    sx=0.86, se=0.14, shadow=1.8, haze=(0.70, 0.52, 0.52), amb=0.78, stars=0.2),
    "night":   dict(top=(0.03, 0.04, 0.10), bot=(0.10, 0.13, 0.24), sun=(0.78, 0.82, 0.96),
                    sx=0.72, se=-0.2, shadow=1.0, haze=(0.20, 0.24, 0.36), amb=0.36, stars=1.0),
}


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _amb(c, k):
    return tuple(max(0.0, min(1.0, v * k)) for v in c)


def _rgb(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _poly(ctx, pts, c, outline=False, lw=1.4, alpha=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _rgb(ctx, c, alpha)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _rgb(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _circ(ctx, x, y, r, c, alpha=1.0):
    ctx.arc(x, y, r, 0, TAU)
    _rgb(ctx, c, alpha)
    ctx.fill()


def _seg_line(ctx, p, q, c, w=1.6):
    ctx.move_to(*p); ctx.line_to(*q)
    ctx.set_line_width(w); _rgb(ctx, c); ctx.stroke()


def _shadow(ctx, x, yb, w, sgn, cfg, strength=0.35):
    """Bóng đổ dưới chân: hình thang dẹt lệch về phía ngược nguồn sáng."""
    dx = sgn * w * 0.6
    _poly(ctx, [(x - w * 0.5, yb), (x + w * 0.5, yb), (x + w * 0.5 + dx, yb + w * 0.10),
                (x - w * 0.5 + dx, yb + w * 0.10)], (0.08, 0.07, 0.06),
          alpha=strength * cfg["shadow"] * 0.5)


def _height(u, peaks, base, noise):
    h = base + sum(a * math.sin(TAU * f * u + p) for f, p, a in noise)
    for uc, hp, w in peaks:
        d = abs(u - uc)
        d = min(d, 1.0 - d)
        if d < w:
            h = max(h, hp * (1.0 - d / w) ** 1.25)
    return max(0.0, h)


def _profile(seed, npk, hr, wr, base, amp, n):
    r = random.Random(seed)
    peaks = [(r.random(), r.uniform(*hr), r.uniform(*wr)) for _ in range(npk)]
    noise = [(f, r.uniform(0, TAU), a) for f, a in ((3, amp), (7, amp * 0.5), (13, amp * 0.25))]
    samples = [(i / n, _height(i / n, peaks, base, noise)) for i in range(n)]
    return {"peaks": peaks, "noise": noise, "base": base, "samples": samples, "n": n}


FAR = _profile(11, 9, (0.30, 0.55), (0.10, 0.18), 0.06, 0.03, 240)
MID = _profile(23, 15, (0.09, 0.22), (0.05, 0.09), 0.04, 0.02, 240)

_r = random.Random(31)
TREES = [(_r.random(), _r.uniform(0.045, 0.085), _r.random(), _r.random() < 0.5) for _ in range(60)]
_r = random.Random(41)
NEAR_ITEMS = []
for i in range(16):
    edge = _r.random() * 0.14 if i % 2 else 0.86 + _r.random() * 0.14
    kind = "pine" if _r.random() < 0.6 else "rock"
    NEAR_ITEMS.append((edge, kind, _r.uniform(0.42, 0.72) if kind == "pine" else _r.uniform(0.25, 0.5),
                       _r.uniform(0.07, 0.12), _r.random(), _r.random() < 0.5))
GRASS = [(_r.random(), _r.uniform(GROUND + 0.03, 0.99), _r.uniform(0.012, 0.03)) for _ in range(110)]
_r = random.Random(51)
CLOUDS = [(_r.random(), _r.uniform(0.08, 0.38), _r.uniform(0.6, 1.3), _r.randint(3, 6)) for _ in range(9)]
_r = random.Random(61)
STARS = [(_r.random(), _r.uniform(0.0, 0.45), _r.uniform(0.6, 1.8)) for _ in range(90)]


def _sky(ctx, W, H, t, cam_x, cfg):
    hz = HZ * H
    g = cairo.LinearGradient(0, 0, 0, hz)
    g.add_color_stop_rgb(0.0, *cfg["top"])
    g.add_color_stop_rgb(1.0, *cfg["bot"])
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, hz + 1)
    ctx.fill()
    _rgb(ctx, cfg["bot"])
    ctx.rectangle(0, hz, W, H - hz)
    ctx.fill()
    if cfg["stars"] > 0:
        for x, y, r in STARS:
            _circ(ctx, x * W, y * H, r, (1, 1, 0.95), 0.7 * cfg["stars"])
    if cfg["se"] > 0.02:
        # mặt trời đặt cao hơn dãy núi xa để nguồn sáng đọc được
        sx = cfg["sx"] * W
        sy = H * (0.30 - 0.12 * cfg["se"]) if cfg["se"] > 0.5 else H * (0.36 - 0.10 * cfg["se"])
        r0 = 0.030 * H
        for i in range(3):
            _circ(ctx, sx, sy, r0 * (1 + i * 1.3), cfg["sun"], 0.14 - i * 0.04)
        _circ(ctx, sx, sy, r0, cfg["sun"], 1.0)
    elif cfg["stars"] > 0:
        _circ(ctx, 0.72 * W, 0.20 * H, 0.03 * H, (0.90, 0.92, 1.0), 0.95)
    per = 1.6 * W
    cloud_c = _amb(_mix(cfg["bot"], (1, 1, 1), 0.65), cfg["amb"])
    shade_c = _amb(_mix(cfg["bot"], (0.5, 0.52, 0.6), 0.45), cfg["amb"])
    off = cam_x * PARALLAX["sky"]
    for u, y, sc, n in CLOUDS:
        base_x = (u * per + t * 14.0 - off) % per
        for k in (-1, 0, 1):
            cx = base_x + k * per
            if cx < -W * 0.4 or cx > W * 1.4:
                continue
            _poly(ctx, [(cx - 90 * sc, y * H + 12 * sc), (cx + 90 * sc, y * H + 12 * sc),
                        (cx + 60 * sc, y * H + 2), (cx - 60 * sc, y * H + 2)], shade_c, alpha=0.7)
            for j in range(n):
                bx = cx + (j - n / 2) * 30 * sc
                _circ(ctx, bx, y * H - (j % 2) * 8 * sc, (26 + (j * 7) % 11) * sc, cloud_c, 0.85)


def _ridge(ctx, prof, W, H, x0, per, base_y, lit, dark, snow_c, sgn, sun_bright):
    pts = [(x0 + u * per, base_y - hf * H) for u, hf in prof["samples"]]
    pts.append((x0 + per, base_y - prof["samples"][0][1] * H))
    pts += [(x0 + per, base_y + 0.3 * H), (x0, base_y + 0.3 * H)]
    _poly(ctx, pts, lit, outline=True, lw=1.0)
    for uc, hp, w in prof["peaks"]:
        xc, yt = x0 + uc * per, base_y - hp * H
        wid, dy = w * per, hp * H
        _poly(ctx, [(xc, yt), (xc + sgn * wid * 0.45, base_y), (xc, base_y)], dark)
        if hp > 0.42:
            _poly(ctx, [(xc, yt), (xc - wid * 0.30, yt + 0.40 * dy), (xc - wid * 0.12, yt + 0.30 * dy),
                        (xc + wid * 0.02, yt + 0.36 * dy), (xc + wid * 0.28, yt + 0.36 * dy)],
                  _amb(snow_c, sun_bright), outline=True, lw=1.0)
            _poly(ctx, [(xc, yt), (xc + sgn * wid * 0.28, yt + 0.36 * dy), (xc, yt + 0.36 * dy)],
                  _amb(_mix(snow_c, (0.45, 0.50, 0.62), 0.5), 0.9))


def _pine(ctx, x, yb, h, sway, cols, sgn, wide=False, detail=True):
    """Cây thông nhiều tầng, dáng tán rộng có nhánh lệch; detail=False bỏ viền để tiết kiệm thời gian."""
    lit, dark, trunk = cols
    _poly(ctx, [(x - h * 0.02, yb), (x + h * 0.02, yb), (x + h * 0.015, yb - h * 0.25),
                (x - h * 0.015, yb - h * 0.25)], trunk, outline=detail, lw=1.0)
    tiers = 5 if wide else 4
    for i in range(tiers):
        b = yb - h * (0.18 + (0.82 / tiers) * i)
        a = b - h * (0.40 if wide else 0.36)
        wd = h * ((0.34 if wide else 0.28) - (0.04 if wide else 0.05) * i)
        dx = sway * (yb - b) / h * 0.6
        _poly(ctx, [(x + dx, a), (x + dx + wd, b), (x + dx - wd, b)], dark, outline=detail, lw=1.1)
        _poly(ctx, [(x + dx, a), (x + dx - sgn * wd, b), (x + dx, b)], lit)
        if detail:
            _seg_line(ctx, (x + dx, a), (x + dx - sgn * wd, b), _mix(lit, (1, 1, 0.9), 0.35), 0.9)


def _mist(ctx, W, y0, h, col, alpha):
    """Sương là một dải gradient mờ dần lên xuống, không có vệt ngang."""
    g = cairo.LinearGradient(0, y0, 0, y0 + h)
    g.add_color_stop_rgba(0.0, col[0], col[1], col[2], 0.0)
    g.add_color_stop_rgba(0.5, col[0], col[1], col[2], alpha)
    g.add_color_stop_rgba(1.0, col[0], col[1], col[2], 0.0)
    ctx.set_source(g)
    ctx.rectangle(0, y0, W, h)
    ctx.fill()


def _far(ctx, W, H, off, cfg):
    per = 2.2 * W
    sgn = 1 if cfg["sx"] < 0.5 else -1
    haze = cfg["haze"]
    lit = _amb(_mix((0.52, 0.60, 0.72), haze, 0.45), cfg["amb"])
    dark = _amb(_mix((0.30, 0.36, 0.50), haze, 0.5), cfg["amb"] * 0.9)
    base_shift = -(off % per)
    for k in range(-1, 2):
        _ridge(ctx, FAR, W, H, base_shift + k * per, per, FAR_BASE * H, lit, dark,
               (0.95, 0.95, 1.0), sgn, cfg["amb"])
    _mist(ctx, W, FAR_BASE * H - 0.18 * H, 0.18 * H, haze, 0.35)


def _mid(ctx, W, H, t, off, cfg):
    per = 1.5 * W
    sgn = 1 if cfg["sx"] < 0.5 else -1
    haze = cfg["haze"]
    lit = _amb(_mix((0.30, 0.44, 0.36), haze, 0.25), cfg["amb"])
    dark = _amb(_mix((0.16, 0.26, 0.22), haze, 0.25), cfg["amb"])
    base_shift = -(off % per)
    tc = _amb(_mix((0.14, 0.28, 0.20), haze, 0.35), cfg["amb"])
    tl = _amb(_mix((0.26, 0.44, 0.34), haze, 0.35), cfg["amb"])
    for k in range(-1, 2):
        x0 = base_shift + k * per
        _ridge(ctx, MID, W, H, x0, per, MID_BASE * H, lit, dark, (0.8, 0.84, 0.9), sgn, 0.0)
        for u, sz, ph, wide in TREES:
            x = x0 + u * per
            if not (-40 < x < W + 40):
                continue
            idx = min(MID["n"] - 1, int(u * MID["n"]))
            y = MID_BASE * H - MID["samples"][idx][1] * H
            sway = 1.5 * math.sin(TAU * (t * 0.35 + ph))
            _pine(ctx, x, y + 2, sz * H, sway, (tl, tc, (0.25, 0.18, 0.12)), sgn, wide, detail=False)
    _mist(ctx, W, MID_BASE * H - 0.10 * H, 0.14 * H, haze, 0.30)


def _post(ctx, W, H, cam_x, cfg):
    """Trạm ải kiểu Việt: đình ngói ống hai tầng mái thấp, đầu đao ngắn; bệ gạch; gian mở có bàn thờ, bình gốm, hương, bao cát."""
    x = 0.66 * W - cam_x * PARALLAX["mid"] % (W * 0.5)
    yb = 0.74 * H
    bw = 0.13 * W
    k = cfg["amb"]
    sgn = 1 if cfg["sx"] < 0.5 else -1
    brick = _amb((0.58, 0.48, 0.38), k)
    wood = _amb((0.36, 0.22, 0.14), k)
    tile = _amb((0.40, 0.26, 0.18), k)
    red = _amb((0.75, 0.16, 0.12), k)
    gold = _amb((0.90, 0.70, 0.30), k)
    dark = _amb((0.18, 0.11, 0.08), k)
    _shadow(ctx, x, yb, bw * 1.2, sgn, cfg, 0.5)
    # bệ gạch hai bậc
    _poly(ctx, [(x - bw * 0.50, yb), (x - bw * 0.46, yb - 0.05 * H), (x + bw * 0.46, yb - 0.05 * H),
                (x + bw * 0.50, yb)], brick, outline=True)
    _poly(ctx, [(x - bw * 0.40, yb - 0.05 * H), (x - bw * 0.36, yb - 0.08 * H), (x + bw * 0.36, yb - 0.08 * H),
                (x + bw * 0.40, yb - 0.05 * H)], _amb(brick, 1.08), outline=True, lw=1.0)
    # gian mở: nền tối ấm
    _poly(ctx, [(x - bw * 0.36, yb - 0.08 * H), (x + bw * 0.36, yb - 0.08 * H),
                (x + bw * 0.36, yb - 0.24 * H), (x - bw * 0.36, yb - 0.24 * H)], dark)
    # bàn thờ gỗ, bình gốm, nén hương, bao cát
    _poly(ctx, [(x - bw * 0.22, yb - 0.10 * H), (x + bw * 0.22, yb - 0.10 * H),
                (x + bw * 0.22, yb - 0.13 * H), (x - bw * 0.22, yb - 0.13 * H)], wood, outline=True, lw=1.0)
    _poly(ctx, [(x - bw * 0.08, yb - 0.13 * H), (x - bw * 0.05, yb - 0.16 * H), (x + bw * 0.05, yb - 0.16 * H),
                (x + bw * 0.08, yb - 0.13 * H)], _amb((0.50, 0.44, 0.30), k), outline=True, lw=1.0)
    _seg_line(ctx, (x, yb - 0.16 * H), (x, yb - 0.20 * H), red, 1.2)
    _circ(ctx, x, yb - 0.205 * H, 0.004 * H, gold)
    for s in (-1, 1):
        _poly(ctx, [(x + s * bw * 0.28 - 0.02 * W, yb - 0.10 * H), (x + s * bw * 0.28 + 0.02 * W, yb - 0.10 * H),
                    (x + s * bw * 0.28 + 0.02 * W, yb - 0.04 * H), (x + s * bw * 0.28 - 0.02 * W, yb - 0.04 * H)],
              _amb((0.42, 0.36, 0.24), k), outline=True, lw=1.0)
    # cột gỗ
    for s in (-1, 1):
        cx = x + s * bw * 0.36
        _poly(ctx, [(cx - 0.008 * W, yb - 0.08 * H), (cx + 0.008 * W, yb - 0.08 * H),
                    (cx + 0.008 * W, yb - 0.26 * H), (cx - 0.008 * W, yb - 0.26 * H)], wood, outline=True, lw=1.0)
    # đèn lồng đỏ treo
    lx, ly = x, yb - 0.25 * H
    _seg_line(ctx, (lx, yb - 0.27 * H), (lx, ly - 0.02 * H), wood)
    _circ(ctx, lx, ly, 0.012 * H, red)
    _circ(ctx, lx, ly, 0.022 * H, red, 0.18)
    # mái ngói ống hai tầng, đầu đao ngắn
    rt = yb - 0.26 * H
    _poly(ctx, [(x - bw * 0.62, rt + 0.03 * H), (x + bw * 0.62, rt + 0.03 * H),
                (x + bw * 0.45, rt - 0.02 * H), (x - bw * 0.45, rt - 0.02 * H)], tile, outline=True)
    _poly(ctx, [(x - bw * 0.42, rt - 0.02 * H), (x + bw * 0.42, rt - 0.02 * H),
                (x + bw * 0.20, rt - 0.075 * H), (x - bw * 0.20, rt - 0.075 * H)],
          _amb((0.50, 0.34, 0.24), k), outline=True)
    for i in range(5):
        xx = x - bw * 0.40 + i * bw * 0.20
        _seg_line(ctx, (xx, rt - 0.015 * H), (xx, rt - 0.06 * H), _amb((0.25, 0.15, 0.10), k), 1.0)
    for s in (-1, 1):
        _poly(ctx, [(x + s * bw * 0.60, rt + 0.03 * H), (x + s * bw * 0.72, rt + 0.005 * H),
                    (x + s * bw * 0.66, rt + 0.02 * H), (x + s * bw * 0.52, rt + 0.035 * H)], tile, outline=True, lw=1.2)
    # cột mốc đá không chữ
    mx = x + bw * 0.95
    _poly(ctx, [(mx - 0.018 * W, yb), (mx - 0.018 * W, yb - 0.09 * H), (mx, yb - 0.11 * H),
                (mx + 0.018 * W, yb - 0.09 * H), (mx + 0.018 * W, yb)], brick, outline=True)
    _poly(ctx, [(mx, yb - 0.11 * H), (mx + 0.018 * W, yb - 0.09 * H), (mx + 0.018 * W, yb), (mx, yb)],
          _amb(brick, 0.7), alpha=0.9)


def _rock(ctx, x, yb, w, h, sgn, cfg):
    k = cfg["amb"]
    lit = _amb((0.50, 0.46, 0.42), k)
    dark = _amb((0.28, 0.24, 0.22), k)
    _shadow(ctx, x, yb, w * 1.1, sgn, cfg, 0.45)
    pts = [(x - w * 0.5, yb), (x - w * 0.42, yb - h * 0.7), (x - w * 0.12, yb - h),
           (x + w * 0.35, yb - h * 0.8), (x + w * 0.5, yb)]
    _poly(ctx, pts, lit, outline=True, lw=1.6)
    _poly(ctx, [(x - w * 0.12, yb - h), (x + w * 0.35, yb - h * 0.8), (x + w * 0.5, yb),
                (x + w * 0.05, yb)], dark)


def _near(ctx, W, H, t, off, cfg):
    k = cfg["amb"]
    grass = _amb((0.24, 0.36, 0.20), k)
    grass_d = _amb((0.15, 0.24, 0.14), k)
    earth = _amb((0.36, 0.30, 0.22), k)
    _poly(ctx, [(0, GROUND * H), (W, GROUND * H), (W, H), (0, H)], grass)
    _poly(ctx, [(0.12 * W, H), (0.88 * W, H), (0.60 * W, GROUND * H + 0.02 * H),
                (0.40 * W, GROUND * H + 0.02 * H)], earth, outline=True, lw=1.2)
    for u, yf, sz in GRASS:
        x = (u * W - off) % W
        y = yf * H
        for j in range(3):
            _poly(ctx, [(x + j * 4 - 4, y), (x + j * 4, y - sz * H * (0.9 + 0.2 * j)), (x + j * 4 + 3, y)],
                  grass_d if j % 2 else grass)
    sgn = 1 if cfg["sx"] < 0.5 else -1
    shift = -(off % W)
    tc = _amb((0.10, 0.22, 0.16), k)
    tl = _amb((0.20, 0.40, 0.28), k)
    for k2 in range(-1, 2):
        for edge, kind, size, w, ph, wide in NEAR_ITEMS:
            x = shift + k2 * W + edge * W
            if x < -0.2 * W or x > 1.2 * W:
                continue
            yb = GROUND * H + 0.06 * H
            if kind == "rock":
                _rock(ctx, x, yb, w * W * 1.6, size * H, sgn, cfg)
            else:
                sway = 3.0 * math.sin(TAU * (t * 0.45 + ph))
                _shadow(ctx, x, yb, size * H * 0.5, sgn, cfg, 0.5)
                _pine(ctx, x, yb, size * H, sway, (tl, tc, (0.22, 0.16, 0.10)), sgn, wide)


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh. layer: sky|far|mid|near|all. cam_x (m) gây thị sai: far 5%, mid 25%, near 100%."""
    cfg = TOD.get(tod, TOD["morning"])
    if layer == "all":
        layers = ["sky", "far", "mid", "near"]
    else:
        layers = [layer] if layer in META["layers"] else []
    ctx.save()
    try:
        for name in layers:
            off = cam_x * PARALLAX[name]
            if name == "sky":
                _sky(ctx, W, H, t, cam_x, cfg)
            elif name == "far":
                _far(ctx, W, H, off, cfg)
            elif name == "mid":
                _mid(ctx, W, H, t, off, cfg)
                _post(ctx, W, H, cam_x, cfg)
            elif name == "near":
                _near(ctx, W, H, t, off, cfg)
    finally:
        ctx.restore()
