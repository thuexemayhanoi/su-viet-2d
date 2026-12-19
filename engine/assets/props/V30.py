# -*- coding: utf-8 -*-
"""Xe phá cổng (xe húc / ram) – đạo cụ công thành, vẽ bằng cairo theo kiểu cắt giấy.

Gốc tọa độ = điểm chạm đất giữa thân xe, hướng sang phải. 100 đơn vị = 1,8 m.
Ánh sáng: một nguồn chính từ phía trên bên trái (buổi sáng); mặt phải/dưới tối hơn,
bóng đổ kéo dài về phía phải-dưới. Chỉ dùng random.Random(seed) cố định.
"""
import math
import random
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, draw_human

TAU = math.tau

META = {"id": "V30", "ten": "Xe phá cổng", "length_m": 6.6, "kind": "prop"}

WOOD = (0.42, 0.28, 0.16)
WOOD_LIT = (0.60, 0.44, 0.26)
WOOD_DARK = (0.27, 0.17, 0.09)
WOOD_INNER = (0.22, 0.14, 0.08)
IRON = (0.40, 0.41, 0.44)
IRON_LIT = (0.74, 0.75, 0.78)
HIDE = (0.55, 0.45, 0.33)
HIDE_LIT = (0.72, 0.62, 0.48)
HEMP = (0.66, 0.56, 0.34)
STRAW = (0.80, 0.68, 0.38)
STRAW_LIT = (0.92, 0.82, 0.52)
STRAW_DARK = (0.50, 0.38, 0.18)
HOLE = (0.07, 0.05, 0.04)
SHADOW = (0.04, 0.03, 0.02)

SHADOW_DX = 46.0

_RNG = random.Random(30)
HAY = [(_RNG.uniform(-100, 92), _RNG.uniform(-92, -72), _RNG.uniform(14, 26),
        _RNG.uniform(-0.25, 0.25)) for _ in range(26)]
# các đống rơm: (x, y0, rx, ry) — đống chất trên sàn, đáy ở -62
PILES = [(-88, -62, 46, 22), (-10, -62, 58, 26), (72, -62, 40, 20)]


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _fill(ctx, pts, rgb, a=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _c(ctx, rgb, a)
    ctx.fill()


def _ell(ctx, x, y, rx, ry, rgb, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    ctx.fill()


def _ring(ctx, x, y, r, rgb, lw):
    ctx.set_line_width(lw + 2)
    _c(ctx, OUTLINE)
    ctx.arc(x, y, r, 0, TAU)
    ctx.stroke()
    ctx.set_line_width(lw)
    _c(ctx, rgb)
    ctx.arc(x, y, r, 0, TAU)
    ctx.stroke()


def trim_of(kit):
    return hex2rgb(kit.get("mau_vien", "#FFC107"))


def _ram_offset(anim, ph):
    """Độ lệch dọc trục của thân húc: kéo lùi, húc tới, thu về."""
    if anim != "attack":
        return 0.0
    if ph < 0.4:
        return -25.0 * ph / 0.4
    if ph < 0.55:
        return -25.0 + 70.0 * (ph - 0.4) / 0.15
    t = (ph - 0.55) / 0.45
    return 45.0 * (1 - t) * (1 - t)


def _shadow(ctx, broken, moving):
    """Bóng đổ hai lớp: bóng cắt bám theo đáy xe, dịch về phải-dưới; bóng AO sát đất."""
    rx = 150 if not broken else 170
    # bóng cắt: hình thang theo đáy xe, nhạt đậm dần
    for k, (a, grow) in enumerate(((0.12, 0), (0.10, 14), (0.07, 30))):
        x0 = -118 + SHADOW_DX * 0.3 - grow * 0.2
        x1 = 124 + SHADOW_DX * 1.6 + grow
        _fill(ctx, [(x0, 1), (x1, 1), (x1 - 8, 6 + k * 2), (x0 + 10, 6 + k * 2)], SHADOW, a)
    _ell(ctx, SHADOW_DX * 0.5, 2, rx, 8, SHADOW, 0.16)
    # AO: bóng tiếp xúc đậm dưới thân
    _ell(ctx, 0, 0, rx * 0.85, 4.5, SHADOW, 0.38)
    for cx in (-95, 70):
        _ell(ctx, cx + 4, 0, 30, 5, SHADOW, 0.50)
        _ell(ctx, cx + 6, 0, 18, 3, SHADOW, 0.30)


def _wheel(ctx, cx, rot, lit=True, tilt=0.0):
    ctx.save()
    ctx.translate(cx, -26)
    ctx.rotate(tilt)
    tire = WOOD_LIT if lit else shade(WOOD, 0.72)
    _circle(ctx, 0, 0, 26, tire, lw=2)
    _circle(ctx, 0, 0, 19, shade(tire, 0.78), outline=False)
    for k in range(6):
        a = rot + k * math.pi / 3
        col = WOOD_LIT if lit else shade(WOOD_LIT, 0.8)
        _seg(ctx, (0, 0), (17 * math.cos(a), 17 * math.sin(a)), 3, col, outline=False)
    _circle(ctx, 0, 0, 4.5, IRON, lw=1.2)
    ctx.set_line_width(2.5)
    _c(ctx, IRON_LIT if lit else shade(IRON_LIT, 0.7), 0.7)
    ctx.arc(0, 0, 22, math.radians(190), math.radians(260))
    ctx.stroke()
    ctx.set_line_width(4)
    _c(ctx, WOOD_DARK, 0.5)
    ctx.arc(0, 0, 22, math.radians(-30), math.radians(40))
    ctx.stroke()
    ctx.restore()


def _bed(ctx):
    """Sàn gỗ: mặt trên sáng, mép trước tối, khe ván."""
    _poly(ctx, [(-125, -62), (120, -62), (120, -50), (-125, -50)], WOOD_LIT, lw=2)
    _seg(ctx, (-120, -60), (116, -60), 2, shade(WOOD_LIT, 1.18), outline=False)
    _seg(ctx, (-122, -52), (118, -52), 3, WOOD_DARK, outline=False)
    for x in range(-118, 120, 24):
        _seg(ctx, (x, -61), (x + 2, -51), 1, WOOD_DARK, outline=False)


def _hay_pile(ctx, x, y0, rx, ry):
    """Đống rơm: khối bầu dục, mặt trên-trái sáng, đáy và mép phải tối."""
    _ell(ctx, x, y0 - ry * 0.9, rx, ry, STRAW_DARK)
    _ell(ctx, x - rx * 0.12, y0 - ry * 1.05, rx * 0.82, ry * 0.78, STRAW)
    _ell(ctx, x - rx * 0.25, y0 - ry * 1.25, rx * 0.45, ry * 0.4, STRAW_LIT, 0.9)
    for hx, hy, hl, ha in HAY:
        if abs(hx - x) < rx * 0.8 and hy < y0 - 4:
            _seg(ctx, (hx, hy), (hx + hl * math.cos(ha), hy + hl * math.sin(ha) * 0.4),
                 1.2, STRAW_LIT, outline=False)


def _interior(ctx, kit, dx, ry, broken):
    """Lòng xe: vách sau tối có ván dọc, bóng mái đổ xuống, đống rơm, dây treo ram."""
    _poly(ctx, [(-110, -170), (102, -170), (102, -94), (-110, -94)], WOOD_INNER, outline=False)
    # vách sau: sáng hơn ở góc trên-trái (gần cửa sáng), tối dần về phải
    _fill(ctx, [(-110, -170), (-30, -170), (-30, -94), (-110, -94)], shade(WOOD_INNER, 1.5), 0.35)
    for x in range(-104, 100, 14):
        _seg(ctx, (x, -168), (x, -96), 1.2, shade(WOOD_INNER, 1.6), outline=False)
        _seg(ctx, (x + 3, -168), (x + 3, -96), 1.5, (0.10, 0.06, 0.03), outline=False)
    for i in range(6):  # bóng mái đổ xuống vách trong
        _fill(ctx, [(-110, -170 + i * 4), (102, -170 + i * 4), (102, -166 + i * 4), (-110, -166 + i * 4)],
              (0, 0, 0), 0.24 - i * 0.034)
    if not broken:
        for px, y0, rx, ry in PILES:
            _hay_pile(ctx, px, y0, rx, ry)
    # dây treo ram
    for xb in (-40, 50):
        _seg(ctx, (xb, -170), (xb + 2, ry - 13), 3, shade(HEMP, 0.85))
        _seg(ctx, (xb + 2, ry - 13), (xb, ry + 13), 2, shade(HEMP, 0.7), outline=False)


def _ram(ctx, dx, ry, kit):
    """Thân gỗ tròn bọc sắt, đầu húc, bóng đổ dưới thân lên vách trong."""
    x0, x1 = -60 + dx, 196 + dx
    _seg(ctx, (x0 + 4, ry + 14), (x1 - 4, ry + 14), 6, (0, 0, 0), outline=False)
    _seg(ctx, (x0, ry), (x1, ry), 26, WOOD)
    _seg(ctx, (x0 + 10, ry - 8), (x1 - 10, ry - 8), 3.5, WOOD_LIT, outline=False)
    _seg(ctx, (x0 + 10, ry + 9), (x1 - 10, ry + 9), 3.5, WOOD_DARK, outline=False)
    _circle(ctx, x0, ry, 12, WOOD_LIT, lw=1.5)
    _circle(ctx, x0, ry, 4, WOOD_DARK, outline=False)
    for xb in (120 + dx, 170 + dx):
        _seg(ctx, (xb, ry - 14), (xb, ry + 14), 5, shade(IRON, 0.8))
        _seg(ctx, (xb - 1.5, ry - 12), (xb - 1.5, ry + 10), 1.2, IRON_LIT, outline=False)
    _poly(ctx, [(186 + dx, ry - 17), (218 + dx, ry - 12), (250 + dx, ry), (218 + dx, ry + 11), (186 + dx, ry + 16)],
          IRON, lw=2)
    _seg(ctx, (196 + dx, ry - 13), (236 + dx, ry - 4), 2.2, IRON_LIT, outline=False)
    _poly(ctx, [(186 + dx, ry + 2), (232 + dx, ry + 2), (226 + dx, ry + 13), (186 + dx, ry + 16)],
          shade(IRON, 0.7), lw=1)
    _ring(ctx, 226 + dx, ry, 4, trim_of(kit), 1.5)


def _ropes(ctx, dx, ry):
    """Dây gai treo thân húc vào khung mái, có bóng dây."""
    for rx, bx in ((-40, -40), (50, 50)):
        _seg(ctx, (bx + 1.5, -167), (rx + dx + 1.5, ry - 12), 4, (0.2, 0.14, 0.08), outline=False)
        _seg(ctx, (bx, -168), (rx + dx, ry - 13), 3.5, HEMP)


def _box(ctx, kit, ph, moving, burning):
    """Cột, sườn thấp, mái da và cờ. Ánh sáng trên-trái: mái sáng ở mép trên, vách phải tối."""
    _poly(ctx, [(-112, -62), (104, -62), (104, -96), (-112, -96)], WOOD, lw=2)
    for i in range(12):
        x = -110 + i * 18
        _seg(ctx, (x, -94), (x, -64), 1.5, WOOD_DARK, outline=False)
        _seg(ctx, (x + 2, -94), (x + 2, -64), 1, WOOD_LIT, outline=False)
    _poly(ctx, [(-112, -86), (104, -86), (104, -80), (-112, -80)], shade(WOOD, 0.85), outline=False)
    _poly(ctx, [(-112, -66), (104, -66), (104, -62), (-112, -62)], shade(WOOD, 0.5), outline=False)
    _seg(ctx, (-109, -92), (-109, -66), 3, WOOD_LIT, outline=False)
    # vùng tối đổ khối bên phải vách sườn
    _fill(ctx, [(40, -96), (104, -96), (104, -62), (40, -62)], SHADOW, 0.22)
    for x in (-112, -100, 92, 104):
        base = WOOD_LIT if x < 0 else WOOD_DARK
        _poly(ctx, [(x, -170), (x + 9, -170), (x + 9, -94), (x, -94)], base, lw=1.5)
        _seg(ctx, (x + 1.5, -168), (x + 1.5, -96), 1.2, shade(base, 1.3), outline=False)
    # mái da: mặt trên sáng, dải dưới tối, viền vàng
    _poly(ctx, [(-134, -168), (-120, -206), (118, -206), (134, -168)], HIDE, lw=2.5)
    _poly(ctx, [(-134, -168), (134, -168), (129, -158), (-129, -158)], shade(HIDE, 0.6), lw=1.5)
    # dải sáng trên mép trên-trái mái; mép phải mái tối
    _fill(ctx, [(-118, -204), (-20, -206), (-24, -200), (-116, -199)], HIDE_LIT, 0.9)
    _fill(ctx, [(60, -206), (118, -206), (134, -168), (104, -168)], SHADOW, 0.20)
    _seg(ctx, (-116, -199), (-30, -199), 3, HIDE_LIT, outline=False)
    _seg(ctx, (-120, -202), (116, -202), 4, trim_of(kit), outline=False)
    for x in range(-100, 110, 22):
        _seg(ctx, (x, -206), (x + 4, -170), 1, shade(HIDE, 0.7), outline=False)
    # cờ đuôi mái
    _seg(ctx, (-122, -206), (-122, -266), 3.5, WOOD)
    w = math.sin(TAU * ph) * 5 if (moving or burning) else 1.5
    ctx.move_to(-122, -266)
    ctx.curve_to(-100, -266 + w, -84, -266 - w, -72, -266 + w)
    ctx.line_to(-72, -238 + w)
    ctx.curve_to(-84, -238 - w, -100, -238 + w, -122, -238)
    ctx.close_path()
    _c(ctx, hex2rgb(kit.get("mau_co", "#B71C1C")))
    ctx.fill_preserve()
    ctx.set_line_width(1.5)
    _c(ctx, OUTLINE)
    ctx.stroke()
    _seg(ctx, (-120, -254), (-84, -254 + w * 0.5), 2, trim_of(kit), outline=False)


def _burn(ctx, ph):
    """Lửa trên mái và khói bay lên khi state=burning."""
    for i in range(9):
        fx = -104 + i * 27
        h = 24 + 12 * math.sin(TAU * ph * 3 + i * 1.7)
        _ell(ctx, fx, -210 - h / 2, 10, h / 2, (1.0, 0.45, 0.10), 0.92)
        _ell(ctx, fx, -208 - h / 3, 5, h / 3.5, (1.0, 0.90, 0.35), 0.95)
    for j in range(4):
        t = (ph + j / 4.0) % 1.0
        _ell(ctx, 60 * t - 20, -235 - 130 * t, 18 + 40 * t, 14 + 30 * t, (0.22, 0.20, 0.19), 0.45 * (1 - t))


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    broken = state == "broken"
    burning = state == "burning"
    moving = anim in ("walk", "run")
    attack = anim == "attack"
    speed = {"run": 3, "walk": 2}.get(anim, 0)
    wheel_rot = TAU * ph * speed
    dx = 0.0 if broken else _ram_offset(anim, ph)
    bob = 1.5 * abs(math.sin(TAU * ph * 2)) if moving else 0.0
    if attack and 0.55 <= ph < 0.62:
        bob += 3.0 * math.sin(TAU * (ph - 0.55) * 12)
    ry = -44 if broken else -118

    ctx.save()
    _shadow(ctx, broken, moving)
    ctx.translate(0, -bob)

    _wheel(ctx, -95, wheel_rot, lit=False, tilt=0.35 if broken else 0.0)
    _wheel(ctx, 70, wheel_rot, lit=True, tilt=0.5 if broken else 0.0)
    _bed(ctx)

    _poly(ctx, [(104, -62), (122, -62), (122, -172), (104, -172)], shade(WOOD, 0.7), lw=2)
    _poly(ctx, [(104, -138), (122, -138), (122, -100), (104, -100)], HOLE, outline=False)

    _interior(ctx, kit, dx, ry, broken)
    _ram(ctx, dx, ry, kit)
    if not broken:
        _ropes(ctx, dx, ry)

    if broken:
        ctx.save()
        ctx.translate(-120, -50)
        ctx.rotate(-0.13)
        ctx.translate(120, 50)
    _box(ctx, kit, ph, moving, burning)
    if broken:
        for gx, gy, gl in ((-60, -40, 18), (-20, -30, 12), (30, -44, 14)):
            _seg(ctx, (gx, gy), (gx + gl, gy + 6), 4, WOOD, outline=True)
        ctx.restore()

    if burning:
        _burn(ctx, ph)

    _ell(ctx, -168, 0, 14, 3, SHADOW, 0.35)
    ctx.save()
    ctx.translate(-168, 0)
    unit_anim = "carry" if (moving or attack) else "idle"
    draw_human(ctx, kit, "civilian", unit_anim, ph, 0.85)
    ctx.restore()

    if attack and 0.55 <= ph < 0.7:
        k = (ph - 0.55) / 0.15
        for ox, oy in ((0, 0), (14, -10), (-6, -18)):
            _ell(ctx, 250 + ox + 12 * k, -22 + oy - 10 * k, 16 + 14 * k, 10 + 8 * k,
                 (0.80, 0.74, 0.62), 0.45 * (1 - k))

    ctx.restore()
