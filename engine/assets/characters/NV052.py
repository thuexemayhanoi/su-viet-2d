# -*- coding: utf-8 -*-
"""NV052 - Trình Bảo, tướng Nam Hán (931-937).
Giáp lục, cầm kiếm, tay kia cầm khiên gỗ. Vẽ bằng cairo theo kiểu cắt giấy.
Chỉ dùng math và các hàm tiện ích của engine.rig. Không random, không đọc file."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV052", "ten": "Trình Bảo", "height": 1.0}

TAU = math.tau
INK = (0.12, 0.08, 0.06)
IRON = (0.75, 0.75, 0.78)
IRON_HI = (0.94, 0.94, 0.96)
DARK_MOUTH = (0.22, 0.06, 0.05)
LIP = (0.58, 0.28, 0.22)
WHITE = (0.96, 0.95, 0.92)
BEARD = (0.14, 0.10, 0.08)
LID = (0.80, 0.55, 0.40)


def _rgb(kit, key, default):
    return hex2rgb(kit.get(key, default))


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, outline=False):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    if outline:
        _c(ctx, rgb)
        ctx.fill_preserve()
        ctx.set_line_width(0.9)
        _c(ctx, INK)
        ctx.stroke()
    else:
        _c(ctx, rgb)
        ctx.fill()


def _limb(ctx, p, q, w, col):
    """Đoạn chi có bóng đổ về phía phải (nguồn sáng ở trên-trái)."""
    _seg(ctx, p, q, w, col)
    o = w * 0.22
    _seg(ctx, (p[0] + o, p[1]), (q[0] + o, q[1]), w * 0.45, shade(col, 0.72), outline=False)
    _seg(ctx, (p[0] - w * 0.2, p[1]), (q[0] - w * 0.2, q[1]), w * 0.18, shade(col, 1.18), outline=False)


def _uv(pts, u, v):
    """Nội suy trên tứ giác pts = [đáy trái, đáy phải, đỉnh phải, đỉnh trái]."""
    bl, br, tr, tl = pts
    b = (bl[0] + (br[0] - bl[0]) * u, bl[1] + (br[1] - bl[1]) * u)
    t = (tl[0] + (tr[0] - tl[0]) * u, tl[1] + (tr[1] - tl[1]) * u)
    return (b[0] + (t[0] - b[0]) * v, b[1] + (t[1] - b[1]) * v)


def _shadow(ctx, rx=46, k=1.0):
    """Bóng đổ dưới chân, dẹt; co lại khi nằm."""
    ctx.save()
    ctx.scale(1.0, 0.14)
    ctx.arc(0, 0, rx * k, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.28)
    ctx.fill()


# ---------------------------------------------------------------- tư thế
def _pose(anim, ph):
    s = math.sin(TAU * ph)
    p = dict(lean=0.0, bob=0.0, legF=(0, 4), legB=(0, 4), armF=(12, 26), armB=(24, 44), rot=0.0)
    if anim == "idle":
        p["bob"] = 0.7 * s
        p["armF"] = (10, 24)
        p["armB"] = (22, 40)
    elif anim in ("walk", "run"):
        run = anim == "run"
        amp = 38 if run else 24
        lift = 30 if run else 16
        p["legF"] = (amp * s, 8 + lift * max(0.0, -math.cos(TAU * ph)))
        p["legB"] = (-amp * s, 8 + lift * max(0.0, math.cos(TAU * ph)))
        p["bob"] = 2.5 * abs(s) * (1.6 if run else 1.0)
        p["lean"] = 10 if run else 4
        sw = (34 if run else 18) * s
        p["armF"] = (10 - sw, 50 if run else 24)
        p["armB"] = (30 + sw, 60 if run else 40)
    elif anim == "attack":
        p["legF"] = (22, 10)
        p["legB"] = (-18, 6)
        p["armF"] = (40, 70)
        if ph < 0.35:
            k = ph / 0.35
            p["armB"] = (40 + 120 * k, 30)
        elif ph < 0.6:
            k = (ph - 0.35) / 0.25
            p["armB"] = (160 - 130 * k, 30 - 25 * k)
            p["lean"] = 14 * k
        else:
            p["armB"] = (30, 5)
            p["lean"] = 14 * (1 - (ph - 0.6) / 0.4)
    elif anim == "die":
        p["rot"] = -95 * min(1.0, ph * 1.3)
        p["armF"] = (60 + 60 * ph, 30)
        p["armB"] = (80, 20)
        p["legF"] = (20 * ph, 20)
        p["legB"] = (-10, 10)
    elif anim == "dead":
        p["rot"] = -95
        p["armF"] = (120, 30)
        p["armB"] = (90, 10)
        p["legF"] = (20, 20)
        p["legB"] = (-10, 10)
    return p


# ---------------------------------------------------------------- khuôn mặt
def _mouth(ctx, mouth, expr):
    """Khẩu hình tiếng Việt. Hệ tọa độ đầu (R = 10), mặt hướng sang phải."""
    mx, my = 5.6, 6.3
    if mouth not in ("A", "E", "I", "O", "U", "F"):
        mouth = "X"
    if mouth == "X" and expr != "shout":
        ce = {"smile": -1.0, "sad": 1.0, "angry": 0.3, "fear": 0.5}.get(expr, 0.0)
        ctx.move_to(mx - 2.8, my + ce)
        ctx.curve_to(mx - 1.0, my + 1.0, mx + 1.0, my + 1.0, mx + 2.8, my + ce)
        ctx.set_line_width(1.4)
        _c(ctx, INK)
        ctx.stroke()
        return
    if mouth == "X":  # la hét
        _ell(ctx, mx, my + 0.3, 3.0, 3.6, DARK_MOUTH, outline=True)
        _poly(ctx, [(mx - 2.4, my - 2.9), (mx + 2.4, my - 2.9), (mx + 2.2, my - 1.4), (mx - 2.2, my - 1.4)],
              WHITE, outline=False)
        _ell(ctx, mx + 0.4, my + 2.2, 1.8, 1.0, LIP)
        return
    if mouth == "A":
        _ell(ctx, mx, my, 3.0, 3.6, DARK_MOUTH, outline=True)
        _poly(ctx, [(mx - 2.3, my - 2.8), (mx + 2.3, my - 2.8), (mx + 2.1, my - 1.3), (mx - 2.1, my - 1.3)],
              WHITE, outline=False)
    elif mouth == "E":
        _ell(ctx, mx, my, 3.6, 2.0, DARK_MOUTH, outline=True)
        _poly(ctx, [(mx - 3.2, my - 1.0), (mx + 3.2, my - 1.0), (mx + 3.0, my - 0.2), (mx - 3.0, my - 0.2)],
              WHITE, outline=False)
    elif mouth == "I":
        _seg(ctx, (mx - 3.2, my), (mx + 3.2, my), 2.0, INK, outline=False)
        _seg(ctx, (mx - 2.4, my + 1.0), (mx + 2.4, my + 1.0), 1.2, DARK_MOUTH, outline=False)
    elif mouth == "O":
        _ell(ctx, mx, my, 2.6, 3.0, DARK_MOUTH, outline=True)
        _ell(ctx, mx + 0.3, my + 1.5, 1.4, 0.8, LIP)
    elif mouth == "U":
        _ell(ctx, mx + 0.8, my, 2.8, 2.6, LIP, outline=True)
        _ell(ctx, mx + 0.8, my, 1.5, 1.4, DARK_MOUTH)
    elif mouth == "F":
        _poly(ctx, [(mx - 3.0, my - 1.4), (mx + 3.0, my - 1.4), (mx + 2.9, my + 0.2), (mx - 2.9, my + 0.2)],
              WHITE, outline=False)
        _seg(ctx, (mx - 3.2, my - 1.4), (mx + 3.2, my - 1.4), 1.0, INK, outline=False)
        _ell(ctx, mx - 0.2, my + 1.6, 2.8, 1.2, LIP, outline=True)


def _brow(ctx, bx, expr, side):
    """Lông mày. Đầu trong (gần sống mũi) là đầu có x nhỏ hơn với mắt phải mặt (side=+1),
    và là đầu x lớn hơn với mắt trái mặt (side=-1). Giận: đầu trong hạ xuống."""
    # (độ lệch đầu trong, độ lệch đầu ngoài) theo trục y, âm = cao hơn
    inner_outer = {"angry": (1.6, -1.0), "sad": (-1.3, 1.0), "fear": (-1.2, -1.8),
                   "shout": (-1.0, -1.0), "smile": (-0.2, -0.4), "determined": (1.0, -0.8)}.get(expr, (0.0, 0.0))
    inner, outer = inner_outer
    if side > 0:
        y_left, y_right = inner, outer     # đầu trong ở bên trái
    else:
        y_left, y_right = outer, inner     # đầu trong ở bên phải
    bw = 1.9 if expr in ("determined", "angry") else 1.3
    _seg(ctx, (bx - 2.9, -2.8 + y_left), (bx + 2.9, -2.8 + y_right), bw, INK, outline=False)


def _eye(ctx, ex, ey, expr):
    if expr == "smile":
        ctx.arc(ex, ey + 1.0, 1.9, math.pi * 1.15, math.pi * 1.85)
        ctx.set_line_width(1.1)
        _c(ctx, INK)
        ctx.stroke()
        return
    rx, ry = {"fear": (2.2, 2.0), "determined": (2.0, 1.0), "sad": (1.9, 1.1)}.get(expr, (1.9, 1.4))
    _ell(ctx, ex, ey, rx, ry, WHITE, outline=True)
    px = ex + (0.4 if expr != "fear" else 0.0)
    _circle(ctx, px, ey + 0.3, 1.0, INK, outline=False)
    _circle(ctx, px - 0.4, ey - 0.2, 0.35, WHITE, outline=False)
    # mí mắt phủ trên, cùng tông với da
    lid = {"angry": -1.0, "sad": 0.9, "determined": -0.6}.get(expr, 0.0)
    _poly(ctx, [(ex - rx - 0.3, ey - ry - 0.2), (ex + rx + 0.3, ey - ry - 0.2),
                (ex + rx + 0.3, ey - 1.0 + lid * 0.5), (ex - rx - 0.3, ey - 1.0 - lid * 0.5)],
          LID, outline=False)


def _head(ctx, kit, expr, mouth):
    skin = _rgb(kit, "mau_da", "#D9B38C")
    metal = _rgb(kit, "mau_giap", "#2E7D32")
    trim = _rgb(kit, "mau_vien", "#C8E6C9")
    skin_sh = shade(skin, 0.78)

    # gọng che gáy và tai (phía sau)
    _poly(ctx, [(-8, -2), (-12, 8), (-6, 9), (-4, 0)], shade(metal, 0.7), lw=1.2)
    _circle(ctx, -9, 1, 2.4, skin_sh, lw=1.2)
    # mặt và vùng tối bên phải (nguồn sáng trên-trái)
    _circle(ctx, 0, 0, 10, skin)
    _ell(ctx, 6.2, 1.6, 3.2, 6.5, skin_sh)
    _ell(ctx, -1.5, -5.5, 4.5, 2.0, shade(skin, 1.08))

    # mắt và lông mày
    for ex, ey, side in ((3.2, 0.0, 1), (-3.6, 0.0, -1)):
        _eye(ctx, ex, ey, expr)
        _brow(ctx, ex, expr, side)

    # mũi
    _seg(ctx, (4.8, -0.8), (7.4, 2.0), 1.3, skin_sh, outline=False)
    _seg(ctx, (5.0, 2.6), (6.6, 2.7), 0.9, skin_sh, outline=False)

    # ria mép và râu cằm
    _poly(ctx, [(3.0, 4.0), (8.6, 3.4), (8.2, 4.8), (3.4, 5.2)], BEARD, outline=False)
    _poly(ctx, [(3.6, 8.2), (7.8, 8.0), (6.8, 13.2), (4.6, 13.4)], BEARD, lw=0.8)
    _seg(ctx, (6.0, 8.4), (5.6, 12.0), 0.6, shade(BEARD, 1.6), outline=False)

    _mouth(ctx, mouth, expr)

    # mũ sắt nhọn (pointed_iron), có bóng và điểm sáng trên-trái
    dome = [(11 * math.cos(math.pi * (1 + i / 12)), -4 + 11 * math.sin(math.pi * (1 + i / 12)))
            for i in range(13)]
    _poly(ctx, dome, metal)
    _poly(ctx, [(-4, -12), (2, -13), (-3, -6), (-7, -8)], shade(metal, 1.25), outline=False)
    _poly(ctx, [(-11, -4), (-12, 5), (-7, 6), (-7, -4)], shade(metal, 0.8))
    _seg(ctx, (-10, -5), (10, -5), 1.6, shade(metal, 0.6), outline=False)
    _seg(ctx, (0, -14), (0, -22), 2.2, metal)
    _poly(ctx, [(-2, -14), (2, -14), (0, -23)], shade(metal, 1.1), lw=1.0)
    _circle(ctx, 0, -23.5, 2.2, trim, lw=1)


# ---------------------------------------------------------------- vũ khí
def _sword(ctx, hand, ang, trim):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    g = (-d[1], d[0])
    tip = (hand[0] + d[0] * 42, hand[1] + d[1] * 42)
    mid = (hand[0] + d[0] * 22 + d[1] * 3, hand[1] + d[1] * 22 - d[0] * 3)
    _seg(ctx, (hand[0] - d[0] * 4, hand[1] - d[1] * 4), (hand[0] + d[0] * 3, hand[1] + d[1] * 3), 2.6, (0.35, 0.22, 0.12), outline=False)
    _seg(ctx, (hand[0] - g[0] * 7, hand[1] - g[1] * 7), (hand[0] + g[0] * 7, hand[1] + g[1] * 7), 2.6, trim)
    ctx.set_line_cap(1)
    ctx.move_to(*hand)
    ctx.curve_to(mid[0], mid[1], mid[0], mid[1], tip[0], tip[1])
    ctx.set_line_width(5)
    _c(ctx, INK)
    ctx.stroke_preserve()
    ctx.set_line_width(3)
    _c(ctx, IRON)
    ctx.stroke()
    ctx.move_to(*hand)
    ctx.curve_to(mid[0], mid[1], mid[0], mid[1], tip[0], tip[1])
    ctx.set_line_width(0.9)
    _c(ctx, IRON_HI)
    ctx.stroke()


def _shield(ctx, hand, kit):
    """Khiên gỗ hình chữ nhật (rect_wood) có viền và bóng."""
    armor = _rgb(kit, "mau_giap", "#2E7D32")
    trim = _rgb(kit, "mau_vien", "#C8E6C9")
    x, y = hand[0] - 2, hand[1] - 30
    _poly(ctx, [(x, y), (x + 14, y + 2), (x + 14, y + 52), (x, y + 54)], shade(armor, 0.85))
    _poly(ctx, [(x + 9, y + 2), (x + 14, y + 2), (x + 14, y + 52), (x + 9, y + 52)], shade(armor, 0.65), outline=False)
    _seg(ctx, (x + 5, y + 6), (x + 5, y + 48), 2, trim, outline=False)
    _seg(ctx, (x + 2, y + 4), (x + 12, y + 4), 1.5, shade(armor, 0.6), outline=False)


# ---------------------------------------------------------------- giáp lục
def _chest(ctx, pts, cloth, armor, trim):
    _poly(ctx, pts, cloth)
    _poly(ctx, [_uv(pts, 0.5, 0), _uv(pts, 1, 0), _uv(pts, 1, 1), _uv(pts, 0.5, 1)],
          shade(cloth, 0.72), outline=False)
    vest = [_uv(pts, 0.1, 0.1), _uv(pts, 0.9, 0.1), _uv(pts, 0.92, 0.92), _uv(pts, 0.08, 0.92)]
    _poly(ctx, vest, armor, lw=1.5)
    _poly(ctx, [_uv(pts, 0.5, 0.1), _uv(pts, 0.9, 0.1), _uv(pts, 0.92, 0.92), _uv(pts, 0.5, 0.92)],
          shade(armor, 0.75), outline=False)
    for v in (0.35, 0.6, 0.82):
        _seg(ctx, _uv(pts, 0.1, v), _uv(pts, 0.9, v), 1.2, shade(armor, 0.6), outline=False)
    _seg(ctx, _uv(pts, 0.0, 0.02), _uv(pts, 1.0, 0.02), 3, trim, outline=False)


def _pauldron(ctx, c, armor, trim):
    """Vai giáp: nửa đĩa có viền, nối từ thân."""
    _circle(ctx, c[0], c[1], 6.5, armor, lw=1.5)
    ctx.arc(c[0], c[1], 4.2, math.pi * 1.1, math.pi * 1.9)
    ctx.set_line_width(1.0)
    _c(ctx, shade(armor, 0.6))
    ctx.stroke()
    _circle(ctx, c[0] - 2, c[1] - 2, 1.4, shade(armor, 1.35), outline=False)


# ---------------------------------------------------------------- toàn thân
def _draw_full(ctx, kit, anim, ph, expr, mouth):
    p = _pose(anim, ph)
    cloth = _rgb(kit, "mau_ao", "#1B5E20")
    armor = _rgb(kit, "mau_giap", "#2E7D32")
    trim = _rgb(kit, "mau_vien", "#C8E6C9")
    skin = _rgb(kit, "mau_da", "#D9B38C")
    pants = shade(cloth, 0.6)
    lean = p["lean"]

    _shadow(ctx, 46, 1.0 if p["rot"] == 0 else 1.25)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0.0, -50.0 - p["bob"])
    sh = _pt(hip, 180 - lean, 30)
    head = _pt(sh, 180 - lean, 12)

    def leg(lg, col):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _limb(ctx, hip, k, 9, col)
        _limb(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              INK, lw=1)

    def arm(a, col, base):
        e = _pt(base, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _limb(ctx, base, e, 7, col)
        _limb(ctx, e, h, 6, col)
        _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
        return h, a[0] + a[1]

    hB, aB = arm(p["armB"], shade(cloth, 0.85), sh)
    _sword(ctx, hB, aB, trim)
    leg(p["legB"], shade(pants, 0.85))

    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    pts = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
           (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _chest(ctx, pts, cloth, armor, trim)
    _pauldron(ctx, (sh[0] - 2, sh[1] - 3), armor, trim)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, trim, outline=False)
    leg(p["legF"], pants)

    ctx.save()
    ctx.translate(head[0], head[1])
    ctx.scale(0.95, 0.95)
    _head(ctx, kit, expr, mouth)
    ctx.restore()

    hF, _ = arm(p["armF"], cloth, sh)
    _shield(ctx, hF, kit)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _draw_bust(ctx, kit, expr, mouth, ph):
    cloth = _rgb(kit, "mau_ao", "#1B5E20")
    armor = _rgb(kit, "mau_giap", "#2E7D32")
    trim = _rgb(kit, "mau_vien", "#C8E6C9")
    skin = _rgb(kit, "mau_da", "#D9B38C")
    breath = 0.8 * math.sin(TAU * ph)

    ctx.save()
    ctx.translate(0, breath)
    # tay xa phía sau, nối từ vai trái
    _limb(ctx, (-26, -14), (-40, 6), 13, shade(cloth, 0.85))
    _limb(ctx, (-40, 6), (-32, 28), 11, shade(cloth, 0.85))
    _circle(ctx, -32, 29, 4, skin, lw=1)
    # cổ và bóng cổ
    _poly(ctx, [(-7, -26), (7, -26), (8, -14), (-8, -14)], shade(skin, 0.9), lw=1.5)
    _poly(ctx, [(-8, -22), (8, -22), (8, -14), (-8, -14)], shade(skin, 0.55), outline=False)
    # thân
    pts = [(-32, 44), (32, 44), (30, -20), (-30, -20)]
    _chest(ctx, pts, cloth, armor, trim)
    # cổ áo đối lĩnh
    _poly(ctx, [(-9, -21), (0, -15), (9, -21), (7, -24), (-7, -24)], trim, lw=1.0)
    # tay gần nối từ vai phải, khớp khuỷu và bàn tay rõ hơn
    _limb(ctx, (26, -14), (42, 6), 13, cloth)
    _limb(ctx, (42, 6), (36, 30), 11, cloth)
    _circle(ctx, 36, 32, 4.2, skin, lw=1)
    _pauldron(ctx, (26, -17), armor, trim)
    _pauldron(ctx, (-26, -17), shade(armor, 0.85), trim)
    _ell(ctx, 0, -21, 16, 3.5, shade(cloth, 0.4))
    ctx.save()
    ctx.translate(0, -38)
    ctx.scale(1.9, 1.9)
    _head(ctx, kit, expr, mouth)
    ctx.restore()
    ctx.restore()


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
       anim: idle | walk | run | attack | die | dead ; ph: pha 0..1 của chu kỳ động tác.
       view="bust": cận cảnh nửa người cho cảnh thoại, gốc ở giữa ngực, đầu cao khoảng 60 đơn vị.
       expr: neutral | angry | determined | sad | shout | smile | fear
       mouth (khẩu hình tiếng Việt): X (m, b, p) | A (a, ă, â) | E (e, ê) | I (i, y) | O (o, ô, ơ) | U (u, ư) | F (ph, v)."""
    ph = float(ph) % 1.0
    if view == "bust":
        _draw_bust(ctx, kit, expr, mouth, ph)
    else:
        _draw_full(ctx, kit, anim, ph, expr, mouth)
