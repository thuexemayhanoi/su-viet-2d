# -*- coding: utf-8 -*-
"""NV003 - Mỵ Châu (công chúa Âu Lạc, khoảng 208-179 TCN).
Áo lông ngỗng trắng, dải lưng hồng, tóc búi có trâm vàng. Vẽ bằng cairo, không đọc file."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

TAU = math.tau
META = {"id": "NV003", "ten": "Mỵ Châu", "height": 1.0}

PINK = hex2rgb("#E6A0B4")
WHITE = (0.96, 0.95, 0.92)
WHITE_SH = (0.84, 0.82, 0.80)
HAIR = (0.08, 0.06, 0.06)
LIP = (0.62, 0.28, 0.28)
MOUTH_IN = (0.28, 0.07, 0.07)
SCLERA = (0.95, 0.93, 0.90)
IRIS = (0.10, 0.07, 0.06)
SHADE_RGB = (0.30, 0.12, 0.12)   # bóng đổ, nguồn sáng từ bên trái
DARK = (0.10, 0.06, 0.05)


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


def _shade_right(ctx, pts, a=0.30):
    """Bóng khuất bên phải của một đa giác: lấy các điểm có x > ngưỡng (60% bề rộng)."""
    xs = [q[0] for q in pts]
    x0, x1 = min(xs), max(xs)
    xt = x0 + (x1 - x0) * 0.6
    # cắt đa giác bằng dải dọc: tô bằng mặt nạ đa giác rồi hình chữ nhật (một lần clip)
    ctx.save()
    _path(ctx, pts)
    ctx.clip()
    ctx.rectangle(xt, min(q[1] for q in pts) - 2, x1 - xt + 4, max(q[1] for q in pts) - min(q[1] for q in pts) + 4)
    _c(ctx, SHADE_RGB, a)
    ctx.fill()
    ctx.restore()


# ---------------------------------------------------------------- mặt
def _head(ctx, cx, cy, R, expr, mouth, trim, skin):
    def P(u, v):
        return (cx + u * R, cy + v * R)
    lw = max(0.9, 0.05 * R)
    skin_sh = shade(skin, 0.74)

    # búi tóc phía sau + khối tóc phía sau
    _circle(ctx, *P(-0.62, -1.02), 0.42 * R, HAIR, lw=lw)
    _ell(ctx, *P(-0.25, -0.35), 1.05 * R, 0.98 * R, HAIR, outline=True, lw=lw)
    # mặt
    _ell(ctx, *P(0.05, 0.05), 0.9 * R, 1.0 * R, skin, outline=True, lw=lw)
    # bóng cằm và bóng khuất bên phải (không clip cả khung)
    _ell(ctx, *P(0.1, 0.75), 0.55 * R, 0.22 * R, skin_sh, a=0.45)
    _ell(ctx, *P(0.62, 0.0), 0.3 * R, 0.85 * R, SHADE_RGB, a=0.16)
    # mái tóc chẻ giữa + tóc mai bên trái
    _poly(ctx, [P(-0.95, 0.0), P(-0.92, -0.55), P(-0.3, -1.0), P(0.4, -0.98), P(0.92, -0.45),
                P(0.9, -0.15), P(0.45, -0.52), P(-0.05, -0.42), P(-0.55, -0.2)], HAIR, lw=lw)
    _seg(ctx, P(-0.85, -0.2), P(-0.9, 0.35), max(1.5, 0.12 * R), HAIR, outline=False)
    # trâm vàng cài búi
    _seg(ctx, P(-0.72, -1.06), P(-0.05, -1.24), max(1.2, 0.07 * R), trim, outline=False)
    _circle(ctx, *P(-0.05, -1.24), 0.09 * R, trim, outline=False)

    # lông mày (trong, ngoài) theo biểu cảm
    brow = {"neutral": (-0.36, -0.36), "angry": (-0.22, -0.55), "sad": (-0.58, -0.34),
            "fear": (-0.6, -0.56), "shout": (-0.56, -0.56), "smile": (-0.44, -0.40),
            "determined": (-0.30, -0.36)}.get(expr, (-0.36, -0.36))
    bw = max(1.6, lw * 2.0)

    for u in (0.02, 0.42):
        ex, ey = P(u, -0.12)
        _seg(ctx, P(u - 0.13, brow[0]), P(u + 0.13, brow[1]), bw, HAIR, outline=False)
        if expr == "smile":          # mắt cong hình trăng
            ctx.set_line_width(max(1.4, lw * 1.6)); _c(ctx, DARK)
            ctx.arc(ex, ey + 0.06 * R, 0.13 * R, math.pi * 1.12, math.pi * 1.88)
            ctx.stroke()
            continue
        rx, ry = 0.15 * R, 0.11 * R
        if expr in ("shout", "fear"):
            rx, ry = 0.17 * R, 0.14 * R
        elif expr == "sad":
            ry = 0.08 * R
        elif expr == "determined":
            ry = 0.06 * R
        _ell(ctx, ex, ey, rx, ry, SCLERA, outline=True, lw=lw * 0.6)
        _circle(ctx, ex + 0.02 * R, ey + 0.01 * R, 0.065 * R, IRIS, outline=False)
        if R > 12:
            _circle(ctx, ex + 0.05 * R, ey - 0.03 * R, 0.022 * R, (1, 1, 1), outline=False)
        # mí trên: đậm hơn ở mắt giận/quyết; nếp nhăn sợ/la
        lid = max(1.2, lw * 1.4)
        if expr in ("angry", "determined"):
            _seg(ctx, P(u - 0.16, -0.22 if u < 0.2 else -0.18), P(u + 0.16, -0.12), lid * 1.3, skin_sh, outline=False)
        elif expr == "sad":
            _seg(ctx, P(u - 0.14, -0.2), P(u + 0.12, -0.14), lid, skin_sh, outline=False)
        elif expr in ("shout", "fear"):
            _seg(ctx, P(u - 0.15, -0.26), P(u + 0.15, -0.26), lid * 0.7, skin_sh, outline=False)

    if expr in ("shout", "fear"):   # nếp trán
        for k in (-0.28, -0.14):
            _seg(ctx, P(-0.1, k - 0.05), P(0.55, k - 0.05), lw * 0.7, skin_sh, outline=False)

    # mũi
    _seg(ctx, P(0.5, -0.08), P(0.6, 0.12), lw, skin_sh, outline=False)
    _seg(ctx, P(0.6, 0.12), P(0.5, 0.16), lw, skin_sh, outline=False)
    # má hồng
    _ell(ctx, *P(0.18, 0.2), 0.16 * R, 0.09 * R, PINK, a=0.35)

    _mouth(ctx, P, R, mouth, expr, lw)


def _mouth(ctx, P, R, mouth, expr, lw):
    lipw = max(1.2, lw * 1.5)
    if mouth == "X":   # m, b, p: môi khép
        if expr == "smile":
            a, b, c, d = P(0.28, 0.40), P(0.38, 0.52), P(0.5, 0.52), P(0.58, 0.34)
        elif expr == "sad":
            a, b, c, d = P(0.28, 0.48), P(0.38, 0.38), P(0.5, 0.38), P(0.58, 0.50)
        elif expr in ("angry", "determined"):
            a, b, c, d = P(0.28, 0.45), P(0.38, 0.44), P(0.5, 0.43), P(0.57, 0.46)
        elif expr in ("shout", "fear"):
            _ell(ctx, *P(0.42, 0.45), (0.13 if expr == "shout" else 0.08) * R,
                 (0.2 if expr == "shout" else 0.12) * R, MOUTH_IN, outline=True, lw=lw * 0.8)
            return
        else:
            a, b, c, d = P(0.28, 0.44), P(0.38, 0.46), P(0.5, 0.46), P(0.57, 0.43)
        ctx.move_to(*a)
        ctx.curve_to(*b, *c, *d)
        ctx.set_line_width(lipw)
        _c(ctx, LIP)
        ctx.stroke()
        return

    m = P(0.42, 0.44)
    boost = 1.25 if expr == "shout" else 1.0
    if mouth == "A":     # há miệng rộng, lưỡi thấp
        _ell(ctx, *m, 0.14 * R, 0.21 * R * boost, MOUTH_IN, outline=True, lw=lw * 0.8)
        _ell(ctx, m[0], m[1] + 0.13 * R, 0.08 * R, 0.05 * R, (0.7, 0.3, 0.3), a=0.8)
    elif mouth == "E":   # miệng dẹt, mở ngang
        _ell(ctx, *m, 0.21 * R, 0.09 * R * boost, MOUTH_IN, outline=True, lw=lw * 0.8)
        _seg(ctx, P(0.24, 0.41), P(0.6, 0.41), max(0.8, 0.03 * R), (0.97, 0.95, 0.9), outline=False)
    elif mouth == "I":   # cười nhẹ, khe hẹp, răng trên
        _ell(ctx, *m, 0.2 * R, 0.04 * R, MOUTH_IN, outline=True, lw=lw * 0.6)
        _seg(ctx, P(0.24, 0.41), P(0.6, 0.41), max(0.8, 0.03 * R), (0.97, 0.95, 0.9), outline=False)
    elif mouth == "O":   # môi tròn, viền môi hồng đậm
        _ell(ctx, *m, 0.1 * R, 0.14 * R * boost, MOUTH_IN, outline=True, lw=lw * 0.8)
        ctx.set_line_width(lipw * 0.8); _c(ctx, LIP)
        ctx.arc(m[0], m[1], 0.12 * R, 0, TAU); ctx.stroke()
    elif mouth == "U":   # môi chu nhỏ
        _ell(ctx, m[0] + 0.04 * R, m[1], 0.055 * R, 0.07 * R, MOUTH_IN, outline=True, lw=lw * 0.8)
        ctx.set_line_width(lipw); _c(ctx, LIP)
        ctx.arc(m[0] + 0.04 * R, m[1], 0.09 * R, 0, TAU); ctx.stroke()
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

    def arm(a, col, cuff=False):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 11, col)
        _seg(ctx, e, h, 9, col)
        if cuff:   # viền cổ tay màu vàng kit
            _seg(ctx, e, _pt(e, a[0] + a[1], 4), 10, trim, outline=False)
        _circle(ctx, h[0], h[1], 3.4, skin, lw=1)
        return h

    arm(p["armB"], WHITE_SH, cuff=True)

    # chân ẩn dưới váy, chỉ thấy giày
    for fx, lg in ((-6, p["legB"]), (8, p["legF"])):
        x = fx + lg[0] * 0.25
        _poly(ctx, [(x - 4, -3), (x + 9, -3), (x + 9, 0), (x - 4, 0)], (0.15, 0.10, 0.07), lw=1)

    # váy lông ngỗng xoè + bóng khuất
    sk = [(hip[0] - 12, hip[1] - 4), (hip[0] + 12, hip[1] - 4),
          (hip[0] + 24 + sw, -1), (hip[0] - 24 + sw, -1)]
    _poly(ctx, sk, WHITE, lw=1.5)
    _shade_right(ctx, sk, 0.26)
    _seg(ctx, (hip[0] - 24 + sw, -2.5), (hip[0] + 24 + sw, -2.5), 2.5, trim, outline=False)
    for i in range(6):   # nếp xếp lông ngỗng
        x = hip[0] - 20 + sw + i * 8
        _seg(ctx, (x, -6), (x + 3, -14), 1.2, shade(WHITE, 0.82), outline=False)
        _seg(ctx, (x + 4, -2), (x + 6, -8), 0.9, shade(WHITE, 0.86), outline=False)

    # dải lưng hồng
    _poly(ctx, [(hip[0] - 13, hip[1] - 7), (hip[0] + 13, hip[1] - 7),
                (hip[0] + 14, hip[1] - 1), (hip[0] - 14, hip[1] - 1)], PINK, lw=1)

    # thân áo
    tp = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
          (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, tp, WHITE, lw=1.5)
    _shade_right(ctx, tp, 0.26)
    # cổ áo: lớp trong màu kit, viền hồng
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vb = (mid[0] + 6 * n[0], mid[1] + 6 * n[1])
    l, r = (sh[0] - 9 * n[0], sh[1] - 9 * n[1]), (sh[0] + 9 * n[0], sh[1] + 9 * n[1])
    _poly(ctx, [l, r, vb], inner, outline=False)
    _seg(ctx, l, vb, 1.6, PINK, outline=False)
    _seg(ctx, r, vb, 1.6, PINK, outline=False)

    # cổ, bóng cổ dưới cằm, đầu
    _seg(ctx, sh, head, 6, skin, outline=False)
    _ell(ctx, head[0] + 2, head[1] + 9, 6, 3, shade(skin, 0.7), a=0.5)
    _head(ctx, head[0], head[1], 9.5, expr, mouth, trim, skin)

    arm(p["armF"], WHITE, cuff=True)


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, ph, expr, mouth, trim, skin):
    inner = hex2rgb(kit.get("mau_ao") or "#795548")
    ctx.translate(0, 1.5 * math.sin(TAU * ph))
    body = [(-14, -10), (14, -10), (62, 8), (80, 40), (88, 130), (-88, 130), (-80, 40), (-62, 8)]
    _poly(ctx, body, WHITE, lw=2.5)
    _shade_right(ctx, body, 0.26)
    # nếp lông ngỗng ở vạt áo
    for i in range(7):
        x = -80 + i * 26
        _seg(ctx, (x, 118), (x + 10, 104), 1.4, shade(WHITE, 0.85), outline=False)
    # cổ áo
    _poly(ctx, [(-14, -10), (14, -10), (0, 44)], inner, outline=False)
    _seg(ctx, (-14, -10), (0, 44), 3, PINK, outline=False)
    _seg(ctx, (14, -10), (0, 44), 3, PINK, outline=False)
    _seg(ctx, (-62, 8), (-14, -10), 2.5, trim, outline=False)
    _seg(ctx, (62, 8), (14, -10), 2.5, trim, outline=False)
    # cổ, bóng cằm đổ xuống cổ
    _seg(ctx, (0, -30), (0, -8), 20, skin, outline=False)
    _ell(ctx, 4, -24, 13, 6, shade(skin, 0.7), a=0.45)
    _head(ctx, 0, -42, 30, expr, mouth, trim, skin)


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Mỵ Châu. view='full' hoặc 'bust'; expr: neutral/angry/determined/sad/shout/smile/fear;
    mouth: X (m,b,p), A, E, I, O, U, F (răng-môi)."""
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
