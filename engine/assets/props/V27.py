# -*- coding: utf-8 -*-
"""V27 - Lũy đất (công sự phòng tuyến Như Nguyệt, 1077), vẽ bằng cairo theo kiểu cắt giấy 2D.

Gốc tọa độ = điểm chạm đất ở chân lũy, hướng sang phải (phía quân Tống).
100 đơn vị = 1,8 m. Ánh sáng: một nguồn sáng trái-trên (buổi chiều), bóng đổ dài về phải.
Chỉ dùng math, random.Random(seed) cố định, cairo và các hàm tiện ích của engine.rig."""
import math
import random
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, show_text_upright

META = {"id": "V27", "ten": "Lũy đất", "length_m": 9.0, "kind": "prop"}

TAU = math.tau
_RNG = random.Random(27)

_EARTH = (0.56, 0.43, 0.29)
_EARTH_LIT = (0.74, 0.61, 0.42)
_EARTH_DARK = (0.30, 0.20, 0.12)
_GRASS = (0.34, 0.48, 0.22)
_BAMBOO = (0.70, 0.62, 0.30)
_BAMBOO_LIT = (0.90, 0.84, 0.52)
_BAMBOO_DARK = (0.38, 0.32, 0.14)
_CHARRED = (0.14, 0.10, 0.08)
_WOOD = (0.42, 0.27, 0.13)
_IRON = (0.78, 0.78, 0.82)
_SHADOW = (0.0, 0.0, 0.0)

_TOP_Y = -110
_TOP = [(-190 + 10 * i, _TOP_Y + _RNG.uniform(-4.0, 2.0)) for i in range(40)]
_STAKES = [(-186 + 14 * i, 52 + _RNG.uniform(0.0, 22.0), _RNG.uniform(-2.5, 2.5)) for i in range(28)]
_STAKE_TINT = [_RNG.uniform(0.93, 1.04) for _ in range(28)]
_SPECK = [(_RNG.uniform(-290, 290), _RNG.uniform(-105, -4), _RNG.uniform(1.2, 3.0)) for _ in range(60)]
_TUFT = [(_RNG.uniform(-180, 190), _RNG.uniform(_TOP_Y - 2, _TOP_Y + 4)) for _ in range(22)]
_GRASS_BASE = [(_RNG.uniform(-285, 285), _RNG.uniform(-8, 0)) for _ in range(16)]
_DIRT = [(_RNG.uniform(0, 1), _RNG.uniform(-6, 6)) for _ in range(6)]

BROKEN_RANGE = range(9, 14)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _grad(ctx, x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for t, rgb, *a in stops:
        g.add_color_stop_rgba(t, rgb[0], rgb[1], rgb[2], a[0] if a else 1.0)
    ctx.set_source(g)


def _mound(ctx):
    """Đường bao thân lũy đất (hình thang, vai thoải về phía quân địch)."""
    ctx.move_to(-290, 0)
    ctx.line_to(-250, -40)
    for x, y in _TOP:
        ctx.line_to(x, y)
    ctx.line_to(240, -52)
    ctx.line_to(292, 0)
    ctx.close_path()


def _stake_tip(i, x):
    h, jit = _STAKES[i][1], _STAKES[i][2]
    base = (x, _TOP_Y + 4)
    tip = (x + 4 + jit, _TOP_Y - h)
    return base, tip


def _cast_shadow(ctx, state):
    """Bóng đổ: vệt tối sát chân và bóng dài kéo về phải (nguồn sáng trái-trên)."""
    ctx.save()
    ctx.translate(18, 0)
    ctx.scale(340, 14)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, _SHADOW, 0.38)
    ctx.fill()
    if state != "broken":
        ctx.move_to(-290, 0)
        ctx.line_to(292, 0)
        ctx.line_to(400, 6)
        ctx.line_to(-250, 9)
        ctx.close_path()
        _grad(ctx, -290, 0, 400, 0, [(0, _SHADOW, 0.50), (0.6, _SHADOW, 0.26), (1, _SHADOW, 0.0)])
        ctx.fill()


def _ground(ctx):
    for x, y in _GRASS_BASE:
        _seg(ctx, (x, y), (x + 4, y - 8), 2.0, _GRASS, outline=False)


def _mound_body(ctx):
    _mound(ctx)
    _grad(ctx, -290, 0, 292, 0, [(0, _EARTH_LIT), (0.40, _EARTH), (1, _EARTH_DARK)])
    ctx.fill_preserve()
    _c(ctx, OUTLINE); ctx.set_line_width(3.0); ctx.stroke()
    ctx.save()
    _mound(ctx)
    ctx.clip()
    # lớp đất (strata) nghiêng theo bề mặt
    for k, y in enumerate((-82, -58, -34, -14)):
        ctx.move_to(-300, y + (k % 2) * 3)
        ctx.curve_to(-100, y - 6, 100, y + 6, 300, y - 2)
        _c(ctx, _EARTH_DARK, 0.35)
        ctx.set_line_width(1.3)
        ctx.stroke()
    # mặt dốc bên trái được chiếu sáng: dải sáng rõ rim
    _grad(ctx, -290, 0, -120, 0, [(0, (1, 0.93, 0.75), 0.30), (1, (1, 0.93, 0.75), 0.0)])
    ctx.rectangle(-290, -140, 170, 160)
    ctx.fill()
    # mặt tối bên phải (đối diện nguồn sáng), đậm hơn
    _grad(ctx, 60, 0, 292, 0, [(0, _SHADOW, 0.0), (1, _SHADOW, 0.58)])
    ctx.rectangle(60, -140, 240, 160)
    ctx.fill()
    # occlusion đậm sát chân lũy
    _grad(ctx, 0, -28, 0, 2, [(0, _SHADOW, 0.0), (1, _SHADOW, 0.55)])
    ctx.rectangle(-300, -28, 620, 30)
    ctx.fill()
    # vệt sáng trên mép đỉnh, mờ dần về phải
    _grad(ctx, -200, 0, 130, 0, [(0, (1, 0.95, 0.80), 0.9), (1, (1, 0.95, 0.80), 0.0)])
    ctx.set_line_width(6)
    ctx.move_to(-190, _TOP_Y + 1)
    for x, y in _TOP[1:]:
        ctx.line_to(x, y + 1)
    ctx.stroke()
    for x, y, r in _SPECK:
        _c(ctx, _EARTH_DARK, 0.45)
        ctx.arc(x, y, r, 0, TAU)
        ctx.fill()
    ctx.restore()


def _tufts(ctx):
    for x, y in _TUFT:
        _seg(ctx, (x, y), (x + 3, y - 7), 2.0, _GRASS, outline=False)
        _seg(ctx, (x + 2, y), (x - 2, y - 6), 1.6, _GRASS, outline=False)


def _stake_shadows(ctx, state):
    """Bóng cọc đổ lên mặt lũy về phải-dưới."""
    ctx.set_line_cap(1)
    for i, (x, h, jit) in enumerate(_STAKES):
        if state == "broken" and i in BROKEN_RANGE:
            continue
        b, t = _stake_tip(i, x)
        ctx.set_line_width(4.6)
        _c(ctx, _SHADOW, 0.30)
        ctx.move_to(b[0] + 6, b[1] + 2)
        ctx.line_to(t[0] + 10, t[1] + 4)
        ctx.stroke()


def _palisade(ctx, state):
    """Cọc tre vót nhọn, thân dày hơn: mặt sáng trái, mặt tối phải."""
    burn = state == "burning"
    for i, (x, h, jit) in enumerate(_STAKES):
        if state == "broken" and i in BROKEN_RANGE:
            continue
        b, t = _stake_tip(i, x)
        col = shade(_BAMBOO, _STAKE_TINT[i])
        if burn:
            col = mix(col, _CHARRED, 0.65 if i % 3 else 0.35)
        bl = (b[0] - 4.6, b[1])
        br = (b[0] + 4.6, b[1])
        bm = (b[0] - 1.2, b[1])
        _poly(ctx, [bl, br, t], shade(col, 0.55), lw=1.6)
        _poly(ctx, [bl, bm, t], col, outline=False)
        if not burn:
            _seg(ctx, (bl[0] + 1.4, bl[1] - 4), (t[0] - 1.0, t[1] + 9), 1.3, _BAMBOO_LIT, outline=False)
        _seg(ctx, (t[0] - 1.4, t[1] + 22), (t[0] + 1.2, t[1] + 25), 1.4, _BAMBOO_DARK, outline=False)


def _rails(ctx, state):
    """Hai thanh phên tre đan ngang nối các cọc, có mép sáng và mép tối."""
    x0, x1 = -188, 198
    for off in (-26, -54):
        y = _TOP_Y + off
        col = _BAMBOO_DARK if state == "burning" else _BAMBOO
        _seg(ctx, (x0, y + 1.5), (x1, y + 3.5), 6, _BAMBOO_DARK)
        _seg(ctx, (x0, y - 0.8), (x1, y + 1.2), 4.2, col, outline=False)
        _seg(ctx, (x0, y - 2.0), (x1, y - 0.2), 1.2, _BAMBOO_LIT, outline=False)
        x, k = x0, 0
        while x < x1:
            up = k % 2 == 0
            _seg(ctx, (x, y - 2.8 if up else y + 2.8), (x + 8, y + (2.8 if up else -2.8)), 1.3,
                 _BAMBOO_DARK, outline=False)
            x += 8
            k += 1


def _spikes(ctx):
    """Chông tre vót nhọn cắm trên mặt dốc phải, chĩa về quân địch, có bóng."""
    for k in range(5):
        bx = 240 + k * 11
        by = bx - 292
        tip = (bx + 34, by + 18)
        _seg(ctx, (bx + 2, by + 3), (tip[0] + 3, tip[1] + 5), 4.4, _SHADOW)
    for k in range(5):
        bx = 240 + k * 11
        by = bx - 292
        tip = (bx + 34, by + 18)
        n = (-0.45, 0.9)
        b0 = (bx - n[0] * 4, by - n[1] * 4)
        b1 = (bx + n[0] * 4, by + n[1] * 4)
        _poly(ctx, [b0, b1, tip], _BAMBOO_DARK, lw=1.6)
        _poly(ctx, [b0, (bx - 0.8, by - 0.8), tip], _BAMBOO_LIT, outline=False)


def _banner(ctx, kit, ph):
    cloth = hex2rgb(kit.get("mau_co", "#aa2222"))
    trim = hex2rgb(kit.get("mau_vien", "#ffcc00"))
    px, base_y, top_y = -120, _TOP_Y - 4, _TOP_Y - 175
    _seg(ctx, (px, base_y), (px, top_y), 4.5, _WOOD)
    w = math.sin(TAU * ph) * 6
    fx = px
    ctx.move_to(fx, top_y + 2)
    ctx.curve_to(fx + 22, top_y + 2 + w, fx + 44, top_y + 2 - w, fx + 74, top_y + 2 + w)
    ctx.line_to(fx + 70, top_y + 38 + w)
    ctx.curve_to(fx + 44, top_y + 38 - w, fx + 22, top_y + 38 + w, fx, top_y + 38)
    ctx.close_path()
    _c(ctx, cloth)
    ctx.fill_preserve()
    ctx.save()
    ctx.clip()
    _grad(ctx, fx + 30, 0, fx + 74, 0, [(0, _SHADOW, 0.0), (1, _SHADOW, 0.38)])
    ctx.rectangle(fx + 30, top_y - 4, 50, 50)
    ctx.fill()
    ctx.restore()
    _c(ctx, OUTLINE); ctx.set_line_width(1.8); ctx.stroke()
    txt = kit.get("chu_tren_co") or ""
    if txt:
        ctx.select_font_face("Noto Serif CJK SC", 0, 1)
        ctx.set_font_size(26 if len(txt) <= 2 else 17)
        ext = ctx.text_extents(txt)
        ctx.move_to(fx + 37 - ext.width / 2, top_y + 26 + w)
        _c(ctx, trim)
        show_text_upright(ctx, txt)


def _basket_and_shovel(ctx, anim, ph):
    # sọt tre đựng đất (to hơn, viền đậm)
    _poly(ctx, [(-270, -2), (-212, -2), (-220, -40), (-262, -40)], _BAMBOO_DARK, lw=1.8)
    for k in range(6):
        x = -268 + k * 10
        _seg(ctx, (x, -3), (x + 7, -38), 1.2, (0.26, 0.18, 0.08), outline=False)
    for y in (-12, -24):
        _seg(ctx, (-269, y), (-213, y - 1), 1.2, (0.26, 0.18, 0.08), outline=False)
    _seg(ctx, (-270, -40), (-262, -40), 3, _BAMBOO_LIT, outline=False)
    _seg(ctx, (-212, -40), (-220, -40), 3, _BAMBOO_LIT, outline=False)
    # đất đầy sọt
    ctx.save()
    ctx.arc(-241, -40, 23, math.pi, TAU)
    _grad(ctx, -241, -56, -241, -40, [(0, _EARTH_LIT), (1, _EARTH)])
    ctx.fill_preserve()
    _c(ctx, OUTLINE); ctx.set_line_width(1.6); ctx.stroke()
    ctx.restore()
    # cuốc: cán gỗ dài, lưỡi sắt to có mặt sáng/tối rõ
    base = (-186, -10)
    swing = 10 * math.sin(TAU * ph) if anim == "build" else 0.0
    top = _pt(base, 140 + swing, 110)
    _seg(ctx, base, top, 5.5, _WOOD)
    _seg(ctx, (base[0] - 1.2, base[1] - 1), (top[0] - 1.2, top[1]), 1.4, (0.62, 0.42, 0.24), outline=False)
    _poly(ctx, [(-222, -2), (-180, -2), (-186, -26), (-214, -26)], _IRON, lw=1.6)
    _poly(ctx, [(-222, -2), (-200, -2), (-206, -26), (-214, -26)], shade(_IRON, 0.7), outline=False)
    _seg(ctx, (-212, -22), (-188, -22), 1.5, (0.97, 0.97, 1.0), outline=False)


def _build_fx(ctx, ph):
    for i, (u, _) in enumerate(_DIRT):
        t = (ph + i / 6.0) % 1.0
        x = -176 + 4 * i + 6 * u
        y = -112 + 110 * t * t
        _circle(ctx, x, y, 3.0, _EARTH_LIT if i % 2 else _EARTH, outline=False)
        _circle(ctx, x + 0.9, y - 0.9, 1.1, _EARTH_LIT, outline=False)
    _poly(ctx, [(-166, -1), (-132, -1), (-140, -14), (-158, -14)], _EARTH_LIT, lw=1.4)


def _burning_fx(ctx, ph):
    for i, (x, h, jit) in enumerate(_STAKES):
        if i % 4 != 1:
            continue
        b, t = _stake_tip(i, x)
        flick = 0.5 + 0.5 * math.sin(ph * TAU * 3 + i)
        r = 9 + 4 * flick
        _circle(ctx, t[0], t[1] - 6, r, (1.0, 0.55, 0.12), outline=False)
        _circle(ctx, t[0], t[1] - 4, r * 0.55, (1.0, 0.92, 0.35), outline=False)
        rise = (ph + i * 0.1) % 1.0
        _circle(ctx, t[0] + 4, t[1] - 24 - 44 * rise, 9 + 8 * rise, (0.32, 0.30, 0.28), outline=False)


def _broken_fx(ctx):
    _poly(ctx, [(-70, -1), (-40, -16), (-10, -8), (6, -1)], _EARTH_DARK, lw=1.5)
    _poly(ctx, [(-62, -1), (-44, -10), (-30, -3)], _EARTH_LIT, lw=1.2)
    _seg(ctx, (-58, -4), (-6, -10), 5.5, _BAMBOO_DARK)
    _seg(ctx, (-30, -12), (-18, -36), 4.5, _BAMBOO_DARK)


def draw(ctx, kit=None, anim="idle", ph=0.0, state="normal"):
    kit = kit or {}
    ph = ph % 1.0
    ctx.save()
    _cast_shadow(ctx, state)
    _ground(ctx)
    _mound_body(ctx)
    _tufts(ctx)
    _stake_shadows(ctx, state)
    _palisade(ctx, state)
    _rails(ctx, state)
    _spikes(ctx)
    _banner(ctx, kit, ph)
    _basket_and_shovel(ctx, anim, ph)
    if anim == "build":
        _build_fx(ctx, ph)
    if state == "burning":
        _burning_fx(ctx, ph)
    elif state == "broken":
        _broken_fx(ctx)
    ctx.restore()
