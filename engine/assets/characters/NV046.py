# -*- coding: utf-8 -*-
"""NV046 Khúc Thừa Mỹ – Tiết độ sứ trẻ, kiêu ngạo (905–930). Cutout 2D bằng cairo.
Nguồn sáng: phía trên-trái (buổi sáng). Mặt tối = bên phải/dưới; bóng đổ xuống đất lệch phải."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

TAU = math.tau
META = {"id": "NV046", "ten": "Khúc Thừa Mỹ", "height": 1.0}
PURPLE = hex2rgb("#884EA0")
INK = (0.10, 0.07, 0.05)
HAIR = (0.16, 0.11, 0.08)
IRON = (0.78, 0.78, 0.80)
BRONZE = (0.70, 0.52, 0.24)
WHITE = (0.96, 0.94, 0.90)

# biểu cảm -> (độ mở mắt, (chân mày ngoài, chân mày trong), độ nhếch miệng, hệ số mở miệng)
EXPR = {
    "neutral":    (0.50, (-0.36, -0.32), 0.00, 1.0),
    "angry":      (0.40, (-0.46, -0.16), -0.06, 0.7),
    "determined": (0.60, (-0.30, -0.36), 0.00, 0.5),
    "sad":        (0.45, (-0.26, -0.48), -0.10, 0.9),
    "shout":      (1.00, (-0.50, -0.50), 0.00, 1.6),
    "smile":      (0.25, (-0.38, -0.38), 0.12, 1.0),
    "fear":       (1.00, (-0.56, -0.56), 0.00, 1.3),
}
# khẩu hình -> (rộng, cao, kiểu)
VISEME = {
    "X": (0.30, 0.00, "closed"), "A": (0.36, 0.40, "open"), "E": (0.30, 0.22, "teeth"),
    "I": (0.42, 0.07, "teeth"), "O": (0.24, 0.34, "round"), "U": (0.18, 0.16, "pout"),
    "F": (0.30, 0.10, "teeth"), "B": (0.26, 0.00, "press"), "M": (0.22, 0.00, "press"),
    "T": (0.28, 0.12, "teeth"),
}


def _ell(ctx, x, y, rx, ry, rgb):
    ctx.save(); ctx.translate(x, y); ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgb(*rgb); ctx.fill()


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _cel(ctx, pts, rgb, lw=2.0):
    """Đổ khối liên tục: gradient sáng trên-trái -> tối dưới-phải, cắt theo hình, viền nâu sẫm."""
    _poly(ctx, pts, shade(rgb, 0.6), outline=False)
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
    ctx.save()
    _path(ctx, pts); ctx.clip()
    g = cairo.LinearGradient(x0, y0, x1, y1)
    g.add_color_stop_rgb(0.0, *mix(rgb, (1, 1, 1), 0.22))
    g.add_color_stop_rgb(0.45, *rgb)
    g.add_color_stop_rgb(1.0, *shade(rgb, 0.55))
    ctx.set_source(g); ctx.paint()
    ctx.restore()
    _path(ctx, pts)
    ctx.set_line_width(lw); ctx.set_source_rgb(*OUTLINE); ctx.stroke()


def _ground(ctx, x, w, alpha=0.5):
    """Bóng đổ dưới chân: vùng đổ lệch phải theo nguồn sáng, lõi đậm hơn."""
    ctx.save(); ctx.translate(x + 12, 1); ctx.scale(w * 0.55, 6)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0.12, 0.08, 0.05, alpha * 0.6); ctx.fill()
    ctx.save(); ctx.translate(x + 15, 1); ctx.scale(w * 0.30, 3.4)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0.08, 0.05, 0.03, alpha); ctx.fill()


def _mouth_path(ctx, P, vis, expr):
    w, h, kind = VISEME.get(vis, VISEME["X"])
    _, _, corner, mult = EXPR.get(expr, EXPR["neutral"])
    mx, my = 0.5, 0.52
    h *= mult
    if vis == "U":
        mx += 0.08
    L, Rr = P(mx - w / 2, my - corner), P(mx + w / 2, my - corner)
    ctx.move_to(*L)
    ctx.curve_to(*P(mx - w * 0.3, my - corner - h * 0.9), *P(mx + w * 0.3, my - corner - h * 0.9), *Rr)
    ctx.curve_to(*P(mx + w * 0.3, my - corner + h * 1.1), *P(mx - w * 0.3, my - corner + h * 1.1), *L)
    ctx.close_path()
    return L, Rr, mx, my, corner, h, kind


def _mouth(ctx, P, R, vis, expr):
    w, h, kind = VISEME.get(vis, VISEME["X"])
    _, _, corner, mult = EXPR.get(expr, EXPR["neutral"])
    mx, my = 0.5, 0.52
    if kind in ("closed", "press") or h * mult < 0.03:
        L, Rr = P(mx - w / 2, my - corner), P(mx + w / 2, my - corner)
        mid = P(mx, my + 0.02 - corner * 0.3)
        lw = max(1.2, (0.11 if kind == "press" else 0.08) * R)
        _seg(ctx, L, mid, lw, (0.42, 0.22, 0.18), outline=False)
        _seg(ctx, mid, Rr, lw, (0.42, 0.22, 0.18), outline=False)
        if kind == "press":  # môi ép: vệt sáng trên môi dưới
            _seg(ctx, P(mx - w * 0.3, my + 0.06), P(mx + w * 0.3, my + 0.06), 0.03 * R, (0.80, 0.52, 0.42), outline=False)
        return
    ctx.save()
    _mouth_path(ctx, P, vis, expr)
    ctx.set_source_rgb(0.30, 0.09, 0.08); ctx.fill_preserve()
    ctx.set_line_width(max(1.0, 0.07 * R)); ctx.set_source_rgb(*INK); ctx.stroke()
    ctx.new_path()
    _, _, _, _, _, _, kind = _mouth_path(ctx, P, vis, expr)
    ctx.clip()                                   # răng nằm gọn trong miệng
    if kind == "teeth":
        top = P(mx - w * 0.5, my - corner - h * 0.9 - 0.02)
        ctx.rectangle(top[0], top[1], w * R, max(0.10 * R, h * 0.55 * R))
        ctx.set_source_rgb(0.97, 0.96, 0.92); ctx.fill()
    if kind == "round":
        _circle(ctx, *P(mx, my - corner), 0.05 * R, (0.14, 0.04, 0.04), outline=False)
    ctx.reset_clip()
    ctx.restore()


def _face(ctx, hx, hy, R, skin, expr, mouth):
    P = lambda x, y: (hx + x * R, hy + y * R)
    op, (bo, bi), _, _ = EXPR.get(expr, EXPR["neutral"])
    # đầu: viền, nền da, bóng mặt bên phải, hàm và má
    _circle(ctx, hx, hy, R, shade(skin, 0.58), outline=True, lw=max(1.2, 0.12 * R))
    _circle(ctx, hx - 0.06 * R, hy - 0.06 * R, 0.92 * R, skin, outline=False)
    _circle(ctx, *P(0.42, 0.10), 0.62 * R, shade(skin, 0.80), outline=False)     # bóng mặt phải
    _circle(ctx, *P(0.30, -0.45), 0.32 * R, mix(skin, (1, 1, 1), 0.18), outline=False)
    _circle(ctx, *P(-0.25, 0.14), 0.22 * R, shade(skin, 0.86), outline=False)    # tai
    _circle(ctx, *P(0.30, 0.30), 0.18 * R, mix(skin, (0.85, 0.35, 0.30), 0.25), outline=False)  # má hồng
    _seg(ctx, P(0.10, 0.78), P(0.55, 0.72), 0.05 * R, shade(skin, 0.62), outline=False)         # đường hàm
    hair = [P(-1.02, 0.25), P(-1.08, -0.45), P(-0.75, -0.98), P(-0.05, -1.06),
            P(0.55, -0.82), P(0.42, -0.52), P(0.05, -0.62), P(-0.45, -0.42), P(-0.78, -0.05)]
    _poly(ctx, hair, HAIR, lw=1.2)
    _seg(ctx, P(-0.70, -0.78), P(-0.10, -0.92), 0.07 * R, mix(HAIR, (1, 1, 1), 0.22), outline=False)
    # mắt và lông mày
    for ex in (0.12, 0.52):
        ry = 0.10 * op
        _ell(ctx, *P(ex, -0.12), 0.15 * R, max(ry, 0.03) * R, WHITE)
        if op > 0.25:
            _circle(ctx, *P(ex + 0.04, -0.12), 0.07 * R, INK, outline=False)
            _circle(ctx, *P(ex + 0.06, -0.15), 0.02 * R, WHITE, outline=False)
        _seg(ctx, P(ex - 0.16, -0.15 - ry * 0.3), P(ex + 0.15, -0.20 - ry * 0.9), 0.11 * R, INK, outline=False)
    for ex in (0.02, 0.40):
        _seg(ctx, P(ex, bo), P(ex + 0.22, bi), 0.10 * R, HAIR, outline=False)
    # mũi, nếp cười
    _seg(ctx, P(0.80, -0.22), P(0.91, 0.12), 0.07 * R, shade(skin, 0.66), outline=False)
    _seg(ctx, P(0.91, 0.12), P(0.72, 0.16), 0.06 * R, shade(skin, 0.56), outline=False)
    _seg(ctx, P(0.45, 0.40), P(0.62, 0.55), 0.05 * R, shade(skin, 0.70), outline=False)
    _mouth(ctx, P, R, mouth, expr)


def _hat(ctx, hx, hy, R):
    P = lambda x, y: (hx + x * R, hy + y * R)
    _poly(ctx, [P(-1.55, -0.42), P(1.6, -0.42), P(1.3, -0.62), P(-1.3, -0.62)], shade(BRONZE, 0.75), lw=1.5)
    _poly(ctx, [P(-1.2, -0.5), P(1.3, -0.5), P(0.25, -2.1)], shade(BRONZE, 0.9), lw=1.8)
    _poly(ctx, [P(0.25, -2.1), P(1.3, -0.5), P(0.45, -0.5)], shade(BRONZE, 0.55), outline=False)
    _seg(ctx, P(-0.2, -1.2), P(0.5, -0.8), 0.14 * R, mix(BRONZE, (1, 1, 1), 0.3), outline=False)
    _seg(ctx, P(0.25, -2.1), P(-0.6, -1.5), 0.10 * R, PURPLE, outline=False)
    _circle(ctx, *P(-0.6, -1.5), 0.13 * R, PURPLE, outline=False)


def _sword(ctx, hand, ang, kit):
    gold = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    tip = (hand[0] + d[0] * 50, hand[1] + d[1] * 50)
    _seg(ctx, hand, (hand[0] - d[0] * 6, hand[1] - d[1] * 6), 3.5, (0.2, 0.12, 0.08))
    _seg(ctx, (hand[0] + n[0] * 5, hand[1] + n[1] * 5), (hand[0] - n[0] * 5, hand[1] - n[1] * 5), 2.2, gold)
    _poly(ctx, [(hand[0] + d[0] * 4 + n[0] * 1.2, hand[1] + d[1] * 4 + n[1] * 1.2),
                (tip[0] + n[0] * 1.2, tip[1] + n[1] * 1.2), (tip[0] - n[0] * 1.2 + d[0] * 2, tip[1] - n[1] * 1.2 + d[1] * 2),
                (hand[0] + d[0] * 4 - n[0] * 1.2, hand[1] + d[1] * 4 - n[1] * 1.2)], IRON, lw=1.0)
    _circle(ctx, hand[0] - d[0] * 7, hand[1] - d[1] * 7, 2.6, PURPLE, outline=False)


def _hand(ctx, x, y, skin, r=4.2):
    """Bàn tay có ngón: lòng bàn tay + 3 ngón ngắn."""
    _circle(ctx, x, y, r, skin, lw=1.2)
    for i in range(3):
        a = math.radians(-30 + i * 30)
        _seg(ctx, (x, y), (x + 4.5 * math.sin(a), y + 4.5 * math.cos(a)), 1.8, skin)


def _figure(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#1565C0"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    pants = shade(cloth, 0.6)
    p = pose(anim, ph, "slash")
    lying = anim in ("die", "dead")
    _ground(ctx, 0, 80 if lying else 46)
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)

    def leg(lg, col):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 10, col); _seg(ctx, k, f, 9, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.15, 0.10, 0.07), lw=1)

    def arm(a, col, sleeve=True):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 9.5, shade(col, 0.75)); _seg(ctx, e, h, 8, col)
        _hand(ctx, h[0], h[1], skin)
        return h, a[0] + a[1]

    hB, aB = arm(p["armB"], shade(cloth, 0.8))
    leg(p["legB"], shade(pants, 0.85))
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 12 * n[0], hip[1] - 12 * n[1]), (hip[0] + 12 * n[0], hip[1] + 12 * n[1]),
             (sh[0] + 10 * n[0], sh[1] + 10 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])]
    _cel(ctx, torso, cloth)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 11 * n[0] - 4 * n[1], mid[1] - 11 * n[1] + 4 * n[0]),
            (mid[0] + 11 * n[0] - 4 * n[1], mid[1] + 11 * n[1] + 4 * n[0]),
            (sh[0] + 10 * n[0] + 2 * n[1], sh[1] + 10 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])]
    _cel(ctx, vest, armor, lw=1.5)
    for i in (1, 2):
        t = i / 3
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1, shade(armor, 0.55), outline=False)
    _cel(ctx, [(hip[0] - 13, hip[1] - 2), (hip[0] + 13, hip[1] - 2), (hip[0] + 16, hip[1] + 16),
               (hip[0] - 16, hip[1] + 16)], shade(cloth, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 13, hip[1] - 1), (hip[0] + 13, hip[1] - 1), 5, PURPLE, outline=False)
    leg(p["legF"], pants)
    _face(ctx, head[0], head[1], 9.5, skin, expr, mouth)
    _hat(ctx, head[0], head[1], 9.5)
    _sword(ctx, hB, aB, kit)
    arm(p["armF"], cloth)


def _bust(ctx, kit, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#1565C0"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    _poly(ctx, [(-9, -42), (9, -42), (9, -26), (-9, -26)], shade(skin, 0.62), lw=1.5)  # cổ
    body = [(-26, -34), (-14, -40), (14, -40), (26, -34), (44, -22), (48, 20),
            (42, 40), (46, 72), (-46, 72), (-42, 40), (-48, 20), (-44, -22)]
    _cel(ctx, body, cloth, lw=2.5)
    _cel(ctx, [(-28, -26), (28, -26), (32, 14), (30, 46), (-30, 46), (-32, 14)], armor, lw=1.8)
    for y in (-4, 12, 28):
        _seg(ctx, (-30, y), (30, y), 1.2, shade(armor, 0.55), outline=False)
    _cel(ctx, [(-30, 22), (30, 22), (31, 30), (-31, 30)], PURPLE, lw=1.2)  # đai tím
    _seg(ctx, (-12, -36), (0, -14), 2.4, trim, outline=False)               # cổ áo
    _seg(ctx, (12, -36), (0, -14), 2.4, trim, outline=False)
    # tay xa: vai -> khuỷu -> cổ tay, tay áo loe, bàn tay có ngón
    sl = shade(cloth, 0.70)
    _seg(ctx, (36, -26), (46, 8), 14, sl)
    _seg(ctx, (46, 8), (42, 34), 12, shade(cloth, 0.85))
    _poly(ctx, [(36, 30), (48, 30), (49, 38), (35, 38)], shade(cloth, 0.55), lw=1.2)
    _hand(ctx, 40, 44, skin, r=6.5)
    _face(ctx, 0, -64, 30, skin, expr, mouth)
    _hat(ctx, 0, -64, 30)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc chạm đất. view="bust": cận cảnh, gốc giữa ngực, đầu cao ~60."""
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in VISEME:
        mouth = "X"
    ctx.save()
    try:
        if view == "bust":
            _bust(ctx, kit, expr, mouth)
        else:
            _figure(ctx, kit, anim, ph % 1.0, expr, mouth)
    finally:
        ctx.restore()
