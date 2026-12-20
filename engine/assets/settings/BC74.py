# -*- coding: utf-8 -*-
"""BC74 - Đại Đô (triều Nguyên): nội cảnh điện lớn, thảm lông.
Cắt giấy 2D bằng cairo, bốn lớp sky/far/mid/near có thị sai (far 5%, mid 25%, near 100%).
Chỉ dùng math, random.Random có seed, cairo và helper của engine.rig.
Không chữ Latin trên trang phục; không đọc file, không mạng."""
import math
import random

import cairo

from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix, OUTLINE

META = {"id": "BC74", "ten": "Đại Đô (triều Nguyên)", "layers": ["sky", "far", "mid", "near"]}

TAU = math.tau
_R = random.Random(74)
STARS = [(_R.random(), _R.random() * 0.45, 0.4 + 0.6 * _R.random()) for _ in range(40)]
CLOUDS = [(_R.random(), 0.08 + 0.2 * _R.random(), 0.7 + 0.6 * _R.random(), 0.5 + 0.5 * _R.random())
          for _ in range(6)]
TUFTS = [(_R.random(), _R.random(), _R.random()) for _ in range(50)]
PINES = [(_R.random(), 0.10 + 0.08 * _R.random(), 0.8 + 0.4 * _R.random()) for _ in range(14)]

VERM = (0.62, 0.15, 0.12)
VERM_D = (0.40, 0.09, 0.08)
VERM_L = (0.74, 0.24, 0.17)
GOLD = (0.86, 0.68, 0.28)
WOOD = (0.32, 0.19, 0.11)
WOOD_D = (0.20, 0.11, 0.07)
LAPIS = (0.14, 0.27, 0.50)
INDIGO = (0.16, 0.18, 0.36)
PORC = (0.93, 0.94, 0.92)
FELT = (0.50, 0.12, 0.10)
FLOOR = (0.46, 0.43, 0.38)
SHADOW_RGB = (0.10, 0.06, 0.04)
PINE = (0.16, 0.30, 0.20)
HILL = (0.30, 0.40, 0.42)
HILL2 = (0.38, 0.48, 0.48)
LEAF = (0.22, 0.42, 0.24)

PX_PER_M = 30.0
PARALLAX = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}
FLOOR_Y = 0.80

TOD = {
    "dawn": {"sky": ((0.98, 0.78, 0.66), (0.80, 0.74, 0.86), (0.42, 0.46, 0.66)),
             "sun": 0.12, "elev": 0.35, "light": (1.0, 0.80, 0.55), "la": 0.22, "amb": 0.85},
    "morning": {"sky": ((0.80, 0.90, 0.98), (0.96, 0.92, 0.84), (0.98, 0.90, 0.78)),
                "sun": 0.22, "elev": 0.55, "light": (1.0, 0.93, 0.78), "la": 0.28, "amb": 1.0},
    "noon": {"sky": ((0.62, 0.80, 0.96), (0.86, 0.93, 1.0), (0.95, 0.97, 1.0)),
             "sun": 0.50, "elev": 0.95, "light": (1.0, 0.98, 0.90), "la": 0.30, "amb": 1.05},
    "dusk": {"sky": ((0.45, 0.35, 0.55), (0.92, 0.50, 0.30), (1.0, 0.72, 0.40)),
             "sun": 0.90, "elev": 0.30, "light": (1.0, 0.55, 0.30), "la": 0.35, "amb": 0.75},
    "night": {"sky": ((0.03, 0.05, 0.14), (0.08, 0.10, 0.24), (0.16, 0.18, 0.32)),
              "sun": 0.78, "elev": 0.0, "light": (1.0, 0.70, 0.40), "la": 0.0, "amb": 0.42},
}


# ---------------------------------------------------------------- tiện ích
def _rect(ctx, x0, y0, x1, y1, rgb, lw=0.0):
    _poly(ctx, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], rgb, outline=lw > 0, lw=lw or 2.0)


def _poly_a(ctx, pts, rgb, a):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.fill()


def _lines(ctx, segs, w, rgb, a=1.0):
    """Vẽ nhiều đoạn thẳng bằng một lệnh stroke (nhanh)."""
    for p, q in segs:
        ctx.move_to(*p)
        ctx.line_to(*q)
    ctx.set_line_width(w)
    ctx.set_line_cap(0)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.stroke()


def _shadow(ctx, bx, by, h, w, lean, k):
    dx = lean * h * 0.45 * k
    dy = h * 0.08 * k
    _poly_a(ctx, [(bx - w / 2, by), (bx + w / 2, by), (bx + w / 2 + dx, by + dy), (bx - w / 2 + dx, by + dy)],
            SHADOW_RGB, 0.38)


def _contact(ctx, x, y, w):
    _poly_a(ctx, [(x - w, y - 2), (x + w, y - 2), (x + w * 0.8, y + 3), (x - w * 0.8, y + 3)], SHADOW_RGB, 0.45)


def _column(ctx, x, top, base, w, H, lean, k):
    if k > 0:
        _shadow(ctx, x, base, base - top, w, lean, k)
    _rect(ctx, x - w / 2, top, x + w / 2, base, VERM, 2.0)
    _rect(ctx, x - w / 2, top, x - w * 0.15, base, VERM_D, 0)
    _rect(ctx, x + w * 0.22, top, x + w * 0.34, base, VERM_L, 0)  # vệt sáng bên phải
    _rect(ctx, x - w * 0.8, base - 0.03 * H, x + w * 0.8, base, GOLD, 2.0)
    _rect(ctx, x - w * 0.5, base - 0.1 * H, x + w * 0.5, base - 0.085 * H, GOLD, 1.0)  # đai vàng
    _rect(ctx, x - w * 1.1, top + 0.035 * H, x + w * 1.1, top + 0.06 * H, WOOD_D, 1.2)
    for j in range(4):
        bx = x - w * 0.9 + j * w * 0.6
        _rect(ctx, bx, top + 0.06 * H, bx + w * 0.3, top + 0.085 * H, GOLD, 1.2)
        _rect(ctx, bx - w * 0.1, top + 0.085 * H, bx + w * 0.4, top + 0.10 * H, VERM_D, 1.0)
    _rect(ctx, x - w * 0.8, top, x + w * 0.8, top + 0.035 * H, GOLD, 2.0)


def _vase(ctx, x, base, s):
    prof = [(-0.35, 0), (0.35, 0), (0.5, -0.45), (0.22, -0.75), (0.18, -0.95),
            (-0.18, -0.95), (-0.22, -0.75), (-0.5, -0.45)]
    pts = [(x + px * s, base + py * s) for px, py in prof]
    _poly(ctx, pts, PORC, lw=1.6)
    _poly_a(ctx, [(x - 0.5 * s, base - 0.45 * s), (x - 0.2 * s, base - 0.7 * s), (x - 0.2 * s, base - 0.1 * s),
                  (x - 0.35 * s, base)], (0.5, 0.55, 0.62), 0.5)
    _seg(ctx, (x - 0.45 * s, base - 0.3 * s), (x + 0.45 * s, base - 0.3 * s), 0.09 * s, LAPIS, outline=False)


def _potted(ctx, x, base, s):
    _contact(ctx, x, base, 0.22 * s)
    _poly(ctx, [(x - 0.25 * s, base - 0.25 * s), (x + 0.25 * s, base - 0.25 * s),
                (x + 0.18 * s, base), (x - 0.18 * s, base)], VERM_D, lw=1.5)
    _rect(ctx, x - 0.27 * s, base - 0.28 * s, x + 0.27 * s, base - 0.22 * s, GOLD, 1.0)
    _seg(ctx, (x, base - 0.28 * s), (x - 0.05 * s, base - 0.9 * s), 0.05 * s, WOOD, outline=False)
    for dx, dy, r in ((0, -1.05, 0.38), (-0.3, -0.85, 0.28), (0.3, -0.8, 0.3), (0.05, -1.35, 0.26)):
        _circle(ctx, x + dx * s, base + dy * s, r * s, LEAF, lw=1.2)
    _circle(ctx, x + 0.12 * s, base - 1.1 * s, 0.14 * s, mix(LEAF, (1, 1, 0.6), 0.35), outline=False)


def _brazier(ctx, x, y, s, glow):
    if glow > 0:
        g = cairo.RadialGradient(x, y, 0, x, y, s * 6)
        g.add_color_stop_rgba(0, 1.0, 0.6, 0.2, 0.55 * glow)
        g.add_color_stop_rgba(1, 1.0, 0.5, 0.1, 0.0)
        ctx.set_source(g)
        ctx.arc(x, y, s * 6, 0, TAU)
        ctx.fill()
    _contact(ctx, x, y + 0.8 * s, 1.0 * s)
    _poly(ctx, [(x - s, y), (x + s, y), (x + 0.6 * s, y - 0.5 * s), (x - 0.6 * s, y - 0.5 * s)], GOLD, lw=1.5)
    _rect(ctx, x - 0.15 * s, y, x + 0.15 * s, y + 0.8 * s, WOOD_D)
    if glow > 0:
        _circle(ctx, x, y - 0.6 * s, 0.35 * s, (1.0, 0.7, 0.25), outline=False)


# ---------------------------------------------------------------- lớp trời
def _sky(ctx, W, H, t, cfg, tod):
    top, mid, low = cfg["sky"]
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *top)
    g.add_color_stop_rgb(0.55, *mid)
    g.add_color_stop_rgb(1, *low)
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()
    if tod == "night":
        for fx, fy, b in STARS:
            ctx.rectangle(fx * W, fy * H, 1.5 + b, 1.5 + b)
        ctx.set_source_rgba(1, 1, 0.95, 0.85)
        ctx.fill()
        _circle(ctx, 0.78 * W, 0.16 * H, 0.035 * H, (0.95, 0.95, 0.88), outline=False)
        return
    sx = cfg["sun"] * W
    sy = H * (0.36 - 0.22 * cfg["elev"])
    lc = cfg["light"]
    glow = cairo.RadialGradient(sx, sy, 0, sx, sy, 0.25 * H)
    glow.add_color_stop_rgba(0, lc[0], lc[1], lc[2], 0.75)
    glow.add_color_stop_rgba(1, lc[0], lc[1], lc[2], 0.0)
    ctx.set_source(glow)
    ctx.arc(sx, sy, 0.25 * H, 0, TAU)
    ctx.fill()
    _circle(ctx, sx, sy, 0.045 * H, (1.0, 0.97, 0.85), outline=False)
    cc = mix(low, (1, 1, 1), 0.7)
    ctx.set_source_rgb(*cc)
    for fx, fy, sc, sp in CLOUDS:
        cx = ((fx * W + t * sp * 18.0) % (1.6 * W)) - 0.3 * W
        cy = fy * H
        r = 0.035 * H * sc
        for dx, dy, rr in ((0, 0, 1.0), (r * 0.9, -r * 0.3, 0.8), (-r * 0.8, -r * 0.2, 0.7)):
            ctx.new_sub_path()
            ctx.arc(cx + dx, cy + dy, r * rr, 0, TAU)
    ctx.fill()


# ---------------------------------------------------------------- lớp xa
def _scenery(ctx, W, H, off, cfg, tod):
    """Hai lớp đồi và rừng tùng, chỉ lộ qua cửa sổ."""
    for col, amp, ph, y0 in ((mix(HILL2, cfg["light"], 0.1 * cfg["la"]), 0.03, 0.6, 0.38),
                             (mix(HILL, cfg["light"], 0.12 * cfg["la"]), 0.05, 1.7, 0.44)):
        ctx.move_to(-0.4 * W + off, 0.56 * H)
        for i in range(0, 12):
            ctx.line_to(-0.4 * W + off + i * 0.15 * W, y0 * H - amp * H * math.sin(i * ph * 2.7 + ph))
        ctx.line_to(1.4 * W + off, 0.56 * H)
        ctx.close_path()
        ctx.set_source_rgb(*col)
        ctx.fill()
    for fx, hh, dk in PINES:
        x = off + fx * 1.6 * W - 0.3 * W
        base = 0.5 * H
        top = base - hh * H * 2.2 * dk
        pc = shade(PINE, 0.9 + 0.2 * (dk - 1))
        _poly(ctx, [(x, top), (x + 0.022 * W * dk, base), (x - 0.022 * W * dk, base)], pc, outline=False)
        _poly(ctx, [(x, top + 0.03 * H), (x + 0.016 * W * dk, base - 0.03 * H), (x - 0.016 * W * dk, base - 0.03 * H)],
              shade(pc, 0.8), outline=False)


def _far(ctx, W, H, off, cfg, tod):
    fy = FLOOR_Y * H
    lean = (0.5 - cfg["sun"]) * 2
    x0, x1 = -0.4 * W + off, 1.4 * W + off
    _scenery(ctx, W, H, off, cfg, tod)
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    ctx.new_path()
    ctx.rectangle(x0, 0.12 * H, x1 - x0, fy - 0.12 * H)
    wins = []
    for i in range(-2, 7):
        wx = off + W * (0.06 + i * 0.2)
        wins.append(wx)
        ctx.rectangle(wx, 0.2 * H, 0.1 * W, 0.32 * H)
    ctx.set_source_rgb(*VERM_D)
    ctx.fill()
    ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
    segs = []
    for wx in wins:
        wr, wb = wx + 0.1 * W, 0.52 * H
        for k in range(1, 4):
            xx = wx + 0.1 * W * k / 4
            segs.append(((xx, 0.2 * H), (xx, wb)))
            yy = 0.2 * H + 0.32 * H * k / 4
            segs.append(((wx, yy), (wr, yy)))
    _lines(ctx, segs, 2.5, WOOD)
    frame = []
    for wx in wins:
        wr, wb = wx + 0.1 * W, 0.52 * H
        frame += [((wx, 0.2 * H), (wr, 0.2 * H)), ((wx, wb), (wr, wb)),
                  ((wx, 0.2 * H), (wx, wb)), ((wr, 0.2 * H), (wr, wb))]
    _lines(ctx, frame, 5, WOOD)
    for i in range(-2, 7):
        bx = off + W * (0.16 + i * 0.2)
        _rect(ctx, bx, 0.15 * H, bx + 0.05 * W, 0.72 * H, INDIGO, 1.5)
        _rect(ctx, bx + 0.004 * W, 0.15 * H + 4, bx + 0.046 * W, 0.15 * H + 10, GOLD)
        _seg(ctx, (bx + 0.025 * W, 0.3 * H), (bx + 0.025 * W, 0.7 * H), 2, GOLD, outline=False)
    for i in range(-3, 9):
        for j in range(3):
            ctx.new_sub_path()
            ctx.arc(off + W * i * 0.1 + 0.05 * W, 0.58 * H + j * 0.04 * H, 2.0, 0, TAU)
    ctx.set_source_rgb(*GOLD)
    ctx.fill()
    _rect(ctx, x0, 0, x1, 0.12 * H, WOOD_D, 1.5)
    for i in range(-2, 8):
        bx = off + W * (i * 0.25)
        _rect(ctx, bx, 0.02 * H, bx + 0.05 * W, 0.11 * H, WOOD, 1.5)
        _circle(ctx, bx + 0.025 * W, 0.065 * H, 0.012 * H, GOLD, outline=False)
    _rect(ctx, x0, fy, x1, H + 4, FLOOR, 0)
    vpx, vpy = W * 0.5 + off, fy - 0.1 * H
    fl = [((vpx, vpy), (W * 0.5 + k * 0.18 * W + off, H + 4)) for k in range(-10, 11)]
    fl += [((x0, fy + (H - fy) * s), (x1, fy + (H - fy) * s)) for s in (0.15, 0.4, 0.7)]
    _lines(ctx, fl, 1.3, shade(FLOOR, 0.78))
    la = cfg["la"]
    if la > 0:
        far_y = fy + 0.12 * H
        for wx in wins:
            yb = 0.52 * H
            sh = lean * (far_y - yb) * 0.5
            _poly_a(ctx, [(wx, yb), (wx + 0.1 * W, yb), (wx + 0.1 * W + sh, far_y), (wx + sh, far_y)],
                    cfg["light"], la * 0.75)


# ---------------------------------------------------------------- lớp giữa
def _mid(ctx, W, H, off, cfg, tod):
    fy = FLOOR_Y * H
    lean = (0.5 - cfg["sun"]) * 2
    k = 0.0 if tod == "night" else (0.5 + 0.8 * (1 - cfg["elev"]))
    glow = 1.0 if tod == "night" else 0.0
    for px in (0.2, 0.8):
        _column(ctx, off + px * W, 0.03 * H, fy, 0.05 * W, H, lean, k)
    dx0, dx1 = off + 0.36 * W, off + 0.64 * W
    if k > 0:
        _shadow(ctx, (dx0 + dx1) / 2, fy, 0.07 * H, dx1 - dx0, lean, k)
    _rect(ctx, dx0 - 0.02 * W, fy - 0.03 * H, dx1 + 0.02 * W, fy, VERM_D, 2.0)  # bậc thềm phụ
    _rect(ctx, dx0, fy - 0.07 * H, dx1, fy, VERM, 2.0)
    _rect(ctx, dx0, fy - 0.07 * H, dx1, fy - 0.06 * H, GOLD, 1.5)
    cx = off + 0.5 * W
    _rect(ctx, cx - 0.06 * W, fy - 0.26 * H, cx + 0.06 * W, fy - 0.2 * H, INDIGO, 1.5)
    _rect(ctx, cx - 0.09 * W, fy - 0.2 * H, cx + 0.09 * W, fy - 0.07 * H, VERM, 1.5)
    _rect(ctx, cx - 0.09 * W, fy - 0.2 * H, cx - 0.06 * W, fy - 0.07 * H, VERM_D, 0)
    _rect(ctx, cx - 0.1 * W, fy - 0.3 * H, cx + 0.1 * W, fy - 0.27 * H, GOLD, 1.5)
    for sgn in (-1, 1):
        _seg(ctx, (cx + sgn * 0.09 * W, fy - 0.2 * H), (cx + sgn * 0.09 * W, fy - 0.12 * H), 5, GOLD)
        _circle(ctx, cx + sgn * 0.09 * W, fy - 0.2 * H, 0.012 * H, (0.9, 0.5, 0.2), outline=False)
    for px in (0.04, 0.96):
        _potted(ctx, off + px * W, fy, 0.09 * H)
    for vx in (0.12, 0.88):
        x = off + vx * W
        _contact(ctx, x, fy - 0.05 * H + 0.5, 0.04 * H)
        _rect(ctx, x - 0.03 * W, fy - 0.05 * H, x + 0.03 * W, fy, WOOD, 1.5)
        _vase(ctx, x, fy - 0.05 * H, 0.06 * H)
    for bx in (0.32, 0.68):
        _brazier(ctx, off + bx * W, fy - 0.02 * H, 0.025 * H, glow)
    for tx in (0.28, 0.72):
        x = off + tx * W
        _rect(ctx, x - 0.05 * W, fy - 0.08 * H, x + 0.05 * W, fy - 0.07 * H, VERM, 1.5)
        _rect(ctx, x - 0.04 * W, fy - 0.07 * H, x - 0.035 * W, fy, WOOD_D, 0)
        _rect(ctx, x + 0.035 * W, fy - 0.07 * H, x + 0.04 * W, fy, WOOD_D, 0)


# ---------------------------------------------------------------- lớp gần
def _near(ctx, W, H, off, cfg, tod):
    ry = 0.9 * H
    k = 0.0 if tod == "night" else (0.5 + 0.8 * (1 - cfg["elev"]))
    lean = (0.5 - cfg["sun"]) * 2
    _rect(ctx, -0.2 * W + off, ry, 1.2 * W + off, H + 10, FELT, 0)
    _seg(ctx, (-0.2 * W + off, ry), (1.2 * W + off, ry), 3, GOLD, outline=False)
    _seg(ctx, (-0.2 * W + off, ry + 0.025 * H), (1.2 * W + off, ry + 0.025 * H), 3, INDIGO, outline=False)
    _seg(ctx, (-0.2 * W + off, ry + 0.045 * H), (1.2 * W + off, ry + 0.045 * H), 2, GOLD, outline=False)
    for i in range(-2, 16):
        cxm = off + W * i * 0.09
        ctx.new_sub_path()
        ctx.arc(cxm, ry + 0.07 * H, 0.011 * H, 0, TAU)
    ctx.set_source_rgb(*GOLD)
    ctx.fill()
    for i in range(-2, 16):
        ctx.new_sub_path()
        ctx.arc(off + W * i * 0.09 + 0.045 * W, ry + 0.07 * H, 0.006 * H, 0, TAU)
    ctx.set_source_rgb(*INDIGO)
    ctx.fill()
    tc = mix(FELT, (1, 1, 1), 0.15)
    tf = []
    for fx, fy2, fz in TUFTS:
        x = -0.2 * W + off + fx * 1.4 * W
        y = ry + 0.02 * H + fy2 * (H - ry)
        tf.append(((x, y), (x + 2 + 2 * fz, y - 4 - 3 * fz)))
    _lines(ctx, tf, 1.2, tc)
    for px in (0.035, 0.965):
        _column(ctx, off + px * W, -0.05 * H, ry + 0.03 * H, 0.06 * W, H, lean, k)
    _vase(ctx, off + 0.09 * W, ry + 0.02 * H, 0.09 * H)
    if k > 0:
        _shadow(ctx, off + 0.09 * W, ry + 0.02 * H, 0.09 * H, 0.1 * W, lean, k * 0.6)
    _brazier(ctx, off + 0.91 * W, ry + 0.04 * H, 0.03 * H, 1.0 if tod == "night" else 0.0)
    # tối góc: hai dải gradient tuyến tính (rẻ hơn gradient radial toàn khung)
    for x0, x1 in ((0, 0.12 * W), (W, 0.88 * W)):
        vg = cairo.LinearGradient(x0, 0, x1, 0)
        vg.add_color_stop_rgba(0, 0.05, 0.02, 0.02, 0.28)
        vg.add_color_stop_rgba(1, 0.05, 0.02, 0.02, 0.0)
        ctx.set_source(vg)
        ctx.rectangle(min(x0, x1), 0, abs(x1 - x0), H)
        ctx.fill()


# ---------------------------------------------------------------- điểm vào
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC74. layer: sky|far|mid|near|all; cam_x: độ lệch máy (m); tod: dawn|morning|noon|dusk|night."""
    if tod not in TOD:
        tod = "morning"
    cfg = TOD[tod]
    names = META["layers"] if layer == "all" else ([layer] if layer in META["layers"] else [])
    for name in names:
        off = -cam_x * PX_PER_M * PARALLAX[name]
        ctx.save()
        ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        if name == "sky":
            _sky(ctx, W, H, t, cfg, tod)
        elif name == "far":
            _far(ctx, W, H, off, cfg, tod)
        elif name == "mid":
            _mid(ctx, W, H, off, cfg, tod)
        else:
            _near(ctx, W, H, off, cfg, tod)
        ctx.restore()
    if layer == "all":
        a = max(0.0, 1.0 - cfg["amb"]) * 0.5
        if a > 0:
            ctx.set_source_rgba(0.05, 0.06, 0.16, a)
            ctx.rectangle(0, 0, W, H)
            ctx.fill()
