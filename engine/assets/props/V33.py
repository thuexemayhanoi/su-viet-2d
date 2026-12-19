# -*- coding: utf-8 -*-
"""V33 - Súng hỏa mai (musket), đạo cụ hỏa khí thế kỷ 18.
Gốc tọa độ = chỗ tay cầm (gần cổ súng), súng hướng sang phải.
100 đơn vị = 1,8 m; súng dài khoảng 1,45 m ≈ 80 đơn vị.
Nguồn sáng: mặt trời cao phía trên-trái, bóng đổ hắt xuống phải-dưới."""
import math
import cairo
from engine.rig import _poly, _circle, hex2rgb, shade, mix, OUTLINE

META = {"id": "V33", "ten": "Súng hỏa mai", "length_m": 1.45, "kind": "weapon"}

WOOD = (0.52, 0.33, 0.17)
STEEL = (0.36, 0.37, 0.40)
STEEL_HI = (0.72, 0.74, 0.78)
SMOKE = (0.78, 0.78, 0.76)
FIRE_Y = (1.0, 0.92, 0.45)
FIRE_O = (1.0, 0.45, 0.10)
LIGHT = (1.0, 0.95, 0.82)      # màu ánh sáng mặt trời ấm
SHADOW_RGB = (0.08, 0.05, 0.03)
TAU = math.tau


def _build(kit, anim, ph, state):
    """Trả về (polys, circs). poly = (pts, màu, có_viền); circ = (x, y, r, màu, có_viền)."""
    brass = mix(hex2rgb(kit.get("mau_vien", "#FFC107")), (0.25, 0.15, 0.05), 0.35)
    tassel = hex2rgb(kit.get("mau_co", "#B71C1C"))
    burnt = state == "burning"
    wood = mix(WOOD, (0.08, 0.05, 0.03), 0.6) if burnt else WOOD
    wood_d = shade(wood, 0.7)
    wood_dd = shade(wood, 0.5)
    ring = shade(wood, 0.8)
    bend = 6.0 if state == "broken" else 0.0
    hammer_dy = 5.0 if (anim == "fire" and ph > 0.55) else 0.0
    rod_dx = 0.0
    if anim == "reload":
        t = min(1.0, max(0.0, (ph - 0.15) / 0.6))
        rod_dx = 30.0 * math.sin(math.pi * t)

    P = []
    C = []

    # thanh thông nòng: đi theo độ võng của nòng khi broken
    rb = bend * 0.5
    rod = [(18 + rod_dx, 2.4 + rb), (54 + rod_dx, 2.4 + rb), (57 + rod_dx, 3.6 + rb),
           (54 + rod_dx, 4.8 + rb), (18 + rod_dx, 4.8 + rb)]
    P.append((rod, shade(wood, 1.05), True))
    P.append(([(57 + rod_dx, 2.0 + rb), (60 + rod_dx, 3.6 + rb), (57 + rod_dx, 5.2 + rb)], ring, True))
    # đầu thông nòng bằng đồng (núm)
    P.append(([(58 + rod_dx, 2.2 + rb), (61 + rod_dx, 2.6 + rb), (61 + rod_dx, 4.4 + rb), (58 + rod_dx, 4.8 + rb)],
              brass, True))
    for px in (22, 40):
        P.append(([(px + rod_dx, 0.2 + rb), (px + 4 + rod_dx, 0.2 + rb), (px + 4 + rod_dx, 5.6 + rb),
                   (px + rod_dx, 5.6 + rb)], STEEL, True))

    # báng súng: mặt sáng (trên), mặt tối (dưới) và chuyển tông
    P.append(([(-26, -9), (-4, -9), (8, -6), (12, -1), (10, 3), (2, 5), (-14, 6), (-26, 5)], wood, True))
    P.append(([(-26, -1.5), (10, -0.5), (2, 5), (-14, 6), (-26, 5)], wood_d, False))
    P.append(([(-26, 4.2), (-14, 6), (2, 5), (10, 3), (6, 4.4), (-10, 4.6), (-26, 3.4)], wood_dd, False))
    # bản kê má
    P.append(([(-4, -9), (6, -6.2), (6.5, -4.6), (-3, -7.2)], mix(wood, (1, 1, 1), 0.12), False))
    # ốp báng đồng và đinh đồng ở đuôi báng
    P.append(([(-27, -10), (-23, -10), (-23, 6.5), (-27, 6.5)], brass, True))
    P.append(([(-27, -10), (-23, -10), (-23, -8.8), (-27, -8.8)], mix(brass, (1, 1, 1), 0.3), False))
    C.append((-17.0, -6.5, 0.9, brass, True))
    C.append((-17.0, 2.5, 0.9, brass, True))

    # vòng cò và cò
    P.append(([(5, -3), (6.6, -3), (7.6, 4), (11, 6), (14.5, 4), (14.5, -3), (16, -3), (16, 5), (11, 8), (6, 6)],
              STEEL, True))
    P.append(([(9.2, -2), (10.4, -2), (10.4, 3), (9.2, 3)], shade(STEEL, 0.8), False))

    # hộp khóa, chảo mồi và búa
    P.append(([(-2, -12), (16, -12), (16, -4), (-2, -4)], mix(STEEL, (0.15, 0.15, 0.18), 0.35), True))
    P.append(([(-2, -4), (16, -4), (16, -3), (-2, -3)], shade(STEEL, 0.5), False))
    P.append(([(16, -12), (24, -12), (24, -9), (16, -9)], STEEL_HI, False))
    # chảo mồi: lộ ra phía trước khóa, nắp chảo bật mở
    P.append(([(-4, -6), (1, -6), (1, -2.5), (-4, -2.5)], shade(STEEL, 0.75), True))
    P.append(([(-5, -7.4), (1.5, -7.4), (1.5, -6), (-5, -6)], STEEL_HI, False))
    C.append((4.5, -8.0, 0.9, shade(STEEL, 0.55), False))      # đinh tán khóa
    C.append((12.5, -8.0, 0.9, shade(STEEL, 0.55), False))
    hy = hammer_dy
    P.append(([(1, -12 + hy), (7, -12 + hy), (7, -17 + hy), (4, -22 + hy), (1, -20 + hy), (3, -17 + hy), (1, -16 + hy)],
              STEEL, True))
    P.append(([(1, -12 + hy), (2.5, -12 + hy), (2.5, -16 + hy), (1, -16 + hy)], shade(STEEL, 0.6), False))

    # nòng súng
    barrel = [(14, -8.6), (50, -7.6 + bend * 0.5), (60, -7.0 + bend), (60, -1.0 + bend),
              (50, 0.0 + bend * 0.5), (14, 0.6)]
    P.append((barrel, STEEL, True))
    P.append(([(14, -8.6), (50, -7.6 + bend * 0.5), (50, -6.6 + bend * 0.5), (14, -7.6)], STEEL_HI, False))
    P.append(([(14, -1.4), (50, -0.4 + bend * 0.5), (60, -1.0 + bend), (14, 0.6)], shade(STEEL, 0.55), False))
    # đai nòng bằng đồng
    for bx in (29, 43):
        P.append(([(bx, -10 + bend * 0.3), (bx + 4, -9.6 + bend * 0.3), (bx + 4, 1.2 + bend * 0.3),
                   (bx, 1.0 + bend * 0.3)], brass, True))
    # miệng loe nòng
    P.append(([(57.5, -8.8 + bend), (63.5, -9.8 + bend), (63.5, 0.6 + bend), (57.5, -0.9 + bend)], STEEL, True))
    P.append(([(57.5, -8.8 + bend), (63.5, -9.8 + bend), (63.5, -8.6 + bend), (57.5, -7.8 + bend)], STEEL_HI, False))
    # ngắm trước và sau
    P.append(([(55.5, -8.4 + bend), (57, -8.4 + bend), (56.2, -11 + bend)], STEEL_HI, True))
    P.append(([(17.5, -9.4), (19.5, -9.4), (19.5, -11.8), (17.5, -11.8)], STEEL, True))
    C.append((63.0, -4.3 + bend, 1.9, (0.05, 0.05, 0.05), False))

    # dây đỏ và tua (màu cờ của kit)
    P.append(([(12.4, 7.5), (13.6, 7.5), (14.2, 17), (11.8, 17)], shade(tassel, 0.8), False))
    C.append((13.0, 18.0, 2.8, tassel, True))
    P.append(([(11.2, 19.5), (14.8, 19.5), (15.6, 25), (10.4, 25)], tassel, True))

    if state == "broken":
        P.append(([(-7, -9), (-5, -9), (0, 3), (-2, 3)], (0.10, 0.06, 0.03), False))
    return P, C


def _ground_shadow(ctx, state):
    """Bóng tiếp xúc (ambient occlusion) bằng gradient radial mềm, không có mép cứng."""
    a = 0.16 if state == "burning" else 0.30
    for cx, cy, rx, ry, k in ((-8.0, 8.0, 24.0, 3.2, 1.0), (48.0, 9.0, 18.0, 2.4, 0.7)):
        ctx.save()
        ctx.translate(cx, cy)
        ctx.scale(rx, ry)
        g = cairo.RadialGradient(0, 0, 0.0, 0, 0, 1.0)
        g.add_color_stop_rgba(0.0, SHADOW_RGB[0], SHADOW_RGB[1], SHADOW_RGB[2], a * k)
        g.add_color_stop_rgba(0.6, SHADOW_RGB[0], SHADOW_RGB[1], SHADOW_RGB[2], a * k * 0.6)
        g.add_color_stop_rgba(1.0, SHADOW_RGB[0], SHADOW_RGB[1], SHADOW_RGB[2], 0.0)
        ctx.set_source(g)
        ctx.arc(0, 0, 1.0, 0, TAU)
        ctx.fill()
        ctx.restore()


def _shadow(ctx, polys, circs):
    """Bóng đổ hắt xuống phải-dưới, gộp một nhóm duy nhất nên vùng chồng không đậm.
    Hai lớp: lớp đậm sát vật thể (offset nhỏ), lớp nhạt xa hơn (offset lớn) để tạo
    độ mờ dần thay vì các bản sao rời rạc."""
    for dx, dy, a in ((3.0, 4.0, 0.20), (6.0, 8.0, 0.12)):
        ctx.push_group()
        ctx.set_source_rgba(SHADOW_RGB[0], SHADOW_RGB[1], SHADOW_RGB[2], 1.0)
        for pts, _col, _ol in polys:
            ctx.move_to(pts[0][0] + dx, pts[0][1] + dy)
            for x, y in pts[1:]:
                ctx.line_to(x + dx, y + dy)
            ctx.close_path()
            ctx.fill()
        for x, y, rad, _col, _ol in circs:
            ctx.arc(x + dx, y + dy, rad, 0, TAU)
            ctx.fill()
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(a)


def _highlights(ctx, state):
    """Ánh sáng trên-trái: dải sáng ấm ở mép trên, bóng nhẹ ở mép dưới."""
    k = 0.45 if state != "burning" else 0.2
    ctx.set_line_cap(1)
    ctx.set_line_width(1.1)
    ctx.set_source_rgba(LIGHT[0], LIGHT[1], LIGHT[2], k)
    ctx.move_to(-22, -7.8); ctx.line_to(-6, -7.8); ctx.stroke()
    ctx.move_to(-2, -11.2); ctx.line_to(14, -11.2); ctx.stroke()
    ctx.move_to(16, -11.2); ctx.line_to(23, -11.2); ctx.stroke()
    ctx.move_to(16, -7.2); ctx.line_to(40, -6.2); ctx.stroke()
    ctx.set_source_rgba(0.05, 0.03, 0.02, 0.35)
    ctx.set_line_width(1.0)
    ctx.move_to(-22, 4.6); ctx.line_to(0, 4.4); ctx.stroke()


def _grain(ctx, kit, state):
    """Vân gỗ bám theo hình báng: đường cong mảnh, mờ dần về phía đuôi và mép dưới."""
    base = 0.22 if state != "burning" else 0.10
    for i, (y, x0) in enumerate(((-6.5, -24), (-4.0, -22), (-1.5, -19), (1.0, -16))):
        a = base * (1.0 - 0.15 * i)
        ctx.set_line_width(0.7)
        ctx.set_source_rgba(0.22, 0.12, 0.05, a)
        ctx.move_to(x0, y)
        ctx.curve_to(x0 + 7, y + 0.8, x0 + 13, y - 0.7, x0 + 20, y + 0.2)
        ctx.stroke()


def _dot(ctx, x, y, rad, rgb, a):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.arc(x, y, rad, 0, TAU)
    ctx.fill()


def _glow(ctx, x, y, r, rgb, a):
    """Quầng sáng mềm bằng radial gradient."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(r, r)
    g = cairo.RadialGradient(0, 0, 0.0, 0, 0, 1.0)
    g.add_color_stop_rgba(0.0, rgb[0], rgb[1], rgb[2], a)
    g.add_color_stop_rgba(0.5, rgb[0], rgb[1], rgb[2], a * 0.45)
    g.add_color_stop_rgba(1.0, rgb[0], rgb[1], rgb[2], 0.0)
    ctx.set_source(g)
    ctx.arc(0, 0, 1.0, 0, TAU)
    ctx.fill()
    ctx.restore()


def _flash(ctx, ph):
    """Ánh chớp đầu nòng: lõi trắng, vầng vàng, tia lửa ngắn và khói bay ra."""
    mx, my = 64.0, -4.5
    if 0.55 < ph < 0.7:
        k = 1.0 - abs(ph - 0.62) / 0.08
        _glow(ctx, mx + 4, my, 14 + 10 * k, FIRE_Y, 0.85 * k)
        for i in range(6):
            ang = -0.8 + i * 0.32
            L = (9 + 7 * k) * (0.6 + 0.4 * ((i * 7) % 3) / 2)
            x1, y1 = mx + 2 + L * 0.5 * math.cos(ang), my + L * 0.5 * math.sin(ang)
            x2, y2 = mx + 2 + L * math.cos(ang), my + L * math.sin(ang)
            ctx.set_line_width(2.6 - 1.2 * (i % 2))
            ctx.set_line_cap(1)
            ctx.set_source_rgba(FIRE_O[0], FIRE_O[1], FIRE_O[2], 0.8)
            ctx.move_to(mx, my)
            ctx.line_to(x2, y2)
            ctx.stroke()
            ctx.set_source_rgba(FIRE_Y[0], FIRE_Y[1], FIRE_Y[2], 0.95)
            ctx.set_line_width(1.2)
            ctx.move_to(mx, my)
            ctx.line_to(x1, y1)
            ctx.stroke()
        _dot(ctx, mx + 2, my, 5 * k + 2, FIRE_Y, 0.95)
        _dot(ctx, mx + 3, my, 2.5 * k + 1, (1, 1, 1), 0.95)
    if ph > 0.6 or ph < 0.1:
        t = (ph - 0.6) % 1.0 if ph > 0.6 else ph + 0.4
        for j in range(3):
            u = min(1.0, t + j * 0.08)
            _dot(ctx, mx + 6 + 36 * u, my - 14 * u - j * 2, 4 + 14 * u, SMOKE, 0.5 * (1 - u))


def _fire(ctx, ph):
    """Lửa và khói khi súng cháy; quầng lửa lan mềm quanh báng."""
    flick = 0.85 + 0.15 * math.sin(TAU * ph * 3)
    _glow(ctx, -12, -6, 34, (1.0, 0.5, 0.15), 0.22 * flick)
    _glow(ctx, -12, -6, 18, (1.0, 0.65, 0.25), 0.18 * flick)
    for i in range(4):
        fl = math.sin(TAU * ph * 2 + i * 1.7)
        x = -22 + i * 7 + fl * 1.5
        y = -11 - (2 + 2 * abs(fl)) * (1 + i % 2)
        _glow(ctx, x, y, 6 + abs(fl), FIRE_O, 0.5)
        _dot(ctx, x, y, 3.5 + 1.5 * abs(fl), FIRE_O, 0.9)
        _dot(ctx, x, y + 1, 1.8 + abs(fl), FIRE_Y, 0.95)
    for j in range(3):
        t = (ph + j / 3.0) % 1.0
        _dot(ctx, -14 + 6 * math.sin(TAU * t), -14 - 40 * t, 3 + 8 * t, SMOKE, 0.35 * (1 - t))


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ súng hỏa mai. Gốc = chỗ tay cầm. state: normal | burning | broken."""
    ph = ph % 1.0
    polys, circs = _build(kit, anim, ph, state)
    ctx.save()
    _ground_shadow(ctx, state)
    _shadow(ctx, polys, circs)
    if state == "burning":
        _fire(ctx, ph)
    for pts, col, ol in polys:
        _poly(ctx, pts, col, outline=ol, lw=1.4)
    for x, y, rad, col, ol in circs:
        _circle(ctx, x, y, rad, col, outline=ol, lw=1.4)
    _grain(ctx, kit, state)
    _highlights(ctx, state)
    if anim == "fire":
        _flash(ctx, ph)
    ctx.restore()
