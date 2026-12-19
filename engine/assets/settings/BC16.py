# -*- coding: utf-8 -*-
"""Bối cảnh 'Động Khuất Lão' (BC16) - rừng núi, mưa, cắt giấy có thị sai.

Hệ tọa độ thiết kế 1280x720, co giãn theo W, H. Không đọc file, không mạng.
Ngẫu nhiên chỉ dùng random.Random(seed) cố định. Thời tiết: Mưa (luôn bật)."""
import math
import random
import cairo

META = {"id": "BC16", "ten": "Động Khuất Lão", "layers": ["sky", "far", "mid", "near"]}

BW, BH = 1280.0, 720.0
GY = 0.80 * BH
PER = 3000.0
CAVE_X = 1100.0
PX_PER_M = 10.0
DEPTH = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}
OUT = (0.10, 0.07, 0.05)

PAL = {
    "dawn": dict(top="4A5470", bot="D9A48A", glow="FFD7A8", cloud="F0C2A0", fog="D6A58E",
                 sx=0.12, sy=0.55, light=0.70, shadow=2.2, amb=(0.85, 0.65, 0.55), disc=0.30),
    "morning": dict(top="6F8FA6", bot="B9CBC0", glow="F5EFD0", cloud="E6ECEA", fog="C9D8D0",
                    sx=0.30, sy=0.25, light=0.90, shadow=1.4, amb=(0.92, 0.96, 0.92), disc=0.25),
    "noon": dict(top="5E7785", bot="A9B9B2", glow="FFF8E0", cloud="DDE3E0", fog="BFCBC6",
                 sx=0.50, sy=0.12, light=1.00, shadow=0.6, amb=(1.0, 1.0, 0.97), disc=0.25),
    "dusk": dict(top="3A3450", bot="C46F4E", glow="FF9F5A", cloud="B9836A", fog="9C6E6A",
                 sx=0.88, sy=0.50, light=0.65, shadow=2.6, amb=(0.92, 0.62, 0.52), disc=0.30),
    "night": dict(top="0F1A24", bot="25353F", glow="C8D6E8", cloud="2B3A44", fog="3A4B57",
                  sx=0.70, sy=0.18, light=0.30, shadow=1.0, amb=(0.45, 0.55, 0.72), disc=0.55),
}
COMMON = dict(far_col="5F7470", rock="7A7770", grass="4E6B3A", bark="4A3626",
              leaf_d="2F4A2E", leaf_l="6F9A4A", wood="6B4A2E", brass="A88A3A")

# ---- dữ liệu cố định (seed cố định)
_rnd = random.Random(1616)
TREES = []      # (wx, cao, loại 0=thông 1=lá rộng, lệch đáy, biến thể 0..2, sắc độ)
for _ in range(44):
    wx = _rnd.uniform(0, PER)
    if abs(wx - CAVE_X) < 200:
        continue
    TREES.append((wx, _rnd.uniform(110, 190), 1 if _rnd.random() < 0.45 else 0,
                  _rnd.uniform(0, 14), _rnd.randrange(3), _rnd.uniform(0.85, 1.15)))
FAR_TOPS = [(_rnd.uniform(0, PER), _rnd.uniform(28, 66)) for _ in range(90)]
GRASS = [(_rnd.uniform(0, PER), _rnd.uniform(0.91, 0.99) * BH, _rnd.uniform(10, 26),
          _rnd.uniform(-0.35, 0.35)) for _ in range(90)]
NEAR_TRUNK = [(_rnd.uniform(0, PER), _rnd.uniform(26, 44), _rnd.uniform(0.7, 1.0)) for _ in range(6)]
RAIN = [(_rnd.uniform(0, BW), _rnd.uniform(0, BH * 1.2), _rnd.uniform(14, 26),
         _rnd.uniform(520, 760)) for _ in range(120)]
CLOUDS = [(_rnd.uniform(0, BW), _rnd.uniform(0.02, 0.30) * BH, _rnd.uniform(160, 300),
           _rnd.uniform(0.7, 1.2)) for _ in range(8)]


# ---- tiện ích màu và hình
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
    P["sh_a"] = 0.18 if tod == "night" else 0.34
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
        _setc(ctx, OUT, 0.85)
        ctx.stroke()
    else:
        ctx.fill()


def _ell(ctx, x, y, rx, ry, c, a=1.0, ol=True):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.1), max(ry, 0.1))
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()
    _setc(ctx, c, a)
    if ol:
        ctx.fill_preserve()
        ctx.set_line_width(1.2)
        _setc(ctx, OUT, 0.8)
        ctx.stroke()
    else:
        ctx.fill()


def _seg_line(ctx, x1, y1, x2, y2, c, w, a=1.0):
    ctx.set_line_width(w)
    _setc(ctx, c, a)
    ctx.move_to(x1, y1)
    ctx.line_to(x2, y2)
    ctx.stroke()


def _copies(wx, off, m=160):
    s0 = (wx - off) % PER
    return [s for s in (s0 - PER, s0, s0 + PER) if -m < s < BW + m]


def _ridge(wx, base, amp, ph):
    k = 2 * math.pi / PER
    return base + amp * (0.6 * math.sin(3 * k * wx + ph) + 0.3 * math.sin(11 * k * wx + ph * 1.7)
                         + 0.1 * math.sin(41 * k * wx + ph * 0.4))


# ---- lớp trời và mây
def _sky(ctx, P, t):
    g = cairo.LinearGradient(0, 0, 0, BH * 0.85)
    g.add_color_stop_rgb(0, *P["top"])
    g.add_color_stop_rgb(1, *P["bot"])
    ctx.rectangle(0, 0, BW, BH)
    ctx.set_source(g)
    ctx.fill()
    sx, sy = P["sun_x"], P["sy"] * BH
    rg = cairo.RadialGradient(sx, sy, 2, sx, sy, 300)
    rg.add_color_stop_rgba(0, *P["glow"], 0.55)
    rg.add_color_stop_rgba(1, *P["glow"], 0.0)
    ctx.rectangle(0, 0, BW, BH)
    ctx.set_source(rg)
    ctx.fill()
    _ell(ctx, sx, sy, 34, 34, P["glow"], P["disc"], ol=False)
    for cx, cy, L, sc in CLOUDS:
        x = (cx + t * (6 + 10 * sc)) % (BW + L) - L / 2
        base = _col(P["cloud"], P, 0.72)
        lit = _mix(P["cloud"], P["glow"], 0.35)
        _ell(ctx, x, cy + L * 0.05, L * 0.5, L * 0.08 * sc, base, 0.95, ol=False)
        _ell(ctx, x, cy, L * 0.5, L * 0.12 * sc, P["cloud"], 0.95, ol=False)
        # mép mây phía nắng sáng hơn
        dirx = 1 if sx > x else -1
        _ell(ctx, x + dirx * L * 0.12, cy - L * 0.05, L * 0.22, L * 0.07 * sc, _col(lit, P, 1.05), 0.8, ol=False)


# ---- lớp xa: dãy núi trong sương
def _far(ctx, P, t, cam):
    off = cam * PX_PER_M * DEPTH["far"]
    ridges = ((300, 45, 0.7, 0.55), (345, 38, 2.1, 0.35))
    for i, (base, amp, ph, fogf) in enumerate(ridges):
        pts = [(sx, _ridge(sx + off, base, amp, ph)) for sx in range(-20, int(BW) + 40, 20)]
        pts += [(BW + 40, BH), (-20, BH)]
        _poly(ctx, pts, _mix(_col(P["far_col"], P), P["fog"], fogf), ol=False)
        if i == 0:
            tc = _mix(_col(P["leaf_d"], P, 0.9), P["fog"], 0.6)
            for wx, h in FAR_TOPS:
                for sx in _copies(wx, off, m=60):
                    y = _ridge(wx, base, amp, ph)
                    _poly(ctx, [(sx, y - h), (sx - h * 0.28, y + 4), (sx + h * 0.28, y + 4)], tc, ol=False)


# ---- động Khuất Lão: gò đá, vòm, thềm, đạo cụ
def _cave(ctx, P, off, t):
    sun_r = 1 if P["sun_x"] > BW * 0.5 else -1          # phía nắng để lộ mặt sáng
    for sx in _copies(CAVE_X, off, m=260):
        rock = _col(P["rock"], P)
        # bóng đổ của gò đá về phía đối diện nắng
        sh = [(sx - 240 * sun_r, GY + 22), (sx - 260, GY + 20), (sx + 260, GY + 20), (sx + 260 + 90 * sun_r, GY + 26)]
        _poly(ctx, sh, (0.05, 0.06, 0.05), a=P["sh_a"], ol=False)
        hill = [(sx - 260, GY + 20), (sx - 200, GY - 70), (sx - 120, GY - 150), (sx - 40, GY - 185),
                (sx + 40, GY - 180), (sx + 130, GY - 140), (sx + 210, GY - 60), (sx + 260, GY + 20)]
        _poly(ctx, hill, rock)
        # mặt sáng và mặt tối đổ khối
        lit_side = [(sx + 40 * sun_r, GY - 180), (sx + 130 * sun_r, GY - 140), (sx + 210 * sun_r, GY - 60),
                    (sx + 180 * sun_r, GY - 55), (sx + 60 * sun_r, GY - 160)]
        _poly(ctx, lit_side, _col(P["rock"], P, 1.2), ol=False)
        _poly(ctx, [(sx - 200 * sun_r, GY - 70), (sx - 120 * sun_r, GY - 150), (sx - 40 * sun_r, GY - 185),
                    (sx - 60 * sun_r, GY - 120), (sx - 150 * sun_r, GY - 60)], _col(P["rock"], P, 0.6), ol=False)
        for k in range(3):                          # vân đá nằm ngang
            y = GY - 60 - k * 42
            _seg_line(ctx, sx - 170, y, sx + 170, y + 4, _col(P["rock"], P, 0.55), 1.2, 0.5)
        for mx, my in ((sx - 230, GY - 30), (sx + 180, GY - 90), (sx + 60, GY - 165)):
            _ell(ctx, mx, my, 22, 9, _col(P["leaf_l"], P, 0.8), 0.85, ol=False)
        # thềm đá dẫn vào động
        _poly(ctx, [(sx - 40, GY + 6), (sx + 40, GY + 6), (sx + 30, GY - 6), (sx - 30, GY - 6)], _col(P["rock"], P, 1.05), lw=1)
        # mái đá nhô và vòm cửa
        _poly(ctx, [(sx - 92, GY - 80), (sx, GY - 170), (sx + 92, GY - 80), (sx + 70, GY - 84), (sx, GY - 150),
                    (sx - 70, GY - 84)], _col(P["rock"], P, 0.9), lw=1.6)
        ctx.move_to(sx - 70, GY)
        ctx.line_to(sx - 70, GY - 80)
        ctx.arc(sx, GY - 80, 70, math.pi, 2 * math.pi)
        ctx.line_to(sx + 70, GY)
        ctx.close_path()
        ig = cairo.RadialGradient(sx, GY - 30, 4, sx, GY - 30, 90)
        ig.add_color_stop_rgb(0, 0.04, 0.04, 0.05)
        ig.add_color_stop_rgb(1, 0.16, 0.16, 0.18)
        ctx.set_source(ig)
        ctx.fill_preserve()
        ctx.set_line_width(2)
        _setc(ctx, OUT)
        ctx.stroke()
        for i in range(5):                          # nhũ đá trên vòm
            x = sx - 58 + i * 29
            _poly(ctx, [(x - 6, GY - 150), (x + 6, GY - 150), (x, GY - 138 - (i % 2) * 8)], _col(P["rock"], P, 0.7), lw=1)
        # ánh lửa đuốc hắt vào cửa động
        fl = 0.5 + 0.5 * math.sin(t * 9.0 + sx * 0.01)
        tx = sx - 96
        if P["night"] or P["sh_a"] > 0.3 and P["light"] < 0.7:
            _ell(ctx, sx, GY - 30, 90 + 10 * fl, 60, (1.0, 0.6, 0.25), 0.10 + 0.06 * fl, ol=False)
        # đuốc gỗ
        _seg_line(ctx, tx, GY, tx, GY - 60, _col(P["wood"], P), 4)
        _poly(ctx, [(tx - 5, GY - 58), (tx + 5, GY - 58), (tx + 3, GY - 66), (tx - 3, GY - 66)], _col(P["brass"], P), lw=1)
        _ell(ctx, tx, GY - 72, 4 + 2 * fl, 7 + 3 * fl, (1.0, 0.7, 0.25), 0.95, ol=False)
        _ell(ctx, tx, GY - 74, 2 + fl, 3.5, (1.0, 0.95, 0.7), 0.9, ol=False)
        # bia đá và bàn thờ với lư hương, khói
        _poly(ctx, [(sx + 92, GY - 40), (sx + 138, GY - 40), (sx + 134, GY - 56), (sx + 96, GY - 56)], _col(P["rock"], P, 1.1), lw=1.2)
        _poly(ctx, [(sx + 96, GY - 40), (sx + 134, GY - 40), (sx + 136, GY), (sx + 94, GY)], _col(P["rock"], P, 0.8), lw=1.2)
        _poly(ctx, [(sx + 84, GY - 2), (sx + 146, GY - 2), (sx + 146, GY + 2), (sx + 84, GY + 2)], _col(P["brass"], P, 0.9), lw=1)
        _poly(ctx, [(sx + 108, GY - 62), (sx + 122, GY - 62), (sx + 120, GY - 72), (sx + 110, GY - 72)], _col(P["brass"], P, 0.9), lw=1)
        _ell(ctx, sx + 115, GY - 76, 9, 4, _col(P["brass"], P, 1.1), 1, ol=True)  # miệng lư
        for i in range(3):                          # khói hương bay lên
            yy = GY - 84 - i * 18 - (t * 14) % 18
            _ell(ctx, sx + 115 + 6 * math.sin(t + i), yy, 5 + i * 3, 4 + i * 2, (0.82, 0.8, 0.78), 0.32 - i * 0.07, ol=False)
        _ell(ctx, sx + 115, GY - 79, 2.5, 2.5, (0.95, 0.45, 0.15), 0.9, ol=False)
        _ell(ctx, sx + 126, GY - 36, 3.5, 2, (0.95, 0.85, 0.5), 0.9, ol=False)  # chén quả
        _ell(ctx, sx + 104, GY - 36, 3.5, 2, (0.95, 0.85, 0.5), 0.9, ol=False)
        # bóng đổ của đạo cụ
        _ell(ctx, sx + 115, GY + 2, 40, 4, (0.05, 0.06, 0.05), P["sh_a"], ol=False)


def _tree_shadow(ctx, P, sx, by, h):
    dx = (0.5 - P["sx"]) * h * P["shadow"] * 1.6
    _poly(ctx, [(sx - h * 0.06, by), (sx + h * 0.06, by), (sx + dx, by + h * 0.04)], (0.05, 0.07, 0.05),
          a=P["sh_a"], ol=False)
    _ell(ctx, sx + dx * 0.6, by + h * 0.01, abs(dx) * 0.45 + h * 0.08, h * 0.03,
         (0.05, 0.07, 0.05), P["sh_a"], ol=False)


def _tree(ctx, P, sx, by, h, kind, var, hv):
    s = h / 150.0
    sun_dir = 1 if P["sun_x"] > sx else -1
    bark = _col(P["bark"], P, hv)
    _poly(ctx, [(sx - 3 * s, by), (sx + 3 * s, by), (sx + 2 * s, by - h * 0.45), (sx - 2 * s, by - h * 0.45)], bark, lw=1.2)
    dark = _col(P["leaf_d"], P, hv)
    light = _col(P["leaf_l"], P, 1.1 * hv)
    if kind == 0:                                   # thông: 3 hoặc 4 tầng, khác nhau theo biến thể
        tiers = 3 + (var == 1)
        for lvl in range(tiers):
            yb = by - h * (0.30 + 0.20 * lvl)
            yt = yb - h * 0.30
            w = h * (0.27 - 0.045 * lvl) * (1.0 if var != 2 else 0.85)
            _poly(ctx, [(sx - w, yb), (sx + w, yb), (sx, yt)], dark)
            _poly(ctx, [(sx, yt + 3), (sx + sun_dir * w * 0.85, yb - 2), (sx + sun_dir * w * 0.2, yb - 2)], light, ol=False)
            _seg_line(ctx, sx - w * 0.6, yb - h * 0.05, sx + w * 0.6, yb - h * 0.05, _col(P["leaf_d"], P, 0.6), 1, 0.6)
    else:                                           # lá rộng: cụm tán, số cụm theo biến thể
        cx, cy = sx, by - h * 0.65
        blobs = [(0, 0, 0.42), (-0.3, 0.1, 0.3), (0.3, 0.08, 0.32), (0.05, -0.28, 0.3)]
        if var == 1:
            blobs += [(-0.18, -0.18, 0.22), (0.36, -0.12, 0.2)]
        for ox, oy, r in blobs:
            x, y, rr = cx + ox * h, cy + oy * h, r * h
            _ell(ctx, x, y, rr, rr * 0.9, dark)
            _ell(ctx, x + sun_dir * rr * 0.35, y - rr * 0.35, rr * 0.55, rr * 0.45, light, 0.55, ol=False)


def _mid(ctx, P, t, cam):
    off = cam * PX_PER_M * DEPTH["mid"]
    g = cairo.LinearGradient(0, GY, 0, BH)
    g.add_color_stop_rgb(0, *_col(P["grass"], P, 1.1))
    g.add_color_stop_rgb(1, *_col(P["grass"], P, 0.55))
    ctx.rectangle(-20, GY, BW + 40, BH - GY + 20)
    ctx.set_source(g)
    ctx.fill()
    _cave(ctx, P, off, t)
    for wx, h, kind, lby, var, hv in TREES:
        for sx in _copies(wx, off):
            _tree_shadow(ctx, P, sx, GY + lby, h)
    for wx, h, kind, lby, var, hv in TREES:
        for sx in _copies(wx, off):
            _tree(ctx, P, sx, GY + lby, h, kind, var, hv)
    fg = _mix(P["fog"], (1, 1, 1), 0.1)
    fg_g = cairo.LinearGradient(0, GY - 70, 0, GY + 50)
    fg_g.add_color_stop_rgba(0, *fg, 0.0)
    fg_g.add_color_stop_rgba(0.5, *fg, 0.32)
    fg_g.add_color_stop_rgba(1, *fg, 0.0)
    ctx.rectangle(-20, GY - 70, BW + 40, 120)
    ctx.set_source(fg_g)
    ctx.fill()


# ---- lớp gần: thân cây hai bên, cỏ đáy, mưa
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
            _poly(ctx, [(sx - w / 2, -20), (sx + w / 2, -20), (sx + w * 0.4, BH + 20), (sx - w * 0.4, BH + 20)], tc, lw=2)
            _seg_line(ctx, sx - w * 0.15, 0, sx - w * 0.1, BH * 0.8, _col(P["bark"], P, 0.6), 2)
            for i in range(5):
                _ell(ctx, sx + (i - 2) * w * 0.7, 40 + i * 22, w * 0.8, 18, _col(P["leaf_d"], P, 1.0), 0.9)
    ctx.set_line_width(1.1)
    _setc(ctx, (0.78, 0.84, 0.88), 0.45)
    for x0, y0, L, sp in RAIN:
        y = (y0 + t * sp) % (BH * 1.2) - BH * 0.2
        x = (x0 - t * 60.0) % BW
        ctx.move_to(x, y)
        ctx.line_to(x - L * 0.2, y + L)
    ctx.stroke()


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC16 vào ctx khung W x H.
    layer: sky | far | mid | near | all; cam_x: độ lệch máy (m) -> thị sai far 5%, mid 25%, near 100%.
    tod: dawn | morning | noon | dusk | night (đổi màu trời, vị trí nắng, độ dài bóng)."""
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
