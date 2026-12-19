# -*- coding: utf-8 -*-
"""NV027 Phạm Tu - tướng Vạn Xuân (542–544), già, giáp đỏ, cầm đao lớn.
Quy ước: gốc = điểm chạm đất (view full) hoặc giữa ngực (view bust). Mặt quay sang phải.
Ánh sáng: một nguồn phía trên-bên trái; mặt tối đổ về phải/dưới; bóng đổ lệch sang phải."""
import math
from engine.rig import _seg, _poly, _circle, _pt, pose, _weapon, hex2rgb, shade, OUTLINE

META = {"id": "NV027", "ten": "Phạm Tu", "height": 1.0}

TAU = math.tau
MAU_TUONG = "#922B21"
HAIR = (0.84, 0.82, 0.80)
HAIR_DARK = (0.52, 0.50, 0.50)
BEARD = (0.93, 0.86, 0.74)                 # râu ngà ấm, tách khỏi tóc bạc lạnh
BEARD_SH = (0.62, 0.52, 0.42)
BROW = (0.24, 0.17, 0.15)
DARK = (0.22, 0.07, 0.06)
TEETH = (0.97, 0.95, 0.88)
BRONZE = (0.66, 0.50, 0.22)
EYE_W = (0.98, 0.96, 0.92)
RIM = (1.0, 0.92, 0.70)
WRINKLE = (0.45, 0.30, 0.22)

# (chiều rộng nửa, chiều cao nửa tối thiểu, kiểu) — tăng kích thước để đọc ở cỡ nhỏ
VIS = {
    "X": (2.8, 0.45, "line"),
    "A": (3.0, 4.2, "poly"),
    "E": (3.4, 2.8, "poly"),
    "I": (3.6, 1.4, "poly"),
    "O": (2.0, 3.6, "round"),
    "U": (1.5, 2.2, "round"),
    "F": (2.8, 1.4, "teeth"),
}

# bi: lông mày trong; bo: lông mày ngoài; eo: mở mắt; mc: độ cong miệng; mh: mở miệng;
# lid: mí trên sụp; wr: nếp trán/nếp má; hd: độ nghiêng đầu (rad)
EXPR = {
    "neutral":    dict(bi=0.0,  bo=0.0,  eo=1.0,  mc=0.0,  mh=1.0, lid=0.0,  wr=0.0,  hd=0.0),
    "angry":      dict(bi=2.2,  bo=-1.0, eo=0.6,  mc=0.9,  mh=1.0, lid=0.9,  wr=1.0,  hd=-0.05),
    "determined": dict(bi=1.1,  bo=-0.4, eo=0.8,  mc=0.2,  mh=1.0, lid=0.4,  wr=0.5,  hd=-0.02),
    "sad":        dict(bi=-2.0, bo=1.2,  eo=0.9,  mc=1.6,  mh=0.8, lid=0.3,  wr=0.6,  hd=0.08),
    "shout":      dict(bi=1.2,  bo=-1.2, eo=1.3,  mc=0.3,  mh=1.8, lid=-0.2, wr=0.8,  hd=-0.08),
    "smile":      dict(bi=-0.4, bo=-0.6, eo=0.5,  mc=-1.4, mh=0.9, lid=0.5,  wr=0.7,  hd=0.04),
    "fear":       dict(bi=-2.2, bo=-1.8, eo=1.5,  mc=0.7,  mh=1.5, lid=-0.4, wr=0.4,  hd=0.10),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _path_poly(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _lit_poly(ctx, pts, col, lw=2.0, rim=True):
    """Đa giác: mặt tối bên phải, viền sáng cạnh trái (nguồn trên-trái)."""
    _poly(ctx, pts, col, lw=lw)
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, x1 = min(xs), max(xs)
    cut = x0 + (x1 - x0) * 0.55
    ctx.save()
    _path_poly(ctx, pts); ctx.clip()
    ctx.rectangle(cut, min(ys) - 5, x1 - cut + 20, max(ys) - min(ys) + 20)
    _c(ctx, shade(col, 0.72)); ctx.fill()
    if rim:
        ctx.rectangle(x0 - 5, min(ys) - 5, 2.2, max(ys) - min(ys) + 10)
        _c(ctx, RIM, 0.35); ctx.fill()
    ctx.restore()
    _path_poly(ctx, pts); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _lit_circle(ctx, x, y, r, col, lw=2.0):
    ctx.save()
    ctx.arc(x, y, r, 0, TAU); ctx.clip()
    _c(ctx, shade(col, 0.70)); ctx.paint()
    ctx.arc(x - 0.2 * r, y - 0.2 * r, r * 0.9, 0, TAU)
    _c(ctx, col); ctx.fill()
    ctx.restore()
    ctx.arc(x, y, r, 0, TAU); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _hat(ctx, hx, hy, k, kit):
    """Mũ chóp đồng, đặt trên tóc bạc."""
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    pts = [(hx - 10 * k, hy - 7 * k), (hx + 10 * k, hy - 7 * k),
           (hx + 3 * k, hy - 16 * k), (hx - 3 * k, hy - 17 * k)]
    _lit_poly(ctx, pts, BRONZE, lw=1.8)
    _seg(ctx, (hx - 10.5 * k, hy - 7 * k), (hx + 10.5 * k, hy - 7 * k), 1.4 * k, trim, outline=False)
    _circle(ctx, hx + 0.5 * k, hy - 17 * k, 1.6 * k, trim, lw=0.9)


def _mouth(ctx, hx, hy, k, vis, ex):
    w2, h, shape = VIS[vis]
    cx, cy = hx + 4.6 * k, hy + 6.0 * k
    base = cy + ex["mc"] * 0.6 * k
    hh = max(h * ex["mh"] * k / 2, 0.55 * k)
    cy_corner = base + ex["mc"] * 0.5 * k
    L = (cx - w2 * k, cy_corner); R = (cx + w2 * k, cy_corner)
    if shape == "line":
        _seg(ctx, L, R, 1.6 * k, DARK, outline=False)
        return
    if shape == "round":
        ctx.save()
        ctx.translate(cx, base); ctx.scale(w2 * k, hh)
        ctx.arc(0, 0, 1, 0, TAU)
        ctx.restore()
        _c(ctx, DARK); ctx.fill_preserve()
        ctx.set_line_width(1.0); _c(ctx, OUTLINE); ctx.stroke()
        return
    T = (cx, base - hh); B = (cx, base + hh)
    _poly(ctx, [L, T, R, B], DARK, lw=1.1)
    if shape == "teeth":
        _poly(ctx, [(L[0] + 0.4 * k, base - hh), (R[0] - 0.4 * k, base - hh),
                    (R[0] - 0.4 * k, base - hh + 1.2 * k), (L[0] + 0.4 * k, base - hh + 1.2 * k)],
              TEETH, outline=False)


def _head(ctx, hx, hy, k, kit, ex, vis, skin):
    R = 9.5 * k
    _lit_circle(ctx, hx, hy, R, skin, lw=2.0)
    # tóc bạc: phủ sau và đỉnh đầu, có sợi tối để tách khối
    ctx.move_to(hx - R * 0.98, hy + 1.5 * k)
    ctx.arc(hx, hy, R + 0.6, 0.78 * math.pi, 1.78 * math.pi)
    ctx.line_to(hx + 6.5 * k, hy - 3.5 * k)
    ctx.curve_to(hx + 1 * k, hy - 5.2 * k, hx - 3 * k, hy - 5.0 * k, hx - 6.8 * k, hy - 1.5 * k)
    ctx.close_path()
    _c(ctx, HAIR); ctx.fill_preserve()
    ctx.set_line_width(1.6); _c(ctx, OUTLINE); ctx.stroke()
    for i in range(3):
        d = i * 2.2 * k
        _seg(ctx, (hx - 7.0 * k + d, hy - 4.0 * k), (hx - 2.5 * k + d, hy - 7.5 * k), 0.8 * k, HAIR_DARK, outline=False)
    _seg(ctx, (hx - 8.0 * k, hy + 0.5 * k), (hx - 6.5 * k, hy + 4.5 * k), 1.8 * k, HAIR, outline=True)
    # tai
    _circle(ctx, hx - 0.8 * k, hy + 1.6 * k, 1.9 * k, shade(skin, 0.9), lw=1.0)
    # nếp trán và nếp má theo cảm xúc
    if ex["wr"] > 0:
        for j in range(2):
            y = hy - (3.6 + j * 1.5) * k
            _seg(ctx, (hx + 1.0 * k, y), (hx + 5.0 * k, y - 0.2 * k), 0.5 * k * ex["wr"], WRINKLE, outline=False)
        _seg(ctx, (hx + 6.6 * k, hy + 1.2 * k), (hx + 7.4 * k, hy + 3.4 * k), 0.6 * k * ex["wr"], WRINKLE, outline=False)
    # mắt: to hơn, có mí trên sụp theo cảm xúc, đồng tử và mí dưới
    for ex_x, ins in ((2.6, 1), (6.0, -1)):
        x = hx + ex_x * k; y = hy + 0.4 * k
        hh = (0.8 + 0.6 * ex["eo"]) * k
        _poly(ctx, [(x - 2.0 * k, y), (x, y - hh), (x + 2.0 * k, y), (x, y + hh)], EYE_W, lw=1.0)
        _circle(ctx, x + 0.3 * k * ins, y + 0.2 * k, 0.9 * k, (0.08, 0.05, 0.04), outline=False)
        # mí trên (sụp khi giận/buồn, mở khi sợ)
        lid_y = y - hh * (0.9 - 0.5 * ex["lid"])
        _seg(ctx, (x - 2.2 * k, lid_y), (x + 2.2 * k, lid_y), 1.3 * k, (0.15, 0.08, 0.06), outline=False)
        # mí dưới
        _seg(ctx, (x - 1.4 * k, y + hh * 0.8), (x + 1.4 * k, y + hh * 0.8), 0.5 * k, shade(skin, 0.6), outline=False)
        ox = x - ins * 2.2 * k
        _seg(ctx, (ox, y - 0.5 * k), (ox - ins * 1.4 * k, y + 0.8 * k), 0.7 * k, shade(skin, 0.5), outline=False)
        inner = (x + ins * 1.5 * k, hy - 2.6 * k + ex["bi"] * k)
        outer = (x - ins * 1.5 * k, hy - 2.6 * k + ex["bo"] * k)
        _seg(ctx, inner, outer, 2.0 * k, BROW, outline=False)
    # mũi có bóng cạnh phải
    _seg(ctx, (hx + 4.0 * k, hy + 0.8 * k), (hx + 5.6 * k, hy + 3.0 * k), 1.2 * k, shade(skin, 0.68), outline=False)
    # râu cằm ngà ấm có viền và bóng tối phía phải
    beard = [(-2.6, 9.6), (5.6, 9.4), (6.4, 10.8), (4.4, 15.6), (1.2, 17.8), (-2.2, 15.4), (-3.2, 11.6)]
    pts = [(hx + x * k, hy + y * k) for x, y in beard]
    _lit_poly(ctx, pts, BEARD, lw=1.5)
    _seg(ctx, (hx + 3.6 * k, hy + 11.0 * k), (hx + 2.4 * k, hy + 16.0 * k), 1.0 * k, BEARD_SH, outline=False)
    # ria mép tách riêng
    mus = [(hx + 1.8 * k, hy + 4.8 * k), (hx + 8.6 * k, hy + 4.4 * k),
           (hx + 8.2 * k, hy + 6.2 * k), (hx + 1.8 * k, hy + 6.4 * k)]
    _lit_poly(ctx, mus, BROW, lw=1.0)
    _mouth(ctx, hx, hy, k, vis, ex)
    _hat(ctx, hx, hy, k, kit)


def _shadow(ctx, dx, rx, a=0.30):
    ctx.save()
    ctx.translate(dx, 0); ctx.scale(1, 0.16)
    ctx.arc(0, 0, rx, 0, TAU)
    ctx.restore()
    _c(ctx, (0.08, 0.05, 0.03), a); ctx.fill()


def _draw_full(ctx, kit, anim, ph, ex, vis):
    cloth = hex2rgb(kit.get("mau_ao", "#A1371B"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    red = hex2rgb(MAU_TUONG)
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    pants = shade(cloth, 0.55)
    boot = (0.15, 0.10, 0.07)
    p = pose(anim, ph, "slash")
    _shadow(ctx, 14, 58)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)

    def leg(lg, col):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 10, col); _seg(ctx, k, f, 9, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 10, f[1] - 2), (f[0] + 10, f[1] + 3), (f[0] - 3, f[1] + 3)], boot, lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 8, col); _seg(ctx, e, h, 7, col)
        _circle(ctx, h[0], h[1], 3.6, skin, lw=1)
        return h, a[0] + a[1]

    leg(p["legB"], shade(pants, 0.85))
    hB, aB = arm(p["armB"], shade(cloth, 0.8))
    _weapon(ctx, "glaive", hB, aB, kit, 0.0, ph)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _lit_poly(ctx, torso, cloth)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _lit_poly(ctx, vest, red, lw=1.5)
    for i in range(1, 3):
        t = i / 3
        a1 = (vest[0][0] + (vest[3][0] - vest[0][0]) * t, vest[0][1] + (vest[3][1] - vest[0][1]) * t)
        a2 = (vest[1][0] + (vest[2][0] - vest[1][0]) * t, vest[1][1] + (vest[2][1] - vest[1][1]) * t)
        _seg(ctx, a1, a2, 1.2, shade(red, 0.6), outline=False)
    _lit_poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                    (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, trim, outline=False)
    leg(p["legF"], pants)
    _head(ctx, head[0], head[1], 1.0, kit, ex, vis, skin)
    arm(p["armF"], cloth)
    ctx.restore()


def _draw_bust(ctx, kit, ph, ex, vis):
    cloth = hex2rgb(kit.get("mau_ao", "#A1371B"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    red = hex2rgb(MAU_TUONG)
    breath = math.sin(TAU * ph)
    sway = math.sin(TAU * ph * 0.5)
    bob = 2.2 * breath                       # nhịp thở rõ hơn
    k = 3.2
    hx, hy = 0.0, -52 + bob
    # bóng đổ dưới bust, lệch phải theo nguồn sáng
    ctx.save(); ctx.translate(8, 44); ctx.scale(1, 0.14); ctx.arc(0, 0, 70, 0, TAU); ctx.restore()
    _c(ctx, (0.08, 0.05, 0.03), 0.30); ctx.fill()
    # vai: nâng nhẹ theo nhịp thở, có bóng tách khỏi thân
    for sgn in (-1, 1):
        dy = -breath * 2.0
        _lit_poly(ctx, [(sgn * 40, -24 + dy), (sgn * 58, -20 + dy), (sgn * 62, 36), (sgn * 46, 40)], cloth, lw=1.8)
        _seg(ctx, (sgn * 46, -22 + dy), (sgn * 46, 38), 2.0, shade(cloth, 0.55), outline=False)
    # cổ và bóng cằm đổ xuống cổ
    _lit_poly(ctx, [(-11, -40 + bob), (11, -40 + bob), (12, -18), (-12, -18)], shade(skin, 0.9), lw=1.5)
    _poly(ctx, [(-11, -40 + bob), (11, -40 + bob), (11, -35 + bob), (-11, -35 + bob)], shade(skin, 0.55), outline=False)
    # thân áo
    _lit_poly(ctx, [(-46, -22), (-14, -28), (14, -28), (46, -22), (56, 40), (-56, 40)], cloth)
    _lit_poly(ctx, [(-14, -30), (14, -30), (6, -12), (-6, -12)], shade(cloth, 0.8), lw=1.2)
    # giáp đỏ ngực
    _lit_poly(ctx, [(-32, -16), (32, -16), (30, 28), (-30, 28)], red, lw=2.0)
    for y in (-4, 8, 20):
        _seg(ctx, (-28, y), (28, y), 1.2, shade(red, 0.6), outline=False)
    _seg(ctx, (-33, -16), (33, -16), 2.4, hex2rgb("#FFD54F"), outline=False)
    # lá vai xếp lớp
    for sgn in (-1, 1):
        cx = sgn * 42
        for j, rr in enumerate((15, 12, 9)):
            arc = [(cx + sgn * rr * math.cos(a), -24 + j * 3 + rr * 0.8 * math.sin(a))
                   for a in [math.pi * (i / 8) for i in range(9)]]
            _lit_poly(ctx, [(cx - sgn * rr, -24 + j * 3)] + arc[1:], red if j % 2 == 0 else shade(red, 0.8), lw=1.4)
    # đầu nghiêng nhẹ theo cảm xúc và nhịp thở
    ctx.save(); ctx.translate(hx, hy + 8 * k * 0.1); ctx.rotate(ex["hd"] + 0.02 * sway)
    ctx.translate(-hx, -(hy + 8 * k * 0.1))
    _head(ctx, hx, hy, k, kit, ex, vis, skin)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    ex = EXPR.get(expr, EXPR["neutral"])
    vis = mouth if mouth in VIS else "X"
    ctx.save()
    if view == "bust":
        _draw_bust(ctx, kit, ph, ex, vis)
    else:
        _draw_full(ctx, kit, anim, ph, ex, vis)
    ctx.restore()
