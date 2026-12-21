# -*- coding: utf-8 -*-
"""NV008 – Trưng Trắc: nữ vương, chủ tướng khởi nghĩa Hai Bà Trưng (năm 40).
Áo giáp vảy đỏ, khăn vấn đỏ, tóc búi, hoa tai vàng; cầm kiếm. Ánh sáng chính từ trên-trái."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose, draw_elephant

META = {"id": "NV008", "ten": "Trưng Trắc", "height": 0.95}
TAU = math.tau
RED = hex2rgb("#C0392B")
GOLD = (0.86, 0.66, 0.22)
HAIR = (0.07, 0.05, 0.04)
LIP = (0.66, 0.22, 0.22)
_CACHE = {}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _light(ctx, x0, y0, x1, y1, hi=0.22, lo=0.45):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    g.add_color_stop_rgba(0.0, 1, 0.95, 0.8, hi)
    g.add_color_stop_rgba(0.4, 1, 1, 1, 0.0)
    g.add_color_stop_rgba(1.0, 0.12, 0.04, 0.08, lo)
    ctx.set_source(g); ctx.fill_preserve()


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _shape(ctx, pts, rgb, lw=2.0, grad=True):
    _path(ctx, pts)
    _c(ctx, rgb); ctx.fill_preserve()
    if grad:
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        _light(ctx, min(xs), min(ys), max(xs), max(ys))
    ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _limb(ctx, p, q, w, rgb):
    _seg(ctx, p, q, w, rgb)
    dx, dy = q[0] - p[0], q[1] - p[1]
    L = math.hypot(dx, dy) or 1
    n = (-dy / L, dx / L)
    if n[0] + n[1] < 0:
        n = (-n[0], -n[1])
    o = w * 0.25
    ctx.set_line_cap(1); ctx.set_line_width(w * 0.42); _c(ctx, shade(rgb, 0.62))
    ctx.move_to(p[0] + n[0] * o, p[1] + n[1] * o); ctx.line_to(q[0] + n[0] * o, q[1] + n[1] * o); ctx.stroke()


def _ellipse(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()


def _ground_shadow(ctx, x, w, a=0.34):
    ctx.save(); ctx.translate(x + w * 0.15, 0); ctx.scale(w, w * 0.14)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
    g.add_color_stop_rgba(0, 0.08, 0.05, 0.03, a); g.add_color_stop_rgba(1, 0.08, 0.05, 0.03, 0)
    ctx.set_source(g); ctx.arc(0, 0, 1, 0, TAU); ctx.fill(); ctx.restore()


# ---------------------------------------------------------------- mặt
_EYE_OPEN = {"neutral": 1.0, "angry": 0.72, "determined": 0.8, "sad": 0.8, "shout": 1.1, "smile": 0.55, "fear": 1.4}
_BROW = {"neutral": (0.2, 0), "angry": (1.9, 0.6), "determined": (1.0, 0.3), "sad": (-1.7, -0.5),
         "shout": (2.0, 0.3), "smile": (-0.3, -0.6), "fear": (-1.4, -1.1)}
_CORNER = {"neutral": 0, "angry": 0.7, "determined": 0.3, "sad": 1.0, "shout": 0.2, "smile": -1.2, "fear": 0.4}
_VIS = {"X": (0.0, 4.6), "M": (0.0, 4.0), "B": (0.0, 4.0), "P": (0.0, 4.0), "A": (4.6, 4.8), "E": (2.6, 5.8),
        "I": (1.4, 6.2), "O": (4.0, 3.2), "U": (2.6, 2.1), "F": (1.0, 4.6)}


def _eye(ctx, x, y, w, op, expr, near):
    h = 1.6 * op * (w / 2.6)
    if op < 0.2:
        ctx.move_to(x - w, y); ctx.curve_to(x - w / 2, y + 0.6, x + w / 2, y + 0.6, x + w, y - 0.2)
        ctx.set_line_width(1.0); _c(ctx, HAIR); ctx.stroke(); return
    top = -h * (1.4 if expr == "smile" else 1.0)
    bot = h * (0.3 if expr == "smile" else 0.9)
    ctx.move_to(x - w, y)
    ctx.curve_to(x - w * 0.5, y + top, x + w * 0.5, y + top, x + w, y - 0.3)
    ctx.curve_to(x + w * 0.5, y + bot, x - w * 0.5, y + bot, x - w, y)
    ctx.close_path()
    ctx.save(); _c(ctx, (0.97, 0.94, 0.9)); ctx.fill_preserve(); ctx.clip()
    ir = (1.3 if expr != "fear" else 0.85) * (w / 2.6) * 1.15
    ix = x + (0.5 if near else 0.3)
    _circle(ctx, ix, y - 0.1, ir, (0.25, 0.14, 0.08), outline=False)
    _circle(ctx, ix, y - 0.1, ir * 0.55, (0.03, 0.02, 0.02), outline=False)
    _circle(ctx, ix - ir * 0.35, y - ir * 0.45, ir * 0.3, (1, 1, 1), outline=False)
    ctx.restore()
    ctx.move_to(x - w, y); ctx.curve_to(x - w * 0.5, y + top, x + w * 0.5, y + top, x + w, y - 0.3)
    ctx.line_to(x + w + 0.8, y - 1.0)
    ctx.set_line_width(0.9); _c(ctx, HAIR); ctx.stroke()      # mi mảnh hơn (21/12: mi + mày dính ở toàn thân)
    ctx.move_to(x - w * 0.6, y + bot * 0.8); ctx.curve_to(x, y + bot * 1.05, x + w * 0.5, y + bot, x + w * 0.9, y + 0.2)
    ctx.set_line_width(0.45); _c(ctx, HAIR, 0.7); ctx.stroke()


def _mouth(ctx, mx, my, expr, mouth):
    op, w = _VIS.get(mouth, _VIS["X"])
    if expr == "shout":
        op = max(op, 3.2) * 1.3; w *= 1.15
    elif expr == "smile":
        w *= 1.12
    cn = _CORNER.get(expr, 0)
    l, r = (mx - w / 2, my + cn), (mx + w / 2, my + cn)
    if op < 0.3:
        pressed = mouth in ("M", "B", "P")
        ctx.move_to(*l); ctx.curve_to(mx - w / 6, my - cn * 0.6, mx + w / 6, my - cn * 0.6, *r)
        ctx.set_line_width(1.5 if pressed else 1.1); _c(ctx, shade(LIP, 0.45)); ctx.stroke()
        _ellipse(ctx, mx, my + (1.5 if pressed else 1.2), w * 0.32, 0.8 if pressed else 0.6)
        _c(ctx, LIP, 0.85); ctx.fill()
        return

    def outline():
        ctx.move_to(*l)
        ctx.curve_to(mx - w / 4, my - op * 0.45, mx + w / 4, my - op * 0.45, *r)
        ctx.curve_to(mx + w / 3, my + op, mx - w / 3, my + op, *l)
        ctx.close_path()
    outline()
    ctx.save(); _c(ctx, (0.28, 0.05, 0.06)); ctx.fill_preserve(); ctx.clip()
    if mouth in ("A", "E", "I", "F") or expr == "shout":
        ctx.rectangle(mx - w / 2, my - op, w, op * 0.45 + 0.6); _c(ctx, (0.97, 0.95, 0.9)); ctx.fill()
    if mouth in ("A", "O", "U") or expr == "shout":
        _ellipse(ctx, mx, my + op * 0.8, w * 0.32, op * 0.35); _c(ctx, (0.80, 0.34, 0.34)); ctx.fill()
    if mouth == "F":
        ctx.rectangle(mx - w / 2, my + op * 0.2, w, op); _c(ctx, LIP); ctx.fill()
    ctx.restore()
    outline()
    ctx.set_line_width(1.5 if mouth in ("O", "U") else 1.1); _c(ctx, LIP); ctx.stroke()


def _head(ctx, cx, cy, s, skin, kit, expr="neutral", mouth="X", ph=0.0, blink=True, sway_amp=1.2):
    wrap = hex2rgb(kit.get("mau_vien", "#E53935"))
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    sway = math.sin(TAU * ph) * sway_amp
    ctx.move_to(-9, -6); ctx.curve_to(-15, -2, -14 + sway, 6, -17 + sway, 13)
    ctx.line_to(-13 + sway, 14); ctx.curve_to(-11, 6, -11, 0, -7, -5); ctx.close_path()
    _c(ctx, shade(wrap, 0.7)); ctx.fill_preserve(); ctx.set_line_width(0.9); _c(ctx, OUTLINE); ctx.stroke()
    _circle(ctx, -8.5, -7, 5.2, HAIR, lw=0.9)
    _ellipse(ctx, -3, 1, 8, 9.5); _c(ctx, HAIR); ctx.fill()
    ctx.move_to(-6.5, -6); ctx.curve_to(-2, -11.5, 7.5, -10, 8.6, -3.5)
    ctx.curve_to(9.5, 1, 8.5, 6, 7.2, 8.2); ctx.curve_to(5.5, 10.6, 1.5, 11.2, -1.5, 9.2)
    ctx.curve_to(-5.5, 6.5, -8, 1, -6.5, -6); ctx.close_path()
    _c(ctx, skin); ctx.fill_preserve()
    _light(ctx, -6, -10, 9, 11, hi=0.2, lo=0.38)
    ctx.save(); ctx.clip_preserve()
    _ellipse(ctx, -4, 6, 5.5, 6.5); _c(ctx, shade(skin, 0.6), 0.45); ctx.fill()
    _ellipse(ctx, 3, 11, 7, 2.6); _c(ctx, shade(skin, 0.55), 0.4); ctx.fill()
    ctx.restore()
    ctx.set_line_width(0.9); _c(ctx, OUTLINE); ctx.stroke()
    ctx.move_to(-1, -9.5); ctx.curve_to(3, -10.5, 7, -8.5, 8.2, -4)
    ctx.set_line_width(0.7); _c(ctx, (1, 0.95, 0.85), 0.6); ctx.stroke()
    ctx.arc(3.2, 4.0, 2.1, 0, TAU); _c(ctx, (0.92, 0.42, 0.40), 0.3); ctx.fill()
    _ellipse(ctx, -4.2, 1.5, 1.6, 2.4); _c(ctx, shade(skin, 0.85)); ctx.fill_preserve()
    ctx.set_line_width(0.7); _c(ctx, OUTLINE); ctx.stroke()
    _seg(ctx, (-4.4, 4), (-4.4, 5.8), 0.5, GOLD, outline=False)
    _circle(ctx, -4.4 + sway * 0.3, 6.6, 1.0, GOLD, lw=0.5)
    _poly(ctx, [(-6.8, -5), (-2, -8), (-3.5, -3), (-5.2, 3.5), (-6.8, 2)], HAIR, outline=False)
    _shape(ctx, [(-10.5, -3), (-10, -9), (-5, -13.5), (3, -14.2), (8.5, -11), (10.2, -6.5), (6.5, -6.2),
                 (1, -7.4), (-4.5, -6.5)], wrap, lw=1.0)
    for k in range(3):
        ctx.move_to(-9.5 + k, -5 - k * 2.6); ctx.curve_to(-3, -8 - k * 2.3, 3, -9 - k * 2.2, 9.4 - k * 1.2, -7.5 - k * 2)
    ctx.set_line_width(0.55); _c(ctx, shade(wrap, 0.6)); ctx.stroke()
    _circle(ctx, -9.5, -7, 2.2, shade(wrap, 0.85), lw=0.8)
    _circle(ctx, 0.5, -11.8, 1.1, GOLD, lw=0.4)
    ctx.rectangle(-4, -6.4, 13, 1.6); _c(ctx, shade(skin, 0.5), 0.35); ctx.fill()
    op = _EYE_OPEN.get(expr, 1.0)
    if blink and 0.93 < (ph * 1.7) % 1 < 0.98:
        op = 0.1
    t, rz = _BROW.get(expr, (0, 0))
    for ex, w, d, near in ((1.3, 2.5, 1, True), (6.6, 1.8, -1, False)):
        _eye(ctx, ex, -0.6, w, op, expr, near)
        by = -3.95 + rz - (0.6 if expr == "fear" else 0)
        ctx.move_to(ex - d * w * 1.1, by + 0.1)
        ctx.curve_to(ex - d * w * 0.3, by - 0.9, ex + d * w * 0.3, by - 0.6 + t * 0.5, ex + d * w * 1.05, by + t * 0.6)
        ctx.set_line_width(1.05 if near else 0.85); _c(ctx, HAIR); ctx.stroke()
    if expr in ("angry", "shout", "determined"):
        ctx.move_to(4.3, -3.5); ctx.line_to(4.0, -2.2); ctx.set_line_width(0.5); _c(ctx, shade(skin, 0.55)); ctx.stroke()
    ctx.move_to(7.6, -1.2); ctx.curve_to(8.6, 1.2, 10.1, 2.6, 8.3, 3.4)
    ctx.set_line_width(0.85); _c(ctx, shade(skin, 0.5)); ctx.stroke()
    if expr == "sad":
        _circle(ctx, 1.8, 2.6, 0.7, (0.7, 0.85, 1.0), outline=False)
    _mouth(ctx, 5.0, 6.0, expr, mouth)
    ctx.restore()


# ---------------------------------------------------------------- vũ khí
def _sword(ctx, hand, ang, L=44):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    tip = (hand[0] + d[0] * L, hand[1] + d[1] * L)
    base = (hand[0] + d[0] * 5, hand[1] + d[1] * 5)
    _poly(ctx, [(base[0] + n[0] * 2.2, base[1] + n[1] * 2.2), (tip[0] - d[0] * 4 + n[0] * 1.8, tip[1] - d[1] * 4 + n[1] * 1.8),
                tip, (tip[0] - d[0] * 4 - n[0] * 1.8, tip[1] - d[1] * 4 - n[1] * 1.8),
                (base[0] - n[0] * 2.2, base[1] - n[1] * 2.2)], (0.80, 0.82, 0.84), lw=1.2)
    _seg(ctx, base, (tip[0] - d[0] * 5, tip[1] - d[1] * 5), 0.8, (1, 1, 1), outline=False)
    _seg(ctx, (base[0] - n[0] * 5, base[1] - n[1] * 5), (base[0] + n[0] * 5, base[1] + n[1] * 5), 2.5, GOLD)
    pm = (hand[0] - d[0] * 6, hand[1] - d[1] * 6)
    _seg(ctx, pm, base, 3, (0.35, 0.12, 0.08))
    _circle(ctx, pm[0], pm[1], 2.2, GOLD, lw=0.8)


# ---------------------------------------------------------------- giáp vảy (path được cache)
def _scales(ctx, x0, x1, y0, y1, col, step=4.2):
    key = (x0, x1, y0, y1, step)
    pa = _CACHE.get(key)
    if pa is None:
        ctx.new_path(); row = 0; y = y0
        while y < y1:
            x = x0 + (step / 2 if row % 2 else 0)
            while x < x1:
                ctx.new_sub_path(); ctx.arc(x, y, step / 2, 0, math.pi); x += step
            y += step * 0.7; row += 1
        pa = _CACHE[key] = ctx.copy_path()
        ctx.new_path()
    ctx.new_path(); ctx.append_path(pa)
    ctx.set_line_width(0.75); _c(ctx, shade(col, 0.55)); ctx.stroke()


def _torso(ctx, cloth, armor, skin):
    _shape(ctx, [(-3.5, -36), (3.5, -36), (4, -29), (-4, -29)], skin, lw=1.2, grad=False)
    body = [(-11, 0), (11, 0), (9, -12), (12, -22), (12, -30), (-11, -31), (-12, -20), (-9, -12)]
    _shape(ctx, body, armor, lw=1.8)
    ctx.save(); _path(ctx, body); ctx.clip()
    _scales(ctx, -12, 13, -29, 0, armor)
    ctx.rectangle(-12, -31, 4, 31); _c(ctx, (0.1, 0.03, 0.05), 0.3); ctx.fill()     # mặt tối sau lưng
    ctx.restore()
    _poly(ctx, [(-8, -31), (8, -31), (3, -24), (-3, -24)], GOLD, lw=1)
    _poly(ctx, [(-11.5, -3), (11.5, -3), (11.5, 2), (-11.5, 2)], (0.35, 0.18, 0.10), lw=1.2)
    _circle(ctx, 4, -0.5, 2.4, GOLD, lw=0.8)


def _figure(ctx, kit, anim, ph, expr, mouth):
    p = pose(anim if anim in ("idle", "walk", "run", "attack", "die", "dead") else "idle", ph, "slash")
    s = math.sin(TAU * ph)
    if anim == "idle":
        p["armB"] = (20 + 3 * s, 35); p["armF"] = (35, 85)
    elif anim in ("walk", "run"):
        k = 30 if anim == "run" else 18
        p["armF"] = (20 + k * s, 60 if anim == "run" else 35)
        p["armB"] = (25 - k * 0.8 * s, 40 if anim == "run" else 30)
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    cloth = hex2rgb(kit.get("mau_ao", "#8D4925"))
    wrap = hex2rgb(kit.get("mau_vien", "#E53935"))
    armor = mix(RED, hex2rgb(kit.get("mau_giap", "#6D4C41")), 0.12)
    pants = shade(cloth, 0.55)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    bob = p["bob"]; lean = p["lean"]
    hip = (0, -50 - bob)
    la = math.radians(lean)
    sh = (hip[0] + 30 * math.sin(la), hip[1] - 30 * math.cos(la))
    nod = 0.8 * abs(s) if anim in ("walk", "run") else 0
    head = (hip[0] + 43 * math.sin(la), hip[1] - 43 * math.cos(la) + nod)
    twist = s * (0.08 if anim == "run" else 0.05) if anim in ("walk", "run") else 0.0
    sw = math.sin(TAU * ph - 1.0) * (8 if anim == "run" else 4)
    ctx.move_to(sh[0] - 6, sh[1] + 2)
    ctx.curve_to(sh[0] - 22, sh[1] + 12 + sw, hip[0] - 30, hip[1] + 4 - sw, hip[0] - 36 - abs(sw), hip[1] + 22 + sw)
    ctx.line_to(hip[0] - 24, hip[1] + 24)
    ctx.curve_to(hip[0] - 20, hip[1] + 5, sh[0] - 10, sh[1] + 16, sh[0] + 2, sh[1] + 4)
    ctx.close_path(); _c(ctx, shade(wrap, 0.62)); ctx.fill_preserve()
    ctx.set_line_width(1.5); _c(ctx, OUTLINE); ctx.stroke()

    def leg(lg, col):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _limb(ctx, hip, k, 9, col); _limb(ctx, k, f, 7.5, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 1), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)], (0.18, 0.11, 0.07), lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 14)
        _limb(ctx, sh, e, 7, col); _limb(ctx, e, h, 6, skin)
        _seg(ctx, mix(e, h, 0.55), mix(e, h, 0.8), 6.4, GOLD, outline=False)
        _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
        return h, a[0] + a[1]

    hB, aB = arm(p["armB"], shade(armor, 0.75))
    if anim == "attack":
        sa = aB
    elif anim in ("die", "dead"):
        sa = aB + 60
    else:
        sa = 25 + 0.3 * (aB - 55) + (10 * s if anim == "run" else 0)
    _sword(ctx, hB, sa)
    leg(p["legB"], shade(pants, 0.8))
    fl = math.radians(p["legF"][0]) * 6
    ctx.save(); ctx.translate(*hip)
    for i, x in enumerate((-12, -4, 4)):
        off = fl if i == 2 else fl * 0.3
        _shape(ctx, [(x, -2), (x + 9, -2), (x + 10 + off, 22), (x - 1 + off, 23)], shade(armor, 0.8 + 0.07 * i), lw=1.3, grad=False)
        _seg(ctx, (x - 1 + off, 22), (x + 10 + off, 21.5), 1.6, GOLD, outline=False)
    ctx.restore()
    leg(p["legF"], pants)
    ctx.save(); ctx.translate(*hip); ctx.rotate(la); ctx.scale(1.0 - abs(twist), 1.0)
    _torso(ctx, cloth, armor, skin)
    _shape(ctx, [(-6, -33), (7, -33), (10, -22), (-4, -20)], shade(armor, 0.95), lw=1.4, grad=False)
    ctx.restore()
    e2 = "fear" if anim == "die" and expr == "neutral" else expr
    _head(ctx, head[0] + 1, head[1] - 3, 0.95, skin, kit, e2, mouth, ph,
          blink=anim not in ("die", "dead"), sway_amp=3.0 if anim == "run" else 1.6)
    hF, _ = _pt(sh, p["armF"][0], 15), 0
    ctx.move_to(hF[0] + 2, hF[1] + 4); ctx.line_to(hF[0] + 7, hF[1] + 14); ctx.line_to(hF[0] + 1, hF[1] + 16)
    ctx.close_path(); _c(ctx, (0.1, 0.03, 0.04), 0.22); ctx.fill()        # bóng tay đổ lên thân
    arm(p["armF"], armor)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    wrap = hex2rgb(kit.get("mau_vien", "#E53935"))
    armor = mix(RED, hex2rgb(kit.get("mau_giap", "#6D4C41")), 0.12)
    br = 0.8 * math.sin(TAU * ph)
    tilt = {"shout": 4, "angry": 3, "sad": -5, "fear": -4, "smile": 2}.get(expr, 0)
    ctx.save(); ctx.translate(0, br * 0.5)
    _shape(ctx, [(-44, 0), (-30, -22), (22, -24), (40, 0), (46, 50), (-48, 50)], shade(wrap, 0.6), lw=2)
    _shape(ctx, [(-8, -30), (9, -30), (11, -12), (-9, -12)], skin, lw=1.6, grad=False)
    ctx.move_to(-9, -30); ctx.curve_to(-2, -20, 6, -20, 10, -28); ctx.line_to(10, -30); ctx.close_path()
    _c(ctx, shade(skin, 0.5), 0.6); ctx.fill()
    body = [(-40, 50), (-38, 8), (-30, -10), (-10, -16), (12, -16), (32, -10), (40, 8), (42, 50)]
    _shape(ctx, body, armor, lw=2.2)
    ctx.save(); _path(ctx, body); ctx.clip()
    _scales(ctx, -42, 44, -14, 50, armor, 7)
    ctx.rectangle(-6, -18, 30, 12); _c(ctx, (0.1, 0.03, 0.03), 0.3); ctx.fill()
    ctx.rectangle(-42, -16, 12, 66); _c(ctx, (0.1, 0.03, 0.05), 0.3); ctx.fill()
    ctx.restore()
    for sx in (-1, 1):
        _shape(ctx, [(sx * 18, -16), (sx * 36, -10), (sx * 44, 6), (sx * 28, 10)], shade(armor, 0.9), lw=1.6, grad=False)
        _seg(ctx, (sx * 44, 6), (sx * 28, 10), 2.5, GOLD, outline=False)
    _poly(ctx, [(-14, -16), (14, -16), (6, -2), (-6, -2)], GOLD, lw=1.4)
    for i in range(5):
        _circle(ctx, -8 + i * 4, -3 - abs(i - 2) * 1.2, 1.6, (0.9, 0.85, 0.7), lw=0.5)
    _shape(ctx, [(-40, 36), (42, 36), (42, 44), (-40, 44)], (0.35, 0.18, 0.10), lw=1.5, grad=False)
    armed = expr in ("determined", "angry", "shout")
    hand = (10, 26) if armed else (14, 34)
    if armed:
        _sword(ctx, hand, 150 if expr != "shout" else 140, 60)
    _limb(ctx, (34, 2), (30, 24), 11, shade(armor, 0.85))
    _limb(ctx, (30, 24), hand, 9, skin)
    _seg(ctx, mix((30, 24), hand, 0.4), mix((30, 24), hand, 0.75), 9.5, GOLD, outline=False)
    _circle(ctx, hand[0], hand[1], 5.5, skin, lw=1.2)
    ctx.save(); ctx.translate(2, -30); ctx.rotate(math.radians(tilt))
    _head(ctx, 0, -22, 2.1, skin, kit, expr, mouth, ph)
    ctx.restore()
    ctx.restore()


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 = 1,8 m.
       view="bust": nửa người, gốc giữa ngực, đầu cao ~60.
       view="mounted": cưỡi voi chiến có bành."""
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    elif view == "mounted":
        _ground_shadow(ctx, 20, 190, 0.35)
        eanim = anim if anim in ("walk", "run", "attack") else "walk"
        draw_elephant(ctx, kit, eanim, ph, white=False, riders=0)
        bob = (4 if eanim in ("run", "attack") else 2) * abs(math.sin(TAU * ph))
        ctx.save(); ctx.translate(-5, -250 - bob); ctx.scale(0.95, 0.95)
        _figure(ctx, kit, "attack" if anim == "attack" else "idle", ph, expr, mouth)
        ctx.restore()
    else:
        if anim in ("die", "dead"):
            k = 1.0 if anim == "dead" else min(1.0, ph * 1.3)
            _ground_shadow(ctx, -10 - 30 * k, 14 + 34 * k)
        else:
            _ground_shadow(ctx, 6, 18 + (4 if anim == "attack" else 0))
        ctx.scale(META["height"], META["height"])
        _figure(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
