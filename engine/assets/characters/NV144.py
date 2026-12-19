# -*- coding: utf-8 -*-
"""NV144 - Đinh Lễ, tướng Lam Sơn (năm 1424), cháu Lê Lợi, nhanh nhẹn.
Vẽ bằng cairo theo kiểu cắt giấy: viền nâu sẫm, mảng màu phẳng, một nguồn sáng từ trên-trái.
Tọa độ: view "full" gốc tại điểm chạm đất; view "bust" gốc giữa ngực."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV144", "ten": "Đinh Lễ", "height": 1.0}

TAU = math.tau
ACCENT = hex2rgb("#239B56")
INK = (0.12, 0.07, 0.04)
IRON = (0.74, 0.76, 0.78)
IRON_HI = (0.95, 0.96, 0.98)
WOOD = (0.36, 0.22, 0.12)
BRONZE = (0.55, 0.40, 0.16)
BRONZE_HI = (0.92, 0.80, 0.45)
MOUTH_INK = (0.25, 0.08, 0.06)
LIGHT = (-0.6, -0.8)   # hướng ánh sáng (trên-trái)

EXPR = {
    "neutral":    dict(brow=0.0, eye=1.0, lid=0.0, smile=0.0),
    "angry":      dict(brow=-1.0, eye=0.7, lid=0.5, smile=-0.5),
    "determined": dict(brow=-0.6, eye=0.85, lid=0.3, smile=0.1),
    "sad":        dict(brow=0.9, eye=0.8, lid=0.4, smile=-0.8),
    "shout":      dict(brow=-0.5, eye=1.3, lid=-0.2, smile=0.0),
    "smile":      dict(brow=0.2, eye=0.6, lid=0.5, smile=0.9),
    "fear":       dict(brow=1.0, eye=1.5, lid=-0.4, smile=-0.3),
}


def _set(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _o(p, d, k):
    return (p[0] + d[0] * k, p[1] + d[1] * k)


def _ell(ctx, x, y, rx, ry, rgb, outline=False, lw=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _set(ctx, rgb); ctx.fill_preserve() if outline else ctx.fill()
    if outline:
        ctx.set_line_width(lw); _set(ctx, OUTLINE); ctx.stroke()


def _limb(ctx, p, q, w, col):
    """Chi có khối: viền, thân màu, dải tối phía đối diện nguồn sáng."""
    _seg(ctx, p, q, w, col)
    off = (-LIGHT[1] * w * 0.3, LIGHT[0] * w * 0.3)
    _seg(ctx, (p[0] + off[0], p[1] + off[1]), (q[0] + off[0], q[1] + off[1]), w * 0.32,
         shade(col, 0.72), outline=False)


def _shadow(ctx, rx, ry, a=0.3):
    ctx.save(); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _set(ctx, (0.1, 0.06, 0.03), a); ctx.fill()


# ---------------------------------------------------------------- tư thế
def _pose(anim, ph):
    s = math.sin(TAU * ph)
    c = math.cos(TAU * ph)
    p = dict(bob=0.0, lean=4.0, legF=(0, 8), legB=(0, 8), A=150.0, aF=(70, 35), aB=(65, 40), rot=0.0, k=0.0)
    if anim == "idle":
        p["bob"] = 0.8 * s
        p["A"] = 158; p["aF"] = (40, 30); p["aB"] = (30, 35); p["lean"] = 2
    elif anim in ("walk", "run"):
        walk = anim == "walk"
        amp = 24 if walk else 38
        lift = 16 if walk else 30
        p["legF"] = (amp * s, 8 + lift * max(0.0, -c))
        p["legB"] = (-amp * s, 8 + lift * max(0.0, c))
        p["bob"] = 2.5 * abs(s) * (1.0 if walk else 1.5)
        p["lean"] = 4 if walk else 10
        p["A"] = 150 + 4 * s
        p["aF"] = (70 + 8 * s, 35); p["aB"] = (65 - 8 * s, 40)
    elif anim == "attack":
        p["legF"] = (22, 10); p["legB"] = (-18, 6)
        k = ph / 0.6 if ph < 0.6 else (1 - ph) / 0.4   # bổ xuống rồi thu về
        p["k"] = k
        p["A"] = 150 - 130 * k
        p["lean"] = 6 + 14 * k                          # thân nghiêng theo đà bổ
        p["aF"] = (p["A"] - 40, 30); p["aB"] = (p["A"] + 5, 30)
    elif anim in ("die", "dead"):
        p["rot"] = -95 * min(1.0, ph * 1.3) if anim == "die" else -95
        p["A"] = 165; p["lean"] = 0
        p["aF"] = (60 + 40 * ph, 30); p["aB"] = (80, 20)
        p["legF"] = (20 * ph, 20); p["legB"] = (-10, 10)
    return p


# ---------------------------------------------------------------- ngựa
def _horse(ctx, anim, ph, bob, kit):
    coat = (0.42, 0.27, 0.15)
    dark = shade(coat, 0.7)
    run = anim in ("run", "attack")
    amp = 30 if run else (16 if anim == "walk" else 4)
    s = math.sin(TAU * ph)
    for x, off, col in ((-52, 0.5, dark), (-38, 0.0, dark), (36, 0.0, coat), (50, 0.5, coat)):
        a = amp * math.sin(TAU * (ph + off))
        top = (x, -70 - bob); k = _pt(top, a, 36); f = _pt(k, a - (30 if a > 0 else 5), 34)
        _limb(ctx, top, k, 12, col); _limb(ctx, k, f, 9, col)     # chân dày hơn, có khối
        _poly(ctx, [(f[0] - 7, f[1] + 1), (f[0] + 7, f[1] + 1), (f[0] + 6, f[1] + 6), (f[0] - 6, f[1] + 6)], INK, lw=0.8)
    ctx.move_to(-70, -92 - bob); ctx.curve_to(-98, -84, -102, -50 + 6 * s, -94, -36 + 6 * s)
    ctx.set_line_width(9); _set(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(6); _set(ctx, INK); ctx.stroke()
    ctx.save(); ctx.translate(-5, -88 - bob); ctx.scale(1.0, 0.45); ctx.arc(0, 0, 68, 0, TAU); ctx.restore()
    _set(ctx, coat); ctx.fill_preserve(); ctx.set_line_width(2); _set(ctx, OUTLINE); ctx.stroke()
    _ell(ctx, -18, -116 - bob, 34, 7, shade(coat, 1.35))
    _ell(ctx, -5, -72 - bob, 60, 6, shade(coat, 0.7))
    nod = 4 * s if run else 0
    _poly(ctx, [(40, -100 - bob), (62, -142 - bob + nod), (80, -136 - bob + nod), (62, -86 - bob)], coat)
    _poly(ctx, [(38, -138 - bob + nod), (58, -150 - bob + nod), (66, -140 - bob + nod), (50, -128 - bob + nod)], INK, lw=1)
    _poly(ctx, [(62, -146 - bob + nod), (96, -126 - bob + nod), (94, -114 - bob + nod), (66, -124 - bob + nod)], coat)
    _circle(ctx, 88, -122 - bob + nod, 1.8, (0, 0, 0), outline=False)
    _circle(ctx, 74, -136 - bob + nod, 2.2, (0, 0, 0), outline=False)
    _poly(ctx, [(-30, -124 - bob), (24, -124 - bob), (20, -110 - bob), (-26, -110 - bob)], ACCENT)
    _seg(ctx, (-30, -111 - bob), (22, -111 - bob), 3, hex2rgb(kit.get("mau_vien", "#FFD54F")), outline=False)


# ---------------------------------------------------------------- vũ khí
def _glaive(ctx, grip, A, kit):
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    a = math.radians(A)
    d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    butt = _o(grip, d, -40); tip = _o(grip, d, 84)
    _seg(ctx, butt, tip, 4, WOOD)
    _seg(ctx, _o(grip, d, -6), _o(grip, d, 6), 7, trim)
    b0 = _o(tip, d, -8)
    blade = [_o(b0, n, 5), _o(_o(tip, d, 22), n, 11), _o(tip, d, 32), _o(b0, n, -4)]
    _poly(ctx, blade, IRON, lw=1.6)
    _seg(ctx, _o(b0, n, 1), _o(tip, d, 20), 1.6, IRON_HI, outline=False)
    _seg(ctx, _o(tip, d, -4), _o(_o(tip, d, -12), n, -7), 4.5, ACCENT)


def _trail(ctx, sh, A0, A1):
    """Vệt sáng khi bổ, bám quỹ đạo lưỡi đao."""
    def ang(th):
        return math.pi / 2 - math.radians(th)
    lo, hi = sorted((ang(A0), ang(A1)))
    if hi - lo < 0.02:
        return
    ctx.new_path(); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.arc(sh[0], sh[1], 92, lo, hi)
    ctx.set_line_width(9); _set(ctx, (1, 1, 0.95), 0.25); ctx.stroke()
    ctx.arc(sh[0], sh[1], 92, hi - 0.12, hi)
    ctx.set_line_width(4); _set(ctx, (1, 1, 0.95), 0.75); ctx.stroke()


# ---------------------------------------------------------------- mặt
def _face(ctx, kit, cx, cy, R, expr, mouth, bust=False):
    e = EXPR.get(expr, EXPR["neutral"])
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    dk = shade(skin, 0.68)
    lw_b = max(2.2, 0.17 * R)                      # lông mày dày hơn để đọc ở cỡ nhỏ
    _circle(ctx, cx - 0.92 * R, cy + 0.05 * R, 0.22 * R, shade(skin, 0.85), lw=1.2)
    g = cairo.RadialGradient(cx - 0.35 * R, cy - 0.4 * R, 0.1 * R, cx, cy, 1.15 * R)
    hl = mix(skin, (1, 0.95, 0.85), 0.3)
    g.add_color_stop_rgb(0, *hl); g.add_color_stop_rgb(1, *dk)
    ctx.arc(cx, cy, R, 0, TAU); ctx.set_source(g); ctx.fill_preserve()
    _set(ctx, OUTLINE); ctx.set_line_width(max(1.5, 0.12 * R)); ctx.stroke()
    _poly(ctx, [(cx - 0.95 * R, cy - 0.55 * R), (cx - 0.4 * R, cy - 0.85 * R), (cx - 0.7 * R, cy - 0.2 * R)], INK, outline=False)
    # mắt: lòng trắng lớn, viền mí tối, con ngươi + phản chiếu
    ey = cy - 0.05 * R
    for ex in (cx + 0.24 * R, cx + 0.62 * R):
        ry = 0.17 * R * e["eye"]
        _ell(ctx, ex, ey, 0.23 * R, ry, (0.98, 0.96, 0.92), outline=True, lw=max(1.2, 0.07 * R))
        _ell(ctx, ex + 0.04 * R, ey + 0.01 * R, 0.11 * R, 0.11 * R, INK)
        _ell(ctx, ex + 0.07 * R, ey - 0.03 * R, 0.04 * R, 0.04 * R, (1, 1, 1))
        lid = e["lid"] * 0.16 * R
        _seg(ctx, (ex - 0.25 * R, ey - 0.08 * R + lid), (ex + 0.25 * R, ey - 0.09 * R + lid), max(1.6, 0.1 * R), INK, outline=False)
        by = ey - 0.33 * R; b = e["brow"]
        _seg(ctx, (ex - 0.26 * R, by + b * 0.14 * R), (ex + 0.26 * R, by - b * 0.16 * R), lw_b, INK, outline=False)
    _seg(ctx, (cx + 0.5 * R, cy + 0.02 * R), (cx + 0.46 * R, cy + 0.28 * R), max(1.2, 0.09 * R), dk, outline=False)
    _seg(ctx, (cx + 0.36 * R, cy + 0.3 * R), (cx + 0.54 * R, cy + 0.31 * R), max(1.2, 0.08 * R), INK, outline=False)
    _seg(ctx, (cx + 0.18 * R, cy + 0.42 * R), (cx + 0.6 * R, cy + 0.44 * R), max(1.6, 0.11 * R), INK, outline=False)
    if bust:  # râu cằm: nhận diện Đinh Lễ
        _poly(ctx, [(cx + 0.2 * R, cy + 0.7 * R), (cx + 0.55 * R, cy + 0.7 * R), (cx + 0.42 * R, cy + 1.12 * R)],
              (0.12, 0.09, 0.07), outline=False)
    _mouth(ctx, cx + 0.42 * R, cy + 0.62 * R, R, mouth, e["smile"], expr)
    # mũ đồng + dây quai cằm
    _seg(ctx, (cx - 1.0 * R, cy - 0.45 * R), (cx - 0.8 * R, cy + 0.6 * R), max(1.2, 0.07 * R), (0.25, 0.16, 0.08), outline=False)
    _poly(ctx, [(cx - 1.55 * R, cy - 0.45 * R), (cx + 1.55 * R, cy - 0.45 * R), (cx, cy - 2.3 * R)], BRONZE, lw=max(1.5, 0.1 * R))
    _poly(ctx, [(cx, cy - 2.3 * R), (cx + 1.55 * R, cy - 0.45 * R), (cx + 0.1 * R, cy - 0.45 * R)], shade(BRONZE, 0.68), outline=False)
    _seg(ctx, (cx - 0.1 * R, cy - 2.1 * R), (cx - 0.9 * R, cy - 0.7 * R), max(1.2, 0.1 * R), BRONZE_HI, outline=False)
    _seg(ctx, (cx - 1.55 * R, cy - 0.45 * R), (cx + 1.55 * R, cy - 0.45 * R), max(1.8, 0.16 * R), (0.32, 0.22, 0.1), outline=False)
    _seg(ctx, (cx - 0.5 * R, cy - 1.6 * R), (cx + 0.2 * R, cy - 1.6 * R), max(1.2, 0.06 * R), BRONZE_HI, outline=False)


def _mouth(ctx, mx, my, R, v, smile, expr):
    """Khẩu hình tiếng Việt, có kích thước tối thiểu để đọc ở cỡ nhỏ.
    X ngậm, A a/ă/â, E e/ê, I i/y, O o/ô/ơ, U u/ư, F ph/v."""
    ink = MOUTH_INK
    teeth = (0.97, 0.95, 0.88)
    sc = 1.3 if expr == "shout" else 1.0
    lw = max(2.2, 0.12 * R)
    if v == "X":
        s = smile
        ctx.move_to(mx - 0.24 * R, my - s * 0.1 * R)
        ctx.curve_to(mx - 0.05 * R, my + 0.05 * R, mx + 0.05 * R, my + 0.05 * R, mx + 0.24 * R, my - s * 0.1 * R)
        ctx.set_line_width(lw); _set(ctx, ink); ctx.stroke()
    elif v == "A":
        _ell(ctx, mx, my, max(0.2 * R, 2.6) * sc, max(0.26 * R, 3.2) * sc, ink, outline=True, lw=1.0)
        _poly(ctx, [(mx - 0.13 * R, my - 0.16 * R), (mx + 0.13 * R, my - 0.16 * R), (mx + 0.1 * R, my - 0.06 * R),
                    (mx - 0.1 * R, my - 0.06 * R)], teeth, outline=False)
    elif v == "E":
        _ell(ctx, mx, my, 0.28 * R, max(0.13 * R, 2.2) * sc, ink, outline=True, lw=1.0)
    elif v == "I":
        _seg(ctx, (mx - 0.28 * R, my), (mx + 0.28 * R, my - 0.05 * R), lw, ink, outline=False)
        _seg(ctx, (mx - 0.28 * R, my), (mx - 0.2 * R, my + 0.07 * R), lw * 0.8, ink, outline=False)
    elif v == "O":
        _ell(ctx, mx, my, max(0.14 * R, 2.4) * sc, max(0.2 * R, 3.0) * sc, ink, outline=True, lw=1.0)
    elif v == "U":
        _ell(ctx, mx + 0.02 * R, my, max(0.12 * R, 2.2) * sc, max(0.12 * R, 2.2) * sc, ink, outline=True, lw=1.0)
    elif v == "F":
        _poly(ctx, [(mx - 0.2 * R, my - 0.06 * R), (mx + 0.2 * R, my - 0.06 * R),
                    (mx + 0.2 * R, my + 0.03 * R), (mx - 0.2 * R, my + 0.03 * R)], teeth, outline=False)
        _ell(ctx, mx, my + 0.1 * R, 0.22 * R, 0.08 * R, (0.55, 0.25, 0.2), outline=True, lw=1.0)


# ---------------------------------------------------------------- bust
def _bust(ctx, kit, expr, mouth, ph):
    cloth = hex2rgb(kit.get("mau_ao", "#1B5E20"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    br = 1.5 * math.sin(TAU * ph)
    _poly(ctx, [(-70, 60), (-72, 10 - br), (-58, -12), (-20, -22), (20, -22), (58, -12), (72, 10 - br), (70, 60)], cloth)
    _poly(ctx, [(20, -22), (58, -12), (72, 10 - br), (70, 60), (12, 60)], shade(cloth, 0.7), outline=False)
    _poly(ctx, [(-62, -2), (-58, -12), (-30, -20), (-44, 4)], shade(cloth, 1.25), outline=False)
    _poly(ctx, [(-14, -26), (14, -26), (16, -8), (-16, -8)], shade(skin, 0.7))
    _poly(ctx, [(-64, 0 - br), (-22, -22), (-22, -4), (-60, 14 - br)], armor, lw=2)
    _poly(ctx, [(64, 0 - br), (22, -22), (22, -4), (60, 14 - br)], shade(armor, 0.7), lw=2)
    _seg(ctx, (-30, -20), (30, -20), 4, trim)
    for i in range(3):
        _seg(ctx, (-50 + i * 6, 6 + i * 14), (-22, -4 + i * 14), 1.4, shade(armor, 0.7), outline=False)
    _seg(ctx, (-42, 22), (42, -8), 12, ACCENT)
    _seg(ctx, (-42, 22), (42, -8), 2, trim, outline=False)
    _face(ctx, kit, 0, -48, 30, expr, mouth, bust=True)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    p = _pose(anim, ph)
    cloth = hex2rgb(kit.get("mau_ao", "#1B5E20"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    pants = shade(cloth, 0.6)
    mounted = anim not in ("die", "dead")
    bob = p["bob"]
    _shadow(ctx, 92 if mounted else 42, 10)
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    if mounted:
        _horse(ctx, anim, ph, bob, kit)
        hip = (-4, -126 - bob)
    else:
        hip = (0, -50 - bob)
    lean = p["lean"]
    sh = _pt(hip, 180 - lean, 32)
    head = _pt(sh, 180 - lean, 14)
    w = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(k, f, col):
        _limb(ctx, hip, k, 9, col); _limb(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)], INK, lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 14)
        _limb(ctx, sh, e, 7, col); _limb(ctx, e, h, 6, col)
        _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
        return h

    def legs(lg):
        if mounted:
            return (hip[0] + 22, hip[1] + 8), (hip[0] + 26, hip[1] + 30)
        k = _pt(hip, lg[0], 25)
        return k, _pt(k, lg[0] - lg[1], 24)

    kB, fB = legs(p["legB"])
    leg(kB, fB, shade(pants, 0.85))
    arm(p["aB"], shade(cloth, 0.8))
    torso = [_o(hip, w, -11), _o(hip, w, 11), _o(sh, w, 9), _o(sh, w, -9)]
    _poly(ctx, torso, cloth)
    mid = mix(hip, sh, 0.35)
    _poly(ctx, [_o(mid, w, -10), _o(mid, w, 10), _o(sh, w, 9), _o(sh, w, -9)], armor, lw=1.5)
    _poly(ctx, [_o(mid, w, 4), _o(mid, w, 10), _o(sh, w, 9), _o(sh, w, 3)], shade(armor, 0.72), outline=False)
    _seg(ctx, _o(mid, w, -6), _o(sh, w, -4), 2, BRONZE_HI, outline=False)
    for i in range(1, 3):
        t = i / 3
        _seg(ctx, mix(_o(mid, w, -10), _o(sh, w, -9), t), mix(_o(mid, w, 10), _o(sh, w, 9), t), 1, shade(armor, 0.7), outline=False)
    _seg(ctx, _o(sh, w, -9), _o(sh, w, 9), 3, trim)
    _seg(ctx, _o(sh, w, 8), _o(mid, w, -8), 4, ACCENT)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16), (hip[0] - 15, hip[1] + 16)],
          shade(cloth, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, trim, outline=False)
    kF, fF = legs(p["legF"])
    leg(kF, fF, pants)
    _face(ctx, kit, head[0], head[1], 10, expr, mouth)
    hF = arm(p["aF"], cloth)
    if anim != "dead":
        _glaive(ctx, hF, p["A"], kit)
    if anim == "attack":
        _trail(ctx, sh, p["A"] + 25, p["A"])


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth, ph)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
