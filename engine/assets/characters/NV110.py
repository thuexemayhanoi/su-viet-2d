# -*- coding: utf-8 -*-
"""NV110 - Sứ giả Mông Cổ (1257–1258), vẽ kiểu cắt giấy 2D bằng cairo.

Áo dài #34495E, vạt chéo viền vàng, cổ và gấu lông, mũ lông nâu, hai tay bị trói. Sáng từ trên trái.
"""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV110", "ten": "Sứ giả Mông Cổ", "height": 1.0}

TAU = math.tau
ROBE = hex2rgb("#34495E")
FUR = (0.90, 0.86, 0.76)
FUR_DK = (0.52, 0.40, 0.28)
HAIR = (0.08, 0.06, 0.05)
BOOT = (0.20, 0.13, 0.08)
ROPE = (0.72, 0.58, 0.34)
ROPE_DK = (0.42, 0.30, 0.16)
LIP = (0.66, 0.42, 0.36)
MOUTH_IN = (0.14, 0.06, 0.05)
TEETH = (0.98, 0.96, 0.90)
SCLERA = (0.99, 0.98, 0.94)
BRASS = (0.80, 0.58, 0.20)
LIGHT = (1.0, 0.97, 0.88)

EXPR = {
    "neutral":    dict(bi=-0.20, bo=-0.30, eye=0.45, curve=0.0, mo=0.0),
    "angry":      dict(bi=0.60, bo=-0.35, eye=0.32, curve=-0.7, mo=0.0),
    "determined": dict(bi=0.30, bo=0.0, eye=0.34, curve=-0.2, mo=0.0),
    "sad":        dict(bi=-0.80, bo=0.10, eye=0.50, curve=-0.8, mo=0.0),
    "shout":      dict(bi=-0.40, bo=-0.50, eye=0.85, curve=0.0, mo=0.9),
    "smile":      dict(bi=-0.12, bo=-0.22, eye=0.24, curve=0.9, mo=0.0),
    "fear":       dict(bi=-0.70, bo=-0.30, eye=0.95, curve=-0.3, mo=0.5),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _grad_fill(ctx, pts, rgb, lw=2.0):
    xs = [p[0] for p in pts]
    g = cairo.LinearGradient(min(xs), 0, max(xs), 0)
    g.add_color_stop_rgb(0.0, *mix(rgb, LIGHT, 0.18))
    g.add_color_stop_rgb(0.55, *rgb)
    g.add_color_stop_rgb(1.0, *shade(rgb, 0.62))
    _path(ctx, pts)
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_line_width(lw)
    _c(ctx, OUTLINE)
    ctx.stroke()


def _ell(ctx, x, y, rx, ry, rgb, outline=False, lw=1.2, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 1e-3), max(ry, 1e-3))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _shadow(ctx, w, alpha=0.32):
    _ell(ctx, 6, 0, w, 0.10 * w, (0, 0, 0), a=alpha)


# ---------------------------------------------------------------- mặt
def _mouth(ctx, mx, my, R, mouth, curve, mo):
    """Khẩu hình: X ngậm, A há, E ngang, I dẹt, O tròn, U chu, F răng-môi. Giữ trong cằm."""
    w = 0.28 * R
    k = min(mo, 1.0)
    if mouth == "X":
        ctx.set_line_cap(1)
        ctx.set_line_width(max(1.4, 0.13 * R))
        _c(ctx, mix(LIP, HAIR, 0.30))
        ctx.move_to(mx - w, my + curve * 0.04 * R)
        ctx.curve_to(mx - w * 0.3, my + curve * 0.10 * R, mx + w * 0.3, my + curve * 0.10 * R, mx + w, my - curve * 0.08 * R)
        ctx.stroke()
    elif mouth == "A":
        ry = 0.20 * R + k * 0.08 * R
        _ell(ctx, mx, my + 0.04 * R, 0.22 * R, ry, LIP, True, 1.0)
        _ell(ctx, mx, my + 0.06 * R, 0.17 * R, ry * 0.78, MOUTH_IN)
        _seg(ctx, (mx - 0.12 * R, my + 0.04 * R - ry * 0.7), (mx + 0.12 * R, my + 0.04 * R - ry * 0.7), 0.06 * R, TEETH, outline=False)
    elif mouth == "E":
        _ell(ctx, mx, my, 0.28 * R, 0.12 * R, LIP, True, 1.0)
        _ell(ctx, mx, my + 0.01 * R, 0.22 * R, 0.07 * R, MOUTH_IN)
        _seg(ctx, (mx - 0.16 * R, my - 0.03 * R), (mx + 0.16 * R, my - 0.03 * R), 0.05 * R, TEETH, outline=False)
    elif mouth == "I":
        ctx.set_line_cap(1)
        ctx.set_line_width(max(1.4, 0.11 * R))
        _c(ctx, MOUTH_IN)
        ctx.move_to(mx - 0.32 * R, my)
        ctx.curve_to(mx - 0.1 * R, my + 0.05 * R, mx + 0.1 * R, my + 0.05 * R, mx + 0.32 * R, my - curve * 0.08 * R)
        ctx.stroke()
    elif mouth == "O":
        _ell(ctx, mx, my + 0.03 * R, 0.15 * R, 0.19 * R, LIP, True, 1.0)
        _ell(ctx, mx, my + 0.04 * R, 0.09 * R, 0.13 * R, MOUTH_IN)
    elif mouth == "U":
        _ell(ctx, mx + 0.05 * R, my, 0.12 * R, 0.11 * R, LIP, True, 1.0)
        _ell(ctx, mx + 0.06 * R, my + 0.01 * R, 0.06 * R, 0.05 * R, MOUTH_IN)
    elif mouth == "F":
        _poly(ctx, [(mx - 0.2 * R, my - 0.07 * R), (mx + 0.2 * R, my - 0.07 * R),
                    (mx + 0.2 * R, my + 0.03 * R), (mx - 0.2 * R, my + 0.03 * R)], TEETH, lw=1.0)
        _seg(ctx, (mx - 0.22 * R, my + 0.08 * R), (mx + 0.22 * R, my + 0.08 * R), max(1.4, 0.11 * R),
             mix(LIP, HAIR, 0.25), outline=False)


def _eye(ctx, ex, ey, R, o, curve, dx=0.04):
    w = 0.20 * R
    _poly(ctx, [(ex - w, ey), (ex, ey - 0.22 * R * o - 0.03 * R), (ex + w, ey + 0.01 * R),
                (ex, ey + 0.16 * R * o + 0.02 * R)], SCLERA, lw=max(0.8, 0.04 * R))
    _circle(ctx, ex + dx * R, ey + 0.01 * R, 0.07 * R, HAIR, outline=False)
    _seg(ctx, (ex - w, ey - 0.02 * R), (ex + w, ey - 0.04 * R - curve * 0.02 * R), max(1.2, 0.07 * R), HAIR, outline=False)


def _brow(ctx, ex, R, cy, E, scale=1.0):
    """Mỗi mắt một lông mày; đầu trong (bên phải, phía mũi) theo bi, đầu ngoài theo bo."""
    by = cy - 0.36 * R
    _seg(ctx, (ex + 0.24 * R * scale, by + E["bi"] * 0.30 * R), (ex - 0.22 * R * scale, by + E["bo"] * 0.30 * R),
         max(1.6, 0.11 * R), HAIR, outline=False)


def _nose(ctx, cx, cy, R, skin):
    tip = (cx + 1.0 * R, cy + 0.22 * R)
    _poly(ctx, [(cx + 0.82 * R, cy - 0.02 * R), (cx + 0.86 * R, cy + 0.06 * R), tip,
                (cx + 0.80 * R, cy + 0.26 * R)], shade(skin, 0.92), lw=max(0.8, 0.04 * R))


def _face(ctx, cx, cy, R, expr, mouth, skin):
    E = EXPR.get(expr, EXPR["neutral"])
    _nose(ctx, cx, cy, R, skin)
    e1, e2 = cx + 0.52 * R, cx + 0.06 * R
    _eye(ctx, e1, cy - 0.02 * R, R, E["eye"], E["curve"])
    _eye(ctx, e2, cy - 0.01 * R, R * 0.88, E["eye"] * 0.95, E["curve"], 0.03)
    _brow(ctx, e1, R, cy, E)
    _brow(ctx, e2, R, cy, E, 0.88)
    mx, my = cx + 0.50 * R, cy + 0.56 * R
    _seg(ctx, (mx - 0.30 * R, my - 0.24 * R), (mx + 0.30 * R, my - 0.23 * R), 0.07 * R, HAIR, outline=False)
    _poly(ctx, [(mx - 0.05 * R, my + 0.26 * R), (mx + 0.20 * R, my + 0.25 * R),
                (mx + 0.15 * R, my + 0.50 * R), (mx, my + 0.48 * R)], HAIR, outline=False)
    _mouth(ctx, mx, my, R, mouth, E["curve"], E["mo"])


def _head(ctx, hx, hy, R, kit, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    _seg(ctx, (hx - 0.6 * R, hy - 0.2 * R), (hx - 1.3 * R, hy + 1.2 * R), 0.32 * R, HAIR)
    _circle(ctx, hx, hy, R, skin, lw=max(1.2, R * 0.14))
    ctx.save()
    ctx.arc(hx, hy, R, 0, TAU); ctx.clip()
    _ell(ctx, hx + 1.05 * R, hy + 0.1 * R, 0.5 * R, 1.1 * R, shade(skin, 0.80))
    _ell(ctx, hx - 0.35 * R, hy - 0.40 * R, 0.45 * R, 0.28 * R, LIGHT, a=0.22)
    ctx.restore()
    _seg(ctx, (hx - 0.9 * R, hy - 0.62 * R), (hx - 1.0 * R, hy - 0.3 * R), 0.2 * R, HAIR, outline=False)
    lw = max(1.2, R * 0.10)
    _poly(ctx, [(hx - 0.98 * R, hy - 0.72 * R), (hx + 0.98 * R, hy - 0.72 * R),
                (hx + 0.35 * R, hy - 1.7 * R), (hx - 0.7 * R, hy - 1.6 * R)], FUR_DK, lw=lw)
    for i in range(4):
        x = hx - 0.6 * R + i * 0.40 * R
        _seg(ctx, (x, hy - 1.2 * R), (x + 0.08 * R, hy - 1.5 * R), max(1.0, 0.06 * R), shade(FUR_DK, 0.7), outline=False)
    _poly(ctx, [(hx - 1.12 * R, hy - 1.04 * R), (hx + 1.12 * R, hy - 1.04 * R),
                (hx + 1.08 * R, hy - 0.72 * R), (hx - 1.14 * R, hy - 0.72 * R)], FUR, lw=lw)
    _seg(ctx, (hx - 1.08 * R, hy - 0.88 * R), (hx + 1.06 * R, hy - 0.88 * R), 0.05 * R, trim, outline=False)
    _face(ctx, hx, hy, R, expr, mouth, skin)


def _fur_edge(ctx, x0, x1, y, r, n):
    _seg(ctx, (x0, y), (x1, y), 2 * r, FUR, outline=False)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        _circle(ctx, x, y + 0.5 * r, r * 0.9, FUR, lw=0.8)


def _sleeve(ctx, shoulder, wrist, w0, w1, col):
    dx, dy = wrist[0] - shoulder[0], wrist[1] - shoulder[1]
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    pts = [(shoulder[0] + nx * w0, shoulder[1] + ny * w0), (wrist[0] + nx * w1, wrist[1] + ny * w1),
           (wrist[0] - nx * w1, wrist[1] - ny * w1), (shoulder[0] - nx * w0, shoulder[1] - ny * w0)]
    _grad_fill(ctx, pts, col, lw=1.6)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    base = "idle" if anim == "attack" else anim
    p = pose(base, ph)
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    if anim == "attack":
        p["armF"] = (52 + 8 * math.sin(TAU * ph), 12)
        p["armB"] = (30, 35)
        p["lean"] = 8 + 3 * math.sin(TAU * ph)
    pants = shade(ROBE, 0.55)
    _shadow(ctx, 44 if not p["rot"] else 72)
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)

    def leg(lg, col):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col)
        _seg(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)], BOOT, lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 11, col)
        _seg(ctx, e, h, 9, col)
        _circle(ctx, h[0], h[1], 3.6, skin, lw=1)
        return h

    leg(p["legB"], shade(pants, 0.85))
    hB = arm(p["armB"], shade(ROBE, 0.72))
    robe = [(sh[0] - 11, sh[1]), (sh[0] + 11, sh[1]), (hip[0] + 16, hip[1] + 24), (hip[0] - 16, hip[1] + 24)]
    _grad_fill(ctx, robe, ROBE, lw=2)
    _fur_edge(ctx, sh[0] - 9, sh[0] + 9, sh[1] + 1, 2.4, 5)
    _poly(ctx, [(sh[0] + 2, sh[1] + 1), (sh[0] + 10, sh[1] + 1), (hip[0] - 12, hip[1] + 22), (hip[0] - 4, hip[1] + 14)],
          trim, lw=1.0)
    _circle(ctx, sh[0] + 4, sh[1] + 12, 1.6, BRASS, lw=0.6)
    _seg(ctx, (hip[0] - 14, hip[1] + 4), (hip[0] + 14, hip[1] + 4), 3, shade(trim, 0.8), outline=False)
    _fur_edge(ctx, hip[0] - 16, hip[0] + 16, hip[1] + 24, 2.2, 6)
    leg(p["legF"], pants)
    hF = arm(p["armF"], ROBE)
    if anim not in ("die", "dead"):
        mid = ((hF[0] + hB[0]) / 2, (hF[1] + hB[1]) / 2 + 4)
        ctx.move_to(*hF); ctx.curve_to(mid[0] - 4, mid[1] + 4, mid[0] + 4, mid[1] + 4, *hB)
        ctx.set_line_cap(1); ctx.set_line_width(4.6); _c(ctx, OUTLINE); ctx.stroke_preserve()
        ctx.set_line_width(2.8); _c(ctx, ROPE_DK); ctx.stroke_preserve()
        ctx.set_line_width(1.8); _c(ctx, ROPE); ctx.stroke()
        _circle(ctx, mid[0], mid[1], 2.6, ROPE, lw=0.9)
    _head(ctx, head[0], head[1], 9.5, kit, expr, mouth)


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, ph, expr, mouth):
    """Gọn trong hộp x∈[-66,66], y∈[-98,62]. Đầu R=24 ở (0,-56)."""
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    br = 1.0 * math.sin(TAU * ph)
    robe = [(-16, -28 + br), (16, -28 + br), (54, -14 + br), (64, 60), (-64, 60), (-54, -14 + br)]
    _grad_fill(ctx, robe, ROBE, lw=2.2)
    _poly(ctx, [(-10, -38 + br), (10, -38 + br), (14, -22), (-14, -22)], skin, lw=1.4)
    _fur_edge(ctx, -22, 22, -28 + br, 3.4, 6)
    _poly(ctx, [(7, -26 + br), (15, -26 + br), (-20, 58), (-34, 58)], trim, lw=1.3)
    for i in range(3):
        _circle(ctx, 4 - i * 6, -10 + i * 22 + br * 0.5, 1.8, BRASS, lw=0.6)
    _seg(ctx, (-64, 30), (64, 30), 5, shade(trim, 0.8))
    _seg(ctx, (-64, 55), (64, 55), 8, FUR)
    for i in range(7):
        _circle(ctx, -57 + i * 19, 57, 3.6, FUR, lw=1.0)
    for sx in (-1, 1):
        _sleeve(ctx, (sx * 36, -18 + br), (sx * 8, 26), 9, 7, ROBE)
        _circle(ctx, sx * 8, 29, 5, skin, lw=1.1)
    for i in range(2):
        y = 26 + i * 5
        _seg(ctx, (-9, y), (9, y - 2), 3.0, ROPE_DK, outline=False)
        _seg(ctx, (-9, y - 0.7), (9, y - 2.7), 1.7, ROPE, outline=False)
    _circle(ctx, 0, 28, 3.0, ROPE, lw=0.9)
    _head(ctx, 0, -56 + br, 24, kit, expr, mouth)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc tại chân; view="bust": nửa người gọn trong hộp ~132x160, gốc giữa ngực.
    expr: neutral|angry|determined|sad|shout|smile|fear; mouth: X|A|E|I|O|U|F."""
    ctx.save()
    if view == "bust":
        _bust(ctx, kit or {}, ph % 1.0, expr, mouth)
    else:
        _full(ctx, kit or {}, anim, ph % 1.0, expr, mouth)
    ctx.restore()
