# -*- coding: utf-8 -*-
"""NV091 – Trần Nhân Tông (1282–1284): vua trẻ, áo bào đỏ thêu rồng vàng, mũ đen viền vàng, cầm kiếm.
Ánh sáng chính từ phía trên bên phải; mặt tối bên trái, bóng đổ lệch trái dưới chân."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV091", "ten": "Trần Nhân Tông", "height": 1.0}

TAU = math.tau
GOLD = (0.98, 0.78, 0.22)
HAIR = (0.07, 0.05, 0.04)
CAP = (0.10, 0.09, 0.10)
STEEL = (0.80, 0.82, 0.86)
LIGHT = (1.0, 0.95, 0.80)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, a=1.0, outline=False, lw=1.5):
    ctx.save(); ctx.translate(x, y); ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb, a)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _colors(kit):
    try:
        robe = mix(hex2rgb(kit.get("mau_ao", "#B71C1C")), hex2rgb("#E74C3C"), 0.45)
    except Exception:
        robe = hex2rgb("#C62828")
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    return robe, skin, mix(trim, GOLD, 0.5)


def _medallion(ctx, cx, cy, R, robe, gold):
    _circle(ctx, cx, cy, R, mix(robe, gold, 0.22), lw=1.2)
    for i in range(10):
        a = i * TAU / 10
        _circle(ctx, cx + math.cos(a) * R * 0.82, cy + math.sin(a) * R * 0.82, R * 0.2, gold, outline=False)
    _circle(ctx, cx, cy, R * 0.6, shade(robe, 0.85), outline=False)
    ctx.set_line_width(max(0.6, R * 0.08)); _c(ctx, gold)
    for j in range(3):
        for i in range(3 - j % 2):
            sx = cx - R * 0.3 + i * R * 0.3 + (j % 2) * R * 0.15
            ctx.new_sub_path(); ctx.arc(sx, cy - R * 0.25 + j * R * 0.25, R * 0.13, 0.2, math.pi - 0.2)
    ctx.stroke()
    _circle(ctx, cx + R * 0.05, cy - R * 0.05, R * 0.14, (0.9, 0.15, 0.12), outline=False)


# ---------------------------------------------------------------- đầu & mặt
def _head(ctx, x, y, r, kit, expr="neutral", mouth="X", ph=0.0):
    robe, skin, gold = _colors(kit)
    dark = shade(skin, 0.72)
    _ell(ctx, x - 0.42 * r, y + 0.05 * r, 0.55 * r, 0.72 * r, HAIR, outline=True, lw=r * 0.1)
    ctx.move_to(x - 0.62 * r, y - 0.2 * r)
    ctx.curve_to(x - 0.65 * r, y - 1.05 * r, x + 0.75 * r, y - 1.05 * r, x + 0.78 * r, y - 0.15 * r)
    ctx.curve_to(x + 0.80 * r, y + 0.45 * r, x + 0.60 * r, y + 0.95 * r, x + 0.25 * r, y + 0.98 * r)
    ctx.curve_to(x - 0.15 * r, y + 1.0 * r, x - 0.55 * r, y + 0.6 * r, x - 0.62 * r, y - 0.2 * r)
    ctx.close_path()
    path = ctx.copy_path()
    ctx.save()
    _c(ctx, dark); ctx.fill_preserve(); ctx.clip()
    _ell(ctx, x + 0.3 * r, y - 0.05 * r, 0.8 * r, 0.98 * r, skin)
    _ell(ctx, x + 0.5 * r, y - 0.3 * r, 0.25 * r, 0.2 * r, mix(skin, LIGHT, 0.45), 0.6)
    flush = {"angry": 0.35, "shout": 0.4, "fear": 0.0}.get(expr, 0.18)
    _ell(ctx, x + 0.45 * r, y + 0.35 * r, 0.2 * r, 0.14 * r, (0.85, 0.3, 0.28), flush)
    if expr == "fear":
        _ell(ctx, x + 0.2 * r, y - 0.2 * r, 0.6 * r, 0.5 * r, (0.6, 0.7, 0.75), 0.25)
    _ell(ctx, x + 0.1 * r, y - 0.62 * r, 0.9 * r, 0.16 * r, shade(skin, 0.6), 0.7)
    _ell(ctx, x + 0.2 * r, y + 0.95 * r, 0.5 * r, 0.12 * r, shade(skin, 0.6), 0.5)
    ctx.restore()
    ctx.new_path(); ctx.append_path(path)
    ctx.set_line_width(r * 0.09); _c(ctx, OUTLINE); ctx.stroke()
    _ell(ctx, x - 0.5 * r, y + 0.12 * r, 0.15 * r, 0.22 * r, dark, outline=True, lw=r * 0.07)
    _poly(ctx, [(x - 0.6 * r, y - 0.55 * r), (x - 0.1 * r, y - 0.62 * r), (x - 0.32 * r, y - 0.35 * r),
                (x - 0.4 * r, y + 0.2 * r), (x - 0.6 * r, y + 0.1 * r)], HAIR, outline=False)
    ey = y - 0.06 * r
    closed = (0.90 < (ph * 1.7) % 1 < 0.96) and expr not in ("fear", "shout")
    oh = {"neutral": 0.16, "angry": 0.1, "determined": 0.12, "sad": 0.1,
          "shout": 0.17, "smile": 0.06, "fear": 0.22}.get(expr, 0.14) * r
    for ex, w in ((x + 0.44 * r, 0.2 * r), (x + 0.04 * r, 0.15 * r)):
        ctx.set_line_width(r * 0.07)
        if closed or expr == "smile":
            _c(ctx, OUTLINE)
            ctx.move_to(ex - w, ey + 0.02 * r); ctx.curve_to(ex - w * 0.3, ey - oh * 1.8, ex + w * 0.3, ey - oh * 1.8, ex + w, ey + 0.02 * r)
            ctx.stroke(); continue
        _ell(ctx, ex, ey, w, oh, (0.97, 0.95, 0.9))
        pr = (0.07 if expr == "fear" else 0.11) * r
        _ell(ctx, ex + 0.05 * r, ey + 0.01 * r, pr, min(pr, oh * 0.95), (0.12, 0.07, 0.04))
        _circle(ctx, ex + 0.08 * r, ey - 0.03 * r, 0.035 * r, (1, 1, 1), outline=False)
        _c(ctx, OUTLINE)
        ctx.move_to(ex - w, ey); ctx.curve_to(ex - w * 0.4, ey - oh * 1.4, ex + w * 0.5, ey - oh * 1.4, ex + w, ey - 0.01 * r)
        ctx.stroke()
    b = {"neutral": (0, 0), "angry": (0.17, -0.02), "determined": (0.1, 0.02), "sad": (-0.16, 0.04),
         "shout": (0.14, -0.08), "smile": (-0.03, -0.06), "fear": (-0.18, -0.12)}.get(expr, (0, 0))
    by = ey - 0.33 * r
    for ex, w in ((x + 0.44 * r, 0.22 * r), (x + 0.04 * r, 0.17 * r)):
        _seg(ctx, (ex - w, by + (b[1] - b[0] * 0.4) * r), (ex + w, by + (b[0] + b[1]) * r), r * 0.11, HAIR, outline=False)
    if expr in ("angry", "shout", "determined"):
        _seg(ctx, (x + 0.24 * r, ey - 0.32 * r), (x + 0.24 * r, ey - 0.2 * r), r * 0.03, shade(skin, 0.55), outline=False)
    if expr == "fear":
        _ell(ctx, x - 0.25 * r, y - 0.3 * r, 0.06 * r, 0.1 * r, (0.75, 0.9, 1.0), 0.9, outline=True, lw=r * 0.02)
    ctx.set_line_width(r * 0.06); _c(ctx, shade(skin, 0.5))
    ctx.move_to(x + 0.6 * r, ey + 0.05 * r); ctx.line_to(x + 0.76 * r, y + 0.3 * r); ctx.line_to(x + 0.56 * r, y + 0.36 * r)
    ctx.stroke()
    _mouth(ctx, x + 0.42 * r, y + 0.62 * r, r, expr, mouth, skin)
    ctx.set_line_width(r * 0.05); _c(ctx, HAIR, 0.7)
    ctx.move_to(x + 0.2 * r, y + 0.46 * r); ctx.curve_to(x + 0.4 * r, y + 0.38 * r, x + 0.5 * r, y + 0.38 * r, x + 0.68 * r, y + 0.44 * r)
    ctx.stroke()
    top = y - 0.72 * r
    _seg(ctx, (x - 0.6 * r, top - 0.35 * r), (x - 1.1 * r, top - 0.38 * r), r * 0.12, CAP)
    _poly(ctx, [(x - 0.78 * r, top + 0.25 * r), (x - 0.7 * r, top - 0.75 * r), (x - 0.15 * r, top - 0.85 * r),
                (x - 0.1 * r, top - 0.35 * r)], CAP, lw=r * 0.08)
    ctx.move_to(x - 0.7 * r, top + 0.28 * r)
    ctx.curve_to(x - 0.65 * r, top - 0.55 * r, x + 0.72 * r, top - 0.55 * r, x + 0.78 * r, top + 0.22 * r)
    ctx.close_path(); _c(ctx, CAP); ctx.fill_preserve(); ctx.set_line_width(r * 0.08); _c(ctx, OUTLINE); ctx.stroke()
    _seg(ctx, (x - 0.7 * r, top + 0.22 * r), (x + 0.77 * r, top + 0.16 * r), r * 0.14, gold, outline=False)
    _seg(ctx, (x - 0.66 * r, top - 0.62 * r), (x - 0.2 * r, top - 0.72 * r), r * 0.06, gold, outline=False)
    _ell(ctx, x + 0.2 * r, top - 0.06 * r, 0.11 * r, 0.13 * r, (0.85, 0.1, 0.12), outline=True, lw=r * 0.04)
    _circle(ctx, x + 0.23 * r, top - 0.1 * r, 0.035 * r, (1, 0.8, 0.8), outline=False)
    ctx.set_line_width(r * 0.05); _c(ctx, (1, 1, 1), 0.3)
    ctx.arc(x + 0.05 * r, top + 0.3 * r, 0.65 * r, -1.3, -0.4); ctx.stroke()


def _mouth(ctx, mx, my, r, expr, m, skin):
    """Khẩu hình: X/M nghỉ-ngậm môi (m,b,p), A (a), E (e,ê), I (i,y), O (o,ô,ơ), U (u,ư), F (ph,v)."""
    m = (m or "X").upper()
    lip = shade(skin, 0.62)
    curve = {"smile": -0.1, "sad": 0.09, "fear": 0.05, "angry": 0.05, "determined": 0.02}.get(expr, 0.0) * r
    big = 1.35 if expr == "shout" else 1.0
    if m in ("X", "M", "B", "P") and expr != "shout":
        w = 0.26 * r * (1.2 if expr == "smile" else 1)
        if m != "X":
            _ell(ctx, mx, my + 0.02 * r, w * 0.9, 0.07 * r, lip)
        ctx.set_line_width(r * 0.08); _c(ctx, OUTLINE)
        ctx.move_to(mx - w, my + curve); ctx.curve_to(mx - w * 0.3, my - curve * 0.6, mx + w * 0.3, my - curve * 0.6, mx + w, my + curve)
        ctx.stroke()
        return
    dims = {"A": (0.26, 0.3), "E": (0.32, 0.15), "I": (0.32, 0.08), "O": (0.17, 0.22),
            "U": (0.11, 0.13), "F": (0.26, 0.08), "X": (0.27, 0.26)}.get(m, (0.24, 0.16))
    w, h = dims[0] * r * big, dims[1] * r * big
    if m in ("O", "U"):
        _ell(ctx, mx - 0.03 * r, my + h * 0.3, w * 1.45, h * 1.4, lip, outline=True, lw=r * 0.05)
    _ell(ctx, mx, my + h * 0.3, w, h, (0.25, 0.06, 0.06), outline=True, lw=r * 0.06)
    if m in ("A", "X") and h > 0.12 * r:
        _ell(ctx, mx, my + h * 0.9, w * 0.55, h * 0.35, (0.8, 0.35, 0.35))
    if m in ("E", "I", "F", "A", "X"):
        _poly(ctx, [(mx - w * 0.7, my - h * 0.6), (mx + w * 0.7, my - h * 0.6),
                    (mx + w * 0.6, my - h * 0.05), (mx - w * 0.6, my - h * 0.05)], (0.97, 0.95, 0.9), outline=False)
    if m == "F":
        _seg(ctx, (mx - w, my + h * 1.1), (mx + w, my + h * 1.1), r * 0.11, lip, outline=False)


# ---------------------------------------------------------------- kiếm
def _sword(ctx, hand, ang, swoosh=0.0, L=44, pivot=None):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    tip = (hand[0] + d[0] * L, hand[1] + d[1] * L)
    base = (hand[0] + d[0] * 4, hand[1] + d[1] * 4)
    if swoosh > 0 and pivot:
        ctx.set_line_width(9); _c(ctx, LIGHT, 0.4 * swoosh)
        R = math.hypot(tip[0] - pivot[0], tip[1] - pivot[1])
        at = math.atan2(tip[1] - pivot[1], tip[0] - pivot[0])
        ctx.arc_negative(pivot[0], pivot[1], R, at, at - 1.3); ctx.stroke()
    _poly(ctx, [(base[0] + n[0] * 2.2, base[1] + n[1] * 2.2), (tip[0] - d[0] * 4 + n[0] * 1.6, tip[1] - d[1] * 4 + n[1] * 1.6),
                tip, (tip[0] - d[0] * 4 - n[0] * 1.6, tip[1] - d[1] * 4 - n[1] * 1.6),
                (base[0] - n[0] * 2.2, base[1] - n[1] * 2.2)], STEEL, lw=1.3)
    _seg(ctx, base, (tip[0] - d[0] * 5, tip[1] - d[1] * 5), 0.8, (1, 1, 1), outline=False)
    _seg(ctx, (hand[0] + n[0] * 6, hand[1] + n[1] * 6), (hand[0] - n[0] * 6, hand[1] - n[1] * 6), 2.5, GOLD)
    pm = (hand[0] - d[0] * 8, hand[1] - d[1] * 8)
    _seg(ctx, hand, pm, 3, (0.3, 0.12, 0.08))
    _circle(ctx, pm[0], pm[1], 2.2, GOLD, lw=1)


def _scabbard(ctx, belt, gold):
    p0 = (belt[0] - 6, belt[1] + 1); p1 = (belt[0] - 16, belt[1] + 36)
    _seg(ctx, p0, p1, 4.5, (0.35, 0.08, 0.06))
    _seg(ctx, mix(p0, p1, 0.85), p1, 5, gold, outline=False)
    _seg(ctx, p0, (p0[0] + 3, p0[1] - 9), 3, (0.3, 0.12, 0.08))
    _seg(ctx, (p0[0] - 3, p0[1] - 1), (p0[0] + 3, p0[1] + 1), 2.5, gold, outline=False)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    robe, skin, gold = _colors(kit)
    robe_dk = shade(robe, 0.66)
    p = pose(anim if anim in ("idle", "walk", "run", "attack", "die", "dead") else "idle", ph, "slash")
    lying = min(1.0, abs(p["rot"]) / 95.0)
    _ell(ctx, -6 - 26 * lying, 1, 24 + 34 * lying, 4.5, (0.05, 0.03, 0.02), 0.35)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10 * lying, -4 * lying)
        ctx.rotate(math.radians(p["rot"]))
        p["legF"] = (p["legF"][0] * (1 - lying), 6 * (1 - lying))
        p["legB"] = (p["legB"][0] * (1 - lying) + 4 * lying, 4 * (1 - lying))
        p["armF"] = (p["armF"][0] * (1 - lying) + 40 * lying, 20)
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 14)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, col):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col); _seg(ctx, k, f, 7.5, col)
        _seg(ctx, (k[0] + 2.5, k[1]), (f[0] + 2.5, f[1] - 3), 1.5, mix(col, LIGHT, 0.3), outline=False)
        _poly(ctx, [(f[0] - 4, f[1] - 4), (f[0] + 10, f[1] - 3), (f[0] + 11, f[1] + 2), (f[0] - 4, f[1] + 2)],
              (0.12, 0.08, 0.06), lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 14)
        _seg(ctx, sh, e, 7.5, col); _seg(ctx, e, h, 7, col)
        _seg(ctx, mix(sh, e, 0.2), mix(e, h, 0.6), 1.3, mix(col, LIGHT, 0.35), outline=False)
        _seg(ctx, mix(e, h, 0.86), mix(e, h, 0.93), 7.5, gold, outline=False)
        _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
        return h, a[0] + a[1]

    attacking = anim == "attack"
    hB, aB = arm(p["armB"], robe_dk)
    if attacking:
        _sword(ctx, hB, aB, 1.0 if 0.35 < ph < 0.6 else 0.0, pivot=sh)
    leg(p["legB"], (0.16, 0.12, 0.11))
    leg(p["legF"], (0.24, 0.19, 0.17))
    swing = (p["legF"][0] - p["legB"][0]) * 0.18
    hemL = (hip[0] - 16 - max(0, -swing) * 0.5, hip[1] + 38)
    hemR = (hip[0] + 16 + max(0, swing) * 0.6, hip[1] + 36)
    body = [(sh[0] - 9 * n[0], sh[1] - 9 * n[1]), (sh[0] + 9 * n[0], sh[1] + 9 * n[1]),
            (hip[0] + 12, hip[1]), hemR, (hip[0] + swing * 0.3, hip[1] + 39), hemL, (hip[0] - 12, hip[1])]
    _poly(ctx, body, robe, lw=2)
    _poly(ctx, [(sh[0] - 9 * n[0], sh[1] - 9 * n[1]), (sh[0] - 3 * n[0], sh[1] - 3 * n[1]),
                (hip[0] - 6, hip[1]), (hemL[0] + 8, hemL[1] - 1), hemL, (hip[0] - 12, hip[1])], robe_dk, outline=False)
    _seg(ctx, (sh[0] + 7 * n[0], sh[1] + 7 * n[1] + 2), (hemR[0] - 2, hemR[1] - 4), 1.6, mix(robe, LIGHT, 0.45), outline=False)
    _seg(ctx, hemL, hemR, 2.5, gold, outline=False)
    _seg(ctx, (sh[0] + 6 * n[0], sh[1] + 6 * n[1]), mix(sh, hip, 0.35), 2.4, gold, outline=False)
    _seg(ctx, (sh[0] - 5 * n[0], sh[1] - 5 * n[1]), (sh[0] + 1, sh[1] + 1), 2.4, gold, outline=False)
    ch = mix(sh, hip, 0.45)
    _medallion(ctx, ch[0] + 2, ch[1], 5, robe, gold)
    belt = mix(sh, hip, 0.85)
    _seg(ctx, (belt[0] - 11, belt[1]), (belt[0] + 11, belt[1] - 1), 3.5, (0.15, 0.1, 0.08))
    for i in range(4):
        _circle(ctx, belt[0] - 8 + i * 5.5, belt[1] - 0.3, 1.2, gold, outline=False)
    if not attacking:
        _scabbard(ctx, belt, gold)
    _seg(ctx, sh, _pt(sh, 180 + lean, 6), 6, shade(skin, 0.75))
    tilt = {"sad": 8, "fear": -6, "shout": -5}.get(expr, 0) + lean * 0.3
    ctx.save(); ctx.translate(*head); ctx.rotate(math.radians(tilt))
    _head(ctx, 0, 0, 10, kit, expr, mouth, ph)
    ctx.restore()
    armF = p["armF"]
    if anim == "idle":
        armF = (6 + 2 * math.sin(TAU * ph), 28)   # tay buông, bàn tay khép trước đai
    arm(armF, robe)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, ph, expr, mouth):
    robe, skin, gold = _colors(kit)
    robe_dk = shade(robe, 0.66)
    br = 0.8 * math.sin(TAU * ph)
    lean = {"angry": 3, "shout": 5, "determined": 2, "fear": -4, "sad": -1}.get(expr, 0)
    sag = 3 if expr in ("sad", "fear") else 0
    ctx.save(); ctx.translate(0, -br * 0.5)
    _poly(ctx, [(-34, -8 + sag), (-54, 22), (-58, 70), (-34, 70), (-30, 20)], robe_dk, lw=2)
    body = [(-40, 70), (-36, 20), (-34, -6 + sag), (-12, -20), (14, -20), (36, -6 + sag), (38, 20), (42, 70)]
    _poly(ctx, body, robe, lw=2.5)
    _poly(ctx, [(-40, 70), (-36, 20), (-34, -6 + sag), (-12, -20), (-16, 20), (-20, 70)], robe_dk, outline=False)
    _seg(ctx, (30, -8 + sag), (38, 30), 3, mix(robe, LIGHT, 0.5), outline=False)
    _poly(ctx, [(-10, -20), (-4, -20), (24, 44), (17, 47)], gold, lw=1.5)
    _poly(ctx, [(14, -20), (20, -18), (4, 18), (-1, 14)], shade(gold, 0.8), lw=1.5)
    _poly(ctx, [(-4, -20), (14, -20), (2, 14)], (0.96, 0.92, 0.84), lw=1.2)
    # bóng đầu đổ xuống cổ áo (ánh sáng phải trên -> bóng lệch trái dưới)
    _ell(ctx, -4 + lean, -14, 18, 7, (0.1, 0.03, 0.02), 0.28)
    _medallion(ctx, -18, 28, 11, robe, gold)
    _poly(ctx, [(-40, 56), (42, 54), (42, 62), (-40, 64)], (0.16, 0.1, 0.08), lw=1.5)
    for i in range(6):
        _circle(ctx, -32 + i * 13, 59, 2.4, gold, outline=False)
    _poly(ctx, [(-5, -20), (10, -20), (11, -32), (-4, -32)], shade(skin, 0.8), lw=1.5)
    _poly(ctx, [(-4, -32), (11, -32), (10, -26), (-4, -24)], shade(skin, 0.6), outline=False)
    tilt = {"sad": 7, "fear": -7, "shout": -6, "angry": 3}.get(expr, 0) + 1.5 * math.sin(TAU * ph)
    ctx.save(); ctx.translate(3 + lean, -44); ctx.rotate(math.radians(tilt))
    _head(ctx, 0, 0, 22, kit, expr, mouth, ph)
    ctx.restore()
    if expr in ("determined", "angry", "shout"):
        _sword(ctx, (30, 44), 172, 0.0, 34)
        _poly(ctx, [(32, -6 + sag), (50, 14), (44, 46), (24, 46), (28, 14)], robe, lw=2)
        _seg(ctx, (44, 16), (40, 42), 2, mix(robe, LIGHT, 0.45), outline=False)
        _seg(ctx, (24, 44), (44, 44), 4, gold, outline=False)
        _ell(ctx, 32, 48, 6, 5, skin, outline=True, lw=1.5)
    else:
        _poly(ctx, [(32, -6 + sag), (52, 22), (56, 70), (36, 70), (30, 22)], robe, lw=2)
        _seg(ctx, (50, 24), (53, 64), 2, mix(robe, LIGHT, 0.45), outline=False)
        _seg(ctx, (36, 68), (55, 68), 4, gold, outline=False)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất; view="bust": nửa người, gốc ở giữa ngực."""
    kit = kit or {}
    ph = ph % 1.0
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        if anim == "dead":
            expr = "sad"; mouth = "X"
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
