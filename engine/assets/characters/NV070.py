# -*- coding: utf-8 -*-
"""NV070 - Tống Thái Tông (Triệu Quang Nghĩa), hoàng đế Tống, năm 979–980.
Long bào vàng, mũ cánh chuồn, râu mép và râu cằm ngắn. Vẽ bằng cairo, cắt giấy 2D.
view="full": gốc là điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
Ánh sáng: nguồn chính từ phía trên bên trái, mặt phải tối hơn, bóng hắt từ vành mũ."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose as _rig_pose

META = {"id": "NV070", "ten": "Tống Thái Tông", "height": 1.0}
TAU = math.tau
ROBE_HEX = "#F4D03F"
DARK_SHADE = (0.16, 0.08, 0.02)
BEARD = (0.16, 0.12, 0.09)

# (độ mở mắt, (nâng, nghiêng) lông mày, độ cong khóe miệng, nghiêng mí trên)
EXPR = {
    "neutral":    dict(eye=1.00, brow=(0.00, 0.00), curve=0.00, lid=0.00),
    "angry":      dict(eye=0.60, brow=(0.02, 0.22), curve=-0.70, lid=0.30),
    "determined": dict(eye=0.80, brow=(0.00, 0.12), curve=-0.20, lid=0.14),
    "sad":        dict(eye=0.85, brow=(-0.02, -0.16), curve=-0.75, lid=-0.22),
    "shout":      dict(eye=1.30, brow=(-0.08, 0.06), curve=0.00, lid=0.00),
    "smile":      dict(eye=0.40, brow=(-0.02, -0.04), curve=0.80, lid=0.05),
    "fear":       dict(eye=1.45, brow=(-0.14, -0.18), curve=-0.30, lid=-0.10),
}

# Khẩu hình tiếng Việt: (bán kính ngang, bán kính dọc) theo đơn vị đầu
VISEME = {
    "A": (0.22, 0.30),   # a, ă, â: mở rộng
    "E": (0.30, 0.15),   # e, ê: mở ngang
    "I": (0.28, 0.06),   # i, y: khe hẹp nhếch
    "O": (0.14, 0.17),   # o, ô, ơ: tròn
    "U": (0.10, 0.11),   # u, ư: môi chu nhỏ
    "F": (0.22, 0.06),   # ph, v: răng trên chạm môi dưới
}
MOUTH_C = (0.44, 0.50)


def _colors(kit):
    return {
        "ao": hex2rgb(kit.get("mau_ao", "#4E342E")),
        "giap": hex2rgb(kit.get("mau_giap", "#4E342E")),
        "trim": hex2rgb(kit.get("mau_vien", "#FFC107")),
        "skin": hex2rgb(kit.get("mau_da", "#D9B38C")),
        "robe": hex2rgb(ROBE_HEX),
    }


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _ln(ctx, pts, w, rgb):
    ctx.set_line_cap(1); ctx.set_line_join(1)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.set_line_width(w)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], 1.0)
    ctx.stroke()


def _shade_side(ctx, pts, alpha=0.26, split=0.0):
    """Bóng tối ở nửa phải (ánh sáng từ trên trái), giới hạn trong đa giác."""
    ctx.save()
    _path(ctx, pts)
    ctx.clip()
    ctx.rectangle(split, -400, 400, 500)
    ctx.set_source_rgba(DARK_SHADE[0], DARK_SHADE[1], DARK_SHADE[2], alpha)
    ctx.fill()
    ctx.restore()


def _ground_shadow(ctx, rx, alpha=0.36):
    ctx.save()
    ctx.translate(0, 0); ctx.scale(1.0, 0.16)
    ctx.arc(0, 0, rx, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.05, 0.03, 0.02, alpha)
    ctx.fill()


def _eye(ctx, x, y, rx, e):
    op = e["eye"]
    ry = 0.11 * op + 0.02
    ctx.save()
    ctx.translate(x, y); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgb(0.97, 0.95, 0.90); ctx.fill_preserve()
    ctx.set_line_width(0.06); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    _circle(ctx, x + 0.03, y + 0.01, 0.08, (0.06, 0.04, 0.03), outline=False)
    # mí trên: dày, nghiêng theo biểu cảm (giận: khóe trong xuống)
    tl = e["lid"]
    _ln(ctx, [(x - rx * 0.95, y - ry * 0.75 + tl * 0.10), (x + rx * 0.95, y - ry * 0.85 - tl * 0.10)],
        0.11, OUTLINE)


def _mouth(ctx, viseme, curve, expr):
    mx, my = MOUTH_C
    if viseme == "X" and expr != "shout":
        # ngậm môi (m, b, p): môi kín, khóe theo biểu cảm
        ctx.move_to(mx - 0.18, my - curve * 0.06)
        ctx.curve_to(mx - 0.06, my + 0.03 - curve * 0.16, mx + 0.06, my + 0.03 - curve * 0.16,
                     mx + 0.18, my - curve * 0.06)
        ctx.set_line_width(0.065); ctx.set_line_cap(1)
        ctx.set_source_rgb(0.40, 0.14, 0.10); ctx.stroke()
        return
    key = "A" if (viseme == "X" and expr == "shout") else viseme
    rx, ry = VISEME.get(key, VISEME["A"])
    if expr == "shout":
        rx *= 1.1; ry *= 1.35
    ctx.save()
    ctx.translate(mx, my); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgb(0.30, 0.09, 0.07); ctx.fill_preserve()
    ctx.set_line_width(0.06); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    if key == "F":
        ctx.rectangle(mx - rx * 0.8, my - ry * 1.3, rx * 1.6, ry * 0.9)
        ctx.set_source_rgb(0.96, 0.94, 0.88); ctx.fill()
    if curve > 0.2 and key not in ("U", "O"):
        for sgn in (-1, 1):
            _ln(ctx, [(mx + sgn * rx * 1.05, my - ry * 0.2), (mx + sgn * rx * 1.3, my - ry * 1.0)], 0.05, OUTLINE)


def _face(ctx, cx, cy, R, K, expr, mouth, hat=True, beard=True):
    """Đầu hướng phải. Đơn vị theo bán kính đầu R = 1; cao nhất là mũ."""
    e = EXPR.get(expr, EXPR["neutral"])
    skin, trim, ao = K["skin"], K["trim"], K["ao"]
    ctx.save()
    ctx.translate(cx, cy); ctx.scale(R, R)
    # khuôn mặt
    ctx.save(); ctx.scale(0.88, 1.0); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgb(*skin); ctx.fill_preserve()
    ctx.set_line_width(0.09); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    # nửa phải tối (ánh sáng từ trên trái)
    ctx.save(); ctx.scale(0.88, 1.0); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.save()
    ctx.clip()
    ctx.restore()
    _shade_side(ctx, [(-0.9, -1.0), (0.9, -1.0), (0.9, 1.0), (-0.9, 1.0)], 0.0)
    _shade_side(ctx, [(-0.9, -1.0), (0.9, -1.0), (0.9, 1.0), (-0.9, 1.0)], 0.20, split=0.30)
    # bóng vành mũ hắt lên trán
    _poly(ctx, [(-0.85, -0.42), (0.80, -0.42), (0.80, -0.24), (-0.85, -0.30)],
          (0.30, 0.16, 0.06), outline=False)
    # tai
    _circle(ctx, -0.22, 0.08, 0.22, shade(skin, 0.92), lw=0.06)
    # mắt
    _eye(ctx, 0.14, -0.10, 0.10, e)
    _eye(ctx, 0.42, -0.12, 0.13, e)
    # lông mày dày
    lift, tilt = e["brow"]
    _ln(ctx, [(0.16, -0.30 + lift + tilt * 0.6), (0.42, -0.36 + lift),
              (0.66, -0.30 + lift - tilt * 0.8)], 0.11, (0.10, 0.07, 0.05))
    # mũi
    _ln(ctx, [(0.52, -0.08), (0.64, 0.16), (0.46, 0.22)], 0.06, shade(skin, 0.65))
    # râu mép và râu cằm (vẽ trước miệng để miệng nằm trên râu)
    if beard:
        _poly(ctx, [(0.20, 0.66), (0.62, 0.62), (0.56, 0.92), (0.48, 1.12), (0.28, 1.16), (0.10, 0.88)],
              BEARD, outline=False)
        _ln(ctx, [(0.22, 0.58), (0.50, 0.56), (0.66, 0.50)], 0.14, BEARD)
    _mouth(ctx, mouth, e["curve"], expr)
    # mũ cánh chuồn
    if hat:
        _poly(ctx, [(-1.02, 0.02), (-1.00, -0.50), (-0.55, -1.16), (0.50, -1.16),
                    (0.92, -0.55), (0.98, -0.18), (-0.20, -0.24)], ao, lw=0.07)
        _ln(ctx, [(-1.00, -0.02), (0.95, -0.20)], 0.12, trim)
        _poly(ctx, [(-0.85, -0.78), (-2.55, -1.02), (-2.38, -0.72), (-1.10, -0.42)], ao, lw=0.07)
        _poly(ctx, [(-0.60, -0.98), (-1.95, -1.50), (-1.80, -1.12), (-0.48, -0.78)],
              shade(ao, 0.80), lw=0.07)
        _poly(ctx, [(0.30, -0.98), (1.40, -1.30), (1.12, -0.84)], shade(ao, 0.85), lw=0.06)
        _ln(ctx, [(-2.50, -1.00), (-0.90, -0.74)], 0.06, trim)
    ctx.restore()


def _sleeve(ctx, sh, a, robe_rgb, skin, trim):
    """Tay áo rộng có viền cổ tay vàng và bàn tay."""
    e = _pt(sh, a[0], 18)
    h = _pt(e, a[0] + a[1], 17)
    _seg(ctx, sh, e, 17, robe_rgb)
    _seg(ctx, e, h, 15, robe_rgb)
    _seg(ctx, e, h, 3, trim, outline=False)
    _circle(ctx, h[0], h[1], 4.5, skin, lw=1.2)
    return h


def _medallion(ctx, x, y, r, K):
    _circle(ctx, x, y, r, mix(K["trim"], (0.7, 0.45, 0.1), 0.25), lw=1.5)
    _circle(ctx, x, y, r * 0.62, shade(K["robe"], 0.92), outline=False)
    for i in range(4):
        a = i * TAU / 4
        ctx.set_line_width(1.6); ctx.set_source_rgb(0.6, 0.38, 0.08)
        ctx.arc(x + math.cos(a) * r * 0.36, y + math.sin(a) * r * 0.36, r * 0.18, a, a + 2.2)
        ctx.stroke()


def _full(ctx, K, anim, ph, expr, mouth):
    p = _rig_pose(anim, ph, "wave")
    s = math.sin(TAU * ph)
    if anim == "attack":
        p["armF"] = (78 + 6 * s, 12)
        p["armB"] = (20, 35)
        p["lean"] = 4
    dead = anim in ("die", "dead")
    _ground_shadow(ctx, 62 if dead else 44)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    robe_b = shade(K["robe"], 0.84)
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 14)

    # tay xa
    _sleeve(ctx, sh, p["armB"], robe_b, K["skin"], K["trim"])
    # chân xa: giày đen dưới gấu
    k = _pt(hip, p["legB"][0], 25); f = _pt(k, p["legB"][0] - p["legB"][1], 24)
    _poly(ctx, [(f[0] - 4, f[1] - 2), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 4, f[1] + 3)],
          (0.10, 0.07, 0.05), lw=1)

    # thân long bào, vạt rộng, hai nếp gấp
    torso = [(sh[0] - 14 * n[0], sh[1] - 14 * n[1]), (sh[0] + 14 * n[0], sh[1] + 14 * n[1]),
             (30, -6), (-30, -6)]
    _poly(ctx, torso, K["robe"], lw=2.0)
    _shade_side(ctx, torso, 0.24, split=0.0)
    _ln(ctx, [(-12, -24), (-16, -8)], 1.4, shade(K["robe"], 0.7))
    _ln(ctx, [(10, -24), (16, -8)], 1.4, shade(K["robe"], 0.7))
    # cổ áo lót tối chữ V
    _poly(ctx, [(sh[0] - 8, sh[1] - 1), (sh[0] + 8, sh[1] - 1), (sh[0] + 1, sh[1] + 24), (sh[0] - 1, sh[1] + 24)],
          K["ao"], lw=1.2)
    _medallion(ctx, hip[0] + 2, hip[1] - 26, 7.5, K)
    # viền vạt vàng
    _poly(ctx, [(-30, -8), (30, -8), (30, -3), (-30, -3)], K["trim"], lw=1)
    # đai lưng
    _poly(ctx, [(-17, -42), (17, -42), (18, -34), (-18, -34)], K["giap"], lw=1.5)
    _seg(ctx, (-17, -38), (17, -38), 1.6, K["trim"], outline=False)
    _circle(ctx, 0, -38, 2.6, K["trim"], lw=1)

    # chân gần: giày đen
    k = _pt(hip, p["legF"][0], 25); f = _pt(k, p["legF"][0] - p["legF"][1], 24)
    _poly(ctx, [(f[0] - 4, f[1] - 2), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 4, f[1] + 3)],
          (0.10, 0.07, 0.05), lw=1)

    hF = _sleeve(ctx, sh, p["armF"], K["robe"], K["skin"], K["trim"])
    # đầu lớn hơn ở toàn thân để biểu cảm đọc được
    _face(ctx, head[0], head[1], 13, K, expr, mouth, hat=True, beard=True)
    ctx.restore()


def _bust(ctx, K, expr, mouth, ph):
    bob = 1.2 * math.sin(TAU * ph)
    _poly(ctx, [(-12, -54 + bob), (12, -54 + bob), (14, -36 + bob), (-14, -36 + bob)],
          shade(K["skin"], 0.92), lw=2)
    body = [(-58, 40), (-60, -18 + bob), (-44, -34 + bob), (-16, -41 + bob),
            (16, -41 + bob), (44, -34 + bob), (60, -18 + bob), (62, 40)]
    _poly(ctx, body, K["robe"], lw=2.5)
    _shade_side(ctx, body, 0.24, split=0.0)
    _poly(ctx, [(-16, -41 + bob), (16, -41 + bob), (3, -6 + bob), (-3, -6 + bob)], K["ao"], lw=1.5)
    _poly(ctx, [(-60, -20 + bob), (-74, 10), (-66, 40), (-50, 40), (-48, -10 + bob)],
          shade(K["robe"], 0.86), lw=2)
    _poly(ctx, [(60, -20 + bob), (74, 10), (66, 40), (50, 40), (48, -10 + bob)],
          shade(K["robe"], 0.86), lw=2)
    _medallion(ctx, 0, 2 + bob, 14, K)
    _poly(ctx, [(-44, 18 + bob), (44, 18 + bob), (46, 28 + bob), (-46, 28 + bob)], K["giap"], lw=2)
    _seg(ctx, (-44, 22 + bob), (44, 22 + bob), 2.5, K["trim"], outline=False)
    _face(ctx, 0, -74 + bob, 26, K, expr, mouth, hat=True, beard=True)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc tại điểm chạm đất, 100 đơn vị = 1,8 m.
       anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
       view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
       expr: neutral | angry | determined | sad | shout | smile | fear
       mouth: X (m, b, p) | A (a, ă, â) | E (e, ê) | I (i, y) | O (o, ô, ơ) | U (u, ư) | F (ph, v)."""
    K = _colors(kit or {})
    ph = ph % 1.0
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in ("X", "A", "E", "I", "O", "U", "F"):
        mouth = "X"
    ctx.save()
    if view == "bust":
        _bust(ctx, K, expr, mouth, ph)
    else:
        _full(ctx, K, anim, ph, expr, mouth)
    ctx.restore()
