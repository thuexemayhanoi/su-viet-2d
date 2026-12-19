# -*- coding: utf-8 -*-
"""NV065 – Phạm Cự Lượng, Đại tướng quân Đại Cồ Việt (979–980).
Vẽ cắt giấy bằng cairo: giáp nâu vàng, mũ đồng nón, râu ngắn, giáo.
Nguồn sáng từ trên-trái (buổi sáng): mặt phải và dưới chân đổ bóng."""
import math
from engine.rig import (pose, _seg, _poly, _circle, _pt, _helmet, _weapon,
                        hex2rgb, shade, mix, OUTLINE)

META = {"id": "NV065", "ten": "Phạm Cự Lượng", "height": 1.0}

TAU = math.tau
INK = (0.12, 0.08, 0.05)
BEARD = (0.17, 0.11, 0.07)
LIP = (0.50, 0.22, 0.18)
TEETH = (0.96, 0.94, 0.90)
HILITE = (1.0, 0.92, 0.78)

# Biểu cảm: lông mày (ngoài trái, trong trái, trong phải, ngoài phải), độ mở mắt,
# mí trên (lid), cười (happy), độ cong khóe miệng (+ cười, - buồn), hệ số miệng.
EXPR = {
    "neutral":    dict(brow=(-4.6, -4.0, -4.0, -4.6), ry=1.1, lid=False, happy=False, corner=0.0, rxm=1.0, rym=1.0),
    "angry":      dict(brow=(-6.2, -2.2, -2.2, -6.2), ry=0.7, lid=True, happy=False, corner=-0.6, rxm=0.85, rym=0.7),
    "determined": dict(brow=(-5.0, -3.4, -3.4, -5.0), ry=0.9, lid=True, happy=False, corner=0.1, rxm=0.9, rym=0.8),
    "sad":        dict(brow=(-2.6, -6.0, -6.0, -2.6), ry=1.0, lid=False, happy=False, corner=-1.4, rxm=1.0, rym=0.8),
    "shout":      dict(brow=(-6.8, -6.4, -6.4, -6.8), ry=1.7, lid=False, happy=False, corner=0.0, rxm=1.1, rym=1.5),
    "smile":      dict(brow=(-4.4, -4.8, -4.8, -4.4), ry=0.5, lid=False, happy=True, corner=1.4, rxm=1.1, rym=1.1),
    "fear":       dict(brow=(-5.0, -7.4, -7.4, -5.0), ry=1.7, lid=False, happy=False, corner=-0.3, rxm=0.9, rym=1.3),
}

# Khẩu hình tiếng Việt: (bán kính ngang, bán kính dọc, lệch ngang)
VISEME = {"A": (2.0, 2.2, 0.0), "E": (2.4, 1.0, 0.4), "I": (2.0, 0.55, 0.3),
          "O": (1.2, 1.6, 0.2), "U": (0.9, 1.0, 1.0), "F": (1.8, 0.7, 0.0)}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, lw=0.0):
    """Ellipse đổ màu, tùy chọn viền (lw > 0)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb)
    if lw:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


# ---------------------------------------------------------------- mặt
def _face(ctx, expr, mouth, skin, W):
    E = EXPR[expr]
    skin_dk = shade(skin, 0.6)
    skin_lt = mix(skin, HILITE, 0.35)

    # khối đầu: bóng phải, ánh sáng trái-trên (giữ trong vùng clip đầu)
    _ell(ctx, 4.8, 2.0, 3.0, 6.5, skin_dk, lw=0)
    _ell(ctx, -4.6, -5.2, 2.6, 1.4, skin_lt, lw=0)

    # mũi: cạnh phải tối, đầu mũi hơi nhô
    ctx.set_line_cap(1)
    _seg(ctx, (0.6, -0.6), (1.9, 1.6), W(1.0), skin_dk, outline=False)
    _seg(ctx, (1.9, 1.6), (0.3, 2.0), W(0.9), skin_dk, outline=False)

    # râu: má-cằm (tách khỏi ria mép) và ria mép
    beard_pts = [(-7.6, -0.5), (-7.2, 4.0), (-4.2, 7.4), (0.0, 9.8), (4.2, 7.8), (6.0, 4.2),
                 (5.0, 1.8), (3.6, 4.2), (0.0, 5.4), (-3.4, 4.2), (-5.4, 1.0)]
    _poly(ctx, beard_pts, BEARD, outline=False)
    # ria mép tách riêng
    _poly(ctx, [(-2.6, 2.6), (0.0, 1.9), (2.8, 2.5), (2.2, 3.4), (0.0, 3.0), (-2.2, 3.4)], (0.10, 0.07, 0.05), outline=False)

    # mắt: tròng trắng, đồng tử, mí trên
    for ex, ey in ((-3.3, -1.3), (2.6, -1.3)):
        if E["happy"]:
            ctx.new_path()
            ctx.arc(ex, ey + 0.9, 1.6, math.pi * 1.12, math.pi * 1.88)
            _c(ctx, INK)
            ctx.set_line_width(W(1.6))
            ctx.stroke()
        else:
            ry = E["ry"]
            _ell(ctx, ex, ey, 1.6, ry, TEETH, lw=W(0.9))
            pr = min(0.85, ry * 0.75)
            _circle(ctx, ex + 0.5, ey + 0.2, pr, INK, outline=False)
            if E["lid"]:
                _poly(ctx, [(ex - 1.9, ey - 1.4), (ex + 1.9, ey - 1.4), (ex + 1.9, ey - ry * 0.45), (ex - 1.9, ey - ry * 0.45)],
                      skin, outline=False)
                _seg(ctx, (ex - 1.8, ey - ry * 0.45), (ex + 1.8, ey - ry * 0.45), W(1.4), INK, outline=False)

    # lông mày dày, đuôi nhọn theo cảm xúc
    b = E["brow"]
    _seg(ctx, (-5.2, b[0]), (-0.9, b[1]), W(2.0), INK, outline=False)
    _seg(ctx, (1.0, b[2]), (5.0, b[3]), W(2.0), INK, outline=False)

    # nếp mũi-mép (làm rõ biểu cảm)
    if E["corner"] < -0.5 or E["happy"]:
        s = 1 if E["happy"] else -1
        _seg(ctx, (-3.6, 3.6), (-5.2, 5.0 + 0.4 * s), W(0.7), skin_dk, outline=False)
        _seg(ctx, (4.2, 3.6), (5.6, 5.0 + 0.4 * s), W(0.7), skin_dk, outline=False)

    _mouth(ctx, mouth, E, W)


def _mouth(ctx, mouth, E, W):
    mx, my = 1.0, 4.6
    if mouth not in VISEME:
        mouth = "X"
    if mouth == "X":
        # ngậm môi (m, b, p): đường môi cong theo cảm xúc
        c = E["corner"]
        ctx.new_path()
        ctx.move_to(mx - 2.4, my - 0.9 * c)
        ctx.curve_to(mx - 0.9, my + 0.6 + 0.3 * c, mx + 0.9, my + 0.6 + 0.3 * c, mx + 2.4, my - 0.9 * c)
        ctx.set_line_cap(1)
        _c(ctx, LIP)
        ctx.set_line_width(W(1.8))
        ctx.stroke()
        return
    rx, ry, dx = VISEME[mouth]
    rx *= E["rxm"]
    ry *= E["rym"]
    if mouth == "F":
        # răng trên chạm môi dưới (ph, v)
        _poly(ctx, [(mx - 1.5, my - 1.5), (mx + 1.5, my - 1.5), (mx + 1.5, my - 0.4), (mx - 1.5, my - 0.4)],
              TEETH, outline=False)
        _ell(ctx, mx, my + 0.3, 1.8, 0.8, LIP, lw=W(1.0))
        return
    _ell(ctx, mx + dx, my, rx, ry, (0.20, 0.06, 0.05), lw=W(1.3))
    if ry > 0.6:
        # răng trên
        _ell(ctx, mx + dx, my - ry * 0.55, rx * 0.7, ry * 0.25, TEETH)
    if ry > 1.2:
        # lưỡi gợi ý ở đáy miệng
        _ell(ctx, mx + dx, my + ry * 0.5, rx * 0.5, ry * 0.25, (0.62, 0.26, 0.24))


def _head(ctx, kit, expr, mouth, sc):
    """Vẽ đầu tại gốc (đã translate). Bán kính đầu cơ sở 10 đơn vị cục bộ."""
    W = lambda w: w / sc
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    ctx.save()
    ctx.new_path()
    ctx.arc(0, 0, 10, 0, TAU)
    ctx.clip()
    _c(ctx, shade(skin, 0.74))
    ctx.paint()
    _c(ctx, skin)
    ctx.arc(-1.6, -1.6, 9.2, 0, TAU)
    ctx.fill()
    ctx.restore()
    ctx.new_path()
    ctx.arc(0, 0, 10, 0, TAU)
    ctx.set_line_width(W(2.0))
    _c(ctx, OUTLINE)
    ctx.stroke()
    # tai (nằm bên trái, nhận ánh sáng)
    _ell(ctx, -8.6, 0.6, 1.9, 2.6, shade(skin, 0.85), lw=W(1.3))
    _face(ctx, expr, mouth, skin, W)


def _helmet_at(ctx, kit, k=0.7, dy=-7):
    """Mũ đồng đặt vừa khít đỉnh đầu (đơn vị cục bộ đầu)."""
    ctx.save()
    ctx.translate(0, dy)
    ctx.scale(k, k)
    _helmet(ctx, kit.get("mu", "conical_bronze"), 0, 0, kit)
    ctx.restore()


# ---------------------------------------------------------------- toàn thân
def _draw_full(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#B26A00"))
    armor = hex2rgb(kit.get("mau_giap", "#6D4C41"))
    trim = hex2rgb(kit.get("mau_vien", "#FFEB3B"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    red = hex2rgb(kit.get("mau_co", "#E65100"))
    pants = shade(cloth, 0.55)
    p = pose(anim, ph, "thrust")

    # bóng đổ dưới chân (lệch về phải, theo nguồn sáng trên-trái)
    ctx.save()
    ctx.translate(6, 1)
    ctx.scale(34, 5)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.28)
    ctx.fill()

    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    hd = _pt(sh, 180 + lean, 12)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, col):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col)
        _seg(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.15, 0.10, 0.07), lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 7, col)
        _seg(ctx, e, h, 6, col)
        _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
        return h, a[0] + a[1]

    # áo choàng đỏ cam sau lưng
    _poly(ctx, [(sh[0] - 6, sh[1] - 2), (sh[0] + 3, sh[1]), (hip[0] - 16, hip[1] + 40), (hip[0] - 40, hip[1] + 30)],
          shade(red, 0.8), lw=1.5)
    _seg(ctx, (hip[0] - 16, hip[1] + 40), (hip[0] - 40, hip[1] + 30), 3, trim, outline=False)

    leg(p["legB"], shade(pants, 0.8))
    hB, aB = arm(p["armB"], shade(cloth, 0.75))

    # thân + giáp
    A = (hip[0] - 11 * n[0], hip[1] - 11 * n[1])
    B = (hip[0] + 11 * n[0], hip[1] + 11 * n[1])
    C = (sh[0] + 9 * n[0], sh[1] + 9 * n[1])
    D = (sh[0] - 9 * n[0], sh[1] - 9 * n[1])
    _poly(ctx, [A, B, C, D], cloth)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (C[0] + 2 * n[1], C[1]), D]
    _poly(ctx, vest, armor, lw=1.5)
    # mảng tối bên phải (đổ khối) + dải sáng bên trái
    _poly(ctx, [mid, vest[1], vest[2], sh], shade(armor, 0.68), outline=False)
    _seg(ctx, mix(vest[0], vest[3], 0.5), mix(vest[0], vest[3], 0.5), 1.0, mix(armor, HILITE, 0.3), outline=False)
    for t in (1 / 3, 2 / 3):
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1.2, shade(armor, 0.6), outline=False)
    _seg(ctx, vest[0], vest[1], 1.2, trim, outline=False)
    # vai giáp
    _circle(ctx, D[0], D[1] - 2, 6.5, armor, lw=1.3)
    _circle(ctx, C[0], C[1] - 2, 6.5, shade(armor, 0.85), lw=1.3)
    # váy áo
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, trim, outline=False)
    leg(p["legF"], pants)

    # đầu (mặt, râu, mũ)
    ctx.save()
    ctx.translate(hd[0], hd[1])
    _head(ctx, kit, expr, mouth, 1.0)
    _helmet_at(ctx, kit, k=0.7, dy=-7)
    ctx.restore()

    # tay gần + giáo
    hF, aF = arm(p["armF"], cloth)
    _weapon(ctx, "spear", hF, aF, kit, p["flash"], ph)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _draw_bust(ctx, kit, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#B26A00"))
    armor = hex2rgb(kit.get("mau_giap", "#6D4C41"))
    trim = hex2rgb(kit.get("mau_vien", "#FFEB3B"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    red = hex2rgb(kit.get("mau_co", "#E65100"))
    bob = 1.2 * math.sin(TAU * ph)          # nhịp thở nhẹ
    sc = 2.2
    hx, hy = 0.0, -56 + bob

    # áo choàng đỏ cam hai bên vai (bên phải tối hơn)
    _poly(ctx, [(-70, -18 + bob), (-40, -26 + bob), (-48, 70), (-78, 70)], shade(red, 0.9), lw=2)
    _poly(ctx, [(70, -18 + bob), (40, -26 + bob), (48, 70), (78, 70)], shade(red, 0.65), lw=2)

    # thân áo: vai bo tròn, cổ áo cong
    _poly(ctx, [(-58, -10 + bob), (-40, -22 + bob), (40, -22 + bob), (58, -10 + bob), (64, 70), (-64, 70)],
          cloth, lw=2)
    _poly(ctx, [(-46, -14 + bob), (46, -14 + bob), (50, 70), (-50, 70)], armor, lw=2)
    _poly(ctx, [(0, -14 + bob), (46, -14 + bob), (50, 70), (0, 70)], shade(armor, 0.66), outline=False)
    _poly(ctx, [(-46, -14 + bob), (-20, -14 + bob), (-22, 70), (-50, 70)], mix(armor, HILITE, 0.14), outline=False)
    for i in range(4):
        y = 8 + i * 15 + bob
        _seg(ctx, (-46, y), (46, y), 1.6, shade(armor, 0.6), outline=False)
    _seg(ctx, (-46, -6 + bob), (46, -6 + bob), 3, trim, outline=False)
    _seg(ctx, (0, -14 + bob), (0, 70), 1.5, trim, outline=False)

    # vai giáp (tròn, có điểm sáng)
    _circle(ctx, -50, -14 + bob, 17, armor, lw=2)
    _circle(ctx, 50, -14 + bob, 17, shade(armor, 0.7), lw=2)
    _circle(ctx, -54, -20 + bob, 5, mix(armor, HILITE, 0.35), outline=False)

    # cổ và bóng cổ dưới cằm
    _poly(ctx, [(-12, -40 + bob), (12, -40 + bob), (15, -16 + bob), (-15, -16 + bob)], shade(skin, 0.8), lw=2)
    _ell(ctx, 4, -20 + bob, 17, 4, shade(skin, 0.5))
    _ell(ctx, 6, -18 + bob, 30, 5, shade(armor, 0.5))

    ctx.save()
    ctx.translate(hx, hy)
    ctx.scale(sc, sc)
    _head(ctx, kit, expr, mouth, sc)
    _helmet_at(ctx, kit, k=0.62, dy=-9)
    ctx.restore()


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc tại điểm chạm đất, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao ~60 đơn vị.
    anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
    expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    kit = kit or {}
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in ("X", "A", "E", "I", "O", "U", "F"):
        mouth = "X"
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _draw_bust(ctx, kit, ph, expr, mouth)
    else:
        if anim not in ("idle", "walk", "run", "attack", "die", "dead"):
            anim = "idle"
        _draw_full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
