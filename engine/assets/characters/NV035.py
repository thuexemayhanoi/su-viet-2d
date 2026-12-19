# -*- coding: utf-8 -*-
"""NV035 - Chử Đồng Tử (hiển linh): bóng sáng mờ thần đầm Dạ Trạch, cưỡi rồng.
Cutout: viền nâu sẫm, mảng phẳng hai tông (nguồn sáng trên-trái, bóng đổ phải-dưới).
Kit không áp dụng (linh vật)."""
import math
import random
from functools import lru_cache
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV035", "ten": "Chử Đồng Tử (hiển linh)", "height": 1.0}

TAU = math.tau
AURA = hex2rgb("#7FB8DE")
ROBE = mix(AURA, (1, 1, 1), 0.22)
HAIR = (0.10, 0.12, 0.18)
SKIN = mix((1.0, 0.86, 0.72), AURA, 0.18)
GOLD = mix(AURA, (0.95, 0.75, 0.30), 0.60)
DRAGON = mix(AURA, (0.20, 0.62, 0.58), 0.55)
EYE = (0.05, 0.05, 0.09)
LIP = mix(SKIN, (0.66, 0.20, 0.20), 0.70)
INNER = (0.28, 0.04, 0.06)
LIGHT = (-0.30, -0.36)      # hướng ánh sáng: mảng sáng lệch trên-trái
VIS = {"X": (0.15, 0.0), "A": (0.16, 0.26), "E": (0.20, 0.12), "I": (0.26, 0.05),
       "O": (0.13, 0.16), "U": (0.09, 0.09), "F": (0.18, 0.07)}


def _sh(rgb, k):
    return tuple(min(1.0, max(0.0, c * k)) for c in rgb)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


@lru_cache(maxsize=256)
def _ring(cx, cy, rx, ry, n=20, a0=0.0, a1=TAU):
    return tuple((cx + rx * math.cos(a0 + (a1 - a0) * i / n), cy + ry * math.sin(a0 + (a1 - a0) * i / n))
                 for i in range(n + 1))


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _ink(ctx, lw):
    ctx.set_line_width(lw)
    _c(ctx, OUTLINE)
    ctx.stroke()


def _lp(ctx, pts, rgb, lw=2.0):
    """Cắt giấy hai tông: bóng tối đậm phía phải-dưới, mảng sáng lớn lệch về trên-trái."""
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    _path(ctx, pts)
    _c(ctx, _sh(rgb, 0.52))
    ctx.fill_preserve()
    inner = [(cx + (x - cx) * 0.74 + LIGHT[0] * 4, cy + (y - cy) * 0.74 + LIGHT[1] * 4) for x, y in pts]
    _path(ctx, inner)
    _c(ctx, _sh(rgb, 1.12))
    ctx.fill()
    _path(ctx, pts)
    _ink(ctx, lw)


_GRAD_CACHE = {}


def _glow(ctx, x, y, r, rgb, a):
    key = (round(r), rgb, a)
    pat = _GRAD_CACHE.get(key)
    if pat is None:
        pat = cairo.RadialGradient(0, 0, 0, 0, 0, r)
        pat.add_color_stop_rgba(0.0, rgb[0], rgb[1], rgb[2], a)
        pat.add_color_stop_rgba(1.0, rgb[0], rgb[1], rgb[2], 0.0)
        if len(_GRAD_CACHE) < 32:
            _GRAD_CACHE[key] = pat
    ctx.save()
    ctx.translate(x, y)
    ctx.set_source(pat)
    ctx.arc(0, 0, r, 0, TAU)
    ctx.fill()
    ctx.restore()


def _arm(ctx, sh, a1, a2, rgb):
    e = _pt(sh, a1, 18)
    h = _pt(e, a2, 16)
    _seg(ctx, (sh[0] + 1.5, sh[1] + 1.5), (e[0] + 1.5, e[1] + 1.5), 8, _sh(rgb, 0.52), outline=False)
    _seg(ctx, sh, e, 8, rgb)
    _seg(ctx, e, h, 7, rgb)
    _circle(ctx, h[0], h[1], 3.8, SKIN, lw=1.2)
    return h


# ---------------------------------------------------------------- khuôn mặt
def _brow(ctx, x, y, R, slope, lift):
    """slope > 0: đuôi hạ xuống phía sống mũi (giận); < 0: nâng (sợ/buồn). lift: nâng cả lông mày."""
    w = max(2.0, 0.17 * R)
    _seg(ctx, (x - 0.19 * R, y - slope * R - lift * R), (x + 0.19 * R, y + slope * R - lift * R), w, HAIR, outline=False)


def _eye(ctx, x, y, R, expr):
    rx = 0.22 * R
    if expr == "smile":
        ctx.move_to(x - rx, y + 0.04 * R)
        ctx.curve_to(x - rx * 0.3, y - 0.28 * R, x + rx * 0.3, y - 0.28 * R, x + rx, y + 0.04 * R)
        ctx.set_line_width(max(2.2, 0.19 * R))
        _c(ctx, EYE)
        ctx.stroke()
        return
    ry = {"fear": 0.28, "angry": 0.15, "sad": 0.16, "determined": 0.14, "shout": 0.22}.get(expr, 0.20) * R
    _path(ctx, _ring(round(x, 2), round(y, 2), round(rx, 2), round(ry, 2), 14))
    _c(ctx, EYE)
    ctx.fill_preserve()
    _ink(ctx, max(1.0, 0.07 * R))
    _circle(ctx, x - rx * 0.3, y - ry * 0.35, max(1.2, 0.08 * R), (1, 1, 1), outline=False)
    if expr in ("angry", "sad", "determined"):
        k = {"angry": 0.55, "sad": -0.45, "determined": 0.25}[expr]
        _poly(ctx, [(x - rx * 1.1, y - ry * 1.15), (x + rx * 1.1, y - ry * 1.15),
                    (x + rx * 1.1, y - ry * (0.2 - k * 0.9)), (x - rx * 1.1, y - ry * (0.2 + k * 0.9))],
              SKIN, outline=False)
        _seg(ctx, (x - rx * 1.1, y - ry * (0.2 + k * 0.9)), (x + rx * 1.1, y - ry * (0.2 - k * 0.9)),
             max(1.2, 0.07 * R), HAIR, outline=False)


def _mouth(ctx, cx, cy, R, mouth, expr):
    rx, ry = VIS.get(mouth, VIS["X"])
    rx, ry = rx * R, ry * R
    if expr == "shout" and mouth != "X":
        ry = ry * 1.3 + 0.03 * R
    x, y = cx, cy
    if mouth == "X":
        bend = {"smile": -0.14, "sad": 0.16, "fear": 0.04}.get(expr, 0.0) * R
        ctx.move_to(x - rx, y)
        ctx.curve_to(x - rx * 0.3, y + bend, x + rx * 0.3, y + bend, x + rx, y)
        ctx.set_line_width(max(2.0, 0.18 * R))
        _c(ctx, LIP)
        ctx.stroke()
        return
    if mouth == "U":
        _path(ctx, _ring(round(x, 2), round(y, 2), round(rx * 1.2, 2), round(ry * 1.2, 2), 14))
        _c(ctx, LIP)
        ctx.fill_preserve()
        _ink(ctx, max(1.0, 0.07 * R))
        _path(ctx, _ring(round(x, 2), round(y, 2), round(rx * 0.55, 2), round(ry * 0.55, 2), 10))
        _c(ctx, INNER)
        ctx.fill()
        return
    if mouth == "F":
        _path(ctx, _ring(round(x, 2), round(y, 2), round(rx, 2), round(max(ry, 0.05 * R), 2), 14))
        _c(ctx, INNER)
        ctx.fill_preserve()
        _ink(ctx, max(1.0, 0.06 * R))
        _poly(ctx, [(x - rx * 0.8, y - ry * 0.5), (x + rx * 0.8, y - ry * 0.5),
                    (x + rx * 0.8, y - ry * 0.05), (x - rx * 0.8, y - ry * 0.05)], (0.97, 0.96, 0.92), outline=False)
        return
    _path(ctx, _ring(round(x, 2), round(y, 2), round(rx, 2), round(max(ry, 0.04 * R), 2), 14))
    _c(ctx, INNER)
    ctx.fill_preserve()
    _ink(ctx, max(1.0, 0.07 * R))


def _face(ctx, cx, cy, R, expr, mouth):
    """Mặt quay sang phải; toạ độ theo đơn vị R (R = bán kính đầu)."""
    P = lambda x, y: (cx + x * R, cy + y * R)
    _lp(ctx, [P(-0.6, -0.5), P(-1.3, -0.2), P(-1.5, 0.7), P(-1.0, 1.1), P(-0.5, 0.6)], HAIR, lw=max(1.0, 0.07 * R))
    _circle(ctx, cx - 0.45 * R, cy - 1.12 * R, 0.34 * R, HAIR, lw=max(1.0, 0.07 * R))
    _lp(ctx, _ring(round(cx, 2), round(cy, 2), round(R, 2), round(R * 1.04, 2), 20), SKIN, lw=max(1.2, 0.09 * R))
    _circle(ctx, *P(-0.22, 0.14), 0.15 * R, _sh(SKIN, 0.72), outline=False)
    cap = _ring(round(cx, 2), round(cy, 2), round(1.08 * R, 2), round(1.08 * R, 2), 16,
                round(math.radians(190), 3), round(math.radians(360), 3))
    edge = [P(0.95, -0.55), P(0.35, -0.42), P(-0.1, -0.7), P(-0.8, -0.55)]
    _lp(ctx, list(cap) + list(reversed(edge)) + [P(-1.08, -0.3)], HAIR, lw=max(1.0, 0.07 * R))
    slope = {"angry": 0.30, "sad": -0.22, "determined": 0.16, "shout": 0.04,
             "fear": -0.26, "smile": -0.02}.get(expr, 0.0)
    lift = 0.06 if expr in ("shout", "fear") else 0.0
    for ex, ey in ((0.42, -0.10), (0.10, -0.14)):
        _eye(ctx, cx + ex * R, cy + ey * R, R, expr)
        _brow(ctx, cx + ex * R, cy - 0.38 * R, R, slope, lift)
    _seg(ctx, P(0.36, 0.02), P(0.62, 0.16), max(1.2, 0.09 * R), _sh(SKIN, 0.66), outline=False)
    _mouth(ctx, cx + 0.40 * R, cy + 0.48 * R, R, mouth, expr)


# ---------------------------------------------------------------- rồng và thân
def _dragon(ctx, ph):
    n = 13
    pts = []
    for i in range(n):
        t = i / (n - 1)
        x = -125 + 245 * t
        y = -72 - 14 * math.sin(math.pi * t) + 5 * math.sin(TAU * (t - ph))
        r = 8 + 9 * math.sin(math.pi * min(1.0, t * 1.1 + 0.05))
        pts.append((x, y, r))
    # thân liền: đường viền một lần, rồi tô từng đốt (không bóng riêng)
    for x, y, r in pts:
        _circle(ctx, x, y, r + 2.5, OUTLINE, outline=False)
    for x, y, r in pts:
        _circle(ctx, x + 2, y + 2, r, _sh(DRAGON, 0.55), outline=False)
        _circle(ctx, x, y, r, DRAGON, outline=False)
        _circle(ctx, x - r * 0.3, y - r * 0.3, r * 0.5, _sh(DRAGON, 1.25), outline=False)
    for i in range(1, n - 3, 2):
        x, y, r = pts[i]
        _poly(ctx, [(x - 5, y - r + 2), (x + 5, y - r + 2), (x, y - r - 11)], GOLD, lw=1.2)
    hx, hy, hr = pts[-1]
    head = [(hx - 6, hy - 14), (hx + 30, hy - 10), (hx + 42, hy + 1), (hx + 16, hy + 12), (hx - 8, hy + 9)]
    _lp(ctx, head, DRAGON, lw=2.0)
    _circle(ctx, hx + 18, hy - 5, 3.2, (1.0, 0.95, 0.6), outline=False)
    _seg(ctx, (hx - 2, hy - 13), (hx - 14, hy - 26), 3.5, GOLD)


def _figure(ctx, b, anim, ph, expr, mouth):
    s = math.sin(TAU * ph)
    sh = (0.0, -128 + b)
    hd = (1.5, -148 + b)
    lean = 0.0
    if anim == "attack":
        aF, aB, lean = (100, 15), (-25, 40), 8 * math.sin(TAU * ph) + 6
    elif anim == "die":
        aF, aB = (150, 25), (-70, 60)
    elif anim in ("walk", "run"):
        aF, aB = (15 + 14 * s, 30), (-15 - 14 * s, 25)
    else:
        aF, aB = (12, 28 + 4 * s), (-14, 22)
    sh = (lean * 0.6, sh[1])
    hd = (hd[0] + lean * 0.8, hd[1])
    _arm(ctx, sh, aB[0], aB[1], _sh(ROBE, 0.72))
    tail = [(-12, -100 + b), (12, -100 + b), (14, -88), (20, -84 + 2 * s),
            (-4, -82 + 2 * s), (-22, -86), (-14, -96)]
    _lp(ctx, tail, ROBE, lw=1.8)
    body = [(-13, -127 + b), (13, -127 + b), (12, -100 + b), (16, -90 + b), (-16, -90 + b), (-12, -100 + b)]
    _lp(ctx, body, ROBE, lw=2.2)
    _seg(ctx, (-13, -106 + b), (13, -106 + b), 3.5, GOLD)
    hF = _arm(ctx, sh, aF[0], aF[1], ROBE)
    if anim == "attack":
        r = 9 + 6 * math.sin(TAU * ph)
        _glow(ctx, hF[0], hF[1], 4 * r, AURA, 0.9)
        _circle(ctx, hF[0], hF[1], r * 0.5, (1, 1, 1), outline=False)
    _face(ctx, hd[0], hd[1], 11, expr, mouth)


def _ground(ctx, b):
    k = 1.0 - min(1.0, abs(b) * 0.02)
    _path(ctx, _ring(round(10 * k, 2), 0, round(64 * k, 2), round(7 * k, 2), 16))
    _c(ctx, (0.04, 0.10, 0.18), 0.45)
    ctx.fill()
    for rr in (75, 100):
        _path(ctx, _ring(0, 2, rr, rr * 0.12, 18))
        _c(ctx, AURA, 0.22)
        ctx.set_line_width(1.6)
        ctx.stroke()


def _full(ctx, anim, ph, expr, mouth):
    s = math.sin(TAU * ph)
    b = 3.0 * s if anim in ("idle", "walk", "run") else 0.0
    if anim == "dead":
        _glow(ctx, 0, -80, 70, AURA, 0.25)
        return
    _ground(ctx, b)
    _glow(ctx, 0, -120 + b, 90, AURA, 0.45)
    if anim == "die":
        alpha = 0.86 * (1.0 - ph)
        b -= 30 * ph
        ctx.push_group()
        if ph < 0.8:
            _dragon(ctx, ph)
        _figure(ctx, b, anim, ph, expr, mouth)
        rng = random.Random(35)
        for _ in range(8):
            x = rng.uniform(-45, 45)
            y = -110 + rng.uniform(-30, 30) - 50 * ph
            _circle(ctx, x, y, rng.uniform(2, 4), AURA, outline=False)
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(alpha)
        return
    _dragon(ctx, ph)
    _figure(ctx, b, anim, ph, expr, mouth)


def _bust(ctx, expr, mouth, ph):
    bob = 1.2 * math.sin(TAU * ph)
    _glow(ctx, 0, -60, 110, AURA, 0.45)
    _lp(ctx, [(-70, 0), (-62, -26), (-30, -40), (30, -40), (62, -26), (70, 0)], ROBE, lw=2.4)
    _poly(ctx, [(-14, -44), (14, -44), (16, -30), (-16, -30)], _sh(SKIN, 0.80), lw=1.5)
    _seg(ctx, (-40, -26), (0, -14), 3.5, GOLD)
    _seg(ctx, (40, -26), (0, -14), 3.5, GOLD)
    _face(ctx, 0, -66 + bob, 27, expr, mouth)


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc tại điểm chạm đất (đầm), 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao ~60 đơn vị.
    kit không dùng. ctx.save/restore bảo toàn trạng thái ngoài."""
    ctx.save()
    try:
        if view == "bust":
            _bust(ctx, expr, mouth, ph % 1.0)
        else:
            _full(ctx, anim, ph % 1.0, expr, mouth)
    finally:
        ctx.restore()
