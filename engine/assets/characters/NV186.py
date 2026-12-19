# -*- coding: utf-8 -*-
"""NV186 Chiêu Sương - Tướng Xiêm (1784–1785), series Sử Việt 2D (cutout, cairo).

Mặt vẽ theo lớp riêng trên đầu: lông mày, mắt, mũi, râu mép và râu cằm nhỏ dưới môi.
Khẩu hình tiếng Việt theo bảng X/A/E/I/O/U/F. Ánh sáng từ trên trái: nửa phải mặt
và bóng đổ lệch về phải, có rim light ở mép trái. Chỉ dùng math, cairo và engine.rig
(không đọc file, không random)."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose, draw_human

META = {"id": "NV186", "ten": "Chiêu Sương", "height": 1.0}

TAU = math.tau
UNIT = "sword_shield"
ATTACK = "slash"
HAIR = (0.08, 0.06, 0.05)
SKIN_DARK = (0.42, 0.25, 0.13)
LIP = (0.66, 0.30, 0.25)
LIP_DARK = (0.38, 0.12, 0.10)
TOOTH = (0.97, 0.95, 0.90)
DARK_MOUTH = (0.20, 0.05, 0.05)
GOLD = hex2rgb("#9A7D0A")
RIM = (1.0, 0.92, 0.75)
FULL_HEAD_SCALE = 1.65   # đầu lớn hơn để khuôn mặt đọc được ở cảnh toàn thân

# bi/bo: độ cao đầu trong/đầu ngoài lông mày; eo: độ mở mắt; mc: khóe miệng (+ cười)
# wr: nếp nhăn khóe mắt/má (0..1)
EXPR = {
    "neutral":    dict(bi=-2.2, bo=-2.6, eo=0.75, mc=0.0, wr=0.0),
    "angry":      dict(bi=-0.6, bo=-4.4, eo=0.45, mc=-0.6, wr=0.8),
    "determined": dict(bi=-1.4, bo=-3.4, eo=0.55, mc=0.0, wr=0.5),
    "sad":        dict(bi=-3.6, bo=-1.0, eo=0.62, mc=-1.4, wr=0.2),
    "shout":      dict(bi=-1.2, bo=-4.0, eo=1.00, mc=0.0, wr=0.6),
    "smile":      dict(bi=-2.4, bo=-3.0, eo=0.28, mc=1.4, wr=1.0),
    "fear":       dict(bi=-3.6, bo=-4.2, eo=1.10, mc=-0.5, wr=0.3),
}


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
    """Mắt hạnh: lòng trắng, tròng đen, mí trên đậm, mí dưới và điểm sáng."""
    ry = 0.6 + 0.55 * eo
    ctx.new_path()
    ctx.move_to(ex - 1.6, ey)
    ctx.curve_to(ex - 0.7, ey - ry * 1.5, ex + 0.7, ey - ry * 1.5, ex + 1.6, ey)
    ctx.curve_to(ex + 0.7, ey + ry * 1.2, ex - 0.7, ey + ry * 1.2, ex - 1.6, ey)
    ctx.close_path()
    ctx.set_source_rgb(*TOOTH)
    ctx.fill_preserve()
    ctx.set_line_width(0.45)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke()
    pr = min(0.8, ry * 1.0)
    _ell(ctx, ex + 0.3, ey + 0.05, pr, pr, HAIR)
    _circle(ctx, ex + 0.0, ey - 0.25, 0.28, (1, 1, 1), outline=False)   # điểm sáng mắt
    ctx.new_path()
    ctx.move_to(ex - 1.7, ey - 0.1)
    ctx.curve_to(ex - 0.7, ey - ry * 1.6, ex + 0.7, ey - ry * 1.6, ex + 1.7, ey - 0.1)
    ctx.set_line_width(1.0)
    ctx.set_source_rgb(*HAIR)
    ctx.stroke()
    # mí dưới mảnh
    ctx.new_path()
    ctx.move_to(ex - 1.1, ey + 0.5)
    ctx.curve_to(ex - 0.3, ey + ry * 1.1, ex + 0.5, ey + ry * 1.1, ex + 1.2, ey + 0.5)
    ctx.set_line_width(0.4)
    ctx.set_source_rgb(*SKIN_DARK)
    ctx.stroke()


def _mouth(ctx, shape, mc, shout):
    """Khẩu hình tiếng Việt, tâm miệng cy = 3.3. Mỗi nhóm có đặc điểm nhận diện riêng."""
    cx, cy = 0.6, 3.3
    dy = -0.6 * mc
    if shape == "X":
        # môi khép: dải môi dày, khe tối rõ, khóe môi theo mc
        ly = cy + dy * 1.2
        ctx.new_path()
        ctx.move_to(cx - 1.8, ly - 0.2 - 0.5 * mc)
        ctx.curve_to(cx - 0.8, ly + 0.2, cx + 0.8, ly + 0.2, cx + 1.8, ly - 0.2 - 0.5 * mc)
        ctx.curve_to(cx + 0.8, ly + 0.85, cx - 0.8, ly + 0.85, cx - 1.8, ly - 0.2 - 0.5 * mc)
        ctx.close_path()
        ctx.set_source_rgb(*LIP)
        ctx.fill_preserve()
        ctx.set_line_width(0.35)
        ctx.set_source_rgb(*OUTLINE)
        ctx.stroke()
        _seg(ctx, (cx - 1.5, ly + 0.3), (cx + 1.5, ly + 0.3), 0.55, LIP_DARK, outline=False)
        _seg(ctx, (cx - 1.9, ly - 0.2 - 0.5 * mc), (cx - 1.4, ly + 0.1), 0.35, OUTLINE, outline=False)
    elif shape == "A":
        # mở rộng, răng trên lộ ra, lưỡi đỏ thấp
        rx, ry = 1.05, 1.35
        if shout:
            rx, ry = rx * 1.15, ry * 1.25
        _ell(ctx, cx, cy + dy * 0.4, rx + 0.3, ry + 0.3, LIP)
        _ell(ctx, cx, cy + dy * 0.4, rx, ry, DARK_MOUTH)
        _poly(ctx, [(cx - rx * 0.8, cy - ry * 0.55), (cx + rx * 0.8, cy - ry * 0.55),
                    (cx + rx * 0.7, cy - ry * 0.15), (cx - rx * 0.7, cy - ry * 0.15)], TOOTH, outline=False)
        _ell(ctx, cx, cy + ry * 0.5, rx * 0.65, ry * 0.3, (0.75, 0.40, 0.35))
    elif shape == "E":
        # miệng dẹt ngang, môi mím kéo rộng
        _ell(ctx, cx, cy + dy * 0.5, 1.7, 0.6, LIP, lw=0.3)
        _ell(ctx, cx, cy + dy * 0.5, 1.4, 0.36, DARK_MOUTH)
        _seg(ctx, (cx - 1.1, cy + dy * 0.5 - 0.4), (cx + 1.1, cy + dy * 0.5 - 0.4), 0.4, TOOTH, outline=False)
    elif shape == "I":
        # miệng cười hẹp, khóe nhếch
        ctx.new_path()
        ctx.move_to(cx - 1.7, cy - 0.5 + dy)
        ctx.curve_to(cx - 0.8, cy + 0.7, cx + 0.8, cy + 0.7, cx + 1.7, cy - 0.5 + dy)
        ctx.curve_to(cx + 0.8, cy + 0.15, cx - 0.8, cy + 0.15, cx - 1.7, cy - 0.5 + dy)
        ctx.set_source_rgb(*DARK_MOUTH)
        ctx.fill()
    elif shape == "O":
        # tròn đứng, môi chu ra
        _ell(ctx, cx, cy + dy * 0.4, 0.85, 1.0, LIP, lw=0.3)
        _ell(ctx, cx, cy + dy * 0.4, 0.55, 0.72, DARK_MOUTH)
    elif shape == "U":
        # tròn nhỏ, môi chu xa
        _ell(ctx, cx, cy + dy * 0.4, 0.5, 0.45, LIP, lw=0.3)
        _ell(ctx, cx, cy + dy * 0.4, 0.28, 0.22, DARK_MOUTH)
    elif shape == "F":
        # răng trên chạm môi dưới
        _poly(ctx, [(cx - 1.2, cy - 0.8), (cx + 1.2, cy - 0.8), (cx + 1.2, cy - 0.25), (cx - 1.2, cy - 0.25)],
              TOOTH, outline=False)
        _ell(ctx, cx, cy + 0.35, 1.3, 0.55, LIP, lw=0.3)


def _light(ctx, r):
    """Ánh sáng từ trên trái: gradient tối dần sang phải dưới, điểm sáng trên trán, rim light."""
    ctx.new_path()
    ctx.arc(0, 0, r, 0, TAU)
    g = cairo.LinearGradient(-r, -r, r, r)
    g.add_color_stop_rgba(0.0, 1.0, 0.95, 0.85, 0.25)
    g.add_color_stop_rgba(0.42, 1.0, 0.95, 0.85, 0.0)
    g.add_color_stop_rgba(0.62, 0.20, 0.08, 0.03, 0.0)
    g.add_color_stop_rgba(1.0, 0.20, 0.08, 0.03, 0.48)
    ctx.set_source(g)
    ctx.fill()
    ctx.new_path()
    ctx.set_source_rgba(1.0, 0.95, 0.85, 0.35)
    ctx.arc(-3.6, -4.0, 2.2, 0, TAU)
    ctx.fill()
    # rim light: viền sáng mép trái đầu
    ctx.new_path()
    ctx.arc(0, 0, r - 0.4, math.radians(200), math.radians(250))
    ctx.set_line_width(0.5)
    ctx.set_source_rgba(*RIM, 0.55)
    ctx.stroke()


def _face(ctx, expr, mouth, skin):
    """Vẽ mặt trong hệ đơn vị đầu: tâm (0,0), bán kính đầu 9.5."""
    e = EXPR.get(expr, EXPR["neutral"])
    _circle(ctx, 0, 0, 9.5, skin, lw=0.5)
    # bóng má phải (nguồn sáng trên trái) và bóng hốc mắt phải
    _ell(ctx, 6.0, 1.5, 2.6, 4.6, shade(skin, 0.78))
    _ell(ctx, 3.0, -1.2, 2.0, 1.0, shade(skin, 0.85))
    _light(ctx, 9.5)
    # tóc mai hai bên
    _seg(ctx, (-8.9, -1.5), (-8.3, 4.4), 1.8, HAIR, outline=False)
    _seg(ctx, (8.7, -1.2), (8.1, 4.0), 1.6, HAIR, outline=False)
    # lông mày
    _seg(ctx, (-5.0, e["bo"]), (-1.3, e["bi"]), 1.3, HAIR, outline=False)
    _seg(ctx, (1.3, e["bi"]), (5.0, e["bo"]), 1.3, HAIR, outline=False)
    # mắt
    _eye(ctx, -3.2, -0.4, e["eo"])
    _eye(ctx, 2.6, -0.4, e["eo"])
    # nếp nhăn khóe mắt theo cảm xúc
    if e["wr"] > 0:
        _seg(ctx, (-5.6, 0.3), (-6.6, 0.9 + e["wr"]), 0.4, SKIN_DARK, outline=False)
        _seg(ctx, (5.2, 0.3), (6.2, 0.9 + e["wr"]), 0.4, SKIN_DARK, outline=False)
    # mũi và bóng mũi bên phải
    ctx.new_path()
    ctx.move_to(0.4, 0.2)
    ctx.curve_to(1.2, 0.6, 1.8, 1.2, 1.6, 2.0)
    ctx.set_line_width(0.6)
    ctx.set_source_rgb(*SKIN_DARK)
    ctx.stroke()
    _seg(ctx, (0.6, 2.1), (1.8, 2.2), 0.5, SKIN_DARK, outline=False)
    # nếp mũi-miệng (nasolabial) và đường cười
    _seg(ctx, (2.4, 1.6), (3.3, 3.6), 0.5, SKIN_DARK, outline=False)
    if expr in ("angry", "determined", "shout"):
        _seg(ctx, (-2.2, 1.6), (-3.0, 3.4), 0.5, SKIN_DARK, outline=False)
    # râu mép: hai sợi mảnh vểnh hai bên
    _poly(ctx, [(-2.9, 2.3), (-1.6, 2.4), (-2.6, 1.9), (-3.6, 1.6)], HAIR, outline=False)
    _poly(ctx, [(1.9, 2.5), (3.4, 2.2), (4.5, 1.4), (3.7, 2.8), (2.2, 3.0)], HAIR, outline=False)
    # miệng
    shape = mouth if mouth in ("X", "A", "E", "I", "O", "U", "F") else "X"
    shout = expr == "shout"
    if shout and shape == "X":
        shape = "A"
    _mouth(ctx, shape, e["mc"], shout)
    # râu cằm: chùm hẹp dưới môi
    _poly(ctx, [(-0.9, 5.0), (1.6, 5.0), (1.2, 7.2), (0.3, 8.0), (-0.4, 7.2)], HAIR, outline=False)


def _hat(ctx, trim):
    """Nón nhọn Xiêm: thân vàng ánh đồng, viền đỏ (toạ độ đầu, tâm (0,0))."""
    _poly(ctx, [(-9.5, -3.5), (9.5, -3.5), (0, -31)], mix(GOLD, (1, 0.9, 0.5), 0.25), lw=0.6)
    _seg(ctx, (0, -29), (-3.2, -6), 0.6, mix(GOLD, (1, 1, 0.8), 0.45), outline=False)
    _poly(ctx, [(-10.5, -2.5), (10.5, -2.5), (10.5, -6.8), (-10.5, -6.8)], trim, lw=0.5)
    _circle(ctx, 0, -31, 1.5, trim, outline=False)


def _shadow(ctx, cx, cy, w=46):
    """Bóng đổ dưới chân: lệch về phải theo ánh sáng từ trên trái, lớp lõi đậm hơn."""
    for k, (sw, a) in enumerate(((1.0, 0.22), (0.7, 0.18))):
        ctx.save()
        ctx.translate(cx + 14 + 3 * k, cy + 1)
        ctx.scale(w * sw, 6.5 * sw)
        ctx.arc(0, 0, 1, 0, TAU)
        ctx.restore()
        ctx.set_source_rgba(0.05, 0.03, 0.02, a)
        ctx.fill()


def _draw_full(ctx, kit, anim, ph, expr, mouth):
    p = pose(anim, ph, ATTACK)
    _shadow(ctx, 0, 0, 48 if anim != "dead" else 70)
    draw_human(ctx, kit, UNIT, anim, ph, 1.0, cape=True, beard=False)
    hip = (0, -50 - p["bob"])
    sh = _pt(hip, 180 + p["lean"], 30)
    head = _pt(sh, 180 + p["lean"], 12)
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    trim = hex2rgb(kit.get("mau_vien", "#D50000"))
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    ctx.translate(head[0], head[1])
    ctx.scale(FULL_HEAD_SCALE, FULL_HEAD_SCALE)
    _hat(ctx, trim)
    _face(ctx, expr, mouth, skin)
    ctx.restore()


def _draw_bust(ctx, kit, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#F9A825"))
    armor = hex2rgb(kit.get("mau_giap", "#8D6E63"))
    trim = hex2rgb(kit.get("mau_vien", "#D50000"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    # vai và áo, viền sáng trên vai trái
    _poly(ctx, [(-46, 72), (-50, 26), (-40, 10), (-30, 4), (30, 4), (40, 10), (50, 26), (46, 72)], cloth)
    _poly(ctx, [(30, 8), (48, 22), (46, 72), (26, 72)], shade(cloth, 0.78), outline=False)
    _seg(ctx, (-40, 12), (-30, 6), 2, RIM, outline=False)
    # cổ áo chữ V và viền vàng
    _poly(ctx, [(-16, 4), (16, 4), (0, 18)], shade(cloth, 0.7), lw=1.2)
    _poly(ctx, [(-27, 14), (27, 14), (23, 72), (-23, 72)], armor, lw=2)
    _poly(ctx, [(16, 16), (27, 14), (23, 72), (15, 72)], shade(armor, 0.8), outline=False)
    _seg(ctx, (-25, 24), (25, 24), 3, trim, outline=False)
    _seg(ctx, (-24, 42), (24, 42), 2.5, shade(armor, 0.7), outline=False)
    # đinh tán nhỏ trên giáp (chi tiết kim loại)
    for x in (-16, -8, 8, 16):
        _circle(ctx, x, 30, 1.1, (0.85, 0.75, 0.45), outline=False)
    # cổ: thon dần về đầu, bóng đổ dưới cằm lệch phải
    _poly(ctx, [(-10, -12), (10, -12), (12, 12), (-12, 12)], shade(skin, 0.9), lw=1.5)
    _poly(ctx, [(2, -12), (10, -12), (12, 12), (4, 12)], shade(skin, 0.72), outline=False)
    _poly(ctx, [(-12, 5), (12, 5), (12, 12), (-12, 12)], shade(skin, 0.6), outline=False)
    _seg(ctx, (-9, -12), (-11, 8), 0.5, shade(skin, 0.6), outline=False)
    # đầu: tâm (0,-44), tỉ lệ 2.5
    ctx.save()
    ctx.translate(0, -44)
    ctx.scale(2.5, 2.5)
    _hat(ctx, trim)
    _face(ctx, expr, mouth, skin)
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
