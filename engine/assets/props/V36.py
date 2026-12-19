# -*- coding: utf-8 -*-
"""V36 - Dùi đục thuyền (đạo cụ đặc chủng, Đại Việt thế kỷ 13).

Gắn với truyền thuyết Yết Kiêu lặn xuống đục đáy thuyền giặc.
Gốc tọa độ = chỗ cầm; vật dụng hướng sang phải, mũi chúc nhẹ xuống.
Đơn vị: 100 = 1,8 m (dùi dài ~0,8 m ~ 44 đơn vị).

Ánh sáng: một nguồn chính ở trên-trái. Mọi gradient theo chiều dọc:
mép trên sáng, mép dưới tối. Bóng đổ rơi xuống-phải, gồm hai lớp:
lớp đậm sát vật và lớp mờ rộng hơn. Cổ đồng và vải quấn hắt bóng
(ambient occlusion) lên cán gỗ.

anim:  "idle"  - cầm nghiêng nhẹ, vải tung nhẹ
       "drill" - đẩy mũi tới lui theo ph (dùng khi đục)
state: "normal" | "broken" (mũi gãy) | "burning" (cán cháy đen, có than lửa)
"""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

TAU = math.tau

META = {"id": "V36", "ten": "Dùi đục thuyền", "length_m": 0.8, "kind": "prop"}

# hướng tới nguồn sáng chính (x, y); âm = trái, âm = trên
LIGHT = (-0.55, -0.83)
_WOOD = (0.46, 0.31, 0.18)
_IRON = (0.66, 0.68, 0.70)


def _thrust(anim, ph):
    """Độ đẩy tới của mũi đục (đơn vị vẽ)."""
    if anim == "drill":
        return 6.0 * max(0.0, math.sin(TAU * ph))
    return 0.0


def _items(kit, ph, anim, state):
    """Danh sách hình học theo thứ tự vẽ từ sau ra trước."""
    s = math.sin(TAU * ph)
    burning = state == "burning"
    broken = state == "broken"

    wood = (0.16, 0.11, 0.08) if burning else _WOOD
    wood_lit = mix(wood, (1, 1, 1), 0.38)
    wood_mid = mix(wood, (1, 1, 1), 0.08)
    wood_dark = shade(wood, 0.52)
    wood_grain = mix(wood, (1, 1, 1), 0.45)
    occl = shade(wood, 0.30)           # bóng hắt của vòng đồng/vải lên cán

    iron = _IRON
    steel = shade(iron, 0.62)
    edge = mix(iron, (1, 1, 1), 0.82)
    spec = mix(iron, (1, 1, 1), 0.92)

    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    cloth_lit = mix(cloth, (1, 1, 1), 0.22)
    cloth_dark = shade(cloth, 0.50)

    brass = hex2rgb(kit.get("mau_vien", "#FFC107"))
    brass_lit = mix(brass, (1, 1, 1), 0.55)
    brass_dark = shade(brass, 0.45)

    L = []
    # đuôi vải thắt nút: vẽ trước để nằm sau cán
    flut = (3.0 if anim == "drill" else 1.0) * s
    L.append(("gpoly", [(-7.0, 1.5), (-12.5, 3.6), (-15.5 + flut, 10.5),
                        (-11.5 + flut * 0.6, 10.0), (-8.0, 4.5)],
              cloth_lit, cloth_dark, 1.5, 10.5, 1.2))
    L.append(("seg", (-12.0, 6.0), (-13.2 + flut * 0.5, 9.0), 0.6, cloth_dark, False))
    L.append(("gpoly", [(-7.0, -1.0), (-12.0, -2.6), (-13.0 - flut * 0.4, 3.6),
                        (-9.0, 3.0)],
              cloth_lit, cloth_dark, -2.6, 3.6, 1.2))
    # quả nắm đầu cán: bóng cầu với điểm sáng trên-trái
    L.append(("circle", -16.0, 0.0, 3.8, wood_dark, True, 1.3))
    L.append(("circle", -16.0, 0.0, 2.6, wood_mid, False, 0))
    L.append(("circle", -17.4, -1.5, 1.0, wood_lit, False, 0))
    # cán gỗ tròn: ba dải sáng-giữa-tối theo chiều dọc
    L.append(("gpoly", [(-13.0, -3.4), (4.0, -3.8), (4.0, 3.6), (-13.0, 3.4)],
              wood_lit, wood_dark, -3.8, 3.6, 1.4))
    L.append(("seg", (-12.0, -2.4), (3.0, -2.6), 0.7, wood_grain, False))
    L.append(("seg", (-12.0, 1.9), (2.0, 2.0), 0.8, wood_dark, False))
    L.append(("seg", (-11.0, 0.9), (2.0, 1.0), 0.4, shade(wood, 0.50), False))
    L.append(("seg", (-4.0, -1.4), (-1.5, -1.5), 0.4, shade(wood, 0.50), False))
    # vải quấn cán (màu áo quân Trần) với nếp gấp nghiêng
    L.append(("gpoly", [(-6.5, -4.3), (-1.0, -4.5), (-1.0, 4.5), (-6.5, 4.3)],
              cloth_lit, cloth_dark, -4.5, 4.5, 1.2))
    L.append(("seg", (-5.6, -3.6), (-4.6, 3.8), 0.7, cloth_dark, False))
    L.append(("seg", (-3.2, -3.8), (-2.4, 4.0), 0.6, cloth_dark, False))
    L.append(("seg", (-5.9, -3.9), (-5.2, -1.5), 0.5, cloth_lit, False))
    # bóng hắt lên cán ngay sau vải quấn và cổ đồng
    L.append(("poly", [(-0.8, -3.0), (3.4, -3.2), (3.4, 3.4), (-0.8, 3.2)], occl, False, 0))
    # cổ đồng: sáng trên, tối dưới, vệt phản quang và viền tối
    L.append(("gpoly", [(4.0, -4.4), (8.4, -4.4), (8.4, 4.4), (4.0, 4.4)],
              brass_lit, brass_dark, -4.4, 4.4, 1.3))
    L.append(("seg", (5.0, -2.8), (5.0, 1.6), 0.8, mix(brass, (1, 1, 1), 0.85), False))
    L.append(("seg", (7.4, -1.0), (7.4, 3.2), 0.7, brass_dark, False))
    L.append(("seg", (4.6, 3.6), (8.0, 3.6), 0.5, shade(brass, 0.35), False))

    # thân sắt vuông: mép trên sáng, đáy tối
    end = 26.0 if broken else 39.0
    L.append(("gpoly", [(8.4, -1.9), (end, -1.7), (end, 1.7), (8.4, 1.9)],
              edge, steel, -1.9, 1.9, 1.2))
    L.append(("seg", (9.5, -1.2), (end - 1.0, -1.1), 0.5, spec, False))
    L.append(("seg", (9.5, 1.3), (end - 1.0, 1.4), 0.6, shade(steel, 0.65), False))

    if broken:
        # mũi gãy: mép răng cưa, mặt gãy sáng vì lộ kim loại mới
        L.append(("gpoly", [(26.0, -1.8), (26.0, 1.8), (28.5, 1.0), (27.5, 0.1), (30.5, -1.4)],
                  edge, steel, -1.8, 1.8, 1.1))
    else:
        # lưỡi đục: thân thon dần, đầu vát thành cạnh cắt hẹp
        blade = [(39.0, -2.8), (46.0, -2.8), (50.2, -1.5), (51.6, 0.0),
                 (50.2, 1.5), (46.0, 2.8), (39.0, 2.8)]
        L.append(("gpoly", blade, edge, steel, -2.8, 2.8, 1.3))
        # mặt vát phía dưới (tối) tách khỏi mặt đứng (sáng)
        L.append(("poly", [(39.0, 0.3), (50.8, 0.0), (50.2, 1.5), (46.0, 2.8), (39.0, 2.8)],
                  shade(steel, 0.8), False, 0))
        # cạnh cắt sáng và phản quang dọc thân lưỡi
        L.append(("seg", (49.6, -1.0), (50.6, 0.0), 0.8, spec, False))
        L.append(("seg", (40.0, -1.9), (46.0, -1.9), 0.6, mix(iron, (1, 1, 1), 0.6), False))
        L.append(("seg", (40.0, 2.0), (46.0, 2.0), 0.4, shade(steel, 0.55), False))

    if burning:
        # quầng lửa mờ rồi đến than hồng
        for (x, y, r, c, a) in ((-9.0, -4.8, 4.5, (1.0, 0.5, 0.1), 0.30),
                                (-2.5, 4.6, 3.5, (1.0, 0.6, 0.15), 0.30),
                                (1.5, -4.6, 3.0, (0.95, 0.3, 0.05), 0.30)):
            L.append(("glow", x, y, r, c, a))
        L.append(("circle", -9.0, -4.8, 1.5, (1.0, 0.45, 0.1), False, 0))
        L.append(("circle", -2.5, 4.6, 1.1, (1.0, 0.75, 0.25), False, 0))
        L.append(("circle", 1.5, -4.6, 0.9, (0.95, 0.3, 0.05), False, 0))
    return L


def _grad(y0, y1, c_top, c_bot):
    """Gradient dọc ba điểm: sáng ở đỉnh, chuyển nhanh về trung tính rồi tối dần."""
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgb(0.0, *c_top)
    g.add_color_stop_rgb(0.30, *mix(c_top, c_bot, 0.12))
    g.add_color_stop_rgb(0.70, *mix(c_top, c_bot, 0.65))
    g.add_color_stop_rgb(1.0, *c_bot)
    return g


def _path(ctx, pts):
    ctx.new_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _draw_item(ctx, it):
    k = it[0]
    if k == "gpoly":
        _, pts, c_top, c_bot, y0, y1, lw = it
        _path(ctx, pts)
        ctx.set_source(_grad(y0, y1, c_top, c_bot))
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        ctx.set_source_rgb(*OUTLINE)
        ctx.stroke()
    elif k == "poly":
        _poly(ctx, it[1], it[2], outline=it[3], lw=it[4])
    elif k == "circle":
        _circle(ctx, it[1], it[2], it[3], it[4], outline=it[5], lw=it[6] if len(it) > 6 else 2.0)
    elif k == "seg":
        _seg(ctx, it[1], it[2], it[3], it[4], outline=it[5])
    elif k == "glow":
        _, x, y, r, c, a = it
        g = cairo.RadialGradient(x, y, 0, x, y, r * 2.2)
        g.add_color_stop_rgba(0.0, c[0], c[1], c[2], a)
        g.add_color_stop_rgba(1.0, c[0], c[1], c[2], 0.0)
        ctx.set_source(g)
        ctx.arc(x, y, r * 2.2, 0, TAU)
        ctx.fill()


def _shadow_shape(ctx, it):
    """Vẽ hình dạng của mục để dùng làm bóng; không tô màu."""
    k = it[0]
    if k in ("gpoly", "poly"):
        _path(ctx, it[1])
        ctx.fill()
    elif k == "circle":
        ctx.new_path()
        ctx.arc(it[1], it[2], it[3], 0, TAU)
        ctx.fill()
    elif k == "seg":
        ctx.set_line_cap(1)
        ctx.set_line_width(it[3] + 1.0)
        ctx.move_to(*it[1])
        ctx.line_to(*it[2])
        ctx.stroke()


def _shadow(ctx, items):
    """Bóng đổ hai lớp, lệch xuống-phải theo hướng ngược nguồn sáng.
    Lớp đậm sát vật (lệch ít) và lớp mờ rộng (lệch nhiều) tạo bóng có độ sâu."""
    dx, dy = -LIGHT[0] * 5.0, -LIGHT[1] * 5.0
    passes = ((0.45, 0.20), (1.0, 0.16), (1.7, 0.09))
    ctx.save()
    for scale, alpha in passes:
        ctx.save()
        ctx.translate(dx * scale, dy * scale)
        ctx.set_source_rgba(0.08, 0.05, 0.03, alpha)
        for it in items:
            if it[0] == "glow":
                continue
            _shadow_shape(ctx, it)
        ctx.restore()
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ dùi đục quanh gốc chỗ cầm.

    kit: dict quân phục (dùng mau_ao cho vải quấn, mau_vien cho vòng đồng).
    anim: "idle" | "drill"; ph trong [0, 1).
    state: "normal" | "broken" | "burning".
    """
    items = _items(kit, ph, anim, state)
    ctx.save()
    ctx.rotate(math.radians(8.0 if anim == "drill" else 4.0))
    ctx.translate(_thrust(anim, ph), 0.0)
    _shadow(ctx, items)
    for it in items:
        _draw_item(ctx, it)
    ctx.restore()
