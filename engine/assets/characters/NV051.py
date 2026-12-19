# -*- coding: utf-8 -*-
"""NV051 Lý Tiến: Thứ sử Nam Hán (931–937), quan văn đội mũ cánh chuồn, mặc quan phục K29.
Vẽ bằng cairo theo phong cách cắt giấy, dùng các hàm tiện ích và pose() của engine.rig."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV051", "ten": "Lý Tiến", "height": 1.0}

TAU = math.tau
BUST_K = 3.0                       # hệ số phóng đại cho cận cảnh (đầu ~57 đơn vị)
BELT_GREEN = hex2rgb("#145A32")    # màu "mau" của nhân vật: dải lụa đeo đai
IVORY = (0.93, 0.90, 0.80)         # hốt ngà
INK = (0.16, 0.10, 0.07)
BEARD = (0.24, 0.21, 0.19)         # râu bạc pha xám, nhân vật trung niên
TEETH = (0.96, 0.94, 0.88)
DARK_MOUTH = (0.30, 0.10, 0.08)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, ol=False):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb)
    if ol:
        ctx.fill_preserve()
        ctx.set_line_width(0.6)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _palette(kit):
    def g(k, d):
        return hex2rgb(kit.get(k) or d)
    robe = g("mau_ao", "#4E342E")
    return {
        "robe": robe,
        "robe_dark": shade(robe, 0.72),
        "cap": shade(robe, 0.45),
        "trim": g("mau_vien", "#FFC107"),
        "skin": g("mau_da", "#D9B38C"),
        "skin_dark": None,
    }


# ---------------------------------------------------------------- khuôn mặt
def _eye(ctx, x, y, expr):
    if expr == "smile":            # mắt cong như vầng trăng khi cười
        ctx.arc(x, y + 0.7, 1.6, math.pi * 1.15, math.pi * 1.85)
        ctx.set_line_width(0.75); _c(ctx, INK); ctx.stroke()
    elif expr == "fear":           # mắt mở to, lòng đen nhỏ
        _circle(ctx, x, y, 1.8, WHITE_EYE, outline=True, lw=0.5)
        _circle(ctx, x + 0.3, y + 0.1, 0.8, INK, outline=False)
    else:
        _circle(ctx, x, y, 0.85, INK, outline=False)
        if expr in ("angry", "determined"):   # mi trên sụp xuống
            _seg(ctx, (x - 1.8, y - 1.0), (x + 1.7, y - 0.2 if expr == "angry" else y - 0.7), 0.9, INK, outline=False)
        elif expr == "sad":                   # mi trên hơi rũ
            _seg(ctx, (x - 1.5, y - 1.0), (x + 1.4, y - 1.6), 0.7, INK, outline=False)


WHITE_EYE = (0.97, 0.96, 0.92)


def _brow(ctx, x, by, expr):
    tilt = {"angry": 1.6, "sad": -1.3, "fear": -0.6, "shout": -0.4, "determined": 0.8}.get(expr, 0.0)
    lift = {"shout": -1.2, "fear": -1.4, "smile": -0.5}.get(expr, 0.0)
    y0 = by + lift
    _seg(ctx, (x - 2.0, y0 - tilt * 0.3), (x + 2.0, y0 + tilt), 1.0, INK, outline=False)


def _mouth(ctx, cx, cy, shape, expr):
    """Khẩu hình tiếng Việt. Góc miệng bị biểu cảm chi phối khi miệng khép/dẹt."""
    mx, my = cx + 5.0, cy + 4.8
    cu = {"smile": -0.8, "sad": 0.9, "angry": 0.4, "determined": 0.3, "fear": 0.5, "shout": 0.0}.get(expr, 0.0)
    if shape == "A":                       # a, ă, â: miệng mở rộng
        _ell(ctx, mx, my + 0.3, 2.2, 2.6, DARK_MOUTH, True)
        _ell(ctx, mx, my - 1.2, 1.7, 0.6, TEETH)
        return
    if shape == "O":                       # o, ô, ơ: tròn đứng
        _ell(ctx, mx - 0.2, my + 0.2, 1.6, 2.1, DARK_MOUTH, True)
        return
    if shape == "E":                       # e, ê: mở vừa, dẹt ngang
        _ell(ctx, mx, my, 2.7, 1.2, DARK_MOUTH, True)
        return
    if shape == "I":                       # i, y: môi kéo dài, hé nhẹ
        _seg(ctx, (mx - 3.2, my + cu * 0.5), (mx + 3.0, my + cu * 0.5), 1.6, DARK_MOUTH, outline=False)
        _seg(ctx, (mx - 2.6, my - 0.9), (mx + 2.6, my - 0.9), 0.6, TEETH, outline=False)
        return
    if shape == "U":                       # u, ư: môi chu tròn nhỏ
        _ell(ctx, mx + 0.6, my, 1.3, 1.4, DARK_MOUTH, True)
        return
    if shape == "F":                       # ph, v: răng trên chạm môi dưới
        _poly(ctx, [(mx - 2.2, my - 0.9), (mx + 2.0, my - 0.9), (mx + 2.0, my + 0.2), (mx - 2.2, my + 0.2)],
              TEETH, outline=False)
        _seg(ctx, (mx - 2.5, my + 0.9), (mx + 2.5, my + 0.9), 1.1, DARK_MOUTH, outline=False)
        return
    # X: ngậm môi (m, b, p) - hai môi khép kín
    L = (mx - 2.6, my + cu)
    R = (mx + 2.4, my + cu)
    ctx.move_to(*L)
    ctx.curve_to(mx - 1.2, my - 0.6, mx + 1.2, my - 0.6, *R)
    ctx.set_line_width(0.9); _c(ctx, DARK_MOUTH); ctx.stroke()
    if expr == "smile":                    # nếp cười hai bên
        _seg(ctx, (L[0] - 0.8, L[1] - 0.2), (L[0] - 0.2, L[1] + 0.6), 0.5, INK, outline=False)


def _head(ctx, cx, cy, expr, mouth, C, back_wings=True):
    """Đầu nhìn nghiêng 3/4 quay sang phải: tóc búi, mũ cánh chuồn, mặt, râu."""
    # búi tóc sau gáy
    _circle(ctx, cx - 7.5, cy - 4.5, 2.6, INK, outline=False)
    _poly(ctx, [(cx - 7, cy - 4), (cx - 10, cy + 2), (cx - 8, cy + 6), (cx - 4, cy + 3)], INK, outline=False)
    # cánh chuồn phía sau (cánh xa)
    if back_wings:
        _poly(ctx, [(cx - 3, cy - 9), (cx - 24, cy - 15), (cx - 26, cy - 11.5), (cx - 5, cy - 5.5)], C["cap"], lw=1.2)
        _seg(ctx, (cx - 24, cy - 14), (cx - 6, cy - 8), 0.7, C["trim"], outline=False)
    # mặt
    _circle(ctx, cx, cy, 9.5, C["skin"])
    _circle(ctx, cx - 1.5, cy + 0.6, 1.9, shade(C["skin"], 0.9), outline=False)   # tai
    # mũ cánh chuồn (phần đầu)
    _poly(ctx, [(cx - 8, cy - 4.5), (cx + 8, cy - 4.5), (cx + 6.2, cy - 13.5), (cx - 5.2, cy - 13.5)], C["cap"], lw=1.5)
    _seg(ctx, (cx - 7.8, cy - 5.6), (cx + 7.6, cy - 5.6), 1.0, C["trim"], outline=False)
    _seg(ctx, (cx - 4.5, cy - 13), (cx + 5.5, cy - 13), 0.7, C["trim"], outline=False)
    # cánh chuồn phía trước (cánh gần, hướng ra trước)
    _poly(ctx, [(cx + 5, cy - 11), (cx + 17, cy - 15), (cx + 19, cy - 12), (cx + 6, cy - 8)], C["cap"], lw=1.2)
    _seg(ctx, (cx + 6, cy - 10.5), (cx + 17.5, cy - 13.6), 0.7, C["trim"], outline=False)
    # mắt xa (nhỏ) và mắt gần
    _eye(ctx, cx + 1.0, cy + 0.4, expr)
    _eye(ctx, cx + 4.2, cy + 0.2, expr)
    _brow(ctx, cx + 1.0, cy - 2.6, expr)
    _brow(ctx, cx + 4.2, cy - 2.7, expr)
    # sống mũi
    _seg(ctx, (cx + 5.6, cy - 0.6), (cx + 6.4, cy + 2.2), 0.7, shade(C["skin"], 0.7), outline=False)
    # ria mép và chòm râu dê
    _poly(ctx, [(cx + 2.6, cy + 2.6), (cx + 7.8, cy + 2.4), (cx + 7.0, cy + 3.8), (cx + 3.0, cy + 3.9)], BEARD, outline=False)
    _poly(ctx, [(cx + 4.6, cy + 6.6), (cx + 7.2, cy + 6.4), (cx + 5.8, cy + 11.4), (cx + 4.2, cy + 9.6)], BEARD, outline=False)
    _mouth(ctx, cx, cy, mouth, expr)


# ---------------------------------------------------------------- toàn thân
def _shoe(ctx, f):
    _poly(ctx, [(f[0] - 3, f[1] - 2), (f[0] + 7, f[1] - 2), (f[0] + 7, f[1] + 2), (f[0] - 3, f[1] + 2)],
          INK, lw=1)


def _draw_full(ctx, C, anim, ph, expr, mouth):
    atk = "wave" if anim == "attack" else "thrust"
    p = pose(anim, ph, atk)
    s = math.sin(TAU * ph)
    if anim == "attack":                  # chỉ tay ra trước, ra lệnh
        p["armF"] = (84, 6)
        p["armB"] = (30, 30)
        p["lean"] = 4
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 13)

    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))

    # bóng đổ dưới chân (nguồn sáng từ phía trên bên phải)
    if p["rot"] > -60:
        ctx.save(); ctx.translate(-6, 0); ctx.scale(1.0, 0.14)
        ctx.arc(0, 0, 34, 0, TAU); ctx.restore()
        _c(ctx, (0.05, 0.03, 0.02), 0.28); ctx.fill()

    def foot(lg):
        k = _pt(hip, lg[0], 25)
        return _pt(k, lg[0] - lg[1], 24)

    def sleeve_arm(a, col, cuff):
        e = _pt(sh, a[0], 16)
        h = _pt(e, a[0] + a[1], 14)
        _seg(ctx, sh, e, 11, col)
        _seg(ctx, e, h, 9.5, col)
        _seg(ctx, (h[0] - 0.5, h[1] - 1), (h[0] + 0.5, h[1] + 1), 10.5, cuff, outline=False)
        _circle(ctx, h[0], h[1] + 1.5, 3, C["skin"], lw=1)
        return h

    # tay xa (tối hơn)
    sleeve_arm(p["armB"], C["robe_dark"], C["robe_dark"])
    _shoe(ctx, foot(p["legB"]))

    # thân áo dài
    sw = 3.0 * math.sin(math.radians(p["legF"][0]))
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    robe_pts = [(sh[0] - 10 * n[0], sh[1] - 10 * n[1]), (sh[0] + 10 * n[0], sh[1] + 10 * n[1]),
                (20 + sw, -3), (-20 + sw, -3)]
    _poly(ctx, robe_pts, C["robe"], lw=2.0)
    # bóng đổ mảng lưng (phía trái) để tạo khối
    _poly(ctx, [(sh[0] - 10 * n[0], sh[1] - 10 * n[1]), (hip[0] - 1, hip[1] - 2),
                (-20 + sw, -3), (-8 + sw * 0.5, -3)], C["robe_dark"], outline=False)
    # vạt trước (màu tối hơn, mở ra gấu)
    _poly(ctx, [(sh[0] + 2, sh[1]), (sh[0] + 9, sh[1]), (14 + sw, -3), (3 + sw, -3)],
          shade(C["robe"], 0.85), lw=1.0)
    # cổ áo viền vàng
    _seg(ctx, (sh[0] - 6, sh[1] + 1), (sh[0] + 7, sh[1] + 1), 2.2, C["trim"], outline=False)
    # đai và dải lụa xanh
    belt_y = hip[1] + 4
    _seg(ctx, (-13, belt_y), (13, belt_y), 3.2, shade(C["trim"], 0.8), outline=True)
    _seg(ctx, (3, belt_y + 1), (4.5, belt_y + 18), 2.4, BELT_GREEN, outline=False)
    _circle(ctx, 4.7, belt_y + 19.5, 1.6, C["trim"], outline=False)
    # chân gần (mũi giày ló ra dưới gấu)
    _shoe(ctx, foot(p["legF"]))

    # tay gần + hốt ngà
    hF = sleeve_arm(p["armF"], C["robe"], C["robe_dark"])
    if anim not in ("die", "dead"):
        _seg(ctx, (hF[0] - 2, hF[1] - 6), (hF[0] + 4, hF[1] + 7), 4.2, IVORY)
        _seg(ctx, (hF[0] - 2, hF[1] - 6), (hF[0] + 4, hF[1] + 7), 1.0, shade(IVORY, 0.7), outline=False)

    # cổ và đầu
    _seg(ctx, sh, _pt(sh, 180 + lean, 6), 6, C["skin"], outline=False)
    _head(ctx, head[0], head[1], expr, mouth, C)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _draw_bust(ctx, C, ph, expr, mouth):
    ctx.save()
    ctx.scale(BUST_K, BUST_K)
    bob = 0.35 * math.sin(TAU * ph)
    # vai và thân áo, cắt ngang khung
    _poly(ctx, [(-15, -7 + bob), (15, -7 + bob), (23, 32), (-23, 32)], C["robe"], lw=1.6)
    _poly(ctx, [(-23, 6), (-6, 2 + bob), (-6, 32), (-23, 32)], C["robe_dark"], outline=False)
    _poly(ctx, [(3, -6 + bob), (9, -6 + bob), (15, 32), (5, 32)], shade(C["robe"], 0.85), lw=1.0)
    _seg(ctx, (-8, -7.5 + bob), (8, -7.5 + bob), 2.0, C["trim"], outline=False)
    _seg(ctx, (-22, 8), (22, 8), 2.8, shade(C["trim"], 0.8))
    _seg(ctx, (4, 9), (5.5, 24), 2.2, BELT_GREEN, outline=False)
    # tay buông hai bên (ống tay rộng)
    _seg(ctx, (-14, -2 + bob), (-19, 20), 8, C["robe_dark"])
    _seg(ctx, (-19, 20), (-19, 27), 8, C["robe_dark"], outline=False)
    _circle(ctx, -19, 28, 2.4, C["skin"], lw=0.6)
    # cổ và đầu
    _poly(ctx, [(-3, -11 + bob), (3, -11 + bob), (3, -6 + bob), (-3, -6 + bob)], C["skin"], lw=0.8)
    _head(ctx, 0, -19 + bob, expr, mouth, C)
    ctx.restore()


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Lý Tiến.
    view="full": toàn thân, gốc tại điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 57 đơn vị.
    anim: idle | walk | run | attack | die | dead. ph: pha 0..1.
    expr: neutral | angry | determined | sad | shout | smile | fear.
    mouth: X (m, b, p) | A (a, ă, â) | E (e, ê) | I (i, y) | O (o, ô, ơ) | U (u, ư) | F (ph, v)."""
    C = _palette(kit or {})
    mouth = mouth if mouth in ("X", "A", "E", "I", "O", "U", "F") else "X"
    if view == "bust":
        _draw_bust(ctx, C, ph % 1.0, expr, mouth)
    else:
        _draw_full(ctx, C, anim, ph % 1.0, expr, mouth)
