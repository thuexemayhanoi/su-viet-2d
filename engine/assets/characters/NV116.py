# -*- coding: utf-8 -*-
"""NV116 - Lý Quán, tướng Nguyên Mông cưỡi ngựa, cầm cung (năm 1285). Cutout 2D bằng cairo.
Nguồn sáng chính ở trên-trái (buổi chiều): mặt phải, má phải và chân phải đổ bóng; bóng dưới chân lệch sang phải."""
import math
import re
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV116", "ten": "Lý Quán", "height": 1.0}

TAU = math.tau
DARK = (0.10, 0.07, 0.05)
LIP = (0.50, 0.24, 0.20)
WOOD = (0.42, 0.26, 0.13)
COAT_HORSE = (0.42, 0.27, 0.16)
SASH = hex2rgb("#1F618D")
CHU_MAC_DINH = "元"
_CJK = re.compile(r"[\u2E80-\u9FFF\u3000-\u303F]")


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    ctx.fill()


def _rim(ctx, pts):
    """Mảng tối đổ khối phía không được nguồn sáng chiếu tới (bóng trên-trái => phía phải/dưới tối)."""
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgba(0.0, 0.0, 0.05, 0.28)
    ctx.fill()


def _shadow(ctx, cx, rx):
    """Bóng đổ mặt đất: lệch sang phải theo nguồn sáng trên-trái."""
    ctx.save()
    ctx.translate(cx + 6, 0)
    ctx.scale(rx, 7)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, (0, 0, 0), 0.28)
    ctx.fill()


def _kit(kit):
    return (hex2rgb(kit.get("mau_ao", "#0E6251")), hex2rgb(kit.get("mau_giap", "#455A64")),
            hex2rgb(kit.get("mau_vien", "#80CBC4")), hex2rgb(kit.get("mau_da", "#D9B38C")),
            hex2rgb(kit.get("mau_co", "#0B4F44")))


# ------------------------------------------------------------ khuôn mặt
EXPR_SET = {
    # (mí mắt, lông mày trong, lông mày ngoài, độ mở miệng, nghiêng mắt)
    "neutral":    (1.00, -4.6, -4.6, 0.0),
    "angry":      (0.62, -6.2, -2.8, 0.0),
    "determined": (0.80, -5.4, -4.2, 0.0),
    "sad":        (0.85, -3.6, -6.0, 0.0),
    "shout":      (1.25, -5.8, -3.6, 1.0),
    "smile":      (0.35, -4.8, -4.8, 0.0),
    "fear":       (1.70, -6.6, -6.6, 0.0),
}


def _face(ctx, hx, hy, expr, mouth, skin, sc=1.0):
    """Đầu hướng sang phải. Gốc ở tâm đầu, bán kính đầu 9.5 (đơn vị cơ sở)."""
    ctx.save()
    ctx.translate(hx, hy)
    ctx.scale(sc, sc)
    ctx.save()
    ctx.scale(1.0, 1.12)
    ctx.arc(0, 0, 9.5, 0, TAU)
    ctx.restore()
    _c(ctx, shade(skin, 0.78))
    ctx.fill_preserve()
    _c(ctx, OUTLINE)
    ctx.set_line_width(0.9)
    ctx.stroke()
    ctx.save()
    ctx.translate(-1.0, -1.0)
    ctx.scale(1.0, 1.05)
    ctx.arc(0, 0, 8.3, 0, TAU)
    ctx.restore()
    _c(ctx, skin)
    ctx.fill()
    _rim(ctx, [(5.0, -1.0), (8.0, -1.0), (7.0, 6.0), (4.0, 7.0)])      # má phải tối
    _ell(ctx, -1.6, 0.6, 2.0, 2.6, shade(skin, 0.9))                   # tai

    eyl, bl, br, _ = EXPR_SET.get(expr, EXPR_SET["neutral"])
    # mắt: lòng trắng lớn, lòng đen to, viền mí đậm để đọc ở cỡ nhỏ
    for ex in (2.6, 5.6):
        _ell(ctx, ex, -1.5, 2.0, eyl * 1.1, (0.97, 0.95, 0.90))
        _ell(ctx, ex + 0.3, -1.5, 1.2, eyl * 1.0, DARK)
        _ell(ctx, ex + 0.7, -2.0, 0.4, 0.4, (1, 1, 1), a=0.9)
        _seg(ctx, (ex - 2.2, -2.8), (ex + 2.2, -2.8), 0.5, DARK, outline=False)  # mí trên
    # lông mày: dày, dốc theo cảm xúc
    _seg(ctx, (0.8, bl), (7.8, br), 1.7 if expr in ("angry", "determined", "fear") else 1.3, DARK, outline=False)
    if expr == "sad":
        _seg(ctx, (2.0, -6.2), (4.6, -4.8), 0.9, DARK, outline=False)

    # mũi
    _poly(ctx, [(7.6, -1.2), (9.8, 0.9), (7.8, 1.5)], shade(skin, 0.85), outline=False)
    _seg(ctx, (7.2, 1.8), (8.0, 1.9), 0.5, shade(skin, 0.6), outline=False)
    # ria mép và râu cằm
    _poly(ctx, [(4.4, 2.5), (9.0, 1.9), (9.0, 2.6), (6.0, 3.0), (4.6, 3.0)], DARK, outline=False)
    _poly(ctx, [(4.4, 7.0), (8.2, 6.6), (7.2, 9.6), (5.6, 11.2), (4.0, 9.0)], (0.16, 0.12, 0.10), outline=False)
    _seg(ctx, (5.0, 8.4), (6.8, 8.6), 0.6, (0.32, 0.26, 0.22), outline=False)

    _mouth(ctx, mouth, expr)
    ctx.restore()


def _mouth(ctx, v, expr):
    """Khẩu hình tiếng Việt, phóng to 2 lần, khe môi đậm để đọc được ở cỡ nhỏ."""
    ctx.save()
    ctx.translate(6.4, 5.3)
    ctx.scale(2.0, 2.0)
    ctx.translate(-6.4, -5.3)
    k = 1.3 if expr == "shout" else 1.0
    cy = 5.3
    cor = {"smile": -0.8, "sad": 0.9}.get(expr, 0.0)
    if v == "A":      # mở rộng, lưỡi thấp
        _ell(ctx, 6.4, cy + 0.6, 1.7 * k, 2.2 * k, DARK)
        _ell(ctx, 6.4, cy + 1.6, 1.0 * k, 0.6 * k, (0.70, 0.32, 0.30))
    elif v == "E":    # hé ngang, răng trên lộ
        _ell(ctx, 6.6, cy + 0.4, 2.4, 1.0 * k, DARK)
        _poly(ctx, [(4.6, cy), (8.4, cy), (8.2, cy + 0.6), (4.8, cy + 0.6)], (0.96, 0.95, 0.90), outline=False)
    elif v == "I":    # môi kéo ngang, khe mỏng
        _seg(ctx, (4.0, cy), (9.2, cy), 1.0, DARK, outline=False)
        _seg(ctx, (4.2, cy - 0.2), (4.0, cy - 0.9), 0.7, DARK, outline=False)
        _seg(ctx, (9.0, cy - 0.2), (9.2, cy - 0.9), 0.7, DARK, outline=False)
    elif v == "O":    # tròn, môi chu
        _ell(ctx, 6.4, cy + 0.3, 1.3 * k, 2.0 * k, DARK)
        _ell(ctx, 6.4, cy + 0.3, 2.0 * k, 2.6 * k, LIP, a=0.35)
    elif v == "U":    # chu hẹp, dài
        _ell(ctx, 6.8, cy + 0.2, 1.1 * k, 1.1 * k, DARK)
        _seg(ctx, (5.2, cy - 0.4), (8.4, cy - 0.4), 0.8, LIP, outline=False)
    elif v == "F":    # răng trên chạm môi dưới
        _poly(ctx, [(4.8, cy - 0.1), (8.4, cy - 0.1), (8.1, cy + 1.2), (5.0, cy + 1.2)], DARK, outline=False)
        _poly(ctx, [(5.4, cy - 0.1), (8.0, cy - 0.1), (7.9, cy + 0.5), (5.5, cy + 0.5)],
              (0.96, 0.95, 0.90), outline=False)
    else:             # X: môi khép
        _seg(ctx, (4.6, cy + cor), (6.4, cy), 1.0, LIP, outline=False)
        _seg(ctx, (6.4, cy), (8.2, cy + cor), 1.0, LIP, outline=False)
    ctx.restore()


def _helmet(ctx, hx, hy, sc, kit):
    """Mũ sắt mũi nhọn: vành cao để không đè lên mắt."""
    metal = hex2rgb(kit.get("mau_giap", "#455A64"))
    trim = hex2rgb(kit.get("mau_vien", "#80CBC4"))
    ctx.save()
    ctx.translate(hx, hy)
    ctx.scale(sc, sc)
    ctx.new_path()
    ctx.arc(0, -8, 10.3, math.pi, TAU)
    ctx.close_path()
    _c(ctx, metal)
    ctx.fill_preserve()
    _c(ctx, OUTLINE)
    ctx.set_line_width(0.9)
    ctx.stroke()
    _poly(ctx, [(-1.4, -15.5), (1.4, -15.5), (0.0, -26)], shade(metal, 1.1), lw=0.8)
    _circle(ctx, 0, -26.2, 1.2, trim, lw=0.6)
    _poly(ctx, [(-11, -8.6), (11, -8.6), (10.4, -6.4), (-10.4, -6.4)], trim, lw=0.8)
    _poly(ctx, [(-8, -6.6), (-3, -6.0), (-4.5, 0.0), (-9, 0.0)], shade(metal, 0.8), lw=0.8)
    ctx.restore()


# ------------------------------------------------------------ tư thế
def _pose(anim, ph):
    s = math.sin(TAU * ph)
    P = dict(amp=0.0, bob=0.6 * s if anim == "idle" else 0.0, lean=0.0, draw=0.0,
             flash=0.0, arrow=None, rot=0.0, bow_y=12.0, sway=0.0)
    if anim == "walk":
        P["amp"] = 14; P["bob"] = 1.2 * abs(s); P["sway"] = 1.5 * s
    elif anim == "run":
        P["amp"] = 30; P["bob"] = 3.0 * abs(s); P["lean"] = 6; P["sway"] = 2.5 * s
    elif anim == "attack":
        # nhịp: 0-0.55 kéo cung (ngả người ra sau), 0.55-0.6 nín, 0.6-0.7 thả, 0.7-0.95 tên bay
        P["amp"] = 4
        P["draw"] = min(1.0, ph / 0.55) if ph < 0.6 else 0.0
        P["lean"] = -4 * P["draw"]
        P["flash"] = 1.0 if 0.58 < ph < 0.7 else 0.0
        P["arrow"] = (ph - 0.6) / 0.35 if 0.6 <= ph < 0.95 else None
        P["bow_y"] = 2.0 + 3 * P["draw"]
        P["bob"] = 1.5 * abs(s) + 1.5 * P["draw"]
    elif anim == "die":
        P["rot"] = 95 * min(1.0, ph * 1.3)
        P["bob"] = 0.0
    elif anim == "dead":
        P["rot"] = 95
        P["bob"] = 0.0
    return P


# ------------------------------------------------------------ ngựa
def _horse(ctx, kit, P, ph):
    amp, bob = P["amp"], P["bob"]
    s = math.sin(TAU * ph)
    dark = shade(COAT_HORSE, 0.70)
    light = mix(COAT_HORSE, (1, 0.9, 0.7), 0.18)
    # chân xa (tối) và chân gần (sáng), pha đối nhau
    for x, off, col in ((-50, 0.0, dark), (54, 0.0, dark), (-34, 0.5, COAT_HORSE), (38, 0.5, COAT_HORSE)):
        a = amp * math.sin(TAU * (ph + off))
        top = (x, -80 - bob)
        knee = _pt(top, a * 0.6, 40)
        lift = 10 if a < 0 else 0
        foot = _pt(knee, a * 0.4, 40 - lift)
        _seg(ctx, top, knee, 9, col)
        _seg(ctx, knee, foot, 7, col)
        _poly(ctx, [(foot[0] - 4, foot[1] - 1), (foot[0] + 4, foot[1] - 1), (foot[0] + 4.5, foot[1] + 2.5),
                    (foot[0] - 4.5, foot[1] + 2.5)], DARK, lw=0.8)
        _shadow_hoof(ctx, foot[0], amp)
    # đuôi
    ctx.move_to(-70, -102 - bob)
    ctx.curve_to(-100, -96, -104, -70 + 5 * s, -92, -56 + 5 * s)
    ctx.set_line_width(6)
    _c(ctx, DARK)
    ctx.stroke()
    # thân: bụng tối, lưng sáng
    ctx.save()
    ctx.translate(0, -96 - bob)
    ctx.scale(1.0, 0.42)
    ctx.arc(0, 0, 72, 0, TAU)
    ctx.restore()
    _c(ctx, COAT_HORSE)
    ctx.fill_preserve()
    ctx.set_line_width(2)
    _c(ctx, OUTLINE)
    ctx.stroke()
    _ell(ctx, -6, -110 - bob, 50, 6, light, a=0.55)
    _rim(ctx, [(-50, -84 - bob), (40, -84 - bob), (40, -76 - bob), (-50, -76 - bob)])
    # bờm
    _seg(ctx, (42, -134 - bob), (62, -158 - bob), 5, DARK, outline=False)
    # cổ, đầu, mõm, tai
    nod = 3 * s if P["amp"] > 20 else 0
    _poly(ctx, [(40, -112 - bob), (62, -158 - bob + nod), (82, -152 - bob + nod), (64, -100 - bob)], COAT_HORSE)
    _poly(ctx, [(74, -160 - bob + nod), (104, -142 - bob + nod), (100, -126 - bob + nod), (76, -134 - bob + nod)],
          COAT_HORSE)
    _poly(ctx, [(70, -162 - bob + nod), (74, -174 - bob + nod), (80, -158 - bob + nod)], COAT_HORSE, lw=1.2)  # tai
    _rim(ctx, [(76, -134 - bob + nod), (100, -126 - bob + nod), (100, -128 - bob + nod)])
    _ell(ctx, 100, -134 - bob + nod, 3.5, 4, shade(COAT_HORSE, 0.6))  # mõm
    _circle(ctx, 86, -142 - bob + nod, 1.8, DARK, outline=False)     # mắt ngựa
    # yên
    _poly(ctx, [(-26, -122 - bob), (24, -122 - bob), (22, -102 - bob), (-24, -102 - bob)],
          hex2rgb(kit.get("mau_co", "#0B4F44")))
    _seg(ctx, (-26, -103 - bob), (22, -103 - bob), 2.5, hex2rgb(kit.get("mau_vien", "#80CBC4")), outline=False)


def _shadow_hoof(ctx, x, amp):
    """Bóng tiếp xúc nhỏ dưới móng, lệch sang phải theo nguồn sáng."""
    ctx.save()
    ctx.translate(x + 3, 0)
    ctx.scale(6, 1.6)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, (0, 0, 0), 0.22)
    ctx.fill()


# ------------------------------------------------------------ người cưỡi
def _rider(ctx, kit, P, expr, mouth, ph):
    cloth, armor, trim, skin, cover = _kit(kit)
    bob, d = P["bob"], P["draw"]
    sw = P["sway"]
    hip = (-4.0 + sw * 0.3, -118.0 - bob)
    sh = (hip[0] + 4 + P["lean"], hip[1] - 42)
    pants = shade(cloth, 0.6)

    # cờ đại tướng: chữ CJK, lọc mọi ký tự Latin/số
    w = 3 * math.sin(TAU * ph)
    _seg(ctx, (-26, -124 - bob), (-34, -268 - bob), 3, WOOD)
    _poly(ctx, [(-34, -268 - bob), (-68, -262 - bob + w), (-70, -222 - bob + w), (-34, -226 - bob)], cover)
    txt = kit.get("chu_tren_co", CHU_MAC_DINH) or CHU_MAC_DINH
    if _CJK.search(txt) is None:
        txt = CHU_MAC_DINH
    ctx.select_font_face("Noto Serif CJK SC", 0, 1)
    ctx.set_font_size(24)
    ext = ctx.text_extents(txt)
    ctx.move_to(-52 - ext.width / 2, -238 - bob + w)
    _c(ctx, (1, 0.92, 0.55))
    ctx.show_text(txt)

    # đùi xa (tối) và đùi gần: đùi nằm ngang trên yên, đầu gối ép xuống yên
    _seg(ctx, (hip[0] - 4, hip[1] + 2), (hip[0] + 14, hip[1] + 4), 10, shade(pants, 0.8))
    knee = (hip[0] + 22, hip[1] + 6 + 2 * sw)
    foot = (hip[0] + 20, hip[1] + 26)
    _seg(ctx, hip, knee, 11, pants)
    _seg(ctx, knee, foot, 10, pants)
    _poly(ctx, [(foot[0] - 4, foot[1] - 2), (foot[0] + 9, foot[1] - 2),
                (foot[0] + 9, foot[1] + 4), (foot[0] - 4, foot[1] + 4)], DARK, lw=1)

    # thân: áo, giáp lamellar, đai và cổ áo màu SASH
    torso = [(hip[0] - 11, hip[1]), (hip[0] + 11, hip[1]), (sh[0] + 10, sh[1]), (sh[0] - 10, sh[1])]
    _poly(ctx, torso, cloth)
    _poly(ctx, [(hip[0] - 10, hip[1] - 6), (hip[0] + 10, hip[1] - 6), (sh[0] + 9, sh[1] + 3), (sh[0] - 9, sh[1] + 3)],
          armor, lw=1.5)
    for i in range(1, 4):
        y = (hip[1] - 6) + ((sh[1] + 3) - (hip[1] - 6)) * i / 4
        _seg(ctx, (hip[0] - 9, y), (hip[0] + 9, y), 0.9, shade(armor, 0.7), outline=False)
    _seg(ctx, (hip[0] - 11, hip[1] - 7), (hip[0] + 11, hip[1] - 7), 4, SASH, outline=False)
    _poly(ctx, [(sh[0] - 8, sh[1] + 1), (sh[0] + 8, sh[1] + 1), (sh[0], sh[1] + 7)], SASH, lw=1)
    _rim(ctx, [(hip[0] + 5, hip[1]), (hip[0] + 11, hip[1]), (sh[0] + 10, sh[1]), (sh[0] + 4, sh[1] + 2)])

    # cánh tay: tay kéo dây (sau) và tay cầm cung (trước)
    bh = (sh[0] + 36, sh[1] + P["bow_y"])
    hd = (sh[0] + 26 - 20 * d, sh[1] + 4 - 2 * d)
    elb_b = (sh[0] + 14 - 8 * d, sh[1] + 22)
    elb_f = (sh[0] + 20, sh[1] + 12)
    _seg(ctx, sh, elb_b, 7, shade(cloth, 0.85))
    _seg(ctx, elb_b, hd, 6, shade(cloth, 0.85))
    _circle(ctx, hd[0], hd[1], 3, skin, lw=1)
    _circle(ctx, sh[0] - 8, sh[1] + 1, 6.5, armor, lw=1.5)

    # đầu, cổ, mũ
    hx, hy = sh[0] + 3, sh[1] - 14
    _seg(ctx, (sh[0], sh[1] - 2), (hx, hy + 4), 6, shade(skin, 0.9), outline=False)
    _face(ctx, hx, hy, expr, mouth, skin, 1.0)
    _helmet(ctx, hx, hy, 1.0, kit)

    # cánh tay cầm cung
    _seg(ctx, sh, elb_f, 7, cloth)
    _seg(ctx, elb_f, bh, 6, cloth)
    _circle(ctx, bh[0], bh[1], 3.2, skin, lw=1)

    # cung và dây
    c = (bh[0] - 12, bh[1])
    tipT = (c[0] + 30 * math.cos(-1.0), c[1] + 30 * math.sin(-1.0))
    tipB = (c[0] + 30 * math.cos(1.0), c[1] + 30 * math.sin(1.0))
    ctx.new_path()
    ctx.arc(c[0], c[1], 30, -1.0, 1.0)
    ctx.set_line_width(4.5)
    _c(ctx, OUTLINE)
    ctx.stroke_preserve()
    ctx.set_line_width(2.6)
    _c(ctx, WOOD)
    ctx.stroke()
    ctx.move_to(*tipT)
    ctx.line_to(*hd)
    ctx.line_to(*tipB)
    ctx.set_line_width(0.8)
    _c(ctx, (0.92, 0.90, 0.85))
    ctx.stroke()

    # tên: nằm trên dây khi kéo, bay đi sau khi thả
    if P["arrow"] is None and d > 0.05:
        _seg(ctx, hd, (bh[0] + 10, bh[1]), 1.2, (0.55, 0.40, 0.25), outline=False)
    elif P["arrow"] is not None:
        x = bh[0] + 14 + P["arrow"] * 200
        _seg(ctx, (x - 16, bh[1]), (x, bh[1]), 1.3, (0.85, 0.85, 0.80), outline=False)
        _poly(ctx, [(x, bh[1] - 1.8), (x + 4, bh[1]), (x, bh[1] + 1.8)], (0.25, 0.25, 0.28), outline=False)
    if P["flash"] > 0:
        _circle(ctx, bh[0] + 18, bh[1], 7, (1, 0.9, 0.5), outline=False)


# ------------------------------------------------------------ cận cảnh
def _bust(ctx, kit, expr, mouth):
    cloth, armor, trim, skin, cover = _kit(kit)
    ctx.save()
    _poly(ctx, [(-80, 80), (-72, -2), (-32, -12), (32, -12), (72, -2), (80, 80)], cloth)
    _poly(ctx, [(-52, 80), (-46, 12), (0, 6), (46, 12), (52, 80)], armor, lw=2)
    for i in range(3):
        _seg(ctx, (-46, 22 + i * 14), (46, 22 + i * 14), 1.2, shade(armor, 0.7), outline=False)
    _seg(ctx, (-50, 44), (50, 44), 7, SASH, outline=False)
    _poly(ctx, [(-20, -12), (0, 14), (20, -12)], SASH, lw=1.5)
    _poly(ctx, [(-14, -14), (14, -14), (14, -4), (-14, -4)], shade(skin, 0.9), lw=1)
    _rim(ctx, [(46, 12), (72, -2), (80, 80), (52, 80)])
    _face(ctx, 0, -42, expr, mouth, skin, sc=2.6)
    _helmet(ctx, 0, -42, 2.6, kit)
    ctx.restore()


# ------------------------------------------------------------ API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân ngồi ngựa, gốc ở điểm chạm đất, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
    anim: idle | walk | run | attack | die | dead. expr: neutral | angry | determined | sad | shout | smile | fear.
    mouth: X | A | E | I | O | U | F."""
    if view == "bust":
        _bust(ctx, kit, expr, mouth)
        return
    P = _pose(anim, ph)
    ctx.save()
    _shadow(ctx, 18, 135)
    if P["rot"]:
        ctx.rotate(math.radians(P["rot"]))
    _horse(ctx, kit, P, ph)
    _rider(ctx, kit, P, expr, mouth, ph)
    ctx.restore()
