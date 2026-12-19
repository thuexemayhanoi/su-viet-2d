# -*- coding: utf-8 -*-
"""NV063 – Đinh Điền (979–980), đại thần dấy binh, cưỡi ngựa, kiếm, giáp đồng.

draw(ctx, kit, anim, ph, view, expr, mouth):
  view="full": toàn thân, gốc tại điểm chạm đất, 100 đơn vị = 1,8 m.
  view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao ~60 đơn vị.
  mouth: X (m, b, p – ngậm; dùng biểu cảm khi X) | A | E | I | O | U | F (ph, v).
Không chữ Latin trên trang phục; không máu me."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix,
                        OUTLINE, draw_human, draw_horse, pose)

META = {"id": "NV063", "ten": "Đinh Điền", "height": 1.0}

TAU = math.tau
CHAR_MAU = hex2rgb("#7D6608")          # màu nhân vật: đồng ô-liu (điểm nhấn)
WHITE = (0.96, 0.94, 0.88)
DARK = (0.10, 0.07, 0.05)
HAIR = (0.12, 0.09, 0.07)
LIP = (0.62, 0.30, 0.24)
INSIDE = (0.20, 0.05, 0.05)
EXPRS = ("neutral", "angry", "determined", "sad", "shout", "smile", "fear")
HEAD_SCALE_FULL = 9.5 / 30.0           # đầu toàn thân (r≈9.5) / đầu cận cảnh (r=30)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, cx, cy, rx, ry, rgb, k=1.0):
    """Ellipse có viền; viền không bị co theo tỉ lệ nhờ ghi lại path trước restore."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb)
    ctx.fill_preserve()
    ctx.set_line_width(1.2 * k)
    _c(ctx, OUTLINE)
    ctx.stroke()


# ---------------------------------------------------------------- mặt
# Hệ tọa độ mặt: tâm (0,0), bán kính ~30. Mặt quay sang phải.
EYE_H = {"neutral": 3.2, "angry": 1.8, "determined": 2.4, "sad": 2.6,
         "shout": 3.6, "smile": 1.0, "fear": 5.0}
# (y lông mày phía sống mũi, y lông mày phía thái dương)
BROW = {"neutral": (-12, -12), "angry": (-8, -17), "determined": (-11, -11),
        "sad": (-17, -11), "shout": (-19, -19), "smile": (-14, -15), "fear": (-19, -19)}


def _mouth_viseme(ctx, v, k):
    cx, cy = 3, 14
    if v == "A":
        _ell(ctx, cx, cy, 6, 8, INSIDE, k)
    elif v == "E":
        _ell(ctx, cx, cy, 6, 4.5, INSIDE, k)
    elif v == "I":                       # môi dẹt, kéo ngang
        _ell(ctx, cx, cy, 8.5, 2.6, INSIDE, k)
    elif v == "O":                       # tròn, chu môi
        _ell(ctx, cx, cy, 4.2, 5.0, INSIDE, k)
    elif v == "U":                       # chúm nhỏ
        _ell(ctx, cx, cy, 2.8, 3.2, INSIDE, k)
        _ell(ctx, cx, cy, 4.5, 4.8, LIP, k * 0.6)
    elif v == "F":                       # răng trên chạm môi dưới
        _poly(ctx, [(-2, 10), (8, 10), (8, 13.5), (-2, 13.5)], (0.97, 0.95, 0.90), lw=1.0 * k)
        _ell(ctx, cx, 16, 7, 2.6, LIP, k)
    else:                                # X: môi ngậm
        _seg(ctx, (-5, 14), (11, 14), 3.0 * k, LIP, outline=False)
        _seg(ctx, (-5, 14), (11, 14), 1.0 * k, DARK, outline=False)


def _mouth_expr(ctx, expr, k):
    lw = 2.0 * k
    if expr == "smile":
        ctx.move_to(-5, 13); ctx.curve_to(0, 19, 6, 19, 11, 13)
    elif expr == "angry":
        ctx.move_to(-5, 17); ctx.curve_to(0, 11, 6, 11, 11, 17)
    elif expr == "sad":
        ctx.move_to(-5, 16); ctx.curve_to(0, 13, 6, 13, 11, 16)
    elif expr == "determined":
        _seg(ctx, (-6, 14), (10, 14), 3.2 * k, DARK, outline=False)
        return
    elif expr == "shout":
        _ell(ctx, 3, 16, 6, 8, INSIDE, k)
        return
    elif expr == "fear":
        _ell(ctx, 3, 15, 3.5, 5, INSIDE, k)
        return
    else:                                # neutral
        _seg(ctx, (-5, 14), (11, 14), lw, DARK, outline=False)
        return
    ctx.set_line_width(lw)
    _c(ctx, DARK)
    ctx.stroke()


def _face(ctx, expr, mouth, skin, k=1.0):
    """Vẽ mặt quanh gốc (0,0). k: hệ số độ dày nét (tăng khi thu nhỏ)."""
    # râu và ria: vẽ trước miệng để miệng nằm trên
    _poly(ctx, [(-15, 11), (15, 10), (7, 31), (-3, 31)], HAIR, outline=False)
    _seg(ctx, (-6, 9), (11, 9), 3.4 * k, HAIR, outline=False)
    # mắt
    h = EYE_H.get(expr, 3.2)
    for ex in (-9, 8):
        ctx.save(); ctx.translate(ex, -4); ctx.scale(1, max(h, 0.5) / 4.5)
        ctx.arc(0, 0, 4.5, 0, TAU); ctx.restore()
        _c(ctx, WHITE); ctx.fill_preserve()
        ctx.set_line_width(1.0 * k); _c(ctx, OUTLINE); ctx.stroke()
        _circle(ctx, ex + 1.2, -4, min(2.0, h * 0.9), (0.08, 0.05, 0.04), outline=False)
    # lông mày
    iy, oy = BROW.get(expr, (-12, -12))
    _seg(ctx, (-4, iy), (-17, oy), 2.6 * k, HAIR, outline=False)
    _seg(ctx, (4, iy), (17, oy), 2.6 * k, HAIR, outline=False)
    # mũi
    _seg(ctx, (3, -4), (6, 6), 1.6 * k, shade(skin, 0.72), outline=False)
    _seg(ctx, (6, 6), (1, 7), 1.4 * k, shade(skin, 0.72), outline=False)
    # miệng: khẩu hình tiếng Việt thay biểu cảm khi không phải X
    if mouth and mouth != "X":
        _mouth_viseme(ctx, mouth, k)
    else:
        _mouth_expr(ctx, expr, k)


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#B26A00"))
    armor = hex2rgb(kit.get("mau_giap", "#6D4C41"))
    trim = hex2rgb(kit.get("mau_vien", "#FFEB3B"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    bronze = mix(hex2rgb(kit.get("mau_giap", "#6D4C41")), (0.85, 0.65, 0.25), 0.35)

    # cổ và thân áo
    _poly(ctx, [(-13, -74), (13, -74), (14, -56), (-14, -56)], skin)
    _poly(ctx, [(-74, 6), (-66, -40), (-34, -58), (34, -58), (66, -40), (74, 6)], cloth)
    # giáp đồng ngực với các đường nẹp
    _poly(ctx, [(-44, -52), (44, -52), (40, 6), (-40, 6)], armor, lw=2.0)
    for i in range(1, 4):
        y = -52 + i * 14.5
        _seg(ctx, (-42, y), (42, y), 1.6, shade(armor, 0.65), outline=False)
    _seg(ctx, (-16, -58), (16, -58), 3, trim, outline=False)
    # vai giáp màu nhân vật
    _circle(ctx, -52, -46, 14, CHAR_MAU)
    _circle(ctx, 52, -46, 14, CHAR_MAU)
    _seg(ctx, (-52, -58), (-52, -34), 2, shade(CHAR_MAU, 0.7), outline=False)
    _seg(ctx, (52, -58), (52, -34), 2, shade(CHAR_MAU, 0.7), outline=False)

    # tai (sau đầu), đầu
    _circle(ctx, -28, -92, 5.5, skin)
    _circle(ctx, 0, -95, 30, skin)
    ctx.save(); ctx.translate(0, -95); _face(ctx, expr, mouth, skin, 1.0); ctx.restore()

    # mũ nón đồng
    _poly(ctx, [(-36, -112), (36, -112), (0, -158)], bronze)
    _poly(ctx, [(-38, -112), (38, -112), (34, -103), (-34, -103)], shade(bronze, 0.85), lw=1.5)
    _seg(ctx, (-25, -124), (25, -124), 3, trim, outline=False)
    _seg(ctx, (-6, -150), (-14, -116), 2, (0.95, 0.9, 0.7), outline=False)

    # ánh sáng: nguồn từ trên-trái, vùng bóng đổ bên phải
    ctx.set_source_rgba(0.0, 0.0, 0.0, 0.20)
    ctx.arc(0, -95, 30, -math.pi / 2, math.pi / 2)
    ctx.line_to(0, -95); ctx.close_path(); ctx.fill()
    ctx.move_to(0, -60); ctx.line_to(36, -60); ctx.line_to(68, -40)
    ctx.line_to(76, 6); ctx.line_to(0, 6); ctx.close_path()
    ctx.set_source_rgba(0.0, 0.0, 0.0, 0.18); ctx.fill()
    # bóng dưới cằm lên cổ
    ctx.move_to(-13, -74); ctx.line_to(13, -74); ctx.line_to(10, -66); ctx.line_to(-10, -66)
    ctx.close_path(); ctx.set_source_rgba(0.0, 0.0, 0.0, 0.25); ctx.fill()


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    # bóng dưới chân
    ctx.save(); ctx.scale(1, 0.16); ctx.arc(0, 0, 150, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.28); ctx.fill()

    if anim in ("die", "dead"):
        draw_human(ctx, kit, "sword_shield", anim, ph, 1.0, cape=True)
        return

    h_anim = anim if anim in ("walk", "run", "attack") else "idle"
    draw_horse(ctx, kit, h_anim, ph, rider_unit="sword_shield")

    # mặt phủ lên đầu kỵ sĩ: tái tạo đúng vị trí đầu trong draw_human (ngồi)
    run = anim in ("run", "attack")
    bob = (6 if run else 2) * abs(math.sin(TAU * ph))
    r_anim = "attack" if anim == "attack" else "idle"
    lean = pose(r_anim, ph, "slash")["lean"]
    sh = _pt((0, -28), 180 + lean, 30)
    hd = _pt(sh, 180 + lean, 12)
    ctx.save()
    ctx.translate(-4 + hd[0], -70 - bob + hd[1])
    ctx.scale(HEAD_SCALE_FULL, HEAD_SCALE_FULL)
    _face(ctx, expr, mouth, skin, k=3.0)
    ctx.restore()


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Đinh Điền. Xem đầu module để biết quy ước tọa độ và tham số."""
    if expr not in EXPRS:
        expr = "neutral"
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
