# -*- coding: utf-8 -*-
"""NV073 - Lý Nhân Tông (1075): cậu bé hoàng đế mặc long bào vàng, vẽ bằng cairo kiểu cắt giấy.
Ánh sáng: một nguồn chính phía trên-trái (buổi sáng), mặt phải đổ bóng; bóng dưới chân cố định trên đất.
Không chữ Latin, không máu. Chỉ dùng math và các hàm tiện ích của engine.rig."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV073", "ten": "Lý Nhân Tông", "height": 0.8}

TAU = math.tau
INK = OUTLINE
ROBE = hex2rgb("#F1C40F")
HAIR = (0.07, 0.05, 0.04)
HAT = (0.09, 0.08, 0.08)
WHITE = (0.97, 0.96, 0.92)
MOUTH_IN = (0.30, 0.07, 0.07)
NOSE = (0.45, 0.30, 0.20)
BOOT = (0.12, 0.09, 0.07)

# khẩu hình: (độ mở, độ rộng môi theo R, môi tròn)
VIS = {
    "X": (0.00, 0.26, False),
    "A": (0.98, 0.30, False),
    "E": (0.42, 0.48, False),
    "I": (0.16, 0.52, False),
    "O": (0.80, 0.22, True),
    "U": (0.38, 0.15, True),
    "F": (0.14, 0.26, False),
}

EXPR = {
    "neutral":    dict(eye=0.12, lid=None, brow=(0.00, 0.00), corner=0.05, open=0.0),
    "angry":      dict(eye=0.10, lid=(-0.02, -0.16), brow=(0.12, -0.06), corner=-0.22, open=0.0),
    "determined": dict(eye=0.08, lid=(-0.10, -0.10), brow=(0.04, 0.04), corner=-0.04, open=0.0),
    "sad":        dict(eye=0.10, lid=(-0.16, -0.04), brow=(-0.12, 0.02), corner=-0.30, open=0.0),
    "shout":      dict(eye=0.15, lid=(-0.02, -0.14), brow=(0.10, -0.08), corner=-0.05, open=0.6),
    "smile":      dict(eye=0.00, lid=None, brow=(-0.03, -0.03), corner=0.38, open=0.0),
    "fear":       dict(eye=0.18, lid=None, brow=(-0.14, -0.14), corner=-0.10, open=0.35),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _fillpath(ctx, rgb, line=2.0):
    _c(ctx, rgb)
    ctx.fill_preserve()
    ctx.set_line_width(line)
    _c(ctx, INK)
    ctx.stroke()


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _ell(ctx, x, y, rx, ry, rgb, line=1.5, outline=True):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    if outline:
        _fillpath(ctx, rgb, line)
    else:
        _c(ctx, rgb)
        ctx.fill()


def _shadow(ctx, rx, a=0.28):
    """Bóng đổ dưới chân: ellipse dẹt, gọi TRƯỚC mọi phép xoay để luôn nằm phẳng trên đất."""
    ctx.save()
    ctx.scale(rx, 6)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.10, 0.07, 0.04, a)
    ctx.fill()


def _lit_poly(ctx, pts, lit, dark, shadow_x, line=2.0):
    """Mảng sáng phẳng; phần bên phải đổ bóng bằng hai dải mờ dần; rim sáng trên-trái rõ hơn."""
    _path(ctx, pts)
    _fillpath(ctx, lit, line)
    ctx.save()
    _path(ctx, pts)
    ctx.clip()
    for k, a in ((0, 0.22), (6, 0.22), (12, 0.22)):
        ctx.rectangle(shadow_x + k, -300, 400, 400)
        _c(ctx, dark, a)
        ctx.fill()
    ctx.set_line_width(2.2)
    ctx.move_to(pts[0][0] + 2, pts[0][1] + 4)
    ctx.line_to(pts[-1][0] + 2, pts[-1][1] - 2)
    _c(ctx, (1, 1, 0.9), 0.6)
    ctx.stroke()
    ctx.restore()


def _crown(ctx, cx, b, w, trim, ph):
    """Mũ cánh chuồn đen son, dải vàng, hai dải lụa bay về sau; bóng mũ đổ lên trán."""
    hw = w * 0.5
    s = math.sin(TAU * ph)
    # bóng mũ đổ xuống trán (nguồn sáng trên-trái nên lệch sang phải)
    ctx.save()
    ctx.translate(cx + hw * 0.08, b + 0.07 * w)
    ctx.scale(hw * 0.92, 0.10 * w)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.25, 0.12, 0.05, 0.38)
    ctx.fill()
    _seg(ctx, (cx - hw * 0.4, b - 0.3 * w), (cx - hw * 1.2 + 4 * s, b + 0.45 * w), 2.2, trim)
    _seg(ctx, (cx + hw * 0.2, b - 0.3 * w), (cx + hw * 0.9 - 3 * s, b + 0.40 * w), 2.2, trim)
    _poly(ctx, [(cx - hw * 0.7, b - 0.10 * w), (cx - hw * 1.35, b - 0.24 * w),
                (cx - hw * 1.30, b + 0.02 * w), (cx - hw * 0.7, b + 0.02 * w)], HAT, lw=1.5)
    _poly(ctx, [(cx + hw * 0.7, b - 0.10 * w), (cx + hw * 1.35, b - 0.24 * w),
                (cx + hw * 1.30, b + 0.02 * w), (cx + hw * 0.7, b + 0.02 * w)], HAT, lw=1.5)
    _poly(ctx, [(cx - hw, b), (cx - hw * 0.8, b - 0.42 * w), (cx, b - 0.55 * w),
                (cx + hw * 0.8, b - 0.42 * w), (cx + hw, b)], HAT, lw=1.5)
    _seg(ctx, (cx - hw * 0.5, b - 0.22 * w), (cx - hw * 0.45, b - 0.45 * w), 1.2, (0.5, 0.45, 0.4), outline=False)
    _seg(ctx, (cx - hw, b - 0.02 * w), (cx + hw, b - 0.02 * w), 3, trim)


def _face(ctx, cx, cy, R, expr, mouth, skin):
    """Khuôn mặt trẻ em: tóc đen, tai, má hồng, mắt, lông mày, mũi, miệng."""
    p = EXPR[expr]
    for sg in (-1, 1):
        _ell(ctx, cx + sg * 0.92 * R, cy + 0.10 * R, 0.18 * R, 0.25 * R, skin, 1.2)
    _circle(ctx, cx, cy - 0.20 * R, R * 1.0, HAIR)
    _circle(ctx, cx, cy + 0.05 * R, R * 0.93, skin)
    ctx.save()
    ctx.arc(cx, cy + 0.05 * R, R * 0.93, 0, TAU)
    ctx.clip()
    ctx.save()
    ctx.translate(cx - 0.35 * R, cy - 0.25 * R)
    ctx.scale(0.62 * R, 0.5 * R)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, mix(skin, (1, 1, 0.95), 0.25), 0.85)
    ctx.fill()
    # mặt phải đổ bóng hai lớp
    for k, a in ((0.42, 0.14), (0.66, 0.14)):
        ctx.rectangle(cx + k * R, cy - R, R, 2.2 * R)
        _c(ctx, shade(skin, 0.55), a)
        ctx.fill()
    ctx.restore()
    for sg in (-1, 1):
        _ell(ctx, cx + sg * 0.52 * R, cy + 0.24 * R, 0.15 * R, 0.08 * R, (0.95, 0.45, 0.40), 0, False)
    ey = cy
    by = cy - 0.24 * R
    for sg in (-1, 1):
        ex = cx + sg * 0.36 * R
        if expr == "smile":
            ctx.set_line_cap(1)
            ctx.arc(ex, ey + 0.02 * R, 0.13 * R, math.radians(225), math.radians(315))
            ctx.set_line_width(0.09 * R)
            _c(ctx, INK)
            ctx.stroke()
        else:
            ry = p["eye"] * R
            if expr == "fear":
                _ell(ctx, ex, ey, 0.19 * R, 0.21 * R, WHITE, 1.0)
            _ell(ctx, ex, ey, 0.13 * R, max(ry, 0.09 * R), (0.05, 0.03, 0.02), 0, False)
            _circle(ctx, ex + 0.04 * R, ey - ry * 0.4, 0.035 * R, WHITE, outline=False)
            if p["lid"]:
                lin, lout = p["lid"]
                _seg(ctx, (ex - sg * 0.14 * R, ey + lin * R), (ex + sg * 0.16 * R, ey + lout * R),
                     0.08 * R, INK, outline=False)
        bi, bo = p["brow"]
        _seg(ctx, (cx + sg * 0.16 * R, by + bi * R), (cx + sg * 0.44 * R, by + bo * R),
             0.08 * R, HAIR, outline=False)
    _seg(ctx, (cx + 0.02 * R, cy + 0.10 * R), (cx + 0.07 * R, cy + 0.24 * R), 0.07 * R, NOSE, outline=False)
    _mouth(ctx, cx, cy + 0.44 * R, R, mouth, expr)


def _mouth(ctx, cx, my, R, mouth, expr):
    op, wd, rnd = VIS.get(mouth, VIS["X"])
    p = EXPR[expr]
    op = max(op, p["open"])
    hw = wd * R * 0.5
    H = op * 0.52 * R
    c = p["corner"] * R * 0.5
    lw = max(1.0, 0.07 * R)
    if rnd:
        _ell(ctx, cx, my, hw * 0.95, H * 0.5 + 0.05 * R, MOUTH_IN, line=lw)
        return
    L = (cx - hw, my - c)
    Rt = (cx + hw, my - c)
    ctx.move_to(*L)
    ctx.curve_to(cx - hw * 0.4, my - H * 0.5, cx + hw * 0.4, my - H * 0.5, *Rt)
    ctx.curve_to(cx + hw * 0.4, my + H * 0.5, cx - hw * 0.4, my + H * 0.5, *L)
    ctx.close_path()
    if H > 0.03 * R:
        _c(ctx, MOUTH_IN)
        ctx.fill_preserve()
    ctx.set_line_width(lw)
    _c(ctx, INK)
    ctx.stroke()
    if mouth in ("F", "I", "E") and H > 0:
        _poly(ctx, [(cx - hw * 0.6, my - H * 0.5 + 0.01 * R), (cx + hw * 0.6, my - H * 0.5 + 0.01 * R),
                    (cx + hw * 0.6, my - H * 0.5 + 0.09 * R), (cx - hw * 0.6, my - H * 0.5 + 0.09 * R)],
              WHITE, lw=0.8)


def _dragon(ctx, cx, cy, s, trim, flip=1):
    """Họa tiết rồng mây thêu vàng: viền đen mảnh bao quanh nét vàng dày để đọc được ở cỡ nhỏ."""
    ctx.set_line_cap(1)
    pts = [(-1.6, 0.0), (-0.6, -0.9), (0.4, -0.4), (0.9, 0.5), (0.1, 0.9), (-0.7, 0.4)]
    w = max(1.6, 0.7 * s)
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        _seg(ctx, (cx + a[0] * s * flip, cy + a[1] * s), (cx + b[0] * s * flip, cy + b[1] * s),
             w, trim, outline=True)
    _circle(ctx, cx + 0.9 * s * flip, cy + 0.5 * s, 0.42 * s, trim, lw=1.2)
    _c(ctx, INK, 0.8)
    ctx.arc(cx - 0.2 * s * flip, cy - 0.2 * s, 0.5 * s, math.radians(200), math.radians(340))
    ctx.set_line_width(max(0.9, 0.14 * s)); ctx.stroke()


def _sleeve(ctx, sh, ang, col, trim, skin):
    """Tay áo rộng rủ: hình thang loe ở cổ tay, kèm bàn tay."""
    hand = _pt(sh, ang, 30)
    mid = _pt(sh, ang, 14)
    nx, ny = -math.sin(math.radians(ang)), math.cos(math.radians(ang))
    pts = [(sh[0] - nx * 5, sh[1] - ny * 5), (sh[0] + nx * 5, sh[1] + ny * 5),
           (mid[0] + nx * 8, mid[1] + ny * 8), (hand[0] + nx * 11, hand[1] + ny * 11),
           (hand[0] - nx * 11, hand[1] - ny * 11), (mid[0] - nx * 8, mid[1] - ny * 8)]
    _poly(ctx, pts, col, lw=1.8)
    cuff = _pt(sh, ang, 24)
    _seg(ctx, _pt(sh, ang, 22), cuff, 2.5, trim, outline=False)
    _circle(ctx, hand[0], hand[1] + 2, 3.8, skin, lw=1.0)


def _full(ctx, kit, anim, ph, expr, mouth):
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    belt = hex2rgb(kit.get("mau_co", "#795548"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    lit = mix(ROBE, (1, 1, 0.9), 0.30)
    dark = shade(ROBE, 0.70)
    s = math.sin(TAU * ph)
    walk = anim in ("walk", "run")
    run = anim == "run"
    bob = (3.5 if run else 2.5) * abs(s) if walk else (0.8 * s if anim == "idle" else 0.0)
    lean = 6.0 if run else (2.5 if walk else 0.0)
    katk = 0.0
    if anim == "attack":
        katk = math.sin(math.pi * min(1.0, ph / 0.6)) if ph < 0.6 else 0.0
        lean = 3 + 7 * katk
    fall = min(1.0, ph * 1.3) if anim == "die" else (1.0 if anim == "dead" else 0.0)

    _shadow(ctx, 36 if not fall else 46, 0.28 if not fall else 0.18)
    if fall:
        # xoay quanh gót rồi nâng thân lên để nằm trên mặt đất, không chìm
        ctx.translate(-12 * fall, -20 * fall)
        ctx.rotate(-math.pi / 2 * fall)

    def P(x, y):
        return (x + lean * (-y) / 92.0, y)

    shY, hipY, headY, R = -66 - bob, -40 - bob, -84 - bob, 15.0

    # chân: ủng tối lộ dưới vạt áo, bước dài hơn
    if (walk or anim == "idle" or anim == "attack") and not fall:
        amp = 13 if run else 9
        for x, sw in ((-7, s), (7, -s)):
            if anim == "attack":
                fx = x + (8 if x > 0 else -8)
                lift = 0.0
            else:
                fx = x + amp * sw * (1.0 if walk else 0.0)
                lift = max(0.0, -sw) * (7 if walk else 0)
            _seg(ctx, (fx, -16), (fx, -7 - lift), 5, shade(ROBE, 0.45), outline=False)
            _poly(ctx, [(fx - 4, -8 - lift), (fx + 8, -8 - lift), (fx + 8, 0 - lift), (fx - 4, 0 - lift)],
                  BOOT, lw=1.2)

    # tay xa
    if anim == "attack":
        far_ang = 15 + 20 * katk
    elif walk:
        far_ang = 8 - 16 * s
    elif fall:
        far_ang = 75
    else:
        far_ang = -4
    shF = P(-9, shY + 2)
    _sleeve(ctx, shF, far_ang, shade(ROBE, 0.62), shade(trim, 0.8), skin)

    _seg(ctx, P(0, shY - 4), P(0, headY + 6), 6, skin, outline=False)

    # thân long bào: vạt xòe, đung đưa theo bước
    hem = 3.5 * s if walk else 0.0
    hy = -8
    pts = [P(-8, shY - 2), P(8, shY - 2), P(14, hipY), P(22 + hem, hy),
           P(-22 + hem, hy), P(-14, hipY)]
    _lit_poly(ctx, pts, lit, dark, shadow_x=4.0, line=2.0)
    _dragon(ctx, *P(-4, shY + 14), 4.2, trim, 1)
    _dragon(ctx, *P(6, shY + 26), 3.2, trim, -1)
    _seg(ctx, P(-22 + hem, hy - 2), P(22 + hem, hy - 2), 3.6, trim)
    _poly(ctx, [P(-8, shY - 2), P(8, shY - 2), P(0, shY + 9)], trim, lw=1.2)
    _seg(ctx, P(-14, hipY - 3), P(14, hipY - 3), 5.5, belt)

    hc = P(0, headY)
    _face(ctx, hc[0], hc[1], R, expr, mouth, skin)
    _crown(ctx, hc[0], hc[1] - R * 0.85, 28, trim, ph)

    # tay gần
    if anim == "attack":
        near_ang = 80 + 55 * katk
    elif walk:
        near_ang = 8 + 16 * (-s)
    elif fall:
        near_ang = 100
    else:
        near_ang = 22
    shN = P(9, shY + 2)
    _sleeve(ctx, shN, near_ang, lit, trim, skin)


def _bust(ctx, kit, ph, expr, mouth):
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    belt = hex2rgb(kit.get("mau_co", "#795548"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    lit = mix(ROBE, (1, 1, 0.9), 0.30)
    dark = shade(ROBE, 0.70)
    br = 1.2 * math.sin(TAU * ph)
    _seg(ctx, (0, -16 + br), (0, -36), 16, skin, outline=False)
    pts = [(-12, -16 + br), (12, -16 + br), (30, -14 + br), (46, -6 + br), (56, 14 + br),
           (60, 70), (-60, 70), (-56, 14 + br), (-46, -6 + br), (-30, -14 + br)]
    _lit_poly(ctx, pts, lit, dark, shadow_x=4.0, line=2.2)
    for sg in (-1, 1):
        _poly(ctx, [(sg * 44, -4 + br), (sg * 56, 14 + br), (sg * 62, 62), (sg * 46, 62), (sg * 40, 14 + br)],
              shade(ROBE, 0.9 if sg > 0 else 0.8), lw=2.0)
        _seg(ctx, (sg * 47, 58), (sg * 60, 58), 3, trim, outline=False)
    _dragon(ctx, -16, 14 + br, 6, trim, 1)
    _dragon(ctx, 18, 34 + br, 5, trim, -1)
    _poly(ctx, [(-12, -16 + br), (12, -16 + br), (0, 4 + br)], trim, lw=1.5)
    _seg(ctx, (-56, 52 + br), (56, 52 + br), 9, belt)
    _seg(ctx, (-56, 68), (56, 68), 3.5, trim)
    _face(ctx, 0, -42, 23, expr, mouth, skin)
    _crown(ctx, 0, -42 - 23 * 0.85 + br * 0.3, 44, trim, ph)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Lý Nhân Tông. view="full" (gốc chạm đất) hoặc "bust" (gốc giữa ngực)."""
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in VIS:
        mouth = "X"
    if anim not in ("idle", "walk", "run", "attack", "die", "dead"):
        anim = "idle"
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        h = META["height"]
        ctx.scale(h, h)
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
