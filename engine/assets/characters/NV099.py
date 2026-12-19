# -*- coding: utf-8 -*-
"""NV099 - Yết Kiêu, tướng thủy nhà Trần (năm 1288).
Cởi trần, da rám, cầm dùi đục thuyền, quần ngắn xanh #2471A3.
Cutout cairo. view="full": gốc chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
view="bust": gốc giữa ngực, đầu cao khoảng 60 đơn vị.
Nguồn sáng chính: phía trên-trái. Mặt tối (phải/dưới) đổ khối bằng shade 0.74-0.8."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV099", "ten": "Yết Kiêu", "height": 1.0}

TAU = math.tau
INK = (0.10, 0.07, 0.05)
HAIR = (0.08, 0.06, 0.05)
BLUE = hex2rgb("#2471A3")
BLUE_DK = shade(BLUE, 0.72)
WOOD = (0.42, 0.28, 0.16)
IRON = (0.75, 0.75, 0.78)
TEETH = (0.96, 0.95, 0.90)
LIP = (0.55, 0.30, 0.25)
DARKMOUTH = (0.28, 0.08, 0.06)
HILITE = (1.0, 1.0, 1.0)
SHADOW_A = 0.28

# expr -> (y lông mày đuôi, y lông mày đầu trong, độ mở mắt), đơn vị = R
EYE = {
    "neutral":    (-0.37, -0.36, 0.20),
    "angry":      (-0.47, -0.22, 0.10),
    "determined": (-0.42, -0.34, 0.12),
    "sad":        (-0.34, -0.48, 0.18),
    "shout":      (-0.52, -0.50, 0.26),
    "smile":      (-0.38, -0.38, 0.0),
    "fear":       (-0.46, -0.56, 0.28),
}
# expr -> độ lệch khóe miệng (dương = xuống, âm = cười)
CORNER = {"smile": -0.16, "sad": 0.14, "angry": 0.04, "fear": 0.02, "shout": 0.0}
WRINKLE = ("angry", "determined")
MOUTHS = ("X", "A", "E", "I", "O", "U", "F")


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=1.2, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, INK, a)
        ctx.stroke()
    else:
        ctx.fill()


def _palette(kit):
    base = hex2rgb(kit.get("mau_da", "#C68E5A"))
    skin = mix(base, (0.50, 0.32, 0.18), 0.12)          # da rám nắng, sáng hơn
    return {
        "skin": skin,
        "skin_lt": mix(skin, (1, 0.95, 0.85), 0.30),
        "skin_dk": shade(skin, 0.7),
        "belt": hex2rgb(kit.get("mau_vien", "#FFC107")),
        "band": hex2rgb(kit.get("mau_co", "#B71C1C")),
    }


# ---------------------------------------------------------------- khuôn mặt
def _eyes(ctx, R, expr):
    oy_o, oy_i, oh = EYE[expr]
    ey = -0.14 * R
    for ex in (0.14 * R, 0.46 * R):
        if expr == "smile":
            ctx.set_line_cap(1)
            ctx.set_line_width(max(1.4, 0.09 * R))
            _c(ctx, INK)
            ctx.move_to(ex - 0.13 * R, ey + 0.02 * R)
            ctx.curve_to(ex - 0.05 * R, ey - 0.08 * R, ex + 0.05 * R, ey - 0.08 * R, ex + 0.13 * R, ey + 0.02 * R)
            ctx.stroke()
        else:
            ry = max(oh * R, 0.05 * R)
            _ell(ctx, ex, ey, 0.13 * R, ry, (0.97, 0.96, 0.92), lw=max(0.9, 0.05 * R))
            pr = min(0.07 * R, ry * 0.8)
            _circle(ctx, ex + 0.01 * R, ey + 0.01 * R, pr, INK, outline=False)
            _circle(ctx, ex - 0.25 * pr, ey - 0.3 * pr, max(0.7, 0.35 * pr), HILITE, outline=False)
        # lông mày dày hơn
        _seg(ctx, (ex - 0.15 * R, oy_o * R), (ex + 0.14 * R, oy_i * R), max(1.8, 0.13 * R), HAIR, outline=False)
    if expr in WRINKLE:                                     # nếp nhăn trán
        for k in (0, 1):
            y = (-0.66 + 0.1 * k) * R
            _seg(ctx, (-0.1 * R, y), (0.35 * R, y - 0.02 * R), max(0.9, 0.05 * R), shade(HAIR, 1.4), outline=False)


def _mouth(ctx, R, mouth, expr):
    if expr in ("shout", "fear") and mouth in ("X", "I", "E", "U", "F"):
        mouth = "O" if expr == "shout" else "A"   # la hét/sợ: miệng mở, không ngậm
    mx, my = 0.44 * R, 0.44 * R
    w = 0.22 * R
    dyc = CORNER.get(expr, 0.0) * R
    lw = max(1.4, 0.09 * R)
    if expr == "smile" and mouth in ("X", "E", "I"):
        ctx.set_line_cap(1)
        ctx.set_line_width(lw * 1.4)
        _c(ctx, INK)
        ctx.move_to(mx - w, my - 0.04 * R)
        ctx.curve_to(mx - w / 3, my + 0.14 * R, mx + w / 3, my + 0.14 * R, mx + w, my - 0.04 * R)
        ctx.stroke()
        return
    if mouth == "X":                     # m, b, p: môi khép
        ctx.set_line_cap(1)
        ctx.set_line_width(lw * 1.6)
        _c(ctx, INK)
        ctx.move_to(mx - w, my + dyc)
        ctx.curve_to(mx - w / 3, my, mx + w / 3, my, mx + w, my + dyc)
        ctx.stroke()
    elif mouth == "A":                   # a, ă, â: mở rộng, thấy răng trên
        _ell(ctx, mx, my, 0.19 * R, 0.24 * R, DARKMOUTH, lw=lw)
        _poly(ctx, [(mx - 0.15 * R, my - 0.2 * R), (mx + 0.15 * R, my - 0.2 * R),
                    (mx + 0.15 * R, my - 0.11 * R), (mx - 0.15 * R, my - 0.11 * R)], TEETH, outline=False)
        _ell(ctx, mx, my + 0.15 * R, 0.12 * R, 0.06 * R, LIP, outline=False)
    elif mouth == "E":                   # e, ê: mở vừa, dẹt
        _ell(ctx, mx, my, 0.22 * R, 0.12 * R, DARKMOUTH, lw=lw)
        _poly(ctx, [(mx - 0.16 * R, my - 0.1 * R), (mx + 0.16 * R, my - 0.1 * R),
                    (mx + 0.16 * R, my - 0.04 * R), (mx - 0.16 * R, my - 0.04 * R)], TEETH, outline=False)
    elif mouth == "I":                   # i, y: môi căng ngang
        _ell(ctx, mx, my, 0.3 * R, 0.06 * R, DARKMOUTH, lw=lw)
    elif mouth == "O":                   # o, ô, ơ: tròn, lớn
        _ell(ctx, mx, my, 0.15 * R, 0.19 * R, DARKMOUTH, lw=lw)
        _ell(ctx, mx, my + 0.1 * R, 0.09 * R, 0.06 * R, LIP, outline=False)
    elif mouth == "U":                   # u, ư: môi chu ra hẹp
        _ell(ctx, mx + 0.05 * R, my, 0.1 * R, 0.12 * R, LIP, lw=lw)
        _ell(ctx, mx + 0.05 * R, my, 0.05 * R, 0.06 * R, DARKMOUTH, outline=False)
    elif mouth == "F":                   # ph, v: răng trên cắn môi dưới
        _poly(ctx, [(mx - 0.17 * R, my - 0.06 * R), (mx + 0.17 * R, my - 0.06 * R),
                    (mx + 0.17 * R, my + 0.02 * R), (mx - 0.17 * R, my + 0.02 * R)], TEETH, lw=0.9)
        _ell(ctx, mx, my + 0.08 * R, 0.18 * R, 0.08 * R, LIP, lw=lw)


def _face(ctx, R, expr, mouth, pal):
    S = pal["skin"]
    _circle(ctx, 0, 0, R, S)
    _ell(ctx, -0.3 * R, -0.2 * R, 0.45 * R, 0.3 * R, pal["skin_lt"], outline=False, a=0.55)   # ánh sáng trán
    _circle(ctx, -0.22 * R, 0.06 * R, 0.2 * R, pal["skin_dk"], lw=1.0)                       # tai
    ctx.new_path()
    ctx.set_line_cap(1)
    ctx.set_line_width(0.34 * R)
    _c(ctx, HAIR)
    ctx.arc(0, 0, 0.8 * R, math.radians(190), math.radians(335))
    ctx.stroke()
    _circle(ctx, -0.84 * R, -0.36 * R, 0.24 * R, HAIR, lw=1.0)                              # búi tóc sau gáy
    _seg(ctx, (-0.6 * R, -0.7 * R), (-0.1 * R, -0.86 * R), 1.2, mix(HAIR, (1, 1, 1), 0.2), outline=False)
    ctx.new_path()                                                                           # khăn đỏ
    ctx.set_line_width(0.14 * R)
    _c(ctx, pal["band"])
    ctx.arc(0, 0, 0.66 * R, math.radians(200), math.radians(340))
    ctx.stroke()
    a = math.radians(200)
    _seg(ctx, (0.66 * R * math.cos(a), 0.66 * R * math.sin(a)), (-1.1 * R, 0.2 * R),
         max(1.5, 0.1 * R), pal["band"])
    _eyes(ctx, R, expr)
    _seg(ctx, (0.3 * R, -0.1 * R), (0.62 * R, 0.1 * R), max(1.0, 0.07 * R), mix(S, HILITE, 0.2), outline=False)
    _poly(ctx, [(0.6 * R, -0.08 * R), (0.8 * R, 0.1 * R), (0.6 * R, 0.14 * R)], shade(S, 0.88), lw=0.8)
    _seg(ctx, (0.6 * R, 0.14 * R), (0.5 * R, 0.14 * R), 1.0, shade(S, 0.7), outline=False)
    _circle(ctx, 0.6 * R, 0.13 * R, 0.035 * R, INK, outline=False)
    # bóng hàm đổ về phải-dưới, tách khối với cổ
    _seg(ctx, (0.5 * R, 0.5 * R), (0.2 * R, 0.9 * R), 1.8, shade(S, SHADOW_A + 0.5), outline=False)
    _mouth(ctx, R, mouth, expr)


# ---------------------------------------------------------------- dùi đục thuyền
def _chisel(ctx, hand, ang, pal):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    base = (hand[0] + d[0] * 12, hand[1] + d[1] * 12)
    tip = (hand[0] + d[0] * 36, hand[1] + d[1] * 36)
    _circle(ctx, hand[0], hand[1], 3.6, pal["skin"], lw=1)
    _seg(ctx, (hand[0] - d[0] * 10, hand[1] - d[1] * 10), base, 5, WOOD)
    _poly(ctx, [(base[0] + n[0] * 2.4, base[1] + n[1] * 2.4), tip,
                (base[0] - n[0] * 2.4, base[1] - n[1] * 2.4)], IRON, lw=1.0)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, pal, anim, ph, expr, mouth):
    S = pal["skin"]
    if anim == "chisel":                  # nhịp đục: tay đập xuống theo nhịp
        k = max(0.0, math.sin(TAU * ph))
        p = pose("idle", ph, "thrust")
        p["armF"] = (30 + 60 * k, 40 - 30 * k)
        p["armB"] = (40 + 10 * k, 55)
        p["lean"] = 6 + 8 * k
        p["bob"] = 1.2 * k
    else:
        p = pose(anim, ph, "thrust")
    _ell(ctx, 0, 0, 46 if p["rot"] == 0 else 58, 6, (0, 0, 0), outline=False, a=SHADOW_A)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    neck = _pt(sh, 180 + lean, 6)

    def leg(lg, far):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 11, BLUE_DK if far else BLUE)
        _seg(ctx, k, f, 8, shade(S, 0.72) if far else S)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.15, 0.10, 0.07), lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 7, col)
        _seg(ctx, e, h, 6, col)
        return h, a[0] + a[1]

    hB, _ = arm(p["armB"], shade(S, 0.72))
    _circle(ctx, hB[0], hB[1], 3.2, shade(S, 0.72), lw=1)
    leg(p["legB"], True)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    TL = (hip[0] - 12 * n[0], hip[1] - 12 * n[1])
    TR = (hip[0] + 12 * n[0], hip[1] + 12 * n[1])
    SR = (sh[0] + 10 * n[0], sh[1] + 10 * n[1])
    SL = (sh[0] - 10 * n[0], sh[1] - 10 * n[1])
    _seg(ctx, sh, neck, 9, shade(S, 0.9))
    _seg(ctx, neck, (neck[0] + 4 * n[0], neck[1] + 4 * n[1]), 5, shade(S, 0.75), outline=False)
    _poly(ctx, [TL, TR, SR, SL], S)
    _poly(ctx, [hip, TR, SR, sh], shade(S, 0.74), outline=False)
    _seg(ctx, (sh[0] - 6, sh[1] + 4), (hip[0] - 7, hip[1] - 6), 1.8, mix(S, HILITE, 0.35), outline=False)
    for dy in (-24, -14):
        _seg(ctx, (hip[0] + 1, hip[1] + dy), (hip[0] + 5, hip[1] + dy + 1), 1.0, shade(S, 0.6), outline=False)
    _poly(ctx, [TL, TR, (hip[0] + 14, hip[1] + 18), (hip[0] - 14, hip[1] + 18)], BLUE, lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), 3, pal["belt"], outline=False)
    leg(p["legF"], False)
    ctx.save()
    ctx.translate(head[0], head[1])
    _face(ctx, 11, expr, mouth, pal)      # mặt to hơn để đọc ở cỡ nhỏ
    ctx.restore()
    hF, aF = arm(p["armF"], S)
    _chisel(ctx, hF, aF, pal)
    ctx.restore()


def _torso_path(ctx):
    ctx.new_path()
    ctx.move_to(-40, -12)
    ctx.curve_to(-58, -8, -68, 10, -66, 28)
    ctx.curve_to(-72, 70, -74, 100, -74, 130)
    ctx.line_to(74, 130)
    ctx.curve_to(74, 100, 72, 70, 66, 28)
    ctx.curve_to(68, 10, 58, -8, 40, -12)
    ctx.close_path()


# ---------------------------------------------------------------- cận cảnh nửa người
def _bust(ctx, pal, ph, expr, mouth):
    S = pal["skin"]
    ctx.translate(0, math.sin(TAU * ph) * 1.5)
    # cổ, cơ thang, bóng đầu đổ xuống cổ (trái sáng, phải tối)
    _poly(ctx, [(-15, -10), (15, -10), (17, -34), (-17, -34)], shade(S, 0.8), lw=1.5)
    _poly(ctx, [(-40, -12), (-17, -34), (17, -34), (40, -12)], shade(S, 0.9), lw=1.2)
    _ell(ctx, 6, -36, 22, 7, shade(S, 0.55), outline=False, a=0.85)
    # thân trần
    _torso_path(ctx)
    _c(ctx, S); ctx.fill_preserve(); ctx.set_line_width(2.2); _c(ctx, INK); ctx.stroke()
    # mặt khuất bên phải
    ctx.new_path()
    ctx.move_to(4, -12); ctx.line_to(40, -12)
    ctx.curve_to(58, -8, 68, 10, 66, 28)
    ctx.curve_to(72, 70, 74, 100, 74, 130)
    ctx.line_to(4, 130); ctx.close_path()
    _c(ctx, shade(S, 0.76)); ctx.fill()
    # vùng sáng bên trái
    ctx.new_path()
    ctx.move_to(-40, -12); ctx.curve_to(-58, -8, -68, 10, -66, 28)
    ctx.curve_to(-62, 60, -56, 96, -52, 130); ctx.line_to(-30, 130)
    ctx.curve_to(-34, 70, -30, 30, -22, -12); ctx.close_path()
    _c(ctx, mix(S, HILITE, 0.2)); ctx.fill()
    # cơ ngực, xương đòn, cơ bụng (đọc là da trần cơ bắp)
    _ell(ctx, -22, 32, 20, 12, shade(S, 0.92), outline=False, a=0.9)
    _ell(ctx, 22, 32, 20, 12, shade(S, 0.8), outline=False, a=0.9)
    _seg(ctx, (-30, 22), (-6, 40), 2.0, shade(S, 0.6), outline=False)
    _seg(ctx, (30, 22), (6, 40), 2.0, shade(S, 0.6), outline=False)
    _seg(ctx, (-44, 8), (-24, -4), 2.5, mix(S, HILITE, 0.4), outline=False)
    _seg(ctx, (-14, 62), (-2, 78), 1.5, shade(S, 0.7), outline=False)
    for dx in (-22, 22):                                                      # cơ bụng
        _seg(ctx, (dx - 6, 70), (dx + 6, 72), 1.4, shade(S, 0.65), outline=False)
    _seg(ctx, (0, 62), (0, 100), 1.2, shade(S, 0.7), outline=False)
    # dải thắt lưng chéo xanh #2471A3, bóng đổ về phải-dưới
    A, B = (-58, -4), (62, 112)
    dx, dy = B[0] - A[0], B[1] - A[1]
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    nx, ny = -uy * 11, ux * 11
    _poly(ctx, [(A[0] + nx + 5, A[1] + ny + 5), (B[0] + nx + 5, B[1] + ny + 5),
                (B[0] - nx + 5, B[1] - ny + 5), (A[0] - nx + 5, A[1] - ny + 5)], (0, 0, 0), outline=False)
    _poly(ctx, [(A[0] + nx, A[1] + ny), (B[0] + nx, B[1] + ny), (B[0] - nx, B[1] - ny), (A[0] - nx, A[1] - ny)], BLUE)
    _seg(ctx, (A[0] - ux * 2, A[1] - uy * 2), (B[0] + ux * 2, B[1] + uy * 2), 2, pal["belt"], outline=False)
    ctx.save()
    ctx.translate(0, -50)
    _face(ctx, 30, expr, mouth, pal)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    kit = kit or {}
    pal = _palette(kit)
    if expr not in EYE:
        expr = "neutral"
    if mouth not in MOUTHS:
        mouth = "X"
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, pal, ph, expr, mouth)
    else:
        _full(ctx, pal, anim, ph, expr, mouth)
    ctx.restore()
