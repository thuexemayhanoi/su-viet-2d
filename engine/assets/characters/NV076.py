# -*- coding: utf-8 -*-
"""NV076 - Hoàng tử Hoằng Chân (Đại Việt, nhà Lý, năm 1077).
Tướng trẻ, giáp đỏ viền vàng (kit K14), tóc đen búi cao, mũ vương vàng dải đen, kiếm, cưỡi ngựa.
Vẽ bằng cairo và các hàm tiện ích của engine.rig. Không đọc file, không mạng, không random toàn cục."""
import math
from engine.rig import (pose, draw_human, draw_horse, _seg, _poly, _circle, _pt,
                        hex2rgb, shade, mix, OUTLINE, TAU)

META = {"id": "NV076", "ten": "Hoàng tử Hoằng Chân", "height": 1.0}

ARMOR_HEX = "#B03A2E"
ARMOR = hex2rgb(ARMOR_HEX)
DARK = (0.12, 0.08, 0.06)
LIP = (0.62, 0.28, 0.24)
MOUTH_IN = (0.25, 0.07, 0.05)
TEETH = (0.97, 0.96, 0.92)
GOLD = hex2rgb("#FFD600")
LEATHER = (0.30, 0.18, 0.10)
MOUTH_SCALE = 1.45             # khẩu hình phóng to để đọc ở cỡ xa
LIGHT = (-0.6, -0.8)           # hướng nguồn sáng (trên-trái), dùng cho rim/bóng

# expr -> (độ hạ lông mày phía trong, độ mở mắt, độ cong khóe miệng)
EXPR = {
    "neutral":    (0.0, 0.85, 0.0),
    "angry":      (2.8, 0.55, -1.0),
    "determined": (1.5, 0.75, 0.0),
    "sad":        (-1.8, 0.70, -1.4),
    "shout":      (-0.6, 1.00, 0.0),
    "smile":      (-0.3, 0.45, 1.5),
    "fear":       (-2.2, 1.00, 0.0),
}
VISEMES = ("X", "A", "E", "I", "O", "U", "F")


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, lw=0.6, outline=True):
    ctx.save()
    ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb); ctx.fill_preserve()
    if outline:
        ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.new_path()


def _eye(ctx, cx, cy, opn, side, expr):
    """Mắt hạnh: lòng trắng, mống, mí trên đậm, hốc mắt bóng tối nhẹ phía trên."""
    rx, ry = 2.9, max(0.7, 2.2 * opn)
    _ell(ctx, cx, cy - 0.4, rx + 0.4, 0.9, shade(DARK, 1.8), lw=0.0, outline=False)  # bóng hốc mắt
    _ell(ctx, cx, cy, rx, ry, (0.97, 0.95, 0.92), lw=0.5)
    _circle(ctx, cx + 0.4 * side, cy + 0.2, min(1.5, ry * 0.85), DARK, outline=False)
    _circle(ctx, cx + 0.4 * side - 0.5, cy - 0.4, 0.5, (1, 1, 1), outline=False)
    _seg(ctx, (cx - rx, cy - ry * 0.6), (cx + rx, cy - ry * 0.6), 1.6, DARK, outline=False)  # mí trên
    _seg(ctx, (cx - rx * 0.8, cy + ry * 0.9), (cx + rx * 0.8, cy + ry * 0.9), 0.6,
         shade(DARK, 1.6), outline=False)
    if expr == "smile":                       # nheo mắt cười
        _seg(ctx, (cx - rx, cy - ry * 0.1), (cx + rx, cy - ry * 0.1), 1.4, DARK, outline=False)


def _mouth(ctx, v, expr, curl):
    my = 4.8
    if v not in VISEMES:
        v = "X"
    if expr in ("shout", "fear") and v == "X":
        v = "A" if expr == "shout" else "O"
    ctx.save()
    ctx.translate(0, my); ctx.scale(MOUTH_SCALE, MOUTH_SCALE); ctx.translate(0, -my)
    if v == "X":        # m, b, p: môi ngậm, khóe cong theo biểu cảm
        _ell(ctx, 0, my, 2.7, 0.9, LIP, lw=0.4)
        ctx.move_to(-2.9, my - curl * 0.9)
        ctx.curve_to(-1.2, my + 1.0, 1.2, my + 1.0, 2.9, my - curl * 0.9)
        ctx.set_line_width(0.8); _c(ctx, DARK); ctx.stroke()
    elif v == "A":      # a: há rộng, răng và lưỡi
        _ell(ctx, 0, my + 0.2, 2.2, 2.5, MOUTH_IN, lw=0.5)
        _ell(ctx, 0, my - 1.2, 1.7, 0.5, TEETH, lw=0.3)
        _ell(ctx, 0, my + 1.7, 1.1, 0.6, (0.75, 0.30, 0.30), lw=0.2)
    elif v == "E":      # e, ê: mở vừa, bẹt
        _ell(ctx, 0, my, 2.7, 1.5, MOUTH_IN, lw=0.5)
        _ell(ctx, 0, my - 0.9, 1.8, 0.45, TEETH, lw=0.2)
    elif v == "I":      # i, y: môi kéo ngang
        _ell(ctx, 0, my, 3.2, 0.75, MOUTH_IN, lw=0.5)
        _seg(ctx, (-3.3, my - curl * 0.5), (-2.7, my), 1.0, DARK, outline=False)
        _seg(ctx, (3.3, my - curl * 0.5), (2.7, my), 1.0, DARK, outline=False)
    elif v == "O":      # o, ô, ơ: tròn
        _ell(ctx, 0, my, 1.6, 2.0, MOUTH_IN, lw=0.5)
        _ell(ctx, 0, my + 1.1, 0.95, 0.45, LIP, lw=0.2)
    elif v == "U":      # u, ư: chu môi
        _ell(ctx, 0, my + 0.3, 1.9, 1.5, LIP, lw=0.6)
        _ell(ctx, 0, my + 0.3, 1.0, 0.8, MOUTH_IN, lw=0.3)
    elif v == "F":      # ph, v: răng trên chạm môi dưới
        _poly(ctx, [(-1.8, my - 1.6), (1.8, my - 1.6), (1.8, my - 0.2), (-1.8, my - 0.2)], TEETH, lw=0.4)
        _ell(ctx, 0, my + 0.5, 2.5, 0.95, LIP, lw=0.5)
    ctx.restore()


def _hat(ctx):
    """Mũ vương: búi tóc đen, dải vàng ngang trán, dải đen bay ra sau."""
    _circle(ctx, 0, -11.5, 4.3, DARK, lw=0.8)
    _poly(ctx, [(-10, -4), (10, -4), (9.5, -10), (0, -13.5), (-9.5, -10)], DARK, lw=0.8)
    _poly(ctx, [(-10.5, -6.6), (10.5, -6.6), (10.5, -4.8), (-10.5, -4.8)], GOLD, lw=0.7)
    _circle(ctx, 0, -5.7, 1.1, (0.9, 0.2, 0.1), outline=False)
    _poly(ctx, [(-9, -9), (-17, -6), (-21, 4), (-14, 0), (-10, -3)], DARK, lw=0.6)
    _seg(ctx, (-9, -9), (-15, -3), 0.8, GOLD, outline=False)


def _head(ctx, expr, mouth, kit):
    """Đầu tại gốc (0,0), bán kính 9,5. Sáng từ trên-trái: vùng tối ở phải-dưới, rim sáng cạnh trái."""
    drop, opn, curl = EXPR.get(expr, EXPR["neutral"])
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    sh = shade(skin, 0.68)
    _circle(ctx, -8.6, 0.6, 2.3, shade(skin, 0.9), lw=0.8)                  # tai trái
    _circle(ctx, -8.7, 0.6, 0.9, sh, outline=False)
    _circle(ctx, 0, 0, 9.5, sh, lw=0.8)                                     # mặt nền tối
    _circle(ctx, -0.8, -0.9, 8.6, skin, outline=False)                      # mảng sáng chính
    _ell(ctx, -3.6, -4.4, 3.8, 2.8, mix(skin, (1, 1, 1), 0.25), outline=False)  # trán sáng
    _ell(ctx, 4.8, 2.6, 2.6, 2.0, mix(skin, (0.9, 0.4, 0.35), 0.25), outline=False)  # má ửng
    _ell(ctx, -4.8, 2.6, 2.4, 1.9, mix(skin, (0.9, 0.4, 0.35), 0.3), outline=False)
    _seg(ctx, (-8.2, -2.0), (-7.4, 3.5), 0.8, mix(skin, (1, 1, 1), 0.35), outline=False)  # rim sáng trái
    for s in (-1, 1):                                                        # lông mày dày, thuôn
        outer = (s * 6.4, -5.9 - drop * 0.2)
        inner = (s * 1.2, -4.4 + drop)
        _seg(ctx, outer, inner, 2.2, DARK, outline=False)
    for s in (-1, 1):
        _eye(ctx, s * 3.3, -2.2, opn, s, expr)
    _seg(ctx, (0.2, -1.0), (1.4, 2.0), 1.2, sh, outline=False)              # sống mũi
    _seg(ctx, (-0.8, 2.3), (1.2, 2.5), 0.9, sh, outline=False)
    _circle(ctx, -0.8, 2.4, 0.4, DARK, outline=False)
    for s in (-1, 1):                                                        # rãnh má
        _seg(ctx, (s * 2.8, 2.4), (s * 3.8, 5.2 - curl * 0.3), 0.7, shade(skin, 0.5), outline=False)
    _circle(ctx, 1.2, 7.1, 1.5, mix(skin, sh, 0.45), outline=False)         # cằm
    _mouth(ctx, mouth, expr, curl)
    _hat(ctx)


def _shadow(ctx, r=120):
    """Bóng dưới chân lệch về phải (nguồn trên-trái)."""
    ctx.save()
    ctx.translate(8, 0); ctx.scale(1, 0.14); ctx.arc(0, 0, r, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.25); ctx.fill()
    ctx.save()
    ctx.translate(3, 0); ctx.scale(1, 0.1); ctx.arc(0, 0, r * 0.55, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.22); ctx.fill()


def _bust_path(ctx):
    """Nửa người cận cảnh: cổ, vai dốc, thân thu về đáy. Rộng ~110 đơn vị."""
    ctx.move_to(-12, -16)
    ctx.curve_to(-30, -16, -46, -13, -58, -4)       # vai trái dốc
    ctx.curve_to(-68, 4, -70, 22, -70, 50)
    ctx.line_to(-70, 88)
    ctx.curve_to(-70, 94, -64, 98, -56, 98)
    ctx.line_to(56, 98)
    ctx.curve_to(64, 98, 70, 94, 70, 88)
    ctx.line_to(70, 50)
    ctx.curve_to(70, 22, 68, 4, 58, -4)
    ctx.curve_to(46, -13, 30, -16, 12, -16)
    ctx.close_path()


def _draw_full(ctx, kit, anim, ph, expr, mouth):
    _shadow(ctx, 120)
    if anim in ("die", "dead"):
        p = pose(anim, ph, "slash")
        draw_human(ctx, kit, "sword_shield", anim, ph, 1.0, cape=True)
        ctx.save()
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
        hip = (0, -50 - p["bob"])
        sh = _pt(hip, 180 + p["lean"], 30)
        hd = _pt(sh, 180 + p["lean"], 12)
        ctx.translate(*hd)
        _head(ctx, expr, mouth, kit)
        ctx.restore()
        return
    ah = anim if anim in ("idle", "walk", "run", "attack") else "idle"
    draw_horse(ctx, kit, anim=ah, ph=ph, rider_unit="sword_shield", general=True)
    run = ah in ("run", "attack")
    bob = (6 if run else 2) * abs(math.sin(TAU * ph))
    pa = pose("attack" if ah == "attack" else "idle", ph, "slash")
    sh = _pt((0, -28), 180 + pa["lean"], 30)
    hd = _pt(sh, 180 + pa["lean"], 12)
    ctx.save()
    ctx.translate(-4 + hd[0], -70 - bob + hd[1])
    _head(ctx, expr, mouth, kit)
    ctx.restore()


def _draw_bust(ctx, kit, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#C62828"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    bob = 1.0 * math.sin(TAU * ph)
    # cổ trước (phía sau đầu), có bóng đổ dưới cằm
    _poly(ctx, [(-8, -40), (8, -40), (10, -12), (-10, -12)], skin, lw=1.5)
    _poly(ctx, [(2, -40), (8, -40), (10, -12), (4, -12)], shade(skin, 0.7), outline=False)
    # bóng đổ dưới thân lệch phải
    ctx.save(); ctx.translate(8, 98); ctx.scale(1, 0.1); ctx.arc(0, 0, 90, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.25); ctx.fill()
    ctx.save()
    _bust_path(ctx)
    _c(ctx, ARMOR); ctx.fill_preserve(); ctx.clip()
    ctx.rectangle(-80, -20, 80, 130); _c(ctx, mix(ARMOR, (1, 1, 1), 0.18)); ctx.fill()   # sáng trái
    ctx.rectangle(8, -20, 90, 130); _c(ctx, shade(ARMOR, 0.6), 0.55); ctx.fill()        # tối phải
    for i in range(6):
        y = 8 + i * 15
        _seg(ctx, (-80, y), (80, y), 1.5, shade(ARMOR, 0.55), outline=False)
        _seg(ctx, (-80, y + 1.6), (80, y + 1.6), 0.7, mix(ARMOR, (1, 1, 1), 0.3), outline=False)
    ctx.restore()
    _bust_path(ctx); ctx.set_line_width(2.5); _c(ctx, OUTLINE); ctx.stroke()
    # vai giáp: bán nguyệt ôm vai, tối bên phải
    _ell(ctx, -58, 2, 13, 9, mix(ARMOR, (1, 1, 1), 0.15), lw=1.8)
    _ell(ctx, 58, 2, 13, 9, shade(ARMOR, 0.7), lw=1.8)
    _seg(ctx, (-64, -2), (-52, 0), 1.2, GOLD, outline=False)
    _seg(ctx, (52, -2), (64, 0), 1.2, GOLD, outline=False)
    # viền cổ vàng, đai lưng da, khóa tròn
    _seg(ctx, (-22, -15), (22, -15), 3.0, GOLD, outline=False)
    _poly(ctx, [(-50, 56), (50, 56), (50, 64), (-50, 64)], LEATHER, lw=1.2)
    _circle(ctx, 0, 60, 4.2, GOLD, lw=1.2)
    # cổ áo cẩm
    _poly(ctx, [(-14, -16), (14, -16), (0, 14)], cloth, lw=1.5)
    _seg(ctx, (-14, -16), (0, 14), 1.6, GOLD, outline=False)
    _seg(ctx, (14, -16), (0, 14), 1.6, GOLD, outline=False)
    # đầu lớn, nghiêng nhẹ theo nhịp thở
    ctx.save()
    ctx.translate(0, -46 + bob)
    ctx.rotate(0.03 * math.sin(TAU * ph))
    ctx.scale(1.9, 1.9)
    _head(ctx, expr, mouth, kit)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
       view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
       expr: neutral | angry | determined | sad | shout | smile | fear
       mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    kit2 = dict(kit)
    kit2["mau_giap"] = ARMOR_HEX
    kit2["mu"] = "none"
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in VISEMES:
        mouth = "X"
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _draw_bust(ctx, kit2, ph, expr, mouth)
    else:
        _draw_full(ctx, kit2, anim, ph, expr, mouth)
    ctx.restore()
