# -*- coding: utf-8 -*-
"""NV064 - Nguyễn Bặc (Định quốc công, năm 979-980), vẽ bằng cairo theo kiểu cắt giấy (cutout).

Đặc điểm: già, râu bạc, mũ đồng (kit K12), áo choàng màu #7E5109, cầm đao (glaive),
cưỡi ngựa trắng khi cần (mounted=True). Ánh sáng từ phía trên-trái, bóng đổ lệch phải-dưới.
Chỉ dùng cairo, math và các hàm tiện ích của engine.rig."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose, draw_horse

META = {"id": "NV064", "ten": "Nguyễn Bặc", "height": 1.0}

TAU = math.tau
CHAR_COL = hex2rgb("#7E5109")
GREY = (0.84, 0.82, 0.78)
GREY_D = (0.58, 0.56, 0.53)
BROW = (0.46, 0.43, 0.40)
DARK = (0.16, 0.10, 0.08)
LIP = (0.42, 0.18, 0.14)
MOUTH_IN = (0.20, 0.05, 0.04)
TEETH = (0.96, 0.95, 0.90)
IRON = (0.78, 0.78, 0.80)
WOOD = (0.40, 0.26, 0.14)

EXPRS = {
    "neutral":    dict(bi=-4.2, bo=-5.0, eo=1.00, lid=0.0, cor=0.0,  ms=1.00),
    "angry":      dict(bi=-1.6, bo=-7.4, eo=0.75, lid=1.2, cor=0.8,  ms=0.95),
    "determined": dict(bi=-2.8, bo=-5.6, eo=0.85, lid=0.6, cor=0.0,  ms=0.95),
    "sad":        dict(bi=-6.4, bo=-3.4, eo=0.70, lid=0.8, cor=1.6,  ms=0.95),
    "shout":      dict(bi=-5.2, bo=-6.4, eo=1.20, lid=0.0, cor=0.2,  ms=1.40),
    "smile":      dict(bi=-4.4, bo=-5.4, eo=0.45, lid=0.0, cor=-1.4, ms=1.00),
    "fear":       dict(bi=-6.6, bo=-6.8, eo=1.35, lid=0.0, cor=0.8,  ms=0.90),
}


def _ell(ctx, x, y, rx, ry, rgb, edge=True, lw=0.9):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], 1.0)
    if edge:
        ctx.fill_preserve()
        ctx.set_line_width(lw); ctx.set_source_rgba(OUTLINE[0], OUTLINE[1], OUTLINE[2], 1.0); ctx.stroke()
    else:
        ctx.fill()


def _lit(ctx, pts, col, lw=1.6, off=(2.2, 2.2)):
    dark = shade(col, 0.68)
    sh = [(p[0] + off[0], p[1] + off[1]) for p in pts]
    _poly(ctx, sh, dark, outline=False)
    _poly(ctx, pts, col, lw=lw)
    n = len(pts)
    if n >= 3:
        cx = sum(p[0] for p in pts) / n
        hl = [(p[0] - (2.0 if p[0] < cx else 0.0), p[1]) for p in pts if p[0] < cx]
        if len(hl) >= 2:
            _seg(ctx, hl[0], hl[-1], 1.0, mix(col, (1, 1, 1), 0.28), outline=False)


def _hat(ctx, kit):
    metal = hex2rgb(kit.get("mau_giap", "#777777"))
    gold = hex2rgb(kit.get("mau_vien", "#FFEB3B"))
    bronze = mix(metal, (0.8, 0.6, 0.2), 0.45)
    _poly(ctx, [(-11.5, -7), (11.5, -7), (0.5, -21)], bronze, lw=0.9)
    _poly(ctx, [(-10.5, -7), (-0.5, -19), (-3.0, -7)], mix(bronze, (1, 1, 1), 0.25), outline=False)
    _seg(ctx, (-12.5, -7), (12.5, -7), 1.6, gold, outline=False)


def _mouth(ctx, viseme, e):
    """Khẩu hình tiếng Việt, môi phóng to để đọc được ở cỡ nhỏ."""
    mx, my = 6.6, 6.0
    ms, cor = e["ms"], e["cor"]
    if viseme == "X":
        _seg(ctx, (mx - 2.2, my), (mx + 2.2, my + cor * 0.4), 1.2, LIP, outline=False)
        return
    if viseme == "A":
        _ell(ctx, mx, my, 2.2 * ms, 3.2 * ms, MOUTH_IN, lw=0.8)
    elif viseme == "E":
        _ell(ctx, mx + 0.3, my, 2.9 * ms, 1.9 * ms, MOUTH_IN, lw=0.8)
    elif viseme == "I":
        _ell(ctx, mx, my, 3.4 * ms, 1.1 * ms, MOUTH_IN, lw=0.8)
    elif viseme == "O":
        _ell(ctx, mx, my, 2.0 * ms, 2.6 * ms, LIP, lw=0.9)
        _ell(ctx, mx, my, 1.3 * ms, 1.9 * ms, MOUTH_IN, edge=False)
    elif viseme == "U":
        _ell(ctx, mx + 1.4, my, 1.5 * ms, 1.7 * ms, LIP, lw=0.9)
        _ell(ctx, mx + 1.4, my, 0.9 * ms, 1.2 * ms, MOUTH_IN, edge=False)
    elif viseme == "F":
        _poly(ctx, [(mx - 2.2, my - 2.0), (mx + 2.2, my - 2.0), (mx + 2.2, my - 0.5), (mx - 2.2, my - 0.5)],
              TEETH, lw=0.6)
        _ell(ctx, mx, my + 0.9, 2.6, 1.1, LIP, lw=0.7)
    else:
        _seg(ctx, (mx - 2.0, my), (mx + 2.0, my), 1.2, LIP, outline=False)
    if cor:
        for sx in (-1, 1):
            x0 = mx + sx * 2.8
            _seg(ctx, (x0, my), (x0 + sx * 0.7, my + cor * 1.0), 0.7, LIP, outline=False)


def _circle_local(ctx, x, y, r, rgb):
    ctx.arc(x, y, r, 0, TAU)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], 1.0)
    ctx.fill()


def _head(ctx, cx, cy, k, kit, expr, viseme):
    e = EXPRS.get(expr, EXPRS["neutral"])
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    ctx.save(); ctx.translate(cx, cy); ctx.scale(k, k)
    # tóc bạc sau gáy và hai bên thái dương
    _poly(ctx, [(-8, -6), (-12, -3), (-11, 4), (-7, 2)], GREY, lw=0.6)
    _ell(ctx, 0, 0, 10, 10, skin, lw=0.9)
    _ell(ctx, -1.2, 1.4, 2.0, 2.6, shade(skin, 0.88), lw=0.6)
    _poly(ctx, [(-10.4, 2.0), (-9.6, -6.0), (-5.0, -9.0), (-6.6, -2.0), (-8.6, 4.8)], GREY, lw=0.6)
    _seg(ctx, (-9.4, -5.0), (-7.0, -8.4), 0.6, GREY_D, outline=False)
    # lông mày bạc
    _seg(ctx, (1.8, e["bi"]), (7.4, e["bo"]), 1.6, BROW, outline=False)
    # mắt
    ex, ey = 4.6, -1.6
    eh = 1.5 * e["eo"]
    _ell(ctx, ex, ey, 2.1, max(0.4, eh), (0.97, 0.95, 0.90), lw=0.6)
    pr = 0.6 if expr == "fear" else 1.05
    _circle_local(ctx, ex + 0.5, ey, pr, DARK)
    _seg(ctx, (ex - 2.4, ey - eh * 0.9 + e["lid"]), (ex + 2.4, ey - eh * 0.9 + e["lid"] * 0.4), 1.0, DARK, outline=False)
    _seg(ctx, (7.4, -2.8), (8.8, -3.6), 0.6, shade(skin, 0.6), outline=False)
    _seg(ctx, (7.6, -0.4), (9.0, -0.2), 0.6, shade(skin, 0.6), outline=False)
    # mũi
    _seg(ctx, (7.0, -1.0), (8.6, 2.8), 0.9, shade(skin, 0.7), outline=False)
    _seg(ctx, (8.6, 2.8), (7.0, 3.6), 0.8, shade(skin, 0.6), outline=False)
    _seg(ctx, (5.6, 2.6), (6.2, 4.8), 0.6, shade(skin, 0.7), outline=False)
    # râu bạc dài phủ cằm, mép râu tối phía trong
    _poly(ctx, [(0.6, 5.0), (8.6, 6.2), (8.0, 10.4), (5.2, 16.5), (2.0, 18.0), (-1.0, 13.0), (-0.6, 8.0)], GREY, lw=0.7)
    _poly(ctx, [(3.0, 7.6), (6.8, 8.0), (5.6, 11.4)], GREY_D, outline=False)
    _poly(ctx, [(5.2, 3.6), (9.8, 3.4), (9.2, 5.2), (5.6, 5.0)], GREY, lw=0.5)
    _mouth(ctx, viseme, e)
    ctx.restore()
    ctx.save(); ctx.translate(cx, cy); ctx.scale(k, k); _hat(ctx, kit); ctx.restore()


def _glaive(ctx, hand, ang, kit):
    trim = hex2rgb(kit.get("mau_vien", "#FFEB3B"))
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    back = (hand[0] - d[0] * 30, hand[1] - d[1] * 30)
    tip = (hand[0] + d[0] * 84, hand[1] + d[1] * 84)
    _seg(ctx, back, tip, 3.2, WOOD)
    _poly(ctx, [tip, (tip[0] + d[0] * 26 + n[0] * 11, tip[1] + d[1] * 26 + n[1] * 11),
                (tip[0] + d[0] * 6 + n[0] * 13, tip[1] + d[1] * 6 + n[1] * 13)], IRON, lw=1.4)
    _seg(ctx, (hand[0] + d[0] * 60, hand[1] + d[1] * 60), (hand[0] + d[0] * 66 + n[0] * 8, hand[1] + d[1] * 66 + n[1] * 8),
         2.0, trim, outline=False)


def _figure(ctx, kit, anim, ph, expr, viseme, hip, seated=False, weapon=True):
    attack = "slash"
    p = pose(anim, ph, attack)
    cloth = hex2rgb(kit.get("mau_ao", "#B26A00"))
    armor = hex2rgb(kit.get("mau_giap", "#6D4C41"))
    trim = hex2rgb(kit.get("mau_vien", "#FFEB3B"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    pants = shade(cloth, 0.62)
    lean = p["lean"] + (-2 if anim == "attack" else 0)
    if seated:
        sh = (hip[0], hip[1] - 30)
    else:
        sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, col):
        if seated:
            k = (hip[0] + 20, hip[1]); f = (hip[0] + 26, hip[1] + 22)
        else:
            k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col); _seg(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              DARK, lw=0.9)

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 7, col); _seg(ctx, e, h, 6, col)
        _circle_local(ctx, h[0], h[1], 3.2, skin)
        return h, a[0] + a[1]

    if not seated:
        _ell(ctx, 0, 1.0, 40, 6.5, (0.10, 0.07, 0.05), edge=False)
    _poly(ctx, [(sh[0] - 4 * n[0], sh[1] - 2), (sh[0] + 4, sh[1] - 4), (hip[0] - 16, hip[1] + 34),
                (hip[0] - 34, hip[1] + 26)], shade(CHAR_COL, 0.85), lw=1.4)
    hB, aB = arm(p["armB"], shade(cloth, 0.8))
    if weapon and anim in ("attack", "walk", "run", "idle", "die"):
        _glaive(ctx, hB, aB, kit)
    leg(p["legB"], shade(pants, 0.85))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _lit(ctx, torso, cloth)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 9 * n[0] - 3 * n[1], mid[1] - 9 * n[1] + 3 * n[0]),
            (mid[0] + 9 * n[0] - 3 * n[1], mid[1] + 9 * n[1] + 3 * n[0]),
            (sh[0] + 8 * n[0], sh[1] + 8 * n[1]), (sh[0] - 8 * n[0], sh[1] - 8 * n[1])]
    _lit(ctx, vest, armor, lw=1.2)
    _seg(ctx, mid, (mid[0] + 2, mid[1] + 6), 1.0, trim, outline=False)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.92), lw=1.4)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, trim, outline=False)
    leg(p["legF"], pants)
    _poly(ctx, [(sh[0] - 3, sh[1] - 4), (sh[0] + 3, sh[1] - 4), (head[0] + 2, head[1] + 6), (head[0] - 2, head[1] + 6)],
          shade(skin, 0.85), outline=False)
    _head(ctx, head[0], head[1], 0.95, kit, expr, viseme)
    hF, aF = arm(p["armF"], cloth)
    if weapon and anim == "attack":
        _glaive(ctx, hF, aF, kit)


def _bust(ctx, kit, expr, viseme):
    cloth = hex2rgb(kit.get("mau_ao", "#B26A00"))
    armor = hex2rgb(kit.get("mau_giap", "#6D4C41"))
    trim = hex2rgb(kit.get("mau_vien", "#FFEB3B"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    # đao dựng sau vai phải (nhận diện vũ khí)
    _seg(ctx, (40, 60), (62, -150), 3.2, WOOD)
    _poly(ctx, [(62, -150), (70, -178), (76, -166), (64, -142)], IRON, lw=1.2)
    _seg(ctx, (50, -40), (58, -60), 2.0, trim, outline=False)
    # áo choàng màu nhân vật sau vai, có nếp gấp
    _poly(ctx, [(-52, -6), (-40, -70), (46, -68), (56, -4), (48, 60), (-56, 60)], shade(CHAR_COL, 0.85), lw=2.2)
    _seg(ctx, (-40, -60), (-46, 50), 1.2, shade(CHAR_COL, 0.7), outline=False)
    _lit(ctx, [(-44, -14), (-30, -26), (30, -26), (44, -14), (46, 60), (-46, 60)], cloth, lw=2.2)
    _lit(ctx, [(-44, -14), (-28, -30), (-12, -22), (-18, -6)], armor, lw=1.8)
    _lit(ctx, [(44, -14), (28, -30), (12, -22), (18, -6)], shade(armor, 1.05), lw=1.8)
    _poly(ctx, [(-22, -26), (22, -26), (12, -8), (-12, -8)], shade(cloth, 0.7), lw=1.6)
    _seg(ctx, (-16, 4), (16, 4), 2.5, trim, outline=False)
    _seg(ctx, (0, 14), (0, 52), 1.2, trim, outline=False)
    _poly(ctx, [(-12, -30), (12, -30), (14, -20), (-14, -20)], shade(skin, 0.85), lw=1.4)
    _head(ctx, 0, -50, 3.0, kit, expr, viseme)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", mounted=False):
    """Vẽ Nguyễn Bặc.

    view="full": toàn thân, gốc tại điểm chạm đất, 100 đơn vị = 1,8 m, quay mặt sang phải.
    anim: idle | walk | run | attack | die | dead ; ph trong [0, 1).
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
    expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt).
    mounted: True để vẽ cưỡi ngựa trắng."""
    if expr not in EXPRS:
        expr = "neutral"
    if mouth not in ("X", "A", "E", "I", "O", "U", "F"):
        mouth = "X"
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth)
        ctx.restore()
        return
    if mounted:
        s = math.sin(TAU * ph)
        bob = 2 * abs(s) if anim != "dead" else 0.0
        draw_horse(ctx, kit, "attack" if anim == "attack" else "walk", ph, rider_unit="civilian", general=True)
        ctx.translate(-4, -70 - bob)
        _figure(ctx, kit, "idle", ph, expr, mouth, (0, -28), seated=True, weapon=True)
        ctx.restore()
        return
    p = pose(anim, ph, "slash")
    bob = p["bob"]
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - bob)
    _figure(ctx, kit, anim, ph, expr, mouth, hip, seated=False, weapon=True)
    ctx.restore()
