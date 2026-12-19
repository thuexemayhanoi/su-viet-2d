# -*- coding: utf-8 -*-
"""NV168 - Bùi Thị Xuân, nữ tướng Tây Sơn (1788). Áo chẽn đỏ, khăn đỏ, song kiếm, giỏi luyện voi.
Cắt giấy 2D bằng cairo. Gốc full = điểm chạm đất, quay mặt sang phải. Bust: gốc giữa ngực."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV168", "ten": "Bùi Thị Xuân", "height": 1.0}
TAU = math.tau
HAIR = (0.07, 0.05, 0.04)
LIP = (0.66, 0.26, 0.24)
INK = (0.20, 0.08, 0.06)
WHITE = (0.97, 0.96, 0.93)
IRON = (0.80, 0.82, 0.85)
WOOD = (0.38, 0.24, 0.12)
TRAIL = (0.15, 0.13, 0.13)
SKIN0 = (0.69, 0.48, 0.32)
SASH = (0.45, 0.10, 0.08)

# expr -> (độ mở mắt, lông mày trong, lông mày ngoài, độ nhếch khóe miệng) theo đơn vị R
EXPR = {
    "neutral":    (0.16, 0.00, 0.00, 0.00),
    "angry":      (0.09, 0.16, -0.06, -0.55),
    "determined": (0.12, 0.07, 0.00, -0.25),
    "sad":        (0.15, -0.16, 0.02, -0.60),
    "shout":      (0.20, -0.14, -0.16, 0.00),
    "smile":      (0.00, -0.02, 0.00, 0.80),
    "fear":       (0.22, -0.18, -0.12, -0.20),
}
# khẩu hình: (nửa rộng, nửa cao mở, nhếch khóe)
VIS = {
    "X": (0.28, 0.00, 0.00),
    "A": (0.22, 0.34, 0.00),
    "E": (0.32, 0.10, 0.00),
    "I": (0.30, 0.04, 0.35),
    "O": (0.12, 0.22, 0.00),
    "U": (0.10, 0.10, 0.00),
    "F": (0.26, 0.06, 0.00),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, a=1.0, outline=False, lw=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _arc_pts(cx, cy, r, a0, a1, n=8):
    return [(cx + r * math.cos(a0 + (a1 - a0) * i / n), cy + r * math.sin(a0 + (a1 - a0) * i / n))
            for i in range(n + 1)]


def _kit(kit):
    return dict(
        cloth=hex2rgb(kit.get("mau_ao", "#C62828")),
        black=hex2rgb(kit.get("mau_giap", "#212121")),
        trim=hex2rgb(kit.get("mau_vien", "#FFEB3B")),
        skin=hex2rgb(kit.get("mau_da", "#B07A4F")),
        red=hex2rgb(kit.get("mau_co", "#C62828")),
    )


def _shadow(ctx, x=0.0):
    # nguồn sáng từ trên-trái: bóng đổ dài về phía phải, mờ ở mép
    _ell(ctx, x + 10, 0, 64, 7, (0, 0, 0), a=0.28)
    _ell(ctx, x + 2, 0, 34, 4, (0, 0, 0), a=0.18)
    _ell(ctx, x - 6, 0, 22, 2.5, (0, 0, 0), a=0.22)


# ---------------------------------------------------------------- khuôn mặt
def _face(ctx, cx, cy, R, expr, mouth):
    eye_ry, bin_, bout, corner = EXPR.get(expr, EXPR["neutral"])
    lw = max(1.0, 0.06 * R)
    ey = cy - 0.08 * R
    # má hồng khi cười
    if expr == "smile":
        _ell(ctx, cx + 0.34 * R, cy + 0.28 * R, 0.16 * R, 0.10 * R, (0.92, 0.40, 0.34), a=0.35)
    # mắt to hơn, có lòng trắng, mí trên đậm và đồng tử sáng
    eyes = ((cx + 0.14 * R, 0.11 * R), (cx + 0.46 * R, 0.13 * R))
    for ex, rx in eyes:
        if expr == "smile":
            ctx.arc(ex, ey + 0.02 * R, rx * 1.1, math.pi * 1.15, math.pi * 1.85)
            ctx.set_line_width(max(1.2, 0.06 * R)); _c(ctx, INK); ctx.stroke()
        else:
            ry = max(eye_ry * R, 0.05 * R)
            _ell(ctx, ex, ey, rx, ry + 0.02 * R, WHITE, a=0.95)
            _ell(ctx, ex + 0.1 * rx, ey, rx * 0.55, ry, HAIR)
            _ell(ctx, ex + 0.3 * rx, ey - 0.35 * ry, 0.22 * rx, 0.22 * rx, WHITE, a=0.9)
            ctx.arc(ex, ey, rx * 1.05, math.pi * 1.02, math.pi * 1.98)
            ctx.set_line_width(max(1.2, 0.06 * R)); _c(ctx, INK); ctx.stroke()
    # mí mắt dày phía trên
    for ex, rx in eyes:
        ctx.arc(ex, ey + 0.01 * R, rx * 1.02, math.pi * 1.08, math.pi * 1.92)
        ctx.set_line_width(max(1.4, 0.07 * R)); _c(ctx, HAIR); ctx.stroke()
    # lông mày: đầu ngoài (trái) = bout, đầu trong (phải, gần mũi) = bin
    by = ey - 0.30 * R
    for ex, rx in eyes:
        _seg(ctx, (ex - 0.22 * R, by + bout * R), (ex + 0.20 * R, by + bin_ * R), lw * 1.3, HAIR, outline=False)
    # sống mũi, cánh mũi, gò má
    nose = shade(SKIN0, 0.78)
    _seg(ctx, (cx + 0.60 * R, cy + 0.00 * R), (cx + 0.68 * R, cy + 0.20 * R), max(1.0, 0.05 * R), nose, outline=False)
    _ell(ctx, cx + 0.60 * R, cy + 0.25 * R, 0.07 * R, 0.035 * R, nose, a=0.9)
    _mouth(ctx, cx + 0.42 * R, cy + 0.50 * R, R, mouth, corner, expr)


def _mouth(ctx, mx, my, R, mouth, corner, expr):
    w, h, c = VIS.get(mouth, VIS["X"])
    c += corner
    if mouth == "U":
        mx += 0.04 * R
    if expr == "shout":
        h = max(h, 0.30); w = max(w, 0.20)
    elif expr == "fear":
        h = max(h, 0.12); w = max(w, 0.20)
    w *= R; h *= R
    k = 0.35 * R
    L = (mx - w, my - c * k)
    Rc = (mx + w, my - c * k)
    base = my + 0.4 * R * c
    lw = max(1.0, 0.06 * R)
    if h < 0.5:
        ctx.move_to(*L)
        ctx.curve_to(mx - 0.4 * w, base, mx + 0.4 * w, base, *Rc)
        ctx.set_line_width(max(1.6, 0.10 * R)); _c(ctx, LIP); ctx.stroke()
        return
    ctx.move_to(*L)
    ctx.curve_to(mx - 0.4 * w, base - h * 1.6, mx + 0.4 * w, base - h * 1.6, *Rc)
    ctx.curve_to(mx + 0.4 * w, base + h * 1.6, mx - 0.4 * w, base + h * 1.6, *L)
    ctx.close_path()
    _c(ctx, INK); ctx.fill_preserve()
    ctx.set_line_width(lw); _c(ctx, LIP); ctx.stroke()
    # lưỡi/họng sáng bên trong khi mở rộng
    if h > 0.1 * R:
        _ell(ctx, mx, base + h * 0.6, w * 0.5, h * 0.4, (0.80, 0.42, 0.42), a=0.9)
    # hàng răng trên khi mở miệng vừa trở lên (đọc được khẩu hình A/O/E)
    if h > 0.15 * R and mouth != "U":
        _poly(ctx, [(mx - 0.8 * w, base - h * 0.8), (mx + 0.8 * w, base - h * 0.8),
                    (mx + 0.8 * w, base - h * 0.4), (mx - 0.8 * w, base - h * 0.4)], WHITE, outline=False)
    if mouth == "F":   # răng trên chạm môi dưới
        _poly(ctx, [(mx - 0.8 * w, my - 0.2 * h), (mx + 0.8 * w, my - 0.2 * h),
                    (mx + 0.8 * w, my + 0.2 * h), (mx - 0.8 * w, my + 0.2 * h)], WHITE, outline=False)


# ---------------------------------------------------------------- đầu
def _head(ctx, hx, hy, R, K, expr, mouth, ph):
    skin, red, trim = K["skin"], K["red"], K["trim"]
    fl = 0.12 * R * math.sin(TAU * ph)
    # tóc dài và búi phía sau
    _poly(ctx, [(hx - 0.5 * R, hy - 0.6 * R), (hx - 1.3 * R, hy + 0.2 * R), (hx - 1.1 * R, hy + 1.2 * R),
                (hx - 0.3 * R, hy + 0.9 * R), (hx, hy)], HAIR, lw=max(1.0, 0.1 * R))
    _circle(ctx, hx - 0.95 * R, hy - 0.62 * R, 0.55 * R, HAIR, lw=max(1.0, 0.1 * R))
    _poly(ctx, [(hx - 0.6 * R, hy - 0.9 * R), (hx - 2.0 * R, hy - 1.0 * R + fl),
                (hx - 2.3 * R, hy - 0.5 * R + fl), (hx - 0.8 * R, hy - 0.45 * R)], red, lw=max(1.0, 0.1 * R))
    # mặt: nền tối (lõi bóng) và mảng sáng lệch trên-trái
    _circle(ctx, hx, hy, R, shade(skin, 0.74), lw=max(1.4, 0.13 * R))
    ctx.save()
    ctx.arc(hx, hy, R, 0, TAU); ctx.clip()
    _circle(ctx, hx - 0.14 * R, hy - 0.16 * R, 0.90 * R, skin, outline=False)
    # viền sáng (rim light) ở mép trái trên
    ctx.set_line_width(0.10 * R); _c(ctx, mix(skin, (1, 0.95, 0.85), 0.5), 0.6)
    ctx.arc(hx, hy, 0.9 * R, math.pi * 1.1, math.pi * 1.4); ctx.stroke()
    ctx.restore()
    ctx.arc(hx, hy, R, 0, TAU); ctx.set_line_width(max(1.4, 0.13 * R)); _c(ctx, OUTLINE); ctx.stroke()
    # tai nhỏ phía sau mặt
    _circle(ctx, hx - 0.12 * R, hy + 0.12 * R, 0.2 * R, shade(skin, 0.85), lw=1.0)
    # tóc trước đỉnh đầu (dưới khăn)
    pts = _arc_pts(hx, hy, 1.02 * R, 0.92 * math.pi, 1.80 * math.pi, 8)
    pts += [(hx + 0.35 * R, hy - 0.30 * R), (hx - 0.25 * R, hy - 0.36 * R)]
    _poly(ctx, pts, HAIR, lw=max(1.0, 0.1 * R))
    # khăn đỏ bó trán
    outer = _arc_pts(hx, hy, 0.98 * R, math.pi * 1.0, math.pi * 1.78, 8)
    inner = _arc_pts(hx, hy, 0.74 * R, math.pi * 1.78, math.pi * 1.0, 8)
    _poly(ctx, outer + inner, red, lw=max(1.0, 0.1 * R))
    _circle(ctx, hx - 0.62 * R, hy - 0.86 * R, 0.10 * R, trim, outline=False)
    _face(ctx, hx, hy, R, expr, mouth)


# ---------------------------------------------------------------- kiếm
def _sword(ctx, hand, ang, trim):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    tip = (hand[0] + d[0] * 44, hand[1] + d[1] * 44)
    grip = (hand[0] - d[0] * 7, hand[1] - d[1] * 7)
    _seg(ctx, grip, hand, 3, WOOD)
    _seg(ctx, (hand[0] + n[0] * 5, hand[1] + n[1] * 5), (hand[0] - n[0] * 5, hand[1] - n[1] * 5), 2, trim)
    _poly(ctx, [(hand[0] + n[0] * 2.4, hand[1] + n[1] * 2.4), tip,
                (hand[0] - n[0] * 2.4, hand[1] - n[1] * 2.4)], IRON, lw=1.0)
    _seg(ctx, (hand[0] + d[0] * 10 + n[0] * 0.8, hand[1] + d[1] * 10 + n[1] * 0.8),
         (tip[0] - d[0] * 6 + n[0] * 0.8, tip[1] - d[1] * 6 + n[1] * 0.8), 0.9, WHITE, outline=False)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, K, anim, ph, expr, mouth):
    p = pose(anim, ph, "slash")
    cloth, black, trim, skin = K["cloth"], K["black"], K["trim"], K["skin"]
    skirt = shade(cloth, 0.70)
    dark_cloth = shade(cloth, 0.62)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"]) if not p["sit"] else (0, -28)
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)

    def leg(lg, col):
        if p["sit"]:
            k = (hip[0] + 20, hip[1]); f = (hip[0] + 26, hip[1] + 22)
        else:
            k = _pt(hip, lg[0], 25)
            f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 7, col)
        _seg(ctx, k, f, 6.5, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 8, f[1] - 2), (f[0] + 8, f[1] + 3), (f[0] - 3, f[1] + 3)],
              black, lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 14)
        h = _pt(e, a[0] + a[1], 14)
        _seg(ctx, sh, e, 6, col)
        _seg(ctx, e, h, 5, col)
        _circle(ctx, h[0], h[1], 3, skin, lw=1)
        return h, a[0] + a[1]

    # chân xa, cánh tay xa + kiếm
    leg(p["legB"], shade(TRAIL, 0.8))
    hB, aB = arm(p["armB"], shade(cloth, 0.8))
    _sword(ctx, hB, aB, trim)
    # thân áo chẽn đỏ, mặt phải tối (nguồn sáng trên-trái)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 9 * n[0], hip[1] - 9 * n[1]), (hip[0] + 9 * n[0], hip[1] + 9 * n[1]),
             (sh[0] + 8 * n[0], sh[1] + 8 * n[1]), (sh[0] - 8 * n[0], sh[1] - 8 * n[1])]
    _poly(ctx, torso, cloth, lw=1.6)
    side = [(hip[0] + 3 * n[0], hip[1] + 3 * n[1]), (hip[0] + 9 * n[0], hip[1] + 9 * n[1]),
            (sh[0] + 8 * n[0], sh[1] + 8 * n[1]), (sh[0] + 3 * n[0], sh[1] + 3 * n[1])]
    _poly(ctx, side, dark_cloth, outline=False)
    lit = mix(cloth, (1, 1, 1), 0.28)
    _seg(ctx, (sh[0] - 5 * n[0] - 2, sh[1] - 2), (hip[0] - 5 * n[0] - 2, hip[1] - 2), 2.5, lit, outline=False)
    # chẽn tối với viền vàng mảnh (không còn kiểu siêu anh hùng)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 8 * n[0] - 3 * n[1], mid[1] - 8 * n[1] + 3 * n[0]),
            (mid[0] + 8 * n[0] - 3 * n[1], mid[1] + 8 * n[1] + 3 * n[0]),
            (sh[0] + 8 * n[0] + 1 * n[1], sh[1] + 8 * n[1]), (sh[0] - 8 * n[0], sh[1] - 8 * n[1])]
    _poly(ctx, vest, black, lw=1.2)
    _seg(ctx, (sh[0] + 2 * n[0], sh[1] + 2 * n[1]), (mid[0] + 2 * n[0], mid[1] + 2 * n[1]), 1.2, trim, outline=False)
    # dải thắt lưng đỏ sẫm chéo ngang eo (chi tiết áo Tây Sơn)
    wa = (hip[0] + 1 * n[0], hip[1] + 1 * n[1])
    _seg(ctx, (wa[0] - 10 * n[0] - 1, wa[1] - 1), (wa[0] + 10 * n[0] + 1, wa[1] + 1), 3.5, SASH, outline=False)
    # váy đỏ sẫm, mép phải tối
    _poly(ctx, [(hip[0] - 11, hip[1] - 2), (hip[0] + 11, hip[1] - 2), (hip[0] + 17, hip[1] + 30),
                (hip[0] - 17, hip[1] + 30)], skirt, lw=1.5)
    _poly(ctx, [(hip[0] + 5, hip[1] - 1), (hip[0] + 11, hip[1] - 1), (hip[0] + 17, hip[1] + 29),
                (hip[0] + 10, hip[1] + 29)], dark_cloth, outline=False)
    _seg(ctx, (hip[0] - 17, hip[1] + 29), (hip[0] + 17, hip[1] + 29), 2.5, trim, outline=False)
    leg(p["legF"], TRAIL)
    # cổ, đầu
    _seg(ctx, sh, head, 5, shade(skin, 0.9), outline=False)
    _head(ctx, head[0], head[1], 9.5, K, expr, mouth, ph)
    hF, aF = arm(p["armF"], cloth)
    _sword(ctx, hF, aF, trim)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, K, ph, expr, mouth):
    cloth, black, trim, skin = K["cloth"], K["black"], K["trim"], K["skin"]
    sway = 1.5 * math.sin(TAU * ph)
    # kiếm sau vai
    _seg(ctx, (-46, 6), (-60, -18), 3, WOOD)
    _seg(ctx, (46, 6), (60, -18), 3, WOOD)
    _seg(ctx, (-60, -18), (-70, -40), 2.5, IRON)
    _seg(ctx, (60, -18), (70, -40), 2.5, IRON)
    # vai và ngực áo đỏ
    _poly(ctx, [(-48, 60), (-46, 6), (-30, -10), (0, -14), (30, -10), (46, 6), (48, 60)], cloth, lw=2)
    _poly(ctx, [(20, 60), (30, 6), (46, 6), (48, 60)], shade(cloth, 0.62), outline=False)
    _poly(ctx, [(-30, 60), (-24, 6), (0, 14), (24, 6), (30, 60)], black, lw=1.6)
    _seg(ctx, (-24, 6), (0, 14), 1.6, trim, outline=False)
    _seg(ctx, (24, 6), (0, 14), 1.6, trim, outline=False)
    _seg(ctx, (0, 14), (0, 60), 1.2, trim, outline=False)
    # dải thắt lưng ở ngực dưới (ngắt cận cảnh)
    _seg(ctx, (-30, 52), (30, 52), 4, SASH, outline=False)
    lit = mix(cloth, (1, 1, 1), 0.28)
    _seg(ctx, (-38, 10), (-40, 50), 3, lit, outline=False)
    # rim light bên phải mép áo
    _seg(ctx, (44, 12), (46, 50), 1.6, mix(cloth, (1, 0.9, 0.8), 0.45), outline=False)
    # cổ và đầu
    _poly(ctx, [(-8, -10), (8, -10), (10, -26), (-10, -26)], shade(skin, 0.85), lw=1.2)
    _head(ctx, sway, -44, 26, K, expr, mouth, ph)


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    K = _kit(kit)
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in VIS:
        mouth = "X"
    if view == "bust":
        _bust(ctx, K, ph, expr, mouth)
        return
    if anim not in ("idle", "walk", "run", "attack", "die", "dead"):
        anim = "idle"
    if anim != "dead":
        _shadow(ctx, 0.0)
    _full(ctx, K, anim, ph, expr, mouth)
