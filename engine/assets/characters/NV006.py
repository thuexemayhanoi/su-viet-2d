# -*- coding: utf-8 -*-
"""NV006 - Rùa vàng Kim Quy (linh vật, thần giúp nước). Cutout 2D bằng cairo.
view="full": toàn thân nhìn nghiêng, gốc tại điểm chạm đất, 100 đơn vị = 1,8 m.
view="bust": cận cảnh, gốc giữa ngực, đầu cao ~60 đơn vị.
Kim Quy không mặc kit (bible ghi "-"), nên tham số kit bị bỏ qua.
Ánh sáng: một nguồn chính ở phía trên bên trái; mảng tối đổ về phải-dưới."""
import math
import random
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV006", "ten": "Rùa vàng Kim Quy", "height": 1.0, "creature": True}

TAU = math.tau
GOLD = hex2rgb("#FFD700")
GOLD_D = shade(GOLD, 0.7)
GOLD_L = mix(GOLD, (1.0, 0.97, 0.80), 0.55)
SNOUT = mix(GOLD, (1.0, 0.97, 0.80), 0.35)
CREAM = (1.0, 0.97, 0.80)
BELLY = mix(GOLD, CREAM, 0.6)
DARK = (0.12, 0.08, 0.05)
FLESH = (0.75, 0.35, 0.32)
CHEEK = (0.95, 0.42, 0.30)

_rng = random.Random(6)
_SPARK = [(_rng.uniform(0, TAU), _rng.uniform(0.85, 1.2), _rng.random()) for _ in range(7)]


def _build_hex():
    R = 11.0
    dx, dy = 1.5 * R, math.sqrt(3) * R
    verts = [(R * math.cos(math.pi / 3 * k), R * math.sin(math.pi / 3 * k)) for k in range(6)]
    seen, edges = set(), []
    for i in range(-9, 10):
        for j in range(-6, 7):
            hx, hy = i * dx, j * dy + (dy / 2 if i % 2 else 0)
            pts = [(hx + vx, hy + vy) for vx, vy in verts]
            for k in range(6):
                a, b = pts[k], pts[(k + 1) % 6]
                ka = (round(a[0], 1), round(a[1], 1))
                kb = (round(b[0], 1), round(b[1], 1))
                ek = (ka, kb) if ka < kb else (kb, ka)
                if ek not in seen:
                    seen.add(ek)
                    edges.append((a, b))
    return edges


_HEX = _build_hex()  # tính một lần lúc import

LID = {"neutral": (-0.9, -0.9), "angry": (-0.9, -0.1), "determined": (-0.55, -0.55),
       "sad": (-0.1, -0.9), "shout": (-1.1, -1.1), "fear": (-1.25, -1.25),
       "smile": (-0.3, -0.3)}
BROW = {"neutral": (-14, -14), "angry": (-13, -5), "determined": (-12, -12),
        "sad": (-8, -16), "shout": (-17, -17), "smile": (-15, -16), "fear": (-19, -19)}
CORN = {"smile": 3.5, "sad": -3.5, "angry": -1.5}
MOUTH_SPEC = {"A": (8, 8), "E": (9, 5), "I": (11, 2.2), "O": (5.5, 6.5), "U": (3.4, 3.4),
              "F": (8, 3), "W": (6.5, 4.5), "T": (7, 3.5), "N": (7, 2.5)}


def _col(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ellpath(ctx, cx, cy, rx, ry):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.new_sub_path()
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()


def _ell(ctx, cx, cy, rx, ry, rgb, outline=True, lw=2.0, a=1.0):
    _ellpath(ctx, cx, cy, rx, ry)
    _col(ctx, rgb, a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _col(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _glow(ctx, cx, cy, r, k):
    if k <= 0.02:
        return
    g = cairo.RadialGradient(cx, cy, r * 0.25, cx, cy, r)
    g.add_color_stop_rgba(0.0, 1.0, 0.95, 0.5, min(0.5, 0.45 * k))
    g.add_color_stop_rgba(0.5, 1.0, 0.85, 0.3, min(0.25, 0.2 * k))
    g.add_color_stop_rgba(1.0, 1.0, 0.8, 0.2, 0.0)
    ctx.new_path()
    ctx.set_source(g)
    ctx.rectangle(cx - r, cy - r, 2 * r, 2 * r)
    ctx.fill()


def _dome_path(ctx, cx, by, rx, ry):
    ctx.new_path()
    ctx.save()
    ctx.translate(cx, by)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, math.pi, TAU)
    ctx.restore()
    ctx.close_path()


def _dome(ctx, cx, by, rx, ry):
    """Mai vòm nhìn nghiêng: nửa elip trên đường đáy by, kèm yếm (bụng) sáng màu bên dưới."""
    rim = ry * 0.22
    _ell(ctx, cx, by, rx * 0.97, rim, BELLY, lw=2.2)          # yếm / mép bụng
    _dome_path(ctx, cx, by, rx, ry)
    g = cairo.RadialGradient(cx - rx * 0.4, by - ry * 0.75, ry * 0.1, cx, by - ry * 0.3, rx * 1.1)
    g.add_color_stop_rgb(0.0, *GOLD_L)
    g.add_color_stop_rgb(0.5, *GOLD)
    g.add_color_stop_rgb(1.0, *GOLD_D)
    ctx.set_source(g)
    ctx.fill_preserve()
    # ---- mọi chi tiết trên mai nằm trong clip
    ctx.save()
    ctx.clip()
    # lưới lục giác (hoa văn mai)
    ctx.new_path()
    ctx.save()
    ctx.translate(cx, by - ry * 0.55)
    sc = rx / 64.0
    ctx.scale(sc, sc * ry / 42.0)
    for a, b in _HEX:
        ctx.move_to(*a)
        ctx.line_to(*b)
    ctx.restore()
    ctx.set_line_width(1.4)
    _col(ctx, GOLD_D, 0.9)
    ctx.stroke()
    # mảng tối đổ khối về phải-dưới
    sh = cairo.LinearGradient(cx - rx, by - ry, cx + rx, by)
    sh.add_color_stop_rgba(0.0, 0, 0, 0, 0.0)
    sh.add_color_stop_rgba(0.5, 0, 0, 0, 0.0)
    sh.add_color_stop_rgba(1.0, 0.25, 0.12, 0.0, 0.5)
    ctx.set_source(sh)
    ctx.rectangle(cx - rx, by - ry, 2 * rx, ry + 2)
    ctx.fill()
    # bóng sát mép dưới mai
    sh2 = cairo.LinearGradient(0, by - ry * 0.3, 0, by)
    sh2.add_color_stop_rgba(0.0, 0.2, 0.1, 0.0, 0.0)
    sh2.add_color_stop_rgba(1.0, 0.2, 0.1, 0.0, 0.35)
    ctx.set_source(sh2)
    ctx.rectangle(cx - rx, by - ry * 0.3, 2 * rx, ry * 0.3 + 1)
    ctx.fill()
    # điểm sáng
    _ell(ctx, cx - rx * 0.38, by - ry * 0.68, rx * 0.2, ry * 0.1, CREAM, outline=False, a=0.55)
    ctx.restore()
    # viền mai
    _dome_path(ctx, cx, by, rx, ry)
    ctx.set_line_width(2.6)
    _col(ctx, OUTLINE)
    ctx.stroke()
    # gờ ngăn giữa mai và yếm
    ctx.new_path()
    ctx.move_to(cx - rx, by)
    ctx.line_to(cx + rx, by)
    ctx.set_line_width(3.5)
    _col(ctx, OUTLINE)
    ctx.stroke()
    ctx.new_path()
    ctx.move_to(cx - rx + 2, by - 0.5)
    ctx.line_to(cx + rx - 2, by - 0.5)
    ctx.set_line_width(1.6)
    _col(ctx, GOLD_L)
    ctx.stroke()


def _eye(ctx, ex, ey, rx, ry, expr):
    if expr == "smile":
        ctx.new_path()
        ctx.arc(ex, ey + 3, rx, math.pi * 1.15, math.pi * 1.85)
        ctx.set_line_width(2.8)
        _col(ctx, DARK)
        ctx.set_line_cap(1)
        ctx.stroke()
        return
    if expr == "fear":
        ry *= 1.25
    elif expr in ("determined", "angry"):
        ry *= 0.75
    _ell(ctx, ex, ey, rx, ry, CREAM, lw=1.6)
    _ell(ctx, ex + 1.2, ey + 0.5, rx * 0.58, ry * 0.74, DARK, outline=False)
    _circle(ctx, ex + 2.4, ey - 1.8, 1.5, (1, 1, 1), outline=False)
    L, R = LID.get(expr, LID["neutral"])
    _seg(ctx, (ex - rx * 1.05, ey + ry * L), (ex + rx * 1.05, ey + ry * R), 2.8, DARK, outline=False)


def _mouth(ctx, m, expr):
    mx, my = 24.0, 17.0
    if expr == "shout" and m == "X":
        m = "A"
    if m == "X":
        k = CORN.get(expr, 0.0)
        ctx.new_path()
        ctx.move_to(mx - 12, my - k)
        ctx.curve_to(mx - 4, my + 2, mx + 4, my + 2, mx + 12, my - k)
        ctx.set_line_width(3.2)
        ctx.set_line_cap(1)
        _col(ctx, DARK)
        ctx.stroke()
        return
    rx, ry = MOUTH_SPEC.get(m, (8, 6))
    if expr == "shout":
        rx, ry = rx * 1.1, ry * 1.35
    if m == "U":
        _ell(ctx, mx - 1, my, rx + 2.5, ry + 2.5, GOLD_D, lw=1.2)
    _ell(ctx, mx, my, rx, ry, DARK, lw=1.2)
    if m in ("A", "E", "O", "F", "W"):
        _ell(ctx, mx, my + ry * 0.5, rx * 0.6, ry * 0.35, FLESH, outline=False)
    if m == "F":
        _seg(ctx, (mx - 7, my - ry + 0.5), (mx + 7, my - ry + 0.5), 2, CREAM, outline=False)
    if m == "N":
        _seg(ctx, (mx - 4, my - 1), (mx + 4, my - 1), 1.6, CREAM, outline=False)


def _head(ctx, expr, mouth):
    """Đầu rùa quanh tâm (0,0), cao ~60."""
    _ell(ctx, 0, 0, 34, 28, GOLD_D)
    _ell(ctx, -3, -4, 31, 25, GOLD)
    _ell(ctx, 6, 9, 24, 12, GOLD_D, outline=False, a=0.28)    # mảng tối dưới-phải
    _ell(ctx, -12, -14, 10, 6, GOLD_L, outline=False, a=0.75)
    _ell(ctx, 22, 5, 16, 12, SNOUT)
    ctx.new_path()
    ctx.move_to(8, 12)
    ctx.curve_to(18, 18, 30, 17, 38, 10)
    ctx.set_line_width(2.2)
    _col(ctx, GOLD_D)
    ctx.stroke()
    # gờ sống mũi và vảy trán
    ctx.new_path()
    ctx.move_to(14, -16)
    ctx.curve_to(22, -12, 30, -8, 36, -4)
    ctx.set_line_width(1.5)
    _col(ctx, GOLD_D, 0.8)
    ctx.stroke()
    for vx, vy in ((-14, -20), (-8, -23), (-18, -12)):
        _circle(ctx, vx, vy, 1.6, GOLD_D, outline=False)
    _circle(ctx, 33, -1, 1.9, DARK, outline=False)
    _circle(ctx, 38, 1.5, 1.9, DARK, outline=False)
    if expr in ("angry", "shout", "determined"):
        _ell(ctx, 10, 8, 4, 2.6, CHEEK, outline=False, a=0.55)
    if expr in ("smile", "fear", "sad"):
        _ell(ctx, 8, 4, 3.5, 2.4, CHEEK, outline=False, a=0.45)
    b1, b2 = BROW.get(expr, BROW["neutral"])
    _eye(ctx, 13, -10, 6.8, 6.4, expr)
    _seg(ctx, (6, -10 + b1 * 0.8), (20, -10 + b2 * 0.8), 3.0, DARK, outline=False)
    _eye(ctx, -3, -7, 8.4, 7.8, expr)
    _seg(ctx, (-12, -7 + b1), (6, -7 + b2), 3.8, DARK, outline=False)
    _mouth(ctx, mouth, expr)


def _pose(anim, ph):
    s = math.sin(TAU * ph)
    p = dict(bob=0.0, amp=0.0, lift=0.0, head_dx=0.0, head_dy=1.2 * s, htilt=0.0,
             glow=0.75 + 0.25 * s, flash=0.0, rot=0.0, splay=0.0)
    if anim == "walk":
        p.update(bob=1.5 * abs(s), amp=9.0, lift=6.0, head_dy=2.0 * s)
    elif anim == "run":
        p.update(bob=3.0 * abs(s), amp=15.0, lift=10.0, head_dy=3.0 * s, head_dx=6.0)
    elif anim == "attack":
        lunge = math.sin(math.pi * min(1.0, ph / 0.6)) if ph < 0.6 else 0.0
        p.update(head_dx=20.0 * lunge, head_dy=-4.0 * lunge, glow=0.8 + 0.2 * s + 0.6 * lunge,
                 flash=1.0 if lunge > 0.6 else 0.0)
    elif anim in ("die", "dead"):
        r = min(1.0, ph * 1.3) if anim == "die" else 1.0
        p.update(rot=-8.0 * r, glow=0.75 * (1 - r) + 0.1 * r, head_dy=30.0 * r, head_dx=8.0 * r,
                 htilt=25.0 * r, splay=1.0 * r, bob=-4.0 * r)
    return p


def _leg(ctx, top, foot, col):
    _seg(ctx, top, foot, 17, col)
    _ell(ctx, foot[0] + 4, foot[1] - 2, 11, 6, col)
    for dy in (-3, 0.0, 3):
        _seg(ctx, (foot[0] + 12, foot[1] - 2 + dy), (foot[0] + 15, foot[1] - 2 + dy * 1.2), 1.6, DARK, outline=False)


def _sparkles(ctx, ph, k, cy=-62, rx=115, ry=72):
    if k < 0.3:
        return
    for ang, r, seed in _SPARK:
        a = ang + TAU * ph * 0.5
        size = 1.4 + 1.2 * (0.5 + 0.5 * math.sin(TAU * ph * 2 + seed * TAU))
        _circle(ctx, rx * r * math.cos(a), cy + ry * r * math.sin(a), size, CREAM, outline=False)


def _neck(ctx, a, b, w):
    _seg(ctx, a, b, w, GOLD)
    _seg(ctx, (a[0] + 2, a[1] + w * 0.28), (b[0], b[1] + w * 0.3), w * 0.3, GOLD_D, outline=False)
    for t in (0.35, 0.6):  # nếp da cổ
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        ctx.new_path()
        ctx.arc(x - 6, y, w * 0.5, -0.6, 0.6)
        ctx.set_line_width(1.3)
        _col(ctx, GOLD_D)
        ctx.stroke()


def _full(ctx, anim, ph, expr, mouth):
    p = _pose(anim, ph)
    sp = p["splay"]
    s = math.sin(TAU * ph)
    _ell(ctx, 12, 0, 100, 8, (0.05, 0.03, 0.02), outline=False, a=0.38)
    ctx.save()
    ctx.translate(0, -p["bob"])
    ctx.rotate(math.radians(p["rot"]))
    _glow(ctx, 0, -60, 130, p["glow"] + 0.6 * p["flash"])

    def foot(base, off):
        a = TAU * (ph + off)
        return (base + p["amp"] * math.sin(a) + 14 * sp * (1 if base > 0 else -1),
                -7 - p["lift"] * max(0.0, -math.cos(a)) + 2 * sp)

    far = shade(GOLD, 0.6)
    _leg(ctx, (-30, -38), foot(-40, 0.5), far)
    _leg(ctx, (30, -38), foot(34, 0.5), far)
    # đuôi ngắn nhọn, vẫy nhẹ
    _poly(ctx, [(-58, -48), (-86, -34 + sp * 6 + 2 * s), (-58, -36)], GOLD_D, lw=2)
    hx = 104 + p["head_dx"]
    hy = -52 + p["head_dy"]
    _neck(ctx, (48, -46), (hx - 10, hy + 2), 24)       # cổ thò ngang ra khỏi mép mai
    _dome(ctx, 0, -40, 64, 50)
    _leg(ctx, (-40, -36), foot(-48, 0.0), GOLD)
    _leg(ctx, (40, -36), foot(46, 0.0), GOLD)
    ctx.save()
    ctx.translate(hx, hy)
    ctx.rotate(math.radians(p["htilt"]))
    ctx.scale(0.72, 0.72)
    _head(ctx, expr, mouth)
    ctx.restore()
    if p["flash"] > 0:
        mxp, myp = hx + 28, hy + 4
        g = cairo.LinearGradient(mxp, myp, mxp + 120, myp)
        g.add_color_stop_rgba(0, 1, 0.97, 0.6, 0.8)
        g.add_color_stop_rgba(1, 1, 0.85, 0.3, 0.0)
        ctx.new_path()
        ctx.move_to(mxp, myp - 3)
        ctx.line_to(mxp + 120, myp - 14)
        ctx.line_to(mxp + 120, myp + 14)
        ctx.line_to(mxp, myp + 3)
        ctx.close_path()
        ctx.set_source(g)
        ctx.fill()
    _sparkles(ctx, ph, p["glow"])
    ctx.restore()


def _bust(ctx, expr, mouth, ph):
    s = math.sin(TAU * ph)
    _ell(ctx, -10, 64, 105, 8, (0.05, 0.03, 0.02), outline=False, a=0.32)
    _glow(ctx, 0, -10, 120, 0.7 + 0.25 * s)
    _neck(ctx, (10, 34), (42, -8 + 1.2 * s), 38)       # cổ thò ngang từ mép mai
    _dome(ctx, -40, 52, 100, 70)                         # mai to phía sau
    _leg(ctx, (30, 44), (42, 62), GOLD)                  # chân trước
    ctx.save()
    ctx.translate(58, -14 + 1.2 * s)
    _head(ctx, expr, mouth)
    ctx.restore()
    _sparkles(ctx, ph, 0.75 + 0.25 * s, cy=0, rx=125, ry=80)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Kim Quy. view: 'full' | 'bust'; expr: neutral, angry, determined, sad, shout, fear, smile;
    mouth: X (m/b/p), A, E, I, O, U, F, W, T, N."""
    ph = ph % 1.0
    if view == "bust":
        _bust(ctx, expr, mouth, ph)
    else:
        _full(ctx, anim, ph, expr, mouth)
