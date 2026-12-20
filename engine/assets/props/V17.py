# -*- coding: utf-8 -*-
"""Rìu đồng Đông Sơn (rìu xéo lưỡi xoè) - vũ khí cận chiến kiểu cắt giấy 2D bằng cairo.
Gốc (0,0) = chỗ cầm tay; cán nằm ngang hướng sang phải, lưỡi đồng treo xuống (+y) ở đầu cán,
mép cắt quay về phía +y (hướng vung). 100 đơn vị = 1,8 m.
Ánh sáng: nguồn chính từ phía trên bên trái; bóng đổ luôn lệch xuống phải trong không gian thế giới."""
import math
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix, OUTLINE

META = {"id": "V17", "ten": "Rìu đồng", "length_m": 0.86, "kind": "weapon"}

BRONZE = (0.72, 0.52, 0.24)
BRONZE_MID = (0.80, 0.58, 0.28)
BRONZE_HI = (0.95, 0.80, 0.48)
BRONZE_RIM = (1.0, 0.93, 0.72)
PATINA = (0.30, 0.55, 0.45)
WOOD = (0.42, 0.28, 0.16)
WOOD_HI = (0.60, 0.44, 0.28)
SHADOW = (0.05, 0.03, 0.02)
EDGE_RGB = (0.99, 0.94, 0.76)

HANDLE_RECT = [(0.0, -3.4), (60.0, -3.4), (60.0, 3.4), (0.0, 3.4)]
SOCKET = [(38, -7), (54, -7), (54, 8), (38, 8)]


def _edge(broken=False):
    """Điểm mép cắt cong lưỡi liềm từ mũi (phải) về gót (trái)."""
    pts = []
    n = 12
    for i in range(n + 1):
        t = i / n
        x = 68 - 44 * t
        y = 24 + 17 * math.sin(math.pi * t) ** 0.8 - 4.5 * t
        if broken and 6 <= i <= 9:
            y -= 5 + (3 if i % 2 else 0)
        pts.append((x, y))
    return pts


def _blade(broken=False):
    top = [(41, 8), (51, 8), (57, 11), (66, 18)]
    edge = _edge(broken)
    heel = [(22, 20), (29, 13), (39, 10)]
    return top + edge + heel


BLADE = _blade(False)
BLADE_BROKEN = _blade(True)
CONTACT = (46.0, 40.0)
FLAME_POS = [(30, 22), (38, 36), (50, 40), (62, 32), (64, 18), (46, 14)]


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
    """Góc xoay quanh chỗ cầm tay (độ). Âm = đầu rìu giơ lên."""
    if anim in ("attack", "chop", "slash"):
        if ph < 0.4:
            t = ph / 0.4
            return -90 + 115 * t * t
        t = (ph - 0.4) / 0.6
        return 25 - 115 * (0.5 - 0.5 * math.cos(math.pi * t))
    if anim in ("walk", "run"):
        return -20 + 8 * math.sin(math.tau * ph)
    return -12 + 5 * math.sin(math.tau * ph)


def _world_shadow(ctx, pts, ang, dx=5.0, dy=6.0, a=0.30):
    """Bóng đổ phẳng, lệch xuống phải trong hệ thế giới, hai lớp chồng khít (lõi + quầng)."""
    c, s = math.cos(ang), math.sin(ang)
    rp = [(x * c - y * s, x * s + y * c) for x, y in pts]
    for k, aa in ((1.0, a * 0.45), (0.8, a * 0.55)):
        ctx.new_path()
        ctx.move_to(rp[0][0] + dx * k, rp[0][1] + dy * k)
        for x, y in rp[1:]:
            ctx.line_to(x + dx * k, y + dy * k)
        ctx.close_path()
        _set(ctx, SHADOW, aa)
        ctx.fill()


def _lit_poly(ctx, pts, dark, mid, hi, lw=2.0, s=2.0, hs=1.0):
    """Nền tông giữa; dải tối dưới-phải (terminator rõ); dải sáng mảnh trên-trái."""
    _path(ctx, pts)
    _set(ctx, mid)
    ctx.fill()
    ctx.save()
    _path(ctx, pts)
    ctx.clip()
    ctx.set_fill_rule(1)
    # dải tối = poly - poly dịch lên trái
    ctx.rectangle(-300, -300, 700, 700)
    _path(ctx, [(x - s, y - 1.2 * s) for x, y in pts])
    _set(ctx, dark)
    ctx.fill()
    # dải sáng = poly - poly dịch xuống phải
    ctx.rectangle(-300, -300, 700, 700)
    _path(ctx, [(x + 1.6 * s * hs, y + 1.8 * s * hs) for x, y in pts])
    ctx.new_path()
    _path(ctx, pts)
    _path(ctx, [(x + 1.6 * s * hs, y + 1.8 * s * hs) for x, y in pts])
    _set(ctx, hi)
    ctx.fill()
    ctx.set_fill_rule(0)
    ctx.restore()
    _path(ctx, pts)
    ctx.set_line_width(lw)
    ctx.set_line_join(1)
    _set(ctx, OUTLINE)
    ctx.stroke()


def _glow(ctx, x, y, r, rgb, a):
    ctx.arc(x, y, r, 0, math.tau)
    _set(ctx, rgb, a)
    ctx.fill()


def _burning(ctx, ph):
    cx, cy = 46, 24
    for k, (r, a) in enumerate(((38, 0.10), (29, 0.16), (21, 0.24))):
        _glow(ctx, cx, cy, r + 2 * math.sin(math.tau * ph + k), (1.0, 0.5, 0.1), a)
    for i, (x, y) in enumerate(FLAME_POS):
        f = 0.8 + 0.2 * math.sin(math.tau * ph * 3 + i * 1.7)
        _glow(ctx, x, y - 3 * f, 6.5 * f, (1.0, 0.42, 0.06), 0.9)
        _glow(ctx, x, y - 3 * f, 3.4 * f, (1.0, 0.88, 0.38), 0.95)


def _sparks(ctx, ph):
    t = (ph - 0.38) / 0.12
    if not 0 <= t <= 1:
        return
    fade = 1.0 - t * 0.6
    cx, cy = CONTACT
    _glow(ctx, cx, cy, 8 * (1 - 0.5 * t), (1.0, 0.95, 0.7), 0.6 * fade)
    _glow(ctx, cx, cy, 4.5 * (1 - 0.5 * t), (1.0, 0.92, 0.55), 0.9 * fade)
    for i in range(5):
        a = math.radians(-20 + i * 40)
        r0 = 9 + 14 * t
        r1 = r0 + 10
        ctx.move_to(cx + r0 * math.cos(a), cy + r0 * math.sin(a))
        ctx.line_to(cx + r1 * math.cos(a), cy + r1 * math.sin(a))
        ctx.set_line_width(1.8)
        _set(ctx, (1.0, 0.85, 0.4), fade)
        ctx.stroke()


def _crack(ctx, dark):
    pts = [(48, 32), (45, 28), (48, 24), (45, 19)]
    _polyline(ctx, pts, dark, 1.4)
    _seg(ctx, (48, 24), (53, 23), 1.1, dark, outline=False)


def _patina(ctx, pts):
    """Gỉ xanh bám phần tối phía dưới và gần cổ lưỡi."""
    ctx.save()
    _path(ctx, pts)
    ctx.clip()
    for (x, y, rx, ry) in ((52, 37, 10.0, 3.6), (34, 29, 6.0, 2.6), (62, 29, 5.0, 3.0), (46, 14, 7.0, 2.4)):
        ctx.save()
        ctx.translate(x, y)
        ctx.scale(rx, ry)
        ctx.arc(0, 0, 1.0, 0, math.tau)
        ctx.restore()
        _set(ctx, PATINA, 0.55)
        ctx.fill()
    ctx.restore()


def _engraving(ctx, blade, dark):
    """Hoa văn khắc: zigzag ở cổ lưỡi, hai đường song song mép cắt, sống giữa."""
    ctx.save()
    _path(ctx, blade)
    ctx.clip()
    zz = [(40 + i * 3.8, 12.5 + (2.8 if i % 2 else 0)) for i in range(8)]
    _polyline(ctx, zz, dark, 1.3, 0.95)
    edge = [p for p in blade[4:-3]]
    for k in (0.15, 0.28):
        pts = [(46 + (x - 46) * (1 - k), 16 + (y - 16) * (1 - k)) for x, y in edge]
        _polyline(ctx, pts, dark, 1.2, 0.8)
    _polyline(ctx, [(46, 17), (46.5, 30)], shade(BRONZE, 0.45), 1.4, 0.85)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ rìu đồng. Gốc = chỗ cầm tay. state: normal | burning | broken."""
    cord = hex2rgb(kit.get("mau_co", "#B71C1C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    broken = state == "broken"
    burning = state == "burning"
    blade = BLADE_BROKEN if broken else BLADE
    ang = math.radians(_rot(anim, ph))

    ctx.save()

    # 1. bóng đổ thế giới
    _world_shadow(ctx, HANDLE_RECT, ang, a=0.26)
    _world_shadow(ctx, blade, ang, a=0.36)
    _world_shadow(ctx, SOCKET, ang, a=0.28)

    ctx.rotate(ang)

    # 2. cán gỗ
    _lit_poly(ctx, HANDLE_RECT, shade(WOOD, 0.55), WOOD, WOOD_HI, lw=1.8, s=1.2, hs=0.7)
    for x in (9, 27, 34):
        _seg(ctx, (x, -0.8), (x + 6, -0.8), 0.7, shade(WOOD, 0.7), outline=False)

    # 3. dây quấn cán + tua rua
    for x in (12, 16.5, 21):
        _seg(ctx, (x, -3.9), (x + 2.4, 3.9), 2.4, cord, outline=False)
        _seg(ctx, (x + 1.9, -3.9), (x + 3.6, 3.9), 1.0, shade(cord, 0.55), outline=False)
    _seg(ctx, (1, 0), (-3, 7), 2.2, cord)
    _seg(ctx, (1, 0), (-6, 5), 2.0, shade(cord, 0.8))
    _circle(ctx, -3.5, 8.5, 2.1, trim, lw=1.2)

    # 4. lưỡi đồng
    dark = shade(BRONZE, 0.48)
    _lit_poly(ctx, blade, dark, BRONZE_MID, BRONZE_HI, lw=2.4, s=2.6, hs=0.8)
    _engraving(ctx, blade, shade(BRONZE, 0.36))
    _patina(ctx, blade)
    if broken:
        _crack(ctx, shade(BRONZE, 0.25))

    # 5. mép cắt vát sáng: cắt trong lưỡi để không thò ra ngoài nét viền
    ctx.save()
    _path(ctx, blade)
    ctx.clip()
    edge = [(x - (x - 46) * 0.03, y - 1.3) for x, y in blade[4:-3]]
    _polyline(ctx, edge, EDGE_RGB, 1.6, 0.95)
    _polyline(ctx, [blade[-1], blade[-2], blade[-3]], BRONZE_RIM, 1.4, 0.8)
    ctx.restore()
    _path(ctx, blade)
    ctx.set_line_width(2.4)
    ctx.set_line_join(1)
    _set(ctx, OUTLINE)
    ctx.stroke()

    # 6. ống tra cán bằng đồng, có đai gờ và đinh tán
    _lit_poly(ctx, SOCKET, shade(BRONZE, 0.45), shade(BRONZE, 0.85), BRONZE_HI, lw=2.0, s=1.5, hs=0.8)
    _seg(ctx, (54, -6.5), (54, 7.5), 1.6, shade(BRONZE, 0.4), outline=False)
    _seg(ctx, (38.5, 5), (53.5, 5), 1.2, shade(BRONZE, 0.4), outline=False)
    _circle(ctx, 42, -1.5, 1.3, shade(BRONZE, 0.3), outline=False)
    _circle(ctx, 41.6, -1.9, 0.5, BRONZE_RIM, outline=False)

    # 7. mũi cán nhô qua ống tra
    _poly(ctx, [(54, -2.8), (61, -2.8), (61, 2.8), (54, 2.8)], shade(WOOD, 0.85), lw=1.4)

    # 8. hiệu ứng
    if burning:
        _burning(ctx, ph)
    if anim in ("attack", "chop", "slash"):
        _sparks(ctx, ph)

    ctx.restore()
