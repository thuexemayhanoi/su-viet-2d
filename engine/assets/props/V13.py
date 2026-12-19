# -*- coding: utf-8 -*-
"""V13 – Đao (saber), vũ khí cận chiến của lính đao khiên Việt, vẽ kiểu cắt giấy bằng cairo.

Gốc tọa độ = điểm cầm tay. Trục đao nằm theo trục x sau khi xoay theo góc θ (y hướng xuống).
Đơn vị: 100 = 1,8 m. Đao dài khoảng 0,95 m (≈ 53 đơn vị): chuôi + chắn + lưỡi 40 đơn vị.
Ánh sáng: một nguồn chính phía trên bên trái (hướng cố định trong thế giới). Nửa lưỡi hướng về
nguồn sáng được tô sáng, nửa đối diện tối đổ khối. Bóng đổ hai lớp (loang + lõi) lệch xuống
phải trong thế giới, không xoay theo đao.
"""
import math
from engine.rig import hex2rgb, shade, mix, OUTLINE

TAU = math.tau

META = {
    "id": "V13",
    "ten": "Đao",
    "length_m": 0.95,
    "kind": "weapon",
    "engine_type": "saber",
    "phe": "Việt",
    "dong_tac": "chém",
}

# Hướng tới nguồn sáng trong thế giới (trên bên trái), đã chuẩn hoá.
_LX, _LY = -0.55, -0.835
_SHADOW_OFF = (2.4, 3.2)          # bóng đổ lệch xuống phải (world space)

_SWING0 = -2.2
_BLADE_U0 = 12.0
_BLADE_LEN = 40.0
_NSTEP = 12
_SNAP_T = 0.55
_STEEL_LIT = (0.93, 0.95, 0.98)
_STEEL_DARK = (0.38, 0.41, 0.46)


def _w(t):
    """Bề rộng lưỡi theo t∈[0,1]: dày ở chuôi, thon về mũi, có sống dày."""
    return 4.6 * (1.0 - t) ** 0.8 + 0.9 * math.sin(math.pi * t) * (1.0 - t) + 0.4


def _blade(t0, t1):
    """(đường sống, đường cạnh) của lưỡi trong t0..t1, toạ độ cục bộ (u, n)."""
    sp, ed = [], []
    for i in range(_NSTEP + 1):
        t = t0 + (t1 - t0) * i / _NSTEP
        u = _BLADE_U0 + _BLADE_LEN * t
        ns = -1.2 - 1.5 * t * t
        sp.append((u, ns))
        ed.append((u, ns + _w(t)))
    return sp, ed


def _tipxf(p):
    """Mảnh mũi sau khi gãy: xoay quanh điểm gãy rồi dịch nhẹ ra."""
    us = _BLADE_U0 + _BLADE_LEN * _SNAP_T
    a = 0.4
    x, y = p[0] - us, p[1]
    c, s = math.cos(a), math.sin(a)
    return (x * c - y * s + us + 1.5, x * s + y * c + 3.0)


def _angle(anim, ph):
    """Góc θ của đao (radian, 0 = nằm ngang sang phải, âm = chĩa lên)."""
    s = math.sin(TAU * ph)
    if anim in ("walk", "run"):
        amp = 0.22 if anim == "walk" else 0.40
        return -0.15 + amp * s
    if anim in ("attack", "slash"):
        if ph < 0.35:
            return -2.6 + 0.4 * (ph / 0.35)
        if ph < 0.6:
            k = (ph - 0.35) / 0.25
            return _SWING0 + 2.7 * k * k
        k = (ph - 0.6) / 0.4
        return 0.5 - 0.75 * k
    if anim == "die":
        return 0.9 + 0.5 * min(1.0, ph)
    if anim == "dead":
        return 1.35
    return -0.25 + 0.04 * s


def _lit_sign(th):
    """+1 nếu mặt cục bộ +y (phía cạnh) quay về ánh sáng, -1 nếu mặt -y quay về ánh sáng.
    Pháp tuyến +y trong thế giới là R(th)·(0,1) = (-sin th, cos th)."""
    nx, ny = -math.sin(th), math.cos(th)
    return 1.0 if (nx * _LX + ny * _LY) > 0 else -1.0


def _mid(sp, ed):
    return [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(sp, ed)]


def _parts(ctx, kit, state, ph, shadow, alpha=0.22, th=0.0, grow=0.0):
    """Vẽ đao trong hệ cục bộ đã xoay.
    shadow=True: chỉ tô bóng với alpha; grow>0 làm bóng loang ra bằng nét viền cùng màu."""
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    wood = hex2rgb(kit.get("mau_giap", "#5D4037"))
    bronze = mix(trim, (0.42, 0.30, 0.14), 0.35)
    cord = mix(shade(trim, 0.5), (0.10, 0.07, 0.05), 0.30)
    lit = _lit_sign(th)

    def shadow_fill():
        ctx.set_source_rgba(0.0, 0.0, 0.0, alpha)
        if grow > 0:
            ctx.set_line_width(2.0 * grow)
            ctx.set_line_join(1)
            ctx.fill_preserve()
            ctx.stroke()
        else:
            ctx.fill()

    def poly(pts, rgb, outline=True, lw=1.2):
        ctx.new_path()
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        ctx.close_path()
        if shadow:
            return shadow_fill()
        ctx.set_source_rgb(*rgb)
        if outline:
            ctx.fill_preserve()
            ctx.set_source_rgb(*OUTLINE)
            ctx.set_line_width(lw)
            ctx.stroke()
        else:
            ctx.fill()

    def disc(x, y, r, rgb):
        ctx.new_path()
        ctx.arc(x, y, r, 0, TAU)
        if shadow:
            return shadow_fill()
        ctx.set_source_rgb(*rgb)
        ctx.fill_preserve()
        ctx.set_source_rgb(*OUTLINE)
        ctx.set_line_width(1.2)
        ctx.stroke()

    def line(pts, rgb, w, a=1.0):
        if shadow:
            return
        ctx.new_path()
        ctx.set_line_cap(1)
        ctx.set_line_width(w)
        ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        ctx.stroke()

    # ---- chuôi: đốc tròn, cán quấn dây, chắn tay
    disc(-8.5, 0.5, 3.0, bronze)
    if not shadow:
        line([(-9.8, -0.8), (-9.8, 0.4)], mix(bronze, (1, 1, 1), 0.6), 0.9)
    poly([(-6.0, -1.7), (9.0, -1.7), (9.0, 2.7), (-6.0, 2.7)], shade(wood, 0.85))
    if not shadow:
        # nửa cán hướng về đèn sáng hơn; nửa kia tối
        lit_c = mix(wood, (1.0, 0.9, 0.7), 0.30)
        dark_c = shade(wood, 0.55)
        top_c, bot_c = (lit_c, dark_c) if lit < 0 else (dark_c, lit_c)
        line([(-6.0, -1.0), (9.0, -1.0)], top_c, 1.1)
        line([(-6.0, 1.9), (9.0, 1.9)], bot_c, 1.0)
        for i in range(6):
            u = -4.5 + i * 2.4
            line([(u, -1.7), (u + 1.2, 2.7)], cord, 1.0)
    # chắn tay: thanh ngang đồng
    poly([(9.0, -3.4), (12.8, -3.4), (12.8, 4.4), (9.0, 4.4)], bronze)
    if not shadow:
        line([(9.5, -2.8), (12.2, -2.8)], mix(bronze, (1, 1, 1), 0.5), 0.9)
        line([(12.3, -2.2), (12.3, 3.8)], shade(bronze, 0.5), 0.8)

    # ---- lưỡi
    def blade_draw(t0, t1, xf):
        sp, ed = _blade(t0, t1)
        f = xf if xf is not None else (lambda p: p)
        sp = [f(p) for p in sp]
        ed = [f(p) for p in ed]
        mid = _mid(sp, ed)
        poly(sp + ed[::-1], _STEEL_DARK)          # thân tối làm nền
        if shadow:
            return
        # nửa hướng về đèn sáng: thép sáng; đường sống/cạnh là phía sáng
        if lit > 0:
            poly(mid + ed[::-1], _STEEL_LIT, outline=False)
            edge = [(p[0], p[1] - 0.25) for p in ed[1:-1]]
            hl = [(p[0], p[1] + 0.2) for p in mid[1:-3]]
        else:
            poly(sp + mid[::-1], _STEEL_LIT, outline=False)
            edge = [(p[0], p[1] + 0.25) for p in sp[1:-1]]
            hl = [(p[0], p[1] - 0.2) for p in mid[1:-3]]
        line(edge, (1.0, 1.0, 1.0), 1.0, 0.95)              # vệt sáng dọc lưỡi
        line(hl, (1.0, 1.0, 1.0), 0.5, 0.55)
        spine_dark = sp[1:-4]
        line(spine_dark, OUTLINE, 0.6, 0.7)                 # viền sống đao
        poly(sp + ed[::-1], (0, 0, 0), outline=False)       # không dùng: giữ viền ngoài
        ctx.new_path()
        ctx.move_to(*sp[0])
        for p in sp[1:] + ed[::-1]:
            ctx.line_to(*p)
        ctx.close_path()
        ctx.set_source_rgb(*OUTLINE)
        ctx.set_line_width(0.9)
        ctx.stroke()

    if state == "broken":
        blade_draw(0.0, _SNAP_T, None)
        blade_draw(_SNAP_T + 0.03, 1.0, _tipxf)
    else:
        blade_draw(0.0, 1.0, None)

    # ---- lửa (burning): đung đưa theo ph, không dùng random
    if state == "burning" and not shadow:
        sp, ed = _blade(0.0, 1.0)
        line(_mid(sp, ed), (1.0, 0.55, 0.15), 6.0 + 2.0 * math.sin(TAU * ph * 2), 0.22)
        for k in range(6):
            t = 0.12 + 0.14 * k
            u = _BLADE_U0 + _BLADE_LEN * t
            n = -1.2 - 1.5 * t * t + _w(t) * 0.5
            h = 4.5 + 3.0 * abs(math.sin(TAU * ph * 2 + k * 1.3))
            sway = 0.8 * math.sin(TAU * ph * 3 + k)
            ctx.new_path()
            ctx.set_source_rgba(1.0, 0.45, 0.10, 0.20)
            ctx.arc(u, n - 1.5, 5.5, 0, TAU)
            ctx.fill()
            ctx.new_path()
            ctx.move_to(u - 2.0, n - 1.0)
            ctx.line_to(u + 2.0, n - 1.0)
            ctx.line_to(u + sway, n - 1.0 - h)
            ctx.close_path()
            ctx.set_source_rgba(1.0, 0.60, 0.15, 0.90)
            ctx.fill()
            ctx.new_path()
            ctx.move_to(u - 1.0, n - 1.0)
            ctx.line_to(u + 1.0, n - 1.0)
            ctx.line_to(u + sway * 0.6, n - 1.0 - h * 0.55)
            ctx.close_path()
            ctx.set_source_rgba(1.0, 0.92, 0.45, 0.85)
            ctx.fill()


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ đao. Gốc = điểm cầm tay, hướng sang phải.
    anim: idle | walk | run | attack/slash | die | dead.
    state: normal | burning | broken.
    """
    th = _angle(anim, ph)
    ctx.save()
    # vệt quét khi chém: quạt cắt giấy, viền tối rõ hơn
    if anim in ("attack", "slash") and 0.35 <= ph <= 0.6:
        ctx.new_path()
        ctx.move_to(0.0, 0.0)
        ctx.arc(0.0, 0.0, 52.0, _SWING0, th)
        ctx.close_path()
        ctx.set_source_rgba(1.0, 0.98, 0.9, 0.28)
        ctx.fill_preserve()
        ctx.set_source_rgba(0.10, 0.07, 0.05, 0.75)
        ctx.set_line_width(1.4)
        ctx.stroke()
    # bóng đổ hai lớp: lớp loang (nhạt) + lớp lõi (đậm); offset trong thế giới
    for grow, a in ((1.8, 0.14), (0.0, 0.34)):
        ctx.save()
        ctx.translate(_SHADOW_OFF[0], _SHADOW_OFF[1])
        ctx.rotate(th)
        _parts(ctx, kit, state, ph, True, alpha=a, th=th, grow=grow)
        ctx.restore()
    # đao thật
    ctx.save()
    ctx.rotate(th)
    _parts(ctx, kit, state, ph, False, th=th)
    ctx.restore()
    ctx.restore()
