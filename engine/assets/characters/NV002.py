# -*- coding: utf-8 -*-
"""NV002 - Cao Lỗ, tướng và người chế nỏ liên châu (Âu Lạc, khoảng 208–179 TCN).
Vẽ kiểu cắt giấy 2D bằng cairo. Gốc (0,0) là điểm chạm đất, mặt quay sang phải.
Nguồn sáng: từ trên trái. Mặt tối nằm phía phải và dưới.
Chỉ dùng math và engine.rig; không đọc file, không mạng, không random toàn cục."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV002", "ten": "Cao Lỗ", "height": 1.0}

TAU = math.tau
CHAR_RGB = hex2rgb("#8B5A2B")
WOOD = (0.45, 0.30, 0.15)
BRONZE = (0.66, 0.52, 0.24)
IRON = (0.74, 0.74, 0.77)
DARK = (0.18, 0.07, 0.05)
HAIR = (0.10, 0.07, 0.05)
TEETH = (0.96, 0.94, 0.90)
EXPRS = ("neutral", "angry", "determined", "sad", "shout", "smile", "fear")
MOUTHS = ("X", "A", "E", "I", "O", "U", "F")
FEAT = 1.35
BROW_TABLE = {
    "neutral": ((1.0, -4.6), (5.4, -4.8), 1.6),
    "angry": ((1.0, -3.0), (5.6, -6.0), 2.0),
    "determined": ((1.0, -5.0), (5.4, -5.0), 2.0),
    "sad": ((1.0, -6.0), (5.4, -4.0), 1.6),
    "shout": ((1.0, -6.8), (5.4, -6.8), 1.7),
    "smile": ((1.0, -5.0), (5.4, -5.6), 1.5),
    "fear": ((1.0, -7.0), (5.4, -6.2), 1.5),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    ctx.fill()


def _brow(ctx, expr):
    a, b, w = BROW_TABLE.get(expr, BROW_TABLE["neutral"])
    _seg(ctx, a, b, w, HAIR, outline=False)


def _eye(ctx, x, y, expr):
    if expr == "smile":
        ctx.arc(x, y + 0.5, 1.6, math.pi, TAU)
        ctx.set_line_width(1.2)
        _c(ctx, DARK)
        ctx.stroke()
        return
    if expr == "determined":
        _seg(ctx, (x - 1.6, y), (x + 1.6, y), 1.5, DARK, outline=False)
        return
    r = {"fear": 1.9, "shout": 1.6}.get(expr, 1.35)
    _circle(ctx, x, y, r, DARK, outline=False)
    _circle(ctx, x + 0.5, y - 0.5, 0.45, (1, 1, 1), outline=False)
    if expr == "sad":
        _seg(ctx, (x - 1.8, y - 1.7), (x + 1.6, y - 0.7), 1.2, DARK, outline=False)
    elif expr == "angry":
        _seg(ctx, (x - 1.8, y - 1.9), (x + 1.8, y - 1.0), 1.3, DARK, outline=False)


def _mouth(ctx, mouth, expr, lip):
    """Khẩu hình tiếng Việt; biểu cảm chỉ chỉnh khi ngậm (X)."""
    mx, my = 5.0, 4.0
    if mouth == "X" and expr in ("shout", "fear"):
        mouth = "A"
    if mouth == "X":
        if expr == "smile":
            ctx.arc(mx + 0.5, my - 1.6, 2.4, 0.25 * math.pi, 0.75 * math.pi)
            ctx.set_line_width(1.2); _c(ctx, DARK); ctx.stroke()
        elif expr == "sad":
            ctx.arc(mx + 0.5, my + 2.2, 2.4, 1.25 * math.pi, 1.75 * math.pi)
            ctx.set_line_width(1.2); _c(ctx, DARK); ctx.stroke()
        else:  # m, b, p: môi khép, có đường môi trên
            _seg(ctx, (mx - 2.0, my), (mx + 2.0, my), 1.5, DARK, outline=False)
            _seg(ctx, (mx - 1.6, my - 1.4), (mx + 1.6, my - 1.4), 0.8, lip, outline=False)
        return
    if mouth == "A":
        _ell(ctx, mx, my, 2.1, 3.0, DARK)
        _ell(ctx, mx, my + 1.5, 1.3, 0.9, (0.6, 0.2, 0.2))
    elif mouth == "E":
        _ell(ctx, mx, my, 2.9, 1.8, DARK)
        _seg(ctx, (mx - 2.4, my - 0.9), (mx + 2.4, my - 0.9), 0.9, TEETH, outline=False)
    elif mouth == "I":
        _ell(ctx, mx, my, 3.2, 1.0, DARK)
        _seg(ctx, (mx - 2.8, my - 1.0), (mx + 2.8, my - 1.0), 1.2, TEETH, outline=False)
    elif mouth == "O":
        _ell(ctx, mx, my, 2.3, 2.9, lip)
        _ell(ctx, mx, my, 1.4, 2.1, DARK)
    elif mouth == "U":
        _ell(ctx, mx + 0.8, my, 1.9, 1.9, lip)
        _ell(ctx, mx + 0.8, my, 1.0, 1.0, DARK)
    elif mouth == "F":
        _poly(ctx, [(mx - 1.4, my - 1.7), (mx + 2.8, my - 1.7), (mx + 2.8, my - 0.5), (mx - 1.4, my - 0.5)],
              TEETH, outline=False)
        _seg(ctx, (mx - 1.2, my + 0.2), (mx + 2.6, my + 0.4), 1.6, lip, outline=False)


def _head(ctx, pal, expr, mouth, trim):
    """Đầu quanh (0,0), bán kính 9.5, mặt quay phải."""
    skin, skin_dk, lip = pal["skin"], pal["skin_dk"], pal["lip"]
    _circle(ctx, -4.5, -9.5, 4.2, HAIR, outline=False)            # búi tóc
    _circle(ctx, 0, 0, 9.5, skin)
    _ell(ctx, -1.0, 1.2, 1.8, 2.6, skin_dk)                       # tai
    _poly(ctx, [(-9.4, -0.5), (-7.4, -8.8), (0.5, -10.2), (6.2, -6.4), (3.4, -4.8),
                (-1.8, -6.4), (-6.6, -2.6)], HAIR, lw=1.0)         # tóc trước trán
    _poly(ctx, [(-9.6, -6.6), (9.6, -7.8), (9.2, -4.8), (-9.6, -3.6)], trim, lw=1.2)   # băng đầu
    # lông chim: dải lông dài, thon dần, cong về sau
    feather = mix(trim, (1, 1, 1), 0.25)
    for i, a in enumerate((-28, -10, 8)):
        b = (-4.0 + i * 2.4, -7.0)
        tip = _pt(b, 180 + a, 15 + i * 2)
        _poly(ctx, [b, (b[0] + 1.6, b[1] - 1), tip, (b[0] - 0.4, b[1] + 1.4)], feather, lw=0.8)
    _poly(ctx, [(4.0, -4.0), (9.4, -1.0), (9.0, 6.0), (5.0, 8.0), (4.0, 2.0)], skin_dk, outline=False)  # mặt tối
    _seg(ctx, (2.0, -3.0), (2.4, 0.6), 0.9, lip, outline=False)  # sống mũi sáng
    ctx.save(); ctx.translate(3.2, -1.6); ctx.scale(FEAT, FEAT); ctx.translate(-3.2, 1.6)
    _eye(ctx, 3.2, -1.6, expr)
    ctx.restore()
    _circle(ctx, -1.2, -1.6, 1.0, DARK, outline=False)            # mắt xa
    _brow(ctx, expr) if False else None
    ctx.save(); ctx.translate(3.2, -4.8)
    _brow(ctx, expr)
    ctx.restore()
    _poly(ctx, [(5.4, -0.8), (7.2, 2.0), (5.8, 2.6)], skin_dk, lw=0.8)   # mũi
    _circle(ctx, 6.6, 2.4, 0.6, DARK, outline=False)
    _ell(ctx, 2.6, 2.8, 1.8, 1.1, (0.85, 0.45, 0.35), 0.35)       # má hồng
    ctx.save(); ctx.translate(5.0, 4.0); ctx.scale(FEAT, FEAT); ctx.translate(-5.0, -4.0)
    _mouth(ctx, mouth, expr, lip)
    ctx.restore()


def _nho(ctx, grip, ang, flash, ph):
    """Nỏ liên châu: báng, hộp tên, cung hai đầu, dây cung."""
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    back = (grip[0] - d[0] * 18, grip[1] - d[1] * 18)
    tip = (grip[0] + d[0] * 46, grip[1] + d[1] * 46)
    _seg(ctx, back, tip, 5.0, WOOD)
    box0 = (grip[0] + d[0] * 2, grip[1] + d[1] * 2)
    box1 = (grip[0] + d[0] * 26, grip[1] + d[1] * 26)
    _poly(ctx, [(box0[0] + n[0] * 3, box0[1] + n[1] * 3), (box1[0] + n[0] * 3, box1[1] + n[1] * 3),
                (box1[0] - n[0] * 3, box1[1] - n[1] * 3), (box0[0] - n[0] * 3, box0[1] - n[1] * 3)], WOOD, lw=1.0)
    for i in range(5):
        t = 4 + i * 5
        b = (grip[0] + d[0] * t, grip[1] + d[1] * t)
        _seg(ctx, b, (b[0] + n[0] * 9, b[1] + n[1] * 9), 1.6, IRON, outline=False)
    c = (grip[0] + d[0] * 40, grip[1] + d[1] * 40)
    A = (c[0] + n[0] * 18, c[1] + n[1] * 18)
    B = (c[0] - n[0] * 18, c[1] - n[1] * 18)
    mid = (c[0] + d[0] * 4, c[1] + d[1] * 4)
    _seg(ctx, A, mid, 3.6, WOOD)
    _seg(ctx, B, mid, 3.6, WOOD)
    _circle(ctx, A[0], A[1], 1.8, BRONZE, outline=False)
    _circle(ctx, B[0], B[1], 1.8, BRONZE, outline=False)
    pull = tip if flash > 0 else (c[0] - d[0] * 6, c[1] - d[1] * 6)
    _seg(ctx, A, pull, 1.0, (0.92, 0.9, 0.85), outline=False)
    _seg(ctx, pull, B, 1.0, (0.92, 0.9, 0.85), outline=False)
    if flash > 0:
        _circle(ctx, tip[0] + d[0] * 6, tip[1] + d[1] * 6, 6, (1, 0.85, 0.3), outline=False)
        _circle(ctx, tip[0] + d[0] * 12, tip[1] + d[1] * 12, 3.5, (1, 0.95, 0.7), outline=False)


def _arm(ctx, sh, a, cloth, cloth_dk, skin):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 14)
    _seg(ctx, sh, e, 11, cloth)
    _seg(ctx, e, h, 9.5, cloth)
    _seg(ctx, e, h, 4, cloth_dk, outline=False)
    _circle(ctx, h[0], h[1], 4.2, skin, lw=1.2)
    return h, a[0] + a[1]


def _leg(ctx, hip, lg, skin):
    k = _pt(hip, lg[0], 25)
    f = _pt(k, lg[0] - lg[1], 24)
    _seg(ctx, hip, k, 10, skin)
    _seg(ctx, k, f, 9, skin)
    _poly(ctx, [(f[0] - 4, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 4, f[1] + 3)],
          (0.15, 0.10, 0.07), lw=1)


def _full(ctx, pal, anim, ph, expr, mouth):
    p = pose(anim, ph, "aim")
    bob = p["bob"]
    dying = anim in ("die", "dead")
    cloth, skin, trim = pal["cloth"], pal["skin"], pal["trim"]
    if not dying or p["rot"] > -60:
        ctx.save(); ctx.translate(0, -1); ctx.scale(44, 7); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _c(ctx, DARK, 0.30); ctx.fill()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - bob)
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 13)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    far_cloth = pal["cloth_far"]

    _poly(ctx, [(sh[0] - 5, sh[1] - 3), (sh[0] - 13, sh[1] - 3), (hip[0] - 17, hip[1] + 10), (hip[0] - 10, hip[1] + 12)], CHAR_RGB)
    for i in range(3):
        x = sh[0] - 9 + i * 3
        _seg(ctx, (x, sh[1] - 3), (x - 2, sh[1] - 15 - i), 1.4, IRON, outline=False)
        _seg(ctx, (x - 2, sh[1] - 15 - i), (x - 3, sh[1] - 18 - i), 2.2, trim, outline=False)

    hB, aB = _arm(ctx, sh, p["armB"], far_cloth, pal["cloth_far_dk"], pal["skin_far"])
    _leg(ctx, hip, p["legB"], pal["skin_far"])

    torso = [(hip[0] - 12 * n[0], hip[1] - 12 * n[1] + 8), (hip[0] + 12 * n[0], hip[1] + 12 * n[1] + 8),
             (sh[0] + 11 * n[0], sh[1] + 11 * n[1]), (sh[0] - 11 * n[0], sh[1] - 11 * n[1])]
    _poly(ctx, torso, cloth)
    _poly(ctx, [(sh[0] + 4 * n[0], sh[1] + 4 * n[1]), (sh[0] + 11 * n[0], sh[1] + 11 * n[1]),
                (hip[0] + 12 * n[0], hip[1] + 12 * n[1] + 8), (hip[0] + 5 * n[0], hip[1] + 5 * n[1] + 8)],
          pal["cloth_dk"], outline=False)
    _seg(ctx, (sh[0] - 4 * n[0], sh[1] - 4 * n[1] + 1), (sh[0] + 4 * n[0], sh[1] + 4 * n[1] + 1), 2.2, trim, outline=False)
    _poly(ctx, [(hip[0] - 11, hip[1] + 6), (hip[0] + 11, hip[1] + 6), (hip[0] + 6, hip[1] + 22), (hip[0] - 4, hip[1] + 17)],
          pal["cloth_deep"], lw=1.2)
    _seg(ctx, (hip[0] - 13, hip[1] + 4), (hip[0] + 13, hip[1] + 4), 2.5, trim, outline=False)

    _leg(ctx, hip, p["legF"], skin)
    _seg(ctx, sh, head, 8, skin)
    ctx.save(); ctx.translate(*head)
    _head(ctx, pal, expr, mouth, trim)
    ctx.restore()

    hF, aF = _arm(ctx, sh, p["armF"], cloth, pal["cloth_dk"], skin)
    if not dying:
        _nho(ctx, hF, aF, p["flash"], ph)
    _circle(ctx, hB[0], hB[1], 4.2, pal["skin_far"], lw=1.2)


def _bust(ctx, pal, expr, mouth, ph):
    """Gốc giữa ngực; cận cảnh nửa người."""
    cloth, skin, trim = pal["cloth"], pal["skin"], pal["trim"]
    ctx.translate(0, 0.6 * math.sin(TAU * ph))
    ctx.save(); ctx.translate(0, 42); ctx.scale(30, 4); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, DARK, 0.28); ctx.fill()
    _poly(ctx, [(-12, -14), (-18, -14), (-22, 4), (-16, 4)], CHAR_RGB)
    for i in range(2):
        _seg(ctx, (-14 + i * 3, -14), (-16 + i * 3, -26 - i * 2), 1.4, IRON, outline=False)
        _seg(ctx, (-16 + i * 3, -26 - i * 2), (-17 + i * 3, -29 - i * 2), 2.2, trim, outline=False)
    _poly(ctx, [(-5, -16), (5, -16), (6, -6), (-6, -6)], skin, lw=1.2)            # cổ
    _poly(ctx, [(-20, -8), (20, -8), (24, 40), (-24, 40)], cloth, lw=2)           # thân áo
    _poly(ctx, [(-20, -8), (-8, -8), (-10, 40), (-24, 40)], mix(cloth, (1, 1, 1), 0.12), outline=False)
    _poly(ctx, [(8, -6), (20, -6), (24, 40), (12, 40)], pal["cloth_dk"], outline=False)
    _poly(ctx, [(-6, -8), (6, -8), (0, 6)], pal["cloth_deep"], lw=1.0)           # cổ áo chữ V
    _seg(ctx, (-20, -6), (20, -6), 2.5, trim, outline=False)
    _seg(ctx, (-22, 26), (22, 26), 3.2, trim, outline=False)
    # tay phải: vai, khuỷu, cẳng tay bằng đoạn có viền (không dùng đa giác méo)
    _seg(ctx, (16, 0), (30, 16), 11, cloth)
    _seg(ctx, (30, 16), (31, 30), 9.5, cloth)
    _seg(ctx, (30, 16), (31, 30), 3.5, pal["cloth_dk"], outline=False)
    _circle(ctx, 31, 31, 5.5, skin, lw=1.8)
    ctx.save(); ctx.translate(0, -24)
    _head(ctx, pal, expr, mouth, trim)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc chạm đất. view="bust": cận cảnh nửa người, gốc giữa ngực.
    anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
    expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    if expr not in EXPRS:
        expr = "neutral"
    if mouth not in MOUTHS:
        mouth = "X"
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    cloth = hex2rgb(kit.get("mau_ao", "#8D6E63"))
    trim = hex2rgb(kit.get("mau_vien", "#FFB300"))
    # cache toàn bộ biến thể màu một lần cho mỗi lần vẽ
    pal = {
        "skin": skin, "skin_dk": shade(skin, 0.82), "lip": shade(skin, 0.7),
        "skin_far": shade(skin, 0.75), "cloth": cloth, "cloth_dk": shade(cloth, 0.72),
        "cloth_deep": shade(cloth, 0.6), "cloth_far": shade(cloth, 0.7),
        "cloth_far_dk": shade(cloth, 0.55), "trim": trim,
    }
    ph = ph % 1.0
    ctx.save()
    try:
        if view == "bust":
            ctx.scale(3.0, 3.0)
            _bust(ctx, pal, expr, mouth, ph)
        else:
            _full(ctx, pal, anim, ph, expr, mouth)
    finally:
        ctx.restore()
