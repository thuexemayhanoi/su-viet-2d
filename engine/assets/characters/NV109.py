# -*- coding: utf-8 -*-
"""A Truật (NV109) - tướng Mông Cổ, con Ngột Lương Hợp Thai, 1257-1258.

Cutout 2D bằng cairo. Gốc tọa độ: view="full" là điểm chạm đất (100 đơn vị = 1,8 m),
view="bust" là giữa ngực (đầu cao khoảng 60 đơn vị). Quay mặt sang phải.
Ánh sáng: nguồn chính từ trên-trái, mảng tối đổ về phải-dưới.
"""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV109", "ten": "A Truật", "height": 1.0}
META_MAU = "#2E4A72"          # màu nhân vật trong series bible: dùng cho áo choàng, tua sợi
TAU = math.tau
CREAM = (0.95, 0.92, 0.85)
FUR = (0.42, 0.30, 0.20)
DARK = (0.10, 0.07, 0.06)
MOUTH_IN = (0.24, 0.07, 0.06)

# expr -> (kiểu lông mày, độ mở mắt, độ cong khóe miệng (âm = cười), hệ số mở miệng)
EXPR = {
    "neutral":    ("flat", 2.8, 0.0, 1.0),
    "angry":      ("angry", 2.3, 2.5, 1.0),
    "determined": ("flat", 2.1, 0.5, 1.1),
    "sad":        ("sad", 3.0, 3.0, 1.0),
    "shout":      ("angry", 3.8, -1.0, 1.3),
    "smile":      ("flat", 2.0, -3.0, 1.0),
    "fear":       ("fear", 4.4, 1.0, 0.9),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _colors(kit):
    g = lambda k, d: hex2rgb(kit.get(k, d))
    return {
        "cloth": g("mau_ao", "#1F3A5F"),
        "armor": g("mau_giap", "#6D4C41"),
        "trim": g("mau_vien", "#90CAF9"),
        "skin": g("mau_da", "#C9A27A"),
        "cape": hex2rgb(META_MAU),
        "flag": g("mau_co", "#0D2A4A"),
        "hat": kit.get("mu", "mongol_fur"),
        "chu": kit.get("chu_tren_co", ""),
    }


def _ball(ctx, cx, cy, r, base, lw=2.0):
    """Khối tròn cel-shading: vùng tối bên phải-dưới, viền nâu sẫm."""
    ctx.save()
    ctx.arc(cx, cy, r, 0, TAU)
    ctx.clip()
    _c(ctx, shade(base, 0.7))
    ctx.paint()
    ctx.arc(cx - r * 0.2, cy - r * 0.22, r * 0.92, 0, TAU)
    _c(ctx, base)
    ctx.fill()
    ctx.restore()
    ctx.arc(cx, cy, r, 0, TAU)
    ctx.set_line_width(lw)
    _c(ctx, OUTLINE)
    ctx.stroke()


def _ground(ctx, x, rx):
    """Bóng đổ dưới chân (ellipse mờ, dẹt)."""
    ctx.save()
    ctx.translate(x, 0)
    ctx.scale(1, 0.14)
    ctx.arc(0, 0, rx, 0, TAU)
    _c(ctx, (0, 0, 0), 0.30)
    ctx.fill()
    ctx.restore()


def _stroke(ctx, pts, w, rgb):
    ctx.set_line_cap(1)
    ctx.set_line_width(w)
    _c(ctx, rgb)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.stroke()


def _ellipse(ctx, cx, cy, rx, ry, rgb, outline=False):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(0.9)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


# ---------------------------------------------------------------- khuôn mặt (hệ tọa độ cục bộ, R = 24)
def _brow(ctx, ex, style):
    if style == "angry":
        a, b = (ex - 5, -9), (ex + 4, -3)
    elif style == "sad":
        a, b = (ex - 5, -4), (ex + 4, -10)
    elif style == "fear":
        a, b = (ex - 4, -10), (ex + 4, -13)
    else:
        a, b = (ex - 5, -7), (ex + 4, -7)
    _stroke(ctx, [a, b], 2.6, DARK)


def _eye(ctx, ex, h):
    """Mắt xếch hẹp: hình hạnh nhân, mí trên đậm."""
    pts = [(ex - 4, 0.5), (ex, -h), (ex + 4, -0.4), (ex, h * 0.7)]
    _poly(ctx, pts, CREAM, lw=0.9)
    _circle(ctx, ex + 1, 0.4, min(1.8, h * 0.55), DARK, outline=False)
    _stroke(ctx, [(ex - 4.4, 0.2), (ex + 4, -h * 0.5)], 1.5, DARK)


def _mouth(ctx, skin, vis, cor, mult):
    lip = mix(skin, (0.5, 0.2, 0.18), 0.5)
    y0 = 16.0 + cor * 0.35
    if vis == "X":                       # ngậm: m, b, p
        ctx.move_to(8, y0 + cor)
        ctx.curve_to(11, y0 - cor * 1.4, 15, y0 - cor * 1.4, 19, y0 + cor)
        ctx.set_line_width(1.7)
        _c(ctx, DARK)
        ctx.stroke()
        return
    if vis == "A":                       # a, ă, â: mở rộng
        _ellipse(ctx, 13, y0 + 1, 4.4, 5.6 * mult, MOUTH_IN, outline=True)
        _ellipse(ctx, 13, y0 - 2.6, 2.6, 0.9, CREAM)
    elif vis == "E":                     # e, ê: mở vừa, môi kéo ngang
        _ellipse(ctx, 13, y0 + 0.5, 5.6, 3.2 * mult, MOUTH_IN, outline=True)
    elif vis == "I":                     # i, y: môi căng ngang
        _ellipse(ctx, 13, y0 + 0.5, 5.2, 1.5, MOUTH_IN, outline=True)
    elif vis == "O":                     # o, ô, ơ: tròn
        _ellipse(ctx, 13, y0 + 1.2, 2.8, 3.5 * mult, MOUTH_IN, outline=True)
    elif vis == "U":                     # u, ư: chu môi
        _ellipse(ctx, 14.5, y0 + 1.2, 3.3, 3.0, lip, outline=True)
        _ellipse(ctx, 14.5, y0 + 1.2, 1.8, 1.7, MOUTH_IN)
    elif vis == "F":                     # ph, v: răng trên chạm môi dưới
        _ellipse(ctx, 13, y0 + 2.0, 4.6, 1.6, lip, outline=True)
        ctx.rectangle(9, y0 - 1.2, 8, 2.2)
        _c(ctx, CREAM)
        ctx.fill()
        _stroke(ctx, [(9, y0 - 1.2), (17, y0 - 1.2)], 0.6, DARK)


def _face(ctx, col, expr, mouth):
    skin = col["skin"]
    brow_style, eh, cor, mult = EXPR.get(expr, EXPR["neutral"])
    # tua tóc đuôi sam phía sau (bên trái = phía lưng)
    _stroke(ctx, [(-16, -12), (-28, 10), (-32, 34)], 7, (0.08, 0.06, 0.05))
    _circle(ctx, -32, 40, 4, META_RGB(col), outline=True, lw=1.2)
    _ball(ctx, 0, 0, 24, skin)
    # tai
    _circle(ctx, -4, 4, 4, shade(skin, 0.9), lw=1.2)
    # mũ lông (mu = mongol_fur): chỏm nỉ + dải lông + vành tai
    cap = [(-26, -10), (-22, -26), (-10, -34), (6, -34), (18, -26), (26, -12)]
    _poly(ctx, cap, shade(col["cloth"], 0.8), lw=2)
    _poly(ctx, [(-27, -10), (-31, 8), (-22, 10), (-21, -8)], FUR, lw=1.5)
    _poly(ctx, [(-26, -15), (26, -15), (25, -8), (-25, -8)], FUR, lw=1.8)
    for i in range(7):
        _circle(ctx, -22 + i * 7.5, -11, 2.2, mix(FUR, CREAM, 0.25), outline=False)
    # mắt, lông mày
    _brow(ctx, 5, brow_style)
    _brow(ctx, 14, brow_style)
    _eye(ctx, 5, eh)
    _eye(ctx, 14, eh)
    # sống mũi, cánh mũi, ria mép (trẻ nhưng dữ tợn)
    _stroke(ctx, [(17, -1), (20, 6)], 1.7, shade(skin, 0.62))
    _circle(ctx, 18.5, 7, 0.9, shade(skin, 0.45), outline=False)
    _stroke(ctx, [(10, 10.5), (21, 9.5)], 2.0, DARK)
    # khẩu hình tiếng Việt
    _mouth(ctx, skin, mouth, cor, mult)
    # vết sẹo nhỏ trên má phải (không máu me)
    _stroke(ctx, [(9, 4), (12, 8)], 0.9, shade(skin, 0.6))


def META_RGB(col):
    return col["cape"]


# ---------------------------------------------------------------- toàn thân
def _bow(ctx, hand, pull, col):
    """Cung đứng: cung cong về phía trước, dây kéo về tay sau."""
    a1, a2 = -1.05, 1.05
    cx, cy, r = hand[0] - 6, hand[1], 30
    e1 = (cx + r * math.cos(a1), cy + r * math.sin(a1))
    e2 = (cx + r * math.cos(a2), cy + r * math.sin(a2))
    ctx.arc(cx, cy, r, a1, a2)
    ctx.set_line_width(5)
    _c(ctx, OUTLINE)
    ctx.stroke_preserve()
    ctx.set_line_width(3)
    _c(ctx, (0.45, 0.30, 0.15))
    ctx.stroke()
    _stroke(ctx, [e1, pull, e2], 0.9, CREAM)


def _full(ctx, col, anim, ph, expr, mouth):
    cloth, armor, trim, skin = col["cloth"], col["armor"], col["trim"], col["skin"]
    pants = shade(cloth, 0.6)
    p = pose(anim, ph, "bow")
    _ground(ctx, 0, 52)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"]) if not p["sit"] else (0, -28)
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)

    def leg(lg, rgb):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, rgb)
        _seg(ctx, k, f, 8, rgb)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              DARK, lw=1)

    def arm(a, rgb):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 7, rgb)
        _seg(ctx, e, h, 6, rgb)
        _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
        return h

    # áo choàng màu nhân vật phía sau lưng + ống tên
    _poly(ctx, [(sh[0] - 6, sh[1] - 3), (sh[0] + 4, sh[1]), (hip[0] - 14, hip[1] + 40), (hip[0] - 38, hip[1] + 32)],
          col["cape"], lw=1.5)
    _poly(ctx, [(sh[0] - 12, sh[1] - 2), (sh[0] - 22, sh[1] + 2), (sh[0] - 26, sh[1] + 30), (sh[0] - 16, sh[1] + 28)],
          (0.12, 0.09, 0.07), lw=1.2)
    for i in range(3):
        _seg(ctx, (sh[0] - 19 + i * 2, sh[1] + 2), (sh[0] - 22 + i * 2, sh[1] - 8), 1.2, FUR, outline=False)

    hB = arm(p["armB"], shade(cloth, 0.8))
    leg(p["legB"], shade(pants, 0.85))
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, cloth)
    # ánh sáng trái-trên: nửa phải thân tối hơn
    _poly(ctx, [((torso[0][0] + torso[1][0]) / 2, (torso[0][1] + torso[1][1]) / 2), torso[1], torso[2],
                ((torso[2][0] + torso[3][0]) / 2, (torso[2][1] + torso[3][1]) / 2)],
          shade(cloth, 0.72), outline=False)
    # giáp da lamellar (mau_giap) + hàng đinh tán
    vest = [(hip[0] - 10 * n[0] - 4 * n[1], hip[1] - 10 * n[1] + 4 * n[0]),
            (hip[0] + 10 * n[0] - 4 * n[1], hip[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, armor, lw=1.5)
    for i in range(1, 4):
        t = i / 4
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1, shade(armor, 0.6), outline=False)
    # thắt lưng xanh viền, tà áo, dải tua màu nhân vật
    _poly(ctx, [(hip[0] - 13, hip[1] - 2), (hip[0] + 13, hip[1] - 2), (hip[0] + 16, hip[1] + 16),
                (hip[0] - 16, hip[1] + 16)], shade(cloth, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 13, hip[1] - 1), (hip[0] + 13, hip[1] - 1), 3.5, trim, outline=False)
    _poly(ctx, [(hip[0] + 4, hip[1] + 1), (hip[0] + 8, hip[1] + 1), (hip[0] + 10, hip[1] + 24), (hip[0] + 4, hip[1] + 22)],
          col["cape"], lw=1)
    leg(p["legF"], pants)

    # đầu: cận cảnh khuôn mặt thu nhỏ
    ctx.save()
    ctx.translate(head[0], head[1])
    ctx.scale(0.42, 0.42)
    _face(ctx, col, expr, mouth)
    ctx.restore()

    # tay gần + cung
    hF = arm(p["armF"], cloth)
    if anim == "attack":
        pull = hB
    else:
        pull = (hF[0] - 6, hF[1])
    _bow(ctx, hF, pull, col)
    if anim == "attack" and ph > 0.6:
        tip = (hF[0] + 8 + (ph - 0.6) * 300, hF[1])
        _seg(ctx, (hF[0] + 8, hF[1]), tip, 1.4, (0.85, 0.85, 0.8))
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, col, expr, mouth):
    cloth, armor, trim, skin = col["cloth"], col["armor"], col["trim"], col["skin"]
    # áo choàng màu nhân vật sau vai
    _poly(ctx, [(-72, 70), (-66, -30), (66, -30), (72, 70)], col["cape"], lw=2.5)
    # tay giơ nắm đấm cho cảm xúc mạnh
    if expr in ("angry", "shout", "determined"):
        _seg(ctx, (44, 0), (72, -30), 16, shade(cloth, 0.85))
        _seg(ctx, (72, -30), (62, -62), 14, shade(cloth, 0.85))
        _ball(ctx, 62, -68, 8, skin, lw=1.5)
    # vai và thân áo
    _ball(ctx, -44, -4, 20, cloth)
    _ball(ctx, 44, -4, 20, shade(cloth, 0.9))
    _poly(ctx, [(-50, 70), (50, 70), (46, -10), (-46, -10)], cloth, lw=2)
    _poly(ctx, [(0, 70), (50, 70), (46, -10), (0, -10)], shade(cloth, 0.72), outline=False)
    # giáp da và đinh tán
    _poly(ctx, [(-34, 70), (34, 70), (30, 6), (-30, 6)], armor, lw=2)
    for i in range(4):
        y = 14 + i * 14
        _seg(ctx, (-28, y), (28, y + 2), 1.2, shade(armor, 0.6), outline=False)
        _circle(ctx, -22, y, 1.8, trim, outline=False)
        _circle(ctx, 22, y, 1.8, trim, outline=False)
    # cổ áo lông
    _seg(ctx, (-30, -12), (30, -12), 3, cloth, outline=False)
    for i in range(9):
        _circle(ctx, -30 + i * 7.5, -12, 4.2, FUR, lw=1)
    # cổ và đầu
    _poly(ctx, [(-10, -26), (10, -26), (12, -10), (-12, -10)], shade(skin, 0.85), lw=1.5)
    ctx.save()
    ctx.translate(0, -48)
    _face(ctx, col, expr, mouth)
    ctx.restore()


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ A Truật. view="full": toàn thân quanh điểm chạm đất; view="bust": cận cảnh nửa người."""
    col = _colors(kit)
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in ("X", "A", "E", "I", "O", "U", "F"):
        mouth = "X"
    ctx.save()
    if view == "bust":
        _bust(ctx, col, expr, mouth)
    else:
        _full(ctx, col, anim, ph % 1.0, expr, mouth)
    ctx.restore()
