# -*- coding: utf-8 -*-
"""NV144 - Đinh Lễ, tướng Lam Sơn (1424), cháu Lê Lợi, nhanh nhẹn.
Cưỡi ngựa, cầm đao, mặc quân phục K22 (lục đậm, mũ đồng, khiên mây).
Cutout 2D bằng cairo; chỉ dùng math và các hàm tiện ích của engine.rig."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE,
                        pose, _helmet, _weapon, _shield)

META = {"id": "NV144", "ten": "Đinh Lễ", "height": 1.0, "mau": "#239B56"}

TAU = math.tau
DARK = (0.12, 0.07, 0.05)
MOUTH_IN = (0.28, 0.08, 0.06)
TEETH = (0.96, 0.94, 0.88)
GREEN = hex2rgb(META["mau"])
COAT = (0.36, 0.22, 0.14)           # ngựa hồng hạt dẻ sẫm

# lông mày: (đầu ngoài, đầu trong) theo trục y tương đối đầu; đầu trong thấp hơn = giận
BROW = {
    "neutral":    (-1.8, -1.8),
    "angry":      (-2.8, 0.0),
    "determined": (-2.2, -1.0),
    "sad":        (-0.6, -2.5),
    "shout":      (-2.9, -0.8),
    "smile":      (-1.8, -1.8),
    "fear":       (-3.0, -2.6),
}
# độ nhếch khóe miệng: +1 cười, -1 buồn
CU = {"neutral": 0.0, "angry": -0.6, "determined": -0.2, "sad": -1.0,
      "shout": 0.0, "smile": 1.0, "fear": -0.3}
# độ mở mắt (rx, ry)
EYE = {"neutral": 1.2, "angry": 0.55, "determined": 0.6, "sad": 0.9,
       "shout": 1.4, "smile": 0.5, "fear": 1.7}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, outline=False, lw=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _shadow(ctx, cx, rx):
    """bóng đổ dưới chân (ánh sáng chính từ phía trên bên trái)."""
    ctx.save()
    ctx.translate(cx, 0)
    ctx.scale(rx, 0.16)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.28)
    ctx.fill()


# ---------------------------------------------------------------- khuôn mặt
def _face(ctx, hx, hy, expr, mouth, skin):
    """Vẽ mắt, lông mày, mũi, ria, miệng. Gốc (hx, hy) = tâm đầu, bán kính 9.5."""
    bo, bi = BROW.get(expr, BROW["neutral"])
    # lông mày
    _seg(ctx, (hx - 0.6, hy + bo), (hx + 6.6, hy + bi), 1.15, DARK, outline=False)
    # mắt
    ry = EYE.get(expr, 1.2)
    ey = hy + 1.0
    for ex in (hx + 1.8, hx + 5.2):
        _ell(ctx, ex, ey, 1.25, ry, DARK)
        if ry > 0.8:
            _circle(ctx, ex + 0.4, ey - 0.5 * ry, 0.35, (1, 1, 1), outline=False)
    if expr == "angry" or expr == "determined":   # mí nặng
        _seg(ctx, (hx + 0.3, ey - 0.9), (hx + 6.3, ey - 0.3), 0.9, shade(skin, 0.6), outline=False)
    # mũi (bóng bên phải)
    _seg(ctx, (hx + 7.2, hy + 2.2), (hx + 7.8, hy + 3.8), 1.1, shade(skin, 0.68), outline=False)
    # ria mỏng của người trẻ
    _seg(ctx, (hx + 3.4, hy + 4.0), (hx + 7.0, hy + 3.8), 1.0, DARK, outline=False)
    # miệng
    cu = CU.get(expr, 0.0)
    shape = mouth
    if expr == "shout":
        shape = "A"
    _mouth(ctx, hx + 5.0, hy + 6.0, shape, cu, expr, skin)


def _mouth(ctx, mx, my, shape, cu, expr, skin):
    """Khẩu hình tiếng Việt: X ngậm, A mở rộng, E, I, O, U, F (môi dưới chạm răng)."""
    big = expr == "shout"
    lift = -cu * 0.5
    if shape == "X":
        lw = 1.3 if expr in ("angry", "determined") else 1.0
        l = (mx - 2.2, my - cu * 0.9)
        r = (mx + 2.2, my - cu * 0.9)
        ctx.move_to(*l)
        ctx.curve_to(mx - 0.8, my + 0.9, mx + 0.8, my + 0.9, *r)
        ctx.set_line_width(lw)
        _c(ctx, DARK)
        ctx.set_line_cap(1)
        ctx.stroke()
    elif shape == "A":
        rx, ry = (3.0, 3.6) if big else (2.0, 2.4)
        _ell(ctx, mx, my + lift, rx, ry, MOUTH_IN, outline=True, lw=0.8)
        _seg(ctx, (mx - rx * 0.6, my + lift + ry * 0.45), (mx + rx * 0.6, my + lift + ry * 0.45),
             1.4, (0.72, 0.36, 0.34), outline=False)
    elif shape == "E":
        _ell(ctx, mx, my + lift, 2.4, 1.3, MOUTH_IN, outline=True, lw=0.7)
    elif shape == "I":
        _ell(ctx, mx, my + lift * 0.6, 2.9, 0.75, MOUTH_IN)
        _seg(ctx, (mx - 2.9, my - cu * 0.6), (mx - 3.4, my - cu * 0.6 - 0.6), 0.8, DARK, outline=False)
        _seg(ctx, (mx + 2.9, my - cu * 0.6), (mx + 3.4, my - cu * 0.6 - 0.6), 0.8, DARK, outline=False)
    elif shape == "O":
        _circle(ctx, mx, my + lift, 1.5, MOUTH_IN, outline=False)
    elif shape == "U":
        _ell(ctx, mx, my + 0.4, 1.0, 1.2, MOUTH_IN)
        _ell(ctx, mx, my + 0.4, 1.5, 1.6, mix(skin, DARK, 0.35))
        _ell(ctx, mx, my + 0.4, 1.0, 1.2, MOUTH_IN)
    elif shape == "F":
        ctx.rectangle(mx - 2.0, my - 1.4, 4.0, 1.0)
        _c(ctx, TEETH)
        ctx.fill()
        _ell(ctx, mx, my + 0.3, 1.9, 0.85, mix(skin, DARK, 0.35), outline=True, lw=0.6)


# ---------------------------------------------------------------- đầu
def _head(ctx, kit, hx, hy, expr, mouth, skin):
    """Đầu + mặt + mũ đồng + tua xanh. Vẽ trong hệ tọa độ đơn vị (r=9.5)."""
    ctx.save()
    ctx.arc(hx, hy, 9.5, 0, TAU)
    ctx.clip()
    _c(ctx, shade(skin, 0.7))            # phần khuất bên phải/dưới
    ctx.paint()
    ctx.arc(hx - 1.8, hy - 1.8, 9.3, 0, TAU)
    _c(ctx, skin)
    ctx.fill()
    ctx.restore()
    ctx.new_path()
    ctx.arc(hx, hy, 9.5, 0, TAU)
    ctx.set_line_width(2)
    _c(ctx, OUTLINE)
    ctx.stroke()
    _face(ctx, hx, hy, expr, mouth, skin)
    _helmet(ctx, kit.get("mu", "conical_bronze"), hx, hy, kit)
    # tua mũ mang màu chủ đạo của nhân vật
    _seg(ctx, (hx, hy - 21), (hx - 5, hy - 12), 2.4, GREEN, outline=False)
    _circle(ctx, hx - 5, hy - 12, 1.3, GREEN, outline=False)


# ---------------------------------------------------------------- người cưỡi / đứng
def _rider(ctx, kit, anim, ph, expr, mouth, sit):
    p = pose(anim, ph, "slash")
    cloth = hex2rgb(kit.get("mau_ao", "#1B5E20"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    pants = shade(cloth, 0.6)
    hip = (0.0, 0.0) if sit else (0.0, -50 - p["bob"])
    lean = p["lean"]
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)

    def leg(lg, col):
        if sit:
            k = (hip[0] + 20, hip[1]); f = (hip[0] + 26, hip[1] + 22)
        else:
            k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col)
        _seg(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.15, 0.10, 0.07), lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 7, col)
        _seg(ctx, e, h, 6, col)
        _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
        return h, a[0] + a[1]

    # tay xa + đao (sau thân)
    hB, aB = arm(p["armB"], shade(cloth, 0.8))
    _weapon(ctx, "glaive", hB, aB, kit, 0.0, ph)
    leg(p["legB"], shade(pants, 0.85))

    # thân áo (bóng bên phải)
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, cloth)
    _poly(ctx, [(hip[0] + 0.5, hip[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
                (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] + 0.5, sh[1])],
          shade(cloth, 0.78), outline=False)
    # giáp che ngực
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, armor, lw=1.5)
    for i in (1, 2):
        t = i / 3
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1, shade(armor, 0.7), outline=False)
    # dải lụa xanh chéo ngực
    _seg(ctx, (sh[0] - 8 * n[0], sh[1] - 8 * n[1] + 1), (hip[0] + 8 * n[0], hip[1] + 6), 3.2, GREEN)
    # váy áo + đai
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, trim, outline=False)

    leg(p["legF"], pants)

    # đầu, mặt, mũ
    _head(ctx, kit, head[0], head[1], expr, mouth, skin)

    # tay gần + khiên mây
    hF, aF = arm(p["armF"], cloth)
    _shield(ctx, kit.get("khien", "rattan_round"), hF, kit)


# ---------------------------------------------------------------- ngựa
def _horse(ctx, kit, anim, ph):
    run = anim in ("run", "attack")
    walking = anim in ("walk", "run", "attack")
    s = math.sin(TAU * ph)
    amp = 34 if run else (18 if walking else 0.0)
    bob = (6 if run else 2) * abs(s) if walking else 0.6 * abs(s)
    dark = shade(COAT, 0.72)
    mane = (0.12, 0.07, 0.05)

    def legs(xs, col, offs):
        for x, off in zip(xs, offs):
            a = amp * math.sin(TAU * (ph + off))
            top = (x, -70 - bob)
            k = _pt(top, a, 36)
            f = _pt(k, a - (30 if a > 0 else 5), 34)
            _seg(ctx, top, k, 9, col)
            _seg(ctx, k, f, 6, col)

    legs((-48, 40), dark, (0.5, 0.0))
    # đuôi
    ctx.move_to(-70, -92 - bob)
    ctx.curve_to(-95, -80, -98, -50 + 6 * s, -92, -40 + 6 * s)
    ctx.set_line_width(7)
    _c(ctx, mane)
    ctx.stroke()
    # thân
    _ell(ctx, -5, -88 - bob, 68, 31, COAT, outline=True, lw=2)
    # cổ, đầu
    nod = 4 * s if run else 0.0
    _poly(ctx, [(40, -100 - bob), (62, -142 - bob + nod), (80, -136 - bob + nod), (62, -86 - bob)], COAT)
    _poly(ctx, [(62, -146 - bob + nod), (96, -126 - bob + nod), (94, -114 - bob + nod), (66, -124 - bob + nod)], COAT)
    _seg(ctx, (60, -144 - bob + nod), (36, -102 - bob), 6, mane, outline=False)
    _circle(ctx, 74, -136 - bob + nod, 2, (0, 0, 0), outline=False)
    legs((-38, 50), COAT, (0.0, 0.5))
    # yên, lót yên màu chủ đạo của kit
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    cloth = hex2rgb(kit.get("mau_co", "#1B5E20"))
    _poly(ctx, [(-28, -108 - bob), (22, -108 - bob), (18, -94 - bob), (-24, -94 - bob)], cloth)
    _seg(ctx, (-28, -95 - bob), (22, -95 - bob), 3, trim, outline=False)
    return bob


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, anim, ph, expr, mouth):
    br = 1.0 * math.sin(TAU * ph)                 # nhịp thở
    cloth = hex2rgb(kit.get("mau_ao", "#1B5E20"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    # vai áo (sáng từ trái trên, phần phải tối)
    _poly(ctx, [(-56, 2), (56, 2), (48, -34 + br), (-48, -34 + br)], cloth)
    _poly(ctx, [(2, 2), (56, 2), (48, -34 + br), (2, -34 + br)], shade(cloth, 0.78), outline=False)
    _poly(ctx, [(-62, -26 + br), (-34, -44 + br), (34, -44 + br), (62, -26 + br),
                (54, -18 + br), (-54, -18 + br)], armor, lw=2)
    _seg(ctx, (-30, -36 + br), (-26, -18 + br), 1.2, shade(armor, 0.6), outline=False)
    _poly(ctx, [(-26, -20), (26, -20), (22, 2), (-22, 2)], shade(armor, 0.9), lw=1.5)
    _seg(ctx, (-40, -30), (30, 2), 5, GREEN)
    _seg(ctx, (-24, -12), (24, -12), 2, trim, outline=False)
    # cổ
    _poly(ctx, [(-10, -46 + br), (10, -46 + br), (10, -30), (-10, -30)], skin, lw=1.5)
    # đầu cao ~60 đơn vị
    ctx.save()
    ctx.translate(0, -64 + br)
    ctx.scale(2.9, 2.9)
    _head(ctx, kit, 0, 0, expr, mouth, skin)
    ctx.restore()


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    kit = kit or {}
    if expr not in BROW:
        expr = "neutral"
    if mouth not in ("X", "A", "E", "I", "O", "U", "F"):
        mouth = "X"
    ph = ph % 1.0
    ctx.save()
    try:
        if view == "bust":
            _bust(ctx, kit, anim, ph, expr, mouth)
        elif anim in ("die", "dead"):
            _shadow(ctx, -5, 120)
            _horse(ctx, kit, "idle", 0.0)
            f = 1.0 if anim == "dead" else min(1.0, ph * 1.3)
            ctx.save()
            ctx.translate(-4 - 62 * f, -100 + 94 * f)
            ctx.rotate(math.radians(-95 * f))
            _rider(ctx, kit, "idle", 0.0, expr, mouth, sit=True)
            ctx.restore()
        else:
            _shadow(ctx, -5, 118)
            bob = _horse(ctx, kit, anim, ph)
            ctx.save()
            ctx.translate(-4, -100 - bob)
            _rider(ctx, kit, anim, ph, expr, mouth, sit=True)
            ctx.restore()
    finally:
        ctx.restore()
