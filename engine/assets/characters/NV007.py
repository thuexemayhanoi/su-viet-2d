# -*- coding: utf-8 -*-
"""NV007 - Lạc tướng Cổ Loa (Âu Lạc, khoảng 208-179 TCN).
Chỉ huy giữ thành: mũ lông chim, giáp da đinh đồng, áo choàng #8B5A2B, giáo đồng.
Vẽ bằng cairo, dùng tiện ích từ engine.rig. Không đọc file, không mạng, không random toàn cục.
Ánh sáng: nguồn chính phía trên-trái; vệt sáng trái-trên, mặt phải đổ bóng, rim sáng cạnh phải; bóng đổ dưới chân."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV007", "ten": "Lạc tướng Cổ Loa", "height": 1.0}

TAU = math.tau
ROBE = hex2rgb("#8B5A2B")
HAIR = (0.10, 0.08, 0.06)
HAIR_HI = (0.26, 0.22, 0.18)
BEARD = (0.22, 0.20, 0.18)
BRONZE = (0.70, 0.52, 0.26)
WOOD = (0.42, 0.28, 0.15)
FEATHER = (0.93, 0.88, 0.72)
FEATHER_DK = (0.72, 0.60, 0.40)
WHITE = (0.96, 0.95, 0.92)
TEETH = (0.95, 0.93, 0.86)
DARK = (0.12, 0.08, 0.05)
HILITE = (1.0, 0.97, 0.88)
LIP = (0.52, 0.22, 0.20)
MOUTH_IN = (0.28, 0.06, 0.05)
BLUSH = (0.85, 0.40, 0.32)

# (nghiêng lông mày, độ cao lông mày, độ mở mắt, độ cong miệng, nếp trán)
EXPR = {
    "neutral":    (0, 0.00, 1.00, 0.0, 0.0),
    "angry":      (34, -0.02, 0.62, -0.6, 1.0),
    "determined": (18, 0.00, 0.70, -0.2, 0.6),
    "sad":        (-26, 0.03, 0.90, -0.7, 0.4),
    "shout":      (-18, -0.05, 1.25, -0.2, 0.8),
    "smile":      (-2, 0.00, 0.35, 0.9, 0.0),
    "fear":       (-32, -0.07, 1.40, -0.1, 0.5),
}

# khẩu hình: (bán trục ngang, bán trục dọc) theo đơn vị bán kính đầu
VIS = {"A": (0.26, 0.28), "E": (0.28, 0.15), "I": (0.34, 0.07),
       "O": (0.16, 0.20), "U": (0.12, 0.10)}
MOUTH_C = (0.30, 0.50)
MOUTH_SCALE = 1.45   # phóng to khẩu hình để đọc ở cỡ nhỏ


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ellipse(ctx, x, y, rx, ry, rgb, outline=False, lw=1.5, alpha=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, alpha)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _feather(ctx, b, ang, L, w, rgb=FEATHER):
    """lông chim dài, thon, hơi cong; sọc sẫm giữa để đọc là lông vũ."""
    d = (math.cos(ang), math.sin(ang))
    n = (-d[1], d[0])
    tip = (b[0] + L * d[0], b[1] + L * d[1])
    mid = (b[0] + L * 0.45 * d[0] + n[0] * w * 1.1, b[1] + L * 0.45 * d[1] + n[1] * w * 1.1)
    _poly(ctx, [(b[0] + n[0] * w * 0.6, b[1] + n[1] * w * 0.6), mid, tip,
                (b[0] - n[0] * w * 0.6, b[1] - n[1] * w * 0.6)], rgb, lw=1.2)
    _seg(ctx, mix(b, tip, 0.25), mix(b, tip, 0.75), 0.9, FEATHER_DK, outline=False)


def _palette(kit):
    cloth = hex2rgb(kit.get("mau_ao", "#8D6E63"))
    return {
        "skin": hex2rgb(kit.get("mau_da", "#C68E5A")),
        "cloth": cloth,
        "leather": hex2rgb(kit.get("mau_giap", "#A1887F")),
        "trim": hex2rgb(kit.get("mau_vien", "#FFB300")),
        "pants": shade(cloth, 0.6),
    }


def _ground(ctx, ph):
    s = math.sin(TAU * ph)
    _ellipse(ctx, 8, 0, 48 + 2 * s, 6.0, (0.05, 0.03, 0.02), alpha=0.45)
    _ellipse(ctx, 2, 0, 28, 3.5, (0.03, 0.02, 0.01), alpha=0.35)


# ---------------------------------------------------------------- mặt
def _mouth(ctx, hx, hy, r, skin, vis, curve):
    P = lambda x, y: (hx + x * r, hy + y * r)
    lw = max(1.6, 0.08 * r)
    lipc = mix(skin, LIP, 0.5)
    c = P(*MOUTH_C)
    if vis == "X":                       # ngậm môi: m, b, p
        a = P(MOUTH_C[0] - 0.26, MOUTH_C[1] - 0.04 * curve)
        b = P(MOUTH_C[0] + 0.26, MOUTH_C[1] - 0.04 * curve)
        ctx.move_to(*a)
        ctx.curve_to(*P(MOUTH_C[0] - 0.1, MOUTH_C[1] + 0.09 * curve),
                     *P(MOUTH_C[0] + 0.1, MOUTH_C[1] + 0.09 * curve), *b)
        ctx.set_line_width(lw * 2.4)
        _c(ctx, DARK)
        ctx.stroke()
        return
    if vis == "F":                       # ph, v: răng trên cắn môi dưới
        _poly(ctx, [P(MOUTH_C[0] - 0.22, MOUTH_C[1] - 0.18), P(MOUTH_C[0] + 0.22, MOUTH_C[1] - 0.18),
                    P(MOUTH_C[0] + 0.22, MOUTH_C[1] - 0.03), P(MOUTH_C[0] - 0.22, MOUTH_C[1] - 0.03)],
              TEETH, outline=False)
        _ellipse(ctx, c[0], c[1] + 0.04 * r, 0.26 * r, 0.12 * r, lipc, outline=True, lw=lw)
        _seg(ctx, P(MOUTH_C[0] - 0.24, MOUTH_C[1] - 0.03), P(MOUTH_C[0] + 0.24, MOUTH_C[1] - 0.03), lw, DARK, outline=False)
        return
    rx, ry = VIS[vis]
    rx, ry = rx * MOUTH_SCALE, ry * MOUTH_SCALE
    if vis in ("O", "U"):                # môi chu ra thành vành
        _ellipse(ctx, c[0], c[1], rx * r + 0.07 * r, ry * r + 0.07 * r, lipc, outline=True, lw=lw)
    _ellipse(ctx, c[0], c[1], rx * r, ry * r, MOUTH_IN, outline=True, lw=lw * 0.8)
    if vis in ("A", "E", "I"):           # răng trên
        _poly(ctx, [(c[0] - rx * r * 0.8, c[1] - ry * r * 0.9), (c[0] + rx * r * 0.8, c[1] - ry * r * 0.9),
                    (c[0] + rx * r * 0.8, c[1] - ry * r * 0.35), (c[0] - rx * r * 0.8, c[1] - ry * r * 0.35)],
              TEETH, outline=False)
    if vis == "A":                       # lưỡi
        _ellipse(ctx, c[0], c[1] + ry * r * 0.45, rx * r * 0.6, ry * r * 0.38, (0.78, 0.38, 0.36))


def _eyes_brows(ctx, hx, hy, r, expr):
    tilt, by, eyeo, curve, wrinkle = EXPR[expr]
    k = math.sin(math.radians(tilt)) * 0.3
    lw = max(2.2, 0.14 * r)
    for ex, sgn in ((-0.24, 1), (0.30, -1)):
        l = (hx + (ex - 0.2) * r, hy + (-0.38 + by - sgn * k) * r)
        rr = (hx + (ex + 0.2) * r, hy + (-0.38 + by + sgn * k) * r)
        _seg(ctx, l, rr, lw, HAIR, outline=False)
        ex_p, ey = hx + ex * r, hy - 0.1 * r
        if expr == "smile":
            ctx.arc(ex_p, ey + 0.05 * r, 0.14 * r, math.pi * 1.15, math.pi * 1.85)
            ctx.set_line_width(lw * 0.7)
            _c(ctx, DARK)
            ctx.stroke()
        else:
            if eyeo > 1.2:
                _ellipse(ctx, ex_p, ey, 0.18 * r, 0.14 * r * eyeo, WHITE, outline=True, lw=1.0)
            _ellipse(ctx, ex_p, ey, 0.11 * r, 0.11 * r * min(eyeo, 1.1), DARK)
            _circle(ctx, ex_p + 0.04 * r, ey - 0.04 * r, 0.03 * r, HILITE, outline=False)
            if expr in ("angry", "determined"):   # mí trên sụp
                _seg(ctx, (ex_p - 0.16 * r, ey - 0.12 * r), (ex_p + 0.16 * r, ey - 0.06 * r),
                     lw * 0.8, DARK, outline=False)
    # nếp trán: 2 vạch ngắn khi giận/lo
    if wrinkle > 0.3:
        for i in range(2):
            y = hy + (-0.66 + 0.09 * i) * r
            _seg(ctx, (hx - 0.25 * r, y), (hx + 0.25 * r, y + 0.02 * r * wrinkle), max(1.0, 0.05 * r),
                 shade(HAIR, 1.6), outline=False)


def _head(ctx, hx, hy, r, pal, expr, vis, ph=0.0):
    skin = pal["skin"]
    P = lambda x, y: (hx + x * r, hy + y * r)
    # tóc búi phía sau kèm vệt sáng trái-trên
    _poly(ctx, [P(-0.95, 0.05), P(-0.7, -0.95), P(0.2, -1.1), P(0.9, -0.7), P(0.7, -0.2), P(-0.2, -0.45)],
          HAIR, outline=False)
    _ellipse(ctx, *P(-0.45, -0.75), 0.25 * r, 0.1 * r, HAIR_HI, alpha=0.7)
    for i, th in enumerate((1.36, 1.46, 1.56)):
        th *= math.pi
        b = (hx + r * 0.95 * math.cos(th), hy + r * 0.95 * math.sin(th))
        sway = 0.04 * math.sin(TAU * ph + i)
        _feather(ctx, b, th - 0.45 + 0.12 * i + sway, (1.35 + 0.15 * i) * r, 0.10 * r)
    _circle(ctx, hx, hy, r, skin)
    _ellipse(ctx, *P(-0.22, 0.12), 0.2 * r, 0.26 * r, shade(skin, 0.82), outline=True, lw=1.0)
    _poly(ctx, [P(0.55, 0.0), P(0.98, -0.1), P(0.9, 0.6), P(0.5, 0.5)], shade(skin, 0.86), outline=False)
    _ellipse(ctx, *P(-0.35, -0.45), 0.22 * r, 0.12 * r, HILITE, alpha=0.35)
    _ellipse(ctx, *P(0.36, 0.05), 0.16 * r, 0.14 * r, BLUSH, alpha=0.18)
    # dải buộc tóc bằng da
    ctx.arc(hx, hy, r * 0.98, math.pi * 1.18, math.pi * 1.86)
    ctx.set_line_width(0.24 * r + 2.5)
    _c(ctx, OUTLINE)
    ctx.stroke_preserve()
    ctx.set_line_width(0.24 * r)
    _c(ctx, pal["leather"])
    ctx.stroke()
    _eyes_brows(ctx, hx, hy, r, expr)
    _seg(ctx, P(0.42, -0.12), P(0.55, 0.18), max(1.0, 0.05 * r), shade(skin, 0.7), outline=False)
    # râu cằm bạc gợn, tách khỏi khóe miệng
    _poly(ctx, [P(-0.12, 0.74), P(0.30, 0.94), P(0.62, 0.80), P(0.46, 0.62), P(0.10, 0.64)],
          BEARD, outline=False)
    _seg(ctx, P(0.05, 0.80), P(0.40, 0.82), max(1.0, 0.04 * r), HAIR_HI, outline=False)
    _mouth(ctx, hx, hy, r, skin, vis, EXPR[expr][3])


# ---------------------------------------------------------------- vũ khí
def _spear(ctx, hand, ang, pal):
    fa = math.radians(ang - 8)
    f = (math.sin(fa), math.cos(fa))
    n = (-f[1], f[0])
    back = (hand[0] - f[0] * 40, hand[1] - f[1] * 40)
    tip = (hand[0] + f[0] * 85, hand[1] + f[1] * 85)
    _seg(ctx, back, tip, 3, WOOD)
    _poly(ctx, [(tip[0] + f[0] * 16, tip[1] + f[1] * 16),
                (tip[0] + n[0] * 4.5 + f[0] * 2, tip[1] + n[1] * 4.5 + f[1] * 2),
                (tip[0] - n[0] * 4.5 + f[0] * 2, tip[1] - n[1] * 4.5 + f[1] * 2)], BRONZE, lw=1.2)
    t = (hand[0] + f[0] * 70, hand[1] + f[1] * 70)
    _seg(ctx, t, (t[0] - n[0] * 8 + f[0] * 6, t[1] - n[1] * 8 + f[1] * 6), 3, pal["trim"])


# ---------------------------------------------------------------- toàn thân
def _full(ctx, pal, anim, ph, expr, vis):
    p = pose(anim, ph, "thrust" if anim == "attack" else "idle")
    cloth, leather, trim, skin, pants = pal["cloth"], pal["leather"], pal["trim"], pal["skin"], pal["pants"]
    s = math.sin(TAU * ph)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    breath = 0.9 * s if anim in ("idle", "walk") else 0.0
    hip = (0, -50 - p["bob"]) if not p["sit"] else (0, -28)
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30 + breath)
    head = _pt(sh, 180 + lean + 4 * s * (anim == "idle"), 12)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, col):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 10, col)
        _seg(ctx, k, f, 9, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 10, f[1] - 2), (f[0] + 10, f[1] + 3), (f[0] - 3, f[1] + 3)],
              DARK, lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 8, col)
        _seg(ctx, e, h, 7, col)
        _circle(ctx, h[0], h[1], 3.4, skin, lw=1)
        return h, a[0] + a[1]

    flutter = 3 * math.sin(TAU * ph * 2)
    # áo choàng sau, vạt đung đưa theo nhịp
    _poly(ctx, [(sh[0] - 4, sh[1] - 4), (sh[0] + 3, sh[1]), (hip[0] + 14, hip[1] + 40),
                (hip[0] - 30 + flutter, hip[1] + 42), (hip[0] - 26, hip[1] + 4)], shade(ROBE, 0.7))
    hB, aB = arm(p["armB"], shade(cloth, 0.8))
    if anim not in ("die", "dead"):
        _spear(ctx, hB, aB, pal)
    leg(p["legB"], shade(pants, 0.85))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, cloth)
    _poly(ctx, [(sh[0] + 3, sh[1] - 2), (sh[0] + 9 * n[0], sh[1] + 9 * n[1]),
                (hip[0] + 11 * n[0], hip[1] + 11 * n[1]), (hip[0] + 4, hip[1] - 2)],
          shade(cloth, 0.72), outline=False)
    _seg(ctx, (sh[0] + 4, sh[1] + 2), (hip[0] + 6, hip[1] + 2), 1.0, shade(cloth, 0.6), outline=False)
    _seg(ctx, (sh[0] - 2, sh[1] + 2), (hip[0] - 2, hip[1] + 4), 1.0, shade(cloth, 0.6), outline=False)
    _seg(ctx, (sh[0] - 6, sh[1] + 3), (hip[0] - 6, hip[1] - 2), 2.5, HILITE, outline=False)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, leather, lw=1.5)
    _seg(ctx, mix(vest[0], vest[3], 0.5), mix(vest[1], vest[2], 0.5), 2, HILITE, outline=False)
    for i in range(3):
        q = mix(vest[0], vest[3], 0.25 + 0.25 * i)
        _circle(ctx, q[0], q[1], 1.4, trim, outline=False)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, trim, outline=False)
    _seg(ctx, (sh[0] - 6, sh[1] - 2), (hip[0] + 8, hip[1] + 4), 3.5, ROBE, outline=False)
    leg(p["legF"], pants)
    _head(ctx, head[0], head[1], 9.5, pal, expr, vis, ph)
    arm(p["armF"], cloth)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, pal, expr, vis, ph):
    cloth, leather, trim, skin = pal["cloth"], pal["leather"], pal["trim"], pal["skin"]
    _poly(ctx, [(-86, 70), (-80, -14), (-40, -30), (0, -22), (40, -30), (80, -14), (86, 70)], ROBE, lw=2.5)
    _seg(ctx, (52, -8), (70, 60), 3, shade(ROBE, 0.62), outline=False)
    _seg(ctx, (-60, -4), (-66, 58), 2.5, HILITE, outline=False)
    _seg(ctx, (-20, -26), (-30, 60), 1.5, shade(ROBE, 0.7), outline=False)
    _ellipse(ctx, 10, -26, 34, 8, (0.05, 0.03, 0.02), alpha=0.35)
    _poly(ctx, [(-24, -30), (24, -30), (10, -6), (-10, -6)], cloth, lw=1.5)
    _poly(ctx, [(-13, -44), (13, -44), (12, -24), (-12, -24)], shade(skin, 0.9), outline=False)
    _poly(ctx, [(4, -44), (13, -44), (12, -24), (4, -26)], shade(skin, 0.74), outline=False)
    _poly(ctx, [(-50, 60), (-46, -8), (0, -2), (46, -8), (50, 60)], leather, lw=2)
    _poly(ctx, [(6, -4), (46, -8), (50, 60), (10, 60)], shade(leather, 0.74), outline=False)
    _seg(ctx, (-40, 0), (-44, 50), 3, HILITE, outline=False)
    for x, y in ((-30, 8), (-32, 30), (-26, 52), (30, 8), (32, 30)):
        _circle(ctx, x, y, 2.8, trim, lw=0.8)
    _seg(ctx, (-44, 60), (44, 60), 6, trim)
    _head(ctx, 0, -62, 30, pal, expr, vis, ph)


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
    expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    pal = _palette(kit)
    if expr not in EXPR:
        expr = "neutral"
    vis = mouth if mouth in ("X", "A", "E", "I", "O", "U", "F") else "X"
    if vis == "X" and expr in ("shout", "fear"):
        vis = "A"
    ctx.save()
    if view == "bust":
        _bust(ctx, pal, expr, vis, ph)
    else:
        _ground(ctx, ph)
        _full(ctx, pal, anim, ph, expr, vis)
    ctx.restore()
