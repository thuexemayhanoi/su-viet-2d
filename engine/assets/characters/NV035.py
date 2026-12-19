# -*- coding: utf-8 -*-
"""NV035 - Chử Đồng Tử (hiển linh), thần đầm Dạ Trạch, cưỡi rồng.
Cutout 2D bằng cairo. kit bị bỏ qua. Gốc full: mặt nước dưới rồng, quay phải, 100 = 1,8 m.
Gốc bust: giữa ngực, đầu cao ~60 đơn vị."""
import math
import cairo

TAU = math.tau
META = {"id": "NV035", "ten": "Chử Đồng Tử (hiển linh)", "height": 1.0}
_HALO_CACHE = {}

def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))

def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))

def shade(c, f):
    return tuple(min(1.0, x * f) for x in c)

OUTLINE = (0.10, 0.07, 0.05)
GLOW = hex2rgb("#AED6F1")
ROBE = mix(GLOW, (1, 1, 1), 0.30)
ROBE_D = shade(ROBE, 0.70)
SKIN = (0.93, 0.96, 1.0)
SKIN_D = shade(SKIN, 0.78)
HAIR = (0.10, 0.13, 0.22)
GOLD = hex2rgb("#FFC107")
DRAG = (0.30, 0.60, 0.64)
DRAG_L = mix(DRAG, (1, 1, 1), 0.35)
DRAG_D = shade(DRAG, 0.62)
EYE = (0.06, 0.08, 0.12)
MOUTH_IN = (0.22, 0.07, 0.08)
TEETH = (0.98, 0.98, 0.95)
SHADOW = (0.05, 0.08, 0.12)

EXPR = {
    "neutral":    dict(eh=0.85, tilt=0.0, curve=0.0),
    "angry":      dict(eh=0.55, tilt=1.2, curve=-0.3),
    "determined": dict(eh=0.65, tilt=0.6, curve=0.0),
    "sad":        dict(eh=0.80, tilt=-1.0, curve=-0.9),
    "shout":      dict(eh=1.15, tilt=-0.5, curve=0.0),
    "smile":      dict(eh=0.35, tilt=0.0, curve=1.0),
    "fear":       dict(eh=1.20, tilt=-0.8, curve=-0.3),
}
VISEME = {"A": (2.6, 3.0), "E": (3.0, 1.6), "I": (3.4, 0.7),
          "O": (1.6, 2.2), "U": (1.2, 1.1), "F": (2.8, 0.9)}

DRAG_PATH = [(-130, -40, 4), (-100, -38, 8), (-60, -44, 13), (-20, -50, 17),
             (20, -54, 19), (60, -62, 18), (95, -76, 22), (125, -92, 20)]


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _pt(o, ang_deg, length):
    a = math.radians(ang_deg)
    return (o[0] + length * math.sin(a), o[1] + length * math.cos(a))


def _poly(ctx, pts, rgb, lw=1.8, outline=True):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _circ(ctx, x, y, r, rgb, lw=1.8, outline=True):
    ctx.arc(x, y, r, 0, TAU)
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _seg(ctx, p, q, w, rgb, outline=True):
    ctx.set_line_cap(1)
    if outline:
        ctx.set_line_width(w + 3)
        _c(ctx, OUTLINE)
        ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()
    ctx.set_line_width(w)
    _c(ctx, rgb)
    ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()


def _lit(ctx, x, y, r, lit, dark, lw=1.8):
    """Khối cầu: nguồn sáng trên-trái, phần tối ở phải-dưới."""
    ctx.save()
    ctx.arc(x, y, r, 0, TAU)
    ctx.clip()
    _c(ctx, dark)
    ctx.paint()
    ctx.arc(x - 0.28 * r, y - 0.28 * r, r * 0.9, 0, TAU)
    _c(ctx, lit)
    ctx.fill()
    ctx.restore()
    ctx.arc(x, y, r, 0, TAU)
    ctx.set_line_width(lw)
    _c(ctx, OUTLINE)
    ctx.stroke()


def _halo(ctx, x, y, r, a):
    key = round(a, 2)
    pat = _HALO_CACHE.get(key)
    if pat is None:
        pat = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
        pat.add_color_stop_rgba(0, GLOW[0], GLOW[1], GLOW[2], key)
        pat.add_color_stop_rgba(1, GLOW[0], GLOW[1], GLOW[2], 0.0)
        _HALO_CACHE[key] = pat
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(r, r)
    ctx.set_source(pat)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.fill()
    ctx.restore()


# ---------------------------------------------------------------- khuôn mặt
def _face(ctx, cx, cy, S, expr, mouth):
    E = EXPR.get(expr, EXPR["neutral"])
    _circ(ctx, cx - 0.8 * S, cy - 0.6 * S, 10.6 * S, HAIR, lw=1.6)
    _lit(ctx, cx, cy, 9.5 * S, SKIN, SKIN_D, lw=1.6)
    _poly(ctx, [(cx - 9.5 * S, cy - 2 * S), (cx - 6 * S, cy - 8 * S), (cx - 1 * S, cy - 9.5 * S),
                (cx + 3 * S, cy - 7 * S), (cx + 4 * S, cy - 4.5 * S), (cx + 1 * S, cy - 6 * S),
                (cx - 4 * S, cy - 5.5 * S), (cx - 8 * S, cy)], HAIR, lw=1.0)
    _seg(ctx, (cx - 4 * S, cy - 7.5 * S), (cx + 1.5 * S, cy - 8.2 * S), 0.6 * S,
         mix(HAIR, (1, 1, 1), 0.35), outline=False)
    for ex, ey, side in ((cx + 0.5 * S, cy - 1.0 * S, 1), (cx + 4.3 * S, cy - 1.0 * S, -1)):
        if expr == "smile":
            ctx.arc(ex, ey + 0.2 * S, 1.1 * S, math.pi * 1.1, math.pi * 1.9)
            ctx.set_line_width(max(1.3, 0.42 * S))
            _c(ctx, EYE)
            ctx.stroke()
        else:
            ctx.save()
            ctx.translate(ex, ey)
            ctx.scale(S, E["eh"] * S)
            ctx.arc(0, 0, 1, 0, TAU)
            ctx.restore()
            _c(ctx, EYE)
            ctx.fill()
            _circ(ctx, ex - 0.35 * S, ey - 0.35 * S, 0.35 * S, (1, 1, 1), outline=False)
        by = ey - 2.0 * S
        t = E["tilt"]
        inner = (ex + 1.2 * S * side, by + t * 1.0 * S)
        outer = (ex - 1.2 * S * side, by - t * 0.3 * S)
        ctx.set_line_cap(1)
        ctx.set_line_width(max(1.6, 0.45 * S))
        _c(ctx, HAIR)
        ctx.move_to(*outer); ctx.line_to(*inner); ctx.stroke()
    ctx.set_line_cap(1)
    ctx.set_line_width(max(0.9, 0.22 * S))
    _c(ctx, SKIN_D)
    ctx.move_to(cx + 3.7 * S, cy - 0.5 * S); ctx.line_to(cx + 3.1 * S, cy + 1.4 * S); ctx.stroke()
    if expr in ("smile", "shout"):
        _circ(ctx, cx + 2.3 * S, cy + 2.6 * S, 1.2 * S, (0.95, 0.70, 0.78), outline=False)
    mx, my = cx + 3.4 * S, cy + 4.3 * S
    if mouth in VISEME:
        w, h = VISEME[mouth]
        if mouth == "F":
            # răng trên chạm môi dưới, rõ ở cỡ nhỏ
            _poly(ctx, [(mx - 1.6 * S, my - 1.2 * S), (mx + 1.6 * S, my - 1.2 * S),
                        (mx + 1.6 * S, my - 0.1 * S), (mx - 1.6 * S, my - 0.1 * S)], TEETH, lw=1.0)
            ctx.save(); ctx.translate(mx, my + 0.6 * S); ctx.scale(w * S / 2, 0.8 * S)
            ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
            _c(ctx, shade(SKIN, 0.75)); ctx.fill_preserve()
            ctx.set_line_width(1.2); _c(ctx, OUTLINE); ctx.stroke()
        else:
            ctx.save(); ctx.translate(mx, my); ctx.scale(w * S / 2, h * S / 2)
            ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
            _c(ctx, MOUTH_IN); ctx.fill_preserve()
            ctx.set_line_width(1.2); _c(ctx, OUTLINE); ctx.stroke()
            if mouth in ("A", "O"):
                _circ(ctx, mx, my + 0.35 * h * S, 0.4 * w * S / 2, (0.85, 0.45, 0.5), outline=False)
            if mouth in ("E", "I"):
                _seg(ctx, (mx - w * S * 0.4, my - 0.1 * S), (mx + w * S * 0.4, my - 0.1 * S), 0.7,
                     TEETH, outline=False)
    elif expr in ("shout", "fear"):
        ow, oh = (1.3, 2.1) if expr == "shout" else (1.0, 1.3)
        ctx.save(); ctx.translate(mx, my); ctx.scale(ow * S / 2, oh * S / 2)
        ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _c(ctx, MOUTH_IN); ctx.fill_preserve()
        ctx.set_line_width(1.2); _c(ctx, OUTLINE); ctx.stroke()
    else:
        c = E["curve"]
        hw = 1.6 * S
        ctx.move_to(mx - hw, my - c * 0.4 * S)
        ctx.curve_to(mx - hw * 0.3, my + c * 1.3 * S, mx + hw * 0.3, my + c * 1.3 * S,
                     mx + hw, my - c * 0.4 * S)
        ctx.set_line_width(max(1.2, 0.42 * S)); ctx.set_line_cap(1)
        _c(ctx, (0.45, 0.14, 0.14)); ctx.stroke()


# ---------------------------------------------------------------- rồng
def _dragon(ctx, anim, ph, lunge):
    s = math.sin(TAU * ph)
    amp = {"idle": 2, "walk": 5, "run": 8, "attack": 4}.get(anim, 0.5)
    pts = []
    for i, (x, y, r) in enumerate(DRAG_PATH):
        wv = amp * math.sin(TAU * ph + i * 0.7) * (0.3 if i < 3 else 1.0)
        xx = x + (lunge if i >= len(DRAG_PATH) - 2 else 0)
        pts.append((xx, y + wv, r))
    # chân bơi: vẽ trước thân để thân che gốc chân
    for lx in (-30, 34):
        top = (lx, -40 + 3 * s)
        knee = (lx + 4, -26 + 2 * s)
        foot = (lx + 14 + 6 * s, -12)
        _seg(ctx, top, knee, 12, DRAG_D)
        _seg(ctx, knee, foot, 9, DRAG_D)
        _poly(ctx, [(foot[0] - 6, foot[1] - 4), (foot[0] + 12, foot[1] - 2),
                    (foot[0] + 10, foot[1] + 4), (foot[0] - 6, foot[1] + 4)], DRAG_D, lw=1.2)
    # thân liền khối: một polygon từ hai mép (lưng/bụng), viền một lần
    top_e, bot_e = [], []
    for i, (x, y, r) in enumerate(pts):
        nx, ny = 0.0, -1.0
        if i < len(pts) - 1:
            dx = pts[i + 1][0] - x; dy = pts[i + 1][1] - y
            L = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / L, dx / L
        top_e.append((x + nx * r, y + ny * r))
        bot_e.append((x - nx * r, y - ny * r))
    body = top_e + bot_e[::-1]
    # đảm bảo mặt lưng hướng lên (y âm): đảo nếu cần
    if top_e[0][1] > bot_e[0][1]:
        body = bot_e + top_e[::-1]
    # bóng đổ lệch phải trên mặt nước
    _poly(ctx, [(p[0] + 4, p[1] + 6) for p in body], SHADOW, outline=False)
    _poly(ctx, body, DRAG, lw=2.2)
    # dải sáng trên lưng (một polygon nhỏ, không viền)
    lit = [(x, y - r * 0.55) for x, y, r in pts]
    up = [(x, y - r * 0.92) for x, y, r in pts]
    _poly(ctx, lit + up[::-1], DRAG_L, outline=False)
    # bụng tối
    belly = [(x, y + r * 0.6) for x, y, r in pts]
    bl = [(x, y + r * 0.95) for x, y, r in pts]
    _poly(ctx, belly + bl[::-1], DRAG_D, outline=False)
    # vây lưng vàng
    for i in range(2, len(pts) - 2, 2):
        x, y, r = pts[i]
        k = 0.7 + 0.1 * i
        _poly(ctx, [(x - 4 * k, y - r + 2), (x + 1 * k, y - r - 7 * k), (x + 5 * k, y - r + 3)], GOLD, lw=1.2)
    # đầu rồng: hàm, sừng, mắt
    hx, hy = pts[-1][0] + 12, pts[-1][1] - 4
    _poly(ctx, [(hx - 16, hy - 10), (hx + 20, hy - 8), (hx + 30, hy + 2), (hx + 12, hy + 10), (hx - 16, hy + 8)], DRAG)
    _poly(ctx, [(hx + 4, hy + 4), (hx + 26, hy + 4), (hx + 14, hy + 9)], DRAG_D, lw=1.0)
    _poly(ctx, [(hx - 8, hy - 10), (hx - 18, hy - 26), (hx - 2, hy - 12)], GOLD, lw=1.2)
    _poly(ctx, [(hx + 2, hy - 8), (hx + 18, hy - 7), (hx + 14, hy - 2)], DRAG_L, lw=0.8)
    _circ(ctx, hx + 4, hy - 4, 3.6, EYE, outline=False)
    _circ(ctx, hx + 3, hy - 5, 1.2, (1, 1, 1), outline=False)
    wsw = 4 * s
    _seg(ctx, (hx + 20, hy + 1), (hx + 44, hy + 4 + wsw), 1.8, GOLD, outline=False)
    _seg(ctx, (hx + 16, hy + 6), (hx + 38, hy + 13 - wsw), 1.8, GOLD, outline=False)
    return pts


# ---------------------------------------------------------------- người cưỡi
def _rider(ctx, anim, ph, expr, mouth, bob):
    s = math.sin(TAU * ph)
    sh = (4, -100 + bob)
    hc = (4, -122 + bob)
    # tóc đổ về sau lưng (ngược hướng mặt)
    w1 = 3 * math.sin(TAU * ph)
    w2 = 4 * math.sin(TAU * ph + 1.0)
    _poly(ctx, [(hc[0] - 6, hc[1] - 3), (hc[0] - 15, hc[1] + 4), (hc[0] - 22 + w1, hc[1] + 24),
                (hc[0] - 16 + w2, hc[1] + 42), (hc[0] - 6, hc[1] + 30), (sh[0] - 6, sh[1] + 4)], HAIR, lw=1.4)
    # thân áo
    _poly(ctx, [(sh[0] - 11, sh[1] + 26), (sh[0] + 13, sh[1] + 26), (sh[0] + 14, sh[1] - 2),
                (sh[0] - 9, sh[1] - 2)], ROBE)
    _poly(ctx, [(sh[0] - 11, sh[1] + 26), (sh[0] + 13, sh[1] + 26), (sh[0] + 17, sh[1] + 36),
                (sh[0] - 14, sh[1] + 36)], ROBE_D)
    _seg(ctx, (sh[0] - 9, sh[1] + 15), (sh[0] + 12, sh[1] + 15), 3.2, GOLD, outline=False)
    # tay xa
    e2 = _pt((sh[0] - 4, sh[1] + 2), -25, 15)
    h2 = _pt(e2, -55, 14)
    _seg(ctx, (sh[0] - 4, sh[1] + 2), e2, 7, ROBE_D)
    _seg(ctx, e2, h2, 6, ROBE_D)
    # tay gần cầm quả cầu sáng
    if anim == "attack":
        k = min(1.0, ph / 0.6)
        ang_e, ang_h = 60 + 50 * k, 60 + 110 * k
    else:
        ang_e, ang_h = 40, 62 + 4 * s
    e1 = _pt((sh[0] + 6, sh[1] + 2), ang_e, 15)
    h1 = _pt(e1, ang_h, 14)
    _seg(ctx, (sh[0] + 6, sh[1] + 2), e1, 7, ROBE)
    _seg(ctx, e1, h1, 6, ROBE)
    _circ(ctx, h1[0], h1[1], 2.8, SKIN, lw=1.0)
    orb_r = 6 + 1.2 * s
    _halo(ctx, h1[0], h1[1] - 6, 24, 0.6)
    _lit(ctx, h1[0], h1[1] - 7, orb_r, GLOW, shade(GLOW, 0.6), lw=1.2)
    if anim == "attack" and ph > 0.5:
        ctx.arc(h1[0], h1[1] - 7, 10 + (ph - 0.5) * 120, 0, TAU)
        ctx.set_line_width(3)
        _c(ctx, GLOW, max(0.0, 1 - (ph - 0.5) * 2))
        ctx.stroke()
    _poly(ctx, [(sh[0] - 3, sh[1] + 1), (sh[0] + 5, sh[1] + 1), (sh[0] + 5, sh[1] - 9),
                (sh[0] - 3, sh[1] - 9)], SKIN_D, lw=1.0)
    _face(ctx, hc[0], hc[1], 1.5, expr, mouth)
    _poly(ctx, [(hc[0] - 7, hc[1] - 13), (hc[0] + 5, hc[1] - 13), (hc[0] - 1, hc[1] - 22)], GOLD, lw=1.0)


def _full(ctx, anim, ph, expr, mouth):
    s = math.sin(TAU * ph)
    bob = 1.5 * abs(s) if anim not in ("die", "dead") else 0.0
    lunge = 14 * math.sin(math.pi * min(1.0, ph / 0.6)) if anim == "attack" else 0.0
    # bóng đổ dưới chân: một ellipse, lệch phải
    ctx.save(); ctx.translate(8, 3); ctx.scale(110, 8)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, SHADOW, 0.35); ctx.fill()
    ctx.save(); ctx.translate(0, 4); ctx.scale(125 + 6 * s, 10)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_line_width(1.4); _c(ctx, GLOW, 0.4); ctx.stroke()
    _halo(ctx, 6, -100, 120, 0.45)
    _dragon(ctx, anim, ph, lunge)
    _rider(ctx, anim, ph, expr, mouth, bob)


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, ph, expr, mouth):
    br = 1.5 * math.sin(TAU * ph)
    _halo(ctx, 0, -40 + br, 125, 0.55)
    ctx.save(); ctx.translate(0, br)
    _poly(ctx, [(-22, -50), (-38, -20), (-36, 30), (-20, 40), (-8, -20)], HAIR, lw=2)
    _poly(ctx, [(-36, 42), (-32, 4), (-20, -14), (-6, -18), (6, -18), (20, -14), (32, 4), (36, 42)], ROBE, lw=2.2)
    _poly(ctx, [(-22, 42), (-18, 20), (-6, 6), (-10, 42)], ROBE_D, lw=1.4)
    _poly(ctx, [(10, 42), (6, 6), (18, 20), (22, 42)], ROBE_D, lw=1.4)
    _seg(ctx, (0, -30), (0, -14), 14, SKIN_D)
    _poly(ctx, [(-11, -17), (0, 6), (11, -17)], SKIN, lw=1.2)
    _seg(ctx, (-30, 16), (30, 16), 3, GOLD, outline=False)
    _face(ctx, 0, -44, 2.9, expr, mouth)
    _poly(ctx, [(-9, -73), (8, -73), (0, -90)], GOLD, lw=1.6)
    ctx.restore()


def draw(ctx, kit=None, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ NV035. kit không dùng (linh vật, không quân phục)."""
    ph = ph % 1.0
    ctx.save()
    ctx.set_line_join(1)
    try:
        if view == "bust":
            _bust(ctx, ph, expr, mouth)
        elif anim in ("die", "dead"):
            # push_group: chồng lớp đồng nhất rồi mới làm mờ, không lộ vệt đè
            t = min(1.0, ph * 1.3) if anim == "die" else 1.0
            ph_eff = ph if anim == "die" else 0.0
            alpha = max(0.15, 1.0 - (0.75 * t if anim == "dead" else 0.85 * t))
            ctx.save()
            ctx.translate(0, 55 * t)
            ctx.push_group()
            _full(ctx, "idle", ph_eff, expr, mouth)
            ctx.pop_group_to_source()
            ctx.paint_with_alpha(alpha)
            ctx.restore()
            if anim == "dead":
                ctx.save(); ctx.translate(0, 3); ctx.scale(70 + 10 * math.sin(TAU * ph), 6)
                ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
                ctx.set_line_width(1.2); _c(ctx, GLOW, 0.4); ctx.stroke()
        else:
            _full(ctx, anim, ph, expr, mouth)
    finally:
        ctx.restore()
