# -*- coding: utf-8 -*-
"""BC38 – Bến Bình Than (sông, phim P23, buổi sáng).
Cắt giấy 2D: sky / far (núi xa, sương) / mid (sông, đình, cây, thuyền rồng) / near (bến gỗ, tre, bờ).
Chỉ dùng math, cairo và hàm tiện ích của engine.rig. Không đọc file, không random toàn cục."""
import math
import cairo
from engine.rig import _poly, _circle, _seg, hex2rgb, shade, mix

TAU = math.tau
META = {"id": "BC38", "ten": "Bến Bình Than", "layers": ["sky", "far", "mid", "near"]}

PARALLAX = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}
PX_PER_M = 24.0
PER_FAR, PER_MID, PER_NEAR = 1400.0, 1100.0, 900.0
OUT = (0.10, 0.07, 0.05)

KIT = {"ao": "#B71C1C", "giap": "#5D4037", "vien": "#FFC107", "da": "#C68E5A", "co": "#B71C1C"}
GOLD, RED, SKIN, HAT = hex2rgb(KIT["vien"]), hex2rgb(KIT["co"]), hex2rgb(KIT["da"]), hex2rgb(KIT["giap"])

TOD = {
    "dawn":    dict(top=(0.40, 0.44, 0.62), bot=(0.98, 0.72, 0.52), sun=(0.10, 0.50), sun_c=(1.0, 0.70, 0.45),
                    side=1, shade_k=2.4, shadow=1.0, light=0.78, tint=(0.95, 0.70, 0.60), moon=False, haze=(0.92, 0.72, 0.60)),
    "morning": dict(top=(0.50, 0.70, 0.88), bot=(0.96, 0.92, 0.78), sun=(0.18, 0.28), sun_c=(1.0, 0.94, 0.80),
                    side=1, shade_k=1.0, shadow=1.0, light=1.0, tint=(1.0, 0.96, 0.88), moon=False, haze=(0.90, 0.92, 0.84)),
    "noon":    dict(top=(0.36, 0.62, 0.90), bot=(0.84, 0.92, 0.96), sun=(0.50, 0.08), sun_c=(1.0, 1.0, 0.92),
                    side=0, shade_k=0.35, shadow=1.0, light=1.05, tint=(1.0, 1.0, 1.0), moon=False, haze=(0.84, 0.90, 0.92)),
    "dusk":    dict(top=(0.36, 0.30, 0.48), bot=(0.96, 0.56, 0.36), sun=(0.86, 0.46), sun_c=(1.0, 0.56, 0.30),
                    side=-1, shade_k=2.2, shadow=0.9, light=0.70, tint=(0.95, 0.55, 0.45), moon=False, haze=(0.90, 0.60, 0.50)),
    "night":   dict(top=(0.05, 0.07, 0.16), bot=(0.16, 0.20, 0.32), sun=(0.80, 0.18), sun_c=(0.85, 0.88, 0.95),
                    side=-1, shade_k=1.2, shadow=0.25, light=0.36, tint=(0.45, 0.55, 0.80), moon=True, haze=(0.22, 0.26, 0.38)),
}
CLOUDS = [(0.10, 0.14, 1.0), (0.45, 0.22, 1.3), (0.75, 0.10, 0.8), (0.92, 0.28, 1.1)]


def _P(tod):
    return TOD.get(tod, TOD["morning"])


def _tone(col, P):
    return shade(mix(col, P["tint"], 0.25 * (1.0 - P["light"])), 0.55 + 0.45 * P["light"])


def _off(layer, cam_x):
    return cam_x * PX_PER_M * PARALLAX[layer]


def _ridge_y(x, base, amps, per):
    y = base
    for amp, k in amps:
        y += amp * math.sin(TAU * k * x / per)
    return y


def _cast(ctx, x, y, h, w, P):
    """Bóng đổ dài trên mặt đất theo hướng nắng."""
    if P["shadow"] <= 0.0:
        return
    side = P["side"] if P["side"] else 1
    dx = side * max(h, 20) * P["shade_k"] * 0.5
    hw = max(w, 8.0) / 2.0
    ctx.set_source_rgba(0.05, 0.03, 0.02, 0.42 * P["shadow"])
    ctx.move_to(x - hw, y); ctx.line_to(x + hw, y)
    ctx.line_to(x + hw * 0.8 + dx, y + 8); ctx.line_to(x - hw * 0.8 + dx, y + 8)
    ctx.close_path(); ctx.fill()


def _tile(off, per, fx, W, pad=60):
    base = (fx - off) % per
    n = -int(pad // per) - 1
    out = []
    while base + n * per < W + pad:
        if base + n * per > -pad:
            out.append(base + n * per)
        n += 1
    return out


# ------------------------------------------------------------ sky
def _sky(ctx, W, H, t, P):
    g = cairo.LinearGradient(0, 0, 0, H * 0.62)
    g.add_color_stop_rgb(0, *P["top"])
    g.add_color_stop_rgb(1, *P["bot"])
    ctx.rectangle(0, 0, W, H)
    ctx.set_source(g)
    ctx.fill()
    sx, sy = P["sun"][0] * W, P["sun"][1] * H
    if P["moon"]:
        for i in range(24):
            px = ((i * 0.618034) % 1.0) * W
            py = ((i * 0.381966) % 1.0) * H * 0.42
            _circle(ctx, px, py, 1.2 + (i % 3) * 0.4, (0.95, 0.95, 0.85), outline=False)
    glow = cairo.RadialGradient(sx, sy, 4, sx, sy, 180)
    glow.add_color_stop_rgba(0, P["sun_c"][0], P["sun_c"][1], P["sun_c"][2], 0.85)
    glow.add_color_stop_rgba(1, P["sun_c"][0], P["sun_c"][1], P["sun_c"][2], 0.0)
    ctx.rectangle(sx - 180, sy - 180, 360, 360)
    ctx.set_source(glow)
    ctx.fill()
    _circle(ctx, sx, sy, 24, P["sun_c"], outline=False)
    if not P["moon"]:
        ctx.set_source_rgba(P["sun_c"][0], P["sun_c"][1], P["sun_c"][2], 0.09)
        ctx.move_to(sx - 14, sy); ctx.line_to(sx + 14, sy)
        ctx.line_to(sx + 300, H * 0.8); ctx.line_to(sx - 200, H * 0.8)
        ctx.close_path(); ctx.fill()
    cloud = mix(P["bot"], (1, 1, 1), 0.7)
    cshade = mix(P["bot"], (0.5, 0.45, 0.5), 0.25)
    for i, (bx, by, s) in enumerate(CLOUDS):
        cx = (bx * W + t * 6.0 * (1 + 0.3 * i)) % (W + 300) - 150
        cy = by * H
        for dx, dy, r in ((-30, 4, 22), (0, 0, 30), (30, 4, 20)):
            _circle(ctx, cx + dx * s, cy + dy * s, r * s, cshade, outline=True, lw=1.4)
        for dx, dy, r in ((-30, -2, 20), (0, -8, 28), (30, -4, 18)):
            _circle(ctx, cx + dx * s, cy + dy * s, r * s, cloud, outline=False)


# ------------------------------------------------------------ far
def _far(ctx, W, H, off, P):
    base_y = H * 0.40
    bands = [
        (0.18, [(H * 0.060, 1), (H * 0.025, 3), (H * 0.010, 7)]),
        (0.36, [(H * 0.045, 2), (H * 0.018, 5)]),
    ]
    for mixk, amps in bands:
        col = mix(_tone((0.30, 0.40, 0.38), P), P["haze"], mixk)
        lit = mix(col, P["sun_c"], 0.30)
        pts = [(-20, H)]
        sx = -20.0
        while sx <= W + 40:
            pts.append((sx, _ridge_y(sx + off, base_y, amps, PER_FAR)))
            sx += 40.0
        pts.append((W + 40, H))
        _poly(ctx, pts, col, outline=False)
        ctx.set_source_rgba(lit[0], lit[1], lit[2], 0.35)
        ctx.move_to(*pts[1])
        for x, y in pts[1:-1]:
            ctx.line_to(x, y + 3)
        for x, y in reversed(pts[1:-1]):
            ctx.line_to(x, y - 1)
        ctx.close_path(); ctx.fill()
        base_y += H * 0.035


# ------------------------------------------------------------ mid
def _tree(ctx, x, y, s, P, leaf, v=0):
    """Cây đa: thân bạnh gốc, tán cụm có viền, mặt sáng hướng nắng, mặt tối đổ khối."""
    trunk = _tone((0.34, 0.24, 0.14), P)
    _cast(ctx, x, y + 2, 120 * s, 70 * s, P)
    _poly(ctx, [(x - 11 * s, y), (x + 11 * s, y), (x + 5 * s, y - 20 * s), (x - 5 * s, y - 20 * s)], trunk, lw=1.8)
    _seg(ctx, (x, y - 16 * s), (x + 2 * s, y - 44 * s), 10 * s, trunk)
    _seg(ctx, (x + 2 * s, y - 44 * s), (x + 10 * s, y - 70 * s), 7 * s, trunk)
    dark = _tone(mix(leaf, (0.05, 0.12, 0.05), 0.45), P)
    mid_c = _tone(leaf, P)
    light = _tone(mix(leaf, (1, 1, 0.8), 0.25), P)
    sd = P["side"] if P["side"] else 1
    lightdx = -sd * 7 * s
    if v % 2:
        blobs = ((-30, -80, 34), (18, -96, 40), (-4, -126, 30), (-6, -64, 28), (36, -72, 28))
    else:
        blobs = ((-26, -84, 38), (22, -92, 42), (0, -122, 34), (-8, -66, 30), (34, -70, 26))
    for dx, dy, r in blobs:
        _circle(ctx, x + dx * s, y + dy * s, r * s, dark, outline=True, lw=2.0)
    for dx, dy, r in blobs[:4]:
        _circle(ctx, x + dx * s + lightdx, y + dy * s - 6 * s, r * s * 0.72, mid_c, outline=False)
    for dx, dy, r in blobs[:2]:
        _circle(ctx, x + dx * s + lightdx * 1.3, y + dy * s - 12 * s, r * s * 0.34, light, outline=False)
    # bóng cây phản chiếu xuống nước
    ctx.set_source_rgba(0.04, 0.10, 0.06, 0.20 * P["shadow"])
    ctx.save(); ctx.translate(x, y + 20 * s); ctx.scale(1.0, 0.25)
    ctx.arc(0, 0, 50 * s, 0, TAU); ctx.restore(); ctx.fill()


def _dinh(ctx, x, y, s, P):
    """Đình làng: bậc thềm, cột gỗ đỏ, tường đất, hai tầng mái ngói đầu đao cong."""
    wall = _tone((0.62, 0.46, 0.30), P)
    roof = _tone((0.30, 0.22, 0.16), P)
    roof_lit = _tone((0.42, 0.32, 0.22), P)
    pillar = _tone((0.55, 0.20, 0.14), P)
    gold = _tone(GOLD, P)
    _cast(ctx, x, y + 2, 130 * s, 170 * s, P)
    # phản chiếu đình trên mặt nước
    ctx.set_source_rgba(roof[0], roof[1], roof[2], 0.28)
    ctx.rectangle(x - 70 * s, y + 20 * s, 140 * s, 46 * s); ctx.fill()
    ctx.set_source_rgba(pillar[0], pillar[1], pillar[2], 0.25)
    ctx.rectangle(x - 50 * s, y + 20 * s, 100 * s, 22 * s); ctx.fill()
    stone = _tone((0.55, 0.52, 0.46), P)
    _poly(ctx, [(x - 82 * s, y + 10 * s), (x + 82 * s, y + 10 * s), (x + 82 * s, y + 18 * s), (x - 82 * s, y + 18 * s)], shade(stone, 0.85), lw=1.5)
    _poly(ctx, [(x - 70 * s, y), (x + 70 * s, y), (x + 76 * s, y + 10 * s), (x - 76 * s, y + 10 * s)], stone, lw=1.5)
    _poly(ctx, [(x - 56 * s, y), (x + 56 * s, y), (x + 56 * s, y - 72 * s), (x - 56 * s, y - 72 * s)], wall, lw=2)
    sd = P["side"] if P["side"] else 1
    if sd > 0:
        _poly(ctx, [(x + 20 * s, y), (x + 56 * s, y), (x + 56 * s, y - 72 * s), (x + 20 * s, y - 72 * s)], shade(wall, 0.82), outline=False)
    else:
        _poly(ctx, [(x - 56 * s, y), (x - 20 * s, y), (x - 20 * s, y - 72 * s), (x - 56 * s, y - 72 * s)], shade(wall, 0.82), outline=False)
    for cx in (-50, -17, 17, 50):
        _poly(ctx, [(x + cx * s - 5 * s, y), (x + cx * s + 5 * s, y), (x + cx * s + 4 * s, y - 70 * s),
                    (x + cx * s - 4 * s, y - 70 * s)], pillar, lw=1.5)
    # ô cửa chấn song hai bên
    for wx in (-34, 34):
        _poly(ctx, [(x + wx * s - 9 * s, y - 22 * s), (x + wx * s + 9 * s, y - 22 * s),
                    (x + wx * s + 9 * s, y - 46 * s), (x + wx * s - 9 * s, y - 46 * s)], _tone((0.30, 0.18, 0.10), P), lw=1.0)
        for k in (-4, 0, 4):
            _seg(ctx, (x + wx * s + k * s, y - 24 * s), (x + wx * s + k * s, y - 44 * s), 1, pillar, outline=False)
    _poly(ctx, [(x - 100 * s, y - 80 * s), (x - 90 * s, y - 62 * s), (x + 90 * s, y - 62 * s), (x + 100 * s, y - 80 * s),
                (x + 78 * s, y - 72 * s), (x + 46 * s, y - 100 * s), (x - 46 * s, y - 100 * s), (x - 78 * s, y - 72 * s)], roof, lw=2.2)
    for k in range(-4, 5):
        _seg(ctx, (x + k * 18 * s, y - 64 * s), (x + k * 12 * s, y - 98 * s), 1, shade(roof, 0.7), outline=False)
    _seg(ctx, (x - 84 * s, y - 66 * s), (x + 84 * s, y - 66 * s), 2.5 * s, gold, outline=False)
    _poly(ctx, [(x - 62 * s, y - 96 * s), (x + 62 * s, y - 96 * s), (x + 50 * s, y - 108 * s),
                (x + 18 * s, y - 130 * s), (x - 18 * s, y - 130 * s), (x - 50 * s, y - 108 * s)], roof_lit, lw=2.0)
    _poly(ctx, [(x - 70 * s, y - 108 * s), (x - 62 * s, y - 96 * s), (x - 50 * s, y - 108 * s)], roof_lit, lw=1.4)
    _poly(ctx, [(x + 70 * s, y - 108 * s), (x + 62 * s, y - 96 * s), (x + 50 * s, y - 108 * s)], roof_lit, lw=1.4)
    _seg(ctx, (x - 18 * s, y - 130 * s), (x + 18 * s, y - 130 * s), 3 * s, gold, outline=False)
    _seg(ctx, (x, y - 130 * s), (x, y - 148 * s), 3 * s, gold, outline=False)
    _circle(ctx, x, y - 150 * s, 3.5 * s, gold, outline=False)
    _poly(ctx, [(x - 14 * s, y), (x + 14 * s, y), (x + 14 * s, y - 38 * s), (x - 14 * s, y - 38 * s)],
          _tone((0.25, 0.14, 0.08), P), lw=1.2)
    for lx in (-34, 34):
        _seg(ctx, (x + lx * s, y - 68 * s), (x + lx * s, y - 56 * s), 1, OUT, outline=False)
        _circle(ctx, x + lx * s, y - 52 * s, 5 * s, _tone(RED, P), lw=1.2)


def _boat(ctx, x, y, t, P):
    """Thuyền rồng: thân gỗ cong, đầu rồng ở mũi, cờ Trần, mái chèo động."""
    L = 360.0
    _cast(ctx, x, y + 4, 40, L * 0.9, P)
    hull = [(-L / 2, -34), (-L / 2 + 60, -6), (L / 2 - 60, -6), (L / 2, -34),
            (L / 2 + 28, -66), (L / 2 + 14, -50), (L / 2 - 40, -22), (-L / 2 + 40, -22)]
    hull = [(x + px, y + py) for px, py in hull]
    _poly(ctx, hull, _tone((0.40, 0.26, 0.15), P), lw=2.2)
    _poly(ctx, [(x - L / 2 + 40, y - 22), (x + L / 2 - 40, y - 22), (x + L / 2 - 60, y - 14), (x - L / 2 + 60, y - 14)],
          _tone((0.52, 0.36, 0.22), P), outline=False)
    _seg(ctx, (x - L / 2 + 6, y - 30), (x + L / 2 - 2, y - 30), 3, _tone(GOLD, P), outline=False)
    _poly(ctx, [(x + L / 2 + 4, y - 40), (x + L / 2 + 30, y - 76), (x + L / 2 + 40, y - 64), (x + L / 2 + 18, y - 34)],
          _tone(RED, P), lw=1.6)
    _circle(ctx, x + L / 2 + 30, y - 70, 2.4, OUT, outline=False)
    _seg(ctx, (x + L / 2 + 36, y - 74), (x + L / 2 + 50, y - 90), 3, _tone(GOLD, P), outline=False)
    mx = x - L * 0.12
    _seg(ctx, (mx, y - 30), (mx, y - 190), 3.5, _tone((0.35, 0.22, 0.12), P))
    w = math.sin(TAU * (t * 0.6)) * 5
    _poly(ctx, [(mx, y - 186), (mx - 70, y - 180 + w), (mx - 66, y - 146 + w), (mx, y - 150)], _tone(RED, P), lw=1.4)
    _seg(ctx, (mx - 4, y - 168), (mx - 62, y - 165 + w), 2.5, _tone(GOLD, P), outline=False)
    skin, hat, red, oar = _tone(SKIN, P), _tone(HAT, P), _tone(RED, P), _tone((0.50, 0.36, 0.20), P)
    for i in range(9):
        px = x - L / 2 + 70 + i * (L - 130) / 8
        ph = math.sin(TAU * (t * 1.1 + i * 0.07))
        _seg(ctx, (px, y - 30), (px + 36 + 16 * ph, y + 14 + 4 * ph), 2.6, oar)
        _poly(ctx, [(px - 6, y - 36), (px + 6, y - 36), (px + 5, y - 52), (px - 5, y - 52)], red, lw=1.2)
        _circle(ctx, px, y - 58, 5, skin, lw=1.2)
        _poly(ctx, [(px - 8, y - 60), (px + 8, y - 60), (px + 3, y - 67), (px - 3, y - 67)], hat, lw=1.2)


def _mid(ctx, W, H, t, off, P):
    yw = H * 0.50
    wg = cairo.LinearGradient(0, yw, 0, H)
    wg.add_color_stop_rgb(0, *_tone(mix((0.45, 0.62, 0.66), P["haze"], 0.35), P))
    wg.add_color_stop_rgb(1, *_tone((0.22, 0.38, 0.42), P))
    ctx.rectangle(0, yw, W, H - yw)
    ctx.set_source(wg)
    ctx.fill()
    leaf = (0.20, 0.42, 0.22)
    for v, (fx, s) in enumerate(((0.05, 1.0), (0.31, 0.8), (0.52, 1.1), (0.80, 0.9))):
        for sx in _tile(off, PER_MID, fx * PER_MID, W):
            _tree(ctx, sx, yw + 6, s * 1.25, P, leaf, v)
    for sx in _tile(off, PER_MID, 0.66 * PER_MID, W, pad=120):
        _dinh(ctx, sx, yw + 18, 1.15, P)
    if not P["moon"]:
        sunx = P["sun"][0] * W
        for i in range(10):
            gx = sunx + ((i * 47) % 120) - 60
            gy = yw + 30 + i * (H * 0.34 / 10)
            _seg(ctx, (gx, gy), (gx + 18 - (i % 3) * 4, gy), 1.6, _tone(P["sun_c"], P), outline=False)
    for i in range(12):
        fx = ((i * 137.5) % PER_MID)
        wy = yw + 18 + (i * 61) % (H * 0.34)
        for sx in _tile(off + t * 10.0, PER_MID, fx, W):
            _seg(ctx, (sx, wy), (sx + 26, wy), 1.2, _tone((0.78, 0.88, 0.88), P), outline=False)
    # thuyền đi giữa sông, tránh bụi tre ở mép trái
    bx = ((W * 0.50 + t * 14.0 - off) % (W + 800)) - 300
    ctx.save()
    ctx.translate(bx, H * 0.68)
    ctx.scale(1.25, 1.25)
    _boat(ctx, 0, 0, t, P)
    ctx.restore()


# ------------------------------------------------------------ near
def _bamboo(ctx, x, y, s, P):
    green = _tone((0.36, 0.54, 0.26), P)
    dark = _tone((0.24, 0.38, 0.18), P)
    _cast(ctx, x, y + 2, 170 * s, 50 * s, P)
    for i in range(6):
        bx = x + (i - 2.5) * 11 * s
        top = (bx + (i - 2.5) * 5 * s, y - (180 - i * 10) * s)
        _seg(ctx, (bx, y), top, 6 * s, green if i % 2 else dark)
        for j in range(3):
            ty = y - (70 + j * 38 + i * 6) * s
            side = 1 if (i + j) % 2 == 0 else -1
            _poly(ctx, [(bx, ty), (bx + side * 34 * s, ty - 12 * s), (bx + side * 30 * s, ty - 5 * s)],
                  dark if j % 2 else green, lw=1.0)


def _pier(ctx, x, y, P):
    """Bến gỗ: sàn ván, cột cọc, thùng gỗ, cọc buộc thuyền."""
    wood = _tone((0.48, 0.34, 0.20), P)
    post = _tone((0.30, 0.20, 0.12), P)
    _cast(ctx, x + 110, y + 50, 30, 250, P)
    for px in (0, 70, 140, 210):
        _seg(ctx, (x + px, y), (x + px - 4, y + 64), 9, post)
    _poly(ctx, [(x - 10, y - 8), (x + 232, y - 8), (x + 232, y + 6), (x - 10, y + 6)], wood, lw=2)
    _seg(ctx, (x - 10, y - 6), (x + 232, y - 6), 2, mix(wood, (1, 1, 0.8), 0.3), outline=False)
    for k in range(9):
        _seg(ctx, (x - 10 + k * 28, y - 8), (x - 10 + k * 28, y + 6), 1, _tone((0.25, 0.16, 0.10), P), outline=False)
    for bx in (30, 62, 170):
        _cast(ctx, x + bx, y - 8, 22, 28, P)
        _poly(ctx, [(x + bx - 14, y - 8), (x + bx + 14, y - 8), (x + bx + 12, y - 30), (x + bx - 12, y - 30)],
              _tone((0.78, 0.70, 0.50), P), lw=1.5)
        _seg(ctx, (x + bx - 8, y - 22), (x + bx + 8, y - 22), 1.2, _tone((0.45, 0.38, 0.25), P), outline=False)
    _poly(ctx, [(x + 100, y - 8), (x + 130, y - 8), (x + 128, y - 24), (x + 102, y - 24)], _tone((0.35, 0.22, 0.12), P), lw=1.5)
    _seg(ctx, (x + 230, y - 6), (x + 232, y - 60), 3.5, post)
    _seg(ctx, (x + 232, y - 60), (x + 286, y - 40), 1.8, _tone((0.45, 0.35, 0.20), P))


def _near(ctx, W, H, off, P):
    gy = H * 0.84
    grass = _tone((0.40, 0.52, 0.28), P)
    earth = _tone((0.46, 0.36, 0.24), P)
    pts = [(-20, H)]
    sx = -20.0
    while sx <= W + 40:
        pts.append((sx, _ridge_y(sx + off, gy, [(5, 2), (3, 7)], PER_NEAR)))
        sx += 36.0
    pts.append((W + 40, H))
    _poly(ctx, pts, earth, lw=2.2)
    _poly(ctx, [(-20, gy + 8), (W + 20, gy + 8), (W + 20, gy + 20), (-20, gy + 20)], grass, outline=False)
    for sx in _tile(off, PER_NEAR, 0.03 * PER_NEAR, W, pad=120):
        _bamboo(ctx, sx, gy + 12, 1.1, P)
    for sx in _tile(off, PER_NEAR, 0.60 * PER_NEAR, W, pad=300):
        ctx.save(); ctx.translate(sx, gy - 4); ctx.scale(1.3, 1.3)
        _pier(ctx, 0, 0, P)
        ctx.restore()
    for i in range(9):
        fx = (i * 101.0) % PER_NEAR
        fy = H * (0.91 + 0.08 * ((i * 0.377) % 1.0))
        for sx in _tile(off, PER_NEAR, fx, W):
            _circle(ctx, sx, fy, 3 + (i % 3), _tone((0.52, 0.48, 0.42), P), lw=1.2)


# ------------------------------------------------------------ API
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC38. layer: sky|far|mid|near|all; cam_x: độ lệch máy (m); tod: dawn|morning|noon|dusk|night."""
    P = _P(tod)
    layers = ("sky", "far", "mid", "near") if layer == "all" else (layer,)
    for L in layers:
        ctx.save()
        if L == "sky":
            _sky(ctx, W, H, t, P)
        elif L == "far":
            _far(ctx, W, H, _off("far", cam_x), P)
        elif L == "mid":
            _mid(ctx, W, H, t, _off("mid", cam_x), P)
        elif L == "near":
            _near(ctx, W, H, _off("near", cam_x), P)
        ctx.restore()
