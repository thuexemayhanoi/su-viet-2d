# -*- coding: utf-8 -*-
"""NV070 — Tống Thái Tông (Triệu Khuông Nghĩa), hoàng đế nhà Tống, năm 979–980.
Long bào vàng (#F4D03F), mũ cánh chuồn (kit K29), không vũ khí, không râu rậm.
Cutout 2D bằng cairo; chỉ dùng math và engine.rig. Không đọc file, không mạng, không random."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV070", "ten": "Tống Thái Tông", "height": 1.0}
ROBE_HEX = "#F4D03F"
TAU = math.tau
INK = (0.16, 0.09, 0.07)
LIP = (0.62, 0.30, 0.24)
MUSTACHE = (0.14, 0.11, 0.09)
SCLERA = (0.97, 0.96, 0.92)
EXPRS = ("neutral", "angry", "determined", "sad", "shout", "smile", "fear")
VISEMES = ("X", "A", "E", "I", "O", "U", "F")
LIGHT_SIDE = 0.82  # độ tối mảng bóng (phải)

BROWS = {"neutral": (-4.4, -4.4), "angry": (-5.6, -2.6), "determined": (-4.3, -4.0),
         "sad": (-3.4, -5.6), "shout": (-5.8, -5.8), "smile": (-4.8, -4.9), "fear": (-6.2, -5.0)}
LIDS = {"neutral": (-1.5, -1.5), "angry": (-2.4, -0.4), "determined": (-2.0, -1.2),
        "sad": (-0.8, -2.0), "smile": (-1.6, -1.6)}
CURL = {"smile": 1.3, "sad": -1.3, "angry": -0.9, "determined": -0.3}


def _rgba(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _stroke(ctx, w, rgb, a=1.0):
    ctx.set_line_width(w)
    _rgba(ctx, rgb, a)
    ctx.stroke()


def _palette(kit):
    robe = hex2rgb(ROBE_HEX)
    return {
        "robe": robe,
        "robe_dk": shade(robe, 0.70),
        "inner": hex2rgb(kit.get("mau_ao", "#4E342E")),
        "gold": hex2rgb(kit.get("mau_vien", "#FFC107")),
        "skin": hex2rgb(kit.get("mau_da", "#D9B38C")),
        "cap": shade(hex2rgb(kit.get("mau_giap", "#4E342E")), 0.32),
    }


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()


def _lit(ctx, pts, base, dark, split_x, lw=2.0):
    """Vải phẳng có viền; nguồn sáng trên-trái nên phần x > split_x đổ bóng."""
    _path(ctx, pts)
    _rgba(ctx, base)
    ctx.fill_preserve()
    ctx.save()
    ctx.clip()
    ctx.rectangle(split_x, -400, 600, 900)
    _rgba(ctx, dark, LIGHT_SIDE)
    ctx.fill()
    ctx.restore()
    _path(ctx, pts)
    ctx.set_line_width(lw)
    _rgba(ctx, OUTLINE)
    ctx.stroke()


def _ell(ctx, c, rx, ry, rgb, edge=None, lw=1.2):
    ctx.save()
    ctx.translate(*c)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _rgba(ctx, rgb)
    if edge is None:
        ctx.fill()
        return
    ctx.fill_preserve()
    _stroke(ctx, lw, edge)


def _ground(ctx, w=46):
    ctx.save()
    ctx.scale(w, 6)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _rgba(ctx, (0.10, 0.07, 0.04), 0.32)
    ctx.fill()


def _arc_line(ctx, cx, cy, rx, ry, a0, a1, w, rgb):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.move_to(math.cos(a0), math.sin(a0))
    ctx.arc(0, 0, 1, a0, a1)
    ctx.restore()
    _stroke(ctx, w, rgb)


# ---------------------------------------------------------------- mặt
def _head(ctx, cx, cy, k, pal, expr, vis):
    def P(x, y):
        return (cx + x * k, cy + y * k)
    skin = pal["skin"]
    dk = shade(skin, 0.80)
    for sx in (-1, 1):
        _ell(ctx, P(sx * 9.4, 0.6), 2.0 * k, 2.6 * k, dk, edge=OUTLINE, lw=1.2)
    _ell(ctx, (cx, cy), 10 * k, 10.8 * k, skin, edge=OUTLINE, lw=2.0)
    # bóng đổ bên phải mặt (nguồn sáng trên-trái)
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(10 * k, 10.8 * k)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.clip()
    ctx.rectangle(cx + 4.5 * k, cy - 20 * k, 20 * k, 40 * k)
    _rgba(ctx, dk, 0.45)
    ctx.fill()
    ctx.reset_clip()
    # bóng dưới cằm
    _ell(ctx, P(0, 10.6), 6.5 * k, 1.2 * k, dk)

    brow_o, brow_i = BROWS.get(expr, BROWS["neutral"])
    lid_o, lid_i = LIDS.get(expr, (-1.2, -1.2))
    for sx in (-1, 1):
        ex, ey = 3.6 * sx, -1.0
        _seg(ctx, P(sx * 6.0, brow_o), P(sx * 1.2, brow_i), 2.2, (0.12, 0.09, 0.07), outline=False)
        if expr == "smile":
            _arc_line(ctx, cx + ex * k, cy + (ey + 0.8) * k, 1.9 * k, 1.12 * k,
                      1.12 * math.pi, 1.88 * math.pi, 1.8, INK)
        elif expr in ("shout", "fear"):
            _ell(ctx, P(ex, ey), 2.1 * k, 2.2 * k, SCLERA, edge=INK, lw=1.0)
            _ell(ctx, P(ex, ey + 0.2), 1.1 * k, 1.1 * k, INK)
        else:
            _ell(ctx, P(ex, ey), 2.0 * k, 1.1 * k, SCLERA, edge=INK, lw=0.8)
            _ell(ctx, P(ex, ey), 0.9 * k, 0.9 * k, INK)
            _seg(ctx, P(ex + sx * 2.2, ey + lid_o), P(ex - sx * 2.2, ey + lid_i), 1.4, INK, outline=False)
    # mũi: sống mũi và cánh mũi
    _seg(ctx, P(0, -0.6), P(0.7, 1.7), 1.2, (0.42, 0.28, 0.18), outline=False)
    _seg(ctx, P(-1.2, 2.0), P(0.0, 2.3), 1.0, (0.42, 0.28, 0.18), outline=False)
    if expr == "smile":
        for sx in (-1, 1):
            _ell(ctx, P(sx * 5.4, 2.6), 1.6 * k, 1.0 * k, (0.9, 0.45, 0.35))
    # ria mép mảnh và râu cằm mỏng (không khối đặc)
    _poly(ctx, [P(-2.9, 2.5), P(2.9, 2.5), P(2.2, 3.4), P(0, 2.8), P(-2.2, 3.4)], MUSTACHE, outline=False)
    _seg(ctx, P(0, 10.0), P(0, 12.2), 1.0, MUSTACHE, outline=False)
    _mouth(ctx, cx, cy, k, vis, expr)


def _mouth(ctx, cx, cy, k, vis, expr):
    def P(x, y):
        return (cx + x * k, cy + y * k)
    c = CURL.get(expr, 0.0)
    m = 1.25 if expr in ("shout", "fear") else 1.0
    my = 5.2
    if vis == "X":                           # ngậm môi: m, b, p
        ctx.move_to(*P(-2.8, my - c * 0.6))
        ctx.curve_to(*P(-1.2, my + 0.7), *P(1.2, my + 0.7), *P(2.8, my - c * 0.6))
        _stroke(ctx, 1.8, INK)
    elif vis == "A":                         # a, ă, â: há rộng
        _ell(ctx, P(0, my), 2.4 * k * m, 2.6 * k * m, INK, edge=LIP, lw=1.4)
        _ell(ctx, P(0, my + 1.4), 1.4 * k, 0.7 * k, (0.85, 0.45, 0.42))
    elif vis == "E":                         # e, ê: hé vừa, rộng ngang
        _ell(ctx, P(0, my - c * 0.2), 3.2 * k, 1.6 * k * m, INK, edge=LIP, lw=1.3)
    elif vis == "I":                         # i, y: môi kéo ngang, hé rõ
        _ell(ctx, P(0, my), 3.6 * k, 1.0 * k, INK, edge=LIP, lw=1.4)
        for sx in (-1, 1):
            _seg(ctx, P(sx * 3.4, my), P(sx * 4.0, my - c * 0.8), 1.4, LIP, outline=False)
    elif vis == "O":                         # o, ô, ơ: tròn
        _ell(ctx, P(0, my), 1.9 * k * m, 2.2 * k * m, INK, edge=LIP, lw=1.5)
    elif vis == "U":                         # u, ư: chu môi nhỏ
        _ell(ctx, P(0, my), 1.2 * k, 1.3 * k, INK, edge=LIP, lw=2.2)
    elif vis == "F":                         # ph, v: răng trên chạm môi dưới
        _poly(ctx, [P(-3.0, my - 1.6), P(3.0, my - 1.6), P(3.0, my - 0.1), P(-3.0, my - 0.1)],
              (0.96, 0.94, 0.88), lw=0.9)
        _poly(ctx, [P(-3.0, my), P(3.0, my), P(2.4, my + 1.7), P(-2.4, my + 1.7)], LIP, lw=1.2)


# ---------------------------------------------------------------- mũ cánh chuồn
def _hat(ctx, pal, cx, cy, k):
    def P(x, y):
        return (cx + x * k, cy + y * k)
    cap, gold = pal["cap"], pal["gold"]
    for sx in (-1, 1):                       # hai cánh chuồn vươn ngang
        _poly(ctx, [P(sx * 6, -10), P(sx * 30, -12.5), P(sx * 31, -9.5), P(sx * 6, -6.5)], cap, lw=1.5)
        _seg(ctx, P(sx * 8, -10.4), P(sx * 29, -11.8), 1.3, gold, outline=False)
        _seg(ctx, P(sx * 9, -9.0), P(sx * 28, -9.4), 0.8, shade(cap, 0.6), outline=False)
    body = [P(-8.5, -5), P(8.5, -5), P(7.5, -14), P(0, -18), P(-7.5, -14)]
    _lit(ctx, body, cap, shade(cap, 0.6), split_x=cx, lw=1.6)   # khối sáng tối cho mũ
    _seg(ctx, P(-8.5, -5.5), P(8.5, -5.5), 2.0, gold, outline=False)
    _seg(ctx, P(-4.0, -15.0), P(-2.0, -10.0), 1.2, mix(cap, (1, 1, 1), 0.25), outline=False)


# ---------------------------------------------------------------- toàn thân
def _feet(ctx, p):
    for key, sx in (("legB", -1), ("legF", 1)):
        ang, lift = p[key]
        fx = 10 * sx + math.sin(math.radians(ang)) * 14
        fy = -1.5 - max(0.0, lift - 8) * 0.3
        _poly(ctx, [(fx - 4, fy - 3), (fx + 9, fy - 3), (fx + 10, fy), (fx - 4, fy)], (0.10, 0.08, 0.07), lw=1.2)


def _sleeve(ctx, pal, s, e, h):
    d = (h[0] - s[0], h[1] - s[1])
    L = math.hypot(d[0], d[1]) or 1.0
    n = (-d[1] / L, d[0] / L)

    def off(q, w):
        return (q[0] + n[0] * w, q[1] + n[1] * w), (q[0] - n[0] * w, q[1] - n[1] * w)
    a, b = off(s, 8)
    c, dd = off(e, 10)
    g, hh = off(h, 11)
    # tay áo rộng dần về cổ tay, loe ở cửa tay
    _lit(ctx, [a, c, g, hh, dd, b], pal["robe"], pal["robe_dk"], split_x=s[0], lw=2.0)
    _seg(ctx, g, hh, 2.4, pal["gold"], outline=False)       # viền cửa tay
    # bàn tay (hình giọt nhỏ)
    _circle(ctx, h[0], h[1] + 1.5, 3.4, pal["skin"], lw=1.2)


def _full(ctx, pal, anim, ph, expr, vis):
    p = pose("attack", ph, "wave") if anim == "attack" else pose(anim, ph)
    _ground(ctx)
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0.0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 40)
    head = _pt(sh, 180 + lean, 15)
    _feet(ctx, p)

    def arm(a):
        e = _pt(sh, a[0], 20)
        return e, _pt(e, a[0] + a[1], 17)
    eB, hB = arm(p["armB"])
    eF, hF = arm(p["armF"])
    _sleeve(ctx, pal, sh, eB, hB)                             # tay xa (sau thân)
    sw = 0.12 * p["legF"][0]                                  # gấu áo đung đưa theo bước
    robe = [(sh[0] - 15, sh[1] + 6), (sh[0] + 15, sh[1] + 6), (hip[0] + 17, hip[1] + 4),
            (hip[0] + 25 + sw, -1), (hip[0] - 25 + sw, -1), (hip[0] - 17, hip[1] + 4)]
    _lit(ctx, robe, pal["robe"], pal["robe_dk"], split_x=hip[0])
    _poly(ctx, [(sh[0] - 7, sh[1] + 6), (sh[0] + 7, sh[1] + 6), (sh[0], sh[1] + 18)], pal["inner"], lw=1.2)
    _seg(ctx, (sh[0] - 8, sh[1] + 6), (sh[0] + 8, sh[1] + 6), 2.2, pal["gold"], outline=False)
    _poly(ctx, [(hip[0] - 17, hip[1] + 2), (hip[0] + 17, hip[1] + 2), (hip[0] + 17, hip[1] + 6),
                (hip[0] - 17, hip[1] + 6)], (0.14, 0.10, 0.07), lw=1.0)
    _circle(ctx, hip[0], hip[1] + 4, 2.2, pal["gold"], lw=1.0)
    for dx, dy in ((-7, -12), (7, -12), (-9, 8), (9, 8)):
        _circle(ctx, hip[0] + dx, hip[1] + dy, 1.8, pal["gold"], lw=0.8)
    _poly(ctx, [(hip[0] - 25 + sw, -1), (hip[0] + 25 + sw, -1), (hip[0] + 25 + sw, 1.5), (hip[0] - 25 + sw, 1.5)],
          pal["gold"], lw=1.0)
    _sleeve(ctx, pal, sh, eF, hF)                             # tay gần (trước thân)
    _head(ctx, head[0], head[1], 1.0, pal, expr, vis)
    _hat(ctx, pal, head[0], head[1], 1.0)


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, pal, ph, expr, vis):
    bob = 1.0 * math.sin(TAU * ph)
    cy = -60 + bob
    # bóng đổ dưới cằm lên cổ áo
    robe = [(-64, -34), (-30, -44), (0, -42), (30, -44), (64, -34), (80, 30), (88, 90), (-88, 90), (-80, 30)]
    _lit(ctx, robe, pal["robe"], pal["robe_dk"], split_x=0)
    _poly(ctx, [(-7, -46), (7, -46), (7, -34), (-7, -34)], shade(pal["skin"], 0.85), lw=1.2)  # cổ (bóng)
    _poly(ctx, [(-24, -43), (24, -43), (0, -12)], pal["inner"], lw=1.6)
    _seg(ctx, (-26, -44), (26, -44), 3, pal["gold"], outline=False)
    for sx in (-1, 1):
        _circle(ctx, sx * 46, -8, 5, pal["gold"], lw=1.5)
    for sx in (-1, 1):                                        # tay áo khoanh
        _lit(ctx, [(sx * 86, 34), (sx * 6, 26), (sx * 4, 52), (sx * 86, 70)],
             pal["robe"], pal["robe_dk"], split_x=0, lw=2.0)
        _seg(ctx, (sx * 84, 38), (sx * 10, 30), 2.4, pal["gold"], outline=False)
    # hai bàn tay chắp, đọc được là hai tay ôm nhau
    _ell(ctx, (-7, 40), 5.5, 4.2, pal["skin"], edge=OUTLINE, lw=1.3)
    _ell(ctx, (7, 40), 5.5, 4.2, shade(pal["skin"], 0.92), edge=OUTLINE, lw=1.3)
    _seg(ctx, (0, 36), (0, 44), 1.2, OUTLINE, outline=False)
    _head(ctx, 0, cy, 2.8, pal, expr, vis)
    _hat(ctx, pal, 0, cy, 2.8)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
       anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
       view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
       expr: neutral | angry | determined | sad | shout | smile | fear
       mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    pal = _palette(kit or {})
    if expr not in EXPRS:
        expr = "neutral"
    vis = mouth if mouth in VISEMES else "X"
    ctx.save()
    if view == "bust":
        _bust(ctx, pal, ph, expr, vis)
    else:
        _full(ctx, pal, anim, ph, expr, vis)
    ctx.restore()
