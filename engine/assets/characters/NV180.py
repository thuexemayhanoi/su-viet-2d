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
EYE_COL = (0.05, 0.03, 0.02)
TRIM = hex2rgb("#FFFFFF")
SKIN_DEFAULT = "#D9B38C"
SHADOW_RGB = (0.08, 0.06, 0.12)     # bóng đổ hơi lạnh

# khẩu hình tiếng Việt: viseme -> (nửa rộng, độ mở, môi tròn, có răng trên)
MOUTH = {
    "X": (1.8, 0.0, False, False),   # m, b, p: ngậm môi
    "A": (2.6, 3.4, False, False),   # a, ă, â
    "E": (3.0, 2.0, False, False),   # e, ê
    "I": (3.2, 0.9, False, False),   # i, y
    "O": (1.4, 2.8, True, False),    # o, ô, ơ
    "U": (1.1, 1.4, True, False),    # u, ư
    "F": (2.0, 0.7, False, True),    # ph, v: răng trên chạm môi dưới
}

# biểu cảm: độ mở mắt, cao lông mày trong/ngoài, độ dày lông mày, độ cong miệng
EXPR = {
    "neutral":    dict(o=0.7, bi=-3.6, bo=-3.8, bw=1.0, curl=0.0),
    "angry":      dict(o=0.4, bi=-1.6, bo=-4.8, bw=1.8, curl=-0.8),
    "determined": dict(o=0.5, bi=-2.8, bo=-3.8, bw=1.7, curl=0.0),
    "sad":        dict(o=0.7, bi=-5.6, bo=-3.0, bw=1.0, curl=0.9),
    "shout":      dict(o=1.2, bi=-5.8, bo=-6.0, bw=1.1, curl=0.0),
    "smile":      dict(o=0.3, bi=-3.8, bo=-4.4, bw=0.9, curl=-1.0),
    "fear":       dict(o=1.3, bi=-6.2, bo=-6.2, bw=0.8, curl=0.0),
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
    """Đoạn chi có viền, dải sáng phía đón ánh sáng và dải tối phía khuất."""
    _seg(ctx, p, q, w, col)
    nx, ny = -(q[1] - p[1]), (q[0] - p[0])
    L = math.hypot(nx, ny) or 1.0
    s = 1 if nx * LIGHT[0] + ny * LIGHT[1] >= 0 else -1
    ox, oy = s * nx / L * w * 0.25, s * ny / L * w * 0.25
    _seg(ctx, (p[0] + ox, p[1] + oy), (q[0] + ox, q[1] + oy), w * 0.3,
         mix(col, (1, 1, 1), 0.28), outline=False)
    _seg(ctx, (p[0] - ox * 1.4, p[1] - oy * 1.4), (q[0] - ox * 1.4, q[1] - oy * 1.4), w * 0.22,
         shade(col, 0.7), outline=False)


def _shadow(ctx, cx, cy, rx, ry, a=0.30):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.05, 0.04, 0.03, a)
    ctx.fill()


def _over(ctx, pts, a):
    """Lớp phủ bóng tối phẳng, bán trong suốt, đặt lên trên mảng màu."""
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    ctx.set_source_rgba(SHADOW_RGB[0], SHADOW_RGB[1], SHADOW_RGB[2], a)
    ctx.fill()


def _eye(ctx, x, y, w, o, col):
    """Mắt: viền dày, lòng trắng sáng, con ngươi lớn, mí trên đậm."""
    ctx.move_to(x - w, y)
    ctx.curve_to(x - w * 0.3, y - o * 1.5, x + w * 0.4, y - o * 1.5, x + w, y + 0.1)
    ctx.curve_to(x + w * 0.4, y + o * 1.1, x - w * 0.4, y + o * 1.1, x - w, y)
    ctx.close_path()
    _c(ctx, (0.99, 0.97, 0.93))          # lòng trắng
    ctx.fill_preserve()
    ctx.set_line_width(0.75)
    _c(ctx, OUTLINE)
    ctx.stroke()
    r = max(0.7, min(o, 1.2) * 0.75)
    _circle(ctx, x + w * 0.25, y + 0.2, r, col, outline=False)   # con ngươi
    _circle(ctx, x + w * 0.25 - r * 0.3, y - r * 0.3, r * 0.3, (1, 1, 1), outline=False)  # phản quang
    _ln(ctx, [(x - w * 1.05, y - o * 0.2), (x + w * 0.9, y - o * 0.5)], 0.6, OUTLINE)     # mí trên


def _mouth(ctx, vis, expr):
    w, op, rnd, teeth = MOUTH.get(vis, MOUTH["X"])
    e = EXPR.get(expr, EXPR["neutral"])
    cx = 6.2 + (1.0 if rnd else 0.0)
    cy = 5.2
    dy = {"smile": -0.5, "sad": 0.9, "determined": 0.3, "angry": 0.4}.get(expr, 0.0)
    if expr == "shout":
        op = op * 1.5 + 1.0
    elif expr == "fear":
        op = op * 1.2 + 0.6
    if expr == "smile":
        w *= 1.2
    elif expr == "angry":
        w *= 0.85
    L = (cx - w, cy + dy - e["curl"] * 0.6)
    R = (cx + w, cy + dy - e["curl"] * 0.6)
    if op < 0.35:                         # khép môi: một vạch tối đậm
        ctx.move_to(*L)
        ctx.curve_to(cx - w * 0.3, cy + 0.6 + dy, cx + w * 0.3, cy + 0.6 + dy, *R)
        ctx.set_line_width(1.1)
        _c(ctx, OUTLINE)
        ctx.stroke()
        return
    top = cy - 0.2
    bot = cy + op + dy * 0.6
    ctx.move_to(*L)
    ctx.curve_to(cx - w * 0.4, top - 0.5, cx + w * 0.4, top - 0.5, *R)
    ctx.curve_to(cx + w * 0.5, bot + 0.4, cx - w * 0.5, bot + 0.4, *L)
    ctx.close_path()
    _c(ctx, (0.18, 0.04, 0.04))
    ctx.fill_preserve()
    ctx.set_line_width(0.6)
    _c(ctx, OUTLINE)
    ctx.stroke()
    if op > 1.2:
        r = min(1.0, w * 0.5)
        _circle(ctx, cx, bot - r * 0.4, r, (0.75, 0.32, 0.30), outline=False)
    if teeth or op > 0.9:                 # răng trắng tách khỏi môi bằng viền tối
        _poly(ctx, [(cx - w * 0.7, top - 0.1), (cx + w * 0.7, top - 0.1),
                    (cx + w * 0.7, top + 0.9), (cx - w * 0.7, top + 0.9)],
              (0.98, 0.97, 0.94), lw=0.4)
    ctx.move_to(*L)
    ctx.curve_to(cx - w * 0.4, top - 0.5, cx + w * 0.4, top - 0.5, *R)
    ctx.set_line_width(0.8)
    _c(ctx, OUTLINE)
    ctx.stroke()


def _face(ctx, cx, cy, k, skin, expr, vis, hat_col=HAT_COL):
    """Khuôn mặt 3/4 quay sang phải, đơn vị: bán kính đầu = 10. Ánh sáng từ trái-trên."""
    e = EXPR.get(expr, EXPR["neutral"])
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(k, k)
    # bím tóc Thanh (sau đầu) có ánh sáng nhẹ
    _poly(ctx, [(-3, -4), (-8, -2), (-12, 7), (-13.5, 15), (-10, 16), (-8.5, 8), (-4, 1)], HAIR, lw=0.3)
    _ln(ctx, [(-9.5, 2), (-11.5, 11)], 0.5, mix(HAIR, (1, 1, 1), 0.2), 0.7)
    _circle(ctx, -2.4, 0.8, 2.5, shade(skin, 0.88), lw=0.3)          # tai
    _circle(ctx, 0, 0, 10, shade(skin, 0.70), lw=0.4)                # phần tối (phải)
    _circle(ctx, -0.8, -0.8, 9.2, skin, outline=False)               # mặt đón sáng
    _circle(ctx, -3.0, -3.5, 3.5, mix(skin, (1, 1, 0.95), 0.25), outline=False)  # vệt sáng trán
    # bóng cằm và cổ đổ xuống phải
    _ln(ctx, [(-4.0, 8.2), (0.5, 9.4), (4.6, 8.4)], 0.6, shade(skin, 0.6), 0.8)
    _poly(ctx, [(-9, -4.8), (9, -5.0), (8, -3.6), (-8.5, -3.4)], mix(skin, (0.2, 0.15, 0.1), 0.35), outline=False)
    # sống mũi, đầu mũi và cánh mũi (bóng phải)
    _poly(ctx, [(8.6, -1.2), (10.0, 1.0), (8.8, 2.6), (7.0, 2.7), (7.6, 0.2)], skin, lw=0.4)
    _ln(ctx, [(7.5, 0.4), (8.8, 2.4), (7.2, 2.7)], 0.4, shade(skin, 0.5))
    _ln(ctx, [(6.6, 2.5), (6.0, 4.2)], 0.5, shade(skin, 0.55), 0.9)  # rãnh má
    # ria mép và râu cằm ngắn (đặc trưng)
    _poly(ctx, [(7.6, 3.6), (4.6, 3.9), (4.8, 4.6), (7.7, 4.2)], HAIR, lw=0.25)
    _poly(ctx, [(4.4, 7.0), (6.9, 6.6), (5.8, 10.6), (3.9, 9.4)], HAIR, lw=0.25)
    # mắt gần và mắt xa
    _eye(ctx, 4.0, -1.8, 2.1, e["o"], EYE_COL)
    _eye(ctx, 0.9, -1.6, 1.3, e["o"], EYE_COL)
    # lông mày dày: trong (gần sống mũi) -> ngoài
    mid = (e["bi"] + e["bo"]) / 2 - 0.3
    _ln(ctx, [(5.6, e["bi"]), (3.9, mid), (2.2, e["bo"])], e["bw"] + 0.6, HAIR)
    if expr in ("angry", "determined"):
        _ln(ctx, [(-1.5, -6.8), (1.5, -6.0)], 0.5, shade(skin, 0.55))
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
        # giương kiếm cao -> bổ xuống -> thu về; thân nghiêng theo đà, gối rùn khi chém
        p["legF"] = (20, 10); p["legB"] = (-16, 6)
        if ph < 0.35:
            t = ph / 0.35
            p["armF"] = (120 + 40 * t, 30 - 10 * t)
            p["lean"] = -4 * t
            p["bob"] = 3 * t
        elif ph < 0.6:
            t = (ph - 0.35) / 0.25
            p["armF"] = (160 - 125 * t, 20 - 12 * t)
            p["lean"] = -4 + 14 * t
            p["crouch"] = 4 * math.sin(math.pi * t)
        else:
            t = min(1.0, (ph - 0.6) / 0.4)
            p["armF"] = (35 - 15 * t, 8 + 10 * t)
            p["lean"] = 10 * (1 - t)
            p["bob"] = 3 * (1 - t)
        p["armB"] = (-30 + 10 * s, 24)          # tay sau gập sát người, đối trọng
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
    _limb(ctx, hip, k, 10, col)
    _limb(ctx, k, f, 9, col)
    _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)], BOOT, lw=1)


def _arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    _limb(ctx, sh, e, 8, col)
    _limb(ctx, e, h, 7, col)
    cuff = mix(e, h, 0.85)
    _seg(ctx, mix(e, h, 0.78), cuff, 8.5, TRIM, outline=False)     # măng séc trắng
    _circle(ctx, h[0], h[1], 3.4, skin, lw=1)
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
    _seg(ctx, (hand[0] + d[0] * 40 + n[0] * 0.8, hand[1] + d[1] * 40 + n[1] * 0.8),
         (tip[0] + n[0] * 0.8, tip[1] + n[1] * 0.8), 1, (1, 1, 1), outline=False)  # sống sáng


def _full(ctx, kit, anim, ph, expr, vis):
    p = _pose(anim, ph)
    cloth = hex2rgb(kit.get("mau_ao", "#1565C0"))
    trim = hex2rgb(kit.get("mau_vien", "#FFFFFF"))
    skin = hex2rgb(kit.get("mau_da", SKIN_DEFAULT))
    pants = shade(cloth, 0.6)
    ctx.save()
    _shadow(ctx, 0, 0, 44, 7)
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"] + p["crouch"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    # tay xa + chân xa (sau thân)
    _arm(ctx, sh, p["armB"], shade(cloth, 0.7), shade(skin, 0.8))
    _leg(ctx, hip, p["legB"], shade(pants, 0.75))
    # thân: vai rộng hơn, áo + giáp lam
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 13 * n[0], hip[1] - 13 * n[1]), (hip[0] + 13 * n[0], hip[1] + 13 * n[1]),
             (sh[0] + 11 * n[0], sh[1] + 11 * n[1]), (sh[0] - 11 * n[0], sh[1] - 11 * n[1])]
    _poly(ctx, torso, cloth)
    vest = [(hip[0] - 10 * n[0] - 3 * n[1], hip[1] - 10 * n[1] + 3 * n[0]),
            (hip[0] + 10 * n[0] - 3 * n[1], hip[1] + 10 * n[1] + 3 * n[0]),
            (sh[0] + 10 * n[0], sh[1] + 10 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])]
    _poly(ctx, vest, ARMOR, lw=1.5)
    for t in (1 / 3, 2 / 3):                                       # ô giáp lam
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1, shade(ARMOR, 0.6), outline=False)
    mid_v = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    _over(ctx, [mid_v, (hip[0] + 10 * n[0], hip[1] + 10 * n[1]), (sh[0] + 10 * n[0], sh[1] + 10 * n[1])], 0.38)
    _ln(ctx, [(sh[0] - 11 * n[0], sh[1] - 11 * n[1]), (sh[0] + 11 * n[0], sh[1] + 11 * n[1])], 2.5, trim)  # cổ áo
    # đai lưng trắng + váy áo
    _poly(ctx, [(hip[0] - 13, hip[1] - 2), (hip[0] + 13, hip[1] - 2), (hip[0] + 16, hip[1] + 16), (hip[0] - 16, hip[1] + 16)],
          shade(cloth, 0.9), lw=1.5)
    _over(ctx, [(hip[0] + 2, hip[1] - 2), (hip[0] + 13, hip[1] - 2), (hip[0] + 16, hip[1] + 16), (hip[0] + 4, hip[1] + 16)], 0.2)
    _seg(ctx, (hip[0] - 13, hip[1] - 1), (hip[0] + 13, hip[1] - 1), 3.5, trim, outline=False)
    # chân gần, đầu, tay gần, kiếm
    _leg(ctx, hip, p["legF"], pants)
    _face(ctx, head[0], head[1], 1.2, skin, expr, vis)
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
    _over(ctx, [(-10, -24), (10, -24), (12, -8), (-12, -8)], 0.25)      # cổ đổ bóng
    _poly(ctx, [(-46, 80), (-42, 4 + bob), (-22, -8 + bob), (26, -8 + bob), (46, 4 + bob), (48, 80)], ARMOR, lw=2)
    _over(ctx, [(4, -8 + bob), (26, -8 + bob), (46, 4 + bob), (48, 80), (8, 80)], 0.34)   # nửa phải giáp tối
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
