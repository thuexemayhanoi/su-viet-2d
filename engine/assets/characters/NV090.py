# -*- coding: utf-8 -*-
"""NV090 – Trần Thánh Tông (Thái thượng hoàng, 1282–1284). Trung niên, hiền; áo bào đỏ son viền vàng,
mũ sa đen dải vàng, râu ngắn điểm bạc, kiếm thẳng. Ánh sáng chính từ trên-phải (phía trước mặt)."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV090", "ten": "Trần Thánh Tông", "height": 1.0}

TAU = math.tau
HAIR = (0.09, 0.07, 0.06)
BEARD = (0.24, 0.22, 0.21)
CAP = (0.07, 0.07, 0.08)
LIGHT = (1.0, 0.93, 0.80)


def _rgba(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _ell(ctx, x, y, rx, ry, col, lw=0.0, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _rgba(ctx, col, a)
    if lw > 0:
        ctx.fill_preserve(); ctx.set_line_width(lw); _rgba(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _fill(ctx, pts, col, a=1.0):
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path(); _rgba(ctx, col, a); ctx.fill()


def _line(ctx, pts, col, w, a=1.0):
    ctx.set_line_cap(1); ctx.set_line_join(1)
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.set_line_width(w); _rgba(ctx, col, a); ctx.stroke()


# ------------------------------------------------------------------ khuôn mặt
# (rộng, mở) – mở càng lớn thì hàm càng hạ
MOUTHS = {"X": (4.0, 0.0), "A": (4.2, 4.2), "E": (5.0, 2.4), "I": (5.0, 1.3),
          "O": (3.0, 3.6), "U": (2.2, 2.4), "F": (4.0, 1.2)}
# (đầu trong mày, đầu ngoài mày, độ mở mắt, cong miệng, nghiêng mày)
EXPR = {"neutral": (0, 0, 1.0, 0.4), "angry": (2.2, -1.0, 0.8, -1.0), "determined": (1.3, -0.3, 0.9, -0.3),
        "sad": (-2.0, 1.0, 0.7, -1.1), "shout": (1.8, -0.8, 1.25, -0.4), "smile": (-0.5, 0.2, 0.6, 1.6),
        "fear": (-2.2, -0.8, 1.45, -0.8)}


def _face(ctx, skin, expr="neutral", mouth="X", lw=0.9, closed=False, ph=0.0):
    """Đầu tại (0,0), bán kính ~10, quay mặt phải (3/4)."""
    dark = shade(skin, 0.75)
    bi, bo, op, cv = EXPR.get(expr, EXPR["neutral"])
    m = mouth if mouth in MOUTHS else "X"
    if expr == "shout" and m == "X":
        m = "A"
    mw, mh = MOUTHS[m]
    if expr == "shout":
        mh *= 1.25
    jaw = mh * 0.45
    _poly(ctx, [(-9.5, -5), (-6, -2), (-5, 5), (-10, 6), (-11, 0)], HAIR, lw=lw)
    sw = 1.5 * math.sin(TAU * ph)
    _line(ctx, [(-8.5, -6), (-12 + sw, 1), (-13 + sw, 8)], OUTLINE, 2.8)
    _line(ctx, [(-8.5, -6), (-12 + sw, 1), (-13 + sw, 8)], CAP, 1.6)
    _poly(ctx, [(-3, 6), (4, 7), (4, 13), (-4, 13)], dark, lw=lw)
    # đầu: sọ + hàm hạ theo khẩu hình
    def head_path():
        ctx.move_to(-9.6, 0)
        ctx.curve_to(-9.6, -7, -5, -10.6, 0, -10.6)
        ctx.curve_to(6, -10.6, 9.8, -6, 9.8, -1)
        ctx.curve_to(10, 4, 9.5 + 0.2 * jaw, 8 + jaw, 6, 10 + jaw)
        ctx.curve_to(2, 11.5 + jaw, -4, 10, -7, 7)
        ctx.curve_to(-9, 5, -9.6, 3, -9.6, 0)
        ctx.close_path()
    head_path(); _rgba(ctx, skin); ctx.fill_preserve(); ctx.save(); ctx.clip()
    _ell(ctx, -10, 3, 8.5, 13, dark)
    _ell(ctx, 3, 11 + jaw, 9, 2.5, shade(skin, 0.82), a=0.7)        # bóng dưới cằm
    _ell(ctx, 6, -5, 3.5, 2.4, LIGHT, a=0.45)                         # điểm sáng trán
    _line(ctx, [(9.6, -4), (10, 2)], LIGHT, 1.2, 0.5)                 # viền sáng phía trước
    ctx.restore()
    head_path(); ctx.set_line_width(lw); _rgba(ctx, OUTLINE); ctx.stroke()
    _ell(ctx, -2.6, 1.2, 1.9, 2.8, dark, lw * 0.8)
    _line(ctx, [(-2.4, 0), (-3, 1.6), (-2.3, 2.6)], shade(skin, 0.55), 0.5)
    _fill(ctx, [(-5, -6), (-0.5, -6.5), (-1.5, -2), (-4.5, 0)], HAIR)
    # mắt
    ex, ey = 4.4, -1.4
    if closed:
        _line(ctx, [(ex - 2.4, ey), (ex, ey + 0.9), (ex + 2.4, ey)], OUTLINE, 1.0)
    else:
        h = 1.6 * op
        ctx.move_to(ex - 2.5, ey)
        ctx.curve_to(ex - 1, ey - h * 1.3, ex + 1.3, ey - h * 1.3, ex + 2.5, ey - 0.2)
        ctx.curve_to(ex + 1, ey + h * 1.1, ex - 1, ey + h * 1.1, ex - 2.5, ey)
        ctx.close_path(); _rgba(ctx, (0.97, 0.95, 0.9)); ctx.fill()
        pr = 1.25 * min(1.0, op + 0.1) * (0.75 if expr == "fear" else 1.0)
        _circle(ctx, ex + 0.8, ey, pr, (0.12, 0.07, 0.04), outline=False)
        _circle(ctx, ex + 1.15, ey - 0.5, 0.4, (1, 1, 1), outline=False)
        _line(ctx, [(ex - 2.6, ey + 0.1), (ex - 1, ey - h * 1.25), (ex + 1.3, ey - h * 1.25), (ex + 2.6, ey - 0.2)],
              OUTLINE, 1.1)
        if expr == "smile":
            _line(ctx, [(ex - 2, ey + 1.6), (ex + 1.8, ey + 1.3)], shade(skin, 0.55), 0.6)
        _ell(ctx, 9.0, ey, 0.8, 1.1 * op, (0.12, 0.07, 0.04))
    _line(ctx, [(1.4, -0.4), (0.9, 0.8)], shade(skin, 0.6), 0.45)      # vết chân chim
    # lông mày dày, đọc được ở cỡ nhỏ
    _line(ctx, [(1.4, -4.5 + bo), (4.2, -5.6 + (bo + bi) / 2), (7.1, -4.6 + bi)], HAIR, 1.7)
    if expr in ("angry", "determined", "shout"):
        _line(ctx, [(7.5, -4.6), (7.7, -3.2)], shade(skin, 0.55), 0.5)
    if expr in ("sad", "fear"):
        _line(ctx, [(5.5, -7.2), (7.5, -6.8)], shade(skin, 0.6), 0.45)
    # mũi
    _poly(ctx, [(7.6, -2.5), (11.0, 2.6), (9.6, 3.4), (7.9, 3.0)], skin, lw=0.7)
    _fill(ctx, [(7.9, 3.0), (9.6, 3.4), (8.4, 1.0)], dark, 0.6)
    _line(ctx, [(5.3, 3.4), (6.6, 4.8 + jaw * 0.3)], shade(skin, 0.62), 0.5)
    # miệng
    mx, my = 7.0, 6.2
    if mh <= 0.01:
        ctx.move_to(mx - mw / 2, my - cv * 0.7)
        ctx.curve_to(mx - mw / 4, my + cv * 0.7, mx + mw / 4, my + cv * 0.7, mx + mw / 2, my - cv * 0.6)
        ctx.set_line_width(1.1); _rgba(ctx, (0.35, 0.12, 0.08)); ctx.stroke()
    else:
        def mpath():
            ctx.save(); ctx.translate(mx, my + mh * 0.35); ctx.scale(mw / 2, mh / 2 + 0.2)
            ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        mpath(); _rgba(ctx, (0.30, 0.07, 0.06)); ctx.fill_preserve(); ctx.save(); ctx.clip()
        if m in ("A", "E", "I", "F"):
            _fill(ctx, [(mx - mw, my - 3), (mx + mw, my - 3), (mx + mw, my + 0.5), (mx - mw, my + 0.5)], (0.96, 0.94, 0.88))
        if m in ("A", "O", "E"):
            _ell(ctx, mx, my + mh * 0.85, mw * 0.33, mh * 0.3, (0.78, 0.34, 0.32))
        ctx.restore()
        mpath(); ctx.set_line_width(0.8); _rgba(ctx, OUTLINE); ctx.stroke()
        if m in ("O", "U"):  # môi tròn chu ra
            _line(ctx, [(mx + mw / 2, my), (mx + mw / 2 + 0.7, my + mh * 0.35)], shade(skin, 0.6), 0.6)
        if m == "F":
            _line(ctx, [(mx - mw / 2, my + mh + 0.5), (mx + mw / 2, my + mh + 0.5)], shade(skin, 0.65), 1.0)
    # ria mép + râu cằm ngắn tròn điểm bạc
    lift = 0.5 * cv
    _poly(ctx, [(5.6, 4.5 - lift), (8.0, 3.9), (9.8, 4.5 - lift), (9.3, 5.2 - lift), (7.8, 4.8), (5.2, 5.8 - lift)], BEARD, lw=0.5)
    cy = 9.2 + jaw
    ctx.move_to(4.6, cy - 0.5); ctx.curve_to(5, cy + 3.5, 8.6, cy + 3.5, 9.0, cy - 1)
    ctx.curve_to(8, cy, 6, cy + 0.3, 4.6, cy - 0.5); ctx.close_path()
    _rgba(ctx, BEARD); ctx.fill_preserve(); ctx.set_line_width(0.5); _rgba(ctx, OUTLINE); ctx.stroke()
    _line(ctx, [(6.2, cy + 0.6), (6.6, cy + 2.0)], (0.75, 0.73, 0.70), 0.5)
    _line(ctx, [(7.6, cy + 0.4), (7.8, cy + 1.8)], (0.75, 0.73, 0.70), 0.5)
    if expr == "smile":
        _ell(ctx, 3.2, 3.2, 1.9, 1.1, (0.85, 0.4, 0.35), a=0.35)
    # mũ sa đen, dải vàng, ngọc
    _poly(ctx, [(-9.6, -5), (8.6, -6.2), (8.2, -10.5), (3, -15.5), (-4, -15.8), (-9, -11.5)], CAP, lw=lw)
    _fill(ctx, [(3, -15.5), (8.2, -10.5), (7, -10), (2.5, -14)], (0.32, 0.32, 0.36), 0.8)  # sáng phía trước
    _line(ctx, [(-9.4, -6.2), (8.4, -7.3)], (0.95, 0.75, 0.2), 1.4)
    _circle(ctx, 1.5, -11.5, 1.4, (0.25, 0.7, 0.5), lw=0.5)


# ------------------------------------------------------------------ toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    robe = hex2rgb("#B03A2E")
    gold = hex2rgb(kit.get("mau_vien", "#FFC107"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    inner = (0.95, 0.90, 0.78)
    pants = (0.22, 0.14, 0.11)
    p = pose(anim, ph, "slash")
    s = math.sin(TAU * ph)
    if anim == "idle":
        p["armF"] = (18 + 2 * s, 55); p["armB"] = (20, 60)
    if anim == "walk":
        p["lean"] = 3
    k = min(1.0, ph * 1.3) if anim == "die" else (1.0 if anim == "dead" else 0.0)
    _ell(ctx, -35 * k + 4, 1, 26 + 30 * k, 4.5, (0, 0, 0), a=0.3)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 14)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    moving = anim in ("walk", "run")

    def arm(a, col, front):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 9, col); _seg(ctx, e, h, 8, col)
        d = _pt((0, 0), a[0] + a[1], 1)
        sl = 3 * s if moving else 0
        _poly(ctx, [e, (h[0] - d[0] * 3, h[1] - d[1] * 3), (h[0] - 3 - sl, h[1] + 8), (e[0] - 4 - sl, e[1] + 10)], col, lw=1.5)
        _seg(ctx, (h[0] - d[0] * 3 - 1, h[1] - d[1] * 3), (h[0] - 3 - sl, h[1] + 7), 1.6, gold, outline=False)
        _circle(ctx, h[0], h[1], 3.3, skin if front else shade(skin, 0.8), lw=1)
        return h, a[0] + a[1]

    def sword(hand, ang):
        d = _pt((0, 0), ang, 1); nn = (-d[1], d[0])
        tip = (hand[0] + d[0] * 46, hand[1] + d[1] * 46)
        _seg(ctx, (hand[0] - d[0] * 7, hand[1] - d[1] * 7), hand, 3.5, (0.3, 0.15, 0.08))
        _poly(ctx, [(hand[0] + nn[0] * 2.2, hand[1] + nn[1] * 2.2), (tip[0] + nn[0] * 0.6, tip[1] + nn[1] * 0.6),
                    (tip[0] + d[0] * 4, tip[1] + d[1] * 4), (tip[0] - nn[0] * 0.6, tip[1] - nn[1] * 0.6),
                    (hand[0] - nn[0] * 2.2, hand[1] - nn[1] * 2.2)], (0.82, 0.84, 0.88), lw=1.2)
        _seg(ctx, hand, (hand[0] + d[0] * 40, hand[1] + d[1] * 40), 0.8, (1, 1, 1), outline=False)
        g = (hand[0] + d[0] * 2, hand[1] + d[1] * 2)
        _seg(ctx, (g[0] - nn[0] * 5, g[1] - nn[1] * 5), (g[0] + nn[0] * 5, g[1] + nn[1] * 5), 2.5, gold)
        if anim == "attack" and 0.35 < ph < 0.6:
            ctx.arc(sh[0], sh[1], 52, -1.2, 0.6); ctx.set_line_width(3); _rgba(ctx, (1, 1, 0.9), 0.45); ctx.stroke()

    hB, aB = arm(p["armB"], shade(robe, 0.72), False)
    drawn = anim == "attack"
    if drawn:
        sword(hB, aB)
    knees = []
    for lg, col in ((p["legB"], shade(pants, 0.8)), (p["legF"], pants)):
        kk = _pt(hip, lg[0], 25); f = _pt(kk, lg[0] - lg[1], 24)
        knees.append(kk)
        _seg(ctx, hip, kk, 9, col); _seg(ctx, kk, f, 8, col)
        _poly(ctx, [(f[0] - 4, f[1] - 3), (f[0] + 8, f[1] - 3), (f[0] + 11, f[1] + 1), (f[0] - 4, f[1] + 3)], (0.1, 0.07, 0.05), lw=1)
    if not drawn:  # bao kiếm ngắn, màu gỗ sẫm, nằm sát hông
        a0 = (hip[0] + 6, hip[1] - 4); a1 = (hip[0] - 16, hip[1] + 20)
        _seg(ctx, a0, a1, 4, (0.26, 0.13, 0.08))
        _seg(ctx, a0, (a0[0] + 5, a0[1] - 5), 3, (0.3, 0.15, 0.08))
        _seg(ctx, mix(a0, a1, 0.88), a1, 4, shade(gold, 0.7), outline=False)
    xs = [kk[0] for kk in knees]
    sway = 2.5 * s if moving else 0
    hemy = hip[1] + 38
    hl, hr = min(xs) - 13 - sway, max(xs) + 13 - sway
    body = [(sh[0] - 10 * n[0], sh[1] - 10 * n[1]), (sh[0] + 10 * n[0], sh[1] + 10 * n[1]),
            (hip[0] + 12, hip[1]), (hr, hemy), ((hl + hr) / 2, hemy + 2), (hl, hemy), (hip[0] - 12, hip[1])]
    _poly(ctx, body, robe, lw=2)
    _fill(ctx, [body[0], (sh[0] - 2 * n[0], sh[1]), (hip[0] - 3, hip[1]), ((hl + hr) / 2 - 3, hemy + 2), body[5], body[6]],
          (0.15, 0.03, 0.02), 0.3)
    _line(ctx, [(hip[0] - 2, hip[1] + 4), ((hl + hr) / 2 - 2, hemy - 2)], shade(robe, 0.65), 1.0)  # nếp gấp
    _line(ctx, [(sh[0] + 8 * n[0], sh[1] + 8 * n[1] + 3), (hip[0] + 10, hip[1] + 2), (hr - 2, hemy - 3)], LIGHT, 1.6, 0.4)
    _line(ctx, [(hl, hemy - 1), ((hl + hr) / 2, hemy + 1), (hr, hemy - 1)], gold, 2.5)
    nk = _pt(sh, 180 + lean, 2)
    _poly(ctx, [(nk[0] - 4, nk[1]), (nk[0] + 6, nk[1] - 1), (sh[0] + 8 * n[0] - 2, sh[1] + 14)], inner, lw=1)
    _line(ctx, [(nk[0] + 5, nk[1] - 1), (sh[0] + 8 * n[0] - 2, sh[1] + 14), (hip[0] + 4, hip[1] - 4)], gold, 2.2)
    _seg(ctx, (hip[0] - 12, hip[1] - 4), (hip[0] + 12, hip[1] - 4), 4, (0.25, 0.12, 0.08))
    _circle(ctx, hip[0] + 6, hip[1] - 4, 2.3, (0.3, 0.72, 0.55), lw=0.8)
    ctx.save(); ctx.translate(*head); ctx.rotate(math.radians(lean * 0.6)); ctx.scale(1.08, 1.08)
    e = "fear" if anim == "die" and ph < 0.4 else ("determined" if anim == "attack" and expr == "neutral" else expr)
    mo = "A" if (anim == "attack" and 0.35 < ph < 0.6) else mouth
    _face(ctx, skin, e, mo, lw=1.4, closed=(anim == "dead" or (anim == "die" and ph > 0.6)), ph=ph)
    ctx.restore()
    arm(p["armF"], robe, True)
    ctx.restore()


# ------------------------------------------------------------------ cận cảnh
def _bust(ctx, kit, anim, ph, expr, mouth):
    robe = hex2rgb("#B03A2E")
    gold = hex2rgb(kit.get("mau_vien", "#FFC107"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    inner = (0.95, 0.90, 0.78)
    s = math.sin(TAU * ph)
    b = 0.4 * s
    talk = 0 if mouth == "X" else 0.8 * math.sin(TAU * ph * 3)
    tilt = {"sad": 8, "angry": 4, "shout": -6, "fear": -5, "smile": -3, "determined": 2}.get(expr, 0) + talk
    shrug = {"fear": -2.0, "shout": -1.0, "sad": 1.0}.get(expr, 0)
    ctx.save(); ctx.scale(2.2, 2.2)
    sy = b + shrug
    body = [(-22, 30), (-20, -2 + sy), (-12, -9 + sy), (10, -10 + sy), (19, -3 + sy), (22, 30)]
    _poly(ctx, body, robe, lw=1.0)
    _fill(ctx, [(-22, 30), (-20, -2 + sy), (-12, -9 + sy), (-4, -9), (-8, 30)], (0.15, 0.03, 0.02), 0.3)
    _line(ctx, [(12, -8 + sy), (19, -2 + sy), (21, 20)], LIGHT, 1.0, 0.4)
    _line(ctx, [(-19, 4), (-17, 28)], shade(robe, 0.6), 0.8)
    _line(ctx, [(17, 4), (16, 28)], shade(robe, 0.6), 0.8)
    _poly(ctx, [(-5, -9 + sy), (7, -10 + sy), (12, 8), (3, 18)], inner, lw=0.7)
    _fill(ctx, [(-3, -9 + sy), (6, -10 + sy), (5, -4), (-1, -3)], (0.4, 0.25, 0.15), 0.35)  # bóng cằm đổ xuống cổ áo
    _poly(ctx, [(7, -10 + sy), (10, -10 + sy), (15, 9), (5, 22), (3, 18), (12, 8)], gold, lw=0.6)
    _poly(ctx, [(-5, -9 + sy), (-8, -8 + sy), (-1, 14), (3, 18)], gold, lw=0.6)
    # hoa văn mây tròn thời Trần (đĩa thêu)
    ctx.arc(-12, 16, 4.2, 0, TAU); ctx.set_line_width(0.6); _rgba(ctx, gold, 0.85); ctx.stroke()
    for i in range(4):
        a = i * TAU / 4 + 0.4
        cx, cy = -12 + 2.1 * math.cos(a), 16 + 2.1 * math.sin(a)
        ctx.arc(cx, cy, 1.1, a, a + 4.0); ctx.stroke()
    ctx.save(); ctx.translate(2, -26 + b * 0.6); ctx.rotate(math.radians(tilt)); ctx.scale(1.4, 1.4)
    _face(ctx, skin, expr, mouth, lw=0.7, ph=ph)
    ctx.restore()
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc tại điểm chạm đất, quay phải, 100 đơn vị = 1,8 m.
       view="bust": nửa người, gốc giữa ngực, đầu cao ~60 đơn vị."""
    ph = ph % 1.0
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, anim, ph, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
