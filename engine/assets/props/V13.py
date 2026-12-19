# -*- coding: utf-8 -*-
"""V13 - Đao: kiếm cong một lưỡi của lính đao khiên Đại Việt.
Vẽ bằng cairo theo phong cách cắt giấy. Gốc (0, 0) là chỗ cầm tay, lưỡi hướng sang phải.
100 đơn vị = 1,8 m (đao dài khoảng 0,94 m)."""
import math
from engine.rig import _poly, _seg, _circle, hex2rgb, shade, mix, OUTLINE

META = {"id": "V13", "ten": "Đao", "length_m": 0.94, "kind": "weapon"}

TAU = math.tau
IRON = (0.78, 0.79, 0.82)
IRON_DARK = (0.44, 0.46, 0.50)
IRON_LIGHT = (0.97, 0.98, 0.99)
FIRE_DEEP = (1.0, 0.45, 0.10)
FIRE_HOT = (1.0, 0.85, 0.30)

# Hình học (đơn vị cục bộ, lưỡi dọc trục x)
HANDLE_X0 = -11.0     # đầu chuôi phía đốc
GUARD_X0 = 3.0        # cầu đao
BLADE_X0 = 7.0        # gốc lưỡi
BLADE_LEN = 45.0      # chiều dài lưỡi
BOW = 4.0             # độ cong lên trên của lưỡi

# Bóng đổ: nguồn sáng ở trên-trái nên bóng rơi xuống dưới-phải
SHADOW_DX, SHADOW_DY = 2.0, 3.2
SHADOW_A = 0.22


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _polyline(ctx, pts, rgb, alpha, width):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.set_line_width(width)
    ctx.set_line_cap(1)
    ctx.set_line_join(1)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], alpha)
    ctx.stroke()


def _angle(anim, ph):
    """Góc xoay lưỡi (độ). Dương = xoay theo chiều kim đồng hồ (lưỡi chúc xuống)."""
    s = math.sin(TAU * ph)
    if anim in ("attack", "slash"):
        if ph < 0.35:                      # vung lên đầu
            return -20 - 80 * (ph / 0.35)
        if ph < 0.6:                       # chém xuống
            k = (ph - 0.35) / 0.25
            return -100 + 140 * k
        return 40 - 60 * (ph - 0.6) / 0.4  # thu về
    if anim == "run":
        return -8 + 12 * s
    if anim == "walk":
        return -4 + 7 * s
    return -6 + 2.5 * s                    # idle: đung đưa nhẹ


def _blade_geom(state):
    """Trả về (sống, cạnh, rãnh máu, mẻ). Sống ở phía âm y (trên), cạnh ở phía dương y (dưới)."""
    t_end = 0.62 if state == "broken" else 1.0
    n = 14
    spine, edge, fuller = [], [], []
    for i in range(n + 1):
        t = t_end * i / n
        x = BLADE_X0 + BLADE_LEN * t
        yc = -BOW * t * t
        w = (2.6 + 1.6 * math.sin(0.5 * math.pi * t)) * max(0.0, 1.0 - t) ** 0.35
        spine.append((x, yc - w * 0.4))
        edge.append((x, yc + w * 0.6))
        if i <= int(n * 0.75):
            fuller.append((x, yc - w * 0.05))
    jag = []
    if state == "broken":
        xe, ys = spine[-1]
        ye = edge[-1][1]
        jag = [(xe + 2.6, ys + 1.0), (xe + 1.0, ys + 2.4), (xe + 3.4, (ys + ye) / 2 - 0.2),
               (xe + 1.2, ye - 0.9)]
    return spine, edge, fuller, jag


def _blade(ctx, state, burning):
    spine, edge, fuller, jag = _blade_geom(state)
    outline = spine + jag + edge[::-1]

    # bóng đổ lên mặt đất/tay (dịch về phía dưới-phải, mờ)
    ctx.save()
    ctx.translate(SHADOW_DX, SHADOW_DY)
    _path(ctx, outline)
    ctx.set_source_rgba(0.05, 0.03, 0.02, SHADOW_A)
    ctx.fill()
    ctx.restore()

    steel = mix(IRON, FIRE_DEEP, 0.35) if burning else IRON
    _poly(ctx, outline, steel, lw=1.8)

    # cạnh dưới tối (đổ bóng khối) và sống trên sáng (ánh sáng từ trên)
    _polyline(ctx, edge, IRON_DARK, 0.85, 1.3)
    hi = [(x, y + 0.9) for x, y in spine]
    _polyline(ctx, hi, IRON_LIGHT, 0.9, 0.9)
    # rãnh máu giữa lưỡi
    _polyline(ctx, fuller, IRON_DARK, 0.5, 0.7)


def _flames(ctx, ph):
    cx = BLADE_X0 + BLADE_LEN * 0.45
    base_y = -2.0
    ctx.set_source_rgba(FIRE_DEEP[0], FIRE_DEEP[1], FIRE_DEEP[2], 0.28)
    ctx.arc(cx, base_y, 15, 0, TAU)
    ctx.fill()
    ctx.set_source_rgba(FIRE_HOT[0], FIRE_HOT[1], FIRE_HOT[2], 0.25)
    ctx.arc(cx, base_y, 8, 0, TAU)
    ctx.fill()
    for i in range(4):
        x = cx - 9 + i * 6
        h = 9 + 4 * math.sin(TAU * ph * 2 + i * 1.7)
        pts = [(x - 2.5, base_y), (x + 0.2, base_y - h), (x + 2.5, base_y)]
        col = FIRE_HOT if i % 2 else FIRE_DEEP
        _poly(ctx, pts, col, outline=False)


def _tassel(ctx, a, red, ph, anim):
    """Tua đỏ treo ở đốc, vẽ trong hệ tọa độ thế giới để luôn rủ xuống."""
    px = -12.5 * math.cos(a)
    py = -12.5 * math.sin(a)
    amp = 3.5 if anim == "run" else 2.2
    for i in range(3):
        sway = amp * math.sin(TAU * ph + i * 0.7)
        end = (px - 2.0 + i * 2.0 + sway, py + 10 + i * 1.5)
        _seg(ctx, (px, py + 1), end, 1.8, red, outline=False)
    _circle(ctx, px, py + 1, 1.4, red, outline=False)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    ph = ph % 1.0
    cloth = hex2rgb(kit.get("mau_ao", "#884422"))
    trim = hex2rgb(kit.get("mau_vien", "#ffcc00"))
    red = hex2rgb(kit.get("mau_co", "#aa2222"))
    dark_cloth = shade(cloth, 0.5)
    burning = state == "burning"
    broken = state == "broken"

    a = math.radians(_angle(anim, ph))

    ctx.save()
    _tassel(ctx, a, red, ph, anim)     # tua rủ theo trọng lực, vẽ trước khi xoay
    ctx.rotate(a)

    if burning:
        _flames(ctx, ph)               # ánh lửa phía sau lưỡi
    _blade(ctx, "broken" if broken else "normal", burning)
    if burning:
        _flames(ctx, ph + 0.5)         # lửa nhẹ đè lên một phần lưỡi

    # cầu đao viền vàng
    guard = [(GUARD_X0, -5.0), (BLADE_X0 + 1.0, -4.2), (BLADE_X0 + 1.0, 4.2), (GUARD_X0, 5.0)]
    _poly(ctx, guard, trim, lw=1.6)
    _seg(ctx, (GUARD_X0 + 1.0, -3.4), (BLADE_X0 - 0.5, -3.4), 0.9,
         mix(trim, (1, 1, 1), 0.45), outline=False)
    _circle(ctx, 5.2, 0.0, 0.9, shade(trim, 0.55), outline=False)

    # chuôi bọc vải/da sẫm, vân quấn chéo
    handle = [(HANDLE_X0, -2.6), (GUARD_X0 + 0.5, -2.6), (GUARD_X0 + 0.5, 2.6), (HANDLE_X0, 2.6)]
    _poly(ctx, handle, dark_cloth, lw=1.5)
    for i in range(6):
        x = -9.5 + i * 2.4
        _seg(ctx, (x, -2.6), (x + 1.4, 2.6), 0.9, shade(dark_cloth, 0.5), outline=False)
    _seg(ctx, (HANDLE_X0 + 1.0, -1.2), (GUARD_X0 - 0.5, -1.2), 0.8,
         mix(dark_cloth, (1, 1, 1), 0.25), outline=False)

    # đốc đồng viền vàng
    _circle(ctx, -12.5, 0.0, 3.0, trim, lw=1.5)
    _circle(ctx, -13.2, -1.0, 1.0, mix(trim, (1, 1, 1), 0.6), outline=False)

    ctx.restore()
