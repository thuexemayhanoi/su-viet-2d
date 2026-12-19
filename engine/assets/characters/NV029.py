# -*- coding: utf-8 -*-
"""NV029 – Triệu Quang Phục (Triệu Việt Vương), Vạn Xuân 542–544.
Áo lá ngụy trang xanh (đầm Dạ Trạch), mũ đồng chóp gắn móng rồng, kiếm và cung."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV029", "ten": "Triệu Quang Phục", "height": 1.0}
TAU = math.tau
GREEN = hex2rgb("#196F3D")
HAIR = (0.07, 0.05, 0.04)
BRONZE = (0.72, 0.52, 0.22)
GOLD = (0.95, 0.78, 0.30)
PANTS = (0.30, 0.22, 0.14)
SHADOW_C = (0.06, 0.04, 0.10)
LIGHT = (1.0, 0.97, 0.85)
WOOD = (0.50, 0.33, 0.16)


def _col(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _ground_shadow(ctx, w, a=0.35):
    ctx.save(); ctx.translate(5, 0); ctx.scale(1.0, 0.2)
    ctx.arc(0, 0, w, 0, TAU); ctx.restore()
    _col(ctx, SHADOW_C, a); ctx.fill()


def _shade_clip(ctx, pts, x0, x1, a=0.45):
    """nắng từ trước-trên (phải): nửa sau tối, mép trước sáng viền."""
    ctx.save(); _path(ctx, pts); ctx.clip()
    g = cairo.LinearGradient(x0, 0, x1, 0)
    g.add_color_stop_rgba(0, *SHADOW_C, a)
    g.add_color_stop_rgba(0.5, *SHADOW_C, 0.0)
    g.add_color_stop_rgba(0.85, *LIGHT, 0.0)
    g.add_color_stop_rgba(1, *LIGHT, 0.45)
    ctx.set_source(g); ctx.paint(); ctx.restore()


def _limb(ctx, p, q, w, col):
    _seg(ctx, p, q, w, col)
    _seg(ctx, (p[0] + w * 0.22, p[1] - w * 0.1), (q[0] + w * 0.22, q[1] - w * 0.1),
         w * 0.26, mix(col, LIGHT, 0.35), outline=False)


def _scales(ctx, a0, a1, b0, b1, rows, cols, lw):
    for i in range(rows):
        t = (i + 0.6) / rows
        L = mix(a0, b0, t); R = mix(a1, b1, t)
        dx = (R[0] - L[0]) / cols; dy = (R[1] - L[1]) / cols
        h = 1.15 * math.hypot(b0[0] - a0[0], b0[1] - a0[1]) / rows
        ctx.move_to(L[0], L[1] - h * 0.6)
        for j in range(cols):
            x = L[0] + dx * j; y = L[1] + dy * j
            ctx.curve_to(x + dx * 0.1, y + h * 0.5, x + dx * 0.9, y + h * 0.5 + dy, x + dx, y + dy - h * 0.6)
        ctx.line_to(R[0], R[1] - h * 1.2); ctx.line_to(L[0], L[1] - h * 1.2); ctx.close_path()
        _col(ctx, shade(GREEN, (0.9, 1.12, 0.98, 1.2)[i % 4])); ctx.fill_preserve()
        ctx.set_line_width(lw); _col(ctx, shade(GREEN, 0.45)); ctx.stroke()


def _helmet(ctx):
    cone = [(-13, -4), (13, -5), (1, -20)]
    _poly(ctx, cone, BRONZE)
    _shade_clip(ctx, cone, -13, 13, 0.5)
    _seg(ctx, (3, -17), (10, -7), 1.5, mix(BRONZE, LIGHT, 0.6), outline=False)
    _seg(ctx, (-13, -4), (13, -5), 2.2, GOLD)
    b = (1, -22)
    _circle(ctx, b[0], b[1] + 0.5, 2.0, GOLD, lw=1.0)
    for a, L in ((-40, 6), (0, 8), (38, 6)):
        r = math.radians(a)
        tip = (b[0] + L * math.sin(r), b[1] - L * math.cos(r))
        ctx.move_to(*b)
        ctx.curve_to(b[0] + L * 0.6 * math.sin(r), b[1] - L * 0.9 * math.cos(r), tip[0] + 2.5, tip[1] - 1, tip[0] + 2, tip[1] + 1.5)
        ctx.set_line_width(3.4); _col(ctx, OUTLINE); ctx.stroke_preserve()
        ctx.set_line_width(2.0); _col(ctx, GOLD); ctx.stroke()


MOUTH = {"X": (3.4, 0.0), "A": (3.0, 3.2), "E": (3.9, 1.8), "I": (3.9, 1.0),
         "O": (2.4, 2.7), "U": (1.6, 1.9), "F": (3.2, 1.0)}


def _mouth(ctx, mx, my, mouth, expr):
    w, h = MOUTH.get(mouth, MOUTH["X"])
    if expr == "shout":
        h = max(h, 2.0) * 1.5; w *= 1.1
    elif expr == "fear":
        h = max(h, 1.0)
    cv = {"smile": -1.1, "sad": 1.0, "angry": 0.6, "fear": 0.8, "determined": 0.2}.get(expr, 0.0)
    l, r = (mx - w / 2, my + cv * 0.6), (mx + w / 2, my + cv * 0.4)
    if h < 0.1:
        ctx.move_to(*l); ctx.curve_to(mx - w / 4, my - cv * 0.3, mx + w / 4, my - cv * 0.3, *r)
        ctx.set_line_width(0.9); _col(ctx, (0.35, 0.10, 0.08)); ctx.stroke()
        return

    def shape():
        ctx.move_to(*l)
        ctx.curve_to(mx - w / 3, my - h * 0.35, mx + w / 3, my - h * 0.35, *r)
        ctx.curve_to(mx + w / 3, my + h * 0.95, mx - w / 3, my + h * 0.95, *l)
        ctx.close_path()
    shape(); _col(ctx, (0.30, 0.06, 0.06)); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    if mouth in ("A", "E", "I", "F") or expr == "shout":
        ctx.rectangle(mx - w, my - h, 2 * w, h * 0.42 + 0.3); _col(ctx, (0.97, 0.95, 0.88)); ctx.fill()
    if mouth in ("A", "O") or expr == "shout":
        ctx.arc(mx, my + h * 0.8, w * 0.35, 0, TAU); _col(ctx, (0.80, 0.35, 0.35)); ctx.fill()
    ctx.restore()
    shape(); ctx.set_line_width(0.8); _col(ctx, OUTLINE); ctx.stroke()
    if mouth == "F":
        _seg(ctx, (mx - w / 2, my + h * 0.55), (mx + w / 2, my + h * 0.55), 1.1, (0.62, 0.32, 0.26), outline=False)


def _face(ctx, x, y, skin, expr="neutral", mouth="X", blink=False, look=0.0):
    ctx.save(); ctx.translate(x, y)
    _poly(ctx, [(-10, -3), (-6, -9), (2, -9), (-4, 0), (-9, 6), (-11, 3)], HAIR, lw=1.6)
    ctx.arc(0, 0, 9.5, 0, TAU); _col(ctx, skin); ctx.fill_preserve()
    ctx.set_line_width(1.6); _col(ctx, OUTLINE); ctx.stroke()
    _poly(ctx, [(2, 5), (9, 4), (8.5, 9), (4, 10.5)], skin, lw=1.2)
    # đổ khối tròn bằng gradient tỏa tròn: sáng phía trước, tối phía sau gáy
    ctx.save(); ctx.arc(0, 0, 9.5, 0, TAU); ctx.rectangle(2, 4, 7, 7); ctx.clip()
    g = cairo.RadialGradient(5, -2, 2, 2, 0, 13)
    g.add_color_stop_rgba(0, *SHADOW_C, 0.0); g.add_color_stop_rgba(0.55, *SHADOW_C, 0.05)
    g.add_color_stop_rgba(1, *SHADOW_C, 0.5)
    ctx.set_source(g); ctx.paint()
    _col(ctx, SHADOW_C, 0.28); ctx.rectangle(-11, -11, 22, 5); ctx.fill()     # bóng vành mũ
    ctx.restore()
    # tai nhỏ, đặc, nằm sau má: không còn nhìn như con mắt
    ctx.save(); ctx.translate(-3.6, 1.8); ctx.scale(1.3, 1.9); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _col(ctx, shade(skin, 0.78)); ctx.fill_preserve(); ctx.set_line_width(0.8); _col(ctx, OUTLINE); ctx.stroke()
    _seg(ctx, (-3.4, 1.0), (-3.2, 2.6), 0.5, shade(skin, 0.55), outline=False)
    _poly(ctx, [(-5, -7), (3, -8), (0, -5), (-4, -2)], HAIR, outline=False)
    brow = {"angry": (1.8, -1.2), "determined": (0.9, -0.6), "sad": (-1.4, 0.6),
            "fear": (-1.6, -1.2), "smile": (-0.2, -0.5), "shout": (1.6, -1.0)}.get(expr, (0.0, 0.0))
    for ex, sz in ((2.2, 1.0), (7.4, 0.8)):
        inner = 1 if ex < 5 else -1
        _seg(ctx, (ex - 1.9 * sz * inner, -4.3 + brow[1]), (ex + 1.9 * sz * inner, -4.3 + brow[1] + brow[0] * 0.8),
             1.5 * sz, HAIR, outline=False)
    for ex, sz in ((2.4, 1.0), (7.3, 0.78)):
        if blink or expr == "smile":
            yy = -2.8 if expr == "smile" else -1.2
            ctx.move_to(ex - 1.6 * sz, -1.6); ctx.curve_to(ex - 0.5, yy, ex + 0.5, yy, ex + 1.6 * sz, -1.6)
            ctx.set_line_width(0.9); _col(ctx, OUTLINE); ctx.stroke()
            continue
        op = {"fear": 1.5, "shout": 1.3, "angry": 0.75, "determined": 0.8, "sad": 0.85}.get(expr, 1.0)
        ctx.save(); ctx.translate(ex, -1.6); ctx.scale(1.7 * sz, 1.05 * op); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _col(ctx, (0.97, 0.95, 0.90)); ctx.fill_preserve(); ctx.set_line_width(0.6); _col(ctx, OUTLINE); ctx.stroke()
        _circle(ctx, ex + 0.5 + look, -1.6, 0.95 * sz, (0.10, 0.06, 0.04), outline=False)
        _circle(ctx, ex + 0.8 + look, -2.0, 0.3, (1, 1, 1), outline=False)
        _seg(ctx, (ex - 1.8 * sz, -2.6 + (0.5 if expr in ("angry", "determined") else 0)), (ex + 1.8 * sz, -2.7),
             0.7, OUTLINE, outline=False)
    if expr == "sad":
        _seg(ctx, (3.5, 0.4), (3.6, 1.8), 0.5, (0.6, 0.75, 0.9), outline=False)
    _poly(ctx, [(7.5, -1.5), (11.2, 2.8), (8.0, 3.6)], skin, lw=0.8)
    _seg(ctx, (9.2, 0.6), (10.4, 2.4), 0.6, mix(skin, LIGHT, 0.6), outline=False)
    _mouth(ctx, 6.6, 6.2, mouth, expr)
    _poly(ctx, [(4.2, 4.6), (6.5, 4.0), (9.6, 4.4), (9.0, 5.1), (6.5, 4.8), (4.6, 5.4)], HAIR, outline=False)
    jd = 1.2 if MOUTH.get(mouth, (0, 0))[1] > 2 or expr == "shout" else 0
    _poly(ctx, [(4.5, 9.0 + jd), (8.0, 8.6 + jd), (6.2, 12.5 + jd)], HAIR, outline=False)
    _circle(ctx, 5.0, 2.4, 1.4, mix(skin, (0.85, 0.35, 0.30), 0.3), outline=False)
    _circle(ctx, 6.0, -5.0, 1.1, mix(skin, LIGHT, 0.45), outline=False)
    _helmet(ctx)
    ctx.restore()


def _torso(ctx, hip, sh, lean, wide=11.0, sw=9.0):
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    t = [(hip[0] - wide * n[0], hip[1] - wide * n[1]), (hip[0] + wide * n[0], hip[1] + wide * n[1]),
         (sh[0] + sw * n[0], sh[1] + sw * n[1]), (sh[0] - sw * n[0], sh[1] - sw * n[1])]
    _poly(ctx, t, shade(GREEN, 0.7), lw=2)
    ctx.save(); _path(ctx, t); ctx.clip()
    _scales(ctx, t[3], t[2], t[0], t[1], 4, 3, 0.7)
    ctx.restore()
    _seg(ctx, mix(t[0], t[3], 0.1), mix(t[1], t[2], 0.1), 2.6, (0.45, 0.30, 0.15))
    _shade_clip(ctx, t, min(p[0] for p in t), max(p[0] for p in t), 0.5)
    ctx.set_line_width(2); _path(ctx, t); _col(ctx, OUTLINE); ctx.stroke()


def _skirt(ctx, hip, L=17.0):
    pts = [(hip[0] - 13, hip[1] - 3), (hip[0] + 13, hip[1] - 3), (hip[0] + 15, hip[1] + L), (hip[0] - 15, hip[1] + L)]
    ctx.move_to(*pts[0]); ctx.line_to(*pts[1]); ctx.line_to(*pts[2])
    for i in range(6):
        x = hip[0] + 15 - (i + 1) * 5
        ctx.line_to(x + 2.5, hip[1] + L + 4); ctx.line_to(x, hip[1] + L)
    ctx.close_path(); _col(ctx, shade(GREEN, 0.95)); ctx.fill_preserve()
    ctx.set_line_width(1.5); _col(ctx, OUTLINE); ctx.stroke()
    for i in range(5):
        x = hip[0] - 10 + i * 5
        _seg(ctx, (x, hip[1]), (x + 0.5 * (i - 2), hip[1] + L), 0.8, shade(GREEN, 0.55), outline=False)
    _shade_clip(ctx, pts, hip[0] - 15, hip[0] + 15, 0.4)


def _bow_back(ctx, c, s=1.0, rot=0.0):
    """cung đeo chéo sát lưng, gọn trong bóng người."""
    ctx.save(); ctx.translate(*c); ctx.rotate(rot); ctx.scale(s, s)
    _poly(ctx, [(-2, -14), (3, -15), (0, 6), (-5, 5)], (0.40, 0.26, 0.12), lw=1.1)
    for k in range(3):
        _seg(ctx, (-1 + k * 1.5, -14), (k * 2, -19), 1.0, (0.85, 0.8, 0.7), outline=False)
    ctx.arc(2, -2, 17, 1.9, 4.4)
    ctx.set_line_width(4.0); _col(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(2.4); _col(ctx, WOOD); ctx.stroke()
    ctx.restore()


def _sword(ctx, hand, ang, swing=0.0):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a)); nrm = (-d[1], d[0])
    tip = (hand[0] + d[0] * 40, hand[1] + d[1] * 40)
    if swing > 0:       # vệt chém mảnh hình lưỡi liềm, không che tay
        ctx.new_path()
        ctx.arc(hand[0], hand[1], 42, math.pi / 2 - a - 0.05, math.pi / 2 - a + 0.7)
        ctx.arc_negative(hand[0], hand[1], 30, math.pi / 2 - a + 0.7, math.pi / 2 - a - 0.05)
        ctx.close_path(); _col(ctx, LIGHT, 0.35 * swing); ctx.fill()
    blade = [(hand[0] + nrm[0] * 1.8, hand[1] + nrm[1] * 1.8), (tip[0] + nrm[0] * 0.5, tip[1] + nrm[1] * 0.5),
             (tip[0] + d[0] * 4, tip[1] + d[1] * 4), (hand[0] - nrm[0] * 1.8, hand[1] - nrm[1] * 1.8)]
    _poly(ctx, blade, (0.78, 0.76, 0.70), lw=1.2)
    _seg(ctx, hand, mix(hand, tip, 0.9), 0.8, (0.98, 0.97, 0.92), outline=False)
    _seg(ctx, (hand[0] - nrm[0] * 5, hand[1] - nrm[1] * 5), (hand[0] + nrm[0] * 5, hand[1] + nrm[1] * 5), 2.2, GOLD)
    _seg(ctx, hand, (hand[0] - d[0] * 7, hand[1] - d[1] * 7), 2.6, (0.35, 0.18, 0.08))


def _full(ctx, kit, anim, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    p = pose(anim, ph, "slash")
    if anim == "attack":        # xoay hông theo đòn chém
        k = math.sin(math.pi * min(1.0, ph / 0.6))
        p["legF"] = (22 + 8 * k, 10 + 6 * k); p["legB"] = (-18 - 6 * k, 6)
        p["bob"] = -2 * k
    if anim in ("die", "dead"):
        k = 1.0 if anim == "dead" else min(1.0, ph * 1.3)
        _ground_shadow(ctx, 24 + 34 * k, 0.32)
    else:
        spread = abs(math.sin(math.radians(p["legF"][0])) - math.sin(math.radians(p["legB"][0]))) * 25
        lift = max(0.0, p["bob"])
        _ground_shadow(ctx, 20 + spread * 0.6 - lift, 0.4 - 0.03 * lift)
    if expr == "neutral":
        expr = {"attack": "shout", "run": "determined", "die": "fear", "dead": "sad"}.get(anim, "neutral")
    if anim == "attack" and mouth == "X":
        mouth = "A"
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 13)

    def leg(lg, col, near):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _limb(ctx, hip, k, 9.5, col); _limb(ctx, k, f, 8, col)
        for t in (0.4, 0.75):
            c = mix(k, f, t)
            _seg(ctx, (c[0] - 4, c[1]), (c[0] + 4, c[1] - 1.5), 1.2, shade(col, 0.6), outline=False)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 2), (f[0] - 3, f[1] + 2)],
              shade(skin, 0.75 if near else 0.6), lw=1)

    def arm(a, sleeve, near):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        sk = skin if near else shade(skin, 0.72)
        _limb(ctx, sh, e, 7.5, sleeve); _limb(ctx, e, h, 6, sk)
        _seg(ctx, mix(e, h, 0.55), mix(e, h, 0.85), 6.5, (0.45, 0.30, 0.15))
        _circle(ctx, h[0], h[1], 3.3, sk, lw=1)
        return h, a[0] + a[1]

    bc = mix(sh, hip, 0.35)
    _bow_back(ctx, (bc[0] - 7, bc[1]), 0.85, math.radians(lean))
    hB, aB = arm(p["armB"], shade(GREEN, 0.65), False)
    swing = 1.0 if anim == "attack" and 0.35 < ph < 0.6 else 0.0
    _sword(ctx, hB, aB, swing)
    leg(p["legB"], shade(PANTS, 0.72), False)
    _torso(ctx, hip, sh, lean)
    leg(p["legF"], PANTS, True)
    _skirt(ctx, hip)
    _limb(ctx, sh, _pt(sh, 180 + lean, 7), 6, shade(skin, 0.8))
    blink = anim == "idle" and 0.92 < ph < 0.97
    _face(ctx, head[0], head[1], skin, expr, mouth, blink)
    arm(p["armF"], GREEN, True)
    ctx.restore()


def _bust(ctx, kit, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    S = 3.0
    br = math.sin(TAU * ph) * 0.6
    tilt = {"shout": 4, "angry": 3, "sad": -4, "fear": -5, "determined": 2}.get(expr, 0)
    ctx.save(); ctx.scale(S, S)
    sx, sy = tilt * 0.25, -10 - br * 0.4
    _bow_back(ctx, (sx - 9, sy + 9), 0.6, -0.25)
    # thân thuôn có vai tròn, eo thắt
    ctx.move_to(sx - 13, 22)
    ctx.curve_to(sx - 14, sy + 14, sx - 17, sy + 4, sx - 12, sy + 0.5)
    ctx.curve_to(sx - 8, sy - 2, sx + 8, sy - 2, sx + 12, sy + 0.5)
    ctx.curve_to(sx + 17, sy + 4, sx + 14, sy + 14, sx + 13, 22)
    ctx.close_path()
    body = ctx.copy_path()
    _col(ctx, shade(GREEN, 0.7)); ctx.fill()
    ctx.save(); ctx.append_path(body); ctx.clip()
    _scales(ctx, (sx - 17, sy + 1), (sx + 17, sy + 1), (sx - 15, 24), (sx + 15, 24), 4, 5, 0.45)
    g = cairo.LinearGradient(sx - 16, 0, sx + 16, 0)
    g.add_color_stop_rgba(0, *SHADOW_C, 0.5); g.add_color_stop_rgba(0.5, *SHADOW_C, 0.0)
    g.add_color_stop_rgba(0.85, *LIGHT, 0.0); g.add_color_stop_rgba(1, *LIGHT, 0.4)
    ctx.set_source(g); ctx.paint()
    ctx.restore()
    _seg(ctx, (sx - 11, sy + 2), (sx + 9, 18), 1.8, (0.42, 0.28, 0.13))
    ctx.append_path(body); ctx.set_line_width(1.3); _col(ctx, OUTLINE); ctx.stroke()
    # cánh tay gần: bàn tay đặt lên chuôi kiếm bên hông
    _limb(ctx, (sx + 12, sy + 3), (sx + 14, sy + 13), 5.0, GREEN)
    _limb(ctx, (sx + 14, sy + 13), (sx + 8, 17), 4.0, skin)
    _seg(ctx, (sx + 3, 20), (sx + 15, 13), 2.2, (0.35, 0.18, 0.08))
    _seg(ctx, (sx + 4, 21), (sx + 7, 16), 1.5, GOLD)
    _circle(ctx, sx + 8, 17, 2.4, skin, lw=0.8)
    # cổ
    neck = [(sx - 3, sy + 1), (sx + 4, sy + 1), (sx + 4.5, sy - 9), (sx - 2.5, sy - 9)]
    _poly(ctx, neck, skin, lw=0.7)
    _shade_clip(ctx, neck, sx - 3, sx + 5, 0.6)
    ctx.move_to(sx - 9, sy - 1)
    for j in range(6):
        ctx.line_to(sx - 7.5 + j * 3, sy + 3); ctx.line_to(sx - 6 + j * 3, sy - 1)
    ctx.close_path(); _col(ctx, shade(GREEN, 1.15)); ctx.fill_preserve()
    ctx.set_line_width(0.6); _col(ctx, OUTLINE); ctx.stroke()
    look = {"fear": -0.4, "sad": -0.2}.get(expr, 0.2)
    ctx.save(); ctx.translate(sx + 1, sy - 17); ctx.scale(1.2, 1.2); ctx.rotate(math.radians(tilt * 0.6))
    _face(ctx, 0, 0, skin, expr, mouth, 0.90 < ph < 0.95, look)
    ctx.restore()
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 đơn vị = 1,8 m.
       view="bust": nửa người, gốc giữa ngực, đầu cao ~60 đơn vị."""
    kit = kit or {}
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
