# -*- coding: utf-8 -*-
"""NV039 — Phùng An, con Phùng Hưng (khởi nghĩa, thế kỷ 8). Vẽ bằng cairo, kiểu cắt giấy.
Nguồn sáng chính từ trên-trái (buổi sáng). Khuôn mặt: mắt, lông mày, mũi, miệng, khăn đen; khẩu hình theo âm vị."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose, draw_human, draw_horse

META = {"id": "NV039", "ten": "Phùng An", "height": 0.85}

TAU = math.tau
INK = (0.12, 0.07, 0.05)
DARK_MOUTH = (0.22, 0.07, 0.06)
TEETH = (0.96, 0.94, 0.88)
LIP = (0.62, 0.28, 0.22)
LIGHT_DIR = (-0.6, -0.8)  # nguồn sáng chính: trên-trái

# Biểu cảm: (lông mày trong, lông mày ngoài, chiều cao mắt, độ cong miệng)
EXPR = {
    "neutral":    (0.0, 0.0, 1.4, 0.0),
    "angry":      (1.6, -1.1, 0.6, -0.6),
    "determined": (0.9, 0.2, 0.9, 0.0),
    "sad":        (-1.6, 0.7, 1.2, -1.0),
    "shout":      (-1.2, -1.2, 1.7, 0.0),
    "smile":      (-0.2, -0.8, 0.5, 1.0),
    "fear":       (-2.0, -2.0, 2.0, 0.0),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, col, lw=1.0, ink=INK):
    rx, ry = max(rx, 0.05), max(ry, 0.05)
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, col)
    if lw > 0:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, ink)
        ctx.stroke()
    else:
        ctx.fill()


def _shadow(ctx, x, y, rx, ry):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.0, 0.0, 0.0, 0.25)
    ctx.fill()


def _xf(p, rot_deg):
    """Chuyển điểm trong khung người sang khung sau khi draw_human xoay ngã (translate(-10,0) rồi rotate)."""
    r = math.radians(rot_deg)
    x, y = p
    return (x * math.cos(r) - y * math.sin(r) - 10, x * math.sin(r) + y * math.cos(r))


def _eye(ctx, x, y, k, expr, young):
    _, _, ey, _ = EXPR[expr]
    if expr == "smile":
        ctx.new_path()
        ctx.arc(x, y + 0.9 * k, 1.9 * k, math.pi * 1.2, math.pi * 1.8)
        ctx.set_line_width(max(1.0, 0.8 * k))
        _c(ctx, INK)
        ctx.stroke()
        return
    rx = (1.6 if young else 1.4) * k
    ry = ey * k
    _ell(ctx, x, y, rx, ry, (0.97, 0.95, 0.92), 0.8)
    ir = min(ry, rx) * 0.8
    _ell(ctx, x + 0.15 * k, y + 0.1 * k, ir, ir, INK, 0)
    _circle(ctx, x + 0.45 * k, y - 0.35 * k, 0.32 * k, (1, 1, 1), outline=False)
    if expr in ("angry", "determined"):  # mi mắt xếch
        off = -0.5 if expr == "determined" else -0.3
        _seg(ctx, (x - rx * 1.1, y + off * k - 0.6 * k), (x + rx * 1.1, y + off * k + 0.5 * k),
             max(1.2, 0.9 * k), INK, outline=False)


def _mouth(ctx, mx, my, k, expr, mouth):
    cv = EXPR[expr][3]
    if mouth == "X":  # ngậm: m, b, p
        if expr == "shout":
            _ell(ctx, mx, my, 2.0 * k, 2.8 * k, DARK_MOUTH, 1.0)
            return
        ctx.new_path()
        ctx.move_to(mx - 2.6 * k, my - cv * 0.6 * k)
        ctx.curve_to(mx - 1.3 * k, my + cv * 1.4 * k, mx + 1.3 * k, my + cv * 1.4 * k, mx + 2.6 * k, my - cv * 0.6 * k)
        ctx.set_line_width(max(1.0, 1.0 * k))
        _c(ctx, INK)
        ctx.stroke()
        return
    th = max(0.6, 0.4 * k)
    if mouth == "A":  # a, ă, â: mở rộng
        _ell(ctx, mx, my, 2.4 * k, 3.2 * k, DARK_MOUTH, 1.0)
        _ell(ctx, mx, my - 2.2 * k, 1.7 * k, 0.7 * k, TEETH, 0)
    elif mouth == "E":  # e, ê: mở vừa, dẹt
        _ell(ctx, mx, my, 3.0 * k, 1.9 * k, DARK_MOUTH, 1.0)
        _ell(ctx, mx, my - 1.4 * k, 2.2 * k, 0.6 * k, TEETH, 0)
    elif mouth == "I":  # i, y: cười mím, rất dẹt
        _ell(ctx, mx, my, 3.2 * k, 0.9 * k, DARK_MOUTH, 1.0)
        _ell(ctx, mx, my - 0.5 * k, 2.6 * k, 0.4 * k, TEETH, 0)
    elif mouth == "O":  # o, ô, ơ: tròn
        _ell(ctx, mx, my, 2.0 * k, 2.6 * k, LIP, 1.0)
        _ell(ctx, mx, my, 1.4 * k, 2.0 * k, DARK_MOUTH, 0)
    elif mouth == "U":  # u, ư: môi chu nhỏ
        _ell(ctx, mx, my, 1.4 * k, 1.7 * k, LIP, 1.0)
        _ell(ctx, mx, my, 0.8 * k, 1.1 * k, DARK_MOUTH, 0)
    elif mouth == "F":  # ph, v: răng trên chạm môi dưới
        _poly(ctx, [(mx - 2.2 * k, my - 1.2 * k), (mx + 2.2 * k, my - 1.2 * k),
                    (mx + 2.2 * k, my + 0.2 * k), (mx - 2.2 * k, my + 0.2 * k)], TEETH, lw=0.8)
        _ell(ctx, mx, my + 1.0 * k, 2.1 * k, 1.1 * k, LIP, 1.0)
    _ = th


def _wrap(ctx, cx, cy, R, kit):
    """Khăn đen (mu=headwrap), dải viền màu kit."""
    cloth = (0.10, 0.09, 0.09)
    trim = hex2rgb(kit.get("mau_vien", "#FF7043"))
    edge = cy - 0.62 * R
    ctx.save()
    ctx.new_path()
    ctx.arc(cx, cy, R + 2.5, 0, TAU)
    ctx.clip()
    ctx.rectangle(cx - 2 * R, cy - 2 * R, 4 * R, edge - (cy - 2 * R))
    _c(ctx, cloth)
    ctx.fill()
    ctx.restore()
    # đuôi khăn bay về sau (bên trái)
    _poly(ctx, [(cx - R * 0.9, edge), (cx - R * 1.8, edge + 0.3 * R), (cx - R * 1.6, edge + 1.2 * R),
                (cx - R * 0.8, edge + 0.2 * R)], cloth, lw=1.2)
    _seg(ctx, (cx - R * 0.95, edge + 0.05 * R), (cx + R * 0.9, edge + 0.05 * R), max(1.0, 0.12 * R), trim, outline=False)


def _head(ctx, cx, cy, R, kit, expr, mouth, skin, young=True):
    k = R / 10.0
    # tai
    _circle(ctx, cx - R * 0.92, cy + 0.4 * R, 0.24 * R, shade(skin, 0.9), lw=1.0)
    # mặt: bóng phía dưới-phải theo nguồn sáng trên-trái
    ctx.save()
    ctx.new_path()
    ctx.arc(cx, cy, R, 0, TAU)
    ctx.clip()
    _c(ctx, shade(skin, 0.78))
    ctx.paint()
    _c(ctx, skin)
    ctx.arc(cx - 0.22 * R, cy - 0.25 * R, 1.12 * R, 0, TAU)
    ctx.fill()
    ctx.restore()
    ctx.new_path()
    ctx.arc(cx, cy, R, 0, TAU)
    ctx.set_line_width(1.6)
    _c(ctx, INK)
    ctx.stroke()
    _wrap(ctx, cx, cy, R, kit)

    ink_soft = mix(skin, INK, 0.55)
    ey_y = cy - 1.2 * k
    lx, rx_ = cx - 2.8 * k, cx + 3.6 * k
    if expr == "smile":
        _circle(ctx, cx - 4.2 * k, cy + 3.0 * k, 1.1 * k, mix(skin, (0.85, 0.35, 0.3), 0.4), outline=False)
    _eye(ctx, lx, ey_y, k, expr, young)
    _eye(ctx, rx_, ey_y, k, expr, young)
    # lông mày
    inn, out, _, _ = EXPR[expr]
    bw = max(1.0, 1.4 * k)
    by = cy - 3.6 * k
    _seg(ctx, (lx - 1.6 * k, by + out * k), (lx + 1.2 * k, by + inn * k), bw, INK, outline=False)
    _seg(ctx, (rx_ + 1.6 * k, by + out * k), (rx_ - 1.2 * k, by + inn * k), bw, INK, outline=False)
    # mũi
    _seg(ctx, (cx + 1.2 * k, cy - 0.5 * k), (cx + 2.6 * k, cy + 2.2 * k), max(0.8, 0.9 * k), ink_soft, outline=False)
    _seg(ctx, (cx + 1.4 * k, cy + 2.7 * k), (cx + 2.9 * k, cy + 2.5 * k), max(0.8, 0.7 * k), ink_soft, outline=False)
    # miệng
    _mouth(ctx, cx + 1.8 * k, cy + 6.0 * k, k, expr, mouth)


def _full(ctx, kit, anim, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    ctx.save()
    if anim in ("die", "dead"):
        _shadow(ctx, 0, 0, 80, 9)
        ctx.save()
        ctx.scale(META["height"], META["height"])
        draw_human(ctx, kit, "sword_shield", anim, ph, 1.0)
        p = pose(anim, ph, "slash")
        hip = (0, -50 - p["bob"])
        sh = _pt(hip, 180 + p["lean"], 30)
        hd = _pt(sh, 180 + p["lean"], 12)
        if p["rot"]:
            hd = _xf(hd, p["rot"])
        _head(ctx, hd[0], hd[1], 9.5, kit, expr, mouth, skin)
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
        # khung ngựa: người cưỡi đặt tại translate(-4, -70-bob)
        _head(ctx, -4 + hd[0], -70 - bob + hd[1], 9.5, kit, expr, mouth, skin)
    ctx.restore()


def _bust(ctx, kit, expr, mouth, ph):
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    cloth = hex2rgb(kit.get("mau_ao", "#4E342E"))
    armor = hex2rgb(kit.get("mau_giap", "#3E2723"))
    trim = hex2rgb(kit.get("mau_vien", "#FF7043"))
    breath = 0.6 * math.sin(TAU * ph)
    ctx.save()
    # vai áo vải thô (ánh sáng từ trái: bên phải tối hơn)
    body = [(-64, 70), (-60, -18), (-38, -34), (-14, -40), (14, -40), (38, -34), (60, -18), (64, 70)]
    _poly(ctx, body, cloth, lw=2.2)
    _poly(ctx, [(14, -40), (38, -34), (60, -18), (64, 70), (22, 70), (26, -20)], shade(cloth, 0.72), outline=False)
    # cổ và bóng cằm
    _poly(ctx, [(-14, -42), (14, -42), (16, -26), (-16, -26)], shade(skin, 0.85), lw=1.6)
    _poly(ctx, [(-16, -30), (16, -30), (16, -24), (-16, -24)], shade(skin, 0.6), outline=False)
    # yếm giáp da (mau_giap) và viền kit
    _poly(ctx, [(-30, -30), (30, -30), (34, 22 + breath), (-34, 22 + breath)], armor, lw=1.8)
    _seg(ctx, (-30, -28), (30, -28), 2.5, trim, outline=False)
    _seg(ctx, (-32, 8 + breath), (32, 8 + breath), 1.2, shade(armor, 0.7), outline=False)
    _seg(ctx, (-40, -36), (-14, -40), 3, trim, outline=False)
    _seg(ctx, (14, -40), (40, -36), 3, trim, outline=False)
    _head(ctx, 2, -62 + breath * 0.5, 27, kit, expr, mouth, skin)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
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


# ------------------------------------------------------------------ tự kiểm tra thủ công (không đọc file, không mạng)
if __name__ == "__main__":
    import cairo
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 900, 600)
    ctx = cairo.Context(surf)
    KIT = {"id": "K08", "mu": "headwrap", "khien": "rattan_round", "mau_ao": "#4E342E", "mau_giap": "#3E2723",
           "mau_vien": "#FF7043", "mau_da": "#B07A4F", "mau_co": "#3E2723"}
    ctx.set_source_rgb(0.93, 0.9, 0.82)
    ctx.paint()
    ctx.translate(300, 480)
    draw(ctx, KIT, "attack", 0.4, "full")
    ctx.translate(-300, 0)
    surf.write_to_png("nv039_check.png")
