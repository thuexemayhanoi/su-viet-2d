# -*- coding: utf-8 -*-
"""NV122 – Hồ Quý Ly (Thái thượng hoàng nhà Hồ, 1406–1407). Già, mưu lược, áo bào tím viền vàng."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV122", "ten": "Hồ Quý Ly", "height": 1.0}
TAU = math.tau
RIM = (1.0, 0.93, 0.70)       # nắng từ phía trước-trên (bên phải)
SHD = (0.12, 0.03, 0.10)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _fill_grad(ctx, x0, x1, light, dark, lw=1.6):
    g = cairo.LinearGradient(x0, 0, x1, 0)
    g.add_color_stop_rgb(0, *dark)
    g.add_color_stop_rgb(1, *light)
    ctx.set_source(g); ctx.fill_preserve()
    ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _line(ctx, pts, w, rgb, a=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.set_line_width(w); ctx.set_line_cap(1); ctx.set_line_join(1); _c(ctx, rgb, a); ctx.stroke()


def _band(ctx, p, q, w, rgb):
    ctx.set_line_cap(0)
    for ww, cc in ((w + 2.4, OUTLINE), (w, rgb)):
        ctx.set_line_width(ww); _c(ctx, cc); ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()
    ctx.set_line_cap(1)


def _colors(kit):
    robe = mix(hex2rgb("#7D3C98"), hex2rgb(kit.get("mau_ao", "#6A1B9A")), 0.35)
    gold = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    skin = mix(hex2rgb(kit.get("mau_da", "#C68E5A")), (0.78, 0.66, 0.55), 0.25)
    return dict(robe=robe, gold=gold, skin=skin, hair=(0.88, 0.87, 0.84), hat=(0.09, 0.07, 0.08))


# ---------------------------------------------------------------- đầu
_EYE = dict(neutral=1.0, angry=0.75, determined=0.8, sad=0.8, shout=1.3, smile=0.45, fear=1.6)
_BROW = dict(neutral=(0.3, 0), angry=(3.0, 0.8), determined=(1.8, 0.4), sad=(-2.8, 0.2),
             shout=(2.6, -0.4), smile=(-0.6, -0.8), fear=(-2.4, -2.2))
# (độ mở, bề ngang) – rộng hơn để đọc được qua râu
_MOUTH = dict(X=(0.0, 4.4), A=(5.2, 5.0), E=(2.8, 6.2), I=(1.6, 6.4), O=(4.6, 3.4), U=(3.0, 2.2), F=(1.2, 4.8))


def _head(ctx, col, expr="neutral", mouth="X", closed=False, sway=0.0, blink=False):
    skin, hair = col["skin"], col["hair"]
    dskin = shade(skin, 0.68)
    _poly(ctx, [(-8, -6), (-10.5, 5), (-7, 7), (-5, 0)], shade(hair, 0.8), lw=1.2)
    ctx.move_to(-7, -9)
    ctx.curve_to(-2, -13, 8, -12, 10, -6)
    ctx.line_to(10.5, -2.5); ctx.line_to(13.8, 3.2); ctx.line_to(10.2, 4.6)
    ctx.line_to(10.2, 7.5)
    ctx.curve_to(9.5, 12, 6.5, 15, 2.5, 15)
    ctx.curve_to(-3.5, 14, -9, 8, -9, 0)
    ctx.curve_to(-9, -5, -8, -8, -7, -9)
    ctx.close_path()
    _fill_grad(ctx, -9, 12, mix(skin, (1, 0.95, 0.85), 0.18), dskin, 1.8)
    # bóng vành mũ đổ lên trán
    ctx.move_to(-8.5, -6); ctx.line_to(10.3, -6); ctx.curve_to(8, -3.6, 0, -3.4, -8.5, -3.2); ctx.close_path()
    _c(ctx, (0.25, 0.08, 0.05), 0.3); ctx.fill()
    ctx.move_to(-2, 1); ctx.curve_to(2, 3, 4, 7, 2.5, 12); ctx.curve_to(-3, 10, -5, 5, -2, 1)
    _c(ctx, (0.25, 0.1, 0.05), 0.24); ctx.fill()
    _line(ctx, [(10.8, -2), (13.3, 3.0)], 0.8, RIM, 0.75)
    _line(ctx, [(9.6, 8), (8.6, 12.5)], 0.7, RIM, 0.35)
    ctx.save(); ctx.translate(-5, 1); ctx.scale(0.7, 1.0); ctx.arc(0, 0, 3.4, 0, TAU); ctx.restore()
    _c(ctx, shade(skin, 0.85)); ctx.fill_preserve(); ctx.set_line_width(1); _c(ctx, OUTLINE); ctx.stroke()
    wr = shade(skin, 0.55)
    for y in (-8.2, -6.8):
        _line(ctx, [(1, y), (4, y - 0.5), (8, y + 0.2)], 0.6, wr)
    _line(ctx, [(10.4, 4.8), (8.8, 7.5), (8.4, 10)], 0.7, wr)
    eh = 0.0 if (closed or blink) else _EYE.get(expr, 1.0)
    for ex, sc in ((5.0, 1.0), (10.2, 0.55)):
        w = 2.3 * sc
        y0 = -2.0 - (0.4 if expr == "smile" else 0)
        if eh < 0.3:
            cv = -0.9 if expr == "smile" else 0.6
            _line(ctx, [(ex - w, y0), (ex, y0 + cv), (ex + w, y0)], 1.0, OUTLINE)
            continue
        ctx.move_to(ex - w, y0); ctx.curve_to(ex - w * 0.4, y0 - eh * 1.3, ex + w * 0.5, y0 - eh * 1.2, ex + w, y0 + 0.2)
        ctx.curve_to(ex + w * 0.4, y0 + eh * 0.9, ex - w * 0.4, y0 + eh * 0.9, ex - w, y0); ctx.close_path()
        _c(ctx, (0.93, 0.89, 0.80)); ctx.fill()
        ir = min(0.95, 0.45 + eh * 0.5) * sc
        _circle(ctx, ex + 0.6 * sc, y0, ir, (0.10, 0.06, 0.03), outline=False)
        _circle(ctx, ex + 0.9 * sc, y0 - 0.4, 0.3 * sc, (1, 1, 1), outline=False)
        _line(ctx, [(ex - w, y0), (ex, y0 - eh * 1.05), (ex + w, y0 + 0.1)], 0.9, OUTLINE)
        _line(ctx, [(ex - w * 0.7, y0 - eh * 1.05 - 0.9), (ex + w * 0.5, y0 - eh * 1.05 - 0.6)], 0.45, wr)
    bi, bo = _BROW.get(expr, (0, 0))
    _seg(ctx, (1.6, -5.0 + bo - bi * 0.3), (7.8, -5.0 + bo + bi), 1.5, hair)
    _seg(ctx, (9.3, -5.0 + bo + bi * 0.8), (11.8, -5.4 + bo), 1.0, hair)
    # râu cằm – bắt đầu thấp hơn để lộ miệng
    bx = 5 + sway
    ctx.move_to(2.5, 14.0)
    ctx.curve_to(3, 18, bx - 1, 24, bx - 0.5, 31)
    ctx.curve_to(bx + 2, 25, 9.0, 18, 9.0, 14.2)
    ctx.close_path(); _fill_grad(ctx, 1.5, 10, hair, shade(hair, 0.72), 1.2)
    _line(ctx, [(4.5, 17), (bx, 26)], 0.5, shade(hair, 0.6))
    op, wd = _MOUTH.get(mouth, _MOUTH["X"])
    if closed:
        op = 0
    if expr == "shout":
        op, wd = op + 2.6, wd + 1.0
    elif expr == "fear":
        op += 1.0
    curve = {"smile": -1.4, "sad": 1.3, "angry": 1.0, "determined": 0.6}.get(expr, 0.0)
    mx, my = 6.8, 10.6
    if op < 0.3:
        _line(ctx, [(mx - wd / 2, my + curve), (mx, my), (mx + wd / 2, my + curve * 0.7)], 1.4, OUTLINE)
    else:
        ctx.save(); ctx.translate(mx, my + op * 0.3); ctx.scale(wd / 2, op / 2); ctx.arc(0, 0, 1, 0, TAU)
        ctx.restore(); _c(ctx, (0.28, 0.05, 0.06)); ctx.fill_preserve()
        ctx.set_line_width(1.2); _c(ctx, OUTLINE); ctx.stroke()
        if mouth in ("A", "E", "I", "F") or expr == "shout":
            ctx.rectangle(mx - wd * 0.35, my - op * 0.2, wd * 0.7, 0.9); _c(ctx, (0.94, 0.90, 0.78)); ctx.fill()
        if mouth in ("A", "O") or expr == "shout":
            _circle(ctx, mx, my + op * 0.62, op * 0.24, (0.80, 0.32, 0.32), outline=False)
    if mouth == "F" and not closed:
        _line(ctx, [(mx - 1.8, my + 1.4), (mx + 2.0, my + 1.2)], 1.4, shade(skin, 0.8))
    # ria mép mảnh, cong lên trên khóe miệng
    _line(ctx, [(10.6, 7.0), (8.0, 7.7), (4.6, 8.3), (2.4, 11.5)], 1.0, hair)
    _line(ctx, [(10.6, 7.0), (11.6, 9.8), (11.2, 13.5)], 0.8, shade(hair, 0.85))
    _poly(ctx, [(-9.5, -8), (-24, -11), (-24, -8.4), (-9.5, -6)], col["hat"], lw=1.1)
    ctx.move_to(-10, -6.5); ctx.curve_to(-10, -18, 10, -19, 11, -6.5); ctx.close_path()
    _fill_grad(ctx, -10, 11, (0.28, 0.22, 0.26), col["hat"], 1.6)
    _line(ctx, [(4, -15.5), (9, -11), (10.3, -7.5)], 0.9, RIM, 0.5)
    _poly(ctx, [(-10, -9), (11, -9), (11, -6), (-10, -6)], col["gold"], lw=1.1)
    _circle(ctx, 3, -12.5, 1.8, col["gold"], lw=0.9)
    _circle(ctx, 3, -12.5, 0.8, (0.85, 0.15, 0.15), outline=False)


# ---------------------------------------------------------------- tư thế
def _pose(anim, ph, expr):
    s = math.sin(TAU * ph)
    p = dict(lean=7, bob=0.5 * s, legF=0, legB=0, armF=(25, 95), armB=(-20, -50), rot=0,
             closed=False, sway=0.6 * s, tilt=0, hs=0.72)
    if anim in ("walk", "run"):
        run = anim == "run"
        amp = 30 if run else 16
        p["legF"], p["legB"] = amp * s, -amp * s
        p["bob"] = (3.0 if run else 1.4) * abs(s)
        p["lean"] = 17 if run else 9
        p["armF"] = (20 - (30 if run else 12) * s, 60 if run else 80)
        p["armB"] = (-15 + (30 if run else 10) * s, 40 if run else -50)
        p["sway"] = -2.5 * s if run else -1 * s
        p["tilt"] = 2.5 * abs(s) - 1.2          # đầu nhún ngược nhịp bước
    elif anim == "attack":            # lấy đà rồi chỉ tay ra lệnh
        if ph < 0.15:
            k = -0.3 * ph / 0.15
        elif ph < 0.5:
            k = math.sin(math.pi * 0.5 * (ph - 0.15) / 0.35)
        else:
            k = 1.0 - 0.8 * min(1.0, (ph - 0.5) / 0.3)
        p["armF"] = (55 + 40 * k, 25 - 20 * k)
        p["lean"] = 9 + 8 * k
        p["legF"] = 14 * max(0.0, k)
        p["tilt"] = -4 * k
    elif anim in ("die", "dead"):
        k = 1.0 if anim == "dead" else min(1.0, ph * 1.4)
        p["rot"] = -88 * k * k
        p["armF"] = (40 + 70 * k, 30); p["armB"] = (-40 - 60 * k, 20)
        p["legF"] = 15 * k; p["bob"] = -6 * k
        p["closed"] = k > 0.6
        p["tilt"] = 15 * k
    elif anim == "idle":
        p["armF"] = (28, 118 + 8 * s)   # vuốt râu suy tính
    return p


def _bust_pose(p, expr, ph):
    s = math.sin(TAU * ph)
    p["hs"] = 0.95
    if expr in ("angry", "shout"):
        p["armF"] = (95, -5 + 4 * s); p["lean"] = 12; p["tilt"] = -8 if expr == "shout" else 3
    elif expr == "determined":
        p["armF"] = (40, 75); p["lean"] = 10; p["tilt"] = 4
    elif expr == "sad":
        p["armF"] = (10, 20); p["lean"] = 16; p["tilt"] = 14
    elif expr == "fear":              # giơ tay chắn trước ngực, không che mặt
        p["armF"] = (62, 70 + 5 * s); p["lean"] = -6; p["tilt"] = -7
    elif expr == "smile":
        p["armF"] = (28, 118 + 8 * s); p["tilt"] = -5; p["lean"] = 4
    else:
        p["armF"] = (28, 118 + 8 * s)
    return p


# ---------------------------------------------------------------- thân
def _arm(ctx, sh, a, robe, gold, skin, back=False):
    e = _pt(sh, a[0], 15)
    ang = a[0] + a[1]
    h = _pt(e, ang, 13)
    col = shade(robe, 0.55) if back else robe
    _seg(ctx, sh, e, 10, col)
    _seg(ctx, e, h, 11, col)
    _poly(ctx, [e, h, (h[0] - 2, h[1] + 7), (e[0] - 3, e[1] + 6)], shade(col, 0.82), lw=1.2)
    if back:
        return h
    _line(ctx, [_pt(sh, a[0] + 90, 3.5), _pt(e, a[0] + 90, 3.5)], 1.2, RIM, 0.35)
    _band(ctx, _pt(e, ang, 10.5), h, 11, gold)
    hand = _pt(e, ang, 16)
    _seg(ctx, h, hand, 4.5, skin)
    _circle(ctx, hand[0], hand[1], 3.6, skin, lw=1)
    _circle(ctx, hand[0] + 1, hand[1] - 1, 1.2, mix(skin, RIM, 0.5), outline=False)
    return hand


def _foot(ctx, x, y, dark=False):
    _poly(ctx, [(x - 4, y - 4), (x + 7, y - 4), (x + 10, y - 1), (x + 9, y + 1), (x - 4, y + 1)],
          (0.12, 0.08, 0.06) if dark else (0.22, 0.14, 0.10), lw=1)
    _seg(ctx, (x - 2, y - 3.5), (x + 6, y - 3.5), 1, (0.75, 0.6, 0.25), outline=False)


def _body(ctx, kit, p, expr, mouth, ph, bust=False):
    col = _colors(kit)
    robe, gold, skin = col["robe"], col["gold"], col["skin"]
    lean = p["lean"]
    hip = (0, -48 - p["bob"])
    sh = _pt(hip, 180 + lean, 29)
    head = _pt(sh, 180 + lean - 4, 14 + (p["hs"] - 0.72) * 14)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    _arm(ctx, sh, p["armB"], robe, gold, skin, back=True)
    fB = _pt(hip, p["legB"], 47); fF = _pt(hip, p["legF"], 47)
    if not bust:
        _foot(ctx, fB[0], min(0, fB[1] + 1), dark=True)
    hw = 19 + 0.25 * abs(p["legF"] - p["legB"])
    hx = (fF[0] + fB[0]) / 2
    hy = -2
    sw = 2.5 * math.sin(TAU * ph + 1) + 0.12 * (p["legF"] - p["legB"])
    pts = [(sh[0] - 9 * n[0], sh[1] - 9 * n[1]), (hip[0] - 13, hip[1]), (hx - hw + sw, hy),
           (hx + hw + sw, hy - 1), (hip[0] + 13, hip[1]), (sh[0] + 10 * n[0], sh[1] + 10 * n[1])]
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    _fill_grad(ctx, -18, 18, mix(robe, (1, 0.9, 1), 0.15), shade(robe, 0.55), 2)
    _line(ctx, [(pts[5][0] - 1.5, pts[5][1] + 2), (pts[4][0] - 1.5, pts[4][1]), (pts[3][0] - 2, pts[3][1] - 2)],
          1.6, RIM, 0.5)
    _seg(ctx, (hx - hw + sw + 1, hy - 2), (hx + hw + sw - 1, hy - 3), 3, gold, outline=False)
    _seg(ctx, (hip[0] + 8, hip[1] - 1), (hx + hw * 0.45 + sw, hy - 2), 2, shade(gold, 0.85), outline=False)
    nk = _pt(sh, 180 + lean, 1)
    _line(ctx, [(nk[0] - 4 * n[0], nk[1] - 4 * n[1]), (hip[0] + 9, hip[1] - 6)], 3.2, gold)
    _line(ctx, [(nk[0] + 5 * n[0], nk[1] + 5 * n[1]), (nk[0] - 2 * n[0], nk[1] + 4)], 2.4, shade(gold, 0.8))
    mid = mix(hip, sh, 0.55)
    _circle(ctx, mid[0] + 2, mid[1], 5, shade(gold, 0.9), lw=1)
    _circle(ctx, mid[0] + 2, mid[1], 2.5, shade(robe, 0.8), outline=False)
    for dx in (-8, 7):
        _circle(ctx, hip[0] + dx + sw * 0.5, hip[1] + 26, 2.2, shade(gold, 0.75), outline=False)
    _seg(ctx, (hip[0] - 13, hip[1] - 2), (hip[0] + 13, hip[1] - 3), 4, (0.25, 0.45, 0.32))
    _circle(ctx, hip[0] + 8, hip[1] - 2.5, 2, gold, outline=False)
    # mặt tối phía sau, bóng đai lưng, bóng cằm
    ctx.move_to(*pts[0]); ctx.line_to(*pts[1]); ctx.line_to(*pts[2]); ctx.line_to(hx - hw * 0.5, hy)
    ctx.line_to(hip[0] - 6, hip[1]); ctx.close_path(); _c(ctx, SHD, 0.3); ctx.fill()
    ctx.move_to(hip[0] - 13, hip[1] + 1); ctx.line_to(hip[0] + 13, hip[1]); ctx.line_to(hip[0] + 14, hip[1] + 4)
    ctx.line_to(hip[0] - 14, hip[1] + 5); ctx.close_path(); _c(ctx, SHD, 0.25); ctx.fill()
    ctx.save(); ctx.translate(sh[0] + 2, sh[1] + 4); ctx.scale(8, 3.5); ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore(); _c(ctx, SHD, 0.3); ctx.fill()
    if not bust:
        _foot(ctx, fF[0], min(0, fF[1] + 1))
    _seg(ctx, sh, _pt(sh, 180 + lean, 6), 7, shade(skin, 0.7))
    ctx.save(); ctx.translate(*head); ctx.rotate(math.radians(lean * 0.4 + p["tilt"]))
    ctx.scale(p["hs"], p["hs"])
    blink = (ph % 1.0) > 0.93 and expr not in ("fear", "shout")
    _head(ctx, col, expr, mouth, p["closed"], p["sway"], blink)
    ctx.restore()
    _arm(ctx, _pt(sh, 0, 1), p["armF"], robe, gold, skin)


def _shadow(ctx, w, alpha=0.3):
    ctx.save(); ctx.translate(-12, 0); ctx.scale(w, 4.5)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
    g.add_color_stop_rgba(0, 0.08, 0.05, 0.05, alpha)
    g.add_color_stop_rgba(0.6, 0.08, 0.05, 0.05, alpha * 0.6)
    g.add_color_stop_rgba(1, 0.08, 0.05, 0.05, 0)
    ctx.set_source(g); ctx.arc(0, 0, 1, 0, TAU); ctx.fill(); ctx.restore()


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 đơn vị = 1,8 m.
       view="bust": nửa người, gốc ở giữa ngực, đầu cao ~60 đơn vị."""
    kit = kit or {}
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        p = _bust_pose(_pose("idle", ph, expr), expr, ph)
        ctx.scale(2.3, 2.3)
        ctx.translate(0, 70)
        ctx.rectangle(-60, -140, 120, 104)     # cắt ngang thắt lưng, không tràn xuống
        ctx.clip()
        _body(ctx, kit, p, expr, mouth, ph, bust=True)
        ctx.restore()
        return
    if expr == "neutral":
        expr = {"attack": "angry", "run": "fear", "die": "fear", "dead": "sad"}.get(anim, "neutral")
    if anim == "attack" and mouth == "X":
        mouth = "A" if 0.15 < ph < 0.55 else "X"
    p = _pose(anim, ph, expr)
    lying = abs(p["rot"]) / 88.0
    _shadow(ctx, 24 + 40 * lying, 0.36)
    if p["rot"]:
        ctx.translate(-4 * lying, -3 * lying)
        ctx.rotate(math.radians(p["rot"]))
    _body(ctx, kit, p, expr, mouth, ph)
    ctx.restore()
