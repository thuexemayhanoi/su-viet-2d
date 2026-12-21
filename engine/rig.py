# -*- coding: utf-8 -*-
"""Vẽ người, voi, ngựa, thuyền theo kiểu cắt giấy 2D (cutout) bằng cairo.

Mỗi hàm vẽ quanh gốc tọa độ = điểm chạm đất, nhân vật quay mặt sang phải.
Đơn vị: 100 = chiều cao một người (khoảng 1,8 m). Hướng y của cairo đi xuống.
Kit (quân phục) là dict lấy từ sheet Quan_phuc: mau_ao, mau_giap, mau_vien, mau_da, mau_co, mu, khien."""
import math
from .core import hex2rgb, shade, mix

TAU = math.tau
OUTLINE = (0.10, 0.07, 0.05)
FLAGTEXT_VERSION = "flagtext-1"     # chữ trên cờ không lật gương khi hình lật ngang (21/12, P10 "南漢")

TEXTFLIP_VERSION = "textflip-1"     # chữ trên cờ/biển do tài sản tự vẽ không lật gương khi hình lật ngang (21/12, #44 P27 NV095)
TEXT_ASSETS = frozenset("NV095 NV096 NV097 NV100 NV106 NV151 NV187 CV15 CV16 CV22 V25 V27 V29 V35".split())


def mirrored(ctx):
    """True khi ma trận hiện tại lật ngang (định thức âm): hình người/thuyền quay trái."""
    m = ctx.get_matrix()
    return m.xx * m.yy - m.xy * m.yx < 0


def show_text_upright(ctx, txt):
    """ctx.show_text tại điểm hiện tại; khi hình đang lật ngang thì lật chữ lại quanh tâm chữ để không thành ảnh gương
    (chữ vẫn chiếm đúng ô cũ)."""
    if not TEXTFLIP_VERSION or not mirrored(ctx):
        ctx.show_text(txt)
        return
    x, y = ctx.get_current_point()
    ext = ctx.text_extents(txt)
    cx = x + ext.x_bearing + ext.width / 2
    ctx.save()
    ctx.translate(cx, 0); ctx.scale(-1, 1); ctx.translate(-cx, 0)
    ctx.move_to(x, y); ctx.show_text(txt)
    ctx.restore()
# cung: trước vẽ cung tròn bán kính 30 có TÂM ở bàn tay → thân cung cách tay ~0,5 m, cung lơ lửng trước người
# (21/12 #40, P21-S07, P25). Nay giữa thân cung nằm trong bàn tay, dây cung phía người bắn.
BOWGRIP_VERSION = "bowgrip-1"

# Loại lính -> (vũ khí, có khiên không, bộ động tác tấn công)
UNIT_TYPES = {
    "spear":        ("spear", False, "thrust"),
    "sword_shield": ("saber", True, "slash"),
    "halberd":      ("halberd", False, "thrust"),
    "archer":       ("bow", False, "bow"),
    "crossbow":     ("crossbow", False, "aim"),
    "musket":       ("musket", False, "aim"),
    "firelance":    ("fire_lance", False, "aim"),
    "straw_shield": ("saber", True, "slash"),
    "flag":         ("flag", False, "wave"),
    "general":      ("glaive", False, "slash"),
    "rower":        ("oar", False, "row"),
    "civilian":     (None, False, "idle"),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _seg(ctx, p, q, w, rgb, outline=True):
    if outline:
        ctx.set_line_cap(1)
        ctx.set_line_width(w + 3)
        _c(ctx, OUTLINE)
        ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()
    ctx.set_line_cap(1)
    ctx.set_line_width(w)
    _c(ctx, rgb)
    ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()


def _poly(ctx, pts, rgb, outline=True, lw=2.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _circle(ctx, x, y, r, rgb, outline=True, lw=2.0):
    ctx.arc(x, y, r, 0, TAU)
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def ear(ctx, x, y, r, skin):
    """tai nhìn nghiêng: bầu dục dọc màu da sẫm nhẹ, viền nâu mảnh và một nét cong trong (21/12, báo cáo P26/P31:
    tai vẽ vòng tròn viền đen đậm ngang tầm mắt trông như kính một mắt)."""
    ctx.save(); ctx.translate(x, y); ctx.scale(0.78, 1.0); ctx.arc(0, 0, r, 0, TAU); ctx.restore()
    _c(ctx, shade(skin, 0.86)); ctx.fill_preserve()
    ctx.set_line_width(max(0.3, 0.22 * r)); _c(ctx, shade(skin, 0.5)); ctx.stroke()
    ctx.arc(x + 0.12 * r, y + 0.05 * r, 0.45 * r, -1.25, 1.75)
    ctx.set_line_width(max(0.25, 0.18 * r)); _c(ctx, shade(skin, 0.55)); ctx.stroke()


def _pt(o, ang_deg, length):
    """điểm cách o một đoạn length theo góc đo từ phương thẳng đứng hướng xuống (dương = về phía trước)."""
    a = math.radians(ang_deg)
    return (o[0] + length * math.sin(a), o[1] + length * math.cos(a))


# ---------------------------------------------------------------- tư thế
def pose(anim, ph, attack="thrust"):
    """Trả về các góc khớp (độ) cho một khung hình. ph trong [0, 1)."""
    s = math.sin(TAU * ph)
    p = dict(lean=0, bob=0, legF=(0, 4), legB=(0, 4), armF=(10, 20), armB=(25, 40),
             wpn=0, rot=0, sit=False, flash=0.0)
    if anim == "idle":
        p["bob"] = 0.8 * s
        p["armF"] = (12, 30); p["armB"] = (30, 55)
    elif anim in ("walk", "run"):
        amp = 24 if anim == "walk" else 38
        p["legF"] = (amp * s, 8 + (30 if anim == "run" else 16) * max(0.0, -math.cos(TAU * ph)))
        p["legB"] = (-amp * s, 8 + (30 if anim == "run" else 16) * max(0.0, math.cos(TAU * ph)))
        p["bob"] = 2.5 * abs(math.sin(TAU * ph)) * (1.6 if anim == "run" else 1)
        p["lean"] = 4 if anim == "walk" else 12
        sw = (18 if anim == "walk" else 34) * s
        p["armF"] = (10 - sw, 25 if anim == "walk" else 70)
        p["armB"] = (30 + sw, 45 if anim == "walk" else 70)
    elif anim == "attack":
        p["legF"] = (22, 10); p["legB"] = (-18, 6)
        if attack == "thrust":
            k = math.sin(math.pi * min(1.0, ph / 0.55)) if ph < 0.55 else 0.0
            p["lean"] = 6 + 14 * k
            p["armB"] = (40 + 50 * k, 60 - 55 * k)
            p["armF"] = (30 + 40 * k, 50 - 30 * k)
        elif attack == "slash":
            if ph < 0.35:
                k = ph / 0.35
                p["armB"] = (40 + 120 * k, 30)
            elif ph < 0.6:
                k = (ph - 0.35) / 0.25
                p["armB"] = (160 - 130 * k, 30 - 25 * k)
                p["lean"] = 14 * k
            else:
                p["armB"] = (30, 5); p["lean"] = 14 * (1 - (ph - 0.6) / 0.4)
            p["armF"] = (40, 70)
        elif attack == "bow":
            draw = min(1.0, ph / 0.55)
            p["armF"] = (88, 0)
            p["armB"] = (75, -40 - 70 * draw) if ph < 0.6 else (75, -20)
            p["flash"] = 1.0 if 0.58 < ph < 0.7 else 0.0
        elif attack == "aim":
            rec = 1.0 if 0.5 < ph < 0.62 else 0.0
            p["armF"] = (80, 10); p["armB"] = (70, 20)
            p["lean"] = -6 * rec
            p["flash"] = rec
        elif attack == "wave":
            p["armB"] = (150 + 25 * s, 20)
        elif attack == "row":
            p["sit"] = True
            p["armF"] = (60 + 35 * s, 20); p["armB"] = (60 + 35 * s, 25)
            p["lean"] = 10 * s
    elif anim == "row":
        p["sit"] = True
        p["armF"] = (60 + 35 * s, 20); p["armB"] = (60 + 35 * s, 25)
        p["lean"] = 10 * s
    elif anim == "carry":            # khiêng mộc rơm
        amp = 18
        p["legF"] = (amp * s, 8 + 14 * max(0.0, -math.cos(TAU * ph)))
        p["legB"] = (-amp * s, 8 + 14 * max(0.0, math.cos(TAU * ph)))
        p["armF"] = (70, 40); p["armB"] = (70, 40); p["lean"] = 10
        p["bob"] = 1.5 * abs(s)
    elif anim == "die":
        p["rot"] = -95 * min(1.0, ph * 1.3)
        p["armF"] = (60 + 60 * ph, 30); p["armB"] = (80, 20)
        p["legF"] = (20 * ph, 20); p["legB"] = (-10, 10)
    elif anim == "dead":
        p["rot"] = -95
        p["armF"] = (120, 30); p["armB"] = (90, 10)
        p["legF"] = (20, 20); p["legB"] = (-10, 10)
    return p


# ---------------------------------------------------------------- mũ
def _helmet(ctx, style, hx, hy, kit):
    metal = hex2rgb(kit.get("mau_giap", "#777777"))
    trim = hex2rgb(kit.get("mau_vien", "#ffcc00"))
    cloth = hex2rgb(kit.get("mau_ao", "#884422"))
    if style == "feather":
        _poly(ctx, [(hx - 10, hy - 3), (hx + 10, hy - 3), (hx + 10, hy - 7), (hx - 10, hy - 7)], trim)
        for i, a in enumerate((-35, -15, 5, 25)):
            p = _pt((hx - 2 + i * 2, hy - 7), 180 + a, 18 + (i % 2) * 5)
            _seg(ctx, (hx - 2 + i * 2, hy - 7), p, 3, mix(trim, (1, 1, 1), 0.3))
    elif style == "headwrap":
        _poly(ctx, [(hx - 10, hy - 1), (hx + 9, hy - 2), (hx + 7, hy - 11), (hx - 8, hy - 11)], cloth)
        _seg(ctx, (hx - 9, hy - 4), (hx - 17, hy + 3), 3, cloth)
    elif style == "conical_bronze":
        _poly(ctx, [(hx - 15, hy - 3), (hx + 15, hy - 3), (hx, hy - 22)], mix(metal, (0.8, 0.6, 0.2), 0.45))
        _seg(ctx, (hx - 15, hy - 3), (hx + 15, hy - 3), 2, trim, outline=False)
    elif style == "han_cap":
        _poly(ctx, [(hx - 7, hy - 6), (hx + 7, hy - 6), (hx + 5, hy - 15), (hx - 5, hy - 15)], (0.1, 0.1, 0.1))
        _seg(ctx, (hx - 3, hy - 15), (hx + 4, hy - 19), 2, trim, outline=False)
    elif style == "round_iron":
        ctx.arc(hx, hy - 2, 11, math.pi, TAU); ctx.close_path(); _c(ctx, metal); ctx.fill_preserve()
        ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
        _poly(ctx, [(hx - 11, hy - 2), (hx - 13, hy + 7), (hx - 7, hy + 7), (hx - 7, hy - 2)], shade(metal, 0.8))
    elif style == "pointed_iron":
        ctx.arc(hx, hy - 2, 11, math.pi, TAU); ctx.close_path(); _c(ctx, metal); ctx.fill_preserve()
        ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
        _seg(ctx, (hx, hy - 13), (hx, hy - 22), 2.5, metal)
        _circle(ctx, hx, hy - 23, 3, trim, outline=False)
        _poly(ctx, [(hx - 11, hy - 2), (hx - 13, hy + 8), (hx - 6, hy + 8), (hx - 6, hy - 2)], shade(metal, 0.8))
    elif style == "mongol_fur":
        _poly(ctx, [(hx - 9, hy - 7), (hx + 9, hy - 7), (hx + 3, hy - 20), (hx - 3, hy - 20)], metal)
        _poly(ctx, [(hx - 13, hy - 2), (hx + 12, hy - 2), (hx + 11, hy - 8), (hx - 12, hy - 8)], (0.42, 0.30, 0.20))
        _seg(ctx, (hx - 11, hy - 4), (hx - 16, hy + 8), 4, (0.42, 0.30, 0.20))
    elif style == "thai_pointed":
        _poly(ctx, [(hx - 9, hy - 4), (hx + 9, hy - 4), (hx, hy - 30)], (0.85, 0.65, 0.15))
    elif style == "qing_cap":
        _poly(ctx, [(hx - 13, hy - 4), (hx + 13, hy - 4), (hx + 8, hy - 12), (hx - 8, hy - 12)], (0.12, 0.12, 0.14))
        _circle(ctx, hx, hy - 13, 3, (0.8, 0.1, 0.1), outline=False)
        for dx in (-3, 0, 3):
            _seg(ctx, (hx, hy - 12), (hx + dx * 2, hy - 5), 1.5, (0.8, 0.1, 0.1), outline=False)
    else:  # none: búi tóc
        _circle(ctx, hx - 5, hy - 9, 5, (0.08, 0.06, 0.05), outline=False)


# ---------------------------------------------------------------- vũ khí
def _weapon(ctx, wpn, hand, ang, kit, flash=0.0, ph=0.0):
    wood, iron = (0.45, 0.30, 0.15), (0.75, 0.75, 0.78)
    trim = hex2rgb(kit.get("mau_vien", "#ffcc00"))
    if wpn is None:
        return
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))          # hướng theo cánh tay (xuống = 0)
    if wpn in ("spear", "halberd"):
        # giáo nằm gần ngang, chĩa về phía trước theo góc tay
        fa = math.radians(ang - 8)
        f = (math.sin(fa), math.cos(fa))
        back = (hand[0] - f[0] * 40, hand[1] - f[1] * 40)
        tip = (hand[0] + f[0] * 85, hand[1] + f[1] * 85)
        _seg(ctx, back, tip, 3, wood)
        n = (-f[1], f[0])
        _poly(ctx, [(tip[0] + f[0] * 14, tip[1] + f[1] * 14), (tip[0] + n[0] * 4, tip[1] + n[1] * 4),
                    (tip[0] - n[0] * 4, tip[1] - n[1] * 4)], iron, lw=1.2)
        if wpn == "halberd":
            c = (tip[0] - f[0] * 4, tip[1] - f[1] * 4)
            _poly(ctx, [c, (c[0] + n[0] * 14 - f[0] * 4, c[1] + n[1] * 14 - f[1] * 4),
                        (c[0] + n[0] * 10 - f[0] * 12, c[1] + n[1] * 10 - f[1] * 12)], iron, lw=1.2)
    elif wpn in ("saber", "sword"):
        tip = (hand[0] + d[0] * 42, hand[1] + d[1] * 42)
        mid = (hand[0] + d[0] * 22 + d[1] * 4, hand[1] + d[1] * 22 - d[0] * 4)
        ctx.move_to(*hand); ctx.curve_to(mid[0], mid[1], mid[0], mid[1], *tip)
        ctx.set_line_width(5); _c(ctx, OUTLINE); ctx.stroke_preserve()
        ctx.set_line_width(3); _c(ctx, iron); ctx.stroke()
        _seg(ctx, (hand[0] - d[1] * 5, hand[1] + d[0] * 5), (hand[0] + d[1] * 5, hand[1] - d[0] * 5), 2, trim)
    elif wpn == "glaive":
        back = (hand[0] - d[0] * 30, hand[1] - d[1] * 30)
        tip = (hand[0] + d[0] * 75, hand[1] + d[1] * 75)
        _seg(ctx, back, tip, 3.5, (0.35, 0.12, 0.08))
        n = (-d[1], d[0])
        _poly(ctx, [tip, (tip[0] + d[0] * 26 + n[0] * 10, tip[1] + d[1] * 26 + n[1] * 10),
                    (tip[0] + d[0] * 6 + n[0] * 12, tip[1] + d[1] * 6 + n[1] * 12)], iron, lw=1.5)
    elif wpn == "bow":
        ctx.save(); ctx.translate(*hand); ctx.rotate(-a + math.pi / 2)
        if BOWGRIP_VERSION:
            ctx.translate(-30, 0)       # giữa thân cung (góc 0, bán kính 30) đặt vào bàn tay
        ctx.arc(0, 0, 30, -1.1, 1.1)
        ctx.set_line_width(5); _c(ctx, OUTLINE); ctx.stroke_preserve()
        ctx.set_line_width(3); _c(ctx, wood); ctx.stroke()
        ctx.move_to(30 * math.cos(-1.1), 30 * math.sin(-1.1)); ctx.line_to(30 * math.cos(1.1), 30 * math.sin(1.1))
        ctx.set_line_width(0.8); _c(ctx, (0.9, 0.9, 0.85)); ctx.stroke()
        ctx.restore()
    elif wpn in ("crossbow", "musket", "fire_lance", "hand_cannon"):
        ah = math.radians(92)
        f = (math.sin(ah), math.cos(ah))
        L = {"crossbow": 38, "musket": 62, "fire_lance": 50, "hand_cannon": 44}[wpn]
        tip = (hand[0] + f[0] * L, hand[1] + f[1] * L)
        back = (hand[0] - f[0] * 14, hand[1] - f[1] * 14)
        col = wood if wpn == "crossbow" else (0.18, 0.16, 0.15)
        _seg(ctx, back, tip, 4 if wpn != "crossbow" else 3, col)
        if wpn == "crossbow":
            _seg(ctx, (tip[0] - 4, tip[1] - 16), (tip[0] - 4, tip[1] + 16), 2.5, wood)
        if flash > 0:
            if wpn == "fire_lance":
                for i in range(5):
                    r = 6 + i * 4
                    _circle(ctx, tip[0] + 8 + i * 9, tip[1] + math.sin(ph * 40 + i) * 2, r,
                            mix((1, 0.9, 0.3), (0.9, 0.2, 0.05), i / 5), outline=False)
            else:
                _circle(ctx, tip[0] + 8, tip[1], 8, (1, 0.85, 0.3), outline=False)
                _circle(ctx, tip[0] + 14, tip[1] - 3, 6, (1, 0.95, 0.7), outline=False)
    elif wpn == "flag":
        top = (hand[0] + d[0] * 10, hand[1] - 120)
        _seg(ctx, (hand[0], hand[1] + 25), top, 3, wood)
        flag = hex2rgb(kit.get("mau_co", "#aa0000"))
        w = math.sin(ph * TAU) * 6
        ctx.move_to(top[0], top[1])
        ctx.curve_to(top[0] - 20, top[1] + w, top[0] - 40, top[1] - w, top[0] - 58, top[1] + w)
        ctx.line_to(top[0] - 58, top[1] + 40 + w)
        ctx.curve_to(top[0] - 40, top[1] + 40 - w, top[0] - 20, top[1] + 40 + w, top[0], top[1] + 40)
        ctx.close_path(); _c(ctx, flag); ctx.fill_preserve(); ctx.set_line_width(1.5); _c(ctx, OUTLINE); ctx.stroke()
        txt = kit.get("chu_tren_co") or ""
        if txt:
            ctx.select_font_face("Noto Serif CJK SC", 0, 1)
            ctx.set_font_size(18 if len(txt) <= 2 else 11)
            ext = ctx.text_extents(txt)
            cx = top[0] - 29
            m = ctx.get_matrix()
            ctx.save()
            if FLAGTEXT_VERSION and m.xx * m.yy - m.xy * m.yx < 0:
                # hình lật ngang (người quay trái): lật chữ lại quanh tâm lá cờ để chữ không thành ảnh gương
                ctx.translate(cx, 0); ctx.scale(-1, 1); ctx.translate(-cx, 0)
            ctx.move_to(cx - ext.width / 2 - ext.x_bearing, top[1] + 26) if FLAGTEXT_VERSION else \
                ctx.move_to(cx - ext.width / 2, top[1] + 26)
            _c(ctx, (1, 0.92, 0.55)); ctx.show_text(txt)
            ctx.restore()
    elif wpn == "oar":
        tip = (hand[0] + d[0] * 60, hand[1] + d[1] * 60)
        _seg(ctx, hand, tip, 2.5, wood)


def _shield(ctx, style, hand, kit):
    trim = hex2rgb(kit.get("mau_vien", "#ffcc00"))
    if style == "rattan_round":
        _circle(ctx, hand[0] + 4, hand[1] - 4, 17, (0.62, 0.48, 0.25))
        for r in (12, 7):
            ctx.arc(hand[0] + 4, hand[1] - 4, r, 0, TAU); ctx.set_line_width(1.2); _c(ctx, (0.40, 0.28, 0.12)); ctx.stroke()
        _circle(ctx, hand[0] + 4, hand[1] - 4, 3, trim, outline=False)
    elif style == "round_leather":
        _circle(ctx, hand[0] + 4, hand[1] - 4, 16, (0.45, 0.30, 0.18))
        _circle(ctx, hand[0] + 4, hand[1] - 4, 4, (0.7, 0.7, 0.7), outline=False)
    elif style == "rect_wood":
        x, y = hand[0] - 2, hand[1] - 30
        _poly(ctx, [(x, y), (x + 14, y + 2), (x + 14, y + 52), (x, y + 54)], hex2rgb(kit.get("mau_giap", "#555")))
        _seg(ctx, (x + 7, y + 6), (x + 7, y + 48), 2, trim, outline=False)
    elif style == "big_straw":
        x, y = hand[0] + 2, hand[1] - 70
        _poly(ctx, [(x, y), (x + 20, y + 4), (x + 20, y + 100), (x, y + 104)], (0.72, 0.60, 0.30))
        for i in range(9):
            yy = y + 8 + i * 10.5
            _seg(ctx, (x + 2, yy), (x + 18, yy + 3), 1, (0.50, 0.40, 0.18), outline=False)


# ---------------------------------------------------------------- người
# Dân thường trong cảnh trận: màu áo và mũ khác nhau theo số thứ tự (look 1..6), để một nhóm không giống hệt nhau
CIV_SHIRTS = ("#795548", "#3E4A61", "#8D6E63", "#5D6B4E", "#A1887F", "#4A3B32")


def _civ_hat(ctx, kind, hx, hy):
    if kind == 1:       # nón lá
        _poly(ctx, [(hx - 17, hy - 3), (hx + 17, hy - 3), (hx, hy - 19)], (0.86, 0.76, 0.52))
        _seg(ctx, (hx - 17, hy - 3), (hx + 17, hy - 3), 1.6, (0.62, 0.52, 0.32), outline=False)
    elif kind == 2:     # khăn vấn
        _poly(ctx, [(hx - 10, hy - 1), (hx + 9, hy - 2), (hx + 8, hy - 11), (hx - 9, hy - 11)], (0.20, 0.22, 0.30))
        _seg(ctx, (hx - 9, hy - 6), (hx + 8, hy - 7), 1.4, (0.32, 0.34, 0.44), outline=False)


RIGFACE_VERSION = "rigface-1"


def _rig_face(ctx, hx, hy, skin):
    """Mặt nghiêng của hình người chung (lính, dân): tai, mũi, mắt có lòng trắng, mày, miệng.

    Đủ đọc được khi người lên khung trung/cận (lính nói thoại trong cảnh trận); ở khung rộng chỉ còn
    một chấm như trước."""
    ink = (0.05, 0.03, 0.02)
    # tai (giữa đầu, lệch về sau)
    ctx.arc(hx - 3.0, hy + 1.3, 1.7, 0, TAU); _c(ctx, shade(skin, 0.82)); ctx.fill_preserve()
    ctx.set_line_width(0.5); _c(ctx, shade(skin, 0.6)); ctx.stroke()
    # mũi: gờ nhỏ ở mép mặt
    ctx.move_to(hx + 9.1, hy - 0.4); ctx.line_to(hx + 10.7, hy + 1.9); ctx.line_to(hx + 8.9, hy + 2.3); ctx.close_path()
    _c(ctx, skin); ctx.fill_preserve(); ctx.set_line_width(0.7); _c(ctx, OUTLINE); ctx.stroke()
    # mắt: lòng trắng + con ngươi
    ctx.save(); ctx.translate(hx + 5.0, hy - 0.7); ctx.scale(1.3, 1.0); ctx.arc(0, 0, 1.45, 0, TAU); ctx.restore()
    ctx.set_source_rgb(0.97, 0.95, 0.91); ctx.fill()
    _circle(ctx, hx + 5.6, hy - 0.6, 1.0, ink, outline=False)
    # mày
    ctx.move_to(hx + 3.2, hy - 2.7); ctx.line_to(hx + 7.4, hy - 3.1)
    ctx.set_line_width(0.9); ctx.set_source_rgb(0.12, 0.08, 0.06); ctx.stroke()
    # miệng
    ctx.move_to(hx + 5.3, hy + 4.8); ctx.curve_to(hx + 6.0, hy + 5.2, hx + 6.8, hy + 5.2, hx + 7.6, hy + 4.7)
    ctx.set_line_width(0.85); ctx.set_source_rgb(0.34, 0.11, 0.08); ctx.stroke()


def draw_human(ctx, kit, unit="spear", anim="idle", ph=0.0, scale=1.0, cape=False, beard=False, seated=False, look=0):
    if look and unit == "civilian":
        kit = dict(kit, mau_ao=CIV_SHIRTS[look % len(CIV_SHIRTS)])
    wpn, has_shield, atk = UNIT_TYPES.get(unit, UNIT_TYPES["spear"])
    if unit == "straw_shield" and anim in ("walk", "run", "idle"):
        anim = "carry"
    p = pose(anim, ph, atk)
    if seated:
        p["sit"] = True
    cloth = hex2rgb(kit.get("mau_ao", "#884422"))
    armor = hex2rgb(kit.get("mau_giap", "#665544"))
    trim = hex2rgb(kit.get("mau_vien", "#ddaa33"))
    skin = hex2rgb(kit.get("mau_da", "#c68e5a"))
    pants = shade(cloth, 0.6)
    ctx.save()
    ctx.scale(scale, scale)
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"]) if not p["sit"] else (0, -28)
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)

    def leg(lg, col):
        if p["sit"]:
            k = (hip[0] + 20, hip[1]); f = (hip[0] + 26, hip[1] + 22)
        else:
            k = _pt(hip, lg[0], 25)
            f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col); _seg(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.15, 0.10, 0.07), lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 7, col); _seg(ctx, e, h, 6, col)
        _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
        return h, a[0] + a[1]

    # cánh tay xa + vũ khí (sau thân)
    if cape:
        _poly(ctx, [(sh[0] - 3, sh[1] - 2), (sh[0] + 4, sh[1]), (hip[0] - 14, hip[1] + 36), (hip[0] - 34, hip[1] + 28)],
              shade(trim, 0.75))
    hB, aB = arm(p["armB"], shade(cloth, 0.8))
    if wpn not in (None,) and wpn != "flag":
        _weapon(ctx, wpn, hB, aB, kit, p["flash"], ph)
    leg(p["legB"], shade(pants, 0.85))
    # thân
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, cloth)
    if kit.get("mu") != "none":
        mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
        vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
                (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
                (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
        _poly(ctx, vest, armor, lw=1.5)
        for i in range(1, 3):
            t = i / 3
            a1 = mix(vest[0], vest[3], t); a2 = mix(vest[1], vest[2], t)
            _seg(ctx, a1, a2, 1, shade(armor, 0.7), outline=False)
    # váy áo
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16), (hip[0] - 15, hip[1] + 16)],
          shade(cloth, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, trim, outline=False)
    leg(p["legF"], pants)
    # đầu
    _circle(ctx, head[0], head[1], 9.5, skin)
    _rig_face(ctx, head[0], head[1], skin)
    if beard:
        _poly(ctx, [(head[0] + 1, head[1] + 4), (head[0] + 8, head[1] + 3), (head[0] + 3, head[1] + 16)], (0.1, 0.08, 0.07), outline=False)
    _helmet(ctx, kit.get("mu", "none"), head[0], head[1], kit)
    if look and unit == "civilian":
        _civ_hat(ctx, look % 3, head[0], head[1])
    # cánh tay gần + khiên
    hF, aF = arm(p["armF"], cloth)
    if wpn == "flag":
        _weapon(ctx, wpn, hF, aF, kit, 0, ph)
    if has_shield:
        _shield(ctx, kit.get("khien", "rattan_round") if unit != "straw_shield" else "big_straw", hF, kit)
    ctx.restore()


# ---------------------------------------------------------------- voi
def draw_elephant(ctx, kit, anim="walk", ph=0.0, white=False, riders=2):
    body = (0.91, 0.89, 0.85) if white else (0.49, 0.47, 0.46)
    dark = shade(body, 0.8)
    trim = hex2rgb(kit.get("mau_vien", "#ffcc00"))
    cloth = hex2rgb(kit.get("mau_co", "#aa2222"))
    run = anim in ("run", "attack")
    sp = 1.6 if run else 1.0
    s = math.sin(TAU * ph)
    bob = (4 if run else 2) * abs(s)
    # chân xa
    for i, (x, off) in enumerate(((-75, 0.5), (65, 0.0))):
        a = (18 * sp) * math.sin(TAU * (ph + off))
        top = (x, -120 - bob); foot = _pt(top, a, 112)
        _seg(ctx, top, foot, 30, dark)
    # đuôi
    _seg(ctx, (-125, -185 - bob), (-142, -120 - bob + 6 * s), 4, dark)
    # thân
    ctx.save(); ctx.translate(0, -175 - bob); ctx.scale(1.0, 0.62)
    ctx.arc(0, 0, 130, 0, TAU); ctx.restore()
    _c(ctx, body); ctx.fill_preserve(); ctx.set_line_width(2.5); _c(ctx, OUTLINE); ctx.stroke()
    # tấm phủ
    _poly(ctx, [(-70, -235 - bob), (60, -235 - bob), (70, -165 - bob), (-80, -165 - bob)], cloth)
    _seg(ctx, (-80, -166 - bob), (70, -166 - bob), 5, trim)
    for i in range(6):
        _circle(ctx, -70 + i * 26, -160 - bob, 4, trim, outline=False)
    # chân gần
    for x, off in ((-60, 0.0), (82, 0.5)):
        a = (18 * sp) * math.sin(TAU * (ph + off))
        top = (x, -120 - bob); foot = _pt(top, a, 112)
        _seg(ctx, top, foot, 32, body)
        _seg(ctx, (foot[0] - 14, foot[1] - 2), (foot[0] + 14, foot[1] - 2), 5, (0.9, 0.88, 0.8), outline=False)
    # đầu, tai, vòi, ngà
    hx, hy = 130, -205 - bob
    _circle(ctx, hx, hy, 52, body)
    ctx.save(); ctx.translate(hx - 22, hy + 6); ctx.scale(0.7, 1.0)
    ctx.arc(0, 0, 42, 0, TAU); ctx.restore()
    _c(ctx, dark); ctx.fill_preserve(); ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    sway = 18 * math.sin(TAU * ph * (2 if run else 1))
    lift = -60 if anim == "attack" else 0
    ctx.move_to(hx + 35, hy + 20)
    ctx.curve_to(hx + 70, hy + 60 + lift, hx + 60 + sway, hy + 120 + lift, hx + 75 + sway, hy + 160 + lift * 1.6)
    ctx.set_line_width(26); _c(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(22); _c(ctx, body); ctx.stroke()
    _seg(ctx, (hx + 30, hy + 30), (hx + 80, hy + 55), 7, (0.95, 0.93, 0.85))
    _circle(ctx, hx + 22, hy - 12, 4, (0.05, 0.03, 0.02), outline=False)
    # bành và người cưỡi
    _poly(ctx, [(-60, -258 - bob), (50, -258 - bob), (45, -232 - bob), (-55, -232 - bob)], (0.45, 0.25, 0.1))
    _seg(ctx, (-60, -258 - bob), (50, -258 - bob), 4, trim)
    if riders:
        for i in range(riders):
            ctx.save(); ctx.translate(-28 + i * 40, -252 - bob); ctx.scale(0.9, 0.9)
            draw_human(ctx, kit, "spear" if i else "archer", "attack" if anim == "attack" else "idle", (ph + i * 0.3) % 1, 1.0)
            ctx.restore()
    # nài voi
    ctx.save(); ctx.translate(105, -232 - bob); ctx.scale(0.85, 0.85)
    draw_human(ctx, kit, "civilian", "row", 0.25)
    ctx.restore()


# ---------------------------------------------------------------- ngựa
def draw_horse(ctx, kit, anim="walk", ph=0.0, rider_unit="spear", mongol=False, general=False):
    coat = (0.35, 0.24, 0.16) if not mongol else (0.55, 0.45, 0.32)
    if general:
        coat = (0.92, 0.90, 0.86)
    dark = shade(coat, 0.75)
    run = anim in ("run", "attack")
    s = math.sin(TAU * ph)
    bob = (6 if run else 2) * abs(s)
    amp = 34 if run else 18

    def legpair(xs, col, offs):
        for x, off in zip(xs, offs):
            a = amp * math.sin(TAU * (ph + off))
            top = (x, -70 - bob); k = _pt(top, a, 36); f = _pt(k, a - (30 if a > 0 else 5), 34)
            _seg(ctx, top, k, 9, col); _seg(ctx, k, f, 6, col)
    legpair((-48, 40), dark, (0.5, 0.0))
    # đuôi
    ctx.move_to(-70, -92 - bob); ctx.curve_to(-95, -80, -98, -50 + 6 * s, -92, -40 + 6 * s)
    ctx.set_line_width(7); _c(ctx, (0.1, 0.07, 0.05)); ctx.stroke()
    # thân
    ctx.save(); ctx.translate(-5, -88 - bob); ctx.scale(1.0, 0.45); ctx.arc(0, 0, 68, 0, TAU); ctx.restore()
    _c(ctx, coat); ctx.fill_preserve(); ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    # cổ và đầu
    nod = 4 * s if run else 0
    _poly(ctx, [(40, -100 - bob), (62, -142 - bob + nod), (80, -136 - bob + nod), (62, -86 - bob)], coat)
    _poly(ctx, [(62, -146 - bob + nod), (96, -126 - bob + nod), (94, -114 - bob + nod), (66, -124 - bob + nod)], coat)
    _seg(ctx, (60, -144 - bob + nod), (36, -102 - bob), 6, (0.1, 0.07, 0.05), outline=False)
    _circle(ctx, 74, -136 - bob + nod, 2, (0, 0, 0), outline=False)
    legpair((-38, 50), coat, (0.0, 0.5))
    # yên và người cưỡi
    trim = hex2rgb(kit.get("mau_vien", "#ffcc00"))
    _poly(ctx, [(-28, -108 - bob), (22, -108 - bob), (18, -94 - bob), (-24, -94 - bob)], hex2rgb(kit.get("mau_co", "#aa2222")))
    _seg(ctx, (-28, -95 - bob), (22, -95 - bob), 3, trim, outline=False)
    ctx.save(); ctx.translate(-4, -70 - bob)
    draw_human(ctx, kit, rider_unit, "attack" if anim == "attack" else "idle", ph, 1.0, cape=general, beard=general, seated=True)
    ctx.restore()


# ---------------------------------------------------------------- thuyền
def draw_boat(ctx, kit, kind="boat_light", ph=0.0, crew=8, burning=0.0):
    wood = (0.42, 0.28, 0.16)
    trim = hex2rgb(kit.get("mau_vien", "#ffcc00"))
    flag = hex2rgb(kit.get("mau_co", "#aa2222"))
    if kind in ("boat_light", "boat_dugout", "boat_cannon", "boat_thai", "boat_fire"):
        L = {"boat_light": 520, "boat_dugout": 260, "boat_cannon": 600, "boat_thai": 560, "boat_fire": 420}[kind]
        h = 46 if kind != "boat_dugout" else 30
        # người chèo (sau mạn)
        for i in range(crew):
            x = -L * 0.38 + i * (L * 0.72 / max(1, crew - 1))
            ctx.save(); ctx.translate(x, -h + 10)
            draw_human(ctx, kit, "rower", "row", (ph + i * 0.08) % 1, 0.8)
            ctx.restore()
        _poly(ctx, [(-L / 2, -h), (L / 2 + 40, -h - 18), (L / 2, 0), (-L / 2 + 30, 6)], wood)
        _seg(ctx, (-L / 2, -h), (L / 2 + 40, -h - 18), 5, trim)
        for i in range(crew):
            x = -L * 0.38 + i * (L * 0.72 / max(1, crew - 1)) + 20
            a = math.radians(35 + 30 * math.sin(TAU * ((ph + i * 0.08) % 1)))
            _seg(ctx, (x, -h + 4), (x - 70 * math.cos(a), -h + 4 + 70 * math.sin(a) + 40), 3, (0.55, 0.38, 0.2))
        if kind == "boat_cannon":
            _seg(ctx, (L / 2 - 60, -h - 20), (L / 2 + 10, -h - 26), 12, (0.15, 0.15, 0.15))
        top = (-L / 2 + 30, -h - 110)
        _seg(ctx, (-L / 2 + 30, -h), top, 4, wood)
        _poly(ctx, [top, (top[0] - 60, top[1] + 10 + 6 * math.sin(TAU * ph)), (top[0] - 60, top[1] + 40), (top[0], top[1] + 38)], flag)
    else:  # lâu thuyền / thuyền lương
        L, h = (1050, 90) if kind == "boat_tower" else (900, 80)
        _poly(ctx, [(-L / 2, -h), (L / 2 + 60, -h - 30), (L / 2 - 20, 10), (-L / 2 + 40, 14)], shade(wood, 0.9))
        for i in range(10):
            x = -L / 2 + 70 + i * (L - 120) / 9
            _seg(ctx, (x, -h + 18), (x - 40, 30), 3, (0.5, 0.35, 0.2))
        _seg(ctx, (-L / 2, -h), (L / 2 + 60, -h - 30), 6, trim)
        if kind == "boat_tower":
            for lvl, (w, hh) in enumerate(((560, 95), (380, 80))):
                y0 = -h - 10 - lvl * hh
                _poly(ctx, [(-w / 2, y0), (w / 2, y0), (w / 2, y0 - hh), (-w / 2, y0 - hh)], (0.55, 0.38, 0.22), lw=2.5)
                for j in range(int(w // 60)):
                    _poly(ctx, [(-w / 2 + 20 + j * 60, y0 - 25), (-w / 2 + 50 + j * 60, y0 - 25),
                                (-w / 2 + 50 + j * 60, y0 - 55), (-w / 2 + 20 + j * 60, y0 - 55)], (0.15, 0.10, 0.06), lw=1)
                _poly(ctx, [(-w / 2 - 30, y0 - hh), (w / 2 + 30, y0 - hh), (w / 2 - 10, y0 - hh - 22), (-w / 2 + 10, y0 - hh - 22)],
                      (0.25, 0.18, 0.15), lw=2)
            for i in range(crew):
                ctx.save(); ctx.translate(-L * 0.42 + i * (L * 0.84 / max(1, crew - 1)), -h - 22)
                draw_human(ctx, kit, "crossbow" if i % 2 else "spear", "idle", (ph + i * 0.13) % 1, 0.85)
                ctx.restore()
        else:
            for i in range(5):
                _poly(ctx, [(-300 + i * 120, -h - 5), (-210 + i * 120, -h - 5), (-215 + i * 120, -h - 60), (-295 + i * 120, -h - 60)],
                      (0.72, 0.62, 0.40), lw=1.5)
        for x in (-L / 2 + 60, L / 2 - 40):
            top = (x, -h - 300)
            _seg(ctx, (x, -h), top, 5, wood)
            _poly(ctx, [top, (top[0] - 90, top[1] + 12 + 8 * math.sin(TAU * ph)), (top[0] - 90, top[1] + 60), (top[0], top[1] + 56)], flag)
    if burning > 0:
        for i in range(int(6 + 10 * burning)):
            x = -300 + (i * 97) % 600
            r = 18 + 30 * burning * (0.5 + 0.5 * math.sin(i * 3.1 + ph * TAU * 3))
            _circle(ctx, x, -120 - (i % 3) * 30, r, (1.0, 0.55 + 0.3 * ((i % 2)), 0.1), outline=False)
