# -*- coding: utf-8 -*-
"""NV058 - Trinh sát Bạch Đằng (năm 938). Vẽ cutout 2D bằng cairo.

Quy ước: view="full" gốc ở điểm chạm đất, 100 đơn vị = 1,8 m, nhìn sang phải.
view="bust" gốc ở giữa ngực, đầu cao khoảng 60 đơn vị (phóng to K = 3,15).
Ánh sáng: mặt trời buổi sáng, nguồn ở phía trên-trái; mặt tối ở phía phải/dưới.
Chỉ dùng math, cairo và các hàm tiện ích của engine.rig."""
import math
from engine.rig import pose, hex2rgb, shade, mix, OUTLINE, _pt

META = {"id": "NV058", "ten": "Trinh sát Bạch Đằng", "height": 1.0}

TAU = math.tau
CHAR = hex2rgb("#2E86C1")            # màu nhân vật: dải thắt lưng, băng buộc
INK = (0.08, 0.06, 0.05)             # tóc, lông mày
BRONZE = (0.72, 0.55, 0.25)          # nón đồng
WOOD = (0.42, 0.28, 0.16)
IRON = (0.80, 0.82, 0.84)
LIGHT = (-0.55, -0.83)               # hướng về nguồn sáng (phía trên-trái)
K_BUST = 3.15

# Khẩu hình tiếng Việt: (độ rộng, độ mở, môi tròn, có răng)
VISEME = {
    "A": (0.42, 0.44, False, False),
    "E": (0.36, 0.26, False, False),
    "I": (0.46, 0.10, False, False),
    "O": (0.26, 0.36, True, False),
    "U": (0.22, 0.20, True, False),
    "F": (0.36, 0.09, False, True),
    "X": (0.32, 0.00, False, False),
}
# Biểu cảm: (độ mở mắt, lông mày trong, lông mày ngoài, khóe miệng, nghiêng mí)
EXPR = {
    "neutral":    (1.00, 0.00, 0.00, 0.0, 0.0),
    "angry":      (0.55, 0.22, -0.08, -0.6, 0.7),
    "determined": (0.70, 0.08, 0.00, 0.0, 0.3),
    "sad":        (0.85, -0.20, 0.04, -1.0, -0.6),
    "shout":      (1.25, 0.18, -0.08, 0.0, 0.0),
    "smile":      (0.45, -0.02, -0.02, 1.0, 0.0),
    "fear":       (1.35, -0.14, -0.14, 0.0, -0.2),
}


# ---------------------------------------------------------------- nguyên thủy
def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _seg(ctx, p, q, w, rgb, outline=True):
    ctx.set_line_cap(1)
    if outline:
        ctx.set_line_width(w + 2.6); _c(ctx, OUTLINE)
        ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()
    ctx.set_line_width(w); _c(ctx, rgb)
    ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()


def _poly(ctx, pts, rgb, lw=1.6, outline=True):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _circ(ctx, x, y, r, rgb, outline=True, lw=1.6):
    ctx.arc(x, y, r, 0, TAU)
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _ell(ctx, cx, cy, rx, ry, rgb, outline=True, lw=1.4):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(rx, max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _lit_poly(ctx, pts, col, lw=1.6):
    """Mảng phẳng: nền tối đổ khối; vùng sáng dịch VỀ phía nguồn sáng (trên-trái)."""
    _poly(ctx, pts, shade(col, 0.70), lw=lw)
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    dx, dy = LIGHT[0] * 1.6, LIGHT[1] * 1.6
    lit = [(cx + (p[0] - cx) * 0.8 + dx, cy + (p[1] - cy) * 0.8 + dy) for p in pts]
    _poly(ctx, lit, col, outline=False)


def _limb(ctx, p, q, w, col):
    _seg(ctx, p, q, w, shade(col, 0.72))
    o = (LIGHT[0] * w * 0.16, LIGHT[1] * w * 0.16)
    _seg(ctx, (p[0] + o[0], p[1] + o[1]), (q[0] + o[0], q[1] + o[1]), w * 0.6, col, outline=False)


# ---------------------------------------------------------------- mặt
def _eyes(ctx, hx, hy, R, expr):
    ex = EXPR.get(expr, EXPR["neutral"])
    openk, tilt = ex[0], ex[4]
    for i, dx in enumerate((-0.18, 0.40)):
        cx, cy = hx + dx * R, hy - 0.06 * R
        _ell(ctx, cx, cy, 0.20 * R, 0.13 * R * openk, (0.98, 0.96, 0.93), lw=0.9)
        # con ngươi nhìn về phía trước
        _circ(ctx, cx + 0.04 * R, cy + 0.01 * R, 0.09 * R, (0.07, 0.05, 0.04), outline=False)
        _circ(ctx, cx + 0.07 * R, cy - 0.02 * R, 0.03 * R, (1, 1, 1), outline=False)
        # mí trên nghiêng theo cảm xúc (giận: nghiêng vào trong)
        lid_y = cy - 0.13 * R * openk
        sgn = 1 if i == 0 else -1
        _seg(ctx, (cx - 0.22 * R, lid_y + tilt * 0.1 * R * sgn),
             (cx + 0.22 * R, lid_y - tilt * 0.1 * R * sgn), max(1.2, 0.08 * R), INK, outline=False)
        # mí dưới mờ để mắt có chiều sâu
        _seg(ctx, (cx - 0.14 * R, cy + 0.1 * R * openk), (cx + 0.14 * R, cy + 0.1 * R * openk),
             max(0.8, 0.04 * R), shade(INK, 1.4), outline=False)


def _brows(ctx, hx, hy, R, expr):
    _, ti, to, _, _ = EXPR.get(expr, EXPR["neutral"])
    for dx in (-0.18, 0.40):
        cx = hx + dx * R
        y_out = hy - 0.30 * R + to * R
        y_in = hy - 0.30 * R + ti * R
        _seg(ctx, (cx - 0.26 * R, y_out), (cx + 0.24 * R, y_in), max(1.4, 0.12 * R), INK, outline=False)


def _mouth(ctx, mx, my, R, expr, mouth):
    ex = EXPR.get(expr, EXPR["neutral"])
    corner = ex[3]
    if mouth in VISEME and mouth != "X":
        w, oh, rnd, teeth = VISEME[mouth]
    else:
        w, oh, rnd, teeth = {
            "neutral": (0.30, 0.0, False, False), "smile": (0.38, 0.0, False, False),
            "sad": (0.28, 0.0, False, False), "angry": (0.26, 0.0, False, False),
            "determined": (0.30, 0.0, False, False), "shout": (0.36, 0.46, False, False),
            "fear": (0.20, 0.30, True, False)}.get(expr, (0.30, 0.0, False, False))
    hw = w * R / 2
    lx, rx = mx - hw, mx + hw
    yc = my - corner * 0.07 * R
    lw_line = max(1.5, 0.10 * R)
    if oh <= 0.01:  # môi khép: một vạch môi có chiều cong
        ctx.move_to(lx, yc)
        ctx.curve_to(mx - hw * 0.3, my + 0.04 * R, mx + hw * 0.3, my + 0.04 * R, rx, yc)
        ctx.set_line_cap(1); ctx.set_line_width(lw_line); _c(ctx, (0.30, 0.12, 0.10)); ctx.stroke()
        return
    half = oh * 1.2 * R / 2
    dark = (0.26, 0.07, 0.06)
    if rnd:
        _ell(ctx, mx, my, hw * 0.9, half, dark, lw=1.0)
    else:
        top, bot = my - half, my + half
        ctx.move_to(lx, yc)
        ctx.curve_to(mx - hw * 0.5, top - 0.02 * R, mx + hw * 0.5, top - 0.02 * R, rx, yc)
        ctx.curve_to(mx + hw * 0.5, bot + 0.03 * R, mx - hw * 0.5, bot + 0.03 * R, lx, yc)
        ctx.close_path(); _c(ctx, dark); ctx.fill_preserve()
        ctx.set_line_width(1.0); _c(ctx, OUTLINE); ctx.stroke()
    if teeth:
        _poly(ctx, [(mx - hw * 0.8, my - half * 0.7), (mx + hw * 0.8, my - half * 0.7),
                    (mx + hw * 0.8, my - half * 0.7 + 0.06 * R), (mx - hw * 0.8, my - half * 0.7 + 0.06 * R)],
              (0.96, 0.94, 0.88), outline=False)


def _head(ctx, hx, hy, R, kit, expr, mouth, skin):
    # tóc sau đầu (búi) và khối đầu
    _circ(ctx, hx - 0.92 * R, hy - 0.62 * R, 0.28 * R, INK, outline=False)
    _circ(ctx, hx, hy, R, shade(skin, 0.72))
    _circ(ctx, hx - 0.1 * R, hy - 0.1 * R, R * 0.86, skin, outline=False)
    # tai
    _circ(ctx, hx - 0.92 * R, hy + 0.05 * R, 0.2 * R, shade(skin, 0.9), lw=1.0)
    # tóc mai và tóc mái (phía trước trán)
    _seg(ctx, (hx - 0.9 * R, hy - 0.42 * R), (hx - 0.55 * R, hy + 0.55 * R), 0.13 * R, CHAR, outline=False)
    _seg(ctx, (hx - 0.9 * R, hy - 0.4 * R), (hx - 0.9 * R, hy - 0.1 * R), 0.14 * R, INK, outline=False)
    _poly(ctx, [(hx - 0.7 * R, hy - 0.56 * R), (hx + 0.2 * R, hy - 0.62 * R),
                (hx + 0.7 * R, hy - 0.5 * R), (hx + 0.5 * R, hy - 0.36 * R),
                (hx, hy - 0.44 * R), (hx - 0.6 * R, hy - 0.34 * R)], INK, lw=0.8)
    _eyes(ctx, hx, hy, R, expr)
    _brows(ctx, hx, hy, R, expr)
    # sống mũi và cánh mũi
    _seg(ctx, (hx + 0.2 * R, hy - 0.10 * R), (hx + 0.36 * R, hy + 0.18 * R), max(1.0, 0.07 * R),
         shade(skin, 0.6), outline=False)
    _seg(ctx, (hx + 0.26 * R, hy + 0.20 * R), (hx + 0.40 * R, hy + 0.22 * R), max(0.9, 0.06 * R),
         shade(skin, 0.55), outline=False)
    # miệng nằm giữa-phải khuôn mặt, dưới mũi
    _mouth(ctx, hx + 0.22 * R, hy + 0.46 * R, R, expr, mouth)
    _hat(ctx, hx, hy, R, kit)


def _hat(ctx, hx, hy, R, kit):
    """Nón đồng hình chóp (mu = conical_bronze của K10)."""
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    bronze = mix(BRONZE, hex2rgb(kit.get("mau_giap", "#5D4037")), 0.15)
    _poly(ctx, [(hx - 0.72 * R, hy - 0.56 * R), (hx + 0.72 * R, hy - 0.56 * R),
                (hx + 0.24 * R, hy - 1.58 * R), (hx - 0.2 * R, hy - 1.58 * R)], shade(bronze, 0.8), lw=1.4)
    _poly(ctx, [(hx - 0.2 * R, hy - 1.58 * R), (hx + 0.24 * R, hy - 1.58 * R),
                (hx + 0.1 * R, hy - 0.56 * R), (hx - 0.1 * R, hy - 0.56 * R)], bronze, outline=False)
    _seg(ctx, (hx - 0.66 * R, hy - 0.7 * R), (hx + 0.66 * R, hy - 0.7 * R), max(1.0, 0.09 * R), trim, outline=False)
    _ell(ctx, hx, hy - 0.52 * R, 1.25 * R, 0.2 * R, bronze, lw=1.4)     # vành nón
    _poly(ctx, [(hx - 0.95 * R, hy - 0.45 * R), (hx + 0.95 * R, hy - 0.45 * R),
                (hx + 0.95 * R, hy - 0.36 * R), (hx - 0.95 * R, hy - 0.36 * R)], CHAR, lw=1.0)  # băng buộc


# ---------------------------------------------------------------- dao
def _dao(ctx, hand, ang, kit):
    """Đao ngắn: cán gỗ, chuôi đồng, lưỡi sắt cong nhẹ."""
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    _seg(ctx, (hand[0] - d[0] * 6, hand[1] - d[1] * 6), (hand[0] + d[0] * 2, hand[1] + d[1] * 2), 3.5, WOOD)
    _seg(ctx, (hand[0] + n[0] * 5, hand[1] + n[1] * 5), (hand[0] - n[0] * 5, hand[1] - n[1] * 5), 2.2, trim)
    b = [(hand[0] + d[0] * 6 + n[0] * 2.4, hand[1] + d[1] * 6 + n[1] * 2.4),
         (hand[0] + d[0] * 38 + n[0] * 1.6, hand[1] + d[1] * 38 + n[1] * 1.6),
         (hand[0] + d[0] * 46 - n[0] * 0.5, hand[1] + d[1] * 46 - n[1] * 0.5),
         (hand[0] + d[0] * 38 - n[0] * 1.8, hand[1] + d[1] * 38 - n[1] * 1.8),
         (hand[0] + d[0] * 6 - n[0] * 2.4, hand[1] + d[1] * 6 - n[1] * 2.4)]
    _poly(ctx, b, IRON, lw=1.2)


# ---------------------------------------------------------------- toàn thân
def _draw_full(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#1565C0"))
    tunic = shade(cloth, 0.62)
    pants = shade(cloth, 0.45)
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    p = pose(anim, ph, "slash")
    if not p["rot"]:
        # bóng đổ dưới chân: dẹt, lệch nhẹ theo nguồn sáng
        ctx.save(); ctx.translate(-4, 1.5); ctx.scale(1, 0.12); ctx.arc(0, 0, 50, 0, TAU); ctx.restore()
        _c(ctx, (0.05, 0.04, 0.03), 0.30); ctx.fill()
    else:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -28) if p["sit"] else (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)

    def leg(lg, col):
        if p["sit"]:
            k = (hip[0] + 20, hip[1]); f = (hip[0] + 26, hip[1] + 22)
        else:
            k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _limb(ctx, hip, k, 9, col); _limb(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.15, 0.10, 0.07), lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _limb(ctx, sh, e, 7, col); _limb(ctx, e, h, 6, col)
        _circ(ctx, h[0], h[1], 3.2, skin, lw=1)
        return h, a[0] + a[1]

    hB, aB = arm(p["armB"], shade(tunic, 0.8))
    leg(p["legB"], shade(pants, 0.85))
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _lit_poly(ctx, torso, tunic)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _lit_poly(ctx, vest, armor, lw=1.4)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 4, CHAR)
    _circ(ctx, hip[0] - 15, hip[1] + 6, 5, (0.55, 0.42, 0.22))
    _lit_poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2),
                    (hip[0] + 13, hip[1] + 11), (hip[0] - 13, hip[1] + 11)], tunic, lw=1.4)
    leg(p["legF"], pants)
    _head(ctx, head[0], head[1], 9.5, kit, expr, mouth, skin)
    hF, aF = arm(p["armF"], tunic)
    _dao(ctx, hF, aF, kit)


# ---------------------------------------------------------------- nửa người
def _draw_bust(ctx, kit, expr, mouth, ph):
    cloth = hex2rgb(kit.get("mau_ao", "#1565C0"))
    tunic = shade(cloth, 0.62)
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    br = 0.8 * math.sin(TAU * ph)                    # nhịp thở
    # cổ
    _poly(ctx, [(-4.5, -96), (4.5, -96), (5.5, -84), (-5.5, -84)], shade(skin, 0.8), lw=1.2)
    # thân áo: vai tròn, rộng dần xuống
    body = [(-6, -86 + br), (-12, -84 + br), (-19, -79 + br), (-22, -70), (-21, -56),
            (-20, -46), (20, -46), (21, -56), (22, -70), (19, -79 + br), (12, -84 + br), (6, -86 + br)]
    _lit_poly(ctx, body, tunic, lw=2.0)
    # cổ áo chữ V lộ da
    _poly(ctx, [(-5, -86 + br), (5, -86 + br), (0, -73 + br)], skin, lw=1.0)
    # nếp áo: vạch tối đổ bóng về phải
    _seg(ctx, (-8, -66), (-10, -48), 1.0, shade(tunic, 0.6), outline=False)
    _seg(ctx, (9, -66), (11, -48), 1.2, shade(tunic, 0.55), outline=False)
    _seg(ctx, (-3, -64), (-5, -50), 0.9, shade(tunic, 0.8), outline=False)
    # mảng giáp da trước ngực
    _lit_poly(ctx, [(-11, -80 + br), (11, -80 + br), (12, -66), (0, -60), (-12, -66)], armor, lw=1.4)
    # dải thắt lưng màu nhân vật + khóa đồng
    _seg(ctx, (-20, -51), (20, -51), 4, CHAR)
    _circ(ctx, 0, -51, 3.5, (0.55, 0.42, 0.22))
    # dây thừng vắt qua vai
    _seg(ctx, (-17, -76 + br), (-8, -56), 1.6, (0.55, 0.42, 0.22), outline=False)
    _head(ctx, 0, -102 + br * 0.5, 9.5, kit, expr, mouth, skin)


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ NV058. Xem docstring đầu module để biết quy ước tọa độ và tham số."""
    kit = kit or {}
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in VISEME:
        mouth = "X"
    ph = float(ph) % 1.0
    ctx.save()
    if view == "bust":
        ctx.scale(K_BUST, K_BUST)
        ctx.translate(0, 70)
        _draw_bust(ctx, kit, expr, mouth, ph)
    else:
        _draw_full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
