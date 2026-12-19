# -*- coding: utf-8 -*-
"""Nỏ Việt (V04) - đạo cụ vũ khí tầm xa, vẽ kiểu cắt giấy bằng cairo.
Gốc (0,0) = chỗ cầm tay; hướng sang phải; 100 đơn vị = 1,8 m.
Chỉ dùng math và engine.rig (pycairo do ctx truyền vào)."""
import math
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix, OUTLINE

META = {"id": "V04", "ten": "Nỏ Việt", "length_m": 1.0, "kind": "weapon"}

TAU = math.tau
WOOD = (0.45, 0.30, 0.15)
IRON = (0.55, 0.55, 0.58)
HEMP = (0.90, 0.87, 0.78)
BLACK = (0.0, 0.0, 0.0)


def _setc(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ease(x):
    x = max(0.0, min(1.0, x))
    return 0.5 - 0.5 * math.cos(math.pi * x)


def _cycle(ph):
    """Chu kỳ bắn: kéo dây (0-0.5), giữ (0.5-0.55), buông (0.55-0.6), tên bay (0.56-0.72),
    nạp tên lại (sau 0.85). Trả về (độ căng d, có tên trên rãnh, tiến độ bay hoặc -1)."""
    t = ph % 1.0
    if t < 0.5:
        d = _ease(t / 0.5)
    elif t < 0.55:
        d = 1.0
    elif t < 0.6:
        d = 1.0 - (t - 0.55) / 0.05
    else:
        d = 0.0
    bolt_on = t < 0.56 or t >= 0.85
    fly = (t - 0.56) / 0.16 if 0.56 <= t < 0.72 else -1.0
    return d, bolt_on, fly


def _tips(d, broken):
    """Hai đầu cung (trên, dưới) theo độ căng d; cung gãy thì đầu trên rủ thấp."""
    tipx = 22 - 8 * d
    up = (28.0, -17.0) if broken else (tipx, -28.0)
    dn = (tipx, 28.0)
    return up, dn


def _limb_path(ctx, sgn, d, broken):
    """Dựng đường cong một nhánh cung (sgn=-1 trên, +1 dưới). Trả về đầu cung."""
    ex, ey = _tips(d, broken)[0] if sgn < 0 else _tips(d, broken)[1]
    ctx.new_path()
    ctx.move_to(30, sgn * 3)
    ctx.curve_to(34, sgn * 12, ex + 6, ey - sgn * 6, ex, ey)
    return ex, ey


def _stroke_limb(ctx, sgn, d, broken, rgb):
    ctx.set_line_cap(1)
    _limb_path(ctx, sgn, d, broken)
    ctx.set_line_width(8.5); _setc(ctx, OUTLINE); ctx.stroke()
    _limb_path(ctx, sgn, d, broken)
    ctx.set_line_width(6); _setc(ctx, rgb); ctx.stroke()
    # ánh sáng từ trên trái: viền sáng lệch về phía nguồn sáng
    ctx.save()
    ctx.translate(-1.0, -1.0)
    _limb_path(ctx, sgn, d, broken)
    ctx.set_line_width(1.6); _setc(ctx, mix(rgb, (1, 1, 1), 0.35)); ctx.stroke()
    ctx.restore()


def _shadow(ctx, d, broken):
    """Bóng đổ mềm lệch xuống phải (nguồn sáng trên trái)."""
    ctx.save()
    ctx.translate(3.0, 5.0)
    ctx.set_line_cap(1)
    _setc(ctx, BLACK, 0.18)
    ctx.move_to(-18, -6); ctx.line_to(34, -4); ctx.line_to(37, 0)
    ctx.line_to(34, 4); ctx.line_to(-10, 6); ctx.line_to(-18, 2); ctx.close_path()
    ctx.fill()
    for sgn in (-1, 1):
        _limb_path(ctx, sgn, d, broken)
        ctx.set_line_width(6); ctx.stroke()
    ctx.restore()


def _bolt(ctx, nock_x, xoff, trim, burning):
    back = nock_x - 8 + xoff
    front = 46 + xoff
    wood = (0.62, 0.46, 0.26) if not burning else (0.25, 0.16, 0.08)
    _seg(ctx, (back, -6), (front, -6), 2.2, wood)
    _poly(ctx, [(front, -6), (front - 7, -9.5), (front - 7, -2.5)], IRON, lw=1.0)
    _poly(ctx, [(back, -6), (back + 6, -10.5), (back + 8, -6)], trim, lw=1.0)
    _poly(ctx, [(back, -6), (back + 6, -1.5), (back + 8, -6)], trim, lw=1.0)


def _stock(ctx, base, trim, bronze, leather, broken):
    pts = [(-18, -6), (34, -4), (37, 0), (34, 4), (-10, 6), (-18, 2)]
    _poly(ctx, pts, base, lw=2.0)
    # nửa dưới tối (đổ khối)
    _poly(ctx, [(-18, 0), (34, 0), (37, 0), (34, 4), (-10, 6), (-18, 2)], shade(base, 0.68), outline=False)
    # dải sáng trên mặt
    _seg(ctx, (-16, -4.6), (32, -3.0), 1.2, mix(base, (1, 1, 1), 0.3), outline=False)
    # rãnh đặt tên
    _seg(ctx, (-2, -4), (34, -3.5), 1.0, shade(base, 0.55), outline=False)
    # chốt đồng đầu đuôi và ngàm cung
    _poly(ctx, [(-19, -7), (-15, -7), (-15, 3), (-19, 2)], bronze, lw=1.2)
    _poly(ctx, [(27, -6), (33, -6), (33, 6), (27, 6)], bronze, lw=1.2)
    # ruồi ngắm
    _poly(ctx, [(18, -4), (21, -4), (19.5, -9)], IRON, lw=1.0)
    if broken:
        _seg(ctx, (6, -4), (10, 4), 1.2, shade(base, 0.4), outline=False)


def _grip(ctx, leather, bronze):
    _poly(ctx, [(-8, 5), (4, 5), (3, 17), (-7, 17)], leather, lw=1.5)
    for y in (8, 11.5, 15):
        _seg(ctx, (-8, y), (3, y + 0.5), 1.0, shade(leather, 0.65), outline=False)
    # cò và cò bảo vệ bằng đồng
    _seg(ctx, (3, 5), (9, 12), 2.0, bronze)
    _seg(ctx, (9, 12), (14, 6), 2.0, bronze)
    _poly(ctx, [(5, 6), (9, 6), (8, 11), (5, 10)], bronze, lw=1.0)


def _stirrup(ctx):
    """Bàn đạp sắt phía trước để đạp khi lên dây."""
    _seg(ctx, (14, 5), (14, 14), 2.0, IRON)
    _seg(ctx, (14, 14), (24, 14), 2.5, IRON)
    _seg(ctx, (24, 14), (24, 5), 2.0, IRON)


def _flames(ctx, ph):
    for i in range(6):
        x = -16 + i * 9 + 2 * math.sin(TAU * (ph + i * 0.17))
        rise = ((ph * 2.0 + i * 0.19) % 1.0)
        y = -8 - 10 * rise
        r = (4.0 + 2.5 * (1 - rise)) * (0.8 + 0.2 * math.sin(TAU * (ph * 3 + i)))
        _circle(ctx, x, y + 4, r + 2, (1.0, 0.45, 0.08), outline=False)
        _circle(ctx, x, y, r, (1.0, 0.78 - 0.2 * rise, 0.2), outline=False)


def _splinter(ctx, limb):
    """Mảnh cung gãy rơi lơ lửng bên cạnh."""
    _seg(ctx, (18, -22), (14, -31), 3.2, limb)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    leather = hex2rgb(kit.get("mau_giap", "#5D4037"))
    bronze = shade(trim, 0.72)
    burning = state == "burning"
    broken = state == "broken"
    base = (0.18, 0.11, 0.06) if burning else WOOD
    limb = mix(leather, (0.80, 0.62, 0.38), 0.35)
    if burning:
        limb = mix(limb, (0.15, 0.08, 0.04), 0.5)

    aiming = anim in ("aim", "attack", "shoot")
    if aiming:
        d, bolt_on, fly = _cycle(ph)
    else:
        d, bolt_on, fly = 0.0, True, -1.0

    ctx.save()
    if not aiming:
        # rung nhẹ khi cầm chờ, quay quanh chỗ cầm
        ctx.rotate(math.radians(2.0 * math.sin(TAU * ph)))

    _shadow(ctx, d, broken)

    # nhánh cung dưới (phía sau thân)
    _stroke_limb(ctx, 1, d, broken, limb)

    # thân nỏ
    _stock(ctx, base, trim, bronze, leather, broken)

    # tên trên rãnh
    nock_x = 22 - 20 * d
    if bolt_on:
        _bolt(ctx, nock_x, 0.0, trim, burning)
    if fly >= 0:
        xoff = fly * 220.0
        if fly < 0.5:
            # vệt chuyển động phía sau mũi tên
            _seg(ctx, (14 + xoff - 40, -6), (14 + xoff, -6), 1.0, (0.9, 0.9, 0.85), outline=False)
        _bolt(ctx, 22, xoff, trim, burning)

    # nhánh cung trên
    _stroke_limb(ctx, -1, d, broken, limb)
    if broken:
        _splinter(ctx, limb)

    # dây cung nối hai đầu cung qua điểm nạp tên
    up, dn = _tips(d, broken)
    sag = 1.5 if broken else 0.0
    _seg(ctx, up, (nock_x, -5.0 + sag), 1.6, HEMP, outline=False)
    _seg(ctx, (nock_x, -5.0 + sag), dn, 1.6, HEMP, outline=False)

    _grip(ctx, leather, bronze)
    _stirrup(ctx)

    if burning:
        _flames(ctx, ph)

    ctx.restore()
