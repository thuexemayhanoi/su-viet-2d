# -*- coding: utf-8 -*-
"""NV084 – Dương Tùng Tiên, tướng thủy quân nhà Tống (1076–1077).

Kiểu cắt giấy: nét viền nâu sẫm, mảng màu phẳng, một nguồn sáng từ trên-trái
(mặt phải tối, bóng mờ dưới chân). Râu bạc pha, mũ sắt có chóp đỏ, giáp sắt xám,
dải lụa màu nhận diện. Quay mặt sang phải. Đơn vị: 100 = 1,8 m; HR = bán kính đầu."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix,
                        OUTLINE, pose, _weapon, _shield)

META = {"id": "NV084", "ten": "Dương Tùng Tiên", "height": 1.0, "mau": "#2E4053"}

TAU = math.tau
HR = 9.5
ACCENT = hex2rgb("#2E4053")
BEARD = (0.66, 0.65, 0.64)
BEARD_SH = (0.46, 0.45, 0.44)
BROW = (0.13, 0.11, 0.10)
DARK = (0.14, 0.08, 0.06)
BOOT = (0.15, 0.10, 0.07)
WHITE = (0.97, 0.95, 0.92)
LIPS = (0.62, 0.22, 0.20)
TEETH_LINE = (0.30, 0.10, 0.08)
LIGHT_ALPHA = 0.24

# expr -> (độ nghiêng lông mày trong, độ mở mắt, độ cong khóe miệng, mở miệng tối thiểu)
EXPR = {
    "neutral":    (0.00, 1.00, 0.00, 0.0),
    "angry":      (0.34, 0.62, -0.40, 0.0),
    "determined": (0.14, 0.82, -0.12, 0.0),
    "sad":        (-0.34, 0.80, -0.45, 0.0),
    "shout":      (0.24, 1.14, -0.15, 0.9),
    "smile":      (-0.06, 0.52, 0.45, 0.0),
    "fear":       (-0.30, 1.32, -0.08, 0.0),
}

# viseme -> (độ mở, độ rộng, môi tròn)
VIS = {
    "X": (0.00, 0.36, 0),
    "A": (0.95, 0.40, 0),
    "E": (0.50, 0.46, 0),
    "I": (0.14, 0.50, 0),
    "O": (0.80, 0.26, 1),
    "U": (0.32, 0.18, 1),
    "F": (0.10, 0.40, 0),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, outline=False, lw=0.6):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.05), max(ry, 0.05))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _shadow(ctx, x, y, rx, ry, a=0.25):
    """Bóng đổ mờ dưới chân hoặc dưới bust (alpha, không đặc đen)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.0, 0.0, 0.0, a)
    ctx.fill()


def _lit(ctx, pts=None, circle=None):
    """Phủ bóng cho mặt khuất (bên phải) theo nguồn sáng trên-trái."""
    ctx.save()
    if circle:
        cx, cy, r = circle
        ctx.arc(cx, cy, r, 0, TAU)
        x0 = cx
    else:
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        ctx.close_path()
        x0 = sum(p[0] for p in pts) / len(pts)
    ctx.clip()
    ctx.rectangle(x0 + 2.5, -600, 900, 1200)
    ctx.set_source_rgba(0.05, 0.05, 0.10, LIGHT_ALPHA)
    ctx.fill()
    ctx.restore()


def _helmet_song(ctx, hx, hy, kit):
    """Mũ sắt nhà Tống: bát mũ nâng cao, vành đặt cao hơn lông mày, tai che gáy, chóp đỏ."""
    metal = hex2rgb(kit.get("mau_giap", "#546E7A"))
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    _poly(ctx, [(hx - 12, hy - 5), (hx - 7, hy - 6), (hx - 7, hy + 3), (hx - 13, hy + 2)], shade(metal, 0.8))
    # bát mũ: nửa trên, tâm hạ xuống hy-5 để vành không che mắt và lông mày
    ctx.arc(hx, hy - 5, 10.8, math.pi * 1.02, TAU * 0.995)
    ctx.close_path()
    _c(ctx, metal); ctx.fill_preserve()
    ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    # vành mũ mỏng, nằm trên mí mắt
    _poly(ctx, [(hx - 12, hy - 7), (hx + 12, hy - 7), (hx + 11, hy - 5.5), (hx - 12, hy - 5.5)], shade(metal, 0.7), lw=1.2)
    # chóp đỏ
    _poly(ctx, [(hx - 2, hy - 15), (hx + 2, hy - 15), (hx, hy - 22)], trim, lw=1)
    # dải đỏ trang trí trên bát mũ
    _seg(ctx, (hx - 9, hy - 11), (hx + 8, hy - 11), 1.4, trim, outline=False)


def _brow(ctx, hx, hy, expr_key):
    t = EXPR[expr_key][0]
    bx0, bx1 = hx + 0.20 * HR, hx + 0.72 * HR     # bx1: phía sống mũi
    by = hy - 0.30 * HR
    _seg(ctx, (bx0, by - t * HR * 0.40), (bx1, by + t * HR * 0.42), 2.2, BROW, outline=False)


def _eyes(ctx, hx, hy, expr_key):
    t, opn, _, _ = EXPR[expr_key]
    ey = hy + 0.02 * HR
    ex = hx + 0.50 * HR
    rx, ry = 0.27 * HR, max(0.20 * HR * opn, 0.9)
    _ell(ctx, ex, ey, rx, ry, WHITE, outline=True, lw=0.6)
    pr = 0.10 * HR * (0.8 if expr_key == "fear" else 1.0)
    _circle(ctx, ex + 0.08 * HR, ey + 0.02 * HR, min(pr, ry * 0.85), DARK, outline=False)
    _circle(ctx, ex + 0.11 * HR, ey - 0.01 * HR, 0.025 * HR, WHITE, outline=False)
    lid_y = ey - ry * 0.55
    _seg(ctx, (ex - rx * 0.95, lid_y + 0.08 * HR + t * HR * 0.35),
         (ex + rx * 0.95, lid_y + 0.08 * HR - t * HR * 0.18), 1.6, BROW, outline=False)
    _seg(ctx, (ex - rx * 0.6, ey + ry * 0.75), (ex + rx * 0.6, ey + ry * 0.75), 0.6, BEARD_SH, outline=False)


def _mouth(ctx, x, y, viseme, expr_key):
    _, _, cu, op_min = EXPR[expr_key]
    op, w, rnd = VIS.get(viseme, VIS["X"])
    op = max(op, op_min)
    if op_min > 0:
        w = max(w, 0.36)
    hw = w * HR / 2
    if op < 0.05:
        yc = y - cu * HR * 0.35
        _seg(ctx, (x - hw, yc), (x, y), 1.6, TEETH_LINE, outline=False)
        _seg(ctx, (x, y), (x + hw, yc), 1.6, TEETH_LINE, outline=False)
        return
    ry = max(op * HR * 0.40, 0.9)
    yc = y - cu * HR * 0.08
    if viseme == "F":
        _poly(ctx, [(x - hw * 0.8, y - 0.8), (x + hw * 0.8, y - 0.8),
                    (x + hw * 0.8, y + 0.3), (x - hw * 0.8, y + 0.3)], WHITE, lw=0.5)
        _seg(ctx, (x - hw, y + 0.9), (x + hw, y + 0.9), 1.2, TEETH_LINE, outline=False)
        return
    _ell(ctx, x, yc, hw, ry, (0.26, 0.06, 0.06), outline=True, lw=0.6)
    if ry > 2.2 and not rnd:
        _poly(ctx, [(x - hw * 0.8, yc - ry * 0.95), (x + hw * 0.8, yc - ry * 0.95),
                    (x + hw * 0.8, yc - ry * 0.45), (x - hw * 0.8, yc - ry * 0.45)], WHITE, outline=False)
    _seg(ctx, (x - hw * 1.05, yc + ry * 0.2), (x + hw * 1.05, yc + ry * 0.2), 0.9, TEETH_LINE, outline=False)
    if rnd:
        _ell(ctx, x, yc + ry * 0.35, hw * 0.55, ry * 0.30, LIPS)


def _head(ctx, hx, hy, kit, expr_key, viseme, skin):
    """Đầu nhìn nghiêng phải: đầu, bóng, tai, mũi, lông mày, mắt, râu, miệng, mũ."""
    _circle(ctx, hx, hy, HR, skin)
    _lit(ctx, circle=(hx, hy, HR))
    # tai lớn hơn để nhận diện ở cỡ nhỏ
    _ell(ctx, hx - 0.25 * HR, hy + 0.08 * HR, 0.20 * HR, 0.28 * HR, shade(skin, 0.9), outline=True, lw=0.7)
    # mũi khoằm rõ hơn
    _poly(ctx, [(hx + 0.74 * HR, hy - 0.12 * HR), (hx + 1.06 * HR, hy + 0.24 * HR),
                (hx + 0.82 * HR, hy + 0.34 * HR), (hx + 0.70 * HR, hy + 0.28 * HR)], skin, lw=0.8)
    _brow(ctx, hx, hy, expr_key)
    _eyes(ctx, hx, hy, expr_key)
    _seg(ctx, (hx + 0.30 * HR, hy + 0.18 * HR), (hx + 0.46 * HR, hy + 0.46 * HR), 0.8, shade(skin, 0.8), outline=False)
    # râu cằm bạc
    _poly(ctx, [(hx + 0.36 * HR, hy + 0.62 * HR), (hx + 0.78 * HR, hy + 0.60 * HR),
                (hx + 0.70 * HR, hy + 1.00 * HR), (hx + 0.52 * HR, hy + 1.22 * HR),
                (hx + 0.34 * HR, hy + 0.98 * HR)], BEARD, lw=0.6)
    _seg(ctx, (hx + 0.44 * HR, hy + 0.98 * HR), (hx + 0.60 * HR, hy + 0.96 * HR), 0.8, BEARD_SH, outline=False)
    _seg(ctx, (hx + 0.52 * HR, hy + 0.42 * HR), (hx + 0.84 * HR, hy + 0.44 * HR), 1.2, BEARD, outline=False)
    _mouth(ctx, hx + 0.62 * HR, hy + 0.56 * HR, viseme, expr_key)
    _helmet_song(ctx, hx, hy, kit)


def _colors(kit):
    return (hex2rgb(kit.get("mau_ao", "#37474F")), hex2rgb(kit.get("mau_giap", "#546E7A")),
            hex2rgb(kit.get("mau_vien", "#E53935")), hex2rgb(kit.get("mau_da", "#D9B38C")))


def _full(ctx, kit, anim, ph, expr_key, viseme):
    cloth, armor, trim, skin = _colors(kit)
    p = pose(anim, ph, "slash")
    pants = shade(cloth, 0.6)
    _shadow(ctx, 0, 2, 46, 7)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)

    def leg(lg, col):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col)
        _seg(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)], BOOT, lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 7.5, col)
        _seg(ctx, e, h, 6.5, col)
        _circle(ctx, h[0], h[1], 3.4, skin, lw=1)
        return h, a[0] + a[1]

    hB, aB = arm(p["armB"], shade(cloth, 0.78))
    _weapon(ctx, "saber", hB, aB, kit, 0, ph)
    leg(p["legB"], shade(pants, 0.85))

    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, cloth)
    _lit(ctx, torso)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, armor, lw=1.5)
    for i in range(1, 4):
        t = i / 4
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1, shade(armor, 0.65), outline=False)
    _lit(ctx, vest)
    _seg(ctx, (hip[0] - 12, hip[1] - 4), (hip[0] + 12, hip[1] - 4), 4.5, ACCENT, outline=False)
    _seg(ctx, (hip[0] + 6, hip[1] - 4), (hip[0] + 14, hip[1] + 14), 3, ACCENT)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2),
                (hip[0] + 15, hip[1] + 16), (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 2.5, trim, outline=False)
    _lit(ctx, [(hip[0] - 15, hip[1] + 16), (hip[0] + 15, hip[1] + 16), (hip[0] + 12, hip[1] - 2), (hip[0] - 12, hip[1] - 2)])
    leg(p["legF"], pants)

    _head(ctx, head[0], head[1], kit, expr_key, viseme, skin)

    hF, aF = arm(p["armF"], cloth)
    _shield(ctx, kit.get("khien", "rect_wood"), hF, kit)
    ctx.restore()


def _bust(ctx, kit, expr_key, viseme, ph):
    """Cận cảnh nửa người. Gốc tọa độ ở giữa ngực; đầu cao khoảng 60 đơn vị."""
    cloth, armor, trim, skin = _colors(kit)
    s = 3.1
    ctx.save()
    ctx.translate(0, 72 * s)
    ctx.scale(s, s)
    bob = 0.4 * math.sin(TAU * ph)
    _shadow(ctx, 0, -40, 24, 3.5, 0.18)
    # vai và thân áo, hẹp hơn để không chồng nhau
    shoulders = [(-16, -66 + bob), (16, -66 + bob), (15, -44), (-15, -44)]
    _poly(ctx, shoulders, cloth)
    _lit(ctx, shoulders)
    # pauldron giáp nhỏ trên vai gần
    _poly(ctx, [(9, -68 + bob), (17, -67 + bob), (16, -61), (9, -62)], armor, lw=0.9)
    plates = [(-13, -74 + bob), (13, -74 + bob), (14, -60), (-14, -60)]
    _poly(ctx, plates, armor, lw=1.0)
    for i in range(1, 3):
        y = -74 + bob + i * 7
        _seg(ctx, (-13, y), (13, y), 0.8, shade(armor, 0.65), outline=False)
    _lit(ctx, plates)
    _seg(ctx, (-15, -50), (15, -50), 3, ACCENT, outline=False)
    _poly(ctx, [(-4, -89), (4, -89), (5, -78 + bob), (-5, -78 + bob)], skin, lw=1)
    _poly(ctx, [(-8, -80 + bob), (8, -80 + bob), (6, -74 + bob), (-6, -74 + bob)], cloth, lw=0.8)
    # tay: ống tay áo màu áo, cổ tay lộ da; khuỷu gọn
    _seg(ctx, (-13, -72 + bob), (-18, -58), 6.5, shade(cloth, 0.8))
    _seg(ctx, (-18, -58), (-14, -45), 6, shade(cloth, 0.8))
    _seg(ctx, (13, -72 + bob), (18, -58), 6.5, cloth)
    _seg(ctx, (18, -58), (14, -46), 6, cloth)
    _ell(ctx, 14, -43, 3.6, 3.2, skin, outline=True, lw=0.8)
    _ell(ctx, -14, -43, 3.3, 3.0, shade(skin, 0.85), outline=True, lw=0.8)
    _head(ctx, 0, -92 + bob, kit, expr_key, viseme, skin)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Dương Tùng Tiên.
    view="full": toàn thân, gốc tại điểm chạm đất, quay mặt phải.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao ~60 đơn vị.
    anim: idle | walk | run | attack | die | dead ; expr: neutral | angry | determined |
    sad | shout | smile | fear ; mouth: X | A | E | I | O | U | F."""
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in VIS:
        mouth = "X"
    ph = float(ph) % 1.0
    kit = kit or {}
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth, ph)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
