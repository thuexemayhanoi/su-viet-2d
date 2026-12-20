# -*- coding: utf-8 -*-
"""NV099 - Yết Kiêu, tướng thủy nhà Trần (năm 1288).
Cởi trần, da rám, cầm dùi đục thuyền, quần ngắn xanh #2471A3.
view="full": gốc chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
view="bust": gốc giữa ngực, đầu cao khoảng 60 đơn vị, thân kết thúc gọn ở y≈60.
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

# expr -> (y mày đuôi, y mày đầu trong, độ mở mắt, độ nghiêng mí), đơn vị = R
EYE = {
    "neutral":    (-0.34, -0.33, 0.20, 0.0),
    "angry":      (-0.42, -0.18, 0.10, 0.5),
    "determined": (-0.38, -0.30, 0.12, 0.3),
    "sad":        (-0.31, -0.44, 0.18, -0.4),
    "shout":      (-0.46, -0.44, 0.26, 0.0),
    "smile":      (-0.35, -0.35, 0.0, 0.0),
    "fear":       (-0.42, -0.50, 0.28, -0.2),
}
CORNER = {"smile": -0.16, "sad": 0.14, "angry": 0.04, "fear": 0.02, "shout": 0.0}
WRINKLE = ("angry", "determined")
MOUTHS = ("X", "A", "E", "I", "O", "U", "F")
EXS = (-0.22, 0.30)      # tâm hai mắt (đơn vị R)
MX = 0.12                # tâm miệng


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
    skin = mix(base, (0.50, 0.32, 0.18), 0.12)
    return {
        "skin": skin,
        "skin_lt": mix(skin, (1, 0.95, 0.85), 0.35),
        "skin_dk": shade(skin, 0.7),
        "belt": hex2rgb(kit.get("mau_vien", "#FFC107")),
        "band": hex2rgb(kit.get("mau_co", "#B71C1C")),
    }


# ---------------------------------------------------------------- khuôn mặt
def _eyes(ctx, R, expr):
    oy_o, oy_i, oh, tilt = EYE[expr]
    ey = -0.06 * R
    for k, exr in enumerate(EXS):
        ex = exr * R
        if expr == "smile":
            ctx.set_line_cap(1)
            ctx.set_line_width(max(1.6, 0.1 * R))
            _c(ctx, INK)
            ctx.move_to(ex - 0.14 * R, ey + 0.03 * R)
            ctx.curve_to(ex - 0.05 * R, ey - 0.1 * R, ex + 0.05 * R, ey - 0.1 * R, ex + 0.14 * R, ey + 0.03 * R)
            ctx.stroke()
        else:
            ry = max(oh * R, 0.06 * R)
            _ell(ctx, ex, ey, 0.15 * R, ry * 1.1, (0.98, 0.97, 0.93), lw=max(0.9, 0.05 * R))
            pr = min(0.085 * R, ry * 0.85)
            _circle(ctx, ex + 0.03 * R, ey + 0.01 * R, pr, INK, outline=False)
            _circle(ctx, ex + 0.03 * R - 0.25 * pr, ey - 0.3 * pr, max(0.8, 0.35 * pr), HILITE, outline=False)
            _seg(ctx, (ex - 0.16 * R, ey - ry * 1.1 + tilt * 0.05 * R), (ex + 0.16 * R, ey - ry * 1.1 - tilt * 0.05 * R),
                 max(1.2, 0.07 * R), INK, outline=False)
        # lông mày: đuôi ở ngoài, đầu ở trong (mắt trái đối xứng)
        sgn = -1 if k == 0 else 1
        xo, xi = ex - sgn * 0.16 * R, ex + sgn * 0.16 * R
        ctx.set_line_cap(1)
        ctx.set_line_width(max(1.8, 0.12 * R))
        _c(ctx, HAIR)
        ctx.move_to(xo, oy_o * R + 0.04 * R)
        ctx.curve_to(xo + sgn * 0.1 * R, (oy_o - 0.05) * R + 0.04 * R,
                     xi - sgn * 0.1 * R, (oy_i - 0.04) * R + 0.04 * R, xi, oy_i * R + 0.04 * R)
        ctx.stroke()
    if expr in WRINKLE:
        for k in (0, 1):
            y = (-0.52 + 0.08 * k) * R
            _seg(ctx, (-0.05 * R, y), (0.2 * R, y), max(0.9, 0.05 * R), shade(HAIR, 1.4), outline=False)


def _mouth(ctx, R, mouth, expr):
    if expr in ("shout", "fear") and mouth in ("X", "I", "E", "U", "F"):
        mouth = "O" if expr == "shout" else "A"
    mx, my = MX * R, 0.50 * R
    w = 0.26 * R
    dyc = CORNER.get(expr, 0.0) * R
    lw = max(1.5, 0.1 * R)
    if expr == "smile" and mouth in ("X", "E", "I"):
        ctx.set_line_cap(1)
        ctx.set_line_width(lw * 1.4)
        _c(ctx, INK)
        ctx.move_to(mx - w, my - 0.04 * R)
        ctx.curve_to(mx - w / 3, my + 0.16 * R, mx + w / 3, my + 0.16 * R, mx + w, my - 0.04 * R)
        ctx.stroke()
        return
    if mouth == "X":
        ctx.set_line_cap(1)
        ctx.set_line_width(lw * 1.5)
        _c(ctx, INK)
        ctx.move_to(mx - w, my + dyc)
        ctx.curve_to(mx - w / 3, my, mx + w / 3, my, mx + w, my + dyc)
        ctx.stroke()
    elif mouth == "A":
        _ell(ctx, mx, my, 0.22 * R, 0.27 * R, DARKMOUTH, lw=lw)
        _poly(ctx, [(mx - 0.17 * R, my - 0.23 * R), (mx + 0.17 * R, my - 0.23 * R),
                    (mx + 0.17 * R, my - 0.11 * R), (mx - 0.17 * R, my - 0.11 * R)], TEETH, outline=False)
        _ell(ctx, mx, my + 0.16 * R, 0.13 * R, 0.07 * R, LIP, outline=False)
    elif mouth == "E":
        _ell(ctx, mx, my, 0.28 * R, 0.14 * R, DARKMOUTH, lw=lw)
        _poly(ctx, [(mx - 0.21 * R, my - 0.11 * R), (mx + 0.21 * R, my - 0.11 * R),
                    (mx + 0.21 * R, my - 0.03 * R), (mx - 0.21 * R, my - 0.03 * R)], TEETH, outline=False)
    elif mouth == "I":
        _ell(ctx, mx, my, 0.34 * R, 0.08 * R, DARKMOUTH, lw=lw)
    elif mouth == "O":
        _ell(ctx, mx, my, 0.18 * R, 0.23 * R, DARKMOUTH, lw=lw)
        _ell(ctx, mx, my + 0.12 * R, 0.1 * R, 0.07 * R, LIP, outline=False)
    elif mouth == "U":
        _ell(ctx, mx, my, 0.12 * R, 0.14 * R, LIP, lw=lw)
        _ell(ctx, mx, my, 0.06 * R, 0.07 * R, DARKMOUTH, outline=False)
    elif mouth == "F":
        _poly(ctx, [(mx - 0.2 * R, my - 0.08 * R), (mx + 0.2 * R, my - 0.08 * R),
                    (mx + 0.2 * R, my + 0.02 * R), (mx - 0.2 * R, my + 0.02 * R)], TEETH, lw=0.9)
        _ell(ctx, mx, my + 0.1 * R, 0.2 * R, 0.1 * R, LIP, lw=lw)


def _face(ctx, R, expr, mouth, pal):
    S = pal["skin"]
    # tai + búi tóc sau đầu, nằm ở mép trái nên không giống con mắt
    _ell(ctx, -0.93 * R, 0.08 * R, 0.14 * R, 0.22 * R, pal["skin_dk"], lw=max(0.8, 0.04 * R))
    _circle(ctx, -0.80 * R, -0.52 * R, 0.26 * R, HAIR, lw=1.0)
    _circle(ctx, 0, 0, R, S)
    _ell(ctx, -0.32 * R, -0.3 * R, 0.5 * R, 0.36 * R, pal["skin_lt"], outline=False, a=0.6)
    _ell(ctx, -0.2 * R, -0.12 * R, 0.3 * R, 0.22 * R, pal["skin_lt"], outline=False, a=0.3)
    ctx.new_path()
    ctx.set_line_cap(1)
    ctx.set_line_width(0.3 * R)
    _c(ctx, HAIR)
    ctx.arc(0, 0, 0.84 * R, math.radians(185), math.radians(340))
    ctx.stroke()
    _seg(ctx, (-0.6 * R, -0.74 * R), (-0.1 * R, -0.88 * R), 1.2, mix(HAIR, (1, 1, 1), 0.2), outline=False)
    # khăn đỏ quấn trán, buộc ra sau
    ctx.new_path()
    ctx.set_line_width(0.13 * R)
    _c(ctx, pal["band"])
    ctx.arc(0, 0, 0.7 * R, math.radians(195), math.radians(340))
    ctx.stroke()
    a = math.radians(195)
    _seg(ctx, (0.7 * R * math.cos(a), 0.7 * R * math.sin(a)), (-1.12 * R, 0.12 * R),
         max(1.5, 0.1 * R), pal["band"])
    _eyes(ctx, R, expr)
    # mũi ở giữa-phải mặt, hơi nhô
    _seg(ctx, (0.5 * R, -0.08 * R), (0.58 * R, 0.1 * R), max(1.0, 0.06 * R), mix(S, HILITE, 0.2), outline=False)
    _poly(ctx, [(0.56 * R, 0.0), (0.76 * R, 0.2 * R), (0.52 * R, 0.24 * R)], shade(S, 0.88), lw=0.8)
    _circle(ctx, 0.58 * R, 0.22 * R, 0.035 * R, INK, outline=False)
    # bóng hàm phải
    ctx.save()
    ctx.arc(0, 0, R, 0, TAU)
    ctx.clip()
    _ell(ctx, 0.75 * R, 0.55 * R, 0.5 * R, 0.7 * R, shade(S, 0.6), outline=False, a=0.3)
    ctx.restore()
    _mouth(ctx, R, mouth, expr)
    ctx.arc(0, 0, R, 0, TAU)
    ctx.set_line_width(max(1.0, 0.07 * R))
    _c(ctx, INK)
    ctx.stroke()


# ---------------------------------------------------------------- dùi đục thuyền
def _chisel(ctx, hand, ang, pal):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    base = (hand[0] + d[0] * 6, hand[1] + d[1] * 6)
    tip = (hand[0] + d[0] * 20, hand[1] + d[1] * 20)
    _seg(ctx, (hand[0] - d[0] * 8, hand[1] - d[1] * 8), base, 4.5, WOOD)
    _poly(ctx, [(base[0] + n[0] * 2.2, base[1] + n[1] * 2.2), tip,
                (base[0] - n[0] * 2.2, base[1] - n[1] * 2.2)], IRON, lw=1.0)
    _circle(ctx, hand[0], hand[1], 3.8, pal["skin"], lw=1)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, pal, anim, ph, expr, mouth):
    S = pal["skin"]
    if anim == "chisel":
        k = max(0.0, math.sin(TAU * ph))
        p = pose("idle", ph, "thrust")
        p["armF"] = (30 + 55 * k, 40 - 25 * k)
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
    _seg(ctx, sh, neck, 10, shade(S, 0.9))
    _poly(ctx, [TL, TR, SR, SL], S)
    _poly(ctx, [hip, TR, SR, sh], shade(S, 0.74), outline=False)
    _seg(ctx, (sh[0] - 6, sh[1] + 4), (hip[0] - 7, hip[1] - 6), 2.0, mix(S, HILITE, 0.4), outline=False)
    for dy in (-24, -14):
        _seg(ctx, (hip[0] + 1, hip[1] + dy), (hip[0] + 5, hip[1] + dy + 1), 1.0, shade(S, 0.6), outline=False)
    _poly(ctx, [TL, TR, (hip[0] + 14, hip[1] + 18), (hip[0] - 14, hip[1] + 18)], BLUE, lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), 3, pal["belt"], outline=False)
    leg(p["legF"], False)
    ctx.save()
    ctx.translate(head[0], head[1])
    _face(ctx, 11, expr, mouth, pal)
    ctx.restore()
    hF, aF = arm(p["armF"], S)
    _chisel(ctx, hF, aF, pal)
    ctx.restore()


def _torso_path(ctx):
    ctx.new_path()
    ctx.move_to(-26, -12)
    ctx.curve_to(-48, -8, -58, 8, -56, 28)
    ctx.curve_to(-56, 40, -55, 50, -54, 58)
    ctx.curve_to(-20, 66, 20, 66, 54, 58)
    ctx.curve_to(55, 50, 56, 40, 56, 28)
    ctx.curve_to(58, 8, 48, -8, 26, -12)
    ctx.close_path()


# ---------------------------------------------------------------- cận cảnh nửa người
def _bust(ctx, pal, ph, expr, mouth):
    S = pal["skin"]
    ctx.translate(0, math.sin(TAU * ph) * 1.2)
    _poly(ctx, [(-13, -2), (13, -2), (14, -30), (-14, -30)], shade(S, 0.8), lw=1.5)
    _poly(ctx, [(-28, -12), (-14, -30), (14, -30), (28, -12)], shade(S, 0.9), lw=1.2)
    _ell(ctx, 5, -26, 17, 6, shade(S, 0.55), outline=False, a=0.8)
    _torso_path(ctx)
    _c(ctx, S); ctx.fill_preserve(); ctx.set_line_width(2.2); _c(ctx, INK); ctx.stroke()
    ctx.save()
    _torso_path(ctx)
    ctx.clip()
    # mặt khuất bên phải
    ctx.new_path()
    ctx.move_to(4, -14); ctx.line_to(60, -14); ctx.line_to(60, 70); ctx.line_to(4, 70); ctx.close_path()
    _c(ctx, shade(S, 0.76)); ctx.fill()
    # dải sáng bên trái
    ctx.new_path()
    ctx.move_to(-60, -14); ctx.line_to(-30, -14); ctx.curve_to(-40, 20, -40, 40, -34, 70)
    ctx.line_to(-60, 70); ctx.close_path()
    _c(ctx, mix(S, HILITE, 0.22)); ctx.fill()
    _ell(ctx, -15, 26, 14, 9, shade(S, 0.92), outline=False, a=0.9)
    _ell(ctx, 16, 26, 14, 9, shade(S, 0.8), outline=False, a=0.9)
    _seg(ctx, (-22, 20), (-6, 32), 1.8, shade(S, 0.6), outline=False)
    _seg(ctx, (22, 20), (6, 32), 1.8, shade(S, 0.6), outline=False)
    _seg(ctx, (-34, 8), (-20, -2), 2.2, mix(S, HILITE, 0.4), outline=False)
    _seg(ctx, (0, 38), (0, 60), 1.2, shade(S, 0.7), outline=False)
    for dx in (-14, 14):
        _seg(ctx, (dx - 5, 46), (dx + 5, 48), 1.3, shade(S, 0.65), outline=False)
    # dải thắt lưng xanh chéo, nằm trong thân nhờ clip
    A, B = (-50, -6), (50, 64)
    dx, dy = B[0] - A[0], B[1] - A[1]
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    nx, ny = -uy * 8, ux * 8
    _poly(ctx, [(A[0] + nx + 4, A[1] + ny + 4), (B[0] + nx + 4, B[1] + ny + 4),
                (B[0] - nx + 4, B[1] - ny + 4), (A[0] - nx + 4, A[1] - ny + 4)], (0, 0, 0), outline=False)
    _poly(ctx, [(A[0] + nx, A[1] + ny), (B[0] + nx, B[1] + ny), (B[0] - nx, B[1] - ny), (A[0] - nx, A[1] - ny)], BLUE)
    _seg(ctx, (A[0] - ux * 2, A[1] - uy * 2), (B[0] + ux * 2, B[1] + uy * 2), 1.8, pal["belt"], outline=False)
    ctx.restore()
    _torso_path(ctx)
    ctx.set_line_width(2.2); _c(ctx, INK); ctx.stroke()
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
