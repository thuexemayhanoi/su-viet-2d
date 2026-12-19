# -*- coding: utf-8 -*-
"""NV012 – Tô Định, Thái thú Giao Chỉ (năm 34–40), quan Hán béo, mũ cánh chuồn, tham lam.
Cutout 2D bằng cairo. Chỉ dùng math, pycairo và engine.rig / engine.core.
Nguồn sáng: từ trên-trái. Mặt sáng là trái-trên, terminator đi chéo qua gò má và thân."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV012", "ten": "Tô Định", "height": 1.0}

TAU = math.tau
INK = (0.11, 0.11, 0.11)
LIP = (0.55, 0.24, 0.22)
DARK_MOUTH = (0.22, 0.04, 0.04)
TEETH = (0.97, 0.95, 0.90)
CHEEK = (0.86, 0.48, 0.42)
BOOT = (0.12, 0.09, 0.07)
IRON = (0.78, 0.78, 0.80)
SHEATH = (0.24, 0.16, 0.10)
LINING = (0.86, 0.80, 0.66)
GOLD = (0.80, 0.60, 0.10)
LIGHT = (1.0, 0.96, 0.88)
SHADOW = (0.0, 0.0, 0.0)

# Biểu cảm: (lông mày trong, lông mày ngoài, độ mở mí 0..1, góc miệng (+ xuống), cỡ mắt)
EXPR = {
    "neutral":    (0.4, -0.6, 0.85, 0.2, 1.0),
    "angry":      (3.2, -1.8, 0.50, 0.9, 0.9),
    "determined": (1.8, 0.4, 0.60, 0.4, 0.9),
    "sad":        (-3.4, 1.8, 0.72, 1.8, 1.0),
    "shout":      (2.6, -2.4, 1.00, 0.3, 1.15),
    "smile":      (-0.4, -1.8, 0.40, -1.6, 0.70),
    "fear":       (-3.4, -3.4, 1.00, 0.6, 1.35),
}
VISEMES = {"X", "A", "E", "I", "O", "U", "F"}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=1.6, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb, a)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _kit(kit):
    g = lambda key, d: hex2rgb(kit.get(key) or d)
    robe = g("mau_ao", "#4E342E")
    return {
        "robe": robe,
        "trim": g("mau_vien", "#FFC107"),
        "skin": g("mau_da", "#D9B38C"),
        "robe_dark": shade(robe, 0.7),
    }


# ---------------------------------------------------------------- mặt
def _eye(ctx, x, y, rx, lid, slant, skin):
    """Mắt: lòng trắng, đồng tử nhìn sang phải, mí trên che theo lid; có nếp mí dưới."""
    ry = 2.0
    _ell(ctx, x, y, rx, ry, (0.98, 0.96, 0.92), outline=False)
    _circle(ctx, x + 0.5, y + 0.2, 1.4, INK, outline=False)
    _circle(ctx, x + 1.0, y - 0.5, 0.45, (1, 1, 1), outline=False)
    top = y - ry - 0.5
    ly = top + (2 * ry + 1.0) * lid
    _poly(ctx, [(x - rx - 0.6, top), (x + rx + 0.6, top),
                (x + rx + 0.6, ly + slant), (x - rx - 0.6, ly - slant)], skin, outline=False)
    _seg(ctx, (x - rx - 0.2, ly - slant), (x + rx + 0.2, ly + slant), 1.1, INK, outline=False)  # mi
    _seg(ctx, (x - rx * 0.9, y + ry + 0.8), (x + rx * 0.9, y + ry + 0.5), 0.5, LIP, outline=False)  # bọng mắt


def _mouth(ctx, v, cy, sc):
    """Khẩu hình tiếng Việt, cỡ lớn để đọc được khi thu nhỏ."""
    mx, my = 4.6, 6.2
    cyo = my + cy * 0.6
    sc = sc * 1.5
    if v == "X":            # m, b, p: môi khép, ngậm
        _seg(ctx, (mx - 3.2, cyo), (mx + 3.2, cyo), 2.6, LIP, outline=False)
        _seg(ctx, (mx - 3.2, cyo + 0.5), (mx + 3.2, cyo + 0.5), 0.9, OUTLINE, outline=False)
    elif v == "A":          # a, ă, â: há to, răng hiện
        _ell(ctx, mx, cyo + 0.6, 2.8 * sc / 1.5 * 1.1, 3.6 * sc / 1.5 * 1.1, DARK_MOUTH, lw=1.3)
        _ell(ctx, mx, cyo + 2.2, 2.0, 1.1, (0.72, 0.36, 0.34), outline=False)
        _seg(ctx, (mx - 2.4, cyo - 1.3), (mx + 2.4, cyo - 1.3), 1.1, TEETH, outline=False)
    elif v == "E":          # e, ê: há vừa, môi bẹt ngang, răng hiện
        _ell(ctx, mx, cyo + 0.2, 4.0, 1.9, DARK_MOUTH, lw=1.3)
        _seg(ctx, (mx - 3.2, cyo - 0.3), (mx + 3.2, cyo - 0.3), 1.2, TEETH, outline=False)
    elif v == "I":          # i, y: môi ngang kéo về hai bên
        _seg(ctx, (mx - 4.2, cyo - 1.0), (mx, cyo + 1.0), 2.2, DARK_MOUTH, outline=False)
        _seg(ctx, (mx, cyo + 1.0), (mx + 4.2, cyo - 1.0), 2.2, DARK_MOUTH, outline=False)
    elif v == "O":          # o, ô, ơ: tròn đứng, môi dày
        _ell(ctx, mx, cyo + 0.4, 2.4, 3.0, DARK_MOUTH, lw=1.3)
        _ell(ctx, mx, cyo + 0.4, 3.3, 3.9, LIP, outline=False, a=0.45)
    elif v == "U":          # u, ư: chu môi nhô ra, lỗ nhỏ
        _ell(ctx, mx + 1.2, cyo + 0.3, 2.4, 2.0, LIP, lw=1.3)
        _ell(ctx, mx + 1.2, cyo + 0.3, 1.1, 0.9, DARK_MOUTH, outline=False)
    elif v == "F":          # ph, v: răng trên chạm môi dưới
        _poly(ctx, [(mx - 3.0, cyo - 1.3), (mx + 3.0, cyo - 1.3),
                    (mx + 3.0, cyo + 0.3), (mx - 3.0, cyo + 0.3)], TEETH, lw=1.0)
        _ell(ctx, mx, cyo + 1.9, 3.2, 1.3, LIP, lw=1.2)


def _head(ctx, k, ex, expr, mouth):
    bi, bo, lid, cy, esc = ex
    skin = k["skin"]
    # búi tóc sau gáy + tai
    _circle(ctx, -7.5, -4.5, 3.8, INK)
    for a in (-30, 0, 30):
        _seg(ctx, (-7.5, -4.5), _pt((-7.5, -4.5), 180 + a, 4.5), 0.6, (0.35, 0.33, 0.33), outline=False)
    _ell(ctx, -8.8, 0.6, 2.0, 2.6, skin)
    _ell(ctx, -8.8, 0.6, 1.0, 1.5, shade(skin, 0.6), outline=False, a=0.6)  # lòng tai
    # đầu tròn + hàm bành
    _circle(ctx, 0, -0.5, 9.8, skin)
    _ell(ctx, -0.4, 5.4, 8.6, 5.0, skin)
    # ánh sáng trái-trên, terminator phải
    _ell(ctx, -3.6, -4.4, 4.8, 3.6, LIGHT, outline=False, a=0.18)
    _ell(ctx, 7.6, 0.8, 2.6, 7.0, shade(skin, 0.72), outline=False, a=0.60)
    _ell(ctx, 2.8, 3.8, 2.6, 1.9, CHEEK, outline=False, a=0.40)
    # nếp mũi-má và bọng má
    _seg(ctx, (6.4, 3.2), (4.2, 7.6), 0.9, shade(skin, 0.5), outline=False)
    _seg(ctx, (-3.2, 1.6), (-1.2, 4.6), 0.6, shade(skin, 0.62), outline=False)
    # mũi: sống mũi và cánh mũi lớn hơn để nhận dạng
    _seg(ctx, (5.2, -2.0), (7.8, 2.4), 1.3, shade(skin, 0.6), outline=False)
    _seg(ctx, (7.8, 2.4), (5.0, 3.0), 1.2, shade(skin, 0.55), outline=False)
    # mắt
    slant = 0.5 if expr in ("angry", "determined") else (-0.4 if expr == "sad" else 0.0)
    _eye(ctx, 4.0, -1.4, 2.6 * esc, lid, slant, skin)
    _eye(ctx, -1.0, -1.6, 2.1 * esc, lid, slant, skin)
    # lông mày theo cảm xúc
    _seg(ctx, (1.6, -5.4 + bi), (7.4, -5.2 + bo), 1.9, INK, outline=False)
    _seg(ctx, (-3.4, -5.0 + bi * 0.7), (-0.2, -5.6 + bo * 0.6), 1.5, INK, outline=False)
    # rãnh mũi-miệng và ria mép
    _seg(ctx, (3.6, 4.6), (8.0, 4.0 + (0.8 if expr == "sad" else -0.3)), 2.0, INK, outline=False)
    # râu dê dưới môi
    _poly(ctx, [(3.4, 10.2), (5.8, 10.0), (4.8, 13.8)], INK, outline=False)
    # miệng
    if mouth in VISEMES:
        _mouth(ctx, mouth, cy, 1.35 if expr == "shout" else 1.0)
    else:
        _mouth(ctx, "X", cy, 1.0)
    # mũ cánh chuồn đen, viền vàng
    trim = k["trim"]
    _poly(ctx, [(-9.6, -6.6), (-17.6, -12.4), (-18.6, -9.8), (-9.6, -5.6)], INK, lw=1.2)
    _poly(ctx, [(8.4, -6.8), (18.0, -12.6), (19.0, -10.0), (9.4, -5.6)], INK, lw=1.2)
    _seg(ctx, (-17.6, -12.4), (-9.6, -6.6), 1.0, trim, outline=False)
    _seg(ctx, (18.0, -12.6), (8.4, -6.8), 1.0, trim, outline=False)
    _poly(ctx, [(-9.4, -6.5), (9.0, -6.9), (7.2, -15.0), (-7.4, -15.0)], INK, lw=1.4)
    _seg(ctx, (-9.2, -7.0), (8.8, -7.4), 1.3, trim, outline=False)
    _seg(ctx, (-6.4, -14.4), (6.2, -14.8), 0.7, (0.30, 0.30, 0.32), outline=False)
    _seg(ctx, (-2.0, -15.0), (-2.6, -8.0), 0.6, (0.28, 0.28, 0.30), outline=False)  # nếp mũ
    _seg(ctx, (3.0, -15.0), (2.6, -8.0), 0.6, (0.28, 0.28, 0.30), outline=False)


# ---------------------------------------------------------------- vũ khí
def _blade(ctx, hand, ang):
    d = (math.sin(math.radians(ang)), math.cos(math.radians(ang)))
    tip = (hand[0] + d[0] * 46, hand[1] + d[1] * 46)
    _seg(ctx, (hand[0] - d[0] * 5, hand[1] - d[1] * 5), hand, 4, (0.35, 0.22, 0.12))
    _seg(ctx, hand, tip, 2.4, IRON)
    _circle(ctx, hand[0] - d[1] * 4, hand[1] + d[0] * 4, 2.0, GOLD, outline=False)


def _shadow(ctx, w=34):
    _ell(ctx, 0, 0.6, w, 5, SHADOW, outline=False, a=0.30)


def _full(ctx, k, anim, ph, ex, expr, mouth):
    p = pose(anim, ph, "slash")
    bob, lean = p["bob"], p["lean"]
    cloth, trim, skin = k["robe"], k["trim"], k["skin"]
    _shadow(ctx)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -52 - bob)
    sc = _pt(hip, 180 + lean, 26)
    head = _pt(sc, 180 + lean * 0.5, 15)
    attacking = anim == "attack"

    if not attacking:       # kiếm trong bao đeo hông trái
        _seg(ctx, (-22, -54 - bob), (-31, -18 - bob), 4.5, SHEATH)
        _circle(ctx, -22, -55 - bob, 2.6, trim)

    def leg(lg, x0):
        k1 = _pt((x0, -40), lg[0], 16)
        f = _pt(k1, lg[0] - lg[1], 16)
        _seg(ctx, (x0, -40), k1, 12, shade(cloth, 0.6))
        _seg(ctx, k1, f, 11, shade(cloth, 0.55))
        _circle(ctx, k1[0], k1[1], 5.5, shade(cloth, 0.6), outline=False)   # khớp đầu gối
        _poly(ctx, [(f[0] - 5, f[1] - 3), (f[0] + 8, f[1] - 3), (f[0] + 8, f[1] + 1), (f[0] - 5, f[1] + 1)], BOOT, lw=1)

    def arm(a, sx, col):
        s0 = (sx + lean * 0.2, -76 - bob)
        e = _pt(s0, a[0], 16)                      # khuỷu
        h = _pt(e, a[0] + a[1], 14)                # cổ tay
        _seg(ctx, s0, e, 13, col); _seg(ctx, e, h, 11, col)
        _circle(ctx, e[0], e[1], 6.2, col, outline=False)           # khớp khuỷu tròn
        _seg(ctx, e, _pt(e, a[0] + a[1], 10), 13, shade(col, 0.85), outline=False)  # cổ tay tối
        _circle(ctx, h[0], h[1], 3.4, skin)
        return h, a[0] + a[1]

    leg(p["legB"], -6)
    hB, aB = arm(p["armB"], -14, shade(cloth, 0.8))
    # thân béo: bụng tròn, terminator bên phải
    _ell(ctx, sc[0] + 1, hip[1] - 8, 22, 24, shade(cloth, 0.92))
    _ell(ctx, -6, hip[1] - 14, 10, 12, LIGHT, outline=False, a=0.12)
    _ell(ctx, 13, hip[1] - 4, 8, 17, SHADOW, outline=False, a=0.20)
    _poly(ctx, [(-19, -40 - bob), (19, -40 - bob), (24, -12), (-24, -12)], cloth, lw=1.6)
    _seg(ctx, (-24, -12.5), (24, -12.5), 2.6, trim, outline=False)      # viền gấu
    _seg(ctx, (-17, -36 - bob), (-19, -22), 1.0, k["robe_dark"], outline=False)
    _seg(ctx, (6, -38 - bob), (10, -18), 1.0, k["robe_dark"], outline=False)   # nếp áo
    _poly(ctx, [(-5, -73 - bob), (5, -73 - bob), (0, -58 - bob)], LINING, lw=1.0)   # cổ áo lót
    _seg(ctx, (-5, -73 - bob), (0, -58 - bob), 1.6, trim, outline=False)
    _seg(ctx, (5, -73 - bob), (0, -58 - bob), 1.6, trim, outline=False)
    _seg(ctx, (-22, -58 - bob), (22, -58 - bob), 2.4, trim, outline=False)  # đai lưng
    leg(p["legF"], 6)
    ctx.save(); ctx.translate(head[0], head[1])
    _head(ctx, k, ex, expr, mouth)
    ctx.restore()
    hF, aF = arm(p["armF"], 14, cloth)
    if attacking:
        _blade(ctx, hF, aF)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, k, ex, expr, mouth, ph):
    cloth, trim, skin = k["robe"], k["trim"], k["skin"]
    br = math.sin(TAU * ph) * 0.6
    _shadow(ctx, 62)
    _poly(ctx, [(-64, 60), (-60, -12), (-34, -30), (34, -30), (60, -12), (64, 60)], cloth, lw=2.4)
    _poly(ctx, [(-22, -30), (22, -30), (0, 8)], LINING, lw=1.2)
    _seg(ctx, (-22, -30), (0, 8), 3, trim, outline=False)
    _seg(ctx, (22, -30), (0, 8), 3, trim, outline=False)
    _seg(ctx, (-60, 2), (60, 2), 1.0, k["robe_dark"], outline=False)
    # nếp áo và bụng béo đổ bóng
    for x0, x1, y0, y1 in ((-30, -36, -18, 30), (-8, -12, -14, 40), (14, 18, -10, 40), (30, 34, -6, 44)):
        _seg(ctx, (x0, y0), (x1, y1), 1.2, k["robe_dark"], outline=False)
    _ell(ctx, -22, 20, 14, 36, LIGHT, outline=False, a=0.10)
    _ell(ctx, 40, 20, 14, 40, SHADOW, outline=False, a=0.22)
    # cổ và bóng cổ
    _poly(ctx, [(-10, -36), (10, -36), (11, -24), (-11, -24)], skin, lw=1.2)
    _ell(ctx, 0, -24, 10, 2.8, shade(skin, 0.6), outline=False, a=0.55)
    # tay phải khoanh trước bụng, có khớp khuỷu, măng sét và nắm tay
    _seg(ctx, (42, -14), (50, 12), 17, shade(cloth, 0.85))
    _circle(ctx, 50, 12, 8.5, shade(cloth, 0.85), outline=False)       # khuỷu
    _seg(ctx, (50, 12), (56, 18), 14, shade(cloth, 0.85))
    _seg(ctx, (50, 12), (55, 16), 15, trim, outline=False)                 # măng sét
    _ell(ctx, 52, 14, 5, 6, SHADOW, outline=False, a=0.18)                 # bóng măng sét
    _ell(ctx, 58, 20, 6.5, 5.5, skin)
    for i in range(3):
        _seg(ctx, (55 + i * 2.2, 17 + i * 1.2), (55 + i * 2.2, 22), 0.8, shade(skin, 0.6), outline=False)
    # dây túi và túi tiền có bóng
    _seg(ctx, (57, 25), (56, 30), 1.8, trim)
    _ell(ctx, 60, 38, 11, 12, GOLD)
    _ell(ctx, 56, 34, 5, 7, LIGHT, outline=False, a=0.35)
    _ell(ctx, 66, 40, 4, 9, SHADOW, outline=False, a=0.22)
    _seg(ctx, (51, 29), (69, 30), 2.2, trim, outline=False)     # miệng túi buộc
    ctx.save()
    ctx.translate(0, -50 + br)
    ctx.scale(2.2, 2.2)
    _head(ctx, k, ex, expr, mouth)
    ctx.restore()


# ---------------------------------------------------------------- API chính
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất (100 đơn vị = 1,8 m), quay mặt sang phải.
       view="bust": cận cảnh nửa người, gốc ở giữa ngực, đầu cao khoảng 60 đơn vị.
       anim: idle | walk | run | attack | die | dead. ph: pha 0..1.
       expr: neutral | angry | determined | sad | shout | smile | fear.
       mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    k = _kit(kit or {})
    ex = EXPR.get(expr, EXPR["neutral"])
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, k, ex, expr, mouth, ph)
    else:
        _full(ctx, k, anim, ph, ex, expr, mouth)
    ctx.restore()
