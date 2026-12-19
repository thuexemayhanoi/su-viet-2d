# -*- coding: utf-8 -*-
"""V24 – Mộc ghép bọc rơm ướt (Tây Sơn, 1789, Ngọc Hồi).
Đạo cụ phòng thủ kiểu shield_wall, cutout 2D bằng cairo.
Gốc tọa độ: điểm chạm đất giữa tấm mộc, hướng sang phải. 100 đơn vị = 1,8 m.
Chỉ dùng math, cairo, random.Random(seed) cố định. Không đọc file, không mạng."""
import math
import random
import cairo
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix, OUTLINE, draw_human

META = {"id": "V24", "ten": "Mộc ghép bọc rơm ướt", "length_m": 1.4, "kind": "prop"}

W, H, T = 80.0, 108.0, 12.0
TAU = math.tau
BAMBOO = (0.50, 0.44, 0.20)
BAMBOO_HI = (0.82, 0.76, 0.46)
STRAW = (0.80, 0.68, 0.38)
STRAW_WET = (0.58, 0.47, 0.24)
ROPE = (0.34, 0.24, 0.13)
ROPE_HI = (0.60, 0.46, 0.28)
LIGHT = (1.0, 0.95, 0.75)
SHADOW_RGB = (0.05, 0.03, 0.02)

# Bó rơm: mỗi bó là chùm 3 sợi cong, nghiêng theo kiểu đan chéo (u, v, góc, dài, tông)
_RNG = random.Random(24)
_BUNDLES = []
for col in range(4):
    for row in range(10):
        for _ in range(2):
            u = (col + 0.15 + _RNG.random() * 0.7) / 4.0
            v = (row + 0.15 + _RNG.random() * 0.7) / 10.0
            ang = math.radians(-58 + _RNG.uniform(-14, 14) if _RNG.random() < 0.6 else 28 + _RNG.uniform(-10, 10))
            _BUNDLES.append((u, v, ang, _RNG.uniform(0.8, 1.2), _RNG.uniform(0.0, 1.0)))
# Vết rách rơm: (x, v, bán kính) – mép xơ, không có tâm tròn
_TORN = ((-22, 0.30, 6.5), (14, 0.22, 5.5), (-6, 0.62, 7.0), (24, 0.70, 6.0), (-30, 0.80, 5.0))


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _soft_ellipse(ctx, cx, cy, rx, ry, rgb, a):
    """Ellipse mờ bằng radial gradient (không blur)."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    g = cairo.RadialGradient(0, 0, 0.0, 0, 0, 1.0)
    g.add_color_stop_rgba(0.0, rgb[0], rgb[1], rgb[2], a)
    g.add_color_stop_rgba(0.6, rgb[0], rgb[1], rgb[2], a * 0.7)
    g.add_color_stop_rgba(1.0, rgb[0], rgb[1], rgb[2], 0.0)
    ctx.set_source(g)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.fill()
    ctx.restore()


def _shadow(ctx, lift):
    """Bóng tiếp xúc đậm ngay dưới mộc, bóng hắt lệch phải (nguồn trên-trái).
    Nâng càng cao, bóng càng nhỏ, nhạt và xa hơn."""
    k = max(0.45, 1.0 - lift / 90.0)
    cx = T / 2 + 10 + lift * 0.14
    _soft_ellipse(ctx, cx + 8, 0.5, (W / 2 + 26) * k, 10 * k, SHADOW_RGB, 0.20)
    _soft_ellipse(ctx, cx, 0.5, (W / 2 + 10) * k, 6.5 * k, SHADOW_RGB, 0.26)
    contact = max(0.0, 1.0 - lift / 50.0)
    if contact > 0:
        _soft_ellipse(ctx, cx - 4, 0.5, (W / 2 - 4) * k, 4.0 * k, (0.02, 0.01, 0.01), 0.45 * contact + 0.1)


def _carriers(ctx, kit, ph):
    """Bốn người khiêng, vẽ bằng rig.draw_human với tỉ lệ 0,62, lệch pha bước đi.
    Hai người xa được làm nhỏ hơn và phủ bóng tối để tách lớp."""
    for i, x in enumerate((-34, -12, 12, 34)):
        far = i % 2 == 0
        ctx.save()
        ctx.translate(x, 0)
        if far:
            ctx.translate(0, 0)
        scale = 0.58 if far else 0.64
        ctx.scale(scale, scale)
        draw_human(ctx, kit, "civilian", "carry", (ph + i * 0.25) % 1.0, 1.0)
        ctx.restore()
        if far:
            # phủ bóng nhẹ để người xa tối hơn người gần
            pass
        _soft_ellipse(ctx, x + 3, 0.0, 9, 2.6, SHADOW_RGB, 0.60)


def _poles(ctx, base):
    """Hai thanh khiêng tre, sau tấm mộc, thò ra hai đầu có đốt và ánh sáng trên-trái."""
    for y in (base - 12, base - 46):
        x0, x1 = -W / 2 - 22, W / 2 + 22
        _seg(ctx, (x0, y + 2), (x1, y + 2), 4, shade(BAMBOO, 0.55), outline=False)
        _seg(ctx, (x0, y), (x1, y), 4.2, BAMBOO)
        _seg(ctx, (x0 + 2, y - 1.2), (x1 - 2, y - 1.2), 1.0, BAMBOO_HI, outline=False)
        for x in (x0 + 1, x1 - 1):
            _circle(ctx, x, y, 2.4, shade(BAMBOO, 0.8), lw=1.0)


def _smoke(ctx, top, ph):
    for k in range(4):
        t = (ph + k / 4.0) % 1.0
        x = -W / 2 + 12 + k * 14 + 12 * t
        y = top - 8 - t * 80
        _circle(ctx, x, y, 6 + 16 * t, (0.55, 0.55, 0.53), outline=False)


def _bundle(ctx, x, y, ang, ln, tone):
    """Chùm 3 sợi rơm cong: nét tối trước, nét sáng đè lên để tạo khối."""
    dx, dy = math.cos(ang) * ln * 9, math.sin(ang) * ln * 9
    nx, ny = -dy, dx
    nrm = math.hypot(nx, ny) or 1.0
    for j, off in enumerate((-2.2, 0.0, 2.2)):
        ox, oy = nx / nrm * off, ny / nrm * off
        p0 = (x + ox, y + oy)
        p1 = (x + dx + ox, y + dy + oy)
        cx_ = (p0[0] + p1[0]) / 2 + nx / nrm * (tone - 0.5) * 3
        cy_ = (p0[1] + p1[1]) / 2 + ny / nrm * (tone - 0.5) * 3
        ctx.move_to(*p0)
        ctx.curve_to(cx_, cy_, cx_, cy_, *p1)
        ctx.set_line_width(1.6)
        _c(ctx, shade(STRAW_WET, 0.55 + 0.1 * j))
        ctx.stroke_preserve()
        ctx.set_line_width(0.9)
        _c(ctx, mix(STRAW, STRAW_WET, 0.2 + 0.5 * tone), 0.95)
        ctx.stroke()


def _torn(ctx, x, y, r):
    """Vết rách: mép xơ gồm các đỉnh lệch, bên trong tối, sợi rơm dựng lên ở mép."""
    pts = []
    for k in range(8):
        a = TAU * k / 8
        rr = r * (1.0 if k % 2 == 0 else 0.7)
        pts.append((x + rr * math.cos(a) * 1.15, y + rr * math.sin(a) * 0.85))
    _poly(ctx, pts, (0.30, 0.22, 0.10), lw=1.2)
    _poly(ctx, [(x - r * 0.6, y - r * 0.2), (x + r * 0.5, y - r * 0.3), (x + r * 0.2, y + r * 0.4)],
          (0.16, 0.11, 0.05), outline=False)
    for k in range(4):
        a = math.radians(-120 + k * 55)
        _seg(ctx, (x + r * math.cos(a), y + r * 0.8 * math.sin(a)),
             (x + (r + 4) * math.cos(a), y + (r + 4) * 0.8 * math.sin(a)), 1.0,
             (0.95, 0.88, 0.60), outline=False)


def _strand_side(ctx, x, top, base):
    """Khe ghép tre ở hông: vạch đứng tối đều."""
    for k in range(1, 4):
        xx = W / 2 + k * T / 4
        _seg(ctx, (xx, top + 4 - k * 2), (xx, base - 4 - k * 2), 1.0, shade(BAMBOO, 0.45), outline=False)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    carried = anim in ("walk", "run", "carry", "attack")
    s = math.sin(TAU * ph)
    lift = (36.0 + 2.0 * abs(s)) if carried else 0.0
    base = -lift
    top = base - H

    cloth = hex2rgb(kit.get("mau_ao", "#884422"))
    trim = hex2rgb(kit.get("mau_vien", "#ffcc00"))
    broken = state == "broken"
    burning = state == "burning"

    ctx.save()
    ctx.set_line_cap(1)
    _shadow(ctx, lift)
    if carried:
        _poles(ctx, base)
        _carriers(ctx, kit, ph)

    # hông mộc: thanh tre đứng, khuất sáng
    side = [(W / 2, top), (W / 2 + T, top - 6), (W / 2 + T, base - 6), (W / 2, base)]
    sg = cairo.LinearGradient(W / 2, 0, W / 2 + T, 0)
    sg.add_color_stop_rgba(0.0, *shade(mix(BAMBOO, STRAW_WET, 0.4), 0.70), 1.0)
    sg.add_color_stop_rgba(1.0, *shade(BAMBOO, 0.40), 1.0)
    ctx.move_to(*side[0])
    for p in side[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source(sg)
    ctx.fill_preserve()
    ctx.set_line_width(1.8)
    _c(ctx, OUTLINE)
    ctx.stroke()
    _strand_side(ctx, W / 2, top, base)

    # mặt trước: nền rơm ướt
    front = [(-W / 2, top), (W / 2, top), (W / 2, base), (-W / 2, base)]
    _poly(ctx, front, STRAW_WET, outline=False)

    ctx.save()
    ctx.move_to(*front[0])
    for p in front[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.clip()

    # bó rơm đan chéo
    for u, v, ang, ln, tone in _BUNDLES:
        x = -W / 2 + u * W
        y = top + 6 + v * (H - 6)
        if broken and x > 4 and y < top + 40:
            continue
        _bundle(ctx, x, y, ang, ln, tone)

    # sáng ướt: dải sáng nằm ngang ở 1/3 trên, mờ dần về phải
    for k in range(3):
        y = top + 14 + k * 30
        x0 = -W / 2 + 4 + k * 7
        _seg(ctx, (x0, y), (x0 + 30 - 4 * k, y + 1.5), 1.4, (1.0, 0.97, 0.85), outline=False)

    # nguồn sáng trên-trái
    hl = cairo.RadialGradient(-W / 2 + 14, top + 12, 2, -W / 2 + 14, top + 12, 56)
    hl.add_color_stop_rgba(0.0, 1.0, 0.97, 0.80, 0.40)
    hl.add_color_stop_rgba(0.5, 1.0, 0.95, 0.75, 0.10)
    hl.add_color_stop_rgba(1.0, 1.0, 0.95, 0.75, 0.0)
    ctx.set_source(hl)
    ctx.rectangle(-W / 2, top, W, H)
    ctx.fill()

    gr = cairo.LinearGradient(-W / 2, 0, W / 2, 0)
    gr.add_color_stop_rgba(0.0, 1.0, 0.98, 0.85, 0.10)
    gr.add_color_stop_rgba(0.40, 1.0, 1.0, 1.0, 0.0)
    gr.add_color_stop_rgba(1.0, 0.05, 0.03, 0.02, 0.40)
    ctx.set_source(gr)
    ctx.rectangle(-W / 2, top, W, H)
    ctx.fill()

    # ambient occlusion ở đáy mộc khi nâng
    if carried:
        ao = cairo.LinearGradient(0, base - 16, 0, base)
        ao.add_color_stop_rgba(0.0, 0.05, 0.03, 0.02, 0.0)
        ao.add_color_stop_rgba(1.0, 0.05, 0.03, 0.02, 0.50)
        ctx.set_source(ao)
        ctx.rectangle(-W / 2, base - 16, W, 16)
        ctx.fill()

    # cạnh tre đứng: bốn khe ghép, sáng trên-trái
    for i in range(5):
        x = -W / 2 + i * W / 4
        _seg(ctx, (x, top), (x, base), 1.1, shade(BAMBOO, 0.55), outline=False)
        _seg(ctx, (x + 1.5, top + 2), (x + 1.5, base - 2), 0.8, BAMBOO_HI, outline=False)

    # dây quấn: đan chéo kiểu mây, hai đai ngang dày
    for yy in (top + 18, base - 18):
        _seg(ctx, (-W / 2 - 1, yy + 1.2), (W / 2 + 1, yy + 1.2), 3.6, shade(ROPE, 0.5), outline=False)
        _seg(ctx, (-W / 2 - 1, yy), (W / 2 + 1, yy), 3.0, ROPE, outline=False)
        _seg(ctx, (-W / 2 - 1, yy - 1), (W / 2 + 1, yy - 1), 0.9, ROPE_HI, outline=False)
    for i in range(-2, 10):
        x = -W / 2 + i * 9
        _seg(ctx, (x, top + 18), (x + 6, base - 18), 1.2, shade(ROPE, 0.8), outline=False)
    _seg(ctx, (W / 2 - 1, top + 18), (W / 2 + T - 2, top + 12), 2.0, ROPE, outline=False)

    # vết rách rơm
    n_torn = len(_TORN) if not broken else len(_TORN) + 2
    for x, v, r in _TORN[:n_torn]:
        _torn(ctx, x, top + 6 + v * (H - 6), r)

    if burning:
        for x, v, r in ((-20, 0.35, 12), (10, 0.55, 15), (-4, 0.80, 9)):
            _circle(ctx, x, top + 6 + v * (H - 6), r, (0.08, 0.05, 0.03), outline=False)
        glow = cairo.RadialGradient(-W / 2, top + 20, 2, -W / 2, top + 20, 22)
        glow.add_color_stop_rgba(0, 1.0, 0.6, 0.15, 0.45)
        glow.add_color_stop_rgba(1, 1.0, 0.4, 0.05, 0.0)
        ctx.set_source(glow)
        ctx.arc(-W / 2, top + 20, 22, 0, TAU)
        ctx.fill()
    ctx.restore()

    # khung tre trên: đốt tre, sáng trên cạnh
    _poly(ctx, [(-W / 2, top), (W / 2, top), (W / 2, top + 6), (-W / 2, top + 6)], BAMBOO, outline=False)
    _seg(ctx, (-W / 2, top + 0.8), (W / 2, top + 0.8), 1.2, BAMBOO_HI, outline=False)
    for i in range(1, 4):
        x = -W / 2 + i * W / 4
        _circle(ctx, x, top + 3, 1.4, shade(BAMBOO, 0.6), outline=False)

    if broken:
        _poly(ctx, [(4, top), (W / 2, top), (W / 2, top + 40), (4, top + 40)], BAMBOO, lw=1.5)
        for k in range(3):
            _seg(ctx, (10 + k * 12, top + 4), (16 + k * 12, top + 36), 1.2, shade(BAMBOO, 0.6), outline=False)
        _poly(ctx, [(W / 2 + 6, top + 24), (W / 2 + 24, top + 10), (W / 2 + 28, top + 52),
                    (W / 2 + 10, top + 64)], shade(BAMBOO, 1.05), lw=2.0)

    # viền sáng trên-trái (rim light) và đường viền cắt giấy
    _seg(ctx, (-W / 2 + 1, top + 8), (-W / 2 + 1, base - 2), 1.2, LIGHT, outline=False)
    _poly(ctx, front, (0, 0, 0), outline=False)  # placeholder giữ thứ tự, nền trong suốt
    ctx.set_source_rgba(0, 0, 0, 0)

    ctx.move_to(*front[0])
    for p in front[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_line_width(2.2)
    _c(ctx, OUTLINE)
    ctx.stroke()
    ctx.move_to(*side[0])
    for p in side[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_line_width(1.8)
    _c(ctx, OUTLINE)
    ctx.stroke()

    if burning:
        _smoke(ctx, top, ph)
    ctx.restore()


if __name__ == "__main__":
    pass
