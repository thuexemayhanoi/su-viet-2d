# -*- coding: utf-8 -*-
"""NV163 – Nguyễn Nhạc (Tây Sơn, 1771–1777). Béo, khôn ngoan, khăn đỏ, cầm đao.
Ánh sáng chính từ trên-phải (phía mặt), mặt tối về sau lưng; bóng đổ dưới chân."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

TAU = math.tau
META = {"id": "NV163", "ten": "Nguyễn Nhạc", "height": 1.0}
ROBE = hex2rgb("#1B2631")
HAIR = (0.08, 0.06, 0.05)
LIGHT = (1.0, 0.95, 0.82)
# brow_lift, eye_open, mouth_curve, extra_open, brow_y
EXPR = {
    "neutral": (0.0, 0.85, 0.3, 0.0, 0.0),
    "angry": (-3.2, 0.7, -1.2, 0.0, 1.0),
    "determined": (-1.6, 0.65, -0.5, 0.0, 0.6),
    "sad": (3.2, 0.55, -1.5, 0.0, 0.2),
    "shout": (-2.8, 1.05, -0.6, 2.6, 0.4),
    "smile": (0.8, 0.5, 2.0, 0.0, -0.3),
    "fear": (3.0, 1.3, -0.8, 1.2, -1.4),
}
# độ mở, độ rộng, tròn môi
MOUTH = {"X": (0.0, 1.0, 0), "A": (4.0, 1.1, 0), "E": (2.2, 1.3, 0), "I": (1.2, 1.4, 0),
         "O": (3.4, 0.75, 1), "U": (2.2, 0.5, 1), "F": (0.8, 1.05, 0)}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()


def _lin(x0, x1, cols):
    g = cairo.LinearGradient(x0, 0, x1, 0)
    for i, c in enumerate(cols):
        g.add_color_stop_rgb(i / (len(cols) - 1), *c)
    return g


def _eye_path(ctx, ex, w, hgt):
    ctx.move_to(ex - w, -1.2)
    ctx.curve_to(ex - w / 2, -1.2 - hgt, ex + w / 2, -1.2 - hgt, ex + w, -1.2)
    ctx.curve_to(ex + w / 2, -1.2 + hgt * 0.6, ex - w / 2, -1.2 + hgt * 0.6, ex - w, -1.2)
    ctx.close_path()


# ---------------------------------------------------------------- đầu (bán kính ~10)
def _head(ctx, kit, expr="neutral", mouth="X", ph=0.0, blink=False):
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    red = hex2rgb(kit.get("mau_ao", "#C62828"))
    gold = hex2rgb(kit.get("mau_vien", "#FFEB3B"))
    bl, eo, cv, xo, by = EXPR.get(expr, EXPR["neutral"])
    sway = 1.5 * math.sin(TAU * ph)
    # đuôi khăn
    ctx.move_to(-9.5, -4)
    ctx.curve_to(-14, 0, -15 + sway, 5, -14 + sway, 9)
    ctx.line_to(-10 + sway, 7); ctx.curve_to(-10, 2, -9, -1, -7.5, -3); ctx.close_path()
    _c(ctx, shade(red, 0.6)); ctx.fill_preserve(); ctx.set_line_width(1.0); _c(ctx, OUTLINE); ctx.stroke()
    _poly(ctx, [(-5, 6), (5, 8), (6, 16), (-6, 16)], shade(skin, 0.65), lw=1.2)
    # mặt + má
    _ell(ctx, 0.5, 0.3, 10.4, 10.4); ctx.new_sub_path(); _ell(ctx, 3.8, 6.2, 7.6, 5.0)
    ctx.set_line_width(2.2); _c(ctx, OUTLINE); ctx.stroke_preserve(); _c(ctx, skin); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    _ell(ctx, -10.5, 1.5, 11, 13); _c(ctx, shade(skin, 0.58), 0.85); ctx.fill()
    _ell(ctx, 1, 14.5, 11, 3.6); _c(ctx, shade(skin, 0.6), 0.7); ctx.fill()     # mặt tối dưới cằm
    _ell(ctx, 3, -6, 12, 3.4); _c(ctx, shade(skin, 0.55), 0.6); ctx.fill()      # bóng khăn đổ lên trán
    _ell(ctx, 7, -2.5, 3.5, 2.0); _c(ctx, LIGHT, 0.3); ctx.fill()
    _ell(ctx, 6.5, 3.4, 2.4, 1.6); _c(ctx, (0.85, 0.35, 0.3), 0.28); ctx.fill()
    ctx.restore()
    ctx.new_path()
    _ell(ctx, -3.2, 1.5, 2.0, 3.0); _c(ctx, shade(skin, 0.8)); ctx.fill_preserve()
    ctx.set_line_width(1.0); _c(ctx, OUTLINE); ctx.stroke()
    _poly(ctx, [(-5.5, -5), (-1.5, -5), (-2, 0), (-5.6, -1)], HAIR, outline=False)
    # mắt
    for ex, sc, inner in ((2.9, 1.0, 1), (7.6, 0.75, -1)):
        w = 2.5 * sc
        hgt = 2.4 * eo * sc
        if blink:
            ctx.move_to(ex - w, -1.2); ctx.curve_to(ex - w / 2, -0.2, ex + w / 2, -0.2, ex + w, -1.2)
            ctx.set_line_width(1.0); _c(ctx, OUTLINE); ctx.stroke()
        else:
            _eye_path(ctx, ex, w, hgt)
            _c(ctx, (0.97, 0.94, 0.87)); ctx.fill_preserve()
            ctx.save(); ctx.clip()
            pr = 1.4 * sc * (0.7 if expr == "fear" else 1.0)
            _circle(ctx, ex + 0.7 * sc, -1.3, pr, (0.1, 0.06, 0.03), outline=False)
            _circle(ctx, ex + 1.0 * sc, -1.8, 0.45 * sc, (1, 1, 1), outline=False)
            ctx.restore()
            ctx.move_to(ex - w - 0.2, -1.0)
            ctx.curve_to(ex - w / 2, -1.4 - hgt, ex + w / 2, -1.4 - hgt, ex + w + 0.2, -1.2)
            ctx.set_line_width(1.3 * sc); _c(ctx, OUTLINE); ctx.stroke()
        # lông mày rậm
        oy = -4.8 + by
        ix = ex + inner * w * 0.95; ox = ex - inner * w * 1.05
        ctx.move_to(ox, oy + 0.3 + (0.9 * bl if bl > 0 else 0))
        ctx.line_to(ex, oy - 0.6 - (0.3 * bl if bl > 0 else 0)); ctx.line_to(ix, oy - bl * 0.8)
        ctx.set_line_width(2.1 * sc); ctx.set_line_cap(1); _c(ctx, HAIR); ctx.stroke()
    if bl < -1:
        ctx.move_to(5.2, -5.6); ctx.line_to(5.5, -3.8); ctx.set_line_width(0.7); _c(ctx, shade(skin, 0.45)); ctx.stroke()
    # mũi
    ctx.move_to(7.8, -1.0); ctx.curve_to(9.7, 0.5, 11.8, 2.2, 10.4, 3.3)
    ctx.curve_to(9.4, 4.0, 8.2, 3.6, 7.6, 3.0)
    _c(ctx, skin); ctx.fill_preserve(); ctx.set_line_width(1.1); _c(ctx, OUTLINE); ctx.stroke()
    _ell(ctx, 9.8, 1.3, 0.8, 0.6); _c(ctx, LIGHT, 0.45); ctx.fill()
    # miệng to, nằm dưới ria
    op, wf, rnd = MOUTH.get(mouth, (0.0, 1.0, 0))
    op = min(op + xo, 5.2)
    cx, cy = 6.6, 7.4
    w = 5.4 * wf * (1.15 if expr == "smile" else 1.0)
    l, r = cx - w / 2, cx + w / 2
    cyc = cy - cv * 0.7
    if op < 0.4:
        ctx.move_to(l, cyc); ctx.curve_to(cx - w / 4, cy + cv * 0.5, cx + w / 4, cy + cv * 0.5, r, cyc)
        ctx.set_line_width(1.3); _c(ctx, OUTLINE); ctx.stroke()
        ctx.move_to(cx - w / 4, cy + 1.3); ctx.line_to(cx + w / 4, cy + 1.3)
        ctx.set_line_width(0.7); _c(ctx, shade(skin, 0.6)); ctx.stroke()
    else:
        if rnd:
            _ell(ctx, cx, cy + op * 0.35, w / 2, op * 0.55 + 0.5)
        else:
            ctx.move_to(l, cyc); ctx.curve_to(cx - w / 4, cy - 0.8, cx + w / 4, cy - 0.8, r, cyc)
            ctx.curve_to(cx + w / 3, cy + op, cx - w / 3, cy + op, l, cyc); ctx.close_path()
        mp = ctx.copy_path()
        _c(ctx, (0.33, 0.07, 0.06)); ctx.fill_preserve()
        ctx.save(); ctx.clip()
        if not rnd:
            _poly(ctx, [(l, cy - 1.5), (r, cy - 1.5), (r, cy + 0.3), (l, cy + 0.3)], (0.96, 0.93, 0.86), outline=False)
        if op > 1.8:
            _ell(ctx, cx, cy + op * 0.85, w / 3.2, op * 0.3); _c(ctx, (0.82, 0.36, 0.36)); ctx.fill()
        ctx.restore()
        ctx.new_path(); ctx.append_path(mp)
        ctx.set_line_width(1.1); _c(ctx, OUTLINE); ctx.stroke()
    if mouth == "F":
        _poly(ctx, [(cx - 1.4, cy - 0.3), (cx + 1.4, cy - 0.3), (cx + 1.3, cy + 0.9), (cx - 1.3, cy + 0.9)],
              (0.96, 0.93, 0.86), lw=0.5)
    if expr == "smile":
        ctx.arc(r + 0.5, cyc + 0.4, 1.3, -1.3, 1.0); ctx.set_line_width(0.7); _c(ctx, shade(skin, 0.5)); ctx.stroke()
    # ria cao, vểnh lên khi mở miệng
    lift = op * 0.25 + cv * 0.25
    ctx.move_to(8.8, 4.3); ctx.curve_to(7.0, 4.0, 5.0, 4.6, 3.2, 5.6 - lift)
    ctx.move_to(8.8, 4.3); ctx.curve_to(9.8, 4.4, 10.6, 5.0, 10.8, 5.8 - lift)
    ctx.set_line_width(1.4); ctx.set_line_cap(1); _c(ctx, HAIR); ctx.stroke()
    jy = min(op, 4.0) * 0.45
    _poly(ctx, [(5.6, 10.6 + jy), (7.8, 10.4 + jy), (7.1, 13.4 + jy), (6.4, 13.6 + jy)], HAIR, outline=False)
    if expr == "fear":
        _ell(ctx, -0.5, -4, 0.9, 1.4); _c(ctx, (0.6, 0.8, 1.0), 0.85); ctx.fill()
    # khăn đỏ
    ctx.move_to(-10.8, -0.5)
    ctx.curve_to(-12, -10, -6, -15.5, 1, -15)
    ctx.curve_to(7.5, -14.5, 11.2, -9.5, 10.4, -4.2)
    ctx.curve_to(7, -6.4, 2, -6.6, -3, -5.4)
    ctx.curve_to(-6, -4.4, -8.5, -2.6, -10.8, -0.5); ctx.close_path()
    ctx.save()
    _c(ctx, red); ctx.fill_preserve(); ctx.set_line_width(2.0); _c(ctx, OUTLINE); ctx.stroke_preserve(); ctx.clip()
    _ell(ctx, -9, -6, 9, 12); _c(ctx, shade(red, 0.55), 0.75); ctx.fill()
    _ell(ctx, 5, -12, 4, 2); _c(ctx, LIGHT, 0.3); ctx.fill()
    for i in range(2):
        y = -11.5 + i * 3.2
        ctx.move_to(-10, y + 6); ctx.curve_to(-4, y - 1, 4, y - 1.5, 10.5, y + 2.5)
        ctx.set_line_width(0.8); _c(ctx, shade(red, 0.5)); ctx.stroke()
    ctx.restore()
    _circle(ctx, -9.6, -4.2, 2.4, shade(red, 0.75), lw=1.2)
    _ell(ctx, 1.5, -6.0, 1.2, 0.8); _c(ctx, gold); ctx.fill()


# ---------------------------------------------------------------- đao
def _dao(ctx, hand, ang, gold):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])

    def P(t, k):
        return (hand[0] + d[0] * t + n[0] * k, hand[1] + d[1] * t + n[1] * k)
    _seg(ctx, P(-12, 0), P(4, 0), 3.5, (0.35, 0.12, 0.08))
    _circle(ctx, *P(-13, 0), 2.0, gold, lw=1)
    ctx.move_to(*P(5, -2.5)); ctx.line_to(*P(30, -3.5))
    ctx.curve_to(*P(42, -4), *P(50, -1), *P(54, 4))
    ctx.curve_to(*P(46, 5), *P(30, 5), *P(5, 3.2)); ctx.close_path()
    _c(ctx, (0.78, 0.80, 0.84)); ctx.fill_preserve(); ctx.set_line_width(1.4); _c(ctx, OUTLINE); ctx.stroke()
    _seg(ctx, P(8, -1.8), P(44, -2.6), 1.0, (1, 1, 1), outline=False)
    _seg(ctx, P(4, -6), P(4, 6), 2.5, gold)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    red = hex2rgb(kit.get("mau_ao", "#C62828"))
    gold = hex2rgb(kit.get("mau_vien", "#FFEB3B"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    if anim not in ("idle", "walk", "run", "attack", "die", "dead"):
        anim = "idle"
    p = pose(anim, ph, "slash")
    rk = abs(p["rot"]) / 95.0
    ctx.save(); ctx.translate(-34 * rk, 0); ctx.scale(1.0 + 1.2 * rk, 0.2)
    g = cairo.RadialGradient(0, 0, 4, 0, 0, 40)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.45); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.set_source(g); ctx.arc(0, 0, 40, 0, TAU); ctx.fill(); ctx.restore()
    ctx.save()
    if p["rot"]:
        ctx.translate(-4 * rk, -8 * rk); ctx.rotate(math.radians(p["rot"]))
    lean = p["lean"] * 0.6
    hip = (0, -48 - p["bob"])
    la = math.radians(lean)
    sh = (hip[0] + 28 * math.sin(la), hip[1] - 28 * math.cos(la))
    head = (sh[0] + 13 * math.sin(la) + 2, sh[1] - 13 * math.cos(la))
    pants = shade(red, 0.55)

    def leg(lg, col):
        k = _pt(hip, lg[0], 24); f = _pt(k, lg[0] - lg[1], 23)
        _seg(ctx, hip, k, 12, col); _seg(ctx, k, f, 10, col)
        _seg(ctx, (k[0] + 2, k[1]), (f[0] + 2, f[1] - 3), 2, mix(col, LIGHT, 0.3), outline=False)
        _poly(ctx, [(f[0] - 4, f[1] - 4), (f[0] + 10, f[1] - 3), (f[0] + 11, f[1] + 2), (f[0] - 4, f[1] + 2)],
              (0.10, 0.08, 0.07), lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 14); h = _pt(e, a[0] + a[1], 14)
        _seg(ctx, sh, e, 11, col); _seg(ctx, e, h, 9, col)
        _seg(ctx, mix(e, h, 0.8), mix(e, h, 0.92), 9.5, gold, outline=False)
        _circle(ctx, h[0], h[1], 4.0, skin, lw=1.2)
        return h, a[0] + a[1]

    attack = anim == "attack"
    if not attack:
        hB, aB = arm(p["armB"], shade(ROBE, 0.75))
        _dao(ctx, hB, aB, gold)
    else:
        arm(p["armF"], shade(ROBE, 0.75))
    leg(p["legB"], shade(pants, 0.75))
    leg(p["legF"], pants)
    ctx.save(); ctx.translate(*hip); ctx.rotate(la)
    sw = 3 * math.sin(math.radians(p["legF"][0]))
    ctx.move_to(-12, -30)
    ctx.curve_to(-4, -33, 8, -33, 13, -29)
    ctx.curve_to(22, -20, 22, -2, 14, 6)
    ctx.line_to(19 + sw, 24); ctx.line_to(-17 + sw, 25)
    ctx.curve_to(-16, 8, -16, -14, -12, -30); ctx.close_path()
    ctx.set_source(_lin(-17, 22, (shade(ROBE, 0.5), ROBE, mix(ROBE, LIGHT, 0.3))))
    ctx.fill_preserve(); ctx.set_line_width(2.2); _c(ctx, OUTLINE); ctx.stroke()
    _ell(ctx, 2, -28, 10, 3); _c(ctx, (0, 0, 0), 0.3); ctx.fill()
    ctx.move_to(-4, -32); ctx.curve_to(2, -24, 8, -20, 15, -18)
    ctx.move_to(8, -32); ctx.line_to(4, -26)
    ctx.set_line_width(2.4); _c(ctx, gold); ctx.stroke()
    _poly(ctx, [(-16, -7), (19, -5), (18, 1), (-16, -1)], red, lw=1.5)
    _poly(ctx, [(12, 0), (16, 0), (18 + sw, 16), (13 + sw, 17)], shade(red, 0.85), lw=1.2)
    _seg(ctx, (-17 + sw, 24), (19 + sw, 23), 2.5, gold, outline=False)
    ctx.restore()
    blink = anim == "idle" and 0.90 < (ph * 2) % 1 < 0.96
    ex = expr
    if anim in ("die", "dead") and expr == "neutral":
        ex = "fear" if anim == "die" else "sad"
    if attack and expr == "neutral":
        ex = "shout"
    ctx.save(); ctx.translate(*head); ctx.rotate(la * 0.5)
    _head(ctx, kit, ex, mouth, ph, blink and anim != "dead")
    ctx.restore()
    if attack:
        hB, aB = arm(p["armB"], ROBE)
        _dao(ctx, hB, aB, gold)
    else:
        arm(p["armF"], ROBE)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, ph, expr, mouth):
    red = hex2rgb(kit.get("mau_ao", "#C62828"))
    gold = hex2rgb(kit.get("mau_vien", "#FFEB3B"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    br = 1.0 + 0.012 * math.sin(TAU * ph)
    act = {"shout": 4, "angry": 2, "fear": -3, "sad": -2}.get(expr, 0)
    shrug = {"fear": -6, "sad": 4, "shout": -2}.get(expr, 0)
    ctx.save(); ctx.translate(0, act * 0.5); ctx.scale(br, br)
    _poly(ctx, [(-14, -40), (18, -38), (22, -18), (-16, -18)], shade(skin, 0.6), lw=2.5)
    ctx.move_to(-62, 70)
    ctx.curve_to(-62, 10, -58, -16 + shrug, -36, -24 + shrug)
    ctx.curve_to(-12, -30, 14, -30, 36, -23 + shrug)
    ctx.curve_to(60, -16 + shrug, 66, 20, 64, 70); ctx.close_path()
    ctx.set_source(_lin(-62, 64, (shade(ROBE, 0.45), ROBE, mix(ROBE, LIGHT, 0.32))))
    ctx.fill_preserve(); ctx.set_line_width(3); _c(ctx, OUTLINE); ctx.stroke()
    # khối bắp tay hai bên, mặt tối phía sau
    _poly(ctx, [(-60, 70), (-61, 8 + shrug), (-48, -10 + shrug), (-40, 70)], shade(ROBE, 0.6), lw=2)
    _poly(ctx, [(64, 70), (63, 10 + shrug), (52, -10 + shrug), (44, 70)], mix(ROBE, LIGHT, 0.2), lw=2)
    _poly(ctx, [(-10, -28), (14, -28), (30, 10), (6, 22)], (0.88, 0.84, 0.74), lw=2)
    _ell(ctx, 0, -22, 24, 9); _c(ctx, (0, 0, 0), 0.35); ctx.fill()
    ctx.move_to(-12, -29); ctx.curve_to(0, -8, 12, 8, 34, 16)
    ctx.set_line_width(6); _c(ctx, gold); ctx.stroke()
    _poly(ctx, [(-60, 50), (64, 52), (64, 64), (-61, 62)], red, lw=2)
    _poly(ctx, [(-61, 58), (64, 60), (64, 64), (-61, 62)], shade(red, 0.6), outline=False)
    ctx.restore()
    nod = 1.5 * math.sin(TAU * ph) + act
    ctx.save(); ctx.translate(2, -54 + nod * 0.3 + act * 0.5)
    ctx.rotate(math.radians(nod * 0.8)); ctx.scale(2.7, 2.7)
    blink = 0.92 < ph < 0.97 and expr not in ("shout", "fear")
    _head(ctx, kit, expr, mouth, ph, blink)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 đơn vị = 1,8 m.
       anim: idle | walk | run | attack | die | dead ; ph: 0..1.
       view="bust": cận cảnh nửa người, gốc ở giữa ngực.
       expr: neutral | angry | determined | sad | shout | smile | fear
       mouth: X | A | E | I | O | U | F."""
    kit = kit or {}
    ph = ph % 1.0
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
