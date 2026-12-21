# -*- coding: utf-8 -*-
"""NV067 – Tôn Toàn Hưng, tướng nhà Tống (981). Vẽ cutout 2D bằng cairo.

Gốc (0,0): điểm chạm đất (view full) hoặc giữa ngực (view bust). Quay mặt sang phải.
Ánh sáng: nguồn chính từ trên-trái; bóng đổ lệch sang phải, dùng alpha phẳng theo lớp.
Chỉ dùng math, cairo và engine.rig (không đọc file, không mạng, không random toàn cục)."""
import math
from engine.rig import (draw_human, pose, _seg, _poly, _circle, _pt,
                        hex2rgb, shade, mix, OUTLINE)

_ARMED = [True]     # draw(..., armed=False): cảnh trong nhà / đời thường → vẽ không cầm vũ khí

META = {"id": "NV067", "ten": "Tôn Toàn Hưng", "height": 1.0, "mau": "#212F3D"}

TAU = math.tau
BEARD = (0.13, 0.11, 0.10)
BROW = (0.10, 0.06, 0.04)
LID = (0.20, 0.12, 0.08)
MOUTH_LIP = (0.66, 0.30, 0.26)
MOUTH_IN = (0.14, 0.03, 0.03)
TEETH = (0.96, 0.94, 0.88)
EXPRS = ("neutral", "angry", "determined", "sad", "shout", "smile", "fear")

# (y đầu lông mày phía sống mũi, y phía đuôi mày, độ dày). Đơn vị đầu: bán kính 9.5
BROWS = {
    "neutral":    (-1.8, -2.2, 1.9),
    "angry":      (0.6, -3.4, 2.8),
    "determined": (-0.8, -3.0, 2.6),
    "sad":        (-3.4, -0.6, 1.8),
    "shout":      (-3.0, -3.8, 2.3),
    "smile":      (-2.4, -2.8, 1.7),
    "fear":       (-3.6, -3.8, 1.7),
}

# khẩu hình: (rộng, cao, lệch ngang) – khác nhau rõ rệt để đọc được ở cỡ nhỏ
VISEMES = {
    "X": (2.8, 0.5, 0.0),    # m, b, p – ngậm
    "A": (4.2, 4.6, 0.0),    # a, ă, â – há to
    "E": (5.0, 2.8, 0.0),    # e, ê – bè ngang
    "I": (5.6, 1.6, 0.0),    # i, y – cười mở ngang, mỏng
    "O": (2.8, 4.0, 0.0),    # o, ô, ơ – tròn đứng
    "U": (1.6, 2.6, 1.0),    # u, ư – môi chu ra lệch phải
    "F": (3.8, 1.6, 0.0),    # ph, v – răng trên chạm môi dưới
}
CORNER = {"neutral": 0.0, "angry": 1.0, "determined": 0.2, "sad": 1.4,
          "shout": 0.0, "smile": -1.4, "fear": 0.0}

MOUTH_X, MOUTH_Y = 5.0, 4.9   # tâm miệng (đầu bán kính 9.5)


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=0.7):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgb(*rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        ctx.set_source_rgb(*OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _rgba_poly(ctx, pts, a, rgb=(0.0, 0.0, 0.0)):
    """Đa giác bóng đổ phẳng: chỉ đổ alpha."""
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.fill()


def _ground_shadow(ctx, r=58):
    """Bóng đổ dưới chân lệch sang phải (nguồn trên-trái) và đậm dần về gốc."""
    ctx.save()
    ctx.translate(16, 0)
    ctx.scale(1.0, 0.13)
    ctx.arc(0, 0, r, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.05, 0.03, 0.02, 0.34)
    ctx.fill()
    ctx.save()
    ctx.translate(-8, 0)
    ctx.scale(1.0, 0.09)
    ctx.arc(0, 0, r * 0.7, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.05, 0.03, 0.02, 0.22)
    ctx.fill()


# ---------------------------------------------------------------- mũ giáp sắt
def _helmet(ctx, kit):
    metal = hex2rgb(kit.get("mau_giap", "#546E7A"))
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    dark = shade(metal, 0.70)
    light = mix(metal, (1, 1, 1), 0.35)
    ctx.save()
    ctx.translate(0, -2.4)          # nâng mũ để trán và lông mày lộ ra dưới vành
    ctx.arc(0, -3, 11, math.pi, TAU)
    ctx.close_path()
    ctx.set_source_rgb(*metal)
    ctx.fill_preserve()
    ctx.set_line_width(1.8)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke()
    _seg(ctx, (-7.0, -9.0), (-2.5, -11.4), 1.8, light, outline=False)
    _poly(ctx, [(3, -11.2), (9.4, -6.0), (9.8, -2.8), (2.5, -2.8)], dark, outline=False)
    _poly(ctx, [(-12, -3), (-8, -3), (-8, 6.5), (-12, 6.5)], dark, lw=1.2)
    _poly(ctx, [(8, -3), (11.5, -3), (11.5, 4.5), (8, 6.0)], dark, lw=1.0)
    _seg(ctx, (-11, -2.6), (11, -2.6), 1.8, trim, outline=False)
    _seg(ctx, (0, -13.5), (0, -22), 2.6, metal)
    _circle(ctx, 0, -23, 2.8, trim, lw=1)
    ctx.restore()


# ---------------------------------------------------------------- miệng
def _mouth(ctx, mouth, expr, skin):
    w, h, dx = VISEMES.get(mouth, VISEMES["X"])
    if expr == "shout":
        h *= 1.35; w *= 1.1
    elif expr == "fear":
        h *= 1.2; w *= 0.85
    c = CORNER.get(expr, 0.0)
    mx, my = MOUTH_X + dx, MOUTH_Y
    # mảng da sáng quanh miệng để khẩu hình tách khỏi râu
    _ell(ctx, mx, my + 0.4, w / 2 + 1.3, h / 2 + 1.3, mix(skin, (1, 0.9, 0.85), 0.3), outline=False)
    x0, x1 = mx - w / 2, mx + w / 2
    top, bot = my - h * 0.4, my + h * 0.6
    if mouth == "X" and expr not in ("shout", "fear"):   # ngậm môi: vạch sẫm
        _seg(ctx, (x0, my), (x1, my + c * 0.5), 1.4, MOUTH_IN, outline=False)
        _seg(ctx, (x0 + 0.4, my - 0.8), (x1 - 0.4, my - 0.8 + c * 0.4), 0.7, MOUTH_LIP, outline=False)
        return
    pts = [(x0, my + c * 0.6), (mx, top), (x1, my + c * 0.6), (mx, bot)]
    if mouth in ("A", "O", "U"):     # dạng tròn/oval cho âm mở
        _ell(ctx, mx, my + h * 0.1, w / 2 + 0.5, h / 2 + 0.4, MOUTH_LIP, lw=0.8)
        _ell(ctx, mx, my + h * 0.15, w / 2 - 0.4, h / 2 - 0.3, MOUTH_IN, outline=False)
        if mouth == "A":
            _poly(ctx, [(x0 + 1, top + 0.8), (x1 - 1, top + 0.8), (x1 - 1.2, top + 1.8), (x0 + 1.2, top + 1.8)],
                  TEETH, outline=False)
            _ell(ctx, mx, bot - 0.9, w / 4, 0.7, (0.75, 0.30, 0.28), outline=False)
        return
    _poly(ctx, pts, MOUTH_LIP, lw=0.8)
    if mouth == "F":
        _poly(ctx, [(mx - 1.9, my - 0.9), (mx + 1.9, my - 0.9), (mx + 1.9, my + 0.5), (mx - 1.9, my + 0.5)],
              TEETH, outline=False)
        return
    inner = [(x0 + 0.7, my + c * 0.6), (mx, top + 0.7), (x1 - 0.7, my + c * 0.6), (mx, bot - 0.6)]
    _poly(ctx, inner, MOUTH_IN, outline=False)
    if h > 1.8:
        _poly(ctx, [(x0 + 0.9, top + 0.7), (x1 - 0.9, top + 0.7), (x1 - 0.9, top + 1.7), (x0 + 0.9, top + 1.7)],
              TEETH, outline=False)


# ---------------------------------------------------------------- khuôn mặt (bán kính 9.5)
def _face(ctx, skin, expr, mouth, look):
    """Mặt quay sang phải trong khung đầu (tâm (0,0), bán kính 9.5)."""
    _circle(ctx, 5, -1, 1.8, skin, outline=False)
    # bóng má phải (ánh sáng trên-trái), bóng mũ đổ trên trán, má hồng
    _rgba_poly(ctx, [(4.5, -2), (9, -1), (9, 6), (5.5, 5)], 0.20, (0.3, 0.12, 0.05))
    _rgba_poly(ctx, [(-6, -4.8), (9.0, -4.8), (9.2, -2.2), (-6, -2.2)], 0.17, (0.25, 0.1, 0.04))
    _ell(ctx, 3.0, 3.2, 1.9, 1.1, mix(skin, (0.85, 0.45, 0.35), 0.30), outline=False)
    _ell(ctx, 0.5, 1.0, 1.3, 0.8, mix(skin, (1, 1, 1), 0.25), outline=False)   # gò má sáng
    # râu quai nón: chỉ ở hàm dưới, để lộ miệng và gò má
    _poly(ctx, [(-4.6, 4.0), (-2.0, 7.8), (3.0, 9.0), (6.6, 8.0), (6.2, 9.4),
                (4.4, 11.6), (0.2, 12.4), (-4.2, 9.4)], BEARD, lw=0.6)
    _seg(ctx, (-2.2, 9.8), (1.2, 11.0), 0.6, mix(BEARD, (1, 1, 1), 0.2), outline=False)
    # ria mép nằm trên miệng
    _seg(ctx, (2.4, 3.0), (6.6, 2.9), 1.5, BEARD, outline=False)
    # lông mày
    iy, oy, th = BROWS.get(expr, BROWS["neutral"])
    _seg(ctx, (1.0, iy), (7.0, oy), th, BROW, outline=False)
    # mắt: lòng trắng, mí trên, con ngươi
    s = 1.2 if expr == "fear" else 1.0
    ex, ey = 3.6, 0.7
    _ell(ctx, ex, ey, 2.7 * s, 1.9 * s, (0.97, 0.95, 0.90), lw=0.6)
    lid = {"angry": 1.2, "determined": 0.9, "sad": -0.7, "smile": 0.2, "shout": 0.6}.get(expr, 0.0)
    lx, ly = look
    _circle(ctx, ex + lx, ey + ly, 1.25, (0.08, 0.05, 0.04), outline=False)
    _circle(ctx, ex + lx - 0.4, ey + ly - 0.5, 0.4, (1, 1, 1), outline=False)
    # mí trên vẽ sau con ngươi, chỉ che một phần
    _poly(ctx, [(ex - 2.7, ey - 0.8), (ex + 2.7, ey - 0.8 - lid), (ex + 2.7, ey - 2.0 - lid),
                (ex - 2.7, ey - 2.0)], skin, outline=False)
    _seg(ctx, (ex - 2.7, ey - 1.0 - lid * 0.2), (ex + 2.6, ey - 1.0 - lid * 0.8), 0.9, LID, outline=False)
    _seg(ctx, (ex - 2.0, ey + 2.1), (ex + 2.0, ey + 2.1), 0.5, shade(skin, 0.75), outline=False)  # bọng mắt
    # sống mũi, cánh mũi
    _seg(ctx, (5.8, 0.6), (7.4, 2.6), 1.0, shade(skin, 0.7), outline=False)
    _seg(ctx, (5.8, 3.1), (4.9, 3.2), 0.8, shade(skin, 0.55), outline=False)
    if expr in ("angry", "determined", "shout"):
        for i in range(2):
            _seg(ctx, (1.6 + i * 1.6, -3.6), (3.2 + i * 1.6, -3.0), 0.7, shade(skin, 0.5), outline=False)
    _mouth(ctx, mouth, expr, skin)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    kit = dict(kit)
    kit.setdefault("mu", "pointed_iron")
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    navy = hex2rgb(META["mau"])
    p = pose(anim, ph, "slash")
    lean = p["lean"]
    hip = (0.0, -50 - p["bob"]) if not p["sit"] else (0.0, -28)
    sh = (hip[0] - 30 * math.sin(math.radians(lean)), hip[1] - 30 * math.cos(math.radians(lean)))
    head = (sh[0] - 12 * math.sin(math.radians(lean)), sh[1] - 12 * math.cos(math.radians(lean)))
    flap = 3.0 * math.sin(TAU * ph) if anim in ("walk", "run") else 0.0   # áo choàng bay theo nhịp

    _ground_shadow(ctx)

    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    _poly(ctx, [(sh[0] - 3, sh[1] - 2), (sh[0] + 4, sh[1]), (hip[0] - 14, hip[1] + 38),
                (hip[0] - 36 - flap, hip[1] + 30 + flap * 0.5)], shade(navy, 1.1))
    _rgba_poly(ctx, [(sh[0] + 4, sh[1]), (hip[0] - 14, hip[1] + 38), (hip[0] - 22, hip[1] + 36), (sh[0] + 1, sh[1] + 6)],
               0.28)
    ctx.restore()

    draw_human(ctx, kit, ("general" if _ARMED[0] else "civilian"), anim, ph, 1.0, cape=False, beard=False)

    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    ctx.translate(head[0], head[1])
    ctx.scale(1.15, 1.15)
    look = (-0.5, 0.8) if expr not in ("angry", "shout") else (0.3, 0.0)
    _circle(ctx, 0, 0, 9.5, skin, lw=0.8)
    _helmet(ctx, kit)
    _face(ctx, skin, expr, mouth, look)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh nửa người
def _bust(ctx, kit, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    navy = hex2rgb(META["mau"])
    armor = hex2rgb(kit.get("mau_giap", "#546E7A"))
    cloth = hex2rgb(kit.get("mau_ao", "#37474F"))
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    parch = (0.88, 0.80, 0.58)
    look = (-0.6, 1.0) if expr not in ("angry", "shout") else (0.2, 0.2)

    # áo choàng phía sau
    _poly(ctx, [(-72, -22), (72, -22), (84, 72), (-84, 72)], navy)
    # thân: mặt sáng trái, mặt tối phải
    _poly(ctx, [(-50, -22), (50, -22), (58, 72), (-58, 72)], cloth)
    _poly(ctx, [(-44, -20), (44, -20), (52, 72), (-52, 72)], armor, lw=2)
    _rgba_poly(ctx, [(18, -20), (44, -20), (52, 72), (18, 72)], 0.34)
    _rgba_poly(ctx, [(-44, -20), (-30, -20), (-34, 72), (-44, 72)], 0.14, (1, 1, 1))
    _poly(ctx, [(-22, -20), (22, -20), (0, 22)], cloth, lw=1.5)
    _seg(ctx, (0, -20), (0, 40), 2.5, trim, outline=False)
    for i in range(3):
        _seg(ctx, (-40, 10 + i * 18), (40, 10 + i * 18), 1.2, shade(armor, 0.7), outline=False)
    # đai lưng và khóa
    _poly(ctx, [(-50, 44), (54, 44), (55, 54), (-51, 54)], shade(cloth, 0.7), lw=1.6)
    _poly(ctx, [(-7, 42), (7, 42), (7, 56), (-7, 56)], trim, lw=1.4)
    _rgba_poly(ctx, [(18, 44), (54, 44), (55, 54), (18, 54)], 0.25)
    # vai giáp: mặt sáng (trên-trái) và mặt tối (dưới-phải)
    _poly(ctx, [(-62, -30), (-34, -30), (-30, -6), (-58, 0), (-64, -12)], armor, lw=2)
    _poly(ctx, [(-40, -30), (-34, -30), (-30, -6), (-38, -8)], shade(armor, 0.6), outline=False)
    _poly(ctx, [(30, -30), (60, -30), (62, -8), (34, -4)], shade(armor, 0.82), lw=2)
    _rgba_poly(ctx, [(44, -30), (60, -30), (62, -8), (48, -10)], 0.34)
    # cổ và bóng dưới cằm
    _poly(ctx, [(-12, -42), (12, -42), (14, -18), (-14, -18)], shade(skin, 0.92), lw=1.5)
    _rgba_poly(ctx, [(-12, -42), (12, -42), (14, -32), (-12, -32)], 0.40)

    # cánh tay cầm bản đồ
    _seg(ctx, (-44, -12), (-50, 16), 16, cloth)
    _seg(ctx, (-50, 16), (-48, 34), 13, cloth)
    _poly(ctx, [(-80, 6), (-40, 2), (-34, 58), (-76, 66)], parch, lw=2)
    _rgba_poly(ctx, [(-50, 3), (-40, 2), (-34, 58), (-46, 60)], 0.2, (0.3, 0.2, 0.05))
    for i in range(4):
        _seg(ctx, (-76 + i * 1.5, 18 + i * 11), (-38 + i * 1.2, 14 + i * 11), 1.1, (0.5, 0.4, 0.25), outline=False)
    _seg(ctx, (-72, 50), (-52, 36), 2.5, trim, outline=False)
    _circle(ctx, -52, 36, 3, trim, outline=False)
    _circle(ctx, -50, 40, 7.5, skin, lw=1.5)

    # đầu: khung (0,-62), tỉ lệ 2,74
    ctx.save()
    ctx.translate(0, -62)
    ctx.scale(2.74, 2.74)
    _circle(ctx, -8.5, 1, 2.2, shade(skin, 0.95), lw=0.8)
    _circle(ctx, 0, 0, 9.5, skin, lw=0.9)
    ctx.arc(0, 0, 9.5, -math.pi / 2, math.pi / 2)
    ctx.close_path()
    ctx.set_source_rgba(0.25, 0.12, 0.05, 0.36)
    ctx.fill()
    _helmet(ctx, kit)
    _face(ctx, skin, expr, mouth, look)
    ctx.restore()


def _draw_impl(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Tôn Toàn Hưng.
    view="full": toàn thân, gốc chạm đất. anim: idle|walk|run|attack|die|dead.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao ~60 đơn vị.
    expr: neutral|angry|determined|sad|shout|smile|fear.
    mouth: X|A|E|I|O|U|F (khẩu hình tiếng Việt)."""
    expr = expr if expr in EXPRS else "neutral"
    mouth = mouth if mouth in VISEMES else "X"
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", armed=True):
    """như _draw_impl; armed=False: cất vũ khí (cảnh trong nhà, đời thường)."""
    _ARMED[0] = bool(armed)
    try:
        return _draw_impl(ctx, kit, anim, ph, view, expr, mouth)
    finally:
        _ARMED[0] = True
