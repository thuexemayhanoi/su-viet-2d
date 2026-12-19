# -*- coding: utf-8 -*-
"""NV006 - Rùa vàng Kim Quy (linh vật, thần giúp nước), phong cách cutout cairo.

Quy ước: view="full" gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
view="bust" gốc giữa ngực, đầu cao khoảng 60 đơn vị. Nguồn sáng chính ở phía trên-bên trái.
Kim Quy không dùng trang phục nên kit không ảnh hưởng hình thể."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV006", "ten": "Rùa vàng Kim Quy", "height": 1.0}

TAU = math.tau
GOLD = hex2rgb("#FFD700")
SHELL = shade(GOLD, 0.92)
SCUTE_LINE = shade(GOLD, 0.40)
HEAD = (0.86, 0.72, 0.22)
HEAD_DK = shade(HEAD, 0.66)
LEG = (0.80, 0.66, 0.20)
LEG_DK = shade(LEG, 0.58)
PLASTRON = (0.98, 0.90, 0.52)
EYE_W = (0.98, 0.96, 0.85)
DARK = (0.10, 0.07, 0.05)
MOUTH_IN = (0.22, 0.06, 0.04)
GLOW_RGB = (1.0, 0.92, 0.45)

# (lông mày trái, phải) theo đơn vị u, dương = xuống
BROW = {"neutral": (0.0, 0.0), "angry": (-0.2, 1.4), "determined": (0.3, 0.9),
        "sad": (1.2, -0.8), "shout": (-0.6, -0.6), "fear": (-1.6, -1.6),
        "smile": (-0.6, -0.6)}
# mí che: (trái, phải) theo bán kính mắt, 1 = che hết
LID = {"neutral": (-0.45, -0.40), "determined": (-0.2, -0.75), "angry": (-0.6, -0.1),
       "sad": (-0.1, -0.9)}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, cx, cy, rx, ry):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()


def _eo(ctx, cx, cy, rx, ry, rgb, lw=1.8):
    _ell(ctx, cx, cy, rx, ry)
    _c(ctx, rgb); ctx.fill_preserve()
    ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _glow(ctx, cx, cy, r, a):
    g = cairo.RadialGradient(cx, cy, 0, cx, cy, r)
    g.add_color_stop_rgba(0.0, GLOW_RGB[0], GLOW_RGB[1], GLOW_RGB[2], a)
    g.add_color_stop_rgba(0.55, GLOW_RGB[0], GLOW_RGB[1], 0.3, a * 0.45)
    g.add_color_stop_rgba(1.0, GLOW_RGB[0], 0.85, 0.3, 0.0)
    ctx.set_source(g)
    ctx.arc(cx, cy, r, 0, TAU); ctx.fill()


def _hexpath(ctx, hx, hy, r):
    for k in range(6):
        a = math.radians(30 + 60 * k)
        x, y = hx + r * 0.9 * math.cos(a), hy + r * 0.9 * math.sin(a)
        if k == 0:
            ctx.move_to(x, y)
        else:
            ctx.line_to(x, y)
    ctx.close_path()


def _shell(ctx, cx, cy, rx, ry, pulse=0.0):
    """Mai rùa: ô lục giác đổ sáng theo nguồn trên-trái. Gom viền thành một lệnh stroke để nhanh."""
    _eo(ctx, cx, cy, rx, ry, SHELL, lw=2.2)
    ctx.save()
    _ell(ctx, cx, cy, rx, ry); ctx.clip()
    r = ry * 0.36
    im = int(rx / (1.732 * r)) + 2
    jm = int(ry / (1.5 * r)) + 2
    cells = []
    for j in range(-jm, jm + 1):
        for i in range(-im, im + 1):
            hx = cx + (i * 1.732 + (j % 2) * 0.866) * r
            hy = cy + j * 1.5 * r
            dx, dy = (hx - cx) / rx, (hy - cy) / ry
            if dx * dx + dy * dy > 1.2:
                continue
            lit = max(0.62, min(1.18, 0.95 - 0.30 * (0.6 * dx + 0.8 * dy)))
            if (i + j) % 2:
                lit *= 0.93
            cells.append((hx, hy, lit))
    for hx, hy, lit in cells:
        _hexpath(ctx, hx, hy, r)
        _c(ctx, shade(GOLD, lit)); ctx.fill()
    for hx, hy, _ in cells:
        _hexpath(ctx, hx, hy, r)
    ctx.set_line_width(1.0); _c(ctx, SCUTE_LINE, 0.75); ctx.stroke()
    lg = cairo.LinearGradient(cx - rx, cy - ry, cx + rx * 0.6, cy + ry)
    lg.add_color_stop_rgba(0.0, 1, 1, 0.9, 0.0)
    lg.add_color_stop_rgba(0.6, 0.2, 0.1, 0.0, 0.0)
    lg.add_color_stop_rgba(1.0, 0.2, 0.1, 0.0, 0.38)
    ctx.set_source(lg); ctx.paint()
    _circle(ctx, cx, cy, r * 0.5, mix(GOLD, (1, 1, 0.7), 0.3), lw=1.2)
    ctx.restore()
    _ell(ctx, cx, cy, rx, ry)
    ctx.set_line_width(2.2); _c(ctx, OUTLINE); ctx.stroke()
    _ell(ctx, cx, cy, rx * 0.97, ry * 0.97)
    ctx.set_line_width(3.0); _c(ctx, GLOW_RGB, 0.25 + pulse); ctx.stroke()
    _ell(ctx, cx - 0.35 * rx, cy - 0.5 * ry, 0.3 * rx, 0.14 * ry)
    _c(ctx, (1, 1, 0.92), 0.45); ctx.fill()


def _brow_lid(ctx, ex, ey, er, u, expr):
    bl, br = BROW.get(expr, BROW["neutral"])
    by = ey - er - 1.6 * u
    # lông mày dày hơn, đầu trong (phải) gần mõm
    _seg(ctx, (ex - er, by + bl * u), (ex + er, by + br * u), 2.2 * u, DARK, outline=False)
    if expr in LID:
        ll, rr = LID[expr]
        L = ey + ll * er
        R = ey + rr * er
        _poly(ctx, [(ex - er - u, ey - er - 2 * u), (ex + er + u, ey - er - 2 * u),
                    (ex + er + u, R), (ex - er - u, L)], HEAD, outline=False)
        _seg(ctx, (ex - er - u, L), (ex + er + u, R), 1.4 * u, DARK, outline=False)


def _eye(ctx, hx, hy, u, expr):
    ex, ey = hx + 5 * u, hy - 4 * u
    if expr == "smile":
        ctx.arc(ex, ey + 0.8 * u, 3.2 * u, math.pi * 1.1, math.pi * 1.9)
        ctx.set_line_width(2.0 * u); _c(ctx, DARK); ctx.stroke()
        return
    er = 4.4 * u if expr in ("shout", "fear") else 3.6 * u
    if expr == "fear":
        er = 4.8 * u
    _circle(ctx, ex, ey, er, EYE_W, lw=1.4 * u)
    py = ey + (1.2 * u if expr == "sad" else 0.4 * u)
    pr = (1.2 if expr == "fear" else 1.6 if expr == "shout" else 2.2) * u
    px = ex + (0.4 if expr == "fear" else 0.9) * u
    _circle(ctx, px, py, pr, DARK, outline=False)
    _circle(ctx, px + 0.4 * u, py - 0.8 * u, 0.7 * u, (1, 1, 0.95), outline=False)
    _brow_lid(ctx, ex, ey, er, u, expr)
    _circle(ctx, hx - 5 * u, ey - 1 * u, 1.8 * u, HEAD_DK, outline=False)


def _mouth(ctx, mx, my, u, shape, expr):
    """Khẩu hình tiếng Việt, đặt ở mép dưới mõm, gọn để không lấn ra ngoài đầu.
    X(m,b,p) A(a,ă,â) E(e,ê) I(i,y) O(o,ô,ơ) U(u,ư) F(ph,v)."""
    k = 1.25 if expr == "shout" else 1.0
    if shape == "X":          # ngậm môi: vạch ngắn, môi trên và dưới khép
        _seg(ctx, (mx - 2.6 * u, my), (mx + 2.6 * u, my), 1.3 * u, DARK, outline=False)
    elif shape == "A":
        _eo(ctx, mx, my, 1.8 * u * k, 2.7 * u * k, MOUTH_IN, lw=1.0 * u)
    elif shape == "E":
        _eo(ctx, mx, my, 2.9 * u * k, 1.7 * u * k, MOUTH_IN, lw=1.0 * u)
    elif shape == "I":        # miệng dẹt rộng
        _eo(ctx, mx, my, 3.2 * u * k, 0.9 * u * k, MOUTH_IN, lw=1.0 * u)
    elif shape == "O":
        _eo(ctx, mx, my, 1.8 * u * k, 1.8 * u * k, MOUTH_IN, lw=1.0 * u)
    elif shape == "U":        # chu môi nhô về phía trước mõm
        _eo(ctx, mx + 1.2 * u, my, 1.2 * u, 1.4 * u, MOUTH_IN, lw=1.0 * u)
    elif shape == "F":        # răng trên chạm môi dưới
        _poly(ctx, [(mx - 1.6 * u, my - 0.6 * u), (mx + 1.6 * u, my - 0.6 * u),
                    (mx + 1.6 * u, my + 0.9 * u), (mx - 1.6 * u, my + 0.9 * u)], (0.97, 0.96, 0.9), lw=0.8)
        _seg(ctx, (mx - 3.0 * u, my + 1.3 * u), (mx + 3.0 * u, my + 1.3 * u), 1.1 * u, DARK, outline=False)
    if expr == "smile":
        ctx.arc(mx - 1 * u, my - 1.5 * u, 3.4 * u, math.pi * 0.15, math.pi * 0.6)
        ctx.set_line_width(1.2 * u); _c(ctx, DARK); ctx.stroke()
    elif expr == "sad":
        ctx.arc(mx, my + 3.5 * u, 3.2 * u, math.pi * 1.25, math.pi * 1.75)
        ctx.set_line_width(1.2 * u); _c(ctx, DARK); ctx.stroke()


def _head(ctx, hx, hy, R, expr, mouth):
    u = R / 17.0
    _circle(ctx, hx, hy, R, HEAD, lw=2.2)
    _ell(ctx, hx + 2 * u, hy + 9 * u, 11 * u, 4 * u)
    _c(ctx, HEAD_DK, 0.55); ctx.fill()
    _eo(ctx, hx + 13 * u, hy + 3 * u, 8 * u, 6 * u, mix(HEAD, (1, 1, 0.8), 0.35), lw=1.6)
    _circle(ctx, hx + 16 * u, hy + 0.5 * u, 1.1 * u, DARK, outline=False)
    _eye(ctx, hx, hy, u, expr)
    # miệng bám vào mép dưới mõm (mõm kéo dài tới hx+21u)
    _mouth(ctx, hx + 15 * u, hy + 8 * u, u, mouth, expr)
    _ell(ctx, hx - 4 * u, hy - 9 * u, 5 * u, 2.2 * u)
    _c(ctx, (1, 1, 0.9), 0.35); ctx.fill()


def _full(ctx, anim, ph, expr, mouth):
    s = math.sin(TAU * ph)
    walk = anim in ("walk", "run")
    ox = oy = lunge = nod = rot = 0.0
    sway = 0.0
    if anim == "idle":
        oy = 1.2 * s
    elif walk:
        oy = 2.5 * abs(s) * (1.5 if anim == "run" else 1.0)
        sway = 2.5 * s
    elif anim == "attack":
        lunge = 14 * math.sin(math.pi * min(1.0, ph * 1.4))
        nod = -4 * math.sin(math.pi * min(1.0, ph * 1.4))
    elif anim == "die":
        rot = math.pi * min(1.0, ph * 1.2)
    elif anim == "dead":
        rot = math.pi
    glow_a = 0.12 if anim == "dead" else 0.42 + 0.14 * math.sin(TAU * ph)
    pulse = 0.0 if anim == "dead" else 0.1 * (1 + s) / 2

    shadow_k = 1.0 - 0.5 * (abs(rot) / math.pi)
    _ell(ctx, 12, 0, 74 * shadow_k, 9 * shadow_k)
    ctx.set_source_rgba(0, 0, 0, (0.30 if anim != "dead" else 0.18) * shadow_k); ctx.fill()

    ctx.save()
    if rot:
        ctx.translate(-4, -66); ctx.rotate(rot); ctx.translate(4, 66)
    _glow(ctx, ox, -60 + oy, 130, glow_a)

    # chân đi theo cặp chéo: chân trước trái cùng nhịp chân sau phải
    legs = [(-44, 0.5, LEG_DK), (24, 0.0, LEG_DK), (-34, 0.0, LEG), (32, 0.5, LEG)]
    for xoff, off, col in legs:
        if walk:
            ph2 = (ph + off) % 1.0
            sw = 14 * math.sin(TAU * ph2)
            lift = 7 * max(0.0, math.cos(TAU * ph2))
        elif anim == "attack":
            sw, lift = 3 * (1 if xoff > 0 else -1), 0
        else:
            sw, lift = 0.0, 0.0
        top = (xoff + ox + sway * 0.3, -46 + oy)
        foot = (xoff + sw + ox, -4 - lift)
        if anim in ("die", "dead"):
            foot = (xoff + ox + 8, -30 + (xoff > 0) * 20)
        _seg(ctx, top, foot, 15, col)
        _seg(ctx, (top[0] - 3, top[1] + 4), (foot[0] - 3, foot[1] - 2), 3, shade(col, 1.25), outline=False)
        _circle(ctx, foot[0], foot[1], 7, col, lw=1.5)

    wag = 3 * s if anim != "dead" else 0
    _seg(ctx, (-58 + ox, -60 + oy), (-72 + ox, -54 + oy + wag), 6, LEG)

    _eo(ctx, -4 + ox, -34 + oy, 50, 12, PLASTRON, lw=1.8)
    _eo(ctx, 2 + ox, -28 + oy, 40, 6, shade(PLASTRON, 0.82), lw=0.01)
    _shell(ctx, -4 + ox, -66 + oy, 56, 38, pulse)

    # cổ cong nối từ thân mai tới đầu; khi đi thì đong đưa, khi chết thì rũ xuống
    hx = 66 + ox + lunge
    hy = -92 + oy + nod + (1.0 * s if anim == "idle" else 0)
    if walk:
        hx += 1.5 * s; hy += 1.5 * math.cos(TAU * ph)
    if anim == "dead":
        hy += 8
    mid = ((34 + ox + hx) / 2 - 4, (-62 + oy + hy) / 2 + 4)
    ctx.move_to(34 + ox, -62 + oy)
    ctx.curve_to(mid[0] - 6, -62 + oy, mid[0] + 4, hy + 10, hx - 6, hy + 6)
    ctx.set_line_width(19); _c(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(16); _c(ctx, HEAD); ctx.stroke()
    _head(ctx, hx, hy, 17, expr, mouth)
    ctx.restore()


def _bust(ctx, ph, expr, mouth):
    b = 1.2 * math.sin(TAU * ph)
    _glow(ctx, 10, -40 + b, 120, 0.45 + 0.12 * math.sin(TAU * ph))
    _shell(ctx, -26, -16 + b, 46, 40, 0.1 * (1 + math.sin(TAU * ph)) / 2)
    _eo(ctx, 6, 18 + b, 40, 24, HEAD, lw=2.0)
    _ell(ctx, 14, 30 + b, 26, 8)
    _c(ctx, HEAD_DK, 0.5); ctx.fill()
    # cổ cong liền mạch từ mép mai tới đầu
    ctx.move_to(14, 6 + b)
    ctx.curve_to(26, -4 + b, 30, -18 + b, 30, -30 + b)
    ctx.set_line_width(24); _c(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(20); _c(ctx, HEAD); ctx.stroke()
    _head(ctx, 30, -44 + b, 28, expr, mouth)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Kim Quy. kit không cần thiết (không có trang phục), giữ để đồng bộ API."""
    ctx.save()
    if view == "bust":
        _bust(ctx, ph, expr, mouth)
    else:
        _full(ctx, anim, ph, expr, mouth)
    ctx.restore()
