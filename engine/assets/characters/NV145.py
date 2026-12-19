# -*- coding: utf-8 -*-
"""NV145 - Lê Văn An, Tướng Lam Sơn (năm 1427), cưỡi ngựa, cầm giáo.
Kiểu cắt giấy 2D (cutout) vẽ bằng cairo, dựa trên engine.rig.
view="full": toàn thân quanh điểm chạm đất, quay mặt sang phải.
view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị."""
import math
from engine.rig import (pose, draw_horse, _seg, _poly, _circle, _pt,
                        hex2rgb, shade, mix, OUTLINE)

META = {"id": "NV145", "ten": "Lê Văn An", "height": 1.0}

TAU = math.tau
SILK = hex2rgb("#28B463")
VISEMES = ("X", "A", "E", "I", "O", "U", "F")
INK = (0.12, 0.07, 0.05)
BEARD = (0.24, 0.15, 0.09)
LIP = (0.50, 0.22, 0.20)
MOUTH_DARK = (0.22, 0.07, 0.06)
TEETH = (0.96, 0.94, 0.90)
EXPRS = ("neutral", "angry", "determined", "sad", "shout", "smile", "fear")

LIGHT_SHIFT = (-6.0, -6.0)         # mặt trời buổi trưa, chiếu từ trên-trái
SHADOW_K = 0.50


# ---------------------------------------------------------------- tiện ích
def _rgba(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=2.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _rgba(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _rgba(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _ell_shaded(ctx, x, y, rx, ry, base, lw=2.0):
    """Bầu dục đổ khối: mặt khuất tối ở dưới-phải, mặt sáng lệch về nguồn sáng."""
    _ell(ctx, x, y, rx, ry, shade(base, SHADOW_K), outline=False)
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.clip()
    _ell(ctx, x + LIGHT_SHIFT[0], y + LIGHT_SHIFT[1], rx, ry, base, outline=False)
    ctx.reset_clip()
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _rgba(ctx, OUTLINE)
    ctx.set_line_width(lw)
    ctx.stroke()


def _cut(ctx, pts, base, lw=1.6):
    """Mảng màu phẳng có bóng đổ theo nguồn sáng."""
    _poly(ctx, pts, shade(base, SHADOW_K), outline=False)
    ctx.save()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.clip()
    _poly(ctx, [(p[0] + LIGHT_SHIFT[0], p[1] + LIGHT_SHIFT[1]) for p in pts], base, outline=False)
    ctx.restore()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_line_width(lw)
    _rgba(ctx, OUTLINE)
    ctx.stroke()


def _cut_circle(ctx, x, y, r, base):
    _circle(ctx, x, y, r, shade(base, SHADOW_K), outline=False)
    ctx.save()
    ctx.arc(x, y, r, 0, TAU)
    ctx.clip()
    _circle(ctx, x + LIGHT_SHIFT[0], y + LIGHT_SHIFT[1], r, base, outline=False)
    ctx.restore()
    ctx.arc(x, y, r, 0, TAU)
    ctx.set_line_width(2)
    _rgba(ctx, OUTLINE)
    ctx.stroke()


def _ground(ctx, rx, ry=7.0, a=0.32):
    """Bóng đổ dưới chân."""
    ctx.save()
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _rgba(ctx, (0.05, 0.04, 0.03), a)
    ctx.fill()


# ---------------------------------------------------------------- khẩu hình
def _mouth(ctx, mx, my, vis, expr, mscale):
    """Khẩu hình tiếng Việt theo viseme; mscale phóng to để đọc ở cỡ nhỏ."""
    corner = {"smile": -1.0, "sad": 1.1, "angry": 0.6, "fear": 0.3}.get(expr, 0.0)
    if expr == "shout" and vis in ("X", "E", "I"):
        vis = "A"
    ctx.save()
    ctx.translate(mx, my)
    ctx.scale(mscale, mscale)
    mx, my = 0.0, 0.0
    if vis == "A":
        ry = 3.6 if expr == "shout" else 2.8
        _ell(ctx, mx, my, 2.6, ry, MOUTH_DARK, outline=False)
        _ell(ctx, mx, my + ry * 0.45, 1.5, ry * 0.35, (0.75, 0.35, 0.35), outline=False)
        _seg(ctx, (mx - 1.8, my - ry * 0.7), (mx + 1.8, my - ry * 0.7), 0.8, TEETH, outline=False)
    elif vis == "E":
        _ell(ctx, mx, my, 3.2, 1.7, MOUTH_DARK, outline=False)
        _seg(ctx, (mx - 3.2, my), (mx + 3.2, my), 0.7, LIP, outline=False)
    elif vis == "I":
        _seg(ctx, (mx - 3.2, my + corner * 0.5), (mx + 3.2, my + corner * 0.5), 1.5, MOUTH_DARK, outline=False)
        _seg(ctx, (mx - 3.2, my - 0.2), (mx + 3.2, my - 0.2), 0.7, LIP, outline=False)
    elif vis == "O":
        _ell(ctx, mx, my, 2.2, 2.5, LIP, outline=False)
        _ell(ctx, mx, my, 1.3, 1.7, MOUTH_DARK, outline=False)
    elif vis == "U":
        _ell(ctx, mx + 0.4, my, 1.3, 1.2, LIP, outline=False)
        _ell(ctx, mx + 0.4, my, 0.6, 0.6, MOUTH_DARK, outline=False)
    elif vis == "F":
        _ell(ctx, mx, my + 0.6, 2.5, 1.0, LIP, outline=False)
        _seg(ctx, (mx - 2.0, my - 0.1), (mx + 2.0, my - 0.1), 1.2, TEETH, outline=False)
        _seg(ctx, (mx - 2.4, my + 0.7), (mx + 2.4, my + 0.7), 0.5, MOUTH_DARK, outline=False)
    else:  # X: môi khép (m, b, p)
        ys = my + corner * 0.6
        _seg(ctx, (mx - 2.8, ys), (mx, my), 1.2, LIP, outline=False)
        _seg(ctx, (mx, my), (mx + 2.8, ys), 1.2, LIP, outline=False)
    ctx.restore()


# ---------------------------------------------------------------- khuôn mặt
def _face(ctx, cx, cy, k, prof, expr, vis, beard, blink, mscale):
    """Đặc điểm khuôn mặt trong hệ đơn vị đầu bán kính 10.
    prof=True: nghiêng phải (toàn thân); False: chính diện (cận cảnh)."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(k, k)
    if expr in ("angry", "shout"):
        bi, bo = -3.0, -7.2
    elif expr == "sad":
        bi, bo = -6.6, -3.2
    elif expr == "fear":
        bi, bo = -7.2, -6.8
    elif expr == "determined":
        bi, bo = -4.0, -4.6
    else:
        bi, bo = -4.6, -4.6
    bw = 2.2 if expr in ("angry", "determined", "shout") else 1.6

    if prof:
        eyes = [(4.6, -1.2)]
        brows = [((2.0, bi), (8.0, bo))]
        nose = [(7.4, -1.0), (10.4, 2.6), (7.8, 3.0)]
        mc = (6.6, 5.6)
        nasio = ((8.4, 1.6), (9.6, 5.2))
    else:
        eyes = [(-4.0, -1.4), (4.0, -1.4)]
        brows = [((-1.5, bi), (-7.0, bo)), ((1.5, bi), (7.0, bo))]
        nose = [(0.0, -1.2), (1.4, 2.6), (-0.4, 2.9)]
        mc = (0.0, 6.4)
        nasio = ((-2.6, 1.6), (-3.6, 4.6))

    if beard:
        if prof:
            _poly(ctx, [(5.0, 6.8), (8.0, 6.6), (7.2, 10.6), (5.4, 11.0)], BEARD, outline=False)
        else:
            _poly(ctx, [(-2.6, 7.2), (2.6, 7.2), (2.0, 10.6), (0.0, 11.4), (-2.0, 10.6)], BEARD, outline=False)

    for ex, ey in eyes:
        if blink:
            _seg(ctx, (ex - 1.5, ey), (ex + 1.5, ey), 1.0, INK, outline=False)
            continue
        if expr == "fear":
            _ell(ctx, ex, ey, 1.7, 1.9, TEETH, outline=False)
            _circle(ctx, ex, ey, 1.0, INK, outline=False)
        elif expr == "smile":
            _seg(ctx, (ex - 1.5, ey + 0.4), (ex, ey - 0.8), 0.9, INK, outline=False)
            _seg(ctx, (ex, ey - 0.8), (ex + 1.5, ey + 0.4), 0.9, INK, outline=False)
        elif expr in ("angry", "shout", "determined"):
            _ell(ctx, ex, ey, 1.5, 0.9, TEETH, outline=False)
            _circle(ctx, ex, ey, 1.0, INK, outline=False)
            _seg(ctx, (ex - 1.7, ey - 1.1), (ex + 1.7, ey - 0.7), 0.8, INK, outline=False)
        else:
            _ell(ctx, ex, ey, 1.5, 1.1, TEETH, outline=False)
            _circle(ctx, ex, ey, 1.05 if expr == "sad" else 1.15, INK, outline=False)
            _seg(ctx, (ex - 1.7, ey - 1.1), (ex + 1.7, ey - 1.1), 0.8, INK, outline=False)

    for p, q in brows:
        _seg(ctx, p, q, bw, INK, outline=False)

    skin_dark = (0.42, 0.25, 0.14)
    _seg(ctx, nose[0], nose[1], 0.9, skin_dark, outline=False)
    _seg(ctx, nose[1], nose[2], 0.8, skin_dark, outline=False)
    if expr in ("sad", "angry", "shout", "determined"):
        _seg(ctx, nasio[0], nasio[1], 0.7, skin_dark, outline=False)

    _mouth(ctx, mc[0], mc[1], vis, expr, mscale)
    ctx.restore()


# ---------------------------------------------------------------- đầu chung
def _head(ctx, x, y, skin, kit):
    """Đầu đổ khối + nón đồng (conical_bronze)."""
    bronze = mix(hex2rgb("#8A6A2A"), (0.8, 0.6, 0.2), 0.45)
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    _ell_shaded(ctx, x - 1.0, y - 3.0, 9.6, 11.0, skin)
    _ell(ctx, x - 9.4, y - 1.5, 2.0, 2.7, shade(skin, 0.85))
    _poly(ctx, [(x - 6, y + 7), (x + 7, y + 6), (x + 6, y + 9), (x - 5, y + 10)], shade(skin, 0.5), outline=False)
    _cut(ctx, [(x - 14, y - 8), (x + 14, y - 8), (x, y - 26)], bronze, lw=1.6)
    _seg(ctx, (x - 14, y - 8), (x + 14, y - 8), 2.5, trim)
    _seg(ctx, (x, y - 26), (x, y - 10), 1.0, shade(bronze, 0.6), outline=False)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, vis):
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    dead = anim in ("die", "dead")
    _ground(ctx, 150, 8)
    if dead:
        turn = -80 * (min(1.0, ph * 1.3) if anim == "die" else 1.0)
        ctx.save()
        ctx.translate(-60, -4)
        ctx.rotate(math.radians(turn))
        ctx.translate(60, 4)
        draw_horse(ctx, kit, anim="idle", ph=0.0, rider_unit="spear", general=False)
        ctx.restore()
        return

    horse_anim = anim if anim in ("walk", "run", "attack") else "idle"
    draw_horse(ctx, kit, anim=horse_anim, ph=ph, rider_unit="spear", general=False)

    run = horse_anim in ("run", "attack")
    bob = (6 if run else 2) * abs(math.sin(TAU * ph))
    rider_anim = "attack" if horse_anim == "attack" else "idle"
    lean = pose(rider_anim, ph, "thrust")["lean"]
    L = math.radians(lean)
    hx = -4 - 42 * math.sin(L)
    hy = -70 - bob - 28 - 42 * math.cos(L) + 1.0
    # đầu phóng to để khuôn mặt và khẩu hình đọc được ở cỡ toàn thân
    S = 1.35
    ctx.save()
    ctx.translate(hx, hy)
    ctx.scale(S, S)
    ctx.translate(-hx, -hy)
    _head(ctx, hx, hy, skin, kit)
    blink = expr == "neutral" and 0.93 < ph < 0.99 and horse_anim == "idle"
    _face(ctx, hx, hy, 1.3, True, expr, vis, True, blink, mscale=1.9)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, anim, ph, expr, vis):
    cloth = hex2rgb(kit.get("mau_ao", "#1B5E20"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    dead = anim in ("dead", "die")
    breath = 1.5 * math.sin(TAU * ph) if not dead else 0.0
    nod = {"shout": 2.5 * math.sin(TAU * ph), "angry": -1.5, "sad": 2.0}.get(expr, 0.0)
    tilt = math.radians({"determined": -3, "shout": 4 * math.sin(TAU * ph)}.get(expr, 0.0))
    ctx.save()
    ctx.translate(0, breath)

    _cut(ctx, [(-74, 80), (-72, -18), (-44, -40), (-14, -48), (14, -48), (44, -40), (72, -18), (74, 80)], cloth)
    _seg(ctx, (-30, -30), (-36, 60), 1.4, shade(cloth, 0.6), outline=False)
    _seg(ctx, (30, -30), (36, 60), 1.4, shade(cloth, 0.6), outline=False)
    _seg(ctx, (-56, -4), (-60, 40), 1.2, shade(cloth, 0.6), outline=False)
    _cut(ctx, [(-9, -44), (9, -44), (10, -62), (-10, -62)], skin)
    _poly(ctx, [(-10, -50), (10, -50), (10, -44), (-10, -44)], shade(skin, 0.5), outline=False)
    _cut(ctx, [(-50, -36), (50, -36), (44, 40), (0, 54), (-44, 40)], armor)
    for y in (-6, 22):
        _seg(ctx, (-44, y), (44, y), 2, shade(armor, 0.55), outline=False)
    _seg(ctx, (0, -34), (0, 48), 1.2, shade(armor, 0.6), outline=False)
    _seg(ctx, (-48, -36), (48, -36), 4, trim)
    _cut_circle(ctx, -58, -28, 18, armor)
    _cut_circle(ctx, 58, -28, 18, armor)
    _seg(ctx, (-40, -44), (42, 70), 9, SILK)
    _seg(ctx, (-40, -44), (42, 70), 3, mix(SILK, (1, 1, 1), 0.35), outline=False)

    # xoay đầu quanh tâm đầu: dịch về gốc, xoay, dịch về lại
    ctx.save()
    ctx.translate(0, -80 + nod)
    ctx.rotate(tilt)
    ctx.translate(0, 80 - nod)
    _head(ctx, 0, -80 + nod, skin, kit)
    blink = expr == "neutral" and 0.93 < ph < 0.99 and anim == "idle"
    _face(ctx, 0, -80 + nod, 3.0, False, expr, vis, True, blink, mscale=1.3)
    ctx.restore()
    ctx.restore()


# ---------------------------------------------------------------- điểm vào
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Lê Văn An. view='full' hoặc 'bust'."""
    ph = ph % 1.0
    vis = mouth if mouth in VISEMES else "X"
    if expr not in EXPRS:
        expr = "neutral"
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, anim, ph, expr, vis)
    else:
        _full(ctx, kit, anim, ph, expr, vis)
    ctx.restore()
