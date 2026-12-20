# -*- coding: utf-8 -*-
"""Bối cảnh 'Động Khuất Lão' (BC16) - rừng núi, mưa, cắt giấy. Tọa độ 1280x720 co giãn theo W,H.
Không đọc file, không mạng. Ngẫu nhiên: random.Random(1616) cố định."""
import math
import random
import cairo

META = {"id": "BC16", "ten": "Động Khuất Lão", "layers": ["sky", "far", "mid", "near"]}
BW, BH = 1280.0, 720.0
GY = 0.80 * BH
PER = 3000.0
CAVE_X = 1100.0
PX_PER_M = 10.0
DEPTH = {"far": 0.05, "mid": 0.25, "near": 1.0}
OUT = (0.10, 0.07, 0.05)
TAU = 2 * math.pi

PAL = {
    "dawn": dict(top="4A5470", bot="D9A48A", glow="FFD7A8", cloud="F0C2A0", fog="D6A58E",
                 sx=0.12, sy=0.55, light=0.70, shadow=2.2, amb=(0.85, 0.65, 0.55), disc=0.30, rays=0.35),
    "morning": dict(top="6F8FA6", bot="B9CBC0", glow="F5EFD0", cloud="E6ECEA", fog="C9D8D0",
                    sx=0.30, sy=0.25, light=0.90, shadow=1.4, amb=(0.92, 0.96, 0.92), disc=0.25, rays=0.30),
    "noon": dict(top="5E7785", bot="A9B9B2", glow="FFF8E0", cloud="DDE3E0", fog="BFCBC6",
                 sx=0.50, sy=0.12, light=1.00, shadow=0.6, amb=(1.0, 1.0, 0.97), disc=0.25, rays=0.12),
    "dusk": dict(top="3A3450", bot="C46F4E", glow="FF9F5A", cloud="B9836A", fog="9C6E6A",
                 sx=0.88, sy=0.50, light=0.65, shadow=2.6, amb=(0.92, 0.62, 0.52), disc=0.30, rays=0.25),
    "night": dict(top="0F1A24", bot="25353F", glow="C8D6E8", cloud="2B3A44", fog="3A4B57",
                  sx=0.70, sy=0.18, light=0.30, shadow=1.0, amb=(0.45, 0.55, 0.72), disc=0.55, rays=0.0),
}
COMMON = dict(far_col="5F7470", rock="7A7770", grass="4E6B3A", bark="4A3626",
              leaf_d="2F4A2E", leaf_l="6F9A4A", wood="6B4A2E", brass="A88A3A", moss="5C7A3C")

_r = random.Random(1616)
TREES = [(_r.uniform(0, PER), _r.uniform(110, 180), _r.random() < 0.5, _r.uniform(0, 14),
          _r.randrange(3), _r.uniform(0.85, 1.15)) for _ in range(20)]
TREES = [t for t in TREES if abs(t[0] - CAVE_X) > 240]
FAR_TOPS = [(_r.uniform(0, PER), _r.uniform(28, 66)) for _ in range(34)]
GRASS = [(_r.uniform(0, PER), _r.uniform(0.91, 0.99) * BH, _r.uniform(10, 26), _r.uniform(-0.35, 0.35))
         for _ in range(30)]
NEAR_TRUNK = [(_r.uniform(0, PER), _r.uniform(26, 44), _r.uniform(0.7, 1.0)) for _ in range(4)]
RAIN = [(_r.uniform(0, BW), _r.uniform(0, BH * 1.2), _r.uniform(14, 26), _r.uniform(520, 760))
        for _ in range(55)]
CLOUDS = [(_r.uniform(0, BW), _r.uniform(0.04, 0.28) * BH, _r.uniform(170, 280), _r.uniform(0.8, 1.1))
          for _ in range(5)]


def _h(hx):
    hx = hx.lstrip("#")
    return tuple(int(hx[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _pal(tod):
    raw = PAL.get(tod, PAL["morning"])
    P = dict(raw)
    for k in ("top", "bot", "glow", "cloud", "fog"):
        P[k] = _h(raw[k])
    for k, v in COMMON.items():
        P[k] = _h(v)
    P["k"] = tuple(raw["light"] * raw["amb"][i] for i in range(3))
    P["sh_a"] = 0.30 if tod == "night" else 0.45
    P["night"] = tod == "night"
    P["sun_x"] = P["sx"] * BW
    return P


def _col(c, P, f=1.0):
    return tuple(min(1.0, c[i] * P["k"][i] * f) for i in range(3))


def _setc(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _poly(ctx, pts, c, a=1.0, ol=True, lw=1.4):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _setc(ctx, c, a)
    if ol:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _setc(ctx, OUT, 0.9)
        ctx.stroke()
    else:
        ctx.fill()


def _ell(ctx, x, y, rx, ry, c, a=1.0, ol=False):
    m = ctx.get_matrix()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.1), max(ry, 0.1))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.set_matrix(m)
    _setc(ctx, c, a)
    if ol:
        ctx.fill_preserve()
        ctx.set_line_width(1.2)
        _setc(ctx, OUT, 0.85)
        ctx.stroke()
    else:
        ctx.fill()


def _line(ctx, x1, y1, x2, y2, c, w, a=1.0):
    ctx.set_line_width(w)
    _setc(ctx, c, a)
    ctx.move_to(x1, y1)
    ctx.line_to(x2, y2)
    ctx.stroke()


def _copies(wx, off, m=160):
    s0 = (wx - off) % PER
    return [s for s in (s0 - PER, s0, s0 + PER) if -m < s < BW + m]


def _ridge(wx, base, amp, ph):
    k = TAU / PER
    return base + amp * (0.6 * math.sin(3 * k * wx + ph) + 0.3 * math.sin(11 * k * wx + ph * 1.7)
                         + 0.1 * math.sin(41 * k * wx + ph * 0.4))


def _cloud(ctx, P, x, y, L, sc, sun_x):
    n = 6
    pts = []
    for i in range(n + 1):
        u = i / n
        bump = math.sin(math.pi * u) * (0.55 + 0.25 * math.sin(i * 2.3))
        pts.append((x - L * 0.5 + L * u, y - L * 0.12 * sc * bump))
    pts += [(x + L * 0.5, y + L * 0.06 * sc), (x - L * 0.5, y + L * 0.06 * sc)]
    _poly(ctx, pts, _mix(_col(P["cloud"], P, 0.85), P["bot"], 0.25), a=0.95, lw=1.3)
    lit = _mix(P["cloud"], P["glow"], 0.45)
    d = 1 if sun_x > x else -1
    lpts = [(x - L * 0.3 + d * 0.05 * L, y - L * 0.10 * sc), (x + d * L * 0.25, y - L * 0.16 * sc),
            (x + d * L * 0.35, y - L * 0.02 * sc), (x - L * 0.2, y - L * 0.02 * sc)]
    _poly(ctx, lpts, _col(lit, P, 1.1), a=0.85, ol=False)


def _sky(ctx, P, t):
    g = cairo.LinearGradient(0, 0, 0, BH * 0.85)
    g.add_color_stop_rgb(0, *P["top"])
    g.add_color_stop_rgb(1, *P["bot"])
    ctx.rectangle(0, 0, BW, BH)
    ctx.set_source(g)
    ctx.fill()
    sx, sy = P["sun_x"], P["sy"] * BH
    rg = cairo.RadialGradient(sx, sy, 2, sx, sy, 340)
    rg.add_color_stop_rgba(0, *P["glow"], 0.55)
    rg.add_color_stop_rgba(1, *P["glow"], 0.0)
    ctx.rectangle(max(0, sx - 340), max(0, sy - 340), 680, 680)
    ctx.set_source(rg)
    ctx.fill()
    _ell(ctx, sx, sy, 30, 30, P["glow"], P["disc"])
    for cx, cy, L, sc in CLOUDS:
        x = (cx + t * (6 + 10 * sc)) % (BW + L) - L / 2
        _cloud(ctx, P, x, cy, L, sc, sx)


def _rays(ctx, P, t):
    if P["rays"] <= 0:
        return
    sx = P["sun_x"]
    for i in range(3):
        x0 = sx + (i - 1) * 80
        a = P["rays"] * (0.10 + 0.04 * math.sin(t * 0.7 + i))
        _poly(ctx, [(x0 - 10, P["sy"] * BH), (x0 + 10, P["sy"] * BH), (x0 + 260 + 30 * i, BH * 0.85),
                    (x0 + 130, BH * 0.85)], P["glow"], a=a, ol=False)


def _far(ctx, P, t, cam):
    off = cam * PX_PER_M * DEPTH["far"]
    ridges = ((300, 45, 0.7, 0.55), (345, 38, 2.1, 0.35))
    for i, (base, amp, ph, fogf) in enumerate(ridges):
        pts = [(sx, _ridge(sx + off, base, amp, ph)) for sx in range(-20, int(BW) + 40, 80)]
        pts += [(BW + 40, BH), (-20, BH)]
        _poly(ctx, pts, _mix(_col(P["far_col"], P), P["fog"], fogf), ol=False)
        if i == 0:
            tc = _mix(_col(P["leaf_d"], P, 0.9), P["fog"], 0.6)
            for wx, h in FAR_TOPS:
                for sx in _copies(wx, off, m=60):
                    y = _ridge(wx, base, amp, ph)
                    _poly(ctx, [(sx, y - h), (sx - h * 0.28, y + 4), (sx + h * 0.28, y + 4)], tc, ol=False)


def _cave(ctx, P, off, t):
    sr = 1 if P["sun_x"] > BW * 0.5 else -1
    rock = _col(P["rock"], P)
    rock_l = _col(P["rock"], P, 1.25)
    rock_d = _col(P["rock"], P, 0.6)
    fl = 0.5 + 0.5 * math.sin(t * 9.0)
    dim = P["night"] or P["light"] < 0.7
    for sx in _copies(CAVE_X, off, m=320):
        _poly(ctx, [(sx - 250 * sr, GY + 24), (sx - 260, GY + 18), (sx + 260, GY + 18),
                    (sx + 320 * sr, GY + 30)], (0.05, 0.06, 0.05), a=P["sh_a"], ol=False)
        body = [(sx - 280, GY + 20), (sx - 230, GY - 60), (sx - 170, GY - 120), (sx - 110, GY - 170),
                (sx - 40, GY - 205), (sx + 30, GY - 200), (sx + 100, GY - 160), (sx + 170, GY - 110),
                (sx + 240, GY - 50), (sx + 280, GY + 20)]
        _poly(ctx, body, rock, lw=2)
        _poly(ctx, [(sx + 30 * sr, GY - 200), (sx + 100 * sr, GY - 160), (sx + 170 * sr, GY - 110),
                    (sx + 240 * sr, GY - 50), (sx + 150 * sr, GY - 70), (sx + 60 * sr, GY - 130)],
              rock_l, ol=False)
        _poly(ctx, [(sx - 230 * sr, GY - 60), (sx - 170 * sr, GY - 120), (sx - 110 * sr, GY - 170),
                    (sx - 60 * sr, GY - 110), (sx - 150 * sr, GY - 40)], rock_d, ol=False)
        for k in range(3):
            y = GY - 50 - k * 44
            _line(ctx, sx - 190, y, sx + 190, y + 5, rock_d, 1.6, 0.5)
        # rêu trên đỉnh
        moss = _col(P["moss"], P, 1.0)
        _poly(ctx, [(sx - 110, GY - 170), (sx - 40, GY - 205), (sx + 30, GY - 200), (sx + 60, GY - 182),
                    (sx - 10, GY - 190), (sx - 70, GY - 170)], moss, a=0.9, ol=False)
        # gờ đá quanh cửa hang
        ctx.new_path()
        ctx.move_to(sx - 92, GY)
        ctx.line_to(sx - 92, GY - 92)
        ctx.arc(sx, GY - 92, 92, math.pi, TAU)
        ctx.line_to(sx + 92, GY)
        ctx.close_path()
        _setc(ctx, _col(P["rock"], P, 0.85))
        ctx.fill_preserve()
        ctx.set_line_width(2)
        _setc(ctx, OUT)
        ctx.stroke()
        for k in range(3):
            w = 96 - k * 12
            _poly(ctx, [(sx - w, GY + 6 - k * 6), (sx + w, GY + 6 - k * 6), (sx + w - 6, GY - k * 6),
                        (sx - w + 6, GY - k * 6)], _col(P["rock"], P, 1.1 - 0.07 * k), lw=1)
        ctx.new_path()
        ctx.move_to(sx - 78, GY)
        ctx.line_to(sx - 78, GY - 92)
        ctx.arc(sx, GY - 92, 78, math.pi, TAU)
        ctx.line_to(sx + 78, GY)
        ctx.close_path()
        ig = cairo.RadialGradient(sx, GY - 30, 4, sx, GY - 30, 100)
        ig.add_color_stop_rgb(0, 0.03, 0.03, 0.04)
        ig.add_color_stop_rgb(1, 0.22, 0.20, 0.21)
        ctx.set_source(ig)
        ctx.fill_preserve()
        ctx.set_line_width(2.4)
        _setc(ctx, OUT)
        ctx.stroke()
        # nhũ đá trong vòm
        for dx in (-50, -22, 30, 56):
            _poly(ctx, [(sx + dx - 6, GY - 150 + abs(dx) * 0.35), (sx + dx + 6, GY - 150 + abs(dx) * 0.35),
                        (sx + dx, GY - 128 + abs(dx) * 0.3)], (0.30, 0.28, 0.28), lw=0.8)
        # ánh sáng đèn hắt lên vách trong hang
        _ell(ctx, sx, GY - 45, 62, 40, (1.0, 0.65, 0.25), 0.16 + 0.04 * fl)
        # bàn thờ
        _poly(ctx, [(sx - 62, GY - 46), (sx + 62, GY - 46), (sx + 58, GY - 32), (sx - 58, GY - 32)],
              _col(P["wood"], P, 1.15), lw=1.4)
        _poly(ctx, [(sx - 52, GY - 32), (sx + 52, GY - 32), (sx + 52, GY), (sx - 52, GY)],
              _col(P["wood"], P, 0.7), lw=1.4)
        _line(ctx, sx - 30, GY - 20, sx + 30, GY - 20, (1.0, 0.7, 0.3), 1.5, 0.5)
        _poly(ctx, [(sx - 34, GY - 46), (sx + 34, GY - 46), (sx + 34, GY - 49), (sx - 34, GY - 49)],
              _col(P["brass"], P), lw=1)
        _poly(ctx, [(sx - 20, GY - 52), (sx - 12, GY - 52), (sx - 12, GY - 72), (sx - 20, GY - 72)],
              _col(P["brass"], P), lw=1)
        _ell(ctx, sx - 16, GY - 78, 3.5 + fl, 5, (1.0, 0.7, 0.3), 0.95)
        for i in range(3):
            x = sx + 8 + i * 10
            _line(ctx, x, GY - 46, x, GY - 66, (0.25, 0.18, 0.12), 2.2)
            _ell(ctx, x, GY - 68, 2, 2, (0.95, 0.4, 0.1), 0.9)
        for i in range(3):
            yy = GY - 74 - i * 22 - (t * 14) % 22
            _ell(ctx, sx + 16 + 6 * math.sin(t + i), yy, 5 + i * 3, 4 + i * 2, (0.85, 0.83, 0.8), 0.25 - i * 0.05)
        for tx in (sx - 104, sx + 104):
            _line(ctx, tx, GY, tx, GY - 66, _col(P["wood"], P), 6)
            _poly(ctx, [(tx - 7, GY - 64), (tx + 7, GY - 64), (tx + 5, GY - 72), (tx - 5, GY - 72)],
                  _col(P["brass"], P), lw=1)
            _ell(ctx, tx, GY - 80, 5 + 2 * fl, 8 + 3 * fl, (1.0, 0.7, 0.25), 0.95)
            _ell(ctx, tx, GY - 82, 2.5 + fl, 4, (1.0, 0.95, 0.7), 0.9)
            _ell(ctx, tx, GY + 4, 34, 7, (1.0, 0.65, 0.25), (0.28 if dim else 0.10) + 0.04 * fl)
        if dim:
            _ell(ctx, sx, GY - 30, 130 + 10 * fl, 80, (1.0, 0.6, 0.25), 0.10 + 0.05 * fl)
        _ell(ctx, sx, GY + 6, 120, 7, (0.05, 0.06, 0.05), P["sh_a"])


def _tree_shadow(ctx, P, sx, by, h):
    dx = (0.5 - P["sx"]) * h * P["shadow"] * 1.6
    _poly(ctx, [(sx - h * 0.06, by), (sx + h * 0.06, by), (sx + dx, by + h * 0.04)],
          (0.05, 0.07, 0.05), a=P["sh_a"], ol=False)


def _tree(ctx, P, sx, by, h, conifer, var, hv):
    sun_dir = 1 if P["sun_x"] > sx else -1
    bark = _col(P["bark"], P, hv)
    dark = _col(P["leaf_d"], P, hv)
    light = _col(P["leaf_l"], P, 1.1 * hv)
    shade_d = _col(P["leaf_d"], P, 0.6)
    s = h / 150.0
    _poly(ctx, [(sx - 3 * s, by), (sx + 3 * s, by), (sx + 2 * s, by - h * 0.45), (sx - 2 * s, by - h * 0.45)],
          bark, lw=1.2)
    _poly(ctx, [(sx - sun_dir * 3 * s, by), (sx - sun_dir * 0.5 * s, by), (sx - sun_dir * 0.5 * s, by - h * 0.45),
                (sx - sun_dir * 2 * s, by - h * 0.45)], _col(P["bark"], P, 0.6), ol=False)
    if conifer:
        tiers = 3 + (var == 1)
        for lvl in range(tiers):
            yb = by - h * (0.30 + 0.19 * lvl)
            yt = yb - h * 0.30
            w = h * (0.27 - 0.045 * lvl) * (1.0 if var != 2 else 0.85)
            _poly(ctx, [(sx - w, yb), (sx - w * 0.5, yb - 5), (sx, yb + 1), (sx + w * 0.5, yb - 5),
                        (sx + w, yb), (sx, yt)], dark)
            _poly(ctx, [(sx, yt + 3), (sx + sun_dir * w * 0.85, yb - 2), (sx + sun_dir * w * 0.2, yb - 2)],
                  light, ol=False)
            _poly(ctx, [(sx, yt + 3), (sx - sun_dir * w * 0.85, yb - 2), (sx, yb - 4)], shade_d, a=0.8, ol=False)
    else:
        cx, cy = sx, by - h * 0.65
        blobs = [(-0.3, 0.1, 0.3), (0.3, 0.08, 0.32), (0, 0, 0.42), (0.05, -0.28, 0.3)]
        if var == 2:
            blobs = [(-0.42, 0.22, 0.22), (0.4, 0.2, 0.26), (0, 0.05, 0.36), (0.0, -0.22, 0.26)]
        for ox, oy, r in blobs:
            x, y, rr = cx + ox * h, cy + oy * h, r * h
            _ell(ctx, x, y, rr, rr * 0.9, dark, ol=True)
            _ell(ctx, x + sun_dir * rr * 0.3, y - rr * 0.3, rr * 0.55, rr * 0.45, light, 0.65)


def _mid(ctx, P, t, cam):
    off = cam * PX_PER_M * DEPTH["mid"]
    g = cairo.LinearGradient(0, GY, 0, BH)
    g.add_color_stop_rgb(0, *_col(P["grass"], P, 1.1))
    g.add_color_stop_rgb(1, *_col(P["grass"], P, 0.55))
    ctx.rectangle(-20, GY, BW + 40, BH - GY + 20)
    ctx.set_source(g)
    ctx.fill()
    _cave(ctx, P, off, t)
    _rays(ctx, P, t)
    vis = []
    for wx, h, conifer, lby, var, hv in TREES:
        for sx in _copies(wx, off, m=h * 0.6):
            vis.append((sx, h, conifer, lby, var, hv))
    for sx, h, conifer, lby, var, hv in vis:
        _tree_shadow(ctx, P, sx, GY + lby, h)
    for sx, h, conifer, lby, var, hv in vis:
        _tree(ctx, P, sx, GY + lby, h, conifer, var, hv)
    fg = _mix(P["fog"], (1, 1, 1), 0.1)
    fg_g = cairo.LinearGradient(0, GY - 70, 0, GY + 50)
    fg_g.add_color_stop_rgba(0, *fg, 0.0)
    fg_g.add_color_stop_rgba(0.5, *fg, 0.30)
    fg_g.add_color_stop_rgba(1, *fg, 0.0)
    ctx.rectangle(-20, GY - 70, BW + 40, 120)
    ctx.set_source(fg_g)
    ctx.fill()


def _near(ctx, P, t, cam):
    off = cam * PX_PER_M * DEPTH["near"]
    gc = _col(P["grass"], P, 0.8)
    for wx, y, L, lean in GRASS:
        for sx in _copies(wx, off, m=20):
            _poly(ctx, [(sx - 3, y + 4), (sx + lean * L, y - L), (sx + 3, y + 4)], gc, lw=1)
    for wx, w, hh in NEAR_TRUNK:
        for sx in _copies(wx, off, m=80):
            if not (sx < 190 or sx > BW - 190):
                continue
            tc = _col(P["bark"], P, 0.85 * hh + 0.15)
            _poly(ctx, [(sx - w / 2, -20), (sx + w / 2, -20), (sx + w * 0.4, BH + 20), (sx - w * 0.4, BH + 20)],
                  tc, lw=2)
            for i in range(3):
                _ell(ctx, sx + (i - 1) * w * 0.8, 40 + i * 30, w * 0.8, 18, _col(P["leaf_d"], P), 0.9, ol=True)
    ctx.set_line_width(1.1)
    _setc(ctx, (0.78, 0.84, 0.88), 0.45)
    for x0, y0, L, sp in RAIN:
        y = (y0 + t * sp) % (BH * 1.2) - BH * 0.2
        x = (x0 - t * 60.0) % BW
        ctx.move_to(x, y)
        ctx.line_to(x - L * 0.2, y + L)
    ctx.stroke()


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ BC16 vào ctx khung W x H.
    layer: sky | far | mid | near | all; cam_x: độ lệch máy (m).
    tod: dawn | morning | noon | dusk | night."""
    P = _pal(tod)
    fns = {"sky": _sky, "far": _far, "mid": _mid, "near": _near}
    names = META["layers"] if layer == "all" else [layer]
    ctx.save()
    ctx.scale(W / BW, H / BH)
    for name in names:
        fn = fns.get(name)
        if fn is None:
            continue
        if name == "sky":
            fn(ctx, P, t)
        else:
            fn(ctx, P, t, cam_x)
    ctx.restore()
