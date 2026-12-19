# -*- coding: utf-8 -*-
"""NV077 - Hoàng tử Chiêu Văn (Đại Việt, nhà Lý, 1077). Tướng trẻ, giáp đỏ tươi, cầm kiếm, mũ đồng nón nhọn.
Vẽ cutout bằng cairo. view="full": gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
view="bust": cận cảnh nửa người, gốc ở giữa ngực, đầu cao khoảng 52 đơn vị.
Ánh sáng: nguồn sáng chính từ phía trên bên trái (buổi sớm), mảng tối ở phải dưới, bóng đổ dưới chân."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

TAU = math.tau
META = {"id": "NV077", "ten": "Hoàng tử Chiêu Văn", "phe": "Đại Việt (Lý)",
        "vai_tro": "Tướng", "height": 1.0}

_ARMOR = hex2rgb("#C0392B")          # giáp đỏ tươi (series bible)
ARMOR_RED = _ARMOR
_HAIR = (0.08, 0.06, 0.05)
_LIP = (0.55, 0.25, 0.20)
_DARK_MOUTH = (0.22, 0.08, 0.06)
_TEETH = (0.96, 0.94, 0.88)
_IRON = (0.78, 0.78, 0.80)
_WOOD = (0.36, 0.22, 0.12)
_LIGHT = (1.0, 0.92, 0.80)           # màu ánh sáng buổi sớm

# bi/bo = độ lệch lông mày trong/ngoài (y dương = xuống), eye = độ mở mắt, curve = khóe miệng (+ cười)
EXPR = {
    "neutral":    dict(bi=0.0,  bo=0.0,  eye=1.0,  curve=0.0),
    "angry":      dict(bi=1.8,  bo=-0.8, eye=0.75, curve=-0.8),
    "determined": dict(bi=1.0,  bo=-0.3, eye=0.85, curve=0.0),
    "sad":        dict(bi=-1.8, bo=0.5,  eye=0.95, curve=-1.2),
    "shout":      dict(bi=-1.4, bo=-1.4, eye=1.35, curve=0.0),
    "smile":      dict(bi=-0.4, bo=-0.4, eye=0.45, curve=1.2),
    "fear":       dict(bi=-2.2, bo=-1.2, eye=1.4,  curve=-0.5),
}
AUTO_MOUTH = {"neutral": "X", "angry": "E", "determined": "X", "sad": "X",
              "shout": "A", "smile": "I", "fear": "O"}


def _col(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _col(ctx, rgb); ctx.fill()


def _colors(kit):
    return dict(
        cloth=hex2rgb(kit.get("mau_ao", "#C62828")),
        gold=hex2rgb(kit.get("mau_vien", "#FFD600")),
        skin=hex2rgb(kit.get("mau_da", "#C68E5A")),
        bronze=hex2rgb(kit.get("mau_giap", "#8D6E63")),
    )


# ---------------------------------------------------------------- khẩu hình (to hơn, đọc được ở cỡ nhỏ)
def _mouth(ctx, kind, curve, sk):
    mx, my = 5.4, 4.4
    if kind == "A":      # a, ă, â: há to
        _ell(ctx, mx, my, 2.6, 3.0, _DARK_MOUTH)
        _ell(ctx, mx, my + 1.8, 1.8, 0.7, (0.82, 0.45, 0.40))
    elif kind == "E":    # e, ê: mở ngang
        _ell(ctx, mx, my, 3.2, 1.6, _DARK_MOUTH)
        _poly(ctx, [(mx - 2.2, my - 0.2), (mx + 2.2, my - 0.2), (mx + 2.2, my + 0.5), (mx - 2.2, my + 0.5)],
              _TEETH, outline=False)
    elif kind == "I":    # i, y: cười hẹp, khóe kéo lên
        _ell(ctx, mx, my, 3.0, 0.8, _DARK_MOUTH)
        _seg(ctx, (mx - 3.0, my - 0.5), (mx - 3.6, my - 1.5), 0.8, _DARK_MOUTH, outline=False)
        _seg(ctx, (mx + 3.0, my - 0.5), (mx + 3.6, my - 1.5), 0.8, _DARK_MOUTH, outline=False)
    elif kind == "O":    # o, ô, ơ: tròn
        _ell(ctx, mx, my, 2.1, 2.4, _LIP)
        _ell(ctx, mx, my, 1.4, 1.7, _DARK_MOUTH)
    elif kind == "U":    # u, ư: môi chu ra
        _ell(ctx, mx + 0.8, my, 1.6, 1.4, _LIP)
        _ell(ctx, mx + 1.0, my, 0.9, 0.8, _DARK_MOUTH)
    elif kind == "F":    # ph, v: răng trên chạm môi dưới
        _ell(ctx, mx, my + 0.9, 2.4, 1.0, _LIP)
        _poly(ctx, [(mx - 1.8, my - 0.3), (mx + 1.8, my - 0.3), (mx + 1.8, my + 0.6), (mx - 1.8, my + 0.6)],
              _TEETH, outline=False)
    else:                # X: ngậm môi (m, b, p)
        ctx.move_to(mx - 2.6, my - 0.9 * curve)
        ctx.curve_to(mx - 0.8, my + 0.8, mx + 0.8, my + 0.8, mx + 2.6, my - 0.9 * curve)
        _col(ctx, (0.30, 0.12, 0.10)); ctx.set_line_width(0.9); ctx.stroke()


# ---------------------------------------------------------------- khuôn mặt (đầu r=10 cục bộ)
def _face(ctx, cx, cy, k, c, expr, mouth, lw):
    e = EXPR.get(expr, EXPR["neutral"])
    sk = c["skin"]
    ctx.save(); ctx.translate(cx, cy); ctx.scale(k, k)
    # tóc: lớp tóc đen ôm đỉnh/gáy, búi nhỏ tại gáy (không còn quả cầu tách rời)
    _circle(ctx, -0.6, -0.6, 10.3, _HAIR, outline=False)
    _circle(ctx, -8.8, 3.0, 3.2, _HAIR, outline=True, lw=lw * 0.6)     # búi tóc gáy
    # mặt: bóng phải, sáng trái trên
    _circle(ctx, 0.5, 0.6, 9.0, shade(sk, 0.82), outline=False)
    _circle(ctx, -0.6, -0.2, 8.6, sk, outline=False)
    _ell(ctx, -6.4, -2.6, 2.4, 1.2, mix(sk, _LIGHT, 0.35))             # sáng trên gò má trái
    ctx.arc(0, 0, 10, 0, TAU); _col(ctx, OUTLINE); ctx.set_line_width(lw); ctx.stroke()
    _ell(ctx, -1.6, 1.8, 2.0, 2.5, shade(sk, 0.85))                    # tai
    _seg(ctx, (-7.8, -4.5), (-8.6, 0.5), 1.8, _HAIR, outline=False)    # tóc mai trái
    _seg(ctx, (-1.2, -6.8), (-2.2, -3.6), 1.0, _HAIR, outline=False)   # chân tóc dưới mũ
    # mắt: lòng trắng, đồng tử, mí trên
    for ex, ey in ((1.6, -1.4), (4.6, -1.6)):
        if e["eye"] < 0.6:  # nheo khi cười
            _seg(ctx, (ex - 1.1, ey + 0.2), (ex + 1.1, ey - 0.5), 0.55, _HAIR, outline=False)
        else:
            _ell(ctx, ex, ey, 1.2, 1.2 * e["eye"], (0.97, 0.95, 0.90))
            _circle(ctx, ex + 0.4, ey + 0.1, 0.75, _HAIR, outline=False)
            _ell(ctx, ex + 0.7, ey - 0.3, 0.25, 0.25, (1, 1, 1))
            _seg(ctx, (ex - 1.3, ey - 0.4), (ex + 1.3, ey - 0.4), 0.45, _HAIR, outline=False)  # mí
    # lông mày đậm, rõ
    _seg(ctx, (0.3, -4.6 + e["bo"]), (2.9, -4.6 + e["bi"]), 1.0, _HAIR, outline=False)
    _seg(ctx, (3.5, -4.6 + e["bi"]), (6.2, -4.6 + e["bo"]), 1.0, _HAIR, outline=False)
    # mũi: sống mũi và cánh mũi
    _seg(ctx, (5.8, -1.6), (7.6, 1.3), 0.6, shade(sk, 0.68), outline=False)
    _seg(ctx, (6.2, 1.6), (7.4, 1.6), 0.5, shade(sk, 0.6), outline=False)
    _mouth(ctx, mouth, e["curve"], sk)
    # tua đỏ: dải vải thuôn từ đỉnh mũ buông xuống phía sau
    _poly(ctx, [(2.5, -23.5), (-4.5, -29.0), (-12.5, -28.5), (-14.5, -25.0), (-8.0, -25.0), (-1.5, -21.5)],
          ARMOR_RED, lw=lw * 0.7)
    _circle(ctx, -13.8, -26.8, 1.2, c["gold"], outline=False)
    # mũ đồng nón nhọn + mảng sáng trái, bóng phải
    _poly(ctx, [(-11, -6), (11, -6), (2.5, -24)], c["bronze"], lw=lw)
    _poly(ctx, [(-10.5, -6.5), (-5.5, -6.5), (0.2, -22.5), (-2.2, -22.5)], mix(c["bronze"], _LIGHT, 0.32), outline=False)
    _poly(ctx, [(4.5, -6.5), (11, -6), (2.5, -24), (3.5, -15)], shade(c["bronze"], 0.7), outline=False)
    _poly(ctx, [(-11, -6), (11, -6), (6, -11), (-6, -11)], shade(c["bronze"], 1.15), outline=False)
    _seg(ctx, (-11.5, -6.5), (10.5, -6.5), 1.4, c["gold"], outline=False)
    ctx.restore()


# ---------------------------------------------------------------- kiếm
def _sword(ctx, hand, ang, c, flash=0.0):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    b0 = (hand[0] + d[0] * 6, hand[1] + d[1] * 6)
    tip = (hand[0] + d[0] * 52, hand[1] + d[1] * 52)
    if flash > 0:   # vệt chém cong mờ
        ctx.save(); ctx.translate(hand[0] + d[0] * 30, hand[1] + d[1] * 30)
        ctx.rotate(a); ctx.scale(28, 5); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _col(ctx, (1, 0.95, 0.75), 0.55); ctx.fill()
    _seg(ctx, (hand[0] - n[0] * 5, hand[1] - n[1] * 5), (hand[0] + n[0] * 5, hand[1] + n[1] * 5), 2.0, c["gold"])
    _seg(ctx, hand, b0, 3.0, _WOOD)
    _poly(ctx, [(b0[0] + n[0] * 2.4, b0[1] + n[1] * 2.4), tip, (b0[0] - n[0] * 2.4, b0[1] - n[1] * 2.4)],
          _IRON, lw=0.9)
    _seg(ctx, (b0[0] + n[0] * 0.8, b0[1] + n[1] * 0.8), (tip[0] + n[0] * 0.8, tip[1] + n[1] * 0.8), 0.6,
         (1, 1, 1), outline=False)     # sống kiếm phản quang


# ---------------------------------------------------------------- toàn thân
def _full(ctx, c, anim, ph, expr, mouth):
    ctx.save(); ctx.translate(4, 0); ctx.scale(55, 7); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _col(ctx, (0, 0, 0), 0.28); ctx.fill()

    p = pose(anim, ph, "slash")
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    bob, lean = p["bob"], p["lean"]
    hip = (0, -50 - bob) if not p["sit"] else (0, -28)
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    swing = anim == "attack"
    pants = shade(c["cloth"], 0.6)
    far_arm_col = shade(_ARMOR, 0.8)
    robe = shade(c["cloth"], 0.55)

    def leg(lg, col):
        k = _pt(hip, lg[0], 27)
        f = _pt(k, lg[0] - lg[1], 26)
        _seg(ctx, hip, k, 11, col); _seg(ctx, k, f, 10, col)
        _poly(ctx, [(f[0] - 4, f[1] - 3.5), (f[0] + 10, f[1] - 2.5), (f[0] + 10, f[1] + 3.5), (f[0] - 4, f[1] + 3.5)],
              (0.12, 0.08, 0.06), lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 17)
        h = _pt(e, a[0] + a[1], 17)
        _seg(ctx, sh, e, 9, col); _seg(ctx, e, h, 8, col)
        _circle(ctx, h[0], h[1], 3.6, c["skin"], lw=1)
        return h, a[0] + a[1]

    leg(p["legB"], shade(pants, 0.85))
    hB, aB = arm(p["armB"], far_arm_col)
    if swing:
        # cung chém: lưỡi kiếm quét mạnh hơn ở khung giữa
        _sword(ctx, hB, aB, c, flash=1.0 if 0.2 < ph < 0.45 else 0.0)

    nx, ny = math.cos(math.radians(lean)), math.sin(math.radians(lean))
    torso = [(hip[0] - 12 * nx, hip[1] - 12 * ny), (hip[0] + 12 * nx, hip[1] + 12 * ny),
             (sh[0] + 10 * nx, sh[1] + 10 * ny), (sh[0] - 10 * nx, sh[1] - 10 * ny)]
    _poly(ctx, torso, robe, lw=1.5)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 11 * nx - 4 * ny, mid[1] - 11 * ny + 4 * nx),
            (mid[0] + 11 * nx - 4 * ny, mid[1] + 11 * ny + 4 * nx),
            (sh[0] + 10 * nx + 2 * ny, sh[1] + 10 * ny), (sh[0] - 10 * nx, sh[1] - 10 * ny)]
    _poly(ctx, vest, _ARMOR, lw=1.5)
    for i in (1, 2):
        t = i / 3
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1, shade(_ARMOR, 0.6), outline=False)
    # sáng rìa trái trên yếm giáp (nguồn sáng trái trên)
    _seg(ctx, mix(vest[0], vest[3], 0.15), mix(vest[0], vest[3], 0.85), 2.0,
         mix(_ARMOR, _LIGHT, 0.30), outline=False)
    _seg(ctx, (hip[0] - 1, hip[1] - 1), (sh[0] - 1, sh[1] - 1), 1.2, c["gold"], outline=False)
    _poly(ctx, [(hip[0] - 13, hip[1] - 2), (hip[0] + 13, hip[1] - 2),
                (hip[0] + 16, hip[1] + 17), (hip[0] - 16, hip[1] + 17)], shade(_ARMOR, 0.9), lw=1.5)
    _poly(ctx, [(hip[0] - 13, hip[1] - 2), (hip[0] - 6, hip[1] - 2), (hip[0] - 9, hip[1] + 16), (hip[0] - 16, hip[1] + 17)],
          mix(_ARMOR, _LIGHT, 0.22), outline=False)
    _seg(ctx, (hip[0] - 14, hip[1] - 1), (hip[0] + 14, hip[1] - 1), 3, c["gold"], outline=False)
    _seg(ctx, (hip[0] - 15, hip[1] + 16), (hip[0] + 15, hip[1] + 16), 2, c["gold"], outline=False)

    leg(p["legF"], pants)
    _face(ctx, head[0], head[1], 1.0, c, expr, mouth, lw=2.0)

    hF, aF = arm(p["armF"], _ARMOR)
    if not swing:
        _sword(ctx, hF, aF, c)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh nửa người
def _bust(ctx, c, ph, expr, mouth):
    bob = 1.0 * math.sin(TAU * ph)
    robe = shade(c["cloth"], 0.55)
    _poly(ctx, [(-9, -38 + bob), (9, -38 + bob), (10, -26 + bob), (-10, -26 + bob)], c["skin"], lw=2.0)
    _poly(ctx, [(-16, -30 + bob), (16, -30 + bob), (10, -16 + bob), (-10, -16 + bob)], robe, lw=2.0)
    _poly(ctx, [(-16, -30 + bob), (16, -30 + bob), (50, -16 + bob), (54, 60), (-54, 60), (-50, -16 + bob)],
          _ARMOR, lw=2.5)
    _poly(ctx, [(6, -14 + bob), (50, -14 + bob), (54, 60), (10, 60)], shade(_ARMOR, 0.78), outline=False)
    _poly(ctx, [(-50, -14 + bob), (-30, -14 + bob), (-26, 60), (-46, 60)],
          mix(_ARMOR, _LIGHT, 0.2), outline=False)           # sáng rìa trái
    for y in (2, 16, 30, 44):
        _seg(ctx, (-48, y + bob), (48, y + bob), 1.4, shade(_ARMOR, 0.6), outline=False)
    _seg(ctx, (0, -18 + bob), (0, 60), 2.0, c["gold"], outline=False)
    _poly(ctx, [(-16, -30 + bob), (16, -30 + bob), (12, -24 + bob), (-12, -24 + bob)], c["gold"], lw=1.5)
    for sx in (-44, 44):
        _circle(ctx, sx, -16 + bob, 15, _ARMOR, lw=2.5)
        _circle(ctx, sx + (-3 if sx < 0 else 2), -20 + bob, 10.5, mix(_ARMOR, _LIGHT, 0.25), outline=False)
        _circle(ctx, sx, -16 + bob, 6, c["gold"], outline=False)
    _face(ctx, 0, -62 + bob, 2.6, c, expr, mouth, lw=2.0 / 2.6)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="auto"):
    """view="full": toàn thân, gốc tại điểm chạm đất. anim: idle|walk|run|attack|die|dead.
       view="bust": cận cảnh nửa người, gốc giữa ngực.
       expr: neutral|angry|determined|sad|shout|smile|fear.
       mouth: auto (theo expr) | X (m,b,p) | A (a,ă,â) | E (e,ê) | I (i,y) | O (o,ô,ơ) | U (u,ư) | F (ph,v)."""
    c = _colors(kit)
    if mouth == "auto":
        mouth = AUTO_MOUTH.get(expr, "X")
    ctx.save()
    try:
        if view == "bust":
            _bust(ctx, c, ph % 1.0, expr, mouth)
        else:
            _full(ctx, c, anim, ph % 1.0, expr, mouth)
    finally:
        ctx.restore()
