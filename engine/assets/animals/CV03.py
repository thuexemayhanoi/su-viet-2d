# -*- coding: utf-8 -*-
"""CV03 - Voi trắng Bà Triệu (P05).
Cutout 2D bằng cairo. Gốc tọa độ = điểm chạm đất, voi quay mặt sang phải.
100 đơn vị = 1,8 m. Nguồn sáng chính ở trên-trái (buổi sáng), bóng đổ dưới-phải."""
import math
from engine.rig import _seg, _poly, _pt, hex2rgb, shade, mix, OUTLINE, draw_human

TAU = math.tau
META = {"id": "CV03", "ten": "Voi trắng Bà Triệu", "height_m": 3.0}

WHITE = (0.94, 0.92, 0.87)
WHITE_DARK = shade(WHITE, 0.74)
EAR_PINK = mix(WHITE, (0.98, 0.70, 0.70), 0.35)
EAR_DARK = (0.86, 0.48, 0.50)
IVORY = (0.97, 0.95, 0.86)
IVORY_DARK = shade(IVORY, 0.78)
WOOD = (0.42, 0.25, 0.12)
INK = (0.10, 0.07, 0.05)
LEG_TOP = -132.0
LEG_LEN = 132.0


# ---------------------------------------------------------------- tiện ích nội bộ
def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell_path(ctx, cx, cy, rx, ry, rot=0.0):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(rot)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()


def _ell(ctx, cx, cy, rx, ry, rgb, outline=True, lw=2.0, rot=0.0, alpha=1.0):
    _ell_path(ctx, cx, cy, rx, ry, rot)
    _c(ctx, rgb, alpha)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _cel_ell(ctx, cx, cy, rx, ry, base, dark, rot=0.0, terminator=False):
    """Ellipse cel: nền tối, phần sáng lệch trên-trái; tuỳ chọn bóng mạn dưới-phải."""
    _ell(ctx, cx, cy, rx, ry, dark, outline=False, rot=rot)
    ctx.save()
    _ell_path(ctx, cx, cy, rx, ry, rot)
    ctx.clip()
    _ell(ctx, cx - 0.18 * rx, cy - 0.22 * ry, rx * 0.86, ry * 0.84, base, outline=False, rot=rot)
    if terminator:
        _ell(ctx, cx + 0.30 * rx, cy + 0.38 * ry, rx * 0.95, ry * 0.80, dark, outline=False, rot=rot, alpha=0.55)
    ctx.restore()
    _ell_path(ctx, cx, cy, rx, ry, rot)
    ctx.set_line_width(2.2)
    _c(ctx, OUTLINE)
    ctx.stroke()


def _ppath(ctx, pts, dx=0.0, dy=0.0):
    ctx.move_to(pts[0][0] + dx, pts[0][1] + dy)
    for p in pts[1:]:
        ctx.line_to(p[0] + dx, p[1] + dy)
    ctx.close_path()


def _cel_poly(ctx, pts, base, dark, shift=(-9.0, -7.0), lw=2.0):
    _ppath(ctx, pts)
    _c(ctx, dark)
    ctx.fill()
    ctx.save()
    _ppath(ctx, pts)
    ctx.clip()
    _ppath(ctx, pts, shift[0], shift[1])
    _c(ctx, base)
    ctx.fill()
    ctx.restore()
    _ppath(ctx, pts)
    ctx.set_line_width(lw)
    _c(ctx, OUTLINE)
    ctx.stroke()


def _tube(ctx, pts, r0, r1, base, dark, hi=None):
    """Ống thuôn (vòi, đuôi, ngà): viền, bóng tối, vệt sáng lệch trên-trái."""
    n = len(pts)
    rs = [r0 + (r1 - r0) * i / max(1, n - 1) for i in range(n)]
    for (x, y), r in zip(pts, rs):
        _c(ctx, OUTLINE)
        ctx.arc(x, y, r + 1.6, 0, TAU)
        ctx.fill()
    for (x, y), r in zip(pts, rs):
        _c(ctx, dark)
        ctx.arc(x, y, r, 0, TAU)
        ctx.fill()
    for (x, y), r in zip(pts, rs):
        _c(ctx, base)
        ctx.arc(x - 0.22 * r, y - 0.25 * r, 0.72 * r, 0, TAU)
        ctx.fill()
    if hi is not None:
        # vệt phản quang mảnh dọc mạn sáng để khối đọc được ở cỡ nhỏ
        for (x, y), r in zip(pts[::2], rs[::2]):
            _c(ctx, hi, 0.9)
            ctx.arc(x - 0.45 * r, y - 0.4 * r, 0.22 * r, 0, TAU)
            ctx.fill()


def _bez(p0, p1, p2, p3, n=18):
    out = []
    for i in range(n):
        t = i / (n - 1)
        u = 1 - t
        x = u * u * u * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t * t * t * p3[0]
        y = u * u * u * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t * t * t * p3[1]
        out.append((x, y))
    return out


def _lerp_pts(a, b, w):
    return [(p[0] + (q[0] - p[0]) * w, p[1] + (q[1] - p[1]) * w) for p, q in zip(a, b)]


def _leg(ctx, top, a, L, w, base, dark, far, lift=0.0):
    """Chân: a = góc (độ), lift = nhấc bàn chân khi bước (đơn vị vẽ)."""
    foot = _pt(top, a, L)
    foot = (foot[0], foot[1] - lift)
    _seg(ctx, top, foot, w, dark)
    if not far:
        _seg(ctx, (top[0] - 6, top[1]), (foot[0] - 6, foot[1] - 4), w * 0.42, base, outline=False)
    _ell(ctx, foot[0] + 3, foot[1] - 4, 20 if not far else 17, 8, dark if far else base, lw=1.6)
    if not far:
        _ell(ctx, foot[0] + 8, foot[1] - 1, 16, 5, WHITE_DARK, outline=False, alpha=0.7)
    return foot


def _ground_shadow(ctx, k=1.0, lunge=0.0):
    """Bóng đổ: vệt tối dưới chân + bóng hắt sang dưới-phải (ngược nguồn sáng trên-trái)."""
    ctx.save()
    ctx.translate(lunge + 40 * k, 2)
    ctx.scale(190 * (1.0 - 0.15 * k), 20)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.08, 0.05, 0.03, 0.22)
    ctx.fill()
    ctx.save()
    ctx.translate(lunge, 0)
    ctx.scale(150 * (1.0 - 0.15 * k), 14)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.06, 0.04, 0.02, 0.38)
    ctx.fill()


def _ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- người cưỡi mặc định
def _default_rider(ctx, kit):
    """Mahout ngồi trong bành (thu nhỏ). Gốc = điểm ngang hông trên sàn bành.
    Hông nằm ~17 đơn vị trên gốc, đầu cao ~43 đơn vị, nên tán mái phải nằm trên đầu."""
    ctx.save()
    ctx.translate(-2, -17)
    ctx.scale(0.62, 0.62)
    draw_human(ctx, kit, "civilian", "idle", 0.0, 1.0, seated=True)
    ctx.restore()


# ---------------------------------------------------------------- vẽ chính
def draw(ctx, kit, anim="walk", ph=0.0, rider="default"):
    """gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
    anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
    rider: "default" (mahout vẽ sẵn), None (không người), hoặc hàm rider(ctx)."""
    ph = ph % 1.0
    s = math.sin(TAU * ph)
    s2 = math.sin(TAU * ph * 2)
    run = anim in ("run", "attack")
    cloth = hex2rgb(kit.get("mau_co", "#B71C1C"))
    cloth_dk = shade(cloth, 0.70)
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))

    k = 1.0 if anim == "dead" else (_ease(ph * 1.3) if anim == "die" else 0.0)
    roar = math.sin(math.pi * min(1.0, ph / 0.3)) if (anim == "attack" and ph < 0.3) else 0.0
    gore = math.sin(math.pi * (ph - 0.3) / 0.4) if (anim == "attack" and 0.3 <= ph <= 0.7) else 0.0
    walking = anim in ("walk", "run", "attack")
    amp = 15 if anim == "run" or anim == "attack" else (11 if anim == "walk" else 0)
    if walking:
        bob = (6 if run else 3.5) * abs(s)
    elif anim == "idle":
        bob = 1.2 * abs(s)
    else:
        bob = 0.0
    lunge = 14 * gore + (4 * s if anim == "run" else 0)
    sway = 6 * s if anim != "dead" else 0.0
    trunk_wave = 10 * s if anim in ("idle", "walk", "run") else 0.0
    tail_swish = 14 * math.sin(TAU * ph * (2 if run else 1)) if anim != "dead" else 0.0
    # thân nhún nhẹ theo nhịp bước, người cưỡi lắc theo thân
    rock = 1.5 * s if walking else 0.0

    _ground_shadow(ctx, k, lunge)

    ctx.save()
    ctx.translate(lunge, 0)
    ctx.translate(0, -135 * k)
    ctx.rotate(k * math.pi / 2)

    by = -190 - bob
    b = bob

    # ---- đuôi: dày ở gốc, thuôn về chùm lông
    tail = _bez((-126, -206 - b), (-160, -190 - b), (-172, -130), (-162 + tail_swish, -70 + sway * 0.6), 14)
    _tube(ctx, tail, 10, 3, WHITE, WHITE_DARK)
    _ell(ctx, tail[-1][0], tail[-1][1] + 2, 6, 6, shade(WHITE, 0.6), lw=1.4)
    for i in range(4):
        _seg(ctx, tail[-1], (tail[-1][0] - 6 + i * 4, tail[-1][1] + 12), 1.4, shade(WHITE, 0.5), outline=False)

    # ---- chân xa (phía sau thân, tối hơn)
    for x, off in ((-78, 0.0), (58, 0.5)):
        a = amp * math.sin(TAU * (ph + off)) if amp else 0.0
        lift = 8 * max(0.0, math.cos(TAU * (ph + off))) if amp else 0.0
        _leg(ctx, (x, LEG_TOP), a, LEG_LEN, 30, WHITE_DARK, WHITE_DARK, far=True, lift=lift)

    # ---- thân: có bóng đổ mạn dưới-phải
    _cel_ell(ctx, 0, by + rock * 0.3, 132, 80, WHITE, WHITE_DARK, terminator=True)

    # ---- vải phủ lưng (mau_co) với viền vàng và họa tiết
    trap = [(-84, -262 - b), (-20, -272 - b), (64, -266 - b), (80, -218 - b), (74, -172 - b),
            (56, -160 - b), (38, -172 - b), (14, -160 - b), (-6, -172 - b), (-28, -160 - b),
            (-52, -172 - b), (-80, -162 - b), (-92, -214 - b)]
    _cel_poly(ctx, trap, cloth, cloth_dk, shift=(-8, -6))
    _seg(ctx, (-88, -160 - b), (72, -170 - b), 4, trim, outline=False)
    for x in range(-70, 70, 26):
        _poly(ctx, [(x, -196 - b), (x + 8, -190 - b), (x, -184 - b), (x - 8, -190 - b)], trim, outline=False)
    for x, y in ((-50, -218), (2, -224), (48, -216)):
        _ell(ctx, x, y - b, 5.5, 5.5, trim, lw=1.2)
        _ell(ctx, x, y - b, 2.2, 2.2, cloth_dk, outline=False)

    # ---- bành gỗ (sàn bành ở y -250..-272)
    howdah = [(-54, -272 - b), (46, -272 - b), (42, -250 - b), (-50, -250 - b)]
    _cel_poly(ctx, howdah, WOOD, shade(WOOD, 0.7), shift=(-4, -3), lw=1.6)
    _seg(ctx, (-56, -272 - b), (48, -272 - b), 3, trim, outline=False)

    # ---- người cưỡi: ngồi trong bành, dưới tán mái
    if rider == "default":
        ctx.save()
        ctx.translate(0, -238 - b + rock * 0.5)
        _default_rider(ctx, kit)
        ctx.restore()
    elif callable(rider):
        ctx.save()
        ctx.translate(-4, -266 - b)
        rider(ctx)
        ctx.restore()

    # ---- cột đỡ tán mái
    for x in (-50, 46):
        _seg(ctx, (x, -272 - b), (x + (2 if x > 0 else -2), -300 - b), 4, WOOD)

    # ---- tán mái: nâng lên cao để không che người cưỡi
    canopy = [(-64, -300 - b), (56, -300 - b), (42, -318 - b), (-50, -318 - b)]
    _cel_poly(ctx, canopy, cloth, cloth_dk, shift=(-5, -4), lw=1.8)
    _seg(ctx, (-64, -300 - b), (56, -300 - b), 3, trim, outline=False)
    _seg(ctx, (-44, -318 - b), (-40, -326 - b), 2, trim)  # đỉnh tán (chóp nhỏ)

    # ---- chân gần (trước thân)
    for x, off in ((-96, 0.5), (88, 0.0)):
        a = amp * math.sin(TAU * (ph + off)) if amp else 0.0
        lift = 8 * max(0.0, math.cos(TAU * (ph + off))) if amp else 0.0
        _leg(ctx, (x, LEG_TOP), a, LEG_LEN, 34, WHITE, WHITE_DARK, far=False, lift=lift)

    # ---- đầu + tai + vòi + ngà
    neck = (112, -222 - b)
    tilt = 0.45 * gore - 0.22 * roar + 0.03 * s * (0 if anim == "dead" else 1)
    ctx.save()
    ctx.translate(*neck)
    ctx.rotate(tilt)
    ctx.translate(-neck[0], -neck[1])

    flap = 0.22 * s2 if anim != "dead" else 0.0
    _cel_ell(ctx, 110, -212 - b, 44, 60, EAR_PINK, EAR_DARK, rot=-0.12 + flap)
    _ell(ctx, 116, -210 - b, 22, 36, EAR_DARK, outline=False, rot=-0.12 + flap)
    # vệt sáng mép tai (mảnh mạn trên-trái)
    _ell(ctx, 98, -228 - b, 6, 22, mix(EAR_PINK, (1, 1, 1), 0.45), outline=False, rot=-0.12 + flap, alpha=0.8)

    _cel_ell(ctx, 136, -266 - b, 42, 30, WHITE, WHITE_DARK)
    _cel_ell(ctx, 146, -216 - b, 58, 62, WHITE, WHITE_DARK, terminator=True)
    _ell(ctx, 124, -246 - b, 14, 8, (1, 1, 0.97), outline=False, alpha=0.8)  # điểm sáng trên đầu
    _seg(ctx, (144, -246 - b), (172, -242 - b), 2, shade(WHITE, 0.55), outline=False)

    brow = 6 * roar + 4 * gore
    _seg(ctx, (146, -244 - b), (168, -244 - b + brow), 3, INK, outline=False)

    ex, ey = 160, -226 - b
    if anim == "dead" or k > 0.9:
        _seg(ctx, (ex - 5, ey - 5), (ex + 5, ey + 5), 2.5, INK, outline=False)
        _seg(ctx, (ex + 5, ey - 5), (ex - 5, ey + 5), 2.5, INK, outline=False)
    else:
        _ell(ctx, ex, ey, 6, 6, WHITE, outline=True, lw=1.4)
        _ell(ctx, ex + 1, ey + 0.5, 4.2, 4.2, INK, outline=False)
        _ell(ctx, ex - 0.5, ey - 1.5, 1.4, 1.4, (1, 1, 1), outline=False)

    _ell(ctx, 182, -196 - b, 12, 2.5 + 11 * roar, (0.22, 0.10, 0.10), outline=roar > 0.3, lw=1.5)

    root = (182, -188 - b)
    idle_pts = [root, (214, -150 - b), (226 + trunk_wave * 0.5, -96 - b + sway),
                (206 + trunk_wave, -40 + sway * 0.5)]
    roar_pts = [root, (214, -236 - b), (206, -300 - b), (160, -318 - b)]
    cps = _lerp_pts(idle_pts, roar_pts, roar)
    trunk = _bez(cps[0], cps[1], cps[2], cps[3], 18)
    _tube(ctx, trunk, 22, 9, WHITE, WHITE_DARK, hi=(1, 1, 0.97))

    # ngà: to và rõ hơn để đọc được ở cỡ nhỏ
    tusk = _bez((168, -178 - b), (196, -166 - b), (216, -154 - b), (238, -128 - b), 10)
    _tube(ctx, tusk, 11, 3, IVORY, IVORY_DARK)
    _ell(ctx, 238, -128 - b, 4, 4, trim, lw=1.0)

    if roar > 0.05:
        ctx.set_line_width(3)
        for i in range(1, 4):
            _c(ctx, (0.96, 0.94, 0.88), 0.75 * roar)
            ctx.arc(214, -236 - b, 18 + 14 * i, -0.6, 0.6)
            ctx.stroke()

    ctx.restore()  # kết thúc nhóm đầu
    ctx.restore()  # kết thúc nhóm thân
