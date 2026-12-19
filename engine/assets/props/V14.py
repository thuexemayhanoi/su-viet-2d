# -*- coding: utf-8 -*-
"""V14 - Đại đao (yển nguyệt đao): cán dài, lưỡi cong hình trăng khuyết dày. Vũ khí của tướng.
Gốc (0,0) = chỗ cầm tay; hướng sang phải; 100 đơn vị = 1,8 m. Chỉ dùng math và cairo.
Ánh sáng: một nguồn chính, light = vector hướng về phía mặt trời (x sang phải, y xuống).
Mặc định (-0.6, -0.8) = mặt trời ở trên-trái, bóng đổ lệch xuống-phải."""
import math

META = {"id": "V14", "ten": "Đại đao (yển nguyệt đao)", "length_m": 2.8, "kind": "weapon"}

TAU = math.tau
OUTLINE = (0.10, 0.07, 0.05)
WOOD = (0.45, 0.30, 0.15)
WOOD_HI = (0.70, 0.54, 0.34)
WOOD_DK = (0.24, 0.15, 0.07)
CORD = (0.20, 0.14, 0.10)
CORD_HI = (0.40, 0.30, 0.20)
IRON = (0.74, 0.76, 0.78)
IRON_DK = (0.40, 0.42, 0.50)
IRON_HI = (0.97, 0.98, 1.0)
SHADOW = (0.05, 0.03, 0.02)
REACH = 146.0          # khoảng cách xa nhất từ tay cầm tới mũi lưỡi (dùng cho vệt quét)


# ---------------------------------------------------------------- tiện ích màu/hình
def _hex(h, default=(0.5, 0.5, 0.5)):
    try:
        h = str(h).lstrip("#")
        return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    except (ValueError, TypeError):
        return default


def _shade(c, f):
    return tuple(min(1.0, max(0.0, x * f)) for x in c)


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _rgba(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _line(ctx, p, q, w, c, outline=True):
    ctx.set_line_cap(1)  # ROUND
    if outline:
        ctx.set_line_width(w + 2.4)
        _rgba(ctx, OUTLINE)
        ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()
    ctx.set_line_width(w)
    _rgba(ctx, c)
    ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()


def _poly(ctx, pts, c, lw=1.6):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _rgba(ctx, c)
    ctx.fill_preserve()
    _rgba(ctx, OUTLINE)
    ctx.set_line_width(lw)
    ctx.stroke()


def _rect(ctx, x0, y0, x1, y1, c, lw=1.6):
    ctx.rectangle(x0, y0, x1 - x0, y1 - y0)
    _rgba(ctx, c)
    ctx.fill_preserve()
    _rgba(ctx, OUTLINE)
    ctx.set_line_width(lw)
    ctx.stroke()


# ---------------------------------------------------------------- lưỡi trăng khuyết
def _blade_path(ctx, broken):
    """Lưỡi yển nguyệt dày: sống ngoài cong mạnh, lưỡi cắt lõm vào. Y âm = phía trên."""
    ctx.new_path()
    ctx.move_to(64, -8)
    if not broken:
        ctx.curve_to(78, -58, 110, -76, 134, -50)
        ctx.curve_to(118, -40, 96, -26, 64, -8)
    else:
        # lưỡi sứt mẻ: các răng cưa sâu trên mũi
        ctx.curve_to(78, -58, 104, -66, 116, -58)
        ctx.line_to(106, -52); ctx.line_to(120, -47)
        ctx.line_to(104, -41); ctx.line_to(118, -36)
        ctx.line_to(98, -28); ctx.line_to(86, -18)
        ctx.line_to(64, -8)
    ctx.close_path()


def _draw_blade(ctx, broken, light):
    # 1) nền: mặt khuất tối (đối diện nguồn sáng)
    ctx.save()
    _blade_path(ctx, broken)
    ctx.clip()
    _rgba(ctx, IRON_DK)
    ctx.paint()
    # 2) mặt được chiếu sáng: dịch về phía mặt trời, phần lộ ra phía đối diện là bóng khối
    ctx.translate(light[0] * 6.0, light[1] * 6.0)
    _blade_path(ctx, broken)
    _rgba(ctx, IRON)
    ctx.fill()
    # bề dày: dải trung t間 sáng nhẹ
    ctx.move_to(70, -12); ctx.curve_to(90, -44, 112, -60, 128, -50)
    ctx.set_line_cap(1)
    _rgba(ctx, _mix(IRON, IRON_DK, 0.35), 0.7)
    ctx.set_line_width(4.0)
    ctx.stroke()
    # vệt phản quang dọc sống ngoài
    ctx.move_to(74, -32); ctx.curve_to(84, -58, 108, -70, 126, -54)
    _rgba(ctx, IRON_HI, 0.95)
    ctx.set_line_width(2.6)
    ctx.stroke()
    ctx.restore()

    # viền lưỡi
    _blade_path(ctx, broken)
    ctx.set_line_width(1.8)
    _rgba(ctx, OUTLINE)
    ctx.stroke()

    # cạnh lưỡi cắt: vệt sáng mảnh
    _line(ctx, (84, -18), (114, -36), 1.0, IRON_DK, outline=False)
    _line(ctx, (116, -54), (124, -50), 1.2, IRON_HI, outline=False)


def _tang(ctx, kit):
    """Chuôi (tang) nối lưỡi vào cổ đồng."""
    _poly(ctx, [(56, -4), (70, -6), (70, 4), (56, 4)], IRON_DK, lw=1.2)


def _shaft(ctx, light):
    _line(ctx, (-44, -1), (66, -1), 6.0, WOOD)
    # cán tròn: dải sáng phía mặt trời, dải tối phía đối diện (theo light[1])
    hl_y = -1.0 + 2.0 * light[1]
    sh_y = 1.0 - 2.0 * light[1]
    _line(ctx, (-40, hl_y), (62, hl_y), 1.5, WOOD_HI, outline=False)
    _line(ctx, (-40, sh_y), (62, sh_y), 1.3, WOOD_DK, outline=False)
    for x in (-24, 4, 32):                                     # vân gỗ rõ hơn
        _line(ctx, (x, -2.8), (x + 6, 0.8), 0.7, _shade(WOOD, 0.55), outline=False)
    _line(ctx, (-44, -1), (-40, -1), 1.0, _shade(WOOD, 0.6), outline=False)


def _grip(ctx, light):
    _rect(ctx, -10, -6, 8, 5, CORD, lw=1.4)
    hl = -1.5 + 1.5 * light[1]
    _line(ctx, (-9, hl - 1), (7, hl - 1), 1.0, CORD_HI, outline=False)
    for x in (-6, -2, 2, 6):
        _line(ctx, (x, -5), (x - 2, 5), 1.0, CORD_HI, outline=False)


def _butt(ctx, kit):
    gold = _hex(kit.get("mau_vien"), (0.95, 0.75, 0.15))
    _rect(ctx, -46, -4.5, -42, 3.5, gold, lw=1.2)              # bịt đuôi bằng đồng
    _line(ctx, (-45, -3), (-43, -3), 0.8, IRON_HI, outline=False)
    _poly(ctx, [(-52, -1), (-44, -5), (-44, 3)], IRON, lw=1.4)  # mũi nhọn đuôi cán


def _collar(ctx, kit, light):
    gold = _hex(kit.get("mau_vien"), (0.95, 0.75, 0.15))
    dark_gold = _shade(gold, 0.6)
    _rect(ctx, 58, -8, 71, 6, gold, lw=1.6)                     # cổ bịt lưỡi
    _line(ctx, (61, -8), (61, 6), 1.0, dark_gold, outline=False)
    _line(ctx, (68, -8), (68, 6), 1.0, dark_gold, outline=False)
    # phản quang đồng: lệch về phía mặt trời
    _line(ctx, (60 + 3 * light[0], -6 + 2 * light[1]), (66, -6), 1.1, IRON_HI, outline=False)


def _tassel(ctx, kit, ph, sway_amp, light):
    red = _hex(kit.get("mau_co"), (0.72, 0.10, 0.10))
    sw = sway_amp * math.sin(TAU * ph)
    _poly(ctx, [(61 + sw * 0.2, 4), (69 + sw * 0.2, 4), (68 + sw, 22), (62 + sw, 22)], red, lw=1.4)
    _line(ctx, (62 + sw * 0.4, 6), (62 + sw, 20), 1.2, _mix(red, (1, 0.8, 0.6), 0.35), outline=False)
    for k in (-1.5, -0.5, 0.5, 1.5):                            # sợi tua
        _line(ctx, (65 + k, 20), (65 + k * 2 + sw, 30 + abs(k) * 1.2), 1.2, _shade(red, 0.85), outline=False)
    _rect(ctx, 61, 0, 69, 4, _shade(red, 0.7), lw=1.0)           # buộc tua


# ---------------------------------------------------------------- bóng đổ và hiệu ứng
def _shadow(ctx, broken, sun_alpha):
    """Bóng đổ phẳng trên nền, lệch theo ánh sáng (đã dịch ở ngoài)."""
    ctx.set_line_cap(1)
    ctx.set_line_width(5.0)
    _rgba(ctx, SHADOW, 0.16 * sun_alpha)
    ctx.move_to(-44, -1); ctx.line_to(66, -1); ctx.stroke()
    _blade_path(ctx, broken)
    _rgba(ctx, SHADOW, 0.26 * sun_alpha)
    ctx.fill()
    # bóng tiếp xúc đậm hơn ở chỗ cổ đồng (vật gần mặt đất)
    ctx.arc(62, -1, 6, 0, TAU)
    _rgba(ctx, SHADOW, 0.15 * sun_alpha)
    ctx.fill()


def _glow(ctx):
    _rgba(ctx, (1.0, 0.6, 0.2), 0.12)
    ctx.arc(96, -34, 52, 0, TAU); ctx.fill()
    _rgba(ctx, (1.0, 0.5, 0.15), 0.12)
    ctx.arc(96, -34, 32, 0, TAU); ctx.fill()


def _flames(ctx, ph):
    for i in range(7):
        fx = 78 + i * 4.6
        f = 0.5 + 0.5 * math.sin(TAU * ph * 2 + i * 1.7)
        r = 4.5 + 3.5 * f
        cy = -40 - 3 * (i % 2) - 5 * f
        col = _mix((1.0, 0.85, 0.25), (0.85, 0.20, 0.05), i / 6.0)
        _rgba(ctx, col, 0.9)
        ctx.arc(fx, cy, r, 0, TAU); ctx.fill()
        _rgba(ctx, (1.0, 0.95, 0.70), 0.9)
        ctx.arc(fx, cy + 1, r * 0.5, 0, TAU); ctx.fill()
    for j in range(3):                                          # khói bay lên
        sy = -68 - ((ph * 40 + j * 14) % 30)
        _rgba(ctx, (0.3, 0.3, 0.3), 0.28)
        ctx.arc(100 + j * 6, sy, 5 + j * 2, 0, TAU); ctx.fill()


def _fragment(ctx, ph):
    """Mảnh lưỡi vỡ bật ra, bay chậm theo pha."""
    dx = 4 * math.sin(TAU * ph)
    _poly(ctx, [(124 + dx, -66), (136 + dx, -60), (128 + dx, -52)], IRON, lw=1.4)
    _line(ctx, (126 + dx, -62), (131 + dx, -59), 1.0, IRON_HI, outline=False)


# ---------------------------------------------------------------- tư thế (độ, 0 = sang phải)
def _rot_deg(anim, ph):
    if anim in ("attack", "slash"):
        if ph < 0.55:                       # vòng chém từ sau-trên xuống trước-dưới
            t = ph / 0.55
            e = 1 - (1 - t) ** 3
            return -110 + 170 * e
        t = (ph - 0.55) / 0.45              # thu về tư thế đầu
        return 60 - 170 * t
    if anim == "wave":
        return -55 + 12 * math.sin(TAU * ph)
    if anim == "walk":
        return -28 + 6 * math.sin(TAU * ph)
    if anim == "run":
        return -28 + 12 * math.sin(TAU * ph)
    return -22 + 3 * math.sin(TAU * ph)     # idle / giữ đứng


# ---------------------------------------------------------------- vẽ chính
def draw(ctx, kit, anim="idle", ph=0.0, state="normal", light=(-0.6, -0.8)):
    ph = ph % 1.0
    broken = state == "broken"
    burning = state == "burning"
    lx, ly = light
    n = math.hypot(lx, ly) or 1.0
    light = (lx / n, ly / n)
    sun_alpha = max(0.35, min(1.0, -light[1]))  # mặt trời thấp thì bóng nhạt đi
    rot_deg = _rot_deg(anim, ph)
    rot = math.radians(rot_deg)
    sway = 3.5 if anim in ("attack", "slash") else 2.0

    ctx.save()

    # vệt quét của vòng chém (tọa độ thế giới, tâm = tay cầm), bán kính khớp REACH
    if anim in ("attack", "slash") and 0.02 < ph < 0.56:
        a0 = math.radians(-110)
        a1 = rot
        if a1 > a0 + 0.01:
            ctx.set_line_cap(1)
            ctx.arc(0, 0, REACH, a0, a1)
            _rgba(ctx, (1.0, 1.0, 0.95), 0.12)
            ctx.set_line_width(22); ctx.stroke()
            ctx.arc(0, 0, REACH, a0, a1)
            _rgba(ctx, (1.0, 1.0, 0.95), 0.22)
            ctx.set_line_width(8); ctx.stroke()

    # bóng đổ: dịch theo hướng ngược mặt trời trên nền, rồi xoay theo vật
    ctx.save()
    ctx.translate(-light[0] * 12, -light[1] * 12)
    ctx.rotate(rot)
    _shadow(ctx, broken, sun_alpha)
    ctx.restore()

    # vật thể
    ctx.rotate(rot)
    if burning:
        _glow(ctx)
    _shaft(ctx, light)
    _grip(ctx, light)
    _butt(ctx, kit)
    _tang(ctx, kit)
    _draw_blade(ctx, broken, light)
    if broken:
        _fragment(ctx, ph)
    _collar(ctx, kit, light)
    _tassel(ctx, kit, ph, sway, light)
    if burning:
        _flames(ctx, ph)

    ctx.restore()
