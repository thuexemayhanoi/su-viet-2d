# -*- coding: utf-8 -*-
"""NV085 - Vương An Thạch (Tống, 1075): tể tướng cải cách, quan văn gầy, mũ cánh chuồn, cầm sách.
Vẽ bằng cairo theo kiểu cắt giấy 2D; quay mặt sang phải; đơn vị 100 = 1,8 m."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV085", "ten": "Vương An Thạch", "height": 1.0}

TAU = math.tau
CHAR = hex2rgb("#5D6D7E")          # màu nhận diện: đai lưng, bìa sách
INK = (0.10, 0.07, 0.06)
BEARD = (0.42, 0.40, 0.38)         # râu thưa, điểm bạc
PAGE = (0.93, 0.89, 0.78)
SCLERA = (0.97, 0.94, 0.88)
SHOE = (0.12, 0.09, 0.07)
GOLD_HI = (1.0, 0.86, 0.35)

# biểu cảm: độ mở mắt, độ cong khóe miệng (+ là buồn)
EYE_H = {"neutral": 0.09, "angry": 0.06, "determined": 0.07, "sad": 0.08,
         "shout": 0.12, "smile": 0.04, "fear": 0.14}
MOUTH_CURVE = {"neutral": 0.0, "angry": -0.04, "determined": 0.0, "sad": 0.10,
               "shout": 0.0, "smile": -0.10, "fear": 0.0}
# lông mày: (trong_y, ngoài_y, vồng)
BROW = {"neutral": (-0.30, -0.33, 0.0), "angry": (-0.12, -0.40, 0.0),
        "determined": (-0.26, -0.31, 0.0), "sad": (-0.40, -0.26, 0.0),
        "shout": (-0.36, -0.42, 0.04), "smile": (-0.32, -0.36, 0.06),
        "fear": (-0.44, -0.46, 0.08)}

# khẩu hình: (dx, rộng, cao) theo đơn vị R; "F" và "X" xử lý riêng
VISEME = {"A": (0.0, 0.13, 0.17), "E": (0.0, 0.17, 0.07), "I": (0.0, 0.20, 0.035),
          "O": (-0.01, 0.09, 0.11), "U": (0.04, 0.07, 0.07)}


def _cols(kit):
    def g(k, d):
        return hex2rgb(kit.get(k) or d)
    return {"cloth": g("mau_ao", "#4E342E"), "trim": g("mau_vien", "#FFC107"),
            "skin": g("mau_da", "#D9B38C")}


def _setc(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _lift(rgb, t):
    t = max(0.0, min(1.0, t))
    return mix(rgb, (1.0, 1.0, 1.0), t)


def _shadow(ctx, x, y, rx, ry, a=0.28):
    ctx.save()
    ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _setc(ctx, (0, 0, 0), a); ctx.fill()


# ---------------------------------------------------------------- khuôn mặt
def _eye(ctx, P, R, x, y, w, h, expr):
    lw = max(1.2, 0.04 * R)
    _poly(ctx, [P(x - w, y), P(x - w * 0.3, y - h), P(x + w * 0.6, y - h * 0.9),
                P(x + w, y), P(x, y + h * 0.45)], SCLERA, lw=lw)
    _circle(ctx, *P(x + w * 0.15, y - h * 0.15), max(1.6, 0.07 * R), INK, outline=False)
    if expr in ("angry", "determined"):          # mí sụp, chéo vào trong
        _seg(ctx, P(x - w * 1.2, y - h * 1.0), P(x + w * 1.0, y - h * 0.1), max(1.8, 0.10 * R), INK, outline=False)
    elif expr == "smile":                        # mắt híp cười
        _seg(ctx, P(x - w, y - h * 0.4), P(x + w, y - h * 0.4), max(1.8, 0.09 * R), INK, outline=False)


def _mouth(ctx, P, R, vis, expr):
    lw = max(1.4, 0.14 * R)
    mx, my = 0.30, 0.38
    curve = MOUTH_CURVE.get(expr, 0.0)
    gain = 1.3 if expr == "shout" else 1.0
    if vis == "F":                       # răng trên chạm môi dưới
        _poly(ctx, [P(mx - 0.14, my - 0.08), P(mx + 0.12, my - 0.08), P(mx + 0.12, my + 0.02), P(mx - 0.14, my + 0.02)],
              PAGE, lw=0.9)
        _seg(ctx, P(mx - 0.15, my + 0.03), P(mx + 0.13, my + 0.03), lw * 0.9, INK, outline=False)
        return
    if vis in VISEME:
        dx, rw, rh = VISEME[vis]
        rw *= gain; rh *= gain
        if expr == "fear":
            rw *= 0.8; rh *= 1.2
        cx, cy = P(mx + dx, my)
        ry = max(rh * R, 1.6)
        rx = max(rw * R, 1.6)
        ctx.save(); ctx.translate(cx, cy); ctx.scale(rx, ry)
        ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _setc(ctx, (0.25, 0.07, 0.07)); ctx.fill_preserve()
        ctx.set_line_width(lw * 0.6); _setc(ctx, INK); ctx.stroke()
        if ry > 0.5 * R * 0.1:           # răng trên thấp để đọc khẩu hình
            _seg(ctx, (cx - rx * 0.7, cy - ry * 0.55), (cx + rx * 0.7, cy - ry * 0.55),
                 max(1.0, 0.06 * R), PAGE, outline=False)
        return
    # X: ngậm môi, đường cong theo biểu cảm
    a = P(mx - 0.15, my - curve * 0.5)
    b = P(mx + 0.13, my - curve * 0.5)
    c = P(mx - 0.01, my + curve * 1.4)
    ctx.move_to(*a); ctx.curve_to(c[0], c[1], c[0], c[1], *b)
    ctx.set_line_width(lw); _setc(ctx, INK); ctx.set_line_cap(1); ctx.stroke()


def _head(ctx, c, hx, hy, R, expr, mouth):
    skin = c["skin"]
    P = lambda x, y: (hx + x * R, hy + y * R)
    _circle(ctx, hx, hy, R, skin, outline=False)
    ctx.save(); ctx.arc(hx, hy, R, 0, TAU); ctx.clip()
    _circle(ctx, hx + 0.95 * R, hy + 0.85 * R, 0.9 * R, shade(skin, 0.72), outline=False)
    _circle(ctx, hx - 0.35 * R, hy - 0.5 * R, 0.45 * R, _lift(skin, 0.28), outline=False)
    ctx.restore()
    ctx.arc(hx, hy, R, 0, TAU); ctx.set_line_width(1.6); _setc(ctx, OUTLINE); ctx.stroke()
    _circle(ctx, *P(-0.78, 0.06), 0.2 * R, shade(skin, 0.88), lw=1.0)   # tai
    # mắt và lông mày: to hơn để đọc ở cỡ nhỏ
    h = EYE_H.get(expr, 0.09)
    for x, y, w in ((0.18, -0.10, 0.11), (0.48, -0.12, 0.095)):
        _eye(ctx, P, R, x, y, w, h * (1.0 if w > 0.1 else 0.9), expr)
    iy, oy, arch = BROW.get(expr, BROW["neutral"])
    bcol = (0.12, 0.09, 0.08)
    lw = max(1.6, 0.16 * R)
    mid = (iy + oy) / 2 - arch
    _seg(ctx, P(0.02, iy), P(0.32, mid), lw * 1.5, bcol, outline=False)
    _seg(ctx, P(0.32, mid), P(0.64, oy), lw * 1.5, bcol, outline=False)
    # sống mũi, cánh mũi
    _seg(ctx, P(0.36, -0.02), P(0.45, 0.12), max(1.2, 0.1 * R), shade(skin, 0.7), outline=False)
    _seg(ctx, P(0.45, 0.12), P(0.33, 0.15), max(1.2, 0.09 * R), shade(skin, 0.66), outline=False)
    # má hóp, nếp mũi-miệng
    _seg(ctx, P(0.12, 0.20), P(0.24, 0.48), max(1.0, 0.07 * R), shade(skin, 0.74), outline=False)
    _seg(ctx, P(0.48, 0.20), P(0.44, 0.40), max(1.0, 0.05 * R), shade(skin, 0.8), outline=False)
    # râu: ria mép, chòm cằm thưa
    _seg(ctx, P(0.20, 0.31), P(0.40, 0.31), max(1.2, 0.1 * R), BEARD, outline=False)
    _poly(ctx, [P(0.20, 0.44), P(0.38, 0.44), P(0.42, 0.60), P(0.30, 0.78), P(0.18, 0.60)], BEARD, lw=0.8)
    for dx in (0.26, 0.33):
        _seg(ctx, P(dx, 0.5), P(dx + 0.02, 0.72), max(0.8, 0.04 * R), INK, outline=False)
    _mouth(ctx, P, R, mouth, expr)
    _cap(ctx, c, P, R)


def _cap(ctx, c, P, R):
    """Mũ cánh chuồn: chóp đen, hai cánh rộng cứng dang ra sau, viền vàng."""
    cap_col = (0.09, 0.08, 0.08)
    far = (0.22, 0.21, 0.21)
    gold = c["trim"]
    lw = max(1.2, 0.1 * R)
    # cánh xa: rộng, vươn lên sau
    _poly(ctx, [P(-0.30, -1.00), P(-1.70, -1.95), P(-2.30, -1.70), P(-2.05, -1.10), P(-0.50, -0.80)], far, lw=1.2)
    # cánh gần: bản rộng, mép trên vàng
    _poly(ctx, [P(-0.50, -0.95), P(-2.00, -1.75), P(-2.55, -1.30), P(-2.20, -0.85), P(-0.70, -0.55)], cap_col, lw=1.6)
    _seg(ctx, P(-0.55, -0.98), P(-2.10, -1.70), lw * 1.2, gold, outline=False)
    _seg(ctx, P(-0.72, -0.62), P(-2.30, -1.00), max(1.0, 0.06 * R), (0.34, 0.32, 0.32), outline=False)
    # chóp mũ
    _poly(ctx, [P(-0.98, -0.38), P(-1.0, -0.72), P(-0.6, -1.22), P(0.1, -1.36),
                P(0.7, -1.10), P(0.98, -0.55), P(0.0, -0.52)], cap_col, lw=1.5)
    _seg(ctx, P(-0.9, -0.5), P(0.9, -0.5), lw, gold, outline=False)
    _seg(ctx, P(-0.2, -1.2), P(0.5, -1.0), max(0.9, 0.05 * R), (0.30, 0.28, 0.28), outline=False)
    _seg(ctx, P(-0.9, -0.42), P(-1.25, 0.45), max(1.2, 0.16 * R), cap_col, outline=False)


# ---------------------------------------------------------------- đồ vật
def _book(ctx, p):
    x, y = p
    _poly(ctx, [(x - 9, y - 12), (x + 9, y - 12), (x + 9, y + 12), (x - 9, y + 12)], CHAR, lw=1.5)
    _poly(ctx, [(x + 4, y - 10), (x + 8, y - 10), (x + 8, y + 10), (x + 4, y + 10)], PAGE, lw=0.8)
    _seg(ctx, (x - 6, y - 2), (x + 3, y - 2), 1.2, GOLD_HI, outline=False)


def _hand(ctx, p, skin, r=3.2):
    _circle(ctx, p[0], p[1], r, skin, lw=1.0)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, c, anim, ph, expr, mouth):
    p = pose("attack", ph, "thrust") if anim == "attack" else pose(anim, ph)
    if anim == "attack":                  # tranh luận: tay chỉ về trước, kẹp góc để không tràn
        k = 0.5 + 0.5 * math.sin(TAU * ph)
        p["armF"] = (34 + 6 * k, 22); p["armB"] = (30, 40 - 6 * k); p["lean"] = 4
    cloth, skin = c["cloth"], c["skin"]
    dark = shade(cloth, 0.7)
    _shadow(ctx, 0, 0, 36, 6, 0.28)
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    bob = p["bob"]
    hip = (0, -50 - bob)
    lean = max(-10, min(10, p["lean"]))
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    for lg, col in ((p["legB"], dark), (p["legF"], SHOE)):
        foot = _pt((hip[0] + 4, -20), lg[0], 26)
        _seg(ctx, (hip[0] + 4, -20), foot, 8, col)
        _poly(ctx, [(foot[0] - 5, foot[1] - 1), (foot[0] + 11, foot[1] - 1),
                    (foot[0] + 13, foot[1] + 5), (foot[0] - 5, foot[1] + 6)], col, lw=1.0)

    def arm(a, col):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 9, col); _seg(ctx, e, h, 8, col)
        return h
    hB = arm(p["armB"], dark)

    # thân áo thụng: vai tròn, vạt rộng đến mắt cá
    robe = [(sh[0] - 11 * n[0], sh[1] - 11 * n[1]), (sh[0] + 11 * n[0], sh[1] + 11 * n[1]),
            (hip[0] + 22, -3), (hip[0] - 22, -3)]
    _poly(ctx, robe, cloth, lw=2.0)
    _poly(ctx, [(sh[0] + 4 * n[0], sh[1] + 4 * n[1]), (sh[0] + 11 * n[0], sh[1] + 11 * n[1]),
                (hip[0] + 22, -3), (hip[0] + 7, -3), (hip[0] + 3, hip[1])], shade(cloth, 0.72))
    for dx in (-8, 2):
        _seg(ctx, (hip[0] + dx, hip[1] + 6), (hip[0] + dx * 1.6, -4), 1.2, shade(cloth, 0.6), outline=False)
    trim = c["trim"]
    _seg(ctx, (sh[0] - 9 * n[0], sh[1] - 9 * n[1]), (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), 2.5, trim, outline=False)
    _seg(ctx, mix(sh, hip, 0.1), (hip[0] + 6, -4), 2.0, trim, outline=False)
    _seg(ctx, (hip[0] - 21, -4), (hip[0] + 21, -4), 2.6, trim, outline=False)
    _seg(ctx, (hip[0] - 12, hip[1] - 4), (hip[0] + 12, hip[1] - 4), 3.2, CHAR, outline=False)
    if anim == "attack":
        _book(ctx, hB)
    _hand(ctx, hB, skin)

    _shadow(ctx, sh[0] + 2, sh[1] + 2, 10, 5, 0.30)
    _seg(ctx, sh, head, 6, shade(skin, 0.80), outline=False)
    _head(ctx, c, head[0], head[1], 10.5, expr, mouth)

    hF = arm(p["armF"], cloth)
    if anim == "attack":
        d = (hF[0] - sh[0], hF[1] - sh[1]); L = math.hypot(*d) or 1.0
        tip = (hF[0] + d[0] / L * 9, hF[1] + d[1] / L * 9)
        _seg(ctx, hF, tip, 2.2, skin, outline=False)
    else:
        _book(ctx, hF)
    _hand(ctx, hF, skin)


# ---------------------------------------------------------------- cận cảnh nửa người
def _bust(ctx, c, ph, expr, mouth):
    cloth, skin, trim = c["cloth"], c["skin"], c["trim"]
    b = 0.6 * math.sin(TAU * ph)
    dark = shade(cloth, 0.72)
    _shadow(ctx, 0, 62, 50, 5, 0.3)
    # thân: vai tròn, vạt rộng hơi loe
    _poly(ctx, [(-46, 60), (-46, 6 + b), (-40, -10 + b), (-26, -18 + b), (-12, -22 + b), (12, -22 + b),
                (26, -18 + b), (40, -10 + b), (46, 6 + b), (46, 60)], cloth, lw=2.0)
    # mặt tối phía phải (ánh sáng từ trái)
    _poly(ctx, [(18, -20 + b), (40, -10 + b), (46, 6 + b), (46, 60), (24, 60), (26, 10)], dark, outline=False)
    # khối tay áo thụng hai bên (nếp gập)
    _poly(ctx, [(-44, 0 + b), (-30, -6 + b), (-16, 30), (-30, 50), (-48, 40)], shade(cloth, 0.88), lw=1.5)
    _poly(ctx, [(44, 0 + b), (30, -6 + b), (16, 30), (30, 50), (48, 40)], dark, lw=1.5)
    # bóng đầu đổ xuống áo
    _shadow(ctx, 0, -20 + b, 20, 5, 0.32)
    _poly(ctx, [(-12, -22 + b), (12, -22 + b), (0, 8)], _lift(cloth, 0.1), lw=1.2)
    _seg(ctx, (-12, -22 + b), (0, 8), 2.4, trim, outline=False)
    _seg(ctx, (12, -22 + b), (0, 8), 2.4, trim, outline=False)
    _seg(ctx, (-46, 50), (46, 50), 4, CHAR, outline=False)
    # tay ôm sách trước ngực
    _seg(ctx, (-30, -8 + b), (-14, 26), 13, cloth)
    _seg(ctx, (30, -8 + b), (14, 22), 13, cloth)
    _book(ctx, (0, 20))
    _hand(ctx, (-14, 26), skin, 5.0)
    _hand(ctx, (14, 22), skin, 5.0)
    _seg(ctx, (0, -22 + b), (0, -34 + b), 9, shade(skin, 0.85), outline=False)
    _head(ctx, c, 0, -44 + b, 20, expr, mouth)


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    c = _cols(kit)
    ctx.save()
    if view == "bust":
        _bust(ctx, c, ph, expr, mouth)
    else:
        _full(ctx, c, anim, ph, expr, mouth)
    ctx.restore()
