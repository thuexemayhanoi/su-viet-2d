# -*- coding: utf-8 -*-
"""NV051 - Lý Tiến, Thứ sử thời Nam Hán (931–937), quan văn.
Cutout 2D bằng cairo. Mũ cánh chuồn, áo đại tụ nâu sẫm viền vàng, râu dê bạc.
Gốc tọa độ: view="full" ở điểm chạm đất; view="bust" ở giữa ngực."""
import math
from engine.rig import pose, _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV051", "ten": "Lý Tiến", "height": 1.0,
        "phe": "Nam Hán", "vai_tro": "Thứ sử", "kit": "K29"}

TAU = math.tau
DARK = (0.12, 0.08, 0.06)
BEARD = (0.72, 0.70, 0.66)
BROW = (0.30, 0.26, 0.24)
HAT = (0.09, 0.09, 0.10)
WHITE = (0.97, 0.95, 0.90)
MOUTH = (0.30, 0.08, 0.06)

EXPR = {
    "neutral":    dict(eye=1.00, bi=0.0,  bo=0.0,  corner=0.0),
    "angry":      dict(eye=0.70, bi=1.9,  bo=-0.9, corner=1.2),
    "determined": dict(eye=0.80, bi=0.5,  bo=0.4,  corner=0.3),
    "sad":        dict(eye=0.85, bi=-1.9, bo=0.5,  corner=1.5),
    "shout":      dict(eye=1.25, bi=0.9,  bo=-1.1, corner=0.0),
    "smile":      dict(eye=0.55, bi=-0.3, bo=-0.7, corner=-1.5),
    "fear":       dict(eye=1.45, bi=-1.8, bo=-1.8, corner=0.6),
}


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _lit_poly(ctx, pts, dx, alpha=0.26):
    """Ánh sáng từ trên-trái: mặt phải (x > dx) tối, mép trái có viền sáng."""
    ctx.save(); _path(ctx, pts); ctx.clip()
    ctx.rectangle(dx, -600, 800, 1200)
    ctx.set_source_rgba(0.08, 0.04, 0.02, alpha); ctx.fill()
    xs = [p[0] for p in pts]
    ctx.rectangle(min(xs), -600, 3, 1200)
    ctx.set_source_rgba(1, 0.95, 0.8, 0.14); ctx.fill()
    ctx.restore()


def _lit_circle(ctx, x, y, r, dx, alpha=0.26):
    ctx.save(); ctx.arc(x, y, r, 0, TAU); ctx.clip()
    ctx.rectangle(dx, y - r - 2, r * 3, r * 3 + 4)
    ctx.set_source_rgba(0.08, 0.04, 0.02, alpha); ctx.fill()
    ctx.restore()


def _ellipse(ctx, x, y, rx, ry, rgb, outline=True, lw=0.9):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, max(ry, 0.01)); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgb(*rgb)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _curve(ctx, a, b, c, d, w, rgb):
    ctx.move_to(*a); ctx.curve_to(*b, *c, *d)
    ctx.set_line_cap(1); ctx.set_line_width(w); ctx.set_source_rgb(*rgb); ctx.stroke()


# ---------------------------------------------------------------- khuôn mặt
def _face(ctx, cx, cy, s, frontal, expr, mouth, skin):
    E = EXPR.get(expr, EXPR["neutral"])
    if frontal:
        eyes = [(cx - 3.8 * s, False), (cx + 3.8 * s, True)]
        mx = cx
    else:
        eyes = [(cx + 1.0 * s, True), (cx + 4.8 * s, True)]
        mx = cx + 3.6 * s
    ey = cy - 1.6 * s
    hh = 1.25 * s * E["eye"]
    look = 0.0 if frontal else 0.5 * s
    for x, inner_right in eyes:
        _ellipse(ctx, x, ey, 1.9 * s, hh, WHITE, lw=0.7)
        _circle(ctx, x + look, ey, min(1.0 * s, hh * 0.95), DARK, outline=False)
        _circle(ctx, x + look + 0.3 * s, ey - 0.3 * s, 0.3 * s, WHITE, outline=False)
        _seg(ctx, (x - 2.1 * s, ey - hh * 0.7), (x + 2.1 * s, ey - hh * 0.95), 0.9 * s, DARK, outline=False)
        by = cy - 5.0 * s
        yo, yi = by + E["bo"] * s, by + E["bi"] * s
        p, q = ((x - 2.6 * s, yo), (x + 2.6 * s, yi)) if inner_right else ((x - 2.6 * s, yi), (x + 2.6 * s, yo))
        _seg(ctx, p, q, 1.6 * s, BROW, outline=False)
    nx = cx + (0 if frontal else 6.8) * s
    _seg(ctx, (nx, cy - 1.0 * s), (nx + 0.9 * s, cy + 2.4 * s), 0.9 * s, shade(skin, 0.78), outline=False)
    _seg(ctx, (nx - 1.0 * s, cy + 2.7 * s), (nx + 1.3 * s, cy + 2.7 * s), 0.8 * s, shade(skin, 0.72), outline=False)
    if frontal:
        for sd in (-1, 1):
            _seg(ctx, (cx + sd * 5.6 * s, cy + 1.6 * s), (cx + sd * 4.8 * s, cy + 4.6 * s), 0.6 * s,
                 shade(skin, 0.7), outline=False)
    my = cy + 5.0 * s
    bx = mx + (0 if frontal else 0.8) * s
    # râu dê thon nhọn
    ctx.move_to(bx - 2.6 * s, my + 1.2 * s)
    ctx.curve_to(bx - 2.8 * s, my + 5 * s, bx - 1 * s, my + 7 * s, bx + 0.4 * s, my + 9.5 * s)
    ctx.curve_to(bx + 1.6 * s, my + 7 * s, bx + 3 * s, my + 5 * s, bx + 2.6 * s, my + 1.2 * s)
    ctx.close_path()
    ctx.set_source_rgb(*BEARD); ctx.fill_preserve()
    ctx.set_line_width(0.9); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    for k in (-1, 0, 1):
        _seg(ctx, (bx + k * 1.1 * s, my + 2.5 * s), (bx + k * 0.5 * s, my + 7 * s), 0.35 * s, shade(BEARD, 0.7), outline=False)
    _mouth(ctx, mx, my, s, mouth, E, expr, skin)
    # ria mép rủ hai bên
    for sd in (-1, 1):
        if not frontal and sd == -1:
            continue
        _curve(ctx, (mx, my - 1.6 * s), (mx + sd * 1.5 * s, my - 2.3 * s), (mx + sd * 3 * s, my - 1.5 * s),
               (mx + sd * 3.8 * s, my + 0.6 * s), 1.3 * s, BEARD)
    if frontal:
        for sd in (-1, 1):
            _seg(ctx, (cx + sd * 8.3 * s, cy - 1 * s), (cx + sd * 7.6 * s, cy + 4 * s), 1.4 * s, BEARD, outline=False)
    else:
        _seg(ctx, (cx - 6.5 * s, cy - 1.5 * s), (cx - 5.5 * s, cy + 4.5 * s), 1.5 * s, BEARD, outline=False)


def _mouth(ctx, mx, my, s, v, E, expr, skin):
    def M(u, w):
        return (mx + u * s, my + w * s)
    if v == "X" and expr == "shout":
        v = "A"
    if v == "A":
        k = 1.3 if expr == "shout" else 1.0
        _ellipse(ctx, mx, my, 1.8 * s * k, 2.1 * s * k, MOUTH)
        _ellipse(ctx, mx, my + 1.1 * s * k, 1.1 * s * k, 0.6 * s * k, (0.70, 0.32, 0.30), outline=False)
    elif v == "E":
        _ellipse(ctx, mx, my, 2.2 * s, 1.0 * s, MOUTH)
        _poly(ctx, [M(-1.7, -0.5), M(1.7, -0.5), M(1.5, 0.1), M(-1.5, 0.1)], WHITE, outline=False)
    elif v == "I":
        _poly(ctx, [M(-2.8, -0.3), M(2.8, -0.3), M(1.8, 1.1), M(-1.8, 1.1)], MOUTH)
        _poly(ctx, [M(-2.2, -0.2), M(2.2, -0.2), M(2.0, 0.25), M(-2.0, 0.25)], WHITE, outline=False)
    elif v == "O":
        _ellipse(ctx, mx, my + 0.1 * s, 1.5 * s, 1.7 * s, MOUTH)
    elif v == "U":
        _circle(ctx, mx + 0.5 * s, my, 1.7 * s, shade(skin, 0.95), lw=0.9)
        _circle(ctx, mx + 0.5 * s, my, 0.9 * s, MOUTH, outline=False)
    elif v == "F":
        _ellipse(ctx, mx, my + 0.9 * s, 2.1 * s, 0.7 * s, shade(skin, 0.85))
        _poly(ctx, [M(-1.8, -0.5), M(1.8, -0.5), M(1.8, 0.3), M(-1.8, 0.3)], WHITE, lw=0.7)
    else:
        cd = E["corner"] * s
        a, b = M(-2.8, cd), M(2.8, cd)
        for w, col in ((1.2 * s + 1.2, OUTLINE), (1.2 * s, (0.30, 0.10, 0.08))):
            ctx.move_to(*a); ctx.curve_to(*M(-1.2, 0.9), *M(1.2, 0.9), *b)
            ctx.set_line_cap(1); ctx.set_line_width(w); ctx.set_source_rgb(*col); ctx.stroke()


# ---------------------------------------------------------------- mũ cánh chuồn
def _hat(ctx, hx, hy, s, kit):
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    # cánh chuồn: tấm dài ngang, hơi vểnh, ở sau mũ
    for sd in (-1, 1):
        pts = [(hx + sd * 7 * s, hy - 9.5 * s), (hx + sd * 21 * s, hy - 12.5 * s),
               (hx + sd * 22 * s, hy - 9.5 * s), (hx + sd * 8 * s, hy - 6.5 * s)]
        _poly(ctx, pts, HAT, lw=1.3)
        _seg(ctx, pts[0], pts[1], 0.6 * s, trim, outline=False)
        _seg(ctx, pts[2], pts[3], 0.5 * s, shade(trim, 0.8), outline=False)
    ctx.arc(hx, hy - 6 * s, 9.5 * s, math.pi, TAU); ctx.close_path()
    ctx.set_source_rgb(*HAT); ctx.fill_preserve(); ctx.set_line_width(1.6); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    _curve(ctx, (hx - 7 * s, hy - 11 * s), (hx - 5 * s, hy - 14 * s), (hx - 2 * s, hy - 15 * s),
           (hx + 1 * s, hy - 15 * s), 1.1 * s, (0.28, 0.28, 0.32))
    _poly(ctx, [(hx - 10 * s, hy - 6 * s), (hx + 10 * s, hy - 6 * s), (hx + 9 * s, hy - 2.5 * s), (hx - 9 * s, hy - 2.5 * s)], HAT)
    _seg(ctx, (hx - 9.5 * s, hy - 3.5 * s), (hx + 9.5 * s, hy - 3.5 * s), 0.8 * s, trim, outline=False)
    # bóng vành mũ đổ lên trán
    ctx.save(); ctx.arc(hx, hy, 10 * s, 0, TAU); ctx.clip()
    ctx.rectangle(hx - 11 * s, hy - 2.5 * s, 22 * s, 2.2 * s)
    ctx.set_source_rgba(0.1, 0.05, 0.02, 0.35); ctx.fill(); ctx.restore()


def _head(ctx, hx, hy, s, expr, mouth, frontal, kit, dx_light):
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    ear = shade(skin, 0.88)
    if frontal:
        for sd in (-1, 1):
            _ellipse(ctx, hx + sd * 10 * s, hy + 0.5 * s, 1.8 * s, 2.7 * s, ear, lw=1.0)
    _circle(ctx, hx, hy, 10 * s, skin)
    _lit_circle(ctx, hx, hy, 10 * s, dx_light)
    if not frontal:
        _ellipse(ctx, hx - 3 * s, hy + 0.8 * s, 1.8 * s, 2.6 * s, ear, lw=1.0)
        _seg(ctx, (hx - 3.4 * s, hy), (hx - 2.6 * s, hy + 1.8 * s), 0.4 * s, shade(skin, 0.65), outline=False)
    _seg(ctx, (hx - 3 * s, hy - 7.5 * s), (hx + 3 * s, hy - 7.2 * s), 0.6 * s, shade(skin, 0.75), outline=False)
    _face(ctx, hx, hy, s, frontal, expr, mouth, skin)
    _hat(ctx, hx, hy, s, kit)


# ---------------------------------------------------------------- tay áo đại tụ
def _sleeve(ctx, sh, e, h, cloth, trim, hand_rgb, shade_mul=1.0, cuff=True):
    col = shade(cloth, shade_mul)
    _seg(ctx, sh, e, 15, col)
    _seg(ctx, e, h, 13, col)
    _seg(ctx, (sh[0] - 3, sh[1] - 2), (e[0] - 3, e[1]), 2, mix(col, (1, 1, 1), 0.15), outline=False)
    if cuff:
        dx, dy = h[0] - e[0], h[1] - e[1]
        L = math.hypot(dx, dy) or 1.0
        ux, uy = dx / L, dy / L
        c = (h[0] - ux * 4, h[1] - uy * 4)
        _seg(ctx, (c[0] - uy * 8, c[1] + ux * 8), (c[0] + uy * 8, c[1] - ux * 8), 2.4, trim, outline=False)
    _circle(ctx, h[0] + 1, h[1] + 1, 2.8, hand_rgb, lw=0.8)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#4E342E"))
    inner = mix(cloth, (1, 1, 1), 0.22)
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    p = pose(anim, ph, "wave" if anim == "attack" else "thrust")
    lying = bool(p["rot"])
    ctx.save()
    ctx.translate(6, 0); ctx.set_source_rgba(0, 0, 0, 0.28)
    ctx.save(); ctx.scale(70 if lying else 42, 7); ctx.arc(0, 0, 1, 0, TAU); ctx.restore(); ctx.fill()
    ctx.restore()
    ctx.save()
    if lying:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -52 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    hd = _pt(sh, 180 + lean, 12)

    def foot(lg):
        k = _pt(hip, lg[0], 25)
        return _pt(k, lg[0] - lg[1], 24)

    def shoe(f):
        _poly(ctx, [(f[0] - 4, f[1] - 3), (f[0] + 11, f[1] - 4), (f[0] + 12, f[1] + 2), (f[0] - 4, f[1] + 2)], DARK, lw=1)

    fb, fF = foot(p["legB"]), foot(p["legF"])
    shoe(fb)
    eB = _pt(sh, p["armB"][0], 16); hB = _pt(eB, p["armB"][0] + p["armB"][1], 15)
    _sleeve(ctx, sh, eB, hB, cloth, trim, skin, 0.78)
    # vạt áo dài chạm đất, đung đưa theo bước chân
    swF = max(-8, min(8, (fF[0] - 4) * 0.35)); swB = max(-8, min(8, (fb[0] - 4) * 0.35))
    robe = [(sh[0] - 11, sh[1] + 2), (sh[0] + 11, sh[1] + 2),
            (hip[0] + 22 + swF, -3), (hip[0] + swF * 0.3, 0), (hip[0] - 22 + swB, -3)]
    _poly(ctx, robe, cloth)
    _lit_poly(ctx, robe, hip[0] + 3)
    _seg(ctx, robe[4], robe[2], 3.2, trim, outline=False)
    _seg(ctx, (hip[0] + 2, hip[1] + 14), (hip[0] + 4 + swF * 0.3, -4), 1.0, shade(cloth, 0.6), outline=False)
    lapel = [(sh[0] - 7, sh[1] + 1), (sh[0] + 7, sh[1] + 1), (hip[0] + 4, hip[1] + 6)]
    _poly(ctx, lapel, inner, lw=1.2)
    _seg(ctx, (sh[0] + 1, sh[1] + 2), (hip[0] + 4, hip[1] + 6), 1.2, trim, outline=False)
    _seg(ctx, (hip[0] - 13, hip[1] + 6), (hip[0] + 13, hip[1] + 6), 4, trim)
    _seg(ctx, (hip[0] + 9, hip[1] + 8), (hip[0] + 12, hip[1] + 22), 1.8, trim, outline=False)
    eF = _pt(sh, p["armF"][0], 16); hF = _pt(eF, p["armF"][0] + p["armF"][1], 15)
    _seg(ctx, sh, hd, 7, skin, outline=False)
    _head(ctx, hd[0], hd[1], 1.0, expr, mouth, False, kit, hd[0] + 1)
    _sleeve(ctx, sh, eF, hF, cloth, trim, skin, 1.0)
    shoe(fF)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#4E342E"))
    inner = mix(cloth, (1, 1, 1), 0.22)
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    for sd in (-1, 1):
        _sleeve(ctx, (sd * 40, -14), (sd * 50, 24), (sd * 54, 56), cloth, trim, skin, 1.0)
    robe = [(-44, -20), (44, -20), (60, 110), (-60, 110)]
    _poly(ctx, robe, cloth)
    _lit_poly(ctx, robe, 4)
    _poly(ctx, [(-20, -20), (20, -20), (0, 46)], inner, lw=1.5)
    _seg(ctx, (-2, -18), (0, 46), 2.0, trim, outline=False)
    _seg(ctx, (2, -18), (0, 46), 2.0, trim, outline=False)
    _seg(ctx, (-46, 50), (46, 50), 6, trim)
    _seg(ctx, (14, 54), (18, 80), 3, trim, outline=False)
    _seg(ctx, (0, -38), (0, -22), 22, skin, outline=False)
    _lit_poly(ctx, [(-11, -36), (11, -36), (11, -22), (-11, -22)], 3, 0.18)
    _poly(ctx, [(-12, -40), (12, -40), (12, -33), (-12, -33)], shade(skin, 0.8), outline=False)
    _head(ctx, 0, -62, 2.8, expr, mouth, True, kit, 4)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ NV051 Lý Tiến. view="full": toàn thân (gốc chạm đất); view="bust": cận cảnh (gốc giữa ngực)."""
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in ("X", "A", "E", "I", "O", "U", "F"):
        mouth = "X"
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth)
    else:
        _full(ctx, kit, anim, ph % 1.0, expr, mouth)
    ctx.restore()
