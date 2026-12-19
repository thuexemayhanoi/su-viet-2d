# -*- coding: utf-8 -*-
"""NV055 - Dương hậu (937-938), vợ Ngô Quyền, con Dương Đình Nghệ.
Cutout 2D bằng cairo. Gốc full: điểm chạm đất, mặt quay sang phải, 100 đv = 1,8 m.
Gốc bust: giữa ngực, đầu cao khoảng 56-60 đv.
Nguồn sáng: trái-trên. Bóng đổ lệch về phải."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV055", "ten": "Dương hậu", "height": 1.0}

TAU = math.tau
ROBE = mix(hex2rgb("#5499C7"), (1.0, 1.0, 1.0), 0.22)
ROBE_DK = shade(ROBE, 0.70)
ROBE_HI = mix(ROBE, (1.0, 1.0, 1.0), 0.42)
HAIR = (0.08, 0.06, 0.05)
HAIR_HI = (0.26, 0.20, 0.17)
LIP = (0.55, 0.20, 0.18)
MOUTH_IN = (0.30, 0.07, 0.07)
TEETH = (0.97, 0.95, 0.90)
SCLERA = (0.97, 0.96, 0.92)
IRIS = (0.10, 0.07, 0.05)
SHOE = (0.16, 0.10, 0.07)

# biểu cảm: (lông mày trong, lông mày ngoài, độ mở mắt, nâng lông mày, độ rủ khóe miệng)
EXPR = {
    "neutral":    (0.0, 0.0, 1.00, 0.0, 0.0),
    "angry":      (4.2, -3.2, 0.50, 0.0, 0.8),
    "determined": (2.0, -1.4, 0.78, 0.0, 0.3),
    "sad":        (-4.0, 1.0, 0.90, 0.0, 1.8),
    "shout":      (-2.2, -2.2, 1.45, 1.2, 0.0),
    "smile":      (-0.6, -0.6, 0.30, -0.5, -2.2),
    "fear":       (-3.6, -3.2, 1.55, 2.0, 0.4),
}

# khẩu hình: (độ rộng, độ mở)
VIS = {"X": (3.9, 0.0), "A": (3.6, 5.6), "E": (4.9, 2.8), "I": (5.4, 1.2),
       "O": (2.6, 3.6), "U": (1.9, 2.1), "F": (4.0, 1.0)}


def _col(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ellipse(ctx, x, y, rx, ry, rgb, outline=False, lw=0.7):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.05), max(ry, 0.05))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _col(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _col(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


# ---------------------------------------------------------------- khuôn mặt
def _brow(ctx, x, y, bin_, bout, raise_, col):
    _seg(ctx, (x - 3.2, y - 4.0 + bin_ - raise_), (x + 3.2, y - 4.0 + bout - raise_), 2.0, col, outline=False)


def _mouth(ctx, mouth, expr):
    w, oh = VIS.get(mouth, VIS["X"])
    c = EXPR[expr][4]
    cx, cy = 4.8, 5.2
    if expr == "shout" and oh < 3.0:
        oh = 3.0
    if expr == "fear" and mouth == "X":
        oh = 1.4
    L = (cx - w / 2, cy + c * 0.5)
    R = (cx + w / 2, cy + c * 0.5)
    top_y = cy - oh / 2 + c * 0.3
    bot_y = cy + oh / 2 + c * 0.3
    if oh < 0.3:
        ctx.move_to(*L)
        ctx.curve_to(cx - w / 4, cy + c * 0.3 + 0.4, cx + w / 4, cy + c * 0.3 + 0.4, *R)
        ctx.set_line_width(1.5)
        _col(ctx, LIP)
        ctx.stroke()
        return
    ctx.move_to(*L)
    ctx.curve_to(cx - w / 4, top_y, cx + w / 4, top_y, *R)
    ctx.curve_to(cx + w / 4, bot_y, cx - w / 4, bot_y, *L)
    ctx.close_path()
    if mouth == "F":
        _poly(ctx, [(L[0] + 0.3, cy - 0.4), (R[0] - 0.3, cy - 0.4), (R[0] - 0.3, cy + 0.6), (L[0] + 0.3, cy + 0.6)],
              TEETH, outline=False)
        _poly(ctx, [L, (cx, cy + 0.2), R, (cx + w / 4, bot_y), (cx - w / 4, bot_y)], LIP, outline=False)
        return
    _col(ctx, MOUTH_IN)
    ctx.fill_preserve()
    ctx.set_line_width(1.0)
    _col(ctx, LIP)
    ctx.stroke()
    if oh > 2.0 and mouth in ("A", "E", "I"):
        th = min(oh * 0.3, 1.1)
        _poly(ctx, [(L[0] + 0.6, top_y + 0.8), (R[0] - 0.6, top_y + 0.8),
                    (R[0] - 0.6, top_y + 0.8 + th), (L[0] + 0.6, top_y + 0.8 + th)], TEETH, outline=False)


def _face(ctx, skin, trim, expr, mouth):
    """Đầu quanh gốc (0,0), bán kính cục bộ 10, mặt quay sang phải."""
    bin_, bout, eh, raise_, _c_ = EXPR[expr]
    skin_dk = shade(skin, 0.80)
    # tóc sau đầu, búi và trâm vàng
    _circle(ctx, -1.2, -1.0, 10.8, HAIR, outline=False)
    _circle(ctx, -9.0, -7.5, 4.8, HAIR, lw=0.8)
    _seg(ctx, (-13.0, -10.0), (-20.0, -19.5), 1.3, trim, outline=False)
    _circle(ctx, -20.5, -20.0, 1.5, trim, lw=0.6)
    # da mặt, tai, bóng tối phải và sáng trái
    _circle(ctx, 0, 0, 10, skin, lw=1.0)
    _ellipse(ctx, -2.8, 1.2, 1.8, 2.6, skin_dk, outline=True, lw=0.6)
    _poly(ctx, [(2.0, 5.5), (6.0, 6.8), (4.5, 9.6), (-1.5, 8.2)], skin_dk, outline=False)
    _poly(ctx, [(4.0, -6.0), (9.8, -2.0), (9.6, 4.0), (6.0, 2.0)], skin_dk, outline=False)
    _circle(ctx, -3.8, -4.2, 3.2, mix(skin, (1, 1, 1), 0.35), outline=False)
    if expr == "smile":
        _ellipse(ctx, 2.6, 2.8, 2.0, 1.3, (0.90, 0.50, 0.44), False)
    if expr in ("shout", "fear"):
        _ellipse(ctx, 0.2, 2.0, 1.4, 1.0, (0.85, 0.40, 0.36), False)
    # mắt: lòng trắng lớn, mống, mí đậm, điểm sáng
    for ex, ew in ((4.2, 2.0), (0.4, 1.7)):
        ey = -1.6
        _ellipse(ctx, ex, ey, ew, 1.35 * eh, SCLERA, outline=True, lw=0.6)
        _ellipse(ctx, ex + 0.3, ey + 0.2 * eh, 0.9 * ew / 1.8 + 0.3, 1.0 * eh, IRIS)
        _circle(ctx, ex + 0.8, ey - 0.4 * eh, 0.4, (1, 1, 1), outline=False)
        _seg(ctx, (ex - ew - 0.3, ey - 1.1 * eh - 0.4), (ex + ew + 0.3, ey - 1.2 * eh - 0.4), 1.4, HAIR, outline=False)
    _brow(ctx, 4.2, -2.4, bin_, bout, raise_, HAIR)
    _brow(ctx, 0.4, -2.5, bin_, bout, raise_, HAIR)
    # sống mũi, cánh mũi
    _seg(ctx, (5.2, -0.4), (6.8, 2.6), 1.3, skin_dk, outline=False)
    _circle(ctx, 6.2, 2.9, 0.9, skin_dk, outline=False)
    _mouth(ctx, mouth, expr)
    # tóc mái: nằm trên lông mày, không che mắt
    _poly(ctx, [(-9.5, -2.0), (-3.0, -10.0), (5.0, -9.6), (8.0, -6.2), (4.0, -6.8),
                (-1.0, -6.6), (-6.0, -4.6), (-8.0, -1.2)], HAIR, outline=False)
    _seg(ctx, (-5.0, -8.4), (2.5, -8.8), 1.0, HAIR_HI, outline=False)
    _circle(ctx, 1.5, 5.8, 0.9, trim, outline=False)


# ---------------------------------------------------------------- tư thế
def _pose(anim, ph):
    s = math.sin(TAU * ph)
    p = dict(bob=0.0, sway=0.0, rot=0.0, lean=0.0, step=0.0,
             armF=(22.0, 38.0), armB=(-8.0, 28.0))
    if anim == "idle":
        p["bob"] = 0.6 * s
        p["armF"] = (24.0, 40.0)
        p["armB"] = (-6.0, 30.0)
    elif anim == "walk":
        p["step"] = s
        p["sway"] = 3.5 * s
        p["bob"] = 1.8 * abs(s)
        p["armF"] = (14.0 + 16 * s, 30.0)
        p["armB"] = (-14.0 * s, 26.0)
    elif anim == "run":
        p["step"] = 1.8 * s
        p["sway"] = 5.0 * s
        p["bob"] = 4.0 * abs(s)
        p["lean"] = 9.0
        p["armF"] = (30.0 + 30 * s, 60.0)
        p["armB"] = (-34.0 * s, 60.0)
    elif anim == "attack":
        k = min(1.0, ph / 0.4)
        p["lean"] = 4.0 * k
        p["step"] = 0.6 * k
        p["armF"] = (80.0 * k, 10.0 * k)
        p["armB"] = (20.0 + 25 * k, 35.0)
    elif anim == "die":
        t = min(1.0, ph * 1.3)
        p["rot"] = -95.0 * t
        p["armF"] = (60.0 + 30 * t, 40.0)
        p["armB"] = (80.0, 30.0)
    elif anim == "dead":
        p["rot"] = -95.0
        p["armF"] = (120.0, 30.0)
        p["armB"] = (90.0, 20.0)
    return p


def _arm(ctx, sh, a, sleeve, skin, trim):
    """Tay áo thon đều: vai rộng 8, cổ tay 7; cửa tay viền vàng; bàn tay nắm."""
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 13)
    _seg(ctx, sh, e, 9, sleeve)
    _seg(ctx, e, h, 8, sleeve)
    cuff = mix(e, h, 0.80)
    _seg(ctx, cuff, h, 9.5, trim, outline=False)
    _circle(ctx, h[0], h[1], 4.4, skin, lw=0.9)
    # ngón tay: ba vạch nhỏ theo hướng cổ tay
    d = (h[0] - cuff[0], h[1] - cuff[1])
    ln = math.hypot(*d) or 1.0
    ux, uy = d[0] / ln, d[1] / ln
    for k in (-2.0, 0.0, 2.0):
        _seg(ctx, (h[0] + ux * 1.5 - uy * k, h[1] + uy * 1.5 + ux * k),
             (h[0] + ux * 4.0 - uy * k, h[1] + uy * 4.0 + ux * k), 0.8, shade(skin, 0.6), outline=False)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, skin, trim, inner, anim, ph, expr, mouth):
    p = _pose(anim, ph)
    s = p["step"]
    shadow_r = 40 if anim in ("die", "dead") else 30
    ctx.save()
    ctx.translate(12, -1)
    ctx.scale(1.0, 0.16)
    ctx.arc(0, 0, shadow_r, 0, TAU)
    ctx.restore()
    _col(ctx, (0, 0, 0), 0.34)
    ctx.fill()

    if p["rot"]:
        ctx.rotate(math.radians(p["rot"]))
    ctx.translate(p["sway"] * 0.3, -p["bob"])
    if p["lean"]:
        ctx.translate(0, -40)
        ctx.rotate(math.radians(p["lean"]))
        ctx.translate(0, 40)

    fx, bx = 10 + 8 * s, -10 - 8 * s
    _poly(ctx, [(fx - 4, -2), (fx + 10, -2), (fx + 10, 2), (fx - 4, 2)], SHOE, lw=1.0)
    _poly(ctx, [(bx - 4, -2), (bx + 10, -2), (bx + 10, 2), (bx - 4, 2)], SHOE, lw=1.0)

    sh_b = (-10.0, -74.0)
    sh_f = (10.0, -74.0)
    _arm(ctx, sh_b, p["armB"], shade(ROBE, 0.72), skin, trim)

    hl, hr = -27 - 2 * s, 27 + 2 * s
    body = [(-11, -76), (11, -76), (16, -50), (hr, 0), (hl, 0), (-16, -50)]
    _poly(ctx, body, ROBE, lw=2.2)
    # bóng tối phía phải (đối diện nguồn sáng) và nếp gấp
    _poly(ctx, [(11, -76), (16, -50), (hr, 0), (hr - 14, 0), (8, -50), (6, -76)], ROBE_DK, outline=False)
    _seg(ctx, (-7, -44), (-15, 0), 1.3, ROBE_DK, outline=False)
    _seg(ctx, (-2, -40), (-7, -2), 1.1, ROBE_DK, outline=False)
    # dải sáng bên trái (nguồn sáng) và rim sáng cạnh trái ngoài
    _poly(ctx, [(-10, -72), (-5, -72), (-16 + 0.5 * s, -2), (-22, -2), (-14, -40)], ROBE_HI, outline=False)
    _seg(ctx, (-16, -50), (-27 - 2 * s, -2), 1.2, mix(ROBE_HI, (1, 1, 1), 0.4), outline=False)
    for i in range(-2, 3):
        _circle(ctx, i * 9.0, -7.0, 1.7, trim, outline=False)
    _seg(ctx, (hl - 2, -6.0), (hr + 2, -6.0), 1.7, trim, outline=False)

    # cổ áo lót, cổ viền, thắt lưng
    _poly(ctx, [(-5, -76), (5, -76), (0, -57)], inner, lw=1.0)
    _seg(ctx, (-7.5, -76.5), (0, -57), 2.0, trim, outline=False)
    _seg(ctx, (7.5, -76.5), (0, -57), 2.0, trim, outline=False)
    _poly(ctx, [(-16, -52), (16, -52), (17, -45), (-17, -45)], trim, lw=1.0)
    _seg(ctx, (hl - 2, -1.2), (hr + 2, -1.2), 2.8, trim, outline=False)

    # cổ + bóng cổ đổ xuống từ cằm (nguồn sáng trái-trên)
    _seg(ctx, (0, -78), (0, -84), 6, shade(skin, 0.86), outline=False)
    ctx.save()
    ctx.translate(0.0, -88.0)
    ctx.scale(1.05, 1.05)
    _face(ctx, skin, trim, expr, mouth)
    ctx.restore()

    _arm(ctx, sh_f, p["armF"], ROBE, skin, trim)


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, skin, trim, inner, expr, mouth):
    _poly(ctx, [(-9, -36), (9, -36), (10, -20), (-10, -20)], shade(skin, 0.86), outline=False)
    _poly(ctx, [(-12, -24), (12, -24), (14, -16), (-14, -16)], shade(skin, 0.7), outline=False)
    body = [(-18, -36), (18, -36), (50, -22), (60, 72), (-60, 72), (-50, -22)]
    _poly(ctx, body, ROBE, lw=2.5)
    _poly(ctx, [(18, -36), (50, -22), (60, 72), (34, 72), (36, -22), (14, -36)], ROBE_DK, outline=False)
    _poly(ctx, [(-40, -22), (-26, -18), (-30, 40), (-48, 60)], ROBE_HI, outline=False)
    _seg(ctx, (-58, -20), (-54, 60), 1.6, mix(ROBE_HI, (1, 1, 1), 0.4), outline=False)
    # viền cổ rộng và viền gấu vàng
    _poly(ctx, [(-22, -38), (22, -38), (26, -28), (-26, -28)], trim, lw=1.2)
    _seg(ctx, (-58, 66), (58, 66), 3.4, trim, outline=False)
    for i in range(-3, 4):
        _circle(ctx, i * 12.0, 58.0, 2.2, trim, outline=False)
    # tay khoanh trước ngực: tách lớp, nếp gấp, cửa tay viền vàng
    _poly(ctx, [(-44, -18), (-20, -20), (-6, 30), (-14, 42), (-44, 34), (-58, 20)], shade(ROBE, 0.80), lw=2.0)
    _poly(ctx, [(44, -18), (20, -20), (6, 30), (14, 42), (44, 34), (58, 20)], ROBE, lw=2.0)
    _seg(ctx, (-40, -6), (-16, 6), 1.4, shade(ROBE, 0.6), outline=False)
    _seg(ctx, (40, -6), (16, 6), 1.4, ROBE_DK, outline=False)
    _seg(ctx, (-18, 36), (16, 36), 2.0, shade(ROBE, 0.62), outline=False)
    _seg(ctx, (-44, 30), (-14, 40), 3.2, trim, outline=False)
    _seg(ctx, (44, 30), (14, 40), 3.2, trim, outline=False)
    _poly(ctx, [(-12, -36), (12, -36), (0, -10)], inner, lw=1.5)
    _seg(ctx, (-15, -37), (0, -10), 3.0, trim, outline=False)
    _seg(ctx, (15, -37), (0, -10), 3.0, trim, outline=False)
    ctx.save()
    ctx.translate(0, -58)
    ctx.scale(2.8, 2.8)
    _face(ctx, skin, trim, expr, mouth)
    ctx.restore()


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    kit = kit or {}
    skin = hex2rgb(kit.get("mau_da") or "#C68E5A")
    trim = hex2rgb(kit.get("mau_vien") or "#FFE082")
    inner = hex2rgb(kit.get("mau_ao") or "#795548")
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in VIS:
        mouth = "X"
    ph = float(ph) % 1.0
    ctx.save()
    try:
        if view == "bust":
            _bust(ctx, skin, trim, inner, expr, mouth)
        else:
            if anim not in ("idle", "walk", "run", "attack", "die", "dead"):
                anim = "idle"
            _full(ctx, skin, trim, inner, anim, ph, expr, mouth)
    finally:
        ctx.restore()
