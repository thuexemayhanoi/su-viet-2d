# -*- coding: utf-8 -*-
"""NV046 – Khúc Thừa Mỹ (905–930), Tiết độ sứ trẻ, kiêu ngạo, cưỡi ngựa, cầm kiếm.
Kiểu cắt giấy 2D: nét viền nâu sẫm, mảng màu phẳng, một nguồn sáng trên-trái."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV046", "ten": "Khúc Thừa Mỹ", "height": 1.0}
TAU = math.tau
SHADOW_RGB = (0.0, 0.0, 0.0)
IRON = (0.80, 0.82, 0.85)
BRONZE = (0.62, 0.46, 0.22)
PURPLE = hex2rgb("#884EA0")
HORSE_COAT = (0.30, 0.20, 0.13)
BROW = (0.14, 0.10, 0.08)
LIP = (0.55, 0.22, 0.20)
LIGHT = (-0.6, -0.8)                  # hướng nguồn sáng chung (trên-trái)
SHADE_K = 0.68                        # độ tối mảng khuất sáng


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _cel(ctx, x, y, r, rgb, lw=2.0):
    """Hình tròn cắt giấy: nửa tối phía ngược nguồn sáng, vùng sáng lệch về LIGHT."""
    _c(ctx, shade(rgb, SHADE_K)); ctx.arc(x, y, r, 0, TAU); ctx.fill()
    _c(ctx, rgb); ctx.arc(x + LIGHT[0] * 0.14 * r, y + LIGHT[1] * 0.14 * r, r * 0.86, 0, TAU); ctx.fill()
    ctx.arc(x, y, r, 0, TAU); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _cel_ell(ctx, x, y, rx, ry, rgb, lw=2.0):
    _c(ctx, shade(rgb, SHADE_K))
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore(); ctx.fill()
    _c(ctx, rgb)
    ctx.save(); ctx.translate(x + LIGHT[0] * 0.1 * rx, y + LIGHT[1] * 0.12 * ry)
    ctx.scale(0.88 * rx, 0.88 * ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore(); ctx.fill()
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _ground_shadow(ctx, x, rx):
    ctx.save(); ctx.translate(x, 0); ctx.scale(rx, 4); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, SHADOW_RGB, 0.28); ctx.fill()


def _palette(kit):
    kit = kit or {}
    cloth = hex2rgb(kit.get("mau_ao", "#1565C0"))
    return {
        "cloth": cloth,
        "armor": hex2rgb(kit.get("mau_giap", "#5D4037")),
        "trim": hex2rgb(kit.get("mau_vien", "#FFCA28")),
        "skin": hex2rgb(kit.get("mau_da", "#C68E5A")),
        "flag": hex2rgb(kit.get("mau_co", "#0D47A1")),
        "metal": mix(hex2rgb("#8C6A3A"), (0.85, 0.65, 0.25), 0.45),
        "pants": shade(cloth, 0.6),
    }


# o: độ mở mắt, bt: đầu lông mày trong (dương = hạ), lift: nâng lông mày,
# c: khóe miệng (dương = cười), lid: nghiêng mí mắt
EXPR = {
    "neutral":    dict(o=0.85, bt=0.4, lift=0.0, c=0.0, lid=0.0),
    "angry":      dict(o=0.55, bt=1.8, lift=0.0, c=-0.8, lid=1.1),
    "determined": dict(o=0.75, bt=0.8, lift=-0.4, c=-0.3, lid=0.4),
    "sad":        dict(o=0.85, bt=-1.2, lift=0.4, c=-1.3, lid=-0.7),
    "shout":      dict(o=1.2, bt=-0.4, lift=-1.4, c=0.0, lid=-0.2),
    "smile":      dict(o=0.3, bt=-0.2, lift=-0.2, c=1.4, lid=0.0),
    "fear":       dict(o=1.5, bt=-1.3, lift=-1.2, c=0.0, lid=-0.5),
}

# khẩu hình tiếng Việt: (rộng, mở) theo đơn vị u
VISEME = {"X": (3.0, 0.0), "A": (3.6, 4.4), "E": (4.0, 2.4), "I": (4.6, 1.0),
          "O": (2.2, 3.2), "U": (1.8, 1.8), "F": (3.4, 1.4)}


def _eye(ctx, x, y, w, u, e):
    o = e["o"]
    if o < 0.4:                                   # mắt nheo
        _seg(ctx, (x - w * u, y), (x + w * u, y - 0.3 * u), 0.8 * u, OUTLINE, outline=False)
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(w * u, o * 0.8 * u); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, (0.97, 0.95, 0.92)); ctx.fill_preserve()
    ctx.set_line_width(0.35 * u); _c(ctx, OUTLINE); ctx.stroke()
    _circle(ctx, x + 0.4 * w * u, y + 0.1 * u, 0.7 * u, (0.06, 0.04, 0.03), outline=False)   # đồng tử
    _circle(ctx, x + 0.4 * w * u - 0.25 * u, y - 0.15 * u, 0.22 * u, (1, 1, 1), outline=False)  # phản quang
    t = e["lid"] * u
    _seg(ctx, (x - w * u * 1.1, y - o * 0.7 * u - t), (x + w * u * 1.1, y - o * 0.7 * u + t), 0.8 * u, OUTLINE, outline=False)


def _brow(ctx, x0, x1, y, tilt, u, width):
    _seg(ctx, (x0, y - tilt * 0.6 * u), (x1, y + tilt * u), width * u, BROW, outline=False)


def _mouth(ctx, mx, my, u, shape, expr):
    w, h = VISEME.get(shape, VISEME["X"])
    e = EXPR.get(expr, EXPR["neutral"])
    c = e["c"]
    if expr == "shout":
        h = max(h, 4.0); w = max(w, 3.2)
    if expr == "fear":
        h = max(h, 3.0); w = max(w, 3.4)
    L = (mx - w * u / 2, my - c * 0.3 * u)
    R = (mx + w * u / 2, my - c * 0.3 * u)
    if h < 0.6:                                   # môi khép hoặc miệng cười/bẹt
        ctx.move_to(*L); ctx.curve_to(mx - w * u * 0.2, my + c * 0.9 * u, mx + w * u * 0.2, my + c * 0.9 * u, *R)
        ctx.set_line_width(1.0 * u); _c(ctx, LIP); ctx.stroke()
        return
    top = my - h * u / 2
    bot = my + h * u / 2
    ctx.move_to(*L)
    ctx.curve_to(L[0] + w * u * 0.3, top, R[0] - w * u * 0.3, top, *R)
    ctx.curve_to(R[0] - w * u * 0.3, bot, L[0] + w * u * 0.3, bot, *L)
    ctx.close_path()
    _c(ctx, (0.30, 0.08, 0.08)); ctx.fill_preserve()
    ctx.set_line_width(0.5 * u); _c(ctx, OUTLINE); ctx.stroke()
    if shape == "F":                              # răng trên chạm môi dưới
        _poly(ctx, [(L[0] + 0.6 * u, top + 0.2 * u), (R[0] - 0.6 * u, top + 0.2 * u),
                    (R[0] - 0.6 * u, top + 1.1 * u), (L[0] + 0.6 * u, top + 1.1 * u)], (0.96, 0.95, 0.9), outline=False)
    if shape == "U":                              # môi chu ra
        _seg(ctx, (mx - w * u * 0.2, my), (mx + w * u * 0.8, my), 1.0 * u, LIP, outline=False)


def _head(ctx, cx, cy, u, C, expr, mouth):
    """Đầu 3/4 hướng phải. u = 1 ở toàn thân; r = 10u."""
    e = EXPR.get(expr, EXPR["neutral"])
    skin = C["skin"]
    _cel(ctx, cx, cy, 10 * u, skin, lw=max(1.4, 1.6 * u))
    _cel_ell(ctx, cx - 1.4 * u, cy + 0.6 * u, 1.6 * u, 2.2 * u, shade(skin, 0.9), lw=1.0)   # tai
    _eye(ctx, cx + 0.6 * u, cy - 1.2 * u, 1.9, u, e)
    _eye(ctx, cx + 4.2 * u, cy - 1.2 * u, 2.3, u, e)
    by = cy - 3.4 * u + e["lift"] * u
    _brow(ctx, cx + 2.0 * u, cx + 6.2 * u, by, e["bt"], u, 0.9)
    _brow(ctx, cx - 1.2 * u, cx + 1.4 * u, by, e["bt"] * 0.6, u, 0.7)
    _seg(ctx, (cx + 6.3 * u, cy - 0.8 * u), (cx + 7.6 * u, cy + 1.4 * u), 0.9 * u, shade(skin, 0.7), outline=False)
    _seg(ctx, (cx + 7.6 * u, cy + 1.4 * u), (cx + 6.1 * u, cy + 1.9 * u), 0.7 * u, shade(skin, 0.6), outline=False)
    _seg(ctx, (cx + 5.0 * u, cy + 2.7 * u), (cx + 7.2 * u, cy + 2.6 * u), 0.6 * u, BROW, outline=False)
    _mouth(ctx, cx + 4.6 * u, cy + 4.6 * u, u, mouth, expr)


def _helmet(ctx, hx, hy, u, C):
    """Nón đồng hình nón, vành vàng; bóng nón đổ xuống trán."""
    metal = C["metal"]
    _poly(ctx, [(hx - 10.5 * u, hy - 6 * u), (hx + 10.5 * u, hy - 6 * u), (hx + 1 * u, hy - 23 * u)], metal, lw=1.6)
    _poly(ctx, [(hx + 1 * u, hy - 23 * u), (hx + 10.5 * u, hy - 6 * u), (hx + 3 * u, hy - 6 * u)],
          shade(metal, SHADE_K), outline=False)
    _seg(ctx, (hx - 10 * u, hy - 6 * u), (hx + 10 * u, hy - 6 * u), 2.0 * u, C["trim"], outline=False)
    _poly(ctx, [(hx - 9 * u, hy - 6 * u), (hx + 9 * u, hy - 6 * u), (hx + 9 * u, hy - 3.5 * u), (hx - 9 * u, hy - 3.5 * u)],
          (0.18, 0.12, 0.08), outline=False)       # bóng nón đổ lên trán
    _seg(ctx, (hx - 7 * u, hy - 4 * u), (hx - 6 * u, hy + 4 * u), 0.8 * u, (0.12, 0.08, 0.05), outline=False)


def _sword(ctx, hand, ang, u=1.0):
    d = (math.sin(math.radians(ang)), math.cos(math.radians(ang)))
    tip = (hand[0] + d[0] * 46 * u, hand[1] + d[1] * 46 * u)
    _seg(ctx, hand, tip, 3.2 * u, IRON)
    _seg(ctx, (hand[0] + d[0] * 6, hand[1] + d[1] * 6), (tip[0] - d[0] * 2, tip[1] - d[1] * 2), 0.7 * u,
         (0.95, 0.96, 0.98), outline=False)
    n = (-d[1], d[0])
    _seg(ctx, (hand[0] - n[0] * 5 * u, hand[1] - n[1] * 5 * u), (hand[0] + n[0] * 5 * u, hand[1] + n[1] * 5 * u),
         2.4 * u, BRONZE)
    _seg(ctx, hand, (hand[0] - d[0] * 6 * u, hand[1] - d[1] * 6 * u), 2.6 * u, (0.12, 0.08, 0.05))


def _arm_angles(anim, ph):
    """(góc cánh tay trên, góc khuỷu), đo từ phương thẳng xuống."""
    s = math.sin(TAU * ph)
    if anim in ("walk", "run"):
        return 25 + 12 * s, 40
    if anim == "attack":
        if ph < 0.35:
            k = ph / 0.35
            return 40 + 120 * k, 30
        if ph < 0.6:
            k = (ph - 0.35) / 0.25
            return 160 - 130 * k, 30 - 25 * k
        return 30, 10
    if anim == "die":
        return 120, 20
    if anim == "dead":
        return 150, 10
    return 22, 30 + 4 * s


def _horse(ctx, C, anim, ph):
    run = anim in ("run", "attack")
    amp = 26 if run else (12 if anim == "walk" else 0)
    s = math.sin(TAU * ph)
    bob = (4 if run else 1.5) * abs(s)
    coat = HORSE_COAT
    dark = shade(coat, 0.7)

    def hleg(x, off, col):
        a = math.radians(amp * math.sin(TAU * (ph + off)))
        top = (x, -80 - bob)
        knee = (top[0] + 40 * math.sin(a), top[1] + 40 * math.cos(a))
        foot = (knee[0] + 40 * math.sin(-a * 0.5), knee[1] + 40 * math.cos(-a * 0.5))
        _seg(ctx, top, knee, 11, col)
        _seg(ctx, knee, foot, 9, col)
        _circle(ctx, foot[0], min(-1, foot[1]), 4, (0.10, 0.07, 0.05), outline=False)

    for x, off in ((-44, 0.5), (34, 0.0)):
        hleg(x, off, dark)
    ctx.move_to(-58, -100 - bob); ctx.curve_to(-84, -98, -88, -72 + 4 * s, -80, -54 + 4 * s)
    ctx.set_line_width(7); _c(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(4.5); _c(ctx, (0.12, 0.08, 0.06)); ctx.stroke()
    _cel_ell(ctx, 0, -92 - bob, 62, 22, coat)
    nod = 3 * s if run else 0
    # cổ nối vào thân (chồng mép đỉnh thân để không rời)
    _poly(ctx, [(30, -100 - bob), (58, -132 - bob + nod), (76, -126 - bob + nod), (56, -88 - bob)], coat)
    _seg(ctx, (40, -106 - bob), (60, -134 - bob + nod), 5, (0.10, 0.07, 0.05), outline=False)
    _poly(ctx, [(62, -140 - bob + nod), (88, -126 - bob + nod), (94, -115 - bob + nod),
                (78, -108 - bob + nod), (60, -118 - bob + nod)], coat)
    _circle(ctx, 76, -127 - bob + nod, 1.8, (0.02, 0.01, 0.01), outline=False)
    for x, off in ((-30, 0.0), (42, 0.5)):
        hleg(x, off, coat)
    _poly(ctx, [(-30, -114 - bob), (20, -114 - bob), (16, -98 - bob), (-26, -98 - bob)], C["flag"])
    _seg(ctx, (-30, -115 - bob), (20, -115 - bob), 2.5, C["trim"], outline=False)


def _rider(ctx, C, anim, ph, expr, mouth):
    cloth, armor, pants = C["cloth"], C["armor"], C["pants"]
    hip = (0.0, -118.0)
    lean = 4.0 if anim != "die" else -6.0
    sh = (hip[0] + 4 + lean * 0.2, hip[1] - 30)
    hx, hy = sh[0] + 2, sh[1] - 13
    _seg(ctx, hip, (-10, -98), 9, shade(pants, 0.85)); _seg(ctx, (-10, -98), (-8, -80), 8, shade(pants, 0.85))
    _poly(ctx, [(-12, -81), (-2, -81), (-2, -76), (-12, -76)], (0.12, 0.08, 0.06), outline=False)
    ea = _pt(sh, 62, 15); ha = _pt(ea, 40, 14)
    _seg(ctx, sh, ea, 7, shade(cloth, 0.75)); _seg(ctx, ea, ha, 6, shade(cloth, 0.75))
    _circle(ctx, ha[0], ha[1], 3, C["skin"], outline=False)
    _poly(ctx, [(hip[0] - 11, hip[1] + 4), (hip[0] + 11, hip[1] + 4), (sh[0] + 9, sh[1]), (sh[0] - 9, sh[1])], cloth)
    _poly(ctx, [(hip[0] + 1, hip[1] + 4), (hip[0] + 11, hip[1] + 4), (sh[0] + 9, sh[1]), (sh[0] + 1, sh[1])],
          shade(cloth, SHADE_K), outline=False)
    _poly(ctx, [(sh[0] - 8, sh[1] + 2), (sh[0] + 8, sh[1] + 2), (hip[0] + 9, hip[1] - 4), (hip[0] - 9, hip[1] - 4)],
          armor, lw=1.4)
    _seg(ctx, (hip[0] - 10, hip[1] - 2), (hip[0] + 10, hip[1] - 2), 3.4, PURPLE)
    _seg(ctx, (hip[0] + 8, hip[1] - 2), (hip[0] + 12, hip[1] + 14), 2.2, PURPLE)
    _seg(ctx, hip, (16, -100), 10, pants); _seg(ctx, (16, -100), (13, -80), 9, pants)
    _poly(ctx, [(10, -81), (21, -81), (21, -76), (10, -76)], (0.12, 0.08, 0.06), outline=False)
    _head(ctx, hx, hy, 1.0, C, expr, mouth)
    _helmet(ctx, hx, hy, 1.0, C)
    ua, fa = _arm_angles(anim, ph)
    e1 = _pt(sh, ua, 15); h1 = _pt(e1, ua + fa, 14)
    _seg(ctx, sh, e1, 7, cloth); _seg(ctx, e1, h1, 6, cloth)
    _circle(ctx, h1[0], h1[1], 3.2, C["skin"], lw=1)
    if anim != "dead":
        _sword(ctx, h1, ua + fa)


def _draw_full(ctx, C, anim, ph, expr, mouth):
    fall = 1.0 if anim == "dead" else (min(1.0, ph * 1.3) if anim == "die" else 0.0)
    _ground_shadow(ctx, -6, 90 - 30 * fall)
    ctx.save()
    if fall > 0:
        ctx.rotate(math.radians(-90 * fall))
    ha = "run" if anim == "run" else ("walk" if anim == "walk" else ("attack" if anim == "attack" else "idle"))
    _horse(ctx, C, ha if fall == 0 else "idle", ph)
    _rider(ctx, C, anim if anim in ("idle", "walk", "run", "attack", "die", "dead") else "idle", ph, expr, mouth)
    ctx.restore()


def _draw_bust(ctx, C, expr, mouth):
    """Gốc giữa ngực; scale 3 để đầu cao ~60 đơn vị. Vai dốc, cổ có bóng cằm."""
    ctx.save(); ctx.scale(3.0, 3.0)
    cloth, armor, skin = C["cloth"], C["armor"], C["skin"]
    # thân & vai dốc
    _poly(ctx, [(-6, -15), (6, -15), (20, -12), (27, -4), (27, 36), (-27, 36), (-27, -4), (-20, -12)], cloth, lw=1.6)
    _poly(ctx, [(3, -12), (20, -12), (27, -4), (27, 36), (3, 36)], shade(cloth, SHADE_K), outline=False)
    # giáp vest với các dải ngang cong theo ngực
    _poly(ctx, [(-20, -9), (20, -9), (18, 22), (-18, 22)], armor, lw=1.3)
    for i in range(1, 4):
        y = -9 + i * 7.7
        _seg(ctx, (-19, y), (19, y + 0.6), 0.8, shade(armor, 0.7), outline=False)
    _poly(ctx, [(9, -9), (20, -9), (18, 22), (9, 22)], shade(armor, SHADE_K), outline=False)
    _seg(ctx, (-16, -6), (16, 34), 3.2, PURPLE)  # đai tím chéo
    # cổ và bóng cằm
    _poly(ctx, [(-5, -17), (5, -17), (5, -10), (-5, -10)], shade(skin, 0.85), outline=False)
    _head(ctx, 0, -24, 1.0, C, expr, mouth)
    _poly(ctx, [(-6, -18), (8, -18), (8, -14), (-6, -14)], shade(skin, SHADE_K), outline=False)  # bóng cằm
    _helmet(ctx, 0, -24, 1.0, C)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao ~60 đơn vị.
    anim: idle | walk | run | attack | die | dead ; expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F."""
    C = _palette(kit)
    ph = ph % 1.0 if anim not in ("die", "dead") else min(max(ph, 0.0), 1.0)
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in VISEME:
        mouth = "X"
    ctx.save()
    if view == "bust":
        _draw_bust(ctx, C, expr, mouth)
    else:
        _draw_full(ctx, C, anim, ph, expr, mouth)
    ctx.restore()
