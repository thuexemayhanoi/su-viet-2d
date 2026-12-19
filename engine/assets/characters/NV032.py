# -*- coding: utf-8 -*-
"""NV032 - Tiêu Tư, Thứ sử Giao Châu (Nhà Lương, 542–544).
Quan béo, nhút nhát. Mũ cánh chuồn, áo quan phục K29, thắt lưng màu #2E4053.
Vẽ cutout bằng cairo. view="full": gốc = điểm chạm đất; view="bust": gốc = giữa ngực.
Ánh sáng: nguồn chính từ phía trên-trái; mặt phải/dưới đổ bóng; bóng dưới chân lệch về phải."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV032", "ten": "Tiêu Tư", "height": 0.96}

TAU = math.tau
CHAR_RGB = hex2rgb("#2E4053")
HAT_RGB = (0.10, 0.10, 0.12)
BROW_RGB = (0.14, 0.10, 0.08)
LIP_RGB = (0.35, 0.12, 0.10)
DARK_EYE = (0.08, 0.05, 0.04)
WHITE = (0.97, 0.96, 0.92)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(cx, cy, rx, ry, n=22):
    return [(cx + rx * math.cos(TAU * i / n), cy + ry * math.sin(TAU * i / n)) for i in range(n)]


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _lit(ctx, pts, base, dark, ox=-6, oy=-5):
    """Cel shading: phần sáng (base) trên-trái, phần tối (dark) dưới-phải, có một dải giữa, viền nâu sẫm."""
    _path(ctx, pts)
    _c(ctx, dark)
    ctx.fill()
    ctx.save()
    _path(ctx, pts)
    ctx.clip()
    mid = mix(base, dark, 0.45)
    _poly(ctx, [(x + ox * 0.6, y + oy * 0.6) for x, y in pts], mid, outline=False)
    _poly(ctx, [(x + ox, y + oy) for x, y in pts], base, outline=False)
    ctx.restore()
    _path(ctx, pts)
    ctx.set_line_width(2)
    _c(ctx, OUTLINE)
    ctx.stroke()


def _brow(ctx, x, y, kind):
    """Lông mày dày; đầu trong (sát mũi) ở bên phải."""
    ends = {
        "angry": ((-3.5, -7.5), (7, -2.5)),
        "determined": ((-3.5, -6.0), (7, -6.0)),
        "sad": ((-3.5, -3.0), (7, -9.0)),
        "fear": ((-3.5, -9.5), (7, -12.0)),
        "shout": ((-3.5, -10.0), (7, -10.0)),
        "smile": ((-3.5, -7.0), (7, -9.0)),
    }.get(kind, ((-3.5, -6.5), (7, -7.0)))
    a, b = ends
    _seg(ctx, (x + a[0], y + a[1]), (x + b[0], y + b[1]), 2.8, BROW_RGB, outline=False)


def _eyes(ctx, expr):
    """Mắt đen có lòng trắng và điểm sáng, đủ đọc ở cỡ nhỏ."""
    for ex, ey, sc in ((4.2, -1.2, 1.3), (-2.0, -1.4, 1.1)):
        if expr == "smile":
            _seg(ctx, (ex - 2.4, ey + 0.6), (ex + 2.4, ey - 0.9), 2.0, DARK_EYE, outline=False)
            continue
        ry = 2.4 * sc if expr == "fear" else 2.0 * sc
        _circle(ctx, ex, ey, 2.6 * sc, WHITE, outline=False) if expr == "fear" else None
        _circle(ctx, ex, ey + (0.5 if expr == "sad" else 0), ry * 0.85, DARK_EYE, outline=False)
        _circle(ctx, ex + 0.5, ey - 0.6, 0.6, WHITE, outline=False)
        if expr in ("angry", "determined"):
            _seg(ctx, (ex - 2.8, ey - 3.0), (ex + 2.6, ey - 1.4), 1.4, (0.20, 0.14, 0.10), outline=False)
        elif expr == "sad":
            _seg(ctx, (ex - 2.4, ey - 2.4), (ex + 1.6, ey - 0.8), 1.2, (0.20, 0.14, 0.10), outline=False)


_SHAPES = {          # viseme -> (nửa rộng, nửa cao khẩu hình)
    "X": (2.8, 0.0), "A": (3.6, 4.6), "E": (4.6, 2.8), "I": (4.8, 1.4),
    "O": (2.8, 4.2), "U": (2.2, 2.4), "F": (3.8, 1.8),
}
_CURVE = {"smile": 1.8, "angry": -1.4, "sad": -1.8, "fear": -0.4, "determined": -0.4}


def _mouth(ctx, x, y, vis, expr):
    w, h = _SHAPES.get(vis, _SHAPES["X"])
    cur = _CURVE.get(expr, 0.0)
    if expr == "shout":
        w, h = max(w, 3.8), max(h, 5.4)
    elif expr == "fear" and vis == "X":
        w, h = 2.6, 1.6
    if h < 0.5:  # môi khép: m, b, p
        ctx.move_to(x - w, y)
        ctx.curve_to(x - w / 3, y + cur * 1.2, x + w / 3, y + cur * 1.2, x + w, y)
        ctx.set_line_width(1.8)
        _c(ctx, LIP_RGB)
        ctx.stroke()
        return
    cy = y + cur * 0.4
    ctx.save()
    ctx.translate(x, cy)
    ctx.scale(w, h)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, (0.28, 0.08, 0.08))
    ctx.fill_preserve()
    ctx.set_line_width(1.1)
    _c(ctx, OUTLINE)
    ctx.stroke()
    if vis == "F":  # răng trên chạm môi dưới: ph, v
        _poly(ctx, [(x - w * 0.8, cy - h * 0.9), (x + w * 0.8, cy - h * 0.9),
                    (x + w * 0.8, cy - h * 0.1), (x - w * 0.8, cy - h * 0.1)],
              WHITE, lw=0.6)


def _head(ctx, kit, expr, vis):
    """Đầu cục bộ: tâm (0,0), bán kính 11.5. Mặt quay sang phải."""
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    # cánh chuồn phía sau
    _poly(ctx, [(-6, -9), (-20, -14), (-22, -9), (-8, -5)], HAT_RGB)
    _seg(ctx, (-21, -13), (-8, -7), 1.2, trim, outline=False)
    # tai, cằm đôi
    _circle(ctx, -9.5, 1.5, 3, shade(skin, 0.9))
    _circle(ctx, 3, 9.5, 4.2, shade(skin, 0.9), lw=1.2)
    # mặt tròn, cel shading từ trái trên
    _lit(ctx, _ell(0, 0, 11.5, 11.5), skin, shade(skin, 0.66), ox=-3, oy=-3)
    _circle(ctx, -4.0, 4.5, 3.0, mix(skin, (0.95, 0.5, 0.45), 0.4), outline=False)  # má trái hồng
    # mũ cánh chuồn
    _poly(ctx, [(-9, -5), (9, -5), (7.5, -13), (-7.5, -13)], HAT_RGB, lw=1.6)
    _seg(ctx, (-8, -6.5), (8, -6.5), 1.2, trim, outline=False)
    _poly(ctx, [(4, -9), (19, -15), (21, -11), (8, -5)], HAT_RGB, lw=1.4)
    _seg(ctx, (4, -9), (19, -15), 1.2, trim, outline=False)
    # lông mày, mắt, mũi
    _brow(ctx, 0, 0, expr)
    _eyes(ctx, expr)
    _seg(ctx, (6.5, 0), (8.6, 4.0), 1.6, shade(skin, 0.6), outline=False)   # sống mũi
    # râu dê: khối tam giác có viền dưới cằm
    _poly(ctx, [(3.2, 8.6), (7.4, 8.2), (5.6, 15.2)], (0.12, 0.09, 0.08), lw=1.0)
    _mouth(ctx, 3.4, 6.4, vis, expr)


def _shadow(ctx):
    ctx.save()
    ctx.translate(10, 0)
    ctx.scale(1, 0.16)
    ctx.arc(0, 0, 58, 0, TAU)
    ctx.restore()
    _c(ctx, (0.05, 0.03, 0.02), 0.38)
    ctx.fill()


def _draw_full(ctx, kit, anim, ph, expr, vis):
    cloth = hex2rgb(kit.get("mau_ao", "#4E342E"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    cloth_dark = shade(cloth, 0.58)
    arm_col = mix(cloth, (1, 0.95, 0.85), 0.16)
    attack = "wave" if anim == "attack" else "idle"
    p = pose(anim, ph, attack)
    _shadow(ctx)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 40)
    head = _pt(sh, 180 + lean, 21)
    hx, hy = hip

    def leg(lg, col):
        k = _pt(hip, lg[0], 22)
        f = _pt(k, lg[0] - lg[1], 22)
        _seg(ctx, hip, k, 13, col)
        _seg(ctx, k, f, 11, col)
        _poly(ctx, [(f[0] - 6, f[1] - 4), (f[0] + 12, f[1] - 4), (f[0] + 12, f[1] + 3), (f[0] - 6, f[1] + 3)],
              (0.10, 0.07, 0.05), lw=1.2)

    def arm(a, col):
        e = _pt(sh, a[0], 16)
        h = _pt(e, a[0] + a[1], 14)
        _seg(ctx, sh, e, 18, col)            # tay áo rộng
        _seg(ctx, e, h, 14, col)
        _circle(ctx, h[0], h[1], 4.0, skin, lw=1)
        return h

    leg(p["legB"], shade(cloth, 0.5))
    arm(p["armB"], shade(arm_col, 0.8))
    robe = [(sh[0] - 17, sh[1]), (sh[0] + 17, sh[1]), (sh[0] + 27, sh[1] + 30),
            (hx + 33, hy + 40), (hx - 33, hy + 40), (sh[0] - 27, sh[1] + 30)]
    _lit(ctx, robe, cloth, cloth_dark)
    _lit(ctx, _ell(hx + 2, hy - 8, 22, 19), cloth, cloth_dark, ox=-5, oy=-4)
    # nếp gấp quan phục
    _seg(ctx, (hx - 14, hy + 10), (hx - 20, hy + 36), 2, cloth_dark, outline=False)
    _seg(ctx, (hx + 14, hy + 10), (hx + 20, hy + 36), 2, cloth_dark, outline=False)
    _seg(ctx, (sh[0] - 12, sh[1] + 1), (sh[0] + 4, sh[1] + 18), 3, hex2rgb(kit.get("mau_vien", "#FFC107")), outline=False)
    _seg(ctx, (sh[0] + 12, sh[1] + 1), (sh[0] + 4, sh[1] + 18), 3, hex2rgb(kit.get("mau_vien", "#FFC107")), outline=False)
    _poly(ctx, [(hx - 25, hy - 14), (hx + 25, hy - 14), (hx + 26, hy - 6), (hx - 26, hy - 6)], CHAR_RGB, lw=1.5)
    _seg(ctx, (hx + 8, hy - 6), (hx + 16, hy + 6), 3, CHAR_RGB)
    leg(p["legF"], cloth)
    arm(p["armF"], arm_col)
    _seg(ctx, sh, head, 9, skin)
    ctx.save()
    ctx.translate(head[0], head[1])
    ctx.scale(1.2, 1.2)
    _head(ctx, kit, expr, vis)
    ctx.restore()
    ctx.restore()


def _draw_bust(ctx, kit, expr, vis):
    cloth = hex2rgb(kit.get("mau_ao", "#4E342E"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    cloth_dark = shade(cloth, 0.58)
    # cổ, có bóng cằm đổ xuống
    _poly(ctx, [(-8, -36), (8, -36), (9, -4), (-9, -4)], shade(skin, 0.9), lw=1.5)
    _poly(ctx, [(-8, -36), (8, -36), (8, -30), (-8, -30)], shade(skin, 0.7), outline=False)
    # thân áo: vai hẹp, gấu rộng dần
    body = [(-34, -8), (34, -8), (46, 14), (52, 60), (-52, 60), (-46, 14)]
    _lit(ctx, body, cloth, cloth_dark, ox=-6, oy=-4)
    # nếp gấp ngực
    _seg(ctx, (-22, 20), (-26, 50), 2.2, cloth_dark, outline=False)
    _seg(ctx, (22, 20), (26, 50), 2.2, cloth_dark, outline=False)
    # tay áo rủ hai bên
    _lit(ctx, [(-50, 2), (-32, -6), (-36, 52), (-56, 48)], mix(cloth, (1, 0.95, 0.85), 0.16), cloth_dark, ox=-3, oy=-3)
    _lit(ctx, [(50, 2), (32, -6), (36, 52), (56, 48)], shade(cloth, 0.9), cloth_dark, ox=-3, oy=-3)
    _circle(ctx, -46, 52, 6, skin, lw=1.5)
    _circle(ctx, 46, 52, 6, shade(skin, 0.8), lw=1.5)
    # cổ áo chữ V và viền
    _seg(ctx, (-18, -8), (0, 14), 4, trim, outline=False)
    _seg(ctx, (18, -8), (0, 14), 4, trim, outline=False)
    _poly(ctx, [(-50, 34), (50, 34), (51, 42), (-51, 42)], CHAR_RGB, lw=1.5)
    # đầu cận cảnh
    ctx.save()
    ctx.translate(0, -52)
    ctx.scale(2.2, 2.2)
    _head(ctx, kit, expr, vis)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
    anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao ~50 đơn vị.
    expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    if expr not in ("neutral", "angry", "determined", "sad", "shout", "smile", "fear"):
        expr = "neutral"
    if mouth not in _SHAPES:
        mouth = "X"
    ctx.save()
    if view == "bust":
        _draw_bust(ctx, kit, expr, mouth)
    else:
        _draw_full(ctx, kit, anim, ph % 1.0, expr, mouth)
    ctx.restore()
