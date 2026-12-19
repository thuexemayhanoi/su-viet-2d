# -*- coding: utf-8 -*-
"""NV028 - Triệu Túc, Hào trưởng Chu Diên (542–544), phe Vạn Xuân.
Vẽ cutout bằng cairo. Full: gốc ở điểm chạm đất, 100 đơn vị = 1,8 m, quay mặt sang phải.
Bust: cận cảnh nửa người, gốc ở giữa ngực, phóng to 2,4 lần."""
import math
from engine.rig import _seg, _poly, _pt, hex2rgb, shade, mix, OUTLINE, pose, _weapon

META = {"id": "NV028", "ten": "Triệu Túc", "height": 1.0}

TAU = math.tau
CHAR_RGB = hex2rgb("#7B241C")          # màu nhân vật: áo choàng, dải lưng
HAIR = (0.10, 0.08, 0.07)
GREY = (0.62, 0.60, 0.58)
BRONZE = (0.55, 0.42, 0.20)
BROW = (0.12, 0.09, 0.07)
LIP = (0.55, 0.22, 0.18)
TEETH = (0.96, 0.94, 0.88)
BUST_K = 2.4
BUST_DY = 72                           # gốc bust = ngực (y = -72 trong hệ toàn thân)

EXPR = {
    "neutral":    dict(brow=0.0,  eye=0.75, curve=0.0,  open=0.6, shout=0.0),
    "angry":      dict(brow=1.8,  eye=0.45, curve=-0.7, open=0.5, shout=0.0),
    "determined": dict(brow=0.9,  eye=0.60, curve=-0.2, open=0.4, shout=0.0),
    "sad":        dict(brow=-1.5, eye=0.60, curve=-1.0, open=0.5, shout=0.0),
    "shout":      dict(brow=1.0,  eye=0.90, curve=-0.3, open=1.0, shout=1.0),
    "smile":      dict(brow=-0.5, eye=0.50, curve=0.9,  open=0.5, shout=0.0),
    "fear":       dict(brow=-1.8, eye=1.10, curve=-0.4, open=1.0, shout=0.0),
}

# khẩu hình: (rx, ry) mở; None = khép; F = răng trên chạm môi dưới
VISEME = {
    "X": None,
    "A": (1.5, 1.9),
    "E": (2.1, 1.0),
    "I": (2.3, 0.45),
    "O": (1.1, 1.2),
    "U": (0.8, 0.7),
    "F": "F",
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _lit(ctx, pts, rgb, lw=2.0):
    """Mảng màu phẳng + mặt tối đổ khối bên phải (nguồn sáng từ trên-trái)."""
    _poly(ctx, pts, rgb, lw=lw)
    cx = sum(p[0] for p in pts) / len(pts)
    ctx.save()
    _path(ctx, pts)
    ctx.clip()
    ctx.rectangle(cx + 2, -800, 800, 900)
    _c(ctx, (0.05, 0.02, 0.0), 0.22)
    ctx.fill()
    ctx.restore()


def _shadow(ctx, w):
    """Bóng đổ dưới chân, lệch nhẹ về phía sáng ngược."""
    ctx.save()
    ctx.translate(8, 0)
    ctx.scale(1, 0.16)
    ctx.arc(0, 0, w, 0, TAU)
    ctx.restore()
    _c(ctx, (0, 0, 0), 0.32)
    ctx.fill()


def _ell(ctx, cx, cy, rx, ry, rgb):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb)
    ctx.fill()


# ---------------------------------------------------------------- mặt (hệ local, bán kính 10)
def _face(ctx, skin, expr, mouth):
    E = EXPR.get(expr, EXPR["neutral"])
    # tóc sau gáy, tai
    _ell(ctx, -4.5, -3.0, 5.5, 5.5, HAIR)
    _ell(ctx, 0, 0, 10, 10, skin)
    ctx.arc(0, 0, 10, 0, TAU)
    _c(ctx, OUTLINE, 1.0); ctx.set_line_width(0.9); ctx.stroke()
    _ell(ctx, -1.8, 0.6, 2.0, 2.4, shade(skin, 0.92))
    # nếp trán (uy nghiêm)
    _seg(ctx, (2.2, -7.0), (6.8, -6.8), 0.5, shade(skin, 0.7), outline=False)
    _seg(ctx, (2.6, -5.6), (6.6, -5.4), 0.4, shade(skin, 0.7), outline=False)
    # lông mày: đầu trong nghiêng theo cảm xúc
    _seg(ctx, (2.6, -4.6 + E["brow"] * 0.6), (7.0, -5.4), 1.3, BROW, outline=False)
    # mắt
    ry = 0.2 + 0.5 * E["eye"]
    for ex in (3.2, 6.2):
        _ell(ctx, ex, -2.0, 1.1, ry, (0.06, 0.04, 0.03))
        if E["brow"] > 1.0:   # mí trên xếch khi giận
            _seg(ctx, (ex - 1.3, -2.4 + E["brow"] * 0.12), (ex + 1.3, -2.8), 0.7, (0.06, 0.04, 0.03), outline=False)
    # mũi
    _seg(ctx, (7.6, -0.8), (8.5, 1.6), 0.9, shade(skin, 0.8), outline=False)
    # ria mép + râu cằm (có sợi bạc)
    _poly(ctx, [(5.6, 3.0), (9.0, 2.8), (8.6, 3.9), (5.8, 4.0)], HAIR, outline=False)
    _poly(ctx, [(4.0, 5.2), (8.2, 5.0), (7.6, 8.8), (6.4, 12.0), (4.6, 9.2)], HAIR, lw=0.8)
    _seg(ctx, (5.6, 6.6), (5.3, 10.6), 0.5, GREY, outline=False)
    _seg(ctx, (7.0, 6.4), (6.8, 9.0), 0.5, GREY, outline=False)
    _mouth(ctx, mouth, E)


def _mouth(ctx, mouth, E):
    mx, my = 6.8, 4.6
    my2 = my - 0.3 * E["curve"]
    shape = VISEME.get(mouth, None)
    if shape is None:   # khép (ngậm): m, b, p
        c = E["curve"] * 0.5
        _seg(ctx, (mx - 1.8, my2 - c), (mx + 1.6, my2 - c), 0.75, LIP, outline=False)
        return
    if shape == "F":    # ph, v: răng trên chạm môi dưới
        _poly(ctx, [(mx - 1.4, my2 - 0.6), (mx + 1.4, my2 - 0.6), (mx + 1.4, my2 + 0.1), (mx - 1.4, my2 + 0.1)],
              TEETH, outline=False)
        _ell(ctx, mx, my2 + 0.5, 1.4, 0.6, LIP)
        return
    rx, ry = shape
    k = 1.0 + 0.35 * E["shout"]
    ry = ry * (0.6 + 0.6 * E["open"]) * k
    rx = rx * k
    _ell(ctx, mx, my2, rx, ry, (0.22, 0.06, 0.06))
    if ry > 0.7:        # răng trên
        _seg(ctx, (mx - rx * 0.7, my2 - ry * 0.45), (mx + rx * 0.7, my2 - ry * 0.45), 0.6, TEETH, outline=False)
    _ell(ctx, mx + 0.2, my2 + ry * 0.45, rx * 0.5, ry * 0.25, (0.62, 0.25, 0.25))   # lưỡi


def _hat(ctx, kit, skin):
    """Mũ đồng chóp (kit conical_bronze) + dải đỏ."""
    metal = mix(hex2rgb(kit.get("mau_giap", "#795548")), (0.8, 0.6, 0.2), 0.45)
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    cord = hex2rgb(kit.get("mau_co", "#B71C1C"))
    _seg(ctx, (-7, -6), (-11, 9), 2.2, cord, outline=False)           # dải đỏ buông
    _poly(ctx, [(-14, -4), (14, -4), (0.5, -27)], metal, lw=1.6)
    _lit_face(ctx, [(-14, -4), (14, -4), (0.5, -27)])
    _seg(ctx, (-13, -4), (13, -4), 1.6, trim, outline=False)           # viền đồng
    _seg(ctx, (-7, -14), (7, -14), 1.0, trim, outline=False)           # đai
    _seg(ctx, (0.5, -27), (0.5, -30), 1.6, trim, outline=False)        # chóp


def _lit_face(ctx, pts):
    cx = sum(p[0] for p in pts) / len(pts)
    ctx.save(); _path(ctx, pts); ctx.clip()
    ctx.rectangle(cx + 1, -60, 60, 90); _c(ctx, (0.05, 0.02, 0.0), 0.2); ctx.fill()
    ctx.restore()


# ---------------------------------------------------------------- thân trên
def _upper(ctx, kit, P, hip, expr, mouth, ph, weapon=True, cape=True):
    cloth = hex2rgb(kit.get("mau_ao", "#A1371B"))
    armor = hex2rgb(kit.get("mau_giap", "#795548"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    lean = P["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def arm(a, col):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 9, col)                  # tay áo rộng
        _seg(ctx, e, h, 8, col)
        _seg(ctx, e, (e[0] + (h[0] - e[0]) * 0.5, e[1] + (h[1] - e[1]) * 0.5), 0.1, col, outline=False)
        _circle_skin(ctx, h, skin)
        return h, a[0] + a[1]

    if cape:  # áo choàng đỏ sẫm phía sau
        _lit(ctx, [(sh[0] - 4, sh[1] - 2), (sh[0] + 3, sh[1] + 1), (hip[0] - 16, hip[1] + 34),
                   (hip[0] - 36, hip[1] + 26)], shade(CHAR_RGB, 0.95))
    hB, aB = arm(P["armB"], shade(cloth, 0.8))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 10 * n[0], sh[1] + 10 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])]
    _lit(ctx, torso, cloth)
    # giáp vảy che ngực
    vest = [(hip[0] - 9 * n[0] - 3 * n[1], hip[1] - 9 * n[1] + 3 * n[0]),
            (hip[0] + 9 * n[0] - 3 * n[1], hip[1] + 9 * n[1] + 3 * n[0]),
            (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _lit(ctx, vest, armor, lw=1.5)
    for t in (0.35, 0.7):
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1.0, shade(armor, 0.6), outline=False)
    # cổ áo viền vàng
    _seg(ctx, (sh[0] - 8 * n[0], sh[1] - 8 * n[1]), (sh[0] + 8 * n[0], sh[1] + 8 * n[1]), 2.0, trim, outline=False)
    # dải lưng màu nhân vật + đuôi
    _seg(ctx, (hip[0] - 11 * n[0], hip[1] - 1), (hip[0] + 11 * n[0], hip[1] - 1), 4, CHAR_RGB, outline=False)
    _poly(ctx, [(hip[0] + 6, hip[1] + 1), (hip[0] + 11, hip[1] + 1), (hip[0] + 12, hip[1] + 14), (hip[0] + 7, hip[1] + 12)],
          CHAR_RGB, lw=1)
    # đầu
    ctx.save()
    ctx.translate(*head)
    _face(ctx, skin, expr, mouth)
    _hat(ctx, kit, skin)
    ctx.restore()
    # tay gần + vũ khí
    hF, aF = arm(P["armF"], cloth)
    if weapon:
        _weapon(ctx, "spear", hF, aF, kit, 0, ph)
    return hip, sh


def _circle_skin(ctx, h, skin):
    ctx.arc(h[0], h[1], 3.2, 0, TAU)
    _c(ctx, skin); ctx.fill_preserve()
    _c(ctx, OUTLINE); ctx.set_line_width(1); ctx.stroke()


# ---------------------------------------------------------------- chân & ngựa
def _leg(ctx, hip, lg, col):
    k = _pt(hip, lg[0], 25)
    f = _pt(k, lg[0] - lg[1], 24)
    _seg(ctx, hip, k, 9, col)
    _seg(ctx, k, f, 8, col)
    _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
          (0.12, 0.08, 0.06), lw=1)


def _horse(ctx, kit, ph, run):
    coat = (0.36, 0.25, 0.16)
    dark = shade(coat, 0.7)
    s = math.sin(TAU * ph)
    bob = (5 if run else 2) * abs(s)
    amp = 30 if run else 16

    def legs(xs, offs, col):
        for x, o in zip(xs, offs):
            a = amp * math.sin(TAU * (ph + o))
            top = (x, -78 - bob)
            k = _pt(top, a, 34)
            f = _pt(k, a * 0.6, 30)
            _seg(ctx, top, k, 8, col)
            _seg(ctx, k, f, 6, col)

    legs((-44, 36), (0.5, 0.0), dark)                       # chân xa
    ctx.move_to(-66, -96 - bob)                             # đuôi
    ctx.curve_to(-92, -86, -96, -56 + 6 * s, -88, -44)
    ctx.set_line_width(6); _c(ctx, HAIR); ctx.stroke()
    ctx.save(); ctx.translate(-4, -88 - bob); ctx.scale(1.0, 0.45); ctx.arc(0, 0, 66, 0, TAU); ctx.restore()
    _c(ctx, coat); ctx.fill_preserve(); ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    nod = 4 * s if run else 0
    _poly(ctx, [(34, -100 - bob), (58, -142 - bob + nod), (76, -136 - bob + nod), (56, -84 - bob)], coat)
    _poly(ctx, [(56, -146 - bob + nod), (90, -126 - bob + nod), (86, -112 - bob + nod), (60, -124 - bob + nod)], coat)
    _seg(ctx, (58, -144 - bob + nod), (34, -102 - bob), 5, HAIR, outline=False)   # bờm
    _ell(ctx, 80, -132 - bob + nod, 1.8, 1.8, (0.02, 0.02, 0.02))
    legs((-30, 44), (0.0, 0.5), coat)                       # chân gần
    red = hex2rgb(kit.get("mau_co", "#B71C1C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    _poly(ctx, [(-28, -108 - bob), (22, -108 - bob), (18, -94 - bob), (-24, -94 - bob)], red, lw=1.5)
    _seg(ctx, (-28, -95 - bob), (22, -95 - bob), 3, trim, outline=False)


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    P = pose(anim, ph, "thrust")
    ctx.save()
    if view == "bust":
        ctx.scale(BUST_K, BUST_K)
        ctx.translate(0, BUST_DY)
        hip = (0, -40 - P["bob"])
        _upper(ctx, kit, P, hip, expr, mouth, ph, weapon=False, cape=True)
        ctx.restore()
        return

    run = anim in ("run", "attack")
    cloth = hex2rgb(kit.get("mau_ao", "#A1371B"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    pants = shade(cloth, 0.55)
    if P["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(P["rot"]))
    mounted = True                                          # tướng cưỡi ngựa
    if mounted:
        _shadow(ctx, 48)
        _horse(ctx, kit, ph, run)
        hip = (-2, -104 - P["bob"])
        # chân người cưỡi (kẹp yên)
        for col in (shade(pants, 0.85), pants):
            k = (hip[0] + 20, hip[1] + 6); f = (hip[0] + 24, hip[1] + 30)
            _seg(ctx, hip, k, 9, col); _seg(ctx, k, f, 8, col)
            _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 8, f[1] - 2), (f[0] + 8, f[1] + 3), (f[0] - 3, f[1] + 3)],
                  (0.12, 0.08, 0.06), lw=1)
        _upper(ctx, kit, P, hip, expr, mouth, ph, weapon=True, cape=True)
        _lit(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 16, hip[1] + 18),
                   (hip[0] - 16, hip[1] + 18)], shade(cloth, 0.9), lw=1.5)
    else:
        _shadow(ctx, 22)
        hip = (0, -50 - P["bob"])
        _leg(ctx, hip, P["legB"], shade(pants, 0.85))
        _upper(ctx, kit, P, hip, expr, mouth, ph, weapon=True, cape=True)
        _leg(ctx, hip, P["legF"], pants)
    ctx.restore()
