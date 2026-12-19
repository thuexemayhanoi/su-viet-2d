# -*- coding: utf-8 -*-
"""NV183 Ô Đại Kinh — Tổng binh đạo Vân Nam (Thanh, Tết Kỷ Dậu 1789).

Cưỡi ngựa, kiếm và khiên gỗ, giáp lam (#1B2631), bím tóc Mãn, ria mép ngắn.
view="full": gốc ở điểm chạm đất. view="bust": gốc ở giữa ngực, đầu cao ~60 đơn vị.
Nguồn sáng: trên-trái. Chỉ dùng math, cairo và hàm tiện ích của engine.rig."""
import math
from engine.rig import (_poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE,
                        draw_human, draw_horse, _helmet, pose)

META = {"id": "NV183", "ten": "Ô Đại Kinh", "height": 1.0}

CHAR_MAU = "#1B2631"
RIDER = "sword_shield"
TAU = math.tau
INK = (0.12, 0.08, 0.06)
LIGHT_SHADOW = (0.0, 0.0, 0.0)
WHITE = (0.97, 0.96, 0.93)
RIM = (1.0, 0.93, 0.78)

BROW = {
    "neutral":    [(1.2, -3.2), (6.6, -3.4)],
    "angry":      [(1.2, -4.6), (6.6, -1.2)],
    "determined": [(1.2, -2.8), (6.6, -2.6)],
    "sad":        [(1.2, -1.0), (6.6, -4.8)],
    "shout":      [(1.2, -5.4), (6.6, -5.4)],
    "smile":      [(1.2, -3.6), (6.6, -4.2)],
    "fear":       [(1.2, -5.6), (4.0, -6.8), (6.6, -5.6)],
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _line(ctx, pts, w, rgb=INK):
    ctx.set_line_cap(1)
    ctx.set_line_join(1)
    ctx.set_line_width(w)
    _c(ctx, rgb)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.stroke()


def _ell(ctx, x, y, rx, ry, rgb, a=1.0):
    ctx.new_path()
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    ctx.fill()


def _eye(ctx, expr):
    ex, ey = 3.6, -0.9
    if expr == "smile":
        _ell(ctx, ex, ey + 0.2, 1.9, 1.3, WHITE)
        _ell(ctx, ex + 0.3, ey + 0.5, 1.0, 0.8, INK)
        _line(ctx, [(ex - 2.2, ey - 0.6), (ex, ey - 2.1), (ex + 2.2, ey - 0.6)], 1.3)
        return
    rx, ry = (2.3, 2.0) if expr in ("fear", "shout") else (2.0, 1.6)
    _ell(ctx, ex, ey, rx, ry, WHITE)
    _ell(ctx, ex, ey, rx, ry, (0.55, 0.5, 0.45), 0.25)       # bóng mắt trên
    dy = 0.5 if expr == "sad" else 0.0
    pr = 1.2 if expr in ("fear", "shout") else 1.05
    _ell(ctx, ex + 0.3, ey + dy + 0.1, pr, pr + 0.1, INK)
    _ell(ctx, ex + 0.8, ey + dy - 0.5, 0.4, 0.4, WHITE)      # điểm sáng mắt
    if expr == "angry":
        _line(ctx, [(ex - 2.8, ey - 2.6), (ex + 2.0, ey - 0.8)], 1.6)
    elif expr == "determined":
        _line(ctx, [(ex - 2.2, ey - 1.4), (ex + 2.2, ey - 1.3)], 1.4)
    elif expr == "sad":
        _line(ctx, [(ex - 2.0, ey - 0.8), (ex + 2.0, ey - 1.9)], 1.1)
    elif expr == "fear":
        _line(ctx, [(ex - 2.4, ey - 2.0), (ex + 2.4, ey - 2.0)], 1.0)


def _mouth(ctx, v, expr, skin):
    """Khẩu hình tiếng Việt, đặt thấp dưới ria mép, phóng 1.05 lần."""
    lip = shade(skin, 0.7)
    ctx.save()
    ctx.translate(4.4, 6.6)
    ctx.scale(1.05, 1.05)
    if expr == "shout" and v == "X":
        _ell(ctx, 0, 0, 2.0, 2.8, lip)
        _ell(ctx, 0, 0.3, 1.4, 2.2, INK)
    elif v == "A":
        _ell(ctx, 0, 0, 2.2, 3.0, lip)
        _ell(ctx, 0, 0.4, 1.6, 2.4, INK)
        _ell(ctx, 0, 1.6, 1.1, 0.6, (0.75, 0.35, 0.35))
    elif v == "E":
        _ell(ctx, 0, 0, 3.4, 1.9, lip)
        _ell(ctx, 0, 0.1, 2.6, 1.3, INK)
        _line(ctx, [(-2.0, -0.6), (2.0, -0.6)], 0.6, WHITE)  # răng trên
    elif v == "I":
        _line(ctx, [(-4.0, 0), (3.6, -0.4)], 2.0, INK)
        _line(ctx, [(-3.0, 0.9), (2.8, 0.9)], 0.8, lip)
    elif v == "O":
        _ell(ctx, -0.4, 0, 2.8, 3.0, lip)
        _ell(ctx, -0.4, 0, 1.7, 2.0, INK)
    elif v == "U":
        _ell(ctx, 1.4, 0, 2.9, 2.3, lip)
        _ell(ctx, 1.4, 0, 1.3, 1.1, INK)
        _line(ctx, [(-1.6, -2.6), (3.6, -2.6)], 0.6, shade(skin, 0.5))
    elif v == "F":
        _poly(ctx, [(-2.8, -2.2), (2.8, -2.2), (2.8, 0.0), (-2.8, 0.0)], WHITE, outline=False)
        _ell(ctx, 0.2, 1.2, 3.0, 1.3, lip)
        _line(ctx, [(-3.0, 1.0), (3.0, 1.0)], 0.9, INK)
    else:
        lift = 1.0 if expr == "smile" else (-1.0 if expr in ("sad", "fear") else 0.0)
        _line(ctx, [(-2.0, -lift), (0, 0), (3.0, -lift)], 1.8, INK)
        _line(ctx, [(-0.8, 1.2), (0, 1.4), (2.4, 1.2)], 0.9, lip)
        if expr == "smile":
            _line(ctx, [(-2.0, -lift), (-2.5, -lift - 1.0)], 1.0, INK)
    ctx.restore()


def _shading(ctx, expr, skin):
    """Bóng vành mũ, bóng mũi, nếp má: nguồn sáng trên-trái."""
    _poly(ctx, [(-8, -4), (8, -4), (8, -2.4), (-8, -2.4)], shade(skin, 0.7), outline=False)
    _line(ctx, [(5.6, -0.4), (6.2, 0.9)], 0.5, shade(skin, 0.6))
    if expr == "smile":
        _line(ctx, [(4.4, 2.6), (5.0, 5.0)], 0.8, shade(skin, 0.6))
    if expr in ("angry", "determined", "shout"):
        _line(ctx, [(3.0, 0.8), (3.8, 2.4)], 0.9, shade(skin, 0.6))
    if expr in ("sad", "fear"):
        _line(ctx, [(3.2, 1.0), (3.4, 3.4)], 0.7, shade(skin, 0.7))


def _face(ctx, expr, mouth, skin):
    """Mặt trong hệ đầu (tâm 0,0; bán kính 10; quay sang phải)."""
    _line(ctx, [(-5.5, -0.5), (-8.5, 6.0), (-8.0, 13.0)], 2.6)        # bím tóc
    _ell(ctx, -1.0, 0.8, 2.0, 2.6, shade(skin, 0.82))                 # tai
    _ell(ctx, 2.6, 2.6, 2.2, 1.4, mix(skin, (0.9, 0.5, 0.4), 0.28))   # má hồng
    _line(ctx, BROW.get(expr, BROW["neutral"]), 2.1)                  # lông mày
    _eye(ctx, expr)
    _line(ctx, [(5.6, -1.6), (7.4, 0.9), (5.4, 1.6)], 1.2)            # mũi
    _line(ctx, [(4.4, 3.2), (7.0, 3.0)], 1.8)                         # ria mép ngắn, trên môi
    _shading(ctx, expr, skin)
    _mouth(ctx, mouth, expr, skin)
    _line(ctx, [(2.0, 8.4), (5.4, 8.8), (7.2, 7.4)], 0.6, shade(skin, 0.6))


def _bust(ctx, k, expr, mouth, skin, ph):
    cloth = hex2rgb(k.get("mau_ao", "#1565C0"))
    armor = hex2rgb(CHAR_MAU)
    trim = hex2rgb(k.get("mau_vien", "#FFFFFF"))
    breath = 0.6 * math.sin(TAU * ph)
    ctx.save()
    ctx.translate(0, -60)
    ctx.scale(2.0, 2.0)
    _ell(ctx, 3, 33 + breath, 27, 3.5, LIGHT_SHADOW, 0.3)
    _poly(ctx, [(-16, 10), (16, 10), (26, 30 + breath), (-26, 30 + breath)], armor)
    _poly(ctx, [(4, 10), (16, 10), (26, 30 + breath), (10, 30 + breath)], shade(armor, 0.62), outline=False)
    _line(ctx, [(-24, 14), (-22, 28 + breath)], 1.2, mix(armor, (1, 1, 1), 0.32))
    for i in range(3):
        y = 16 + i * 5 + breath
        _line(ctx, [(-22 + i, y), (22 - i, y)], 0.7, shade(armor, 0.6))
        _line(ctx, [(-21 + i, y - 0.9), (21 - i, y - 0.9)], 0.4, mix(armor, (1, 1, 1), 0.2))
    _poly(ctx, [(-24, 12), (-16, 10), (-16, 17), (-25, 19)], cloth)
    _poly(ctx, [(24, 12), (16, 10), (16, 17), (25, 19)], shade(cloth, 0.68))
    _line(ctx, [(-15, 10), (0, 17), (15, 10)], 1.6, trim)
    _poly(ctx, [(-4, 6), (4, 6), (5, 13), (-5, 13)], shade(skin, 0.88), outline=False)
    _poly(ctx, [(-3, 6), (5, 6), (5, 10), (-3, 10)], shade(skin, 0.7), outline=False)
    _circle(ctx, 0, 0, 10, skin)
    _circle(ctx, -2.5, -2.5, 6.5, mix(skin, (1, 1, 1), 0.18), outline=False)
    _circle(ctx, 3.5, 3, 9, shade(skin, 0.84), outline=False)
    ctx.new_path(); ctx.arc(0, 0, 9.6, -2.4, -0.8)
    _c(ctx, RIM, 0.8); ctx.set_line_width(1.1); ctx.stroke()
    _helmet(ctx, k.get("mu", "qing_cap"), 0, 0, k)
    _face(ctx, expr, mouth, skin)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    k = dict(kit)
    k["mau_giap"] = CHAR_MAU
    k.setdefault("khien", "rect_wood")
    skin = hex2rgb(k.get("mau_da", "#D9B38C"))
    if view == "bust":
        _bust(ctx, k, expr, mouth, skin, ph)
        return
    ctx.save()
    wide = 125 if anim in ("run", "attack") else 105
    _ell(ctx, 8, 3, wide, 13, LIGHT_SHADOW, 0.28)
    if anim in ("die", "dead"):
        draw_human(ctx, k, RIDER, anim, ph)
        ctx.restore()
        return
    draw_horse(ctx, k, anim, ph, rider_unit=RIDER)
    bob = (6 if anim in ("run", "attack") else 2) * abs(math.sin(TAU * ph))
    nod = 2.0 * math.sin(TAU * ph * (2 if anim in ("run", "attack") else 1))
    lean = pose("attack", ph, "slash")["lean"] if anim == "attack" else 0.0
    sh = _pt((0, -28), 180 + lean, 30)
    hd = _pt(sh, 180 + lean, 12)
    ctx.translate(-4 + hd[0], -70 - bob + hd[1] + nod)
    ctx.scale(1.25, 1.25)                          # cỡ mặt khớp đầu của rig hơn
    ctx.rotate(math.radians(lean * 0.5))
    _face(ctx, expr, mouth, skin)
    ctx.restore()
