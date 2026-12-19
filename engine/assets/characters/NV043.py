# -*- coding: utf-8 -*-
"""NV043 - Phu gánh vải: dân phu gầy, áo nâu rách, nón lá, đòn gánh hai bó vải.
Cắt giấy 2D bằng cairo. Chỉ dùng math, pycairo và helper của engine.rig.
Quay mặt sang phải; 100 đơn vị = 1,8 m; gốc = điểm chạm đất (full) hoặc giữa ngực (bust)."""
import math
from engine.rig import _seg, _poly, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV043", "ten": "Phu gánh vải", "height": 1.0}

TAU = math.tau
CHAR_MAU = "#A0522D"          # màu nhân vật (vải trong bó)
POLE = (0.55, 0.40, 0.22)     # đòn gánh tre
ROPE = (0.30, 0.22, 0.12)
LIP = (0.70, 0.42, 0.34)      # môi sáng
MOUTH_IN = (0.24, 0.10, 0.08) # khoang miệng tối

EYE_H = {"neutral": 2.3, "angry": 1.4, "determined": 2.0, "sad": 2.0,
         "shout": 3.0, "smile": 1.0, "fear": 3.2}
BROW_D = {"neutral": 0.0, "angry": 3.4, "determined": 1.8, "sad": -2.8,
          "shout": -3.2, "smile": -0.6, "fear": -3.6}
CORNER = {"neutral": 0.0, "angry": 1.6, "determined": 0.4, "sad": 2.2,
          "shout": 0.0, "smile": -2.6, "fear": 0.6}
# viseme: (nửa rộng, độ mở trên, độ mở dưới)
VIS = {"X": (5.0, 0.35, 0.35), "A": (6.0, 3.2, 5.6), "E": (6.2, 1.8, 3.6),
       "I": (7.6, 0.7, 1.3), "O": (3.0, 2.8, 3.2), "U": (2.4, 2.0, 2.0),
       "F": (4.8, 0.5, 1.4)}


# ---------------------------------------------------------------- tiện ích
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
    """Hình thang dọc theo trục a->b, nửa rộng w1 ở a và w2 ở b."""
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
    """Đầu vẽ trong hệ r=26 (đơn vị gốc), mặt hướng phải. k: tỉ lệ hiển thị."""
    cloth, trim, skin, straw, _ = _cols(kit)
    dark = (0.12, 0.08, 0.06)
    ctx.save(); ctx.translate(cx, cy); ctx.scale(k, k)
    lw = lambda v: v / k
    # ánh sáng trên-trái: đĩa tối nền + đĩa sáng lệch về trái-trên
    _disc(ctx, 0, 0, 26, shade(skin, 0.80), lw(2.0))
    _disc(ctx, -2.5, -2.5, 23.5, skin, outline=False)
    # tóc sau gáy
    ctx.arc(0, 0, 24.3, math.radians(110), math.radians(250))
    ctx.set_line_width(lw(4.0)); _c(ctx, dark); ctx.stroke()
    _disc(ctx, -4, 3, 4.5, skin, lw(1.2))          # tai
    # hốc má gầy
    _seg(ctx, (6, 6), (12, 15), lw(2.6), shade(skin, 0.70), outline=False)
    # mắt có lòng trắng và đồng tử, lông mày đậm
    d = BROW_D.get(expr, 0.0)
    eh = EYE_H.get(expr, 2.3)
    for ex in (9.0, 16.0):
        _ell(ctx, ex, -3, 3.0, eh / 2 + 0.9, (0.96, 0.94, 0.88), lw=lw(0.8))
        _ell(ctx, ex + 0.4, -2.6, 1.7, eh / 2, dark, outline=False)
        _disc(ctx, ex + 0.9, -3 - eh / 2 + 0.2, 0.7, (1, 1, 1), outline=False)
        _seg(ctx, (ex - 4, -9 - 0.6 * d), (ex + 3.5, -9 + d), lw(2.4), dark, outline=False)
    # mũi
    _seg(ctx, (19, -1), (21.5, 6), lw(1.6), shade(skin, 0.6), outline=False)
    _seg(ctx, (17.5, 7.5), (21.5, 7.5), lw(1.2), shade(skin, 0.55), outline=False)
    _mouth(ctx, 14.0, 12.0, mouth, expr, lw)
    # nón lá: vương miện + vành + dải
    _poly(ctx, [(-15, -24), (15, -24), (0, -46)], straw, lw=lw(1.6))
    _seg(ctx, (-9, -36), (9, -36), lw(1.2), shade(straw, 0.8), outline=False)
    _ell(ctx, 0, -22, 31, 5.5, straw, lw=lw(1.6))
    _seg(ctx, (-14, -26), (14, -26), lw(2.4), trim, outline=False)
    ctx.restore()


def _mouth(ctx, cx, cy, vis, expr, lw):
    w, top, bot = VIS.get(vis, VIS["X"])
    corner = CORNER.get(expr, 0.0)
    if expr == "shout":
        top *= 1.5; bot *= 1.5
    if expr == "fear":
        w *= 1.15
    y0 = cy - corner

    def path():
        ctx.move_to(cx - w, y0)
        ctx.curve_to(cx - w * 0.35, y0 - 4 / 3 * top, cx + w * 0.35, y0 - 4 / 3 * top, cx + w, y0)
        ctx.curve_to(cx + w * 0.35, y0 + 4 / 3 * bot, cx - w * 0.35, y0 + 4 / 3 * bot, cx - w, y0)
        ctx.close_path()

    path()
    if top + bot > 1.2:
        if vis in ("O", "U"):      # môi chu ra: viền môi sáng quanh miệng
            _ell(ctx, cx, cy, w + 1.2, (top + bot) / 2 + 1.2, LIP, outline=False)
            path()
        _c(ctx, MOUTH_IN); ctx.fill_preserve()
        ctx.set_line_width(lw(1.0)); _c(ctx, LIP); ctx.stroke()
        if vis == "F":            # răng trên chạm môi dưới
            _poly(ctx, [(cx - w * 0.6, y0 - 0.4), (cx + w * 0.6, y0 - 0.4),
                        (cx + w * 0.6, y0 + 1.2), (cx - w * 0.6, y0 + 1.2)], (0.96, 0.95, 0.9), outline=False)
    else:                          # môi khép (m, b, p)
        _c(ctx, (0.50, 0.26, 0.20)); ctx.set_line_width(lw(1.8)); ctx.stroke()


# ---------------------------------------------------------------- tư thế
def _pose(anim, ph):
    s = math.sin(TAU * ph); c = math.cos(TAU * ph)
    p = dict(bob=0.0, stoop=14.0, legF=(0.0, 6.0), legB=(0.0, 6.0),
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
        p["stoop"] = 20 if run else 14
        p["sway"] = (26 if run else 12) * s
    elif anim == "attack":        # quét đòn gánh ngang trước người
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
    _ell(ctx, cx, cy, 12, 14, bund, rot=ra)
    for dy in (-6, 0, 6):
        _seg(ctx, (cx - 8, cy + dy), (cx + 8, cy + dy + 1), 1.2, shade(bund, 0.70), outline=False)
    _ell(ctx, cx - 4, cy - 5, 3.5, 4.5, mix(bund, (1, 1, 0.9), 0.35), outline=False)
    _poly(ctx, [(cx - 12, cy - 13), (cx + 12, cy - 13), (cx + 12, cy - 9), (cx - 12, cy - 9)], trim, lw=1.0)


def _leg(ctx, hip, lg, col):
    kn = _pt(hip, lg[0], 25)
    f = _pt(kn, lg[0] - lg[1], 24)
    _seg(ctx, hip, kn, 7.5, col); _seg(ctx, kn, f, 6.5, col)
    _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 8, f[1] - 2), (f[0] + 8, f[1] + 3), (f[0] - 3, f[1] + 3)],
          (0.15, 0.10, 0.07), lw=1.0)


def _arm(ctx, sh, hand, col, skin):
    m = mix(sh, hand, 0.5)
    e = (m[0], m[1] + 8)
    _seg(ctx, sh, e, 5.5, col); _seg(ctx, e, hand, 5.0, col)
    _disc(ctx, hand[0], hand[1], 3.2, skin, lw=1.0)


# ---------------------------------------------------------------- toàn thân
def _draw_full(ctx, kit, anim, ph, expr, mouth):
    p = _pose(anim, ph)
    cloth, trim, skin, straw, bund = _cols(kit)
    pants = shade(cloth, 0.62)
    ctx.save()
    # bóng đổ dưới chân: lệch nhẹ theo ánh sáng trên-trái (bóng đổ về phải)
    ctx.save(); ctx.translate(4, 0); ctx.scale(30, 4.5); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0.05, 0.03, 0.02, 0.28); ctx.fill()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0.0, -50.0 - p["bob"])
    st = p["stoop"]
    sh = _pt(hip, 180 - st, 32)
    head = _pt(sh, 180 - st * 0.5, 15)
    cpole = (sh[0] + 2, sh[1] - 4)
    th = math.radians(p["theta"])
    E1 = (cpole[0] + 32 * math.cos(th), cpole[1] + 32 * math.sin(th))   # đầu gần
    E2 = (cpole[0] - 32 * math.cos(th), cpole[1] - 32 * math.sin(th))   # đầu xa
    sw = p["sway"]

    _bundle(ctx, E2, -sw * 0.6, cloth, bund, trim)                     # bó xa (phía sau)
    _leg(ctx, hip, p["legB"], shade(pants, 0.85))
    _arm(ctx, sh, E2, shade(cloth, 0.75), shade(skin, 0.9))
    # thân gầy cúi, ánh sáng trái
    tor = _axis(hip, sh, 10.0, 8.0)
    _poly(ctx, tor, shade(cloth, 0.80))
    _poly(ctx, _axis((hip[0] - 3, hip[1]), (sh[0] - 3, sh[1]), 4.5, 3.5), cloth, outline=False)
    _poly(ctx, [(hip[0] + 4, hip[1] - 14), (hip[0] + 12, hip[1] - 12), (hip[0] + 8, hip[1] - 6)],
          shade(cloth, 0.6), outline=False)                              # miếng vá tối
    _seg(ctx, (sh[0] - 4, sh[1] + 2), (sh[0] + 5, sh[1] + 14), 1.4, shade(cloth, 0.55), outline=False)
    # vạt áo rách
    hx, hy = hip
    _poly(ctx, [(hx - 11, hy - 2), (hx + 11, hy - 2), (hx + 13, hy + 13), (hx + 6, hy + 9),
                (hx + 1, hy + 16), (hx - 5, hy + 10), (hx - 12, hy + 14)], shade(cloth, 0.9), lw=1.4)
    _seg(ctx, (hx - 11, hy - 1), (hx + 11, hy - 1), 2.5, trim, outline=False)
    _leg(ctx, hip, p["legF"], pants)
    # đòn gánh (qua vai) + bó gần
    _seg(ctx, E2, E1, 3.4, POLE)
    _bundle(ctx, E1, sw, cloth, bund, trim)
    _arm(ctx, sh, E1, cloth, skin)
    # đầu, cổ
    _seg(ctx, sh, head, 4.0, shade(skin, 0.85))
    _head(ctx, head[0], head[1], 9.5 / 26.0, kit, expr, mouth)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _draw_bust(ctx, kit, expr, mouth):
    cloth, trim, skin, straw, bund = _cols(kit)
    dark_cloth = shade(cloth, 0.85)
    # đòn gánh sau vai, hai dây xuống (hai bó nằm ngoài khung một phần)
    for ex, ey, a in ((-56, -26, -10), (56, -14, 8)):
        _bundle(ctx, (ex, ey), a, cloth, bund, trim)
    _seg(ctx, (-60, -28), (60, -14), 4.0, POLE)
    _poly(ctx, [(-8, -26), (8, -26), (9, -4), (-9, -4)], skin, lw=1.5)   # cổ
    tor = [(-40, -6), (40, -6), (50, 96), (-50, 96)]
    _poly(ctx, tor, shade(cloth, 0.82))
    _poly(ctx, [(-40, -6), (-16, -6), (-22, 96), (-50, 96)], cloth, outline=False)   # sáng bên trái
    _poly(ctx, [(-44, -6), (-36, -6), (-40, 40), (-46, 40)], shade(cloth, 0.7), outline=False)  # bóng vai
    # hai cánh tay: vai -> khuỷu -> cổ tay, tay áo rách lộ da ở cổ tay phải
    for sx, s2 in ((-44, -1), (44, 1)):
        sh = (sx, 8); e = (sx + s2 * 6, 50); h = (sx + s2 * 2, 84)
        _seg(ctx, sh, e, 11, dark_cloth); _seg(ctx, e, h, 10, dark_cloth)
        _disc(ctx, h[0], h[1], 4.2, skin, lw=1.2)
    _poly(ctx, [(16, 28), (26, 34), (22, 40), (31, 46), (14, 46)], skin, lw=1.2)    # tay áo rách lộ da
    _poly(ctx, [(-20, 30), (-12, 36), (-22, 42)], shade(cloth, 0.6), outline=False)  # vết vá
    for i, x in enumerate((-50, -30, -10, 10, 30, 50)):                    # mép rách đáy khung
        _poly(ctx, [(x - 9, 96), (x, 103 - (i % 2) * 5), (x + 9, 96)], shade(cloth, 0.82), lw=1.2)
    _seg(ctx, (-20, -6), (0, 10), 3.0, trim)
    _seg(ctx, (20, -6), (0, 10), 3.0, trim)
    _head(ctx, 0, -42, 0.92, kit, expr, mouth)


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
