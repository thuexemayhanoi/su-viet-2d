# -*- coding: utf-8 -*-
"""NV105 - Trần Kiện, hoàng thân nhà Trần hàng giặc (năm 1285).
Áo tím nhạt, khăn đóng sẫm viền vàng, râu mép và râu cằm mảnh, không vũ khí, cưỡi ngựa.
Cắt giấy 2D bằng cairo. Quay mặt sang phải. Gốc tọa độ ở điểm chạm đất (view full).
100 đơn vị = 1,8 m. Ánh sáng từ phía trên bên trái; bóng đổ rơi về phía phải và xuống dưới."""
import math
from engine.rig import _seg, _poly, _circle, _pt, OUTLINE
from engine.core import hex2rgb, shade, mix

META = {"id": "NV105", "ten": "Trần Kiện", "height": 1.0}

TAU = math.tau
_MAU = hex2rgb("#6C3483")
ROBE = mix(_MAU, (1, 1, 1), 0.35)      # áo tím nhạt
ROBE_DK = shade(ROBE, 0.72)
KHAN = (0.13, 0.10, 0.17)              # khăn đóng sẫm
HAIR = (0.08, 0.06, 0.05)
INK = (0.12, 0.05, 0.05)
LIP = (0.62, 0.28, 0.24)
HORSE = (0.30, 0.20, 0.13)
HORSE_DK = (0.20, 0.13, 0.08)
VISEMES = ("A", "E", "I", "O", "U", "F")


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _limb(ctx, p, q, w, col):
    """Chi có bóng dưới-phải (nguồn sáng trên-trái)."""
    _seg(ctx, (p[0] + 1.6, p[1] + 1.0), (q[0] + 1.6, q[1] + 1.0), w, shade(col, 0.66), outline=False)
    _seg(ctx, p, q, w, col)


def _ellipse(ctx, x, y, rx, ry, rgb, a=1.0, outline=False, lw=1.5):
    ctx.save()
    ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


# ---------------------------------------------------------------- tư thế
def _pose(anim, ph):
    """Góc khớp (độ, đo từ hướng xuống, dương = về phía trước)."""
    s = math.sin(TAU * ph)
    p = dict(mounted=anim not in ("die", "dead"), lean=0.0, bob=0.0, rot=0.0,
             armF=(35, 60), armB=(40, 70), gait=0.0)
    if anim == "idle":
        p["bob"] = 0.7 * s
        p["armF"] = (35 + 2 * s, 60)
    elif anim == "walk":
        p["bob"] = 1.8 * abs(s); p["lean"] = 3; p["gait"] = s
        p["armF"] = (35 + 5 * s, 60); p["armB"] = (40 - 5 * s, 70)
    elif anim == "run":
        p["bob"] = 3.0 * abs(s); p["lean"] = 10; p["gait"] = s
        p["armF"] = (45 + 8 * s, 75); p["armB"] = (40 - 8 * s, 70)
    elif anim == "attack":            # ra lệnh, tay chỉ tới trước
        p["bob"] = 2.0 * abs(s); p["lean"] = 8
        p["armF"] = (92 + 3 * s, 90); p["armB"] = (40, 70)
    elif anim == "die":
        k = min(1.0, ph * 1.3)
        p["mounted"] = False; p["rot"] = -95 * k
        p["armF"] = (60 + 40 * k, 30); p["armB"] = (80, 20)
    elif anim == "dead":
        p["mounted"] = False; p["rot"] = -95
        p["armF"] = (120, 30); p["armB"] = (90, 10)
    return p


# ---------------------------------------------------------------- đầu
def _khan(ctx, trim):
    """Khăn đóng: khối sẫm trên đầu, dải vàng, đuôi khăn bay ra sau."""
    _seg(ctx, (-6, -7), (-18, -4), 3.4, KHAN)
    _seg(ctx, (-13, -5), (-20, 0), 2.4, KHAN)
    _poly(ctx, [(-9, -2), (10, -3), (8, -12.5), (-8, -13.5)], KHAN, lw=1.2)
    _seg(ctx, (-8, -3.5), (9, -4.5), 1.8, trim, outline=False)


# (lông mày trong, lông mày ngoài, độ mở mắt, mắt cười?)
_EXPR = {
    "neutral":    (-4.6, -4.6, 1.0, False),
    "angry":      (-2.6, -5.8, 0.6, False),
    "determined": (-3.6, -5.0, 0.8, False),
    "sad":        (-6.2, -4.0, 0.9, False),
    "fear":       (-6.8, -6.8, 1.5, False),
    "smile":      (-5.0, -5.0, 0.0, True),
    "shout":      (-6.0, -6.2, 1.3, False),
}


def _face(ctx, expr, mouth, ph):
    """Mặt trong toạ độ cục bộ, tâm đầu (0,0), bán kính 10, hướng sang phải."""
    bin_, bout, eo, smile = _EXPR.get(expr, _EXPR["neutral"])
    for ex in (3.0, 6.6):
        if smile:
            ctx.arc(ex, -1.6, 1.5, math.pi, 2 * math.pi)
            ctx.set_line_width(0.9); _c(ctx, INK); ctx.stroke()
        else:
            _ellipse(ctx, ex, -2.0, 1.7, 0.9 + 0.5 * eo, (0.97, 0.95, 0.90), outline=True, lw=0.5)
            _circle(ctx, ex + 0.5, -2.0, 0.9, INK, outline=False)
            if expr == "angry":   # mí trên sụp xuống
                _seg(ctx, (ex - 1.8, -2.4), (ex + 1.8, -2.9), 1.0, INK, outline=False)
        # lông mày dày; đầu trong (phía mũi) theo cảm xúc
        _seg(ctx, (ex - 2.4, bin_), (ex + 2.0, bout), 1.4, HAIR, outline=False)
    _seg(ctx, (5.4, -0.8), (7.4, 1.8), 0.8, (0.50, 0.32, 0.22), outline=False)   # sống mũi
    _poly(ctx, [(3.6, 3.1), (9.0, 2.7), (8.4, 3.9), (4.0, 4.2)], HAIR, outline=False)   # râu mép (trên miệng)
    _poly(ctx, [(5.0, 9.2), (7.6, 8.8), (6.6, 11.2)], HAIR, outline=False)              # râu cằm
    _mouth(ctx, mouth, expr)


def _mouth(ctx, mouth, expr):
    mx, my = 6.0, 6.9              # miệng nằm dưới râu mép
    if mouth == "A":               # mở rộng, cao
        _ellipse(ctx, mx, my, 1.9, 2.5, INK)
        _ellipse(ctx, mx, my + 1.0, 1.1, 0.9, (0.78, 0.36, 0.36), outline=False)
    elif mouth == "E":             # ngang vừa
        _ellipse(ctx, mx, my, 2.7, 1.3, INK)
    elif mouth == "I":             # nhe răng, rất ngang
        _ellipse(ctx, mx, my, 3.0, 0.8, INK)
        _seg(ctx, (mx - 2.4, my - 0.5), (mx + 2.4, my - 0.5), 0.7, (0.97, 0.96, 0.92), outline=False)
    elif mouth == "O":             # tròn, môi nhô
        _ellipse(ctx, mx, my, 1.6, 1.9, LIP, outline=True, lw=0.7)
        _ellipse(ctx, mx, my, 0.9, 1.1, INK, outline=False)
    elif mouth == "U":             # môi chu nhỏ
        _ellipse(ctx, mx, my, 1.0, 1.0, LIP, outline=True, lw=0.7)
        _circle(ctx, mx, my, 0.4, INK, outline=False)
    elif mouth == "F":             # răng trên chạm môi dưới
        _poly(ctx, [(mx - 1.9, my - 1.6), (mx + 1.9, my - 1.6), (mx + 1.9, my - 0.4), (mx - 1.9, my - 0.4)],
              (0.97, 0.96, 0.92), outline=False)
        _ellipse(ctx, mx, my + 0.6, 2.0, 1.0, LIP, outline=True, lw=0.6)
    else:
        if expr == "shout":
            _ellipse(ctx, mx, my, 2.2, 3.0, INK)
        elif expr == "fear":
            _ellipse(ctx, mx, my, 1.3, 2.0, INK)
        elif expr == "smile":
            ctx.arc(mx + 0.3, my - 1.6, 2.7, 0.22 * math.pi, 0.74 * math.pi)
            ctx.set_line_width(1.0); _c(ctx, INK); ctx.stroke()
        elif expr == "sad":
            ctx.arc(mx, my + 3.0, 2.5, 1.2 * math.pi, 1.8 * math.pi)
            ctx.set_line_width(0.9); _c(ctx, INK); ctx.stroke()
        else:                      # môi ngậm (m, b, p)
            _seg(ctx, (mx - 2.2, my), (mx + 2.2, my), 1.4, LIP, outline=False)
            _seg(ctx, (mx - 1.2, my + 0.7), (mx + 1.2, my + 0.7), 0.6, shade(LIP, 0.7), outline=False)


def _head(ctx, skin, trim, expr, mouth, ph):
    _circle(ctx, -2, 1, 2.2, shade(skin, 0.85), lw=0.8)        # tai
    _circle(ctx, 0, 0, 10, skin)
    _ellipse(ctx, 2, 6.5, 7, 3.4, shade(skin, 0.80), a=0.40)   # bóng dưới đầu (ánh sáng trên-trái)
    _khan(ctx, trim)
    _face(ctx, expr, mouth, ph)


# ---------------------------------------------------------------- thân người
def _human(ctx, p, ph, expr, mouth, skin, trim):
    if p["mounted"]:
        hip = (-4.0, -112.0 - p["bob"]); legs = ((80, 25), (80, 25))
    else:
        hip = (0.0, -52.0 - p["bob"]); legs = ((8, 0), (-8, 0))
    lean = math.radians(p["lean"])
    up = (math.sin(lean), -math.cos(lean))
    sh = (hip[0] + 36 * up[0], hip[1] + 36 * up[1])
    hd = (sh[0] + 14 * up[0], sh[1] + 14 * up[1])

    def leg(a, col):
        k = _pt(hip, a[0], 26)
        f = _pt(k, a[1], 26)
        _limb(ctx, hip, k, 9, col); _limb(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 8, f[1] - 2), (f[0] + 8, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.12, 0.08, 0.06), lw=1)

    def arm(a, col, from_pt):
        e = _pt(from_pt, a[0], 22)
        h = _pt(e, a[1], 20)
        _limb(ctx, from_pt, e, 7, col); _limb(ctx, e, h, 6, col)
        _circle(ctx, h[0], h[1], 3.2, skin, lw=1)

    leg(legs[1], shade(ROBE_DK, 0.85))       # chân xa
    arm(p["armB"], shade(ROBE, 0.8), sh)     # tay xa
    n = (math.cos(lean), math.sin(lean))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 10 * n[0], sh[1] + 10 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])]
    _poly(ctx, torso, ROBE)
    _poly(ctx, [(hip[0] + 3, hip[1] - 8), (hip[0] + 13, hip[1] - 9), (hip[0] + 14, hip[1] + 10),
                (hip[0] + 4, hip[1] + 10)], shade(ROBE, 0.80), outline=False)   # bóng phải
    _poly(ctx, [(hip[0] - 14, hip[1] - 1), (hip[0] + 14, hip[1] - 1), (hip[0] + 16, hip[1] + 24),
                (hip[0] - 16, hip[1] + 24)], ROBE_DK, lw=1.5)                   # vạt áo
    _seg(ctx, (hip[0] - 13, hip[1] - 1), (hip[0] + 13, hip[1] - 1), 3, trim, outline=False)
    cl = (sh[0] - 8 * n[0] + 4 * n[1], sh[1] - 8 * n[1] - 4 * n[0])
    cr = (sh[0] + 8 * n[0] + 4 * n[1], sh[1] + 8 * n[1] - 4 * n[0])
    _seg(ctx, cl, (sh[0] + 2 * n[0], sh[1] + 12), 1.8, trim, outline=False)   # cổ áo chữ V vàng
    _seg(ctx, cr, (sh[0] + 2 * n[0], sh[1] + 12), 1.8, trim, outline=False)
    leg(legs[0], ROBE_DK)                    # chân gần
    _limb(ctx, sh, (sh[0] + 2, sh[1] - 6), 6, shade(skin, 0.9))   # cổ
    ctx.save(); ctx.translate(hd[0], hd[1]); ctx.rotate(lean * 0.25)
    _head(ctx, skin, trim, expr, mouth, ph)
    ctx.restore()
    arm(p["armF"], ROBE, sh)                 # tay gần


# ---------------------------------------------------------------- ngựa
def _horse(ctx, ph, run, bob, trim, gait):
    amp = 30 if run else 14
    s = math.sin(TAU * ph)
    # bốn chân theo nhịp: chéo (trước-phải + sau-trái) đồng pha
    def legpair(xs, col, offs):
        for x, off in zip(xs, offs):
            a = amp * math.sin(TAU * (ph + off))
            top = (x, -74 - bob)
            k = _pt(top, a, 34)
            f = _pt(k, a * 0.35 - (6 if a > 0 else 0), 30)
            _limb(ctx, top, k, 9, col); _limb(ctx, k, f, 6, col)
            _poly(ctx, [(f[0] - 3, f[1] + 1), (f[0] + 5, f[1] + 1), (f[0] + 4, f[1] + 5), (f[0] - 2, f[1] + 5)],
                  (0.08, 0.05, 0.04), lw=0.8)
    legpair((-38, 50), HORSE_DK, (0.5, 0.0))
    ctx.move_to(-70, -92 - bob)                            # đuôi
    ctx.curve_to(-95, -80, -98, -50 + 6 * s, -92, -40 + 6 * s)
    ctx.set_line_width(7); _c(ctx, (0.1, 0.07, 0.05)); ctx.stroke()
    ctx.save(); ctx.translate(-5, -90 - bob); ctx.scale(1.0, 0.42)
    ctx.arc(0, 0, 68, 0, TAU); ctx.restore()
    _c(ctx, HORSE); ctx.fill_preserve(); ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    _ellipse(ctx, -4, -80 - bob, 52, 8, HORSE_DK, a=0.45)  # bóng bụng (ánh sáng từ trên)
    nod = 4 * s if run else 0
    _poly(ctx, [(38, -104 - bob), (60, -146 - bob + nod), (76, -140 - bob + nod), (62, -90 - bob)], HORSE)  # cổ
    _poly(ctx, [(60, -150 - bob + nod), (94, -128 - bob + nod), (98, -117 - bob + nod),
                (70, -120 - bob + nod), (58, -128 - bob + nod)], HORSE)                              # đầu
    _poly(ctx, [(94, -128 - bob + nod), (100, -122 - bob + nod), (95, -116 - bob + nod)], HORSE_DK, lw=1)  # mõm
    _seg(ctx, (58, -150 - bob + nod), (38, -106 - bob), 6, (0.1, 0.07, 0.05), outline=False)  # bờm
    _circle(ctx, 80, -137 - bob + nod, 1.8, (0, 0, 0), outline=False)                       # mắt
    legpair((-48, 40), HORSE, (0.0, 0.5))
    _poly(ctx, [(-30, -112 - bob), (24, -112 - bob), (20, -96 - bob), (-26, -96 - bob)], ROBE_DK, lw=1.5)  # thảm yên
    _seg(ctx, (-28, -97 - bob), (22, -97 - bob), 2.5, trim, outline=False)


# ---------------------------------------------------------------- bán thân
def _bust(ctx, skin, trim, expr, mouth, ph):
    s = math.sin(TAU * ph) * 1.2
    _poly(ctx, [(-58, 60), (-56, -14), (-30, -26), (30, -26), (56, -14), (58, 60)], ROBE)
    _poly(ctx, [(30, -26), (56, -14), (58, 60), (18, 60)], shade(ROBE, 0.8), outline=False)  # bóng phải
    _poly(ctx, [(-22, -26), (22, -26), (0, 10)], shade(ROBE, 1.1), lw=1.2)                   # cổ áo
    _seg(ctx, (-22, -26), (0, 10), 2, trim, outline=False)
    _seg(ctx, (22, -26), (0, 10), 2, trim, outline=False)
    _poly(ctx, [(-12, -30), (12, -30), (12, -14), (-12, -14)], shade(skin, 0.88))           # cổ
    ctx.save()
    ctx.translate(0, -40 + s * 0.3); ctx.scale(2.8, 2.8)
    _head(ctx, skin, trim, expr, mouth, ph)
    ctx.restore()


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    ctx.save()
    if view == "bust":
        _bust(ctx, skin, trim, expr, mouth, ph)
    else:
        p = _pose(anim, ph)
        if p["mounted"]:
            _ellipse(ctx, 6, 1, 92, 7, (0, 0, 0), 0.28)           # bóng dưới ngựa
            _horse(ctx, ph, anim in ("run", "attack"), p["bob"], trim, p["gait"])
        else:
            _ellipse(ctx, 6, 1, 30, 5, (0, 0, 0), 0.28)
        ctx.save()
        if p["rot"]:
            ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
        _human(ctx, p, ph, expr, mouth, skin, trim)
        ctx.restore()
    ctx.restore()
