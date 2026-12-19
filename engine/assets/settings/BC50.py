# -*- coding: utf-8 -*-
"""Bối cảnh BC50 - Bô Cô (Nam Định), loại Sông, preset river, phim P34, giờ Ngày.

Cảnh: dòng sông uốn qua đồng lúa, đê đất có bụi tre, thuyền buồm, làng nhà tranh
và tháp gạch xa xa (thời Trần). Phong cách cắt giấy, cairo thuần, không chữ Latin.
Lớp near chỉ có ở mép trên (tán đa) và mép dưới (bờ, cọc bến), giữa 40-90% chiều cao để trống.
"""
import math
import random
import cairo
from engine.rig import _poly, _circle, _seg, OUTLINE, hex2rgb, shade, mix

META = {"id": "BC50", "ten": "Bô Cô (Nam Định)", "layers": ["sky", "far", "mid", "near"]}

_RND = random.Random(50)           # ngẫu nhiên có seed cố định, tạo một lần khi nạp module
HORIZON = 0.46                     # đường chân trời (tỉ lệ chiều cao)
RIVER_Y = 0.60                     # mép trên của dòng sông
PAR = {"far": 0.05, "mid": 0.25, "near": 1.0}
PX_PER_M = 18.0                    # đổi mét máy quay sang pixel
PERIOD_K = 2.0                     # chu kỳ cuộn ngang = PERIOD_K * W

# Bảng màu và ánh sáng theo giờ trong ngày
TOD = {
    "dawn":    dict(top="#4B5A9A", low="#F7B07A", sun="#FFD08A", sun_x=0.10, el=0.12,
                    bright=0.82, amb="#F2A97E", amb_k=0.25, slen=2.0, night=False),
    "morning": dict(top="#6FB6E0", low="#DDF1F5", sun="#FFF1B0", sun_x=0.22, el=0.45,
                    bright=1.00, amb="#FFF4DD", amb_k=0.10, slen=1.2, night=False),
    "noon":    dict(top="#3F9FDB", low="#BFE6F5", sun="#FFFBE0", sun_x=0.50, el=0.95,
                    bright=1.05, amb="#FFFFFF", amb_k=0.00, slen=0.35, night=False),
    "dusk":    dict(top="#3B3F78", low="#F28C4E", sun="#FF9A48", sun_x=0.90, el=0.10,
                    bright=0.78, amb="#F59A5C", amb_k=0.30, slen=2.4, night=False),
    "night":   dict(top="#0E1630", low="#25325A", sun="#DDE6FF", sun_x=0.72, el=0.60,
                    bright=0.42, amb="#5C71A8", amb_k=0.45, slen=1.4, night=True),
}

# Dữ liệu cố định sinh một lần (vị trí theo tỉ lệ 0..1 trên chu kỳ ngang)
_STARS = [(_RND.random(), _RND.random() * 0.4, 0.6 + _RND.random() * 1.2) for _ in range(70)]
_CLOUDS = [(_RND.random(), 0.08 + 0.22 * _RND.random(), 0.7 + 0.6 * _RND.random()) for _ in range(7)]
_HOUSES = [(_RND.random(), _RND.uniform(60, 90), _RND.uniform(60, 90)) for _ in range(12)]
_BANYAN_FAR = [(_RND.random(), _RND.uniform(60, 110)) for _ in range(9)]
_BAMBOO_MID = [(_RND.random(), _RND.uniform(0.8, 1.2)) for _ in range(14)]
_PLOTS = [(_RND.random(), _RND.uniform(0.05, 0.12), _RND.randrange(6), _RND.random() < 0.3)
          for _ in range(30)]
_BOATS = [(_RND.random(), _RND.uniform(0.9, 1.25)) for _ in range(2)]
_TUFTS = sorted(_RND.random() for _ in range(34))
_STAKES = sorted(_RND.random() for _ in range(9))
_LEAVES_TOP = [(0.02, 0.0), (0.985, 0.0), (0.5, 0.0)]


def _lit(rgb, p):
    """Pha màu với ánh sáng môi trường rồi nhân độ sáng theo giờ."""
    c = mix(rgb, hex2rgb(p["amb"]), p["amb_k"])
    return shade(c, p["bright"])


def _vis(fx, off, W, margin=160):
    """Các vị trí x hiển thị của một vật có tỉ lệ fx sau khi cuộn off (px)."""
    P = PERIOD_K * W
    base = (fx * P - off) % P
    return [xx for xx in (base, base - P) if -margin <= xx <= W + margin]


def _scroll(layer, cam_x):
    return cam_x * PX_PER_M * PAR[layer]


def _glow(ctx, x, y, r, rgb, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, rgb[0], rgb[1], rgb[2], a)
    g.add_color_stop_rgba(1, rgb[0], rgb[1], rgb[2], 0.0)
    ctx.set_source(g)
    ctx.arc(x, y, r, 0, math.tau)
    ctx.fill()


def _shadow(ctx, x, gy, h, w, p):
    """Bóng đổ phẳng trên mặt đất, hướng ngược nguồn sáng, dài theo giờ."""
    dx = p["sd"] * p["slen"] * h * 0.5
    a = 0.12 if p["night"] else 0.22
    ctx.move_to(x - w / 2, gy)
    ctx.line_to(x + w / 2, gy)
    ctx.line_to(x + w / 2 + dx, gy + h * 0.05)
    ctx.line_to(x - w / 2 + dx, gy + h * 0.05)
    ctx.close_path()
    ctx.set_source_rgba(0.08, 0.05, 0.04, a)
    ctx.fill()


def _house(ctx, x, gy, w, h, wall, roof, outline=True):
    _poly(ctx, [(x - w / 2, gy), (x + w / 2, gy), (x + w / 2, gy - h * 0.55), (x - w / 2, gy - h * 0.55)],
          wall, outline, lw=1.2)
    _poly(ctx, [(x - w * 0.62, gy - h * 0.5), (x + w * 0.62, gy - h * 0.5), (x, gy - h)], roof, outline, lw=1.2)


def _bamboo(ctx, x, gy, h, col, t, k0):
    """Một bụi tre: 5 cây thân mảnh, lá lay theo thời gian t."""
    for k in range(5):
        bx = x + (k - 2) * 6
        top = gy - h * (0.7 + 0.3 * (((k + k0) * 7) % 3) / 2)
        sway = 2.0 * math.sin(t * 1.3 + k)
        _seg(ctx, (bx, gy), (bx + sway, top), 3, col, outline=False)
        for j in range(3):
            y = top + j * h * 0.12
            dxl = -13 if j % 2 else 13
            _seg(ctx, (bx + sway, y), (bx + sway + dxl, y + 6), 2, mix(col, (1, 1, 1), 0.15), outline=False)


def _boat(ctx, x, y, s, p):
    hull = [(x - 40 * s, y), (x + 40 * s, y), (x + 30 * s, y + 12 * s), (x - 32 * s, y + 12 * s)]
    _poly(ctx, hull, _lit((0.42, 0.28, 0.16), p))
    _seg(ctx, (x, y), (x, y - 60 * s), 3, _lit((0.35, 0.22, 0.12), p))
    _poly(ctx, [(x + 2, y - 58 * s), (x + 34 * s, y - 14 * s), (x + 2, y - 12 * s)],
          _lit((0.93, 0.88, 0.74), p), lw=1.2)


# ---------------------------------------------------------------- lớp
def _sky(ctx, W, H, t, p):
    g = cairo.LinearGradient(0, 0, 0, H * (HORIZON + 0.05))
    g.add_color_stop_rgb(0, *hex2rgb(p["top"]))
    g.add_color_stop_rgb(1, *hex2rgb(p["low"]))
    ctx.rectangle(0, 0, W, H)
    ctx.set_source(g)
    ctx.fill()
    if p["night"]:
        for sx, sy, r in _STARS:
            a = 0.45 + 0.35 * math.sin(t * 2.0 + sx * 40)
            ctx.arc(sx * W, sy * H, r, 0, math.tau)
            ctx.set_source_rgba(1, 1, 0.92, a)
            ctx.fill()
    sx = p["sun_x"] * W
    sy = H * HORIZON * (1 - 0.8 * p["el"])
    rs = 0.035 * H
    _glow(ctx, sx, sy, rs * 4.5, hex2rgb(p["sun"]), 0.45 * p["bright"])
    _circle(ctx, sx, sy, rs, hex2rgb(p["sun"]), outline=False)
    cloud = _lit(mix(hex2rgb(p["low"]), (1, 1, 1), 0.7), p)
    for fx, fy, s in _CLOUDS:
        cx = (fx * W + t * 6.0) % (W + 400) - 200
        cy = fy * H
        for dx, dy, r in ((0, 0, 26), (24, -8, 32), (52, 0, 24), (-22, 4, 18)):
            _circle(ctx, cx + dx * s, cy + dy * s, r * s, cloud, outline=False)


def _far(ctx, W, H, t, cam_x, p):
    off = _scroll("far", cam_x)
    base = HORIZON * H
    haze = p["low"]
    hz = lambda c: mix(_lit(c, p), hex2rgb(haze), 0.35)
    # dải cây xa đường chân trời
    pts = [(0, base)]
    for i in range(0, int(W) + 61, 30):
        x = i
        pts.append((x, base - 22 - 10 * math.sin(i * 0.013 + 1.7) - 6 * math.sin(i * 0.05)))
    pts += [(W, base), (W, H), (0, H)]
    _poly(ctx, pts, hz((0.42, 0.52, 0.36)), outline=False)
    # tháp gạch xa xa
    for xx in _vis(0.62, off, W):
        for lvl, (w, h) in enumerate(((22, 26), (17, 20), (12, 16))):
            y0 = base - 6 - lvl * 22 - 22 * 0 - (lvl * 0)
            _poly(ctx, [(xx - w / 2, y0), (xx + w / 2, y0), (xx + w / 2, y0 - h), (xx - w / 2, y0 - h)],
                  hz((0.55, 0.36, 0.26)), lw=1.0)
            _poly(ctx, [(xx - w / 2 - 3, y0 - h), (xx + w / 2 + 3, y0 - h), (xx, y0 - h - 8)],
                  hz((0.42, 0.28, 0.20)), lw=1.0)
    # làng: nhà tranh và cụm đa
    for fx, w, h in _HOUSES:
        for xx in _vis(fx, off, W, 90):
            _house(ctx, xx, base + 2, w * 0.7, h * 0.7, hz((0.86, 0.80, 0.62)), hz((0.66, 0.52, 0.30)))
    for fx, r in _BANYAN_FAR:
        for xx in _vis(fx, off, W, 120):
            for dx, dy in ((-14, 0), (0, -8), (14, 0), (6, 6)):
                _circle(ctx, xx + dx, base - 18 + dy, r * 0.25, hz((0.22, 0.38, 0.22)), outline=False)


def _mid(ctx, W, H, t, cam_x, p):
    off = _scroll("mid", cam_x)
    base = HORIZON * H
    rv = RIVER_Y * H
    # ruộng lúa: các thửa chữ nhật theo hàng
    rows = 6
    for fx, wf, row, flood in _PLOTS:
        y0 = base + 4 + row * (rv - base - 14) / rows
        y1 = y0 + (rv - base - 14) / rows - 3
        for xx in _vis(fx, off, W, 80):
            w = wf * W
            col = _lit((0.45, 0.62, 0.28) if row % 2 else (0.38, 0.55, 0.24), p)
            _poly(ctx, [(xx, y0), (xx + w, y0), (xx + w, y1), (xx, y1)], col, lw=1.0)
            if flood:
                _poly(ctx, [(xx + 3, y0 + 2), (xx + w - 3, y0 + 2), (xx + w - 3, y1 - 2), (xx + 3, y1 - 2)],
                      _lit(mix((0.55, 0.75, 0.85), hex2rgb(p["low"]), 0.4), p), outline=False)
    # đê đất có cỏ
    dike_top = rv - 0.035 * H
    pts = [(x, dike_top + 5 * math.sin(x * 0.011 + 0.6)) for x in range(-20, int(W) + 40, 40)]
    pts += [(W + 20, rv + 4), (-20, rv + 4)]
    _poly(ctx, pts, _lit((0.55, 0.42, 0.28), p))
    for x in range(-20, int(W) + 40, 36):
        _seg(ctx, (x, dike_top + 3), (x + 8, dike_top - 2), 2, _lit((0.36, 0.52, 0.24), p), outline=False)
    for fx, s in _BAMBOO_MID:
        for xx in _vis(fx, off, W, 80):
            _bamboo(ctx, xx, dike_top + 4, 90 * s, _lit((0.30, 0.50, 0.24), p), t, int(fx * 10))
    # sông: nước phản chiếu trời, gợn sóng chuyển động
    yb = (RIVER_Y + 0.10) * H
    g = cairo.LinearGradient(0, rv, 0, yb)
    g.add_color_stop_rgb(0, *_lit(mix(hex2rgb(p["low"]), (0.2, 0.4, 0.6), 0.5), p))
    g.add_color_stop_rgb(1, *_lit((0.18, 0.36, 0.45), p))
    ctx.move_to(-20, rv + 4)
    for x in range(-20, int(W) + 40, 40):
        ctx.line_to(x, rv + 4 + 4 * math.sin(x * 0.008))
    ctx.line_to(W + 20, yb + 6)
    ctx.line_to(-20, yb + 6)
    ctx.close_path()
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_line_width(1.5)
    ctx.set_source_rgba(*OUTLINE, 1.0)
    ctx.stroke()
    # ánh nắng trên mặt nước dưới mặt trời
    sx = p["sun_x"] * W
    for k in range(6):
        yy = rv + 10 + k * 6
        ww = 30 + 26 * k
        xx = sx + math.sin(t * 2 + k) * 6
        _seg(ctx, (xx - ww / 2, yy), (xx + ww / 2, yy), 1.6,
             mix(hex2rgb(p["sun"]), (1, 1, 1), 0.3), outline=False)
    # gợn sóng
    for k in range(9):
        y = rv + 14 + k * (yb - rv - 14) / 9
        off_w = (t * 14 * (1 + k * 0.1)) % 60
        for x0 in range(-60, int(W) + 60, 60):
            xa = x0 + off_w
            _seg(ctx, (xa, y), (xa + 22, y), 1.2, mix(_lit((0.6, 0.78, 0.85), p), (1, 1, 1), 0.2), outline=False)
    # thuyền buồm trôi chậm
    for fx, s in _BOATS:
        bx = (fx * W + t * 12) % (W + 400) - 200
        _boat(ctx, bx, rv + 0.045 * H + math.sin(t * 1.5 + fx) * 1.5, s, p)


def _near(ctx, W, H, t, cam_x, p):
    off = _scroll("near", cam_x)
    ground = 0.90 * H
    # tán đa ở mép trên, chỉ chiếm vùng y < 22%
    for fx, _ in _LEAVES_TOP:
        for xx in _vis(fx, off, W, 120):
            _seg(ctx, (xx, -4), (xx + 30, 0.10 * H), 9, _lit((0.30, 0.22, 0.14), p))
            for k in range(9):
                lx = xx + 30 + math.cos(k * 1.1) * 60
                ly = 0.10 * H + math.sin(k * 1.7) * 30 + 0.05 * H * math.sin(t * 0.8 + k)
                _circle(ctx, lx, ly, 22 + (k % 3) * 4, _lit((0.20, 0.42, 0.20), p), lw=1.5)
    # bờ đất và cỏ ở đáy
    _poly(ctx, [(0, ground + 6), (W * 0.3, ground - 2), (W * 0.7, ground + 4), (W, ground - 1),
                (W, H), (0, H)], _lit((0.42, 0.31, 0.20), p), lw=2.0)
    for fx in _TUFTS:
        for xx in _vis(fx, off, W, 30):
            hh = 14 + 6 * math.sin(fx * 90 + t * 1.2)
            for dx in (-6, 0, 6):
                _seg(ctx, (xx, ground + 8), (xx + dx + 2 * math.sin(t + fx * 9), ground + 8 - hh), 2.5,
                     _lit((0.32, 0.50, 0.24), p), outline=False)
    # cọc bến gỗ đóng xuống bờ
    for fx in _STAKES:
        for xx in _vis(fx, off, W, 40):
            _seg(ctx, (xx, ground + 4), (xx, ground - 0.07 * H), 6, _lit((0.36, 0.25, 0.15), p))
            _shadow(ctx, xx, ground + 8, 0.07 * H, 6, p)


# ---------------------------------------------------------------- vẽ chính
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC50. Khung W x H pixel; layer: sky|far|mid|near|all."""
    p = dict(TOD.get(tod, TOD["morning"]))
    p["sd"] = 1 if p["sun_x"] < 0.5 else -1   # nắng bên trái -> bóng đổ sang phải
    fns = {"sky": lambda: _sky(ctx, W, H, t, p),
           "far": lambda: _far(ctx, W, H, t, cam_x, p),
           "mid": lambda: _mid(ctx, W, H, t, cam_x, p),
           "near": lambda: _near(ctx, W, H, t, cam_x, p)}
    order = ["sky", "far", "mid", "near"] if layer == "all" else [layer]
    for name in order:
        fn = fns.get(name)
        if fn is None:
            continue
        ctx.save()
        ctx.set_line_cap(1)
        ctx.set_line_join(1)
        fn()
        ctx.restore()
