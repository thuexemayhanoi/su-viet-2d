# -*- coding: utf-8 -*-
"""NV011 - Bà Man Thiện (mẹ Hai Bà). Cutout 2D bằng cairo.

Áo the nâu dài, tóc bạc búi sau gáy có trâm gỗ, dải thắt lưng màu #A0522D.
Ánh sáng chính từ phía trên-trái: mặt phải của thân, mặt và cổ đều tối hơn; bóng đổ lệch sang phải.
"""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV011", "ten": "Bà Man Thiện", "height": 1.0, "mau": "#A0522D"}

TAU = math.tau
HAIR = (0.84, 0.82, 0.80)
HAIR_DK = (0.58, 0.56, 0.54)
BROW = (0.20, 0.13, 0.10)
INK = (0.14, 0.07, 0.05)
LIP = (0.62, 0.30, 0.28)
TEETH = (0.97, 0.95, 0.90)
WOOD = (0.38, 0.22, 0.10)
SHOE = (0.18, 0.11, 0.07)

# bi/bo: lệch y đầu trong/đầu ngoài lông mày; eye: độ mở mắt; curve: cong miệng; open: há miệng
EXPR = {
    "neutral":    dict(bi=0.0, bo=0.0, eye=0.85, curve=0.0, open=0.0),
    "angry":      dict(bi=5.0, bo=-1.5, eye=0.65, curve=-3.0, open=0.0),
    "determined": dict(bi=2.5, bo=0.0, eye=0.80, curve=-1.5, open=0.0),
    "sad":        dict(bi=-4.5, bo=1.5, eye=0.75, curve=-4.5, open=0.0),
    "shout":      dict(bi=-2.5, bo=-3.5, eye=1.00, curve=0.0, open=0.80),
    "smile":      dict(bi=-1.0, bo=-1.0, eye=0.50, curve=6.0, open=0.0),
    "fear":       dict(bi=-5.5, bo=-4.5, eye=1.20, curve=-1.0, open=0.40),
}

# Khẩu hình tiếng Việt: (độ há, độ rộng, độ tròn môi)
VIS = {
    "A": (1.00, 13.0, 0.1),
    "E": (0.55, 15.0, 0.0),
    "I": (0.25, 16.0, 0.0),
    "O": (0.85, 7.0, 1.0),
    "U": (0.45, 6.0, 1.0),
    "F": (0.00, 10.0, 0.0),
}


def _ell(ctx, x, y, rx, ry, rgb, lw=0.9, outline=True):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgb(*rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        ctx.set_source_rgb(*OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _eye(ctx, x, y, op, skin):
    # mắt có tròng trắng viền tối để đọc được ở cỡ nhỏ
    _ell(ctx, x, y, 4.6, 3.2, (0.96, 0.93, 0.88), lw=0.8)
    _ell(ctx, x, y, 3.0, max(0.5, 3.0 * op), INK, lw=0.5, outline=False)
    _ell(ctx, x + 1.0, y - 1.0, 0.9, 0.9, (1, 1, 1), outline=False)
    _seg(ctx, (x - 5.0, y - 2.6 + 1.5 * (1 - op)), (x + 5.0, y - 2.6 + 1.5 * (1 - op)), 1.2, INK, outline=False)
    _seg(ctx, (x - 4.6, y + 3.8 - 1.2 * op), (x + 4.6, y + 3.8 - 1.2 * op), 0.9, shade(skin, 0.7), outline=False)


def _mouth(ctx, mouth, e):
    mx, my = 16.0, 14.0
    if mouth == "F":
        # răng trên chạm môi dưới: F/V
        _ell(ctx, mx, my + 0.6, 5.6, 2.6, LIP, lw=1.1)
        _poly(ctx, [(mx - 4.6, my - 1.6), (mx + 4.6, my - 1.6), (mx + 4.6, my - 0.2), (mx - 4.6, my - 0.2)],
              TEETH, outline=False)
        return
    if mouth in VIS:
        h, w, rnd = VIS[mouth]
    elif e["open"] > 0:
        h, w, rnd = e["open"], 9.0, 0.5
    else:
        c = e["curve"]
        ctx.set_line_width(2.2)
        ctx.set_line_cap(1)
        ctx.move_to(mx - 8, my - c)
        ctx.curve_to(mx - 4, my + 1.6, mx + 4, my + 1.6, mx + 8, my - c)
        ctx.set_source_rgb(*INK)
        ctx.stroke()
        return
    rx = w * 0.5 * (1 - 0.25 * rnd)
    ry = 1.4 + h * 5.0 * (1 + 0.35 * rnd)
    _ell(ctx, mx, my, rx, ry, (0.30, 0.08, 0.06), lw=1.2)
    if h > 0.25 and rnd < 0.7:
        _poly(ctx, [(mx - rx * 0.75, my - ry * 0.85), (mx + rx * 0.75, my - ry * 0.85),
                    (mx + rx * 0.75, my - ry * 0.30), (mx - rx * 0.75, my - ry * 0.30)], TEETH, outline=False)
    _seg(ctx, (mx - rx, my), (mx + rx, my), 0.9, LIP, outline=False)


def _head(ctx, hx, hy, k, kit, expr, mouth):
    """Đầu trong khung địa phương bán kính 30; k là tỉ lệ phóng."""
    e = EXPR.get(expr, EXPR["neutral"])
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    feat = 1.3 if k < 0.2 else 1.0   # cỡ nhỏ: phóng đặc điểm mặt quanh tâm mặt
    ctx.save()
    ctx.translate(hx, hy)
    ctx.scale(k, k)
    # búi tóc bạc sau gáy + trâm gỗ (vẽ trước, nằm sau đầu)
    _circle(ctx, -30, -14, 10, HAIR, lw=1.8)
    _seg(ctx, (-32, -8), (-27, -20), 1.2, HAIR_DK, outline=False)
    _seg(ctx, (-40, -18), (-22, -22), 2.8, WOOD, outline=False)
    _circle(ctx, -40, -18, 2.2, trim, outline=False)
    # tóc đầu: chỏm bạc, mép chân tóc rõ, không phủ kín mặt
    _circle(ctx, -2, -4, 30, HAIR, lw=2)
    _circle(ctx, -22, -24, 10, HAIR_DK, lw=1.8)
    for i in range(5):
        _seg(ctx, (-14 + i * 6, -26 + i * 1.4), (-10 + i * 6, -22 + i * 1.4), 0.8, HAIR_DK, outline=False)
    # tai
    _circle(ctx, -26, 6, 5.5, skin, lw=1.5)
    # mặt: vùng da nằm dưới đường chân tóc
    ctx.save()
    ctx.new_path()
    ctx.arc(2, 4, 25, 0, TAU)
    ctx.clip()
    _circle(ctx, 2, 4, 25, skin, outline=False)
    # bóng phía phải mặt (ánh sáng trên-trái)
    _poly(ctx, [(14, -20), (30, -20), (30, 30), (16, 30), (10, 8), (13, -6)], shade(skin, 0.82), outline=False)
    ctx.restore()
    ctx.new_path()
    ctx.arc(2, 4, 25, 0, TAU)
    ctx.set_line_width(1.6)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke()
    # nhóm đặc điểm: lông mày, mắt, mũi, nếp nhăn, miệng (có thể phóng)
    ctx.save()
    ctx.translate(2, 4)
    ctx.scale(feat, feat)
    ctx.translate(-2, -4)
    for x0 in (2.0, 14.0):
        _seg(ctx, (x0, -8 + e["bo"]), (x0 + 9.0, -8 + e["bi"]), 3.6, BROW, outline=False)
    _eye(ctx, 6, -2, e["eye"], skin)
    _eye(ctx, 19, -2, e["eye"], skin)
    _seg(ctx, (13, -1), (9, 8), 2.0, shade(skin, 0.78), outline=False)
    _seg(ctx, (5, 9), (10, 9.5), 1.6, shade(skin, 0.6), outline=False)
    _seg(ctx, (1, -14), (14, -14.5), 1.1, shade(skin, 0.7), outline=False)
    _seg(ctx, (23, -6), (27, -8), 1.0, shade(skin, 0.7), outline=False)
    _seg(ctx, (18, 0), (25, 8), 2.0, shade(skin, 0.8), outline=False)
    _seg(ctx, (22, 4), (22, 12), 1.3, shade(skin, 0.72), outline=False)
    _mouth(ctx, mouth, e)
    ctx.restore()
    ctx.restore()


def _bust(ctx, kit, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#795548"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    sash = hex2rgb(META["mau"])
    br = 1.2 * math.sin(TAU * ph)
    ctx.save()
    ctx.translate(0, br * 0.5)
    _poly(ctx, [(-12, -32), (12, -32), (34, -24), (52, -14), (60, 70), (-60, 70), (-52, -14), (-34, -24)], cloth)
    _poly(ctx, [(2, -32), (12, -32), (34, -24), (52, -14), (60, 70), (2, 70)],
          shade(cloth, 0.74), outline=False)
    _poly(ctx, [(-12, -32), (12, -32), (0, -10)], mix(cloth, (1, 1, 1), 0.25), lw=1.5)
    _poly(ctx, [(-58, 18), (58, 18), (58, 30), (-58, 30)], sash, lw=1.5)
    _seg(ctx, (-58, 18.5), (58, 18.5), 1.5, hex2rgb(kit.get("mau_vien", "#FFE082")), outline=False)
    _poly(ctx, [(-9, -40), (9, -40), (10, -24), (-10, -24)], shade(skin, 0.9), outline=False)
    _poly(ctx, [(-9, -34), (9, -34), (10, -24), (-10, -24)], shade(skin, 0.7), outline=False)
    _poly(ctx, [(-34, -22), (-20, -26), (-8, 22), (-22, 30), (-40, 8)], shade(cloth, 0.85), lw=1.5)
    _poly(ctx, [(34, -22), (20, -26), (8, 22), (22, 30), (40, 8)], cloth, lw=1.5)
    _circle(ctx, -4, 36, 6.5, skin, lw=1.5)
    _circle(ctx, 5, 36, 6.5, skin, lw=1.5)
    _seg(ctx, (-7, 33), (2, 39), 0.8, shade(skin, 0.6), outline=False)
    _head(ctx, 0, -60, 1.0, kit, expr, mouth)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
    anim: idle | walk | run | attack | die | dead ; expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F."""
    if expr not in EXPR:
        expr = "neutral"
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
        return

    cloth = hex2rgb(kit.get("mau_ao", "#795548"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    sash = hex2rgb(META["mau"])
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    dark_cloth = shade(cloth, 0.72)
    p = pose(anim, ph, "thrust")
    if anim == "attack":   # khuỷu gập, tay đưa lên trước
        p["armF"] = (38, 40)
        p["armB"] = (30, 55)
    elif anim in ("die", "dead"):   # tay co lại, không kéo dài khi thân ngả
        p["armF"] = (50, 30) if anim == "die" else (40, 40)
        p["armB"] = (30, 30)

    # bóng đổ dưới chân lệch về phải (ánh sáng trên-trái)
    ctx.save()
    ctx.translate(8, 6)
    ctx.scale(36, 6)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.28)
    ctx.fill()

    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    bob = p["bob"]
    hip = (0.0, -50 - bob)
    lean = p["lean"]
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    hemF = p["legF"][0] * 0.12
    hemB = p["legB"][0] * 0.12

    def arm(a, col):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 14)
        _seg(ctx, sh, e, 11, col)
        _seg(ctx, e, h, 9, col)
        cx = h[0] + (e[0] - h[0]) * 0.25
        cy = h[1] + (e[1] - h[1]) * 0.25
        _circle(ctx, cx, cy, 5.5, shade(col, 0.85), lw=1.0)   # măng-séc
        _circle(ctx, h[0], h[1], 3.8, skin, lw=1.2)

    arm(p["armB"], dark_cloth)
    for fx in (-7 + hemB, 9 + hemF):
        _poly(ctx, [(fx, 3), (fx + 9, 3), (fx + 9, 7), (fx, 7)], SHOE, lw=1)
    torso = [(sh[0] - 9 * n[0], sh[1] - 9 * n[1]), (sh[0] + 9 * n[0], sh[1] + 9 * n[1]),
             (hip[0] + 13, hip[1]), (19 + hemF, 4), (-19 + hemB, 4), (hip[0] - 13, hip[1])]
    _poly(ctx, torso, cloth)
    # mảng tối bên phải (đối diện nguồn sáng)
    _poly(ctx, [(sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (hip[0] + 13, hip[1]), (19 + hemF, 4),
                (2, 4), (2, sh[1])], dark_cloth, outline=False)
    # nếp gấp vạt áo the
    for xf in (-9, 0, 8):
        _seg(ctx, (xf * 0.6 + hip[0], hip[1] + 2), (xf + hemB * 0.5, 3.5), 0.9, shade(cloth, 0.6), outline=False)
    collar = mix(cloth, (1, 1, 1), 0.3)
    _poly(ctx, [(sh[0] - 7 * n[0], sh[1] - 7 * n[1]), (sh[0] + 7 * n[0], sh[1] + 7 * n[1]),
                (sh[0] + 1 * n[0], sh[1] + 12 * n[1] + 6)], collar, lw=1)
    _seg(ctx, (-19 + hemB, 3.5), (19 + hemF, 3.5), 1.8, trim, outline=False)
    _seg(ctx, (hip[0] - 13, hip[1] - 3), (hip[0] + 13, hip[1] - 3), 4, sash, outline=False)
    _poly(ctx, [(hip[0] + 12, hip[1] - 3), (hip[0] + 18, hip[1] + 6), (hip[0] + 13, hip[1] + 6)], sash, outline=False)
    arm(p["armF"], cloth)
    _seg(ctx, sh, head, 5, skin, outline=False)
    _seg(ctx, sh, _pt(head, 180 + lean, 3), 6, shade(skin, 0.7), outline=False)
    _head(ctx, head[0], head[1], 10.0 / 30.0, kit, expr, mouth)
    ctx.restore()
