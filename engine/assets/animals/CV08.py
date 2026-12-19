# -*- coding: utf-8 -*-
"""CV08 - Ngựa giáp Minh (engine_type: horse_armored).

Vẽ bằng cairo theo kiểu cắt giấy 2D. Gốc (0, 0) là điểm chạm đất, ngựa quay mặt sang phải.
100 đơn vị = 1,8 m. Ánh sáng chính từ trên-trái; mặt tối đổ về dưới-phải; bóng đổ dưới chân.
Giáp và vải phủ dùng bảng màu Minh cố định; viền và tua lấy từ kit["mau_vien"]."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "CV08", "ten": "Ngựa giáp Minh", "height_m": 2.4}

TAU = math.tau
COAT = (0.30, 0.20, 0.13)          # lông nâu sẫm
MANE = (0.12, 0.08, 0.06)
LEATHER = (0.35, 0.22, 0.12)
IRON = (0.40, 0.42, 0.46)          # giáp sắt đen xám
IRON_DK = shade(IRON, 0.6)
MING_CLOTH = (0.16, 0.27, 0.46)    # vải phủ lam Minh
HOOF = (0.10, 0.08, 0.06)
EYE = (0.05, 0.03, 0.02)

KEYS = ("nf", "nh", "ff", "fh")    # gần-trước, gần-sau, xa-trước, xa-sau

# (biên độ góc chân, độ nâng móng, pha lệch theo KEYS)
GAIT = {
    "idle":   (2.5, 0.0, (0.0, 0.5, 0.25, 0.75)),
    "walk":   (20.0, 14.0, (0.0, 0.25, 0.5, 0.75)),
    "run":    (38.0, 30.0, (0.0, 0.45, 0.03, 0.48)),
    "attack": (46.0, 36.0, (0.0, 0.45, 0.03, 0.48)),
}
# điểm gắn chân (x, y) theo KEYS
LEG_TOP = {"nf": (46, -74), "nh": (-44, -74), "ff": (38, -72), "fh": (-52, -72)}
DEAD_LEGS = {"nf": (12, 0), "nh": (-10, 0), "ff": (10, 0), "fh": (-14, 0)}


def _set(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell_path(ctx, cx, cy, rx, ry):
    """Thêm đường elip vào path hiện tại (tọa độ đã được biến đổi)."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()


def _fill_ell(ctx, cx, cy, rx, ry, base):
    """Khối tròn cắt giấy: nền tối, vùng sáng lệch về trên-trái, viền nâu sẫm."""
    _ell_path(ctx, cx, cy, rx, ry)
    _set(ctx, shade(base, 0.6))
    ctx.fill_preserve()
    ctx.save()
    ctx.clip()
    ctx.new_path()
    _ell_path(ctx, cx - 0.16 * rx, cy - 0.22 * ry, rx * 0.78, ry * 0.7)
    _set(ctx, mix(base, (1.0, 0.95, 0.85), 0.12))
    ctx.fill()
    ctx.restore()
    _ell_path(ctx, cx, cy, rx, ry)
    ctx.set_line_width(2.2)
    _set(ctx, OUTLINE)
    ctx.stroke()


def _shadow_ell(ctx, cx, rx, ry, alpha):
    """Bóng đổ mềm một elip trên mặt đất."""
    ctx.save()
    ctx.translate(cx, -1)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.0, 0.0, 0.0, alpha)
    ctx.fill()


def _barding(ctx, cx, cy, rx, ry):
    """Giáp hông bằng vảy sắt, cắt theo thân ngựa."""
    ctx.save()
    _ell_path(ctx, cx, cy, rx, ry)
    ctx.clip()
    ctx.new_path()
    ctx.rectangle(cx - rx, cy - 12, 2 * rx, 46)
    _set(ctx, IRON)
    ctx.fill()
    ctx.rectangle(cx - rx, cy - 12, 2 * rx, 9)
    _set(ctx, mix(IRON, (1, 1, 1), 0.18))
    ctx.fill()
    for i in range(4):
        y = cy - 6 + i * 10
        ctx.rectangle(cx - rx, y, 2 * rx, 1.6)
        _set(ctx, IRON_DK)
        ctx.fill()
    ctx.restore()


def _leg(ctx, top, a, lift, col):
    """Chân hai khúc. a: góc đo từ phương thẳng đứng (dương = phía trước); lift: độ nâng móng."""
    knee = _pt(top, a, 38)
    foot = _pt(knee, a * 0.5 - lift, 36)
    _seg(ctx, top, knee, 11, col)
    _seg(ctx, knee, foot, 9, col)
    fx, fy = foot
    _poly(ctx, [(fx - 5, fy - 7), (fx + 6, fy - 7), (fx + 6, fy), (fx - 5, fy)], HOOF, lw=1.2)
    return foot


def _hoof_shadow(ctx, foot, alpha=0.25):
    """Bóng tiếp xúc nhỏ dưới móng (chỉ khi móng gần đất)."""
    fy = foot[1]
    if fy >= -6:
        _shadow_ell(ctx, foot[0], 9, 2.5, alpha)


def _legs(anim, ph):
    """Trả về dict KEYS -> (góc a, độ nâng lift) cho bốn chân."""
    amp, lift, offs = GAIT[anim]
    res = {}
    for key, off in zip(KEYS, offs):
        t = TAU * (ph + off)
        res[key] = (amp * math.sin(t), lift * max(0.0, -math.cos(t)))
    return res


def _pose_legs(anim, ph, dead):
    if dead:
        return dict(DEAD_LEGS)
    if anim == "die":
        base = _legs("run", ph)
        return {k: (v[0] * 0.3 + 14, 0.0) for k, v in base.items()}
    return _legs(anim, ph)


def draw(ctx, kit, anim="walk", ph=0.0, rider=None):
    """Vẽ ngựa giáp Minh quanh điểm chạm đất (0, 0), quay mặt sang phải.

    anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
    rider: hàm vẽ người cưỡi hoặc None; được gọi sau khi translate tới chỗ ngồi (-6, -112).
    """
    ph = ph % 1.0
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    cloth = MING_CLOTH
    if anim not in GAIT and anim not in ("die", "dead"):
        anim = "walk"

    dead = anim == "dead"
    dying = anim == "die"
    t_die = min(1.0, ph * 1.25) if dying else (1.0 if dead else 0.0)
    running = anim in ("run", "attack")
    if running:
        bob = 3.0 * abs(math.sin(TAU * ph))
    elif anim == "walk":
        bob = math.sin(TAU * ph)
    else:
        bob = 0.6 * math.sin(TAU * ph)
    if dead or dying:
        bob = 0.0

    legs = _pose_legs(anim, ph, dead)
    # đầu lao ra trước và cúi khi tấn công / chạy
    if anim == "attack":
        nod = 4.0 + 4.0 * math.sin(TAU * min(ph, 0.5) * 2)
        head_dx, head_dy = 6.0 * (1 - t_die), 5.0
    elif running:
        nod = 3.0 * math.sin(TAU * ph)
        head_dx, head_dy = 0.0, nod
    else:
        nod = 0.0
        head_dx, head_dy = 0.0, 0.0

    # bóng đổ dưới thân (mờ dần khi ngã)
    _shadow_ell(ctx, 0, 112 - 20 * t_die, 9, 0.28 * (1 - 0.3 * t_die))

    ctx.save()
    if t_die > 0:
        ctx.translate(0, -30)
        ctx.rotate(math.radians(90.0 * t_die))
        ctx.translate(0, 30)
    ctx.translate(0, -bob)

    far_col = shade(COAT, 0.7)

    # chân xa (sau thân) và bóng móng
    for key in ("ff", "fh"):
        a, lf = legs[key]
        foot = _leg(ctx, LEG_TOP[key], a, lf, far_col)
        _hoof_shadow(ctx, foot, 0.18)

    # đuôi
    ctx.move_to(-78, -84)
    ctx.curve_to(-100, -72, -106, -44, -96, -20)
    ctx.set_line_width(9)
    _set(ctx, OUTLINE)
    ctx.stroke_preserve()
    ctx.set_line_width(6)
    _set(ctx, MANE)
    ctx.stroke()

    # thân ngựa
    _fill_ell(ctx, 0, -78, 80, 28, COAT)

    # giáp hông, vải phủ Minh
    _barding(ctx, 0, -78, 80, 28)
    _poly(ctx, [(-62, -108), (46, -108), (50, -82), (-64, -82)], cloth, lw=2)
    _seg(ctx, (-63, -82), (49, -82), 3, trim, outline=False)
    for i in range(6):
        _circle(ctx, -52 + i * 19, -79, 2.6, trim, lw=1)

    # yên da
    _poly(ctx, [(-26, -112), (14, -112), (12, -102), (-22, -102)], LEATHER, lw=1.5)
    _seg(ctx, (-20, -110), (10, -110), 1.5, trim, outline=False)

    # peytral: giáp ngực
    _poly(ctx, [(48, -122), (72, -112), (84, -94), (80, -64), (60, -52), (46, -70)], IRON, lw=2)
    for i in range(3):
        y = -104 + i * 14
        _seg(ctx, (52, y), (76, y + 4), 1.5, IRON_DK, outline=False)
    _circle(ctx, 66, -96, 2.2, trim, lw=1)

    # cổ, đầu (nhóm có thể cúi/lao)
    ctx.save()
    ctx.translate(head_dx, head_dy + nod * 0.5)
    _poly(ctx, [(34, -94), (56, -152), (84, -146), (62, -84)], COAT, lw=2)
    _seg(ctx, (62, -150), (42, -96), 7, MANE, outline=False)
    # mõm và trán
    _poly(ctx, [(58, -150), (84, -166), (104, -158), (118, -140), (116, -128),
                (96, -118), (66, -110), (54, -120)], COAT, lw=2)
    # tai
    _poly(ctx, [(64, -154), (68, -176), (80, -160)], COAT, lw=1.8)
    _seg(ctx, (60, -150), (76, -176), 3, MANE, outline=False)
    # mõm sáng (vùng ánh sáng trên-trái)
    _poly(ctx, [(90, -148), (112, -140), (110, -130), (92, -132)], mix(COAT, (1, 0.9, 0.8), 0.15), outline=False)
    # chanfron: mũ đầu sắt ôm đầu
    _poly(ctx, [(96, -160), (112, -150), (120, -138), (116, -126), (104, -124), (94, -140)], IRON, lw=1.8)
    _seg(ctx, (100, -152), (112, -138), 1.5, IRON_DK, outline=False)
    _circle(ctx, 106, -146, 2.2, trim, lw=1)
    _seg(ctx, (96, -160), (100, -170), 2.5, IRON, outline=False)  # gai trên đầu
    # mắt (có lông mày), mũi
    _seg(ctx, (78, -158), (90, -160), 1.6, MANE, outline=False)
    _circle(ctx, 84, -150, 2.8, EYE, outline=False)
    _circle(ctx, 83, -151, 0.9, (1, 1, 1), outline=False)
    _circle(ctx, 116, -134, 1.4, EYE, outline=False)
    ctx.restore()

    # chân gần (trước người cưỡi)
    for key in ("nh", "nf"):
        a, lf = legs[key]
        foot = _leg(ctx, LEG_TOP[key], a, lf, COAT)
        _hoof_shadow(ctx, foot, 0.25)

    # người cưỡi
    if rider is not None:
        ctx.save()
        ctx.translate(-6, -112)
        rider(ctx)
        ctx.restore()

    ctx.restore()
