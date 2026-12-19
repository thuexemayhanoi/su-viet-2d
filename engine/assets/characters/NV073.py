# -*- coding: utf-8 -*-
"""NV073 - Lý Nhân Tông (1075), cậu bé long bào vàng. Cắt giấy 2D bằng cairo.
Chỉ dùng math và engine.rig (cùng quy ước tọa độ). Không nón lá, không vũ khí, không chữ trên áo."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV073", "ten": "Lý Nhân Tông", "height": 0.8}

TAU = math.tau
ROBE = hex2rgb("#F1C40F")
ROBE_LIT = mix(ROBE, (1.0, 1.0, 1.0), 0.22)
ROBE_DARK = shade(ROBE, 0.68)
ROBE_RIM = mix(ROBE, (1.0, 0.98, 0.85), 0.55)
PANTS = shade(ROBE, 0.38)
HAT = (0.11, 0.09, 0.08)
HAIR = (0.07, 0.05, 0.04)
SHOE = (0.08, 0.06, 0.05)
MOUTH_IN = (0.30, 0.08, 0.07)
LIP = (0.78, 0.36, 0.32)
TEETH = (0.98, 0.96, 0.92)
SHADOW = (0.20, 0.12, 0.07)
WHITE = (0.99, 0.98, 0.95)

# Khẩu hình tiếng Việt: (rộng, mở) - đủ lớn để đọc ở cỡ nhỏ
VISEME = {
    "X": (6.4, 0.0),   # m, b, p: môi ngậm
    "A": (8.0, 9.0),   # a, ă, â: há rộng
    "E": (8.2, 5.4),   # e, ê
    "I": (9.0, 2.6),   # i, y: môi dẹt, kéo ngang
    "O": (5.6, 7.6),   # o, ô, ơ: tròn
    "U": (4.2, 5.2),   # u, ư: chu môi nhỏ
    "F": (7.0, 3.4),   # ph, v: răng trên chạm môi dưới
}
EXPR_CORNER = {"neutral": 0.0, "angry": -0.8, "determined": -0.2, "sad": -1.8,
               "shout": 0.0, "smile": 2.0, "fear": -0.4}
BROW = {
    "neutral":    ((-6.5, -4.6), (-1.5, -5.0), (1.5, -5.0), (6.5, -4.6)),
    "angry":      ((-6.8, -7.4), (-1.5, -3.0), (1.5, -3.0), (6.8, -7.4)),
    "determined": ((-6.5, -5.8), (-1.5, -3.6), (1.5, -3.6), (6.5, -5.8)),
    "sad":        ((-6.5, -2.6), (-1.5, -7.2), (1.5, -7.2), (6.5, -2.6)),
    "shout":      ((-6.5, -7.4), (-1.5, -7.4), (1.5, -7.4), (6.5, -7.4)),
    "smile":      ((-6.5, -5.9), (-1.5, -5.7), (1.5, -5.7), (6.5, -5.9)),
    "fear":       ((-6.5, -7.2), (-1.5, -8.2), (1.5, -8.2), (6.5, -7.2)),
}
EYE_X = (-3.6, 3.9)
EYE_Y = 0.6


def _rgba(ctx, rgb, a):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ellipse(ctx, cx, cy, rx, ry):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1.0, 0, TAU)
    ctx.restore()


# ---------------------------------------------------------------- đầu
def _mouth(ctx, P, L, vis, expr):
    w, h = VISEME.get(vis, VISEME["X"])
    c = EXPR_CORNER.get(expr, 0.0)
    if expr == "shout":
        h, w = max(h, 7.0), max(w, 6.0)
    elif expr == "fear":
        h, w = max(h, 4.0), 4.4
    cx, cy = 3.0, 7.0
    l = P(cx - w / 2, cy - c * 0.5)
    r = P(cx + w / 2, cy - c * 0.5)
    if h < 0.6:  # môi ngậm: đường cong, góc môi theo biểu cảm
        m1 = P(cx - w / 6, cy + 1.4 - c * 0.2)
        m2 = P(cx + w / 6, cy + 1.4 - c * 0.2)
        ctx.move_to(*l); ctx.curve_to(m1[0], m1[1], m2[0], m2[1], r[0], r[1])
        ctx.set_line_width(L(2.2)); _rgba(ctx, OUTLINE, 1.0); ctx.stroke()
        return
    if vis in ("O", "U"):  # miệng tròn có viền môi
        mx, my = P(cx, cy)
        _ellipse(ctx, mx, my, w / 2 * L(1), h / 2 * L(1))
        _rgba(ctx, LIP, 1.0); ctx.fill_preserve()
        ctx.set_line_width(L(1.4)); _rgba(ctx, OUTLINE, 1.0); ctx.stroke()
        _ellipse(ctx, mx, my, max(w / 2 - 1.2, 0.5) * L(1), max(h / 2 - 1.2, 0.5) * L(1))
        _rgba(ctx, MOUTH_IN, 1.0); ctx.fill()
        return
    top = P(cx, cy - h / 2)
    bot = P(cx, cy + h / 2)
    _poly(ctx, [l, top, r, bot], LIP, lw=L(1.5))
    inner_t = P(cx, cy - h / 2 + 1.1)
    inner_b = P(cx, cy + h / 2 - 1.1)
    _poly(ctx, [P(cx - w / 2 + 1.2, cy - c * 0.5), inner_t, P(cx + w / 2 - 1.2, cy - c * 0.5), inner_b],
          MOUTH_IN, outline=False)
    if vis in ("E", "I", "A") or expr == "smile":  # lưỡi/hàm trên
        _poly(ctx, [P(cx - w * 0.3, cy - h * 0.45), P(cx + w * 0.3, cy - h * 0.45),
                    P(cx + w * 0.3, cy - h * 0.2), P(cx - w * 0.3, cy - h * 0.2)], TEETH, outline=False)
    if vis == "F":  # răng trên chạm môi dưới
        _poly(ctx, [P(cx - w * 0.3, cy - h * 0.45), P(cx + w * 0.3, cy - h * 0.45),
                    P(cx + w * 0.3, cy - h * 0.1), P(cx - w * 0.3, cy - h * 0.1)], TEETH, outline=False)


def _head(ctx, cx, cy, R, kit, expr, mouth):
    """Đầu: tóc, mặt, nón cánh chuồn, lông mày, mắt, mũi, miệng. R = bán kính đầu."""
    k = R / 13.0

    def P(x, y):
        return (cx + x * k, cy + y * k)

    def L(v):
        return max(0.8, v * k)

    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    # búi tóc, đầu, mặt; ánh sáng từ trái trên
    _circle(ctx, *P(-3.5, -9.0), 5.0 * k, HAIR, lw=L(1.2))
    _circle(ctx, *P(0, 0), 13.4 * k, HAIR, lw=L(1.5))
    _circle(ctx, *P(1.2, 0.8), 11.0 * k, shade(skin, 0.80), lw=L(1.8))
    _circle(ctx, *P(-1.2, 0.2), 9.6 * k, skin, outline=False)
    _circle(ctx, *P(-3.6, -1.8), 4.2 * k, mix(skin, (1, 1, 1), 0.32), outline=False)  # sáng má trái
    # tóc mai hai bên dưới vành nón
    _poly(ctx, [P(-11.5, -7.5), P(-8.5, -7.5), P(-8.0, 2.5), P(-11.0, 4.0)], HAIR, lw=L(0.9))
    _poly(ctx, [P(10.5, -7.5), P(8.0, -7.5), P(7.8, 1.8), P(10.2, 3.0)], HAIR, lw=L(0.9))
    # nón cánh chuồn
    _poly(ctx, [P(-12.5, -8.6), P(-8.5, -16.5), P(8.5, -16.5), P(12.5, -8.6)], HAT, lw=L(1.4))
    _poly(ctx, [P(-11, -10.5), P(-19, -12.5), P(-25, -17.0), P(-22, -18.5), P(-17, -15.0), P(-11, -6.5)], HAT, lw=L(1.2))
    _poly(ctx, [P(11, -10.5), P(19, -12.5), P(25, -17.0), P(22, -18.5), P(17, -15.0), P(11, -6.5)], HAT, lw=L(1.2))
    _seg(ctx, P(-25, -17.0), P(-17, -15.0), L(1.2), trim, outline=False)
    _seg(ctx, P(25, -17.0), P(17, -15.0), L(1.2), trim, outline=False)
    _seg(ctx, P(-13.5, -8.6), P(13.5, -8.6), L(2.4), trim, outline=False)
    _circle(ctx, *P(0, -16.5), 1.8 * k, trim, outline=False)
    _poly(ctx, [P(-8, -7.6), P(10, -7.6), P(10, -5.6), P(-8, -5.6)], SHADOW, outline=False)  # bóng vành
    # lông mày
    b = BROW.get(expr, BROW["neutral"])
    _seg(ctx, P(*b[0]), P(*b[1]), L(2.4), HAIR, outline=False)
    _seg(ctx, P(*b[2]), P(*b[3]), L(2.4), HAIR, outline=False)
    # mắt: lòng trắng + đồng tử + hàng mi trên
    for ex in EYE_X:
        x, y = ex, EYE_Y
        if expr == "smile":
            _seg(ctx, P(x - 2.0, y + 0.6), P(x, y - 1.4), L(1.8), HAIR, outline=False)
            _seg(ctx, P(x, y - 1.4), P(x + 2.0, y + 0.6), L(1.8), HAIR, outline=False)
            continue
        if expr in ("shout", "fear"):
            _circle(ctx, *P(x, y), 2.7 * k, WHITE, lw=L(0.9))
            _circle(ctx, *P(x, y), (1.6 if expr == "shout" else 1.1) * k, HAIR, outline=False)
        else:
            _circle(ctx, *P(x, y), 2.2 * k, WHITE, lw=L(0.6))
            _circle(ctx, *P(x + 0.3, y), 1.5 * k, HAIR, outline=False)
            _circle(ctx, *P(x + 0.8, y - 0.6), 0.5 * k, WHITE, outline=False)
        _seg(ctx, P(x - 2.6, y - 1.9), P(x + 2.6, y - 1.9), L(1.4), HAIR, outline=False)  # mi trên
        if expr in ("angry", "determined"):
            _seg(ctx, P(x - 2.2, y - 2.6), P(x + 2.2, y - 2.6), L(1.6), HAIR, outline=False)
        if expr == "sad":
            _circle(ctx, *P(x + 0.3, y + 3.6), 1.0 * k, (0.62, 0.80, 0.95), lw=L(0.6))
    # mũi, má hồng
    _seg(ctx, P(5.6, 1.2), P(6.4, 3.2), L(1.2), shade(skin, 0.7), outline=False)
    for cxx, cyy in ((-6.2, 3.8), (7.5, 3.4)):
        ctx.arc(*P(cxx, cyy), 1.9 * k, 0, TAU)
        _rgba(ctx, (0.92, 0.45, 0.35), 0.30); ctx.fill()
    _mouth(ctx, P, L, mouth, expr)


# ---------------------------------------------------------------- toàn thân
def _arm(ctx, a, sh, col, cuff, skin):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 13)
    _seg(ctx, sh, e, 9, col)
    _seg(ctx, e, h, 8, col)
    _seg(ctx, mix(e, h, 0.62), mix(e, h, 0.95), 12, cuff, outline=False)   # tay áo loe
    _circle(ctx, h[0], h[1], 4.2, skin, lw=1.2)                           # bàn tay
    _seg(ctx, (h[0] - 1, h[1] + 2), (h[0] + 2, h[1] + 4), 1.2, shade(skin, 0.7), outline=False)


def _leg(ctx, hip, lg, col):
    k = _pt(hip, lg[0], 24)
    f = _pt(k, lg[0] - lg[1], 22)
    _seg(ctx, hip, k, 9.5, col)
    _seg(ctx, k, f, 8.5, col)
    _poly(ctx, [(f[0] - 5, f[1] - 3), (f[0] + 9, f[1] - 3), (f[0] + 9, f[1] + 2), (f[0] - 5, f[1] + 2)], SHOE, lw=1)


def _full(ctx, kit, anim, ph, expr, mouth):
    s = META["height"]
    valid = anim in ("idle", "walk", "run", "attack", "die", "dead")
    p = pose(anim if valid else "idle", ph, "wave")
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    lining = hex2rgb(kit.get("mau_ao", "#795548"))
    ctx.save()
    ctx.scale(s, s)
    ctx.save(); ctx.translate(10, 0); ctx.scale(1, 0.12); ctx.arc(0, 0, 44, 0, TAU); ctx.restore()
    _rgba(ctx, (0, 0, 0), 0.30); ctx.fill()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    ctx.translate(0, -48 - p["bob"])
    ctx.rotate(math.radians(p["lean"]))
    SH = (0, -30)
    _arm(ctx, p["armB"], SH, ROBE_DARK, trim, skin)
    _leg(ctx, (-6, 4), p["legB"], PANTS)
    # thân áo the: nửa trái sáng, nửa phải tối; vạt xòe
    _poly(ctx, [(-13, -32), (0, -32), (0, 44), (-26, 52), (-23, 40)], ROBE_LIT, lw=1.6)
    _poly(ctx, [(0, -32), (13, -32), (23, 40), (26, 52), (0, 44)], ROBE_DARK, lw=1.6)
    _poly(ctx, [(-5, -30), (2, -30), (-3, 6), (-9, 6)], ROBE_RIM, outline=False)       # dải sáng trái
    _poly(ctx, [(-26, 44), (0, 44), (26, 44), (26, 52), (0, 49), (-26, 52)], lining, lw=1.2)
    _seg(ctx, (2, -20), (4, 44), 1.4, trim, outline=False)
    _seg(ctx, (-10, -32), (0, -20), 2.4, trim, outline=False)
    _seg(ctx, (10, -32), (0, -20), 2.4, trim, outline=False)
    _circle(ctx, -4, -14, 3.2, trim, outline=False)
    _seg(ctx, (-14, -6), (14, -6), 4.5, trim)
    _poly(ctx, [(-12, -34), (12, -34), (8, -26), (-8, -26)], SHADOW, outline=False)
    _arm(ctx, p["armF"], SH, ROBE, trim, skin)
    _leg(ctx, (6, 4), p["legF"], PANTS)
    _seg(ctx, (0, -31), (0, -38), 5, skin, outline=False)
    _poly(ctx, [(-5, -36), (5, -36), (5, -33), (-5, -33)], SHADOW, outline=False)
    _head(ctx, 0, -45, 11.0, kit, expr, mouth)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, ph, expr, mouth):
    bob = 1.0 * math.sin(TAU * ph)
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    lining = hex2rgb(kit.get("mau_ao", "#795548"))
    ctx.save()
    ctx.translate(0, bob)
    # tay áo loe hai bên, nằm sau thân
    _poly(ctx, [(-58, -34), (-88, -6), (-96, 66), (-72, 82)], shade(ROBE_LIT, 0.92), lw=2.5)
    _poly(ctx, [(58, -34), (88, -6), (96, 66), (72, 82)], shade(ROBE_DARK, 0.95), lw=2.5)
    _seg(ctx, (-92, 58), (-72, 66), 5, trim, outline=False)
    _seg(ctx, (92, 58), (72, 66), 5, trim, outline=False)
    # thân áo
    _poly(ctx, [(-60, -38), (0, -38), (0, 100), (-76, 124), (-70, 100)], ROBE_LIT, lw=2.5)
    _poly(ctx, [(0, -38), (60, -38), (70, 100), (76, 124), (0, 100)], ROBE_DARK, lw=2.5)
    _poly(ctx, [(-40, -30), (-22, -30), (-30, 40), (-46, 40)], ROBE_RIM, outline=False)  # dải sáng trái
    _poly(ctx, [(-74, 118), (0, 110), (76, 118), (76, 124), (0, 118), (-74, 124)], lining, lw=1.2)
    _poly(ctx, [(-24, -40), (24, -40), (0, -8)], lining, lw=1.5)
    _seg(ctx, (-24, -40), (0, -10), 5, trim, outline=False)
    _seg(ctx, (24, -40), (0, -10), 5, trim, outline=False)
    _seg(ctx, (2, -10), (3, 118), 3, trim, outline=False)
    _poly(ctx, [(-56, 28), (56, 28), (56, 36), (-56, 36)], trim, lw=1.5)
    _circle(ctx, -28, 6, 9, trim, outline=False)
    _poly(ctx, [(-22, -42), (22, -42), (14, -36), (-14, -36)], SHADOW, outline=False)
    _poly(ctx, [(-11, -50), (11, -50), (11, -38), (-11, -38)], skin, lw=1.5)
    _head(ctx, 0, -70, 26.0, kit, expr, mouth)
    ctx.restore()


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, 100 đơn vị = 1,8 m (nhân META height).
       view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
       expr: neutral | angry | determined | sad | shout | smile | fear
       mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    if expr not in EXPR_CORNER:
        expr = "neutral"
    if mouth not in VISEME:
        mouth = "X"
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, ph % 1.0, expr, mouth)
    else:
        _full(ctx, kit, anim, ph % 1.0, expr, mouth)
    ctx.restore()
