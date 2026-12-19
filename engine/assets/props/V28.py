# -*- coding: utf-8 -*-
"""V28 - Thang mây (công thành). Đạo cụ, kind = prop.
Gốc tọa độ = chân thang chạm đất (thành trái). Hướng sang phải.
100 đơn vị = 1,8 m; thang dài khoảng 5 m. Ánh sáng từ trên-trái, bóng đổ hướng phải-dưới.
Hoạt ảnh: idle (dựa tường thành, gió nhẹ), raise (dựng), lower (hạ), climb (giật móc khi leo)."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "V28", "ten": "Thang mây", "length_m": 5.0, "kind": "prop"}

TAU = math.tau
L = 280.0            # chiều dài thang (≈ 5 m)
W = 36.0             # khoảng cách hai thành thang
N_RUNG = 9
THETA_MIN = 5.0      # độ, lúc gần nằm
THETA_MAX = 62.0     # độ, lúc dựng vào tường
WOOD = (0.56, 0.41, 0.25)
WOOD_LT = (0.80, 0.64, 0.42)
WOOD_DK = (0.34, 0.23, 0.13)
IRON = (0.30, 0.30, 0.31)
ROPE = (0.80, 0.70, 0.48)
STONE = (0.66, 0.63, 0.58)
BROKEN_U = 0.62      # vị trí gãy trên thành (tỉ lệ chiều dài)
BROKEN_RUNG = 4      # thanh ngang bị mất
SHADOW = (0.05, 0.03, 0.02)
MERLON_W = 13.0      # bề rộng lỉ châu mai
MERLON_H = 11.0      # chiều cao lỉ châu mai
HAN_FLAG_TEXT = "陳"  # nhà Trần viết bằng chữ Hán


def _ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def _angle(anim, ph):
    if anim == "raise":
        return THETA_MIN + (THETA_MAX - THETA_MIN) * _ease(ph)
    if anim == "lower":
        return THETA_MIN + (THETA_MAX - THETA_MIN) * _ease(1.0 - ph)
    if anim == "climb":
        return THETA_MAX + 1.2 * math.sin(TAU * ph)
    return THETA_MAX + 0.6 * math.sin(TAU * ph * 0.5)   # idle


def _geom(theta):
    """Vector thành thang D = (dx, dy) từ chân đến đỉnh (dy âm = lên)."""
    r = math.radians(theta)
    return (L * math.cos(r), -L * math.sin(r))


def _rgba(ctx, rgb, a):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


# ---------------------------------------------------------------- tường thành (điểm tựa móc)
def _wall(ctx, D):
    x0 = W + D[0] + 14.0
    x1 = x0 + 150.0
    yt = D[1] + 4.0
    face = STONE
    # bóng tiếp xúc mềm dưới chân tường (nền tối sát móng)
    _rgba(ctx, SHADOW, 0.30)
    ctx.rectangle(x0 - 4, 0.0, (x1 - x0) + 12, 3.0)
    ctx.fill()
    # mặt trước tường
    _poly(ctx, [(x0, 0), (x1, 0), (x1, yt), (x0, yt)], face, lw=2.0)
    # mép trái đón sáng (ánh sáng từ trên-trái)
    _poly(ctx, [(x0 + 1.5, yt), (x0 + 6, yt), (x0 + 6, 0), (x0 + 1.5, 0)],
          shade(face, 1.2), outline=False)
    # mép phải nằm trong bóng
    _poly(ctx, [(x1 - 26, 0), (x1, 0), (x1, yt), (x1 - 26, yt)], shade(face, 0.62), outline=False)
    # mặt đỉnh tường sáng, nơi móc đặt lên
    _seg(ctx, (x0, yt + 1.5), (x1, yt + 1.5), 3.0, shade(face, 1.18), outline=False)
    _seg(ctx, (x0, yt + 3.5), (x1, yt + 3.5), 2.0, shade(face, 0.6), outline=False)
    # mạch gạch so le
    row = 0
    y = yt + 16.0
    while y < -2.0:
        _seg(ctx, (x0, y), (x1, y), 1.3, shade(face, 0.72), outline=False)
        off = 0 if row % 2 == 0 else 20
        x = x0 + off
        while x < x1:
            if x > x0 + 1:
                _seg(ctx, (x, y), (x, y + 16.0), 1.3, shade(face, 0.72), outline=False)
            x += 40
        y += 16.0
        row += 1
    # lỉ châu mai trên đỉnh thành
    mx = x0 + 6.0
    while mx + MERLON_W <= x1 - 4.0:
        _poly(ctx, [(mx, yt - 1.0), (mx + MERLON_W, yt - 1.0),
                    (mx + MERLON_W, yt - MERLON_H), (mx, yt - MERLON_H)], face, lw=1.6)
        _seg(ctx, (mx + 1.5, yt - MERLON_H + 1.5), (mx + MERLON_W - 1.5, yt - MERLON_H + 1.5),
             1.4, shade(face, 1.2), outline=False)
        _seg(ctx, (mx + MERLON_W - 2.0, yt - 2.0), (mx + MERLON_W - 2.0, yt - MERLON_H + 2.0),
             1.2, shade(face, 0.6), outline=False)
        mx += MERLON_W + 8.0
    # bóng tường đổ xuống đất về bên phải (gradient mềm)
    ctx.save()
    g = cairo.LinearGradient(x1, 0, x1 + 90, 0)
    g.add_color_stop_rgba(0.0, SHADOW[0], SHADOW[1], SHADOW[2], 0.42)
    g.add_color_stop_rgba(1.0, SHADOW[0], SHADOW[1], SHADOW[2], 0.0)
    ctx.set_source(g)
    ctx.move_to(x1, 0.5); ctx.line_to(x1 + 90, 0.5); ctx.line_to(x1 + 90, 6.0); ctx.line_to(x1, 6.0)
    ctx.close_path(); ctx.fill()
    ctx.restore()


# ---------------------------------------------------------------- bóng đổ trên đất
def _ground_shadow(ctx, D):
    d0 = D[0]
    ctx.save()
    _rgba(ctx, SHADOW, 0.22)
    ctx.move_to(-4, 1); ctx.line_to(W + 4, 1)
    ctx.line_to(W + d0 * 0.55 + 34, 6.5); ctx.line_to(d0 * 0.55 + 14, 6.5)
    ctx.close_path(); ctx.fill()
    _rgba(ctx, SHADOW, 0.34)
    ctx.move_to(-4, 1); ctx.line_to(W + 4, 1)
    ctx.line_to(W + 22, 3.5); ctx.line_to(-2, 3.5)
    ctx.close_path(); ctx.fill()
    ctx.translate(W / 2 + 4, 1.5)
    ctx.scale(W / 2 + 22, 5.5)
    ctx.arc(0, 0, 1, 0, TAU)
    _rgba(ctx, SHADOW, 0.50)
    ctx.fill()
    ctx.restore()


# ---------------------------------------------------------------- thanh ngang
def _rungs(ctx, D, state):
    for i in range(N_RUNG):
        if state == "broken" and i == BROKEN_RUNG:
            continue
        u = (i + 1) / (N_RUNG + 1)
        a = (u * D[0], u * D[1])
        b = (W + u * D[0], u * D[1])
        _seg(ctx, (a[0] + 1.5, a[1] + 3.0), (b[0] + 1.5, b[1] + 3.0), 4.5, shade(WOOD_LT, 0.45), outline=False)
        _seg(ctx, a, b, 5.5, WOOD_LT)
        _seg(ctx, (a[0] - 1.0, a[1] - 1.2), (b[0] - 1.0, b[1] - 1.2), 1.6, shade(WOOD_LT, 1.18), outline=False)
        _seg(ctx, (a[0] + 0.5, a[1] + 2.2), (b[0] + 0.5, b[1] + 2.2), 1.0, shade(WOOD_LT, 0.6), outline=False)


def _lashings(ctx, D, state):
    for i in range(N_RUNG):
        if state == "broken" and i == BROKEN_RUNG:
            continue
        u = (i + 1) / (N_RUNG + 1)
        for side in (0.0, W):
            x, y = side + u * D[0], u * D[1]
            _circle(ctx, x, y, 3.4, ROPE, lw=1.0)
            _seg(ctx, (x - 2.8, y - 1.8), (x + 2.8, y + 1.8), 1.1, shade(ROPE, 0.6), outline=False)
            _circle(ctx, x - 0.9, y - 1.0, 1.1, shade(ROPE, 1.2), outline=False)


# ---------------------------------------------------------------- thành thang
def _rail_body(ctx, a, b, dark=False):
    base = shade(WOOD, 0.72 if dark else 0.86)
    _seg(ctx, (a[0] + 2.4, a[1] + 1.2), (b[0] + 2.4, b[1] + 1.2), 7.0, shade(WOOD, 0.42), outline=False)
    _seg(ctx, a, b, 7.5, base)
    _seg(ctx, (a[0] - 1.6, a[1] - 1.4), (b[0] - 1.6, b[1] - 1.4), 2.6, WOOD_LT, outline=False)
    for t in (0.3, 0.6):
        p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        _seg(ctx, (p[0] - 3.0, p[1] - 0.5), (p[0] + 3.5, p[1] + 1.0), 0.9, shade(WOOD, 0.55), outline=False)


def _rails(ctx, D, state):
    d0, d1 = D
    _rail_body(ctx, (0.0, 0.0), (d0, d1))
    if state == "broken":
        f = BROKEN_U
        P = (W + d0 * f, d1 * f)
        _rail_body(ctx, (W, 0.0), P, dark=True)
        px, py = P
        _poly(ctx, [(px - 5, py), (px + 3, py - 7), (px + 1, py + 1), (px + 6, py + 3), (px - 3, py + 6)],
              shade(WOOD, 0.85), lw=1.2)
        rx, ry = d0 * (1.0 - f), d1 * (1.0 - f)
        ctx.save()
        ctx.translate(px + 10, py + 6)
        ctx.rotate(0.5)
        _rail_body(ctx, (0.0, 0.0), (rx, ry), dark=True)
        ctx.restore()
    else:
        _rail_body(ctx, (W, 0.0), (W + d0, d1))


def _cap_and_hooks(ctx, D, state):
    d0, d1 = D
    tA = (d0, d1)
    tB = (W + d0, d1)
    _seg(ctx, tA, tB, 8, WOOD_DK)
    _seg(ctx, (tA[0] + 1, tA[1] - 2), (tB[0] - 1, tB[1] - 2), 1.4, shade(WOOD_LT, 0.9), outline=False)
    ln = math.hypot(d0, d1)
    e = (d0 / ln, d1 / ln)
    for side in (0.0, W):
        if state == "broken" and side == W:
            continue
        T = (side + d0, d1)
        _circle(ctx, T[0] + 14, T[1] + 6, 4.5, SHADOW, outline=False)
        p1 = (T[0] + e[0] * 14, T[1] + e[1] * 14)
        p2 = (p1[0] + 17, p1[1] - 8)
        p3 = (p2[0] + 4, p2[1] + 12)
        _seg(ctx, T, p1, 5.5, IRON)
        _seg(ctx, p1, p2, 5.5, IRON)
        _seg(ctx, p2, p3, 5.5, IRON)
        _circle(ctx, p3[0] - 1.5, p3[1] + 1.0, 3.6, IRON, lw=1.4)
        _seg(ctx, (p1[0], p1[1] - 1.8), (p2[0], p2[1] - 1.8), 1.4, shade(IRON, 1.9), outline=False)


def _feet(ctx):
    for fx in (0.0, W):
        _poly(ctx, [(fx - 9, 3), (fx + 9, 3), (fx + 7, -4), (fx - 7, -4)], (0.22, 0.15, 0.09), lw=1.2)
        _seg(ctx, (fx - 6, 2), (fx + 6, 2), 1.0, (0.40, 0.30, 0.20), outline=False)


# ---------------------------------------------------------------- lửa và tàn lửa
def _flames(ctx, D, ph):
    for k, u in enumerate((0.25, 0.5, 0.75)):
        for side in (0.0, W):
            x = side + u * D[0]
            y = u * D[1]
            for j in range(3):
                fl = math.sin(TAU * ph * 3 + k * 1.7 + j * 2.1 + side * 0.05)
                r = max(1.5, 6.5 - j * 1.8 + 1.2 * fl)
                col = mix((1.0, 0.85, 0.25), (0.92, 0.28, 0.05), j / 2.0)
                _circle(ctx, x + (j - 1) * 2.5, y - 6 - j * 5 - 2 * fl, r, col, outline=False)
    for i in range(5):
        t = (ph + i / 5.0) % 1.0
        x = W * 0.5 + 40 * math.sin(i * 2.3) + 10 * math.sin(TAU * t)
        y = -40 - 220 * t * (0.5 + 0.5 * (i % 2))
        _circle(ctx, x, y, 1.8 * (1.0 - t) + 0.6, (1.0, 0.7, 0.2), outline=False)


# ---------------------------------------------------------------- cờ nhà Trần (chữ Hán)
def _flag_text(kit):
    txt = kit.get("chu_tren_co") or HAN_FLAG_TEXT
    # chữ Latin không hợp thời kỳ: thay bằng chữ Hán 陳
    if txt.isascii():
        txt = HAN_FLAG_TEXT
    return txt


def _flag(ctx, D, kit, ph, state):
    mc = hex2rgb(kit.get("mau_co", "#B71C1C"))
    gold = hex2rgb(kit.get("mau_vien", "#FFC107"))
    txt = _flag_text(kit)
    mx, my = W / 2 + D[0], D[1]
    top = (mx, my - 58)
    _seg(ctx, (mx, my - 4), top, 3.4, WOOD_DK)
    ctx.save()
    ctx.translate(top[0], top[1])
    ctx.scale(1.18, 1.18)
    if state == "broken":
        ctx.rotate(0.55)
        w = 1.5 * math.sin(TAU * ph)
    else:
        w = 6.0 * math.sin(TAU * ph)
    pts = [(0, 0), (48, w * 0.6), (44, 14 + w), (48, 28 - w * 0.6), (0, 28)]
    _poly(ctx, pts, mc, lw=1.6)
    _seg(ctx, (2, 2), (44, 2 + w * 0.5), 1.6, shade(mc, 1.3), outline=False)
    _seg(ctx, (2, 26), (44, 26 - w * 0.4), 1.4, shade(mc, 0.6), outline=False)
    ctx.select_font_face("Noto Serif CJK SC", 0, 1)
    ctx.set_font_size(22 if len(txt) <= 1 else 16)
    ext = ctx.text_extents(txt)
    cx = 24 - ext.x_advance / 2
    ctx.set_line_width(2.0)
    ctx.move_to(cx + 0.8, 19 + w * 0.3 + 0.8)
    _rgba(ctx, OUTLINE, 0.55)
    ctx.show_text(txt)
    ctx.move_to(cx, 19 + w * 0.3)
    _rgba(ctx, gold, 1.0)
    ctx.show_text(txt)
    ctx.restore()


# ---------------------------------------------------------------- hàm chính
def draw(ctx, kit, anim="idle", ph=0.0, state="normal", wall=True):
    ph = ph % 1.0
    theta = _angle(anim, ph)
    D = _geom(theta)
    ctx.save()
    _ground_shadow(ctx, D)
    if wall:
        _wall(ctx, D)
    _rungs(ctx, D, state)
    _rails(ctx, D, state)
    _lashings(ctx, D, state)
    _cap_and_hooks(ctx, D, state)
    _feet(ctx)
    if state == "burning":
        _flames(ctx, D, ph)
    _flag(ctx, D, kit, ph, state)
    ctx.restore()
