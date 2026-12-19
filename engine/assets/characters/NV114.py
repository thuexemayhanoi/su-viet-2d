# -*- coding: utf-8 -*-
"""NV114 – Ô Mã Nhi (Omar), tướng thủy quân Nguyên Mông, năm 1285.
Mặt dữ, mày rậm xếch, mũi khoằm, ria rủ kiểu Mông, chòm râu cằm, sẹo má.
Giáp vảy xám thép, áo xanh lục sẫm, áo choàng ngắn, mũ sắt nhọn có tua, kiếm thẳng.
Nguồn sáng chính: phía trước bên phải, trên cao."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV114", "ten": "Ô Mã Nhi", "height": 1.03}
TAU = math.tau
HAIR = (0.09, 0.07, 0.05)
LEATHER = (0.24, 0.16, 0.10)
WARM = (1, 0.95, 0.85)


def _col(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _lin(x0, y0, x1, y1, c0, c1):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    g.add_color_stop_rgb(0, *c0); g.add_color_stop_rgb(1, *c1)
    return g


def _ell(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()


# ---------------------------------------------------------------- miệng
_MOUTH = {"X": (4.4, 0.0), "A": (5.0, 4.6), "E": (6.0, 2.2), "I": (6.2, 1.2),
          "O": (3.2, 4.0), "U": (2.2, 2.6), "F": (4.4, 1.0)}


def _mouth_path(ctx, lx, rx, cx, cy, top, h, w, corner):
    ctx.move_to(lx, cy + corner)
    ctx.curve_to(lx + w * 0.3, top - 0.4, rx - w * 0.3, top - 0.4, rx, cy + corner * 0.8)
    ctx.curve_to(rx - w * 0.2, cy + h, lx + w * 0.2, cy + h, lx, cy + corner)
    ctx.close_path()


def _mouth(ctx, mouth, expr, skin, cx=6.2, cy=7.6):
    w, h = _MOUTH.get(mouth, _MOUTH["X"])
    corner = {"smile": -1.2, "sad": 1.3, "fear": 0.8, "angry": 0.6}.get(expr, 0.25)
    if expr == "shout":
        w += 0.8; h = h * 1.2 + 1.6
    elif expr == "fear":
        h = h * 1.15 + 0.6; w += 0.6
    lx, rx = cx - w / 2, cx + w / 2
    lip = shade(skin, 0.68)
    if h < 0.3:
        ctx.move_to(lx, cy + corner)
        ctx.curve_to(cx - 0.6, cy - 0.3, cx + 0.6, cy - 0.3, rx, cy + corner * 0.8)
        ctx.set_line_width(0.9); _col(ctx, (0.30, 0.12, 0.09)); ctx.stroke()
        _seg(ctx, (cx - 1.3, cy + 1.4), (cx + 1.3, cy + 1.4), 0.6, lip, outline=False)
        return cy + 1.6
    top = cy - h * 0.25
    if mouth in ("O", "U"):     # môi chu tròn, viền môi dày để đọc được ở cỡ nhỏ
        _ell(ctx, cx, cy + h * 0.35, w / 2 + 1.2, h / 2 + 1.0); _col(ctx, lip); ctx.fill()
    _mouth_path(ctx, lx, rx, cx, cy, top, h, w, corner)
    ctx.save(); _col(ctx, (0.24, 0.05, 0.04)); ctx.fill_preserve(); ctx.clip()
    if mouth in ("A", "E", "I", "F") or expr == "shout":
        ctx.rectangle(lx - 1, top - 1, w + 2, 1.3 + (0.4 if mouth == "I" else 0))
        _col(ctx, (0.97, 0.94, 0.85)); ctx.fill()
    if mouth in ("A", "O") or expr == "shout":
        _ell(ctx, cx, cy + h * 0.85, w * 0.32, h * 0.3); _col(ctx, (0.80, 0.34, 0.30)); ctx.fill()
    ctx.restore()
    _mouth_path(ctx, lx, rx, cx, cy, top, h, w, corner)
    ctx.set_line_width(0.7); _col(ctx, OUTLINE); ctx.stroke()
    _seg(ctx, (cx - w * 0.25, cy + h + 0.8), (cx + w * 0.3, cy + h + 0.7), 0.7, mix(skin, WARM, 0.45), outline=False)
    if mouth == "F":
        _poly(ctx, [(cx - 1.5, cy - 0.2), (cx + 1.5, cy - 0.2), (cx + 1.3, cy + 1.1), (cx - 1.3, cy + 1.1)],
              (0.97, 0.94, 0.85), lw=0.4)
    return cy + h + 1.3


# ---------------------------------------------------------------- mắt
def _eye(ctx, x, y, w, expr, closed, skin):
    if closed or expr == "dead":
        ctx.move_to(x - w, y); ctx.curve_to(x - w / 2, y + 0.8, x + w / 2, y + 0.8, x + w, y)
        ctx.set_line_width(0.9); _col(ctx, OUTLINE); ctx.stroke(); return
    hgt = {"fear": 1.7, "angry": 0.7, "shout": 1.2, "sad": 0.7, "smile": 0.6}.get(expr, 0.95) * w * 0.55
    ctx.move_to(x - w, y); ctx.curve_to(x - w / 2, y - hgt, x + w / 2, y - hgt, x + w, y)
    ctx.curve_to(x + w / 2, y + hgt * 0.7, x - w / 2, y + hgt * 0.7, x - w, y); ctx.close_path()
    ctx.save(); _col(ctx, (0.97, 0.94, 0.87)); ctx.fill_preserve(); ctx.clip()
    pr = w * (0.32 if expr == "fear" else 0.55)
    px = x + w * (0.05 if expr == "fear" else 0.25)
    py = y - hgt * 0.1 + (0.4 if expr == "sad" else 0)
    _circle(ctx, px, py, pr, (0.22, 0.13, 0.07), outline=False)
    _circle(ctx, px, py, pr * 0.5, (0.02, 0.02, 0.02), outline=False)
    _circle(ctx, px + pr * 0.4, py - pr * 0.4, pr * 0.32, (1, 1, 1), outline=False)
    if expr in ("angry", "determined", "sad"):
        ctx.rectangle(x - w - 1, y - hgt - 1, 2 * w + 2, hgt * 0.8); _col(ctx, shade(skin, 0.8)); ctx.fill()
    ctx.restore()
    ctx.move_to(x - w, y); ctx.curve_to(x - w / 2, y - hgt, x + w / 2, y - hgt, x + w, y)
    ctx.set_line_width(1.1); _col(ctx, OUTLINE); ctx.stroke()


# ---------------------------------------------------------------- đầu
def _head_path(ctx):
    ctx.move_to(-8.6, -5)
    ctx.curve_to(-9.6, 3, -6.5, 9.5, -2, 10.5)
    ctx.curve_to(2, 12, 6, 12.2, 8.2, 10.4)
    ctx.curve_to(9.4, 8, 9.6, 4, 9.8, -1)
    ctx.curve_to(10, -5, 9, -8.5, 6, -10)
    ctx.curve_to(1, -12, -6, -10.5, -8.6, -5)
    ctx.close_path()


# mày: (nâng đầu trong, nâng chung, góc đuôi)
_BROW = {"angry": (2.2, 0.0), "determined": (1.3, 0.0), "shout": (1.8, -0.8), "sad": (-2.2, 0.2),
         "fear": (-2.0, -1.6), "smile": (-0.2, -0.4)}


def _head(ctx, kit, expr="neutral", mouth="X", closed=False, detail=1.0):
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    metal = hex2rgb(kit.get("mau_giap", "#455A64"))
    trim = hex2rgb(kit.get("mau_vien", "#80CBC4"))
    lw = 1.6 / max(1.0, detail)
    _poly(ctx, [(-6, -3), (-12.5, 9.5), (-5, 11.5), (-1, 3)], shade(metal, 0.58), lw=lw)
    _head_path(ctx)
    ctx.set_source(_lin(10, -6, -9, 4, mix(skin, WARM, 0.28), shade(skin, 0.62)))
    ctx.fill_preserve(); ctx.set_line_width(lw); _col(ctx, OUTLINE); ctx.stroke()
    ctx.save(); _head_path(ctx); ctx.clip()
    _ell(ctx, 4.5, 3.5, 3.0, 1.6); _col(ctx, shade(skin, 0.82), 0.5); ctx.fill()
    _ell(ctx, 4.5, 14, 7, 3.5); _col(ctx, shade(skin, 0.5), 0.55); ctx.fill()
    ctx.rectangle(-11, -5, 24, 2.8); _col(ctx, shade(skin, 0.45), 0.5); ctx.fill()
    _col(ctx, HAIR); ctx.move_to(-8.8, -6); ctx.line_to(-4.8, -6); ctx.line_to(-5.2, 3); ctx.line_to(-9.2, 2); ctx.fill()
    ctx.restore()
    # viền sáng má phải (phía nguồn sáng)
    ctx.move_to(9.6, -2); ctx.curve_to(9.5, 4, 9.2, 8, 8.0, 10.2)
    ctx.set_line_width(0.7); _col(ctx, WARM, 0.6); ctx.stroke()
    _ell(ctx, -4.0, 1.4, 1.6, 2.5); _col(ctx, shade(skin, 0.78)); ctx.fill_preserve()
    ctx.set_line_width(0.5); _col(ctx, shade(skin, 0.45)); ctx.stroke()
    _eye(ctx, 2.6, -1.1, 2.4, expr, closed, skin)
    _eye(ctx, 7.7, -1.1, 1.5, expr, closed, skin)
    di, lift = _BROW.get(expr, (0.7, 0.0))
    _seg(ctx, (-0.6, -4.6 + lift + min(0, di) * 0.2), (5.1, -4.3 + di + lift), 2.1, HAIR, outline=False)
    _seg(ctx, (6.3, -4.2 + di + lift), (9.4, -4.9 + lift), 1.6, HAIR, outline=False)
    if expr in ("angry", "shout", "determined"):
        _seg(ctx, (5.6, -4.0), (5.7, -2.3), 0.5, shade(skin, 0.5), outline=False)
    if expr in ("sad", "fear"):
        for k in (0, 1.2):
            _seg(ctx, (2.8, -6.2 - k), (6.2, -6.6 - k), 0.4, shade(skin, 0.55), outline=False)
    # mũi khoằm
    _poly(ctx, [(8.2, -3.2), (9.6, -1.8), (11.6, 2.8), (10.6, 3.8), (8.6, 3.5)], mix(skin, WARM, 0.15), lw=0.8)
    _seg(ctx, (8.2, 3.9), (7.0, 4.4), 0.9, shade(skin, 0.55), outline=False)
    _seg(ctx, (0.2, 2.0), (2.8, 5.2), 0.6, mix(skin, (0.75, 0.45, 0.40), 0.6), outline=False)
    chin = _mouth(ctx, mouth, expr, skin)
    # ria rủ hai bên, chừa trống miệng
    ctx.move_to(4.0, 5.4); ctx.curve_to(5.6, 4.7, 7.6, 4.7, 9.0, 5.3)
    ctx.line_to(9.7, 9.8); ctx.line_to(8.8, 6.2); ctx.curve_to(7.4, 5.8, 5.6, 5.8, 4.6, 6.3)
    ctx.line_to(3.2, 10.2); ctx.close_path(); _col(ctx, HAIR); ctx.fill()
    # chòm râu cằm dưới môi dưới, có khe da để không dính miệng
    c0 = max(10.8, chin + 0.6)
    _poly(ctx, [(5.4, c0), (7.6, c0 - 0.2), (7.0, c0 + 4.2), (6.1, c0 + 4.8)], HAIR, outline=False)
    # mũ sắt nhọn
    ctx.move_to(-9.4, -3.6); ctx.curve_to(-9.6, -13, 9.6, -13.5, 10.2, -3.8); ctx.close_path()
    ctx.set_source(_lin(9, -12, -9, -4, mix(metal, (1, 1, 1), 0.4), shade(metal, 0.55)))
    ctx.fill_preserve(); ctx.set_line_width(lw); _col(ctx, OUTLINE); ctx.stroke()
    for xx in (-5, 0, 5):
        _seg(ctx, (xx * 0.4, -12.2), (xx, -4), 0.5, shade(metal, 0.5), outline=False)
    _poly(ctx, [(-9.8, -4.6), (10.6, -4.8), (13.4, -3.0), (10.4, -2.6), (-9.6, -2.6)], trim, lw=lw * 0.8)
    _seg(ctx, (0.3, -12.3), (0.5, -18), 1.2, metal)
    _circle(ctx, 0.5, -18.5, 1.3, trim, lw=0.5)
    _poly(ctx, [(0.3, -17.5), (-5.5, -14.5), (-7.5, -11.5), (-1.5, -13.2)], shade(trim, 0.7), lw=0.5)
    ctx.arc(6.5, -9.5, 1.4, 0, TAU); _col(ctx, (1, 1, 1), 0.6); ctx.fill()


# ---------------------------------------------------------------- kiếm
def _sword(ctx, hand, ang, trim, swing=0.0):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    tip = (hand[0] + d[0] * 46, hand[1] + d[1] * 46)
    base = (hand[0] + d[0] * 5, hand[1] + d[1] * 5)
    if swing > 0:
        ctx.arc(hand[0], hand[1], 44, -a + math.pi / 2 - 1.4, -a + math.pi / 2)
        ctx.set_line_width(10); _col(ctx, (0.85, 0.95, 0.95), 0.35 * swing); ctx.stroke()
    _poly(ctx, [(base[0] + n[0] * 2.2, base[1] + n[1] * 2.2), tip, (base[0] - n[0] * 2.2, base[1] - n[1] * 2.2)],
          (0.80, 0.82, 0.86), lw=1.2)
    _seg(ctx, base, (tip[0] - d[0] * 4, tip[1] - d[1] * 4), 0.8, (1, 1, 1), outline=False)
    _seg(ctx, (base[0] + n[0] * 6, base[1] + n[1] * 6), (base[0] - n[0] * 6, base[1] - n[1] * 6), 2.5, trim)
    _seg(ctx, hand, (hand[0] - d[0] * 8, hand[1] - d[1] * 8), 3, LEATHER)
    _circle(ctx, hand[0] - d[0] * 9, hand[1] - d[1] * 9, 2.2, trim, lw=0.8)


def _lamellar(ctx, pts, rows, col, step=7):
    """vảy giáp: một path duy nhất, ít nét hơn để giữ dưới 50 ms."""
    ctx.save(); ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path(); ctx.clip()
    xs = [q[0] for q in pts]; ys = [q[1] for q in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    rh = (y1 - y0) / rows
    for i in range(1, rows):
        y = y0 + rh * i
        ctx.move_to(x0, y); ctx.line_to(x1, y)
        x = x0 + (step / 2 if i % 2 else 0)
        while x < x1:
            ctx.move_to(x, y); ctx.line_to(x, y - rh); x += step
    ctx.set_line_width(0.6); _col(ctx, col); ctx.stroke(); ctx.restore()


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    p = pose(anim, ph, "slash")
    if anim in ("idle", "walk", "run"):
        s = math.sin(TAU * ph)
        p["armB"] = (18 + (14 if anim != "idle" else 2) * s, 12)
    cloth = hex2rgb(kit.get("mau_ao", "#0E6251"))
    metal = hex2rgb(kit.get("mau_giap", "#455A64"))
    trim = hex2rgb(kit.get("mau_vien", "#80CBC4"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    capec = shade(hex2rgb(kit.get("mau_co", "#0B4F44")), 0.85)
    rw = 62 if anim in ("dead", "die") else 30
    ctx.save(); ctx.translate((-14 if anim == "dead" else 0) - 6, 0); ctx.scale(1, 0.2)
    g = cairo.RadialGradient(0, 0, 2, 0, 0, rw)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.6); g.add_color_stop_rgba(0.6, 0, 0, 0, 0.35); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.set_source(g); ctx.arc(0, 0, rw, 0, TAU); ctx.fill(); ctx.restore()
    if anim == "attack" and expr == "neutral":
        expr = "shout"; mouth = "A" if 0.3 < ph < 0.65 else mouth
    closed = anim == "dead" or (anim == "die" and ph > 0.6)
    if anim == "die" and expr == "neutral":
        expr = "fear"; mouth = "O"
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -51 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 31)
    head = _pt(sh, 180 + lean, 14)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    sw = 4 * math.sin(TAU * ph) + (8 if anim == "run" else 0)
    _poly(ctx, [(sh[0] - 9, sh[1] - 1), (sh[0] + 3, sh[1] + 1), (hip[0] - 12 - sw, hip[1] + 34),
                (hip[0] - 30 - sw * 1.5, hip[1] + 28)], capec)

    def arm(a, col, front):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 8, col); _seg(ctx, e, h, 6.5, shade(metal, 0.9 if front else 0.65))
        _seg(ctx, mix(e, h, 0.35), mix(e, h, 0.8), 1.2, trim, outline=False)
        _circle(ctx, h[0], h[1], 3.4, skin if front else shade(skin, 0.72), lw=1)
        return h, a[0] + a[1]

    def leg(lg, col, front):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 10, col)
        _seg(ctx, k, f, 8.5, LEATHER if front else shade(LEATHER, 0.65))
        if front:
            _seg(ctx, (k[0] + 3, k[1] + 3), (f[0] + 3, f[1] - 4), 1.2, mix(LEATHER, WARM, 0.35), outline=False)
        _seg(ctx, mix(k, f, 0.15), mix(k, f, 0.25), 9, shade(trim, 0.7), outline=False)
        _poly(ctx, [(f[0] - 4, f[1] - 4), (f[0] + 9, f[1] - 3), (f[0] + 11, f[1] + 2), (f[0] - 4, f[1] + 2)],
              shade(LEATHER, 0.7), lw=1)

    swing = 1.0 if anim == "attack" and 0.35 < ph < 0.6 else 0.0
    hB, aB = arm(p["armB"], shade(cloth, 0.65), False)
    if anim != "dead":
        _sword(ctx, hB, aB, trim, swing)
    leg(p["legB"], shade(cloth, 0.5), False)
    torso = [(hip[0] - 12 * n[0], hip[1] - 12 * n[1]), (hip[0] + 12 * n[0], hip[1] + 12 * n[1]),
             (sh[0] + 11 * n[0], sh[1] + 11 * n[1]), (sh[0] - 11 * n[0], sh[1] - 11 * n[1])]
    ctx.move_to(*torso[0])
    for q in torso[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    ctx.set_source(_lin(sh[0] + 12, sh[1], sh[0] - 12, sh[1] + 10, mix(metal, (1, 1, 1), 0.35), shade(metal, 0.55)))
    ctx.fill_preserve(); ctx.set_line_width(2); _col(ctx, OUTLINE); ctx.stroke()
    _lamellar(ctx, torso, 5, shade(metal, 0.45), 6)
    _seg(ctx, torso[1], torso[2], 1.2, mix(metal, WARM, 0.6), outline=False)       # viền sáng
    _seg(ctx, (sh[0] - 6, sh[1] + 4), (sh[0] + 4, sh[1] + 4), 4, shade(metal, 0.4), outline=False)
    _seg(ctx, (sh[0] - 4 * n[0], sh[1] + 2), (sh[0] + 6 * n[0], sh[1] + 3), 3, cloth, outline=False)
    mid = mix(hip, sh, 0.62)
    _circle(ctx, mid[0] + 3, mid[1], 4.5, mix(trim, metal, 0.4), lw=1)
    _circle(ctx, mid[0] + 4.2, mid[1] - 1.2, 1.3, (1, 1, 1), outline=False)
    _seg(ctx, (hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), 4, LEATHER)
    _circle(ctx, hip[0] + 4, hip[1] - 2, 2, trim, lw=0.6)
    for dx, c in ((-13, shade(metal, 0.55)), (1, shade(metal, 0.88))):
        q = [(hip[0] + dx, hip[1]), (hip[0] + dx + 12, hip[1]), (hip[0] + dx + 14, hip[1] + 19), (hip[0] + dx - 1, hip[1] + 19)]
        _poly(ctx, q, c, lw=1.4)
        _lamellar(ctx, q, 3, shade(metal, 0.4), 6)
    _seg(ctx, (hip[0] - 13, hip[1] + 19), (hip[0] + 15, hip[1] + 19), 1.5, trim, outline=False)
    leg(p["legF"], shade(cloth, 0.75), True)
    _seg(ctx, sh, _pt(sh, 180 + lean, 6), 7, shade(skin, 0.7))
    ctx.save(); ctx.translate(*head); ctx.rotate(math.radians(lean * 0.6)); ctx.scale(1.18, 1.18)
    _head(ctx, kit, expr, mouth, closed, 1.0)
    ctx.restore()
    arm(p["armF"], cloth, True)
    ctx.save(); ctx.translate(*sh); ctx.rotate(-math.radians(p["armF"][0]))
    _poly(ctx, [(-7, -3), (7, -3), (8, 10), (-8, 10)], mix(metal, (1, 1, 1), 0.18), lw=1.4)
    _seg(ctx, (-8, 10), (8, 10), 1.5, trim, outline=False)
    _seg(ctx, (-7, 4), (7, 4), 0.6, shade(metal, 0.45), outline=False)
    ctx.restore()
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _pauldron(ctx, x, y, col, trim, metal, lit):
    ctx.move_to(x - 17, y + 28)
    ctx.curve_to(x - 19, y + 4, x - 12, y - 6, x, y - 6)
    ctx.curve_to(x + 12, y - 6, x + 19, y + 4, x + 17, y + 28)
    ctx.close_path(); _col(ctx, col); ctx.fill_preserve(); ctx.set_line_width(2); _col(ctx, OUTLINE); ctx.stroke()
    for k in (8, 18):
        ctx.move_to(x - 17, y + k + 2); ctx.curve_to(x - 6, y + k - 3, x + 6, y + k - 3, x + 17, y + k + 2)
    ctx.set_line_width(0.8); _col(ctx, shade(metal, 0.4)); ctx.stroke()
    if lit:
        ctx.move_to(x - 4, y - 4); ctx.curve_to(x + 8, y - 4, x + 15, y + 4, x + 15, y + 14)
        ctx.set_line_width(1.5); _col(ctx, WARM, 0.55); ctx.stroke()
    _seg(ctx, (x - 17, y + 28), (x + 17, y + 28), 2.5, trim, outline=False)


def _bust(ctx, kit, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#0E6251"))
    metal = hex2rgb(kit.get("mau_giap", "#455A64"))
    trim = hex2rgb(kit.get("mau_vien", "#80CBC4"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    capec = shade(hex2rgb(kit.get("mau_co", "#0B4F44")), 0.85)
    br = 1.2 * math.sin(TAU * ph)
    sp = {"shout": -3, "angry": -1.5, "fear": 3, "sad": 4}.get(expr, 0)
    _poly(ctx, [(-60, 60), (-48, -8 + br), (48, -10 + br), (62, 60)], capec)
    body = [(-46, 60), (-44, 0 + br + sp), (-30, -12 + br), (-14, -16 + br), (20, -16 + br),
            (36, -12 + br), (46, -2 + br + sp), (48, 60)]
    ctx.move_to(*body[0])
    for q in body[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    ctx.set_source(_lin(40, -20, -45, 40, mix(metal, (1, 1, 1), 0.32), shade(metal, 0.5)))
    ctx.fill_preserve(); ctx.set_line_width(2.5); _col(ctx, OUTLINE); ctx.stroke()
    _lamellar(ctx, body, 7, shade(metal, 0.45), 9)
    _poly(ctx, [(-14, -15 + br), (-3, 16), (8, -15 + br)], cloth, lw=2)
    _poly(ctx, [(8, -15 + br), (-3, 16), (20, -15 + br)], shade(cloth, 0.72), lw=2)
    _seg(ctx, (-14, -15 + br), (-3, 16), 2, trim, outline=False)
    _ell(ctx, -6, -8 + br, 20, 8); _col(ctx, (0, 0, 0), 0.28); ctx.fill()
    _circle(ctx, 6, 30, 10, mix(trim, metal, 0.45), lw=2)
    _circle(ctx, 9, 26, 3, (1, 1, 1), outline=False)
    _pauldron(ctx, -42, -2 + br + sp, shade(metal, 0.58), trim, metal, False)
    _pauldron(ctx, 44, -4 + br + sp, mix(metal, (1, 1, 1), 0.22), trim, metal, True)
    _poly(ctx, [(-7, -14 + br), (10, -14 + br), (10, -32), (-5, -32)], shade(skin, 0.72), lw=2)
    _poly(ctx, [(-6, -32), (10, -32), (9, -24), (-4, -26)], shade(skin, 0.5), outline=False)
    tilt = {"shout": -6, "angry": 4, "sad": 11, "fear": -7, "determined": 3, "smile": -2}.get(expr, 0)
    dy = {"sad": 2, "fear": 3}.get(expr, 0)
    ctx.save(); ctx.translate(2 - (3 if expr == "fear" else 0), -55 + br * 0.5 + dy)
    ctx.rotate(math.radians(tilt)); ctx.scale(3.0, 3.0)
    _head(ctx, kit, expr, mouth, False, 3.0)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 = 1,8 m.
       view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao ~60."""
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        ctx.scale(META["height"], META["height"])
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
