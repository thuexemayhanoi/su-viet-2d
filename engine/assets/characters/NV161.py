# -*- coding: utf-8 -*-
"""NV161 Sơn Thọ — tướng hoạn quan nhà Minh (năm 1424), cưỡi ngựa, không binh khí.
Phong cách cắt giấy 2D Sử Việt, vẽ bằng cairo. Không đọc file, không random toàn cục."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV161", "ten": "Sơn Thọ", "height": 1.0}

TAU = math.tau
LIGHT = (-0.6, -0.8)
CHAR_RGB = hex2rgb("#C0392B")
HAIR_DARK = (0.08, 0.07, 0.07)
CAP_BLACK = (0.10, 0.10, 0.12)
CAP_EDGE = (0.42, 0.40, 0.44)
BRASS = (0.85, 0.66, 0.30)
LIP = (0.62, 0.30, 0.24)

VIS = {
    "X": (0.20, 0.00, "line"),
    "A": (0.26, 0.32, "open"),
    "E": (0.34, 0.15, "open"),
    "I": (0.36, 0.03, "line"),
    "O": (0.17, 0.21, "ring"),
    "U": (0.11, 0.12, "ring"),
    "F": (0.28, 0.12, "teeth"),
}
EXPR_CURVE = {"neutral": 0.02, "angry": -0.05, "determined": -0.03, "sad": -0.16,
              "shout": 0.0, "smile": 0.18, "fear": -0.03}
EXPR_EYE = {"neutral": (0.07, 0.0, 0.0), "angry": (0.05, 0.16, 0.0), "determined": (0.06, 0.09, 0.0),
            "sad": (0.07, -0.14, 0.0), "shout": (0.10, 0.12, 0.05), "smile": (0.03, 0.0, 0.0),
            "fear": (0.12, -0.05, 0.10)}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _pp(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=1.6, a=1.0):
    ctx.save()
    ctx.translate(x, y); ctx.scale(max(rx, 0.01), max(ry, 0.01)); ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _toon(ctx, path, cx, cy, rad, rgb, k=0.66):
    ctx.save()
    path(ctx); ctx.clip()
    ctx.set_fill_rule(1)
    ctx.rectangle(cx - 400, cy - 400, 800, 800)
    ctx.new_sub_path()
    ctx.arc(cx + LIGHT[0] * rad * 0.45, cy + LIGHT[1] * rad * 0.45, rad, 0, TAU)
    _c(ctx, shade(rgb, k))
    ctx.fill()
    ctx.restore()


def _cast(ctx, path, dx, dy, a=0.22):
    ctx.save()
    ctx.translate(dx, dy)
    path(ctx)
    _c(ctx, (0.0, 0.0, 0.0), a)
    ctx.fill()
    ctx.restore()


def _ground_shadow(ctx, x, w, a=0.30):
    _ell(ctx, x, 0, w, w * 0.12, (0.0, 0.0, 0.0), outline=False, a=a)


# ---------------------------------------------------------------- khuôn mặt
def _face(ctx, cx, cy, R, skin, expr, mouth, front):
    def P(u, v):
        return (cx + u * R, cy + v * R)
    eo, tilt, lift = EXPR_EYE.get(expr, EXPR_EYE["neutral"])
    lip_rgb = mix(skin, LIP, 0.55)
    lw_b = max(1.4, 3.0 * R / 30)
    if front:
        eyes = [(-0.36, -0.10), (0.36, -0.10)]
        brows = [((-0.60, -0.30 - 0.20 * tilt), (-0.14, -0.36 + tilt - lift)),
                 ((0.14, -0.36 + tilt - lift), (0.60, -0.30 - 0.20 * tilt))]
        mpos = (0.0, 0.52)
        for sx in (-0.62, 0.62):   # má hồng
            _ell(ctx, *P(sx, 0.30), 0.17 * R, 0.10 * R, (0.85, 0.40, 0.35), outline=False, a=0.22)
    else:
        eyes = [(0.36, -0.10)]
        brows = [((0.10, -0.36 + tilt - lift), (0.60, -0.30 - 0.20 * tilt))]
        mpos = (0.56, 0.52)
    for (a, b) in brows:
        _seg(ctx, P(*a), P(*b), lw_b, HAIR_DARK, outline=False)
    for (u, v) in eyes:
        ey = max(0.04, eo) * R
        _ell(ctx, *P(u, v), 0.20 * R, ey, (0.97, 0.95, 0.92), outline=False)
        _ell(ctx, *P(u + 0.03, v), 0.11 * R, ey * 0.95, (0.04, 0.03, 0.03), outline=False)
        _circle(ctx, *P(u + 0.01, v - 0.03), max(0.9, 0.035 * R), (1, 1, 1), outline=False)
        _seg(ctx, P(u - 0.22, v - ey / R - 0.01), P(u + 0.22, v - ey / R - 0.01),
             max(1.0, 1.3 * R / 30), shade(skin, 0.35), outline=False)
    nk = shade(skin, 0.60)
    if front:
        _poly(ctx, [P(0.0, -0.08), P(0.17, 0.20), P(-0.04, 0.22)], shade(skin, 0.82), outline=False)
        _seg(ctx, P(0.0, -0.05), P(-0.10, 0.18), max(1.0, 1.4 * R / 30), nk, outline=False)
        _seg(ctx, P(-0.10, 0.18), P(0.08, 0.20), max(1.0, 1.2 * R / 30), nk, outline=False)
    else:
        _circle(ctx, *P(0.04, 0.12), 0.22 * R, shade(skin, 0.9), outline=False)
        _poly(ctx, [P(0.86, 0.02), P(1.18, 0.18), P(0.92, 0.26)], skin, lw=1.2)
    w, h, kind = VIS.get(mouth, VIS["X"])
    if expr in ("shout", "fear") and mouth == "X":
        w, h, kind = 0.14, 0.16, "open"
    c = EXPR_CURVE.get(expr, 0.0)
    mx, my = P(*mpos)
    wr, hr = w * R, h * R
    if kind == "line":
        ctx.move_to(mx - wr, my - c * R)
        ctx.curve_to(mx - wr * 0.3, my + c * R * 2.2, mx + wr * 0.3, my + c * R * 2.2, mx + wr, my - c * R)
        ctx.set_line_width(max(1.5, 2.2 * R / 30)); ctx.set_line_cap(1); _c(ctx, (0.25, 0.08, 0.06)); ctx.stroke()
    elif kind == "open":
        _ell(ctx, mx, my - c * R * 0.4, wr, max(hr, 0.9), (0.20, 0.05, 0.04), outline=True, lw=max(1.0, R / 18))
        if hr > 1.5:
            _ell(ctx, mx, my + hr * 0.5, wr * 0.6, hr * 0.35, (0.82, 0.40, 0.38), outline=False)
    elif kind == "ring":
        _ell(ctx, mx, my, wr, hr, lip_rgb, lw=max(1.1, R / 20))
        _ell(ctx, mx, my, wr * 0.55, hr * 0.55, (0.12, 0.04, 0.03), outline=False)
    elif kind == "teeth":
        _poly(ctx, [(mx - wr, my - hr * 0.6), (mx + wr, my - hr * 0.6), (mx + wr, my + hr * 0.3), (mx - wr, my + hr * 0.3)],
              (0.98, 0.97, 0.93), lw=1.2)
        _seg(ctx, (mx - wr, my - hr * 0.15), (mx + wr, my - hr * 0.15), 0.9, (0.25, 0.08, 0.06), outline=False)


# ---------------------------------------------------------------- mũ ô sa
def _wing_cap(ctx, hx, hy, R):
    top = hy - R * 0.92
    for sgn in (-1, 1):
        x0 = hx + sgn * R * 0.55
        pts = [(x0, top + R * 0.10), (x0 + sgn * R * 1.05, top - R * 0.12),
               (x0 + sgn * R * 1.10, top + R * 0.02), (x0, top + R * 0.22)]
        _poly(ctx, pts, CAP_BLACK, lw=1.4)
        _seg(ctx, (x0 + sgn * R * 0.12, top + R * 0.06), (x0 + sgn * R * 0.95, top - R * 0.06),
             1.0, CAP_EDGE, outline=False)
    _poly(ctx, [(hx - R * 0.72, top + R * 0.22), (hx + R * 0.72, top + R * 0.22),
                (hx + R * 0.62, top - R * 0.36), (hx - R * 0.62, top - R * 0.36)], CAP_BLACK, lw=1.6)
    _poly(ctx, [(hx - R * 0.66, top - R * 0.30), (hx - R * 0.30, top - R * 0.30),
                (hx - R * 0.34, top + R * 0.20), (hx - R * 0.70, top + R * 0.20)], (0.20, 0.20, 0.24), outline=False)
    _seg(ctx, (hx - R * 0.70, top + R * 0.20), (hx + R * 0.70, top + R * 0.20), 1.8, BRASS, outline=False)
    _circle(ctx, hx, top - R * 0.05, R * 0.08, BRASS, outline=False)


# ---------------------------------------------------------------- ngựa
def _horse(ctx, anim, ph, kit, dead=False, fall=0.0):
    coat = (0.42, 0.28, 0.17)
    dark = shade(coat, 0.70)
    run = anim in ("run", "attack")
    amp = 32 if run else (14 if anim == "walk" else 4)
    s = math.sin(TAU * ph)
    bob = (5 if run else 2) * abs(s) if not dead else 0.0
    ctx.save()
    if dead:
        ctx.translate(0, -30); ctx.rotate(math.radians(-82))
    elif fall > 0:
        ctx.translate(50, 0); ctx.rotate(math.radians(-14 * fall)); ctx.translate(-50, 14 * fall)

    def legs(xs, col, offs, front):
        for x, off in zip(xs, offs):
            a = amp * math.sin(TAU * (ph + off))
            top = (x, -78 - bob)
            k = _pt(top, a, 34)
            bend = (-28 if front else 28) * max(0.0, math.cos(TAU * (ph + off))) * (amp / 32.0)
            f = _pt(k, a * 0.4 + bend, 30)
            _seg(ctx, top, k, 9, col); _seg(ctx, k, f, 6.5, col)
            _circle(ctx, k[0], k[1], 3.2, shade(col, 0.85), lw=1)
            _poly(ctx, [(f[0] - 4, f[1]), (f[0] + 7, f[1] - 1), (f[0] + 7, f[1] + 4), (f[0] - 4, f[1] + 4)],
                  (0.12, 0.08, 0.05), lw=1)

    legs((-44, 38), dark, (0.5, 0.0), False)
    sw = 9 * math.sin(TAU * ph - 0.8) if anim != "idle" else 3 * s
    ctx.move_to(-66, -96 - bob)
    ctx.curve_to(-92, -88, -98 + sw, -58 + 5 * s, -90 + sw * 1.4, -38 + 5 * s)
    ctx.set_line_width(7); _c(ctx, (0.10, 0.07, 0.05)); ctx.stroke()

    def body(c):
        c.save(); c.translate(-4, -90 - bob); c.scale(1.0, 0.42); c.arc(0, 0, 70, 0, TAU); c.restore()
    body(ctx)
    _c(ctx, coat); ctx.fill_preserve(); ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    _toon(ctx, body, -4, -90 - bob, 62, coat, 0.70)
    _ell(ctx, -22, -116 - bob, 34, 8, shade(coat, 1.15), outline=False, a=0.5)
    nod = (4 if run else 2) * s
    _poly(ctx, [(36, -104 - bob), (60, -146 - bob + nod), (80, -140 - bob + nod), (62, -88 - bob)], coat)
    _poly(ctx, [(60, -150 - bob + nod), (98, -128 - bob + nod), (96, -116 - bob + nod), (66, -128 - bob + nod)], coat)
    _poly(ctx, [(76, -144 - bob + nod), (84, -158 - bob + nod), (88, -142 - bob + nod)], dark, lw=1.2)  # tai
    _seg(ctx, (58, -148 - bob + nod), (34, -106 - bob), 7, HAIR_DARK, outline=False)
    _seg(ctx, (60, -150 - bob + nod), (44, -122 - bob + nod * 0.5), 4, HAIR_DARK, outline=False)
    _seg(ctx, (96, -121 - bob + nod), (94, -120 - bob + nod), 4, (0.12, 0.08, 0.06), outline=False)  # mõm
    _circle(ctx, 76, -138 - bob + nod, 2.4, (0.02, 0.02, 0.02), outline=False)
    legs((-36, 50), coat, (0.0, 0.5), True)
    _poly(ctx, [(-30, -112 - bob), (24, -112 - bob), (20, -94 - bob), (-26, -94 - bob)], CHAR_RGB, lw=1.4)
    _seg(ctx, (-30, -96 - bob), (24, -96 - bob), 3, hex2rgb(kit.get("mau_vien", "#212121")), outline=False)
    ctx.restore()


# ---------------------------------------------------------------- người cưỡi
def _rider(ctx, kit, anim, ph, skin, cloth, armor, trim, expr, mouth):
    run = anim in ("run", "attack")
    s = math.sin(TAU * ph)
    bob = (4 if run else 1.5) * abs(s) if anim != "idle" else 0.8 * s
    hip = (-6, -128 - bob)
    lean = (14 if run else 6) + (2 * s if anim == "walk" else 0)
    if anim == "attack":
        lean = 8
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 14)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    pants = shade(cloth, 0.6)

    def leg(sw, col):
        k = (hip[0] + 14 + sw * 4, hip[1] + 16)
        f = (hip[0] + 16 + sw * 3, hip[1] + 42 + abs(sw) * 0.5)
        _seg(ctx, hip, k, 10, col); _seg(ctx, k, f, 8.5, col)
        _circle(ctx, k[0], k[1], 4, shade(col, 0.85), lw=1)
        _poly(ctx, [(f[0] - 3, f[1] - 2), (f[0] + 10, f[1] - 2), (f[0] + 10, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.12, 0.08, 0.06), lw=1)
    leg(-s * 3 if run else 0, shade(pants, 0.80))

    def arm(angle, col, length=17):
        e = _pt(sh, angle[0], length)
        h = _pt(e, angle[0] + angle[1], length - 1)
        _seg(ctx, sh, e, 9, col); _seg(ctx, e, h, 8, col)
        _seg(ctx, e, _pt(e, angle[0] + angle[1], 6), 9, shade(col, 0.75), outline=False)
        _circle(ctx, h[0], h[1], 3.8, skin, lw=1)
        return h
    if anim == "attack":
        arm((110, -10), shade(cloth, 0.8))
    else:
        arm((60 + 12 * s if run else 62, 20), shade(cloth, 0.8))
    torso = [(hip[0] - 12 * n[0], hip[1] - 12 * n[1]), (hip[0] + 12 * n[0], hip[1] + 12 * n[1]),
             (sh[0] + 11 * n[0], sh[1] + 11 * n[1]), (sh[0] - 11 * n[0], sh[1] - 11 * n[1])]
    _cast(ctx, lambda c: _pp(c, torso), 6, 2, 0.16)
    _poly(ctx, torso, cloth)
    _toon(ctx, lambda c: _pp(c, torso), (hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2, 26, cloth, 0.66)
    vest = [(sh[0] - 10 * n[0], sh[1] - 10 * n[1]), (sh[0] + 10 * n[0], sh[1] + 10 * n[1]),
            (hip[0] + 11 * n[0], hip[1] + 4 * n[1] + 2), (hip[0] - 10 * n[0], hip[1] - 8 * n[1] + 6)]
    _poly(ctx, vest, armor, lw=1.4)
    for i in range(1, 4):
        t = i / 4
        a1 = mix(vest[0], vest[3], t); a2 = mix(vest[1], vest[2], t)
        _seg(ctx, a1, a2, 1.2, shade(armor, 0.6), outline=False)
    _seg(ctx, (hip[0] - 13, hip[1] - 1), (hip[0] + 13, hip[1] - 1), 3.6, trim, outline=False)
    leg(s * 3 if run else 0, pants)
    _seg(ctx, sh, head, 6, shade(skin, 0.85), outline=False)
    _circle(ctx, head[0], head[1], 11.5, skin)
    _ell(ctx, head[0] - 3, head[1] - 4, 4, 2.5, (1, 1, 1), outline=False, a=0.14)
    _face(ctx, head[0], head[1], 11.5, skin, expr, mouth, front=False)
    _wing_cap(ctx, head[0] - 1, head[1], 11.5)
    if anim == "attack":
        arm((100, -20 + 10 * math.sin(math.pi * min(1.0, ph * 1.4))), cloth)
    else:
        arm((58 + (4 * s if run else 0), 28), cloth)


# ---------------------------------------------------------------- cận cảnh nửa người
def _bust(ctx, kit, expr, mouth, skin, cloth, armor, trim):
    R = 28.0
    hx, hy = 0.0, -44.0
    shoulder = [(-64, 2), (-60, -14), (-46, -24), (-16, -30), (16, -30), (46, -24), (60, -14), (64, 2)]
    _cast(ctx, lambda c: _pp(c, shoulder), 6, 3, 0.18)
    _poly(ctx, shoulder, cloth)
    _toon(ctx, lambda c: _pp(c, shoulder), 0, -10, 62, cloth, 0.66)
    neck = [(-12, -30), (12, -30), (13, -40), (-13, -40)]
    _poly(ctx, neck, shade(skin, 0.88), lw=1.5)
    plate = [(-38, -22), (38, -22), (34, 2), (-34, 2)]
    _poly(ctx, plate, armor, lw=1.6)
    for i in range(6):
        y = -18 + i * 4
        _seg(ctx, (-34 + i * 0.5, y), (34 - i * 0.5, y), 1.0, shade(armor, 0.6), outline=False)
    for x in range(-30, 31, 10):
        _seg(ctx, (x, -22), (x, 2), 1.0, shade(armor, 0.6), outline=False)
    _poly(ctx, [(-22, -30), (22, -30), (6, -12), (-6, -12)], trim, lw=1.4)
    for sgn in (-1, 1):
        _poly(ctx, [(sgn * 56, -12), (sgn * 66, -10), (sgn * 70, 22), (sgn * 58, 26)], shade(cloth, 0.84), lw=1.6)
        _seg(ctx, (sgn * 66, 10), (sgn * 68, 22), 3, trim, outline=False)
    for sgn in (-1, 1):   # hai tai
        _circle(ctx, hx + sgn * R * 0.94, hy + 2, 5.5, shade(skin, 0.88 if sgn > 0 else 0.78), lw=1.2)
    _circle(ctx, hx, hy, R, skin)
    _toon(ctx, lambda c: (c.new_path(), c.arc(hx, hy, R, 0, TAU)), hx, hy, R * 1.05, skin, 0.72)
    _face(ctx, hx, hy, R, skin, expr, mouth, front=True)
    _wing_cap(ctx, hx, hy, R)


# ---------------------------------------------------------------- hàm chính
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    kit = kit or {}
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    armor = hex2rgb(kit.get("mau_giap", "#757575"))
    trim = hex2rgb(kit.get("mau_vien", "#212121"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth, skin, cloth, armor, trim)
        ctx.restore()
        return
    _ground_shadow(ctx, 0, 100, 0.34)
    if anim == "dead":
        _horse(ctx, "idle", 0.0, kit, dead=True)
        ctx.save(); ctx.translate(-70, -14); ctx.rotate(math.radians(-80))
        _rider(ctx, kit, "idle", 0.0, skin, cloth, armor, trim, "sad", "X")
        ctx.restore()
    elif anim == "die":
        t = min(1.0, ph * 1.3)
        _horse(ctx, "idle", 0.0, kit, fall=t)
        ctx.save()
        ctx.translate(-6, -128)
        ctx.rotate(math.radians(-95 * t))
        ctx.translate(6, 128)
        _rider(ctx, kit, "idle", 0.0, skin, cloth, armor, trim, "fear", "A")
        ctx.restore()
    else:
        hanim = anim if anim in ("walk", "run", "attack") else "idle"
        _horse(ctx, hanim, ph, kit)
        _rider(ctx, kit, anim, ph, skin, cloth, armor, trim, expr, mouth)
    ctx.restore()
