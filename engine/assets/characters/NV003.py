# -*- coding: utf-8 -*-
"""NV003 - Mỵ Châu (công chúa Âu Lạc, khoảng 208-179 TCN).
Áo lông ngỗng trắng, dải lưng hồng, tóc búi có trâm vàng. Vẽ bằng cairo, không đọc file."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

TAU = math.tau
META = {"id": "NV003", "ten": "Mỵ Châu", "height": 1.0}

PINK = hex2rgb("#E6A0B4")
WHITE = (0.96, 0.95, 0.92)
HAIR = (0.08, 0.06, 0.06)
LIP = (0.62, 0.28, 0.28)
MOUTH_IN = (0.28, 0.07, 0.07)
SCLERA = (0.95, 0.93, 0.90)
IRIS = (0.10, 0.07, 0.06)
LIGHT_SHADE = (0.12, 0.05, 0.06)   # màu bóng đổ (nguồn sáng từ bên trái)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, outline=False, lw=1.5, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _path(c, pts):
    c.move_to(*pts[0])
    for q in pts[1:]:
        c.line_to(*q)
    c.close_path()


def _shadow_side(ctx, build, box, frac=0.35, a=0.2):
    """Đổ bóng mặt khuất (bên phải): cắt theo hình rồi tô dải tối ở rìa phải."""
    x0, y0, x1, y1 = box
    ctx.save()
    build(ctx)
    ctx.clip()
    xs = x1 - (x1 - x0) * frac
    ctx.rectangle(xs, y0 - 2, x1 - xs + 4, y1 - y0 + 4)
    _c(ctx, LIGHT_SHADE, a)
    ctx.fill()
    ctx.restore()


# ---------------------------------------------------------------- mặt
# Toạ độ mặt trong đơn vị R (R = bán kính đầu), tâm (0,0), mặt hướng sang phải.
def _head(ctx, cx, cy, R, expr, mouth, trim, skin):
    def P(u, v):
        return (cx + u * R, cy + v * R)
    lw = max(0.9, 0.05 * R)
    skin_sh = shade(skin, 0.78)

    # búi tóc phía sau đỉnh đầu
    _circle(ctx, *P(-0.62, -1.02), 0.42 * R, HAIR, lw=lw)
    # khối tóc phía sau
    _ell(ctx, *P(-0.25, -0.35), 1.05 * R, 0.98 * R, HAIR, outline=True, lw=lw)
    # mặt
    _ell(ctx, *P(0.05, 0.05), 0.9 * R, 1.0 * R, skin, outline=True, lw=lw)
    _shadow_side(ctx, lambda c: c.arc(cx + 0.05 * R, cy + 0.05 * R, 0.9 * R, 0, TAU),
                 (cx - R, cy - R, cx + R, cy + R), 0.38, 0.2)
    # mái tóc chẻ giữa
    _poly(ctx, [P(-0.95, 0.0), P(-0.92, -0.55), P(-0.3, -1.0), P(0.4, -0.98), P(0.92, -0.45),
                P(0.9, -0.15), P(0.45, -0.52), P(-0.05, -0.42), P(-0.55, -0.2)], HAIR, lw=lw)
    # trâm vàng cài búi
    _seg(ctx, P(-0.72, -1.06), P(-0.05, -1.24), max(1.2, 0.07 * R), trim, outline=False)
    _circle(ctx, *P(-0.05, -1.24), 0.08 * R, trim, outline=False)

    dark = (0.10, 0.06, 0.05)
    # lông mày: (trong, ngoài) theo biểu cảm
    brow = {"neutral": (-0.36, -0.36), "angry": (-0.27, -0.5), "sad": (-0.5, -0.36),
            "fear": (-0.53, -0.5), "shout": (-0.5, -0.5), "smile": (-0.42, -0.4),
            "determined": (-0.33, -0.36)}.get(expr, (-0.36, -0.36))
    bw = lw * (1.9 if expr == "determined" else 1.5)

    for u in (0.02, 0.42):
        # lông mày
        _seg(ctx, P(u - 0.12, brow[0]), P(u + 0.12, brow[1]), bw, HAIR, outline=False)
        ex, ey = P(u, -0.12)
        if expr == "smile":
            ctx.set_line_width(lw * 1.3)
            _c(ctx, dark)
            ctx.arc(ex, ey + 0.05 * R, 0.11 * R, math.pi * 1.15, math.pi * 1.85)
            ctx.stroke()
            continue
        rx, ry = 0.12 * R, 0.085 * R
        if expr in ("shout", "fear"):
            ry = 0.11 * R
            rx = 0.14 * R
        elif expr == "sad":
            ry = 0.07 * R
        elif expr == "determined":
            ry = 0.05 * R
        _ell(ctx, ex, ey, rx, ry, SCLERA, outline=True, lw=lw * 0.6)
        _circle(ctx, ex + 0.02 * R, ey + 0.01 * R, 0.05 * R, IRIS, outline=False)
        if R > 14:
            _circle(ctx, ex + 0.04 * R, ey - 0.02 * R, 0.015 * R, (1, 1, 1), outline=False)
        if expr == "angry":
            _seg(ctx, P(u - 0.13, -0.05), P(u + 0.13, -0.2), lw * 1.2, skin_sh, outline=False)
        elif expr == "determined":
            _seg(ctx, P(u - 0.13, -0.12), P(u + 0.13, -0.12), lw * 1.2, skin_sh, outline=False)
        if expr == "sad":
            _seg(ctx, P(u - 0.1, -0.1), P(u + 0.1, -0.06), lw * 0.8, skin_sh, outline=False)

    # mũi
    _seg(ctx, P(0.5, -0.08), P(0.6, 0.12), lw, skin_sh, outline=False)
    _seg(ctx, P(0.6, 0.12), P(0.5, 0.16), lw, skin_sh, outline=False)
    # má hồng
    _ell(ctx, *P(0.18, 0.2), 0.16 * R, 0.09 * R, PINK, a=0.35)

    _mouth(ctx, P, R, mouth, expr, lw)


def _mouth(ctx, P, R, mouth, expr, lw):
    if mouth == "X":   # m, b, p: môi khép
        if expr == "smile":
            a, b, c, d = P(0.28, 0.4), P(0.38, 0.5), P(0.5, 0.5), P(0.58, 0.34)
        elif expr == "sad":
            a, b, c, d = P(0.28, 0.47), P(0.38, 0.38), P(0.5, 0.38), P(0.58, 0.5)
        elif expr in ("angry", "determined"):
            a, b, c, d = P(0.28, 0.44), P(0.38, 0.44), P(0.5, 0.43), P(0.57, 0.43)
        elif expr in ("shout", "fear"):
            _ell(ctx, *P(0.42, 0.45), (0.13 if expr == "shout" else 0.08) * R,
                 (0.2 if expr == "shout" else 0.12) * R, MOUTH_IN, outline=True, lw=lw * 0.8)
            return
        else:
            a, b, c, d = P(0.28, 0.44), P(0.38, 0.46), P(0.5, 0.46), P(0.57, 0.43)
        ctx.move_to(*a)
        ctx.curve_to(*b, *c, *d)
        ctx.set_line_width(lw * 1.4)
        _c(ctx, LIP)
        ctx.stroke()
        return

    m = P(0.42, 0.44)
    boost = 1.25 if expr == "shout" else 1.0
    if mouth == "A":
        _ell(ctx, *m, 0.13 * R, 0.19 * R * boost, MOUTH_IN, outline=True, lw=lw * 0.8)
        _ell(ctx, m[0], m[1] + 0.12 * R, 0.07 * R, 0.05 * R, (0.7, 0.3, 0.3), a=0.8)
    elif mouth == "E":
        _ell(ctx, *m, 0.19 * R, 0.10 * R * boost, MOUTH_IN, outline=True, lw=lw * 0.8)
    elif mouth == "I":
        _ell(ctx, *m, 0.22 * R, 0.035 * R, MOUTH_IN, outline=True, lw=lw * 0.6)
        _seg(ctx, P(0.24, 0.41), P(0.6, 0.41), max(0.8, 0.03 * R), (0.97, 0.95, 0.9), outline=False)
    elif mouth == "O":
        _ell(ctx, *m, 0.09 * R, 0.13 * R * boost, MOUTH_IN, outline=True, lw=lw * 0.8)
    elif mouth == "U":
        _ell(ctx, m[0] + 0.05 * R, m[1], 0.06 * R, 0.06 * R, MOUTH_IN, outline=True, lw=lw * 0.8)
    elif mouth == "F":   # răng trên chạm môi dưới
        _poly(ctx, [P(0.3, 0.37), P(0.52, 0.37), P(0.52, 0.42), P(0.3, 0.42)], (0.97, 0.95, 0.9), outline=False)
        _ell(ctx, *P(0.42, 0.47), 0.15 * R, 0.05 * R, LIP, outline=True, lw=lw * 0.5)


# ---------------------------------------------------------------- thân
def _full(ctx, kit, anim, ph, expr, mouth, trim, skin):
    p = pose(anim, ph, "wave")
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    la = math.radians(lean)
    n = (math.cos(la), math.sin(la))
    sw = 3.0 * math.sin(TAU * ph) if anim in ("walk", "run") else 0.0
    inner = hex2rgb(kit.get("mau_ao") or "#795548")

    # bóng dưới chân, lệch về bên phải (nguồn sáng bên trái)
    _ell(ctx, 6, 0, 42, 5, (0, 0, 0), a=0.28)

    def arm(a, col):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 11, col)
        _seg(ctx, e, h, 9, col)
        _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
        return h

    back_col = shade(WHITE, 0.82)
    arm(p["armB"], back_col)

    # chân (ẩn dưới váy, chỉ thấy đầu giày)
    for fx, lg in ((-6, p["legB"]), (8, p["legF"])):
        x = fx + lg[0] * 0.25
        _poly(ctx, [(x - 4, -3), (x + 9, -3), (x + 9, 0), (x - 4, 0)], (0.15, 0.10, 0.07), lw=1)

    # váy lông ngỗng xoè
    sk = [(hip[0] - 12, hip[1] - 4), (hip[0] + 12, hip[1] - 4),
          (hip[0] + 24 + sw, -1), (hip[0] - 24 + sw, -1)]
    _poly(ctx, sk, WHITE, lw=1.5)
    xs = [q[0] for q in sk]
    _shadow_side(ctx, lambda c: _path(c, sk), (min(xs), hip[1] - 4, max(xs), -1), 0.4, 0.2)
    _seg(ctx, (hip[0] - 24 + sw, -2.5), (hip[0] + 24 + sw, -2.5), 2.5, trim, outline=False)
    for i in range(6):   # đường lông ngỗng
        x = hip[0] - 20 + sw + i * 8
        _seg(ctx, (x, -6), (x + 3, -14), 1, shade(WHITE, 0.86), outline=False)

    # dải lưng hồng
    _poly(ctx, [(hip[0] - 13, hip[1] - 7), (hip[0] + 13, hip[1] - 7),
                (hip[0] + 14, hip[1] - 1), (hip[0] - 14, hip[1] - 1)], PINK, lw=1)

    # thân áo
    tp = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
          (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, tp, WHITE, lw=1.5)
    xs = [q[0] for q in tp]
    _shadow_side(ctx, lambda c: _path(c, tp), (min(xs), sh[1], max(xs), hip[1]), 0.4, 0.2)
    # cổ áo: lớp trong màu kit, viền hồng
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vb = (mid[0] + 6 * n[0], mid[1] + 6 * n[1])
    l, r = (sh[0] - 9 * n[0], sh[1] - 9 * n[1]), (sh[0] + 9 * n[0], sh[1] + 9 * n[1])
    _poly(ctx, [l, r, vb], inner, outline=False)
    _seg(ctx, l, vb, 1.6, PINK, outline=False)
    _seg(ctx, r, vb, 1.6, PINK, outline=False)

    # cổ và đầu
    _seg(ctx, sh, head, 6, skin, outline=False)
    _head(ctx, head[0], head[1], 9.5, expr, mouth, trim, skin)

    # tay gần
    arm(p["armF"], WHITE)


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, ph, expr, mouth, trim, skin):
    inner = hex2rgb(kit.get("mau_ao") or "#795548")
    ctx.translate(0, 1.5 * math.sin(TAU * ph))
    body = [(-14, -10), (14, -10), (62, 8), (80, 40), (88, 130), (-88, 130), (-80, 40), (-62, 8)]
    _poly(ctx, body, WHITE, lw=2.5)
    _shadow_side(ctx, lambda c: _path(c, body), (-88, -10, 88, 130), 0.35, 0.2)
    # vạt lông ngỗng
    for i in range(7):
        x = -80 + i * 26
        _seg(ctx, (x, 118), (x + 10, 104), 1.4, shade(WHITE, 0.85), outline=False)
    # cổ áo
    _poly(ctx, [(-14, -10), (14, -10), (0, 44)], inner, outline=False)
    _seg(ctx, (-14, -10), (0, 44), 3, PINK, outline=False)
    _seg(ctx, (14, -10), (0, 44), 3, PINK, outline=False)
    _seg(ctx, (-62, 8), (-14, -10), 2.5, trim, outline=False)
    _seg(ctx, (62, 8), (14, -10), 2.5, trim, outline=False)
    _seg(ctx, (0, -30), (0, -8), 20, skin, outline=False)
    _shadow_side(ctx, lambda c: c.arc(0, -8, 10, 0, TAU), (-10, -18, 10, 2), 0.5, 0.15)
    _head(ctx, 0, -42, 30, expr, mouth, trim, skin)


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Mỵ Châu. Xem mô tả ở đầu module."""
    kit = kit or {}
    trim = hex2rgb(kit.get("mau_vien") or "#FFE082")
    skin = hex2rgb(kit.get("mau_da") or "#C68E5A")
    ph = ph % 1.0
    if expr not in ("neutral", "angry", "determined", "sad", "shout", "smile", "fear"):
        expr = "neutral"
    if mouth not in ("X", "A", "E", "I", "O", "U", "F"):
        mouth = "X"
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth, trim, skin)
    else:
        _full(ctx, kit, anim, ph, expr, mouth, trim, skin)
    ctx.restore()
