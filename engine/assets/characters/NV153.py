# -*- coding: utf-8 -*-
"""NV153 - Trần Cảo, vua danh nghĩa thời Lam Sơn (năm 1427). Cutout 2D bằng cairo.

Áo bào vàng (màu nhân vật #F4D03F), mũ cánh chuồn đen, mặt ít biểu cảm.
Kit K28 cung cấp màu da, viền, áo trong (mau_ao) và đai (mau_giap).
Nguồn sáng: từ trên-trái. Mặt sáng bên trái, mặt tối bên phải và dưới.
Chỉ dùng cairo, math và engine.rig (hàm tiện ích + pose). Không đọc file, không random.
"""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV153", "ten": "Trần Cảo", "height": 1.0}

TAU = math.tau
ROBE = hex2rgb("#F4D03F")
ROBE_DARK = shade(ROBE, 0.74)
HAT = (0.09, 0.08, 0.08)
HAIR = (0.07, 0.06, 0.06)
INK = (0.12, 0.08, 0.06)
EYE_WHITE = (0.95, 0.93, 0.88)
MOUTH_IN = (0.30, 0.08, 0.08)
TEETH = (0.96, 0.94, 0.86)
PANTS = (0.22, 0.16, 0.11)
SHOE = (0.10, 0.07, 0.05)

# Khẩu hình: (độ mở, nửa rộng, độ cong khóe miệng [+ cười, - nhăn], tròn môi?)
VIS = {
    "X": (0.00, 0.24, 0.0, False),
    "A": (1.00, 0.28, 0.0, False),
    "E": (0.60, 0.32, 0.2, False),
    "I": (0.34, 0.36, 0.5, False),
    "O": (0.90, 0.18, 0.0, True),
    "U": (0.55, 0.16, -0.2, True),
    "F": (0.10, 0.26, 0.0, False),
}

BROW = {
    "neutral": (0.00, 0.00, 1.0), "angry": (-0.03, 0.09, 1.5),
    "determined": (0.00, 0.02, 1.6), "sad": (0.03, -0.10, 1.0),
    "shout": (-0.07, 0.02, 1.2), "smile": (-0.02, -0.02, 1.0),
    "fear": (-0.10, -0.12, 1.0),
}
EYE_H = {"neutral": 0.085, "angry": 0.060, "determined": 0.070, "sad": 0.058,
         "shout": 0.110, "smile": 0.030, "fear": 0.130}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ellipse(ctx, x, y, rx, ry, rgb, alpha=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, alpha)
    ctx.fill()


def _ground_shadow(ctx, x=0.0, y=0.0, rx=36.0):
    # bóng đổ mềm dưới chân (lớp ngoài nhạt, lõi đậm) và bóng tiếp xúc dưới gót
    _ellipse(ctx, x + 4, y, rx, rx * 0.2, (0, 0, 0), 0.16)
    _ellipse(ctx, x + 2, y, rx * 0.7, rx * 0.13, (0, 0, 0), 0.22)


def _mouth_params(vis, expr):
    op, wd, cv, rnd = VIS.get(vis, VIS["X"])
    if expr == "smile":
        cv += 0.7; wd *= 1.1
    elif expr == "angry":
        cv -= 0.8
    elif expr == "sad":
        cv -= 0.5
    elif expr == "determined":
        cv -= 0.2; wd *= 0.9
    elif expr == "fear" and vis != "X":
        op = max(op, 0.4); wd *= 0.8
    elif expr == "shout" and vis != "X":
        op = max(op, 0.9)
    return op, wd, cv, rnd


def _mouth(ctx, mx, my, R, vis, expr):
    op, wd, cv, rnd = _mouth_params(vis, expr)
    h = max(op * 0.30 * R, 1.1 if op > 0.05 else 0.0)   # ngưỡng tối thiểu để đọc ở cỡ nhỏ
    w = max(wd * R, 2.4)
    cy_c = my - cv * 0.06 * R
    lw = max(1.3, 0.09 * R)
    if rnd:
        ctx.save()
        ctx.translate(mx, my)
        ctx.scale(max(w * 0.9, 1.0), max(h, 1.0))
        ctx.arc(0, 0, 1, 0, TAU)
        ctx.restore()
        _c(ctx, MOUTH_IN); ctx.fill_preserve()
        _c(ctx, INK); ctx.set_line_width(lw); ctx.stroke()
        return
    L = (mx - w, cy_c)
    Rt = (mx + w, cy_c)
    if vis == "F":
        _poly(ctx, [(mx - w * 0.5, my - 0.05 * R), (mx + w * 0.5, my - 0.05 * R),
                    (mx + w * 0.5, my + 0.02 * R), (mx - w * 0.5, my + 0.02 * R)], TEETH, outline=False)
    if h < 1.0:
        ctx.move_to(*L)
        ctx.curve_to(mx - w * 0.3, my + 0.03 * R, mx + w * 0.3, my + 0.03 * R, *Rt)
        _c(ctx, INK); ctx.set_line_width(lw); ctx.stroke()
        return
    k = h * 1.3
    ctx.move_to(*L)
    ctx.curve_to(mx - w * 0.3, my - k, mx + w * 0.3, my - k, *Rt)
    ctx.curve_to(mx + w * 0.3, my + k, mx - w * 0.3, my + k, *L)
    ctx.close_path()
    _c(ctx, MOUTH_IN); ctx.fill_preserve()
    _c(ctx, INK); ctx.set_line_width(lw); ctx.stroke()


def _eye(ctx, ex, ey, R, eh, expr):
    ew = max(0.14 * R, 1.8)
    eh = max(eh, 1.3)
    if expr == "smile":
        # mắt cười: nửa vòng cong trên, nheo lại
        ctx.arc(ex, ey + 0.5, ew * 1.2, math.pi * 1.15, math.pi * 1.85)
        _c(ctx, INK); ctx.set_line_width(max(1.0, 0.05 * R)); ctx.stroke()
        return
    ctx.save()
    ctx.translate(ex, ey)
    ctx.scale(ew, eh)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, EYE_WHITE); ctx.fill_preserve()
    _c(ctx, INK); ctx.set_line_width(max(0.9, 0.05 * R)); ctx.stroke()
    _circle(ctx, ex + 0.3 * ew, ey + 0.05 * eh, max(0.7, 0.5 * ew), INK, outline=False)
    if R > 14:
        _circle(ctx, ex + 0.1 * ew, ey - 0.2 * eh, 0.018 * R, (1, 1, 1), outline=False)


def _brows(ctx, cx, cy, R, expr):
    outer, inner, thick = BROW.get(expr, BROW["neutral"])
    by = cy - 0.30 * R
    lw = max(1.4, 0.09 * R * thick)
    for ex in (cx + 0.15 * R, cx + 0.50 * R):
        p = (ex - 0.15 * R, by + outer * R)
        q = (ex + 0.15 * R, by + inner * R)
        _seg(ctx, p, q, lw, INK, outline=False)


def _head(ctx, cx, cy, R, expr, vis, skin, trim):
    lw = max(1.5, 0.10 * R)
    _circle(ctx, cx - 0.92 * R, cy + 0.08 * R, 0.22 * R, shade(skin, 0.88), lw=max(1.0, 0.05 * R))
    _circle(ctx, cx, cy, R, shade(skin, 0.78), outline=False)
    _circle(ctx, cx - 0.06 * R, cy - 0.06 * R, 0.92 * R, skin, outline=False)
    _circle(ctx, cx - 0.42 * R, cy - 0.42 * R, 0.30 * R, mix(skin, (1, 1, 1), 0.18), outline=False)
    # tóc: ôm đỉnh đầu dưới mũ, búi sau gáy
    ctx.arc(cx, cy, 0.92 * R, math.pi * 1.05, math.pi * 1.95)
    ctx.set_line_width(0.22 * R); _c(ctx, HAIR); ctx.stroke()
    _circle(ctx, cx - 0.98 * R, cy - 0.10 * R, 0.20 * R, HAIR, outline=False)
    eh = EYE_H.get(expr, EYE_H["neutral"]) * R
    for ex in (cx + 0.15 * R, cx + 0.50 * R):
        _eye(ctx, ex, cy - 0.10 * R, R, eh, expr)
    _brows(ctx, cx, cy, R, expr)
    _seg(ctx, (cx + 0.58 * R, cy - 0.02 * R), (cx + 0.66 * R, cy + 0.20 * R),
         max(1.0, 0.07 * R), shade(skin, 0.60), outline=False)
    _mouth(ctx, cx + 0.34 * R, cy + 0.45 * R, R, vis, expr)
    ctx.arc(cx, cy, R, 0, TAU)
    _c(ctx, OUTLINE); ctx.set_line_width(lw); ctx.stroke()
    # bóng mũ đổ xuống trán (ánh sáng từ trên-trái)
    _poly(ctx, [(cx - 0.50 * R, cy - 0.80 * R), (cx + 0.50 * R, cy - 0.80 * R),
                (cx + 0.42 * R, cy - 0.66 * R), (cx - 0.42 * R, cy - 0.66 * R)], (0.03, 0.03, 0.03), outline=False)
    # mũ cánh chuồn
    _poly(ctx, [(cx - 0.50 * R, cy - 0.80 * R), (cx + 0.50 * R, cy - 0.80 * R),
                (cx + 0.42 * R, cy - 1.42 * R), (cx - 0.42 * R, cy - 1.42 * R)], HAT, lw=lw * 0.6)
    _poly(ctx, [(cx - 0.46 * R, cy - 1.00 * R), (cx - 1.30 * R, cy - 1.18 * R),
                (cx - 1.22 * R, cy - 1.30 * R), (cx - 0.46 * R, cy - 1.22 * R)], HAT, lw=lw * 0.5)
    _poly(ctx, [(cx + 0.46 * R, cy - 1.00 * R), (cx + 1.30 * R, cy - 1.18 * R),
                (cx + 1.22 * R, cy - 1.30 * R), (cx + 0.46 * R, cy - 1.22 * R)], HAT, lw=lw * 0.5)
    _seg(ctx, (cx - 0.46 * R, cy - 0.86 * R), (cx + 0.46 * R, cy - 0.86 * R),
         max(1.0, 0.10 * R), trim, outline=False)


def _limb(ctx, p, q, w0, w1, rgb):
    """Thân tay thon: rộng w0 ở p, thu còn w1 ở q."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    _poly(ctx, [(p[0] + nx * w0, p[1] + ny * w0), (q[0] + nx * w1, q[1] + ny * w1),
                (q[0] - nx * w1, q[1] - ny * w1), (p[0] - nx * w0, p[1] - ny * w0)], rgb, lw=1.6)
    return (dx / L, dy / L, nx, ny)


def _hand(ctx, x, y, skin, ang=0.0, r=3.8):
    """Bàn tay: oval + ngón cái, lộ ra khỏi cổ tay áo."""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.save(); ctx.scale(1.0, 0.8); ctx.arc(0, 0, r, 0, TAU); ctx.restore()
    _c(ctx, skin); ctx.fill_preserve(); _c(ctx, OUTLINE); ctx.set_line_width(1.0); ctx.stroke()
    _circle(ctx, -r * 0.75, -r * 0.45, r * 0.42, shade(skin, 0.92), lw=0.8)
    ctx.restore()


def _arm(ctx, sh, a, skin, robe, trim):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 14)
    _limb(ctx, sh, e, 6.5, 5.5, robe)
    ux, uy, nx, ny = _limb(ctx, e, h, 5.5, 4.2, robe)
    # cổ tay áo viền màu trim
    cx, cy = h[0] - ux * 2, h[1] - uy * 2
    _seg(ctx, (cx - nx * 5, cy - ny * 5), (cx + nx * 5, cy + ny * 5), 2.4, trim)
    _hand(ctx, h[0] + ux * 3, h[1] + uy * 3, skin, math.atan2(uy, ux) - math.pi / 2)


def _legs(ctx, hip, p):
    """Quần và giày: chân dài 46 đơn vị, bàn chân chạm đất (y≈0)."""
    for ang, off in ((p["legB"][0], -6), (p["legF"][0], 6)):
        top = (hip[0] + off, hip[1] + 6)
        foot = _pt(top, ang, 46)
        col = shade(PANTS, 0.85) if off < 0 else PANTS
        _seg(ctx, top, foot, 10, col)
        _poly(ctx, [(foot[0] - 4, foot[1] - 4), (foot[0] + 9, foot[1] - 4),
                    (foot[0] + 10, foot[1]), (foot[0] - 4, foot[1])], SHOE, lw=1.0)


def _full(ctx, anim, ph, skin, trim, inner, belt, expr, vis):
    # attack là cử chỉ hạ lệnh (wave): tay vung cao, không đâm giáo
    attack = "wave" if anim == "attack" else "thrust"
    p = pose(anim, ph, attack)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    _legs(ctx, hip, p)
    _arm(ctx, sh, p["armB"], shade(skin, 0.85), ROBE_DARK, trim)
    # thân áo bào: vạt tối bên phải, hem hơi loe
    hem_r, hem_l = (hip[0] + 25, -10), (hip[0] - 25, -10)
    _poly(ctx, [(sh[0] - 11 * n[0], sh[1] - 11 * n[1]), (sh[0] + 11 * n[0], sh[1] + 11 * n[1]), hem_r, hem_l],
          ROBE, lw=2.2)
    _poly(ctx, [sh, (sh[0] + 11 * n[0], sh[1] + 11 * n[1]), hem_r, (hip[0], -10)], ROBE_DARK, outline=False)
    # nếp gấp áo bào
    for dx in (-10, 0, 9):
        _seg(ctx, (hip[0] + dx * 0.6, -12), (hip[0] + dx * 1.2, -36), 1.2, shade(ROBE, 0.6), outline=False)
    # cổ áo trong + viền
    _poly(ctx, [(sh[0] - 7, sh[1] - 2), (sh[0] + 7, sh[1] - 2), (sh[0] + 1, sh[1] + 16)], inner, lw=1.0)
    _poly(ctx, [(sh[0] - 7, sh[1] - 2), (sh[0] - 3, sh[1] - 2), (sh[0] + 1, sh[1] + 16)], trim, lw=1.0)
    _seg(ctx, (hip[0] - 16, hip[1] + 4), (hip[0] + 16, hip[1] + 4), 4, belt, outline=False)
    _arm(ctx, sh, p["armF"], skin, ROBE, trim)
    _head(ctx, head[0], head[1], 9.5, expr, vis, skin, trim)
    ctx.restore()


def _bust(ctx, skin, trim, inner, belt, expr, vis):
    # bóng đổ của bust xuống mặt bàn (ánh sáng từ trên-trái → bóng lệch phải)
    _ellipse(ctx, 8, 74, 70, 6, (0, 0, 0), 0.22)
    _poly(ctx, [(-10, -40), (10, -40), (12, -18), (-12, -18)], shade(skin, 0.85), outline=False)
    body = [(-60, -8), (-30, -26), (30, -26), (60, -8), (62, 70), (-62, 70)]
    _poly(ctx, body, ROBE, lw=2.5)
    _poly(ctx, [(6, -26), (30, -26), (60, -8), (62, 70), (6, 70)], ROBE_DARK, outline=False)
    _poly(ctx, [(-56, -4), (-46, -2), (-50, 60), (-58, 60)], mix(ROBE, (1, 1, 1), 0.22), outline=False)
    for dx in (-30, 22, 42):
        _seg(ctx, (dx, -18), (dx * 0.9 + 4, 20), 1.4, shade(ROBE, 0.62), outline=False)
    # cổ áo trong
    _poly(ctx, [(-10, -26), (10, -26), (0, 8)], inner, lw=1.5)
    _poly(ctx, [(-18, -26), (-10, -26), (0, 8), (-6, 2)], trim, lw=1.5)
    _poly(ctx, [(18, -26), (10, -26), (0, 8), (6, 2)], shade(trim, 0.85), lw=1.5)
    _poly(ctx, [(-50, 30), (50, 30), (52, 38), (-52, 38)], belt, lw=1.5)
    # tay áo côn: từ vai xuống cổ tay, cuối tay giấu sau đai
    _limb(ctx, (-52, -12), (-50, 40), 12, 10, ROBE)
    _limb(ctx, (52, -12), (50, 40), 12, 10, ROBE_DARK)
    _seg(ctx, (-61, 40), (-40, 42), 2.4, trim)
    _seg(ctx, (61, 40), (40, 42), 2.4, shade(trim, 0.8))
    # tay: bàn tay ló ra dưới đai, khép hai bên
    _hand(ctx, -22, 44, skin, -0.3, 4.4)
    _hand(ctx, 22, 44, shade(skin, 0.85), 0.3, 4.4)
    _head(ctx, 0, -62, 30, expr, vis, skin, trim)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc tại điểm chạm đất, quay mặt sang phải.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao ~60 đơn vị.
    anim: idle | walk | run | attack | die | dead ; expr: neutral | angry | determined |
    sad | shout | smile | fear ; mouth: X | A | E | I | O | U | F."""
    kit = kit or {}
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    inner = hex2rgb(kit.get("mau_ao", "#795548"))
    belt = hex2rgb(kit.get("mau_giap", "#795548"))
    if expr not in BROW:
        expr = "neutral"
    vis = mouth if mouth in VIS else "X"
    ctx.save()
    if view == "bust":
        _bust(ctx, skin, trim, inner, belt, expr, vis)
    else:
        if anim not in ("die", "dead"):
            _ground_shadow(ctx, 0, 0, 34)
        _full(ctx, anim, ph, skin, trim, inner, belt, expr, vis)
    ctx.restore()
