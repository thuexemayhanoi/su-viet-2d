# -*- coding: utf-8 -*-
"""NV100 - Dã Tượng: tướng luyện voi nhà Trần (1288), vạm vỡ, đi cạnh voi.
Vẽ bằng cairo theo phong cách cắt giấy 2D. Chỉ dùng math và engine.rig."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose, _helmet

META = {"id": "NV100", "ten": "Dã Tượng", "height": 1.0}

TAU = math.tau
BEARD = hex2rgb("#6E2C00")
EYE_DARK = (0.08, 0.05, 0.04)
MOUTH_IN = (0.22, 0.08, 0.06)
LIP = (0.55, 0.24, 0.18)
TEETH = (0.95, 0.93, 0.85)
IRON = (0.72, 0.72, 0.75)
WOOD = (0.42, 0.28, 0.16)
LIGHT = (-0.6, -0.8)                # nguồn sáng trên-trái: bóng đổ lệch về phải-dưới


def _sgn(v):
    return 1.0 if v >= 0 else -1.0


HEAD_PTS = []
for _i in range(28):
    _t = TAU * _i / 28
    _c_, _s_ = math.cos(_t), math.sin(_t)
    HEAD_PTS.append((10.0 * _sgn(_c_) * abs(_c_) ** 0.75, 10.0 * _sgn(_s_) * abs(_s_) ** 0.85))

# brow = hạ đầu mày phía trong, lift = nâng mày, eye = độ mở mắt, corner = khóe miệng, wrinkle = nếp nhăn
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
    """Bóng đổ dưới chân, lệch theo nguồn sáng (về phải-dưới)."""
    ctx.save()
    ctx.translate(cx + 6, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.05, 0.03, 0.02, 0.32)
    ctx.fill()


def _mouth(ctx, key, corner, shout):
    """Khẩu hình tiếng Việt: X (m,b,p) A E I O U F. Đặt ở má phải, tách khỏi râu."""
    x, y = 5.2, 7.6 - corner * 0.25
    s = 1.0 if shout else 0.0
    if key == "A":
        _ell(ctx, x, y, 2.2 + 0.4 * s, 2.8 + 1.0 * s, LIP)
        _ell(ctx, x, y, 1.6 + 0.3 * s, 2.2 + 0.9 * s, MOUTH_IN)
    elif key == "E":
        _ell(ctx, x, y, 2.9, 1.6 + 0.4 * s, MOUTH_IN)
        _seg(ctx, (x - 2.9, y), (x + 2.9, y), 0.7, LIP, outline=False)
    elif key == "I":
        _ell(ctx, x, y, 3.2, 0.6, MOUTH_IN)
        _seg(ctx, (x - 3.2, y), (x + 3.2, y), 0.8, LIP, outline=False)
    elif key == "O":
        _ell(ctx, x, y, 2.3, 2.7 + 0.4 * s, LIP)
        _ell(ctx, x, y, 1.6, 2.0 + 0.4 * s, MOUTH_IN)
    elif key == "U":
        _ell(ctx, x + 0.5, y, 1.4, 1.2, LIP)
        _ell(ctx, x + 0.5, y, 0.7, 0.6, MOUTH_IN)
    elif key == "F":
        _poly(ctx, [(x - 2.4, y - 1.8), (x + 2.4, y - 1.8), (x + 2.4, y - 0.4), (x - 2.4, y - 0.4)],
              TEETH, outline=False)
        _ell(ctx, x, y + 0.6, 2.4, 1.0, LIP)
    else:  # X: ngậm môi m, b, p
        _seg(ctx, (x - 2.6, y - corner * 0.2), (x + 2.6, y + corner * 0.2), 1.8, LIP, outline=False)
        _ell(ctx, x, y + 0.7, 2.2, 0.6, LIP)


def _face(ctx, kit, expr, mouth):
    """Đầu quanh gốc (0,0), bán kính ~10, mặt quay sang phải, ánh sáng trên-trái."""
    e = EXPR.get(expr, EXPR["neutral"])
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    skin_dark = shade(skin, 0.78)
    # nón: đặt cao hơn để đáy nón nằm trên trán
    ctx.save()
    ctx.translate(0, -5)
    _helmet(ctx, kit.get("mu", "none"), 0, 0, kit)
    ctx.restore()
    # khối đầu: tối (nền) rồi sáng lệch trên-trái -> đường tối cắt khối
    _poly(ctx, HEAD_PTS, skin_dark, lw=2.0)
    ctx.save()
    ctx.translate(LIGHT[0] * -1.2, LIGHT[1] * -1.2)
    _poly(ctx, HEAD_PTS, skin, outline=False)
    ctx.restore()
    _circle(ctx, -8.6, 0.5, 2.1, skin_dark, lw=1.2)       # tai
    _seg(ctx, (-5.5, -6.2), (-1.0, -8.2), 1.4, mix(skin, (1, 1, 1), 0.35), outline=False)  # điểm sáng trán

    # mày: nằm thấp hơn nón, tách khỏi mắt
    yb = -4.6 + e["lift"]
    b = e["brow"] * 0.6
    for xc in (-3.6, 2.4):
        _seg(ctx, (xc - 3.0, yb - b), (xc + 2.8, yb + b), 2.0, BEARD, outline=False)

    # mắt: đặt y=-1.6 để cách mày rõ
    for xc in (-3.6, 2.4):
        if expr == "fear":
            _circle(ctx, xc, -1.6, 2.4, (0.97, 0.96, 0.93), outline=False)
            _circle(ctx, xc + 0.4, -1.5, 1.2, EYE_DARK, outline=False)
        else:
            _ell(ctx, xc, -1.6, 1.6, 1.6 * e["eye"], EYE_DARK)
            _circle(ctx, xc + 0.5, -2.1 * e["eye"], 0.45, (1, 1, 1), outline=False)
        if expr in ("sad", "angry"):
            _seg(ctx, (xc - 2.4, -3.2 + b * 0.4), (xc + 2.4, -3.2 - b * 0.4), 1.0, OUTLINE, outline=False)

    # mũi: sống mũi tối + bóng dưới (ánh sáng trên-trái)
    _seg(ctx, (3.6, -0.4), (5.8, 3.0), 1.7, skin_dark, outline=False)
    _seg(ctx, (5.8, 3.0), (4.2, 3.6), 1.2, shade(skin, 0.6), outline=False)

    if e["wrinkle"]:
        _seg(ctx, (5.8, 0.8), (6.8, 3.6), 0.9, shade(skin, 0.6), outline=False)
    if expr in ("angry", "shout"):
        _seg(ctx, (-1.0, -7.6), (2.5, -6.8), 1.0, shade(skin, 0.6), outline=False)

    # râu quai nón: chỉ ở hàm, để trống vùng má-miệng
    _poly(ctx, [(-8.0, 2.5), (-5.5, 7.6), (-1.0, 10.2), (3.0, 9.8), (6.4, 6.8),
                (5.0, 13.0), (0.0, 15.0), (-5.0, 13.0)], BEARD, lw=1.2)
    # ria mép nằm trên miệng
    _poly(ctx, [(2.0, 4.2), (7.6, 4.0), (7.2, 5.4), (2.4, 5.6)], BEARD, lw=1.0)

    _mouth(ctx, mouth if mouth in "AEIOUFX" else "X", e["corner"], expr == "shout")


def _arm_pts(sh, a):
    e = _pt(sh, a[0], 16)
    h = _pt(e, a[0] + a[1], 15)
    return e, h


def _arm_draw(ctx, sh, e, h, col, skin):
    _seg(ctx, sh, e, 9.5, col)
    _seg(ctx, e, h, 8.5, col)
    _circle(ctx, h[0], h[1], 3.6, skin, lw=1.2)


def _full(ctx, kit, anim, ph, expr, mouth):
    attack = "slash"
    p = pose(anim, ph, attack)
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
        _seg(ctx, hip, k, 12, col)
        _seg(ctx, k, f, 10, col)
        _poly(ctx, [(f[0] - 4, f[1] - 3), (f[0] + 10, f[1] - 2), (f[0] + 10, f[1] + 3), (f[0] - 4, f[1] + 3)],
              (0.15, 0.10, 0.07), lw=1)

    eB, hB = _arm_pts(sh, p["armB"])
    eF, hF = _arm_pts(sh, p["armF"])
    _arm_draw(ctx, sh, eB, hB, shade(cloth, 0.7), skin)

    # câu liêm: sào nối thẳng từ tay sau tới tay trước
    ext = math.sin(math.pi * min(1.0, ph / 0.6)) if anim == "attack" else 0.0
    butt = (hB[0] - 4, hB[1] + 10)
    top = (hF[0] + 10 + 30 * ext, hF[1] - 130)
    _seg(ctx, butt, top, 3.4, WOOD)
    ctx.new_path()
    ctx.move_to(*top)
    ctx.arc_negative(top[0] + 9, top[1] + 4, 9, math.pi, 0.0)
    _ol_stroke(ctx, 3.0, IRON)
    _poly(ctx, [(top[0] + 9, top[1] + 4), (top[0] + 12, top[1] + 1), (top[0] + 8, top[1] + 8)], IRON, lw=1.0)

    leg(p["legB"], shade(pants, 0.7))
    hm = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    torso = [(hip[0] - 13 * n[0], hip[1] - 13 * n[1]), (hip[0] + 13 * n[0], hip[1] + 13 * n[1]),
             (sh[0] + 12 * n[0], sh[1] + 12 * n[1]), (sh[0] - 12 * n[0], sh[1] - 12 * n[1])]
    _poly(ctx, torso, cloth)
    # mặt tối bên phải thân (ánh sáng trên-trái)
    _poly(ctx, [(hip[0] + 6 * n[0], hip[1] + 6 * n[1]), (hip[0] + 13 * n[0], hip[1] + 13 * n[1]),
                (sh[0] + 12 * n[0], sh[1] + 12 * n[1]), (sh[0] + 4 * n[0], sh[1] + 4 * n[1])],
          shade(cloth, 0.6), outline=False)
    vest = [(hm[0] - 11 * n[0] - 4 * n[1], hm[1] - 11 * n[1] + 4 * n[0]),
            (hm[0] + 11 * n[0] - 4 * n[1], hm[1] + 11 * n[1] + 4 * n[0]),
            (sh[0] + 11 * n[0] + 2 * n[1], sh[1] + 11 * n[1]), (sh[0] - 11 * n[0], sh[1] - 11 * n[1])]
    _poly(ctx, vest, armor, lw=1.5)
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
    # dải vải chữ Hán trên cánh tay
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
    ctx.show_text("殺韃")
    ctx.restore()
    _circle(ctx, hF[0], hF[1], 3.6, skin, lw=1.2)


def _bust(ctx, kit, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    ctx.save()
    ctx.scale(2.4, 2.4)
    # bóng đổ dưới nửa người, lệch phải-dưới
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
    _seg(ctx, (12, -3), e, 6.5, cloth)
    _seg(ctx, e, h, 5.5, cloth)
    _circle(ctx, h[0], h[1], 3.6, skin, lw=1.2)   # nắm đấm nối liền cẳng tay
    ctx.save()
    ctx.translate(0, -15)
    _face(ctx, kit, expr, mouth)
    ctx.restore()
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân (gốc tại chân, 100 đơn vị = 1,8 m).
    view="bust": cận cảnh nửa người (gốc giữa ngực, đầu ~60 đơn vị).
    anim: idle | walk | run | attack | die | dead. expr: neutral | angry | determined |
    sad | shout | smile | fear. mouth: X | A | E | I | O | U | F."""
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
