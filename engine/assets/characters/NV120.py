# -*- coding: utf-8 -*-
"""NV120 - A Lý Hải Nha, tướng Nguyên Mông (năm 1285).

Vẽ bằng cairo theo kiểu cắt giấy: nét viền nâu sẫm, mảng màu phẳng,
một nguồn sáng từ trên-trái (mặt tối ở bên phải), bóng đổ dưới chân.
view="full": toàn thân, gốc ở điểm chạm đất, 100 đơn vị = 1,8 m, quay mặt sang phải.
view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
"""
import math
from engine.rig import _seg, _poly, _circle, _pt, pose, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV120", "ten": "A Lý Hải Nha", "height": 1.0, "phe": "Nguyên Mông",
        "thoi_ky": "năm 1285", "vai_tro": "Tướng", "mau": "#1A5276",
        "kit": "K16", "vu_khi": "Kiếm cong", "cuoi": "Ngựa Mông Cổ", "tao_hinh": "Râu rậm"}

TAU = math.tau
HAIR = (0.12, 0.08, 0.06)
BEARD = (0.20, 0.15, 0.12)
GREY = (0.46, 0.44, 0.42)
FUR = (0.82, 0.76, 0.64)
FUR_D = (0.56, 0.46, 0.34)
IRON = (0.78, 0.78, 0.82)
DARK = (0.10, 0.07, 0.05)
BOOT = (0.16, 0.11, 0.08)
LIP = (0.78, 0.42, 0.36)
MOUTH_IN = (0.08, 0.01, 0.01)
TOOTH = (0.98, 0.96, 0.90)
HILITE = (1.0, 0.95, 0.82)
WHITE = (0.96, 0.95, 0.92)

# (y đuôi trong, y đuôi ngoài) - y lớn hơn = thấp hơn. Trong thấp + ngoài cao = giận.
BROW = {"neutral": (-5.6, -5.8), "angry": (-2.6, -7.8), "determined": (-4.6, -5.4),
        "sad": (-7.4, -4.4), "shout": (-8.0, -8.0), "fear": (-8.6, -6.8), "smile": (-6.2, -6.8)}
# (cỡ mắt, có lòng trắng)
EYE = {"neutral": (1.5, False), "angry": (1.2, False), "determined": (1.0, False),
       "sad": (1.4, False), "shout": (2.1, True), "fear": (2.3, True), "smile": (0.8, False)}
# (độ cong khóe môi: âm = nhếch lên)
MOUTH_CURVE = {"neutral": (0.0, 0.0), "smile": (-2.2, 1.6), "sad": (1.6, -1.8),
               "angry": (0.8, -0.2), "fear": (0.4, -0.6), "determined": (0.0, 0.0),
               "shout": (0.0, 0.0)}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, cx, cy, rx, ry, rgb, outline=False, lw=0.8):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _lit(ctx, cx, cy, r, base, depth=0.4, amt=0.8):
    """Mặt tối đổ khối bên phải hình tròn (liềm), nguồn sáng trên-trái."""
    ts = [-math.pi / 2 + math.pi * i / 8 for i in range(9)]
    pts = [(cx + r * math.cos(t), cy + r * math.sin(t)) for t in ts]
    pts += [(cx + r * (1 - depth) * math.cos(t), cy + r * math.sin(t)) for t in reversed(ts)]
    _poly(ctx, pts, shade(base, amt), outline=False)


def _quad(ctx, p0, c, p1):
    c1 = (p0[0] + 2 / 3 * (c[0] - p0[0]), p0[1] + 2 / 3 * (c[1] - p0[1]))
    c2 = (p1[0] + 2 / 3 * (c[0] - p1[0]), p1[1] + 2 / 3 * (c[1] - p1[1]))
    ctx.move_to(*p0); ctx.curve_to(c1[0], c1[1], c2[0], c2[1], p1[0], p1[1])


# ---------------------------------------------------------------- khẩu hình
def _mouth(ctx, v, expr):
    cy = 4.6
    sc = 1.4 if expr == "shout" else 1.25
    if v == "X" and expr == "shout":
        v = "A"
    if v == "X":                             # ngậm môi: m, b, p
        ce, cc = MOUTH_CURVE.get(expr, (0.0, 0.0))
        _quad(ctx, (-4.0, cy + ce), (0, cy + cc), (4.0, cy + ce))
        ctx.set_line_width(2.0); _c(ctx, DARK); ctx.stroke()
        _quad(ctx, (-3.2, cy + ce + 1.2), (0, cy + cc + 1.6), (3.2, cy + ce + 1.2))
        ctx.set_line_width(1.1); _c(ctx, LIP); ctx.stroke()
        return
    if v == "A":                             # a, ă, â: há rộng, có lưỡi
        _ell(ctx, 0, cy, 3.2 * sc, 3.0 * sc, MOUTH_IN, outline=True, lw=0.9)
        _ell(ctx, 0, cy + 1.4 * sc, 2.2 * sc, 1.1 * sc, (0.62, 0.22, 0.20))
        _poly(ctx, [(-2.6, cy - 2.2), (2.6, cy - 2.2), (2.6, cy - 1.2), (-2.6, cy - 1.2)], TOOTH, outline=False)
    elif v == "E":                           # e, ê: ngang vừa, răng trên
        _ell(ctx, 0, cy, 3.8 * sc, 2.0 * sc, MOUTH_IN, outline=True, lw=0.9)
        _poly(ctx, [(-2.8, cy - 1.4), (2.8, cy - 1.4), (2.8, cy - 0.3), (-2.8, cy - 0.3)], TOOTH, outline=False)
    elif v == "I":                           # i, y: môi kéo dẹt, khép hờ, không lộ răng
        _quad(ctx, (-4.0, cy), (0, cy + 1.2), (4.0, cy))
        ctx.set_line_width(2.4); _c(ctx, DARK); ctx.stroke()
        _quad(ctx, (-3.2, cy - 0.4), (0, cy + 0.4), (3.2, cy - 0.4))
        ctx.set_line_width(1.0); _c(ctx, LIP); ctx.stroke()
    elif v == "O":                           # o, ô, ơ: tròn, môi dày viền sáng, lòng tối rõ
        _ell(ctx, 0, cy, 3.4 * sc, 3.4 * sc, LIP, outline=True, lw=1.1)
        _ell(ctx, 0, cy, 2.0 * sc, 2.2 * sc, MOUTH_IN)
        _ell(ctx, -0.8, cy - 1.0, 0.8, 0.5, (0.45, 0.2, 0.18))
    elif v == "U":                           # u, ư: chu môi nhọn, lòng tối rộng
        _poly(ctx, [(-2.8, cy - 1.6), (2.8, cy - 1.6), (3.2, cy + 0.2), (1.6, cy + 2.0),
                    (-1.6, cy + 2.0), (-3.2, cy + 0.2)], LIP, lw=1.0)
        _poly(ctx, [(-1.6, cy - 0.7), (1.6, cy - 0.7), (1.6, cy + 1.0), (-1.6, cy + 1.0)], MOUTH_IN, outline=False)
    elif v == "F":                           # ph, v: răng trên chạm môi dưới
        _poly(ctx, [(-3.0, cy - 2.4), (3.0, cy - 2.4), (3.0, cy - 0.2), (-3.0, cy - 0.2)], TOOTH, outline=False)
        _ell(ctx, 0, cy + 1.0, 3.0, 1.2, LIP, outline=True, lw=0.8)


# ---------------------------------------------------------------- mặt (đầu tâm (0,0), r=9.5)
def _face(ctx, kit, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#C9A27A"))
    sk_d = shade(skin, 0.78)
    for ex in (-9.2, 9.2):
        _circle(ctx, ex, 0.5, 2.2, sk_d, lw=0.8)
    _circle(ctx, 0, 0, 9.5, skin, lw=1.2)
    _lit(ctx, 0, 0, 9.5, skin, depth=0.36, amt=0.82)
    _seg(ctx, (-6.2, -4.6), (-3.2, -7.0), 0.9, HILITE, outline=False)
    _ell(ctx, 0.6, -5.4, 8.0, 1.3, shade(skin, 0.74))
    ry, white = EYE.get(expr, EYE["neutral"])
    bi, bo = BROW.get(expr, BROW["neutral"])
    for side in (-1, 1):
        ex = side * 3.6
        if white:
            _ell(ctx, ex, -1.8, 2.5, ry * 0.9, WHITE, outline=True, lw=0.6)
        _ell(ctx, ex, -1.8, 1.5, ry, DARK)
        _seg(ctx, (ex - 1.0, -1.8 - ry * 0.45), (ex + 0.5, -1.8 - ry * 0.45), 0.7, HILITE, outline=False)
        if expr in ("angry", "determined"):  # mí sụp
            k = 2.2 if expr == "angry" else 1.8
            _poly(ctx, [(ex - k, -3.8), (ex + k, -3.8), (ex + k, -2.6), (ex - k, -2.6)], skin, outline=False)
        _seg(ctx, (side * 1.4, bi), (side * 5.8, bo), 1.9, HAIR, outline=False)
    _seg(ctx, (0, -1.2), (0.9, 2.0), 0.9, sk_d, outline=False)
    _seg(ctx, (-1.0, 2.2), (1.4, 2.2), 0.9, sk_d, outline=False)
    fold = {"smile": 1.2, "angry": 0.9, "determined": 0.7, "shout": 0.8}.get(expr, 0.3)
    for side in (-1, 1):
        _seg(ctx, (side * 3.0, 2.6), (side * 4.8, 5.4 + (0.8 if expr == "smile" else 0)), 0.9 * fold + 0.4,
             sk_d, outline=False)
    if expr in ("angry", "determined", "shout"):
        for y in (-7.4, -6.6):
            _seg(ctx, (-3.0, y), (3.0, y), 0.6, sk_d, outline=False)
    beard = [(-8.6, 0.8), (-7.4, 7.5), (-4.0, 12.6), (0, 14.6), (4.0, 12.6), (7.4, 7.5),
             (8.6, 0.8), (5.6, 2.2), (0, 2.6), (-5.6, 2.2)]
    _poly(ctx, beard, BEARD, lw=0.9)
    for x in (-5.5, -2.5, 0.5, 3.5, 6.2):
        _seg(ctx, (x, 7.0), (x * 0.9, 12.0), 0.7, GREY, outline=False)
    for side in (-1, 1):
        _poly(ctx, [(side * 4.6, 2.2), (side * 0.4, 2.9), (side * 0.6, 3.9), (side * 3.8, 3.8)], BEARD, lw=0.6)
    _ell(ctx, 0, 4.6, 5.0, 3.9, shade(skin, 0.95))
    _mouth(ctx, mouth, expr)


def _hat(ctx, kit):
    cover = hex2rgb(kit.get("mau_co", "#0D2A4A"))
    trim = hex2rgb(kit.get("mau_vien", "#90CAF9"))
    for side in (-1, 1):
        _poly(ctx, [(side * 10, -6), (side * 12.5, 2), (side * 9, 4.5), (side * 8, -3)], FUR_D, lw=1.0)
    _poly(ctx, [(-7, -7), (7, -7), (5.5, -17), (-5.5, -17)], cover, lw=1.2)
    _poly(ctx, [(2, -7), (7, -7), (5.5, -17), (2.5, -17)], shade(cover, 0.7), outline=False)
    _poly(ctx, [(-11, -5.5), (11, -5.5), (10, -10.5), (-10, -10.5)], FUR, lw=1.1)
    _poly(ctx, [(3, -5.5), (11, -5.5), (10, -10.5), (3, -10.5)], shade(FUR, 0.8), outline=False)
    for x in (-7.5, 0, 7.5):
        _circle(ctx, x, -11.2, 2.4, FUR, lw=0.7)
    _circle(ctx, 0, -17.5, 1.6, trim, lw=0.8)


def _neck(ctx, skin, base, top):
    """Cổ nối đầu với thân, tối ở bên phải."""
    _poly(ctx, [(base[0] - 4, base[1]), (base[0] + 4, base[1]), (top[0] + 4, top[1]), (top[0] - 4, top[1])],
          shade(skin, 0.9), lw=1.0)
    _poly(ctx, [(base[0] + 1, base[1]), (base[0] + 4, base[1]), (top[0] + 4, top[1]), (top[0] + 1, top[1])],
          shade(skin, 0.68), outline=False)


# ---------------------------------------------------------------- vũ khí, cánh tay
def _saber(ctx, hand, ang, kit):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    trim = hex2rgb(kit.get("mau_vien", "#90CAF9"))
    tip = (hand[0] + d[0] * 44, hand[1] + d[1] * 44)
    mid = (hand[0] + d[0] * 22 - n[0] * 5, hand[1] + d[1] * 22 - n[1] * 5)
    ctx.move_to(*hand); ctx.curve_to(mid[0], mid[1], mid[0], mid[1], tip[0], tip[1])
    ctx.set_line_width(5); _c(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(3); _c(ctx, IRON); ctx.stroke()
    _seg(ctx, (hand[0] + n[0] * 5, hand[1] + n[1] * 5), (hand[0] - n[0] * 5, hand[1] - n[1] * 5), 2.4, trim)
    _circle(ctx, hand[0], hand[1], 1.6, trim, outline=False)


def _limb_arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    _seg(ctx, sh, e, 7, col); _seg(ctx, e, h, 6, shade(col, 0.9))
    _circle(ctx, h[0], h[1], 3.4, skin, lw=1)
    return h, a[0] + a[1]


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#1F3A5F"))
    armor = hex2rgb(kit.get("mau_giap", "#6D4C41"))
    skin = hex2rgb(kit.get("mau_da", "#C9A27A"))
    trim = hex2rgb(kit.get("mau_vien", "#90CAF9"))
    sash = hex2rgb(META["mau"])
    pants = shade(cloth, 0.6)
    p = pose(anim, ph, "slash")
    # bóng dưới chân vẽ TRƯỚC phép xoay để không bị nghiêng khi chết
    ctx.save(); ctx.translate(12, 0); ctx.scale(40, 6); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.28); ctx.fill()
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))

    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 14)

    def leg(lg, col):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col); _seg(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 4, f[1] - 4), (f[0] + 10, f[1] - 3), (f[0] + 10, f[1] + 4), (f[0] - 4, f[1] + 4)],
              BOOT, lw=1)
        _seg(ctx, (f[0] - 4, f[1] + 3), (f[0] + 10, f[1] + 3), 1.2, shade(BOOT, 0.6), outline=False)

    hB, aB = _limb_arm(ctx, sh, p["armB"], shade(cloth, 0.8), skin)
    _saber(ctx, hB, aB, kit)
    leg(p["legB"], shade(pants, 0.85))

    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    hL = (hip[0] - 11 * n[0], hip[1] - 11 * n[1]); hR = (hip[0] + 11 * n[0], hip[1] + 11 * n[1])
    sL = (sh[0] - 9 * n[0], sh[1] - 9 * n[1]); sR = (sh[0] + 9 * n[0], sh[1] + 9 * n[1])
    _neck(ctx, skin, (sh[0], sh[1] - 2), (head[0], head[1] + 6))
    _poly(ctx, [hL, hR, sR, sL], cloth, lw=1.6)
    _poly(ctx, [mix(hL, hR, 0.55), hR, sR, mix(sL, sR, 0.55)], shade(cloth, 0.72), outline=False)
    L0, R0 = mix(hL, sL, 0.3), mix(hR, sR, 0.3)
    _poly(ctx, [L0, R0, sR, sL], armor, lw=1.4)
    _poly(ctx, [mix(L0, R0, 0.6), R0, sR, mix(L0, sL, 0.6)], shade(armor, 0.7), outline=False)
    _seg(ctx, L0, R0, 1.2, trim, outline=False)
    for t in (-1, -0.5, 0, 0.5, 1):
        _circle(ctx, sh[0] + t * 9, sh[1] - 3, 2.8, FUR, lw=0.8)
    _seg(ctx, (hip[0] - 12, hip[1] - 4), (hip[0] + 12, hip[1] - 4), 4, sash, outline=False)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.9), lw=1.4)
    leg(p["legF"], pants)

    ctx.save(); ctx.translate(head[0], head[1]); ctx.scale(1.15, 1.15)
    _face(ctx, kit, expr, mouth)
    _hat(ctx, kit)
    ctx.restore()

    _limb_arm(ctx, sh, p["armF"], cloth, skin)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh nửa người
def _bust(ctx, kit, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#1F3A5F"))
    armor = hex2rgb(kit.get("mau_giap", "#6D4C41"))
    trim = hex2rgb(kit.get("mau_vien", "#90CAF9"))
    skin = hex2rgb(kit.get("mau_da", "#C9A27A"))
    sash = hex2rgb(META["mau"])
    # bóng đổ dưới nửa người
    ctx.save(); ctx.translate(0, 62); ctx.scale(56, 7); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.25); ctx.fill()
    _neck(ctx, skin, (0, -26), (0, -42))
    # vai và tay: hai khối tròn hai bên, tối bên phải
    for sx in (-1, 1):
        _circle(ctx, sx * 46, -14, 16, cloth, lw=2.0)
        _poly(ctx, [(sx * 52, -22), (sx * 60, -2), (sx * 56, 30), (sx * 50, 26)], shade(cloth, 0.72), outline=False)
    # thân: vai có khối tròn, nối liền bằng đường cong
    ctx.move_to(-50, 60); ctx.line_to(-50, -8)
    ctx.curve_to(-50, -22, -40, -26, -28, -27); ctx.line_to(28, -27)
    ctx.curve_to(40, -26, 50, -22, 50, -8); ctx.line_to(50, 60); ctx.close_path()
    _c(ctx, cloth); ctx.fill_preserve(); ctx.set_line_width(2.0); _c(ctx, OUTLINE); ctx.stroke()
    _poly(ctx, [(16, -26), (40, -22), (50, -8), (50, 60), (16, 60)], shade(cloth, 0.72), outline=False)
    _seg(ctx, (-40, -18), (-22, -24), 3.0, mix(cloth, (1, 1, 1), 0.18), outline=False)
    _poly(ctx, [(-30, -22), (30, -22), (28, 60), (-28, 60)], armor, lw=1.6)
    _poly(ctx, [(14, -22), (28, -22), (28, 60), (16, 60)], shade(armor, 0.7), outline=False)
    _seg(ctx, (-28, 60), (-30, -22), 1.2, trim, outline=False)
    _seg(ctx, (28, 60), (30, -22), 1.2, trim, outline=False)
    for t in (-30, -15, 0, 15, 30):
        _circle(ctx, t, -26, 3.6, FUR, lw=0.9)
    _poly(ctx, [(-52, 24), (52, 24), (52, 32), (-52, 32)], sash, lw=1.2)
    _poly(ctx, [(20, 24), (52, 24), (52, 32), (20, 32)], shade(sash, 0.72), outline=False)
    _ell(ctx, 0, 28, 2.8, 2.8, trim, outline=True, lw=0.8)
    ctx.save(); ctx.translate(0, -52); ctx.scale(2.2, 2.2)
    _face(ctx, kit, expr, mouth)
    _hat(ctx, kit)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    kit = kit or {}
    if expr not in BROW:
        expr = "neutral"
    if mouth not in ("X", "A", "E", "I", "O", "U", "F"):
        mouth = "X"
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, expr, mouth)
    else:
        _full(ctx, kit, anim, ph % 1.0, expr, mouth)
    ctx.restore()
