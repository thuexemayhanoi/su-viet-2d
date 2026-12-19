# -*- coding: utf-8 -*-
"""NV168 - Bùi Thị Xuân, nữ tướng Tây Sơn (1788).
Áo chẽn đỏ, cổ và vạt đen, khăn đỏ (kit K23), song kiếm, giỏi luyện voi.
Ánh sáng: một nguồn sáng chiều từ trên-trái; phía phải/trước của thân và mặt tối hơn.
Không chữ Latin trên trang phục; không máu me."""
import math
from engine.rig import pose, _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV168", "ten": "Bùi Thị Xuân", "height": 1.0}

TAU = math.tau
LIGHT = (-0.6, -0.8)                 # hướng nguồn sáng (trên-trái)
HAIR = (0.07, 0.05, 0.04)
IRON = (0.80, 0.82, 0.84)
MOUTH_IN = (0.30, 0.09, 0.08)
TEETH = (0.96, 0.94, 0.88)
WHITE = (0.95, 0.94, 0.90)

# khẩu hình: (độ rộng, độ mở, tròn môi)
VISEME = {
    "X": (1.6, 0.0, False),   # m, b, p: ngậm môi
    "A": (1.5, 2.6, False),   # a, ă, â
    "E": (2.1, 1.4, False),   # e, ê
    "I": (2.6, 0.5, False),   # i, y
    "O": (1.2, 2.2, True),    # o, ô, ơ
    "U": (0.9, 1.0, True),    # u, ư
    "F": (1.8, 0.8, False),   # ph, v: răng trên chạm môi dưới
}
EXPR_LIFT = {"neutral": 0.0, "smile": 1.2, "sad": -1.2, "angry": -0.6,
             "determined": -0.3, "shout": 0.0, "fear": -0.4}
BROW = {  # (y đầu trong gần mũi, y đầu ngoài, độ dày)
    "neutral": (-3.6, -3.8, 0.7), "angry": (-4.6, -2.6, 1.0),
    "determined": (-3.4, -3.4, 1.3), "sad": (-3.0, -4.8, 0.7),
    "shout": (-5.2, -5.2, 0.8), "smile": (-3.8, -4.0, 0.6), "fear": (-5.4, -4.8, 0.7),
}
EYE_RY = {"neutral": 0.85, "angry": 0.55, "determined": 0.7, "sad": 0.75, "shout": 1.15, "fear": 1.3}
LID = {"angry": (-1.4, -0.6), "determined": (-1.0, -1.0), "sad": (-0.6, -1.2)}


def _rgb(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _ell_path(ctx, x, y, rx, ry):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()


def _ell(ctx, x, y, rx, ry, rgb, lw=0.6, line=True, a=1.0):
    _ell_path(ctx, x, y, rx, ry)
    _rgb(ctx, rgb, a)
    if line:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _rgb(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


# ---------------------------------------------------------------- miệng
def _mouth_path(ctx, mx, my, w, op, lift, rnd):
    ctx.new_path()
    if rnd:
        _ell_path(ctx, mx, my, w * 0.8, op * 0.9)
        return
    ctx.move_to(mx - w, my - lift)
    ctx.curve_to(mx - w * 0.4, my - op * 0.9, mx + w * 0.4, my - op * 0.9, mx + w, my - lift * 0.8)
    ctx.curve_to(mx + w * 0.4, my + op * 1.1, mx - w * 0.4, my + op * 1.1, mx - w, my - lift)
    ctx.close_path()


def _mouth(ctx, mx, my, w, op, lift, rnd):
    if op < 0.3 and not rnd:            # môi ngậm: một nét cong
        ctx.new_path()
        ctx.move_to(mx - w, my - lift)
        ctx.curve_to(mx - w * 0.3, my + 0.7, mx + w * 0.3, my + 0.7, mx + w, my - lift * 0.8)
        _rgb(ctx, MOUTH_IN)
        ctx.set_line_width(0.55)
        ctx.stroke()
        return
    _mouth_path(ctx, mx, my, w, op, lift, rnd)
    _rgb(ctx, MOUTH_IN)
    ctx.fill_preserve()
    ctx.set_line_width(0.4)
    _rgb(ctx, OUTLINE)
    ctx.stroke_preserve()
    if not rnd and op >= 0.7:           # hàm răng trên (cắt theo miệng)
        ctx.save()
        ctx.clip()
        ctx.rectangle(mx - w, my - op * 0.9, 2 * w, 0.6)
        _rgb(ctx, TEETH)
        ctx.fill()
        ctx.restore()
    ctx.new_path()


# ---------------------------------------------------------------- đầu (toạ độ chuẩn: bán kính 10)
def _head(ctx, R, kit, expr, mouth, wrap):
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    skin_sh = shade(skin, 0.70)
    cloth = hex2rgb(kit.get("mau_ao", "#C62828"))
    ctx.save()
    ctx.scale(R / 10.0, R / 10.0)
    # búi tóc sau gáy và khối tóc
    _ell(ctx, -8.8, -5.5, 4.2, 4.2, HAIR)
    _ell(ctx, -0.6, -0.8, 10.4, 10.2, HAIR)
    # mặt: nền tối, phần sáng ốp theo nguồn sáng
    _ell(ctx, 0.6, 0.6, 8.6, 9.2, skin_sh, line=False)
    ctx.save()
    _ell_path(ctx, 0.6, 0.6, 8.6, 9.2)
    ctx.clip()
    _ell(ctx, 0.6 + LIGHT[0] * 0.9, 0.6 + LIGHT[1] * 0.9, 8.0, 8.6, skin, line=False)
    ctx.restore()
    _ell_path(ctx, 0.6, 0.6, 8.6, 9.2)
    ctx.set_line_width(0.6)
    _rgb(ctx, OUTLINE)
    ctx.stroke()
    _ell(ctx, -1.8, 1.5, 1.5, 2.0, skin_sh, lw=0.4)           # tai
    if wrap:                                                    # khăn vấn đỏ
        ctx.new_path()
        ctx.arc(0, 0, 9.4, math.pi * 1.02, math.pi * 1.98)
        ctx.set_line_cap(1)
        _rgb(ctx, OUTLINE); ctx.set_line_width(5.2); ctx.stroke_preserve()
        _rgb(ctx, cloth); ctx.set_line_width(3.6); ctx.stroke()
        _ell(ctx, -9.2, -4.2, 2.2, 2.2, cloth, lw=0.4)
        _poly(ctx, [(-9.5, -3.0), (-14.5, 1.5), (-13.6, 4.2), (-8.8, 0.6)], cloth, lw=0.6)
        _poly(ctx, [(-10.0, -5.5), (-15.5, -6.2), (-14.8, -2.5), (-9.5, -2.0)], cloth, lw=0.6)
    else:                                                       # mái trán
        _poly(ctx, [(-5.5, -6.5), (2.5, -9.6), (8.6, -4.6), (6.0, -6.2), (2.0, -5.0), (-2.0, -3.8), (-5.5, -2.5)],
              HAIR, lw=0.5)
    # lông mày, mắt
    yl, yr, bw = BROW.get(expr, BROW["neutral"])
    _seg(ctx, (1.0, yl), (6.6, yr), bw, HAIR, outline=False)
    for ex in (2.2, 5.6):
        ey = -0.3
        if expr == "smile":
            ctx.new_path()
            ctx.arc(ex, ey + 0.3, 1.1, math.pi * 1.1, math.pi * 1.9)
            _rgb(ctx, HAIR); ctx.set_line_width(0.5); ctx.stroke()
            continue
        ry = EYE_RY.get(expr, 0.85)
        _ell(ctx, ex, ey, 1.1, ry, WHITE, lw=0.35)
        _ell(ctx, ex + 0.25, ey + 0.05, 0.55, min(ry, 0.9), HAIR, line=False)
        if expr in LID:
            l0, l1 = LID[expr]
            _seg(ctx, (ex - 1.3, l0), (ex + 1.3, l1), 0.7, HAIR, outline=False)
    # sống mũi và cánh mũi
    _seg(ctx, (7.9, 0.6), (8.5, 2.6), 0.7, shade(skin, 0.6), outline=False)
    _seg(ctx, (8.5, 2.6), (7.4, 3.0), 0.6, shade(skin, 0.6), outline=False)
    if expr in ("smile", "shout"):                              # má ửng
        _ell(ctx, 4.0, 3.4, 1.2, 0.8, mix(skin, (0.9, 0.3, 0.3), 0.3), line=False, a=0.6)
    # miệng theo khẩu hình và cảm xúc
    w, op, rnd = VISEME.get(mouth, VISEME["X"])
    lift = EXPR_LIFT.get(expr, 0.0)
    if expr == "shout":
        op, rnd = max(op, 1.8) + 0.8, False
    elif expr == "fear":
        op += 0.5
    elif expr == "determined":
        w *= 0.85
    _mouth(ctx, 5.0, 5.8, w, op, lift, rnd)
    ctx.restore()


# ---------------------------------------------------------------- thân và tay chân
def _leg(ctx, hip, lg, col, foot_col):
    k = _pt(hip, lg[0], 25)
    f = _pt(k, lg[0] - lg[1], 24)
    _seg(ctx, hip, k, 9, col)
    _seg(ctx, k, f, 8, col)
    _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
          foot_col, lw=1)


def _arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    _seg(ctx, sh, e, 7, col)
    _seg(ctx, e, h, 6, col)
    _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
    return h, a[0] + a[1]


def _sword(ctx, hand, ang, trim):
    """Kiếm cầm ở tay, lưỡi chạy theo hướng cẳng tay."""
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    pr = (-d[1], d[0])
    grip = (hand[0] - d[0] * 7, hand[1] - d[1] * 7)
    tip = (hand[0] + d[0] * 44, hand[1] + d[1] * 44)
    _seg(ctx, grip, hand, 2.6, (0.25, 0.15, 0.08))
    _seg(ctx, (hand[0] + pr[0] * 5, hand[1] + pr[1] * 5), (hand[0] - pr[0] * 5, hand[1] - pr[1] * 5), 2.2, trim)
    _seg(ctx, hand, tip, 2.8, IRON)
    _seg(ctx, (hand[0] + d[0] * 8 + pr[0] * 0.8, hand[1] + d[1] * 8 + pr[1] * 0.8),
         (tip[0] - d[0] * 3 + pr[0] * 0.8, tip[1] - d[1] * 3 + pr[1] * 0.8), 0.8, (0.95, 0.96, 0.98), outline=False)


def _draw_full(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#C62828"))
    armor = hex2rgb(kit.get("mau_giap", "#212121"))
    trim = hex2rgb(kit.get("mau_vien", "#FFEB3B"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    wrap = kit.get("mu") == "headwrap"
    p = pose(anim, ph, "slash")
    pants = mix(armor, (0.25, 0.22, 0.20), 0.35)
    far_cloth = shade(cloth, 0.78)
    far_pants = shade(pants, 0.80)
    far_skin = shade(skin, 0.80)

    # bóng đổ dưới chân, lệch sang phải theo nguồn sáng trên-trái
    _ell(ctx, 9.0, 1.0, 40, 5.5, (0.10, 0.07, 0.05), line=False, a=0.30)

    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0.0, -50.0 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    # tay xa + song kiếm (phía sau thân, tối hơn)
    hB, aB = _arm(ctx, sh, p["armB"], far_cloth, far_skin)
    _sword(ctx, hB, aB, trim)
    _leg(ctx, hip, p["legB"], far_pants, shade(pants, 0.5))

    # thân áo chẽn đỏ, vạt đen phía trước, viền vàng
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, cloth)
    _poly(ctx, [(hip[0] + 1 * n[0], hip[1] + 1 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
                (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] + 1 * n[0], sh[1] + 1 * n[1])], armor, lw=1.5)
    _seg(ctx, (sh[0] - 9 * n[0], sh[1] - 9 * n[1]), (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), 2.5, trim, outline=False)
    # ánh sáng: phần trước thân (mặt xa nguồn sáng) hơi tối
    _poly(ctx, [(hip[0] + 1 * n[0], hip[1] + 1 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
                (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] + 1 * n[0], sh[1] + 1 * n[1])], (0, 0, 0), outline=False)
    # thắt lưng đỏ viền vàng
    _seg(ctx, (hip[0] - 12 * n[0], hip[1] - 1 * n[1] - 1), (hip[0] + 12 * n[0], hip[1] + 12 * n[1] * 0 - 1),
         3, trim, outline=False)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.9), lw=1.5)

    _leg(ctx, hip, p["legF"], pants, (0.10, 0.08, 0.07))

    # cổ và đầu
    _seg(ctx, sh, head, 6, shade(skin, 0.8))
    ctx.save()
    ctx.translate(head[0], head[1])
    _head(ctx, 9.5, kit, expr, mouth, wrap)
    ctx.restore()

    # tay gần + song kiếm
    hF, aF = _arm(ctx, sh, p["armF"], cloth, skin)
    _sword(ctx, hF, aF, trim)
    ctx.restore()


def _draw_bust(ctx, kit, expr, mouth, ph):
    cloth = hex2rgb(kit.get("mau_ao", "#C62828"))
    armor = hex2rgb(kit.get("mau_giap", "#212121"))
    trim = hex2rgb(kit.get("mau_vien", "#FFEB3B"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    wrap = kit.get("mu") == "headwrap"
    bob = 1.2 * math.sin(TAU * ph)
    ctx.save()
    ctx.translate(0, bob)
    if expr in ("shout", "determined"):      # nắm tay giơ lên khi hô
        _seg(ctx, (-38, -20), (-56, -48), 15, cloth)
        _circle(ctx, -58, -54, 7, skin, lw=1.2)
    # thân áo chẽn
    _poly(ctx, [(-40, -22), (-14, -34), (14, -34), (40, -22), (50, 70), (-50, 70)], cloth, lw=2.5)
    _poly(ctx, [(14, -34), (40, -22), (50, 70), (10, 70)], (0, 0, 0), outline=False)
    ctx.save()
    ctx.set_source_rgba(0, 0, 0, 0.18)
    ctx.restore()
    _poly(ctx, [(-14, -34), (14, -34), (6, -14), (0, -6), (-6, -14)], armor, lw=1.8)
    _poly(ctx, [(-6, -14), (0, -6), (6, -14), (6, 70), (-6, 70)], armor, lw=1.8)
    _seg(ctx, (-40, 30), (40, 30), 3, trim, outline=False)
    # cổ
    _poly(ctx, [(-7, -44), (7, -44), (7, -30), (-7, -30)], shade(skin, 0.8), lw=1.5)
    # đầu cận cảnh
    ctx.save()
    ctx.translate(0, -64)
    _head(ctx, 30, kit, expr, mouth, wrap)
    ctx.restore()
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc ở giữa ngực, đầu cao khoảng 60 đơn vị.
    anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
    expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    if expr not in BROW:
        expr = "neutral"
    if mouth not in VISEME:
        mouth = "X"
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _draw_bust(ctx, kit, expr, mouth, ph)
    else:
        _draw_full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
