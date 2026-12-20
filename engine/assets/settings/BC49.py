# -*- coding: utf-8 -*-
"""BC49 - Thành Tây Đô (1397, Vĩnh Lộc, Thanh Hóa): thành đá vôi, cổng tháp gỗ hai tầng mái ngói.
Cắt giấy 2D: viền nâu sẫm, mảng phẳng, một nguồn sáng theo giờ; mặt khuất đổ tối, bóng đổ cùng hướng.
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
                    k=0.84, amb="#E89A6A", am=0.24, sh=1.5, night=0),
    "morning": dict(top="#7FB8E0", bot="#EEF6F4", sun=(0.22, 0.16), scol="#FFF3C4", sa=0.90,
                    k=1.00, amb="#FFE7B0", am=0.10, sh=0.45, night=0),
    "noon":    dict(top="#4F9FD9", bot="#DDF0F8", sun=(0.50, 0.02), scol="#FFFBE6", sa=0.95,
                    k=1.04, amb="#FFFFFF", am=0.00, sh=0.08, night=0),
    "dusk":    dict(top="#3B3558", bot="#E0643A", sun=(0.90, 0.62), scol="#FF8A4C", sa=0.80,
                    k=0.82, amb="#E0785A", am=0.22, sh=-1.1, night=0),
    "night":   dict(top="#0B1230", bot="#24325A", sun=(0.80, -0.20), scol="#C9D6F0", sa=0.35,
                    k=0.45, amb="#3A4A7A", am=0.50, sh=-0.4, night=1),
}

STONE = (0.81, 0.77, 0.69)
JOINT = (0.42, 0.38, 0.32)
WOOD = (0.42, 0.29, 0.18)
ROOF = (0.30, 0.22, 0.19)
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
    ctx.set_source_rgba(0.05, 0.03, 0.08, a)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.fill()


def _cast(ctx, x, yb, w, hgt, e, a):
    dx = max(-1.2, min(1.2, e["sh"])) * hgt * 0.6
    _shadow(ctx, [(x - w / 2, yb), (x + w / 2, yb), (x + w / 2 + dx, yb + 0.02 * hgt), (x - w / 2 + dx, yb + 0.02 * hgt)],
            a * e["sa"] + 0.05)


def _ridge(wx, H, k):
    a = 0.09 if k == 0 else 0.06
    s1 = math.sin(wx * 0.0031 + k * 2.1)
    s2 = math.sin(wx * 0.0117 + 1.3 + k)
    return H * (0.46 + 0.09 * k) - a * H * (0.5 + 0.5 * s1) - 0.05 * H * (0.5 + 0.5 * s2)


def _sky(ctx, W, H, t, off, e):
    grad = cairo.LinearGradient(0, 0, 0, H)
    grad.add_color_stop_rgb(0, *hex2rgb(e["top"]))
    grad.add_color_stop_rgb(1, *hex2rgb(e["bot"]))
    ctx.set_source(grad)
    ctx.paint()
    sx, sy = e["sun"][0] * W, e["sun"][1] * H
    if e["night"]:
        for i in range(36):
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
    for i in range(3):
        cx = (_h(i, 5) * span + off * 0.02 + t * 8 * (1 + _h(i, 6))) % span - W * 0.3
        cy = H * (0.08 + 0.2 * _h(i, 7))
        for dx, rr in ((0, 26), (30, 20), (-28, 18)):
            ctx.arc(cx + dx, cy, rr, 0, math.tau)
            ctx.new_sub_path()
        _fill(ctx, cloud)
        ctx.fill()


def _far(ctx, W, H, off, e):
    haze = e["bot_rgb"]
    for k, col in enumerate((FAR1, FAR2)):
        pts = [(sx, _ridge(sx - off, H, k)) for sx in range(-60, W + 61, 40)]
        pts += [(W + 60, H), (-60, H)]
        _poly(ctx, pts, mix(_L(col, e), haze, 0.30 + 0.25 * k), lw=1.5)


def _da(ctx, x, yb, H, sc, e, t):
    """Đa: thân to, rễ phụ buông, tán nhiều cụm; trái sáng, phải tối."""
    sway = 2.5 * math.sin(t * 0.6 + x * 0.01)
    trunk = _L(WOOD, e)
    ty = yb - 0.20 * H * sc
    _poly(ctx, [(x - 16 * sc, yb), (x + 16 * sc, yb), (x + 7 * sc, ty), (x - 7 * sc, ty)], trunk, lw=1.5)
    _poly(ctx, [(x + 3 * sc, yb), (x + 16 * sc, yb), (x + 7 * sc, ty), (x + 2 * sc, ty)], shade(trunk, 0.7), outline=False)
    for side in (-1, 1):
        _seg(ctx, (x + side * 10 * sc, yb - 6), (x + side * 26 * sc, yb + 2), 3 * sc, trunk)
    cy = ty - 0.06 * H * sc
    base = _L(TREE, e)
    dark = shade(base, 0.72)
    light = mix(base, (1, 1, 0.8), 0.28)
    blobs = [(-0.16, 0.0, 0.12), (0.0, -0.08, 0.14), (0.16, -0.02, 0.12),
             (-0.08, 0.05, 0.11), (0.10, 0.06, 0.10), (0.0, 0.04, 0.09)]
    for j, (dx, dy, rr) in enumerate(blobs):
        cx = x + sway + dx * H * sc
        cy2 = cy + dy * H * sc
        r = rr * H * sc * (0.9 + 0.2 * _h(j, x))
        _circle(ctx, cx, cy2, r, dark if dx > 0 else base, lw=1.5)
        _circle(ctx, cx - r * 0.3, cy2 - r * 0.35, r * 0.45, light, outline=False)


def _trees(ctx, W, H, off, e, t):
    sp = 900
    for k in range(math.floor((-off - 260) / sp), math.ceil((W - off + 260) / sp) + 1):
        x = k * sp + 450 + (_h(k) - 0.5) * 240 + off
        _da(ctx, x, 0.43 * H, H, 0.9 + 0.3 * _h(k, 4), e, t)


def _roof(ctx, cx, y, w, h, e):
    """Mái ngói đầu đao: đáy phẳng ở y, hai góc vểnh, nóc hẹp ở y-h."""
    col = _L(ROOF, e)
    hw = w / 2
    ctx.move_to(cx - hw * 1.12, y - h * 0.5)
    ctx.curve_to(cx - hw * 1.0, y - h * 0.05, cx - hw * 0.7, y + h * 0.05, cx - hw * 0.5, y + h * 0.05)
    ctx.line_to(cx + hw * 0.5, y + h * 0.05)
    ctx.curve_to(cx + hw * 0.7, y + h * 0.05, cx + hw * 1.0, y - h * 0.05, cx + hw * 1.12, y - h * 0.5)
    ctx.curve_to(cx + hw * 0.8, y - h * 0.45, cx + hw * 0.5, y - h * 0.85, cx + hw * 0.32, y - h)
    ctx.line_to(cx - hw * 0.32, y - h)
    ctx.curve_to(cx - hw * 0.5, y - h * 0.85, cx - hw * 0.8, y - h * 0.45, cx - hw * 1.12, y - h * 0.5)
    ctx.close_path()
    _fill(ctx, col)
    ctx.fill_preserve()
    ctx.set_line_width(1.8)
    _fill(ctx, OUTLINE)
    ctx.stroke()
    # mặt phải tối, hàng ngói và nóc
    _poly(ctx, [(cx + hw * 0.32, y - h), (cx + hw * 0.5, y - h * 0.85), (cx + hw * 1.0, y - h * 0.4),
                (cx + hw * 0.5, y + h * 0.05), (cx + hw * 0.3, y + h * 0.05)], shade(col, 0.72), outline=False)
    for i in range(-3, 4):
        _seg(ctx, (cx + i * hw * 0.12, y - h * 0.95), (cx + i * hw * 0.26, y), 1, shade(col, 0.65), outline=False)
    _seg(ctx, (cx - hw * 0.34, y - h), (cx + hw * 0.34, y - h), 3.5, mix(col, (1, 0.8, 0.5), 0.3))
    _seg(ctx, (cx - hw * 0.9, y - h * 0.3), (cx - hw * 0.4, y - h * 0.6), 2, mix(col, (1, 1, 1), 0.22), outline=False)
    _seg(ctx, (cx - hw * 0.5, y + h * 0.1), (cx + hw * 0.5, y + h * 0.1), 3, shade(col, 0.45), outline=False)


def _gate(ctx, cx, yt, yb, H, e, t):
    stone = _L(STONE, e)
    side = _L(STONE, e, 0.62)
    top = yt - 0.02 * H
    dsx = 26 if e["lit_left"] else -26
    _cast(ctx, cx, yb, 236, 0.22 * H, e, 0.22)
    sx = 118 if e["lit_left"] else -118
    _poly(ctx, [(cx + sx, top), (cx + sx + dsx, top - 10), (cx + sx + dsx, yb - 10), (cx + sx, yb)], side, lw=2)
    _poly(ctx, [(cx - 118, top), (cx + 118, top), (cx + 118, yb), (cx - 118, yb)], stone, lw=2)
    _poly(ctx, [(cx + 70, top), (cx + 118, top), (cx + 118, yb), (cx + 70, yb)], shade(stone, 0.82), outline=False)
    _seg(ctx, (cx - 118, yb - 2), (cx + 118, yb - 2), 4, shade(stone, 0.7), outline=False)
    r = 46
    yc = yb - 0.10 * H
    ctx.arc(cx, yc, r + 7, math.pi, 2 * math.pi)  # viền vòm đá
    ctx.line_to(cx + r + 7, yb)
    ctx.line_to(cx - r - 7, yb)
    ctx.close_path()
    _fill(ctx, shade(stone, 0.72))
    ctx.fill_preserve()
    ctx.set_line_width(1.8)
    _fill(ctx, OUTLINE)
    ctx.stroke()
    ctx.move_to(cx - r, yb)
    ctx.line_to(cx - r, yc)
    ctx.arc(cx, yc, r, math.pi, 2 * math.pi)
    ctx.line_to(cx + r, yb)
    ctx.close_path()
    _fill(ctx, OUTLINE)
    ctx.fill()
    # cánh cổng gỗ mở hé bên phía tối
    _poly(ctx, [(cx + 20, yb), (cx + r, yb), (cx + r, yc + 6), (cx + 20, yc - 18)], shade(_L(WOOD, e), 0.6), lw=1.2)
    h1 = 0.10 * H
    wood = _L(WOOD, e)
    _poly(ctx, [(cx - 95, top - h1), (cx + 95, top - h1), (cx + 95, top), (cx - 95, top)], wood, lw=1.8)
    _poly(ctx, [(cx + 40, top - h1), (cx + 95, top - h1), (cx + 95, top), (cx + 40, top)], shade(wood, 0.7), outline=False)
    for i in range(5):
        xx = cx - 76 + i * 38
        _seg(ctx, (xx, top - h1 + 6), (xx, top - 4), 2, shade(wood, 0.6), outline=False)
    rh1 = 0.09 * H
    _roof(ctx, cx, top - h1 + 2, 250, rh1, e)
    y2 = top - h1 - rh1 * 0.8
    h2 = 0.07 * H
    _poly(ctx, [(cx - 62, y2 - h2), (cx + 62, y2 - h2), (cx + 62, y2), (cx - 62, y2)], wood, lw=1.8)
    _poly(ctx, [(cx + 20, y2 - h2), (cx + 62, y2 - h2), (cx + 62, y2), (cx + 20, y2)], shade(wood, 0.7), outline=False)
    _poly(ctx, [(cx - 40, y2 - h2 + 12), (cx - 14, y2 - h2 + 12), (cx - 14, y2 - 8), (cx - 40, y2 - 8)], shade(wood, 0.4), lw=1)
    rh2 = 0.07 * H
    _roof(ctx, cx, y2 - h2 + 2, 170, rh2, e)
    yk = y2 - h2 - rh2
    _seg(ctx, (cx, yk), (cx, yk - 0.05 * H), 3, _L(GOLD, e))
    _circle(ctx, cx, yk - 0.055 * H, 4, _L(GOLD, e), lw=1)
    for s in (-1, 1):
        px = cx + s * 150
        _seg(ctx, (px, yb), (px, yt - 0.20 * H), 3, shade(wood, 0.8))
        w = 4 * math.sin(t * 2.2 + (0 if s < 0 else 1.3))
        _poly(ctx, [(px, yt - 0.20 * H), (px + s * 34, yt - 0.18 * H + w), (px + s * 34, yt - 0.12 * H + w), (px, yt - 0.13 * H)],
              _L(CLOTH, e), lw=1.2)


def _wall(ctx, W, H, off, e, t):
    """Tường đá: gạch gộp theo 3 tông, mạch gộp một nét (nhanh)."""
    yt, yb = 0.40 * H, 0.72 * H
    course = max(14.0, H * 0.045)
    bw = course * 2.4
    x0, x1 = -off - bw * 2, W - off + bw * 2
    base = _L(STONE, e)
    joint = _L(JOINT, e)
    _poly(ctx, [(x0, yt), (x1, yt), (x1, yb), (x0, yb)], base, outline=False)
    rows = int((yb - yt) / course) + 1
    tones = ([], [])
    jp = []
    for r in range(rows):
        y = yt + r * course
        sh = (r % 2) * bw / 2
        for c in range(math.floor((x0 - sh) / bw), math.ceil((x1 - sh) / bw) + 1):
            x = c * bw + sh
            v = _h(c * 7 + r * 13)
            if v < 0.3:
                tones[0].append((x, y))
            elif v > 0.72:
                tones[1].append((x, y))
            jp.append((x, y))
    for lst, f in zip(tones, (0.88, 1.07)):
        for x, y in lst:
            ctx.rectangle(x, y, bw, course)
        _fill(ctx, shade(base, f))
        ctx.fill()
    for x, y in jp:
        ctx.move_to(x, y)
        ctx.line_to(x, y + course)
    for r in range(rows + 1):
        y = yt + r * course
        ctx.move_to(x0, y)
        ctx.line_to(x1, y)
    ctx.set_line_width(1.2)
    _fill(ctx, joint)
    ctx.stroke()
    # đỉnh tường: răng cưa (batch)
    mh = 0.045 * H
    xs = range(int(math.floor(x0 / 36)) * 36, int(x1), 36)
    for x in xs:
        ctx.rectangle(x, yt - mh, 22, mh)
    _fill(ctx, base)
    ctx.fill_preserve()
    ctx.set_line_width(1.5)
    _fill(ctx, OUTLINE)
    ctx.stroke()
    for x in xs:
        ctx.rectangle(x + 14, yt - mh, 8, mh)
    _fill(ctx, shade(base, 0.7))
    ctx.fill()
    _shadow(ctx, [(x0, yt), (x1, yt), (x1, yt + 5), (x0, yt + 5)], 0.28 * e["sa"])
    for k in range(math.floor((-off - 260) / 2000), math.ceil((W - off + 260) / 2000) + 1):
        _gate(ctx, k * 2000 + 1000 + off, yt, yb, H, e, t)


def _moat_field(ctx, W, H, off, e, t):
    yb = 0.72 * H
    my = yb + 0.05 * H
    water = _L(MOAT, e)
    _poly(ctx, [(-40, yb), (W + 40, yb), (W + 40, my), (-40, my)], water, outline=False)
    rip = mix(water, (1, 1, 1), 0.35)
    for i in range(4):
        yy = yb + 4 + i * 5 * (H / 600)
        xs = -40 + (t * 20 + i * 55) % 120
        while xs < W + 40:
            ctx.move_to(xs, yy)
            ctx.line_to(xs + 30, yy)
            xs += 140
    ctx.set_line_width(1.4)
    _fill(ctx, rip)
    ctx.stroke()
    _poly(ctx, [(-40, my), (W + 40, my), (W + 40, H), (-40, H)], _L(GRASS, e, 0.92), outline=False)
    dx = max(-1.2, min(1.2, e["sh"])) * 0.2 * H
    _shadow(ctx, [(-40, my), (W + 40, my), (W + 40 + dx, my + 0.05 * H), (-40 + dx, my + 0.05 * H)],
            0.18 * e["sa"] + 0.05)


def _bamboo(ctx, x, H, e, t):
    base_y = 1.02 * H
    hgt = 0.62 * H
    _cast(ctx, x, base_y, 60, hgt * 0.5, e, 0.28)
    col = _L(BAMBOO, e)
    for j in range(5):
        sx = x + (j - 2) * 14
        top = base_y - hgt * (0.8 + 0.2 * _h(j, x))
        bend = 6 * math.sin(t * 0.9 + j)
        _seg(ctx, (sx, base_y), (sx + bend, top), 7, _L(BAMBOO, e, 1.0 if j % 2 else 0.88))
        for n in range(4):
            yy = base_y - (n + 1) * hgt / 5
            ctx.move_to(sx - 4, yy)
            ctx.line_to(sx + 4, yy)
        ctx.set_line_width(1.6)
        _fill(ctx, shade(col, 0.6))
        ctx.stroke()
        for m in range(3):
            lx = sx + bend * (m + 2) / 4 + (-1 if m % 2 else 1) * 26
            ly = top + m * 30
            _poly(ctx, [(sx + bend, ly), (lx, ly - 9), (lx + 7, ly + 6)], _L(BAMBOO, e, 1.1), lw=1)


def _stele(ctx, x, H, e):
    """Bia đá trên bệ rùa."""
    base_y = 0.99 * H
    w, hh = 44, 0.26 * H
    _cast(ctx, x, base_y, w + 30, hh, e, 0.25)
    col = _L(STONE, e, 0.95)
    dark = shade(col, 0.68)
    tur = _L((0.55, 0.52, 0.42), e)
    # rùa: mai, đầu, chân
    ctx.save()
    ctx.translate(x, base_y - 4)
    ctx.scale(1.0, 0.45)
    ctx.arc(0, 0, 34, math.pi, 2 * math.pi)
    ctx.restore()
    ctx.close_path()
    _fill(ctx, tur)
    ctx.fill_preserve()
    ctx.set_line_width(1.8)
    _fill(ctx, OUTLINE)
    ctx.stroke()
    _circle(ctx, x + 38, base_y - 12, 7, tur, lw=1.5)
    _circle(ctx, x + 40, base_y - 14, 1.3, OUTLINE, outline=False)
    _poly(ctx, [(x - 30, base_y - 2), (x - 20, base_y - 2), (x - 22, base_y + 5), (x - 34, base_y + 5)], dark, lw=1.2)
    _poly(ctx, [(x + w / 2, base_y - hh), (x + w / 2 + 9, base_y - hh - 4), (x + w / 2 + 9, base_y - 18), (x + w / 2, base_y - 14)],
          dark, outline=False)
    _poly(ctx, [(x - w / 2, base_y - 14), (x + w / 2, base_y - 14), (x + w / 2, base_y - hh), (x, base_y - hh - 16),
                (x - w / 2, base_y - hh)], col, lw=2)
    for i in range(5):
        yy = base_y - hh + 18 + i * 0.035 * H
        _seg(ctx, (x - 11, yy), (x + 11, yy), 1.6, shade(col, 0.6), outline=False)


def _near(ctx, W, H, off, e, t):
    ground_y = 0.88 * H
    _poly(ctx, [(-40, ground_y), (W + 40, ground_y), (W + 40, H + 4), (-40, H + 4)], _L(GRASS, e), outline=False)
    for k in range(math.floor((-off - 60) / 210), math.ceil((W - off + 60) / 210) + 1):
        x = k * 210 + (_h(k, 9) - 0.5) * 40 + off
        y = 0.95 * H + (_h(k, 10) - 0.5) * 10
        col = _L(STONE, e, 0.80)
        _poly(ctx, [(x - 38, y), (x + 38, y), (x + 34, y + 10), (x - 34, y + 10)], col, lw=1.5)
        _poly(ctx, [(x - 34, y + 10), (x + 34, y + 10), (x + 34, y + 13), (x - 34, y + 13)], shade(col, 0.6), outline=False)
    for pass_, (ex, f) in enumerate(((0, 1.1), (6, 0.85))):
        for i, sx in enumerate(range(-20, W + 30, 26)):
            by = ground_y + 0.02 * H * _h(i, 11) + ex / 3
            bend = 4 * math.sin(t * 1.5 + i * 0.7)
            ctx.move_to(sx + ex, by)
            ctx.line_to(sx + ex + bend - 3, by - 12 + ex)
        ctx.set_line_width(2)
        _fill(ctx, _L(GRASS, e, f))
        ctx.stroke()
    for k in range(math.floor((-off - 260) / 700), math.ceil((W - off + 260) / 700) + 1):
        x = k * 700 + 150 + off
        if x < 0.16 * W or x > 0.84 * W:
            _bamboo(ctx, x, H, e, t)
    for k in range(math.floor((-off - 260) / 1500), math.ceil((W - off + 260) / 1500) + 1):
        x = k * 1500 + 700 + off
        if -60 < x < W + 60:
            _stele(ctx, x, H, e)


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
            _wall(ctx, W, H, off, e, t)
            _moat_field(ctx, W, H, off, e, t)
        elif name == "near":
            _near(ctx, W, H, off, e, t)
        ctx.restore()
