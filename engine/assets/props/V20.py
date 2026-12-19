# -*- coding: utf-8 -*-
"""V20 - Câu liêm (bản 3): cán gỗ dài, lưỡi liềm thép cong ở đầu.
Vẽ bằng cairo theo kiểu cắt giấy. Gốc (0,0) = điểm chạm đất ở đầu cán.
Hướng sang phải, 100 đơn vị = 1,8 m.
anim: idle | hook (móc chân ngựa) | pull (kéo thuyền).
state: normal | burning | broken."""
import math
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix, OUTLINE

TAU = math.tau

META = {"id": "V20", "ten": "Câu liêm", "length_m": 2.4, "kind": "prop"}

POLE_LEN = 133.0                 # 2,4 m (100 đơn vị = 1,8 m)
WOOD = (0.52, 0.36, 0.20)
WOOD_DARK = (0.28, 0.17, 0.09)
STEEL = (0.80, 0.82, 0.85)
STEEL_DARK = (0.36, 0.39, 0.45)
ROPE = (0.80, 0.72, 0.52)
LIGHT_TINT = (1.0, 0.93, 0.74)   # mặt trời buổi sáng, phía trên-trái
SHADOW_INK = (0.05, 0.03, 0.02)
BLADE_K = 1.25                   # phóng to lưỡi để đọc được ở cỡ nhỏ


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _angles(anim, ph):
    """Góc nâng cán (độ, đo từ mặt đất lên) và độ chùng dây (0..1)."""
    s = math.sin(TAU * ph)
    if anim == "hook":
        k = 0.5 - 0.5 * math.cos(TAU * ph)     # 0 -> 1 -> 0, mượt
        return 70.0 - 62.0 * k, 0.0
    if anim == "pull":
        return 38.0 + 5.0 * s, 1.0
    return 72.0 + 2.5 * s, 0.0                  # idle


def _ellipse(ctx, x, y, r, sy, rgb, a):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(1.0, sy)
    ctx.arc(0, 0, r, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    ctx.fill()


def _ground_shadow(ctx, T, broken=False):
    """Bóng đổ trên đất, nguồn sáng phía trên-trái:
    bóng cán mềm nhiều lớp hướng sang phải, bóng lưỡi tách riêng,
    bóng tiếp xúc dẹt và đậm dưới chân cán."""
    H = max(0.0, -T[1])
    sx = max(10.0, T[0] * 0.25 + H * 0.45)
    if broken:
        sx = max(8.0, sx * 0.6)
    ctx.save()
    ctx.set_line_cap(1)
    # bóng cán: 4 lớp, lớp ngoài rộng và rất nhạt để mép mềm
    for w, a in ((11.0, 0.04), (7.5, 0.07), (4.5, 0.12), (2.2, 0.18)):
        ctx.set_line_width(w)
        _c(ctx, SHADOW_INK, a)
        ctx.move_to(2.0, 0.8)
        ctx.line_to(sx, 1.6)
        ctx.stroke()
    if not broken:
        _ellipse(ctx, sx + 13.0, 2.0, 13.0, 0.16, SHADOW_INK, 0.16)
    # bóng tiếp xúc: đậm nhất, dẹt theo phối cảnh
    _ellipse(ctx, 2.0, 0.8, 11.0, 0.2, SHADOW_INK, 0.18)
    _ellipse(ctx, 2.0, 0.8, 7.0, 0.22, SHADOW_INK, 0.34)
    _ellipse(ctx, 2.0, 0.8, 3.5, 0.24, SHADOW_INK, 0.45)
    ctx.restore()


def _blade(ctx, T, u, f, k=BLADE_K, steel=STEEL):
    """Lưỡi liềm phóng to: sống cong ra trước (dọc f), mũi quặp về cán (ngược u).
    Mặt sáng quay về nguồn sáng (-f,-u); mép trong và lưng tối hơn."""
    def P(a, b):
        return (T[0] + (f[0] * a + u[0] * b) * k, T[1] + (f[1] * a + u[1] * b) * k)

    ctx.move_to(*P(0, -3))
    ctx.curve_to(*P(18, 5), *P(38, -1), *P(33, -31))     # sống ngoài (cạnh sắc)
    ctx.curve_to(*P(29, -22), *P(20, -15), *P(5, -7))    # mép trong quay về gốc
    ctx.close_path()
    _c(ctx, steel)
    ctx.fill_preserve()
    ctx.set_line_width(2.2)
    _c(ctx, OUTLINE)
    ctx.stroke()
    # lưng tối: dải dày dọc mép trong
    ctx.move_to(*P(33, -31))
    ctx.curve_to(*P(29, -22), *P(20, -15), *P(5, -7))
    ctx.set_line_width(3.6)
    _c(ctx, shade(steel, 0.5), 0.95)
    ctx.stroke()
    # cạnh sắc sáng phía nguồn sáng
    ctx.move_to(*P(3, -4))
    ctx.curve_to(*P(16, 2), *P(33, -6), *P(29, -26))
    ctx.set_line_width(1.6)
    _c(ctx, mix(steel, (1, 1, 1), 0.75))
    ctx.stroke()
    # đốt sắt nối lưỡi (gắn vào cán)
    _circle(ctx, *P(2, -4), 2.6, STEEL_DARK, lw=1.0)


def _pole(ctx, O, u, f, L, base):
    w0, w1 = 4.6, 3.2
    T = (O[0] + u[0] * L, O[1] + u[1] * L)
    pts = [(O[0] + f[0] * w0, O[1] + f[1] * w0), (T[0] + f[0] * w1, T[1] + f[1] * w1),
           (T[0] - f[0] * w1, T[1] - f[1] * w1), (O[0] - f[0] * w0, O[1] - f[1] * w0)]
    _poly(ctx, pts, base, lw=2.0)
    # khối trụ: dải sáng phía -f (nguồn sáng), dải tối phía +f
    _seg(ctx, (O[0] - f[0] * 2.6, O[1] - f[1] * 2.6), (T[0] - f[0] * 1.9, T[1] - f[1] * 1.9),
         1.8, mix(base, LIGHT_TINT, 0.5), outline=False)
    _seg(ctx, (O[0] + f[0] * 2.8, O[1] + f[1] * 2.8), (T[0] + f[0] * 2.0, T[1] + f[1] * 2.0),
         2.4, shade(base, 0.5), outline=False)
    # vân gỗ
    for t in (0.18, 0.41, 0.73):
        a = (O[0] + u[0] * L * t, O[1] + u[1] * L * t)
        b = (O[0] + u[0] * L * (t + 0.08), O[1] + u[1] * L * (t + 0.08))
        _seg(ctx, a, b, 0.8, WOOD_DARK, outline=False)
    return T


def _flame(ctx, P, flick, k):
    r = 6.0 + 2.0 * flick
    x = P[0] + math.sin(k * 2.3) * 2.0
    y = P[1] - 4.0 - 2.5 * flick
    _circle(ctx, x, y, r, (1.0, 0.42, 0.08), outline=False)
    _circle(ctx, x, y + 2.0, r * 0.55, (1.0, 0.88, 0.35), outline=False)


def _smoke_puffs(ctx, P, ph, k):
    for j in range(2):
        t = (ph + j * 0.5 + k * 0.2) % 1.0
        x = P[0] + 6 * t + 3 * math.sin(TAU * t + k)
        y = P[1] - 20 - 30 * t
        ctx.save()
        _c(ctx, (0.25, 0.23, 0.22), 0.35 * (1 - t))
        ctx.arc(x, y, 3 + 4 * t, 0, TAU)
        ctx.fill()
        ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ câu liêm. Gốc = đầu cán chạm đất.
    kit: mau_co (dải vải), mau_giap (vòng buộc)."""
    kit = kit or {}
    cloth = hex2rgb(kit.get("mau_co", "#B71C1C"))
    bind = hex2rgb(kit.get("mau_giap", "#5D4037"))
    ph = ph % 1.0
    theta, slack = _angles(anim, ph)
    burnt = state == "burning"
    broken = state == "broken"
    L = POLE_LEN * (0.62 if broken else 1.0)

    th = math.radians(theta)
    u = (math.cos(th), -math.sin(th))      # hướng cán: lên và sang phải
    f = (math.sin(th), math.cos(th))       # hướng "trước" vuông góc cán
    O = (0.0, 0.0)
    T = (u[0] * L, u[1] * L)

    ctx.save()
    ctx.set_line_cap(1)
    _ground_shadow(ctx, T, broken)

    # dây kéo (vẽ trước cán)
    if anim == "pull" and not broken:
        A = (200.0 + 4 * math.sin(TAU * ph), -26.0 + 2.0 * slack * math.sin(TAU * ph))
        p0 = (T[0] + 2, T[1] + 2)
        c1 = (T[0] + 30, T[1] + 30 + 6 * math.sin(TAU * ph))
        c2 = (A[0] - 40, A[1] + 22)
        ctx.move_to(*p0)
        ctx.curve_to(c1[0], c1[1], c2[0], c2[1], A[0], A[1])
        ctx.set_line_width(4.5); _c(ctx, OUTLINE); ctx.stroke_preserve()
        ctx.set_line_width(2.5); _c(ctx, ROPE); ctx.stroke()
        _circle(ctx, A[0], A[1], 4.0, WOOD)                 # khoen neo trên mạn thuyền

    # cán gỗ
    base = shade(WOOD, 0.45) if burnt else WOOD
    _pole(ctx, O, u, f, L, base)

    # vòng buộc: tối hơn cán, có viền và vệt sáng để nổi lên
    for d in (L * 0.14, L * 0.52):
        c = (O[0] + u[0] * d, O[1] + u[1] * d)
        hw = 5.4
        _seg(ctx, (c[0] - f[0] * hw, c[1] - f[1] * hw),
             (c[0] + f[0] * hw, c[1] + f[1] * hw), 3.8, bind, outline=True)
        _seg(ctx, (c[0] - f[0] * (hw - 1.2) - u[0] * 1.0, c[1] - f[1] * (hw - 1.2) - u[1] * 1.0),
             (c[0] - f[0] * 0.5 - u[0] * 1.0, c[1] - f[1] * 0.5 - u[1] * 1.0),
             1.0, mix(bind, LIGHT_TINT, 0.5), outline=False)

    # dải vải đỏ rủ xuống: lớn hơn, có mặt sáng và mặt tối để đọc nếp gấp
    if not broken:
        B = (O[0] + u[0] * L * 0.2, O[1] + u[1] * L * 0.2)
        sway = 2.2 * math.sin(TAU * ph) if anim != "idle" else 0.9 * math.sin(TAU * ph)
        _poly(ctx, [(B[0] - 4.2, B[1] + 2.0), (B[0] + 4.2, B[1] + 2.0),
                    (B[0] + 7.0 + sway, B[1] + 32.0), (B[0] - 7.0 + sway, B[1] + 32.0)], cloth, lw=1.5)
        _seg(ctx, (B[0] - 2.6, B[1] + 4.0), (B[0] - 4.4 + sway, B[1] + 27.0),
             1.8, mix(cloth, LIGHT_TINT, 0.45), outline=False)
        _seg(ctx, (B[0] + 2.2, B[1] + 5.0), (B[0] + 3.6 + sway, B[1] + 28.0),
             1.4, shade(cloth, 0.55), outline=False)

    if not broken:
        # bịt sắt đầu cán và đốt sắt nối lưỡi
        ferr_a = (T[0] - u[0] * 11, T[1] - u[1] * 11)
        ferr_b = (T[0] - u[0] * 3, T[1] - u[1] * 3)
        _seg(ctx, ferr_a, ferr_b, 7.5, shade(STEEL, 0.75))
        _seg(ctx, (ferr_a[0] - f[0] * 2.2, ferr_a[1] - f[1] * 2.2),
             (ferr_b[0] - f[0] * 2.2, ferr_b[1] - f[1] * 2.2),
             1.5, mix(STEEL, (1, 1, 1), 0.7), outline=False)
        _circle(ctx, T[0] - u[0] * 3, T[1] - u[1] * 3, 4.0, STEEL_DARK, lw=1.2)
        # lưỡi liềm ở đầu cán
        _blade(ctx, T, u, f)
    else:
        # đầu cán gãy: mảnh vỡ nhọn
        pts = [(T[0] + f[0] * 3.2, T[1] + f[1] * 3.2),
               (T[0] + u[0] * 8 + f[0] * 0.5, T[1] + u[1] * 8 + f[1] * 0.5),
               (T[0] + u[0] * 2 - f[0] * 3.2, T[1] + u[1] * 2 - f[1] * 3.2),
               (T[0] - f[0] * 3.2, T[1] - f[1] * 3.2)]
        _poly(ctx, pts, shade(WOOD, 0.8), lw=1.5)
        # lưỡi rơi nằm trên đất: bóng dẹt riêng rồi vẽ lưỡi nằm ngang
        _ellipse(ctx, 126.0, 2.0, 22.0, 0.18, SHADOW_INK, 0.2)
        _blade(ctx, (122.0, -1.0), (1.0, 0.0), (0.0, -1.0))
        _circle(ctx, 88, -2, 4.5, bind, lw=1.2)

    # lửa (trạng thái burning)
    if burnt:
        for k in range(3):
            d = L * (0.25 + 0.28 * k)
            P = (O[0] + u[0] * d, O[1] + u[1] * d)
            flick = 0.5 + 0.5 * math.sin(TAU * ph * 2 + k * 1.7)
            _flame(ctx, P, flick, k)
            _smoke_puffs(ctx, P, ph, k)

    ctx.restore()


if __name__ == "__main__":
    pass
