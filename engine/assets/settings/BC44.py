# -*- coding: utf-8 -*-
"""BC44 - Tây Kết (đồng, sông, ban ngày), bối cảnh cắt giấy cho series Sử Việt 2D.

Các lớp: sky (không thị sai), far (5%), mid (25%), near (100%).
Mọi thứ đều xác định (không random toàn cục); số ngẫu nhiên lấy từ random.Random(seed) cố định.
Hệ tọa độ: S = H/600 để tỉ lệ theo độ cao khung hình. Trời/đất lấy ánh sáng từ bảng TOD."""
import math
import random
import cairo
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix, OUTLINE

META = {"id": "BC44", "ten": "Tây Kết", "layers": ["sky", "far", "mid", "near"]}

TAU = math.tau
P = 2400.0            # chu kỳ thế giới (px), chia hết cho DIKE để lặp liền mạch
DIKE = 120.0
PX_PER_M = 24.0       # 1 m máy quay = 24 px ở lớp near
HORIZON = 0.56        # đường chân trời (tỉ lệ chiều cao)
PAR = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}
SEED = {"sky": 4414, "far": 4412, "mid": 4411, "near": 4413}

# Ánh sáng theo giờ: tint nhân màu, light = độ sáng, sh_x = độ dài bóng ngang trên mỗi đơn vị chiều cao
TOD = {
    "dawn":    dict(top="#5a6b93", bot="#ffd7a8", mid="#f4b08a", sun=(0.14, 0.50), sun_c="#ffc98a",
                    sh_x=1.4, light=0.78, tint=(1.0, 0.90, 0.80), stars=0.0, moon=False, haze="#e9c3a0"),
    "morning": dict(top="#6fb6e8", bot="#cfeaf7", mid="#a9d8ef", sun=(0.25, 0.28), sun_c="#fff1b8",
                    sh_x=0.7, light=0.95, tint=(1.0, 1.0, 0.97), stars=0.0, moon=False, haze="#d7e9ef"),
    "noon":    dict(top="#3d8fd9", bot="#b9e0f5", mid="#8fcbeb", sun=(0.50, 0.08), sun_c="#fffbe0",
                    sh_x=0.08, light=1.0, tint=(1.0, 1.0, 1.0), stars=0.0, moon=False, haze="#c7e6f5"),
    "dusk":    dict(top="#3b3b7a", bot="#f7b25e", mid="#d9674a", sun=(0.84, 0.50), sun_c="#ffb070",
                    sh_x=-1.3, light=0.72, tint=(1.0, 0.82, 0.72), stars=0.0, moon=False, haze="#e8a78a"),
    "night":   dict(top="#0b1430", bot="#34497a", mid="#1b2a55", sun=(0.70, 0.20), sun_c="#e8ecf5",
                    sh_x=-0.4, light=0.40, tint=(0.55, 0.66, 0.98), stars=1.0, moon=True, haze="#4a5c86"),
}

_CACHE = {}


# ---------------------------------------------------------------- tiện ích
def _rgb(c):
    return hex2rgb(c) if isinstance(c, str) else c


def _lit(c, T):
    """Áp ánh sáng và tông màu của giờ trong ngày cho một màu."""
    r, g, b = _rgb(c)
    k = T["light"]; tr, tg, tb = T["tint"]
    return (min(1.0, r * k * tr), min(1.0, g * k * tg), min(1.0, b * k * tb))


def _tint(c, T):
    r, g, b = _rgb(c)
    tr, tg, tb = T["tint"]
    return (min(1.0, r * tr), min(1.0, g * tg), min(1.0, b * tb))


def _shadow(ctx, base_x, base_y, w, h, T, S, a=0.28):
    """Bóng đổ phẳng trên mặt đất: hình hộp dẹt kéo theo hướng nắng."""
    dx = T["sh_x"] * h
    dy = 0.05 * h
    ctx.move_to(base_x, base_y)
    ctx.line_to(base_x + w, base_y)
    ctx.line_to(base_x + w + dx, base_y + dy)
    ctx.line_to(base_x + dx, base_y + dy)
    ctx.close_path()
    ctx.set_source_rgba(0.05, 0.04, 0.03, a)
    ctx.fill()


def _visible(wx, off, W, margin=160.0):
    """Các vị trí màn hình của một đối tượng thế giới (lặp theo chu kỳ P)."""
    sx = (wx - off) % P
    return [c for c in (sx - P, sx, sx + P) if -margin < c < W + margin]


def _data(key):
    """Dữ liệu cố định (vị trí, kích thước) sinh một lần từ seed cố định."""
    if key in _CACHE:
        return _CACHE[key]
    rng = random.Random(SEED.get(key, 4400))
    if key == "mid":
        objs = []
        for _ in range(26):
            kind = rng.choices(["house", "tree", "bamboo"], weights=[4, 3, 2])[0]
            objs.append((rng.uniform(0, P), kind, rng.uniform(0.85, 1.15), rng.uniform(0.0, 0.05)))
        objs.sort(key=lambda o: o[3])
        data = objs
    elif key == "far":
        data = [(rng.uniform(0, P), rng.uniform(9, 16), rng.uniform(0.0, 0.03)) for _ in range(34)]
    elif key == "near":
        data = {
            "trunks": [(rng.uniform(0, P), rng.uniform(16, 22), rng.uniform(0.9, 1.1)) for _ in range(6)],
            "canopy": [(rng.uniform(0, P), rng.uniform(0.02, 0.18), rng.uniform(70, 100)) for _ in range(10)],
            "grass": [(rng.uniform(0, P), rng.uniform(0.92, 0.99), rng.uniform(10, 22)) for _ in range(70)],
            "bamboo": [(rng.uniform(0, P), rng.uniform(0.9, 1.2)) for _ in range(8)],
        }
    else:  # sky
        data = {
            "clouds": [(rng.uniform(0, 1), rng.uniform(0.08, 0.36), rng.uniform(0.7, 1.4)) for _ in range(7)],
            "stars": [(rng.uniform(0, 1), rng.uniform(0.0, 0.45), rng.uniform(0.6, 1.8)) for _ in range(70)],
        }
    _CACHE[key] = data
    return data


def _ridge(wx, S):
    """Độ cao đỉnh đồi (tương đối, px) tại vị trí thế giới wx. Tuần hoàn theo P."""
    u = TAU * wx / P
    return S * (18 * math.sin(3 * u + 0.4) + 10 * math.sin(7 * u + 1.7) + 6 * math.sin(11 * u))


def _river_y(wx, H):
    u = TAU * wx / P
    return H * (0.63 + 0.025 * math.sin(u) + 0.012 * math.sin(2 * u + 1.0))


def _river_hw(wx, H):
    u = TAU * wx / P
    return H * (0.030 + 0.008 * math.cos(2 * u))


# ---------------------------------------------------------------- lớp
def _sky(ctx, W, H, t, off, T):
    hz = H * HORIZON
    g = cairo.LinearGradient(0, 0, 0, hz + 4)
    g.add_color_stop_rgb(0.0, *_tint(T["top"], T))
    g.add_color_stop_rgb(0.6, *_tint(T["mid"], T))
    g.add_color_stop_rgb(1.0, *_tint(T["bot"], T))
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()

    # ánh sáng từ mặt trời hoặc mặt trăng
    sx, sy = T["sun"][0] * W, T["sun"][1] * H
    sc = _rgb(T["sun_c"])
    rad = H * (0.12 if not T["moon"] else 0.08)
    glow = cairo.RadialGradient(sx, sy, 0, sx, sy, rad * 3.2)
    glow.add_color_stop_rgba(0.0, sc[0], sc[1], sc[2], 0.55)
    glow.add_color_stop_rgba(1.0, sc[0], sc[1], sc[2], 0.0)
    ctx.set_source(glow)
    ctx.arc(sx, sy, rad * 3.2, 0, TAU)
    ctx.fill()
    _circle(ctx, sx, sy, rad, sc, outline=False)
    if T["moon"]:
        _circle(ctx, sx + rad * 0.35, sy - rad * 0.2, rad * 0.85, _tint(T["top"], T), outline=False)

    # sao
    if T["stars"] > 0:
        for i, (fx, fy, r) in enumerate(_data("sky")["stars"]):
            a = (0.45 + 0.4 * math.sin(t * 2.0 + i)) * T["stars"]
            ctx.set_source_rgba(1, 1, 0.95, max(0.0, a))
            ctx.arc(fx * W, fy * H, 1.0 + 0.4 * r, 0, TAU)
            ctx.fill()

    # mây trôi chậm
    cl_col = _lit((1.0, 1.0, 1.0), T)
    for i, (fx, fy, s) in enumerate(_data("sky")["clouds"]):
        cx = ((fx * W + t * 10.0 * s) % (W + 400)) - 200
        cy = fy * H
        sc2 = H * 0.035 * s
        _circle(ctx, cx, cy, sc2 * 1.2, cl_col, outline=False)
        _circle(ctx, cx + sc2 * 1.3, cy - sc2 * 0.4, sc2 * 1.5, cl_col, outline=False)
        _circle(ctx, cx + sc2 * 2.6, cy, sc2 * 1.1, cl_col, outline=False)
        _poly(ctx, [(cx - sc2 * 1.2, cy + sc2 * 0.2), (cx + sc2 * 3.8, cy + sc2 * 0.2),
                    (cx + sc2 * 3.6, cy + sc2 * 1.0), (cx - sc2 * 1.0, cy + sc2 * 1.0)],
              shade(cl_col, 0.92), outline=False)


def _far(ctx, W, H, t, off, T):
    S = H / 600.0
    hz = H * HORIZON
    haze = _tint(T["haze"], T)
    # hai lớp đồi thấp
    for k, (base, col, fac) in enumerate(((0.0, "#8fa6b8", 0.35), (-14 * S, "#7d95a8", 0.20))):
        pts = []
        for sx in range(-40, int(W) + 81, 40):
            wx = sx + off
            pts.append((sx, hz + base - _ridge(wx + 300 * k, S) * (1 if k == 0 else 0.7)))
        pts += [(W + 80, H), (-40, H)]
        _poly(ctx, pts, mix(_tint(col, T), haze, fac), outline=False)
    # cụm cây xa trên đồi
    for wx, r, dy in _data("far"):
        for c in _visible(wx, off, W, 40):
            y = hz - _ridge(wx, S) - 6 * S - dy * H
            _circle(ctx, c, y, r * S, mix(_tint("#4f7460", T), haze, 0.45), outline=False)


def _mid(ctx, W, H, t, off, T):
    S = H / 600.0
    hz = H * HORIZON
    # ruộng bậc thang: dải xen kẽ, bờ ruộng theo chu kỳ DIKE
    edges = [hz + 4 * S, hz + 22 * S, hz + 46 * S, hz + 76 * S, hz + 110 * S, H * 0.63]
    for i in range(len(edges) - 1):
        y0, y1 = edges[i], edges[i + 1]
        col = "#7fae4a" if i % 2 == 0 else "#9bc260"
        _poly(ctx, [(-20, y0), (W + 20, y0), (W + 20, y1), (-20, y1)], _lit(col, T), outline=False)
        # mặt nước ruộng phản chiếu
        _poly(ctx, [(-20, y0), (W + 20, y0), (W + 20, y0 + 3 * S), (-20, y0 + 3 * S)],
              _lit("#cfe9f0", T), outline=False)
    start = (-off) % DIKE
    x = start - DIKE
    while x < W + DIKE:
        _seg(ctx, (x, hz + 4 * S), (x - 6 * S, H * 0.63), 1.2 * S, _lit("#5d7f35", T), outline=False)
        x += DIKE

    # sông uốn lượn (chu kỳ P)
    top, bot = [], []
    for sx in range(-20, int(W) + 37, 16):
        wx = sx + off
        yc, hw = _river_y(wx, H), _river_hw(wx, H)
        top.append((sx, yc - hw)); bot.append((sx, yc + hw))
    _poly(ctx, top + bot[::-1], _lit("#5fa8c9", T), outline=False)
    shine = [(sx, y + hw * 0.1) for (sx, y), (_, y2) in zip(top, bot)
             for hw in [(y2 - y) / 2]]
    for i in range(0, len(shine) - 1, 2):
        _seg(ctx, shine[i], shine[i + 1], 1.5 * S, _lit("#d8f1fb", T), outline=False)

    # làng: nhà, cây đa, bụi tre (sắp theo chiều sâu)
    for wx, kind, s, dy in _data("mid"):
        yb = H * 0.66 + dy * H
        for x in _visible(wx, off, W, 120):
            if kind == "house":
                _house(ctx, x, yb, s, S, T)
            elif kind == "tree":
                _tree(ctx, x, yb, s, S, T)
            else:
                _bamboo(ctx, x, yb, s, S, T, t)

    # đường đất (mặt đất phía trước nhân vật)
    road = [(-20, H * 0.70)]
    for sx in range(0, int(W) + 61, 60):
        road.append((sx, H * (0.70 + 0.01 * math.sin(TAU * (sx + off) / P))))
    road += [(W + 20, H * 0.70), (W + 20, H), (-20, H)]
    _poly(ctx, road, _lit("#c9a470", T), outline=False)
    _poly(ctx, [(-20, H * 0.74), (W + 20, H * 0.74), (W + 20, H * 0.80), (-20, H * 0.80)],
          _lit("#b48c5a", T), outline=False)


def _house(ctx, x, yb, s, S, T):
    w, h = 70 * S * s, 44 * S * s
    _shadow(ctx, x, yb, w, h, T, S)
    _poly(ctx, [(x, yb - h), (x + w, yb - h), (x + w, yb), (x, yb)], _lit("#d9b98c", T), lw=1.5)
    _poly(ctx, [(x + w * 0.38, yb), (x + w * 0.38, yb - h * 0.45), (x + w * 0.60, yb - h * 0.45),
                (x + w * 0.60, yb)], _lit("#4a3324", T), lw=1)
    _poly(ctx, [(x - w * 0.12, yb - h), (x + w * 1.12, yb - h), (x + w * 0.5, yb - h - h * 0.62)],
          _lit("#b8873f", T), lw=1.5)
    _seg(ctx, (x + w * 0.5, yb - h - h * 0.62), (x + w * 0.5, yb - h * 0.9), 1, _lit("#7a5528", T), outline=False)


def _tree(ctx, x, yb, s, S, T):
    trunk_h = 50 * S * s
    _shadow(ctx, x - 14 * S * s, yb, 30 * S * s, 80 * S * s, T, S, 0.22)
    _poly(ctx, [(x - 4 * S * s, yb), (x + 4 * S * s, yb), (x + 3 * S * s, yb - trunk_h), (x - 3 * S * s, yb - trunk_h)],
          _lit("#5a4030", T), outline=False)
    cy = yb - trunk_h
    r = 28 * S * s
    for dx, dy, k in ((0, 0, 1.0), (-18, 6, 0.85), (18, 4, 0.9), (0, -14, 0.85)):
        _circle(ctx, x + dx * S * s, cy + dy * S * s, r * k, _lit("#3d7a3a", T), outline=False)
    _circle(ctx, x - 6 * S * s, cy - 8 * S * s, r * 0.55, _lit("#5b9a4e", T), outline=False)


def _bamboo(ctx, x, yb, s, S, T, t):
    sway = 2.5 * S * math.sin(t * 1.3 + x * 0.01)
    for i in range(5):
        bx = x + i * 4 * S * s
        h = (70 + 14 * (i % 3)) * S * s
        _seg(ctx, (bx, yb), (bx + sway + i * 0.5, yb - h), 2.6 * S * s, _lit("#6f9b4c", T), outline=False)
        _circle(ctx, bx + sway, yb - h, 4 * S * s, _lit("#7fb35a", T), outline=False)


def _near(ctx, W, H, t, off, T):
    S = H / 600.0
    d = _data("near")
    # cây lớn ở mép trên: tán lá trên cùng
    for wx, fy, r in d["canopy"]:
        for c in _visible(wx, off, W, 120):
            y = fy * H
            rr = r * S
            _circle(ctx, c, y, rr, _lit("#2e5e2c", T), outline=False)
            _circle(ctx, c + rr * 0.4, y + rr * 0.15, rr * 0.8, _lit("#3f7a3a", T), outline=False)
    # thân cây và tre ở hai mép (giữ trống vùng giữa để nhân vật đứng)
    for wx, w, s in d["trunks"]:
        for c in _visible(wx, off, W, 60):
            if W * 0.2 < c < W * 0.8:
                continue
            tw = w * S * s
            _poly(ctx, [(c - tw / 2, 0), (c + tw / 2, 0), (c + tw / 2 * 0.8, H * 0.62), (c - tw / 2 * 0.8, H * 0.62)],
                  _lit("#4a3526", T), lw=1.5)
            _shadow(ctx, c - tw, H * 0.80, tw * 2.2, 0.0, T, S, 0.0)
    for wx, s in d["bamboo"]:
        for c in _visible(wx, off, W, 60):
            if W * 0.2 < c < W * 0.8:
                continue
            _bamboo(ctx, c, H * 0.92, s * 1.6, S, T, t)
    # cỏ ở mép dưới (dưới 90% chiều cao)
    for wx, fy, h in d["grass"]:
        for c in _visible(wx, off, W, 30):
            base = fy * H
            hh = h * S
            _poly(ctx, [(c - 4 * S, base), (c, base - hh), (c + 4 * S, base)], _lit("#4e7f3a", T), outline=False)
            _poly(ctx, [(c + 2 * S, base), (c + 9 * S, base - hh * 0.7), (c + 9 * S, base)], _lit("#3d6b2e", T), outline=False)


# ---------------------------------------------------------------- điểm vào
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC44. layer: sky | far | mid | near | all. tod: dawn | morning | noon | dusk | night."""
    T = TOD.get(tod, TOD["morning"])
    names = META["layers"] if layer == "all" else [layer]
    fns = {"sky": _sky, "far": _far, "mid": _mid, "near": _near}
    for name in names:
        if name not in fns:
            continue
        off = cam_x * PX_PER_M * PAR[name]
        ctx.save()
        fns[name](ctx, float(W), float(H), float(t), float(off), T)
        ctx.restore()
