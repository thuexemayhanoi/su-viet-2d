# -*- coding: utf-8 -*-
"""NV085 - Vương An Thạch (Tống, 1075), tể tướng cải cách.
Vẽ bằng pycairo theo kiểu cắt giấy 2D. Chỉ dùng math và cairo (qua engine.rig)."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV085", "ten": "Vương An Thạch", "height": 1.0}

TAU = math.tau
INK = (0.08, 0.06, 0.05)
SLATE = hex2rgb("#5D6D7E")
BEARD = (0.62, 0.60, 0.58)
PAPER = (0.93, 0.89, 0.78)
WOOD = (0.42, 0.28, 0.16)
VIS = "XAEIOUF"

EYE_H = {"neutral": 1.1, "angry": 0.5, "determined": 0.7, "sad": 0.9,
         "shout": 1.4, "smile": 0.3, "fear": 1.7}
BROW = {"neutral": (-4.4, -4.6), "angry": (-2.4, -6.0), "determined": (-3.4, -5.0),
        "sad": (-5.8, -3.4), "shout": (-4.0, -6.4), "smile": (-4.8, -5.0), "fear": (-6.4, -5.6)}
MOUTH_CORNER = {"neutral": 0.0, "angry": -0.6, "determined": -0.2, "sad": -1.0,
                "shout": 0.0, "smile": 1.0, "fear": -0.4}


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
             armF=(14.0, 24.0), armB=(26.0, 40.0), rot=0.0, shout=0.0, drop=0.0)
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
        # viết mạnh: nghiêng người tới, bút đưa mạnh về phía trước rồi rụt lại
        k = math.sin(math.pi * min(1.0, ph / 0.6)) if ph < 0.6 else 0.0
        p["lean"] = 8 + 14 * k
        p["legA"] = 22
        p["legB"] = -20
        p["liftB"] = 2 * k
        p["armF"] = (44 + 62 * k, 40 - 26 * k)
        p["armB"] = (26 + 10 * k, 40)
        p["shout"] = k
    elif anim == "die":
        t = min(1.0, ph * 1.2)
        p["rot"] = -82 * t
        p["drop"] = 30 * t
        p["armF"] = (60 + 60 * t, 30)
        p["armB"] = (80, 20)
    elif anim == "dead":
        p["rot"] = -82
        p["drop"] = 30
        p["armF"] = (120, 30)
        p["armB"] = (90, 10)
    return p


# ---------------------------------------------------------------- mặt
def _mouth(ctx, vis, expr, skin):
    mx, my = 4.9, 4.6
    lip = shade(skin, 0.7)
    corner = MOUTH_CORNER.get(expr, 0.0)
    ctx.save()
    ctx.translate(mx, my)
    ctx.scale(1.35, 1.35)                # khẩu hình lớn hơn để đọc được ở cỡ nhỏ
    ctx.translate(-mx, -my)
    if vis == "X":
        _seg(ctx, (mx - 2.0, my), (mx + 2.0, my + corner * 0.5), 0.9, INK, outline=False)
    elif vis == "A":
        rx, ry = (2.4, 3.2) if expr == "shout" else (1.9, 2.6)
        _ell(ctx, mx + 0.3, my + 0.3, rx, ry, INK)
        _ell(ctx, mx + 0.3, my + ry - 0.8, rx * 0.6, 0.8, (0.62, 0.26, 0.22))
    elif vis == "E":
        _ell(ctx, mx, my + 0.2, 2.8, 1.5, INK)
        _seg(ctx, (mx - 2.8, my), (mx + 2.8, my), 0.5, (0.55, 0.22, 0.2), outline=False)
    elif vis == "I":
        _ell(ctx, mx, my, 3.0, 1.0, INK)
        _seg(ctx, (mx - 2.2, my - 0.3), (mx + 2.2, my - 0.3), 0.5, PAPER, outline=False)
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
        _seg(ctx, (mx - 2.0, my), (mx - 2.8, my + corner), 0.7, INK, outline=False)
        _seg(ctx, (mx + 2.0, my), (mx + 2.8, my + corner), 0.7, INK, outline=False)
    ctx.restore()


def _head(ctx, cx, cy, k, pal, expr, mouth):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(k, k)
    skin = pal["skin"]
    _circle(ctx, -1.8, 0.8, 2.0, shade(skin, 0.8), outline=False)     # tai
    _circle(ctx, 0, 0, 10, shade(skin, 0.8), outline=False)
    _circle(ctx, -0.8, -0.8, 8.9, skin, outline=False)
    _ell(ctx, 4.8, 1.0, 2.6, 5.0, shade(skin, 0.84), 0.8)              # bóng khối bên phải
    _ell(ctx, -3.0, -7.0, 3.0, 1.6, mix(skin, (1, 1, 1), 0.25), 0.6)   # điểm sáng trán
    ctx.arc(0, 0, 10, 0, TAU)
    _c(ctx, INK)
    ctx.set_line_width(1.0)
    ctx.stroke()
    # râu dê bám theo hàm: một dải dài từ má dưới xuống cằm, có viền
    beard = [(2.4, 5.6), (6.6, 6.2), (6.0, 11.0), (4.6, 14.4), (3.0, 12.0)]
    _poly(ctx, beard, BEARD, lw=0.8)
    _seg(ctx, (4.2, 8.6), (4.4, 12.6), 0.5, shade(BEARD, 0.6), outline=False)
    # mắt có tròng, lòng trắng và mí
    eh = EYE_H.get(expr, 1.1)
    for ex in (3.0, 6.4):
        _ell(ctx, ex, -1.8, 1.25, eh, (0.97, 0.95, 0.9))
        _ell(ctx, ex + 0.2, -1.8, 0.85, min(eh, 1.2), INK)
        if expr in ("angry", "determined"):
            _seg(ctx, (ex - 1.6, -2.9), (ex + 1.6, -2.2), 1.0, INK, outline=False)
    # lông mày dày
    bi, bo = BROW.get(expr, BROW["neutral"])
    _seg(ctx, (2.0, bi), (7.8, bo), 1.5 if expr in ("determined", "angry") else 1.1, INK, outline=False)
    if expr in ("angry", "shout", "fear"):
        _seg(ctx, (3.0, -6.8), (6.6, -6.4), 0.6, shade(skin, 0.6), outline=False)
    # mũi
    _seg(ctx, (4.4, -0.8), (6.0, 2.0), 0.8, shade(skin, 0.7), outline=False)
    _circle(ctx, 5.8, 2.1, 0.5, shade(skin, 0.6), outline=False)
    _seg(ctx, (3.4, 3.0), (3.6, 5.2), 0.6, shade(skin, 0.7), outline=False)
    _mouth(ctx, mouth, expr, skin)
    # mũ cánh chuồn
    cap = (0.12, 0.10, 0.09)
    _poly(ctx, [(-8, -6.5), (-21, -9.5), (-23, -7.2), (-8, -5.2)], cap, outline=False)
    _poly(ctx, [(8, -6.5), (21, -9.5), (23, -7.2), (8, -5.2)], cap, outline=False)
    _seg(ctx, (-21.5, -8.6), (-8, -5.6), 0.7, pal["trim"], outline=False)
    _seg(ctx, (21.5, -8.6), (8, -5.6), 0.7, pal["trim"], outline=False)
    ctx.arc(0, -7, 8.4, math.pi, TAU)
    ctx.close_path()
    _c(ctx, cap)
    ctx.fill()
    _poly(ctx, [(-8.6, -7.6), (8.6, -7.6), (8.6, -6.0), (-8.6, -6.0)], pal["cap"], outline=False)
    _seg(ctx, (-8.4, -6.0), (8.4, -6.0), 0.6, pal["trim"], outline=False)
    ctx.restore()


# ---------------------------------------------------------------- tay, tay áo, cuộn
def _arm(ctx, sh, a, col, skin, w=6.5):
    e = _pt(sh, a[0], 14)
    h = _pt(e, a[0] + a[1], 13)
    _seg(ctx, sh, e, w + 1.5, col)
    _seg(ctx, e, h, w, col)
    _circle(ctx, h[0], h[1], 2.8, skin, lw=1)
    return h, a[0] + a[1], e


def _sleeve(ctx, sh, e, h, col):
    """Tay áo rộng: loe ra ở cổ tay, bám theo đoạn cánh tay."""
    def perp(p, q):
        dx, dy = q[0] - p[0], q[1] - p[1]
        L = math.hypot(dx, dy) or 1.0
        return (-dy / L, dx / L)
    n1 = perp(sh, e)
    n2 = perp(e, h)
    pts = [(sh[0] + n1[0] * 4.5, sh[1] + n1[1] * 4.5), (e[0] + n1[0] * 6, e[1] + n1[1] * 6),
           (h[0] + n2[0] * 8, h[1] + n2[1] * 8), (h[0] - n2[0] * 6, h[1] - n2[1] * 6),
           (e[0] - n1[0] * 6, e[1] - n1[1] * 6), (sh[0] - n1[0] * 4.5, sh[1] - n1[1] * 4.5)]
    _poly(ctx, pts, col, lw=1.4)


def _scroll(ctx, hand, trim):
    """Cuộn thư tịch: giấy dài, hai đầu cuộn gỗ, dây buộc nâu."""
    x0, y0 = hand[0] - 11, hand[1] - 3
    x1, y1 = hand[0] + 9, hand[1] + 2
    _poly(ctx, [(x0, y0 - 3), (x1, y1 - 3), (x1, y1 + 3), (x0, y0 + 3)], PAPER, lw=1.0)
    _seg(ctx, (x0 - 1, y0), (x0 - 1, y0 - 0.1), 6.0, WOOD)
    _seg(ctx, (x1 + 1, y1), (x1 + 1, y1), 6.0, WOOD)
    _seg(ctx, (x0 + 4, y0 - 2), (x0 + 4, y0 + 2), 1.4, trim, outline=False)
    _seg(ctx, (hand[0] - 4, hand[1] - 4), (hand[0] - 4, hand[1] + 4), 0.5, shade(PAPER, 0.6), outline=False)


def _brush(ctx, hand, ang, shout):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    tip = (hand[0] + d[0] * 32, hand[1] + d[1] * 32)
    _seg(ctx, hand, tip, 1.8, WOOD, outline=False)
    _seg(ctx, (hand[0] + d[0] * 22, hand[1] + d[1] * 22), tip, 2.8, INK, outline=False)
    _circle(ctx, tip[0], tip[1], 1.8, INK, outline=False)
    if shout > 0.4:
        _seg(ctx, (tip[0] + 1, tip[1] + 1), (tip[0] + 7, tip[1] + 4), 0.8, INK, outline=False)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, pal, anim, ph, expr, mouth):
    p = _pose(anim, ph)
    robe, skin, trim = pal["robe"], pal["skin"], pal["trim"]
    dark = shade(robe, 0.72)
    ctx.save()
    hip_y = -44 + p["drop"] - p["bob"]
    if p["rot"]:
        ctx.translate(0, hip_y)
        ctx.rotate(math.radians(p["rot"]))
        ctx.translate(0, -hip_y)
    hip = (0.0, hip_y)
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 34)
    head = _pt(sh, 180 + lean, 14)

    def shoe(x, y, col):
        _poly(ctx, [(x - 4, y - 3), (x + 7, y - 3), (x + 8, y + 1), (x - 4, y + 1)], col, lw=1)

    # tay xa + tay áo xa
    hB, aB, eB = _arm(ctx, sh, p["armB"], dark, skin)
    _sleeve(ctx, sh, eB, hB, shade(robe, 0.6))
    shoe(p["legB"] * 0.6 - 2, -2 - p["liftB"], INK)
    # thân áo dài
    hs = p["hem"]
    body = [(sh[0] - 9, sh[1]), (sh[0] + 9, sh[1]), (hip[0] + 12, hip[1] + 10),
            (hip[0] + 17, -3 + hs), (hip[0] - 17, -3 - hs), (hip[0] - 12, hip[1] + 10)]
    _poly(ctx, body, robe, lw=2.0)
    # mảng sáng bên trái (nguồn sáng trên-trái) và mảng tối bên phải
    lit = [(sh[0] - 9, sh[1]), (sh[0] + 1, sh[1]), (hip[0] + 1, -3), (hip[0] - 17, -3 - hs), (hip[0] - 12, hip[1] + 10)]
    _poly(ctx, lit, mix(robe, (1, 1, 1), 0.14), outline=False)
    dark_side = [(sh[0] + 3, sh[1]), (sh[0] + 9, sh[1]), (hip[0] + 17, -3 + hs), (hip[0] + 6, -3 + hs)]
    _poly(ctx, dark_side, shade(robe, 0.7), outline=False)
    _seg(ctx, (hip[0] - 16, -4 - hs), (hip[0] - 12, hip[1] + 12), 1.0, shade(robe, 0.6), outline=False)
    _poly(ctx, [(sh[0] - 4, sh[1] + 1), (sh[0] + 4, sh[1] + 1), (sh[0], sh[1] + 16)], SLATE, lw=1.2)
    _seg(ctx, (hip[0] - 11, hip[1] + 2), (hip[0] + 11, hip[1] + 2), 2.2, trim, outline=False)
    shoe(p["legA"] * 0.6 - 2, -2 - p["liftA"], INK)
    # cổ, bóng cổ dưới cằm và đầu
    _seg(ctx, sh, head, 4.0, shade(skin, 0.85), outline=False)
    _seg(ctx, (sh[0] - 1, sh[1] - 4), (head[0] + 2, head[1] + 6), 2.0, shade(skin, 0.65), outline=False)
    _head(ctx, head[0], head[1], 1.0, pal, expr, mouth)
    # tay gần + tay áo gần + vật cầm
    hF, aF, eF = _arm(ctx, sh, p["armF"], robe, skin)
    _sleeve(ctx, sh, eF, hF, robe)
    if anim == "attack":
        _brush(ctx, hF, aF, p["shout"])
    else:
        _scroll(ctx, hF, trim)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, pal, ph, expr, mouth):
    robe, skin, trim = pal["robe"], pal["skin"], pal["trim"]
    bob = 1.0 * math.sin(TAU * ph)
    ctx.save()
    ctx.translate(0, bob)
    _poly(ctx, [(-8, -10), (8, -10), (9, -20), (-9, -20)], shade(skin, 0.7), lw=1.2)   # cổ
    body = [(-50, 70), (-46, -4), (-14, -16), (14, -16), (46, -4), (50, 70)]
    _poly(ctx, body, robe, lw=2.5)
    _poly(ctx, [(-50, 70), (-46, -4), (-14, -16), (-2, -16), (-6, 70)], mix(robe, (1, 1, 1), 0.12), outline=False)
    _poly(ctx, [(14, -16), (46, -4), (50, 70), (20, 70)], shade(robe, 0.7), outline=False)
    _poly(ctx, [(-16, -16), (16, -16), (0, 22)], SLATE, lw=1.5)
    _seg(ctx, (-50, 30), (50, 30), 5, trim, outline=False)
    _seg(ctx, (22, 44), (46, 36), 9, PAPER)
    _seg(ctx, (38, 37), (46, 36), 9, WOOD, outline=False)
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
    ctx.save()
    alpha = 0.22 if anim == "dead" else 0.3
    wide = 46 if anim in ("die", "dead") else 34
    _ell(ctx, 6 if anim not in ("die", "dead") else -10, 1, wide, 5, (0, 0, 0), alpha)
    ctx.restore()
    _full(ctx, pal, anim, ph, expr, mouth)
