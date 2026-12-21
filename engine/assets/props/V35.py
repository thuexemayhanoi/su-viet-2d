# -*- coding: utf-8 -*-
"""V35 - Hỏa thuyền (fire ship) thời Trần: thuyền chở cỏ khô và dầu, thả trôi đốt thuyền địch (1285, 1288).

Kiểu cắt giấy 2D bằng cairo. Gốc (0,0) = mặt nước tại giữa thân thuyền, mũi hướng sang phải.
100 đơn vị = 1,8 m. Nguồn sáng chính ở trên-trái (buổi chiều): cạnh trên sáng, mặt phải và đáy tối,
bóng đổ trên nước và boong lệch sang phải-dưới. Không dùng file, mạng, hay random toàn cục; mọi "ngẫu nhiên"
đều là hàm băm xác định theo chỉ số."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, show_text_upright

META = {"id": "V35", "ten": "Hỏa thuyền", "length_m": 10.8, "kind": "prop"}

TAU = math.tau
L = 600.0
LIGHT_DIR = (-0.55, -0.83)
SHADOW_DIR = (0.55, 0.25)
WOOD = (0.42, 0.28, 0.16)
WOOD_DK = (0.26, 0.17, 0.09)
HULL = (0.50, 0.34, 0.20)
STRAW = (0.80, 0.68, 0.36)
STRAW_DK = (0.55, 0.43, 0.20)
JAR = (0.46, 0.27, 0.16)
JAR_LID = (0.30, 0.20, 0.12)
ROPE = (0.70, 0.60, 0.40)
IRON = (0.22, 0.21, 0.20)
COAL = (0.90, 0.35, 0.10)
SMOKE = (0.36, 0.34, 0.33)
FLAME_OUT = (0.95, 0.35, 0.08)
FLAME_MID = (1.0, 0.62, 0.12)
FLAME_IN = (1.0, 0.95, 0.55)
WATER_DK = (0.12, 0.22, 0.28)
WATER_LT = (0.85, 0.93, 1.0)
LIGHT_HI = (1.0, 0.93, 0.72)
OIL = (0.16, 0.14, 0.12)

BUNDLES = [(-225, -42, 44, 28), (-171, -42, 44, 28), (-117, -42, 44, 28), (-63, -42, 44, 28),
           (-9, -42, 44, 28), (45, -42, 44, 28), (99, -42, 44, 28), (150, -42, 40, 26),
           (-198, -70, 40, 24), (-144, -70, 40, 24), (-90, -70, 40, 24), (-36, -70, 40, 24),
           (18, -70, 40, 24), (72, -70, 40, 24)]
JARS = [-240, -120, 22, 120, 200]
OIL_BARRELS = [-300, 250]        # thùng dầu đặt cuối boong
FLAME_ANCHORS = [-190, -115, -40, 35, 105, 170]
BRAZIERS = [-262, 205]


def _hz(i):
    v = math.sin(i * 127.1 + 311.7) * 43758.5453
    return v - math.floor(v)


def _rgba(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, cx, cy, rx, ry, rgb, a=1.0, outline=False, lw=1.8):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _rgba(ctx, rgb, a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _rgba(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _seg_a(ctx, p, q, w, rgb, a=1.0):
    ctx.set_line_cap(1)
    ctx.set_line_width(w)
    _rgba(ctx, rgb, a)
    ctx.move_to(*p)
    ctx.line_to(*q)
    ctx.stroke()


def _poly_a(ctx, pts, rgb, a):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _rgba(ctx, rgb, a)
    ctx.fill()


def _lit(rgb, amount):
    if amount >= 0:
        return mix(rgb, LIGHT_HI, amount)
    return shade(rgb, 1.0 + amount)


# ---------------------------------------------------------------- thân thuyền
def _hull_pts():
    return [(-L / 2, -70), (-L / 2 + 28, -42), (L / 2 - 30, -42),
            (L / 2 + 44, -66), (L / 2 - 70, 0), (-L / 2 + 70, 0)]


def _hull_path(ctx):
    pts = _hull_pts()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _draw_hull(ctx, kit):
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    _hull_path(ctx)
    g = cairo.LinearGradient(0, -72, 0, 0)
    g.add_color_stop_rgb(0.0, *_lit(HULL, 0.45))
    g.add_color_stop_rgb(0.4, *HULL)
    g.add_color_stop_rgb(0.75, *_lit(HULL, -0.35))
    g.add_color_stop_rgb(1.0, *_lit(HULL, -0.6))
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_line_width(2.5)
    _rgba(ctx, OUTLINE)
    ctx.stroke()

    ctx.save()
    _hull_path(ctx)
    ctx.clip()
    for y in (-60, -48, -36, -24, -12):          # ván gỗ
        _seg_a(ctx, (-L / 2, y), (L / 2 + 60, y - 2), 1.6, _lit(HULL, -0.3), 0.9)
        _seg_a(ctx, (-L / 2, y - 1.6), (L / 2 + 60, y - 3.6), 1.0, LIGHT_HI, 0.25)
    rg = cairo.RadialGradient(-160, -70, 10, -160, -70, 380)   # nắng chiều trên-trái
    rg.add_color_stop_rgba(0.0, *LIGHT_HI, 0.45)
    rg.add_color_stop_rgba(1.0, *LIGHT_HI, 0.0)
    ctx.set_source(rg)
    ctx.paint()
    _seg_a(ctx, (-L / 2 + 10, -68), (L / 2 - 50, -66), 6, LIGHT_HI, 0.85)   # viền sáng cạnh trên
    k = LIGHT_DIR[0] / LIGHT_DIR[1]                                        # terminator
    _poly_a(ctx, [(40, -90), (L / 2 + 80, -90), (L / 2 + 80, 10), (40 + k * 100, 10)], OUTLINE, 0.38)
    for x in range(-260, 260, 60):                                          # đinh tán
        _circle(ctx, x, -55, 1.6, (0.15, 0.12, 0.08), outline=False)
        _circle(ctx, x - 0.5, -55.6, 0.6, LIGHT_HI, outline=False)
    ctx.restore()

    _seg(ctx, (-L / 2 + 28, -42), (L / 2 - 30, -42), 4, trim, outline=False)
    _seg_a(ctx, (-L / 2 + 28, -38), (L / 2 - 30, -38), 3.5, OUTLINE, 0.45)
    _seg(ctx, (-L / 2, -70), (-L / 2 + 28, -42), 3, WOOD_DK, outline=False)
    _poly(ctx, [(L / 2 + 44, -66), (L / 2 + 66, -80), (L / 2 + 58, -62), (L / 2 + 46, -56)], trim, lw=1.5)
    _circle(ctx, L / 2 + 52, -70, 2.2, OUTLINE, outline=False)


def _draw_rudder(ctx):
    """Bánh lái đuôi: trục gỗ và tấm lái, sáng trái tối phải."""
    x = -L / 2 - 4
    _seg(ctx, (x, -66), (x - 6, -12), 6, WOOD_DK)
    _poly(ctx, [(x - 4, -58), (x + 8, -56), (x + 6, -20), (x - 8, -18)], _lit(WOOD, 0.1), lw=1.5)
    _seg_a(ctx, (x - 3, -54), (x - 4, -22), 1.5, LIGHT_HI, 0.5)


def _draw_deck_details(ctx, kit):
    for i, x in enumerate((-260, -40, 150)):      # mái chèo
        a = math.radians(-22 + 4 * i)
        p0 = (x, -44)
        p1 = (x - 110 * math.cos(a), -44 + 110 * math.sin(a) + 36)
        _seg(ctx, p0, p1, 3.5, WOOD)
        _seg_a(ctx, (p0[0] - 1, p0[1] - 1), (p1[0] - 1, p1[1] - 1), 1, LIGHT_HI, 0.5)
    _seg(ctx, (-L / 2 + 40, -72), (L / 2 + 44, -66), 1.6, ROPE, outline=False)
    for x in (-250, 230):
        _ell(ctx, x + 4, -46, 10, 4, OUTLINE, 0.3)
        _ell(ctx, x, -48, 10, 5, ROPE, outline=True, lw=1.2)
        _ell(ctx, x - 2, -49, 5, 2.4, _lit(ROPE, 0.3), 0.8)


def _brazier(ctx, x, burning):
    yb = -42
    _poly(ctx, [(x - 3, yb - 4), (x - 5, yb), (x + 5, yb), (x + 3, yb - 4)], IRON, lw=1)
    _poly(ctx, [(x - 14, yb - 22), (x + 14, yb - 22), (x + 9, yb - 10), (x - 9, yb - 10)], IRON, lw=1.5)
    _seg_a(ctx, (x - 12, yb - 20), (x + 4, yb - 20), 2, LIGHT_HI, 0.5)
    _ell(ctx, x, yb - 22, 11, 2.5, COAL if burning else (0.25, 0.12, 0.08), 0.9)
    if burning:
        _ell(ctx, x, yb - 22, 6, 1.4, FLAME_IN, 0.9)


def _oil_barrel(ctx, x, yb):
    """Thùng dầu gỗ có đai sắt, nắp tối, bóng đổ dưới đáy."""
    _ell(ctx, x + 4, yb + 1, 16, 3, OUTLINE, 0.3)
    _poly(ctx, [(x - 14, yb - 34), (x + 14, yb - 34), (x + 15, yb - 6), (x - 15, yb - 6)], OIL, lw=1.8)
    _seg(ctx, (x - 14, yb - 26), (x + 14, yb - 26), 2, IRON, outline=False)
    _seg(ctx, (x - 14, yb - 14), (x + 14, yb - 14), 2, IRON, outline=False)
    _seg_a(ctx, (x - 10, yb - 30), (x - 10, yb - 10), 2, LIGHT_HI, 0.35)
    _ell(ctx, x, yb - 34, 14, 3.5, shade(OIL, 1.5), outline=True, lw=1.2)


def _draw_cargo(ctx, kit, burning):
    for i, (x, yb, w, h) in enumerate(BUNDLES):
        _poly_a(ctx, [(x - w / 2 + 4, yb), (x + w / 2 + 6, yb - 2), (x + w / 2 + 9, yb + 2), (x - w / 2 + 6, yb + 2)],
                OUTLINE, 0.35)
        _bundle(ctx, x, yb, w, h, i)
    for x in JARS:
        _ell(ctx, x + 10, -42, 14, 3, OUTLINE, 0.3)
        _jar(ctx, x, -42)
    for x in OIL_BARRELS:
        _oil_barrel(ctx, x, -42)
    for x in BRAZIERS:
        _brazier(ctx, x, burning)
    _seg(ctx, (-240, -66), (180, -66), 1.6, shade(STRAW_DK, 0.6), outline=False)


def _bundle(ctx, x, yb, w, h, i):
    x0, x1, y0 = x - w / 2, x + w / 2, yb - h
    _poly(ctx, [(x0, yb), (x0, y0 + 4), (x0 + 6, y0), (x1 - 6, y0), (x1, y0 + 4), (x1, yb)], STRAW)
    _poly(ctx, [(x, y0 + 2), (x1 - 6, y0), (x1, y0 + 4), (x1, yb), (x, yb)], _lit(STRAW, -0.4), outline=False)
    _seg_a(ctx, (x0 + 5, y0 + 2), (x - 2, y0 + 1), 3.5, LIGHT_HI, 0.9)
    _seg_a(ctx, (x0 + 1.5, yb - 2), (x0 + 1.5, y0 + 6), 1.5, LIGHT_HI, 0.5)
    for j in range(1, 4):
        yy = y0 + j * h / 4
        _seg(ctx, (x0 + 4, yy), (x1 - 4, yy + 1), 1.2, STRAW_DK, outline=False)
    for k in range(3):
        sx = x0 + 6 + k * (w - 12) / 2
        _seg(ctx, (sx, yb - 1), (sx + 3 * (_hz(i * 5 + k) - 0.5), yb + 3), 1.1, STRAW_DK, outline=False)
    for ty in (yb - 6, y0 + 8):
        _seg(ctx, (x0 + 2, ty), (x1 - 2, ty), 1.6, ROPE, outline=False)
        _seg_a(ctx, (x0 + 2, ty - 1), (x1 - 2, ty - 1), 0.8, LIGHT_HI, 0.6)


def _jar(ctx, x, yb):
    _ell(ctx, x + 3, yb + 1, 13, 3, OUTLINE, 0.35)
    _ell(ctx, x, yb - 16, 14, 16, _lit(JAR, -0.1), outline=True)
    _ell(ctx, x - 5, yb - 20, 4, 8, LIGHT_HI, 0.55)
    _ell(ctx, x + 7, yb - 14, 5, 12, _lit(JAR, -0.5), 0.7)
    _poly(ctx, [(x - 9, yb - 30), (x + 9, yb - 30), (x + 10, yb - 34), (x - 10, yb - 34)], JAR_LID, lw=1.5)
    _seg_a(ctx, (x - 8, yb - 31), (x + 5, yb - 31), 1.2, LIGHT_HI, 0.6)


def _draw_mast(ctx, kit):
    mast_x, top_y = -60, -300
    _seg(ctx, (mast_x, -42), (mast_x, top_y), 6, WOOD)
    _seg_a(ctx, (mast_x - 2, -42), (mast_x - 2, top_y + 10), 1.5, LIGHT_HI, 0.55)
    _seg(ctx, (mast_x - 36, -262), (mast_x + 30, -258), 4, WOOD_DK)
    _seg(ctx, (mast_x, top_y + 4), (-L / 2 + 40, -70), 1.2, ROPE, outline=False)
    _seg(ctx, (mast_x, top_y + 4), (L / 2 - 30, -42), 1.2, ROPE, outline=False)
    _seg_a(ctx, (mast_x + 4, -42), (mast_x + 4 + 0.55 * 40, -28), 5, OUTLINE, 0.3)
    flag_col = hex2rgb(kit.get("mau_co", "#B71C1C"))
    top = (mast_x, top_y)
    ctx.move_to(top[0], top[1])
    ctx.curve_to(top[0] - 20, top[1], top[0] - 40, top[1], top[0] - 58, top[1])
    ctx.line_to(top[0] - 58, top[1] + 40)
    ctx.curve_to(top[0] - 40, top[1] + 40, top[0] - 20, top[1] + 40, top[0], top[1] + 40)
    ctx.close_path()
    _rgba(ctx, flag_col)
    ctx.fill_preserve()
    ctx.set_line_width(1.5)
    _rgba(ctx, OUTLINE)
    ctx.stroke()
    _seg_a(ctx, (top[0] - 56, top[1] + 3), (top[0] - 4, top[1] + 3), 3, LIGHT_HI, 0.3)
    txt = kit.get("chu_tren_co") or "陳"          # chữ Hán thay vì Latin
    ctx.select_font_face("Noto Serif CJK SC", 0, 1)
    ctx.set_font_size(26 if len(txt) <= 2 else 14)
    ext = ctx.text_extents(txt)
    ctx.move_to(top[0] - 29 - ext.width / 2, top[1] + 27)
    _rgba(ctx, (1, 0.95, 0.7))
    show_text_upright(ctx, txt)


# ---------------------------------------------------------------- lửa và khói
def _flame(ctx, x, y, h, w, t, a=1.0):
    sway = 6 * math.sin(t)
    for rgb, k, sc in ((FLAME_OUT, 1.0, 1.0), (FLAME_MID, 0.75, 0.78), (FLAME_IN, 0.45, 0.5)):
        hh = h * k * (1 + 0.08 * math.sin(t * 1.7))
        ww = w * sc
        tip_x = x + sway * k
        ctx.move_to(x - ww, y)
        ctx.curve_to(x - ww * 1.2, y - hh * 0.45, x - ww * 0.2 + sway * 0.3, y - hh * 0.7, tip_x, y - hh)
        ctx.curve_to(x + ww * 0.4 + sway * 0.3, y - hh * 0.6, x + ww * 1.2, y - hh * 0.35, x + ww, y)
        ctx.close_path()
        _rgba(ctx, rgb, a)
        ctx.fill()


def _draw_fire(ctx, ph, intensity):
    for i, x in enumerate(FLAME_ANCHORS):
        base_y = -44 if i % 2 == 0 else -72
        n_tongue = 2 if intensity < 1 else 3
        for j in range(n_tongue):
            k = i * 3 + j
            h = (46 + 40 * _hz(k)) * intensity
            w = 14 + 8 * _hz(k + 50)
            t = TAU * ph * 1.3 + k * 1.1
            _flame(ctx, x + (j - 1) * 14, base_y - 6, h, w, t)


def _draw_smoke(ctx, ph, n, a, x0, y0):
    for i in range(n):
        f = (ph + i / n) % 1.0
        x = x0 + 70 * f + 14 * math.sin(TAU * (f * 2 + i * 0.37))
        y = y0 - 260 * f
        r = 14 + 40 * f
        _ell(ctx, x, y, r, r * 0.8, SMOKE, a * (1 - f) * 0.5)


def _draw_glow(ctx, ph, intensity):
    flick = 1 + 0.05 * math.sin(TAU * ph * 2)
    ctx.save()
    ctx.translate(0, 4)
    ctx.scale(L * 0.55 * flick, 28)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
    g.add_color_stop_rgba(0.0, 1.0, 0.6, 0.2, 0.55 * intensity)
    g.add_color_stop_rgba(1.0, 1.0, 0.4, 0.1, 0.0)
    ctx.set_source(g)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.fill()
    ctx.restore()


def _draw_reflection(ctx, ph, intensity):
    ctx.save()
    ctx.scale(1, -0.32)
    for i, x in enumerate(FLAME_ANCHORS[:4]):
        h = (46 + 30 * _hz(i * 3)) * intensity
        _flame(ctx, x, -44, h, 12, TAU * ph * 1.3 + i, 0.22)
    ctx.restore()


# ---------------------------------------------------------------- nước
def _draw_water_front(ctx, ph):
    _poly(ctx, [(-L / 2 - 40, 0), (L / 2 + 70, 0), (L / 2 + 70, 5), (-L / 2 - 40, 5)], WATER_DK, outline=False)
    for i in range(7):
        x = -L / 2 - 60 + i * (L + 120) / 6 + 8 * math.sin(TAU * ph + i)
        _seg_a(ctx, (x - 26, 9 + (i % 2) * 4), (x + 26, 9 + (i % 2) * 4), 1.6, WATER_LT, 0.4)


def _draw_water_back(ctx, ph):
    sx, sy = SHADOW_DIR
    x0, x1 = -L / 2 + 70, L / 2 - 70
    _poly_a(ctx, [(x0, 2), (x1, 2), (x1 + 90 * sx, 2 + 26 * sy), (x0 + 90 * sx, 2 + 26 * sy)], OUTLINE, 0.28)
    _poly_a(ctx, [(x0 + 10, 2), (x1 - 10, 2), (x1 + 40 * sx, 2 + 12 * sy), (x0 + 40 * sx, 2 + 12 * sy)], OUTLINE, 0.42)
    for i in range(5):
        x = -L / 2 - 80 + i * (L + 160) / 4 + 6 * math.sin(TAU * ph + i * 0.7)
        _seg_a(ctx, (x - 30, 18), (x + 30, 18), 1.4, WATER_LT, 0.3)


# ---------------------------------------------------------------- vẽ chính
def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ hỏa thuyền. Gốc = mặt nước giữa thân, mũi sang phải.
    anim: idle | drift. state: normal | burning | broken."""
    ph = ph % 1.0
    burning = state in ("burning", "broken")
    broken = state == "broken"
    intensity = 0.45 if broken else (1.0 if burning else 0.0)
    amp = 1.6 if anim == "drift" else 1.0

    ctx.save()
    _draw_water_back(ctx, ph)
    if burning:
        _draw_glow(ctx, ph, intensity)
        _draw_reflection(ctx, ph, intensity)

    bob = amp * 1.8 * math.sin(TAU * ph)
    sink = 8 if broken else 0
    tilt = (9 if broken else 0) + amp * 1.4 * math.sin(TAU * ph + 0.6)
    ctx.save()
    ctx.translate(0, bob + sink)
    ctx.rotate(math.radians(tilt))
    _draw_hull(ctx, kit)
    _draw_rudder(ctx)
    _draw_deck_details(ctx, kit)
    _draw_cargo(ctx, kit, burning)
    if broken:
        _seg(ctx, (-30, -66), (-18, -20), 3, OUTLINE, outline=False)
        _seg(ctx, (-18, -20), (-24, 0), 2, OUTLINE, outline=False)
    _draw_mast(ctx, kit)
    if burning:
        _draw_fire(ctx, ph, intensity)
    ctx.restore()

    _draw_water_front(ctx, ph)
    if broken:
        for i in range(4):
            f = (ph + i / 4) % 1.0
            _circle(ctx, 260 - 40 * i, 2 - 14 * f, 3 + 4 * f, (0.95, 0.97, 1.0), outline=False)
    if burning:
        _draw_smoke(ctx, ph, 5 if broken else 7, 0.7 if broken else 1.0, -150, -300)
    ctx.restore()
