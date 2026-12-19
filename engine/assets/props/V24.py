# -*- coding: utf-8 -*-
"""V24 - Mộc ghép bọc rơm ướt (Tây Sơn, Ngọc Hồi 1789).

Đạo cụ cắt giấy 2D bằng cairo. Gốc tọa độ = điểm chạm đất, hướng sang phải.
100 đơn vị = 1,8 m. Mộc cao khoảng 84 đơn vị (~1,5 m), rộng 34 đơn vị.
Ánh sáng: nguồn chính ở trên-trái; mặt phải và đáy tối; bóng đổ dài về phải.
Rơm ướt: màu sẫm hơn, sheen và giọt nước nhỏ giọt. Không chữ Latin, không máu.
"""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "V24", "ten": "Mộc ghép bọc rơm ướt", "length_m": 1.5, "kind": "prop"}

TOP, BOT = -98.0, -14.0
X0, X1 = -17.0, 17.0
WOOD = (0.42, 0.28, 0.16)
WOOD_DK = (0.24, 0.15, 0.08)
WOOD_LT = (0.60, 0.44, 0.28)
STRAW = (0.76, 0.66, 0.40)
STRAW_WET = (0.50, 0.40, 0.20)
STRAW_DK = (0.36, 0.27, 0.12)
RATTAN = (0.68, 0.50, 0.26)
BAMBOO = (0.55, 0.56, 0.28)
SCORCH = (0.12, 0.08, 0.05)
WATER = (0.60, 0.78, 0.90)
RIM = (1.0, 0.97, 0.84)
SHADOW = (0.04, 0.03, 0.02)

HOLES = ((-7.0, -80.0, 0.3), (8.0, -62.0, 1.7), (-9.0, -44.0, 2.9), (4.0, -28.0, 4.1))
DRIP_X = (-12.0, -4.5, 3.5, 11.0)


# ---------------------------------------------------------------- tiện ích nội bộ
def _rgba(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _path(ctx, pts):
    ctx.new_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _fill(ctx, pts, rgb, a=1.0):
    _path(ctx, pts)
    _rgba(ctx, rgb, a)
    ctx.fill()


def _grad_fill(ctx, pts, stops, p0, p1):
    """Tô đa giác bằng gradient tuyến tính; stops = [(t, rgb, alpha)]."""
    g = cairo.LinearGradient(p0[0], p0[1], p1[0], p1[1])
    for t, rgb, a in stops:
        g.add_color_stop_rgba(t, rgb[0], rgb[1], rgb[2], a)
    _path(ctx, pts)
    ctx.set_source(g)
    ctx.fill()


def _ell(ctx, cx, cy, rx, ry, rgb, a=1.0):
    ctx.new_path()
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, math.tau)
    ctx.restore()
    _rgba(ctx, rgb, a)
    ctx.fill()


def _line(ctx, p, q, w, rgb, a=1.0):
    ctx.set_line_cap(1)
    ctx.set_line_width(w)
    _rgba(ctx, rgb, a)
    ctx.move_to(*p)
    ctx.line_to(*q)
    ctx.stroke()


def _outline_pts(broken):
    if broken:  # góc trên phải vỡ, răng cưa
        return [(X0, TOP), (4, TOP), (2, -88), (6, -84), (X1, -86), (X1, BOT), (X0, BOT)]
    return [(X0, TOP), (X1, TOP), (X1, BOT), (X0, BOT)]


def _tilt(anim, ph):
    s = math.sin(math.tau * ph)
    if anim in ("carry", "walk", "run"):
        return 1.2 * s
    if anim in ("advance", "attack"):
        return 2.5 + 1.5 * s
    return 0.0


# ---------------------------------------------------------------- nền: bóng, vũng nước
def _ground(ctx):
    # bóng đổ dài về phải (nguồn sáng trên-trái): đậm ở chân, mờ dần ra xa
    _grad_fill(ctx, [(X0 - 1, 0.2), (X1 - 4, -0.4), (X1 + 58, 3.8), (X0 + 8, 3.4)],
               [(0.0, SHADOW, 0.55), (0.35, SHADOW, 0.34), (1.0, SHADOW, 0.0)],
               (X0, 0.0), (X1 + 58, 0.0))
    # bóng tiếp xúc đậm ngay dưới chân
    _ell(ctx, 0, 0.6, 24, 3.8, SHADOW, 0.42)
    _ell(ctx, 1, 0.3, 13, 2.0, SHADOW, 0.45)
    # vũng nước do rơm ướt rỉ ra, có viền ánh sáng
    _ell(ctx, 2, 1.6, 33, 4.6, (0.28, 0.36, 0.42), 0.38)
    _ell(ctx, 2, 1.0, 30, 3.4, WATER, 0.18)
    _ell(ctx, -7, 0.5, 9, 1.1, RIM, 0.35)


def _feet(ctx):
    # hai chân gỗ chống mộc; mặt phải sẫm, đáy có bóng tiếp xúc
    for x0, x1 in ((-15.0, -7.0), (7.0, 15.0)):
        _path(ctx, [(x0, BOT + 2), (x1, BOT + 2), (x1, -1.0), (x0, -1.0)])
        _rgba(ctx, WOOD_DK)
        ctx.fill_preserve()
        ctx.set_line_width(1.6)
        _rgba(ctx, OUTLINE)
        ctx.stroke()
        _fill(ctx, [(x1 - 3.0, BOT + 2), (x1, BOT + 2), (x1, -1.0), (x1 - 3.0, -1.0)], SHADOW, 0.55)
        _line(ctx, (x0 + 1.0, BOT + 3.5), (x0 + 1.0, -2.0), 0.8, WOOD_LT, 0.5)
    _path(ctx, [(-17.0, -3.0), (17.0, -3.0), (17.0, 0.0), (-17.0, 0.0)])
    _rgba(ctx, WOOD_DK)
    ctx.fill_preserve()
    ctx.set_line_width(1.2)
    _rgba(ctx, OUTLINE)
    ctx.stroke()
    _line(ctx, (-15.0, -2.2), (15.0, -2.2), 0.8, WOOD_LT, 0.6)


# ---------------------------------------------------------------- thanh tre khiêng
def _poles(ctx):
    for y in (-74.0, -30.0):
        # bóng thanh tre đổ xuống mộc (lệch phải-dưới)
        _line(ctx, (-30.0, y + 2.2), (30.0, y + 2.2), 2.0, SHADOW, 0.25)
        _seg(ctx, (-31.0, y), (31.0, y), 3.6, BAMBOO)
        _line(ctx, (-30.0, y - 1.1), (30.0, y - 1.1), 0.9, (0.84, 0.86, 0.60), 0.7)
        _line(ctx, (-30.0, y + 1.5), (30.0, y + 1.5), 0.9, (0.28, 0.30, 0.13), 0.55)
        for ex in (-31.0, 31.0):
            _circle(ctx, ex, y, 2.1, RATTAN, lw=1.2)
            _circle(ctx, ex - 0.6, y - 0.6, 0.7, RIM, outline=False)


# ---------------------------------------------------------------- thân mộc
def _body(ctx, kit, broken):
    vien = hex2rgb(kit.get("mau_vien", "#FFC107"))
    giap = hex2rgb(kit.get("mau_giap", "#5D4037"))
    pts = _outline_pts(broken)

    # cạnh dày bên phải: mặt tối đổ khối
    if not broken:
        _path(ctx, [(X1, TOP), (X1 + 6, TOP + 2.5), (X1 + 6, BOT + 2), (X1, BOT)])
        _grad_fill(ctx, [(X1, TOP), (X1 + 6, TOP + 2.5), (X1 + 6, BOT + 2), (X1, BOT)],
                   [(0.0, WOOD_DK, 1.0), (1.0, SHADOW, 1.0)], (X1, 0), (X1 + 6, 0))
        ctx.set_line_width(1.8)
        _rgba(ctx, OUTLINE)
        ctx.stroke()
        _line(ctx, (X1 + 1.5, TOP + 3), (X1 + 1.5, BOT), 0.8, (0.40, 0.28, 0.16), 0.5)

    # khung gỗ: sáng trên-trái, tối dưới-phải, pha sắc viền kit
    frame = mix(WOOD, vien, 0.26)
    _grad_fill(ctx, pts, [(0.0, mix(frame, (1, 1, 0.9), 0.24), 1.0),
                          (0.6, frame, 1.0), (1.0, shade(frame, 0.62), 1.0)],
               (X0, TOP), (X1, BOT))
    # mặt trên vát sáng (ánh sáng từ trên)
    if not broken:
        _grad_fill(ctx, [(X0, TOP), (X1, TOP), (X1, TOP + 3.0), (X0, TOP + 3.0)],
                   [(0.0, RIM, 0.45), (1.0, RIM, 0.0)], (0, TOP), (0, TOP + 3.0))
    _path(ctx, pts)
    ctx.set_line_width(2.2)
    _rgba(ctx, OUTLINE)
    ctx.stroke()
    if not broken:
        _line(ctx, (X0 + 1.0, TOP + 1.2), (X1 - 1.5, TOP + 1.2), 1.1, RIM, 0.65)
        _line(ctx, (X0 + 1.2, TOP + 1.0), (X0 + 1.2, BOT - 1.0), 1.0, RIM, 0.45)

    # đường ghép ván
    for k in range(1, 5):
        x = X0 + k * 6.8
        if broken and x > 4:
            continue
        _line(ctx, (x, TOP + 0.5), (x, TOP + 6.0), 1.0, WOOD_DK, 0.9)
        _line(ctx, (x, BOT - 6.0), (x, BOT - 0.5), 1.0, WOOD_DK, 0.9)

    # lớp rơm ướt phủ mặt trước, clip theo hình mộc
    ctx.save()
    _path(ctx, pts)
    ctx.clip()
    sx0, sx1, sy0, sy1 = X0 + 3, X1 - 3, TOP + 7, BOT - 6
    span_x, span_y = sx1 - sx0, sy1 - sy0
    _grad_fill(ctx, [(sx0, sy0), (sx1, sy0), (sx1, sy1), (sx0, sy1)],
               [(0.0, mix(STRAW, RIM, 0.25), 1.0), (0.5, STRAW, 1.0),
                (1.0, STRAW_WET, 1.0)], (sx0, sy0), (sx1, sy1))
    # mảng tối bên phải (đổ khối)
    _grad_fill(ctx, [(sx1 - 11, sy0), (sx1, sy0), (sx1, sy1), (sx1 - 11, sy1)],
               [(0.0, STRAW_WET, 0.0), (1.0, STRAW_DK, 0.6)], (sx1 - 11, 0), (sx1, 0))
    # dải sáng bên trái (nguồn sáng)
    _grad_fill(ctx, [(sx0, sy0), (sx0 + 7, sy0), (sx0 + 7, sy1), (sx0, sy1)],
               [(0.0, RIM, 0.0), (0.5, RIM, 0.22), (1.0, RIM, 0.0)], (sx0, 0), (sx0 + 7, 0))

    # sợi rơm chéo: nửa sáng, nửa tối, tất định
    for i in range(46):
        x = sx0 + (i * 7.7) % span_x
        y = sy0 + (i * 11.3) % span_y
        if i % 3 == 0:
            c, a = STRAW_DK, 0.7
        elif i % 3 == 1:
            c, a = RIM, 0.55
        else:
            c, a = STRAW_WET, 0.75
        _line(ctx, (x, y), (x + 2.0, y + 5.5), 1.0, c, a)

    # sheen ướt: vệt sáng chéo, điểm ánh nước
    for i in range(9):
        x = sx0 + 3 + (i * 9.1) % (span_x - 6)
        y = sy0 + 4 + (i * 17.3) % (span_y - 8)
        _line(ctx, (x, y), (x + 3.5, y + 4.0), 1.3, RIM, 0.6)
        _circle(ctx, x + 1.0, y + 1.0, 0.7, RIM, outline=False)

    # dây mây buộc ngang: bóng đổ lên rơm, sợi mây có khối
    for y in (-84.0, -52.0, -24.0):
        if broken and y < -80:
            continue
        _line(ctx, (X0, y + 2.4), (X1, y + 2.4), 3.0, SHADOW, 0.45)
        _line(ctx, (X0 - 0.5, y), (X1 + 0.5, y), 3.4, (0.36, 0.24, 0.12), 0.9)
        _line(ctx, (X0 - 0.5, y - 0.8), (X1 + 0.5, y - 0.8), 2.0, RATTAN, 0.98)
        _line(ctx, (X0, y - 1.6), (X1, y - 1.6), 0.7, RIM, 0.55)

    # đinh tán sắt
    for x, y in ((-14.5, -95.0), (14.5, -95.0), (-14.5, -17.0), (14.5, -17.0)):
        if broken and x > 0 and y < -80:
            continue
        _circle(ctx, x + 0.5, y + 0.6, 2.0, SHADOW, outline=False)
        _circle(ctx, x, y, 1.9, giap, lw=1.0)
        _circle(ctx, x - 0.6, y - 0.6, 0.6, RIM, outline=False)
    ctx.restore()

    _path(ctx, pts)
    ctx.set_line_width(2.2)
    _rgba(ctx, OUTLINE)
    ctx.stroke()


# ---------------------------------------------------------------- lỗ đạn
def _holes(ctx):
    for x, y, s in HOLES:
        for k in range(6):
            a = math.radians(k * 60 + s * 30)
            p0 = (x + math.cos(a) * 2.6, y + math.sin(a) * 2.6)
            p1 = (x + math.cos(a + 0.2) * 5.8, y + math.sin(a + 0.2) * 5.8)
            _line(ctx, p0, p1, 0.9, STRAW, 0.9)
        # vành lỗ: mép dưới-phải hứng sáng, mép trên-trái tối
        _circle(ctx, x + 0.5, y + 0.6, 2.6, RIM, outline=False)
        _circle(ctx, x, y, 2.2, (0.10, 0.07, 0.04), outline=False)
        _circle(ctx, x - 0.6, y - 0.6, 0.7, (0.30, 0.22, 0.14), outline=False)


def _scorch(ctx, ph):
    # rơm ướt chỉ cháy xém ở mép, lốm đốm
    for x, y, r in ((-9.0, -86.0, 5.0), (-3.0, -70.0, 4.0), (-12.0, -58.0, 3.5)):
        _ell(ctx, x, y, r, r * 0.8, SCORCH, 0.5)
        _ell(ctx, x, y, r * 0.5, r * 0.4, SHADOW, 0.5)


def _broken_straw(ctx):
    # vết nứt ván và rơm rủ từ chỗ vỡ
    _line(ctx, (-6.0, -62.0), (-2.0, -40.0), 1.4, WOOD_DK, 0.95)
    for i, (x, y) in enumerate(((2.0, -88.0), (6.0, -84.0), (10.0, -86.0))):
        L = 10 + 5 * (i % 2)
        mid = (x + 1.5, y + L * 0.5)
        end = (x + 3.5 + i, y + L)
        _line((x, y), mid, 2.8, STRAW_WET)
        _line(mid, end, 2.3, STRAW_DK)
        _line((x + 0.6, y), mid, 0.9, RIM, 0.45)


# ---------------------------------------------------------------- giọt nước, hơi nước
def _drips(ctx, ph):
    for i, x in enumerate(DRIP_X):
        f = (ph + i * 0.25) % 1.0
        y = BOT + 1.0 + f * 14.0
        r = 1.5 + 0.4 * f
        # giọt nước: thân xanh, viền sẫm, điểm sáng trên-trái
        _circle(ctx, x, y, r, WATER, lw=0.8)
        _circle(ctx, x - 0.5, y - 0.6, 0.55, RIM, outline=False)
        # vòng loang trên vũng nước khi giọt chạm mặt
        if f > 0.8:
            k = (f - 0.8) / 0.2
            _ell(ctx, x, 0.8, 1.5 + 3.5 * k, 0.9 + 0.6 * k, WATER, 0.45 * (1 - k))


def _smoke(ctx, ph):
    for i in range(4):
        f = (ph + i * 0.25) % 1.0
        x = -8.0 + i * 5.0 + 6.0 * f * math.sin(math.tau * (f + i * 0.2))
        y = TOP - 6.0 - f * 46.0
        r = 3.0 + 8.0 * f
        _ell(ctx, x, y, r, r * 0.9, (0.82, 0.82, 0.80), 0.55 * (1 - f * 0.6))


# ---------------------------------------------------------------- hàm vẽ chính
def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    if state not in ("normal", "burning", "broken"):
        state = "normal"
    broken = state == "broken"
    ctx.save()
    _ground(ctx)

    # mộc và chân xoay quanh điểm chạm đất để không tách rời
    ctx.save()
    ctx.rotate(math.radians(_tilt(anim, ph)))
    _feet(ctx)
    _poles(ctx)
    _body(ctx, kit, broken)
    ctx.save()
    _path(ctx, _outline_pts(broken))
    ctx.clip()
    _holes(ctx)
    if state == "burning":
        _scorch(ctx, ph)
    ctx.restore()
    if broken:
        _broken_straw(ctx)
    ctx.restore()

    _drips(ctx, ph)
    if state == "burning":
        _smoke(ctx, ph)
    ctx.restore()
