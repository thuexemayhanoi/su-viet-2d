# -*- coding: utf-8 -*-
"""NV014 - Lưu Long, phó tướng Đông Hán (năm 40–41).
Giáp vảy đen, áo đỏ trong, mũ trụ Hán có quai má, cầm kích.
Vẽ bằng cairo theo kiểu cắt giấy, nguồn sáng chính từ trên-trái.
Chỉ dùng math, cairo và engine.rig (tiện ích + pose)."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV014", "ten": "Lưu Long", "height": 1.0, "mau": "#1c1a18"}

TAU = math.tau
BOOT = (0.12, 0.09, 0.07)
IRON = (0.74, 0.74, 0.77)
WOOD = (0.38, 0.24, 0.12)
INK_BROW = (0.10, 0.06, 0.05)
LIP = (0.42, 0.20, 0.16)
MOUTH_IN = (0.16, 0.04, 0.03)
TEETH = (0.95, 0.93, 0.88)
WHITE = (0.96, 0.94, 0.90)
EXPRS = ("neutral", "angry", "determined", "sad", "shout", "smile", "fear")
VISEMES = ("X", "A", "E", "I", "O", "U", "F")


# ---------------------------------------------------------------- tiện ích
def _rgb(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _path(ctx, q):
    ctx.move_to(*q[0])
    for x in q[1:]:
        ctx.line_to(*x)
    ctx.close_path()


def _lit(ctx, pts, c, lw=2.0, dx=-3.0, dy=-2.0, dark=0.45):
    """Đa giác có bóng đổ: nguồn sáng trên-trái, phần cạnh phải/dưới tối hơn."""
    _path(ctx, pts)
    _rgb(ctx, c)
    ctx.fill_preserve()
    ctx.save()
    ctx.clip()
    ctx.rectangle(-500, -500, 1000, 1000)
    _path(ctx, [(x + dx, y + dy) for x, y in pts])
    ctx.set_fill_rule(1)  # EVEN_ODD: chỉ vùng viền tối còn lại
    _rgb(ctx, shade(c, dark), 0.85)
    ctx.fill()
    ctx.restore()
    _path(ctx, pts)
    ctx.set_line_width(lw)
    _rgb(ctx, OUTLINE)
    ctx.stroke()


def _limb(ctx, p, q, w, c):
    """Chi nối hai điểm: thân tối, vệt sáng mỏng ở mép hướng nguồn sáng."""
    _seg(ctx, p, q, w, c)
    dx, dy = q[0] - p[0], q[1] - p[1]
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L * w * 0.22, dx / L * w * 0.22
    if nx - ny > 0:
        nx, ny = -nx, -ny
    _seg(ctx, (p[0] + nx - 0.5, p[1] + ny - 0.5), (q[0] + nx - 0.5, q[1] + ny - 0.5),
         max(0.6, w * 0.22), shade(c, 1.35), outline=False)


def _ell(ctx, cx, cy, rx, ry, c, outline=False, lw=0.4):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _rgb(ctx, c)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _rgb(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _shadow(ctx, cx, cy, rx, ry):
    """Bóng đổ dưới chân: lớp ngoài nhạt, lõi đậm, lệch về phải (ngược nguồn sáng)."""
    _ell(ctx, cx + rx * 0.15, cy, rx, ry, (0, 0, 0))
    _rgb(ctx, (0, 0, 0), 0.22)
    ctx.fill()
    _ell(ctx, cx + rx * 0.10, cy, rx * 0.6, ry * 0.6, (0, 0, 0))
    _rgb(ctx, (0, 0, 0), 0.30)
    ctx.fill()


def _circ_pts(r, cx=0.0, cy=0.0, n=18):
    return [(cx + r * math.cos(TAU * i / n), cy + r * math.sin(TAU * i / n)) for i in range(n)]


def _pal(kit):
    def g(key, default):
        return hex2rgb(kit.get(key) or default)
    return {
        "ao": g("mau_ao", "#212121"),
        "giap": g("mau_giap", "#424242"),
        "vien": g("mau_vien", "#D32F2F"),
        "da": g("mau_da", "#D9B38C"),
        "lac": g("mau_lac", META["mau"]),
        "chu": kit.get("chu_tren_co") or "",
    }


def _pexpr(expr):
    return expr if expr in EXPRS else "neutral"


# ---------------------------------------------------------------- khuôn mặt
# Hệ tọa độ cục bộ: tâm đầu = (0,0), bán kính đầu 9.5, mặt hướng sang phải.
_BROW = {
    "angry": [((1.0, -3.6), (4.0, -2.6)), ((4.2, -2.6), (7.0, -1.6))],
    "sad": [((1.0, -2.4), (4.0, -3.2)), ((4.2, -3.0), (7.0, -4.4))],
    "fear": [((1.0, -4.2), (4.0, -4.0)), ((4.2, -4.0), (7.0, -4.4))],
    "shout": [((1.0, -4.0), (4.0, -4.6)), ((4.2, -4.6), (7.0, -4.0))],
    "determined": [((1.0, -2.8), (4.0, -2.8)), ((4.2, -2.8), (7.0, -2.8))],
    "smile": [((1.0, -3.4), (4.0, -3.7)), ((4.2, -3.7), (7.0, -3.4))],
}
_BROW_W = {"fear": 0.9, "shout": 1.2, "determined": 1.4, "angry": 1.3}


def _brows(ctx, expr):
    for a, b in _BROW.get(expr, [((1.0, -3.2), (4.0, -3.2)), ((4.2, -3.2), (7.0, -3.2))]):
        _seg(ctx, a, b, _BROW_W.get(expr, 1.0), INK_BROW, outline=False)


def _eyes(ctx, expr):
    for x in (2.4, 5.6):
        if expr == "smile":
            ctx.set_line_width(0.9)
            _rgb(ctx, INK_BROW)
            ctx.arc(x, 0.0, 1.2, math.pi + 0.3, TAU - 0.3)
            ctx.stroke()
            continue
        if expr in ("shout", "fear"):
            # mắt mở to, tròng nhỏ ở giữa, lòng trắng lộ rõ
            _ell(ctx, x, -1.0, 1.5, 1.8, WHITE, True, 0.3)
            _ell(ctx, x, -0.8, 0.6, 0.9, INK_BROW)
            if expr == "fear":
                _seg(ctx, (x - 1.5, -2.8), (x + 1.4, -2.9), 0.4, INK_BROW, outline=False)
        elif expr in ("angry", "determined"):
            _ell(ctx, x, -0.9, 1.2, 0.55, WHITE, True, 0.3)
            _ell(ctx, x, -0.8, 0.65, 0.48, INK_BROW)
            _seg(ctx, (x - 1.4, -1.9), (x + 1.4, -1.2), 0.7, INK_BROW, outline=False)
        elif expr == "sad":
            _ell(ctx, x, -0.9, 1.1, 0.95, WHITE, True, 0.3)
            _ell(ctx, x, -0.6, 0.6, 0.7, INK_BROW)
            _seg(ctx, (x - 1.3, -1.9), (x + 1.3, -2.6), 0.5, shade(INK_BROW, 1.4), outline=False)
        else:
            _ell(ctx, x, -1.0, 1.1, 1.25, WHITE, True, 0.3)
            _ell(ctx, x, -0.9, 0.7, 0.9, INK_BROW)
            _circle(ctx, x - 0.4, -1.3, 0.35, (1, 1, 1), outline=False)


_VIS = {  # viseme -> (rx, ry, dx, dy) cho miệng mở, phóng to để đọc ở cỡ nhỏ
    "A": (2.4, 2.3, 0.0, 0.1), "E": (2.6, 1.5, 0.0, 0.0), "I": (2.9, 0.8, 0.0, 0.0),
    "O": (1.7, 1.9, 0.2, 0.1), "U": (1.3, 1.2, 0.7, 0.0),
}


def _mouth(ctx, v, expr):
    cx, cy = 5.4, 4.4
    if v in _VIS:
        rx, ry, dx, dy = _VIS[v]
        _ell(ctx, cx + dx, cy + dy, rx, ry, LIP, True, 0.35)
        _ell(ctx, cx + dx, cy + dy + 0.05, rx * 0.68, ry * 0.68, MOUTH_IN)
        if v == "I":
            _seg(ctx, (cx - 1.9, cy - 0.3), (cx + 1.9, cy - 0.3), 0.5, TEETH, outline=False)
        if v == "U":  # môi chu ra: viền tối dày hơn
            _ell(ctx, cx + dx, cy + dy, rx + 0.4, ry + 0.4, shade(LIP, 0.7), False)
            _ell(ctx, cx + dx, cy + dy, rx * 0.6, ry * 0.6, MOUTH_IN)
    elif v == "F":
        _ell(ctx, cx, cy + 0.6, 2.0, 0.9, shade(LIP, 1.2), True, 0.35)
        _seg(ctx, (cx - 1.2, cy - 0.5), (cx + 1.4, cy - 0.5), 1.2, TEETH, outline=False)
        _seg(ctx, (cx - 1.2, cy + 0.1), (cx + 1.3, cy + 0.1), 0.45, MOUTH_IN, outline=False)
    else:  # X: ngậm môi (m, b, p) - vạch môi kín, cong theo biểu cảm
        bend = 0.6 if expr == "smile" else (-0.5 if expr == "sad" else 0.0)
        ctx.move_to(cx - 1.8, cy)
        ctx.curve_to(cx - 0.6, cy + bend, cx + 0.6, cy + bend, cx + 1.8, cy)
        ctx.set_line_width(1.2); _rgb(ctx, LIP); ctx.stroke()
        _seg(ctx, (cx - 1.4, cy + 0.6), (cx + 1.4, cy + 0.6), 0.4, shade(LIP, 0.8), outline=False)


def _head(ctx, K, expr, mouth):
    """Vẽ đầu, mặt và mũ trụ Hán trong hệ tọa độ cục bộ (tâm đầu = 0,0)."""
    skin = K["da"]
    # tai ở mép sau đầu, vẽ trước mặt để không thành tròng kính
    _ell(ctx, -8.6, 0.6, 1.9, 2.6, shade(skin, 0.85), True, 0.5)
    _ell(ctx, -8.4, 0.8, 0.9, 1.5, shade(skin, 0.7))
    _lit(ctx, _circ_pts(9.5), skin, lw=1.6)
    _ell(ctx, 4.4, 3.6, 2.4, 1.3, mix(skin, (0.85, 0.45, 0.35), 0.25))  # má hồng nhạt
    _brows(ctx, expr)
    _eyes(ctx, expr)
    _seg(ctx, (6.6, -0.4), (7.6, 2.0), 0.8, shade(skin, 0.8), outline=False)   # sống mũi
    _seg(ctx, (6.3, -0.6), (7.1, 1.6), 0.5, shade(skin, 1.15), outline=False)  # sống mũi sáng
    _seg(ctx, (5.2, 3.0), (8.0, 2.9), 0.8, (0.12, 0.10, 0.09), outline=False)  # ria mép mảnh
    _mouth(ctx, mouth, expr)
    # mũ trụ Hán: vòm sơn đen cao, vành trán rõ, sống đỏ, quai má hai bên
    lac = K["lac"]
    _seg(ctx, (-2.0, -12.2), (2.0, -12.4), 1.8, K["vien"], outline=False)
    _lit(ctx, [(-9.8, -6.6), (-7.6, -11.2), (-3.0, -12.8), (2.5, -12.6), (6.6, -10.4),
               (9.4, -6.8), (9.4, -6.0), (-9.8, -6.0)], lac, lw=1.6)
    _seg(ctx, (-6.0, -10.4), (-1.0, -11.6), 0.9, mix(lac, (1, 1, 1), 0.35), outline=False)  # ánh sáng trên vòm
    _lit(ctx, [(-10.0, -6.2), (9.6, -6.2), (9.0, -4.6), (-9.2, -4.6)], shade(lac, 1.6), lw=1.0)
    _lit(ctx, [(-10.8, -5.6), (-8.6, -6.2), (-8.2, 1.2), (-10.8, 2.4)], K["giap"], lw=1.3)
    _lit(ctx, [(-8.2, -4.4), (-7.4, -4.8), (-7.0, 0.2), (-7.8, 0.4)], K["vien"], lw=0.8)


# ---------------------------------------------------------------- kích
def _kich(ctx, hand, ang, atk, K):
    if atk:
        a = math.radians(ang - 8)
        f = (math.sin(a), math.cos(a))
    else:
        L = math.hypot(0.12, 1.0)
        f = (0.12 / L, -1.0 / L)
    n = (-f[1], f[0])
    back = (hand[0] - f[0] * 34, hand[1] - f[1] * 34)
    tip = (hand[0] + f[0] * 72, hand[1] + f[1] * 72)
    _seg(ctx, back, tip, 3.2, WOOD)
    t0 = (hand[0] - f[0] * 26, hand[1] - f[1] * 26)
    _poly(ctx, [(t0[0] + n[0] * 2.5, t0[1] + n[1] * 2.5), (t0[0] - n[0] * 2.5, t0[1] - n[1] * 2.5),
                back], K["vien"], lw=1.0)
    base = (tip[0] - f[0] * 14, tip[1] - f[1] * 14)
    _poly(ctx, [tip, (base[0] + n[0] * 3.5, base[1] + n[1] * 3.5), (base[0] - n[0] * 3.5, base[1] - n[1] * 3.5)],
          IRON, lw=1.2)
    c = (tip[0] - f[0] * 16, tip[1] - f[1] * 16)
    p1 = (c[0] + n[0] * 12 - f[0] * 4, c[1] + n[1] * 12 - f[1] * 4)
    p2 = (c[0] + n[0] * 14 - f[0] * 14, c[1] + n[1] * 14 - f[1] * 14)
    p3 = (c[0] - f[0] * 18 + n[0] * 2, c[1] - f[1] * 18 + n[1] * 2)
    ctx.move_to(*c)
    ctx.curve_to(p1[0], p1[1], p2[0], p2[1], p3[0], p3[1])
    ctx.set_line_width(4.0); _rgb(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(2.0); _rgb(ctx, IRON); ctx.stroke()


# ---------------------------------------------------------------- toàn thân
def _full(ctx, K, anim, ph, expr, mouth):
    attack = "slash" if anim == "attack" else "thrust"
    p = pose(anim, ph, attack)
    atk = anim == "attack"
    _shadow(ctx, 0, 0, 44 if not p["rot"] else 60, 7)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    nrm = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    pants = shade(K["ao"], 1.3)

    def leg(lg, col):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _limb(ctx, hip, k, 9, col)
        _limb(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              BOOT, lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _limb(ctx, sh, e, 7, col)
        _limb(ctx, e, h, 6, col)
        _circle(ctx, h[0], h[1], 3.2, K["da"], lw=1)
        return h

    far = shade(K["giap"], 0.65)
    leg(p["legB"], shade(pants, 0.7))
    arm(p["armB"], far)
    # thân: giáp vảy đen
    torso = [(hip[0] - 11 * nrm[0], hip[1] - 11 * nrm[1]), (hip[0] + 11 * nrm[0], hip[1] + 11 * nrm[1]),
             (sh[0] + 9 * nrm[0], sh[1] + 9 * nrm[1]), (sh[0] - 9 * nrm[0], sh[1] - 9 * nrm[1])]
    _lit(ctx, torso, K["giap"], lw=1.8, dark=0.55)
    _seg(ctx, (hip[0] - 7 * nrm[0] - 4, hip[1] - 7 * nrm[1]), (sh[0] - 6 * nrm[0] - 4, sh[1] - 6 * nrm[1]),
         2.0, shade(K["giap"], 1.55), outline=False)  # vệt sáng mép trái giáp
    for i in range(1, 4):
        t = i / 4
        _seg(ctx, mix(torso[0], torso[3], t), mix(torso[1], torso[2], t), 1.0, shade(K["giap"], 0.5), outline=False)
    _poly(ctx, [(sh[0] - 8, sh[1] - 1), (sh[0] + 8, sh[1] - 1), (sh[0], sh[1] + 8)], K["vien"], lw=1)
    _lit(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
               (hip[0] - 15, hip[1] + 16)], K["ao"], lw=1.5)
    _seg(ctx, (hip[0] - 15, hip[1] + 14), (hip[0] + 15, hip[1] + 14), 2.5, K["vien"], outline=False)
    leg(p["legF"], pants)
    ctx.save()
    ctx.translate(*head)
    _head(ctx, K, expr, mouth)
    ctx.restore()
    hF = arm(p["armF"], K["giap"])
    _kich(ctx, hF, p["armF"][0], atk, K)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, K, ph, expr, mouth):
    bob = 1.0 * math.sin(TAU * ph)
    _poly(ctx, [(-10, -14), (10, -14), (12, -30), (-12, -30)], shade(K["da"], 0.8), lw=1.5)  # cổ
    torso = [(-58, 60), (-56, -6 + bob), (-34, -12 + bob), (0, -14 + bob), (34, -12 + bob), (56, -6 + bob), (58, 60)]
    _lit(ctx, torso, K["giap"], lw=2.2, dark=0.55)
    _seg(ctx, (-46, -2 + bob), (-48, 46), 2.5, shade(K["giap"], 1.55), outline=False)  # vệt sáng
    for y in (8, 24, 40):
        _seg(ctx, (-54, y + bob), (54, y + bob), 1.4, shade(K["giap"], 0.5), outline=False)
    _lit(ctx, [(-60, -6 + bob), (-44, -16 + bob), (-40, 4 + bob), (-58, 10 + bob)], K["giap"], lw=1.8)
    _lit(ctx, [(60, -6 + bob), (44, -16 + bob), (40, 4 + bob), (58, 10 + bob)], K["giap"], lw=1.8, dark=0.6)
    _poly(ctx, [(-16, -14 + bob), (0, -2 + bob), (16, -14 + bob), (12, -16 + bob), (0, -6 + bob), (-12, -16 + bob)],
          K["vien"], lw=1.2)
    ctx.save()
    ctx.translate(0, -44 + bob)
    ctx.scale(2.45, 2.45)
    _head(ctx, K, expr, mouth)
    ctx.restore()


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    K = _pal(kit or {})
    expr = _pexpr(expr)
    mouth = mouth if mouth in VISEMES else "X"
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, K, ph, expr, mouth)
    else:
        if anim not in ("idle", "walk", "run", "attack", "die", "dead"):
            anim = "idle"
        _full(ctx, K, anim, ph, expr, mouth)
    ctx.restore()
