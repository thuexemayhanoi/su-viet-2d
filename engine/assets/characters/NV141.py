# -*- coding: utf-8 -*-
"""NV141 - Lê Ngân, Tướng Lam Sơn (năm 1425). Vẽ cutout 2D bằng cairo.

view="full": gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
view="bust": cận cảnh nửa người, gốc ở giữa ngực, đầu cao khoảng 60 đơn vị.
Nguồn sáng: phía trên-trái (buổi sớm), mặt tối ở phía phải.
Chỉ dùng math, cairo và engine.rig (tiện ích + tư thế)."""
import math
from engine.rig import (pose, _seg, _poly, _circle, _pt, _helmet, _weapon,
                        hex2rgb, shade, mix)

META = {"id": "NV141", "ten": "Lê Ngân", "height": 1.0}

TAU = math.tau
EXPRS = ("neutral", "angry", "determined", "sad", "shout", "smile", "fear")
VISEMES = ("X", "A", "E", "I", "O", "U", "F")
HOUSE = hex2rgb("#186A3B")          # màu chủ đạo của nhân vật (từ series bible)
INK = (0.10, 0.07, 0.05)            # nét viền nâu sẫm
BROW = (0.12, 0.08, 0.06)
MOUTH_IN = (0.25, 0.08, 0.06)
TEETH = (0.96, 0.94, 0.88)
LIPS = (0.55, 0.28, 0.22)

# (dy ngoài, dy trong) của lông mày theo biểu cảm; dương = thấp hơn
BROW_SET = {
    "neutral": (0.0, 0.0), "angry": (-0.9, 0.9), "determined": (0.0, 0.4),
    "sad": (0.7, -0.9), "shout": (-1.0, -1.0), "smile": (-0.2, -0.2),
    "fear": (-1.0, -1.3),
}
MOUTH_CORNER = {"smile": -0.7, "sad": 0.8, "angry": 0.5, "determined": 0.3,
                "fear": 0.0, "shout": 0.2, "neutral": 0.0}
DEFAULT_KIT = {"mu": "conical_bronze", "khien": "none", "mau_ao": "#1B5E20",
               "mau_giap": "#5D4037", "mau_vien": "#FFD54F", "mau_da": "#B07A4F",
               "mau_co": "#1B5E20"}


def _k(kit, key):
    return hex2rgb(kit.get(key, DEFAULT_KIT[key]))


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, a=1.0):
    ctx.save()
    ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a); ctx.fill()


def _shade_poly(ctx, pts, a=0.22):
    """Lớp tối phủ lên nửa khuất sáng (bên phải)."""
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _c(ctx, (0.05, 0.03, 0.02), a); ctx.fill()


def _limb(ctx, p, q, w, col):
    """Chi cắt giấy: viền + mặt tối bên phải + dải sáng bên trái."""
    _seg(ctx, p, q, w, shade(col, 0.70))
    _seg(ctx, (p[0] - 1.0, p[1] - 0.5), (q[0] - 1.0, q[1] - 0.5), w * 0.55, col, outline=False)


def _ground(ctx, x, y, rx, ry):
    """Bóng đổ dưới chân, lệch về phía phải vì nguồn sáng ở trái."""
    _ell(ctx, x + 8, y + 1.5, rx, ry, (0.05, 0.04, 0.03), 0.35)


def _eye(ctx, x, y, r, dark, closed):
    if closed:
        ctx.set_line_cap(1); ctx.set_line_width(0.6); _c(ctx, dark)
        ctx.move_to(x - 1.1, y); ctx.line_to(x + 1.1, y + 0.3); ctx.stroke()
        return
    _circle(ctx, x, y, r, (0.08, 0.05, 0.04), outline=False)
    _circle(ctx, x + 0.4, y - 0.4, 0.3, (1, 1, 1), outline=False)


def _face(ctx, kit, expr, mouth, anim):
    """Vẽ mắt, lông mày, mũi, râu, miệng trong hệ tọa độ đầu (R = 10)."""
    skin = _k(kit, "mau_da")
    dark = shade(skin, 0.6)
    closed = anim == "dead"
    ey = 1.3
    r_eye = 1.5 if expr in ("shout", "fear") else 1.0
    if expr == "smile":
        closed = True
    E1, E2 = 3.0, 6.6
    # mắt
    if expr == "determined":
        _eye(ctx, E1, ey, 0.8, dark, False); _eye(ctx, E2, ey, 0.8, dark, False)
        for ex in (E1, E2):
            _seg(ctx, (ex - 1.4, ey - 0.8), (ex + 1.4, ey - 0.6), 0.6, dark, outline=False)
    else:
        _eye(ctx, E1, ey, r_eye, dark, closed)
        _eye(ctx, E2, ey, r_eye, dark, closed)
    # lông mày: dải tối giản, không đè lên mũ
    bo, bi = BROW_SET.get(expr, (0.0, 0.0))
    by = -1.6
    _seg(ctx, (1.8, by + bo), (4.4, by + bi), 0.9, BROW, outline=False)
    _seg(ctx, (5.6, by + bi), (8.0, by + bo), 0.9, BROW, outline=False)
    # mũi và râu
    _seg(ctx, (7.4, 2.4), (8.2, 3.7), 0.6, shade(skin, 0.6), outline=False)
    _poly(ctx, [(1.6, 6.2), (8.6, 5.6), (7.4, 12.4), (3.6, 11.4)], (0.12, 0.09, 0.07), outline=False)
    _mouth(ctx, mouth, expr)


def _mouth(ctx, vis, expr):
    mx, my = 5.6, 5.4
    c = MOUTH_CORNER.get(expr, 0.0)
    sz = 1.2 if expr == "shout" else (0.9 if expr == "fear" else 1.0)
    if vis == "X":                     # ngậm: môi khép, nhếch theo cảm xúc
        ctx.set_line_cap(1); ctx.set_line_width(0.75); _c(ctx, MOUTH_IN)
        ctx.move_to(mx - 2.0, my + c)
        ctx.curve_to(mx - 0.8, my - c, mx + 0.8, my - c, mx + 2.0, my + c)
        ctx.stroke()
    elif vis == "A":                   # a, ă, â: há to
        _ell(ctx, mx, my, 1.6, 2.2 * sz, MOUTH_IN)
        _ell(ctx, mx, my + 1.0, 1.0, 0.6, (0.72, 0.32, 0.30))
    elif vis == "E":                   # e, ê: há vừa, dẹt
        _ell(ctx, mx + 0.2, my, 2.1, 1.3 * sz, MOUTH_IN)
    elif vis == "I":                   # i, y: cười hé, răng trên
        _ell(ctx, mx, my + 0.1, 2.3, 0.6 * sz, MOUTH_IN)
        _poly(ctx, [(mx - 2.0, my - 0.7), (mx + 2.0, my - 0.7), (mx + 2.0, my - 0.1), (mx - 2.0, my - 0.1)],
              TEETH, outline=False)
    elif vis == "O":                   # o, ô, ơ: tròn
        _ell(ctx, mx, my, 1.3, 1.5 * sz, MOUTH_IN)
    elif vis == "U":                   # u, ư: môi chu nhỏ
        _circle(ctx, mx, my, 1.4, LIPS, outline=False)
        _ell(ctx, mx, my, 0.8, 0.8 * sz, MOUTH_IN)
    elif vis == "F":                   # ph, v: răng trên chạm môi dưới
        _poly(ctx, [(mx - 1.5, my - 1.6), (mx + 1.5, my - 1.6), (mx + 1.5, my - 0.8), (mx - 1.5, my - 0.8)],
              TEETH, outline=False)
        _ell(ctx, mx, my - 0.1, 1.7, 0.7, LIPS)
        _seg(ctx, (mx - 1.6, my - 0.1), (mx + 1.6, my - 0.1), 0.5, MOUTH_IN, outline=False)


def _head(ctx, hx, hy, R, kit, expr, mouth, anim):
    skin = _k(kit, "mau_da")
    dark = shade(skin, 0.72)
    ctx.save()
    ctx.translate(hx, hy)
    k = R / 10.0
    ctx.scale(k, k)
    _circle(ctx, 0, 0, 10, dark, lw=1.6)              # bóng: nửa phải tối
    _circle(ctx, -0.4, -0.4, 9.3, skin, lw=1.2)        # mặt sáng
    _circle(ctx, -8.4, 1.6, 2.0, skin, lw=1.0)         # tai
    _helmet(ctx, kit.get("mu", DEFAULT_KIT["mu"]), 0, 0, kit)   # mũ đồng hình nón
    _face(ctx, kit, expr, mouth, anim)
    ctx.restore()


def _deck(ctx):
    """Sàn thuyền dưới chân: nơi nhân vật đứng khi ở trên thuyền."""
    wood = (0.42, 0.28, 0.16)
    _ground(ctx, 0, 0, 44, 6)
    _poly(ctx, [(-58, 0), (58, 0), (62, 8), (-54, 8)], wood, lw=1.5)
    for x in (-30, 0, 30):
        _seg(ctx, (x, 1), (x - 2, 7), 0.8, shade(wood, 0.7), outline=False)


def _full(ctx, kit, anim, ph, expr, mouth):
    p = pose(anim, ph, "thrust")
    cloth = _k(kit, "mau_ao")
    armor = _k(kit, "mau_giap")
    trim = _k(kit, "mau_vien")
    pants = shade(cloth, 0.6)
    _deck(ctx)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)

    def leg(lg):
        kn = _pt(hip, lg[0], 25)
        ft = _pt(kn, lg[0] - lg[1], 24)
        _limb(ctx, hip, kn, 9, pants)
        _limb(ctx, kn, ft, 8, pants)
        _poly(ctx, [(ft[0] - 3, ft[1] - 3), (ft[0] + 9, ft[1] - 2), (ft[0] + 9, ft[1] + 3), (ft[0] - 3, ft[1] + 3)],
              (0.15, 0.10, 0.07), lw=1)

    def arm(a):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _limb(ctx, sh, e, 7, cloth)
        _limb(ctx, e, h, 6, cloth)
        _circle(ctx, h[0], h[1], 3.2, _k(kit, "mau_da"), lw=1)
        return h, a[0] + a[1]

    # áo choàng sau lưng (màu chủ đạo, viền vàng)
    _poly(ctx, [(sh[0] - 3, sh[1] - 2), (sh[0] + 4, sh[1]), (hip[0] - 14, hip[1] + 40),
                (hip[0] - 36, hip[1] + 34), (hip[0] - 30, hip[1] + 10)], shade(HOUSE, 0.85), lw=1.5)
    _seg(ctx, (hip[0] - 36, hip[1] + 33), (hip[0] - 14, hip[1] + 39), 1.8, trim, outline=False)
    # tay sau + giáo
    hB, aB = arm(p["armB"])
    _weapon(ctx, "spear", hB, aB, kit, p["flash"], ph)
    leg(p["legB"])
    # thân: áo lục, giáp lục phiến màu nâu, viền vàng
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, cloth)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, armor, lw=1.5)
    for i in range(1, 4):
        t = i / 4
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1, shade(armor, 0.65), outline=False)
    _seg(ctx, vest[3], vest[2], 1.6, trim, outline=False)
    _shade_poly(ctx, [vest[1], vest[2], (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (mid[0] + 10 * n[0], mid[1] + 10 * n[1])])
    # váy áo viền vàng
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 14, hip[1] + 15), (hip[0] + 15, hip[1] + 15), 2.5, trim, outline=False)
    leg(p["legF"])
    # đầu, mũ, râu
    _head(ctx, head[0], head[1], 9.5, kit, expr, mouth, anim)
    # tay trước
    hF, aF = arm(p["armF"])
    ctx.restore()


def _bust(ctx, kit, ph, expr, mouth, anim):
    cloth = _k(kit, "mau_ao")
    armor = _k(kit, "mau_giap")
    trim = _k(kit, "mau_vien")
    skin = _k(kit, "mau_da")
    breath = 1.2 * math.sin(TAU * ph)
    ctx.save()
    ctx.translate(0, breath)
    # cổ
    _poly(ctx, [(-12, -26), (12, -26), (12, -6), (-12, -6)], shade(skin, 0.9), lw=2)
    # thân áo
    _poly(ctx, [(-62, 90), (-60, -4), (-34, -14), (0, -10), (34, -14), (60, -4), (62, 90)], cloth, lw=2.5)
    # giáp ngực + phiến
    _poly(ctx, [(-42, -8), (0, -2), (42, -8), (40, 52), (0, 60), (-40, 52)], armor, lw=2)
    for y in (8, 22, 36, 50):
        _seg(ctx, (-40 + 0.4 * (y - 8) * 0, y), (40, y), 1.0, shade(armor, 0.65), outline=False)
    for x in (-14, 14):
        _seg(ctx, (x, 0), (x * 1.05, 56), 1.0, shade(armor, 0.65), outline=False)
    _seg(ctx, (-42, -8), (0, -2), 2.5, trim, outline=False)
    _seg(ctx, (0, -2), (42, -8), 2.5, trim, outline=False)
    _seg(ctx, (-40, 52), (40, 52), 2.2, trim, outline=False)
    _shade_poly(ctx, [(0, -2), (42, -8), (40, 52), (0, 60)], 0.2)
    _shade_poly(ctx, [(34, -14), (60, -4), (62, 90), (34, 90)], 0.22)
    # bờ vai (pauldron)
    for sx in (-1, 1):
        _ell(ctx, sx * 50, -6, 16, 12, armor)
        _seg(ctx, (sx * 40, -10), (sx * 60, -4), 2, trim, outline=False)
    # đầu lớn, cao khoảng 60 đơn vị
    _head(ctx, 0, -50, 28, kit, expr, mouth, anim)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Lê Ngân. kit: dict quân phục K22; anim: idle|walk|run|attack|die|dead;
    view: full|bust; expr: neutral|angry|determined|sad|shout|smile|fear;
    mouth: X|A|E|I|O|U|F (khẩu hình tiếng Việt)."""
    kit = dict(DEFAULT_KIT, **(kit or {}))
    if expr not in EXPRS:
        expr = "neutral"
    if mouth not in VISEMES:
        mouth = "X"
    ph = float(ph) % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth, anim)
    else:
        if anim not in ("idle", "walk", "run", "attack", "die", "dead"):
            anim = "idle"
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
