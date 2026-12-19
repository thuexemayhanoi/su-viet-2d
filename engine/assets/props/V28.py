# -*- coding: utf-8 -*-
"""V28 - Thang mây (thang công thành) kiểu cắt giấy 2D, vẽ bằng cairo.
Gốc (0,0) = điểm chân thang chạm đất. Thang nghiêng lên hướng phải. 100 đơn vị = 1,8 m.
Nguồn sáng: trên-trái, bóng đổ rơi về phía phải trên mặt đất (hình chiếu thật)."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, draw_human

TAU = math.tau
META = {"id": "V28", "ten": "Thang mây", "loai": "Công thành", "engine_type": "ladder",
        "length_m": 4.0, "kind": "prop"}

L_FULL = 220.0      # dài dọc thang (~4 m)
ANG_END = 62.0      # góc nghiêng khi đã dựng xong (độ so với mặt đất)
ANG_START = 8.0     # góc khi đang nằm gần ngang lúc dựng
GAP = 17.0          # nửa khoảng cách giữa hai thành thang
N_RUNG = 8          # số thanh ngang
K_SHADOW = 0.5      # độ lệch bóng theo chiều cao (nguồn sáng trên-trái)
WOOD = (0.52, 0.36, 0.20)
IRON = (0.42, 0.42, 0.47)
IRON_LIT = (0.80, 0.80, 0.84)
SHADOW = (0.10, 0.08, 0.05)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _axes(ang):
    """u: hướng dọc thang (lên-phải); n: pháp tuyến (xuống-phải, về phía người xem)."""
    th = math.radians(ang)
    return (math.cos(th), -math.sin(th)), (math.sin(th), math.cos(th))


def _at(u, n, s, off=0.0):
    return (u[0] * s + n[0] * off, u[1] * s + n[1] * off)


def _ground(P):
    """Hình chiếu của một điểm trên mặt đất theo hướng nguồn sáng."""
    h = max(0.0, -P[1])
    return (P[0] + h * K_SHADOW, 0.0)


def _fill(ctx, pts, rgb, a):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _c(ctx, rgb, a)
    ctx.fill()


def _shadow(ctx, u, n, L, rungs):
    """Bóng đổ thật: hình chiếu của hai thành và các thanh ngang, cộng bóng tiếp xúc ở chân."""
    ctx.save()
    body = [_ground(_at(u, n, 0, -GAP)), _ground(_at(u, n, L, -GAP)),
            _ground(_at(u, n, L, GAP)), _ground(_at(u, n, 0, GAP))]
    _fill(ctx, body, SHADOW, 0.30)
    ctx.set_line_cap(1)
    for _s, a, b in rungs:
        ga, gb = _ground(a), _ground(b)
        ctx.move_to(*ga); ctx.line_to(*gb)
        _c(ctx, SHADOW, 0.30); ctx.set_line_width(2.5); ctx.stroke()
    # bóng tiếp xúc quanh hai chân thang
    for off in (-GAP, GAP):
        p = _at(u, n, 0, off)
        ctx.save()
        ctx.translate(p[0] + 4, 1.5)
        ctx.scale(12, 3.5)
        ctx.arc(0, 0, 1, 0, TAU)
        ctx.restore()
        _c(ctx, SHADOW, 0.40); ctx.fill()
    ctx.restore()


def _rail(ctx, p, q, n, col, lit, dark, far=False):
    """Thành thang: viền nâu, thân màu, dải sáng về phía nguồn sáng, dải tối phía bóng."""
    k = 0.85 if far else 1.0
    body = shade(col, k)
    _seg(ctx, p, q, 7.5, body)
    hi = mix(lit, body, 0.1)
    _seg(ctx, (p[0] - n[0] * 2.2, p[1] - n[1] * 2.2), (q[0] - n[0] * 2.2, q[1] - n[1] * 2.2),
         1.8, hi, outline=False)
    _seg(ctx, (p[0] - n[0] * 3.0, p[1] - n[1] * 3.0), (q[0] - n[0] * 3.0, q[1] - n[1] * 3.0),
         0.9, mix(hi, (1, 1, 1), 0.35), outline=False)
    _seg(ctx, (p[0] + n[0] * 2.6, p[1] + n[1] * 2.6), (q[0] + n[0] * 2.6, q[1] + n[1] * 2.6),
         2.0, shade(dark, k), outline=False)


def _rung(ctx, a, b, u, wood, lit, dark):
    """Thanh ngang: mép trên đón sáng, mép dưới khuất bóng."""
    base = mix(wood, lit, 0.2)
    _seg(ctx, a, b, 3.5, base)
    _seg(ctx, (a[0] - u[0] * 1.3, a[1] - u[1] * 1.3), (b[0] - u[0] * 1.3, b[1] - u[1] * 1.3),
         1.0, mix(lit, (1, 1, 1), 0.3), outline=False)
    _seg(ctx, (a[0] + u[0] * 1.4, a[1] + u[1] * 1.4), (b[0] + u[0] * 1.4, b[1] + u[1] * 1.4),
         1.2, dark, outline=False)


def _frame(ctx, u, n, L, wood, lit, dark, rope):
    rungs = []
    for i in range(1, N_RUNG + 1):
        s = L * (0.08 + 0.84 * i / N_RUNG)
        rungs.append((s, _at(u, n, s, -GAP), _at(u, n, s, GAP)))
    # thứ tự chiều sâu: thành xa -> thanh ngang -> thành gần
    _rail(ctx, _at(u, n, 0, -GAP), _at(u, n, L, -GAP), n, wood, lit, dark, far=True)
    for _s, a, b in rungs:
        _rung(ctx, a, b, u, wood, lit, dark)
    _rail(ctx, _at(u, n, 0, GAP), _at(u, n, L, GAP), n, wood, lit, dark)
    # dây buộc tại các điểm giao ngoài cùng
    for _s, a, b in (rungs[0], rungs[-1]):
        _circle(ctx, a[0], a[1], 2.8, rope, outline=False)
        _circle(ctx, b[0], b[1], 2.8, rope, outline=False)
    return rungs


def _hook(ctx, T):
    """Móc sắt lớn ở đỉnh, ôm mép tường thành."""
    cx, cy = T[0] + 6, T[1] - 7
    ctx.save()
    ctx.set_line_cap(1)
    ctx.arc(cx, cy, 8, math.pi * 0.85, math.pi * 1.95)
    ctx.set_line_width(6.5); _c(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(3.8); _c(ctx, IRON); ctx.stroke()
    ctx.arc(cx - 0.8, cy - 0.8, 6.2, math.pi * 1.05, math.pi * 1.6)
    ctx.set_line_width(1.2); _c(ctx, IRON_LIT); ctx.stroke()
    ctx.restore()
    _seg(ctx, T, (T[0] + 2, T[1] - 5), 5, IRON)
    _seg(ctx, (T[0] - 1.5, T[1] - 4), (T[0] + 1.5, T[1] - 5), 1.2, IRON_LIT, outline=False)


def _pennant(ctx, T, flag_c, ph):
    px, py = T[0], T[1] - 4
    _seg(ctx, (px, py), (px + 2, py - 32), 2.8, WOOD)
    w = math.sin(TAU * ph) * 4
    ctx.move_to(px + 2, py - 32)
    ctx.curve_to(px + 14, py - 32 + w, px + 26, py - 32 - w, px + 38, py - 32 + w)
    ctx.line_to(px + 38, py - 16 + w)
    ctx.curve_to(px + 26, py - 16 - w, px + 14, py - 16 + w, px + 2, py - 16)
    ctx.close_path()
    _c(ctx, flag_c); ctx.fill_preserve()
    ctx.set_line_width(1.6); _c(ctx, OUTLINE); ctx.stroke()
    # mảng sáng đón nắng phía trên, mảng tối phía dưới
    ctx.move_to(px + 2, py - 32); ctx.line_to(px + 28, py - 31 + w * 0.5)
    ctx.line_to(px + 2, py - 25)
    ctx.close_path(); _c(ctx, (1, 0.9, 0.85), 0.18); ctx.fill()
    _fill(ctx, [(px + 2, py - 19), (px + 38, py - 19 + w), (px + 38, py - 16 + w), (px + 2, py - 16)],
          shade(flag_c, 0.7), 0.85)


def _flames(ctx, u, n, ph):
    for i, f in enumerate((0.25, 0.5, 0.75)):
        p = _at(u, n, L_FULL * f, 0)
        flick = math.sin(TAU * (ph * 3 + i * 0.37))
        r = 9 + 4 * flick
        _circle(ctx, p[0], p[1] - 8, r + 4, (1.0, 0.45, 0.08), outline=False)
        _circle(ctx, p[0] + 1, p[1] - 9, r, (1.0, 0.70, 0.18), outline=False)
        _circle(ctx, p[0] + 2, p[1] - 10, r * 0.45, (1.0, 0.95, 0.6), outline=False)
    for i in range(4):
        t = (ph + i * 0.25) % 1.0
        sx = L_FULL * 0.5 + 10 + i * 12
        sy = -90 - 80 * t
        _circle(ctx, sx + 6 * math.sin(TAU * t), sy, 7 + 10 * t, (0.30, 0.29, 0.28), outline=False)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    OUTLINE_C = OUTLINE  # noqa: F841 (giữ tham chiếu để rõ nguồn viền)
    wood = (0.22, 0.16, 0.12) if state == "burning" else WOOD
    lit = mix(wood, (1.0, 0.9, 0.7), 0.35)
    dark = shade(wood, 0.6)
    flag_c = hex2rgb(kit.get("mau_co", "#B71C1C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    rope = mix(trim, wood, 0.35)

    ang = ANG_END
    if anim == "deploy":
        t = min(1.0, ph / 0.9)
        ang = ANG_START + (ANG_END - ANG_START) * (0.5 - 0.5 * math.cos(math.pi * t))
    L = L_FULL * 0.6 if state == "broken" else L_FULL
    u, n = _axes(ang)
    tip = _at(u, n, L)

    ctx.save()
    # bóng đổ được tính từ khung thang (rungs tạm thời để chiếu bóng)
    rungs_pre = [(L * (0.08 + 0.84 * i / N_RUNG), _at(u, n, L * (0.08 + 0.84 * i / N_RUNG), -GAP),
                  _at(u, n, L * (0.08 + 0.84 * i / N_RUNG), GAP)) for i in range(1, N_RUNG + 1)]
    _shadow(ctx, u, n, L, rungs_pre)

    # bụi khi dựng sát đất
    if anim == "deploy" and ph < 0.6:
        t = ph / 0.6
        for i in range(3):
            _circle(ctx, 14 + i * 14, -3 - i * 2, 5 + 5 * t, (0.80, 0.74, 0.62), outline=False)

    # đoạn gãy nằm dưới đất (chỉ khi broken)
    if state == "broken":
        x0 = tip[0] + 14
        _seg(ctx, (x0, -8), (x0 + 125, -4), 6, wood)
        _seg(ctx, (x0, 0), (x0 + 125, 4), 6, dark)
        for j in range(4):
            xj = x0 + 20 + j * 26
            _seg(ctx, (xj, -10), (xj + 3, 3), 3, lit, outline=False)

    # tấm kê chân thang
    _seg(ctx, _at(u, n, -4, -GAP - 6), _at(u, n, -4, GAP + 6), 5, shade(wood, 0.8))

    _frame(ctx, u, n, L, wood, lit, dark, rope)

    if state != "broken":
        _hook(ctx, tip)
        _pennant(ctx, tip, flag_c, ph if anim != "idle" else 0.0)
    else:
        for k in (-GAP, GAP):
            _seg(ctx, tip, _at(u, n, L - 8, k * 0.8), 2.5, dark, outline=False)

    # người leo: đứng trước thang, chân đặt lên thanh ngang
    if anim == "climb" and state != "broken":
        for k in (0, 1):
            q = (ph + 0.5 * k) % 1.0
            s = 28 + (L_FULL - 60) * q
            p = _at(u, n, s, 6)
            ctx.save()
            ctx.translate(p[0], p[1])
            draw_human(ctx, kit, "spear", "walk", (ph * 2 + k * 0.5) % 1.0, 0.5)
            ctx.restore()

    if state == "burning":
        _flames(ctx, u, n, ph)
    ctx.restore()


__all__ = ["META", "draw"]
