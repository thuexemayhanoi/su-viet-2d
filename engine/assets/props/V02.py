# -*- coding: utf-8 -*-
"""V02 - Giáo sắt: đạo cụ vũ khí cận chiến, vẽ bằng cairo theo kiểu cắt giấy.
Gốc tọa độ = chỗ cầm tay; giáo hướng sang phải. 100 đơn vị = 1,8 m.
Ánh sáng: nguồn chính ở phía trên-trái, bóng đổ hướng xuống dưới-phải (cố định trong thế giới)."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix, OUTLINE

TAU = math.tau
META = {"id": "V02", "ten": "Giáo sắt", "length_m": 2.3, "kind": "weapon"}

WOOD = (0.46, 0.31, 0.17)
WOOD_DK = (0.28, 0.18, 0.09)
WOOD_LT = (0.66, 0.48, 0.30)
IRON = (0.74, 0.76, 0.80)
IRON_DK = (0.42, 0.44, 0.49)
IRON_HI = (0.97, 0.98, 1.0)
SHADOW_RGB = (0.05, 0.03, 0.02)
BUTT_X = -36
SOCKET_X = 72
BLADE_L = 22.0
BLADE_W = 8.5
SHADOW_DX, SHADOW_DY = 5.0, 8.0   # offset trong hệ thế giới (không xoay theo vật)


def _ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def _motion(anim, ph):
    """Trả về (góc nghiêng độ, độ trượt tới, độ nhấp lên xuống)."""
    s = math.sin(TAU * ph)
    tilt, ext, bob = -6.0, 0.0, 0.0
    if anim == "walk":
        tilt = -8 + 2.5 * s; bob = -1.0 * abs(s)
    elif anim == "run":
        tilt = -10 + 4.0 * s; bob = -2.0 * abs(s)
    elif anim == "attack":
        k = math.sin(math.pi * min(1.0, ph / 0.55)) if ph < 0.55 else 0.0
        tilt = -6 + 4 * k; ext = 24 * k
    elif anim == "sweep":
        if ph < 0.6:
            t = _ease(ph / 0.6)
            tilt = 14 - 44 * t; ext = 6 * t
        else:
            tilt = -30 + 36 * _ease((ph - 0.6) / 0.4)
    else:
        tilt = -6 + 1.5 * s; bob = -0.6 * abs(s)
    return tilt, ext, bob


def _rgba(ctx, rgb, a):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _poly_path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _cast(ctx, tilt, bob, fn):
    """Vẽ bóng: dịch theo hướng nguồn sáng cố định trong thế giới, rồi áp
    đúng biến đổi của vật thể (nhấp + nghiêng) để bóng khớp hình dáng."""
    ctx.save()
    ctx.translate(SHADOW_DX, SHADOW_DY)
    ctx.translate(0, bob)
    ctx.rotate(math.radians(tilt))
    fn(ctx)
    ctx.restore()


def _shadow_geom(ctx, end_x, blade_x=None):
    """Hình bóng (không dịch chuyển): cán nhiều lớp mờ dần, lưỡi nếu có."""
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for w, a in ((10.0, 0.08), (7.0, 0.14), (4.4, 0.24)):
        _rgba(ctx, SHADOW_RGB, a)
        ctx.set_line_width(w)
        ctx.move_to(BUTT_X, 0)
        ctx.line_to(end_x, 0)
        ctx.stroke()
    if blade_x is not None:
        _poly_path(ctx, _blade_pts(blade_x))
        _rgba(ctx, SHADOW_RGB, 0.26)
        ctx.fill()


def _head_shadow_geom(ctx):
    """Bóng cho đầu giáo rời: cùng nguồn sáng, chỉ khác vị trí trong thế giới."""
    ctx.save()
    ctx.translate(34, 14)
    ctx.rotate(0.55)
    _shadow_geom(ctx, 0, None)
    ctx.restore()


def _shaft(ctx, x0, x1):
    """Cán gỗ hình trụ: gradient ngang theo chiều dọc (sáng trên, tối dưới) + vân gỗ."""
    g = cairo.LinearGradient(0, -4.5, 0, 4.5)
    g.add_color_stop_rgb(0.0, *mix(WOOD, (1, 1, 1), 0.45))
    g.add_color_stop_rgb(0.35, *WOOD_LT)
    g.add_color_stop_rgb(0.7, *WOOD)
    g.add_color_stop_rgb(1.0, *shade(WOOD, 0.45))
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(7.6)
    _rgba(ctx, OUTLINE, 1.0)
    ctx.move_to(x0, 0); ctx.line_to(x1, 0); ctx.stroke()
    ctx.set_line_width(4.6)
    ctx.set_source(g)
    ctx.move_to(x0, 0); ctx.line_to(x1, 0); ctx.stroke()
    _seg(ctx, (x0 + 2, -1.6), (x1 - 2, -1.6), 0.8, IRON_HI, outline=False)
    for gy, a in ((-0.8, 0.30), (1.1, 0.28)):
        ctx.set_line_width(0.5)
        _rgba(ctx, WOOD_DK, a)
        ctx.move_to(x0 + 4, gy); ctx.line_to(x1 - 4, gy + 0.4)
        ctx.stroke()


def _butt(ctx, x):
    """Bịt đầu cán bằng sắt có điểm sáng."""
    _circle(ctx, x - 1.5, 0, 2.8, IRON_DK, lw=1.2)
    _circle(ctx, x - 2.4, -0.9, 0.9, IRON_HI, outline=False)


def _bindings(ctx, gold):
    """Hai dải buộc vàng quanh cán, có bóng đổ nhẹ về phía phải (khối tròn)."""
    for x in (-12, 9):
        _poly(ctx, [(x + 1.0, -1.8), (x + 2.8, -1.8), (x + 2.8, 3.8), (x + 1.0, 3.8)],
              shade(OUTLINE, 1.0), outline=False)
        _poly(ctx, [(x - 1.6, -2.8), (x + 1.6, -2.8), (x + 1.6, 2.8), (x - 1.6, 2.8)], gold, lw=0.9)
        _seg(ctx, (x - 0.6, -2.4), (x - 0.6, 2.4), 0.7, mix(gold, (1, 1, 1), 0.55), outline=False)


def _blade_pts(bx):
    return [(bx, -BLADE_W * 0.7), (bx + 9, -BLADE_W), (bx + BLADE_L, 0),
            (bx + 9, BLADE_W), (bx, BLADE_W * 0.7)]


def _blade(ctx, bx):
    """Lưỡi lá: mặt trên sáng, mặt dưới tối, sống giữa sáng, mép có viền tối."""
    pts = _blade_pts(bx)
    _poly(ctx, pts, IRON, lw=1.4)
    _poly(ctx, [pts[0], pts[1], pts[2], (bx, 0)], mix(IRON, (1, 1, 1), 0.42), outline=False)
    _poly(ctx, [(bx, 0), pts[2], pts[3], pts[4]], IRON_DK, outline=False)
    _seg(ctx, (bx + 2.0, 0), (bx + BLADE_L - 4, 0), 1.1, IRON_HI, outline=False)
    _seg(ctx, (bx + 2.5, -BLADE_W * 0.55), (bx + 12, -BLADE_W * 0.82), 0.8, IRON_HI, outline=False)
    _circle(ctx, bx + BLADE_L - 1.8, 0, 1.0, IRON_HI, outline=False)


def _ferrule(ctx, sx, gold):
    """Tra sắt bọc đầu cán, có vành vàng và điểm sáng."""
    _poly(ctx, [(sx - 5, -4.2), (sx + 1, -4.6), (sx + 1, 4.6), (sx - 5, 4.2)], IRON_DK, lw=1.3)
    _seg(ctx, (sx - 2.4, -4.4), (sx - 2.4, 4.4), 1.3, gold, outline=False)
    _seg(ctx, (sx - 4.5, -3.4), (sx + 0.5, -3.6), 0.9, IRON_HI, outline=False)


def _tassel(ctx, sx, red, ph):
    """Tua đỏ dày: đổ khối (mặt trái tối, mặt phải sáng), đung đưa theo nhịp."""
    sway = 2.5 * math.sin(TAU * ph)
    base = (sx - 2.5, 4.8)
    strands = [(-4.5, 15.0), (-2.5, 17.0), (-0.5, 18.5), (1.5, 17.0), (3.5, 15.0)]
    for i, (dx, length) in enumerate(strands):
        end = (base[0] - 4.0 + dx * 0.8 + sway * (0.6 + 0.1 * i), base[1] + length)
        _seg(ctx, base, end, 3.6, OUTLINE, outline=False)
        _seg(ctx, base, end, 2.4, shade(red, 0.6 if dx < 0 else 1.0), outline=False)
        _seg(ctx, (base[0] - 0.4 + dx * 0.2, base[1] + 1), (end[0] - 0.3, end[1] - 2),
             0.7, mix(red, (1, 0.8, 0.6), 0.35), outline=False)
    _circle(ctx, base[0], base[1] - 0.3, 2.3, shade(red, 0.7), lw=1.0)


def _head(ctx, sx, red, gold, ph, rag=False):
    """Đầu giáo: tua, tra, (giẻ tẩm dầu nếu cháy), lưỡi."""
    _tassel(ctx, sx, red, ph)
    if rag:
        _poly(ctx, [(sx - 6, -4.8), (sx - 1, -4.8), (sx - 1, 4.8), (sx - 6, 4.8)],
              (0.30, 0.18, 0.10), lw=1.0)
    _ferrule(ctx, sx, gold)
    _blade(ctx, sx + 1)


def _glow(ctx, x, y, r, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, 1.0, 0.7, 0.2, a)
    g.add_color_stop_rgba(1, 1.0, 0.5, 0.1, 0.0)
    ctx.set_source(g)
    ctx.arc(x, y, r, 0, TAU)
    ctx.fill()


def _fire(ctx, sx, ph):
    """Quầng sáng và lưỡi lửa nhấp nháy trên đầu lưỡi."""
    tx = sx + 1 + BLADE_L * 0.6
    _glow(ctx, tx, -2, 30, 0.55)
    for i, dx in enumerate((-6, 0, 6)):
        h = 14 + 5 * math.sin(TAU * ph * 2 + i * 1.9)
        bx = tx + dx
        ctx.move_to(bx - 4, -4)
        ctx.curve_to(bx - 4, -4 - h * 0.5, bx - 1, -4 - h * 0.7, bx, -4 - h)
        ctx.curve_to(bx + 1, -4 - h * 0.7, bx + 4, -4 - h * 0.5, bx + 4, -4)
        ctx.close_path()
        _rgba(ctx, (1.0, 0.45, 0.10), 0.9)
        ctx.fill()
        ctx.move_to(bx - 2, -4)
        ctx.curve_to(bx - 2, -4 - h * 0.3, bx, -4 - h * 0.4, bx, -4 - h * 0.55)
        ctx.curve_to(bx, -4 - h * 0.4, bx + 2, -4 - h * 0.3, bx + 2, -4)
        ctx.close_path()
        _rgba(ctx, (1.0, 0.9, 0.4), 0.95)
        ctx.fill()


def _broken_shaft(ctx):
    """Cán gãy: đầu nứt răng cưa."""
    _shaft(ctx, BUTT_X, -10)
    _poly(ctx, [(-10, -2.2), (-7, -1.2), (-8.5, 0.2), (-5.5, 2.2), (-10, 2.2)], WOOD, lw=1.2)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ giáo sắt. Gốc = chỗ cầm tay. state: normal | burning | broken."""
    ph = ph % 1.0
    broken = state == "broken"
    burning = state == "burning"
    red = hex2rgb(kit.get("mau_co", "#B71C1C"))
    gold = hex2rgb(kit.get("mau_vien", "#FFC107"))

    tilt, ext, bob = _motion(anim, ph)
    if broken:
        ext = 0.0

    if broken:
        # Mọi bóng vẽ trước, dùng cùng nguồn sáng cố định.
        _cast(ctx, tilt, bob, lambda c: _shadow_geom(c, -10, None))
        _cast(ctx, tilt, bob, _head_shadow_geom)
        ctx.save()
        ctx.translate(0, bob)
        ctx.rotate(math.radians(tilt))
        _broken_shaft(ctx)
        _butt(ctx, BUTT_X)
        _bindings(ctx, gold)
        ctx.save()
        ctx.translate(34, 14)
        ctx.rotate(0.55)
        _shaft(ctx, -18, 0)
        _head(ctx, 0, red, gold, ph)
        ctx.restore()
        ctx.restore()
    else:
        sx = SOCKET_X + ext
        rear = BUTT_X - 0.3 * ext
        blade_x = sx + 1
        _cast(ctx, tilt, bob, lambda c: _shadow_geom(c, sx + 6, blade_x))
        ctx.save()
        ctx.translate(0, bob)
        ctx.rotate(math.radians(tilt))
        _shaft(ctx, rear, sx)
        _butt(ctx, rear)
        _bindings(ctx, gold)
        _head(ctx, sx, red, gold, ph, rag=burning)
        if burning:
            _fire(ctx, sx, ph)
        ctx.restore()
