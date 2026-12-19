# -*- coding: utf-8 -*-
"""V44 - Cầu phao (đạo cụ công trình) vẽ bằng cairo, phong cách cắt giấy 2D.
Gốc (0,0) = tâm cầu, ngang mặt nước. 100 đơn vị = 1,8 m; cầu dài 900 đơn vị (~16,2 m).
Bối cảnh: cầu phao thời Tống (1077, bắc qua sông Như Nguyệt) và thời Thanh (1789).
state: normal | burning (một đoạn đang cháy) | broken (đứt, nửa phải trôi lệch).
Ánh sáng: một nguồn duy nhất từ phía trên bên trái; mặt phải và mặt dưới tối hơn; bóng đổ lệch sang phải.
Không đọc file, không mạng, không random toàn cục."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix, OUTLINE

TAU = math.tau

META = {"id": "V44", "ten": "Cầu phao", "length_m": 16.2, "kind": "prop"}

L = 900.0
HALF = L / 2.0
N = 8
PW = 92.0
GAP = (L - N * PW) / (N - 1)

WOOD_L = (0.78, 0.60, 0.36)
WOOD_D = (0.50, 0.34, 0.20)
WOOD_S = shade(WOOD_D, 0.7)          # mặt khuất sáng
ROPE = (0.86, 0.78, 0.58)
WATER = (0.22, 0.42, 0.50)
WATER_L = (0.58, 0.76, 0.80)
EARTH = (0.46, 0.34, 0.22)
GRASS = (0.34, 0.50, 0.22)
STONE = (0.46, 0.45, 0.42)
SHADOW = (0.04, 0.09, 0.11)


def _centers():
    return [-HALF + PW / 2 + i * (PW + GAP) for i in range(N)]


def _alpha_poly(ctx, pts, rgb, a):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.fill()


# ---------------------------------------------------------------- nền
def _water(ctx, ph):
    _poly(ctx, [(-640, 0), (640, 0), (640, 110), (-640, 110)], WATER, outline=False)
    _poly(ctx, [(-640, 0), (640, 0), (640, 6), (-640, 6)], mix(WATER, WATER_L, 0.35), outline=False)
    # phản chiếu ánh sáng trên mặt nước: sáng hơn gần vùng sáng bên trái
    for i in range(18):
        x = -600 + i * 70 + 10 * math.sin(i * 2.7) + 16 * math.sin(TAU * ph + i * 1.3)
        y = 18 + (i * 37) % 80
        w = 24 + (i % 3) * 10
        _seg(ctx, (x - w / 2, y), (x + w / 2, y), 2.2, WATER_L, outline=False)


def _bank(ctx, s):
    """Bờ đất; s = -1 bờ trái, +1 bờ phải. Mặt đất hướng sáng trái-trên."""
    e = s * (HALF + 20)
    f = s * 640.0
    _poly(ctx, [(f, -40), (e, -40), (e - s * 12, -6), (e - s * 4, 40), (f, 100)], EARTH)
    # mặt đứng phía trước tối hơn, mặt cạnh nước càng tối
    _poly(ctx, [(f, -6), (e - s * 12, -6), (e - s * 4, 40), (f, 100)], shade(EARTH, 0.78), outline=False)
    _poly(ctx, [(f, -40), (e, -40), (e, -32), (f, -32)], GRASS, lw=2)
    for k in range(4):
        x = e + s * (30 + k * 38)
        _circle(ctx, x, 46 + (k % 2) * 10, 5 + (k % 3), STONE, lw=1.5)


def _anchors(ctx, cents):
    """Cọc neo trên bờ và dây nối xuống phao đầu."""
    for cx in (cents[0], cents[-1]):
        pass
    for cx in cents:
        _seg(ctx, (cx, 6), (cx + 30, 70), 3.5, ROPE, lw=None) if False else None
        _seg(ctx, (cx, 10), (cx + 30, 70), 3, ROPE)
        _circle(ctx, cx + 30, 74, 7, STONE, lw=1.5)


def _shadow(ctx, cents):
    """Bóng đổ mềm lên nước, lệch sang phải theo nguồn sáng trái."""
    _alpha_poly(ctx, [(-HALF + 40, 2), (HALF + 44, 2), (HALF + 52, 22), (-HALF + 48, 26)], SHADOW, 0.30)
    for cx in cents:
        # bóng từng phao, lệch sang phải
        _alpha_poly(ctx, [(cx - PW / 2 + 10, 14), (cx + PW / 2 + 14, 14),
                          (cx + PW / 2 + 22, 30), (cx - PW / 2 + 18, 30)], SHADOW, 0.35)


# ---------------------------------------------------------------- cầu
def _pontoon(ctx, cx):
    hw = PW / 2
    x0, x1 = cx - hw, cx + hw
    hull = [(x0, -22), (x1, -22), (x1 - 8, 6), (x1 - 22, 16), (x0 + 22, 16), (x0 + 8, 6)]
    _poly(ctx, hull, WOOD_D, lw=2.5)
    # mặt đối diện ánh sáng (phải) tối hơn
    _poly(ctx, [(x1 - 26, -22), (x1, -22), (x1 - 8, 6), (x1 - 22, 16)], WOOD_S, outline=False)
    # mảng sáng bên trái
    _poly(ctx, [(x0, -22), (x0 + 26, -22), (x0 + 18, 10), (x0 + 8, 6)],
          mix(WOOD_D, WOOD_L, 0.55), outline=False)
    for y in (-16, -8):
        _seg(ctx, (x0 + 10, y), (x1 - 10, y), 1.5, shade(WOOD_D, 0.6), outline=False)
    # phần chìm dưới nước: pha xanh
    _poly(ctx, [(x0 + 8, 6), (x1 - 8, 6), (x1 - 22, 16), (x0 + 22, 16)],
          mix(WATER, WOOD_D, 0.45), outline=False)
    # dầm ngang đỡ mặt cầu, có bóng dưới mặt cầu
    _poly(ctx, [(x0 - 6, -26), (x1 + 6, -26), (x1 + 6, -19), (x0 - 6, -19)], WOOD_D, lw=2)


def _deck(ctx, x0, x1):
    # mặt đứng (hướng khán giả, hơi tối) rồi mặt trên sáng nhất
    _poly(ctx, [(x0, -32), (x1, -32), (x1, -24), (x0, -24)], shade(WOOD_L, 0.62))
    _poly(ctx, [(x0, -40), (x1, -40), (x1, -32), (x0, -32)], WOOD_L, lw=2)
    # bóng dải tối dưới mép mặt trên (đổ xuống mặt đứng)
    _seg(ctx, (x0, -31), (x1, -31), 2, shade(WOOD_D, 0.8), outline=False)
    x = x0 + 14
    while x < x1:
        _seg(ctx, (x, -40), (x, -32), 1.8, WOOD_D, outline=False)
        x += 22
    _seg(ctx, (x0, -36), (x1, -36), 1.2, shade(WOOD_L, 0.88), outline=False)


def _rails(ctx, x0, x1):
    x = x0 + 12
    while x <= x1 - 8:
        _seg(ctx, (x, -40), (x, -84), 5, WOOD_D)
        x += 110
    _seg(ctx, (x0, -82), (x1, -82), 4, ROPE)
    _seg(ctx, (x0, -62), (x1, -62), 4, ROPE)


def _section(ctx, cents, x0, x1, ph, idx0):
    bob = 1.6 * math.sin(TAU * ph + 0.7 * idx0)
    ctx.save()
    ctx.translate(0, bob)
    for cx in cents:
        _pontoon(ctx, cx)
    _deck(ctx, x0, x1)
    _rails(ctx, x0, x1)
    ctx.restore()


def _flag(ctx, x, ph, co, vien):
    top = -198
    _seg(ctx, (x, -40), (x, top + 2), 5, WOOD_D)
    w = 5 * math.sin(TAU * ph + x * 0.01)
    pts = [(x, top), (x + 30, top + w), (x + 62, top - w),
           (x + 62, top + 34 - w), (x + 30, top + 34 + w), (x, top + 34)]
    # bóng cờ đổ xuống bên phải
    _alpha_poly(ctx, [(x + 8, top + 40), (x + 70, top + 40), (x + 70, top + 46), (x + 8, top + 46)], SHADOW, 0.25)
    _poly(ctx, pts, co)
    _seg(ctx, (x + 2, top + 28), (x + 58, top + 28 - w), 3.5, vien, outline=False)
    _circle(ctx, x, top, 3.5, vien, lw=1.2)


def _fire(ctx, x0, x1, ph):
    cx = (x0 + x1) / 2
    # quầng sáng tỏa dần từ đám lửa, không vòng tròn đều
    g = cairo.RadialGradient(cx, -40, 10, cx, -40, 260)
    g.add_color_stop_rgba(0.0, 1.0, 0.6, 0.2, 0.34)
    g.add_color_stop_rgba(1.0, 1.0, 0.6, 0.2, 0.0)
    ctx.set_source(g)
    ctx.rectangle(cx - 260, -300, 520, 300)
    ctx.fill()
    _poly(ctx, [(x0, -40), (x1, -40), (x1, -32), (x0, -32)], (0.14, 0.09, 0.06), outline=False)
    n = 7
    for i in range(n):
        fx = x0 + (x1 - x0) * (i + 0.5) / n
        h = 36 + 26 * abs(math.sin(TAU * ph * 2 + i * 1.7))
        col = mix((1.0, 0.85, 0.25), (0.9, 0.25, 0.05), i / n)
        _poly(ctx, [(fx - 12, -40), (fx + 1, -40 - h), (fx + 12, -40)], col, lw=1.5)
        _poly(ctx, [(fx - 5, -40), (fx + 1, -40 - h * 0.55), (fx + 6, -40)],
              (1.0, 0.92, 0.5), outline=False)
        t = (ph + i * 0.13) % 1.0
        _circle(ctx, fx + 10 * math.sin(i + TAU * ph), -90 - 40 * t, 10 + 8 * t,
                (0.50, 0.49, 0.47), outline=False)


def _loose(ctx, x, y, a):
    """Ván trôi nổi trên nước, có bóng dưới mặt nước."""
    _alpha_poly(ctx, [(x - 30, y + 6), (x + 38, y + 6), (x + 42, y + 10), (x - 26, y + 10)], SHADOW, 0.3)
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(a)
    _poly(ctx, [(-34, -5), (34, -5), (34, 5), (-34, 5)], WOOD_L, lw=2)
    _poly(ctx, [(-34, 1), (34, 1), (34, 5), (-34, 5)], WOOD_S, outline=False)
    ctx.restore()


# ---------------------------------------------------------------- vẽ chính
def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    kit = kit or {}
    co = hex2rgb(kit.get("mau_co", "#B71C1C"))
    vien = hex2rgb(kit.get("mau_vien", "#FFC107"))
    ph = ph % 1.0
    cents = _centers()
    broken = state == "broken"
    burning = state == "burning"

    ctx.save()
    _water(ctx, ph)
    _bank(ctx, -1)
    _bank(ctx, 1)
    _shadow(ctx, cents)
    _anchors(ctx, cents)

    if broken:
        gx = (cents[3] + cents[4]) / 2
        _section(ctx, cents[:4], -HALF, gx - 10, ph, 0)
        pv = gx + 10
        ctx.save()
        ctx.translate(pv, 0)
        ctx.rotate(0.06)
        ctx.translate(-pv, 0)
        _section(ctx, cents[4:], pv, HALF, ph, 4)
        ctx.restore()
        for k, (dx, dy, a) in enumerate(((70, 34, 0.25), (150, 48, -0.2), (260, 40, 0.1))):
            _loose(ctx, gx + dx + 4 * math.sin(TAU * ph + k),
                   dy + 3 * math.sin(TAU * ph + k * 1.5), a)
        _flag(ctx, -HALF + 12, ph, co, vien)
    else:
        _section(ctx, cents, -HALF, HALF, ph, 0)
        _flag(ctx, -HALF + 12, ph, co, vien)
        _flag(ctx, HALF - 12, ph + 0.3, co, vien)
        if burning:
            _fire(ctx, -HALF + 150, -HALF + 320, ph)

    ctx.restore()
