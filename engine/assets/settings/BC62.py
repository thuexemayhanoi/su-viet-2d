# -*- coding: utf-8 -*-
"""BC62 – Thành Xương Giang: bối cảnh cắt giấy 2D bằng cairo (chỉ cairo + math + random.Random cố định)."""
import math
import random

import cairo

META = {"id": "BC62", "ten": "Thành Xương Giang", "layers": ["sky", "far", "mid", "near"]}

OUTLINE = (0.10, 0.07, 0.05)
PX_PER_M = 8.0
PAR = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}
P_FAR, P_MID, P_NEAR = 1.6, 2.4, 2.0


def _hex(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


KIT = {"mu": "conical_bronze", "mau_ao": "#B71C1C", "mau_giap": "#5D4037",
       "mau_vien": "#FFC107", "mau_co": "#B71C1C"}
RED = _hex(KIT["mau_co"])
YEL = _hex(KIT["mau_vien"])
BROWN = _hex(KIT["mau_giap"])

TOD = {
    "dawn":    dict(top=(0.52, 0.60, 0.78), bot=(0.98, 0.72, 0.55), sun=(1.0, 0.78, 0.50),
                    sx=0.18, sy=0.42, sh=1.5, amb=(0.92, 0.82, 0.86), night=False),
    "morning": dict(top=(0.42, 0.68, 0.93), bot=(0.86, 0.94, 1.00), sun=(1.0, 0.96, 0.82),
                    sx=0.28, sy=0.16, sh=1.0, amb=(1.0, 1.0, 1.0), night=False),
    "noon":    dict(top=(0.33, 0.60, 0.95), bot=(0.80, 0.91, 1.00), sun=(1.0, 1.0, 0.94),
                    sx=0.50, sy=0.04, sh=0.35, amb=(1.04, 1.04, 1.0), night=False),
    "dusk":    dict(top=(0.30, 0.22, 0.42), bot=(0.96, 0.52, 0.30), sun=(1.0, 0.55, 0.25),
                    sx=0.86, sy=0.40, sh=1.9, amb=(1.0, 0.78, 0.70), night=False),
    "night":   dict(top=(0.03, 0.05, 0.14), bot=(0.10, 0.14, 0.27), sun=(0.88, 0.90, 0.95),
                    sx=0.72, sy=0.14, sh=0.8, amb=(0.38, 0.43, 0.62), night=True),
}


def _layout(seed):
    r = random.Random(seed)
    return {
        "clouds": [(r.random(), r.uniform(0.07, 0.26), r.uniform(0.8, 1.5)) for _ in range(4)],
        "stars": [(r.random(), r.random(), r.uniform(0.5, 1.4)) for _ in range(40)],
        "trees_back": [r.uniform(0.0, 1.0) for _ in range(7)],
        "trees_front": [r.uniform(0.0, 1.0) for _ in range(4)],
        "bamboo": [r.uniform(0.0, 1.0) for _ in range(3)],
        "grass": [i * 0.12 + r.uniform(0.0, 0.05) for i in range(9)],
        "stakes": [i * 0.09 for i in range(12)],
        "props": [r.uniform(0.05, 0.95) for _ in range(3)],
        "canopy": [0.0, 0.7],
    }


_L = _layout(62)


# ---------------------------------------------------------------- tiện ích
def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _cl(c):
    return tuple(min(1.0, max(0.0, v)) for v in c)


def _lit(E, c, k=1.0):
    return _cl(tuple(c[i] * E["amb"][i] * k for i in range(3)))


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _poly(ctx, pts, rgb, lw=1.5, outline=True):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _rect(ctx, x, y, w, h, rgb, lw=1.5, outline=True):
    _poly(ctx, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], rgb, lw, outline)


def _circ(ctx, x, y, r, rgb, outline=False, lw=1.5):
    ctx.new_path()
    ctx.arc(x, y, r, 0, math.tau)
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _seg(ctx, p, q, w, rgb, a=1.0):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(w)
    _c(ctx, rgb, a)
    ctx.move_to(*p)
    ctx.line_to(*q)
    ctx.stroke()


def _shadow(ctx, pts, a):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgba(0.06, 0.04, 0.08, a)
    ctx.fill()


def _sdx(E, h):
    """Bóng đổ ngang: nắng bên trái -> bóng đổ sang phải."""
    return (0.5 - E["sx"]) * 2.0 * E["sh"] * h * 0.6


def _repeat(xs, period, shift, W, margin=0.5):
    """Lặp xs theo chu kỳ; chỉ giữ vị trí trong vùng nhìn thấy (đã lọc sớm để tiết kiệm thời gian)."""
    out = []
    off = shift % period
    lo, hi = -margin * W, (1 + margin) * W
    for x0 in xs:
        k0 = math.floor((lo - x0 + off) / period)
        x = x0 - off + k0 * period
        while x <= hi:
            if x >= lo:
                out.append(x)
            x += period
    return out


def _env(W, H, tod, t):
    T = TOD.get(tod, TOD["morning"])
    return {"W": W, "H": H, "T": T, "t": t, "tod": tod,
            "sx": T["sx"], "sh": T["sh"], "amb": T["amb"], "bot": T["bot"]}


# ---------------------------------------------------------------- bầu trời
def _sky(ctx, E):
    W, H, T, t = E["W"], E["H"], E["T"], E["t"]
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *T["top"])
    g.add_color_stop_rgb(1, *T["bot"])
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()
    if T["night"]:
        for u, v, s in _L["stars"]:
            a = 0.45 + 0.4 * math.sin(t * 2.0 + u * 40.0)
            ctx.arc(u * W, v * H * 0.55, 0.9 * s, 0, math.tau)
            ctx.set_source_rgba(1, 1, 0.95, max(0.1, a))
            ctx.fill()
    sx, sy, r = E["sx"] * W, T["sy"] * H, 0.035 * H
    # quầng mặt trời: vòng mờ nhiều lớp
    for k, a in ((4.5, 0.04), (3.0, 0.07), (2.0, 0.12)):
        ctx.arc(sx, sy, r * k, 0, math.tau)
        ctx.set_source_rgba(T["sun"][0], T["sun"][1], T["sun"][2], a)
        ctx.fill()
    _circ(ctx, sx, sy, r, T["sun"])
    cloud = _mix(T["bot"], (1, 1, 1), 0.65 if not T["night"] else 0.15)
    for u, v, s in _L["clouds"]:
        x = (u * W + t * 6.0 * s) % W
        for base in (0.0, -W):
            xx = x + base
            if xx < -0.2 * W:
                continue
            for dx, dy, rr in ((0, 0, 30), (28, -8, 24), (-26, -4, 22), (50, 4, 16)):
                _circ(ctx, xx + dx * s, v * H + dy * s, rr * s, cloud)


# ---------------------------------------------------------------- xa (đồi, sông)
def _hill(E, x, phase, amp, base):
    W, H = E["W"], E["H"]
    u = math.tau * x / (P_FAR * W)
    return base * H + amp * H * (0.5 * math.sin(2 * u + phase) + 0.3 * math.sin(3 * u + 1.3 + phase)
                                 + 0.2 * math.sin(5 * u + 0.4))


def _far(ctx, E, shift):
    W, H = E["W"], E["H"]
    haze = E["bot"]
    for phase, base, amp, col in ((0.0, 0.52, 0.05, (0.45, 0.56, 0.55)),
                                  (2.0, 0.555, 0.035, (0.30, 0.46, 0.38))):
        pts = [(i - 12, _hill(E, i - 12 + shift, phase, amp, base)) for i in range(0, W + 25, 10)]
        pts += [(W + 12, H), (-12, H)]
        _poly(ctx, pts, _lit(E, _mix(col, haze, 0.35)), lw=1.2)
    # sông Thương phản chiếu trời, có vệt sáng lấp lánh theo mặt trời
    ry = H * 0.575
    g = cairo.LinearGradient(0, ry, 0, ry + H * 0.03)
    g.add_color_stop_rgb(0, *_lit(E, _mix(E["bot"], (0.35, 0.55, 0.65), 0.5)))
    g.add_color_stop_rgb(1, *_lit(E, (0.22, 0.36, 0.42)))
    ctx.set_source(g)
    ctx.rectangle(0, ry, W, H * 0.03)
    ctx.fill()
    sx = E["sx"] * W
    _seg(ctx, (sx - 0.12 * W, ry + 3), (sx + 0.12 * W, ry + 3), 1.4, _lit(E, E["T"]["sun"]), 0.45)
    _seg(ctx, (0, ry + 2), (W, ry + 2), 1.2, (1, 1, 1), 0.3)


# ---------------------------------------------------------------- cây, tre, ruộng
def _tree(ctx, E, x, gy, s, dark=False):
    H = E["H"]
    dx = _sdx(E, s)
    _shadow(ctx, [(x - 0.12 * s, gy), (x + 0.12 * s, gy), (x + dx + 0.22 * s, gy + 0.03 * H),
                  (x + dx - 0.22 * s, gy + 0.03 * H)], 0.30)
    _seg(ctx, (x, gy), (x, gy - 0.3 * s), 0.06 * s + 2, _lit(E, (0.32, 0.22, 0.15), 0.9 if dark else 1))
    cy = gy - 0.55 * s
    k = 0.8 if dark else 1.0
    base = _lit(E, (0.24, 0.42, 0.22), k)
    light = _lit(E, (0.50, 0.66, 0.36), k)   # mảng sáng phía nắng
    for cx_, cy_, r in ((0, 0, 0.32), (-0.2, 0.05, 0.24), (0.22, 0.04, 0.26), (0.0, -0.18, 0.22)):
        _circ(ctx, x + cx_ * s, cy + cy_ * s, r * s, _mix(base, (0, 0, 0), 0.25), outline=True, lw=1.4)
    # ánh nắng: nhóm lá sáng bên trái tán (hướng nắng) và bóng tối bên phải
    sl = 1 if E["sx"] < 0.5 else -1
    for cx_, cy_, r in ((-0.10 * sl, -0.12, 0.18), (-0.18 * sl, 0.0, 0.12)):
        _circ(ctx, x + cx_ * s, cy + cy_ * s, r * s, light)
    _circ(ctx, x + 0.16 * sl * s, cy + 0.14 * s, 0.10 * s, _mix(base, (0, 0, 0), 0.4))


def _bamboo(ctx, E, x, gy, s):
    for dx, h in ((-6, 1.0), (0, 0.85), (7, 0.95)):
        top = gy - s * h
        _seg(ctx, (x + dx, gy), (x + dx + 2, top), 4, OUTLINE, 0.5)
        _seg(ctx, (x + dx, gy), (x + dx + 2, top), 2.5, _lit(E, (0.42, 0.58, 0.28)))
        for k in range(1, 5):
            yy = gy - s * h * k / 5
            _seg(ctx, (x + dx - 2, yy), (x + dx + 2, yy), 1, OUTLINE, 0.5)


def _paddies(ctx, E):
    W, H, t = E["W"], E["H"], E["t"]
    for i in range(3):
        y0 = H * (0.605 + i * 0.018)
        _rect(ctx, 0, y0, W, H * 0.014, _lit(E, (0.55, 0.68, 0.36)), lw=1, outline=False)
        _seg(ctx, (0, y0 + 1), (W, y0 + 1), 1.2, _lit(E, (0.75, 0.88, 0.95)), 0.3 + 0.12 * math.sin(t + i))


def _ground(ctx, E):
    """Mặt đất có gradient theo ánh sáng và lối đất nện."""
    W, H = E["W"], E["H"]
    g = cairo.LinearGradient(0, H * 0.60, 0, H)
    g.add_color_stop_rgb(0, *_lit(E, (0.46, 0.60, 0.32)))
    g.add_color_stop_rgb(1, *_lit(E, (0.36, 0.50, 0.26), 0.95))
    ctx.set_source(g)
    ctx.rectangle(0, H * 0.60, W, H * 0.40)
    ctx.fill()
    # lối đất nện chạy trước thành
    _poly(ctx, [(W * 0.38, H * 0.62), (W * 0.62, H * 0.62), (W * 0.80, H), (W * 0.20, H)],
          _lit(E, (0.70, 0.60, 0.42), 0.9), lw=1.0)


# ---------------------------------------------------------------- đạo cụ
def _drum(ctx, E, x, gy, s):
    """Trống trận trên giá gỗ."""
    _shadow(ctx, [(x - 0.3 * s, gy), (x + 0.3 * s, gy), (x + 0.36 * s, gy + 0.02 * s),
                  (x - 0.24 * s, gy + 0.02 * s)], 0.3)
    for dx in (-0.22, 0.22):
        _seg(ctx, (x + dx * s, gy), (x + dx * s * 1.2, gy - 0.5 * s), 0.05 * s, OUTLINE)
    _rect(ctx, x - 0.3 * s, gy - 0.62 * s, 0.6 * s, 0.14 * s, _lit(E, BROWN))
    _c(ctx, _lit(E, RED))
    ctx.new_path()
    ctx.save(); ctx.translate(x, gy - 0.62 * s); ctx.scale(1.0, 0.35)
    ctx.arc(0, 0, 0.3 * s, 0, math.tau); ctx.restore()
    ctx.set_source_rgb(*_lit(E, (0.85, 0.72, 0.45)))
    ctx.fill_preserve(); ctx.set_line_width(1.5); _c(ctx, OUTLINE); ctx.stroke()
    _seg(ctx, (x - 0.2 * s, gy - 0.62 * s), (x + 0.2 * s, gy - 0.62 * s), 2, _lit(E, RED))


def _spear_rack(ctx, E, x, gy, s):
    for i in range(5):
        dx = -0.18 + i * 0.09
        _seg(ctx, (x + dx * s, gy), (x + dx * s + 0.01 * s, gy - 0.9 * s), 0.02 * s + 1.5, _lit(E, (0.45, 0.32, 0.18)))
        _poly(ctx, [(x + dx * s - 0.02 * s, gy - 0.9 * s), (x + dx * s + 0.02 * s, gy - 0.9 * s),
                    (x + dx * s + 0.01 * s, gy - 0.98 * s)], _lit(E, (0.78, 0.78, 0.80)), lw=0.8)
    _seg(ctx, (x - 0.25 * s, gy - 0.12 * s), (x + 0.25 * s, gy - 0.12 * s), 3, _lit(E, (0.40, 0.28, 0.16)))


def _cannon(ctx, E, x, gy, s):
    """Đại bác đồng đặt trên bệ gỗ."""
    _shadow(ctx, [(x - 0.4 * s, gy), (x + 0.4 * s, gy), (x + 0.45 * s, gy + 0.02 * s),
                  (x - 0.35 * s, gy + 0.02 * s)], 0.3)
    _rect(ctx, x - 0.32 * s, gy - 0.12 * s, 0.7 * s, 0.1 * s, _lit(E, BROWN), lw=1.2)
    _circ(ctx, x - 0.22 * s, gy - 0.03 * s, 0.06 * s, OUTLINE)
    _circ(ctx, x + 0.22 * s, gy - 0.03 * s, 0.06 * s, OUTLINE)
    _poly(ctx, [(x - 0.3 * s, gy - 0.2 * s), (x + 0.3 * s, gy - 0.24 * s), (x + 0.46 * s, gy - 0.2 * s),
                (x + 0.32 * s, gy - 0.12 * s), (x - 0.3 * s, gy - 0.12 * s)], _lit(E, (0.42, 0.36, 0.28)), lw=1.2)
    _circ(ctx, x + 0.44 * s, gy - 0.22 * s, 0.03 * s, _lit(E, (0.85, 0.7, 0.35)), outline=True, lw=1)


# ---------------------------------------------------------------- thành Xương Giang
def _roof(ctx, E, cx, ey, ty, w, rgb):
    H = E["H"]
    cur = 0.02 * H
    pts = [(cx - w * 0.5, ey - cur), (cx - w * 0.32, ey), (cx + w * 0.32, ey), (cx + w * 0.5, ey - cur),
           (cx + w * 0.36, ey - (ey - ty) * 0.35), (cx + w * 0.2, ty), (cx - w * 0.2, ty),
           (cx - w * 0.36, ey - (ey - ty) * 0.35)]
    _poly(ctx, pts, rgb)
    # hàng ngói: các vạch mờ song song mép mái
    for k in (0.35, 0.7):
        yy = ey - (ey - ty) * k
        _seg(ctx, (cx - w * (0.36 - 0.16 * k), yy), (cx + w * (0.36 - 0.16 * k), yy), 1.0, OUTLINE, 0.45)
    # mảng sáng phía nắng
    sl = -1 if E["sx"] < 0.5 else 1
    _poly(ctx, [(cx + sl * w * 0.05, ty + 3), (cx + sl * w * 0.2, ty + 3), (cx + sl * w * 0.36, ey - (ey - ty) * 0.35),
                (cx + sl * w * 0.2, ey - (ey - ty) * 0.35)], _lit(E, _mix(rgb, (1, 0.8, 0.6), 0.18)), lw=0)
    _seg(ctx, (cx - w * 0.2, ty + 2), (cx + w * 0.2, ty + 2), 3, _lit(E, YEL, 0.9))


def _flag(ctx, E, x, y, h, phase):
    W, H, t = E["W"], E["H"], E["t"]
    top = (x, y - h)
    _seg(ctx, (x, y), top, 3, OUTLINE)
    _seg(ctx, (x, y), top, 1.8, _lit(E, (0.40, 0.30, 0.20)))
    w = 0.055 * W
    fh = 0.09 * H
    wave = 4 * math.sin(t * 3 + phase)
    ctx.move_to(top[0], top[1] + 2)
    ctx.curve_to(top[0] + w * 0.3, top[1] + wave, top[0] + w * 0.6, top[1] - wave, top[0] + w, top[1] + wave)
    ctx.line_to(top[0] + w, top[1] + fh + wave)
    ctx.curve_to(top[0] + w * 0.6, top[1] + fh - wave, top[0] + w * 0.3, top[1] + fh + wave, top[0], top[1] + fh)
    ctx.close_path()
    _c(ctx, _lit(E, RED))
    ctx.fill_preserve()
    ctx.set_line_width(1.2)
    _c(ctx, OUTLINE)
    ctx.stroke()
    _seg(ctx, (top[0] + 1, top[1] + fh * 0.78), (top[0] + w * 0.95, top[1] + fh * 0.78 + wave * 0.5), 3,
         _lit(E, YEL))


def _fortress(ctx, E, cx):
    W, H, T = E["W"], E["H"], E["T"]
    gy = H * 0.58
    top = H * 0.44
    x0, x1 = cx - 0.55 * W, cx + 0.55 * W
    stone = _lit(E, (0.70, 0.64, 0.52))
    stone_dk = _lit(E, (0.50, 0.45, 0.36))
    dx = _sdx(E, 0.3 * H)
    _shadow(ctx, [(x0, gy + 0.03 * H), (x1, gy + 0.03 * H), (x1 + dx, gy + 0.075 * H),
                  (x0 + dx, gy + 0.075 * H)], 0.34)
    _rect(ctx, x0, top, x1 - x0, gy - top, stone)
    sl_x = x1 - 0.08 * W if E["sx"] < 0.5 else x0
    _rect(ctx, sl_x, top, 0.08 * W, gy - top, stone_dk, outline=False)
    # gạch xây tường (chỉ vẽ mạch ngang và vài mạch đứng)
    row_h = 0.05 * H
    y = top + row_h
    r = 0
    while y < gy - 2:
        _seg(ctx, (x0, y), (x1, y), 1.0, OUTLINE, 0.35)
        xx = x0 + (0.0 if r % 2 == 0 else 0.05 * W)
        while xx < x1:
            _seg(ctx, (xx, y - row_h), (xx, y), 1.0, OUTLINE, 0.35)
            xx += 0.10 * W
        y += row_h
        r += 1
    xm = x0
    i = 0
    while xm < x1 - 0.02 * W:
        if i % 2 == 0:
            _rect(ctx, xm, top - 0.035 * H, 0.02 * W, 0.035 * H, stone, lw=1.2)
        xm += 0.035 * W
        i += 1
    _rect(ctx, x0 - 0.02 * W, gy, x1 - x0 + 0.04 * W, 0.03 * H, _lit(E, (0.30, 0.45, 0.48)), lw=1.2)
    _seg(ctx, (x0, gy + 0.01 * H), (x1, gy + 0.01 * H), 1.2, (1, 1, 1), 0.35)
    # tháp cổng trung tâm
    tw = 0.09 * W
    ty = 0.30 * H
    _rect(ctx, cx - tw, ty, 2 * tw, top - ty + 2, stone)
    if E["sx"] < 0.5:
        _rect(ctx, cx + tw * 0.4, ty, tw * 0.6, top - ty + 2, stone_dk, outline=False)
    else:
        _rect(ctx, cx - tw, ty, tw * 0.6, top - ty + 2, stone_dk, outline=False)
    # cổng vòm
    aw, ah = 0.07 * W, 0.11 * H
    ctx.move_to(cx - aw, gy)
    ctx.line_to(cx - aw, gy - ah)
    ctx.arc(cx, gy - ah, aw, math.pi, 0)
    ctx.line_to(cx + aw, gy)
    ctx.close_path()
    _c(ctx, (0.12, 0.09, 0.07))
    ctx.fill_preserve()
    ctx.set_line_width(2)
    _c(ctx, OUTLINE)
    ctx.stroke()
    if T["night"]:
        # đèn lồng treo hai bên cổng (21/12, báo cáo P43 T68-S06: hai đĩa vàng đặc to như hai mặt trăng thấp)
        for lx in (cx - aw * 1.28, cx + aw * 1.28):
            ly, lr = gy - ah * 1.05, 0.016 * H
            g = cairo.RadialGradient(lx, ly, 0, lx, ly, lr * 4.5)
            g.add_color_stop_rgba(0, 1.0, 0.72, 0.32, 0.30)
            g.add_color_stop_rgba(1, 1.0, 0.72, 0.32, 0.0)
            ctx.set_source(g)
            ctx.arc(lx, ly, lr * 4.5, 0, math.tau)
            ctx.fill()
            _c(ctx, OUTLINE)
            ctx.set_line_width(1.2)
            ctx.move_to(lx, ly - lr * 2.6); ctx.line_to(lx, ly - lr * 1.3); ctx.stroke()
            ctx.save(); ctx.translate(lx, ly); ctx.scale(1.0, 1.35)
            ctx.arc(0, 0, lr, 0, math.tau); ctx.restore()
            _c(ctx, (0.86, 0.26, 0.12)); ctx.fill_preserve()
            _c(ctx, OUTLINE); ctx.set_line_width(1.2); ctx.stroke()
            ctx.save(); ctx.translate(lx, ly); ctx.scale(0.55, 1.15)
            ctx.arc(0, 0, lr * 0.8, 0, math.tau); ctx.restore()
            _c(ctx, (1.0, 0.82, 0.45), 0.85); ctx.fill()
            for yy in (-1.35, 1.35):
                _rect(ctx, lx - lr * 0.55, ly + yy * lr - 0.003 * H, lr * 1.1, 0.006 * H, (0.25, 0.16, 0.08),
                      outline=False)
    # mái hai tầng
    dark_roof = _lit(E, (0.30, 0.22, 0.18))
    _roof(ctx, E, cx, ty, ty - 0.05 * H, 0.30 * W, dark_roof)
    _rect(ctx, cx - 0.05 * W, ty - 0.05 * H, 0.10 * W, 0.04 * H, _lit(E, (0.62, 0.50, 0.40)))
    ey2, ty2 = ty - 0.05 * H, ty - 0.12 * H
    _roof(ctx, E, cx, ey2, ty2, 0.17 * W, dark_roof)
    _flag(ctx, E, cx, ty2, 0.10 * H, 0.0)
    # tháp canh hai bên
    for side, ph in ((-1, 1.2), (1, 2.5)):
        bx = cx + side * 0.52 * W
        bw = 0.07 * W
        by = 0.36 * H
        _rect(ctx, bx - bw / 2, by, bw, top - by + 2, stone)
        _roof(ctx, E, bx, by, by - 0.05 * H, bw * 1.3, dark_roof)
        _flag(ctx, E, bx, by - 0.05 * H, 0.07 * H, ph)
    bxh = cx - 0.27 * W
    _rect(ctx, bxh, top + 0.02 * H, 0.03 * W, 0.12 * H, _lit(E, RED), lw=1.2)
    _rect(ctx, bxh + 0.004 * W, top + 0.03 * H, 0.022 * W, 0.005 * H, _lit(E, YEL), lw=0.8, outline=False)


def _mid(ctx, E, shift):
    W, H = E["W"], E["H"]
    _ground(ctx, E)
    _paddies(ctx, E)
    P = P_MID * W
    for x in _repeat([u * P for u in _L["trees_back"]], P, shift, W):
        _tree(ctx, E, x, H * 0.585, 0.20 * H, dark=True)
    for x in _repeat([0.5 * W], P, shift, W, margin=0.6):
        _fortress(ctx, E, x)
    for x in _repeat([u * P for u in _L["trees_front"]], P, shift, W):
        _tree(ctx, E, x, H * 0.64, 0.30 * H)
    for x in _repeat([u * P for u in _L["bamboo"]], P, shift, W):
        _bamboo(ctx, E, x, H * 0.66, 0.16 * H)
    # đạo cụ đặt trước tường thành: trống, rặng giáo, đại bác
    kinds = (_drum, _spear_rack, _cannon)
    for i, u in enumerate(_L["props"]):
        x0 = u * W
        for x in _repeat([x0], W * 2, shift * 1.0 + 0.0, W, margin=0.2):
            kinds[i](ctx, E, x, H * 0.70, 0.12 * H)


# ---------------------------------------------------------------- tiền cảnh
def _near(ctx, E, shift):
    W, H = E["W"], E["H"]
    P = P_NEAR * W
    for x in _repeat([u * W for u in _L["canopy"]], P, shift, W, margin=0.3):
        base = _lit(E, (0.18, 0.32, 0.16), 0.9)
        _seg(ctx, (x, 0), (x + 0.02 * W, 0.12 * H), 0.03 * W, _lit(E, (0.30, 0.20, 0.13), 0.9))
        for dx, dy, r in ((0, 0.10, 0.09), (-0.07, 0.06, 0.07), (0.07, 0.07, 0.075), (0.02, 0.02, 0.07)):
            _circ(ctx, x + dx * W, dy * H, r * W, _mix(base, (0, 0, 0), 0.2), outline=True, lw=1.4)
        _circ(ctx, x - 0.02 * W, 0.07 * H, 0.04 * W, _lit(E, (0.40, 0.55, 0.30), 0.9))
    gx = [g * W for g in _L["grass"]]
    for x in _repeat(gx, P, shift, W, margin=0.1):
        for k, (dx, hh) in enumerate(((-6, 0.05), (0, 0.07), (6, 0.045))):
            _seg(ctx, (x + dx, H), (x + dx * 1.5 + 2 * k, H * (1 - hh)), 2.5, _lit(E, (0.30, 0.48, 0.20)))
    sw = [s * W for s in _L["stakes"]]
    for x in _repeat(sw, P, shift, W, margin=0.1):
        _poly(ctx, [(x - 0.008 * W, H), (x + 0.008 * W, H), (x + 0.002 * W, H * 0.915)],
              _lit(E, (0.45, 0.32, 0.20)), lw=1.2)
    _seg(ctx, (0, H * 0.935), (W, H * 0.935), 2.5, _lit(E, (0.40, 0.28, 0.16)))


# ---------------------------------------------------------------- API
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh Thành Xương Giang. layer: sky|far|mid|near|all; cam_x (m) -> thị sai far 5%, mid 25%, near 100%."""
    E = _env(W, H, tod, t)
    shift = cam_x * PX_PER_M
    names = META["layers"] if layer == "all" else [layer]
    for name in names:
        ctx.save()
        if name == "sky":
            _sky(ctx, E)
        elif name == "far":
            _far(ctx, E, shift * PAR["far"])
        elif name == "mid":
            _mid(ctx, E, shift * PAR["mid"])
        elif name == "near":
            _near(ctx, E, shift * PAR["near"])
        ctx.restore()
