# -*- coding: utf-8 -*-
"""NV093 – Trần Quang Khải, Thượng tướng thái sư nhà Trần (1282–1284).
Áo bào đỏ sẫm giao lĩnh tay rộng, giáp vai da, mũ phốc đầu đen, quạt giấy, đeo kiếm.
Nguồn sáng: nắng chếch trên-phải; bóng đổ về sau-trái."""
import math
import cairo
from engine.rig import ear, _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

_ARMED = [True]     # draw(..., armed=False): cảnh trong nhà / đời thường → cất vũ khí


def _weapon_if(*args, **kw):
    if _ARMED[0]:
        return _weapon(*args, **kw)

META = {"id": "NV093", "ten": "Trần Quang Khải", "height": 1.0}
TAU = math.tau
ROBE = hex2rgb("#943126")
HAIR = (0.07, 0.05, 0.04)
LIGHT = (1.0, 0.95, 0.82)
LINING = (0.95, 0.92, 0.85)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _shaded(ctx, pts, col, lw=2.0, dark=0.66, rim=True):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    g = cairo.LinearGradient(x0, y1, x1, y0)
    g.add_color_stop_rgb(0.0, *shade(col, dark)); g.add_color_stop_rgb(0.4, *col)
    g.add_color_stop_rgb(0.85, *col); g.add_color_stop_rgb(1.0, *mix(col, LIGHT, 0.3))
    _path(ctx, pts); ctx.set_source(g); ctx.fill_preserve()
    ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    if rim:  # viền sáng mép phải (phía nắng)
        r = sorted(pts, key=lambda p: -p[0])[:2]
        r.sort(key=lambda p: p[1])
        ctx.move_to(r[0][0] - lw, r[0][1] + lw); ctx.line_to(r[1][0] - lw, r[1][1] - lw)
        ctx.set_line_width(lw * 0.9); _c(ctx, mix(col, LIGHT, 0.55), 0.8); ctx.stroke()


def _limb(ctx, p, q, w, col):
    _seg(ctx, p, q, w, col)
    ctx.set_line_width(w * 0.25); _c(ctx, mix(col, LIGHT, 0.35), 0.6)
    ctx.move_to(p[0] + w * 0.25, p[1] - w * 0.1); ctx.line_to(q[0] + w * 0.25, q[1] - w * 0.1); ctx.stroke()


def _shadow(ctx, w=30, dx=-8, a=0.32):
    ctx.save(); ctx.translate(dx, 0); ctx.scale(1.0, 0.22); ctx.arc(0, 0, w, 0, TAU); ctx.restore()
    _c(ctx, (0.08, 0.05, 0.03), a); ctx.fill()


def _fan(ctx, hand, ang, open_k=1.0, s=1.0):
    spread = math.radians(10 + 95 * open_k)
    a = math.radians(ang)
    L, l0 = 22 * s, 6 * s
    base = math.atan2(math.cos(a), math.sin(a))
    a0, a1 = base - spread / 2, base + spread / 2
    hx, hy = hand
    ctx.move_to(hx + l0 * math.cos(a0), hy + l0 * math.sin(a0))
    ctx.arc(hx, hy, L, a0, a1); ctx.arc_negative(hx, hy, l0, a1, a0); ctx.close_path()
    path = ctx.copy_path()
    _c(ctx, (0.96, 0.90, 0.74)); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    ctx.move_to(hx, hy); ctx.arc(hx, hy, L + 1, a0, base - spread * 0.1); ctx.close_path()
    _c(ctx, (0.55, 0.42, 0.28), 0.35); ctx.fill()
    ctx.arc(hx, hy, L, a0, a1); ctx.set_line_width(3.5 * s); _c(ctx, ROBE); ctx.stroke()
    ctx.restore()
    for i in range(6):
        t = a0 + (a1 - a0) * i / 5
        ctx.move_to(hx, hy); ctx.line_to(hx + L * math.cos(t), hy + L * math.sin(t))
    ctx.set_line_width(0.6 * s); _c(ctx, (0.45, 0.30, 0.15)); ctx.stroke()
    ctx.append_path(path); ctx.set_line_width(1.3 * s); _c(ctx, OUTLINE); ctx.stroke()


BROWS = {"neutral": (0, 0), "angry": (2.2, -1.3), "determined": (1.3, -0.4), "sad": (-2.0, 1.0),
         "shout": (2.3, -1.5), "smile": (-0.6, -0.7), "fear": (-2.2, -1.2)}
EYE_OPEN = {"fear": 1.45, "smile": 0.5, "angry": 0.8, "sad": 0.7, "shout": 1.2, "determined": 0.8}
MOUTHS = {"X": (4.8, 0, 0, 0), "A": (4.6, 4.6, 1, 0), "E": (6.2, 2.2, 2, 0), "I": (6.8, 1.2, 2, 0),
          "O": (3.2, 3.8, 0, 1), "U": (2.0, 2.0, 0, 1), "F": (4.8, 1.3, 3, 0)}


def _face(ctx, skin, expr, mouth, ph, lw=1.5):
    _poly(ctx, [(-9, -4), (-3, -10), (-10, 4), (-8, 8)], HAIR, lw=lw)
    ear(ctx, -4.2, 2.2, 2.4, skin)   # 21/12 (P27): vòng tròn viền đen cạnh mắt trông như kính
    ctx.save(); ctx.scale(0.95, 1.08); ctx.arc(0, 0, 10, 0, TAU); ctx.restore()
    head = ctx.copy_path()
    _c(ctx, skin); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    ctx.arc(-8, 3, 10, 0, TAU); _c(ctx, shade(skin, 0.78), 0.85); ctx.fill()
    ctx.rectangle(-12, -8, 24, 4); _c(ctx, shade(skin, 0.55), 0.5); ctx.fill()
    ctx.arc(6, -2, 3.5, 0, TAU); _c(ctx, mix(skin, LIGHT, 0.4), 0.45); ctx.fill()
    ctx.arc(5, 3.5, 2.2, 0, TAU); _c(ctx, (0.85, 0.35, 0.30), 0.28); ctx.fill()
    ctx.restore()
    ctx.append_path(head); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    _poly(ctx, [(-6, -8), (2, -9.6), (-1, -6), (-3, 2), (-5, 1)], HAIR, outline=False)
    _poly(ctx, [(8.3, -2.5), (11.5, 2.3), (8.6, 3.1)], skin, lw=lw * 0.7)
    op = EYE_OPEN.get(expr, 1.0)
    if 0.47 < (ph * 2) % 1.0 < 0.53 and expr not in ("fear", "shout"):
        op = 0.12
    bi, bo = BROWS.get(expr, (0, 0))
    for ex, sc, inner, outer in ((1.0, 0.85, 2.8, -1.4), (6.0, 1.15, 4.0, 8.9)):
        ctx.save(); ctx.translate(ex, -1.0); ctx.scale(2.1 * sc, 1.5 * op * sc)
        ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _c(ctx, (0.97, 0.95, 0.90)); ctx.fill_preserve()
        ctx.set_line_width(lw * 0.42); _c(ctx, OUTLINE); ctx.stroke()
        if op > 0.3:
            pr = 1.25 * sc * min(1.0, op) * (0.75 if expr == "fear" else 1.0)
            _circle(ctx, ex + 0.6 * sc, -1.0, pr, (0.06, 0.04, 0.03), outline=False)
            _circle(ctx, ex + 1.0 * sc, -1.6, 0.38 * sc, (1, 1, 1), outline=False)
        _seg(ctx, (ex - 2.1 * sc, -1.0 - 1.2 * op * sc), (ex + 2.1 * sc, -1.3 - 1.2 * op * sc),
             0.6, OUTLINE, outline=False)
        # 21/12 (P27 T43): mi + mày dày dính thành dải đen như kính → mày mảnh, cao hơn mi
        _seg(ctx, (inner, -5.4 + bi), (outer, -5.7 + bo), 1.25 * sc + 0.15, HAIR, outline=False)
    if expr in ("angry", "shout", "determined"):
        _seg(ctx, (3.4, -4.8), (3.7, -2.8), 0.6, shade(skin, 0.5), outline=False)
    elif expr in ("sad", "fear"):
        _seg(ctx, (1, -7.0), (6, -7.2), 0.5, shade(skin, 0.55), outline=False)
    mx, my = 5.4, 6.0
    if expr == "shout" and mouth == "X":
        mouth = "A"
    w, h, teeth, rnd = MOUTHS.get(mouth, MOUTHS["X"])
    if expr == "shout":
        w, h = w * 1.2, h * 1.4
    corner = {"smile": -1.8, "sad": 1.3, "angry": 1.0, "fear": 0.8}.get(expr, 0.0)
    lip = (0.62, 0.28, 0.24)
    if h <= 0:
        ctx.move_to(mx - w / 2, my + corner)
        ctx.curve_to(mx - 1, my + 0.6 - corner * 0.6, mx + 1, my + 0.6 - corner * 0.6, mx + w / 2, my + corner)
        ctx.set_line_width(1.3); _c(ctx, (0.35, 0.12, 0.10)); ctx.stroke()
        _seg(ctx, (mx - 1.2, my + 1.6), (mx + 1.4, my + 1.6), 0.9, mix(lip, LIGHT, 0.3), outline=False)
    else:
        cy = my + h * 0.25
        ctx.save(); ctx.translate(mx, cy); ctx.scale(w / 2, h / 2); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        ov = ctx.copy_path()
        _c(ctx, (0.26, 0.05, 0.05)); ctx.fill_preserve()
        ctx.save(); ctx.clip()
        if teeth:
            ctx.rectangle(mx - w, cy - h / 2 - 1, 2 * w, h * 0.35 + 1); _c(ctx, (0.96, 0.94, 0.88)); ctx.fill()
        if teeth == 2:
            ctx.rectangle(mx - w, cy + h / 2 - h * 0.28, 2 * w, h); _c(ctx, (0.90, 0.88, 0.82)); ctx.fill()
        if mouth in ("A", "O") or expr == "shout":
            ctx.arc(mx + 0.3, cy + h / 2, w * 0.35, 0, TAU); _c(ctx, (0.78, 0.32, 0.32)); ctx.fill()
        ctx.restore()
        ctx.append_path(ov)
        ctx.set_line_width(2.0 if rnd else 0.9); _c(ctx, lip if rnd else OUTLINE); ctx.stroke()
        if rnd:
            ctx.append_path(ov); ctx.set_line_width(0.5); _c(ctx, OUTLINE); ctx.stroke()
        _seg(ctx, (mx - w * 0.3, cy + h / 2 + 0.9), (mx + w * 0.3, cy + h / 2 + 0.9), 0.9,
             mix(lip, LIGHT, 0.3), outline=False)
        if teeth == 3:
            _seg(ctx, (mx - w / 2, my + 1.0), (mx + w / 2, my + 1.0), 1.3, lip, outline=False)
    open_y = h * 0.5 if h > 0 else 0
    for sgn in (-1, 1):
        ctx.move_to(mx + sgn * 0.3, my - 1.7)
        ctx.curve_to(mx + sgn * 1.8, my - 2.1, mx + sgn * 2.8, my - 1.3, mx + sgn * 3.4, my + 0.5 + corner * 0.5)
    ctx.set_line_width(1.1); _c(ctx, HAIR); ctx.stroke()
    _poly(ctx, [(mx - 1.4, my + 2.6 + open_y), (mx + 1.6, my + 2.6 + open_y),
                (mx + 0.9, my + 7.0 + open_y * 0.6), (mx - 0.3, my + 6.7 + open_y * 0.6)], HAIR, outline=False)


def _cap(ctx, lw=1.5):
    black = (0.10, 0.09, 0.10)
    for sgn, x in ((-1, -9.8), (1, 9.4)):
        _poly(ctx, [(x, -5.5), (x + sgn * 6, -8.3), (x + sgn * 6, -6.0), (x, -3.6)], black, lw=lw * 0.8)
    ctx.move_to(-9.8, -3.6); ctx.curve_to(-11, -13, 9, -14, 9.6, -4.2); ctx.close_path()
    _c(ctx, black); ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    ctx.move_to(-7, -9); ctx.curve_to(-8, -18, 4, -19, 4, -9); ctx.close_path()
    _c(ctx, (0.16, 0.14, 0.16)); ctx.fill_preserve(); _c(ctx, OUTLINE); ctx.stroke()
    _seg(ctx, (-9.4, -4.8), (9.3, -5.2), 1.6, hex2rgb("#FFC107"), outline=False)
    ctx.arc(1, -14, 2.5, math.pi * 1.1, math.pi * 1.7)
    ctx.set_line_width(1.0); _c(ctx, (1, 1, 1), 0.35); ctx.stroke()


def _draw_full(ctx, kit, anim, ph, expr, mouth):
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    pants = (0.20, 0.13, 0.11)
    p = pose(anim, ph, "slash")
    s = math.sin(TAU * ph)
    if anim == "idle":
        p["armF"] = (58 + 6 * s, 75 + 8 * s); p["armB"] = (18 + 3 * s, 20)
    elif anim in ("walk", "run"):
        k = 14 if anim == "walk" else 26
        p["armF"] = (50 + k * s, 70 - 0.5 * k * s)
        p["armB"] = (12 - 1.6 * k * s, 25 + 0.8 * k)
    if not p["rot"]:
        _shadow(ctx, 30 if anim != "run" else 26)
    else:
        k = min(1.0, abs(p["rot"]) / 95.0)
        _shadow(ctx, 30 * (0.6 + 0.6 * k), -30 * k, 0.3)
        if anim in ("die", "dead"):  # quạt rơi xuống đất
            fx = 30 - 6 * k; fy = -60 * (1 - k) - 2
            _fan(ctx, (fx, fy), 90 + 200 * k, 0.4, 0.8)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 14)
    head = (head[0], head[1] + 0.6 * math.sin(TAU * ph - 0.8) * (anim in ("walk", "run")))

    def leg(lg, col):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _limb(ctx, hip, k, 10, col); _limb(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 4, f[1] - 4), (f[0] + 10, f[1] - 2), (f[0] + 11, f[1] + 2), (f[0] - 4, f[1] + 2)],
              (0.08, 0.06, 0.05), lw=1)
        return k

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _limb(ctx, sh, e, 9, col); _limb(ctx, e, h, 9, col)
        _seg(ctx, _pt(e, a[0] + a[1], 11), _pt(e, a[0] + a[1], 13), 10, shade(col, 0.9))
        _seg(ctx, _pt(e, a[0] + a[1], 12.6), _pt(e, a[0] + a[1], 13.2), 9, trim, outline=False)
        _circle(ctx, h[0], h[1], 3.4, skin, lw=1)
        return h, a[0] + a[1]

    hB, aB = arm(p["armB"], shade(ROBE, 0.68))
    if anim == "attack":
        from engine.rig import _weapon
        _weapon_if(ctx, "sword", hB, aB, kit, 0, ph)
    kB = leg(p["legB"], shade(pants, 0.8))
    kF = _pt(hip, p["legF"][0], 25)
    sway = (3 if anim == "walk" else 6 if anim == "run" else 1) * math.sin(TAU * ph + 1.2)
    hemF = (max(kF[0], kB[0]) + 10 + sway, hip[1] + 34)
    hemB = (min(kF[0], kB[0]) - 12 - (6 if anim == "run" else 0) + sway, hip[1] + 34 + 2 * s)
    hemM = ((hemF[0] + hemB[0]) / 2, hemF[1] + 3)
    _shaded(ctx, [(hip[0] - 13, hip[1] - 4), (hip[0] + 13, hip[1] - 4), hemF, hemM, hemB],
            shade(ROBE, 0.92), lw=1.6)
    _seg(ctx, hemB, hemM, 2, trim, outline=False); _seg(ctx, hemM, hemF, 2, trim, outline=False)
    if anim != "attack":
        a = _pt(hip, -60, 6); b = _pt(hip, -60, -32)
        _seg(ctx, b, a, 4, (0.30, 0.12, 0.08))
        _seg(ctx, b, _pt(b, -60, 4), 4, trim, outline=False)
        _seg(ctx, _pt(a, -60, -2), _pt(a, -60, -9), 3, (0.10, 0.07, 0.05))
    leg(p["legF"], pants)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 12 * n[0], hip[1] - 12 * n[1]), (hip[0] + 12 * n[0], hip[1] + 12 * n[1]),
             (sh[0] + 10 * n[0], sh[1] + 10 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])]
    _shaded(ctx, torso, ROBE)
    cm = mix(sh, hip, 0.5)
    _poly(ctx, [(sh[0] - 3 * n[0], sh[1] - 3 * n[1]), (sh[0] + 1 * n[0], sh[1] + 1 * n[1]),
                (cm[0] + 9 * n[0], cm[1] + 9 * n[1]), (cm[0] + 5 * n[0], cm[1] + 6 * n[1])], LINING, lw=0.8)
    _seg(ctx, (sh[0] + 6 * n[0], sh[1] + 6 * n[1]), (cm[0] + 4 * n[0], cm[1] + 4 * n[1]), 1.6, trim, outline=False)
    _poly(ctx, [(sh[0] - 11 * n[0], sh[1] - 2), (sh[0] + 9 * n[0], sh[1] - 3),
                (sh[0] + 10 * n[0] - 2 * n[1], sh[1] + 7), (sh[0] - 12 * n[0], sh[1] + 8)], armor, lw=1.4)
    _seg(ctx, (hip[0] - 12 * n[0], hip[1] - 3 - 12 * n[1]), (hip[0] + 12 * n[0], hip[1] - 3 + 12 * n[1]), 4, trim)
    _circle(ctx, hip[0] + 4, hip[1] - 3, 2.2, (0.3, 0.55, 0.35), lw=0.8)
    ctx.save(); ctx.translate(*head); ctx.rotate(math.radians(-lean * 0.4))
    _face(ctx, skin, expr if anim not in ("die", "dead") else "sad", mouth, ph, lw=1.5)
    _cap(ctx)
    ctx.restore()
    hF, aF = arm(p["armF"], ROBE)
    if anim not in ("die", "dead"):
        openk = 0.15 if anim in ("attack", "run") else (0.9 if anim == "idle" else 0.55)
        _fan(ctx, hF, aF + 160 + (12 * s if anim in ("idle", "walk") else 0), openk, 0.9)
    ctx.restore()


def _draw_bust(ctx, kit, ph, expr, mouth):
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    s = math.sin(TAU * ph)
    breath = 0.4 * s
    ctx.save()
    ctx.translate(0, breath + (0.6 * math.sin(TAU * ph * 4) if expr == "shout" else 0))
    ctx.scale(2.6, 2.6)
    # thân: vai tròn, dốc
    _shaded(ctx, [(-24, 30), (-23, 4), (-19, -4), (-12, -9), (12, -9), (19, -4), (22, 3), (24, 30)], ROBE, lw=0.9)
    _poly(ctx, [(-3.5, -15), (4.5, -15), (5, -8), (-4, -8)], shade(skin, 0.8), lw=0.8)
    _poly(ctx, [(-3.5, -13), (4.5, -13), (4.5, -10.5), (-3.5, -11.5)], shade(skin, 0.6), outline=False)
    _poly(ctx, [(-5, -9), (-1.5, -9), (12, 16), (8, 18)], LINING, lw=0.7)
    _poly(ctx, [(5, -9), (2, -9), (-1, -1), (1, 1)], LINING, lw=0.7)
    _seg(ctx, (-1.5, -9), (12, 16), 0.9, trim, outline=False)
    _poly(ctx, [(-1, -1), (12, 16), (10, 19), (-3, 3)], shade(ROBE, 0.6), outline=False)  # bóng vạt áo
    _poly(ctx, [(-23, 3), (-19, -4), (-12, -9), (-3, -9), (-7, 5)], armor, lw=0.8)
    _poly(ctx, [(22, 2), (19, -4), (12, -9), (5, -9), (9, 5)], mix(armor, LIGHT, 0.15), lw=0.8)
    for y in (-3, 1):
        _seg(ctx, (-19, y + 1), (-9, y - 2), 0.5, shade(armor, 0.6), outline=False)
    if expr in ("angry", "shout", "determined"):
        hand = (12 + 1.5 * s, 1 - 2.5 * abs(s)); fa, fk = 200 + 8 * s, 0.1
    elif expr in ("sad", "fear"):
        hand = (6, 15); fa, fk = 175, 0.25
    else:
        hand = (9 + 1.5 * s, 9 + 1.2 * s); fa, fk = 150 + 18 * s, 0.95
    elbow = (18.5, 19 + 0.5 * s)
    _limb(ctx, (17, -2), elbow, 7.5, ROBE)
    # ống tay áo rộng (kiểu triều phục), loe ở cổ tay
    dx, dy = hand[0] - elbow[0], hand[1] - elbow[1]
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    cuff = (elbow[0] + dx * 0.8, elbow[1] + dy * 0.8)
    _shaded(ctx, [(elbow[0] + nx * 3.5, elbow[1] + ny * 3.5), (cuff[0] + nx * 5.5, cuff[1] + ny * 5.5),
                  (cuff[0] - nx * 5.5, cuff[1] - ny * 5.5), (elbow[0] - nx * 3.5, elbow[1] - ny * 3.5)],
            ROBE, lw=0.8, rim=False)
    _seg(ctx, (cuff[0] + nx * 5.5, cuff[1] + ny * 5.5), (cuff[0] - nx * 5.5, cuff[1] - ny * 5.5), 1.0, trim, outline=False)
    _circle(ctx, hand[0], hand[1], 2.8, skin, lw=0.8)
    _fan(ctx, hand, fa, fk, 0.75)  # quạt vẽ sau tay → luôn nằm trước, không bị che
    tilt = {"sad": 6, "fear": -4, "angry": -3, "shout": -5, "smile": 2}.get(expr, 0) + 1.2 * s
    ctx.save(); ctx.translate(1, -22); ctx.rotate(math.radians(tilt))
    _face(ctx, skin, expr, mouth, ph, lw=0.9)
    _cap(ctx, lw=0.9)
    ctx.restore()
    ctx.restore()


def _draw_impl(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 = 1,8 m.
       view="bust": nửa người, gốc giữa ngực, đầu cao ~60 đơn vị."""
    kit = kit or {}
    ph = ph % 1.0
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _draw_bust(ctx, kit, ph, expr, mouth)
    else:
        _draw_full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", armed=True):
    """như _draw_impl; armed=False: cất vũ khí (cảnh trong nhà, đời thường)."""
    _ARMED[0] = bool(armed)
    try:
        return _draw_impl(ctx, kit, anim, ph, view, expr, mouth)
    finally:
        _ARMED[0] = True
