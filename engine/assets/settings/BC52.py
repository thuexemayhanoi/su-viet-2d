# -*- coding: utf-8 -*-
"""BC52 - Doanh trại Trương Phụ (đêm). Bối cảnh cắt giấy 2D vẽ bằng cairo.

Mặc định tod="night". Mọi ngẫu nhiên dùng random.Random(SEED) cố định.
Không đọc file, không mạng."""
import math
import random
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {
    "id": "BC52",
    "ten": "Doanh trại Trương Phụ (đêm)",
    "layers": ["sky", "far", "mid", "near"],
    "preset": "camp",
    "gio_thoi_tiet": "Đêm",
}

TAU = math.tau
PX_PER_M = 14.0
PARA = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}
NP = 2.4
SEED = 52
_RNG = random.Random(SEED)

RED = hex2rgb("#B71C1C")
GOLD = hex2rgb("#FFC107")
WOOD = (0.42, 0.28, 0.16)
IRON = (0.55, 0.55, 0.58)
EARTH = (0.30, 0.24, 0.17)
CLOTH = (0.66, 0.56, 0.40)
SAND = (0.70, 0.62, 0.42)
BARK = (0.10, 0.07, 0.05)

TOD = {
    "dawn": dict(top=(0.30, 0.34, 0.52), bot=(0.98, 0.68, 0.48), sx=0.16, sy=0.46,
                 disc=(1.0, 0.75, 0.50), lit=(1.0, 0.78, 0.55), amb=0.62, sdx=0.9,
                 slen=2.2, stars=0.25, glow=0.7, moon=False),
    "morning": dict(top=(0.42, 0.66, 0.88), bot=(0.86, 0.93, 0.96), sx=0.20, sy=0.20,
                    disc=(1.0, 0.98, 0.85), lit=(1.0, 0.97, 0.88), amb=0.85, sdx=0.8,
                    slen=1.1, stars=0.0, glow=0.2, moon=False),
    "noon": dict(top=(0.30, 0.56, 0.86), bot=(0.78, 0.90, 1.0), sx=0.50, sy=0.08,
                 disc=(1.0, 1.0, 0.92), lit=(1.0, 1.0, 0.95), amb=1.0, sdx=0.15,
                 slen=0.4, stars=0.0, glow=0.0, moon=False),
    "dusk": dict(top=(0.18, 0.14, 0.34), bot=(0.92, 0.42, 0.26), sx=0.70, sy=0.40,
                 disc=(1.0, 0.60, 0.35), lit=(1.0, 0.66, 0.40), amb=0.55, sdx=-0.9,
                 slen=2.0, stars=0.4, glow=0.8, moon=False),
    "night": dict(top=(0.02, 0.03, 0.09), bot=(0.09, 0.11, 0.19), sx=0.82, sy=0.16,
                  disc=(0.92, 0.93, 0.85), lit=(1.0, 0.62, 0.30), amb=0.34, sdx=-0.5,
                  slen=0.9, stars=1.0, glow=1.0, moon=True),
}

TORCH_F = [0.05, 0.19, 0.81, 0.95]
FLAG_F = [0.13, 0.87]
TENT_F = [0.10, 0.90]
RACK_F = [0.245]
DRUM_F = [0.76]
SACK_F = [0.36, 0.64]
POT_F = [0.42]
FIRE_F = [0.50]
STAKE_F = [i * 0.015 for i in range(0, 14)] + [1.0 - i * 0.015 for i in range(0, 14)]
TREE_F = [0.03, 0.13, 0.24, 0.36, 0.48, 0.60, 0.72, 0.84, 0.95, 1.1, 1.25, 1.4]
TREE_KIND = ["round", "pine", "round", "bush", "round"]
BAMBOO_F = [0.02, 0.95, 1.28]
STARS = [(_RNG.random(), _RNG.random() * 0.5, _RNG.random()) for _ in range(24)]
CLOUDS = [(_RNG.random(), 0.12 + 0.2 * _RNG.random(), 0.6 + 0.4 * _RNG.random()) for _ in range(4)]
STAKE_H = [0.9 + 0.1 * _RNG.random() for _ in STAKE_F]
TREE_S = [0.8 + 0.4 * _RNG.random() for _ in TREE_F]
TREE_K = [TREE_KIND[_RNG.randrange(len(TREE_KIND))] for _ in TREE_F]
PEBBLES = [(_RNG.random(), _RNG.random(), 2 + 3 * _RNG.random()) for _ in range(24)]
TUFTS = [(_RNG.random(), _RNG.random()) for _ in range(14)]


def _tod(tod):
    return TOD.get(tod, TOD["night"])


def _lit(c, L):
    return shade(mix(c, L["lit"], 0.15), L["amb"])


def _ell(ctx, x, y, rx, ry, rgb, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.1), max(ry, 0.1))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.fill()


def _glow(ctx, x, y, r, rgb, a):
    if a <= 0.001:
        return
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, rgb[0], rgb[1], rgb[2], a)
    g.add_color_stop_rgba(1, rgb[0], rgb[1], rgb[2], 0.0)
    ctx.save()
    ctx.set_operator(cairo.OPERATOR_ADD)
    ctx.set_source(g)
    ctx.arc(x, y, r, 0, TAU)
    ctx.fill()
    ctx.restore()


def _cast(ctx, x, gy, w, h, L, a=0.30):
    """Bóng đổ rõ: đổ theo sdx, dài theo độ cao vật, đậm hơn khi ánh sáng mạnh."""
    d = L["sdx"] * L["slen"]
    s = 1 if d > 0 else -1
    reach = max(12.0, abs(d) * h * 0.55)
    ctx.move_to(x - w / 2, gy)
    ctx.line_to(x + w / 2, gy)
    ctx.line_to(x + s * reach, gy + 5)
    ctx.line_to(x - w * 0.2 + s * reach * 0.2, gy + 7)
    ctx.close_path()
    ctx.set_source_rgba(0.0, 0.0, 0.0, min(0.6, a * (0.8 + 0.6 * L["glow"])))
    ctx.fill()


def _light_cone(ctx, x, y, L, s=1.0):
    ctx.save()
    ctx.set_operator(cairo.OPERATOR_ADD)
    g = cairo.LinearGradient(0, y, 0, y + 160 * s)
    g.add_color_stop_rgba(0, 1.0, 0.6, 0.25, 0.22 * L["glow"])
    g.add_color_stop_rgba(1, 1.0, 0.5, 0.2, 0.0)
    ctx.set_source(g)
    ctx.move_to(x - 14, y)
    ctx.line_to(x + 14, y)
    ctx.line_to(x + 90 * s, y + 160 * s)
    ctx.line_to(x - 90 * s, y + 160 * s)
    ctx.close_path()
    ctx.fill()
    ctx.restore()


def _copies(fx, W, off, period=NP):
    base = fx * W - off
    out = []
    for k in (-1, 0, 1):
        x = base + k * period * W
        if -150 <= x <= W + 150:
            out.append(x)
    return out


def _ridge(u, base, amp, P=1800.0):
    k = TAU * u / P
    return base - amp * (0.5 * math.sin(k) + 0.3 * math.sin(3 * k + 1.0) + 0.2 * math.sin(7 * k + 2.5))


# ---------------------------------------------------------------- sky
def _sky(ctx, W, H, t, cam_x, L):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0.0, *L["top"])
    g.add_color_stop_rgb(0.72, *L["bot"])
    g.add_color_stop_rgb(1.0, *L["bot"])
    ctx.set_source(g)
    ctx.paint()

    if L["stars"] > 0:
        for fx, fy, ph in STARS:
            a = L["stars"] * (0.45 + 0.55 * math.sin(t * 2.0 + ph * TAU))
            if a > 0.02:
                ctx.set_source_rgba(1, 1, 0.95, a)
                ctx.rectangle(fx * W - 1, fy * H - 1, 2.4, 2.4)
                ctx.fill()

    dx, dy = W * L["sx"], H * L["sy"]
    r = H * (0.035 if L["moon"] else 0.055)
    _glow(ctx, dx, dy, r * 4, L["disc"], 0.35 * (0.5 + 0.5 * L["glow"]))
    if L["moon"]:
        ctx.save()
        ctx.arc(dx, dy, r, 0, TAU)
        ctx.arc_negative(dx + r * 0.45, dy - r * 0.25, r * 0.9, TAU, 0)
        ctx.close_path()
        ctx.set_source_rgb(*L["disc"])
        ctx.fill_preserve()
        ctx.set_line_width(1.5)
        ctx.set_source_rgb(*OUTLINE)
        ctx.stroke()
        ctx.restore()
    else:
        _circle(ctx, dx, dy, r, L["disc"], lw=1.5)

    cc = mix(L["bot"], (1, 1, 1), 0.30 if not L["moon"] else 0.06)
    off = cam_x * PX_PER_M * PARA["sky"]
    for fx, fy, sc in CLOUDS:
        for x in _copies(fx, W, (-t * 8 + off) / W, 1.0):
            y = fy * H
            for dx2, rr in ((0, 22), (30, 30), (62, 20)):
                _circle(ctx, x + dx2 * sc, y, rr * sc, cc, outline=False)


# ---------------------------------------------------------------- far
def _far(ctx, W, H, cam_x, L):
    off = cam_x * PX_PER_M * PARA["far"]
    haze = L["bot"]
    layers = (
        (0.56 * H, 0.10 * H, (0.20, 0.27, 0.30), 0.45, 1.0),
        (0.60 * H, 0.06 * H, (0.16, 0.24, 0.22), 0.25, 0.85),
    )
    for base, amp, col, hz, bright in layers:
        pts = [(x, _ridge((x - off) % 1800.0, base, amp)) for x in range(-20, W + 40, 24)]
        pts += [(W + 40, H), (-20, H)]
        c = mix(_lit(col, L), haze, hz)
        _poly(ctx, pts, shade(c, bright), outline=False)


# ---------------------------------------------------------------- mid
def _tree(ctx, x, ry, s, kind, L, seed):
    trunk = shade((0.30, 0.22, 0.14), L["amb"] * 0.9)
    cc = _lit((0.16, 0.34, 0.20), L)
    lean = (seed - 0.5) * 6 * s
    d = L["sdx"] * L["slen"]
    sg = 1 if d > 0 else -1
    _ell(ctx, x + sg * 26 * s, ry + 6, 42 * s + abs(d) * 8, 5, (0, 0, 0), 0.28)
    if kind == "pine":
        _seg(ctx, (x, ry + 2), (x + lean * 0.3, ry - 58 * s), 5 * s, trunk)
        for k in range(4):
            yy = ry - (28 + 20 * k) * s
            wd = (34 - 6 * k) * s
            _poly(ctx, [(x + lean * 0.3, yy - 30 * s), (x - wd, yy + 8 * s), (x + wd, yy + 8 * s)],
                  shade(cc, 0.85 + 0.07 * k), lw=1.5)
    elif kind == "bush":
        for dx, rr in ((-16, 14), (0, 18), (17, 13), (-6, 10)):
            _circle(ctx, x + dx * s, ry - 10 * s, rr * s, shade(cc, 0.95), lw=1.5)
    else:
        _seg(ctx, (x, ry + 2), (x + lean, ry - 50 * s), 7 * s, trunk)
        for dx, dy, rr in ((0, -72, 32), (-20, -58, 23), (22, -60, 25), (4, -92, 19), (-8, -40, 14)):
            _circle(ctx, x + dx * s + lean, ry + dy * s, rr * s, shade(cc, 0.92 + 0.12 * seed), lw=1.5)
        # mảng sáng phía nguồn sáng, mảng tối phía đối diện
        _circle(ctx, x - sg * 10 * s + lean, ry - 84 * s, 13 * s, shade(cc, 1.15), outline=False)
        _circle(ctx, x + sg * 14 * s + lean, ry - 52 * s, 10 * s, shade(cc, 0.72), outline=False)


def _mid(ctx, W, H, t, cam_x, L):
    off = cam_x * PX_PER_M * PARA["mid"]
    ry = 0.655 * H
    pts = [(x, ry + 3 * math.sin(x * 0.03 + t * 1.2)) for x in range(-20, W + 40, 32)]
    pts += [(W + 40, 0.73 * H), (-20, 0.73 * H)]
    water = _lit(mix(L["top"], L["bot"], 0.55), L)
    _poly(ctx, pts, shade(water, 0.9), outline=False)

    # phản chiếu nguồn sáng chính xuống mặt hồ
    sx = W * L["sx"]
    ctx.set_source_rgba(*L["disc"], 0.22 * (0.4 + 0.6 * L["glow"]))
    for i in range(5):
        wv = math.sin(t * 2 + i) * 4
        ww = 30 - i * 4
        ctx.rectangle(sx + wv - ww / 2, ry + 8 + i * 9, ww, 2.5)
    ctx.fill()

    ctx.set_source_rgba(*L["lit"], 0.45 * L["glow"])
    for fx in TORCH_F:
        for x in _copies(fx, W, off, 1.0):
            ctx.rectangle(x - 12, ry + 10, 24, 3)
            ctx.rectangle(x - 9, ry + 18, 18, 2)
    ctx.fill()

    for i, fx in enumerate(TREE_F):
        for x in _copies(fx, W, off, 1.7):
            _tree(ctx, x, ry, TREE_S[i], TREE_K[i], L, (i * 0.37) % 1.0)

    col = _lit((0.25, 0.42, 0.22), L)
    for fx in BAMBOO_F:
        for x in _copies(fx, W, off, 1.7):
            for j in range(3):
                bx = x + j * 6 - 9
                hgt = 95 + 16 * ((j * 7) % 3)
                _seg(ctx, (bx, ry + 2), (bx + (j % 2) * 4 - 2, ry - hgt), 3, col, outline=False)
                yy = ry - hgt * 0.6
                _seg(ctx, (bx, yy), (bx + 9, yy - 5), 2, col, outline=False)


# ---------------------------------------------------------------- near
def _tent(ctx, x, gy, L, H=720):
    s = H / 720.0
    w, h = 150 * s, 0.14 * H
    lit_left = L["sdx"] > 0
    lit_c = _lit(CLOTH, L)
    dark_c = _lit(shade(CLOTH, 0.62), L)
    _cast(ctx, x, gy, w, h, L, 0.40)
    apex = (x, gy - h)
    bl, br, mid = (x - w / 2, gy), (x + w / 2, gy), (x, gy)
    _seg(ctx, (bl[0] - 22 * s, gy - 2), (x - w * 0.3, gy - h * 0.55), 1.2, BARK, outline=False)
    _seg(ctx, (br[0] + 22 * s, gy - 2), (x + w * 0.3, gy - h * 0.55), 1.2, BARK, outline=False)
    _poly(ctx, [apex, bl, mid], lit_c if lit_left else dark_c)
    _poly(ctx, [apex, mid, br], dark_c if lit_left else lit_c)
    _seg(ctx, (x - w * 0.42, gy - h * 0.18), (x + w * 0.42, gy - h * 0.18), 4, _lit(RED, L), outline=False)
    _poly(ctx, [(x - 16 * s, gy), (x, gy - h * 0.48), (x + 16 * s, gy)], (0.10, 0.08, 0.06), outline=False)
    _seg(ctx, (x - 2, gy - h - 3), apex, 2.5, _lit(WOOD, L))
    _circle(ctx, x, gy - h - 4, 3, _lit(GOLD, L), lw=1)


def _pot(ctx, x, gy, L):
    _cast(ctx, x, gy, 34, 22, L, 0.3)
    _seg(ctx, (x - 12, gy - 8), (x - 12, gy - 22), 2, _lit(IRON, L))
    _seg(ctx, (x + 12, gy - 8), (x + 12, gy - 22), 2, _lit(IRON, L))
    _seg(ctx, (x - 16, gy - 22), (x + 16, gy - 22), 2, _lit(IRON, L))
    _poly(ctx, [(x - 11, gy - 20), (x + 11, gy - 20), (x + 9, gy - 6), (x - 9, gy - 6)], _lit(IRON, L), lw=1.5)


def _sacks(ctx, x, gy, L):
    _cast(ctx, x, gy, 60, 26, L, 0.3)
    for cx, cy in ((-18, -6), (14, -6), (-2, -18)):
        _poly(ctx, [(x + cx - 11, gy + cy + 2), (x + cx + 11, gy + cy + 2),
                    (x + cx + 9, gy + cy - 10), (x + cx - 9, gy + cy - 10)], _lit(SAND, L), lw=1.5)
        _seg(ctx, (x + cx - 6, gy + cy - 9), (x + cx + 6, gy + cy - 9), 1, shade(_lit(SAND, L), 0.7), outline=False)


def _rack(ctx, x, gy, L, H=720):
    hh = 0.14 * H
    _cast(ctx, x, gy, 40, hh, L, 0.3)
    _seg(ctx, (x - 18, gy), (x - 18, gy - hh), 4, _lit(WOOD, L))
    _seg(ctx, (x + 18, gy), (x + 18, gy - hh), 4, _lit(WOOD, L))
    _seg(ctx, (x - 22, gy - hh * 0.8), (x + 22, gy - hh * 0.8), 4, _lit(WOOD, L))
    for i in range(5):
        sx = x - 14 + i * 7
        _seg(ctx, (sx, gy - hh * 0.8), (sx + 1, gy - hh * 1.4), 2, _lit(WOOD, L), outline=False)
        _poly(ctx, [(sx + 1, gy - hh * 1.4 - 6), (sx - 2, gy - hh * 1.4), (sx + 4, gy - hh * 1.4)],
              _lit(IRON, L), lw=1)


def _drum(ctx, x, gy, L, H=720):
    w, h = 44, 0.09 * H
    _cast(ctx, x, gy, w, h, L, 0.3)
    _poly(ctx, [(x - w / 2, gy - h), (x + w / 2, gy - h), (x + w / 2, gy), (x - w / 2, gy)], _lit(WOOD, L), lw=1.5)
    _ell(ctx, x, gy - h, w / 2, 7, _lit(RED, L))
    _ell(ctx, x, gy - h, w / 2 - 6, 4.5, _lit(GOLD, L), 0.9)
    _seg(ctx, (x - w / 2, gy - h * 0.5), (x + w / 2, gy - h * 0.5), 2, _lit(GOLD, L), outline=False)


def _flag(ctx, x, gy, t, L, ph, H=720):
    h = 0.42 * H
    top = (x, gy - h)
    _cast(ctx, x, gy, 5, h, L, 0.28)
    _seg(ctx, (x, gy), top, 4, _lit(WOOD, L))
    w = math.sin(t * 2.2 + ph) * 6
    pts = [(x + 2, top[1] + 4), (x + 30, top[1] + 8 + w), (x + 62, top[1] + 2 - w),
           (x + 64, top[1] + 52 + w), (x + 30, top[1] + 56 - w), (x + 2, top[1] + 50)]
    _poly(ctx, pts, _lit(RED, L))
    _seg(ctx, (x + 4, top[1] + 50 + w), (x + 62, top[1] + 52 + w), 3, _lit(GOLD, L), outline=False)
    _circle(ctx, x + 33, top[1] + 28 + w * 0.5, 7, _lit(GOLD, L), lw=1)


def _torch(ctx, x, gy, t, L, ph, H=720):
    h = 0.30 * H
    by = gy - h
    _cast(ctx, x, gy, 5, h, L, 0.28)
    _seg(ctx, (x, gy), (x, by), 5, _lit(WOOD, L))
    _poly(ctx, [(x - 8, by), (x + 8, by), (x + 5, by + 9), (x - 5, by + 9)], _lit(IRON, L), lw=1.5)
    f = 1 + 0.15 * math.sin(t * 11 + ph) + 0.08 * math.sin(t * 17 + ph * 2)
    fy = by - 6
    _glow(ctx, x, fy, 60 * f, (1.0, 0.55, 0.2), 0.45 * L["glow"])
    _ell(ctx, x, fy - 4 * f, 7 * f, 11 * f, (1.0, 0.45, 0.12), 0.95)
    _ell(ctx, x, fy - 2, 4 * f, 7 * f, (1.0, 0.88, 0.45), 0.95)


def _fire(ctx, x, gy, t, L, H=720):
    _cast(ctx, x, gy, 50, 10, L, 0.25)
    _seg(ctx, (x - 22, gy - 2), (x + 20, gy - 6), 6, BARK)
    _seg(ctx, (x - 18, gy - 6), (x + 22, gy - 1), 6, (0.22, 0.14, 0.08))
    for i in range(3):
        f = 1 + 0.2 * math.sin(t * 9 + i * 2.1)
        fx = x + (i - 1) * 9
        _ell(ctx, fx, gy - 16 - 6 * f, 7 * f, 14 * f, (1.0, 0.45, 0.10), 0.95)
        _ell(ctx, fx, gy - 12, 4 * f, 8 * f, (1.0, 0.85, 0.40), 0.9)


def _palisade(ctx, W, gy, off, H, L):
    """Cọc gộp một path, có cổng ở giữa; thêm mảng tối một nửa cọc để đổ khối."""
    ctx.new_path()
    dk = []
    for i, fx in enumerate(STAKE_F):
        hh = 0.20 * H * STAKE_H[i]
        for x in _copies(fx, W, off, 1.0):
            if abs(x - W * 0.5) < 46:
                continue
            ctx.move_to(x - 5, gy + 4)
            ctx.line_to(x - 5, gy - hh)
            ctx.line_to(x, gy - hh - 9)
            ctx.line_to(x + 5, gy - hh)
            ctx.line_to(x + 5, gy + 4)
            ctx.close_path()
            dk.append((x, hh))
    ctx.set_source_rgb(*_lit(WOOD, L))
    ctx.fill_preserve()
    ctx.set_line_width(1.2)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke()
    sg = -1 if L["sdx"] > 0 else 1
    ctx.new_path()
    for x, hh in dk:
        xa, xb = (x, x + 5) if sg > 0 else (x - 5, x)
        ctx.move_to(xa, gy + 4)
        ctx.line_to(xa, gy - hh - (9 if sg < 0 else 0) * 0)
        ctx.line_to(xb, gy - hh)
        ctx.line_to(xb, gy + 4)
        ctx.close_path()
    ctx.set_source_rgba(0, 0, 0, 0.28)
    ctx.fill()


def _near(ctx, W, H, t, cam_x, L):
    off = cam_x * PX_PER_M * PARA["near"]
    gy = 0.82 * H
    g = cairo.LinearGradient(0, gy, 0, H)
    g.add_color_stop_rgb(0, *shade(_lit(EARTH, L), 1.08))
    g.add_color_stop_rgb(1, *shade(_lit(EARTH, L), 0.75))
    ctx.set_source(g)
    ctx.rectangle(-10, gy, W + 20, H - gy + 10)
    ctx.fill()

    # sỏi và cỏ gộp một path mỗi loại
    pc = shade(_lit(EARTH, L), 0.78)
    ctx.set_source_rgba(pc[0], pc[1], pc[2], 0.85)
    for u, v, r in PEBBLES:
        x, y = u * W, gy + 6 + v * (H - gy - 10)
        ctx.move_to(x - r, y)
        ctx.line_to(x - r * 0.4, y - r * 0.5)
        ctx.line_to(x + r * 0.4, y - r * 0.5)
        ctx.line_to(x + r, y)
        ctx.line_to(x + r * 0.4, y + r * 0.4)
        ctx.line_to(x - r * 0.4, y + r * 0.4)
        ctx.close_path()
    ctx.fill()
    ctx.set_source_rgb(*_lit((0.22, 0.30, 0.14), L))
    ctx.set_line_width(1.2)
    for u, v in TUFTS:
        x, y = u * W, gy + 4 + v * (H - gy - 10)
        for k in (-4, 0, 4):
            ctx.move_to(x + k, y)
            ctx.line_to(x + k * 1.6, y - 6)
    ctx.stroke()

    for fx in FIRE_F:
        for x in _copies(fx, W, off, 1.0):
            _glow(ctx, x, gy + 6, 170, (1.0, 0.55, 0.2), 0.32 * L["glow"] + 0.05)
    for fx in TORCH_F:
        for x in _copies(fx, W, off, 1.0):
            _light_cone(ctx, x, gy - 0.30 * H, L)

    _palisade(ctx, W, gy, off, H, L)
    for lvl in (0.14, 0.07):
        yy = gy - lvl * H * 1.4
        _seg(ctx, (-off % (NP * W) - 200, yy), (W * 0.22, yy), 4, _lit(WOOD, L))
        _seg(ctx, (W * 0.78, yy), (W + 200, yy), 4, _lit(WOOD, L))

    for fx in TENT_F:
        for x in _copies(fx, W, off, 1.0):
            _tent(ctx, x, gy + 4, L, H=H)
    for fx in POT_F:
        for x in _copies(fx, W, off, 1.0):
            _pot(ctx, x, gy + 8, L)
    for fx in SACK_F:
        for x in _copies(fx, W, off, 1.0):
            _sacks(ctx, x, gy + 6, L)
    for fx in RACK_F:
        for x in _copies(fx, W, off, 1.0):
            _rack(ctx, x, gy + 2, L, H)
    for fx in DRUM_F:
        for x in _copies(fx, W, off, 1.0):
            _drum(ctx, x, gy + 6, L, H)
    for fx in FIRE_F:
        for x in _copies(fx, W, off, 1.0):
            _fire(ctx, x, gy + 8, t, L, H)
    for i, fx in enumerate(FLAG_F):
        for x in _copies(fx, W, off, 1.0):
            _flag(ctx, x, gy + 4, t, L, i * 1.3, H)
    for i, fx in enumerate(TORCH_F):
        for x in _copies(fx, W, off, 1.0):
            _torch(ctx, x, gy + 4, t, L, i * 0.9, H)


# ---------------------------------------------------------------- entry
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="night"):
    """Vẽ bối cảnh BC52. layer: sky|far|mid|near|all. tod mặc định night."""
    L = _tod(tod)
    names = META["layers"] if layer == "all" else [layer]
    ctx.save()
    try:
        for name in names:
            if name == "sky":
                _sky(ctx, W, H, t, cam_x, L)
            elif name == "far":
                _far(ctx, W, H, cam_x, L)
            elif name == "mid":
                _mid(ctx, W, H, t, cam_x, L)
            elif name == "near":
                _near(ctx, W, H, t, cam_x, L)
    finally:
        ctx.restore()
