# -*- coding: utf-8 -*-
"""V44 - Cầu phao (đạo cụ công trình) vẽ bằng cairo, phong cách cắt giấy 2D.
Gốc (0,0) = tâm cầu, ngang mặt nước. 100 đơn vị = 1,8 m; cầu dài 900 đơn vị (~16,2 m).
Bối cảnh: cầu phao thời Tống (1077, bắc qua sông Như Nguyệt) và thời Thanh (1789).
state: normal (bắc nguyên vẹn) | burning (một đoạn đang cháy) | broken (đứt, nửa phải trôi lệch).
Ánh sáng: một nguồn từ phía trên bên trái. Không đọc file, không mạng, không random toàn cục."""
import math
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix, OUTLINE

TAU = math.tau

META = {"id": "V44", "ten": "Cầu phao", "length_m": 16.2, "kind": "prop"}

L = 900.0                       # chiều dài mặt cầu (đơn vị)
HALF = L / 2.0
N = 8                           # số phao
PW = 92.0                       # bề rộng một phao
GAP = (L - N * PW) / (N - 1)    # khoảng cách giữa các phao

WOOD_L = (0.78, 0.60, 0.36)
WOOD_D = (0.50, 0.34, 0.20)
ROPE = (0.82, 0.74, 0.55)
WATER = (0.22, 0.42, 0.50)
WATER_L = (0.58, 0.76, 0.80)
EARTH = (0.46, 0.34, 0.22)
GRASS = (0.34, 0.50, 0.22)
STONE = (0.46, 0.45, 0.42)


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
    # dải sáng mặt nước (ánh nắng phản chiếu)
    _poly(ctx, [(-640, 0), (640, 0), (640, 6), (-640, 6)], mix(WATER, WATER_L, 0.35), outline=False)
    for i in range(18):
        x = -600 + i * 70 + 10 * math.sin(i * 2.7) + 16 * math.sin(TAU * ph + i * 1.3)
        y = 18 + (i * 37) % 80
        w = 24 + (i % 3) * 10
        _seg(ctx, (x - w / 2, y), (x + w / 2, y), 1.6, WATER_L, outline=False)


def _bank(ctx, s):
    """Bờ đất; s = -1 bờ trái, +1 bờ phải."""
    e = s * (HALF + 20)
    f = s * 640.0
    _poly(ctx, [(f, -40), (e, -40), (e - s * 12, -6), (e - s * 4, 40), (f, 100)], EARTH)
    _poly(ctx, [(f, -40), (e, -40), (e, -32), (f, -32)], GRASS, lw=1.5)
    for k in range(4):                       # sỏi bờ
        x = e + s * (30 + k * 38)
        _circle(ctx, x, 46 + (k % 2) * 10, 4 + (k % 3), STONE, lw=1.2)


def _anchors(ctx, cents):
    for cx in cents:
        _seg(ctx, (cx, 14), (cx + 26, 70), 3, ROPE, outline=False)
        _circle(ctx, cx + 30, 76, 7, STONE, lw=1.5)


def _shadow(ctx):
    """Bóng đổ của mặt cầu lên nước, lệch về phía phải (nguồn sáng bên trái)."""
    _alpha_poly(ctx, [(-HALF + 26, 2), (HALF + 34, 2), (HALF + 34, 26), (-HALF + 26, 26)],
                (0.05, 0.10, 0.12), 0.38)


# ---------------------------------------------------------------- cầu
def _pontoon(ctx, cx):
    hw = PW / 2
    x0, x1 = cx - hw, cx + hw
    hull = [(x0, -22), (x1, -22), (x1 - 8, 6), (x1 - 22, 16), (x0 + 22, 16), (x0 + 8, 6)]
    _poly(ctx, hull, WOOD_D)
    # mảng sáng bên trái (nguồn sáng trái)
    _poly(ctx, [(x0, -22), (x0 + 26, -22), (x0 + 18, 10), (x0 + 8, 6)],
          mix(WOOD_D, WOOD_L, 0.55), outline=False)
    # đường ván thân phao
    for y in (-16, -8):
        _seg(ctx, (x0 + 10, y), (x1 - 10, y), 1, shade(WOOD_D, 0.6), outline=False)
    # phần chìm dưới mặt nước
    _poly(ctx, [(x0 + 8, 6), (x1 - 8, 6), (x1 - 22, 16), (x0 + 22, 16)],
          mix(WATER, WOOD_D, 0.45), outline=False)
    # dầm ngang đỡ mặt cầu
    _poly(ctx, [(x0 - 6, -26), (x1 + 6, -26), (x1 + 6, -19), (x0 - 6, -19)], WOOD_D)


def _deck(ctx, x0, x1):
    # mặt đứng (sáng ít) rồi mặt trên (sáng hơn), ván đặt ngang
    _poly(ctx, [(x0, -32), (x1, -32), (x1, -24), (x0, -24)], shade(WOOD_L, 0.7))
    _poly(ctx, [(x0, -40), (x1, -40), (x1, -32), (x0, -32)], WOOD_L)
    x = x0 + 14
    while x < x1:
        _seg(ctx, (x, -40), (x, -32), 1.2, WOOD_D, outline=False)
        x += 22
    _seg(ctx, (x0, -36), (x1, -36), 1, shade(WOOD_L, 0.88), outline=False)


def _rails(ctx, x0, x1):
    x = x0 + 12
    while x <= x1 - 8:
        _seg(ctx, (x, -40), (x, -84), 4, WOOD_D)
        x += 110
    _seg(ctx, (x0, -82), (x1, -82), 3, ROPE, outline=False)
    _seg(ctx, (x0, -62), (x1, -62), 3, ROPE, outline=False)


def _section(ctx, cents, x0, x1, ph, idx0):
    """Một đoạn cầu liên tục: phao + mặt cầu + lan can, dập dềnh theo sóng."""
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
    _seg(ctx, (x, -40), (x, top + 2), 4, WOOD_D)
    w = 5 * math.sin(TAU * ph + x * 0.01)
    pts = [(x, top), (x + 30, top + w), (x + 62, top - w),
           (x + 62, top + 34 - w), (x + 30, top + 34 + w), (x, top + 34)]
    _poly(ctx, pts, co)
    _seg(ctx, (x + 2, top + 28), (x + 58, top + 28 - w), 3, vien, outline=False)
    _circle(ctx, x, top, 3, vien, lw=1)


def _fire(ctx, x0, x1, ph):
    cx = (x0 + x1) / 2
    # ánh lửa hắt lên mặt nước và ván (ánh sáng ấm, nền trong suốt)
    ctx.set_source_rgba(1.0, 0.6, 0.2, 0.16)
    ctx.arc(cx, -30, 220, 0, TAU)
    ctx.fill()
    # ván cháy: lớp than sẫm phủ mặt trên
    _poly(ctx, [(x0, -40), (x1, -40), (x1, -32), (x0, -32)], (0.14, 0.09, 0.06), outline=False)
    n = 7
    for i in range(n):
        fx = x0 + (x1 - x0) * (i + 0.5) / n
        h = 36 + 26 * abs(math.sin(TAU * ph * 2 + i * 1.7))
        col = mix((1.0, 0.85, 0.25), (0.9, 0.25, 0.05), i / n)
        _poly(ctx, [(fx - 12, -40), (fx + 1, -40 - h), (fx + 12, -40)], col, lw=1.2)
        _poly(ctx, [(fx - 5, -40), (fx + 1, -40 - h * 0.55), (fx + 6, -40)],
              (1.0, 0.92, 0.5), outline=False)
        t = (ph + i * 0.13) % 1.0
        _circle(ctx, fx + 10 * math.sin(i + TAU * ph), -90 - 40 * t, 10 + 8 * t,
                (0.50, 0.49, 0.47), outline=False)


def _loose(ctx, x, y, a):
    """Ván trôi nổi trên nước."""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(a)
    _poly(ctx, [(-34, -5), (34, -5), (34, 5), (-34, 5)], WOOD_L)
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
    _anchors(ctx, cents)
    _shadow(ctx)

    if broken:
        # đứt giữa phao 3 và 4: nửa trái đứng yên, nửa phải nghiêng và trôi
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
