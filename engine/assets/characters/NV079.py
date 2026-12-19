# -*- coding: utf-8 -*-
"""NV079 - Lưu Kỷ, thủ lĩnh miền núi Quảng Nguyên (1075), vẽ bằng cairo theo kiểu cắt giấy.
Ánh sáng: nguồn chính phía trên-trái (buổi sáng), mặt tối đổ về bên phải, bóng đổ lệch sang phải dưới chân.
Đơn vị toàn thân: 100 = 1,8 m, gốc tại điểm chạm đất. Cận cảnh: gốc giữa ngực, đầu cao ~60."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV079", "ten": "Lưu Kỷ", "height": 1.0}

TAU = math.tau
BASE = hex2rgb("#784212")
HAIR = shade(BASE, 0.55)
PANTS = (0.16, 0.17, 0.24)
DARK = (0.10, 0.07, 0.05)
WOOD = (0.42, 0.28, 0.15)
IRON = (0.78, 0.78, 0.80)
LIP = (0.78, 0.40, 0.34)       # môi sáng hơn để đọc trên da và râu
LIP_EDGE = (0.45, 0.16, 0.12)
CAV = (0.20, 0.04, 0.03)
WHITE = (0.97, 0.95, 0.90)
HILITE = (0.99, 0.88, 0.55)

# (y lông mày, độ lệch đầu trong lông mày, độ mở mắt, góc khóe miệng, kiểu mí)
# mi: 1 = mí sụp (giận/quyết tâm), 2 = buồn (nếp nhăn trán), 3 = sợ (mắt mở to, lông mày nhướn)
EXPR = {
    "neutral":    (-0.27, 0.00, 0.080, 0.0, 0),
    "angry":      (-0.30, 0.20, 0.050, -0.9, 1),
    "determined": (-0.30, 0.08, 0.060, -0.2, 1),
    "sad":        (-0.25, -0.20, 0.085, -0.7, 2),
    "shout":      (-0.36, -0.03, 0.125, 0.0, 0),
    "smile":      (-0.29, 0.00, -1.0, 0.9, 0),
    "fear":       (-0.38, -0.16, 0.135, -0.3, 3),
}

MOUTH = {"A": (0.13, 0.15, False), "E": (0.17, 0.09, True), "I": (0.19, 0.05, True),
         "O": (0.09, 0.12, False), "U": (0.07, 0.07, False)}


def _set(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _set(ctx, rgb, a)
    ctx.fill()


def _ln(ctx, pts, w, rgb):
    ctx.set_line_width(w)
    ctx.set_line_cap(1)
    ctx.set_line_join(1)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    _set(ctx, rgb)
    ctx.stroke()


def _fillpoly(ctx, pts, rgb, lw=0.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _set(ctx, rgb)
    if lw:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _set(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()
    ctx.new_path()


def _disc(ctx, x, y, r, rgb, lw=0.0):
    ctx.arc(x, y, r, 0, TAU)
    _set(ctx, rgb)
    if lw:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _set(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()
    ctx.new_path()


def _mouth(ctx, m, corner):
    """Khẩu hình tiếng Việt, hệ tọa độ đầu (bán kính 1). Môi sáng, lòng miệng tối để tương phản."""
    mx, my = 0.24, 0.50
    if m == "X":                       # m, b, p: môi khép, đường nhấn theo khóe miệng
        _ln(ctx, [(mx - 0.15, my - corner * 0.05), (mx, my), (mx + 0.15, my - corner * 0.05)], 0.05, LIP_EDGE)
        _ln(ctx, [(mx - 0.14, my - corner * 0.05), (mx, my + 0.01), (mx + 0.14, my - corner * 0.05)], 0.025, LIP)
        return
    if m == "F":                       # ph, v: răng trên chạm môi dưới
        _ell(ctx, mx, my + 0.02, 0.12, 0.07, LIP_EDGE)
        _ell(ctx, mx, my + 0.02, 0.10, 0.05, LIP)
        ctx.rectangle(mx - 0.09, my - 0.04, 0.18, 0.06)
        _set(ctx, WHITE)
        ctx.fill()
        return
    rx, ry, teeth = MOUTH.get(m, MOUTH["A"])
    lip_w = 0.05 if m == "U" else 0.035
    _ell(ctx, mx, my, rx + lip_w, ry + lip_w, LIP_EDGE)
    _ell(ctx, mx, my, rx + lip_w * 0.5, ry + lip_w * 0.5, LIP)
    _ell(ctx, mx, my, rx, ry, CAV)
    if teeth:
        ctx.rectangle(mx - rx * 0.8, my - ry * 0.8, rx * 1.6, ry * 0.45)
        _set(ctx, WHITE)
        ctx.fill()


def _face(ctx, expr, mouth, skin, trim, beard):
    """Vẽ mặt, đầu tại gốc, bán kính 1. Người vẽ đã scale sẵn."""
    by, drop, ery, mc, mi = EXPR.get(expr, EXPR["neutral"])
    _disc(ctx, -0.95, 0.05, 0.2, shade(skin, 0.85), 0.06)          # tai
    _disc(ctx, 0, 0, 1.0, shade(skin, 0.75), 0.07)                  # đầu tối
    _disc(ctx, -0.12, -0.10, 0.9, skin)                             # mặt sáng
    _ell(ctx, 0.62, 0.30, 0.28, 0.45, shade(skin, 0.7), 0.45)       # bóng má phải
    _ell(ctx, -0.55, -0.35, 0.18, 0.12, HILITE, 0.5)                # dải sáng trái trên
    cap = []
    for i in range(13):
        a = math.pi + math.pi * i / 12
        cap.append((1.12 * math.cos(a), 1.12 * math.sin(a) - 0.05))
    cap += [(0.92, -0.22), (-0.92, -0.22)]
    _fillpoly(ctx, cap, HAIR, 0.06)
    _ln(ctx, [(-1.0, -0.42), (0.98, -0.50)], 0.11, trim)
    # lông mày và mắt
    for ex, s in ((-0.22, 1), (0.30, -1)):
        ix, ox = ex + s * 0.16, ex - s * 0.16
        _ln(ctx, [(ox, by), (ix, by + drop)], 0.12, DARK)
        if ery < 0:                                                 # mắt cười
            ctx.arc(ex, -0.04, 0.13, math.pi * 1.15, math.pi * 1.85)
            ctx.set_line_width(0.08)
            _set(ctx, DARK)
            ctx.stroke()
        else:
            _ell(ctx, ex, -0.10, 0.15, ery, WHITE)
            _ell(ctx, ex, -0.10, 0.13, ery * 0.92, DARK)
            _ell(ctx, ex + 0.03, -0.12, 0.04, 0.04, WHITE)
            if mi == 1 or mi == 2:                                  # mí sụp
                _fillpoly(ctx, [(ex - 0.15, -0.10 - ery * 0.1), (ex + 0.15, -0.10 - ery * 0.1),
                                (ex + 0.15, -0.10 - ery * 1.2 + 0.02), (ex - 0.15, -0.10 - ery * 1.2 + 0.02)],
                          shade(skin, 0.9))
                _ln(ctx, [(ex - 0.15, -0.19), (ex + 0.15, -0.19 + (0.03 * s))], 0.05, DARK)
    if mi == 2:                                                     # nếp nhăn trán
        _ln(ctx, [(-0.45, -0.58), (0.45, -0.62)], 0.035, shade(skin, 0.6))
        _ln(ctx, [(-0.40, -0.70), (0.40, -0.74)], 0.03, shade(skin, 0.6))
    if mi == 3:                                                     # trán căng (sợ)
        _ln(ctx, [(-0.40, -0.66), (0.40, -0.70)], 0.03, shade(skin, 0.6))
    # mũi
    _ln(ctx, [(0.18, -0.05), (0.21, 0.08), (0.34, 0.12)], 0.08, shade(skin, 0.6))
    _ell(ctx, 0.30, 0.13, 0.06, 0.04, shade(skin, 0.55), 0.8)
    # ria mép (trên môi, không che miệng)
    _fillpoly(ctx, [(0.08, 0.25), (0.34, 0.18), (0.46, 0.25), (0.30, 0.30), (0.10, 0.31)], HAIR, 0.02)
    # râu cằm: chỉ dưới khóe miệng (y > 0.66) để khẩu hình đọc được
    if beard:
        _fillpoly(ctx, [(-0.50, 0.42), (-0.30, 0.66), (0.00, 0.80), (0.30, 0.72), (0.50, 0.46),
                        (0.40, 0.66), (0.20, 0.90), (0.00, 0.98), (-0.22, 0.88), (-0.40, 0.66)],
                  HAIR, 0.03)
    _mouth(ctx, mouth, mc)


def _spear(ctx, hand, vertical, ao, accent):
    """Giáo: dựng thẳng khi đứng/đi, chĩa tới khi tấn công."""
    if vertical:
        tip = (hand[0] + 6, hand[1] - 118)
        base = (hand[0] - 2, hand[1] + 48)
    else:
        base = (hand[0] - 26, hand[1] - 8)
        tip = (hand[0] + 88, hand[1] - 6)
    L = math.hypot(tip[0] - base[0], tip[1] - base[1]) or 1.0
    f = ((tip[0] - base[0]) / L, (tip[1] - base[1]) / L)
    n = (-f[1], f[0])
    _seg(ctx, base, tip, 3.5, WOOD)
    _poly(ctx, [(tip[0] + f[0] * 14, tip[1] + f[1] * 14),
                (tip[0] + n[0] * 4, tip[1] + n[1] * 4),
                (tip[0] - n[0] * 4, tip[1] - n[1] * 4)], IRON, lw=1.2)
    c = (tip[0] - f[0] * 8, tip[1] - f[1] * 8)
    _poly(ctx, [(c[0] + n[0] * 2.5, c[1] + n[1] * 2.5), (c[0] - n[0] * 2.5, c[1] - n[1] * 2.5),
                (c[0] - n[0] * 4 - f[0] * 14, c[1] - n[1] * 4 - f[1] * 14),
                (c[0] + n[0] * 4 - f[0] * 14, c[1] + n[1] * 4 - f[1] * 14)], accent, lw=1)
    _poly(ctx, [(c[0] + n[0] * 2, c[1] + n[1] * 2), (c[0] - n[0] * 2, c[1] - n[1] * 2),
                (c[0] - f[0] * 26, c[1] - f[1] * 26)], ao, lw=1)


def _full(ctx, anim, ph, expr, mouth, skin, trim, armor, accent, ao):
    p = pose(anim, ph, "thrust")
    # bóng đổ dưới chân lệch sang phải (nguồn sáng trên-trái)
    _ell(ctx, 30, 0, 56, 9, (0, 0, 0), 0.34)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 14)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    # nhịp vai theo bước: xoay nhẹ, nhô lên xuống
    twist = 3.5 * math.sin(TAU * ph) if anim in ("walk", "run") else 0.0
    sh = (sh[0] + twist * 0.3, sh[1] - abs(twist) * 0.25)

    def leg(lg, col):
        k = _pt(hip, lg[0], 26)
        f = _pt(k, lg[0] - lg[1], 25)
        _seg(ctx, hip, k, 11, col)
        _seg(ctx, k, f, 10, col)
        _poly(ctx, [(f[0] - 4, f[1] - 4), (f[0] + 10, f[1] - 3), (f[0] + 10, f[1] + 3), (f[0] - 4, f[1] + 3)],
              DARK, lw=1)

    def arm(a, col, w=9):
        e = _pt(sh, a[0], 16)
        h = _pt(e, a[0] + a[1], 16)
        _seg(ctx, sh, e, w, col)
        _seg(ctx, e, h, w - 1, col)
        _circle(ctx, h[0], h[1], 4, skin, lw=1)
        return h

    arm(p["armB"], shade(BASE, 0.62))
    leg(p["legB"], shade(PANTS, 0.7))
    torso = [(hip[0] - 12 * n[0], hip[1] - 12 * n[1]), (hip[0] + 12 * n[0], hip[1] + 12 * n[1]),
             (sh[0] + 11 * n[0], sh[1] + 11 * n[1]), (sh[0] - 11 * n[0], sh[1] - 11 * n[1])]
    _poly(ctx, torso, BASE, lw=2)
    _poly(ctx, [torso[1], torso[2], mix(torso[2], torso[3], 0.5), mix(torso[1], torso[0], 0.5)],
          shade(BASE, 0.6), outline=False)                          # bóng tối bên phải
    _seg(ctx, mix(torso[0], torso[3], 0.2), mix(torso[0], torso[3], 0.8), 3, HILITE, outline=False)
    vest = [mix(torso[0], torso[3], 0.45), mix(torso[1], torso[2], 0.45), torso[2], torso[3]]
    _poly(ctx, vest, armor, lw=1.5)
    _poly(ctx, [vest[0], vest[1], mix(vest[0], vest[1], 0.5)], shade(armor, 0.8), outline=False)
    _seg(ctx, vest[0], vest[3], 2.5, trim, outline=False)
    _seg(ctx, vest[1], vest[2], 2.5, trim, outline=False)
    for t in (0.3, 0.7):
        _circle(ctx, *mix(vest[0], vest[1], t), 1.6, trim, outline=False)
    _seg(ctx, (hip[0] - 13, hip[1] - 1), (hip[0] + 13, hip[1] - 1), 4, ao, outline=False)
    leg(p["legF"], PANTS)
    ctx.save()
    ctx.translate(*head)
    ctx.scale(13.5, 13.5)
    _face(ctx, expr, mouth, skin, trim, True)
    ctx.restore()
    hF = arm(p["armF"], BASE)
    vertical = anim in ("idle", "walk", "run", "dead", "die")
    _spear(ctx, hF, vertical, ao, accent)
    ctx.restore()


def _bust(ctx, expr, mouth, ph, skin, trim, armor, ao):
    bob = 1.2 * math.sin(TAU * ph)                                  # nhịp thở
    ctx.translate(0, bob)
    _poly(ctx, [(-13, -36), (13, -36), (14, -18), (-14, -18)], shade(skin, 0.8), lw=2)
    body = [(-16, -22), (-36, -20), (-56, -8), (-62, 60), (62, 60), (56, -8), (36, -20), (16, -22)]
    _poly(ctx, body, BASE, lw=2.5)
    _poly(ctx, [(36, -20), (56, -8), (62, 60), (22, 60), (28, -5)], shade(BASE, 0.6), outline=False)
    _poly(ctx, [(-16, -22), (16, -22), (0, 12)], skin, lw=1.5)
    _poly(ctx, [(-40, -18), (-16, -22), (0, 12), (16, -22), (40, -18), (48, 60), (-48, 60)], armor, lw=2)
    _seg(ctx, (-38, -16), (-46, 58), 3, trim, outline=False)
    _seg(ctx, (40, -18), (48, 60), 3, trim, outline=False)
    for y in (6, 30, 48):
        _circle(ctx, -30, y, 1.8, trim, outline=False)
        _circle(ctx, 30, y, 1.8, trim, outline=False)
    _seg(ctx, (-36, 20), (36, 20), 4, ao, outline=False)
    _ell(ctx, 6, -30, 15, 4, (0, 0, 0), 0.28)                       # bóng cằm lệch phải
    ctx.save()
    ctx.translate(0, -56)
    ctx.scale(30, 30)
    _face(ctx, expr, mouth, skin, trim, True)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    kit = kit or {}
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD600"))
    armor = hex2rgb(kit.get("mau_giap", "#8D6E63"))
    accent = hex2rgb(kit.get("mau_co", "#FFD600"))
    ao = hex2rgb(kit.get("mau_ao", "#C62828"))
    ctx.save()
    if view == "bust":
        _bust(ctx, expr, mouth, ph, skin, trim, armor, ao)
    else:
        _full(ctx, anim, ph, expr, mouth, skin, trim, armor, accent, ao)
    ctx.restore()
