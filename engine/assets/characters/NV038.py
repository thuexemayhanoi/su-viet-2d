# -*- coding: utf-8 -*-
"""NV038 Phùng Hải (Việt, khởi nghĩa, thế kỷ 8) – nhân vật cutout vẽ bằng cairo.
Vạm vỡ, trẻ hơn; khăn đen, áo vải thô, cầm giáo. Mặt có mắt, lông mày, mũi, miệng,
khẩu hình tiếng Việt theo viseme. Gốc full: điểm chạm đất; gốc bust: giữa ngực."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade,
                        OUTLINE, pose, _weapon)

META = {"id": "NV038", "ten": "Phùng Hải", "height": 1.0}

TAU = math.tau
SASH = hex2rgb("#873600")          # màu nhận diện của nhân vật (đai lưng, cổ tay, dải khăn)
HAIR = (0.12, 0.10, 0.09)           # khăn đen, tóc đen
EYE_W = (0.97, 0.95, 0.90)
LIP = (0.45, 0.14, 0.12)
TEETH = (0.95, 0.93, 0.85)
TONGUE = (0.72, 0.36, 0.30)

# biểu cảm -> độ cong khóe miệng (dương = cười), độ mở mắt, lông mày (trong, ngoài)
CORNER = {"neutral": 0.0, "angry": -0.5, "determined": 0.0, "sad": -0.9,
          "shout": -0.3, "smile": 0.9, "fear": -0.4}
EYE_RY = {"neutral": 1.05, "angry": 0.55, "determined": 0.6, "sad": 0.8,
          "shout": 1.5, "smile": 0.45, "fear": 1.6}
BROW = {"neutral": (-5.0, -5.6), "angry": (-3.4, -6.4), "determined": (-4.8, -4.8),
        "sad": (-6.0, -4.6), "shout": (-5.8, -6.6), "smile": (-5.0, -5.6),
        "fear": (-5.9, -6.8)}
VISEMES = ("A", "E", "I", "O", "U", "F")


def _rgba(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, lw=0.0):
    """Ellipse tô màu, viền mảnh nếu lw > 0."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _rgba(ctx, rgb)
    if lw > 0:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _rgba(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _face(ctx, skin, expr, mouth):
    """Mặt trong hệ tọa độ đầu: tâm (0, 0), bán kính 9.5, mặt hướng về x dương."""
    sk_dark = shade(skin, 0.82)
    # tóc sau gáy
    _poly(ctx, [(-8.8, -1.5), (-7.8, -7.8), (-2.5, -9.4), (-9.0, 4.0)], HAIR, outline=False)
    _circle(ctx, 0, 0, 9.5, skin, lw=1.6)
    _ell(ctx, -1.6, 0.6, 2.0, 2.6, sk_dark, lw=1.0)           # tai
    # khăn đen (headwrap): dải phủ trán, viền cam-nâu, đuôi khăn bay về sau
    _seg(ctx, (-8.0, -6.0), (-15.5, -1.0), 3.4, HAIR)
    _poly(ctx, [(-9.8, -4.5), (-9.5, -8.6), (-5.0, -11.6), (4.0, -11.8),
                (9.8, -7.0), (9.6, -5.8), (4.0, -8.5), (-5.0, -8.3), (-8.4, -3.6)], HAIR, lw=1.4)
    _seg(ctx, (-8.0, -4.0), (8.6, -6.4), 1.2, SASH, outline=False)
    # lông mày
    yi, yo = BROW.get(expr, BROW["neutral"])
    _seg(ctx, (1.4, yi), (6.4, yo), 1.3 if expr != "determined" else 1.8, HAIR, outline=False)
    # mắt
    ry = EYE_RY.get(expr, 1.0)
    if expr == "smile":
        _seg(ctx, (2.3, -1.9), (5.4, -2.2), 0.9, HAIR, outline=False)
    else:
        _ell(ctx, 3.8, -1.9, 1.9, ry, EYE_W, lw=0.5)
        _ell(ctx, 4.3, -1.9, 0.85, min(0.85, ry), HAIR)
    # mũi
    _poly(ctx, [(6.6, -1.2), (8.3, 1.6), (6.4, 1.9)], sk_dark, lw=0.9)
    # miệng
    mx, my = 5.6, 4.4
    if mouth in VISEMES:
        _viseme(ctx, mouth, mx, my)
    elif expr in ("shout", "fear"):
        ry_m = 2.9 if expr == "shout" else 1.8
        _ell(ctx, mx + 0.3, my, 2.3, ry_m, LIP, lw=0.8)
        _ell(ctx, mx + 0.5, my + ry_m * 0.5, 1.3, 0.8, TONGUE)
    else:
        c = CORNER.get(expr, 0.0)
        ctx.move_to(4.2, my - c)
        ctx.curve_to(4.9, my + 1.6 * c, 6.4, my + 1.6 * c, 7.2, my - c)
        ctx.set_line_width(0.9)
        _rgba(ctx, HAIR)
        ctx.stroke()


def _viseme(ctx, v, mx, my):
    """Khẩu hình tiếng Việt: X ngậm (m, b, p) xử lý ở _face; các nhóm còn lại tại đây."""
    if v == "A":      # a, ă, â: há rộng
        _ell(ctx, mx, my, 2.3, 2.9, LIP, lw=0.8)
        _ell(ctx, mx + 0.6, my + 1.3, 1.3, 0.7, TONGUE)
    elif v == "E":    # e, ê: mở vừa, bẹt
        _ell(ctx, mx + 0.2, my, 2.8, 1.6, LIP, lw=0.8)
    elif v == "I":    # i, y: khe hẹp, kéo ngang
        _ell(ctx, mx + 0.6, my, 2.5, 0.8, LIP, lw=0.7)
    elif v == "O":    # o, ô, ơ: tròn
        _ell(ctx, mx, my, 1.7, 2.0, LIP, lw=0.8)
    elif v == "U":    # u, ư: chúm môi, đẩy ra
        _ell(ctx, mx + 1.3, my, 1.3, 1.2, LIP, lw=0.8)
        _ell(ctx, mx + 2.6, my, 0.5, 0.5, shade(LIP, 0.8))
    elif v == "F":    # ph, v: răng trên chạm môi dưới
        _poly(ctx, [(4.6, my - 1.0), (7.3, my - 1.0), (7.3, my - 0.1), (4.6, my - 0.1)],
              TEETH, outline=False)
        _ell(ctx, mx + 0.4, my + 1.0, 2.2, 0.8, LIP, lw=0.6)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    kit = kit or {}
    bust = view == "bust"
    if expr not in CORNER:
        expr = "neutral"
    cloth = hex2rgb(kit.get("mau_ao", "#4E342E"))
    armor = hex2rgb(kit.get("mau_giap", "#3E2723"))
    trim = hex2rgb(kit.get("mau_vien", "#FF7043"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    pants = shade(cloth, 0.6)

    p = pose("idle" if bust else anim, ph % 1.0, "thrust")
    ctx.save()
    if bust:
        ctx.scale(3.0, 3.0)
        ctx.translate(0, 70)          # gốc = giữa ngực (full (0,-70))
    else:
        h = META["height"]
        ctx.scale(h, h)
        # bóng đổ dưới chân (ánh sáng từ trên trái)
        ctx.save()
        ctx.translate(2, 0)
        ctx.scale(46, 7)
        ctx.arc(0, 0, 1, 0, TAU)
        ctx.restore()
        _rgba(ctx, (0.0, 0.0, 0.0), 0.28)
        ctx.fill()

    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))

    lean = p["lean"]
    hip = (0.0, -50.0 - p["bob"])
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    nv = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)

    def P(b, o):
        return (b[0] + o * nv[0], b[1] + o * nv[1])

    def leg(lg, col):
        k = _pt(hip, lg[0], 27)
        f = _pt(k, lg[0] - lg[1], 25)
        _seg(ctx, (hip[0] - 2, hip[1]), k, 12, col)        # đùi
        _seg(ctx, k, f, 10, col)                          # cẳng
        _poly(ctx, [(f[0] - 4, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 4, f[1] + 3)],
              (0.15, 0.10, 0.07), lw=1)

    def arm(a, col, w):
        e = _pt(sh, a[0], 16)
        hd = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, w + 2, col)                      # cánh tay vạm vỡ
        _seg(ctx, e, hd, w, col)
        _seg(ctx, _pt(e, a[0] + a[1], 11), _pt(e, a[0] + a[1], 14), w + 2.5, SASH, outline=False)  # cổ tay
        _circle(ctx, hd[0], hd[1], 3.8, skin, lw=1.2)
        return hd, a[0] + a[1]

    # chân xa và tay xa + giáo (sau thân)
    if not bust:
        leg(p["legB"], shade(pants, 0.85))
    hB, aB = arm(p["armB"], shade(cloth, 0.8), 9)
    if not bust:
        _weapon(ctx, "spear", hB, aB, kit, p["flash"], ph)

    # thân vạm vỡ: vai rộng, ngực dày
    torso = [P(hip, -12), P(hip, 12), P(mid, 15), P(sh, 16), P(sh, -15)]
    _poly(ctx, torso, cloth, lw=2.2)
    _poly(ctx, [P(mid, 4), P(mid, 15), P(sh, 16), P(sh, 3)], shade(cloth, 0.8), outline=False)  # bóng phải
    _seg(ctx, P(sh, -10), P(hip, 9), 3.2, armor, outline=False)     # dây đai giáp da
    _seg(ctx, P(sh, -15), P(sh, 15), 2.4, trim, outline=False)      # viền cổ áo
    _seg(ctx, P((hip[0], hip[1] - 2), -13), P((hip[0], hip[1] - 2), 13), 5.5, SASH)  # đai lưng

    if not bust:
        leg(p["legF"], pants)

    # cổ và đầu
    _seg(ctx, sh, head, 7, shade(skin, 0.85), outline=False)
    ctx.save()
    ctx.translate(head[0], head[1])
    _face(ctx, skin, expr, mouth)
    ctx.restore()

    # tay gần
    hF, aF = arm(p["armF"], cloth, 8.5)
    ctx.restore()
