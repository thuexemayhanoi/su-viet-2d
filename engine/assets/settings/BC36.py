# -*- coding: utf-8 -*-
"""BC36 - Kinh thành Thăng Long thời Trần (bối cảnh cắt giấy 2D, cairo).
Lớp: sky (trời), far (núi xa, thị sai 5%), mid (sông Hồng, cung điện, thành đất, nhà, cây, đạo cụ; 25%),
near (tre và lá mép trên, nền đất đáy; 100%). Khoảng 40–90% chiều cao giữa để trống cho nhân vật."""
import math
import cairo


def _cumulus(ctx, cx, base_y, w, top, bot, a=0.9, outline=None, lw=1.2):
    """Mây một khối: đế dẹt + 3 bướu chồng, tô đặc trong nhóm rồi phủ một lần
    (không lộ các đĩa tròn rời; trước đây lúc hoàng hôn trông như nhiều mặt trời)."""
    def path():
        ctx.new_path()
        ctx.save()
        ctx.translate(cx, base_y - 0.06 * w)
        ctx.scale(0.5 * w, 0.13 * w)
        ctx.arc(0, 0, 1, 0, 2 * math.pi)
        ctx.restore()
        for fx, fr in ((-0.27, 0.20), (-0.02, 0.29), (0.25, 0.21)):
            ctx.new_sub_path()
            ctx.arc(cx + fx * w, base_y - 0.95 * fr * w, fr * w, 0, 2 * math.pi)
    ctx.save()
    ctx.push_group()
    if outline is not None:
        path()
        ctx.set_source_rgb(*outline[:3])
        ctx.set_line_width(2 * lw)
        ctx.stroke()
    path()
    g = cairo.LinearGradient(0, base_y - 0.6 * w, 0, base_y + 0.07 * w)
    g.add_color_stop_rgb(0, *top[:3])
    g.add_color_stop_rgb(1, *bot[:3])
    ctx.set_source(g)
    ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
    ctx.fill()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)
    ctx.restore()

META = {"id": "BC36", "ten": "Kinh thành Thăng Long thời Trần", "layers": ["sky", "far", "mid", "near"]}

PX_PER_M = 12.0
PAR = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}
OUTLINE = (0.10, 0.07, 0.05)


def _hex(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


RED = _hex("#B71C1C")
GOLD = _hex("#FFC107")
ROOF = (0.30, 0.27, 0.25)
WALL = (0.86, 0.80, 0.66)
STONE = (0.66, 0.63, 0.58)
STONE_D = (0.46, 0.44, 0.41)
EARTH = (0.56, 0.44, 0.28)
WOOD = (0.40, 0.26, 0.15)
LEAF_D = (0.20, 0.34, 0.18)
LEAF_L = (0.36, 0.52, 0.26)
BAMBOO = (0.42, 0.56, 0.26)
WATER = (0.40, 0.55, 0.60)

TOD = {
    "dawn": dict(top=(0.36, 0.42, 0.62), bot=(0.98, 0.66, 0.45), sun=(1.0, 0.72, 0.40), sun_x=0.08,
                 sun_y=0.52, shadow=2.4, amb=0.80, tint=(1.0, 0.82, 0.66), stars=0.25, moon=False,
                 haze=(0.95, 0.70, 0.55)),
    "morning": dict(top=(0.45, 0.66, 0.86), bot=(0.86, 0.92, 0.95), sun=(1.0, 0.93, 0.72), sun_x=0.22,
                    sun_y=0.30, shadow=1.2, amb=1.0, tint=(1.0, 0.98, 0.92), stars=0.0, moon=False,
                    haze=(0.82, 0.88, 0.90)),
    "noon": dict(top=(0.36, 0.62, 0.90), bot=(0.78, 0.90, 0.98), sun=(1.0, 0.98, 0.88), sun_x=0.50,
                 sun_y=0.10, shadow=0.45, amb=1.06, tint=(1.0, 1.0, 0.97), stars=0.0, moon=False,
                 haze=(0.85, 0.90, 0.94)),
    "dusk": dict(top=(0.28, 0.25, 0.45), bot=(0.95, 0.50, 0.32), sun=(1.0, 0.55, 0.25), sun_x=0.92,
                 sun_y=0.50, shadow=2.6, amb=0.72, tint=(1.0, 0.80, 0.70), stars=0.4, moon=False,
                 haze=(0.90, 0.55, 0.40)),
    "night": dict(top=(0.03, 0.05, 0.12), bot=(0.12, 0.14, 0.26), sun=(0.85, 0.88, 0.95), sun_x=0.70,
                  sun_y=0.18, shadow=1.0, amb=0.36, tint=(0.62, 0.72, 1.0), stars=1.0, moon=True,
                  haze=(0.20, 0.24, 0.36)),
}


# ---------------------------------------------------------------- tiện ích
def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _shade(c, f):
    return tuple(min(1.0, max(0.0, v * f)) for v in c)


def _lit(c, E):
    return tuple(min(1.0, c[i] * E["amb"] * E["tint"][i]) for i in range(3))


def _h(n):
    """Băm tất định sang [0, 1)."""
    n = (n * 1103515245 + 12345) & 0x7FFFFFFF
    return n / 2147483647.0


def _poly(ctx, pts, rgb, outline=True, lw=1.5, a=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _c(ctx, rgb, a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _rect(ctx, x, y, w, h, rgb, outline=True, lw=1.5, a=1.0):
    _poly(ctx, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], rgb, outline, lw, a)


def _circle(ctx, x, y, r, rgb, a=1.0):
    ctx.arc(x, y, max(0.3, r), 0, math.tau)
    _c(ctx, rgb, a)
    ctx.fill()


def _seg(ctx, p, q, w, rgb, a=1.0):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(w)
    _c(ctx, rgb, a)
    ctx.move_to(*p)
    ctx.line_to(*q)
    ctx.stroke()


def _sg(E):
    """Hướng bóng: >0 là bóng đổ về bên phải."""
    return (0.5 - E["sun_x"]) * 2.0


def _ground_shadow(ctx, x, base, w, h, E, a=0.42):
    """Bóng đổ hình thang theo hướng nắng và bóng tiếp xúc đậm dưới chân."""
    dx = _sg(E) * E["shadow"] * h * 0.5
    _poly(ctx, [(x - w / 2, base - 2), (x + w / 2, base - 2), (x + w / 2 + dx, base + 6),
                (x - w / 2 + dx, base + 6)], (0.08, 0.06, 0.04), outline=False, a=a * 0.8)
    ctx.save()
    ctx.translate(x, base + 2)
    ctx.scale(w * 0.6, 4)
    ctx.arc(0, 0, 1, 0, math.tau)
    ctx.restore()
    _c(ctx, (0.05, 0.04, 0.03), a)
    ctx.fill()


def _hills(ctx, W, H, u0, base_y, amp, f, color):
    pts = []
    for sx in range(-20, int(W) + 21, 12):
        u = sx + u0
        y = base_y - amp * (0.5 + 0.5 * math.sin(u * f)) - amp * 0.4 * math.sin(u * f * 2.3 + 1.7)
        pts.append((sx, y))
    pts += [(W + 20, H), (-20, H)]
    _poly(ctx, pts, color, outline=False)


def _roof(ctx, cx, y, w, rise, col, lw=1.8):
    """Mái cong có đầu đao; y là mép mái, rise là độ cao đỉnh."""
    ctx.move_to(cx - w / 2, y - rise * 0.10)
    ctx.curve_to(cx - w * 0.36, y - rise * 0.05, cx - w * 0.16, y - rise, cx, y - rise)
    ctx.curve_to(cx + w * 0.16, y - rise, cx + w * 0.36, y - rise * 0.05, cx + w / 2, y - rise * 0.10)
    ctx.line_to(cx + w * 0.46, y + rise * 0.10)
    ctx.line_to(cx - w * 0.46, y + rise * 0.10)
    ctx.close_path()
    _c(ctx, col)
    ctx.fill_preserve()
    ctx.set_line_width(lw)
    _c(ctx, OUTLINE)
    ctx.stroke()
    for k in (1, 2, 3):   # hàng ngói
        yk = y - rise * 0.10 + k * rise * 0.07
        ctx.move_to(cx - w * 0.38, yk)
        ctx.line_to(cx + w * 0.38, yk)
    ctx.set_line_width(0.9)
    _c(ctx, _shade(col, 0.6), 0.55)
    ctx.stroke()
    _rect(ctx, cx - w * 0.05, y - rise - rise * 0.04, w * 0.10, rise * 0.08, GOLD, lw=1.0)
    for sx in (-1, 1):   # đầu đao cong lên
        ex, ey = cx + sx * w * 0.46, y - rise * 0.02
        _seg(ctx, (ex, ey), (ex + sx * w * 0.06, ey - rise * 0.16), 3, _shade(col, 0.8))
        _circle(ctx, ex + sx * w * 0.06, ey - rise * 0.16, rise * 0.06, GOLD)


def _palace(ctx, cx, base, sc, E):
    w, hb = 300 * sc, 90 * sc
    top = base - 14 * sc - hb
    # bệ đá ba bậc
    for k in range(3):
        _rect(ctx, cx - w / 2 - (10 - 4 * k) * sc, base - (14 - 4 * k) * sc, w + (20 - 8 * k) * sc,
              (14 - 4 * k) * sc, _lit(STONE, E) if k == 0 else _shade(_lit(STONE, E), 1 - 0.08 * k), lw=1.2)
    _rect(ctx, cx - w / 2, top, w, hb, _lit(WALL, E))
    for j in range(5):
        x = cx - w / 2 + 20 * sc + j * (w - 40 * sc) / 4
        _rect(ctx, x - 4 * sc, top, 8 * sc, hb, _lit(RED, E), lw=1.0)
    _rect(ctx, cx - 26 * sc, base - 14 * sc - 60 * sc, 52 * sc, 60 * sc, (0.12, 0.08, 0.06), outline=False)
    # bậc thềm và đèn đá hai bên
    _rect(ctx, cx - 30 * sc, base - 14 * sc, 60 * sc, 4 * sc, _shade(_lit(STONE, E), 1.1), lw=0.8)
    for sx in (-1, 1):
        _rect(ctx, cx + sx * (w / 2 + 40 * sc) - 6 * sc, base - 40 * sc, 12 * sc, 40 * sc, _lit(STONE_D, E), lw=1.0)
        _circle(ctx, cx + sx * (w / 2 + 40 * sc), base - 44 * sc, 6 * sc, (1.0, 0.75, 0.3), a=0.4)
    _roof(ctx, cx, top, w * 1.25, 46 * sc, _lit(ROOF, E))
    y2 = top - 46 * sc * 0.6
    _rect(ctx, cx - w * 0.36, y2 - 28 * sc, w * 0.72, 28 * sc, _lit(WALL, E), lw=1.2)
    _roof(ctx, cx, y2, w * 0.92, 34 * sc, _lit(ROOF, E))
    _rect(ctx, cx - 6 * sc, y2 - 34 * sc - 40 * sc, 12 * sc, 6 * sc, _lit(RED, E), outline=False)


def _flag(ctx, x, y, h, t, E):
    _seg(ctx, (x, y), (x, y - h), 3, WOOD)
    w = math.sin(t * 4.0 + x * 0.01) * 5
    col = _lit(RED, E)
    ctx.move_to(x, y - h)
    ctx.curve_to(x + 14, y - h + w, x + 28, y - h - w, x + 44, y - h + w)
    ctx.line_to(x + 44, y - h + 30 + w)
    ctx.curve_to(x + 28, y - h + 30 - w, x + 14, y - h + 30 + w, x, y - h + 30)
    ctx.close_path()
    _c(ctx, col)
    ctx.fill_preserve()
    ctx.set_line_width(1.2)
    _c(ctx, OUTLINE)
    ctx.stroke()
    _rect(ctx, x + 6, y - h + 12, 30, 5, _lit(GOLD, E), outline=False)


def _banyan(ctx, x, base, sc, E):
    trunk = _lit(WOOD, E)
    _ground_shadow(ctx, x, base, 150 * sc, 170 * sc, E)
    # thân chia hai, rễ khí rủ xuống đất
    _seg(ctx, (x - 6 * sc, base), (x - 10 * sc, base - 90 * sc), 26 * sc, trunk)
    _seg(ctx, (x - 10 * sc, base - 90 * sc), (x - 40 * sc, base - 150 * sc), 14 * sc, trunk)
    _seg(ctx, (x - 10 * sc, base - 90 * sc), (x + 20 * sc, base - 140 * sc), 12 * sc, trunk)
    for i in range(7):   # rễ khí
        rx = x - 80 * sc + i * 26 * sc + (_h(i * 3 + 2) - 0.5) * 10 * sc
        _seg(ctx, (rx, base - 150 * sc + _h(i) * 30 * sc), (rx + 2 * sc, base - 2 * sc), 2.5 * sc, trunk, 0.9)
    blobs = [(-48, -160, 44), (-6, -190, 54), (40, -165, 46), (-86, -120, 36), (84, -118, 36),
             (-30, -118, 40), (30, -124, 42), (0, -145, 38)]
    for dx, dy, r in blobs:   # tán lá gồm nhiều lớp đổ khối
        _circle(ctx, x + dx * sc, base + dy * sc, r * sc, _shade(_lit(LEAF_D, E), 0.8))
    for dx, dy, r in blobs:
        _circle(ctx, x + (dx - 6) * sc, base + (dy - 8) * sc, r * sc * 0.72, _lit(LEAF_D, E))
    for dx, dy, r in blobs[:5]:
        _circle(ctx, x + (dx - 10) * sc, base + (dy - 14) * sc, r * sc * 0.38, _lit(LEAF_L, E), 0.9)


def _bamboo(ctx, x, base, height, sc, E):
    col = _lit(BAMBOO, E)
    for j in range(3):
        bx = x + j * 14 * sc
        _seg(ctx, (bx, base), (bx + 3 * sc, base - height * (1 - 0.1 * j)), 6 * sc, col)
        for k in range(1, 7):
            yy = base - height * (1 - 0.1 * j) * k / 7
            _seg(ctx, (bx - 2 * sc, yy), (bx + 5 * sc, yy), 1.2 * sc, _shade(col, 0.6), 0.7)


def _house(ctx, x, base, w, h, E, thatch, lantern):
    sg = 1 if E["sun_x"] < 0.5 else -1
    _ground_shadow(ctx, x, base, w, h, E)
    wall = _lit(WALL, E)
    xr = x + sg * w / 2
    _poly(ctx, [(xr, base - h), (xr + sg * w * 0.18, base - h - w * 0.06),
                (xr + sg * w * 0.18, base - w * 0.06), (xr, base)], _shade(wall, 0.72))
    _rect(ctx, x - w / 2, base - h, w, h, wall)
    _rect(ctx, x - w * 0.12, base - h * 0.42, w * 0.24, h * 0.42, (0.12, 0.08, 0.06), outline=False)
    if thatch:
        _poly(ctx, [(x - w * 0.62, base - h + 4), (x, base - h - w * 0.42), (x + w * 0.62, base - h + 4)],
              _lit((0.58, 0.46, 0.24), E))
        for k in range(1, 5):
            yy = base - h - w * 0.42 + k * w * 0.09
            _seg(ctx, (x - w * 0.5, yy), (x + w * 0.5, yy), 1, _shade((0.58, 0.46, 0.24), 0.6), 0.5)
    else:
        _roof(ctx, x, base - h + 6, w * 1.25, w * 0.34, _lit(ROOF, E), lw=1.4)
    if lantern:
        lx, ly = x + sg * w * 0.30, base - h + 14
        _circle(ctx, lx, ly, 22, (1.0, 0.75, 0.3), a=0.22)
        _rect(ctx, lx - 6, ly - 8, 12, 16, RED, lw=1.0)


def _props(ctx, x, base, s, E):
    """Đạo cụ cổng thành: bia đá, trống trận, giá binh khí, cờ lệnh."""
    _ground_shadow(ctx, x, base, 50 * s, 40 * s, E, a=0.35)
    # bia đá (rùa đội bia)
    _rect(ctx, x - 26 * s, base - 14 * s, 52 * s, 14 * s, _lit(STONE_D, E), lw=1.0)
    _rect(ctx, x - 12 * s, base - 46 * s, 24 * s, 34 * s, _lit(STONE, E), lw=1.2)
    _seg(ctx, (x - 6 * s, base - 40 * s), (x + 6 * s, base - 40 * s), 1.2 * s, _shade(STONE, 0.6), 0.8)
    # trống trận
    tx = x + 70 * s
    _rect(ctx, tx - 12 * s, base - 30 * s, 24 * s, 16 * s, _lit(WOOD, E), lw=1.0)
    _rect(ctx, tx - 16 * s, base - 46 * s, 32 * s, 16 * s, _lit(RED, E), lw=1.2)
    _seg(ctx, (tx - 14 * s, base - 38 * s), (tx + 14 * s, base - 38 * s), 1, GOLD, 0.8)
    # giá binh khí
    gx = x + 130 * s
    _seg(ctx, (gx - 16 * s, base), (gx - 16 * s, base - 52 * s), 3 * s, WOOD)
    _seg(ctx, (gx + 16 * s, base), (gx + 16 * s, base - 52 * s), 3 * s, WOOD)
    _seg(ctx, (gx - 18 * s, base - 40 * s), (gx + 18 * s, base - 40 * s), 2.5 * s, WOOD)
    for k in range(3):
        sx = gx - 10 * s + k * 10 * s
        _seg(ctx, (sx, base - 40 * s), (sx + 2 * s, base - 84 * s), 2 * s, _lit((0.75, 0.75, 0.78), E))
    # cờ lệnh nhỏ
    _flag(ctx, x - 60 * s, base - 20 * s, 60 * s, 0.0, E)


# ---------------------------------------------------------------- các lớp
def _sky(ctx, W, H, t, E):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *E["top"])
    g.add_color_stop_rgb(1, *E["bot"])
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()
    if E["stars"] > 0:
        for i in range(60):
            x, y = _h(i * 3 + 11) * W, _h(i * 5 + 7) * H * 0.55
            r = 0.6 + _h(i * 11 + 3) * 1.4
            a = E["stars"] * (0.5 + 0.5 * math.sin(t * 2.0 + i))
            if a > 0.02:
                _circle(ctx, x, y, r, (1, 1, 0.95), a)
    sx, sy = E["sun_x"] * W, E["sun_y"] * H
    R = 0.05 * H
    for rr, aa in ((4.0, 0.08), (2.2, 0.16), (1.0, 1.0)):
        _circle(ctx, sx, sy, R * rr, E["sun"], aa)
    if E["moon"]:
        _circle(ctx, sx + R * 0.4, sy - R * 0.2, R * 0.2 + 2, E["top"], 1.0)
    cloud = _mix((1, 1, 1), E["bot"], 0.25)
    for i in range(4):
        cx = ((i * 0.31 * W + t * 12 * (0.6 + 0.2 * i)) % (W + 300)) - 150
        cy = H * (0.16 + 0.07 * (i % 2))
        _cumulus(ctx, cx + 2 * H / 720, cy + 26 * H / 720, 118 * H / 720, _lit(cloud, E),
                 _lit(_mix(cloud, E["top"], 0.3), E), a=0.85)
    if E["stars"] < 0.5:
        for i in range(3):
            bx = (i * 0.2 * W + t * 25) % W
            by = H * (0.25 + 0.03 * i)
            _seg(ctx, (bx - 8, by - 3), (bx, by), 1.5, (0.2, 0.2, 0.25), 0.8)
            _seg(ctx, (bx, by), (bx + 8, by - 3), 1.5, (0.2, 0.2, 0.25), 0.8)


def _far(ctx, W, H, off, s, t, E):
    haze = _mix((0.52, 0.58, 0.64), E["haze"], 0.55)
    _hills(ctx, W, H, off + 500, H * 0.60, 0.045 * H, 0.0021, haze)
    _hills(ctx, W, H, off, H * 0.64, 0.03 * H, 0.0034, _mix((0.62, 0.68, 0.70), E["haze"], 0.6))
    P = 760 * s
    for i in range(-1, int(W / P) + 2):
        x = i * P - (off % P)
        k = i % 3
        base = H * 0.66
        if k == 0:
            _rect(ctx, x + P * 0.3, base - 30 * s, 110 * s, 30 * s, _lit((0.62, 0.62, 0.64), E), outline=False)
            _roof(ctx, x + P * 0.3 + 55 * s, base - 30 * s, 150 * s, 28 * s, _lit((0.42, 0.40, 0.42), E), lw=0)
        elif k == 1:
            for j in range(4):
                tw = (50 - 10 * j) * s
                ty = base - 20 * s - j * 26 * s
                _rect(ctx, x + P * 0.6 - tw / 2, ty - 18 * s, tw, 18 * s, _lit((0.66, 0.66, 0.66), E), outline=False)
                _roof(ctx, x + P * 0.6, ty, tw * 1.5, 8 * s, _lit((0.42, 0.40, 0.42), E), lw=0)
        else:
            for j in range(5):
                _circle(ctx, x + P * 0.1 + j * 18 * s, base - 8 * s, 16 * s, _lit((0.36, 0.46, 0.40), E), 0.9)


def _mid(ctx, W, H, off, s, t, E):
    yb = H * 0.78
    # sông Hồng: bờ đá, mặt nước và vệt phản chiếu
    pts = []
    for sx in range(-20, int(W) + 21, 14):
        u = sx + off
        pts.append((sx, H * 0.66 + 6 * s * math.sin(u * 0.01)))
    pts += [(W + 20, H * 0.73), (-20, H * 0.73)]
    _poly(ctx, pts, _lit(WATER, E), outline=False)
    _poly(ctx, [(-20, H * 0.66), (W + 20, H * 0.66), (W + 20, H * 0.67), (-20, H * 0.67)],
          _shade(_lit(STONE, E), 0.9), outline=False)
    for i in range(14):
        rx = (_h(i * 7 + 3) * W - t * 20) % W
        ry = H * 0.69 + (i % 3) * 4 * s
        _seg(ctx, (rx, ry), (rx + 26 * s, ry), 1.2, (1, 1, 1), 0.3)
        _seg(ctx, (rx + 4 * s, ry + 6 * s), (rx + 22 * s, ry + 6 * s), 1.0, _shade(_lit(WATER, E), 1.3), 0.35)
    P = 300 * s
    wall_h = 0.13 * H
    PP = 1100 * s
    for i in range(-1, int(W / PP) + 2):
        if i % 2 == 0:
            _palace(ctx, i * PP - (off % PP) + PP * 0.5, yb - wall_h, 1.0 * s, E)
    for i in range(-1, int(W / P) + 2):
        x = i * P - (off % P)
        _rect(ctx, x, yb - wall_h, P + 1, wall_h, _lit(EARTH, E), lw=1.2)
        _rect(ctx, x, yb - wall_h * 0.35, P + 1, wall_h * 0.35, _shade(_lit(EARTH, E), 0.8), outline=False)
        if i % 4 == 2:
            cx = x + P / 2
            _rect(ctx, cx - P * 0.18, yb - wall_h * 0.6, P * 0.36, wall_h * 0.6, (0.12, 0.08, 0.06), outline=False)
            _roof(ctx, cx, yb - wall_h - 2 * s, P * 1.1, 26 * s, _lit(ROOF, E))
            _flag(ctx, cx + P * 0.42, yb - wall_h - 26 * s, 70 * s, t, E)
            _props(ctx, cx - P * 0.3, yb - 2 * s, s, E)
        for m in range(6):
            _rect(ctx, x + m * P / 6 + 2, yb - wall_h - 10 * s, P / 6 - 6, 10 * s, _lit(EARTH, E), lw=1.0)
    H_P = 320 * s
    for i in range(-1, int(W / H_P) + 2):
        x = i * H_P - (off % H_P)
        k = i % 5
        if k in (0, 2):
            _house(ctx, x + H_P * 0.5, yb + 0.02 * H, 90 * s, 70 * s, E, thatch=(k == 2),
                   lantern=E["stars"] > 0.5)
        elif k == 3:
            _banyan(ctx, x + H_P * 0.5, yb + 0.03 * H, 1.0 * s, E)


def _near(ctx, W, H, off, s, t, E):
    P = 700 * s
    for i in range(-1, int(W / P) + 2):
        x = i * P - (off % P)
        for j in range(3):
            bx = x + 60 * s + j * 120 * s
            _seg(ctx, (bx, 0), (bx + 6 * s, H * 0.33 - j * 20 * s), 5 * s, _lit(BAMBOO, E))
            sway = math.sin(t * 1.5 + i + j) * 10 * s
            for side in (-1, 1):
                tipx = bx + side * 55 * s + sway
                tipy = H * 0.26 - j * 14 * s
                _poly(ctx, [(bx, H * 0.10), (tipx, tipy), (bx + side * 4 * s, H * 0.14)], _lit(LEAF_D, E), lw=1)
    g = cairo.LinearGradient(0, H * 0.90, 0, H)
    gc = _lit(EARTH, E)
    g.add_color_stop_rgb(0, *_shade(gc, 1.1))
    g.add_color_stop_rgb(1, *_shade(gc, 0.7))
    ctx.set_source(g)
    ctx.rectangle(0, H * 0.90, W, H * 0.10)
    ctx.fill()
    PS = 150 * s
    for i in range(-1, int(W / PS) + 2):
        x = i * PS - (off % PS) + _h(i) * 30 * s
        y = H * (0.94 + 0.02 * _h(i * 3 + 1))
        _rect(ctx, x, y, 60 * s, 10 * s, _lit(STONE, E), lw=1.0)
        for k in range(3):
            gx = x + 70 * s + k * 9 * s
            _seg(ctx, (gx, H), (gx + 4 * s, H - 18 * s), 2.2 * s, _lit(LEAF_L, E), 0.9)
    for i in range(6):
        lx = (_h(i * 13 + 5) * W + off * 0.2) % W
        _circle(ctx, lx, H * (0.92 + 0.07 * _h(i)), 3 * s, _lit((0.7, 0.45, 0.2), E), 0.8)


_LAYER_FN = {"sky": _sky, "far": _far, "mid": _mid, "near": _near}


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC36 vào khung W x H. layer: sky|far|mid|near|all; cam_x (m); tod: dawn|morning|noon|dusk|night."""
    E = TOD.get(tod, TOD["morning"])
    s = H / 720.0
    names = META["layers"] if layer == "all" else [layer]
    for name in names:
        fn = _LAYER_FN.get(name)
        if fn is None:
            continue
        off = cam_x * PX_PER_M * PAR[name]
        ctx.save()
        if name == "sky":
            fn(ctx, W, H, t, E)
        else:
            fn(ctx, W, H, off, s, t, E)
        ctx.restore()
