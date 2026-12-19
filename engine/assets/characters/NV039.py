# -*- coding: utf-8 -*-
"""NV039 Phùng An (trẻ, con Phùng Hưng, khởi nghĩa thế kỷ 8). Vẽ cutout bằng cairo.
Toàn thân: gốc tại điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
Cận cảnh (bust): gốc giữa ngực, đầu cao khoảng 60 đơn vị."""
import math
from engine.rig import _seg, _poly, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV039", "ten": "Phùng An", "height": 0.86}

TAU = math.tau
COAT = (0.36, 0.25, 0.17)        # ngựa hạt dẻ
IRON = (0.80, 0.80, 0.83)
WOOD = (0.42, 0.28, 0.16)
RATTAN = (0.62, 0.48, 0.25)
DARK = (0.08, 0.05, 0.04)
TEETH = (0.95, 0.92, 0.85)
MOUTH_IN = (0.22, 0.06, 0.05)
LIGHT_DIR = (-0.6, -0.8)         # nguồn sáng ở phía trên bên trái (giờ buổi sáng)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, cx, cy, rx, ry, rgb, outline=True, lw=1.8):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _cols(kit):
    cloth = hex2rgb(kit.get("mau_ao", "#4E342E"))
    return {
        "skin": hex2rgb(kit.get("mau_da", "#B07A4F")),
        "cloth": cloth,
        "pants": shade(cloth, 0.6),
        "trim": hex2rgb(kit.get("mau_vien", "#FF7043")),
        "dark": hex2rgb(kit.get("mau_giap", "#3E2723")),
        "saddle": hex2rgb(kit.get("mau_co", "#3E2723")),
        "wrap": mix(hex2rgb(kit.get("mau_giap", "#3E2723")), (0, 0, 0), 0.5),
    }


# ---------------------------------------------------------------- khuôn mặt
def _face(ctx, hx, hy, r, expr, mouth, skin):
    """Tọa độ chuẩn hóa theo bán kính r; mặt quay sang phải."""
    def P(x, y):
        return (hx + x * r, hy + y * r)

    lw = max(1.0, 0.12 * r)
    # ---- lông mày: góc theo cảm xúc (đầu trong = phía mũi = bên phải)
    by = {"angry": (-0.40, -0.22), "sad": (-0.28, -0.40), "fear": (-0.44, -0.44),
          "shout": (-0.42, -0.42), "determined": (-0.31, -0.31),
          "smile": (-0.36, -0.36)}.get(expr, (-0.33, -0.33))
    for ex in (0.08, 0.45):
        _seg(ctx, P(ex - 0.14, by[0]), P(ex + 0.14, by[1]), lw * 1.1, DARK, outline=False)
    # ---- mắt
    for ex in (0.08, 0.45):
        cx, cy = P(ex, -0.10)
        if expr == "smile":   # mắt cong cười ∩
            ctx.move_to(cx - 0.14 * r, cy + 0.03 * r)
            ctx.curve_to(cx - 0.05 * r, cy - 0.12 * r, cx + 0.05 * r, cy - 0.12 * r, cx + 0.14 * r, cy + 0.03 * r)
            ctx.set_line_width(lw); _c(ctx, DARK); ctx.stroke()
            continue
        er = 0.11 * r * (1.35 if expr in ("fear", "shout") else 1.0)
        ctx.arc(cx, cy, er, 0, TAU)
        _c(ctx, DARK); ctx.fill()
        if expr in ("angry", "determined"):   # mi mắt xuống
            _seg(ctx, (cx - er * 1.3, cy - er * 0.9), (cx + er * 1.3, cy - er * 0.2),
                 lw * 1.2, skin, outline=False)
            _seg(ctx, (cx - er * 1.3, cy - er * 0.9), (cx + er * 1.3, cy - er * 0.2), lw * 0.6, DARK, outline=False)
        if expr == "sad":
            _seg(ctx, (cx - er, cy - er * 0.9), (cx + er, cy - er * 1.4), lw * 0.7, DARK, outline=False)
    # ---- mũi
    _seg(ctx, P(0.60, -0.05), P(0.68, 0.16), max(1.0, 0.13 * r), shade(skin, 0.8), outline=False)

    # ---- miệng (khẩu hình tiếng Việt)
    mx, my = P(0.36, 0.45)
    if mouth == "X" or mouth is None:
        s = {"smile": 1, "sad": -1, "shout": 0, "fear": 0}.get(expr, 0)
        if expr in ("shout", "fear"):
            _ell(ctx, mx, my, 0.16 * r, 0.20 * r, MOUTH_IN, outline=False)
        else:
            ctx.move_to(mx - 0.2 * r, my - 0.08 * r * s)
            ctx.curve_to(mx - 0.06 * r, my + 0.16 * r * s, mx + 0.06 * r, my + 0.16 * r * s,
                         mx + 0.2 * r, my - 0.08 * r * s)
            ctx.set_line_width(lw * 1.1); _c(ctx, DARK); ctx.stroke()
    elif mouth == "A":   # a, ă, â: há to
        _ell(ctx, mx, my, 0.17 * r, 0.24 * r, MOUTH_IN, outline=False)
        _ell(ctx, mx, my + 0.12 * r, 0.09 * r, 0.05 * r, (0.7, 0.3, 0.3), outline=False)
    elif mouth == "E":   # e, ê: miệng vừa, mép kéo
        _ell(ctx, mx, my, 0.24 * r, 0.13 * r, MOUTH_IN, outline=False)
    elif mouth == "I":   # i, y: mép kéo ngang
        _ell(ctx, mx, my, 0.27 * r, 0.07 * r, MOUTH_IN, outline=False)
    elif mouth == "O":   # o, ô, ơ: tròn
        _ell(ctx, mx, my, 0.13 * r, 0.14 * r, MOUTH_IN, outline=False)
    elif mouth == "U":   # u, ư: môi chu tròn nhỏ
        _ell(ctx, mx + 0.02 * r, my, 0.10 * r, 0.09 * r, shade(skin, 0.7), outline=True, lw=lw)
        _ell(ctx, mx + 0.02 * r, my, 0.05 * r, 0.04 * r, MOUTH_IN, outline=False)
    elif mouth == "F":   # ph, v: răng trên chạm môi dưới
        ctx.rectangle(mx - 0.2 * r, my - 0.12 * r, 0.4 * r, 0.10 * r)
        _c(ctx, TEETH); ctx.fill_preserve(); ctx.set_line_width(lw * 0.6); _c(ctx, OUTLINE); ctx.stroke()
        _ell(ctx, mx, my + 0.02 * r, 0.20 * r, 0.07 * r, mix(skin, DARK, 0.45), lw=lw * 0.7)


def _head(ctx, hx, hy, r, expr, mouth, c):
    """Đầu + tai + khăn đen (headwrap) + mặt."""
    _ell(ctx, hx, hy, r, r, c["skin"], lw=1.8)
    _ell(ctx, hx - 0.18 * r, hy + 0.05 * r, 0.22 * r, 0.25 * r, shade(c["skin"], 0.8), lw=1.2)
    _face(ctx, hx, hy, r, expr, mouth, c["skin"])
    # khăn đen buộc đầu, mép dưới ngang lông mày
    cap = [(-1.05, 0.0), (-0.82, -0.72), (0.0, -1.12), (0.78, -0.78), (1.02, -0.02),
           (0.82, -0.44), (0.0, -0.58), (-0.80, -0.40)]
    _poly(ctx, [(hx + x * r, hy + y * r) for x, y in cap], c["wrap"], lw=1.6)
    # đuôi khăn bay về phía sau (phía trái)
    wob = 0.10 * r * math.sin(TAU * 0.0)
    _seg(ctx, (hx - 0.8 * r, hy - 0.5 * r), (hx - 1.9 * r, hy - 0.2 * r + wob), max(2.0, 0.34 * r), c["wrap"])
    _seg(ctx, (hx - 1.9 * r, hy - 0.2 * r + wob), (hx - 2.3 * r, hy + 0.35 * r), max(1.6, 0.24 * r), c["wrap"])


# ---------------------------------------------------------------- vũ khí, khiên
def _sword(ctx, hand, ang):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    grip_end = (hand[0] + d[0] * 7, hand[1] + d[1] * 7)
    _seg(ctx, hand, grip_end, 3, WOOD)
    _seg(ctx, (grip_end[0] - n[0] * 5, grip_end[1] - n[1] * 5),
         (grip_end[0] + n[0] * 5, grip_end[1] + n[1] * 5), 2, shade(c_trim_ref[0], 1.0))
    tip = (hand[0] + d[0] * 48, hand[1] + d[1] * 48)
    _seg(ctx, grip_end, tip, 3.4, IRON)
    _seg(ctx, grip_end, (grip_end[0] + d[0] * 3, grip_end[1] + d[1] * 3), 1.0, IRON, outline=False)


c_trim_ref = [(1.0, 0.44, 0.26)]  # màu viền (mau_vien) cho chuôi kiếm, cập nhật trong draw


def _shield(ctx, hand):
    cx, cy = hand[0] + 4, hand[1] - 4
    _ell(ctx, cx, cy, 16, 16, RATTAN)
    for rr in (11, 6):
        ctx.arc(cx, cy, rr, 0, TAU)
        ctx.set_line_width(1.2); _c(ctx, (0.40, 0.28, 0.12)); ctx.stroke()
    _ell(ctx, cx, cy, 3.2, 3.2, c_trim_ref[0], outline=False)


# ---------------------------------------------------------------- ngựa
def _horse(ctx, c, ph, run, bob):
    s = math.sin(TAU * ph)
    amp = 34 if run else 0
    nod = 4 * s if run else 0
    far = shade(COAT, 0.75)

    def legs(xs, offs, col):
        for x, off in zip(xs, offs):
            a = amp * math.sin(TAU * (ph + off))
            top = (x, -70 - bob)
            k = _pt(top, a, 36)
            f = _pt(k, a - (30 if a > 0 else 5), 34)
            _seg(ctx, top, k, 9, col)
            _seg(ctx, k, f, 6, col)

    legs((-48, 40), (0.5, 0.0), far)
    ctx.move_to(-70, -92 - bob)
    ctx.curve_to(-95, -80, -98, -50 + 6 * s, -92, -40 + 6 * s)
    ctx.set_line_width(7); _c(ctx, DARK); ctx.stroke()
    _ell(ctx, -5, -88 - bob, 68, 30, COAT)
    _poly(ctx, [(40, -100 - bob), (62, -142 - bob + nod), (80, -136 - bob + nod), (62, -86 - bob)], COAT)
    _poly(ctx, [(62, -146 - bob + nod), (96, -126 - bob + nod), (94, -114 - bob + nod), (66, -124 - bob + nod)], COAT)
    _circle_dot(ctx, 74, -136 - bob + nod)
    legs((-38, 50), (0.0, 0.5), COAT)
    # yên và vải yên
    _poly(ctx, [(-28, -108 - bob), (22, -108 - bob), (18, -94 - bob), (-24, -94 - bob)], c["saddle"])
    _seg(ctx, (-28, -95 - bob), (22, -95 - bob), 3, c["trim"], outline=False)


def _circle_dot(ctx, x, y):
    ctx.arc(x, y, 2, 0, TAU); _c(ctx, DARK); ctx.fill()


# ---------------------------------------------------------------- người (toàn thân)
def _full(ctx, kit, anim, ph, expr, mouth):
    c = _cols(kit)
    c_trim_ref[0] = c["trim"]
    mounted = anim in ("run", "attack")
    p = pose("attack" if anim == "attack" else anim, ph, "slash")
    bob = p["bob"]
    lean = p["lean"]
    # bóng đổ dưới chân (ánh sáng từ trên trái nên bóng đổ về phải)
    ctx.set_source_rgba(0, 0, 0, 0.28)
    ctx.save(); ctx.translate(10 if not mounted else 6, 2); ctx.scale(30 if not mounted else 72, 5)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore(); ctx.fill()

    ctx.save()
    ctx.scale(META["height"], META["height"])
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))

    if mounted:
        hb = (6 if anim == "run" else 3) * abs(math.sin(TAU * ph))
        _horse(ctx, c, ph, anim == "run" or anim == "attack", hb)
        hip = (-6, -122 - hb)
    else:
        hip = (0, -50 - bob)

    def leg(lg, col):
        if mounted:
            k = (hip[0] + 20, hip[1] + 26)
            f = (hip[0] + 24, hip[1] + 48)
        else:
            k = _pt(hip, lg[0], 24)
            f = _pt(k, lg[0] - lg[1], 22)
        _seg(ctx, hip, k, 9, col)
        _seg(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 2), (f[0] + 8, f[1] - 2), (f[0] + 8, f[1] + 3), (f[0] - 3, f[1] + 3)],
              DARK, lw=1)

    lf = math.radians(lean)
    vx, vy = math.sin(lf), -math.cos(lf)              # trục thân hướng lên
    wx, wy = math.cos(lf), math.sin(lf)               # vuông góc với thân
    sh = (hip[0] + 30 * vx, hip[1] + 30 * vy)
    hc = (sh[0] + 12 * vx, sh[1] + 12 * vy)
    hr = 11.0

    def arm(a, col):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 14)
        _seg(ctx, sh, e, 7, col)
        _seg(ctx, e, h, 6, col)
        _ell(ctx, h[0], h[1], 3.2, 3.2, c["skin"], lw=1)
        return h, a[0] + a[1]

    # tay xa + kiếm, chân xa
    hB, aB = arm(p["armB"], shade(c["cloth"], 0.8))
    if anim not in ("die", "dead"):
        _sword(ctx, hB, aB)
    leg(p["legB"], shade(c["pants"], 0.8))

    # thân áo vải thô
    _poly(ctx, [(hip[0] - 11 * wx, hip[1] - 11 * wy), (hip[0] + 11 * wx, hip[1] + 11 * wy),
                (sh[0] + 9 * wx, sh[1] + 9 * wy), (sh[0] - 9 * wx, sh[1] - 9 * wy)], c["cloth"])
    # mảng tối phía sau (ánh sáng từ trái)
    _poly(ctx, [(hip[0] + 3 * wx, hip[1] + 3 * wy), (hip[0] + 11 * wx, hip[1] + 11 * wy),
                (sh[0] + 9 * wx, sh[1] + 9 * wy), (sh[0] + 2 * wx, sh[1] + 2 * wy)], shade(c["cloth"], 0.82), outline=False)
    # dải thắt lưng màu viền
    bm = (hip[0] + 2 * vx, hip[1] + 2 * vy)
    _seg(ctx, (bm[0] - 11 * wx, bm[1] - 11 * wy), (bm[0] + 11 * wx, bm[1] + 11 * wy), 3.2, c["trim"], outline=False)
    # váy áo ngắn
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 14, hip[1] + 14), (hip[0] - 14, hip[1] + 14)],
          shade(c["cloth"], 0.92), lw=1.4)
    leg(p["legF"], c["pants"])

    # đầu (dùng cho cả toàn thân và cận cảnh)
    _head(ctx, hc[0], hc[1], hr, expr, mouth, c)

    # tay gần + khiên
    hF, aF = arm(p["armF"], c["cloth"])
    if anim not in ("die", "dead"):
        _shield(ctx, hF)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, ph, expr, mouth):
    c = _cols(kit)
    c_trim_ref[0] = c["trim"]
    s = math.sin(TAU * ph)
    breath = 1.2 * s
    tilt = 1.5 * math.sin(TAU * ph * 0.5)
    # bóng đổ vai/ngực phía phải (ánh sáng trên trái)
    ctx.set_source_rgba(0, 0, 0, 0.18)
    ctx.rectangle(-75, 58, 150, 6); ctx.fill()
    # cổ
    _poly(ctx, [(-13, -44 + breath), (13, -44 + breath), (15, -26), (-15, -26)], shade(c["skin"], 0.85))
    # thân áo (vai tròn)
    _poly(ctx, [(-72, 62), (-62, -2 + breath), (-45, -22 + breath), (-18, -30), (18, -30),
                (45, -22 + breath), (62, -2 + breath), (72, 62)], c["cloth"], lw=2.2)
    # nửa phải tối (ánh sáng từ trái)
    _poly(ctx, [(18, -30), (45, -22 + breath), (62, -2 + breath), (72, 62), (20, 62)],
          shade(c["cloth"], 0.8), outline=False)
    # cổ áo viền màu
    _poly(ctx, [(-20, -31), (20, -31), (16, -18), (-16, -18)], c["trim"], lw=1.2)
    _seg(ctx, (-60, 30), (60, 30), 2.2, c["dark"], outline=False)
    # đầu lớn
    hr = 26.0
    _head(ctx, tilt, -62 + breath, hr, expr, mouth, c)


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc tại điểm chạm đất.
    view="bust": cận cảnh nửa người, gốc giữa ngực.
    anim: idle | walk | run | attack | die | dead ; ph: 0..1.
    expr: neutral | angry | determined | sad | shout | smile | fear.
    mouth: X | A | E | I | O | U | F."""
    ctx.save()
    ctx.set_line_cap(1)
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, ph % 1.0, expr, mouth)
    else:
        _full(ctx, kit, anim, ph % 1.0, expr, mouth)
    ctx.restore()
