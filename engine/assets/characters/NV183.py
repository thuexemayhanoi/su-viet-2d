# -*- coding: utf-8 -*-
"""NV183 Ô Đại Kinh — Tổng binh đạo Vân Nam (Thanh, Tết Kỷ Dậu 1789).

Cưỡi ngựa, kiếm và khiên gỗ, giáp lam (#1B2631), bím tóc Mãn, ria mép ngắn.
view="full": gốc ở điểm chạm đất. view="bust": gốc ở giữa ngực, đầu cao ~60 đơn vị.
Chỉ dùng math, cairo và các hàm tiện ích của engine.rig (không đọc file, không random)."""
import math
from engine.rig import (_poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE,
                        draw_human, draw_horse, _helmet, pose)

META = {"id": "NV183", "ten": "Ô Đại Kinh", "height": 1.0}

CHAR_MAU = "#1B2631"          # màu nhân vật -> giáp lam
RIDER = "sword_shield"        # kiếm (saber) + khiên gỗ
TAU = math.tau
INK = (0.12, 0.08, 0.06)
LIGHT_SHADOW = (0.0, 0.0, 0.0)


# ---------------------------------------------------------------- tiện ích nét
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


# ---------------------------------------------------------------- mặt (đơn vị: đầu bán kính 10)
# Mặt hướng sang phải; trán bị vành mũ che tới y = -4, nên lông mày đặt dưới đó.
BROW = {
    "neutral":    [(1.5, -3.0), (6.5, -3.2)],
    "angry":      [(1.5, -3.9), (6.5, -1.8)],       # đuôi trong (gần mũi) hạ thấp
    "determined": [(1.5, -2.5), (6.5, -2.4)],
    "sad":        [(1.5, -2.0), (6.5, -4.0)],       # đuôi trong nhướng lên
    "shout":      [(1.5, -4.4), (6.5, -4.6)],
    "smile":      [(1.5, -3.4), (6.5, -3.8)],
    "fear":       [(1.5, -4.6), (4.0, -5.4), (6.5, -4.6)],
}


def _eye(ctx, expr):
    ex, ey = 3.6, -0.9
    if expr == "smile":                       # mắt cong ^
        _line(ctx, [(ex - 1.6, ey + 0.4), (ex, ey - 0.9), (ex + 1.6, ey + 0.4)], 0.9)
        return
    if expr in ("fear", "shout"):             # mắt mở to, lòng trắng
        _circle(ctx, ex, ey, 1.7 if expr == "fear" else 1.5, (0.97, 0.96, 0.93), outline=False)
        _circle(ctx, ex + 0.2, ey + 0.1, 0.9, INK, outline=False)
        return
    dy = 0.4 if expr == "sad" else 0.0
    _circle(ctx, ex, ey + dy, 1.0, INK, outline=False)
    if expr == "angry":
        _line(ctx, [(ex - 1.8, ey - 1.4), (ex + 1.8, ey - 0.3)], 0.9)
    elif expr == "determined":
        _line(ctx, [(ex - 1.6, ey - 0.9), (ex + 1.6, ey - 0.8)], 0.9)
    elif expr == "sad":
        _line(ctx, [(ex - 1.6, ey - 0.8), (ex + 1.6, ey - 1.6)], 0.9)


def _mouth(ctx, v, expr, skin):
    mx, my = 5.4, 5.6
    lip = shade(skin, 0.78)
    if v == "A":                              # a, ă, â: mở rộng theo chiều dọc
        _ell(ctx, mx, my, 1.3, 1.8, INK)
    elif v == "E":                            # e, ê: mở vừa, dẹt
        _ell(ctx, mx, my, 2.0, 1.1, INK)
    elif v == "I":                            # i, y: môi kéo ngang, hẹp
        _ell(ctx, mx + 0.2, my, 2.6, 0.5, INK)
        _line(ctx, [(mx - 2.8, my - 0.3), (mx - 2.6, my + 0.2)], 0.6, lip)
    elif v == "O":                            # o, ô, ơ: tròn môi
        _ell(ctx, mx - 0.2, my, 1.5, 1.6, lip)
        _ell(ctx, mx - 0.2, my, 0.8, 0.9, INK)
    elif v == "U":                            # u, ư: chu môi ra trước
        _ell(ctx, mx + 0.8, my, 1.6, 1.4, lip)
        _ell(ctx, mx + 0.8, my, 0.6, 0.6, INK)
    elif v == "F":                            # ph, v: răng trên chạm môi dưới
        _poly(ctx, [(mx - 1.4, my - 0.9), (mx + 1.6, my - 0.9), (mx + 1.6, my + 0.1), (mx - 1.4, my + 0.1)],
              (0.96, 0.94, 0.90), outline=False)
        _ell(ctx, mx + 0.2, my + 1.0, 1.8, 0.7, lip)
    else:                                     # X: ngậm môi (m, b, p)
        lift = 0.8 if expr == "smile" else (-0.6 if expr in ("sad", "fear") else 0.0)
        _line(ctx, [(3.6, my - lift), (mx, my), (7.0, my - lift)], 0.9)


def _face(ctx, expr, mouth, skin):
    """Vẽ mặt trong hệ đầu (tâm 0,0; bán kính 10; mặt quay sang phải)."""
    _line(ctx, [(-5.5, -0.5), (-8.5, 6.0), (-8.0, 13.0)], 2.6)        # bím tóc phía sau
    _ell(ctx, -1.0, 0.8, 2.0, 2.6, shade(skin, 0.82))                 # tai
    _line(ctx, BROW.get(expr, BROW["neutral"]), 1.1)                  # lông mày
    _eye(ctx, expr)
    _line(ctx, [(5.8, -1.6), (7.1, 0.9), (5.6, 1.5)], 0.9)            # mũi
    _line(ctx, [(4.4, 3.2), (7.0, 3.0)], 1.2)                         # ria mép
    _mouth(ctx, mouth, expr, skin)


# ---------------------------------------------------------------- bust
def _bust(ctx, k, expr, mouth, skin, ph):
    cloth = hex2rgb(k.get("mau_ao", "#1565C0"))
    armor = hex2rgb(CHAR_MAU)
    trim = hex2rgb(k.get("mau_vien", "#FFFFFF"))
    breath = 0.6 * math.sin(TAU * ph)
    ctx.save()
    ctx.translate(0, -60)           # gốc (0,0) của bust ở giữa ngực
    ctx.scale(2.0, 2.0)
    # ánh sáng từ trên-trái: nửa phải tối hơn
    _poly(ctx, [(-16, 10), (16, 10), (26, 30 + breath), (-26, 30 + breath)], armor)
    _poly(ctx, [(4, 10), (16, 10), (26, 30 + breath), (10, 30 + breath)], shade(armor, 0.72), outline=False)
    for i in range(3):                                                 # vảy giáp
        y = 16 + i * 5 + breath
        _line(ctx, [(-22 + i, y), (22 - i, y)], 0.6, shade(armor, 0.6))
    _poly(ctx, [(-24, 12), (-16, 10), (-16, 17), (-25, 19)], cloth)    # vai áo lam
    _poly(ctx, [(24, 12), (16, 10), (16, 17), (25, 19)], shade(cloth, 0.75))
    _line(ctx, [(-15, 10), (0, 17), (15, 10)], 1.6, trim)              # viền cổ trắng
    _poly(ctx, [(-4, 6), (4, 6), (5, 13), (-5, 13)], shade(skin, 0.9), outline=False)
    # đầu
    _circle(ctx, 0, 0, 10, skin)
    _circle(ctx, -2.5, -2.5, 6.5, mix(skin, (1, 1, 1), 0.12), outline=False)
    _circle(ctx, 3, 3, 9, shade(skin, 0.9), outline=False)
    _helmet(ctx, k.get("mu", "qing_cap"), 0, 0, k)
    _face(ctx, expr, mouth, skin)
    ctx.restore()


# ---------------------------------------------------------------- toàn thân
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    k = dict(kit)
    k["mau_giap"] = CHAR_MAU                      # giáp lam
    k.setdefault("khien", "rect_wood")
    skin = hex2rgb(k.get("mau_da", "#D9B38C"))
    if view == "bust":
        _bust(ctx, k, expr, mouth, skin, ph)
        return
    ctx.save()
    # bóng đổ dưới chân, ánh sáng chính từ trên-trái nên bóng lệch sang phải
    wide = 125 if anim in ("run", "attack") else 105
    _ell(ctx, 8, 3, wide, 13, LIGHT_SHADOW, 0.28)
    if anim in ("die", "dead"):
        draw_human(ctx, k, RIDER, anim, ph)
        ctx.restore()
        return
    draw_horse(ctx, k, anim, ph, rider_unit=RIDER)
    # vị trí đầu người cưỡi trong hệ ngựa (khớp với draw_horse/draw_human)
    bob = (6 if anim in ("run", "attack") else 2) * abs(math.sin(TAU * ph))
    lean = pose("attack", ph, "slash")["lean"] if anim == "attack" else 0.0
    sh = _pt((0, -28), 180 + lean, 30)
    hd = _pt(sh, 180 + lean, 12)
    ctx.translate(-4 + hd[0], -70 - bob + hd[1])
    ctx.scale(0.95, 0.95)
    _face(ctx, expr, mouth, skin)
    ctx.restore()
