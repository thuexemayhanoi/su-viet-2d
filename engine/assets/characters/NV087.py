# -*- coding: utf-8 -*-
"""NV087 – Trần Thái Tông (1257–1258): hoàng đế trẻ, cương nghị, long bào đỏ khoác ngoài giáp, cầm kiếm."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV087", "ten": "Trần Thái Tông", "height": 1.0}

TAU = math.tau
GOLD = (0.95, 0.74, 0.18)
GOLD_D = (0.66, 0.46, 0.10)
HAIR = (0.07, 0.05, 0.04)
RED = (0.78, 0.09, 0.07)
LIGHT = (1.0, 0.96, 0.85)   # nắng chính từ trên-phía trước (bên phải khung)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _shadow(ctx, w=34, x=0.0):
    ctx.save(); ctx.translate(x - 8, 0); ctx.scale(1.0, 0.22)
    ctx.arc(0, 0, w, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0.05, 0.03, 0.02, 0.32); ctx.fill()


def _limb(ctx, a, b, w, col):
    _seg(ctx, a, b, w, col)
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L * w * 0.28, dx / L * w * 0.28
    if nx > 0:
        nx, ny = -nx, -ny
    ctx.set_line_cap(1); ctx.set_line_width(w * 0.35); _c(ctx, shade(col, 0.6), 0.8)
    ctx.move_to(a[0] + nx, a[1] + ny); ctx.line_to(b[0] + nx, b[1] + ny); ctx.stroke()


# ---------------------------------------------------------------- khẩu hình
MOUTHS = {"X": (5.0, 0.0), "A": (5.2, 7.0), "E": (6.4, 3.4), "I": (6.4, 1.8),
          "O": (3.4, 5.6), "U": (2.4, 3.6), "F": (5.0, 1.5)}


def _mouth(ctx, x, y, s, mouth, expr):
    w, h = MOUTHS.get(mouth, MOUTHS["X"])
    if expr == "shout":
        w, h = w * 1.2, max(h, 4.0) * 1.5
    elif expr == "fear" and h > 0:
        h *= 1.2
    corner = {"smile": -1.8, "sad": 1.8, "angry": 1.2, "fear": 1.0, "determined": 0.6}.get(expr, 0.0) * s
    w, h = w * s, h * s
    lip = (0.62, 0.30, 0.24)
    if h < 0.6:
        ctx.move_to(x - w, y + corner)
        ctx.curve_to(x - w * 0.3, y - corner * 0.5, x + w * 0.3, y - corner * 0.5, x + w, y + corner)
        ctx.set_line_width(1.4 * s); _c(ctx, OUTLINE); ctx.stroke()
        ctx.move_to(x - w * 0.5, y + 1.7 * s); ctx.line_to(x + w * 0.5, y + 1.7 * s)
        ctx.set_line_width(1.0 * s); _c(ctx, lip, 0.8); ctx.stroke()
        return
    ctx.move_to(x - w, y + corner)
    ctx.curve_to(x - w * 0.5, y - h * 0.45, x + w * 0.5, y - h * 0.45, x + w, y + corner)
    ctx.curve_to(x + w * 0.6, y + h, x - w * 0.6, y + h, x - w, y + corner)
    ctx.close_path()
    _c(ctx, (0.30, 0.06, 0.06)); ctx.fill_preserve()
    ctx.save(); ctx.clip_preserve()
    if mouth in ("A", "E", "I", "F") or expr == "shout":
        _c(ctx, (0.97, 0.95, 0.88)); ctx.rectangle(x - w, y - h, 2 * w, h * (0.55 if mouth != "I" else 0.85)); ctx.fill()
    if h > 3 * s:
        _c(ctx, (0.80, 0.34, 0.34)); ctx.arc(x, y + h * 0.8, w * 0.5, 0, TAU); ctx.fill()
    ctx.restore()
    ctx.set_line_width(1.3 * s); _c(ctx, OUTLINE); ctx.stroke()
    if mouth in ("O", "U"):   # môi tròn chu ra
        ctx.move_to(x - w - 0.8 * s, y + corner); ctx.curve_to(x - w, y + h * 1.25, x + w, y + h * 1.25, x + w + 0.8 * s, y + corner)
        ctx.set_line_width(1.4 * s); _c(ctx, lip); ctx.stroke()
    if mouth == "F":
        ctx.move_to(x - w * 0.8, y + h * 0.9); ctx.curve_to(x - w * 0.2, y + h * 0.3, x + w * 0.2, y + h * 0.3, x + w * 0.8, y + h * 0.9)
        ctx.set_line_width(1.6 * s); _c(ctx, lip); ctx.stroke()


def _eye(ctx, x, y, s, expr, blink, small=1.0):
    op = {"fear": 1.35, "angry": 0.65, "determined": 0.75, "sad": 0.7, "smile": 0.5, "shout": 1.15}.get(expr, 0.9)
    if blink:
        op = 0.08
    w, h = 4.2 * s * small, 2.6 * s * op * small
    if h < 0.6 * s:
        ctx.move_to(x - w, y); ctx.curve_to(x - w * 0.3, y + 1.2 * s, x + w * 0.3, y + 1.2 * s, x + w, y)
        ctx.set_line_width(1.3 * s); _c(ctx, OUTLINE); ctx.stroke(); return
    ctx.move_to(x - w, y); ctx.curve_to(x - w * 0.4, y - h * 1.3, x + w * 0.4, y - h * 1.3, x + w, y - 0.3 * s)
    ctx.curve_to(x + w * 0.4, y + h, x - w * 0.4, y + h, x - w, y); ctx.close_path()
    _c(ctx, (0.97, 0.95, 0.90)); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    pr = 0.75 if expr == "fear" else 1.0
    _c(ctx, (0.22, 0.13, 0.08)); ctx.arc(x + w * 0.25, y, 2.0 * s * small * pr, 0, TAU); ctx.fill()
    _c(ctx, (0.02, 0.02, 0.02)); ctx.arc(x + w * 0.25, y, 1.1 * s * small * pr, 0, TAU); ctx.fill()
    ctx.restore()
    _c(ctx, (1, 1, 1)); ctx.arc(x + w * 0.05, y - 0.8 * s, 0.6 * s * small, 0, TAU); ctx.fill()
    ctx.move_to(x - w - 0.5 * s, y + 0.3 * s); ctx.curve_to(x - w * 0.4, y - h * 1.35, x + w * 0.4, y - h * 1.35, x + w + 0.5 * s, y - 0.3 * s)
    ctx.set_line_width(1.7 * s); _c(ctx, OUTLINE); ctx.stroke()


def _brow(ctx, x, y, s, expr, inner_right=True, small=1.0):
    tilt = {"angry": 4.0, "determined": 2.2, "shout": 3.4, "sad": -3.2, "fear": -3.6, "smile": -0.6}.get(expr, 0.6) * s
    lift = {"fear": -2.6, "sad": -1.0, "smile": -1.2, "shout": -0.6}.get(expr, 0.0) * s
    w = 5.2 * s * small
    sgn = 1 if inner_right else -1
    p_in = (x + sgn * w, y + lift + tilt * 0.6)
    p_out = (x - sgn * w, y + lift - tilt * 0.4)
    ctx.move_to(*p_out)
    ctx.curve_to(p_out[0] + sgn * w * 0.6, p_out[1] - 1.4 * s, p_in[0] - sgn * w * 0.5, p_in[1] - 1.0 * s, *p_in)
    ctx.set_line_cap(1); ctx.set_line_width(2.9 * s * small); _c(ctx, HAIR); ctx.stroke()


# ---------------------------------------------------------------- mũ trụ thếp vàng
def _crown(ctx, hx, hy, r, kit):
    bronze = mix(hex2rgb(kit.get("mau_giap", "#5D4037")), GOLD, 0.55)
    _poly(ctx, [(hx - r * 0.95, hy - r * 0.2), (hx - r * 1.35, hy + r * 0.75), (hx - r * 0.55, hy + r * 0.6), (hx - r * 0.45, hy - r * 0.2)],
          shade(bronze, 0.7), lw=1.2)
    # tua đỏ xòe sau chỏm
    for i in range(5):
        a = math.radians(200 + i * 14)
        _seg(ctx, (hx, hy - r * 1.4), (hx + math.cos(a) * r * 0.9, hy - r * 1.4 + math.sin(a) * r * 0.9 + r * 0.5),
             r * 0.16, shade(RED, 0.9 + 0.05 * i), outline=False)
    # chỏm nhọn
    _poly(ctx, [(hx - r * 0.18, hy - r * 1.15), (hx + r * 0.18, hy - r * 1.15), (hx + r * 0.05, hy - r * 1.95), (hx - r * 0.05, hy - r * 1.95)],
          GOLD, lw=max(0.8, r * 0.08))
    _circle(ctx, hx, hy - r * 1.98, r * 0.12, GOLD, lw=max(0.8, r * 0.06))
    ctx.move_to(hx - r * 1.05, hy - r * 0.25)
    ctx.curve_to(hx - r * 1.0, hy - r * 1.6, hx + r * 1.0, hy - r * 1.6, hx + r * 1.05, hy - r * 0.25); ctx.close_path()
    g = cairo.LinearGradient(hx - r, 0, hx + r, 0)
    g.add_color_stop_rgb(0, *shade(bronze, 0.6)); g.add_color_stop_rgb(0.7, *bronze); g.add_color_stop_rgb(1, *mix(bronze, LIGHT, 0.4))
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(max(1.2, r * 0.12)); _c(ctx, OUTLINE); ctx.stroke()
    _poly(ctx, [(hx - r * 1.08, hy - r * 0.15), (hx + r * 1.08, hy - r * 0.15), (hx + r * 1.0, hy - r * 0.45), (hx - r * 1.0, hy - r * 0.45)],
          GOLD, lw=max(1.0, r * 0.1))
    _circle(ctx, hx + r * 0.55, hy - r * 0.3, r * 0.14, RED, lw=max(0.8, r * 0.06))
    _circle(ctx, hx + r * 0.05, hy - r * 1.2, r * 0.16, RED, lw=max(0.8, r * 0.06))


# ---------------------------------------------------------------- mặt nghiêng
def _face_profile(ctx, hx, hy, r, skin, expr, mouth, blink):
    s = r / 10.0
    _circle(ctx, hx, hy, r, skin, lw=1.8)
    ctx.save(); ctx.arc(hx, hy, r, 0, TAU); ctx.clip()
    _c(ctx, shade(skin, 0.7), 0.55); ctx.arc(hx - r * 0.9, hy + r * 0.2, r * 0.85, 0, TAU); ctx.fill()
    _c(ctx, mix(skin, LIGHT, 0.4), 0.5); ctx.arc(hx + r * 0.55, hy + r * 0.15, r * 0.25, 0, TAU); ctx.fill()
    ctx.restore()
    _poly(ctx, [(hx + r * 0.85, hy - r * 0.15), (hx + r * 1.18, hy + r * 0.35), (hx + r * 0.85, hy + r * 0.4)], skin, lw=1.0)
    _circle(ctx, hx - r * 0.25, hy + r * 0.1, r * 0.22, shade(skin, 0.85), lw=1.0)
    _poly(ctx, [(hx - r * 0.95, hy - r * 0.4), (hx - r * 0.2, hy - r * 0.55), (hx - r * 0.45, hy + r * 0.05), (hx - r * 0.95, hy + r * 0.3)], HAIR, outline=False)
    _eye(ctx, hx + r * 0.48, hy - r * 0.1, s * 0.8, expr, blink)
    _brow(ctx, hx + r * 0.45, hy - r * 0.42, s * 0.8, expr)
    _seg(ctx, (hx + r * 0.42, hy + r * 0.48), (hx + r * 0.95, hy + r * 0.45), 1.3 * s, HAIR, outline=False)
    _mouth(ctx, hx + r * 0.68, hy + r * 0.64, s * 0.6, mouth, expr)
    _poly(ctx, [(hx + r * 0.45, hy + r * 0.9), (hx + r * 0.75, hy + r * 0.88), (hx + r * 0.55, hy + r * 1.25)], HAIR, outline=False)


# ---------------------------------------------------------------- kiếm
def _sword(ctx, hand, ang):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    tip = (hand[0] + d[0] * 46, hand[1] + d[1] * 46)
    base = (hand[0] + d[0] * 6, hand[1] + d[1] * 6)
    _poly(ctx, [(base[0] + n[0] * 2.2, base[1] + n[1] * 2.2), tip, (base[0] - n[0] * 2.2, base[1] - n[1] * 2.2)],
          (0.82, 0.84, 0.88), lw=1.2)
    _seg(ctx, base, (tip[0] - d[0] * 4, tip[1] - d[1] * 4), 0.8, (1, 1, 1), outline=False)
    _seg(ctx, (base[0] - n[0] * 6, base[1] - n[1] * 6), (base[0] + n[0] * 6, base[1] + n[1] * 6), 2.5, GOLD)
    _seg(ctx, hand, (hand[0] - d[0] * 8, hand[1] - d[1] * 8), 3, (0.35, 0.10, 0.06))
    _circle(ctx, hand[0] - d[0] * 9, hand[1] - d[1] * 9, 2.2, GOLD, lw=1)


# ---------------------------------------------------------------- toàn thân
def _draw_full(ctx, kit, anim, ph, expr, mouth):
    p = pose(anim, ph, "slash")
    s = math.sin(TAU * ph)
    if anim == "idle":           # hạ kiếm chéo xuống, tay kia đặt hông: dáng đế vương
        p["armB"] = (22 + 2 * s, 18); p["armF"] = (-15, 95)
    robe = mix(hex2rgb(kit.get("mau_ao", "#C0392B")), hex2rgb("#C0392B"), 0.5)
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    pants = (0.25, 0.14, 0.10)
    fallen = anim in ("die", "dead")
    if not fallen:
        _shadow(ctx, 30 + abs(p["legF"][0]) * 0.3)
    else:
        k = min(1.0, ph * 1.3) if anim == "die" else 1.0
        _shadow(ctx, 30 + 25 * k, -40 * k)
        # kiếm rơi nằm trên đất
        if anim == "dead" or ph > 0.4:
            _sword(ctx, (18, -3), 95)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 13)

    def leg(lg, col):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _limb(ctx, hip, k, 9.5, col); _limb(ctx, k, f, 8.5, col)
        _poly(ctx, [(f[0] - 4, f[1] - 4), (f[0] + 10, f[1] - 2), (f[0] + 10, f[1] + 2), (f[0] - 4, f[1] + 2)], (0.12, 0.08, 0.05), lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _limb(ctx, sh, e, 8, col); _limb(ctx, e, h, 7, col)
        _seg(ctx, (e[0] * 0.3 + h[0] * 0.7, e[1] * 0.3 + h[1] * 0.7), h, 7.5, GOLD_D, outline=False)
        _circle(ctx, h[0], h[1], 3.4, skin, lw=1)
        return h, a[0] + a[1]

    flow = 4 * s + (8 if anim in ("walk", "run") else 0)
    _poly(ctx, [(sh[0] - 4, sh[1]), (sh[0] + 3, sh[1] + 2), (hip[0] - 10, hip[1] + 40), (hip[0] - 30 - flow, hip[1] + 36)], shade(robe, 0.55))
    hB, aB = arm(p["armB"], shade(robe, 0.7))
    if not (anim == "dead" or (anim == "die" and ph > 0.4)):
        _sword(ctx, hB, aB)
    leg(p["legB"], shade(pants, 0.8))
    kF = _pt(hip, p["legF"][0], 25)
    _poly(ctx, [(hip[0] - 13, hip[1] - 2), (hip[0] + 13, hip[1] - 2), (kF[0] + 10, kF[1] + 4), (hip[0] - 16 - flow * 0.5, hip[1] + 30)],
          shade(robe, 0.85), lw=1.6)
    _seg(ctx, (hip[0] - 16 - flow * 0.5, hip[1] + 29), (kF[0] + 10, kF[1] + 3), 2.5, GOLD, outline=False)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 12 * n[0], hip[1] - 12 * n[1]), (hip[0] + 12 * n[0], hip[1] + 12 * n[1]),
             (sh[0] + 10 * n[0], sh[1] + 10 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])]
    _poly(ctx, torso, robe)
    ctx.save()
    ctx.move_to(*torso[0])
    for q in torso[1:]:
        ctx.line_to(*q)
    ctx.close_path(); ctx.clip()
    _c(ctx, shade(robe, 0.55), 0.6); ctx.rectangle(hip[0] - 40, sh[1] - 20, 33, 80); ctx.fill()
    mid = mix(hip, sh, 0.5)
    _poly(ctx, [(sh[0] + 1, sh[1] + 2), (sh[0] + 10 * n[0], sh[1] + 10 * n[1] + 2), (mid[0] + 10, mid[1] + 6), (mid[0] + 2, mid[1] + 8)], armor, lw=1)
    for i in range(3):
        y0 = sh[1] + 6 + i * 5
        _seg(ctx, (sh[0] + 2, y0), (sh[0] + 10, y0 + 1), 0.9, shade(armor, 0.6), outline=False)
    ctx.move_to(mid[0] - 6, mid[1] + 4); ctx.curve_to(mid[0] - 10, mid[1] - 6, mid[0] + 2, mid[1] - 8, mid[0] - 2, mid[1] - 2)
    ctx.curve_to(mid[0] - 5, mid[1] + 2, mid[0] - 1, mid[1] + 3, mid[0] + 1, mid[1])
    ctx.set_line_width(1.6); _c(ctx, GOLD); ctx.stroke()
    ctx.restore()
    _seg(ctx, (hip[0] - 12, hip[1] - 3), (hip[0] + 12, hip[1] - 3), 4, GOLD)
    _circle(ctx, hip[0] + 6, hip[1] - 3, 2, RED, lw=0.8)
    leg(p["legF"], pants)
    _seg(ctx, sh, _pt(sh, 180 + lean, 6), 6, skin)
    blink = (ph % 0.5) > 0.46 and anim == "idle"
    if anim == "dead":
        expr, blink = "sad", True
    elif anim == "die":
        expr = "fear"
    _face_profile(ctx, head[0], head[1], 10, skin, expr, mouth, blink)
    _crown(ctx, head[0], head[1], 10.5, kit)
    arm(p["armF"], robe)
    _poly(ctx, [(sh[0] - 7, sh[1] - 3), (sh[0] + 7, sh[1] - 4), (sh[0] + 8, sh[1] + 7), (sh[0] - 8, sh[1] + 8)], armor, lw=1.3)
    _seg(ctx, (sh[0] - 8, sh[1] + 7), (sh[0] + 8, sh[1] + 6), 1.8, GOLD, outline=False)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _draw_bust(ctx, kit, ph, expr, mouth):
    robe = mix(hex2rgb(kit.get("mau_ao", "#C0392B")), hex2rgb("#C0392B"), 0.5)
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    br = math.sin(TAU * ph) * 0.8
    tilt = {"shout": -3.0, "angry": 1.5, "sad": 4.0, "fear": -2.0, "determined": 1.0}.get(expr, 0.0)
    body = [(-52, 45), (-46, -2 + br), (-26, -16 + br), (24, -16 + br), (46, -2 + br), (54, 45)]
    _poly(ctx, body, robe, lw=2.2)
    ctx.save(); ctx.move_to(*body[0])
    for q in body[1:]:
        ctx.line_to(*q)
    ctx.close_path(); ctx.clip()
    g = cairo.LinearGradient(-52, 0, 54, 0)
    g.add_color_stop_rgba(0, 0.12, 0.02, 0.02, 0.55); g.add_color_stop_rgba(0.55, 0, 0, 0, 0.0); g.add_color_stop_rgba(1, 1, 0.9, 0.7, 0.18)
    ctx.set_source(g); ctx.paint()
    # giáp lộ trong cổ chữ V
    _poly(ctx, [(-14, -16 + br), (16, -16 + br), (2, 22)], armor, lw=1.4)
    for i in range(4):
        y = -10 + i * 7 + br
        for j in range(3):
            ctx.arc(-6 + j * 7, y, 3.5, 0, math.pi); ctx.set_line_width(1); _c(ctx, shade(armor, 0.55)); ctx.stroke()
    # giao lĩnh: vạt trái (dưới) rồi vạt phải đè chéo xuống nách trái
    _poly(ctx, [(10, -16 + br), (17, -16 + br), (5, 18), (1, 14)], GOLD_D, lw=1.2)
    _poly(ctx, [(-20, -16 + br), (-12, -16 + br), (40, 45), (28, 45)], GOLD, lw=1.4)
    # rồng vàng vạt trái (phía khán giả)
    ctx.move_to(-34, 36); ctx.curve_to(-20, 16, -42, 8, -30, 0); ctx.curve_to(-22, -6, -16, 6, -24, 10)
    ctx.set_line_width(3); _c(ctx, GOLD); ctx.stroke()
    _circle(ctx, -30, 0, 2.2, GOLD, outline=False)
    ctx.restore()
    for sx in (-1, 1):
        x0 = 36 * sx
        _poly(ctx, [(x0 - 13, -12 + br), (x0 + 13, -12 + br), (x0 + 16 * sx, 10 + br), (x0 - 4 * sx, 12 + br)],
              armor if sx > 0 else shade(armor, 0.7), lw=1.6)
        _seg(ctx, (x0 - 4 * sx, 11 + br), (x0 + 16 * sx, 9 + br), 2.4, GOLD, outline=False)
    # cổ ngắn, rộng + bóng cằm
    _poly(ctx, [(-10, -14 + br), (13, -14 + br), (12, -40 + br), (-8, -40 + br)], shade(skin, 0.85), lw=1.6)
    _poly(ctx, [(-9, -32 + br), (12, -32 + br), (12, -40 + br), (-8, -40 + br)], shade(skin, 0.6), outline=False)
    ctx.save(); ctx.translate(4, -58 + br); ctx.rotate(math.radians(tilt))
    ctx.save(); ctx.scale(19, 23); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, skin); ctx.fill_preserve(); ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.save(); ctx.clip()
    _c(ctx, shade(skin, 0.68), 0.6); ctx.arc(-24, 4, 17, 0, TAU); ctx.fill()
    _c(ctx, mix(skin, LIGHT, 0.35), 0.5); ctx.arc(12, -2, 6, 0, TAU); ctx.fill()
    ctx.restore()
    _circle(ctx, -16, 2, 4.2, shade(skin, 0.8), lw=1.4)
    _poly(ctx, [(-19, -12), (-8, -14), (-12, 2), (-18, 8)], HAIR, outline=False)
    blink = 0.9 < (ph * 2.0) % 1.0 < 0.97
    _eye(ctx, 1, -3, 1.05, expr, blink)
    _eye(ctx, 13, -3, 1.05, expr, blink, small=0.75)
    _brow(ctx, 0, -10, 1.05, expr, True)
    _brow(ctx, 13, -10, 1.05, expr, False, small=0.75)
    ctx.move_to(9, -4); ctx.line_to(19, 6); ctx.line_to(12, 8.5)
    ctx.set_line_width(1.6); _c(ctx, OUTLINE); ctx.stroke()
    _poly(ctx, [(9, -4), (19, 6), (12, 8.5), (8, 6)], shade(skin, 0.9), outline=False)
    if expr in ("angry", "shout", "determined"):
        _seg(ctx, (6, -13), (7.5, -8), 1.2, shade(skin, 0.55), outline=False)
    if expr in ("smile", "sad"):
        ctx.move_to(14, 9); ctx.curve_to(18, 12, 18, 15, 17, 18)
        ctx.set_line_width(1.1); _c(ctx, shade(skin, 0.6)); ctx.stroke()
    my = 14.5
    jaw = {"A": 5.0, "O": 3.5, "E": 2.0, "U": 2.0, "I": 1.0}.get(mouth, 0.0) + (4.0 if expr == "shout" else 0.0)
    _mouth(ctx, 9, my + 1.5 + jaw * 0.2, 1.35, mouth, expr)
    ctx.move_to(1, my - 1.5); ctx.curve_to(6, my - 4.5, 12, my - 4.5, 17, my - 2)
    ctx.set_line_width(2.2); _c(ctx, HAIR); ctx.stroke()
    _poly(ctx, [(5, 21 + jaw), (13, 21 + jaw), (9, 28 + jaw)], HAIR, outline=False)
    if jaw:
        ctx.move_to(-6, 18); ctx.curve_to(0, 23 + jaw, 12, 24 + jaw, 17, 17)
        ctx.set_line_width(1.6); _c(ctx, OUTLINE); ctx.stroke()
    if expr == "fear":
        _c(ctx, (0.75, 0.85, 0.95), 0.85); ctx.arc(-11, -12, 2.0, 0, TAU); ctx.fill()
    _crown(ctx, 0, -6, 22, kit)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 = 1,8 m.
       view="bust": nửa người, gốc giữa ngực, đầu cao ~60 đơn vị."""
    ph = ph % 1.0
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _draw_bust(ctx, kit, ph, expr, mouth)
    else:
        if anim not in ("idle", "walk", "run", "attack", "die", "dead"):
            anim = "idle"
        _draw_full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
