# -*- coding: utf-8 -*-
"""NV180 — Hứa Thế Hanh, Đề đốc quân Thanh (Tết Kỷ Dậu 1789).
Vẽ bằng cairo theo kiểu cắt giấy: nét viền nâu sẫm, mảng màu phẳng, ánh sáng từ trái-trên.
Quy ước tọa độ như engine/rig.py: gốc = điểm chạm đất (view full) hoặc giữa ngực (view bust)."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV180", "ten": "Hứa Thế Hanh", "height": 1.0}

TAU = math.tau
ARMOR = hex2rgb("#283747")          # giáp lam
LIGHT = (-0.6, -0.8)                # nguồn sáng: trái-trên
HAT_COL = (0.12, 0.13, 0.16)
HAIR = (0.07, 0.06, 0.06)
BOOT = (0.12, 0.10, 0.09)
STEEL = (0.80, 0.82, 0.86)
GOLD = (0.85, 0.70, 0.30)
RED = (0.80, 0.12, 0.10)
EYE_COL = (0.10, 0.07, 0.05)
TRIM = hex2rgb("#FFFFFF")
SKIN_DEFAULT = "#D9B38C"
SHADE_A = 0.22                      # độ đậm bóng tối nửa phải

# khẩu hình tiếng Việt: viseme -> (nửa rộng, độ mở, môi tròn, có răng trên)
MOUTH = {
    "X": (1.5, 0.0, False, False),   # m, b, p: ngậm môi
    "A": (1.9, 2.6, False, False),   # a, ă, â
    "E": (2.4, 1.5, False, False),   # e, ê
    "I": (2.6, 0.6, False, False),   # i, y
    "O": (1.1, 1.9, True, False),    # o, ô, ơ
    "U": (0.9, 0.9, True, False),    # u, ư
    "F": (1.6, 0.5, False, True),    # ph, v: răng trên chạm môi dưới
}

# biểu cảm: độ mở mắt, cao lông mày trong/ngoài, độ dày lông mày
EXPR = {
    "neutral":    dict(o=0.50, bi=-3.6, bo=-3.8, bw=0.5),
    "angry":      dict(o=0.36, bi=-2.2, bo=-4.8, bw=0.9),
    "determined": dict(o=0.42, bi=-3.4, bo=-3.6, bw=1.0),
    "sad":        dict(o=0.50, bi=-5.0, bo=-3.2, bw=0.5),
    "shout":      dict(o=0.85, bi=-5.4, bo=-5.6, bw=0.6),
    "smile":      dict(o=0.22, bi=-3.8, bo=-4.2, bw=0.5),
    "fear":       dict(o=0.90, bi=-5.8, bo=-5.8, bw=0.5),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ln(ctx, pts, w, col, a=1.0):
    ctx.set_line_cap(1)
    ctx.set_line_width(w)
    _c(ctx, col, a)
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.stroke()


def _limb(ctx, p, q, w, col):
    """Đoạn chi có viền và dải sáng ở phía được chiếu sáng."""
    _seg(ctx, p, q, w, col)
    nx, ny = -(q[1] - p[1]), (q[0] - p[0])
    L = math.hypot(nx, ny) or 1.0
    s = 1 if nx * LIGHT[0] + ny * LIGHT[1] >= 0 else -1
    ox, oy = s * nx / L * w * 0.25, s * ny / L * w * 0.25
    _seg(ctx, (p[0] + ox, p[1] + oy), (q[0] + ox, q[1] + oy), w * 0.3,
         mix(col, (1, 1, 1), 0.25), outline=False)


def _shadow(ctx, cx, cy, rx, ry, a=0.30):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.05, 0.04, 0.03, a)
    ctx.fill()


def _eye(ctx, x, y, w, o, col):
    ctx.move_to(x - w, y)
    ctx.curve_to(x - w * 0.3, y - o * 1.2, x + w * 0.4, y - o * 1.2, x + w, y + 0.1)
    ctx.curve_to(x + w * 0.4, y + o * 0.9, x - w * 0.4, y + o * 0.9, x - w, y)
    ctx.close_path()
    _c(ctx, col)
    ctx.fill()


def _mouth(ctx, vis, expr):
    w, op, rnd, teeth = MOUTH.get(vis, MOUTH["X"])
    cx = 6.2 + (1.0 if rnd else 0.0)
    cy = 5.2
    dy = {"smile": -0.7, "sad": 0.9, "determined": 0.3, "angry": 0.4}.get(expr, 0.0)
    if expr == "shout":
        op = op * 1.5 + 0.8
    elif expr == "fear":
        op = op * 1.2 + 0.4
    if expr == "smile":
        w *= 1.15
    elif expr == "angry":
        w *= 0.85
    L = (cx - w, cy + dy)
    R = (cx + w, cy + dy)
    if op < 0.35:                         # khép môi
        ctx.move_to(*L)
        ctx.curve_to(cx - w * 0.3, cy + 0.5, cx + w * 0.3, cy + 0.5, *R)
        ctx.set_line_width(0.6)
        _c(ctx, OUTLINE)
        ctx.stroke()
        return
    top = cy - 0.2
    bot = cy + op + dy * 0.6
    ctx.move_to(*L)
    ctx.curve_to(cx - w * 0.4, top - 0.5, cx + w * 0.4, top - 0.5, *R)
    ctx.curve_to(cx + w * 0.5, bot + 0.4, cx - w * 0.5, bot + 0.4, *L)
    ctx.close_path()
    _c(ctx, (0.25, 0.08, 0.07))
    ctx.fill()
    if op > 1.2:
        r = min(0.9, w * 0.45)
        _circle(ctx, cx, bot - r * 0.4, r, (0.75, 0.32, 0.30), outline=False)
    if teeth or op > 1.2:
        _poly(ctx, [(cx - w * 0.7, top - 0.1), (cx + w * 0.7, top - 0.1),
                    (cx + w * 0.7, top + 0.7), (cx - w * 0.7, top + 0.7)],
              (0.95, 0.94, 0.90), outline=False)
    ctx.move_to(*L)
    ctx.curve_to(cx - w * 0.4, top - 0.5, cx + w * 0.4, top - 0.5, *R)
    ctx.set_line_width(0.5)
    _c(ctx, OUTLINE)
    ctx.stroke()


def _face(ctx, cx, cy, k, skin, expr, vis, hat_col=HAT_COL):
    """Khuôn mặt 3/4 quay sang phải, đơn vị: bán kính đầu = 10."""
    e = EXPR.get(expr, EXPR["neutral"])
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(k, k)
    # bím tóc Thanh (sau đầu)
    _poly(ctx, [(-3, -4), (-8, -2), (-12, 7), (-13.5, 15), (-10, 16), (-8.5, 8), (-4, 1)], HAIR, lw=0.3)
    _circle(ctx, -2.4, 0.8, 2.5, shade(skin, 0.88), lw=0.3)          # tai
    _circle(ctx, 0, 0, 10, shade(skin, 0.72), lw=0.3)                # phần tối
    _circle(ctx, -0.8, -0.8, 9.2, skin, outline=False)               # mặt được chiếu sáng
    # hàm dưới và cằm: đổ bóng nhẹ
    _ln(ctx, [(-4.0, 8.2), (0.5, 9.4), (4.6, 8.4)], 0.5, shade(skin, 0.65), 0.7)
    # bóng vành mũ trên trán
    _poly(ctx, [(-9, -4.8), (9, -5.0), (8, -3.6), (-8.5, -3.4)], mix(skin, (0.2, 0.15, 0.1), 0.35), outline=False)
    # sống mũi và đầu mũi
    _poly(ctx, [(8.6, -1.2), (9.9, 1.0), (8.8, 2.5), (7.0, 2.6), (7.6, 0.2)], skin, lw=0.35)
    _ln(ctx, [(7.5, 0.4), (8.7, 2.4), (7.2, 2.6)], 0.35, shade(skin, 0.55))
    _ln(ctx, [(6.6, 2.5), (6.0, 4.0)], 0.35, shade(skin, 0.6), 0.8)  # rãnh má
    # ria mép và râu cằm ngắn
    _poly(ctx, [(7.4, 3.6), (4.8, 3.9), (4.9, 4.4), (7.5, 4.1)], HAIR, lw=0.2)
    _poly(ctx, [(4.4, 7.0), (6.8, 6.6), (5.6, 10.4), (4.0, 9.4)], HAIR, lw=0.2)
    # mắt gần và mắt xa
    _eye(ctx, 4.0, -1.8, 1.9, e["o"], EYE_COL)
    _eye(ctx, 1.0, -1.6, 1.1, e["o"], EYE_COL)
    if e["o"] > 0.3:
        _circle(ctx, 4.5, -2.1, 0.22, (1, 1, 1), outline=False)
    # lông mày: trong (gần sống mũi) -> ngoài
    mid = (e["bi"] + e["bo"]) / 2 - 0.3
    _ln(ctx, [(5.4, e["bi"]), (3.9, mid), (2.4, e["bo"])], e["bw"] + 0.3, HAIR)
    # miệng
    _mouth(ctx, vis, expr)
    # mũ quan Thanh với nút đỏ và dải trắng
    _poly(ctx, [(-8.6, -6.6), (8.8, -6.6), (7.0, -15.8), (-6.0, -15.8)], hat_col, lw=0.35)
    _poly(ctx, [(-10.6, -6.0), (10.2, -6.2), (9.2, -4.6), (-9.8, -4.4)], hat_col, lw=0.35)
    _ln(ctx, [(-8.4, -7.6), (8.4, -7.8)], 0.7, TRIM, 0.9)
    _circle(ctx, 0.0, -14.0, 1.5, RED, lw=0.3)
    _ln(ctx, [(0.0, -12.5), (-2.4, -8.5), (-3.2, -7.0)], 0.8, RED, 0.9)
    ctx.restore()


def _pose(anim, ph):
    s = math.sin(TAU * ph)
    c = math.cos(TAU * ph)
    p = dict(bob=0.0, lean=0.0, legF=(0, 6), legB=(0, 6), armF=(14, 24), armB=(-12, 30), rot=0.0, crouch=0.0)
    if anim == "idle":
        p["bob"] = 0.8 * s
        p["armF"] = (12, 26); p["armB"] = (-8, 30)
    elif anim in ("walk", "run"):
        amp = 24 if anim == "walk" else 36
        lift = 14 if anim == "walk" else 30
        p["legF"] = (amp * s, 6 + lift * max(0.0, -c))
        p["legB"] = (-amp * s, 6 + lift * max(0.0, c))
        p["armF"] = (-amp * 0.6 * s, 25)
        p["armB"] = (amp * 0.6 * s, 30)
        p["bob"] = 2.0 * abs(s)
        p["lean"] = 4 if anim == "walk" else 10
    elif anim == "attack":
        # giương kiếm cao -> bổ xuống (gập gối, nặng) -> thu về
        p["legF"] = (20, 10); p["legB"] = (-16, 6)
        if ph < 0.35:
            t = ph / 0.35
            p["armF"] = (150 + 20 * t, 8); p["lean"] = -4 * t
            p["bob"] = 3 * t
        elif ph < 0.6:
            t = (ph - 0.35) / 0.25
            p["armF"] = (170 - 120 * t, 14 - 10 * t); p["lean"] = -4 + 14 * t
            p["crouch"] = 4 * math.sin(math.pi * t)
        else:
            t = min(1.0, (ph - 0.6) / 0.4)
            p["armF"] = (50 - 20 * t, 16 + 4 * t); p["lean"] = 10 * (1 - t)
            p["bob"] = 3 * (1 - t)
        p["armB"] = (-20, 20)
    elif anim == "die":
        p["rot"] = -95 * min(1.0, ph * 1.3)
        p["armF"] = (60 + 60 * ph, 30); p["armB"] = (80, 20)
        p["legF"] = (20 * ph, 20); p["legB"] = (-10, 10)
    elif anim == "dead":
        p["rot"] = -95
        p["armF"] = (120, 30); p["armB"] = (90, 10)
        p["legF"] = (20, 20); p["legB"] = (-10, 10)
    return p


def _leg(ctx, hip, lg, col):
    k = _pt(hip, lg[0], 25)
    f = _pt(k, lg[0] - lg[1], 24)
    _limb(ctx, hip, k, 9, col)
    _limb(ctx, k, f, 8, col)
    _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)], BOOT, lw=1)


def _arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    _limb(ctx, sh, e, 7, col)
    _limb(ctx, e, h, 6, col)
    cuff = mix(e, h, 0.85)
    _seg(ctx, mix(e, h, 0.78), cuff, 7.5, TRIM, outline=False)     # măng séc trắng
    _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
    return h, a[0] + a[1]


def _sword(ctx, hand, ang):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    tip = (hand[0] + d[0] * 58, hand[1] + d[1] * 58)
    back = (hand[0] - d[0] * 8, hand[1] - d[1] * 8)
    _seg(ctx, back, hand, 3, (0.20, 0.14, 0.10))                    # chuôi
    _seg(ctx, (hand[0] + n[0] * 6, hand[1] + n[1] * 6), (hand[0] - n[0] * 6, hand[1] - n[1] * 6), 2.4, GOLD)
    _seg(ctx, hand, tip, 3.2, STEEL)                                # lưỡi kiếm


def _full(ctx, kit, anim, ph, expr, vis):
    p = _pose(anim, ph)
    cloth = hex2rgb(kit.get("mau_ao", "#1565C0"))
    trim = hex2rgb(kit.get("mau_vien", "#FFFFFF"))
    skin = hex2rgb(kit.get("mau_da", SKIN_DEFAULT))
    pants = shade(cloth, 0.6)
    ctx.save()
    _shadow(ctx, 0, 0, 42, 7)
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"] + p["crouch"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    # tay xa + chân xa (sau thân)
    _arm(ctx, sh, p["armB"], shade(cloth, 0.8), skin)
    _leg(ctx, hip, p["legB"], shade(pants, 0.85))
    # thân: áo + giáp lam
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, cloth)
    vest = [(hip[0] - 9 * n[0] - 3 * n[1], hip[1] - 9 * n[1] + 3 * n[0]),
            (hip[0] + 9 * n[0] - 3 * n[1], hip[1] + 9 * n[1] + 3 * n[0]),
            (sh[0] + 8 * n[0], sh[1] + 8 * n[1]), (sh[0] - 8 * n[0], sh[1] - 8 * n[1])]
    _poly(ctx, vest, ARMOR, lw=1.5)
    for t in (1 / 3, 2 / 3):                                       # ô giáp lam
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1, shade(ARMOR, 0.6), outline=False)
    # bóng tối nửa phải thân (trong suốt, không che chi tiết)
    _poly(ctx, [(sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
                (hip[0] + 11 * n[0] + 2, hip[1] + 4), (sh[0] + 9 * n[0] + 2, sh[1] + 4)],
          (0.05, 0.04, 0.03), outline=False) if False else None
    _ln(ctx, [(sh[0] - 9 * n[0], sh[1] - 9 * n[1]), (sh[0] + 9 * n[0], sh[1] + 9 * n[1])], 2.5, trim)  # cổ áo
    # đai lưng trắng + váy áo
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16), (hip[0] - 15, hip[1] + 16)],
          shade(cloth, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, trim, outline=False)
    # chân gần, đầu, tay gần, kiếm
    _leg(ctx, hip, p["legF"], pants)
    _face(ctx, head[0], head[1], 0.95, skin, expr, vis)
    hF, aF = _arm(ctx, sh, p["armF"], cloth, skin)
    _sword(ctx, hF, aF)
    ctx.restore()


def _bust(ctx, kit, ph, expr, vis):
    cloth = hex2rgb(kit.get("mau_ao", "#1565C0"))
    trim = hex2rgb(kit.get("mau_vien", "#FFFFFF"))
    skin = hex2rgb(kit.get("mau_da", SKIN_DEFAULT))
    bob = 1.2 * math.sin(TAU * ph)
    _poly(ctx, [(-60, 80), (-54, 8 + bob), (-30, -12 + bob), (30, -12 + bob), (54, 8 + bob), (60, 80)], cloth)
    _poly(ctx, [(-10, -24), (10, -24), (12, -8), (-12, -8)], shade(skin, 0.85), lw=1.5)
    _poly(ctx, [(-46, 80), (-42, 4 + bob), (-22, -8 + bob), (26, -8 + bob), (46, 4 + bob), (48, 80)], ARMOR, lw=2)
    for y in (12, 30, 48):                                          # các ô giáp
        _ln(ctx, [(-44, y + bob), (46, y + bob)], 1.2, shade(ARMOR, 0.6), 0.9)
    _ln(ctx, [(-24, -10 + bob), (28, -10 + bob)], 4, trim)          # cổ áo trắng
    _face(ctx, 0, -40 + bob * 0.5, 2.1, skin, expr, vis)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Hứa Thế Hanh.
    view="full": toàn thân, gốc tại điểm chạm đất, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
    anim: idle | walk | run | attack | die | dead ; expr: neutral | angry | determined | sad | shout | smile | fear ;
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    kit = kit or {}
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, ph % 1.0, expr, mouth)
    else:
        _full(ctx, kit, anim, ph % 1.0, expr, mouth)
    ctx.restore()
