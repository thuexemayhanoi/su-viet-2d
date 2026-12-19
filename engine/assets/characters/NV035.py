# -*- coding: utf-8 -*-
"""NV035 - Chử Đồng Tử (hiển linh): bóng thần đầm Dạ Trạch, cưỡi rồng xanh ngọc.
Vẽ cutout bằng cairo. Full: gốc ở mặt nước, 100 đơn vị = 1,8 m. Bust: gốc giữa ngực, đầu ~60 px.
Nguồn sáng: phía trên-trái. Mảng sáng ở trên-trái, mảng tối ở dưới-phải, bóng đổ lệch về phải."""
import math
import cairo
from engine.rig import hex2rgb, shade, mix, OUTLINE

META = {"id": "NV035", "ten": "Chử Đồng Tử (hiển linh)", "height": 1.0}

TAU = math.tau
GLOW = hex2rgb("#AED6F1")
ROBE = mix(GLOW, (0.97, 0.98, 1.0), 0.35)
ROBE_SH = shade(ROBE, 0.76)
JADE = mix(hex2rgb("#7FC8C0"), GLOW, 0.3)
JADE_SH = shade(JADE, 0.7)
JADE_HI = mix(JADE, (1.0, 1.0, 1.0), 0.45)
SKIN = (0.95, 0.96, 0.98)
SKIN_SH = mix(SKIN, GLOW, 0.4)
HAIR = (0.13, 0.16, 0.22)
BEARD = (0.86, 0.89, 0.92)
LIP = (0.60, 0.30, 0.30)
LIP_HI = (0.78, 0.46, 0.46)
MOUTH_IN = (0.22, 0.06, 0.07)
TEETH = (0.97, 0.97, 0.93)
PUPIL = (0.06, 0.05, 0.08)
SHADOW = (0.18, 0.22, 0.26)
DEFAULT_TRIM = (1.0, 0.76, 0.30)

EXPR = {
    "neutral":    dict(brow=0.0, lift=0.0, eye=1.0, curve=0.0, lid=0.0),
    "angry":      dict(brow=0.9, lift=0.2, eye=0.75, curve=-0.7, lid=0.35),
    "determined": dict(brow=0.4, lift=0.1, eye=0.85, curve=-0.1, lid=0.15),
    "sad":        dict(brow=-0.7, lift=-0.4, eye=0.85, curve=-0.9, lid=0.2),
    "shout":      dict(brow=-0.1, lift=-0.9, eye=1.3, curve=0.0, lid=0.0),
    "smile":      dict(brow=-0.1, lift=-0.1, eye=0.6, curve=1.0, lid=0.25),
    "fear":       dict(brow=-0.9, lift=-1.0, eye=1.35, curve=-0.5, lid=0.0),
}
# nguyên âm tiếng Việt: (rộng, cao, kiểu)
MOUTH_V = {
    "A": (3.6, 4.6, "open"), "E": (4.6, 2.6, "open"), "I": (5.2, 1.3, "wide"),
    "O": (2.6, 3.0, "round"), "U": (1.4, 1.8, "pout"), "F": (3.8, 1.6, "teeth"),
}


# ------------------------------------------------------------ tiện ích (toạ độ đơn vị, nhân k)
def _col(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _poly(ctx, k, pts, col, a=1.0, edge=True, lw=1.8):
    ctx.move_to(pts[0][0] * k, pts[0][1] * k)
    for x, y in pts[1:]:
        ctx.line_to(x * k, y * k)
    ctx.close_path()
    _col(ctx, col, a)
    if edge:
        ctx.fill_preserve(); ctx.set_line_width(lw); _col(ctx, OUTLINE, a); ctx.stroke()
    else:
        ctx.fill()


def _disc(ctx, k, x, y, r, col, a=1.0, edge=True, lw=1.8):
    ctx.arc(x * k, y * k, r * k, 0, TAU)
    _col(ctx, col, a)
    if edge:
        ctx.fill_preserve(); ctx.set_line_width(lw); _col(ctx, OUTLINE, a); ctx.stroke()
    else:
        ctx.fill()


def _ell(ctx, k, x, y, rx, ry, col, a=1.0):
    ctx.save(); ctx.translate(x * k, y * k); ctx.scale(max(rx * k, 0.01), max(ry * k, 0.01))
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _col(ctx, col, a); ctx.fill()


def _line(ctx, k, pts, w, col, a=1.0, outline=False):
    def path():
        ctx.move_to(pts[0][0] * k, pts[0][1] * k)
        for x, y in pts[1:]:
            ctx.line_to(x * k, y * k)
    ctx.set_line_cap(1); ctx.set_line_join(1)
    if outline:
        path(); ctx.set_line_width(w + 2.2); _col(ctx, OUTLINE, a); ctx.stroke()
    path(); ctx.set_line_width(w); _col(ctx, col, a); ctx.stroke()


def _halo(ctx, cx, cy, rx, ry, a):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(1.0, ry / rx)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, rx)
    g.add_color_stop_rgba(0.0, GLOW[0], GLOW[1], GLOW[2], a)
    g.add_color_stop_rgba(0.5, GLOW[0], GLOW[1], GLOW[2], a * 0.45)
    g.add_color_stop_rgba(1.0, GLOW[0], GLOW[1], GLOW[2], 0.0)
    ctx.set_source(g); ctx.arc(0, 0, rx, 0, TAU); ctx.fill()
    ctx.restore()


def _cast(ctx, k, x, y, rx, ry, a=0.32):
    """bóng đổ mềm xuống nền (nguồn sáng trên-trái -> bóng lệch phải)."""
    _ell(ctx, k, x, y, rx, ry, SHADOW, a)


# ------------------------------------------------------------ đầu, mặt
def _head(ctx, k, cx, cy, expr, mouth):
    e = EXPR.get(expr, EXPR["neutral"])
    R = 9.5
    _disc(ctx, k, cx - 5.0, cy - 9.0, 4.6, HAIR, lw=1.5)          # búi tóc
    _disc(ctx, k, cx - 0.8, cy - 2.6, R * 0.98, HAIR, lw=1.6)     # tóc trên đỉnh
    ctx.save()
    ctx.arc(cx * k, (cy + 0.6) * k, R * 0.9 * k, 0, TAU); ctx.clip()
    _disc(ctx, k, cx, cy + 0.6, R * 0.9, SKIN_SH, edge=False)
    _disc(ctx, k, cx - 1.6, cy - 0.8, R * 0.78, SKIN, edge=False)  # sáng trên-trái
    ctx.restore()
    ctx.arc(cx * k, (cy + 0.6) * k, R * 0.9 * k, 0, TAU)
    ctx.set_line_width(1.6); _col(ctx, OUTLINE); ctx.stroke()
    # râu bạc dưới cằm
    _poly(ctx, k, [(cx - 4.2, cy + 3.5), (cx + 3.4, cy + 3.2), (cx + 2.2, cy + 11.5), (cx - 1.0, cy + 13.0)], BEARD, lw=1.2)
    # mắt: mí trên (lid) cắt bớt lòng trắng để đọc được giận/buồn/sợ
    for ex in (cx - 2.8, cx + 3.2):
        _ell(ctx, k, ex, cy - 1.6, 1.9, 1.5 * e["eye"], OUTLINE)
        _ell(ctx, k, ex + 0.5, cy - 2.1, 0.5, 0.5, (1, 1, 1))
        if e["lid"] > 0:
            _poly(ctx, k, [(ex - 2.0, cy - 2.6), (ex + 2.0, cy - 2.6), (ex + 2.0, cy - 2.6 + 2.4 * e["lid"] * 2),
                           (ex - 2.0, cy - 2.6 + 2.4 * e["lid"] * 2)], SKIN, edge=False)
            _line(ctx, k, [(ex - 2.0, cy - 2.6 + 2.4 * e["lid"] * 2), (ex + 2.0, cy - 2.6 + 2.4 * e["lid"] * 2)], 0.7, OUTLINE)
    s = e["brow"] * 1.4
    by = e["lift"] * 1.2
    _line(ctx, k, [(cx - 5.4, cy - 4.4 - by), (cx - 1.0, cy - 4.4 - by + s)], 1.1, OUTLINE)
    _line(ctx, k, [(cx + 1.2, cy - 4.4 - by + s), (cx + 5.6, cy - 4.4 - by)], 1.1, OUTLINE)
    # mũi: sống mũi sáng, cánh mũi tối
    _line(ctx, k, [(cx + 0.8, cy - 0.6), (cx + 2.0, cy + 1.8), (cx + 0.4, cy + 2.2)], 0.9, shade(SKIN, 0.6))
    _mouth(ctx, k, cx + 1.0, cy + 5.6, mouth, e["curve"])


def _mouth(ctx, k, mx, my, mouth, curve):
    if mouth in MOUTH_V:
        w, h, kind = MOUTH_V[mouth]
        if kind == "open":
            _ell(ctx, k, mx, my, w / 2, h / 2, MOUTH_IN)
            if mouth == "A":
                _ell(ctx, k, mx, my + h * 0.22, w * 0.3, h * 0.2, (0.78, 0.35, 0.36))
            ctx.arc(mx * k, my * k, w / 2 * k, 0, TAU); ctx.set_line_width(1.1); _col(ctx, OUTLINE); ctx.stroke()
            if mouth == "E":
                _ell(ctx, k, mx, my - h * 0.45, w * 0.36, 0.5, TEETH)
        elif kind == "wide":
            _line(ctx, k, [(mx - w / 2, my - 0.2), (mx + w / 2, my - 0.2)], 2.6, MOUTH_IN, outline=True)
            _line(ctx, k, [(mx - w * 0.35, my - 0.6), (mx + w * 0.35, my - 0.6)], 0.8, TEETH)
        elif kind == "round":
            _disc(ctx, k, mx, my, w / 2, MOUTH_IN, lw=1.1)
            _ell(ctx, k, mx, my + w * 0.25, w * 0.3, w * 0.12, LIP_HI)
        elif kind == "pout":
            _disc(ctx, k, mx, my, 1.9, LIP, lw=1.1)
            _disc(ctx, k, mx, my, 0.9, MOUTH_IN, edge=False)
            _ell(ctx, k, mx - 0.5, my - 0.8, 0.8, 0.35, LIP_HI)
        elif kind == "teeth":
            _poly(ctx, k, [(mx - 1.8, my - 1.2), (mx + 1.8, my - 1.2), (mx + 1.8, my + 0.2), (mx - 1.8, my + 0.2)], TEETH, lw=0.8)
            _ell(ctx, k, mx, my + 0.6, 1.9, 1.0, LIP)
        return
    # khẩu hình X (m, b, p, ngậm): hai môi khép, đường khép cong theo biểu cảm
    if mouth == "X":
        _ell(ctx, k, mx, my + 0.4, 1.9, 0.9, LIP)
        _ell(ctx, k, mx - 0.6, my - 0.1, 0.9, 0.3, LIP_HI)
    pts = []
    for i in range(7):
        t = -1 + i / 3.0
        pts.append((mx + 2.8 * t, my - curve * 0.9 * t * t))
    _line(ctx, k, pts, 1.2, OUTLINE)


# ------------------------------------------------------------ rồng xanh ngọc
def _spine(x, ph, anim):
    amp = {"run": 10.0, "attack": 9.0, "walk": 6.0}.get(anim, 3.0)
    return -40 + amp * math.sin(TAU * (ph + x / 160.0))


def _body_r(x):
    t = min(1.0, max(0.0, (x + 120) / 150.0))
    return 4 + 11 * t * (1 - max(0.0, (x - 60) / 60.0) * 0.4)


def _dragon(ctx, k, anim, ph, dead):
    sink = 8 if dead else 0
    s = math.sin(TAU * ph)
    # bóng đổ dưới thân và chân
    _cast(ctx, k, 14, 4 + sink, 128, 9, 0.30)
    # chân (xa trước)
    for lx, off in ((-40, 0.5), (46, 0.0)):
        ly = _spine(lx, ph, anim) + 6
        lift = (6 * math.sin(TAU * (ph + off))) if anim in ("walk", "run") else 0
        _line(ctx, k, [(lx, ly), (lx + 3, ly + 14 + lift + sink)], 7, JADE_SH, outline=True)
    # thân: một vòng viền tối, một vòng thân, mảng sáng trên lưng (nguồn sáng trên-trái)
    xs = list(range(-118, 81, 8))
    for x in xs:
        y = _spine(x, ph, anim) + sink
        _disc(ctx, k, x, y, _body_r(x) + 1.2, OUTLINE, edge=False)
    for x in xs:
        y = _spine(x, ph, anim) + sink
        r = _body_r(x)
        _disc(ctx, k, x, y, r, JADE_SH, edge=False)
        _disc(ctx, k, x - r * 0.18, y - r * 0.3, r * 0.68, JADE, edge=False)
        _disc(ctx, k, x - r * 0.35, y - r * 0.5, r * 0.26, JADE_HI, edge=False)
    # vảy: đường cong ngắn trên lưng
    for i, x in enumerate(xs):
        if i % 2:
            continue
        y = _spine(x, ph, anim) + sink
        ctx.arc(x * k, (y - _body_r(x) * 0.2) * k, 3.0 * k, math.pi * 0.15, math.pi * 0.85)
        ctx.set_line_width(0.9); _col(ctx, JADE_SH); ctx.stroke()
    # đuôi cuộn
    tip_y = _spine(-118, ph, anim) + sink
    _line(ctx, k, [(-118, tip_y), (-135, tip_y - 10 + 4 * s), (-128, tip_y - 22)], 5, JADE, outline=True)
    # đầu rồng: to hơn, có hàm dưới, sừng và vây
    nod = (8 * math.sin(TAU * ph)) if anim == "attack" else 0.0
    hx, hy = 116 + nod, _spine(112, ph, anim) - 6 + sink
    _poly(ctx, k, [(hx - 14, hy - 10), (hx + 8, hy - 12), (hx + 26, hy - 2), (hx + 22, hy + 6), (hx - 12, hy + 8)], JADE)
    _poly(ctx, k, [(hx + 4, hy + 6), (hx + 24, hy + 6), (hx + 20, hy + 12), (hx - 8, hy + 11)], JADE_SH, lw=1.2)  # hàm dưới
    _poly(ctx, k, [(hx - 10, hy - 8), (hx - 26, hy - 28), (hx - 2, hy - 11)], DEFAULT_TRIM, lw=1.4)      # sừng
    _poly(ctx, k, [(hx + 2, hy - 10), (hx - 6, hy - 22), (hx + 8, hy - 11)], DEFAULT_TRIM, lw=1.2)     # sừng phụ
    _disc(ctx, k, hx - 2, hy - 3, 2.6, (1.0, 0.95, 0.5), lw=0.9)
    _disc(ctx, k, hx - 2, hy - 3, 1.2, PUPIL, edge=False)
    _line(ctx, k, [(hx + 2, hy - 9), (hx + 14, hy - 19), (hx + 26, hy - 7)], 1.3, OUTLINE)   # lông mày rồng
    _line(ctx, k, [(hx + 14, hy + 1), (hx + 26, hy + 2)], 1.0, OUTLINE)                       # khe miệng
    for a in (-0.3, 0.2):
        _line(ctx, k, [(hx + 20, hy), (hx + 36, hy + 6 + a * 10), (hx + 44, hy + 2 + a * 14)], 0.9, shade(JADE, 0.55))
    return hx, hy


# ------------------------------------------------------------ người thần
def _rider(ctx, k, anim, ph, expr, mouth, dead):
    s = math.sin(TAU * ph)
    lean = {"run": 5, "walk": 3, "attack": 4}.get(anim, 0)
    sy = _spine(0, ph, anim) - 14
    bob = 1.5 * abs(s) if anim in ("walk", "run") else 0.8 * s
    sy += bob
    rot, alpha = 0.0, 1.0
    if anim == "die":
        rot = -85 * min(1.0, ph * 1.3); alpha = 1 - 0.4 * ph
    elif anim == "dead" or dead:
        rot = -85; alpha = 0.4
    ctx.save()
    # ngồi trên lưng rồng: phóng to nhẹ quanh điểm yên
    ctx.translate(0, -40 * k); ctx.scale(1.12, 1.12); ctx.translate(0, 40 * k)
    if rot:
        hx0, hy0 = 0, sy - 8
        ctx.translate(hx0 * k, hy0 * k); ctx.rotate(math.radians(rot)); ctx.translate(-hx0 * k, -hy0 * k)
    lx = lean
    cape = [(-9, sy - 46), (-16 - 3 * s, sy - 10), (-18, sy + 2), (-6, sy - 8)]
    _poly(ctx, k, cape, ROBE_SH, a=alpha, lw=1.4)
    _poly(ctx, k, [(-17, sy - 8), (17, sy - 8), (24, sy + 5), (-24, sy + 5)], ROBE, a=alpha, lw=1.5)
    _poly(ctx, k, [(-17, sy + 1), (17, sy + 1), (19, sy + 5), (-19, sy + 5)], ROBE_SH, a=alpha, edge=False)
    torso = [(-11, sy - 12), (11, sy - 12), (9 + lx, sy - 50), (-9 + lx, sy - 50)]
    _poly(ctx, k, torso, ROBE, a=alpha, lw=1.6)
    # mảng sáng trái, mảng tối phải (nguồn sáng trên-trái)
    _poly(ctx, k, [(-9 + lx, sy - 50), (-2 + lx, sy - 50), (-4, sy - 12), (-11, sy - 12)], mix(ROBE, (1, 1, 1), 0.35), a=alpha, edge=False)
    _poly(ctx, k, [(4, sy - 12), (11, sy - 12), (9 + lx, sy - 50), (2 + lx, sy - 50)], ROBE_SH, a=alpha, edge=False)
    _line(ctx, k, [(-10, sy - 24), (10, sy - 24)], 2.6, DEFAULT_TRIM, a=alpha)
    # cánh tay
    sh = (lx - 9, sy - 46)
    if anim == "attack":
        hand = (34, sy - 46 + 4 * s)
        flash = 0.5 + 0.5 * math.sin(TAU * ph * 2)
    elif anim in ("walk", "run"):
        hand = (6 + 8 * s, sy - 22)
        flash = 0
    else:
        hand = (6, sy - 22 + bob)
        flash = 0
    elbow = ((sh[0] + hand[0]) / 2, (sh[1] + hand[1]) / 2 + 4)
    _line(ctx, k, [sh, elbow, hand], 6.0, ROBE, a=alpha, outline=True)
    _disc(ctx, k, hand[0], hand[1], 2.6, SKIN, a=alpha, lw=1.1)
    if anim == "attack":
        _halo(ctx, hand[0] * k, hand[1] * k, 22 * k, 22 * k, 0.5 * flash)
        _disc(ctx, k, hand[0] + 4, hand[1], 4 + 2 * flash, GLOW, a=alpha, edge=False)
    hc = (lx + 1, sy - 62)
    ring_a = 0.35 + 0.1 * s
    ctx.save(); ctx.translate(hc[0] * k, hc[1] * k); ctx.scale(15 * k, 17 * k)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_line_width(2.0); _col(ctx, GLOW, ring_a * alpha); ctx.stroke()
    _head(ctx, k, hc[0], hc[1], expr, mouth)
    ctx.restore()


# ------------------------------------------------------------ bust
def _bust(ctx, expr, mouth, ph):
    k = 3.1
    s = math.sin(TAU * ph)
    _halo(ctx, 0, -14 * k, 70, 80, 0.4)
    _poly(ctx, k, [(-26, 12), (26, 12), (34, 36), (-34, 36)], ROBE, lw=2.0)
    _poly(ctx, k, [(8, 12), (26, 12), (34, 36), (14, 36)], ROBE_SH, edge=False)
    _poly(ctx, k, [(-12, 12), (0, 22), (12, 12)], DEFAULT_TRIM, lw=1.2)
    _poly(ctx, k, [(-3.5, 2), (3.5, 2), (4, 13), (-4, 13)], SKIN_SH, lw=1.0)
    _disc(ctx, k, -24, 22 + s, 5, ROBE, lw=1.4)
    _disc(ctx, k, 24, 22 - s, 5, ROBE_SH, lw=1.4)
    _line(ctx, k, [(-14, 26), (14, 26)], 1.6, DEFAULT_TRIM)
    _head(ctx, k, 0, -13.5, expr, mouth)


# ------------------------------------------------------------ API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Chử Đồng Tử. kit chỉ dùng mau_vien cho dải viền (mặc định vàng nhạt)."""
    global DEFAULT_TRIM
    trim = kit.get("mau_vien") if isinstance(kit, dict) else None
    saved = DEFAULT_TRIM
    if trim:
        try:
            DEFAULT_TRIM = hex2rgb(trim)
        except Exception:
            DEFAULT_TRIM = saved
    try:
        ctx.save()
        ph = ph % 1.0
        if view == "bust":
            _bust(ctx, expr, mouth, ph)
        else:
            dead = anim == "dead"
            _halo(ctx, 0, 2, 150, 18, 0.35)
            ctx.set_line_width(1.0)
            hx, hy = _dragon(ctx, 1.0, anim, ph, dead)
            _rider(ctx, 1.0, anim, ph, expr, mouth, dead)
            if anim == "attack":
                _halo(ctx, hx + 20, hy - 4, 30, 24, 0.25)
        ctx.restore()
    finally:
        DEFAULT_TRIM = saved
