# -*- coding: utf-8 -*-
"""V01 - Giáo đồng (cán dài, mũi đồng lá). Vẽ bằng cairo theo kiểu cắt giấy.
Gốc (0,0) = chỗ cầm tay; giáo nằm ngang, mũi hướng sang phải. 100 đơn vị = 1,8 m.
Nguồn sáng: phía trên-trái. Mặt tối đổ về phía dưới-phải. Bóng đổ mềm, nhiều lớp."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "V01", "ten": "Giáo đồng", "length_m": 2.3, "kind": "weapon"}

TAU = math.tau
SHAFT_BACK = -38.0      # đuôi cán (sau tay cầm)
SOCKET_X = 40.0         # đầu cán / bắt đầu đầu tra
BLADE_X = 52.0          # gốc lưỡi
TIP_X = 90.0            # mũi giáo
BRONZE = (0.72, 0.52, 0.24)
BRONZE_HI = (1.0, 0.95, 0.72)
BRONZE_DK = (0.30, 0.16, 0.05)
WOOD = (0.50, 0.33, 0.18)
SHADOW_RGB = (0.05, 0.03, 0.02)
SHADOW_STEP = 0.008


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _grad3(y0, y1, hi, mid, lo):
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgb(0.0, *hi)
    g.add_color_stop_rgb(0.5, *mid)
    g.add_color_stop_rgb(1.0, *lo)
    return g


def _pose(anim, ph):
    """Trả về (góc xoay độ, tịnh tiến dọc trục, nhấp nhô)."""
    s = math.sin(TAU * ph)
    if anim in ("walk", "run", "carry"):          # khiêng nghiêng lên
        return -52.0 + 3.0 * s, 0.0, 1.5 * abs(s)
    if anim == "sweep":                            # gạt: quét ngang
        if ph < 0.5:
            a = -30.0 + 55.0 * (ph / 0.5)
        else:
            a = 25.0 - 25.0 * min(1.0, (ph - 0.5) / 0.5)
        return a, 0.0, 0.0
    if anim in ("attack", "thrust"):               # đâm: tiến ra rồi thu về
        k = math.sin(math.pi * ph / 0.55) if ph < 0.55 else 0.0
        return 0.0, 24.0 * k, 0.0
    return 2.0 * s, 0.0, 0.0                       # idle: đứng cầm, đung đưa nhẹ


def _xf(ctx, ang, push, bob, dx=0.0, dy=0.0):
    ctx.translate(dx, dy - bob)
    ctx.rotate(math.radians(ang))
    ctx.translate(push, 0)


def _shaft_path(ctx, broken):
    x0 = SHAFT_BACK
    x1 = 14.0 if broken else SOCKET_X
    hw = 2.3
    if broken:
        pts = [(x0, -hw), (x1 - 4, -hw), (x1, -hw + 1.4), (x1 - 2.5, -0.4),
               (x1 + 1.0, hw - 1.2), (x1 - 3.0, hw), (x0, hw)]
    else:
        pts = [(x0, -hw), (x1, -hw), (x1, hw), (x0, hw)]
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _socket_path(ctx):
    ctx.move_to(SOCKET_X, -3.6)
    ctx.line_to(BLADE_X, -4.6)
    ctx.line_to(BLADE_X, 4.6)
    ctx.line_to(SOCKET_X, 3.6)
    ctx.close_path()


def _blade_path(ctx):
    ctx.move_to(BLADE_X, -6.5)
    ctx.curve_to(BLADE_X + 14, -8.5, BLADE_X + 28, -4.0, TIP_X, 0.0)
    ctx.curve_to(BLADE_X + 28, 4.0, BLADE_X + 14, 8.5, BLADE_X, 6.5)
    ctx.close_path()


def _shadow_shapes(ctx, broken):
    _shaft_path(ctx, broken)
    ctx.fill()
    if not broken:
        _socket_path(ctx)
        ctx.fill()
        _blade_path(ctx)
        ctx.fill()


def _shadow(ctx, ang, push, bob, broken, lift):
    """Bóng đổ mềm gắn sát mặt đất: lệch nhỏ theo hướng ánh sáng,
    giáo càng dựng đứng thì bóng càng xa và loãng."""
    base_x = 4.0 + 3.0 * lift
    base_y = 6.0 + 5.0 * lift
    fade = 1.0 - 0.5 * lift
    for k in range(3):                     # 3 vòng: lõi đậm -> mép nhạt
        r = 0.6 + 1.2 * k
        a = SHADOW_STEP * fade * (1.6 if k == 0 else (1.0 if k == 1 else 0.5))
        for j in range(8):
            t = TAU * j / 8.0
            ctx.save()
            _xf(ctx, ang, push, bob, base_x + r * math.cos(t), base_y + r * math.sin(t))
            _c(ctx, SHADOW_RGB, a)
            _shadow_shapes(ctx, broken)
            ctx.restore()
    # bóng tiếp xúc (AO) đậm dưới điểm cầm và dưới đầu tra: neo vật xuống nền
    if lift < 0.7:
        for (cx, cy, rr, aa) in ((2.0, 3.0, 4.0, 0.22), (SOCKET_X + 4, 2.5, 3.5, 0.14)):
            ctx.save()
            _xf(ctx, ang, push, bob, cx, cy)
            ctx.arc(0, 0, rr, 0, TAU)
            _c(ctx, SHADOW_RGB, aa * (1.0 - lift))
            ctx.fill()
            ctx.restore()


def _fill_outline(ctx, src, lw=1.6):
    ctx.set_source(src)
    ctx.fill_preserve()
    ctx.set_line_width(lw)
    _c(ctx, OUTLINE)
    ctx.stroke()


def _clip_lower(ctx, path_fn, fill_rgb, alpha=0.55, y_split=0.0, x0=-60, x1=120):
    """Tô mặt tối (nửa dưới, đối diện nguồn sáng) của một hình."""
    ctx.save()
    path_fn(ctx)
    ctx.clip()
    ctx.rectangle(x0, y_split, x1 - x0, 40)
    _c(ctx, fill_rgb, alpha)
    ctx.fill()
    ctx.restore()


def _flames(ctx, ph, burning_k):
    """Lửa bùng quanh mũi và gốc lưỡi khi state=burning."""
    for i in range(5):
        flick = math.sin(TAU * ph * 3 + i * 1.7)
        x = BLADE_X + 8 + i * 8.0 + 0.8 * flick
        y = -6.0 - (i % 2) * 3.0 - 1.5 * flick
        r = (6.0 - i * 0.9) * (0.85 + 0.15 * burning_k)
        col = mix((1.0, 0.85, 0.25), (0.90, 0.22, 0.04), i / 4.0)
        _circle(ctx, x, y, max(1.6, r), col, outline=False)
    _circle(ctx, TIP_X + 3, -1.0 + 1.0 * math.sin(TAU * ph * 2), 3.5, (1.0, 0.95, 0.7), outline=False)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    kit = kit or {}
    ang, push, bob = _pose(anim, ph)
    broken = state == "broken"
    burning = state == "burning"
    lift = max(0.0, -math.sin(math.radians(ang)))   # giáo càng dựng đứng càng nổi cao

    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    red = hex2rgb(kit.get("mau_co", "#B71C1C"))
    cord = shade(hex2rgb(kit.get("mau_giap", "#5D4037")), 0.8)
    bronze = mix(BRONZE, trim, 0.25)
    wood = (0.24, 0.15, 0.08) if burning else WOOD
    sway = 3.0 * math.sin(TAU * ph + 0.7)
    tx = 6.0 if broken else SOCKET_X + 6.0       # vị trí buộc tua

    # 1) bóng đổ mềm sát nền
    _shadow(ctx, ang, push, bob, broken, lift)

    # 2) thân giáo
    ctx.save()
    _xf(ctx, ang, push, bob)

    # cán gỗ: dải sáng rõ cạnh trên, mặt tối cạnh dưới, viền sáng 1px
    _shaft_path(ctx, broken)
    g = _grad3(-2.3, 2.3, mix(wood, (1, 0.92, 0.72), 0.45), wood, shade(wood, 0.40))
    _fill_outline(ctx, g, 1.5)
    _clip_lower(ctx, lambda c: _shaft_path(c, broken), (0.06, 0.03, 0.01), 0.50, 0.4, -40, 16)
    _seg(ctx, (SHAFT_BACK + 3, -1.6), (SOCKET_X - 3, -1.6), 0.8, (1.0, 0.90, 0.70), outline=False)
    _seg(ctx, (SHAFT_BACK + 6, 0.5), (SOCKET_X - 8, 0.6), 0.6, shade(wood, 0.55), outline=False)
    _seg(ctx, (SHAFT_BACK + 12, 1.6), (SOCKET_X - 14, 1.7), 0.6, shade(wood, 0.5), outline=False)

    # dây quấn tay cầm (mặt sáng/tối)
    _poly(ctx, [(-10, -2.9), (10, -2.9), (10, 2.9), (-10, 2.9)], cord, outline=False)
    for i in range(7):
        x = -9 + i * 2.8
        _seg(ctx, (x, -2.7), (x + 1.8, 2.7), 1.0, shade(cord, 0.55), outline=False)
    _seg(ctx, (-10, -2.6), (10, -2.6), 0.7, shade(cord, 1.35), outline=False)
    _seg(ctx, (-10, 1.8), (10, 1.8), 1.0, shade(cord, 0.40), outline=False)

    if not broken:
        # đầu tra bằng đồng: gradient + mặt tối dưới
        _socket_path(ctx)
        g = _grad3(-4.6, 4.6, mix(bronze, (1, 0.97, 0.8), 0.55), bronze, shade(bronze, 0.40))
        _fill_outline(ctx, g, 1.4)
        _clip_lower(ctx, _socket_path, (0.04, 0.02, 0.01), 0.55, 1.2, SOCKET_X - 2, BLADE_X + 2)
        # hai đai đồng: rãnh tối đậm + gờ sáng bề ngang để đọc ở cỡ nhỏ
        for x in (SOCKET_X + 2.5, BLADE_X - 2.0):
            _seg(ctx, (x, -4.8), (x, 4.8), 2.4, BRONZE_DK, outline=False)
            _seg(ctx, (x - 0.9, -4.0), (x - 0.9, 3.6), 1.1, BRONZE_HI, outline=False)

        # lưỡi lá đồng: gradient mạnh + mặt tối nửa dưới
        _blade_path(ctx)
        g = _grad3(-8.5, 8.5, mix(bronze, (1, 0.98, 0.85), 0.65), bronze, shade(bronze, 0.35))
        _fill_outline(ctx, g, 1.8)
        _clip_lower(ctx, _blade_path, (0.18, 0.09, 0.03), 0.62, 0.8, BLADE_X - 2, TIP_X + 2)
        # sống lưỡi: đường tối giữa + vệt sáng trên
        _seg(ctx, (BLADE_X + 3, 0.2), (TIP_X - 6, 0.1), 1.5, BRONZE_DK, outline=False)
        _seg(ctx, (BLADE_X + 3, -1.1), (TIP_X - 8, -0.9), 0.9, BRONZE_HI, outline=False)
        # viền sáng cạnh trên (nguồn sáng trên-trái) và viền tối cạnh dưới
        ctx.move_to(BLADE_X + 3, -5.6)
        ctx.curve_to(BLADE_X + 15, -7.5, BLADE_X + 26, -3.8, TIP_X - 3, -0.6)
        ctx.set_line_width(1.4)
        _c(ctx, (1.0, 0.98, 0.88), 0.95)
        ctx.stroke()
        ctx.move_to(BLADE_X + 6, 5.4)
        ctx.curve_to(BLADE_X + 17, 7.2, BLADE_X + 27, 4.0, TIP_X - 4, 0.8)
        ctx.set_line_width(1.0)
        _c(ctx, BRONZE_DK, 0.9)
        ctx.stroke()

    # tua đỏ buộc dưới đầu tra (hoặc ở đầu gãy), mặt sáng/tối
    wrap_h = 4.4
    _poly(ctx, [(tx - 3, -wrap_h), (tx + 3, -wrap_h), (tx + 3, wrap_h), (tx - 3, wrap_h)], red, lw=1.2)
    streamer = [(tx - 3, wrap_h - 0.5), (tx + 3, wrap_h - 0.5),
                (tx + 5 + sway, 22.0), (tx + 1 + 0.6 * sway, 25.0), (tx - 1 + 0.4 * sway, 19.0)]
    _poly(ctx, streamer, shade(red, 0.95), lw=1.2)
    _seg(ctx, (tx - 1.2, 4.5), (tx - 1.2 + 0.6 * sway, 19.0), 1.0,
         mix(red, (1, 0.8, 0.6), 0.35), outline=False)
    _seg(ctx, (tx + 1.5 + 0.5 * sway, 6.0), (tx + 3.5 + 0.9 * sway, 20.0), 1.0,
         shade(red, 0.55), outline=False)

    if burning:
        _flames(ctx, ph, 1.0)

    ctx.restore()
