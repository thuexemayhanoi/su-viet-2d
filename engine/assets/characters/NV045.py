# -*- coding: utf-8 -*-
"""NV045 – Khúc Hạo, Tiết độ sứ, nhà cải cách (năm 905–930).
Vẽ kiểu cắt giấy (cutout) bằng cairo. Chỉ dùng math, cairo và engine.rig."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV045", "ten": "Khúc Hạo", "height": 1.0,
        "phe": "Việt", "vai_tro": "Tiết độ sứ, nhà cải cách",
        "vu_khi": "Bút", "cuoi": "Ngựa", "mau": "#76448A"}

TAU = math.tau
INK = (0.10, 0.07, 0.05)
WOOD = (0.45, 0.30, 0.15)
PAPER = (0.95, 0.92, 0.82)
LIP_RED = (0.55, 0.22, 0.20)
CAP_BLACK = (0.05, 0.05, 0.05)


def _rgba(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _ell(ctx, x, y, rx, ry, col, outline=False, lw=1.0):
    """Ellipse đặc (fill) bằng cách scale ctx."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.05), max(ry, 0.05))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _rgba(ctx, col)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _rgba(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _curve(ctx, pts, w, col):
    ctx.move_to(*pts[0])
    ctx.curve_to(*pts[1], *pts[2], *pts[3])
    ctx.set_line_cap(1)
    ctx.set_line_width(w)
    _rgba(ctx, col)
    ctx.stroke()


# ---------------------------------------------------------------- khuôn mặt
def _brows_eyes(ctx, x, y, expr):
    """x,y: tâm đầu (đơn vị đầu r = 9.5). Mặt hướng sang phải, 3/4."""
    inn, lift, r_eye = 0.0, 0.0, 1.25
    if expr == "angry":
        inn = 1.6
    elif expr == "determined":
        inn = 0.6
    elif expr == "sad":
        inn = -1.4
    elif expr == "fear":
        lift = -1.6
        r_eye = 1.7
    elif expr == "shout":
        inn = 1.8
    elif expr == "smile":
        inn = -0.3
    by = y - 3.8 + lift
    # lông mày: đầu trong (gần sống mũi) lệch theo inn, đầu ngoài ngược lại
    _seg(ctx, (x + 0.4, by - 0.3 * inn), (x + 3.4, by + inn), 1.1, INK, outline=False)
    _seg(ctx, (x + 4.6, by + inn), (x + 7.6, by - 0.3 * inn), 1.1, INK, outline=False)
    if expr == "smile":
        # mắt cong cười
        _curve(ctx, [(x + 1.0, y - 1.0), (x + 1.8, y - 2.4), (x + 2.6, y - 2.4), (x + 3.2, y - 1.0)], 0.9, INK)
        _curve(ctx, [(x + 5.0, y - 1.0), (x + 5.6, y - 2.4), (x + 6.4, y - 2.4), (x + 7.0, y - 1.0)], 0.9, INK)
    else:
        _ell(ctx, x + 2.1, y - 1.2, r_eye * 0.9, r_eye, INK)
        _ell(ctx, x + 6.1, y - 1.2, r_eye * 0.9, r_eye, INK)
        _ell(ctx, x + 2.4, y - 1.6, 0.35, 0.35, (1, 1, 1))
        _ell(ctx, x + 6.4, y - 1.6, 0.35, 0.35, (1, 1, 1))


def _mouth(ctx, mx, my, mouth, expr, skin):
    c = {"smile": 1.0, "angry": -0.9, "sad": -1.0, "fear": -0.4,
         "shout": -0.2, "determined": -0.3}.get(expr, 0.0)
    big = 1.5 if expr in ("shout", "fear") else 1.0
    m = (mouth or "X").upper()
    if m == "X":                       # ngậm: m, b, p
        _curve(ctx, [(mx - 2.2, my - 1.2 * c), (mx - 0.8, my + 0.7), (mx + 0.8, my + 0.7),
                     (mx + 2.2, my - 1.2 * c)], 1.1, INK)
    elif m == "A":                     # a, ă, â: mở rộng
        _ell(ctx, mx, my, 2.1 * big, 2.2 * big, LIP_RED)
        _ell(ctx, mx, my + 1.2 * big, 1.1 * big, 0.6 * big, (0.85, 0.45, 0.42))
    elif m == "E":                     # e, ê: mở vừa, môi kéo
        _ell(ctx, mx, my, 2.5, 1.25 * big, LIP_RED)
        _curve(ctx, [(mx - 2.6, my - 0.4 * c), (mx - 1.5, my - 0.5), (mx + 1.5, my - 0.5),
                     (mx + 2.6, my - 0.4 * c)], 0.6, INK)
    elif m == "I":                     # i, y: môi kéo ngang mỏng
        _ell(ctx, mx, my, 2.7, 0.65 * big, LIP_RED)
    elif m == "O":                     # o, ô, ơ: tròn
        _ell(ctx, mx, my, 1.1, 1.5 * big, LIP_RED)
    elif m == "U":                     # u, ư: chu môi nhỏ
        _ell(ctx, mx + 0.4, my, 0.9, 0.9, LIP_RED, outline=True, lw=0.6)
    elif m == "F":                     # ph, v: răng trên chạm môi dưới
        _poly(ctx, [(mx - 1.9, my - 1.0), (mx + 1.9, my - 1.0), (mx + 1.9, my - 0.1), (mx - 1.9, my - 0.1)],
              PAPER, outline=False)
        _ell(ctx, mx, my + 0.5, 1.9, 0.9, shade(skin, 0.85), outline=True, lw=0.5)


def _face(ctx, x, y, expr, mouth, skin):
    """Vẽ mặt (không gồm mũ). x,y tâm đầu, đơn vị đầu r=9.5."""
    _brows_eyes(ctx, x, y, expr)
    # sống mũi và cánh mũi
    _seg(ctx, (x + 4.2, y - 0.5), (x + 5.4, y + 2.6), 0.8, shade(skin, 0.7), outline=False)
    _seg(ctx, (x + 5.0, y + 2.8), (x + 3.6, y + 2.9), 0.8, shade(skin, 0.7), outline=False)
    # ria mép và râu dê trung niên
    _seg(ctx, (x + 2.5, y + 3.6), (x + 6.6, y + 3.6), 1.4, (0.16, 0.13, 0.12), outline=False)
    _poly(ctx, [(x + 2.6, y + 5.0), (x + 6.6, y + 5.0), (x + 5.6, y + 10.6), (x + 3.4, y + 10.6)],
          (0.16, 0.13, 0.12), outline=False)
    _mouth(ctx, x + 4.6, y + 5.6 if mouth.upper() != "X" else y + 5.2, mouth, expr, skin)


def _hat(ctx, x, y, kit):
    """Nón đồng hình nón (conical_bronze theo kit): vành ở trên lông mày."""
    metal = mix(hex2rgb(kit["mau_giap"]), (0.8, 0.6, 0.2), 0.5)
    trim = hex2rgb(kit["mau_vien"])
    _poly(ctx, [(x - 9.5, y - 4.5), (x + 9.5, y - 4.5), (x + 5.5, y - 13.0), (x - 5.5, y - 13.0)], metal)
    _poly(ctx, [(x - 15.5, y - 5.0), (x + 15.5, y - 5.0), (x + 12.5, y - 3.2), (x - 12.5, y - 3.2)], metal)
    _poly(ctx, [(x - 9.5, y - 7.0), (x + 9.5, y - 7.0), (x + 9.5, y - 5.6), (x - 9.5, y - 5.6)], trim, lw=1.0)
    _circle(ctx, x, y - 14.0, 1.6, trim, outline=False)


def _head(ctx, hx, hy, kit, expr, mouth, skin):
    hair = (0.08, 0.06, 0.05)
    _circle(ctx, hx - 4.5, hy - 8.5, 4.2, hair, outline=False)      # búi tóc sau nón
    _circle(ctx, hx, hy, 9.5, skin)
    _face(ctx, hx, hy, expr, mouth, skin)
    _hat(ctx, hx, hy, kit)


# ---------------------------------------------------------------- vật phẩm
def _brush(ctx, hand, ang):
    """Bút lông: cán gỗ, đầu bút đen, dải tua kem. ang đo từ phương thẳng xuống."""
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    tip = (hand[0] + d[0] * 34, hand[1] + d[1] * 34)
    _seg(ctx, (hand[0] - d[0] * 4, hand[1] - d[1] * 4), tip, 2.2, WOOD)
    _circle(ctx, tip[0] + d[0] * 2, tip[1] + d[1] * 2, 2.8, CAP_BLACK, outline=False)
    mid = (hand[0] + d[0] * 6, hand[1] + d[1] * 6)
    _seg(ctx, mid, (mid[0] - d[1] * 2.5, mid[1] + d[0] * 2.5), 2.2, PAPER, outline=False)


def _notebook(ctx, cx, cy, purple, kit):
    """Sổ hộ tịch: bìa tím, trang kem, gáy vàng viền."""
    trim = hex2rgb(kit["mau_vien"])
    _poly(ctx, [(cx - 8, cy - 6), (cx + 8, cy - 6), (cx + 8, cy + 6), (cx - 8, cy + 6)], purple, lw=1.4)
    _poly(ctx, [(cx - 6.5, cy - 4.5), (cx + 6.5, cy - 4.5), (cx + 6.5, cy + 4.5), (cx - 6.5, cy + 4.5)], PAPER, outline=False)
    for i in range(3):
        yy = cy - 2.5 + i * 2.5
        _seg(ctx, (cx - 4.5, yy), (cx + 4.5, yy), 0.5, (0.45, 0.40, 0.30), outline=False)
    _seg(ctx, (cx - 8, cy - 6), (cx - 8, cy + 6), 1.5, trim, outline=False)


def _arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    _seg(ctx, sh, e, 8, col)
    _seg(ctx, e, h, 7, col)
    _circle(ctx, h[0], h[1], 3.2, skin, lw=1.0)
    return h


# ---------------------------------------------------------------- toàn thân
def _leg(ctx, hip, lg, col, shoe):
    k = _pt(hip, lg[0], 25)
    f = _pt(k, lg[0] - lg[1], 24)
    _seg(ctx, hip, k, 9, col)
    _seg(ctx, k, f, 8, col)
    _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)], shoe, lw=1)


def _full(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit["mau_ao"])
    armor = hex2rgb(kit["mau_giap"])
    trim = hex2rgb(kit["mau_vien"])
    skin = hex2rgb(kit["mau_da"])
    purple = hex2rgb(META["mau"])
    pants = shade(cloth, 0.6)
    shoe = (0.12, 0.09, 0.07)
    s = math.sin(TAU * ph)
    p = pose(anim if anim in ("walk", "run", "die", "dead", "attack") else "idle", ph, "wave")
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    # tay cầm bút/sổ: sổ luôn trước ngực; bút ở tay sau
    if anim == "attack":
        k = 0.5 - 0.5 * math.cos(TAU * min(ph, 0.6) / 0.6)
        armB = (70 + 15 * k, 10 - 10 * k)            # giơ bút chỉ huy
        armF = (30, 70)
    elif anim in ("walk", "run"):
        armB = (30 + 30 * s, 40)
        armF = (25, 70)
    elif anim in ("die", "dead"):
        armB, armF = p["armB"], p["armF"]
    else:
        armB = (26 + 6 * s, 30)
        armF = (25, 70)
    bob = p["bob"]
    hip = (0, -50 - bob)
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    # bóng đổ dưới chân (nguồn sáng trên trái nên bóng lệch phải)
    if p["rot"] == 0:
        ctx.save()
        ctx.translate(8, 0)
        ctx.scale(1.0, 0.13)
        ctx.arc(0, 0, 44, 0, TAU)
        ctx.restore()
        ctx.set_source_rgba(0, 0, 0, 0.28)
        ctx.fill()

    # cánh tay xa + bút
    hB = _arm(ctx, sh, armB, shade(cloth, 0.78), skin)
    if anim == "attack" or anim in ("die", "dead"):
        _brush(ctx, hB, armB[0] * 0 + armB[0] + 0)
    _leg(ctx, hip, p["legB"], shade(pants, 0.8), shoe)

    # áo dài: thân + váy
    torso = [(hip[0] - 12 * n[0], hip[1] - 12 * n[1]), (hip[0] + 12 * n[0], hip[1] + 12 * n[1]),
             (sh[0] + 10 * n[0], sh[1] + 10 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])]
    skirt = [(hip[0] - 13, hip[1] - 2), (hip[0] + 13, hip[1] - 2), (hip[0] + 21, hip[1] + 44), (hip[0] - 21, hip[1] + 44)]
    _poly(ctx, skirt, shade(cloth, 0.92), lw=2)
    _poly(ctx, torso, cloth, lw=2.2)
    # ánh sáng: mảng sáng trái, bóng tối phải
    _poly(ctx, [(sh[0] - 9 * n[0], sh[1] - 9 * n[1]), (sh[0] - 3 * n[0], sh[1] - 3 * n[1]),
                (hip[0] - 4 * n[0], hip[1] - 4 * n[1]), (hip[0] - 9 * n[0], hip[1] - 9 * n[1])],
          mix(cloth, (1, 1, 1), 0.14), outline=False)
    _poly(ctx, [(sh[0] + 4 * n[0], sh[1] + 4 * n[1]), (sh[0] + 10 * n[0], sh[1] + 10 * n[1]),
                (hip[0] + 12 * n[0], hip[1] + 12 * n[1]), (hip[0] + 4 * n[0], hip[1] + 4 * n[1])],
          shade(cloth, 0.72), outline=False)
    # cổ áo chéo, nẹp vàng, đai giáp nâu
    collar = [(sh[0] + 6 * n[0], sh[1] + 6 * n[1]), (sh[0] - 4 * n[0], sh[1] - 4 * n[1]),
              (hip[0] + 2 * n[0] - 2 * n[1], hip[1] + 2 * n[1] + 2 * n[0] - 2 * n[1])]
    _poly(ctx, collar, mix(cloth, (1, 1, 1), 0.35), outline=False)
    _seg(ctx, (sh[0] + 6 * n[0], sh[1] + 6 * n[1]), (hip[0] + 1 * n[0], hip[1] + 1 * n[1]), 1.3, trim, outline=False)
    _poly(ctx, [(hip[0] - 13, hip[1] - 1), (hip[0] + 13, hip[1] - 1), (hip[0] + 13, hip[1] + 3), (hip[0] - 13, hip[1] + 3)],
          armor, lw=1.2)
    # thắt lưng: dải tím của quan Tiết độ sứ
    _seg(ctx, (hip[0] - 12, hip[1] + 1), (hip[0] + 12, hip[1] + 1), 3, purple, outline=False)
    _seg(ctx, (hip[0] + 8, hip[1] + 4), (hip[0] + 14, hip[1] + 22), 2.2, purple)
    _seg(ctx, (hip[0] - 1, hip[1] + 3), (hip[0] + 2, hip[1] + 14), 1.8, shade(purple, 0.8), outline=False)
    # chân trước (dưới vạt áo)
    _leg(ctx, hip, p["legF"], pants, shoe)

    # tay trước + sổ hộ tịch
    hF = _arm(ctx, sh, armF, cloth, skin)
    _notebook(ctx, hF[0] + 3, hF[1] - 1, purple, kit)
    _circle(ctx, hF[0], hF[1], 3.2, skin, lw=1.0)
    # đầu
    _head(ctx, head[0], head[1], kit, expr, mouth, skin)


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, ph, expr, mouth):
    cloth = hex2rgb(kit["mau_ao"])
    armor = hex2rgb(kit["mau_giap"])
    trim = hex2rgb(kit["mau_vien"])
    skin = hex2rgb(kit["mau_da"])
    purple = hex2rgb(META["mau"])
    breath = 0.6 * math.sin(TAU * ph)
    shake = 0.8 * math.sin(TAU * ph * 3) if expr == "shout" else 0.0
    ctx.scale(2.0, 2.0)                       # gốc giữa ngực; đầu cao khoảng 60 đơn vị
    # tay bút ở bên phải (sau thân)
    hB = _arm(ctx, (15, -12 + breath), (-40, 0), shade(cloth, 0.78), skin)
    _brush(ctx, hB, 40)
    # thân áo
    torso = [(-17, -14 + breath), (17, -14 + breath), (21, 36), (-21, 36)]
    _poly(ctx, torso, cloth, lw=1.8)
    _poly(ctx, [(9, -14 + breath), (17, -14 + breath), (21, 36), (12, 36)], shade(cloth, 0.72), outline=False)
    _poly(ctx, [(-17, -14 + breath), (-12, -14 + breath), (-14, 36), (-21, 36)], mix(cloth, (1, 1, 1), 0.12), outline=False)
    _poly(ctx, [(-6, -14 + breath), (6, -14 + breath), (0, 6)], mix(cloth, (1, 1, 1), 0.35), outline=False)
    _seg(ctx, (-6, -14 + breath), (0, 6), 1.2, trim, outline=False)
    _seg(ctx, (6, -14 + breath), (0, 6), 1.2, trim, outline=False)
    _poly(ctx, [(-21, 19), (21, 19), (21, 23), (-21, 23)], armor, lw=1.2)
    _seg(ctx, (-20, 21), (20, 21), 2.6, purple, outline=False)
    # cánh tay trái + sổ hộ tịch đặt trước ngực
    hF = _arm(ctx, (-15, -12 + breath), (22, 40), cloth, skin)
    _notebook(ctx, 2, 4, purple, kit)
    _circle(ctx, hF[0], hF[1], 2.8, skin, lw=0.8)
    # đầu
    _head(ctx, 0 + shake, -31 + breath * 0.5, kit, expr, mouth, skin)


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở chạm đất (100 đơn vị = 1,8 m).
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
    anim: idle | walk | run | attack | die | dead. expr: neutral | angry | determined |
    sad | shout | smile | fear. mouth: X | A | E | I | O | U | F."""
    ctx.save()
    try:
        if view == "bust":
            _bust(ctx, kit, ph % 1.0, expr, mouth)
        else:
            _full(ctx, kit, anim, ph % 1.0, expr, mouth)
    finally:
        ctx.restore()
