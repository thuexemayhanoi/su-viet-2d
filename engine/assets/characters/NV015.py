# -*- coding: utf-8 -*-
"""NV015 - Đoàn Chí, lâu thuyền tướng quân Đông Hán (năm 40–41).
Cutout 2D bằng cairo. Gốc full = điểm chạm đất, mặt quay sang phải, 100 đơn vị = 1,8 m.
View bust: gốc giữa ngực, phóng K = 3.2, áo choàng gói trong thân (không tràn ô).
Nguồn sáng: trên-trái; mảng tối phải/dưới, bóng đổ lệch phải."""
import math
from engine.rig import _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV015", "ten": "Đoàn Chí", "height": 1.0, "mau_choang_mac_dinh": "#6B2A1E"}

TAU = math.tau
BUST_K = 3.2
IRON = (0.80, 0.80, 0.83)
SHOE = (0.12, 0.09, 0.07)
BEARD = (0.16, 0.14, 0.13)
EYE_WHITE = (0.95, 0.92, 0.86)
INK = (0.07, 0.05, 0.04)
HEAD_R = 9.5


def _col(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _palette(kit):
    kit = kit or {}
    return {
        "cloth": hex2rgb(kit.get("mau_ao", "#212121")),
        "armor": hex2rgb(kit.get("mau_giap", "#424242")),
        "trim": hex2rgb(kit.get("mau_vien", "#D32F2F")),
        "skin": hex2rgb(kit.get("mau_da", "#D9B38C")),
        "cloak": hex2rgb(kit.get("mau_choang", META["mau_choang_mac_dinh"])),
        "cap": (0.08, 0.08, 0.09),
    }


class _Pen:
    def __init__(self, ctx, k=1.0):
        self.c = ctx
        self.k = k

    def _path(self, pts):
        self.c.move_to(*pts[0])
        for p in pts[1:]:
            self.c.line_to(*p)

    def line(self, pts, w, rgb, outline=True):
        c = self.c
        c.set_line_cap(1)
        c.set_line_join(1)
        if outline:
            self._path(pts)
            c.set_line_width((w + 2.0) / self.k)
            _col(c, OUTLINE)
            c.stroke()
        self._path(pts)
        c.set_line_width(w / self.k)
        _col(c, rgb)
        c.stroke()

    def poly(self, pts, rgb, lw=1.6, outline=True):
        c = self.c
        self._path(pts)
        c.close_path()
        _col(c, rgb)
        if outline:
            c.fill_preserve()
            c.set_line_width(lw / self.k)
            _col(c, OUTLINE)
            c.stroke()
        else:
            c.fill()

    def ell(self, x, y, rx, ry, rgb, a=1.0, outline=True, lw=1.6):
        c = self.c
        c.save()
        c.translate(x, y)
        c.scale(rx, ry)
        c.arc(0, 0, 1, 0, TAU)
        c.restore()
        _col(c, rgb, a)
        if outline:
            c.fill_preserve()
            c.set_line_width(lw / self.k)
            _col(c, OUTLINE)
            c.stroke()
        else:
            c.fill()

    def curve(self, p0, c1, p2, w, rgb):
        c = self.c
        c.set_line_cap(1)
        c.move_to(*p0)
        c.curve_to(c1[0], c1[1], c1[0], c1[1], p2[0], p2[1])
        c.set_line_width(w / self.k)
        _col(c, rgb)
        c.stroke()


# ---------------------------------------------------------------- tư thế
def _pose(anim, ph):
    s = math.sin(TAU * ph)
    c = math.cos(TAU * ph)
    p = dict(bob=0.0, lean=8.0, legF=(0, 4), legB=(0, 4), armF=(10, 26), armB=(28, 46),
             rot=0.0, cloak=0.5, slash=0.0)
    if anim == "idle":
        p["bob"] = 0.8 * s
        p["armB"] = (26 + 2 * s, 46)
    elif anim in ("walk", "run"):
        run = anim == "run"
        amp = 36 if run else 20
        lift = 28 if run else 13
        p["legF"] = (amp * s, 8 + lift * max(0.0, -c))
        p["legB"] = (-amp * s, 8 + lift * max(0.0, c))
        p["bob"] = 2.2 * abs(s) * (1.5 if run else 1.0)
        p["lean"] = 12 if run else 9
        sw = (30 if run else 15) * s
        p["armF"] = (8 - sw, 58 if run else 24)
        p["armB"] = (26 + sw, 50 if run else 40)
        p["cloak"] = 2.2 if run else 1.2
    elif anim == "attack":
        p["legF"] = (22, 10)
        p["legB"] = (-18, 6)
        p["lean"] = 10
        if ph < 0.35:
            p["armF"] = (40 + 125 * ph / 0.35, 28)
        elif ph < 0.6:
            k = (ph - 0.35) / 0.25
            p["armF"] = (165 - 140 * k, 28 - 30 * k)
            p["lean"] = 10 + 10 * k
            p["slash"] = 1.0
        else:
            p["armF"] = (25, 5)
            p["lean"] = 14 * (1 - (ph - 0.6) / 0.4)
        p["armB"] = (30, 50)
        p["cloak"] = 1.8
    elif anim == "die":
        t = min(1.0, ph * 1.3)
        e = t * t * (3 - 2 * t)
        p.update(rot=-95 * e, armF=(60 + 50 * e, 30), armB=(80, 20),
                 legF=(20 * e, 20 + 30 * e), legB=(-10, 10), cloak=0.2)
    elif anim == "dead":
        p.update(rot=-95, armF=(120, 30), armB=(90, 10), legF=(20, 20), legB=(-10, 10), cloak=0.0)
    return p


# ---------------------------------------------------------------- mặt
def _cap(pen, pal):
    pen.poly([(-9.2, -3.2), (9.2, -3.2), (7.0, -11.2), (-7.2, -11.2)], pal["cap"], lw=1.2)
    pen.line([(-7.6, -6.2), (7.6, -6.2)], 1.2, pal["trim"], outline=False)
    pen.line([(-3.0, -11.0), (4.0, -14.2)], 1.0, pal["trim"], outline=False)


_BROW = {  # (đầu trong y, đuôi ngoài y) cho mày gần; x từ 2.6 đến 7.0
    "angry": (-2.2, -4.6), "sad": (-5.0, -2.9), "fear": (-5.6, -5.0), "shout": (-5.4, -4.4),
    "determined": (-3.0, -3.4), "smile": (-4.2, -4.8), "neutral": (-3.9, -4.3)}


def _brows(pen, expr):
    a, b = _BROW.get(expr, _BROW["neutral"])
    pen.line([(2.9, a), (4.9, (a + b) / 2 - 0.3), (7.0, b)], 1.5, INK, outline=False)
    pen.line([(-0.2, a + 0.2), (2.0, b + 0.1)], 1.3, INK, outline=False)


def _eyes(pen, expr, detail):
    h = {"angry": 0.8, "sad": 1.0, "fear": 1.9, "shout": 1.8, "smile": 0.4}.get(expr, 1.25)
    for x, y, rx in ((5.0, -1.4, 1.7), (0.9, -1.5, 1.4)):
        if expr == "smile":
            pen.curve((x - rx, y + 0.3), (x, y - 1.6), (x + rx, y + 0.3), 1.0, INK)
            continue
        pen.ell(x, y, rx, h, EYE_WHITE, lw=0.8)
        pen.ell(x + 0.5, y + 0.05, rx * 0.55, min(h * 0.85, 1.2), INK, outline=False)
        if detail:
            pen.ell(x + 0.8, y - 0.35, 0.3, 0.3, (1, 1, 1), outline=False)
        # mí trên đậm
        pen.line([(x - rx, y - h * 0.2), (x + rx, y - h * 0.55)], 0.9, INK, outline=False)
        if expr == "angry":
            pen.poly([(x - rx, y - h - 0.3), (x + rx, y - h - 0.3), (x + rx, y - 0.2)], shade((0.85, 0.7, 0.55), 0.9), outline=False)
    if detail:
        pen.ell(4.4, 0.9, 2.2, 0.6, (0.55, 0.40, 0.36), a=0.4, outline=False)


def _mouth_shape(vis, expr):
    t = {"X": (2.9, 0.0), "A": (3.7, 3.5), "E": (4.3, 2.0), "I": (4.8, 0.8),
         "O": (2.3, 3.0), "U": (1.8, 1.7), "F": (3.5, 1.1)}
    w, h = t.get(vis, t["X"])
    if expr == "shout":
        h, w = max(h, 2.6) * 1.35, w * 1.05
    elif expr == "fear":
        h, w = max(h, 1.4) + 1.0, w * 1.15
    return w, h


def _mouth(pen, vis, expr, detail):
    cx, cy = 5.0, 4.7
    c = {"smile": 1.3, "sad": -1.3, "angry": -0.7, "determined": -0.3}.get(expr, 0.0)
    w, h = _mouth_shape(vis, expr)
    lx, rx = cx - w / 2, cx + w / 2
    yc = cy - 0.9 * c
    if h < 0.3:
        pen.curve((lx, yc), (cx, cy + 1.6 * c), (rx, yc), 1.1, (0.35, 0.12, 0.10))
        return
    mid = cy + 0.35 * c
    ct = (cx, 2 * (mid - h / 2) - yc)
    cb = (cx, 2 * (mid + h / 2) - yc)
    ctx = pen.c
    ctx.move_to(lx, yc)
    ctx.curve_to(ct[0], ct[1], ct[0], ct[1], rx, yc)
    ctx.curve_to(cb[0], cb[1], cb[0], cb[1], lx, yc)
    ctx.close_path()
    _col(ctx, (0.26, 0.07, 0.07))
    ctx.fill_preserve()
    ctx.set_line_width(0.9 / pen.k)
    _col(ctx, OUTLINE)
    ctx.stroke()
    if detail and (vis in ("A", "E", "I") or expr in ("shout", "fear")):
        pen.ell(cx + 0.3, mid + h * 0.25, w * 0.22, h * 0.17, (0.8, 0.38, 0.4), outline=False)
    if vis == "F":
        pen.poly([(lx + 0.4, yc - 0.2), (rx - 0.4, yc - 0.2), (rx - 0.4, yc + 0.9), (lx + 0.4, yc + 0.9)],
                 (0.96, 0.95, 0.9), lw=0.5)


def _face(pen, pal, expr, mouth, detail=True):
    skin = pal["skin"]
    pen.ell(-1.6, 1.4, 2.0, 2.4, shade(skin, 0.9), lw=1.0)
    pen.ell(0, 0, HEAD_R, HEAD_R, skin)
    # khối tối bên phải (nhẹ để không che nét mặt) và điểm sáng trên-trái
    pen.ell(8.2, 2.5, 2.6, 7.0, shade(skin, 0.8), a=0.5, outline=False)
    if detail:
        pen.ell(-3.5, -4.0, 3.0, 1.8, mix(skin, (1, 1, 1), 0.35), a=0.5, outline=False)
    pen.line([(6.4, -0.6), (7.2, 2.4)], 1.0, shade(skin, 0.7), outline=False)
    pen.ell(6.8, 3.0, 1.2, 0.7, shade(skin, 0.7), outline=False)
    _cap(pen, pal)
    _brows(pen, expr)
    _eyes(pen, expr, detail)
    pen.poly([(3.8, 6.2), (6.8, 5.9), (5.6, 10.0), (4.5, 10.2)], BEARD, outline=False)
    pen.line([(3.6, 4.0), (5.2, 3.7), (7.0, 4.2)], 0.9, BEARD, outline=False)
    _mouth(pen, mouth, expr, detail)


# ---------------------------------------------------------------- thân
def _torso_pieces(pen, pal, sh, hip):
    cloth, armor, trim = pal["cloth"], pal["armor"], pal["trim"]
    pen.poly([(sh[0] - 9, sh[1]), (sh[0] + 9, sh[1]), (hip[0] + 11, hip[1]), (hip[0] - 11, hip[1])], cloth)
    n = (sh[0] + 2, sh[1] - 1)
    pen.poly([(n[0] - 6, n[1] + 0.5), (n[0] + 6, n[1] + 0.5), (n[0] + 1.5, n[1] + 12)], trim, lw=1.0)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(sh[0] - 8, sh[1] + 1.5), (sh[0] + 8, sh[1] + 1.5), (mid[0] + 10, mid[1] + 6), (mid[0] - 10, mid[1] + 6)]
    pen.poly(vest, armor, lw=1.4)
    for i in range(1, 4):
        t = i / 4.0
        a1 = (vest[0][0] + (vest[3][0] - vest[0][0]) * t, vest[0][1] + (vest[3][1] - vest[0][1]) * t)
        a2 = (vest[1][0] + (vest[2][0] - vest[1][0]) * t, vest[1][1] + (vest[2][1] - vest[1][1]) * t)
        pen.line([a1, a2], 0.8, shade(armor, 0.62), outline=False)
    pen.line([(sh[0] - 7, sh[1] + 3), (sh[0] - 7, mid[1])], 1.0, mix(armor, (1, 1, 1), 0.25), outline=False)
    pen.line([(sh[0] + 7, sh[1] + 4), (hip[0] + 9, hip[1] - 2)], 2.0, shade(cloth, 0.6), outline=False)
    pen.line([(hip[0] - 11, hip[1] - 2), (hip[0] + 11, hip[1] - 2)], 2.4, trim, outline=False)


def _cloak_back(pen, pal, sh, hip, flutter):
    pen.poly([(sh[0] - 10, sh[1] + 1), (sh[0] + 6, sh[1] + 1), (hip[0] + 14, hip[1] + 30),
              (hip[0] - 22 - flutter, hip[1] + 36 + flutter)], pal["cloak"], lw=1.6)
    pen.line([(hip[0] - 22 - flutter, hip[1] + 36 + flutter), (hip[0] + 14, hip[1] + 30)], 1.8,
             pal["trim"], outline=False)


def _legs(pen, hip, lg, col):
    k = _pt(hip, lg[0], 25)
    f = _pt(k, lg[0] - lg[1], 24)
    pen.line([hip, k], 8.5, col)
    pen.line([k, f], 7.5, col)
    pen.poly([(f[0] - 3, f[1] - 2.5), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)], SHOE, lw=0.9)


def _arm(pen, pal, sj, a, col):
    e = _pt(sj, a[0], 15)
    h = _pt(e, a[0] + a[1], 14)
    pen.line([sj, e], 7.2, col)
    pen.line([e, h], 6.2, col)
    pen.ell(h[0], h[1], 3.2, 3.2, pal["skin"], lw=1.0)
    return h, a[0] + a[1]


def _sword(pen, hand, ang, slash=0.0):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    g = (hand[0] + d[0] * 3, hand[1] + d[1] * 3)
    tip = (hand[0] + d[0] * 44, hand[1] + d[1] * 44)
    pen.line([(hand[0] - d[0] * 6, hand[1] - d[1] * 6), hand], 3.0, (0.18, 0.12, 0.10))
    pen.line([(g[0] + n[0] * 5, g[1] + n[1] * 5), (g[0] - n[0] * 5, g[1] - n[1] * 5)], 1.8, (0.55, 0.42, 0.18))
    pen.line([g, tip], 2.4, IRON)
    if slash > 0.5:
        pen.line([(hand[0] + d[0] * 14, hand[1] + d[1] * 14), (tip[0] + d[0] * 6, tip[1] + d[1] * 6)],
                 1.0, (0.92, 0.92, 0.90), outline=False)


def _shadow(pen, x, y, rx, a):
    pen.ell(x + 8, y, rx, 6.0, (0, 0, 0), a=a, outline=False)
    pen.ell(x, y, rx * 0.45, 3.0, (0, 0, 0), a=a * 0.8, outline=False)


def _full(ctx, pal, anim, ph, expr, mouth):
    p = _pose(anim, ph)
    pen = _Pen(ctx, 1.0)
    dead = anim == "dead"
    _shadow(pen, 6, 1, 56 if dead else 42, 0.14 if dead else 0.22)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    lean = p["lean"]
    hip = (0, -50 - p["bob"])
    sh = _pt(hip, 180 - lean, 30)
    head = _pt(sh, 180 - lean * 0.6, 13)
    flutter = p["cloak"] * 4 * math.sin(TAU * ph)
    _legs(pen, (hip[0] - 4, hip[1]), p["legB"], shade(pal["cloth"], 0.7))
    _arm(pen, pal, (sh[0] - 3, sh[1] + 3), p["armB"], shade(pal["cloth"], 0.6))
    _cloak_back(pen, pal, sh, hip, flutter)
    _torso_pieces(pen, pal, sh, hip)
    pen.poly([(hip[0] - 12, hip[1] - 3), (hip[0] + 12, hip[1] - 3), (hip[0] + 14, hip[1] + 16), (hip[0] - 14, hip[1] + 16)],
             shade(pal["cloth"], 1.1), lw=1.4)
    _legs(pen, (hip[0] + 4, hip[1]), p["legF"], shade(pal["cloth"], 0.95))
    pen.line([(sh[0] + 1, sh[1] + 2), (head[0] - 1, head[1] + 6)], 6.0, pal["skin"])
    ctx.save()
    ctx.translate(head[0], head[1])
    ctx.rotate(math.radians(-lean * 0.25))
    _face(pen, pal, expr, mouth, detail=False)
    ctx.restore()
    hF, aF = _arm(pen, pal, (sh[0] + 3, sh[1] + 3), p["armF"], pal["cloth"])
    _sword(pen, hF, aF, p["slash"])
    ctx.restore()


def _bust(ctx, pal, expr, mouth):
    K = BUST_K
    ctx.save()
    ctx.scale(K, K)
    pen = _Pen(ctx, K)
    sh, hip = (0.0, -12.0), (0.0, 32.0)
    # áo choàng chỉ phủ vai, gọn trong ±17 đơn vị để không tràn ô bên cạnh
    pen.poly([(-15, -12), (-6, -15), (-8, 14), (-17, 12)], pal["cloak"], lw=1.2)
    pen.poly([(6, -15), (15, -12), (17, 12), (8, 14)], shade(pal["cloak"], 0.8), lw=1.2)
    _torso_pieces(pen, pal, sh, hip)
    pen.ell(0, -15, 5.5, 6.5, shade(pal["skin"], 0.85))
    pen.ell(1.5, -8.5, 4.5, 1.6, (0, 0, 0), a=0.22, outline=False)
    ctx.save()
    ctx.translate(0, -24)
    _face(pen, pal, expr, mouth, True)
    ctx.restore()
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view full: toàn thân; bust: cận cảnh.
    expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F"""
    pal = _palette(kit)
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, pal, expr, mouth)
    else:
        _full(ctx, pal, anim, ph, expr, mouth)
    ctx.restore()
