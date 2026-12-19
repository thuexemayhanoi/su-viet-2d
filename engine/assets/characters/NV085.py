# -*- coding: utf-8 -*-
"""NV085 - Vương An Thạch (Tống, 1075), tể tướng cải cách.
Vẽ bằng pycairo theo kiểu cắt giấy 2D. Chỉ dùng math và cairo (qua engine.rig)."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV085", "ten": "Vương An Thạch", "height": 1.0}

TAU = math.tau
INK = (0.08, 0.06, 0.05)
SLATE = hex2rgb("#5D6D7E")          # màu nhận diện (cổ áo trong)
BEARD = (0.50, 0.48, 0.46)          # râu dê bạc xám
PAPER = (0.93, 0.89, 0.78)          # cuộn giấy
WOOD = (0.42, 0.28, 0.16)
VIS = "XAEIOUF"

EYE_H = {"neutral": 0.9, "angry": 0.45, "determined": 0.6, "sad": 0.8,
         "shout": 1.2, "smile": 0.2, "fear": 1.5}
# (độ cao mày trong, ngoài) trên hệ đầu (bán kính 10); mày trong cao hơn = buồn/sợ, mày trong thấp = giận
BROW = {"neutral": (-4.4, -4.6), "angry": (-2.8, -5.6), "determined": (-3.6, -4.8),
        "sad": (-5.6, -3.6), "shout": (-4.2, -6.0), "smile": (-4.8, -5.0), "fear": (-6.0, -5.8)}
MOUTH_CORNER = {"neutral": 0.0, "angry": -0.5, "determined": -0.2, "sad": -0.9,
                "shout": 0.0, "smile": 0.9, "fear": -0.4}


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


def _kit(kit):
    def g(k, d):
        return hex2rgb(kit.get(k) or d)
    return {"robe": g("mau_ao", "#5A3E33"), "armor": g("mau_giap", "#4E342E"),
            "trim": g("mau_vien", "#FFC107"), "skin": g("mau_da", "#D9B38C"),
            "cap": g("mau_co", "#4E342E")}


# ---------------------------------------------------------------- tư thế
def _pose(anim, ph):
    s = math.sin(TAU * ph)
    c = math.cos(TAU * ph)
    p = dict(bob=0.0, lean=0.0, legA=0.0, legB=0.0, liftA=0.0, liftB=0.0, hem=0.0,
             armF=(14.0, 24.0), armB=(26.0, 40.0), rot=0.0, shout=0.0, fall=0.0)
    if anim == "idle":
        p["bob"] = 0.8 * s
    elif anim in ("walk", "run"):
        amp = 20 if anim == "walk" else 32
        lift = 3 if anim == "walk" else 7
        p["legA"] = amp * s
        p["legB"] = -amp * s
        p["liftA"] = lift * max(0.0, -c)
        p["liftB"] = lift * max(0.0, c)
        p["bob"] = 1.8 * abs(s) * (1.5 if anim == "run" else 1.0)
        p["lean"] = 3 if anim == "walk" else 8
        p["hem"] = 2.5 * s
        sw = (12 if anim == "walk" else 26) * s
        p["armF"] = (10 - sw, 30)
        p["armB"] = (14 + sw, 36)
    elif anim == "attack":
        # đưa bút về phía trước rồi rụt lại (ghi chép, phê duyệt)
        k = math.sin(math.pi * min(1.0, ph / 0.6)) if ph < 0.6 else 0.0
        p["lean"] = 4 + 7 * k
        p["legA"] = 16
        p["legB"] = -14
        p["armF"] = (34 + 50 * k, 38 - 20 * k)
        p["armB"] = (22, 34)
        p["shout"] = k
    elif anim == "die":
        t = min(1.0, ph * 1.2)
        p["rot"] = -80 * t          # xoay quanh hông, đầu ngả về phía sau (trái)
        p["fall"] = 6 * t           # hạ hông xuống đất khi ngã
        p["armF"] = (60 + 60 * t, 30)
        p["armB"] = (80, 20)
    elif anim == "dead":
        p["rot"] = -80
        p["fall"] = 6
        p["armF"] = (120, 30)
        p["armB"] = (90, 10)
    return p


# ---------------------------------------------------------------- mặt (đơn vị đầu: bán kính 10, quay phải)
def _mouth(ctx, vis, expr, skin):
    mx, my = 4.9, 4.6
    lip = shade(skin, 0.7)
    corner = MOUTH_CORNER.get(expr, 0.0)
    if vis == "X":
        _seg(ctx, (mx - 2.0, my), (mx + 2.0, my + corner * 0.5), 0.7, INK, outline=False)
    elif vis == "A":
        rx, ry = (2.4, 3.2) if expr == "shout" else (1.9, 2.6)
        _ell(ctx, mx + 0.3, my + 0.3, rx, ry, INK)
        _ell(ctx, mx + 0.3, my + ry - 0.8, rx * 0.6, 0.8, (0.62, 0.26, 0.22))
    elif vis == "E":
        _ell(ctx, mx, my + 0.2, 2.8, 1.5, INK)
        _seg(ctx, (mx - 2.8, my), (mx + 2.8, my), 0.4, (0.55, 0.22, 0.2), outline=False)
    elif vis == "I":
        _ell(ctx, mx, my, 3.0, 0.9, INK)
        _seg(ctx, (mx - 2.2, my - 0.3), (mx + 2.2, my - 0.3), 0.4, PAPER, outline=False)
    elif vis == "O":
        _ell(ctx, mx + 0.2, my + 0.2, 1.7, 1.9, INK)
        _ell(ctx, mx + 0.2, my + 0.6, 0.9, 0.7, (0.55, 0.22, 0.2))
    elif vis == "U":
        _ell(ctx, mx + 0.8, my + 0.2, 2.2, 2.0, lip)
        _ell(ctx, mx + 0.8, my + 0.2, 1.1, 1.0, INK)
    elif vis == "F":
        _poly(ctx, [(mx - 1.6, my - 1.0), (mx + 1.8, my - 1.0), (mx + 1.8, my + 0.3), (mx - 1.6, my + 0.3)],
              (0.97, 0.95, 0.9), outline=False)
        _ell(ctx, mx, my + 0.9, 2.0, 0.8, lip)
    if vis in ("X", "E", "I") and corner:
        _seg(ctx, (mx - 2.0, my), (mx - 2.6, my + corner), 0.6, INK, outline=False)
        _seg(ctx, (mx + 2.0, my), (mx + 2.6, my + corner), 0.6, INK, outline=False)


def _head(ctx, cx, cy, k, pal, expr, mouth):
    """Vẽ đầu + mũ cánh chuồn + mặt. (cx, cy) là tâm sọ, k là hệ số phóng."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(k, k)
    skin = pal["skin"]
    # ánh sáng từ trên-trái: má phải và cổ tối hơn
    _circle(ctx, -1.8, 0.8, 2.0, shade(skin, 0.8), outline=False)     # tai
    _circle(ctx, 0, 0, 10, shade(skin, 0.8), outline=False)
    _circle(ctx, -0.8, -0.8, 8.9, skin, outline=False)
    _ell(ctx, 4.8, 1.0, 2.6, 5.0, shade(skin, 0.86), 0.7)               # má bóng khối phải
    ctx.arc(0, 0, 10, 0, TAU)
    _c(ctx, INK)
    ctx.set_line_width(1.0)
    ctx.stroke()
    # râu dê: chỉ ở cằm, tách khỏi miệng
    _poly(ctx, [(3.2, 7.8), (6.4, 7.6), (5.4, 12.6), (4.0, 13.2)], BEARD, outline=False)
    _seg(ctx, (4.0, 9.0), (6.2, 9.2), 0.5, shade(BEARD, 0.6), outline=False)
    # mắt có tròng và mí
    eh = EYE_H.get(expr, 0.9)
    for ex in (3.2, 6.4):
        _ell(ctx, ex, -1.8, 0.95, eh, INK)
        if expr in ("angry", "determined"):
            _seg(ctx, (ex - 1.2, -2.6), (ex + 1.2, -2.0), 0.7, INK, outline=False)  # mí nặng
    # lông mày
    bi, bo = BROW.get(expr, BROW["neutral"])
    _seg(ctx, (2.2, bi), (7.6, bo), 1.2 if expr in ("determined", "angry") else 0.8, INK, outline=False)
    # nếp trán khi giận/sợ
    if expr in ("angry", "shout", "fear"):
        _seg(ctx, (3.0, -6.8), (6.6, -6.4), 0.5, shade(skin, 0.6), outline=False)
    # mũi
    _seg(ctx, (4.4, -0.8), (6.0, 2.0), 0.7, shade(skin, 0.7), outline=False)
    _circle(ctx, 5.8, 2.1, 0.45, shade(skin, 0.6), outline=False)
    # nếp mũi-miệng (rãnh môi)
    _seg(ctx, (3.4, 3.0), (3.6, 5.2), 0.5, shade(skin, 0.7), outline=False)
    # miệng
    _mouth(ctx, mouth, expr, skin)
    # mũ cánh chuồn
    cap = (0.12, 0.10, 0.09)
    _poly(ctx, [(-8, -6.5), (-21, -9.5), (-23, -7.2), (-8, -5.2)], cap, outline=False)
    _poly(ctx, [(8, -6.5), (21, -9.5), (23, -7.2), (8, -5.2)], cap, outline=False)
    _seg(ctx, (-21.5, -8.6), (-8, -5.6), 0.6, pal["trim"], outline=False)
    _seg(ctx, (21.5, -8.6), (8, -5.6), 0.6, pal["trim"], outline=False)
    ctx.arc(0, -7, 8.4, math.pi, TAU)
    ctx.close_path()
    _c(ctx, cap)
    ctx.fill()
    _poly(ctx, [(-8.6, -7.6), (8.6, -7.6), (8.6, -6.0), (-8.6, -6.0)], pal["cap"], outline=False)
    _seg(ctx, (-8.4, -6.0), (8.4, -6.0), 0.5, pal["trim"], outline=False)
    ctx.restore()


# ---------------------------------------------------------------- tay, bút, cuộn
def _arm(ctx, sh, a, col, skin, w=6.5):
    e = _pt(sh, a[0], 14)
    h = _pt(e, a[0] + a[1], 13)
    _seg(ctx, sh, e, w + 1.5, col)
    _seg(ctx, e, h, w, col)
    _circle(ctx, h[0], h[1], 2.8, skin, lw=1)
    return h, a[0] + a[1]


def _scroll(ctx, hand):
    _seg(ctx, (hand[0] - 9, hand[1] + 1), (hand[0] + 9, hand[1] - 1), 6.5, PAPER)
    _circle(ctx, hand[0] - 9, hand[1] + 1, 2.2, shade(PAPER, 0.7), lw=0.8)


def _brush(ctx, hand, ang, shout):
    """Bút lông: cán mảnh, đầu mực đen thon, đưa về phía trước theo góc tay."""
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    tip = (hand[0] + d[0] * 30, hand[1] + d[1] * 30)
    _seg(ctx, hand, tip, 1.6, WOOD, outline=False)
    _seg(ctx, (hand[0] + d[0] * 20, hand[1] + d[1] * 20), tip, 2.4, INK, outline=False)
    _circle(ctx, tip[0], tip[1], 1.6, INK, outline=False)
    if shout > 0.5:   # vệt mực nhẹ khi viết mạnh
        _seg(ctx, (tip[0] + 1, tip[1] + 1), (tip[0] + 5, tip[1] + 3), 0.6, INK, outline=False)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, pal, anim, ph, expr, mouth):
    p = _pose(anim, ph)
    robe, skin = pal["robe"], pal["skin"]
    dark = shade(robe, 0.72)
    ctx.save()
    if p["rot"]:
        ctx.translate(0, -p["fall"] * 0)    # hông giữ nguyên, xoay quanh hông
        ctx.translate(0, -44)
        ctx.rotate(math.radians(p["rot"]))
        ctx.translate(0, 44)
    hip = (0.0, -44 - p["bob"] + p["fall"] * 0.0)
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 34)
    head = _pt(sh, 180 + lean, 14)

    def shoe(x, y, col):
        _poly(ctx, [(x - 4, y - 3), (x + 7, y - 3), (x + 8, y + 1), (x - 4, y + 1)], col, lw=1)

    # tay xa (sau thân)
    _arm(ctx, sh, p["armB"], dark, skin)
    # chân xa
    shoe(p["legB"] * 0.6 - 2, -2 - p["liftB"], INK)
    # thân áo dài: vạt rủ đến mắt cá, tách sáng-tối theo nguồn sáng trên-trái
    hs = p["hem"]
    body = [(sh[0] - 9, sh[1]), (sh[0] + 9, sh[1]), (hip[0] + 12, hip[1] + 10),
            (hip[0] + 17, -3 + hs), (hip[0] - 17, -3 - hs), (hip[0] - 12, hip[1] + 10)]
    _poly(ctx, body, robe, lw=2.0)
    lit = [(sh[0] - 9, sh[1]), (sh[0] + 1, sh[1]), (hip[0] + 1, -3), (hip[0] - 17, -3 - hs), (hip[0] - 12, hip[1] + 10)]
    _poly(ctx, lit, mix(robe, (1, 1, 1), 0.14), outline=False)
    _seg(ctx, (hip[0] - 16, -4 - hs), (hip[0] - 12, hip[1] + 12), 1.0, shade(robe, 0.6), outline=False)  # nếp áo
    _poly(ctx, [(sh[0] - 4, sh[1] + 1), (sh[0] + 4, sh[1] + 1), (sh[0], sh[1] + 16)], SLATE, lw=1.2)
    _seg(ctx, (hip[0] - 11, hip[1] + 2), (hip[0] + 11, hip[1] + 2), 2.2, pal["trim"], outline=False)
    # chân gần
    shoe(p["legA"] * 0.6 - 2, -2 - p["liftA"], INK)
    # cổ và đầu
    _seg(ctx, sh, head, 4.0, shade(skin, 0.85), outline=False)
    _head(ctx, head[0], head[1], 1.0, pal, expr, mouth)
    # tay gần: cuộn giấy, hoặc bút khi tấn công
    hF, aF = _arm(ctx, sh, p["armF"], robe, skin)
    if anim == "attack":
        _brush(ctx, hF, aF, p["shout"])
    else:
        _scroll(ctx, hF)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, pal, ph, expr, mouth):
    robe = pal["robe"]
    skin = pal["skin"]
    bob = 1.0 * math.sin(TAU * ph)
    ctx.save()
    ctx.translate(0, bob)
    _poly(ctx, [(-8, -10), (8, -10), (9, -20), (-9, -20)], shade(skin, 0.85), lw=1.2)
    body = [(-50, 70), (-46, -4), (-14, -16), (14, -16), (46, -4), (50, 70)]
    _poly(ctx, body, robe, lw=2.5)
    _poly(ctx, [(-50, 70), (-46, -4), (-14, -16), (-2, -16), (-6, 70)], mix(robe, (1, 1, 1), 0.12), outline=False)
    _poly(ctx, [(-16, -16), (16, -16), (0, 22)], SLATE, lw=1.5)
    _seg(ctx, (-50, 30), (50, 30), 5, pal["trim"], outline=False)
    _seg(ctx, (22, 44), (46, 36), 8, PAPER)
    _circle(ctx, 22, 44, 4.5, skin, lw=1.2)
    _head(ctx, 0, -34, 2.4, pal, expr, mouth)
    ctx.restore()


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc tại điểm chạm đất, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
    anim: idle | walk | run | attack | die | dead. ph: pha 0..1.
    expr: neutral | angry | determined | sad | shout | smile | fear.
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    pal = _kit(kit)
    if expr not in EYE_H:
        expr = "neutral"
    if mouth not in VIS:
        mouth = "X"
    ph = ph % 1.0
    if view == "bust":
        _bust(ctx, pal, ph, expr, mouth)
        return
    if anim not in ("idle", "walk", "run", "attack", "die", "dead"):
        anim = "idle"
    # bóng đổ dưới chân: nguồn sáng trên-trái nên bóng rơi về phía phải
    ctx.save()
    alpha = 0.22 if anim == "dead" else 0.3
    wide = 46 if anim in ("die", "dead") else 34
    _ell(ctx, 6 if anim not in ("die", "dead") else -10, 1, wide, 5, (0, 0, 0), alpha)
    ctx.restore()
    _full(ctx, pal, anim, ph, expr, mouth)
