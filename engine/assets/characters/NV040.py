# -*- coding: utf-8 -*-
"""NV040 Đỗ Anh Hàn: văn nhân, mưu sĩ của cuộc khởi nghĩa (năm 713/722 và 766–791).

Trang phục theo kit K28: áo the nâu, viền vàng nhạt, nón lá, không vũ khí, không mũ quan.
Vẽ bằng cairo theo kiểu cắt giấy: viền nâu sẫm, mảng màu phẳng, ánh sáng từ phía trên bên trái.
view="full": toàn thân, gốc ở điểm chạm đất, 100 đơn vị = 1,8 m.
view="bust": cận cảnh nửa người, gốc ở giữa ngực, đầu cao khoảng 60 đơn vị; nón lá đội trên đầu.
"""
import math
from engine.rig import pose, _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV040", "ten": "Đỗ Anh Hàn", "height": 1.0}

TAU = math.tau
INK = (0.12, 0.08, 0.06)
HAIR = (0.10, 0.08, 0.07)
BEARD = (0.70, 0.68, 0.64)
STRAW = (0.88, 0.78, 0.48)
STRAW_DK = (0.60, 0.48, 0.24)
PAPER = (0.97, 0.95, 0.90)

# Lông mày: (độ hạ đầu ngoài, độ hạ đầu trong) theo đơn vị mặt (R = 10)
BROW = {"neutral": (-0.4, 0.0), "smile": (-0.4, -0.2), "angry": (-0.6, 1.0),
        "determined": (0.2, 0.5), "sad": (0.3, -1.2), "fear": (-0.8, -1.2), "shout": (-1.2, 0.8)}
# Độ cong khóe miệng: +1 cười, -1 buồn
CURVE = {"neutral": 0.0, "smile": 1.0, "angry": -0.5, "determined": -0.3,
         "sad": -1.0, "fear": 0.0, "shout": 0.0}
# Khẩu hình: (rộng, cao) của miệng mở; đủ khác nhau để đọc được
VISEME = {"X": (3.0, 0.0), "A": (4.4, 5.0), "E": (4.8, 2.6), "I": (4.6, 1.4),
          "O": (2.8, 3.8), "U": (2.0, 2.4), "F": (3.6, 1.2)}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _line(ctx, pts, w, rgb):
    ctx.set_line_cap(1)
    ctx.set_line_join(1)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.set_line_width(w)
    _c(ctx, rgb)
    ctx.stroke()


# ---------------------------------------------------------------- khuôn mặt
def _eye(ctx, x, y, expr, k=1.0):
    """Mắt trong hệ mặt R = 10, tâm đầu ở gốc, mặt quay sang phải. k: tỉ lệ (mắt xa nhỏ hơn)."""
    if expr == "smile":
        _line(ctx, [(x - 1.0 * k, y + 0.3), (x, y - 0.6 * k), (x + 1.0 * k, y + 0.3)], 0.9, INK)
        return
    if expr in ("shout", "fear"):
        r = (1.3 if expr == "shout" else 1.5) * k
        _circle(ctx, x, y, r, PAPER, outline=True, lw=0.35)
        _circle(ctx, x + (0.2 if expr == "shout" else -0.2), y + 0.1, 0.6 * k, INK, outline=False)
        return
    _circle(ctx, x, y + 0.2, 0.95 * k, INK, outline=False)
    _circle(ctx, x - 0.25 * k, y - 0.1, 0.28 * k, PAPER, outline=False)   # điểm sáng
    if expr == "angry":
        _line(ctx, [(x - 1.3 * k, y - 1.0), (x + 1.2 * k, y - 0.1)], 0.9, INK)
    elif expr == "sad":
        _line(ctx, [(x - 1.2 * k, y - 0.2), (x + 1.2 * k, y - 0.9)], 0.9, INK)
    elif expr == "determined":
        _line(ctx, [(x - 1.3 * k, y - 0.5), (x + 1.3 * k, y - 0.5)], 1.0, INK)


def _mouth(ctx, mouth, expr):
    w, h = VISEME.get(mouth, VISEME["X"])
    c = CURVE.get(expr, 0.0)
    cx, cy = 6.0 + (0.4 if mouth in ("U", "O") else 0.0), 4.7
    if expr == "shout" and mouth == "X":
        w, h = 4.2, 4.6
    if expr == "fear" and mouth in ("X", "I"):
        w, h = 2.4, 2.6
    yc = cy - c * 0.8
    L, R = (cx - w / 2, yc), (cx + w / 2, yc)
    if h < 0.5:                                  # ngậm môi: m, b, p
        ctx.move_to(*L)
        ctx.curve_to(cx - 1.0, yc + 0.6 - c * 0.5, cx + 1.0, yc + 0.6 - c * 0.5, *R)
        ctx.set_line_width(1.0)
        _c(ctx, INK)
        ctx.stroke()
        return
    top, bot = yc - h / 2, yc + h / 2 + 0.2
    ctx.move_to(*L)
    ctx.curve_to(cx - w * 0.25, top, cx + w * 0.25, top, *R)
    ctx.curve_to(cx + w * 0.3, bot, cx - w * 0.3, bot, *L)
    ctx.close_path()
    _c(ctx, (0.30, 0.09, 0.08))
    ctx.fill_preserve()
    ctx.set_line_width(0.45)
    _c(ctx, OUTLINE)
    ctx.stroke()
    if h > 2.2:                                   # lưỡi
        _circle(ctx, cx, bot - 0.7, min(1.2, w * 0.25), (0.75, 0.30, 0.28), outline=False)
    if mouth == "F":                              # răng trên chạm môi dưới
        _poly(ctx, [(cx - w * 0.35, top + 0.2), (cx + w * 0.35, top + 0.2),
                    (cx + w * 0.35, top + 0.9), (cx - w * 0.35, top + 0.9)],
              PAPER, outline=False)


def _face(ctx, expr, mouth):
    """Lông mày, mắt, mũi, ria, râu dê và miệng (góc 3/4 nhìn sang phải)."""
    o_, i_ = BROW.get(expr, BROW["neutral"])
    _line(ctx, [(1.4, -4.6 + o_), (5.0, -4.6 + i_)], 1.3, HAIR)       # lông mày gần
    _line(ctx, [(6.0, -4.6 + i_ * 0.9), (8.6, -4.6 + o_ * 0.6)], 1.0, HAIR)  # lông mày xa
    _eye(ctx, 3.2, -1.7, expr)                                         # mắt gần
    _eye(ctx, 7.3, -1.6, expr, 0.75)                                   # mắt xa
    _line(ctx, [(8.4, -0.6), (10.0, 2.0), (8.5, 2.6)], 0.8, OUTLINE)   # mũi
    # ria mép rủ hai bên
    _poly(ctx, [(3.4, 3.0), (6.6, 2.7), (8.9, 3.0), (6.8, 3.9), (3.0, 4.8)], BEARD, outline=False)
    _mouth(ctx, mouth, expr)
    _poly(ctx, [(4.6, 6.3), (8.0, 6.0), (6.6, 12.5)], BEARD, lw=0.6)    # râu dê


def _hat(ctx):
    """Nón lá đặt quanh gốc đầu (hệ tọa độ đầu, R = 10)."""
    ctx.save()
    ctx.translate(0, -10)
    ctx.scale(1.5, 0.4)
    ctx.arc(0, 0, 10, 0, TAU)
    ctx.restore()
    _c(ctx, STRAW)
    ctx.fill_preserve()
    ctx.set_line_width(1.8)
    _c(ctx, OUTLINE)
    ctx.stroke()
    _poly(ctx, [(-7.5, -10.2), (7.5, -10.2), (0, -24)], STRAW, lw=1.8)
    _poly(ctx, [(0.5, -10.4), (7.2, -10.4), (0.3, -23.2)], shade(STRAW, 0.82), outline=False)  # mặt tối
    for dx in (-4, 0, 4):
        _line(ctx, [(0, -23.5), (dx * 1.1, -11)], 0.6, STRAW_DK)
    _line(ctx, [(-13, -9.6), (-3, -7.6), (8, -7.4)], 0.9, STRAW_DK)   # mép dưới vành


def _head(ctx, kit, expr, mouth, with_hat=True):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    _circle(ctx, 0, 0, 10, skin)
    # đổ khối: ánh sáng trên-trái, liềm tối bên phải/dưới
    ctx.save()
    ctx.arc(0, 0, 10, 0, TAU)
    ctx.clip()
    ctx.new_path()
    ctx.rectangle(-20, -20, 40, 40)
    ctx.arc(-2.4, -2.6, 10, 0, TAU)
    ctx.set_fill_rule(1)
    _c(ctx, shade(skin, 0.78), 0.8)
    ctx.fill()
    ctx.restore()
    _circle(ctx, -3.2, 1.2, 2.0, shade(skin, 0.88), lw=0.8)        # vành tai
    _circle(ctx, -3.2, 1.2, 0.8, shade(skin, 0.7), outline=False)
    _poly(ctx, [(-9.6, 0.5), (-8, -7), (-1, -10.4), (5, -8.6), (3.5, -6.2), (-3, -6.0), (-5.5, -2.5)],
          HAIR, outline=False)
    _circle(ctx, -8.2, -3.0, 3.6, HAIR, outline=False)            # búi tóc
    _circle(ctx, -9.2, -3.8, 1.0, (0.35, 0.30, 0.28), outline=False)
    _face(ctx, expr, mouth)
    if with_hat:
        _hat(ctx)


# ---------------------------------------------------------------- thân (toàn thân)
def _leg(ctx, hip, lg, col):
    k = _pt(hip, lg[0], 24)
    f = _pt(k, lg[0] - lg[1], 22)
    _seg(ctx, hip, k, 8, col)
    _seg(ctx, k, f, 7, col)
    _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 8, f[1] - 2), (f[0] + 8, f[1] + 3), (f[0] - 3, f[1] + 3)],
          INK, lw=0.8)


def _arm(ctx, sh, a, cloth, skin, trim):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 14)
    _seg(ctx, sh, e, 11, cloth)
    _seg(ctx, e, h, 9.5, cloth)
    _seg(ctx, mix(e, h, 0.82), h, 10.5, trim, outline=False)     # viền tay áo
    _circle(ctx, h[0], h[1], 3.4, skin, lw=1.2)
    return h


def _draw_full(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#795548"))
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    pants = shade(cloth, 0.6)
    p = pose(anim, ph, "wave") if anim == "attack" else pose(anim, ph)
    sway = math.sin(TAU * ph)

    # bóng đổ dưới chân (ánh sáng từ trên bên trái: bóng lệch về phải)
    ctx.save()
    ctx.translate(6, 1)
    ctx.scale(1.0, 0.18)
    ctx.arc(0, 0, 38, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.28)
    ctx.fill()

    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)

    _arm(ctx, sh, p["armB"], shade(cloth, 0.8), skin, trim)        # tay xa
    _leg(ctx, hip, p["legB"], shade(pants, 0.85))
    _leg(ctx, hip, p["legF"], pants)
    _seg(ctx, sh, head, 6, skin)                                    # cổ

    # thân áo the: gấu áo đung đưa theo bước chân
    fl = 1.5 * sway if anim in ("walk", "run") else 0.0
    robe = [(sh[0] - 11, sh[1]), (sh[0] + 11, sh[1]), (hip[0] + 20 + fl, hip[1] + 34), (hip[0] - 20 + fl, hip[1] + 34)]
    _poly(ctx, robe, cloth)
    _poly(ctx, [(sh[0] + 1, sh[1]), (sh[0] + 11, sh[1]), (hip[0] + 20 + fl, hip[1] + 34), (hip[0] + 4 + fl, hip[1] + 34)],
          shade(cloth, 0.78), outline=False)
    _line(ctx, [(sh[0] - 8, sh[1] + 4), (hip[0] - 16 + fl, hip[1] + 30)], 2.0, mix(cloth, (1, 1, 1), 0.22))
    _poly(ctx, [(sh[0] - 7, sh[1] - 2), (sh[0] + 6, sh[1] - 2), (sh[0] + 1, sh[1] + 10)], trim, lw=1.0)
    _seg(ctx, (hip[0] - 19, hip[1] + 2), (hip[0] + 19, hip[1] + 2), 3, trim, outline=False)   # đai
    _seg(ctx, (hip[0] - 17 + fl, hip[1] + 33), (hip[0] + 19 + fl, hip[1] + 33), 2.5, trim, outline=False)  # gấu

    _arm(ctx, sh, p["armF"], cloth, skin, trim)                     # tay gần

    ctx.save()
    ctx.translate(*head)
    ctx.scale(0.95, 0.95)
    _head(ctx, kit, expr, mouth, with_hat=True)
    ctx.restore()
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _draw_bust(ctx, kit, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#795548"))
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    s = math.sin(TAU * ph)
    up = max(0.0, s)
    ctx.save()
    ctx.translate(0, 1.0 * s)                                   # nhịp thở

    # cổ và thân áo the
    _poly(ctx, [(-9, -32), (9, -32), (9, -14), (-9, -14)], skin, lw=1.5)
    _poly(ctx, [(-12, -28), (12, -28), (44, -16), (50, 90), (-50, 90), (-44, -16)], cloth)
    _poly(ctx, [(12, -28), (44, -16), (50, 90), (10, 90)], shade(cloth, 0.78), outline=False)
    _line(ctx, [(-30, -8), (-38, 70)], 3.0, mix(cloth, (1, 1, 1), 0.2))
    _poly(ctx, [(-10, -28), (10, -28), (0, -6)], trim, lw=1.5)   # cổ áo chữ V
    _poly(ctx, [(-9, -32), (9, -32), (9, -26), (0, -22), (-9, -26)], shade(skin, 0.72), outline=False)  # bóng cằm
    _line(ctx, [(-14, 40), (14, 40)], 2.0, trim)

    # tay trái rủ tự nhiên
    _seg(ctx, (-40, -14), (-46, 30), 16, cloth)
    _seg(ctx, (-46, 30), (-46, 44), 3, trim, outline=False)
    _circle(ctx, -46, 48, 6, skin, lw=1.5)
    # tay phải đưa lên, cử chỉ diễn thuyết theo nhịp
    hx, hy = 44 + 5 * s, -12 - 10 * up
    _seg(ctx, (40, -14), (48, 8), 16, cloth)
    _seg(ctx, (48, 8), (hx, hy), 14, cloth)
    _seg(ctx, (48, 8), (hx, hy), 2, shade(cloth, 0.8), outline=False)
    _circle(ctx, hx, hy, 6, skin, lw=1.5)

    # đầu cao khoảng 60 đơn vị (R = 30) tại (0, -55), đội nón lá hơi ngửa ra sau
    ctx.save()
    ctx.translate(0, -55 + 0.6 * s)
    ctx.scale(3.0, 3.0)
    _head(ctx, kit, expr, mouth, with_hat=False)
    ctx.save()
    ctx.translate(-1.0, 0.8)
    ctx.rotate(-0.12)
    _hat(ctx)
    ctx.restore()
    ctx.restore()
    ctx.restore()


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Đỗ Anh Hàn. Xem chú thích đầu module về tham số."""
    if mouth not in VISEME:
        mouth = "X"
    if expr not in BROW:
        expr = "neutral"
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _draw_bust(ctx, kit, ph, expr, mouth)
    else:
        _draw_full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
