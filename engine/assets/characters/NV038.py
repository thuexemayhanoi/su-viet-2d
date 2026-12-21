# -*- coding: utf-8 -*-
"""NV038 Phùng Hải (Việt, khởi nghĩa, thế kỷ 8) – nhân vật cutout vẽ bằng cairo.
Vạm vỡ, trẻ hơn; khăn đen, áo vải thô giao lĩnh, cầm giáo. Mặt có mắt, lông mày, mũi, miệng,
khẩu hình tiếng Việt theo viseme. Ánh sáng từ trên trái: mặt sáng ở trái, bóng ở phải.
Gốc full: điểm chạm đất; gốc bust: giữa ngực."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade,
                        OUTLINE, pose, _weapon)

_ARMED = [True]     # draw(..., armed=False): cảnh trong nhà / đời thường → cất vũ khí


def _weapon_if(*args, **kw):
    if _ARMED[0]:
        return _weapon(*args, **kw)

META = {"id": "NV038", "ten": "Phùng Hải", "height": 1.0}

TAU = math.tau
SASH = hex2rgb("#873600")
HAIR = (0.12, 0.10, 0.09)
EYE_W = (0.97, 0.95, 0.90)
LIP = (0.45, 0.14, 0.12)
TEETH = (0.95, 0.93, 0.85)
TONGUE = (0.72, 0.36, 0.30)

CORNER = {"neutral": 0.0, "angry": -0.5, "determined": 0.0, "sad": -0.9,
          "shout": -0.3, "smile": 0.9, "fear": -0.4}
EYE_RY = {"neutral": 1.05, "angry": 0.55, "determined": 0.6, "sad": 0.8,
          "shout": 1.5, "smile": 0.45, "fear": 1.6}
BROW = {"neutral": (-5.0, -5.6), "angry": (-2.4, -6.6), "determined": (-4.8, -4.8),
        "sad": (-6.4, -4.2), "shout": (-6.0, -6.8), "smile": (-5.0, -5.6),
        "fear": (-6.2, -7.4)}
VISEMES = ("A", "E", "I", "O", "U", "F")


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _rgba(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, lw=0.0, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _rgba(ctx, rgb, a)
    if lw > 0:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _rgba(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _face(ctx, skin, expr, mouth):
    """Mặt trong hệ tọa độ đầu: tâm (0, 0), bán kính 9.5, mặt hướng về x dương."""
    sk_dark = shade(skin, 0.80)
    sk_lit = _mix(skin, (1, 1, 1), 0.18)
    _poly(ctx, [(-8.8, -1.5), (-7.8, -7.8), (-2.5, -9.4), (-9.0, 4.0)], HAIR, outline=False)
    _circle(ctx, 0, 0, 9.5, skin, lw=1.6)
    _ell(ctx, -2.5, -3.5, 4.0, 3.0, sk_lit)
    _ell(ctx, 6.0, 4.5, 3.2, 2.2, sk_dark)
    _ell(ctx, -5.4, 0.4, 1.8, 2.4, sk_dark, lw=1.0)           # tai: sau má (giữa mặt trông như con mắt thứ hai, 21/12)
    _poly(ctx, [(-9.2, -2.0), (-14.0, -6.0), (-18.5, -4.0), (-17.2, 1.5), (-10.0, -0.5)], HAIR, lw=1.2)
    _seg(ctx, (-15.0, -4.4), (-17.5, -1.0), 0.8, (0.32, 0.28, 0.25), outline=False)
    _poly(ctx, [(-9.8, -4.5), (-9.5, -8.6), (-5.0, -11.6), (4.0, -11.8),
                (9.8, -7.0), (9.6, -5.8), (4.0, -8.5), (-5.0, -8.3), (-8.4, -3.6)], HAIR, lw=1.4)
    _seg(ctx, (-8.0, -4.0), (8.6, -6.4), 1.3, SASH, outline=False)
    yi, yo = BROW.get(expr, BROW["neutral"])
    _seg(ctx, (1.4, yi), (6.6, yo), 1.5 if expr != "determined" else 2.0, HAIR, outline=False)
    ry = EYE_RY.get(expr, 1.0)
    if expr == "smile":
        _seg(ctx, (2.3, -1.9), (5.4, -2.4), 1.0, HAIR, outline=False)
    else:
        _ell(ctx, 3.8, -1.9, 1.9, ry, EYE_W, lw=0.5)
        _ell(ctx, 4.3, -1.9, 0.9, min(0.9, ry), HAIR)
        _circle(ctx, 3.5, -2.7, 0.35, EYE_W, outline=False)
        if expr in ("angry", "determined"):
            _seg(ctx, (1.9, -3.2), (5.8, -2.6), 1.1, HAIR, outline=False)
    _poly(ctx, [(6.4, -1.4), (8.4, 1.6), (6.2, 2.0)], sk_dark, lw=0.9)
    _seg(ctx, (6.6, 2.0), (7.8, 2.0), 0.7, OUTLINE, outline=False)
    mx, my = 5.6, 4.6
    if mouth in VISEMES:
        _viseme(ctx, mouth, mx, my)
    elif expr in ("shout", "fear"):
        ry_m = 2.9 if expr == "shout" else 1.9
        _ell(ctx, mx + 0.3, my, 2.3, ry_m, LIP, lw=0.8)
        _ell(ctx, mx + 0.5, my + ry_m * 0.5, 1.3, 0.8, TONGUE)
    else:
        c = CORNER.get(expr, 0.0)
        ctx.move_to(4.2, my - c)
        ctx.curve_to(4.9, my + 1.6 * c, 6.4, my + 1.6 * c, 7.4, my - c)
        ctx.set_line_width(1.1)
        _rgba(ctx, HAIR)
        ctx.stroke()


def _viseme(ctx, v, mx, my):
    """Khẩu hình tiếng Việt."""
    if v == "A":
        _ell(ctx, mx, my, 2.7, 3.3, LIP, lw=0.9)
        _ell(ctx, mx + 0.6, my + 1.5, 1.6, 0.9, TONGUE)
    elif v == "E":
        _ell(ctx, mx + 0.2, my, 3.2, 1.9, LIP, lw=0.9)
    elif v == "I":
        _ell(ctx, mx + 0.6, my, 3.0, 0.9, LIP, lw=0.8)
    elif v == "O":
        _ell(ctx, mx, my, 2.0, 2.5, LIP, lw=0.9)
    elif v == "U":
        _ell(ctx, mx + 1.4, my, 1.6, 1.5, LIP, lw=0.9)
        _ell(ctx, mx + 3.0, my, 0.6, 0.6, shade(LIP, 0.8))
    elif v == "F":
        _poly(ctx, [(4.4, my - 1.2), (7.6, my - 1.2), (7.6, my - 0.1), (4.4, my - 0.1)],
              TEETH, outline=False)
        _ell(ctx, mx + 0.4, my + 1.1, 2.6, 0.9, LIP, lw=0.7)


def _bust_body(ctx, cloth, armor, trim, skin, expr, mouth, ph):
    """Nửa người trên: vai, cổ, áo giao lĩnh, hai tay áo buông hai bên. Gốc: giữa ngực (đã dịch)."""
    dy = 0.6 * math.sin(TAU * ph)
    lit = _mix(cloth, (1, 1, 1), 0.16)
    dark = shade(cloth, 0.72)
    sk_dark = shade(skin, 0.80)

    def sleeve(s, col, edge):
        pts = [(s * 14, -79 + dy), (s * 22, -75 + dy), (s * 25.5, -46), (s * 15, -43)]
        _poly(ctx, pts, col, lw=2.0)
        _poly(ctx, [(s * 14, -79 + dy), (s * 18, -77 + dy), (s * 20, -45), (s * 15, -43)], edge, outline=False)
        _seg(ctx, (s * 20, -71 + dy), (s * 21, -54), 0.9, shade(col, 0.6), outline=False)   # nếp tay áo
        _poly(ctx, [(s * 15, -48), (s * 25.5, -50), (s * 25.5, -44.5), (s * 15, -42.5)], SASH, lw=1.4)  # cổ tay
        _circle(ctx, s * 20.5, -39, 4.2, skin if s < 0 else sk_dark, lw=1.4)
        _seg(ctx, (s * 18.5, -37.5), (s * 22.5, -37), 1.0, shade(skin, 0.7), outline=False)
    sleeve(-1, lit if False else cloth, lit)
    sleeve(1, dark, shade(dark, 0.9))
    # thân
    body = [(-8, -83 + dy), (-17, -80 + dy), (-19.5, -72 + dy), (-16, -40),
            (16, -40), (19.5, -72 + dy), (17, -80 + dy), (8, -83 + dy)]
    _poly(ctx, body, cloth, lw=2.2)
    _poly(ctx, [(-8, -83 + dy), (-17, -80 + dy), (-19.5, -72 + dy), (-16, -40), (-3, -40), (-2, -70)], lit, outline=False)
    _poly(ctx, [(8, -83 + dy), (17, -80 + dy), (19.5, -72 + dy), (16, -40), (5, -40), (4, -70)], dark, outline=False)
    _ell(ctx, -16.5, -74 + dy, 5.5, 4.5, lit, lw=1.4)       # vai sáng bên trái
    _ell(ctx, 16.5, -74 + dy, 5.5, 4.5, dark, lw=1.4)
    # cổ + tam giác da ngực
    _seg(ctx, (0.5, -82 + dy), (1.0, -90 + dy), 8, sk_dark)
    _poly(ctx, [(-5.5, -83 + dy), (5.5, -83 + dy), (0, -62 + dy * 0.5)], shade(skin, 0.88), lw=1.2)
    # hai vạt giao lĩnh: vạt trái đè lên, viền cam
    _poly(ctx, [(5.5, -83 + dy), (9.5, -81 + dy), (-1, -46), (-5, -48)], dark, lw=1.6)
    _poly(ctx, [(-5.5, -83 + dy), (-9.5, -81 + dy), (3, -46), (7, -48)], lit, lw=1.6)
    _seg(ctx, (-5.2, -82 + dy), (5.6, -50), 1.2, trim, outline=False)
    _seg(ctx, (-3, -80 + dy), (-1, -76 + dy), 1.0, shade(armor, 1.3), outline=False)
    # bóng cằm đổ xuống cổ áo
    _ell(ctx, 3.0, -80 + dy, 7.0, 2.6, (0, 0, 0), a=0.22)
    # đai lưng
    _poly(ctx, [(-16.5, -46), (16.5, -46), (16.5, -40), (-16.5, -40)], SASH, lw=1.8)
    _seg(ctx, (-16, -45), (16, -45), 1.0, _mix(SASH, (1, 1, 1), 0.3), outline=False)
    _poly(ctx, [(-3, -46), (3, -46), (3, -40), (-3, -40)], armor, lw=1.2)
    # đầu
    ctx.save()
    ctx.translate(1.0, -92 + dy)
    _face(ctx, skin, expr, mouth)
    ctx.restore()


def _draw_impl(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    kit = kit or {}
    bust = view == "bust"
    if expr not in CORNER:
        expr = "neutral"
    cloth = hex2rgb(kit.get("mau_ao", "#4E342E"))
    armor = hex2rgb(kit.get("mau_giap", "#3E2723"))
    trim = hex2rgb(kit.get("mau_vien", "#FF7043"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))

    if bust:
        ctx.save()
        ctx.scale(3.0, 3.0)
        ctx.translate(0, 70)
        _bust_body(ctx, cloth, armor, trim, skin, expr, mouth, ph % 1.0)
        ctx.restore()
        return

    pants = shade(cloth, 0.6)
    cloth_lit = _mix(cloth, (1, 1, 1), 0.16)
    cloth_dark = shade(cloth, 0.78)
    p = pose(anim, ph % 1.0, "thrust")
    ctx.save()
    h = META["height"]
    ctx.scale(h, h)
    ctx.save()
    ctx.translate(8, 0)
    ctx.scale(46, 7)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _rgba(ctx, (0.0, 0.0, 0.0), 0.30)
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
        _seg(ctx, (hip[0] - 2, hip[1]), k, 12, col)
        _seg(ctx, k, f, 10, col)
        _poly(ctx, [(f[0] - 5, f[1] - 3), (f[0] + 10, f[1] - 2), (f[0] + 10, f[1] + 3), (f[0] - 5, f[1] + 3)],
              (0.15, 0.10, 0.07), lw=1)
        _seg(ctx, (f[0] - 3, f[1] - 2), (f[0] + 6, f[1] - 1.5), 1.0, (0.35, 0.28, 0.22), outline=False)

    def arm(a, col, w):
        e = _pt(sh, a[0], 16)
        hd = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, w + 2, col)
        _seg(ctx, e, hd, w, col)
        _seg(ctx, _pt(e, a[0] + a[1], 11), _pt(e, a[0] + a[1], 14), w + 2.5, SASH, outline=False)
        _circle(ctx, hd[0], hd[1], 3.8, skin, lw=1.2)
        _seg(ctx, (hd[0] - 1.5, hd[1] + 1.5), (hd[0] + 2.5, hd[1] + 2.5), 1.4, shade(skin, 0.85), outline=False)
        return hd, a[0] + a[1]

    leg(p["legB"], shade(pants, 0.85))
    hB, aB = arm(p["armB"], shade(cloth, 0.72), 9)
    _weapon_if(ctx, "spear", hB, aB, kit, p["flash"], ph)

    torso = [P(hip, -12), P(hip, 12), P(mid, 15), P(sh, 16), P(sh, -15)]
    _poly(ctx, torso, cloth, lw=2.2)
    _poly(ctx, [P(mid, -13), P(mid, -4), P(sh, 2), P(sh, -14)], cloth_lit, outline=False)
    _poly(ctx, [P(mid, 4), P(mid, 15), P(sh, 16), P(sh, 3)], cloth_dark, outline=False)
    _ell(ctx, sh[0] - 2 * nv[0], sh[1] - 1, 6.5, 5.0, cloth, lw=1.6)
    _seg(ctx, P(sh, -10), P(hip, 9), 3.2, armor, outline=False)
    _seg(ctx, P(sh, -15), P(sh, 15), 2.4, trim, outline=False)
    _seg(ctx, P(sh, -2), P(mid, -1), 1.2, shade(cloth, 0.6), outline=False)
    _seg(ctx, P((hip[0], hip[1] - 2), -13), P((hip[0], hip[1] - 2), 13), 5.5, SASH)

    leg(p["legF"], pants)

    _seg(ctx, sh, head, 7, shade(skin, 0.85), outline=False)
    ctx.save()
    ctx.translate(head[0], head[1])
    _face(ctx, skin, expr, mouth)
    ctx.restore()

    arm(p["armF"], cloth, 8.5)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", armed=True):
    """như _draw_impl; armed=False: cất vũ khí (cảnh trong nhà, đời thường)."""
    _ARMED[0] = bool(armed)
    try:
        return _draw_impl(ctx, kit, anim, ph, view, expr, mouth)
    finally:
        _ARMED[0] = True
