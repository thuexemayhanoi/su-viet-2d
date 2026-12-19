# -*- coding: utf-8 -*-
"""NV013 – Mã Viện, Phục Ba tướng quân (Đông Hán, năm 40–41).
Tướng già râu bạc dài, giáp vảy sắt đen viền đỏ, áo đỏ, mũ quan võ Hán có lông trĩ, kích, kiếm hông.
Ánh sáng chính: trên-phải (phía mặt); mặt tối đổ về lưng. Nét chi tiết gom path để vẽ nhanh."""
import math
from engine.rig import pose, _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV013", "ten": "Mã Viện", "height": 1.0}
TAU = math.tau
BEARD = (0.86, 0.85, 0.82)
BEARD_D = (0.62, 0.61, 0.60)
HAIR = (0.70, 0.69, 0.67)
IRON = (0.17, 0.17, 0.19)
MOUTH_IN = (0.30, 0.06, 0.06)


def _rgb(c):
    return tuple(max(0.0, min(1.0, v)) for v in c)


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=1.5, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    r = _rgb(rgb); ctx.set_source_rgba(r[0], r[1], r[2], a)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _lines(ctx, segs, w, rgb, a=1.0):
    """gom nhiều đoạn thẳng vào một path, stroke một lần."""
    for p, q in segs:
        ctx.move_to(*p); ctx.line_to(*q)
    r = _rgb(rgb); ctx.set_source_rgba(r[0], r[1], r[2], a)
    ctx.set_line_width(w); ctx.set_line_cap(1); ctx.stroke()


def _lit_poly(ctx, pts, rgb, lw=2.0):
    """mảng phẳng + mặt tối phía lưng (trái-dưới) + viền sáng phía phải."""
    _poly(ctx, pts, _rgb(rgb), lw=lw)
    a, b, c, d = pts
    ctx.move_to(*a); ctx.line_to(*mix(a, b, 0.4)); ctx.line_to(*mix(d, c, 0.3)); ctx.line_to(*d); ctx.close_path()
    ctx.set_source_rgba(0, 0, 0, 0.28); ctx.fill()
    _lines(ctx, [(mix(b, c, 0.08), mix(b, c, 0.92))], 1.4, shade(rgb, 2.6))


def _curve(ctx, p0, p1, p2, w, rgb):
    ctx.move_to(*p0); ctx.curve_to(p1[0], p1[1], p1[0], p1[1], *p2)
    ctx.set_line_width(w); ctx.set_source_rgb(*_rgb(rgb)); ctx.stroke()


# (độ mở, độ rộng)
_VIS = {"X": (0.0, 4.4), "A": (5.0, 4.6), "E": (2.4, 6.0), "I": (1.2, 6.2),
        "O": (4.2, 3.0), "U": (2.4, 2.0), "F": (1.0, 4.6)}
MX, MY = 6.0, 6.6


def _open(expr, mouth):
    op, w = _VIS.get(mouth, _VIS["X"])
    if expr == "shout":
        op = op * 1.3 + 2.2; w = max(w, 4.6)
    elif expr == "fear":
        op += 0.9
    return op, w


def _mouth(ctx, expr, mouth):
    mx, my = MX, MY
    op, w = _open(expr, mouth)
    cv = {"smile": -1.4, "sad": 1.5, "angry": 1.0, "fear": 0.8, "determined": 0.5}.get(expr, 0.0)
    _ell(ctx, mx, my + op * 0.4, w / 2 + 1.4, op / 2 + 1.5, (0.80, 0.58, 0.46), outline=False)
    if op < 0.3:
        ctx.move_to(mx - w / 2, my + cv * 0.7)
        ctx.curve_to(mx - w / 4, my - cv * 0.5, mx + w / 4, my - cv * 0.5, mx + w / 2, my + cv * 0.7)
        ctx.set_line_width(1.0); ctx.set_source_rgb(0.28, 0.08, 0.06); ctx.stroke()
        return
    _ell(ctx, mx, my + op * 0.4, w / 2, op / 2 + 0.25, MOUTH_IN, lw=0.7)
    if mouth in ("A", "E", "I", "F") or expr == "shout":
        _poly(ctx, [(mx - w / 2 + 0.5, my - 0.1), (mx + w / 2 - 0.5, my - 0.1),
                    (mx + w / 2 - 0.7, my + min(1.1, op * 0.3)), (mx - w / 2 + 0.7, my + min(1.1, op * 0.3))],
              (0.95, 0.93, 0.86), outline=False)
    if mouth in ("A", "O") or expr == "shout":
        _ell(ctx, mx, my + op * 0.7, w / 3, op / 5 + 0.15, (0.80, 0.34, 0.34), outline=False)
    if mouth in ("O", "U"):
        ctx.save(); ctx.translate(mx, my + op * 0.4); ctx.scale(w / 2 + 0.6, op / 2 + 0.8)
        ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        ctx.set_line_width(1.1); ctx.set_source_rgb(0.55, 0.26, 0.22); ctx.stroke()


def _head(ctx, cx, cy, s, kit, expr="neutral", mouth="X", tilt=0.0, sway=0.0):
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    trim = hex2rgb(kit.get("mau_vien", "#D32F2F"))
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(math.radians(tilt)); ctx.scale(s, s)
    lw = 1.6 / max(1.0, s * 0.55)
    _ell(ctx, -3.2, -0.5, 8.6, 9.6, HAIR, lw=lw)
    _ell(ctx, -6.5, -9.5, 3.4, 3.0, HAIR, lw=lw)
    _ell(ctx, 1.0, 0.3, 9.0, 10.3, skin, lw=lw)
    ctx.save(); ctx.translate(1.0, 0.3); ctx.scale(9.0, 10.3); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.save(); ctx.clip()
    _ell(ctx, -7.0, 2.5, 9.0, 12.0, shade(skin, 0.68), outline=False, a=0.75)
    _ell(ctx, 6.0, -4.0, 3.0, 2.0, (1, 0.95, 0.85), outline=False, a=0.28)
    ctx.restore()
    _poly(ctx, [(-7.5, -7), (-1, -9.5), (-2.5, -2), (-7.5, 2)], HAIR, lw=lw * 0.6)
    _ell(ctx, -2.2, 1.2, 2.0, 2.8, shade(skin, 0.85), lw=lw * 0.6)
    _poly(ctx, [(8.3, -2.6), (11.8, 3.0), (10.6, 4.1), (8.4, 3.8)], skin, lw=lw * 0.6)
    _lines(ctx, [((2.2, -0.3), (0.9, 0.7)), ((2.4, 0.6), (1.3, 1.6)),
                 ((2.5, -6.8), (6.5, -7.3)), ((3.0, -8.2), (6.2, -8.5))], 0.45, shade(skin, 0.62))
    ey = -1.2
    if expr == "smile":
        ctx.arc(5.2, ey + 0.8, 1.8, math.pi * 1.1, math.pi * 1.9)
        ctx.set_line_width(0.9); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    else:
        h = {"fear": 2.0, "shout": 1.7, "angry": 0.95, "determined": 1.05, "sad": 1.05}.get(expr, 1.35)
        _ell(ctx, 5.2, ey, 2.2, h, (0.96, 0.94, 0.88), lw=0.55)
        _circle(ctx, 5.9, ey + 0.1, 0.7 if expr == "fear" else 1.0, (0.08, 0.05, 0.03), outline=False)
        _circle(ctx, 6.25, ey - 0.3, 0.3, (1, 1, 1), outline=False)
        _lines(ctx, [((3.0, ey - h + 0.2), (7.4, ey - h + 0.1))], 0.8, OUTLINE)
        if expr in ("fear", "shout"):
            _lines(ctx, [((3.4, ey + h + 0.4), (6.8, ey + h + 0.3))], 0.4, shade(skin, 0.6))
    br = {"angry": ((2.0, -5.8), (7.8, -3.1)), "determined": ((2.0, -5.1), (7.8, -3.8)),
          "sad": ((2.0, -3.6), (7.6, -6.3)), "fear": ((2.0, -6.0), (7.6, -7.0)),
          "shout": ((2.0, -6.2), (7.8, -3.2)), "smile": ((2.0, -4.8), (7.6, -5.5))}.get(expr, ((2.0, -4.6), (7.6, -4.8)))
    _lines(ctx, [br], 2.1, BEARD)
    if expr in ("angry", "shout", "determined"):
        _lines(ctx, [((8.0, -4.6), (8.4, -2.8))], 0.5, shade(skin, 0.6))
    op, _w = _open(expr, mouth)
    jaw = op * 0.85 + 0.6
    b = sway
    t0 = MY + jaw + 1.4
    _poly(ctx, [(0.0, 3.0), (2.6, t0 - 1.0), (9.8, t0 - 0.4), (9.2, t0 + 5.5), (6.4 + b, 24.0 + jaw),
                (3.6 + b, 26.5 + jaw), (1.8 + b * 0.7, 20.0), (-1.6, 10.0)], BEARD, lw=lw * 0.7)
    _poly(ctx, [(-1.6, 10.0), (1.8 + b * 0.7, 20.0), (3.6 + b, 26.5 + jaw), (1.0, 15.0)], BEARD_D, outline=False)
    for i in range(4):
        x0 = 2.6 + i * 1.7
        ctx.move_to(x0, t0 + 1.0)
        ctx.curve_to(x0 + 0.4, t0 + 6, x0 + 0.4, t0 + 6, x0 - 1.5 + b, 22.0 - i + jaw)
    ctx.set_line_width(0.45); ctx.set_source_rgb(*BEARD_D); ctx.stroke()
    _mouth(ctx, expr, mouth)
    # ria mép: vén lên hai bên, không che khóe miệng
    _curve(ctx, (9.4, 4.4), (6.0, 4.3), (2.4, 7.2 + jaw * 0.5), 1.4, BEARD)
    _curve(ctx, (9.4, 4.4), (10.8, 5.0), (11.0, 7.6 + jaw * 0.5), 1.3, BEARD)
    # mũ quan võ Hán + lông trĩ
    _poly(ctx, [(-7.5, -7.5), (5.5, -9.8), (3.5, -16.5), (-8.8, -14.2)], (0.07, 0.07, 0.08), lw=lw)
    _poly(ctx, [(-7.0, -14.6), (2.0, -16.2), (3.5, -16.5), (-6.0, -12.7)], (0.30, 0.30, 0.34), outline=False)
    _lines(ctx, [((-7.6, -8.2), (5.4, -10.4))], 1.2, trim)
    for k, (dx, ln) in enumerate(((-5.0, 15.0), (-2.4, 13.0))):
        base = (dx, -15.6 + k * 0.4)
        tip = (dx - 6.0 - k * 2 + sway * 0.5, -15.6 - ln)
        _curve(ctx, base, (dx + 1.5, -15.6 - ln * 0.6), tip, 1.9, (0.18, 0.14, 0.10))
        _curve(ctx, base, (dx + 1.5, -15.6 - ln * 0.6), tip, 0.6, (0.55, 0.45, 0.30))
    _lines(ctx, [((-1.8, -8.0), (-0.6, 5.0))], 0.6, trim)
    ctx.restore()


def _ji(ctx, hand, ang, trim):
    f = (math.sin(math.radians(ang)), math.cos(math.radians(ang)))
    n = (-f[1], f[0])
    back = (hand[0] - f[0] * 48, hand[1] - f[1] * 48)
    tip = (hand[0] + f[0] * 92, hand[1] + f[1] * 92)
    _seg(ctx, back, tip, 3.2, (0.32, 0.18, 0.10))
    steel = (0.70, 0.71, 0.74)
    _poly(ctx, [(tip[0] + f[0] * 17, tip[1] + f[1] * 17), (tip[0] + n[0] * 3.5, tip[1] + n[1] * 3.5),
                (tip[0] - n[0] * 3.5, tip[1] - n[1] * 3.5)], steel, lw=1.2)
    c = (tip[0] - f[0] * 5, tip[1] - f[1] * 5)
    _poly(ctx, [(c[0] + n[0] * 2, c[1] + n[1] * 2), (c[0] + n[0] * 15 + f[0] * 3, c[1] + n[1] * 15 + f[1] * 3),
                (c[0] + n[0] * 14 - f[0] * 2, c[1] + n[1] * 14 - f[1] * 2), (c[0] - f[0] * 5, c[1] - f[1] * 5)], steel, lw=1.2)
    t = (tip[0] - f[0] * 10, tip[1] - f[1] * 10)
    _lines(ctx, [(t, (t[0] - n[0] * 3 + k, t[1] + 9)) for k in (-3, 0, 3)], 1.6, trim)


def _sword_at_hip(ctx, hip, trim):
    a, b = (hip[0] - 6, hip[1] + 2), (hip[0] - 30, hip[1] + 20)
    _seg(ctx, a, b, 4, (0.12, 0.10, 0.10))
    _seg(ctx, (a[0] + 2, a[1] - 1.5), (a[0] + 10, a[1] - 7), 2.5, (0.45, 0.30, 0.15))
    _lines(ctx, [(b, (b[0] - 2, b[1] + 1.5))], 4.4, trim)


def _scales(ctx, quad, rows, cols):
    """vảy giáp: hàng ngang sáng + vạch dọc tối, mỗi màu một lần stroke."""
    a, b, c, d = quad          # hông trái, hông phải, vai phải, vai trái
    hz, vt = [], []
    for i in range(1, rows):
        p = mix(a, d, i / rows); q = mix(b, c, i / rows)
        hz.append((p, q))
        p2 = mix(a, d, (i + 1) / rows); q2 = mix(b, c, (i + 1) / rows)
        for j in range(1, cols):
            t = (j + 0.5 * (i % 2)) / cols
            if t < 1:
                vt.append((mix(p, q, t), mix(p2, q2, t)))
    _lines(ctx, hz, 0.9, (0.42, 0.42, 0.46))
    _lines(ctx, vt, 0.6, (0.05, 0.05, 0.06))


def _full(ctx, kit, anim, ph, expr, mouth):
    trim = hex2rgb(kit.get("mau_vien", "#D32F2F"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    robe = shade(trim, 0.78)
    armor = mix(IRON, hex2rgb(kit.get("mau_giap", "#424242")), 0.3)
    p = pose(anim, ph, "thrust")
    falling = anim in ("die", "dead")
    fall = 1.0 if anim == "dead" else (min(1.0, ph * 1.3) if anim == "die" else 0.0)
    _ell(ctx, -6 - 34 * fall, 1, 30 + 30 * fall, 5, (0, 0, 0), outline=False, a=0.28)
    if falling and fall > 0.35:
        k = (fall - 0.35) / 0.65
        _ji(ctx, (34 - 14 * k, -4 - 30 * (1 - k)), 90 + 25 * (1 - k), trim)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, -15 * fall); ctx.rotate(math.radians(p["rot"]))
    breath = 0.0
    if anim == "idle":
        breath = math.sin(TAU * ph)
        p["armB"] = (24 + breath * 3, 66); p["armF"] = (18 - breath * 3, 42)
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30 + breath * 0.8 + (1.2 * abs(math.sin(TAU * ph)) if anim in ("walk", "run") else 0))
    hc = _pt(sh, 180 + lean, 13)
    flut = math.sin(TAU * ph) * (9 if anim == "run" else 6 if anim == "walk" else 2)

    def leg(lg, dark):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 10, shade(robe, 0.55 if dark else 0.75))
        _seg(ctx, k, f, 9, shade(IRON, 0.8 if dark else 1.1))
        _poly(ctx, [(f[0] - 4, f[1] - 4), (f[0] + 10, f[1] - 2), (f[0] + 10, f[1] + 2), (f[0] - 4, f[1] + 2)],
              (0.09, 0.07, 0.06), lw=1)

    def arm(a, front):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        k = 1.0 if front else 0.7
        _seg(ctx, sh, e, 8, _rgb(shade(robe, k))); _seg(ctx, e, h, 7, _rgb(shade(robe, k * 0.92)))
        _seg(ctx, mix(e, h, 0.7), h, 7.5, _rgb(shade(armor, k + 0.3)))
        _circle(ctx, h[0], h[1], 3.4, _rgb(shade(skin, k)), lw=1)
        _ell(ctx, sh[0] + (1 if front else -2), sh[1] + 3, 8, 6, shade(armor, k + 0.25), lw=1.4)
        return h, a[0] + a[1]

    _poly(ctx, [(sh[0] - 4, sh[1] - 2), (sh[0] + 3, sh[1]), (hip[0] - 12, hip[1] + 40 + flut * 0.3),
                (hip[0] - 32 - flut, hip[1] + 34)], _rgb(shade(trim, 0.6)))
    hB, aB = arm(p["armB"], False)
    if not falling or fall <= 0.35:
        jang = 168 + breath * 3 if anim in ("idle", "walk", "run") else aB - 8
        _ji(ctx, hB, jang, trim)
    leg(p["legB"], True)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 12 * n[0], hip[1] - 12 * n[1]), (hip[0] + 12 * n[0], hip[1] + 12 * n[1]),
             (sh[0] + 10 * n[0], sh[1] + 10 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])]
    _lit_poly(ctx, torso, armor)
    _scales(ctx, torso, 6, 5)
    _lines(ctx, [(torso[3], torso[2]), (torso[2], mix(torso[2], torso[1], 0.35))], 2.6, trim)
    _poly(ctx, [(hip[0] - 15, hip[1] + 2), (hip[0] + 15, hip[1] + 2), (hip[0] + 16, hip[1] + 24),
                (hip[0] - 17, hip[1] + 24)], robe, lw=1.5)
    _lit_poly(ctx, [(hip[0] - 14, hip[1] - 2), (hip[0] + 14, hip[1] - 2), (hip[0] + 16, hip[1] + 15),
                    (hip[0] - 16, hip[1] + 15)], armor, lw=1.5)
    _lines(ctx, [((hip[0] - 14, hip[1] + 14.5), (hip[0] + 16, hip[1] + 14.5))], 2, trim)
    _seg(ctx, (hip[0] - 13, hip[1] - 1), (hip[0] + 13, hip[1] - 1), 3.2, (0.30, 0.18, 0.08))
    _circle(ctx, hip[0] + 6, hip[1] - 1, 2, (0.85, 0.70, 0.30), lw=0.8)
    leg(p["legF"], False)
    _sword_at_hip(ctx, hip, trim)
    _seg(ctx, sh, _pt(sh, 180 + lean, 6), 7, _rgb(shade(skin, 0.8)))
    tilt = lean * 0.5 + {"sad": 8, "shout": -6, "angry": 3}.get(expr, 0) + breath * 1.5
    _head(ctx, hc[0], hc[1] - 1, 1.0, kit, expr, mouth, tilt, sway=-flut * 0.3)
    arm(p["armF"], True)
    ctx.restore()


def _bust(ctx, kit, ph, expr, mouth):
    trim = hex2rgb(kit.get("mau_vien", "#D32F2F"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    armor = mix(IRON, hex2rgb(kit.get("mau_giap", "#424242")), 0.3)
    br = math.sin(TAU * ph) * 1.2
    lift = {"fear": -5, "angry": -2, "shout": -4, "sad": 4}.get(expr, 0)
    fwd = {"angry": 5, "shout": 6, "determined": 2, "fear": -5, "sad": 1}.get(expr, 0)
    ctx.save(); ctx.translate(0, br)
    _poly(ctx, [(-44, -24 + lift), (30, -30 + lift), (40, 60), (-56, 60)], _rgb(shade(trim, 0.55)), lw=2.5)
    _poly(ctx, [(-6 + fwd, -50), (12 + fwd, -50), (14, -22), (-8, -22)], skin)
    _ell(ctx, 3 + fwd * 0.6, -36, 10, 9, (0, 0, 0), outline=False, a=0.3)
    body = [(-48, 60), (44, 60), (36, -26 + lift), (-42, -22 + lift)]
    _lit_poly(ctx, body, armor, lw=2.5)
    _scales(ctx, body, 7, 9)
    _poly(ctx, [(-10, -24 + lift), (16, -26 + lift), (6, -4)], trim, lw=1.5)
    _poly(ctx, [(-6, -24 + lift), (12, -25 + lift), (4, -12)], skin, outline=False)
    _lines(ctx, [((-42, -22 + lift), (36, -26 + lift))], 4, trim)
    _ell(ctx, -36, -16 + lift, 18, 13, shade(armor, 1.3), lw=2)
    _ell(ctx, 32, -20 + lift, 16, 12, shade(armor, 1.9), lw=2)
    _lines(ctx, [((-52, -8 + lift), (-20, -8 + lift)), ((18, -12 + lift), (46, -12 + lift))], 2.5, trim)
    tilt = {"sad": 10, "shout": -8, "angry": 4, "fear": -4, "determined": 2}.get(expr, 0) + br * 0.6
    _head(ctx, 2 + fwd, -78 + lift * 0.5, 2.6, kit, expr, mouth, tilt, sway=br * 0.4)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 đơn vị = 1,8 m.
       view="bust": nửa người, gốc ở giữa ngực, đầu cao ~60 đơn vị."""
    kit = kit or {}
    ph = ph % 1.0
    ctx.save()
    ctx.set_line_join(1)
    try:
        if view == "bust":
            _bust(ctx, kit, ph, expr, mouth)
        else:
            if anim == "attack" and expr == "neutral":
                expr = "shout" if ph < 0.55 else "angry"
                if mouth == "X" and ph < 0.55:
                    mouth = "A"
            elif anim in ("die", "dead"):
                expr = "fear" if anim == "die" else "sad"
                mouth = "O" if anim == "die" else "X"
            _full(ctx, kit, anim, ph, expr, mouth)
    finally:
        ctx.restore()
