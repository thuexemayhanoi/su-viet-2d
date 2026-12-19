# -*- coding: utf-8 -*-
"""NV017 - Thánh Thiên, nữ tướng khởi nghĩa (năm 40–41). Vẽ cutout bằng cairo.

Áo tím (#8E44AD), mũ trụ nhỏ viền đỏ, tóc dài nữ, cầm giáo.
Nguồn sáng chính từ trên-trái: mặt tối đổ về dưới-phải, bóng đổ lệch dưới-phải.
Chỉ dùng math, cairo và engine.rig (không đọc file, không random)."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV017", "ten": "Thánh Thiên", "height": 1.0}

TAU = math.tau
ROBE = hex2rgb("#8E44AD")
HAIR = (0.08, 0.06, 0.05)
HAIR_HI = (0.28, 0.24, 0.22)
LIP = (0.62, 0.24, 0.22)
INNER = (0.16, 0.04, 0.04)
TEETH = (0.97, 0.96, 0.92)
WOOD = (0.45, 0.30, 0.15)
IRON = (0.75, 0.75, 0.78)
METAL = mix((0.60, 0.60, 0.64), (0.80, 0.60, 0.30), 0.15)
SHADOW_RGB = (0.05, 0.03, 0.02)

# expr -> (độ nhíu lông, độ mở mắt 0..1, độ cong miệng: + cười, - mếu)
EXPR = {
    "neutral":    (0.0, 0.85, 0.0),
    "angry":      (3.2, 0.55, -0.8),
    "determined": (1.8, 0.85, 0.0),
    "sad":        (-2.4, 0.55, -1.8),
    "shout":      (1.6, 1.00, -0.3),
    "smile":      (-0.4, 0.45, 1.6),
    "fear":       (-2.8, 1.20, -0.6),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _path(ctx, pts):
    ctx.new_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _lit(ctx, pts, rgb, dx=-4.0, dy=-3.0, lw=2.0, rim=False):
    """Mảng có khối: tối dưới-phải, sáng trên-trái, viền sáng cạnh trên-trái."""
    _path(ctx, pts); _c(ctx, shade(rgb, 0.55)); ctx.fill()
    ctx.save()
    _path(ctx, pts); ctx.clip()
    _path(ctx, [(x + dx, y + dy) for x, y in pts]); _c(ctx, rgb); ctx.fill()
    if rim:
        _path(ctx, [(x + 1.2, y + 1.2) for x, y in pts]); ctx.set_line_width(2.0)
        _c(ctx, mix(rgb, (1, 1, 1), 0.45)); ctx.stroke()
    ctx.restore()
    _path(ctx, pts); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _litc(ctx, x, y, r, rgb, dx=-1.6, dy=-1.4, lw=2.0):
    ctx.new_path(); ctx.arc(x, y, r, 0, TAU); _c(ctx, shade(rgb, 0.55)); ctx.fill()
    ctx.save()
    ctx.new_path(); ctx.arc(x, y, r, 0, TAU); ctx.clip()
    ctx.new_path(); ctx.arc(x + dx, y + dy, r, 0, TAU); _c(ctx, rgb); ctx.fill()
    ctx.restore()
    ctx.new_path(); ctx.arc(x, y, r, 0, TAU)
    ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _ell(ctx, x, y, rx, ry, rgb, a=1.0, outline=False, lw=1.5):
    ctx.save(); ctx.translate(x, y); ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.new_path(); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb, a); ctx.fill_preserve() if outline else ctx.fill()
    if outline:
        ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _pal(kit):
    return {
        "vest": hex2rgb(kit.get("mau_giap", "#6D4C41")),
        "trim": hex2rgb(kit.get("mau_vien", "#E53935")),
        "skin": hex2rgb(kit.get("mau_da", "#C68E5A")),
        "wrap": hex2rgb(kit.get("mau_ao", "#8D4925")),
    }


def _shadow(ctx, cx, rx):
    """Bóng đổ dài lệch về dưới-phải, lõi đậm hơn."""
    _ell(ctx, cx + 16, -1.0, rx + 14, 9.0, SHADOW_RGB, 0.22)
    _ell(ctx, cx + 6, -1.0, rx + 2, 7.0, SHADOW_RGB, 0.35)
    _ell(ctx, cx - 2, -1.0, rx * 0.7, 5.0, SHADOW_RGB, 0.25)


# ---------------------------------------------------------------- đầu & mặt
def _head(ctx, cx, cy, s, expr, mouth, P, sway=0.0):
    tilt, eye, curve = EXPR.get(expr, EXPR["neutral"])
    X = lambda u: cx + u * s
    Y = lambda v: cy + v * s
    L = lambda u: u * s
    skin_sh = shade(P["skin"], 0.7)

    # tóc: búi ngắn sau gáy, xõa tới vai (hình dải, không phải khối áo choàng)
    _poly(ctx, [(X(-8.5), Y(-5)), (X(-13), Y(3 + sway)), (X(-12), Y(12 + sway)),
                (X(-7), Y(8)), (X(-4), Y(-4))], HAIR, lw=1.5)
    _circle(ctx, X(-7.5), Y(-4), L(5.2), HAIR, lw=1.5)
    _seg(ctx, (X(-8.5), Y(-6)), (X(-7.0), Y(3)), L(2.0), HAIR_HI, outline=False)

    # mặt + tai + hàm
    _litc(ctx, cx, cy, L(9.5), P["skin"], lw=2.0)
    _ell(ctx, X(-1.0), Y(1.6), L(1.6), L(2.4), skin_sh, outline=True, lw=1.3)
    _seg(ctx, (X(-1.5), Y(1.8)), (X(3.2), Y(7.0)), L(0.6), skin_sh, outline=False)
    _seg(ctx, (X(2.5), Y(7.0)), (X(6.2), Y(7.6)), L(0.6), skin_sh, outline=False)
    _circle(ctx, X(-2.0), Y(1.6), L(1.5), mix(P["skin"], (0.9, 0.5, 0.4), 0.25), outline=False)

    # mũ trụ + viền đỏ + tua
    ctx.new_path(); ctx.arc(X(0), Y(-4), L(10.5), math.pi, TAU); ctx.close_path()
    _c(ctx, shade(METAL, 0.9)); ctx.fill_preserve()
    ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    _seg(ctx, (X(-10.0), Y(-4)), (X(10.0), Y(-4)), L(2.2), P["trim"], outline=False)
    _seg(ctx, (X(-6), Y(-9)), (X(-13), Y(-5)), L(2.0), P["trim"])
    _seg(ctx, (X(-2), Y(-12.5)), (X(2), Y(-13.5)), L(1.2), shade(METAL, 1.1), outline=False)
    _seg(ctx, (X(-8.0), Y(-2.2)), (X(8.5), Y(-2.2)), L(1.0), shade(P["skin"], 0.5), outline=False)
    _seg(ctx, (X(-7.0), Y(-5.5)), (X(-9.5), Y(-1.5)), L(0.5), HAIR_HI, outline=False)
    _poly(ctx, [(X(-8.5), Y(-3.0)), (X(-5.0), Y(-2.2)), (X(-7.0), Y(3.5)), (X(-9.5), Y(0.5))], HAIR, outline=False)

    # lông mày: angry hạ đuôi trong, sad/fear nâng trong
    for bx, sgn in ((1.0, 1), (6.2, -1)):
        inner_y = -3.0 + tilt * 0.45 * (1 if sgn < 0 else -1) * 0.5
        _seg(ctx, (X(bx), Y(inner_y)), (X(bx + 3.0), Y(-3.2 + tilt * 0.9 * (1 if sgn > 0 else -0.3))),
             L(1.2), HAIR, outline=False)

    # mắt
    for ex, ey in ((1.8, 0.0), (5.4, 0.3)):
        h = 0.45 + 1.35 * eye
        _poly(ctx, [(X(ex - 1.1), Y(ey - h / 2)), (X(ex + 1.1), Y(ey - h / 2)),
                    (X(ex + 1.1), Y(ey + h / 2)), (X(ex - 1.1), Y(ey + h / 2))],
              (0.96, 0.94, 0.88), outline=False)
        if eye > 0.3:
            _circle(ctx, X(ex + 0.25), Y(ey + 0.1), L(0.85), HAIR, outline=False)
            _circle(ctx, X(ex + 0.05), Y(ey - 0.25), L(0.28), (1, 1, 1), outline=False)
        _seg(ctx, (X(ex - 1.4), Y(ey - h / 2 + tilt * 0.15)), (X(ex + 1.4), Y(ey - h / 2 - tilt * 0.15)),
             L(1.3), HAIR, outline=False)
        _seg(ctx, (X(ex + 1.2), Y(ey - h / 2)), (X(ex + 1.8), Y(ey + h / 2 + 0.3)), L(0.4), HAIR, outline=False)
        if expr == "smile":
            _seg(ctx, (X(ex - 1.0), Y(ey + h / 2 + 0.4)), (X(ex + 1.0), Y(ey + h / 2 + 0.4)), L(0.8), HAIR, outline=False)

    # sống mũi + cánh mũi
    _seg(ctx, (X(6.0), Y(-1.5)), (X(7.4), Y(1.0)), L(0.6), shade(P["skin"], 0.8), outline=False)
    _seg(ctx, (X(7.4), Y(-0.6)), (X(9.0), Y(2.6)), L(1.1), shade(P["skin"], 0.65), outline=False)
    _circle(ctx, X(7.2), Y(3.0), L(0.5), shade(P["skin"], 0.5), outline=False)

    if expr == "smile":
        _circle(ctx, X(4.2), Y(3.4), L(1.5), mix(P["skin"], (0.9, 0.4, 0.4), 0.5), outline=False)
    elif expr in ("fear", "sad"):
        _circle(ctx, X(4.0), Y(3.4), L(1.0), mix(P["skin"], (0.6, 0.6, 0.9), 0.35), outline=False)

    # ---------------- khẩu hình: vẽ to, có viền môi để đọc ở cỡ nhỏ
    mx, my = 6.2, 5.5
    op = 1.5 if expr == "shout" else 1.0
    m = mouth if mouth in ("X", "A", "E", "I", "O", "U", "F") else "X"
    if m == "X":           # m, b, p: môi khép, đường môi đậm
        _seg(ctx, (X(3.6), Y(my)), (X(8.8), Y(my + curve * 0.8)), L(1.8), LIP)
        _seg(ctx, (X(4.8), Y(my + 0.6)), (X(7.6), Y(my + 0.6)), L(0.6), shade(LIP, 1.3), outline=False)
    elif m == "A":         # a, ă, â: há rộng, lưỡi thấp
        _ell(ctx, X(mx), Y(my), L(2.6 * op), L(3.6 * op), INNER, outline=True, lw=1.2)
        _ell(ctx, X(mx + 0.4), Y(my + 2.0 * op), L(1.8), L(0.9), (0.80, 0.38, 0.38))
        _seg(ctx, (X(mx - 2.4), Y(my - 2.8)), (X(mx + 2.4), Y(my - 2.8)), L(0.7), LIP, outline=False)
    elif m == "E":         # e, ê: há dẹt, môi kéo ngang
        _ell(ctx, X(mx + 0.5), Y(my), L(3.8 * op), L(1.6 * op), INNER, outline=True, lw=1.2)
        _seg(ctx, (X(mx - 3.8), Y(my + 0.2)), (X(mx + 3.8), Y(my + 0.2)), L(0.6), LIP, outline=False)
    elif m == "I":         # i, y: khóe kéo ngang rõ, há hẹp
        _seg(ctx, (X(2.8), Y(my - 0.5 - curve * 0.5)), (X(9.8), Y(my - 0.5 - curve * 0.5)), L(1.6), LIP)
        _ell(ctx, X(mx + 0.5), Y(my - 0.4), L(3.2), L(0.6), INNER, 0.95)
    elif m == "O":         # o, ô, ơ: môi tròn có viền sáng
        _ell(ctx, X(mx), Y(my), L(2.6 * op), L(2.6 * op), LIP, outline=True, lw=1.3)
        _ell(ctx, X(mx), Y(my), L(1.6 * op), L(2.0 * op), INNER)
        _seg(ctx, (X(mx - 1.0), Y(my + 2.6)), (X(mx + 1.0), Y(my + 2.6)), L(0.5), (0.9, 0.5, 0.45), outline=False)
    elif m == "U":         # u, ư: môi chu ra, tròn nhỏ hơn và đẩy phải
        _ell(ctx, X(mx + 1.6), Y(my), L(2.2), L(2.0), LIP, outline=True, lw=1.3)
        _ell(ctx, X(mx + 1.6), Y(my), L(0.9), L(0.8), INNER)
    elif m == "F":         # ph, v: răng trên chạm môi dưới
        _poly(ctx, [(X(4.8), Y(my - 1.4)), (X(8.2), Y(my - 1.4)), (X(8.2), Y(my - 0.1)), (X(4.8), Y(my - 0.1))],
              TEETH, outline=False)
        _seg(ctx, (X(4.6), Y(my + 0.7 - curve * 0.3)), (X(8.4), Y(my + 0.7 - curve * 0.3)), L(1.9), LIP)
    cy0 = my + 0.2
    _seg(ctx, (X(5.0), Y(cy0)), (X(4.1), Y(cy0 - curve * 1.1)), L(0.8), HAIR, outline=False)
    _seg(ctx, (X(8.0), Y(cy0)), (X(9.0), Y(cy0 - curve * 1.1)), L(0.8), HAIR, outline=False)


# ---------------------------------------------------------------- đầy đủ thân
def _full(ctx, P, anim, ph, expr, mouth):
    p = pose(anim, ph, "thrust")
    if not p["rot"]:
        _shadow(ctx, 8, 46)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    nrm = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    sway = 1.2 * math.sin(TAU * ph) if anim in ("walk", "run") else 0.0
    head = (head[0] + sway, head[1] - abs(sway) * 0.4)

    def leg(lg, col):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 10, col); _seg(ctx, k, f, 9, col)
        for t in (0.35, 0.7):
            q = mix(k, f, t)
            _seg(ctx, (q[0] - 3, q[1]), (q[0] + 3, q[1]), 1.6, mix(P["wrap"], (1, 1, 1), 0.2), outline=False)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.15, 0.10, 0.07), lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 10, col); _seg(ctx, e, h, 8, col)
        _seg(ctx, mix(e, h, 0.85), h, 9.5, P["trim"], outline=False)
        _circle(ctx, h[0], h[1], 3.4, P["skin"], lw=1)
        return h, a[0] + a[1]

    leg(p["legB"], shade(P["wrap"], 0.6))
    hB, aB = arm(p["armB"], shade(ROBE, 0.6))
    # thân thu eo: vai rộng hơn, eo hẹp, dần nở ở hông
    waist = [(hip[0] - 9 * nrm[0], hip[1] - 9 * nrm[1]), (hip[0] + 9 * nrm[0], hip[1] + 9 * nrm[1]),
             (sh[0] + 9 * nrm[0], sh[1] + 9 * nrm[1]), (sh[0] - 9 * nrm[0], sh[1] - 9 * nrm[1])]
    torso = [(hip[0] - 11 * nrm[0], hip[1] - 11 * nrm[1]), (hip[0] + 11 * nrm[0], hip[1] + 11 * nrm[1]),
             (sh[0] + 11 * nrm[0] + 2 * nrm[1], sh[1] + 11 * nrm[1]), (sh[0] - 12 * nrm[0], sh[1] - 12 * nrm[1])]
    _lit(ctx, torso, ROBE, rim=True)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * nrm[0] - 4 * nrm[1], mid[1] - 10 * nrm[1] + 4 * nrm[0]),
            (mid[0] + 10 * nrm[0] - 4 * nrm[1], mid[1] + 10 * nrm[1] + 4 * nrm[0]),
            (sh[0] + 9 * nrm[0] + 2 * nrm[1], sh[1] + 9 * nrm[1]), (sh[0] - 9 * nrm[0], sh[1] - 9 * nrm[1])]
    _lit(ctx, vest, P["vest"], lw=1.5)
    for i in (1, 2):
        t = i / 3
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1, shade(P["vest"], 0.6), outline=False)
    _lit(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2),
               (hip[0] + 17, hip[1] + 18), (hip[0] - 17, hip[1] + 18)], shade(ROBE, 1.05), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), 3.2, P["trim"], outline=False)
    _seg(ctx, (hip[0] - 17, hip[1] + 17), (hip[0] + 17, hip[1] + 17), 3, P["trim"])
    _seg(ctx, (hip[0] + 3, hip[1] + 2), (hip[0] + 7, hip[1] + 16), 1.0, shade(ROBE, 0.55), outline=False)
    leg(p["legF"], mix(ROBE, (0, 0, 0), 0.25))
    _seg(ctx, sh, head, 5, shade(P["skin"], 0.7))
    _head(ctx, head[0], head[1], 1.0, expr, mouth, P, sway)
    hF, aF = arm(p["armF"], ROBE)
    if not p["rot"]:
        _spear(ctx, hF, aF, p, P)
    ctx.restore()


def _spear(ctx, hand, ang, p, P):
    """Giáo: dài cố định 70 đơn vị, không kéo theo thân để khỏi cắt ngang nhân vật bên cạnh."""
    fa = math.radians(ang - 4 * p["flash"])
    f = (math.sin(fa), math.cos(fa))
    n = (-f[1], f[0])
    back = (hand[0] - f[0] * 30, hand[1] - f[1] * 30)
    tip = (hand[0] + f[0] * 70, hand[1] + f[1] * 70)
    _seg(ctx, back, tip, 3, WOOD)
    _poly(ctx, [(tip[0] + f[0] * 12, tip[1] + f[1] * 12), (tip[0] + n[0] * 4, tip[1] + n[1] * 4),
                (tip[0] - n[0] * 4, tip[1] - n[1] * 4)], IRON, lw=1.2)
    t0 = (tip[0] - f[0] * 10, tip[1] - f[1] * 10)
    _poly(ctx, [t0, (t0[0] + n[0] * 6 - f[0] * 4, t0[1] + n[1] * 6 - f[1] * 4),
                (t0[0] - f[0] * 8, t0[1] - f[1] * 8)], P["trim"], lw=1)


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, P, ph, expr, mouth):
    s = 3.1
    breath = 1.2 * math.sin(TAU * ph)
    # tóc đổ sau vai: dải ngắn ở sau thân, không phải khối đen lớn
    _poly(ctx, [(-40, -62 + breath), (-48, -34), (-44, 14), (-30, 16), (-26, -44)], HAIR, lw=2)
    # bóng đổ nền nhẹ dưới thân (nguồn sáng trên-trái nên bóng về dưới-phải)
    _ell(ctx, 14, 62, 62, 7, SHADOW_RGB, 0.25)
    body = [(-55, 60), (-54, -14), (-42, -30), (-18, -38), (18, -38), (42, -30), (54, -14), (55, 60)]
    _lit(ctx, body, ROBE, lw=2.5, rim=True)
    _lit(ctx, [(-38, -30), (38, -30), (36, 22), (-36, 22)], P["vest"], lw=1.8)
    for y in (-18, -6, 6):
        _seg(ctx, (-34, y), (34, y), 1.2, shade(P["vest"], 0.6), outline=False)
    _seg(ctx, (-40, 10), (40, 10), 4, P["trim"], outline=False)
    _poly(ctx, [(-14, -38), (14, -38), (10, -28), (-10, -28)], shade(ROBE, 1.1), lw=1.5)
    _seg(ctx, (0, -36), (0, -52 + breath), 11, shade(P["skin"], 0.7))
    sh, el, wr = (38, -24), (62, -2), (46, 14)
    _seg(ctx, sh, el, 15, shade(ROBE, 0.6))
    _seg(ctx, el, wr, 12, ROBE)
    _seg(ctx, mix(el, wr, 0.8), wr, 13, P["trim"], outline=False)
    _litc(ctx, wr[0] + 2, wr[1] - 6, 7.5, P["skin"], lw=1.5)
    _seg(ctx, (wr[0] - 3, wr[1] - 10), (wr[0] + 6, wr[1] - 11), 2.2, shade(P["skin"], 0.6), outline=False)
    _head(ctx, 0, -62 + breath, s, expr, mouth, P, sway=breath * 0.4)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
    anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao ~60 đơn vị.
    expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X (m,b,p) | A (a,ă,â) | E (e,ê) | I (i,y) | O (o,ô,ơ) | U (u,ư) | F (ph,v)."""
    P = _pal(kit)
    if expr not in EXPR:
        expr = "neutral"
    ctx.save()
    if view == "bust":
        _bust(ctx, P, ph % 1.0, expr, mouth)
    else:
        _full(ctx, P, anim, ph % 1.0, expr, mouth)
    ctx.restore()
