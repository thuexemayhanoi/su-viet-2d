# -*- coding: utf-8 -*-
"""NV148 - Phạm Văn Xảo, tướng Lam Sơn (1426), cưỡi ngựa, cầm đao.
Hoạt hình cắt giấy 2D bằng cairo. Ánh sáng từ trên-trái, mặt tối ở bên phải."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

TAU = math.tau
META = {"id": "NV148", "ten": "Phạm Văn Xảo", "height": 1.0}

SHADOW = (0.10, 0.06, 0.03)
HORSE = (0.36, 0.23, 0.13)
MANE = (0.07, 0.05, 0.04)
HAIR = (0.08, 0.06, 0.05)
WOOD = (0.36, 0.22, 0.12)
IRON = (0.66, 0.70, 0.68)
BRONZE = (0.72, 0.54, 0.26)
TEETH = (0.95, 0.94, 0.88)
DARK = (0.08, 0.05, 0.03)
TONGUE = (0.55, 0.25, 0.22)
WHITE_EYE = (0.96, 0.95, 0.90)


def _k(kit, key, default):
    return hex2rgb(kit.get(key, default))


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _pathp(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _shade_gradient(ctx, x0, x1, alpha=0.34):
    """Bóng mềm: sáng bên trái, tối dần bên phải (nguồn sáng trên-trái)."""
    g = cairo.LinearGradient(x0, 0, x1, 0)
    g.add_color_stop_rgba(0.0, SHADOW[0], SHADOW[1], SHADOW[2], 0.0)
    g.add_color_stop_rgba(0.45, SHADOW[0], SHADOW[1], SHADOW[2], 0.0)
    g.add_color_stop_rgba(1.0, SHADOW[0], SHADOW[1], SHADOW[2], alpha)
    ctx.set_source(g)


def _lit_path(ctx, build, rgb, x0, x1, lw=2.0, outline=True):
    """Tô một đường vẽ (build) rồi phủ bóng bằng cùng một clip."""
    build()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke_preserve()
    else:
        ctx.fill_preserve()
    ctx.save(); ctx.clip()
    _shade_gradient(ctx, x0, x1)
    ctx.paint()
    ctx.restore()
    ctx.new_path()


def _lit_poly(ctx, pts, rgb, lw=2.0, outline=True):
    xs = [p[0] for p in pts]
    _lit_path(ctx, lambda: _pathp(ctx, pts), rgb, min(xs), max(xs), lw, outline)


def _lit_circle(ctx, x, y, r, rgb, lw=2.0):
    _lit_path(ctx, lambda: ctx.arc(x, y, r, 0, TAU), rgb, x - r, x + r, lw)


def _ell_path(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()


def _ell(ctx, x, y, rx, ry, rgb, outline=False, lw=1.5, lit=False):
    if lit:
        _lit_path(ctx, lambda: _ell_path(ctx, x, y, rx, ry), rgb, x - rx, x + rx, lw, outline)
        return
    _ell_path(ctx, x, y, rx, ry)
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _belly_shadow(ctx, x, y, rx, ry, rgb):
    ctx.save()
    _ell_path(ctx, x, y, rx, ry); ctx.clip()
    ctx.rectangle(x - rx, y + ry * 0.25, rx * 2, ry * 2)
    _c(ctx, shade(rgb, 0.7), 0.85); ctx.fill()
    ctx.restore()


# ---------------------------------------------------------------- khẩu hình (gốc tại tâm miệng)
def _mouth(ctx, vis, expr):
    """Viseme: A E I O U (nguyên âm), F (ph/v), X (m/b/p), T (t/d/n/l), S (s/ch/x), K (k/g/h/ng).
    Kích thước đã phóng to để đọc được ở cỡ thoại."""
    if expr == "shout":
        vis = "A"
    if vis == "X":
        end = {"smile": -2.0, "sad": 2.0, "angry": 1.0}.get(expr, 0.0)
        cur = {"smile": -3.5, "sad": 3.0, "angry": 1.5}.get(expr, 0.0)
        ctx.move_to(-7, end)
        ctx.curve_to(-2, cur, 2, cur, 7, end)
        ctx.set_line_width(2.6); _c(ctx, DARK); ctx.stroke()
        return
    if vis == "F":
        _poly(ctx, [(-5.5, -4), (5.5, -4), (5.5, -1), (-5.5, -1)], TEETH, outline=False)
        _ell(ctx, 0, 1.6, 6.0, 2.6, DARK)
        return
    if vis == "T":
        _ell(ctx, 0, 0, 6.6, 3.0, DARK)
        _poly(ctx, [(-5, -2.4), (5, -2.4), (5, -0.2), (-5, -0.2)], TEETH, outline=False)
        _ell(ctx, 0, 1.8, 3.8, 1.4, TONGUE)
        return
    if vis == "S":
        _ell(ctx, 0, 0, 7.4, 2.0, DARK)
        _poly(ctx, [(-6.5, -1.8), (6.5, -1.8), (6.5, 0), (-6.5, 0)], TEETH, outline=False)
        return
    if vis == "K":
        _ell(ctx, 0, 0, 6.8, 4.8, DARK)
        _ell(ctx, 0, 2.0, 4.4, 2.2, TONGUE)
        return
    rx, ry = {"A": (7.2, 8.4), "E": (9.2, 5.4), "I": (10.8, 3.0), "O": (5.4, 6.6), "U": (4.2, 4.8)}.get(vis, (6.8, 4.2))
    if expr == "shout":
        rx, ry = rx * 1.15, ry * 1.25
    elif expr == "smile":
        rx *= 1.15
    elif expr == "fear":
        rx *= 0.85; ry *= 1.12
    _ell(ctx, 0, 0, rx, ry, DARK)
    if ry > 3:
        _ell(ctx, 0, ry * 0.45, rx * 0.6, ry * 0.35, TONGUE)


def _head(ctx, kit, expr, mouth, beard):
    skin = _k(kit, "mau_da", "#B07A4F")
    dark_skin = shade(skin, 0.68)
    # đầu và tai (tai phía sau, bóng về phải)
    _lit_circle(ctx, 0, 0, 20, skin)
    _ell(ctx, -18, 1, 4, 5.5, shade(skin, 0.85), outline=True, lw=1.2)
    ctx.move_to(0, 0); ctx.arc(0, 0, 19, math.radians(160), math.radians(265)); ctx.close_path()
    _c(ctx, HAIR); ctx.fill()
    # mắt: lòng trắng, đồng tử, điểm sáng
    for x in (-5, 5):
        ey = -2.5
        if expr == "smile":
            ctx.arc(x, ey + 1, 3.0, math.radians(200), math.radians(340))
            ctx.set_line_width(2.0); _c(ctx, DARK); ctx.stroke()
        elif expr in ("angry", "determined"):
            _poly(ctx, [(x - 3.6, ey - 0.6), (x + 3.6, ey - 1.8), (x + 3.6, ey + 0.8), (x - 3.6, ey + 1.2)], WHITE_EYE, outline=False)
            _circle(ctx, x + 0.4, ey + 0.2, 1.8, DARK, outline=False)
        else:
            big = expr in ("shout", "fear")
            r = 3.4 if big else 2.8
            _circle(ctx, x, ey, r, WHITE_EYE, outline=False)
            _circle(ctx, x + 0.4, ey + (0.4 if expr == "sad" else 0), 1.9 if big else 1.6, DARK, outline=False)
            _circle(ctx, x - 0.8, ey - 0.8, 0.6, (1, 1, 1), outline=False)
    # lông mày dày, theo biểu cảm
    brow = {"angry": ((-9, -9), (-2, -4), (2, -4), (9, -9)),
            "determined": ((-9, -6), (-2, -6), (2, -6), (9, -6)),
            "sad": ((-9, -4), (-2, -8), (2, -8), (9, -4)),
            "fear": ((-9, -11), (-2, -12), (2, -12), (9, -11)),
            "shout": ((-9, -11), (-2, -11), (2, -11), (9, -11))}.get(expr, ((-9, -7), (-2, -8), (2, -8), (9, -7)))
    _seg(ctx, brow[0], brow[1], 3.0, DARK, outline=False)
    _seg(ctx, brow[2], brow[3], 3.0, DARK, outline=False)
    # mũi: sống sáng, bóng cánh mũi
    _seg(ctx, (10, -1), (13, 4), 2.0, dark_skin, outline=False)
    _seg(ctx, (9, 5), (13.5, 5), 1.6, shade(skin, 0.55), outline=False)
    # nếp mặt: nếp cười, nếp nhăn trán, má hóp theo biểu cảm
    if expr == "smile":
        _seg(ctx, (8, 6), (12, 12), 1.3, dark_skin, outline=False)
        _seg(ctx, (-8, 6), (-11, 12), 1.3, dark_skin, outline=False)
    if expr in ("angry", "determined", "shout"):
        _seg(ctx, (-6, 10), (-10, 16), 1.4, dark_skin, outline=False)
        _seg(ctx, (-3, -13), (3, -13), 1.2, dark_skin, outline=False)
    # cằm: bóng dưới môi
    _ell(ctx, 4, 24, 6, 2.2, shade(skin, 0.7))
    if beard:
        _poly(ctx, [(-7, 13), (10, 14), (8, 21), (3, 27), (-4, 25), (-7, 19)], DARK, outline=False)
    # miệng: phóng để đọc ở cỡ nhỏ
    ctx.save(); ctx.translate(7, 11); ctx.scale(1.6, 1.6)
    _mouth(ctx, mouth, expr)
    ctx.restore()


def _helmet(ctx, kit):
    """Mũ trụ quan: vòm kim loại có vành và núm; không dùng nón nhọn."""
    trim = _k(kit, "mau_vien", "#FFD54F")
    metal = mix(BRONZE, (0.5, 0.4, 0.2), 0.2)

    def dome():
        ctx.move_to(-21, -6)
        ctx.curve_to(-24, -28, -12, -36, 0, -36)
        ctx.curve_to(12, -36, 24, -28, 21, -6)
        ctx.close_path()
    _lit_path(ctx, dome, metal, -21, 21, lw=2)
    _lit_poly(ctx, [(-26, -6), (26, -6), (21, -1.5), (-21, -1.5)], shade(metal, 0.85), lw=1.5)
    _seg(ctx, (-20, -12), (20, -12), 1.8, trim, outline=False)
    _circle(ctx, 0, -36, 2.4, trim, outline=False)


# ---------------------------------------------------------------- thân và tay
def _L(H, S, n, t, k, wh, ws):
    bx, by = H[0] + (S[0] - H[0]) * t, H[1] + (S[1] - H[1]) * t
    w = wh + (ws - wh) * t
    return (bx + k * w * n[0], by + k * w * n[1])


def _torso(ctx, kit, H, S, n, wh, ws):
    cloth = _k(kit, "mau_ao", "#1B5E20")
    armor = _k(kit, "mau_giap", "#5D4037")
    trim = _k(kit, "mau_vien", "#FFD54F")
    _lit_poly(ctx, [_L(H, S, n, 0, -1, wh, ws), _L(H, S, n, 0, 1, wh, ws),
                    _L(H, S, n, 1, 1, wh, ws), _L(H, S, n, 1, -1, wh, ws)], cloth)
    vest = [_L(H, S, n, 0.05, -0.95, wh, ws), _L(H, S, n, 0.05, 0.95, wh, ws),
            _L(H, S, n, 0.92, 0.95, wh, ws), _L(H, S, n, 0.92, -0.95, wh, ws)]
    _lit_poly(ctx, vest, armor, lw=1.5)
    for i in range(1, 4):
        t = 0.05 + i * 0.22
        _seg(ctx, _L(H, S, n, t, -0.9, wh, ws), _L(H, S, n, t, 0.9, wh, ws), 1.2, shade(armor, 0.65), outline=False)
    _seg(ctx, _L(H, S, n, 0.92, -0.95, wh, ws), _L(H, S, n, 0.92, 0.95, wh, ws), 2, trim, outline=False)
    _seg(ctx, _L(H, S, n, 0.05, -0.95, wh, ws), _L(H, S, n, 0.05, 0.95, wh, ws), 2, trim, outline=False)
    for sgn in (-1, 1):
        sp = _L(H, S, n, 1, sgn, wh, ws)
        _lit_circle(ctx, sp[0], sp[1], 10, armor, lw=1.5)


def _limb(ctx, a, b, c, w, col):
    _seg(ctx, a, b, w, col); _seg(ctx, b, c, w - 1, col)


def _glaive(ctx, hand, t, kit):
    trim = _k(kit, "mau_vien", "#FFD54F")
    a = math.radians(t)
    d = (math.sin(a), -math.cos(a))
    n = (-d[1], d[0])
    back = (hand[0] - d[0] * 30, hand[1] - d[1] * 30)
    tip = (hand[0] + d[0] * 95, hand[1] + d[1] * 95)
    _seg(ctx, back, tip, 3.5, WOOD)
    _seg(ctx, (hand[0] - d[0] * 8, hand[1] - d[1] * 8), (hand[0] + d[0] * 8, hand[1] + d[1] * 8), 2.2, trim, outline=False)
    blade = [(tip[0] - d[0] * 6, tip[1] - d[1] * 6),
             (tip[0] + d[0] * 26 + n[0] * 11, tip[1] + d[1] * 26 + n[1] * 11),
             (tip[0] + d[0] * 12 + n[0] * 16, tip[1] + d[1] * 12 + n[1] * 16),
             (tip[0] - d[0] * 2 + n[0] * 4, tip[1] - d[1] * 2 + n[1] * 4)]
    _lit_poly(ctx, blade, mix(IRON, (0.35, 0.5, 0.4), 0.15), lw=1.5)
    _seg(ctx, blade[3], blade[2], 1.2, (0.92, 0.94, 0.92), outline=False)


# ---------------------------------------------------------------- ngựa
def _horse(ctx, kit, anim, ph):
    run = anim in ("run", "attack")
    walk = anim == "walk"
    amp = 32 if run else (16 if walk else 0.0)
    s = math.sin(TAU * ph)
    bob = (5 if run else 2.5) * abs(s) if anim != "idle" else 0.6 * s
    cloth = _k(kit, "mau_co", "#1B5E20")
    trim = _k(kit, "mau_vien", "#FFD54F")
    dark = shade(HORSE, 0.7)

    def leg(x, off, col):
        a = amp * math.sin(TAU * (ph + off))
        top = (x, -66 - bob)
        knee = _pt(top, a, 33)
        foot = _pt(knee, a * 0.4, 33)
        _seg(ctx, top, knee, 9, col); _seg(ctx, knee, foot, 7, col)
        _seg(ctx, (knee[0] - 3, knee[1]), (knee[0] + 3, knee[1]), 2, shade(col, 0.6), outline=False)
        _poly(ctx, [(foot[0] - 4, foot[1] - 2), (foot[0] + 6, foot[1] - 2), (foot[0] + 6, foot[1] + 2), (foot[0] - 4, foot[1] + 2)], DARK, lw=1)

    # chân xa (sau thân, tối hơn), chân gần vẽ sau khi có thân
    leg(-48, 0.5, dark); leg(-34, 0.0, dark)
    ctx.move_to(-70, -92 - bob); ctx.curve_to(-96, -80, -98, -50, -92, -40)
    ctx.set_line_width(7); _c(ctx, MANE); ctx.stroke()
    _ell(ctx, -6, -88 - bob, 68, 27, HORSE, outline=True, lw=2, lit=True)
    _belly_shadow(ctx, -6, -88 - bob, 68, 27, HORSE)
    _ell_path(ctx, -6, -88 - bob, 68, 27)
    ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    nod = 4 * s if run else 0
    _lit_poly(ctx, [(38, -100 - bob), (64, -140 - bob + nod), (84, -132 - bob + nod), (58, -92 - bob)], HORSE)
    _seg(ctx, (64, -140 - bob + nod), (50, -104 - bob), 5, MANE, outline=False)
    _lit_poly(ctx, [(64, -146 - bob + nod), (98, -127 - bob + nod), (94, -114 - bob + nod), (66, -122 - bob + nod)], HORSE)
    _poly(ctx, [(66, -146 - bob + nod), (70, -158 - bob + nod), (75, -145 - bob + nod)], dark)
    _circle(ctx, 80, -134 - bob + nod, 2.2, DARK, outline=False)
    _circle(ctx, 79.4, -134.8 - bob + nod, 0.7, (1, 1, 1), outline=False)
    _seg(ctx, (92, -122 - bob + nod), (96, -119 - bob + nod), 1.6, DARK, outline=False)
    # chân gần: vẽ sau thân nhưng trước yên; tối hơn một chút để tách khỏi người cưỡi
    leg(30, 0.25, shade(HORSE, 0.9)); leg(44, 0.75, shade(HORSE, 0.9))
    _lit_poly(ctx, [(-34, -112 - bob), (22, -112 - bob), (18, -92 - bob), (-30, -92 - bob)], cloth, lw=1.5)
    _seg(ctx, (-30, -93 - bob), (18, -93 - bob), 3, trim, outline=False)
    _lit_poly(ctx, [(-22, -118 - bob), (12, -118 - bob), (14, -110 - bob), (-18, -110 - bob)], (0.35, 0.22, 0.12), lw=1.5)


def _rider(ctx, kit, anim, ph, expr, mouth):
    run = anim in ("run", "attack")
    s = math.sin(TAU * ph)
    bob = (5 if run else 2.5) * abs(s) if anim != "idle" else 0.0
    lean = 12 if anim == "attack" else (10 if run else 3)
    l = math.radians(lean)
    u = (math.sin(l), -math.cos(l))
    n = (math.cos(l), math.sin(l))
    cloth = _k(kit, "mau_ao", "#1B5E20")
    skin = _k(kit, "mau_da", "#B07A4F")
    pants = shade(cloth, 0.6)
    H = (-4, -120 - bob)
    S = (H[0] + u[0] * 34, H[1] + u[1] * 34)
    Hd = (S[0] + u[0] * 14, S[1] + u[1] * 14)

    K = (H[0] + 22, H[1] + 12); F = (K[0] + 4, K[1] + 28)
    _seg(ctx, H, K, 9, pants); _seg(ctx, K, F, 8, pants)
    _poly(ctx, [(F[0] - 3, F[1]), (F[0] + 9, F[1] - 1), (F[0] + 9, F[1] + 3), (F[0] - 3, F[1] + 3)], DARK, lw=1)

    sw = 6 * s if anim != "idle" else 0
    eb = (S[0] - 6 + sw, S[1] + 22); hb = (S[0] + 4 + sw, S[1] + 36)
    _limb(ctx, S, eb, hb, 7, shade(cloth, 0.8))
    _circle(ctx, hb[0], hb[1], 3.2, skin, lw=1)

    _torso(ctx, kit, H, S, n, 12, 11)

    if anim == "attack":
        t = -70 + 210 * min(1.0, ph / 0.45) if ph < 0.45 else 140 - 30 * min(1.0, (ph - 0.45) / 0.55)
    else:
        t = 58 + 4 * s if anim != "dead" else 20
    ta = math.radians(t)
    hand = (S[0] + math.sin(ta) * 18 + 4, S[1] - math.cos(ta) * 18 + 12)
    e = ((S[0] + hand[0]) / 2 + 4, (S[1] + hand[1]) / 2 + 8)
    _limb(ctx, S, e, hand, 7, cloth)
    _circle(ctx, hand[0], hand[1], 3.2, skin, lw=1)
    _glaive(ctx, hand, t, kit)

    ctx.save(); ctx.translate(Hd[0], Hd[1]); ctx.scale(0.62, 0.62)
    _head(ctx, kit, expr, mouth, beard=True)
    _helmet(ctx, kit)
    ctx.restore()


def _full(ctx, kit, anim, ph, expr, mouth):
    rot = 0.0
    if anim == "die":
        rot = -95 * min(1.0, ph * 1.3)
    elif anim == "dead":
        rot = -95
    # bóng đổ dưới chân
    ctx.save(); ctx.translate(-6, 0); ctx.scale(1, 0.1); ctx.arc(0, 0, 120, 0, TAU); ctx.restore()
    _c(ctx, SHADOW, 0.28); ctx.fill()
    if rot:
        ctx.translate(-10, 0); ctx.rotate(math.radians(rot)); ctx.translate(10, 0)
    if anim == "dead":
        _horse(ctx, kit, "idle", 0.0)
        _rider(ctx, kit, "dead", 0.0, "sad", "X")
        return
    _horse(ctx, kit, anim, ph)
    _rider(ctx, kit, anim, ph, expr, mouth)


# ---------------------------------------------------------------- cận cảnh nửa người
def _bust_body(ctx, kit, br):
    """Vai tròn, tay áo hai bên, cổ áo có viền; không còn dáng thùng gỗ."""
    cloth = _k(kit, "mau_ao", "#1B5E20")
    armor = _k(kit, "mau_giap", "#5D4037")
    trim = _k(kit, "mau_vien", "#FFD54F")
    skin = _k(kit, "mau_da", "#B07A4F")
    shoulders = [(-44, 62), (-42, 34), (-34, 16), (-20, 6), (-8, 2), (8, 2), (20, 6), (34, 16), (42, 34), (44, 62)]
    _lit_poly(ctx, shoulders, cloth, lw=2)
    # tay áo hai bên (ống tay rủ xuống, bóng về phải)
    _lit_poly(ctx, [(-44, 24), (-30, 20), (-32, 58), (-46, 62)], shade(cloth, 0.9), lw=1.5)
    _lit_poly(ctx, [(44, 24), (30, 20), (32, 58), (46, 62)], shade(cloth, 0.8), lw=1.5)
    # giáp vai
    _lit_circle(ctx, -30, 14, 9, armor, lw=1.5)
    _lit_circle(ctx, 30, 14, 9, armor, lw=1.5)
    _seg(ctx, (-30, 14), (-30, 24), 1.2, shade(armor, 0.6), outline=False)
    _seg(ctx, (30, 14), (30, 24), 1.2, shade(armor, 0.6), outline=False)
    # cổ và cổ áo chữ V có viền vàng
    _poly(ctx, [(-8, -18), (8, -18), (10, -2), (-10, -2)], shade(skin, 0.85), lw=1.5)
    _poly(ctx, [(-18, -4), (18, -4), (0, 12)], cloth, lw=1.5)
    _seg(ctx, (-18, -4), (0, 12), 2, trim, outline=False)
    _seg(ctx, (18, -4), (0, 12), 2, trim, outline=False)
    # nếp áo giữa và bóng đổ dưới cằm lên cổ
    _seg(ctx, (0, 14), (0, 60), 1.2, shade(cloth, 0.6), outline=False)
    _poly(ctx, [(-10, -2), (10, -2), (10, 2), (-10, 2)], shade(skin, 0.5), outline=False)


def _bust(ctx, kit, expr, mouth, ph):
    br = 1.2 * math.sin(TAU * ph)
    _bust_body(ctx, kit, br)
    ctx.save(); ctx.translate(0, -36 + br * 0.3); ctx.scale(1.25, 1.25)
    _head(ctx, kit, expr, mouth, beard=True)
    _helmet(ctx, kit)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc chạm đất, 100 đơn vị = 1,8 m.
    view="bust": nửa người cho cảnh thoại, gốc giữa ngực.
    mouth: A E I O U F X T S K (viseme)."""
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth, ph)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
