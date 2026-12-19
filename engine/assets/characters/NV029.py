# -*- coding: utf-8 -*-
"""NV029 – Triệu Quang Phục (Triệu Việt Vương), Vạn Xuân 542–544.
Áo lá ngụy trang xanh (đầm Dạ Trạch), mũ đồng chóp gắn móng rồng (truyền thuyết), kiếm và cung."""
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


def _col(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _ground_shadow(ctx, w, a=0.35):
    ctx.save(); ctx.translate(6, 0); ctx.scale(1.0, 0.22)
    ctx.arc(0, 0, w, 0, TAU); ctx.restore()
    _col(ctx, SHADOW_C, a); ctx.fill()


def _side_shade(ctx, path_fn, x0, x1, a=0.42):
    """bóng đổ khối: phía sau (trái) tối, ánh sáng từ trước-trên (phải)."""
    ctx.save(); path_fn(); ctx.clip()
    g = cairo.LinearGradient(x0, 0, x1, 0)
    g.add_color_stop_rgba(0, SHADOW_C[0], SHADOW_C[1], SHADOW_C[2], a)
    g.add_color_stop_rgba(1, SHADOW_C[0], SHADOW_C[1], SHADOW_C[2], 0.0)
    ctx.set_source(g); ctx.paint(); ctx.restore()


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _limb(ctx, p, q, w, col):
    _seg(ctx, p, q, w, col)
    _seg(ctx, (p[0] + w * 0.18, p[1] - w * 0.12), (q[0] + w * 0.18, q[1] - w * 0.12),
         w * 0.28, mix(col, LIGHT, 0.3), outline=False)


def _leaf(ctx, cx, cy, ang, L, col, lw=0.8):
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(math.radians(ang))
    w = L * 0.32
    ctx.move_to(0, 0)
    ctx.curve_to(w, L * 0.3, w * 0.8, L * 0.75, 0, L)
    ctx.curve_to(-w * 0.8, L * 0.75, -w, L * 0.3, 0, 0)
    _col(ctx, col); ctx.fill_preserve()
    ctx.set_line_width(lw); _col(ctx, OUTLINE); ctx.stroke()
    ctx.move_to(0, L * 0.1); ctx.line_to(0, L * 0.85)
    ctx.set_line_width(lw * 0.6); _col(ctx, shade(col, 0.6)); ctx.stroke()
    ctx.restore()


def _leaf_tone(i, j):
    k = (i * 7 + j * 3) % 4
    return shade(GREEN, (0.85, 1.05, 0.95, 1.18)[k])


# ------------------------------------------------------------ mũ móng rồng
def _helmet(ctx, s=1.0):
    """mũ đồng chóp, đỉnh gắn móng rồng vàng (tọa độ mặt, bán kính đầu 9.5)."""
    cone = [(-14, -4), (14, -5), (1, -22)]
    _poly(ctx, cone, BRONZE)
    _side_shade(ctx, lambda: _path(ctx, cone), -14, 6, 0.5)
    _seg(ctx, (2, -20), (11, -6), 1.6, mix(BRONZE, LIGHT, 0.5), outline=False)
    _seg(ctx, (-14, -4), (14, -5), 2.4, GOLD)
    # vành hoa văn trống đồng
    for i in range(5):
        _circle(ctx, -9 + i * 4.5, -6.6, 0.9, shade(BRONZE, 0.55), outline=False)
    # móng rồng: ba vuốt cong
    base = (1, -22)
    _circle(ctx, base[0], base[1] - 1.5, 2.6, GOLD, lw=1.2)
    for a, L in ((-40, 9), (0, 11), (38, 9)):
        r = math.radians(a)
        tip = (base[0] + L * math.sin(r), base[1] - 2 - L * math.cos(r))
        ctx.move_to(base[0], base[1] - 2)
        ctx.curve_to(base[0] + L * 0.6 * math.sin(r), base[1] - 2 - L * 0.9 * math.cos(r),
                     tip[0] + 3, tip[1] - 1, tip[0] + 2.5, tip[1] + 2)
        ctx.set_line_width(3.6 / s + 1.2); _col(ctx, OUTLINE); ctx.stroke_preserve()
        ctx.set_line_width(2.4 / s + 0.6); _col(ctx, GOLD); ctx.stroke()


# ------------------------------------------------------------ khuôn mặt
MOUTH = {"X": (3.4, 0.0), "A": (3.0, 3.2), "E": (3.9, 1.8), "I": (3.9, 1.0),
         "O": (2.4, 2.7), "U": (1.6, 1.9), "F": (3.2, 1.0)}


def _mouth(ctx, mx, my, mouth, expr):
    w, h = MOUTH.get(mouth, MOUTH["X"])
    if expr == "shout":
        h = max(h, 2.0) * 1.5; w *= 1.1
    elif expr == "fear":
        h = max(h, 1.0)
    curve = {"smile": -1.1, "sad": 1.0, "angry": 0.6, "fear": 0.8, "determined": 0.2}.get(expr, 0.0)
    l, r = (mx - w / 2, my + curve * 0.6), (mx + w / 2, my + curve * 0.4)
    if h < 0.1:
        ctx.move_to(*l); ctx.curve_to(mx - w / 4, my - curve * 0.3, mx + w / 4, my - curve * 0.3, *r)
        ctx.set_line_width(0.9); _col(ctx, (0.35, 0.10, 0.08)); ctx.stroke()
        return
    ctx.move_to(*l)
    ctx.curve_to(mx - w / 3, my - h * 0.35, mx + w / 3, my - h * 0.35, *r)
    ctx.curve_to(mx + w / 3, my + h * 0.95, mx - w / 3, my + h * 0.95, *l)
    ctx.close_path()
    _col(ctx, (0.30, 0.06, 0.06)); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    if mouth in ("A", "E", "I", "F") or expr == "shout":
        ctx.rectangle(mx - w, my - h, 2 * w, h * 0.42 + 0.3); _col(ctx, (0.97, 0.95, 0.88)); ctx.fill()
    if mouth in ("A", "O") or expr == "shout":
        ctx.arc(mx, my + h * 0.8, w * 0.35, 0, TAU); _col(ctx, (0.80, 0.35, 0.35)); ctx.fill()
    ctx.restore()
    ctx.move_to(*l)
    ctx.curve_to(mx - w / 3, my - h * 0.35, mx + w / 3, my - h * 0.35, *r)
    ctx.curve_to(mx + w / 3, my + h * 0.95, mx - w / 3, my + h * 0.95, *l)
    ctx.set_line_width(0.8); _col(ctx, OUTLINE); ctx.stroke()
    if mouth == "F":   # môi dưới chạm răng trên
        _seg(ctx, (mx - w / 2, my + h * 0.55), (mx + w / 2, my + h * 0.55), 1.1, (0.62, 0.32, 0.26), outline=False)


def _face(ctx, x, y, s, skin, expr="neutral", mouth="X", blink=False, look=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    lw = 1.8 / max(1.0, s * 0.6)
    # tóc sau gáy
    _poly(ctx, [(-10, -3), (-6, -9), (2, -9), (-3, 2), (-9, 7), (-11, 3)], HAIR, lw=lw)
    # đầu + cằm
    head = lambda: (ctx.arc(0, 0, 9.5, 0, TAU))
    ctx.new_path(); head(); _col(ctx, skin); ctx.fill_preserve()
    ctx.set_line_width(lw); _col(ctx, OUTLINE); ctx.stroke()
    _poly(ctx, [(2, 5), (9, 4), (8.5, 9), (4, 10.5)], skin, lw=lw * 0.8)
    ctx.new_path(); ctx.arc(0, 0, 9.4, 0, TAU); ctx.fill_preserve() if False else None
    _side_shade(ctx, lambda: (ctx.arc(0, 0, 9.5, 0, TAU), ctx.rectangle(2, 4, 7, 7)), -10, 4, 0.5)
    # tai
    _circle(ctx, -2.5, 1.5, 2.3, shade(skin, 0.85), lw=lw * 0.7)
    # tóc mai
    _poly(ctx, [(-5, -7), (3, -8), (0, -5), (-4, -2)], HAIR, outline=False)
    # lông mày
    brow = {"angry": (1.8, -1.2), "determined": (0.9, -0.6), "sad": (-1.4, 0.6),
            "fear": (-1.6, -1.2), "smile": (-0.2, -0.5), "shout": (1.6, -1.0)}.get(expr, (0.0, 0.0))
    for ex, sz in ((2.2, 1.0), (7.4, 0.8)):
        inner = 1 if ex < 5 else -1
        a = (ex - 1.9 * sz * inner, -4.3 + brow[1] - (brow[0] * 0.0))
        b = (ex + 1.9 * sz * inner, -4.3 + brow[1] + brow[0] * 0.8)
        _seg(ctx, a, b, 1.3 * sz, HAIR, outline=False)
    # mắt
    for ex, sz in ((2.4, 1.0), (7.3, 0.78)):
        if blink or expr == "smile":
            ctx.move_to(ex - 1.6 * sz, -1.6); ctx.curve_to(ex - 0.5, -2.8 if expr == "smile" else -1.2,
                                                          ex + 0.5, -2.8 if expr == "smile" else -1.2, ex + 1.6 * sz, -1.6)
            ctx.set_line_width(0.9); _col(ctx, OUTLINE); ctx.stroke()
            continue
        open_ = {"fear": 1.5, "shout": 1.3, "angry": 0.75, "determined": 0.8, "sad": 0.85}.get(expr, 1.0)
        ctx.save(); ctx.translate(ex, -1.6); ctx.scale(1.7 * sz, 1.05 * open_)
        ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _col(ctx, (0.97, 0.95, 0.90)); ctx.fill_preserve(); ctx.set_line_width(0.6); _col(ctx, OUTLINE); ctx.stroke()
        _circle(ctx, ex + 0.5 + look, -1.6, 0.95 * sz, (0.10, 0.06, 0.04), outline=False)
        _circle(ctx, ex + 0.8 + look, -2.0, 0.3, (1, 1, 1), outline=False)
        _seg(ctx, (ex - 1.8 * sz, -2.6 + (0.5 if expr in ("angry", "determined") else 0)),
             (ex + 1.8 * sz, -2.7), 0.7, OUTLINE, outline=False)
    if expr == "sad":
        _seg(ctx, (3.5, 0.4), (3.6, 1.8), 0.5, (0.6, 0.75, 0.9), outline=False)
    # mũi
    _poly(ctx, [(7.5, -1.5), (11.2, 2.8), (8.0, 3.6)], skin, lw=0.8)
    _seg(ctx, (8.2, 3.3), (9.4, 3.2), 0.5, shade(skin, 0.6), outline=False)
    # miệng, ria mép, chòm râu ngắn
    _mouth(ctx, 6.6, 6.2, mouth, expr)
    _poly(ctx, [(4.2, 4.6), (6.5, 4.0), (9.6, 4.4), (9.0, 5.1), (6.5, 4.8), (4.6, 5.4)], HAIR, outline=False)
    jaw = 1.2 if MOUTH.get(mouth, (0, 0))[1] > 2 or expr == "shout" else 0
    _poly(ctx, [(4.5, 9.0 + jaw), (8.0, 8.6 + jaw), (6.2, 12.5 + jaw)], HAIR, outline=False)
    # má hồng nhẹ
    _circle(ctx, 4.5, 2.6, 1.4, mix(skin, (0.85, 0.35, 0.30), 0.3), outline=False)
    _helmet(ctx, s)
    ctx.restore()


# ------------------------------------------------------------ áo lá
def _leaf_torso(ctx, hip, sh, lean, wide=11.0, sw=9.0, lw=0.8, leafL=9.0):
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - wide * n[0], hip[1] - wide * n[1]), (hip[0] + wide * n[0], hip[1] + wide * n[1]),
             (sh[0] + sw * n[0], sh[1] + sw * n[1]), (sh[0] - sw * n[0], sh[1] - sw * n[1])]
    _poly(ctx, torso, shade(GREEN, 0.7), lw=lw * 2)
    for i in range(4):
        t = i / 4.0
        cy = mix(sh, hip, t)
        ww = sw + (wide - sw) * t
        for j in range(-2, 3):
            c = (cy[0] + n[0] * ww * j * 0.42, cy[1] + n[1] * ww * j * 0.42)
            _leaf(ctx, c[0], c[1], lean + j * 8, leafL, _leaf_tone(i, j), lw)
    # dây thắt lưng
    _seg(ctx, mix(torso[0], torso[3], 0.1), mix(torso[1], torso[2], 0.1), 2.6, (0.45, 0.30, 0.15))
    _side_shade(ctx, lambda: _path(ctx, torso), torso[0][0] - 2, torso[1][0] + 2, 0.45)
    return torso


def _leaf_skirt(ctx, hip, L=17.0, lw=0.8):
    for i, dx in enumerate((-12, -7, -2, 3, 8, 12)):
        _leaf(ctx, hip[0] + dx, hip[1] - 2, -dx * 0.9, L, _leaf_tone(i, 2), lw)
    _side_shade(ctx, lambda: ctx.rectangle(hip[0] - 18, hip[1] - 4, 36, L + 6), hip[0] - 16, hip[0] + 8, 0.35)


def _bow_back(ctx, sh, hip, lw=1.0):
    c = mix(sh, hip, 0.45)
    ctx.save(); ctx.translate(c[0] - 6, c[1]); ctx.rotate(0.35)
    ctx.arc(0, 0, 26, 1.95, 4.33)
    ctx.set_line_width(4.6 * lw); _col(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(2.8 * lw); _col(ctx, (0.50, 0.33, 0.16)); ctx.stroke()
    ctx.move_to(26 * math.cos(1.95), 26 * math.sin(1.95)); ctx.line_to(26 * math.cos(4.33), 26 * math.sin(4.33))
    ctx.set_line_width(0.7 * lw); _col(ctx, (0.9, 0.88, 0.8)); ctx.stroke()
    ctx.restore()
    # ống tên
    q = [(c[0] - 4, c[1] - 18), (c[0] + 2, c[1] - 20), (c[0] - 6, c[1] + 10), (c[0] - 12, c[1] + 8)]
    _poly(ctx, q, (0.40, 0.26, 0.12), lw=1.2 * lw)
    for k in range(3):
        _seg(ctx, (c[0] - 2 + k * 2, c[1] - 19), (c[0] - 1 + k * 3, c[1] - 26), 1.2 * lw, (0.85, 0.8, 0.7), outline=False)


def _sword(ctx, hand, ang, swing=0.0):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    nrm = (-d[1], d[0])
    tip = (hand[0] + d[0] * 40, hand[1] + d[1] * 40)
    if swing > 0:   # vệt chém
        ctx.move_to(*hand)
        ctx.arc(hand[0], hand[1], 40, a - 0.6, a + 0.2) if False else None
        _seg(ctx, mix(hand, tip, 0.5), (tip[0] - nrm[0] * 14, tip[1] - nrm[1] * 14), 5, (1, 1, 0.9), outline=False)
    blade = [(hand[0] + nrm[0] * 1.8, hand[1] + nrm[1] * 1.8), (tip[0] + nrm[0] * 0.5, tip[1] + nrm[1] * 0.5),
             (tip[0] + d[0] * 4, tip[1] + d[1] * 4), (hand[0] - nrm[0] * 1.8, hand[1] - nrm[1] * 1.8)]
    _poly(ctx, blade, (0.78, 0.76, 0.70), lw=1.2)
    _seg(ctx, hand, mix(hand, tip, 0.9), 0.8, (0.98, 0.97, 0.92), outline=False)
    _seg(ctx, (hand[0] - nrm[0] * 5, hand[1] - nrm[1] * 5), (hand[0] + nrm[0] * 5, hand[1] + nrm[1] * 5), 2.2, GOLD)
    _seg(ctx, hand, (hand[0] - d[0] * 7, hand[1] - d[1] * 7), 2.6, (0.35, 0.18, 0.08))


# ------------------------------------------------------------ toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    p = pose(anim, ph, "slash")
    if anim in ("die", "dead"):
        _ground_shadow(ctx, 30 + 25 * (1.0 if anim == "dead" else min(1.0, ph * 1.3)), 0.3)
    else:
        _ground_shadow(ctx, 24 + abs(p["legF"][0] - p["legB"][0]) * 0.25, 0.38 - 0.01 * p["bob"])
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
        for t in (0.35, 0.6, 0.85):   # xà cạp
            c = mix(k, f, t)
            _seg(ctx, (c[0] - 4, c[1]), (c[0] + 4, c[1] - 1.5), 1.2, shade(col, 0.65), outline=False)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 2), (f[0] - 3, f[1] + 2)],
              shade(skin, 0.75 if near else 0.6), lw=1)

    def arm(a, sleeve, near):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _limb(ctx, sh, e, 7.5, sleeve)
        _limb(ctx, e, h, 6, skin if near else shade(skin, 0.75))
        _seg(ctx, mix(e, h, 0.55), mix(e, h, 0.85), 6.5, (0.45, 0.30, 0.15))   # bao cổ tay
        _circle(ctx, h[0], h[1], 3.3, skin if near else shade(skin, 0.75), lw=1)
        return h, a[0] + a[1]

    _bow_back(ctx, sh, hip)
    hB, aB = arm(p["armB"], shade(GREEN, 0.7), False)
    swing = 1.0 if anim == "attack" and 0.35 < ph < 0.6 else 0.0
    _sword(ctx, hB, aB, swing)
    leg(p["legB"], shade(PANTS, 0.75), False)
    _leaf_skirt(ctx, hip)
    _leaf_torso(ctx, hip, sh, lean)
    leg(p["legF"], PANTS, True)
    _leaf_skirt(ctx, (hip[0] + 2, hip[1] + 2), 14)
    # cổ
    _limb(ctx, sh, _pt(sh, 180 + lean, 7), 6, shade(skin, 0.85))
    blink = anim == "idle" and 0.92 < ph < 0.97
    _face(ctx, head[0], head[1], 1.0, skin, expr, mouth, blink)
    hF, aF = arm(p["armF"], GREEN, True)
    ctx.restore()


# ------------------------------------------------------------ cận cảnh
def _bust(ctx, kit, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    S = 3.0
    breath = math.sin(TAU * ph) * 0.6
    tilt = {"shout": 4, "angry": 3, "sad": -4, "fear": -5, "determined": 2}.get(expr, 0)
    ctx.save(); ctx.scale(S, S); ctx.translate(0, breath * 0.3)
    hip = (0, 24); sh = (tilt * 0.3, -12 - breath * 0.4)
    # cung + ống tên sau lưng
    _bow_back(ctx, (sh[0] - 6, sh[1] + 4), (hip[0] - 6, hip[1]), 0.6)
    # vai, cánh tay áo lá
    for side, col in ((-1, shade(GREEN, 0.65)), (1, GREEN)):
        _limb(ctx, (sh[0] + side * 11, sh[1] + 2), (sh[0] + side * 15, hip[1] + 6), 8, col)
    _leaf_torso(ctx, hip, sh, tilt * 0.3, wide=15, sw=14, lw=0.5, leafL=10)
    # chuôi kiếm qua vai
    _seg(ctx, (sh[0] - 13, sh[1] - 4), (sh[0] - 8, sh[1] + 6), 2.2, (0.35, 0.18, 0.08))
    _seg(ctx, (sh[0] - 12, sh[1] + 5), (sh[0] - 6, sh[1] + 3), 1.4, GOLD)
    # cổ + bóng dưới cằm
    neck = [(sh[0] - 3.5, sh[1] + 1), (sh[0] + 4, sh[1] + 1), (sh[0] + 4.5, sh[1] - 9), (sh[0] - 3, sh[1] - 9)]
    _poly(ctx, neck, skin, lw=0.7)
    _side_shade(ctx, lambda: _path(ctx, neck), sh[0] - 4, sh[0] + 6, 0.55)
    # cổ áo lá
    for j in range(-3, 4):
        _leaf(ctx, sh[0] + j * 3.2, sh[1] - 1, j * 12, 6, _leaf_tone(1, j), 0.45)
    look = {"fear": -0.4, "sad": -0.2}.get(expr, 0.2)
    blink = 0.90 < ph < 0.95
    ctx.save(); ctx.translate(sh[0] + 1, sh[1] - 15); ctx.rotate(math.radians(tilt * 0.6))
    _face(ctx, 0, 0, 1.0, skin, expr, mouth, blink, look)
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
