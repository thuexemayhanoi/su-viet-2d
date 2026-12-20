# -*- coding: utf-8 -*-
"""NV179 Sầm Nghi Đống, Tri phủ Điền Châu (Thanh), Tết Kỷ Dậu 1789.
Cutout 2D bằng cairo. view="full": gốc ở điểm chạm đất, quay mặt sang phải.
view="bust": cận cảnh nửa người, gốc giữa ngực. Nguồn sáng: trên-trái (nắng sớm)."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

TAU = math.tau
META = {"id": "NV179", "ten": "Sầm Nghi Đống", "height": 1.0}
CHAR = hex2rgb("#2E4053")
HAIR = (0.08, 0.06, 0.05)
IRON = (0.78, 0.80, 0.82)
LIGHT = (1.0, 0.96, 0.85)

BROW = {"neutral": (0.0, 0.0), "angry": (-0.4, 2.8), "determined": (0.0, 1.6),
        "sad": (1.8, -1.8), "shout": (-2.4, -2.4), "smile": (-0.8, -0.8), "fear": (-2.8, -2.8)}
MOUTH_CURVE = {"neutral": 0.0, "angry": 0.8, "determined": 0.3, "sad": 1.2,
               "shout": 0.3, "smile": -1.2, "fear": 0.5}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, outline=True, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb, a)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(0.5); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _ground(ctx, w, x=0.0, a=0.3):
    """Bóng đổ dưới chân, lệch về phía phải (đối diện nguồn sáng)."""
    ctx.save(); ctx.translate(x + 0.08 * w, 0); ctx.scale(w, 6)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, (0.05, 0.04, 0.03), a); ctx.fill()


def _mouth(ctx, mx, my, mouth, expr, skin):
    """Khẩu hình tiếng Việt: X, A, E, I, O, U, F — phóng to 1,25 lần để đọc ở cỡ nhỏ."""
    ctx.save(); ctx.translate(mx, my); ctx.scale(1.25, 1.25); ctx.translate(-mx, -my)
    curve = MOUTH_CURVE.get(expr, 0.0)
    shout = 1.3 if expr == "shout" else 1.0
    dark = (0.25, 0.04, 0.05)
    lip = mix(skin, (0.7, 0.2, 0.2), 0.55)
    teeth = (0.98, 0.96, 0.9)
    if mouth == "A":
        _ell(ctx, mx, my, 2.9, 2.7 * shout, dark)
        _poly(ctx, [(mx - 2.3, my - 2.1), (mx + 2.3, my - 2.1), (mx + 1.9, my - 0.5), (mx - 1.9, my - 0.5)],
              teeth, outline=False)
        _ell(ctx, mx, my + 1.4 * shout, 1.5, 0.8, (0.75, 0.3, 0.3), outline=False)
    elif mouth == "E":
        _ell(ctx, mx, my, 3.4, 1.4 * shout, dark)
        _poly(ctx, [(mx - 2.8, my - 1.2), (mx + 2.8, my - 1.2), (mx + 2.8, my - 0.1), (mx - 2.8, my - 0.1)],
              teeth, outline=False)
        _seg(ctx, (mx - 3.4, my), (mx + 3.4, my), 0.7, lip, outline=False)
    elif mouth == "I":
        _ell(ctx, mx, my + curve * 0.2, 3.8, 0.9 * shout, dark)
        _poly(ctx, [(mx - 3.0, my - 0.7), (mx + 3.0, my - 0.7), (mx + 3.0, my + 0.1), (mx - 3.0, my + 0.1)],
              teeth, outline=False)
        for s in (-1, 1):
            _seg(ctx, (mx + s * 3.8, my - 0.4), (mx + s * 4.5, my - 1.5 - curve * 0.3), 0.9, HAIR, outline=False)
    elif mouth == "O":
        _ell(ctx, mx, my, 2.3, 2.6 * shout, lip)
        _ell(ctx, mx, my, 1.4, 1.9 * shout, dark, outline=False)
    elif mouth == "U":
        _ell(ctx, mx + 0.5, my, 1.8, 1.8 * shout, lip)
        _ell(ctx, mx + 0.5, my, 0.8, 0.8 * shout, dark, outline=False)
    elif mouth == "F":
        _ell(ctx, mx, my + 1.0, 2.5, 0.9 * shout, lip)
        _poly(ctx, [(mx - 2.2, my - 1.5), (mx + 2.2, my - 1.5), (mx + 2.2, my + 0.3), (mx - 2.2, my + 0.3)],
              teeth, outline=False)
    else:  # X: môi ngậm
        ctx.new_path()
        ctx.move_to(mx - 2.8, my + curve * 0.6)
        ctx.curve_to(mx - 0.9, my - 0.5, mx + 0.9, my - 0.5, mx + 2.8, my + curve * 0.6)
        ctx.set_line_width(1.7); _c(ctx, HAIR); ctx.stroke()
    ctx.restore()


def _head(ctx, kit, expr, mouth):
    """Đầu quanh tâm (0,0), bán kính 9,5. Mặt nhìn 3/4 sang phải."""
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    r = 9.5
    _ell(ctx, -1.0, 1.2, 2.2, 2.8, shade(skin, 0.82))
    jaw = [(-7.5, 3.0), (-2.5, 8.2), (3.5, 8.4), (7.4, 5.0), (8.6, 0.0), (6.5, -4.5), (-7.5, -6.0)]
    _poly(ctx, jaw, skin)
    _circle(ctx, 0, 0, r * 0.98, skin, outline=False)
    # mặt tối bên phải-dưới (đối diện nguồn sáng), vệt sáng trán/gò má trái
    _ell(ctx, 5.2, 4.0, 4.2, 3.6, shade(skin, 0.86), outline=False, a=0.55)
    ctx.new_path(); ctx.arc(-1.5, -2.5, 5.0, math.pi * 1.1, math.pi * 1.55)
    ctx.set_line_width(1.6); _c(ctx, mix(skin, LIGHT, 0.45), 0.9); ctx.stroke()
    if expr == "smile":
        _ell(ctx, 4.0, 3.2, 1.8, 1.1, (0.9, 0.45, 0.4), outline=False, a=0.5)
    # tóc + bím
    ctx.new_path(); ctx.arc(0, 0, r - 0.3, math.pi * 0.85, math.pi * 1.6)
    ctx.line_to(2.0, -5.0); ctx.close_path(); _c(ctx, HAIR); ctx.fill()
    _seg(ctx, (-8.5, -3.0), (-12.5, 6.0), 3.0, HAIR)
    _seg(ctx, (-12.5, 6.0), (-13.5, 19.0), 2.6, HAIR)
    # mũ quan
    _poly(ctx, [(-7.0, -5.5), (6.0, -5.5), (4.2, -10.5), (-5.0, -10.5)], (0.12, 0.12, 0.14), lw=1.2)
    _poly(ctx, [(-8.0, -5.0), (7.0, -5.0), (7.0, -3.8), (-8.0, -3.8)], (0.08, 0.08, 0.1), lw=1.0)
    _seg(ctx, (-5.5, -9.5), (-2.0, -9.5), 1.0, (0.35, 0.35, 0.4), outline=False)
    _circle(ctx, 0.5, -11.4, 1.5, (0.8, 0.1, 0.1), lw=0.6)
    # lông mày dày
    lo, ro = BROW.get(expr, BROW["neutral"])
    _seg(ctx, (0.0, -3.8 + lo), (7.4, -3.8 + ro), 2.2, HAIR, outline=False)
    # mắt to
    for ex, ey in ((2.0, -0.8), (5.5, -1.1)):
        if expr == "smile":
            ctx.new_path(); ctx.arc(ex, ey + 0.8, 1.7, math.pi * 1.1, math.pi * 1.9)
            ctx.set_line_width(1.4); _c(ctx, HAIR); ctx.stroke()
        elif expr == "fear":
            _circle(ctx, ex, ey - 0.2, 2.4, (0.98, 0.96, 0.93), lw=0.7)
            _circle(ctx, ex + 0.1, ey - 0.2, 1.1, HAIR, outline=False)
        elif expr == "shout":
            _circle(ctx, ex, ey, 2.0, (0.98, 0.96, 0.93), lw=0.8)
            _circle(ctx, ex + 0.2, ey, 1.0, HAIR, outline=False)
        else:
            _ell(ctx, ex, ey, 1.8, 1.4, (0.98, 0.96, 0.93), outline=False)
            _circle(ctx, ex + 0.3, ey, 1.05, HAIR, outline=False)
            lid = 1.5 if expr in ("angry", "determined") else (-0.6 if expr == "sad" else 0.0)
            _seg(ctx, (ex - 2.1, ey - 1.3), (ex + 2.1, ey - 1.3 + lid), 1.2, HAIR, outline=False)
    # mũi
    _seg(ctx, (6.4, -1.6), (8.8, 1.2), 1.3, shade(skin, 0.75), outline=False)
    _ell(ctx, 8.0, 1.8, 1.2, 0.9, shade(skin, 0.65), outline=False)
    # ria mép và râu cằm
    _seg(ctx, (5.4, 2.4), (9.0, 2.5), 1.1, HAIR, outline=False)
    _poly(ctx, [(4.4, 7.6), (7.8, 7.4), (6.4, 9.6), (4.6, 9.0)], HAIR, outline=False)
    _mouth(ctx, 6.6, 5.0, mouth, expr, skin)
    ctx.new_path(); ctx.arc(0, 0, r - 0.4, -0.25, 1.1); ctx.set_line_width(0.9)
    _c(ctx, shade(skin, 0.6)); ctx.stroke()


def _badge(ctx, x, y, vien):
    _poly(ctx, [(x - 3.5, y - 2.5), (x + 3.5, y - 2.5), (x + 3.5, y + 3.5), (x - 3.5, y + 3.5)], vien, lw=0.8)
    _poly(ctx, [(x - 1.6, y - 0.8), (x + 1.6, y - 0.8), (x + 1.6, y + 1.8), (x - 1.6, y + 1.8)], (0.8, 0.1, 0.1), outline=False)


def _torso(ctx, hip, sh, n, vien, ao):
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, shade(ao, 0.9))
    vest = [(hip[0] - 9 * n[0] + 1, hip[1] - 9 * n[1]), (hip[0] + 9 * n[0] - 2, hip[1] + 9 * n[1]),
            (sh[0] + 8 * n[0], sh[1] + 8 * n[1] - 1), (sh[0] - 8 * n[0], sh[1] - 8 * n[1] - 1)]
    _poly(ctx, vest, CHAR, lw=1.3)
    _seg(ctx, (vest[3][0] + 2.5, vest[3][1] + 3), (vest[0][0] + 2.5, vest[0][1] + 2), 3.0,
         mix(CHAR, LIGHT, 0.22), outline=False)
    _seg(ctx, (vest[1][0] - 2.2, vest[1][1] + 2), (vest[2][0] - 2.2, vest[2][1] + 2), 3.0,
         shade(CHAR, 0.5), outline=False)
    _seg(ctx, (sh[0] + 2 * n[0] - 3, sh[1] - 9), (sh[0] + 6 * n[0], sh[1] - 4), 2.4,
         shade(CHAR, 0.5), outline=False)
    _seg(ctx, (sh[0] - 8 * n[0], sh[1] - 8 * n[1] - 1), (sh[0] + 8 * n[0], sh[1] + 8 * n[1] - 1), 1.6, vien, outline=False)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    _badge(ctx, mid[0] + 4 * n[0], mid[1] + 4 * n[1], vien)
    return mid


def _horse(ctx, kit, ph, run=False, tint=1.0):
    """Ngựa nâu sẫm, yên lót màu cờ; gốc ở điểm chạm đất giữa thân."""
    coat = shade((0.38, 0.26, 0.17), tint)
    dark = shade(coat, 0.68)
    cloth = hex2rgb(kit.get("mau_co", "#FFEB3B"))
    s = math.sin(TAU * ph)
    bob = (5 if run else 1.5) * abs(s)
    amp = 34 if run else 16

    def legs(xs, col, offs, hl):
        for x, off in zip(xs, offs):
            a = amp * math.sin(TAU * (ph + off))
            top = (x, -70 - bob); k = _pt(top, a, 36); f = _pt(k, a - (28 if a > 0 else 4), 34)
            _seg(ctx, top, k, 9, col); _seg(ctx, k, f, 6, col)
            if hl:
                _seg(ctx, (top[0] - 2, top[1] + 2), (k[0] - 2, k[1]), 2, mix(col, LIGHT, 0.2), outline=False)
            _seg(ctx, (f[0] - 3, f[1] - 1), (f[0] + 3, f[1] - 1), 5, (0.12, 0.09, 0.07), outline=False)

    legs((-48, 40), dark, (0.5, 0.0), False)
    ctx.move_to(-70, -92 - bob); ctx.curve_to(-95, -80, -98, -50 + 6 * s, -92, -40 + 6 * s)
    ctx.set_line_width(7); _c(ctx, HAIR); ctx.stroke()
    ctx.save(); ctx.translate(-5, -88 - bob); ctx.scale(1.0, 0.45); ctx.arc(0, 0, 68, 0, TAU); ctx.restore()
    _c(ctx, coat); ctx.fill_preserve(); ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    # bụng tối (dưới), lưng sáng (trên)
    _ell(ctx, 0, -70 - bob, 52, 6, dark, outline=False, a=0.7)
    _ell(ctx, -5, -98 - bob, 48, 5.5, mix(coat, LIGHT, 0.3), outline=False, a=0.8)
    nod = 4 * s if run else 0
    _poly(ctx, [(40, -100 - bob), (62, -142 - bob + nod), (80, -136 - bob + nod), (62, -86 - bob)], coat)
    _poly(ctx, [(62, -146 - bob + nod), (96, -126 - bob + nod), (94, -114 - bob + nod), (66, -124 - bob + nod)], coat)
    _poly(ctx, [(62, -146 - bob + nod), (66, -156 - bob + nod), (72, -144 - bob + nod)], dark, lw=1.2)
    _seg(ctx, (60, -144 - bob + nod), (36, -102 - bob), 6, HAIR, outline=False)
    _seg(ctx, (66, -118 - bob + nod), (76, -88 - bob), 3, shade(coat, 0.75), outline=False)
    _circle(ctx, 76, -134 - bob + nod, 2.2, (0.02, 0.02, 0.02), outline=False)
    _circle(ctx, 92, -119 - bob + nod, 1.2, (0.05, 0.03, 0.03), outline=False)
    legs((-38, 50), coat, (0.0, 0.5), True)
    _poly(ctx, [(-28, -108 - bob), (22, -108 - bob), (18, -94 - bob), (-24, -94 - bob)], cloth, lw=1.2)
    _seg(ctx, (14, -106 - bob), (17, -95 - bob), 4, shade(cloth, 0.7), outline=False)


def _figure(ctx, kit, anim, ph, attack, hip, sit, expr, mouth):
    p = pose(anim, ph, attack)
    if sit:
        p["sit"] = True
    ao = hex2rgb(kit.get("mau_ao", "#1565C0"))
    vien = hex2rgb(kit.get("mau_vien", "#FFFFFF"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    pants = shade(ao, 0.55)
    boots = (0.12, 0.10, 0.08)
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 15)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, col):
        if p["sit"]:
            k = (hip[0] + 20, hip[1] + 2); f = (hip[0] + 26, hip[1] + 22)
        else:
            k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col); _seg(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 4, f[1] - 3), (f[0] + 10, f[1] - 2), (f[0] + 10, f[1] + 3), (f[0] - 4, f[1] + 3)], boots, lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 7, col); _seg(ctx, e, h, 6, col)
        _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
        return h, a[0] + a[1]

    arm(p["armB"], shade(ao, 0.7))
    leg(p["legB"], shade(pants, 0.85))
    _torso(ctx, hip, sh, n, vien, ao)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16), (hip[0] - 15, hip[1] + 16)],
          shade(CHAR, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, vien, outline=False)
    leg(p["legF"], pants)
    _seg(ctx, sh, head, 5.0, shade(skin, 0.85), outline=False)
    ctx.save(); ctx.translate(head[0], head[1]); ctx.scale(1.18, 1.18); _head(ctx, kit, expr, mouth); ctx.restore()
    hF, aF = arm(p["armF"], ao)
    a = math.radians(aF)
    d = (math.sin(a), math.cos(a))
    tip = (hF[0] + d[0] * 44, hF[1] + d[1] * 44)
    _seg(ctx, (hF[0] - d[0] * 6, hF[1] - d[1] * 6), tip, 2.6, IRON)
    _seg(ctx, (hF[0] - d[1] * 5, hF[1] + d[0] * 5), (hF[0] + d[1] * 5, hF[1] - d[0] * 5), 2.2, vien, outline=False)


def _bust(ctx, kit, expr, mouth):
    ao = hex2rgb(kit.get("mau_ao", "#1565C0"))
    vien = hex2rgb(kit.get("mau_vien", "#FFFFFF"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    ctx.scale(2.3, 2.3)
    _poly(ctx, [(-14, -13), (14, -13), (24, -9), (27, 34), (-26, 34), (-22, -8)], ao)
    _poly(ctx, [(-13, -13), (13, -13), (15, 34), (-15, 34)], CHAR, lw=1.0)
    _seg(ctx, (-13, -13), (13, -13), 1.0, vien, outline=False)
    _seg(ctx, (-17, -12), (-6, -13), 1.4, vien, outline=False)
    _seg(ctx, (17, -12), (6, -13), 1.4, vien, outline=False)
    _seg(ctx, (-15, -9), (-14, 30), 2.0, mix(CHAR, LIGHT, 0.2), outline=False)
    _seg(ctx, (13, -9), (13.5, 30), 2.2, shade(CHAR, 0.55), outline=False)
    _badge(ctx, 6, 8, vien)
    _poly(ctx, [(-5, -13), (5, -13), (5.5, -26), (-5.5, -26)], shade(skin, 0.9), outline=False)
    _poly(ctx, [(-5.5, -22), (5.5, -22), (5, -13), (-5, -13)], shade(skin, 0.6), outline=False)
    ctx.save(); ctx.translate(0, -34); ctx.scale(1.2, 1.2); _head(ctx, kit, expr, mouth); ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth)
        ctx.restore()
        return
    if anim in ("die", "dead"):
        p = pose(anim, ph)
        # ngựa không người đứng lùi ra sau; tướng ngã xuống đất phía trước
        _ground(ctx, 120, 150)
        ctx.save(); ctx.translate(150, 0); _horse(ctx, kit, 0.0, tint=0.95); ctx.restore()
        _ground(ctx, 50, -10, 0.35)
        ctx.save(); ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
        _figure(ctx, kit, "idle", 0.0, "slash", (0, -50), False, expr, mouth)
        ctx.restore()
    elif anim in ("walk", "run"):
        _ground(ctx, 170, 60)
        ctx.save(); ctx.translate(115, 0); _horse(ctx, kit, ph, run=(anim == "run")); ctx.restore()
        _ground(ctx, 24, 0, 0.35)
        _figure(ctx, kit, anim, ph, "slash", (0, -50), False, expr, mouth)
    else:
        _ground(ctx, 150, 10)
        _horse(ctx, kit, ph, run=(anim == "attack"))
        ctx.save(); ctx.translate(-4, 0)
        _figure(ctx, kit, "attack" if anim == "attack" else "idle", ph, "slash", (0, -114), True, expr, mouth)
        ctx.restore()
    ctx.restore()
