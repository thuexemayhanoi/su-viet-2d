# -*- coding: utf-8 -*-
"""Rìu đồng Đông Sơn (rìu xéo) - vũ khí cận chiến kiểu cắt giấy 2D bằng cairo.
Gốc (0,0) = chỗ cầm tay; cán hướng sang phải; 100 đơn vị = 1,8 m.
Ánh sáng: nguồn chính từ phía trên bên trái; bóng đổ luôn lệch xuống phải
trong không gian thế giới (không xoay theo cây rìu)."""
import math
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix, OUTLINE

META = {"id": "V17", "ten": "Rìu đồng", "length_m": 0.86, "kind": "weapon"}

BRONZE = (0.72, 0.52, 0.24)
BRONZE_MID = (0.80, 0.60, 0.30)
BRONZE_HI = (0.96, 0.85, 0.58)
BRONZE_RIM = (1.0, 0.95, 0.80)
PATINA = (0.34, 0.56, 0.46)
WOOD = (0.42, 0.28, 0.16)
WOOD_HI = (0.60, 0.44, 0.28)
SHADOW = (0.05, 0.03, 0.02)
EDGE_RGB = (0.99, 0.94, 0.76)

# Hình học cục bộ (cán nằm ngang, lưỡi ở đầu cán)
HANDLE_RECT = [(0.0, -2.8), (42.0, -2.8), (42.0, 2.8), (0.0, 2.8)]
SOCKET = [(36, -7.5), (50, -7.5), (50, 7.5), (36, 7.5)]
# Lưỡi rìu xéo: thân hẹp sát ống tra, loe dần, mép cắt cong ra phía trước
BLADE = [(44, -6), (52, -12), (63, -16), (73, -15), (79, -8), (82, 1),
         (79, 10), (72, 16), (61, 15), (51, 9), (44, 5)]
BLADE_BROKEN = [(44, -6), (52, -12), (63, -16), (73, -15), (77, -8), (74, -3),
                (78, 1), (73, 5), (76, 10), (72, 16), (61, 15), (51, 9), (44, 5)]
EDGE = [(79, -8), (82, 1), (79, 10)]
FLAME_POS = [(60, -21), (72, -17), (84, -4), (82, 9), (70, 20), (58, 15)]
CONTACT = (84.0, 0.0)          # điểm lưỡi chạm đích


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _set(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _polyline(ctx, pts, rgb, lw, a=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.set_line_cap(1)
    ctx.set_line_join(1)
    ctx.set_line_width(lw)
    _set(ctx, rgb, a)
    ctx.stroke()


def _rot(anim, ph):
    """Góc xoay quanh chỗ cầm tay (độ). Âm = lưỡi giơ lên trên."""
    if anim in ("attack", "chop", "slash"):
        if ph < 0.4:                       # giơ lên, rồi bổ xuống nhanh
            t = ph / 0.4
            return -90 + 115 * t * t
        t = (ph - 0.4) / 0.6               # thu về tư thế chờ
        return 25 - 115 * (0.5 - 0.5 * math.cos(math.pi * t))
    if anim in ("walk", "run"):
        return -20 + 8 * math.sin(math.tau * ph)
    return -12 + 5 * math.sin(math.tau * ph)  # idle


def _world_shadow(ctx, pts, ang, dx=6.0, dy=7.0, a=0.26):
    """Bóng đổ trên mặt đất: hình học xoay theo ang, offset theo hệ thế giới.
    Ba lớp chồng nhau cho mép mềm, lớp trong đậm hơn (bóng lõi)."""
    c, s = math.cos(ang), math.sin(ang)
    rp = [(x * c - y * s, x * s + y * c) for x, y in pts]
    for k, aa in ((1.0, a * 0.35), (0.8, a * 0.45), (0.55, a * 0.6)):
        ctx.new_path()
        ox, oy = dx * k, dy * k
        ctx.move_to(rp[0][0] + ox, rp[0][1] + oy)
        for x, y in rp[1:]:
            ctx.line_to(x + ox, y + oy)
        ctx.close_path()
        _set(ctx, SHADOW, aa)
        ctx.fill()


def _lit_poly(ctx, pts, dark, mid, hi, lw=2.0, s=2.0):
    """Mảng phẳng 3 tông, nguồn sáng trên-trái: vùng tối (đáy) -> giữa -> sáng.
    Ranh giới sáng/tối là terminator rõ, không chồng bóng mờ."""
    _path(ctx, pts)
    _set(ctx, dark)
    ctx.fill()
    ctx.save()
    _path(ctx, pts)
    ctx.clip()
    _path(ctx, [(x - s, y - 1.4 * s) for x, y in pts])
    _set(ctx, mid)
    ctx.fill()
    _path(ctx, [(x - 2.4 * s, y - 2.8 * s) for x, y in pts])
    _set(ctx, hi)
    ctx.fill()
    ctx.restore()
    _path(ctx, pts)
    ctx.set_line_width(lw)
    _set(ctx, OUTLINE)
    ctx.stroke()


def _glow(ctx, x, y, r, rgb, a):
    ctx.arc(x, y, r, 0, math.tau)
    _set(ctx, rgb, a)
    ctx.fill()


def _burning(ctx, ph):
    """Quầng lửa quanh lưỡi, nhấp nháy theo ph."""
    cx, cy = 66, 0
    for k, (r, a) in enumerate(((36, 0.10), (27, 0.16), (19, 0.24))):
        _glow(ctx, cx, cy, r + 2 * math.sin(math.tau * ph + k), (1.0, 0.5, 0.1), a)
    for i, (x, y) in enumerate(FLAME_POS):
        f = 0.8 + 0.2 * math.sin(math.tau * ph * 3 + i * 1.7)
        _glow(ctx, x, y - 3 * f, 6.5 * f, (1.0, 0.42, 0.06), 0.9)
        _glow(ctx, x, y - 3 * f, 3.4 * f, (1.0, 0.88, 0.38), 0.95)


def _sparks(ctx, ph):
    """Tia lửa khi lưỡi chạm đích (pha 0.38-0.5 của động tác bổ)."""
    t = (ph - 0.38) / 0.12
    if not 0 <= t <= 1:
        return
    fade = 1.0 - t * 0.6
    _glow(ctx, CONTACT[0], CONTACT[1], 8 * (1 - 0.5 * t), (1.0, 0.95, 0.7), 0.6 * fade)
    _glow(ctx, CONTACT[0], CONTACT[1], 4.5 * (1 - 0.5 * t), (1.0, 0.92, 0.55), 0.9 * fade)
    for i in range(5):
        a = math.radians(-70 + i * 35)
        r0 = 9 + 14 * t
        r1 = r0 + 10
        x0, y0 = CONTACT[0] + r0 * math.cos(a), r0 * math.sin(a)
        x1, y1 = CONTACT[0] + r1 * math.cos(a), r1 * math.sin(a)
        ctx.move_to(x0, y0)
        ctx.line_to(x1, y1)
        ctx.set_line_width(1.8)
        _set(ctx, (1.0, 0.85, 0.4), fade)
        ctx.stroke()


def _crack(ctx, dark):
    """Vết gãy: zigzag từ mép lưỡi vào trong, kèm mảnh vỡ nhỏ."""
    pts = [(77, -2), (71, -1), (72, 3), (66, 5)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        _seg(ctx, (x0, y0), (x1, y1), 1.2, dark, outline=False)
    _seg(ctx, (72, 3), (74, 8), 1.0, dark, outline=False)


def _patina(ctx, pts):
    """Gỉ xanh chỉ ở vài mảng mỏng, bám mép tối phía dưới lưỡi (không rời rạc)."""
    ctx.save()
    _path(ctx, pts)
    ctx.clip()
    for (x, y, rx, ry) in ((60, 10, 6.0, 2.2), (71, 8, 4.0, 1.8), (50, 6, 3.0, 1.4)):
        ctx.save()
        ctx.translate(x, y)
        ctx.scale(rx, ry)
        ctx.arc(0, 0, 1.0, 0, math.tau)
        ctx.restore()
        _set(ctx, PATINA, 0.4)
        ctx.fill()
    ctx.restore()


def _motif(ctx, dot):
    """Hoa văn Đông Sơn: hai dải chấm tròn và hai chữ V đối xứng, đọc được ở cỡ nhỏ."""
    for x, y in ((56, -8), (63, -9), (69, -7), (58, 0), (65, 1), (71, -1)):
        _circle(ctx, x, y, 1.7, dot, outline=False)
    for ya in (-13, 11):
        s = 1 if ya < 0 else -1
        _seg(ctx, (52, ya), (58, ya + 3.5 * s), 1.6, dot, outline=False)
        _seg(ctx, (58, ya + 3.5 * s), (64, ya), 1.6, dot, outline=False)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ rìu đồng. Gốc = chỗ cầm tay. state: normal | burning | broken."""
    cord = hex2rgb(kit.get("mau_co", "#B71C1C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    broken = state == "broken"
    burning = state == "burning"
    blade = BLADE_BROKEN if broken else BLADE
    ang = math.radians(_rot(anim, ph))

    ctx.save()

    # 1. bóng đổ trên mặt đất (hệ thế giới) + bóng tiếp xúc nhẹ dưới cán
    _world_shadow(ctx, HANDLE_RECT, ang, a=0.24)
    _world_shadow(ctx, SOCKET, ang, a=0.26)
    _world_shadow(ctx, blade, ang, a=0.34)

    ctx.rotate(ang)

    # 2. cán gỗ: ba tông, ánh sáng trên, bóng dưới, thớ gỗ và điểm sáng
    _lit_poly(ctx, HANDLE_RECT, shade(WOOD, 0.55), WOOD, WOOD_HI, lw=1.6, s=1.0)
    _seg(ctx, (3, -1.8), (40, -1.8), 0.8, mix(WOOD_HI, (1, 1, 1), 0.35), outline=False)
    _seg(ctx, (3, 1.9), (40, 1.9), 0.9, shade(WOOD, 0.45), outline=False)
    for x in (12, 27):
        _seg(ctx, (x, -0.6), (x + 6, -0.6), 0.6, shade(WOOD, 0.7), outline=False)

    # 3. dây buộc quấn cán (nghiêng, có bóng bên phải) + tua rua đuôi cán
    for x in (17, 21, 25):
        _seg(ctx, (x, -3.4), (x + 2.2, 3.4), 2.2, cord, outline=False)
        _seg(ctx, (x + 1.8, -3.4), (x + 3.4, 3.4), 0.9, shade(cord, 0.55), outline=False)
    _seg(ctx, (2, 0), (-1, 9), 2.4, cord)
    _circle(ctx, -1, 10, 2.0, trim, lw=1.2)

    # 4. ống tra cán: ba tông đồng, đai gờ và đinh tán
    _lit_poly(ctx, SOCKET, shade(BRONZE, 0.5), shade(BRONZE, 0.8), BRONZE_MID, lw=1.8, s=1.4)
    _seg(ctx, (50, -6.5), (50, 6.5), 1.6, shade(BRONZE, 0.4), outline=False)
    _circle(ctx, 43, 0, 1.2, shade(BRONZE, 0.35), outline=False)

    # 5. lưỡi đồng: ba tông rõ, terminator và rim light trên mép sáng
    dark = shade(BRONZE, 0.5)
    _lit_poly(ctx, blade, dark, BRONZE, BRONZE_HI, lw=2.2, s=2.6)
    _polyline(ctx, blade[:4], BRONZE_RIM, 1.4, 0.85)
    _seg(ctx, (44.5, -5), (44.5, 4), 2.2, shade(BRONZE, 0.35), outline=False)

    # 6. gờ đúc chạy song song mép cắt (tách khối lưỡi)
    _polyline(ctx, [(52, 4), (62, 8), (72, 9)], shade(BRONZE, 0.4), 1.2, 0.8)

    # 7. gỉ xanh bám mép, hoa văn Đông Sơn
    ctx.save()
    _path(ctx, blade)
    ctx.clip()
    ctx.restore()
    _patina(ctx, blade)
    _motif(ctx, shade(BRONZE, 0.3))

    # 8. vết gãy (trạng thái broken)
    if broken:
        _crack(ctx, shade(BRONZE, 0.25))

    # 9. mép cắt sáng (vát mỏng)
    _seg(ctx, EDGE[0], EDGE[1], 1.7, EDGE_RGB, outline=False)
    _seg(ctx, EDGE[1], EDGE[2], 1.7, EDGE_RGB, outline=False)

    # 10. hiệu ứng trạng thái
    if burning:
        _burning(ctx, ph)
    if anim in ("attack", "chop", "slash"):
        _sparks(ctx, ph)

    ctx.restore()
