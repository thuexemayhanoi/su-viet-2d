# -*- coding: utf-8 -*-
"""NV039 — Phùng An, con Phùng Hưng (khởi nghĩa, thế kỷ 8). Vẽ bằng cairo, kiểu cắt giấy.
Nguồn sáng chính từ trên-trái (buổi sáng). Khuôn mặt: mắt, lông mày, mũi, miệng, khăn đen; khẩu hình theo âm vị."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose, draw_human, draw_horse

_ARMED = [True]     # draw(..., armed=False): cảnh trong nhà / đời thường → vẽ không cầm vũ khí

META = {"id": "NV039", "ten": "Phùng An", "height": 0.85}

TAU = math.tau
INK = (0.12, 0.07, 0.05)
DARK_MOUTH = (0.22, 0.07, 0.06)
TEETH = (0.96, 0.94, 0.88)
LIP = (0.62, 0.28, 0.22)
TONGUE = (0.75, 0.3, 0.3)
LIGHT_DIR = (-0.6, -0.8)  # nguồn sáng chính: trên-trái

# Biểu cảm: (lông mày trong, lông mày ngoài, chiều cao mắt, độ cong miệng, độ nghiêng đầu)
EXPR = {
    "neutral":    (0.0, 0.0, 1.4, 0.0),
    "angry":      (1.6, -1.1, 0.6, -0.6),
    "determined": (0.9, 0.2, 0.9, 0.0),
    "sad":        (-1.6, 0.7, 1.2, -1.0),
    "shout":      (-1.2, -1.2, 1.7, 0.0),
    "smile":      (-0.2, -0.8, 0.5, 1.0),
    "fear":       (-2.0, -2.0, 2.0, 0.0),
}
TILT = {"neutral": 0, "angry": 2.5, "determined": 1.5, "sad": 5, "shout": -4, "smile": -2, "fear": -3}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, col, lw=1.0, ink=INK, alpha=1.0):
    rx, ry = max(rx, 0.05), max(ry, 0.05)
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, col, alpha)
    if lw > 0:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, ink)
        ctx.stroke()
    else:
        ctx.fill()


def _shadow(ctx, x, y, rx, ry):
    # bóng đổ lệch sang phải-dưới (nguồn sáng trên-trái), lõi đậm hơn
    for dx, sx, a in ((x + rx * 0.12, 1.0, 0.18), (x + rx * 0.08, 0.7, 0.18)):
        ctx.save()
        ctx.translate(dx, y)
        ctx.scale(rx * sx, ry)
        ctx.arc(0, 0, 1, 0, TAU)
        ctx.restore()
        ctx.set_source_rgba(0.0, 0.0, 0.0, a)
        ctx.fill()


def _xf(p, rot_deg):
    r = math.radians(rot_deg)
    x, y = p
    return (x * math.cos(r) - y * math.sin(r) - 10, x * math.sin(r) + y * math.cos(r))


def _eye(ctx, x, y, k, expr, young):
    _, _, ey, _ = EXPR[expr][:4]
    if expr == "smile":
        ctx.new_path()
        ctx.arc(x, y + 0.9 * k, 1.9 * k, math.pi * 1.2, math.pi * 1.8)
        ctx.set_line_width(max(1.0, 0.9 * k))
        _c(ctx, INK)
        ctx.stroke()
        return
    rx = (1.6 if young else 1.4) * k
    ry = ey * k
    _ell(ctx, x, y, rx, ry, (0.97, 0.95, 0.92), 0.8)
    ir = min(ry, rx) * 0.8
    _ell(ctx, x + 0.15 * k, y + 0.1 * k, ir, ir, INK, 0)
    _circle(ctx, x + 0.45 * k, y - 0.35 * k, 0.32 * k, (1, 1, 1), outline=False)
    # mí trên đậm
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, math.pi * 1.05, math.pi * 1.95)
    ctx.restore()
    ctx.set_line_width(max(1.0, 1.0 * k))
    _c(ctx, INK)
    ctx.stroke()
    if expr in ("angry", "determined"):  # mi mắt xếch
        off = -0.5 if expr == "determined" else -0.3
        _seg(ctx, (x - rx * 1.1, y + off * k - 0.6 * k), (x + rx * 1.1, y + off * k + 0.5 * k),
             max(1.2, 0.9 * k), INK, outline=False)


def _mouth(ctx, mx, my, k, expr, mouth):
    cv = EXPR[expr][3]
    if mouth == "X":  # ngậm: m, b, p
        if expr == "shout":
            _ell(ctx, mx, my, 2.0 * k, 2.8 * k, DARK_MOUTH, 1.0)
            _ell(ctx, mx, my + 1.3 * k, 1.2 * k, 0.9 * k, TONGUE, 0)
            return
        ctx.new_path()
        ctx.move_to(mx - 2.6 * k, my - cv * 0.6 * k)
        ctx.curve_to(mx - 1.3 * k, my + cv * 1.4 * k, mx + 1.3 * k, my + cv * 1.4 * k, mx + 2.6 * k, my - cv * 0.6 * k)
        ctx.set_line_width(max(1.0, 1.0 * k))
        _c(ctx, INK)
        ctx.stroke()
        _ell(ctx, mx, my + 1.3 * k + cv * 0.5 * k, 1.6 * k, 0.5 * k, LIP, 0, alpha=0.6)  # môi dưới
        return
    if mouth == "A":  # a, ă, â: mở rộng
        _ell(ctx, mx, my, 2.4 * k, 3.2 * k, DARK_MOUTH, 1.0)
        _ell(ctx, mx, my + 1.6 * k, 1.5 * k, 1.0 * k, TONGUE, 0)
        _ell(ctx, mx, my - 2.2 * k, 1.7 * k, 0.7 * k, TEETH, 0)
    elif mouth == "E":  # e, ê: mở vừa, dẹt
        _ell(ctx, mx, my, 3.0 * k, 1.9 * k, DARK_MOUTH, 1.0)
        _ell(ctx, mx, my + 0.9 * k, 1.8 * k, 0.6 * k, TONGUE, 0)
        _ell(ctx, mx, my - 1.4 * k, 2.2 * k, 0.6 * k, TEETH, 0)
    elif mouth == "I":  # i, y: cười mím, rất dẹt
        _ell(ctx, mx, my, 3.2 * k, 0.9 * k, DARK_MOUTH, 1.0)
        _ell(ctx, mx, my - 0.5 * k, 2.6 * k, 0.4 * k, TEETH, 0)
    elif mouth == "O":  # o, ô, ơ: tròn
        _ell(ctx, mx, my, 2.0 * k, 2.6 * k, LIP, 1.0)
        _ell(ctx, mx, my, 1.4 * k, 2.0 * k, DARK_MOUTH, 0)
    elif mouth == "U":  # u, ư: môi chu nhỏ
        _ell(ctx, mx, my, 1.3 * k, 1.6 * k, LIP, 1.0)
        _ell(ctx, mx, my, 0.7 * k, 1.0 * k, DARK_MOUTH, 0)
        _ell(ctx, mx - 0.5 * k, my - 0.6 * k, 0.4 * k, 0.4 * k, mix(LIP, (1, 1, 1), 0.4), 0)
    elif mouth == "F":  # ph, v: răng trên chạm môi dưới
        _poly(ctx, [(mx - 2.2 * k, my - 1.2 * k), (mx + 2.2 * k, my - 1.2 * k),
                    (mx + 2.2 * k, my + 0.2 * k), (mx - 2.2 * k, my + 0.2 * k)], TEETH, lw=0.8)
        _ell(ctx, mx, my + 1.0 * k, 2.1 * k, 1.1 * k, LIP, 1.0)


def _wrap(ctx, cx, cy, R, kit, ph):
    """Khăn đen quấn trán, nút và hai đuôi bay theo nhịp, viền màu kit."""
    cloth = (0.10, 0.09, 0.09)
    hi = (0.22, 0.20, 0.20)
    trim = hex2rgb(kit.get("mau_vien", "#FF7043"))
    edge = cy - 0.62 * R
    fl = math.sin(TAU * ph)
    # hai đuôi khăn (vẽ trước, nằm sau đầu)
    for i, (dy, ln) in enumerate(((0.05, 1.0), (0.45, 0.8))):
        x0, y0 = cx - R * 0.85, edge + dy * R
        x1, y1 = cx - R * (1.7 + 0.5 * ln), edge + (0.5 + 0.6 * i) * R + 0.12 * R * fl * (1 + i)
        ctx.new_path()
        ctx.move_to(x0, y0)
        ctx.curve_to(x0 - R * 0.5, y0 - 0.15 * R, x1 + R * 0.4, y1 - 0.4 * R, x1, y1)
        ctx.curve_to(x1 + R * 0.5, y1 + 0.1 * R, x0 - R * 0.3, y0 + 0.4 * R, x0 + R * 0.1, y0 + 0.35 * R)
        ctx.close_path()
        _c(ctx, cloth if i == 0 else shade(cloth, 1.4))
        ctx.fill_preserve()
        ctx.set_line_width(1.2)
        _c(ctx, INK)
        ctx.stroke()
    _circle(ctx, cx - R * 0.88, edge + 0.2 * R, 0.2 * R, hi, lw=1.0)  # nút khăn
    ctx.save()
    ctx.new_path()
    ctx.arc(cx, cy, R + 2.0, 0, TAU)
    ctx.clip()
    ctx.rectangle(cx - 2 * R, cy - 2 * R, 4 * R, edge - (cy - 2 * R))
    _c(ctx, cloth)
    ctx.fill()
    # sáng trên-trái, tối bên phải
    ctx.arc(cx + 0.9 * R, cy - 0.3 * R, 0.7 * R, 0, TAU)
    ctx.rectangle(cx - 2 * R, cy - 2 * R, 4 * R, edge - (cy - 2 * R))
    ctx.clip()
    _c(ctx, (0.04, 0.04, 0.04), 0.6)
    ctx.paint()
    ctx.restore()
    _seg(ctx, (cx - R * 0.95, edge + 0.05 * R), (cx + R * 0.95, edge + 0.05 * R), max(1.0, 0.13 * R), trim, outline=False)


def _face_path(ctx, cx, cy, R):
    ctx.new_path()
    ctx.arc(cx, cy, R, math.pi, TAU)
    ctx.curve_to(cx + R, cy + 0.65 * R, cx + 0.5 * R, cy + 1.12 * R, cx + 0.05 * R, cy + 1.14 * R)
    ctx.curve_to(cx - 0.55 * R, cy + 1.1 * R, cx - R, cy + 0.65 * R, cx - R, cy)
    ctx.close_path()


def _head(ctx, cx, cy, R, kit, expr, mouth, skin, young=True, ph=0.0):
    k = R / 10.0
    _circle(ctx, cx - R * 0.95, cy + 0.35 * R, 0.24 * R, shade(skin, 0.9), lw=1.0)  # tai
    _wrap_tail_first = True
    _wrap(ctx, cx, cy, R, kit, ph)
    _face_path(ctx, cx, cy, R)
    ctx.save()
    ctx.clip_preserve()
    _c(ctx, shade(skin, 0.74))
    ctx.paint()
    _c(ctx, skin)
    ctx.arc(cx - 0.24 * R, cy - 0.22 * R, 1.1 * R, 0, TAU)
    ctx.fill()
    _ell(ctx, cx + 0.62 * R, cy + 0.4 * R, 0.4 * R, 0.5 * R, shade(skin, 0.7), 0, alpha=0.35)  # má tối
    _ell(ctx, cx - 0.45 * R, cy + 0.25 * R, 0.22 * R, 0.16 * R, mix(skin, (1, 0.8, 0.6), 0.5), 0, alpha=0.4)
    # bóng khăn đổ xuống trán
    ctx.rectangle(cx - 2 * R, cy - 0.64 * R, 4 * R, 0.2 * R)
    _c(ctx, (0, 0, 0), 0.22)
    ctx.fill()
    ctx.restore()
    _face_path(ctx, cx, cy, R)
    ctx.set_line_width(1.6)
    _c(ctx, INK)
    ctx.stroke()
    # khăn đè lên phần đỉnh đầu
    _wrap_top = True
    ctx.save()
    _face_path(ctx, cx, cy, R)
    ctx.clip()
    ctx.rectangle(cx - 2 * R, cy - 2 * R, 4 * R, (cy - 0.62 * R) - (cy - 2 * R))
    _c(ctx, (0.10, 0.09, 0.09))
    ctx.fill()
    ctx.restore()
    trim = hex2rgb(kit.get("mau_vien", "#FF7043"))
    _seg(ctx, (cx - R * 0.95, cy - 0.57 * R), (cx + R * 0.95, cy - 0.57 * R), max(1.0, 0.13 * R), trim, outline=False)

    ink_soft = mix(skin, INK, 0.55)
    ey_y = cy - 1.2 * k
    lx, rx_ = cx - 2.8 * k, cx + 3.6 * k
    if expr == "smile":
        _circle(ctx, cx - 4.2 * k, cy + 3.0 * k, 1.1 * k, mix(skin, (0.85, 0.35, 0.3), 0.4), outline=False)
    _eye(ctx, lx, ey_y, k, expr, young)
    _eye(ctx, rx_, ey_y, k, expr, young)
    inn, out = EXPR[expr][0], EXPR[expr][1]
    bw = max(1.0, 1.5 * k)
    by = cy - 3.7 * k
    _seg(ctx, (lx - 1.7 * k, by + out * k), (lx + 1.2 * k, by + inn * k), bw, INK, outline=False)
    _seg(ctx, (rx_ + 1.7 * k, by + out * k), (rx_ - 1.2 * k, by + inn * k), bw, INK, outline=False)
    # mũi: sống, cánh mũi, điểm sáng
    _seg(ctx, (cx + 1.2 * k, cy - 0.5 * k), (cx + 2.6 * k, cy + 2.2 * k), max(0.8, 0.9 * k), ink_soft, outline=False)
    _seg(ctx, (cx + 1.4 * k, cy + 2.7 * k), (cx + 2.9 * k, cy + 2.5 * k), max(0.8, 0.7 * k), ink_soft, outline=False)
    _circle(ctx, cx + 0.5 * k, cy + 0.6 * k, 0.5 * k, mix(skin, (1, 1, 1), 0.35), outline=False)
    # ria mép mỏng của chàng trai trẻ
    ctx.new_path()
    ctx.move_to(cx - 2.2 * k, cy + 4.1 * k)
    ctx.curve_to(cx, cy + 3.3 * k, cx + 2.6 * k, cy + 3.5 * k, cx + 5.0 * k, cy + 4.2 * k)
    ctx.curve_to(cx + 2.6 * k, cy + 4.3 * k, cx, cy + 4.3 * k, cx - 2.2 * k, cy + 4.1 * k)
    _c(ctx, INK, 0.6)
    ctx.fill()
    _mouth(ctx, cx + 1.8 * k, cy + 6.3 * k, k, expr, mouth)


def _full(ctx, kit, anim, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    ctx.save()
    if anim in ("die", "dead"):
        _shadow(ctx, 0, 0, 80, 9)
        ctx.save()
        ctx.scale(META["height"], META["height"])
        draw_human(ctx, kit, ("sword_shield" if _ARMED[0] else "civilian"), anim, ph, 1.0)
        p = pose(anim, ph, "slash")
        hip = (0, -50 - p["bob"])
        sh = _pt(hip, 180 + p["lean"], 30)
        hd = _pt(sh, 180 + p["lean"], 12)
        if p["rot"]:
            hd = _xf(hd, p["rot"])
        _head(ctx, hd[0], hd[1], 9.5, kit, expr, mouth, skin, ph=ph)
        ctx.restore()
    else:
        _shadow(ctx, 0, 0, 150, 16)
        draw_horse(ctx, kit, anim=anim, ph=ph, rider_unit="sword_shield")
        run = anim in ("run", "attack")
        bob = (6 if run else 2) * abs(math.sin(TAU * ph))
        p = pose("attack" if anim == "attack" else "idle", ph, "slash")
        hip = (0, -28)
        sh = _pt(hip, 180 + p["lean"], 30)
        hd = _pt(sh, 180 + p["lean"], 12)
        _head(ctx, -4 + hd[0], -70 - bob + hd[1], 9.5, kit, expr, mouth, skin, ph=ph * (2 if run else 1))
    ctx.restore()


def _bust(ctx, kit, expr, mouth, ph):
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    cloth = hex2rgb(kit.get("mau_ao", "#4E342E"))
    armor = hex2rgb(kit.get("mau_giap", "#3E2723"))
    trim = hex2rgb(kit.get("mau_vien", "#FF7043"))
    s = math.sin(TAU * ph)
    breath = 0.8 * s
    ctx.save()
    # vai áo vải thô: tròn vai, bên phải tối (nguồn sáng trên-trái)
    body = [(-66, 70), (-63, -8), (-54, -24), (-38, -34), (-14, -40), (14, -40), (38, -34), (54, -24), (63, -8), (66, 70)]
    _poly(ctx, body, cloth, lw=2.2)
    _poly(ctx, [(14, -40), (38, -34), (54, -24), (63, -8), (66, 70), (22, 70), (26, -20)], shade(cloth, 0.7), outline=False)
    _seg(ctx, (-62, -6), (-53, -22), 2.5, mix(cloth, (1, 0.9, 0.8), 0.35), outline=False)  # viền sáng bên trái
    _seg(ctx, (-53, -22), (-38, -32), 2.5, mix(cloth, (1, 0.9, 0.8), 0.35), outline=False)
    # cổ, bóng cằm
    _poly(ctx, [(-14, -44), (14, -44), (17, -26), (-17, -26)], shade(skin, 0.85), lw=1.6)
    _poly(ctx, [(-16, -34), (16, -34), (17, -26), (-17, -26)], shade(skin, 0.55), outline=False)
    # yếm giáp da
    _poly(ctx, [(-30, -30), (30, -30), (34, 22 + breath), (-34, 22 + breath)], armor, lw=1.8)
    _poly(ctx, [(10, -30), (30, -30), (34, 22 + breath), (14, 22 + breath)], shade(armor, 0.7), outline=False)
    _seg(ctx, (-30, -28), (30, -28), 2.5, trim, outline=False)
    _seg(ctx, (-32, 8 + breath), (32, 8 + breath), 1.2, shade(armor, 0.7), outline=False)
    _seg(ctx, (-40, -36), (-14, -40), 3, trim, outline=False)
    _seg(ctx, (14, -40), (40, -36), 3, trim, outline=False)
    # bóng đầu đổ xuống ngực
    _ell(ctx, 6, -26, 24, 7, (0, 0, 0), 0, alpha=0.28)
    # đầu nghiêng nhẹ theo biểu cảm
    ctx.save()
    ctx.translate(2, -34)
    ctx.rotate(math.radians(TILT[expr] + 0.8 * math.sin(TAU * ph + 1.0)))
    ctx.translate(-2, 34)
    _head(ctx, 2, -64 + breath * 0.5, 29, kit, expr, mouth, skin, ph=ph)
    ctx.restore()
    ctx.restore()


def _draw_impl(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc ở giữa ngực, đầu cao khoảng 60 đơn vị.
    expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    kit = kit or {}
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in ("X", "A", "E", "I", "O", "U", "F"):
        mouth = "X"
    if view == "bust":
        _bust(ctx, kit, expr, mouth, ph)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", armed=True):
    """như _draw_impl; armed=False: cất vũ khí (cảnh trong nhà, đời thường)."""
    _ARMED[0] = bool(armed)
    try:
        return _draw_impl(ctx, kit, anim, ph, view, expr, mouth)
    finally:
        _ARMED[0] = True
