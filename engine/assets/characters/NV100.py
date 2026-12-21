# -*- coding: utf-8 -*-
"""NV100 - Dã Tượng: tướng luyện voi nhà Trần (1288), vạm vỡ, đi cạnh voi.
Vẽ bằng cairo theo phong cách cắt giấy 2D. Chỉ dùng math và engine.rig."""
import math
from engine.rig import ear, _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose, _helmet, show_text_upright

META = {"id": "NV100", "ten": "Dã Tượng", "height": 1.0}

TAU = math.tau
BEARD = hex2rgb("#6E2C00")
EYE_DARK = (0.08, 0.05, 0.04)
MOUTH_IN = (0.22, 0.08, 0.06)
LIP = (0.55, 0.24, 0.18)
TEETH = (0.95, 0.93, 0.85)
SCLERA = (0.97, 0.95, 0.90)
IRON = (0.72, 0.72, 0.75)
WOOD = (0.42, 0.28, 0.16)
LIGHT = (-0.6, -0.8)


def _sgn(v):
    return 1.0 if v >= 0 else -1.0


HEAD_PTS = []
for _i in range(28):
    _t = TAU * _i / 28
    _c_, _s_ = math.cos(_t), math.sin(_t)
    HEAD_PTS.append((10.0 * _sgn(_c_) * abs(_c_) ** 0.75, 10.0 * _sgn(_s_) * abs(_s_) ** 0.85))

EXPR = {
    "neutral":    dict(brow=0.0, lift=0.0, eye=1.0, corner=0.0, wrinkle=0),
    "angry":      dict(brow=4.0, lift=-0.5, eye=0.6, corner=-2.0, wrinkle=1),
    "determined": dict(brow=2.2, lift=-0.6, eye=0.75, corner=-0.8, wrinkle=0),
    "sad":        dict(brow=-3.0, lift=0.8, eye=0.8, corner=-2.5, wrinkle=0),
    "shout":      dict(brow=2.8, lift=-1.2, eye=1.0, corner=-0.5, wrinkle=1),
    "smile":      dict(brow=-0.6, lift=0.0, eye=0.55, corner=2.5, wrinkle=0),
    "fear":       dict(brow=-3.0, lift=-2.0, eye=1.5, corner=-1.0, wrinkle=0),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, cx, cy, rx, ry, rgb, outline=False, lw=1.5):
    ctx.save()
    ctx.translate(cx, cy)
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


def _ol_stroke(ctx, w, rgb):
    ctx.set_line_cap(1)
    ctx.set_line_width(w + 2.5)
    _c(ctx, OUTLINE)
    ctx.stroke_preserve()
    ctx.set_line_width(w)
    _c(ctx, rgb)
    ctx.stroke()


def _shadow(ctx, cx, cy, rx, ry):
    ctx.save()
    ctx.translate(cx + 6, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.05, 0.03, 0.02, 0.32)
    ctx.fill()


def _mouth(ctx, key, corner, shout):
    """Khẩu hình tiếng Việt: X (m,b,p) A E I O U F. Đặt giữa mặt, dưới ria, trên râu."""
    x, y = 3.8, 7.0 - corner * 0.25
    s = 1.0 if shout else 0.0
    if key == "A":
        _ell(ctx, x, y, 2.9 + 0.4 * s, 3.1 + 1.0 * s, LIP, True, 0.9)
        _ell(ctx, x, y + 0.3, 2.2 + 0.3 * s, 2.5 + 0.9 * s, MOUTH_IN)
        _ell(ctx, x, y + 1.6 + s, 1.3, 0.9, (0.75, 0.3, 0.3))
    elif key == "E":
        _ell(ctx, x, y, 3.6, 1.9 + 0.4 * s, MOUTH_IN, True, 0.9)
        _poly(ctx, [(x - 3.0, y - 1.5), (x + 3.0, y - 1.5), (x + 3.0, y - 0.3), (x - 3.0, y - 0.3)], TEETH, outline=False)
    elif key == "I":
        _ell(ctx, x, y, 3.8, 1.1, MOUTH_IN, True, 0.9)
        _seg(ctx, (x - 3.0, y - 0.5), (x + 3.0, y - 0.5), 0.9, TEETH, outline=False)
    elif key == "O":
        _ell(ctx, x, y, 2.8, 3.0 + 0.4 * s, LIP, True, 0.9)
        _ell(ctx, x, y, 1.9, 2.2 + 0.4 * s, MOUTH_IN)
    elif key == "U":
        _ell(ctx, x + 0.5, y, 1.9, 1.7, LIP, True, 0.9)
        _ell(ctx, x + 0.5, y, 0.9, 0.8, MOUTH_IN)
    elif key == "F":
        _ell(ctx, x, y + 0.6, 3.0, 1.3, LIP, True, 0.9)
        _poly(ctx, [(x - 2.8, y - 1.8), (x + 2.8, y - 1.8), (x + 2.8, y - 0.2), (x - 2.8, y - 0.2)],
              TEETH, lw=0.7)
    else:  # X: ngậm môi
        _seg(ctx, (x - 3.2, y - corner * 0.3), (x + 3.2, y + corner * 0.3), 2.2, OUTLINE, outline=False)
        _seg(ctx, (x - 3.0, y - corner * 0.3), (x + 3.0, y + corner * 0.3), 1.3, LIP, outline=False)


def _face(ctx, kit, expr, mouth):
    """Đầu quanh gốc (0,0), bán kính ~10, mặt quay sang phải, ánh sáng trên-trái."""
    e = EXPR.get(expr, EXPR["neutral"])
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    skin_dark = shade(skin, 0.78)
    ctx.save()
    ctx.translate(0, -5)
    _helmet(ctx, kit.get("mu", "none"), 0, 0, kit)
    ctx.restore()
    _poly(ctx, HEAD_PTS, skin_dark, lw=2.0)
    ctx.save()
    ctx.translate(LIGHT[0] * -1.2, LIGHT[1] * -1.2)
    _poly(ctx, HEAD_PTS, skin, outline=False)
    ctx.restore()
    ear(ctx, -8.6, 1.4, 2.0, skin)
    _seg(ctx, (-5.5, -6.2), (-1.0, -8.2), 1.4, mix(skin, (1, 1, 1), 0.35), outline=False)
    # bóng nón đổ xuống trán
    _seg(ctx, (-8.0, -7.0), (7.0, -7.4), 1.6, shade(skin, 0.6), outline=False)

    yb = -4.6 + e["lift"]
    b = e["brow"] * 0.6
    # 21/12 (báo cáo P31-S05): hai mắt tròn viền đậm sát nhau trông như đeo kính, hai mày dính thành một vệt.
    # Nay mắt hạnh nhân dẹt hơn, viền mảnh, hai mắt cách xa hơn; hai mày ngắn tách rời.
    for xc in (-4.2, 2.8):
        _seg(ctx, (xc - 2.3, yb - b), (xc + 2.1, yb + b), 2.0, BEARD, outline=False)

    for xc in (-4.2, 2.8):
        if expr == "fear":
            _ell(ctx, xc, -1.6, 2.2, 2.0, SCLERA, True, 0.5)
            _circle(ctx, xc + 0.5, -1.5, 1.1, EYE_DARK, outline=False)
        else:
            h = 1.55 * e["eye"]
            _ell(ctx, xc, -1.5, 2.2, h, SCLERA, True, 0.5)
            _ell(ctx, xc + 0.6, -1.5, 1.05, min(h, 1.15), EYE_DARK)
            _circle(ctx, xc + 0.95, -1.9, 0.32, (1, 1, 1), outline=False)
        if expr in ("sad", "angry", "determined"):
            _seg(ctx, (xc - 2.6, -3.5 + b * 0.5), (xc + 2.6, -3.5 - b * 0.5), 1.2, OUTLINE, outline=False)

    _seg(ctx, (3.6, -0.4), (5.8, 3.0), 1.7, skin_dark, outline=False)
    _seg(ctx, (5.8, 3.0), (4.2, 3.6), 1.2, shade(skin, 0.6), outline=False)
    if e["wrinkle"]:
        _seg(ctx, (6.2, 1.0), (7.0, 3.6), 0.9, shade(skin, 0.6), outline=False)
    if expr in ("angry", "shout"):
        _seg(ctx, (-1.0, -7.6), (2.5, -6.8), 1.0, shade(skin, 0.6), outline=False)

    # râu: tóc mai bên trái + râu cằm bên dưới miệng
    _poly(ctx, [(-8.0, 2.5), (-5.8, 8.0), (-1.0, 10.6), (4.0, 11.0), (6.6, 9.6),
                (5.0, 14.0), (0.0, 16.0), (-5.0, 14.0)], BEARD, lw=1.2)
    _poly(ctx, [(-1.0, 4.4), (7.4, 3.8), (7.0, 5.0), (-0.6, 5.6)], BEARD, lw=1.0)  # ria mép
    _mouth(ctx, mouth if mouth in "AEIOUFX" else "X", e["corner"], expr == "shout")


def _arm_pts(sh, a):
    e = _pt(sh, a[0], 16)
    h = _pt(e, a[0] + a[1], 15)
    return e, h


def _limb(ctx, p, q, w, col):
    _seg(ctx, p, q, w, col)
    # mặt tối bên dưới-phải và điểm sáng trên-trái
    _seg(ctx, (p[0] + w * 0.22, p[1] + w * 0.22), (q[0] + w * 0.22, q[1] + w * 0.22), w * 0.35,
         shade(col, 0.72), outline=False)
    _seg(ctx, (p[0] - w * 0.22, p[1] - w * 0.22), (q[0] - w * 0.22, q[1] - w * 0.22), w * 0.2,
         mix(col, (1, 1, 1), 0.25), outline=False)


def _arm_draw(ctx, sh, e, h, col, skin):
    _limb(ctx, sh, e, 9.5, col)
    _limb(ctx, e, h, 8.5, col)
    _circle(ctx, h[0], h[1], 3.6, skin, lw=1.2)


def _full(ctx, kit, anim, ph, expr, mouth):
    p = pose(anim, ph, "slash")
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    pants = shade(cloth, 0.6)
    _shadow(ctx, 0, 0, 42, 6)
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"]) if not p["sit"] else (0, -28)
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 32)
    head = _pt(sh, 180 + lean, 16)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, col):
        if p["sit"]:
            k = (hip[0] + 22, hip[1]); f = (hip[0] + 28, hip[1] + 22)
        else:
            k = _pt(hip, lg[0], 26)
            f = _pt(k, lg[0] - lg[1], 25)
        _limb(ctx, hip, k, 12, col)
        _limb(ctx, k, f, 10, col)
        _poly(ctx, [(f[0] - 4, f[1] - 3), (f[0] + 10, f[1] - 2), (f[0] + 10, f[1] + 3), (f[0] - 4, f[1] + 3)],
              (0.15, 0.10, 0.07), lw=1)

    eB, hB = _arm_pts(sh, p["armB"])
    eF, hF = _arm_pts(sh, p["armF"])
    _arm_draw(ctx, sh, eB, hB, shade(cloth, 0.7), skin)

    # câu liêm: sào đi qua hai bàn tay; khi hai tay gần nhau thì dựng gần thẳng đứng
    dx, dy = hF[0] - hB[0], hF[1] - hB[1]
    dl = math.hypot(dx, dy)
    if dl < 14:
        d = (0.08, -1.0)
    else:
        d = (dx / dl, dy / dl)
        if d[0] * 1.0 + d[1] * -0.3 < 0:
            d = (-d[0], -d[1])
        if dl < 26:
            t = (dl - 14) / 12.0
            vx, vy = d[0] * t + 0.08 * (1 - t), d[1] * t - 1.0 * (1 - t)
            vl = math.hypot(vx, vy) or 1.0
            d = (vx / vl, vy / vl)
    butt = (hB[0] - d[0] * 18, hB[1] - d[1] * 18)
    top = (hB[0] + d[0] * 125, hB[1] + d[1] * 125)
    _seg(ctx, butt, top, 3.4, WOOD)
    _seg(ctx, (butt[0] - 1, butt[1] - 1), (top[0] - 1, top[1] - 1), 1.0, mix(WOOD, (1, 1, 1), 0.3), outline=False)
    ang = math.atan2(d[1], d[0])
    ctx.save()
    ctx.translate(*top)
    ctx.rotate(ang + math.pi / 2)
    ctx.new_path()
    ctx.move_to(0, 0)
    ctx.arc_negative(9, 4, 9, math.pi, 0.0)
    _ol_stroke(ctx, 3.0, IRON)
    _poly(ctx, [(9, 4), (12, 1), (8, 8)], IRON, lw=1.0)
    ctx.restore()

    leg(p["legB"], shade(pants, 0.7))
    hm = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    torso = [(hip[0] - 13 * n[0], hip[1] - 13 * n[1]), (hip[0] + 13 * n[0], hip[1] + 13 * n[1]),
             (sh[0] + 12 * n[0], sh[1] + 12 * n[1]), (sh[0] - 12 * n[0], sh[1] - 12 * n[1])]
    _poly(ctx, torso, cloth)
    _poly(ctx, [(hip[0] + 6 * n[0], hip[1] + 6 * n[1]), (hip[0] + 13 * n[0], hip[1] + 13 * n[1]),
                (sh[0] + 12 * n[0], sh[1] + 12 * n[1]), (sh[0] + 4 * n[0], sh[1] + 4 * n[1])],
          shade(cloth, 0.6), outline=False)
    vest = [(hm[0] - 11 * n[0] - 4 * n[1], hm[1] - 11 * n[1] + 4 * n[0]),
            (hm[0] + 11 * n[0] - 4 * n[1], hm[1] + 11 * n[1] + 4 * n[0]),
            (sh[0] + 11 * n[0] + 2 * n[1], sh[1] + 11 * n[1]), (sh[0] - 11 * n[0], sh[1] - 11 * n[1])]
    _poly(ctx, vest, armor, lw=1.5)
    _poly(ctx, [mix(vest[0], vest[1], 0.62), vest[1], vest[2], mix(vest[3], vest[2], 0.62)],
          shade(armor, 0.7), outline=False)
    for i in range(1, 3):
        t = i / 3
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1, shade(armor, 0.6), outline=False)
    _seg(ctx, (hip[0] - 13, hip[1] - 3), (hip[0] + 13, hip[1] - 3), 4.5, BEARD, outline=False)
    _poly(ctx, [(hip[0] - 13, hip[1] - 2), (hip[0] + 13, hip[1] - 2), (hip[0] + 17, hip[1] + 16),
                (hip[0] - 17, hip[1] + 16)], shade(cloth, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 13, hip[1] + 14), (hip[0] + 17, hip[1] + 14), 2.5, trim, outline=False)
    leg(p["legF"], pants)
    ctx.save()
    ctx.translate(*head)
    _face(ctx, kit, expr, mouth)
    ctx.restore()
    _arm_draw(ctx, sh, eF, hF, cloth, skin)
    dx, dy = eF[0] - sh[0], eF[1] - sh[1]
    L = math.hypot(dx, dy) or 1.0
    ux, uy = dx / L, dy / L
    m = ((sh[0] + eF[0]) / 2, (sh[1] + eF[1]) / 2)
    band = [(m[0] - 7 * ux + 3 * uy, m[1] - 7 * uy - 3 * ux), (m[0] + 7 * ux + 3 * uy, m[1] + 7 * uy - 3 * ux),
            (m[0] + 7 * ux - 3 * uy, m[1] + 7 * uy + 3 * ux), (m[0] - 7 * ux - 3 * uy, m[1] - 7 * uy + 3 * ux)]
    _poly(ctx, band, trim, lw=0.8)
    ctx.save()
    ctx.translate(m[0], m[1])
    ctx.rotate(math.atan2(uy, ux))
    ctx.select_font_face("Noto Serif CJK SC", 0, 1)
    ctx.set_font_size(4.0)
    ext_ = ctx.text_extents("殺韃")
    ctx.move_to(-ext_.width / 2, 1.5)
    _c(ctx, (0.45, 0.08, 0.05))
    show_text_upright(ctx, "殺韃")
    ctx.restore()
    _circle(ctx, hF[0], hF[1], 3.6, skin, lw=1.2)


def _bust(ctx, kit, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    ctx.save()
    ctx.scale(2.4, 2.4)
    _shadow(ctx, 0, 9, 16, 2.2)
    _poly(ctx, [(-15, 9), (15, 9), (14, -2), (10, -8), (-10, -8), (-14, -2)], cloth)
    _poly(ctx, [(4, 9), (15, 9), (14, -2), (6, -2)], shade(cloth, 0.6), outline=False)
    _poly(ctx, [(-10, 6), (10, 6), (9, -5), (-9, -5)], armor, lw=1.5)
    _poly(ctx, [(3, 6), (10, 6), (9, -5), (4, -5)], shade(armor, 0.6), outline=False)
    _seg(ctx, (-12, 7), (12, 7), 4, BEARD, outline=False)
    if expr in ("shout", "angry", "determined"):
        e, h = (22, -8), (21, -22)
    else:
        e, h = (17, 4), (16, 12)
    _limb(ctx, (12, -3), e, 6.5, cloth)
    _limb(ctx, e, h, 5.5, cloth)
    _circle(ctx, h[0], h[1], 3.6, skin, lw=1.2)
    ctx.save()
    ctx.translate(0, -15)
    _face(ctx, kit, expr, mouth)
    ctx.restore()
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân (gốc tại chân). view="bust": cận cảnh nửa người.
    anim: idle | walk | run | attack | die | dead. expr: neutral | angry | determined |
    sad | shout | smile | fear. mouth: X | A | E | I | O | U | F."""
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
