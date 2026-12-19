# -*- coding: utf-8 -*-
"""NV115 - Lý Hằng, Tướng quân Nguyên Mông (năm 1285).
Cutout cairo: giáp, kiếm và khiên gỗ theo kit K17, cưỡi ngựa trắng.
Nguồn sáng: phía trên bên trái. Chỉ dùng math và engine.rig.
Không đọc file, không mạng, không random toàn cục."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE,
                        draw_human, draw_horse, pose, _helmet)

META = {"id": "NV115", "ten": "Lý Hằng", "height": 1.0}

TAU = math.tau
CHAR_RGB = hex2rgb("#1A5276")
HAIR = (0.08, 0.06, 0.05)
MOUTH_DARK = (0.28, 0.08, 0.06)
TEETH = (0.96, 0.94, 0.86)
LIGHT_DIR = (-0.6, -0.8)               # hướng tới nguồn sáng (trái, trên)
SHADOW_OFF = 0.35                      # bóng lệch về phải theo nguồn sáng trái-trên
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
    "E": (1.8, 1.2),
    "I": (2.4, 0.7),
    "O": (1.3, 1.8),
    "U": (1.0, 1.1),
    "F": (2.2, 0.0),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _head(p, sit):
    """Vị trí đầu theo đúng công thức của engine.rig.draw_human."""
    hip = (0, -28) if sit else (0, -50 - p["bob"])
    sh = _pt(hip, 180 + p["lean"], 30)
    return _pt(sh, 180 + p["lean"], 12)


def _soft_ellipse(ctx, cx, cy, rx, ry, alpha, layers=4):
    """Bóng mềm: nhiều ellipse đồng tâm, mỗi lớp nhỏ dần và đậm dần ở tâm."""
    for i in range(layers):
        k = 1.0 - i / layers
        ctx.save()
        ctx.translate(cx, cy)
        ctx.scale(max(0.01, rx * k), max(0.01, ry * k))
        ctx.arc(0, 0, 1, 0, TAU)
        ctx.restore()
        ctx.set_source_rgba(0.0, 0.0, 0.0, alpha / layers)
        ctx.fill()


def _cast_shadow(ctx, cx, rx, ry):
    """Bóng đổ dưới chân: lệch phải theo nguồn sáng, mờ dần ra mép."""
    _soft_ellipse(ctx, cx + SHADOW_OFF * rx, 0, rx, ry, 0.30, layers=5)
    _soft_ellipse(ctx, cx, 0, rx * 0.5, ry * 0.5, 0.22, layers=3)


def _light_rim(ctx, pts, rgb_dark, a=0.35):
    """Phủ bóng tối nhẹ ở nửa phải-dưới của một đa giác, giữ cạnh sáng trái-trên.
    Dùng để áp ánh sáng cùng hướng với nguồn sáng lên thân ngựa và người cưỡi."""
    ctx.save()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.clip()
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    r = max(max(xs) - min(xs), max(ys) - min(ys))
    # bóng đậm dần về hướng ngược nguồn sáng (phải-dưới)
    ox = cx - LIGHT_DIR[0] * r * 0.5
    oy = cy - LIGHT_DIR[1] * r * 0.5
    grad = __import__("cairo").RadialGradient(cx + LIGHT_DIR[0] * r * 0.25, cy + LIGHT_DIR[1] * r * 0.25, r * 0.05,
                                              ox, oy, r * 0.9)
    grad.add_color_stop_rgba(0.0, 0, 0, 0, 0.0)
    grad.add_color_stop_rgba(0.6, rgb_dark[0], rgb_dark[1], rgb_dark[2], a * 0.4)
    grad.add_color_stop_rgba(1.0, rgb_dark[0], rgb_dark[1], rgb_dark[2], a)
    ctx.set_source(grad)
    ctx.paint()
    ctx.restore()


def _shaded_disc(ctx, x, y, r, rgb, lw=1.5):
    """Đĩa tròn đổ khối: phần tối bên phải-dưới, viền sáng nhỏ ở góc trái-trên."""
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
    """Khẩu hình trong hệ tọa độ đơn vị đầu (bán kính đầu = 9.5)."""
    sm = ex["smile"]
    ey = cy - sm * 0.7
    if vis == "X":                          # môi khép: môi trên, môi dưới, khóe miệng
        ctx.move_to(cx - 2.4, ey)
        ctx.curve_to(cx - 0.8, cy + sm * 1.5, cx + 0.8, cy + sm * 1.5, cx + 2.4, ey)
        ctx.set_line_cap(1)
        ctx.set_line_width(1.3 * zoom)
        _c(ctx, MOUTH_DARK)
        ctx.stroke()
        ctx.move_to(cx - 1.2, cy + sm * 1.1 + 1.1)
        ctx.line_to(cx + 1.2, cy + sm * 1.1 + 1.1)
        ctx.set_line_width(0.5 * zoom)
        _c(ctx, shade(MOUTH_DARK, 1.4))
        ctx.stroke()
        return
    if vis == "F":                          # răng trên chạm môi dưới
        _poly(ctx, [(cx - 2.2, cy - 0.8), (cx + 2.2, cy - 0.8), (cx + 2.2, cy + 0.6), (cx - 2.2, cy + 0.6)],
              TEETH, lw=0.5)
        _seg(ctx, (cx - 2.5, cy + 1.4), (cx + 2.5, cy + 1.4), 0.9, MOUTH_DARK, outline=False)
        return
    rx, ry = MOUTH_SHAPE[vis]
    rx = rx * zoom
    ry = max(0.45, ry * ex["open"]) * zoom
    ctx.save()
    ctx.translate(cx, cy - sm * 0.3)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, MOUTH_DARK)
    ctx.fill_preserve()
    ctx.set_line_width(0.6)
    _c(ctx, OUTLINE)
    ctx.stroke()
    if ry > 0.8 * zoom:                     # hàm trên có răng trắng
        ctx.save()
        ctx.translate(cx, cy - sm * 0.3 - ry * 0.45)
        ctx.scale(rx * 0.8, ry * 0.35)
        ctx.arc(0, 0, 1, 0, math.pi)
        ctx.restore()
        _c(ctx, TEETH)
        ctx.fill()


def _face(ctx, expr, vis, front, skin, beard=False, zoom=1.0):
    """Khuôn mặt trong hệ tọa độ đầu: gốc tâm đầu, đầu bán kính 9.5.
    zoom > 1 phóng đặc điểm (mắt, lông mày, miệng) để đọc được ở cỡ nhỏ."""
    ex = EXPR[expr]
    by, t = ex["brow"], ex["tilt"]
    skin_d = shade(skin, 0.82)
    bw = ex["bw"] * zoom
    er = ex["eye_r"] * zoom
    if front:
        eyes = [(-3.7, -2.0), (3.7, -2.0)]
        brows = [((-8.0, by - t * 0.5), (-2.3, by + t)), ((8.0, by - t * 0.5), (2.3, by + t))]
        mx, my = 0.0, 4.6
        _seg(ctx, (0.0, -1.0), (0.0, 2.0), 0.7, skin_d, outline=False)
        _seg(ctx, (-1.0, 2.4), (1.0, 2.4), 0.7, skin_d, outline=False)
    else:
        eyes = [(3.9, -2.0)]
        brows = [((1.2, by + t), (7.5, by - t * 0.5))]
        mx, my = 6.4, 4.2
        # mũi nghiêng: khối sáng ở cạnh trái, cạnh tối ở đáy
        _poly(ctx, [(8.6, -1.2), (10.6, 2.4), (8.4, 2.8)], skin, lw=0.6)
        _seg(ctx, (8.6, 2.6), (10.6, 2.4), 0.8, skin_d, outline=False)
        _circle(ctx, -1.2, 0.4, 2.2, skin_d, lw=0.6)

    for a, b in brows:
        _seg(ctx, a, b, 1.3 * bw, HAIR, outline=False)

    for x, y in eyes:
        _circle(ctx, x, y, er + 0.5, (0.95, 0.93, 0.88), outline=False)
        _circle(ctx, x + 0.3, y, er * 0.75, HAIR, outline=False)
        _circle(ctx, x + 0.9, y - 0.6, 0.45 * zoom, (1, 1, 1), outline=False)
        ctx.set_line_width(0.8 * zoom)
        ctx.arc(x, y, er + 0.5, math.pi * 1.05, math.pi * 1.95)
        _c(ctx, OUTLINE)
        ctx.stroke()
        if ex["lid"] > 0:
            d = 4.8 * ex["lid"]
            _poly(ctx, [(x - 2.6, y - 2.6), (x + 2.6, y - 2.6), (x + 2.6, y - 2.6 + d), (x - 2.6, y - 2.6 + d)],
                  skin, outline=False)
            _seg(ctx, (x - 2.7, y - 2.6 + d), (x + 2.7, y - 2.6 + d), 0.6, HAIR, outline=False)

    _mouth(ctx, mx, my, vis, ex, zoom)

    if beard:
        if front:
            _seg(ctx, (-2.4, my - 1.4), (2.4, my - 1.4), 0.9, HAIR, outline=False)
            _poly(ctx, [(-2.2, my + 2.4), (2.2, my + 2.4), (0.0, my + 5.6)], HAIR, outline=False)
        else:                               # râu cằm khi nhìn nghiêng
            _poly(ctx, [(my - 0.5 + 1.0, 2.6), (mx + 3.0, my - 0.2), (mx + 0.6, my + 5.4)], HAIR, outline=False)


def _full(ctx, k, anim, ph, expr, vis):
    skin = hex2rgb(k.get("mau_da", "#D9B38C"))
    k2 = dict(k)
    k2["khien"] = "none"
    if anim in ("die", "dead"):
        _cast_shadow(ctx, 14, 60, 8)
        draw_human(ctx, k2, "sword_shield", anim, ph, 1.0, cape=True, beard=True)
        p = pose(anim, ph, "slash")
        ctx.save()
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
        hx, hy = _head(p, False)
        ctx.translate(hx, hy)
        ctx.scale(2.5, 2.5)
        _face(ctx, expr, vis, False, skin, beard=True, zoom=1.7)
        ctx.restore()
        return

    hanim = anim if anim in ("walk", "run", "attack") else "idle"
    ranim = "attack" if hanim == "attack" else "idle"
    _cast_shadow(ctx, 14, 125, 12)
    draw_horse(ctx, k2, hanim, ph, rider_unit="sword_shield", general=True)
    # ánh sáng trái-trên áp lên ngựa trắng: phần thân phải-dưới tối hơn
    _light_rim(ctx, [(-150, -190), (150, -190), (150, 0), (-150, 0)], (0.45, 0.42, 0.40), a=0.18)
    bob = (6 if hanim in ("run", "attack") else 2) * abs(math.sin(TAU * ph))
    rp = pose(ranim, ph, "slash")
    hx, hy = _head(rp, True)
    ctx.save()
    ctx.translate(-4, -70 - bob)
    ctx.translate(hx, hy - 1)
    ctx.scale(2.5, 2.5)
    _face(ctx, expr, vis, False, skin, beard=True, zoom=1.7)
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

    ctx.translate(0, 1.2 * math.sin(TAU * ph))

    # bóng đổ mềm dưới thân, lệch phải theo nguồn sáng trái-trên
    _soft_ellipse(ctx, 14, 100, 78, 9, 0.35, layers=5)

    _poly(ctx, [(-58, -12), (58, -12), (66, 95), (-66, 95)], cloth)
    _poly(ctx, [(-40, -10), (40, -10), (44, 95), (-44, 95)], armor, lw=2)
    _poly(ctx, [(-40, -10), (-10, -10), (-12, 95), (-44, 95)], armor_l, outline=False)
    _poly(ctx, [(22, -10), (40, -10), (44, 95), (26, 95)], armor_d, outline=False)
    for y in range(10, 95, 14):
        _seg(ctx, (-42, y), (42, y + 2), 1.5, shade(armor, 0.7), outline=False)
    _poly(ctx, [(-16, -12), (0, 8), (16, -12)], cloth, lw=1.2)
    # cổ: nửa sáng bên trái, nửa tối bên phải, bóng hắt từ đầu xuống
    _poly(ctx, [(-9, -30), (9, -30), (10, -8), (-10, -8)], skin_d, lw=1.5)
    _poly(ctx, [(-9, -30), (0, -30), (0, -8), (-10, -8)], skin, outline=False)
    _poly(ctx, [(-10, -8), (10, -8), (6, -2), (-8, -2)], shade(skin, 0.6), outline=False)
    _seg(ctx, (-50, 36), (50, 38), 9, CHAR_RGB)
    _seg(ctx, (-50, 32), (50, 34), 1.5, shade(CHAR_RGB, 1.3), outline=False)
    _circle(ctx, -50, -10, 14, armor_l, lw=1.8)
    _circle(ctx, 50, -10, 14, armor_d, lw=1.8)
    _seg(ctx, (-56, -14), (-44, -6), 1.2, trim, outline=False)
    _circle(ctx, 0, 30, 10, flag, lw=1.5)
    _circle(ctx, 0, 30, 6, trim, outline=False)

    ctx.save()
    ctx.translate(0, -45)
    ctx.scale(2.5, 2.5)
    _shaded_disc(ctx, 0, 0, 9.5, skin, lw=0.8)
    _helmet(ctx, k.get("mu", "pointed_iron"), 0, 0, k)
    _face(ctx, expr, vis, True, skin, beard=beard, zoom=1.15)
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
