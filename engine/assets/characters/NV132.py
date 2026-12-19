# -*- coding: utf-8 -*-
"""NV132 – Trùng Quang Đế (Trần Quý Khoáng), Hậu Trần 1409–1414.
Gầy, mắt buồn; hoàng bào vàng cổ giao lĩnh, giáp lá nâu, mũ xung thiên đen viền vàng, kiếm thẳng.
Nguồn sáng chính trên-phải; bóng đổ ngả trái."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV132", "ten": "Trùng Quang Đế (Trần Quý Khoáng)", "height": 1.0}

TAU = math.tau
ROBE = hex2rgb("#D4AC0D")
HAIR = (0.08, 0.06, 0.05)
CAP = (0.09, 0.08, 0.08)
GOLD = (0.95, 0.78, 0.25)
STEEL = (0.80, 0.82, 0.86)
LIP = (0.55, 0.30, 0.25)
SHD = (0.05, 0.03, 0.02)

EXPR = {
    "neutral":    dict(bi=2.0, bo=1.0, op=0.80, mc=-0.6, sq=0),
    "sad":        dict(bi=5.0, bo=2.5, op=0.55, mc=-2.6, sq=0),
    "angry":      dict(bi=-6.0, bo=-2.0, op=1.00, mc=-2.4, sq=0),
    "determined": dict(bi=-2.0, bo=0.5, op=0.70, mc=-0.3, sq=0.9),
    "shout":      dict(bi=-5.0, bo=-1.0, op=1.15, mc=-1.0, sq=0),
    "smile":      dict(bi=1.5, bo=1.5, op=0.55, mc=3.0, sq=1.6),
    "fear":       dict(bi=6.0, bo=-1.0, op=1.35, mc=-1.4, sq=0),
}
VIS = {"X": (0.0, 7.5, 0), "A": (8.0, 8.5, 0), "E": (3.5, 10.0, 0), "I": (2.2, 10.0, 0),
       "O": (6.5, 5.2, 1), "U": (3.0, 3.0, 2), "F": (1.8, 8.5, 0)}


def _rgb(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _ellipse(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()


def _lin(c1, c2, x1, y1, x2, y2):
    g = cairo.LinearGradient(x1, y1, x2, y2)
    g.add_color_stop_rgb(0, *c1); g.add_color_stop_rgb(1, *c2)
    return g


def _ground_shadow(ctx, w, dx=-8, a=0.38):
    g = cairo.RadialGradient(0, 0, 0.1, 0, 0, 1)
    g.add_color_stop_rgba(0, *SHD, a); g.add_color_stop_rgba(1, *SHD, 0)
    ctx.save(); ctx.translate(dx, 1); ctx.scale(w, 6)
    ctx.arc(0, 0, 1, 0, TAU); ctx.set_source(g); ctx.fill(); ctx.restore()


# ---------------------------------------------------------------- miệng
def _mouth(ctx, cx, cy, mouth, E, expr):
    h, w, pk = VIS.get(mouth, VIS["X"])
    if expr == "shout":
        h = h * 1.4 + 5; w += 2; pk = 0
    mc = E["mc"]
    lc, rc = (cx - w, cy - mc * 0.8), (cx + w, cy - mc)
    ctx.set_line_cap(1)
    if pk:  # O: vành môi tròn mở; U: chu nhỏ nhô trước
        ox = cx + 1.2 * pk
        _ellipse(ctx, ox, cy, w + 1.2, h * 0.55 + 1.6)
        _rgb(ctx, (0.22, 0.05, 0.04)); ctx.fill_preserve()
        ctx.set_line_width(2.4 if pk == 1 else 3.0); _rgb(ctx, LIP); ctx.stroke_preserve()
        ctx.set_line_width(0.9); _rgb(ctx, shade(LIP, 0.45)); ctx.stroke()
        ctx.move_to(ox - w * 0.6, cy - h * 0.55 - 2.6); ctx.curve_to(ox - 1, cy - h * 0.55 - 3.4, ox + 1, cy - h * 0.55 - 3.4, ox + w * 0.6, cy - h * 0.55 - 2.6)
        ctx.set_line_width(0.8); _rgb(ctx, shade(LIP, 0.6), 0.6); ctx.stroke()
        return
    if h < 0.5:
        if expr == "angry":  # nghiến răng
            ctx.rectangle(cx - w * 0.7, cy - 1.4, w * 1.4, 2.8); _rgb(ctx, (0.95, 0.92, 0.85)); ctx.fill_preserve()
            ctx.set_line_width(1.1); _rgb(ctx, shade(LIP, 0.45)); ctx.stroke()
            ctx.move_to(cx - w * 0.7, cy); ctx.line_to(cx + w * 0.7, cy); ctx.set_line_width(0.6); ctx.stroke()
        ctx.move_to(*lc); ctx.curve_to(cx - 3, cy + mc * 0.3, cx + 3, cy + mc * 0.3, *rc)
        ctx.set_line_width(1.8); _rgb(ctx, shade(LIP, 0.55)); ctx.stroke()
        ctx.move_to(cx - w * 0.45, cy + 3); ctx.line_to(cx + w * 0.45, cy + 3)
        ctx.set_line_width(1.6); _rgb(ctx, shade(LIP, 1.1), 0.6); ctx.stroke()
        return
    ctx.move_to(*lc)
    ctx.curve_to(cx - w * 0.5, cy - h * 0.5, cx + w * 0.5, cy - h * 0.5, *rc)
    ctx.curve_to(cx + w * 0.6, cy + h * 1.1, cx - w * 0.6, cy + h * 1.1, *lc)
    ctx.close_path()
    ctx.save(); ctx.clip_preserve(); _rgb(ctx, (0.28, 0.07, 0.06)); ctx.fill_preserve()
    if mouth in ("A", "E", "I", "F") or expr in ("shout", "smile"):
        ctx.rectangle(cx - w, cy - h, 2 * w, h * 0.45 + 1.4); _rgb(ctx, (0.96, 0.93, 0.86)); ctx.fill()
    if mouth == "A" or expr == "shout":
        _ellipse(ctx, cx, cy + h * 0.8, w * 0.55, h * 0.35); _rgb(ctx, (0.78, 0.35, 0.32)); ctx.fill()
    ctx.restore()
    ctx.set_line_width(1.6); _rgb(ctx, shade(LIP, 0.5)); ctx.stroke()
    if mouth == "F":
        ctx.move_to(cx - w * 0.7, cy + 2.2); ctx.line_to(cx + w * 0.7, cy + 2.2)
        ctx.set_line_width(2.6); _rgb(ctx, LIP); ctx.stroke()


# ---------------------------------------------------------------- đầu (tâm 0,0)
def _cap(ctx):
    # hai cánh xung thiên: tấm dẹt ngắn, mọc sau gáy, ngả ra sau rồi vểnh lên
    for bx, k, dx in ((-13, 0.8, -6), (-8, 1.0, 0)):
        ctx.move_to(bx - 2, -30); ctx.curve_to(bx - 10 + dx, -36, bx - 14 + dx, -46, bx - 10 + dx, -54)
        ctx.curve_to(bx - 5 + dx, -50, bx - 2 + dx, -42, bx + 4, -33); ctx.close_path()
        _rgb(ctx, shade(CAP, k + 0.6)); ctx.fill_preserve()
        ctx.set_line_width(1.6); _rgb(ctx, OUTLINE); ctx.stroke()
        ctx.move_to(bx, -33); ctx.curve_to(bx - 7 + dx, -38, bx - 10 + dx, -45, bx - 9 + dx, -51)
        ctx.set_line_width(0.9); _rgb(ctx, GOLD, 0.85); ctx.stroke()
    ctx.move_to(-15, -18); ctx.curve_to(-14, -40, 16, -42, 21, -18); ctx.close_path()
    ctx.set_source(_lin((0.32, 0.29, 0.27), CAP, 16, -36, -10, -20)); ctx.fill_preserve()
    ctx.set_line_width(2); _rgb(ctx, OUTLINE); ctx.stroke()
    _poly(ctx, [(-15, -21.5), (21, -21.5), (21.5, -16.5), (-15, -16.5)], GOLD, lw=1.4)
    _circle(ctx, 12, -19, 1.8, (0.98, 0.96, 0.9), lw=0.8)


def _head(ctx, skin, expr="neutral", mouth="X", look=0.0, blink=False):
    E = EXPR.get(expr, EXPR["neutral"])
    ctx.set_line_join(1)
    _ellipse(ctx, -9, -10, 9, 11); _rgb(ctx, HAIR); ctx.fill()
    _ellipse(ctx, -11, 2, 4.5, 7); _rgb(ctx, shade(skin, 0.75)); ctx.fill_preserve()
    ctx.set_line_width(1.6); _rgb(ctx, OUTLINE); ctx.stroke()
    ctx.move_to(-13, -16)
    ctx.curve_to(-8, -30, 16, -30, 20, -14)
    ctx.curve_to(22, -6, 24, 2, 22, 8)
    ctx.curve_to(21, 18, 18, 27, 12, 31)
    ctx.curve_to(5, 33, -4, 26, -9, 16)
    ctx.curve_to(-14, 8, -15, -6, -13, -16)
    ctx.close_path()
    ctx.set_source(_lin(mix(skin, (1, 0.95, 0.85), 0.25), shade(skin, 0.62), 22, -18, -12, 14))
    ctx.fill_preserve()
    ctx.save(); ctx.clip_preserve()
    _ellipse(ctx, 5, 13, 8, 6); _rgb(ctx, shade(skin, 0.6), 0.25); ctx.fill()
    _ellipse(ctx, -12, 4, 8, 24); _rgb(ctx, SHD, 0.18); ctx.fill()
    ctx.rectangle(-16, -17, 40, 5); _rgb(ctx, SHD, 0.22); ctx.fill()             # bóng vành mũ trên trán
    ctx.move_to(21, -12); ctx.curve_to(24, 0, 22, 14, 15, 26)
    ctx.set_line_width(2.5); _rgb(ctx, (1, 0.93, 0.78), 0.55); ctx.stroke()
    for ex in (3, 16):
        _ellipse(ctx, ex, 2, 5.5, 2.5); _rgb(ctx, (0.45, 0.30, 0.32), 0.2); ctx.fill()
    ctx.restore()
    ctx.set_line_width(2.0); _rgb(ctx, OUTLINE); ctx.stroke()
    _poly(ctx, [(-11, -16), (-3, -17), (-7, -6), (-11, -4)], HAIR, outline=False)
    op = 0.1 if blink else E["op"]
    for ex, w, near in ((3, 5.8, True), (16, 3.6, False)):
        ey = -3
        oc = (ex - w, ey + 1.4) if near else (ex + w, ey + 1.0)
        ic = (ex + w, ey) if near else (ex - w, ey)
        top = ey - 3.4 * op
        bot = ey + 2.2 * op - E["sq"]
        ctx.move_to(*oc); ctx.curve_to((oc[0] + ic[0]) / 2, top, ic[0], top + 0.5, *ic)
        ctx.curve_to(ic[0], bot, oc[0], bot, *oc); ctx.close_path()
        ctx.save(); ctx.clip_preserve(); _rgb(ctx, (0.95, 0.92, 0.86)); ctx.fill()
        ix = ex + 1.2 + look
        pr = (2.5 if near else 2.0) * (0.8 if expr == "fear" else 1.0)
        ctx.arc(ix, ey - 0.3, pr, 0, TAU); _rgb(ctx, (0.22, 0.14, 0.09)); ctx.fill()
        ctx.arc(ix, ey - 0.3, pr * 0.48, 0, TAU); _rgb(ctx, (0.03, 0.02, 0.02)); ctx.fill()
        ctx.arc(ix + 0.8, ey - 1.2, 0.6, 0, TAU); _rgb(ctx, (1, 1, 1)); ctx.fill()
        ctx.rectangle(ex - w - 1, top - 3, 2 * w + 2, 3 + 1.2 * max(0, 1.1 - op)); _rgb(ctx, shade(skin, 0.72)); ctx.fill()
        ctx.restore()
        ctx.move_to(*oc); ctx.curve_to((oc[0] + ic[0]) / 2, top, ic[0], top + 0.5, *ic)
        ctx.set_line_width(1.9); _rgb(ctx, OUTLINE); ctx.stroke()
        if E["sq"] > 0.5:
            ctx.move_to(ex - w, bot + 0.5); ctx.curve_to(ex, bot - 1.2, ex + w * 0.5, bot - 1, ex + w, bot + 0.5)
            ctx.set_line_width(1.1); _rgb(ctx, OUTLINE); ctx.stroke()
        by = ey - 7.5
        o = (oc[0] - (1 if near else -1), by + E["bo"])
        i = (ic[0] + (0.5 if near else -0.5), by - E["bi"])
        ctx.move_to(*o); ctx.curve_to(o[0] * 0.6 + i[0] * 0.4, min(o[1], i[1]) - 1.5, o[0] * 0.3 + i[0] * 0.7, i[1] - 0.6, *i)
        ctx.set_line_width(2.8 if near else 2.2); _rgb(ctx, HAIR); ctx.stroke()
        if near and expr in ("sad", "fear"):
            ctx.move_to(ic[0] - 1, i[1] - 3); ctx.line_to(ic[0] + 3, i[1] - 5)
            ctx.set_line_width(0.9); _rgb(ctx, shade(skin, 0.5)); ctx.stroke()
        if near and expr in ("angry", "shout", "determined"):
            for dx in (2, 4):
                ctx.move_to(ic[0] + dx, i[1] - 1); ctx.line_to(ic[0] + dx + 0.5, i[1] + 3)
            ctx.set_line_width(1.0); _rgb(ctx, shade(skin, 0.5)); ctx.stroke()
    ctx.move_to(10, -2); ctx.curve_to(13, 3, 19, 7, 22, 9)
    ctx.curve_to(20, 11.5, 17, 11.5, 15, 10.5)
    ctx.set_line_width(1.5); _rgb(ctx, OUTLINE); ctx.stroke()
    _ellipse(ctx, 16.5, 10, 1.6, 0.9); _rgb(ctx, shade(skin, 0.5)); ctx.fill()
    ctx.move_to(9, 9); ctx.curve_to(7.5, 13, 7.5, 16, 8.5, 19 - E["mc"] * 0.5)
    ctx.set_line_width(1.0); _rgb(ctx, shade(skin, 0.55)); ctx.stroke()
    _mouth(ctx, 14, 18, mouth, E, expr)
    for p, q in (((13, 13.6), (7, 17.5)), ((16, 13.6), (21, 16.5))):
        ctx.move_to(*p); ctx.curve_to(p[0], p[1] + 1.5, q[0], q[1] - 2, *q)
        ctx.set_line_width(1.6); _rgb(ctx, HAIR); ctx.stroke()
    _poly(ctx, [(11, 29), (16, 28.5), (14.5, 37), (12.5, 38)], HAIR, outline=False)
    if expr == "sad":
        ctx.move_to(4, 4); ctx.curve_to(2.4, 7, 2.6, 9, 4, 9.4); ctx.curve_to(5.4, 9, 5.6, 7, 4, 4)
        _rgb(ctx, (0.75, 0.88, 1.0), 0.9); ctx.fill()
    _cap(ctx)
    if expr == "fear":  # giọt mồ hôi trên thái dương, dưới vành mũ
        ctx.move_to(-4, -14); ctx.curve_to(-6, -10, -5.5, -8, -4, -7.6); ctx.curve_to(-2.5, -8, -2, -10, -4, -14)
        _rgb(ctx, (0.8, 0.92, 1.0), 0.95); ctx.fill_preserve(); ctx.set_line_width(0.7); _rgb(ctx, (0.3, 0.45, 0.6)); ctx.stroke()


# ---------------------------------------------------------------- kiếm
def _sword(ctx, hand, ang, kit):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    tip = (hand[0] + d[0] * 46, hand[1] + d[1] * 46)
    base = (hand[0] + d[0] * 5, hand[1] + d[1] * 5)
    _poly(ctx, [(base[0] + n[0] * 2.2, base[1] + n[1] * 2.2), tip, (base[0] - n[0] * 2.2, base[1] - n[1] * 2.2)], STEEL, lw=1.2)
    _seg(ctx, base, mix(base, tip, 0.7), 0.8, (1, 1, 1), outline=False)
    _seg(ctx, (base[0] + n[0] * 5, base[1] + n[1] * 5), (base[0] - n[0] * 5, base[1] - n[1] * 5), 2.5, GOLD)
    pm = (hand[0] - d[0] * 8, hand[1] - d[1] * 8)
    _seg(ctx, hand, pm, 3, (0.30, 0.16, 0.08))
    _seg(ctx, pm, (pm[0] - 4, pm[1] + 8), 1.5, hex2rgb(kit.get("mau_co", "#0D47A1")), outline=False)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    p = pose(anim, ph, "slash")
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    armor = hex2rgb(kit.get("mau_giap", "#4E342E"))
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    blue = hex2rgb(kit.get("mau_ao", "#1565C0"))
    pants = shade(blue, 0.5)
    dead = anim in ("die", "dead")
    lying = anim == "dead" or (anim == "die" and ph > 0.5)
    _ground_shadow(ctx, 52 if lying else 26, dx=-40 if lying else -8)
    if dead and (anim == "dead" or ph >= 0.4):
        _sword(ctx, (22, -2), 92, kit)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"]); lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30); head = _pt(sh, 180 + lean, 14)
    nn = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    flap = 0.25 * (p["legF"][0] - p["legB"][0])

    def leg(lg, col):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 7.5, col); _seg(ctx, k, f, 6.5, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)], (0.12, 0.08, 0.06), lw=1)

    def arm(a, col, back):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 14)
        _seg(ctx, sh, e, 9, col); _seg(ctx, e, h, 8, col)
        _seg(ctx, _pt(e, a[0] + a[1], 11), _pt(e, a[0] + a[1], 12.5), 9.5, shade(blue, 0.8 if back else 1.0), outline=False)
        if not back:
            _seg(ctx, mix(sh, e, 0.2), e, 2, mix(col, (1, 1, 0.9), 0.35), outline=False)
        _circle(ctx, h[0], h[1], 3.2, skin if not back else shade(skin, 0.72), lw=1)
        return h, a[0] + a[1]

    hB, aB = arm(p["armB"], shade(ROBE, 0.62), True)
    sw_ang = aB if anim == "attack" else (35 if anim in ("idle", "walk") else 60)
    if not dead or (anim == "die" and ph < 0.4):
        _sword(ctx, hB, sw_ang, kit)
    leg(p["legB"], shade(pants, 0.75))
    _poly(ctx, [(hip[0] - 13, hip[1] - 2), (hip[0] + 6, hip[1]), (hip[0] - 4 - flap, hip[1] + 32), (hip[0] - 18 - flap, hip[1] + 30)],
          shade(ROBE, 0.58), lw=1.5)
    torso = [(hip[0] - 9 * nn[0], hip[1] - 9 * nn[1]), (hip[0] + 9 * nn[0], hip[1] + 9 * nn[1]),
             (sh[0] + 9 * nn[0], sh[1] + 9 * nn[1]), (sh[0] - 9 * nn[0], sh[1] - 9 * nn[1])]
    ctx.move_to(*torso[0])
    for q in torso[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    ctx.set_source(_lin(mix(ROBE, (1, 1, 0.85), 0.2), shade(ROBE, 0.6), sh[0] + 10, sh[1], hip[0] - 10, hip[1]))
    ctx.fill_preserve(); ctx.set_line_width(2); _rgb(ctx, OUTLINE); ctx.stroke()
    mid = mix(hip, sh, 0.35)
    vest = [(mid[0] - 8 * nn[0], mid[1] - 8 * nn[1]), (mid[0] + 8.5 * nn[0], mid[1] + 8.5 * nn[1]),
            (sh[0] + 8 * nn[0], sh[1] + 8 * nn[1] + 3), (sh[0] - 8 * nn[0], sh[1] - 8 * nn[1] + 3)]
    _poly(ctx, vest, armor, lw=1.5)
    for i in range(1, 4):
        _seg(ctx, mix(vest[0], vest[3], i / 4), mix(vest[1], vest[2], i / 4), 0.9, shade(armor, 0.6), outline=False)
    ctx.move_to(*vest[0]); ctx.line_to(*mix(vest[0], vest[1], 0.4)); ctx.line_to(*mix(vest[3], vest[2], 0.4)); ctx.line_to(*vest[3])
    _rgb(ctx, SHD, 0.28); ctx.fill()
    _seg(ctx, sh, mix(sh, head, 0.55), 5, shade(skin, 0.7))
    _poly(ctx, [(hip[0] - 11, hip[1] - 2), (hip[0] + 11, hip[1] - 2), (hip[0] + 15 + flap, hip[1] + 30), (hip[0] - 13 + flap, hip[1] + 30)],
          ROBE, lw=1.5)
    _poly(ctx, [(hip[0] - 11, hip[1] - 2), (hip[0] - 2, hip[1] - 2), (hip[0] - 4 + flap, hip[1] + 30), (hip[0] - 13 + flap, hip[1] + 30)],
          shade(ROBE, 0.7), outline=False)
    _seg(ctx, (hip[0] + 3, hip[1]), (hip[0] + 6 + flap, hip[1] + 29), 2.5, blue, outline=False)
    _seg(ctx, (hip[0] - 11, hip[1] - 1), (hip[0] + 11, hip[1] - 1), 3.5, trim)
    leg(p["legF"], pants)
    ctx.save(); ctx.translate(*head); ctx.rotate(math.radians(-lean * 0.6)); ctx.scale(0.42, 0.42)
    e = expr
    if anim == "attack" and expr == "neutral":
        e = "determined"
    elif dead:
        e = "sad"
    _head(ctx, skin, e, mouth if not dead else "X", blink=(anim == "dead"))
    ctx.restore()
    arm(p["armF"], ROBE, False)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    armor = hex2rgb(kit.get("mau_giap", "#4E342E"))
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    blue = hex2rgb(kit.get("mau_ao", "#1565C0"))
    br = math.sin(TAU * ph)
    ctx.save(); ctx.translate(0, br * 0.6)
    # cổ có khối: sáng phải, bóng cằm đổ xuống
    ctx.move_to(-6, -42); ctx.line_to(12, -42); ctx.line_to(13, -18); ctx.line_to(-7, -18); ctx.close_path()
    ctx.set_source(_lin(skin, shade(skin, 0.6), 12, -30, -6, -30)); ctx.fill_preserve()
    ctx.set_line_width(1.6); _rgb(ctx, OUTLINE); ctx.stroke()
    ctx.move_to(-6, -42); ctx.line_to(12, -42); ctx.line_to(12, -34); ctx.curve_to(6, -30, 0, -30, -6, -32); ctx.close_path()
    _rgb(ctx, SHD, 0.32); ctx.fill()
    # thân vai xuôi
    ctx.move_to(-48, 62); ctx.curve_to(-50, 14, -42, -10, -12, -20)
    ctx.line_to(18, -20); ctx.curve_to(46, -10, 52, 14, 52, 62); ctx.close_path()
    ctx.set_source(_lin(mix(ROBE, (1, 1, 0.85), 0.28), shade(ROBE, 0.5), 40, -20, -40, 40))
    ctx.fill_preserve(); ctx.set_line_width(2.2); _rgb(ctx, OUTLINE); ctx.stroke()
    ctx.move_to(38, -10); ctx.curve_to(48, 2, 51, 20, 51, 60)
    ctx.set_line_width(2.5); _rgb(ctx, (1, 0.97, 0.8), 0.6); ctx.stroke()
    # giáp lá trước ngực, mép trên bo tròn
    ctx.move_to(-32, 62); ctx.line_to(-32, 14); ctx.curve_to(-30, 4, 34, 4, 38, 14); ctx.line_to(38, 62); ctx.close_path()
    _rgb(ctx, armor); ctx.fill_preserve(); ctx.set_line_width(1.8); _rgb(ctx, OUTLINE); ctx.stroke()
    ctx.set_line_width(0.9); _rgb(ctx, mix(armor, (1, 0.9, 0.7), 0.22))
    for i in range(5):
        y = 16 + i * 10
        for j in range(6):
            x = -30 + j * 11 + (i % 2) * 5.5
            ctx.move_to(x, y); ctx.curve_to(x + 2, y + 7, x + 9, y + 7, x + 11, y)
    ctx.stroke()
    ctx.rectangle(-32, 4, 22, 58); _rgb(ctx, SHD, 0.25); ctx.fill()
    # cổ giao lĩnh: vạt trái (người) đè vạt phải thành chữ V, viền xanh
    ctx.move_to(-12, -20); ctx.line_to(6, 10); ctx.line_to(18, -20)
    ctx.set_line_width(9); _rgb(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(6); _rgb(ctx, blue); ctx.stroke()
    ctx.move_to(18, -20); ctx.line_to(6, 10)
    ctx.set_line_width(2); _rgb(ctx, mix(blue, (1, 1, 1), 0.35)); ctx.stroke()
    _seg(ctx, (-31, 8), (37, 8), 3, trim, outline=False)
    ctx.restore()
    ctx.save(); ctx.translate(2, -66 + br * 0.9)
    tilt = {"sad": 6, "fear": -4, "angry": -3, "shout": -6, "smile": -2}.get(expr, 2)
    ctx.rotate(math.radians(tilt))
    _head(ctx, skin, expr, mouth, look=0.4 if expr != "sad" else -0.4, blink=(ph % 1.0) > 0.95)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 = 1,8 m.
       view="bust": nửa người, gốc giữa ngực, đầu cao ~60 đơn vị."""
    ph = (ph or 0.0) % 1.0
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
