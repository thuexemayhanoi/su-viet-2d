# -*- coding: utf-8 -*-
"""NV042 - Cao Chính Bình: quan Đô hộ phương Bắc (Nhà Đường), tuổi già, lo âu.
Kit K29 (văn quan): mũ cánh chuồn đen viền vàng, áo quan sẫm, râu bạc xám.
Ánh sáng: một nguồn chính từ phía trên-trái (buổi chiều); bóng đổ về phía phải và dưới chân.
Chỉ dùng math, cairo (ctx) và các hàm tiện ích của engine.rig."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV042", "ten": "Cao Chính Bình", "height": 1.0}

TAU = math.tau
DARK = (0.12, 0.08, 0.06)
CAP = (0.10, 0.09, 0.08)
BEARD = hex2rgb("#626567")          # màu nhận diện: râu tóc bạc xám
BROW = mix(BEARD, DARK, 0.35)
KNOWN_ANIM = ("idle", "walk", "run", "attack", "die", "dead")

# bi/bo = độ cao đầu trong/ngoài của lông mày (âm = nhướng), eye = độ mở mắt, corner = khóe miệng
EXPR = {
    "neutral":    dict(bi=-1.0, bo=-0.2, eye=0.8, corner=0.0),
    "angry":      dict(bi=2.0, bo=-1.4, eye=0.55, corner=1.0),
    "determined": dict(bi=1.2, bo=0.0, eye=0.7, corner=0.3),
    "sad":        dict(bi=-2.8, bo=0.8, eye=0.6, corner=1.4),
    "shout":      dict(bi=1.4, bo=-1.6, eye=1.0, corner=0.6),
    "smile":      dict(bi=-0.6, bo=-0.8, eye=0.25, corner=-1.3),
    "fear":       dict(bi=-2.6, bo=-2.0, eye=1.25, corner=0.2),
}


def _fill(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _stroke(ctx, pts, w, rgb):
    ctx.set_line_cap(1)
    ctx.set_line_join(1)
    ctx.set_line_width(w)
    _fill(ctx, rgb)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.stroke()


def _ell(ctx, cx, cy, rx, ry, rgb, lw=0.0):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _fill(ctx, rgb)
    if lw:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _fill(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _shade_over(ctx, pts, a=0.22):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgba(0.08, 0.05, 0.03, a)
    ctx.fill()


def _quad(ctx, p0, c, p1):
    c1 = (p0[0] + 2 / 3 * (c[0] - p0[0]), p0[1] + 2 / 3 * (c[1] - p0[1]))
    c2 = (p1[0] + 2 / 3 * (c[0] - p1[0]), p1[1] + 2 / 3 * (c[1] - p1[1]))
    ctx.move_to(*p0)
    ctx.curve_to(c1[0], c1[1], c2[0], c2[1], p1[0], p1[1])


# ---------------------------------------------------------------- khuôn mặt
def _mouth(ctx, shape, expr, corner, cx=5.2, cy=7.5):
    """Khẩu hình tiếng Việt, phóng 1.25 quanh tâm miệng để đọc được ở cỡ nhỏ."""
    lip = (0.66, 0.32, 0.26)
    teeth = (0.97, 0.95, 0.90)
    k = 1.3 if expr == "shout" else 1.0
    if expr == "fear" and shape == "X":
        shape = "O"
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(1.25, 1.25)
    ctx.translate(-cx, -cy)
    if shape == "X":                      # ngậm môi: m, b, p
        c = corner * 0.6
        _stroke(ctx, [(cx - 2.2, cy + c), (cx, cy + 0.3), (cx + 2.2, cy + c)], 1.3, DARK)
        _stroke(ctx, [(cx - 1.6, cy + 1.0), (cx, cy + 1.3), (cx + 1.6, cy + 1.0)], 0.6, lip)
    elif shape == "I":                    # i, y: dẹt, khóe kéo ngang
        p0 = (cx - 2.8, cy - 0.6 + corner * 0.5)
        p1 = (cx + 2.8, cy - 0.6 + corner * 0.5)
        _quad(ctx, p0, (cx, cy + 1.8), p1)
        ctx.close_path()
        _fill(ctx, DARK); ctx.fill()
        _poly(ctx, [(cx - 2.0, cy - 0.5), (cx + 2.0, cy - 0.5), (cx + 1.8, cy + 0.2), (cx - 1.8, cy + 0.2)],
              teeth, outline=False)
    elif shape == "A":                    # a, ă, â: há to
        _ell(ctx, cx, cy + 0.3, 1.7 * k, 2.4 * k, DARK, lw=0.6)
        _poly(ctx, [(cx - 1.2 * k, cy - 1.7 * k), (cx + 1.2 * k, cy - 1.7 * k),
                    (cx + 1.0 * k, cy - 0.9 * k), (cx - 1.0 * k, cy - 0.9 * k)], teeth, outline=False)
        _ell(ctx, cx, cy + 1.6 * k, 1.0, 0.6, lip)
    elif shape == "E":                    # e, ê: vừa, dẹt ngang, thấy răng
        _ell(ctx, cx, cy, 2.5 * k, 1.2 * k, DARK, lw=0.6)
        _poly(ctx, [(cx - 2.0, cy - 0.9), (cx + 2.0, cy - 0.9), (cx + 1.8, cy - 0.2), (cx - 1.8, cy - 0.2)],
              teeth, outline=False)
    elif shape == "O":                    # o, ô, ơ: tròn
        _ell(ctx, cx, cy, 1.7 * k, 1.8 * k, lip, lw=0.5)
        _ell(ctx, cx, cy, 1.0 * k, 1.1 * k, DARK)
    elif shape == "U":                    # u, ư: môi chu nhỏ, lệch ra trước
        _ell(ctx, cx + 1.0, cy, 1.3, 1.2, lip, lw=0.5)
        _ell(ctx, cx + 1.0, cy, 0.55, 0.5, DARK)
    elif shape == "F":                    # ph, v: răng trên chạm môi dưới
        _poly(ctx, [(cx - 2.0, cy - 0.9), (cx + 2.0, cy - 0.9), (cx + 2.0, cy + 0.2), (cx - 2.0, cy + 0.2)],
              teeth, lw=0.5)
        _ell(ctx, cx - 0.2, cy + 0.8, 2.1, 0.7, lip, lw=0.5)
    ctx.restore()


def _head(ctx, kit, expr, mouth, k):
    """Đầu-mặt-mũ tại gốc, đơn vị mặt (đầu bán kính 10); k = tỉ lệ."""
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    gold = hex2rgb(kit.get("mau_vien", "#FFC107"))
    e = EXPR.get(expr, EXPR["neutral"])
    ctx.save()
    ctx.scale(k, k)
    _poly(ctx, [(-8.5, -6.0), (-11.0, -1.0), (-9.0, 4.5), (-6.5, -2.0)], BEARD, lw=0.6)
    _circle(ctx, -8.6, 0.8, 2.0, shade(skin, 0.9), lw=0.6)
    _circle(ctx, 0, 0, 10, skin, lw=0.8)
    # bóng đổ mềm: hai lớp, nửa phải/cằm tối dần (sáng từ trên-trái)
    for r, a, x0 in ((1.0, 0.10, 0.5), (0.8, 0.10, 3.0)):
        arc = [(10 * r * math.cos(t) + (1 - r) * 3, 10 * r * math.sin(t))
               for t in [-math.pi / 2 + i * math.pi / 8 for i in range(9)]]
        _shade_over(ctx, arc + [(x0, 9.5 * r), (x0, -9.5 * r)], a)
    _ell(ctx, -3.5, -3.0, 2.6, 1.8, mix(skin, (1, 1, 1), 0.25))   # mảng sáng trán-má trái
    # nếp đuôi mắt
    for ex in (1.2, 5.4):
        _stroke(ctx, [(ex + 1.6, -1.6), (ex + 2.4, -2.0)], 0.5, shade(skin, 0.5))
        _stroke(ctx, [(ex + 1.6, 0.8), (ex + 2.4, 1.3)], 0.5, shade(skin, 0.5))
    # mắt
    for ex in (1.2, 5.4):
        ey = 0.2
        if expr == "smile":
            _stroke(ctx, [(ex - 1.3, ey + 0.2), (ex, ey - 0.4), (ex + 1.3, ey + 0.2)], 0.8, DARK)
        else:
            ry = 0.9 * e["eye"]
            _ell(ctx, ex, ey, 1.3, ry, (0.95, 0.93, 0.88), lw=0.6)
            _circle(ctx, ex + 0.3, ey + 0.1, min(0.7, ry * 0.9), DARK, outline=False)
            _stroke(ctx, [(ex - 1.4, ey - 0.2), (ex, ey - ry - 0.1), (ex + 1.4, ey - 0.2)], 0.8, DARK)
        _stroke(ctx, [(ex - 1.0, ey + 1.5), (ex + 1.2, ey + 1.6)], 0.5, shade(skin, 0.75))
    # lông mày: đầu "trong" hướng về sống mũi (x≈3.3) -> đối xứng qua mũi
    for ex, s in ((1.2, 1), (5.4, -1)):
        inner = (ex + 1.7 * s, -3.3 + e["bi"])
        outer = (ex - 1.7 * s, -3.3 + e["bo"])
        _stroke(ctx, [outer, ((inner[0] + outer[0]) / 2, (inner[1] + outer[1]) / 2 - 0.3), inner], 1.1, BROW)
    # mũi
    _poly(ctx, [(4.6, 0.8), (7.8, 3.8), (5.3, 4.4)], shade(skin, 0.92), lw=0.6)
    _stroke(ctx, [(5.0, 4.7), (5.8, 5.0)], 0.4, shade(skin, 0.6))
    _stroke(ctx, [(4.0, 3.6), (4.2, 5.8), (3.6, 8.0)], 0.5, shade(skin, 0.6))   # nếp mũi-miệng
    # ria rủ hai bên (chừa giữa cho khẩu hình) và râu dê dưới miệng
    _poly(ctx, [(5.3, 5.4), (2.2, 6.2), (0.8, 9.0), (3.0, 8.0), (4.6, 7.0)], BEARD, lw=0.5)
    _poly(ctx, [(5.7, 5.4), (8.8, 5.8), (9.4, 8.6), (7.2, 7.6), (6.0, 6.8)], BEARD, lw=0.5)
    _poly(ctx, [(2.4, 10.2), (7.4, 10.0), (6.6, 12.6), (4.6, 15.0), (2.8, 12.6)], BEARD, lw=0.6)
    _poly(ctx, [(2.6, 10.3), (4.0, 10.2), (3.6, 12.8), (3.0, 12.0)], mix(BEARD, (1, 1, 1), 0.3), outline=False)
    _mouth(ctx, mouth, expr, e["corner"])
    if expr in ("fear", "sad", "neutral"):
        _poly(ctx, [(-4.0, -4.4), (-3.2, -2.4), (-4.8, -2.4)], (0.72, 0.86, 0.95), lw=0.4)
    # mũ cánh chuồn
    _poly(ctx, [(-8.2, -8.4), (-19.0, -11.8), (-20.6, -8.6), (-9.0, -5.2)], shade(CAP, 1.4), lw=0.6)
    _poly(ctx, [(-8.0, -6.0), (-17.0, -6.6), (-18.0, -3.8), (-8.6, -3.4)], CAP, lw=0.6)
    _seg(ctx, (-19.0, -11.6), (-8.4, -8.2), 0.5, gold, outline=False)
    _poly(ctx, [(-9.4, -5.6), (9.6, -6.0), (8.4, -12.6), (-8.2, -12.9)], CAP, lw=0.8)
    _seg(ctx, (-9.2, -5.8), (9.4, -6.1), 0.8, gold, outline=False)
    _circle(ctx, 0.2, -9.6, 0.9, gold, lw=0.4)
    ctx.restore()


# ---------------------------------------------------------------- toàn thân
def _draw_full(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#4E342E"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    shoe = (0.12, 0.08, 0.06)
    if anim not in KNOWN_ANIM:
        anim = "idle"
    p = pose(anim, ph, "wave" if anim == "attack" else "thrust")

    ctx.save()
    ctx.translate(6, 0)
    ctx.scale(1, 0.14)
    ctx.arc(0, 0, 34, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.28)
    ctx.fill()

    ctx.save()
    if p["rot"]:
        ctx.translate(-10, -12)          # nằm trên mặt đất, không lún
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"]) if not p["sit"] else (0, -28)
    lean = p["lean"] - 6
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 13)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    armF_a = (min(p["armF"][0], 100), p["armF"][1])
    armB_a = (min(p["armB"][0], 100), p["armB"][1])

    def foot(lg):
        f = _pt(hip, lg[0], 46)
        return (f[0], min(f[1], 2) - lg[1] * 0.25)

    def arm(a):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 14)
        return e, h

    eB, hB = arm(armB_a)
    _seg(ctx, sh, eB, 9, shade(cloth, 0.8))
    _seg(ctx, eB, hB, 8, shade(cloth, 0.8))
    _circle(ctx, hB[0], hB[1], 3, shade(skin, 0.9), lw=0.8)

    fB, fF = foot(p["legB"]), foot(p["legF"])
    for f, c in ((fB, shade(shoe, 0.8)),):
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 3), (f[0] + 10, f[1] + 2), (f[0] - 3, f[1] + 2)], c, lw=0.8)

    dB = max(-12.0, min(12.0, (fB[0] - hip[0]) * 0.35))
    dF = max(-12.0, min(12.0, (fF[0] - hip[0]) * 0.35))
    hemB = (hip[0] - 17 + dB, -4)
    hemF = (hip[0] + 17 + dF, -4)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), hemF, hemB], shade(cloth, 0.9), lw=1.5)
    _shade_over(ctx, [(hip[0] + 4, hip[1] - 2), (hip[0] + 12, hip[1] - 2), hemF, (hip[0] + 6 + dF, -4)], 0.2)
    _seg(ctx, (hemB[0] - 1, -5), (hemF[0] + 1, -5), 2, trim, outline=False)

    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 10 * n[0], sh[1] + 10 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])]
    _poly(ctx, torso, cloth, lw=1.6)
    _shade_over(ctx, [(hip[0] + 3, hip[1] + 2), torso[1], torso[2], (sh[0] + 3, sh[1] + 2)], 0.2)
    _seg(ctx, (sh[0] - 6 * n[0], sh[1] - 4), (sh[0] + 1, sh[1] + 10), 2.2, trim)
    _seg(ctx, (sh[0] + 8 * n[0], sh[1] + 4), (sh[0] + 1, sh[1] + 10), 2.2, trim)
    _seg(ctx, (hip[0] - 11 * n[0], hip[1] - 9), (hip[0] + 11 * n[0], hip[1] - 9), 2.6, trim, outline=False)

    _poly(ctx, [(fF[0] - 3, fF[1] - 3), (fF[0] + 9, fF[1] - 3), (fF[0] + 10, fF[1] + 2), (fF[0] - 3, fF[1] + 2)],
          shoe, lw=0.8)

    ctx.save()
    ctx.translate(head[0], head[1])
    _head(ctx, kit, expr, mouth, 0.95)
    ctx.restore()

    eF, hF = arm(armF_a)
    _seg(ctx, sh, eF, 10, cloth)
    _seg(ctx, eF, hF, 9, cloth)
    _seg(ctx, (eF[0] + 2, eF[1] + 1), (hF[0] + 2, hF[1] + 1), 3, (0.08, 0.05, 0.03), outline=False)
    _poly(ctx, [(hF[0] - 4, hF[1] - 2), (hF[0] + 4, hF[1] - 2), (hF[0] + 4, hF[1] + 1), (hF[0] - 4, hF[1] + 1)],
          trim, lw=0.4)
    _circle(ctx, hF[0], hF[1], 3.2, skin, lw=0.8)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _draw_bust(ctx, kit, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#4E342E"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    bob = 1.2 * math.sin(TAU * ph)
    ctx.save()
    ctx.translate(0, bob)
    robe = [(-50, 34), (50, 34), (44, -8), (28, -18), (-28, -18), (-44, -8)]
    _poly(ctx, robe, cloth, lw=2.2)
    _shade_over(ctx, [(4, 34), (50, 34), (44, -8), (28, -18), (6, -18)], 0.2)
    _seg(ctx, (-24, -18), (0, -2), 3.4, trim)
    _seg(ctx, (24, -18), (0, -2), 3.4, trim)
    _poly(ctx, [(-10, -26), (10, -26), (11, -14), (-11, -14)], shade(skin, 0.95), lw=1.2)
    _poly(ctx, [(-8, -26), (11, -26), (11, -14), (0, -14)], (0.08, 0.05, 0.03), outline=False, lw=0)
    _poly(ctx, [(-46, 12), (46, 12), (48, 30), (-48, 30)], shade(cloth, 1.1), lw=2.0)
    _seg(ctx, (-46, 12), (46, 12), 3, trim)
    _seg(ctx, (-30, 21), (30, 21), 1.2, shade(cloth, 0.7), outline=False)
    ctx.save()
    ctx.translate(0, -42)
    _head(ctx, kit, expr, mouth, 2.4)
    ctx.restore()
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ NV042. view='full': gốc ở điểm chạm đất, 100 đơn vị = 1,8 m.
    view='bust': gốc ở giữa ngực, đầu cao khoảng 60 đơn vị."""
    if expr not in EXPR:
        expr = "neutral"
    if view == "bust":
        _draw_bust(ctx, kit, ph % 1.0, expr, mouth)
    else:
        _draw_full(ctx, kit, anim, ph % 1.0, expr, mouth)
