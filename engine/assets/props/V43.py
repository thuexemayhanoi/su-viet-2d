# -*- coding: utf-8 -*-
"""V43 - Loa truyền (đạo cụ chỉ huy, thời Tây Sơn, trận Hà Hồi 1789).
Kiểu cắt giấy 2D, vẽ bằng cairo. Gốc tọa độ = chỗ tay cầm. Hướng sang phải.
100 đơn vị = 1,8 m. Không chữ Latin, không đọc file, không random toàn cục.
Ánh sáng: nguồn từ trên-trái. Mặt sáng ở trên/trái, mặt tối ở dưới/phải, bóng lệch xuống-phải."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "V43", "ten": "Loa truyền", "length_m": 0.7, "kind": "prop"}

TAU = math.tau
WOOD = (0.42, 0.28, 0.16)
WOOD_HI = (0.66, 0.50, 0.33)
WOOD_LO = (0.20, 0.12, 0.06)
BRASS = (0.80, 0.63, 0.28)
LIGHT = (1.0, 0.97, 0.88)
DARK_MOUTH = (0.12, 0.08, 0.06)
CRACK = (0.10, 0.06, 0.04)
SHADOW_RGB = (0.10, 0.06, 0.03)
AXIS_Y = -6.0                 # trục phễu cao hơn điểm cầm
X_MOUTH, X_BELL = -6.0, 34.0  # đầu miệng và miệng loa (dọc trục)
R_MOUTH, R_BELL = 3.6, 11.5   # bán kính hai đầu


def _radius(x):
    t = (x - X_MOUTH) / (X_BELL - X_MOUTH)
    return R_MOUTH + (R_BELL - R_MOUTH) * t


def _fill(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _disc(ctx, x, y, r, rgb, a=1.0):
    ctx.new_path()
    ctx.arc(x, y, r, 0, TAU)
    _fill(ctx, rgb, a)
    ctx.fill()


def _ell(ctx, cx, cy, rx, ry, rgb, outline=True, lw=1.8):
    """Elip (miệng loa, vành, mặt lõm)."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.new_path()
    ctx.arc(0, 0, 1.0, 0, TAU)
    ctx.restore()
    _fill(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _fill(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _shadow(ctx, tilt):
    """Bóng đổ nhiều lớp, đậm dần về trong, lệch xuống-phải theo ánh sáng từ trên-trái.
    Thêm bóng tiếp xúc dưới tay cầm để đạo cụ không lơ lửng."""
    for grow, a, dx, dy in ((4.5, 0.10, 8.0, 9.0), (2.8, 0.15, 6.2, 7.0),
                            (1.4, 0.22, 4.6, 5.4), (0.4, 0.30, 3.4, 4.0)):
        ctx.save()
        ctx.translate(dx, dy)
        ctx.new_path()
        ctx.rectangle(-3.2 - grow * 0.4, AXIS_Y, 6.4 + grow * 0.8, 16.0 + grow * 0.5)
        _fill(ctx, SHADOW_RGB, a)
        ctx.fill()
        ctx.translate(0, AXIS_Y)
        ctx.rotate(tilt)
        ctx.new_path()
        ctx.move_to(X_MOUTH - grow * 0.4, -R_MOUTH - grow)
        ctx.line_to(X_BELL + grow * 0.5, -R_BELL - grow)
        ctx.line_to(X_BELL + grow * 0.5, R_BELL + grow)
        ctx.line_to(X_MOUTH - grow * 0.4, R_MOUTH + grow)
        ctx.close_path()
        _fill(ctx, SHADOW_RGB, a)
        ctx.fill()
        ctx.restore()
    # bóng tiếp xúc: ellipse tối ngay dưới tay cầm và phần thân phễu
    _ell(ctx, 4.0, 19.0, 9.0, 2.2, SHADOW_RGB, outline=False)
    _fill(ctx, SHADOW_RGB, 0.22)
    ctx.new_path(); ctx.arc(4.0, 19.0, 9.0, 0, TAU); ctx.fill()


def _handle(ctx, cloth, trim):
    """Ống cầm: thân gỗ có vân, cổ gỗ nối phễu, quấn vải và dây đeo."""
    _poly(ctx, [(-3.4, AXIS_Y + 2.0), (3.4, AXIS_Y + 2.0), (3.6, 9.0), (-3.6, 9.0)], WOOD, lw=2.0)
    _seg(ctx, (-2.4, AXIS_Y + 3.0), (-2.4, 8.0), 1.8, WOOD_HI, outline=False)
    _seg(ctx, (-3.0, AXIS_Y + 3.5), (-3.0, 7.5), 0.8, LIGHT, outline=False)   # viền sáng cạnh trái
    _seg(ctx, (2.2, AXIS_Y + 3.0), (2.2, 8.0), 2.0, WOOD_LO, outline=False)
    _seg(ctx, (-0.6, AXIS_Y + 3.0), (-0.6, 8.0), 0.5, shade(WOOD, 0.7), outline=False)
    # cổ gỗ đỡ phễu
    _poly(ctx, [(-4.6, AXIS_Y - 1.0), (4.6, AXIS_Y - 1.0), (4.6, AXIS_Y + 2.4), (-4.6, AXIS_Y + 2.4)],
          shade(WOOD, 1.1), lw=1.4)
    _seg(ctx, (-3.6, AXIS_Y - 0.2), (-3.6, AXIS_Y + 1.8), 1.0, LIGHT, outline=False)
    # vải quấn có nếp gấp
    _poly(ctx, [(-4.0, 2.0), (4.0, 2.0), (4.0, 6.2), (-4.0, 6.2)], cloth, lw=1.3)
    _seg(ctx, (-2.3, 2.6), (-2.3, 5.8), 1.1, mix(cloth, LIGHT, 0.35), outline=False)
    _seg(ctx, (2.7, 2.6), (2.7, 5.8), 1.4, shade(cloth, 0.55), outline=False)
    _seg(ctx, (0.2, 2.2), (-0.4, 6.0), 0.5, shade(cloth, 0.7), outline=False)
    _seg(ctx, (0, 6.2), (0, 2.0), 0.8, trim, outline=False)
    # đáy tay cầm (nắp gỗ)
    _ell(ctx, 0, 9.0, 3.8, 1.2, shade(WOOD, 0.8), lw=1.2)
    # dây đeo cong xuống, tua vàng
    ctx.new_path()
    ctx.move_to(0, 9.5)
    ctx.curve_to(1.0, 10.8, 3.2, 12.2, 1.9, 15.2)
    ctx.set_line_width(2.4)
    _fill(ctx, OUTLINE)
    ctx.stroke_preserve()
    ctx.set_line_width(1.1)
    _fill(ctx, cloth)
    ctx.stroke()
    for dx in (-0.9, 0.0, 0.9):
        _seg(ctx, (1.9, 15.2), (1.9 + dx, 17.4), 0.8, trim, outline=False)
    _disc(ctx, 1.9, 15.2, 1.2, trim)


def _cone(ctx, body, trim, state):
    """Phễu loa trong khung đã xoay. Gradient trụ: dải sáng rõ trên-trái, bóng tối dưới-phải."""
    pts = [(X_MOUTH, -R_MOUTH), (X_BELL, -R_BELL), (X_BELL, R_BELL), (X_MOUTH, R_MOUTH)]
    grad = cairo.LinearGradient(0, -R_BELL, 0, R_BELL)
    grad.add_color_stop_rgb(0.0, *mix(body, LIGHT, 0.75))
    grad.add_color_stop_rgb(0.22, *mix(body, LIGHT, 0.40))
    grad.add_color_stop_rgb(0.60, *body)
    grad.add_color_stop_rgb(1.0, *shade(body, 0.25))
    ctx.new_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source(grad)
    ctx.fill_preserve()
    _fill(ctx, OUTLINE)
    ctx.set_line_width(2.2)
    ctx.stroke()
    # vân gỗ/kim loại dọc thân
    for f in (-0.35, 0.15, 0.55):
        _seg(ctx, (X_MOUTH + 4, f * _radius(X_MOUTH + 4)), (X_BELL - 5, f * _radius(X_BELL - 5)),
             0.6, shade(body, 0.7), outline=False)
    # dải phản quang sắc nét trên cạnh trên (ánh sáng từ trên-trái)
    _seg(ctx, (X_MOUTH + 3, -R_MOUTH + 0.8), (X_BELL - 4, -R_BELL + 1.4), 3.0,
         mix(body, LIGHT, 0.92), outline=False)
    _seg(ctx, (X_MOUTH + 5, -R_MOUTH + 1.4), (X_BELL - 8, -R_BELL + 2.6), 1.0,
         LIGHT, outline=False)
    # cạnh tối dưới-phải
    _seg(ctx, (X_MOUTH + 3, R_MOUTH - 0.8), (X_BELL - 4, R_BELL - 1.2), 2.6,
         shade(body, 0.35), outline=False)
    # đai viền vàng và đinh tán
    for x in (2.0, 20.0):
        r1, r2 = _radius(x), _radius(x + 3.6)
        _poly(ctx, [(x, -r1 - 1.6), (x + 3.6, -r2 - 1.6), (x + 3.6, r2 + 1.6), (x, r1 + 1.6)], trim, lw=1.3)
        _seg(ctx, (x + 1.0, -r1 - 0.9), (x + 1.0, -r1 + 1.4), 1.2, LIGHT, outline=False)
        _seg(ctx, (x + 2.8, r1 - 0.2), (x + 2.8, r1 + 1.2), 0.9, shade(trim, 0.45), outline=False)
        _disc(ctx, x + 1.8, r1 * 0.25, 0.9, shade(trim, 0.55))
    # đầu miệng (ống thổi)
    _ell(ctx, X_MOUTH, 0, 1.8, R_MOUTH + 0.8, shade(BRASS, 0.8), lw=1.4)
    _disc(ctx, X_MOUTH - 0.5, 0, 2.2, (0.15, 0.10, 0.07))
    # vành miệng loa: vành sáng ngoài, lõm tối trong
    _ell(ctx, X_BELL, 0, 3.4, R_BELL + 0.9, trim, lw=1.9)
    _ell(ctx, X_BELL + 0.5, 0, 2.7, R_BELL - 1.6, DARK_MOUTH, outline=False)
    _ell(ctx, X_BELL + 0.3, 1.0, 2.3, R_BELL - 2.6, (0.20, 0.14, 0.10), outline=False)
    _ell(ctx, X_BELL - 1.0, -3.8, 1.3, 2.6, mix(trim, LIGHT, 0.75), outline=False)
    if state == "broken":
        p1 = (8, -_radius(8) * 0.8)
        p2 = (12, 0.0)
        p3 = (15, _radius(15) * 0.6)
        _seg(ctx, p1, p2, 1.7, CRACK, outline=False)
        _seg(ctx, p2, p3, 1.7, CRACK, outline=False)


def _waves(ctx, ph):
    """Sóng âm phát từ miệng loa: ba vòng lan ra và mờ dần."""
    cx = X_BELL + 4
    for i in range(3):
        k = (ph * 2 + i / 3.0) % 1.0
        r = 14 + 24 * k
        a = 0.85 * (1 - k)
        ctx.set_line_cap(1)
        ctx.new_path()
        ctx.arc(cx, 0, r, -0.6, 0.6)
        ctx.set_line_width(4.2)
        _fill(ctx, OUTLINE, 0.5 * a)
        ctx.stroke()
        ctx.new_path()
        ctx.arc(cx, 0, r, -0.6, 0.6)
        ctx.set_line_width(2.2)
        _fill(ctx, (1.0, 0.88, 0.45), a)
        ctx.stroke()


def _smoke_and_embers(ctx, ph):
    """Khói bốc lên và tàn lửa khi loa cháy (trong khung loa)."""
    for i in range(4):
        k = (ph + i / 4.0) % 1.0
        x = X_BELL + 3 + 5 * math.sin(TAU * (k + 0.25 * i))
        y = -R_BELL - 2 - 34 * k
        r = 3 + 9 * k
        _disc(ctx, x, y, r, (0.35, 0.33, 0.32), 0.5 * (1 - k))
    for i in range(3):
        flick = 0.5 + 0.5 * math.sin(TAU * ph * 2 + i * 2.1)
        _disc(ctx, 6 + i * 9, 1.0, 1.2 + flick, (1.0, 0.5, 0.1), 0.8 * flick)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ loa truyền. Gốc = chỗ cầm; hướng sang phải; 100 đơn vị = 1,8 m.
    state: normal | burning | broken. anim: idle | call (gọi hàng)."""
    kit = kit or {}
    if state not in ("normal", "burning", "broken"):
        state = "normal"
    # đồng thau giữ độ sáng; chỉ pha nhẹ màu giáp để hợp bộ quân phục
    body = mix(BRASS, hex2rgb(kit.get("mau_giap", "#5D4037")), 0.20)
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    ph = ph % 1.0
    s = math.sin(TAU * ph)

    tilt = -0.12
    if anim == "call":
        tilt += 0.05 * s
    if state == "broken":
        tilt = 0.35
    if state == "burning":
        body = mix(body, (0.10, 0.05, 0.02), 0.45)

    ctx.save()
    _shadow(ctx, tilt)
    _handle(ctx, cloth, trim)
    ctx.save()
    ctx.translate(0, AXIS_Y)
    ctx.rotate(tilt)
    _cone(ctx, body, trim, state)
    if anim == "call" and state != "broken":
        _waves(ctx, ph)
    if state == "burning":
        _smoke_and_embers(ctx, ph)
    ctx.restore()
    ctx.restore()
