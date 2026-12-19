# -*- coding: utf-8 -*-
"""NV022 - Triệu Quốc Đạt, anh Bà Triệu, thủ lĩnh khởi nghĩa năm 248 (Chính sử).
Cutout 2D bằng cairo: trung niên, khăn đỏ đầu rìu, giáp da, đao và khiên mây, cưỡi ngựa.
Chỉ dùng math, cairo và các helper của engine.rig. Nguồn sáng: trên-trái (buổi trưa)."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

TAU = math.tau
META = {"id": "NV022", "ten": "Triệu Quốc Đạt", "height": 1.0}
MAU = hex2rgb("#A04000")
STEEL = (0.80, 0.82, 0.85)
INK = (0.14, 0.09, 0.06)
LIP = (0.52, 0.24, 0.20)
TEETH = (0.97, 0.96, 0.92)
GRAY = (0.62, 0.60, 0.57)
LIGHT = (1.0, 0.96, 0.85)

EXPR = {
    "neutral":    dict(d_in=0.00, d_out=0.00, eo=0.55, mc=0.00, lift=0.0),
    "angry":      dict(d_in=0.26, d_out=-0.10, eo=0.30, mc=-0.34, lift=0.0),
    "determined": dict(d_in=0.12, d_out=-0.04, eo=0.44, mc=-0.06, lift=0.0),
    "sad":        dict(d_in=-0.16, d_out=0.06, eo=0.50, mc=-0.32, lift=0.0),
    "shout":      dict(d_in=-0.06, d_out=-0.06, eo=0.95, mc=0.00, lift=0.0),
    "smile":      dict(d_in=-0.02, d_out=-0.06, eo=0.36, mc=0.36, lift=0.0),
    "fear":       dict(d_in=-0.30, d_out=-0.22, eo=1.00, mc=-0.10, lift=0.10),
}


def _set(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _colors(kit):
    g = lambda k, d: hex2rgb(kit.get(k, d))
    return dict(cloth=g("mau_ao", "#8D4925"), armor=g("mau_giap", "#6D4C41"),
                trim=g("mau_vien", "#E53935"), skin=g("mau_da", "#C68E5A"),
                flag=g("mau_co", "#C62828"))


def _ell(ctx, x, y, rx, ry, rgb, lw=1.5, outline=True, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _set(ctx, rgb, a)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _set(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


# ---------------------------------------------------------------- khuôn mặt
def _face(ctx, cx, cy, R, c, expr, mouth, wrap=True, beard=True):
    """Đầu 3/4 nhìn sang phải. Mọi tọa độ theo đơn vị R (bán kính đầu)."""
    P = lambda x, y: (cx + x * R, cy + y * R)
    e = EXPR.get(expr, EXPR["neutral"])
    lw = max(0.9, R * 0.06)
    sk = c["skin"]
    _circle(ctx, *P(-0.98, 0.12), 0.24 * R, shade(sk, 0.85), lw=lw * 0.8)
    _circle(ctx, cx, cy, R, shade(sk, 0.70), outline=False)
    ctx.save(); ctx.arc(cx, cy, R, 0, TAU); ctx.clip()
    _circle(ctx, cx - 0.16 * R, cy - 0.18 * R, 0.92 * R, sk, outline=False)   # ánh sáng trên-trái
    _poly(ctx, [P(0.55, -0.2), P(1.2, -0.2), P(1.2, 0.9), P(0.4, 0.5)], shade(sk, 0.84), outline=False)
    ctx.restore()
    ctx.arc(cx, cy, R, 0, TAU); _set(ctx, OUTLINE); ctx.set_line_width(lw); ctx.stroke()
    _seg(ctx, P(0.36, -0.30), P(0.52, 0.02), lw * 0.7, mix(sk, LIGHT, 0.35), outline=False)
    _poly(ctx, [P(0.92, -0.12), P(1.14, 0.10), P(0.96, 0.17)], shade(sk, 0.9), lw=lw * 0.7)
    _seg(ctx, P(0.70, 0.12), P(0.92, 0.16), lw * 0.6, shade(sk, 0.6), outline=False)
    _circle(ctx, *P(0.90, 0.20), 0.035 * R, shade(sk, 0.55), outline=False)
    _seg(ctx, P(-0.25, -0.58), P(0.45, -0.62), lw * 0.6, shade(sk, 0.7), outline=False)
    for ex, ey, rx, dd in ((0.36, -0.12, 0.17, 1.0), (-0.14, -0.13, 0.12, 0.7)):
        ry = max(0.11, (0.05 + 0.07 * e["eo"]) * (rx / 0.14))   # mắt tối thiểu 0.11R để đọc ở cỡ nhỏ
        ec = P(ex, ey)
        _ell(ctx, ec[0], ec[1], rx * R, ry * R, (0.96, 0.94, 0.90), lw=lw * 0.6)
        _circle(ctx, *P(ex + 0.03 * dd, ey + 0.01), min(rx, ry) * 0.65 * R, INK, outline=False)
        _circle(ctx, *P(ex + 0.05 * dd, ey - 0.03), 0.03 * R, (1, 1, 1), outline=False)
        lid_out = e["d_out"] * 0.35 - 0.02
        lid_in = e["d_in"] * 0.9 - 0.02
        _seg(ctx, P(ex - rx, ey - ry * 0.9 + lid_out), P(ex + rx, ey - ry * 0.9 + lid_in),
             lw * 1.5 * dd, INK, outline=False)
        brow = mix(INK, GRAY, 0.2)
        bi = ey - 0.19 + e["d_in"] * dd
        bo = ey - 0.19 + e["d_out"] * dd - e["lift"]
        _seg(ctx, P(ex - 0.26, bo), P(ex + 0.24, bi), lw * 2.4 * dd, brow, outline=False)
    if wrap:
        tail_c = shade(c["trim"], 0.78)
        _seg(ctx, P(-1.22, -0.22), P(-1.72, 0.45), R * 0.22, tail_c)
        _poly(ctx, [P(-1.55, -0.95), P(-0.92, -1.22), P(0.10, -1.33), P(0.92, -1.10), P(1.08, -0.60),
                    P(0.95, -0.42), P(0.20, -0.52), P(-0.90, -0.36), P(-1.25, -0.12), P(-1.62, -0.55)],
              c["trim"], lw=lw)
        _seg(ctx, P(-0.90, -1.00), P(0.25, -0.80), lw * 0.9, shade(c["trim"], 0.72), outline=False)
        _seg(ctx, P(-0.60, -1.12), P(0.40, -0.98), lw * 0.9, mix(c["trim"], LIGHT, 0.45), outline=False)
        _poly(ctx, [P(-0.95, -0.34), P(-0.72, -0.38), P(-0.80, -0.08)], mix(INK, GRAY, 0.5), outline=False)
    if beard:
        # râu chỉ ở cằm dưới khóe miệng, để khẩu hình đọc được
        dk = mix((0.16, 0.11, 0.08), GRAY, 0.18)
        gray = mix(dk, GRAY, 0.45)
        _poly(ctx, [P(-0.34, 0.50), P(0.00, 0.60), P(0.40, 0.66), P(0.56, 0.78),
                    P(0.30, 0.96), P(-0.10, 0.98), P(-0.40, 0.80)], dk, lw=lw * 0.5)
        for dx in (-0.16, 0.06, 0.26):
            _seg(ctx, P(dx, 0.70), P(dx + 0.03, 0.92), lw * 0.6, gray, outline=False)
        _seg(ctx, P(-0.26, 0.56), P(-0.04, 0.62), lw * 0.5, mix(dk, LIGHT, 0.25), outline=False)
    _mouth(ctx, cx, cy, R, c, expr, mouth, lw)


def _mouth(ctx, cx, cy, R, c, expr, v, lw):
    """Khẩu hình: X (m,b,p) A (a,ă,â) E (e,ê) I (i,y) O (o,ô,ơ) U (u,ư) F (ph,v)."""
    P = lambda x, y: (cx + x * R, cy + y * R)
    e = EXPR.get(expr, EXPR["neutral"])
    if v == "X":
        ends = e["mc"] * 0.14
        ym = 0.50
        ctx.move_to(*P(0.22, ym - ends))
        ctx.curve_to(*P(0.50, ym + 0.03), *P(0.72, ym + 0.03), *P(0.94, ym - ends))
        ctx.set_line_width(max(2.2, lw * 2.2)); _set(ctx, LIP); ctx.stroke()
        _seg(ctx, P(0.28, ym - 0.05), P(0.88, ym - 0.05), lw * 0.5, shade(LIP, 0.6), outline=False)
        if expr == "shout":
            _seg(ctx, P(0.3, 0.60), P(0.85, 0.60), lw * 0.6, shade(c["skin"], 0.6), outline=False)
        return
    shapes = {"A": (0.58, 0.54, 0.30, 0.26), "E": (0.58, 0.52, 0.34, 0.16), "I": (0.60, 0.52, 0.40, 0.08),
              "O": (0.60, 0.52, 0.18, 0.20), "U": (0.66, 0.52, 0.12, 0.12)}
    if v == "F":
        _poly(ctx, [P(0.40, 0.38), P(0.84, 0.38), P(0.84, 0.48), P(0.40, 0.48)], TEETH, lw=lw * 0.5)
        _ell(ctx, cx + 0.62 * R, cy + 0.54 * R, 0.24 * R, 0.09 * R, LIP, lw=lw * 0.6)
        return
    x, y, rx, ry = shapes.get(v, shapes["A"])
    if expr == "shout":
        rx *= 1.15; ry *= 1.30
    elif expr == "angry":
        ry *= 0.75
    elif expr == "sad":
        y += 0.02
    elif expr == "smile":
        rx *= 1.08
    _ell(ctx, cx + x * R, cy + y * R, rx * R, ry * R, (0.26, 0.07, 0.06), lw=lw * 0.8)
    if ry > 0.08:
        _poly(ctx, [P(x - rx * 0.7, y - ry * 0.85), P(x + rx * 0.7, y - ry * 0.85),
                    P(x + rx * 0.7, y - ry * 0.35), P(x - rx * 0.7, y - ry * 0.35)], TEETH, outline=False)
    if v in ("A", "E", "O"):
        _ell(ctx, cx + x * R, cy + (y + ry * 0.5) * R, rx * 0.6 * R, ry * 0.35 * R, (0.72, 0.32, 0.30),
             lw=lw * 0.4, outline=False)


# ---------------------------------------------------------------- vũ khí, khiên
def _saber(ctx, hand, ang, c):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    tip = (hand[0] + d[0] * 46, hand[1] + d[1] * 46)
    mid = (hand[0] + d[0] * 24, hand[1] + d[1] * 24)
    ctx.move_to(*hand); ctx.curve_to(mid[0], mid[1], mid[0], mid[1], *tip)
    ctx.set_line_cap(1); ctx.set_line_width(5); _set(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(3); _set(ctx, STEEL); ctx.stroke()
    n = (-d[1], d[0])
    _seg(ctx, (hand[0] - n[0] * 5, hand[1] - n[1] * 5), (hand[0] + n[0] * 5, hand[1] + n[1] * 5),
         2.4, MAU)


def _shield(ctx, p, c, kit):
    x, y = p[0] + 4, p[1] - 4
    _circle(ctx, x, y, 17, (0.62, 0.48, 0.25))
    ctx.arc(x, y, 14, math.pi * 1.1, math.pi * 1.6); ctx.set_line_width(2); _set(ctx, (0.85, 0.72, 0.45)); ctx.stroke()
    for r in (12, 7):
        ctx.arc(x, y, r, 0, TAU); ctx.set_line_width(1.2); _set(ctx, (0.40, 0.28, 0.12)); ctx.stroke()
    _circle(ctx, x, y, 4, c["trim"], outline=False)
    _circle(ctx, x, y, 2, STEEL, outline=False)


# ---------------------------------------------------------------- người cưỡi
def _rider(ctx, c, kit, p, expr, mouth, hip, seated, ph):
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    hd = _pt(sh, 180 + lean, 19)
    cloth = c["cloth"]
    pants = shade(cloth, 0.55)
    wrap_c = (0.42, 0.30, 0.20)

    def leg(lg, col, dx=0.0):
        if seated:
            k = (hip[0] + 22 + dx, hip[1] + 4)
            f = (hip[0] + 24 + dx, hip[1] + 30)
        else:
            k = _pt(hip, lg[0], 25)
            f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col); _seg(ctx, k, f, 8, col)
        m = ((k[0] + f[0]) / 2, (k[1] + f[1]) / 2)
        _seg(ctx, (m[0] - 6, m[1] - 2), (m[0] + 6, m[1] - 2), 4, wrap_c, outline=False)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              INK, lw=1)

    def arm(a, col):
        el = _pt(sh, a[0], 15)
        h = _pt(el, a[0] + a[1], 15)
        _seg(ctx, sh, el, 7, col); _seg(ctx, el, h, 6, col)
        _circle(ctx, h[0], h[1], 3.2, c["skin"], lw=1)
        return h, a[0] + a[1]

    leg(p["legB"], shade(pants, 0.85), dx=-4)
    hB, aB = arm(p["armB"], shade(cloth, 0.7))
    _saber(ctx, hB, aB, c)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, cloth)
    mR = ((hip[0] + sh[0]) / 2 + 6 * n[0], (hip[1] + sh[1]) / 2 + 6 * n[1])
    _poly(ctx, [(mR[0] - 2 * n[0], mR[1] - 2 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
                (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] + 2 * n[0] - 2, sh[1] + 2 * n[1])],
          shade(cloth, 0.72), outline=False)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, c["armor"], lw=1.5)
    for i in range(1, 3):
        t = i / 3
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1, shade(c["armor"], 0.66), outline=False)
    _seg(ctx, mix(vest[0], vest[3], 0.2), mix(vest[1], vest[2], 0.2), 1.5, mix(c["armor"], LIGHT, 0.3), outline=False)
    _seg(ctx, mix(vest[0], vest[1], 0.5), mix(vest[3], vest[2], 0.5), 2.5, c["trim"], outline=False)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 5, MAU, outline=False)
    leg(p["legF"], pants)
    _face(ctx, hd[0], hd[1], 11, c, expr, mouth, wrap=True, beard=True)
    hF, aF = arm(p["armF"], cloth)
    _shield(ctx, hF, c, kit)


def _leg_joint(ctx, top, a, col, dark_foot, length_up=36, length_lo=34):
    """Chân ngựa có khớp gối (khuỷu) và móng."""
    k = _pt(top, a, length_up)
    f = _pt(k, a - (26 if a > 0 else 4), length_lo)
    _seg(ctx, top, k, 10, col); _seg(ctx, k, f, 8, col)
    _seg(ctx, (f[0] - 2, f[1] + 1), (f[0] + 6, f[1] + 1), 4, dark_foot, outline=False)


def _horse(ctx, c, anim, ph, run, bob):
    coat = (0.40, 0.26, 0.16)
    dark = shade(coat, 0.72)
    s = math.sin(TAU * ph)
    amp = 32 if run else 14
    for x, off in ((-46, 0.5), (36, 0.0)):   # chân xa
        a = amp * math.sin(TAU * (ph + off))
        _leg_joint(ctx, (x, -66 - bob), a, dark, INK)
    ctx.move_to(-70, -92 - bob); ctx.curve_to(-95, -80, -98, -50 + 6 * s, -92, -40 + 6 * s)
    ctx.set_line_width(7); _set(ctx, (0.10, 0.07, 0.05)); ctx.stroke()
    ctx.save(); ctx.translate(-4, -88 - bob); ctx.scale(1.0, 0.45); ctx.arc(0, 0, 68, 0, TAU); ctx.restore()
    _set(ctx, coat); ctx.fill_preserve(); ctx.set_line_width(2); _set(ctx, OUTLINE); ctx.stroke()
    ctx.save(); ctx.translate(-10, -110 - bob); ctx.scale(1.0, 0.25); ctx.arc(0, 0, 40, 0, TAU); ctx.restore()
    _set(ctx, mix(coat, LIGHT, 0.2), 0.9); ctx.fill()
    nod = 4 * s if run else 0
    _poly(ctx, [(20, -112 - bob), (50, -146 - bob + nod), (80, -138 - bob + nod), (62, -90 - bob)], coat)
    _poly(ctx, [(62, -146 - bob + nod), (96, -126 - bob + nod), (94, -114 - bob + nod), (66, -124 - bob + nod)],
          shade(coat, 0.9))
    _poly(ctx, [(62, -146 - bob + nod), (68, -150 - bob + nod), (74, -140 - bob + nod), (66, -138 - bob + nod)],
          dark, lw=1)
    for i in range(4):
        yy = -140 + i * 12 - bob + nod * 0.5
        _seg(ctx, (46 + i * 4, yy), (38 + i * 4, yy + 8), 4, INK, outline=False)
    _seg(ctx, (60, -144 - bob + nod), (36, -102 - bob), 6, INK, outline=False)
    _circle(ctx, 84, -128 - bob + nod, 2.2, (0.05, 0.03, 0.02), outline=False)
    _seg(ctx, (90, -120 - bob + nod), (94, -114 - bob + nod), 2, shade(coat, 0.6), outline=False)
    for x, off in ((-38, 0.0), (50, 0.5)):   # chân gần
        a = amp * math.sin(TAU * (ph + off))
        _leg_joint(ctx, (x, -70 - bob), a, coat, INK, 36, 34)
    _poly(ctx, [(-28, -108 - bob), (22, -108 - bob), (18, -94 - bob), (-24, -94 - bob)], c["flag"])
    _seg(ctx, (-28, -95 - bob), (22, -95 - bob), 3, MAU, outline=False)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, c, kit, anim, ph, expr, mouth):
    if anim in ("die", "dead"):
        p = pose(anim, ph)
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
        _rider(ctx, c, kit, p, expr, mouth, (0, -50), False, ph)
        return
    base = anim if anim in ("idle", "walk", "run", "attack") else "idle"
    run = anim in ("run", "attack")
    bob = (5 if run else 2) * abs(math.sin(TAU * ph))
    p = pose(base, ph, "slash")
    p["sit"] = True
    p["lean"] = p["lean"] + (5 if run else 2) * math.sin(TAU * ph)
    if anim != "attack":
        p["armF"] = (48 + 4 * math.sin(TAU * ph), 25)
        p["armB"] = (62, 40)
    _horse(ctx, c, anim, ph, run, bob)
    _rider(ctx, c, kit, p, expr, mouth, (-2, -116 - bob), True, ph)   # hạ người xuống lưng ngựa


# ---------------------------------------------------------------- bán thân (cảnh thoại)
def _bust(ctx, c, expr, mouth, ph):
    br = 0.8 * math.sin(TAU * ph)
    cloth = c["cloth"]
    _ell(ctx, 0, 64, 72, 8, (0.0, 0.0, 0.0), outline=False, a=0.28)
    for sx, sg in ((-54, -1), (54, 1)):
        sh = (sx, -22 + br)
        el = (sx + sg * 8, 22)
        hd = (sx * 0.62, 44)
        _seg(ctx, sh, el, 15, shade(cloth, 0.85 if sg < 0 else 0.7))
        _seg(ctx, el, hd, 13, shade(cloth, 0.85 if sg < 0 else 0.7))
        _circle(ctx, hd[0], hd[1], 6, shade(c["skin"], 0.9 if sg < 0 else 0.75), lw=1.2)
    _poly(ctx, [(-64, 62), (-62, -18 + br), (-44, -34 + br), (44, -34 + br), (62, -18 + br), (64, 62)], cloth)
    _poly(ctx, [(30, -28), (62, -18), (64, 62), (36, 62)], shade(cloth, 0.72), outline=False)
    _poly(ctx, [(-60, -18 + br), (-44, -34 + br), (-30, -30 + br), (-46, -10 + br)], mix(cloth, LIGHT, 0.25), outline=False)
    _poly(ctx, [(-46, -32), (46, -32), (48, 8), (-48, 8)], c["armor"], lw=2)
    _poly(ctx, [(20, -30), (46, -30), (48, 8), (28, 8)], shade(c["armor"], 0.7), outline=False)
    _seg(ctx, (-44, -30), (-18, -30), 2, mix(c["armor"], LIGHT, 0.35), outline=False)
    for i in range(3):
        y = -20 + i * 12
        _seg(ctx, (-46, y), (46, y), 1.5, shade(c["armor"], 0.62), outline=False)
    _poly(ctx, [(-18, -34), (0, -12), (18, -34)], c["trim"], lw=1.5)
    _poly(ctx, [(-14, -42), (14, -42), (14, -28), (-14, -28)], shade(c["skin"], 0.80), outline=False)
    _seg(ctx, (-64, 34), (64, 34), 9, MAU)
    _face(ctx, 0, -68, 28, c, expr, mouth, wrap=True, beard=True)


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân quanh điểm chạm đất (100 đơn vị = 1,8 m), mặt quay sang phải.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
    anim: idle | walk | run | attack | die | dead ; expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in ("X", "A", "E", "I", "O", "U", "F"):
        mouth = "X"
    c = _colors(kit)
    ctx.save()
    try:
        if view == "bust":
            _bust(ctx, c, expr, mouth, ph)
        else:
            if anim not in ("die", "dead"):
                ctx.save()
                _ell(ctx, 0, 2, 62, 9, (0.0, 0.0, 0.0), outline=False, a=0.28)
                for hx in (-46, -38, 36, 50):
                    _ell(ctx, hx, 2, 9, 3, (0.0, 0.0, 0.0), outline=False, a=0.22)
                ctx.restore()
            _full(ctx, c, kit, anim, ph, expr, mouth)
    finally:
        ctx.restore()
