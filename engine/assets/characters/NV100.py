# -*- coding: utf-8 -*-
"""Dã Tượng (NV100) - tướng luyện voi nhà Trần, năm 1288.
Vẽ cutout bằng cairo. Gốc = điểm chạm đất (view full) hoặc giữa ngực (view bust).
Ánh sáng: nguồn chính trên-trái; mảng tối bên phải và dưới; bóng đổ dưới chân."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV100", "ten": "Dã Tượng", "height": 1.0}
TAU = math.tau
MAU = "#6E2C00"
IRON = (0.75, 0.75, 0.78)
INK = (0.16, 0.10, 0.07)
BEARD = (0.30, 0.20, 0.14)
LIP = (0.80, 0.30, 0.22)
MOUTH_IN = (0.25, 0.03, 0.03)
HILITE = (1.0, 0.93, 0.78)

# expr -> (độ chéo lông mày, độ mở mắt, cười(+)/giận(-), nghiêng đầu độ)
EXPR = {
    "neutral":    (0.00, 0.80, 0.00, 0.0),
    "angry":      (0.75, 0.45, -0.80, -3.0),
    "determined": (0.40, 0.70, -0.20, -1.5),
    "sad":        (-0.65, 0.55, -0.90, 4.0),
    "shout":      (0.55, 1.00, -0.25, -2.0),
    "smile":      (-0.05, 0.50, 0.90, 1.0),
    "fear":       (-0.80, 1.30, -0.35, 3.0),
}
# khẩu hình: (rộng, cao) theo R; X = ngậm
VISEME = {
    "A": (0.34, 0.46), "E": (0.46, 0.26), "I": (0.50, 0.12), "O": (0.26, 0.34),
    "U": (0.18, 0.18), "F": (0.38, 0.14), "X": (0.34, 0.03),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, outline=False, lw=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _limb(ctx, p, q, w, col):
    """Chi cutout: viền nâu, mảng tối bên phải, dải sáng bên trái."""
    _seg(ctx, p, q, w, col)
    dx, dy = w * 0.22, w * 0.10
    _seg(ctx, (p[0] + dx, p[1] + dy), (q[0] + dx, q[1] + dy), w * 0.38, shade(col, 0.70), outline=False)
    _seg(ctx, (p[0] - w * 0.2, p[1]), (q[0] - w * 0.2, q[1]), w * 0.18, shade(col, 1.18), outline=False)


def _palette(kit):
    kit = kit or {}

    def g(key, dflt):
        return hex2rgb(kit.get(key, dflt))

    cloth = g("mau_ao", "#B71C1C")
    return {
        "cloth": cloth, "armor": g("mau_giap", "#5D4037"), "trim": g("mau_vien", "#FFC107"),
        "skin": g("mau_da", "#C68E5A"), "flag": g("mau_co", "#B71C1C"),
        "wood": hex2rgb(MAU), "pants": shade(cloth, 0.55), "bronze": (0.62, 0.46, 0.22),
    }


def _ground_shadow(ctx):
    ctx.save(); ctx.translate(12, 0); ctx.scale(1, 0.12)
    ctx.arc(0, 0, 62, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.28); ctx.fill()


def _helmet(ctx, K, x, y, R):
    """Nón đồng thấp: vành nằm TRÊN lông mày (y-1.05R), không che mắt."""
    b = K["bronze"]
    brim = y - 1.10 * R
    _poly(ctx, [(x - 0.95 * R, brim), (x + 1.0 * R, brim), (x + 0.05 * R, y - 2.15 * R)], b)
    _poly(ctx, [(x + 0.05 * R, y - 2.15 * R), (x + 0.05 * R, brim), (x + 1.0 * R, brim)],
          shade(b, 0.72), outline=False)
    _seg(ctx, (x - 0.92 * R, brim + 0.02 * R), (x + 1.02 * R, brim + 0.02 * R), 0.14 * R, K["trim"], outline=False)
    _seg(ctx, (x, y - 2.05 * R), (x, y - 2.45 * R), 0.18 * R, K["trim"])


def _brow_eye(ctx, x, y, R, open_, brow_in, near=True):
    sc = 1.0 if near else 0.8
    # lông mày mảnh, đuôi nghiêng theo brow_in
    ix, iy = x + 0.22 * R * sc, y - 0.50 * R + brow_in * 0.20 * R
    ox, oy = x - 0.24 * R * sc, y - 0.50 * R - brow_in * 0.10 * R
    _seg(ctx, (ox, oy), (ix, iy), 0.09 * R + 0.6, INK, outline=False)
    ry = max(0.05 * R, 0.15 * R * sc * open_)
    _ell(ctx, x, y, 0.16 * R * sc, ry, (0.97, 0.95, 0.90), outline=True, lw=0.8)
    if open_ < 1.0:  # mí trên
        _seg(ctx, (x - 0.16 * R * sc, y - ry * 0.5), (x + 0.16 * R * sc, y - ry * 0.5 + brow_in * 0.03 * R),
             0.06 * R * sc + 0.5, INK, outline=False)
    if open_ > 0.1:
        _circle(ctx, x + 0.03 * R, y + 0.01 * R, 0.085 * R * sc, INK, outline=False)
        _circle(ctx, x - 0.01 * R, y - 0.03 * R, 0.025 * R, (1, 1, 1), outline=False)


def _mouth(ctx, x, y, R, mouth, mood, expr):
    if mouth not in VISEME:
        mouth = "X"
    w, h = VISEME[mouth]
    if expr == "shout":
        w, h = max(w, 0.34) * 1.1, max(h, 0.46) * 1.35
    if expr == "fear" and mouth == "X":
        w, h = 0.30, 0.26
    W, H = w * R, h * R
    cy_c = y - mood * 0.07 * R
    L, Rt = (x - W / 2, cy_c), (x + W / 2, cy_c)
    top, bot = y - H / 2, y + H / 2
    if H < 0.05 * R:
        _seg(ctx, L, Rt, 0.09 * R + 0.8, LIP, outline=False)
        _seg(ctx, (L[0], L[1] + 0.02 * R), (Rt[0], Rt[1] + 0.02 * R), 0.035 * R, MOUTH_IN, outline=False)
        return
    ctx.move_to(*L)
    ctx.curve_to(x - W * 0.25, top - mood * 0.03 * R, x + W * 0.25, top - mood * 0.03 * R, *Rt)
    ctx.curve_to(x + W * 0.25, bot, x - W * 0.25, bot, *L)
    ctx.close_path()
    _c(ctx, MOUTH_IN); ctx.fill_preserve()
    ctx.set_line_width(max(1.3, 0.08 * R)); _c(ctx, LIP); ctx.stroke()
    if mouth == "F":  # răng trên
        _poly(ctx, [(x - W * 0.38, top + 0.01 * R), (x + W * 0.38, top + 0.01 * R),
                    (x + W * 0.38, top + 0.08 * R), (x - W * 0.38, top + 0.08 * R)], (0.96, 0.95, 0.9), outline=False)
    if mouth == "U":
        _circle(ctx, x + 0.05 * R, y, 0.05 * R, LIP, outline=False)


def _head(ctx, K, c, expr, mouth, R=9.5):
    x, y = c
    skin = K["skin"]
    brow_in, eye_open, mood, tilt = EXPR.get(expr, EXPR["neutral"])
    ctx.save()
    ctx.translate(x, y); ctx.rotate(math.radians(tilt)); ctx.translate(-x, -y)
    _circle(ctx, x, y, R, shade(skin, 0.74))
    _circle(ctx, x - 0.5, y - 0.6, R - 0.8, skin, outline=False)
    _ell(ctx, x - 0.45 * R, y - 0.45 * R, 0.28 * R, 0.14 * R, HILITE, outline=False)
    _ell(ctx, x + 0.2 * R, y + 0.95 * R, 0.5 * R, 0.12 * R, shade(skin, 0.6), outline=False)
    # râu chỉ là chùm cằm mảnh, nằm dưới môi, không che miệng
    _poly(ctx, [(x + 0.05 * R, y + 0.78 * R), (x + 0.35 * R, y + 0.72 * R), (x + 0.2 * R, y + 1.18 * R)],
          BEARD, lw=1.0)
    # mũi
    _seg(ctx, (x + 0.5 * R, y - 0.1 * R), (x + 0.68 * R, y + 0.2 * R), 0.09 * R, shade(skin, 0.7), outline=False)
    _seg(ctx, (x + 0.68 * R, y + 0.2 * R), (x + 0.5 * R, y + 0.26 * R), 0.07 * R, shade(skin, 0.7), outline=False)
    _brow_eye(ctx, x - 0.10 * R, y - 0.12 * R, R, eye_open, brow_in, near=False)
    _brow_eye(ctx, x + 0.32 * R, y - 0.14 * R, R, eye_open, brow_in, near=True)
    _mouth(ctx, x + 0.40 * R, y + 0.44 * R, R, mouth, mood, expr)
    ctx.restore()
    _helmet(ctx, K, x, y, R)


def _pole(ctx, K, hand, ang, L=92):
    """Câu liêm voi: cán dài, lưỡi móc cong ở đầu."""
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    v = (-d[1], d[0])
    back = (hand[0] - d[0] * 25, hand[1] - d[1] * 25)
    tip = (hand[0] + d[0] * L, hand[1] + d[1] * L)
    _seg(ctx, back, tip, 3.2, K["wood"])
    c = (tip[0] + v[0] * 7, tip[1] + v[1] * 7)
    pts = []
    for i in range(9):
        t = -math.pi / 2 + (math.pi / 3 + math.pi / 2) * i / 8
        pts.append((c[0] + 8 * (math.cos(t) * d[0] * 0.5 + math.sin(t) * v[0]),
                    c[1] + 8 * (math.cos(t) * d[1] * 0.5 + math.sin(t) * v[1])))
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.set_line_cap(1); ctx.set_line_width(5.2); _c(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(2.6); _c(ctx, IRON); ctx.stroke()


def _sleeve_band(ctx, K, a, b):
    """Dải thêu vàng trên tay áo (không dùng chữ để tránh glyph lỗi)."""
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    _poly(ctx, [(mx - 6, my - 10), (mx + 6, my - 10), (mx + 6, my + 10), (mx - 6, my + 10)],
          shade(K["cloth"], 0.45), outline=False)
    _seg(ctx, (mx - 4, my - 6), (mx - 4, my + 6), 2.0, K["trim"], outline=False)
    _seg(ctx, (mx + 3, my - 6), (mx + 3, my + 6), 2.0, K["trim"], outline=False)


def _body(ctx, K, p, expr, mouth, ph, anim, bust):
    cloth = K["cloth"]
    hip = (0, -50 - p["bob"]) if not p["sit"] else (0, -28)
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, col):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _limb(ctx, hip, k, 10, col)
        _limb(ctx, k, f, 9, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.12, 0.08, 0.06), lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _limb(ctx, sh, e, 8, col)
        _limb(ctx, e, h, 7, col)
        _circle(ctx, h[0], h[1], 3.6, K["skin"], lw=1.2)
        return e, h

    # câu liêm view full: vẽ SAU thân, dựng chéo lên-phải, không đè mặt
    pole_ang = 160 if anim == "attack" else 150
    if not bust:
        eB, hB = arm(p["armB"], shade(cloth, 0.75))
        _pole(ctx, K, hB, pole_ang - 10, L=80)
        leg(p["legB"], shade(K["pants"], 0.85))
    else:
        _pole(ctx, K, _pt(sh, 90, 6), 150, L=60)

    # thân: vai rộng, eo thắt, áo đỏ, vệ đồng, mảng tối phải
    t0 = (hip[0] - 13 * n[0], hip[1] - 13 * n[1])
    t1 = (hip[0] + 13 * n[0], hip[1] + 13 * n[1])
    t2 = (sh[0] + 14 * n[0], sh[1] + 14 * n[1])
    t3 = (sh[0] - 14 * n[0], sh[1] - 14 * n[1])
    _poly(ctx, [t0, t1, t2, t3], cloth)
    _poly(ctx, [mix(t1, t0, 0.5), t1, t2, mix(t2, t1, 0.5)], shade(cloth, 0.7), outline=False)
    _seg(ctx, mix(t3, t0, 0.2), mix(t2, t1, 0.2), 4, shade(cloth, 1.2), outline=False)
    vest = [mix(t0, t3, 0.25), mix(t1, t2, 0.25), mix(t1, t2, 0.92), mix(t0, t3, 0.92)]
    _poly(ctx, vest, K["armor"], lw=1.5)
    for i in range(1, 4):
        t = i / 4
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1.1, shade(K["armor"], 0.65), outline=False)
    _seg(ctx, t3, t2, 2.4, K["trim"], outline=False)
    _seg(ctx, (hip[0] - 14 * n[0], hip[1] - 2), (hip[0] + 14 * n[0], hip[1] - 2), 4.5, K["wood"], outline=False)
    _circle(ctx, hip[0] + 1, hip[1] - 2, 2.2, K["trim"], lw=0.8)
    _poly(ctx, [(hip[0] - 14, hip[1] - 2), (hip[0] + 14, hip[1] - 2), (hip[0] + 17, hip[1] + 14),
                (hip[0] - 17, hip[1] + 14)], shade(cloth, 0.9), lw=1.5)
    if not bust:
        leg(p["legF"], K["pants"])

    _head(ctx, K, head, expr, mouth)

    eF, hF = arm(p["armF"], cloth)
    _sleeve_band(ctx, K, sh, eF)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc chạm đất, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
    anim: idle | walk | run | attack | die | dead
    expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F."""
    K = _palette(kit)
    ctx.save()
    if view == "bust":
        ctx.scale(3.0, 3.0)
        ctx.translate(0, 65)
        p = pose("idle", ph)
        p["bob"] = 0.0
        _body(ctx, K, p, expr, mouth, ph, "idle", True)
    else:
        _ground_shadow(ctx)
        p = pose(anim, ph, "thrust")
        if p["rot"]:
            ctx.translate(-10, 0)
            ctx.rotate(math.radians(p["rot"]))
        _body(ctx, K, p, expr, mouth, ph, anim, False)
    ctx.restore()
