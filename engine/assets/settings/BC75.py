# -*- coding: utf-8 -*-
"""BC75 - Kinh đô nhà Minh (preset palace, nội cảnh, phim P33, P44).
Bối cảnh cắt giấy 2D bằng cairo: tường đỏ điện, mái lưu ly vàng, bục đá trắng, cây thông.
Một nguồn sáng chính theo giờ (SUN); mặt đối diện nắng tối, bóng đổ lên sân.
Chỉ dùng math và cairo. Không đọc file, không mạng, không random toàn cục."""
import math
import cairo

META = {"id": "BC75", "ten": "Kinh đô nhà Minh", "layers": ["sky", "far", "mid", "near"]}

OUTLINE = (0.10, 0.07, 0.05)
PARALLAX = {"sky": 0.02, "far": 0.05, "mid": 0.25, "near": 1.0}
RED = (0.62, 0.13, 0.10)
RED_LIT = (0.74, 0.18, 0.13)
GOLD = (0.88, 0.66, 0.22)
ROOF = (0.93, 0.72, 0.20)
MARBLE = (0.90, 0.88, 0.82)
PINE = (0.18, 0.34, 0.22)
PINE_D = (0.11, 0.22, 0.14)
HILL_FAR = (0.60, 0.67, 0.72)
CLOUD = (0.97, 0.97, 0.98)
TRUNK = (0.30, 0.20, 0.12)
BRONZE = (0.42, 0.32, 0.18)

SKY = {
    "dawn": ((0.42, 0.40, 0.62), (0.98, 0.74, 0.56)),
    "morning": ((0.52, 0.74, 0.93), (0.92, 0.95, 0.98)),
    "noon": ((0.38, 0.66, 0.95), (0.80, 0.90, 1.00)),
    "dusk": ((0.33, 0.24, 0.46), (0.96, 0.52, 0.30)),
    "night": ((0.03, 0.04, 0.11), (0.11, 0.13, 0.25)),
}
AMB = {
    "dawn": (0.86, 0.80, 0.84), "morning": (1.0, 1.0, 1.0), "noon": (1.04, 1.03, 1.0),
    "dusk": (0.85, 0.70, 0.66), "night": (0.42, 0.48, 0.70),
}
SUN = {
    "dawn": (0.10, 0.62), "morning": (0.28, 0.30), "noon": (0.50, 0.08),
    "dusk": (0.90, 0.58), "night": (0.72, 0.18),
}
SHADOW_LEN = {"dawn": 1.7, "morning": 1.1, "noon": 0.45, "dusk": 1.6, "night": 0.3}


# ---------------------------------------------------------------- tiện ích
def _h(i, k):
    """hàm băm xác định trong [0, 1)."""
    v = math.sin(i * 12.9898 + k * 78.233) * 43758.5453
    return v - math.floor(v)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _mul(rgb, tod, k=1.0):
    a = AMB.get(tod, AMB["morning"])
    return (min(1.0, rgb[0] * a[0] * k), min(1.0, rgb[1] * a[1] * k), min(1.0, rgb[2] * a[2] * k))


def _dark(rgb, f=0.72):
    return (rgb[0] * f, rgb[1] * f, rgb[2] * f)


def _mix(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


def _poly(ctx, pts, rgb, lw=2.0, outline=True):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _rect(ctx, x, y, w, h, rgb, lw=2.0, outline=True):
    _poly(ctx, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], rgb, lw, outline)


def _circle(ctx, x, y, r, rgb, outline=False, lw=1.5):
    ctx.arc(x, y, r, 0, math.tau)
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _glow(ctx, x, y, r, rgb, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, rgb[0], rgb[1], rgb[2], a)
    g.add_color_stop_rgba(1, rgb[0], rgb[1], rgb[2], 0.0)
    ctx.set_source(g)
    ctx.arc(x, y, r, 0, math.tau)
    ctx.fill()


def _ground_shadow(ctx, x, gy, w, tod):
    """bóng đổ dẹt trên đất, dài theo độ thấp của nắng."""
    L = SHADOW_LEN.get(tod, 1.0)
    ctx.save()
    ctx.translate(x, gy)
    ctx.scale(max(0.2, w * (0.5 + 0.5 * L)), w * 0.12)
    ctx.arc(0, 0, 1, 0, math.tau)
    ctx.restore()
    _c(ctx, (0.05, 0.03, 0.02), 0.26 if tod != "night" else 0.12)
    ctx.fill()


# ---------------------------------------------------------------- bầu trời & mây
def _cloud(ctx, cx, cy, s, rgb):
    """mây cắt giấy: cụm vòng tròn có viền dưới phẳng và viền nâu mỏng."""
    lobes = ((0, 0, 1.0), (1.05, -0.35, 0.8), (-1.0, 0.1, 0.7), (0.45, -0.75, 0.62))
    ctx.new_path()
    for dx, dy, r in lobes:
        ctx.arc(cx + dx * s, cy + dy * s, r * s, 0, math.tau)
    _c(ctx, rgb)
    ctx.fill_preserve()
    ctx.set_line_width(1.2)
    _c(ctx, _dark(rgb, 0.55), 0.6)
    ctx.stroke()
    # cắt đáy phẳng bằng nền trời (vẽ lại phần dưới bằng màu nền đã làm mờ)
    _rect(ctx, cx - 2.2 * s, cy + 0.45 * s, 4.4 * s, 0.6 * s, _dark(rgb, 0.92), 0, False)


def _sky(ctx, W, H, t, off, tod):
    top, bot = SKY[tod]
    g = cairo.LinearGradient(0, 0, 0, H * 0.75)
    g.add_color_stop_rgb(0, *top)
    g.add_color_stop_rgb(1, *bot)
    ctx.rectangle(0, 0, W, H)
    ctx.set_source(g)
    ctx.fill()
    sx, sy = SUN[tod][0] * W, SUN[tod][1] * H
    if tod == "night":
        for i in range(40):
            tw = 0.55 + 0.45 * math.sin(t * 2.0 + i * 1.7)
            ctx.arc(_h(i, 1) * W, _h(i, 2) * H * 0.5, 1.0 + _h(i, 3) * 0.8, 0, math.tau)
            ctx.set_source_rgba(1, 1, 0.92, 0.4 + 0.5 * tw)
            ctx.fill()
        _glow(ctx, sx, sy, H * 0.14, (0.75, 0.80, 1.0), 0.35)
        _circle(ctx, sx, sy, H * 0.035, (0.96, 0.95, 0.85))
    else:
        sun_c = (1.0, 0.70, 0.42) if tod in ("dawn", "dusk") else (1.0, 0.92, 0.66)
        _glow(ctx, sx, sy, H * 0.25, sun_c, 0.45)
        _circle(ctx, sx, sy, H * 0.055, sun_c)
    span = W * 1.6
    cloud_c = _mul(CLOUD, tod)
    for i in range(4):
        cx = ((_h(i, 4) * span + t * 18 + off * 0.02) % span) - W * 0.3
        cy = H * (0.12 + 0.16 * _h(i, 5))
        _cloud(ctx, cx, cy, H * (0.035 + 0.03 * _h(i, 6)), cloud_c)


# ---------------------------------------------------------------- cây thông
def _pine(ctx, x, gy, h, tod, dark=False):
    """thông cắt giấy: thân nâu và 3 tầng tán xếp dần, đổ bóng về phía đối nắng."""
    base = PINE_D if dark else PINE
    col = _mul(base, tod)
    w = h * 0.42
    _rect(ctx, x - h * 0.02, gy - h * 0.12, h * 0.04, h * 0.12, _mul(TRUNK, tod), 1.0)
    for k in range(3):
        ty = gy - h * 0.10 - k * h * 0.27
        tw = w * (1 - 0.26 * k)
        _poly(ctx, [(x - tw / 2, ty), (x + tw / 2, ty), (x + tw * 0.08, ty - h * 0.34), (x - tw * 0.08, ty - h * 0.34)],
              col, lw=1.6)
    _poly(ctx, [(x - w * 0.02, gy - h * 0.1), (x + w * 0.15, gy - h * 0.1), (x + w * 0.02, gy - h * 0.82)],
          _dark(col, 0.82), lw=0, outline=False)


def _pine_row(ctx, x0, gy, W, H, tod, n, seed, size, dark=False):
    for i in range(n):
        x = x0 + (i + 0.6 * _h(i, seed)) * W * 0.11
        h = H * size * (0.8 + 0.4 * _h(i, seed + 7))
        _pine(ctx, x, gy, h, tod, dark=(dark or i % 2 == 1))


# ---------------------------------------------------------------- kiến trúc
def _roof(ctx, x, yb, w, rh, eave, tod):
    rc = _mul(ROOF, tod)
    pts = [(x - eave, yb - 2), (x + eave * 0.25, yb - rh * 0.42), (x + w * 0.15, yb - rh),
           (x + w * 0.85, yb - rh), (x + w - eave * 0.25, yb - rh * 0.42), (x + w + eave, yb - 2),
           (x + w + eave * 0.2, yb + 5), (x - eave * 0.2, yb + 5)]
    _poly(ctx, pts, rc, lw=2.2)
    _rect(ctx, x + w * 0.15, yb - rh, w * 0.7, rh * 0.10, _dark(rc, 0.78), 0, False)
    _rect(ctx, x + w * 0.15, yb - rh * 0.97, w * 0.7, 2.0, _mix(rc, (1, 1, 1), 0.35), 0, False)
    for k in range(1, 4):
        yy = yb - rh * (0.2 + 0.2 * k)
        _rect(ctx, x + w * 0.2, yy, w * 0.6, 1.5, _mix(rc, (1, 1, 1), 0.25), 0, False)
    _rect(ctx, x - eave * 0.2, yb, w + eave * 0.4, 5, _dark(rc, 0.7), 1.2)
    for gx in (x + w * 0.15, x + w * 0.85):
        _circle(ctx, gx, yb - rh - 2, 3.5, GOLD, outline=True, lw=1.0)
        # đầu đao cong nhô ra
        _poly(ctx, [(gx, yb - 2), (gx + 6, yb + 4), (gx - 6, yb + 4)], _dark(rc, 0.8), lw=1.0)


def _hall(ctx, x, gy, w, h, tod, sun_right, roof_k=1.0, lit=False, cast=True):
    """điện đỏ: bục 2 bậc trắng, thân đỏ có mặt khuất tối theo hướng nắng, cửa, mái lưu ly."""
    wall = _mul(RED, tod)
    lit_w = _mul(RED_LIT, tod)
    if cast and tod != "night":
        # bóng điện đổ trên sân, dài về phía đối nắng
        dirx = -1 if sun_right else 1
        L = SHADOW_LEN.get(tod, 1.0) * h * 0.55
        _poly(ctx, [(x, gy), (x + w, gy), (x + w + dirx * L, gy + 6), (x + dirx * L, gy + 6)],
              (0.05, 0.03, 0.02), lw=0, outline=False)
    _rect(ctx, x - 8, gy - 6, w + 16, 6, _mul(MARBLE, tod), 1.5)
    _rect(ctx, x - 4, gy - 12, w + 8, 6, _mul(MARBLE, tod, 0.95), 1.5)
    top = gy - 12 - h
    _rect(ctx, x, top, w, h, lit_w if sun_right else wall, 2)
    sw = w * 0.14
    shx = x + w - sw if sun_right else x
    _rect(ctx, shx, top, sw, h, _dark(wall, 0.66), 0, False)
    # cột đỏ hai bên, có điểm sáng mép nắng
    for cx in (x + w * 0.06, x + w * 0.94):
        _rect(ctx, cx - 4, top + 4, 8, h - 8, _mul(RED, tod, 1.18), 1.2)
    dw, dh = w * 0.26, h * 0.52
    door = (0.20, 0.05, 0.04)
    dx = x + (w - dw) / 2
    _rect(ctx, dx, gy - 12 - dh, dw, dh, door, 1.5)
    for k in range(3):
        _circle(ctx, dx + dw * (0.2 + 0.3 * k), gy - 12 - dh * 0.55, 1.6, GOLD)
    if lit:
        _glow(ctx, x + w / 2, gy - 12 - dh * 0.5, h * 0.7, (1.0, 0.75, 0.35), 0.45)
        _rect(ctx, dx + 3, gy - 12 - dh + 4, dw - 6, dh * 0.4, (1.0, 0.8, 0.45), 0, False)
    # thềm bậc giữa
    _rect(ctx, dx - 4, gy - 12, dw + 8, 3, _mul(MARBLE, tod, 1.03), 1.0)
    _roof(ctx, x - 8, top, w + 16, h * 0.5 * roof_k, 22, tod)


def _tower(ctx, x, gy, w, h, rgb):
    tiers = 3
    for i in range(tiers):
        tw = w * (1 - 0.22 * i)
        hh = h / tiers * 0.9
        ty = gy - h * i / tiers
        _poly(ctx, [(x - tw / 2, ty), (x + tw / 2, ty), (x + tw * 0.35, ty - hh), (x - tw * 0.35, ty - hh)],
              rgb, outline=False)
        _rect(ctx, x - tw * 0.55, ty - hh - 2, tw * 1.1, 3, rgb, 0, False)


# ---------------------------------------------------------------- các lớp
def _far(ctx, W, H, off, tod):
    horizon = H * 0.56
    period = W * 1.3
    base = -(off % period)
    fog = _mix(_mul(HILL_FAR, tod), _mul(SKY[tod][1], tod), 0.45)
    for k in (-1, 0, 1, 2):
        x0 = base + k * period
        pts = [(x0, horizon + 10)]
        for j in range(13):
            x = x0 + j * period / 12
            y = horizon - H * (0.10 + 0.07 * math.sin(j * 1.3 + 0.4) + 0.03 * math.sin(j * 2.9))
            pts.append((x, y))
        pts += [(x0 + period, horizon + 10)]
        _poly(ctx, pts, fog, lw=1.2)
        tower_c = _mix(fog, _mul(RED, tod), 0.25)
        for fx, fh, fw in ((0.12, 0.16, 0.035), (0.30, 0.11, 0.03), (0.55, 0.21, 0.045), (0.80, 0.13, 0.032)):
            _tower(ctx, x0 + fx * period, horizon + 4, W * fw, H * fh, tower_c)
        _pine_row(ctx, x0 + period * 0.02, horizon + 6, period, H, tod, 4, 31 + k, 0.12, dark=True)


def _mid(ctx, W, H, off, tod, sun_right):
    wall_top = H * 0.60
    period = W * 1.5
    base = -(off % period)
    lit = tod in ("dusk", "night")
    for k in (-1, 0, 1, 2):
        x0 = base + k * period
        # tường thành đỏ với lỗ châu mai và chân tường tối
        _rect(ctx, x0, wall_top, period, H * 0.12, _mul(RED, tod), 2)
        _rect(ctx, x0, wall_top + H * 0.09, period, H * 0.03, _dark(_mul(RED, tod), 0.7), 0, False)
        for j in range(int(period // 40)):
            _rect(ctx, x0 + j * 40 + 8, wall_top - 8, 16, 8, _mul(RED, tod, 1.1), 1.2)
        # ngọ môn: bệ đá lớn, ba vòm
        gx, gw, gh = x0 + period * 0.08, W * 0.12, H * 0.20
        _rect(ctx, gx, wall_top - gh + 6, gw, gh, _mul(MARBLE, tod), 2)
        for a in range(3):
            ax = gx + gw * (0.2 + 0.3 * a)
            _rect(ctx, ax, wall_top + 6 - H * 0.07, gw * 0.18, H * 0.07, _dark(RED, 0.4), 1.2)
        _hall(ctx, gx + gw * 0.1, wall_top + 6, gw * 0.8, gh * 0.55, tod, sun_right, roof_k=0.9, lit=lit, cast=False)
        # điện chính Thái Hòa
        _hall(ctx, x0 + period * 0.40, wall_top + 6, W * 0.22, H * 0.25, tod, sun_right, roof_k=1.2, lit=lit)
        # điện phụ
        _hall(ctx, x0 + period * 0.76, wall_top + 6, W * 0.13, H * 0.16, tod, sun_right, roof_k=0.9, lit=lit)
        _pine_row(ctx, x0 + period * 0.22, wall_top + 8, period, H, tod, 2, 5 + k, 0.17)


def _near(ctx, W, H, off, t, tod, sun_right):
    # đèn lồng treo, dây đứng từ mép trên
    lw = W * 0.36
    for i in range(4):
        lx = ((i * lw + off) % (lw * 4)) - W * 0.1
        ly = H * (0.16 + 0.04 * math.sin(t * 1.3 + i))
        ctx.set_line_width(1.2)
        _c(ctx, OUTLINE)
        ctx.move_to(lx, 0)
        ctx.line_to(lx, ly - H * 0.05)
        ctx.stroke()
        if tod in ("dusk", "night"):
            _glow(ctx, lx, ly, H * 0.09, (1.0, 0.60, 0.25), 0.55)
        ctx.save()
        ctx.translate(lx, ly)
        ctx.scale(0.7, 1.0)
        ctx.arc(0, 0, H * 0.045, 0, math.tau)
        ctx.restore()
        _c(ctx, _mul(RED, tod, 1.2))
        ctx.fill_preserve()
        ctx.set_line_width(1.8)
        _c(ctx, OUTLINE)
        ctx.stroke()
        _rect(ctx, lx - 6, ly + H * 0.04, 12, 4, GOLD, 1.0)
        _rect(ctx, lx - 1.5, ly + H * 0.045, 3, H * 0.03, GOLD, 0, False)
        # tua đỏ dưới đèn
        _rect(ctx, lx - 1, ly + H * 0.075, 2, H * 0.03, RED, 0, False)

    # sân đá trắng từ 90% chiều cao, mạch lát đi về phía khán giả
    gy = H * 0.90
    _rect(ctx, 0, gy, W, H - gy, _mul(MARBLE, tod), 0, False)
    pitch = W * 0.14
    for j in range(-1, 10):
        x = j * pitch + (off % pitch)
        ctx.set_line_width(1.5)
        _c(ctx, _dark(_mul(MARBLE, tod), 0.8))
        ctx.move_to(x, gy)
        ctx.line_to(x - W * 0.05, H)
        ctx.stroke()
    ctx.set_line_width(2)
    _c(ctx, _dark(_mul(MARBLE, tod), 0.7))
    ctx.move_to(0, gy + 1)
    ctx.line_to(W, gy + 1)
    ctx.stroke()
    # lan can đồng
    rail_y = gy - H * 0.035
    _rect(ctx, 0, rail_y, W, H * 0.02, _mul(MARBLE, tod), 1.5)
    px = W * 0.06
    for j in range(-1, 14):
        x = j * px + (off % px)
        _rect(ctx, x, rail_y - H * 0.03, px * 0.25, H * 0.03, _mul(MARBLE, tod, 1.02), 1.2)

    # lư đồng: thân tròn, quai, đốm sáng cạnh nắng và khói khi đêm/tối
    for j in range(-1, 3):
        cx = ((j * W * 0.55 + off) % (W * 1.65)) - W * 0.2
        _ground_shadow(ctx, cx + W * 0.02, H * 0.985, W * 0.09, tod)
        _rect(ctx, cx - W * 0.03, H * 0.935, W * 0.06, H * 0.02, BRONZE, 1.8)
        _circle(ctx, cx, H * 0.92, W * 0.035, _mix(BRONZE, GOLD, 0.25), outline=True, lw=1.8)
        _rect(ctx, cx - W * 0.028, H * 0.915, W * 0.056, H * 0.008, _mix(BRONZE, GOLD, 0.5), 0, False)
        if tod in ("dusk", "night"):
            _glow(ctx, cx, H * 0.88, W * 0.05, (1.0, 0.55, 0.2), 0.35)
            _circle(ctx, cx, H * 0.875, W * 0.010 * (0.8 + 0.2 * math.sin(t * 8 + j)), (1.0, 0.7, 0.3))
        # khói bay lên, xác định theo t
        for s in range(3):
            sy = H * (0.86 - 0.04 * s) - (t * 12 + s * 10) % (H * 0.07)
            _circle(ctx, cx + math.sin(t + s) * W * 0.008, sy, W * (0.008 + 0.003 * s),
                    _mix(_mul(CLOUD, tod), (0.5, 0.5, 0.5), 0.3 + 0.1 * s))


# ---------------------------------------------------------------- điểm vào
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    if tod not in SKY:
        tod = "morning"
    px_per_m = W / 12.0
    cam_px = cam_x * px_per_m
    sun_right = SUN[tod][0] > 0.5
    layers = META["layers"] if layer == "all" else [layer]
    for L in layers:
        if L not in PARALLAX:
            continue
        off = cam_px * PARALLAX[L]
        ctx.save()
        if L == "sky":
            _sky(ctx, W, H, t, off, tod)
        elif L == "far":
            _far(ctx, W, H, off, tod)
        elif L == "mid":
            _mid(ctx, W, H, off, tod, sun_right)
        elif L == "near":
            _near(ctx, W, H, off, t, tod, sun_right)
        ctx.restore()
