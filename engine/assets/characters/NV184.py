# -*- coding: utf-8 -*-
"""NV184 - Càn Long, hoàng đế Thanh (năm 1788), mặc long bào vàng (#F4D03F).
Cutout bằng cairo. Ánh sáng: một nguồn từ trên-trái; mặt tối bên phải và dưới."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

TAU = math.tau
META = {"id": "NV184", "ten": "Càn Long", "height": 1.0}

ROBE = hex2rgb("#F4D03F")
DRAGON = (0.72, 0.12, 0.10)
HAIR = (0.08, 0.06, 0.05)
MOUTH_IN = (0.18, 0.04, 0.04)
LIP = (0.66, 0.30, 0.26)
TOOTH = (0.97, 0.96, 0.93)
WHITE = (0.97, 0.96, 0.93)
BOOT = (0.12, 0.08, 0.06)
WRINKLE = (0.45, 0.30, 0.22)

# bin/bout: độ cao lông mày trong/ngoài; eye: độ mở mắt; curve: độ cong khóe môi
# fold: nếp mũi-má; brow_tilt: nghiêng mày; lip: độ mở môi (cảm xúc)
EXPR = {
    "neutral":    dict(bin=0.0, bout=0.0, eye=1.0, curve=0.0, bw=1.2, fold=0.2, brow_tilt=0.0, forehead=0.0),
    "angry":      dict(bin=3.2, bout=-1.2, eye=0.55, curve=-2.2, bw=2.2, fold=1.0, brow_tilt=1.4, forehead=0.8),
    "determined": dict(bin=1.2, bout=0.2, eye=0.75, curve=-0.6, bw=1.8, fold=0.6, brow_tilt=0.6, forehead=0.3),
    "sad":        dict(bin=-3.0, bout=1.2, eye=0.9, curve=-2.4, bw=1.2, fold=0.4, brow_tilt=-1.2, forehead=0.6),
    "shout":      dict(bin=-1.2, bout=-2.0, eye=1.5, curve=0.0, bw=1.8, fold=0.8, brow_tilt=0.0, forehead=1.0),
    "smile":      dict(bin=-0.6, bout=-0.8, eye=0.5, curve=2.4, bw=1.2, fold=1.2, brow_tilt=0.0, forehead=0.2),
    "fear":       dict(bin=-3.2, bout=-2.0, eye=1.7, curve=-0.8, bw=1.2, fold=0.3, brow_tilt=-0.8, forehead=0.9),
}
MOUTH_XY = (4.6, 5.2)   # tâm miệng trong hệ mặt (R = 10)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _kit(kit):
    silk = hex2rgb(kit.get("mau_ao", "#4E342E"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    return silk, trim, skin


def _ell(ctx, x, y, rx, ry, rgb, lw=0.5):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb); ctx.fill_preserve()
    if lw > 0:
        ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.new_path()


def _fillpath(ctx, pts, src, lw=1.6):
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    ctx.set_source(src); ctx.fill_preserve()
    ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _light(x0, x1, y0, y1, base):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    g.add_color_stop_rgb(0.0, *mix(base, (1, 1, 1), 0.28))
    g.add_color_stop_rgb(0.45, *base)
    g.add_color_stop_rgb(1.0, *shade(base, 0.6))
    return g


def _roundel(ctx, x, y, r, trim, silk):
    """Huy hiệu rồng thêu vàng."""
    _circle(ctx, x, y, r, mix(ROBE, (1, 1, 1), 0.15), outline=False)
    ctx.arc(x, y, r - 1.2, 0, TAU); ctx.set_line_width(1.2); _c(ctx, trim); ctx.stroke()
    _circle(ctx, x, y, r * 0.42, DRAGON, outline=False)
    ctx.arc(x + r * 0.2, y - r * 0.1, r * 0.55, 0.4, 3.4)
    ctx.set_line_width(0.9); _c(ctx, silk); ctx.stroke()


def _eye(ctx, cx, cy, w, eo):
    """Mắt phượng: lòng trắng, tròng đen, mí trên đậm và bóng mí."""
    o = 0.95 * eo
    _poly(ctx, [(cx - w / 2, cy + 0.2), (cx, cy - o - 0.3), (cx + w / 2, cy - 0.2), (cx, cy + 1.0)], WHITE, lw=0.6)
    if o > 0.3:
        _circle(ctx, cx + 0.4, cy - 0.05, min(1.1, o), (0.05, 0.03, 0.02), outline=False)
        _circle(ctx, cx + 0.1, cy - 0.35 * o, 0.3, WHITE, outline=False)
    # mí trên dày + bóng mí (nếp đậm dưới mí)
    ctx.move_to(cx - w / 2 - 0.3, cy + 0.1)
    ctx.curve_to(cx - 0.2, cy - o - 1.1, cx + 0.6, cy - o - 0.9, cx + w / 2 + 0.3, cy - 0.4)
    ctx.set_line_width(1.2); _c(ctx, OUTLINE); ctx.stroke()
    _seg(ctx, (cx - w / 2, cy - 1.4 - 0.2 * o), (cx + w / 2, cy - 1.6 - 0.2 * o), 0.5, WRINKLE, outline=False)


def _mouth(ctx, mouth, expr, e):
    mx, my = MOUTH_XY
    c = e["curve"]
    if expr == "shout" and mouth == "X":
        mouth = "A"
    if mouth == "X":                       # m, b, p: môi khép, cong theo cảm xúc
        _ell(ctx, mx, my + 0.2, 2.8, 1.0, LIP, lw=0.5)
        ctx.move_to(mx - 3.0, my - c * 0.3)
        ctx.curve_to(mx - 1.0, my + 0.8 + c * 0.25, mx + 1.0, my + 0.8 + c * 0.25, mx + 3.0, my - c * 0.3)
        ctx.set_line_width(1.5); _c(ctx, OUTLINE); ctx.stroke()
        return
    if mouth == "A":                       # a, ă, â: mở rộng
        ry = 3.8 if expr == "shout" else 3.1
        _ell(ctx, mx, my + 0.4, 2.8, ry, MOUTH_IN, lw=1.0)
        _ell(ctx, mx + 0.3, my - ry + 1.2, 2.2, 0.8, TOOTH, lw=0.0)   # răng trên
        ctx.arc(mx, my + 0.4, 2.8, 0, TAU); ctx.set_line_width(1.0); _c(ctx, OUTLINE); ctx.stroke()
    elif mouth == "E":                     # e, ê: vừa, dẹt
        _ell(ctx, mx, my + 0.3, 3.3, 1.8, MOUTH_IN, lw=1.0)
        _seg(ctx, (mx - 3.0, my + 0.2), (mx + 3.0, my + 0.2), 0.6, TOOTH, outline=False)
    elif mouth == "I":                     # i, y: cười hẹp, răng lộ
        _ell(ctx, mx, my - 0.2 - c * 0.3, 3.6, 0.9, MOUTH_IN, lw=1.0)
        _seg(ctx, (mx - 2.8, my - 0.3), (mx + 2.8, my - 0.3), 0.9, TOOTH, outline=False)
    elif mouth == "O":                     # o, ô, ơ: tròn
        _ell(ctx, mx, my + 0.5, 2.2, 3.0 if expr != "fear" else 3.4, MOUTH_IN, lw=1.0)
    elif mouth == "U":                     # u, ư: môi chu nhỏ
        _ell(ctx, mx, my + 0.3, 1.5, 1.5, MOUTH_IN, lw=0.8)
        ctx.arc(mx, my + 0.3, 2.6, 0, TAU); ctx.set_line_width(1.1); _c(ctx, LIP); ctx.stroke()
    elif mouth == "F":                     # ph, v: răng trên chạm môi dưới
        _poly(ctx, [(mx - 3.0, my - 1.4), (mx + 2.8, my - 1.4), (mx + 2.8, my + 0.4), (mx - 3.0, my + 0.4)],
              TOOTH, lw=0.6)
        _ell(ctx, mx, my + 1.4, 3.0, 1.1, LIP, lw=0.6)


def _face(ctx, kit, expr, mouth):
    """Đầu cục bộ: tâm (0,0), bán kính 10, mặt quay sang phải."""
    silk, trim, skin = _kit(kit)
    e = EXPR.get(expr, EXPR["neutral"])
    _circle(ctx, 0, 0, 10, shade(skin, 0.84), lw=1.0)
    _circle(ctx, -0.8, -0.8, 9.0, skin, outline=False)
    _circle(ctx, 6.8, 4.5, 3.0, shade(skin, 0.9), outline=False)   # má bóng
    ctx.arc(0, 0, 9.9, math.radians(120), math.radians(300)); ctx.close_path()
    _c(ctx, HAIR); ctx.fill()
    # trán: nếp trán theo cảm xúc
    for k in range(2):
        yy = -6.2 + k * 1.5
        _seg(ctx, (-3.5, yy), (3.0, yy - 0.2), 0.5 + 0.6 * e["forehead"], WRINKLE, outline=False)
    # mắt xa và mắt gần
    _eye(ctx, 1.4, -1.2, 2.6, e["eye"])
    _eye(ctx, 5.0, -1.4, 3.6, e["eye"])
    # lông mày Mãn: dày, đuôi cao, nghiêng theo cảm xúc
    for cx, w in ((1.4, 3.0), (5.0, 4.0)):
        inner = (cx + 1.4, -3.0 + e["bin"] - e["brow_tilt"] * 0.5)
        outer = (cx - 2.6, -3.9 + e["bout"] + e["brow_tilt"] * 0.5)
        _seg(ctx, outer, inner, 1.4 * e["bw"], HAIR, outline=False)
    # sống mũi, cánh mũi, nếp mũi-má (đậm theo cảm xúc)
    _seg(ctx, (6.4, -0.6), (8.4, 3.0), 0.9, OUTLINE, outline=False)
    _seg(ctx, (7.3, 3.3), (6.4, 3.7), 0.8, OUTLINE, outline=False)
    _seg(ctx, (6.0, 2.6), (8.8, 7.0), 0.5 + 0.7 * e["fold"], shade(skin, 0.6), outline=False)
    _seg(ctx, (4.0, 4.6), (5.6, 9.0), 0.3 + 0.4 * e["fold"], shade(skin, 0.7), outline=False)
    # ria mép và râu cằm
    _seg(ctx, (3.4, 4.0), (8.6, 3.8), 1.0, HAIR, outline=False)
    _poly(ctx, [(5.4, 6.6), (7.2, 6.8), (6.0, 11.0), (5.0, 9.8)], HAIR, outline=False)
    # tai
    _circle(ctx, -1.5, 0.6, 1.9, shade(skin, 0.9), lw=0.5)
    _mouth(ctx, mouth, expr, e)
    # mũ cánh chuồn
    _poly(ctx, [(-7, -12), (-16, -20), (-18, -15), (-9, -6)], shade(silk, 0.8), lw=1.0)
    _poly(ctx, [(-10.5, -5), (10.5, -5), (8.0, -13.5), (-8.0, -13.5)], silk, lw=1.0)
    _poly(ctx, [(7, -12), (15, -18), (17, -13), (9, -6)], silk, lw=1.0)
    _seg(ctx, (-10.5, -5.2), (10.5, -5.2), 1.4, trim, outline=False)
    _circle(ctx, 0, -14.5, 1.6, DRAGON, lw=0.5)
    _seg(ctx, (0, -14), (1.5, -20), 1.1, DRAGON, outline=False)


def _shadow(ctx, rx=40.0):
    ctx.save(); ctx.translate(0, 1); ctx.scale(rx, 5.5)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.28); ctx.fill()


def _sleeve(ctx, s, a, col, skin):
    """Tay áo thuôn: cánh tay côn, cửa tay loe, bàn tay tròn. Góc được kẹp an toàn."""
    ang = max(-60.0, min(150.0, a[0]))
    e = _pt(s, ang, 20)
    h = _pt(e, ang + max(-40.0, min(60.0, a[1])), 15)
    d1 = (e[0] - s[0], e[1] - s[1]); L1 = math.hypot(*d1) or 1.0
    n1 = (-d1[1] / L1, d1[0] / L1)
    d2 = (h[0] - e[0], h[1] - e[1]); L2 = math.hypot(*d2) or 1.0
    n2 = (-d2[1] / L2, d2[0] / L2)
    w0, w1, w2 = 5.5, 4.0, 6.5                       # gốc, khuỷu, cửa tay loe
    pts = [(s[0] + n1 * w0, s[1] + n1[1] * 0 + n1[1] * 0 + n1[1] * 0 + 0) if False else (s[0] + n1[0] * w0, s[1] + n1[1] * w0),
           (e[0] + n1[0] * w1, e[1] + n1[1] * w1),
           (h[0] + n2[0] * w2, h[1] + n2[1] * w2),
           (h[0] - n2[0] * w2, h[1] - n2[1] * w2),
           (e[0] - n1[0] * w1, e[1] - n1[1] * w1),
           (s[0] - n1[0] * w0, s[1] - n1[1] * w0)]
    _poly(ctx, pts, col, lw=1.4)
    # nếp gấp tay áo
    _seg(ctx, mix(e, h, 0.4), mix(e, h, 0.8), 0.8, shade(col, 0.7), outline=False)
    _circle(ctx, h[0], h[1] + 1.0, 3.2, skin, lw=1.0)


def _draw_full(ctx, kit, anim, ph, expr, mouth):
    silk, trim, skin = _kit(kit)
    p = pose(anim, ph, "wave" if anim == "attack" else "thrust")
    bob, lean = p["bob"], p["lean"]
    hip = (0.0, -50 - bob)
    _shadow(ctx)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    sh = _pt(hip, 180 + lean, 32)
    head = _pt(sh, 180 + lean, 13)
    hem_dx = 3 * math.sin(math.radians(p["legF"][0]))
    hem_y = 3.0
    for lg in (p["legB"], p["legF"]):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _poly(ctx, [(f[0] - 5, f[1] + 1), (f[0] + 10, f[1] + 1), (f[0] + 10, f[1] + 5), (f[0] - 5, f[1] + 5)],
              BOOT, lw=1.0)
    q1 = (head[0] - 6, head[1] + 2)
    q2 = (head[0] - 12, head[1] + 22)
    _seg(ctx, q1, q2, 3.6, HAIR)
    _circle(ctx, q2[0], q2[1] + 2, 2.0, DRAGON, lw=0.5)
    _sleeve(ctx, (sh[0] - 12, sh[1] + 4), p["armB"], shade(ROBE, 0.78), skin)
    ww = 15
    body = [(sh[0] - ww, sh[1]), (sh[0] + ww, sh[1]), (hip[0] + 14, hip[1]),
            (24 + hem_dx, hem_y), (-24 + hem_dx, hem_y), (hip[0] - 14, hip[1])]
    _fillpath(ctx, body, _light(-26, 24, sh[1], hem_y, ROBE), lw=1.6)
    lap = [(sh[0] - 4, sh[1] + 5), (sh[0] + 5, sh[1] + 5), (hip[0] + 9, hem_y), (hip[0] - 6, hem_y)]
    _poly(ctx, lap, shade(ROBE, 0.82), lw=1.0)
    # cổ áo long bào (áo quan) và nẹp
    _poly(ctx, [(sh[0] - 7, sh[1] + 1), (sh[0] + 7, sh[1] + 1), (sh[0] + 4, sh[1] + 6), (sh[0] - 4, sh[1] + 6)],
          silk, lw=1.0)
    _seg(ctx, (sh[0] + 6, sh[1] + 8), (hip[0] + 10 + hem_dx * 0.5, hem_y - 2), 1.4, shade(ROBE, 0.6), outline=False)
    _seg(ctx, (sh[0] - 9, sh[1] + 4), (hip[0] - 12, hip[1] + 4), 2.0, mix(ROBE, (1, 1, 1), 0.4), outline=False)
    _seg(ctx, (-24 + hem_dx, hem_y - 1.5), (24 + hem_dx, hem_y - 1.5), 3, trim, outline=False)
    for i in range(7):
        x = -21 + i * 7 + hem_dx * 0.5
        _circle(ctx, x, hem_y - 2.5, 1.6, trim, outline=False)
    _roundel(ctx, sh[0] + 1, sh[1] + 20, 5.2, trim, silk)
    _roundel(ctx, sh[0] - 9, sh[1] + 8, 3.6, trim, silk)
    _roundel(ctx, sh[0] + 9, sh[1] + 8, 3.6, trim, silk)
    _seg(ctx, (hip[0] - 13, hip[1] - 2), (hip[0] + 13, hip[1] - 2), 3, trim, outline=False)
    ctx.save(); ctx.translate(head[0], head[1]); _face(ctx, kit, expr, mouth); ctx.restore()
    _sleeve(ctx, (sh[0] + 12, sh[1] + 4), p["armF"], ROBE, skin)
    ctx.restore()


def _draw_bust(ctx, kit, expr, mouth, ph):
    silk, trim, skin = _kit(kit)
    breath = math.sin(TAU * ph)
    rise = 1.2 * breath                       # nhịp thở: ngực nhô, đầu nhích
    tilt = 2.0 * math.sin(TAU * ph * 0.5)     # đầu gật nhẹ
    _poly(ctx, [(-9, -30), (9, -30), (10, -20), (-10, -20)], shade(skin, 0.95), lw=1.0)
    _seg(ctx, (-20, -40), (-26, -8), 6, HAIR)
    _circle(ctx, -26, -5, 2.6, DRAGON, lw=0.5)
    torso = [(-30, -24 + rise), (30, -24 + rise), (52, -14), (60, 6), (70, 60), (-70, 60), (-60, 6), (-52, -14)]
    _fillpath(ctx, torso, _light(-70, 70, -24, 60, ROBE), lw=1.8)
    _seg(ctx, (-40, -12), (-50, 20), 4, mix(ROBE, (1, 1, 1), 0.35), outline=False)
    _seg(ctx, (50, -6), (60, 40), 5, shade(ROBE, 0.55), outline=False)
    # tay áo buông hai bên có nếp gấp và cửa tay
    _poly(ctx, [(-52, -14), (-60, 6), (-58, 40), (-28, 40), (-32, 0)], shade(ROBE, 0.9), lw=1.6)
    _poly(ctx, [(52, -14), (60, 6), (58, 40), (28, 40), (32, 0)], shade(ROBE, 0.72), lw=1.6)
    _seg(ctx, (-48, 0), (-50, 30), 0.8, shade(ROBE, 0.6), outline=False)
    _seg(ctx, (48, 0), (50, 30), 0.8, shade(ROBE, 0.5), outline=False)
    _poly(ctx, [(-58, 34), (-28, 34), (-28, 40), (-58, 40)], silk, lw=1.0)
    _poly(ctx, [(58, 34), (28, 34), (28, 40), (58, 40)], silk, lw=1.0)
    # hai bàn tay khoanh trước bụng (ngón tay gợi ý)
    _circle(ctx, -8, 36, 6.0, skin, lw=1.2)
    _circle(ctx, 8, 36, 6.0, shade(skin, 0.92), lw=1.2)
    _seg(ctx, (-11, 33), (-5, 33), 0.7, OUTLINE, outline=False)
    _seg(ctx, (5, 33), (11, 33), 0.7, OUTLINE, outline=False)
    # vạt trước và cổ áo long bào
    _poly(ctx, [(-5, -22), (6, -22), (15, 60), (-2, 60)], shade(ROBE, 0.84), lw=1.0)
    _poly(ctx, [(-15, -25), (15, -25), (2, -4)], silk, lw=1.2)
    _seg(ctx, (-14, -24), (-6, -6), 1.0, trim, outline=False)
    _seg(ctx, (14, -24), (6, -6), 1.0, trim, outline=False)
    _roundel(ctx, 0, 8, 9.0, trim, silk)
    _roundel(ctx, -36, -2, 5.5, trim, silk)
    _roundel(ctx, 36, -2, 5.5, trim, silk)
    # đầu: cận cảnh 2,8 lần, nghiêng nhẹ
    ctx.save(); ctx.translate(0, -40 + rise * 0.5); ctx.rotate(math.radians(tilt))
    ctx.scale(2.8, 2.8)
    _face(ctx, kit, expr, mouth)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc tại chạm đất, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc giữa ngực.
    anim: idle | walk | run | attack | die | dead ; expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F."""
    ctx.save()
    if view == "bust":
        _draw_bust(ctx, kit, expr, mouth, ph)
    else:
        _draw_full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
