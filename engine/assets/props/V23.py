# -*- coding: utf-8 -*-
"""V23 - Khiên da tròn (Mông Cổ, Xiêm; thế kỷ 13 và 18). Đạo cụ vẽ bằng cairo.
Gốc tọa độ = chỗ cầm tay; tâm khiên lệch lên-phải như rig. Đơn vị: 100 = 1,8 m.
Chỉ dùng math, random.Random(seed) cố định, cairo và engine.rig. Không đọc file, không mạng."""
import math
import random
import cairo
from engine.rig import _seg, _circle, hex2rgb, shade, mix, OUTLINE

META = {"id": "V23", "ten": "Khiên da tròn", "length_m": 0.6, "kind": "prop"}

TAU = math.tau
CX, CY = 4.0, -4.0            # tâm khiên so với chỗ cầm tay
R = 18.0                      # bán kính ≈ 32 cm (đường kính ≈ 65 cm)
LIGHT = (-0.55, -0.83)        # hướng tới nguồn sáng (phía trên-trái, buổi sáng)
LEATHER = (0.52, 0.36, 0.22)  # da thô
LEATHER_HI = (0.92, 0.76, 0.54)
LEATHER_LO = (0.16, 0.10, 0.05)
IRON = (0.66, 0.64, 0.60)
NOTCH = (-2.35, -1.45)        # vùng sứt mẻ khi broken (phía trên-trái)
_rng = random.Random(23)      # cố định, không dùng random toàn cục
_SPARKS = [(_rng.uniform(-1.3, 1.3), _rng.uniform(6.0, 16.0)) for _ in range(9)]
_FLAMES = [(_rng.uniform(-2.2, -0.9), _rng.uniform(0.8, 1.3)) for _ in range(5)]
_LC = math.atan2(LIGHT[1], LIGHT[0])          # góc đón sáng
_SHADOW_DIR = (-LIGHT[0], -LIGHT[1])           # hướng bóng đổ (ngược nguồn sáng)


def _set(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _disc(cx, cy, r, notch=None, n=56):
    """Đa giác xấp xỉ đường tròn; nếu có notch thì bán kính co lại trong cung đó."""
    pts = []
    for i in range(n):
        a = TAU * i / n
        if a > math.pi:
            a -= TAU
        rr = r
        if notch and notch[0] <= a <= notch[1]:
            t = (a - notch[0]) / (notch[1] - notch[0])
            rr = r * (1.0 - 0.3 * math.sin(math.pi * t) ** 0.7)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _rim_arc(ctx, cx, cy, r, notch):
    """Cung vành đai: đủ vòng, hoặc bỏ đoạn sứt mẻ."""
    if notch:
        ctx.arc(cx, cy, r, notch[1], TAU + notch[0])
    else:
        ctx.arc(cx, cy, r, 0, TAU)


def _angle(anim, ph):
    """Trả về (góc xoay độ, nâng lên, cường độ tia lửa)."""
    s = math.sin(TAU * ph)
    if anim in ("walk", "run"):
        k = 1.6 if anim == "run" else 1.0
        return 6.0 * k * s, 2.0 * abs(s), 0.0
    if anim == "block":
        if ph < 0.35:                       # giơ khiên lên đỡ
            return -12.0 * (ph / 0.35), 0.0, 0.0
        if ph < 0.55:                       # va chạm, khiên bị đẩy ngược
            k = math.sin(math.pi * (ph - 0.35) / 0.2)
            return -12.0 + 14.0 * k, -1.5 * k, k
        return -12.0 * (1.0 - (ph - 0.55) / 0.45), 0.0, 0.0
    if anim == "die":
        return 80.0 * min(1.0, ph * 1.3), 0.0, 0.0
    if anim == "dead":
        return 80.0, 0.0, 0.0
    return 2.0 * s, 0.0, 0.0                # idle: thở nhẹ


def _poly_fill(ctx, pts, rgb):
    """Tô đa giác không viền (dùng cho lửa, vết nứt)."""
    ctx.new_path(); _path(ctx, pts)
    _set(ctx, rgb); ctx.fill()


def _drop_shadow(ctx, cx, cy, notch):
    """Bóng đổ ba lớp: quầng mềm xa, bóng cứng lệch theo hướng ngược nguồn sáng,
    và bóng tiếp xúc (contact) sát mép phía khuất sáng."""
    ox, oy = _SHADOW_DIR[0] * 6.0, _SHADOW_DIR[1] * 6.0
    # quầng mềm: gradient tỏa ra ngoài
    rg = cairo.RadialGradient(cx + ox, cy + oy, R * 0.9, cx + ox, cy + oy, R * 1.35)
    rg.add_color_stop_rgba(0.0, 0.0, 0.0, 0.0, 0.16)
    rg.add_color_stop_rgba(1.0, 0.0, 0.0, 0.0, 0.0)
    ctx.new_path(); ctx.arc(cx + ox, cy + oy, R * 1.35, 0, TAU)
    ctx.set_source(rg); ctx.fill()
    # bóng cứng lệch
    ctx.new_path()
    _path(ctx, _disc(cx + ox, cy + oy, R, notch))
    _set(ctx, (0.05, 0.03, 0.02), 0.34); ctx.fill()
    # bóng tiếp xúc: vành tối hẹp sát mép khuất sáng
    cg = cairo.LinearGradient(cx - LIGHT[0] * R, cy - LIGHT[1] * R, cx + LIGHT[0] * R * 0.2, cy + LIGHT[1] * R * 0.2)
    cg.add_color_stop_rgba(0.0, 0.05, 0.02, 0.0, 0.55)
    cg.add_color_stop_rgba(1.0, 0.05, 0.02, 0.0, 0.0)
    ctx.new_path(); ctx.arc(cx, cy, R + 0.8, 0, TAU); ctx.arc_negative(cx, cy, R - 2.2, TAU, 0)
    ctx.set_source(cg); ctx.fill()


def _body(ctx, cx, cy, notch, pts):
    """Thân da: gradient theo nguồn sáng, terminator rõ, vùng khuất sáng tối hơn."""
    grad = cairo.LinearGradient(cx + LIGHT[0] * R, cy + LIGHT[1] * R,
                                cx - LIGHT[0] * R, cy - LIGHT[1] * R)
    grad.add_color_stop_rgb(0.0, *LEATHER_HI)
    grad.add_color_stop_rgb(0.40, *LEATHER)
    grad.add_color_stop_rgb(1.0, *LEATHER_LO)
    _path(ctx, pts)
    ctx.set_source(grad); ctx.fill()
    # terminator: vùng sáng lệch về nguồn sáng, phần xa tối dần
    tx, ty = cx + LIGHT[0] * R * 0.35, cy + LIGHT[1] * R * 0.35
    rg = cairo.RadialGradient(tx, ty, R * 0.30, tx, ty, R * 1.10)
    rg.add_color_stop_rgba(0.0, 0.0, 0.0, 0.0, 0.0)
    rg.add_color_stop_rgba(0.50, 0.0, 0.0, 0.0, 0.08)
    rg.add_color_stop_rgba(0.80, 0.05, 0.02, 0.0, 0.34)
    rg.add_color_stop_rgba(1.0, 0.05, 0.02, 0.0, 0.50)
    _path(ctx, pts)
    ctx.set_source(rg); ctx.fill()
    # bề mặt da: điểm bóng mờ (specular) nhỏ đón nguồn sáng
    sx, sy = cx + LIGHT[0] * R * 0.45, cy + LIGHT[1] * R * 0.45
    sg = cairo.RadialGradient(sx, sy, 0.0, sx, sy, R * 0.42)
    sg.add_color_stop_rgba(0.0, 1.0, 0.95, 0.80, 0.28)
    sg.add_color_stop_rgba(1.0, 1.0, 0.95, 0.80, 0.0)
    _path(ctx, pts)
    ctx.set_source(sg); ctx.fill()


def _rim_light(ctx, cx, cy, notch):
    """Viền sáng dày ở mép đón nguồn sáng, mờ dần hai đầu, luôn vẽ kể cả khi sứt mẻ."""
    span = 1.05
    ctx.set_line_cap(1)
    for w, a, col in ((3.4, 0.35, (1.0, 0.92, 0.70)), (1.6, 0.90, (1.0, 0.97, 0.86))):
        ctx.new_path()
        ctx.arc(cx, cy, R - 1.5, _LC - span, _LC + span)
        ctx.set_line_width(w); _set(ctx, col, a); ctx.stroke()
    # mép khuất sáng: viền tối đậm để khối nổi
    ctx.new_path()
    ctx.arc(cx, cy, R - 1.2, _LC + 1.6, _LC + 2.6)
    ctx.set_line_width(2.0); _set(ctx, (0.08, 0.04, 0.02), 0.7); ctx.stroke()


def _boss(ctx, cx, cy, trim):
    """Núm sắt: bóng đổ xuống da, thân kim loại có gradient và điểm sáng."""
    ox, oy = _SHADOW_DIR[0] * 1.8, _SHADOW_DIR[1] * 1.8
    ctx.new_path(); ctx.arc(cx + ox, cy + oy, 5.6, 0, TAU)
    _set(ctx, (0.05, 0.03, 0.01), 0.55); ctx.fill()
    rg = cairo.RadialGradient(cx + LIGHT[0] * 1.8, cy + LIGHT[1] * 1.8, 0.8, cx, cy, 5.2)
    rg.add_color_stop_rgb(0.0, 0.97, 0.96, 0.92)
    rg.add_color_stop_rgb(0.55, *IRON)
    rg.add_color_stop_rgb(1.0, *shade(IRON, 0.5))
    ctx.new_path(); ctx.arc(cx, cy, 5.2, 0, TAU)
    ctx.set_source(rg); ctx.fill_preserve()
    _set(ctx, OUTLINE); ctx.set_line_width(1.3); ctx.stroke()
    _circle(ctx, cx - 1.7, cy - 1.9, 1.3, (1.0, 1.0, 0.96), outline=False)
    for i in range(6):
        a = TAU * i / 6 + 0.3
        rx, ry = cx + 9.0 * math.cos(a), cy + 9.0 * math.sin(a)
        _circle(ctx, rx + 0.5, ry + 0.6, 1.1, (0.05, 0.03, 0.01), outline=False)
        _circle(ctx, rx, ry, 1.1, shade(LEATHER, 0.45), outline=False)
        _circle(ctx, rx - 0.3, ry - 0.4, 0.45, LEATHER_HI, outline=False)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    ph = ph % 1.0
    ang, lift, spark = _angle(anim, ph)
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    paint = hex2rgb(kit.get("mau_co", "#B71C1C"))
    bind = mix(trim, LEATHER, 0.35)
    notch = NOTCH if state == "broken" else None
    cx, cy = CX, CY

    ctx.save()
    ctx.translate(0, -lift)
    ctx.rotate(math.radians(ang))

    # 1. bóng đổ ba lớp
    _drop_shadow(ctx, cx, cy, notch)

    # 2. thân da với gradient, terminator và điểm bóng
    pts = _disc(cx, cy, R, notch)
    _body(ctx, cx, cy, notch, pts)

    # 3. vòng sơn màu cờ: nền sơn + chấm vàng có viền
    ctx.new_path()
    ctx.arc(cx, cy, R * 0.66, 0, TAU)
    ctx.set_line_width(R * 0.14)
    _set(ctx, paint, 0.95); ctx.stroke()
    ctx.new_path()
    ctx.arc(cx, cy, R * 0.66 + R * 0.07, 0, TAU)
    ctx.set_line_width(0.7); _set(ctx, OUTLINE, 0.6); ctx.stroke()
    for i in range(14):
        a = TAU * i / 14
        px, py = cx + R * 0.66 * math.cos(a), cy + R * 0.66 * math.sin(a)
        # chấm vàng có bóng nhỏ về phía khuất sáng và điểm sáng về phía nguồn
        _circle(ctx, px - LIGHT[0] * 0.5, py - LIGHT[1] * 0.5, 1.5, shade(trim, 0.6), outline=False)
        _circle(ctx, px, py, 1.4, trim, lw=0.6)
        _circle(ctx, px + LIGHT[0] * 0.3 - 0.2, py + LIGHT[1] * 0.3 - 0.2, 0.5, (1.0, 1.0, 0.85), outline=False)

    # 4. vân da (hai vòng mờ)
    for rr in (R * 0.33, R * 0.88):
        ctx.new_path(); ctx.arc(cx, cy, rr, 0, TAU)
        ctx.set_line_width(0.9); _set(ctx, shade(LEATHER, 0.6), 0.45); ctx.stroke()

    # 5. đường khâu (nét đứt) và đai viền
    ctx.new_path(); _rim_arc(ctx, cx, cy, R - 2.6, notch)
    ctx.set_dash([1.8, 1.2]); ctx.set_line_width(1.3)
    _set(ctx, (0.16, 0.09, 0.04)); ctx.stroke()
    ctx.set_dash([], 0)
    ctx.new_path(); _rim_arc(ctx, cx, cy, R - 1.5, notch)
    ctx.set_line_width(3.2); _set(ctx, bind); ctx.stroke()
    # đai đón sáng sáng hơn
    ctx.new_path(); ctx.arc(cx, cy, R - 1.5, _LC - 0.8, _LC + 0.8)
    ctx.set_line_width(1.4); _set(ctx, mix(bind, (1, 1, 0.9), 0.6), 0.95); ctx.stroke()

    # 6. viền sáng (rim light) luôn hiện, rồi viền ngoài
    _rim_light(ctx, cx, cy, notch)
    ctx.new_path(); _path(ctx, pts)
    ctx.set_line_width(2.2); _set(ctx, OUTLINE); ctx.stroke()

    # 7. núm sắt và đinh tán
    _boss(ctx, cx, cy, trim)

    # 8. hiệu ứng theo trạng thái
    if state == "burning":
        ctx.new_path(); ctx.arc(cx, cy, R - 2, 0, TAU)
        ctx.set_line_width(5); _set(ctx, (0.12, 0.05, 0.02), 0.55); ctx.stroke()
        for j, (a, hgt) in enumerate(_FLAMES):
            bx, by = cx + R * math.cos(a), cy + R * math.sin(a)
            tip_h = 10 + 6 * hgt * math.sin(TAU * ph * 2 + j)
            tip = (bx + 2 * math.sin(j), by - tip_h)
            _poly_fill(ctx, [(bx - 4, by + 2), (bx + 4, by + 2), tip], (1.0, 0.55, 0.12))
            _poly_fill(ctx, [(bx - 2, by + 1), (bx + 2, by + 1), (tip[0], tip[1] + 4)], (1.0, 0.92, 0.35))

    if state == "broken":
        # vết nứt đậm ở vùng sứt mẻ, lộ mặt cắt tối
        for a0, a1, w in ((-1.9, -2.5, 1.6), (-1.6, -1.2, 1.0)):
            p0 = (cx + R * math.cos(a0), cy + R * math.sin(a0))
            p1 = (cx + R * 0.45 * math.cos((a0 + a1) / 2), cy + R * 0.45 * math.sin((a0 + a1) / 2))
            _seg(ctx, p0, p1, w, (0.08, 0.04, 0.02), outline=False)
        p2 = (cx + R * 0.6 * math.cos(-2.0), cy + R * 0.6 * math.sin(-2.0))
        _seg(ctx, p2, (p2[0] - 3, p2[1] + 2), 1.2, (0.08, 0.04, 0.02), outline=False)

    if spark > 0:
        # điểm va chạm ở mép bên phải, tia lửa tỏa ra
        ix, iy = cx + R * math.cos(0.2), cy + R * math.sin(0.2)
        ctx.new_path(); ctx.arc(ix, iy, 6 * spark + 2, 0, TAU)
        _set(ctx, (1.0, 0.95, 0.7), 0.5 * spark); ctx.fill()
        for a, length in _SPARKS:
            q = (ix + length * spark * math.cos(a), iy + length * spark * math.sin(a))
            _seg(ctx, (ix, iy), q, 1.3, (1.0, 0.85, 0.35), outline=False)

    ctx.restore()
