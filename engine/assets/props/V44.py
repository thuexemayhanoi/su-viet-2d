# -*- coding: utf-8 -*-
"""V44 - Cầu phao (pontoon), đạo cụ công trình, Tống 1077 / Thanh 1789.
Kiểu cắt giấy 2D bằng cairo. Gốc (0,0) = mặt nước ngang tâm cầu, hướng sang phải.
100 đơn vị = 1,8 m. Chiều dài cầu 960 đơn vị (~17 m), gồm 8 phao.
Nguồn sáng: mặt trời phía trên-trái, bóng đổ lệch sang phải-dưới.
anim: idle | build (ph 0->1: cầu được bắc từng phao) | break (ph 0->1: cầu đứt giữa).
state: normal | burning (cháy đoạn giữa) | broken (đứt, nửa phải chìm nghiêng)."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

TAU = math.tau
META = {"id": "V44", "ten": "Cầu phao", "length_m": 17.0, "kind": "prop"}

N = 8
L = 960.0
SP = L / N
PX = [-L / 2 + SP * (i + 0.5) for i in range(N)]
SDX, SDY = 18.0, 9.0
WOOD_DK = (0.28, 0.19, 0.11)
WOOD = (0.50, 0.35, 0.21)
WOOD_LT = (0.74, 0.56, 0.36)
ROPE = (0.86, 0.76, 0.50)
STONE = (0.45, 0.44, 0.42)
EARTH = (0.52, 0.41, 0.26)
EARTH_DK = (0.30, 0.23, 0.14)
RIM = (1.0, 0.95, 0.80)
WATER_X = 280.0


def _clamp(x):
    return 0.0 if x < 0 else (1.0 if x > 1 else x)


def _fill(ctx, pts, rgba):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgba(*rgba)
    ctx.fill()


def _gpoly(ctx, pts, c0, c1, y0, y1, lw=1.6, outline=True):
    """Đa giác tô gradient dọc (sáng trên, tối dưới) có viền nâu sẫm."""
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    pat = cairo.LinearGradient(0, y0, 0, y1)
    pat.add_color_stop_rgba(0, c0[0], c0[1], c0[2], 1.0)
    pat.add_color_stop_rgba(1, c1[0], c1[1], c1[2], 1.0)
    ctx.set_source(pat)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        ctx.set_source_rgb(*OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _rope(ctx, pts, w=2.5, rgb=ROPE):
    """Dây thừng: viền tối dày rồi nét sáng, đọc được ở cỡ nhỏ."""
    ctx.set_line_cap(1)
    ctx.move_to(*pts[0])
    ctx.curve_to(*pts[1], *pts[2], *pts[3])
    ctx.set_source_rgb(*OUTLINE)
    ctx.set_line_width(w + 2.2)
    ctx.stroke_preserve()
    ctx.set_source_rgb(*rgb)
    ctx.set_line_width(w)
    ctx.stroke()


# ---------------------------------------------------------------- bờ sông
def _banks(ctx, kit, state):
    lx, rx = -L / 2, L / 2
    for side in (-1, 1):
        if side < 0:
            pts = [(lx - 280, -24), (lx - 4, -24), (lx + 14, 0), (lx - 280, 0)]
            x_in = lx - 4
            x_out = lx - 280
        else:
            pts = [(rx + 280, -24), (rx + 4, -24), (rx - 14, 0), (rx + 280, 0)]
            x_in = rx + 4
            x_out = rx + 280
        _gpoly(ctx, pts, EARTH, EARTH_DK, -24, 0, lw=1.8)
        # mép trên đón sáng, mặt dốc về sông khuất bóng
        _seg(ctx, (x_out + 8, -23), (x_in, -23), 2.4, mix(EARTH, RIM, 0.55), outline=False)
        face = [(x_in, -24), (x_in + (-18 if side < 0 else 18), -24), (x_in + (-12 if side < 0 else 12), 0)]
        _poly(ctx, face, shade(EARTH, 0.45), outline=False)
        # sỏi nằm hẳn trong dải đất (không vượt ra ngoài)
        for k in range(5):
            sx = (x_out + 24 + k * 44) if side < 0 else (x_in + 24 + k * 44)
            if side > 0 and sx > x_out - 10:
                continue
            _circle(ctx, sx, -12 + (k % 2) * 6, 2.4, STONE, lw=1.0)
        # cọc neo đầu cầu
        px = (lx + 4) if side < 0 else (rx - 4)
        _seg(ctx, (px, -24), (px, -84), 13, WOOD_DK)
        _seg(ctx, (px + 2.5, -28), (px + 2.5, -80), 4, WOOD_LT, outline=False)
        _circle(ctx, px, -88, 7, WOOD, lw=1.6)
        _seg(ctx, (px - 4, -86), (px + 4, -86), 1.4, RIM, outline=False)
    if kit.get("mau_co") and state != "broken":
        pole = lx - 60
        _seg(ctx, (pole, -24), (pole, -156), 4, WOOD_DK)
        flag = hex2rgb(kit.get("mau_co", "#B71C1C"))
        trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
        _poly(ctx, [(pole, -156), (pole - 60, -148), (pole - 54, -122), (pole, -116)], flag, lw=1.6)
        _seg(ctx, (pole - 2, -152), (pole - 52, -145), 3, trim, outline=False)


# ---------------------------------------------------------------- phao
def _tf(ctx, i, bp, bk):
    """Áp dụng biến đổi cho phao i; trả về độ hiện (0..1) của phao."""
    p = _clamp((bp * (N + 2) - i) / 2.0)
    ctx.translate(-(1.0 - p) * 140.0, 0)
    if bk > 0 and i >= N // 2:
        ctx.translate(12 * bk, 40 * bk)
        ctx.translate(0, -20)
        ctx.rotate(math.radians(14 * bk))
        ctx.translate(0, 20)
    return p


def _hull(ctx, cx):
    x0, x1 = cx - 52, cx + 52
    _rope(ctx, [(cx - 14, 12), (cx - 30, 60), (cx - 40, 90), (cx - 44, 112)], w=3.0, rgb=(0.66, 0.55, 0.34))
    _circle(ctx, cx - 44, 116, 10, STONE, lw=1.6)
    # bóng tiếp xúc dưới đáy phao
    _fill(ctx, [(x0 + SDX, 12), (x1 + SDX + 4, 12), (x1 + SDX, 16), (x0 + SDX - 4, 16)], (0.0, 0.0, 0.0, 0.30))
    pts = [(x0, -14), (x1, -14), (x1 + 8, -4), (x1 - 6, 12), (x0 + 6, 12), (x0 - 8, -4)]
    # thân: sáng trên, tối đáy
    _gpoly(ctx, pts, mix(WOOD, RIM, 0.22), shade(WOOD, 0.38), -14, 12, lw=2.2)
    # mặt khuất bên phải (nguồn sáng trái-trên)
    _poly(ctx, [(x1 - 20, -13), (x1, -14), (x1 + 8, -4), (x1 - 6, 12), (x1 - 16, 11), (x1 - 12, -4)],
          shade(WOOD, 0.42), outline=False)
    _seg(ctx, (x0 + 5, -12), (x1 - 6, -12), 2.2, WOOD_LT, outline=False)
    _seg(ctx, (x0 - 2, -4), (x1 + 4, -4), 1.6, WOOD_DK, outline=False)
    for dx in (-30, 30):
        _seg(ctx, (cx + dx, -14), (cx + dx, 12), 2.0, WOOD_DK, outline=False)
        _circle(ctx, cx + dx, -3, 1.8, OUTLINE, outline=False)


def _deck(ctx, cx, char=None):
    x0, x1 = cx - 60, cx + 60
    top, bot = -30, -20
    col = char or WOOD_LT
    for k, (a, b) in enumerate(((x0, cx - 20), (cx - 20, cx + 20), (cx + 20, x1))):
        g = shade(col, 1.0 if k != 1 else 0.86)
        _poly(ctx, [(a + 0.6, top), (b - 0.6, top), (b - 0.6, bot), (a + 0.6, bot)], g, lw=1.6)
        _seg(ctx, (a + 2, top + 2), (b - 3, top + 2), 2.2, mix(g, RIM, 0.55), outline=False)
        _seg(ctx, (a + 2, bot - 1.5), (b - 3, bot - 1.5), 2.2, shade(col, 0.42), outline=False)
    # lan can: cột có mũ, hai dây thừng võng
    for dx in (-52, 52):
        _seg(ctx, (cx + dx, -20), (cx + dx, -64), 7, WOOD_DK)
        _seg(ctx, (cx + dx - 2, -63), (cx + dx - 2, -60), 2, RIM, outline=False)
    _rope(ctx, [(cx - 52, -62), (cx - 20, -50), (cx + 20, -50), (cx + 52, -62)], w=3.8)
    _rope(ctx, [(cx - 52, -46), (cx - 20, -38), (cx + 20, -38), (cx + 52, -46)], w=3.2)
    for dx in (-40, 40):
        _seg(ctx, (cx + dx, -20), (cx + dx, -12), 3.5, ROPE, outline=False)


def _flame(ctx, x, y, h, t):
    w = h * 0.30
    sway = math.sin(t) * 3.0
    tip = (x + sway, y - h)
    outer = [(x - w, y), (x - w * 0.6 + sway * 0.4, y - h * 0.5), tip,
             (x + w * 0.6 + sway * 0.4, y - h * 0.5), (x + w, y)]
    _poly(ctx, outer, (0.95, 0.35, 0.08), lw=1.2)
    inner = [(x - w * 0.5, y), (x - w * 0.3 + sway * 0.3, y - h * 0.45), (x + sway * 0.6, y - h * 0.6),
             (x + w * 0.3 + sway * 0.3, y - h * 0.45), (x + w * 0.5, y)]
    _poly(ctx, inner, (1.0, 0.85, 0.30), outline=False)


def _unit(ctx, i, bp, bk, part, burning, ph):
    cx = PX[i]
    ctx.save()
    p = _tf(ctx, i, bp, bk)
    if p > 0.001:
        if part == 0:
            _hull(ctx, cx)
        else:
            char = None
            if burning and i in (2, 3, 4):
                char = mix(WOOD_DK, (0.08, 0.06, 0.05), 0.4)
            _deck(ctx, cx, char)
            if burning and i in (2, 3):
                _flame(ctx, cx - 30, -30, 62, TAU * ph + i)
                _flame(ctx, cx + 28, -30, 46, TAU * ph + 1.7 + i)
    ctx.restore()


# ---------------------------------------------------------------- nước, bóng
def _water(ctx, ph, bk):
    x0, x1 = -L / 2 - WATER_X, L / 2 + WATER_X
    pat = cairo.LinearGradient(0, 0, 0, 400)
    pat.add_color_stop_rgba(0, 0.40, 0.60, 0.66, 0.92)
    pat.add_color_stop_rgba(1, 0.11, 0.24, 0.32, 0.96)
    ctx.rectangle(x0, 0, x1 - x0, 400)
    ctx.set_source(pat)
    ctx.fill()
    ctx.move_to(x0, 0)
    for j in range(1, 49):
        x = x0 + (x1 - x0) * j / 48.0
        ctx.line_to(x, 1.6 * math.sin(TAU * ph * 2 + x * 0.03))
    ctx.set_source_rgba(0.85, 0.95, 1.0, 0.6)
    ctx.set_line_width(2.0)
    ctx.stroke()
    for k in range(18):
        x = x0 + ((k * 137) % 1000) / 1000.0 * (x1 - x0)
        if bk > 0 and x > 0:
            continue
        y = 16 + (k * 53) % 120
        u = (ph + k * 0.07) % 1.0
        w = 16 + (k % 3) * 9
        a = 0.22 + 0.25 * math.sin(TAU * u)
        if a <= 0:
            continue
        ctx.move_to(x - w, y)
        ctx.curve_to(x - w * 0.3, y - 2, x + w * 0.3, y - 2, x + w, y)
        ctx.set_source_rgba(0.92, 0.98, 1.0, a)
        ctx.set_line_width(2.2)
        ctx.stroke()


def _water_masked(ctx, ph, bk):
    """Nước được làm mờ hai đầu để không có cạnh cắt thẳng."""
    ctx.push_group()
    _water(ctx, ph, bk)
    ctx.pop_group_to_source()
    fade = cairo.LinearGradient(-L / 2 - WATER_X, 0, L / 2 + WATER_X, 0)
    fade.add_color_stop_rgba(0.0, 0, 0, 0, 0.0)
    fade.add_color_stop_rgba(0.22, 0, 0, 0, 1.0)
    fade.add_color_stop_rgba(0.78, 0, 0, 0, 1.0)
    fade.add_color_stop_rgba(1.0, 0, 0, 0, 0.0)
    ctx.mask(fade)


def _shadow(ctx):
    """Bóng cầu đổ mềm trên nước, lệch sang phải-dưới."""
    for k in range(4):
        pad = k * 6
        _fill(ctx, [(-L / 2 + SDX - pad, 2), (L / 2 + SDX + pad, 2),
                    (L / 2 + SDX + pad, 10 + k * 5), (-L / 2 + SDX - pad, 10 + k * 5)],
              (0.0, 0.0, 0.0, 0.16))
    for i in range(N):
        _fill(ctx, [(PX[i] - 46 + SDX, 3), (PX[i] + 46 + SDX, 3),
                    (PX[i] + 40 + SDX, 12), (PX[i] - 40 + SDX, 12)], (0.0, 0.0, 0.0, 0.32))


def _smoke(ctx, ph):
    for x0 in (-200, -70, 60):
        for k in range(4):
            u = (ph + k / 4.0) % 1.0
            sx = x0 + 22 * math.sin(TAU * (u + k * 0.3)) + u * 10
            sy = -80 - u * 170
            r = 10 + 34 * u
            ctx.arc(sx, sy, r, 0, TAU)
            ctx.set_source_rgba(0.32, 0.32, 0.34, 0.42 * (1 - u))
            ctx.fill()


def _broken_bits(ctx, bk):
    _rope(ctx, [(-2, -62), (-8, -40), (-12, -22), (-16, -4)], w=3.6)
    ctx.save()
    ctx.translate(40, -4)
    ctx.rotate(0.17)
    _gpoly(ctx, [(-36, -4), (36, -4), (36, 4), (-36, 4)], WOOD, WOOD_DK, -4, 4, lw=1.6)
    ctx.restore()
    if bk > 0.5:
        ctx.set_source_rgba(0.08, 0.16, 0.22, 0.35)
        ctx.rectangle(-44, 2, 88, 5)
        ctx.fill()


# ---------------------------------------------------------------- hàm chính
def draw(ctx, kit=None, anim="idle", ph=0.0, state="normal"):
    """Gốc = mặt nước ngang tâm cầu. ph ∈ [0,1). anim: idle | build | break. state: normal | burning | broken."""
    kit = kit or {}
    ph = float(ph) % 1.0
    bk = ph if anim == "break" else (1.0 if state == "broken" else 0.0)
    bp = ph if anim == "build" else 1.0
    burning = state == "burning"
    ctx.save()
    for i in range(N):
        _unit(ctx, i, bp, bk, 0, burning, ph)
    _water_masked(ctx, ph, bk)
    if bk == 0:
        _shadow(ctx)
    _banks(ctx, kit, state)
    for i in range(N):
        _unit(ctx, i, bp, bk, 1, burning, ph)
    if bk > 0:
        _fill(ctx, [(-L / 2 - 200, 0), (L / 2 + 200, 0), (L / 2 + 200, 400), (-L / 2 - 200, 400)],
              (0.11, 0.24, 0.32, 0.28))
    if burning:
        _smoke(ctx, ph)
    if state == "broken" or bk > 0:
        _broken_bits(ctx, bk)
    ctx.restore()
