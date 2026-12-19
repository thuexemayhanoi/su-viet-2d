# -*- coding: utf-8 -*-
"""NV141 — Lê Ngân, Tướng Lam Sơn (1425). Cắt giấy 2D bằng cairo.
Giáp lục (lamellar xanh #186A3B, viền vàng), mũ đồng nón nhọn, giáo.
Nguồn sáng ở trên-trái: mặt tối đổ về phải, bóng dưới chân lệch phải."""
import math
from engine.rig import _seg, _poly, _circle, _pt, _weapon, pose, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV141", "ten": "Lê Ngân", "height": 1.0}

TAU = math.tau
CHAR_RGB = hex2rgb("#186A3B")
DARK_EYE = (0.07, 0.05, 0.04)
WHITE = (0.96, 0.94, 0.88)
BROW = (0.10, 0.06, 0.04)
BEARD = (0.10, 0.08, 0.06)
BRONZE = (0.70, 0.50, 0.22)
LIP = (0.66, 0.22, 0.18)
MOUTH_IN = (0.22, 0.04, 0.03)
TEETH = (0.97, 0.95, 0.88)
WRINKLE = (0.42, 0.26, 0.16)
MOUTH_SHAPES = ("X", "A", "E", "I", "O", "U", "F")

# (độ cao đầu lông mày trong, ngoài): âm = nhô cao (ngạc nhiên/giận quát)
EXPR_BROW = {
    "neutral": (0.0, 0.0), "angry": (-1.6, 1.4), "determined": (-1.0, 0.6),
    "sad": (1.6, -1.2), "shout": (-1.8, -0.6), "smile": (0.2, -0.6), "fear": (1.8, -1.6),
}
EYE_RY = {"shout": 1.5, "fear": 1.6, "sad": 0.6, "angry": 0.6, "determined": 0.7, "smile": 0.45, "neutral": 1.0}
# độ nghiêng mí: + = đầu trong xuống thấp (giận/quyết), - = đầu trong nâng (buồn/sợ)
LID_TILT = {"angry": 1.4, "determined": 0.8, "sad": -0.9, "shout": 0.0, "fear": -0.6, "smile": 0.0, "neutral": 0.0}
# khóe miệng: + cười, - buồn
MOUTH_CURVE = {"smile": 1.0, "sad": -1.2, "fear": -0.4, "shout": 0.0, "angry": -0.5, "determined": -0.2, "neutral": 0.0}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _k(kit, key, default):
    v = kit.get(key)
    return hex2rgb(v) if v else hex2rgb(default)


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _shade_fill(ctx, build, base, xs, lw=2.0, dark=0.70):
    """Tô base; phần x >= xs tối hơn (đổ khối, ánh sáng từ trái)."""
    build(ctx)
    _c(ctx, base)
    ctx.fill_preserve()
    ctx.save()
    ctx.clip()
    ctx.rectangle(xs, -2000, 4000, 4000)
    _c(ctx, shade(base, dark), 0.85)
    ctx.fill()
    ctx.restore()
    build(ctx)
    ctx.set_line_width(lw)
    _c(ctx, OUTLINE)
    ctx.stroke()


def _shaded(ctx, pts, base, term=0.55, lw=2.0):
    xs = [p[0] for p in pts]
    thr = min(xs) + (max(xs) - min(xs)) * term
    _shade_fill(ctx, lambda c: _path(c, pts), base, thr, lw)


def _ground(ctx, rx=55):
    """Bóng dưới chân lệch về phải theo nguồn sáng trên-trái."""
    ctx.save()
    ctx.translate(7, 1)
    ctx.scale(1, 0.14)
    ctx.arc(0, 0, rx, 0, TAU)
    ctx.restore()
    _c(ctx, (0, 0, 0), 0.30)
    ctx.fill()


def _ell(ctx, cx, cy, rx, ry, col):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, col)
    ctx.fill()


# ---------------------------------------------------------------- khẩu hình
def _mouth(ctx, hx, hy, k, shape, expr, sx):
    """Khẩu hình tiếng Việt: X ngậm, A a/ă/â, E e/ê, I i/y, O o/ô/ơ, U u/ư, F ph/v.
    k là hệ số đã được phóng to để đọc được ở cỡ bust."""
    P = lambda x, y: (hx + x * k, hy + y * k)
    my, mx = 6.6, sx
    if expr == "shout":
        shape = "A"
    c = MOUTH_CURVE.get(expr, 0.0)
    lw = max(1.6, 1.2 * k)
    if shape == "X":                      # ngậm: môi khép, khóe cong theo cảm xúc
        a, b = P(mx - 3.2, my - c * 0.8), P(mx + 3.2, my - c * 0.8)
        mid = P(mx, my + 0.6 - c * 0.3)
        ctx.move_to(*a)
        ctx.curve_to(a[0] + 1.5 * k, mid[1], b[0] - 1.5 * k, mid[1], *b)
        ctx.set_line_width(lw * 1.5)
        _c(ctx, MOUTH_IN)
        ctx.stroke()
    elif shape == "A":                    # a/ă/â: mở rộng theo chiều dọc, có răng
        rx, ry = (2.9, 3.6) if expr == "shout" else (2.5, 3.0)
        _ell(ctx, *P(mx, my + 0.2), rx * k, ry * k, LIP)
        _ell(ctx, *P(mx, my + 0.3), (rx - 0.8) * k, (ry - 0.9) * k, MOUTH_IN)
        _ell(ctx, *P(mx, my - 2.0), 1.8 * k, 0.8 * k, TEETH)
    elif shape == "E":                    # e/ê: hẹp, dẹt
        _ell(ctx, *P(mx, my), 2.8 * k, 1.4 * k, LIP)
        _ell(ctx, *P(mx, my + 0.1), 2.2 * k, 0.9 * k, MOUTH_IN)
        _ell(ctx, *P(mx, my - 0.6), 2.0 * k, 0.4 * k, TEETH)
    elif shape == "I":                    # i/y: kéo ngang, rất hẹp
        _ell(ctx, *P(mx, my), 3.4 * k, 0.7 * k, MOUTH_IN)
        _seg(ctx, P(mx - 3.4, my), P(mx + 3.4, my), 0.9 * k, LIP, outline=False)
    elif shape == "O":                    # o/ô/ơ: tròn đứng, lớn
        _ell(ctx, *P(mx, my), 2.0 * k, 2.2 * k, LIP)
        _ell(ctx, *P(mx, my + 0.2), 1.1 * k, 1.3 * k, MOUTH_IN)
    elif shape == "U":                    # u/ư: môi chu nhỏ, nhô ra
        _ell(ctx, *P(mx, my + 0.2), 1.5 * k, 1.3 * k, LIP)
        _ell(ctx, *P(mx, my + 0.2), 0.7 * k, 0.6 * k, MOUTH_IN)
    elif shape == "F":                    # ph/v: răng trên chạm môi dưới
        _poly(ctx, [P(mx - 2.4, my - 1.2), P(mx + 2.4, my - 1.2), P(mx + 2.4, my + 0.1), P(mx - 2.4, my + 0.1)],
              TEETH, lw=0.8)
        _seg(ctx, P(mx - 2.7, my + 1.0), P(mx + 2.7, my + 1.0), 1.4 * k, LIP, outline=False)


# ---------------------------------------------------------------- mũ
def _hat(ctx, hx, hy, k, kit):
    """Mũ đồng nón nhọn: vành, thân nón, dải vàng và đầu nón."""
    P = lambda x, y: (hx + x * k, hy + y * k)
    giap = _k(kit, "mau_giap", "#5D4037")
    metal = mix(giap, BRONZE, 0.7)
    trim = _k(kit, "mau_vien", "#FFD54F")
    cone = [P(-9.5, -7.5), P(9.5, -7.5), P(0, -25)]
    _shaded(ctx, cone, metal, term=0.5, lw=max(1.5, 1.5 * k))
    _seg(ctx, P(-9.5, -7.5), P(9.5, -7.5), 1.0 * k, trim, outline=False)
    _seg(ctx, P(-6.2, -13), P(6.2, -13), 0.8 * k, trim, outline=False)
    _circle(ctx, *P(0, -24.5), 1.4 * k, trim, lw=1)
    brim = [P(-14, -7.0), P(14, -7.0), P(12, -5.2), P(-12, -5.2)]
    _poly(ctx, brim, shade(metal, 0.85), lw=max(1.5, 1.5 * k))


# ---------------------------------------------------------------- khuôn mặt
def _face(ctx, hx, hy, k, skin, expr, sx, beard, mouth):
    P = lambda x, y: (hx + x * k, hy + y * k)
    ear_col = shade(skin, 0.85)
    for side in (-1, 1):
        _circle(ctx, *P(side * 9.4, 0.6), 1.9 * k, ear_col, lw=max(1, k))
    inner, outer = EXPR_BROW.get(expr, EXPR_BROW["neutral"])
    ry = EYE_RY.get(expr, 1.0)
    tilt = LID_TILT.get(expr, 0.0)
    eye_h = max(0.8, 1.5 * ry)
    for side in (-1, 1):
        ex = sx + side * 3.2
        ep = P(ex, 0.0)
        # lòng trắng + đồng tử lệch về phía nguồn sáng trên-trái
        _ell(ctx, ep[0], ep[1], 1.9 * k, eye_h * k, WHITE)
        _ell(ctx, ep[0] + 0.2 * k, ep[1] + 0.2 * k, 1.0 * k, min(eye_h, 1.1 * ry) * k, DARK_EYE)
        _circle(ctx, ep[0] - 0.4 * k, ep[1] - 0.5 * k, 0.3 * k, (1, 1, 1), outline=False)
        # mí trên: đường đậm, nghiêng theo cảm xúc (không che con ngươi)
        top = -eye_h - 0.4
        a = P(ex - side * 2.0, top + tilt * 0.5)
        b = P(ex + side * 2.0, top - tilt * 0.3)
        _seg(ctx, a, b, 1.2 * k, OUTLINE, outline=False)
        # lông mày: nằm hẳn phía trên mí, cách mí một khoảng
        in_x, out_x = sx + side * 1.4, sx + side * 6.0
        _seg(ctx, P(in_x, -6.2 + inner), P(out_x, -6.2 + outer), 1.7 * k, BROW, outline=False)
    if expr in ("angry", "shout", "determined"):   # nếp nhăn trán
        for side in (-1, 1):
            _seg(ctx, P(sx + side * 1.2, -9.0), P(sx + side * 3.4, -7.6), 0.7 * k, WRINKLE, outline=False)
    if expr in ("sad", "fear"):                    # nếp nhăn giữa trán
        _seg(ctx, P(sx, -8.4), P(sx, -7.0), 0.6 * k, WRINKLE, outline=False)
    # sống mũi + cánh mũi
    _seg(ctx, P(sx + 0.4, -1.0), P(sx + 1.2, 2.8), 1.0 * k, shade(skin, 0.7), outline=False)
    _seg(ctx, P(sx - 0.8, 3.4), P(sx + 1.4, 3.4), 0.7 * k, shade(skin, 0.6), outline=False)
    _mouth(ctx, hx, hy, k, mouth, expr, sx)
    if beard:
        _poly(ctx, [P(sx - 4.2, 4.6), P(sx + 4.2, 4.6), P(sx + 2.7, 10.4), P(sx, 12.0), P(sx - 2.7, 10.4)],
              BEARD, outline=False)
        _seg(ctx, P(sx - 2.4, 5.2), P(sx + 2.4, 5.2), 1.0 * k, BEARD, outline=False)


def _head(ctx, hx, hy, R, kit, expr, mouth, beard, sx):
    k = R / 10.0
    skin = _k(kit, "mau_da", "#B07A4F")
    build = lambda c: (c.new_path(), c.arc(hx, hy, R, 0, TAU))
    _shade_fill(ctx, build, skin, hx + R * 0.15, lw=max(1.5, 2.0 * k))
    _ell(ctx, hx + 1.5 * k, hy + R * 0.72, R * 0.45, R * 0.12, shade(skin, 0.6))
    _face(ctx, hx, hy, k, skin, expr, sx, beard, mouth)
    _hat(ctx, hx, hy, k, kit)


# ---------------------------------------------------------------- vai giáp
def _pauldron(ctx, x, y):
    """Vai giáp bán nguyệt, mép phẳng nằm ngang, tối phía phải."""
    pts = [(x - 9, y + 2)]
    for i in range(0, 11):
        a = math.pi + math.pi * i / 10.0
        pts.append((x + 9 * math.cos(a), y + 2 + 7 * math.sin(a)))
    pts.append((x + 9, y + 2))
    _shaded(ctx, pts, CHAR_RGB, term=0.5, lw=1.5)
    for j in (1, 2):
        _seg(ctx, (x - 7 + j * 0.5, y + 2 - 1.5 * j), (x + 7 - j, y + 2 - 1.5 * j), 0.9, shade(CHAR_RGB, 0.5), outline=False)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    p = pose(anim, ph, "thrust")
    cloth = _k(kit, "mau_ao", "#1B5E20")
    trim = _k(kit, "mau_vien", "#FFD54F")
    skin = _k(kit, "mau_da", "#B07A4F")
    pants = shade(cloth, 0.6)
    _ground(ctx)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    hd = _pt(sh, 180 + lean, 12)

    def leg(lg, col):
        kn = _pt(hip, lg[0], 25)
        ft = _pt(kn, lg[0] - lg[1], 24)
        _seg(ctx, hip, kn, 10, col)
        _seg(ctx, kn, ft, 9, col)
        _poly(ctx, [(ft[0] - 3, ft[1] - 3), (ft[0] + 9, ft[1] - 2), (ft[0] + 9, ft[1] + 3), (ft[0] - 3, ft[1] + 3)],
              (0.15, 0.10, 0.07), lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 8, col)
        _seg(ctx, e, h, 7, col)
        _circle(ctx, h[0], h[1], 3.4, skin, lw=1)
        return h, a[0] + a[1]

    cape = [(sh[0] - 3, sh[1] - 2), (sh[0] + 4, sh[1]), (hip[0] - 14, hip[1] + 40), (hip[0] - 36, hip[1] + 32)]
    _shaded(ctx, cape, shade(CHAR_RGB, 0.85), term=0.8)
    hB, aB = arm(p["armB"], shade(cloth, 0.8))
    _weapon(ctx, "spear", hB, aB, kit, p["flash"], ph)
    leg(p["legB"], shade(pants, 0.85))
    torso = [(hip[0] - 12, hip[1]), (hip[0] + 12, hip[1]), (sh[0] + 11, sh[1]), (sh[0] - 11, sh[1])]
    _shaded(ctx, torso, cloth)
    plate = [(hip[0] - 11, hip[1] - 1), (hip[0] + 11, hip[1] - 1), (sh[0] + 10, sh[1] + 1), (sh[0] - 10, sh[1] + 1)]
    _shaded(ctx, plate, CHAR_RGB, term=0.6, lw=1.5)
    for i in range(1, 4):
        y = hip[1] + (sh[1] - hip[1]) * i / 4.0
        _seg(ctx, (hip[0] - 11, y), (hip[0] + 11, y), 1.2, shade(CHAR_RGB, 0.55), outline=False)
    _seg(ctx, (plate[2][0], sh[1] + 1), (plate[3][0], sh[1] + 1), 1.8, trim, outline=False)
    skirt = [(hip[0] - 13, hip[1] - 2), (hip[0] + 13, hip[1] - 2), (hip[0] + 16, hip[1] + 16), (hip[0] - 16, hip[1] + 16)]
    _shaded(ctx, skirt, shade(cloth, 0.9), term=0.6, lw=1.5)
    _seg(ctx, (hip[0] - 13, hip[1] - 1), (hip[0] + 13, hip[1] - 1), 3, trim, outline=False)
    leg(p["legF"], pants)
    _head(ctx, hd[0], hd[1], 11.5, kit, expr, mouth, True, 0.8)
    _pauldron(ctx, sh[0] - 4, sh[1] - 4)
    arm(p["armF"], cloth)
    ctx.restore()


# ---------------------------------------------------------------- nửa người
def _bust(ctx, kit, anim, ph, expr, mouth):
    """Cận cảnh: nhịp thở theo ph; tay giơ nắm đấm nối từ vai khi giận/quát."""
    s = math.sin(TAU * ph)
    bob = 1.0 * s if anim != "dead" else 0.0
    cloth = _k(kit, "mau_ao", "#1B5E20")
    trim = _k(kit, "mau_vien", "#FFD54F")
    skin = _k(kit, "mau_da", "#B07A4F")
    hx, hy, R = 0.0, -46.0 + bob, 22.0
    # cổ
    _poly(ctx, [(-9, -26 + bob), (9, -26 + bob), (11, -10), (-11, -10)], shade(skin, 0.85), lw=1.5)
    # tay giơ (phía sau thân): vai -> khuỷu -> nắm đấm bên má
    if expr in ("angry", "shout", "determined"):
        pump = 5 * s if anim in ("run", "attack") or expr == "shout" else 0.0
        sh_ = (40, -8)
        el = (72, 12 + pump)
        hd = (58, -30 + pump)
        _seg(ctx, sh_, el, 18, cloth)
        _seg(ctx, el, hd, 15, cloth)
        _seg(ctx, (el[0] + 2, el[1]), (hd[0] + 2, hd[1] + 4), 1.2, shade(cloth, 0.6), outline=False)
        _circle(ctx, hd[0], hd[1], 7.5, skin, lw=1.5)
    # thân áo: vai rộng bo tròn, thu eo nhẹ
    body = [(-44, -18), (44, -18), (52, 40), (56, 100), (-56, 100), (-52, 40)]
    _shaded(ctx, body, cloth, term=0.6)
    plate = [(-36, -12), (36, -12), (40, 40), (44, 100), (-44, 100), (-40, 40)]
    _shaded(ctx, plate, CHAR_RGB, term=0.6, lw=2.0)
    for y in (12, 40, 68, 92):
        _seg(ctx, (-42, y), (42, y), 2.0, shade(CHAR_RGB, 0.55), outline=False)
    _seg(ctx, (-38, -12), (38, -12), 4.0, trim, outline=False)
    _pauldron(ctx, -40, -18)
    _pauldron(ctx, 40, -18)
    # bóng đầu đổ xuống thân (nguồn sáng trên-trái)
    _ell(ctx, hx + 4, -22 + bob, R * 0.9, 5, (0, 0, 0))
    _head(ctx, hx, hy, R, kit, expr, mouth, True, 0.0)


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc chạm đất, 100 đơn vị = 1,8 m.
       view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao ~60 đơn vị.
       anim: idle | walk | run | attack | die | dead; expr: neutral | angry | determined | sad | shout | smile | fear;
       mouth: X | A | E | I | O | U | F."""
    kit = kit or {}
    if expr not in EXPR_BROW:
        expr = "neutral"
    if mouth not in MOUTH_SHAPES:
        mouth = "X"
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, anim, ph, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
