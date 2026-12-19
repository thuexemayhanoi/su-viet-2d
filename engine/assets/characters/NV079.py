# -*- coding: utf-8 -*-
"""NV079 - Lưu Kỷ, thủ lĩnh Quảng Nguyên (1075), phe Đại Việt (Lý).
Vẽ bằng cairo theo phong cách cắt giấy "Sử Việt 2D".
Nguồn sáng: mặt trời buổi sáng chiếu từ phía trên-trái, mặt phải tối hơn.
Thủ lĩnh miền núi: khăn chít đầu màu nâu #784212 kèm lông chim, râu quai nón đen, sash nâu.
"""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE,
                        draw_human, pose, UNIT_TYPES)

META = {"id": "NV079", "ten": "Lưu Kỷ", "height": 1.0}

TAU = math.tau
CHIEF_HEX = "#784212"
HAIR = (0.11, 0.08, 0.06)
BEARD = (0.14, 0.10, 0.07)
DARK = (0.22, 0.07, 0.06)
TEETH = (0.97, 0.95, 0.90)
LIP = (0.62, 0.30, 0.24)
SHADOW = (0.12, 0.06, 0.03)
EXPRS = ("neutral", "angry", "determined", "sad", "shout", "smile", "fear")
MOUTHS = ("X", "A", "E", "I", "O", "U", "F")

# (dy đuôi mày, dy đầu mày) - dương là xuống
BROW = {"neutral": (0, -1), "angry": (-3, 6), "determined": (2, 3), "sad": (-1, -6),
        "shout": (-5, -5), "smile": (-2, 1), "fear": (-5, -5)}
# chiều cao mắt
EYE_H = {"neutral": 3.8, "angry": 2.6, "determined": 2.8, "sad": 3.2,
         "shout": 5.0, "smile": 1.6, "fear": 5.4}
# độ nghiêng mí (âm: đuôi mắt xệ, dương: đầu mắt xệ)
LID_T = {"neutral": 0.0, "angry": 2.2, "determined": 0.0, "sad": -2.0,
         "shout": 0.0, "smile": 0.0, "fear": -1.0}
# độ dịch khóe miệng (dương: khóe xuống)
CORNER = {"neutral": 0.0, "angry": 2.5, "determined": 0.5, "sad": 3.5,
          "shout": 0.0, "smile": -2.5, "fear": 1.0}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _shade_side(ctx, pts, x_split, alpha=0.30):
    """Phủ bóng tối cho phần bên phải (x > x_split), giới hạn trong đa giác."""
    ctx.save()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.clip()
    ctx.rectangle(x_split, -400, 400, 800)
    _c(ctx, SHADOW, alpha)
    ctx.fill()
    ctx.restore()


def _lit_path(ctx, pts, col, x_split, lw=2.0):
    """Đa giác có mặt tối bên phải."""
    _poly(ctx, pts, col, lw=lw)
    _shade_side(ctx, pts, x_split)


def _lit_circle(ctx, x, y, r, col, x_split, lw=2.0):
    _circle(ctx, x, y, r, col, lw=lw)
    ctx.save()
    ctx.new_path()
    ctx.arc(x, y, r, 0, TAU)
    ctx.clip()
    ctx.rectangle(x_split, y - r - 2, 2 * r + 4, 2 * r + 4)
    _c(ctx, SHADOW, 0.30)
    ctx.fill()
    ctx.restore()


def _ground(ctx, w, x_off=0.0):
    """Bóng đổ dưới chân, lệch nhẹ về phía sau theo nguồn sáng trên-trái."""
    ctx.save()
    ctx.new_path()
    ctx.translate(x_off, 0)
    ctx.scale(w, w * 0.14)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, (0, 0, 0), 0.28)
    ctx.fill()


def _ellipse_path(ctx, cx, cy, rx, ry):
    ctx.new_path()
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()


def _open(ctx, cx, cy, rx, ry, teeth=True):
    """Khoang miệng mở: viền môi màu hồng, hốc tối, răng trên tùy chọn."""
    _ellipse_path(ctx, cx, cy, rx + 0.8, ry + 0.8)
    _c(ctx, LIP)
    ctx.fill_preserve()
    ctx.set_line_width(1.0)
    _c(ctx, OUTLINE)
    ctx.stroke()
    _ellipse_path(ctx, cx, cy, rx, ry)
    _c(ctx, DARK)
    ctx.fill()
    if teeth:
        ctx.save()
        _ellipse_path(ctx, cx, cy, rx, ry)
        ctx.clip()
        ctx.rectangle(cx - rx, cy - ry, 2 * rx, ry * 0.5)
        _c(ctx, TEETH)
        ctx.fill()
        ctx.restore()


def _mouth(ctx, kind, cx, cy, expr):
    """Khẩu hình tiếng Việt, kết hợp với biểu cảm."""
    c = CORNER.get(expr, 0.0)
    s = 1.3 if expr == "shout" else (1.1 if expr == "fear" else 1.0)
    if kind == "X":          # ngậm: m, b, p - môi khép, viền sáng
        ctx.new_path()
        ctx.move_to(cx - 8, cy + c)
        ctx.curve_to(cx - 3, cy - 1.0, cx + 3, cy - 1.0, cx + 8, cy + c)
        ctx.set_line_width(2.6)
        _c(ctx, OUTLINE)
        ctx.stroke()
        ctx.new_path()
        ctx.move_to(cx - 6, cy + 1.6 + c * 0.5)
        ctx.curve_to(cx - 2, cy + 2.8, cx + 2, cy + 2.8, cx + 6, cy + 1.6 + c * 0.5)
        ctx.set_line_width(1.6)
        _c(ctx, LIP)
        ctx.stroke()
    elif kind == "A":        # a, ă, â: há to
        _open(ctx, cx, cy + c * 0.3, 7.5 * s, 6.0 * s, teeth=True)
    elif kind == "E":        # e, ê: miệng dẹt rộng
        _open(ctx, cx, cy + c * 0.3, 8.0 * s, 3.6 * s, teeth=True)
    elif kind == "I":        # i, y: cười hẹp, lộ răng
        _open(ctx, cx, cy + c * 0.5, 8.5, 2.4, teeth=True)
    elif kind == "O":        # o, ô, ơ: tròn
        _open(ctx, cx, cy + 0.5, 4.4 * s, 5.0 * s, teeth=False)
    elif kind == "U":        # u, ư: chu môi
        _circle(ctx, cx, cy + 0.5, 5.4 * s, LIP, outline=True, lw=1.0)
        _circle(ctx, cx, cy + 0.5, 3.0 * s, DARK, outline=False)
    elif kind == "F":        # ph, v: răng trên chạm môi dưới
        ctx.rectangle(cx - 6, cy - 3.4, 12, 3.4)
        _c(ctx, TEETH)
        ctx.fill_preserve()
        ctx.set_line_width(0.9)
        _c(ctx, OUTLINE)
        ctx.stroke()
        _ellipse_path(ctx, cx, cy + 1.4, 6.8 * s, 2.8)
        _c(ctx, LIP)
        ctx.fill_preserve()
        ctx.set_line_width(1.2)
        _c(ctx, OUTLINE)
        ctx.stroke()


def _eye(ctx, ex, ey, expr, sgn, blink):
    """sgn = +1 cho mắt trái (đầu mắt ở phải), -1 cho mắt phải."""
    eh = 0.5 if blink else EYE_H.get(expr, 3.8)
    rx = 5.0
    _ellipse_path(ctx, ex, ey, rx, eh)
    _c(ctx, (0.96, 0.94, 0.90))
    ctx.fill_preserve()
    ctx.set_line_width(1.1)
    _c(ctx, OUTLINE)
    ctx.stroke()
    if not blink:
        r = min(2.7, eh)
        _circle(ctx, ex + sgn * 0.8, ey + 0.5, r, (0.06, 0.04, 0.03), outline=False)
        _circle(ctx, ex + sgn * 0.8 - 0.7, ey - 0.4, 0.8, (1, 1, 1), outline=False)
    # mí trên đậm
    t = LID_T.get(expr, 0.0)
    top = ey - eh
    outer = (ex - sgn * rx, top - t * 0.5)
    inner = (ex + sgn * rx, top + t)
    _seg(ctx, outer, inner, 2.2, HAIR, outline=False)


def _chief_wrap(ctx, hx, hy, r=9.5, trim_rgb=None, outline=True):
    """Khăn chít đầu nâu chủ + viền vàng + lông chim (dùng cho toàn thân và cận cảnh)."""
    chief = hex2rgb(CHIEF_HEX)
    trim = trim_rgb or (1.0, 0.84, 0.15)
    ctx.new_path()
    ctx.arc(hx, hy - 1, r + 0.6, math.pi * 1.05, math.pi * 1.95)
    ctx.arc_negative(hx, hy + 2, r - 3.6, math.pi * 1.95, math.pi * 1.05)
    ctx.close_path()
    _c(ctx, chief)
    ctx.fill_preserve()
    ctx.set_line_width(1.5)
    _c(ctx, OUTLINE)
    ctx.stroke()
    ctx.new_path()
    ctx.arc(hx, hy - 1, r - 1.2, math.pi * 1.12, math.pi * 1.88)
    ctx.set_line_width(1.5)
    _c(ctx, trim)
    ctx.stroke()
    feather = mix(trim, (1, 1, 1), 0.35)
    _seg(ctx, (hx + 3, hy - r), (hx + 10, hy - r - 14), 2.4, feather)
    _seg(ctx, (hx - 1, hy - r), (hx + 3, hy - r - 10), 1.8, mix(feather, chief, 0.3))


def _bust(ctx, kit, expr, mouth, ph):
    cloth = hex2rgb(kit.get("mau_ao", "#C62828"))
    armor = hex2rgb(kit.get("mau_giap", "#8D6E63"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD600"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    chief = hex2rgb(CHIEF_HEX)
    y0 = -1.2 * math.sin(TAU * ph)            # hít thở nhẹ

    def sh(pts):
        return [(x, y + y0) for x, y in pts]

    # thân áo
    _lit_path(ctx, sh([(-58, 8), (-56, -16), (-42, -30), (-16, -38),
                       (16, -38), (42, -30), (56, -16), (58, 8)]), cloth, 6)
    # giáp ngực
    _lit_path(ctx, sh([(-30, -37), (30, -37), (20, -12), (0, -4), (-20, -12)]), armor, 6, lw=1.5)
    _seg(ctx, (-20, -12 + y0), (20, -12 + y0), 2, trim, outline=False)
    # dải thắt lưng/sash nâu chủ
    _seg(ctx, (-44, -22 + y0), (30, 4 + y0), 6, chief)
    # cổ và bóng cằm
    _lit_path(ctx, sh([(-13, -42), (13, -42), (14, -30), (-14, -30)]), skin, 0, lw=1.5)
    _poly(ctx, [(-13, -50 + y0), (13, -50 + y0), (14, -36 + y0), (-14, -36 + y0)],
          shade(skin, 0.8), outline=False)

    hx, hy = 0.0, -66.0 + y0
    # tóc hai bên và sau gáy (đường viền đầu)
    _poly(ctx, [(-24, hy - 6), (-30, hy + 4), (-24, hy + 12), (-17, hy - 2)], HAIR)
    _poly(ctx, [(24, hy - 6), (30, hy + 4), (24, hy + 12), (17, hy - 2)], HAIR)
    # tai
    _circle(ctx, -27, hy + 3, 5.5, skin)
    _circle(ctx, 27, hy + 3, 5.5, skin)
    # đầu
    _lit_circle(ctx, hx, hy, 27, skin, 6)
    # khăn chít đầu nâu chủ (viền vàng, lông chim)
    ctx.new_path()
    ctx.arc(hx, hy, 27, math.radians(190), math.radians(350))
    ctx.arc_negative(hx, hy, 16, math.radians(350), math.radians(190))
    ctx.close_path()
    _c(ctx, chief)
    ctx.fill_preserve()
    ctx.set_line_width(1.6)
    _c(ctx, OUTLINE)
    ctx.stroke()
    ctx.new_path()
    ctx.arc(hx, hy, 21.5, math.radians(200), math.radians(340))
    ctx.set_line_width(2.0)
    _c(ctx, trim)
    ctx.stroke()
    feather = mix(trim, (1, 1, 1), 0.35)
    _seg(ctx, (hx + 8, hy - 26), (hx + 26, hy - 50), 3.2, feather)
    _seg(ctx, (hx + 4, hy - 26), (hx + 12, hy - 42), 2.4, mix(feather, chief, 0.3))
    # lông mày và mắt
    bo, bi = BROW.get(expr, (0, 0))
    _seg(ctx, (hx - 22, hy - 9 + bo), (hx - 5, hy - 9 + bi), 3.6, HAIR, outline=False)
    _seg(ctx, (hx + 5, hy - 9 + bi), (hx + 22, hy - 9 + bo), 3.6, HAIR, outline=False)
    blink = (ph % 1.0) > 0.94 and expr == "neutral"
    _eye(ctx, hx - 10, hy - 1, expr, +1, blink)
    _eye(ctx, hx + 10, hy - 1, expr, -1, blink)
    # mũi
    _seg(ctx, (hx + 2, hy + 6), (hx + 4, hy + 13), 3, shade(skin, 0.82), outline=False)
    _seg(ctx, (hx + 1, hy + 13), (hx + 6, hy + 13), 1.6, DARK, outline=False)
    # râu quai nón (vẽ trước, để hở vùng miệng)
    _poly(ctx, [(hx - 17, hy + 6), (hx + 17, hy + 6), (hx + 15, hy + 17),
                (hx, hy + 29), (hx - 15, hy + 17)], BEARD)
    # ria trên miệng
    _poly(ctx, [(hx - 9, hy + 10), (hx + 9, hy + 10), (hx + 7, hy + 13), (hx - 7, hy + 13)],
          BEARD, outline=False)
    # vùng da quanh miệng để khẩu hình đọc được
    _ellipse_path(ctx, hx, hy + 17, 11, 8.5)
    _c(ctx, mix(skin, LIP, 0.12))
    ctx.fill()
    # miệng
    _mouth(ctx, mouth if mouth in MOUTHS else "X", hx, hy + 17, expr if expr in CORNER else "neutral")
    # nếp nhăn má khi cười/giận
    if expr in ("smile", "angry", "shout"):
        _seg(ctx, (hx - 15, hy + 4), (hx - 18, hy + 11), 1.3, shade(skin, 0.7), outline=False)
        _seg(ctx, (hx + 15, hy + 4), (hx + 18, hy + 11), 1.3, shade(skin, 0.7), outline=False)


def _full(ctx, kit, anim, ph):
    """Toàn thân: cầm giáo, râu, khăn nâu chủ; dùng bộ động tác của engine."""
    k = dict(kit or {})
    k["mu"] = "none"      # khăn được vẽ riêng để giữ màu nâu #784212
    dying = anim in ("die", "dead")
    _ground(ctx, 80 if dying else 62, x_off=-6)
    atk = UNIT_TYPES["spear"][2]
    p = pose(anim, ph, atk)
    draw_human(ctx, k, "spear", anim, ph, 1.0, beard=True)
    if not dying:
        lean = p["lean"]
        hip = (0, -50 - p["bob"])
        sh_ = _pt(hip, 180 + lean, 30)
        head = _pt(sh_, 180 + lean, 12)
        _chief_wrap(ctx, head[0], head[1], 9.5)
        # râu vẽ lại ngắn trên cằm để khớp khăn nâu
        _poly(ctx, [(head[0] + 1, head[1] + 4), (head[0] + 8, head[1] + 3), (head[0] + 3, head[1] + 16)],
              BEARD, outline=False)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc tại điểm chạm đất, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
    anim: idle | walk | run | attack | die | dead ; ph: 0..1.
    expr: neutral | angry | determined | sad | shout | smile | fear.
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    kit = kit or {}
    if expr not in EXPRS:
        expr = "neutral"
    ph = float(ph) % 1.0
    ctx.save()
    try:
        if view == "bust":
            _bust(ctx, kit, expr, mouth, ph)
        else:
            _full(ctx, kit, anim, ph)
    finally:
        ctx.restore()
