# -*- coding: utf-8 -*-
"""BC60 – Đồng lầy Tốt Động – Chúc Động (preset marsh_field, trời mưa).
Bối cảnh cắt giấy 2D, 4 lớp sky/far/mid/near, thị sai theo cam_x (m).
Chỉ dùng math, random.Random(seed) cố định và pycairo. Không đọc file, không mạng.
Lớp near chừa vùng giữa 40–90% chiều cao (x 16%–84%) cho nhân vật."""
import math
import random
import cairo

META = {"id": "BC60", "ten": "Đồng lầy Tốt Động – Chúc Động",
        "layers": ["sky", "far", "mid", "near"]}

TAU = math.tau
PX_PER_M = 10.0
PARALLAX = {"far": 0.05, "mid": 0.25, "near": 1.0}
OUTLINE = (0.10, 0.07, 0.05)
GREY = (0.40, 0.42, 0.44)
RAIN_AMT = 0.45
FLAG_RED = (0.718, 0.110, 0.110)
FLAG_GOLD = (1.0, 0.757, 0.027)

TOD = {
    "dawn":    dict(top=(0.42, 0.44, 0.56), bot=(0.92, 0.66, 0.48), sun=(1.0, 0.72, 0.45),
                    sx=0.12, sy=0.40, amb=0.85, shadow=1.7),
    "morning": dict(top=(0.55, 0.68, 0.80), bot=(0.82, 0.88, 0.90), sun=(1.0, 0.93, 0.78),
                    sx=0.28, sy=0.22, amb=1.0, shadow=1.3),
    "noon":    dict(top=(0.48, 0.60, 0.74), bot=(0.78, 0.84, 0.88), sun=(1.0, 0.97, 0.88),
                    sx=0.50, sy=0.06, amb=1.05, shadow=0.35),
    "dusk":    dict(top=(0.30, 0.28, 0.42), bot=(0.90, 0.52, 0.36), sun=(1.0, 0.55, 0.30),
                    sx=0.88, sy=0.42, amb=0.80, shadow=1.9),
    "night":   dict(top=(0.03, 0.04, 0.09), bot=(0.10, 0.13, 0.22), sun=(0.80, 0.85, 0.95),
                    sx=0.72, sy=0.16, amb=0.42, shadow=0.5, moon=True),
}

_R = random.Random(60)
CLOUDS = [(_R.random(), _R.uniform(0.03, 0.22), _R.uniform(0.07, 0.13)) for _ in range(7)]
FAR_HOUSES = [((i + 0.5) / 7 + _R.uniform(-0.025, 0.025), _R.uniform(0.05, 0.065), _R.uniform(0.03, 0.045))
              for i in range(7)]
MID_TREES = [((i + 0.5) / 6 + _R.uniform(-0.03, 0.03), _R.uniform(0.08, 0.11),
              "banyan" if i % 2 == 0 else "bamboo") for i in range(6)]
REEDS = [(_R.random(), _R.uniform(0.02, 0.045)) for _ in range(28)]
PUDDLES = [(_R.random(), _R.uniform(0.92, 0.97), _R.uniform(0.03, 0.05)) for _ in range(6)]
RAIN = [(_R.random(), _R.random(), _R.uniform(0.6, 1.0), _R.uniform(0.025, 0.05)) for _ in range(160)]

P_FAR, P_MID, P_NEAR = 1.6, 1.2, 1.3
HZ = 0.46
DIKE = 0.58
FIELD_TOP, FIELD_BOT = 0.62, 0.84
ROW_COLS = (14, 12, 10, 8)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _clamp(v):
    return max(0.0, min(1.0, v))


def _lit(c, tod):
    a = TOD[tod]["amb"]
    r, g, b = c
    if tod == "night":
        r, g, b = r * 0.7, g * 0.8, b * 1.15
    return (_clamp(r * a), _clamp(g * a), _clamp(b * a))


def _sh(c, k):
    return (_clamp(c[0] * k), _clamp(c[1] * k), _clamp(c[2] * k))


def _poly(ctx, pts, col, S=1.0, ol=True, a=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _c(ctx, col, a)
    if ol:
        ctx.fill_preserve(); ctx.set_line_width(1.6 * S); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _circ(ctx, x, y, r, col, S=1.0, ol=True, a=1.0):
    ctx.arc(x, y, max(0.5, r), 0, TAU)
    _c(ctx, col, a)
    if ol:
        ctx.fill_preserve(); ctx.set_line_width(1.6 * S); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _seg(ctx, p, q, w, col, a=1.0, ol=False):
    ctx.set_line_cap(1)
    if ol:
        ctx.set_line_width(w + 2.5); _c(ctx, OUTLINE); ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()
    ctx.set_line_width(w); _c(ctx, col, a); ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()


def _tiles(W, P, cam_x, factor):
    shift = (-cam_x * PX_PER_M * factor) % P
    out = []
    k = -2
    while True:
        ox = k * P + shift
        if ox > W:
            break
        if ox + P > 0:
            out.append(ox)
        k += 1
    return out


def _shadow(ctx, x, y, size, T, sdir, S, tod):
    L = size * T["shadow"] * 0.9 * sdir
    w = size * 0.24
    a = 0.14 if tod == "night" else 0.42
    _poly(ctx, [(x - w, y), (x + w, y), (x + w + L, y + 0.035 * size), (x - w + L, y + 0.035 * size)],
          (0.04, 0.06, 0.05), S, ol=False, a=a)


def _tree(ctx, x, y, s, kind, tod, sdir, S):
    T = TOD[tod]
    _shadow(ctx, x, y, s, T, sdir, S, tod)
    lx = -sdir                           # phía có nguồn sáng
    if kind == "banyan":
        tr = _lit((0.33, 0.24, 0.17), tod)
        _seg(ctx, (x, y), (x + 0.03 * s, y - 0.8 * s), 0.16 * s, tr, ol=True)
        _seg(ctx, (x + lx * 0.04 * s, y), (x + lx * 0.04 * s + 0.03 * s, y - 0.75 * s), 0.05 * s,
             _sh(tr, 1.35))
        for rx in (-0.2, 0.22):          # rễ phụ
            _seg(ctx, (x + rx * s, y - 0.55 * s), (x + rx * 1.15 * s, y), 0.03 * s + 1, tr, ol=True)
        dark = _lit((0.13, 0.26, 0.14), tod)
        mid = _lit((0.20, 0.38, 0.19), tod)
        light = _lit((0.34, 0.54, 0.27), tod)
        blobs = ((-0.35, -0.95, 0.42), (0.25, -1.05, 0.48), (0.0, -0.72, 0.38), (0.45, -0.65, 0.3))
        for dx, dy, r in blobs:
            _circ(ctx, x + dx * s, y + dy * s, r * s, dark, S)
        for dx, dy, r in blobs:          # mảng trung gian lệch về phía sáng
            _circ(ctx, x + (dx + lx * 0.07) * s, y + (dy - 0.04) * s, r * 0.78 * s, mid, S, ol=False)
        for dx, dy, r in ((-0.42, -1.05, 0.2), (0.15, -1.18, 0.22), (0.38, -0.8, 0.12)):
            _circ(ctx, x + (dx + lx * 0.1) * s, y + dy * s, r * s, light, S, ol=False, a=0.9)
    else:
        g = _lit((0.30, 0.48, 0.22), tod)
        gl = _sh(g, 1.3)
        leaf = _lit((0.22, 0.40, 0.18), tod)
        leafd = _sh(leaf, 0.7)
        for i in range(5):
            bx = x + (i - 2) * 0.1 * s
            top = y - (1.0 + 0.08 * ((i * 7) % 3)) * s
            _seg(ctx, (bx, y), (bx + 0.03 * s, top), 0.035 * s + 2, g, ol=True)
            _seg(ctx, (bx + lx, y), (bx + lx + 0.03 * s, top), 1.2 * S, gl)
            for j in range(4):
                ty = top + (j * 0.11) * s
                side = 1 if j % 2 == 0 else -1
                col = leaf if side == lx else leafd
                _poly(ctx, [(bx + 0.03 * s, ty), (bx + side * 0.24 * s, ty - 0.07 * s),
                            (bx + 0.03 * s, ty + 0.05 * s)], col, S, ol=False)


def _sky(ctx, W, H, t, tod, S):
    T = TOD[tod]
    top = _lit(_mix(T["top"], GREY, RAIN_AMT), tod)
    bot = _lit(_mix(T["bot"], GREY, RAIN_AMT), tod)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *top)
    g.add_color_stop_rgb(1, *bot)
    ctx.set_source(g); ctx.paint()
    sx, sy, R = T["sx"] * W, T["sy"] * H, 0.22 * H
    rg = cairo.RadialGradient(sx, sy, 0, sx, sy, R)
    rg.add_color_stop_rgba(0, *T["sun"], 0.3)
    rg.add_color_stop_rgba(1, *T["sun"], 0.0)
    ctx.set_source(rg); ctx.arc(sx, sy, R, 0, TAU); ctx.fill()
    if T.get("moon"):
        _circ(ctx, sx, sy, 0.035 * H, T["sun"], S, ol=False, a=0.9)
    else:
        _circ(ctx, sx, sy, 0.03 * H, T["sun"], S, ol=False, a=0.35)
    cloud = _lit((0.28, 0.30, 0.34), tod)
    cl_hi = _lit((0.40, 0.42, 0.47), tod)
    lx = -1 if T["sx"] > 0.5 else 1
    for fx, fy, fr in CLOUDS:
        cx = ((fx + t * 0.003) % 1.4 - 0.2) * W
        cy, r = fy * H, fr * H
        for dx, dy, k in ((0, 0, 1.0), (0.9, 0.15, 0.75), (-0.8, 0.2, 0.7), (0.3, -0.4, 0.6)):
            _circ(ctx, cx + dx * r, cy + dy * r, k * r, cloud, S, ol=False, a=0.92)
        _circ(ctx, cx - lx * 0.2 * r, cy - 0.45 * r, 0.4 * r, cl_hi, S, ol=False, a=0.35)


def _stilt_house(ctx, hx, by, w, h, wall, roof, S, lx):
    post = _sh(wall, 0.6)
    fl = h * 0.45
    for dx in (-0.4, 0.0, 0.4):
        _seg(ctx, (hx + dx * w, by), (hx + dx * w, by - fl), 2 * S, post)
    y0 = by - fl
    _poly(ctx, [(hx - w / 2, y0), (hx + w / 2, y0), (hx + w / 2, y0 - h), (hx - w / 2, y0 - h)], wall, S)
    sx = hx + (w / 4 if lx < 0 else -w / 4)       # nửa tối đổ khối
    _poly(ctx, [(sx - w / 4, y0), (sx + w / 4, y0), (sx + w / 4, y0 - h), (sx - w / 4, y0 - h)],
          _sh(wall, 0.8), S, ol=False, a=0.5)
    _poly(ctx, [(hx - w * 0.2, y0), (hx + w * 0.1, y0), (hx + w * 0.1, y0 - h * 0.6), (hx - w * 0.2, y0 - h * 0.6)],
          (0.12, 0.09, 0.07), S, ol=False)
    _poly(ctx, [(hx - w * 0.7, y0 - h + 2 * S), (hx + w * 0.7, y0 - h + 2 * S),
                (hx + w * 0.38, y0 - h * 1.55), (hx - w * 0.38, y0 - h * 1.55)], roof, S)
    _seg(ctx, (hx - w * 0.38, y0 - h * 1.55), (hx + w * 0.38, y0 - h * 1.55), 2.5 * S, _sh(roof, 1.4))
    _seg(ctx, (hx + w * 0.3, by), (hx + w * 0.15, y0), 1.5 * S, post)   # thang


def _far(ctx, W, H, S, cam_x, tod):
    T = TOD[tod]
    P = P_FAR * W
    hz = HZ * H
    hill = _lit(_mix((0.30, 0.38, 0.34), T["bot"], 0.3), tod)
    hill2 = _lit(_mix((0.22, 0.32, 0.28), T["bot"], 0.2), tod)
    wall = _lit((0.52, 0.42, 0.30), tod)
    roof = _lit((0.40, 0.32, 0.18), tod)       # mái tranh
    lx = -1 if T["sx"] > 0.5 else 1
    for ox in _tiles(W, P, cam_x, PARALLAX["far"]):
        for amp, col, ph in ((1.0, hill2, 0.0), (0.7, hill, 1.3)):
            pts = [(ox, hz)]
            for i in range(41):
                x = i * P / 40
                y = hz - S * amp * (38 + 22 * math.sin(x / P * TAU * 2 + 1.3 + ph) + 10 * math.sin(x / P * TAU * 7))
                pts.append((ox + x, y))
            pts.append((ox + P, hz))
            _poly(ctx, pts, col, S)
        for fx, fw, fh in FAR_HOUSES:
            w, h = fw * W, fh * H
            _stilt_house(ctx, ox + fx * P, hz - 3 * S, w, h, wall, roof, S, lx)
    haze = cairo.LinearGradient(0, hz - 0.12 * H, 0, hz + 0.02 * H)
    haze.add_color_stop_rgba(0, *T["bot"], 0.0)
    haze.add_color_stop_rgba(1, *T["bot"], 0.32)
    ctx.set_source(haze); ctx.rectangle(0, hz - 0.12 * H, W, 0.14 * H); ctx.fill()


def _mid(ctx, W, H, S, cam_x, tod):
    T = TOD[tod]
    P = P_MID * W
    dike_y = DIKE * H
    sky_r = _lit(_mix(T["bot"], GREY, RAIN_AMT), tod)
    water = _mix(_lit((0.20, 0.30, 0.22), tod), sky_r, 0.55)
    rices = [_lit((0.28, 0.46, 0.20), tod), _lit((0.32, 0.50, 0.22), tod), _lit((0.24, 0.42, 0.19), tod)]
    rice_d = _lit((0.16, 0.30, 0.13), tod)
    bund = _lit((0.40, 0.32, 0.22), tod)
    earth = _lit((0.45, 0.36, 0.25), tod)
    wood = _lit((0.36, 0.27, 0.18), tod)
    sdir = -1 if T["sx"] > 0.5 else 1
    for ox in _tiles(W, P, cam_x, PARALLAX["mid"]):
        for row in range(4):
            t0 = (row / 4) ** 1.4
            t1 = ((row + 1) / 4) ** 1.4
            y0 = FIELD_TOP * H + (FIELD_BOT - FIELD_TOP) * H * t0
            y1 = FIELD_TOP * H + (FIELD_BOT - FIELD_TOP) * H * t1 - 3 * S
            n = ROW_COLS[row]
            pw = P / n
            ctx.rectangle(ox, y0, P, y1 - y0); _c(ctx, water); ctx.fill()
            ctx.new_path()
            for i in range(n):                    # ô lúa: fill không viền, gộp path
                if (i + row) % 3 == 0:
                    continue
                x0 = ox + i * pw
                _c(ctx, rices[(i * 7 + row * 3) % 3])
                ctx.rectangle(x0 + 1.5 * S, y0 + 2 * S, pw - 3 * S, y1 - y0 - 3 * S); ctx.fill()
            _c(ctx, rice_d)                       # hàng mạ cấy
            ctx.set_line_width(1.2 * S)
            for i in range(n):
                if (i + row) % 3 == 0:
                    continue
                x0 = ox + i * pw
                for k in range(4):
                    xx = x0 + (0.15 + 0.23 * k) * pw
                    ctx.move_to(xx, y1 - 2 * S); ctx.line_to(xx - 2 * S, y0 + (y1 - y0) * 0.35)
            ctx.stroke()
            _c(ctx, T["bot"], 0.4)                # vệt phản chiếu trên nước
            ctx.set_line_width(1.5 * S)
            for i in range(n):
                if (i + row) % 3 == 0:
                    ym = (y0 + y1) / 2
                    ctx.move_to(ox + i * pw + 0.2 * pw, ym); ctx.line_to(ox + i * pw + 0.8 * pw, ym)
            ctx.stroke()
            _c(ctx, bund)                          # bờ thửa
            ctx.set_line_width(3 * S)
            ctx.move_to(ox, y1 + 1 * S); ctx.line_to(ox + P, y1 + 1 * S)
            for i in range(0, n + 1, 3):
                ctx.move_to(ox + i * pw, y0); ctx.line_to(ox + i * pw, y1)
            ctx.stroke()
        _poly(ctx, [(ox, dike_y), (ox + P, dike_y), (ox + P, dike_y + 0.05 * H), (ox, dike_y + 0.05 * H)], earth, S)
        _seg(ctx, (ox, dike_y + 1.5 * S), (ox + P, dike_y + 1.5 * S), 3 * S, _lit((0.58, 0.48, 0.34), tod))
        # hàng rào cọc tre + dây buộc trên đê
        for k in range(14):
            fx = ox + (0.02 + 0.07 * k) * P
            _seg(ctx, (fx, dike_y + 0.02 * H), (fx, dike_y - 0.035 * H), 3 * S, wood, ol=True)
        _seg(ctx, (ox, dike_y - 0.015 * H), (ox + P, dike_y - 0.015 * H), 1.8 * S, _sh(wood, 0.8))
        # cọc chông nghiêng (đạo cụ chiến trường)
        for k in range(5):
            sx0 = ox + (0.43 + 0.012 * k) * P
            _seg(ctx, (sx0, dike_y + 0.03 * H), (sx0 + (k - 2) * 4 * S, dike_y - 0.05 * H), 3 * S,
                 _sh(wood, 1.15), ol=True)
        # đống rơm
        hx, hy = ox + 0.8 * P, dike_y + 0.03 * H
        _shadow(ctx, hx, hy, 0.07 * H, T, sdir, S, tod)
        straw = _lit((0.75, 0.62, 0.32), tod)
        _poly(ctx, [(hx - 0.04 * H, hy), (hx + 0.04 * H, hy), (hx + 0.02 * H, hy - 0.07 * H),
                    (hx - 0.02 * H, hy - 0.07 * H)], straw, S)
        _poly(ctx, [(hx - sdir * 0.01 * H, hy), (hx + sdir * 0.04 * H, hy), (hx + sdir * 0.02 * H, hy - 0.07 * H),
                    (hx, hy - 0.07 * H)], _sh(straw, 0.78), S, ol=False, a=0.6)
        for fx, sz, kind in MID_TREES:
            _tree(ctx, ox + fx * P, dike_y + 0.02 * H, sz * H, kind, tod, sdir, S)


def _near(ctx, W, H, S, t, cam_x, tod):
    T = TOD[tod]
    P = P_NEAR * W
    sdir = -1 if T["sx"] > 0.5 else 1
    mud = _lit((0.30, 0.24, 0.18), tod)
    water = _lit(_mix(T["bot"], (0.25, 0.30, 0.28), 0.5), tod)
    reed = _lit((0.26, 0.40, 0.18), tod)
    wood = _lit((0.36, 0.27, 0.18), tod)
    _poly(ctx, [(0, 0.92 * H), (W, 0.92 * H), (W, H), (0, H)], mud, S, ol=False)
    for ox in _tiles(W, P, cam_x, PARALLAX["near"]):
        for fx, fy, fr in PUDDLES:
            px, py = ox + fx * P, fy * H
            if 0 <= px <= W:
                rx = fr * W * 0.5
                ctx.save(); ctx.translate(px, py); ctx.scale(1.0, 0.28)
                _circ(ctx, 0, 0, rx, water, S, ol=False, a=0.95)
                ctx.restore()
                ph = (t * 0.7 + fx * 3) % 1.0
                _seg(ctx, (px - rx * 0.4, py - 1), (px + rx * 0.4 * (0.3 + ph), py - 1),
                     1.2 * S, _lit((0.75, 0.82, 0.88), tod), a=0.35 * (1 - ph))
        for fx, hf in REEDS:
            rx = ox + fx * P
            if -20 < rx < W + 20:
                h = hf * H
                for j in (-1, 1):
                    _seg(ctx, (rx + j * 4 * S, 0.99 * H), (rx + j * 6 * S + 3 * S, 0.99 * H - h), 2.5 * S, reed)
        for fx, kind in ((0.03, "dead"), (0.97, "bamboo")):
            bx = ox + fx * P
            if 0 <= bx <= W and not (0.16 * W < bx < 0.84 * W):
                if kind == "dead":
                    _shadow(ctx, bx, 0.92 * H, 0.45 * H, T, sdir, S, tod)
                    _seg(ctx, (bx, 0.93 * H), (bx + 6 * S, 0.30 * H), 12 * S, wood, ol=True)
                    _seg(ctx, (bx - sdir * 3 * S, 0.93 * H), (bx + 3 * S - sdir * 3 * S, 0.32 * H), 3 * S, _sh(wood, 1.4))
                    _seg(ctx, (bx + 3 * S, 0.55 * H), (bx + 0.08 * W, 0.42 * H), 6 * S, wood, ol=True)
                    _seg(ctx, (bx + 4 * S, 0.45 * H), (bx - 0.06 * W, 0.36 * H), 5 * S, wood, ol=True)
                else:
                    _tree(ctx, bx, 0.92 * H, 0.32 * H, "bamboo", tod, sdir, S)
        for k in range(3):                  # cọc đồng lầy
            cx = ox + (k * 0.33 + 0.1) * P
            if 0.16 * W < cx < 0.84 * W:
                _seg(ctx, (cx, 0.95 * H), (cx + 2 * S, 0.88 * H), 4 * S, wood, ol=True)
    fx0 = W * 0.93
    top = 0.10 * H
    _seg(ctx, (fx0, 0.92 * H), (fx0, top), 4 * S, _lit((0.35, 0.25, 0.15), tod), ol=True)
    w = math.sin(t * TAU * 0.5) * 6 * S
    fl = _lit(FLAG_RED, tod)
    _poly(ctx, [(fx0, top), (fx0 - 70 * S, top + w), (fx0 - 66 * S, top + 42 * S + w),
                (fx0, top + 44 * S)], fl, S)
    _poly(ctx, [(fx0, top + 22 * S), (fx0 - 68 * S, top + 21 * S + w), (fx0 - 66 * S, top + 42 * S + w),
                (fx0, top + 44 * S)], _sh(fl, 0.8), S, ol=False, a=0.5)
    _seg(ctx, (fx0 - 2 * S, top + 2 * S), (fx0 - 2 * S, top + 42 * S), 2.5 * S, _lit(FLAG_GOLD, tod))
    _c(ctx, (0.85, 0.90, 0.95), 0.35)
    ctx.set_line_width(1.2 * S)
    for fx, fy, sp, fl_ in RAIN:
        x = ((fx + t * 0.03 * sp) % 1.0) * W
        y = ((fy + t * 0.9 * sp) % 1.0) * H
        L = fl_ * H
        ctx.move_to(x, y); ctx.line_to(x - 0.12 * L, y + L)
    ctx.stroke()


def _key_light(ctx, W, H, tod):
    T = TOD[tod]
    if tod == "night":
        return
    sx = T["sx"]
    x0, x1 = (0.0, W) if sx < 0.5 else (W, 0.0)
    if abs(sx - 0.5) < 0.01:
        x0, x1 = 0.0, W
    g = cairo.LinearGradient(x0, 0, x1, 0)
    g.add_color_stop_rgba(0, *T["sun"], 0.08)
    g.add_color_stop_rgba(0.6, 0.0, 0.0, 0.0, 0.0)
    g.add_color_stop_rgba(1, 0.05, 0.05, 0.10, 0.20)
    ctx.set_source(g); ctx.rectangle(0, 0.46 * H, W, 0.54 * H); ctx.fill()


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC60. W,H: khung pixel; t: thời gian (giây); cam_x: lệch máy (m)."""
    if tod not in TOD:
        tod = "morning"
    S = H / 720.0
    ctx.save()
    ctx.set_line_join(1)
    if layer in ("sky", "all"):
        _sky(ctx, W, H, t, tod, S)
    if layer in ("far", "all"):
        _far(ctx, W, H, S, cam_x, tod)
    if layer in ("mid", "all"):
        _mid(ctx, W, H, S, cam_x, tod)
        if layer == "all":
            _key_light(ctx, W, H, tod)
    if layer in ("near", "all"):
        _near(ctx, W, H, S, t, cam_x, tod)
    ctx.restore()
