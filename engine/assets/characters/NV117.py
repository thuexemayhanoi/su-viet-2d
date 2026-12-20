# -*- coding: utf-8 -*-
"""NV117 – Phàn Tiếp, tướng thủy Nguyên Mông (năm 1288), phong cách cắt giấy 2D.
Nguồn sáng chính từ trên-trái: mặt sáng bên trái, mặt tối và bóng hắt sang phải."""
import math
from engine.rig import pose, _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV117", "ten": "Phàn Tiếp", "height": 1.0}
TAU = math.tau
LIGHT = (-1.0, -1.0)
HAIR = (0.22, 0.20, 0.19)
BROW = (0.10, 0.06, 0.04)
DARK = (0.22, 0.06, 0.06)
LIP = (0.55, 0.28, 0.24)
TEETH = (0.95, 0.93, 0.85)
IRON = (0.78, 0.80, 0.83)
WOOD = (0.45, 0.30, 0.15)
META_COLOR = "#117864"

EXPR = {
    "neutral":    dict(brow=(-4.2, -4.4), eye=1.0, corner=0.0),
    "angry":      dict(brow=(-1.8, -6.8), eye=0.5, corner=1.6),
    "determined": dict(brow=(-3.0, -5.8), eye=0.7, corner=0.4),
    "sad":        dict(brow=(-6.4, -2.4), eye=0.8, corner=2.6),
    "shout":      dict(brow=(-4.6, -6.4), eye=0.7, corner=0.0),
    "smile":      dict(brow=(-4.2, -4.8), eye=0.6, corner=-2.0),
    "fear":       dict(brow=(-6.2, -6.4), eye=1.4, corner=0.3),
}
JAW = {"A": 1.3, "E": 0.5, "I": 0.3, "O": 0.9, "U": 0.5, "F": 0.2, "X": 0.0}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _lit(ctx, pts, base, lw=2.0):
    """Đa giác: mặt tối đậm + mặt sáng dịch về nguồn sáng; dải tối bên phải đổ khối."""
    ctx.save()
    _path(ctx, pts); ctx.clip()
    _c(ctx, shade(base, 0.5)); ctx.paint()
    dx, dy = LIGHT[0] * 7.0, LIGHT[1] * 5.0
    _path(ctx, [(x + dx, y + dy) for x, y in pts]); _c(ctx, base); ctx.fill()
    _c(ctx, shade(base, 0.6), 0.9)
    ctx.set_line_width(5); _path(ctx, pts); ctx.stroke()
    ctx.restore()
    _path(ctx, pts); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _lit_circle(ctx, x, y, r, base, lw):
    ctx.save()
    ctx.arc(x, y, r, 0, TAU); ctx.clip()
    _c(ctx, shade(base, 0.55)); ctx.paint()
    ctx.arc(x + LIGHT[0] * 2.4, y + LIGHT[1] * 2.0, r, 0, TAU); _c(ctx, base); ctx.fill()
    ctx.restore()
    ctx.arc(x, y, r, 0, TAU); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _ell(ctx, x, y, rx, ry, rgb, a=1.0, lw=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, max(ry, 0.01)); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb, a)
    if lw:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _colors(kit):
    return dict(
        cloth=hex2rgb(kit.get("mau_ao", "#0E6251")),
        armor=hex2rgb(kit.get("mau_giap", "#455A64")),
        trim=hex2rgb(kit.get("mau_vien", "#80CBC4")),
        skin=hex2rgb(kit.get("mau_da", "#D9B38C")),
        flag=hex2rgb(kit.get("mau_co", "#0B4F44")),
        belt=hex2rgb(META_COLOR),
        kit=kit,
    )


def _hat(ctx, C, ol):
    ctx.arc(0, -7, 10.2, math.pi, TAU); ctx.close_path()
    _c(ctx, IRON); ctx.fill_preserve(); ctx.set_line_width(ol); _c(ctx, OUTLINE); ctx.stroke()
    # mặt tối bên phải mũ + vệt sáng bên trái
    ctx.arc(0, -7, 8.6, -1.1, 0.0); ctx.set_line_width(2.2); _c(ctx, shade(IRON, 0.65), 0.8); ctx.stroke()
    ctx.arc(0, -7, 8.4, math.pi * 1.05, math.pi * 1.45); ctx.set_line_width(1.3); _c(ctx, (1, 1, 1), 0.7); ctx.stroke()
    _poly(ctx, [(-10.5, -7), (-12, 2), (-7.5, 2), (-7.5, -7)], shade(IRON, 0.7), lw=ol)
    _seg(ctx, (-10, -7.5), (10, -7.5), 1.5, C["trim"], outline=False)
    _seg(ctx, (0, -16), (0, -23), 2.2, IRON)
    _circle(ctx, 0, -24, 2.2, C["trim"], lw=ol)


def _head(ctx, cx, cy, s, C, expr, mouth):
    e = EXPR.get(expr, EXPR["neutral"])
    jw = 1.5 if expr == "shout" else (0.8 if expr == "fear" else JAW.get(mouth, 0.0))
    ol = 2.2 / s
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    _ell(ctx, -1.6, 1.0, 1.7, 2.3, shade(C["skin"], 0.7), lw=ol)
    _lit_circle(ctx, 0, 0, 10, C["skin"], ol)
    ctx.arc(0, 0, 9.2, math.pi * 0.7, math.pi * 1.2); ctx.set_line_width(1.0)
    _c(ctx, mix(C["skin"], (1, 1, 1), 0.5), 0.8); ctx.stroke()
    _ell(ctx, 0.6, -5.6, 9.0, 2.2, OUTLINE, a=0.32)
    _ell(ctx, 1.0, 7.4, 6.5, 2.0, OUTLINE, a=0.18)
    _ell(ctx, 5.2, 3.6, 2.2, 1.3, (0.85, 0.35, 0.3), a=0.18)   # gò má
    _hat(ctx, C, ol)
    # lông mày dày, góc theo biểu cảm
    _seg(ctx, (1.2, e["brow"][0]), (7.8, e["brow"][1]), 1.9, BROW, outline=False)
    for ex, ey in ((2.8, -1.8), (6.2, -1.6)):
        _ell(ctx, ex, ey, 1.35, 0.9 * e["eye"], (0.97, 0.95, 0.92), lw=0.4)
        _ell(ctx, ex + 0.3, ey, 0.8, 0.8 * min(e["eye"], 1.1), DARK)
        if e["eye"] > 0.6:
            _ell(ctx, ex + 0.55, ey - 0.3, 0.27, 0.27, (1, 1, 1))
        # mí trên: góc theo biểu cảm
        tilt = (e["brow"][1] - e["brow"][0]) * 0.07 * (1 if ex < 4 else -0.3)
        _seg(ctx, (ex - 1.5, ey - 0.95 * e["eye"] + tilt), (ex + 1.5, ey - 0.95 * e["eye"] - tilt), 0.7, OUTLINE, outline=False)
    # sống mũi, cánh mũi và bóng mũi
    shade_skin = shade(C["skin"], 0.62)
    _seg(ctx, (7.0, -0.8), (8.7, 1.6), 1.3, shade_skin, outline=False)
    _poly(ctx, [(7.6, 1.8), (9.2, 2.0), (8.6, 2.9), (7.4, 2.7)], shade(C["skin"], 0.8), lw=0.5)
    _ell(ctx, 8.0, 2.5, 0.5, 0.35, shade(C["skin"], 0.5))
    # râu hàm (rơi theo hàm khi mở miệng)
    _poly(ctx, [(1.0, 5.6), (5.0, 6.2), (8.2, 6.8 + jw * 0.4), (7.0, 10.4 + jw), (3.4, 10.2 + jw), (0.9, 7.8)], HAIR, lw=0.5)
    _mouth(ctx, mouth, expr, e["corner"])
    # ria rủ kiểu Mông Cổ, vẽ sau miệng để che mép
    _poly(ctx, [(5.4, 3.5), (8.7, 3.0), (8.4, 4.4), (6.4, 4.9), (4.4, 8.4), (3.7, 7.4), (4.6, 4.8)], HAIR, lw=0.4)
    ctx.restore()


def _mouth(ctx, mouth, expr, corner):
    if expr == "shout":
        _ell(ctx, 6.6, 6.4, 2.1, 2.7, DARK, lw=0.6)
        _ell(ctx, 6.6, 4.9, 1.5, 0.5, TEETH)
        _ell(ctx, 6.6, 7.6, 1.2, 0.7, LIP)
        return
    if expr == "fear":
        _ell(ctx, 6.6, 6.2, 1.3, 1.6, DARK, lw=0.6)
        return
    m = mouth if mouth in ("X", "A", "E", "I", "O", "U", "F") else "X"
    if m == "A":
        _ell(ctx, 6.6, 6.1, 2.0, 2.3, DARK, lw=0.7)
        _ell(ctx, 6.6, 4.7, 1.4, 0.45, TEETH)
        _ell(ctx, 6.6, 7.3, 1.1, 0.6, LIP)
    elif m == "E":
        _ell(ctx, 6.5, 5.8, 2.7, 1.3, DARK, lw=0.7)
        _ell(ctx, 6.5, 5.0, 2.1, 0.4, TEETH)
    elif m == "I":
        _ell(ctx, 6.5, 5.7, 2.9, 0.8, DARK, lw=0.7)
        _ell(ctx, 6.5, 5.2, 2.1, 0.4, TEETH)
    elif m == "O":
        _ell(ctx, 6.6, 6.1, 1.8, 1.9, DARK, lw=0.7)
    elif m == "U":
        _ell(ctx, 7.2, 6.0, 2.2, 2.0, LIP, lw=0.7)
        _ell(ctx, 7.2, 6.0, 1.1, 1.1, DARK)
    elif m == "F":
        _poly(ctx, [(5.4, 4.8), (7.9, 4.8), (7.9, 5.5), (5.4, 5.5)], TEETH, lw=0.5)
        _ell(ctx, 6.5, 5.9, 2.0, 0.9, LIP, lw=0.7)
    else:
        yy = 5.6 + corner * 0.9
        ctx.move_to(4.4, yy)
        ctx.curve_to(6.2, 6.5 + corner * 0.5, 7.4, 6.5 + corner * 0.5, 8.8, yy)
        ctx.set_line_width(1.7); _c(ctx, DARK); ctx.stroke()
        return
    if expr == "smile":
        _seg(ctx, (4.6, 5.4), (5.2, 4.4), 0.8, OUTLINE, outline=False)
        _seg(ctx, (8.6, 5.4), (9.2, 4.4), 0.8, OUTLINE, outline=False)


def _limb(ctx, sh, a, col, w=7):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    _seg(ctx, sh, e, w, col)
    _seg(ctx, e, h, w - 1, col)
    _seg(ctx, (sh[0] - 1, sh[1] - 1), (e[0] - 1, e[1] - 1), 1.2, mix(col, (1, 1, 1), 0.3), outline=False)
    _circle(ctx, h[0], h[1], 3.2, (0.85, 0.70, 0.52), lw=1)
    return h, a[0] + a[1]


def _sword(ctx, hand, ang, C):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    tip = (hand[0] + d[0] * 46, hand[1] + d[1] * 46)
    _seg(ctx, (hand[0] - d[0] * 6, hand[1] - d[1] * 6), hand, 3, WOOD)
    _seg(ctx, hand, tip, 3.4, IRON)
    _seg(ctx, hand, tip, 1.0, (1, 1, 1), outline=False)
    _seg(ctx, (hand[0] + n[0] * 6, hand[1] + n[1] * 6), (hand[0] - n[0] * 6, hand[1] - n[1] * 6), 2.2, C["trim"])
    _circle(ctx, hand[0] - d[0] * 8, hand[1] - d[1] * 8, 2.2, C["trim"], lw=1)


def _leg(ctx, hip, lg, col):
    k = _pt(hip, lg[0], 25)
    f = _pt(k, lg[0] - lg[1], 24)
    _seg(ctx, hip, k, 9, col)
    _seg(ctx, k, f, 8, col)
    _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
          (0.15, 0.10, 0.07), lw=1)


def _glyph_yuan(ctx, cx, cy, s, rgb):
    """Chữ 元 vẽ bằng nét (không phụ thuộc font)."""
    w = 2.0 * s
    _seg(ctx, (cx - 6 * s, cy - 6 * s), (cx + 6 * s, cy - 6 * s), w, rgb, outline=False)
    _seg(ctx, (cx, cy - 5 * s), (cx - 6 * s, cy + 4 * s), w, rgb, outline=False)
    _seg(ctx, (cx, cy - 5 * s), (cx + 6 * s, cy + 4 * s), w, rgb, outline=False)
    _seg(ctx, (cx - 5 * s, cy + 1 * s), (cx + 5 * s, cy + 1 * s), w * 0.8, rgb, outline=False)


def _banner(ctx, C, ph, base_x=-34):
    top = (base_x, -214)
    _seg(ctx, (base_x, -4), top, 3, WOOD)
    w = math.sin(TAU * ph) * 5
    ctx.move_to(*top)
    ctx.curve_to(top[0] - 18, top[1] + w, top[0] - 34, top[1] - w, top[0] - 50, top[1] + w)
    ctx.line_to(top[0] - 50, top[1] + 42 + w)
    ctx.curve_to(top[0] - 34, top[1] + 42 - w, top[0] - 18, top[1] + 42 + w, top[0], top[1] + 42)
    ctx.close_path(); _c(ctx, C["flag"]); ctx.fill_preserve()
    ctx.set_line_width(1.5); _c(ctx, OUTLINE); ctx.stroke()
    _glyph_yuan(ctx, top[0] - 25, top[1] + 21 + w * 0.3, 1.9, (1, 0.92, 0.55))


def _full(ctx, C, anim, ph, expr, mouth):
    p = pose(anim, ph, "slash")
    bob = p["bob"]
    dying = anim in ("die", "dead")
    if dying:
        k = min(1.0, abs(p["rot"]) / 95.0)
        _ell(ctx, -10 + 30 * k, 1, 40 + 24 * k, 6 + 2 * k, (0, 0, 0), a=0.38)
    else:
        _ell(ctx, 28, 2, 54, 8, (0, 0, 0), a=0.18)
        _ell(ctx, 12, 1, 40, 6, (0, 0, 0), a=0.38)
        _banner(ctx, C, ph)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - bob)
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    pants = shade(C["cloth"], 0.6)

    hB, aB = _limb(ctx, sh, p["armB"], shade(C["cloth"], 0.75))
    if not dying:
        _sword(ctx, hB, aB, C)
    _leg(ctx, hip, p["legB"], shade(pants, 0.8))

    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _lit(ctx, torso, C["cloth"])
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _lit(ctx, vest, C["armor"], lw=1.5)
    for i in range(1, 3):
        t = i / 3
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1, shade(C["armor"], 0.55), outline=False)
    _seg(ctx, mix(vest[0], vest[1], 0.5), mix(vest[3], vest[2], 0.5), 1.5, C["trim"], outline=False)
    for t in (0.25, 0.75):
        q = mix(vest[3], vest[2], t)
        _circle(ctx, q[0], q[1] + 4, 1.1, C["trim"], outline=False)
    _poly(ctx, [(sh[0] + 4 * n[0], sh[1] + 9 * n[1]), (sh[0] + 9 * n[0], sh[1] + 9 * n[1]),
                (hip[0] + 11 * n[0], hip[1] + 11 * n[1]), (hip[0] + 3 * n[0], hip[1] + 11 * n[1])],
          shade(C["cloth"], 0.38), outline=False)
    _lit(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
               (hip[0] - 15, hip[1] + 16)], shade(C["cloth"], 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3.2, C["belt"], outline=False)
    if not dying:   # dải thắt lưng bay theo nhịp bước
        sw = 4 * math.sin(TAU * ph) + lean * 0.4
        _poly(ctx, [(hip[0] - 10, hip[1]), (hip[0] - 5, hip[1] + 1), (hip[0] - 13 - sw, hip[1] + 25),
                    (hip[0] - 18 - sw, hip[1] + 23)], C["belt"], lw=1.2)
    _leg(ctx, hip, p["legF"], pants)

    ctx.save()
    tilt = 0.0 if dying else math.radians(2.5 * math.sin(TAU * ph - 0.8) - lean * 0.15)
    ctx.translate(head[0], head[1] + 6); ctx.rotate(tilt); ctx.translate(-head[0], -head[1] - 6)
    _head(ctx, head[0], head[1], 1.05, C, expr, mouth)
    ctx.restore()

    hF, aF = _limb(ctx, sh, p["armF"], C["cloth"])
    if not dying:
        sx2, sy2 = hF[0] - 2, hF[1] - 30
        _lit(ctx, [(sx2, sy2), (sx2 + 13, sy2 + 2), (sx2 + 13, sy2 + 50), (sx2, sy2 + 52)],
             shade(C["armor"], 0.95), lw=1.5)
        _seg(ctx, (sx2 + 6.5, sy2 + 6), (sx2 + 6.5, sy2 + 46), 1.8, C["trim"], outline=False)
    ctx.restore()


def _bust(ctx, C, ph, expr, mouth):
    bob = 1.2 * math.sin(TAU * ph)
    ctx.translate(0, -bob)
    skin = C["skin"]
    _lit(ctx, [(-50, 60), (-50, 0), (-40, -8), (-16, -14), (16, -14), (40, -8), (50, 0), (50, 60)], C["cloth"])
    _seg(ctx, (-46, 2), (-38, -6), 1.6, mix(C["cloth"], (1, 1, 1), 0.35), outline=False)
    _lit(ctx, [(-34, -4), (-12, -8), (0, 8), (12, -8), (34, -4), (30, 50), (-30, 50)], C["armor"], lw=2)
    _poly(ctx, [(-14, -12), (14, -12), (0, 4)], C["trim"], lw=1.5)
    _seg(ctx, (-40, 36), (40, 36), 6, C["belt"], outline=False)
    for x in (-24, 24):
        _circle(ctx, x, 6, 1.8, C["trim"], lw=1)
    _poly(ctx, [(-9, -20), (9, -20), (10, -8), (-10, -8)], shade(skin, 0.7), lw=1.5)
    _ell(ctx, 0, -22, 9, 2.5, OUTLINE, a=0.22)
    _head(ctx, 0, -46, 2.3, C, expr, mouth)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Phàn Tiếp. view="full": gốc ở chạm đất; view="bust": gốc giữa ngực."""
    C = _colors(kit or {})
    ctx.save()
    if view == "bust":
        _bust(ctx, C, ph % 1.0, expr, mouth)
    else:
        _full(ctx, C, anim, ph % 1.0, expr, mouth)
    ctx.restore()
