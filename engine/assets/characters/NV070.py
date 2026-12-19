# -*- coding: utf-8 -*-
"""NV070 - Tống Thái Tông (Triệu Quang Nghĩa), hoàng đế Tống, năm 979–980.
Long bào vàng, mũ cánh chuồn, ria mép và râu cằm nối với hàm. Vẽ bằng cairo, cắt giấy 2D.
view="full": gốc là điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
Ánh sáng: nguồn chính từ phía trên bên trái; gradient sáng->tối đổ khối; bóng hắt xuống phải."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose as _rig_pose

META = {"id": "NV070", "ten": "Tống Thái Tông", "height": 1.0}
TAU = math.tau
ROBE_HEX = "#F4D03F"
BEARD = (0.20, 0.15, 0.11)
GOLD_DARK = (0.62, 0.42, 0.08)
BOOT = (0.10, 0.07, 0.05)

# (độ mở mắt, (nâng, nghiêng) lông mày, độ cong khóe miệng, nghiêng mí trên, nếp mũi/má)
EXPR = {
    "neutral":    dict(eye=1.00, brow=(0.00, 0.00), curve=0.00, lid=0.00, cheek=0.0),
    "angry":      dict(eye=0.70, brow=(0.04, 0.42), curve=-0.90, lid=0.55, cheek=0.5),
    "determined": dict(eye=0.85, brow=(0.00, 0.24), curve=-0.30, lid=0.30, cheek=0.2),
    "sad":        dict(eye=0.95, brow=(-0.04, -0.34), curve=-0.95, lid=-0.45, cheek=-0.2),
    "shout":      dict(eye=1.35, brow=(-0.10, 0.10), curve=0.00, lid=0.00, cheek=0.6),
    "smile":      dict(eye=0.45, brow=(-0.03, -0.06), curve=1.00, lid=0.10, cheek=0.4),
    "fear":       dict(eye=1.55, brow=(-0.22, -0.30), curve=-0.40, lid=-0.20, cheek=-0.3),
}

# Khẩu hình tiếng Việt: (bán kính ngang, bán kính dọc) theo đơn vị đầu
VISEME = {
    "A": (0.24, 0.30), "E": (0.32, 0.15), "I": (0.30, 0.07),
    "O": (0.13, 0.19), "U": (0.09, 0.12), "F": (0.24, 0.07),
}
MOUTH_C = (0.44, 0.52)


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


def _grad_poly(ctx, pts, base, lw=2.0, light=0.16, dark=0.30):
    """Đa giác đổ khối: sáng ở góc trên-trái, tối ở góc dưới-phải."""
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    g = cairo.LinearGradient(min(xs), min(ys), max(xs), max(ys))
    g.add_color_stop_rgb(0.0, *mix(base, (1, 1, 1), light))
    g.add_color_stop_rgb(0.55, *base)
    g.add_color_stop_rgb(1.0, *shade(base, 1 - dark))
    _path(ctx, pts)
    ctx.set_source(g); ctx.fill_preserve()
    ctx.set_line_width(lw); ctx.set_source_rgb(*OUTLINE); ctx.stroke()


def _cast_shadow(ctx, cx, rx, alpha=0.34):
    """Bóng đổ dưới đất lệch về phải (nguồn sáng trên-trái), có lõi đậm và vành mờ."""
    for k, a in ((1.0, alpha * 0.45), (0.78, alpha * 0.55)):
        ctx.save()
        ctx.translate(cx + 8, 0); ctx.scale(rx * k, 0.15 * k)
        ctx.arc(0, 0, 1, 0, TAU)
        ctx.restore()
        ctx.set_source_rgba(0.05, 0.03, 0.02, a); ctx.fill()


def _eye(ctx, x, y, rx, e):
    ry = 0.13 * e["eye"] + 0.04
    ctx.save()
    ctx.translate(x, y); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgb(0.98, 0.96, 0.92); ctx.fill_preserve()
    ctx.set_line_width(0.07); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    _circle(ctx, x + 0.03, y + 0.02, 0.10, (0.05, 0.03, 0.02), outline=False)
    _circle(ctx, x + 0.06, y - 0.01, 0.03, (1, 1, 1), outline=False)
    tl = e["lid"]
    _ln(ctx, [(x - rx * 1.0, y - ry * 0.55 + tl * 0.14), (x + rx * 1.0, y - ry * 0.70 - tl * 0.14)],
        0.13, OUTLINE)


def _mouth(ctx, viseme, curve, expr):
    mx, my = MOUTH_C
    if viseme == "X" and expr != "shout":
        # ngậm môi (m, b, p): môi trên và dưới khép, khóe theo biểu cảm
        ctx.move_to(mx - 0.22, my - curve * 0.10)
        ctx.curve_to(mx - 0.08, my + 0.00 - curve * 0.20, mx + 0.08, my + 0.00 - curve * 0.20,
                     mx + 0.22, my - curve * 0.10)
        ctx.set_line_width(0.10); ctx.set_line_cap(1)
        ctx.set_source_rgb(0.45, 0.16, 0.10); ctx.stroke()
        ctx.move_to(mx - 0.16, my + 0.02 - curve * 0.1)
        ctx.curve_to(mx - 0.05, my + 0.10 - curve * 0.12, mx + 0.05, my + 0.10 - curve * 0.12,
                     mx + 0.16, my + 0.02 - curve * 0.1)
        ctx.set_line_width(0.04); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
        return
    key = "A" if (viseme == "X" and expr == "shout") else viseme
    rx, ry = VISEME.get(key, VISEME["A"])
    if expr == "shout":
        rx *= 1.1; ry *= 1.35
    ctx.save()
    ctx.translate(mx, my); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgb(0.30, 0.08, 0.06); ctx.fill_preserve()
    ctx.set_line_width(0.06); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    if key == "F":
        ctx.rectangle(mx - rx * 0.8, my - ry * 1.5, rx * 1.6, ry * 0.9)
        ctx.set_source_rgb(0.96, 0.94, 0.88); ctx.fill()
    if curve > 0.2 and key not in ("U", "O"):
        for sgn in (-1, 1):
            _ln(ctx, [(mx + sgn * rx * 1.05, my - ry * 0.2), (mx + sgn * rx * 1.35, my - ry * 1.0)], 0.06, OUTLINE)


def _face(ctx, cx, cy, R, K, expr, mouth, hat=True, beard=True):
    """Đầu hướng phải. Đơn vị theo bán kính đầu R = 1; cao nhất là mũ."""
    e = EXPR.get(expr, EXPR["neutral"])
    skin, trim, ao = K["skin"], K["trim"], K["ao"]
    ctx.save()
    ctx.translate(cx, cy); ctx.scale(R, R)
    # khuôn mặt đổ khối: sáng trên-trái, tối dưới-phải
    g = cairo.LinearGradient(-0.9, -1.0, 0.9, 1.0)
    g.add_color_stop_rgb(0.0, *mix(skin, (1, 1, 1), 0.18))
    g.add_color_stop_rgb(0.55, *skin)
    g.add_color_stop_rgb(1.0, *shade(skin, 0.72))
    ctx.save(); ctx.scale(0.88, 1.0); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source(g); ctx.fill_preserve()
    ctx.set_line_width(0.09); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    # bóng vành mũ hắt lên trán và bóng vùng mắt
    _poly(ctx, [(-0.85, -0.44), (0.80, -0.44), (0.80, -0.26), (-0.85, -0.32)], (0.30, 0.16, 0.06), outline=False)
    _poly(ctx, [(-0.10, -0.30), (0.78, -0.30), (0.70, -0.20), (-0.10, -0.22)], shade(skin, 0.82), outline=False)
    # tai (bên trái, phía sau)
    _circle(ctx, -0.22, 0.08, 0.22, shade(skin, 0.92), lw=0.06)
    # mắt
    _eye(ctx, 0.14, -0.10, 0.11, e)
    _eye(ctx, 0.44, -0.12, 0.13, e)
    # lông mày dày
    lift, tilt = e["brow"]
    _ln(ctx, [(0.12, -0.30 + lift + tilt * 0.6), (0.42, -0.38 + lift),
              (0.70, -0.30 + lift - tilt * 0.8)], 0.15, (0.10, 0.07, 0.05))
    # sống mũi và đầu mũi tối bên phải, bóng dưới mũi
    _ln(ctx, [(0.48, -0.10), (0.62, 0.12), (0.52, 0.22), (0.36, 0.22)], 0.07, shade(skin, 0.62))
    _poly(ctx, [(0.30, 0.25), (0.52, 0.24), (0.46, 0.30), (0.28, 0.31)], shade(skin, 0.6), outline=False)
    # nếp má: biểu cảm giận/cười kéo nếp
    if e["cheek"] != 0:
        _ln(ctx, [(0.30, 0.10), (0.36, 0.34 + 0.05 * e["cheek"])], 0.05 + 0.03 * abs(e["cheek"]), shade(skin, 0.6))
    # ria mép và râu cằm nối với hàm
    if beard:
        _ln(ctx, [(0.24, 0.62), (0.50, 0.60), (0.70, 0.54)], 0.10, BEARD)
        _poly(ctx, [(0.22, 0.46), (0.60, 0.56), (0.58, 0.84), (0.50, 1.06), (0.36, 1.10), (0.28, 0.82)],
              mix(BEARD, (0.4, 0.3, 0.25), 0.15), lw=0.04)
    _mouth(ctx, mouth, e["curve"], expr)
    # mũ cánh chuồn: thân mũ + hai cánh ngắn
    if hat:
        _poly(ctx, [(-1.02, 0.02), (-1.00, -0.50), (-0.55, -1.16), (0.50, -1.16),
                    (0.92, -0.55), (0.98, -0.18), (-0.20, -0.24)], ao, lw=0.05)
        _ln(ctx, [(-1.00, -0.02), (0.95, -0.20)], 0.12, trim)
        _poly(ctx, [(-0.85, -0.78), (-1.85, -1.00), (-1.72, -0.72), (-1.00, -0.44)], ao, lw=0.05)
        _poly(ctx, [(-0.60, -0.98), (-1.45, -1.36), (-1.36, -1.08), (-0.48, -0.80)], shade(ao, 0.80), lw=0.05)
        _poly(ctx, [(0.30, -0.98), (1.10, -1.22), (0.98, -0.84)], shade(ao, 0.85), lw=0.05)
        _ln(ctx, [(-1.80, -0.98), (-0.90, -0.74)], 0.06, trim)
    ctx.restore()


def _arm(ctx, sh, a, robe_rgb, skin, trim, length=16):
    """Tay áo rộng: cánh tay ngắn, cửa tay loe, cổ tay viền vàng và bàn tay."""
    e = _pt(sh, a[0], length)
    h = _pt(e, a[0] + a[1], length - 1)
    _seg(ctx, sh, e, 13, robe_rgb)
    _seg(ctx, e, h, 11, robe_rgb)
    _seg(ctx, e, h, 13, shade(robe_rgb, 0.92), outline=False)
    _seg(ctx, e, h, 11, robe_rgb, outline=False)
    _seg(ctx, (h[0] - 1, h[1] - 3), (h[0] + 1, h[1] + 3), 2.6, trim, outline=False)
    _circle(ctx, h[0], h[1], 3.6, skin, lw=1.1)
    return h


def _medallion(ctx, x, y, r, K):
    """Huy hiệu rồng: vòng vàng, nền đỏ-vàng, con rồng cuộn một vòng với hạt ngọc."""
    _circle(ctx, x, y, r, mix(K["trim"], (0.7, 0.45, 0.1), 0.25), lw=1.5)
    _circle(ctx, x, y, r * 0.70, shade(K["robe"], 0.92), outline=False)
    ctx.set_line_width(1.5); ctx.set_source_rgb(*GOLD_DARK)
    ctx.arc(x, y, r * 0.42, -0.2, 4.6); ctx.stroke()
    ctx.arc(x + r * 0.22, y - r * 0.12, r * 0.14, 3.6, 6.4); ctx.stroke()
    _circle(ctx, x - r * 0.10, y - r * 0.02, r * 0.08, K["trim"], lw=0.6)


def _dragon_band(ctx, pts, K):
    """Mây rồng nhỏ dọc gấu áo: vạch uốn vàng đậm, không dùng hình tròn kiểu cúc."""
    for (x, y) in pts:
        ctx.set_line_width(1.6); ctx.set_source_rgb(*GOLD_DARK)
        ctx.move_to(x - 4, y + 1)
        ctx.curve_to(x - 4, y - 4, x + 1, y - 4, x + 1, y)
        ctx.curve_to(x + 1, y + 3, x + 4, y + 3, x + 5, y)
        ctx.stroke()


def _full(ctx, K, anim, ph, expr, mouth):
    p = _rig_pose(anim, ph, "wave")
    s = math.sin(TAU * ph)
    if anim == "attack":
        p["armF"] = (70 + 6 * s, 14)
        p["armB"] = (22, 30)
        p["lean"] = 4
    dead = anim in ("die", "dead")
    _cast_shadow(ctx, 0, 60 if dead else 40)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    robe_b = shade(K["robe"], 0.80)
    hip = (0, -52 - p["bob"])
    lean = p["lean"]
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    sh = _pt(hip, 180 + lean, 34)
    head = _pt(sh, 180 + lean, 15)

    # tay xa
    _arm(ctx, sh, p["armB"], robe_b, K["skin"], K["trim"])
    # chân xa: quần đỏ sẫm và giày đen
    for lg, col in ((p["legB"], shade(K["ao"], 0.9)),):
        k = _pt(hip, lg[0], 24); f = _pt(k, lg[0] - lg[1], 22)
        _seg(ctx, hip, k, 8, col); _seg(ctx, k, f, 7, col)
        _poly(ctx, [(f[0] - 4, f[1] - 2), (f[0] + 8, f[1] - 2), (f[0] + 8, f[1] + 3), (f[0] - 4, f[1] + 3)], BOOT, lw=1)

    # thân long bào: vai, eo và vạt loe
    torso = [(sh[0] - 15 * n[0], sh[1] - 15 * n[1]), (sh[0] + 15 * n[0], sh[1] + 15 * n[1]),
             (hip[0] + 15, hip[1] + 8), (hip[0] + 26, -4), (hip[0] - 26, -4), (hip[0] - 15, hip[1] + 8)]
    _grad_poly(ctx, torso, K["robe"], lw=2.0)
    # nếp gấp đổ bóng: vạch tối bên phải, vạch sáng bên trái
    _ln(ctx, [(-11, -26), (-15, -8)], 1.4, shade(K["robe"], 0.66))
    _ln(ctx, [(-8, -26), (-11, -8)], 0.7, mix(K["robe"], (1, 1, 1), 0.40))
    _ln(ctx, [(11, -26), (16, -8)], 1.4, shade(K["robe"], 0.66))
    # cổ áo lót tối chữ V
    _poly(ctx, [(sh[0] - 7, sh[1] - 1), (sh[0] + 7, sh[1] - 1), (sh[0] + 1, sh[1] + 24), (sh[0] - 1, sh[1] + 24)],
          K["ao"], lw=1.2)
    _medallion(ctx, hip[0] + 2, hip[1] - 28, 7.5, K)
    _dragon_band(ctx, [(-20, -14), (20, -14)], K)
    # viền vạt vàng
    _poly(ctx, [(-26, -9), (26, -9), (26, -4), (-26, -4)], K["trim"], lw=1)
    # đai lưng
    _poly(ctx, [(-16, -44), (16, -44), (17, -36), (-17, -36)], K["giap"], lw=1.5)
    _seg(ctx, (-16, -40), (16, -40), 1.6, K["trim"], outline=False)
    _circle(ctx, 0, -40, 2.4, K["trim"], lw=1)

    # chân gần
    k = _pt(hip, p["legF"][0], 24); f = _pt(k, p["legF"][0] - p["legF"][1], 22)
    _seg(ctx, hip, k, 9, shade(K["ao"], 0.95)); _seg(ctx, k, f, 8, shade(K["ao"], 0.95))
    _poly(ctx, [(f[0] - 4, f[1] - 2), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 4, f[1] + 3)], BOOT, lw=1)

    # tay gần và mặt
    _arm(ctx, sh, p["armF"], K["robe"], K["skin"], K["trim"])
    _face(ctx, head[0], head[1], 13, K, expr, mouth, hat=True, beard=True)
    ctx.restore()


def _bust(ctx, K, expr, mouth, ph):
    bob = 1.2 * math.sin(TAU * ph)
    # cổ và bóng cằm đổ xuống ngực
    _poly(ctx, [(-12, -54 + bob), (12, -54 + bob), (14, -36 + bob), (-14, -36 + bob)],
          shade(K["skin"], 0.80), lw=2)
    _poly(ctx, [(-14, -40 + bob), (14, -40 + bob), (14, -36 + bob), (-14, -36 + bob)],
          shade(K["skin"], 0.55), outline=False)
    body = [(-58, 40), (-60, -18 + bob), (-44, -34 + bob), (-16, -41 + bob),
            (16, -41 + bob), (44, -34 + bob), (60, -18 + bob), (62, 40)]
    _grad_poly(ctx, body, K["robe"], lw=2.5)
    _poly(ctx, [(-16, -41 + bob), (16, -41 + bob), (3, -6 + bob), (-3, -6 + bob)], K["ao"], lw=1.5)
    # tay áo hai bên: lớp tối bên phải (nguồn sáng trái)
    _grad_poly(ctx, [(-60, -20 + bob), (-74, 10), (-66, 40), (-50, 40), (-48, -10 + bob)],
               shade(K["robe"], 0.92), lw=2)
    _grad_poly(ctx, [(60, -20 + bob), (74, 10), (66, 40), (50, 40), (48, -10 + bob)],
               shade(K["robe"], 0.76), lw=2)
    _medallion(ctx, 0, 2 + bob, 14, K)
    _dragon_band(ctx, [(-34, 12 + bob), (34, 12 + bob)], K)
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
