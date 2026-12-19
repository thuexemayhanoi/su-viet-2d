# -*- coding: utf-8 -*-
"""BC45 - Vân Đồn (vịnh đảo đá), preset sea_islands.
Bối cảnh cắt giấy 2D, 4 lớp: sky / far / mid / near. Chỉ dùng math, random(Random(seed)), cairo."""
import math
import random
import cairo

META = {"id": "BC45", "ten": "Vân Đồn (vịnh đảo đá)", "layers": ["sky", "far", "mid", "near"]}

BASE_W, BASE_H = 1920.0, 1080.0      # khung thiết kế; mọi kích thước nhân với sc = W / BASE_W
PX_PER_M = 3.0                        # quy đổi cam_x (m) -> pixel ở khung gốc
PARALLAX = {"far": 0.05, "mid": 0.25, "near": 1.0}
PERIOD = {"far": 1800.0, "mid": 1400.0, "near": 1100.0}   # chu kỳ lặp (đơn vị gốc)
OUTLINE = (0.10, 0.07, 0.05)
HORIZON = 0.50                        # đường chân trời (tỉ lệ H)
WATER_MID = 0.62                      # mặt nước lớp mid
WATER_NEAR = 0.90                     # từ đây trở xuống là nước/đá tiền cảnh

# Mỗi giờ: màu trời, màu chân trời, màu mặt trời/trăng, vị trí (tỉ lệ W, H), ánh sáng, tông, màu biển, độ sương
TOD = {
    "dawn":    dict(top=(0.30, 0.38, 0.56), hor=(0.98, 0.72, 0.55), sun=(1.0, 0.72, 0.42),
                    pos=(0.16, 0.44), sun_on=True, light=0.80, tint=(1.0, 0.80, 0.62),
                    sea=(0.30, 0.43, 0.52), fog=0.50),
    "morning": dict(top=(0.42, 0.64, 0.84), hor=(0.84, 0.90, 0.94), sun=(1.0, 0.96, 0.82),
                    pos=(0.30, 0.22), sun_on=True, light=1.00, tint=(1.0, 0.98, 0.94),
                    sea=(0.22, 0.48, 0.58), fog=0.32),
    "noon":    dict(top=(0.46, 0.72, 0.92), hor=(0.90, 0.95, 0.98), sun=(1.0, 1.0, 0.94),
                    pos=(0.50, 0.10), sun_on=True, light=1.05, tint=(1.0, 1.0, 1.0),
                    sea=(0.18, 0.50, 0.62), fog=0.22),
    "dusk":    dict(top=(0.26, 0.24, 0.44), hor=(0.95, 0.55, 0.34), sun=(1.0, 0.56, 0.28),
                    pos=(0.84, 0.42), sun_on=True, light=0.70, tint=(1.0, 0.70, 0.50),
                    sea=(0.28, 0.28, 0.40), fog=0.42),
    "night":   dict(top=(0.02, 0.04, 0.10), hor=(0.10, 0.14, 0.26), sun=(0.90, 0.92, 0.84),
                    pos=(0.72, 0.20), sun_on=False, light=0.30, tint=(0.60, 0.70, 1.0),
                    sea=(0.04, 0.08, 0.16), fog=0.25),
}

STONE_LIT = (0.66, 0.68, 0.62)
STONE_SHD = (0.36, 0.40, 0.42)
LEAF_LIT = (0.26, 0.45, 0.28)
LEAF_SHD = (0.12, 0.24, 0.16)


# ---------------------------------------------------------------- tiện ích màu/hình
def _set(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _mix(a, b, t):
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))


def _mul(c, k):
    return tuple(min(1.0, v * k) for v in c)


def _tint(c, tc, k=1.0):
    return tuple(min(1.0, c[i] * tc[i] * k) for i in range(3))


def _glow(ctx, x, y, r, col, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, col[0], col[1], col[2], a)
    g.add_color_stop_rgba(1, col[0], col[1], col[2], 0.0)
    ctx.set_source(g)
    ctx.new_path()
    ctx.arc(x, y, r, 0, math.tau)
    ctx.fill()


def _haze(ctx, W, H, y0, y1, col, alpha, t, speed):
    """Dải sương ngang + các cụm sương trôi chậm."""
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgba(0, col[0], col[1], col[2], 0.0)
    g.add_color_stop_rgba(0.5, col[0], col[1], col[2], alpha)
    g.add_color_stop_rgba(1, col[0], col[1], col[2], 0.0)
    ctx.set_source(g)
    ctx.rectangle(0, y0, W, y1 - y0)
    ctx.fill()
    ry = (y1 - y0) * 0.35
    rx = W * 0.20
    for i in range(5):
        x = (((i * 0.23 + t * speed * (0.5 + 0.1 * i)) % 1.4) - 0.2) * W
        y = (y0 + y1) / 2 + ((i % 2) - 0.5) * (y1 - y0) * 0.3
        ctx.save()
        ctx.translate(x, y)
        ctx.scale(rx / ry, 1.0)
        g2 = cairo.RadialGradient(0, 0, 0, 0, 0, ry)
        g2.add_color_stop_rgba(0, col[0], col[1], col[2], alpha * 0.7)
        g2.add_color_stop_rgba(1, col[0], col[1], col[2], 0.0)
        ctx.set_source(g2)
        ctx.new_path()
        ctx.arc(0, 0, ry, 0, math.tau)
        ctx.restore()
        ctx.fill()


# ---------------------------------------------------------------- sinh dữ liệu đảo (cố định theo seed)
def _profile(R, n=10):
    prof = []
    for j in range(n + 1):
        u = -1 + 2 * j / n
        hf = (1 - abs(u) ** 2.6) * (0.70 + 0.30 * R.random())
        prof.append((u, max(0.0, hf)))
    prof[0] = (-1.0, 0.0)
    prof[-1] = (1.0, 0.0)
    return prof


def _prof_h(prof, u):
    for (u0, h0), (u1, h1) in zip(prof, prof[1:]):
        if u0 <= u <= u1:
            t = (u - u0) / (u1 - u0) if u1 > u0 else 0.0
            return h0 + (h1 - h0) * t
    return 0.0


def _islands(seed, n, span, wr, hr, tree_p, blobs=(4, 6)):
    R = random.Random(seed)
    out = []
    for _ in range(n):
        isl = {"wx": R.uniform(0, span), "w": R.uniform(*wr), "h": R.uniform(*hr),
               "prof": _profile(R), "trees": []}
        if R.random() < tree_p:
            for _k in range(R.randint(1, 3)):
                u = R.uniform(-0.7, 0.7)
                s = R.uniform(0.6, 1.2)
                bl = [(R.uniform(-10, 10), R.uniform(-8, 4), R.uniform(6, 11) * s)
                      for _b in range(R.randint(*blobs))]
                isl["trees"].append((u, bl))
        out.append(isl)
    return out


FAR = _islands(4501, 14, PERIOD["far"], (220, 420), (80, 180), 0.25)
MID = _islands(4502, 9, PERIOD["mid"], (160, 320), (140, 300), 0.80, (5, 8))
CLIFF = _islands(4503, 5, PERIOD["near"], (220, 300), (620, 740), 0.90, (6, 9))
ROCK = _islands(4504, 10, PERIOD["near"], (60, 140), (30, 70), 0.20)
JUNK = {"wx": 520.0, "scale": 1.0}   # thuyền buồm Vân Đồn, trôi cùng lớp mid


# ---------------------------------------------------------------- vẽ đảo
def _island_path(ctx, sx, by, isl, sc, hs=1.0):
    w = isl["w"] * sc
    h = isl["h"] * sc * hs
    ctx.new_path()
    for i, (u, hf) in enumerate(isl["prof"]):
        x, y = sx + u * w / 2, by - hf * h
        if i == 0:
            ctx.move_to(x, y)
        else:
            ctx.line_to(x, y)
    ctx.close_path()


def _karst(ctx, sx, by, isl, sc, lit, shd, side, hs=1.0, edge=0.35):
    """Vẽ một khối đá vôi: mặt sáng + mặt tối (đối diện nguồn sáng) + đường gân đá + viền nâu sẫm."""
    w = isl["w"] * sc
    h = isl["h"] * sc * hs
    _island_path(ctx, sx, by, isl, sc, hs)
    _set(ctx, lit)
    ctx.fill_preserve()
    ctx.save()
    ctx.clip()
    split = sx - 0.12 * w * side
    if side > 0:
        x0, x1 = sx - w, split
    else:
        x0, x1 = split, sx + w
    _set(ctx, shd)
    ctx.rectangle(x0, by - h - 20, x1 - x0, h + 40)
    ctx.fill()
    # gân đá nằm ngang, mờ
    for k in range(4):
        yy = by - h * (0.18 + 0.2 * k)
        _set(ctx, _mul(shd, 0.8), 0.45)
        ctx.set_line_width(1.2 * sc + 0.4)
        ctx.move_to(sx - w * 0.5 * side * 0.6, yy)
        ctx.line_to(sx + w * 0.4 * side * 0.6, yy + 3 * sc)
        ctx.stroke()
    ctx.restore()
    _island_path(ctx, sx, by, isl, sc, hs)
    _set(ctx, OUTLINE, edge)
    ctx.set_line_width(1.6 * sc + 0.4)
    ctx.stroke()


def _trees(ctx, sx, by, isl, sc, hs, light_lit, light_shd, side):
    w = isl["w"] * sc
    h = isl["h"] * sc * hs
    for u, bl in isl["trees"]:
        tx = sx + u * w / 2
        ty = by - _prof_h(isl["prof"], u) * h
        for dx, dy, r in bl:
            x = tx + dx * sc
            y = ty + dy * sc
            col = light_lit if dx * side >= 0 else light_shd
            _set(ctx, col)
            ctx.new_path()
            ctx.arc(x, y, r * sc, 0, math.tau)
            ctx.fill()


def _each(items, off, period, sc, W, margin, fn):
    """Lặp mỗi phần tử theo chu kỳ, bỏ qua phần ngoài khung (culling)."""
    for it in items:
        for k in range(-1, 3):
            sxb = it["wx"] - off + k * period
            sx = sxb * sc
            if -margin <= sx <= W + margin:
                fn(it, sx)


def _offset(cam_x, layer, sc):
    """Độ lệch thị sai (đơn vị gốc). cam_x đo bằng m."""
    return (cam_x * PX_PER_M * PARALLAX[layer]) % PERIOD[layer]


# ---------------------------------------------------------------- các lớp
def _sky(ctx, W, H, t, c):
    g = cairo.LinearGradient(0, 0, 0, H * HORIZON + H * 0.05)
    g.add_color_stop_rgb(0, *c["top"])
    g.add_color_stop_rgb(1, *c["hor"])
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()
    sx, sy = c["pos"][0] * W, c["pos"][1] * H
    sc = W / BASE_W
    _glow(ctx, sx, sy, 260 * sc, c["sun"], 0.45 if c["sun_on"] else 0.25)
    _set(ctx, c["sun"])
    ctx.new_path()
    ctx.arc(sx, sy, 34 * sc, 0, math.tau)
    ctx.fill()
    # mây phẳng đáy, trôi chậm
    cloud = _mix(c["top"], c["hor"], 0.75)
    cloud = _mul(cloud, 1.08)
    for i in range(6):
        x = (((i * 0.19 + t * 0.004 * (1 + 0.1 * i)) % 1.3) - 0.15) * W
        y = H * (0.10 + 0.05 * ((i * 37) % 5) / 5)
        rw, rh = (150 + 30 * (i % 3)) * sc, (26 + 6 * (i % 2)) * sc
        _set(ctx, cloud, 0.55)
        for dx, dr in ((-0.5, 0.8), (0.0, 1.0), (0.5, 0.75)):
            ctx.new_path()
            ctx.arc(x + dx * rw, y, rh * dr * 1.4, math.pi, math.tau)
            ctx.fill()
        ctx.new_path()
        ctx.rectangle(x - rw * 0.9, y - 1, rw * 1.8, rh * 0.8)
        ctx.fill()
    _haze(ctx, W, H, H * HORIZON - H * 0.10, H * HORIZON + H * 0.04, c["hor"], c["fog"] * 0.6, t, 0.02)


def _far(ctx, W, H, t, cam_x, c, side):
    sc = W / BASE_W
    off = _offset(cam_x, "far", sc)
    by = H * HORIZON + 4
    stone = _mix(STONE_LIT, c["hor"], 0.60)
    shd = _mix(STONE_SHD, c["hor"], 0.70)
    stone = _tint(stone, c["tint"], c["light"])
    shd = _tint(shd, c["tint"], c["light"] * 0.9)

    def fn(isl, sx):
        _karst(ctx, sx, by, isl, sc, stone, shd, side, 1.0, 0.18)
    _each(FAR, off, PERIOD["far"], sc, W, 420 * sc, fn)
    _haze(ctx, W, H, H * HORIZON - H * 0.12, H * HORIZON + H * 0.06, c["hor"], c["fog"], t, 0.03)


def _junk(ctx, sx, by, sc, c, side):
    """Thuyền buồm nhỏ, bóng tối, viền nâu sẫm."""
    hull = _tint((0.30, 0.20, 0.14), c["tint"], c["light"] * 0.9)
    ctx.new_path()
    ctx.move_to(sx - 40 * sc, by - 10 * sc)
    ctx.line_to(sx + 42 * sc, by - 12 * sc)
    ctx.line_to(sx + 30 * sc, by + 4 * sc)
    ctx.line_to(sx - 30 * sc, by + 4 * sc)
    ctx.close_path()
    _set(ctx, hull)
    ctx.fill_preserve()
    _set(ctx, OUTLINE)
    ctx.set_line_width(1.5)
    ctx.stroke()
    sail = _tint((0.92, 0.88, 0.76), c["tint"], c["light"])
    for k, (x0, top) in enumerate(((-18, 130), (4, 100))):
        ctx.new_path()
        ctx.move_to(sx + x0 * sc, by - 10 * sc)
        ctx.line_to(sx + x0 * sc, by - top * sc)
        ctx.line_to(sx + (x0 + 26) * sc, by - 14 * sc)
        ctx.close_path()
        _set(ctx, sail)
        ctx.fill_preserve()
        _set(ctx, OUTLINE)
        ctx.set_line_width(1.4)
        ctx.stroke()


def _mid(ctx, W, H, t, cam_x, c, side):
    sc = W / BASE_W
    off = _offset(cam_x, "mid", sc)
    by = H * WATER_MID
    wy1 = H * WATER_NEAR
    # nước lớp mid
    g = cairo.LinearGradient(0, by, 0, wy1)
    sea = _tint(c["sea"], c["tint"], c["light"] * 0.9)
    g.add_color_stop_rgb(0, *_mul(sea, 1.15))
    g.add_color_stop_rgb(1, *_mul(sea, 0.75))
    ctx.set_source(g)
    ctx.rectangle(0, by, W, wy1 - by)
    ctx.fill()
    # vệt nắng phản chiếu trên nước
    if c["sun_on"]:
        sx0 = c["pos"][0] * W
        for k in range(7):
            yy = by + 14 * sc + k * 22 * sc
            ww = (120 - k * 13) * sc
            _set(ctx, c["sun"], 0.22 - 0.02 * k)
            ctx.new_path()
            ctx.rectangle(sx0 - ww / 2 + math.sin(t * 2 + k) * 6 * sc, yy, ww, 3 * sc)
            ctx.fill()
    # sóng nhỏ trôi
    _set(ctx, (0.9, 0.95, 0.95), 0.22)
    for k in range(12):
        x = ((k * 137 + t * 22) % W)
        yy = by + ((k * 53) % 90) * sc + 20 * sc
        ctx.set_line_width(2 * sc)
        ctx.move_to(x, yy)
        ctx.line_to(x + 30 * sc, yy)
        ctx.stroke()
    # bóng đảo đổ xuống nước + phản chiếu
    shade_col = _mix(STONE_SHD, c["sea"], 0.5)
    shade_col = _tint(shade_col, c["tint"], c["light"] * 0.7)

    def refl(isl, sx):
        ctx.save()
        ctx.translate(sx, by + 2 * sc)
        ctx.scale(1.0, -0.30)
        _island_path(ctx, 0, 0, isl, sc)
        _set(ctx, shade_col, 0.30)
        ctx.fill()
        ctx.restore()
        ctx.new_path()
        ctx.save()
        ctx.translate(sx - side * isl["w"] * sc * 0.35, by + 6 * sc)
        ctx.scale(1.0, 0.18)
        ctx.new_path()
        ctx.arc(0, 0, isl["w"] * sc * 0.7, 0, math.tau)
        ctx.restore()
        _set(ctx, (0.02, 0.05, 0.06), 0.28)
        ctx.save()
        ctx.translate(sx - side * isl["w"] * sc * 0.35, by + 6 * sc)
        ctx.scale(1.0, 0.18)
        ctx.arc(0, 0, isl["w"] * sc * 0.7, 0, math.tau)
        ctx.restore()
        ctx.fill()
    _each(MID, off, PERIOD["mid"], sc, W, 360 * sc, refl)

    stone = _tint(STONE_LIT, c["tint"], c["light"])
    shd = _tint(STONE_SHD, c["tint"], c["light"] * 0.9)
    leaf_l = _tint(LEAF_LIT, c["tint"], c["light"])
    leaf_s = _tint(LEAF_SHD, c["tint"], c["light"] * 0.9)

    def fn(isl, sx):
        _karst(ctx, sx, by, isl, sc, stone, shd, side, 1.0, 0.35)
        _trees(ctx, sx, by, isl, sc, 1.0, leaf_l, leaf_s, side)
    _each(MID, off, PERIOD["mid"], sc, W, 360 * sc, fn)
    _each([JUNK], off * 0.6, PERIOD["mid"], sc, W, 80 * sc,
          lambda it, sx: _junk(ctx, sx, by + 40 * sc, sc, c, side))
    _haze(ctx, W, H, by - 30 * sc, by + 30 * sc, c["hor"], c["fog"] * 0.4, t, 0.04)


def _near(ctx, W, H, t, cam_x, c, side):
    sc = W / BASE_W
    off = _offset(cam_x, "near", sc)
    y0 = H * WATER_NEAR
    # nước tiền cảnh
    g = cairo.LinearGradient(0, y0, 0, H)
    sea = _tint(c["sea"], c["tint"], c["light"] * 0.85)
    g.add_color_stop_rgb(0, *_mul(sea, 0.9))
    g.add_color_stop_rgb(1, *_mul(sea, 0.55))
    ctx.set_source(g)
    ctx.rectangle(0, y0, W, H - y0)
    ctx.fill()
    # bọt sóng đường mép nước
    _set(ctx, (0.95, 0.97, 0.96), 0.55)
    for k in range(18):
        x = (k * 113 + math.sin(t * 1.5 + k) * 10) % W
        yy = y0 + 6 * sc + math.sin(t * 2 + k * 0.7) * 2 * sc
        ctx.new_path()
        ctx.arc(x, yy, 6 * sc, math.pi, math.tau)
        ctx.fill()

    stone = _tint(_mix(STONE_LIT, (0.5, 0.52, 0.48), 0.2), c["tint"], c["light"])
    shd = _tint(_mix(STONE_SHD, (0.1, 0.1, 0.12), 0.25), c["tint"], c["light"] * 0.85)
    leaf_l = _tint(LEAF_LIT, c["tint"], c["light"])
    leaf_s = _tint(LEAF_SHD, c["tint"], c["light"] * 0.9)
    edge_l = 0.16 * W
    edge_r = 0.84 * W

    def cliff(isl, sx):
        half = isl["w"] * sc / 2
        if not (sx + half < edge_l or sx - half > edge_r):
            return      # giữ khoảng giữa trống cho nhân vật
        base = H * 1.02
        ghost = dict(isl)
        ctx.save()
        # bóng đổ xuống mặt nước/đất theo hướng ngược nguồn sáng
        _set(ctx, (0.02, 0.03, 0.04), 0.35)
        ctx.new_path()
        ctx.save()
        ctx.translate(sx - side * half * 0.6, base - 4 * sc)
        ctx.scale(1.0, 0.12)
        ctx.arc(0, 0, half * 1.4, 0, math.tau)
        ctx.restore()
        ctx.fill()
        ctx.restore()
        _karst(ctx, sx, base, ghost, sc, stone, shd, side, 1.0, 0.5)
        _trees(ctx, sx, base, ghost, sc, 1.0, leaf_l, leaf_s, side)

    def rock(isl, sx):
        half = isl["w"] * sc / 2
        if sx + half < 0 or sx - half > W:
            return
        base = H * 1.02
        ctx.save()
        _set(ctx, (0.02, 0.03, 0.04), 0.40)
        ctx.new_path()
        ctx.save()
        ctx.translate(sx - side * half * 0.7, base - 2 * sc)
        ctx.scale(1.0, 0.14)
        ctx.arc(0, 0, half * 1.2, 0, math.tau)
        ctx.restore()
        ctx.fill()
        ctx.restore()
        _karst(ctx, sx, base, isl, sc, stone, shd, side, 1.0, 0.5)

    _each(CLIFF, off, PERIOD["near"], sc, W, 0, cliff)
    _each(ROCK, off, PERIOD["near"], sc, W, 120 * sc, rock)


# ---------------------------------------------------------------- điểm vào
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    c = TOD.get(tod, TOD["morning"])
    side = 1 if c["pos"][0] > 0.5 else -1          # nguồn sáng bên phải -> mặt trái tối
    if layer in ("sky", "all"):
        _sky(ctx, W, H, t, c)
    if layer in ("far", "all"):
        _far(ctx, W, H, t, cam_x, c, side)
    if layer in ("mid", "all"):
        _mid(ctx, W, H, t, cam_x, c, side)
    if layer in ("near", "all"):
        _near(ctx, W, H, t, cam_x, c, side)
