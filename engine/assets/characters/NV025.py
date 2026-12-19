# -*- coding: utf-8 -*-
"""NV025 - Lý Nam Đế (Lý Bí), Vạn Xuân 542-544. Áo bào đỏ thẫm, mũ trụ vàng, kiếm."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV025", "ten": "Lý Nam Đế (Lý Bí)", "height": 1.03}

TAU = math.tau
GOLD = (0.88, 0.67, 0.20)
GOLD_D = (0.62, 0.43, 0.10)
HAIR = (0.09, 0.06, 0.05)
IRON = (0.80, 0.82, 0.86)
BOOT = (0.13, 0.09, 0.07)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()


def _lit(ctx, rgb, lw=1.5, dark=0.42, hi=0.22):
    """Tô path hiện tại: màu nền + gradient sáng (trên-phải) / tối (dưới-trái) + viền."""
    _c(ctx, rgb); ctx.fill_preserve()
    x1, y1, x2, y2 = ctx.fill_extents()
    g = cairo.LinearGradient(x2, y1, x1, y2)
    g.add_color_stop_rgba(0.0, 1.0, 0.95, 0.80, hi)
    g.add_color_stop_rgba(0.45, 0, 0, 0, 0)
    g.add_color_stop_rgba(1.0, 0.10, 0.02, 0.06, dark)
    ctx.set_source(g); ctx.fill_preserve()
    ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _lpoly(ctx, pts, rgb, lw=1.5, dark=0.42):
    _path(ctx, pts); _lit(ctx, rgb, lw, dark)


def _ell(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()


# ------------------------------------------------------------ khuôn mặt
EXPR = {  # mở mắt, lông mày trong, lông mày ngoài, khóe miệng (+ = cười)
    "neutral": (1.0, 0.0, 0.0, 0.0),
    "angry": (0.8, 1.3, -0.7, -0.5),
    "determined": (0.85, 0.7, -0.2, -0.2),
    "sad": (0.8, -1.2, 0.6, -0.7),
    "shout": (1.2, 1.0, -0.6, -0.3),
    "smile": (0.7, -0.2, 0.1, 1.0),
    "fear": (1.5, -1.3, 0.3, -0.6),
}
MOUTH = {"X": (3.2, 0.0), "A": (3.0, 2.7), "E": (3.5, 1.5), "I": (3.5, 0.8),
         "O": (2.2, 2.3), "U": (1.5, 1.6), "F": (3.0, 0.7)}


def _mouth(ctx, shape, expr, corner):
    w, h = MOUTH.get(shape, MOUTH["X"])
    if expr == "shout":
        h = 1.3 if shape == "X" else max(h, 1.6) * 1.35
        w *= 1.1
    cx, cy = 7.0, 5.7
    lx, rx = cx - w / 2, cx + w / 2
    cy_c = cy - corner * 0.7
    lip = (0.55, 0.25, 0.22)
    if h < 0.2:
        ctx.move_to(lx, cy_c)
        ctx.curve_to(cx - 0.5, cy + corner * 0.6, cx + 0.5, cy + corner * 0.6, rx, cy_c - 0.2)
        ctx.set_line_width(0.75); _c(ctx, (0.25, 0.08, 0.06)); ctx.stroke()
        return 0.0
    top = cy - h * 0.35
    bot = cy + h * 0.65
    ctx.move_to(lx, cy_c)
    ctx.curve_to(lx + w * 0.2, top, rx - w * 0.2, top, rx, cy_c - 0.2)
    ctx.curve_to(rx - w * 0.15, bot, lx + w * 0.15, bot, lx, cy_c)
    ctx.close_path()
    _c(ctx, (0.28, 0.05, 0.05)); ctx.fill_preserve()
    ctx.save(); ctx.clip_preserve()
    if shape in ("E", "I", "F", "A") or expr in ("shout", "smile"):
        ctx.rectangle(lx, top - 1, w, 0.75 + (0.25 if shape == "F" else 0))
        _c(ctx, (0.96, 0.94, 0.88)); ctx.fill()
    if shape in ("A", "O") or (expr == "shout" and h > 1.5):
        _ell(ctx, cx, bot - 0.2, w * 0.32, h * 0.25); _c(ctx, (0.78, 0.35, 0.35)); ctx.fill()
    ctx.restore()
    ctx.set_line_width(0.6); _c(ctx, lip); ctx.stroke()
    if shape == "F":  # môi dưới chạm răng trên
        ctx.move_to(lx + 0.3, cy + 0.6); ctx.curve_to(cx, cy + 1.3, cx, cy + 1.3, rx - 0.3, cy + 0.5)
        ctx.set_line_width(0.9); _c(ctx, lip); ctx.stroke()
    return max(0.0, bot - cy - 0.3)


def _head(ctx, kit, expr="neutral", mouth="X", ph=0.0, dead=False):
    """Đầu trong hệ toạ độ cục bộ, bán kính ~10, quay phải."""
    skin = hex2rgb(kit.get("mau_da", "#c68e5a"))
    tassel = hex2rgb(kit.get("mau_co", "#b71c1c"))
    eo, b_in, b_out, corner = EXPR.get(expr, EXPR["neutral"])
    # tua đỏ phía sau và vè gáy mũ
    sw = 1.5 * math.sin(TAU * ph)
    for i in range(4):
        ctx.move_to(0, -20)
        ctx.curve_to(-5, -19 + i, -9 + sw, -14 + i * 2, -12 + sw - i, -6 + i * 3)
        ctx.set_line_width(1.6); _c(ctx, shade(tassel, 0.85 + 0.05 * i)); ctx.stroke()
    _lpoly(ctx, [(-10, -3), (-12.5, 8.5), (-5, 9.5), (-4, -2)], GOLD_D, 1.0)
    # mặt
    _ell(ctx, 0.6, 0.6, 9.6, 10.4); _lit(ctx, skin, 1.2, 0.38, 0.12)
    # tai + tóc mai
    _ell(ctx, -2.6, 1.8, 1.8, 2.5); _lit(ctx, shade(skin, 0.9), 0.8, 0.3)
    _path(ctx, [(-5, -3), (-1, -3), (-0.5, 0), (-3.5, 1)]); _c(ctx, HAIR); ctx.fill()
    # mắt
    def eye(x, y, rx, ry):
        if dead or eo <= 0.05:
            ctx.move_to(x - rx, y); ctx.curve_to(x - rx * 0.3, y + 0.8, x + rx * 0.3, y + 0.8, x + rx, y)
            ctx.set_line_width(0.6); _c(ctx, HAIR); ctx.stroke(); return
        _ell(ctx, x, y, rx, ry * eo); _c(ctx, (0.97, 0.95, 0.9)); ctx.fill()
        _circle(ctx, x + rx * 0.35, y + 0.05, min(0.95, ry * eo * 0.95) if rx > 1 else 0.5, (0.12, 0.07, 0.04), outline=False)
        _circle(ctx, x + rx * 0.5, y - 0.3, 0.25, (1, 1, 1), outline=False)
        ctx.move_to(x - rx, y + 0.1); ctx.curve_to(x - rx * 0.4, y - ry * eo * 1.3, x + rx * 0.5, y - ry * eo * 1.3, x + rx, y)
        ctx.set_line_width(0.7); _c(ctx, HAIR); ctx.stroke()
    eye(4.6, -0.6, 2.0, 1.2)
    eye(9.4, -0.6, 0.7, 1.0)
    # lông mày (đầu trong ở phía mũi)
    for x0, x1 in ((2.6, 7.0), (8.7, 10.1)):
        ctx.move_to(x0, -3.4 + b_out * 0.6)
        ctx.line_to(x1, -3.4 + b_in * 0.9 if x1 > 9 else -3.6 + b_in * 0.9)
        ctx.set_line_width(1.3 if x0 < 5 else 0.9); _c(ctx, HAIR); ctx.stroke()
    if expr in ("angry", "determined", "shout"):
        _seg(ctx, (7.6, -3.0), (7.9, -1.6), 0.4, shade(skin, 0.7), outline=False)
    if expr == "smile":
        _seg(ctx, (4.0, 3.5), (5.3, 4.2), 0.4, shade(skin, 0.7), outline=False)
    # mũi
    _path(ctx, [(9.0, -1.2), (11.6, 2.9), (9.4, 3.4)]); _lit(ctx, skin, 0.8, 0.25, 0.1)
    # miệng
    drop = _mouth(ctx, mouth, expr, corner)
    # ria + râu cằm + râu quai nón ngắn
    _path(ctx, [(9.6, 3.7), (7.2, 4.4), (4.6, 6.2 - corner * 0.4), (5.3, 4.5), (7.4, 3.5)]); _c(ctx, HAIR); ctx.fill()
    _path(ctx, [(9.7, 3.7), (10.6, 5.0 - corner * 0.3), (9.0, 4.4)]); ctx.fill()
    _path(ctx, [(0.5, 4.5), (2.8, 8.5 + drop), (6.0, 10.2 + drop), (9.0, 8.4 + drop), (7.8, 15.0 + drop),
                (5.0, 12.0 + drop), (1.0, 8.0)])
    _c(ctx, HAIR); ctx.fill()
    _seg(ctx, (7.6, 11.0 + drop), (6.9, 14.0 + drop), 0.3, (0.3, 0.25, 0.22), outline=False)
    # mũ trụ vàng: vành, chỏm, chóp, ngù
    ctx.arc(0.2, -3.2, 10.6, math.pi, TAU); ctx.close_path(); _lit(ctx, GOLD, 1.2, 0.45, 0.35)
    _seg(ctx, (-3, -12.5), (6.5, -11), 0.7, (1, 0.93, 0.6), outline=False)
    _lpoly(ctx, [(-11, -2.2), (11.2, -3.6), (11.3, -6.0), (-10.8, -5.0)], GOLD_D, 1.0)
    for x in (-6, -1, 4, 9):
        _circle(ctx, x, -4.0 - x * 0.05, 0.6, (1, 0.9, 0.5), outline=False)
    _lpoly(ctx, [(-1.8, -12.8), (2.2, -12.8), (0.3, -21.0)], GOLD, 1.0)
    _circle(ctx, 0.3, -20.6, 1.4, tassel, lw=0.7)


# ------------------------------------------------------------ kiếm
def _sword(ctx, hand, ang, kit):
    tassel = hex2rgb(kit.get("mau_co", "#b71c1c"))
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    P = lambda t, s: (hand[0] + d[0] * t + n[0] * s, hand[1] + d[1] * t + n[1] * s)
    _seg(ctx, P(-9, 0), P(-13, 1), 1, tassel, outline=False)
    _seg(ctx, P(-13, 1), P(-19, 3), 1.6, tassel, outline=False)
    _seg(ctx, P(-8, 0), P(3, 0), 3, (0.35, 0.12, 0.08))
    _circle(ctx, *P(-8.5, 0), 2.0, GOLD, lw=0.8)
    _path(ctx, [P(4, -2), P(4, 2), P(48, 1.3), P(53, 0), P(48, -1.3)]); _lit(ctx, IRON, 1.1, 0.35, 0.5)
    _seg(ctx, P(6, 0), P(47, 0), 0.5, shade(IRON, 0.7), outline=False)
    _lpoly(ctx, [P(2.5, -6), P(5, -5), P(5, 5), P(2.5, 6)], GOLD, 1.0)


# ------------------------------------------------------------ toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    robe = mix(hex2rgb(kit.get("mau_ao", "#A1371B")), (0.69, 0.23, 0.18), 0.7)
    skin = hex2rgb(kit.get("mau_da", "#c68e5a"))
    p = pose(anim, ph, "slash")
    if anim == "idle":
        p["armB"] = (18 + 2 * math.sin(TAU * ph), 18)
    dead = anim == "dead" or (anim == "die" and ph > 0.7)
    if anim in ("die", "dead"):
        expr = "fear" if anim == "die" and ph < 0.5 else "sad"
    # bóng đổ dưới chân
    k = abs(p["rot"]) / 95.0
    _ell(ctx, 4 - 40 * k, 0, 26 + 40 * k, 5); _c(ctx, (0.05, 0.03, 0.02), 0.32); ctx.fill()
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -51 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 31)
    neck = _pt(sh, 180 + lean, 6)
    headc = _pt(sh, 180 + lean, 14)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    pants = (0.28, 0.13, 0.10)

    def leg(lg, col):
        kn = _pt(hip, lg[0], 25); f = _pt(kn, lg[0] - lg[1], 24)
        _seg(ctx, hip, kn, 10, col); _seg(ctx, kn, f, 8.5, col)
        _seg(ctx, mix(kn, f, 0.45), f, 9, BOOT)
        _lpoly(ctx, [(f[0] - 4, f[1] - 4), (f[0] + 10, f[1] - 2), (f[0] + 11, f[1] + 2), (f[0] - 4, f[1] + 2)], BOOT, 1.0)

    def arm(a, col, cuff):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 9, col); _seg(ctx, e, h, 8, col)
        _seg(ctx, _pt(h, a[0] + a[1] + 180, 4), _pt(h, a[0] + a[1] + 180, 2), 9, cuff, outline=False)
        _circle(ctx, h[0], h[1], 3.6, skin, lw=1)
        return h, a[0] + a[1]

    # tay xa (sau thân, tối hơn)
    arm(p["armF"], shade(robe, 0.62), GOLD_D)
    leg(p["legB"], shade(pants, 0.75))
    leg(p["legF"], pants)
    # vạt áo bào
    swing = 0.18 * (p["legF"][0] + p["legB"][0]) / 2 + lean * 0.3
    hem = hip[1] + 33
    skirt = [(hip[0] - 12, hip[1] - 3), (hip[0] + 12, hip[1] - 3), (hip[0] + 17 + swing, hem - 2),
             (hip[0] - 18 + swing * 0.6, hem + 1)]
    _lpoly(ctx, skirt, shade(robe, 0.92), 1.6)
    _seg(ctx, (hip[0] - 18 + swing * 0.6, hem), (hip[0] + 17 + swing, hem - 2.5), 2.5, GOLD)
    _seg(ctx, (hip[0] + 6, hip[1]), (hip[0] + 9 + swing, hem - 2), 1, shade(robe, 0.55), outline=False)
    # thân áo
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 11 * n[0], sh[1] + 11 * n[1]), (sh[0] - 11 * n[0], sh[1] - 11 * n[1])]
    _lpoly(ctx, torso, robe, 1.8)
    # cổ áo giao lĩnh viền vàng
    _seg(ctx, (sh[0] - 4 * n[0], sh[1] - 4 * n[1]), mix(sh, hip, 0.45), 2, GOLD, outline=False)
    _seg(ctx, (sh[0] + 6 * n[0], sh[1] + 6 * n[1]), mix(sh, hip, 0.45), 2, GOLD, outline=False)
    # hộ tâm kính + đai
    mid = mix(sh, hip, 0.42)
    _circle(ctx, mid[0] + 3, mid[1], 4.5, GOLD, lw=1)
    _circle(ctx, mid[0] + 3, mid[1], 2.2, GOLD_D, outline=False)
    _seg(ctx, (hip[0] - 11 * n[0], hip[1] - 3), (hip[0] + 11 * n[0], hip[1] - 3 + 11 * n[1] * 0.2), 4, GOLD)
    _circle(ctx, hip[0] + 5, hip[1] - 3, 2, (0.30, 0.65, 0.45), lw=0.8)
    # cổ + đầu
    _seg(ctx, sh, neck, 7, shade(skin, 0.85))
    ctx.save(); ctx.translate(*headc); ctx.rotate(math.radians(-lean * 0.6))
    ctx.translate(-0.6, -0.6); ctx.scale(0.98, 0.98)
    _head(ctx, kit, expr, mouth, ph, dead)
    ctx.restore()
    # giáp vai vàng
    _ell(ctx, sh[0] + 2, sh[1] + 3, 7, 5); _lit(ctx, GOLD, 1.2, 0.4, 0.3)
    # tay gần cầm kiếm
    hS, aS = arm(p["armB"], robe, GOLD)
    if anim != "dead":
        _sword(ctx, hS, aS, kit)
    else:
        _sword(ctx, (hS[0] + 4, hS[1] + 6), aS + 40, kit)
    # vệt chém
    if anim == "attack" and 0.38 < ph < 0.6:
        ctx.arc(sh[0], sh[1], 62, -2.4, 0.3)
        ctx.set_line_width(3); _c(ctx, (1, 0.97, 0.85), 0.55); ctx.stroke()
    ctx.restore()


# ------------------------------------------------------------ cận cảnh
def _bust(ctx, kit, ph, expr, mouth):
    robe = mix(hex2rgb(kit.get("mau_ao", "#A1371B")), (0.69, 0.23, 0.18), 0.7)
    skin = hex2rgb(kit.get("mau_da", "#c68e5a"))
    br = 0.8 * math.sin(TAU * ph)
    tilt = {"angry": 4, "shout": -5, "sad": 7, "fear": -3, "determined": 2}.get(expr, 0)
    # bóng nền mềm phía sau
    _ell(ctx, -8, 30, 52, 30); _c(ctx, (0.05, 0.03, 0.02), 0.18); ctx.fill()
    # thân
    _lpoly(ctx, [(-44, 46), (46, 46), (40, -4 + br), (18, -14 + br), (-16, -14 + br), (-38, -4 + br)], robe, 2.2)
    _lpoly(ctx, [(-8, -14 + br), (12, -14 + br), (6, 8), (-2, 8)], shade(skin, 0.85), 1.5)
    # cổ áo giao lĩnh
    _seg(ctx, (-12, -13 + br), (14, 30), 5, GOLD)
    _seg(ctx, (16, -13 + br), (4, 12), 5, GOLD)
    _seg(ctx, (-30, 44), (36, 44), 7, GOLD)
    _circle(ctx, -12, 22, 7, GOLD, lw=1.5)
    _circle(ctx, -12, 22, 3.5, GOLD_D, outline=False)
    # giáp vai
    for x, s in ((-30, 0.75), (30, 1.0)):
        _ell(ctx, x, -2 + br, 15, 10); _lit(ctx, shade(GOLD, s), 1.6, 0.4, 0.3)
        _seg(ctx, (x - 10, 2 + br), (x + 10, 2 + br), 1.2, GOLD_D, outline=False)
    # chuôi kiếm ở hông
    _seg(ctx, (30, 40), (40, 24), 5, (0.35, 0.12, 0.08))
    _circle(ctx, 41, 22, 3, GOLD, lw=1)
    # đầu
    ctx.save(); ctx.translate(4, -42 + br * 0.5); ctx.rotate(math.radians(tilt)); ctx.scale(2.45, 2.45)
    _head(ctx, kit, expr, mouth, ph, False)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 đơn vị = 1,8 m.
       view="bust": nửa người, gốc ở giữa ngực, đầu cao khoảng 60 đơn vị."""
    ph = ph % 1.0
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        ctx.scale(META["height"], META["height"])
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
