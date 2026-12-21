# -*- coding: utf-8 -*-
"""BC21 — Bờ sông Bạch Đằng, bãi cọc (preset river, phim P12, triều xuống).

Cắt giấy 2D bằng pycairo. Thị sai: far 5%, mid 25%, near 100% theo cam_x (m).
Một nguồn sáng theo tod; bóng đổ gộp một path, chỉ trên bãi bùn; cọc gỗ đầu sắt.
Hệ tọa độ thiết kế: cao 1080 đơn vị, sc = H/1080 áp dụng bằng ctx.scale.
"""
import math
import random
import cairo

META = {"id": "BC21", "ten": "Bờ sông Bạch Đằng, bãi cọc", "layers": ["sky", "far", "mid", "near"]}

OUTLINE = (0.10, 0.07, 0.05)
PARALLAX = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}
PX_PER_M = 8.0
HD = 1080.0
P = 1400.0
HORIZON = 432.0
WATER_LINE = 540.0
IRON = (0.22, 0.22, 0.24)
WOOD = (0.44, 0.30, 0.17)
SHADOW = (0.05, 0.04, 0.03)
MUD_Y0 = 600.0

TOD = {
    "dawn": dict(top="#3F4E74", bot="#F0A875", sun="#FFD9A0", sxy=(0.14, 0.30), sr=34, moon=False,
                 k=-0.35, light="#FFD0A0", amb=0.72, far="#8C8AA6", river="#7A8CA0", mud="#7A6650",
                 leaf="#3F6B4A", leafl="#6A9A5E", stars=0.0),
    "morning": dict(top="#5FA8DC", bot="#CBE8F4", sun="#FFF1C2", sxy=(0.26, 0.22), sr=30, moon=False,
                    k=-0.22, light="#FFF0C8", amb=0.90, far="#9AB2C2", river="#6E9AB0", mud="#8A7356",
                    leaf="#2F6240", leafl="#5E9A58", stars=0.0),
    "noon": dict(top="#3A8FD0", bot="#BFE3F5", sun="#FFFCEB", sxy=(0.50, 0.10), sr=28, moon=False,
                 k=0.05, light="#FFFFF0", amb=1.00, far="#A6C0C8", river="#5E93AA", mud="#9A8462",
                 leaf="#2A5C3A", leafl="#6AA563", stars=0.0),
    "dusk": dict(top="#2E3562", bot="#E8703F", sun="#FF9A4D", sxy=(0.80, 0.30), sr=38, moon=False,
                 k=0.30, light="#FFA25E", amb=0.62, far="#7A6A8A", river="#6A6E8E", mud="#6E5A4A",
                 leaf="#2D4A3A", leafl="#7A8A5A", stars=0.35),
    "night": dict(top="#070F26", bot="#1E2D55", sun="#E6ECF8", sxy=(0.80, 0.18), sr=22, moon=True,
                  k=0.20, light="#A9BEE6", amb=0.36, far="#2A3350", river="#253252", mud="#3A3A46",
                  leaf="#1E3A33", leafl="#3E6A60", stars=1.0),
}


def _rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _sh(c, f):
    return tuple(min(1.0, max(0.0, v * f)) for v in c)


def _set(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _poly(ctx, pts, c, outline=True, lw=1.4, a=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _set(ctx, c, a)
    if outline:
        ctx.fill_preserve()
        _set(ctx, OUTLINE)
        ctx.set_line_width(lw)
        ctx.stroke()
    else:
        ctx.fill()


def _circ(ctx, x, y, r, c, outline=True, lw=1.2, a=1.0):
    ctx.arc(x, y, r, 0, math.tau)
    _set(ctx, c, a)
    if outline:
        ctx.fill_preserve()
        _set(ctx, OUTLINE)
        ctx.set_line_width(lw)
        ctx.stroke()
    else:
        ctx.fill()


def _seg(ctx, p, q, w, c, a=1.0):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(w)
    _set(ctx, c, a)
    ctx.move_to(*p)
    ctx.line_to(*q)
    ctx.stroke()


def _pal(tod):
    d = TOD.get(tod, TOD["morning"])
    return {k: (_rgb(v) if isinstance(v, str) and v.startswith("#") else v) for k, v in d.items()}


def _tiles(off, width, period=P):
    return range(int(math.floor(off / period)) - 1, int(math.floor((off + width) / period)) + 1)


_R = random.Random(1288)


def _gen_stakes():
    out = []
    for row in range(3):
        n = 11 - row * 2
        for i in range(n):
            bx = ((i + 0.5) * P / n + _R.uniform(-14, 14) + row * 19) % P
            fall = _R.random() < 0.08
            lean = (0.5 if _R.random() < 0.5 else -0.5) if fall else _R.uniform(-0.06, 0.06)
            out.append(dict(x=bx, yb=628 + row * 36 + _R.uniform(-5, 5),
                            h=(165 - row * 32 + _R.uniform(-12, 12)) * (0.45 if fall else 1.0),
                            lean=lean, w=9.0 - row * 1.5, cap=_R.random() < 0.85, row=row))
    out.sort(key=lambda s: s["yb"])
    return out


def _gen_trees():
    out = []
    for i in range(9):
        bx = (i + _R.uniform(0.15, 0.85)) * P / 9
        crown = [(_R.uniform(-48, 48), _R.uniform(-22, 26), _R.uniform(34, 50)) for _ in range(5)]
        out.append(dict(x=bx, yb=598 + _R.uniform(0, 44), h=_R.uniform(220, 290),
                        w=_R.uniform(8, 11), roots=_R.randint(4, 6), crown=crown,
                        ph=_R.uniform(0, math.tau)))
    return out


def _gen_pools():
    return [(_R.uniform(0, P), _R.uniform(600, 690), _R.uniform(40, 90), _R.uniform(6, 11)) for _ in range(6)]


def _gen_reeds():
    out = []
    for _ in range(14):
        bx = _R.uniform(0, P)
        blades = [(_R.uniform(-14, 14), _R.uniform(120, 230), _R.uniform(-0.25, 0.25)) for _ in range(5)]
        out.append(dict(x=bx, blades=blades))
    return out


def _gen_clouds():
    return [dict(fx=_R.uniform(0, 1.0), y=_R.uniform(60, 220), s=_R.uniform(0.8, 1.5),
                 parts=[(_R.uniform(-60, 60), _R.uniform(-10, 10), _R.uniform(26, 44)) for _ in range(3)])
            for _ in range(5)]


def _gen_stars():
    return [(_R.random(), _R.uniform(20, 380), _R.uniform(0.8, 2.0), _R.random()) for _ in range(30)]


STAKES = _gen_stakes()
TREES = _gen_trees()
POOLS = _gen_pools()
REEDS = _gen_reeds()
CLOUDS = _gen_clouds()
STARS = _gen_stars()


def _ridge_y(xw):
    a = math.tau * (xw % P) / P
    v = 0.55 * math.sin(a) + 0.28 * math.sin(3 * a + 1.3) + 0.17 * math.sin(7 * a + 0.4)
    karst = max(0.0, math.sin(4 * a + 0.8)) ** 3
    return HORIZON - (30 + 80 * (0.5 + 0.5 * v) ** 1.6) - 26 * karst


def _draw_sky(ctx, Wd, t, pal):
    g = cairo.LinearGradient(0, 0, 0, HORIZON + 30)
    g.add_color_stop_rgb(0.0, *pal["top"])
    g.add_color_stop_rgb(1.0, *pal["bot"])
    ctx.rectangle(0, 0, Wd, HORIZON + 30)
    ctx.set_source(g)
    ctx.fill()
    if pal["stars"] > 0:
        for fx, y, r, ph in STARS:
            tw = 0.6 + 0.4 * math.sin(t * 2.0 + ph * math.tau)
            _circ(ctx, fx * Wd, y, r, (1, 1, 0.95), outline=False, a=pal["stars"] * tw * 0.9)
    sx, sy = pal["sxy"][0] * Wd, pal["sxy"][1] * HD
    rr = pal["sr"]
    glow = cairo.RadialGradient(sx, sy, 0, sx, sy, rr * 6)
    gc = pal["sun"]
    glow.add_color_stop_rgba(0, gc[0], gc[1], gc[2], 0.55 if not pal["moon"] else 0.25)
    glow.add_color_stop_rgba(1, gc[0], gc[1], gc[2], 0.0)
    ctx.set_source(glow)
    ctx.rectangle(sx - rr * 6, sy - rr * 6, rr * 12, rr * 12)
    ctx.fill()
    _circ(ctx, sx, sy, rr, pal["sun"], outline=True, lw=1.6)
    if pal["moon"]:
        _circ(ctx, sx + rr * 0.35, sy - rr * 0.15, rr * 0.85, _sh(pal["top"], 1.6), outline=False, a=0.6)
    # Mây: một khối liền (các bướu + đế dẹt, tô một lần). Trước đây mỗi bướu là một
    # đĩa tròn riêng, cách nhau xa hơn bán kính, nên lúc hoàng hôn trông như nhiều mặt trời.
    cc = _mix(_mix(pal["bot"], pal["top"], 0.30), (1, 1, 1), 0.40)
    ctx.push_group()   # tô mây đặc trong nhóm rồi phủ một lần: chỗ chồng không đậm lên
    for c in CLOUDS:
        s = c["s"]
        cx = ((c["fx"] * Wd + t * 6.0 * s) % (Wd + 300)) - 150
        parts = c["parts"]
        xs = [dx for dx, _, _ in parts]
        rbar = sum(r for _, _, r in parts) / len(parts)
        base_y = c["y"] + (max(dy for _, dy, _ in parts) + rbar * 0.35) * s
        x0, x1 = cx + (min(xs) - rbar * 0.9) * s, cx + (max(xs) + rbar * 0.9) * s
        ctx.new_path()
        for dx, dy, r in parts:
            ctx.new_sub_path()
            ctx.arc(cx + dx * s, c["y"] + (dy + r * 0.25) * s, r * 0.85 * s, 0, math.tau)
        ctx.new_sub_path()
        ctx.save()
        ctx.translate((x0 + x1) / 2, base_y)
        ctx.scale((x1 - x0) / 2, rbar * 0.42 * s)
        ctx.arc(0, 0, 1, 0, math.tau)
        ctx.restore()
        ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
        _set(ctx, cc, 1.0)
        ctx.fill()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(0.62)


def _draw_far(ctx, Wd, off, t, pal):
    x0, x1 = -10.0, Wd + 10.0
    pts = []
    x = x0
    while x <= x1 + 16:
        pts.append((x, _ridge_y(x + off)))
        x += 16
    pts += [(x1, HORIZON + 4), (x0, HORIZON + 4)]
    _poly(ctx, pts, pal["far"], lw=1.6)
    g = cairo.LinearGradient(0, HORIZON, 0, WATER_LINE)
    g.add_color_stop_rgb(0, *_mix(pal["river"], pal["top"], 0.35))
    g.add_color_stop_rgb(1, *pal["river"])
    ctx.rectangle(0, HORIZON, Wd, WATER_LINE - HORIZON)
    ctx.set_source(g)
    ctx.fill()
    # vệt nắng phản chiếu dưới mặt trời / trăng
    sx = pal["sxy"][0] * Wd
    gl = _mix(pal["sun"], (1, 1, 1), 0.2)
    for i in range(7):
        y = HORIZON + 8 + i * 14
        hw = 10 + i * 7 + 4 * math.sin(t * 2 + i)
        _seg(ctx, (sx - hw, y), (sx + hw, y), 2.2, gl, a=0.55 - i * 0.04)
    rc = _mix(pal["river"], (1, 1, 1), 0.35)
    for i in range(12):
        y = HORIZON + 10 + (i * 37 % 95)
        x = ((i * 131 + t * 14) % (Wd + 80)) - 40
        _seg(ctx, (x, y), (x + 26, y), 1.4, rc, a=0.6)
    mist = cairo.LinearGradient(0, HORIZON - 20, 0, HORIZON + 30)
    b = pal["bot"]
    mist.add_color_stop_rgba(0, b[0], b[1], b[2], 0.0)
    mist.add_color_stop_rgba(0.5, b[0], b[1], b[2], 0.45)
    mist.add_color_stop_rgba(1, b[0], b[1], b[2], 0.0)
    ctx.rectangle(0, HORIZON - 20, Wd, 50)
    ctx.set_source(mist)
    ctx.fill()


def _stake(ctx, s, mx, lit_left, pal):
    x, yb, h, lean, w = s["x"] + mx, s["yb"], s["h"], s["lean"], s["w"]
    tx, ty = x + lean * h, yb - h
    amb = pal["amb"]
    main = _sh(WOOD, 0.55 + 0.5 * amb)
    dark = _sh(WOOD, 0.30 + 0.35 * amb)
    # vòng nước/bùn quanh chân
    _poly(ctx, [(x - w * 2.6, yb + 1), (x - w * 1.2, yb - 3), (x + w * 1.2, yb - 3), (x + w * 2.6, yb + 1),
                (x + w * 1.2, yb + 4), (x - w * 1.2, yb + 4)], _sh(pal["mud"], 0.65), outline=False)
    _poly(ctx, [(x - w, yb), (x + w, yb), (tx + 0.55 * w, ty), (tx - 0.55 * w, ty)], dark)
    if lit_left:
        _poly(ctx, [(x - w, yb), (x - w * 0.1, yb), (tx - 0.05 * w, ty), (tx - 0.55 * w, ty)], main, outline=False)
    else:
        _poly(ctx, [(x + w * 0.1, yb), (x + w, yb), (tx + 0.55 * w, ty), (tx + 0.05 * w, ty)], main, outline=False)
    if s["cap"]:
        ir = _sh(IRON, 0.8 + 0.6 * amb)
        _poly(ctx, [(tx - 0.9 * w, ty + 4), (tx + 0.9 * w, ty + 4), (tx + 0.6 * w, ty + 18), (tx - 0.6 * w, ty + 18)],
              ir, lw=1.6)
        _poly(ctx, [(tx - 0.4 * w, ty - 10), (tx + 0.4 * w, ty - 10), (tx + 0.55 * w, ty + 4), (tx - 0.55 * w, ty + 4)],
              _sh(IRON, 1.1 + 0.5 * amb), lw=1.2)


def _shadows(ctx, tiles, off, Wd, k, alpha, stakes=True):
    # toàn bộ bóng gộp trong một path, một lần fill
    ctx.new_path()
    for kk in tiles:
        for s in (STAKES if stakes else ()):
            bx = s["x"] + kk * P - off
            if -80 < bx < Wd + 80:
                h, w, yb = s["h"], s["w"], s["yb"]
                dx = k * h
                tx, ty = bx + s["lean"] * h + dx, yb - h * 0.10
                ctx.move_to(bx - w, yb)
                ctx.line_to(bx + w, yb)
                ctx.line_to(tx + 0.4 * w, ty)
                ctx.line_to(tx - 0.4 * w, ty)
                ctx.close_path()
                ctx.move_to(bx - w * 2.4, yb + 1)
                ctx.line_to(bx, yb - 3)
                ctx.line_to(bx + w * 2.4, yb + 1)
                ctx.line_to(bx, yb + 4)
                ctx.close_path()
        for tr in TREES:
            bx = tr["x"] + kk * P - off
            if -100 < bx < Wd + 100 and tr["yb"] >= MUD_Y0:
                yb, h, w = tr["yb"], tr["h"] * 0.5, tr["w"] * 1.6
                ctx.move_to(bx - w, yb)
                ctx.line_to(bx + w, yb)
                ctx.line_to(bx + k * h + w * 0.5, yb - 8)
                ctx.line_to(bx + k * h - w * 0.5, yb - 8)
                ctx.close_path()
    _set(ctx, SHADOW, alpha)
    ctx.fill()


def _tree(ctx, tr, mx, t, lit_left, pal):
    x, yb, h, w = tr["x"] + mx, tr["yb"], tr["h"], tr["w"]
    sway = 2.5 * math.sin(t * 1.2 + tr["ph"])
    amb = pal["amb"]
    trunk = _sh(WOOD, 0.45 + 0.5 * amb)
    n = tr["roots"]
    for j in range(n):
        off = j - (n - 1) / 2.0
        _seg(ctx, (x + off * w * 0.4, yb - 50), (x + off * w * 2.6, yb + 3), 4.2, OUTLINE)
        _seg(ctx, (x + off * w * 0.4, yb - 50), (x + off * w * 2.6, yb + 3), 2.8, _sh(WOOD, 0.5 + 0.4 * amb))
    _poly(ctx, [(x - w, yb), (x + w, yb), (x + w * 0.5 + sway * 0.4, yb - h), (x - w * 0.5 + sway * 0.4, yb - h)], trunk)
    sx0 = -w if lit_left else 0
    _poly(ctx, [(x + sx0, yb), (x + sx0 + w, yb), (x + w * 0.1 + sway * 0.4, yb - h), (x - w * 0.5 + sway * 0.4, yb - h)],
          _sh(WOOD, 0.65 + 0.4 * amb), outline=False, a=0.7)
    top_x, top_y = x + sway * 0.4, yb - h
    dk = _sh(pal["leaf"], 0.55 + 0.4 * amb)
    lt = _sh(pal["leafl"], 0.6 + 0.4 * amb)
    for cx, cy, r in tr["crown"]:                       # lớp tối phía sau, đổ khối dưới tán
        _circ(ctx, top_x + cx * 1.05 + sway, top_y + cy + 8, r * 1.02, dk, lw=1.3)
    for cx, cy, r in tr["crown"][:4]:                   # lớp sáng hướng nguồn sáng
        lit = (cx < 0) == lit_left
        _circ(ctx, top_x + cx + sway + (-4 if lit_left else 4), top_y + cy - 5, r * 0.78,
              lt if lit else _mix(dk, lt, 0.4), lw=1.1)


def _draw_mid(ctx, Wd, off, t, pal):
    lit_left = pal["k"] <= 0
    k = pal["k"]
    g = cairo.LinearGradient(0, WATER_LINE, 0, HD)
    g.add_color_stop_rgb(0, *_mix(pal["mud"], pal["bot"], 0.25))
    g.add_color_stop_rgb(1, *_sh(pal["mud"], 0.8))
    ctx.rectangle(0, WATER_LINE - 2, Wd, HD - WATER_LINE + 2)
    ctx.set_source(g)
    ctx.fill()
    tiles = list(_tiles(off, Wd))
    pc = _mix(pal["river"], pal["top"], 0.3)
    ctx.new_path()
    for px, py, rx, ry in POOLS:
        for kk in tiles:
            sx = px + kk * P - off
            if -rx < sx < Wd + rx:
                ctx.move_to(sx + rx, py)
                ctx.curve_to(sx + rx, py + ry * 1.3, sx - rx, py + ry * 1.3, sx - rx, py)
                ctx.curve_to(sx - rx, py - ry * 1.3, sx + rx, py - ry * 1.3, sx + rx, py)
    _set(ctx, pc, 0.85)
    ctx.fill()
    _shadows(ctx, tiles, off, Wd, k, 0.30 if not pal["moon"] else 0.2)
    for kk in tiles:
        mx = kk * P - off
        for tr in TREES:
            if -120 < tr["x"] + mx < Wd + 120:
                _tree(ctx, tr, mx, t, lit_left, pal)
    for kk in tiles:
        mx = kk * P - off
        for s in STAKES:
            if -40 < s["x"] + mx < Wd + 40:
                _stake(ctx, s, mx, lit_left, pal)
    lw = cairo.LinearGradient(0, 0, Wd, 0) if lit_left else cairo.LinearGradient(Wd, 0, 0, 0)
    lw.add_color_stop_rgba(0.0, *pal["light"], 0.22)
    lw.add_color_stop_rgba(0.6, *pal["light"], 0.0)
    ctx.rectangle(0, WATER_LINE, Wd, HD - WATER_LINE)
    ctx.set_source(lw)
    ctx.fill()
    if pal["amb"] < 1.0:
        ctx.rectangle(0, WATER_LINE, Wd, HD - WATER_LINE)
        _set(ctx, (0.05, 0.07, 0.16), (1.0 - pal["amb"]) * 0.45)
        ctx.fill()


def _draw_near(ctx, Wd, off, t, pal):
    lit_left = pal["k"] <= 0
    mx = -off
    edge = 0.14 * Wd
    rim = [(0, HD)]
    x = 0.0
    while x <= Wd + 16:
        rim.append((x, 930 + 10 * math.sin(x * 0.012 + 0.6) + 5 * math.sin(x * 0.031)))
        x += 24
    rim.append((Wd, HD))
    _poly(ctx, rim, _sh(pal["mud"], 0.7 + 0.2 * pal["amb"]))
    for i in range(6):
        bx = (i * 173 + 40) % Wd
        _seg(ctx, (bx, 1000 + i % 3 * 18), (bx + 30, 1004 + i % 3 * 18), 2, _sh(pal["mud"], 0.45), a=0.7)
    for kk in _tiles(off, Wd):
        for r in REEDS:
            base_x = r["x"] + kk * P + mx
            if not (base_x < edge or base_x > Wd - edge):
                continue
            for bxo, h, lean in r["blades"]:
                bx = base_x + bxo
                sway = 6 * math.sin(t * 1.6 + bx * 0.02)
                tip = (bx + lean * h + sway, HD - h - 20)
                col = _sh(pal["leafl"] if (bx < Wd / 2) == lit_left else pal["leaf"], 0.55 + 0.45 * pal["amb"])
                ctx.move_to(bx - 4, HD - 30)
                ctx.curve_to(bx, HD - h * 0.5, tip[0], tip[1] + h * 0.3, tip[0], tip[1])
                ctx.curve_to(tip[0], tip[1] + h * 0.3, bx + 4, HD - h * 0.5, bx + 4, HD - 30)
                ctx.close_path()
                _set(ctx, col)
                ctx.fill_preserve()
                _set(ctx, OUTLINE)
                ctx.set_line_width(1.2)
                ctx.stroke()


# ---------------------------------------------------------------- biến thể "lau" (thêm cho P13-S02/S07)
# Bờ bãi lau yên ả trước/sau trận: không cọc, không bóng cọc; thêm khóm lau có bông trắng ở trung cảnh,
# bờ đất khô hơn ở tiền cảnh. variant=None giữ nguyên hình cũ.
_RV = random.Random(1289)
LAU_MID = [dict(x=_RV.uniform(0, P), yb=_RV.uniform(585, 700), n=_RV.randint(9, 14), h=_RV.uniform(110, 200),
                ph=_RV.uniform(0, math.tau)) for _ in range(22)]
LAU_NEAR = [dict(x=_RV.uniform(0, P), n=_RV.randint(5, 8), h=_RV.uniform(170, 280), ph=_RV.uniform(0, math.tau))
            for _ in range(14)]
TUFTS = [(_RV.uniform(0, P), _RV.uniform(950, 1060)) for _ in range(24)]


def _lau_clump(ctx, bx, yb, n, h, ph, t, pal, lit_left, scale=1.0, near=False):
    """Khóm lau: lá mảnh gom một nét, bông lau trắng ngà rủ ở ngọn."""
    amb = pal["amb"]
    blade_c = _sh(pal["leafl"] if (bx < 960) == lit_left else pal["leaf"], 0.55 + 0.45 * amb)
    plume_c = _mix((0.93, 0.91, 0.84), pal["light"], 0.25)
    plume_c = _sh(plume_c, 0.6 + 0.4 * amb)
    tips = []
    ctx.new_path()
    for j in range(n):
        u = (j - (n - 1) / 2) / max(1, n - 1)
        hh = h * (0.75 + 0.25 * math.cos(u * 2.5 + ph)) * scale
        sway = (5 if near else 3) * math.sin(t * 1.4 + ph + j * 0.7) * scale
        x0 = bx + u * 16 * scale
        tip = (x0 + u * hh * 0.35 + sway, yb - hh)
        ctx.move_to(x0, yb)
        ctx.curve_to(x0, yb - hh * 0.5, tip[0] - u * 6, tip[1] + hh * 0.2, tip[0], tip[1])
        if j % 2 == 0:
            tips.append((tip, u))
    ctx.set_line_width((3.0 if near else 1.8) * scale)
    _set(ctx, blade_c)
    ctx.stroke()
    ctx.new_path()
    for (tx, ty), u in tips:
        d = 1.0 if u >= 0 else -1.0
        ctx.move_to(tx, ty)
        ctx.curve_to(tx + d * 8 * scale, ty - 5 * scale, tx + d * 18 * scale, ty + 2 * scale, tx + d * 22 * scale, ty + 14 * scale)
    ctx.set_line_width((7.0 if near else 4.5) * scale)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    _set(ctx, plume_c, 0.92)
    ctx.stroke()
    ctx.set_line_cap(cairo.LINE_CAP_BUTT)


def _draw_mid_lau(ctx, Wd, off, t, pal):
    lit_left = pal["k"] <= 0
    k = pal["k"]
    g = cairo.LinearGradient(0, WATER_LINE, 0, HD)
    g.add_color_stop_rgb(0, *_mix(pal["mud"], pal["bot"], 0.25))
    g.add_color_stop_rgb(1, *_mix(pal["mud"], (0.80, 0.70, 0.52), 0.25))     # đất khô dần về phía người xem
    ctx.rectangle(0, WATER_LINE - 2, Wd, HD - WATER_LINE + 2)
    ctx.set_source(g)
    ctx.fill()
    tiles = list(_tiles(off, Wd))
    pc = _mix(pal["river"], pal["top"], 0.3)
    ctx.new_path()
    for px, py, rx, ry in POOLS:
        for kk in tiles:
            sx = px + kk * P - off
            if -rx < sx < Wd + rx:
                ctx.move_to(sx + rx, py)
                ctx.curve_to(sx + rx, py + ry * 1.3, sx - rx, py + ry * 1.3, sx - rx, py)
                ctx.curve_to(sx - rx, py - ry * 1.3, sx + rx, py - ry * 1.3, sx + rx, py)
    _set(ctx, pc, 0.85)
    ctx.fill()
    _shadows(ctx, tiles, off, Wd, k, 0.30 if not pal["moon"] else 0.2, stakes=False)
    for kk in tiles:
        mx = kk * P - off
        for tr in TREES:
            if -120 < tr["x"] + mx < Wd + 120:
                _tree(ctx, tr, mx, t, lit_left, pal)
    for kk in tiles:
        mx = kk * P - off
        for c in sorted(LAU_MID, key=lambda c: c["yb"]):
            bx = c["x"] + mx
            if -60 < bx < Wd + 60:
                _lau_clump(ctx, bx, c["yb"], c["n"], c["h"], c["ph"], t, pal, lit_left, scale=0.8 + (c["yb"] - 585) / 400)
    lw = cairo.LinearGradient(0, 0, Wd, 0) if lit_left else cairo.LinearGradient(Wd, 0, 0, 0)
    lw.add_color_stop_rgba(0.0, *pal["light"], 0.22)
    lw.add_color_stop_rgba(0.6, *pal["light"], 0.0)
    ctx.rectangle(0, WATER_LINE, Wd, HD - WATER_LINE)
    ctx.set_source(lw)
    ctx.fill()
    if pal["amb"] < 1.0:
        ctx.rectangle(0, WATER_LINE, Wd, HD - WATER_LINE)
        _set(ctx, (0.05, 0.07, 0.16), (1.0 - pal["amb"]) * 0.45)
        ctx.fill()


def _draw_near_lau(ctx, Wd, off, t, pal):
    lit_left = pal["k"] <= 0
    mx = -off
    edge = 0.15 * Wd
    rim = [(0, HD)]
    x = 0.0
    while x <= Wd + 16:
        rim.append((x, 940 + 8 * math.sin(x * 0.012 + 0.6) + 4 * math.sin(x * 0.031)))
        x += 24
    rim.append((Wd, HD))
    _poly(ctx, rim, _sh(_mix(pal["mud"], (0.82, 0.72, 0.52), 0.35), 0.7 + 0.25 * pal["amb"]))
    ctx.new_path()                                       # cỏ thấp trên bờ khô
    for kk in _tiles(off, Wd):
        for tx, ty in TUFTS:
            bx = tx + kk * P + mx
            if -20 < bx < Wd + 20:
                for j in range(3):
                    ctx.move_to(bx + j * 5, ty)
                    ctx.line_to(bx + (j - 1) * 7, ty - 16 - 4 * j)
    ctx.set_line_width(2.4)
    _set(ctx, _sh(pal["leafl"], 0.5 + 0.45 * pal["amb"]))
    ctx.stroke()
    for kk in _tiles(off, Wd):
        for c in LAU_NEAR:
            bx = c["x"] + kk * P + mx
            if not (bx < edge or bx > Wd - edge):
                continue
            _lau_clump(ctx, bx, HD - 20, c["n"], c["h"], c["ph"], t, pal, lit_left, scale=1.6, near=True)


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning", variant=None):
    """Vẽ bối cảnh BC21. layer: sky|far|mid|near|all. cam_x tính bằng m.
    variant=None: bãi cọc như cũ; "lau": bờ bãi lau không cọc (cảnh dân sinh)."""
    pal = _pal(tod)
    sc = H / HD
    Wd = W / sc
    ctx.save()
    ctx.scale(sc, sc)
    layers = META["layers"] if layer == "all" else [layer]
    lau = variant == "lau"
    for name in layers:
        if name == "sky":
            _draw_sky(ctx, Wd, t, pal)
        elif name == "far":
            _draw_far(ctx, Wd, cam_x * PX_PER_M * PARALLAX["far"], t, pal)
        elif name == "mid":
            (_draw_mid_lau if lau else _draw_mid)(ctx, Wd, cam_x * PX_PER_M * PARALLAX["mid"], t, pal)
        elif name == "near":
            (_draw_near_lau if lau else _draw_near)(ctx, Wd, cam_x * PX_PER_M * PARALLAX["near"], t, pal)
    ctx.restore()
