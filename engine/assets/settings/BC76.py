# -*- coding: utf-8 -*-
"""BC76 — Tử Cấm Thành (triều Thanh), nội cảnh, preset palace, ban ngày.
Cắt giấy 2D bằng cairo. Không đọc file, không mạng, không random toàn cục.
Quy ước thị sai: cam_x (m) > 0 là máy quay đi sang phải, nền dịch sang trái:
shift_px = -cam_x * PAR[lớp] * PX_PER_M. Lớp xa/giữa/gần dùng chu kỳ để lặp liền mạch."""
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
ROOF_Y = (0.93, 0.74, 0.22)          # ngói lưu ly vàng điện chính
JADE = (0.20, 0.50, 0.44)            # ngói lưu ly xanh ngọc (điện phụ)
MARBLE = (0.90, 0.88, 0.83)
MARBLE_D = (0.70, 0.68, 0.64)
CYP = (0.12, 0.27, 0.18)
PINE = (0.16, 0.34, 0.22)
HILL = (0.38, 0.46, 0.46)
BRONZE = (0.42, 0.30, 0.13)
STONE = (0.62, 0.60, 0.56)

# tod: màu trời trên/dưới, vị trí mặt trời (x, y theo tỉ lệ), màu ánh sáng,
# hệ số môi trường, độ dài và hướng bóng (px ở chiều cao 0.22H), độ sao.
TOD = {
    "dawn": dict(top=(0.40, 0.46, 0.66), bot=(0.99, 0.72, 0.52), sun=(0.10, 0.70),
                 suncol=(1.0, 0.72, 0.42), amb=(1.0, 0.84, 0.74), shadow=70, stars=0.25),
    "morning": dict(top=(0.42, 0.66, 0.90), bot=(0.84, 0.91, 0.98), sun=(0.24, 0.20),
                    suncol=(1.0, 0.96, 0.84), amb=(1.0, 1.0, 1.0), shadow=38, stars=0.0),
    "noon": dict(top=(0.28, 0.58, 0.92), bot=(0.72, 0.87, 0.99), sun=(0.50, 0.05),
                 suncol=(1.0, 1.0, 0.95), amb=(1.04, 1.03, 1.0), shadow=6, stars=0.0),
    "dusk": dict(top=(0.30, 0.20, 0.42), bot=(0.97, 0.46, 0.24), sun=(0.88, 0.66),
                 suncol=(1.0, 0.52, 0.22), amb=(0.94, 0.66, 0.52), shadow=-70, stars=0.15),
    "night": dict(top=(0.03, 0.05, 0.14), bot=(0.12, 0.16, 0.30), sun=(0.74, 0.18),
                  suncol=(0.78, 0.84, 1.0), amb=(0.30, 0.36, 0.52), shadow=-28, stars=1.0),
}

_RNG = random.Random(76)
_CLOUDS = [(_RNG.uniform(0, 1), _RNG.uniform(0.06, 0.30), _RNG.uniform(0.6, 1.2))
           for _ in range(9)]
_STARS = [(_RNG.uniform(0, 1), _RNG.uniform(0, 0.5)) for _ in range(90)]


# ------------------------------------------------------------ tiện ích màu/hình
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


def _fill(ctx, c, ol=True, lw=1.6):
    if ol:
        _rgba(ctx, c)
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _rgba(ctx, OUTLINE)
        ctx.stroke()
    else:
        _rgba(ctx, c)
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
    """Bóng đổ phẳng trên nền (ellipse dẹt, màu tối trong suốt)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(w, 0.01), max(h, 0.01))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _rgba(ctx, (0.05, 0.03, 0.02), a)
    ctx.fill()


def _periodic(x, W):
    """Hàm tuần hoàn theo W để nền lặp liền mạch khi máy quay di chuyển."""
    return (x % W) / W


# ------------------------------------------------------------ bầu trời
def _sky(ctx, W, H, tod, t):
    T = TOD[tod]
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *T["top"])
    g.add_color_stop_rgb(1, *T["bot"])
    ctx.set_source(g)
    ctx.paint()

    if T["stars"] > 0:
        for fx, fy in _STARS:
            a = T["stars"] * (0.45 + 0.55 * math.sin(t * 2.0 + fx * 40.0))
            _rgba(ctx, (0.95, 0.95, 1.0), max(0.0, a))
            ctx.arc(fx * W, fy * H, 1.6, 0, TAU)
            ctx.fill()

    sx, sy = T["sun"][0] * W, T["sun"][1] * H
    glow = cairo.RadialGradient(sx, sy, 0, sx, sy, H * 0.38)
    gc = T["suncol"]
    glow.add_color_stop_rgba(0, gc[0], gc[1], gc[2], 0.55)
    glow.add_color_stop_rgba(1, gc[0], gc[1], gc[2], 0.0)
    ctx.set_source(glow)
    ctx.paint()
    _circle_disc(ctx, sx, sy, H * 0.045, gc)

    cloud_c = _mix((1, 1, 1), T["suncol"], 0.30) if tod != "night" else (0.25, 0.28, 0.38)
    for fx, fy, s in _CLOUDS:
        cx = ((fx * W + t * 6 * s) % (W * 1.4)) - W * 0.2
        cy = fy * H
        for dx, dy, r in ((0, 0, 34), (38, 6, 26), (-34, 8, 22)):
            _ellipse(ctx, cx + dx * s, cy + dy * s, r * s * 1.6, r * s * 0.7,
                     _lit(cloud_c, tod, 1.0), ol=False)


def _circle_disc(ctx, x, y, r, c):
    ctx.arc(x, y, r, 0, TAU)
    _rgba(ctx, c)
    ctx.fill()


# ------------------------------------------------------------ lớp xa: đồi Cảnh Sơn
def _pine(ctx, x, y, h, c):
    _rect(ctx, x - 2, y - h * 0.12, 4, h * 0.12, (0.25, 0.16, 0.08), ol=False)
    for j in range(3):
        cy = y - h * (0.30 + 0.24 * j)
        rx = h * (0.30 - 0.07 * j)
        _ellipse(ctx, x, cy, rx, h * 0.13, c)


def _far(ctx, W, H, tod, shift):
    ox = shift % W
    base = H * 0.60

    def ridge(x):
        u = _periodic(x + ox, W)
        return base - H * (0.05 * math.sin(TAU * u) + 0.03 * math.sin(TAU * 2 * u + 1.0)
                           + 0.02 * math.sin(TAU * 5 * u))

    pts = [(x, ridge(x)) for x in range(-12, int(W) + 24, 12)]
    poly = pts + [(W + 24, H), (-12, H)]
    ctx.move_to(*poly[0])
    for p in poly[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _rgba(ctx, _lit(HILL, tod, 1.05))
    ctx.fill()

    for i in range(-1, 9):
        px = i * W / 7.0 + W / 14.0 - ox
        if i % 3 == 0:
            _pine(ctx, px, ridge(px + ox) + 4, H * 0.10, _lit(PINE, tod, 0.9))
        else:
            _pine(ctx, px, ridge(px + ox) + 4, H * 0.06, _lit(PINE, tod, 0.8))
        if i % 3 == 1:
            # đình nhỏ trên đỉnh đồi (Cảnh Sơn)
            rx = px + W * 0.03
            ry = ridge(rx + ox) - H * 0.02
            _rect(ctx, rx - 6, ry - 8, 12, 8, _lit(RED_D, tod), ol=False)
            _poly(ctx, [(rx - 14, ry - 8), (rx + 14, ry - 8), (rx, ry - 16)],
                  _lit(ROOF_Y, tod, 0.9), lw=1.0)

    # sương mờ phía chân trời
    hz = cairo.LinearGradient(0, H * 0.55, 0, H * 0.75)
    b = TOD[tod]["bot"]
    hz.add_color_stop_rgba(0, b[0], b[1], b[2], 0.0)
    hz.add_color_stop_rgba(1, b[0], b[1], b[2], 0.45)
    ctx.set_source(hz)
    ctx.rectangle(0, H * 0.55, W, H * 0.20)
    ctx.fill()


# ------------------------------------------------------------ lớp giữa: điện, tường, đài
def _roof(ctx, cx, ye, w, h, c, tod):
    """Mái Trung Hoa: đuôi cong, sống mái ở trên, gờ ngói tối ở dưới."""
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
    # bóng mái: nửa bên phải tối hơn (ánh sáng từ trái khi sáng sớm)
    ctx.move_to(cx, ry + h * 0.02)
    ctx.line_to(rx1, ry)
    ctx.curve_to(rx1 + w * 0.06, ry + h * 0.30, cx + w / 2, ye, x1, yt)
    ctx.line_to(cx + w / 2 + w * 0.02, ye + h * 0.06)
    ctx.line_to(cx, ye + h * 0.06)
    ctx.close_path()
    _rgba(ctx, (0.08, 0.04, 0.02), 0.22)
    ctx.fill()
    # sống mái (ridge) và gờ diềm
    _rect(ctx, rx0, ry - h * 0.04, rx1 - rx0, h * 0.06, _lit(GOLD_D, tod), lw=1.2)
    _rect(ctx, x0 + w * 0.02, ye - h * 0.02, x1 - x0 - w * 0.04, h * 0.05,
          _lit(RED_D, tod), lw=1.0)
    # hàng thú trang trí nhỏ trên mái
    for k in range(4):
        bx = rx0 - w * 0.02 - k * w * 0.05
        _circle_disc(ctx, bx, ry + h * 0.18 + k * 0.5, 2.6, _lit(GOLD, tod))


def _hall(ctx, cx, gy, w, h, roof_c, tod, dx_sh, tiers=2):
    """Điện Thái Hòa thu nhỏ: đài bạch ngọc, thân tường đỏ, cột vàng, mái 2 tầng."""
    hb = H_UNIT * 0.035
    # bóng đổ của điện lên đài (theo hướng ánh sáng)
    _shadow(ctx, cx + dx_sh * (h / (H_UNIT * 0.22)), gy - hb * 0.4,
            w * 0.62, H_UNIT * 0.025, a=0.32)
    # đài bạch ngọc
    _rect(ctx, cx - w * 0.62, gy - hb, w * 1.24, hb, _lit(MARBLE, tod))
    _rect(ctx, cx - w * 0.62, gy - hb * 0.4, w * 1.24, hb * 0.4, _lit(MARBLE_D, tod), lw=1.0)
    # thân điện
    bh = h * 0.42
    by = gy - hb - bh
    _rect(ctx, cx - w / 2, by, w, bh, _lit(RED, tod))
    _rect(ctx, cx + w / 2 - w * 0.10, by, w * 0.10, bh, _lit(RED_D, tod), ol=False)
    # hàng cột vàng
    for k in range(5):
        px = cx - w * 0.40 + k * w * 0.20
        _rect(ctx, px - 3, by + 2, 6, bh - 4, _lit(GOLD_D, tod), lw=1.0)
    # cửa lớn đen điểm đinh vàng
    _rect(ctx, cx - w * 0.12, by + bh * 0.42, w * 0.24, bh * 0.58, (0.16, 0.06, 0.04))
    for r in range(3):
        for c in range(2):
            _circle_disc(ctx, cx - w * 0.07 + c * w * 0.14, by + bh * 0.50 + r * bh * 0.14,
                         2.2, _lit(GOLD, tod))
    # mái
    if tiers == 2:
        ye1 = by
        _roof(ctx, cx, ye1, w * 0.82, h * 0.22, roof_c, tod)
        ye2 = by - h * 0.20
        _rect(ctx, cx - w * 0.34, ye2 - h * 0.14, w * 0.68, h * 0.14, _lit(RED, tod))
        _roof(ctx, cx, ye2 - h * 0.14, w * 1.0, h * 0.28, roof_c, tod)
    else:
        _roof(ctx, cx, by, w * 1.05, h * 0.30, roof_c, tod)


H_UNIT = 1.0  # được cập nhật trong draw (tỉ lệ theo H)


def _gate_wall(ctx, W, H, tod, ox):
    """Tường đỏ có lỗ châu mai nối các công trình, chạy hết chiều ngang."""
    gy = H * 0.80
    top = H * 0.50
    _rect(ctx, -20, top, W + 40, gy - top - H * 0.035, _lit(RED, tod, 0.92), lw=1.6)
    x = -40 - ox % (W * 0.07)
    while x < W + 40:
        _rect(ctx, x, top - H * 0.02, W * 0.035, H * 0.02, _lit(RED, tod, 0.92), lw=1.2)
        x += W * 0.07
    # dải mái nhỏ (hành lang) phía trên tường
    _rect(ctx, -20, top - H * 0.035, W + 40, H * 0.018, _lit(GOLD_D, tod), lw=1.2)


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
            _hall(ctx, cx, gy, W * 0.36, H * 0.30, ROOF_Y, tod, dx, tiers=2)
        elif kind == 1:
            _hall(ctx, cx, gy, W * 0.18, H * 0.16, JADE, tod, dx, tiers=1)
            _cypress(ctx, cx - W * 0.16, gy, H * 0.30, tod)
            _cypress(ctx, cx + W * 0.16, gy, H * 0.26, tod)
        else:
            _hall(ctx, cx, gy, W * 0.26, H * 0.22, JADE, tod, dx, tiers=1)
            _bronze_crane(ctx, cx - W * 0.11, gy, H, tod)


def _cypress(ctx, x, gy, h, tod):
    _shadow(ctx, x + TOD[tod]["shadow"] * 0.6, gy, h * 0.10, h * 0.03, a=0.28)
    ctx.move_to(x, gy - h)
    ctx.curve_to(x + h * 0.22, gy - h * 0.7, x + h * 0.20, gy - h * 0.1, x + h * 0.06, gy)
    ctx.line_to(x - h * 0.06, gy)
    ctx.curve_to(x - h * 0.20, gy - h * 0.1, x - h * 0.22, gy - h * 0.7, x, gy - h)
    ctx.close_path()
    _fill(ctx, _lit(CYP, tod), True, 1.5)


def _bronze_crane(ctx, x, gy, H, tod):
    """Hạc đồng đặt trên đài: thân bầu, cổ dài."""
    _shadow(ctx, x, gy, H * 0.03, H * 0.008, a=0.3)
    _ellipse(ctx, x, gy - H * 0.04, H * 0.025, H * 0.02, _lit(BRONZE, tod), ol=True)
    _poly(ctx, [(x - 3, gy - H * 0.05), (x + 3, gy - H * 0.05),
                (x + 6, gy - H * 0.11), (x - 2, gy - H * 0.12)], _lit(BRONZE, tod), lw=1.0)


# ------------------------------------------------------------ lớp gần: xà, đèn, vạc, lát gạch
def _lantern(ctx, x, y, tod):
    _rect(ctx, x - 1, y - 14, 2, 14, _lit(BRONZE, tod), ol=False)
    _ellipse(ctx, x, y + 6, 9, 13, _lit(RED, tod, 1.1), ol=True, lw=1.2)
    _rect(ctx, x - 6, y - 1, 12, 2, _lit(GOLD, tod), ol=False)


def _near_top(ctx, W, H, tod, shift):
    """Xà đỉnh và cột ở mép trên: chỉ nằm trong dải 0–38% chiều cao."""
    P = W * 0.50
    ox = shift % P
    beam_h = H * 0.07
    top_band = H * 0.38
    for k in range(-1, 4):
        x0 = k * P - ox
        _rect(ctx, x0, 0, P * 1.02, beam_h, _lit(RED_D, tod), lw=2.0)
        _rect(ctx, x0, beam_h * 0.8, P * 1.02, beam_h * 0.2, _lit(GOLD_D, tod), lw=1.0)
        for j in range(4):
            _lantern(ctx, x0 + P * (0.15 + 0.22 * j), beam_h + H * 0.02, tod)
        # cột trụ ở hai mép của mỗi ô, chỉ tới 38% H
        for px in (x0 + 6, x0 + P - 22):
            _rect(ctx, px, beam_h, H * 0.025, top_band - beam_h, _lit(RED, tod), lw=1.8)
            _rect(ctx, px, top_band - H * 0.02, H * 0.025, H * 0.02, _lit(MARBLE, tod), lw=1.0)
    # bóng xà đổ xuống phần trên của các cột (đổ ngược với mặt trời)
    dx = -TOD[tod]["shadow"] * 0.02
    _rect(ctx, 0, beam_h, W, H * 0.02, (0.05, 0.03, 0.02), ol=False)
    _rgba(ctx, (0.05, 0.03, 0.02), 0.18)
    ctx.rectangle(dx, beam_h, W, H * 0.02)
    ctx.fill()


def _near_bottom(ctx, W, H, tod, shift):
    """Lát gạch vuông và lan can/vạc đồng ở mép: để trống giữa 40–90% chiều cao."""
    gy = H * 0.90
    P = W * 0.12
    ox = shift % P
    _rect(ctx, 0, gy, W, H - gy, _lit(STONE, tod, 0.95), lw=0)
    x = -ox
    while x < W + P:
        ctx.move_to(x, gy)
        ctx.line_to(x - W * 0.04, H)
        _rgba(ctx, _shade(_lit(STONE, tod), 0.7), 0.9)
        ctx.set_line_width(1.2)
        ctx.stroke()
        x += P
    for row in range(1, 3):
        yy = gy + (H - gy) * row / 3.0
        ctx.move_to(0, yy)
        ctx.line_to(W, yy)
        _rgba(ctx, _shade(_lit(STONE, tod), 0.75), 0.7)
        ctx.set_line_width(1.0)
        ctx.stroke()
    # vạc đồng hai bên mép dưới
    for vx in (W * 0.05, W * 0.95):
        _shadow(ctx, vx + TOD[tod]["shadow"] * 0.10, H * 0.985, W * 0.05, H * 0.01, a=0.35)
        _ellipse(ctx, vx, H * 0.93, W * 0.035, H * 0.045, _lit(BRONZE, tod), ol=True, lw=2.0)
        _rect(ctx, vx - W * 0.025, H * 0.90, W * 0.05, H * 0.012, _lit(BRONZE, tod, 1.2), lw=1.2)
    # lan can đá ngắn ở rìa trái (không che giữa màn)
    for k in range(4):
        px = W * 0.002 + k * W * 0.022
        _rect(ctx, px, H * 0.80, W * 0.008, H * 0.11, _lit(MARBLE, tod), lw=1.2)
    _rect(ctx, 0, H * 0.79, W * 0.10, H * 0.015, _lit(MARBLE_D, tod), lw=1.2)


def _near(ctx, W, H, tod, shift):
    # bóng đổ của xà xuống lát gạch (nhẹ, theo hướng nắng)
    _near_top(ctx, W, H, tod, shift)
    _near_bottom(ctx, W, H, tod, shift)


# ------------------------------------------------------------ điểm vào
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC76. Khung W x H pixel.
    layer: sky | far | mid | near | all. cam_x: độ lệch máy quay (m).
    tod: dawn | morning | noon | dusk | night."""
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
