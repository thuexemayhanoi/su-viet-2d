# -*- coding: utf-8 -*-
"""NV050 – Đinh Công Trứ (Nha tướng, 931–937): giáp lam, nón đồng, cưỡi ngựa cầm giáo.
Vẽ bằng cairo theo kiểu cắt giấy 2D. Full: gốc tại điểm chạm đất. Bust: gốc giữa ngực."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV050", "ten": "Đinh Công Trứ", "height": 1.0}
TAU = math.tau
ARMOR = hex2rgb("#2874A6")
DARK = (0.12, 0.08, 0.05)
IRON = (0.78, 0.78, 0.80)
MOUTH_IN = (0.20, 0.11, 0.09)
TEETH = (0.97, 0.96, 0.92)
LIGHT_TOP = (1.0, 0.97, 0.88)

# Khẩu hình: (độ mở, độ rộng, độ tròn, độ nhếch, có răng)
VIS = {
    "X": (0.0, 4.0, 0.0, 0.0, False),
    "A": (1.0, 6.2, 0.2, 0.0, True),
    "E": (0.6, 6.4, 0.0, 0.0, True),
    "I": (0.3, 7.4, 0.0, 0.6, True),
    "O": (0.9, 4.2, 1.0, 0.0, True),
    "U": (0.4, 3.2, 1.0, -0.2, False),
    "F": (0.2, 5.4, 0.0, 0.0, True),
}
EXPR_MOUTH = {"neutral": (0, 0), "angry": (-0.8, 0), "determined": (-0.2, 0), "sad": (-1.0, 0),
              "shout": (-0.3, 1.2), "smile": (1.0, 0), "fear": (-0.4, 0.8)}
# (nghiêng lông mày, nâng lông mày, kiểu mắt)
EXPR_EYE = {"neutral": (0, 0, "n"), "angry": (2.0, 0.0, "s"), "determined": (0.5, 0.2, "s"),
            "sad": (-1.6, -0.3, "n"), "shout": (0, -1.6, "w"), "smile": (0, -0.3, "c"),
            "fear": (-0.6, -1.4, "w")}


def _pal(kit):
    g = lambda k, d: hex2rgb(kit.get(k, d))
    return {"cloth": g("mau_ao", "#1565C0"), "giap": g("mau_giap", "#5D4037"),
            "trim": g("mau_vien", "#FFCA28"), "skin": g("mau_da", "#C68E5A"),
            "co": g("mau_co", "#0D47A1"), "lam": ARMOR, "kit": kit}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _shadow(ctx, w, a=0.32):
    ctx.save()
    ctx.scale(w / 2.0, 7)
    ctx.arc(0, 0, 1, 0, TAU)
    _c(ctx, (0, 0, 0), a); ctx.fill()
    ctx.restore()


# ---------------------------------------------------------------- ngựa
def _horse(ctx, P, anim, ph):
    coat = (0.36, 0.25, 0.15); dark = shade(coat, 0.7)
    run = anim in ("run", "attack")
    s = math.sin(TAU * ph)
    amp = 30 if run else (14 if anim == "walk" else 0)
    bob = (5 if run else 1.5) * abs(s)

    def legs(xs, col, offs):
        for x, off in zip(xs, offs):
            a = amp * math.sin(TAU * (ph + off))
            top = (x, -72 - bob); k = _pt(top, a, 34); f = _pt(k, -a * 0.35 - 6 * abs(math.sin(TAU * (ph + off))), 30)
            _seg(ctx, top, k, 12, col)
            _circle(ctx, k[0], k[1], 5, col, lw=1.2)
            _seg(ctx, k, f, 9, col)
            _poly(ctx, [(f[0] - 5, f[1] - 2), (f[0] + 6, f[1] - 2), (f[0] + 5, f[1] + 5), (f[0] - 5, f[1] + 5)], DARK, lw=1)

    legs((-50, 40), dark, (0.5, 0.0))
    ctx.move_to(-70, -100 - bob); ctx.curve_to(-96, -88, -102 - 4 * s, -56 + 5 * s, -92 - 3 * s, -40 + 5 * s)
    ctx.set_line_width(8); _c(ctx, DARK); ctx.stroke()
    ctx.save(); ctx.translate(-5, -92 - bob); ctx.scale(1.0, 0.45); ctx.arc(0, 0, 68, 0, TAU); ctx.restore()
    _c(ctx, coat); ctx.fill_preserve(); ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    ctx.save(); ctx.translate(-5, -108 - bob); ctx.scale(0.8, 0.22); ctx.arc(0, 0, 60, 0, TAU); ctx.restore()
    _c(ctx, mix(coat, LIGHT_TOP, 0.22), 0.9); ctx.fill()
    ctx.save(); ctx.translate(-5, -80 - bob); ctx.scale(0.9, 0.2); ctx.arc(0, 0, 60, 0, TAU); ctx.restore()
    _c(ctx, DARK, 0.45); ctx.fill()
    nod = 4 * s if run else 0
    _poly(ctx, [(40, -110 - bob), (62, -150 - bob + nod), (78, -146 - bob + nod), (62, -96 - bob)], coat)
    _poly(ctx, [(62, -152 - bob + nod), (98, -132 - bob + nod), (94, -118 - bob + nod), (66, -128 - bob + nod)], coat)
    _seg(ctx, (44, -112 - bob), (66, -152 - bob + nod), 6, DARK, outline=False)
    _seg(ctx, (50, -112 - bob), (70, -150 - bob + nod), 2, shade(DARK, 1.6), outline=False)
    _circle(ctx, 84, -134 - bob + nod, 1.8, DARK, outline=False)
    legs((-36, 52), coat, (0.0, 0.5))
    _poly(ctx, [(-30, -120 - bob), (24, -120 - bob), (20, -104 - bob), (-26, -104 - bob)], P["co"])
    _seg(ctx, (-30, -105 - bob), (20, -105 - bob), 3, P["trim"], outline=False)
    _seg(ctx, (-28, -118 - bob), (-24, -106 - bob), 1.2, shade(P["co"], 1.3), outline=False)
    return bob


# ---------------------------------------------------------------- người
def _arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
    _seg(ctx, sh, e, 7, col); _seg(ctx, e, h, 6, col)
    _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
    return h


def _torso(ctx, P, H, sh, lean):
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    pts = [(H[0] - 11 * n[0], H[1] - 11 * n[1]), (H[0] + 11 * n[0], H[1] + 11 * n[1]),
           (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, pts, P["cloth"])
    ctx.save()
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path(); ctx.clip()
    _poly(ctx, pts, P["lam"], outline=False)
    for i in range(-2, 12):
        y = H[1] - 50 + i * 7
        off = 3 if i % 2 else 0
        _seg(ctx, (H[0] - 20 + off, y), (H[0] + 20 + off, y + 0.5), 1.1, shade(P["lam"], 0.55), outline=False)
    for i in range(-2, 3):
        x = H[0] + i * 6
        _seg(ctx, (x, H[1] - 60), (x + 1, H[1] + 10), 0.8, shade(P["lam"], 0.6), outline=False)
    _seg(ctx, (H[0] + 9 * n[0] + 4, H[1] - 60), (H[0] + 6 * n[0] + 4, H[1] + 10), 7, DARK, outline=False)
    _seg(ctx, (H[0] - 9 * n[0] - 2, H[1] - 60), (H[0] - 9 * n[0] - 2, H[1] + 10), 3, mix(P["lam"], LIGHT_TOP, 0.4), outline=False)
    ctx.restore()
    _seg(ctx, (pts[0][0] - 1, pts[0][1] + 1), (pts[3][0] - 1, pts[3][1] + 1), 2, mix(P["lam"], (1, 1, 1), 0.35), outline=False)
    _seg(ctx, (H[0] - 12 * n[0], H[1] - 2 * n[1] + 2), (H[0] + 12 * n[0], H[1] - 2 * n[1] + 2), 4, P["giap"], outline=False)
    _seg(ctx, (H[0] - 13 * n[0], H[1] + 12), (H[0] + 13 * n[0], H[1] + 12), 2.5, P["trim"], outline=False)
    _circle(ctx, sh[0] - 6, sh[1] - 4, 6, P["lam"])
    return n


def _spear(ctx, P, hand, anim, ph):
    d = (1.0, -0.08) if anim == "attack" else (0.12, -1.0)
    L = math.hypot(*d); d = (d[0] / L, d[1] / L)
    nrm = (-d[1], d[0])
    butt = (hand[0] - d[0] * 60, hand[1] - d[1] * 60)
    base = (hand[0] + d[0] * 112, hand[1] + d[1] * 112)
    tip = (hand[0] + d[0] * 142, hand[1] + d[1] * 142)
    _seg(ctx, butt, base, 3.2, (0.45, 0.30, 0.15))
    _seg(ctx, butt, base, 1, mix((0.45, 0.30, 0.15), LIGHT_TOP, 0.3), outline=False)
    _poly(ctx, [tip, (base[0] + nrm[0] * 5, base[1] + nrm[1] * 5), (base[0] - nrm[0] * 5, base[1] - nrm[1] * 5)], IRON, lw=1.2)
    t = (base[0] - d[0] * 4, base[1] - d[1] * 4)
    sw = math.sin(TAU * ph) * 2
    _poly(ctx, [(t[0] + nrm[0] * 2, t[1] + nrm[1] * 2), (t[0] - d[0] * 16 + sw + nrm[0] * 4, t[1] - d[1] * 16 + nrm[1] * 4),
                (t[0] - d[0] * 16 + sw - nrm[0] * 3, t[1] - d[1] * 16 - nrm[1] * 3)], P["trim"], lw=1)


def _helmet(ctx, P, s=1.0):
    """Nón đồng nhỏ, đặt trên đỉnh đầu; trán và lông mày lộ ra."""
    bronze = mix(P["giap"], (0.85, 0.65, 0.25), 0.55)
    _poly(ctx, [(-10 * s, -2 * s), (10 * s, -2 * s), (0, -22 * s)], bronze)
    _seg(ctx, (-6 * s, -9 * s), (-3 * s, -18 * s), 1.4 * s, mix(bronze, LIGHT_TOP, 0.55), outline=False)
    _seg(ctx, (-10 * s, -2 * s), (10 * s, -2 * s), 2.6 * s, P["trim"], outline=False)
    _seg(ctx, (-7 * s, -2 * s), (-9 * s, 6 * s), 1.0 * s, DARK, outline=False)


def _head(ctx, P, expr, mouth, ph, beard=True):
    """Đầu cục bộ: tâm (0,0), bán kính 10."""
    ctx.arc(0, 0, 10, 0, TAU)
    _c(ctx, P["skin"]); ctx.fill_preserve(); ctx.set_line_width(1.4); _c(ctx, OUTLINE); ctx.stroke()
    ctx.arc(0, 0, 10, -math.pi / 2, math.pi / 2); ctx.close_path(); _c(ctx, (0.2, 0.1, 0.05), 0.22); ctx.fill()
    _circle(ctx, -3.5, -4, 2.6, mix(P["skin"], LIGHT_TOP, 0.35), outline=False)
    _circle(ctx, -1.0, 0.5, 1.8, shade(P["skin"], 0.85), lw=0.8)
    ctx.arc(0, 0, 10.2, math.pi * 0.55, math.pi * 1.45); ctx.close_path(); _c(ctx, DARK); ctx.fill()
    _circle(ctx, -7, -6, 3.4, DARK, outline=False)
    tilt, raise_, eye = EXPR_EYE.get(expr, EXPR_EYE["neutral"])
    by = -5.2 + raise_
    _seg(ctx, (-0.5, by - tilt * 0.6), (2.2, by - tilt * 0.9 + 0.4 * tilt), 1.8, DARK, outline=False)
    _seg(ctx, (3.5, by - tilt * 0.9 + 0.4 * tilt), (6.2, by - tilt * 0.6), 1.8, DARK, outline=False)
    for ex in (0.8, 4.6):
        ey = -1.6
        if eye in ("w", "n", "s"):   # lòng trắng mắt
            _circle(ctx, ex, ey, 1.7 if eye == "w" else 1.4, (0.97, 0.95, 0.9), outline=False)
        if eye == "c":
            ctx.arc(ex, ey + 0.8, 1.1, math.pi * 1.2, math.pi * 1.8); ctx.set_line_width(0.9); _c(ctx, DARK); ctx.stroke()
        elif eye == "w":
            _circle(ctx, ex + 0.1, ey, 0.9, DARK, outline=False)
        elif eye == "s":
            _circle(ctx, ex, ey, 0.95, DARK, outline=False)
            _seg(ctx, (ex - 1.5, ey - 1.0 - tilt * 0.3), (ex + 1.5, ey - 1.0 + tilt * 0.3), 1.0, DARK, outline=False)
        else:
            _circle(ctx, ex, ey, 0.95, DARK, outline=False)
            _seg(ctx, (ex - 1.3, ey - 1.0), (ex + 1.3, ey - 1.0), 0.6, DARK, outline=False)
    _seg(ctx, (3.0, -1.0), (3.9, 1.5), 0.9, shade(P["skin"], 0.6), outline=False)
    _seg(ctx, (3.9, 1.5), (2.8, 2.0), 0.9, shade(P["skin"], 0.6), outline=False)
    _seg(ctx, (2.0, 3.4), (5.0, 3.4), 1.3, DARK, outline=False)
    if beard:                                                   # râu dê ngắn đặc trưng
        _poly(ctx, [(2.6, 7.2), (5.6, 7.2), (4.6, 11.6), (3.4, 12.0)], DARK, outline=False)
    if expr in ("sad", "angry", "fear", "shout"):
        _seg(ctx, (1.6, 2.4), (0.8, 5.4), 0.6, shade(P["skin"], 0.55), outline=False)
        _seg(ctx, (5.4, 2.4), (6.2, 5.4), 0.6, shade(P["skin"], 0.55), outline=False)
    _mouth(ctx, mouth, expr)


def _mouth(ctx, mouth, expr):
    v = VIS.get(mouth, VIS["X"])
    e_c, e_o = EXPR_MOUTH.get(expr, (0, 0))
    op = e_o if mouth == "X" else max(v[0], e_o)
    curl = v[3] + e_c
    w = v[1]; mx, my = 3.4, 6.2
    yc = my - curl * 1.2
    L = (mx - w / 2, yc); R = (mx + w / 2, yc)
    if op < 0.12:
        ctx.move_to(*L)
        ctx.curve_to(mx - w / 4, my + 0.6, mx + w / 4, my + 0.6, *R)
        ctx.set_line_width(1.0); _c(ctx, DARK); ctx.stroke()
        return
    hh = op * 3.4 + 0.9
    if v[2] > 0.5:
        ctx.save(); ctx.translate(mx, my); ctx.scale(w / 2 * 0.85, hh); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _c(ctx, MOUTH_IN); ctx.fill_preserve(); ctx.set_line_width(1.0); _c(ctx, DARK); ctx.stroke()
    else:
        ctx.move_to(*L)
        ctx.curve_to(mx - w / 4, my - hh * 1.2, mx + w / 4, my - hh * 1.2, *R)
        ctx.curve_to(mx + w / 4, my + hh * 1.2, mx - w / 4, my + hh * 1.2, *L)
        ctx.close_path()
        _c(ctx, MOUTH_IN); ctx.fill_preserve(); ctx.set_line_width(1.0); _c(ctx, DARK); ctx.stroke()
    if v[4] and op > 0.2:                    # răng trên
        _poly(ctx, [(mx - w * 0.38, my - hh * 0.85), (mx + w * 0.38, my - hh * 0.85),
                    (mx + w * 0.38, my - hh * 0.2), (mx - w * 0.38, my - hh * 0.2)], TEETH, outline=False)
    if mouth == "F" and op > 0.1:
        _poly(ctx, [(mx - w * 0.2, my + hh * 0.1), (mx + w * 0.2, my + hh * 0.1),
                    (mx + w * 0.2, my + hh * 0.5), (mx - w * 0.2, my + hh * 0.5)], TEETH, outline=False)


def _figure(ctx, P, p, H, anim, ph, expr, mouth, mounted, spear):
    lean = p["lean"]
    sh = _pt(H, 180 + lean, 30)
    hd = _pt(sh, 180 + lean, 12)
    cl = P["cloth"]; pants = shade(cl, 0.6)
    if mounted:
        # ngồi yên: đùi gập ôm hông ngựa, gối nhô về trước, cẳng chân buông xuống
        sw = 3 * math.sin(TAU * ph) if anim != "idle" else 0
        for x0, col in ((-2, shade(pants, 0.8)), (0, pants)):
            k = (H[0] + 14 + sw + x0, H[1] + 6); f = (H[0] + 14 + x0, H[1] + 34)
            _seg(ctx, (H[0], H[1] + 2), k, 10, col); _seg(ctx, k, f, 9, col)
            _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)], DARK, lw=1)
    else:
        for lg, col in ((p["legB"], shade(pants, 0.85)), (p["legF"], pants)):
            k = _pt(H, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
            _seg(ctx, H, k, 9, col); _seg(ctx, k, f, 8, col)
            _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)], DARK, lw=1)
    _arm(ctx, sh, p["armB"], shade(cl, 0.8), P["skin"])
    _torso(ctx, P, H, sh, lean)
    hF = _arm(ctx, sh, p["armF"], cl, P["skin"])
    if spear:
        _spear(ctx, P, hF, anim, ph)
    ctx.save(); ctx.translate(hd[0], hd[1])
    _head(ctx, P, expr, mouth, ph)
    ctx.restore()
    ctx.save(); ctx.translate(hd[0], hd[1] - 5); _helmet(ctx, P); ctx.restore()


def _full(ctx, P, anim, ph, expr, mouth):
    p = pose(anim, ph, "thrust")
    if anim in ("die", "dead"):
        _shadow(ctx, 70)
        ctx.save(); ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
        _figure(ctx, P, p, (0, -50 - p["bob"]), anim, ph, expr, mouth, False, False)
        ctx.restore()
    else:
        _shadow(ctx, 150)
        bob = _horse(ctx, P, anim, ph)
        _figure(ctx, P, p, (-6, -128 - bob), anim, ph, expr, mouth, True, True)


def _bust(ctx, P, anim, ph, expr, mouth):
    breath = 1.2 * math.sin(TAU * ph)
    cl = P["cloth"]
    _shadow(ctx, 120, 0.38)                                    # bóng đổ dưới bust, đậm hơn
    _poly(ctx, [(-44, 40), (-40, -20 + breath), (40, -20 + breath), (44, 40)], cl)
    ctx.save()
    ctx.move_to(-44, 40); ctx.line_to(-40, -20 + breath); ctx.line_to(40, -20 + breath); ctx.line_to(44, 40)
    ctx.close_path(); ctx.clip()
    _poly(ctx, [(-40, 40), (-38, -18), (38, -18), (40, 40)], P["lam"], outline=False)
    for i in range(10):
        y = -12 + i * 6
        _seg(ctx, (-40, y), (40, y + 0.6), 1.1, shade(P["lam"], 0.55), outline=False)
    _seg(ctx, (22, -20), (26, 40), 9, DARK, outline=False)
    _seg(ctx, (-30, -16), (-30, 36), 4, mix(P["lam"], LIGHT_TOP, 0.4), outline=False)
    _seg(ctx, (38, -10), (40, 40), 2, mix(P["lam"], LIGHT_TOP, 0.25), outline=False)   # viền sáng rim
    ctx.restore()
    _circle(ctx, -36, -18 + breath, 15, P["lam"])
    _circle(ctx, 36, -18 + breath, 15, shade(P["lam"], 0.85))
    _seg(ctx, (-44, 14), (44, 14), 6, P["giap"], outline=False)
    _seg(ctx, (-44, 22), (44, 22), 2.5, P["trim"], outline=False)
    _poly(ctx, [(-12, -22 + breath), (12, -22 + breath), (10, -4), (-10, -4)], P["skin"], lw=1.2)
    _poly(ctx, [(-12, -4), (12, -4), (12, 2), (-12, 2)], shade(P["skin"], 0.7), outline=False)
    ctx.save(); ctx.translate(0, -50 + breath); ctx.scale(3.0, 3.0)
    _head(ctx, P, expr, mouth, ph)
    ctx.restore()
    ctx.save(); ctx.translate(0, -50 + breath); ctx.scale(3.0, 3.0); ctx.translate(0, -5)
    _helmet(ctx, P, 0.82); ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ NV050. view='full' (gốc chạm đất) hoặc 'bust' (gốc giữa ngực)."""
    P = _pal(kit)
    ctx.save()
    try:
        if view == "bust":
            _bust(ctx, P, anim, ph, expr, mouth)
        else:
            _full(ctx, P, anim, ph, expr, mouth)
    finally:
        ctx.restore()
