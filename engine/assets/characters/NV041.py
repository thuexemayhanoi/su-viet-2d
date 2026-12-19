# -*- coding: utf-8 -*-
"""NV041 - Dương Tư Húc, tướng nhà Đường (hoạn quan cầm quân, mặt lạnh).

Vẽ kiểu cắt giấy 2D bằng cairo. Ánh sáng: một nguồn chính ở phía trên-trái (giờ ngọ),
mặt tối đổ về phải, bóng đổ dưới chân. Chỉ dùng math, pycairo và các hàm trong engine.rig.
"""
import math
from engine.rig import (draw_human, pose, UNIT_TYPES, _seg, _poly, _circle, _pt,
                        hex2rgb, shade, mix, OUTLINE)

META = {"id": "NV041", "ten": "Dương Tư Húc", "height": 1.0}

TAU = math.tau
DARK = (0.12, 0.08, 0.06)
WHITE = (0.96, 0.94, 0.90)
LIGHT = (1.0, 0.97, 0.9)
FULL_FACE_SCALE = 1.7    # phóng đại mặt ở toàn thân để biểu cảm đọc được

# bo/bi = độ cao lông mày ngoài/trong, eh = độ mở mắt, cd = khóe miệng (+ xuống, - cười),
# lid = độ nghiêng mí trên (trái, phải), open = mở miệng tối thiểu, smile = mắt cười,
# brow_in = lông mày trong nhíu xuống, lower = mí dưới căng
EXPR = {
    "neutral":    dict(bo=-4.6, bi=-4.6, eh=1.0, cd=0.0, lid=(0.0, 0.0), brow_in=0.0, lower=0.0),
    "angry":      dict(bo=-6.8, bi=-1.4, eh=0.5, cd=1.0, lid=(-1.4, -0.3), brow_in=1.0, lower=0.4),
    "determined": dict(bo=-5.6, bi=-3.4, eh=0.6, cd=0.3, lid=(-0.7, -0.3), brow_in=0.5, lower=0.2),
    "sad":        dict(bo=-2.4, bi=-7.2, eh=0.75, cd=1.8, lid=(-0.2, -1.2), brow_in=0.0, lower=0.6),
    "shout":      dict(bo=-7.4, bi=-7.4, eh=1.6, cd=0.4, open=2.6, lid=(0.0, 0.0), brow_in=0.0, lower=0.0),
    "smile":      dict(bo=-5.4, bi=-5.4, eh=0.0, cd=-1.5, smile=True, lid=(0.0, 0.0), brow_in=0.0, lower=0.0),
    "fear":       dict(bo=-7.2, bi=-6.0, eh=1.7, cd=0.5, open=1.4, lid=(0.0, 0.0), brow_in=0.0, lower=0.0),
}

# Khẩu hình: (độ mở, độ rộng, độ chu môi, có răng trên)
VIS = {
    "X": (0.0, 3.0, 0.0, False),   # m, b, p (ngậm)
    "A": (2.8, 3.4, 0.0, False),   # a, ă, â: mở to, rộng
    "E": (1.4, 3.6, 0.0, False),   # e, ê: vừa, rộng
    "I": (0.4, 4.2, 0.0, False),   # i, y: dẹt, rất rộng
    "O": (2.2, 1.9, 1.0, False),   # o, ô, ơ: tròn, hẹp
    "U": (1.0, 1.4, 1.8, False),   # u, ư: chu môi mạnh
    "F": (0.4, 3.0, 0.0, True),    # ph, v: răng trên chạm môi dưới
}

ANIM_MAP = {"idle": "idle", "walk": "walk", "run": "run", "attack": "attack",
            "die": "die", "dead": "dead"}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _bez(p0, c, p1, t):
    u = 1 - t
    return (u * u * p0[0] + 2 * u * t * c[0] + t * t * p1[0],
            u * u * p0[1] + 2 * u * t * c[1] + t * t * p1[1])


def _eye(ctx, cx, cy, e, closed):
    """Mắt phượng: rộng hơn, đuôi dài, mí trên dày để đọc được ở cỡ nhỏ."""
    if closed:
        _seg(ctx, (cx - 1.9, cy), (cx + 1.9, cy + 0.3), 1.0, DARK, outline=False)
        return
    if e.get("smile"):
        ctx.new_path()
        ctx.arc(cx, cy + 1.4, 1.9, -2.6, -0.55)
        ctx.set_line_width(1.1)
        _c(ctx, DARK)
        ctx.stroke()
        return
    eh = max(e["eh"], 0.4)
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(1.9, eh)
    ctx.arc(0, 0, 1.0, 0, TAU)
    ctx.restore()
    _c(ctx, WHITE)
    ctx.fill_preserve()
    ctx.set_line_width(0.5)
    _c(ctx, DARK)
    ctx.stroke()
    _circle(ctx, cx + 0.6, cy + 0.05, 0.7, DARK, outline=False)
    lid = e.get("lid", (0.0, 0.0))
    # mí trên dày, đuôi mắt kéo dài
    _seg(ctx, (cx - 2.1, cy - eh * 0.8 + lid[0]), (cx + 2.5, cy - eh * 0.9 + lid[1]), 1.2, DARK, outline=False)
    # mí dưới: nét mảnh, độ căng theo biểu cảm
    low = e.get("lower", 0.0)
    _seg(ctx, (cx - 1.4, cy + eh * 0.7 - low), (cx + 1.9, cy + eh * 0.55), 0.5, shade(DARK, 1.4), outline=False)


def _mouth(ctx, vis, expr, skin):
    op, w, pout, teeth = VIS.get(vis, VIS["X"])
    e = EXPR.get(expr, EXPR["neutral"])
    if vis != "X" and "open" in e:
        op = max(op, e["open"])
    if e.get("smile"):
        w += 0.5
    cx = 5.8
    yc = 5.2
    corner = e["cd"]
    L = (cx - w / 2, yc + corner)
    R = (cx + w / 2, yc + corner)
    if pout:
        # khối môi chu ra, sáng hơn da
        _circle(ctx, cx + 0.8, yc + 0.4, 1.2 * pout / 1.4 + 0.5, shade(skin, 1.08), outline=False)
    if op > 0.25:
        up = [_bez(L, (cx, yc - 0.6 - pout * 0.4), R, t / 6) for t in range(7)]
        lo = [_bez(R, (cx, yc + op * 1.7 + corner * 0.3 + pout * 0.3), L, t / 6) for t in range(7)]
        _poly(ctx, up + lo, (0.22, 0.07, 0.06), outline=False)
        ctx.new_path()
        ctx.move_to(*L)
        for p in up[1:]:
            ctx.line_to(*p)
        _c(ctx, DARK)
        ctx.set_line_width(0.8)
        ctx.stroke()
        if teeth:
            ctx.rectangle(cx - w * 0.35, yc - 0.05, w * 0.7, 0.8)
            _c(ctx, (0.97, 0.96, 0.92))
            ctx.fill()
    else:
        ctx.new_path()
        ctx.move_to(*L)
        for t in range(1, 7):
            ctx.line_to(*_bez(L, (cx, yc + 0.5 + pout * 0.3), R, t / 6))
        ctx.set_line_width(1.1)
        _c(ctx, DARK)
        ctx.stroke()
    # nếp khóe miệng khi buồn/giận
    if corner > 0.6:
        _seg(ctx, (L[0] - 0.4, L[1] - 0.2), (L[0] - 1.6, L[1] + 0.8), 0.7, shade(skin, 0.5), outline=False)


def _face(ctx, expr, mouth, skin, closed):
    """Mặt nhìn nghiêng sang phải; gốc = tâm đầu, bán kính đầu 9.5 đơn vị."""
    e = EXPR.get(expr, EXPR["neutral"])
    # tai (bên trái đầu)
    _circle(ctx, -2.8, 0.6, 2.2, shade(skin, 0.85), outline=False)
    _c(ctx, shade(skin, 0.6), 0.5)
    ctx.arc(-2.6, 0.7, 0.9, 0, TAU)
    ctx.fill()
    # bóng má bên phải (ánh sáng từ trái)
    _c(ctx, shade(skin, 0.7), 0.30)
    ctx.arc(4.5, 2.5, 4.6, 0, TAU)
    ctx.fill()
    # lông mày dày, đầu trong nhíu xuống khi giận
    bi = e["bi"] + e.get("brow_in", 0.0) * 1.2
    _seg(ctx, (0.6, e["bo"]), (6.4, bi), 1.6, DARK, outline=False)
    # mắt
    _eye(ctx, 3.6, -1.4, e, closed)
    # nếp mũi - má
    _seg(ctx, (5.4, 1.2), (4.2, 4.8), 0.6, shade(skin, 0.55), outline=False)
    # sống mũi và cánh mũi
    ctx.move_to(5.6, -1.4)
    ctx.line_to(8.7, 1.4)
    ctx.curve_to(8.4, 2.2, 7.4, 2.2, 6.8, 2.0)
    ctx.set_line_width(0.9)
    _c(ctx, shade(skin, 0.5))
    ctx.stroke()
    # bóng dưới mũi
    _seg(ctx, (6.2, 2.9), (7.0, 2.7), 0.6, shade(skin, 0.6), outline=False)
    _mouth(ctx, mouth, expr, skin)


def _shadow(ctx, cx, cy, rx, ry, a):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(1.0, ry / rx)
    ctx.arc(0, 0, rx, 0, TAU)
    ctx.restore()
    _c(ctx, (0.0, 0.0, 0.0), a)
    ctx.fill()


def _full(ctx, kit, anim, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    rig_anim = ANIM_MAP.get(anim, "idle")
    ctx.save()
    # bóng đổ dưới chân lệch về phía đối diện nguồn sáng (trái-trên): đẩy sang phải
    _shadow(ctx, 6, 0, 38, 6, 0.30)
    draw_human(ctx, kit, "sword_shield", rig_anim, ph, 1.0, cape=True)
    p = pose(rig_anim, ph, UNIT_TYPES["sword_shield"][2])
    hip = (0, -50 - p["bob"])
    sh = _pt(hip, 180 + p["lean"], 30)
    head = _pt(sh, 180 + p["lean"], 12)
    closed = anim in ("die", "dead")
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    # mặt bám theo đầu: đặt tâm mặt tại đầu, kéo nhẹ xuống để khớp cổ
    ctx.translate(head[0], head[1] + 0.8)
    ctx.scale(FULL_FACE_SCALE, FULL_FACE_SCALE)
    _face(ctx, expr if not closed else "neutral", mouth, skin, closed)
    ctx.restore()
    ctx.restore()


def _bust(ctx, kit, expr, mouth, ph):
    cloth = hex2rgb(kit.get("mau_ao", "#6D4C41"))
    armor = hex2rgb(kit.get("mau_giap", "#9E9E9E"))
    trim = hex2rgb(kit.get("mau_vien", "#F44336"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    flag = hex2rgb(kit.get("mau_co", "#B71C1C"))
    breath = 1.2 * math.sin(TAU * ph)
    ctx.save()
    ctx.translate(0, breath)
    # áo choàng (ánh sáng trái, phần phải tối) kèm nếp gấp
    _poly(ctx, [(-54, 70), (-56, -6), (-44, -26), (-20, -36), (20, -36), (44, -26), (56, -6), (54, 70)], cloth, lw=2.5)
    _poly(ctx, [(22, -34), (44, -24), (54, -6), (52, 70), (30, 70), (34, -6)], shade(cloth, 0.7), outline=False)
    _seg(ctx, (-40, 40), (-44, 68), 1.5, shade(cloth, 0.6), outline=False)
    # giáp ngực với hàng ô lamellar
    _poly(ctx, [(-30, -32), (30, -32), (34, 8), (28, 44), (-28, 44), (-34, 8)], armor, lw=2)
    for i in range(5):
        y = -20 + i * 12
        _seg(ctx, (-31, y), (31, y), 1.0, shade(armor, 0.62), outline=False)
    _poly(ctx, [(-30, -30), (-14, -30), (-20, 40), (-28, 40)], mix(armor, (1, 1, 1), 0.28), outline=False)
    _seg(ctx, (-30, -33), (30, -33), 5, trim)
    # vai giáp
    _poly(ctx, [(-50, -18), (-22, -36), (-18, -24), (-44, -6)], armor, lw=2)
    _poly(ctx, [(50, -18), (22, -36), (18, -24), (44, -6)], shade(armor, 0.8), lw=2)
    # cổ và bóng cằm
    _poly(ctx, [(-10, -46), (10, -46), (12, -30), (-12, -30)], shade(skin, 0.9), lw=1.5)
    _c(ctx, (0.0, 0.0, 0.0), 0.35)
    ctx.arc(3, -42, 11, 0, math.pi)
    ctx.fill()
    # đầu (tâm (0,-68), bán kính 27)
    _circle(ctx, 0, -68, 27, skin, lw=2.2)
    _c(ctx, (0.05, 0.05, 0.05), 0.18)
    ctx.arc(9, -66, 18, -1.0, 1.0)
    ctx.line_to(9, -66)
    ctx.fill()
    # mũ sắt, vành y=-86, đỉnh y=-100
    ctx.arc(0, -72, 28, math.pi, TAU)
    ctx.line_to(29, -86)
    ctx.line_to(-29, -86)
    ctx.close_path()
    _c(ctx, armor)
    ctx.fill_preserve()
    ctx.set_line_width(2)
    _c(ctx, OUTLINE)
    ctx.stroke()
    _poly(ctx, [(-26, -86), (26, -86), (24, -80), (-24, -80)], shade(armor, 0.55), outline=False)
    # vệt sáng trên vòm mũ (nguồn sáng trái-trên)
    _c(ctx, (1, 1, 1), 0.28)
    ctx.arc(0, -72, 22, 3.75, 4.45)
    ctx.set_line_width(3)
    ctx.stroke()
    _seg(ctx, (-30, -86), (30, -86), 4, trim)
    _poly(ctx, [(-16, -100), (-8, -101), (-6, -90), (-14, -90)], flag, lw=1)
    # mặt
    ctx.save()
    ctx.translate(0, -66)
    ctx.scale(2.6, 2.6)
    _face(ctx, expr, mouth, skin, False)
    ctx.restore()
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, 100 đơn vị = 1,8 m.
       view="bust": cận cảnh nửa người, gốc ở giữa ngực, đầu cao khoảng 60 đơn vị.
       anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
       expr: neutral | angry | determined | sad | shout | smile | fear
       mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in VIS:
        mouth = "X"
    ph = ph % 1.0
    if view == "bust":
        _bust(ctx, kit, expr, mouth, ph)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
