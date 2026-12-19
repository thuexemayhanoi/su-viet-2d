# -*- coding: utf-8 -*-
"""CV11 - Cò, vạc (engine_type: bird_crane).
Cò trắng vẽ kiểu cắt giấy 2D bằng cairo: đứng, đi, bay vỗ cánh, lao xuống, rơi, nằm.
Gốc = điểm chạm đất (tâm bóng), quay mặt sang phải. 100 đơn vị = 1,8 m.
Nguồn sáng chính ở trên-trái: lưng sáng, bụng và cánh xa tối hơn, bóng cánh đổ xuống thân,
bóng đất lệch về phải và co theo độ cao."""
import math
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix, OUTLINE

META = {"id": "CV11", "ten": "Cò, vạc", "height_m": 1.0}

TAU = math.tau
LEG1 = 21.0
LEG2 = 21.0
HIP_Y = 6.0
BODY_H = 44.0
WHITE = (0.97, 0.96, 0.93)
WHITE_HI = (1.0, 1.0, 0.99)
WHITE_MID = (0.90, 0.90, 0.88)
WHITE_SH = (0.74, 0.76, 0.80)
WING_SHADE = (0.80, 0.82, 0.86)
FAR_WING = (0.70, 0.73, 0.78)
BEAK = (0.95, 0.74, 0.24)
LEG = (0.26, 0.21, 0.16)
LEG_FAR = (0.15, 0.12, 0.10)
TIP = (0.20, 0.20, 0.23)
PLUME = (0.12, 0.12, 0.14)
EYE = (0.06, 0.05, 0.04)
EYE_RING = (0.95, 0.80, 0.30)
FOLD = 122.0          # góc cánh khi gập sát thân (hướng ra sau, hơi xuống)


def _col(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _lerp(a, b, k):
    return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)


def _add(p, v, k):
    return (p[0] + v[0] * k, p[1] + v[1] * k)


def _ell(ctx, cx, cy, rx, ry, ang, rgb, lw=2.0, outline=True):
    """Elip có viền; ctm được khôi phục sau khi vẽ."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(math.radians(ang))
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _col(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _col(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _vdir(deg):
    """Hướng đo từ phương thẳng đứng xuống; dương = về phía trước (phải)."""
    a = math.radians(deg)
    return (math.sin(a), math.cos(a))


def _wdir(deg):
    """Hướng cánh: 0 = thẳng lên, 90 = ra sau, 180 = thẳng xuống."""
    a = math.radians(deg)
    return (-math.sin(a), -math.cos(a))


def _wing(ctx, root, w_deg, bend, base, tip_rgb, lw=1.6, shade_rgb=None):
    """Cánh gập có khớp khuỷu. Thân cánh là đường cong mép trước + mép sau thẳng,
    lông bay sơ cấp xếp tầng ở mép sau; chiếc ngoài cùng sẫm nhất."""
    d1 = _wdir(w_deg)
    d2 = _wdir(w_deg + bend)
    n = (-d1[1], d1[0])
    n2 = (-d2[1], d2[0])
    E = _add(root, d1, 22.0)
    T = _add(E, d2, 20.0)
    # thân cánh
    ctx.move_to(*_add(root, n, 5))
    c1 = _add(_add(root, d1, 10.0), n, 8)
    ctx.curve_to(c1[0], c1[1], *_add(_add(E, n, 6), d1, -4), *_add(E, n, 4))
    ctx.line_to(*_add(T, n2, 3))
    ctx.line_to(*_add(T, d2, 4))
    ctx.line_to(*_add(T, n2, -4))
    ctx.line_to(*_add(E, n, -5))
    ctx.line_to(*_add(root, n, -5))
    ctx.close_path()
    _col(ctx, base); ctx.fill_preserve()
    ctx.set_line_width(lw); _col(ctx, OUTLINE); ctx.stroke()
    # ánh sáng mép trước
    ctx.move_to(*_add(root, n, 3))
    ctx.curve_to(*_add(root, n, 3), *_add(E, n, 3), *_add(E, n, 2))
    ctx.set_line_width(1.2); _col(ctx, WHITE_HI); ctx.stroke()
    # bóng trong gốc cánh (cánh đổ xuống mạn)
    if shade_rgb is not None:
        m = _lerp(root, E, 0.45)
        _circle(ctx, m[0], m[1], 4.0, shade_rgb, outline=False)
    # lông bay sơ cấp: 4 chiếc, xếp tầng
    for i, t in enumerate((0.42, 0.6, 0.78, 0.96)):
        pos = _lerp(E, T, t)
        bp = _add(pos, n, -3)
        tip = _add(_add(bp, d2, 11 + 3 * i), n, -2)
        col = tip_rgb if i >= 2 else mix(base, tip_rgb, 0.3)
        _poly(ctx, [_add(bp, n, 2.5), tip, _add(bp, n, -4.5)], col, lw=1.0)


def _leg(ctx, hip, a1, a2, rgb, band_rgb=None):
    """Chân cò: đùi ngắn (gần thân), cẳng dài, khớp gối lộn ngược (cẳng chân ra sau),
    ba ngón mảnh phía trước. a1: góc đùi; a2: góc cẳng (âm = ra sau)."""
    knee = _add(hip, _vdir(a1), LEG1)
    foot = _add(knee, _vdir(a2), LEG2)
    _seg(ctx, hip, knee, 2.4, rgb)
    _seg(ctx, knee, foot, 1.9, rgb)
    fwd = _vdir(a2 + 90)
    for da, ln in ((-22, 6.5), (0, 7.5), (20, 5.0)):
        toe = _add(foot, _vdir(a2 + 90 + da), ln)
        _seg(ctx, foot, toe, 1.3, rgb, outline=False)
    if band_rgb is not None:
        m = _lerp(knee, foot, 0.45)
        _circle(ctx, m[0], m[1], 1.8, band_rgb, outline=False)
    return foot


def _state(anim, ph):
    s = math.sin(TAU * ph)
    st = dict(alt=0.0, pitch=0.0, rot=0.0, fly=0.0, ls=0.0,
              wn=FOLD, bend=22, lunge=0.0, bob=0.0, nod=0.0)
    if anim == "idle":
        st.update(wn=FOLD + 2 * s, bend=20, bob=0.4 * s, nod=0.8 * s)
    elif anim == "walk":
        st.update(ls=s, bob=0.8 * abs(s), wn=FOLD - 2 * s, bend=18, pitch=-2,
                  nod=2.0 * math.sin(TAU * ph * 2))
    elif anim == "run":
        s2 = math.sin(TAU * 2 * ph)
        st.update(ls=s, alt=6 + 4 * s2, fly=0.35, pitch=-5,
                  wn=95 + 45 * s2, bend=40 + 15 * s2, bob=1.5 * abs(s), nod=2.5 * s2)
    elif anim == "attack":
        u = ph
        st.update(alt=18 + 60 * abs(2 * u - 1), fly=1.0,
                  pitch=34 * math.sin(math.pi * u),
                  wn=120 + 10 * s, bend=35,
                  lunge=10 * math.exp(-((u - 0.5) / 0.16) ** 2))
    elif anim == "die":
        t = min(1.0, ph * 1.2)
        st.update(alt=50 * (1 - t), rot=100 * t, fly=1.0,
                  wn=80 + 55 * math.sin(TAU * ph * 3) * (1 - t),
                  bend=40 + 15 * math.sin(TAU * ph * 3 + 0.6) * (1 - t))
    elif anim == "dead":
        st.update(rot=100.0, fly=1.0, wn=105.0, bend=30)
    return st


def _draw_ground_shadow(ctx, alt, rot):
    """Bóng đổ về phải (ánh sáng trên-trái); nhạt và nhỏ dần theo độ cao."""
    a = 0.42 * (1 - min(0.85, alt / 100.0))
    rx = 24 * (1 - min(0.5, alt / 140.0))
    ctx.save()
    ctx.translate(0.25 * alt, 0)
    ctx.scale(rx, 5)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _col(ctx, (0.10, 0.07, 0.04), a)
    ctx.fill()


def _legangles(st, side):
    """Góc đùi/cẳng: đi bộ đảo pha theo side; khi bay chân duỗi ra sau."""
    ls = st["ls"]
    fly = st["fly"]
    sw = 16 * ls * side
    a1 = 8 + sw
    a2 = -14 + 0.3 * sw
    a1 = a1 + (-78 - a1) * fly
    a2 = a2 + (-86 - a2) * fly
    return a1, a2


def draw(ctx, kit, anim="walk", ph=0.0, rider=None):
    """Gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
    anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
    rider: hàm vẽ người/vật cưỡi (nhận ctx đã translate tới lưng) hoặc None."""
    ph = ph % 1.0
    st = _state(anim, ph)
    band = hex2rgb(kit.get("mau_vien", "#FFC107")) if kit else None
    fly = st["fly"]
    _draw_ground_shadow(ctx, st["alt"], st["rot"])

    a1f, a2f = _legangles(st, 1)
    a1b, a2b = _legangles(st, -1)
    dy_max = max(LEG1 * math.cos(math.radians(a1f)) + LEG2 * math.cos(math.radians(a2f)),
                 LEG1 * math.cos(math.radians(a1b)) + LEG2 * math.cos(math.radians(a2b)))
    stand_h = HIP_Y + dy_max
    base_h = _lerp((0, stand_h), (0, BODY_H), fly)[1]
    center_h = base_h + st["alt"] + st["bob"]
    sr = min(1.0, abs(st["rot"]) / 90.0)
    center_h = center_h * (1 - sr) + 10.0 * sr

    ctx.save()
    ctx.translate(0, -center_h)
    ctx.rotate(math.radians(st["rot"] + st["pitch"]))
    lunge = st["lunge"]
    hip_f = (-2, HIP_Y)
    hip_b = (-4, HIP_Y)

    # cánh xa (tối, nằm sau thân)
    _wing(ctx, (2, -6), st["wn"] - 8, st["bend"], FAR_WING, TIP, lw=1.4)

    # đuôi (lông ngắn, mũi nhọn)
    _poly(ctx, [(-16, -6), (-32, -8), (-36, -3), (-20, 3)], WHITE_SH, lw=1.4)
    _poly(ctx, [(-32, -8), (-37, -5), (-36, -3)], TIP, lw=1.0)

    # chân xa (tối)
    _leg(ctx, hip_b, a1b, a2b, LEG_FAR)

    # thân: bụng tối (dưới-phải), thân trắng, lưng sáng (trên-trái)
    _ell(ctx, -1, 3.0, 22, 10, -8, WHITE_SH)
    _ell(ctx, -2, -0.5, 19, 8.5, -8, WHITE_MID)
    _ell(ctx, -6, -4.0, 13, 4.0, -8, WHITE_HI, lw=0.8)

    # cổ: cong S khi đứng, duỗi tới trước khi bay/lao
    nd = st["nod"]
    P0 = (12, -4)
    P1 = _lerp((26, -14), (24, -8), fly)
    P2 = _lerp((8, -26 + nd), (30, -14), fly)
    P2 = (P2[0] + 0.5 * lunge, P2[1])
    P3 = _lerp((16, -38 + nd), (42, -17), fly)
    P3 = (P3[0] + lunge, P3[1])
    ctx.set_line_cap(1)
    ctx.move_to(*P0)
    ctx.curve_to(P1[0], P1[1], P2[0], P2[1], P3[0], P3[1])
    ctx.set_line_width(9.0); _col(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(6.6); _col(ctx, WHITE); ctx.stroke()
    ctx.move_to(*P0)
    ctx.curve_to(P1[0], P1[1] + 2.0, P2[0] - 1, P2[1] + 2.0, P3[0] - 1, P3[1] + 1)
    ctx.set_line_width(1.6); _col(ctx, WHITE_SH); ctx.stroke()

    # bóng cánh gần đổ lên thân (đặt trước cánh gần)
    _ell(ctx, 2, -2, 12, 4, -20, WING_SHADE, lw=0.0, outline=False)

    # đầu, mào lông đen, mỏ dài, mắt
    hx, hy = P3
    _circle(ctx, hx, hy, 4.6, WHITE, lw=1.6)
    _poly(ctx, [(hx - 2, hy - 3.2), (hx - 12, hy - 5.5), (hx - 2.5, hy - 0.6)], PLUME, outline=False)
    _poly(ctx, [(hx + 3.0, hy - 1.5), (hx + 24 + lunge * 0.4, hy + 0.6), (hx + 3.0, hy + 1.5)], BEAK, lw=0.9)
    _circle(ctx, hx + 1.5, hy - 1.0, 1.9, EYE_RING, outline=False)
    _circle(ctx, hx + 1.5, hy - 1.0, 1.1, EYE, outline=False)

    # chân gần (sáng, có vòng màu kit)
    _leg(ctx, hip_f, a1f, a2f, LEG, band)

    # cánh gần (sáng nhất)
    _wing(ctx, (4, -7), st["wn"], st["bend"], WHITE, TIP, lw=1.7, shade_rgb=WING_SHADE)

    # người/vật cưỡi
    if rider is not None:
        ctx.save()
        ctx.translate(-2, -9)
        rider(ctx)
        ctx.restore()

    ctx.restore()
