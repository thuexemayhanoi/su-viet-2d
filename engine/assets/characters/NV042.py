# -*- coding: utf-8 -*-
"""NV042 - Cao Chính Bình: quan đô hộ phương Bắc, già, lo âu (cutout cairo).
Quan phục K29 (trường bào nâu, viền vàng, mũ cánh chuồn), râu xám #626567."""
import math
import cairo
from engine.rig import pose, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV042", "ten": "Cao Chính Bình", "height": 1.0}

TAU = math.tau
BEARD = hex2rgb("#626567")
HAIR = mix(BEARD, (1.0, 1.0, 1.0), 0.3)
INK = (0.12, 0.08, 0.06)
CAP = (0.09, 0.08, 0.08)
LIGHT = (1.0, 0.96, 0.88)      # ánh sáng chính từ trên-trái
RIM = (1.0, 0.85, 0.55)        # cạnh sáng viền phải (ánh sáng phản)
BUST_K = 3.15
BUST_DY = 78.0
POSES = ("idle", "walk", "run", "attack", "die", "dead")
BROW = {"neutral": (-5.2, -3.9), "angry": (-2.6, -6.2), "determined": (-4.4, -4.6),
        "shout": (-5.8, -6.0), "smile": (-5.0, -4.6), "sad": (-5.6, -3.0), "fear": (-6.2, -5.4)}
CORNER = {"neutral": 0.1, "angry": 0.4, "determined": 0.2, "shout": 0.0,
          "smile": -0.8, "sad": 1.0, "fear": 0.4}
MOUTHS = ("X", "A", "E", "I", "O", "U", "F")


class _Pen:
    """Bút vẽ: mọi nét viền/độ dày được bù theo hệ số phóng k."""

    def __init__(self, ctx, k=1.0):
        self.c = ctx
        self.k = k

    def col(self, rgb, a=1.0):
        self.c.set_source_rgba(rgb[0], rgb[1], rgb[2], a)

    def poly(self, pts, rgb, edge=True, lw=2.0):
        c = self.c
        c.move_to(*pts[0])
        for q in pts[1:]:
            c.line_to(*q)
        c.close_path()
        self.col(rgb)
        if edge:
            c.fill_preserve()
            c.set_line_width(lw / self.k)
            self.col(OUTLINE)
            c.stroke()
        else:
            c.fill()

    def line(self, p, q, w, rgb, edge=True):
        c = self.c
        c.set_line_cap(1)
        if edge:
            c.move_to(*p)
            c.line_to(*q)
            c.set_line_width((w + 2.0) / self.k)
            self.col(OUTLINE)
            c.stroke()
        c.move_to(*p)
        c.line_to(*q)
        c.set_line_width(w / self.k)
        self.col(rgb)
        c.stroke()

    def dot(self, x, y, r, rgb, edge=True):
        c = self.c
        c.arc(x, y, r, 0, TAU)
        self.col(rgb)
        if edge:
            c.fill_preserve()
            c.set_line_width(2.0 / self.k)
            self.col(OUTLINE)
            c.stroke()
        else:
            c.fill()

    def ell(self, x, y, rx, ry, rgb, edge=False, lw=1.6):
        c = self.c
        c.save()
        c.translate(x, y)
        c.scale(rx, ry)
        c.arc(0, 0, 1, 0, TAU)
        c.restore()
        self.col(rgb)
        if edge:
            c.fill_preserve()
            c.set_line_width(lw / self.k)
            self.col(OUTLINE)
            c.stroke()
        else:
            c.fill()


# ---------------------------------------------------------------- mặt
def _mouth(P, hx, hy, mouth, expr, big=1.0):
    """Khẩu hình tiếng Việt: X ngậm, A, E, I, O, U, F. Có viền môi để đọc ở cỡ nhỏ."""
    c = P.c
    mx, my = hx + 6.2, hy + 6.0
    s = big
    cd = CORNER.get(expr, 0.1)
    lip = (0.62, 0.36, 0.30)
    if mouth == "A":
        P.ell(mx, my, 1.8 * s, 1.6 * s, INK, edge=True, lw=0.8)
        P.ell(mx, my + 0.6 * s, 1.1 * s, 0.7 * s, (0.55, 0.22, 0.2))
    elif mouth == "E":
        P.ell(mx, my, 2.3 * s, 1.1 * s, INK, edge=True, lw=0.8)
        P.ell(mx, my - 0.5 * s, 1.5 * s, 0.3 * s, (0.96, 0.94, 0.9), edge=False)
    elif mouth == "I":
        P.ell(mx + 0.2, my, 2.6 * s, 0.8 * s, INK, edge=True, lw=0.8)
    elif mouth == "O":
        P.ell(mx, my, 1.5 * s, 1.7 * s, INK, edge=True, lw=0.8)
        P.ell(mx, my + 0.1, 0.9 * s, 1.0 * s, (0.3, 0.08, 0.06))
    elif mouth == "U":
        P.ell(mx, my, 1.3 * s, 1.0 * s, INK, edge=True, lw=0.8)
        P.ell(mx, my - 0.8 * s, 0.9 * s, 0.35 * s, shade(INK, 1.3))
    elif mouth == "F":
        # môi dưới chạm răng trên
        P.ell(mx, my + 0.9 * s, 2.0 * s, 0.8 * s, shade((0.85, 0.6, 0.45), 0.9), edge=True, lw=0.8)
        P.poly([(mx - 1.8 * s, my - 0.5 * s), (mx + 1.8 * s, my - 0.5 * s),
                (mx + 1.8 * s, my + 0.3 * s), (mx - 1.8 * s, my + 0.3 * s)],
               (0.96, 0.94, 0.9), edge=False)
        c.set_line_width(0.7 / P.k)
        P.col(INK)
        c.move_to(mx - 2.0 * s, my - 0.5 * s); c.line_to(mx + 2.0 * s, my - 0.5 * s); c.stroke()
    else:  # X: môi khép (m, b, p)
        P.line((mx - 2.4 * s, my + cd - 0.3), (mx + 2.4 * s, my + cd - 0.3), 1.4 * s, lip, edge=False)
        c.move_to(mx - 2.4 * s, my + cd)
        c.curve_to(mx - 0.8, my + 0.8, mx + 0.8, my + 0.8, mx + 2.4 * s, my + cd)
        c.set_line_width(1.0 / P.k)
        P.col(INK)
        c.stroke()


def _face(P, hx, hy, skin, expr, mouth, big=1.0):
    c = P.c
    bi, bo = BROW.get(expr, BROW["neutral"])
    # nếp nhăn trán
    for k in (0, 1):
        P.line((hx + 0.5, hy - 6.2 - k * 1.6), (hx + 7.5, hy - 6.6 - k * 1.6), 0.45, shade(skin, 0.72), edge=False)
    # lông mày bạc đậm, đầu trong nhướn khi lo âu
    P.line((hx + 1.0, hy + bi), (hx + 7.4, hy + bo), 2.2, mix(HAIR, INK, 0.3), edge=False)
    for ex, ey, s in ((hx + 4.6, hy - 1.4, 1.4), (hx + 1.4, hy - 1.2, 1.0)):
        if expr == "smile":
            c.move_to(ex - 1.5, ey + 0.3)
            c.curve_to(ex - 0.6, ey - 1.7, ex + 0.6, ey - 1.7, ex + 1.5, ey + 0.3)
            c.set_line_width(1.2 / P.k)
            P.col(INK)
            c.stroke()
        elif expr in ("fear", "shout"):
            P.ell(ex, ey, 1.9 * s, 1.9 * s, (0.98, 0.96, 0.92), edge=True, lw=1.0)
            P.dot(ex + 0.2, ey, 1.0 * s, INK, edge=False)
        else:
            P.ell(ex, ey, 1.1 * s, 1.2 * s, INK)
            if expr in ("angry", "determined"):
                P.line((ex - 1.9, ey - 1.5), (ex + 1.9, ey - 0.3), 1.3, INK, edge=False)
            if expr == "sad":
                P.line((ex - 1.6, ey - 1.2), (ex + 1.4, ey - 1.6), 1.0, shade(skin, 0.6), edge=False)
        # bọng mắt người già
        P.line((ex - 1.3, ey + 2.0), (ex + 1.4, ey + 2.1), 0.6, shade(skin, 0.7), edge=False)
    # mũi có cánh và khối sáng/tối
    P.poly([(hx + 6.2, hy - 0.4), (hx + 9.6, hy + 2.2), (hx + 7.0, hy + 3.0)], shade(skin, 0.9), edge=False)
    P.line((hx + 6.8, hy - 0.2), (hx + 9.2, hy + 2.2), 0.9, shade(skin, 0.78), edge=False)
    P.line((hx + 8.2, hy + 2.4), (hx + 7.0, hy + 4.4), 0.6, shade(skin, 0.7), edge=False)
    # ria mép (bạc)
    P.poly([(hx + 3.6, hy + 3.2), (hx + 9.8, hy + 2.6), (hx + 9.4, hy + 4.6), (hx + 6.2, hy + 4.8), (hx + 3.9, hy + 4.6)],
           HAIR, lw=1.2)
    # râu cằm liền khối với má dưới
    P.poly([(hx + 2.8, hy + 6.8), (hx + 9.2, hy + 7.0), (hx + 8.8, hy + 11.6), (hx + 7.4, hy + 15.2),
            (hx + 6.2, hy + 15.8), (hx + 4.6, hy + 12.0), (hx + 1.8, hy + 9.0)], BEARD, lw=1.2)
    _mouth(P, hx, hy, mouth, expr, big)


def _cap(P, hx, hy, trim, ph, span=1.0):
    """Mũ cánh chuồn: chóp đen, viền vàng; span thu cánh khi cận cảnh."""
    w = 1.0 * math.sin(TAU * ph)
    for s in (-1, 1):
        P.poly([(hx + s * 6.5, hy - 12.5), (hx + s * 6.5 + s * 17.5 * span, hy - 16.0 + w * s),
                (hx + s * 6.5 + s * 18.5 * span, hy - 12.5 + w * s), (hx + s * 7.5, hy - 8.5)], CAP, lw=1.6)
        P.line((hx + s * 8, hy - 12.2), (hx + s * 8 + s * 14.5 * span, hy - 15.0 + w * s), 0.8, trim, edge=False)
    P.poly([(hx - 9.5, hy - 7.0), (hx + 9.5, hy - 7.0), (hx + 7.5, hy - 16.0), (hx - 7.5, hy - 16.0)], CAP, lw=1.6)
    P.line((hx - 9.5, hy - 7.0), (hx + 9.5, hy - 7.0), 1.4, trim, edge=False)
    P.poly([(hx - 9.0, hy - 7.0), (hx + 9.0, hy - 7.0), (hx + 9.0, hy - 5.6), (hx - 9.0, hy - 5.6)],
           shade(CAP, 0.5), edge=False)


# ---------------------------------------------------------------- thân
def _arm(P, sh, a, cloth, skin, span=1.0):
    """Tay áo rộng: tay buông, bàn tay thấp thoáng ở đầu tay áo."""
    e = _pt(sh, a[0], 15 * span)
    h = _pt(e, a[0] + a[1], 14 * span)
    P.line(sh, e, 11, cloth)
    P.line(e, h, 10, cloth)
    P.dot(h[0], h[1], 3.2 if span < 1 else 2.6, skin)
    return h


def _foot(hip, lg):
    k = _pt(hip, lg[0], 25)
    return _pt(k, lg[0] - lg[1], 24)


def _shoe(P, f):
    P.poly([(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
           (0.15, 0.10, 0.07), lw=1.0)


def _figure(P, cl, p, ph, expr, mouth, bust=False):
    cloth, trim, skin = cl
    bob = p["bob"]
    hip = (0.0, -50.0 - bob)
    lean = p["lean"]
    a = math.radians(lean)
    n = (math.cos(a), math.sin(a))
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    back = shade(cloth, 0.8)
    span = 0.8 if bust else 1.0
    big = 1.7 if bust else 1.0

    _arm(P, sh, p["armB"], back, skin, span)
    _shoe(P, _foot(hip, p["legB"]))

    # thân trường bào
    hemL = (hip[0] - 18, hip[1] + 50)
    hemR = (hip[0] + 18, hip[1] + 50)
    P.poly([(sh[0] - 12 * n[0], sh[1] - 12 * n[1]), (sh[0] + 12 * n[0], sh[1] + 12 * n[1]), hemR, hemL], cloth)
    # bóng đổ khối: nguồn sáng trên-trái, mặt phải tối
    P.poly([sh, (sh[0] + 12 * n[0], sh[1] + 12 * n[1]), hemR, (hip[0] + 2, hip[1] + 50)],
           shade(cloth, 0.7), edge=False)
    P.line((sh[0] + 10 * n[0], sh[1] + 8), (hemR[0] - 2, hemR[1] - 6), 1.2, mix(cloth, RIM, 0.35), edge=False)
    P.line((sh[0] - 7, sh[1] + 6), (hip[0] - 12, hip[1] + 40), 1.6, mix(cloth, LIGHT, 0.18), edge=False)
    P.line((sh[0] - 6, sh[1] + 1), (hip[0] + 4, hip[1] - 8), 2.0, trim, edge=False)
    P.line((sh[0] + 6, sh[1] + 1), (hip[0] - 2, hip[1] - 8), 2.0, trim, edge=False)
    P.line((hip[0] - 15, hip[1] - 12), (hip[0] + 15, hip[1] - 12), 3.0, trim, edge=False)
    P.dot(hip[0] + 6, hip[1] - 12, 2.2, BEARD)
    P.line((hemL[0], hemL[1] - 2), (hemR[0], hemR[1] - 2), 2.4, trim, edge=False)
    P.ell(sh[0] + 3 * n[0], sh[1] - 6, 6.0, 2.5, shade(cloth, 0.6))

    _shoe(P, _foot(hip, p["legF"]))
    _arm(P, sh, p["armF"], cloth, skin, span)
    # cổ nối liền đầu và thân
    P.line(sh, head, 6, shade(skin, 0.9), edge=False)
    P.dot(head[0] - 6.0, head[1] - 2.5, 4.0, HAIR, edge=False)   # tóc bạc phía sau
    P.dot(head[0], head[1], 9.5, skin)
    P.ell(head[0] - 3.2, head[1] - 4.2, 3.6, 2.2, mix(skin, LIGHT, 0.35))
    P.ell(head[0] + 5.5, head[1] + 2.0, 3.8, 6.5, shade(skin, 0.84))
    P.line((head[0] + 8.2, head[1] - 3.5), (head[0] + 8.6, head[1] + 2.5), 0.9, mix(skin, RIM, 0.5), edge=False)
    P.ell(head[0] - 1.0, head[1] + 1.0, 2.0, 2.6, shade(skin, 0.9), edge=True, lw=1.0)   # tai
    _cap(P, head[0], head[1], trim, ph, span)
    _face(P, head[0], head[1], skin, expr, mouth, big)


def _full(ctx, cl, anim, ph, expr, mouth):
    p = pose(anim, ph, "wave")
    w = 70 if anim in ("die", "dead") else 34
    ctx.save()
    ctx.scale(1.0, 0.14)
    ctx.arc(0, 0, w, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.28)
    ctx.fill()
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    _figure(_Pen(ctx, 1.0), cl, p, ph, expr, mouth)
    ctx.restore()


def _bust(ctx, cl, expr, mouth):
    """Cận cảnh nửa người: đáy được mờ dần bằng mask gradient thay vì cắt cứng."""
    ctx.save()
    ctx.rectangle(-98, -142, 196, 176)
    ctx.clip()
    ctx.push_group()
    ctx.save()
    ctx.scale(BUST_K, BUST_K)
    ctx.translate(0, BUST_DY)
    _figure(_Pen(ctx, BUST_K), cl, pose("idle", 0.0), 0.0, expr, mouth, bust=True)
    ctx.restore()
    ctx.pop_group_to_source()
    g = cairo.LinearGradient(0, -142, 0, 34)
    g.add_color_stop_rgba(0.0, 0, 0, 0, 1.0)
    g.add_color_stop_rgba(0.72, 0, 0, 0, 1.0)
    g.add_color_stop_rgba(1.0, 0, 0, 0, 0.0)
    ctx.mask(g)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc chạm đất, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
    expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X (m,b,p) | A | E | I | O | U | F (ph,v)."""
    cl = (hex2rgb(kit.get("mau_ao", "#4E342E")),
          hex2rgb(kit.get("mau_vien", "#FFC107")),
          hex2rgb(kit.get("mau_da", "#D9B38C")))
    if expr not in BROW:
        expr = "neutral"
    if mouth not in MOUTHS:
        mouth = "X"
    if view == "bust":
        _bust(ctx, cl, expr, mouth)
    else:
        _full(ctx, cl, anim if anim in POSES else "idle", ph % 1.0, expr, mouth)
