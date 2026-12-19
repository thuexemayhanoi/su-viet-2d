# -*- coding: utf-8 -*-
"""NV052 Trình Bảo - tướng Nam Hán (931-937), giáp lục, cưỡi ngựa, dùng kiếm.
Vẽ thuần cairo, không đọc file, không mạng, không random toàn cục."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV052", "ten": "Trình Bảo", "height": 1.0}

TAU = math.tau
INK = (0.08, 0.06, 0.05)
LIP = (0.52, 0.24, 0.20)
TEETH = (0.96, 0.95, 0.90)
LIGHT = (0.95, 0.92, 0.80)      # nguồn sáng: mặt trời trưa, từ trên-trái
IRON = (0.52, 0.55, 0.58)
BLADE = (0.82, 0.84, 0.87)
HAIR = (0.10, 0.08, 0.07)
VISEMES = ("X", "A", "E", "I", "O", "U", "F")


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _shadow(ctx, rx, a=0.30):
    """Bóng đổ dưới chân, dẹt theo phối cảnh."""
    ctx.save()
    ctx.scale(1.0, 0.12)
    ctx.arc(0, 0, rx, 0, TAU)
    ctx.restore()
    _c(ctx, (0.05, 0.04, 0.03), a)
    ctx.fill()


def _lit(ctx, pts, base, lw=2.0):
    """Mảng phẳng: cạnh phải/dưới tối hơn, vùng sáng nằm trên-trái."""
    _poly(ctx, pts, shade(base, 0.74), lw=lw)
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    hl = [(cx + (x - cx) * 0.55 - 2.0, cy + (y - cy) * 0.55 - 2.0) for x, y in pts]
    _poly(ctx, hl, mix(base, LIGHT, 0.24), outline=False)


def _arm(ctx, sh, a1, a2, col, skin):
    el = _pt(sh, a1, 15)
    h = _pt(el, a1 + a2, 15)
    _seg(ctx, sh, el, 7.5, col)
    _circle(ctx, el[0], el[1], 3.6, shade(col, 0.9), lw=1)  # khớp khuỷu
    _seg(ctx, el, h, 6.5, col)
    _circle(ctx, h[0], h[1], 3.4, skin, lw=1)
    return h


def _leg(ctx, hip, sit, lg, col):
    if sit:
        k = (hip[0] + 22, hip[1] + 12)
        f = (hip[0] + 20, hip[1] + 36)
    else:
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
    _seg(ctx, hip, k, 11, col)
    _circle(ctx, k[0], k[1], 5, shade(col, 0.9), lw=1)   # khớp gối
    _seg(ctx, k, f, 9, col)
    _seg(ctx, (k[0] - 3, k[1]), (k[0] + 3, k[1]), 0.8, shade(col, 0.6), outline=False)  # nếp gấp gối
    _poly(ctx, [(f[0] - 4, f[1] - 2), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3.5), (f[0] - 4, f[1] + 3.5)],
          INK, lw=1)


def _sword(ctx, hand, ang, kit):
    trim = hex2rgb(kit.get("mau_vien", "#C8E6C9"))
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    tip = (hand[0] + d[0] * 58, hand[1] + d[1] * 58)
    _seg(ctx, hand, (hand[0] - d[0] * 8, hand[1] - d[1] * 8), 3.4, (0.25, 0.16, 0.10))
    _seg(ctx, (hand[0] + n[0] * 6, hand[1] + n[1] * 6), (hand[0] - n[0] * 6, hand[1] - n[1] * 6), 2.6, trim)
    _seg(ctx, hand, tip, 3.4, BLADE)
    _seg(ctx, (hand[0] + d[0] * 6, hand[1] + d[1] * 6), (tip[0] - d[0] * 6, tip[1] - d[1] * 6), 0.8,
         (1, 1, 1), outline=False)


# ---------------------------------------------------------------- mặt (đầu bán kính 10)
def _face(ctx, kit, expr, mouth, beard):
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    _circle(ctx, 0, 0, 10, shade(skin, 0.85), lw=0.7)
    _circle(ctx, -1.5, -1.5, 8.2, mix(skin, LIGHT, 0.14), outline=False)
    _poly(ctx, [(-4.0, 3.5), (3.0, 6.5), (2.0, 9.0), (-4.5, 7.0)], shade(skin, 0.6), outline=False)  # bóng cằm
    _circle(ctx, -1.0, 0.2, 2.0, shade(skin, 0.8), lw=0.5)           # tai
    _seg(ctx, (6.6, -0.5), (8.4, 3.0), 1.0, shade(skin, 0.7), outline=False)  # sống mũi
    _seg(ctx, (8.4, 3.0), (6.4, 3.4), 1.0, shade(skin, 0.7), outline=False)   # đầu mũi
    # lông mày: (trong, ngoài) lệch so với y = -4.6
    brow = {"angry": (-2.2, 0.9), "sad": (1.6, -2.2), "determined": (-0.8, 0.8),
            "fear": (-2.6, -3.0), "shout": (-2.2, -1.2), "smile": (-0.2, -0.4)}.get(expr, (0.0, 0.0))
    bw = 1.7 if expr != "determined" else 2.4
    _seg(ctx, (0.2, -4.6 + brow[0]), (6.4, -4.6 + brow[1]), bw, HAIR, outline=False)
    # mắt và mí
    for ex in (1.6, 5.0):
        ey = -1.4
        if expr == "smile":
            ctx.arc(ex, ey + 0.4, 1.4, math.pi * 1.1, math.pi * 1.9)
            ctx.set_line_width(1.0); _c(ctx, INK); ctx.stroke()
            continue
        if expr == "fear":
            _circle(ctx, ex, ey, 2.4, TEETH, lw=0.6)
            _circle(ctx, ex, ey, 1.2, INK, outline=False)
        else:
            _circle(ctx, ex, ey, 1.5, INK, outline=False)
            tilt = 1.2 if expr in ("angry", "determined") else (-0.8 if expr == "sad" else 0.0)
            inner = -1 if ex < 3 else 1
            _seg(ctx, (ex - 1.8, ey - 1.2 - tilt * inner * 0.2),
                 (ex + 1.8, ey - 1.2 + tilt * inner * 0.6), 1.3, INK, outline=False)
    if beard:  # râu cằm: nằm dưới miệng, không đè khẩu hình
        _poly(ctx, [(-3.2, 7.4), (2.4, 8.0), (1.8, 12.4), (-2.0, 11.0)], (0.12, 0.09, 0.07), outline=False)
    # miệng (khẩu hình theo nguyên âm), phóng to để đọc được ở cỡ nhỏ
    mx, my = 6.0, 4.4
    if expr == "smile":
        my -= 0.2
    s = {"shout": 1.4, "fear": 1.3, "sad": 1.0}.get(expr, 1.2) * 1.7
    ctx.save()
    ctx.translate(mx, my); ctx.scale(s, s); ctx.translate(-mx, -my)
    if mouth == "X":          # ngậm: m, b, p
        _seg(ctx, (mx - 2.0, my), (mx + 2.0, my), 1.3, LIP, outline=False)
    elif mouth == "A":        # a, ă, â
        ctx.save(); ctx.translate(mx, my); ctx.scale(0.9, 1.5); ctx.arc(0, 0, 1.8, 0, TAU); ctx.restore()
        _c(ctx, INK); ctx.fill()
        _circle(ctx, mx, my + 1.1, 0.9, LIP, outline=False)
    elif mouth == "E":        # e, ê
        ctx.save(); ctx.translate(mx, my); ctx.scale(1.5, 0.9); ctx.arc(0, 0, 1.5, 0, TAU); ctx.restore()
        _c(ctx, INK); ctx.fill()
    elif mouth == "I":        # i, y
        ctx.save(); ctx.translate(mx, my); ctx.scale(2.2, 0.4); ctx.arc(0, 0, 1.0, 0, TAU); ctx.restore()
        _c(ctx, INK); ctx.fill()
        _seg(ctx, (mx - 2.2, my), (mx + 2.2, my), 0.4, LIP, outline=False)
    elif mouth == "O":        # o, ô, ơ
        _circle(ctx, mx, my, 2.1, LIP, lw=0.6)
        _circle(ctx, mx, my, 1.3, INK, outline=False)
    elif mouth == "U":        # u, ư
        ctx.save(); ctx.translate(mx + 0.6, my); ctx.scale(0.8, 1.0)
        ctx.arc(0, 0, 1.6, 0, TAU); ctx.restore()
        _c(ctx, LIP); ctx.fill()
        _circle(ctx, mx + 0.6, my, 0.7, INK, outline=False)
    elif mouth == "F":        # ph, v
        _poly(ctx, [(mx - 2.0, my - 1.4), (mx + 2.0, my - 1.4), (mx + 2.0, my - 0.1), (mx - 2.0, my - 0.1)],
              TEETH, lw=0.5)
        _seg(ctx, (mx - 2.0, my + 0.6), (mx + 2.0, my + 0.6), 1.0, LIP, outline=False)
    ctx.restore()
    if expr == "smile":
        _seg(ctx, (mx - 2.2, my - 0.4), (mx - 2.9, my - 1.3), 0.6, LIP, outline=False)
        _seg(ctx, (mx + 2.2, my - 0.4), (mx + 2.9, my - 1.3), 0.6, LIP, outline=False)
    elif expr == "sad":
        _seg(ctx, (mx - 2.2, my + 0.2), (mx - 2.8, my + 1.3), 0.6, LIP, outline=False)


def _helmet(ctx, kit):
    """Mũ sắt: vỏ bán cầu, vành chắn gáy, mào đỏ viền trim."""
    trim = hex2rgb(kit.get("mau_vien", "#C8E6C9"))
    crest = (0.72, 0.18, 0.14)
    ctx.arc(0, -7, 10.5, math.pi, TAU); ctx.close_path()
    _c(ctx, IRON); ctx.fill_preserve(); ctx.set_line_width(1.2); _c(ctx, OUTLINE); ctx.stroke()
    _poly(ctx, [(-10.5, -7), (-12.5, 6), (-6, 6), (-6, -7)], shade(IRON, 0.72), lw=1.0)  # vành gáy
    _circle(ctx, -3.5, -13, 3.0, mix(IRON, LIGHT, 0.35), outline=False)                  # bóng sáng
    _poly(ctx, [(-2.2, -16.5), (2.2, -16.5), (3.4, -21.5), (0.0, -24.0), (-3.4, -21.5)], crest, lw=1.0)
    _seg(ctx, (-3.0, -17.4), (3.0, -17.4), 1.2, trim, outline=False)
    _seg(ctx, (-10, -7), (10, -7), 1.6, trim, outline=False)
    _seg(ctx, (-9.0, -9.5), (-5.0, -15.5), 1.0, trim, outline=False)


def _head(ctx, kit, expr, mouth, beard):
    # búi tóc nối vào gáy dưới vành mũ (không tách rời)
    _circle(ctx, -8.5, -4, 4.5, HAIR, outline=False)
    _seg(ctx, (-8.0, -3.0), (-7.0, 1.0), 4.0, HAIR, outline=False)
    _face(ctx, kit, expr, mouth, beard)
    _helmet(ctx, kit)


# ---------------------------------------------------------------- thân người
def _figure(ctx, kit, hip, lean, sit, legF, legB, aF, aN, swa, expr, mouth, sword=True):
    cloth = hex2rgb(kit.get("mau_ao", "#1B5E20"))
    armor = hex2rgb(kit.get("mau_giap", "#2E7D32"))
    trim = hex2rgb(kit.get("mau_vien", "#C8E6C9"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    cape_c = hex2rgb(kit.get("mau_co", "#1B5E20"))
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    sh = (hip[0] + 30 * math.sin(math.radians(lean)), hip[1] - 30 * n[0])
    head = (sh[0] + 0.3 * lean, sh[1] - 14)

    _leg(ctx, hip, sit, legB, shade(cloth, 0.55))
    _poly(ctx, [(sh[0] - 4, sh[1]), (sh[0] + 4, sh[1]), (hip[0] - 18, hip[1] + 40), (hip[0] - 40, hip[1] + 30)],
          shade(cape_c, 0.7), lw=1.6)
    _seg(ctx, (hip[0] - 18, hip[1] + 40), (hip[0] - 40, hip[1] + 30), 2, trim, outline=False)
    _arm(ctx, sh, aF[0], aF[1], shade(cloth, 0.8), skin)
    _lit(ctx, [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
               (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])], cloth)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 3 * n[1], mid[1] - 10 * n[1] + 3 * n[0]),
            (mid[0] + 10 * n[0] - 3 * n[1], mid[1] + 10 * n[1] + 3 * n[0]),
            (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _lit(ctx, vest, armor, lw=1.5)
    for i in (1, 2):
        t = i / 3.0
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1.0, trim, outline=False)
    _seg(ctx, vest[3], vest[2], 1.6, trim, outline=False)
    _circle(ctx, mid[0] + 1.5 * n[0], mid[1] + 1.5 * n[1], 1.8, trim, lw=0.6)   # ô khóa đai
    _lit(ctx, [(hip[0] - 13, hip[1] - 2), (hip[0] + 13, hip[1] - 2), (hip[0] + 16, hip[1] + 17),
               (hip[0] - 16, hip[1] + 17)], shade(cloth, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 13, hip[1] - 1), (hip[0] + 13, hip[1] - 1), 2.4, trim, outline=False)
    _leg(ctx, hip, sit, legF, cloth)
    _seg(ctx, (sh[0], sh[1] + 2), (head[0], head[1] + 6), 6, shade(skin, 0.8))
    _poly(ctx, [(sh[0] - 6, sh[1] + 3), (sh[0] + 6, sh[1] + 3), (head[0] + 7, head[1] + 7), (head[0] - 7, head[1] + 7)],
          shade(skin, 0.6), outline=False)  # bóng cổ dưới cằm
    # bóng mũ đổ xuống trán (nguồn sáng trên-trái: bóng nằm bên phải-dưới vành)
    ctx.save(); ctx.translate(head[0], head[1]); _head(ctx, kit, expr, mouth, True); ctx.restore()
    hN = _arm(ctx, sh, aN[0], aN[1], cloth, skin)
    if sword:
        _sword(ctx, hN, aN[0] + aN[1] + swa, kit)


def _attack_arm(ph):
    """Chém kiếm: nâng (0-0.35), bổ xuống (0.35-0.6), thu về (0.6-1)."""
    if ph < 0.35:
        t = ph / 0.35
        a1 = 75 + 95 * (3 * t * t - 2 * t * t * t)
    elif ph < 0.6:
        t = (ph - 0.35) / 0.25
        a1 = 170 - 130 * t
    else:
        t = (ph - 0.6) / 0.4
        a1 = 40 + 35 * t
    return a1, -8


# ---------------------------------------------------------------- ngựa
def _horse(ctx, kit, anim, ph, bob):
    coat = (0.36, 0.24, 0.15)
    dark = shade(coat, 0.72)
    run = anim in ("run", "attack")
    s = math.sin(TAU * ph)
    amp = 34 if run else (16 if anim == "walk" else 0)
    mane = (0.10, 0.07, 0.05)
    trim = hex2rgb(kit.get("mau_vien", "#C8E6C9"))
    cloth = hex2rgb(kit.get("mau_co", "#1B5E20"))

    def legs(xs, col, offs):
        for x, off in zip(xs, offs):
            a = amp * math.sin(TAU * (ph + off))
            top = (x, -70 - bob)
            k = _pt(top, a, 36)
            f = _pt(k, a - (30 if a > 0 else 5), 34)
            _seg(ctx, top, k, 13, col)
            _circle(ctx, k[0], k[1], 5, shade(col, 0.9), lw=1)
            _seg(ctx, k, f, 9, col)
            _seg(ctx, (f[0] - 3, f[1]), (f[0] + 5, f[1]), 6, INK, outline=False)  # móng

    legs((-48, 40), dark, (0.5, 0.0))
    ctx.move_to(-68, -96 - bob)
    ctx.curve_to(-96, -84, -100, -50 + 6 * s, -90, -36 + 6 * s)
    ctx.set_line_width(8); _c(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(5.5); _c(ctx, mane); ctx.stroke()
    ctx.save(); ctx.translate(-5, -88 - bob); ctx.scale(1.0, 0.45); ctx.arc(0, 0, 68, 0, TAU); ctx.restore()
    _c(ctx, coat); ctx.fill_preserve(); ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    _circle(ctx, 2, -100 - bob, 22, mix(coat, LIGHT, 0.16), outline=False)   # sáng trên lưng
    ctx.save(); ctx.translate(-5, -74 - bob); ctx.scale(1.0, 0.2); ctx.arc(0, 0, 62, 0, TAU); ctx.restore()
    _c(ctx, shade(coat, 0.55), 0.7); ctx.fill()                              # bóng bụng
    nod = 4 * s if run else 0
    _poly(ctx, [(40, -100 - bob), (62, -142 - bob + nod), (84, -138 - bob + nod), (66, -84 - bob)], coat)
    _poly(ctx, [(60, -150 - bob + nod), (100, -128 - bob + nod), (98, -110 - bob + nod), (66, -122 - bob + nod)], coat)
    _seg(ctx, (60, -146 - bob + nod), (34, -104 - bob), 7, mane, outline=False)
    _circle(ctx, 78, -137 - bob + nod, 2.2, INK, outline=False)
    legs((-38, 50), coat, (0.0, 0.5))
    _poly(ctx, [(-28, -108 - bob), (22, -108 - bob), (18, -94 - bob), (-24, -94 - bob)], cloth, lw=1.5)
    _seg(ctx, (-28, -95 - bob), (22, -95 - bob), 3, trim, outline=False)


# ---------------------------------------------------------------- bán thân
def _bust(ctx, kit, expr, mouth, ph):
    cloth = hex2rgb(kit.get("mau_ao", "#1B5E20"))
    armor = hex2rgb(kit.get("mau_giap", "#2E7D32"))
    trim = hex2rgb(kit.get("mau_vien", "#C8E6C9"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    bob = 0.8 * math.sin(TAU * ph)
    _shadow(ctx, 70, 0.18)
    _lit(ctx, [(-60, 70), (-62, 10), (-44, -12), (-14, -22), (14, -22), (44, -12), (62, 10), (60, 70)], cloth)
    _lit(ctx, [(-40, -6), (40, -6), (36, 60), (-36, 60)], armor, lw=2)
    for y in (6, 20, 34, 48):
        _seg(ctx, (-38, y), (38, y), 1.2, trim, outline=False)
    _circle(ctx, -46, -6, 13, armor, lw=2)
    _circle(ctx, 46, -6, 13, armor, lw=2)
    _seg(ctx, (-46, -6), (-40, 6), 1.2, trim, outline=False)
    _seg(ctx, (46, -6), (40, 6), 1.2, trim, outline=False)
    _seg(ctx, (0, -22), (0, -30 + bob), 18, shade(skin, 0.8))
    ctx.save()
    ctx.translate(0, -36 + bob)
    ctx.scale(2.6, 2.6)
    _head(ctx, kit, expr, mouth, True)
    ctx.restore()


# ---------------------------------------------------------------- hàm chính
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view='full': toàn thân cưỡi ngựa (gốc = chạm đất).
    view='bust': cận cảnh nửa người (gốc = giữa ngực)."""
    if mouth not in VISEMES:
        mouth = "X"
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth, ph)
        ctx.restore()
        return
    if anim in ("die", "dead"):
        rot = -95 if anim == "dead" else -95 * min(1.0, ph * 1.3)
        _shadow(ctx, 75)
        ctx.save()
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(rot))
        _figure(ctx, kit, (0, -50), 0, False, (0, 6), (-10, 10), (60 + 40 * ph, 30), (80, 20), 0,
                expr if expr != "neutral" else "sad", mouth)
        ctx.restore()
        ctx.restore()
        return
    s = math.sin(TAU * ph)
    bob = (3 if anim == "run" else 1.5) * abs(s) if anim != "idle" else 0.8 * s
    _shadow(ctx, 130)
    _horse(ctx, kit, anim, ph, bob)
    hip = (-4, -112 - bob)
    lean = {"run": 10, "walk": 4, "attack": 6}.get(anim, 0)
    if anim == "attack":
        aN0, aN1 = _attack_arm(ph)
        swa = 10
    elif anim in ("walk", "run"):
        aN0, aN1 = 110 + 12 * s, -20
        swa = 0
    else:
        aN0, aN1 = 110, -20
        swa = 0
    aF = (72, -8) if anim != "attack" else (70, -6)
    _figure(ctx, kit, hip, lean, True, (-10, 0), (-18, 0),
            aF, (aN0, aN1), swa, expr, mouth, sword=True)
    ctx.restore()
