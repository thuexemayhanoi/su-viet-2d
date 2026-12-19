# -*- coding: utf-8 -*-
"""V11 - Kiếm đồng (Âu Lạc, thế kỷ 3 TCN). Đạo cụ vũ khí cận chiến vẽ bằng cairo.
Gốc (0,0) = tâm chuôi (chỗ tay cầm). Mũi kiếm hướng sang phải. 100 đơn vị = 1,8 m.
Nguồn sáng: mặt trời phía trên-trái. Bóng đổ là hình chiếu của kiếm lệch xuống-phải theo
HƯỚNG SÁNG CỐ ĐỊNH (LIGHT_DIR), xoay cùng góc kiếm như một vật thể nằm trên mặt đất."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "V11", "ten": "Kiếm đồng", "length_m": 0.6, "kind": "weapon"}

TAU = math.tau
BRONZE = (0.70, 0.52, 0.24)
BRONZE_LT = mix(BRONZE, (1.0, 0.93, 0.66), 0.45)
BRONZE_DK = shade(BRONZE, 0.62)
PATINA = (0.25, 0.62, 0.52)
PATINA_DK = (0.16, 0.42, 0.36)
GRIP = (0.30, 0.19, 0.11)
GRIP_LT = mix(GRIP, (0.70, 0.50, 0.30), 0.40)
GRIP_DK = shade(GRIP, 0.6)
EMBER = (1.0, 0.55, 0.15)
SHADOW_RGB = (0.08, 0.05, 0.02)

B_UP = (7.5, -4.4)
B_LO = (7.5, 4.4)
TIP = (31.0, 0.0)
C_UP = (17.0, -8.2)
C_LO = (17.0, 8.2)
BROKEN_TIP_X = 19.0

# Chắn tay kiểu quillon đồng: thân rộng, hai đầu cuộn xuống/lên
GUARD = [(1.2, -10.4), (3.0, -7.2), (6.4, -3.6), (9.2, -2.6), (9.2, 2.6), (6.4, 3.6),
         (3.0, 7.2), (1.2, 10.4), (0.2, 8.6), (1.8, 4.8), (1.8, -4.8), (0.2, -8.6)]
GRIP_PTS = [(-8.6, -3.0), (2.0, -3.4), (2.0, 3.4), (-8.6, 3.0)]
POMMEL = (-11.8, 0.0, 3.4)          # đốc tròn
POMMEL_HOLE = 1.4
# gỉ xanh: (x, y, bán kính) - đặt rõ hơn, chủ yếu trên nửa dưới lưỡi
PATINA_SPOTS = [(12.8, 1.8, 1.5), (16.5, -1.8, 1.3), (21.0, 1.6, 1.2), (25.0, -0.9, 1.0), (14.5, 3.4, 0.9)]
LIGHT_DIR = (3.4, 5.0)              # độ lệch bóng trên mặt đất theo hướng sáng cố định


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _quad(p0, p1, p2, t):
    a = (1 - t) ** 2
    b = 2 * (1 - t) * t
    c = t * t
    return (a * p0[0] + b * p1[0] + c * p2[0], a * p0[1] + b * p1[1] + c * p2[1])


def _tip_x(broken):
    return BROKEN_TIP_X if broken else TIP[0]


def _blade_pts(broken):
    """Biên thân kiếm (thấu kính hoặc gãy răng cưa), lấy mẫu bezier bậc hai."""
    n = 10
    if not broken:
        up = [_quad(B_UP, C_UP, TIP, i / n) for i in range(n + 1)]
        lo = [_quad(TIP, C_LO, B_LO, i / n) for i in range(1, n + 1)]
        return up + lo
    t = (BROKEN_TIP_X, -2.2)
    up = [_quad(B_UP, (13.0, -7.4), t, i / n) for i in range(n + 1)]
    jag = [(21.4, -0.4), (19.8, 0.9), (21.6, 1.8), (19.2, 3.2)]
    lo = [_quad((19.2, 3.2), (13.0, 7.4), B_LO, i / n) for i in range(1, n + 1)]
    return up + jag + lo


def _pose(anim, ph):
    """Trả về (góc độ, dịch x, dịch y) của thân kiếm quanh chuôi."""
    s = math.sin(TAU * ph)
    if anim in ("attack", "slash"):
        if ph < 0.35:
            return (-125.0 * (ph / 0.35), 0.0, 0.0)
        if ph < 0.6:
            k = (ph - 0.35) / 0.25
            return (-125.0 + 185.0 * k, 0.0, 0.0)
        k = (ph - 0.6) / 0.4
        return (60.0 - 52.0 * k, 0.0, 0.0)
    if anim == "thrust":
        if ph < 0.5:
            k = math.sin(math.pi * ph / 0.5)
            return (-4.0, 16.0 * k, 0.0)
        return (6.0, 0.0, 0.0)
    if anim == "walk":
        return (14.0 + 5.0 * s, 0.0, 1.0 * abs(s))
    if anim == "run":
        return (18.0 + 9.0 * s, 0.0, 2.0 * abs(s))
    return (8.0 + 3.0 * s, 0.0, 0.6 * s)   # idle


def _shape_fill(ctx, broken):
    _path(ctx, _blade_pts(broken)); ctx.fill()
    _path(ctx, GUARD); ctx.fill()
    _path(ctx, GRIP_PTS); ctx.fill()
    ctx.arc(POMMEL[0], POMMEL[1], POMMEL[2], 0, TAU); ctx.fill()


def _shadow(ctx, ang, broken):
    """Bóng đổ: hình chiếu kiếm lên mặt đất, lệch theo LIGHT_DIR cố định.
    Penumbra nhiều lớp mờ dần ra ngoài, lõi đậm sát vật thể để tách khỏi nền."""
    for k in range(6):
        f = 0.5 + 0.35 * k
        ctx.save()
        ctx.translate(LIGHT_DIR[0] * f, LIGHT_DIR[1] * f)
        ctx.rotate(math.radians(ang))
        _c(ctx, SHADOW_RGB, 0.07)
        _shape_fill(ctx, broken)
        ctx.restore()
    ctx.save()
    ctx.translate(LIGHT_DIR[0] * 0.3, LIGHT_DIR[1] * 0.3)
    ctx.rotate(math.radians(ang))
    _c(ctx, SHADOW_RGB, 0.30)
    _shape_fill(ctx, broken)
    ctx.restore()
    # tiếp xúc: bóng đậm nhỏ ngay dưới chuôi (tay cầm đặt trên đất)
    ctx.save()
    ctx.translate(LIGHT_DIR[0] * 0.2 + 2.0, LIGHT_DIR[1] * 0.2 + 1.0)
    ctx.rotate(math.radians(ang))
    _c(ctx, SHADOW_RGB, 0.35)
    ctx.arc(-6.0, 0.0, 4.2, 0, TAU)
    ctx.fill()
    ctx.restore()


def _glow(ctx, tx, ph):
    """Vầng sáng ấm quanh thân kiếm khi nung đỏ, lập lòe nhẹ."""
    flick = 0.85 + 0.15 * math.sin(TAU * ph * 3.0)
    cx = (8.0 + tx) / 2.0
    pat = cairo.RadialGradient(cx, 0.0, 2.0, cx, 0.0, 24.0)
    pat.add_color_stop_rgba(0.0, EMBER[0], EMBER[1], EMBER[2], 0.45 * flick)
    pat.add_color_stop_rgba(1.0, EMBER[0], EMBER[1], EMBER[2], 0.0)
    ctx.set_source(pat)
    ctx.arc(cx, 0.0, 24.0, 0, TAU)
    ctx.fill()


def _tassel(ctx, ph, cord):
    """Tua dây (mau_co của kit) rủ từ đốc, đung nhẹ, có điểm sáng trên sợi."""
    sway = 1.6 * math.sin(TAU * ph)
    _seg(ctx, (POMMEL[0], 3.0), (-13.5 + sway, 11.0), 1.6, cord)
    _circle(ctx, -13.5 + sway, 11.8, 1.9, cord, lw=1.0)
    _circle(ctx, -14.1 + sway, 11.0, 0.5, mix(cord, (1, 1, 1), 0.45), outline=False)


def _pommel(ctx):
    """Đốc hình vòng đồng: khối cầu sáng trên-trái, lỗ vòng và gờ nổi."""
    x, y, r = POMMEL
    pat = cairo.RadialGradient(x - 1.2, y - 1.3, 0.5, x, y, r)
    pat.add_color_stop_rgb(0.0, *BRONZE_LT)
    pat.add_color_stop_rgb(0.6, *BRONZE)
    pat.add_color_stop_rgb(1.0, *BRONZE_DK)
    ctx.arc(x, y, r, 0, TAU)
    ctx.set_source(pat)
    ctx.fill_preserve()
    ctx.set_line_width(1.3)
    _c(ctx, OUTLINE)
    ctx.stroke()
    # gờ đồng nổi quanh đốc
    ctx.arc(x, y, r - 1.0, 0.6 * math.pi, 1.5 * math.pi)
    ctx.set_line_width(0.6)
    _c(ctx, BRONZE_DK, 0.9)
    ctx.stroke()
    # lỗ vòng đốc
    ctx.arc(x - 0.4, y, POMMEL_HOLE, 0, TAU)
    _c(ctx, OUTLINE)
    ctx.fill()
    _circle(ctx, x - 1.2, y - 1.4, 0.9, (1.0, 0.97, 0.8), outline=False)


def _grip(ctx):
    _poly(ctx, GRIP_PTS, GRIP, lw=1.3)
    ctx.save()
    _path(ctx, GRIP_PTS)
    ctx.clip()
    lg = cairo.LinearGradient(0, -3.0, 0, 3.0)
    lg.add_color_stop_rgb(0.0, *GRIP_LT)
    lg.add_color_stop_rgb(0.5, *GRIP)
    lg.add_color_stop_rgb(1.0, *GRIP_DK)
    ctx.set_source(lg)
    ctx.paint()
    ctx.set_line_width(0.9)
    _c(ctx, GRIP_DK)
    for i in range(5):                      # dây quấn chéo
        x = -7.6 + i * 2.1
        ctx.move_to(x, -3.6)
        ctx.line_to(x + 1.4, 3.6)
        ctx.stroke()
    # hai dải đồng vòng quanh chuôi
    for x in (-6.4, -2.6):
        _seg(ctx, (x, -3.6), (x, 3.6), 1.4, BRONZE, outline=False)
        _seg(ctx, (x + 0.5, -3.4), (x + 0.5, 3.4), 0.4, BRONZE_LT, outline=False)
    # guard đổ bóng lên chuôi (sáng trên-trái nên bóng ở phía phải guard)
    ctx.rectangle(-1.2, -4.0, 3.2, 8.0)
    _c(ctx, (0.0, 0.0, 0.0), 0.35)
    ctx.fill()
    ctx.restore()


def _blade(ctx, broken, burning):
    pts = _blade_pts(broken)
    tx = _tip_x(broken)
    ctx.save()
    _path(ctx, pts)
    ctx.clip()
    lg = cairo.LinearGradient(0, -6.0, 0, 6.0)  # mặt trên sáng, mặt dưới tối
    lg.add_color_stop_rgb(0.0, *BRONZE_LT)
    lg.add_color_stop_rgb(0.45, *BRONZE)
    lg.add_color_stop_rgb(1.0, *BRONZE_DK)
    ctx.set_source(lg)
    ctx.paint()
    if burning:
        _c(ctx, (1.0, 0.45, 0.10), 0.35)
        ctx.paint()
    # vai lưỡi dày: vùng gốc sát chắn có bóng và đường chuyển tiếp rõ
    ctx.rectangle(9.2, -6.0, 2.6, 12.0)
    _c(ctx, (0.0, 0.0, 0.0), 0.28)
    ctx.fill()
    _seg(ctx, (12.4, -6.0), (12.4, 6.0), 1.0, BRONZE_DK, outline=False)
    # vạt tối dọc cạnh dưới (bóng tự thân)
    ctx.move_to(9.0, 2.4)
    ctx.line_to(tx - 4.0, 1.6)
    ctx.line_to(tx - 4.0, 4.0)
    ctx.line_to(9.0, 5.0)
    ctx.close_path()
    _c(ctx, BRONZE_DK, 0.6)
    ctx.fill()
    ctx.restore()
    # gân giữa lưỡi (sống kiếm): rãnh tối và gờ sáng song song
    _seg(ctx, (9.5, 0.6), (tx - 3.5, 0.6), 1.4, mix(BRONZE, BRONZE_DK, 0.45), outline=False)
    _seg(ctx, (9.5, -0.2), (tx - 3.5, -0.2), 0.5, (1.0, 0.97, 0.85), outline=False)
    # highlight phản chiếu dọc cạnh trên
    _seg(ctx, (9.5, -3.8), (tx - 5.0, -1.1), 0.8, (1.0, 0.98, 0.88), outline=False)
    for x, y, r in PATINA_SPOTS:            # gỉ xanh rải rác, có viền tối
        if x < tx - 3.5:
            ctx.arc(x, y, r, 0, TAU)
            _c(ctx, PATINA_DK, 0.7)
            ctx.fill()
            ctx.arc(x - 0.3, y - 0.3, r * 0.6, 0, TAU)
            _c(ctx, PATINA, 0.8)
            ctx.fill()
    _path(ctx, pts)
    ctx.set_line_width(1.4)
    _c(ctx, OUTLINE)
    ctx.stroke()


def _guard(ctx):
    _poly(ctx, GUARD, BRONZE, lw=1.3)
    _seg(ctx, (3.0, -6.4), (7.6, -2.6), 1.1, BRONZE_LT, outline=False)
    _seg(ctx, (3.0, 5.6), (7.4, 2.4), 0.9, BRONZE_DK, outline=False)
    # đinh tán trung tâm và đầu cuộn
    _circle(ctx, 5.0, 0.0, 1.2, BRONZE_LT, lw=0.8)
    _circle(ctx, 1.0, -9.6, 0.8, (1.0, 0.95, 0.75), outline=False)
    _circle(ctx, 1.0, 9.6, 0.8, BRONZE_DK, outline=False)


def _embers(ctx, ph, tx):
    for i in range(7):
        t = (ph * 2.0 + i * 0.143) % 1.0
        x = 10.0 + (tx - 12.0) * ((i * 0.37) % 1.0)
        y = -3.0 - 14.0 * t
        a = 0.85 * (1.0 - t)
        r = 0.9 + 0.9 * (1.0 - t)
        ctx.arc(x, y, r, 0, TAU)
        ctx.set_source_rgba(1.0, 0.62, 0.20, a)
        ctx.fill()


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ kiếm đồng. Gốc = chuôi cầm. state: normal | burning | broken."""
    ph = ph % 1.0
    broken = state == "broken"
    burning = state == "burning"
    ang, tx, ty = _pose(anim, ph)
    cord = hex2rgb(kit.get("mau_co", "#B71C1C"))

    ctx.save()
    ctx.translate(tx, ty)
    _shadow(ctx, ang, broken)           # bóng vẽ trước, nằm dưới kiếm
    ctx.rotate(math.radians(ang))
    if burning:
        _glow(ctx, _tip_x(broken), ph)
    _tassel(ctx, ph, cord)
    _pommel(ctx)
    _grip(ctx)
    _blade(ctx, broken, burning)
    _guard(ctx)
    if burning:
        _embers(ctx, ph, _tip_x(broken))
    ctx.restore()
