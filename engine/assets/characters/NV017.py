# -*- coding: utf-8 -*-
"""NV017 Thánh Thiên - nữ tướng khởi nghĩa (năm 40-41), áo tím, mũ trụ nhỏ, cầm giáo, cưỡi ngựa.
Vẽ thuần cairo. Quay mặt sang phải (toàn thân), cận cảnh nhìn thẳng (bust)."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV017", "ten": "Thánh Thiên", "height": 1.0}

TAU = math.tau
ROBE = hex2rgb("#8E44AD")
HAIR = (0.08, 0.06, 0.05)
DARK_MOUTH = (0.25, 0.07, 0.07)
LIP = (0.62, 0.28, 0.25)
WOOD = (0.45, 0.30, 0.15)
IRON = (0.80, 0.80, 0.83)
METAL = (0.60, 0.62, 0.66)
WHITE = (1.0, 0.98, 0.94)
TEETH = (1.0, 0.97, 0.90)
TRIM_RED = (0.90, 0.22, 0.20)

# biểu cảm: độ mở mắt, độ nghiêng mí, độ nghiêng lông mày, lông mày nâng, khóe miệng
_OPEN = {"neutral": 1.0, "angry": 0.6, "determined": 0.7, "sad": 0.85,
         "shout": 1.3, "smile": 0.2, "fear": 1.35}
_LID = {"angry": 0.9, "determined": 0.5, "sad": -0.9, "fear": -0.3, "smile": 0.0}
_BROW = {"angry": 1.6, "determined": 0.9, "sad": -1.6, "shout": -0.6, "fear": -1.0}
_LIFT = {"fear": -1.2, "shout": -1.0, "sad": -0.3}
_CORNER = {"smile": 1.0, "fear": -0.4, "sad": -1.0, "angry": -0.6, "determined": -0.2}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=1.4):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _shadow(ctx, w, mounted):
    """bóng đổ tiếp xúc dưới chân: lõi đậm, quầng mờ; lệch về phải theo nguồn sáng trái-trên."""
    for k, a in ((1.0, 0.16), (0.75, 0.22)):
        ctx.save()
        ctx.translate(6, 0)
        ctx.scale(w * k, 6 * k)
        ctx.arc(0, 0, 1, 0, TAU)
        ctx.restore()
        _c(ctx, (0.0, 0.0, 0.0), a)
        ctx.fill()


# ---------------------------------------------------------------- mặt và đầu
def _eyes(ctx, expr, front):
    """mắt có lòng trắng, tròng, mí trên và lông mày; tâm đầu (0,0), bán kính ~10."""
    eyes = [(-3.4, 1), (3.4, -1)] if front else [(3.0, 1)]
    open_k = _OPEN.get(expr, 1.0)
    slant = _LID.get(expr, 0.0)
    tilt = _BROW.get(expr, 0.0)
    lift = _LIFT.get(expr, 0.0)
    brow_w = 1.2 if expr == "determined" else 0.85
    for ex, inner in eyes:
        ey = 0.6
        ox, ix = ex - 1.6 * inner, ex + 1.6 * inner
        if expr == "smile":
            ctx.new_path()
            ctx.arc(ex, ey + 0.5, 1.3, math.pi * 1.1, math.pi * 1.9)
            ctx.set_line_width(0.8)
            _c(ctx, HAIR)
            ctx.stroke()
        else:
            _ell(ctx, ex, ey, 1.7, 1.4 * open_k, WHITE, outline=False)
            _ell(ctx, ex + 0.2 * inner, ey + 0.2, 0.9, 1.0 * open_k, HAIR, outline=False)
            _circle(ctx, ex + 0.5, ey - 0.4, 0.3, WHITE, outline=False)
            # mí trên đậm
            _seg(ctx, (ox, ey - 1.1 * open_k), (ix, ey - 1.1 * open_k + slant * 0.8 * inner), 0.9, HAIR, outline=False)
        by = -2.0 + lift
        _seg(ctx, (ox, by), (ix, by + tilt * inner), brow_w, HAIR, outline=False)


def _mouth(ctx, code, expr, mx, my, s):
    """khẩu hình tiếng Việt: X ngậm, A, E, I, O, U, F. s = độ phóng đại."""
    k = 1.35 if expr == "shout" else 1.0
    if code == "A":
        _ell(ctx, mx, my, 2.0 * s, 2.6 * k * s, DARK_MOUTH, outline=False)
        _seg(ctx, (mx - 1.2 * s, my - 1.6 * s), (mx + 1.2 * s, my - 1.6 * s), 0.7 * s, TEETH, outline=False)
    elif code == "E":
        _ell(ctx, mx, my, 2.6 * s, 1.5 * k * s, DARK_MOUTH, outline=False)
        _seg(ctx, (mx - 2 * s, my - 0.8 * s), (mx + 2 * s, my - 0.8 * s), 0.6 * s, TEETH, outline=False)
    elif code == "I":
        _ell(ctx, mx, my, 3.0 * s, 0.9 * k * s, DARK_MOUTH, outline=False)
    elif code == "O":
        _ell(ctx, mx, my, 1.4 * s, 1.9 * k * s, LIP, lw=0.7)
        _ell(ctx, mx, my, 0.9 * s, 1.4 * k * s, DARK_MOUTH, outline=False)
    elif code == "U":
        _ell(ctx, mx + 0.8 * s, my, 1.3 * s, 1.3 * k * s, LIP, lw=0.6)
        _ell(ctx, mx + 0.8 * s, my, 0.7 * s, 0.8 * k * s, DARK_MOUTH, outline=False)
    elif code == "F":
        _poly(ctx, [(mx - 2 * s, my - 1.0 * s), (mx + 2 * s, my - 1.0 * s),
                    (mx + 2 * s, my + 0.1 * s), (mx - 2 * s, my + 0.1 * s)], TEETH, outline=False)
        _ell(ctx, mx, my + 1.0 * s, 2.0 * s, 0.7 * s, LIP, outline=False)
    else:  # X: ngậm môi (m, b, p)
        _seg(ctx, (mx - 2.2 * s, my), (mx + 2.2 * s, my), 1.0 * s, DARK_MOUTH, outline=False)
        _seg(ctx, (mx - 2.2 * s, my - 0.5 * s), (mx + 2.2 * s, my - 0.5 * s), 0.6 * s, LIP, outline=False)
    c = _CORNER.get(expr, 0.0)
    if c and code in ("X", "I", "E"):
        _seg(ctx, (mx - 2.4 * s, my), (mx - 3.0 * s, my - 1.0 * c * s), 0.7 * s, DARK_MOUTH, outline=False)
        _seg(ctx, (mx + 2.4 * s, my), (mx + 3.0 * s, my - 1.0 * c * s), 0.7 * s, DARK_MOUTH, outline=False)


def _head(ctx, skin, expr, mouth, front, s=1.0):
    """đầu: tóc búi đuôi ngựa sau gáy, khối mặt có tối-sáng, mũ trụ nhỏ viền đỏ."""
    # búi tóc sau gáy (tách khỏi má)
    _circle(ctx, -9.5, -4.5, 4.2, HAIR, lw=0.8)
    _poly(ctx, [(-7, -6), (-12, -2), (-14, 6), (-9, 3)], HAIR, lw=0.7)
    # khối mặt: bóng tối phải, sáng trái-trên
    _ell(ctx, 0, 0.5, 9.4, 9.8, shade(skin, 0.80), lw=1.1)
    _ell(ctx, -1.0, -0.2, 8.4, 8.9, skin, lw=0.0)
    _ell(ctx, -3.5, -3.5, 3.2, 2.2, mix(skin, WHITE, 0.35), outline=False)
    # tóc mai và viền trán dưới mũ
    _seg(ctx, (-8.2, -4.0), (-7.6, 1.5), 2.4, HAIR, outline=False)
    _eyes(ctx, expr, front)
    # má hồng
    _ell(ctx, 4.8, 3.6, 1.7, 1.1, mix(skin, (0.9, 0.35, 0.3), 0.4), outline=False)
    # mũi: nét khối sáng/tối
    if front:
        _seg(ctx, (0.6, 1.0), (1.2, 3.4), 0.7, shade(skin, 0.6), outline=False)
        _seg(ctx, (0.2, 3.6), (1.6, 3.6), 0.6, shade(skin, 0.6), outline=False)
    else:
        _seg(ctx, (8.6, 0.2), (10.0, 3.2), 0.8, shade(skin, 0.65), outline=False)
    mx, my = (0.0, 5.6) if front else (6.2, 4.6)
    _mouth(ctx, mouth, expr, mx, my, 1.0)
    # mũ trụ nhỏ: thân thép, gờ, viền đỏ và lông chim đỏ (vừa đầu, không che trán)
    ctx.arc(0, -4.5, 10.0, math.pi, TAU)
    ctx.close_path()
    _c(ctx, METAL)
    ctx.fill_preserve()
    ctx.set_line_width(1.3)
    _c(ctx, OUTLINE)
    ctx.stroke()
    _seg(ctx, (0, -14.0), (0, -5.0), 0.9, shade(METAL, 0.6), outline=False)
    _seg(ctx, (-7, -10), (-3, -13), 0.8, (0.92, 0.92, 0.96), outline=False)
    _poly(ctx, [(-10.8, -5.6), (10.8, -5.6), (9.8, -3.8), (-10.2, -3.8)], TRIM_RED, lw=0.8)
    _seg(ctx, (0, -14.0), (-4.0, -20.5), 2.2, TRIM_RED)


# ---------------------------------------------------------------- ngựa
def _horse(ctx, kit, anim, ph):
    coat = (0.82, 0.80, 0.76)
    dark = shade(coat, 0.68)
    mane = (0.25, 0.22, 0.20)
    run = anim in ("run", "attack")
    s = math.sin(TAU * ph)
    bob = (5 if run else 2) * abs(s)
    amp = 30 if run else 14
    top_y = -78 - bob

    def leg(x, off, col):
        a = amp * math.sin(TAU * (ph + off))
        top = (x, top_y)
        k = _pt(top, a, 30)
        f = _pt(k, -a * 0.3, 28)
        _seg(ctx, top, k, 9, col)           # đùi/cẳng liền khối
        _seg(ctx, k, f, 6.5, col)
        _ell(ctx, f[0] + 2, f[1] + 1.5, 4, 2.2, (0.12, 0.09, 0.07), outline=False)

    leg(-42, 0.0, dark)                      # chân xa
    leg(36, 0.25, dark)
    # đuôi
    ctx.move_to(-58, -104 - bob)
    ctx.curve_to(-86, -98, -92, -72 + 4 * s, -84, -50 + 4 * s)
    ctx.set_line_width(7)
    _c(ctx, mane)
    ctx.stroke()
    # cổ (nối thân với đầu, đặt trước thân)
    _poly(ctx, [(30, -110 - bob), (50, -146 - bob), (66, -140 - bob), (52, -100 - bob)], coat, lw=1.6)
    _seg(ctx, (50, -144 - bob), (33, -106 - bob), 5, mane, outline=False)
    # thân
    _ell(ctx, -4, -96 - bob, 62, 24, coat, lw=1.8)
    _ell(ctx, -20, -104 - bob, 30, 9, mix(coat, WHITE, 0.3), outline=False)
    # đầu ngựa: dạng thuôn, mõm và tai
    _poly(ctx, [(58, -150 - bob), (90, -128 - bob), (88, -116 - bob), (62, -124 - bob)], coat, lw=1.5)
    _poly(ctx, [(60, -150 - bob), (64, -160 - bob), (70, -150 - bob)], coat, lw=1.0)
    _circle(ctx, 70, -136 - bob, 1.4, (0.05, 0.03, 0.02), outline=False)
    # yên và vải lót (mau_co trong kit)
    _poly(ctx, [(-26, -122 - bob), (18, -122 - bob), (20, -100 - bob), (-28, -100 - bob)],
          hex2rgb(kit.get("mau_co", "#C62828")), lw=1.4)
    _seg(ctx, (-27, -101 - bob), (19, -101 - bob), 2.5, hex2rgb(kit.get("mau_vien", "#E53935")), outline=False)
    leg(-28, 0.5, coat)                      # chân gần
    leg(44, 0.75, coat)


# ---------------------------------------------------------------- người
def _spear(ctx, hand, d, kit):
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    back = (hand[0] - d[0] * 36, hand[1] - d[1] * 36)
    tip = (hand[0] + d[0] * 112, hand[1] + d[1] * 112)
    _seg(ctx, back, tip, 3, WOOD)
    n = (-d[1], d[0])
    base = (tip[0] - d[0] * 14, tip[1] - d[1] * 14)
    _poly(ctx, [(tip[0] + d[0] * 12, tip[1] + d[1] * 12),
                (base[0] + n[0] * 4, base[1] + n[1] * 4),
                (base[0] - n[0] * 4, base[1] - n[1] * 4)], IRON, lw=1.2)
    t0 = (base[0] - d[0] * 2, base[1] - d[1] * 2)
    _seg(ctx, t0, (t0[0] - d[0] * 10 + n[0] * 4, t0[1] - d[1] * 10 + n[1] * 4), 2.6, trim)


def _figure(ctx, kit, p, hip, mounted, anim, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    armor = hex2rgb(kit.get("mau_giap", "#6D4C41"))
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    pants = shade(ROBE, 0.55)
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 13)

    def leg(lg, col):
        if mounted:
            k = (hip[0] + 14, hip[1] + 14)       # đùi gập trên lưng ngựa
            f = (hip[0] + 24, hip[1] + 34)       # cẳng xuống hông ngựa
        else:
            k = _pt(hip, lg[0], 25)
            f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col)
        _seg(ctx, k, f, 7.5, col)
        _ell(ctx, f[0] + 3, f[1] + 1, 4.5, 2.2, (0.15, 0.10, 0.07), outline=False)

    def arm(a, col):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 7, col)
        _seg(ctx, e, h, 6, col)
        _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
        return h, a[0] + a[1]

    hB, aB = arm(p["armB"], shade(ROBE, 0.78))
    if anim == "attack":
        r = math.radians(aB + 4)
        d = (math.sin(r), math.cos(r))
    else:
        d = (0.22, -0.975)
    _spear(ctx, hB, d, kit)
    leg(p["legB"], shade(pants, 0.85))
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, ROBE)
    # sáng bên trái thân, tối bên phải thân (nguồn sáng trái-trên)
    _poly(ctx, [torso[3], torso[0], (torso[0][0] + 4 * n[0], torso[0][1] + 4 * n[1]),
                (torso[3][0] + 4 * n[0], torso[3][1] + 4 * n[1])], mix(ROBE, WHITE, 0.2), outline=False)
    _poly(ctx, [torso[1], torso[2], (torso[2][0] - 4 * n[0], torso[2][1] - 4 * n[1]),
                (torso[1][0] - 4 * n[0], torso[1][1] - 4 * n[1])], shade(ROBE, 0.7), outline=False)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 9 * n[0] - 4 * n[1], mid[1] - 9 * n[1] + 4 * n[0]),
            (mid[0] + 9 * n[0] - 4 * n[1], mid[1] + 9 * n[1] + 4 * n[0]),
            (sh[0] + 8 * n[0] + 2 * n[1], sh[1] + 8 * n[1]), (sh[0] - 8 * n[0], sh[1] - 8 * n[1])]
    _poly(ctx, vest, armor, lw=1.4)
    _seg(ctx, vest[3], vest[2], 1.2, trim, outline=False)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2),
                (hip[0] + 15, hip[1] + 16), (hip[0] - 15, hip[1] + 16)], shade(ROBE, 0.92), lw=1.4)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 2.6, trim, outline=False)
    leg(p["legF"], pants)
    ctx.save()
    ctx.translate(head[0], head[1])
    _head(ctx, skin, expr, mouth, front=False)
    ctx.restore()
    arm(p["armF"], ROBE)


def _full(ctx, kit, anim, ph, expr, mouth):
    dead = anim in ("die", "dead")
    p = pose(anim, ph, "thrust")
    mounted = not dead
    s = math.sin(TAU * ph)
    hb = ((5 if anim in ("run", "attack") else 2) * abs(s)) if mounted else 0.0
    _shadow(ctx, 62 if mounted else 36, mounted)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    if mounted:
        _horse(ctx, kit, anim, ph)
        hip = (-4, -122 - hb)
    else:
        hip = (0, -50 - p["bob"])
    _figure(ctx, kit, p, hip, mounted, anim, ph, expr, mouth)
    ctx.restore()


def _bust(ctx, kit, expr, mouth, ph):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    armor = hex2rgb(kit.get("mau_giap", "#6D4C41"))
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    # cán giáo nối với bàn tay phải (phía sau vai)
    _seg(ctx, (-30, 30), (-84, -152), 4, WOOD)
    _poly(ctx, [(-84, -166), (-91, -143), (-77, -143)], IRON, lw=1.2)
    _seg(ctx, (-82, -143), (-76, -134), 3, trim)
    # vai và thân (nguồn sáng trái, tối phải)
    _poly(ctx, [(-44, -26), (44, -26), (54, 46), (-54, 46)], ROBE, lw=2.0)
    _poly(ctx, [(-44, -26), (-16, -26), (-20, 46), (-54, 46)], mix(ROBE, WHITE, 0.16), outline=False)
    _poly(ctx, [(20, -26), (44, -26), (54, 46), (26, 46)], shade(ROBE, 0.72), outline=False)
    # cánh tay trái (gần) buông xuống và cầm cán giáo
    _poly(ctx, [(-54, -20), (-40, -22), (-38, 30), (-50, 34)], ROBE, lw=1.6)
    _circle(ctx, -46, 36, 4.2, skin, lw=1.2)
    # cổ
    _poly(ctx, [(-9, -34), (9, -34), (10, -20), (-10, -20)], skin, lw=1.2)
    _poly(ctx, [(-9, -34), (-3, -34), (-4, -22), (-10, -22)], shade(skin, 0.9), outline=False)
    # giáp ngực và viền đỏ
    _poly(ctx, [(-26, -20), (26, -20), (22, 30), (-22, 30)], armor, lw=1.6)
    _seg(ctx, (-26, -20), (-22, 30), 1.8, trim, outline=False)
    _seg(ctx, (26, -20), (22, 30), 1.8, trim, outline=False)
    _poly(ctx, [(-14, -26), (14, -26), (0, -6)], trim, lw=1.0)
    ctx.save()
    ctx.translate(0, -60)
    ctx.scale(3.2, 3.2)
    _head(ctx, skin, expr, mouth, front=True, s=1.0)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở chạm đất, quay mặt sang phải, 100 = 1,8 m.
       anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
       view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao ~60 đơn vị.
       expr: neutral | angry | determined | sad | shout | smile | fear
       mouth: X | A | E | I | O | U | F."""
    ph = ph % 1.0
    if view == "bust":
        _bust(ctx, kit, expr, mouth, ph)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
