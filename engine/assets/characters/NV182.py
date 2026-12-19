# -*- coding: utf-8 -*-
"""NV182 - Thượng Duy Thăng, Tổng binh quân Thanh, Tết Kỷ Dậu 1789.
Cưỡi ngựa ô, giáp lam, mũ Thanh có tua vàng, kiếm trên tay phải (phía xa).
Kiểu cắt giấy 2D: viền nâu sẫm, mảng màu phẳng, nguồn sáng từ trên-trái.
view="full": gốc = điểm chạm đất; view="bust": gốc = giữa ngực, đầu cao ~57 đơn vị."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV182", "ten": "Thượng Duy Thăng", "height": 1.0}

TAU = math.tau
CHAR_COL = hex2rgb("#2C3E50")
IRON = (0.80, 0.80, 0.83)
HAIR = (0.08, 0.06, 0.05)
TASSEL_RED = (0.78, 0.12, 0.10)
LIGHT = (1.0, 0.96, 0.85)   # ánh sáng trên-trái
LW = [1.2]
FULL_K = 1.35
GOLD = [(1.0, 0.92, 0.23)]

EXPR = {
    "neutral":    dict(by=-3.8, bt=0.0, ey=1.0, c=0.0, of=1.0),
    "angry":      dict(by=-3.4, bt=1.6, ey=0.6, c=-0.6, of=1.0),
    "determined": dict(by=-3.3, bt=0.5, ey=0.8, c=-0.3, of=1.0),
    "sad":        dict(by=-3.6, bt=-1.4, ey=1.0, c=-1.1, of=1.0),
    "shout":      dict(by=-5.0, bt=0.0, ey=1.4, c=0.4, of=1.4),
    "smile":      dict(by=-4.0, bt=0.0, ey=0.5, c=1.2, of=1.0, smile=True),
    "fear":       dict(by=-5.4, bt=-0.6, ey=1.5, c=-0.5, of=0.8),
}
# viseme: (rộng, cao) của lỗ miệng; tăng để đọc được ở cỡ nhỏ
VISEME = {
    "X": (3.0, 0.0), "A": (4.0, 5.0), "E": (4.4, 2.8), "I": (4.8, 1.1),
    "O": (3.0, 4.2), "U": (2.2, 2.2), "F": (4.0, 1.4), "M": (2.8, 0.0),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, outline=True):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(LW[0]); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _stroke(ctx, pts, w, rgb, close=False):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    if close:
        ctx.close_path()
    ctx.set_line_cap(1); ctx.set_line_width(w); _c(ctx, rgb); ctx.stroke()


def _shadow(ctx, rx, sc=1.0):
    """bóng đổ dưới chân ngựa: trải rộng dọc vó, lệch phải theo nguồn sáng trên-trái."""
    ctx.save(); ctx.translate(6 * sc, 1); ctx.scale(rx * 1.15, 9 * sc); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, (0.05, 0.04, 0.03), 0.18); ctx.fill()
    ctx.save(); ctx.translate(4 * sc, 0.5); ctx.scale(rx * 0.8, 5 * sc); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, (0.05, 0.04, 0.03), 0.35); ctx.fill()


def _pose(anim, ph):
    s = math.sin(TAU * ph)
    p = dict(lean=0.0, bob=0.0, armN=(60, 25), armS=(100, 70), rot=0.0)
    if anim == "idle":
        p["bob"] = 1.0 * s
        p["armS"] = (100, 70 + 4 * s)
    elif anim in ("walk", "run"):
        k = 1.6 if anim == "run" else 1.0
        p["bob"] = 2.0 * abs(s) * k
        p["lean"] = 6 if anim == "run" else 3
        p["armN"] = (62 + 6 * s, 25)
        p["armS"] = (100 + 12 * s * k, 70)
    elif anim == "attack":
        if ph < 0.4:
            A = 170 + 30 * (ph / 0.4)
        elif ph < 0.7:
            A = 200 - 180 * ((ph - 0.4) / 0.3)
        else:
            A = 20
        p["armS"] = (A * 0.55, A * 0.45)
        p["armN"] = (60 + 10 * s, 25)
        p["lean"] = 8 + (8 if 0.4 < ph < 0.7 else 0)
        p["bob"] = 2.0 * abs(s)
    elif anim == "die":
        p["rot"] = -95 * min(1.0, ph * 1.3)
        p["armN"] = (70, 30); p["armS"] = (90, 50)
    elif anim == "dead":
        p["rot"] = -95
        p["armN"] = (120, 30); p["armS"] = (90, 50)
    return p


def _arm(ctx, sh, a1, a2, col, skin):
    e = _pt(sh, a1, 16)
    h = _pt(e, a1 + a2, 15)
    _seg(ctx, sh, e, 7.5, col)
    _seg(ctx, e, h, 6.5, col)
    _seg(ctx, (e[0] - 1.5, e[1] - 1.5), (h[0] - 1.5, h[1] - 1.5), 1.5, mix(col, LIGHT, 0.25), outline=False)
    _circle(ctx, h[0], h[1], 3.4, skin, lw=1.0)
    return h, a1 + a2


def _sword(ctx, hand, ang, trim):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    tip = (hand[0] + d[0] * 50, hand[1] + d[1] * 50)
    # chuôi nằm ngang qua cổ tay, nối trực tiếp với nắm tay
    guard = (hand[0] - d[0] * 2, hand[1] - d[1] * 2)
    _seg(ctx, (hand[0] - d[0] * 7, hand[1] - d[1] * 7), (hand[0] + d[0] * 1, hand[1] + d[1] * 1), 3.0, (0.20, 0.12, 0.08))
    _seg(ctx, (guard[0] + n[0] * 6, guard[1] + n[1] * 6), (guard[0] - n[0] * 6, guard[1] - n[1] * 6), 2.5, trim)
    _poly(ctx, [(hand[0] + n[0] * 1.6, hand[1] + n[1] * 1.6), (tip[0] + n[0] * 0.8, tip[1] + n[1] * 0.8),
                tip, (hand[0] - n[0] * 1.6, hand[1] - n[1] * 1.6)], IRON, lw=1.0)
    _seg(ctx, (hand[0] + n[0] * 0.6, hand[1] + n[1] * 0.6), (tip[0] + n[0] * 0.2, tip[1] + n[1] * 0.2),
         0.7, (1.0, 1.0, 1.0), outline=False)


def _cap(ctx, gold, red):
    """mũ Thanh: thân đen, viền sáng trên-trái, đỉnh đỏ-vàng."""
    _poly(ctx, [(-8.5, -6.3), (8.5, -6.3), (6.4, -9.2), (-6.4, -9.6)], (0.12, 0.12, 0.14), lw=LW[0])
    _ell(ctx, 0, -10.2, 6.2, 2.4, (0.12, 0.12, 0.14))
    _ell(ctx, -2.5, -10.8, 2.6, 0.9, (0.40, 0.40, 0.46), outline=False)
    _circle(ctx, 0, -11.6, 1.5, gold, lw=LW[0] * 0.8)
    _stroke(ctx, [(0, -11.6), (-2.2, -15.5), (-5.8, -15.0)], 1.5, gold)
    _stroke(ctx, [(-2.2, -15.5), (-5.8, -15.0)], 0.8, red)


def _brows_eyes(ctx, ey_open, by, bt, smile):
    for x in (3.0, 6.6):
        _stroke(ctx, [(x - 2.0, by + bt), (x + 2.0, by - bt)], 1.4, HAIR)
        if smile:
            _stroke(ctx, [(x - 1.3, -1.0), (x, -2.0), (x + 1.3, -1.0)], 1.0, HAIR)
        else:
            _ell(ctx, x, -1.4, 1.2, 1.2 * ey_open, (0.97, 0.96, 0.93), outline=False)
            _circle(ctx, x + 0.25, -1.3, 0.8 * ey_open, HAIR, outline=False)
            _circle(ctx, x - 0.2, -1.8, 0.3, (1, 1, 1), outline=False)


def _mouth(ctx, shape, cfg):
    w, h = VISEME.get(shape, VISEME["X"])
    mx, my = 6.0, 4.6 - cfg["c"] * 0.2
    c = cfg["c"]
    if h <= 0.0:
        x0, x1 = mx - w / 2, mx + w / 2
        y_end = my - c * 0.7
        ctx.move_to(x0, y_end)
        ctx.curve_to(x0 + w / 3, my + c * 0.6, x0 + 2 * w / 3, my + c * 0.6, x1, y_end)
        ctx.set_line_cap(1); ctx.set_line_width(1.8); _c(ctx, OUTLINE); ctx.stroke()
        return
    hh = h * cfg["of"]
    _ell(ctx, mx, my, w / 2, hh / 2, (0.20, 0.04, 0.04))
    _stroke(ctx, [(mx - w / 2, my - hh / 2), (mx, my - hh / 2 - 0.3), (mx + w / 2, my - hh / 2)], 1.2, OUTLINE)
    if shape == "F":
        _poly(ctx, [(mx - w / 2 + 0.4, my - hh / 2 + 0.1), (mx + w / 2 - 0.4, my - hh / 2 + 0.1),
                    (mx + w / 2 - 0.4, my - hh / 2 + 1.0), (mx - w / 2 + 0.4, my - hh / 2 + 1.0)],
              (0.97, 0.96, 0.92), lw=0.5)
    elif shape in ("A", "E") or cfg["of"] > 1.2:
        _ell(ctx, mx, my + hh * 0.25, w / 5, hh / 5, (0.80, 0.34, 0.32), outline=False)


def _head(ctx, expr, mouth, skin, k):
    cfg = EXPR.get(expr, EXPR["neutral"])
    ctx.save()
    ctx.scale(k, k)
    LW[0] = 1.2 / k
    _stroke(ctx, [(-6.0, -2.0), (-13.0, 4.0), (-12.5, 14.0), (-14.5, 22.0)], 2.2, HAIR)
    _circle(ctx, -14.5, 23.0, 1.2, (0.84, 0.66, 0.20))
    _circle(ctx, 0, 0, 9.5, skin)
    ctx.arc(0, 0, 9.6, math.radians(172), math.radians(262))
    ctx.arc_negative(0, 0, 5.9, math.radians(262), math.radians(172))
    ctx.close_path(); _c(ctx, HAIR); ctx.fill()
    _ell(ctx, -1.6, 0.6, 1.9, 2.8, shade(skin, 0.88))
    _ell(ctx, -1.4, 0.8, 0.9, 1.6, shade(skin, 0.7), outline=False)
    _ell(ctx, -3.5, -4.0, 2.6, 1.6, mix(skin, LIGHT, 0.35), outline=False)
    _ell(ctx, 7.9, 0.5, 1.5, 8.0, shade(skin, 0.84), outline=False)
    _ell(ctx, 2.0, 6.2, 4.2, 2.2, shade(skin, 0.92), outline=False)
    _stroke(ctx, [(5.2, -1.0), (8.2, 0.6)], 1.0, shade(skin, 0.72))
    _ell(ctx, 9.3, 1.2, 1.2, 1.2, shade(skin, 0.95))
    _brows_eyes(ctx, cfg["ey"], cfg["by"], cfg["bt"], cfg.get("smile", False))
    _stroke(ctx, [(5.0, 2.6), (7.5, 2.9), (9.6, 2.4)], 1.3, HAIR)
    _stroke(ctx, [(5.4, 6.8), (6.6, 8.6), (7.8, 6.8)], 0.9, HAIR)
    _mouth(ctx, mouth if mouth in VISEME else "X", cfg)
    LW[0] = 1.2
    ctx.restore()


def _torso(ctx, hip, sh, n, u, cloth, armor, trim, skin):
    _poly(ctx, [(hip[0] - n[0] * 11, hip[1] - n[1] * 11), (hip[0] + n[0] * 11, hip[1] + n[1] * 11),
                (sh[0] + n[0] * 9, sh[1] + n[1] * 9), (sh[0] - n[0] * 9, sh[1] - n[1] * 9)], cloth)
    _poly(ctx, [(hip[0] + n[0] * 4, hip[1] + n[1] * 4), (hip[0] + n[0] * 11, hip[1] + n[1] * 11),
                (sh[0] + n[0] * 9, sh[1] + n[1] * 9), (sh[0] + n[0] * 4, sh[1] + n[1] * 4)],
          shade(cloth, 0.7), outline=False)
    _poly(ctx, [(sh[0] - n[0] * 8, sh[1] - n[1] * 8), (sh[0] - n[0] * 2, sh[1] - n[1] * 2),
                (hip[0] - n[0] * 4, hip[1] - n[1] * 4), (hip[0] - n[0] * 9, hip[1] - n[1] * 9)],
          mix(cloth, LIGHT, 0.2), outline=False)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - n[0] * 10, mid[1] - n[1] * 10), (mid[0] + n[0] * 10, mid[1] + n[1] * 10),
            (sh[0] + n[0] * 9.5, sh[1] + n[1] * 9.5), (sh[0] - n[0] * 9.5, sh[1] - n[1] * 9.5)]
    _poly(ctx, vest, armor, lw=1.3)
    for t in (0.33, 0.66):
        a1 = (vest[0][0] + (vest[3][0] - vest[0][0]) * t, vest[0][1] + (vest[3][1] - vest[0][1]) * t)
        a2 = (vest[1][0] + (vest[2][0] - vest[1][0]) * t, vest[1][1] + (vest[2][1] - vest[1][1]) * t)
        _seg(ctx, a1, a2, 1.0, trim, outline=False)
    _seg(ctx, (sh[0] - n[0] * 8, sh[1] - n[1] * 8), (sh[0] + n[0] * 8, sh[1] + n[1] * 8), 2.0, trim, outline=False)
    bx, by = mid[0] + n[0] * 3 - u[0], mid[1] + n[1] * 3 - u[1]
    _poly(ctx, [(bx - 4, by - 4), (bx + 4, by - 4), (bx + 4, by + 4), (bx - 4, by + 4)], trim, lw=0.8)
    _circle(ctx, sh[0] - n[0] * 9, sh[1] - n[1] * 9, 5.0, armor, lw=1.2)


def _horse(ctx, anim, ph):
    run = anim in ("run", "attack")
    s = math.sin(TAU * ph)
    if anim in ("die", "dead"):
        amp, bob = 0.0, 0.0
    else:
        amp = 30 if run else (12 if anim == "walk" else 2)
        bob = (5 if run else 2) * abs(s)
    coat = (0.30, 0.20, 0.14)
    dark = shade(coat, 0.7)
    hi = mix(coat, LIGHT, 0.22)
    sc = (0.05, 0.04, 0.03)
    belly = -54 - bob   # đáy bụng ngựa: chân phải bắt đầu từ đây để liền thân

    def legs(xs, col):
        for x, off, lift in xs:
            a = amp * math.sin(TAU * (ph + off))
            top = (x, belly + 6)                         # chân ăn sâu vào thân
            k = _pt(top, a * 0.6, 22)                    # khớp gối
            f = _pt(k, -a * 0.8 + 6 - lift, 24)          # cổ chân
            _seg(ctx, top, k, 10, col); _seg(ctx, k, f, 7.5, col)
            _seg(ctx, (f[0] - 2, f[1] + 1), (f[0] + 5, f[1] + 1), 3.5, sc, outline=False)
    legs(((-46, 0.5, 0), (36, 0.0, 0)), dark)
    ctx.move_to(-68, -88 - bob); ctx.curve_to(-96, -82 - bob, -102, -50 + 4 * s, -92 + 3 * s, -36 + 4 * s)
    ctx.set_line_width(8); _c(ctx, sc); ctx.stroke()
    _ell(ctx, -5, -76 - bob, 68, 23, coat)
    _ell(ctx, -8, -92 - bob, 50, 6, hi, outline=False)
    _ell(ctx, -4, -62 - bob, 56, 6, shade(coat, 0.7), outline=False)
    legs(((-32, 0.0, 0), (50, 0.5, 0)), coat)
    _stroke(ctx, [(40, -100 - bob), (56, -128 - bob), (66, -132 - bob)], 6.0, sc)
    nod = 3 * s if run else 0
    _poly(ctx, [(38, -98 - bob), (58, -132 - bob + nod), (78, -126 - bob + nod), (62, -86 - bob)], coat)
    _poly(ctx, [(70, -128 - bob + nod), (98, -118 - bob + nod), (104, -112 - bob + nod), (92, -108 - bob + nod),
                (72, -116 - bob + nod)], coat)
    _poly(ctx, [(70, -134 - bob + nod), (74, -144 - bob + nod), (78, -131 - bob + nod)], dark, lw=1.0)
    _poly(ctx, [(100, -116 - bob + nod), (106, -113 - bob + nod), (100, -110 - bob + nod)], dark, lw=1.0)
    _circle(ctx, 84, -124 - bob + nod, 1.8, (0.05, 0.03, 0.02), outline=False)
    _poly(ctx, [(-30, -102 - bob), (24, -102 - bob), (20, -84 - bob), (-26, -84 - bob)], CHAR_COL, lw=1.2)
    _seg(ctx, (-28, -86 - bob), (22, -86 - bob), 2.2, (1.0, 1.0, 1.0), outline=False)


def _rider_body(ctx, anim, ph, pose, expr, mouth, cloth, armor, trim, skin):
    lean = pose["lean"]
    hip = (-2.0, -104.0 - pose["bob"])
    ang = math.radians(lean)
    u = (math.sin(ang), -math.cos(ang))
    n = (math.cos(ang), math.sin(ang))
    sh = (hip[0] + u[0] * 38, hip[1] + u[1] * 38)
    H = (sh[0] + u[0] * 13, sh[1] + u[1] * 13)
    pants = shade(armor, 0.7)
    boot = (0.12, 0.10, 0.08)
    knee = (hip[0] + 20, hip[1] + 16 + pose["bob"] * 0.2)
    foot = (hip[0] + 24, hip[1] + 38)
    _seg(ctx, hip, knee, 9.5, pants)
    _seg(ctx, knee, foot, 8.5, pants)
    _poly(ctx, [(foot[0] - 4, foot[1] - 2), (foot[0] + 8, foot[1] - 2), (foot[0] + 8, foot[1] + 4), (foot[0] - 4, foot[1] + 4)],
          boot, lw=1.0)
    armS = pose["armS"]
    hS, aS = _arm(ctx, sh, armS[0], armS[1], shade(cloth, 0.85), skin)
    if anim not in ("dead", "die"):
        _sword(ctx, hS, aS, trim)
    _torso(ctx, hip, sh, n, u, cloth, armor, trim, skin)
    # cổ nối đầu với vai
    neck_a = (sh[0] + u[0] * 6, sh[1] + u[1] * 6)
    _seg(ctx, neck_a, (H[0] - u[0] * 2, H[1] - u[1] * 2), 6.5, shade(skin, 0.85))
    armN = pose["armN"]
    hN, _ = _arm(ctx, sh, armN[0], armN[1], cloth, skin)
    bridle = (84.0, -120.0 - pose["bob"])
    mid = ((hN[0] + bridle[0]) / 2, (hN[1] + bridle[1]) / 2 + 2.0)
    _stroke(ctx, [hN, mid, bridle], 1.0, (0.10, 0.08, 0.06))
    ctx.save(); ctx.translate(H[0], H[1])
    _head(ctx, expr, mouth, skin, FULL_K)
    _head_top_full(ctx)
    ctx.restore()
    return H


def _head_top_full(ctx):
    ctx.save(); ctx.scale(FULL_K, FULL_K); LW[0] = 1.2 / FULL_K
    _cap(ctx, GOLD[0], TASSEL_RED)
    LW[0] = 1.2
    ctx.restore()


def _rider_full(ctx, anim, ph, pose, expr, mouth, cloth, armor, trim, skin, gold):
    GOLD[0] = gold
    _rider_body(ctx, anim, ph, pose, expr, mouth, cloth, armor, trim, skin)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ NV182. view="full" (toàn thân cưỡi ngựa) hoặc "bust" (cận cảnh nửa người)."""
    kit = kit or {}
    cloth = hex2rgb(kit.get("mau_ao", "#1565C0"))
    armor = mix(hex2rgb(kit.get("mau_giap", "#1A237E")), CHAR_COL, 0.45)
    trim = hex2rgb(kit.get("mau_vien", "#FFFFFF"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    gold = hex2rgb(kit.get("mau_co", "#FFEB3B"))
    if expr not in EXPR:
        expr = "neutral"
    ctx.save()
    if view == "bust":
        _draw_bust(ctx, expr, mouth, cloth, armor, trim, skin, gold)
    else:
        pose = _pose(anim, ph)
        if pose["rot"]:
            ctx.translate(-2, -104); ctx.rotate(math.radians(pose["rot"])); ctx.translate(2, 104)
        _shadow(ctx, 110, 1.0)
        _horse(ctx, "idle" if anim in ("die", "dead") else anim, ph)
        _rider_full(ctx, anim, ph, pose, expr, mouth, cloth, armor, trim, skin, gold)
    ctx.restore()


def _draw_bust(ctx, expr, mouth, cloth, armor, trim, skin, gold):
    """Cận cảnh: gốc giữa ngực, đầu tâm (0,-40), đầu cao ~57 đơn vị (k=3.6)."""
    K = 3.6
    # vai bo tròn và cổ
    _poly(ctx, [(-58, 70), (-62, 14), (-48, -2), (-22, -10), (22, -10), (48, -2), (62, 14), (58, 70)], cloth)
    _poly(ctx, [(20, 70), (20, 4), (40, -12), (60, 6), (58, 70)], shade(cloth, 0.7), outline=False)
    _poly(ctx, [(-40, 70), (-40, 6), (0, -2), (40, 6), (40, 70)], armor, lw=2.0)
    _poly(ctx, [(-38, 66), (-38, 12), (-22, 2), (-20, 66)], mix(armor, LIGHT, 0.18), outline=False)
    for y in (22, 40):
        _seg(ctx, (-40, y), (40, y), 2.0, trim, outline=False)
    _seg(ctx, (-40, 4), (40, 4), 2.2, trim, outline=False)
    _seg(ctx, (-14, -12), (14, -12), 3.0, trim, outline=False)
    _poly(ctx, [(20, 20), (32, 20), (32, 32), (20, 32)], trim, lw=1.2)
    _circle(ctx, -46, 0, 12, armor, lw=2.0)
    _circle(ctx, 46, 0, 12, armor, lw=2.0)
    # cổ đổ bóng dưới cằm
    _poly(ctx, [(-13, -26), (13, -26), (15, -10), (-15, -10)], skin, lw=1.6)
    _poly(ctx, [(9, -26), (13, -26), (15, -10), (5, -10)], shade(skin, 0.8), outline=False)
    _poly(ctx, [(-13, -16), (13, -16), (15, -10), (-15, -10)], shade(skin, 0.88), outline=False)
    ctx.save()
    ctx.translate(0, -40)
    _head(ctx, expr, mouth, skin, K)
    ctx.save(); ctx.scale(K, K); LW[0] = 1.2 / K
    _cap(ctx, gold, TASSEL_RED)
    LW[0] = 1.2
    ctx.restore()
    ctx.restore()
