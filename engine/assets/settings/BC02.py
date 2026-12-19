# -*- coding: utf-8 -*-
"""BC02 - Cung điện Cổ Loa (nội cảnh, buổi chiều, phim P01).
Bối cảnh cắt giấy 2D vẽ bằng cairo. Khung W x H pixel.
Thị sai: far 5%, mid 25%, near 100% so với cam_x.
Lớp near chỉ có vật ở mép trái/phải; vùng giữa dưới để trống cho nhân vật.
Chỉ dùng math, random (Random(seed) cố định) và cairo."""
import math
import random
import cairo

META = {
    "id": "BC02",
    "ten": "Cung điện Cổ Loa",
    "layers": ["sky", "far", "mid", "near"],
    "loai": "Nội cảnh",
    "preset": "palace",
    "phim": "P01",
    "gio_thoi_tiet": "Chiều",
    "parallax": "cột gỗ, mái cong, trống đồng",
}

PX_PER_M = 40.0
PARALLAX = {"far": 0.05, "mid": 0.25, "near": 1.0}
SEED = 2202
OUTLINE = (0.10, 0.07, 0.05)

ROOF = "#3E4A55"
ROOF_RIDGE = "#2A323B"
LACQUER = "#7A2E1F"
WALL = "#3A2418"
EARTH = "#A08060"
STONE = "#8C8478"
FLOOR = "#9A6B43"
BRONZE = "#9C7A3C"
PATINA = "#3E6B5E"
LEAF_DARK = "#2F4F35"
LEAF = "#4E7A46"
BAMBOO = "#6E9A4E"
WOOD_DARK = "#6B4A2A"
PAPER = "#F3E6C4"

TOD = {
    "dawn":    {"top": "#3E4A7A", "bottom": "#F2A57A", "sun": (0.08, 0.58), "elev": 0.25,
                "sun_col": "#FFB36B", "amb": "#E8A07A", "bright": 0.78, "tint_a": 0.10,
                "shadow_a": 0.22, "night": False},
    "morning": {"top": "#7FB8E0", "bottom": "#E9F3F7", "sun": (0.20, 0.25), "elev": 0.60,
                "sun_col": "#FFF3C4", "amb": "#FFF0D0", "bright": 1.00, "tint_a": 0.0,
                "shadow_a": 0.30, "night": False},
    "noon":    {"top": "#4A9BD8", "bottom": "#CFE8F5", "sun": (0.50, 0.04), "elev": 1.00,
                "sun_col": "#FFFBEA", "amb": "#FFFFFF", "bright": 1.05, "tint_a": 0.0,
                "shadow_a": 0.34, "night": False},
    "dusk":    {"top": "#3B3365", "bottom": "#E8703E", "sun": (0.90, 0.55), "elev": 0.20,
                "sun_col": "#FFA050", "amb": "#F0A070", "bright": 0.85, "tint_a": 0.12,
                "shadow_a": 0.26, "night": False},
    "night":   {"top": "#0B1028", "bottom": "#243A5E", "sun": (0.78, 0.18), "elev": 0.10,
                "sun_col": "#C8D8FF", "amb": "#6A7EB0", "bright": 0.50, "tint_a": 0.35,
                "shadow_a": 0.12, "night": True},
}


# ---------------------------------------------------------------- tiện ích màu/hình
def _rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def _col(c):
    """Chấp nhận cả chuỗi hex lẫn bộ (r, g, b)."""
    return _rgb(c) if isinstance(c, str) else tuple(c)


def _mix(a, b, t):
    a, b = _col(a), _col(b)
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _shade(c, k):
    return tuple(min(1.0, v * k) for v in _col(c))


def _set(ctx, c, a=1.0):
    c = _col(c)
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _poly(ctx, pts, c, outline=True, lw=1.6):
    ctx.new_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _set(ctx, c)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _set(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _rect(ctx, x, y, w, h, c, outline=True, lw=1.6):
    _poly(ctx, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], c, outline, lw)


def _circle(ctx, x, y, r, c, outline=False, lw=1.2):
    ctx.new_path()
    ctx.arc(x, y, r, 0, math.tau)
    _set(ctx, c)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _set(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _line(ctx, p, q, w, c, a=1.0):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(w)
    _set(ctx, c, a)
    ctx.move_to(*p)
    ctx.line_to(*q)
    ctx.stroke()


def _band(ctx, cx, cy, rx, ry, th, a0, a1, c, n=40):
    """Dải cong (vòng thành đất) giữa hai elip, góc a0..a1."""
    outer, inner = [], []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        outer.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
        inner.append((cx + (rx - th) * math.cos(a), cy + (ry - th * 0.6) * math.sin(a)))
    _poly(ctx, outer + inner[::-1], c, outline=False)


def _tiles(xw, off, P, W, margin=0.25):
    """Vị trí màn hình của vật ở toạ độ thế giới xw, lặp theo chu kỳ P (wrap seamless)."""
    base = (xw - off) % P
    out = []
    for k in (-1, 0, 1, 2):
        sx = base + k * P
        if -margin * W <= sx <= W * (1 + margin):
            out.append(sx)
    return out


def _in_edge(sx, W):
    """Lớp near: chỉ cho phép vật ở mép trái/phải, giữa để trống."""
    return sx < 0.14 * W or sx > 0.86 * W


# ---------------------------------------------------------------- ánh sáng
def _light(tod, W, H):
    cfg = TOD[tod]
    sx, sy = cfg["sun"]
    e = cfg["elev"]
    length = 0.25 + 1.6 * (1.0 - e)
    dirx = 1.0 if sx < 0.5 else -1.0
    k = length * (0.4 + abs(sx - 0.5))
    return {
        "cfg": cfg, "tod": tod, "night": cfg["night"],
        "top": _rgb(cfg["top"]), "bottom": _rgb(cfg["bottom"]),
        "sun": (sx * W, sy * H), "sun_col": _rgb(cfg["sun_col"]),
        "amb": _rgb(cfg["amb"]), "bright": cfg["bright"], "tint_a": cfg["tint_a"],
        "shadow_a": cfg["shadow_a"], "lit_left": sx < 0.5, "dirx": dirx, "k": k,
    }


def _faces(L, base):
    """Mặt sáng và mặt tối của một màu (ánh sáng một nguồn)."""
    lit = _shade(_mix(base, L["amb"], 0.12), L["bright"])
    return lit, _shade(lit, 0.66)


def _cast(ctx, L, x, gy, w, h, strength=1.0):
    """Bóng đổ của vật cao h đặt trên mặt phẳng y = gy."""
    dx = L["dirx"] * L["k"] * h * strength
    dy = 0.03 * h + 6
    pts = [(x - w / 2, gy), (x + w / 2, gy), (x + w / 2 + dx, gy + dy), (x - w / 2 + dx, gy + dy)]
    ctx.new_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgba(0.08, 0.05, 0.03, L["shadow_a"])
    ctx.fill()


def _tint(ctx, W, H, L):
    if L["tint_a"] > 0:
        _set(ctx, L["amb"], L["tint_a"])
        ctx.rectangle(0, 0, W, H)
        ctx.fill()


# ---------------------------------------------------------------- bầu trời
def _sky(ctx, W, H, cam, t, L):
    g = cairo.LinearGradient(0, 0, 0, H * 0.8)
    g.add_color_stop_rgb(0, *L["top"])
    g.add_color_stop_rgb(1, *L["bottom"])
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()

    sx, sy = L["sun"]
    if L["night"]:
        rng = random.Random(SEED)
        for _ in range(70):
            x, y = rng.random() * W, rng.random() * H * 0.55
            _circle(ctx, x, y, 0.6 + rng.random() * 1.2, (0.95, 0.95, 1.0))
        _circle(ctx, sx, sy, 0.035 * H, (0.93, 0.94, 0.85))
    else:
        r = 0.22 * H
        rg = cairo.RadialGradient(sx, sy, 0, sx, sy, r)
        c = L["sun_col"]
        rg.add_color_stop_rgba(0, c[0], c[1], c[2], 0.85)
        rg.add_color_stop_rgba(0.25, c[0], c[1], c[2], 0.35)
        rg.add_color_stop_rgba(1, c[0], c[1], c[2], 0.0)
        ctx.set_source(rg)
        ctx.arc(sx, sy, r, 0, math.tau)
        ctx.fill()
        _circle(ctx, sx, sy, 0.03 * H, L["sun_col"])

        rng = random.Random(SEED + 1)
        Pc = 1.8 * W
        clouds = [(rng.random() * Pc, 0.12 + rng.random() * 0.22, 0.6 + rng.random() * 0.7) for _ in range(7)]
        off = cam * PX_PER_M * 0.01 + t * 8.0
        cc = _mix((1, 1, 1), L["bottom"], 0.25)
        for xw, yf, s in clouds:
            for sxx in _tiles(xw, off, Pc, W, 0.2):
                y = yf * H
                for dx, dy, rr in ((0, 0, 26), (34, 6, 20), (-30, 8, 18), (62, 12, 12)):
                    _circle(ctx, sxx + dx * s, y + dy * s, rr * s, cc)


# ---------------------------------------------------------------- xa (far)
def _far(ctx, W, H, cam, t, L):
    off = cam * PX_PER_M * PARALLAX["far"]
    P = 2.0 * W
    gy = 0.62 * H
    haze = _mix(_rgb("#7F9A8E"), L["bottom"], 0.35)
    fog = _mix(haze, L["amb"], 0.2)

    pts = [(-20, H)]
    x = -20.0
    while x <= W + 20:
        wx = (x + off) / P * math.tau
        y = gy - 0.05 * H * (0.6 + 0.4 * math.sin(wx)) - 0.03 * H * math.sin(wx * 2.7 + 1.1)
        pts.append((x, y))
        x += 8
    pts.append((W + 20, H))
    _poly(ctx, pts, _mix(haze, (0.3, 0.35, 0.3), 0.3), outline=False)

    earth = _shade(_mix(_rgb("#7C6A4B"), L["amb"], 0.1), L["bright"] * 0.9)
    for sxx in _tiles(0.5 * W, off, P, W):
        _band(ctx, sxx, gy - 0.01 * H, 0.36 * W, 0.11 * H, 0.035 * H, math.pi, math.tau, earth)
        _band(ctx, sxx, gy - 0.01 * H, 0.25 * W, 0.075 * H, 0.03 * H, math.pi * 1.05, math.tau * 0.92, earth)
        _band(ctx, sxx, gy - 0.01 * H, 0.14 * W, 0.04 * H, 0.025 * H, math.pi, math.tau, _shade(earth, 0.85))

    rng = random.Random(SEED + 7)
    trees = [(rng.random() * P, 0.5 + rng.random() * 0.25, 0.9 + rng.random() * 0.8) for _ in range(34)]
    for xw, yf, s in trees:
        for sxx in _tiles(xw, off, P, W, 0.1):
            r = 0.035 * H * s
            _circle(ctx, sxx, gy - r * 0.4 - (1 - yf) * 0.08 * H, r, _mix(fog, _rgb("#4F6B5E"), 0.5))
    _tint(ctx, W, H, L)


# ---------------------------------------------------------------- nền giữa (mid)
def _roof_path(ctx, cx, y, w, h):
    ridge = w * 0.16
    ctx.new_path()
    ctx.move_to(cx - w / 2, y + h * 0.10)
    ctx.curve_to(cx - w * 0.36, y + h * 0.45, cx - ridge * 1.6, y - h * 0.05, cx - ridge, y)
    ctx.line_to(cx + ridge, y)
    ctx.curve_to(cx + ridge * 1.6, y - h * 0.05, cx + w * 0.36, y + h * 0.45, cx + w / 2, y + h * 0.10)
    # đầu đao cong
    ctx.curve_to(cx + w * 0.47, y + h * 0.20, cx + w * 0.46, y + h * 0.40, cx + w * 0.40, y + h * 0.55)
    ctx.line_to(cx - w * 0.40, y + h * 0.55)
    ctx.curve_to(cx - w * 0.46, y + h * 0.40, cx - w * 0.47, y + h * 0.20, cx - w / 2, y + h * 0.10)
    ctx.close_path()


def _roof(ctx, L, cx, y, w, h):
    lit, dk = _faces(L, ROOF)
    _roof_path(ctx, cx, y, w, h)
    _set(ctx, lit)
    ctx.fill_preserve()
    ctx.set_line_width(1.8)
    _set(ctx, OUTLINE)
    ctx.stroke()
    ctx.save()
    if L["lit_left"]:
        ctx.rectangle(cx + w * 0.05, y - h, w, h * 3)
    else:
        ctx.rectangle(cx - w * 1.05, y - h, w, h * 3)
    ctx.clip()
    _roof_path(ctx, cx, y, w, h)
    _set(ctx, dk)
    ctx.fill()
    ctx.restore()
    for i in range(1, 4):
        yy = y + h * 0.13 * i
        _line(ctx, (cx - w * 0.36 + i * 4, yy), (cx + w * 0.36 - i * 4, yy), 1.0, ROOF_RIDGE, 0.7)
    _rect(ctx, cx - w * 0.18, y - h * 0.06, w * 0.36, h * 0.1, _shade(lit, 0.85), outline=True, lw=1.2)
    for s in (-1, 1):
        _circle(ctx, cx + s * w * 0.46, y + h * 0.05, 0.02 * w + 2, _shade(lit, 0.9), outline=True, lw=1.2)


def _pillar(ctx, L, x, yb, h, w, base=LACQUER):
    lit, dk = _faces(L, base)
    _rect(ctx, x - w / 2, yb - h, w, h, lit)
    sw = w * 0.4
    if L["lit_left"]:
        _rect(ctx, x + w / 2 - sw, yb - h, sw, h, dk, outline=False)
    else:
        _rect(ctx, x - w / 2, yb - h, sw, h, dk, outline=False)
    stone = _shade(_mix(STONE, L["amb"], 0.1), L["bright"])
    _poly(ctx, [(x - w * 0.85, yb), (x + w * 0.85, yb), (x + w * 0.6, yb - h * 0.035), (x - w * 0.6, yb - h * 0.035)],
          stone, lw=1.2)
    _rect(ctx, x - w * 0.9, yb - h - w * 0.4, w * 1.8, w * 0.4, _shade(lit, 0.92), lw=1.2)


def _lantern(ctx, L, x, y, H):
    """Đèn lồng giấy treo dưới mái."""
    _line(ctx, (x, y - 0.03 * H), (x, y), 1.0, OUTLINE)
    lit = _shade(_mix("#C8402A", L["amb"], 0.15), L["bright"])
    ctx.save()
    ctx.translate(x, y + 0.035 * H)
    ctx.scale(0.7, 1.0)
    ctx.arc(0, 0, 0.03 * H, 0, math.tau)
    ctx.restore()
    _set(ctx, lit)
    ctx.fill_preserve()
    _set(ctx, OUTLINE)
    ctx.set_line_width(1.2)
    ctx.stroke()
    _line(ctx, (x, y + 0.01 * H), (x, y + 0.06 * H), 1.0, _shade(lit, 1.3), 0.8)


def _banyan(ctx, L, x, gy, H):
    trunk = _shade(_mix("#5A4632", L["amb"], 0.1), L["bright"])
    _cast(ctx, L, x, gy, 0.12 * H, 0.42 * H, 0.6)
    for dx in (-0.05, 0.0, 0.05):
        _poly(ctx, [(x + dx * H - 0.02 * H, gy), (x + dx * H + 0.02 * H, gy),
                    (x + dx * H * 1.5 + 0.01 * H, gy - 0.36 * H), (x + dx * H * 1.5 - 0.01 * H, gy - 0.36 * H)], trunk)
    cy = gy - 0.40 * H
    dark = _shade(_mix(LEAF_DARK, L["amb"], 0.1), L["bright"])
    mid = _shade(_mix(LEAF, L["amb"], 0.1), L["bright"])
    hi = _shade(_mix(LEAF, L["amb"], 0.25), L["bright"])
    # tán phân lớp: tối ở dưới, sáng ở phía mặt trời
    for dx, dy, r in ((-0.12, 0.02, 0.10), (0.12, 0.02, 0.10), (0.0, 0.03, 0.12)):
        _circle(ctx, x + dx * H, cy + dy * H, r * H, dark, outline=True, lw=1.4)
    for dx, dy, r in ((-0.09, -0.02, 0.09), (0.02, -0.05, 0.11), (0.11, -0.01, 0.08), (-0.04, 0.04, 0.08)):
        _circle(ctx, x + dx * H, cy + dy * H, r * H, mid, outline=True, lw=1.4)
    for dx, dy, r in ((-0.03, -0.09, 0.05), (0.05, -0.07, 0.04)):
        _circle(ctx, x + dx * H, cy + dy * H, r * H, hi, outline=False)
    for dx in (-0.14, -0.06, 0.04, 0.13):
        xr = x + dx * H
        _line(ctx, (xr, cy + 0.08 * H), (xr - 0.005 * H, gy - 0.12 * H), 1.4, _shade(trunk, 1.2), 0.8)


def _bamboo(ctx, L, x, gy, H, rng):
    cols = _shade(_mix(BAMBOO, L["amb"], 0.12), L["bright"])
    leaf = _shade(_mix(LEAF, L["amb"], 0.1), L["bright"])
    for i in range(7):
        xx = x + (i - 3) * 0.018 * H
        h = (0.55 + rng.random() * 0.2) * H
        _line(ctx, (xx, gy), (xx + (rng.random() - 0.5) * 0.02 * H, gy - h), 0.012 * H, cols)
        for j in range(4):
            yy = gy - h * (0.45 + j * 0.15)
            _line(ctx, (xx - 0.004 * H, yy), (xx + 0.004 * H, yy), 0.5, _shade(cols, 0.8))
        for j in range(4):
            yy = gy - h * (0.66 + j * 0.08)
            s = 1 if j % 2 else -1
            for k in range(2):
                _poly(ctx, [(xx, yy), (xx + s * (0.05 + 0.01 * k) * H, yy - (0.02 + 0.01 * k) * H),
                            (xx + s * 0.02 * H, yy + 0.01 * H)], leaf, lw=0.8)


def _drum(ctx, L, x, gy, H):
    """Trống đồng trên giá gỗ, có bóng đổ."""
    r = 0.075 * H
    _cast(ctx, L, x, gy, 1.6 * r, 0.05 * H, 0.5)
    _rect(ctx, x - r * 0.8, gy - 0.05 * H, r * 1.6, 0.05 * H, _shade(WOOD_DARK, L["bright"]))
    top = gy - 0.05 * H - 0.12 * H
    bronze = _shade(_mix(BRONZE, L["amb"], 0.1), L["bright"])
    dark = _shade(bronze, 0.6)
    _rect(ctx, x - r, top, 2 * r, 0.12 * H, bronze)
    _rect(ctx, x + r * 0.35, top, r * 0.65, 0.12 * H, dark, outline=False)
    ctx.save()
    ctx.translate(x, top)
    ctx.scale(1.0, 0.28)
    ctx.arc(0, 0, r, 0, math.tau)
    ctx.restore()
    _set(ctx, _shade(bronze, 1.1))
    ctx.fill_preserve()
    _set(ctx, OUTLINE)
    ctx.set_line_width(1.5)
    ctx.stroke()
    for rr in (0.75, 0.55, 0.35):
        ctx.save()
        ctx.translate(x, top)
        ctx.scale(1.0, 0.28)
        ctx.arc(0, 0, r * rr, 0, math.tau)
        ctx.restore()
        ctx.set_line_width(1.0)
        _set(ctx, dark)
        ctx.stroke()
    for i in range(12):
        a = i * math.tau / 12
        _line(ctx, (x + math.cos(a) * r * 0.2, top + math.sin(a) * r * 0.2 * 0.28),
              (x + math.cos(a) * r * 0.5, top + math.sin(a) * r * 0.5 * 0.28), 1.0, dark)
    _circle(ctx, x, top, r * 0.1, dark)
    patina = _shade(PATINA, L["bright"])
    _circle(ctx, x - r * 0.5, top + 0.06 * H, 0.012 * H, patina)
    _circle(ctx, x + r * 0.45, top + 0.09 * H, 0.009 * H, patina)


def _altar(ctx, L, cx, yf, W, H):
    """Bàn thờ gỗ sơn son với nến và đĩa lễ, đặt giữa điện."""
    w, h = 0.13 * W, 0.05 * H
    _cast(ctx, L, cx, yf + 0.01 * H, w, h, 0.6)
    lit, dk = _faces(L, LACQUER)
    _rect(ctx, cx - w / 2, yf - h, w, h, lit)
    _rect(ctx, cx - w / 2 + w * 0.6, yf - h, w * 0.4, h, dk, outline=False)
    _rect(ctx, cx - w * 0.55, yf - h - 0.012 * H, w * 1.1, 0.012 * H, _shade(lit, 0.9), lw=1.0)
    for s in (-1, 1):
        cx2 = cx + s * w * 0.3
        _line(ctx, (cx2, yf - h - 0.012 * H), (cx2, yf - h - 0.04 * H), 2.0, _shade(_rgb(PAPER), 0.9))
        _circle(ctx, cx2, yf - h - 0.045 * H, 0.004 * H, (1.0, 0.8, 0.35))
    _poly(ctx, [(cx - 0.02 * W, yf - h - 0.012 * H), (cx + 0.02 * W, yf - h - 0.012 * H),
                (cx + 0.015 * W, yf - h - 0.02 * H), (cx - 0.015 * W, yf - h - 0.02 * H)],
          _shade(BRONZE, L["bright"]), lw=1.0)


def _mat(ctx, L, cx, yf, W, H):
    """Chiếu cói trải trước bàn thờ."""
    w = 0.30 * W
    _rect(ctx, cx - w / 2, yf + 0.01 * H, w, 0.02 * H, _shade(_mix("#C9B070", L["amb"], 0.1), L["bright"]), lw=1.0)
    for i in range(1, 6):
        _line(ctx, (cx - w / 2, yf + 0.01 * H + i * 0.0035 * H), (cx + w / 2, yf + 0.01 * H + i * 0.0035 * H),
              0.8, _shade("#C9B070", 0.7), 0.8)


def _hall(ctx, L, cx, yf, W, H):
    """Điện chính: bệ đất nện, nền tối, cột son, mái hai tầng, đèn lồng, bàn thờ."""
    bw = 0.52 * W
    earth = _shade(_mix(EARTH, L["amb"], 0.1), L["bright"])
    _cast(ctx, L, cx, yf + 0.07 * H, 2 * bw, 0.06 * H, 0.4)
    _poly(ctx, [(cx - bw, yf), (cx + bw, yf), (cx + bw + 0.02 * W, yf + 0.07 * H), (cx - bw - 0.02 * W, yf + 0.07 * H)],
          earth)
    _rect(ctx, cx - bw, yf, 2 * bw, 0.012 * H, _shade(earth, 1.1), lw=1.0)
    for i in range(3):
        _rect(ctx, cx - 0.07 * W - i * 6, yf + 0.07 * H - (i + 1) * 0.02 * H,
              0.14 * W + i * 12, 0.02 * H, _shade(earth, 0.9 - i * 0.05), lw=1.0)

    ph = 0.27 * H
    top = yf - ph
    bw2 = 0.36 * W
    _rect(ctx, cx - bw2, top, 2 * bw2, ph, _shade(WALL, L["bright"]), outline=False)
    for i in range(-2, 3):
        _pillar(ctx, L, cx + i * 0.09 * W, yf, ph, 0.028 * W, LACQUER)
    _rect(ctx, cx - 0.04 * W, top + 0.08 * H, 0.08 * W, ph - 0.08 * H, _shade(WALL, 0.8), outline=False)
    _mat(ctx, L, cx, yf, W, H)
    _altar(ctx, L, cx, yf, W, H)
    _roof(ctx, L, cx, top - 0.03 * H, 0.98 * W, 0.12 * H)
    _roof(ctx, L, cx, top - 0.16 * H, 0.62 * W, 0.10 * H)
    _rect(ctx, cx - 0.28 * W, top - 0.26 * H, 0.56 * W, 0.02 * H, _shade(ROOF_RIDGE, L["bright"]), lw=1.0)
    for s in (-0.30, 0.30):
        _lantern(ctx, L, cx + s * W, top - 0.02 * H, H)


def _mid(ctx, W, H, cam, t, L):
    off = cam * PX_PER_M * PARALLAX["mid"]
    P = 1.6 * W
    gy = 0.70 * H

    for sxx in _tiles(0.90 * W, off, P, W):
        _banyan(ctx, L, sxx, gy + 0.02 * H, H)
    for xw in (0.08 * W, 1.32 * W):
        for sxx in _tiles(xw, off, P, W):
            _bamboo(ctx, L, sxx, gy + 0.03 * H, H, random.Random(SEED + int(xw)))
    for sxx in _tiles(0.5 * W, off, P, W):
        _hall(ctx, L, sxx, gy, W, H)
    for sxx in _tiles(0.20 * W, off, P, W):
        _drum(ctx, L, sxx, gy + 0.08 * H, H)
    _tint(ctx, W, H, L)


# ---------------------------------------------------------------- tiền cảnh (near)
def _near_top(ctx, W, H, L):
    eave = _shade(ROOF, L["bright"] * 0.85)
    _rect(ctx, 0, 0, W, 0.09 * H, eave, outline=False)
    _rect(ctx, 0, 0.09 * H, W, 0.012 * H, _shade(eave, 0.6), outline=False)


def _near_floor(ctx, W, H, off, L):
    fy = 0.93 * H
    fl = _shade(_mix(FLOOR, L["amb"], 0.1), L["bright"])
    _rect(ctx, 0, fy, W, H - fy, fl, outline=False)
    plank = 0.09 * W
    x = -((off % plank) - plank)
    while x < W + plank:
        _line(ctx, (x, fy), (x - 0.02 * W, H), 1.2, _shade(fl, 0.7), 0.9)
        x += plank
    _line(ctx, (0, fy), (W, fy), 2.0, _shade(fl, 0.6))


def _near_pillars(ctx, W, H, off, L):
    fy = 0.93 * H
    for xw in (0.03 * W, 0.97 * W):
        for sxx in _tiles(xw, off, W, W, 0.1):
            if not _in_edge(sxx, W):
                continue
            _cast(ctx, L, sxx, fy, 0.05 * W, 0.8 * H, 1.0)
            _pillar(ctx, L, sxx, fy, 0.80 * H, 0.05 * W, LACQUER)
            _line(ctx, (sxx + 0.035 * W, 0.12 * H), (sxx + 0.035 * W, fy), 0.4,
                  _shade(BAMBOO, 0.7), 0.5)


def _near(ctx, W, H, cam, t, L):
    off = cam * PX_PER_M * PARALLAX["near"]
    _near_floor(ctx, W, H, off, L)
    _near_pillars(ctx, W, H, off, L)
    _near_top(ctx, W, H, L)
    _tint(ctx, W, H, L)


# ---------------------------------------------------------------- API
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC02. layer: sky | far | mid | near | all.
    cam_x: độ lệch máy (m); far 5%, mid 25%, near 100%. tod: dawn | morning | noon | dusk | night."""
    if tod not in TOD:
        tod = "morning"
    L = _light(tod, W, H)
    order = META["layers"] if layer == "all" else [layer]
    ctx.save()
    for name in order:
        if name == "sky":
            _sky(ctx, W, H, cam_x, t, L)
        elif name == "far":
            _far(ctx, W, H, cam_x, t, L)
        elif name == "mid":
            _mid(ctx, W, H, cam_x, t, L)
        elif name == "near":
            _near(ctx, W, H, cam_x, t, L)
    ctx.restore()
