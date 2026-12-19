# -*- coding: utf-8 -*-
"""NV043 - Phu gánh vải: dân phu gầy, áo nâu rách, nón lá, đòn gánh hai bó vải.
Cắt giấy 2D bằng cairo. Chỉ dùng math, pycairo và helper của engine.rig.
Quay mặt sang phải; 100 đơn vị = 1,8 m; gốc = điểm chạm đất (full) hoặc giữa ngực (bust).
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

EYE_H = {"neutral": 3.4, "angry": 2.0, "determined": 2.8, "sad": 3.0,
         "shout": 4.2, "smile": 1.6, "fear": 4.4}
# độ dốc lông mày: (đầu trong, đầu ngoài); âm = cao hơn
BROW = {"neutral": (0.0, 0.0), "angry": (3.5, -1.5), "determined": (1.8, 0.0),
        "sad": (-3.0, 0.0), "shout": (-2.5, -3.0), "smile": (-0.5, -0.5),
        "fear": (-3.5, -3.5)}
CORNER = {"neutral": 0.0, "angry": 1.6, "determined": 0.4, "sad": 2.6,
          "shout": 0.0, "smile": -2.8, "fear": 0.6}
# viseme: (nửa rộng, độ mở trên, độ mở dưới)
VIS = {"X": (4.6, 0.35, 0.35), "A": (5.6, 3.4, 5.4), "E": (5.8, 2.0, 3.6),
       "I": (6.4, 0.8, 1.4), "O": (3.2, 3.0, 3.2), "U": (2.6, 2.3, 2.3),
       "F": (4.8, 0.6, 1.5)}
MOUTH_CX = 12.5      # khẩu hình lùi vào trong má, không chạm viền mặt
MOUTH_CY = 12.0
MOUTH_MAXW = 6.0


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


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=1.8, rot=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb)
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
    bund = hex2rgb(CHAR_MAU)
    return cloth, trim, skin, straw, bund


# ---------------------------------------------------------------- đầu, mặt
def _head(ctx, cx, cy, k, kit, expr, mouth):
    """Đầu trong hệ r=26, mặt hướng phải. Ánh sáng từ trên-trái: nửa phải tối."""
    cloth, trim, skin, straw, _ = _cols(kit)
    ctx.save(); ctx.translate(cx, cy); ctx.scale(k, k)
    lw = lambda v: v / k
    _disc(ctx, 0, 0, 26, shade(skin, 0.80), lw(2.0))           # viền tối
    _disc(ctx, -2.5, -2.5, 23.5, skin, outline=False)          # mặt sáng trên-trái
    # mảng tối đổ khối bên phải (terminator)
    ctx.arc(0, 0, 23.5, math.radians(-40), math.radians(60))
    ctx.line_to(6, 0); ctx.close_path()
    _c(ctx, shade(skin, 0.84)); ctx.fill()
    ctx.arc(0, 0, 24.3, math.radians(110), math.radians(250))  # tóc sau gáy
    ctx.set_line_width(lw(4.0)); _c(ctx, DARK); ctx.stroke()
    _disc(ctx, -4, 3, 4.5, skin, lw(1.2))                      # tai
    _seg(ctx, (5, 5), (11, 14), lw(2.4), shade(skin, 0.72), outline=False)   # nếp má
    _seg(ctx, (17, 2), (19, 9), lw(1.2), shade(skin, 0.70), outline=False)   # nếp mũi-má
    eh = EYE_H.get(expr, 3.4)
    bl, br = BROW.get(expr, (0.0, 0.0))
    for ex in (9.0, 16.0):
        _ell(ctx, ex, -3, 3.8, eh / 2 + 1.0, (0.97, 0.95, 0.90), lw=lw(1.0))  # lòng trắng
        _ell(ctx, ex + 0.5, -2.6, 2.3, eh / 2 + 0.2, DARK, outline=False)     # đồng tử
        _disc(ctx, ex + 1.2, -3 - eh / 2 + 0.4, 0.9, (1, 1, 1), outline=False)
        _seg(ctx, (ex, -3 - eh / 2 - 0.6), (ex + 4.4, -3 - eh / 2 - 0.4), lw(0.9), DARK, outline=False)  # mí trên
        _seg(ctx, (ex - 2.5, -3 + eh / 2 + 1.2), (ex + 2.5, -3 + eh / 2 + 1.2), lw(0.7), shade(skin, 0.6), outline=False)  # mí dưới
        _seg(ctx, (ex - 4.5, -10 + bl), (ex + 4.0, -10 + br), lw(3.2), DARK, outline=False)  # lông mày
    _seg(ctx, (19, -1), (21.5, 6), lw(1.6), shade(skin, 0.6), outline=False)   # mũi
    _seg(ctx, (17.5, 7.5), (21.5, 7.5), lw(1.2), shade(skin, 0.55), outline=False)
    if expr in ("angry", "determined", "shout"):   # trán nhíu
        for yy in (-16, -14):
            _seg(ctx, (2, yy), (12, yy + 0.4), lw(0.8), shade(skin, 0.65), outline=False)
    _mouth(ctx, MOUTH_CX, MOUTH_CY, mouth, expr, lw)
    _poly(ctx, [(-15, -24), (15, -24), (0, -46)], straw, lw=lw(1.6))          # nón lá
    _seg(ctx, (-9, -36), (9, -36), lw(1.2), shade(straw, 0.8), outline=False)
    _ell(ctx, 0, -22, 31, 5.5, straw, lw=lw(1.6))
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
        if vis in ("O", "U"):      # môi chu ra
            _ell(ctx, cx, cy, w + 1.2, (top + bot) / 2 + 1.2, LIP, outline=False)
            path()
        _c(ctx, MOUTH_IN); ctx.fill_preserve()
        ctx.set_line_width(lw(1.6)); _c(ctx, DARK); ctx.stroke()
        if vis == "F":             # hàm răng trên
            _poly(ctx, [(cx - w * 0.6, y0 - 0.4), (cx + w * 0.6, y0 - 0.4),
                        (cx + w * 0.6, y0 + 1.2), (cx - w * 0.6, y0 + 1.2)], (0.96, 0.95, 0.9), outline=False)
    else:                          # môi khép (m, b, p)
        _c(ctx, DARK); ctx.set_line_width(lw(2.0)); ctx.move_to(cx - w, y0); ctx.line_to(cx + w, y0); ctx.stroke()


# ---------------------------------------------------------------- tư thế
def _pose(anim, ph):
    s = math.sin(TAU * ph); c = math.cos(TAU * ph)
    p = dict(bob=0.0, stoop=16.0, legF=(0.0, 6.0), legB=(0.0, 6.0),
             sway=0.0, theta=-18.0, rot=0.0)
    if anim == "idle":
        p["bob"] = 0.7 * s; p["sway"] = 4 * s
    elif anim in ("walk", "run"):
        run = anim == "run"
        amp = 38 if run else 22
        kn = 30 if run else 14
        p["legF"] = (amp * s, kn * max(0.0, -c) + 4)
        p["legB"] = (-amp * s, kn * max(0.0, c) + 4)
        p["bob"] = (4.5 if run else 2.2) * abs(s)
        p["stoop"] = 22 if run else 16
        p["sway"] = (26 if run else 12) * s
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


def _bundle(ctx, E, a, cloth, bund, trim):
    """Dây treo + bó vải tại đầu đòn gánh E; a = độ nghiêng dây."""
    ra = math.radians(a)
    cx, cy = E[0] + 34 * math.sin(ra), E[1] + 34 * math.cos(ra)
    top = (cx - 12 * math.sin(ra), cy - 12 * math.cos(ra))
    _seg(ctx, E, top, 1.6, ROPE, outline=False)
    _ell(ctx, cx, cy, 12, 14, shade(bund, 0.85), rot=ra)          # bóng bó vải
    _ell(ctx, cx + 2, cy, 9.5, 12, bund, outline=False, rot=ra)   # khối chính
    for dy in (-6, 0, 6):
        _seg(ctx, (cx - 8, cy + dy), (cx + 8, cy + dy + 1), 1.2, shade(bund, 0.65), outline=False)
    _ell(ctx, cx - 4, cy - 5, 3.5, 4.5, mix(bund, (1, 1, 0.9), 0.35), outline=False)   # rim sáng
    _poly(ctx, [(cx - 12, cy - 13), (cx + 12, cy - 13), (cx + 12, cy - 9), (cx - 12, cy - 9)], trim, lw=1.0)


def _leg(ctx, hip, lg, col):
    kn = _pt(hip, lg[0], 25)
    f = _pt(kn, lg[0] - lg[1], 24)
    _seg(ctx, hip, kn, 8.5, col); _seg(ctx, kn, f, 7.0, col)
    _seg(ctx, (kn[0] - 1, kn[1] - 3), (kn[0] + 1, kn[1] + 2), 1.0, shade(col, 0.75), outline=False)  # khớp gối
    _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 8, f[1] - 2), (f[0] + 8, f[1] + 3), (f[0] - 3, f[1] + 3)],
          (0.15, 0.10, 0.07), lw=1.0)


def _arm(ctx, sh, hand, col, skin):
    m = mix(sh, hand, 0.5)
    e = (m[0], m[1] + 8)
    _seg(ctx, sh, e, 6.0, col); _seg(ctx, e, hand, 5.4, col)
    _seg(ctx, (e[0] + 1, e[1] - 2), (e[0] + 1, e[1] + 3), 1.0, shade(col, 0.7), outline=False)  # nếp khuỷu
    _disc(ctx, hand[0], hand[1], 3.6, skin, lw=1.0)                 # nắm tay
    _seg(ctx, (hand[0] - 2, hand[1] + 1), (hand[0] + 2, hand[1] + 1), 0.9, shade(skin, 0.6), outline=False)


# ---------------------------------------------------------------- toàn thân
def _draw_full(ctx, kit, anim, ph, expr, mouth):
    p = _pose(anim, ph)
    cloth, trim, skin, straw, bund = _cols(kit)
    pants = shade(cloth, 0.62)
    ctx.save()
    ctx.save(); ctx.translate(4, 0); ctx.scale(30, 4.5); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0.05, 0.03, 0.02, 0.28); ctx.fill()        # bóng đổ dưới chân
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0.0, -50.0 - p["bob"])
    st = p["stoop"]
    sh = _pt(hip, 180 - st, 32)
    head = _pt(sh, 180 - st * 0.6, 17)
    cpole = (sh[0] + 4, sh[1] - 5)
    th = math.radians(p["theta"])
    E1 = (cpole[0] + 32 * math.cos(th), cpole[1] + 32 * math.sin(th))
    E2 = (cpole[0] - 32 * math.cos(th), cpole[1] - 32 * math.sin(th))
    sw = p["sway"]

    _bundle(ctx, E2, -sw * 0.6, cloth, bund, trim)
    _leg(ctx, hip, p["legB"], shade(pants, 0.85))
    _arm(ctx, sh, E2, shade(cloth, 0.72), shade(skin, 0.85))
    tor = _axis(hip, sh, 10.5, 9.0)
    _poly(ctx, tor, shade(cloth, 0.78))
    _poly(ctx, _axis((hip[0] - 3, hip[1]), (sh[0] - 3, sh[1]), 4.5, 3.5), cloth, outline=False)  # khối sáng
    _poly(ctx, _axis((hip[0] + 5, hip[1]), (sh[0] + 5, sh[1]), 3.5, 3.0), shade(cloth, 0.62), outline=False)  # tối phải
    _seg(ctx, (sh[0] - 6, sh[1] + 3), (hip[0] - 8, hip[1] - 4), 1.6, LIGHT_RIM, outline=False)  # rim sáng
    _poly(ctx, [(hip[0] + 4, hip[1] - 14), (hip[0] + 12, hip[1] - 12), (hip[0] + 8, hip[1] - 6)],
          shade(cloth, 0.55), outline=False)                       # vết vá
    hx, hy = hip
    _poly(ctx, [(hx - 11, hy - 2), (hx + 11, hy - 2), (hx + 13, hy + 13), (hx + 6, hy + 9),
                (hx + 1, hy + 16), (hx - 5, hy + 10), (hx - 12, hy + 14)], shade(cloth, 0.9), lw=1.4)
    _seg(ctx, (hx - 11, hy - 1), (hx + 11, hy - 1), 2.5, trim, outline=False)
    _leg(ctx, hip, p["legF"], pants)
    _seg(ctx, E2, E1, 3.4, POLE)
    _bundle(ctx, E1, sw, cloth, bund, trim)
    _arm(ctx, sh, E1, cloth, skin)
    _seg(ctx, sh, head, 5.0, shade(skin, 0.85))                    # cổ
    _head(ctx, head[0], head[1], 10.5 / 26.0, kit, expr, mouth)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _draw_bust(ctx, kit, expr, mouth):
    cloth, trim, skin, straw, bund = _cols(kit)
    sleeve = shade(cloth, 0.86)
    for ex, ey, a in ((-66, -30, -10), (66, -18, 8)):
        _bundle(ctx, (ex, ey), a, cloth, bund, trim)
    _seg(ctx, (-62, -32), (62, -18), 4.0, POLE)
    _poly(ctx, [(-9, -30), (9, -30), (10, -4), (-10, -4)], shade(skin, 0.88), lw=1.5)   # cổ
    tor = [(-30, -6), (-44, 6), (-50, 40), (-50, 96), (50, 96), (50, 40), (44, 6), (30, -6)]
    _poly(ctx, tor, shade(cloth, 0.80))
    _poly(ctx, [(-30, -6), (-12, -6), (-20, 96), (-50, 96), (-50, 40), (-44, 6)], cloth, outline=False)  # sáng trái
    _poly(ctx, [(16, -6), (30, -6), (50, 40), (50, 96), (26, 96)], shade(cloth, 0.62), outline=False)    # tối phải
    _poly(ctx, [(-44, 6), (-34, 2), (-30, 30), (-40, 40)], shade(cloth, 0.7), outline=False)            # bóng vai
    _poly(ctx, [(-20, 30), (-12, 36), (-22, 42)], shade(cloth, 0.55), outline=False)                    # vết vá
    for sx, s2 in ((-42, -1), (42, 1)):                                                                  # tay có khớp
        sh = (sx, 10); e = (sx + s2 * 8, 52); h = (sx + s2 * 4, 84)
        _seg(ctx, sh, e, 13, sleeve); _seg(ctx, e, h, 12, sleeve)
        _seg(ctx, (e[0] - s2 * 5, e[1] - 2), (e[0] - s2 * 5, e[1] + 4), 1.1, shade(sleeve, 0.65), outline=False)
        _seg(ctx, (h[0] - 4, h[1] - 4), (h[0] + 4, h[1] - 4), 6.0, skin, outline=False)  # cổ tay lộ da
        _disc(ctx, h[0], h[1] + 4, 4.5, skin, lw=1.2)
    _seg(ctx, (-20, -6), (0, 12), 3.0, trim)
    _seg(ctx, (20, -6), (0, 12), 3.0, trim)
    for i, x in enumerate((-40, -20, 0, 20, 40)):                                                        # mép rách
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
