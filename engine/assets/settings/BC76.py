# -*- coding: utf-8 -*-
"""BC76 — Tử Cấm Thành (triều Thanh), nội cảnh, preset palace.
Cắt giấy 2D bằng cairo. Không đọc file, không mạng, không random toàn cục.
Thị sai: shift_px = -cam_x * PAR[lớp] * PX_PER_M. Các lớp lặp theo chu kỳ."""
import math
import random
import cairo

META = {"id": "BC76", "ten": "Tử Cấm Thành (triều Thanh)",
        "layers": ["sky", "far", "mid", "near"]}

TAU = math.tau
OUTLINE = (0.10, 0.07, 0.05)
PX_PER_M = 14.0
PAR = {"far": 0.05, "mid": 0.25, "near": 1.0}

RED = (0.66, 0.13, 0.11)
RED_D = (0.42, 0.07, 0.06)
GOLD = (0.96, 0.76, 0.24)
GOLD_D = (0.74, 0.52, 0.12)
ROOF_Y = (0.93, 0.74, 0.22)
JADE = (0.20, 0.50, 0.44)
MARBLE = (0.90, 0.88, 0.83)
MARBLE_D = (0.70, 0.68, 0.64)
CYP = (0.12, 0.27, 0.18)
PINE = (0.16, 0.34, 0.22)
HILL = (0.38, 0.46, 0.46)
BRONZE = (0.42, 0.30, 0.13)
STONE = (0.62, 0.60, 0.56)

TOD = {
    "dawn": dict(top=(0.40, 0.46, 0.66), bot=(0.99, 0.72, 0.52), sun=(0.10, 0.70),
                 suncol=(1.0, 0.72, 0.42), amb=(1.0, 0.84, 0.74), shadow=70, stars=0.25, glow=0.3),
    "morning": dict(top=(0.42, 0.66, 0.90), bot=(0.84, 0.91, 0.98), sun=(0.24, 0.20),
                    suncol=(1.0, 0.96, 0.84), amb=(1.0, 1.0, 1.0), shadow=38, stars=0.0, glow=0.0),
    "noon": dict(top=(0.28, 0.58, 0.92), bot=(0.72, 0.87, 0.99), sun=(0.50, 0.05),
                 suncol=(1.0, 1.0, 0.95), amb=(1.04, 1.03, 1.0), shadow=6, stars=0.0, glow=0.0),
    "dusk": dict(top=(0.30, 0.20, 0.42), bot=(0.97, 0.46, 0.24), sun=(0.88, 0.66),
                 suncol=(1.0, 0.52, 0.22), amb=(0.94, 0.66, 0.52), shadow=-70, stars=0.15, glow=0.6),
    "night": dict(top=(0.03, 0.05, 0.14), bot=(0.12, 0.16, 0.30), sun=(0.74, 0.18),
                  suncol=(0.78, 0.84, 1.0), amb=(0.30, 0.36, 0.52), shadow=-28, stars=1.0, glow=1.0),
}

_RNG = random.Random(76)
_CLOUDS = [(_RNG.uniform(0, 1), _RNG.uniform(0.06, 0.30), _RNG.uniform(0.6, 1.2)) for _ in range(7)]
_STARS = [(_RNG.uniform(0, 1), _RNG.uniform(0, 0.5)) for _ in range(60)]
_SKYC = {}
H_UNIT = 1.0


def _rgba(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _clamp(c):
    return tuple(min(1.0, max(0.0, x)) for x in c)


def _shade(c, f):
    return _clamp(tuple(x * f for x in c))


def _lit(c, tod, f=1.0):
    amb = TOD[tod]["amb"]
    return _clamp(tuple(c[i] * amb[i] * f for i in range(3)))


def _sd(tod):
    """+1: nắng từ trái, bóng đổ sang phải."""
    return 1 if TOD[tod]["sun"][0] < 0.5 else -1


def _fill(ctx, c, ol=True, lw=1.6):
    _rgba(ctx, c)
    if ol:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _rgba(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _poly(ctx, pts, c, ol=True, lw=1.6):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _fill(ctx, c, ol, lw)


def _rect(ctx, x, y, w, h, c, ol=True, lw=1.6):
    _poly(ctx, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], c, ol, lw)


def _ellipse(ctx, x, y, rx, ry, c, ol=False, lw=1.4):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _fill(ctx, c, ol, lw)


def _shadow(ctx, x, y, w, h, a=0.35):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(w, 0.01), max(h, 0.01))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _rgba(ctx, (0.05, 0.03, 0.02), a)
    ctx.fill()


def _disc(ctx, x, y, r, c, a=1.0):
    ctx.arc(x, y, r, 0, TAU)
    _rgba(ctx, c, a)
    ctx.fill()


def _glow(ctx, x, y, r, tod, a=0.22):
    """Quầng sáng đèn (chỉ lúc hoàng hôn/đêm), rẻ: vài vòng tròn trong suốt."""
    g = TOD[tod]["glow"]
    if g < 0.5:
        return
    for k in (1.0, 0.6):
        _disc(ctx, x, y, r * k, (1.0, 0.75, 0.3), a * g * (1.4 - k))


# ------------------------------------------------------------ bầu trời
def _sky_base(W, H, tod):
    key = (int(W), int(H), tod)
    s = _SKYC.get(key)
    if s is None:
        s = cairo.ImageSurface(cairo.FORMAT_RGB24, int(W), int(H))
        c = cairo.Context(s)
        T = TOD[tod]
        g = cairo.LinearGradient(0, 0, 0, H)
        g.add_color_stop_rgb(0, *T["top"])
        g.add_color_stop_rgb(1, *T["bot"])
        c.set_source(g)
        c.paint()
        sx, sy = T["sun"][0] * W, T["sun"][1] * H
        gl = cairo.RadialGradient(sx, sy, 0, sx, sy, H * 0.38)
        gc = T["suncol"]
        gl.add_color_stop_rgba(0, gc[0], gc[1], gc[2], 0.55)
        gl.add_color_stop_rgba(1, gc[0], gc[1], gc[2], 0.0)
        c.set_source(gl)
        c.paint()
        _disc(c, sx, sy, H * 0.045, gc)
        if len(_SKYC) > 12:
            _SKYC.clear()
        _SKYC[key] = s
    return s


def _sky(ctx, W, H, tod, t):
    T = TOD[tod]
    ctx.set_source_surface(_sky_base(W, H, tod), 0, 0)
    ctx.paint()
    if T["stars"] > 0:
        for g in range(3):
            a = T["stars"] * (0.5 + 0.5 * math.sin(t * 2.0 + g * 2.1))
            for fx, fy in _STARS[g::3]:
                ctx.rectangle(fx * W, fy * H, 2.2, 2.2)
            _rgba(ctx, (0.95, 0.95, 1.0), a)
            ctx.fill()
    cc = _mix((1, 1, 1), T["suncol"], 0.30) if tod != "night" else (0.25, 0.28, 0.38)
    cc = _lit(cc, tod)
    for fx, fy, s in _CLOUDS:
        cx = ((fx * W + t * 6 * s) % (W * 1.4)) - W * 0.2
        cy = fy * H
        _ellipse(ctx, cx, cy, 54 * s, 24 * s, cc)
        _ellipse(ctx, cx + 36 * s, cy + 6 * s, 38 * s, 17 * s, cc)
        _ellipse(ctx, cx - 30 * s, cy + 8 * s, 34 * s, 15 * s, _shade(cc, 0.93))


# ------------------------------------------------------------ lớp xa
def _pine(ctx, x, y, h, c):
    _rect(ctx, x - 2, y - h * 0.12, 4, h * 0.12, (0.25, 0.16, 0.08), ol=False)
    for j in range(3):
        _ellipse(ctx, x, y - h * (0.30 + 0.24 * j), h * (0.30 - 0.07 * j), h * 0.13, c, ol=True, lw=1.0)


def _far(ctx, W, H, tod, shift):
    ox = shift % W
    base = H * 0.60

    def ridge(x):
        u = ((x + ox) % W) / W
        return base - H * (0.05 * math.sin(TAU * u) + 0.03 * math.sin(TAU * 2 * u + 1.0)
                           + 0.02 * math.sin(TAU * 5 * u))

    ctx.move_to(-20, H)
    for x in range(-20, int(W) + 40, 20):
        ctx.line_to(x, ridge(x))
    ctx.line_to(W + 40, H)
    ctx.close_path()
    _rgba(ctx, _lit(HILL, tod, 1.05))
    ctx.fill()
    for i in range(-1, 9):
        px = i * W / 7.0 + W / 14.0 - ox
        _pine(ctx, px, ridge(px + ox) + 4, H * (0.10 if i % 3 == 0 else 0.06), _lit(PINE, tod, 0.85))
        if i % 3 == 1:
            rx = px + W * 0.03
            ry = ridge(rx + ox) - H * 0.02
            _rect(ctx, rx - 6, ry - 8, 12, 8, _lit(RED_D, tod), ol=False)
            _poly(ctx, [(rx - 14, ry - 8), (rx + 14, ry - 8), (rx, ry - 16)], _lit(ROOF_Y, tod, 0.9), lw=1.0)
    hz = cairo.LinearGradient(0, H * 0.55, 0, H * 0.75)
    b = TOD[tod]["bot"]
    hz.add_color_stop_rgba(0, b[0], b[1], b[2], 0.0)
    hz.add_color_stop_rgba(1, b[0], b[1], b[2], 0.45)
    ctx.set_source(hz)
    ctx.rectangle(0, H * 0.55, W, H * 0.20)
    ctx.fill()


# ------------------------------------------------------------ lớp giữa
def _roof(ctx, cx, ye, w, h, c, tod):
    ov = w * 0.16
    x0, x1 = cx - w / 2 - ov, cx + w / 2 + ov
    yt = ye - h * 0.14
    ry = ye - h
    rx0, rx1 = cx - w * 0.22, cx + w * 0.22
    ctx.move_to(x0, yt)
    ctx.curve_to(cx - w / 2, ye, rx0 - w * 0.06, ry + h * 0.30, rx0, ry)
    ctx.line_to(rx1, ry)
    ctx.curve_to(rx1 + w * 0.06, ry + h * 0.30, cx + w / 2, ye, x1, yt)
    ctx.line_to(cx + w / 2 + w * 0.02, ye + h * 0.06)
    ctx.line_to(cx - w / 2 - w * 0.02, ye + h * 0.06)
    ctx.close_path()
    _fill(ctx, _lit(c, tod), True, 2.0)
    # nửa mái phía khuất nắng tối hơn
    ctx.save()
    ctx.translate(cx, 0)
    ctx.scale(-_sd(tod), 1)
    ctx.translate(-cx, 0)
    ctx.move_to(cx, ry + h * 0.02)
    ctx.line_to(rx1, ry)
    ctx.curve_to(rx1 + w * 0.06, ry + h * 0.30, cx + w / 2, ye, x1, yt)
    ctx.line_to(cx + w / 2 + w * 0.02, ye + h * 0.06)
    ctx.line_to(cx, ye + h * 0.06)
    ctx.close_path()
    ctx.restore()
    _rgba(ctx, (0.08, 0.04, 0.02), 0.24)
    ctx.fill()
    # đường ngói
    for k in range(-3, 4):
        ctx.move_to(cx + k * w * 0.11, ye - h * 0.10)
        ctx.line_to(cx + k * w * 0.06, ry + h * 0.12)
    _rgba(ctx, _shade(_lit(c, tod), 0.7), 0.6)
    ctx.set_line_width(1.0)
    ctx.stroke()
    _rect(ctx, rx0, ry - h * 0.04, rx1 - rx0, h * 0.06, _lit(GOLD_D, tod), lw=1.2)
    _rect(ctx, x0 + w * 0.02, ye - h * 0.02, x1 - x0 - w * 0.04, h * 0.05, _lit(RED_D, tod), lw=1.0)
    for k in range(4):
        _disc(ctx, rx0 - w * 0.02 - k * w * 0.05, ry + h * 0.18 + k * 0.5, 2.6, _lit(GOLD, tod))
    # bóng mái hiên đổ xuống tường bên dưới
    _rgba(ctx, (0.05, 0.02, 0.02), 0.35)
    ctx.rectangle(cx - w / 2, ye + h * 0.04, w, h * 0.10)
    ctx.fill()


def _hall(ctx, cx, gy, w, h, roof_c, tod, dx_sh, tiers=2):
    hb = H_UNIT * 0.035
    _shadow(ctx, cx + dx_sh * (h / (H_UNIT * 0.22)), gy - hb * 0.4, w * 0.62, H_UNIT * 0.025, a=0.32)
    _rect(ctx, cx - w * 0.62, gy - hb, w * 1.24, hb, _lit(MARBLE, tod))
    _rect(ctx, cx - w * 0.62, gy - hb * 0.4, w * 1.24, hb * 0.4, _lit(MARBLE_D, tod), lw=1.0)
    for k in range(7):  # lan can bạch ngọc nhỏ
        _rect(ctx, cx - w * 0.60 + k * w * 0.2, gy - hb * 1.35, 3, hb * 0.35, _lit(MARBLE, tod), lw=0.8)
    bh = h * 0.42
    by = gy - hb - bh
    _rect(ctx, cx - w / 2, by, w, bh, _lit(RED, tod))
    s = _sd(tod)
    sx = cx + w / 2 - w * 0.10 if s > 0 else cx - w / 2
    _rect(ctx, sx, by, w * 0.10, bh, _lit(RED_D, tod), ol=False)
    for k in range(5):
        _rect(ctx, cx - w * 0.40 + k * w * 0.20 - 3, by + 2, 6, bh - 4, _lit(GOLD_D, tod), lw=1.0)
    _rect(ctx, cx - w * 0.12, by + bh * 0.42, w * 0.24, bh * 0.58, (0.16, 0.06, 0.04))
    if TOD[tod]["glow"] > 0.5:
        _rect(ctx, cx - w * 0.09, by + bh * 0.46, w * 0.18, bh * 0.5, (0.95, 0.65, 0.25), ol=False)
    for r in range(3):
        for c in range(2):
            _disc(ctx, cx - w * 0.07 + c * w * 0.14, by + bh * 0.50 + r * bh * 0.14, 2.2, _lit(GOLD, tod))
    if tiers == 2:
        _roof(ctx, cx, by, w * 0.82, h * 0.22, roof_c, tod)
        ye2 = by - h * 0.20
        _rect(ctx, cx - w * 0.34, ye2 - h * 0.14, w * 0.68, h * 0.14, _lit(RED, tod))
        _roof(ctx, cx, ye2 - h * 0.14, w * 1.0, h * 0.28, roof_c, tod)
    else:
        _roof(ctx, cx, by, w * 1.05, h * 0.30, roof_c, tod)


def _gate_wall(ctx, W, H, tod, ox):
    gy = H * 0.80
    top = H * 0.50
    c = _lit(RED, tod, 0.92)
    _rect(ctx, -20, top, W + 40, gy - top - H * 0.035, c, lw=1.6)
    # chân tường đá và ô phân khoang
    _rect(ctx, -20, gy - H * 0.05, W + 40, H * 0.015, _lit(STONE, tod, 0.9), lw=1.2)
    x = -40 - ox % (W * 0.07)
    while x < W + 40:
        _rect(ctx, x, top - H * 0.02, W * 0.035, H * 0.02, c, lw=1.2)
        ctx.move_to(x + W * 0.035, top)
        ctx.line_to(x + W * 0.035, gy - H * 0.05)
        x += W * 0.07
    _rgba(ctx, _shade(c, 0.7), 0.5)
    ctx.set_line_width(1.0)
    ctx.stroke()
    _rect(ctx, -20, top - H * 0.035, W + 40, H * 0.018, _lit(GOLD_D, tod), lw=1.2)
    # bóng gờ tường đổ xuống
    _rgba(ctx, (0.05, 0.02, 0.02), 0.25)
    ctx.rectangle(-20, top, W + 40, H * 0.02)
    ctx.fill()


def _cypress(ctx, x, gy, h, tod):
    _shadow(ctx, x + TOD[tod]["shadow"] * 0.6, gy, h * 0.10, h * 0.03, a=0.28)
    ctx.move_to(x, gy - h)
    ctx.curve_to(x + h * 0.22, gy - h * 0.7, x + h * 0.20, gy - h * 0.1, x + h * 0.06, gy)
    ctx.line_to(x - h * 0.06, gy)
    ctx.curve_to(x - h * 0.20, gy - h * 0.1, x - h * 0.22, gy - h * 0.7, x, gy - h)
    ctx.close_path()
    _fill(ctx, _lit(CYP, tod), True, 1.5)
    s = _sd(tod)
    ctx.move_to(x, gy - h)  # nửa khuất nắng
    ctx.curve_to(x - s * h * 0.22, gy - h * 0.7, x - s * h * 0.20, gy - h * 0.1, x - s * h * 0.06, gy)
    ctx.line_to(x, gy)
    ctx.close_path()
    _rgba(ctx, (0, 0.03, 0.02), 0.3)
    ctx.fill()


def _bronze_crane(ctx, x, gy, H, tod):
    _shadow(ctx, x, gy, H * 0.03, H * 0.008, a=0.3)
    _ellipse(ctx, x, gy - H * 0.04, H * 0.025, H * 0.02, _lit(BRONZE, tod), ol=True)
    _poly(ctx, [(x - 3, gy - H * 0.05), (x + 3, gy - H * 0.05), (x + 6, gy - H * 0.11), (x - 2, gy - H * 0.12)],
          _lit(BRONZE, tod), lw=1.0)


def _mid(ctx, W, H, tod, shift):
    gy = H * 0.80
    S = W * 0.62
    ox = shift % S
    _gate_wall(ctx, W, H, tod, ox)
    dx = TOD[tod]["shadow"]
    for k in range(-2, 4):
        cx = W * 0.5 + k * S - ox
        kind = k % 3
        if kind == 0:
            _hall(ctx, cx, gy, W * 0.36, H * 0.30, ROOF_Y, tod, dx, 2)
            _cypress(ctx, cx - W * 0.27, gy, H * 0.30, tod)
            _cypress(ctx, cx + W * 0.27, gy, H * 0.30, tod)
        elif kind == 1:
            _hall(ctx, cx, gy, W * 0.18, H * 0.16, JADE, tod, dx, 1)
            _cypress(ctx, cx - W * 0.16, gy, H * 0.30, tod)
            _cypress(ctx, cx + W * 0.16, gy, H * 0.26, tod)
        else:
            _hall(ctx, cx, gy, W * 0.26, H * 0.22, JADE, tod, dx, 1)
            _bronze_crane(ctx, cx - W * 0.11, gy, H, tod)


# ------------------------------------------------------------ lớp gần
def _lantern(ctx, x, y, tod):
    _glow(ctx, x, y + 6, 26, tod)
    _rect(ctx, x - 1, y - 14, 2, 14, _lit(BRONZE, tod), ol=False)
    _ellipse(ctx, x, y + 6, 9, 13, (1.0, 0.45, 0.2) if TOD[tod]["glow"] > 0.5 else _lit(RED, tod, 1.1), ol=True, lw=1.2)
    _rect(ctx, x - 6, y - 1, 12, 2, _lit(GOLD, tod), ol=False)


def _near_top(ctx, W, H, tod, shift):
    P = W * 0.50
    ox = shift % P
    bh = H * 0.07
    tb = H * 0.38
    for k in range(-1, 4):
        x0 = k * P - ox
        _rect(ctx, x0, 0, P * 1.02, bh, _lit(RED_D, tod), lw=2.0)
        _rect(ctx, x0, bh * 0.8, P * 1.02, bh * 0.2, _lit(GOLD_D, tod), lw=1.0)
        # xà ngang thấp nối hai cột + hoành phi lưới
        _rect(ctx, x0, tb - H * 0.05, P * 1.02, H * 0.03, _lit(RED_D, tod), lw=1.4)
        _rect(ctx, x0 + 6, tb - H * 0.02, P - 28, H * 0.012, _lit(GOLD_D, tod), lw=1.0)
        for j in range(4):
            _lantern(ctx, x0 + P * (0.15 + 0.22 * j), bh + H * 0.02, tod)
        for px in (x0 + 6, x0 + P - 22):
            _rect(ctx, px, bh, H * 0.025, tb - bh, _lit(RED, tod), lw=1.8)
            _rect(ctx, px + H * 0.018, bh, H * 0.007, tb - bh, (0.05, 0.02, 0.02), ol=False)
            _rect(ctx, px - 2, tb - H * 0.02, H * 0.025 + 4, H * 0.02, _lit(MARBLE, tod), lw=1.0)
    _rgba(ctx, (0.05, 0.03, 0.02), 0.28)
    ctx.rectangle(0, bh, W, H * 0.02)
    ctx.fill()


def _near_bottom(ctx, W, H, tod, shift):
    gy = H * 0.90
    P = W * 0.12
    ox = shift % P
    _rect(ctx, 0, gy, W, H - gy, _lit(STONE, tod, 0.95), lw=0)
    x = -ox
    while x < W + P:
        ctx.move_to(x, gy)
        ctx.line_to(x - W * 0.04, H)
        x += P
    _rgba(ctx, _shade(_lit(STONE, tod), 0.7), 0.9)
    ctx.set_line_width(1.2)
    ctx.stroke()
    for row in (1, 2):
        yy = gy + (H - gy) * row / 3.0
        ctx.move_to(0, yy)
        ctx.line_to(W, yy)
    _rgba(ctx, _shade(_lit(STONE, tod), 0.75), 0.7)
    ctx.set_line_width(1.0)
    ctx.stroke()
    for vx in (W * 0.05, W * 0.95):
        _shadow(ctx, vx + TOD[tod]["shadow"] * 0.10, H * 0.985, W * 0.05, H * 0.01, a=0.35)
        _ellipse(ctx, vx, H * 0.93, W * 0.035, H * 0.045, _lit(BRONZE, tod), ol=True, lw=2.0)
        _rect(ctx, vx - W * 0.025, H * 0.90, W * 0.05, H * 0.012, _lit(BRONZE, tod, 1.2), lw=1.2)
    for k in range(4):
        _rect(ctx, W * 0.002 + k * W * 0.022, H * 0.80, W * 0.008, H * 0.11, _lit(MARBLE, tod), lw=1.2)
    _rect(ctx, 0, H * 0.79, W * 0.10, H * 0.015, _lit(MARBLE_D, tod), lw=1.2)


def _near(ctx, W, H, tod, shift):
    _near_top(ctx, W, H, tod, shift)
    _near_bottom(ctx, W, H, tod, shift)


# ------------------------------------------------------------ điểm vào
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """layer: sky | far | mid | near | all. tod: dawn|morning|noon|dusk|night."""
    global H_UNIT
    if tod not in TOD:
        tod = "morning"
    H_UNIT = float(H)
    layers = ["sky", "far", "mid", "near"] if layer == "all" else [layer]
    for L in layers:
        shift = -cam_x * PAR.get(L, 0.0) * PX_PER_M
        if L == "sky":
            _sky(ctx, W, H, tod, t)
        elif L == "far":
            _far(ctx, W, H, tod, shift)
        elif L == "mid":
            _mid(ctx, W, H, tod, shift)
        elif L == "near":
            _near(ctx, W, H, tod, shift)
