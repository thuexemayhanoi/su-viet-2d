# -*- coding: utf-8 -*-
"""NV023 - Lục Dận, Thứ sử Giao Châu (Đông Ngô, năm 248). Giáp xanh thẫm, mưu mô, hay mỉm cười."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV023", "ten": "Lục Dận", "height": 1.0}
TAU = math.tau
SIG = hex2rgb("#1A5276")
HAIR = (0.07, 0.05, 0.04)
LIGHT = (1.0, 0.95, 0.85)
STEEL = (0.80, 0.82, 0.86)


def _rgb(c):
    return (c[0], c[1], c[2])


def _sseg(ctx, p, q, w, rgb):
    _seg(ctx, p, q, w, rgb)
    dx, dy = q[0] - p[0], q[1] - p[1]
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    if nx > 0 or (nx == 0 and ny < 0):
        nx, ny = -nx, -ny
    ctx.set_line_cap(1)
    o = w * 0.24
    ctx.set_line_width(w * 0.38); ctx.set_source_rgb(*_rgb(shade(rgb, 0.6)))
    ctx.move_to(p[0] + nx * o, p[1] + ny * o); ctx.line_to(q[0] + nx * o, q[1] + ny * o); ctx.stroke()
    ctx.set_line_width(w * 0.16); ctx.set_source_rgb(*_rgb(mix(rgb, LIGHT, 0.35)))
    ctx.move_to(p[0] - nx * o * 1.3, p[1] - ny * o * 1.3); ctx.line_to(q[0] - nx * o * 1.3, q[1] - ny * o * 1.3)
    ctx.stroke()


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _gpoly(ctx, pts, rgb, lw=1.6, k=0.6):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    g = cairo.LinearGradient(max(xs), min(ys), min(xs), max(ys))
    g.add_color_stop_rgb(0, *_rgb(mix(rgb, LIGHT, 0.3)))
    g.add_color_stop_rgb(0.5, *_rgb(rgb))
    g.add_color_stop_rgb(1, *_rgb(shade(rgb, k)))
    _path(ctx, pts)
    ctx.set_source(g); ctx.fill_preserve()
    ctx.set_line_width(lw); ctx.set_source_rgb(*OUTLINE); ctx.stroke()


def _ell(ctx, x, y, rx, ry, rgba):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(*rgba); ctx.fill()


EYE_OPEN = {"neutral": 0.6, "smile": 0.0, "angry": 0.5, "determined": 0.5,
            "sad": 0.5, "shout": 0.95, "fear": 1.2}
BROW = {"neutral": (0.02, -0.04), "smile": (-0.04, -0.08), "angry": (0.18, 0.14),
        "determined": (0.08, 0.06), "sad": (-0.16, -0.14), "shout": (0.14, 0.12), "fear": (-0.18, -0.16)}
CURVE = {"neutral": 0.07, "smile": 0.2, "angry": -0.1, "determined": -0.04,
         "sad": -0.13, "shout": 0.0, "fear": -0.08}
# (độ mở, độ rộng): A mở to; E/I bè ngang; O tròn; U chúm nhỏ; F môi dưới chạm răng
MOUTH = {"X": (0.0, 1.0), "A": (0.44, 1.0), "E": (0.2, 1.3), "I": (0.1, 1.35),
         "O": (0.36, 0.62), "U": (0.2, 0.4), "F": (0.07, 1.0)}


def _head(ctx, cx, cy, r, skin, trim, expr="neutral", mouth="X", blink=False):
    lw = max(0.7, r * 0.075)
    _circle(ctx, cx - 0.3 * r, cy - 0.1 * r, 0.85 * r, HAIR, lw=lw)
    h, wf = MOUTH.get(mouth, (0, 1))
    if expr == "shout":
        h = max(h, 0.32) * 1.25
    if expr == "fear" and h < 0.08:
        h = 0.1
    h *= r
    jaw = h * 0.55
    ctx.save(); ctx.translate(cx, cy + jaw * 0.3); ctx.scale(0.95, 1.08 + jaw / r * 0.25)
    ctx.arc(0, 0, r, 0, TAU); ctx.restore()
    g = cairo.RadialGradient(cx + 0.45 * r, cy - 0.3 * r, 0.1 * r, cx + 0.2 * r, cy, 1.35 * r)
    g.add_color_stop_rgb(0, *_rgb(mix(skin, LIGHT, 0.35)))
    g.add_color_stop_rgb(0.55, *_rgb(skin))
    g.add_color_stop_rgb(1, *_rgb(shade(skin, 0.55)))
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(lw); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    _ell(ctx, cx - 0.1 * r, cy + 0.35 * r, 0.38 * r, 0.5 * r, _rgb(shade(skin, 0.5)) + (0.35,))
    # viền sáng mặt trước (nguồn sáng trên-phải)
    ctx.set_line_width(max(0.6, 0.06 * r)); ctx.set_source_rgba(*LIGHT, 0.7)
    ctx.arc(cx, cy, r * 0.86, -0.9, -0.1); ctx.stroke()
    _circle(ctx, cx - 0.2 * r, cy + 0.08 * r, 0.18 * r, shade(skin, 0.78), lw=lw * 0.7)
    _poly(ctx, [(cx - 0.9 * r, cy - 0.5 * r), (cx + 0.2 * r, cy - 0.95 * r), (cx + 0.05 * r, cy - 0.55 * r),
                (cx - 0.05 * r, cy + 0.25 * r), (cx - 0.3 * r, cy - 0.2 * r)], HAIR, outline=False)
    # mắt: mắt sau nheo hơn -> vẻ mưu mô
    o = -1 if blink else EYE_OPEN.get(expr, 0.6)
    ey = cy - 0.02 * r
    for ex, s, sq in ((cx + 0.24 * r, 1.0, 1.0), (cx + 0.68 * r, 0.78, 0.75 if expr == "neutral" else 1.0)):
        ew = 0.23 * r * s
        oo = o * sq if o > 0 else o
        if oo <= 0.01:
            ctx.set_line_width(lw * 1.3); ctx.set_source_rgb(*OUTLINE)
            if oo == 0.0:
                ctx.move_to(ex - ew, ey + 0.03 * r)
                ctx.curve_to(ex - ew * 0.4, ey - 0.14 * r, ex + ew * 0.4, ey - 0.14 * r, ex + ew, ey + 0.03 * r)
            else:
                ctx.move_to(ex - ew, ey); ctx.curve_to(ex, ey + 0.07 * r, ex, ey + 0.07 * r, ex + ew, ey)
            ctx.stroke()
        else:
            eh = 0.15 * r * oo
            ctx.save(); ctx.translate(ex, ey); ctx.scale(ew, eh); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
            ctx.set_source_rgb(0.97, 0.95, 0.9); ctx.fill_preserve()
            ctx.set_line_width(lw * 0.5); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
            pr = min(eh, ew) * (0.55 if expr == "fear" else 0.85) + 0.025 * r
            _circle(ctx, ex + ew * 0.35, ey, pr, (0.1, 0.06, 0.03), outline=False)
            _circle(ctx, ex + ew * 0.48, ey - pr * 0.4, pr * 0.32, (1, 1, 1), outline=False)
            ctx.set_line_width(lw * 1.4); ctx.set_source_rgb(*OUTLINE)
            ctx.move_to(ex - ew * 1.1, ey + eh * 0.2)
            ctx.curve_to(ex - ew * 0.5, ey - eh * 1.3, ex + ew * 0.5, ey - eh * 1.3, ex + ew * 1.1, ey - eh * 0.1)
            ctx.stroke()
    bi, bo = BROW.get(expr, (0, 0))
    for ex, s, inner in ((cx + 0.24 * r, 1.0, 1), (cx + 0.68 * r, 0.78, -1)):
        by = cy - 0.27 * r
        hw = 0.2 * r * s
        lift = -0.07 * r if (expr in ("neutral", "smile") and inner == -1) else 0.0
        pin = (ex + inner * hw, by + bi * r + lift)
        pout = (ex - inner * hw, by - bo * r * 0.5 + lift - 0.03 * r)
        _seg(ctx, pout, pin, max(1.2, 0.12 * r), HAIR, outline=False)
    _poly(ctx, [(cx + 0.8 * r, cy - 0.12 * r), (cx + 1.05 * r, cy + 0.25 * r), (cx + 0.82 * r, cy + 0.31 * r)],
          shade(skin, 0.92), lw=lw * 0.8)
    _seg(ctx, (cx + 0.72 * r, cy + 0.34 * r), (cx + 0.9 * r, cy + 0.34 * r), max(0.6, 0.05 * r), shade(skin, 0.55), outline=False)
    # miệng
    c = CURVE.get(expr, 0) * r
    mx, my, mw = cx + 0.58 * r, cy + 0.58 * r, 0.4 * r * wf
    L = (mx - mw, my - c * 0.6); R = (mx + mw * 0.85, my - c * (1.4 if expr in ("neutral", "smile") else 1.0))
    ctx.set_line_width(lw * 1.2); ctx.set_source_rgb(*OUTLINE)
    if h < 0.03 * r:
        ctx.move_to(*L); ctx.curve_to(mx - mw * 0.3, my + c * 0.7, mx + mw * 0.3, my + c * 0.7, *R); ctx.stroke()
        ctx.set_line_width(lw * 0.6)
        ctx.move_to(R[0] - 0.03 * r, R[1] - 0.06 * r); ctx.line_to(R[0] + 0.04 * r, R[1] + 0.03 * r); ctx.stroke()
        _seg(ctx, (mx - mw * 0.3, my + 0.12 * r), (mx + mw * 0.3, my + 0.12 * r), max(0.6, 0.05 * r),
             shade(skin, 0.7), outline=False)
    else:
        ctx.move_to(*L)
        ctx.curve_to(mx - mw * 0.3, my - h * 0.35, mx + mw * 0.3, my - h * 0.35, *R)
        ctx.curve_to(mx + mw * 0.55, my + h * 1.3, mx - mw * 0.55, my + h * 1.3, *L)
        ctx.close_path()
        ctx.set_source_rgb(0.3, 0.06, 0.06); ctx.fill_preserve()
        ctx.save(); ctx.clip_preserve()
        if mouth in ("A", "E", "I", "F") or expr == "shout":
            ctx.rectangle(mx - mw, my - h, 2 * mw, h * 0.42 + 0.05 * r); ctx.set_source_rgb(0.96, 0.94, 0.87); ctx.fill()
        if mouth in ("A", "O") or expr == "shout":
            ctx.arc(mx, my + h * 1.0, mw * 0.55, 0, TAU); ctx.set_source_rgb(0.8, 0.32, 0.32); ctx.fill()
        ctx.restore()
        ctx.set_line_width(lw * 1.2); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
        # môi dưới có độ dày
        ctx.set_line_width(max(0.8, 0.07 * r)); ctx.set_source_rgb(*_rgb(mix(skin, (0.7, 0.3, 0.28), 0.4)))
        ctx.move_to(mx - mw * 0.5, my + h * 1.05); ctx.curve_to(mx - mw * 0.2, my + h * 1.2, mx + mw * 0.2, my + h * 1.2,
                                                             mx + mw * 0.5, my + h * 1.0)
        ctx.stroke()
        if mouth == "F":
            _seg(ctx, (mx - mw * 0.7, my + h + 0.03 * r), (mx + mw * 0.6, my + h + 0.02 * r), max(1, 0.07 * r),
                 shade(skin, 0.65), outline=False)
    ctx.set_line_width(max(0.8, 0.07 * r)); ctx.set_source_rgb(*HAIR); ctx.set_line_cap(1)
    ny = cy + 0.42 * r
    ctx.move_to(cx + 0.72 * r, ny); ctx.curve_to(cx + 0.5 * r, ny - 0.02 * r, cx + 0.32 * r, ny + 0.08 * r, cx + 0.24 * r, ny + 0.26 * r)
    ctx.move_to(cx + 0.8 * r, ny); ctx.curve_to(cx + 0.94 * r, ny + 0.02 * r, cx + 1.0 * r, ny + 0.1 * r, cx + 0.98 * r, ny + 0.28 * r)
    ctx.stroke()
    gy = cy + 0.92 * r + h * 0.9
    _poly(ctx, [(cx + 0.4 * r, gy), (cx + 0.72 * r, gy - 0.03 * r), (cx + 0.5 * r, gy + 0.45 * r)], HAIR, outline=False)
    if expr == "smile":
        _circle(ctx, cx + 0.5 * r, cy + 0.24 * r, 0.13 * r, (0.85, 0.45, 0.38), outline=False)
    if expr == "fear":
        _circle(ctx, cx - 0.02 * r, cy - 0.35 * r, 0.08 * r, (0.75, 0.88, 1.0), lw=lw * 0.5)
    # bóng vành mũ đổ lên trán
    _path(ctx, [(cx - 0.6 * r, cy - 0.52 * r), (cx + 0.62 * r, cy - 0.8 * r), (cx + 0.7 * r, cy - 0.62 * r), (cx - 0.2 * r, cy - 0.38 * r)])
    ctx.set_source_rgba(*_rgb(shade(skin, 0.4)), 0.4); ctx.fill()
    cap = [(cx - 0.8 * r, cy - 0.5 * r), (cx + 0.55 * r, cy - 0.78 * r), (cx + 0.3 * r, cy - 1.3 * r),
           (cx - 0.2 * r, cy - 1.42 * r), (cx - 0.7 * r, cy - 1.15 * r)]
    _gpoly(ctx, cap, (0.13, 0.13, 0.16), lw=lw, k=0.5)
    _poly(ctx, [(cx - 0.82 * r, cy - 0.5 * r), (cx + 0.57 * r, cy - 0.78 * r), (cx + 0.55 * r, cy - 0.9 * r),
                (cx - 0.8 * r, cy - 0.64 * r)], (0.2, 0.2, 0.24), lw=lw * 0.7)
    _seg(ctx, (cx - 1.0 * r, cy - 1.0 * r), (cx + 0.35 * r, cy - 1.12 * r), max(1.0, 0.08 * r), trim, outline=False)
    _circle(ctx, cx - 1.0 * r, cy - 1.0 * r, 0.08 * r, trim, outline=False)


def _jian(ctx, hand, ang, trim, glint=0.0):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    tip = (hand[0] + d[0] * 46, hand[1] + d[1] * 46)
    base = (hand[0] + d[0] * 5, hand[1] + d[1] * 5)
    _poly(ctx, [(base[0] + n[0] * 1.8, base[1] + n[1] * 1.8), (tip[0] - d[0] * 4 + n[0] * 1.5, tip[1] - d[1] * 4 + n[1] * 1.5),
                tip, (tip[0] - d[0] * 4 - n[0] * 1.5, tip[1] - d[1] * 4 - n[1] * 1.5),
                (base[0] - n[0] * 1.8, base[1] - n[1] * 1.8)], STEEL, lw=1.1)
    _seg(ctx, base, (tip[0] - d[0] * 4, tip[1] - d[1] * 4), 0.6, shade(STEEL, 0.6), outline=False)
    _seg(ctx, (base[0] - n[0] * 5, base[1] - n[1] * 5), (base[0] + n[0] * 5, base[1] + n[1] * 5), 2.4, trim)
    _seg(ctx, hand, (hand[0] - d[0] * 7, hand[1] - d[1] * 7), 2.5, (0.25, 0.15, 0.1))
    _circle(ctx, hand[0] - d[0] * 8, hand[1] - d[1] * 8, 2, trim, lw=0.8)
    if glint > 0:
        g = (hand[0] + d[0] * 30, hand[1] + d[1] * 30)
        ctx.set_source_rgba(1, 1, 0.9, glint); ctx.set_line_width(1.2)
        for k in range(4):
            q = k * math.pi / 4
            ctx.move_to(g[0] - 6 * math.cos(q), g[1] - 6 * math.sin(q)); ctx.line_to(g[0] + 6 * math.cos(q), g[1] + 6 * math.sin(q))
        ctx.stroke()


def _colors(kit):
    return (hex2rgb(kit.get("mau_ao", "#1A237E")), mix(hex2rgb(kit.get("mau_giap", "#283593")), SIG, 0.55),
            hex2rgb(kit.get("mau_vien", "#FFC107")), hex2rgb(kit.get("mau_da", "#D9B38C")))


def _full(ctx, kit, anim, ph, expr, mouth):
    if anim not in ("idle", "walk", "run", "attack", "die", "dead"):
        anim = "idle"
    p = pose(anim, ph, "slash")
    s = math.sin(TAU * ph)
    if anim == "idle":
        p["armF"] = (20, 140 + 6 * math.sin(TAU * ph * 2))
        p["armB"] = (8 + 3 * s, 6)
        p["bob"] = 1.0 * s
        p["lean"] = 1.5 * s
    elif anim == "attack" and ph < 0.3:
        p["lean"] = -8 * math.sin(math.pi * ph / 0.3)      # lấy đà ra sau
    cloth, armor, trim, skin = _colors(kit)
    pants = shade(cloth, 0.6)
    lying = anim == "dead" or (anim == "die" and ph > 0.5)
    sw = 30 + (34 if lying else 0)
    ctx.save(); ctx.translate(-8 - (30 if lying else 0), 1); ctx.scale(1, 0.16); ctx.arc(0, 0, sw, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0.05, 0.03, 0.02, 0.32); ctx.fill()
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"]); lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    hb = 0.6 * math.sin(TAU * ph * 2) if anim in ("walk", "run") else 0.0
    head = _pt(sh, 180 + lean * 1.2, 13 + hb)
    flow = math.sin(TAU * ph - 0.8) * (8 if anim == "run" else 5 if anim == "walk" else 1.5)
    _gpoly(ctx, [(sh[0] - 6, sh[1] - 3), (sh[0] + 3, sh[1]), (hip[0] - 10, hip[1] + 40),
                 (hip[0] - 30 - lean * 1.5 - flow, hip[1] + 36 + flow * 0.4)], shade(SIG, 0.75), lw=1.5)

    def arm(a, col):
        e = _pt(sh, a[0], 15); hnd = _pt(e, a[0] + a[1], 15)
        _sseg(ctx, sh, e, 8, col); _sseg(ctx, e, hnd, 7, col)
        _seg(ctx, _pt(e, a[0] + a[1], 11), _pt(e, a[0] + a[1], 13), 7.5, trim, outline=False)
        _circle(ctx, hnd[0], hnd[1], 3.3, skin, lw=1)
        return hnd, a[0] + a[1]

    def leg(lg, col):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _sseg(ctx, hip, k, 10, col); _sseg(ctx, k, f, 8, (0.16, 0.11, 0.08))
        _poly(ctx, [(f[0] - 4, f[1] - 3), (f[0] + 10, f[1] - 2), (f[0] + 10, f[1] + 3), (f[0] - 4, f[1] + 3)],
              (0.12, 0.08, 0.06), lw=1)

    hB, aB = arm(p["armB"], shade(cloth, 0.62))
    glint = 1.0 if (anim == "attack" and 0.35 < ph < 0.6) else 0.0
    if not lying or anim == "die":
        _jian(ctx, hB, aB, trim, glint)
    leg(p["legB"], shade(pants, 0.7))
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 12 * n[0], hip[1] - 12 * n[1]), (hip[0] + 12 * n[0], hip[1] + 12 * n[1]),
             (sh[0] + 10 * n[0], sh[1] + 10 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])]
    _gpoly(ctx, torso, cloth)
    vest = [mix(torso[0], torso[3], 0.15), mix(torso[1], torso[2], 0.15), mix(torso[1], torso[2], 0.95), mix(torso[0], torso[3], 0.95)]
    _gpoly(ctx, vest, armor, lw=1.4, k=0.5)
    for i in range(1, 6):
        t = i / 6
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 0.8, shade(armor, 0.6), outline=False)
    _seg(ctx, mix(torso[3], torso[2], 0.3), mix(vest[1], vest[2], 0.6), 2, trim, outline=False)
    _seg(ctx, mix(torso[0], torso[3], 0.12), mix(torso[1], torso[2], 0.12), 3.5, trim)
    _gpoly(ctx, [(hip[0] - 13, hip[1]), (hip[0] + 13, hip[1]), (hip[0] + 16, hip[1] + 20), (hip[0] - 16, hip[1] + 20)],
           shade(armor, 0.9), lw=1.4)
    _seg(ctx, (hip[0] - 16, hip[1] + 19), (hip[0] + 16, hip[1] + 19), 1.6, trim, outline=False)
    leg(p["legF"], pants)
    _gpoly(ctx, [(sh[0] - 9, sh[1] - 2), (sh[0] + 8, sh[1] - 3), (sh[0] + 9, sh[1] + 8), (sh[0] - 8, sh[1] + 9)], armor, lw=1.3)
    _ell(ctx, sh[0] + 1, sh[1] + 1, 7, 3, (0.02, 0.02, 0.06, 0.35))   # bóng cằm đổ lên cổ áo
    blink = lying or (anim == "idle" and (ph * 2.0) % 1.0 > 0.93)
    e2 = "sad" if anim in ("die", "dead") else ("determined" if anim == "attack" and expr == "neutral" else expr)
    _head(ctx, head[0], head[1], 9.5, skin, trim, e2, mouth, blink)
    arm(p["armF"], cloth)
    ctx.restore()


def _bust(ctx, kit, ph, expr, mouth):
    cloth, armor, trim, skin = _colors(kit)
    br = 1.4 * math.sin(TAU * ph)
    sr = {"fear": -7, "sad": 4, "shout": -4, "angry": -2}.get(expr, 0)
    ctx.save(); ctx.translate(0, -br * 0.5)
    _gpoly(ctx, [(-50, -18 + sr), (40, -26 + sr), (56, 70), (-62, 70)], shade(SIG, 0.75), lw=2)
    body = [(-40, -18 + sr), (-20, -28 + sr), (22, -32 + sr), (34, -24 + sr), (46, 70), (-50, 70)]
    _gpoly(ctx, body, armor, lw=2, k=0.5)
    for i in range(1, 6):
        y = -12 + i * 14
        _seg(ctx, (-44 + i * 0.4, y + 3), (38 + i * 1.3, y - 2), 1.2, shade(armor, 0.6), outline=False)
        for j in range(7):
            x = -38 + j * 12 + i * 0.8
            _seg(ctx, (x, y - 10), (x, y + 1), 0.8, shade(armor, 0.7), outline=False)
    _path(ctx, [(-40, -18 + sr), (-16, -26), (-22, 70), (-50, 70)])
    ctx.set_source_rgba(0.02, 0.03, 0.08, 0.3); ctx.fill()
    _seg(ctx, (34, -22 + sr), (45, 68), 2.5, mix(armor, LIGHT, 0.5), outline=False)
    # cổ ngắn, dày
    _sseg(ctx, (6, -26), (8, -52), 24, skin)
    _poly(ctx, [(-14, -26 + sr), (16, -32 + sr), (7, 10), (-4, 12)], cloth, lw=1.8)
    _seg(ctx, (-12, -25 + sr), (2, 8), 3, trim); _seg(ctx, (15, -31 + sr), (3, 8), 3, trim)
    # bóng đầu đổ xuống cổ và ngực
    _ell(ctx, 2, -34 + sr, 22, 9, (0.03, 0.02, 0.06, 0.4))
    # giáp vai bo tròn, dốc
    _gpoly(ctx, [(-56, -8 + sr), (-46, -20 + sr), (-26, -26 + sr), (-22, 6), (-52, 14), (-60, 4)], shade(armor, 0.75), lw=1.8)
    _gpoly(ctx, [(22, -30 + sr), (38, -26 + sr), (50, -14 + sr), (54, 8), (28, 6)], armor, lw=1.8)
    _seg(ctx, (-52, 12), (-22, 5), 2.5, trim, outline=False); _seg(ctx, (28, 5), (54, 7), 2.5, trim, outline=False)
    tilt = {"sad": 9, "angry": 5, "fear": -7, "smile": -5, "shout": -9, "determined": 3}.get(expr, -2)
    talk = mouth != "X"
    nod = 1.8 * math.sin(TAU * ph * 3) if talk else 0.6 * math.sin(TAU * ph)
    ctx.save(); ctx.translate(8, -50); ctx.rotate(math.radians(tilt + nod)); ctx.translate(-8, 50)
    blink = (ph * 1.5) % 1.0 > 0.95
    _head(ctx, 8, -84, 30, skin, trim, expr, mouth, blink)
    ctx.restore()
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 đơn vị = 1,8 m.
    view="bust": nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị."""
    kit = kit or {}
    ph = ph % 1.0
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
