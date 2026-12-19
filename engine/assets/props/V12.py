# -*- coding: utf-8 -*-
"""V12 - Kiếm thẳng (phương Bắc, mọi thời kỳ). Đạo cụ cận chiến kiểu cắt giấy 2D bằng cairo.

Gốc (0,0) = chỗ cầm tay. Lưỡi hướng sang phải khi góc = 0 (âm = hếch lên).
Đơn vị: 100 = 1,8 m. Nguồn sáng cố định trong thế giới ở phía trên-bên trái;
mặt sáng/tối được quyết định theo pháp tuyến thế giới nên kiếm xoay thì vệt sáng
vẫn ở đúng chỗ. Bóng đổ rơi về dưới-bên phải, vẽ bằng hai lớp (lõi đậm + vùng mờ
rộng) gộp nhóm để không đậm lên ở chỗ chồng."""
import math
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix, OUTLINE

META = {"id": "V12", "ten": "Kiếm thẳng", "length_m": 0.95, "kind": "weapon"}

TAU = math.tau
STEEL = (0.80, 0.82, 0.84)
STEEL_LIT = (0.93, 0.94, 0.96)
STEEL_DARK = (0.46, 0.50, 0.56)
BRONZE = (0.62, 0.48, 0.22)
BRONZE_LIT = (0.90, 0.78, 0.42)
CORD = (0.20, 0.12, 0.08)
TASSEL = (0.55, 0.10, 0.12)
SHADOW_RGB = (0.06, 0.04, 0.03)

# Hướng tới nguồn sáng trong thế giới (trên-trái), đã chuẩn hóa.
_LX, _LY = -0.55, -0.83
_LN = math.hypot(_LX, _LY)
LIGHT_TO = (_LX / _LN, _LY / _LN)
SHADOW_OFF = (0.55 * 7.0, 0.83 * 7.0)       # lõi bóng: ngược hướng nguồn sáng
SHADOW_OFF_SOFT = (0.55 * 11.0, 0.83 * 11.0)

# Hình học cục bộ. Chuôi -9..2.5, tay bảo vệ 2.5..5, lưỡi 5..44.
BLADE = [(5, -2.4), (8, -2.7), (20, -2.1), (38, -1.2), (44, 0.0),
         (38, 1.2), (20, 2.1), (8, 2.7), (5, 2.4)]
BLADE_TOP = [(5, 0), (5, -2.4), (8, -2.7), (20, -2.1), (38, -1.2), (44, 0.0)]
BLADE_BOT = [(5, 0), (44, 0.0), (38, 1.2), (20, 2.1), (8, 2.7), (5, 2.4)]

BLADE_BROKEN = [(5, -2.4), (8, -2.7), (20, -2.1), (25, -2.0), (27, -0.9), (24, 0.1),
                (27.5, 1.0), (25, 2.0), (20, 2.1), (8, 2.7), (5, 2.4)]
BROKEN_TOP = [(5, 0), (5, -2.4), (8, -2.7), (20, -2.1), (25, -2.0), (27, -0.9), (24, 0.1)]
BROKEN_BOT = [(5, 0), (24, 0.1), (27.5, 1.0), (25, 2.0), (20, 2.1), (8, 2.7), (5, 2.4)]
SHARD = [(31, -4.0), (35, -4.6), (37, -3.6), (33, -2.8)]

GUARD = [(2.5, -6.0), (5.0, -6.5), (5.0, 6.5), (2.5, 6.0)]
GUARD_TOP = [(2.5, 0.0), (2.5, -6.0), (5.0, -6.5), (5.0, 0.0)]
GUARD_BOT = [(2.5, 0.0), (5.0, 0.0), (5.0, 6.5), (2.5, 6.0)]
GRIP = [(-7.5, -2.3), (2.5, -2.3), (2.5, 2.3), (-7.5, 2.3)]
POMMEL = (-9.5, 0.0)
POMMEL_R = 2.6


def _pose(anim, ph):
    """Trả về (góc lưỡi độ, dịch ngang, biên độ đung tua)."""
    s = math.sin(TAU * ph)
    if anim == "walk":
        return -12 + 4 * s, 0.0, 3.0
    if anim == "run":
        return -16 + 7 * s, 0.0, 6.0
    if anim == "thrust":
        k = 0.5 - 0.5 * math.cos(TAU * ph)
        return -3.0, 14.0 * k, 2.0 + 4.0 * k
    if anim == "slash":
        t = min(max(ph, 0.0), 1.0)
        e = t * t * (3 - 2 * t)
        return -110 + 150 * e, 0.0, 5.0
    return -8 + 2 * s, 0.0, 1.0


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _facing(th):
    """>0 nếu mặt -y cục bộ của kiếm hướng về nguồn sáng (tính trong thế giới)."""
    nx, ny = math.sin(th), -math.cos(th)
    return nx * LIGHT_TO[0] + ny * LIGHT_TO[1]


def _tassel_geom(pom, ph, amp):
    """Hình học tua (thế giới). Tua luôn treo theo trọng lực, đung theo chuyển động."""
    px, py = pom
    sw = amp * math.sin(TAU * ph + 0.7)
    cx, cy = px + 0.35 * sw, py + 9.0
    yb = cy + 8.0 + 0.4 * sw
    quad = [(cx - 1.4, cy), (cx + 1.4, cy), (cx + 2.8, yb), (cx - 2.8, yb)]
    return (px, py), (cx, cy), yb, quad


def _cast_layer(ctx, sx, th, blade, broken, pom, tassel_quad, off, grow, alpha):
    """Một lớp bóng đã gộp nhóm: các phần chồng lên không đậm thêm."""
    dx, dy = off
    ctx.push_group()
    ctx.set_source_rgb(*SHADOW_RGB)
    ctx.save()
    ctx.translate(sx + dx, dy)
    ctx.rotate(th)
    shapes = [blade, GUARD, GRIP]
    if broken:
        shapes.append(SHARD)
    for pts in shapes:
        _path(ctx, pts)
        ctx.fill_preserve()
        if grow > 0:
            ctx.set_line_width(grow)
            ctx.set_line_join(1)
            ctx.stroke()
        else:
            ctx.new_path()
    ctx.arc(POMMEL[0], POMMEL[1], POMMEL_R + grow * 0.5, 0, TAU)
    ctx.fill()
    ctx.restore()
    ctx.save()
    ctx.translate(dx, dy)
    _path(ctx, tassel_quad)
    ctx.fill()
    ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)


def _soft_shadow(ctx, sx, th, blade, broken, pom, tassel_quad, alpha):
    # vùng mờ rộng nhạt phía ngoài, lõi đậm sát vật thể
    _cast_layer(ctx, sx, th, blade, broken, pom, tassel_quad, SHADOW_OFF_SOFT, 2.4, alpha * 0.40)
    _cast_layer(ctx, sx, th, blade, broken, pom, tassel_quad, SHADOW_OFF, 0.0, alpha)


def _tassel(ctx, pom, ph, amp):
    """Tua chuôi: dây, thân tua hai mặt theo nguồn sáng thế giới, sợi tua đung đưa."""
    p0, c, yb, quad = _tassel_geom(pom, ph, amp)
    cx, cy = c
    _seg(ctx, p0, (cx, cy), 1.2, CORD)
    _poly(ctx, quad, TASSEL, lw=1.0)
    # nguồn sáng bên trái-trên: mặt phải tối, vệt sáng bên trái
    _poly(ctx, [(cx + 0.2, cy), (cx + 1.4, cy), (cx + 2.8, yb), (cx + 0.6, yb)],
          shade(TASSEL, 0.6), outline=False)
    _seg(ctx, (cx - 0.9, cy + 1.0), (cx - 1.9, yb - 1.0), 0.6,
         mix(TASSEL, (1, 0.8, 0.5), 0.45), outline=False)
    for i in (-1, 0, 1):
        t0 = (cx + i * 1.6, yb)
        t1 = (cx + i * 2.0 + 0.3 * amp * math.sin(TAU * ph), yb + 4.0)
        col = mix(TASSEL, (1, 0.8, 0.4), 0.25) if i <= 0 else shade(TASSEL, 0.65)
        _seg(ctx, t0, t1, 0.9, col, outline=False)


def _blade_outline(ctx, pts):
    _path(ctx, pts)
    ctx.set_line_join(1)
    ctx.set_line_width(1.6)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke()


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ kiếm thẳng. Gốc = chỗ cầm tay; kiếm phương Bắc giữ màu cố định."""
    ph = ph % 1.0 if anim != "slash" else ph
    rot, sx, amp = _pose(anim, ph)
    th = math.radians(rot)
    cs, sn = math.cos(th), math.sin(th)
    pom = (sx + POMMEL[0] * cs, POMMEL[0] * sn)
    _, _, _, tassel_quad = _tassel_geom(pom, ph, amp)

    burning = state == "burning"
    broken = state == "broken"
    blade = BLADE_BROKEN if broken else BLADE
    top_half = BROKEN_TOP if broken else BLADE_TOP
    bot_half = BROKEN_BOT if broken else BLADE_BOT

    # mặt nào của kiếm đón sáng (trong thế giới)
    lit_is_top = _facing(th) > 0
    sgn = -1.0 if lit_is_top else 1.0           # vị trí y của mặt sáng cục bộ

    # 1) bóng đổ hai lớp
    _soft_shadow(ctx, sx, th, blade, broken, pom, tassel_quad, 0.24)

    # 2) kiếm (local)
    ctx.save()
    ctx.translate(sx, 0)
    ctx.rotate(th)

    lit, dark = STEEL_LIT, STEEL_DARK
    if burning:
        flick = 0.75 + 0.25 * math.sin(TAU * ph * 3.0)
        ctx.set_line_cap(1)
        ctx.set_source_rgba(1.0, 0.45, 0.10, 0.28 * flick)
        ctx.set_line_width(12)
        ctx.move_to(6, 0); ctx.line_to(42, 0); ctx.stroke()
        ctx.set_source_rgba(1.0, 0.70, 0.25, 0.45 * flick)
        ctx.set_line_width(6)
        ctx.move_to(6, 0); ctx.line_to(42, 0); ctx.stroke()
        lit = mix(STEEL_LIT, (1.0, 0.80, 0.50), 0.45)
        dark = mix(STEEL_DARK, (0.95, 0.35, 0.12), 0.55)
        for i in range(4):
            ex = 12 + i * 8.5
            ey = 1.5 * math.sin(i * 2.3 + ph * TAU * 2)
            _circle(ctx, ex, ey - 1.0, 1.1 + 0.5 * ((i + int(ph * 4)) % 2),
                    (1.0, 0.85, 0.35), outline=False)

    # lưỡi: nền tối, rồi tô nửa đón sáng; KHÔNG tô đen lên sau đó
    _poly(ctx, blade, dark, outline=False)
    lit_half = top_half if lit_is_top else bot_half
    _poly(ctx, lit_half, lit, outline=False)
    # chỗ sống lưỡi (fuller) và đường sáng/tối dọc cạnh
    end = 36 if not broken else 24
    _seg(ctx, (9, 0.0), (end, 0.0), 0.6, mix(dark, (0.3, 0.32, 0.36), 0.5), outline=False)
    edge = 1.45 * sgn
    _seg(ctx, (8, edge), (end - 2, edge * 0.5), 0.8, (0.99, 0.99, 1.0), outline=False)
    _seg(ctx, (9, edge * 1.3), (end - 3, edge * 0.7), 0.5, (1.0, 1.0, 1.0), outline=False)
    _seg(ctx, (8, -edge * 1.2), (end - 2, -edge * 0.6), 0.5, shade(STEEL, 0.35), outline=False)
    if broken:
        _seg(ctx, (24, -2.0), (27.5, 1.0), 0.9, shade(STEEL, 0.5), outline=False)
        _seg(ctx, (25.5, -1.9), (27.0, -0.9), 0.5, (0.98, 0.98, 1.0), outline=False)
        _poly(ctx, SHARD, mix(STEEL, STEEL_DARK, 0.4), lw=1.0)
        _seg(ctx, (31.5, -4.0), (35, -4.4), 0.5, (0.98, 0.98, 1.0), outline=False)
    _blade_outline(ctx, blade)

    # tay bảo vệ đồng: mặt sáng theo nguồn sáng
    g_lit_half = GUARD_TOP if lit_is_top else GUARD_BOT
    g_dark_half = GUARD_BOT if lit_is_top else GUARD_TOP
    g_lit = mix(BRONZE, BRONZE_LIT, 0.65)
    g_dark = shade(BRONZE, 0.62)
    _poly(ctx, GUARD, g_dark, outline=False)
    _poly(ctx, g_lit_half, g_lit, outline=False)
    _seg(ctx, (3.0, -5.6 * sgn), (4.6, -6.0 * sgn), 0.7, mix(BRONZE, (1, 0.95, 0.7), 0.5), outline=False)
    _path(ctx, GUARD)
    ctx.set_line_width(1.5); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    _circle(ctx, 3.7, -6.6, 1.2, BRONZE, lw=0.8)
    _circle(ctx, 3.7, 6.6, 1.2, BRONZE, lw=0.8)

    # chuôi bọc dây: sọc chéo, mặt sáng/tối theo nguồn sáng
    _poly(ctx, GRIP, CORD, lw=1.2)
    _seg(ctx, (-7.2, -1.6 * sgn), (2.2, -1.6 * sgn), 0.6, mix(CORD, (0.7, 0.55, 0.40), 0.35), outline=False)
    _seg(ctx, (-7.2, 1.7 * sgn), (2.2, 1.7 * sgn), 0.5, shade(CORD, 0.5), outline=False)
    for i in range(6):
        x = -6.8 + i * 1.7
        col = mix(CORD, (0.5, 0.40, 0.30), 0.40) if i % 2 == 0 else shade(CORD, 0.6)
        _seg(ctx, (x, -2.3), (x + 1.2, 2.3), 0.7, col, outline=False)
    _seg(ctx, (-7.8, -2.5), (-7.8, 2.5), 0.9, shade(BRONZE, 0.85), outline=False)
    ctx.restore()

    # 3) đầu chuôi tròn đồng: vẽ theo thế giới để ánh sáng không đổi khi xoay
    _circle(ctx, pom[0], pom[1], POMMEL_R, shade(BRONZE, 0.55), lw=1.4)
    _circle(ctx, pom[0] - 0.3, pom[1] - 0.3, POMMEL_R * 0.78, BRONZE, outline=False)
    _circle(ctx, pom[0] - 0.9, pom[1] - 1.0, POMMEL_R * 0.32, BRONZE_LIT, outline=False)
    _circle(ctx, pom[0] - 1.2, pom[1] - 1.3, 0.6, (1.0, 0.97, 0.80), outline=False)

    # 4) tua chuôi (theo thế giới, luôn treo xuống)
    _tassel(ctx, pom, ph, amp)
