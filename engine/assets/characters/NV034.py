# -*- coding: utf-8 -*-
"""NV034 - Dương Phiêu, Thứ sử nhà Lương (545–550).
Giáp xám (K07), kiếm, cưỡi ngựa. Vẽ bằng cairo theo phong cách cắt giấy 2D của series Sử Việt 2D.
Nguồn sáng: mặt trời buổi sáng chiếu từ trên-trái; mặt tối đổ về phải-dưới."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE,
                        pose, draw_human, draw_horse)

META = {"id": "NV034", "ten": "Dương Phiêu", "height": 1.0}

TAU = math.tau
INK = (0.13, 0.09, 0.07)
BROW = (0.10, 0.07, 0.05)
MOUTH_IN = (0.24, 0.07, 0.07)
LIP = (0.55, 0.26, 0.22)
TEETH = (0.98, 0.96, 0.90)
BEARD = (0.14, 0.11, 0.09)
LIGHT = (1.0, 1.0, 0.92)

# Lông mày (ngoài, trong): dương = đi xuống. Trong = phía sống mũi (x lớn hơn).
EXPR_BROW = {"neutral": (0.0, 0.0), "angry": (-3.0, 2.8), "determined": (-1.2, 1.8),
             "sad": (2.6, -2.2), "shout": (-2.6, -2.6), "smile": (-0.6, -0.4), "fear": (-3.0, -3.0)}
# Khóe miệng (âm = nhếch lên)
MOUTH_CORNER = {"neutral": 0.0, "smile": -1.8, "sad": 2.4, "angry": 1.2,
                "determined": 0.6, "shout": 0.0, "fear": 0.6}
# Khẩu hình tiếng Việt (rx, ry) đơn vị mặt; to hơn để đọc ở cỡ nhỏ
VISEME = {"A": (2.9, 3.3), "E": (3.1, 2.0), "I": (3.3, 1.1), "O": (2.0, 2.4), "U": (1.7, 1.6)}


def _rgb(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _ln(ctx, pts, w, c):
    ctx.set_line_cap(1); ctx.set_line_join(1)
    ctx.set_line_width(w); _rgb(ctx, c)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.stroke()


def _ell(ctx, x, y, rx, ry, c):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _rgb(ctx, c); ctx.fill()


def _shadow(ctx, cx, cy, w):
    """Bóng đổ mặt đất (mặt trời trên-trái nên bóng lệch phải)."""
    ctx.save(); ctx.translate(cx + 6, cy); ctx.scale(w, 9)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _rgb(ctx, (0.05, 0.04, 0.03), 0.28); ctx.fill()


def _head_base(ctx, cx, cy, r, skin):
    """Đầu cắt giấy: mảng da phẳng, mặt tối đổ khối bên phải, điểm sáng trên-trái, bóng gò má."""
    _circle(ctx, cx, cy, r, skin)
    ctx.save(); ctx.arc(cx, cy, r, 0, TAU); ctx.clip()
    _circle(ctx, cx + 0.34 * r, cy + 0.22 * r, r * 1.02, shade(skin, 0.76), outline=False)
    _circle(ctx, cx - 0.38 * r, cy - 0.42 * r, r * 0.42, mix(skin, LIGHT, 0.28), outline=False)
    _ell(ctx, cx - 0.3 * r, cy + 0.12 * r, r * 0.22, r * 0.12, mix(skin, LIGHT, 0.18))
    ctx.restore()


def _beard_shape(ctx, skin):
    """Râu cằm: nền tối + sợi sáng, hình cong theo cằm."""
    _poly(ctx, [(0.6, 7.6), (7.6, 7.4), (7.0, 11.2), (5.0, 14.2), (2.0, 13.0), (0.2, 10.2)], BEARD, outline=False)
    for x0, x1 in ((2.4, 3.4), (4.2, 5.0), (5.9, 6.4)):
        _ln(ctx, [(x0, 9.2), (x1, 12.4)], 0.24, mix(BEARD, LIGHT, 0.22))


def _face(ctx, cx, cy, s, skin, expr="neutral", mouth="X", beard=False):
    """Khuôn mặt hướng sang phải, đơn vị gốc = 1 (đầu bán kính ~10)."""
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    if beard:
        _beard_shape(ctx, skin)
    # mắt
    for x, y in ((2.0, -1.3), (5.2, -1.3)):
        if expr == "smile":
            ctx.set_line_width(0.5); _rgb(ctx, INK)
            ctx.arc(x, y + 0.5, 1.0, math.pi, TAU); ctx.stroke()
        elif expr == "fear":
            _ell(ctx, x, y, 1.15, 1.15, (0.98, 0.97, 0.93))
            _ell(ctx, x, y, 0.55, 0.55, INK)
        else:
            _ell(ctx, x, y, 0.7, 0.7, INK)
            _ell(ctx, x - 0.2, y - 0.2, 0.2, 0.2, LIGHT)  # điểm sáng mắt
            if expr in ("angry", "determined", "shout"):
                _ln(ctx, [(x - 1.2, y - 1.1), (x + 1.2, y - 0.2 if expr != "angry" else y + 0.4)], 0.6, shade(skin, 0.5))
            if expr == "sad":
                _ln(ctx, [(x - 1.2, y - 0.4), (x + 1.2, y - 1.1)], 0.5, shade(skin, 0.5))
    # nếp trán / nếp mũi khi giận
    if expr in ("angry", "determined"):
        _ln(ctx, [(3.6, -3.6), (4.6, -3.1)], 0.35, shade(skin, 0.6))
        _ln(ctx, [(5.8, -3.8), (6.6, -3.3)], 0.35, shade(skin, 0.6))
    # lông mày
    do, di = EXPR_BROW.get(expr, (0.0, 0.0))
    for x0 in (0.7, 3.6):
        _ln(ctx, [(x0, -4.2 + do), (x0 + 2.3, -4.2 + di)], 0.75, BROW)
    # mũi
    _ln(ctx, [(6.3, -0.6), (7.3, 2.6), (5.9, 3.1)], 0.45, shade(skin, 0.65))
    # miệng
    mx, my = 4.6, 5.6
    cor = MOUTH_CORNER.get(expr, 0.0)
    open_expr = expr in ("shout", "fear")
    if mouth == "F":  # răng trên chạm môi dưới
        _poly(ctx, [(3.0, 4.8), (6.3, 4.8), (6.3, 6.0), (3.0, 6.0)], TEETH, lw=0.3)
        _ln(ctx, [(2.6, 6.3), (6.8, 6.3)], 0.7, LIP)
        _ell(ctx, mx, 6.9, 2.3, 0.6, LIP)
    elif mouth in VISEME or open_expr:
        rx, ry = VISEME.get(mouth, (2.0, 2.2))
        if expr == "shout":
            rx, ry = rx * 1.15, ry * 1.35
        if mouth == "U":
            mx += 0.7
        ctx.set_line_width(0.6); _rgb(ctx, LIP)
        ctx.save(); ctx.translate(mx, my); ctx.scale(rx + 0.35, ry + 0.35)
        ctx.arc(0, 0, 1, 0, TAU); ctx.restore(); ctx.stroke()
        _ell(ctx, mx, my, rx, ry, MOUTH_IN)
        if mouth in ("A", "E", "I") and ry > 1.0:  # răng trên lộ ra
            _poly(ctx, [(mx - rx * 0.7, my - ry * 0.75), (mx + rx * 0.7, my - ry * 0.75),
                        (mx + rx * 0.7, my - ry * 0.25), (mx - rx * 0.7, my - ry * 0.25)], TEETH, lw=0.2)
        if mouth in ("A", "E") and ry > 1.2:
            _ell(ctx, mx, my + ry * 0.45, rx * 0.55, ry * 0.3, (0.70, 0.34, 0.30))
    else:  # m, b, p: môi khép
        _ln(ctx, [(3.0, my + cor), (mx, my + cor * 0.2 + 0.2), (6.2, my + cor)], 0.6, LIP)
        if expr in ("angry", "determined"):
            _ln(ctx, [(3.4, my + 0.1), (5.8, my + 0.1)], 0.3, shade(LIP, 0.6))
    ctx.restore()


def _rider_face(ctx, hx, hy, skin, expr, mouth):
    """Đầu kỵ sĩ: đầu + mặt tối khối, rồi nét mặt phóng to."""
    ctx.save()
    ctx.arc(hx, hy, 9.5, 0, TAU); ctx.clip()
    ctx.rectangle(hx - 10, hy - 2, 20, 14); ctx.clip()
    _circle(ctx, hx + 3.2, hy + 2.0, 9.0, shade(skin, 0.76), outline=False)
    ctx.restore()
    _face(ctx, hx, hy, 1.4, skin, expr, mouth, beard=True)


def _neck(ctx, hx, hy, sx, sy, skin):
    """Cổ nối đầu với thân; bóng cằm đổ xuống cổ (sáng trên-trái)."""
    _poly(ctx, [(hx - 4, hy + 6), (hx + 5, hy + 6), (sx + 5, sy), (sx - 5, sy)], shade(skin, 0.9), lw=1.2)
    _poly(ctx, [(hx - 1, hy + 8), (hx + 5, hy + 8), (hx + 5, hy + 11), (hx - 1, hy + 11)], shade(skin, 0.62), outline=False)


# ---------------------------------------------------------------- full view
def _draw_full(ctx, kit, anim, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    if anim in ("die", "dead"):
        _shadow(ctx, 0, 0, 85)
        draw_human(ctx, kit, "sword_shield", anim, ph, 1.0)
        p = pose(anim, ph, "slash")
        ctx.save(); ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
        sh = _pt((0, -50), 180 + p["lean"], 30)
        hd = _pt(sh, 180 + p["lean"], 12)
        _neck(ctx, hd[0], hd[1], sh[0], sh[1], skin)
        _rider_face(ctx, hd[0], hd[1], skin, expr, mouth)
        ctx.restore()
        return
    run = anim in ("run", "attack")
    lean = pose("attack", ph, "slash")["lean"] if anim == "attack" else 0.0
    hb = (6 if run else 2) * abs(math.sin(TAU * ph))
    _shadow(ctx, 0, 0, 170)
    draw_horse(ctx, kit, anim, ph, rider_unit="sword_shield", general=False)
    L = math.radians(lean)
    # Khớp người cưỡi (khớp với rig seated): hông (0,-28) cục bộ, vai cách 30, đầu cách 12 nữa.
    # Cục bộ được dịch bởi (-4, -70 - hb) trong hệ draw_horse.
    ox, oy = -4, -70 - hb
    hx = ox - 42 * math.sin(L)
    hy = oy - 28 - 42 * math.cos(L)
    sx = ox - 30 * math.sin(L)
    sy = oy - 28 - 30 * math.cos(L)
    _neck(ctx, hx, hy, sx, sy, skin)
    _rider_face(ctx, hx, hy, skin, expr, mouth)


# ---------------------------------------------------------------- bust view
def _draw_bust(ctx, kit, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    armor = hex2rgb(kit.get("mau_giap", "#37474F"))
    cloth = hex2rgb(kit.get("mau_ao", "#455A64"))
    trim = hex2rgb(kit.get("mau_vien", "#90A4AE"))
    metal = armor
    bob = 1.2 * math.sin(TAU * ph)
    ctx.save(); ctx.translate(0, bob)
    _shadow(ctx, 0, 6, 90)
    # thân: vai tròn, cổ áo cong
    _poly(ctx, [(-78, 14), (-76, -22), (-62, -36), (-36, -44), (36, -44), (62, -36), (76, -22), (78, 14)], cloth)
    _poly(ctx, [(-66, 14), (-63, -20), (-48, -32), (-26, -36), (26, -36), (48, -32), (63, -20), (66, 14)], armor, lw=2.2)
    for i in range(3):
        _ln(ctx, [(-60, -10 + i * 11), (60, -10 + i * 11)], 1.3, shade(armor, 0.7))
    _ln(ctx, [(-60, -18), (60, -18)], 1.8, trim)
    _ell(ctx, -46, -30, 14, 9, mix(armor, LIGHT, 0.24))
    _ell(ctx, 42, -26, 16, 12, shade(armor, 0.6))
    _poly(ctx, [(-30, -44), (30, -44), (0, -26)], shade(cloth, 1.1), lw=1.5)
    # cổ + bóng cằm đổ xuống cổ
    _poly(ctx, [(-12, -50), (12, -50), (12, -36), (-12, -36)], shade(skin, 0.9), lw=1.5)
    _poly(ctx, [(-2, -50), (12, -50), (12, -40), (-2, -42)], shade(skin, 0.6), outline=False)
    hx, hy, hr = 0, -54, 24
    _head_base(ctx, hx, hy, hr, skin)
    _face(ctx, hx, hy, 2.4, skin, expr, mouth, beard=True)
    ctx.arc(0, -70, 23, math.pi, TAU); ctx.close_path()
    _rgb(ctx, metal); ctx.fill_preserve(); ctx.set_line_width(2.2); _rgb(ctx, OUTLINE); ctx.stroke()
    _poly(ctx, [(-23, -70), (-26, -56), (-19, -56), (-19, -70)], shade(metal, 0.8), lw=1.8)
    _ln(ctx, [(-22, -72), (22, -72)], 2.4, trim)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân quay phải, gốc ở điểm chạm đất, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao ~60 đơn vị.
    expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    if expr not in EXPR_BROW:
        expr = "neutral"
    if mouth not in ("X", "A", "E", "I", "O", "U", "F"):
        mouth = "X"
    ctx.save()
    if view == "bust":
        _draw_bust(ctx, kit, ph, expr, mouth)
    else:
        _draw_full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
