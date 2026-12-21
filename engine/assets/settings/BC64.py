# -*- coding: utf-8 -*-
"""Bối cảnh 'Lê Hoa (biên giới Vân Nam)': cắt giấy có chiều sâu.

Chỉ dùng math, random (Random có seed cố định) và cairo. Không đọc file, không mạng.
Địa hình, cây, đá được sinh một lần khi nạp module."""
import math
import random
import cairo


def _cumulus(ctx, cx, base_y, w, top, bot, a=0.9, outline=None, lw=1.2):
    """Mây một khối: đế dẹt + 3 bướu chồng, tô đặc trong nhóm rồi phủ một lần
    (không lộ các đĩa tròn rời; trước đây lúc hoàng hôn trông như nhiều mặt trời)."""
    def path():
        ctx.new_path()
        ctx.save()
        ctx.translate(cx, base_y - 0.06 * w)
        ctx.scale(0.5 * w, 0.13 * w)
        ctx.arc(0, 0, 1, 0, 2 * math.pi)
        ctx.restore()
        for fx, fr in ((-0.27, 0.20), (-0.02, 0.29), (0.25, 0.21)):
            ctx.new_sub_path()
            ctx.arc(cx + fx * w, base_y - 0.95 * fr * w, fr * w, 0, 2 * math.pi)
    ctx.save()
    ctx.push_group()
    if outline is not None:
        path()
        ctx.set_source_rgb(*outline[:3])
        ctx.set_line_width(2 * lw)
        ctx.stroke()
    path()
    g = cairo.LinearGradient(0, base_y - 0.6 * w, 0, base_y + 0.07 * w)
    g.add_color_stop_rgb(0, *top[:3])
    g.add_color_stop_rgb(1, *bot[:3])
    ctx.set_source(g)
    ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
    ctx.fill()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)
    ctx.restore()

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


def _poly(ctx, pts, c, outline=False, lw=1.2, alpha=1.0):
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


def _line(ctx, p, q, c, w=1.4):
    ctx.move_to(*p)
    ctx.line_to(*q)
    ctx.set_line_width(w)
    _rgb(ctx, c)
    ctx.stroke()


def _sun_dir(cfg, W, H):
    """Vector bóng đổ (dx, dy) theo vị trí mặt trời: bóng đi ngược phía mặt trời."""
    sx = cfg["sx"] * W
    sy = H * 0.3
    vx, vy = (W * 0.5 - sx), 0.6 * H
    n = max(1e-3, math.hypot(vx, vy))
    return vx / n, vy / n


def _cast(ctx, x, yb, h, cfg, W, H, strength=0.35):
    """Bóng đổ thật: một đa giác ngả theo hướng nguồn sáng, dài tỉ lệ chiều cao vật thể."""
    dx, _ = _sun_dir(cfg, W, H)
    L = h * 0.9 * cfg["shadow"]
    ex = x + dx * L
    w = h * 0.22
    _poly(ctx, [(x - w, yb), (x + w, yb), (ex + w * 0.3, yb + h * 0.04), (ex - w * 0.3, yb + h * 0.04)],
          (0.06, 0.05, 0.05), alpha=strength * min(1.0, cfg["shadow"] * 0.5))


def _height(u, peaks, base, noise):
    h = base + sum(a * math.sin(TAU * f * u + p) for f, p, a in noise)
    for uc, hp, w in peaks:
        d = abs(u - uc)
        d = min(d, 1.0 - d)
        if d < w:
            # sườn lồi (smoothstep) thay vì tam giác: đỉnh tròn, chân loe
            s = 1.0 - d / w
            h = max(h, base + (hp - base) * (s * s * (3 - 2 * s)) ** 0.9)
    return max(0.0, h)


def _profile(seed, npk, hr, wr, base, amp, n):
    r = random.Random(seed)
    peaks = [(r.random(), r.uniform(*hr), r.uniform(*wr)) for _ in range(npk)]
    noise = [(f, r.uniform(0, TAU), a) for f, a in ((3, amp), (7, amp * 0.5), (13, amp * 0.25))]
    samples = [(i / n, _height(i / n, peaks, base, noise)) for i in range(n)]
    return {"peaks": peaks, "base": base, "samples": samples, "n": n}


FAR = _profile(11, 9, (0.30, 0.55), (0.10, 0.18), 0.06, 0.03, 200)
MID = _profile(23, 15, (0.09, 0.22), (0.05, 0.09), 0.04, 0.02, 200)

_r = random.Random(31)
TREES = [(_r.random(), _r.uniform(0.045, 0.085), _r.random(), _r.random() < 0.5) for _ in range(44)]
_r = random.Random(41)
NEAR_ITEMS = []
for i in range(14):
    edge = _r.random() * 0.14 if i % 2 else 0.86 + _r.random() * 0.14
    kind = "pine" if _r.random() < 0.65 else "rock"
    NEAR_ITEMS.append((edge, kind, _r.uniform(0.42, 0.72) if kind == "pine" else _r.uniform(0.25, 0.45),
                       _r.uniform(0.07, 0.12), _r.random(), _r.random() < 0.5))
GRASS = [(_r.random(), _r.uniform(GROUND + 0.03, 0.99), _r.uniform(0.012, 0.03)) for _ in range(60)]
_r = random.Random(51)
CLOUDS = [(_r.random(), _r.uniform(0.08, 0.36), _r.uniform(0.6, 1.2), _r.randint(3, 5)) for _ in range(7)]
_r = random.Random(61)
STARS = [(_r.random(), _r.uniform(0.0, 0.45), _r.uniform(0.6, 1.6)) for _ in range(70)]


def _sky(ctx, W, H, t, cam_x, cfg):
    hz = HZ * H
    g = cairo.LinearGradient(0, 0, 0, hz)
    g.add_color_stop_rgb(0.0, *cfg["top"])
    g.add_color_stop_rgb(1.0, *cfg["bot"])
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, hz + 1)
    ctx.fill()
    if cfg["stars"] > 0:
        for x, y, r in STARS:
            _circ(ctx, x * W, y * H, r, (1, 1, 0.95), 0.7 * cfg["stars"])
    if cfg["se"] > 0.02:
        sx = cfg["sx"] * W
        sy = H * (0.30 - 0.12 * cfg["se"]) if cfg["se"] > 0.5 else H * (0.36 - 0.10 * cfg["se"])
        r0 = 0.030 * H
        # quầng sáng mềm nhiều lớp
        for i in range(4):
            _circ(ctx, sx, sy, r0 * (1 + i * 1.6), cfg["sun"], 0.10 - i * 0.02)
        _circ(ctx, sx, sy, r0, cfg["sun"], 1.0)
    cloud_c = _amb(_mix(cfg["bot"], (1, 1, 1), 0.65), cfg["amb"])
    shade_c = _amb(_mix(cfg["bot"], (0.5, 0.52, 0.6), 0.45), cfg["amb"])
    per = 1.6 * W
    off = cam_x * PARALLAX["sky"]
    for u, y, sc, n in CLOUDS:
        base_x = (u * per + t * 14.0 - off) % per
        for k in (-1, 0, 1):
            cx = base_x + k * per
            if cx < -W * 0.4 or cx > W * 1.4:
                continue
            _cumulus(ctx, cx - 15 * sc, y * H + 14 * sc, (60 + n * 30) * sc, cloud_c, shade_c, a=0.88)
    # nền đất xa: nhiệt độ bầu trời lan xuống chân trời
    _poly(ctx, [(0, hz), (W, hz), (W, H), (0, H)], cfg["bot"], alpha=0.0)


def _ridge(ctx, prof, W, H, x0, per, base_y, lit, dark, snow_c, sgn, sun_bright, shade_dir):
    pts = [(x0 + u * per, base_y - hf * H) for u, hf in prof["samples"]]
    pts.append((x0 + per, base_y - prof["samples"][0][1] * H))
    pts += [(x0 + per, base_y + 0.3 * H), (x0, base_y + 0.3 * H)]
    _poly(ctx, pts, lit, outline=True, lw=1.0)
    for uc, hp, w in prof["peaks"]:
        xc, yt = x0 + uc * per, base_y - hp * H
        wid, dy = w * per, hp * H
        # mặt tối đổ về phía ngược nguồn sáng, cắt theo đường cong
        _poly(ctx, [(xc, yt), (xc + shade_dir * wid * 0.55, base_y), (xc + shade_dir * wid * 0.10, base_y),
                    (xc, yt + dy * 0.35)], dark)
        if hp > 0.42:
            _poly(ctx, [(xc, yt), (xc - wid * 0.30, yt + 0.40 * dy), (xc, yt + 0.30 * dy),
                        (xc + wid * 0.28, yt + 0.36 * dy)], _amb(snow_c, sun_bright), outline=True, lw=0.9)


def _pine(ctx, x, yb, h, sway, cols, sgn, wide=False, detail=True):
    """Cây thông 5 tầng, tán có cánh lệch theo gió, mặt sáng/tối tách theo nguồn sáng."""
    lit, dark, trunk = cols
    _poly(ctx, [(x - h * 0.02, yb), (x + h * 0.02, yb), (x + h * 0.012, yb - h * 0.24),
                (x - h * 0.012, yb - h * 0.24)], trunk)
    tiers = 5 if wide else 4
    for i in range(tiers):
        b = yb - h * (0.18 + (0.82 / tiers) * i)
        a = b - h * (0.42 if wide else 0.36)
        wd = h * ((0.36 if wide else 0.28) - 0.045 * i)
        dx = sway * (yb - b) / h * 0.6
        # cánh tán: nhánh rủ nhẹ ở mép dưới
        _poly(ctx, [(x + dx, a), (x + dx + wd, b + h * 0.02), (x + dx + wd * 0.5, b),
                    (x + dx - wd * 0.5, b), (x + dx - wd, b + h * 0.02)], dark, outline=detail, lw=0.9)
        _poly(ctx, [(x + dx, a), (x + dx - sgn * wd, b + h * 0.02), (x + dx, b)], lit)


def _mist(ctx, W, y0, h, col, alpha):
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
               (0.95, 0.95, 1.0), sgn, cfg["amb"], -sgn)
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
        _ridge(ctx, MID, W, H, x0, per, MID_BASE * H, lit, dark, (0.8, 0.84, 0.9), sgn, 0.0, -sgn)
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
    """Đình/trạm ải Việt: bệ gạch hai bậc, cột gỗ, mái ngói hai tầng cong đao, gian thờ có bàn, nến, hương, bình gốm, đèn lồng, bao cát."""
    x = 0.66 * W - (cam_x * PARALLAX["mid"]) % (W * 0.5)
    yb = 0.74 * H
    bw = 0.13 * W
    k = cfg["amb"]
    sgn = 1 if cfg["sx"] < 0.5 else -1
    brick = _amb((0.60, 0.50, 0.40), k)
    wood = _amb((0.38, 0.23, 0.14), k)
    tile = _amb((0.36, 0.22, 0.16), k)
    red = _amb((0.78, 0.18, 0.12), k)
    gold = _amb((0.92, 0.72, 0.32), k)
    dark = _amb((0.16, 0.10, 0.07), k)
    _cast(ctx, x, yb, 0.28 * H, cfg, W, H, 0.45)
    # bệ đá hai bậc
    _poly(ctx, [(x - bw * 0.52, yb), (x - bw * 0.48, yb - 0.04 * H), (x + bw * 0.48, yb - 0.04 * H),
                (x + bw * 0.52, yb)], brick, outline=True)
    _poly(ctx, [(x - bw * 0.42, yb - 0.04 * H), (x - bw * 0.40, yb - 0.075 * H),
                (x + bw * 0.40, yb - 0.075 * H), (x + bw * 0.42, yb - 0.04 * H)],
          _amb(brick, 1.1), outline=True, lw=0.9)
    # nền gian thờ tối ấm
    _poly(ctx, [(x - bw * 0.36, yb - 0.075 * H), (x + bw * 0.36, yb - 0.075 * H),
                (x + bw * 0.36, yb - 0.24 * H), (x - bw * 0.36, yb - 0.24 * H)], dark)
    # bàn thờ, bình gốm, hương, nến
    _poly(ctx, [(x - bw * 0.24, yb - 0.10 * H), (x + bw * 0.24, yb - 0.10 * H),
                (x + bw * 0.24, yb - 0.13 * H), (x - bw * 0.24, yb - 0.13 * H)], wood, outline=True, lw=0.9)
    _poly(ctx, [(x - bw * 0.09, yb - 0.13 * H), (x - bw * 0.06, yb - 0.17 * H),
                (x + bw * 0.06, yb - 0.17 * H), (x + bw * 0.09, yb - 0.13 * H)],
          _amb((0.52, 0.46, 0.32), k), outline=True, lw=0.9)
    _line(ctx, (x, yb - 0.17 * H), (x, yb - 0.21 * H), red, 1.2)
    _circ(ctx, x, yb - 0.215 * H, 0.004 * H, gold)
    _circ(ctx, x + bw * 0.14, yb - 0.135 * H, 0.006 * H, gold, 0.9)
    # bao cát hai bên bàn
    for s in (-1, 1):
        _poly(ctx, [(x + s * bw * 0.30 - 0.02 * W, yb - 0.10 * H), (x + s * bw * 0.30 + 0.02 * W, yb - 0.10 * H),
                    (x + s * bw * 0.30 + 0.02 * W, yb - 0.04 * H), (x + s * bw * 0.30 - 0.02 * W, yb - 0.04 * H)],
              _amb((0.44, 0.38, 0.25), k), outline=True, lw=0.9)
    # cột gỗ hai bên
    for s in (-1, 1):
        cx = x + s * bw * 0.37
        _poly(ctx, [(cx - 0.007 * W, yb - 0.075 * H), (cx + 0.007 * W, yb - 0.075 * H),
                    (cx + 0.007 * W, yb - 0.27 * H), (cx - 0.007 * W, yb - 0.27 * H)], wood, outline=True, lw=0.9)
    # đèn lồng đỏ treo giữa
    lx, ly = x, yb - 0.27 * H
    _line(ctx, (lx, yb - 0.28 * H), (lx, ly - 0.02 * H), wood)
    _circ(ctx, lx, ly, 0.022 * H, red, 0.20)
    _circ(ctx, lx, ly, 0.012 * H, red)
    # mái ngói hai tầng với đường cong bezier và đầu đao
    rt = yb - 0.27 * H
    for tier, (wr, hr, y) in enumerate(((0.66, 0.05, rt + 0.04 * H), (0.46, 0.05, rt - 0.02 * H))):
        L, R = x - bw * wr, x + bw * wr
        ctx.move_to(L, y)
        ctx.curve_to(L + bw * 0.12, y - 0.01 * H, x - bw * 0.25, y - hr * H * 0.9, x - bw * 0.14, y - hr * H)
        ctx.line_to(x + bw * 0.14, y - hr * H)
        ctx.curve_to(x + bw * 0.25, y - hr * H * 0.9, R - bw * 0.12, y - 0.01 * H, R, y)
        ctx.close_path()
        _rgb(ctx, tile if tier == 0 else _amb((0.50, 0.34, 0.24), k))
        ctx.fill_preserve()
        ctx.set_line_width(1.2)
        _rgb(ctx, OUTLINE)
        ctx.stroke()
        for i in range(5):
            xx = L + (R - L) * (i + 0.5) / 5
            _line(ctx, (xx, y - 0.005 * H), (xx, y - hr * H * 0.6), _amb((0.25, 0.15, 0.10), k), 0.9)
        # đầu đao cong hai bên
        for s in (-1, 1):
            ex = x + s * bw * (wr + 0.08)
            _poly(ctx, [(x + s * bw * (wr - 0.04), y), (ex, y - 0.012 * H), (ex - s * 0.004 * W, y - 0.02 * H),
                        (x + s * bw * (wr - 0.06), y - 0.01 * H)], tile, outline=True, lw=1.0)
    # cột mốc đá không chữ
    mx = x + bw * 0.95
    _poly(ctx, [(mx - 0.016 * W, yb), (mx - 0.016 * W, yb - 0.09 * H), (mx, yb - 0.11 * H),
                (mx + 0.016 * W, yb - 0.09 * H), (mx + 0.016 * W, yb)], brick, outline=True)
    _poly(ctx, [(mx, yb - 0.11 * H), (mx + 0.016 * W, yb - 0.09 * H), (mx + 0.016 * W, yb), (mx, yb)],
          _amb(brick, 0.7), alpha=0.9)


def _rock(ctx, x, yb, w, h, sgn, cfg, W, H):
    k = cfg["amb"]
    lit = _amb((0.52, 0.48, 0.44), k)
    dark = _amb((0.26, 0.22, 0.20), k)
    _cast(ctx, x, yb, h * 0.5, cfg, W, H, 0.40)
    # khối đá nhiều mặt: mặt sáng trái, mặt tối phải
    top = [(x - w * 0.10, yb - h), (x + w * 0.25, yb - h * 0.82), (x + w * 0.5, yb - h * 0.2), (x + w * 0.5, yb)]
    _poly(ctx, [(x - w * 0.5, yb), (x - w * 0.46, yb - h * 0.55), (x - w * 0.10, yb - h)] + top[1:4] + [(x - w * 0.5, yb)],
          lit, outline=True, lw=1.4)
    _poly(ctx, [(x - w * 0.10, yb - h), (x + w * 0.25, yb - h * 0.82), (x + w * 0.5, yb - h * 0.2),
                (x + w * 0.5, yb), (x + w * 0.05, yb), (x + w * 0.10, yb - h * 0.5)], dark, alpha=0.9)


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
        for j in range(2):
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
                _rock(ctx, x, yb, w * W * 1.6, size * H, sgn, cfg, W, H)
            else:
                sway = 3.0 * math.sin(TAU * (t * 0.45 + ph))
                _cast(ctx, x, yb, size * H * 0.5, cfg, W, H, 0.45)
                _pine(ctx, x, yb, size * H, sway, (tl, tc, (0.22, 0.16, 0.10)), sgn, wide)


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh. layer: sky|far|mid|near|all. cam_x (m) gây thị sai: far 5%, mid 25%, near 100%."""
    cfg = TOD.get(tod, TOD["morning"])
    layers = ["sky", "far", "mid", "near"] if layer == "all" else ([layer] if layer in META["layers"] else [])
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
