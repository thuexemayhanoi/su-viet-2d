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
FLAG_RED = (0.718, 0.110, 0.110)     # mau_co K15 #B71C1C (không chữ)
FLAG_GOLD = (1.0, 0.757, 0.027)      # mau_vien K15 #FFC107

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

_R = random.Random(60)               # seed cố định, không dùng random toàn cục
CLOUDS = [(_R.random(), _R.uniform(0.03, 0.22), _R.uniform(0.07, 0.13)) for _ in range(7)]
FAR_HOUSES = [(_R.random(), _R.uniform(0.045, 0.07), _R.uniform(0.035, 0.055)) for _ in range(9)]
MID_TREES = [(_R.random(), _R.uniform(0.06, 0.09), "banyan" if _R.random() < 0.5 else "bamboo")
             for _ in range(6)]
REEDS = [(_R.random(), _R.uniform(0.02, 0.045)) for _ in range(28)]
PUDDLES = [(_R.random(), _R.uniform(0.92, 0.97), _R.uniform(0.03, 0.05)) for _ in range(6)]
RAIN = [(_R.random(), _R.random(), _R.uniform(0.6, 1.0), _R.uniform(0.025, 0.05)) for _ in range(160)]

P_FAR, P_MID, P_NEAR = 1.6, 1.2, 1.3   # chu kỳ lặp theo bề rộng W
HZ = 0.46
DIKE = 0.58
FIELD_TOP, FIELD_BOT = 0.62, 0.84
ROW_COLS = (14, 12, 10, 8)            # số ô mỗi hàng: hàng xa nhỏ hơn -> co phối cảnh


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
    """Gốc x (px) của các bản sao chu kỳ P nằm trong khung (đã lọc ngoài khung)."""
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
    """Bóng đổ dài theo góc mặt trời, hướng ngược nguồn sáng."""
    L = size * T["shadow"] * 0.8 * sdir
    w = size * 0.22
    a = 0.15 if tod == "night" else 0.38
    _poly(ctx, [(x - w, y), (x + w, y), (x + w + L, y + 0.03 * size), (x - w + L, y + 0.03 * size)],
          (0.04, 0.06, 0.05), S, ol=False, a=a)


def _tree(ctx, x, y, s, kind, tod, sdir, S):
    T = TOD[tod]
    _shadow(ctx, x, y, s, T, sdir, S, tod)
    if kind == "banyan":
        _seg(ctx, (x, y), (x + 0.03 * s, y - 0.8 * s), 0.16 * s, _lit((0.33, 0.24, 0.17), tod), ol=True)
        dark = _lit((0.16, 0.30, 0.16), tod)
        light = _lit((0.28, 0.48, 0.24), tod)
        for dx, dy, r in ((-0.35, -0.95, 0.42), (0.25, -1.05, 0.48), (0.0, -0.72, 0.38), (0.45, -0.65, 0.3)):
            _circ(ctx, x + dx * s, y + dy * s, r * s, dark, S)
        for dx, dy, r in ((-0.42, -1.05, 0.2), (0.15, -1.18, 0.22)):
            _circ(ctx, x + dx * s, y + dy * s, r * s, light, S, ol=False, a=0.85)
    else:  # tre: thân đốt và cụm lá dày
        g = _lit((0.30, 0.48, 0.22), tod)
        leaf = _lit((0.22, 0.40, 0.18), tod)
        for i in range(5):
            bx = x + (i - 2) * 0.1 * s
            top = y - (1.0 + 0.08 * ((i * 7) % 3)) * s
            _seg(ctx, (bx, y), (bx + 0.03 * s, top), 0.035 * s + 2, g, ol=True)
            for j in range(4):
                ty = top + (j * 0.11) * s
                side = 1 if j % 2 == 0 else -1
                _poly(ctx, [(bx + 0.03 * s, ty), (bx + side * 0.22 * s, ty - 0.06 * s),
                            (bx + 0.03 * s, ty + 0.05 * s)], leaf, S, ol=False)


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
    rg.add_color_stop_rgba(0, *T["sun"], 0.35)
    rg.add_color_stop_rgba(1, *T["sun"], 0.0)
    ctx.set_source(rg); ctx.arc(sx, sy, R, 0, TAU); ctx.fill()
    if T.get("moon"):
        _circ(ctx, sx, sy, 0.035 * H, T["sun"], S, ol=False, a=0.9)
    else:
        _circ(ctx, sx, sy, 0.03 * H, T["sun"], S, ol=False, a=0.35)
    cloud = _lit((0.28, 0.30, 0.34), tod)
    for fx, fy, fr in CLOUDS:
        cx = ((fx + t * 0.003) % 1.4 - 0.2) * W
        cy, r = fy * H, fr * H
        for dx, dy, k in ((0, 0, 1.0), (0.9, 0.15, 0.75), (-0.8, 0.2, 0.7), (0.3, -0.4, 0.6)):
            _circ(ctx, cx + dx * r, cy + dy * r, k * r, cloud, S, ol=False, a=0.92)


def _far(ctx, W, H, S, cam_x, tod):
    T = TOD[tod]
    P = P_FAR * W
    hz = HZ * H
    hill = _lit(_mix((0.30, 0.38, 0.34), T["bot"], 0.3), tod)
    wall = _lit((0.50, 0.42, 0.32), tod)
    roof = _lit((0.22, 0.18, 0.16), tod)
    bamboo = _lit((0.25, 0.40, 0.20), tod)
    for ox in _tiles(W, P, cam_x, PARALLAX["far"]):
        pts = [(ox, hz)]
        for i in range(41):
            x = i * P / 40
            y = hz - S * (38 + 22 * math.sin(x / P * TAU * 2 + 1.3) + 10 * math.sin(x / P * TAU * 7))
            pts.append((ox + x, y))
        pts.append((ox + P, hz))
        _poly(ctx, pts, hill, S)
        for fx, fw, fh in FAR_HOUSES:
            hx = ox + fx * P
            w, h = fw * W, fh * H
            by = hz - 4 * S
            _poly(ctx, [(hx - w / 2, by), (hx + w / 2, by), (hx + w / 2, by - h), (hx - w / 2, by - h)], wall, S)
            _poly(ctx, [(hx - w * 0.65, by - h), (hx + w * 0.65, by - h), (hx, by - h - 0.45 * h)], roof, S)
            _seg(ctx, (hx + w * 0.62, by), (hx + w * 0.62, by - 1.3 * h), 2.5 * S, bamboo)
            _seg(ctx, (hx - w * 0.62, by), (hx - w * 0.62, by - 1.1 * h), 2.5 * S, bamboo)
    haze = cairo.LinearGradient(0, hz - 0.12 * H, 0, hz + 0.02 * H)
    haze.add_color_stop_rgba(0, *T["bot"], 0.0)
    haze.add_color_stop_rgba(1, *T["bot"], 0.35)
    ctx.set_source(haze); ctx.rectangle(0, hz - 0.12 * H, W, 0.14 * H); ctx.fill()


def _mid(ctx, W, H, S, cam_x, tod):
    T = TOD[tod]
    P = P_MID * W
    dike_y = DIKE * H
    water = _lit(_mix(T["bot"], (0.20, 0.30, 0.22), 0.7), tod)
    rice = _lit((0.28, 0.46, 0.20), tod)
    rice_d = _lit((0.18, 0.32, 0.14), tod)
    earth = _lit((0.45, 0.36, 0.25), tod)
    sdir = -1 if T["sx"] > 0.5 else 1
    for ox in _tiles(W, P, cam_x, PARALLAX["mid"]):
        for row in range(4):
            t0 = (row / 4) ** 1.4
            t1 = ((row + 1) / 4) ** 1.4
            y0 = FIELD_TOP * H + (FIELD_BOT - FIELD_TOP) * H * t0
            y1 = FIELD_TOP * H + (FIELD_BOT - FIELD_TOP) * H * t1 - 3 * S
            n = ROW_COLS[row]
            pw = P / n                 # ô rộng dần về phía người xem, khớp chu kỳ P
            for i in range(n):
                x0 = ox + i * pw
                is_water = (i + row) % 3 == 0
                _poly(ctx, [(x0, y0), (x0 + pw, y0), (x0 + pw, y1), (x0, y1)],
                      water if is_water else rice, S)
                if is_water:
                    ym = (y0 + y1) / 2
                    _seg(ctx, (x0 + 0.2 * pw, ym), (x0 + 0.8 * pw, ym), 1.5 * S, T["bot"], a=0.45)
                else:
                    for k in range(3):
                        xx = x0 + (0.2 + 0.3 * k) * pw
                        _seg(ctx, (xx, y1 - 2 * S), (xx, y0 + (y1 - y0) * 0.3), 1.2 * S, rice_d)
        _poly(ctx, [(ox, dike_y), (ox + P, dike_y), (ox + P, dike_y + 0.05 * H), (ox, dike_y + 0.05 * H)], earth, S)
        _seg(ctx, (ox, dike_y + 1.5 * S), (ox + P, dike_y + 1.5 * S), 3 * S, _lit((0.58, 0.48, 0.34), tod))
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
        for fx, fy, fr in PUDDLES:          # vũng nước dẹt, không viền
            px, py = ox + fx * P, fy * H
            if 0 <= px <= W:
                rx = fr * W * 0.5
                ctx.save(); ctx.translate(px, py); ctx.scale(1.0, 0.28)
                _circ(ctx, 0, 0, rx, water, S, ol=False, a=0.95)
                ctx.restore()
                ph = (t * 0.7 + fx * 3) % 1.0
                _seg(ctx, (px - rx * 0.4, py - 1), (px + rx * 0.4 * (0.3 + ph), py - 1),
                     1.2 * S, _lit((0.75, 0.82, 0.88), tod), a=0.35 * (1 - ph))
        for fx, hf in REEDS:                 # lau sậy: nét đơn, không viền, ít hơn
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
                    _seg(ctx, (bx + 3 * S, 0.55 * H), (bx + 0.08 * W, 0.42 * H), 6 * S, wood, ol=True)
                    _seg(ctx, (bx + 4 * S, 0.45 * H), (bx - 0.06 * W, 0.36 * H), 5 * S, wood, ol=True)
                else:
                    _tree(ctx, bx, 0.92 * H, 0.32 * H, "bamboo", tod, sdir, S)
        # cọc đồng lầy đánh dấu ruộng (đạo cụ nền)
        for k in range(3):
            cx = ox + (0.22 + 0.27 * k) * W * 0.0 + (k * 0.33 + 0.1) * P
            if 0.16 * W < cx < 0.84 * W:
                _seg(ctx, (cx, 0.93 * H), (cx + 2 * S, 0.84 * H), 4 * S, wood, ol=True)
    fx0 = W * 0.93
    top = 0.10 * H
    _seg(ctx, (fx0, 0.92 * H), (fx0, top), 4 * S, _lit((0.35, 0.25, 0.15), tod), ol=True)
    w = math.sin(t * TAU * 0.5) * 6 * S
    _poly(ctx, [(fx0, top), (fx0 - 70 * S, top + w), (fx0 - 66 * S, top + 42 * S + w),
                (fx0, top + 44 * S)], _lit(FLAG_RED, tod), S)
    _seg(ctx, (fx0 - 2 * S, top + 2 * S), (fx0 - 2 * S, top + 42 * S), 2.5 * S, _lit(FLAG_GOLD, tod))
    _c(ctx, (0.85, 0.90, 0.95), 0.35)
    ctx.set_line_width(1.2 * S)
    for fx, fy, sp, fl in RAIN:
        x = ((fx + t * 0.03 * sp) % 1.0) * W
        y = ((fy + t * 0.9 * sp) % 1.0) * H
        L = fl * H
        ctx.move_to(x, y); ctx.line_to(x - 0.12 * L, y + L)
    ctx.stroke()


def _key_light(ctx, W, H, tod):
    """Ánh sáng chính từ phía mặt trời: lớp phủ tối dần về hướng đối diện."""
    T = TOD[tod]
    sx = T["sx"]
    if tod == "night":
        return
    g = cairo.LinearGradient(sx * W, 0, (1.0 - sx) * W if sx != 0.5 else W, 0)
    g.add_color_stop_rgba(0, *T["sun"], 0.10)
    g.add_color_stop_rgba(1, 0.05, 0.05, 0.08, 0.14)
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
