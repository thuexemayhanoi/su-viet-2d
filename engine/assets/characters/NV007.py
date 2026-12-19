# -*- coding: utf-8 -*-
"""NV007 - Lạc tướng Cổ Loa (Âu Lạc, khoảng 208–179 TCN).
Kiểu cắt giấy 2D, vẽ bằng cairo. Gốc tọa độ view="full" ở điểm chạm đất, mặt quay sang phải.
view="bust": gốc ở giữa ngực, đầu cao khoảng 60 đơn vị."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV007", "ten": "Lạc tướng Cổ Loa", "height": 1.0}

TAU = math.tau
LD = 2.2                      # độ lệch bóng: ánh sáng từ trên-trái, bóng đổ xuống phải-dưới
CLOAK = hex2rgb("#8B5A2B")    # màu đặc trưng của nhân vật
HAIR = (0.08, 0.06, 0.05)
BRONZE = (0.70, 0.56, 0.25)
WOOD = (0.45, 0.30, 0.15)
INK = (0.12, 0.08, 0.05)

# (độ dài xương mày phía trong, phía ngoài) theo biểu cảm
BROW = {"neutral": (-4.8, -5.0), "angry": (-3.0, -6.2), "determined": (-4.2, -5.6),
        "sad": (-6.0, -4.6), "shout": (-6.2, -7.0), "smile": (-5.0, -5.4), "fear": (-6.6, -7.2)}
EYE_H = {"neutral": 1.2, "angry": 0.8, "determined": 0.8, "sad": 1.0,
         "shout": 1.9, "smile": 0.7, "fear": 1.9}
CORNER = {"neutral": 0.0, "angry": 0.4, "determined": 0.0, "sad": 1.4,
          "shout": 0.0, "smile": -1.6, "fear": 0.6}
# khẩu hình: (nửa rộng, độ mở, tròn môi, có răng trên)
VIS = {"X": (1.6, 0.0, False, False), "A": (2.0, 2.6, False, False),
       "E": (2.6, 1.4, False, False), "I": (2.4, 0.7, False, False),
       "O": (1.1, 1.6, True, False), "U": (0.9, 1.0, True, False),
       "F": (2.0, 0.9, False, True)}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


# ---------------------------------------------------------------- hình khối có bóng
def _poly_path(ctx, pts, dx=0.0, dy=0.0):
    ctx.new_path()
    ctx.move_to(pts[0][0] + dx, pts[0][1] + dy)
    for x, y in pts[1:]:
        ctx.line_to(x + dx, y + dy)
    ctx.close_path()


def _lit_poly(ctx, pts, base, lw=1.8, dark=0.6):
    """Mảng phẳng: phần khuất là lát ở cạnh phải-dưới (cắt bằng clip), thêm dải sáng mép trên-trái."""
    ctx.save()
    _poly_path(ctx, pts); ctx.clip()
    _c(ctx, shade(base, dark)); ctx.paint()
    _poly_path(ctx, pts, -LD, -LD); _c(ctx, base); ctx.fill()
    _poly_path(ctx, pts, -LD * 2.2, -LD * 2.2); _c(ctx, shade(base, 1.12), 0.55); ctx.set_line_width(2.5)
    ctx.stroke()
    ctx.restore()
    _poly_path(ctx, pts); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _circ_path(ctx, x, y, r, dx=0.0, dy=0.0):
    ctx.new_path(); ctx.arc(x + dx, y + dy, r, 0, TAU); ctx.close_path()


def _lit_circle(ctx, x, y, r, base, lw=1.6, dark=0.6):
    ctx.save()
    _circ_path(ctx, x, y, r); ctx.clip()
    _c(ctx, shade(base, dark)); ctx.paint()
    _circ_path(ctx, x, y, r, -LD, -LD); _c(ctx, base); ctx.fill()
    ctx.restore()
    _circ_path(ctx, x, y, r); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _ell(ctx, x, y, rx, ry, rgb, lw=1.0, outline=True, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb, a)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _shadow(ctx, rx):
    """Bóng dưới chân: ellipse mờ dẹt."""
    ctx.save(); ctx.scale(rx, rx * 0.16); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.30); ctx.fill()


def _band_path(ctx, r, a0, a1):
    ctx.new_path(); ctx.arc(0, 0, r, math.radians(a0), math.radians(a1))


# ---------------------------------------------------------------- khuôn mặt + mũ lông chim
def _feather(ctx, b, u, perp, L, col):
    m1 = (b[0] + u[0] * L * 0.35 + perp[0] * 1.6, b[1] + u[1] * L * 0.35 + perp[1] * 1.6)
    m2 = (b[0] + u[0] * L * 0.7 - perp[0] * 1.2, b[1] + u[1] * L * 0.7 - perp[1] * 1.2)
    tip = (b[0] + u[0] * L + perp[0] * 0.6, b[1] + u[1] * L + perp[1] * 0.6)

    def path():
        ctx.new_path(); ctx.move_to(*b); ctx.curve_to(m1[0], m1[1], m2[0], m2[1], tip[0], tip[1])
    path(); ctx.set_line_width(3.6); _c(ctx, OUTLINE); ctx.stroke()
    path(); ctx.set_line_width(2.2); _c(ctx, col); ctx.stroke()


def _face(ctx, expr, mouth, skin, trim):
    # tai
    _ell(ctx, -1.2, 1.2, 1.9, 2.6, shade(skin, 0.85), lw=1.1)
    # mắt xa (dấu ấn 3/4) và mắt gần
    eh = EYE_H.get(expr, 1.2)
    for ex, ey, rx in ((0.2, -1.7, 1.0), (4.4, -1.6, 1.6)):
        _ell(ctx, ex, ey, rx, eh if rx > 1.2 else eh * 0.8, (0.96, 0.94, 0.9), lw=0.8)
        _circle_fill(ctx, ex + 0.4, ey + 0.1, 0.8, HAIR)
    # lông mày
    bi, bo = BROW.get(expr, BROW["neutral"])
    _seg(ctx, (2.2, bi), (7.6, bo), 1.3, HAIR, outline=False)
    # mũi
    _poly(ctx, [(8.6, -0.8), (10.8, 2.7), (8.6, 3.1)], skin, lw=1.0)
    # ria mép: nằm sát dưới mũi, cao hơn miệng
    _seg(ctx, (5.2, 2.5), (9.4, 2.7), 1.3, HAIR, outline=False)
    _mouth(ctx, VIS.get(mouth, VIS["X"]), expr)
    # râu cằm: nằm DƯỚI khẩu hình để không che miệng
    _poly(ctx, [(4.4, 9.2), (9.4, 9.2), (8.0, 13.2), (5.6, 13.2)], (0.14, 0.10, 0.08), outline=False)


def _circle_fill(ctx, x, y, r, rgb):
    ctx.arc(x, y, r, 0, TAU); _c(ctx, rgb); ctx.fill()


def _mouth(ctx, vis, expr):
    w, h, rnd, teeth = vis
    cy = CORNER.get(expr, 0.0)
    if expr == "shout":
        w, h = max(w, 2.0), max(h, 4.2)
    elif expr == "fear":
        w, h = max(w, 1.6), max(h, 3.0)
    mx, my = 7.0, 5.4
    if h < 0.3:   # môi khép: đường cong theo khóe miệng
        ctx.new_path()
        ctx.move_to(mx - w, my + cy)
        ctx.curve_to(mx - w * 0.4, my + cy * 0.5 + 0.5, mx + w * 0.4, my + cy * 0.5 + 0.5, mx + w, my + cy)
        ctx.set_line_width(0.9); _c(ctx, INK); ctx.stroke()
        return
    rx, ry = (h / 2, h / 2) if rnd else (w, h / 2)
    if rnd:
        rx = w
    _ell(ctx, mx, my + cy * 0.5, rx, ry, (0.28, 0.07, 0.07), lw=0.6)
    if teeth:   # răng trên chạm môi dưới (âm F)
        _poly(ctx, [(mx - w * 0.8, my + cy * 0.5 - ry + 0.1), (mx + w * 0.8, my + cy * 0.5 - ry + 0.1),
                    (mx + w * 0.8, my + cy * 0.5 - ry + 0.8), (mx - w * 0.8, my + cy * 0.5 - ry + 0.8)],
              (0.97, 0.95, 0.90), outline=False)


def _head(ctx, hc, k, expr, mouth, skin, armor, trim):
    """Đầu + mũ lông chim, vẽ trong hệ đơn vị 10 (đầu bán kính 10) đã scale theo k."""
    ctx.save(); ctx.translate(hc[0], hc[1]); ctx.scale(k, k)
    _circle_fill(ctx, -8.6, -3.0, 3.4, HAIR)                  # búi tóc sau gáy
    for i, deg in enumerate((196, 210, 224, 238, 252)):      # lông chim cắm trên mũ
        t = math.radians(deg)
        u = (math.cos(t), math.sin(t))
        perp = (-u[1], u[0])
        L = 14 + (i % 2) * 5 + (2 if i == 2 else 0)
        b = (9.0 * u[0], 9.0 * u[1])
        col = (0.95, 0.92, 0.84) if i % 2 == 0 else mix(trim, (1, 1, 1), 0.25)
        _feather(ctx, b, u, perp, L, col)
    _lit_circle(ctx, 0, 0, 10, skin, lw=1.4)
    # mũ da bọc đầu: vành da + dải vàng viền
    _band_path(ctx, 9.6, 192, 348)
    ctx.set_line_width(5.2); _c(ctx, OUTLINE); ctx.stroke()
    _band_path(ctx, 9.6, 192, 348)
    ctx.set_line_width(3.4); _c(ctx, armor); ctx.stroke()
    _band_path(ctx, 9.6, 205, 335)
    ctx.set_line_width(0.9); _c(ctx, trim); ctx.stroke()
    _face(ctx, expr, mouth, skin, trim)
    ctx.restore()


# ---------------------------------------------------------------- thân và tay
def _arm(ctx, sh, a, sleeve, skin):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    _seg(ctx, sh, e, 7, sleeve)
    _seg(ctx, e, h, 6, sleeve)
    _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
    return h, a[0] + a[1]


def _leg(ctx, hip, lg, col, shoe):
    k = _pt(hip, lg[0], 25)
    f = _pt(k, lg[0] - lg[1], 24)
    _seg(ctx, hip, k, 9, col)
    _seg(ctx, k, f, 8, col)
    _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)], shoe, lw=1)


def _torso(ctx, hip, sh, lean, cloth, armor, trim):
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    body = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
            (sh[0] + 10 * n[0], sh[1] + 10 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])]
    _lit_poly(ctx, body, cloth)
    # áo giáp da kết lá (vest): khung + các đường ghép
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 10 * n[0] + 2 * n[1], sh[1] + 10 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])]
    _lit_poly(ctx, vest, armor, lw=1.5)
    for i in range(1, 3):
        t = i / 3
        a1 = (vest[0][0] + (vest[3][0] - vest[0][0]) * t, vest[0][1] + (vest[3][1] - vest[0][1]) * t)
        a2 = (vest[1][0] + (vest[2][0] - vest[1][0]) * t, vest[1][1] + (vest[2][1] - vest[1][1]) * t)
        _seg(ctx, a1, a2, 1, shade(armor, 0.7), outline=False)
    # viền vàng cổ áo và điểm hoa văn trống đồng
    _seg(ctx, (sh[0] - 8 * n[0], sh[1] - 8 * n[1]), (sh[0] + 8 * n[0], sh[1] + 8 * n[1]), 2, trim, outline=False)
    for i in range(4):
        t = 0.2 + i * 0.2
        p = (hip[0] + (sh[0] - hip[0]) * t, hip[1] + (sh[1] - hip[1]) * t)
        _circle(ctx, p[0], p[1], 1.1, trim, outline=False)


def _khố(ctx, hip, cloth, trim):
    _lit_poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2),
                    (hip[0] + 13, hip[1] + 14), (hip[0] - 13, hip[1] + 14)], cloth, lw=1.4)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, trim, outline=False)


def _spear(ctx, h, ang, bronze_col):
    """Giáo đồng: thân gỗ, mũi đồng lá."""
    fa = math.radians(ang - 8)
    f = (math.sin(fa), math.cos(fa))
    n = (-f[1], f[0])
    back = (h[0] - f[0] * 40, h[1] - f[1] * 40)
    tip = (h[0] + f[0] * 88, h[1] + f[1] * 88)
    _seg(ctx, back, tip, 3, WOOD)
    _seg(ctx, (tip[0] - f[0] * 2, tip[1] - f[1] * 2), (tip[0] - f[0] * 7, tip[1] - f[1] * 7), 3.5, bronze_col)
    _poly(ctx, [(tip[0] + f[0] * 15, tip[1] + f[1] * 15),
                (tip[0] + n[0] * 4.5 - f[0] * 2, tip[1] + n[1] * 4.5 - f[1] * 2),
                (tip[0] - n[0] * 4.5 - f[0] * 2, tip[1] - n[1] * 4.5 - f[1] * 2)], bronze_col, lw=1.2)
    _seg(ctx, (back[0] + f[0] * 6, back[1] + f[1] * 6), (back[0] + f[0] * 8, back[1] + f[1] * 8), 4, (1.0, 0.70, 0.0), outline=False)


def _shield(ctx, c, trim):
    """Khiên mây đan (rattan_round) với núm đồng ở giữa."""
    _lit_circle(ctx, c[0], c[1], 16, (0.62, 0.48, 0.25))
    for r in (11, 6):
        ctx.new_path(); ctx.arc(c[0], c[1], r, 0, TAU); ctx.set_line_width(1.1); _c(ctx, (0.40, 0.28, 0.12)); ctx.stroke()
    _circle(ctx, c[0], c[1], 3.2, trim, lw=1)


def _cloak(ctx, sh, hip, ph, anim):
    sw = 4 * math.sin(TAU * ph) if anim in ("walk", "run") else 0
    pts = [(sh[0] - 6, sh[1] - 4), (sh[0] + 4, sh[1] - 4), (sh[0] + 6, sh[1] + 10),
           (hip[0] - 18 + sw, hip[1] + 26), (hip[0] - 34 + sw, hip[1] + 18), (sh[0] - 14, sh[1] + 2)]
    _lit_poly(ctx, pts, CLOAK, lw=1.6)


# ---------------------------------------------------------------- chế độ vẽ
def _draw_full(ctx, kit, anim, ph, expr, mouth, cols):
    cloth, armor, trim, skin = cols
    p = pose(anim, ph, "thrust")
    dead = anim in ("die", "dead")
    _shadow(ctx, 60 if dead else 38)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    hc = _pt(sh, 180 + lean, 12)
    # tay xa + khiên (sau thân)
    hB, aB = _arm(ctx, sh, p["armB"], shade(cloth, 0.8), skin)
    _shield(ctx, (hB[0] + 4, hB[1] - 4), trim)
    _leg(ctx, hip, p["legB"], shade(skin, 0.8), (0.15, 0.10, 0.07))
    _cloak(ctx, sh, hip, ph, anim)
    _torso(ctx, hip, sh, lean, cloth, armor, trim)
    _khố(ctx, hip, cloth, trim)
    _leg(ctx, hip, p["legF"], skin, (0.15, 0.10, 0.07))
    _seg(ctx, sh, _pt(sh, 180 + lean, 6), 6, shade(skin, 0.85))
    _head(ctx, hc, 1.05, expr, mouth, skin, armor, trim)
    # tay gần + giáo đồng
    hF, aF = _arm(ctx, sh, p["armF"], cloth, skin)
    _spear(ctx, hF, aF, BRONZE)
    ctx.restore()


def _draw_bust(ctx, kit, ph, expr, mouth, cols):
    cloth, armor, trim, skin = cols
    k = 2.1
    hc = (0, -50)
    _cloak(ctx, (0, -24), (0, -2), ph, "idle")
    # cổ + vai + áo
    _lit_poly(ctx, [(-8, -34), (8, -34), (9, -20), (-9, -20)], shade(skin, 0.9), lw=1.4)
    # bóng đổ của đầu lên cổ và vai (nguồn sáng trên-trái)
    _ell(ctx, 3, -31, 12, 4, (0, 0, 0), outline=False, a=0.28)
    _lit_poly(ctx, [(-44, -22), (-22, -30), (22, -30), (44, -22), (50, 20), (-50, 20)], cloth, lw=2.0)
    _lit_poly(ctx, [(-30, -24), (30, -24), (34, 20), (-34, 20)], armor, lw=1.6)
    for i in range(3):
        y = -12 + i * 9
        _seg(ctx, (-30 + i * 2, y), (30 - i * 2, y), 1.0, shade(armor, 0.7), outline=False)
    _seg(ctx, (-44, -20), (44, -20), 3, trim, outline=False)
    _circle(ctx, -40, -18, 6, cloth, lw=1.4)
    _circle(ctx, 40, -18, 6, cloth, lw=1.4)
    _head(ctx, hc, k, expr, mouth, skin, armor, trim)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ NV007. view="full": toàn thân (gốc = điểm chạm đất). view="bust": cận cảnh (gốc = giữa ngực)."""
    kit = kit or {}
    cloth = hex2rgb(kit.get("mau_ao", "#8D6E63"))
    armor = hex2rgb(kit.get("mau_giap", "#A1887F"))
    trim = hex2rgb(kit.get("mau_vien", "#FFB300"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    cols = (cloth, armor, trim, skin)
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _draw_bust(ctx, kit, ph, expr, mouth, cols)
    else:
        _draw_full(ctx, kit, anim, ph, expr, mouth, cols)
    ctx.restore()
