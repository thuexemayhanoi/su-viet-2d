# -*- coding: utf-8 -*-
"""NV086 - Tống Thần Tông (trẻ, long bào vàng, mũ cánh chuồn).
Cắt giấy 2D bằng cairo. Nguồn sáng cố định ở trên-trái. Không đọc file, không mạng, không random toàn cục."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV086", "ten": "Tống Thần Tông", "height": 1.0}

ROBE_HEX = "#F4D03F"
TAU = math.tau
DARK = (0.22, 0.07, 0.06)
TEETH = (0.96, 0.94, 0.88)
LIP = (0.72, 0.22, 0.20)
BROW = (0.10, 0.06, 0.04)
SHADOW_A = 0.30
LIGHT_RIM = (1.0, 0.97, 0.80)

EXPR = {
    "neutral":    dict(bin=0.00, bout=0.00, eye=1.00, lid=0.00, corner=0.00, shout=1.0, wrinkle=0.0),
    "angry":      dict(bin=0.55, bout=-0.45, eye=0.70, lid=0.40, corner=-0.80, shout=1.0, wrinkle=1.0),
    "determined": dict(bin=0.30, bout=-0.15, eye=0.90, lid=0.15, corner=-0.20, shout=1.0, wrinkle=0.5),
    "sad":        dict(bin=-0.50, bout=0.40, eye=0.85, lid=0.30, corner=-0.85, shout=0.8, wrinkle=0.2),
    "shout":      dict(bin=-0.20, bout=-0.40, eye=1.35, lid=-0.10, corner=-0.30, shout=1.5, wrinkle=0.6),
    "smile":      dict(bin=-0.10, bout=-0.08, eye=0.45, lid=0.20, corner=0.90, shout=1.0, wrinkle=0.0),
    "fear":       dict(bin=-0.60, bout=-0.45, eye=1.60, lid=-0.20, corner=-0.35, shout=1.2, wrinkle=0.3),
}

# Khẩu hình tiếng Việt: (rộng, cao, tròn môi)
VISEME = {
    "X": (0.30, 0.00, 0),
    "A": (0.44, 0.50, 0),
    "E": (0.42, 0.28, 0),
    "I": (0.50, 0.07, 0),
    "O": (0.26, 0.34, 1),
    "U": (0.16, 0.18, 1),
    "F": (0.34, 0.12, 0),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _kit(k):
    cap = hex2rgb(k.get("mau_ao", "#4E342E"))
    trim = hex2rgb(k.get("mau_vien", "#FFC107"))
    skin = hex2rgb(k.get("mau_da", "#D9B38C"))
    return cap, trim, skin


def _shadow(ctx, pts, a=SHADOW_A):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgba(0.20, 0.10, 0.0, a)
    ctx.fill()


def _rim(ctx, p, q, w, a=0.7):
    ctx.set_line_cap(1)
    ctx.set_line_width(w)
    _c(ctx, LIGHT_RIM, a)
    ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()


def _ell(ctx, x, y, w, h):
    ctx.save(); ctx.translate(x, y); ctx.scale(max(w, 0.01) / 2, max(h, 0.01) / 2)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()


# ---------------------------------------------------------------- khẩu hình
def _mouth(ctx, mx, my, r, mouth, ex):
    w, h, rnd = VISEME.get(mouth, VISEME["X"])
    w *= r
    h = min(h * ex["shout"], 0.62) * r
    cor = ex["corner"] * r * 0.30
    lw = max(1.2, 0.09 * r)
    if mouth == "X" or h < 0.02 * r:
        ctx.move_to(mx - w / 2, my - cor)
        ctx.curve_to(mx - w * 0.2, my + cor * 0.5 + 0.02 * r, mx + w * 0.2, my + cor * 0.5 + 0.02 * r,
                     mx + w / 2, my - cor)
        ctx.set_line_cap(1); ctx.set_line_width(lw * 1.1); _c(ctx, DARK); ctx.stroke()
        return
    if mouth == "F":
        ctx.rectangle(mx - w * 0.4, my - 0.03 * r, w * 0.8, 0.07 * r)
        _c(ctx, TEETH); ctx.fill()
        ctx.arc(mx, my + 0.02 * r, w * 0.5, 0.2, math.pi - 0.2)
        ctx.set_line_width(lw); _c(ctx, LIP); ctx.stroke()
        return
    if mouth == "I":
        ctx.move_to(mx - w / 2, my - cor * 0.6 - 0.02 * r)
        ctx.curve_to(mx - w * 0.1, my + 0.04 * r, mx + w * 0.1, my + 0.04 * r, mx + w / 2, my - cor * 0.6 - 0.02 * r)
        ctx.set_line_cap(1); ctx.set_line_width(lw * 1.2); _c(ctx, DARK); ctx.stroke()
        ctx.rectangle(mx - w * 0.3, my - 0.01 * r, w * 0.6, 0.04 * r)
        _c(ctx, TEETH, 0.9); ctx.fill()
        return
    _ell(ctx, mx, my, w, h)
    _c(ctx, LIP); ctx.fill_preserve()
    ctx.set_line_width(max(1.0, 0.07 * r)); _c(ctx, OUTLINE); ctx.stroke()
    _ell(ctx, mx, my + h * 0.06, w * 0.78, h * 0.74)
    _c(ctx, DARK); ctx.fill()
    if h > 0.22 * r and mouth in ("A", "E"):
        ctx.rectangle(mx - w * 0.30, my - h * 0.42, w * 0.60, h * 0.18)
        _c(ctx, TEETH, 0.95); ctx.fill()
    if h > 0.3 * r:   # lưỡi
        _ell(ctx, mx, my + h * 0.25, w * 0.5, h * 0.3)
        _c(ctx, (0.85, 0.40, 0.38)); ctx.fill()


# ---------------------------------------------------------------- khuôn mặt + mũ
def _face(ctx, hx, hy, r, skin, cap, trim, ex, mouth, ol):
    _circle(ctx, hx, hy, r, skin, lw=ol)
    # tai: sau má (vòng tai cũ giữa mặt cỡ con mắt trông như kính một mắt, 21/12)
    _circle(ctx, hx - 0.62 * r, hy + 0.06 * r, 0.20 * r, shade(skin, 0.84), lw=ol * 0.7)
    _circle(ctx, hx - 0.61 * r, hy + 0.05 * r, 0.09 * r, shade(skin, 0.7), outline=False)
    _shadow(ctx, [(hx + 0.55 * r, hy - 0.45 * r), (hx + 1.0 * r, hy), (hx + 0.9 * r, hy + 0.9 * r),
                  (hx + 0.2 * r, hy + 0.9 * r)], 0.22)
    _rim(ctx, (hx - 0.80 * r, hy - 0.40 * r), (hx - 0.55 * r, hy - 0.70 * r), max(0.8, 0.06 * r), 0.7)
    # má hồng nhẹ
    _ell(ctx, hx + 0.30 * r, hy + 0.34 * r, 0.30 * r, 0.16 * r)
    ctx.set_source_rgba(0.85, 0.40, 0.32, 0.25); ctx.fill()
    # mắt hạnh nhân, không viền tròn
    ex_x, ey, eo = hx + 0.34 * r, hy - 0.08 * r, ex["eye"]
    ew = 0.22 * r
    up = 0.15 * r * eo
    dn = 0.09 * r * min(eo, 1.3)
    ctx.move_to(ex_x - ew, ey)
    ctx.curve_to(ex_x - ew * 0.4, ey - up * 1.3, ex_x + ew * 0.5, ey - up * 1.3, ex_x + ew, ey - 0.01 * r)
    ctx.curve_to(ex_x + ew * 0.5, ey + dn * 1.3, ex_x - ew * 0.4, ey + dn * 1.3, ex_x - ew, ey)
    ctx.close_path()
    _c(ctx, (0.98, 0.96, 0.92)); ctx.fill_preserve()
    ctx.set_line_width(max(0.8, ol * 0.45)); _c(ctx, OUTLINE); ctx.stroke()
    ir = max(0.09 * r * min(eo, 1.2), 0.9)
    ctx.save()
    ctx.move_to(ex_x - ew, ey)
    ctx.curve_to(ex_x - ew * 0.4, ey - up * 1.3, ex_x + ew * 0.5, ey - up * 1.3, ex_x + ew, ey - 0.01 * r)
    ctx.curve_to(ex_x + ew * 0.5, ey + dn * 1.3, ex_x - ew * 0.4, ey + dn * 1.3, ex_x - ew, ey)
    ctx.clip()
    _circle(ctx, ex_x + 0.06 * r, ey, ir * 1.25, (0.30, 0.17, 0.09), outline=False)
    _circle(ctx, ex_x + 0.07 * r, ey, ir * 0.7, (0.04, 0.03, 0.02), outline=False)
    ctx.restore()
    _circle(ctx, ex_x + 0.10 * r, ey - 0.03 * r, 0.03 * r, (1, 1, 1), outline=False)
    # mí trên mảnh (sụp theo lid)
    lidy = ex["lid"] * 0.10 * r
    _seg(ctx, (ex_x - ew, ey - 0.01 * r), (ex_x + ew, ey - 0.02 * r), max(1.0, 0.05 * r), OUTLINE, outline=False)
    if ex["lid"] > 0.05:
        ctx.move_to(ex_x - ew, ey - 0.01 * r)
        ctx.curve_to(ex_x - ew * 0.4, ey - up * 1.3, ex_x + ew * 0.5, ey - up * 1.3, ex_x + ew, ey - 0.02 * r)
        ctx.line_to(ex_x + ew, ey - 0.02 * r + lidy)
        ctx.curve_to(ex_x + ew * 0.4, ey - 0.02 * r + lidy, ex_x - ew * 0.4, ey - 0.02 * r + lidy, ex_x - ew, ey - 0.01 * r)
        ctx.close_path(); _c(ctx, shade(skin, 0.8)); ctx.fill()
    # lông mày tách khỏi mắt
    by = hy - 0.50 * r
    p1 = (hx + 0.10 * r, by + ex["bin"] * 0.5 * r)
    p2 = (hx + 0.70 * r, by + 0.02 * r + ex["bout"] * 0.5 * r)
    _seg(ctx, p1, p2, max(2.2, 0.14 * r), BROW, outline=False)
    _seg(ctx, p1, mix(p1, p2, 0.5), max(2.6, 0.18 * r), BROW, outline=False)
    if ex["wrinkle"] > 0:
        for dy in (-0.78, -0.68):
            _seg(ctx, (hx + 0.10 * r, hy + dy * r), (hx + 0.58 * r, hy + dy * r + 0.02 * r),
                 max(0.6, 0.05 * r) * ex["wrinkle"], shade(skin, 0.62), outline=False)
    # mũi
    _seg(ctx, (hx + 0.60 * r, hy - 0.06 * r), (hx + 0.80 * r, hy + 0.20 * r), max(0.8, 0.04 * r), shade(skin, 0.85), outline=False)
    _poly(ctx, [(hx + 0.76 * r, hy + 0.04 * r), (hx + 0.96 * r, hy + 0.20 * r),
                (hx + 0.74 * r, hy + 0.27 * r)], shade(skin, 0.95), lw=ol * 0.5)
    if ex["wrinkle"] > 0.4:
        _seg(ctx, (hx + 0.60 * r, hy + 0.22 * r), (hx + 0.68 * r, hy + 0.40 * r), max(0.6, 0.04 * r) * ex["wrinkle"],
             shade(skin, 0.6), outline=False)
    _mouth(ctx, hx + 0.42 * r, hy + 0.55 * r, r, mouth, ex)
    # mũ cánh chuồn
    wing = mix(cap, (0.20, 0.18, 0.18), 0.18)
    _poly(ctx, [(hx - 0.80 * r, hy - 1.00 * r), (hx - 2.10 * r, hy - 1.24 * r),
                (hx - 2.20 * r, hy - 1.06 * r), (hx - 1.70 * r, hy - 0.86 * r),
                (hx - 0.90 * r, hy - 0.72 * r)], wing, lw=ol * 0.6)
    _seg(ctx, (hx - 0.80 * r, hy - 1.00 * r), (hx - 2.00 * r, hy - 1.20 * r), max(1.2, 0.09 * r), trim, outline=False)
    _poly(ctx, [(hx + 0.40 * r, hy - 1.06 * r), (hx + 1.40 * r, hy - 1.30 * r),
                (hx + 1.50 * r, hy - 1.12 * r), (hx + 1.00 * r, hy - 0.90 * r)], shade(wing, 0.85), lw=ol * 0.6)
    _seg(ctx, (hx + 0.44 * r, hy - 1.04 * r), (hx + 1.40 * r, hy - 1.27 * r), max(1.0, 0.07 * r), trim, outline=False)
    _poly(ctx, [(hx - 1.00 * r, hy - 0.50 * r), (hx - 0.90 * r, hy - 0.98 * r),
                (hx - 0.35 * r, hy - 1.24 * r), (hx + 0.35 * r, hy - 1.24 * r),
                (hx + 0.88 * r, hy - 0.98 * r), (hx + 1.02 * r, hy - 0.55 * r)], cap, lw=ol * 0.7)
    _seg(ctx, (hx - 1.00 * r, hy - 0.52 * r), (hx + 1.02 * r, hy - 0.57 * r), max(1.2, 0.09 * r), trim, outline=False)
    _circle(ctx, hx - 0.05 * r, hy - 1.18 * r, 0.11 * r, trim, outline=False)
    _rim(ctx, (hx - 0.6 * r, hy - 1.14 * r), (hx + 0.2 * r, hy - 1.20 * r), max(0.9, 0.06 * r), 0.8)


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, k, ex, mouth):
    robe = hex2rgb(ROBE_HEX)
    cap, trim, skin = _kit(k)
    r, hx, hy = 28.0, 0.0, -62.0
    ol = 1.6 * r / 9.5
    _poly(ctx, [(-60, -26), (-84, 24), (-74, 60), (-40, 60), (-42, -4)], shade(robe, 0.97), lw=ol)
    _poly(ctx, [(60, -26), (84, 24), (74, 60), (40, 60), (42, -4)], shade(robe, 0.88), lw=ol)
    _shadow(ctx, [(44, -2), (80, 24), (72, 58), (44, 58)], 0.34)
    _seg(ctx, (-74, 54), (-40, 54), ol * 1.2, trim, outline=False)
    _seg(ctx, (40, 54), (74, 54), ol * 1.2, trim, outline=False)
    _poly(ctx, [(-12, -44), (12, -44), (12, -28), (-12, -28)], shade(skin, 0.88), lw=ol * 0.5)
    _shadow(ctx, [(-12, -44), (12, -44), (12, -28), (-12, -28)], 0.25)
    _poly(ctx, [(-70, 60), (-58, -24), (-26, -32), (0, -28), (26, -32), (58, -24), (70, 60)], robe, lw=ol)
    _shadow(ctx, [(6, -28), (26, -32), (58, -24), (70, 60), (6, 60)], 0.34)
    _rim(ctx, (-56, -20), (-30, -28), 2.2, 0.8)
    _poly(ctx, [(-18, -33), (0, -4), (18, -33)], cap, lw=ol * 0.6)
    _seg(ctx, (-66, 16), (66, 16), ol * 2.2, cap, outline=False)
    _circle(ctx, 0, 36, 11, trim, lw=ol * 0.6)
    _circle(ctx, 0, 36, 4, (0.18, 0.10, 0.02), outline=False)
    _face(ctx, hx, hy, r, skin, cap, trim, ex, mouth, ol)


# ---------------------------------------------------------------- toàn thân
def _sleeve(ctx, sh, a, col, skin, trim, ol):
    e = _pt(sh, a[0], 16)
    h = _pt(e, a[0] + a[1], 14)
    _seg(ctx, sh, e, 13, col)
    _circle(ctx, e[0], e[1], 6.5, col, lw=ol * 0.6)
    _seg(ctx, e, h, 10, col)
    cuff = _pt(h, a[0] + a[1], -3)
    _seg(ctx, (cuff[0] - 4, cuff[1]), (cuff[0] + 4, cuff[1]), 3, trim, outline=False)
    hd = _pt(h, a[0] + a[1], 7)
    _circle(ctx, hd[0], hd[1], 4.6, skin, lw=1.2)
    return h


def _full(ctx, k, anim, ph, ex, mouth):
    robe = hex2rgb(ROBE_HEX)
    cap, trim, skin = _kit(k)
    ctx.scale(META["height"], META["height"])
    p = pose(anim, ph, "wave" if anim == "attack" else "idle")
    lean = max(-10.0, min(10.0, p["lean"]))
    bob = p["bob"]
    lying = anim in ("die", "dead")
    ctx.save()
    if lying:
        ctx.translate(-30, 1)
    ctx.scale(1.0 if not lying else 1.5, 0.12)
    ctx.arc(0, 0, 40, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.22); ctx.fill()
    if p["rot"]:
        t = min(1.0, abs(p["rot"]) / 95.0)
        ctx.translate(-10 * t, -22 * t)   # nâng pivot để thân nằm trên mặt đất
        ctx.rotate(math.radians(p["rot"]))
    hip = (0.0, -52 - bob)
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 14)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    sw = 4 * math.sin(TAU * ph) if anim in ("walk", "run") else 0.0
    ol = 2.0
    _sleeve(ctx, sh, p["armB"], shade(robe, 0.78), shade(skin, 0.9), trim, ol)
    hw, hemw = 13.0, 24.0
    _poly(ctx, [(hip[0] - hw, hip[1] - 2), (hip[0] + hw, hip[1] - 2),
                (hip[0] + hemw + sw * 0.5, -2), (hip[0] - hemw + sw * 0.5, -2)], robe, lw=ol)
    _poly(ctx, [(sh[0] - 9 * n[0] - 2, sh[1]), (sh[0] + 9 * n[0] + 2, sh[1]),
                (hip[0] + hw * n[0], hip[1] + hw * n[1]), (hip[0] - hw * n[0], hip[1] - hw * n[1])], robe, lw=ol)
    _shadow(ctx, [(sh[0] + 4, sh[1] - 4), (sh[0] + 10, sh[1] + 2), (hip[0] + hemw + sw * 0.5, -2),
                  (hip[0] + 4, -2), (hip[0] + 4, hip[1])], 0.34)
    _rim(ctx, (sh[0] - 8, sh[1] + 2), (hip[0] - 10, hip[1] - 4), 1.8, 0.8)
    _poly(ctx, [(sh[0] - 3, sh[1] - 4), (sh[0] + 8, sh[1] - 4), (hip[0] + 6, hip[1] - 8)], cap, lw=1.2)
    _seg(ctx, (hip[0] - hw, hip[1] - 2), (hip[0] + hw, hip[1] - 2), 4, cap, outline=False)
    _seg(ctx, (hip[0] - hemw + sw * 0.5, -4), (hip[0] + hemw + sw * 0.5, -4), 4, trim, outline=False)
    for i in range(3):
        _circle(ctx, hip[0] - 14 + i * 14 + sw * 0.4, -18 - bob * 0.2, 2.2, trim, outline=False)
    for lg in (p["legB"], p["legF"]):
        kn = _pt(hip, lg[0], 25)
        f = _pt(kn, lg[0] - lg[1], 24)
        fy = min(f[1], 2) + 0.0
        fx = f[0] + sw * 0.0
        _poly(ctx, [(fx - 3, fy - 3), (fx + 10, fy - 2), (fx + 10, fy + 3), (fx - 3, fy + 3)], (0.12, 0.08, 0.06), lw=1)
    _sleeve(ctx, sh, p["armF"], robe, skin, trim, ol)
    _face(ctx, head[0], head[1], 13.0, skin, cap, trim, ex, mouth, ol * 0.6)


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân; view="bust": cận cảnh nửa người.
    anim: idle | walk | run | attack | die | dead. expr: neutral | angry | determined | sad | shout | smile | fear.
    mouth: X | A | E | I | O | U | F."""
    k = kit or {}
    ex = EXPR.get(expr, EXPR["neutral"])
    if mouth not in VISEME:
        mouth = "X"
    ctx.save()
    if view == "bust":
        _bust(ctx, k, ex, mouth)
    else:
        _full(ctx, k, anim, ph % 1.0, ex, mouth)
    ctx.restore()
