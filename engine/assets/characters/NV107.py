# -*- coding: utf-8 -*-
"""NV107 - Bô lão Diên Hồng (Việt, dân). Cutout 2D bằng cairo.
Chỉ dùng math, cairo và engine.rig (hàm tiện ích + pose)."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV107", "ten": "Bô lão Diên Hồng", "height": 1.0, "mau": "#A0522D"}
TAU = math.tau
HAIR = (0.93, 0.92, 0.89)
GREY = (0.74, 0.73, 0.71)
WOOD = (0.42, 0.27, 0.14)
DARK = (0.12, 0.08, 0.06)
LIP = (0.62, 0.34, 0.28)
TONGUE = (0.80, 0.42, 0.42)
TEETH = (0.96, 0.95, 0.90)
BLUSH = (0.86, 0.48, 0.40)
LIGHT = (-0.6, -0.8)          # ánh sáng từ trên trái (buổi sáng)

BROWS = {"neutral": (0, 0, 0), "angry": (0.02, 0.12, -0.05), "determined": (0, 0.05, 0),
         "sad": (-0.02, -0.14, 0.06), "shout": (-0.10, -0.03, 0), "smile": (-0.01, 0, 0),
         "fear": (-0.12, -0.12, 0)}
EYES = {"neutral": (0.10, 0.09, "dot", 0, 0), "angry": (0.12, 0.04, "slit", 0.07, -0.02),
        "determined": (0.12, 0.055, "slit", 0.02, 0.0), "sad": (0.11, 0.08, "droop", -0.05, 0.06),
        "shout": (0.13, 0.13, "wide", 0, 0), "smile": (0.13, 0.11, "arc", 0, 0),
        "fear": (0.11, 0.17, "wide", 0, 0)}
CORNER = {"neutral": 0.0, "angry": -0.03, "determined": 0.0, "sad": -0.06,
          "shout": 0.0, "smile": 0.07, "fear": 0.0}
MOUTHS = ("X", "A", "E", "I", "O", "U", "F")


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _ell(ctx, x, y, rx, ry, rgb, lw=0.0, lw_rgb=OUTLINE, outline=True):
    """Ellipse. outline=False bỏ viền bất kể lw."""
    ctx.save(); ctx.translate(x, y); ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb)
    if lw and outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, lw_rgb); ctx.stroke()
    else:
        ctx.fill()


def _ball(ctx, x, y, r, rgb, dark, lw=1.8):
    """Khối tròn: vùng sáng lệch về nguồn sáng, rìa tối phía đối diện, viền sáng nhẹ."""
    ctx.save()
    ctx.arc(x, y, r, 0, TAU); ctx.clip()
    _c(ctx, dark); ctx.paint()
    ctx.arc(x + LIGHT[0] * 0.35 * r, y + LIGHT[1] * 0.35 * r, r * 0.92, 0, TAU)
    _c(ctx, rgb); ctx.fill()
    ctx.restore()
    ctx.arc(x, y, r, 0, TAU); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _robe(ctx, pts, rgb, lw=2.0):
    """Vải: phần khuất bên phải tối, dải sáng dọc mép trái, viền nâu sẫm."""
    ctx.save()
    _path(ctx, pts); ctx.clip()
    _c(ctx, shade(rgb, 0.56)); ctx.paint()
    ctx.translate(-6, -2)
    _path(ctx, pts); _c(ctx, rgb); ctx.fill()
    ctx.restore()
    _seg(ctx, (pts[0][0] + 5, pts[0][1] + 6), (pts[-1][0] + 5, pts[-1][1] - 6), 2.5, shade(rgb, 1.3), outline=False)
    _path(ctx, pts); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _shadow(ctx, x, y, rx, a=0.30, dx=8):
    """Bóng đổ dưới chân/khung, lệch về phải theo nguồn sáng bên trái."""
    ctx.save(); ctx.translate(x + dx, y); ctx.scale(rx, 6); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0, 0, 0, a); ctx.fill()


def _eye(ctx, F, r, x, y, expr, inner_side):
    w, h, kind, lin, lout = EYES[expr]
    ex, ey = F(x, y)
    if kind == "arc":
        ctx.arc(ex, ey + 0.05 * r, w * r, math.pi * 1.15, math.pi * 1.85)
        ctx.set_line_width(max(1.5, 0.12 * r)); _c(ctx, DARK); ctx.stroke()
        return
    if kind == "wide":
        _ell(ctx, ex, ey, w * r, h * r, (0.98, 0.97, 0.94), lw=1.0)
        _ell(ctx, ex + 0.1 * r, ey, w * r * 0.5, h * r * 0.5, DARK)
        _ell(ctx, ex + 0.05 * r, ey - 0.2 * h * r, w * r * 0.15, w * r * 0.15, (1, 1, 1), outline=False)
        return
    if kind == "dot":
        _ell(ctx, ex, ey, w * r * 0.9, h * r * 1.1, (0.98, 0.97, 0.94), lw=1.0)
        _ell(ctx, ex + 0.06 * r, ey, w * r * 0.5, h * r * 0.75, DARK, outline=False)
        return
    _ell(ctx, ex, ey, w * r, h * r, DARK, outline=False)
    a = w * r * 1.25
    l_in, l_out = (lin, lout) if inner_side > 0 else (lout, lin)
    _seg(ctx, (ex - a, ey - h * r * 1.6 + l_out * r), (ex + a, ey - h * r * 1.6 + l_in * r),
         max(1.5, 0.12 * r), DARK, outline=False)


def _head(ctx, cx, cy, r, skin, expr, mouth):
    F = lambda x, y: (cx + x * r, cy + y * r)
    _ball(ctx, cx, cy, r, skin, shade(skin, 0.74), lw=1.6)
    # tai (sáng phía trái, tối phía phải)
    _ell(ctx, *F(-0.22, 0.12), 0.18 * r, 0.22 * r, shade(skin, 0.90), lw=1.0)
    _ell(ctx, *F(-0.24, 0.10), 0.08 * r, 0.12 * r, shade(skin, 0.72), outline=False)
    # tóc bạc: dải sau đầu, đỉnh hói
    ctx.new_path()
    ctx.arc(cx, cy, r * 1.0, math.radians(-100), math.radians(118))
    ctx.arc_negative(cx - 0.18 * r, cy + 0.05 * r, r * 0.72, math.radians(150), math.radians(-70))
    ctx.close_path()
    _c(ctx, HAIR); ctx.fill_preserve(); ctx.set_line_width(1.4); _c(ctx, OUTLINE); ctx.stroke()
    # lọn tóc mỏng trước tai và vệt sáng
    _seg(ctx, F(-0.62, -0.30), F(-0.42, -0.02), max(1.2, 0.1 * r), (0.80, 0.79, 0.76), outline=False)
    _seg(ctx, F(-0.50, -0.62), F(-0.20, -0.82), max(1.0, 0.08 * r), (1, 1, 1), outline=False)
    # búi tóc sau đỉnh đầu, trâm gỗ cài ngang
    _circle(ctx, *F(-0.55, -0.82), 0.30 * r, HAIR, lw=1.2)
    _ell(ctx, *F(-0.62, -0.90), 0.12 * r, 0.10 * r, (1, 1, 1), outline=False)
    _seg(ctx, F(-0.78, -0.98), F(-0.30, -0.72), max(1.2, 0.09 * r), WOOD)
    # râu bạc dài
    _poly(ctx, [F(-0.42, 0.34), F(-0.20, 0.74), F(0.04, 1.02), F(0.34, 0.86), F(0.56, 0.46),
                F(0.30, 0.44), F(0.02, 0.50), F(-0.24, 0.44)], HAIR, lw=1.2)
    _seg(ctx, F(-0.10, 0.80), F(0.10, 0.92), max(0.8, 0.05 * r), GREY, outline=False)
    # nếp nhăn trán, má, khóe mắt
    wr = mix(skin, DARK, 0.35)
    _seg(ctx, F(-0.25, -0.58), F(0.22, -0.54), max(0.8, 0.07 * r), wr, outline=False)
    _seg(ctx, F(0.55, 0.02), F(0.68, 0.30), max(0.8, 0.08 * r), wr, outline=False)
    _seg(ctx, F(-0.30, 0.10), F(-0.36, 0.26), max(0.8, 0.06 * r), wr, outline=False)
    # má hồng nhẹ (đọc cảm xúc ở cỡ nhỏ)
    _ell(ctx, *F(0.20, 0.20), 0.16 * r, 0.10 * r, mix(skin, BLUSH, 0.45), outline=False)
    # lông mày: dày hơn để đọc được ở cỡ nhỏ
    raise_, lin, lout = BROWS[expr]
    yb = -0.36 + raise_
    bw = max(1.8, 0.13 * r)
    _seg(ctx, F(-0.38, yb + lout), F(-0.06, yb + lin), bw, GREY, outline=False)
    _seg(ctx, F(0.22, yb + lin), F(0.52, yb + lout), bw, GREY, outline=False)
    _eye(ctx, F, r, -0.2, -0.12, expr, +1)
    _eye(ctx, F, r, 0.36, -0.12, expr, -1)
    # mũi: sống mũi tối một phía và cánh mũi
    _seg(ctx, F(0.42, -0.08), F(0.52, 0.16), max(1.0, 0.09 * r), shade(skin, 0.68), outline=False)
    _seg(ctx, F(0.52, 0.16), F(0.36, 0.20), max(1.0, 0.09 * r), shade(skin, 0.68), outline=False)
    # sáng trên gò má (nguồn sáng trái)
    _ell(ctx, *F(-0.30, 0.00), 0.14 * r, 0.09 * r, shade(skin, 1.10), outline=False)
    _mouth(ctx, F, r, mouth, expr)


def _mouth(ctx, F, r, mouth, expr):
    mx, my = 0.32, 0.50
    c = CORNER[expr]
    M = lambda x, y: F(mx + x, my + y)
    # khẩu hình phóng to theo cỡ đầu để đọc được ở khung nhỏ
    r = r * (1.5 if r < 20 else 1.25)
    lw = max(1.5, 0.12 * r)
    s = 1.25 if expr == "shout" else 1.0
    if mouth == "A":        # há miệng tròn rộng, lưỡi hồng ở đáy
        _ell(ctx, *M(0, 0.02), 0.14 * r * s, 0.18 * r * s, DARK, lw=lw * 0.6, lw_rgb=LIP)
        _ell(ctx, *M(0, 0.12), 0.09 * r * s, 0.05 * r * s, TONGUE, outline=False)
    elif mouth == "E":      # miệng bè ngang, răng trên lộ mảnh
        _ell(ctx, *M(0, 0.0), 0.20 * r * s, 0.10 * r * s, DARK, lw=lw * 0.6, lw_rgb=LIP)
        _poly(ctx, [M(-0.13, -0.06), M(0.13, -0.06), M(0.11, -0.01), M(-0.11, -0.01)], TEETH, lw=0.6)
        _ell(ctx, *M(0, 0.07), 0.10 * r * s, 0.04 * r * s, TONGUE, outline=False)
    elif mouth == "I":      # miệng mỏng ngang, khóe kéo
        _seg(ctx, M(-0.24, -c), M(0.24, -c), lw * 1.3, DARK, outline=False)
        _seg(ctx, M(-0.20, -c + 0.02), M(0.20, -c + 0.02), lw * 0.5, LIP, outline=False)
    elif mouth == "O":      # tròn, môi viền đậm
        _ell(ctx, *M(0, 0.0), 0.11 * r * s, 0.13 * r * s, DARK, lw=lw, lw_rgb=LIP)
        _ell(ctx, *M(0, 0.06), 0.06 * r * s, 0.04 * r * s, TONGUE, outline=False)
    elif mouth == "U":      # môi chu nhỏ
        _ell(ctx, *M(0, 0.0), 0.08 * r, 0.06 * r, DARK, lw=lw, lw_rgb=LIP)
    elif mouth == "F":      # răng trên cắn môi dưới
        _poly(ctx, [M(-0.17, -0.07), M(0.17, -0.07), M(0.17, 0.02), M(-0.17, 0.02)], TEETH, lw=0.8)
        _seg(ctx, M(-0.18, 0.07), M(0.18, 0.07), lw * 1.3, LIP, outline=False)
    else:                   # X: khép môi (m, b, p)
        _seg(ctx, M(-0.16, -c), M(0.16, -c), lw * 1.3, DARK, outline=False)
        _seg(ctx, M(-0.12, -c + 0.05), M(0.12, -c + 0.05), lw * 0.7, LIP, outline=False)


def _full(ctx, kit, anim, ph, expr, mouth):
    p = pose(anim, ph, "thrust")
    cloth = hex2rgb(kit.get("mau_ao", "#795548"))
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    sash = hex2rgb(META["mau"])
    pants = shade(cloth, 0.55)
    _shadow(ctx, 0, 0, 52)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -52 - p["bob"])
    lean = p["lean"] + 6
    sh = _pt(hip, 180 + lean, 30)
    hc = _pt(sh, 180 + lean - 10, 14)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, col):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 10, col); _seg(ctx, k, f, 9, col)
        _poly(ctx, [(f[0] - 4, f[1] - 3), (f[0] + 11, f[1] - 2), (f[0] + 11, f[1] + 3), (f[0] - 4, f[1] + 3)],
              DARK, lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 11, col); _seg(ctx, e, h, 9, col)
        return e, h

    leg(p["legB"], shade(pants, 0.8))
    _, hB = arm(p["armB"], shade(cloth, 0.8))
    _ell(ctx, hB[0], hB[1], 3.6, 3.6, skin, lw=1)
    torso = [(hip[0] - 12 * n[0], hip[1] - 12 * n[1]), (hip[0] + 12 * n[0], hip[1] + 12 * n[1]),
             (sh[0] + 11 * n[0], sh[1] + 11 * n[1]), (sh[0] - 11 * n[0], sh[1] - 11 * n[1])]
    _robe(ctx, torso, cloth)
    skirt = [(hip[0] - 13, hip[1] + 2), (hip[0] + 13, hip[1] + 2), (hip[0] + 18, hip[1] + 40), (hip[0] - 18, hip[1] + 40)]
    _robe(ctx, skirt, cloth)
    _seg(ctx, (hip[0] - 18, hip[1] + 38), (hip[0] + 18, hip[1] + 38), 3, trim, outline=False)
    _seg(ctx, (hip[0] - 13, hip[1] + 1), (hip[0] + 13, hip[1] + 1), 4, sash)
    _seg(ctx, (sh[0] - 6, sh[1] + 1), (sh[0] + 7, sh[1] + 5), 2, trim, outline=False)
    leg(p["legF"], pants)
    eF, hF = arm(p["armF"], cloth)
    # gậy: đầu dưới chạm đất ngay dưới bàn tay, đầu trên nắm trong tay
    if abs(p["rot"]) > 30:
        _seg(ctx, (-40, -3), (56, -3), 3.2, WOOD)
    else:
        bot = (hF[0] + 4, 0.0)
        top = (hF[0] + (hF[0] - bot[0]) * 0.5, hF[1] - 30)
        _seg(ctx, bot, top, 3.2, WOOD)
        _ell(ctx, bot[0], bot[1] + 1, 3.6, 1.4, (0.25, 0.16, 0.08))
    _head(ctx, hc[0], hc[1], 11.0, skin, expr, mouth)
    _ell(ctx, hF[0], hF[1], 3.6, 3.6, skin, lw=1)
    ctx.restore()


def _bust(ctx, kit, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#795548"))
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    sash = hex2rgb(META["mau"])
    s = math.sin(TAU * ph)
    breath = 1.2 * s
    tilt = 0.8 * math.sin(TAU * ph + 0.6)          # đầu nghiêng nhẹ theo nhịp thở
    _shadow(ctx, 0, 92, 74, 0.22, dx=10)
    # cổ: tối phía phải, sáng phía trái
    _poly(ctx, [(-11, -36), (11, -36), (12, -14), (-12, -14)], shade(skin, 0.82), outline=False)
    _poly(ctx, [(-11, -36), (-2, -36), (-3, -14), (-12, -14)], shade(skin, 1.05), outline=False)
    # thân áo: vai tròn hơn, eo thu
    body = [(-70, 90), (-70, 26 + breath), (-64, 6), (-46, -10), (-16, -18), (16, -18), (46, -10),
            (64, 6), (70, 26 + breath), (70, 90)]
    _robe(ctx, body, cloth)
    # cổ áo V
    _poly(ctx, [(-30, -16), (0, 24), (30, -16), (20, -16), (0, 12), (-20, -16)], trim)
    # nếp áo chéo phía trước
    _seg(ctx, (-22, 30), (-34, 84), 2, shade(cloth, 0.7), outline=False)
    _seg(ctx, (22, 30), (34, 84), 2, shade(cloth, 0.7), outline=False)
    # dây lưng và nút thắt
    _seg(ctx, (-70, 56), (70, 56), 9, sash)
    _circle(ctx, 22, 56, 6, sash, lw=1.2)
    # hai cánh tay khoanh: ống tay trên và khuỷu tay tách biệt
    sleeve = shade(cloth, 0.94)
    _robe(ctx, [(-70, 30 + breath), (-12, 32 + breath), (-14, 50), (-68, 58)], sleeve, lw=1.6)
    _robe(ctx, [(68, 30 + breath), (12, 32 + breath), (14, 50), (66, 58)], sleeve, lw=1.6)
    _seg(ctx, (-58, 44), (-30, 48), 2, OUTLINE, outline=False)
    _seg(ctx, (56, 44), (28, 48), 2, OUTLINE, outline=False)
    _ell(ctx, -62, 52, 8, 6, skin, lw=1.2)
    _ell(ctx, 60, 52, 8, 6, skin, lw=1.2)
    _ell(ctx, -64, 50, 4, 3, shade(skin, 1.08), outline=False)  # sáng trên bàn tay
    ctx.save()
    ctx.translate(0, -54 + breath); ctx.rotate(math.radians(tilt))
    _head(ctx, 0.0, 0.0, 30.0, skin, expr, mouth)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    if expr not in BROWS:
        expr = "neutral"
    if mouth not in MOUTHS:
        mouth = "X"
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
