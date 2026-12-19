# -*- coding: utf-8 -*-
"""NV016 Lê Chân - nữ tướng vùng biển, khởi nghĩa năm 40–41 (Thần tích).
Cutout 2D bằng cairo. Gốc = điểm chạm đất (full) hoặc giữa ngực (bust).
Ánh sáng: một nguồn từ trên-trái, mặt tối đổ về phải."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV016", "ten": "Lê Chân", "height": 1.0}

TAU = math.tau
CHAR_COL = hex2rgb("#16A085")
HAIR = (0.08, 0.06, 0.05)
IRON = (0.78, 0.78, 0.80)
WOOD = (0.35, 0.22, 0.12)
BLUSH = (0.90, 0.45, 0.40)
GOLD = (0.95, 0.80, 0.30)
LIP = (0.62, 0.22, 0.20)

# Biểu cảm: lông mày, độ nghiêng, độ mở mắt, độ cong miệng, mở miệng tối thiểu, cỡ mắt, má hồng
EXPR = {
    "neutral":    dict(brow=0.0,  tilt=0.0,  eye=1.00, curve=0.0,  open=0.00, big=1.35, blush=0.0),
    "angry":      dict(brow=1.6,  tilt=3.2,  eye=0.55, curve=-1.8, open=0.00, big=1.35, blush=0.0),
    "determined": dict(brow=0.6,  tilt=1.6,  eye=0.70, curve=0.2,  open=0.00, big=1.35, blush=0.0),
    "sad":        dict(brow=-1.6, tilt=-2.8, eye=0.80, curve=-2.6, open=0.00, big=1.35, blush=0.0),
    "shout":      dict(brow=-1.6, tilt=0.6,  eye=1.00, curve=0.0,  open=0.95, big=1.45, blush=0.0),
    "smile":      dict(brow=-0.4, tilt=-0.2, eye=0.40, curve=2.6,  open=0.18, big=1.30, blush=1.6),
    "fear":       dict(brow=-2.6, tilt=-1.6, eye=1.00, curve=-0.8, open=0.55, big=1.6,  blush=0.0),
}

# Khẩu hình tiếng Việt: (độ mở, nửa rộng miệng, tròn môi, có răng trên)
MOUTH = {
    "X": (0.00, 3.0, False, False),
    "A": (1.80, 3.4, False, False),
    "E": (0.90, 3.9, False, False),
    "I": (0.30, 4.3, False, False),
    "O": (1.20, 2.2, True,  False),
    "U": (0.50, 1.7, True,  False),
    "F": (0.25, 3.2, False, True),
}
MS = 1.35   # hệ số phóng to khẩu hình cho dễ đọc ở cỡ nhỏ


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _limb(ctx, a, b, w, col):
    _seg(ctx, (a[0] + 1.8, a[1] + 0.5), (b[0] + 1.8, b[1] + 0.5), w, shade(col, 0.55))
    _seg(ctx, a, b, w, col)
    _seg(ctx, (a[0] - w * 0.2, a[1] - w * 0.2), (b[0] - w * 0.2, b[1] - w * 0.2), w * 0.22,
         shade(col, 1.25), outline=False)


def _lit_poly(ctx, pts, col, lw=2.0):
    off = [(x + 1.8, y + 0.8) for x, y in pts]
    _poly(ctx, off, shade(col, 0.55), lw=lw)
    _poly(ctx, pts, col, lw=lw)


def _ground(ctx):
    """Bóng dưới chân: lệch phải, lõi đậm."""
    ctx.save(); ctx.translate(6, 0); ctx.scale(1.0, 0.14); ctx.arc(-4, 0, 48, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.22); ctx.fill()
    ctx.save(); ctx.translate(2, 0); ctx.scale(1.0, 0.10); ctx.arc(-4, 0, 30, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.18); ctx.fill()


# ---------------------------------------------------------------- đầu / mặt
def _head(ctx, kit, expr="neutral", mouth="X", blink=False, lw=0.9):
    """Đầu quanh gốc (0,0), r = 9.5, mặt hướng phải."""
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    E = EXPR.get(expr, EXPR["neutral"])

    # búi tóc, trâm vàng, dải buộc đỏ
    _circle(ctx, -5.0, -12.0, 4.4, HAIR, lw=lw)
    _circle(ctx, -6.2, -13.4, 1.2, (0.30, 0.26, 0.24), outline=False)
    _seg(ctx, (-6.4, -9.2), (-2.6, -10.8), 2.0, trim, outline=False)
    _seg(ctx, (-7.5, -15.6), (-3.2, -17.2), 0.9, GOLD, outline=False)   # trâm

    # đầu: tối bên phải, sáng bên trái
    _circle(ctx, 1.2, 0.4, 9.5, shade(skin, 0.6), outline=False)
    _circle(ctx, 0, 0, 9.5, skin, lw=lw)
    _circle(ctx, -3.5, -3.5, 3.0, mix(skin, (1, 1, 0.9), 0.25), outline=False)   # điểm sáng trán
    _circle(ctx, 3.5, 6.0, 4.0, shade(skin, 0.8), outline=False)
    if E["blush"] > 0:
        _circle(ctx, 6.2, 2.6, 2.4, mix(skin, BLUSH, 0.75 * min(1.0, E["blush"])), outline=False)

    # tai + hoa tai vàng
    _circle(ctx, -1.2, 0.9, 1.8, shade(skin, 0.8), lw=lw * 0.8)
    _circle(ctx, -1.2, 3.0, 0.8, GOLD, outline=False)

    # tóc phủ trán: mép lượn, có hai sợi tóc mai
    ctx.new_path()
    ctx.arc(0, 0, 9.8, math.pi, math.pi * 1.97)
    ctx.line_to(4.8, -4.6)
    ctx.curve_to(2.4, -2.2, 0.6, -5.2, -2.0, -4.0)
    ctx.curve_to(-4.6, -2.6, -6.6, -2.0, -9.4, -0.4)
    ctx.close_path()
    _c(ctx, HAIR); ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    _seg(ctx, (-8.0, -1.4), (-8.8, 2.6), 0.9, HAIR, outline=False)

    # mắt: mi trên dày, lòng trắng nhỏ, mí dưới
    ex, ey = 4.0, -1.4
    eo = 0.06 if blink else E["eye"]
    big = E["big"]
    ctx.save(); ctx.translate(ex, ey); ctx.scale(1.0 * big, max(0.12, eo) * big)
    ctx.arc(0, 0, 1.35, 0, TAU); ctx.restore()
    _c(ctx, HAIR); ctx.fill()
    if eo > 0.5 and not blink:
        _circle(ctx, ex + 0.5, ey - 0.6, 0.5, (1, 1, 1), outline=False)
    droop = max(0.0, E["tilt"]) * 0.2 if expr != "sad" else -0.5
    _seg(ctx, (ex - 2.0, ey - 1.3 + droop * 0.3), (ex + 2.0, ey - 1.4 + droop), 1.2, HAIR, outline=False)
    _seg(ctx, (ex - 1.4, ey + 1.5), (ex + 1.4, ey + 1.5), 0.5, shade(skin, 0.6), outline=False)
    _seg(ctx, (ex + 1.8, ey - 1.2 + droop), (ex + 3.2, ey - 2.2 + droop), 0.7, HAIR, outline=False)

    # lông mày dày, đầu trong theo tilt
    base = ey - 3.0 + E["brow"]
    bw = 1.5 if abs(E["tilt"]) > 1.0 else 1.2
    _seg(ctx, (ex - 2.6, base - E["tilt"] * 0.5), (ex + 2.6, base + E["tilt"] * 0.7), bw, HAIR, outline=False)

    # mũi
    dk = shade(skin, 0.55)
    _seg(ctx, (7.6, -0.8), (9.4, 1.4), 0.9, dk, outline=False)
    _seg(ctx, (9.4, 1.4), (7.9, 2.1), 0.9, dk, outline=False)

    # miệng: khẩu hình (viseme) + biểu cảm, phóng to MS
    o, w, rnd, teeth = MOUTH.get(mouth, MOUTH["X"])
    w *= MS
    o = max(o, E["open"])
    cur = E["curve"]
    mx, my = 5.6, 4.6
    cy = my - cur * 0.5
    mcol = (0.30, 0.08, 0.07)
    if rnd and o > 0.0:
        ctx.save(); ctx.translate(mx, cy); ctx.scale(w, max(0.8, o * 2.0))
        ctx.arc(0, 0, 1.0, 0, TAU); ctx.restore()
        _c(ctx, mcol); ctx.fill_preserve(); ctx.set_line_width(0.5); _c(ctx, OUTLINE); ctx.stroke()
    elif o < 0.06:
        # môi khép (m, b, p): hai môi, môi dưới đầy
        _seg(ctx, (mx - w, cy + 0.2), (mx + w, cy - cur * 0.4), 1.6, LIP, outline=False)
        _seg(ctx, (mx - w + 0.6, cy + 1.4), (mx + w - 0.6, cy + 1.4), 0.9, shade(LIP, 0.8), outline=False)
    else:
        top = cy - o * 0.8
        bot = cy + o * 1.9 + 0.3
        _poly(ctx, [(mx - w, cy), (mx, top), (mx + w, cy), (mx, bot)], mcol, lw=0.5)
        if teeth:
            _poly(ctx, [(mx - w + 0.6, top + 0.2), (mx + w - 0.6, top + 0.2),
                        (mx + w - 0.6, top + 1.2), (mx - w + 0.6, top + 1.2)],
                  (0.97, 0.95, 0.90), outline=False)
        elif o > 0.6:
            _circle(ctx, mx, bot - 0.8, 1.0, (0.85, 0.42, 0.42), outline=False)
    _seg(ctx, (mx - w - 0.3, cy), (mx + w + 0.3, cy), 0.7, OUTLINE, outline=False)


# ---------------------------------------------------------------- vũ khí: đao
def _dao(ctx, hand, ang, kit):
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    grip = (hand[0] - d[0] * 7, hand[1] - d[1] * 7)
    _seg(ctx, grip, hand, 2.6, WOOD)
    _seg(ctx, (hand[0] + n[0] * 5, hand[1] + n[1] * 5), (hand[0] - n[0] * 5, hand[1] - n[1] * 5), 2.2, trim)
    tip = (hand[0] + d[0] * 58, hand[1] + d[1] * 58)
    mid = (hand[0] + d[0] * 30 + n[0] * 2.5, hand[1] + d[1] * 30 + n[1] * 2.5)
    ctx.move_to(*hand)
    ctx.curve_to(mid[0], mid[1], mid[0], mid[1], *tip)
    ctx.set_line_cap(1); ctx.set_line_width(5.2); _c(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(3.2); _c(ctx, IRON); ctx.stroke()
    ctx.move_to(hand[0] + n[0] * 1.2, hand[1] + n[1] * 1.2)
    ctx.curve_to(mid[0] + n[0] * 1.2, mid[1] + n[1] * 1.2, mid[0] + n[0] * 1.2, mid[1] + n[1] * 1.2,
                 tip[0] + n[0] * 0.8, tip[1] + n[1] * 0.8)
    ctx.set_line_width(0.8); _c(ctx, (0.95, 0.95, 1.0)); ctx.stroke()


# ---------------------------------------------------------------- thân (full)
def _body(ctx, kit, p, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    armor = hex2rgb(kit.get("mau_giap", "#6D4C41"))
    sash = hex2rgb(kit.get("mau_co", "#C62828"))
    cloth = hex2rgb(kit.get("mau_ao", "#8D4925"))
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    pants = shade(cloth, 0.6)
    robe = CHAR_COL

    hip = (0, -50 - p["bob"]) if not p["sit"] else (0, -28)
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    nrm = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, col, wrap):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _limb(ctx, hip, k, 9, col)
        _limb(ctx, k, f, 8, col)
        if wrap:
            m = mix(k, f, 0.35)
            _seg(ctx, (m[0] - 4, m[1]), (m[0] + 4, m[1]), 3, shade(cloth, 1.1), outline=False)
        _poly(ctx, [(f[0] - 4, f[1] - 3), (f[0] + 10, f[1] - 2), (f[0] + 10, f[1] + 3), (f[0] - 4, f[1] + 3)],
              (0.15, 0.10, 0.07), lw=1)

    def arm(a, col, sleeve=False):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _limb(ctx, sh, e, 7, col)
        _limb(ctx, e, h, 6, col)
        if sleeve:
            m = mix(e, h, 0.8)
            _seg(ctx, (m[0] - 3, m[1]), (m[0] + 3, m[1]), 2.5, trim, outline=False)
        _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
        return h, a[0] + a[1]

    hB, aB = arm(p["armB"], shade(robe, 0.8), True)
    _dao(ctx, hB, aB, kit)
    leg(p["legB"], shade(pants, 0.85), True)

    # thân áo xanh
    torso = [(hip[0] - 11 * nrm[0], hip[1] - 11 * nrm[1]), (hip[0] + 11 * nrm[0], hip[1] + 11 * nrm[1]),
             (sh[0] + 9 * nrm[0], sh[1] + 9 * nrm[1]), (sh[0] - 9 * nrm[0], sh[1] - 9 * nrm[1])]
    _lit_poly(ctx, torso, robe)
    # viền tối bên phải thân (khối đổ bóng)
    _seg(ctx, (hip[0] + 9 * nrm[0], hip[1] + 9 * nrm[1] - 2), (sh[0] + 7 * nrm[0], sh[1] + 7 * nrm[1]),
         2.0, shade(robe, 0.55), outline=False)
    # vai giáp hai bên vai
    for side in (-1, 1):
        cx = sh[0] + side * 7 * nrm[0]; cy = sh[1] + side * 7 * nrm[1] - 1
        _poly(ctx, [(cx - 5, cy - 2), (cx + 5, cy - 2), (cx + 4, cy + 4), (cx - 4, cy + 4)], armor, lw=1.2)
        _seg(ctx, (cx - 3, cy), (cx + 3, cy), 0.8, shade(armor, 1.3), outline=False)
    _seg(ctx, (sh[0] - 8 * nrm[0], sh[1] - 8 * nrm[1]), (sh[0] + 8 * nrm[0], sh[1] + 8 * nrm[1]), 1.8, trim, outline=False)
    # giáp ngực có đinh tán
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 9 * nrm[0] - 3 * nrm[1], mid[1] - 9 * nrm[1] + 3 * nrm[0]),
            (mid[0] + 9 * nrm[0] - 3 * nrm[1], mid[1] + 9 * nrm[1] + 3 * nrm[0]),
            (sh[0] + 8 * nrm[0] + 1.5 * nrm[1], sh[1] + 8 * nrm[1]), (sh[0] - 8 * nrm[0], sh[1] - 8 * nrm[1])]
    _poly(ctx, vest, armor, lw=1.4)
    _seg(ctx, mix(vest[0], vest[3], 0.5), mix(vest[1], vest[2], 0.5), 0.9, shade(armor, 0.7), outline=False)
    for t in (0.25, 0.75):
        _circle(ctx, *mix(mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 0.5), 0.8, GOLD, outline=False)
    # dây lưng đỏ + nút thắt
    _seg(ctx, (hip[0] - 12, hip[1] - 3), (hip[0] + 12, hip[1] - 3), 3.5, sash, outline=False)
    _circle(ctx, hip[0] + 10, hip[1] - 1, 1.6, GOLD, outline=False)
    # váy áo dài đến gối
    _lit_poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2),
                    (hip[0] + 15, hip[1] + 16), (hip[0] - 15, hip[1] + 16)], shade(robe, 0.95), lw=1.5)
    _seg(ctx, (hip[0] - 15, hip[1] + 15), (hip[0] + 15, hip[1] + 15), 1.6, shade(robe, 0.6), outline=False)
    leg(p["legF"], pants, True)

    # cổ + đầu
    _lit_poly(ctx, [(sh[0] - 3, sh[1] - 2), (sh[0] + 3, sh[1] - 2), (sh[0] + 3, sh[1] - 9), (sh[0] - 3, sh[1] - 9)],
              shade(skin, 0.9), lw=1)
    ctx.save(); ctx.translate(*head); _head(ctx, kit, expr, mouth, blink=False); ctx.restore()

    arm(p["armF"], robe, True)


def _draw_full(ctx, kit, anim, ph, expr, mouth):
    p = pose(anim, ph, "slash")
    _ground(ctx)
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    _body(ctx, kit, p, ph, expr, mouth)


# ---------------------------------------------------------------- cận cảnh
def _draw_bust(ctx, kit, ph, expr, mouth):
    armor = hex2rgb(kit.get("mau_giap", "#6D4C41"))
    sash = hex2rgb(kit.get("mau_co", "#C62828"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    s = math.sin(TAU * ph)
    breath = 1.2 * s
    blink = 0.92 < ph < 0.96

    # cổ nối đầu với thân
    _lit_poly(ctx, [(-7, -22 + breath), (7, -22 + breath), (6, -34), (-6, -34)], shade(skin, 0.95), lw=1.2)
    robe_pts = [(-48, 40), (-46, 6), (-36, -14 + breath), (-14, -24 + breath),
                (10, -24 + breath), (30, -14 + breath), (44, 6), (48, 40)]
    _lit_poly(ctx, robe_pts, CHAR_COL)
    _seg(ctx, (30, -12 + breath), (44, 6), 3.0, shade(CHAR_COL, 0.55), outline=False)
    # vai giáp
    for side in (-1, 1):
        _poly(ctx, [(side * 30 - 9, -14 + breath), (side * 30 + 9, -14 + breath),
                    (side * 30 + 7, -4 + breath), (side * 30 - 7, -4 + breath)], armor, lw=1.4)
    _seg(ctx, (-16, -22 + breath), (-4, 2), 2.2, trim, outline=False)
    _seg(ctx, (16, -22 + breath), (4, 2), 2.2, trim, outline=False)
    _poly(ctx, [(-15, -18 + breath), (15, -18 + breath), (12, 16), (-12, 16)], armor, lw=1.6)
    _seg(ctx, (-12, 0), (12, 0), 1.0, shade(armor, 0.7), outline=False)
    for t in (-8, 8):
        _circle(ctx, t, -4, 0.9, GOLD, outline=False)
    _seg(ctx, (-22, 22), (22, 22), 4.0, sash, outline=False)

    ctx.save()
    ctx.translate(0, -50 + breath * 0.3)
    ctx.scale(2.6, 2.6)
    _head(ctx, kit, expr, mouth, blink=blink, lw=0.8)
    ctx.restore()


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc chạm đất, quay mặt phải, 100 đơn vị = 1,8 m.
    anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
    expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X (m,b,p) | A (a,ă,â) | E (e,ê) | I (i,y) | O (o,ô,ơ) | U (u,ư) | F (ph,v)."""
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in MOUTH:
        mouth = "X"
    ctx.save()
    if view == "bust":
        _draw_bust(ctx, kit, ph % 1.0, expr, mouth)
    else:
        _draw_full(ctx, kit, anim, ph % 1.0, expr, mouth)
    ctx.restore()
