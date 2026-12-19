# -*- coding: utf-8 -*-
"""V13 - Đao (saber) cho series Sử Việt 2D, kiểu cắt giấy vẽ bằng cairo.

Gốc tọa độ = chỗ cầm tay. Lưỡi hướng sang phải (góc 0°), góc dương = chúc xuống.
100 đơn vị = 1,8 m; đao dài ~0,95 m ≈ 53 đơn vị: lưỡi 44, chuôi 12.
Ánh sáng: nguồn sáng phía trên-trái, bóng đổ lệch xuống-phải.
Chỉ dùng math, cairo và các hàm tiện ích của engine.rig. Không random toàn cục."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "V13", "ten": "Đao", "length_m": 0.95, "kind": "weapon", "engine_type": "saber"}

TAU = math.tau
BLADE_L = 44.0
STEEL = (0.70, 0.72, 0.75)
STEEL_LIT = (0.90, 0.92, 0.94)
STEEL_DARK = (0.42, 0.44, 0.48)
WOOD = (0.36, 0.22, 0.12)
CORD = (0.80, 0.64, 0.36)
SHADE_RGB = (0.08, 0.05, 0.03)
SHADOW_A = 0.22


def _rad(a):
    return math.radians(a)


def _ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def _pl(ctx, pts, rgb, w, a=1.0):
    """Đường gấp nét, không viền."""
    ctx.set_line_cap(1)
    ctx.set_line_join(1)
    ctx.set_line_width(w)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.stroke()


def _fill(ctx, pts, a):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgba(SHADE_RGB[0], SHADE_RGB[1], SHADE_RGB[2], a)
    ctx.fill()


def _angle(anim, ph):
    """Góc lưỡi (độ) theo hoạt ảnh. Chém: vung từ trên vai xuống trước."""
    s = math.sin(TAU * ph)
    if anim in ("attack", "slash"):
        if ph < 0.25:                       # chuẩn bị: nâng lưỡi ra sau
            return -125 + 20 * (ph / 0.25)
        if ph < 0.6:                        # vung chém
            return -105 + 170 * _ease((ph - 0.25) / 0.35)
        return 65 - 12 * min(1.0, (ph - 0.6) / 0.4)   # thu về
    if anim == "walk":
        return 38 + 9 * s
    if anim == "run":
        return 42 + 16 * s
    if anim == "idle":
        return 22 + 4 * s
    if anim == "rest":
        return 60.0
    return 25.0


def _blade(L, broken=False, w0=4.4, bend=2.2, n=10):
    """Trả về ba dãy điểm: mép trên (sống), đường giữa, mép dưới (lưỡi)."""
    top, mid, bot = [], [], []
    for i in range(n + 1):
        t = i / n
        x = 2.0 + t * (L - 2.0)
        yc = -bend * t * t
        w = w0 * (1 - 0.32 * t)
        if not broken:
            w *= min(1.0, (1.0 - t) / 0.16)   # thu nhọn về mũi
        top.append((x, yc - w / 2))
        mid.append((x, yc))
        bot.append((x, yc + w / 2))
    if broken:                                # mũi gãy lởm chởm
        top[-1] = (L - 1.0, top[-1][1] + 1.0)
        bot[-1] = (L + 1.5, bot[-1][1] - 0.6)
    return top, mid, bot


def _shard(ctx, L, shadow, kit):
    """Mảnh mũi gãy nằm lệch sau đầu lưỡi."""
    ctx.save()
    ctx.translate(L + 5.0, 3.5)
    ctx.rotate(_rad(18))
    pts = [(0, -1.6), (9, -0.5), (2, 1.8)]
    if shadow:
        _fill(ctx, pts, SHADOW_A)
    else:
        _poly(ctx, pts, STEEL_LIT, lw=1.4)
    ctx.restore()


def _draw_geom(ctx, L, broken, kit, shadow):
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    bronze = mix(trim, (0.35, 0.25, 0.10), 0.35)
    top, mid, bot = _blade(L, broken)
    full = top + bot[::-1]
    guard = [(0.4, -7.5), (3.6, -7.5), (3.6, 7.5), (0.4, 7.5)]
    handle = [(-12.5, -2.4), (0.6, -2.4), (0.6, 2.4), (-12.5, 2.4)]
    pomm = (-13.6, 0.0)

    if shadow:
        _fill(ctx, full, SHADOW_A)
        _fill(ctx, guard, SHADOW_A)
        _fill(ctx, handle, SHADOW_A)
        ctx.arc(pomm[0], pomm[1], 3.0, 0, TAU)
        ctx.set_source_rgba(SHADE_RGB[0], SHADE_RGB[1], SHADE_RGB[2], SHADOW_A)
        ctx.fill()
        if broken:
            _shard(ctx, L, True, kit)
        return

    # lưỡi: nền thép, nửa trên (sáng) do nguồn sáng phía trên-trái
    _poly(ctx, full, STEEL, lw=1.6)
    _poly(ctx, top + mid[::-1], STEEL_LIT, outline=False)
    _pl(ctx, [(p[0], p[1] + 0.9) for p in top[1:-1]], (1, 1, 1), 0.9, 0.85)   # ánh sống
    _pl(ctx, bot[1:], STEEL_DARK, 1.1)                                          # cạnh tối
    _pl(ctx, [(p[0], p[1]) for p in mid[2:-3]], (0.52, 0.54, 0.58), 0.8, 0.8)  # rãnh giữa
    if broken:
        _shard(ctx, L, False, kit)

    # tsuba (gù chắn tay) bằng đồng mạ vàng
    _poly(ctx, guard, bronze, lw=1.6)
    _pl(ctx, [(0.9, -6.0), (0.9, 6.0)], (0.95, 0.85, 0.55), 0.9, 0.7)

    # chuôi gỗ bọc dây
    _poly(ctx, handle, WOOD, lw=1.4)
    for k in range(6):
        x = -11.2 + k * 2.0
        _pl(ctx, [(x, -2.4), (x + 1.5, 2.4)], CORD, 0.9, 0.9)

    # pommel đồng
    _circle(ctx, pomm[0], pomm[1], 3.0, bronze, lw=1.4)
    _circle(ctx, pomm[0] - 0.8, pomm[1] - 1.0, 0.9, (1, 0.95, 0.7), outline=False)


def _flames(ctx, L, ph):
    """Lửa bám theo lưỡi khi state = burning."""
    for i in range(5):
        x = 6 + i * (L - 14) / 4
        flick = abs(math.sin(TAU * ph * 2 + i * 1.3))
        r = 3.2 + 1.8 * flick
        y = -3 - 1.5 * flick
        ctx.set_source_rgba(1.0, 0.45, 0.10, 0.9)
        ctx.arc(x, y, r, 0, TAU)
        ctx.fill()
        ctx.set_source_rgba(1.0, 0.88, 0.35, 0.95)
        ctx.arc(x, y + 0.6, r * 0.55, 0, TAU)
        ctx.fill()
    # quầng sáng ấm quanh lưỡi
    glow = 0.14 + 0.05 * math.sin(TAU * ph)
    ctx.set_source_rgba(1.0, 0.6, 0.2, glow)
    ctx.arc(L * 0.5, -4, 18, 0, TAU)
    ctx.fill()


def _trail(ctx, ang, ph):
    """Vệt quét mờ trong lúc chém (tọa độ thế giới, quanh tay)."""
    if ang <= -105:
        return
    r = BLADE_L * 0.95
    ctx.set_line_cap(1)
    ctx.set_source_rgba(0.95, 0.95, 0.90, 0.12)
    ctx.set_line_width(16)
    ctx.arc(0, 0, r, _rad(-105), _rad(ang))
    ctx.stroke()
    ctx.set_source_rgba(1.0, 1.0, 0.95, 0.30)
    ctx.set_line_width(6)
    ctx.arc(0, 0, r, _rad(max(-105, ang - 40)), _rad(ang))
    ctx.stroke()


def _tassel(ctx, ang, ph, kit):
    """Tua đỏ dưới chuôi, luôn rủ theo trọng lực (không xoay theo lưỡi)."""
    cloth = hex2rgb(kit.get("mau_co", "#B71C1C"))
    a = _rad(ang)
    px = -13.6 * math.cos(a)
    py = -13.6 * math.sin(a)
    sway = 1.2 * math.sin(TAU * ph)
    ex, ey = px - 1.0 + sway, py + 13.0
    _pl(ctx, [(px, py), (ex, ey)], (0.25, 0.08, 0.06), 1.8, 1.0)
    _circle(ctx, ex, ey + 2.0, 2.4, cloth, lw=1.2)
    _pl(ctx, [(ex - 0.5, ey + 4.0), (ex - 1.2 + sway * 0.5, ey + 9.0)], cloth, 2.0)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ đao. Gốc = chỗ cầm tay; lưỡi hướng phải; 100 đơn vị = 1,8 m.
    anim: idle | walk | run | rest | attack/slash (chém theo ph).
    state: normal | burning | broken."""
    ph = ph % 1.0
    ang = _angle(anim, ph)
    broken = state == "broken"
    L = BLADE_L * 0.6 if broken else BLADE_L

    ctx.save()
    if anim in ("attack", "slash") and 0.25 <= ph < 0.6:
        _trail(ctx, ang, ph)

    # bóng đổ: lệch xuống-phải theo nguồn sáng phía trên-trái
    ctx.save()
    ctx.translate(3.0, 4.0)
    ctx.rotate(_rad(ang))
    _draw_geom(ctx, L, broken, kit, shadow=True)
    ctx.restore()

    # thân đao
    ctx.save()
    ctx.rotate(_rad(ang))
    _draw_geom(ctx, L, broken, kit, shadow=False)
    if state == "burning":
        _flames(ctx, L, ph)
    ctx.restore()

    _tassel(ctx, ang, ph, kit)
    ctx.restore()
