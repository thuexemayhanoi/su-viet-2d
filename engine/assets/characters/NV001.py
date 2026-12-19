# -*- coding: utf-8 -*-
"""NV001 - An Dương Vương (Thục Phán), vua Âu Lạc. Vẽ cutout 2D bằng cairo."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV001", "ten": "An Dương Vương (Thục Phán)", "height": 1.03}
TAU = math.tau
KING = hex2rgb("#B8860B")
HAIR = (0.10, 0.08, 0.07)
BEARD = (0.20, 0.17, 0.15)
BRONZE = (0.72, 0.52, 0.22)
WOOD = (0.45, 0.30, 0.15)
LIP = (0.55, 0.28, 0.24)
# brow_inner_dy, brow_outer_dy, eye_open, mouth_curve, extra_open, brow_w
EXPR = {"neutral": (0, 0, 1.0, 0.05, 0, 3.0), "angry": (5, -3, 0.75, -0.5, 0, 3.8),
        "determined": (3, -1, 0.8, -0.2, 0, 3.4), "sad": (-7, 4, 0.6, -0.8, 0, 2.8),
        "shout": (4.5, -3, 1.1, -0.3, 0.8, 3.8), "smile": (-1, -1.5, 0.55, 1.0, 0, 3.0),
        "fear": (-6, -3, 1.4, -0.4, 0.35, 2.6)}
VIS = {"X": (1.0, 0.0, 0), "A": (1.0, 1.0, 0), "E": (1.2, 0.5, 0), "I": (1.3, 0.28, 0),
       "O": (0.7, 0.9, 1), "U": (0.45, 0.5, 1), "F": (0.95, 0.18, 2)}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _lit(rgb):
    return mix(rgb, (1.0, 0.96, 0.85), 0.28)


def _gfill(ctx, rgb, x0, y0, x1, y1, lw=2.0, outline=True):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    g.add_color_stop_rgb(0, *_lit(rgb)); g.add_color_stop_rgb(0.45, *rgb); g.add_color_stop_rgb(1, *shade(rgb, 0.5))
    ctx.set_source(g)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _gpoly(ctx, pts, rgb, lw=2.0, rim=False):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _gfill(ctx, rgb, min(xs), min(ys), max(xs), max(ys), lw)
    if rim:  # viền sáng phía nguồn sáng (trên-trái)
        ctx.move_to(*pts[-1]); ctx.line_to(*pts[0])
        ctx.set_line_width(lw * 0.8); _c(ctx, (1, 0.95, 0.8), 0.55); ctx.stroke()


def _limb(ctx, p, q, w, rgb):
    _seg(ctx, p, q, w, shade(rgb, 0.62))
    o = w * 0.16
    ctx.set_line_cap(1); ctx.set_line_width(w * 0.6); _c(ctx, rgb)
    ctx.move_to(p[0] - o, p[1] - o); ctx.line_to(q[0] - o, q[1] - o); ctx.stroke()


def _ellipse(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()


def _drum(ctx, x, y, r, col, dark):
    _circle(ctx, x, y, r, col, lw=1)
    for k in (0.72, 0.45):
        ctx.arc(x, y, r * k, 0, TAU); ctx.set_line_width(max(0.6, r * 0.08)); _c(ctx, dark); ctx.stroke()
    ctx.move_to(x + r * 0.38, y)
    for i in range(1, 16):
        a = i * TAU / 16; rr = r * (0.38 if i % 2 == 0 else 0.12)
        ctx.line_to(x + rr * math.cos(a), y + rr * math.sin(a))
    ctx.close_path(); _c(ctx, dark); ctx.fill()


def _zigzag(ctx, x0, x1, y, h, col, lw=1.0):
    n = max(2, int(abs(x1 - x0) / (h * 1.6)))
    ctx.move_to(x0, y)
    for i in range(1, n + 1):
        ctx.line_to(x0 + (x1 - x0) * i / n, y + (h if i % 2 else 0))
    ctx.set_line_width(lw); _c(ctx, col); ctx.stroke()


def _crown(ctx, hx, hy, s, kit, ph, fs=1.0):
    trim = hex2rgb(kit.get("mau_vien", "#FFB300"))
    sway = math.sin(TAU * ph) * 2.5
    W = (0.95, 0.92, 0.85)
    for i, (a, L, col) in enumerate([(-58, 30, W), (-38, 36, KING), (-20, 40, W), (-4, 34, trim), (12, 26, (0.55, 0.30, 0.15))]):
        L = L * fs
        base = (hx - 2 * s, hy - 7 * s)
        tip = _pt(base, 180 + a + sway * (1 + i * 0.3), L * s)
        mid = ((base[0] + tip[0]) / 2, (base[1] + tip[1]) / 2)
        n = (-(tip[1] - base[1]) / (L * s), (tip[0] - base[0]) / (L * s))
        w = 3.6 * s
        ctx.move_to(*base)
        ctx.curve_to(mid[0] + n[0] * w, mid[1] + n[1] * w, tip[0] + n[0] * w * 0.4, tip[1] + n[1] * w * 0.4, *tip)
        ctx.curve_to(mid[0] - n[0] * w, mid[1] - n[1] * w, base[0], base[1], *base)
        _gfill(ctx, col, base[0], tip[1], tip[0], base[1], lw=1.2 * max(1, s * 0.5))
        _seg(ctx, base, tip, 0.8 * s, shade(col, 0.55), outline=False)
    band = [(hx - 11 * s, hy - 3 * s), (hx + 11 * s, hy - 4 * s), (hx + 10 * s, hy - 10 * s), (hx - 10 * s, hy - 9 * s)]
    _gpoly(ctx, band, trim, lw=1.5 * max(1, s * 0.5))
    _zigzag(ctx, hx - 9 * s, hx + 9 * s, hy - 8 * s, 2.5 * s, shade(trim, 0.5), 0.8 * s)
    _circle(ctx, hx + 2 * s, hy - 6.5 * s, 2.2 * s, (0.85, 0.2, 0.12), lw=1)


def _mouth(ctx, mx, my, S, viseme, expr):
    w0, op, rnd = VIS.get(viseme, VIS["X"])
    e = EXPR.get(expr, EXPR["neutral"]); curve, extra = e[3], e[4]
    if viseme == "X" and expr in ("shout", "fear"):
        op, w0 = 0.5 + extra * 0.5, 1.05
    op = min(1.35, op + (extra * 0.4 if op > 0 else 0))
    w = 8 * S * w0
    cy = my - curve * 3 * S
    if op <= 0.02 or rnd == 2:
        ctx.move_to(mx - w, cy)
        ctx.curve_to(mx - w / 3, my + curve * 1.5 * S, mx + w / 3, my + curve * 1.5 * S, mx + w, cy)
        ctx.set_line_width(2.0 * S); _c(ctx, OUTLINE); ctx.stroke()
        ctx.move_to(mx - w * 0.5, my + 2.2 * S); ctx.line_to(mx + w * 0.5, my + 2.2 * S)
        ctx.set_line_width(1.6 * S); _c(ctx, LIP); ctx.stroke()
        if rnd == 2:
            _poly(ctx, [(mx - w * 0.55, my - 1.4 * S), (mx + w * 0.55, my - 1.4 * S),
                        (mx + w * 0.45, my + 1.6 * S), (mx - w * 0.45, my + 1.6 * S)], (0.97, 0.95, 0.9), lw=0.8 * S)
        return
    h = 9 * S * op
    if rnd:
        _ellipse(ctx, mx, my + h * 0.2, w * 0.85, h * 0.62)
    else:
        ctx.move_to(mx - w, cy)
        ctx.curve_to(mx - w * 0.5, my - h * 0.3, mx + w * 0.5, my - h * 0.3, mx + w, cy)
        ctx.curve_to(mx + w * 0.6, my + h, mx - w * 0.6, my + h, mx - w, cy)
        ctx.close_path()
    _c(ctx, (0.25, 0.06, 0.05)); ctx.fill_preserve()
    ctx.set_line_width(1.8 * S); _c(ctx, LIP); ctx.stroke_preserve()
    ctx.save(); ctx.clip()
    if op > 0.22:
        _ellipse(ctx, mx, my - h * 0.32, w * 0.85, h * 0.26); _c(ctx, (0.96, 0.94, 0.88)); ctx.fill()
    if op > 0.45:
        _ellipse(ctx, mx, my + h * 0.62, w * 0.5, h * 0.25); _c(ctx, (0.78, 0.32, 0.32)); ctx.fill()
    ctx.restore()


def _eye(ctx, x, y, S, op, look=0.6, smile=False):
    w, h = 5.2 * S, 3.4 * S * op
    if h < 0.6 * S:
        ctx.move_to(x - w, y); ctx.curve_to(x - w / 2, y + 1.2 * S, x + w / 2, y + 1.2 * S, x + w, y)
        ctx.set_line_width(1.6 * S); _c(ctx, OUTLINE); ctx.stroke(); return
    lo = 0.3 if smile else 0.8  # mắt cười: mí dưới đẩy lên
    ctx.move_to(x - w, y); ctx.curve_to(x - w / 2, y - h, x + w / 2, y - h, x + w, y)
    ctx.curve_to(x + w / 2, y + h * lo, x - w / 2, y + h * lo, x - w, y); ctx.close_path()
    _c(ctx, (0.97, 0.95, 0.9)); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    pr = 2.6 * S * (0.75 if op > 1.2 else 1.0)
    px = x + look * S * 1.5
    _circle(ctx, px, y, pr, (0.22, 0.13, 0.07), outline=False)
    _circle(ctx, px, y, pr * 0.5, (0.03, 0.02, 0.02), outline=False)
    _circle(ctx, px - 0.9 * S, y - 0.9 * S, 0.65 * S, (1, 1, 1), outline=False)
    ctx.rectangle(x - w, y - h, 2 * w, h * 0.35); _c(ctx, (0, 0, 0), 0.18); ctx.fill()
    ctx.restore()
    ctx.move_to(x - w, y); ctx.curve_to(x - w / 2, y - h, x + w / 2, y - h, x + w, y)
    ctx.set_line_width(1.8 * S); _c(ctx, OUTLINE); ctx.stroke()


def _brow(ctx, x, y, S, inner_dy, outer_dy, inner_right, bw):
    d = 1 if inner_right else -1
    pi = (x + d * 5.5 * S, y + inner_dy * S * 0.6)
    po = (x - d * 5.5 * S, y + outer_dy * S * 0.6)
    pm = ((pi[0] + po[0]) / 2, min(pi[1], po[1]) - 1.2 * S)
    ctx.move_to(po[0], po[1] - 0.6 * S); ctx.curve_to(pm[0], pm[1] - bw * 0.5 * S, pm[0], pm[1] - bw * 0.5 * S, pi[0], pi[1] - bw * 0.5 * S)
    ctx.line_to(pi[0], pi[1] + bw * 0.5 * S); ctx.curve_to(pm[0], pm[1] + bw * 0.4 * S, pm[0], pm[1] + bw * 0.4 * S, po[0], po[1] + 0.6 * S)
    ctx.close_path(); _c(ctx, (0.14, 0.11, 0.10)); ctx.fill()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, anim, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    cloth = mix(hex2rgb(kit.get("mau_ao", "#8D6E63")), KING, 0.45)
    trim = hex2rgb(kit.get("mau_vien", "#FFB300"))
    bi, bo, eo, curve, extra, bw = EXPR.get(expr, EXPR["neutral"])
    s = math.sin(TAU * ph)
    breath = s * 1.2
    tilt = {"sad": 6, "fear": -3, "shout": -4, "angry": 2}.get(expr, 0) + s * 0.8
    _gpoly(ctx, [(-50, -18), (48, -20), (62, 60), (-64, 60)], shade(trim, 0.7))
    _gpoly(ctx, [(-44, -20 + breath), (42, -22 + breath), (50, 60), (-52, 60)], cloth, rim=True)
    _poly(ctx, [(-10, -22 + breath), (16, -22 + breath), (4, 8)], shade(cloth, 0.75), lw=1.5)
    for x in (-30, 30):
        _drum(ctx, x, 14 + breath, 10, mix(cloth, trim, 0.55), shade(cloth, 0.45))
    _zigzag(ctx, -48, 46, 36, 4, trim, 1.6)
    _seg(ctx, (-50, 44), (48, 44), 4, trim, outline=False)
    # bóng đầu + râu đổ xuống ngực (lệch phải, xa nguồn sáng)
    _ellipse(ctx, 10, -12 + breath, 26, 14); _c(ctx, (0.1, 0.05, 0.0), 0.28); ctx.fill()
    _gpoly(ctx, [(-9, -36), (11, -36), (12, -18), (-9, -18)], shade(skin, 0.85))
    _poly(ctx, [(-9, -36), (11, -36), (11, -26), (-9, -30)], shade(skin, 0.55), outline=False)
    ctx.save(); ctx.translate(0, -58); ctx.rotate(math.radians(tilt)); ctx.translate(0, 58)
    hx, hy = 2, -60
    mo = VIS.get(mouth, VIS["X"])[1] + (extra if expr in ("shout", "fear") else 0)
    jaw = 4 * min(1.4, mo)
    _circle(ctx, hx - 8, hy - 18, 13, HAIR, lw=1.5)
    _ellipse(ctx, hx - 2, hy - 2, 24, 29); _c(ctx, HAIR); ctx.fill()
    ctx.move_to(hx - 20, hy - 6)
    ctx.curve_to(hx - 22, hy - 30, hx + 22, hy - 32, hx + 21, hy - 6)
    ctx.curve_to(hx + 21, hy + 16 + jaw, hx + 10, hy + 27 + jaw, hx + 1, hy + 27 + jaw)
    ctx.curve_to(hx - 10, hy + 27 + jaw, hx - 20, hy + 16 + jaw, hx - 20, hy - 6)
    ctx.close_path()
    g = cairo.RadialGradient(hx - 8, hy - 12, 4, hx + 2, hy, 32)
    g.add_color_stop_rgb(0, *_lit(skin)); g.add_color_stop_rgb(0.6, *skin); g.add_color_stop_rgb(1, *shade(skin, 0.68))
    ctx.set_source(g); ctx.fill_preserve()
    ctx.save(); ctx.clip_preserve()
    ctx.new_path(); _ellipse(ctx, hx + 27, hy + 6, 16, 34); _c(ctx, shade(skin, 0.45), 0.4); ctx.fill()
    ctx.rectangle(hx - 24, hy - 26, 48, 7); _c(ctx, (0, 0, 0), 0.2); ctx.fill()
    ctx.restore()
    ctx.set_line_width(2.2); _c(ctx, OUTLINE); ctx.stroke()
    ctx.move_to(hx - 19, hy - 14); ctx.curve_to(hx - 21, hy - 4, hx - 20, hy + 6, hx - 17, hy + 12)
    ctx.set_line_width(1.6); _c(ctx, (1, 0.93, 0.78), 0.6); ctx.stroke()  # viền sáng má trái
    _ellipse(ctx, hx - 19, hy + 2, 4, 6.5); _gfill(ctx, skin, hx - 23, hy - 4, hx - 15, hy + 8, 1.5)
    _poly(ctx, [(hx - 20, hy - 14), (hx - 6, hy - 24), (hx + 14, hy - 22), (hx + 20, hy - 12), (hx + 4, hy - 19)], HAIR, lw=1)
    blink = 0.9 < ph < 0.95
    op = 0.05 if blink else eo
    sm = expr == "smile"
    _eye(ctx, hx - 8, hy - 4, 1.0, op, 0.6, sm)
    _eye(ctx, hx + 11, hy - 4, 0.92, op, 0.6, sm)
    for ex, ir in ((hx - 8, True), (hx + 11, False)):
        _brow(ctx, ex, hy - 11 - (2 if expr == "fear" else 0), 1.0, bi, bo, ir, bw)
    if expr in ("angry", "determined", "shout"):
        _seg(ctx, (hx + 0.5, hy - 13), (hx + 1.5, hy - 9), 0.9, shade(skin, 0.6), outline=False)
    if expr in ("sad", "fear"):
        for dx in (-4, 4):
            _seg(ctx, (hx + 2 + dx, hy - 17), (hx + 2 + dx * 1.6, hy - 14), 0.8, shade(skin, 0.6), outline=False)
    ctx.move_to(hx - 6, hy - 18); ctx.line_to(hx + 8, hy - 18.5)
    ctx.set_line_width(0.8); _c(ctx, shade(skin, 0.7)); ctx.stroke()
    _poly(ctx, [(hx + 2, hy - 4), (hx + 7, hy + 7), (hx + 1, hy + 8)], shade(skin, 0.72), outline=False)
    ctx.move_to(hx + 2, hy - 4); ctx.curve_to(hx + 6, hy + 4, hx + 8, hy + 7, hx + 2, hy + 8)
    ctx.set_line_width(1.4); _c(ctx, OUTLINE); ctx.stroke()
    if sm:
        for cx in (hx - 12, hx + 14):
            _circle(ctx, cx, hy + 5, 4.5, mix(skin, (0.9, 0.35, 0.3), 0.5), outline=False)
    by = hy + 20 + jaw
    ctx.move_to(hx - 19, hy + 4)
    ctx.curve_to(hx - 17, by + 10, hx - 6, by + 20, hx + 2 + s, by + 30)
    ctx.curve_to(hx + 8, by + 20, hx + 19, by + 10, hx + 20, hy + 4)
    ctx.curve_to(hx + 15, by, hx + 8, by + 1, hx + 2, by)
    ctx.curve_to(hx - 4, by + 1, hx - 13, by, hx - 19, hy + 4)
    _gfill(ctx, BEARD, hx - 18, by, hx + 20, by + 30, 1.6)
    for dx in (-8, -2, 4, 10):
        ctx.move_to(hx + dx, by + 6); ctx.line_to(hx + dx * 0.4 + 2, by + 24)
        ctx.set_line_width(0.9); _c(ctx, (0.45, 0.42, 0.4)); ctx.stroke()
    _mouth(ctx, hx + 2, hy + 14 + jaw * 0.25, 1.15, mouth, expr)
    for d in (-1, 1):
        ctx.move_to(hx + 2, hy + 9.5)
        ctx.curve_to(hx + 2 + d * 6, hy + 8.5, hx + 2 + d * 11, hy + 9.5, hx + 2 + d * 14, hy + 13)
        ctx.set_line_width(2.4); _c(ctx, BEARD); ctx.stroke()
    _crown(ctx, hx, hy - 20, 2.2, kit, ph)
    ctx.restore()


# ---------------------------------------------------------------- toàn thân
def _crossbow(ctx, hand, flash, ph):
    x, y = hand
    _seg(ctx, (x - 18, y + 1), (x + 30, y - 1), 4, WOOD)
    ctx.move_to(x + 26, y - 18); ctx.curve_to(x + 33, y - 8, x + 33, y + 8, x + 26, y + 18)
    ctx.set_line_width(5); _c(ctx, OUTLINE); ctx.stroke_preserve(); ctx.set_line_width(3); _c(ctx, BRONZE); ctx.stroke()
    pull = 0 if flash else 10
    ctx.move_to(x + 26, y - 18); ctx.line_to(x + 22 - pull, y); ctx.line_to(x + 26, y + 18)
    ctx.set_line_width(0.8); _c(ctx, (0.92, 0.9, 0.82)); ctx.stroke()
    _poly(ctx, [(x - 2, y + 2), (x + 4, y + 2), (x + 2, y + 9)], BRONZE, lw=1)
    if flash:
        for i in range(3):
            ax = x + 40 + i * 22 + ph * 30
            _seg(ctx, (ax, y - 3 + i * 3), (ax + 18, y - 3 + i * 3), 1.6, WOOD, outline=False)
            _poly(ctx, [(ax + 18, y - 5 + i * 3), (ax + 24, y - 3 + i * 3), (ax + 18, y - 1 + i * 3)], BRONZE, outline=False)
        _circle(ctx, x + 32, y, 5, (1, 0.92, 0.6), outline=False)
    else:
        _seg(ctx, (x + 12 - pull, y - 2), (x + 34, y - 2), 1.5, WOOD, outline=False)


def _full(ctx, kit, anim, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    cloth = mix(hex2rgb(kit.get("mau_ao", "#8D6E63")), KING, 0.45)
    trim = hex2rgb(kit.get("mau_vien", "#FFB300"))
    p = pose(anim, ph, "aim")
    s = math.sin(TAU * ph)
    rot = p["rot"]
    k = abs(rot) / 95.0
    sq = 1.0 - 0.06 * p["bob"]
    _ellipse(ctx, 8 + k * 20, 1, (30 + k * 40) * sq, 5); _c(ctx, (0, 0, 0), 0.3 + 0.05 * k); ctx.fill()
    ctx.save()
    if rot:
        ctx.translate(-10, 0); ctx.rotate(math.radians(rot))
    hip = (0, -52 - p["bob"])
    walking = anim in ("walk", "run")
    lean = p["lean"] + (2 * math.sin(TAU * ph * 2) if walking else 0)
    sh = _pt(hip, 180 + lean, 31)
    sh = (sh[0] + (1.5 * s if walking else 0), sh[1])
    head = _pt(sh, 180 + lean, 15)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    aim = anim == "attack"

    def arm(a, col, target=None):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        if target:
            h = target; e = ((sh[0] + h[0]) / 2 - 2, (sh[1] + h[1]) / 2 + 5)
        _limb(ctx, sh, e, 8, col); _limb(ctx, e, h, 7, col)
        _circle(ctx, h[0], h[1], 3.4, skin, lw=1)
        return h

    def leg(lg, col):
        kk = _pt(hip, lg[0], 26); f = _pt(kk, lg[0] - lg[1], 24)
        _limb(ctx, hip, kk, 9, col); _limb(ctx, kk, f, 8, skin)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.30, 0.20, 0.12), lw=1)

    lag = math.sin(TAU * (ph - 0.15))  # chuyển động trễ của áo choàng
    flap = 4 * lag + (12 if anim == "run" else 5 if anim == "walk" else 0)
    _gpoly(ctx, [(sh[0] - 4, sh[1] - 3), (sh[0] + 5, sh[1]), (hip[0] - 10, hip[1] + 40),
                 (hip[0] - 30 - flap, hip[1] + 36 - flap * 0.3)], shade(trim, 0.62))
    hF0 = _pt(_pt(sh, p["armF"][0], 15), sum(p["armF"]), 15)
    arm(p["armB"], shade(cloth, 0.72), (hF0[0] - 13, hF0[1] + 1) if aim else None)
    leg(p["legB"], shade(cloth, 0.58))
    leg(p["legF"], shade(cloth, 0.78))
    skirt = [(hip[0] - 12, hip[1] - 4), (hip[0] + 12, hip[1] - 4), (hip[0] + 17, hip[1] + 24), (hip[0] - 17, hip[1] + 24)]
    _gpoly(ctx, skirt, shade(cloth, 0.92), lw=1.8)
    _zigzag(ctx, hip[0] - 16, hip[0] + 16, hip[1] + 18, 2.5, trim, 1.2)
    _seg(ctx, (hip[0] - 17, hip[1] + 23), (hip[0] + 17, hip[1] + 23), 2.5, trim, outline=False)
    torso = [(hip[0] - 12 * n[0], hip[1] - 12 * n[1]), (hip[0] + 12 * n[0], hip[1] + 12 * n[1]),
             (sh[0] + 10 * n[0], sh[1] + 10 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])]
    _gpoly(ctx, torso, cloth, rim=True)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    _drum(ctx, mid[0] + 2, mid[1] - 3, 6, mix(cloth, trim, 0.55), shade(cloth, 0.45))
    _seg(ctx, (hip[0] - 12, hip[1] - 3), (hip[0] + 12, hip[1] - 3), 3.5, trim)
    if not aim:
        _seg(ctx, (hip[0] + 6, hip[1] - 3), (hip[0] - 24, hip[1] + 18), 3.5, (0.35, 0.18, 0.08))
        _seg(ctx, (hip[0] + 6, hip[1] - 3), (hip[0] + 12, hip[1] - 7), 2.5, BRONZE)
    hx, hy = head
    R = 13.0
    _ellipse(ctx, sh[0] + 3, sh[1] + 2, 9, 4); _c(ctx, (0, 0, 0), 0.25); ctx.fill()  # bóng đầu trên vai
    _circle(ctx, hx - 8, hy - 10, 5.5, HAIR, outline=False)
    ctx.arc(hx, hy, R, 0, TAU)
    g = cairo.RadialGradient(hx - 4, hy - 5, 1, hx, hy, R + 2)
    g.add_color_stop_rgb(0, *_lit(skin)); g.add_color_stop_rgb(0.6, *skin); g.add_color_stop_rgb(1, *shade(skin, 0.6))
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    _poly(ctx, [(hx - 12.5, hy - 2), (hx - 8, hy - 11), (hx + 8, hy - 11), (hx - 2, hy - 7)], HAIR, outline=False)
    _circle(ctx, hx - 3.5, hy + 1, 2.6, shade(skin, 0.8), lw=0.8)
    bi, bo, eo, curve, extra, bw = EXPR.get(expr, EXPR["neutral"])
    if anim in ("die", "dead"):
        eo = 0.05 if anim == "dead" else 0.5
    _eye(ctx, hx + 5.5, hy - 1.5, 0.6, eo, 0.8, expr == "smile")
    _brow(ctx, hx + 5.5, hy - 6, 0.65, bi, bo, True, bw)
    _poly(ctx, [(hx + 11, hy - 1.5), (hx + 15.5, hy + 4), (hx + 11, hy + 4.5)], skin, lw=1)
    sw = 1.5 * lag + (2 if anim == "run" else 0)
    ctx.move_to(hx - 2, hy + 7)
    ctx.curve_to(hx - 1 - sw, hy + 16, hx + 2 - sw, hy + 21, hx + 4 - sw * 1.5, hy + 25)
    ctx.curve_to(hx + 8, hy + 19, hx + 12, hy + 15, hx + 12.5, hy + 9)
    ctx.curve_to(hx + 9, hy + 11, hx + 3, hy + 11, hx - 2, hy + 7)
    _gfill(ctx, BEARD, hx - 2, hy + 7, hx + 12, hy + 25, 1.2)
    _mouth(ctx, hx + 8.5, hy + 7, 0.52, mouth, expr)
    _seg(ctx, (hx + 7, hy + 5), (hx + 12.5, hy + 6.4), 1.5, BEARD, outline=False)
    _crown(ctx, hx, hy - 1, 1.05, kit, ph, 0.72)
    hF = arm(p["armF"], cloth)
    if aim:
        _crossbow(ctx, hF, p["flash"], ph)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 đơn vị = 1,8 m.
       view="bust": nửa người, gốc giữa ngực, đầu cao ~60 đơn vị."""
    kit = kit or {}
    ph = ph % 1.0
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, anim, ph, expr, mouth)
    else:
        ctx.scale(META["height"], META["height"])
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
