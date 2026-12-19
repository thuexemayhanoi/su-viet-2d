# -*- coding: utf-8 -*-
"""NV086 - Tống Thần Tông, Hoàng đế Tống (năm 1075, chính sử).
Long bào vàng (màu nhân vật), trẻ, không vũ khí, mũ cánh chuồn (kit K29).
Kiểu cắt giấy cutout: viền nâu sẫm, mảng phẳng, một nguồn sáng từ trên-trái.
Gốc view="full": điểm chạm đất. Gốc view="bust": giữa ngực."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

TAU = math.tau
META = {"id": "NV086", "ten": "Tống Thần Tông", "height": 1.0}

ROBE = (0.957, 0.816, 0.247)
ROBE_SH = shade(ROBE, 0.78)
ROBE_DK = shade(ROBE, 0.62)
INK = (0.16, 0.10, 0.07)
MOUTH_IN = (0.30, 0.10, 0.08)
LIP = (0.72, 0.42, 0.36)
TEETH = (0.96, 0.95, 0.90)
SHOE = (0.12, 0.08, 0.06)
TONGUE = (0.78, 0.38, 0.38)

# khẩu hình: (rộng, cao) theo R; cao tối thiểu để đọc ở cỡ nhỏ
VISEME = {"X": (0.42, 0.0), "A": (0.50, 0.60), "E": (0.60, 0.36), "I": (0.70, 0.22),
          "O": (0.34, 0.44), "U": (0.24, 0.26), "F": (0.44, 0.16)}
BRO = {"neutral": (0.52, 0.52), "angry": (0.66, 0.26), "determined": (0.44, 0.40),
       "sad": (0.42, 0.74), "shout": (0.78, 0.78), "smile": (0.50, 0.54), "fear": (0.80, 0.82)}
EYE = {"neutral": 0.14, "angry": 0.08, "determined": 0.10, "sad": 0.12,
       "shout": 0.20, "smile": 0.0, "fear": 0.0}


def _rgba(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _edge(ctx, pts, lw=2.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _rgba(ctx, OUTLINE)
    ctx.set_line_width(lw)
    ctx.stroke()


def _lit_poly(ctx, pts, col, sh_col, x0):
    """Tô sáng; phần x > x0 tô bóng hai lớp (đậm rồi nhạt) để chuyển khối."""
    _poly(ctx, pts, col, outline=False)
    ctx.save()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.clip()
    _rgba(ctx, sh_col)
    ctx.rectangle(x0, -400, 400, 500)
    ctx.fill()
    _rgba(ctx, mix(sh_col, col, 0.5))
    ctx.rectangle(x0 + 14, -400, 400, 500)
    ctx.fill()
    ctx.restore()
    _edge(ctx, pts)


def _ground(ctx, rx, lx=0.0):
    ctx.save()
    ctx.translate(lx, 0)
    ctx.scale(1.0, 0.18)
    ctx.arc(0, 0, rx, 0, TAU)
    ctx.restore()
    _rgba(ctx, (0.10, 0.08, 0.06), 0.30)
    ctx.fill()


def _mouth(ctx, mx, my, R, mouth, expr, lw):
    w, h = VISEME.get(mouth, VISEME["X"])
    if expr == "shout" and h > 0:
        h *= 1.2
    if mouth == "F":
        rx = w * R / 2
        _poly(ctx, [(mx - rx, my - 0.02 * R), (mx, my + 0.16 * R), (mx + rx, my - 0.02 * R)], LIP, lw=0.9)
        _poly(ctx, [(mx - rx, my - 0.08 * R), (mx + rx * 0.9, my - 0.08 * R),
                    (mx + rx * 0.9, my), (mx - rx, my)], TEETH, lw=0.9)
        return
    if h <= 0.01:
        cor, bend = {"smile": (-0.10, 0.05), "sad": (0.10, -0.04)}.get(expr, (0.0, 0.0))
        hw = w * R / 2
        ctx.move_to(mx - hw, my + cor * R)
        ctx.curve_to(mx - hw / 3, my + bend * R, mx + hw / 3, my + bend * R, mx + hw, my + cor * R)
        ctx.set_line_cap(1)
        ctx.set_line_width(max(1.8, lw * 1.6))
        _rgba(ctx, INK)
        ctx.stroke()
        return
    rx, ry = w * R / 2, h * R / 2
    ctx.save()
    ctx.translate(mx, my)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _rgba(ctx, MOUTH_IN)
    ctx.fill_preserve()
    _rgba(ctx, INK)
    ctx.set_line_width(max(1.2, lw * 1.0))
    ctx.stroke()
    if mouth in ("O", "U"):          # môi chúm: viền môi dày
        ctx.save()
        ctx.translate(mx, my)
        ctx.scale(rx * 1.25, ry * 1.25)
        ctx.arc(0, 0, 1, 0, TAU)
        ctx.restore()
        _rgba(ctx, LIP)
        ctx.set_line_width(max(2.0, lw * 1.4))
        ctx.stroke()
    if h > 0.25:                     # lưỡi khi mở rộng
        ctx.save()
        ctx.translate(mx, my + ry * 0.55)
        ctx.scale(rx * 0.6, ry * 0.4)
        ctx.arc(0, 0, 1, 0, TAU)
        ctx.restore()
        _rgba(ctx, TONGUE)
        ctx.fill()


def _face(ctx, cx, cy, R, expr, mouth, skin, lw):
    """Mặt nhìn nghiêng ba phần tư hướng phải; mọi tỉ lệ theo R."""
    if expr not in BRO:
        expr = "neutral"
    ctx.save()
    ctx.arc(cx, cy, R, 0, TAU)
    ctx.clip()
    _circle(ctx, cx + 0.4 * R, cy + 0.25 * R, R * 1.05, shade(skin, 0.84), outline=False)
    _circle(ctx, cx - 0.1 * R, cy - 1.0 * R, 0.55 * R, shade(skin, 0.7), outline=False)
    _circle(ctx, cx + 0.5 * R, cy + 0.85 * R, 0.5 * R, shade(skin, 0.78), outline=False)
    ctx.restore()
    _circle(ctx, cx - 0.22 * R, cy + 0.08 * R, 0.24 * R, shade(skin, 0.9), lw=max(0.8, lw * 0.8))
    vb, vf = BRO[expr]
    _seg(ctx, (cx + 0.14 * R, cy - vb * R), (cx + 0.72 * R, cy - vf * R),
         max(2.0, 0.20 * R), INK, outline=False)
    ex, ey = cx + 0.46 * R, cy - 0.14 * R
    if expr == "smile":              # mắt cười: vòng cung lên
        ctx.move_to(ex - 0.24 * R, ey + 0.02 * R)
        ctx.curve_to(ex - 0.08 * R, ey - 0.26 * R, ex + 0.12 * R, ey - 0.26 * R, ex + 0.24 * R, ey + 0.02 * R)
        ctx.set_line_width(max(1.8, 0.16 * R))
        ctx.set_line_cap(1)
        _rgba(ctx, INK)
        ctx.stroke()
    elif expr == "fear":             # mắt mở to, lòng đen nhỏ
        _circle(ctx, ex, ey, 0.30 * R, (0.97, 0.95, 0.90), lw=max(1.0, lw * 0.9))
        _circle(ctx, ex + 0.04 * R, ey + 0.02 * R, 0.13 * R, INK, outline=False)
        _seg(ctx, (ex - 0.34 * R, ey - 0.36 * R), (ex - 0.10 * R, ey - 0.30 * R), 1.2, INK, outline=False)
    else:
        eh = EYE[expr] * R
        droop = 0.08 * R if expr == "sad" else 0.0
        _poly(ctx, [(ex - 0.26 * R, ey + droop), (ex, ey - eh), (ex + 0.24 * R, ey), (ex, ey + eh * 0.6)],
              INK, outline=False)
        if eh > 0.1 * R:
            _circle(ctx, ex + 0.05 * R, ey - 0.02 * R, 0.04 * R, (1, 1, 1), outline=False)
    _seg(ctx, (cx + 0.62 * R, cy - 0.12 * R), (cx + 0.92 * R, cy + 0.16 * R), max(1.0, 0.12 * R),
         shade(skin, 0.7), outline=False)
    _seg(ctx, (cx + 0.92 * R, cy + 0.16 * R), (cx + 0.62 * R, cy + 0.24 * R), max(1.0, 0.09 * R),
         shade(skin, 0.7), outline=False)
    _seg(ctx, (cx + 0.50 * R, cy + 0.38 * R), (cx + 0.92 * R, cy + 0.34 * R), max(1.0, 0.10 * R),
         INK, outline=False)
    _mouth(ctx, cx + 0.50 * R, cy + 0.56 * R, R, mouth, expr, lw)


def _hat(ctx, cx, cy, R, gold, ext=2.0):
    """Mũ cánh chuồn: thân đen, hai cánh dày bản xòe ra sau, viền vàng."""
    _poly(ctx, [(cx - 0.7 * R, cy - 1.05 * R), (cx - ext * R, cy - 1.30 * R),
                (cx - ext * R + 0.05 * R, cy - 0.92 * R), (cx - 0.7 * R, cy - 0.75 * R)], INK, lw=1.2)
    _poly(ctx, [(cx + 0.5 * R, cy - 1.15 * R), (cx + ext * 0.95 * R, cy - 1.40 * R),
                (cx + ext * 0.95 * R, cy - 1.05 * R), (cx + 0.6 * R, cy - 0.88 * R)], INK, lw=1.2)
    _poly(ctx, [(cx - 0.92 * R, cy - 0.35 * R), (cx + 0.92 * R, cy - 0.35 * R),
                (cx + 0.8 * R, cy - 1.3 * R), (cx - 0.8 * R, cy - 1.42 * R)], INK, lw=1.4)
    _seg(ctx, (cx - 0.5 * R, cy - 1.12 * R), (cx + 0.3 * R, cy - 1.22 * R), max(1.0, 0.09 * R),
         mix(INK, (1, 1, 1), 0.15), outline=False)
    _seg(ctx, (cx - 0.95 * R, cy - 0.40 * R), (cx + 0.95 * R, cy - 0.40 * R), max(1.2, 0.14 * R),
         gold, outline=False)


def _arm(ctx, sh, a, sleeve, cuff, skin, hand_r=3.6):
    """Tay áo: ống hẹp ở vai, loe ở cổ tay; cửa tay là dải riêng có viền."""
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    dx, dy = h[0] - e[0], h[1] - e[1]
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    w0, w1, w2 = 6.0, 7.5, 9.0
    _poly(ctx, [(sh[0] + nx * w0, sh[1] + ny * w0), (e[0] + nx * w1, e[1] + ny * w1),
                (h[0] + nx * w2, h[1] + ny * w2), (h[0] - nx * w2, h[1] - ny * w2),
                (e[0] - nx * w1, e[1] - ny * w1), (sh[0] - nx * w0, sh[1] - ny * w0)], sleeve, lw=1.6)
    c = (e[0] + dx * 0.78, e[1] + dy * 0.78)
    _seg(ctx, (c[0] + nx * (w2 + 1.5), c[1] + ny * (w2 + 1.5)),
         (c[0] - nx * (w2 + 1.5), c[1] - ny * (w2 + 1.5)), 3.0, cuff, outline=False)
    _seg(ctx, (c[0] + nx * (w2 + 1.5), c[1] + ny * (w2 + 1.5)),
         (c[0] - nx * (w2 + 1.5), c[1] - ny * (w2 + 1.5)), 1.0, shade(cuff, 0.6), outline=False)
    hand = _pt(h, a[0] + a[1], 4)
    _circle(ctx, hand[0], hand[1], hand_r, skin, lw=1.2)


def _full(ctx, kit, anim, ph, expr, mouth, gold, skin, dark):
    p = pose(anim, ph, "wave" if anim == "attack" else "idle")
    _ground(ctx, 40 if p["rot"] else 30, lx=8)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 32)
    head = _pt(sh, 180 + lean, 14)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    sway = 0.45 * p["legF"][0]

    if anim == "attack":            # hô lệnh: tay phải đưa ra trước, khuỷu hơi gập
        armB = (72 + 6 * math.sin(TAU * ph), 28)
        armF = (60, 45)
    else:
        armB, armF = p["armB"], p["armF"]

    _arm(ctx, sh, armB, ROBE_SH, dark, skin)
    for lg, dx in ((p["legB"], -10), (p["legF"], 10)):
        fx = dx + lg[0] * 0.45
        lift = max(0.0, lg[1] - 8) * 0.25
        _poly(ctx, [(fx - 9, -6 - lift), (fx + 7, -6 - lift), (fx + 9, -lift * 0.4), (fx - 9, 0)], SHOE, lw=1.2)
    skirt = [(hip[0] - 13, hip[1] - 2), (hip[0] + 13, hip[1] - 2), (25 + sway, 0), (-27 + sway, 0)]
    _lit_poly(ctx, skirt, ROBE, ROBE_SH, hip[0] + 6)
    _seg(ctx, (-17 + sway * 0.5, -3), (-22 + sway, -18), 1.2, ROBE_DK, outline=False)   # nếp gấp vạt
    _seg(ctx, (14 + sway * 0.5, -3), (18 + sway, -18), 1.2, ROBE_DK, outline=False)
    _seg(ctx, (-27 + sway, -1), (25 + sway, -1), 3.5, dark, outline=False)
    torso = [(hip[0] - 13 * n[0], hip[1] - 13 * n[1]), (hip[0] + 13 * n[0], hip[1] + 13 * n[1]),
             (sh[0] + 17 * n[0], sh[1] + 17 * n[1]), (sh[0] - 17 * n[0], sh[1] - 17 * n[1])]
    _lit_poly(ctx, torso, ROBE, ROBE_SH, hip[0] + 6)
    collar = [(sh[0] - 8 * n[0], sh[1] - 1), (sh[0] + 8 * n[0], sh[1] - 1), (mid[0] + 3 * n[0], mid[1] + 4)]
    _poly(ctx, collar, dark, lw=1.2)
    _seg(ctx, (hip[0] - 13 * n[0], hip[1] - 4), (hip[0] + 13 * n[0], hip[1] - 4), 4, dark, outline=False)
    _circle(ctx, hip[0] + 1, hip[1] - 4, 2.4, gold, lw=1)
    _circle(ctx, mid[0] - 4, mid[1] - 2, 3.2, gold, lw=1)
    _arm(ctx, sh, armF, ROBE, dark, skin)
    _seg(ctx, sh, head, 6, skin)
    _circle(ctx, sh[0] + 1, sh[1] - 3, 8, ROBE_SH, outline=False)
    _circle(ctx, head[0] - 5, head[1] - 5, 4.5, INK, outline=False)
    R = 11.0
    _circle(ctx, head[0], head[1], R, skin)
    _face(ctx, head[0], head[1], R, expr, mouth, skin, lw=1.0)
    _hat(ctx, head[0], head[1], R, gold, ext=2.1)
    ctx.restore()


def _bust(ctx, kit, ph, expr, mouth, gold, skin, dark):
    bob = 1.2 * math.sin(TAU * ph)
    hx, hy = 0.0, -62.0 + bob
    body = [(-64, 8), (-62, -16), (-46, -26), (0, -30), (46, -26), (62, -16), (64, 8)]
    _lit_poly(ctx, body, ROBE, ROBE_SH, 6)
    _seg(ctx, (-30, -22), (-26, 4), 1.2, ROBE_DK, outline=False)     # nếp áo
    _seg(ctx, (30, -22), (26, 4), 1.2, ROBE_DK, outline=False)
    _poly(ctx, [(-10, -38), (10, -38), (12, -28), (-12, -28)], shade(skin, 0.78), lw=1.5)
    _poly(ctx, [(-24, -30), (24, -30), (0, -6)], dark, lw=1.5)
    _circle(ctx, -34, -8, 6, gold, lw=1.5)
    _seg(ctx, (-34, -8), (-30, -4), 1.5, dark, outline=False)
    _lit_poly(ctx, [(44, -24), (62, -16), (60, 8), (42, 8)], ROBE, ROBE_SH, 52)
    _seg(ctx, (42, -2), (61, -2), 3, dark, outline=False)
    _lit_poly(ctx, [(-62, -16), (-46, -22), (-44, 8), (-60, 8)], ROBE, ROBE_SH, -60)
    _seg(ctx, (-60, -2), (-44, -2), 3, dark, outline=False)
    _circle(ctx, hx - 17, hy - 8, 12, INK, outline=False)
    _circle(ctx, hx, hy, 27, skin)
    _face(ctx, hx, hy, 27, expr, mouth, skin, lw=2.2)
    _hat(ctx, hx, hy, 27, gold, ext=2.0)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc tại điểm chạm đất, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
    anim: idle | walk | run | attack | die | dead; expr: neutral | angry | determined |
    sad | shout | smile | fear; mouth: X | A | E | I | O | U | F."""
    kit = kit or {}
    if expr not in BRO:
        expr = "neutral"
    if mouth not in VISEME:
        mouth = "X"
    gold = hex2rgb(kit.get("mau_vien") or "#FFC107")
    skin = hex2rgb(kit.get("mau_da") or "#D9B38C")
    dark = hex2rgb(kit.get("mau_ao") or "#4E342E")
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, ph % 1.0, expr, mouth, gold, skin, dark)
    else:
        _full(ctx, kit, anim, ph % 1.0, expr, mouth, gold, skin, dark)
    ctx.restore()
