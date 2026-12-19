# -*- coding: utf-8 -*-
"""NV186 Chiêu Sương - Tướng Xiêm (1784–1785), series Sử Việt 2D (cutout, cairo).

Mặt vẽ theo lớp riêng trên đầu: lông mày, mắt, mũi, râu mép và râu cằm,
khẩu hình tiếng Việt theo bảng nguyên âm/phụ âm. Ánh sáng từ trên trái.
Chỉ dùng math, cairo và engine.rig (không đọc file, không random toàn cục)."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose, draw_human

META = {"id": "NV186", "ten": "Chiêu Sương", "height": 1.0}

TAU = math.tau
UNIT = "sword_shield"      # kiếm + khiên da tròn (kit K24: kiếm, khiên)
ATTACK = "slash"           # bộ động tác chém
HAIR = (0.08, 0.06, 0.05)
SKIN_DARK = (0.42, 0.25, 0.13)
LIP = (0.55, 0.25, 0.22)
TOOTH = (0.96, 0.94, 0.88)
GOLD = hex2rgb("#9A7D0A")

# lông mày: bi = y đầu trong (gần sống mũi), bo = y đầu ngoài; eo = độ mở mắt; mc = khóe miệng (+ cười)
EXPR = {
    "neutral":    dict(bi=-2.0, bo=-2.4, eo=0.70, mc=0.0),
    "angry":      dict(bi=-1.2, bo=-3.4, eo=0.40, mc=-0.3),
    "determined": dict(bi=-1.6, bo=-2.8, eo=0.50, mc=0.0),
    "sad":        dict(bi=-2.8, bo=-1.4, eo=0.60, mc=-0.9),
    "shout":      dict(bi=-1.5, bo=-3.2, eo=0.95, mc=0.0),
    "smile":      dict(bi=-2.2, bo=-2.6, eo=0.25, mc=0.9),
    "fear":       dict(bi=-3.0, bo=-3.6, eo=1.00, mc=-0.5),
}


def _rgba(ctx, rgb, a):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, cx, cy, rx, ry, rgb, lw=0.0):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgb(*rgb)
    if lw:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        ctx.set_source_rgb(*OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _eye(ctx, ex, ey, eo):
    """Mắt hạnh: lòng trắng, tròng đen, mí trên đậm."""
    ry = 0.45 + 0.5 * eo
    ctx.move_to(ex - 1.3, ey)
    ctx.curve_to(ex - 0.6, ey - ry * 1.4, ex + 0.6, ey - ry * 1.4, ex + 1.3, ey)
    ctx.curve_to(ex + 0.6, ey + ry * 1.2, ex - 0.6, ey + ry * 1.2, ex - 1.3, ey)
    ctx.close_path()
    ctx.set_source_rgb(*TOOTH)
    ctx.fill_preserve()
    ctx.set_line_width(0.4)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke()
    pr = min(0.55, ry * 0.9)
    _ell(ctx, ex + 0.25, ey + 0.05, pr, pr, HAIR)
    ctx.move_to(ex - 1.3, ey)
    ctx.curve_to(ex - 0.6, ey - ry * 1.4, ex + 0.6, ey - ry * 1.4, ex + 1.3, ey)
    ctx.set_line_width(0.7)
    ctx.set_source_rgb(*HAIR)
    ctx.stroke()


def _mouth(ctx, shape, mc, shout):
    """Khẩu hình tiếng Việt: X ngậm, A, E, I, O, U, F (môi-răng)."""
    cx, cy = 0.6, 3.7
    dy = -0.7 * mc
    dark = (0.22, 0.07, 0.06)
    if shape == "X":
        ctx.move_to(cx - 1.4, cy + dy)
        ctx.curve_to(cx - 0.5, cy + 0.5, cx + 0.5, cy + 0.5, cx + 1.4, cy + dy)
        ctx.set_line_width(0.55)
        ctx.set_source_rgb(*dark)
        ctx.stroke()
    elif shape in ("A", "O", "U"):
        rx, ry = {"A": (1.0, 1.5), "O": (0.75, 0.95), "U": (0.55, 0.5)}[shape]
        if shout:
            rx, ry = rx * 1.1, ry * 1.25
        _ell(ctx, cx, cy + dy * 0.5, rx + 0.25, ry + 0.25, LIP)
        _ell(ctx, cx, cy + dy * 0.5, rx, ry, dark)
        if shape == "A":
            _ell(ctx, cx, cy + ry * 0.45, rx * 0.6, ry * 0.25, (0.7, 0.35, 0.3))
    elif shape == "E":
        _ell(ctx, cx, cy + dy * 0.6, 1.5, 0.8, LIP)
        _ell(ctx, cx, cy + dy * 0.6, 1.25, 0.55, dark)
    elif shape == "I":
        ctx.move_to(cx - 1.7, cy - 0.5 + dy)
        ctx.curve_to(cx - 0.8, cy + 0.6, cx + 0.8, cy + 0.6, cx + 1.7, cy - 0.5 + dy)
        ctx.curve_to(cx + 0.8, cy + 0.2, cx - 0.8, cy + 0.2, cx - 1.7, cy - 0.5 + dy)
        ctx.set_source_rgb(*dark)
        ctx.fill()
    elif shape == "F":
        _poly(ctx, [(cx - 1.1, cy - 0.9), (cx + 1.1, cy - 0.9), (cx + 1.1, cy - 0.3), (cx - 1.1, cy - 0.3)],
              TOOTH, outline=False)
        _ell(ctx, cx, cy + 0.2, 1.1, 0.5, LIP, lw=0.3)


def _face(ctx, expr, mouth):
    """Vẽ mặt trong hệ đơn vị đầu: tâm (0,0), bán kính đầu 10 (đầu thật 9,5)."""
    e = EXPR.get(expr, EXPR["neutral"])
    # ánh sáng từ trên trái: nửa phải tối, một điểm sáng trên trái
    ctx.arc(0, 0, 9.5, -math.pi / 2, math.pi / 2)
    ctx.close_path()
    _rgba(ctx, (0.18, 0.07, 0.03), 0.22)
    ctx.fill()
    _rgba(ctx, (1.0, 0.9, 0.75), 0.14)
    ctx.arc(-3.4, -3.8, 2.8, 0, TAU)
    ctx.fill()
    # tóc mai hai bên
    _seg(ctx, (-8.8, -1.5), (-8.2, 4.2), 1.6, HAIR, outline=False)
    _seg(ctx, (8.6, -1.2), (8.0, 3.8), 1.4, HAIR, outline=False)
    # lông mày
    _seg(ctx, (-4.8, e["bo"]), (-1.4, e["bi"]), 0.9, HAIR, outline=False)
    _seg(ctx, (1.4, e["bi"]), (4.8, e["bo"]), 0.9, HAIR, outline=False)
    # mắt
    _eye(ctx, -3.2, -0.4, e["eo"])
    _eye(ctx, 2.6, -0.4, e["eo"])
    # mũi
    ctx.move_to(0.4, 0.2)
    ctx.curve_to(1.2, 0.6, 1.8, 1.2, 1.6, 2.0)
    ctx.set_line_width(0.55)
    ctx.set_source_rgb(*SKIN_DARK)
    ctx.stroke()
    _seg(ctx, (0.6, 2.1), (1.8, 2.2), 0.5, SKIN_DARK, outline=False)
    if expr in ("angry", "determined", "shout"):
        _seg(ctx, (2.8, 1.4), (3.9, 3.6), 0.55, SKIN_DARK, outline=False)
        _seg(ctx, (-2.2, 1.6), (-3.0, 3.4), 0.5, SKIN_DARK, outline=False)
    # râu mép (mảnh, hai đầu vểnh) và râu cằm
    _poly(ctx, [(-2.6, 2.6), (0.0, 2.0), (3.8, 2.4), (4.4, 1.9), (3.6, 3.2), (0.0, 2.9), (-2.4, 3.5)],
          HAIR, outline=False)
    _poly(ctx, [(-1.8, 4.5), (3.2, 4.5), (2.6, 7.6), (0.6, 8.6), (-1.0, 7.4)], HAIR, outline=False)
    # miệng (vẽ sau râu để không bị che)
    shape = mouth if mouth in ("X", "A", "E", "I", "O", "U", "F") else "X"
    shout = expr == "shout"
    if shout and shape == "X":
        shape = "A"
    _mouth(ctx, shape, e["mc"], shout)


def _shadow(ctx, cx, cy, w=46):
    """Bóng đổ dưới chân: lệch về phải theo ánh sáng từ trên trái."""
    ctx.save()
    ctx.translate(cx + 14, cy + 1)
    ctx.scale(w, 6.5)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _rgba(ctx, (0.05, 0.03, 0.02), 0.28)
    ctx.fill()


def _draw_full(ctx, kit, anim, ph, expr, mouth):
    p = pose(anim, ph, ATTACK)
    _shadow(ctx, 0, 0, 48 if anim not in ("dead",) else 70)
    draw_human(ctx, kit, UNIT, anim, ph, 1.0, cape=True, beard=False)
    # vị trí đầu khớp với draw_human (cùng công thức hip/lean/rot)
    hip = (0, -50 - p["bob"])
    sh = _pt(hip, 180 + p["lean"], 30)
    head = _pt(sh, 180 + p["lean"], 12)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    ctx.translate(head[0], head[1])
    ctx.scale(0.95, 0.95)
    _face(ctx, expr, mouth)
    ctx.restore()


def _draw_bust(ctx, kit, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#F9A825"))
    armor = hex2rgb(kit.get("mau_giap", "#8D6E63"))
    trim = hex2rgb(kit.get("mau_vien", "#D50000"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    # thân: vai và áo, tối bên phải
    _poly(ctx, [(-46, 72), (-48, 22), (-32, 4), (32, 4), (48, 22), (46, 72)], cloth)
    _poly(ctx, [(30, 8), (48, 22), (46, 72), (26, 72)], shade(cloth, 0.78), outline=False)
    _poly(ctx, [(-27, 14), (27, 14), (23, 72), (-23, 72)], armor, lw=2)
    _seg(ctx, (-25, 24), (25, 24), 3, trim, outline=False)
    _seg(ctx, (-24, 42), (24, 42), 2.5, shade(armor, 0.7), outline=False)
    # cổ
    _poly(ctx, [(-10, -10), (10, -10), (11, 12), (-11, 12)], shade(skin, 0.9), lw=1.5)
    # đầu: đơn vị đầu, tâm (0,-44), k = 2.5
    ctx.save()
    ctx.translate(0, -44)
    ctx.scale(2.5, 2.5)
    _circle(ctx, 0, 0, 9.5, skin, lw=0.5)
    # mũ nhọn Xiêm: nón vàng ánh đồng, viền đỏ
    _poly(ctx, [(-9.5, -3.5), (9.5, -3.5), (0, -31)], mix(GOLD, (1, 0.9, 0.5), 0.25), lw=0.6)
    _seg(ctx, (0, -29), (-3.2, -6), 0.6, mix(GOLD, (1, 1, 0.8), 0.45), outline=False)
    _poly(ctx, [(-10.5, -2.5), (10.5, -2.5), (10.5, -6.8), (-10.5, -6.8)], trim, lw=0.5)
    _circle(ctx, 0, -31, 1.5, trim, outline=False)
    _face(ctx, expr, mouth)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
    anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
    expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    ctx.save()
    if view == "bust":
        _draw_bust(ctx, kit, expr, mouth)
    else:
        _draw_full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
