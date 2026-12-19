# -*- coding: utf-8 -*-
"""V34 - Đại bác (Hỏa khí, thế kỷ 18, Tây Sơn/Thanh/Xiêm).
Đạo cụ cắt giấy vẽ bằng cairo. Gốc tọa độ = điểm chạm đất giữa hai bánh xe, nòng hướng sang phải.
Nguồn sáng: phía trên-trái (buổi sớm). Bóng đổ chiếu về phía phải, dẹt trên nền.
Hoạt ảnh: idle | load | fire (giật lùi, lăn bánh, khói). state: normal | burning | broken."""
import math
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix, OUTLINE

META = {"id": "V34", "ten": "Đại bác", "length_m": 3.2, "kind": "prop"}

TAU = math.tau
WHEEL_R = 28.0
WHEEL_C = (-12.0, -28.0)
TRUNNION = (-2.0, -60.0)
BREECH, MUZZLE = -43.0, 77.0
ELEV_IDLE, ELEV_LOAD, ELEV_FIRE, ELEV_BROKEN = 8.0, 4.0, 10.0, -12.0
RECOIL_MAX = 26.0
AMMO = ((40.0, -6.5), (54.0, -6.5), (47.0, -19.0))
IRON = (0.26, 0.26, 0.28)
DARK = (0.05, 0.03, 0.02)
SHADOW_TINT = (0.08, 0.05, 0.03)
LIGHT_HI = (1.0, 0.95, 0.80)
SHEAR = (1.0, 0.0, -0.75, 0.22, 0.0, 0.0)
GROUND_DROP = 2.0


def _rgba(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _h(x):
    t = (x - BREECH) / (MUZZLE - BREECH)
    return 11.0 + (7.0 - 11.0) * t


def _params(anim, ph, state):
    elev, recoil = ELEV_IDLE, 0.0
    if anim == "load":
        elev = ELEV_LOAD
    elif anim == "fire":
        elev = ELEV_FIRE
        if ph < 0.12:
            recoil = RECOIL_MAX * ph / 0.12
        else:
            t = (ph - 0.12) / 0.88
            recoil = RECOIL_MAX * (1.0 - t) ** 2
    if state == "broken":
        elev, recoil = ELEV_BROKEN, 0.0
    return elev, recoil


def _star(cx, cy, r):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.45
        a = i * TAU / 10
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def _contact_shadow(ctx):
    for cx, rx, ry, a in ((WHEEL_C[0] - 4, 44.0, 5.5, 0.30), (WHEEL_C[0] - 4, 36.0, 3.2, 0.55),
                          (-40.0, 70.0, 4.0, 0.22), (-104.0, 10.0, 2.4, 0.55)):
        ctx.save()
        ctx.translate(cx, 1.0)
        ctx.scale(rx, ry)
        ctx.arc(0, 0, 1, 0, TAU)
        ctx.restore()
        _rgba(ctx, SHADOW_TINT, a)
        ctx.fill()


def _matrix(m):
    import cairo
    return cairo.Matrix(*m)


def _cast_shadow(ctx, elev, recoil):
    ctx.push_group()
    ctx.save()
    ctx.translate(0.0, GROUND_DROP)
    ctx.transform(_matrix(SHEAR))
    _rgba(ctx, SHADOW_TINT, 1.0)
    ctx.arc(WHEEL_C[0], WHEEL_C[1], WHEEL_R, 0, TAU)
    ctx.fill()
    ctx.rectangle(-16, -66, 26, 32)
    ctx.fill()
    ctx.move_to(WHEEL_C[0], WHEEL_C[1])
    ctx.line_to(-100.0, -8.0)
    ctx.set_line_width(9)
    ctx.stroke()
    ctx.save()
    ctx.translate(*TRUNNION)
    ctx.rotate(-math.radians(elev))
    ctx.translate(-recoil, 0.0)
    ctx.rectangle(BREECH, -11, MUZZLE - BREECH, 22)
    ctx.fill()
    ctx.restore()
    ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(0.5)


def _tray(ctx, wood):
    # khay gỗ đỡ đạn, có ván và đai sắt
    _poly(ctx, [(30, -2), (66, -2), (68, -6), (28, -6)], shade(wood, 0.8), lw=1.2)
    _seg(ctx, (30, -4), (66, -4), 1.0, mix(wood, LIGHT_HI, 0.4), outline=False)
    _seg(ctx, (36, -6), (36, -2), 1.8, IRON, outline=False)
    _seg(ctx, (60, -6), (60, -2), 1.8, IRON, outline=False)


def _ammo(ctx):
    for x, y in AMMO:
        _circle(ctx, x, y, 6.5, IRON)
        ctx.arc(x, y, 5.0, math.pi, 1.5 * math.pi)
        ctx.set_line_width(1.2)
        _rgba(ctx, (0.62, 0.62, 0.66))
        ctx.stroke()
        _circle(ctx, x - 2.2, y - 2.4, 1.6, (0.72, 0.72, 0.75), outline=False)
        ctx.save()
        ctx.translate(x + 4, y + 6.5)
        ctx.scale(7.5, 2.2)
        ctx.arc(0, 0, 1, 0, TAU)
        ctx.restore()
        _rgba(ctx, SHADOW_TINT, 0.45)
        ctx.fill()


def _wheel(ctx, wood, trim, ang, tilt):
    ctx.save()
    ctx.translate(*WHEEL_C)
    ctx.rotate(tilt)
    rim = WHEEL_R - 3
    ctx.arc(0, 0, rim, 0, TAU)
    ctx.set_line_width(8.5)
    _rgba(ctx, OUTLINE)
    ctx.stroke()
    ctx.arc(0, 0, rim, 0, TAU)
    ctx.set_line_width(5.5)
    _rgba(ctx, wood)
    ctx.stroke()
    ctx.arc(0, 0, rim + 2.5, 0, TAU)
    ctx.set_line_width(1.2)
    _rgba(ctx, IRON)
    ctx.stroke()
    ctx.arc(0, 0, rim, math.pi, 1.5 * math.pi)
    ctx.set_line_width(1.6)
    _rgba(ctx, mix(wood, LIGHT_HI, 0.4))
    ctx.stroke()
    ctx.arc(0, 0, rim, 0.0, 0.5 * math.pi)
    ctx.set_line_width(2.5)
    _rgba(ctx, shade(wood, 0.55))
    ctx.stroke()
    for k in range(6):
        a = ang + k * TAU / 6
        lit = math.cos(a + 0.8) > 0
        _seg(ctx, (0, 0), (math.cos(a) * (rim - 1), math.sin(a) * (rim - 1)), 3.2,
             mix(wood, LIGHT_HI, 0.25) if lit else shade(wood, 0.7), outline=False)
        _circle(ctx, math.cos(a) * (rim - 0.5), math.sin(a) * (rim - 0.5), 1.2, IRON, outline=False)
    _circle(ctx, 0, 0, 5.5, trim)
    _circle(ctx, -1.2, -1.4, 1.6, mix(trim, LIGHT_HI, 0.6), outline=False)
    ctx.restore()


def _barrel(ctx, c, elev, recoil, anim, ph):
    bronze, trim, wood = c["bronze"], c["trim"], c["wood"]
    ctx.save()
    ctx.translate(*TRUNNION)
    ctx.rotate(-math.radians(elev))
    ctx.translate(-recoil, 0.0)
    _poly(ctx, [(BREECH, -11), (MUZZLE, -7), (MUZZLE, 7), (BREECH, 11)], bronze, lw=2.0)
    _circle(ctx, BREECH, 0, 11, shade(bronze, 0.9))
    _seg(ctx, (BREECH + 6, -6), (MUZZLE - 6, -4.5), 2.0, mix(bronze, LIGHT_HI, 0.5), outline=False)
    _seg(ctx, (BREECH + 6, 7), (MUZZLE - 6, 5), 2.5, shade(bronze, 0.6), outline=False)
    for x in (BREECH + 9, -8.0, 40.0):
        hh = _h(x) + 2.5
        _poly(ctx, [(x - 3, -hh), (x + 3, -hh), (x + 3, hh), (x - 3, hh)], trim, lw=1.2)
        _seg(ctx, (x - 2, -hh + 1), (x - 2, hh - 1), 1.0, mix(trim, LIGHT_HI, 0.5), outline=False)
        _seg(ctx, (x + 2, -hh + 1), (x + 2, hh - 1), 1.0, shade(trim, 0.6), outline=False)
    _poly(ctx, [(MUZZLE - 4, -9), (MUZZLE + 2, -9), (MUZZLE + 2, 9), (MUZZLE - 4, 9)], trim, lw=1.2)
    _circle(ctx, BREECH - 5, 0, 4.0, trim)
    _circle(ctx, BREECH + 8, -9, 1.8, DARK, outline=False)
    _circle(ctx, BREECH + 8, -9.5, 0.7, LIGHT_HI, outline=False)
    ctx.save()
    ctx.translate(MUZZLE + 2, 0)
    ctx.scale(0.28, 1.0)
    ctx.arc(0, 0, 7, 0, TAU)
    ctx.restore()
    _rgba(ctx, DARK)
    ctx.fill()
    if anim == "load":
        if ph < 0.5:
            _circle(ctx, MUZZLE + 14, -1, 6.5, IRON)
            _circle(ctx, MUZZLE + 12, -3.5, 1.6, (0.72, 0.72, 0.75), outline=False)
        else:
            f = (ph - 0.5) / 0.5
            _seg(ctx, (MUZZLE + 30, 0), (MUZZLE + 30 - 70 * f, 0), 2.5, wood, outline=False)
    if anim == "fire" and ph < 0.1:
        s = 1.0 - ph / 0.1
        R = 34.0 * s + 6.0
        _poly(ctx, _star(MUZZLE + 12, 0, R), (1.0, 0.55, 0.10), outline=False)
        _poly(ctx, _star(MUZZLE + 12, 0, R * 0.55), (1.0, 0.95, 0.5), outline=False)
    ctx.restore()


def _smoke(ctx, ph, elev, recoil):
    e = math.radians(elev)
    mx = TRUNNION[0] + (MUZZLE - recoil + 8) * math.cos(e)
    my = TRUNNION[1] - (MUZZLE - recoil + 8) * math.sin(e)
    for i in range(6):
        a = ph - 0.1 - i * 0.1
        if 0.0 < a < 1.0:
            x = mx + a * 60 + i * 3
            y = my - a * 80 - i * 3
            ctx.arc(x, y, 7 + a * 28, 0, TAU)
            _rgba(ctx, (0.86, 0.85, 0.82), 0.5 * (1 - a))
            ctx.fill()


def _flames(ctx, ph):
    for i in range(6):
        x = -86 + i * 14
        base = -26 - (i % 2) * 6
        h = 12 + 9 * abs(math.sin(ph * TAU * 2 + i * 1.7))
        _poly(ctx, [(x - 6, base), (x, base - h), (x + 6, base)],
              mix((1.0, 0.85, 0.3), (0.95, 0.35, 0.05), i / 5), outline=False)
    for i in range(4):
        a = (ph + i * 0.25) % 1.0
        ctx.arc(-70 + a * 30, -40 - a * 70, 6 + a * 16, 0, TAU)
        _rgba(ctx, (0.12, 0.11, 0.10), 0.45 * (1 - a))
        ctx.fill()


def _frame(ctx, wood, trim):
    _poly(ctx, [(-18, -36), (12, -36), (12, -70), (-18, -70)], shade(wood, 0.75), lw=1.5)
    _poly(ctx, [(-16, -34), (10, -34), (10, -66), (-16, -66)], wood, lw=2.0)
    _seg(ctx, (-15, -64), (-15, -36), 2.0, mix(wood, LIGHT_HI, 0.35), outline=False)
    _seg(ctx, (9, -65), (9, -35), 3.0, shade(wood, 0.55), outline=False)
    # dải sáng trên mép khung để khối gỗ nổi
    _seg(ctx, (-15, -66), (9, -66), 1.6, mix(wood, LIGHT_HI, 0.5), outline=False)
    _seg(ctx, (-16, -50), (10, -50), 2.5, IRON, outline=False)
    _seg(ctx, (-16, -51), (10, -51), 0.8, (0.6, 0.6, 0.64), outline=False)
    for x, y in ((-12, -62), (6, -62), (-12, -38), (6, -38)):
        _circle(ctx, x, y, 1.6, IRON, lw=0.8)
    _poly(ctx, [(-8, -58), (4, -58), (4, -48), (-8, -48)], shade(trim, 0.8), lw=1.2)


def _trail_end(ctx, wood):
    # bàn/mũi sắt ở đầu càng, cắm xuống đất
    _poly(ctx, [(-100, -12), (-110, -8), (-110, 0), (-100, -4)], IRON, lw=1.2)
    _seg(ctx, (-110, 0), (-112, 1.5), 2.5, IRON, outline=False)
    _seg(ctx, (-96, -10), (-96, -4), 2.0, IRON, outline=False)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    kit = kit or {}
    wood = mix(hex2rgb(kit.get("mau_giap", "#5D4037")), (0.55, 0.38, 0.20), 0.5)
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    bronze = mix(trim, (0.35, 0.22, 0.10), 0.55)
    c = {"wood": wood, "trim": trim, "bronze": bronze}

    elev, recoil = _params(anim, ph, state)
    cx = -recoil * 0.3
    sink = 8.0 if state == "broken" else 0.0
    roll = cx / WHEEL_R
    tilt = 0.5 if state == "broken" else 0.0

    ctx.save()
    _contact_shadow(ctx)
    ctx.save()
    ctx.translate(cx, sink)
    _cast_shadow(ctx, elev, recoil)
    ctx.restore()
    _tray(ctx, wood)
    _ammo(ctx)

    ctx.save()
    ctx.translate(cx, sink)
    _seg(ctx, (WHEEL_C[0], WHEEL_C[1]), (-100.0, -8.0), 9, wood)
    _trail_end(ctx, wood)
    _barrel(ctx, c, elev, recoil, anim, ph)
    _frame(ctx, wood, trim)
    _wheel(ctx, wood, trim, roll, tilt)
    _circle(ctx, TRUNNION[0], TRUNNION[1], 6.5, trim)
    _circle(ctx, TRUNNION[0], TRUNNION[1], 2.5, shade(trim, 0.6), outline=False)

    if state == "broken":
        _seg(ctx, (10, -40), (18, -28), 1.2, OUTLINE, outline=False)
    if state == "burning":
        _flames(ctx, ph)
    if anim == "fire":
        _smoke(ctx, ph, elev, recoil)
    ctx.restore()
    ctx.restore()


META_LENGTH_CHECK = 175 * 0.018
