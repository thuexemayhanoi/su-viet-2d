# -*- coding: utf-8 -*-
"""NV076 - Hoàng tử Hoằng Chân (Đại Việt nhà Lý, năm 1077).
Tướng trẻ, giáp đỏ, cầm kiếm, quân phục K14. Vẽ bằng cairo, không đọc file, không random."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, _helmet, _weapon, pose,
                        hex2rgb, shade, mix, OUTLINE)

_ARMED = [True]     # draw(..., armed=False): cảnh trong nhà / đời thường → cất vũ khí


def _weapon_if(*args, **kw):
    if _ARMED[0]:
        return _weapon(*args, **kw)

META = {"id": "NV076", "ten": "Hoàng tử Hoằng Chân", "height": 1.0}

CHAR_RED = hex2rgb("#B03A2E")
DARK = (0.10, 0.07, 0.05)
HAIR = (0.08, 0.06, 0.05)
MOUTH_IN = (0.22, 0.05, 0.05)
TEETH = (0.97, 0.96, 0.92)
TAU = math.tau
HR = 9.5

# lông mày: (lệch đầu trong, lệch đầu ngoài) theo biểu cảm; giá trị lớn hơn để đọc từ xa
EXPR_BROW = {
    "neutral": (0.0, 0.0), "angry": (0.18, -0.10), "determined": (0.08, 0.02),
    "sad": (-0.16, 0.02), "shout": (0.06, -0.08), "smile": (-0.02, -0.03),
    "fear": (-0.14, -0.16),
}
# chiều cao mắt theo biểu cảm
EXPR_EYE = {"neutral": 0.10, "angry": 0.05, "determined": 0.07, "sad": 0.08,
            "shout": 0.13, "smile": 0.0, "fear": 0.15}
VISEME = {"A": (0.15, 0.22), "E": (0.21, 0.08), "I": (0.18, 0.045),
          "O": (0.11, 0.14), "U": (0.075, 0.075)}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ln(ctx, pts, w, rgb, cap=1):
    ctx.set_line_cap(cap)
    ctx.set_line_width(w)
    _c(ctx, rgb)
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.stroke()


def _quad(ctx, p0, q, p1, w, rgb, cap=1):
    c1 = (p0[0] + 2 / 3 * (q[0] - p0[0]), p0[1] + 2 / 3 * (q[1] - p0[1]))
    c2 = (p1[0] + 2 / 3 * (q[0] - p1[0]), p1[1] + 2 / 3 * (q[1] - p1[1]))
    ctx.set_line_cap(cap)
    ctx.set_line_width(w)
    _c(ctx, rgb)
    ctx.move_to(*p0)
    ctx.curve_to(c1[0], c1[1], c2[0], c2[1], p1[0], p1[1])
    ctx.stroke()


def _ellipse(ctx, x, y, rx, ry, rgb, lw=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb)
    if lw:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


# ---------------------------------------------------------------- khuôn mặt
def _face(ctx, expr, mouth, skin):
    """Mặt nghiêng phải. Gốc = tâm đầu, đơn vị = HR px (đã scale ngoài)."""
    ctx.save()
    ctx.scale(HR, HR)
    # đĩa mặt
    _circle(ctx, 0, 0, 1.0, skin, lw=0.2)
    ctx.save()
    ctx.arc(0, 0, 1.0, 0, TAU)
    ctx.clip()
    # bóng khối bên phải (ánh sáng từ trên trái): vùng tối lệch phải
    _ellipse(ctx, 0.62, 0.05, 0.55, 1.05, shade(skin, 0.80))
    # bóng dưới cằm/cổ
    _ellipse(ctx, 0.2, 1.02, 0.9, 0.26, shade(skin, 0.70))
    # tóc gáy: chỉ là dải hẹp phía sau, nằm trong đầu
    ctx.new_path()
    ctx.arc(0, 0, 1.0, math.radians(120), math.radians(235))
    ctx.arc_negative(0, 0, 0.78, math.radians(235), math.radians(120))
    ctx.close_path()
    _c(ctx, HAIR)
    ctx.fill()
    ctx.restore()
    # tai
    _ellipse(ctx, -0.2, 0.12, 0.18, 0.24, shade(skin, 0.86), lw=0.1)
    # sáng trán-má
    _ellipse(ctx, -0.3, -0.25, 0.26, 0.18, mix(skin, (1, 1, 1), 0.28))
    # mũi: sống mũi và cánh mũi
    _ln(ctx, [(0.50, -0.12), (0.74, 0.12), (0.95, 0.20), (0.66, 0.30)], 0.09, DARK)
    # mắt và lông mày
    eh = EXPR_EYE.get(expr, 0.10)
    a, b = EXPR_BROW.get(expr, (0.0, 0.0))
    ey = 0.0
    for ex in (0.18, 0.5):
        if expr == "smile":
            _quad(ctx, (ex - 0.11, ey + 0.03), (ex, ey - 0.14), (ex + 0.11, ey + 0.03), 0.09, DARK)
        else:
            _ellipse(ctx, ex, ey, 0.10, max(eh, 0.04), DARK)
            _ellipse(ctx, ex - 0.035, ey - eh * 0.4, 0.03, 0.03, (1, 1, 1))
        by = -0.20
        _ln(ctx, [(ex - 0.15, by + a), (ex + 0.14, by + b)], 0.12, DARK)
    # miệng
    mx, my = 0.56, 0.50
    if mouth in VISEME:
        rx, ry = VISEME[mouth]
        if expr == "shout":
            ry *= 1.3
        _ellipse(ctx, mx, my, rx, ry, MOUTH_IN, lw=0.08)
    elif mouth == "F":          # răng trên chạm môi dưới, nằm trong miệng
        _ellipse(ctx, mx, my + 0.04, 0.15, 0.07, MOUTH_IN, lw=0.07)
        ctx.save()
        ctx.rectangle(mx - 0.14, my - 0.04, 0.28, 0.05)
        ctx.clip()
        _ellipse(ctx, mx, my + 0.04, 0.15, 0.07, TEETH)
        ctx.restore()
    else:                       # X: ngậm môi (m, b, p) -> theo biểu cảm
        if expr == "shout":
            _ellipse(ctx, mx, my, 0.14, 0.16, MOUTH_IN, lw=0.08)
        elif expr == "fear":
            _ellipse(ctx, mx, my, 0.08, 0.11, MOUTH_IN, lw=0.07)
        elif expr == "smile":
            _quad(ctx, (mx - 0.16, my - 0.07), (mx, my + 0.14), (mx + 0.16, my - 0.07), 0.09, DARK)
        elif expr in ("sad", "angry"):
            _quad(ctx, (mx - 0.16, my + 0.06), (mx, my - 0.10), (mx + 0.16, my + 0.06), 0.09, DARK)
        else:
            _ln(ctx, [(mx - 0.14, my), (mx + 0.14, my)], 0.09, DARK)
    ctx.restore()


def _head(ctx, k, expr, mouth, kit):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    ctx.save()
    ctx.scale(k, k)
    _face(ctx, expr, mouth, skin)
    _helmet(ctx, kit.get("mu", "conical_bronze"), 0, 0, kit)
    ctx.restore()


# ---------------------------------------------------------------- chi tiết cơ thể
def _leg(ctx, hip, lg, col):
    k = _pt(hip, lg[0], 25)
    f = _pt(k, lg[0] - lg[1], 24)
    _seg(ctx, hip, k, 9, col)
    _seg(ctx, k, f, 8, col)
    _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)], DARK, lw=1)


def _arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    _seg(ctx, sh, e, 7, col)
    _seg(ctx, e, h, 6, col)
    _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
    return h, a[0] + a[1]


def _shadow(ctx, w):
    """bóng đổ dưới chân (ánh sáng từ trên)."""
    ctx.save()
    ctx.scale(w, 7)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.28)
    ctx.fill()


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    p = pose(anim, ph, "slash")
    cloth = hex2rgb(kit.get("mau_ao", "#C62828"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD600"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    pants = shade(cloth, 0.6)
    fallen = p["rot"] < -60
    _shadow(ctx, 90 if fallen else 55)

    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 13)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    # tay xa + kiếm (sau thân)
    hB, aB = _arm(ctx, sh, p["armB"], shade(cloth, 0.8), skin)
    _weapon_if(ctx, "sword", hB, aB, kit)
    _leg(ctx, hip, p["legB"], shade(pants, 0.85))

    # áo choàng đỏ (sau lưng)
    _poly(ctx, [(sh[0] - 3, sh[1] - 2), (sh[0] + 4, sh[1]), (hip[0] - 14, hip[1] + 36),
                (hip[0] - 34, hip[1] + 28)], shade(CHAR_RED, 0.75))

    # thân áo + giáp đỏ
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, cloth)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, CHAR_RED, lw=1.5)
    for i in range(1, 3):
        t = i / 3
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1.2, trim, outline=False)
    # ánh sáng trái, bóng phải
    _seg(ctx, mix(vest[0], vest[3], 0.2), mix(vest[0], vest[3], 0.8), 2.5,
         mix(CHAR_RED, (1, 1, 1), 0.35), outline=False)
    _seg(ctx, vest[1], vest[2], 3, shade(CHAR_RED, 0.6), outline=False)
    # váy giáp
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] - 15, hip[1] + 16)], shade(CHAR_RED, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, trim, outline=False)
    _leg(ctx, hip, p["legF"], pants)

    # đầu
    ctx.save()
    ctx.translate(head[0], head[1])
    _head(ctx, 1.0, expr, mouth, kit)
    ctx.restore()

    # tay gần + vai giáp
    hF, aF = _arm(ctx, sh, p["armF"], cloth, skin)
    _circle(ctx, sh[0], sh[1], 6.5, CHAR_RED, lw=1.5)
    _circle(ctx, sh[0], sh[1], 2.2, trim, outline=False)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh nửa người
def _bust(ctx, kit, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#C62828"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD600"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    bob = 1.2 * math.sin(TAU * ph)
    ctx.translate(0, bob)

    # áo vải phía dưới
    _poly(ctx, [(-62, -26), (62, -26), (72, 60), (-72, 60)], cloth)
    _seg(ctx, (-60, -24), (60, -24), 2, shade(cloth, 0.7), outline=False)
    # cổ + bóng cổ dưới cằm (ánh sáng từ trên trái)
    _poly(ctx, [(-11, -48), (11, -48), (12, -26), (-12, -26)], shade(skin, 0.9), lw=2)
    _poly(ctx, [(-11, -48), (11, -48), (11, -40), (-11, -40)], shade(skin, 0.72), outline=False)
    # giáp đỏ ngực
    _poly(ctx, [(-52, -22), (52, -22), (40, 40), (-40, 40)], CHAR_RED, lw=2)
    _seg(ctx, (-52, -22), (52, -22), 4, trim, outline=False)
    for y in (2, 18, 34):
        _seg(ctx, (-44 + y * 0.1, y), (44 - y * 0.1, y), 1.5, trim, outline=False)
    _seg(ctx, (-40, -18), (-30, 30), 6, mix(CHAR_RED, (1, 1, 1), 0.35), outline=False)
    _seg(ctx, (40, -18), (32, 36), 8, shade(CHAR_RED, 0.6), outline=False)
    # vai giáp
    for sx in (-52, 52):
        _circle(ctx, sx, -20, 16, CHAR_RED, lw=2)
        _seg(ctx, (sx - 10, -26), (sx + 4, -34), 2, trim, outline=False)
    # đầu (tâm -62, cao ~60 đơn vị)
    ctx.save()
    ctx.translate(0, -62)
    _head(ctx, 3.16, expr, mouth, kit)
    ctx.restore()


# ---------------------------------------------------------------- API
def _draw_impl(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc tại điểm chạm đất, 100 đơn vị = 1,8 m.
       view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao ~60 đơn vị.
       expr: neutral | angry | determined | sad | shout | smile | fear
       mouth: X | A | E | I | O | U | F"""
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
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
