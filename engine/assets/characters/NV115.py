# -*- coding: utf-8 -*-
"""NV115 - Lý Hằng, Tướng quân Nguyên Mông (năm 1285).
Cutout cairo: giáp, kiếm và khiên gỗ theo kit K17, cưỡi ngựa trắng.
Nguồn sáng: phía trên bên trái. Chỉ dùng math, cairo và engine.rig.
Không đọc file, không mạng, không random toàn cục."""
import math
import cairo
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE,
                        draw_human, draw_horse, pose, _helmet)

META = {"id": "NV115", "ten": "Lý Hằng", "height": 1.0}

TAU = math.tau
CHAR_RGB = hex2rgb("#1A5276")
HAIR = (0.08, 0.06, 0.05)
MOUTH_DARK = (0.28, 0.08, 0.06)
TONGUE = (0.70, 0.28, 0.26)
TEETH = (0.96, 0.94, 0.86)
LIGHT_DIR = (-0.6, -0.8)
SHADOW_OFF = 0.35
HILITE = (1.0, 0.97, 0.88)

EXPR = {
    "neutral":    dict(brow=-9.0,  tilt=0.0,  lid=0.0,  smile=0.0,  open=1.0, eye_r=1.6, bw=1.0),
    "angry":      dict(brow=-9.5,  tilt=3.0,  lid=0.45, smile=-0.8, open=0.8, eye_r=1.4, bw=1.6),
    "determined": dict(brow=-8.5,  tilt=1.2,  lid=0.25, smile=0.0,  open=0.6, eye_r=1.5, bw=1.5),
    "sad":        dict(brow=-9.0,  tilt=-3.0, lid=0.1,  smile=-1.2, open=0.6, eye_r=1.7, bw=1.0),
    "shout":      dict(brow=-10.5, tilt=1.0,  lid=0.0,  smile=-0.2, open=1.8, eye_r=1.7, bw=1.2),
    "smile":      dict(brow=-9.5,  tilt=-0.5, lid=0.1,  smile=1.4,  open=0.8, eye_r=1.6, bw=1.0),
    "fear":       dict(brow=-11.5, tilt=-2.5, lid=-0.2, smile=-0.4, open=1.2, eye_r=2.2, bw=0.9),
}

# Khẩu hình tiếng Việt: (rx, ry) miệng mở; X là môi khép (m, b, p).
MOUTH_SHAPE = {
    "X": (0.0, 0.0),
    "A": (2.0, 2.3),
    "E": (2.1, 1.2),
    "I": (2.6, 0.7),
    "O": (1.2, 1.9),
    "U": (0.9, 1.1),
    "F": (2.2, 0.0),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _head(p, sit):
    hip = (0, -28) if sit else (0, -50 - p["bob"])
    sh = _pt(hip, 180 + p["lean"], 30)
    return _pt(sh, 180 + p["lean"], 12)


def _soft_ellipse(ctx, cx, cy, rx, ry, alpha, layers=1):
    """Bóng mềm: một lần fill với gradient xuyên tâm (nhanh hơn nhiều lớp elip)."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(max(0.01, rx), max(0.01, ry))
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
    g.add_color_stop_rgba(0.0, 0, 0, 0, alpha)
    g.add_color_stop_rgba(0.55, 0, 0, 0, alpha * 0.7)
    g.add_color_stop_rgba(1.0, 0, 0, 0, 0.0)
    ctx.set_source(g)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.fill()
    ctx.restore()


def _cast_shadow(ctx, cx, rx, ry):
    _soft_ellipse(ctx, cx + SHADOW_OFF * rx, 0, rx, ry, 0.34)
    _soft_ellipse(ctx, cx, 0, rx * 0.5, ry * 0.5, 0.26)


def _shaded_disc(ctx, x, y, r, rgb, lw=1.5):
    _circle(ctx, x, y, r, rgb, lw=lw)
    ctx.save()
    ctx.arc(x, y, r, 0, TAU)
    ctx.clip()
    _circle(ctx, x - LIGHT_DIR[0] * r * 0.45, y - LIGHT_DIR[1] * r * 0.45, r * 1.05,
            shade(rgb, 0.78), outline=False)
    _circle(ctx, x + LIGHT_DIR[0] * r * 0.7, y + LIGHT_DIR[1] * r * 0.7, r * 0.55,
            mix(rgb, HILITE, 0.35), outline=False)
    ctx.restore()
    ctx.arc(x, y, r, 0, TAU)
    ctx.set_line_width(lw)
    _c(ctx, OUTLINE)
    ctx.stroke()


def _mouth(ctx, cx, cy, vis, ex, zoom=1.0):
    sm = ex["smile"]
    ey = cy - sm * 0.7
    if vis == "X":
        ctx.move_to(cx - 2.6 * zoom, ey)
        ctx.curve_to(cx - 0.9, cy + sm * 1.5, cx + 0.9, cy + sm * 1.5, cx + 2.6 * zoom, ey)
        ctx.set_line_cap(1)
        ctx.set_line_width(1.4 * zoom)
        _c(ctx, MOUTH_DARK)
        ctx.stroke()
        return
    if vis == "F":
        _poly(ctx, [(cx - 2.2 * zoom, cy - 0.9), (cx + 2.2 * zoom, cy - 0.9),
                    (cx + 2.2 * zoom, cy + 0.7), (cx - 2.2 * zoom, cy + 0.7)], TEETH, lw=0.6)
        _seg(ctx, (cx - 2.6 * zoom, cy + 1.5), (cx + 2.6 * zoom, cy + 1.5), 1.1 * zoom, MOUTH_DARK, outline=False)
        return
    rx, ry = MOUTH_SHAPE[vis]
    rx = rx * zoom
    ry = max(0.5, ry * ex["open"]) * zoom
    my = cy - sm * 0.3
    ctx.save()
    ctx.translate(cx, my)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, MOUTH_DARK)
    ctx.fill_preserve()
    ctx.set_line_width(0.9)
    _c(ctx, OUTLINE)
    ctx.stroke()
    if ry > 0.8 * zoom:
        ctx.save()
        ctx.translate(cx, my - ry * 0.45)
        ctx.scale(rx * 0.8, ry * 0.35)
        ctx.arc(0, 0, 1, 0, math.pi)
        ctx.restore()
        _c(ctx, TEETH)
        ctx.fill()
    if ry > 1.2 * zoom:                     # lưỡi
        ctx.save()
        ctx.translate(cx, my + ry * 0.45)
        ctx.scale(rx * 0.55, ry * 0.38)
        ctx.arc(0, 0, 1, 0, TAU)
        ctx.restore()
        _c(ctx, TONGUE)
        ctx.fill()


def _face(ctx, expr, vis, front, skin, beard=False, zoom=1.0):
    """Hệ tọa độ đầu: gốc tâm đầu, bán kính 9.5. Lông mày nằm dưới mép mũ."""
    ex = EXPR[expr]
    by = -3.6 + (ex["brow"] + 9.5) * 0.5
    t = ex["tilt"] * 0.5
    skin_d = shade(skin, 0.82)
    bw = ex["bw"] * zoom
    er = ex["eye_r"] * zoom
    ey0 = -0.3
    if front:
        eyes = [(-3.9, ey0), (3.9, ey0)]
        brows = [((-8.0, by - t * 0.5), (-1.8, by + t)), ((8.0, by - t * 0.5), (1.8, by + t))]
        mx, my = 0.0, 5.0
        _seg(ctx, (0.3, 0.5), (0.3, 3.0), 0.9, skin_d, outline=False)
        _poly(ctx, [(-1.5, 3.4), (1.7, 3.4), (0.2, 2.2)], skin_d, outline=False)
        _circle(ctx, -6.0, 3.2, 1.6, mix(skin, (0.8, 0.3, 0.25), 0.25), outline=False)
        _circle(ctx, 6.0, 3.2, 1.6, mix(skin_d, (0.8, 0.3, 0.25), 0.25), outline=False)
    else:
        eyes = [(4.2, ey0)]
        brows = [((1.2, by + t), (7.8, by - t * 0.5))]
        mx, my = 6.4, 4.6
        _poly(ctx, [(8.6, 0.0), (10.6, 3.0), (8.4, 3.2)], skin_d, lw=0.6)
        _circle(ctx, -1.2, 1.4, 2.2, skin_d, lw=0.6)

    for a, b in brows:
        _seg(ctx, a, b, 1.3 * bw, HAIR, outline=False)

    for x, y in eyes:
        _circle(ctx, x, y, er + 0.5, (0.95, 0.93, 0.88), outline=False)
        _circle(ctx, x + 0.3, y + 0.1, er * 0.75, HAIR, outline=False)
        _circle(ctx, x + 0.9, y - 0.6, 0.45 * zoom, (1, 1, 1), outline=False)
        ctx.set_line_width(0.8 * zoom)
        ctx.arc(x, y, er + 0.5, math.pi * 1.05, math.pi * 1.95)
        _c(ctx, OUTLINE)
        ctx.stroke()
        if ex["lid"] > 0:
            d = (er + 0.5) * 2 * ex["lid"]
            top = y - er - 0.5
            _poly(ctx, [(x - er - 1.2, top), (x + er + 1.2, top), (x + er + 1.2, top + d), (x - er - 1.2, top + d)],
                  skin, outline=False)
            _seg(ctx, (x - er - 1.2, top + d), (x + er + 1.2, top + d), 0.7, HAIR, outline=False)

    _mouth(ctx, mx, my, vis, ex, zoom)

    if front and beard:
        ctx.move_to(-3.6, my - 1.6)
        ctx.curve_to(-1.5, my - 3.0, 1.5, my - 3.0, 3.6, my - 1.6)
        ctx.curve_to(1.5, my - 1.9, -1.5, my - 1.9, -3.6, my - 1.6)
        _c(ctx, HAIR)
        ctx.fill()
        _poly(ctx, [(-3.0, my + 2.6), (3.0, my + 2.6), (0.0, my + 7.0)], HAIR, outline=False)


def _front_helmet(ctx, k):
    """Mũ sắt nhọn nhìn chính diện, đối xứng, có hai tai che má."""
    metal = hex2rgb(k.get("mau_giap", "#455A64"))
    trim = hex2rgb(k.get("mau_vien", "#80CBC4"))
    _seg(ctx, (0, -11), (0, -19.5), 2.6, metal)
    _circle(ctx, 0, -21, 3.0, trim, lw=1.0)
    for sx in (-1, 1):
        _poly(ctx, [(sx * 11.3, -2.5), (sx * 9.0, -2.5), (sx * 8.6, 8.5), (sx * 11.8, 7.5)],
              shade(metal, 0.8 if sx > 0 else 0.95), lw=1.4)
    ctx.arc(0, -1.5, 11.5, math.pi, TAU)
    ctx.close_path()
    _c(ctx, metal)
    ctx.fill_preserve()
    ctx.set_line_width(1.6)
    _c(ctx, OUTLINE)
    ctx.stroke()
    ctx.arc(0, -1.5, 11.5, -math.pi / 2, 0)
    ctx.line_to(0, -1.5)
    ctx.close_path()
    _c(ctx, shade(metal, 0.72))
    ctx.fill()
    ctx.arc(-3.5, -4.0, 7.5, math.pi * 1.1, math.pi * 1.55)
    ctx.set_line_width(1.2)
    _c(ctx, mix(metal, HILITE, 0.45))
    ctx.stroke()
    _poly(ctx, [(-11.5, -3.0), (11.5, -3.0), (11.0, -5.8), (-11.0, -5.8)], shade(trim, 0.85), lw=1.2)
    _circle(ctx, 0, -4.4, 1.2, trim, outline=False)


def _side_patch(ctx, skin, k):
    """Che mắt/ râu của rig và dựng lại mặt nghiêng có đổ khối, rồi vẽ lại mũ."""
    ctx.save()
    ctx.rectangle(-10, -2.2, 25, 20)
    ctx.clip()
    ctx.arc(0, 0, 9.3, 0, TAU)
    ctx.clip()
    _circle(ctx, 0, 0, 10, shade(skin, 0.82), outline=False)
    _circle(ctx, -1.5, -1.5, 8.3, skin, outline=False)
    ctx.restore()
    _helmet(ctx, k.get("mu", "pointed_iron"), 0, 0, k)


def _full(ctx, k, anim, ph, expr, vis):
    skin = hex2rgb(k.get("mau_da", "#D9B38C"))
    k2 = dict(k)
    k2["khien"] = "none"
    if anim in ("die", "dead"):
        _cast_shadow(ctx, 10, 48, 7)
        draw_human(ctx, k2, "sword_shield", anim, ph, 1.0, cape=True, beard=True)
        p = pose(anim, ph, "slash")
        ctx.save()
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
        hx, hy = _head(p, False)
        ctx.translate(hx, hy)
        ctx.scale(1.6, 1.6)
        _side_patch(ctx, skin, k)
        _face(ctx, expr, vis, False, skin, zoom=1.2)
        ctx.restore()
        return

    hanim = anim if anim in ("walk", "run", "attack") else "idle"
    ranim = "attack" if hanim == "attack" else "idle"
    _cast_shadow(ctx, 14, 125, 12)
    draw_horse(ctx, k2, hanim, ph, rider_unit="sword_shield", general=True)
    run = hanim in ("run", "attack")
    bob = (6 if run else 2) * abs(math.sin(TAU * ph))
    rp = pose(ranim, ph, "slash")
    hx, hy = _head(rp, True)
    ctx.save()
    ctx.translate(-4, -70 - bob)
    ctx.translate(hx, hy)
    if run:                                   # đầu gật theo nhịp phi
        ctx.rotate(math.radians(3.0 * math.sin(TAU * ph)))
    ctx.scale(1.6, 1.6)
    _side_patch(ctx, skin, k)
    _face(ctx, expr, vis, False, skin, zoom=1.25)
    ctx.restore()


def _bust(ctx, k, ph, expr, vis, beard):
    cloth = hex2rgb(k.get("mau_ao", "#0E6251"))
    armor = hex2rgb(k.get("mau_giap", "#455A64"))
    trim = hex2rgb(k.get("mau_vien", "#80CBC4"))
    flag = hex2rgb(k.get("mau_co", "#0B4F44"))
    skin = hex2rgb(k.get("mau_da", "#D9B38C"))
    skin_d = shade(skin, 0.8)
    armor_d = shade(armor, 0.62)
    armor_l = shade(armor, 1.15)
    s = math.sin(TAU * ph)

    ctx.translate(0, 1.2 * s)
    _soft_ellipse(ctx, 14, 100, 78, 9, 0.38)

    _poly(ctx, [(-58, -12), (58, -12), (66, 95), (-66, 95)], cloth)
    _poly(ctx, [(-40, -10), (40, -10), (44, 95), (-44, 95)], armor, lw=2)
    _poly(ctx, [(-40, -10), (-10, -10), (-12, 95), (-44, 95)], armor_l, outline=False)
    _poly(ctx, [(22, -10), (40, -10), (44, 95), (26, 95)], armor_d, outline=False)
    for y in range(10, 95, 14):
        _seg(ctx, (-42, y), (42, y + 2), 1.5, shade(armor, 0.7), outline=False)
    _poly(ctx, [(-16, -12), (0, 8), (16, -12)], cloth, lw=1.2)
    _poly(ctx, [(-9, -30), (9, -30), (10, -8), (-10, -8)], skin_d, lw=1.5)
    _poly(ctx, [(-9, -30), (0, -30), (0, -8), (-10, -8)], skin, outline=False)
    _poly(ctx, [(-10, -8), (10, -8), (6, -2), (-8, -2)], shade(skin, 0.6), outline=False)
    _seg(ctx, (-50, 36), (50, 38), 9, CHAR_RGB)
    _seg(ctx, (-50, 32), (50, 34), 1.5, shade(CHAR_RGB, 1.3), outline=False)
    _circle(ctx, -50, -10 - 1.5 * s, 14, armor_l, lw=1.8)     # vai nhấp nhô theo nhịp thở
    _circle(ctx, 50, -10 - 1.5 * s, 14, armor_d, lw=1.8)
    _seg(ctx, (-56, -14 - 1.5 * s), (-44, -6 - 1.5 * s), 1.2, trim, outline=False)
    _circle(ctx, 0, 30, 10, flag, lw=1.5)
    _circle(ctx, 0, 30, 6, trim, outline=False)

    ctx.save()
    ctx.translate(0, -30)
    ctx.rotate(math.radians(1.6 * math.sin(TAU * ph + 0.8)))   # đầu nghiêng nhẹ
    ctx.translate(0, -15)
    ctx.scale(2.5, 2.5)
    _circle(ctx, -9.3, 1.0, 2.3, skin, lw=0.8)       # tai
    _circle(ctx, 9.3, 1.0, 2.3, skin_d, lw=0.8)
    _shaded_disc(ctx, 0, 0, 9.5, skin, lw=0.8)
    _front_helmet(ctx, k)
    _face(ctx, expr, vis, True, skin, beard=beard, zoom=1.3)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", beard=None):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay mặt sang phải.
       view="bust": cận cảnh nửa người, gốc ở giữa ngực.
       expr: neutral | angry | determined | sad | shout | smile | fear
       mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)
       beard: None (mặc định có râu) | True | False."""
    expr = expr if expr in EXPR else "neutral"
    vis = mouth if mouth in MOUTH_SHAPE else "X"
    ph = float(ph) % 1.0
    beard = True if beard is None else bool(beard)
    k = dict(kit)
    k.setdefault("mu", "pointed_iron")
    k.setdefault("mau_da", "#D9B38C")
    ctx.save()
    if view == "bust":
        _bust(ctx, k, ph, expr, vis, beard)
    else:
        _full(ctx, k, anim, ph, expr, vis)
    ctx.restore()
