# -*- coding: utf-8 -*-
"""NV049 – Kiều Công Tiễn (nha tướng phản chủ, 931–937). Vẽ cutout bằng cairo.
Đơn vị: 100 = 1,8 m. Gốc toàn thân = điểm chạm đất; bust: gốc giữa ngực.
Nguồn sáng: phía trên bên trái. Mặt phải và phía sau tối hơn."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV049", "ten": "Kiều Công Tiễn", "height": 1.0}
TAU = math.tau
ROBE_DEF = "#4D5656"
SKIN_DEF = "#C68E5A"
HAIR = (0.08, 0.07, 0.06)
BOOT = (0.15, 0.10, 0.07)
STEEL = (0.80, 0.82, 0.84)
COAT = (0.36, 0.23, 0.13)

# expr -> (độ mở mắt, độ nghiêng đuôi mắt: + = đuôi xếch)
EYE = {"neutral": (0.60, 0.0), "angry": (0.40, 1.2), "determined": (0.46, 0.6),
       "sad": (0.50, -0.9), "shout": (0.95, 0.4), "smile": (0.24, 0.5), "fear": (1.15, -0.2)}
# expr -> (dy đuôi mày ngoài, dy đầu mày trong); dương = thấp hơn
BROW = {"neutral": (-0.3, -0.2), "angry": (-1.9, 1.7), "determined": (0.0, 0.7),
        "sad": (0.8, -1.8), "shout": (-1.4, 0.3), "smile": (-0.7, -0.9), "fear": (-2.0, -2.0)}
CORNER = {"smile": 1.0, "sad": -1.0, "angry": -0.4, "determined": -0.1, "fear": 0.0, "shout": 0.0, "neutral": 0.0}
VIS = ("X", "A", "E", "I", "O", "U", "F")


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ln(ctx, pts, w, rgb):
    ctx.set_line_cap(1); ctx.set_line_width(w); _c(ctx, rgb)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.stroke()


def _lit(rgb, side):
    """side > 0: mặt đón nắng (sáng hơn); < 0: mặt khuất (tối)."""
    return mix(rgb, (1, 1, 1), 0.22) if side > 0 else shade(rgb, 0.62)


def _shadow(ctx, rx, ry=8.0, a=0.32):
    ctx.save(); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0, 0, 0, a); ctx.fill()


# ---------------------------------------------------------------- mặt (đơn vị cục bộ, đầu r = 9.5)
def _eye(ctx, x, y, op, sl):
    outer = (x - 2.0, y - sl * 0.6)
    inner = (x + 1.8, y + sl * 0.3)
    h = 0.6 + op * 1.5
    ctx.move_to(*outer)
    ctx.curve_to(x - 0.8, y - h, x + 0.9, y - h, *inner)
    ctx.curve_to(x + 0.8, y + h * 0.7, x - 0.9, y + h * 0.7, *outer)
    ctx.close_path(); _c(ctx, (0.97, 0.95, 0.90)); ctx.fill_preserve()
    ctx.set_line_width(0.45); _c(ctx, OUTLINE); ctx.stroke()
    ctx.save()
    ctx.move_to(*outer)
    ctx.curve_to(x - 0.8, y - h, x + 0.9, y - h, *inner)
    ctx.curve_to(x + 0.8, y + h * 0.7, x - 0.9, y + h * 0.7, *outer)
    ctx.clip()
    r = min(1.35, 0.55 + op * 0.9)
    _circle(ctx, x + 0.5, y - 0.1, r, (0.20, 0.12, 0.07), outline=False)
    _circle(ctx, x + 0.6, y - 0.1, r * 0.5, (0.02, 0.01, 0.01), outline=False)
    ctx.restore()
    _circle(ctx, x + 0.2, y - 0.5, 0.3, (1, 1, 1), outline=False)
    _ln(ctx, [outer, (x - 0.5, y - h * 0.85), (x + 1.0, y - h * 0.85), inner], 0.8, OUTLINE)  # mi trên


def _mouth(ctx, vis, expr, ms):
    mx, my = 4.8, 5.0
    s = CORNER.get(expr, 0.0)
    dark = (0.22, 0.07, 0.06)
    ctx.save(); ctx.translate(mx, my); ctx.scale(ms, ms); ctx.translate(-mx, -my)
    if vis == "X":                       # ngậm: m, b, p
        _ln(ctx, [(mx - 2.6, my - s * 1.1), (mx - 0.2, my + 0.4), (mx + 2.4, my - s * 1.1)], 1.0, OUTLINE)
    elif vis in ("A", "E"):              # há miệng: a/ă/â và e/ê
        rx, ry = (2.0, 2.8) if vis == "A" else (2.8, 1.5)
        if expr == "shout":
            rx, ry = rx * 1.15, ry * 1.2
        ctx.save(); ctx.translate(mx, my - s * 0.3); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _c(ctx, dark); ctx.fill_preserve(); ctx.set_line_width(0.6); _c(ctx, OUTLINE); ctx.stroke()
        _poly(ctx, [(mx - rx * 0.6, my - s * 0.3 - ry * 0.75), (mx + rx * 0.6, my - s * 0.3 - ry * 0.75),
                    (mx + rx * 0.5, my - s * 0.3 - ry * 0.3), (mx - rx * 0.5, my - s * 0.3 - ry * 0.3)],
              (0.95, 0.93, 0.88), outline=False)   # răng trên
        if vis == "A":
            ctx.save(); ctx.translate(mx, my + ry * 0.55); ctx.scale(rx * 0.6, ry * 0.3); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
            _c(ctx, (0.75, 0.30, 0.30)); ctx.fill()    # lưỡi
    elif vis == "I":                     # môi kéo ngang: i/y
        _ln(ctx, [(mx - 3.2, my - s * 0.8), (mx + 3.0, my - s * 0.8)], 1.1, OUTLINE)
        ctx.save(); ctx.translate(mx, my); ctx.scale(2.6, 0.75); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _c(ctx, (0.95, 0.93, 0.88)); ctx.fill()
        _ln(ctx, [(mx - 2.6, my), (mx + 2.6, my)], 0.4, dark)
    elif vis == "O":                     # tròn: o/ô/ơ
        ctx.arc(mx - 0.2, my, 1.9, 0, TAU); _c(ctx, dark); ctx.fill_preserve()
        ctx.set_line_width(0.7); _c(ctx, OUTLINE); ctx.stroke()
    elif vis == "U":                     # chu môi nhỏ: u/ư
        ctx.arc(mx, my, 2.1, 0, TAU); _c(ctx, (0.62, 0.32, 0.27)); ctx.fill_preserve()
        ctx.set_line_width(0.5); _c(ctx, OUTLINE); ctx.stroke()
        ctx.arc(mx, my, 0.95, 0, TAU); _c(ctx, dark); ctx.fill()
    elif vis == "F":                     # răng trên chạm môi dưới: ph/v
        _poly(ctx, [(mx - 2.4, my - 1.1), (mx + 2.2, my - 1.1), (mx + 2.2, my + 0.4), (mx - 2.4, my + 0.4)],
              (0.97, 0.95, 0.90), lw=0.5)
        _ln(ctx, [(mx - 2.4, my + 1.1), (mx + 2.2, my + 1.1 - s * 0.3)], 1.3, (0.62, 0.32, 0.27))
    ctx.restore()


def _face(ctx, kit, expr, vis, ms=1.0):
    skin = hex2rgb(kit.get("mau_da", SKIN_DEF))
    metal = mix(hex2rgb(kit.get("mau_giap", "#5D4037")), (0.85, 0.65, 0.30), 0.4)
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    # đầu
    ctx.arc(0, 0, 9.5, 0, TAU); _c(ctx, skin); ctx.fill_preserve()
    ctx.set_line_width(1.2); _c(ctx, OUTLINE); ctx.stroke()
    ctx.save(); ctx.arc(0, 0, 9.5, 0, TAU); ctx.clip()
    ctx.rectangle(4.5, -10, 10, 20); _c(ctx, shade(skin, 0.55), 0.40); ctx.fill()   # bóng khuất bên phải
    ctx.restore()
    _circle(ctx, -6.4, -6.2, 3.0, HAIR, outline=False)                 # búi tóc sau gáy
    _circle(ctx, -3.6, 0.8, 1.8, _lit(skin, -1), lw=0.8)               # tai
    # mắt, mày
    op, sl = EYE.get(expr, EYE["neutral"])
    for ex in (1.4, 5.6):
        _eye(ctx, ex, -1.2, op, sl)
    bo, bi = BROW.get(expr, BROW["neutral"])
    for bx in (1.4, 5.6):
        _ln(ctx, [(bx - 2.2, -4.2 + bo), (bx + 0.2, -4.2 + (bo + bi) / 2 - 0.2), (bx + 2.0, -4.2 + bi)], 1.8, HAIR)
    if expr in ("angry", "determined"):
        _ln(ctx, [(3.5, -5.6), (3.7, -3.6)], 0.5, _lit(skin, -1))      # nếp cau mày
    # mũi, nếp má, râu
    _ln(ctx, [(7.6, -0.8), (8.4, 1.8), (6.8, 2.4)], 0.9, _lit(skin, -1))
    _ln(ctx, [(2.0, 3.4), (7.0, 3.2)], 0.5, _lit(skin, -1))   # nếp má
    _ln(ctx, [(2.4, 3.9), (5.0, 3.6), (8.0, 3.7)], 1.2, HAIR)  # ria mép
    _poly(ctx, [(2.6, 6.8), (7.2, 6.8), (5.4, 12.2), (3.6, 10.6)], HAIR, outline=False)  # râu dê gắn cằm
    _mouth(ctx, vis, expr, ms)
    # nón đồng (kit K10)
    _poly(ctx, [(-12.5, -6.5), (12.5, -6.5), (0.0, -23.0)], metal)
    _poly(ctx, [(-12.5, -6.5), (-0.5, -7.2), (0.0, -23.0)], _lit(metal, 1), outline=False)
    _poly(ctx, [(0.0, -23.0), (12.5, -6.5), (2.0, -7.0)], shade(metal, 0.6), outline=False)
    _ln(ctx, [(-12.5, -6.5), (12.5, -6.5)], 1.3, trim)
    _circle(ctx, 0.0, -23.0, 1.4, trim, lw=0.6)


# ---------------------------------------------------------------- thân người
def _arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 14)
    _seg(ctx, sh, e, 7, col)
    _seg(ctx, e, h, 6, col)
    _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
    return h, a[0] + a[1]


def _sword(ctx, hand, ang, kit):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    tip = (hand[0] + d[0] * 44, hand[1] + d[1] * 44)
    _seg(ctx, (hand[0] - d[0] * 4, hand[1] - d[1] * 4), tip, 2.8, STEEL)
    n = (-d[1], d[0])
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    _seg(ctx, (hand[0] + n[0] * 5, hand[1] + n[1] * 5), (hand[0] - n[0] * 5, hand[1] - n[1] * 5), 2.2, trim)
    _seg(ctx, hand, (hand[0] - d[0] * 6, hand[1] - d[1] * 6), 3.2, (0.30, 0.18, 0.10), outline=False)


def _leg(ctx, hip, sit, lg, col):
    if sit:
        k = (hip[0] + 20, hip[1] + 4); f = (hip[0] + 24, hip[1] + 26)
    else:
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
    _seg(ctx, hip, k, 9, col)
    _seg(ctx, k, f, 8, col)
    _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)], BOOT, lw=1)


def _body(ctx, kit, hip, sit, p, expr, vis, wpn):
    robe = hex2rgb(kit.get("_robe", ROBE_DEF))
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    belt = hex2rgb(kit.get("mau_giap", "#5D4037"))
    skin = hex2rgb(kit.get("mau_da", SKIN_DEF))
    pants = shade(robe, 0.65)
    lean = p["lean"]
    ln = math.radians(lean)
    n = (math.cos(ln), math.sin(ln))
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    hB, aB = _arm(ctx, sh, p["armB"], shade(robe, 0.8), skin)
    if wpn:
        _sword(ctx, hB, aB, kit)
    _leg(ctx, hip, sit, p["legB"], shade(pants, 0.8))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, robe)
    _poly(ctx, [(hip[0] + 4 * n[0], hip[1] + 4 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
                (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] + 2 * n[0], sh[1] + 2 * n[1])],
          shade(robe, 0.7), outline=False)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    _ln(ctx, [(sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (mid[0] + 2 * n[0], mid[1] + 2 * n[1]),
              (sh[0] + 1 * n[0], sh[1] + 1 * n[1])], 1.8, trim)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] - 15, hip[1] + 16)], _lit(robe, 1), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3.5, belt, outline=False)
    _leg(ctx, hip, sit, p["legF"], pants)
    ctx.save(); ctx.translate(head[0], head[1]); _face(ctx, kit, expr, vis, 1.15); ctx.restore()
    _arm(ctx, sh, p["armF"], robe, skin)


# ---------------------------------------------------------------- ngựa
def _horse(ctx, kit, anim, ph):
    coat = COAT
    dark = shade(coat, 0.66)
    run = anim in ("run", "attack")
    s = math.sin(TAU * ph)
    bob = (6 if run else 2) * abs(s)
    amp = 34 if run else 18
    for x, off, col in ((-50, 0.5, dark), (-30, 0.0, dark), (36, 0.0, coat), (52, 0.5, coat)):
        a = amp * math.sin(TAU * (ph + off))
        top = (x, -72 - bob); k = _pt(top, a, 34); f = _pt(k, a - (30 if a > 0 else 5), 32)
        _seg(ctx, top, k, 11, col); _seg(ctx, k, f, 8, col)
        _seg(ctx, (f[0] - 3, f[1] + 1), (f[0] + 8, f[1] + 1), 5, (0.10, 0.07, 0.05), outline=False)
    ctx.move_to(-68, -108 - bob); ctx.curve_to(-96, -96, -100, -60 + 6 * s, -90, -46 + 6 * s)
    ctx.set_line_width(8); _c(ctx, (0.10, 0.07, 0.05)); ctx.stroke()
    ctx.save(); ctx.translate(-5, -100 - bob); ctx.scale(1.0, 0.46); ctx.arc(0, 0, 68, 0, TAU); ctx.restore()
    _c(ctx, coat); ctx.fill_preserve(); ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    ctx.save(); ctx.translate(-8, -92 - bob); ctx.scale(1.0, 0.24); ctx.arc(0, 0, 60, 0, TAU); ctx.restore()
    _c(ctx, dark, 0.5); ctx.fill()
    ctx.save(); ctx.translate(-22, -120 - bob); ctx.scale(1.0, 0.16); ctx.arc(0, 0, 28, 0, TAU); ctx.restore()
    _c(ctx, mix(coat, (1, 1, 1), 0.35), 0.55); ctx.fill()
    nod = 4 * s if run else 0
    _poly(ctx, [(34, -108 - bob), (58, -150 - bob + nod), (78, -146 - bob + nod), (66, -100 - bob)], coat)
    _poly(ctx, [(62, -152 - bob + nod), (98, -130 - bob + nod), (92, -118 - bob + nod), (66, -128 - bob + nod)], coat)
    _seg(ctx, (38, -110 - bob), (60, -150 - bob + nod), 6, dark, outline=False)
    _circle(ctx, 80, -137 - bob + nod, 1.8, (0, 0, 0), outline=False)
    _poly(ctx, [(-30, -124 - bob), (24, -124 - bob), (20, -104 - bob), (-26, -104 - bob)],
          hex2rgb(kit.get("mau_co", "#0D47A1")))
    _seg(ctx, (-30, -105 - bob), (20, -105 - bob), 3, hex2rgb(kit.get("mau_vien", "#FFCA28")), outline=False)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, vis):
    attack = "slash" if anim == "attack" else "idle"
    p = pose(anim if anim in ("idle", "walk", "run", "attack", "die", "dead") else "idle", ph, attack)
    if anim in ("die", "dead"):
        _shadow(ctx, 40, 6, 0.28)
        ctx.save(); ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
        _body(ctx, kit, (0, -50), False, p, expr, vis, False)
        ctx.restore()
        return
    _shadow(ctx, 92, 9, 0.34)
    _horse(ctx, kit, anim, ph)
    bob = p["bob"]
    ctx.save()
    ctx.translate(-6, -2)
    _body(ctx, kit, (0, -134 - bob), True, p, expr, vis, True)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh nửa người
def _bust(ctx, kit, expr, vis):
    robe = hex2rgb(kit.get("_robe", ROBE_DEF))
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    skin = hex2rgb(kit.get("mau_da", SKIN_DEF))
    belt = hex2rgb(kit.get("mau_giap", "#5D4037"))
    _poly(ctx, [(-22, -22), (22, -22), (26, 8), (26, 60), (-26, 60), (-26, 8)], skin, lw=1.5)
    _poly(ctx, [(-22, -20), (22, -20), (22, -10), (-22, -10)], shade(skin, 0.7), outline=False)
    _poly(ctx, [(-60, 60), (-58, 12), (-30, -4), (0, -8), (30, -4), (58, 12), (60, 60)], robe)
    _poly(ctx, [(0, -8), (30, -4), (58, 12), (60, 60), (20, 60), (14, 14)], shade(robe, 0.68), outline=False)
    _poly(ctx, [(-30, -4), (0, -8), (-2, 24), (-14, 60), (-44, 60), (-40, 22)], _lit(robe, 1), outline=False)
    _ln(ctx, [(-22, -4), (0, 24), (22, -4)], 2.4, trim)
    _seg(ctx, (-60, 40), (60, 40), 7, belt, outline=False)
    ctx.save(); ctx.translate(0, -45); ctx.scale(30 / 9.5, 30 / 9.5)
    _face(ctx, kit, expr, vis, 1.2)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    kit = dict(kit or {})
    kit.setdefault("_robe", ROBE_DEF)
    if expr not in EYE:
        expr = "neutral"
    vis = mouth if mouth in VIS else "X"
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, vis)
    else:
        _full(ctx, kit, anim, ph, expr, vis)
    ctx.restore()
