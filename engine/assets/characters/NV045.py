# -*- coding: utf-8 -*-
"""NV045 Khúc Hạo – Tiết độ sứ, nhà cải cách (905–930).
Cutout 2D bằng cairo. Gốc: điểm chạm đất (view full) hoặc giữa ngực (view bust).
Nguồn sáng: trên-trái (buổi sáng); mảng tối ở phía phải, bóng đổ xuống phải-dưới."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV045", "ten": "Khúc Hạo", "height": 1.0}
TAU = math.tau
PURPLE = hex2rgb("#76448A")
INK = (0.12, 0.09, 0.08)
PAPER = (0.93, 0.88, 0.74)
BROWN = (0.36, 0.24, 0.14)
HAIR = (0.14, 0.11, 0.10)
GREY = (0.62, 0.60, 0.58)
LIGHT = (1.0, 0.97, 0.88)
HOOF = (0.08, 0.05, 0.04)
IRIS = (0.10, 0.07, 0.05)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _fill(ctx, pts, rgb, a=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _c(ctx, rgb, a)
    ctx.fill()


def _ell(ctx, x, y, rx, ry, rgb, a=1.0, outline=False, lw=1.6):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _curve(ctx, pts, rgb, w):
    ctx.move_to(*pts[0])
    ctx.curve_to(*pts[1], *pts[2], *pts[3])
    ctx.set_line_width(w)
    ctx.set_line_cap(1)
    _c(ctx, rgb)
    ctx.stroke()


def _kit_colors(kit):
    gold = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    return dict(
        cloth=hex2rgb(kit.get("mau_ao", "#1565C0")),
        armor=hex2rgb(kit.get("mau_giap", "#5D4037")),
        trim=gold,
        skin=hex2rgb(kit.get("mau_da", "#C68E5A")),
        banner=hex2rgb(kit.get("mau_co", "#0D47A1")),
        hat=mix(gold, (0.5, 0.35, 0.15), 0.5),
    )


# ------------------------------------------------------------ khuôn mặt
# Mỗi biểu cảm: (độ mở mắt, góc mày trong, góc mày ngoài, độ cong miệng, mí sập)
EXPR = {
    "neutral":    dict(eye=0.09, bin=-0.30, bout=-0.32, bend=0.00, lid=0.00),
    "angry":      dict(eye=0.05, bin=-0.12, bout=-0.44, bend=0.04, lid=0.30),
    "determined": dict(eye=0.06, bin=-0.22, bout=-0.40, bend=0.00, lid=0.18),
    "sad":        dict(eye=0.07, bin=-0.44, bout=-0.22, bend=0.12, lid=0.06),
    "shout":      dict(eye=0.11, bin=-0.46, bout=-0.42, bend=0.00, lid=0.00),
    "smile":      dict(eye=0.03, bin=-0.34, bout=-0.30, bend=-0.14, lid=0.10),
    "fear":       dict(eye=0.13, bin=-0.50, bout=-0.26, bend=0.00, lid=0.00),
}


def _hat(ctx, cx, cy, s, hat):
    F = lambda u, v: (cx + u * s, cy + v * s)
    _poly(ctx, [F(-0.66, -0.50), F(0.66, -0.50), F(0.12, -1.18)], hat, lw=1.6)
    _poly(ctx, [F(-1.12, -0.40), F(1.12, -0.40), F(0.92, -0.56), F(-0.92, -0.56)], hat, lw=1.6)
    _poly(ctx, [F(0.08, -0.52), F(0.66, -0.50), F(0.12, -1.18)], shade(hat, 0.68), outline=False)
    _poly(ctx, [F(-0.56, -0.54), F(0.05, -0.54), F(-0.05, -0.78), F(-0.46, -0.68)], shade(hat, 1.12), outline=False)


def _mouth(ctx, cx, cy, s, expr, mouth, skin):
    F = lambda u, v: (cx + u * s, cy + v * s)
    E = EXPR.get(expr, EXPR["neutral"])
    mx, my = 0.44, 0.46
    lw = max(2.4, 0.10 * s)
    if mouth == "X":          # m, b, p: môi khép
        bend = E["bend"]
        _curve(ctx, [F(mx - 0.20, my), F(mx - 0.06, my + bend),
                     F(mx + 0.06, my + bend), F(mx + 0.20, my - (0.04 if expr == "smile" else 0.0))], INK, lw)
        return
    if mouth == "A":          # a: há rộng
        ry = 0.22 if expr == "shout" else 0.18
        _ell(ctx, *F(mx, my + 0.02), 0.16 * s, ry * s, INK, outline=True, lw=1.0)
        _ell(ctx, *F(mx, my + 0.11), 0.10 * s, 0.06 * s, (0.72, 0.28, 0.26), outline=False)
    elif mouth == "E":        # e: há vừa, bẹt ngang
        _ell(ctx, *F(mx, my), 0.24 * s, 0.13 * s, INK, outline=True, lw=1.0)
        _ell(ctx, *F(mx, my + 0.06), 0.13 * s, 0.05 * s, (0.72, 0.28, 0.26), outline=False)
    elif mouth == "I":        # i, y: khe hẹp, khóe kéo ngang
        _seg(ctx, F(mx - 0.26, my - 0.02), F(mx + 0.26, my + 0.01), lw * 1.6, INK, outline=False)
        _seg(ctx, F(mx - 0.26, my - 0.02), F(mx - 0.34, my - 0.10), lw, INK, outline=False)
        _seg(ctx, F(mx + 0.26, my + 0.01), F(mx + 0.34, my - 0.08), lw, INK, outline=False)
    elif mouth == "O":        # o, ô, ơ: tròn lớn
        _ell(ctx, *F(mx - 0.02, my), 0.14 * s, 0.15 * s, INK, outline=True, lw=1.0)
        _ell(ctx, *F(mx - 0.02, my + 0.06), 0.08 * s, 0.07 * s, (0.72, 0.28, 0.26), outline=False)
    elif mouth == "U":        # u, ư: môi chu ra, viền môi rõ
        _ell(ctx, *F(mx + 0.08, my), 0.13 * s, 0.13 * s, shade(skin, 0.7), outline=True, lw=1.6)
        _ell(ctx, *F(mx + 0.07, my), 0.07 * s, 0.07 * s, INK)
    elif mouth == "F":        # ph, v: răng trên chạm môi dưới
        _poly(ctx, [F(mx - 0.20, my - 0.06), F(mx + 0.20, my - 0.06), F(mx + 0.18, my + 0.06),
                    F(mx - 0.18, my + 0.06)], (0.98, 0.97, 0.92), lw=1.4)
        _seg(ctx, F(mx - 0.22, my + 0.08), F(mx + 0.22, my + 0.08), lw * 1.2, INK, outline=False)


def _face(ctx, cx, cy, s, expr, mouth, skin, beard_col, hat=None, hair_back=True):
    F = lambda u, v: (cx + u * s, cy + v * s)
    E = EXPR.get(expr, EXPR["neutral"])
    _circle(ctx, cx, cy, s, skin, lw=1.6)
    _ell(ctx, *F(-0.32, -0.36), 0.30 * s, 0.18 * s, LIGHT, a=0.42)          # ánh sáng trên-trái
    _fill(ctx, [F(0.45, -0.7), F(1.0, -0.2), F(1.0, 0.6), F(0.55, 0.35)], (0.10, 0.05, 0.03), 0.26)
    if hair_back:
        _poly(ctx, [F(-1.0, -0.12), F(-0.78, -0.82), F(-0.15, -0.97), F(-0.5, -0.22)], HAIR, outline=False)
    _ell(ctx, *F(-0.10, 0.12), 0.22 * s, 0.10 * s, shade(skin, 0.85), a=0.6)
    # mắt: lòng trắng, mống, đồng tử, mí trên
    ex, ey = F(0.38, -0.12)
    _ell(ctx, ex, ey, 0.17 * s, E["eye"] * s, (0.97, 0.95, 0.90), outline=True, lw=1.0)
    _ell(ctx, ex + 0.03 * s, ey, 0.08 * s, min(E["eye"], 0.10) * s, IRIS)
    _circle(ctx, ex + 0.05 * s, ey - 0.02 * s, 0.025 * s, (1, 1, 1), outline=False)
    if E["lid"] > 0:
        _seg(ctx, F(0.20, -0.24), F(0.56, -0.22 + E["lid"] * 0.2), max(2.4, 0.10 * s), INK, outline=False)
    # mày: dày, góc theo cảm xúc
    _seg(ctx, F(0.20, E["bin"]), F(0.56, E["bout"]), max(2.8, 0.15 * s), HAIR, outline=False)
    # mũi
    _curve(ctx, [F(0.55, -0.10), F(0.74, 0.02), F(0.78, 0.10), F(0.58, 0.16)],
           shade(skin, 0.6), max(1.4, 0.06 * s))
    _ell(ctx, *F(0.52, 0.18), 0.08 * s, 0.045 * s, shade(skin, 0.6), a=0.7)
    # râu: ria mép và chòm cằm, viền sáng để tách khỏi nón
    light = mix(beard_col, GREY, 0.45)
    _poly(ctx, [F(-0.22, 0.40), F(-0.26, 0.74), F(-0.02, 0.98), F(0.28, 0.86),
                F(0.24, 0.66), F(0.02, 0.60), F(-0.04, 0.44)], beard_col, lw=1.0)
    _seg(ctx, F(0.08, 0.68), F(0.22, 0.84), max(1.2, 0.05 * s), light, outline=False)
    _mouth(ctx, cx, cy, s, expr, mouth, skin)
    if hat is not None:
        _ell(ctx, *F(0.0, -0.56), 1.05 * s, 0.16 * s, (0, 0, 0), a=0.16)
        _hat(ctx, cx, cy, s, hat)


# ------------------------------------------------------------ tư thế người cưỡi
def _rider_pose(anim, ph):
    s = math.sin(TAU * ph)
    p = dict(lean=0.0, bob=0.0, armF=(20.0, 45.0), armB=(30.0, 40.0), rot=0.0, flash=0.0)
    if anim == "idle":
        p["bob"] = 1.0 * s
        p["armB"] = (28 + 3 * s, 35)
        p["armF"] = (18, 50)
    elif anim in ("walk", "run"):
        f = 1.0 if anim == "walk" else 1.6
        p["bob"] = 2.0 * abs(s) * f
        p["lean"] = 3 if anim == "walk" else 9
        p["armF"] = (22 + 4 * s, 40)
        p["armB"] = (30 + 6 * s, 40)
    elif anim == "attack":
        k = math.sin(math.pi * min(1.0, ph / 0.6))
        p["lean"] = 4 + 14 * k
        p["armB"] = (150 - 130 * k, 20 + 40 * k)
        p["armF"] = (25 + 14 * k, 45)
        p["flash"] = 1.0 if 0.45 < ph < 0.62 else 0.0
    elif anim == "die":
        t = min(1.0, ph * 1.3)
        p["rot"] = -80 * t
        p["armF"] = (50 + 60 * t, 30)
        p["armB"] = (80, 20)
    elif anim == "dead":
        p["rot"] = -80
        p["armF"] = (120, 30)
        p["armB"] = (90, 10)
    return p


def _horse(ctx, kit, anim, ph, bob, gait, cols):
    coat, cloth, trim = BROWN, cols["banner"], cols["trim"]
    dark = shade(coat, 0.66)
    amp = 30 * gait if anim != "walk" else 18
    s = math.sin(TAU * ph)
    belly = -66 - bob

    def leg(x, off, col):
        a = amp * math.sin(TAU * ph + off)
        top = (x, belly + 8)
        k = _pt(top, a * 0.4, 26)
        f = _pt(k, a - (18 if a > 0 else 2), 26)
        _seg(ctx, top, k, 13, col)
        _seg(ctx, k, f, 10, col)
        _poly(ctx, [(f[0] - 7, f[1] - 1), (f[0] + 10, f[1] - 1), (f[0] + 9, f[1] + 8), (f[0] - 7, f[1] + 8)],
              HOOF, lw=1.2)

    leg(-44, 0.0, dark)
    leg(36, math.pi, dark)
    # đuôi dày
    ctx.move_to(-66, -104 - bob)
    ctx.curve_to(-100, -96 - bob, -104, -60 + 5 * s, -94, -44 + 5 * s)
    ctx.set_line_width(10); _c(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(6); _c(ctx, (0.12, 0.08, 0.05)); ctx.stroke()
    # thân liền khối từ ngực đến mông, bụng nằm trên chân
    body = [(-72, -94 - bob), (-44, -120 - bob), (22, -118 - bob), (62, -106 - bob),
            (64, -84 - bob), (34, belly + 2), (-40, belly + 2), (-70, -76 - bob)]
    _poly(ctx, body, coat, lw=2.4)
    _ell(ctx, -16, -106 - bob, 40, 7, LIGHT, a=0.26)
    _fill(ctx, [(12, -114 - bob), (60, -106 - bob), (64, -84 - bob), (26, -74 - bob)],
          (0.05, 0.03, 0.02), 0.32)
    # cổ dày cong và đầu ngựa
    _poly(ctx, [(34, -112 - bob), (58, -150 - bob), (80, -144 - bob), (66, -98 - bob)], coat, lw=2)
    _poly(ctx, [(60, -152 - bob), (104, -132 - bob), (102, -118 - bob), (70, -120 - bob), (58, -112 - bob)],
          coat, lw=2)
    _seg(ctx, (58, -150 - bob), (36, -110 - bob), 7, HAIR, outline=False)
    _poly(ctx, [(58, -156 - bob), (62, -172 - bob), (72, -150 - bob)], dark, lw=1.2)
    _circle(ctx, 84, -134 - bob, 2.6, (0.05, 0.03, 0.02), outline=False)
    leg(-54, math.pi, coat)
    leg(46, 0.0, coat)
    # yên, thảm
    _poly(ctx, [(-30, -116 - bob), (24, -116 - bob), (20, -100 - bob), (-26, -100 - bob)], cloth, lw=1.5)
    _seg(ctx, (-28, -102 - bob), (22, -102 - bob), 3, trim, outline=False)


def _rider(ctx, kit, cols, p, anim, ph, expr, mouth, hip, bob_h):
    cloth, armor, trim, skin = cols["cloth"], cols["armor"], cols["trim"], cols["skin"]
    pants = shade(cloth, 0.6)
    hx, hy = hip
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def arm(a):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        return e, h

    # cánh tay xa + bút
    eB, hB = arm(p["armB"])
    aB = p["armB"][0] + p["armB"][1]
    d = (math.sin(math.radians(aB)), math.cos(math.radians(aB)))
    dark_c = shade(cloth, 0.75)
    _seg(ctx, sh, eB, 8, dark_c)
    _seg(ctx, eB, hB, 7, dark_c)
    tip = (hB[0] + d[0] * 36, hB[1] + d[1] * 36)
    _seg(ctx, (hB[0] - d[0] * 4, hB[1] - d[1] * 4), tip, 3.5, (0.45, 0.30, 0.15))
    _circle(ctx, tip[0] + d[0] * 6, tip[1] + d[1] * 6, 4.5, INK, outline=False)
    if p["flash"] > 0:
        for i in range(4):
            _circle(ctx, tip[0] + d[0] * (8 + i * 6), tip[1] + d[1] * (8 + i * 6) + i * 1.5, 2.5 - i * 0.3,
                    INK, outline=False)
    _circle(ctx, hB[0], hB[1], 3.4, skin, lw=1)
    # đùi và cẳng chân
    kn = (hx + 22, hy + 4)
    ft = (hx + 26, hy + 30)
    _seg(ctx, (hx, hy), kn, 12, pants)
    _seg(ctx, kn, ft, 10, pants)
    _poly(ctx, [(ft[0] - 4, ft[1] + 1), (ft[0] + 10, ft[1] + 1), (ft[0] + 10, ft[1] + 6), (ft[0] - 4, ft[1] + 6)],
          (0.15, 0.10, 0.07), lw=1)
    # thân áo
    body = [(hx - 12 * n[0], hy - 12 * n[1]), (hx + 12 * n[0], hy + 12 * n[1]),
            (sh[0] + 11 * n[0], sh[1] + 11 * n[1]), (sh[0] - 11 * n[0], sh[1] - 11 * n[1])]
    _poly(ctx, body, cloth)
    _fill(ctx, [(hx + 3, hy - 2), (hx + 12, hy), (sh[0] + 8, sh[1] + 2), (sh[0] + 2, sh[1] - 10)],
          (0.05, 0.02, 0.05), 0.30)
    mid = ((hx + sh[0]) / 2, (hy + sh[1]) / 2)
    _poly(ctx, [(mid[0] - 11 * n[0] - 4 * n[1], mid[1] - 11 * n[1] + 4 * n[0]),
                (mid[0] + 11 * n[0] - 4 * n[1], mid[1] + 11 * n[1] + 4 * n[0]),
                (sh[0] + 10 * n[0] + 2 * n[1], sh[1] + 10 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])],
          armor, lw=1.4)
    _seg(ctx, (sh[0] - 7, sh[1] + 1), (hx + 9, hy + 9), 5, PURPLE, outline=False)
    _poly(ctx, [(hx - 13, hy - 2), (hx + 13, hy - 2), (hx + 15, hy + 12), (hx - 15, hy + 12)],
          shade(cloth, 0.9), lw=1.4)
    _seg(ctx, (hx - 13, hy - 1), (hx + 13, hy - 1), 3, trim, outline=False)
    _face(ctx, head[0], head[1], 10.0, expr, mouth, skin, HAIR, hat=cols["hat"])
    # cánh tay gần + thẻ văn bản
    eF, hF = arm(p["armF"])
    _seg(ctx, sh, eF, 8, cloth)
    _seg(ctx, eF, hF, 7, cloth)
    bx, by = hF[0], hF[1] - 4
    _poly(ctx, [(bx - 7, by - 9), (bx + 8, by - 10), (bx + 8, by + 8), (bx - 7, by + 9)], PAPER, lw=1.2)
    _seg(ctx, (bx - 7, by - 9), (bx - 7, by + 9), 2, BROWN, outline=False)
    _poly(ctx, [(bx - 3, by - 4), (bx + 4, by - 4), (bx + 4, by - 1), (bx - 3, by - 1)], PURPLE, outline=False)
    _circle(ctx, hF[0], hF[1] + 3, 3.4, skin, lw=1)


def _full(ctx, kit, cols, anim, ph, expr, mouth):
    p = _rider_pose(anim, ph)
    gait = {"idle": 0.0, "walk": 0.6, "run": 1.0, "attack": 0.8}.get(anim, 0.0)
    hb = 1.5 * abs(math.sin(TAU * ph)) * gait
    _ell(ctx, -5, 0, 125, 10, (0, 0, 0), a=0.10)
    _ell(ctx, -5, 0, 95, 6, (0, 0, 0), a=0.22)
    _horse(ctx, kit, anim, ph, hb, gait, cols)
    hip = (-4, -110 - p["bob"] - hb)
    ctx.save()
    if p["rot"]:
        ctx.translate(*hip)
        ctx.rotate(math.radians(p["rot"]))
        ctx.translate(-hip[0], -hip[1])
    _rider(ctx, kit, cols, p, anim, ph, expr, mouth, hip, hb)
    ctx.restore()


def _bust(ctx, kit, cols, ph, expr, mouth):
    cloth, armor, skin = cols["cloth"], cols["armor"], cols["skin"]
    bob = 1.0 * math.sin(TAU * ph)
    ctx.save()
    ctx.translate(0, bob)
    _ell(ctx, 0, 72, 72, 7, (0, 0, 0), a=0.22)
    # thân: vai tròn, rộng, hơi dốc xuống
    _poly(ctx, [(-30, -30), (30, -30), (54, -22), (66, -4), (68, 70), (-68, 70), (-66, -4), (-54, -22)],
          cloth, lw=2.2)
    _fill(ctx, [(16, -28), (54, -20), (66, -4), (68, 70), (22, 70)], (0.05, 0.02, 0.05), 0.32)
    _fill(ctx, [(-58, -6), (-42, -22), (-30, -14), (-46, 8)], LIGHT, 0.26)          # vai sáng
    # cánh tay hai bên (tay gần cầm thẻ)
    _seg(ctx, (-50, -14), (-56, 34), 16, cloth, outline=True)
    _seg(ctx, (50, -14), (56, 34), 16, shade(cloth, 0.8), outline=True)
    _circle(ctx, -56, 38, 6, skin, lw=1.2)
    _circle(ctx, 56, 38, 6, skin, lw=1.2)
    # áo giáp và dây đai tím
    _poly(ctx, [(-28, -28), (-2, -24), (8, 40), (-26, 40)], armor, lw=1.6)
    _seg(ctx, (-40, -18), (30, 60), 9, PURPLE, outline=False)
    # cổ
    _poly(ctx, [(-12, -36), (12, -36), (13, -22), (-13, -22)], skin, lw=1.2)
    _fill(ctx, [(-12, -36), (12, -36), (12, -30), (-12, -30)], (0.05, 0.02, 0.02), 0.35)
    # thẻ văn bản
    _circle(ctx, 24, 44, 8, skin, lw=1.4)
    _poly(ctx, [(10, 24), (40, 20), (42, 50), (12, 54)], PAPER, lw=1.5)
    _seg(ctx, (10, 24), (12, 54), 3, BROWN, outline=False)
    _poly(ctx, [(18, 30), (34, 28), (34, 34), (18, 36)], PURPLE, outline=False)
    _face(ctx, 0, -54, 26, expr, mouth, skin, HAIR, hat=cols["hat"])
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân cưỡi ngựa, gốc ở điểm chạm đất, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
    anim: idle | walk | run | attack | die | dead. mouth: X A E I O U F."""
    kit = kit or {}
    cols = _kit_colors(kit)
    ph = ph % 1.0
    if expr not in EXPR:
        expr = "neutral"
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, cols, ph, expr, mouth)
    else:
        if anim not in ("idle", "walk", "run", "attack", "die", "dead"):
            anim = "idle"
        _full(ctx, kit, cols, anim, ph, expr, mouth)
    ctx.restore()
