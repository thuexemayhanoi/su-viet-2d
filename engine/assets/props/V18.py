# -*- coding: utf-8 -*-
"""V18 - Dao găm (engine_type: dagger). Đạo cụ cận chiến, vẽ bằng cairo theo kiểu cắt giấy.

Gốc (0,0) = tâm chỗ cầm tay; lưỡi hướng sang phải. 100 đơn vị = 1,8 m.
Chiều dài thật ~0,35 m; hình vẽ hơi phóng đại (~0,45 m) để chi tiết đọc được ở cỡ nhỏ.
Nguồn sáng chính ở phía trên-trái: mặt trên sáng, mặt dưới tối, bóng đổ lệch xuống-phải."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

TAU = math.tau

META = {"id": "V18", "ten": "Dao găm", "length_m": 0.35, "kind": "weapon"}

STEEL = (0.82, 0.84, 0.88)
STEEL_HI = (1.00, 1.00, 1.00)
STEEL_LO = (0.40, 0.43, 0.48)
STEEL_DARK = (0.22, 0.24, 0.28)
SHADOW_RGB = (0.05, 0.03, 0.02)
LIGHT_DIR = (-0.6, -0.8)  # nguồn sáng từ trên-trái; bóng lệch ngược lại (xuống-phải)

X0 = 6.0          # đầu lưỡi (sau cổ tay bảo vệ)
BLADE_HALF = 2.8  # nửa bề rộng lưỡi ở gốc
BLADE_L = 16.0    # chiều dài lưỡi nguyên vẹn


def _rgba(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _lin(x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for off, rgb in stops:
        g.add_color_stop_rgb(off, rgb[0], rgb[1], rgb[2])
    return g


def _fill_grad(ctx, pts, grad, lw=1.2):
    """Tô đa giác bằng gradient, viền OUTLINE."""
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source(grad)
    ctx.fill_preserve()
    ctx.set_line_width(lw)
    _rgba(ctx, OUTLINE)
    ctx.stroke()


def _blade_pts(broken):
    """Đa giác lưỡi. Trạng thái gãy: lưỡi ngắn, mép tip răng cưa."""
    bh = BLADE_HALF
    if broken:
        L = BLADE_L * 0.45
        return [(X0, -bh), (X0 + L * 0.80, -bh * 0.9), (X0 + L * 0.62, -bh * 0.1),
                (X0 + L, -0.8), (X0 + L * 0.85, bh * 0.5), (X0 + L * 0.95, bh * 0.7), (X0, bh)], L
    L = BLADE_L
    return [(X0, -bh), (X0 + L * 0.70, -bh * 0.95), (X0 + L, 0.0),
            (X0 + L * 0.70, bh * 0.95), (X0, bh)], L


def _body_path(ctx):
    """Đường bao toàn bộ dao (đốc + chuôi + cổ tay + lưỡi) để đổ bóng."""
    ctx.new_sub_path()
    ctx.rectangle(-7.0, -2.6, 10.0, 5.2)
    ctx.new_sub_path()
    ctx.arc(-9.0, 0.0, 2.8, 0, TAU)
    ctx.new_sub_path()
    ctx.rectangle(3.0, -5.2, 3.6, 10.4)
    ctx.new_sub_path()
    ctx.move_to(*_BODY_PTS[0])
    for p in _BODY_PTS[1:]:
        ctx.line_to(*p)
    ctx.close_path()


_BODY_PTS = []


def _shadow(ctx, pts):
    """Bóng đổ nhiều lớp, lệch theo hướng ngược LIGHT_DIR; lớp lõi đậm sát vật thể."""
    global _BODY_PTS
    _BODY_PTS = pts
    ux, uy = -LIGHT_DIR[0], -LIGHT_DIR[1]
    n = math.hypot(ux, uy)
    ux, uy = ux / n, uy / n
    # lớp mềm xa -> lớp lõi gần; alpha tăng dần khi gần vật thể
    for dist, alpha in ((4.6, 0.09), (3.4, 0.14), (2.2, 0.26), (1.1, 0.40)):
        ctx.save()
        ctx.translate(ux * dist, uy * dist)
        _rgba(ctx, SHADOW_RGB, alpha)
        _body_path(ctx)
        ctx.fill()
        ctx.restore()


def _glow(ctx, Le, ph):
    """Quầng lửa phía sau lưỡi (burning), nhấp nháy theo ph."""
    cx = X0 + Le * 0.5
    flick = 0.88 + 0.12 * math.sin(TAU * ph * 2.0)
    for k in range(5):
        r = (30 - k * 5) * flick
        col = mix((1.0, 0.85, 0.30), (1.0, 0.45, 0.08), k / 4.0)
        _rgba(ctx, col, 0.16 + 0.05 * k)
        ctx.arc(cx, 0.0, r, 0, TAU)
        ctx.fill()


def _flames(ctx, Le, ph):
    """Lưỡi lửa mọc trên sống lưỡi (burning): viền tối + lõi vàng để tương phản."""
    for i in range(3):
        bx = X0 + Le * (0.22 + 0.26 * i)
        hgt = 8.0 + 3.0 * abs(math.sin(TAU * ph + i * 1.7))
        tip = (bx + 0.6, -BLADE_HALF - hgt)
        _poly(ctx, [(bx - 2.6, -BLADE_HALF + 0.5), (bx + 2.6, -BLADE_HALF + 0.5), tip],
              (1.0, 0.45, 0.08), outline=True, lw=0.8)
        _poly(ctx, [(bx - 1.3, -BLADE_HALF + 0.5), (bx + 1.3, -BLADE_HALF + 0.5),
                    (bx + 0.3, -BLADE_HALF - hgt * 0.55)], (1.0, 0.92, 0.45), outline=False)


def _dagger_local(ctx, kit, broken, burning, ph):
    cord = hex2rgb(kit.get("mau_ao", "#884422"))
    gold = hex2rgb(kit.get("mau_vien", "#ffcc00"))
    bronze = mix(gold, (0.45, 0.30, 0.10), 0.45)
    bronze_hi = mix(bronze, (1.0, 1.0, 1.0), 0.60)
    bronze_lo = shade(bronze, 0.42)
    cord_hi = mix(cord, (1.0, 1.0, 1.0), 0.45)
    cord_lo = shade(cord, 0.45)
    cord_wrap = shade(cord, 0.60)

    pts, Le = _blade_pts(broken)

    if burning and not broken:
        _glow(ctx, Le, ph)
    _shadow(ctx, pts)

    # --- đốc (pommel): khối cầu đồng với gradient tỏa tròn từ điểm sáng trên-trái
    rg = cairo.RadialGradient(-10.0, -1.3, 0.3, -9.0, 0.0, 2.9)
    rg.add_color_stop_rgb(0.0, *bronze_hi)
    rg.add_color_stop_rgb(0.55, *bronze)
    rg.add_color_stop_rgb(1.0, *bronze_lo)
    ctx.arc(-9.0, 0.0, 2.8, 0, TAU)
    ctx.set_source(rg); ctx.fill_preserve()
    ctx.set_line_width(1.3); _rgba(ctx, OUTLINE); ctx.stroke()
    # rim light cạnh trên-trái của đốc
    ctx.arc(-9.0, 0.0, 2.35, math.radians(205), math.radians(270))
    _rgba(ctx, bronze_hi, 0.9); ctx.set_line_width(0.7); ctx.stroke()

    # --- chuôi: trụ có gradient dọc (sáng ở 1/3 trên, tối ở mép dưới)
    cg = _lin(0, -2.6, 0, 2.6, [(0.0, cord_hi), (0.35, cord), (0.8, cord_lo), (1.0, shade(cord_lo, 0.8))])
    ctx.save()
    ctx.rectangle(-7.0, -2.6, 10.2, 5.2)
    ctx.clip()
    ctx.rectangle(-7.0, -2.6, 10.2, 5.2)
    ctx.set_source(cg); ctx.fill()
    # quấn chéo dây: mỗi vòng là một dải tối mảnh + khe sáng bên cạnh
    step = 1.5
    x = -8.0
    while x < 4.0:
        _seg(ctx, (x, -2.8), (x + 1.8, 2.8), 0.9, cord_wrap, outline=False)
        _seg(ctx, (x + 0.7, -2.8), (x + 2.5, 2.8), 0.35, cord_hi, outline=False)
        x += step
    ctx.restore()
    # khung ngoài chuôi
    ctx.rectangle(-7.0, -2.6, 10.2, 5.2)
    _rgba(ctx, OUTLINE); ctx.set_line_width(1.2); ctx.stroke()

    # --- cổ tay bảo vệ (tsuba): gradient dọc, bevel sáng trên, tối dưới, hai đinh tán
    tg = _lin(0, -5.2, 0, 5.2, [(0.0, bronze_hi), (0.4, bronze), (1.0, bronze_lo)])
    ctx.move_to(3.0, -5.2); ctx.line_to(6.0, -5.2); ctx.line_to(6.6, -4.2)
    ctx.line_to(6.6, 4.2); ctx.line_to(6.0, 5.2); ctx.line_to(3.0, 5.2); ctx.close_path()
    ctx.set_source(tg); ctx.fill_preserve()
    ctx.set_line_width(1.4); _rgba(ctx, OUTLINE); ctx.stroke()
    _seg(ctx, (3.4, -4.4), (5.9, -4.4), 1.0, bronze_hi, outline=False)
    _seg(ctx, (6.3, -3.6), (6.3, 3.6), 0.7, bronze_lo, outline=False)
    _circle(ctx, 4.6, -3.2, 0.7, bronze_lo, outline=False)
    _circle(ctx, 4.6, 3.2, 0.7, bronze_lo, outline=False)
    _circle(ctx, 4.4, -3.5, 0.3, bronze_hi, outline=False)

    # --- lưỡi: gradient dọc liên tục (sáng trên -> tối dưới), không cắt cứng
    bg = _lin(0, -BLADE_HALF, 0, BLADE_HALF,
              [(0.0, STEEL_HI), (0.35, STEEL), (0.6, STEEL_LO), (1.0, STEEL_DARK)])
    _fill_grad(ctx, pts, bg, lw=1.3)
    # rim light: mép trên lưỡi sáng, sống lưỡi (fuller) và rãnh tối phía dưới
    _seg(ctx, (X0 + 0.8, -BLADE_HALF + 0.5), (X0 + Le * 0.68, -BLADE_HALF * 0.92), 0.7, STEEL_HI, outline=False)
    _seg(ctx, (X0 + 1.6, -0.9), (X0 + Le * 0.78, -0.9), 0.7, STEEL_HI, outline=False)
    _seg(ctx, (X0 + 2.0, 0.9), (X0 + Le * 0.55, 0.9), 0.6, STEEL_DARK, outline=False)
    _seg(ctx, (X0 + 0.8, BLADE_HALF - 0.4), (X0 + Le * 0.6, BLADE_HALF * 0.7), 0.7, STEEL_DARK, outline=False)

    if broken:
        # vết gãy: khe nứt đậm kèm mảnh vỡ tối
        _seg(ctx, (X0 + Le * 0.55, -BLADE_HALF - 0.3), (X0 + Le * 0.63, BLADE_HALF + 0.3), 1.1,
             OUTLINE, outline=False)
        _poly(ctx, [(X0 + Le * 0.63, -0.5), (X0 + Le * 0.72, 0.4), (X0 + Le * 0.66, 1.4)],
              STEEL_DARK, outline=False)
        _circle(ctx, X0 + Le * 0.59, 0.0, 0.8, OUTLINE, outline=False)

    if burning and not broken:
        _flames(ctx, Le, ph)


def _transform(anim, ph):
    """Trả về (dx, dy, góc độ) của khối dao theo hoạt ảnh."""
    s = math.sin(TAU * ph)
    if anim in ("thrust", "attack"):
        k = math.sin(math.pi * ph / 0.55) if ph < 0.55 else 0.0
        return 9.0 * k, 0.0, -3.0 * k
    if anim in ("walk", "run"):
        amp = 1.5 if anim == "run" else 1.0
        return 0.0, amp * abs(s), -5.0 + 3.0 * s
    if anim in ("die", "dead"):
        return 0.0, 0.0, -30.0
    return 0.0, 0.5 * s, -4.0 + 2.0 * s


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ dao găm. Gốc = chỗ cầm tay; hướng sang phải; 100 đơn vị = 1,8 m.
    state: normal | burning | broken."""
    kit = kit or {}
    ph = ph % 1.0
    broken = state == "broken"
    burning = state == "burning"
    dx, dy, ang = _transform(anim, ph)
    ctx.save()
    ctx.translate(dx, dy)
    ctx.rotate(math.radians(ang))
    _dagger_local(ctx, kit, broken, burning, ph)
    ctx.restore()
