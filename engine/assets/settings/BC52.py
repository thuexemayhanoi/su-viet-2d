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
    "dusk": dict(top=(0.18, 0.14, 0.34), bot=(0.92, 0.42, 0.26), sx=0.86, sy=0.48,
                 disc=(1.0, 0.60, 0.35), lit=(1.0, 0.66, 0.40), amb=0.55, sdx=-0.9,
                 slen=2.0, stars=0.4, glow=0.8, moon=False),
    "night": dict(top=(0.02, 0.03, 0.09), bot=(0.09, 0.11, 0.19), sx=0.82, sy=0.16,
                  disc=(0.92, 0.93, 0.85), lit=(1.0, 0.62, 0.30), amb=0.30, sdx=0.5,
                  slen=0.6, stars=1.0, glow=1.0, moon=True),
}

TORCH_F = [0.05, 0.19, 0.81, 0.95]
FLAG_F = [0.13, 0.87]
TENT_F = [0.10, 0.90]
RACK_F = [0.245]
DRUM_F = [0.76]
FIRE_F = [0.50]
STAKE_F = [i * 0.012 for i in range(0, 18)] + [1.0 - i * 0.012 for i in range(0, 18)]
TREE_F = [0.03, 0.11, 0.19, 0.27, 0.36, 0.45, 0.58, 0.66, 0.74, 0.83, 0.92, 1.0, 1.08, 1.2, 1.35]
TREE_KIND = ["round", "pine", "round", "bush"]
BAMBOO_F = [0.02, 0.40, 0.95, 1.28]
STARS = [(_RNG.random(), _RNG.random() * 0.5, _RNG.random()) for _ in range(60)]
CLOUDS = [(_RNG.random(), 0.12 + 0.2 * _RNG.random(), 0.6 + 0.4 * _RNG.random()) for _ in range(5)]
STAKE_H = [0.9 + 0.1 * _RNG.random() for _ in STAKE_F]
TREE_S = [0.8 + 0.4 * _RNG.random() for _ in TREE_F]
TREE_K = [TREE_KIND[_RNG.randrange(4)] for _ in TREE_F]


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
    """Bóng đổ: nguồn sáng nghiêng, bóng dài theo sdx*slen, mỏng dần ra xa."""
    d = L["sdx"] * L["slen"]
    ctx.move_to(x - w / 2, gy)
    ctx.line_to(x + w / 2, gy)
    ctx.line_to(x + d * h * 0.5, gy + 3)
    ctx.close_path()
    ctx.set_source_rgba(0.0, 0.0, 0.0, a * (0.5 + 0.5 * L["amb"]))
    ctx.fill()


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
            _ell(ctx, fx * W, fy * H, 1.4, 1.4, (1, 1, 0.95), max(0.0, a))

    dx, dy = W * L["sx"], H * L["sy"]
    r = H * (0.035 if L["moon"] else 0.055)
    _glow(ctx, dx, dy, r * 4, L["disc"], 0.35 * (0.5 + 0.5 * L["glow"]))
    _circle(ctx, dx, dy, r, L["disc"], outline=False)
    if L["moon"]:
        # trăng khuyết: vệt tối đè lên đĩa trăng bằng màu nền trời
        _circle(ctx, dx + r * 0.35, dy - r * 0.2, r * 0.85, mix(L["top"], L["bot"], 0.4), outline=False)

    cc = mix(L["bot"], (1, 1, 1), 0.30 if not L["moon"] else 0.06)
    off = cam_x * PX_PER_M * PARA["sky"]
    for fx, fy, sc in CLOUDS:
        for x in _copies(fx, W, (-t * 8 + off) / W, 1.0):
            y = fy * H
            for dx2, rr in ((0, 22), (30, 30), (62, 20)):
                _ell(ctx, x + dx2 * sc, y, rr * sc * 1.6, rr * sc * 0.7, cc, 0.8)


# ---------------------------------------------------------------- far
def _far(ctx, W, H, cam_x, L):
    off = cam_x * PX_PER_M * PARA["far"]
    haze = L["bot"]
    layers = (
        (0.56 * H, 0.10 * H, (0.20, 0.27, 0.30), 0.45, 1.0),
        (0.60 * H, 0.06 * H, (0.16, 0.24, 0.22), 0.25, 0.85),
    )
    for base, amp, col, hz, bright in layers:
        pts = []
        for x in range(-20, W + 40, 12):
            u = (x - off) % 1800.0
            pts.append((x, _ridge(u, base, amp)))
        pts += [(W + 40, H), (-20, H)]
        c = mix(_lit(col, L), haze, hz)
        _poly(ctx, pts, shade(c, bright), outline=False)


# ---------------------------------------------------------------- mid
def _tree(ctx, x, ry, s, kind, L):
    trunk = shade((0.30, 0.22, 0.14), L["amb"] * 0.9)
    cc = _lit((0.16, 0.34, 0.20), L)
    if kind == "pine":
        _seg(ctx, (x, ry + 2), (x, ry - 40 * s), 5 * s, trunk, outline=False)
        for k in range(3):
            yy = ry - (34 + 22 * k) * s
            _poly(ctx, [(x, yy - 26 * s), (x - (28 - 6 * k) * s, yy + 6 * s), (x + (28 - 6 * k) * s, yy + 6 * s)],
                  shade(cc, 0.9 + 0.08 * k), outline=False)
    elif kind == "bush":
        for dx, rr in ((-16, 14), (0, 18), (17, 13)):
            _circle(ctx, x + dx * s, ry - 10 * s, rr * s, shade(cc, 0.95), outline=False)
    else:
        _seg(ctx, (x, ry + 2), (x, ry - 48 * s), 6 * s, trunk, outline=False)
        for dx, dy, rr in ((0, -70, 30), (-18, -56, 22), (20, -58, 24), (4, -88, 18)):
            _circle(ctx, x + dx * s, ry + dy * s, rr * s, shade(cc, 0.95), outline=False)
        _circle(ctx, x + 6 * s, ry - 80 * s, 14 * s, shade(cc, 1.1), outline=False)


def _mid(ctx, W, H, t, cam_x, L):
    off = cam_x * PX_PER_M * PARA["mid"]
    ry = 0.655 * H
    pts = [(x, ry + 3 * math.sin(x * 0.03 + t * 1.2)) for x in range(-20, W + 40, 20)]
    pts += [(W + 40, 0.73 * H), (-20, 0.73 * H)]
    water = _lit(mix(L["top"], L["bot"], 0.55), L)
    _poly(ctx, pts, shade(water, 0.9), outline=False)

    # phản chiếu đuốc: vài vệt ngang, không dùng quầng ADD
    for fx in TORCH_F:
        for x in _copies(fx, W, off, 1.0):
            for i in range(2):
                _seg(ctx, (x - 14 + i * 4, ry + 10 + i * 8), (x + 14 - i * 4, ry + 10 + i * 8), 2,
                     L["lit"], outline=False)

    for i, fx in enumerate(TREE_F):
        for x in _copies(fx, W, off, 1.7):
            _tree(ctx, x, ry, TREE_S[i], TREE_K[i], L)

    for fx in BAMBOO_F:
        for x in _copies(fx, W, off, 1.7):
            for j in range(7):
                bx = x + j * 5 - 15
                hgt = 95 + 16 * ((j * 7) % 3)
                col = _lit((0.25, 0.42, 0.22), L)
                _seg(ctx, (bx, ry + 2), (bx + (j % 2) * 4 - 2, ry - hgt), 3, col, outline=False)
                for k in range(3):
                    yy = ry - hgt * (0.45 + 0.18 * k)
                    _seg(ctx, (bx, yy), (bx + 9, yy - 5), 2, _lit((0.22, 0.38, 0.20), L), outline=False)


# ---------------------------------------------------------------- near
def _tent(ctx, x, gy, L, H=720):
    w, h = 140, 0.13 * H
    lit_left = L["sdx"] > 0
    lit_c = _lit(CLOTH, L)
    dark_c = _lit(shade(CLOTH, 0.68), L)
    _cast(ctx, x, gy, w, h, L, 0.34)
    apex = (x, gy - h)
    bl, br, mid = (x - w / 2, gy), (x + w / 2, gy), (x, gy)
    # hai mảng sáng/tối tách theo đòn dông
    _poly(ctx, [apex, bl, mid], lit_c if lit_left else dark_c)
    _poly(ctx, [apex, mid, br], dark_c if lit_left else lit_c)
    # đòn dông và chóp nhọn
    _seg(ctx, (x - 2, gy - h - 3), apex, 2, _lit(WOOD, L), outline=False)
    _circle(ctx, x, gy - h - 4, 3, _lit(GOLD, L), outline=False)
    # cửa lều hình tam giác tối
    _poly(ctx, [(x - 14, gy), (x, gy - h * 0.5), (x + 14, gy)], (0.10, 0.08, 0.06), outline=False)
    # dải vải đỏ và dây căng hai bên
    _seg(ctx, (x - w * 0.36, gy - h * 0.22), (x + w * 0.36, gy - h * 0.22), 4, _lit(RED, L), outline=False)
    _seg(ctx, (bl[0] - 14, gy - 2), bl, 1.5, (0.18, 0.14, 0.10), outline=False)
    _seg(ctx, (br[0] + 14, gy - 2), br, 1.5, (0.18, 0.14, 0.10), outline=False)


def _rack(ctx, x, gy, L, H=720):
    hh = 0.14 * H
    _cast(ctx, x, gy, 40, hh, L, 0.25)
    _seg(ctx, (x - 18, gy), (x - 18, gy - hh), 4, _lit(WOOD, L))
    _seg(ctx, (x + 18, gy), (x + 18, gy - hh), 4, _lit(WOOD, L))
    _seg(ctx, (x - 22, gy - hh * 0.8), (x + 22, gy - hh * 0.8), 4, _lit(WOOD, L))
    # giáo cắm trên giá, mũi sắt
    for i in range(5):
        sx = x - 14 + i * 7
        _seg(ctx, (sx, gy - hh * 0.8), (sx + 1, gy - hh * 1.4), 2, _lit(WOOD, L), outline=False)
        _poly(ctx, [(sx + 1, gy - hh * 1.4 - 6), (sx - 2, gy - hh * 1.4), (sx + 4, gy - hh * 1.4)],
              _lit(IRON, L), outline=False)


def _drum(ctx, x, gy, L, H=720):
    w, h = 44, 0.09 * H
    _cast(ctx, x, gy, w, h, L, 0.25)
    _poly(ctx, [(x - w / 2, gy - h), (x + w / 2, gy - h), (x + w / 2, gy), (x - w / 2, gy)], _lit(WOOD, L))
    _ell(ctx, x, gy - h, w / 2, 7, _lit(RED, L))
    _ell(ctx, x, gy - h, w / 2 - 6, 4.5, _lit(GOLD, L), 0.9)
    _seg(ctx, (x - w / 2, gy - h * 0.5), (x + w / 2, gy - h * 0.5), 2, _lit(GOLD, L), outline=False)


def _flag(ctx, x, gy, t, L, ph, H=720):
    h = 0.42 * H
    top = (x, gy - h)
    _cast(ctx, x, gy, 5, h, L, 0.22)
    _seg(ctx, (x, gy), top, 4, _lit(WOOD, L))
    w = math.sin(t * 2.2 + ph) * 6
    cl = _lit(RED, L)
    pts = [(x + 2, top[1] + 4), (x + 30, top[1] + 8 + w), (x + 62, top[1] + 2 - w),
           (x + 64, top[1] + 52 + w), (x + 30, top[1] + 56 - w), (x + 2, top[1] + 50)]
    _poly(ctx, pts, cl)
    _seg(ctx, (x + 4, top[1] + 50 + w), (x + 62, top[1] + 52 + w), 3, _lit(GOLD, L), outline=False)
    _circle(ctx, x + 33, top[1] + 28 + w * 0.5, 7, _lit(GOLD, L), outline=False)


def _torch(ctx, x, gy, t, L, ph, H=720):
    h = 0.30 * H
    by = gy - h
    _cast(ctx, x, gy, 5, h, L, 0.22)
    _seg(ctx, (x, gy), (x, by), 5, _lit(WOOD, L))
    _poly(ctx, [(x - 8, by), (x + 8, by), (x + 5, by + 9), (x - 5, by + 9)], _lit(IRON, L), lw=1.5)
    f = 1 + 0.15 * math.sin(t * 11 + ph) + 0.08 * math.sin(t * 17 + ph * 2)
    fy = by - 6
    _ell(ctx, x, fy - 4 * f, 7 * f, 11 * f, (1.0, 0.45, 0.12), 0.95)
    _ell(ctx, x, fy - 2, 4 * f, 7 * f, (1.0, 0.88, 0.45), 0.95)


def _fire(ctx, x, gy, t, L, H=720):
    _seg(ctx, (x - 22, gy - 2), (x + 20, gy - 6), 6, (0.30, 0.18, 0.10))
    _seg(ctx, (x - 18, gy - 6), (x + 22, gy - 1), 6, (0.36, 0.22, 0.12))
    for i in range(3):
        f = 1 + 0.2 * math.sin(t * 9 + i * 2.1)
        fx = x + (i - 1) * 9
        _ell(ctx, fx, gy - 16 - 6 * f, 7 * f, 14 * f, (1.0, 0.45, 0.10), 0.95)
        _ell(ctx, fx, gy - 12, 4 * f, 8 * f, (1.0, 0.85, 0.40), 0.9)


def _near(ctx, W, H, t, cam_x, L):
    off = cam_x * PX_PER_M * PARA["near"]
    gy = 0.82 * H
    g = cairo.LinearGradient(0, gy, 0, H)
    g.add_color_stop_rgb(0, *shade(_lit(EARTH, L), 1.08))
    g.add_color_stop_rgb(1, *shade(_lit(EARTH, L), 0.75))
    ctx.set_source(g)
    ctx.rectangle(-10, gy, W + 20, H - gy + 10)
    ctx.fill()

    # vùng sáng trên đất: quầng dẹt dưới đống lửa và đuốc (ít lần vẽ)
    for fx in FIRE_F:
        for x in _copies(fx, W, off, 1.0):
            ctx.save(); ctx.translate(x, gy + 6); ctx.scale(1.0, 0.3)
            _glow(ctx, 0, 0, 200, (1.0, 0.55, 0.2), 0.35 * L["glow"] + 0.05)
            ctx.restore()
    for fx in TORCH_F:
        for x in _copies(fx, W, off, 1.0):
            ctx.save(); ctx.translate(x, gy); ctx.scale(1.0, 0.28)
            _glow(ctx, 0, 0, 150, L["lit"], 0.4 * L["glow"])
            ctx.restore()

    # hàng rào palisade: cọc nhọn, hai thanh ngang
    for i, fx in enumerate(STAKE_F):
        hh = 0.20 * H * STAKE_H[i]
        for x in _copies(fx, W, off, 1.0):
            _poly(ctx, [(x - 5, gy + 4), (x - 5, gy - hh), (x, gy - hh - 9), (x + 5, gy - hh), (x + 5, gy + 4)],
                  _lit(WOOD, L), lw=1.2)
    for lvl in (0.14, 0.07):
        yy = gy - lvl * H * 1.4
        _seg(ctx, (-off % (NP * W) - 200, yy), (W * 0.22, yy), 4, _lit(WOOD, L), outline=False)
        _seg(ctx, (W * 0.78, yy), (W + 200, yy), 4, _lit(WOOD, L), outline=False)

    for fx in TENT_F:
        for x in _copies(fx, W, off, 1.0):
            _tent(ctx, x, gy + 4, L, H=H)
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
