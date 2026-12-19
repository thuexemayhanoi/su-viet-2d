# -*- coding: utf-8 -*-
"""NV068 – Lưu Trừng, tướng thủy quân nhà Tống (năm 981).
Vẽ bằng cairo theo phong cách cắt giấy 2D. Quay mặt sang phải.
Chỉ dùng math, pycairo và các hàm tiện ích của engine.rig."""
import math
from engine.rig import (pose, _seg, _poly, _circle, _pt, hex2rgb, shade, mix,
                        OUTLINE, _helmet, _weapon)

META = {"id": "NV068", "ten": "Lưu Trừng", "height": 1.0}

TAU = math.tau
CHAR_RGB = hex2rgb("#283747")          # màu nhân vật: áo choàng, dây thắt lưng
INK = (0.10, 0.07, 0.05)
LIP = (0.58, 0.30, 0.26)
DARK_MOUTH = (0.20, 0.05, 0.05)
TEETH = (0.96, 0.94, 0.88)
BEARD = (0.12, 0.11, 0.10)

# expr -> (độ mở mắt, nâng lông mày, độ nghiêng mi/lông mày, độ rủ khóe miệng)
#   tilt > 0: đuôi trong (phía mũi) hạ thấp -> giận; tilt < 0: đuôi trong nhếch -> buồn
EXPR = {
    "neutral":    (1.00,  0.0,  0.0,  0.0),
    "angry":      (0.60, -0.3,  0.9,  0.24),
    "determined": (0.75,  0.1,  0.3,  0.0),
    "sad":        (0.90,  0.3, -0.9,  0.48),
    "shout":      (1.30, -0.9,  0.0,  0.0),
    "smile":      (0.50,  0.0, -0.2, -0.42),
    "fear":       (1.30, -1.1, -0.8,  0.0),
}


# ---------------------------------------------------------------- tiện ích nhỏ
def _ell(ctx, x, y, rx, ry, rgb, outline=False, lw=0.8):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.05), max(ry, 0.05))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgb(*rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        ctx.set_source_rgb(*OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _line(ctx, pts, w, rgb):
    ctx.set_line_cap(1)
    ctx.set_line_join(1)
    ctx.set_line_width(w)
    ctx.set_source_rgb(*rgb)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.stroke()


def _shadow(ctx, w, a=0.30):
    """Bóng đổ dưới chân (nguồn sáng ở phía trên)."""
    ctx.save()
    ctx.translate(0, 1.5)
    ctx.scale(w, 3.5)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.05, 0.04, 0.03, a)
    ctx.fill()


def _half_shade(ctx, cx, cy, r, rgb):
    """Tô nửa trái (phía khuất sáng) của một đĩa tròn để tạo khối."""
    ctx.arc(cx, cy, r, math.pi / 2, 3 * math.pi / 2)
    ctx.close_path()
    ctx.set_source_rgb(*rgb)
    ctx.fill()


# ---------------------------------------------------------------- khuôn mặt
def _face(ctx, hx, hy, expr, mouth, skin, far_eye=False):
    op, lift, tilt, corner = EXPR.get(expr, EXPR["neutral"])
    # mắt gần (và mắt xa khi nhìn 3/4)
    eyes = [(hx + 3.9, hy + 0.2, 1.0)]
    if far_eye:
        eyes.append((hx - 1.4, hy + 0.3, 0.75))
    for ex, ey, s in eyes:
        rx = 1.25 * s
        ry = max(0.28, 1.05 * op * s)
        _ell(ctx, ex, ey, rx, ry, (0.96, 0.94, 0.90), outline=True, lw=0.4)
        _ell(ctx, ex + 0.35 * s, ey + 0.05, 0.6 * s, min(ry, 0.75 * s), INK)
        # lông mày: đuôi trong (về phía mũi, bên phải) nghiêng theo tilt
        base = ey - 2.3 + lift
        _line(ctx, [(ex - 1.7 * s, base - 0.6 * tilt), (ex + 1.6 * s, base + 0.6 * tilt)],
              1.05 * s + 0.2, INK)
        # mi trên (khi mắt hé hoặc giận/buồn)
        if tilt != 0.0 and op < 1.2:
            yt = ey - ry * 0.85
            _line(ctx, [(ex - 1.4 * s, yt - 0.5 * tilt), (ex + 1.4 * s, yt + 0.5 * tilt)], 0.7, INK)

    # mũi nhô sang phải
    _poly(ctx, [(hx + 7.4, hy - 0.8), (hx + 10.3, hy + 2.6), (hx + 7.3, hy + 3.2)],
          shade(skin, 0.92), lw=0.6)
    # tai
    _ell(ctx, hx - 1.0, hy + 0.8, 1.6, 2.2, shade(skin, 0.86), outline=True, lw=0.6)
    # ria mép và râu cằm (tướng trung niên, râu ngắn)
    _line(ctx, [(hx + 3.8, hy + 3.9), (hx + 7.0, hy + 3.8)], 1.1, BEARD)
    _poly(ctx, [(hx + 4.4, hy + 6.4), (hx + 7.2, hy + 6.2), (hx + 6.1, hy + 10.6)], BEARD, lw=0.5)
    # khẩu hình
    _mouth(ctx, hx + 5.2, hy + 5.0, mouth, corner, expr == "shout")


def _mouth(ctx, mx, my, vis, corner, shouting=False):
    """Khẩu hình theo nhóm âm tiếng Việt. corner: độ rủ khóe miệng."""
    dy = corner * 3.0
    k = 1.15 if shouting else 1.0
    if vis == "X":  # ngậm môi: m, b, p
        pts = [(mx - 1.6, my + dy), (mx, my), (mx + 1.6, my + dy)]
        _line(ctx, [(mx - 1.6, my + dy * 0.5), (mx, my), (mx + 1.6, my + dy * 0.5)], 1.1, DARK_MOUTH)
        _line(ctx, pts, 0.5, LIP)
    elif vis == "A":  # a, ă, â: mở rộng theo chiều dọc
        _ell(ctx, mx, my, 1.7 * k, 2.4 * k, LIP, outline=True, lw=0.5)
        _ell(ctx, mx, my + 0.2, 1.2 * k, 1.9 * k, DARK_MOUTH)
    elif vis == "E":  # e, ê: mở vừa, ngang
        _ell(ctx, mx, my, 2.3 * k, 1.4 * k, LIP, outline=True, lw=0.5)
        _ell(ctx, mx, my + 0.2, 1.8 * k, 0.9 * k, DARK_MOUTH)
    elif vis == "I":  # i, y: môi căng ngang, hé răng
        _ell(ctx, mx, my, 2.6 * k, 0.8 * k, LIP, outline=True, lw=0.5)
        _ell(ctx, mx, my, 2.1 * k, 0.45 * k, TEETH)
    elif vis == "O":  # o, ô, ơ: môi tròn
        _circle_lip(ctx, mx, my, 1.7 * k)
    elif vis == "U":  # u, ư: môi chu nhỏ
        _ell(ctx, mx, my, 1.1 * k, 1.0 * k, LIP, outline=True, lw=0.5)
        _ell(ctx, mx, my + 0.1, 0.55 * k, 0.5 * k, DARK_MOUTH)
    elif vis == "F":  # ph, v: răng trên chạm môi dưới
        _ell(ctx, mx, my + 0.6, 2.0 * k, 0.9 * k, LIP, outline=True, lw=0.5)
        _poly(ctx, [(mx - 1.5 * k, my - 0.2), (mx + 1.5 * k, my - 0.2),
                    (mx + 1.4 * k, my + 0.9), (mx - 1.4 * k, my + 0.9)], TEETH, lw=0.4)
    else:
        _line(ctx, [(mx - 1.6, my), (mx + 1.6, my)], 0.6, DARK_MOUTH)


def _circle_lip(ctx, x, y, r):
    _ell(ctx, x, y, r * 1.1, r * 1.1, LIP, outline=True, lw=0.5)
    _ell(ctx, x, y, r * 0.6, r * 0.6, DARK_MOUTH)


# ---------------------------------------------------------------- toàn thân
def _leg(ctx, hip, lg, col):
    k = _pt(hip, lg[0], 25)
    f = _pt(k, lg[0] - lg[1], 24)
    _seg(ctx, hip, k, 9, col)
    _seg(ctx, k, f, 8, col)
    _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
          (0.15, 0.10, 0.07), lw=1)


def _arm(ctx, sh, a, col):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    _seg(ctx, sh, e, 7, col)
    _seg(ctx, e, h, 6, col)
    _circle(ctx, h[0], h[1], 3.2, hex2rgb("#D9B38C"), lw=1)
    return h, a[0] + a[1]


def _full(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#37474F"))
    armor = hex2rgb(kit.get("mau_giap", "#546E7A"))
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    pants = shade(cloth, 0.6)
    p = pose(anim, ph, "slash")
    dead = anim in ("die", "dead")
    if not dead:
        _shadow(ctx, 30 if anim != "run" else 36)
    else:
        _shadow(ctx, 60, 0.22)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    hx, hy = head
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    far_hand = anim == "attack"            # đánh kiếm bằng tay xa, còn lại tay gần

    # tay xa (bóng tối) + kiếm nếu dùng tay xa
    hB, aB = _arm(ctx, sh, p["armB"], shade(cloth, 0.78))
    if far_hand:
        _weapon(ctx, "saber", hB, aB, kit)
    _leg(ctx, hip, p["legB"], shade(pants, 0.78))

    # áo choàng màu nhân vật (sau lưng)
    _poly(ctx, [(sh[0] - 5, sh[1]), (sh[0] + 3, sh[1] + 1), (hip[0] + 14, hip[1] + 34),
                (hip[0] - 24, hip[1] + 30)], shade(CHAR_RGB, 0.85))

    # thân + giáp vảy
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, cloth)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, armor, lw=1.5)
    for i in range(1, 4):                 # hàng vảy giáp
        t = i / 4
        a1 = mix(vest[0], vest[3], t)
        a2 = mix(vest[1], vest[2], t)
        _seg(ctx, a1, a2, 1, shade(armor, 0.65), outline=False)
    _seg(ctx, (sh[0] - 9 * n[0], sh[1] - 9 * n[1]), (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), 2.5, trim, outline=False)
    # tối nửa trái thân (ánh sáng từ phía trước-trên bên phải)
    _poly(ctx, [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (mid[0] - 2 * n[0], mid[1] - 2 * n[1]),
                (sh[0] - 3 * n[0], sh[1] - 3 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])],
          shade(cloth, 0.7), outline=False)
    # thắt lưng màu nhân vật + váy
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3.5, CHAR_RGB, outline=False)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 1, trim, outline=False)
    _leg(ctx, hip, p["legF"], pants)

    # đầu: đĩa da + nửa tối + tai + mặt + mũ
    _circle(ctx, hx, hy, 9.5, skin, outline=False)
    _half_shade(ctx, hx, hy, 9.5, shade(skin, 0.86))
    ctx.arc(hx, hy, 9.5, 0, TAU)
    ctx.set_line_width(2)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke()
    _face(ctx, hx, hy, expr, mouth, skin)
    _helmet(ctx, kit.get("mu", "pointed_iron"), hx, hy, kit)

    # tay gần (cầm kiếm nếu không đánh bằng tay xa)
    hF, aF = _arm(ctx, sh, p["armF"], cloth)
    if not far_hand:
        _weapon(ctx, "saber", hF, aF, kit)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, expr, mouth, ph):
    cloth = hex2rgb(kit.get("mau_ao", "#37474F"))
    armor = hex2rgb(kit.get("mau_giap", "#546E7A"))
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    k = 2.9
    breath = 0.6 * math.sin(TAU * ph)
    ctx.save()
    ctx.scale(k, k)
    # áo choàng sau vai
    _poly(ctx, [(-18, -6), (18, -6), (26, 40), (-26, 40)], shade(CHAR_RGB, 0.85), lw=1.2)
    # cổ
    _poly(ctx, [(-4, -13), (4, -13), (4, -4), (-4, -4)], shade(skin, 0.9), lw=1)
    # thân + giáp
    _poly(ctx, [(-16, -6 + breath), (16, -6 + breath), (22, 40), (-22, 40)], cloth, lw=1.2)
    _poly(ctx, [(-13, -4), (13, -4), (14, 40), (-14, 40)], armor, lw=1.2)
    for i in range(1, 5):
        y = -4 + i * 9
        _seg(ctx, (-13, y), (13, y), 0.9, shade(armor, 0.65), outline=False)
    _poly(ctx, [(-13, -4), (-3, -4), (-3, 40), (-14, 40)], shade(armor, 0.72), outline=False)
    _seg(ctx, (-12, -4), (12, -4), 2.5, trim, outline=False)
    _seg(ctx, (-14, 22), (14, 22), 4, CHAR_RGB, outline=False)
    # tay gần, nắm đấm (giơ lên khi hô)
    hand = (34, -14) if expr == "shout" else (30, 12)
    elbow = (30, 24)
    _seg(ctx, (16, 0), elbow, 9, cloth)
    _seg(ctx, elbow, hand, 8, cloth)
    _circle(ctx, hand[0], hand[1], 4.2, skin, lw=1)
    # đầu
    hx, hy = 0, -22
    _circle(ctx, hx, hy, 9.5, skin, outline=False)
    _half_shade(ctx, hx, hy, 9.5, shade(skin, 0.86))
    ctx.arc(hx, hy, 9.5, 0, TAU)
    ctx.set_line_width(2)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke()
    _face(ctx, hx, hy, expr, mouth, skin, far_eye=True)
    _helmet(ctx, kit.get("mu", "pointed_iron"), hx, hy, kit)
    ctx.restore()


# ---------------------------------------------------------------- điểm vào
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc ở giữa ngực, đầu cao khoảng 60 đơn vị."""
    kit = kit or {}
    ph = ph % 1.0
    ctx.save()
    try:
        if view == "bust":
            _bust(ctx, kit, expr, mouth, ph)
        else:
            _full(ctx, kit, anim, ph, expr, mouth)
    finally:
        ctx.restore()
