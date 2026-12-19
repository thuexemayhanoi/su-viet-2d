# -*- coding: utf-8 -*-
"""NV061 – Đinh Tiên Hoàng (Đinh Bộ Lĩnh), cắt giấy 2D bằng pycairo.

Quy ước: view="full" gốc ở điểm chạm đất, 100 đơn vị = 1,8 m, quay mặt sang phải.
view="bust" gốc giữa ngực, đầu cao khoảng 60 đơn vị.
Ánh sáng: nguồn chính từ phía trên-trái, mặt phải của khối tối đi.
Không chữ Latin trên trang phục, không máu."""
import math
from engine.rig import pose, _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV061", "ten": "Đinh Tiên Hoàng (Đinh Bộ Lĩnh)", "height": 1.0}

TAU = math.tau
ARMOR = hex2rgb("#A93226")          # giáp đỏ (mau của nhân vật)
IRON = (0.78, 0.78, 0.80)
WOOD = (0.32, 0.20, 0.10)
HAIR = (0.08, 0.06, 0.05)
DARK = (0.12, 0.07, 0.05)
LIP = (0.52, 0.24, 0.20)
LIT = (0.10, 0.04, 0.03)            # màu bóng phía khuất sáng
SHADOW_A = 0.22
CAST_A = 0.30                        # bóng đổ dưới mũ và cằm


# ---------------------------------------------------------------- tiện ích nội bộ
def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ln(ctx, pts, w, col, cap=1):
    ctx.set_line_cap(cap)
    ctx.set_line_width(w)
    _c(ctx, col)
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.stroke()


def _clip_shade(ctx, pts, a):
    """Phủ bóng tối lên phần x > 2 (hệ cục bộ) của một hình đã cho."""
    ctx.save()
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    ctx.clip()
    ctx.rectangle(2, -400, 400, 600)
    _c(ctx, LIT, a)
    ctx.fill()
    ctx.restore()


def _lit_poly(ctx, pts):
    _clip_shade(ctx, pts, SHADOW_A)


def _lit_circle(ctx, x, y, r):
    ctx.save()
    ctx.arc(x, y, r, 0, TAU)
    ctx.clip()
    ctx.rectangle(x + r * 0.15, y - r, r * 2, r * 2)
    _c(ctx, LIT, SHADOW_A)
    ctx.fill()
    ctx.restore()


def _colors(kit):
    return {
        "gold": hex2rgb(kit.get("mau_vien", "#FFEB3B")),
        "tunic": hex2rgb(kit.get("mau_ao", "#B26A00")),
        "skin": hex2rgb(kit.get("mau_da", "#C68E5A")),
        "flag": hex2rgb(kit.get("mau_co", "#E65100")),
        "bronze": hex2rgb(kit.get("mau_giap", "#6D4C41")),
    }


# ---------------------------------------------------------------- khuôn mặt (hệ cơ sở r = 20)
def _brows(ctx, expr, b):
    # b = hệ số đọc nhỏ: >1 thì nét dày hơn để nhận biểu cảm ở cỡ nhỏ
    table = {
        "neutral": ((0, -7), (6, -7), (7, -7), (13, -7)),
        "angry": ((0, -9), (6, -5.5), (7, -5.5), (13, -9)),
        "determined": ((0, -6.5), (6, -6.5), (7, -6.5), (13, -6.5)),
        "sad": ((0, -7), (6, -10.5), (7, -10.5), (13, -7)),
        "fear": ((0, -10), (6, -11.5), (7, -11.5), (13, -10)),
        "shout": ((0, -11), (6, -12.5), (7, -12.5), (13, -11)),
        "smile": ((0, -8), (6, -8.5), (7, -8.5), (13, -8)),
    }
    a, bb, c, d = table.get(expr, table["neutral"])
    w = (2.4 if expr == "determined" else 1.8) * b
    _ln(ctx, [a, bb], w, DARK)
    _ln(ctx, [c, d], w, DARK)


def _eye(ctx, ex, ey, expr, skin, b):
    if expr == "smile":
        ctx.move_to(ex - 2.6, ey + 0.6)
        ctx.curve_to(ex - 1.3, ey - 2.3, ex + 1.3, ey - 2.3, ex + 2.6, ey + 0.6)
        ctx.set_line_width(1.3 * b); _c(ctx, DARK); ctx.stroke()
        return
    rx, ry = (3.0, 2.7) if expr in ("fear", "shout") else (2.6, 1.9)
    rx, ry = rx * b, ry * b
    ctx.save(); ctx.translate(ex, ey); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, (0.96, 0.94, 0.90)); ctx.fill_preserve()
    ctx.set_line_width(0.5 * b); _c(ctx, OUTLINE); ctx.stroke()
    px = 0.0 if expr == "fear" else 0.5 * b
    _circle(ctx, ex + px, ey + 0.2 * b, 1.3 * b, (0.06, 0.04, 0.03), outline=False)
    lid = {"angry": 1.5, "determined": 1.2, "sad": 1.0, "neutral": 0.4}.get(expr, 0.0) * b
    if lid:
        # mí trên che một phần; mép trong thấp hơn (giận) hoặc mép ngoài thấp (buồn)
        la, lb = (lid * 0.6, lid * 1.4) if expr == "angry" else (lid * 1.5, lid * 0.4)
        top = ey - ry
        _poly(ctx, [(ex - rx - 1, top - 1), (ex + rx + 1, top - 1), (ex + rx + 1, top + lb),
                    (ex - rx - 1, top + la)], skin, outline=False)
        _ln(ctx, [(ex - rx, top + la), (ex + rx, top + lb)], 0.9 * b, DARK)


def _mouth(ctx, v, expr):
    cx, cy = 11.0, 12.0
    cd = {"smile": -1.6, "sad": 1.4, "angry": 0.6, "fear": 0.5, "determined": 0.2}.get(expr, 0.0)
    lipw = 0.9
    if v == "X":           # ngậm: m, b, p
        ctx.move_to(6.5, cy + cd)
        ctx.curve_to(9, cy + 1.2, 13.5, cy + 1.2, 16, cy + cd)
        ctx.set_line_width(1.5); _c(ctx, LIP); ctx.stroke()
    elif v == "A":         # a, ă, â
        ctx.save(); ctx.translate(cx, cy + 0.5); ctx.scale(3.4, 4.6); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _c(ctx, (0.22, 0.05, 0.05)); ctx.fill_preserve()
        ctx.set_line_width(lipw); _c(ctx, LIP); ctx.stroke()
        _circle(ctx, cx, cy + 2.6, 2.1, (0.75, 0.35, 0.35), outline=False)
    elif v == "E":         # e, ê
        ctx.save(); ctx.translate(cx, cy); ctx.scale(4.6, 2.4); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _c(ctx, (0.22, 0.05, 0.05)); ctx.fill_preserve()
        ctx.set_line_width(lipw); _c(ctx, LIP); ctx.stroke()
    elif v == "I":         # i, y: khe ngang, khóe kéo
        ctx.save(); ctx.translate(cx, cy + cd * 0.5); ctx.scale(4.4, 1.0); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _c(ctx, (0.22, 0.05, 0.05)); ctx.fill_preserve()
        ctx.set_line_width(lipw); _c(ctx, LIP); ctx.stroke()
    elif v == "O":         # o, ô, ơ: tròn vừa
        _circle(ctx, cx, cy, 2.7, (0.22, 0.05, 0.05), outline=False)
        ctx.arc(cx, cy, 2.7, 0, TAU); ctx.set_line_width(0.9); _c(ctx, LIP); ctx.stroke()
    elif v == "U":         # u, ư: môi chu ra
        ctx.save(); ctx.translate(cx, cy); ctx.scale(2.2, 2.4); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _c(ctx, LIP); ctx.fill_preserve(); ctx.set_line_width(0.8); _c(ctx, OUTLINE); ctx.stroke()
        _circle(ctx, cx, cy, 1.1, (0.16, 0.04, 0.04), outline=False)
    elif v == "F":         # ph, v: răng trên chạm môi dưới
        _poly(ctx, [(7.5, cy - 1.8), (14.5, cy - 1.8), (14.5, cy - 0.6), (7.5, cy - 0.6)], (0.96, 0.95, 0.90), outline=False)
        ctx.save(); ctx.translate(cx, cy + 0.6); ctx.scale(3.4, 1.3); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _c(ctx, LIP); ctx.fill_preserve(); ctx.set_line_width(0.8); _c(ctx, OUTLINE); ctx.stroke()
    else:
        _mouth(ctx, "X", expr)


def _hair_back(ctx, clr):
    """Tóc mai và tóc gáy lộ dưới mũ (đặc trưng nhân vật, khác lính thường)."""
    _poly(ctx, [(-19, -8), (-14, -12), (-9, -5), (-12, 6), (-18, 8)], HAIR, lw=1.0)
    _poly(ctx, [(-8, -13), (-3, -17), (4, -16), (-2, -10)], HAIR, outline=False)


def _face(ctx, hx, hy, s, kit, expr, mouth, ph, clr):
    """Vẽ đầu (mặt + râu + mũ) tại (hx, hy), s = bán kính/20.
    s < 0.6 là chế độ đọc nhỏ: nét và mắt được phóng lên để biểu cảm vẫn đọc được."""
    b = 1.0 if s >= 0.6 else 1.7
    ctx.save()
    ctx.translate(hx, hy)
    ctx.scale(s, s)
    skin = clr["skin"]
    _hair_back(ctx, clr)
    _circle(ctx, 0, 0, 20, skin)
    _lit_circle(ctx, 0, 0, 20)
    # bóng dưới mũ đổ xuống trán
    ctx.save(); ctx.arc(0, 0, 20, 0, TAU); ctx.clip()
    _poly(ctx, [(-20, -20), (20, -20), (20, -9), (-20, -9)], LIT, outline=False)
    ctx.restore()
    # tai
    _circle(ctx, -3.5, 3, 3.2, shade(skin, 0.85), lw=1.0)
    # mắt, lông mày
    _eye(ctx, 3, -2, expr, skin, b)
    _eye(ctx, 10, -2, expr, skin, b)
    _brows(ctx, expr, b)
    # sống mũi và đầu mũi
    _ln(ctx, [(12, 0), (15, 6.5), (12.2, 8)], 1.1 * b, shade(skin, 0.6))
    # râu hàm: chỉ dưới cằm để không đè lên miệng
    _poly(ctx, [(-4, 14), (4, 17), (13, 18), (16, 21), (9, 25), (-2, 22)], HAIR, lw=1.2)
    # ria mép nằm trên khóe miệng
    _poly(ctx, [(7.5, 9.0), (15.5, 8.0), (15.5, 9.6), (7.5, 10.2)], HAIR, outline=False)
    _mouth(ctx, mouth, expr)
    _helmet(ctx, kit, expr, ph, clr)
    ctx.restore()


def _helmet(ctx, kit, expr, ph, clr):
    bronze = mix(clr["gold"], (0.55, 0.35, 0.10), 0.5)
    sway = math.sin(TAU * ph) * 2
    for i in range(5):
        x0 = -5 + i * 2.5
        _ln(ctx, [(x0, -30), (x0 - 10 - i * 1.2, -24 + sway * (0.6 + i * 0.1))], 2.2, ARMOR)
    ctx.arc(0, -12, 21, math.pi, TAU)
    ctx.close_path()
    _c(ctx, bronze); ctx.fill_preserve()
    ctx.set_line_width(1.6); _c(ctx, OUTLINE); ctx.stroke()
    _lit_poly(ctx, [(-21, -12), (0, -33), (21, -12)])
    _poly(ctx, [(-22, -12), (22, -12), (20, -15), (-20, -15)], shade(clr["gold"], 0.85), lw=1.2)


# ---------------------------------------------------------------- toàn thân
def _sword(ctx, hand, ang, gold):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    tip = (hand[0] + d[0] * 44, hand[1] + d[1] * 44)
    _ln(ctx, [(hand[0] - d[0] * 8, hand[1] - d[1] * 8), hand], 2.6, WOOD)
    g0 = (hand[0] + n[0] * 6, hand[1] + n[1] * 6)
    g1 = (hand[0] - n[0] * 6, hand[1] - n[1] * 6)
    _seg(ctx, g0, g1, 2.4, gold)
    _seg(ctx, hand, tip, 2.8, IRON)
    _ln(ctx, [(hand[0] + d[0] * 30 + n[0] * 0.8, hand[1] + d[1] * 30 + n[1] * 0.8), tip], 0.8, (0.95, 0.95, 0.97))


def _standard(ctx, kit, ph, clr):
    """Cờ lau: cột gỗ cắm đất, lá cờ đỏ cam, tua vàng rủ."""
    x = -58
    _seg(ctx, (x, 0), (x, -190), 3.2, WOOD)
    sw = math.sin(TAU * ph) * 5
    top = -186
    pts = [(x, top), (x + 36, top + 6 + sw), (x + 34, top + 56 + sw), (x, top + 60)]
    _poly(ctx, pts, clr["flag"], lw=1.6)
    _lit_poly(ctx, pts)
    for i in range(7):
        fx = x + 3 + i * 5
        _ln(ctx, [(fx, top + 60), (fx + sw * 0.3, top + 72 + (i % 2) * 4)], 1.4, clr["gold"], cap=1)
    _circle(ctx, x, top - 4, 2.6, clr["gold"], lw=1.0)


def _full(ctx, kit, anim, ph, expr, mouth, clr):
    p = pose(anim, ph, "slash")
    armor = ARMOR
    pants = shade(clr["tunic"], 0.55)
    boots = (0.12, 0.09, 0.07)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"]) if not p["sit"] else (0, -28)
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 14)

    def leg(lg, col):
        if p["sit"]:
            k = (hip[0] + 20, hip[1]); f = (hip[0] + 26, hip[1] + 22)
        else:
            k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col); _seg(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)], boots, lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 7, col); _seg(ctx, e, h, 6, col)
        _circle(ctx, h[0], h[1], 3.2, clr["skin"], lw=1)
        return h, a[0] + a[1]

    # cánh tay xa và kiếm (sau thân)
    hB, aB = arm(p["armB"], shade(armor, 0.8))
    if anim != "dead":
        _sword(ctx, hB, aB, clr["gold"])
    leg(p["legB"], shade(pants, 0.85))
    # thân giáp đỏ
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 10 * n[0], sh[1] + 10 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])]
    _poly(ctx, torso, armor)
    _lit_poly(ctx, torso)
    for t in (0.35, 0.7):
        a1 = mix(torso[0], torso[3], t); a2 = mix(torso[1], torso[2], t)
        _seg(ctx, a1, a2, 1.1, shade(armor, 0.6), outline=False)
    _seg(ctx, (sh[0] - 10 * n[0], sh[1] - 10 * n[1] + 2), (sh[0] + 10 * n[0], sh[1] + 10 * n[1] + 2),
         2.2, clr["gold"], outline=False)
    # thắt lưng và váy áo
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] - 15, hip[1] + 16)], clr["tunic"], lw=1.4)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, clr["gold"], outline=False)
    leg(p["legF"], pants)
    # vai giáp
    _circle(ctx, sh[0] - 6, sh[1] - 3, 7, armor, lw=1.4)
    # cổ (liền với thân) và đầu; bóng cổ dưới cằm
    _seg(ctx, sh, head, 6, clr["skin"], outline=False)
    _seg(ctx, (head[0] + 2, head[1] + 8), sh, 4, LIT, outline=False)
    _face(ctx, head[0], head[1], 0.62, kit, expr, mouth, ph, clr)
    # cánh tay gần
    hF, _ = arm(p["armF"], armor)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, expr, mouth, ph, clr):
    armor = ARMOR
    chest = [(-46, 80), (-42, -16), (-16, -26), (16, -26), (42, -16), (46, 80)]
    # cổ nối liền thân, có bóng đổ dưới cằm
    _poly(ctx, [(-9, -30), (9, -30), (10, -14), (-10, -14)], shade(clr["skin"], 0.9), outline=False)
    _poly(ctx, [(-10, -22), (10, -22), (10, -14), (-10, -14)], LIT, outline=False)
    _poly(ctx, chest, armor)
    _lit_poly(ctx, chest)
    _seg(ctx, (-44, -4), (44, -4), 4, clr["gold"])
    for y in (14, 32, 50):
        _seg(ctx, (-40, y), (40, y), 1.2, shade(armor, 0.6), outline=False)
    _poly(ctx, [(-12, -26), (0, -10), (12, -26)], clr["tunic"], lw=1.4)
    for sx in (-38, 38):
        _circle(ctx, sx, -16, 13, armor, lw=1.6)
        _lit_circle(ctx, sx, -16, 13)
        _ln(ctx, [(sx - 9, -20), (sx + 9, -20)], 1.2, clr["gold"])
    _face(ctx, 0, -40, 0.8, kit, expr, mouth, ph, clr)


# ---------------------------------------------------------------- điểm vào
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    kit = kit or {}
    clr = _colors(kit)
    if view == "bust":
        _bust(ctx, kit, expr, mouth, ph, clr)
        return
    # bóng đổ dưới chân (nguồn sáng trên-trái nên bóng lệch về phải)
    ctx.save()
    ctx.translate(14, 0)
    ctx.scale(1.0, 0.16)
    ctx.arc(0, 0, 48, 0, TAU)
    ctx.restore()
    _c(ctx, (0.05, 0.03, 0.02), 0.28)
    ctx.fill()
    _standard(ctx, kit, ph, clr)
    _full(ctx, kit, anim, ph, expr, mouth, clr)
