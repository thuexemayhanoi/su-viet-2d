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
PUPIL_LIGHT = (1.0, 1.0, 0.95)

# expr -> (tilt lông mày, nâng lông mày, độ mở mắt, độ cong miệng, độ nhíu mí)
EXPRS = {
    "neutral":    (0.0, 0.0, 1.0, 0.0, 0.0),
    "angry":      (1.6, -0.5, 0.70, -1.2, 0.8),
    "determined": (1.0, -0.2, 0.85, -0.4, 0.4),
    "sad":        (-1.4, 0.9, 0.80, -1.4, -0.3),
    "shout":      (0.6, -0.8, 1.35, 0.0, 0.0),
    "smile":      (-0.2, 0.2, 0.55, 1.0, 0.0),
    "fear":       (-1.2, 1.6, 1.6, 0.0, -0.2),
}

# khẩu hình tiếng Việt -> (rx, ry) lỗ miệng theo r
VISEME = {"A": (0.36, 0.44), "E": (0.46, 0.22), "I": (0.46, 0.11),
          "O": (0.26, 0.34), "U": (0.18, 0.18), "F": (0.34, 0.13)}


def _rgba(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _mix(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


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
    """Mắt to, lòng trắng rõ; con ngươi liếc theo gaze (-1..1) về phía nguồn sáng khi gaze<0."""
    if op < 0.12:
        _quad(ctx, (ex - 0.22 * r, ey), (ex, ey + 0.12 * r), (ex + 0.22 * r, ey), INK, 1.8)
        return
    ew, eh = 0.30 * r, max(0.13 * r, 0.24 * r * op)
    _ell(ctx, ex, ey, ew, eh, WHITE, outline=True)
    px = ex + 0.06 * r * gaze
    pr = 0.15 * r
    _circle(ctx, px, ey + 0.02 * r, pr, INK, outline=False)
    _circle(ctx, px - 0.05 * r, ey - 0.05 * r, 0.05 * r, PUPIL_LIGHT, outline=False)
    if lid > 0.0:  # mí trên sụp xuống: một dải da che phần trên mắt
        top = ey - eh
        _poly(ctx, [(ex - ew - 0.02 * r, top - 0.04 * r), (ex + ew + 0.02 * r, top - 0.04 * r),
                    (ex + ew, top + 0.16 * r * lid), (ex - ew, top + 0.16 * r * lid)],
              shade(INK, 1.4), outline=False)


def _mouth(ctx, cx, cy, r, expr, mouth):
    """Miệng đặt giữa mặt, hơi lệch phải theo góc nhìn."""
    mx, my = cx + 0.34 * r, cy + 0.60 * r
    dark = (0.24, 0.06, 0.05)
    tongue = (0.70, 0.30, 0.26)
    if mouth in VISEME:
        rx, ry = VISEME[mouth]
        if mouth == "F":  # răng trên chạm môi dưới
            _poly(ctx, [(mx - 0.22 * r, my - 0.04 * r), (mx + 0.22 * r, my - 0.04 * r),
                        (mx + 0.18 * r, my + 0.06 * r), (mx - 0.18 * r, my + 0.06 * r)], WHITE, lw=0.8)
            _ell(ctx, mx, my + 0.10 * r, rx * r, ry * r, INK)
            _ell(ctx, mx, my + 0.12 * r, (rx - 0.07) * r, (ry - 0.05) * r, dark)
        elif mouth == "U":  # môi tròn chu ra
            _ell(ctx, mx, my, (rx + 0.08) * r, (ry + 0.08) * r, INK)
            _ell(ctx, mx, my, rx * r, ry * r, dark)
        else:
            _ell(ctx, mx, my, rx * r, ry * r, INK)
            _ell(ctx, mx, my, (rx - 0.07) * r, (ry - 0.07) * r, dark)
            if mouth in ("A", "O"):
                _ell(ctx, mx + 0.02 * r, my + ry * r * 0.45, rx * 0.5 * r, ry * 0.28 * r, tongue)
        return
    c = EXPRS.get(expr, EXPRS["neutral"])[3]
    if expr == "shout":
        _ell(ctx, mx, my, 0.30 * r, 0.34 * r, INK)
        _ell(ctx, mx, my + 0.02 * r, 0.22 * r, 0.26 * r, dark)
        _ell(ctx, mx, my + 0.14 * r, 0.14 * r, 0.10 * r, tongue)
        return
    if expr == "fear":
        _ell(ctx, mx, my, 0.18 * r, 0.16 * r, INK)
        _ell(ctx, mx, my, 0.11 * r, 0.10 * r, dark)
        return
    p0 = (mx - 0.30 * r, my - c * 0.12 * r)
    p1 = (mx + 0.30 * r, my - c * 0.12 * r)
    _quad(ctx, p0, (mx, my + c * 0.34 * r), p1, INK, 2.2)


def _face(ctx, cx, cy, r, expr, mouth, skin, shut=False, beard=True):
    tilt, lift, op, mc, lid = EXPRS.get(expr, EXPRS["neutral"])
    if shut:
        op = 0.0
    # râu: chòm cằm tách khỏi má bằng viền sáng; ria dưới mũi
    if beard:
        _poly(ctx, [(cx + 0.16 * r, cy + 0.62 * r), (cx + 0.58 * r, cy + 0.60 * r),
                    (cx + 0.46 * r, cy + 0.92 * r), (cx + 0.20 * r, cy + 0.94 * r)], BEARD_C, lw=0.9)
        _poly(ctx, [(cx + 0.24 * r, cy + 0.42 * r), (cx + 0.62 * r, cy + 0.40 * r),
                    (cx + 0.58 * r, cy + 0.50 * r), (cx + 0.28 * r, cy + 0.52 * r)], BEARD_C, lw=0.7)
    gaze = {"angry": 0.0, "determined": 0.2, "fear": -0.7, "sad": -0.4}.get(expr, -0.2)
    for ex in (cx + 0.14 * r, cx + 0.56 * r):
        ey = cy - 0.08 * r
        by = cy - (0.44 + 0.10 * lift) * r
        # lông mày dày, nghiêng theo tilt để đọc ở cỡ nhỏ
        _seg(ctx, (ex - 0.28 * r, by - 0.14 * tilt * r), (ex + 0.26 * r, by + 0.24 * tilt * r),
             0.42 * r, INK, outline=False)
        if expr == "smile":
            _quad(ctx, (ex - 0.22 * r, ey + 0.04 * r), (ex, ey - 0.20 * r), (ex + 0.22 * r, ey + 0.04 * r),
                  INK, 1.8)
        else:
            _eye(ctx, ex, ey, r, op, lid, gaze)
    if expr in ("angry", "determined"):
        _seg(ctx, (cx + 0.34 * r, cy - 0.62 * r), (cx + 0.46 * r, cy - 0.48 * r), 0.9, INK, outline=False)
    if expr == "smile":
        _seg(ctx, (cx + 0.72 * r, cy + 0.14 * r), (cx + 0.74 * r, cy + 0.34 * r), 0.9, INK, outline=False)
    if expr == "sad":
        _seg(ctx, (cx + 0.00 * r, cy - 0.46 * r), (cx + 0.08 * r, cy - 0.30 * r), 0.8, INK, outline=False)
    # mũi: sống sáng (nguồn trái), cánh mũi tối (bên phải)
    _seg(ctx, (cx + 0.32 * r, cy + 0.00 * r), (cx + 0.42 * r, cy + 0.30 * r), 1.4,
         shade(skin, 0.72), outline=False)
    _seg(ctx, (cx + 0.26 * r, cy + 0.02 * r), (cx + 0.30 * r, cy + 0.24 * r), 1.0,
         _mix(skin, LIGHT, 0.25), outline=False)
    _ell(ctx, cx + 0.40 * r, cy + 0.32 * r, 0.11 * r, 0.06 * r, shade(skin, 0.6), a=0.85)
    _mouth(ctx, cx, cy, r, expr, mouth)


def _light(ctx, hx, hy, r):
    """Nguồn sáng trên-trái: nửa phải chìm bóng bằng hình lưỡi liềm; điểm sáng mềm ở trán-trái."""
    ctx.new_path()
    ctx.arc(hx, hy, r, -math.pi / 2, math.pi / 2)
    ctx.arc_negative(hx + 0.40 * r, hy, r * 0.98, math.pi / 2, -math.pi / 2)
    ctx.close_path()
    _rgba(ctx, SHADOW, 0.42)
    ctx.fill()
    _ell(ctx, hx - 0.38 * r, hy - 0.42 * r, 0.32 * r, 0.22 * r, LIGHT, a=0.42)


def _head(anim, ph):
    p = pose(anim, ph, "thrust")
    hip = (0, -50 - p["bob"]) if not p["sit"] else (0, -28)
    sh = _pt(hip, 180 + p["lean"], 30)
    head = _pt(sh, 180 + p["lean"], 12)
    return head, p["rot"]


def _draw_full(ctx, kit, anim, ph, expr, mouth):
    k2 = _kit(kit)
    skin = hex2rgb(k2.get("mau_da", "#B07A4F"))
    # bóng đổ dưới chân: lệch phải theo nguồn sáng trên-trái
    ctx.new_path()
    ctx.save()
    ctx.translate(18, 0)
    ctx.scale(1.0, 0.10)
    ctx.arc(0, 0, 92 if anim in ("dead", "die") else 52, 0, TAU)
    ctx.restore()
    _rgba(ctx, SHADOW, 0.38)
    ctx.fill()
    ctx.new_path()
    ctx.save()
    ctx.translate(6, 0)
    ctx.scale(1.0, 0.06)
    ctx.arc(0, 0, 24, 0, TAU)
    ctx.restore()
    _rgba(ctx, SHADOW, 0.55)
    ctx.fill()
    draw_human(ctx, k2, "spear", anim, ph, 1.0, cape=True)
    (hx, hy), rot = _head(anim, ph)
    ctx.save()
    if rot:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(rot))
    _circle(ctx, hx, hy + 1.0, 10.5, skin, outline=False)
    _helmet(ctx, "headwrap", hx, hy + 1.0, k2)
    _face(ctx, hx, hy + 1.0, 10.5, expr, mouth, skin, shut=(anim == "dead"))
    _light(ctx, hx, hy + 1.0, 10.5)
    ctx.restore()


def _draw_bust(ctx, kit, expr, mouth):
    k = _kit(kit)
    cloth = hex2rgb(k.get("mau_ao", CLOTH_HEX))
    armor = hex2rgb(ARMOR_HEX)
    trim = hex2rgb(k.get("mau_vien", "#FFEB3B"))
    skin = hex2rgb(k.get("mau_da", "#B07A4F"))
    ctx.save()
    ctx.scale(2.4, 2.4)
    _ell(ctx, 6, 34, 34, 5.0, SHADOW, a=0.42)
    # cán giáo lùi ra sau, đầu mũi bạc
    _seg(ctx, (30, 34), (36, -66), 2.0, WOOD)
    _poly(ctx, [(35, -82), (30, -66), (40, -66)], IRON, lw=1.0)
    _seg(ctx, (36, -66), (36, -60), 1.8, trim, outline=False)
    # vai và thân là MỘT khối liền (không còn blob rời)
    _poly(ctx, [(-22, 2), (-10, -6), (10, -6), (22, 2), (30, 14), (30, 32), (-30, 32), (-30, 14)], cloth)
    # cổ
    _poly(ctx, [(-5, -12), (5, -12), (6, -4), (-6, -4)], shade(skin, 0.9), lw=1.0)
    # giáp đỏ phủ ngực, cạnh trái sáng, cạnh phải tối
    _poly(ctx, [(-16, -3), (16, -3), (18, 32), (-18, 32)], armor, lw=1.6)
    _poly(ctx, [(-16, -3), (-12, -3), (-14, 32), (-18, 32)], _mix(armor, LIGHT, 0.25), outline=False)
    _poly(ctx, [(8, -3), (16, -3), (18, 32), (11, 32)], shade(armor, 0.55), outline=False)
    for y in (4, 11, 18, 25):  # đai giáp vàng
        _seg(ctx, (-16, y), (17, y + 1.0), 1.0, trim, outline=False)
        _seg(ctx, (-16, y + 2.4), (17, y + 3.4), 1.2, shade(armor, 0.6), outline=False)
    # vai tay: khối cloth bo ngoài, bàn tay rủ
    _ell(ctx, -26, 6, 7, 7, cloth, outline=True)
    _ell(ctx, 26, 6, 7, 7, shade(cloth, 0.7), outline=True)
    _ell(ctx, -26, 24, 5, 5, skin, outline=True)
    # đầu lớn hơn để đọc mặt ở cỡ nhỏ
    hx, hy = 0.0, -22.0
    _circle(ctx, hx, hy, 11.0, skin)
    _helmet(ctx, "headwrap", hx, hy, k)
    _face(ctx, hx, hy + 0.5, 11.0, expr, mouth, skin)
    _light(ctx, hx, hy + 0.5, 11.0)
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
