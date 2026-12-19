# -*- coding: utf-8 -*-
"""V38 - Cờ lệnh (đạo cụ chỉ huy), vẽ bằng cairo theo phong cách cutout 'Sử Việt 2D'.

Gốc (0, 0) = điểm chạm đất ở chân cờ. Hướng nhìn sang phải, 100 đơn vị = 1,8 m.
Nguồn sáng CỐ ĐỊNH phía trên-trái: bóng đổ hắt sang phải và lùi lên phía sau trên mặt đất,
độ dài bóng tăng theo độ cao. Mặt cờ: nếp gấp được tô sáng/tối theo độ dốc thật của mép cờ
(nếp hướng về nguồn sáng thì sáng hơn), kèm dải sáng mép trên đón nguồn sáng.
Không dùng chữ viết trên cờ (tránh phụ thuộc font): thay bằng ấn triện vẽ nét."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix, OUTLINE

TAU = math.tau
META = {"id": "V38", "ten": "Cờ lệnh", "length_m": 2.4, "kind": "prop"}

_WOOD = (0.46, 0.31, 0.17)
_WOOD_LT = (0.66, 0.49, 0.30)
_WOOD_DK = (0.30, 0.20, 0.11)
_IRON = (0.74, 0.74, 0.77)
_IRON_DK = (0.48, 0.48, 0.52)
_SMOKE = (0.28, 0.27, 0.26)
_SHADOW = (0.06, 0.05, 0.04)

SHEAR = 0.32   # bóng lệch sang phải theo độ cao (nguồn sáng phía trái)
RECEDE = 0.14  # bóng lùi lên phía sau theo độ cao (nguồn sáng phía trước-trái)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _pl(ctx, pts, rgb, w):
    """Đường gấp có viền tối, nét tròn."""
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.set_line_join(1)
    ctx.set_line_cap(1)
    ctx.set_line_width(w + 1.5)
    _c(ctx, OUTLINE)
    ctx.stroke_preserve()
    ctx.set_line_width(w)
    _c(ctx, rgb)
    ctx.stroke()


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _project(x, y):
    """Chiếu một điểm ở độ cao h = -y xuống mặt đất theo nguồn sáng cố định."""
    h = max(0.0, -y)
    return (x + SHEAR * h, 2.0 - RECEDE * h)


def _ground_shadow(ctx, H, outer):
    """Bóng trên đất: cùng một phép chiếu cho cột, lá cờ và đế."""
    # bóng tiếp xúc dưới đế (mềm, nở đều)
    ctx.save()
    ctx.translate(1, 1.4)
    ctx.scale(17, 3.8)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, _SHADOW, 0.45)
    ctx.fill()

    # bóng cột: hình thang chiếu từ hai đầu cột
    pole = [(-2.3, 2.0), (2.3, 2.0), _project(2.3, -H), _project(-2.3, -H)]
    _path(ctx, pole)
    _c(ctx, _SHADOW, 0.30)
    ctx.fill()

    # bóng lá cờ: penumbra nở mép rồi lõi đậm, cùng phép chiếu
    proj = [_project(x, y) for (x, y) in outer]
    _path(ctx, proj)
    _c(ctx, _SHADOW, 0.13)
    ctx.set_line_width(5)
    ctx.stroke_preserve()
    _c(ctx, _SHADOW, 0.22)
    ctx.fill()
    # lõi bóng: thu nhỏ đều về phía tâm bóng để tránh méo hình
    cx = sum(p[0] for p in proj) / len(proj)
    cy = sum(p[1] for p in proj) / len(proj)
    core = [(px + 0.7 * (cx - px) * 0.25, py + 0.7 * (cy - py) * 0.25) for (px, py) in proj]
    _path(ctx, core)
    _c(ctx, _SHADOW, 0.20)
    ctx.fill()


def _pole(ctx, H, broken):
    """Thân cờ gỗ: khối sáng bên trái (phía nguồn sáng), tối bên phải, vân gỗ, đầu nhọn hoặc gãy."""
    _seg(ctx, (0, -8), (0, -H), 5.2, _WOOD)
    _seg(ctx, (-1.5, -8), (-1.5, -H + 2), 1.6, _WOOD_LT, outline=False)
    _seg(ctx, (1.9, -8), (1.9, -H + 2), 1.6, shade(_WOOD, 0.55), outline=False)
    # vân gỗ dọc
    for k in range(3):
        yy = -18 - k * 28
        if yy > -H + 12:
            _seg(ctx, (-0.6, yy), (-0.2, yy - 9), 0.7, _WOOD_DK, outline=False)
    if broken:
        _poly(ctx, [(-2.6, -H + 2), (-1.0, -H - 6), (0.6, -H + 1), (2.2, -H - 5), (2.8, -H + 2)], _WOOD, lw=1.5)
        _seg(ctx, (0.6, -H + 1), (1.4, -H + 6), 1.2, _WOOD_DK, outline=False)
    else:
        _circle(ctx, 0, -H + 4, 3.0, hex2rgb("#FFC107"), lw=1.2)
        _circle(ctx, -0.9, -H + 3.2, 0.9, (1.0, 0.95, 0.7), outline=False)
        # mũi giáo: khối sáng trái, tối phải
        _poly(ctx, [(-3.6, -H + 1), (3.6, -H + 1), (0, -H - 17)], _IRON, lw=1.6)
        _poly(ctx, [(0.4, -H + 1), (3.6, -H + 1), (0, -H - 17)], _IRON_DK, outline=False)
        _seg(ctx, (-0.8, -H - 2), (-1.6, -H - 10), 1.0, (0.97, 0.97, 1.0), outline=False)
        # đường gân giữa mũi và cổ mũi
        _seg(ctx, (0, -H + 0.5), (0, -H - 13), 0.8, (0.55, 0.55, 0.6), outline=False)


def _stand(ctx):
    """Đế gỗ hình thang, mặt trên sáng bên trái, tối bên phải."""
    _poly(ctx, [(-13, 0), (13, 0), (9, -7), (-9, -7)], _WOOD, lw=2)
    _poly(ctx, [(2, 0), (13, 0), (9, -7), (2, -7)], _WOOD_DK, outline=False)
    _seg(ctx, (-11, -3.5), (11, -3.5), 1.4, shade(_WOOD, 0.7), outline=False)
    _seg(ctx, (-8, -5.5), (2, -5.5), 1.4, _WOOD_LT, outline=False)


def _seal(ctx, x, y, cloth, gold):
    """Ấn triện tròn trên cờ: vành vàng, lòng tối, hình chữ thập gạch ngang rõ hơn."""
    _circle(ctx, x, y, 9.5, gold, lw=1.2)
    _circle(ctx, x, y, 7.6, shade(cloth, 0.7), outline=False)
    _circle(ctx, x, y, 7.6, shade(cloth, 0.55), outline=False)
    ink = mix(gold, (1, 1, 1), 0.2)
    # thân và các gạch ngang: nét rộng hơn, đọc được ở cỡ nhỏ
    _seg(ctx, (x, y - 6.0), (x, y + 6.0), 2.0, ink, outline=False)
    _seg(ctx, (x - 5.0, y - 2.8), (x + 5.0, y - 2.8), 1.8, ink, outline=False)
    _seg(ctx, (x - 4.2, y + 2.6), (x + 4.2, y + 2.6), 1.8, ink, outline=False)
    _seg(ctx, (x - 5.0, y + 5.4), (x + 5.0, y + 5.4), 1.5, ink, outline=False)


def _smoke(ctx, ph, y0):
    for k in range(4):
        u = (ph + k * 0.25) % 1.0
        sx = 44 + k * 5 + 4 * math.sin(TAU * (ph + k * 0.2))
        sy = y0 - 4 - u * 60
        ctx.arc(sx, sy, 5 + 9 * u, 0, TAU)
        _c(ctx, _SMOKE, 0.35 * (1 - u))
        ctx.fill()


def _flames(ctx, ph, pts_base):
    for k, (x, y) in enumerate(pts_base):
        h = 10 + 6 * math.sin(TAU * (ph * 2 + k * 0.37))
        _poly(ctx, [(x - 3.5, y), (x + 3.5, y), (x + 0.5, y - h)], (1.0, 0.52, 0.10), lw=1.0)
        _poly(ctx, [(x - 1.8, y), (x + 1.8, y), (x, y - h * 0.55)], (1.0, 0.90, 0.35), outline=False)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    cloth = hex2rgb(kit.get("mau_co", "#B71C1C"))
    gold = hex2rgb(kit.get("mau_vien", "#FFC107"))
    broken = state == "broken"
    burning = state == "burning"

    H = 128.0 * (0.76 if broken else 1.0)      # chiều cao tới mũi cờ
    W = 66.0                                   # rộng lá cờ
    Hf = 50.0 * (0.86 if broken else 1.0)      # cao lá cờ
    amp = (10.0 if anim == "wave" else 4.0) * (0.5 if broken else 1.0)
    y0 = -H + 10                               # mép trên lá cờ

    def yT(t):
        return y0 + amp * t * math.sin(TAU * (ph - 0.3 * t))

    def slope(t):
        """Độ dốc dy/dx của mép trên lá cờ tại t (dùng cho sáng tối nếp gấp)."""
        dy_dt = amp * math.sin(TAU * (ph - 0.3 * t)) \
            - amp * t * 0.3 * TAU * math.cos(TAU * (ph - 0.3 * t))
        return dy_dt / W

    def hb(t):
        if broken:
            return Hf * (1 - 0.35 * t) + (3.0 * math.sin(t * 40) if t > 0.6 else 0.0)
        return Hf * (1 - 0.08 * t)

    def P(t, v):
        return (2 + W * t, yT(t) + v * hb(t))

    outer = ([P(k / 12, 0) for k in range(13)] + [P(1, k / 8) for k in range(1, 9)] +
             [P(k / 12, 1) for k in range(11, -1, -1)])

    ctx.save()
    _ground_shadow(ctx, H, outer)
    _stand(ctx)
    _pole(ctx, H, broken)

    # ---- lá cờ: nếp gấp sáng/tối theo độ dốc thật, nguồn sáng cố định phía trên-trái
    N = 16
    for i in range(N):
        t0, t1 = i / N, (i + 1) / N
        tm = 0.5 * (t0 + t1)
        # mép dốc lên (sl<0) quay mặt về phía sáng trên-trái -> sáng hơn
        facing = max(-1.0, min(1.0, -slope(tm) * 6.0))
        f = 0.80 + 0.22 * facing + (0.06 if tm < 0.25 else 0.0)  # gần cột sáng hơn
        f -= 0.12 * max(0.0, tm - 0.8) / 0.2                     # mép tự do hơi tối
        col = shade(cloth, f)
        if burning and tm > 0.5:
            col = mix(col, (0.12, 0.06, 0.04), 0.55 * (tm - 0.5) * 2)
        ctx.move_to(*P(t0, 0)); ctx.line_to(*P(t1, 0))
        ctx.line_to(*P(t1, 1)); ctx.line_to(*P(t0, 1)); ctx.close_path()
        _c(ctx, col)
        ctx.fill_preserve()
        ctx.set_line_width(0.6)
        _c(ctx, OUTLINE, 0.6)
        ctx.stroke()

    # dải sáng: cố định, lan từ mép trên (đón nguồn sáng) xuống, mờ dần; góc dưới phải hơi tối
    _path(ctx, outer)
    x_a, y_a = P(0.0, 0.0)
    x_b, y_b = P(0.85, 0.9)
    pat = cairo.LinearGradient(x_a, y_a, x_b, y_b)
    pat.add_color_stop_rgba(0.0, 1.0, 0.95, 0.85, 0.34)
    pat.add_color_stop_rgba(0.40, 1.0, 0.95, 0.85, 0.0)
    pat.add_color_stop_rgba(1.0, 0.0, 0.0, 0.0, 0.25)
    ctx.set_source(pat)
    ctx.fill_preserve()
    ctx.new_path()

    # viền ngoài lá cờ
    _path(ctx, outer)
    ctx.set_line_width(2)
    _c(ctx, OUTLINE)
    ctx.stroke()

    # khung vàng và khung trong
    _pl(ctx, [P(k / 12, 0.06) for k in range(13)], gold, 1.6)
    _pl(ctx, [P(0.06, v / 10) for v in range(11)] + [P(0.94, v / 10) for v in range(10, -1, -1)] +
        [P(0.06, 0.06)], gold, 1.2)
    _pl(ctx, [P(k / 12, 0.94) for k in range(13)], gold, 1.2)

    # tua rua gấu cờ
    for k in range(1, 9):
        x, y = P(k / 9, 1)
        ln = 4.5 + 1.5 * math.sin(TAU * (ph * 2 + k * 0.5))
        _seg(ctx, (x, y), (x + 0.6, y + ln), 1.3, gold, outline=False)

    # ấn triện giữa cờ
    cx, cy = P(0.5, 0.5)
    _seal(ctx, cx, cy, cloth, gold)

    # hiệu ứng trạng thái
    if burning:
        _flames(ctx, ph, [P(0.55 + 0.06 * k, 1) for k in range(7)])
        _smoke(ctx, ph, y0)
    if broken:
        _poly(ctx, [P(0.82, 0.25), P(1.0, 0.18), P(0.96, 0.45), P(0.80, 0.42)],
              (0.10, 0.05, 0.04), outline=False)
    ctx.restore()
