# -*- coding: utf-8 -*-
"""NV105 - Trần Kiện, hoàng thân hàng giặc (năm 1285).
Cutout 2D bằng cairo. Áo tím nhạt (#6C3483), viền vàng từ kit K28, cưỡi ngựa, không vũ khí."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV105", "ten": "Trần Kiện", "height": 1.0}
TAU = math.tau
ROBE = mix(hex2rgb("#6C3483"), (1.0, 1.0, 1.0), 0.32)
HAIR = (0.08, 0.06, 0.06)
EYE_W = (0.96, 0.95, 0.92)
LIP = (0.50, 0.22, 0.20)
MUSTACHE = (0.10, 0.07, 0.06)
COAT = (0.35, 0.24, 0.16)
TEETH = (0.96, 0.94, 0.9)
HOOF = (0.12, 0.09, 0.07)

EXPR = {
    "neutral":    dict(brow=0.0, lift=0.0, eye=1.0, curve=0.0, open=0.0, squint=0.0),
    "angry":      dict(brow=-1.0, lift=0.5, eye=0.8, curve=-0.7, open=0.0, squint=0.2),
    "determined": dict(brow=-0.5, lift=0.3, eye=0.85, curve=-0.2, open=0.0, squint=0.1),
    "sad":        dict(brow=0.9, lift=-0.3, eye=0.9, curve=-0.8, open=0.0, squint=0.0),
    "shout":      dict(brow=-0.6, lift=0.4, eye=1.1, curve=0.0, open=1.0, squint=0.0),
    "smile":      dict(brow=0.2, lift=0.0, eye=0.45, curve=0.9, open=0.0, squint=0.6),
    "fear":       dict(brow=0.8, lift=-0.8, eye=1.35, curve=-0.3, open=0.6, squint=0.0),
}

# khẩu hình: (rộng, cao, kiểu) - đã phóng to để đọc được ở cỡ nhỏ
VIS = {"X": (13, 0, "closed"), "A": (12, 14, "open"), "E": (17, 8, "open"),
       "I": (16, 4, "open"), "O": (8, 12, "round"), "U": (7, 5, "pursed"), "F": (13, 3, "teeth")}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _lit(ctx, pts, col, lw=2.0):
    """Cắt giấy: lớp tối lệch xuống-phải làm bóng cạnh, lớp chính đè lên, mép sáng nhỏ trên-trái."""
    off = [(x + 4, y + 4) for x, y in pts]
    _poly(ctx, off, shade(col, 0.6), lw=lw, outline=False)
    _poly(ctx, pts, col, lw=lw)
    # mép sáng: dải mỏng dọc cạnh trên-trái
    n = len(pts)
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        if (a[0] + b[0]) / 2 < 0 or (a[1] + b[1]) / 2 < -20:
            _seg(ctx, (a[0] + 1.5, a[1] + 1.5), (b[0] + 1.5, b[1] + 1.5), 2.0,
                 mix(col, (1, 1, 1), 0.28), outline=False)


def _shadow(ctx, x, y, rx, ry, a=0.35):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, (0.1, 0.05, 0.02), a); ctx.fill()


def _eye(ctx, ex, ey, E):
    rx = 5.2
    ry = max(0.6, 3.6 * E["eye"] * (1 - 0.55 * E["squint"]))
    ctx.save(); ctx.translate(ex, ey); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, EYE_W); ctx.fill_preserve(); ctx.set_line_width(0.8); _c(ctx, OUTLINE); ctx.stroke()
    _circle(ctx, ex + 1.3, ey + 0.4, 2.3, HAIR, outline=False)
    _circle(ctx, ex + 0.5, ey - 0.6, 0.7, (1, 1, 1), outline=False)
    lid = ey - ry * 0.55
    _seg(ctx, (ex - rx, lid), (ex + rx, lid - 0.4 * E["brow"]), 1.8, HAIR, outline=False)


def _brow(ctx, ex, E):
    y_in = -12 - E["brow"] * 3.5 - E["lift"] * 3
    y_out = -12 + E["brow"] * 0.8 - E["lift"] * 3
    _seg(ctx, (ex - 6, y_out), (ex + 6, y_in), 2.8, HAIR, outline=False)


def _mouth(ctx, mx, my, vis, E):
    w, h, kind = VIS.get(vis, VIS["X"])
    c = E["curve"]
    o = E["open"]
    h = h + 7 * o
    if kind == "closed" and o < 0.05:
        cy = my - c * 2.2
        ctx.move_to(mx - w / 2, cy)
        ctx.curve_to(mx - w / 4, my + c * 0.8 + 1.2, mx + w / 4, my + c * 0.8 + 1.2, mx + w / 2, cy)
        ctx.set_line_width(2.4); _c(ctx, LIP); ctx.stroke()
    elif kind == "teeth":
        _poly(ctx, [(mx - w / 2, my - 2.5), (mx + w / 2, my - 2.5), (mx + w / 2, my + 0.2), (mx - w / 2, my + 0.2)],
              TEETH, lw=0.8)
        _poly(ctx, [(mx - w / 2, my + 0.2), (mx + w / 2, my + 0.2), (mx + w / 2, my + 4.0), (mx - w / 2, my + 4.0)],
              (0.22, 0.06, 0.06), lw=0.8)
        _seg(ctx, (mx - w / 2, my + 4.0), (mx + w / 2, my + 4.0), 1.6, LIP, outline=False)
    elif kind == "pursed":
        cy = my - c * 1.0
        ctx.save(); ctx.translate(mx, cy); ctx.scale(w / 2 + 1.4, h / 2 + 1.4); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _c(ctx, LIP); ctx.fill()
        ctx.save(); ctx.translate(mx, cy); ctx.scale(w / 2 - 1.6, h / 2 - 1.2); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _c(ctx, (0.22, 0.06, 0.06)); ctx.fill()
    else:
        cy = my - c * 1.0
        rx, ry = w / 2, h / 2
        ctx.save(); ctx.translate(mx, cy); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _c(ctx, (0.22, 0.06, 0.06)); ctx.fill_preserve()
        ctx.set_line_width(2.8 if kind == "round" else 1.8); _c(ctx, LIP); ctx.stroke()
        if h > 5:
            _poly(ctx, [(mx - rx * 0.7, cy - ry * 0.85), (mx + rx * 0.7, cy - ry * 0.85),
                        (mx + rx * 0.7, cy - ry * 0.4), (mx - rx * 0.7, cy - ry * 0.4)], TEETH, outline=False)


def _head(ctx, cx, cy, r, skin, E, mouth):
    """Đầu vẽ trong toạ độ đơn vị (bán kính 28), mặt hướng sang phải."""
    k = r / 28.0
    ctx.save(); ctx.translate(cx, cy); ctx.scale(k, k)
    _circle(ctx, 0, 0, 28, shade(skin, 0.7), outline=False)
    _circle(ctx, -1.5, -1.0, 26.5, skin, outline=False)
    _circle(ctx, -8, -10, 6, mix(skin, (1, 1, 1), 0.3), outline=False)
    ctx.save(); ctx.translate(4, 20); ctx.scale(20, 7); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, shade(skin, 0.7), 0.45); ctx.fill()
    _circle(ctx, -2, 3, 4.5, shade(skin, 0.9), lw=1.2)
    # tóc: vòm đầu + đường chải + búi sau gáy
    angs = list(range(190, 290, 6))
    outer = [(28.8 * math.cos(math.radians(a)), 28.8 * math.sin(math.radians(a))) for a in angs]
    inner = [(18 * math.cos(math.radians(a)), 18 * math.sin(math.radians(a))) for a in reversed(angs)]
    _poly(ctx, outer + inner, HAIR, lw=1.5)
    _seg(ctx, (-14, -22), (6, -24), 1.2, (0.32, 0.28, 0.28), outline=False)
    _seg(ctx, (-10, -26), (4, -28), 1.0, (0.32, 0.28, 0.28), outline=False)
    _circle(ctx, -17, -24, 7, HAIR, lw=1.5)
    _circle(ctx, -18, -27, 2.2, (0.4, 0.35, 0.35), outline=False)
    for ex in (3, 16):
        _eye(ctx, ex, -3, E)
        _brow(ctx, ex, E)
    _seg(ctx, (20, -4), (23, 5), 2, shade(skin, 0.7), outline=False)
    _seg(ctx, (23, 5), (18, 6.5), 1.6, shade(skin, 0.7), outline=False)
    _seg(ctx, (11, 10.5), (24, 9), 4.0, MUSTACHE, outline=False)
    _seg(ctx, (24, 9), (25, 14), 2.4, MUSTACHE, outline=False)
    if E["curve"] > 0.5:
        _circle(ctx, 9, 6, 4, mix(skin, (0.9, 0.4, 0.4), 0.45), outline=False)
    _mouth(ctx, 13, 15, mouth, E)
    ctx.arc(0, 0, 28, 0, TAU); ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    ctx.restore()


def _leg(ctx, hip, lg, col, sit):
    if sit:
        k = (hip[0] + 20, hip[1]); f = (hip[0] + 26, hip[1] + 22)
    else:
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
    _seg(ctx, hip, k, 10, col); _seg(ctx, k, f, 9, col)
    _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
          (0.12, 0.08, 0.06), lw=1)


def _arm(ctx, sh, a, skin, sleeve, trim):
    """Tay thuôn: thân tay côn từ vai đến cổ tay, khuỷu tròn, đai viền ở cổ tay, bàn tay có ngón."""
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    ang = math.radians(a[0] + a[1])
    nx, ny = math.cos(ang), -math.sin(ang)
    # tay áo côn: rộng ở vai/khuỷu, hẹp ở cổ tay
    _poly(ctx, [(sh[0] + 5 * nx, sh[1] + 5 * ny), (e[0] + 4.5 * nx, e[1] + 4.5 * ny),
                (h[0] + 3 * nx, h[1] + 3 * ny), (h[0] - 3 * nx, h[1] - 3 * ny),
                (e[0] - 4.5 * nx, e[1] - 4.5 * ny), (sh[0] - 5 * nx, sh[1] - 5 * ny)], sleeve, lw=1.4)
    _circle(ctx, e[0], e[1], 4.5, shade(sleeve, 0.95), lw=1.0)
    w0 = _pt(e, a[0] + a[1], 11)
    _seg(ctx, w0, _pt(e, a[0] + a[1], 14), 7, trim, outline=False)
    _circle(ctx, h[0], h[1], 3.4, skin, lw=1)
    for d in (-1.6, 0.0, 1.6):
        _seg(ctx, (h[0], h[1]), (h[0] + 4 * math.cos(ang) + d * nx, h[1] + 4 * math.sin(ang) + d * ny),
             1.2, skin, outline=False)


def _figure(ctx, kit, anim, ph, E, mouth, seated=False):
    """Người toàn thân. Gốc = điểm chạm đất (hoặc yên ngựa khi seated)."""
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    cloth = hex2rgb(kit.get("mau_ao", "#795548"))
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    pants = shade(ROBE, 0.55)
    if seated:
        p = pose("idle", ph); p["sit"] = True
        p["armF"] = (55, 25); p["armB"] = (60, 30); p["lean"] = -3
        p["bob"] = 1.2 * math.sin(TAU * ph)
    else:
        p = pose(anim, ph, "thrust")
    sit = p["sit"]
    hip = (0, -28) if sit else (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    pr = (math.cos(math.radians(lean)), -math.sin(math.radians(lean)))
    u = (-math.sin(math.radians(lean)), -math.cos(math.radians(lean)))
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    _leg(ctx, hip, p["legB"], shade(pants, 0.85), sit)
    _arm(ctx, sh, p["armB"], skin, shade(ROBE, 0.8), shade(trim, 0.8))
    robe = [(sh[0] + 10 * pr[0], sh[1] + 10 * pr[1]), (sh[0] - 10 * pr[0], sh[1] - 10 * pr[1]),
            (hip[0] - 15 * pr[0], hip[1] + 22), (hip[0] + 15 * pr[0], hip[1] + 22)]
    _lit(ctx, robe, ROBE)
    collar = [(sh[0] + 6 * pr[0], sh[1] + 6 * pr[1]), (sh[0] - 6 * pr[0], sh[1] - 6 * pr[1]),
              (sh[0] - 9 * u[0], sh[1] - 9 * u[1])]
    _poly(ctx, collar, cloth, lw=1.2)
    _seg(ctx, (hip[0] - 15 * pr[0], hip[1] - 2), (hip[0] + 15 * pr[0], hip[1] - 2), 4, trim, outline=False)
    _leg(ctx, hip, p["legF"], pants, sit)
    _arm(ctx, sh, p["armF"], skin, ROBE, trim)
    _head(ctx, head[0], head[1], 11, skin, E, mouth)
    ctx.restore()


def _horse(ctx, kit, anim, ph):
    dark = shade(COAT, 0.75)
    run = anim in ("run", "attack")
    s = math.sin(TAU * ph)
    bob = (5 if run else 1.5) * abs(s)
    amp = 32 if run else (14 if anim == "walk" else 3)
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))

    def legs(xs, offs, col):
        for x, off in zip(xs, offs):
            a = amp * math.sin(TAU * (ph + off))
            top = (x, -70 - bob); k = _pt(top, a, 36); f = _pt(k, a * 0.6, 34)
            _seg(ctx, top, k, 12, col); _seg(ctx, k, f, 9, col)
            _seg(ctx, f, (f[0] + 4, f[1] + 3), 6, HOOF, outline=False)
    legs((-48, -36), (0.5, 0.0), dark)
    ctx.move_to(-70, -92 - bob); ctx.curve_to(-95, -80, -98, -50 + 6 * s, -92, -40 + 6 * s)
    ctx.set_line_width(7); _c(ctx, (0.1, 0.07, 0.05)); ctx.stroke()
    ctx.save(); ctx.translate(-5, -88 - bob); ctx.scale(1.0, 0.45); ctx.arc(0, 0, 68, 0, TAU); ctx.restore()
    _c(ctx, COAT); ctx.fill_preserve(); ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    _circle(ctx, -20, -120 - bob, 18, mix(COAT, (1, 1, 1), 0.12), outline=False)
    nod = 4 * s if run else 0
    _poly(ctx, [(40, -100 - bob), (62, -142 - bob + nod), (80, -136 - bob + nod), (62, -86 - bob)], COAT)
    _poly(ctx, [(62, -146 - bob + nod), (96, -126 - bob + nod), (94, -114 - bob + nod), (66, -124 - bob + nod)], COAT)
    _seg(ctx, (60, -144 - bob + nod), (36, -102 - bob), 6, (0.1, 0.07, 0.05), outline=False)
    _circle(ctx, 74, -136 - bob + nod, 2, (0, 0, 0), outline=False)
    legs((40, 52), (0.0, 0.5), COAT)
    _poly(ctx, [(-28, -108 - bob), (22, -108 - bob), (18, -94 - bob), (-24, -94 - bob)], ROBE)
    _seg(ctx, (-28, -95 - bob), (22, -95 - bob), 3, trim, outline=False)
    return bob


def _full(ctx, kit, anim, ph, E, mouth):
    if anim in ("die", "dead"):
        _shadow(ctx, 0, 2, 60, 6)
        _figure(ctx, kit, anim, ph, E, mouth)
        return
    _shadow(ctx, -4, 2, 115, 8, 0.3)
    bob = _horse(ctx, kit, anim, ph)
    ctx.save(); ctx.translate(-4, -70 - bob)
    _figure(ctx, kit, "idle", ph, E, mouth, seated=True)
    ctx.restore()


def _bust(ctx, kit, E, expr, mouth, ph):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    cloth = hex2rgb(kit.get("mau_ao", "#795548"))
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    breath = 0.8 * math.sin(TAU * ph)
    ctx.save()
    ctx.translate(0, -abs(breath))
    _shadow(ctx, 0, 96, 110, 9, 0.3)
    _poly(ctx, [(-11, -46), (11, -46), (12, -22), (-12, -22)], shade(skin, 0.85), lw=1.5)
    _poly(ctx, [(-24, -24), (24, -24), (0, 4)], cloth, lw=1.5)
    # tay trái buông: thuôn từ vai, khuỷu, cổ tay, bàn tay
    _arm(ctx, (-70, -22), (-20, 12), skin, shade(ROBE, 0.85), shade(trim, 0.8))
    body = [(-70, -18), (-40, -30), (40, -30), (70, -18), (92, 40), (96, 95), (-96, 95), (-92, 40)]
    _lit(ctx, body, ROBE, lw=2.5)
    _seg(ctx, (-80, 40), (80, 40), 6, trim, outline=False)
    ctx.arc(0, -24, 22, math.pi * 0.1, math.pi * 0.9)
    ctx.set_line_width(4); _c(ctx, trim); ctx.stroke()
    # tay phải: nâng khi quát/giận
    if expr in ("shout", "angry", "determined"):
        _arm(ctx, (66, -22), (-40, -20), skin, shade(ROBE, 0.9), trim)
    else:
        _arm(ctx, (66, -22), (-6, 8), skin, shade(ROBE, 0.9), trim)
    _head(ctx, 0, -62 + breath * 0.5, 28, skin, E, mouth)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân quay mặt phải, gốc chạm đất, 100 đơn vị = 1,8 m.
       view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao ~60 đơn vị.
       expr: neutral | angry | determined | sad | shout | smile | fear
       mouth: X | A | E | I | O | U | F"""
    kit = kit or {}
    E = EXPR.get(expr, EXPR["neutral"])
    ctx.save()
    try:
        if view == "bust":
            _bust(ctx, kit, E, expr, mouth, ph)
        else:
            _full(ctx, kit, anim, ph, E, mouth)
    finally:
        ctx.restore()
