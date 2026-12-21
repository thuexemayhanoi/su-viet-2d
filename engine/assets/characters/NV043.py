# -*- coding: utf-8 -*-
"""NV043 - Phu gánh vải: dân phu gầy, áo nâu rách, nón lá, đòn gánh hai bó vải.
Cắt giấy 2D bằng cairo. Quay mặt sang phải; 100 đơn vị = 1,8 m; gốc = chạm đất (full) hoặc giữa ngực (bust).
Ánh sáng: nguồn chính phía trên-trái; mặt tối đổ về phía phải."""
import math
from engine.rig import _seg, _poly, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV043", "ten": "Phu gánh vải", "height": 1.0}

TAU = math.tau
CHAR_MAU = "#A0522D"
POLE = (0.55, 0.40, 0.22)
ROPE = (0.30, 0.22, 0.12)
LIP = (0.72, 0.40, 0.34)
MOUTH_IN = (0.22, 0.08, 0.06)
DARK = (0.12, 0.08, 0.06)
LIGHT_RIM = (0.98, 0.90, 0.75)

EYE_H = {"neutral": 3.6, "angry": 2.2, "determined": 2.9, "sad": 3.2,
         "shout": 4.4, "smile": 1.7, "fear": 4.8}
BROW = {"neutral": (0.0, 0.0), "angry": (4.0, -2.0), "determined": (2.2, -0.2),
        "sad": (-3.5, 0.8), "shout": (-2.5, -3.5), "smile": (-0.8, -1.2),
        "fear": (-4.2, -4.2)}
CORNER = {"neutral": 0.0, "angry": 1.8, "determined": 0.5, "sad": 2.8,
          "shout": 0.0, "smile": -3.0, "fear": 0.8}
VIS = {"X": (5.0, 0.35, 0.35), "A": (6.0, 3.6, 5.8), "E": (6.6, 1.8, 3.2),
       "I": (7.0, 0.7, 1.2), "O": (3.0, 3.4, 3.6), "U": (2.4, 2.4, 2.4),
       "F": (5.2, 0.6, 1.6)}
MOUTH_CX = 12.5
MOUTH_CY = 12.5
MOUTH_MAXW = 7.0


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def _disc(ctx, x, y, r, rgb, lw=2.0, outline=True):
    ctx.arc(x, y, r, 0, TAU)
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=1.8, rot=0.0, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb, a)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _axis(a, b, w1, w2):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy) or 1.0
    px, py = -dy / L, dx / L
    return [(a[0] + px * w1, a[1] + py * w1), (a[0] - px * w1, a[1] - py * w1),
            (b[0] - px * w2, b[1] - py * w2), (b[0] + px * w2, b[1] + py * w2)]


def _cols(kit):
    cloth = hex2rgb(kit.get("mau_ao", "#795548"))
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    straw = mix(trim, (0.55, 0.42, 0.20), 0.40)
    return cloth, trim, skin, straw, hex2rgb(CHAR_MAU)


# ---------------------------------------------------------------- đầu, mặt
def _head(ctx, cx, cy, k, kit, expr, mouth):
    cloth, trim, skin, straw, _ = _cols(kit)
    ctx.save(); ctx.translate(cx, cy); ctx.scale(k, k)
    lw = lambda v: v / k
    # nét mắt, mày, ria: có trần theo cỡ mặt — ở toàn thân (k≈0,4) nét giữ cỡ điểm ảnh thành dày gấp 2,5
    # so với mặt, mi + mày + ria dính thành dải đen (21/12, rà sau P05)
    lf = lambda v: min(v / k, v * 1.6)
    _disc(ctx, 0, 0, 26, shade(skin, 0.80), lw(2.0))
    _disc(ctx, -2.5, -2.5, 23.5, skin, outline=False)
    ctx.arc(0, 0, 23.5, math.radians(-40), math.radians(60))
    ctx.line_to(6, 0); ctx.close_path()
    _c(ctx, shade(skin, 0.84)); ctx.fill()
    ctx.arc(0, 0, 24.3, math.radians(110), math.radians(250))
    ctx.set_line_width(lw(4.0)); _c(ctx, DARK); ctx.stroke()
    _disc(ctx, -5, 3, 4.5, skin, lw(1.2))
    _ell(ctx, 8, 9, 5, 3.5, shade(skin, 0.78), outline=False, a=0.7)          # gò má hóp (gầy)
    _seg(ctx, (5, 5), (10, 15), lw(2.2), shade(skin, 0.72), outline=False)
    eh = EYE_H.get(expr, 3.6)
    bl, br = BROW.get(expr, (0.0, 0.0))
    for ex in (6.5, 15.0):
        _ell(ctx, ex, -3, 4.2, eh / 2 + 1.3, (0.97, 0.95, 0.90), lw=lf(1.0))
        _ell(ctx, ex + 0.9, -2.6, 2.5, eh / 2 + 0.4, DARK, outline=False)
        _disc(ctx, ex + 1.8, -3 - eh / 2 + 0.5, 1.0, (1, 1, 1), outline=False)
        _seg(ctx, (ex - 3.5, -3 - eh / 2 - 1.0), (ex + 4.4, -3 - eh / 2 - 0.6), lf(1.1), DARK, outline=False)
        _seg(ctx, (ex - 2.5, -3 + eh / 2 + 1.6), (ex + 2.5, -3 + eh / 2 + 1.6), lf(0.8), shade(skin, 0.6), outline=False)
    # lông mày: hai nét tách rời, rõ độ dốc
    _seg(ctx, (2.0, -10.5 + bl), (10.0, -10.5 + (bl + br) / 2), lf(3.0), DARK, outline=False)
    _seg(ctx, (11.5, -10.5 + (bl + br) / 2), (19.5, -10.5 + br), lf(3.0), DARK, outline=False)
    ctx.move_to(19, -3); ctx.line_to(23.5, 6); ctx.line_to(18.5, 7.5)     # mũi
    ctx.set_line_width(lf(1.6)); _c(ctx, shade(skin, 0.58)); ctx.stroke()
    if expr in ("angry", "determined", "shout", "fear"):
        for yy in (-17, -15):
            _seg(ctx, (2, yy), (12, yy + 0.4), lf(0.9), shade(skin, 0.65), outline=False)
    # ria thưa trên môi + chòm râu cằm
    _seg(ctx, (8.5, 7.2), (15.5, 7.8), lf(1.3), DARK, outline=False)
    _seg(ctx, (16.5, 7.8), (21.5, 9.5), lf(1.1), DARK, outline=False)
    _poly(ctx, [(10, 19.5), (16, 19.5), (13, 27)], DARK, outline=False)
    _mouth(ctx, MOUTH_CX, MOUTH_CY, mouth, expr, lf)
    _poly(ctx, [(-15, -24), (15, -24), (0, -46)], straw, lw=lw(1.6))
    _poly(ctx, [(0, -46), (15, -24), (6, -24)], shade(straw, 0.8), outline=False)   # mặt tối nón
    _seg(ctx, (-9, -36), (9, -36), lw(1.2), shade(straw, 0.8), outline=False)
    _ell(ctx, 0, -22, 31, 5.5, straw, lw=lw(1.6))
    _ell(ctx, 3, -17.5, 24, 3.2, (0.1, 0.06, 0.03), outline=False, a=0.30)           # bóng vành nón trên trán
    _seg(ctx, (-14, -26), (14, -26), lw(2.4), trim, outline=False)
    ctx.restore()


def _mouth(ctx, cx, cy, vis, expr, lw):
    w, top, bot = VIS.get(vis, VIS["X"])
    corner = CORNER.get(expr, 0.0)
    if expr == "shout":
        top *= 1.3; bot *= 1.3
    if expr == "fear":
        w *= 1.08
    w = min(w, MOUTH_MAXW)
    y0 = cy - corner

    def path():
        ctx.move_to(cx - w, y0)
        ctx.curve_to(cx - w * 0.35, y0 - 4 / 3 * top, cx + w * 0.35, y0 - 4 / 3 * top, cx + w, y0)
        ctx.curve_to(cx + w * 0.35, y0 + 4 / 3 * bot, cx - w * 0.35, y0 + 4 / 3 * bot, cx - w, y0)
        ctx.close_path()

    path()
    if top + bot > 1.2:
        if vis in ("O", "U"):
            _ell(ctx, cx, cy, w + 1.6, (top + bot) / 2 + 1.5, LIP, outline=False)
            path()
        _c(ctx, MOUTH_IN); ctx.fill_preserve()
        ctx.set_line_width(lw(1.6)); _c(ctx, DARK); ctx.stroke()
        if vis in ("F", "E"):
            _poly(ctx, [(cx - w * 0.7, y0 - 0.4), (cx + w * 0.7, y0 - 0.4),
                        (cx + w * 0.7, y0 + 1.3), (cx - w * 0.7, y0 + 1.3)], (0.96, 0.95, 0.9), outline=False)
        if vis == "A":
            _ell(ctx, cx, y0 + bot * 0.75, w * 0.5, bot * 0.3, (0.7, 0.28, 0.25), outline=False)   # lưỡi
    else:
        _c(ctx, DARK); ctx.set_line_width(lw(2.2)); ctx.move_to(cx - w, y0 + corner * 0.3)
        ctx.line_to(cx, y0 + 0.4); ctx.line_to(cx + w, y0 + corner * 0.3); ctx.stroke()


# ---------------------------------------------------------------- tư thế
def _pose(anim, ph):
    s = math.sin(TAU * ph); c = math.cos(TAU * ph)
    p = dict(bob=0.0, stoop=16.0, legF=(0.0, 6.0), legB=(0.0, 6.0), sway=0.0, theta=-18.0, rot=0.0)
    if anim == "idle":
        p["bob"] = 0.7 * s; p["sway"] = 4 * s; p["theta"] = -18 + 1.5 * s
    elif anim in ("walk", "run"):
        run = anim == "run"
        amp = 38 if run else 22
        kn = 30 if run else 14
        p["legF"] = (amp * s, kn * max(0.0, -c) + 4)
        p["legB"] = (-amp * s, kn * max(0.0, c) + 4)
        p["bob"] = (4.5 if run else 2.2) * abs(s)
        p["stoop"] = (22 if run else 16) + 2 * c
        p["sway"] = (26 if run else 12) * s
        p["theta"] = -18 + (9 if run else 5) * math.sin(2 * TAU * ph + 0.6)   # đòn gánh nhún theo bước
    elif anim == "attack":
        p["legF"] = (20, 10); p["legB"] = (-16, 6); p["stoop"] = 18
        if ph < 0.45:
            p["theta"] = -70 + 130 * _ease(ph / 0.45)
        else:
            p["theta"] = 60 - 130 * _ease((ph - 0.45) / 0.55)
        p["sway"] = 12 * math.sin(math.pi * min(1.0, ph / 0.45))
    elif anim == "die":
        k = min(1.0, ph * 1.3)
        p["rot"] = -95 * k
        p["legF"] = (18 * ph, 14); p["legB"] = (-8, 6)
        p["theta"] = -18 + 40 * k; p["sway"] = 20 * k
    elif anim == "dead":
        p["rot"] = -95; p["legF"] = (18, 14); p["legB"] = (-8, 6)
        p["theta"] = 22; p["stoop"] = 0; p["sway"] = 25
    return p


def _bundle(ctx, E, a, cloth, bund, trim, L=34):
    ra = math.radians(a)
    cx, cy = E[0] + L * math.sin(ra), E[1] + L * math.cos(ra)
    top = (cx - 12 * math.sin(ra), cy - 12 * math.cos(ra))
    _seg(ctx, E, top, 1.6, ROPE, outline=False)
    _ell(ctx, cx, cy, 12, 14, shade(bund, 0.85), rot=ra)
    _ell(ctx, cx + 2, cy, 9.5, 12, bund, outline=False, rot=ra)
    for dy in (-6, 0, 6):
        _seg(ctx, (cx - 8, cy + dy), (cx + 8, cy + dy + 1), 1.2, shade(bund, 0.65), outline=False)
    _ell(ctx, cx - 4, cy - 5, 3.5, 4.5, mix(bund, (1, 1, 0.9), 0.35), outline=False)
    _poly(ctx, [(cx - 12, cy - 13), (cx + 12, cy - 13), (cx + 12, cy - 9), (cx - 12, cy - 9)], trim, lw=1.0)


def _leg(ctx, hip, lg, col):
    kn = _pt(hip, lg[0], 25)
    f = _pt(kn, lg[0] - lg[1], 24)
    _seg(ctx, hip, kn, 8.5, col); _seg(ctx, kn, f, 7.0, col)
    _seg(ctx, (kn[0] - 1, kn[1] - 3), (kn[0] + 1, kn[1] + 2), 1.0, shade(col, 0.75), outline=False)
    _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 8, f[1] - 2), (f[0] + 8, f[1] + 3), (f[0] - 3, f[1] + 3)],
          (0.15, 0.10, 0.07), lw=1.0)


def _arm(ctx, sh, hand, col, skin):
    m = mix(sh, hand, 0.5)
    e = (m[0] + 2, m[1] + 8)
    _seg(ctx, sh, e, 6.0, col); _seg(ctx, e, hand, 5.4, col)
    _seg(ctx, (e[0] + 1, e[1] - 2), (e[0] + 1, e[1] + 3), 1.0, shade(col, 0.7), outline=False)
    _disc(ctx, hand[0], hand[1], 3.6, skin, lw=1.0)
    _seg(ctx, (hand[0] - 2, hand[1] + 1), (hand[0] + 2, hand[1] + 1), 0.9, shade(skin, 0.6), outline=False)


# ---------------------------------------------------------------- toàn thân
def _draw_full(ctx, kit, anim, ph, expr, mouth):
    p = _pose(anim, ph)
    cloth, trim, skin, straw, bund = _cols(kit)
    pants = shade(cloth, 0.62)
    ctx.save()
    ctx.save(); ctx.translate(4, 0); ctx.scale(30, 4.5); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0.05, 0.03, 0.02, 0.28); ctx.fill()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0.0, -50.0 - p["bob"])
    st = p["stoop"]
    sh = _pt(hip, 180 - st, 32)
    head = _pt(sh, 180 - st * 0.6, 17)
    cpole = (sh[0] + 4, sh[1] - 5)
    th = math.radians(p["theta"])
    ux, uy = math.cos(th), math.sin(th)
    E1 = (cpole[0] + 32 * ux, cpole[1] + 32 * uy)
    E2 = (cpole[0] - 32 * ux, cpole[1] - 32 * uy)
    H1 = (cpole[0] + 12 * ux, cpole[1] + 12 * uy)      # tay nắm đòn gần vai
    H2 = (cpole[0] - 10 * ux, cpole[1] - 10 * uy)
    sw = p["sway"]

    _bundle(ctx, E2, -sw * 0.6, cloth, bund, trim)
    _leg(ctx, hip, p["legB"], shade(pants, 0.85))
    _arm(ctx, sh, H2, shade(cloth, 0.72), shade(skin, 0.85))
    _poly(ctx, _axis(hip, sh, 10.5, 9.0), shade(cloth, 0.78))
    _poly(ctx, _axis((hip[0] - 3, hip[1]), (sh[0] - 3, sh[1]), 4.5, 3.5), cloth, outline=False)
    _poly(ctx, _axis((hip[0] + 5, hip[1]), (sh[0] + 5, sh[1]), 3.5, 3.0), shade(cloth, 0.62), outline=False)
    _seg(ctx, (sh[0] - 6, sh[1] + 3), (hip[0] - 8, hip[1] - 4), 1.6, LIGHT_RIM, outline=False)
    _poly(ctx, [(hip[0] + 4, hip[1] - 14), (hip[0] + 12, hip[1] - 12), (hip[0] + 8, hip[1] - 6)],
          shade(cloth, 0.55), outline=False)
    hx, hy = hip
    _poly(ctx, [(hx - 11, hy - 2), (hx + 11, hy - 2), (hx + 13, hy + 13), (hx + 6, hy + 9),
                (hx + 1, hy + 16), (hx - 5, hy + 10), (hx - 12, hy + 14)], shade(cloth, 0.9), lw=1.4)
    _seg(ctx, (hx - 11, hy - 1), (hx + 11, hy - 1), 2.5, trim, outline=False)
    _leg(ctx, hip, p["legF"], pants)
    _seg(ctx, E2, E1, 3.4, POLE)
    _bundle(ctx, E1, sw, cloth, bund, trim)
    _arm(ctx, sh, H1, cloth, skin)
    _seg(ctx, sh, head, 5.0, shade(skin, 0.85))
    _head(ctx, head[0], head[1], 10.5 / 26.0, kit, expr, mouth)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _draw_bust(ctx, kit, expr, mouth):
    cloth, trim, skin, straw, bund = _cols(kit)
    sleeve = shade(cloth, 0.86)
    for ex, ey, a in ((-56, -28, -6), (56, -20, 6)):
        _bundle(ctx, (ex, ey), a, cloth, bund, trim, L=26)
    _seg(ctx, (-56, -28), (56, -20), 4.0, POLE)
    _poly(ctx, [(-9, -30), (9, -30), (10, -4), (-10, -4)], shade(skin, 0.88), lw=1.5)
    _poly(ctx, [(-9, -30), (9, -30), (10, -20), (-10, -22)], shade(skin, 0.62), outline=False)   # bóng cằm trên cổ
    tor = [(-30, -6), (-44, 6), (-50, 40), (-50, 96), (50, 96), (50, 40), (44, 6), (30, -6)]
    _poly(ctx, tor, shade(cloth, 0.80))
    _poly(ctx, [(-30, -6), (-12, -6), (-20, 96), (-50, 96), (-50, 40), (-44, 6)], cloth, outline=False)
    _poly(ctx, [(16, -6), (30, -6), (50, 40), (50, 96), (26, 96)], shade(cloth, 0.62), outline=False)
    _poly(ctx, [(-44, 6), (-34, 2), (-30, 30), (-40, 40)], shade(cloth, 0.7), outline=False)
    _poly(ctx, [(-20, 30), (-12, 36), (-22, 42)], shade(cloth, 0.55), outline=False)
    # tay trái buông, tay phải co lên nắm đòn gánh
    sh = (-42, 10); e = (-50, 52); h = (-46, 84)
    _seg(ctx, sh, e, 13, sleeve); _seg(ctx, e, h, 12, sleeve)
    _seg(ctx, (h[0] - 4, h[1] - 4), (h[0] + 4, h[1] - 4), 6.0, skin, outline=False)
    _disc(ctx, h[0], h[1] + 4, 4.5, skin, lw=1.2)
    sh = (42, 10); e = (56, 40); h = (38, -21)
    _seg(ctx, sh, e, 13, shade(sleeve, 0.8)); _seg(ctx, e, h, 11, shade(sleeve, 0.8))
    _seg(ctx, (e[0] - 6, e[1] - 2), (e[0] - 6, e[1] + 5), 1.1, shade(sleeve, 0.55), outline=False)
    _disc(ctx, h[0], h[1], 5.0, shade(skin, 0.9), lw=1.2)
    _seg(ctx, (-20, -6), (0, 12), 3.0, trim)
    _seg(ctx, (20, -6), (0, 12), 3.0, trim)
    for i, x in enumerate((-40, -20, 0, 20, 40)):
        _poly(ctx, [(x - 10, 96), (x, 102 - (i % 2) * 4), (x + 10, 96)], shade(cloth, 0.80), lw=1.0)
    _head(ctx, 0, -46, 0.95, kit, expr, mouth)


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    if expr not in EYE_H:
        expr = "neutral"
    if mouth not in VIS:
        mouth = "X"
    if view == "bust":
        _draw_bust(ctx, kit, expr, mouth)
    else:
        _draw_full(ctx, kit, anim, ph, expr, mouth)
