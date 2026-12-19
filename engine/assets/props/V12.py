# -*- coding: utf-8 -*-
"""V12 - Kiếm thẳng (sword). Gốc tọa độ = chỗ cầm chuôi; hướng sang phải.
100 đơn vị = 1,8 m. Nguồn sáng: phía trên bên trái (mặt trên sáng, mặt dưới tối, bóng đổ xuống phải)."""
import math
from engine.rig import _poly, _seg, hex2rgb, shade, mix, OUTLINE

META = {"id": "V12", "ten": "Kiếm thẳng", "length_m": 0.95, "kind": "weapon", "engine_type": "sword"}

TAU = math.tau
STEEL = (0.80, 0.82, 0.86)
STEEL_DK = (0.44, 0.46, 0.52)
STEEL_HI = (0.97, 0.98, 1.00)
GRIP = (0.24, 0.16, 0.10)
WRAP = (0.56, 0.41, 0.23)
SHADOW_CORE = 0.28
SHADOW_SOFT = 0.12

GUARD_X0, GUARD_X1 = 6.0, 9.5      # ngạnh (tsuba)
BLADE_X0 = 9.5                     # gốc lưỡi
BLADE_L = 34.0
TIP_X = BLADE_X0 + BLADE_L         # đầu mũi
BREAK_X = 29.0                     # vị trí gãy khi state=broken

GRIP_RECT = [(-6, -2.4), (6, -2.4), (6, 2.4), (-6, 2.4)]
GUARD_RECT = [(GUARD_X0, -6), (GUARD_X1, -6.5), (GUARD_X1, 6.5), (GUARD_X0, 6)]
POMMEL_CX, POMMEL_CY, POMMEL_R = -11.0, 0.0, 3.4


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _fill_rgba(ctx, pts, rgba):
    _path(ctx, pts)
    ctx.set_source_rgba(*rgba)
    ctx.fill()


def _band(ctx, x0, y0, x1, y1, rgba):
    ctx.rectangle(x0, y0, x1 - x0, y1 - y0)
    ctx.set_source_rgba(*rgba)
    ctx.fill()


def _blade_outline(broken):
    if not broken:
        return [(BLADE_X0, -2.4), (TIP_X - 9, -1.8), (TIP_X, 0.0), (TIP_X - 9, 1.8), (BLADE_X0, 2.4)]
    t = BREAK_X
    # đầu gãy lởm chởm
    return [(BLADE_X0, -2.4), (t - 7, -1.9), (t - 1.5, -1.2), (t, 0.4),
            (t - 2.2, 0.7), (t - 1.0, 1.5), (t - 6, 1.9), (BLADE_X0, 2.4)]


def _blade(ctx, broken, trim_tint=None):
    pts = _blade_outline(broken)
    tip_x = BREAK_X if broken else TIP_X
    col = STEEL if trim_tint is None else mix(STEEL, trim_tint, 0.35)
    _poly(ctx, pts, col, lw=1.2)
    ctx.save()
    _path(ctx, pts)
    ctx.clip()
    _band(ctx, BLADE_X0 - 2, 0.4, BLADE_X0 + 60, 10, (STEEL_DK[0], STEEL_DK[1], STEEL_DK[2], 0.75))   # mặt tối
    _band(ctx, BLADE_X0 + 1, -2.6, tip_x - 6, -1.75, (STEEL_HI[0], STEEL_HI[1], STEEL_HI[2], 0.9))  # viền sáng cạnh trên
    _band(ctx, BLADE_X0 + 1, -1.75, tip_x - 6, -0.9, (STEEL_HI[0], STEEL_HI[1], STEEL_HI[2], 0.35))  # vệt sáng mặt
    _band(ctx, BLADE_X0 + 1, 1.2, tip_x, 3.0, (0.12, 0.13, 0.16, 0.35))                              # viền tối cạnh dưới
    if broken:  # mép gãy: sáng nhẹ ở đầu gãy
        _band(ctx, BREAK_X - 3, -1.9, BREAK_X + 1, -0.6, (1.0, 1.0, 1.0, 0.55))
    ctx.restore()
    # sống kiếm (fuller)
    _seg(ctx, (BLADE_X0 + 3, 0.2), (tip_x - 9, 0.2), 0.9, shade(STEEL_DK, 0.9), outline=False)


def _pose(anim, ph):
    """Trả về (góc độ, dịch chuyển dọc lưỡi, (a0, a1) vệt quét hoặc None)."""
    s = math.sin(TAU * ph)
    if anim == "slash":
        if ph < 0.25:
            return -75.0, 0.0, None
        if ph < 0.6:
            t = (ph - 0.25) / 0.35
            e = t * t * (3 - 2 * t)
            a = -75 + 120 * e
            return a, 0.0, (-75.0, a)
        t = (ph - 0.6) / 0.4
        return 45 - 50 * t, 0.0, None
    if anim == "thrust":
        return -2.0, 14.0 * max(0.0, math.sin(math.pi * ph)), None
    if anim in ("guard", "raise"):
        return -22 + 3 * s, 0.0, None
    if anim in ("walk", "run"):
        return 8 + 5 * s, 0.0, None
    return 4 + 2.5 * s, 0.0, None          # idle


def _rot(ctx, ang, dx):
    ctx.rotate(math.radians(ang))
    ctx.translate(dx, 0)


def _shadow_pass(ctx, broken, a):
    """Một lớp bóng đổ đồng nhất với alpha a (gồm lưỡi, ngạnh, chuôi, pommel, tua)."""
    rgba = (0.0, 0.0, 0.0, a)
    _fill_rgba(ctx, _blade_outline(broken), rgba)
    _fill_rgba(ctx, GUARD_RECT, rgba)
    _fill_rgba(ctx, GRIP_RECT, rgba)
    ctx.arc(POMMEL_CX, POMMEL_CY, POMMEL_R, 0, TAU)
    ctx.set_source_rgba(*rgba)
    ctx.fill()
    _fill_rgba(ctx, [(-13.5, 12.5), (-8.5, 12.5), (-8.5, 22), (-11.5, 24), (-14.5, 22)], rgba)


def _shadow(ctx, broken):
    """Bóng đổ hai lớp: lõi rõ ở gần vật, lớp mềm lan rộng hơn xuống phải."""
    ctx.save()
    ctx.translate(3.6, 5.4)           # bóng mềm xa hơn
    _shadow_pass(ctx, broken, SHADOW_SOFT)
    ctx.restore()
    ctx.save()
    ctx.translate(2.2, 3.4)           # bóng lõi gần
    _shadow_pass(ctx, broken, SHADOW_CORE)
    ctx.restore()


def _glow(ctx, ph, broken):
    """Ánh lửa khi state=burning: quầng cam phía trên lưỡi và tia lửa bay lên."""
    end = BREAK_X if broken else TIP_X
    n = 6
    for i in range(n):
        x = BLADE_X0 + 4 + i * (end - BLADE_X0 - 8) / (n - 1)
        flick = 0.5 + 0.5 * math.sin(TAU * ph * 2 + i * 1.7)
        ctx.arc(x, 0, 3.8 + 2.0 * flick, 0, TAU)
        ctx.set_source_rgba(1.0, 0.5 + 0.2 * (i % 2), 0.1, 0.14 + 0.12 * flick)
        ctx.fill()
    for i in range(3):
        k = (ph * 1.7 + i * 0.37) % 1.0
        x = BLADE_X0 + 8 + i * 10 + 3 * math.sin(TAU * (ph + i * 0.2))
        y = -3.5 - 10 * k
        ctx.arc(x, y, 1.1 * (1 - k) + 0.3, 0, TAU)
        ctx.set_source_rgba(1.0, 0.75, 0.25, 0.8 * (1 - k))
        ctx.fill()


def _trail(ctx, a0, a1):
    """Vệt quét của lưỡi kiếm khi chém."""
    for k in range(3):
        ctx.arc(0, 0, 36 + k * 2.5, math.radians(a0), math.radians(a1))
        ctx.set_line_width(4 - k)
        ctx.set_source_rgba(0.92, 0.94, 0.98, 0.32 - 0.09 * k)
        ctx.stroke()


def _metal_ring(ctx, x, y, r, col):
    ctx.arc(x, y, r, 0, TAU)
    ctx.set_line_width(2.6)
    ctx.set_source_rgba(*OUTLINE, 1.0)
    ctx.stroke_preserve()
    ctx.set_line_width(1.4)
    ctx.set_source_rgba(*col, 1.0)
    ctx.stroke()


def _parts(ctx, kit, ph, broken, burning):
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    cord = hex2rgb(kit.get("mau_co", "#B71C1C"))
    bronze = mix(trim, (0.35, 0.25, 0.10), 0.45)
    s = math.sin(TAU * ph)
    sway = 2.2 * s
    tint = (1.0, 0.5, 0.15) if burning else None

    # tua kết (đuôi chuôi) - đung đưa nhẹ, có mặt tối bên phải
    _seg(ctx, (-11, 3.4), (-11.5 + sway, 11), 1.0, shade(cord, 0.85))
    _poly(ctx, [(-13 + sway, 12.5), (-10 + sway, 12.5), (-9.0 + sway, 21), (-11.5 + sway, 23),
                (-14.0 + sway, 21)], cord, lw=1.0)
    _poly(ctx, [(-10.4 + sway, 12.8), (-9.4 + sway, 13.2), (-9.4 + sway, 21), (-11.5 + sway, 23),
                (-11.0 + sway, 20)], shade(cord, 0.55), outline=False)
    _poly(ctx, [(-12.4 + sway, 12.8), (-11.0 + sway, 12.8), (-11.0 + sway, 17), (-12.4 + sway, 17)],
          trim, lw=0.8)

    # chuôi quấn dây: thân trụ với dải sáng trên, dải tối dưới
    grip = mix(GRIP, tint, 0.25) if burning else GRIP
    _poly(ctx, GRIP_RECT, grip, lw=1.2)
    ctx.save()
    ctx.rectangle(-6, -2.4, 12, 4.8)
    ctx.clip()
    x = -6.0
    while x < 6:
        _seg(ctx, (x, -2.8), (x + 1.8, 2.8), 0.9, WRAP, outline=False)
        x += 2.2
    _band(ctx, -6, -2.4, 6, -1.1, (1.0, 0.9, 0.7, 0.20))   # sáng phía trên
    _band(ctx, -6, 0.9, 6, 2.4, (0.0, 0.0, 0.0, 0.42))     # tối phía dưới
    ctx.restore()

    # cuống và vòng đầu chuôi (pommel) có vệt sáng/tối đổ khối
    _poly(ctx, [(-7.6, -1.3), (-5.8, -1.3), (-5.8, 1.3), (-7.6, 1.3)], bronze, lw=1.0)
    _metal_ring(ctx, POMMEL_CX, POMMEL_CY, POMMEL_R, bronze)
    ctx.arc(POMMEL_CX, POMMEL_CY, POMMEL_R - 0.6, math.pi * 1.05, math.pi * 1.55)
    ctx.set_line_width(0.9)
    ctx.set_source_rgba(1.0, 1.0, 0.85, 0.75)
    ctx.stroke()
    ctx.arc(POMMEL_CX, POMMEL_CY, POMMEL_R - 0.6, math.pi * 0.1, math.pi * 0.6)
    ctx.set_line_width(0.9)
    ctx.set_source_rgba(0.0, 0.0, 0.0, 0.35)
    ctx.stroke()

    # ngạnh đồng: mặt vát sáng phía trên, tối phía dưới
    _poly(ctx, GUARD_RECT, bronze, lw=1.4)
    ctx.save()
    _path(ctx, GUARD_RECT)
    ctx.clip()
    _band(ctx, GUARD_X0 - 1, -7, GUARD_X1 + 1, -3.6, (1.0, 0.95, 0.75, 0.35))
    _band(ctx, GUARD_X0 - 1, 2.8, GUARD_X1 + 1, 7, (0.0, 0.0, 0.0, 0.32))
    ctx.restore()
    _seg(ctx, (GUARD_X0 + 0.8, -4.5), (GUARD_X0 + 0.8, 4.5), 0.8, mix(bronze, (1, 1, 1), 0.4), outline=False)

    # lưỡi kiếm
    _blade(ctx, broken, tint)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    ang, dx, trail = _pose(anim, ph)
    broken = state == "broken"
    burning = state == "burning"
    ctx.save()
    if trail:
        _trail(ctx, *trail)

    # bóng đổ (lệch xuống phải theo nguồn sáng phía trên trái)
    ctx.save()
    _rot(ctx, ang, dx)
    _shadow(ctx, broken)
    ctx.restore()

    _rot(ctx, ang, dx)
    if burning:
        _glow(ctx, ph, broken)
    _parts(ctx, kit, ph, broken, burning)
    ctx.restore()
