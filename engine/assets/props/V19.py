# -*- coding: utf-8 -*-
"""V19 - Gậy sắt (cận chiến, engine 'staff'), vẽ kiểu cắt giấy bằng cairo.
Gốc (0,0) = chỗ cầm tay; hướng sang phải; 100 đơn vị = 1,8 m.
Góc đo từ phương thẳng đứng xuống (0 = chĩa xuống, +90 = chĩa về phía trước).
Chỉ dùng math, cairo và các helper của engine.rig."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "V19", "ten": "Gậy sắt", "length_m": 1.3, "kind": "weapon"}

TAU = math.tau
LIGHT = (-0.55, -0.83)          # hướng tới nguồn sáng: trên-trái (chiều sớm)
IRON = (0.62, 0.64, 0.68)
IRON_HI = (0.96, 0.97, 0.99)
IRON_SH = (0.36, 0.38, 0.42)
IRON_DK = (0.15, 0.16, 0.19)
FLAME_OUT = (1.0, 0.45, 0.08)
FLAME_IN = (1.0, 0.90, 0.35)

DEFAULT_KIT = {
    "mau_ao": "#B71C1C",
    "mau_giap": "#5D4037",
    "mau_vien": "#FFC107",
    "mau_co": "#B71C1C",
}


# ---------------------------------------------------------------- tiện ích
def _ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def _lit(rgb, facing):
    """facing in [-1, 1]: 1 = đối diện nguồn sáng, -1 = khuất."""
    if facing >= 0:
        return mix(rgb, (1.0, 0.97, 0.9), 0.35 * facing)
    return shade(rgb, 1.0 + 0.5 * facing)


def _path_poly(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _ellipse_path(ctx, cx, cy, rx, ry, rot_deg):
    """Thêm ellipse vào path hiện tại (không xóa path cũ)."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(math.radians(rot_deg))
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1.0, 0, TAU)
    ctx.restore()


# ---------------------------------------------------------------- tư thế
def _angle(anim, ph):
    """Góc thân gậy (độ)."""
    s = math.sin(TAU * ph)
    if anim in ("walk", "carry"):
        return -115.0 + 6.0 * s
    if anim in ("swing", "attack"):
        if ph < 0.42:
            return -150.0 + 220.0 * _ease(ph / 0.42)
        if ph < 0.55:
            return 70.0 - 10.0 * (ph - 0.42) / 0.13
        return 60.0 - 60.0 * _ease((ph - 0.55) / 0.45)
    if anim == "rest":
        return 0.0
    return 18.0 + 4.0 * s


# ---------------------------------------------------------------- hình học
def _geom(a, d, n, nl, state):
    def T(t):
        return (d[0] * t, d[1] * t)

    def quad(t0, t1, h0, h1):
        p0, p1 = T(t0), T(t1)
        return [(p0[0] + n[0] * h0, p0[1] + n[1] * h0), (p1[0] + n[0] * h1, p1[1] + n[1] * h1),
                (p1[0] - n[0] * h1, p1[1] - n[1] * h1), (p0[0] - n[0] * h0, p0[1] - n[1] * h0)]

    head_c = T(64.0)
    head_rot = 90.0 - a
    broken = state == "broken"
    if broken:
        head_c = (head_c[0] + nl[0] * 5.0 - d[0] * 2.0, head_c[1] + nl[1] * 5.0 - d[1] * 2.0)
        head_rot += 14.0
    return {
        "T": T, "quad": quad, "head_c": head_c, "head_rot": head_rot,
        "grip": quad(-4.0, 20.0, 4.6, 4.6),
        "collar": quad(20.0, 24.0, 5.0, 5.0),
        "shaft": quad(24.0, 56.0, 3.3, 2.7),
        "head_rx": 8.5, "head_ry": 6.6,
        "broken": broken,
    }


# ---------------------------------------------------------------- bóng
def _shadow(ctx, g, contact):
    """Bóng đổ hai lớp lệch về phía đối diện nguồn sáng, cộng bóng tiếp xúc ở chỗ cầm."""
    ctx.save()
    shapes = [g["grip"], g["collar"], g["shaft"]]
    # lớp mềm ngoài
    ctx.translate(-LIGHT[0] * 9.0, -LIGHT[1] * 9.0)
    ctx.set_source_rgba(0.05, 0.03, 0.02, 0.12)
    ctx.set_line_width(5.0)
    ctx.set_line_join(1)
    for pts in shapes:
        _path_poly(ctx, pts)
        ctx.stroke_preserve()
        ctx.new_path()
    _ellipse_path(ctx, g["head_c"][0], g["head_c"][1], g["head_rx"] + 2.8, g["head_ry"] + 2.8, g["head_rot"])
    ctx.fill()
    # lớp lõi đậm
    ctx.translate(LIGHT[0] * 3.0, LIGHT[1] * 3.0)
    ctx.set_source_rgba(0.05, 0.03, 0.02, 0.30)
    for pts in shapes:
        _path_poly(ctx, pts)
        ctx.fill()
    _ellipse_path(ctx, g["head_c"][0], g["head_c"][1], g["head_rx"], g["head_ry"], g["head_rot"])
    ctx.fill()
    ctx.restore()
    # bóng tiếp xúc dưới chỗ cầm và điểm chạm
    ctx.save()
    ctx.set_source_rgba(0.05, 0.03, 0.02, contact)
    _ellipse_path(ctx, 0.0, 1.5, 6.5, 2.6, 0.0)
    ctx.fill()
    ctx.restore()


# ---------------------------------------------------------------- lửa
def _burning(ctx, g, ph):
    hx, hy = g["head_c"]
    flick = 0.85 + 0.15 * math.sin(TAU * ph * 3)
    pat = cairo.RadialGradient(hx, hy, 2.0, hx, hy, 30.0 * flick)
    pat.add_color_stop_rgba(0.0, 1.0, 0.75, 0.25, 0.65)
    pat.add_color_stop_rgba(0.6, 1.0, 0.45, 0.08, 0.30)
    pat.add_color_stop_rgba(1.0, 1.0, 0.30, 0.05, 0.0)
    ctx.new_path()
    ctx.set_source(pat)
    ctx.arc(hx, hy, 30.0 * flick, 0, TAU)
    ctx.fill()
    for i in range(5):
        bx = hx + (i - 2) * 5.0
        by = hy - 6.0
        h = 12.0 + 7.0 * math.sin(TAU * ph * 2 + i * 1.3)
        w = 4.5
        _poly(ctx, [(bx - w, by), (bx + w * 0.3, by - h), (bx + w, by)], FLAME_OUT, outline=False)
        _poly(ctx, [(bx - w * 0.5, by), (bx, by - h * 0.55), (bx + w * 0.5, by)], FLAME_IN, outline=False)


# ---------------------------------------------------------------- khối trụ
def _cyl(ctx, pts, base, mid, nl, hw, lw=1.8):
    """Trụ ba dải: sáng phía nguồn, trung tính giữa, tối phía khuất; có dải phản quang."""
    g = cairo.LinearGradient(mid[0] + nl[0] * hw, mid[1] + nl[1] * hw,
                             mid[0] - nl[0] * hw, mid[1] - nl[1] * hw)
    g.add_color_stop_rgb(0.0, *_lit(base, 1.0))
    g.add_color_stop_rgb(0.45, *base)
    g.add_color_stop_rgb(0.80, *_lit(base, -0.7))
    g.add_color_stop_rgb(1.0, *_lit(base, -1.0))
    _path_poly(ctx, pts)
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_line_width(lw)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke()


def _sheen(ctx, a, b, nl, off, w, rgb, alpha=0.85):
    ctx.set_line_cap(1)
    ctx.set_line_width(w)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], alpha)
    ctx.move_to(a[0] + nl[0] * off, a[1] + nl[1] * off)
    ctx.line_to(b[0] + nl[0] * off, b[1] + nl[1] * off)
    ctx.stroke()


# ---------------------------------------------------------------- thân
def _draw_body(ctx, g, k, d, n, nl, ph):
    T = g["T"]
    wrap = hex2rgb(k["mau_giap"])
    gold = hex2rgb(k["mau_vien"])
    red = hex2rgb(k["mau_co"])

    # tua đỏ ở đuôi cán
    base = T(-4.0)
    sway = 2.0 * math.sin(TAU * ph)
    for i in range(4):
        sx = (i - 1.5) * 1.6
        tip = (base[0] - d[0] * 9.0 + n[0] * (sx + sway), base[1] + 11.0 - d[1] * 9.0 + n[1] * sx)
        facing = 0.8 if (n[0] * nl[0] + n[1] * nl[1]) * (sx + sway) >= 0 else -0.8
        _seg(ctx, base, tip, 2.6, shade(_lit(red, facing), 0.9))

    # cán bọc vải
    _cyl(ctx, g["grip"], wrap, T(8.0), nl, 4.6)
    for t in (-1.0, 3.0, 7.0, 11.0, 15.0, 19.0):
        p = T(t)
        _seg(ctx, (p[0] + n[0] * 4.6 + d[0] * 1.0, p[1] + n[1] * 4.6 + d[1] * 1.0),
             (p[0] - n[0] * 4.6 - d[0] * 1.0, p[1] - n[1] * 4.6 - d[1] * 1.0), 1.0,
             shade(wrap, 0.6), outline=False)

    # vành đệm vàng
    _cyl(ctx, g["collar"], gold, T(22.0), nl, 5.0, lw=1.2)

    # thân sắt: trụ kim loại ba dải + phản quang
    _cyl(ctx, g["shaft"], IRON, T(40.0), nl, 3.3)
    p0, p1 = T(26.0), T(54.0)
    _sheen(ctx, p0, p1, nl, 1.6, 0.9, IRON_HI, 0.9)
    _sheen(ctx, p0, p1, nl, -2.0, 0.8, IRON_DK, 0.55)

    # hai đai sắt đậm, có viền phản quang
    for t in (33.0, 45.0):
        c = T(t)
        q = [(c[0] + n[0] * 4.8 + d[0] * 1.6, c[1] + n[1] * 4.8 + d[1] * 1.6),
             (c[0] + n[0] * 4.8 - d[0] * 1.6, c[1] + n[1] * 4.8 - d[1] * 1.6),
             (c[0] - n[0] * 4.8 - d[0] * 1.6, c[1] - n[1] * 4.8 - d[1] * 1.6),
             (c[0] - n[0] * 4.8 + d[0] * 1.6, c[1] - n[1] * 4.8 + d[1] * 1.6)]
        _poly(ctx, q, IRON_DK, lw=1.2)
        _sheen(ctx, (c[0] - d[0] * 1.2, c[1] - d[1] * 1.2), (c[0] + d[0] * 1.2, c[1] + d[1] * 1.2),
               nl, 3.0, 0.9, IRON_HI, 0.8)

    # đầu gậy: cầu kim loại, gradient trong không gian thiết bị, lệch về nguồn sáng
    hx, hy = g["head_c"]
    rx, ry, rot = g["head_rx"], g["head_ry"], g["head_rot"]
    hl = (hx + LIGHT[0] * 3.0, hy + LIGHT[1] * 3.0)
    pat = cairo.RadialGradient(hl[0], hl[1], 0.8, hx, hy, 9.5)
    pat.add_color_stop_rgb(0.0, *IRON_HI)
    pat.add_color_stop_rgb(0.35, *IRON)
    pat.add_color_stop_rgb(0.75, *IRON_SH)
    pat.add_color_stop_rgb(1.0, *IRON_DK)
    _ellipse_path(ctx, hx, hy, rx, ry, rot)
    ctx.set_source(pat)
    ctx.fill_preserve()
    ctx.set_source_rgb(*OUTLINE)
    ctx.set_line_width(1.4)
    ctx.stroke()
    ctx.new_path()

    # điểm phản quang trên đầu gậy
    ctx.set_source_rgba(1.0, 1.0, 1.0, 0.75)
    _ellipse_path(ctx, hl[0], hl[1], 2.2, 1.4, rot)
    ctx.fill()

    # ba gờ ngang trên đầu gậy (màu tối, nổi trên nền sáng)
    axis = (d[0], d[1])
    for off in (-3.5, 0.0, 3.5):
        c = (hx + axis[0] * off, hy + axis[1] * off)
        _seg(ctx, (c[0] + n[0] * 6.2, c[1] + n[1] * 6.2), (c[0] - n[0] * 6.2, c[1] - n[1] * 6.2),
             1.1, IRON_DK, outline=False)
    # nắp đuôi đầu gậy: đinh tán đen có viền sáng
    cap = (hx + d[0] * (rx - 1.0), hy + d[1] * (rx - 1.0))
    _circle(ctx, cap[0], cap[1], 2.2, IRON_DK, lw=1.0)
    _circle(ctx, cap[0] + LIGHT[0] * 0.6, cap[1] + LIGHT[1] * 0.6, 0.7, IRON_HI, outline=False)

    if g["broken"]:
        c = T(38.0)
        _seg(ctx, (c[0] + n[0] * 3.6, c[1] + n[1] * 3.6), (c[0] - n[0] * 3.6, c[1] - n[1] * 3.6),
             1.4, (0.10, 0.07, 0.05), outline=False)
        s = T(40.0)
        _poly(ctx, [(s[0] + n[0] * 3.0, s[1] + n[1] * 3.0),
                    (s[0] + n[0] * 5.5 + d[0] * 3.0, s[1] + n[1] * 5.5 + d[1] * 3.0),
                    (s[0] + n[0] * 2.0 + d[0] * 6.0, s[1] + n[1] * 2.0 + d[1] * 6.0)], IRON_DK, lw=1.0)


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ gậy sắt quanh gốc = chỗ cầm tay. state: normal | burning | broken."""
    k = dict(DEFAULT_KIT)
    if kit:
        k.update({key: kit[key] for key in DEFAULT_KIT if key in kit})

    ph = ph % 1.0
    a = _angle(anim, ph)
    ar = math.radians(a)
    d = (math.sin(ar), math.cos(ar))
    n = (-d[1], d[0])
    nl = n if (n[0] * LIGHT[0] + n[1] * LIGHT[1]) >= 0 else (-n[0], -n[1])
    g = _geom(a, d, n, nl, state)

    ctx.save()
    _shadow(ctx, g, 0.22 if state != "burning" else 0.10)
    if state == "burning":
        _burning(ctx, g, ph)
    _draw_body(ctx, g, k, d, n, nl, ph)
    ctx.restore()
