# -*- coding: utf-8 -*-
"""NV057 - Lão ngư Bạch Đằng (năm 938): ông già nón lá, da nâu, sào tre, áo the nâu.
Vẽ bằng cairo theo phong cách cắt giấy 2D, một nguồn sáng từ trên-trái."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV057", "ten": "Lão ngư Bạch Đằng", "height": 0.96}

TAU = math.tau
DARK = (0.22, 0.12, 0.08)
LIP = (0.50, 0.26, 0.20)
BEARD = (0.90, 0.88, 0.84)
BROW = (0.36, 0.30, 0.27)
HAIR = (0.78, 0.76, 0.72)
HAT = (0.84, 0.72, 0.46)
POLE = (0.78, 0.70, 0.40)
BASKET = (0.58, 0.44, 0.24)
CHEEK = (0.86, 0.46, 0.38)
SASH_DEF = (0.627, 0.322, 0.176)
TEETH = (0.96, 0.95, 0.92)
WHITE_EYE = (0.97, 0.96, 0.93)

# Biểu cảm: lông mày trong/ngoài (bi/bo), độ cong khóe miệng, cỡ mắt, nheo mắt, đồng tử, má hồng
EXPR = {
    "neutral":    dict(bi=-4.6, bo=-4.6, corner=0.0, eye=1.0, squint=False, pupil=0.55, blush=0.0),
    "angry":      dict(bi=-1.8, bo=-6.8, corner=-0.8, eye=0.85, squint=False, pupil=0.45, blush=0.0),
    "determined": dict(bi=-3.4, bo=-5.0, corner=-0.3, eye=0.95, squint=False, pupil=0.55, blush=0.0),
    "sad":        dict(bi=-7.0, bo=-3.2, corner=-1.4, eye=0.95, squint=False, pupil=0.6, blush=0.0),
    "shout":      dict(bi=-6.2, bo=-6.4, corner=-0.3, eye=1.2, squint=False, pupil=0.4, blush=0.0),
    "smile":      dict(bi=-5.0, bo=-5.4, corner=1.3, eye=0.9, squint=True, pupil=0.6, blush=1.0),
    "fear":       dict(bi=-7.8, bo=-7.8, corner=-0.2, eye=1.5, squint=False, pupil=0.22, blush=0.0),
}

# Khẩu hình: (bán kính ngang, bán kính dọc, lệch x, dịch y)
VISEME = {
    "A": (1.7, 2.3, 0.0, -0.3),
    "E": (2.3, 1.3, 0.0, -0.2),
    "I": (2.6, 0.8, 0.0, 0.0),
    "O": (1.3, 1.6, 0.0, -0.3),
    "U": (0.9, 0.9, 1.0, -0.2),
}


def _ell(ctx, x, y, rx, ry, rgb, outline=False, lw=1.2, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1.0, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        ctx.set_source_rgba(OUTLINE[0], OUTLINE[1], OUTLINE[2], 1.0)
        ctx.stroke()
    else:
        ctx.fill()


def _kit_colors(kit):
    g = lambda k, d: hex2rgb(kit.get(k) or d)
    cloth = g("mau_ao", "#795548")
    return dict(
        cloth=cloth,
        trim=g("mau_vien", "#FFE082"),
        skin=g("mau_da", "#C68E5A"),
        pants=shade(cloth, 0.68),
        sash=SASH_DEF,
    )


# ---------------------------------------------------------------- đầu
def _head(ctx, c, S, lean, expr, vis, cols, hatfit=False):
    """Đầu + nón lá + khuôn mặt. Toạ độ cục bộ: R = 10, tâm (0,0), mặt hướng phải.
    hatfit: nón đội ngập đầu, vành ngang trán (bản cũ: vành nằm trên đỉnh đầu, cận cảnh trông như nón lơ lửng)."""
    e = EXPR.get(expr, EXPR["neutral"])
    skin, cloth = cols["skin"], cols["cloth"]
    skin_dk = shade(skin, 0.74)
    cl, sn = math.cos(math.radians(lean)), math.sin(math.radians(lean))

    def T(x, y):
        return (c[0] + (x * cl - y * sn) * S, c[1] + (x * sn + y * cl) * S)

    def dot(x, y, r, rgb, outline=False, lw=1.0):
        px, py = T(x, y)
        _circle(ctx, px, py, r * S, rgb, outline, lw * S)

    def seg(p, q, w, rgb, outline=False):
        _seg(ctx, T(*p), T(*q), w * S, rgb, outline)

    def poly(pts, rgb, outline=True, lw=1.0):
        _poly(ctx, [T(*p) for p in pts], rgb, outline, lw * S)

    # tóc bạc sau gáy
    poly([(-9, -3), (-6, -8), (-1, -9), (-3, -3), (-8, 4)], HAIR, outline=False)
    # tai
    dot(-1.2, 0.6, 2.3, skin, outline=True, lw=0.9)
    # đầu
    dot(0, 0, 10, skin, outline=True, lw=1.6)
    # khối sáng trái-trên, bóng tối phải-dưới (nguồn sáng trên-trái)
    poly([(-7, -5), (-2, -8), (-6, 0)], mix(skin, (1, 1, 1), 0.18), outline=False)
    arc = [T(10 * math.cos(a), 10 * math.sin(a)) for a in [-1.25 + i * 0.25 for i in range(11)]]
    _poly(ctx, arc + [T(3, 0)], shade(skin, 0.80), outline=False)
    # bóng vành nón đổ xuống trán và má
    poly([(-8, -6), (8, -6), (7, -4), (-7, -3.5)], shade(skin, 0.66), outline=False)
    # nếp nhăn trán, má, quầng mắt
    seg((-3.5, -8.0), (3.0, -8.2), 0.45, skin_dk)
    seg((7.0, 1.4), (7.6, 4.2), 0.55, skin_dk)
    seg((-6.0, 1.0), (-4.5, 5.0), 0.45, skin_dk)
    if e["blush"]:
        dot(5.6, 2.8, 1.6, CHEEK)

    # mắt: tròng trắng lớn, mi trên dày, đồng tử cỡ theo biểu cảm
    for ex in (2.6, 6.2):
        if e["squint"]:
            seg((ex - 1.1, -1.5), (ex + 1.1, -1.5), 0.7, DARK)
            seg((ex - 1.2, -1.0), (ex + 0.9, -0.2), 0.4, skin_dk)
        else:
            r = 1.35 * e["eye"]
            dot(ex, -1.5, r, WHITE_EYE, outline=True, lw=0.5)
            dot(ex + 0.35, -1.5, r * e["pupil"] + 0.35, DARK)
            dot(ex + 0.8, -2.1, 0.35, (1, 1, 1))
            seg((ex - 1.6, -1.5 - r - 0.3), (ex + 1.4, -1.5 - r - 0.2), 0.7, DARK)
            seg((ex - 1.2, -0.2), (ex + 1.0, -0.2), 0.35, skin_dk)
    # lông mày nâu xám: ngoài -> trong (phía mũi)
    for ex in (2.6, 6.2):
        seg((ex - 1.9, e["bo"]), (ex + 1.7, e["bi"]), 0.8, BROW)

    # mũi: sống mũi + cánh mũi tối
    seg((7.6, -0.6), (8.7, 2.1), 0.8, skin_dk)
    seg((8.7, 2.1), (7.1, 2.5), 0.6, skin_dk)

    # râu bạc tách sợi, nằm dưới miệng
    poly([(-3, 6.5), (0.5, 8.4), (4.5, 8.8), (8.6, 7.6), (8.4, 6.4),
          (7.2, 11.5), (3.4, 15.0), (-0.8, 12.2), (-3, 8.4)], BEARD, outline=True, lw=0.8)
    for sx in (1.0, 3.5, 6.0):
        seg((sx, 9.4), (sx + 1.2, 13.2), 0.35, shade(BEARD, 0.75))

    # miệng (my = 4.6, nằm trên râu)
    mx, my = 5.4, 4.6
    if expr == "shout" and vis == "X":
        rx, ry, dx, dy = 2.0, 2.4, 0.0, -0.2
    elif vis in VISEME:
        rx, ry, dx, dy = VISEME[vis]
    else:
        rx = None
    if rx is not None:
        px, py = T(mx + dx, my + dy)
        _ell(ctx, px, py, rx * S, ry * S, LIP, outline=True, lw=0.8 * S)
        _ell(ctx, px, py + 0.2 * S, rx * 0.72 * S, ry * 0.66 * S, DARK)
        seg((mx - 2.0 + dx, my - ry * 0.8 + dy), (mx + 2.0 + dx, my - ry * 0.8 + dy), 0.5, DARK)
    elif vis == "F":
        poly([(mx - 1.7, my - 0.3), (mx + 1.9, my - 0.3), (mx + 1.9, my + 0.5), (mx - 1.7, my + 0.5)],
             TEETH, outline=False)
        seg((mx - 1.9, my + 0.8), (mx + 1.9, my + 0.9), 1.0, LIP)
    else:  # X: khép môi, khóe miệng cong theo biểu cảm
        k = e["corner"]
        seg((mx - 2.3, my - 0.6 * k), (mx, my + 0.4), 0.8, DARK)
        seg((mx, my + 0.4), (mx + 2.3, my - 0.6 * k), 0.8, DARK)
        seg((mx - 2.4, my - 0.6 * k), (mx - 2.6, my - 0.6 * k + 0.5 - 0.8 * k), 0.5, DARK)

    # nón lá: vành rộng, đỉnh nhọn; mặt trên có vùng sáng, mặt dưới tối
    d = 3.6 if hatfit else 0.0      # hatfit: hạ cả nón để vành nằm ngang trán, đỉnh đầu khuất trong lòng nón
    poly([(-27, -14 + d), (-14, -23 + d), (-3, -30 + d), (8, -23 + d), (23, -14 + d), (-3, -10 + d)], HAT,
         outline=True, lw=1.4)
    poly([(-26, -15 + d), (-14, -23 + d), (-6, -26 + d), (-10, -16 + d)], mix(HAT, (1, 1, 1), 0.25), outline=False)
    for tx, ty in ((-20, -14), (-9, -12), (3, -12), (14, -14)):
        seg((-3, -30 + d), (tx, ty + d), 0.55, shade(HAT, 0.78))
    _ell(ctx, *T(-2, -13.5 + d), 25 * S, 4.8 * S, HAT, outline=True, lw=1.2 * S)
    _ell(ctx, *T(-2, -11.8 + d), 19 * S, 2.8 * S, shade(HAT, 0.62), a=0.9)
    seg((-21, -10 + d), (-9, 5), 0.5, DARK)  # dây quai nón


# ---------------------------------------------------------------- thân & chi
def _arm(ctx, sh, hand, col, skin, bend=6.0):
    el = ((sh[0] + hand[0]) / 2 - 3, (sh[1] + hand[1]) / 2 + bend)
    _seg(ctx, sh, el, 6.5, col)
    _seg(ctx, el, hand, 5.5, col)
    _circle(ctx, hand[0], hand[1], 2.8, skin, lw=1.0)


def _leg(ctx, hip, a, bend, col, shoe=(0.20, 0.14, 0.10)):
    k = _pt(hip, a, 22)
    f = _pt(k, a - bend, 22)
    f = (f[0], min(f[1], 0.0))
    _seg(ctx, hip, k, 8.5, col)
    _seg(ctx, k, f, 7.5, col)
    _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 8, f[1] - 2), (f[0] + 8, f[1] + 2), (f[0] - 3, f[1] + 2)], shoe, lw=1.0)


def _pole(ctx, back, front):
    """Sào tre: thân có mấu."""
    _seg(ctx, back, front, 3.2, POLE)
    for t in (0.2, 0.55, 0.85):
        m = (back[0] + (front[0] - back[0]) * t, back[1] + (front[1] - back[1]) * t)
        _seg(ctx, (m[0], m[1] - 2), (m[0], m[1] + 2), 1.0, shade(POLE, 0.7), outline=False)


def _basket(ctx, b):
    _seg(ctx, (b[0] - 6, b[1] - 1), (b[0] - 6, b[1] + 6), 0.8, DARK, outline=False)
    _seg(ctx, (b[0] + 6, b[1] - 1), (b[0] + 6, b[1] + 6), 0.8, DARK, outline=False)
    _poly(ctx, [(b[0] - 8, b[1] + 4), (b[0] + 8, b[1] + 4), (b[0] + 6, b[1] + 18), (b[0] - 6, b[1] + 18)], BASKET, lw=1.2)
    for i in range(3):
        y = b[1] + 7 + i * 4
        _seg(ctx, (b[0] - 7, y), (b[0] + 7, y), 0.6, shade(BASKET, 0.7), outline=False)


def _shadow(ctx, cx, cy, rx):
    """Bóng đổ dưới chân: nguồn sáng trên-trái nên bóng lệch sang phải, đậm ở gần chân."""
    _ell(ctx, cx + 8, cy, rx, rx * 0.16, (0.0, 0.0, 0.0), a=0.35)
    _ell(ctx, cx + 4, cy, rx * 0.6, rx * 0.09, (0.0, 0.0, 0.0), a=0.35)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, cols, anim, ph, expr, vis, hatfit=False):
    s = math.sin(TAU * ph)
    c = math.cos(TAU * ph)
    rot = 0.0
    if anim == "die":
        rot = -95 * min(1.0, ph * 1.3)
    elif anim == "dead":
        rot = -95
    lean = 12.0
    amp = {"walk": 14, "run": 22}.get(anim, 0)
    if anim in ("walk", "run"):
        lean += 3
    if anim == "attack":
        lean += 6
    bob = (1.6 if anim == "run" else 1.0) * abs(s) if anim in ("walk", "run") else 0.6 * s
    # quán tính: thân và sào lắc ngược nhịp bước
    sway = 1.5 * c if anim in ("walk", "run") else 0.0

    ctx.save()
    if rot:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(rot))
    if rot != -95:
        _shadow(ctx, 0, 1, 42)

    hip = (0, -44 - bob)
    sh = _pt(hip, 180 + lean, 30)
    sh = (sh[0] + sway, sh[1])
    hc = _pt(sh, 180 + lean + 6, 13)
    skin, cloth, pants = cols["skin"], cols["cloth"], cols["pants"]

    _leg(ctx, hip, -amp * s, 8 + 10 * max(0.0, c), shade(pants, 0.85))
    if anim == "attack":
        k = min(1.0, ph / 0.55)
        a = 160 - 110 * k
        d = (math.sin(math.radians(a)), math.cos(math.radians(a)))
        G = (sh[0] + 10, sh[1] + 4)
        front = (G[0] + d[0] * 95, G[1] + d[1] * 95)
        back = (G[0] - d[0] * 40, G[1] - d[1] * 40)
        hB = (G[0] - d[0] * 18, G[1] - d[1] * 18)
        hF = G
    else:
        front = (sh[0] + 50, sh[1] - 10 - bob * 0.4 * s + 2 * c)
        back = (sh[0] - 46, sh[1] + 14 + bob * 0.4 * s - 2 * c)
        hB = (sh[0] - 6, sh[1] + 4)
        hF = (sh[0] + 10, sh[1] + 2)
    _arm(ctx, sh, hB, shade(cloth, 0.78), skin)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 10 * n[0], sh[1] + 10 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, cloth)
    # vùng sáng trái và vùng tối phải thân
    _poly(ctx, [(sh[0] - 8 * n[0], sh[1] - 8 * n[1]), (hip[0] - 8 * n[0], hip[1] - 6),
                (hip[0] - 3, hip[1] + 4), (sh[0] - 2, sh[1] + 4)], mix(cloth, (1, 1, 1), 0.14), outline=False)
    _poly(ctx, [(hip[0] + 2, hip[1] - 2), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
                (sh[0] + 10 * n[0], sh[1] + 10 * n[1]), (sh[0] + 2, sh[1] + 2)], shade(cloth, 0.74), outline=False)
    _poly(ctx, [(sh[0] - 4, sh[1] + 1), (sh[0] + 8, sh[1] + 1), (sh[0] + 3, sh[1] + 10)], cols["trim"], lw=1.0)
    _poly(ctx, [(hip[0] - 13, hip[1] - 2), (hip[0] + 13, hip[1] - 2), (hip[0] + 16, hip[1] + 18), (hip[0] - 16, hip[1] + 18)],
          shade(cloth, 0.92), lw=1.4)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3.5, cols["sash"], outline=False)
    _leg(ctx, hip, amp * s, 8 + 10 * max(0.0, -c), pants)

    if anim != "attack":
        _pole(ctx, back, front)
        _basket(ctx, back)
    _arm(ctx, sh, hF, cloth, skin)
    if anim == "attack":
        _pole(ctx, back, front)
        _basket(ctx, back)

    _head(ctx, hc, 1.0, lean * 0.6, expr, vis, cols, hatfit)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, cols, expr, vis, ph, hatfit=False):
    cloth, skin = cols["cloth"], cols["skin"]
    bob = 1.2 * math.sin(TAU * ph)
    # cổ nối đầu với thân (bản cũ thiếu cổ: đầu lơ lửng trên thân khi quay cận)
    _poly(ctx, [(-9, -36 + bob), (9, -36 + bob), (11, -10), (-11, -10)], shade(skin, 0.88), lw=1.4)
    _poly(ctx, [(-52, -14), (52, -14), (62, 60), (-62, 60)], cloth, lw=2.0)
    _poly(ctx, [(30, -14), (52, -14), (62, 60), (38, 60)], shade(cloth, 0.76), outline=False)
    _poly(ctx, [(-50, -12), (-30, -12), (-36, 30), (-52, 20)], mix(cloth, (1, 1, 1), 0.16), outline=False)
    _poly(ctx, [(-14, -14), (14, -14), (0, 10)], cols["trim"], lw=1.4)
    _poly(ctx, [(-10, -14), (10, -14), (0, 4)], shade(skin, 0.95), lw=1.0)
    _seg(ctx, (-50, 26), (50, 40), 7, cols["sash"], outline=False)
    _seg(ctx, (-48, 14), (-20, 40), 0.7, shade(cloth, 0.6), outline=False)
    # tay áo hai bên thân, vẽ sau thân để còn thấy (bản cũ bị thân che mất)
    _arm(ctx, (-50, -8), (-58, 52 + bob), shade(cloth, 0.80), skin, bend=-3)
    _arm(ctx, (50, -8), (58, 52 + bob), shade(cloth, 0.70), skin, bend=3)
    _head(ctx, (0, -50 + bob), 2.3, 4 * math.sin(TAU * ph) + 2, expr, vis, cols, hatfit)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", hatfit=False):
    """view="full": toàn thân, gốc ở điểm chạm đất, mặt hướng phải, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc giữa ngực.
    anim: idle | walk | run | attack | die | dead ; expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt).
    hatfit: nón đội ngập đầu (hatfit-1, phim chưa PASS; mặc định giữ hình cũ cho phim đã giao)."""
    kit = kit or {}
    cols = _kit_colors(kit)
    expr = expr if expr in EXPR else "neutral"
    vis = mouth if (mouth in VISEME or mouth == "F") else "X"
    ctx.save()
    if view == "bust":
        _bust(ctx, cols, expr, vis, ph % 1.0, hatfit)
    else:
        _full(ctx, cols, anim, ph % 1.0, expr, vis, hatfit)
    ctx.restore()
