# -*- coding: utf-8 -*-
"""NV090 - Trần Thánh Tông (Thái thượng hoàng, 1282-1284). Trung niên, hiền; áo bào đỏ son, mũ đen cánh ngắn, kiếm."""
import math
import cairo
try:
    from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose
except Exception:
    OUTLINE = (0.10, 0.07, 0.05)
    def hex2rgb(h):
        h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    def shade(c, k): return tuple(max(0, min(1, v * k)) for v in c)
    def mix(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))
    def _pt(o, a, l):
        r = math.radians(a); return (o[0] + l * math.sin(r), o[1] + l * math.cos(r))
    def _seg(ctx, p, q, w, rgb, outline=True):
        ctx.set_line_cap(1)
        if outline:
            ctx.set_line_width(w + 3); ctx.set_source_rgb(*OUTLINE); ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()
        ctx.set_line_width(w); ctx.set_source_rgb(*rgb); ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()
    def _poly(ctx, pts, rgb, outline=True, lw=2.0):
        ctx.move_to(*pts[0]); [ctx.line_to(*p) for p in pts[1:]]; ctx.close_path(); ctx.set_source_rgb(*rgb)
        if outline:
            ctx.fill_preserve(); ctx.set_line_width(lw); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
        else:
            ctx.fill()
    def _circle(ctx, x, y, r, rgb, outline=True, lw=2.0):
        ctx.arc(x, y, r, 0, math.tau); ctx.set_source_rgb(*rgb)
        if outline:
            ctx.fill_preserve(); ctx.set_line_width(lw); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
        else:
            ctx.fill()
    def pose(anim, ph, attack="slash"):
        s = math.sin(math.tau * ph)
        return dict(lean=0, bob=0.8 * s, legF=(0, 4), legB=(0, 4), armF=(12, 30), armB=(30, 55), rot=0, sit=False)

META = {"id": "NV090", "ten": "Trần Thánh Tông", "height": 1.0}
TAU = math.tau
ROBE = hex2rgb("#B03A2E")
GOLD = (0.93, 0.74, 0.22)
CAP = (0.09, 0.08, 0.08)
HAIR = (0.12, 0.10, 0.09)
GRAY = (0.58, 0.56, 0.53)
WHITE_IN = (0.93, 0.90, 0.82)
STEEL = (0.80, 0.82, 0.86)
SKIN = (0.80, 0.58, 0.40)
SHD = (0.35, 0.16, 0.08)
LIGHT = (1.0, 0.93, 0.78)


def _src(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _gfill(ctx, rgb, x0, x1, lw=2.0, y0=0.0, y1=0.0):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    g.add_color_stop_rgb(0, *shade(rgb, 0.58))
    g.add_color_stop_rgb(0.55, *rgb)
    g.add_color_stop_rgb(1, *mix(rgb, LIGHT, 0.22))
    ctx.set_source(g); ctx.fill_preserve()
    ctx.set_line_width(lw); _src(ctx, OUTLINE); ctx.stroke()


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _brows(expr):
    return {"angry": (3.0, 0.4), "determined": (1.8, 0.1), "sad": (-2.4, -0.8),
            "fear": (-2.6, -1.8), "shout": (2.6, -0.3), "smile": (-0.6, -0.6)}.get(expr, (0.3, 0))


MOUTH = {"X": (4.6, 0), "A": (4.6, 5.2), "E": (6.0, 2.6), "I": (5.6, 1.5),
         "O": (3.4, 4.4), "U": (2.4, 2.6), "F": (4.6, 1.3)}


def _mouth(ctx, mx, my, mouth, expr, lw):
    lip = (0.55, 0.30, 0.24)
    m = mouth if mouth in MOUTH else "X"
    if expr == "shout" and m == "X":
        m = "A"
    if expr == "fear" and m == "X":
        m = "E"
    w, h = MOUTH[m]
    if expr == "shout":
        h *= 1.3; w *= 1.1
    if h <= 0:
        c = {"smile": -1.8, "sad": 1.6, "angry": 1.0, "determined": 0.6}.get(expr, -0.3)
        ctx.move_to(mx - w / 2, my + c * 0.6)
        ctx.curve_to(mx - w / 6, my - c * 0.4, mx + w / 6, my - c * 0.4, mx + w / 2, my + c * 0.6)
        ctx.set_line_width(lw * 0.9); _src(ctx, OUTLINE); ctx.stroke()
        return 0.0
    cy = my + h / 2 - 0.4
    ctx.save(); ctx.translate(mx, cy); ctx.scale(w / 2, h / 2); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _src(ctx, (0.22, 0.10, 0.07)); ctx.fill_preserve()   # lòng miệng nâu sẫm, không đỏ máu
    ctx.set_line_width(lw * 0.7); _src(ctx, OUTLINE); ctx.stroke()
    ctx.save(); ctx.translate(mx, cy); ctx.scale(w / 2, h / 2); ctx.arc(0, 0, 0.95, 0, TAU); ctx.restore()
    ctx.save(); ctx.clip()
    if m in ("A", "E", "I", "F"):
        ctx.rectangle(mx - w / 2, my - 1, w, 1.0 + (0.9 if m in ("A", "E") else 0.6))
        _src(ctx, (0.98, 0.96, 0.92)); ctx.fill()
    if m in ("A", "O", "E"):
        ctx.arc(mx, my + h, w * 0.32, 0, TAU); _src(ctx, (0.78, 0.45, 0.40)); ctx.fill()
    ctx.restore()
    if m in ("U", "O"):
        ctx.save(); ctx.translate(mx, cy); ctx.scale(w / 2 + 0.7, h / 2 + 0.7); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        ctx.set_line_width(lw * 0.9); _src(ctx, lip); ctx.stroke()
    return h


def _face_path(ctx, jaw):
    ctx.move_to(-8.5, -4)
    ctx.curve_to(-9.5, -12, 8, -13, 9.2, -4)
    ctx.curve_to(10.2, 2, 10, 8 + jaw, 7.5, 11.5 + jaw)
    ctx.curve_to(4.5, 14.5 + jaw, -1.5, 13.5, -5, 9)
    ctx.curve_to(-8.5, 5, -8.8, 0, -8.5, -4); ctx.close_path()


def draw_head(ctx, x, y, s, expr="neutral", mouth="X", blink=False, tilt=0.0):
    lw = 1.5 / max(1.0, s * 0.6)
    m = mouth if mouth in MOUTH else "X"
    jaw = min(2.2, MOUTH[m][1] * 0.4) + (1.2 if expr == "shout" else 0)
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(math.radians(tilt))
    _poly(ctx, [(-9.5, -4), (-4, -9), (-3, 4), (-8.5, 7)], HAIR, lw=lw)
    _face_path(ctx, jaw); _gfill(ctx, SKIN, -9, 10, lw)
    ctx.save(); _face_path(ctx, jaw); ctx.clip()
    ctx.arc(-10, 3, 8.5, 0, TAU); _src(ctx, SHD, 0.34); ctx.fill()
    ctx.arc(3, 18 + jaw, 6.5, 0, TAU); _src(ctx, SHD, 0.25); ctx.fill()
    ctx.rectangle(-10, -6.5, 21, 2.4); _src(ctx, SHD, 0.30); ctx.fill()
    ctx.arc(8.0, -1, 2.4, 0, TAU); _src(ctx, LIGHT, 0.25); ctx.fill()
    ctx.restore()
    _poly(ctx, [(-7, -5), (-2.5, -5.5), (-3.5, 0), (-6.5, 1)], HAIR, outline=False)
    ctx.move_to(-6, -4); ctx.line_to(-4.5, 0); ctx.set_line_width(0.6); _src(ctx, GRAY); ctx.stroke()
    ctx.save(); ctx.translate(-4.2, 3.0); ctx.scale(1.6, 2.3); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _src(ctx, shade(SKIN, 0.85)); ctx.fill_preserve(); ctx.set_line_width(lw * 0.5); _src(ctx, OUTLINE); ctx.stroke()
    # mắt to, mí nằm đúng mép trên tròng
    ex, ey = 4.7, -1.4
    wide = {"fear": 1.4, "shout": 1.2, "angry": 1.0, "sad": 0.8, "determined": 0.85}.get(expr, 1.0)
    if blink or expr == "smile":
        up = 1.5 if expr == "smile" else -0.6
        ctx.move_to(ex - 2.5, ey); ctx.curve_to(ex - 1, ey - up, ex + 1, ey - up, ex + 2.5, ey)
        ctx.set_line_width(1.0); _src(ctx, OUTLINE); ctx.stroke()
    else:
        rx, ry = 2.6, 2.0 * wide
        ctx.save(); ctx.translate(ex, ey); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _src(ctx, (0.98, 0.96, 0.92)); ctx.fill_preserve(); ctx.set_line_width(0.45); _src(ctx, OUTLINE); ctx.stroke()
        pr = 0.85 if expr == "fear" else 1.35
        px = ex + (0.6 if expr != "sad" else 0.2); py = ey + (0.4 if expr == "sad" else 0.1)
        _circle(ctx, px, py, pr, (0.16, 0.09, 0.05), outline=False)
        _circle(ctx, px + 0.45, py - 0.5, 0.42, (1, 1, 1), outline=False)
        drop = 0.7 if expr in ("sad", "determined", "angry") else 0.0
        if drop:   # mí trên phủ xuống một phần
            ctx.rectangle(ex - rx - 0.3, ey - ry - 0.5, 2 * rx + 0.6, drop + 0.5); _src(ctx, SKIN); ctx.fill()
        top = ey - ry + drop
        ctx.move_to(ex - rx - 0.3, ey - 0.1); ctx.curve_to(ex - 1.2, top - 0.6, ex + 1.2, top - 0.6, ex + rx + 0.3, ey)
        ctx.set_line_width(0.9); _src(ctx, OUTLINE); ctx.stroke()
        ctx.move_to(ex - rx + 0.6, ey + ry * 0.8); ctx.curve_to(ex - 0.5, ey + ry + 0.3, ex + 1, ey + ry + 0.3, ex + rx, ey + 0.4)
        ctx.set_line_width(0.35); _src(ctx, shade(SKIN, 0.55)); ctx.stroke()
    k, up = _brows(expr)
    by = ey - 3.8 + up
    ctx.move_to(ex - 2.8, by - 0.25 * k); ctx.curve_to(ex - 1, by - 1.0, ex + 0.8, by - 0.8 + 0.3 * k, ex + 2.8, by + 0.5 * k)
    ctx.set_line_width(1.5); _src(ctx, HAIR); ctx.stroke()
    if expr in ("angry", "determined", "shout"):
        ctx.move_to(ex + 3.0, by + 0.7); ctx.line_to(ex + 3.3, by + 2.2)
        ctx.set_line_width(0.45); _src(ctx, shade(SKIN, 0.55)); ctx.stroke()
    if expr in ("sad", "fear"):
        ctx.move_to(ex + 2.6, by - 1.6); ctx.line_to(ex + 3.4, by - 1.0)
        ctx.set_line_width(0.4); _src(ctx, shade(SKIN, 0.6)); ctx.stroke()
    # mũi
    ctx.move_to(8.6, -0.6); ctx.curve_to(10.7, 2.2, 11.3, 3.6, 9.2, 4.3)
    ctx.set_line_width(0.8); _src(ctx, OUTLINE); ctx.stroke()
    ctx.arc(8.6, 4.7, 1.1, 0, TAU); _src(ctx, SHD, 0.25); ctx.fill()
    ctx.move_to(7.6, 3.8); ctx.curve_to(6.3, 5.3, 6.0, 6.8, 6.3, 7.6)
    ctx.set_line_width(0.4); _src(ctx, shade(SKIN, 0.62)); ctx.stroke()
    if expr == "smile":
        ctx.arc(3.8, 3.4, 1.7, 0, TAU); _src(ctx, (0.9, 0.4, 0.35), 0.3); ctx.fill()
    mh = _mouth(ctx, 7.1, 8.3, mouth, expr, lw)
    # ria mép mảnh, chòm râu đặt dưới miệng (không chạm lòng miệng)
    ctx.move_to(4.6, 7.0); ctx.curve_to(5.6, 5.5, 8.5, 5.3, 10.0, 6.2)
    ctx.curve_to(9.4, 6.7, 8.2, 6.5, 7.2, 6.7); ctx.curve_to(6.0, 6.8, 5.2, 7.2, 4.6, 7.0)
    _src(ctx, HAIR); ctx.fill()
    gy = max(11.2 + jaw, 8.3 + mh + 1.4)
    _poly(ctx, [(5.3, gy - 0.4), (8.4, gy - 0.6), (7.4, gy + 4.4), (6.3, gy + 5.2)], HAIR, outline=False)
    ctx.move_to(6.7, gy + 0.4); ctx.line_to(6.8, gy + 4); ctx.set_line_width(0.5); _src(ctx, GRAY); ctx.stroke()
    # mũ ô sa đen viền vàng, cánh ngắn có chân nối
    for dy in (-12.5, -9.5):
        _poly(ctx, [(-6, dy + 0.3), (-15, dy - 1.4), (-15.4, dy + 0.6), (-6, dy + 1.8)], CAP, lw=lw * 0.7)
    ctx.move_to(-9.6, -3.5); ctx.curve_to(-10.5, -15, 8.5, -16.5, 9.6, -5.0); ctx.line_to(9.0, -3.8)
    ctx.curve_to(3, -6.5, -4, -6.0, -9.6, -3.5); ctx.close_path()
    _gfill(ctx, CAP, -10, 10, lw)
    _poly(ctx, [(-5, -11.5), (4, -12.8), (4.5, -17), (-4.5, -16.5)], shade(CAP, 1.5), lw=lw)
    ctx.move_to(-9.4, -4.2); ctx.curve_to(-4, -6.6, 3, -7.2, 9.1, -4.6)
    ctx.set_line_width(1.1); _src(ctx, GOLD); ctx.stroke()
    ctx.move_to(2, -13.5); ctx.curve_to(5, -13, 7.5, -10, 8.2, -7)
    ctx.set_line_width(0.6); _src(ctx, (1, 1, 1), 0.35); ctx.stroke()
    _circle(ctx, 0.2, -12, 1.2, GOLD, outline=False)
    ctx.restore()


def _sword(ctx, hand, ang, drawn=True):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    if drawn:
        tip = (hand[0] + d[0] * 46, hand[1] + d[1] * 46)
        b0 = (hand[0] + d[0] * 5, hand[1] + d[1] * 5)
        _poly(ctx, [(b0[0] + n[0] * 2, b0[1] + n[1] * 2), (tip[0] - d[0] * 4 + n[0] * 1.6, tip[1] - d[1] * 4 + n[1] * 1.6),
                    tip, (tip[0] - d[0] * 4 - n[0] * 1.6, tip[1] - d[1] * 4 - n[1] * 1.6),
                    (b0[0] - n[0] * 2, b0[1] - n[1] * 2)], STEEL, lw=1.2)
        _seg(ctx, b0, (tip[0] - d[0] * 6, tip[1] - d[1] * 6), 0.7, (1, 1, 1), outline=False)
    _seg(ctx, (hand[0] + d[0] * 4 + n[0] * 5, hand[1] + d[1] * 4 + n[1] * 5),
         (hand[0] + d[0] * 4 - n[0] * 5, hand[1] + d[1] * 4 - n[1] * 5), 2.2, GOLD)
    _seg(ctx, (hand[0] - d[0] * 8, hand[1] - d[1] * 8), (hand[0] + d[0] * 3, hand[1] + d[1] * 3), 2.6, (0.30, 0.12, 0.08))
    _circle(ctx, hand[0] - d[0] * 9, hand[1] - d[1] * 9, 1.8, GOLD, lw=1)


def _full(ctx, anim, ph, expr, mouth):
    p = pose(anim, ph, "slash")
    rot = p.get("rot", 0)
    s = math.sin(TAU * ph)
    sq = 1.0 + 0.9 * (abs(rot) / 95.0)
    ctx.save(); ctx.translate(-6 - 30 * abs(rot) / 95.0, 0); ctx.scale(22 * sq, 4.5)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore(); _src(ctx, (0.05, 0.04, 0.03), 0.32); ctx.fill()
    ctx.save()
    if rot:
        ctx.translate(-10, 0); ctx.rotate(math.radians(rot))
    hip = (0, -50 - p["bob"]); lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30); head = _pt(sh, 180 + lean, 14)
    armF, armB = p["armF"], p["armB"]
    walking = anim in ("walk", "run")
    if anim in ("idle", "walk", "run"):   # chắp tay trước bụng, tay sau vung theo bước
        armF = (10 + (4 * s if walking else 0), 95)
        armB = (25 + (16 * s if walking else 2 * s), 30)

    def leg(lg, col):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, k, f, 7.5, col)
        _poly(ctx, [(f[0] - 4, f[1] - 4), (f[0] + 8, f[1] - 3), (f[0] + 11, f[1] + 1), (f[0] - 4, f[1] + 2)], (0.12, 0.08, 0.06), lw=1)
        return k

    def arm(a, col, back):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 13)
        _seg(ctx, sh, e, 10, col)
        _seg(ctx, e, h, 9, col)
        _seg(ctx, _pt(e, a[0] + a[1], 9), _pt(e, a[0] + a[1], 11), 10, shade(GOLD, 0.8 if back else 1), outline=False)
        _circle(ctx, h[0], h[1], 3.2, shade(SKIN, 0.75 if back else 1.0), lw=1)
        return h, a[0] + a[1]

    attacking = anim == "attack"
    hB, aB = arm(armB, shade(ROBE, 0.62), True)
    if attacking:
        _sword(ctx, hB, aB)
    kB = leg(p["legB"], (0.60, 0.56, 0.50))
    kF = leg(p["legF"], (0.86, 0.83, 0.75))
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    hy = hip[1] + 38
    xr = max(kF[0], kB[0]) + 13; xl = min(kF[0], kB[0]) - 14
    sway = 3 * s if walking else 0
    pts = [(sh[0] - 11 * n[0], sh[1] - 11 * n[1]), (sh[0] + 10 * n[0], sh[1] + 10 * n[1]),
           (hip[0] + 13, hip[1]), (xr + sway, hy - 2 - abs(sway)), ((xr + xl) / 2, hy + 1), (xl + sway, hy - 1), (hip[0] - 13, hip[1])]
    _path(ctx, pts); _gfill(ctx, ROBE, hip[0] - 16, hip[0] + 16)
    ctx.save(); _path(ctx, pts); ctx.clip()
    _seg(ctx, (hip[0] + 13, hip[1] - 26), (xr + sway - 1, hy), 2.2, mix(ROBE, LIGHT, 0.45), outline=False)  # viền sáng
    ctx.rectangle(xl - 10, hip[1] - 40, 9, 90); _src(ctx, SHD, 0.25); ctx.fill()
    ctx.restore()
    for t in (0.3, 0.65):
        x = xl + (xr - xl) * t
        _seg(ctx, (hip[0] + (t - 0.5) * 18, hip[1] + 4), (x + sway, hy - 4), 1.1, shade(ROBE, 0.65), outline=False)
    _seg(ctx, (xl + sway + 1, hy - 2), (xr + sway - 1, hy - 3), 2.2, GOLD, outline=False)
    nk = _pt(sh, 180 + lean, 2)
    _seg(ctx, (nk[0] - 5 * n[0], nk[1] - 5 * n[1]), _pt(sh, lean + 8, 15), 3.2, WHITE_IN)
    _seg(ctx, (nk[0] - 5 * n[0], nk[1] - 5 * n[1]), _pt(sh, lean + 8, 15), 1.2, GOLD, outline=False)
    wb = _pt(hip, 180 + lean, 6)
    _seg(ctx, (wb[0] - 12 * n[0], wb[1] - 12 * n[1]), (wb[0] + 12 * n[0], wb[1] + 12 * n[1]), 3.5, (0.35, 0.10, 0.08))
    for i in (-6, 0, 6):
        _circle(ctx, wb[0] + i * n[0], wb[1] + i * n[1], 1.3, (0.55, 0.85, 0.65), outline=False)
    if not attacking and anim not in ("die", "dead"):
        a0 = (wb[0] - 6, wb[1] + 2)
        _seg(ctx, a0, (a0[0] - 20, a0[1] + 26), 3.5, (0.28, 0.12, 0.08))
        _sword(ctx, (a0[0] + 2, a0[1] - 3), 217, drawn=False)
    blink = anim == "idle" and (ph * 2) % 1 < 0.05
    if anim == "die":
        expr = "fear"
    if anim == "dead":
        blink = True; expr = "neutral"
    tilt = {"sad": 8, "fear": -6, "shout": -6, "angry": 3}.get(expr, 0) + lean * 0.3
    _poly(ctx, [(head[0] - 2.5, head[1] + 7), (head[0] + 3, head[1] + 7), (sh[0] + 3, sh[1]), (sh[0] - 3, sh[1])], shade(SKIN, 0.7), lw=1)
    draw_head(ctx, head[0], head[1], 0.95, expr, mouth if anim != "dead" else "X", blink, tilt)
    arm(armF, ROBE, False)
    ctx.restore()


def _bust(ctx, anim, ph, expr, mouth):
    br = 1.2 * math.sin(TAU * ph)
    if anim in ("walk", "run"):
        br = 2.5 * abs(math.sin(TAU * ph))
    lean = {"angry": 4, "shout": 6, "determined": 3, "sad": -3, "fear": -6}.get(expr, 0)
    ctx.save(); ctx.translate(0, -br)
    pts = [(-46, 70), (-42, -6), (-28, -22), (-8, -27), (12, -27), (32, -20), (44, -4), (48, 70)]
    _path(ctx, pts); _gfill(ctx, ROBE, -46, 48, 3, -20, 10)
    ctx.save(); _path(ctx, pts); ctx.clip()
    ctx.save(); ctx.translate(4 + lean, -18); ctx.scale(24, 10); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _src(ctx, (0.2, 0.05, 0.03), 0.38); ctx.fill()
    ctx.rectangle(-48, -30, 14, 100); _src(ctx, (0.15, 0.03, 0.02), 0.28); ctx.fill()
    _seg(ctx, (36, -14), (45, 66), 3, mix(ROBE, LIGHT, 0.45), outline=False)   # viền sáng
    ctx.restore()
    for x0 in (-36, 38):
        _seg(ctx, (x0, 0), (x0 + (3 if x0 < 0 else -3), 66), 1.6, shade(ROBE, 0.7), outline=False)
    _poly(ctx, [(-6, -40), (12, -40), (14, -22), (-8, -22)], shade(SKIN, 0.72), lw=2)
    _poly(ctx, [(-10, -26), (-2, -24), (24, 40), (14, 42)], WHITE_IN, lw=2)
    _poly(ctx, [(16, -26), (24, -22), (-8, 44), (-18, 40)], WHITE_IN, lw=2)
    _seg(ctx, (20, -24), (-13, 42), 2.5, GOLD, outline=False)
    _seg(ctx, (-6, -25), (19, 41), 2.5, GOLD, outline=False)
    for cx, cy in ((-26, 22), (30, 24)):
        ctx.arc(cx, cy, 8, 0, TAU); ctx.set_line_width(1.6); _src(ctx, GOLD); ctx.stroke()
        ctx.arc(cx + 2, cy - 1, 3.5, 0.5, 4.5); ctx.stroke()
    _seg(ctx, (-44, 56), (46, 56), 7, (0.35, 0.10, 0.08))
    for x in (-20, 0, 20):
        _circle(ctx, x, 56, 2.6, (0.55, 0.85, 0.65), lw=1)
    if expr in ("angry", "shout", "determined"):
        hx, hy = 52 + 3 * math.sin(TAU * ph), -2 - (6 if expr == "shout" else 0)
        _seg(ctx, (36, 30), (hx - 4, hy + 10), 16, ROBE)
        _seg(ctx, (hx - 6, hy + 6), (hx - 1, hy + 13), 12, GOLD, outline=False)
        _circle(ctx, hx + 1, hy + 2, 6, SKIN, lw=2)
        for i in range(3):
            _seg(ctx, (hx + 3, hy - 2 + i * 2.5), (hx + 8 if i or expr != "shout" else hx + 13, hy - 3 + i * 2.5), 2.2, SKIN)
    elif expr in ("sad", "fear"):
        _seg(ctx, (-30, 34), (0, 36), 15, shade(ROBE, 0.9))
        _circle(ctx, 6, 33, 6, SKIN, lw=2)
        _seg(ctx, (2, 30), (11, 29), 2.2, SKIN)
    tilt = {"sad": 7, "fear": -5, "shout": -7, "angry": 3}.get(expr, 0) + 2 * math.sin(TAU * ph * 0.5)
    blink = (ph * 3) % 1 < 0.03 and expr not in ("shout", "fear")
    draw_head(ctx, 3 + lean, -55, 2.6, expr, mouth, blink, tilt)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 đơn vị = 1,8 m.
       view="bust": cận cảnh nửa người, gốc giữa ngực."""
    ph = (ph or 0.0) % 1.0
    ctx.save(); ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, anim, ph, expr, mouth)
    else:
        _full(ctx, anim, ph, expr, mouth)
    ctx.restore()
