# -*- coding: utf-8 -*-
"""BC49 - Thành Tây Đô (1397, Vĩnh Lộc, Thanh Hóa): thành đá vôi khổng lồ, cổng tháp gỗ hai tầng mái ngói.
Phong cách cắt giấy 2D: viền nâu sẫm, mảng màu phẳng, một nguồn sáng theo giờ, bóng đổ cùng hướng.
Thị sai: sky 2%, far 5%, mid 25%, near 100%; cam_x tính bằng mét, 1 m = 12 px.
Không đọc file, không mạng, không random toàn cục (dùng hàm băm xác định)."""
import math
import cairo
from engine.rig import _poly, _seg, _circle, hex2rgb, shade, mix, OUTLINE

META = {"id": "BC49", "ten": "Thành Tây Đô", "layers": ["sky", "far", "mid", "near"]}

PXM = 12.0
PAR = {"sky": 0.02, "far": 0.05, "mid": 0.25, "near": 1.0}

TOD = {
    "dawn":    dict(top="#4A5A7A", bot="#F2A65A", sun=(0.12, 0.66), scol="#FFB36B", sa=0.85,
                    k=0.82, amb="#E89A6A", am=0.28, sh=1.5, night=0),
    "morning": dict(top="#7FB8E0", bot="#EEF6F4", sun=(0.22, 0.16), scol="#FFF3C4", sa=0.90,
                    k=1.00, amb="#FFE7B0", am=0.10, sh=0.45, night=0),
    "noon":    dict(top="#4F9FD9", bot="#DDF0F8", sun=(0.50, 0.02), scol="#FFFBE6", sa=0.95,
                    k=1.04, amb="#FFFFFF", am=0.00, sh=0.08, night=0),
    "dusk":    dict(top="#3B3558", bot="#E0643A", sun=(0.90, 0.62), scol="#FF8A4C", sa=0.80,
                    k=0.78, amb="#E0785A", am=0.30, sh=-1.1, night=0),
    "night":   dict(top="#0B1230", bot="#24325A", sun=(0.80, -0.20), scol="#C9D6F0", sa=0.35,
                    k=0.42, amb="#3A4A7A", am=0.55, sh=-0.4, night=1),
}

STONE = (0.81, 0.77, 0.69)
JOINT = (0.42, 0.38, 0.32)
WOOD = (0.42, 0.29, 0.18)
ROOF = (0.23, 0.18, 0.16)
TREE = (0.31, 0.42, 0.23)
GRASS = (0.48, 0.60, 0.32)
FAR1 = (0.49, 0.56, 0.63)
FAR2 = (0.36, 0.45, 0.50)
MOAT = (0.31, 0.50, 0.53)
BAMBOO = (0.44, 0.60, 0.29)
GOLD = (0.95, 0.75, 0.25)
CLOTH = (0.80, 0.22, 0.16)


def _env(tod):
    e = dict(TOD.get(tod, TOD["morning"]))
    e["lit_left"] = e["sun"][0] < 0.5
    e["amb_rgb"] = hex2rgb(e["amb"])
    e["bot_rgb"] = hex2rgb(e["bot"])
    return e


def _L(rgb, e, extra=1.0):
    return mix(shade(rgb, e["k"] * extra), e["amb_rgb"], e["am"])


def _h(i, s=0.0):
    return (math.sin(i * 127.1 + s * 311.7) * 43758.5453) % 1.0


def _fill(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _shadow(ctx, pts, a):
    ctx.set_source_rgba(0, 0, 0, a)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.fill()


def _ridge(wx, H, k):
    a = 0.09 if k == 0 else 0.06
    s1 = math.sin(wx * 0.0031 + k * 2.1)
    s2 = math.sin(wx * 0.0117 + 1.3 + k)
    return H * (0.46 + 0.09 * k) - a * H * (0.5 + 0.5 * s1) - 0.05 * H * (0.5 + 0.5 * s2)


# ---------------------------------------------------------------- bầu trời
def _sky(ctx, W, H, t, off, e):
    grad = cairo.LinearGradient(0, 0, 0, H)
    grad.add_color_stop_rgb(0, *hex2rgb(e["top"]))
    grad.add_color_stop_rgb(1, *hex2rgb(e["bot"]))
    ctx.set_source(grad)
    ctx.paint()
    sx, sy = e["sun"][0] * W, e["sun"][1] * H
    if e["night"]:
        for i in range(48):
            x = (_h(i, 1) * W + off * 0.3) % W
            y = _h(i, 2) * H * 0.45
            ctx.arc(x, y, 0.8 + 1.2 * _h(i, 3), 0, math.tau)
            ctx.set_source_rgba(1, 1, 0.95, 0.55 + 0.4 * math.sin(t * 2 + i))
            ctx.fill()
        _circle(ctx, sx, sy, 22, (0.93, 0.94, 0.86), outline=False)
        _circle(ctx, sx + 7, sy - 4, 18, hex2rgb(e["top"]), outline=False)
    else:
        glow = cairo.RadialGradient(sx, sy, 0, sx, sy, H * 0.38)
        r, g, b = hex2rgb(e["scol"])
        glow.add_color_stop_rgba(0, r, g, b, 0.55 * e["sa"])
        glow.add_color_stop_rgba(1, r, g, b, 0.0)
        ctx.set_source(glow)
        ctx.arc(sx, sy, H * 0.38, 0, math.tau)
        ctx.fill()
        _circle(ctx, sx, sy, H * 0.05, hex2rgb(e["scol"]), outline=False)
    cloud = mix(e["bot_rgb"], (1, 1, 1), 0.6)
    span = W * 1.6
    for i in range(4):
        cx = (_h(i, 5) * span + off * 0.02 + t * 8 * (1 + _h(i, 6))) % span - W * 0.3
        cy = H * (0.08 + 0.2 * _h(i, 7))
        for dx, rr in ((0, 26), (30, 20), (-28, 18)):
            _circle(ctx, cx + dx, cy, rr, cloud, outline=False)


# ---------------------------------------------------------------- xa
def _far(ctx, W, H, off, e):
    haze = e["bot_rgb"]
    for k, col in enumerate((FAR1, FAR2)):
        pts = [(sx, _ridge(sx - off, H, k)) for sx in range(-60, W + 61, 24)]
        pts += [(W + 60, H), (-60, H)]
        _poly(ctx, pts, mix(_L(col, e), haze, 0.30 + 0.25 * k), lw=1.5)


# ---------------------------------------------------------------- cây đa (gốc thấp, tán vượt mép tường)
def _da(ctx, x, yb, H, sc, e, t):
    sway = 3 * math.sin(t * 0.6 + x * 0.01)
    ty = yb - 0.12 * H * sc
    _poly(ctx, [(x - 9 * sc, yb), (x + 9 * sc, yb), (x + 5 * sc, ty), (x - 5 * sc, ty)], _L(WOOD, e), lw=1.5)
    cy = ty - 0.10 * H * sc
    base = _L(TREE, e)
    light = mix(base, (1, 1, 0.8), 0.25)
    for j in range(6):
        ang = j * math.tau / 6 + 0.3
        r = 0.07 * H * sc * (0.85 + 0.3 * _h(j, x))
        cx = x + sway + math.cos(ang) * 0.10 * H * sc
        cy2 = cy + math.sin(ang) * 0.04 * H * sc
        _circle(ctx, cx, cy2, r, base, lw=1.5)
        _circle(ctx, cx - r * 0.3, cy2 - r * 0.35, r * 0.5, light, outline=False)


def _trees(ctx, W, H, off, e, t):
    sp = 900
    for k in range(math.floor((-off - 200) / sp), math.ceil((W - off + 200) / sp) + 1):
        x = k * sp + 450 + (_h(k) - 0.5) * 240 + off
        _da(ctx, x, 0.47 * H, H, 0.9 + 0.3 * _h(k, 4), e, t)


# ---------------------------------------------------------------- mái cong
def _roof(ctx, cx, y, w, h, e):
    """Mái ngói hai đầu đao cong: đường cong bezier ở mép."""
    col = _L(ROOF, e)
    hw = w / 2
    ctx.move_to(cx - hw, y)
    ctx.curve_to(cx - hw * 0.6, y - h * 0.12, cx - hw * 0.25, y - h * 0.22, cx, y - h * 0.22)
    ctx.curve_to(cx + hw * 0.25, y - h * 0.22, cx + hw * 0.6, y - h * 0.12, cx + hw, y)
    ctx.curve_to(cx + hw + w * 0.12, y - h * 0.55, cx + hw + w * 0.12, y - h * 0.9, cx + hw + w * 0.16, y - h * 1.1)
    ctx.curve_to(cx + hw * 0.7, y + h * 0.3, cx - hw * 0.7, y + h * 0.3, cx - hw - w * 0.16, y - h * 1.1)
    ctx.curve_to(cx - hw - w * 0.12, y - h * 0.9, cx - hw - w * 0.12, y - h * 0.55, cx - hw, y)
    ctx.close_path()
    _fill(ctx, col)
    ctx.fill_preserve()
    ctx.set_line_width(1.8)
    _fill(ctx, OUTLINE)
    ctx.stroke()
    _seg(ctx, (cx - hw * 0.8, y + h * 0.05), (cx + hw * 0.8, y + h * 0.05), 2, mix(col, (1, 1, 1), 0.22), outline=False)


def _gate(ctx, cx, yt, yb, H, e):
    """Cổng tháp: đế đá có vòm, hai tầng gỗ mái ngói cong, bóng đổ xuống đất."""
    stone = _L(STONE, e)
    top = yt - 0.02 * H
    dx = e["sh"] * 0.25 * H
    _shadow(ctx, [(cx - 118, yb), (cx + 118, yb), (cx + 118 + dx, yb + 0.03 * H), (cx - 118 + dx, yb + 0.03 * H)],
            0.22 * e["sa"] + 0.05)
    _poly(ctx, [(cx - 118, top), (cx + 118, top), (cx + 118, yb), (cx - 118, yb)], stone, lw=2)
    r = 46
    ctx.move_to(cx - r, yb)
    ctx.line_to(cx - r, yb - 0.10 * H)
    ctx.arc(cx, yb - 0.10 * H, r, math.pi, 2 * math.pi)
    ctx.line_to(cx + r, yb)
    ctx.close_path()
    _fill(ctx, OUTLINE)
    ctx.fill()
    h1 = 0.10 * H
    _poly(ctx, [(cx - 95, top - h1), (cx + 95, top - h1), (cx + 95, top), (cx - 95, top)], _L(WOOD, e), lw=1.8)
    for i in range(5):
        xx = cx - 76 + i * 38
        _seg(ctx, (xx, top - h1 + 6), (xx, top - 4), 2, shade(_L(WOOD, e), 0.6), outline=False)
    _roof(ctx, cx, top - h1, 260, 0.09 * H, e)
    y2 = top - h1 - 0.07 * H
    _poly(ctx, [(cx - 62, y2 - 0.07 * H), (cx + 62, y2 - 0.07 * H), (cx + 62, y2), (cx - 62, y2)], _L(WOOD, e), lw=1.8)
    _roof(ctx, cx, y2 - 0.07 * H, 180, 0.07 * H, e)
    _seg(ctx, (cx, y2 - 0.07 * H - 0.05 * H), (cx, y2 - 0.07 * H - 0.11 * H), 3, _L(GOLD, e))
    _circle(ctx, cx, y2 - 0.07 * H - 0.115 * H, 4, _L(GOLD, e), lw=1)
    # cờ đỏ hai bên cổng
    for s in (-1, 1):
        px = cx + s * 150
        _seg(ctx, (px, yb), (px, yt - 0.20 * H), 3, _L(WOOD, e))
        _poly(ctx, [(px, yt - 0.20 * H), (px + s * 34, yt - 0.18 * H + 3 * math.sin(t_phase())),
                    (px + s * 34, yt - 0.12 * H), (px, yt - 0.13 * H)], _L(CLOTH, e), lw=1.2)


def t_phase():
    return 0.0


def _wall(ctx, W, H, off, e):
    """Tường đá xếp gạch so le, viền nâu nhẹ, lỗ châu mai, cổng tháp."""
    yt, yb = 0.40 * H, 0.72 * H
    course = max(14.0, H * 0.045)
    bw = course * 2.4
    x0, x1 = -off - bw * 2, W - off + bw * 2
    base = _L(STONE, e)
    joint = _L(JOINT, e)
    rows = int((yb - yt) / course) + 1
    for r in range(rows):
        y = yt + r * course
        sh = (r % 2) * bw / 2
        for c in range(math.floor((x0 - sh) / bw), math.ceil((x1 - sh) / bw) + 1):
            x = c * bw + sh
            col = shade(base, 0.93 + 0.10 * _h(c * 7 + r * 13))
            _poly(ctx, [(x, y), (x + bw, y), (x + bw, y + course), (x, y + course)], col, outline=False)
            edge = x + bw - bw * 0.10 if e["lit_left"] else x
            _poly(ctx, [(edge, y), (edge + bw * 0.10, y), (edge + bw * 0.10, y + course), (edge, y + course)],
                  shade(col, 0.72), outline=False)
            _seg(ctx, (x, y + course), (x + bw, y + course), 1.4, joint, outline=False)
            _seg(ctx, (x, y), (x, y + course), 1.4, joint, outline=False)
    for x in range(int(math.floor(x0 / 36)) * 36, int(x1), 36):
        _poly(ctx, [(x, yt - 0.045 * H), (x + 22, yt - 0.045 * H), (x + 22, yt), (x, yt)], base, lw=1.5)
    _poly(ctx, [(x0, yt), (x1, yt), (x1, yt + 3), (x0, yt + 3)], shade(base, 1.1), outline=False)
    for k in range(math.floor((-off - 200) / 2000), math.ceil((W - off + 200) / 2000) + 1):
        _gate(ctx, k * 2000 + 1000 + off, yt, yb, H, e)


def _moat_field(ctx, W, H, off, e, t):
    yb = 0.72 * H
    my = yb + 0.05 * H
    water = _L(MOAT, e)
    _poly(ctx, [(-40, yb), (W + 40, yb), (W + 40, my), (-40, my)], water, outline=False)
    for i in range(5):
        yy = yb + 4 + i * 4.5 * (H / 600)
        xs = -40 + (t * 20 + i * 55) % 120
        while xs < W + 40:
            _seg(ctx, (xs, yy), (xs + 30, yy), 1.4, mix(water, (1, 1, 1), 0.35), outline=False)
            xs += 140
    _poly(ctx, [(-40, my), (W + 40, my), (W + 40, H), (-40, H)], _L(GRASS, e, 0.92), outline=False)
    dx = e["sh"] * 0.32 * H
    _shadow(ctx, [(-40, my), (W + 40, my), (W + 40 + dx, my + 0.05 * H), (-40 + dx, my + 0.05 * H)],
            0.18 * e["sa"] + 0.05)


# ---------------------------------------------------------------- gần
def _bamboo(ctx, x, H, e, t):
    base_y = 1.02 * H
    hgt = 0.62 * H
    dx = e["sh"] * hgt
    _shadow(ctx, [(x - 30, base_y), (x + 30, base_y), (x + 30 + dx, base_y - 0.03 * H), (x - 30 + dx, base_y - 0.03 * H)],
            0.28 * e["sa"] + 0.05)
    for j in range(5):
        sx = x + (j - 2) * 14
        top = base_y - hgt * (0.8 + 0.2 * _h(j, x))
        bend = 6 * math.sin(t * 0.9 + j)
        _seg(ctx, (sx, base_y), (sx + bend, top), 6, _L(BAMBOO, e))
        for n in range(4):
            yy = base_y - (n + 1) * hgt / 5
            _seg(ctx, (sx - 3, yy), (sx + 3, yy), 1.2, shade(_L(BAMBOO, e), 0.7), outline=False)
        for m in range(3):
            lx = sx + bend * (m + 1) / 3 + (-1 if m % 2 else 1) * 16
            ly = top + m * 24
            _poly(ctx, [(sx + bend, ly), (lx, ly - 6), (lx + 4, ly + 4)], _L(BAMBOO, e, 1.08), lw=1)


def _stele(ctx, x, H, e):
    """Bia đá có rùa đội bia: đạo cụ đặt ở mép trước."""
    base_y = 0.99 * H
    w, hh = 34, 0.20 * H
    _shadow(ctx, [(x - w / 2, base_y), (x + w / 2, base_y),
                  (x + w / 2 + e["sh"] * hh, base_y - 0.02 * H), (x - w / 2 + e["sh"] * hh, base_y - 0.02 * H)], 0.25)
    col = _L(STONE, e, 0.95)
    _poly(ctx, [(x - w / 2, base_y), (x + w / 2, base_y), (x + w / 2, base_y - hh), (x, base_y - hh - 14),
                (x - w / 2, base_y - hh)], col, lw=2)
    _seg(ctx, (x, base_y - hh + 10), (x, base_y - 10), 2, shade(col, 0.6), outline=False)
    _poly(ctx, [(x - 24, base_y), (x + 24, base_y), (x + 18, base_y - 10), (x - 18, base_y - 10)], shade(col, 0.85), lw=1.5)


def _near(ctx, W, H, off, e, t):
    ground_y = 0.88 * H
    _poly(ctx, [(-40, ground_y), (W + 40, ground_y), (W + 40, H + 4), (-40, H + 4)], _L(GRASS, e), outline=False)
    for k in range(math.floor((-off - 60) / 210), math.ceil((W - off + 60) / 210) + 1):
        x = k * 210 + (_h(k, 9) - 0.5) * 40 + off
        y = 0.95 * H + (_h(k, 10) - 0.5) * 10
        _poly(ctx, [(x - 38, y), (x + 38, y), (x + 34, y + 10), (x - 34, y + 10)], _L(STONE, e, 0.97), lw=1.5)
        _seg(ctx, (x - 36, y + 3), (x + 36, y + 3), 1, shade(_L(STONE, e), 0.7), outline=False)
    for i, sx in enumerate(range(-20, W + 30, 26)):
        by = ground_y + 0.02 * H * _h(i, 11)
        bend = 4 * math.sin(t * 1.5 + i * 0.7)
        _seg(ctx, (sx, by), (sx + bend - 3, by - 12), 2, _L(GRASS, e, 1.1), outline=False)
    for k in range(math.floor((-off - 200) / 700), math.ceil((W - off + 200) / 700) + 1):
        x = k * 700 + 150 + off
        if x < 0.16 * W or x > 0.84 * W:
            _bamboo(ctx, x, H, e, t)
    for k in range(math.floor((-off - 200) / 1500), math.ceil((W - off + 200) / 1500) + 1):
        x = k * 1500 + 700 + off
        if x < 0.14 * W or x > 0.86 * W:
            _stele(ctx, x, H, e)


# ---------------------------------------------------------------- điểm vào
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC49. layer: sky | far | mid | near | all."""
    e = _env(tod)
    names = ["sky", "far", "mid", "near"] if layer == "all" else [layer]
    for name in names:
        off = -cam_x * PXM * PAR.get(name, 1.0)
        ctx.save()
        if name == "sky":
            _sky(ctx, W, H, t, off, e)
        elif name == "far":
            _far(ctx, W, H, off, e)
        elif name == "mid":
            _trees(ctx, W, H, off, e, t)
            _wall(ctx, W, H, off, e)
            _moat_field(ctx, W, H, off, e, t)
        elif name == "near":
            _near(ctx, W, H, off, e, t)
        ctx.restore()
