# -*- coding: utf-8 -*-
"""V26 - Chông tre (công sự, engine_type=spike), vẽ bằng cairo theo phong cách cắt giấy.

Gốc (0,0) = mặt đất giữa bãi chông. Hướng sang phải = phía quân địch.
Nguồn sáng: mặt trời buổi chiều phía trên-trái, bóng đổ kéo về bên phải.
Không đọc file, không mạng. Ngẫu nhiên chỉ qua random.Random(26) cố định."""
import math
import random

from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "V26", "ten": "Chông tre", "length_m": 2.5, "kind": "prop"}

TAU = math.tau
BAMBOO = (0.46, 0.58, 0.24)
BAMBOO_LIT = (0.84, 0.91, 0.56)
BAMBOO_PALE = (0.94, 0.89, 0.64)
BAMBOO_DARK = (0.20, 0.26, 0.08)
NODE = (0.14, 0.20, 0.06)
EARTH = (0.38, 0.27, 0.16)
EARTH_DARK = (0.20, 0.14, 0.08)
EARTH_LIT = (0.58, 0.45, 0.28)
ROPE = (0.58, 0.42, 0.22)
ROPE_DARK = (0.28, 0.18, 0.08)
ROPE_LIT = (0.82, 0.68, 0.44)
CHAR = (0.12, 0.08, 0.06)
GOLD = (0.95, 0.76, 0.28)
RAIL_Y = -20.0
FLAME_IDX = (0, 3, 5, 7)
SHADOW = (0.07, 0.04, 0.02)
FLAG_X = 6.0          # vị trí cột cờ đứng trước bãi (trên đất, lệch phải tâm)


def _build_specs():
    """Thông số cố định cho từng cọc (seed cố định => kết quả luôn giống nhau)."""
    rng = random.Random(26)
    front, back = [], []
    for i in range(9):
        front.append({
            "x": -66 + i * 16.5 + rng.uniform(-3, 3),
            "th": math.radians(rng.uniform(42, 58)),
            "L": rng.uniform(78, 94),
            "w": rng.uniform(9, 11),
            "broken": i in (2, 6),
        })
    for i in range(8):
        back.append({
            "x": -58 + i * 16.5 + rng.uniform(-3, 3),
            "th": math.radians(rng.uniform(46, 62)),
            "L": rng.uniform(70, 86),
            "w": rng.uniform(8, 9.5),
            "broken": False,
        })
    return front, back


FRONT, BACK = _build_specs()


def _fog(c, back):
    """Hàng sau: tối hơn và ngả về màu đất để lùi xa (không khí)."""
    if not back:
        return c
    return mix(shade(c, 0.72), EARTH, 0.32)


def _line(ctx, p, q, w, rgba):
    ctx.set_line_cap(1)
    ctx.set_line_width(w)
    ctx.set_source_rgba(*rgba)
    ctx.move_to(*p)
    ctx.line_to(*q)
    ctx.stroke()


def _geom(s, grow, back_row, state):
    """Trả về (P, edge, L, broken, d, n). edge(t, k): k=-1 mép sáng (trên), k=+1 mép tối (dưới)."""
    x0 = s["x"]
    y0 = -6.0 if back_row else 0.0
    th = s["th"]
    d = (math.cos(th), -math.sin(th))
    n = (math.sin(th), math.cos(th))
    L = s["L"] * grow
    broken = state == "broken" and s["broken"]
    if broken:
        L *= 0.42

    def P(t):
        return (x0 + d[0] * L * t, y0 + d[1] * L * t)

    def hw(t):
        return s["w"] * 0.5 * (1.0 - t) ** 0.7

    def edge(t, k):
        p = P(t)
        h = hw(t) * k
        return (p[0] + n[0] * h, p[1] + n[1] * h)

    return P, edge, L, broken, d, n


def _cast(ctx, s, back_row, grow, state):
    """Bóng cọc đổ xuống đất, ngả về bên phải (nguồn sáng trên-trái)."""
    if grow < 0.02:
        return
    P, edge, L, broken, d, n = _geom(s, grow, back_row, state)
    base = P(0.0)
    gy = base[1] + 1.5
    hb = s["w"] * 0.4
    tip = (base[0] + L * 0.66, base[1] + 4.5)
    a = 0.26 if back_row else 0.42
    ctx.set_source_rgba(SHADOW[0], SHADOW[1], SHADOW[2], a)
    ctx.move_to(base[0] - hb, gy)
    ctx.line_to(base[0] + hb, gy)
    ctx.line_to(*tip)
    ctx.close_path()
    ctx.fill()
    # bóng tiếp xúc tại gốc: vệt tối sát đất
    ctx.save()
    ctx.translate(base[0] + 1.5, gy + 0.5)
    ctx.scale(1.0, 0.35)
    ctx.arc(0, 0, s["w"] * 0.85, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(SHADOW[0], SHADOW[1], SHADOW[2], a + 0.18)
    ctx.fill()


def _stake(ctx, s, back_row, grow, state):
    if grow < 0.02:
        return
    P, edge, L, broken, d, n = _geom(s, grow, back_row, state)
    tip = P(1.0)
    ts = (0.0, 0.18, 0.4, 0.62, 0.84)
    base_c = _fog(BAMBOO, back_row)
    lit_c = _fog(BAMBOO_LIT, back_row)
    dark_c = _fog(BAMBOO_DARK, back_row)
    node_c = _fog(NODE, back_row)

    if broken:
        tp = [(tip[0] - n[0] * 3, tip[1] - n[1] * 3),
              (tip[0] + d[0] * 4, tip[1] + d[1] * 4),
              (tip[0] + n[0] * 3, tip[1] + n[1] * 3)]
    else:
        tp = [tip]

    up = [edge(t, -1.0) for t in ts]
    low = [edge(t, 1.0) for t in ts]
    # 1) khối thân đầy đủ với viền
    _poly(ctx, up + tp + list(reversed(low)), base_c, lw=1.6)
    # 2) mặt tối (khuất nắng), tương phản mạnh hơn
    dark_pts = [edge(t, 0.2) for t in ts] + tp + [edge(t, 1.0) for t in reversed(ts)]
    _poly(ctx, dark_pts, dark_c, outline=False)
    # 3) mặt sáng (đón nắng trên-trái)
    lit_pts = up + tp + [edge(t, -0.3) for t in reversed(ts)]
    _poly(ctx, lit_pts, lit_c, outline=False)
    # 4) vệt phản xạ dọc mép trên
    _seg(ctx, edge(0.04, -0.7), edge(0.78, -0.7), 1.2, _fog(BAMBOO_PALE, back_row), outline=False)

    # 5) mấu tre: vạch tối và điểm sáng ngay phía sau
    for t in (0.2, 0.44, 0.66):
        if broken and t > 0.6:
            continue
        _seg(ctx, edge(t, -1.02), edge(t, 1.02), 2.2, node_c, outline=False)
        _seg(ctx, edge(t + 0.025, -0.55), edge(t + 0.025, 0.1), 0.9, lit_c, outline=False)

    # 6) đầu: vót thớ nhạt hoặc vết gãy
    if not broken:
        _poly(ctx, [edge(0.86, -1.0), tip, edge(0.86, 1.0)], _fog(BAMBOO_PALE, back_row), lw=1.0)
        _seg(ctx, edge(0.86, -0.2), tip, 0.8, _fog(EARTH, back_row), outline=False)
    else:
        _seg(ctx, edge(0.9, -1.0), edge(0.9, 1.0), 2.6, _fog(BAMBOO_PALE, back_row), outline=False)


def _charred(ctx, s, back_row, grow, state):
    """Phủ đầu cọc bằng màu than khi đang cháy."""
    if grow < 0.5:
        return
    P, edge, L, broken, d, n = _geom(s, grow, back_row, state)
    tip = P(1.0)
    _poly(ctx, [edge(0.55, -1.0), edge(0.92, -1.0), tip, edge(0.92, 1.0), edge(0.55, 1.0)],
          CHAR, outline=False)


def _grow_for(anim, ph, i, back_row):
    if anim != "plant":
        return 1.0
    off = 0.05 if back_row else 0.0
    return min(1.0, max(0.0, ph * 1.5 - i * 0.1 - off))


def _ground(ctx):
    """Bóng tổng thể + gò đất: gradient sáng trái-trên, mép tối phía trước."""
    ctx.save()
    ctx.translate(12, 5)
    ctx.scale(1.0, 0.12)
    ctx.arc(0, 0, 98, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.08, 0.05, 0.03, 0.36)
    ctx.fill()

    outline = [(-84, 2), (-72, -4), (-40, -7), (40, -7), (72, -4), (86, 2), (62, 9), (-62, 9)]
    _poly(ctx, outline, EARTH, lw=1.6)
    # gradient sáng: sáng ở trái-trên, tối dần về phải-dưới
    g = _lin(ctx, -70, -7, 70, 9, [(0.0, EARTH_LIT), (0.55, EARTH), (1.0, EARTH_DARK)])
    _poly(ctx, [(-70, -3), (-40, -6), (40, -6), (70, -3), (60, -1), (-60, -1)], EARTH_LIT, outline=False)
    ctx.set_source(g)
    _poly_fill_only(ctx, [(-72, -4), (-40, -7), (40, -7), (72, -4), (86, 2), (62, 9), (-62, 9), (-84, 2)])
    # mặt tối phía trước (khuất nắng)
    _poly(ctx, [(-62, 5), (62, 5), (62, 9), (-62, 9)], EARTH_DARK, outline=False)
    for x, y in ((-50, 3), (-18, 5), (22, 2), (48, 4), (-34, 6), (10, 6)):
        _circle(ctx, x, y, 1.3, shade(EARTH_DARK, 1.05), outline=False)


def _lin(ctx, x0, y0, x1, y1, stops):
    import cairo  # chỉ dùng pycairo đã có sẵn trong môi trường vẽ
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for off, c in stops:
        g.add_color_stop_rgba(off, c[0], c[1], c[2], 1.0)
    return g


def _poly_fill_only(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.fill()


def _rail(ctx, state):
    # bóng thanh ngang đổ xuống đất (lệch phải)
    _line(ctx, (-80, RAIL_Y + 14), (88, RAIL_Y + 14), 4.5, (0.07, 0.04, 0.02, 0.26))
    _seg(ctx, (-84, RAIL_Y), (84, RAIL_Y), 5.6, shade(BAMBOO, 0.85))
    _seg(ctx, (-84, RAIL_Y - 1.6), (84, RAIL_Y - 1.6), 1.5, BAMBOO_LIT, outline=False)
    _seg(ctx, (-84, RAIL_Y + 2.0), (84, RAIL_Y + 2.0), 1.2, BAMBOO_DARK, outline=False)
    for x in (-62, -20, 26, 66):
        _seg(ctx, (x, RAIL_Y - 2.8), (x, RAIL_Y + 2.8), 1.1, NODE, outline=False)


def _ropes(ctx, state):
    for s in FRONT:
        P, edge, L, broken, d, n = _geom(s, 1.0, False, state)
        sn = math.sin(s["th"]) * L
        if sn < 22:
            continue
        t = -RAIL_Y / sn
        a = edge(t, -1.25)
        b = edge(t, 1.25)
        _seg(ctx, (a[0] + 1.6, a[1] + 2.2), (b[0] + 1.6, b[1] + 2.2), 3.4, SHADOW, outline=False)
        _seg(ctx, a, b, 3.2, ROPE, outline=False)
        _seg(ctx, (a[0], a[1] - 0.8), (b[0], b[1] - 0.8), 1.0, ROPE_LIT, outline=False)
        _seg(ctx, edge(t + 0.03, -1.25), edge(t + 0.03, 1.25), 1.2, ROPE_DARK, outline=False)
        _circle(ctx, *edge(t, -0.4), 1.7, ROPE_DARK, outline=False)


def _pennant(ctx, ph, anim, state, red, trim):
    """Cột tre riêng đứng trước bãi, cờ đỏ phấp phới có viền vàng, bóng đổ về bên phải."""
    px = FLAG_X
    top_y = -78.0
    amp = 3.8 if anim != "idle" else 1.9

    def wv(k):  # độ gợn tăng dần về đuôi cờ
        return (k / 6.0) * amp * math.sin(TAU * ph - k * 0.9)

    top = [(px - 5.5 * k, top_y + 0.35 * k + wv(k)) for k in range(7)]
    bot = [(px - 5.5 * k, top_y + 26 + 0.25 * k + wv(k) * 0.8) for k in range(6, -1, -1)]
    # đuôi rẽ nhánh (swallowtail)
    cloth = top + [(px - 33, top_y + 22 + wv(6)), (px - 40, top_y + 27 + wv(6))] + bot
    # bóng cờ + bóng cột đổ xuống-phải
    _seg(ctx, (px + 2.5, -1.5), (px + 2.5 + 3, top_y + 4), 3.6, SHADOW, outline=False)
    shadow = [(p[0] + 3.0, p[1] + 3.0) for p in cloth]
    _poly(ctx, shadow, SHADOW, outline=False)
    # cột tre riêng (đứng trên mặt đất)
    _seg(ctx, (px, -2), (px, top_y - 2), 3.4, BAMBOO)
    _seg(ctx, (px - 0.8, -2), (px - 0.8, top_y - 2), 1.0, BAMBOO_LIT, outline=False)
    _seg(ctx, (px, -12), (px, -12.5), 2.5, NODE, outline=False)
    _seg(ctx, (px, -40), (px, -40.5), 2.5, NODE, outline=False)
    # thân cờ đỏ
    _poly(ctx, cloth, red, lw=1.3)
    # nửa tối (phía xa nắng) và dải sáng
    _poly(ctx, [(px - 14, top_y + 10 + wv(2)), (px - 40, top_y + 27 + wv(6)),
                (px - 22, top_y + 22 + wv(4)), (px - 6, top_y + 13)], shade(red, 0.7), outline=False)
    _seg(ctx, top[0], top[3], 2.2, trim)
    # viền vàng mép dưới
    _seg(ctx, bot[-1], bot[0], 1.2, GOLD, outline=False)
    # nếp gấp
    _seg(ctx, (px - 3, top_y + 6), (px - 18 + wv(3), top_y + 20), 1.0, shade(red, 0.55), outline=False)
    # đinh cờ buộc trên cột
    _circle(ctx, px, top_y + 1, 1.6, GOLD, outline=False)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ bãi chông. Gốc = mặt đất giữa bãi. 100 đơn vị = 1,8 m."""
    red = hex2rgb(kit.get("mau_co", "#B71C1C"))
    trim = hex2rgb(kit.get("mau_vien", "#E0B040"))
    ctx.save()
    _ground(ctx)

    back_g = [_grow_for(anim, ph, i, True) for i in range(len(BACK))]
    for s, g in zip(BACK, back_g):
        _cast(ctx, s, True, g, state)
    for s, g in zip(BACK, back_g):
        _stake(ctx, s, True, g, state)
        if state == "burning" and g > 0.5:
            _charred(ctx, s, True, g, state)

    front_g = [_grow_for(anim, ph, i, False) for i in range(len(FRONT))]
    for s, g in zip(FRONT, front_g):
        if s["broken"] and state == "broken":
            continue
        _cast(ctx, s, False, g, state)
    for i, (s, g) in enumerate(zip(FRONT, front_g)):
        if s["broken"] and state == "broken":
            continue
        _stake(ctx, s, False, g, state)
        if state == "burning" and g > 0.5 and i % 2 == 0:
            _charred(ctx, s, False, g, state)

    if anim != "plant" or ph > 0.85:
        _rail(ctx, state)
        _ropes(ctx, state)
        if state != "broken":
            _pennant(ctx, ph, anim, state, red, trim)

    if state == "broken":
        _line(ctx, (32, -1), (64, -6), 7.4, (0.07, 0.04, 0.02, 0.26))
        _seg(ctx, (30, -3), (62, -8), 7.2, shade(BAMBOO, 0.95))
        _seg(ctx, (30, -5.6), (60, -10), 1.8, BAMBOO_LIT, outline=False)
        _seg(ctx, (30, -1.2), (62, -6.0), 1.6, BAMBOO_DARK, outline=False)
        _seg(ctx, (-52, -2), (-28, -6), 5.2, shade(BAMBOO, 0.85))
        _seg(ctx, (-51, -4), (-30, -8), 1.4, BAMBOO_LIT, outline=False)
        _seg(ctx, (-51, -0.5), (-29, -4.5), 1.4, BAMBOO_DARK, outline=False)

    if state == "burning":
        ctx.set_source_rgba(1.0, 0.55, 0.15, 0.16)
        ctx.arc(0, -30, 110, 0, TAU)
        ctx.fill()
        for k, i in enumerate(FLAME_IDX):
            s = FRONT[i]
            if s["broken"]:
                continue
            P, edge, L, broken, d, n = _geom(s, 1.0, False, state)
            px, py = P(0.36)
            f = math.sin(TAU * (ph * 2.0) + i * 1.7)
            _circle(ctx, px, py - 4 - 4 * f, 7 + 3 * f, (1.0, 0.50, 0.12), outline=False)
            _circle(ctx, px, py - 6 - 4 * f, 4 + 2 * f, (1.0, 0.85, 0.35), outline=False)
            ey = py - 22 - ((ph * 60 + k * 17) % 26)
            _circle(ctx, px + 4 * f, ey, 1.8, (1.0, 0.8, 0.3), outline=False)

    ctx.restore()
