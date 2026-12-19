# -*- coding: utf-8 -*-
"""BC32 - Trại Tống bờ bắc (preset camp). Bối cảnh cắt giấy 2D, thị sai 3 lớp.

Quy ước:
- Chỉ dùng math, random.Random(seed) (dữ liệu ngẫu nhiên được tạo một lần khi nạp module),
  và ctx của pycairo do bên gọi truyền vào. Không đọc file, không mạng.
- Mốc chiều cao: u = H/720 (đơn vị hình học nhỏ, co theo khung).
- Thị sai: far 5%, mid 25%, near 100% của cam_x * PPM (px/m).
- Cờ Tống: nền xanh chàm đậm, chữ 宋 trắng ngà (khác đỏ của cờ Trần).
- Lớp near chỉ vẽ ở mép trái/phải và dải đất dưới 0.9H, giữa để trống cho nhân vật.
"""
import math
import random

META = {"id": "BC32", "ten": "Trại Tống bờ bắc", "layers": ["sky", "far", "mid", "near"]}

PPM = 6.0  # px trên mỗi mét cam_x
PARALLAX = {"far": 0.05, "mid": 0.25, "near": 1.0}
OUTLINE = (0.10, 0.07, 0.05)
WHITE = (1.0, 1.0, 1.0)


def _hex(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


CANVAS = _hex("#D7C9A5")
CANVAS_DK = _hex("#8D7B5E")
WOOD = _hex("#6D4C2F")
WOOD_DK = _hex("#4A3220")
BANNER = _hex("#1F3A5F")
BANNER_TXT = (0.96, 0.92, 0.78)
GRASS = _hex("#6F8F4A")
GRASS_DK = _hex("#4D6B34")
EARTH = _hex("#9C7A4E")
HILL_FAR = _hex("#7C8C86")
HILL_MID = _hex("#5E7468")
TREE_FAR = _hex("#3F5A45")
RIVER = _hex("#5E8FA0")
IRON = _hex("#8A8F94")

TOD = {
    "dawn": {"top": (0.32, 0.36, 0.52), "bot": (0.98, 0.68, 0.45), "sun": (0.14, 0.52),
             "sun_col": (1.0, 0.75, 0.45), "lit": (1.0, 0.84, 0.70), "amb": (0.50, 0.45, 0.60),
             "ratio": 1.4, "sdir": 1, "sun_on": True, "star": 0.0, "sun_r": 0.05},
    "morning": {"top": (0.38, 0.62, 0.88), "bot": (0.85, 0.93, 0.98), "sun": (0.20, 0.22),
                "sun_col": (1.0, 0.97, 0.85), "lit": (1.0, 0.97, 0.90), "amb": (0.68, 0.74, 0.82),
                "ratio": 0.9, "sdir": 1, "sun_on": True, "star": 0.0, "sun_r": 0.045},
    "noon": {"top": (0.28, 0.55, 0.95), "bot": (0.72, 0.88, 1.0), "sun": (0.50, 0.07),
             "sun_col": (1.0, 1.0, 0.95), "lit": (1.0, 1.0, 0.97), "amb": (0.80, 0.84, 0.90),
             "ratio": 0.18, "sdir": 1, "sun_on": True, "star": 0.0, "sun_r": 0.04},
    "dusk": {"top": (0.22, 0.18, 0.38), "bot": (0.95, 0.48, 0.22), "sun": (0.86, 0.60),
             "sun_col": (1.0, 0.55, 0.25), "lit": (1.0, 0.66, 0.45), "amb": (0.55, 0.42, 0.50),
             "ratio": 1.7, "sdir": -1, "sun_on": True, "star": 0.3, "sun_r": 0.05},
    "night": {"top": (0.02, 0.03, 0.08), "bot": (0.09, 0.11, 0.24), "sun": (0.80, 0.16),
              "sun_col": (0.85, 0.90, 1.0), "lit": (0.38, 0.44, 0.66), "amb": (0.20, 0.24, 0.42),
              "ratio": 0.5, "sdir": -1, "sun_on": False, "star": 1.0, "sun_r": 0.035},
}

# dữ liệu ngẫu nhiên cố định (tạo một lần)
_R = random.Random(32)
STARS = [(_R.random(), _R.random() * 0.45, 0.6 + _R.random() * 1.2, _R.random() * 6.28) for _ in range(60)]
CLOUDS = [(_R.random(), 0.10 + _R.random() * 0.22, 0.8 + _R.random() * 0.6, 0.5 + _R.random() * 1.0)
          for _ in range(6)]
TREES_FAR = [(_R.random(), 0.8 + _R.random() * 1.2) for _ in range(40)]
RIVER_SPARK = [(_R.random(), _R.random()) for _ in range(30)]
TUFTS = [(_R.random(), 0.6 + _R.random() * 0.8, 0.8 + _R.random() * 0.4) for _ in range(34)]


# ---------------------------------------------------------------- tiện ích
def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _mul(a, k):
    return tuple(min(1.0, max(0.0, a[i] * k[i])) for i in range(3))


def _lit(c, L):
    k = [L["amb"][i] * 0.55 + L["lit"][i] * 0.45 for i in range(3)]
    return _mul(c, [x * 1.1 for x in k])


def _air(c, L, k):
    """phối cảnh không khí: xa càng nhạt về màu trời chân trời."""
    return _mix(c, L["bot"], k)


def _shadow_col(c, L):
    return _mul(_lit(c, L), (0.70, 0.68, 0.76))


def _poly(ctx, pts, rgb, ol=True, lw=1.6):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgb(*rgb)
    if ol:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        ctx.set_source_rgb(*OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _circ(ctx, x, y, r, rgb, ol=True, a=1.0):
    ctx.new_path()
    ctx.arc(x, y, max(0.1, r), 0, math.tau)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    if ol:
        ctx.fill_preserve()
        ctx.set_line_width(1.6)
        ctx.set_source_rgb(*OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _seg(ctx, p, q, w, rgb, ol=True):
    ctx.set_line_cap(1)  # ROUND
    if ol:
        ctx.set_line_width(w + 2.5)
        ctx.set_source_rgb(*OUTLINE)
        ctx.move_to(*p)
        ctx.line_to(*q)
        ctx.stroke()
    ctx.set_line_width(w)
    ctx.set_source_rgb(*rgb)
    ctx.move_to(*p)
    ctx.line_to(*q)
    ctx.stroke()


def _xs(f, off, W):
    """các bản sao của một vị trí thế giới (tỉ lệ f trong chu kỳ 2W) nằm gần khung hình."""
    P = 2.0 * W
    b = (f * P + off) % P
    return [x for x in (b - P, b, b + P) if -0.3 * W < x < 1.3 * W]


def _shadow(ctx, x, by, w, h, L, u):
    d = L["sdir"] * h * L["ratio"]
    ctx.set_source_rgba(0.05, 0.03, 0.02, 0.30 if L["sun_on"] else 0.16)
    ctx.move_to(x - w / 2, by)
    ctx.line_to(x + w / 2, by)
    ctx.line_to(x + w / 2 + d, by + 3 * u)
    ctx.line_to(x - w / 2 + d, by + 3 * u)
    ctx.close_path()
    ctx.fill()


# ---------------------------------------------------------------- bầu trời
def _sky(ctx, W, H, t, L):
    n = 7
    band = H * 0.74 / n
    for i in range(n):
        c = _mix(L["top"], L["bot"], (i / (n - 1)) ** 1.6)
        ctx.set_source_rgb(*c)
        ctx.rectangle(0, i * band, W, band + 1)
        ctx.fill()
    if L["star"] > 0:
        for fx, fy, r, ph in STARS:
            a = L["star"] * (0.5 + 0.5 * math.sin(t * 2.0 + ph))
            _circ(ctx, fx * W, fy * H, r * H / 720, (1, 1, 0.95), ol=False, a=a)
    sx, sy = L["sun"][0] * W, L["sun"][1] * H
    rr = L["sun_r"] * H
    if L["sun_on"]:
        _circ(ctx, sx, sy, rr * 1.9, L["sun_col"], ol=False, a=0.22)
        _circ(ctx, sx, sy, rr, L["sun_col"], ol=False)
    else:
        _circ(ctx, sx, sy, rr, (0.90, 0.92, 0.85), ol=False)
        _circ(ctx, sx + rr * 0.45, sy - rr * 0.2, rr * 0.9, L["top"], ol=False)
    cw = _lit(WHITE, L)
    for fx, fy, s, sp in CLOUDS:
        cx = ((fx * W + t * sp * 12) % (W + 320)) - 160
        cy = fy * H
        cs = s * H / 720
        cc = _mix(cw, L["bot"], 0.15)
        _circ(ctx, cx, cy, 26 * cs, cc, ol=False, a=0.92)
        _circ(ctx, cx + 30 * cs, cy - 8 * cs, 32 * cs, cc, ol=False, a=0.92)
        _circ(ctx, cx + 62 * cs, cy, 24 * cs, cc, ol=False, a=0.92)


# ---------------------------------------------------------------- xa (far)
def _ridge(ctx, W, H, base, amp, off, ph, col):
    pts = [(-20.0, H)]
    x = -20.0
    while x <= W + 20:
        xx = x + off
        y = base - amp * (0.5 + 0.3 * math.sin(2 * math.pi * xx / (W * 0.9) + ph)
                          + 0.2 * math.sin(2 * math.pi * xx / (W * 0.37) + ph * 1.7))
        pts.append((x, y))
        x += 16
    pts.append((W + 20.0, H))
    _poly(ctx, pts, col, ol=False)
    ctx.set_line_width(1.2)
    ctx.set_source_rgba(OUTLINE[0], OUTLINE[1], OUTLINE[2], 0.45)
    ctx.move_to(*pts[1])
    for p in pts[2:-1]:
        ctx.line_to(*p)
    ctx.stroke()


def _far(ctx, W, H, t, L, off, u):
    base = 0.56 * H
    _ridge(ctx, W, H, base - 0.10 * H, 0.10 * H, off * 1.0, 0.4, _air(_lit(HILL_FAR, L), L, 0.55))
    _ridge(ctx, W, H, base, 0.07 * H, off * 1.0, 2.1, _air(_lit(HILL_FAR, L), L, 0.35))
    # cây xa
    for fx, r in TREES_FAR:
        for x in _xs(fx, off, W):
            _circ(ctx, x, 0.60 * H - 6 * u, r * 12 * u, _air(_lit(TREE_FAR, L), L, 0.45), ol=False)
    # sông Cầu: dải nước phẳng, có vệt sáng
    ry0, ry1 = 0.60 * H, 0.655 * H
    wave = 3 * u * math.sin(off * 0.01)
    rv = _air(_lit(RIVER, L), L, 0.35)
    _poly(ctx, [(0, ry0 + wave), (W, ry0 - wave), (W, ry1 - wave), (0, ry1 + wave)], rv, ol=False)
    for fx, fy in RIVER_SPARK:
        for x in _xs(fx, off * 0.5, W):
            y = ry0 + (ry1 - ry0) * (0.2 + 0.6 * fy)
            ctx.set_source_rgba(1, 1, 0.95, 0.35 + 0.25 * math.sin(t * 2 + fx * 9))
            ctx.set_line_width(1.4)
            ctx.move_to(x - 10 * u, y)
            ctx.line_to(x + 10 * u, y)
            ctx.stroke()


# ---------------------------------------------------------------- vật thể giữa (mid)
def _tent(ctx, x, by, u, L):
    hw, ht = 75 * u, 110 * u
    ap = (x, by - ht)
    _shadow(ctx, x, by, 2 * hw, ht, L, u)
    lit = _lit(CANVAS, L)
    sh = _shadow_col(CANVAS, L)
    _poly(ctx, [(x - hw, by), ap, (x + hw, by)], lit, ol=False)
    if L["sdir"] > 0:
        _poly(ctx, [ap, (x + hw, by), (x, by)], sh, ol=False)
    else:
        _poly(ctx, [ap, (x - hw, by), (x, by)], sh, ol=False)
    _seg(ctx, (x - hw * 0.6, by - 50 * u), (x - hw * 1.15, by), 1.6 * u, ROPE_C)
    _seg(ctx, (x + hw * 0.6, by - 50 * u), (x + hw * 1.15, by), 1.6 * u, ROPE_C)
    _poly(ctx, [(x - 18 * u, by), (x, by - 56 * u), (x + 18 * u, by)], (0.20, 0.14, 0.10), lw=1.2)
    ctx.set_line_width(2.0)
    ctx.set_source_rgb(*OUTLINE)
    ctx.move_to(x - hw, by); ctx.line_to(*ap); ctx.line_to(x + hw, by); ctx.stroke()


ROPE_C = (0.31, 0.23, 0.16)


def _banner(ctx, x, by, u, t, L):
    top = by - 190 * u
    _seg(ctx, (x, by), (x, top), 4 * u, WOOD)
    w = math.sin(t * 2.6 + x * 0.02) * 5 * u
    col = _lit(BANNER, L)
    _poly(ctx, [(x + 2, top), (x + 70 * u + w, top + 4 * u), (x + 68 * u, top + 52 * u + w * 0.5),
                (x + 2, top + 60 * u)], col)
    ctx.select_font_face("Noto Serif CJK SC", 0, 1)
    ctx.set_font_size(26 * u)
    ext = ctx.text_extents("宋")
    ctx.move_to(x + 35 * u - ext.width / 2, top + 38 * u)
    ctx.set_source_rgb(*_lit(BANNER_TXT, L))
    ctx.show_text("宋")


def _trebuchet(ctx, x, by, u, L):
    _shadow(ctx, x, by, 120 * u, 180 * u, L, u)
    wood = _lit(WOOD, L)
    _poly(ctx, [(x - 75 * u, by - 8 * u), (x + 75 * u, by - 8 * u), (x + 75 * u, by), (x - 75 * u, by)], wood)
    _seg(ctx, (x - 45 * u, by), (x - 5 * u, by - 140 * u), 10 * u, wood)
    _seg(ctx, (x + 45 * u, by), (x + 5 * u, by - 140 * u), 10 * u, wood)
    pv = (x, by - 140 * u)
    ang = math.radians(-38)
    ux, uy = math.cos(ang), math.sin(ang)
    end = (pv[0] + ux * 170 * u, pv[1] + uy * 170 * u)
    back = (pv[0] - ux * 68 * u, pv[1] - uy * 68 * u)
    _seg(ctx, back, end, 9 * u, wood)
    _poly(ctx, [(back[0] - 16 * u, back[1] - 14 * u), (back[0] + 16 * u, back[1] - 14 * u),
                (back[0] + 16 * u, back[1] + 4 * u), (back[0] - 16 * u, back[1] + 4 * u)], _lit(IRON, L))
    _seg(ctx, end, (end[0] - 22 * u, end[1] + 40 * u), 1.6 * u, ROPE_C)
    _circ(ctx, pv[0], pv[1], 6 * u, _lit(IRON, L))


def _fire(ctx, x, by, u, t, L):
    _seg(ctx, (x - 14 * u, by - 3 * u), (x + 14 * u, by + 2 * u), 5 * u, WOOD, ol=False)
    fl = math.sin(t * 9) * 2.5 * u
    _poly(ctx, [(x - 9 * u, by - 2 * u), (x + 9 * u, by - 2 * u), (x + fl, by - 30 * u)],
          _lit((1.0, 0.55, 0.15), L), lw=1.0)
    for i in range(4):
        ph = (t * 0.25 + i / 4.0) % 1.0
        sx = x + math.sin(ph * 6 + i) * 12 * u
        sy = by - 40 * u - ph * 160 * u
        _circ(ctx, sx, sy, (6 + ph * 18) * u, (0.6, 0.6, 0.62), ol=False, a=0.45 * (1 - ph))


def _barrels(ctx, x, by, u, L):
    for i in range(2):
        bx = x + i * 26 * u
        _poly(ctx, [(bx - 10 * u, by), (bx + 10 * u, by), (bx + 10 * u, by - 26 * u), (bx - 10 * u, by - 26 * u)],
              _lit(WOOD, L), lw=1.4)
        _seg(ctx, (bx - 10 * u, by - 18 * u), (bx + 10 * u, by - 18 * u), 1.6 * u, _lit(IRON, L), ol=False)


def _mid(ctx, W, H, t, L, off, u):
    gy = 0.66 * H
    _poly(ctx, [(0, gy), (W, gy), (W, H), (0, H)], _lit(GRASS, L), ol=False)
    _poly(ctx, [(0, gy + 6 * u), (W, gy + 6 * u), (W, gy + 12 * u), (0, gy + 12 * u)], _lit(GRASS_DK, L), ol=False)
    # hàng rào nhọn (hàng cọc gỗ)
    fy = 0.70 * H
    step = 24 * u
    n = int(W / step) + 3
    for i in range(n):
        sx = (i * step + off) % (W + step) - step / 2
        _poly(ctx, [(sx - 8 * u, fy), (sx + 8 * u, fy), (sx + 8 * u, fy - 52 * u), (sx, fy - 60 * u),
                    (sx - 8 * u, fy - 52 * u)], _lit(WOOD, L), lw=1.2)
    by = 0.74 * H
    for f in (0.10, 0.36, 0.62, 0.88):
        for x in _xs(f, off, W):
            _tent(ctx, x, by, u, L)
    for f in (0.24, 0.50, 0.76):
        for x in _xs(f, off, W):
            _banner(ctx, x - 6 * u, by + 6 * u, u, t + f * 5, L)
    for x in _xs(0.47, off, W):
        _trebuchet(ctx, x, by + 14 * u, u, L)
    for x in _xs(0.22, off, W):
        _barrels(ctx, x, by + 22 * u, u, L)
    for x in _xs(0.34, off, W):
        _fire(ctx, x, by + 30 * u, u, t, L)


# ---------------------------------------------------------------- tiền cảnh (near)
def _near(ctx, W, H, t, L, off, u):
    gy = 0.90 * H
    _poly(ctx, [(0, gy), (W, gy), (W, H), (0, H)], _lit(EARTH, L), ol=False)
    for fx, hh, sw in TUFTS:
        x = fx * W + math.sin(t * 1.6 + fx * 10) * 2 * u + off * 0.02
        h = hh * 38 * u
        col = _lit(GRASS_DK, L)
        for k, lean in enumerate((-0.35, 0.0, 0.35)):
            tip = (x + lean * h * sw, gy + 4 * u - h)
            _poly(ctx, [(x - 4 * u, gy + 6 * u), (x + 4 * u, gy + 6 * u), tip], col, lw=1.1)
    # cột tre / cọc gỗ ở mép trái và phải (không vào vùng nhân vật giữa)
    edge = [(0.035 * W, 0.42 * H), (0.965 * W, 0.50 * H)]
    for ex, top_y in edge:
        ex = ex + off * 0.02
        _seg(ctx, (ex, H), (ex, top_y), 10 * u, WOOD_DK)
        _seg(ctx, (ex, top_y + 30 * u), (ex - 26 * u, top_y + 6 * u), 2 * u, WOOD_DK)


# ---------------------------------------------------------------- API
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """vẽ bối cảnh trại Tống; khung W x H px. Xem mô tả module để biết tham số."""
    L = TOD.get(tod, TOD["morning"])
    u = H / 720.0
    names = ["sky", "far", "mid", "near"] if layer == "all" else [layer]
    ctx.save()
    for name in names:
        if name == "sky":
            _sky(ctx, W, H, t, L)
        elif name == "far":
            _far(ctx, W, H, t, L, -cam_x * PPM * PARALLAX["far"], u)
        elif name == "mid":
            _mid(ctx, W, H, t, L, -cam_x * PPM * PARALLAX["mid"], u)
        elif name == "near":
            _near(ctx, W, H, t, L, -cam_x * PPM * PARALLAX["near"], u)
    ctx.restore()
