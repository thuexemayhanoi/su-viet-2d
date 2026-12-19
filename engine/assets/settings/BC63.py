# -*- coding: utf-8 -*-
"""BC63 – Ải Chi Lăng, núi Mã Yên (phim P44), thời tiết sương.
Cắt giấy 2D bằng cairo. Chỉ dùng math, random.Random cố định, cairo và helper của engine.rig."""
import math
import random
import cairo
from engine.rig import _poly, _seg, _circle, OUTLINE, hex2rgb

META = {"id": "BC63", "ten": "Ải Chi Lăng – núi Mã Yên",
        "layers": ["sky", "far", "mid", "near"],
        "preset": "mountain_pass", "phim": "P44", "gio_thoi_tiet": "Sương",
        "parallax": "vách núi, lầy"}

KIT = {"mau_co": "#B71C1C", "mau_vien": "#FFC107", "chu": "Trần"}

PX_PER_M = 14.0
PAR = {"far": 0.05, "mid": 0.25, "near": 1.0}
GROUND = 0.86
TW_FAR, TW_MID, TW_NEAR = 2400.0, 1600.0, 1200.0
STONE = (0.30, 0.28, 0.27)
MOSS = (0.30, 0.38, 0.24)
MUD = (0.34, 0.28, 0.20)
BARK = (0.22, 0.16, 0.11)
DARK = (0.05, 0.04, 0.03)

TOD = {
    "dawn":    dict(top=(0.33, 0.40, 0.56), bot=(0.96, 0.66, 0.52), sun=(1.0, 0.72, 0.45),
                    fx=0.08, fy=0.62, shadow=1.1, amb=(1.0, 0.82, 0.72), light=0.85, moon=False),
    "morning": dict(top=(0.42, 0.64, 0.84), bot=(0.86, 0.90, 0.92), sun=(1.0, 0.95, 0.80),
                    fx=0.22, fy=0.22, shadow=1.0, amb=(1.0, 0.97, 0.90), light=1.0, moon=False),
    "noon":    dict(top=(0.34, 0.60, 0.88), bot=(0.80, 0.88, 0.96), sun=(1.0, 1.0, 0.92),
                    fx=0.50, fy=0.06, shadow=0.3, amb=(1.0, 1.0, 1.0), light=1.05, moon=False),
    "dusk":    dict(top=(0.26, 0.22, 0.42), bot=(0.92, 0.46, 0.28), sun=(1.0, 0.55, 0.30),
                    fx=0.88, fy=0.70, shadow=1.4, amb=(1.0, 0.70, 0.55), light=0.80, moon=False),
    "night":   dict(top=(0.03, 0.04, 0.09), bot=(0.10, 0.13, 0.21), sun=(0.80, 0.86, 1.0),
                    fx=0.72, fy=0.18, shadow=0.5, amb=(0.45, 0.50, 0.70), light=0.38, moon=True),
}


def _lerp(a, b, t):
    return a + (b - a) * t


def _mixc(a, b, t):
    return tuple(_lerp(a[i], b[i], t) for i in range(3))


def _tone(rgb, lit, T, depth=0.0):
    k = (1.0 if lit else 0.55) * T["light"]
    c = tuple(min(1.0, rgb[i] * k * T["amb"][i]) for i in range(3))
    return _mixc(c, T["bot"], depth * 0.55) if depth > 0 else c


def _rgba(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _ellipse(ctx, cx, cy, rx, ry, c, a=1.0):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, math.tau)
    ctx.restore()
    _rgba(ctx, c, a)
    ctx.fill()


def _waves(seed, n, kmax, amp):
    rng = random.Random(seed)
    return [(rng.randint(1, kmax), amp / (i + 1) * rng.uniform(0.6, 1.0), rng.uniform(0, math.tau))
            for i in range(n)]


def _periodic(waves, u):
    return sum(a * math.sin(math.tau * k * u + p) for k, a, p in waves)


WAVE_FAR = _waves(6344, 6, 9, 0.05)
WAVE_MID = _waves(6345, 4, 14, 0.04)
_r = random.Random(6346)
STARS = [(_r.random(), _r.random() * 0.5, _r.random()) for _ in range(40)]
_r = random.Random(6347)
REEDS = [(_r.uniform(0.0, 0.10), _r.uniform(0.30, 0.50), _r.uniform(-0.25, 0.25), _r.randint(3, 5))
         for _ in range(5)]
_r = random.Random(6348)
PUDDLES = [(_r.random() * TW_NEAR, _r.uniform(0.92, 0.97), _r.uniform(40, 70)) for _ in range(4)]
STAKES = [(x * 66.0 + 200.0, _r.uniform(-0.35, 0.35), _r.uniform(0.9, 1.1)) for x in range(14)]
_r = random.Random(6349)
ROCKS = [(_r.random() * TW_NEAR, _r.uniform(0.04, 0.07), _r.uniform(0.85, 1.15)) for _ in range(4)]
CLOUDS = [(_r.random(), _r.uniform(0.08, 0.30), _r.uniform(0.10, 0.16)) for _ in range(3)]


def _wrap(x0, off, TW, W, pad=80):
    """Các vị trí màn hình của vật thể lặp chu kỳ TW, chỉ giữ những cái có thể nhìn thấy."""
    k = (x0 - off) % TW - TW
    out = []
    while k < W + pad:
        if k > -pad:
            out.append(k)
        k += TW
    return out


def _sun_xy(W, H, T):
    return T["fx"] * W, T["fy"] * H


def _ridge(u):
    d = min(abs(u - 0.36), 1 - abs(u - 0.36))
    peak = 0.34 * math.exp(-(d / 0.018) ** 2) + 0.12 * math.exp(-(d / 0.06) ** 2)
    d2 = min(abs(u - 0.70), 1 - abs(u - 0.70))
    peak += 0.10 * math.exp(-(d2 / 0.03) ** 2)
    return 0.50 + _periodic(WAVE_FAR, u) - peak


def _mist(ctx, W, H, t, yf, hf, alpha, rgb):
    y0, y1 = yf * H, (yf + hf) * H
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgba(0.0, rgb[0], rgb[1], rgb[2], 0.0)
    g.add_color_stop_rgba(0.5, rgb[0], rgb[1], rgb[2], alpha)
    g.add_color_stop_rgba(1.0, rgb[0], rgb[1], rgb[2], 0.0)
    ctx.save()
    ctx.translate(math.sin(t * 0.4 + yf * 7) * 0.03 * W, 0)
    ctx.set_source(g)
    ctx.rectangle(-W * 0.1, y0, W * 1.2, y1 - y0)
    ctx.fill()
    ctx.restore()


def _cast(ctx, bx, by, h, w, T, W, alpha=0.45):
    """Bóng đổ rõ, đổ về phía đối diện mặt trời."""
    sx, _ = _sun_xy(W, 1, T)
    lean = max(-1.0, min(1.0, (bx - sx) / (0.5 * W)))
    dx = -lean * T["shadow"] * h * 0.9
    a = alpha * (0.4 if T["moon"] else 1.0)
    ctx.move_to(bx - w, by); ctx.line_to(bx + w, by)
    ctx.line_to(bx + dx + w * 0.4, by + 0.04 * h); ctx.line_to(bx + dx - w * 0.4, by + 0.04 * h)
    ctx.close_path()
    ctx.set_source_rgba(DARK[0], DARK[1], DARK[2], a)
    ctx.fill()


def _canopy(ctx, x, y, r, T, lit_dir):
    """Tán cây: cụm lá răng cưa, mảng sáng về phía mặt trời, không còn quả cầu đen."""
    dark = _tone(MOSS, False, T)
    lit = _tone(MOSS, True, T)
    _poly(ctx, [(x + r * math.cos(a) * (0.85 + 0.15 * ((i % 2))), y + r * 0.8 * math.sin(a))
                for i, a in enumerate([k * math.tau / 10 for k in range(10)])], dark, lw=1.5)
    _poly(ctx, [(x + (0.3 * lit_dir - 0.2) * r, y - 0.55 * r), (x + 0.45 * r * lit_dir + 0.1 * r, y - 0.15 * r),
                (x + 0.05 * r, y - 0.2 * r)], lit, outline=False)
    _seg(ctx, (x, y + 0.5 * r), (x + 0.1 * r, y + 1.4 * r), 3, BARK, outline=False)


def _sky(ctx, W, H, t, cam, T):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0.0, *T["top"])
    g.add_color_stop_rgb(0.72, *T["bot"])
    g.add_color_stop_rgb(1.0, *T["bot"])
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()
    if T["moon"]:
        for sx_, sy_, tw in STARS:
            _ellipse(ctx, sx_ * W, sy_ * H, 1.4, 1.4, (0.9, 0.92, 1.0), 0.4 + 0.4 * math.sin(t * 2 + tw * 9))
    sx, sy = _sun_xy(W, H, T)
    gc = T["sun"]
    glow = cairo.RadialGradient(sx, sy, 0, sx, sy, W * 0.26)
    glow.add_color_stop_rgba(0, gc[0], gc[1], gc[2], 0.6)
    glow.add_color_stop_rgba(1, gc[0], gc[1], gc[2], 0.0)
    ctx.set_source(glow)
    ctx.rectangle(0, 0, W, H * 0.7)
    ctx.fill()
    _circle(ctx, sx, sy, H * 0.035, gc, outline=False)
    off = cam * PX_PER_M * 0.01
    for cx, cy, cr in CLOUDS:
        for x in _wrap(cx * W * 2, off + t * 6, W * 2, W):
            _ellipse(ctx, x + cr * W, cy * H, cr * W, cr * W * 0.20, (0.95, 0.95, 0.97),
                     0.22 if not T["moon"] else 0.08)


def _far(ctx, W, H, t, off, T):
    pts = []
    for sx_ in range(-20, W + 21, 12):
        u = ((sx_ + off) / TW_FAR) % 1.0
        pts.append((sx_, H * _ridge(u)))
    base = [(W + 20, GROUND * H), (-20, GROUND * H)]
    haze = 0.78
    _poly(ctx, pts + base, _tone(STONE, False, T, haze), outline=False)
    sx, _ = _sun_xy(W, H, T)
    lit = [(x, y) for x, y in pts if x < sx]
    if len(lit) > 2:
        _poly(ctx, lit + [(lit[-1][0], GROUND * H), (lit[0][0], GROUND * H)],
              _tone(STONE, True, T, haze - 0.2), outline=False)
    _mist(ctx, W, H, t, 0.40, 0.22, 0.40, T["bot"])


def _pine(ctx, x, y, h, T, W):
    sx, _ = _sun_xy(W, 1, T)
    d = 1 if sx > x else -1
    dark = _tone(MOSS, False, T)
    lit = _tone(MOSS, True, T)
    _cast(ctx, x, y + 2, h * 0.5, h * 0.12, T, W, 0.45)
    _seg(ctx, (x, y), (x, y - h * 0.25), max(2.0, h * 0.04), BARK, outline=False)
    for i in range(3):
        yy = y - h * 0.25 - i * h * 0.22
        wd = h * (0.34 - 0.08 * i)
        _poly(ctx, [(x - wd, yy), (x - wd * 0.4, yy - h * 0.05), (x, yy - h * 0.10),
                    (x + wd * 0.4, yy - h * 0.05), (x + wd, yy), (x, yy - h * 0.35)], dark, lw=1.2)
        _poly(ctx, [(x, yy - h * 0.35), (x + d * wd, yy), (x + d * wd * 0.3, yy - h * 0.05), (x, yy)],
              lit, outline=False)


def _cliff(ctx, W, H, t, T, side, off):
    """Vách núi gồm các mặt đá nghiêng, mỗi mặt có mép sáng và khe tối theo hướng mặt trời."""
    sx, _ = _sun_xy(W, H, T)
    if side == "L":
        xt, xb, outer = 0.26 * W, 0.36 * W, -30.0
        yb = 0.20
    else:
        xt, xb, outer = 0.74 * W, 0.64 * W, W + 30.0
        yb = 0.25
    n = 8
    pts = []
    for i in range(n + 1):
        x = outer + (xt - outer) * i / n
        u = ((x + off) / TW_MID) % 1.0
        pts.append((x, H * (yb + 0.035 * _periodic(WAVE_MID, u))))
    ytop = pts[-1][1]
    gy = GROUND * H
    lit_side = (sx < (xt + xb) / 2) if side == "R" else (sx > (xt + xb) / 2)
    base = _tone(STONE, lit_side, T, 0.08)
    _poly(ctx, pts + [(xb, gy), (outer, gy)], base, lw=2.0)
    # mặt đá: các tầng xen kẽ sáng/tối, mép trên có gờ
    rows = 7
    for k in range(rows):
        y0 = ytop + (gy - ytop) * k / rows
        y1 = ytop + (gy - ytop) * (k + 1) / rows
        xe0 = xt + (xb - xt) * (y0 - ytop) / max(1.0, gy - ytop)
        xe1 = xt + (xb - xt) * (y1 - ytop) / max(1.0, gy - ytop)
        j = 14 * math.sin(k * 2.7 + (1 if side == "L" else 2))
        shade_k = 1.0 if (k % 2 == 0) else 0.8
        face = _tone(tuple(c * shade_k for c in STONE), lit_side, T, 0.06 * k / rows)
        _poly(ctx, [(outer, y0), (xe0 + j, y0), (xe1 + j * 0.6, y1), (outer, y1)], face, outline=False)
        _seg(ctx, (outer, y0), (xe0 + j, y0 - 1), 2.2, _tone(STONE, True, T, 0.15), outline=False)
        _seg(ctx, (outer, y1 - 1), (xe1 + j * 0.6, y1 - 2), 2.0, DARK, outline=False)
    # vệt nứt dọc
    for k in range(3):
        xx = outer + (xb - outer) * (0.25 + 0.25 * k)
        _seg(ctx, (xx, ytop + 0.05 * H), (xx + 14, ytop + 0.22 * H), 1.6, DARK, outline=False)
    px = [0.10, 0.20, 0.30] if side == "L" else [0.70, 0.82, 0.92]
    for j, f in enumerate(px):
        yt = ytop
        if j == 1:
            _canopy(ctx, f * W, yt - 6, H * 0.06, T, 1 if sx > f * W else -1)
        else:
            _pine(ctx, f * W, yt + 6, H * 0.17, T, W)


def _flag(ctx, W, H, t, T):
    x, y, hgt = 0.19 * W, 0.22 * H, 0.22 * H
    _seg(ctx, (x, y + hgt), (x, y - hgt * 0.1), 3, BARK)
    _cast(ctx, x, y + hgt, hgt * 0.4, 4, T, W, 0.40)
    top = (x + 3, y - hgt * 0.1)
    fw, fh = 0.085 * W, 0.11 * H
    flag = hex2rgb(KIT["mau_co"])
    gold = hex2rgb(KIT["mau_vien"])
    # cờ phấp phới: biên dưới gợn sóng theo t, phần gần cột uốn ít
    amp = 6 + 4 * math.sin(t * 3.0)
    ws = [math.sin(t * 3.0 + i * 0.9) * amp for i in range(4)]
    ctx.move_to(*top)
    ctx.curve_to(top[0] + fw * 0.3, top[1] + ws[0], top[0] + fw * 0.6, top[1] - ws[1], top[0] + fw, top[1] + ws[2])
    ctx.line_to(top[0] + fw, top[1] + fh + ws[2])
    ctx.curve_to(top[0] + fw * 0.6, top[1] + fh - ws[1], top[0] + fw * 0.3, top[1] + fh + ws[0], top[0], top[1] + fh)
    ctx.close_path()
    _rgba(ctx, flag, 1.0)
    ctx.fill_preserve()
    ctx.set_line_width(1.5)
    _rgba(ctx, OUTLINE)
    ctx.stroke()
    ctx.select_font_face("Noto Serif CJK SC", 0, 1)
    ctx.set_font_size(max(10, fw * 0.22))
    ext = ctx.text_extents(KIT["chu"])
    _rgba(ctx, gold)
    ctx.move_to(top[0] + fw / 2 - ext.width / 2, top[1] + fh * 0.6)
    ctx.show_text(KIT["chu"])


def _mid(ctx, W, H, t, off, T, cam):
    _cliff(ctx, W, H, t, T, "L", off)
    _cliff(ctx, W, H, t, T, "R", off)
    _flag(ctx, W, H, t, T)
    _mist(ctx, W, H, t, 0.60, 0.20, 0.45, T["bot"])


def _near(ctx, W, H, t, off, T):
    sx, _ = _sun_xy(W, H, T)
    gy = GROUND * H
    _poly(ctx, [(-20, gy + 2), (W + 20, gy + 2), (W + 20, H + 20), (-20, H + 20)], _tone(MUD, False, T), lw=2.5)
    for u, yf, rx in PUDDLES:
        for x in _wrap(u, off, TW_NEAR, W, 120):
            y = yf * H
            _ellipse(ctx, x, y, rx, rx * 0.16, _tone(MUD, False, T), 1.0)
            _ellipse(ctx, x, y, rx * 0.88, rx * 0.11, T["bot"], 0.8)
            _ellipse(ctx, x - rx * 0.2, y - 1, rx * 0.35, 1.0, (1, 1, 1), 0.4)
    for x0, tilt, hf in STAKES:
        for x in _wrap(x0, off, TW_NEAR, W, 40):
            if 0.42 * W < x < 0.58 * W:
                continue
            tip_y = H * (0.90 - 0.02 * hf)
            base_y = H * 0.97
            tipx = x + tilt * 60
            _cast(ctx, x, base_y, 40, 3, T, W, 0.45)
            _poly(ctx, [(x - 5, base_y), (x + 5, base_y), (tipx + 1.5, tip_y), (tipx - 1.5, tip_y)],
                  _tone((0.52, 0.40, 0.22), tilt < 0, T), lw=1.5)
    for x0, yf, sc in ROCKS:
        for x in _wrap(x0, off, TW_NEAR, W, 80):
            R = sc * yf * H * 1.6
            y = yf * H + R * 0.35
            _cast(ctx, x, y + R * 0.5, R, R * 0.9, T, W, 0.55)
            _circle(ctx, x, y, R, _tone(STONE, False, T), lw=2.0)
            d = 1 if sx > x else -1
            _circle(ctx, x + d * R * 0.22, y - R * 0.25, R * 0.65, _tone(STONE, True, T), outline=False)
    for xf, hf, lean, nb in REEDS:
        for x in (xf * W, W - xf * W):
            for b in range(nb):
                bx = x + (b - nb / 2) * 6
                top = (bx + lean * 60 + (b % 3 - 1) * 8, gy - hf * H * (0.8 + 0.2 * (b % 2)))
                _seg(ctx, (bx, gy + 4), top, 2.6, _tone(MOSS, False, T), outline=False)
    tx = W - 0.05 * W
    _cast(ctx, tx, gy + 4, 0.25 * H, 8, T, W, 0.45)
    _seg(ctx, (tx, gy + 4), (tx - 10, 0.42 * H), 9, BARK)
    _seg(ctx, (tx - 6, 0.60 * H), (tx - 60, 0.46 * H), 5, BARK)
    _seg(ctx, (tx - 4, 0.52 * H), (tx + 26, 0.46 * H), 4, BARK)
    _seg(ctx, (tx - 9, 0.44 * H), (tx - 30, 0.36 * H), 3, BARK)
    _mist(ctx, W, H, t, 0.80, 0.14, 0.30, T["bot"])


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC63. Các lớp: sky | far | mid | near | all. Thị sai: far 5%, mid 25%, near 100%."""
    T = TOD.get(tod, TOD["morning"])
    cam_px = cam_x * PX_PER_M
    ctx.save()
    if layer in ("sky", "all"):
        _sky(ctx, W, H, t, cam_x, T)
    if layer in ("far", "all"):
        _far(ctx, W, H, t, cam_px * PAR["far"], T)
    if layer in ("mid", "all"):
        _mid(ctx, W, H, t, cam_px * PAR["mid"], T, cam_x)
    if layer in ("near", "all"):
        _near(ctx, W, H, t, cam_px * PAR["near"], T)
    ctx.restore()
