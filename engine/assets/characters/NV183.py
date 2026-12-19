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
WHITE = (0.97, 0.96, 0.93)
RIM = (1.0, 0.93, 0.78)       # viền sáng từ nguồn sáng phía trên-trái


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
# Mặt hướng sang phải; trán bị vành mũ che tới y = -4.
BROW = {
    "neutral":    [(1.2, -3.2), (6.6, -3.4)],
    "angry":      [(1.2, -4.4), (6.6, -1.4)],
    "determined": [(1.2, -2.8), (6.6, -2.6)],
    "sad":        [(1.2, -1.4), (6.6, -4.6)],
    "shout":      [(1.2, -5.2), (6.6, -5.2)],
    "smile":      [(1.2, -3.6), (6.6, -4.0)],
    "fear":       [(1.2, -5.4), (4.0, -6.6), (6.6, -5.4)],
}


def _eye(ctx, expr):
    ex, ey = 3.6, -0.9
    if expr == "smile":                       # mắt cười: mi cong rõ
        _ell(ctx, ex, ey + 0.2, 1.9, 1.3, WHITE)
        _ell(ctx, ex + 0.3, ey + 0.5, 1.0, 0.8, INK)
        _line(ctx, [(ex - 2.2, ey - 0.6), (ex, ey - 2.1), (ex + 2.2, ey - 0.6)], 1.3)
        return
    rx, ry = (2.3, 2.0) if expr in ("fear", "shout") else (2.0, 1.5)
    _ell(ctx, ex, ey, rx, ry, WHITE)
    ctx.new_path()
    ctx.arc(ex, ey, 1.8, 0, TAU)
    _c(ctx, OUTLINE); ctx.set_line_width(0.5); ctx.stroke()
    dy = 0.5 if expr == "sad" else 0.0
    pr = 1.15 if expr in ("fear", "shout") else 1.0
    _ell(ctx, ex + 0.3, ey + dy + 0.1, pr, pr + 0.1, INK)
    _ell(ctx, ex + 0.7, ey + dy - 0.4, 0.35, 0.35, WHITE)   # điểm sáng mắt
    if expr == "angry":
        _line(ctx, [(ex - 2.6, ey - 2.4), (ex + 2.0, ey - 0.7)], 1.5)
    elif expr == "determined":
        _line(ctx, [(ex - 2.0, ey - 1.3), (ex + 2.0, ey - 1.2)], 1.3)
    elif expr == "sad":
        _line(ctx, [(ex - 2.0, ey - 1.0), (ex + 2.0, ey - 2.0)], 1.1)
    elif expr == "fear":
        _line(ctx, [(ex - 2.2, ey - 1.8), (ex + 2.2, ey - 1.8)], 0.9)


def _mouth(ctx, v, expr, skin):
    """Khẩu hình tiếng Việt, vẽ trong hệ cục bộ đã dịch về môi và phóng 1.3 lần."""
    lip = shade(skin, 0.7)
    ctx.save()
    ctx.translate(4.6, 5.6)
    ctx.scale(1.3, 1.3)
    if expr == "shout" and v == "X":          # la hét: miệng mở rộng
        _ell(ctx, 0, 0, 2.0, 2.8, lip)
        _ell(ctx, 0, 0.3, 1.4, 2.2, INK)
    elif v == "A":                            # a, ă, â: mở dọc
        _ell(ctx, 0, 0, 2.1, 3.0, lip)
        _ell(ctx, 0, 0.3, 1.5, 2.4, INK)
        _ell(ctx, 0, 1.4, 1.0, 0.6, (0.75, 0.35, 0.35))
    elif v == "E":                            # e, ê: mở ngang, dẹt
        _ell(ctx, 0, 0, 3.2, 1.8, lip)
        _ell(ctx, 0, 0.1, 2.5, 1.3, INK)
    elif v == "I":                            # i, y: môi kéo ngang, hẹp
        _line(ctx, [(-3.6, 0), (3.4, -0.3)], 1.6, INK)
        _line(ctx, [(-3.0, 0.5), (2.8, 0.6)], 0.8, lip)
    elif v == "O":                            # o, ô, ơ: tròn môi
        _ell(ctx, -0.4, 0, 2.6, 2.9, lip)
        _ell(ctx, -0.4, 0, 1.6, 1.9, INK)
    elif v == "U":                            # u, ư: chu môi ra trước
        _ell(ctx, 1.2, 0, 2.7, 2.2, lip)
        _ell(ctx, 1.2, 0, 1.2, 1.1, INK)
        _line(ctx, [(-1.6, -2.4), (3.4, -2.4)], 0.6, shade(skin, 0.5))
    elif v == "F":                            # ph, v: răng trên chạm môi dưới
        _poly(ctx, [(-2.6, -2.0), (2.6, -2.0), (2.6, -0.2), (-2.6, -0.2)], WHITE, outline=False)
        _ell(ctx, 0.2, 1.1, 2.9, 1.2, lip)
        _line(ctx, [(-2.8, 1.0), (2.8, 1.0)], 0.8, INK)
    else:                                     # X: ngậm môi (m, b, p) hoặc nghỉ
        lift = 1.0 if expr == "smile" else (-1.0 if expr in ("sad", "fear") else 0.0)
        _line(ctx, [(-1.8, -lift), (0, 0), (2.8, -lift)], 1.6, INK)
        _line(ctx, [(-0.8, 1.0), (0, 1.2), (2.4, 1.0)], 0.8, lip)
        if expr == "smile":
            _line(ctx, [(-1.8, -lift), (-2.2, -lift - 0.9)], 0.9, INK)
    ctx.restore()


def _shading(ctx, expr, skin):
    """Bóng dưới vành mũ, bóng mũi và nếp má theo biểu cảm (nguồn sáng trên-trái)."""
    _poly(ctx, [(-8, -4), (8, -4), (8, -2), (-8, -2)], shade(skin, 0.7), outline=False)
    _line(ctx, [(5.4, -0.4), (6.0, 0.8)], 0.5, shade(skin, 0.6))         # bóng cạnh mũi
    if expr == "smile":
        _line(ctx, [(4.2, 2.4), (4.8, 4.8)], 0.8, shade(skin, 0.6))
    if expr in ("angry", "determined", "shout"):
        _line(ctx, [(3.0, 0.8), (3.8, 2.2)], 0.8, shade(skin, 0.6))
    if expr in ("sad", "fear"):
        _line(ctx, [(3.2, 1.0), (3.4, 3.2)], 0.6, shade(skin, 0.7))


def _face(ctx, expr, mouth, skin):
    """Vẽ mặt trong hệ đầu (tâm 0,0; bán kính 10; mặt quay sang phải)."""
    _line(ctx, [(-5.5, -0.5), (-8.5, 6.0), (-8.0, 13.0)], 2.6)        # bím tóc phía sau
    _ell(ctx, -1.0, 0.8, 2.0, 2.6, shade(skin, 0.82))                 # tai
    _ell(ctx, 3.0, 2.4, 2.4, 1.5, mix(skin, (0.9, 0.5, 0.4), 0.28))   # má hồng nhẹ
    _line(ctx, BROW.get(expr, BROW["neutral"]), 1.9)                  # lông mày dày
    _eye(ctx, expr)
    _line(ctx, [(5.6, -1.8), (7.4, 0.8), (5.4, 1.6)], 1.2)            # mũi
    _line(ctx, [(4.0, 3.8), (7.2, 3.6)], 1.8)                         # ria mép ngắn
    _shading(ctx, expr, skin)
    _mouth(ctx, mouth, expr, skin)
    _line(ctx, [(2.0, 8.2), (5.4, 8.6), (7.2, 7.2)], 0.6, shade(skin, 0.6))  # đường hàm/cằm


# ---------------------------------------------------------------- bust
def _bust(ctx, k, expr, mouth, skin, ph):
    cloth = hex2rgb(k.get("mau_ao", "#1565C0"))
    armor = hex2rgb(CHAR_MAU)
    trim = hex2rgb(k.get("mau_vien", "#FFFFFF"))
    breath = 0.6 * math.sin(TAU * ph)
    ctx.save()
    ctx.translate(0, -60)           # gốc (0,0) của bust ở giữa ngực
    ctx.scale(2.0, 2.0)
    _ell(ctx, 0, 33 + breath, 27, 3.5, LIGHT_SHADOW, 0.3)            # bóng đổ dưới ngực
    _poly(ctx, [(-16, 10), (16, 10), (26, 30 + breath), (-26, 30 + breath)], armor)
    _poly(ctx, [(4, 10), (16, 10), (26, 30 + breath), (10, 30 + breath)], shade(armor, 0.62), outline=False)
    _line(ctx, [(-24, 14), (-22, 28 + breath)], 1.2, mix(armor, (1, 1, 1), 0.32))
    for i in range(3):                                                 # vảy giáp
        y = 16 + i * 5 + breath
        _line(ctx, [(-22 + i, y), (22 - i, y)], 0.7, shade(armor, 0.6))
        _line(ctx, [(-21 + i, y - 0.9), (21 - i, y - 0.9)], 0.4, mix(armor, (1, 1, 1), 0.2))
    _poly(ctx, [(-24, 12), (-16, 10), (-16, 17), (-25, 19)], cloth)    # vai áo lam
    _poly(ctx, [(24, 12), (16, 10), (16, 17), (25, 19)], shade(cloth, 0.68))
    _line(ctx, [(-15, 10), (0, 17), (15, 10)], 1.6, trim)              # viền cổ trắng
    _poly(ctx, [(-4, 6), (4, 6), (5, 13), (-5, 13)], shade(skin, 0.88), outline=False)
    _poly(ctx, [(-3, 6), (5, 6), (5, 10), (-3, 10)], shade(skin, 0.7), outline=False)  # bóng cổ
    # đầu: sáng trên-trái, tối phải
    _circle(ctx, 0, 0, 10, skin)
    _circle(ctx, -2.5, -2.5, 6.5, mix(skin, (1, 1, 1), 0.16), outline=False)
    _circle(ctx, 3.5, 3, 9, shade(skin, 0.84), outline=False)
    ctx.new_path(); ctx.arc(0, 0, 9.6, -2.2, -0.9)                            # viền sáng (rim)
    _c(ctx, RIM, 0.6); ctx.set_line_width(0.9); ctx.stroke()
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
    wide = 125 if anim in ("run", "attack") else 105
    _ell(ctx, 8, 3, wide, 13, LIGHT_SHADOW, 0.28)  # bóng đổ dưới chân (nguồn trên-trái)
    if anim in ("die", "dead"):
        draw_human(ctx, k, RIDER, anim, ph)
        ctx.restore()
        return
    draw_horse(ctx, k, anim, ph, rider_unit=RIDER)
    # nhịp đầu theo bước ngựa: lên xuống cùng cú bước
    bob = (6 if anim in ("run", "attack") else 2) * abs(math.sin(TAU * ph))
    nod = 2.0 * math.sin(TAU * ph * (2 if anim in ("run", "attack") else 1))
    lean = pose("attack", ph, "slash")["lean"] if anim == "attack" else 0.0
    sh = _pt((0, -28), 180 + lean, 30)
    hd = _pt(sh, 180 + lean, 12)
    ctx.translate(-4 + hd[0], -70 - bob + hd[1] + nod)
    ctx.scale(1.45, 1.45)                          # mặt lớn hơn để đọc được ở cỡ nhỏ
    ctx.rotate(math.radians(lean * 0.5))
    _face(ctx, expr, mouth, skin)
    ctx.restore()
