# -*- coding: utf-8 -*-
"""NV038 - Phùng Hải (Việt, khởi nghĩa, thế kỷ 8). Em Phùng Hưng. Vạm vỡ, trẻ hơn.
Kit K08 (Nghĩa quân Mai, Phùng): áo vải thô, khăn đen, giáo.
Vẽ bằng cairo, kiểu cắt giấy: viền nâu sẫm, mảng màu phẳng, một nguồn sáng từ phía trước-phải
(mặt tối nằm phía sau/bên trái). Không random toàn cục, không đọc file, không mạng."""
import math
from engine.rig import (draw_human, pose, _pt, _seg, _poly, _circle,
                        hex2rgb, shade, mix, OUTLINE)

META = {"id": "NV038", "ten": "Phùng Hải", "height": 0.98}

TAU = math.tau
INK = (0.16, 0.08, 0.05)
SCLERA = (0.95, 0.93, 0.88)
BELT = hex2rgb("#873600")
BLACK_CLOTH = (0.09, 0.075, 0.065)
HEAD_R = 22.0
FULL_FACE_BOOST = 2.05              # phóng nét mặt ở toàn thân để đọc được
SHADOW_A = 0.50

# bi/bo: mày trong/ngoài (y âm = cao); lid: sụp mí; tilt: nghiêng mí; open: mở mắt;
# sm: độ cong miệng; crescent: mắt cười; bw: độ dày mày
EXPR = {
    "neutral":    dict(bi=-8,  bo=-8,  bw=2.4, lid=0.0,  tilt=0.0,  open=1.0,  sm=0.0),
    "angry":      dict(bi=-1,  bo=-15, bw=3.2, lid=0.55, tilt=0.9,  open=0.80, sm=-1.2),
    "determined": dict(bi=-4,  bo=-10, bw=2.9, lid=0.30, tilt=0.4,  open=0.92, sm=-0.4),
    "sad":        dict(bi=-15, bo=-6,  bw=2.6, lid=0.22, tilt=-1.0, open=0.85, sm=-3.0),
    "shout":      dict(bi=-14, bo=-16, bw=2.6, lid=0.0,  tilt=0.0,  open=1.45, sm=0.5),
    "smile":      dict(bi=-10, bo=-10, bw=2.4, lid=0.0,  tilt=0.0,  open=1.0,  sm=3.0, crescent=True),
    "fear":       dict(bi=-15, bo=-16, bw=2.4, lid=0.0,  tilt=0.0,  open=1.7,  sm=1.0),
}
EYES = ((3.0, -3.0), (12.0, -3.0))   # mắt xa (sau), mắt gần (trước)


def _line(ctx, pts, w, rgb=INK):
    ctx.set_line_width(w)
    ctx.set_line_cap(1)
    ctx.set_line_join(1)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], 1.0)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.stroke()


def _ellipse(ctx, x, y, rx, ry, rgb):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], 1.0)
    ctx.fill()


# ---------------------------------------------------------------- khuôn mặt (đơn vị đầu)
def _eye(ctx, x, y, e, skin):
    if e.get("crescent"):
        ctx.move_to(x - 3.6, y + 0.8)
        ctx.curve_to(x - 1.6, y - 3.8, x + 1.6, y - 3.8, x + 3.6, y + 0.8)
        ctx.set_line_width(2.2); ctx.set_line_cap(1)
        ctx.set_source_rgba(INK[0], INK[1], INK[2], 1.0); ctx.stroke()
        return
    ry = 2.3 * e["open"]
    _ellipse(ctx, x, y, 3.4, ry + 0.3, INK)             # viền mắt
    _ellipse(ctx, x, y, 3.0, ry, SCLERA)
    _ellipse(ctx, x + 0.4, y + 0.3, 1.8, 1.8, INK)      # đồng tử
    _ellipse(ctx, x + 1.0, y - 0.5, 0.6, 0.6, SCLERA)   # phản quang
    if e["lid"] > 0 or e["tilt"] != 0:
        top = y - ry + e["lid"] * ry * 1.6
        left = top - e["tilt"] * 0.9
        right = top + e["tilt"] * 0.9
        ctx.move_to(x - 3.8, y - ry - 0.8); ctx.line_to(x + 3.8, y - ry - 0.8)
        ctx.line_to(x + 3.8, right); ctx.line_to(x - 3.8, left); ctx.close_path()
        ctx.set_source_rgba(skin[0], skin[1], skin[2], 1.0); ctx.fill()
        _line(ctx, [(x - 3.8, left), (x + 3.8, right)], 1.4)


def _mouth(ctx, mouth, expr, e):
    mx, my = 11.0, 11.0
    sm = e["sm"]
    dark = (0.25, 0.08, 0.05)
    lipc = (0.56, 0.24, 0.18)
    if mouth == "X" and expr != "shout":        # ngậm môi: m, b, p
        ctx.move_to(mx - 4.4, my - sm * 0.9)
        ctx.curve_to(mx - 2, my + sm * 0.6, mx + 2, my + sm * 0.6, mx + 4.4, my - sm * 0.9)
        ctx.set_line_width(2.6); ctx.set_line_cap(1)
        ctx.set_source_rgba(lipc[0], lipc[1], lipc[2], 1.0); ctx.stroke()
        _line(ctx, [(mx - 3.6, my - sm * 0.6 + 0.2), (mx + 3.6, my - sm * 0.6 + 0.2)], 0.7, dark)
    elif mouth == "A" or (mouth == "X" and expr == "shout"):   # a, ă, â: há to, răng trên
        _ellipse(ctx, mx, my - 0.3, 4.4, 5.8, dark)
        _ellipse(ctx, mx, my - 3.8, 3.2, 1.3, SCLERA)
    elif mouth == "E":                          # e, ê: bẹt rộng vừa
        _ellipse(ctx, mx + 0.6, my - sm * 0.3, 4.6, 2.8, dark)
        _ellipse(ctx, mx + 0.6, my - 2.0, 3.4, 1.0, SCLERA)
    elif mouth == "I":                          # i, y: môi kéo ngang, hẹp
        _ellipse(ctx, mx + 0.8, my - sm * 0.4, 5.4, 1.4, dark)
        _line(ctx, [(mx - 5.8, my - 0.9), (mx - 4.0, my + 0.3)], 1.3, lipc)
        _line(ctx, [(mx + 5.2, my - 0.9), (mx + 3.6, my + 0.3)], 1.3, lipc)
    elif mouth == "O":                          # o, ô, ơ: tròn, môi chu
        _ellipse(ctx, mx - 0.6, my, 3.8, 4.0, lipc)
        _ellipse(ctx, mx - 0.6, my, 2.4, 2.7, dark)
    elif mouth == "U":                          # u, ư: chu môi nhỏ, dài ra
        _ellipse(ctx, mx - 1.6, my, 4.2, 2.3, lipc)
        _ellipse(ctx, mx - 1.6, my, 2.9, 1.2, dark)
    elif mouth == "F":                          # ph, v: răng trên chạm môi dưới
        ctx.rectangle(mx - 3.8, my - 2.3, 7.6, 2.1)
        ctx.set_source_rgba(SCLERA[0], SCLERA[1], SCLERA[2], 1.0); ctx.fill()
        _ellipse(ctx, mx, my + 1.0, 4.0, 1.6, lipc)
        _line(ctx, [(mx - 3.8, my + 1.0), (mx + 3.8, my + 1.0)], 0.9, dark)


def _face(ctx, expr, mouth, skin):
    e = EXPR.get(expr, EXPR["neutral"])
    bw = e["bw"]
    for ex, ey in EYES:                         # mày: dốc theo cảm xúc
        _line(ctx, [(ex - 4.2, e["bo"]), (ex + 4.2, e["bi"])], bw)
    for ex, ey in EYES:
        _eye(ctx, ex, ey, e, skin)
    # hốc mắt (bóng đổ nhẹ phía trên mắt gần)
    _line(ctx, [(7.5, -6.6), (14.5, -6.6)], 0.8, shade(skin, 0.6))
    _line(ctx, [(13.5, -1.5), (17.2, 4.2), (13.0, 5.2)], 1.5)   # mũi
    _mouth(ctx, mouth, expr, e)
    if expr in ("sad", "angry", "determined", "smile"):  # nếp mũi-miệng
        _line(ctx, [(15.5, 6.0), (16.5, 9.5)], 1.3, shade(skin, 0.55))


# ---------------------------------------------------------------- đầu: nền, bóng, khăn
def _head_base(ctx, skin, hair):
    _circle(ctx, 0, 0, HEAD_R, skin)
    _circle(ctx, -3.5, 2.0, 4.6, shade(skin, 0.88), lw=1.2)
    _seg(ctx, (-17.5, -13.0), (-16.5, 3.0), 3.4, hair, outline=False)


def _crescent(ctx, skin):
    """Bóng đổ phía sau-trái đầu (ánh sáng từ trước-phải) và viền sáng phía trước."""
    ctx.new_path()
    ctx.arc(0, 0, HEAD_R, 0, TAU)
    ctx.arc_negative(6.0, 0, HEAD_R, 0, TAU)
    ctx.set_source_rgba(0.12, 0.05, 0.02, SHADOW_A)
    ctx.fill()
    ctx.new_path()
    ctx.arc(0, 0, HEAD_R - 1.2, -1.2, -0.2)
    ctx.set_source_rgba(1.0, 0.95, 0.85, 0.45)
    ctx.set_line_width(1.8); ctx.stroke()


def _wrap(ctx, trim):
    """Khăn đen K08: vòng trên đầu, dải buộc phía sau, viền màu nhân vật mảnh."""
    ctx.new_path()
    ctx.arc(0, 0, HEAD_R + 1.0, math.pi, TAU)
    ctx.line_to(21.0, -15.0); ctx.line_to(-21.0, -15.0); ctx.close_path()
    ctx.set_source_rgba(BLACK_CLOTH[0], BLACK_CLOTH[1], BLACK_CLOTH[2], 1.0)
    ctx.fill_preserve()
    ctx.set_line_width(2.0); ctx.set_source_rgba(INK[0], INK[1], INK[2], 1.0); ctx.stroke()
    _poly(ctx, [(-20, -13), (-31, -7), (-37, 4), (-28, 4), (-19, -6)], BLACK_CLOTH, lw=1.8)
    _seg(ctx, (-20, -15), (21, -15), 1.6, trim, outline=False)


# ---------------------------------------------------------------- cận cảnh nửa người
def _draw_bust(ctx, kit, expr, mouth, skin, cloth, trim, armor):
    # vai rộng, dốc; thân trên có khối
    torso = [(-62, 72), (-60, 22), (-48, 2), (-28, -8), (-9, -12), (9, -12), (28, -8), (48, 2), (60, 22), (62, 72)]
    _poly(ctx, torso, cloth)
    _poly(ctx, [(-62, 72), (-60, 22), (-48, 2), (-28, -8), (-9, -12), (0, -12), (0, 72)],
          shade(cloth, 0.70), outline=False)                    # mặt tối phía sau/trái
    _poly(ctx, [(28, -8), (48, 2), (60, 22), (62, 72), (34, 72), (22, 14)],
          shade(cloth, 1.20), outline=False)                    # mảng sáng phía trước-phải
    _poly(ctx, [(-9, -12), (9, -12), (0, -2)], shade(skin, 0.5), outline=False)  # bóng cổ đổ xuống áo
    _poly(ctx, [(-9, -20), (9, -20), (9, -8), (-9, -8)], shade(skin, 0.92), lw=1.5)   # cổ
    _poly(ctx, [(-9, -12), (9, -12), (0, 12)], skin, outline=False)   # hõm cổ
    _line(ctx, [(-28, -8), (-9, -12)], 2.2)
    _line(ctx, [(28, -8), (9, -12)], 2.2)
    _seg(ctx, (-60, 50), (60, 50), 10, BELT)
    _seg(ctx, (-60, 47), (60, 47), 1.2, shade(BELT, 0.6), outline=False)
    _poly(ctx, [(-26, 14), (26, 14), (24, 30), (-24, 30)], armor, lw=1.4)

    ctx.save()
    ctx.translate(0, -40)
    _head_base(ctx, skin, (0.08, 0.06, 0.05))
    _crescent(ctx, skin)
    _face(ctx, expr, mouth, skin)
    _wrap(ctx, trim)
    ctx.restore()


# ---------------------------------------------------------------- toàn thân
def _draw_full(ctx, kit, anim, ph, expr, mouth, skin, trim):
    ctx.save(); ctx.translate(0, 1); ctx.scale(58, 6); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0.05, 0.03, 0.02, 0.30); ctx.fill()

    ctx.save()
    ctx.scale(1.06, 1.0)
    draw_human(ctx, kit, "spear", anim, ph, 1.0)
    p = pose(anim, ph, "thrust")
    hip = (0, -50 - p["bob"]) if not p["sit"] else (0, -28)
    sh = _pt(hip, 180 + p["lean"], 30)
    head = _pt(sh, 180 + p["lean"], 12)
    ctx.restore()

    ctx.save()
    ctx.scale(1.06, 1.0)
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    ctx.translate(*head)
    k = 9.5 / HEAD_R
    ctx.scale(k, k)
    ctx.arc(0, 0, HEAD_R, 0, TAU); ctx.clip()
    _wrap(ctx, trim)
    ctx.save()
    ctx.scale(FULL_FACE_BOOST, FULL_FACE_BOOST)
    ctx.translate(-1.0, 0.5)
    _crescent(ctx, skin)
    _face(ctx, expr, mouth, skin)
    ctx.restore()
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao ~60 đơn vị.
    anim: idle | walk | run | attack | die | dead. expr: neutral | angry | determined |
    sad | shout | smile | fear. mouth: X | A | E | I | O | U | F."""
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in ("X", "A", "E", "I", "O", "U", "F"):
        mouth = "X"
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    cloth = hex2rgb(kit.get("mau_ao", "#4E342E"))
    trim = hex2rgb(kit.get("mau_vien", "#FF7043"))
    armor = hex2rgb(kit.get("mau_giap", "#3E2723"))
    ctx.save()
    if view == "bust":
        _draw_bust(ctx, kit, expr, mouth, skin, cloth, trim, armor)
    else:
        _draw_full(ctx, kit, anim, ph, expr, mouth, skin, trim)
    ctx.restore()
