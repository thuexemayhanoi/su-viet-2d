# -*- coding: utf-8 -*-
"""NV155 – Liễu Thăng, Tổng binh viện binh nhà Minh (1427). Kiểu cắt giấy 2D, cairo."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV155", "ten": "Liễu Thăng", "height": 1.02}
TAU = math.tau
GOLD = (0.86, 0.68, 0.26)
HAIR = (0.09, 0.07, 0.06)
BOOT = (0.12, 0.10, 0.09)
IRON = (0.80, 0.81, 0.84)
PLUME = (0.86, 0.10, 0.08)
SHADOW = (0.05, 0.03, 0.05)
LIGHT = (1, 0.95, 0.85)


def _rgba(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _ell(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.new_sub_path(); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()


def _fill_out(ctx, col, lw, a=1.0):
    _rgba(ctx, col, a); ctx.fill_preserve(); ctx.set_line_width(lw); _rgba(ctx, OUTLINE); ctx.stroke()


def _limb(ctx, p, q, w, col):
    _seg(ctx, p, q, w, col)
    dx, dy = q[0] - p[0], q[1] - p[1]
    L = math.hypot(dx, dy) or 1.0
    nx, ny = dy / L, -dx / L
    if nx < 0:
        nx, ny = -nx, -ny
    o = w * 0.22
    _seg(ctx, (p[0] + nx * o, p[1] + ny * o), (q[0] + nx * o, q[1] + ny * o), w * 0.3, mix(col, LIGHT, 0.3), outline=False)


def _scales(ctx, pts, col, lw):
    """vảy giáp dạng sóng: mỗi hàng là một đường cong liền (nhanh hơn nhiều so với từng cung)."""
    ctx.new_path()
    rows = {}
    for (x, y, r) in pts:
        rows.setdefault(round(y, 1), []).append((x, r))
    for y, xs in rows.items():
        xs.sort()
        ctx.move_to(xs[0][0] - xs[0][1], y)
        for x, r in xs:
            ctx.curve_to(x - r, y + r * 1.1, x + r, y + r * 1.1, x + r, y)
    ctx.set_line_width(lw); _rgba(ctx, col); ctx.stroke()


# ---------------------------------------------------------------- miệng
SHAPES = {"A": (2.8, 2.9, 1.5), "E": (3.6, 1.5, 0.6), "I": (3.8, 0.8, 0.2), "O": (2.0, 2.5, 1.2),
          "U": (1.2, 1.3, 0.6), "F": (2.8, 0.9, 0.2)}


def m_closed(m):
    return m not in SHAPES or m == "F"


def _jaw(mouth, expr):
    return 2.0 if expr == "shout" else SHAPES.get(mouth, (0, 0, 0))[2]


def _mouth(ctx, mx, my, mouth, expr, lw):
    lip, dark, teeth = (0.55, 0.25, 0.22), (0.22, 0.06, 0.05), (0.95, 0.92, 0.85)
    curve = {"smile": -1.3, "sad": 1.2, "fear": 0.9, "angry": 1.0, "neutral": -0.3}.get(expr, 0.0)
    m = "A" if (expr == "shout" and m_closed(mouth)) else mouth
    if m not in SHAPES:
        ctx.move_to(mx - 3.2, my + curve * 0.6)
        ctx.curve_to(mx - 1, my + 0.5, mx + 1, my + 0.5, mx + 3.2, my + curve)
        ctx.set_line_width(lw * 1.1); _rgba(ctx, dark); ctx.stroke()
        return
    w, h, _ = SHAPES[m]
    if expr == "shout":
        w, h = w * 1.25, h * 1.6
    elif expr == "fear":
        h *= 1.3
    if m in ("O", "U"):
        _ell(ctx, mx, my + h * 0.2, w, h); _rgba(ctx, dark); ctx.fill_preserve()
        ctx.set_line_width(lw * (1.2 if m == "O" else 2.0)); _rgba(ctx, lip); ctx.stroke()
        if m == "O":
            _ell(ctx, mx, my + h * 0.6, w * 0.5, h * 0.3); _rgba(ctx, (0.75, 0.3, 0.3)); ctx.fill()
        return
    ctx.move_to(mx - w, my + curve * 0.4)
    ctx.curve_to(mx - w * 0.5, my - h * 0.7, mx + w * 0.5, my - h * 0.7, mx + w, my + curve * 0.4)
    ctx.curve_to(mx + w * 0.6, my + h * 1.1, mx - w * 0.6, my + h * 1.1, mx - w, my + curve * 0.4)
    ctx.close_path()
    path = ctx.copy_path()
    _rgba(ctx, dark); ctx.fill()
    ctx.save(); ctx.append_path(path); ctx.clip()
    ctx.rectangle(mx - w, my - h, 2 * w, h * (0.6 if m not in ("I", "F") else 1.0)); _rgba(ctx, teeth); ctx.fill()
    if m == "A" or expr == "shout":
        _ell(ctx, mx, my + h * 0.6, w * 0.55, h * 0.35); _rgba(ctx, (0.75, 0.3, 0.3)); ctx.fill()
    ctx.restore()
    ctx.append_path(path); ctx.set_line_width(lw * 0.8); _rgba(ctx, lip); ctx.stroke()
    if m == "F":   # môi dưới cắn vào răng trên
        ctx.move_to(mx - w, my + 0.9); ctx.curve_to(mx - 1, my + 0.2, mx + 1, my + 0.2, mx + w, my + 0.9)
        ctx.set_line_width(lw * 1.6); _rgba(ctx, lip); ctx.stroke()


# ---------------------------------------------------------------- đầu (3/4 quay phải)
def _head(ctx, hx, hy, s, expr, mouth, ph, kit, lw=1.0, blink=False):
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    metal = hex2rgb(kit.get("mau_giap", "#757575"))
    trim = hex2rgb(kit.get("mau_vien", "#212121"))
    ctx.save(); ctx.translate(hx, hy); ctx.scale(s, s)
    sw = 1.8 * math.sin(TAU * ph)
    # chùm lông đỏ: một mảng tô duy nhất
    ctx.move_to(0, -23); ctx.curve_to(-4 + sw, -30, -14 + sw, -26, -15 + sw * 1.3, -11)
    ctx.curve_to(-11 + sw, -15, -7, -17, -1, -19); ctx.close_path()
    _fill_out(ctx, PLUME, lw * 0.8)
    ctx.move_to(-2, -22); ctx.curve_to(-6 + sw, -25, -10 + sw, -22, -12 + sw, -14)
    ctx.set_line_width(lw * 0.8); _rgba(ctx, shade(PLUME, 0.6)); ctx.stroke()
    _ell(ctx, -7.5, 1, 2.0, 3.0); _fill_out(ctx, shade(skin, 0.85), lw * 0.8)
    jaw = _jaw(mouth, expr)
    ctx.move_to(-8.5, -4)
    ctx.curve_to(-9, 6 + jaw, -5, 11 + jaw, 2, 11.5 + jaw)
    ctx.curve_to(7, 11.5 + jaw, 9.5, 6, 9.5, 1)
    ctx.curve_to(9.5, -6, 6, -10, 0, -10)
    ctx.curve_to(-5, -10, -8.3, -8, -8.5, -4)
    ctx.close_path()
    path = ctx.copy_path()
    _fill_out(ctx, skin, lw)
    ctx.save(); ctx.append_path(path); ctx.clip()
    _ell(ctx, -9, 2, 7, 13); _rgba(ctx, shade(skin, 0.55), 0.45); ctx.fill()
    _ell(ctx, 2, -5.5, 12, 2.2); _rgba(ctx, SHADOW, 0.22); ctx.fill()
    _ell(ctx, 6.5, 0.5, 2.6, 3.2); _rgba(ctx, LIGHT, 0.3); ctx.fill()
    _ell(ctx, 5.5, 4.5, 2, 1.3); _rgba(ctx, (0.85, 0.35, 0.3), 0.25); ctx.fill()
    ctx.restore()
    lid = {"neutral": 0.3, "angry": 0.35, "determined": 0.25, "sad": 0.45, "shout": 0.05,
           "smile": 0.5, "fear": 0.0, "dead": 1.0}.get(expr, 0.3)
    if blink:
        lid = 1.0
    for ex, ew in ((-0.5, 2.6), (6.0, 2.0)):
        ey = -0.8
        eh = 2.1 * (1 - lid) + 0.15
        _ell(ctx, ex, ey, ew, max(0.2, eh)); _rgba(ctx, (0.97, 0.95, 0.9)); ctx.fill()
        if lid < 0.9:
            ctx.save(); _ell(ctx, ex, ey, ew, max(0.2, eh)); ctx.clip()
            pr = 0.8 if expr == "fear" else 1.3
            _circle(ctx, ex + ew * 0.35, ey + 0.1, pr, (0.12, 0.07, 0.04), outline=False)
            _circle(ctx, ex + ew * 0.5, ey - 0.5, 0.4, (1, 1, 1), outline=False)
            ctx.restore()
        top = ey - eh
        ctx.move_to(ex - ew - 0.3, ey - 0.2)
        ctx.curve_to(ex - ew * 0.5, top - 0.3, ex + ew * 0.5, top - 0.3, ex + ew + 0.4, ey + 0.1)
        ctx.set_line_width(lw * 1.4); _rgba(ctx, HAIR); ctx.stroke()
    # lông mày: inner (phía mũi) hạ khi giận, nâng khi sợ/buồn
    br = {"neutral": (0.3, 0), "angry": (2.6, 0.6), "determined": (1.5, 0.2), "sad": (-2.4, -0.4),
          "shout": (2.4, -0.6), "smile": (-0.3, -0.6), "fear": (-2.4, -1.6), "dead": (0, 0.6)}.get(expr, (0, 0))
    for bx, bw, side in ((-0.5, 3.0, 1), (6.0, 2.3, -1)):
        y0 = -4.6 + br[1]
        inner = y0 + br[0] * 0.6
        outer = y0 - br[0] * 0.3
        a_, b_ = (outer, inner) if side == 1 else (inner, outer)
        ctx.move_to(bx - bw, a_); ctx.curve_to(bx - bw * 0.3, y0 - 1.1, bx + bw * 0.3, y0 - 1.0, bx + bw, b_)
        ctx.set_line_width(lw * 2.3); _rgba(ctx, HAIR); ctx.stroke()
    fold = shade(skin, 0.55)
    if expr in ("angry", "shout", "determined"):
        for xx in (2.3, 3.2):
            ctx.move_to(xx, -4.8); ctx.line_to(xx + 0.2, -2.9)
        ctx.set_line_width(lw * 0.6); _rgba(ctx, fold); ctx.stroke()
    elif expr in ("fear", "sad"):
        ctx.move_to(0, -6.8); ctx.curve_to(2, -7.4, 4, -7.4, 6, -6.8)
        ctx.set_line_width(lw * 0.5); _rgba(ctx, fold); ctx.stroke()
    ctx.move_to(3.8, -2.5); ctx.curve_to(5.5, 0, 8.8, 1.8, 7.6, 3.3)
    ctx.curve_to(6.8, 3.9, 5.5, 3.8, 4.6, 3.2)
    ctx.set_line_width(lw * 1.0); _rgba(ctx, fold); ctx.stroke()
    _mouth(ctx, 4.0, 6.6 + jaw * 0.35, mouth, expr, lw)
    ctx.move_to(4.2, 4.6); ctx.curve_to(2.0, 4.4, 0.5, 6.0, -0.5, 8.5)
    ctx.curve_to(1.2, 6.8, 2.6, 5.6, 4.2, 5.3); ctx.curve_to(6.0, 5.4, 7.6, 6.6, 8.4, 8.6)
    ctx.curve_to(7.8, 6.0, 6.2, 4.6, 4.2, 4.6); _rgba(ctx, HAIR); ctx.fill()
    ctx.move_to(2.6, 9.6 + jaw); ctx.curve_to(3.2, 13 + jaw, 2.6, 16 + jaw, 1.4 + sw * 0.3, 19 + jaw)
    ctx.curve_to(4.0, 16 + jaw, 5.4, 12.5 + jaw, 5.4, 9.8 + jaw); ctx.close_path()
    _rgba(ctx, HAIR); ctx.fill()
    # mũ trụ nâng cao, vành ở trán, không che mắt
    ctx.move_to(-10.5, -6); ctx.curve_to(-10.5, -16, 10.5, -16, 10.5, -6)
    ctx.line_to(10.5, -5); ctx.line_to(-10.5, -5); ctx.close_path()
    hp = ctx.copy_path()
    _fill_out(ctx, metal, lw)
    ctx.save(); ctx.append_path(hp); ctx.clip()
    _ell(ctx, -9, -7, 8, 10); _rgba(ctx, shade(metal, 0.5), 0.5); ctx.fill()
    ctx.move_to(3, -13); ctx.curve_to(7, -12, 9, -9, 9.5, -6.5); ctx.set_line_width(1.6)
    _rgba(ctx, (1, 1, 1), 0.55); ctx.stroke()
    ctx.restore()
    ctx.rectangle(-11, -7.2, 22, 2.4); _fill_out(ctx, trim, lw * 0.7)
    ctx.rectangle(-2, -7.2, 4, 2.4); _rgba(ctx, GOLD); ctx.fill()
    _poly(ctx, [(-10.5, -5), (-12.5, 6), (-6.5, 7.5), (-6.5, -5)], shade(metal, 0.7), lw=lw)
    _poly(ctx, [(-1.4, -14.6), (1.4, -14.6), (0.5, -21), (-0.5, -21)], metal, lw=lw * 0.8)
    _circle(ctx, 0, -21.5, 1.6, GOLD, lw=lw * 0.6)
    ctx.restore()


# ---------------------------------------------------------------- kiếm
def _sword(ctx, hand, ang, swoosh=0.0):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    tip = (hand[0] + d[0] * 46, hand[1] + d[1] * 46)
    base = (hand[0] + d[0] * 5, hand[1] + d[1] * 5)
    _poly(ctx, [(base[0] + n[0] * 1.8, base[1] + n[1] * 1.8), (tip[0] - d[0] * 4 + n[0] * 1.4, tip[1] - d[1] * 4 + n[1] * 1.4),
                tip, (tip[0] - d[0] * 4 - n[0] * 1.4, tip[1] - d[1] * 4 - n[1] * 1.4),
                (base[0] - n[0] * 1.8, base[1] - n[1] * 1.8)], IRON, lw=1.2)
    _seg(ctx, base, tip, 0.8, (1, 1, 1), outline=False)
    _seg(ctx, (base[0] + n[0] * 5, base[1] + n[1] * 5), (base[0] - n[0] * 5, base[1] - n[1] * 5), 2.2, GOLD)
    _seg(ctx, hand, (hand[0] - d[0] * 8, hand[1] - d[1] * 8), 2.5, (0.25, 0.1, 0.08))
    if swoosh > 0:
        ctx.new_path(); ctx.arc(hand[0], hand[1], 44, -2.6, 0.6)
        ctx.set_line_width(7); _rgba(ctx, (1, 1, 0.95), 0.35 * swoosh); ctx.stroke()


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    a = anim if anim in ("idle", "walk", "run", "attack", "die", "dead") else "idle"
    p = pose(a, ph, "slash")
    if a == "idle":
        p["armF"] = (-32, 108); p["armB"] = (22, 30)
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    armor = hex2rgb(kit.get("mau_giap", "#757575"))
    trim = hex2rgb(kit.get("mau_vien", "#212121"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    k = min(1.0, ph * 1.3) if a == "die" else (1.0 if a == "dead" else 0.0)
    if a in ("die", "dead"):
        expr = "dead" if k > 0.9 else "fear"
    _ell(ctx, -6 - 48 * k, 0, 30 + 38 * k, 5 + 2 * k); _rgba(ctx, SHADOW, 0.3); ctx.fill()
    drop = k > 0.55
    if drop:   # kiếm tuột tay, nằm sát tay người ngã
        _sword(ctx, (-30, -3), 100)
    ctx.save(); ctx.scale(META["height"], META["height"])
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    fl = (14 if a == "run" else 6 if a == "walk" else 2) * math.sin(TAU * ph)
    blow = 18 if a == "run" else 8 if a == "walk" else 0
    cl = 1.0 - 0.5 * k   # áo choàng thu gọn khi ngã
    ctx.move_to(sh[0] - 6, sh[1] - 3); ctx.line_to(sh[0] + 4, sh[1] - 1)
    ctx.curve_to(hip[0] - 6, hip[1] + 10, hip[0] - (14 + blow) * cl, hip[1] + 30 * cl, hip[0] - (22 + blow * 1.5) * cl, hip[1] + (40 + fl) * cl)
    ctx.curve_to(hip[0] - (30 + blow) * cl, hip[1] + (30 - fl) * cl, hip[0] - (30 + blow) * cl, hip[1] + 5, sh[0] - 6, sh[1] - 3)
    _fill_out(ctx, shade(cloth, 0.6), 1.8)

    def arm(ang, col, front):
        e = _pt(sh, ang[0], 15); h = _pt(e, ang[0] + ang[1], 15)
        _limb(ctx, sh, e, 7.5, col)
        _limb(ctx, e, h, 6.5, shade(armor, 1.0 if front else 0.75))
        _circle(ctx, h[0], h[1], 3.4, skin if front else shade(skin, 0.8), lw=1)
        return h, ang[0] + ang[1]

    def leg(lg, col, bc):
        kn = _pt(hip, lg[0], 25); f = _pt(kn, lg[0] - lg[1], 24)
        _limb(ctx, hip, kn, 9.5, col); _limb(ctx, kn, f, 8.5, bc)
        _poly(ctx, [(f[0] - 4, f[1] - 4), (f[0] + 9, f[1] - 3), (f[0] + 10, f[1] + 2), (f[0] - 4, f[1] + 2)], bc, lw=1)
        return kn

    hB, aB = arm(p["armB"], shade(cloth, 0.7), False)
    if not drop:
        _sword(ctx, hB, aB, 1.0 if (a == "attack" and 0.33 < ph < 0.62) else 0.0)
    kB = leg(p["legB"], shade(cloth, 0.5), shade(BOOT, 0.8))
    kF = leg(p["legF"], shade(cloth, 0.7), BOOT)
    x0, x1 = min(kB[0], kF[0]) - 9, max(kB[0], kF[0]) + 9
    yb = max(kB[1], kF[1]) + 4
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (x1, yb), ((x0 + x1) / 2, yb - 4), (x0, yb)], cloth, lw=1.6)
    _poly(ctx, [(hip[0] - 13, hip[1] - 3), (hip[0] + 13, hip[1] - 3), (hip[0] + 15, hip[1] + 15), (hip[0] - 15, hip[1] + 15)], armor, lw=1.5)
    _scales(ctx, [(hip[0] - 12 + c * 5, hip[1] + 1 + r * 5, 2.5) for r in range(3) for c in range(6)], shade(armor, 0.55), 0.8)
    t = [(hip[0] - 12 * n[0], hip[1] - 12 * n[1]), (hip[0] + 12 * n[0], hip[1] + 12 * n[1]),
         (sh[0] + 11 * n[0], sh[1] + 11 * n[1]), (sh[0] - 11 * n[0], sh[1] - 11 * n[1])]
    _poly(ctx, t, armor)
    ctx.save(); ctx.move_to(*t[0])
    for q in t[1:]:
        ctx.line_to(*q)
    ctx.close_path(); ctx.clip()
    ctx.translate(*hip); ctx.rotate(math.radians(lean))
    _scales(ctx, [(-12 + u, -4 - v * 5, 2.4) for v in range(6) for u in range(0, 26, 5)], shade(armor, 0.55), 0.8)
    ctx.rectangle(-14, -32, 10, 34); _rgba(ctx, SHADOW, 0.35); ctx.fill()
    ctx.rectangle(9, -30, 2, 30); _rgba(ctx, LIGHT, 0.7); ctx.fill()
    ctx.restore()
    mid = mix(hip, sh, 0.62)
    _circle(ctx, mid[0] + 2 * n[0] - 1, mid[1] + 2 * n[1] + 1, 4, SHADOW, outline=False)
    _circle(ctx, mid[0] + 3 * n[0], mid[1] + 3 * n[1], 4, mix(IRON, GOLD, 0.4), lw=1)
    _poly(ctx, [(sh[0] - 6, sh[1] - 1), (sh[0] + 6, sh[1] - 1), (sh[0] + 1, sh[1] + 6)], cloth, lw=1.2)
    _seg(ctx, (hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), 3.5, trim)
    _poly(ctx, [(hip[0] + 1, hip[1] - 4.5), (hip[0] + 6, hip[1] - 4.5), (hip[0] + 6, hip[1] + 0.5), (hip[0] + 1, hip[1] + 0.5)], GOLD, lw=0.8)
    blink = a == "idle" and (ph * 2.0) % 1.0 < 0.05
    _head(ctx, head[0], head[1] + 1, 1.0, expr, mouth, ph, kit, lw=1.0, blink=blink)
    arm(p["armF"], cloth, True)
    ctx.new_path(); ctx.arc(sh[0], sh[1] + 1, 7.5, math.pi * 1.05, math.pi * 2.05); ctx.close_path()
    _fill_out(ctx, armor, 1.4)
    _circle(ctx, sh[0] + 1, sh[1] - 1, 2, GOLD, outline=False)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    armor = hex2rgb(kit.get("mau_giap", "#757575"))
    trim = hex2rgb(kit.get("mau_vien", "#212121"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    br = 1.6 * math.sin(TAU * ph)
    rise = -3 if expr == "shout" else (3 if expr in ("sad", "fear") else 0)
    sy = -24 + rise + br * 0.5
    talk = 0.0 if m_closed(mouth) else 1.2
    _poly(ctx, [(-62, sy + 6), (58, sy + 6), (74, 70), (-80, 70)], shade(cloth, 0.55), lw=2.5)
    body = [(-52, sy), (50, sy), (58, 70), (-56, 70)]
    _poly(ctx, body, armor, lw=2.5)
    ctx.save(); ctx.move_to(*body[0])
    for q in body[1:]:
        ctx.line_to(*q)
    ctx.close_path(); ctx.clip()
    _scales(ctx, [(-58 + c * 9, sy + 8 + r * 9, 4.5) for r in range(9) for c in range(14)], shade(armor, 0.55), 1.3)
    ctx.rectangle(-70, sy - 5, 55, 90); _rgba(ctx, SHADOW, 0.33); ctx.fill()
    _ell(ctx, -2, sy + 6, 34, 12); _rgba(ctx, SHADOW, 0.35); ctx.fill()        # bóng đầu đổ xuống ngực
    ctx.move_to(44, sy + 4); ctx.line_to(53, 70); ctx.set_line_width(6); _rgba(ctx, LIGHT, 0.5); ctx.stroke()
    ctx.restore()
    ctx.new_path(); ctx.arc(3, 33 + br, 11, 0, TAU); _rgba(ctx, SHADOW, 0.35); ctx.fill()
    ctx.arc(6, 30 + br, 11, 0, TAU); _fill_out(ctx, mix(IRON, GOLD, 0.35), 2)
    ctx.arc(9, 27 + br, 5, 0, TAU); _rgba(ctx, (1, 1, 1), 0.45); ctx.fill()
    _poly(ctx, [(-20, sy - 2), (22, sy - 2), (4, sy + 22)], cloth, lw=2)
    _seg(ctx, (-20, sy - 1), (4, sy + 21), 2.5, trim, outline=False)
    _seg(ctx, (22, sy - 1), (4, sy + 21), 2.5, trim, outline=False)
    _poly(ctx, [(-10, sy - 18), (14, sy - 18), (12, sy + 2), (-8, sy + 2)], shade(skin, 0.75), lw=2)
    _poly(ctx, [(-10, sy - 18), (14, sy - 18), (13, sy - 10), (-9, sy - 6)], shade(skin, 0.5), outline=False)
    for x, c in ((-50, shade(armor, 0.65)), (48, armor)):
        ctx.new_path(); ctx.arc(x, sy + 10, 20, math.pi * 1.02, math.pi * 2.0); ctx.close_path(); _fill_out(ctx, c, 2.2)
        ctx.new_path(); ctx.arc(x, sy + 10, 13, math.pi * 1.15, math.pi * 1.85)
        ctx.set_line_width(1.2); _rgba(ctx, shade(c, 0.6)); ctx.stroke()
        _circle(ctx, x + 3, sy - 2, 4, GOLD, lw=1.5)
    blink = (ph * 2.0) % 1.0 < 0.04
    nod = talk * math.sin(TAU * ph * 3)
    tilt = {"sad": -4, "angry": 3, "shout": -3, "fear": -2}.get(expr, 0)
    ctx.save(); ctx.translate(2, sy - 40 + nod * 0.6); ctx.rotate(math.radians(nod * 1.5 + tilt))
    _head(ctx, 0, 0, 2.6, expr, mouth, ph, kit, lw=0.85, blink=blink)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải; view="bust": nửa người, gốc giữa ngực."""
    ph = float(ph) % 1.0
    ctx.save(); ctx.new_path()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.new_path(); ctx.restore()
