# -*- coding: utf-8 -*-
"""NV111 – Hốt Tất Liệt (Kublai), Hoàng đế Nguyên. Béo, long bào vàng viền lông chồn, mũ lông, ngai ở Đại Đô."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV111", "ten": "Hốt Tất Liệt", "height": 1.02}
TAU = math.tau
ROBE = hex2rgb("#D4AC0D")
FUR = (0.93, 0.90, 0.83)
BOOT = (0.13, 0.10, 0.09)
HAIR = (0.16, 0.13, 0.12)
BEARD = (0.30, 0.27, 0.25)
LIGHT = (1.0, 0.97, 0.88)


def _src(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _gfill(ctx, col, x0, y0, x1, y1, lw=2.0):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    a = mix(col, LIGHT, 0.22); b = shade(col, 0.62)
    g.add_color_stop_rgb(0, *a); g.add_color_stop_rgb(1, *b)
    ctx.set_source(g); ctx.fill_preserve()
    ctx.set_line_width(lw); _src(ctx, OUTLINE); ctx.stroke()


def _ffill(ctx, col, lw=1.5):
    _src(ctx, col); ctx.fill_preserve(); ctx.set_line_width(lw); _src(ctx, OUTLINE); ctx.stroke()


def _ell(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()


def _dots(ctx, pts, r, col=OUTLINE):
    """vẽ nhiều chấm bằng một lệnh tô (nhanh)."""
    for x, y in pts:
        ctx.move_to(x + r, y); ctx.arc(x, y, r, 0, TAU)
    _src(ctx, col); ctx.fill()


# ------------------------------------------------------------ tư thế
def _pose(anim, ph):
    s = math.sin(TAU * ph)
    P = dict(bob=0.0, lean=0.0, lF=4.0, lB=-4.0, aF=(22, 48), aB=(12, 35), rot=0.0, sway=0.0, lift=0.0, tilt=0.0)
    if anim == "idle":
        P["bob"] = 0.7 * s; P["aF"] = (22 + 3 * s, 50); P["tilt"] = 1.5 * s
    elif anim == "walk":
        P["lF"] = 16 * s; P["lB"] = -16 * s; P["bob"] = 1.8 * abs(s); P["sway"] = 2.5 * s
        P["aF"] = (20 - 12 * s, 45); P["aB"] = (14 + 12 * s, 35); P["lean"] = 3; P["tilt"] = 2 * s
    elif anim == "run":
        P["lF"] = 28 * s; P["lB"] = -28 * s; P["bob"] = 3.5 * abs(s); P["lean"] = 10; P["sway"] = 3 * s
        P["aF"] = (25 - 28 * s, 75); P["aB"] = (25 + 28 * s, 75); P["lift"] = 2 * abs(s); P["tilt"] = -4
    elif anim == "attack":   # vung tay ra lệnh tiến quân
        k = min(1.0, ph / 0.3)
        if ph > 0.8:
            k = max(0.0, (1 - ph) / 0.2)
        k = k * k * (3 - 2 * k)
        P["aF"] = (25 + 80 * k, 45 - 45 * k); P["aB"] = (12 + 8 * k, 40)
        P["lean"] = 6 * k; P["bob"] = -1.0 * k; P["lF"] = 4 + 8 * k; P["tilt"] = -5 * k
    elif anim == "die":
        k = min(1.0, ph * 1.25); kk = k * k
        P["rot"] = -88 * kk; P["aF"] = (20 + 70 * k, 40 - 20 * k); P["aB"] = (12 + 50 * k, 30)
        P["lF"] = 4 + 14 * k; P["tilt"] = 10 * k
    elif anim == "dead":
        P["rot"] = -88; P["aF"] = (90, 20); P["aB"] = (62, 30); P["lF"] = 18; P["tilt"] = 10
    return P


# ------------------------------------------------------------ miệng
def _mouth(ctx, mx, my, mouth, expr):
    dark, tongue, teeth = (0.30, 0.06, 0.05), (0.85, 0.38, 0.36), (0.98, 0.96, 0.92)
    if expr == "shout" and mouth in ("X", "F"):
        mouth = "A"
    big = 1.25 if expr == "shout" else 1.0
    if mouth == "X":
        cv = {"smile": -2.0, "sad": 1.6, "angry": 1.0, "fear": 1.0, "determined": 0.4}.get(expr, 0.2)
        ctx.move_to(mx - 4, my + cv * 0.5)
        ctx.curve_to(mx - 1.3, my - cv * 0.7, mx + 1.3, my - cv * 0.7, mx + 3.4, my + cv * 0.5)
        ctx.set_line_width(1.5); _src(ctx, OUTLINE); ctx.stroke()
        return 0.0
    dims = {"A": (4.0, 4.4), "E": (4.6, 2.4), "I": (4.6, 1.4), "O": (3.0, 3.8), "U": (1.9, 2.3), "F": (4.0, 1.5)}
    w, h = dims.get(mouth, (3.4, 2.2))
    w *= big * (1.15 if expr == "smile" else 1.0); h *= big
    _ell(ctx, mx, my + h * 0.35, w, h)
    _src(ctx, dark); ctx.fill_preserve(); ctx.set_line_width(1.3); _src(ctx, OUTLINE); ctx.stroke()
    if mouth == "A":
        _ell(ctx, mx + 0.3, my + h * 1.0, w * 0.6, h * 0.35); _src(ctx, tongue); ctx.fill()
    if mouth in ("E", "I", "A"):
        ctx.rectangle(mx - w * 0.7, my - h * 0.6, w * 1.4, min(1.4, h * 0.45)); _src(ctx, teeth); ctx.fill()
    if mouth == "F":
        ctx.rectangle(mx - w * 0.7, my - 0.8, w * 1.4, 1.3); _src(ctx, teeth); ctx.fill()
        ctx.move_to(mx - w, my + 1.6); ctx.curve_to(mx - 1, my + 0.4, mx + 1, my + 0.4, mx + w, my + 1.6)
        ctx.set_line_width(1.8); _src(ctx, (0.66, 0.36, 0.30)); ctx.stroke()
    if mouth in ("O", "U"):   # môi tròn chu ra
        _ell(ctx, mx, my + h * 0.35, w + 0.9, h + 0.9)
        ctx.set_line_width(1.4); _src(ctx, (0.62, 0.32, 0.28)); ctx.stroke()
    return {"A": 2.6, "O": 1.8, "E": 0.8, "U": 0.8}.get(mouth, 0.3) * big


# ------------------------------------------------------------ đầu
def _head(ctx, hx, hy, skin, expr, mouth, blink=False):
    r = 11.0
    _ell(ctx, hx - 8, hy + 5, 3.2, 4.5); ctx.set_line_width(2.6); _src(ctx, OUTLINE); ctx.stroke()
    _ell(ctx, hx - 8, hy + 5, 3.2, 4.5); ctx.set_line_width(1.4); _src(ctx, HAIR); ctx.stroke()
    jaw = {"A": 2.4, "O": 1.6, "E": 0.7, "U": 0.7}.get(mouth, 0.0) + (1.2 if expr == "shout" else 0)
    ctx.arc(hx, hy, r, 0, TAU)
    _gfill(ctx, skin, hx - r, hy - r, hx + r, hy + r)
    _ell(ctx, hx + 2.5, hy + 8 + jaw * 0.5, 9.5, 5.5 + jaw * 0.5)
    _gfill(ctx, skin, hx - 6, hy + 3, hx + 10, hy + 14, 1.6)
    ctx.arc(hx, hy, r - 1.2, 0.3, 2.6); _src(ctx, skin); ctx.fill()
    # mặt tối phía sau (nguồn sáng phía trước-trên)
    ctx.arc(hx - 1.5, hy + 1, r - 1, 1.7, 4.4); _src(ctx, shade(skin, 0.62), 0.55); ctx.fill()
    _ell(ctx, hx + 3, hy + 12 + jaw, 7, 2.2); _src(ctx, shade(skin, 0.6), 0.45); ctx.fill()
    _ell(ctx, hx - 3.5, hy + 1, 2.4, 3.4); _ffill(ctx, shade(skin, 0.85), 1.2)
    _circle(ctx, hx - 3.8, hy + 5.6, 1.3, (0.95, 0.78, 0.2), lw=0.8)
    if expr in ("smile", "angry", "shout"):
        _ell(ctx, hx + 5, hy + 4, 3.2, 1.8)
        _src(ctx, (0.85, 0.30, 0.22), 0.35 if expr == "smile" else 0.5); ctx.fill()
    # mắt (to hơn, mí trên đậm để đọc ở cỡ nhỏ)
    ex, ey = hx + 5.3, hy - 0.8
    oh = {"fear": 2.6, "shout": 2.2, "angry": 1.2, "determined": 1.3, "sad": 1.3, "smile": 0.5}.get(expr, 1.6)
    if blink:
        oh = 0.0
    if oh > 0.3:
        ctx.move_to(ex - 3.4, ey); ctx.curve_to(ex - 1.2, ey - oh * 1.3, ex + 1.8, ey - oh * 1.3, ex + 3.6, ey)
        ctx.curve_to(ex + 1.8, ey + oh * 0.9, ex - 1.2, ey + oh * 0.9, ex - 3.4, ey)
        _src(ctx, (0.98, 0.96, 0.92)); ctx.fill()
        pr = 1.5 if expr != "fear" else 1.0
        _circle(ctx, ex + 1.1, ey - 0.1, pr, (0.08, 0.05, 0.03), outline=False)
        _circle(ctx, ex + 1.5, ey - 0.7, 0.45, (1, 1, 1), outline=False)
        ctx.move_to(ex - 3.6, ey + 0.3); ctx.curve_to(ex - 1.2, ey - oh * 1.45, ex + 1.8, ey - oh * 1.45, ex + 3.9, ey - 0.3)
        ctx.set_line_width(1.6); _src(ctx, OUTLINE); ctx.stroke()
    else:
        cv = -1.8 if expr == "smile" else 0.7
        ctx.move_to(ex - 3.4, ey); ctx.curve_to(ex - 1.2, ey + cv, ex + 1.8, ey + cv, ex + 3.6, ey)
        ctx.set_line_width(1.6); _src(ctx, OUTLINE); ctx.stroke()
    # lông mày dày
    by = ey - 4.2
    inner, outer = {"angry": (2.8, -1.4), "determined": (1.6, -0.6), "sad": (-2.2, 1.0),
                    "fear": (-2.0, -0.6), "shout": (2.4, -1.6), "smile": (-0.8, -0.6)}.get(expr, (0.3, 0.0))
    if expr == "fear":
        by -= 1.2
    _seg(ctx, (ex - 4, by - outer), (ex + 3.8, by + inner), 2.6, HAIR, outline=False)
    # mũi to + bóng đổ dưới mũi
    _poly(ctx, [(hx + 9.5, hy - 1.5), (hx + 13.8, hy + 3.2), (hx + 13, hy + 4.4), (hx + 9.6, hy + 4.2)],
          shade(skin, 0.95), lw=1.1)
    _ell(ctx, hx + 11, hy + 5.4, 2.2, 0.7); _src(ctx, shade(skin, 0.55), 0.5); ctx.fill()
    mx, my = hx + 8.2, hy + 8.6 + jaw * 0.4
    _mouth(ctx, mx, my, mouth, expr)
    # ria mép rủ hai bên, đặt cao và để hở miệng
    droop = 0.4 if expr == "smile" else 1.0
    for sgn in (-1, 1):
        x0 = mx + sgn * 1.8
        ctx.move_to(x0, my - 3.6)
        ctx.curve_to(x0 + sgn * 3.2, my - 4.0, x0 + sgn * 4.6, my - 1, x0 + sgn * 4.8, my + 2.5 * droop + 1.5 + jaw * 0.5)
        ctx.set_line_width(2.8); _src(ctx, OUTLINE); ctx.stroke_preserve()
        ctx.set_line_width(1.6); _src(ctx, BEARD); ctx.stroke()
    cy0 = my + 5 + jaw
    _poly(ctx, [(mx - 3, cy0), (mx + 2.2, cy0), (mx + 0.5, cy0 + 7)], BEARD, lw=1.0)
    if expr == "fear":
        _poly(ctx, [(hx + 2, hy - 8), (hx + 3.2, hy - 5), (hx + 0.8, hy - 5)], (0.7, 0.85, 1.0), lw=0.6)
    if expr == "sad":
        _circle(ctx, ex + 1.5, ey + 3.4, 0.9, (0.7, 0.85, 1.0), lw=0.5)
    # mũ hoàng đế Nguyên
    cx, cy = hx - 0.5, hy - 7.5
    ctx.arc(cx, cy, 10.5, math.pi, TAU); ctx.close_path()
    _gfill(ctx, (0.80, 0.62, 0.14), cx - 10, cy - 10, cx + 10, cy, 1.6)
    for dx in (-5, 0, 5):
        ctx.move_to(cx + dx, cy - math.sqrt(110 - dx * dx) + 1); ctx.line_to(cx + dx * 1.2, cy)
    ctx.set_line_width(0.8); _src(ctx, (0.55, 0.38, 0.08)); ctx.stroke()
    _ell(ctx, cx, cy, 15.5, 3.6); _gfill(ctx, FUR, cx - 15, cy - 3, cx + 15, cy + 3, 1.6)
    _dots(ctx, [(cx - 12 + i * 4, cy + (0.8 if i % 2 else -0.8)) for i in range(7)], 0.55)
    _seg(ctx, (cx, cy - 10.5), (cx, cy - 14), 1.6, (0.85, 0.66, 0.15))
    _circle(ctx, cx, cy - 15.5, 2.0, (0.78, 0.10, 0.10), lw=1.0)
    _circle(ctx, cx - 0.6, cy - 16.1, 0.6, (1, 0.7, 0.7), outline=False)


# ------------------------------------------------------------ thân
def _arm(ctx, sh, a, col, skin, front=True):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 14)
    _seg(ctx, sh, e, 13, col)
    _seg(ctx, e, h, 11.5, shade(col, 0.92))
    if front:
        _seg(ctx, (sh[0] - 2, sh[1] + 1), (e[0] - 2, e[1]), 3, mix(col, LIGHT, 0.35), outline=False)
    cuff = _pt(e, a[0] + a[1], 11)
    _circle(ctx, cuff[0], cuff[1], 6.2, FUR if front else shade(FUR, 0.78), lw=1.4)
    hand = _pt(e, a[0] + a[1], 16)
    _circle(ctx, hand[0], hand[1], 4.3, skin if front else shade(skin, 0.8), lw=1.3)
    if front:
        _circle(ctx, hand[0] + 1.5, hand[1] + 1.5, 1.2, (0.2, 0.65, 0.4), lw=0.6)


def _leg(ctx, ang, col, lift=0.0):
    f = _pt((0, -40), ang, 39 - lift)
    _seg(ctx, (0, -40), f, 12, col)
    _poly(ctx, [(f[0] - 6, f[1] - 9), (f[0] + 5, f[1] - 9), (f[0] + 7, f[1] - 3), (f[0] + 12, f[1] - 5),
                (f[0] + 10, f[1] + 1), (f[0] - 6, f[1] + 1)], col, lw=1.4)


def _body(ctx, kit, P, skin, upper_only=False):
    sw = P["sway"]
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    _arm(ctx, (1, -78), P["aB"], shade(ROBE, 0.7), skin, front=False)
    if not upper_only:
        _leg(ctx, P["lB"], shade(BOOT, 0.8))
        _leg(ctx, P["lF"], BOOT, P["lift"])
    hem = -9
    ctx.move_to(-11, -82)
    ctx.curve_to(-20, -72, -26, -40, -25 - sw, hem)
    ctx.line_to(27 + sw, hem)
    ctx.curve_to(44, -28, 42, -64, 13, -82)
    ctx.close_path()
    _gfill(ctx, ROBE, -26, -85, 42, -5, 2.4)
    ctx.move_to(11, -80); ctx.curve_to(4, -70, 2, -62, 4, -55); ctx.line_to(7 + sw * 0.5, hem)
    ctx.set_line_width(2.2); _src(ctx, shade(trim, 0.75)); ctx.stroke()
    # mặt tối lưng + bụng
    ctx.move_to(-11, -80); ctx.curve_to(-20, -70, -25, -40, -24 - sw, hem + 1)
    ctx.line_to(-16 - sw, hem + 1); ctx.curve_to(-17, -40, -13, -68, -6, -80)
    _src(ctx, shade(ROBE, 0.5), 0.45); ctx.fill()
    ctx.move_to(30, -60); ctx.curve_to(42, -45, 40, -22, 27 + sw, hem + 1)
    ctx.line_to(18 + sw, hem + 1); ctx.curve_to(30, -25, 32, -45, 30, -60)
    _src(ctx, shade(ROBE, 0.55), 0.5); ctx.fill()
    _circle(ctx, 20, -62, 7.5, mix(ROBE, (1, 0.9, 0.5), 0.3), lw=1.2)
    ctx.arc(20, -62, 4.6, 0.3, 5.2); ctx.set_line_width(1.5); _src(ctx, (0.62, 0.36, 0.05)); ctx.stroke()
    _circle(ctx, 23.5, -64, 1.4, (0.75, 0.15, 0.1), outline=False)
    ctx.move_to(-23, -45); ctx.curve_to(0, -41, 25, -41, 40, -47)
    ctx.set_line_width(7); _src(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(5); _src(ctx, (0.62, 0.12, 0.10)); ctx.stroke()
    for x in (6, 18, 30):
        ctx.rectangle(x - 2, -46.5, 4, 4)
    _ffill(ctx, (0.30, 0.68, 0.48), 0.8)
    if not upper_only:
        _poly(ctx, [(-26 - sw, hem - 6), (28 + sw, hem - 6), (28 + sw, hem + 1), (-26 - sw, hem + 1)], FUR, lw=1.6)
        _dots(ctx, [(-22 - sw + i * (48 + 2 * sw) / 8, hem - 2.5) for i in range(9)], 0.8)
    _ell(ctx, 2, -80, 15, 6)
    _gfill(ctx, FUR, -13, -86, 17, -74, 1.8)
    _dots(ctx, [(-8 + i * 5, -79 + (i % 2)) for i in range(5)], 0.7)


def _figure(ctx, kit, P, skin, expr, mouth, blink, upper_only=False):
    ctx.save()
    ctx.translate(0, -P["bob"])
    ctx.translate(0, -42); ctx.rotate(math.radians(P["lean"])); ctx.translate(0, 42)
    _body(ctx, kit, P, skin, upper_only)
    ctx.save()
    ctx.translate(6, -84); ctx.rotate(math.radians(P["tilt"])); ctx.translate(-6, 84)
    _head(ctx, 6, -92, skin, expr, mouth, blink)
    ctx.restore()
    _arm(ctx, (3, -77), P["aF"], ROBE, skin, front=True)
    ctx.restore()


def _throne(ctx):
    gold, red = (0.85, 0.66, 0.15), (0.55, 0.10, 0.08)
    ctx.rectangle(-34, -135, 68, 110); _gfill(ctx, gold, -34, -135, 34, -25, 2.2)
    ctx.rectangle(-27, -127, 54, 100); _gfill(ctx, red, -27, -127, 27, -27, 1.5)
    for sx in (-1, 1):
        _circle(ctx, sx * 36, -134, 6, gold, lw=1.6)
        _circle(ctx, sx * 36 + 2, -135, 1.2, (0.1, 0.05, 0.02), outline=False)
    # hoa văn mây cuốn trên tựa ngai (không phải hào quang)
    for x in (-14, 14):
        ctx.move_to(x - 6, -118); ctx.curve_to(x - 6, -124, x + 6, -124, x + 4, -118)
    ctx.set_line_width(1.6); _src(ctx, gold); ctx.stroke()
    ctx.rectangle(-34, -135, 68, 110); _src(ctx, (0.1, 0.05, 0.1), 0.18); ctx.fill()


# ------------------------------------------------------------ API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
       anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
       view="bust": cận cảnh nửa người, gốc ở giữa ngực.
       expr: neutral | angry | determined | sad | shout | smile | fear
       mouth: X (m,b,p) | A (a,ă,â) | E (e,ê) | I (i,y) | O (o,ô,ơ) | U (u,ư) | F (ph,v)."""
    kit = kit or {}
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    ph = ph % 1.0 if anim != "dead" else ph
    P = _pose(anim, ph)
    blink = (anim in ("idle", "walk") and 0.93 < ph < 0.99) or anim == "dead"
    if anim in ("die", "dead") and expr == "neutral":
        expr = "fear" if anim == "die" else "sad"
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        ctx.scale(2.35, 2.35)
        ctx.translate(-4, 66)
        _throne(ctx)
        ctx.save()
        ctx.rectangle(-120, -200, 240, 172); ctx.clip()
        Pb = dict(P); Pb["rot"] = 0; Pb["lF"] = Pb["lB"] = 0; Pb["sway"] = 0
        s = math.sin(TAU * ph)
        if anim != "attack":
            Pb["aF"] = (22 + 2 * s, 55); Pb["aB"] = (12, 40)
            Pb["lean"] = {"shout": 5, "angry": 3, "fear": -3, "sad": 2}.get(expr, 0)
            Pb["tilt"] = {"sad": 6, "fear": -4, "smile": -3, "shout": -3, "determined": -2}.get(expr, 0) + 1.2 * s
        if mouth in ("A", "O") or expr == "shout":
            Pb["tilt"] -= 1.5
        Pb["bob"] = 0.6 * s
        _figure(ctx, kit, Pb, skin, expr, mouth, blink, upper_only=True)
        ctx.restore()
        ctx.restore()
        return
    k = min(1.0, abs(P["rot"]) / 88.0)
    _ell(ctx, 6 - 30 * k, 0, 34 + 30 * k, 5 + 2 * k)
    _src(ctx, (0, 0, 0), 0.28); ctx.fill()
    if P["rot"]:
        ctx.translate(-16, -16 * k)
        ctx.rotate(math.radians(P["rot"]))
        ctx.translate(16, 0)
    _figure(ctx, kit, P, skin, expr, mouth, blink)
    ctx.restore()
