# -*- coding: utf-8 -*-
"""BC72 – Đồn Khương Thượng và gò Đống Đa (năm 1789).
Gò đất đắp, rào chông tre nhọn, cổng gỗ mái ngói đầu đao, tháp canh cờ vàng không chữ,
cây đa lớn với rễ phụ rủ xuống. Cutout phẳng, nét nâu sẫm, một nguồn sáng theo giờ."""
import math
import cairo
from engine.rig import _poly, _circle, _seg

META = {"id": "BC72", "ten": "Đồn Khương Thượng – gò Đống Đa",
        "layers": ["sky", "far", "mid", "near"]}

PX_PER_M = 12.0
PARA = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}
TAU = math.tau

TOD = {
    "dawn": dict(top=(0.30, 0.36, 0.55), bot=(0.98, 0.66, 0.45), sun=(0.12, 0.62),
                 light=(1.0, 0.72, 0.45), amb=0.80, tint=0.30, shl=2.2, sha=0.30,
                 sun_on=True, moon=False),
    "morning": dict(top=(0.42, 0.67, 0.90), bot=(0.86, 0.94, 1.00), sun=(0.22, 0.18),
                    light=(1.0, 0.97, 0.88), amb=0.95, tint=0.22, shl=1.4, sha=0.26,
                    sun_on=True, moon=False),
    "noon": dict(top=(0.30, 0.58, 0.88), bot=(0.72, 0.88, 0.98), sun=(0.50, 0.06),
                 light=(1.0, 1.0, 0.95), amb=1.0, tint=0.12, shl=0.5, sha=0.20,
                 sun_on=True, moon=False),
    "dusk": dict(top=(0.22, 0.18, 0.38), bot=(0.96, 0.50, 0.30), sun=(0.90, 0.56),
                 light=(1.0, 0.55, 0.30), amb=0.72, tint=0.35, shl=2.4, sha=0.34,
                 sun_on=True, moon=False),
    "night": dict(top=(0.03, 0.04, 0.10), bot=(0.10, 0.12, 0.22), sun=(0.78, 0.14),
                  light=(0.55, 0.62, 0.85), amb=0.40, tint=0.25, shl=1.0, sha=0.22,
                  sun_on=False, moon=True),
}

HILL = (0.42, 0.50, 0.46)
TREE_FAR = (0.30, 0.42, 0.36)
GRASS = (0.44, 0.60, 0.30)
GRASS_HI = (0.52, 0.68, 0.36)
GRASS_SH = (0.34, 0.48, 0.24)
GROUND = (0.50, 0.42, 0.28)
EARTH = (0.58, 0.46, 0.30)
WOOD = (0.42, 0.28, 0.16)
DARKWOOD = (0.24, 0.16, 0.09)
TILE = (0.30, 0.25, 0.22)
TILE_HI = (0.42, 0.36, 0.32)
TREE = (0.24, 0.46, 0.22)
TREE_DK = (0.15, 0.32, 0.16)
TREE_LT = (0.36, 0.58, 0.30)
TRUNK = (0.30, 0.20, 0.12)
BAMBOO = (0.68, 0.62, 0.32)
STRAW = (0.78, 0.66, 0.36)
FLAG = (0.84, 0.64, 0.22)
IRON = (0.45, 0.46, 0.48)
SHADOW = (0.10, 0.08, 0.14)


# ---------------------------------------------------------------- tiện ích
def _h(i):
    """Số giả ngẫu nhiên tất định trong [0, 1)."""
    x = math.sin(i * 12.9898 + 78.233) * 43758.5453
    return x - math.floor(x)


def _lerp(a, b, t):
    return tuple(a[k] + (b[k] - a[k]) * t for k in range(3))


def _mul(c, f):
    return tuple(min(1.0, v * f) for v in c)


def _lit(c, P):
    """Đổi màu phẳng theo nguồn sáng hiện tại."""
    return _mul(_lerp(c, P["light"], P["tint"]), P["amb"])


def _fill(ctx, pts, c, P, outline=True, lw=1.8):
    _poly(ctx, pts, _lit(c, P), outline=outline, lw=lw)


def _ball(ctx, x, y, r, c, P, outline=False):
    _circle(ctx, x, y, r, _lit(c, P), outline=outline, lw=1.5)


def _stem(ctx, p, q, w, c, P, outline=False):
    _seg(ctx, p, q, w, _lit(c, P), outline=outline)


def _block(ctx, x0, y0, x1, y1, c, P, lw=1.8):
    """Khối chữ nhật: mặt khuất tối, mép được nắng có viền sáng."""
    _fill(ctx, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], c, P, lw=lw)
    wd = x1 - x0
    if P["sdir"] > 0:
        strip = [(x1 - 0.28 * wd, y0), (x1, y0), (x1, y1), (x1 - 0.28 * wd, y1)]
        lx = x0 + 0.5 * wd
        _seg(ctx, (x0 + 2, y0 + 2), (lx, y0 + 2), 1.6, _mul(_lit(c, P), 1.25), outline=False)
    else:
        strip = [(x0, y0), (x0 + 0.28 * wd, y0), (x0 + 0.28 * wd, y1), (x0, y1)]
        _seg(ctx, (x1 - 2, y0 + 2), (x0 + 0.5 * wd, y0 + 2), 1.6, _mul(_lit(c, P), 1.25), outline=False)
    _poly(ctx, strip, _mul(_lit(c, P), 0.68), outline=False)


def _shadow(ctx, x, gy, h, w, P):
    """Bóng đổ phẳng trên mặt đất, hướng ra xa mặt trời, gốc khớp chân vật."""
    dx = P["sdir"] * P["shl"] * h * 0.35
    ctx.move_to(x - w / 2, gy)
    ctx.line_to(x + w / 2, gy)
    ctx.line_to(x + w / 2 + dx, gy + 0.04 * h)
    ctx.line_to(x - w / 2 + dx, gy + 0.04 * h)
    ctx.close_path()
    ctx.set_source_rgba(SHADOW[0], SHADOW[1], SHADOW[2], P["sha"])
    ctx.fill()


def _contact(ctx, x, gy, w, P):
    """Bóng tiếp xúc mỏng ngay dưới chân."""
    ctx.save()
    ctx.translate(x, gy)
    ctx.scale(w / 2, 0.035 * w)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(SHADOW[0], SHADOW[1], SHADOW[2], P["sha"] * 1.4)
    ctx.fill()


def _tile(ctx, W, shift, fn):
    """Vẽ nội dung lặp chu kỳ W để không có khoảng trống khi thị sai."""
    for k in (-1, 0, 1):
        ctx.save()
        ctx.translate(k * W - shift, 0)
        fn()
        ctx.restore()


def _params(tod, W, H):
    P = dict(TOD.get(tod, TOD["morning"]))
    P["sdir"] = (0.5 - P["sun"][0]) * 2.0
    P["W"], P["H"] = W, H
    return P


def _hump_y(x, W, H):
    """Sườn gò Đống Đa: đỉnh ở giữa, chân ở 70% chiều cao."""
    cx, rx = 0.5 * W, 0.36 * W
    top, base = 0.42 * H, 0.70 * H
    u = (x - cx) / rx
    if abs(u) >= 1:
        return base
    return base - (base - top) * (math.sqrt(1 - u * u) ** 0.6)


# ---------------------------------------------------------------- trời
def _cloud(ctx, x, y, s, c):
    r = 0.035 * s
    _circle(ctx, x - 1.6 * r, y, r, c, outline=False)
    _circle(ctx, x, y - 0.8 * r, r * 1.3, c, outline=False)
    _circle(ctx, x + 1.6 * r, y, r, c, outline=False)
    _poly(ctx, [(x - 2.6 * r, y + 0.3 * r), (x + 2.6 * r, y + 0.3 * r),
                (x + 2.6 * r, y + r), (x - 2.6 * r, y + r)], c, outline=False)


def _sky(ctx, W, H, t, P):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *P["top"])
    g.add_color_stop_rgb(1, *P["bot"])
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()
    r = 0.05 * H
    sx, sy = P["sun"][0] * W, P["sun"][1] * H
    if P["moon"]:
        for i in range(44):
            _circle(ctx, _h(i) * W, _h(i + 50) * H * 0.5, 0.8 + 1.2 * _h(i + 99),
                    (0.95, 0.95, 0.85), outline=False)
        _circle(ctx, sx, sy, r * 0.85, (0.92, 0.93, 0.85), outline=False)
    if P["sun_on"]:
        glow = _lerp(P["bot"], P["light"], 0.45)
        _circle(ctx, sx, sy, r * 2.4, _lerp(P["bot"], glow, 0.5), outline=False)
        _circle(ctx, sx, sy, r * 1.5, glow, outline=False)
        _circle(ctx, sx, sy, r, P["light"], outline=False)
    cc = _lerp(P["bot"], (1, 1, 1), 0.65 if not P["moon"] else 0.10)
    for i in range(5):
        speed = 5 + 9 * _h(i + 7)
        x = (_h(i) * W + t * speed) % (W + 300) - 150
        y = H * (0.10 + 0.22 * _h(i + 20))
        _cloud(ctx, x, y, 0.6 + 0.8 * _h(i + 30), cc)


# ---------------------------------------------------------------- xa
def _far_content(ctx, W, H, P):
    hill = _lerp(_lit(HILL, P), P["bot"], 0.42)
    pts = []
    for k in range(41):
        x = -40 + k * (W + 80) / 40
        u = TAU * x / W
        y = 0.57 * H - 0.045 * H * math.sin(2 * u + 1.2) - 0.025 * H * math.sin(5 * u)
        pts.append((x, y))
    pts += [(W + 40, H), (-40, H)]
    _poly(ctx, pts, hill, outline=False)
    tree = _lerp(_lit(TREE_FAR, P), P["bot"], 0.40)
    for i in range(18):
        x = _h(i) * W
        y = 0.56 * H - 0.02 * H * _h(i + 3)
        r = H * (0.018 + 0.016 * _h(i + 5))
        _ball(ctx, x, y, r, tree, P)
    roof = _lerp(_lit(TILE, P), P["bot"], 0.35)
    for i in range(3):
        x = W * (0.08 + 0.36 * i + 0.1 * _h(i + 40))
        y = 0.575 * H
        _poly(ctx, [(x - 0.03 * W, y), (x + 0.03 * W, y), (x + 0.02 * W, y - 0.022 * H),
                    (x - 0.02 * W, y - 0.022 * H)], roof, outline=False)


def _far(ctx, W, H, off, P):
    _tile(ctx, W, off % W, lambda: _far_content(ctx, W, H, P))


# ---------------------------------------------------------------- giữa
def _cay_da(ctx, W, H, P):
    """Cây đa: thân xòe gốc, tán nhiều cụm, rễ phụ rủ xuống."""
    bx, by = 0.20 * W, _hump_y(0.20 * W, W, H) + 0.02 * H
    cy = by - 0.22 * H
    _contact(ctx, bx, by, 0.30 * W, P)
    _shadow(ctx, bx, by + 0.01 * H, 0.14 * H, 0.22 * W, P)
    # rễ rủ (vẽ trước, nằm sau tán)
    for j in range(7):
        x = bx + (-0.10 + 0.033 * j) * W
        _stem(ctx, (x, cy + 0.03 * H), (x + 0.002 * W, by - 0.02 * H), 1.8, TRUNK, P)
    # thân chính và gốc loe
    _poly(ctx, [(bx - 0.018 * W, by), (bx + 0.018 * W, by), (bx + 0.010 * W, by - 0.12 * H),
                (bx - 0.010 * W, by - 0.12 * H)], _lit(TRUNK, P), lw=2.0)
    _poly(ctx, [(bx - 0.03 * W, by), (bx + 0.03 * W, by), (bx + 0.018 * W, by - 0.03 * H),
                (bx - 0.018 * W, by - 0.03 * H)], _lit(TRUNK, P), lw=2.0)
    _stem(ctx, (bx - 0.004 * W, by - 0.10 * H), (bx - 0.07 * W, by - 0.20 * H), 0.012 * W, TRUNK, P, outline=True)
    _stem(ctx, (bx + 0.006 * W, by - 0.10 * H), (bx + 0.06 * W, by - 0.18 * H), 0.010 * W, TRUNK, P, outline=True)
    # tán: lớp tối viền ngoài
    blobs = []
    for i in range(14):
        dx = (_h(i) - 0.5) * 0.24 * W
        dy = -0.05 * H * _h(i + 3) + (0.02 * H if abs(dx) > 0.08 * W else 0)
        r = (0.035 + 0.02 * _h(i + 5)) * W
        blobs.append((bx + dx, cy + dy, r))
    for x, y, r in blobs:
        _ball(ctx, x, y, r, TREE_DK, P, outline=True)
    sun = -P["sdir"]  # tia nắng lệch về phía mặt trời
    for x, y, r in blobs:
        _ball(ctx, x + sun * 0.008 * W, y - 0.008 * H, r * 0.78, TREE, P)
        _ball(ctx, x + sun * 0.014 * W, y - 0.014 * H, r * 0.40, TREE_LT, P)


def _fort(ctx, W, H, t, P):
    rx0, rx1 = 0.31 * W, 0.69 * W
    # gò đất đắp (mặt cắt hình thang)
    _fill(ctx, [(rx0, 0.47 * H), (rx1, 0.47 * H), (rx1 - 0.02 * W, 0.40 * H),
                (rx0 + 0.02 * W, 0.40 * H)], EARTH, P, lw=1.8)
    _shadow(ctx, 0.5 * W, 0.47 * H, 0.08 * H, 0.38 * W, P)
    # rào chông tre, đầu nhọn xen kẽ cao thấp
    n = 34
    for j in range(n):
        x = rx0 + (j + 0.5) * (rx1 - rx0) / n
        hh = 0.075 * H + 0.012 * H * _h(j + 60)
        _fill(ctx, [(x - 0.007 * W, 0.40 * H), (x + 0.007 * W, 0.40 * H), (x, 0.40 * H - hh)],
              BAMBOO, P, lw=1.3)
    _stem(ctx, (rx0, 0.40 * H), (rx1, 0.40 * H), 3, BAMBOO, P, outline=True)
    # cổng gỗ, hai trụ và mái ngói đầu đao
    gx0, gx1 = 0.455 * W, 0.545 * W
    _block(ctx, gx0, 0.36 * H, gx0 + 0.012 * W, 0.46 * H, WOOD, P)
    _block(ctx, gx1 - 0.012 * W, 0.36 * H, gx1, 0.46 * H, WOOD, P)
    _block(ctx, gx0 + 0.012 * W, 0.38 * H, gx1 - 0.012 * W, 0.46 * H, DARKWOOD, P, lw=1.2)
    _fill(ctx, [(gx0 - 0.02 * W, 0.37 * H), (gx1 + 0.02 * W, 0.37 * H),
                (gx1 + 0.03 * W, 0.335 * H), (gx1 - 0.005 * W, 0.345 * H),
                (gx0 + 0.005 * W, 0.345 * H), (gx0 - 0.03 * W, 0.335 * H)], TILE, P)
    _seg(ctx, (gx0 - 0.02 * W, 0.37 * H + 2), (gx1 + 0.02 * W, 0.37 * H + 2), 2, TILE_HI, outline=False)
    # tháp canh bên phải, có thang và cờ vàng không chữ
    tx = 0.765 * W
    _block(ctx, tx - 0.02 * W, 0.22 * H, tx - 0.01 * W, 0.46 * H, WOOD, P)
    _block(ctx, tx + 0.01 * W, 0.22 * H, tx + 0.02 * W, 0.46 * H, WOOD, P)
    _block(ctx, tx - 0.03 * W, 0.22 * H, tx + 0.03 * W, 0.245 * H, DARKWOOD, P)
    _seg(ctx, (tx - 0.015 * W, 0.26 * H), (tx + 0.015 * W, 0.40 * H), 1.6, WOOD, outline=False)
    _fill(ctx, [(tx - 0.035 * W, 0.22 * H), (tx + 0.035 * W, 0.22 * H), (tx, 0.165 * H)], TILE, P)
    _stem(ctx, (tx, 0.165 * H), (tx, 0.085 * H), 2.2, DARKWOOD, P)
    wave = 0.010 * H * math.sin(TAU * t * 0.7)
    _fill(ctx, [(tx, 0.087 * H), (tx + 0.05 * W, 0.097 * H + wave),
                (tx + 0.05 * W, 0.135 * H + wave), (tx, 0.14 * H)], FLAG, P, lw=1.2)
    _shadow(ctx, tx, 0.47 * H, 0.25 * H, 0.05 * W, P)


def _mid(ctx, W, H, off, t, P):
    ctx.save()
    ctx.translate(-off, 0)
    _fill(ctx, [(-120, 0.68 * H), (W + 120, 0.68 * H), (W + 120, 0.90 * H), (-120, 0.90 * H)],
          GRASS, P, outline=False)
    for i in range(9):
        _ball(ctx, W * (0.02 + 0.12 * i), 0.68 * H, 0.012 * H, GRASS_SH, P)
    cx = 0.5 * W
    xs = [0.14 * W + k * (0.72 * W) / 30 for k in range(31)]
    hump = [(x, _hump_y(x, W, H)) for x in xs]
    _fill(ctx, hump + [(0.86 * W, 0.70 * H), (0.14 * W, 0.70 * H)], GRASS_HI, P, lw=2.2)
    if P["sdir"] > 0:
        half = [(x, y) for x, y in hump if x >= cx] + [(0.86 * W, 0.70 * H), (cx, 0.70 * H)]
    else:
        half = [(x, y) for x, y in hump if x <= cx] + [(cx, 0.70 * H), (0.14 * W, 0.70 * H)]
    _fill(ctx, half, GRASS_SH, P, outline=False)
    _fort(ctx, W, H, t, P)
    _cay_da(ctx, W, H, P)
    ctx.restore()


# ---------------------------------------------------------------- gần
def _near_content(ctx, W, H, t, P):
    _fill(ctx, [(-40, 0.88 * H), (W + 40, 0.88 * H), (W + 40, H + 10), (-40, H + 10)],
          GROUND, P, outline=False)
    # cột cổng khung tiền cảnh: gọn, không che quá nhiều
    _block(ctx, 0.02 * W, 0.10 * H, 0.045 * W, 0.95 * H, DARKWOOD, P)
    _block(ctx, 0.02 * W, 0.10 * H, 0.17 * W, 0.14 * H, WOOD, P)
    _shadow(ctx, 0.035 * W, 0.95 * H, 0.85 * H, 0.03 * W, P)
    # đạo cụ: giáo cắm nghiêng bên cột
    for k in range(4):
        x = 0.07 * W + k * 0.006 * W
        _stem(ctx, (x, 0.95 * H), (x + 0.02 * W, 0.62 * H - 4 * k), 2.4, WOOD, P, outline=True)
        _fill(ctx, [(x + 0.02 * W - 3, 0.62 * H - 4 * k), (x + 0.02 * W + 3, 0.62 * H - 4 * k),
                    (x + 0.02 * W, 0.58 * H - 4 * k)], IRON, P, lw=1.0)
    # đống rơm và trống đồng bên lề
    _contact(ctx, 0.27 * W, 0.94 * H, 0.10 * W, P)
    for j in range(7):
        _stem(ctx, (0.24 * W + j * 0.008 * W, 0.94 * H), (0.23 * W + j * 0.009 * W, 0.86 * H),
              2.0, STRAW, P)
    _fill(ctx, [(0.46 * W, 0.94 * H), (0.46 * W, 0.90 * H), (0.50 * W, 0.885 * H),
                (0.54 * W, 0.90 * H), (0.54 * W, 0.94 * H)], DARKWOOD, P, lw=1.6)
    _contact(ctx, 0.50 * W, 0.94 * H, 0.08 * W, P)
    # chông tre rải dưới mép, nhọn chúc xuống
    n = 28
    for j in range(n):
        x = j * W / n
        _stem(ctx, (x, 0.95 * H), (x + 0.010 * W, 0.91 * H), 3.6, BAMBOO, P, outline=True)
    for j in range(14):
        x = (j + 0.5) * W / 14
        y = 0.97 * H + 3 * _h(j)
        _poly(ctx, [(x - 7, y), (x, y - 12 - 4 * _h(j + 2)), (x + 7, y)], GRASS_SH, outline=False)


def _near(ctx, W, H, off, t, P):
    _tile(ctx, W, off % W, lambda: _near_content(ctx, W, H, t, P))


# ---------------------------------------------------------------- API
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC72. layer: sky | far | mid | near | all.
    cam_x (m) gây thị sai: far 5%, mid 25%, near 100%. tod: dawn|morning|noon|dusk|night."""
    P = _params(tod, W, H)
    px = cam_x * PX_PER_M
    want = lambda name: layer in ("all", name)
    ctx.save()
    if want("sky"):
        _sky(ctx, W, H, t, P)
    if want("far"):
        _far(ctx, W, H, px * PARA["far"], P)
    if want("mid"):
        _mid(ctx, W, H, px * PARA["mid"], t, P)
    if want("near"):
        _near(ctx, W, H, px * PARA["near"], t, P)
    ctx.restore()
