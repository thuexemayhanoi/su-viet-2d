# -*- coding: utf-8 -*-
"""NV173 - Đô đốc Bảo (Tây Sơn, Tết Kỷ Dậu 1789).
Vẽ cắt giấy 2D bằng cairo. Giáp đỏ, khăn than, cầm giáo, cưỡi voi.
Nguồn sáng chính ở phía trên-trái (buổi sáng sớm); mặt tối đổ về phía phải, bóng dưới chân lệch phải."""
import math
from engine.rig import (draw_human, pose, _seg, _poly, _circle, _pt, _helmet,
                        hex2rgb, shade, OUTLINE)

META = {"id": "NV173", "ten": "Đô đốc Bảo", "height": 1.0}

TAU = math.tau
ARMOR_HEX = "#A93226"
CLOTH_HEX = "#2E2A33"
INK = (0.12, 0.07, 0.05)
WOOD = (0.42, 0.28, 0.16)
IRON = (0.75, 0.75, 0.78)
BEARD_C = (0.30, 0.25, 0.22)
SHADOW = (0.10, 0.04, 0.03)
WHITE = (0.97, 0.95, 0.90)
LIGHT = (1.0, 0.92, 0.75)

# expr -> (tilt lông mày, nâng lông mày, độ mở mắt, độ cong miệng, độ nhíu mí)
EXPRS = {
    "neutral":    (0.0, 0.0, 1.0, 0.0, 0.0),
    "angry":      (1.4, -0.3, 0.55, -1.0, 0.6),
    "determined": (0.8, -0.4, 0.8, -0.3, 0.3),
    "sad":        (-1.2, 0.9, 0.75, -1.2, -0.3),
    "shout":      (0.5, -0.6, 1.35, 0.0, 0.0),
    "smile":      (-0.2, 0.2, 0.45, 1.0, 0.0),
    "fear":       (-1.0, 1.6, 1.6, 0.0, -0.2),
}

# khẩu hình tiếng Việt -> (rx, ry) lỗ miệng theo r
VISEME = {"A": (0.40, 0.46), "E": (0.52, 0.24), "I": (0.52, 0.12),
          "O": (0.28, 0.36), "U": (0.20, 0.20), "F": (0.36, 0.14)}


def _rgba(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _kit(kit):
    k = dict(kit)
    k["mau_giap"] = ARMOR_HEX
    k["mau_ao"] = CLOTH_HEX
    k.setdefault("mu", "headwrap")
    return k


def _ell(ctx, x, y, rx, ry, rgb, a=1.0, outline=False):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 1e-3), max(ry, 1e-3))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _rgba(ctx, rgb, a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(0.35)
        _rgba(ctx, INK)
        ctx.stroke()
    else:
        ctx.fill()


def _quad(ctx, p0, c, p1, rgb, lw):
    c1 = (p0[0] + 2 / 3 * (c[0] - p0[0]), p0[1] + 2 / 3 * (c[1] - p0[1]))
    c2 = (p1[0] + 2 / 3 * (c[0] - p1[0]), p1[1] + 2 / 3 * (c[1] - p1[1]))
    ctx.move_to(*p0)
    ctx.curve_to(c1[0], c1[1], c2[0], c2[1], p1[0], p1[1])
    ctx.set_line_width(lw)
    ctx.set_line_cap(1)
    _rgba(ctx, rgb)
    ctx.stroke()


def _eye(ctx, ex, ey, r, op, lid, gaze):
    """Mắt lớn hơn cho dễ đọc; con ngươi liếc theo gaze (-1..1)."""
    if op < 0.12:
        _quad(ctx, (ex - 0.2 * r, ey), (ex, ey + 0.1 * r), (ex + 0.2 * r, ey), INK, 1.6)
        return
    _ell(ctx, ex, ey, 0.24 * r, max(0.09 * r, 0.17 * r * op), WHITE, outline=True)
    px = ex + (0.04 + 0.05 * gaze) * r
    _circle(ctx, px, ey + 0.01 * r, 0.11 * r, INK, outline=False)
    _circle(ctx, px - 0.03 * r, ey - 0.03 * r, 0.035 * r, (1, 1, 0.95), outline=False)
    if lid > 0.0:  # mí trên sụp xuống
        top = ey - 0.17 * r * op
        _poly(ctx, [(ex - 0.26 * r, top - 0.03 * r), (ex + 0.26 * r, top - 0.03 * r),
                    (ex + 0.26 * r, top + 0.10 * r * lid), (ex - 0.26 * r, top + 0.10 * r * lid + 0.06 * r)],
              shade(INK, 1.0), outline=False)


def _mouth(ctx, cx, cy, r, expr, mouth):
    mx, my = cx + 0.46 * r, cy + 0.56 * r
    dark = (0.24, 0.06, 0.05)
    tongue = (0.70, 0.30, 0.26)
    if mouth in VISEME:
        rx, ry = VISEME[mouth]
        if mouth == "F":  # răng trên chạm môi dưới
            _poly(ctx, [(mx - 0.26 * r, my - 0.06 * r), (mx + 0.26 * r, my - 0.06 * r),
                        (mx + 0.22 * r, my + 0.04 * r), (mx - 0.22 * r, my + 0.04 * r)], WHITE, lw=0.8)
            _ell(ctx, mx, my + 0.10 * r, rx * r, ry * r, INK, outline=False)
            _ell(ctx, mx, my + 0.12 * r, (rx - 0.08) * r, (ry - 0.06) * r, dark)
        elif mouth == "U":  # môi tròn chu ra
            _ell(ctx, mx, my, (rx + 0.07) * r, (ry + 0.07) * r, INK)
            _ell(ctx, mx, my, rx * r, ry * r, dark)
        else:
            _ell(ctx, mx, my, rx * r, ry * r, INK)
            _ell(ctx, mx, my, (rx - 0.07) * r, (ry - 0.07) * r, dark)
            if mouth in ("A", "O"):
                _ell(ctx, mx + 0.02 * r, my + ry * r * 0.45, rx * 0.55 * r, ry * 0.3 * r, tongue)
        return
    c = EXPRS.get(expr, EXPRS["neutral"])[3]
    if expr == "shout":
        _ell(ctx, mx, my, 0.34 * r, 0.38 * r, INK)
        _ell(ctx, mx, my + 0.02 * r, 0.26 * r, 0.30 * r, dark)
        _ell(ctx, mx, my + 0.16 * r, 0.16 * r, 0.12 * r, tongue)
        return
    if expr == "fear":
        _ell(ctx, mx, my, 0.20 * r, 0.18 * r, INK)
        _ell(ctx, mx, my, 0.12 * r, 0.11 * r, dark)
        return
    p0 = (mx - 0.36 * r, my - c * 0.14 * r)
    p1 = (mx + 0.36 * r, my - c * 0.14 * r)
    _quad(ctx, p0, (mx, my + c * 0.36 * r), p1, INK, 2.0)


def _face(ctx, cx, cy, r, expr, mouth, skin, shut=False, beard=True):
    tilt, lift, op, mc, lid = EXPRS.get(expr, EXPRS["neutral"])
    if shut:
        op = 0.0
    # râu cằm và ria nằm gọn trong đường viền mặt
    if beard:
        _poly(ctx, [(cx + 0.18 * r, cy + 0.52 * r), (cx + 0.62 * r, cy + 0.50 * r),
                    (cx + 0.52 * r, cy + 0.84 * r), (cx + 0.22 * r, cy + 0.90 * r)], BEARD_C, lw=0.8)
        _poly(ctx, [(cx + 0.30 * r, cy + 0.38 * r), (cx + 0.72 * r, cy + 0.36 * r),
                    (cx + 0.66 * r, cy + 0.48 * r), (cx + 0.36 * r, cy + 0.50 * r)], BEARD_C, lw=0.8)
    gaze = {"angry": -0.4, "determined": 0.4, "fear": -0.6, "sad": -0.3}.get(expr, 0.0)
    for ex in (cx + 0.14 * r, cx + 0.62 * r):
        ey = cy - 0.06 * r
        by = cy - (0.38 + 0.10 * lift) * r
        # lông mày dày, tỉ lệ theo r để đọc ở cỡ nhỏ
        _seg(ctx, (ex - 0.30 * r, by - 0.16 * tilt * r), (ex + 0.28 * r, by + 0.26 * tilt * r),
             0.36 * r, INK, outline=False)
        if expr == "smile":
            _quad(ctx, (ex - 0.20 * r, ey + 0.04 * r), (ex, ey - 0.18 * r), (ex + 0.20 * r, ey + 0.04 * r),
                  INK, 1.6)
        else:
            _eye(ctx, ex, ey, r, op, lid, gaze)
    # nếp nhăn theo biểu cảm
    if expr in ("angry", "determined"):
        _seg(ctx, (cx + 0.36 * r, cy - 0.58 * r), (cx + 0.46 * r, cy - 0.46 * r), 0.8, INK, outline=False)
    if expr == "smile":
        _seg(ctx, (cx + 0.78 * r, cy + 0.12 * r), (cx + 0.80 * r, cy + 0.32 * r), 0.9, INK, outline=False)
    if expr == "sad":
        _seg(ctx, (cx + 0.02 * r, cy - 0.44 * r), (cx + 0.10 * r, cy - 0.30 * r), 0.8, INK, outline=False)
    # mũi: sống sáng (nguồn trái), cánh mũi tối (bên phải)
    _seg(ctx, (cx + 0.34 * r, cy + 0.0 * r), (cx + 0.44 * r, cy + 0.28 * r), 1.2,
         shade(skin, 0.72), outline=False)
    _seg(ctx, (cx + 0.30 * r, cy + 0.02 * r), (cx + 0.34 * r, cy + 0.22 * r), 0.9,
         mix_light(skin), outline=False)
    _ell(ctx, cx + 0.42 * r, cy + 0.30 * r, 0.10 * r, 0.06 * r, shade(skin, 0.6), a=0.85)
    _mouth(ctx, cx, cy, r, expr, mouth)


def mix_light(rgb):
    return (min(1, rgb[0] + 0.18), min(1, rgb[1] + 0.16), min(1, rgb[2] + 0.12))


def _light(ctx, hx, hy, r):
    """Khối sáng-tối: mặt tối bên phải, điểm sáng mềm trên-trái (không dùng nét mảnh)."""
    ctx.new_path()
    ctx.arc(hx, hy, r, -math.pi / 2, math.pi / 2)
    ctx.arc_negative(hx + 0.35 * r, hy, r * 0.95, math.pi / 2, -math.pi / 2)
    ctx.close_path()
    _rgba(ctx, SHADOW, 0.34)
    ctx.fill()
    _ell(ctx, hx - 0.38 * r, hy - 0.42 * r, 0.30 * r, 0.20 * r, LIGHT, a=0.30)


def _head(anim, ph):
    p = pose(anim, ph, "thrust")
    hip = (0, -50 - p["bob"]) if not p["sit"] else (0, -28)
    sh = _pt(hip, 180 + p["lean"], 30)
    head = _pt(sh, 180 + p["lean"], 12)
    return head, p["rot"]


def _draw_full(ctx, kit, anim, ph, expr, mouth):
    k2 = _kit(kit)
    skin = hex2rgb(k2.get("mau_da", "#B07A4F"))
    ctx.new_path()
    ctx.save()
    ctx.translate(14, 0)
    ctx.scale(1.0, 0.12)
    ctx.arc(0, 0, 92 if anim in ("dead", "die") else 48, 0, TAU)
    ctx.restore()
    _rgba(ctx, SHADOW, 0.42)
    ctx.fill()
    ctx.new_path()
    ctx.save()
    ctx.translate(4, 0)
    ctx.scale(1.0, 0.05)
    ctx.arc(0, 0, 22, 0, TAU)
    ctx.restore()
    _rgba(ctx, SHADOW, 0.55)
    ctx.fill()
    draw_human(ctx, k2, "spear", anim, ph, 1.0, cape=True)
    (hx, hy), rot = _head(anim, ph)
    ctx.save()
    if rot:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(rot))
    _circle(ctx, hx, hy + 1.0, 9.5, skin, outline=False)
    _face(ctx, hx, hy + 1.0, 9.5, expr, mouth, skin, shut=(anim == "dead"))
    _light(ctx, hx, hy + 1.0, 9.5)
    ctx.restore()


def _draw_bust(ctx, kit, expr, mouth):
    k = _kit(kit)
    cloth = hex2rgb(k.get("mau_ao", CLOTH_HEX))
    armor = hex2rgb(ARMOR_HEX)
    trim = hex2rgb(k.get("mau_vien", "#FFEB3B"))
    skin = hex2rgb(k.get("mau_da", "#B07A4F"))
    ctx.save()
    ctx.scale(2.4, 2.4)
    _ell(ctx, 8, 32, 34, 5.5, SHADOW, a=0.45)
    _seg(ctx, (30, 34), (36, -66), 2.0, WOOD)
    _poly(ctx, [(35, -82), (30, -66), (40, -66)], IRON, lw=1.0)
    _seg(ctx, (36, -66), (36, -60), 1.8, trim, outline=False)
    # vai tròn và cánh tay rủ (che mép thân)
    _ell(ctx, -24, 4, 9, 8, cloth)
    _ell(ctx, 24, 4, 9, 8, shade(cloth, 0.7))
    _seg(ctx, (-24, 6), (-26, 26), 9, cloth)
    _seg(ctx, (24, 6), (25, 26), 9, shade(cloth, 0.7))
    _circle(ctx, -26, 28, 4, skin, lw=1.0)
    _circle(ctx, 25, 28, 4, shade(skin, 0.8), lw=1.0)
    # áo chẽn và giáp đỏ
    _poly(ctx, [(-22, 4), (-18, -4), (18, -4), (22, 4), (24, 30), (-24, 30)], cloth)
    _poly(ctx, [(-15, -4), (15, -4), (18, 30), (-18, 30)], armor, lw=1.6)
    for i, y in enumerate((2, 9, 16, 23)):
        w = 15 - i * 0.2
        _seg(ctx, (-w, y), (w + 3, y + 1.0), 0.9, trim, outline=False)
        _seg(ctx, (-w, y + 2.8), (w + 3, y + 3.8), 1.2, shade(armor, 0.6), outline=False)
    _poly(ctx, [(-14, -2), (-11, -2), (-13, 28), (-16, 28)], shade(armor, 1.35), outline=False)
    _poly(ctx, [(8, -4), (15, -4), (18, 30), (10, 30)], SHADOW, outline=False)
    _poly(ctx, [(-5, -12), (5, -12), (5, -3), (-5, -3)], shade(skin, 0.9), lw=1.2)
    hx, hy = 0.0, -20.0
    _circle(ctx, hx, hy, 9.5, skin)
    _helmet(ctx, "headwrap", hx, hy, k)
    _face(ctx, hx, hy + 0.5, 9.5, expr, mouth, skin)
    _light(ctx, hx, hy + 0.5, 9.5)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc chạm đất, mặt quay sang phải, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc giữa ngực.
    expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X (m, b, p) | A | E | I | O | U | F (ph, v)."""
    if expr not in EXPRS:
        expr = "neutral"
    if mouth not in ("X",) + tuple(VISEME):
        mouth = "X"
    ctx.save()
    try:
        if view == "bust":
            _draw_bust(ctx, kit, expr, mouth)
        else:
            _draw_full(ctx, kit, anim, ph % 1.0, expr, mouth)
    finally:
        ctx.restore()
