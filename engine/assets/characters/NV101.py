# -*- coding: utf-8 -*-
"""NV101 - Nguyễn Khoái, tướng nhà Trần (1288), cưỡi ngựa, dùng đao. Cắt giấy "Sử Việt 2D".
Nguồn sáng: phía trên bên phải; phần khuất sáng (trái, dưới) tô tối."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, _helmet, _weapon,
                        hex2rgb, shade, mix, OUTLINE, pose)

_ARMED = [True]     # draw(..., armed=False): cảnh trong nhà / đời thường → cất vũ khí


def _weapon_if(*args, **kw):
    if _ARMED[0]:
        return _weapon(*args, **kw)

# bust_eye: tầm mắt khung cận (đầu bán kính 34 tâm y=-14 → mắt ≈ -16); dò cổ tự động bị quai nón làm sai (P32 T51-S03)
META = {"id": "NV101", "ten": "Nguyễn Khoái", "height": 1.0, "bust_eye": -16.0}

TAU = math.tau
_MOUTH_SET = ("X", "A", "E", "I", "O", "U", "F")
_EXPRS = ("neutral", "angry", "determined", "sad", "shout", "smile", "fear")
_HORSE_COAT = hex2rgb("#873600")
_KIT_DEFAULT = {"mu": "conical_bronze", "khien": "rattan_round", "mau_ao": "#B71C1C",
                "mau_giap": "#5D4037", "mau_vien": "#FFC107", "mau_da": "#C68E5A",
                "mau_co": "#B71C1C"}
_DARK = (0.10, 0.07, 0.05)
_HAIR = (0.12, 0.09, 0.07)
_LIP = (0.55, 0.22, 0.18)

_BROW = {"neutral": (-0.30, -0.30), "angry": (-0.20, -0.50), "determined": (-0.24, -0.42),
         "sad": (-0.42, -0.20), "shout": (-0.46, -0.46), "smile": (-0.34, -0.34), "fear": (-0.48, -0.48)}
_CORNER = {"neutral": 0.0, "angry": 0.05, "determined": 0.02, "sad": 0.12,
           "shout": 0.05, "smile": -0.12, "fear": 0.02}
_MOUTH_OPEN = {"A": (0.15, 0.19), "E": (0.20, 0.11), "I": (0.22, 0.06),
               "O": (0.11, 0.13), "U": (0.09, 0.09)}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, p, rx, ry, rgb, outline=False, lw=1.5):
    ctx.save()
    ctx.translate(p[0], p[1]); ctx.scale(max(rx, 1e-3), max(ry, 1e-3))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _shadow(ctx, x, y, rx, ry, a=0.42):
    ctx.save()
    ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.05, 0.03, 0.02, a * 0.6)
    ctx.fill()
    ctx.save()
    ctx.translate(x - rx * 0.18, y); ctx.scale(rx * 0.62, ry * 0.75); ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.05, 0.03, 0.02, min(0.85, a * 1.5))
    ctx.fill()


def _limb(ctx, a, b, w, col, lit):
    _seg(ctx, a, b, w, col)
    _seg(ctx, (a[0] - w * 0.22, a[1]), (b[0] - w * 0.22, b[1]), w * 0.30, shade(col, 0.72), outline=False)
    if lit:
        _seg(ctx, (a[0] + w * 0.24, a[1]), (b[0] + w * 0.24, b[1]), w * 0.20, shade(col, 1.15), outline=False)


def _rim(ctx, p, r, ang0, ang1, lw=1.6):
    ctx.arc(p[0], p[1], r, ang0, ang1)
    ctx.set_line_width(lw); _c(ctx, (1.0, 0.92, 0.70), 0.75); ctx.stroke()


# ---------------------------------------------------------------- khuôn mặt
def _face(ctx, cx, cy, R, skin, expr, mouth, beard):
    def P(x, y):
        return (cx + x * R, cy + y * R)
    lw = max(1.2, R * 0.14)
    _ell(ctx, P(-0.42, 0.10), 0.20 * R, 0.55 * R, shade(skin, 0.80))
    _ell(ctx, P(0.22, 0.22), 0.24 * R, 0.16 * R, shade(skin, 1.08))
    _ell(ctx, P(-0.34, -0.02), 0.13 * R, 0.09 * R, shade(skin, 0.92))
    _ell(ctx, P(0.62, 0.02), 0.13 * R, 0.20 * R, shade(skin, 0.90))   # má xa: bỏ viền (cạnh mắt trông như kính)
    _seg(ctx, P(0.42, -0.10), P(0.66, 0.20), R * 0.14, shade(skin, 0.80), outline=False)
    _seg(ctx, P(0.40, -0.04), P(0.58, 0.20), max(1.0, R * 0.09), shade(skin, 0.62), outline=False)
    _seg(ctx, P(0.52, 0.12), P(0.40, 0.34), R * 0.08, shade(skin, 0.62), outline=False)
    _seg(ctx, P(0.40, 0.34), P(0.50, 0.36), max(1.0, R * 0.07), _DARK, outline=False)
    if beard:
        _poly(ctx, [P(0.20, 0.26), P(0.66, 0.22), P(0.64, 0.36), P(0.26, 0.40)], _HAIR, outline=False)
        _poly(ctx, [P(0.34, 0.50), P(0.60, 0.50), P(0.56, 0.92), P(0.42, 0.96)], _HAIR, outline=False)
        _seg(ctx, P(0.24, 0.30), P(0.40, 0.34), max(1.0, R * 0.08), _HAIR, outline=False)
    for ex, ey in ((0.16, -0.08), (0.50, -0.10)):
        if expr == "fear":
            rx, ry, ir = 0.17, 0.15, 0.09
        elif expr in ("angry", "determined"):
            rx, ry, ir = 0.16, 0.08, 0.07
        elif expr == "sad":
            rx, ry, ir = 0.15, 0.09, 0.07
        elif expr == "smile":
            rx, ry, ir = 0.14, 0.05, 0.06
        else:
            rx, ry, ir = 0.15, 0.11, 0.08
        e = P(ex, ey)
        _ell(ctx, e, rx * R, ry * R, (0.97, 0.95, 0.91))
        _circle(ctx, e[0] + 0.025 * R, e[1] + 0.01 * R, ir * R, _DARK, outline=False)
        _circle(ctx, e[0] + 0.05 * R, e[1] - 0.03 * R, 0.03 * R, (1, 1, 1), outline=False)
        # mi/mày có trần theo cỡ đầu, mày nâng (21/12, báo cáo P32 T51-S03: mi + mày dính thành dải đen)
        lid_w = max(0.8, min(lw * 1.1, 0.07 * R))
        brow_w = max(1.0, min(lw * 1.9, 0.11 * R))
        _seg(ctx, P(ex - rx, ey - ry * 0.2), P(ex + rx, ey - ry * 0.2), lid_w, _DARK, outline=False)
        if expr in ("angry", "determined"):
            _seg(ctx, P(ex - rx, ey - 0.02), P(ex + rx, ey - 0.12), lid_w, _DARK, outline=False)
        elif expr == "sad":
            _seg(ctx, P(ex - rx, ey - 0.08), P(ex + rx, ey + 0.02), lid_w, _DARK, outline=False)
        elif expr == "smile":
            _seg(ctx, P(ex - rx, ey + 0.06), P(ex + rx, ey - 0.04), lid_w, _DARK, outline=False)
        outer, inner = _BROW[expr]
        _seg(ctx, P(ex - 0.15, outer - 0.07), P(ex + 0.12, inner - 0.07), brow_w, _HAIR, outline=False)
    _mouth(ctx, cx, cy, R, mouth, expr)


def _mouth(ctx, cx, cy, R, m, expr):
    def P(x, y):
        return (cx + x * R, cy + y * R)
    dark = (0.22, 0.06, 0.05)
    teeth = (0.97, 0.95, 0.90)
    c = _CORNER.get(expr, 0.0)
    my = 0.50
    if m == "X":
        a, mid, b = P(0.24, my + c), P(0.42, my + c * 0.4), P(0.60, my + c)
        _seg(ctx, a, mid, R * 0.13, dark, outline=False)
        _seg(ctx, mid, b, R * 0.13, dark, outline=False)
        _seg(ctx, P(0.26, my - 0.05 + c), P(0.58, my - 0.05 + c), max(1.0, R * 0.05), _LIP, outline=False)
    elif m == "F":
        _poly(ctx, [P(0.26, my - 0.10), P(0.58, my - 0.10), P(0.58, my - 0.01), P(0.26, my - 0.01)],
              teeth, outline=False)
        _poly(ctx, [P(0.28, my + 0.01), P(0.56, my + 0.01), P(0.54, my + 0.09), P(0.30, my + 0.09)],
              dark, outline=False)
        _seg(ctx, P(0.26, my + 0.09), P(0.56, my + 0.09), max(1.0, R * 0.05), _LIP, outline=False)
    else:
        rx, ry = _MOUTH_OPEN.get(m, _MOUTH_OPEN["A"])
        k = 1.35 if expr == "shout" else 1.0
        ox = -0.05 if m == "U" else 0.0
        _ell(ctx, P(0.42 + ox, my + c * 0.4), rx * R * k, ry * R * k, dark)
        if m in ("A", "E", "O"):
            _ell(ctx, P(0.42 + ox, my - ry * 0.55 + c * 0.4), rx * 0.80 * R * k, ry * 0.22 * R * k, teeth)
        if m == "U":
            _ell(ctx, P(0.42 + ox, my + c * 0.4), rx * 1.25 * R * k, ry * 1.25 * R * k, _LIP, outline=False)
            _ell(ctx, P(0.42 + ox, my + c * 0.4), rx * R * k, ry * R * k, dark)
        if m in ("E", "I"):
            _seg(ctx, P(0.24, my + c), P(0.30, my + c), R * 0.10, dark, outline=False)


# ---------------------------------------------------------------- thân người
def _figure(ctx, kit, p, expr, mouth, armed=True, seated=False, beard=False):
    cloth = hex2rgb(kit["mau_ao"]); armor = hex2rgb(kit["mau_giap"])
    trim = hex2rgb(kit["mau_vien"]); skin = hex2rgb(kit["mau_da"])
    flag = hex2rgb(kit["mau_co"])
    pants = shade(cloth, 0.6)
    hip = (0, -28) if seated else (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)

    def leg(lg, col):
        if seated:
            k = (hip[0] + 20, hip[1]); f = (hip[0] + 26, hip[1] + 22)
        else:
            k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _limb(ctx, hip, k, 9, col, False); _limb(ctx, k, f, 8, col, False)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.15, 0.10, 0.07), lw=1)
        if not seated:
            _shadow(ctx, f[0] + 2, 1, 9, 2.2, 0.35)

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _limb(ctx, sh, e, 7, col, False)
        _limb(ctx, e, h, 6, col, True)
        _circle(ctx, e[0], e[1], 4.0, col, lw=1)
        _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
        return e, h, a[0] + a[1]

    _poly(ctx, [(sh[0] - 3, sh[1] - 2), (sh[0] + 4, sh[1]), (hip[0] - 14, hip[1] + 38),
                (hip[0] - 36, hip[1] + 30)], shade(flag, 0.74))
    _seg(ctx, (hip[0] - 14, hip[1] + 38), (hip[0] - 36, hip[1] + 30), 2, trim, outline=False)
    eB, hB, aB = arm(p["armB"], shade(cloth, 0.74))
    if armed:
        _weapon_if(ctx, "glaive", hB, aB, kit)
    leg(p["legB"], shade(pants, 0.80))
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, cloth)
    shade_half = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] - 1 * n[0], hip[1] - 1 * n[1]),
                  (sh[0] - 1 * n[0], sh[1] - 1 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, shade_half, shade(cloth, 0.72), outline=False)
    _seg(ctx, mix(hip, sh, 0.2), mix(hip, sh, 0.7), 2.5, shade(cloth, 1.18), outline=False)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, armor, lw=1.5)
    _poly(ctx, [vest[0], mix(vest[0], vest[1], 0.5), mix(vest[2], vest[3], 0.5), vest[3]],
          shade(armor, 0.70), outline=False)
    for i in (1, 2):
        t = i / 3
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1, shade(armor, 0.6), outline=False)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, trim, outline=False)
    leg(p["legF"], pants)
    _circle(ctx, head[0], head[1], 9.5, skin)
    _face(ctx, head[0], head[1] + 2.0, 9.5, skin, expr, mouth, beard)
    _rim(ctx, head, 9.5, -1.2, -0.2)
    _helmet(ctx, kit.get("mu", "conical_bronze"), head[0], head[1], kit)
    eF, hF, aF = arm(p["armF"], cloth)
    _seg(ctx, mix(eF, hF, 0.3), mix(eF, hF, 0.7), 8, trim, outline=False)
    _circle(ctx, *mix(eF, hF, 0.5), 2.2, flag, outline=False)


# ---------------------------------------------------------------- ngựa
def _horse(ctx, coat, anim, ph):
    run = anim in ("run", "attack")
    s = math.sin(TAU * ph)
    bob = (6 if run else 2) * abs(s)
    amp = 34 if run else 18
    dark = shade(coat, 0.70)
    hoof = (0.12, 0.08, 0.05)
    mane = (0.14, 0.09, 0.06)
    feet = []

    def legs(xs, col, offs):
        for x, off in zip(xs, offs):
            a = amp * math.sin(TAU * (ph + off))
            top = (x, -70 - bob); k = _pt(top, a, 36)
            f = _pt(k, a - (30 if a > 0 else 5), 34)
            _limb(ctx, top, k, 10, col, False); _limb(ctx, k, f, 7, col, False)
            _circle(ctx, f[0], f[1] + 1, 4, hoof, outline=False)
            feet.append(f)

    legs((-48, 40), dark, (0.5, 0.0))
    ctx.move_to(-70, -92 - bob); ctx.curve_to(-95, -80, -98, -50 + 6 * s, -92, -40 + 6 * s)
    ctx.set_line_width(7); _c(ctx, (0.1, 0.07, 0.05)); ctx.stroke()
    ctx.save(); ctx.translate(-5, -88 - bob); ctx.scale(1.0, 0.45); ctx.arc(0, 0, 68, 0, TAU); ctx.restore()
    _c(ctx, coat); ctx.fill_preserve(); ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    _rim(ctx, (-5, -88 - bob), 68, -2.2, -1.2, 2.0)
    _ell(ctx, (-5, -74 - bob), 60, 12, shade(coat, 0.68))
    _seg(ctx, (-40, -112 - bob), (30, -110 - bob), 4, shade(coat, 1.22), outline=False)
    nod = 4 * s if run else 0
    _poly(ctx, [(30, -100 - bob), (54, -150 - bob + nod), (76, -146 - bob + nod), (64, -86 - bob)], coat)
    _poly(ctx, [(56, -156 - bob + nod), (76, -150 - bob + nod), (106, -130 - bob + nod),
                (102, -116 - bob + nod), (76, -124 - bob + nod), (60, -136 - bob + nod)], coat)
    _ell(ctx, (98, -124 - bob + nod), 5, 4, shade(coat, 0.8), outline=True, lw=1)
    _circle(ctx, 66, -150 - bob + nod, 6, coat, outline=False)
    _circle(ctx, 67, -151 - bob + nod, 2.0, (0.05, 0.03, 0.02), outline=False)
    _seg(ctx, (56, -156 - bob + nod), (54, -170 - bob + nod), 2.5, mane)
    for i in range(4):
        b = mix((40, -104 - bob), (60, -150 - bob + nod), i / 3)
        _seg(ctx, b, (b[0] - 8 + 3 * s, b[1] - 6), 3, mane, outline=False)
    _seg(ctx, (38, -100 - bob), (56, -140 - bob + nod), 6, (0.1, 0.07, 0.05), outline=False)
    legs((-38, 50), coat, (0.0, 0.5))
    _poly(ctx, [(-28, -108 - bob), (22, -108 - bob), (18, -94 - bob), (-24, -94 - bob)], hex2rgb("#B71C1C"))
    _seg(ctx, (-28, -95 - bob), (22, -95 - bob), 3, hex2rgb("#FFC107"), outline=False)
    for f in feet:
        _shadow(ctx, f[0], 1, 7, 1.8, 0.34)
    _shadow(ctx, -8, 0, 92, 10, 0.40)
    return bob


# ---------------------------------------------------------------- cận cảnh
def _draw_bust(ctx, kit, ph, expr, mouth):
    """Nửa người: đầu to, nón đặt cao để lộ mắt và mày, có cổ, vai, giáp, áo choàng."""
    cloth = hex2rgb(kit["mau_ao"]); armor = hex2rgb(kit["mau_giap"])
    trim = hex2rgb(kit["mau_vien"]); skin = hex2rgb(kit["mau_da"]); flag = hex2rgb(kit["mau_co"])
    s = math.sin(TAU * ph)
    ctx.save()
    ctx.translate(0, 1.2 * s)
    cx, cy, R = 2.0, -14.0 + 0.6 * s, 34.0
    # áo choàng sau lưng
    _poly(ctx, [(-54, 34), (-20, 18), (22, 18), (48, 34), (74, 104), (-84, 104)], shade(flag, 0.66), lw=2.5)
    # tay trái (khuất sáng)
    _limb(ctx, (-48, 52), (-58, 104), 20, shade(cloth, 0.72), False)
    # cổ
    _poly(ctx, [(-12, 8), (18, 8), (22, 40), (-16, 40)], shade(skin, 0.80), lw=2.5)
    _ell(ctx, (3, 16), 15, 7, shade(skin, 0.58))            # bóng cằm đổ xuống cổ
    # thân + áo
    _poly(ctx, [(-50, 46), (-24, 30), (26, 30), (52, 46), (60, 104), (-64, 104)], cloth, lw=2.5)
    _poly(ctx, [(-50, 46), (-24, 30), (0, 30), (-4, 104), (-64, 104)], shade(cloth, 0.72), outline=False)
    # giáp ngực
    _poly(ctx, [(-40, 50), (-18, 36), (22, 36), (42, 50), (46, 104), (-46, 104)], armor, lw=2.2)
    _poly(ctx, [(-40, 50), (-18, 36), (2, 36), (0, 104), (-46, 104)], shade(armor, 0.70), outline=False)
    for y in (60, 74, 88):
        _seg(ctx, (-44, y), (46, y), 1.4, shade(armor, 0.55), outline=False)
        _seg(ctx, (2, y - 12), (2, y), 1.2, shade(armor, 0.55), outline=False)
        _seg(ctx, (28, y - 12), (28, y), 1.2, shade(armor, 0.55), outline=False)
    # cổ áo vàng chữ V
    _poly(ctx, [(-18, 33), (22, 33), (3, 66)], shade(skin, 0.85), lw=1.5)
    _seg(ctx, (-18, 33), (3, 66), 3.5, trim, outline=False)
    _seg(ctx, (22, 33), (3, 66), 3.5, trim, outline=False)
    _seg(ctx, (-44, 100), (48, 100), 4, trim, outline=False)
    # tay phải (hướng sáng) + vai giáp
    _limb(ctx, (52, 52), (62, 104), 20, cloth, True)
    _circle(ctx, -48, 50, 14, shade(armor, 0.80), lw=2.2)
    _circle(ctx, 52, 50, 14, armor, lw=2.2)
    _circle(ctx, 52, 50, 5, trim, outline=False)
    _circle(ctx, -48, 50, 5, trim, outline=False)
    # búi tóc sau đầu + đầu
    _circle(ctx, cx - 0.85 * R, cy - 0.2 * R, 0.32 * R, _HAIR, lw=2)
    _circle(ctx, cx, cy, R, skin, lw=2.8)
    _face(ctx, cx, cy + 0.06 * R, R, skin, expr, mouth, True)
    _rim(ctx, (cx, cy), R, -1.3, -0.1, 2.4)
    if kit.get("mu", "conical_bronze") == "conical_bronze":
        by = cy - 0.66 * R
        bx = cx + 2
        metal = mix(armor, (0.8, 0.6, 0.2), 0.55)
        # dây quai nón
        _seg(ctx, (bx - 1.0 * R, by + 3), (cx - 0.25 * R, cy + 0.92 * R), 2.2, (0.45, 0.10, 0.08), outline=False)
        _seg(ctx, (bx + 1.0 * R, by + 3), (cx + 0.7 * R, cy + 0.80 * R), 2.2, (0.45, 0.10, 0.08), outline=False)
        _poly(ctx, [(bx - 1.15 * R, by), (bx + 1.15 * R, by), (bx + 0.1 * R, by - 0.95 * R)], metal, lw=2.5)
        _poly(ctx, [(bx - 1.15 * R, by), (bx - 0.05 * R, by), (bx + 0.05 * R, by - 0.93 * R)],
              shade(metal, 0.72), outline=False)
        _ell(ctx, (bx, by), 1.32 * R, 0.17 * R, shade(metal, 0.92), outline=True, lw=2.5)
        _seg(ctx, (bx - 1.25 * R, by + 0.02 * R), (bx + 1.25 * R, by + 0.02 * R), 2.4, trim, outline=False)
        _circle(ctx, bx + 0.1 * R, by - 0.97 * R, 2.4, trim, lw=1)
    else:
        ctx.save(); ctx.translate(cx, cy); ctx.scale(R / 9.5, R / 9.5)
        _helmet(ctx, kit.get("mu"), 0, 0, kit)
        ctx.restore()
    ctx.restore()


# ---------------------------------------------------------------- API
def _draw_impl(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    kit = {**_KIT_DEFAULT, **(kit or {})}
    if expr not in _EXPRS:
        expr = "neutral"
    if mouth not in _MOUTH_SET:
        mouth = "X"
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _draw_bust(ctx, kit, ph, expr, mouth)
        ctx.restore()
        return
    if anim in ("die", "dead"):
        p = pose(anim, ph, "slash")
        _shadow(ctx, -6, 0, 75, 9, 0.42)
        ctx.translate(-10, -10)
        ctx.rotate(math.radians(p["rot"]))
        _figure(ctx, kit, p, expr, mouth, armed=True, beard=True)
    else:
        rider_anim = "attack" if anim == "attack" else "idle"
        bob = _horse(ctx, _HORSE_COAT, anim if anim in ("walk", "run", "attack") else "idle", ph)
        p = pose(rider_anim, ph, "slash")
        ctx.save()
        ctx.translate(-4, -70 - bob)
        _figure(ctx, kit, p, expr, mouth, armed=True, seated=True, beard=True)
        ctx.restore()
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", armed=True):
    """như _draw_impl; armed=False: cất vũ khí (cảnh trong nhà, đời thường)."""
    _ARMED[0] = bool(armed)
    try:
        return _draw_impl(ctx, kit, anim, ph, view, expr, mouth)
    finally:
        _ARMED[0] = True
