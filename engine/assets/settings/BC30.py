# -*- coding: utf-8 -*-
"""BC30 - Thành Ung Châu (P17): thành cao trên sông Ung, nhìn từ phía Đại Việt.
Kiểu cắt giấy 2D bằng cairo: mảng màu phẳng, viền nâu sẫm nhẹ, bóng đổ theo giờ.
Chỉ dùng math và cairo. Không đọc file, không mạng, không random toàn cục."""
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

META = {"id": "BC30", "ten": "Thành Ung Châu", "layers": ["sky", "far", "mid", "near"]}

OUTLINE = (0.10, 0.07, 0.05)
PX_PER_M = 8.0
PAR = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}
TAU = math.tau

TOD = {
    "dawn":    {"phase": 0.0, "top": "#4A5A86", "bot": "#F4B58A", "lit": (1.0, 0.82, 0.66),
                "sh": (0.55, 0.50, 0.62), "sun": "#FFD59A", "far": "#7D7F9A", "mist": "#F7D4B8",
                "river": "#8E8C96"},
    "morning": {"phase": 0.25, "top": "#5DA6DB", "bot": "#D3EBF6", "lit": (1.0, 0.97, 0.90),
                "sh": (0.60, 0.66, 0.78), "sun": "#FFF2C2", "far": "#7C9AA8", "mist": "#E6F2F4",
                "river": "#6F9DB0"},
    "noon":    {"phase": 0.5, "top": "#2F7FCB", "bot": "#BFE2F5", "lit": (1.0, 1.0, 0.95),
                "sh": (0.62, 0.70, 0.84), "sun": "#FFFFF0", "far": "#6F9A8E", "mist": "#D9EEF5",
                "river": "#5C9AB5"},
    "dusk":    {"phase": 1.0, "top": "#3A3262", "bot": "#EE8A62", "lit": (1.0, 0.75, 0.55),
                "sh": (0.50, 0.40, 0.55), "sun": "#FF9A55", "far": "#6E5A6E", "mist": "#F2A77E",
                "river": "#8A6C78"},
    "night":   {"phase": None, "top": "#0A1030", "bot": "#27355E", "lit": (0.42, 0.48, 0.72),
                "sh": (0.30, 0.34, 0.50), "sun": "#E8EEFF", "far": "#2A3350", "mist": "#3B4670",
                "river": "#26324F"},
}


# ---------------------------------------------------------------- tiện ích
def _hex(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _mul(a, m):
    return tuple(min(1.0, a[i] * m[i]) for i in range(3))


def _shade(a, k):
    return tuple(min(1.0, a[i] * k) for i in range(3))


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _poly(ctx, pts, rgb, a=1.0, line=None, lw=1.2):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _c(ctx, rgb, a)
    if line is None:
        ctx.fill()
    else:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, line, 0.7)
        ctx.stroke()


def _rect(ctx, x, y, w, h, rgb, a=1.0, line=None, lw=1.2):
    _poly(ctx, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], rgb, a, line, lw)


def _disk(ctx, x, y, r, rgb, a=1.0):
    ctx.arc(x, y, r, 0, TAU)
    _c(ctx, rgb, a)
    ctx.fill()


def _line(ctx, p, q, w, rgb, a=1.0):
    ctx.set_line_cap(1)
    ctx.set_line_width(w)
    _c(ctx, rgb, a)
    ctx.move_to(*p)
    ctx.line_to(*q)
    ctx.stroke()


def _pal(tod, W, H):
    d = TOD.get(tod, TOD["morning"])
    ph = d["phase"]
    night = ph is None
    if night:
        e, sdx, L, sx, sy = 0.25, 0.4, 0.5, W * 0.72, H * 0.2
    else:
        e = math.sin(math.pi * ph)
        sdx = (0.5 - ph) * 2.0
        L = 0.25 + 0.9 * (1 - e)
        sx, sy = W * (0.12 + 0.76 * ph), H * (0.5 - 0.34 * e)
    P = {k: (_hex(v) if isinstance(v, str) else v) for k, v in d.items()}
    P.update(night=night, sdx=sdx, L=L, sx=sx, sy=sy, sun_left=sdx >= 0,
             sha=0.22 if night else 0.55)
    return P


def _ground_shadow(ctx, x, yb, w, h, P, k=1.0):
    """Bóng đổ phẳng trên mặt đất theo vector nắng; đáy nằm sát chân khối."""
    dx = P["sdx"] * P["L"] * h * 0.9
    dy = h * 0.07
    pts = [(x, yb - 2), (x + w, yb - 2), (x + w + dx, yb + dy), (x + dx, yb + dy)]
    _poly(ctx, pts, (0.08, 0.06, 0.04), min(0.9, P["sha"] * k))


def _block(ctx, x, y, w, h, base, P, depth=12, lw=1.2):
    """Khối có mặt sáng và mặt tối đổ khối theo hướng nắng; cạnh được nắng có viền sáng."""
    lit = _mul(base, P["lit"])
    dk = _shade(_mul(base, P["sh"]), 0.9)
    _rect(ctx, x, y, w, h, lit, line=OUTLINE, lw=lw)
    if P["sun_left"]:
        _poly(ctx, [(x + w, y), (x + w + depth * 0.6, y - depth * 0.4),
                    (x + w + depth * 0.6, y + h - depth * 0.4), (x + w, y + h)], dk, line=OUTLINE, lw=lw)
        _line(ctx, (x, y + 1), (x + w, y + 1), 1.5, _mix(lit, (1, 1, 1), 0.35), 0.8)
    else:
        _poly(ctx, [(x, y), (x - depth * 0.6, y - depth * 0.4),
                    (x - depth * 0.6, y + h - depth * 0.4), (x, y + h)], dk, line=OUTLINE, lw=lw)
        _line(ctx, (x, y + 1), (x + w, y + 1), 1.5, _mix(lit, (1, 1, 1), 0.35), 0.8)


def _roof(ctx, cx, y, hw, rise, P):
    """Mái ngói Hán: đầu mái vểnh, hàng ngói và diềm sáng."""
    tile = _mul((0.19, 0.20, 0.25), P["lit"])
    pts = [(cx - hw - 24, y - 4), (cx - hw * 0.72, y - rise), (cx + hw * 0.72, y - rise),
           (cx + hw + 24, y - 4), (cx + hw, y + 4), (cx - hw, y + 4)]
    _poly(ctx, pts, tile, line=OUTLINE, lw=1.5)
    for k in range(1, 4):
        yy = y - rise + 4 + k * 8
        _line(ctx, (cx - hw * 0.72, yy), (cx + hw * 0.72, yy), 1.6, _mix(tile, (1, 1, 1), 0.22), 0.7)
    _line(ctx, (cx - hw - 18, y - 1), (cx + hw + 18, y - 1), 2, _shade(tile, 0.6))
    # ánh nắng lên đỉnh mái phía được chiếu
    sgn = -1 if P["sun_left"] else 1
    _line(ctx, (cx - hw * 0.72, y - rise + 1), (cx + hw * 0.72, y - rise + 1), 2,
          _mix(tile, P["lit"], 0.5), 0.7)


def _lantern(ctx, x, y, P, night):
    col = _mul((0.85, 0.18, 0.12), P["lit"])
    _line(ctx, (x, y - 8), (x, y), 1, OUTLINE)
    _poly(ctx, [(x - 5, y), (x + 5, y), (x + 6, y + 12), (x - 6, y + 12)], col, line=OUTLINE, lw=0.8)
    if night:
        _disk(ctx, x, y + 6, 14, (1.0, 0.7, 0.3), 0.25)


def _pavilion(ctx, cx, yb, w, h, rise, P, night_glow=False):
    """Lầu canh hai tầng: thân gỗ, cửa sổ cột đỏ, hiên, đèn lồng, mái ngói."""
    body = (0.62, 0.55, 0.46)
    _ground_shadow(ctx, cx - w / 2 - 8, yb, w + 8, h, P, 0.9)
    _block(ctx, cx - w / 2, yb - h, w, h, body, P)
    red = _mul((0.55, 0.15, 0.12), P["lit"])
    n = max(2, int(w // 36))
    for i in range(n):
        wx = cx - w / 2 + 10 + i * (w - 20) / max(1, n - 1) - 5
        _rect(ctx, wx, yb - h * 0.72, 10, h * 0.32, (0.10, 0.08, 0.07))
        if night_glow:
            _disk(ctx, wx + 5, yb - h * 0.56, 6, (1.0, 0.8, 0.4), 0.45)
        _rect(ctx, wx - 3, yb - h * 0.72, 3, h * 0.32, red)
    _rect(ctx, cx - w / 2 - 8, yb - 6, w + 16, 8, _mul((0.40, 0.36, 0.32), P["lit"]), line=OUTLINE)
    _lantern(ctx, cx - w / 2 + 4, yb - h * 0.76, P, night_glow)
    _lantern(ctx, cx + w / 2 - 4, yb - h * 0.76, P, night_glow)
    _roof(ctx, cx, yb - h, w / 2, rise, P)


def _flag(ctx, x, y, t, P, ph):
    """Cờ đỏ viền vàng, không có chữ."""
    top = (x, y - 74)
    _line(ctx, (x, y), top, 3, (0.30, 0.22, 0.14))
    w = math.sin(TAU * (t * 0.8 + ph)) * 6
    red = _mul((0.64, 0.15, 0.11), P["lit"])
    _poly(ctx, [top, (x + 26, top[1] + 4 + w), (x + 52, top[1] - w),
                (x + 56, top[1] + 30 + w), (x + 30, top[1] + 34 - w), (x, top[1] + 30)],
          red, line=OUTLINE, lw=1.0)
    _line(ctx, (x + 4, top[1] + 16), (x + 50, top[1] + 16 + w * 0.5), 2, _mul((0.9, 0.7, 0.25), P["lit"]))


def _weapon_rack(ctx, x, yb, P):
    """Giá binh khí: khung gỗ và ba ngọn giáo cắm nghiêng."""
    wood = _mul((0.38, 0.26, 0.16), P["lit"])
    _ground_shadow(ctx, x - 6, yb, 46, 14, P, 0.7)
    for k in range(3):
        xx = x + k * 14
        _line(ctx, (xx, yb), (xx - 6, yb - 66), 2.4, wood)
        _poly(ctx, [(xx - 8, yb - 66), (xx - 6, yb - 82), (xx - 4, yb - 66)],
              _mul((0.75, 0.75, 0.78), P["lit"]), line=OUTLINE, lw=0.6)
    _rect(ctx, x - 6, yb - 6, 40, 6, wood, line=OUTLINE, lw=0.8)


def _drum(ctx, x, yb, P):
    """Trống trận trên giá gỗ."""
    hide = _mul((0.70, 0.40, 0.22), P["lit"])
    _ground_shadow(ctx, x - 16, yb, 32, 12, P, 0.7)
    _line(ctx, (x - 10, yb), (x - 14, yb - 10), 3, _shade(hide, 0.5))
    _line(ctx, (x + 10, yb), (x + 14, yb - 10), 3, _shade(hide, 0.5))
    _rect(ctx, x - 18, yb - 40, 36, 30, _mul((0.55, 0.22, 0.12), P["lit"]), line=OUTLINE, lw=1.0)
    _disk(ctx, x, yb - 40, 18, _mul((0.85, 0.72, 0.45), P["lit"]))
    ctx.save(); ctx.translate(x, yb - 40); ctx.scale(1.0, 0.35)
    ctx.arc(0, 0, 18, 0, TAU); ctx.restore()
    _c(ctx, _mix(hide, (1, 1, 1), 0.2)); ctx.set_line_width(1.2); ctx.stroke()


def _crates(ctx, x, yb, P):
    """Thùng gỗ và bao gạo chất đống, bóng đổ rõ."""
    wood = _mul((0.52, 0.36, 0.20), P["lit"])
    _ground_shadow(ctx, x - 10, yb, 88, 40, P, 0.8)
    _block(ctx, x, yb - 26, 34, 26, (0.52, 0.36, 0.20), P, depth=6, lw=1.0)
    _block(ctx, x + 36, yb - 20, 30, 20, (0.52, 0.36, 0.20), P, depth=5, lw=1.0)
    _poly(ctx, [(x + 6, yb - 40), (x + 28, yb - 40), (x + 30, yb - 26), (x + 4, yb - 26)],
          _mul((0.80, 0.72, 0.52), P["lit"]), line=OUTLINE, lw=0.9)


# ---------------------------------------------------------------- lớp
def _sky(ctx, W, H, t, P, off):
    g = cairo.LinearGradient(0, 0, 0, H * 0.62)
    g.add_color_stop_rgb(0, *P["top"])
    g.add_color_stop_rgb(1, *P["bot"])
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()
    if P["night"]:
        for i in range(70):
            x = (i * 0.6180339 * W * 3.7) % W
            y = (i * 0.3819 * H * 2.9) % (H * 0.5)
            a = 0.45 + 0.45 * math.sin(t * 2.5 + i * 1.7)
            _disk(ctx, x, y, 1.5, (1, 1, 0.92), a)
    sx, sy, r = P["sx"], P["sy"], H * 0.035
    gr = cairo.RadialGradient(sx, sy, 0, sx, sy, r * 7)
    sc = P["sun"]
    gr.add_color_stop_rgba(0, sc[0], sc[1], sc[2], 0.5)
    gr.add_color_stop_rgba(1, sc[0], sc[1], sc[2], 0.0)
    ctx.set_source(gr)
    ctx.arc(sx, sy, r * 7, 0, TAU)
    ctx.fill()
    _disk(ctx, sx, sy, r, sc)
    if P["night"]:
        _disk(ctx, sx + r * 0.45, sy - r * 0.2, r * 0.85, P["top"], 0.9)
        return
    cl = _mix(P["bot"], (1, 1, 1), 0.78)
    shade_cl = _mul(cl, P["sh"])
    for bx, by, s, sp in ((0.15, 0.06, 1.0, 0.004), (0.55, 0.04, 0.8, 0.006),
                          (0.82, 0.10, 1.2, 0.003), (0.35, 0.13, 0.6, 0.008)):
        x = ((bx * W + t * sp * W * 60) % (W + 600)) - 300
        y = by * H
        _cumulus(ctx, x - 9 * s, y + 28 * s, 92 * s, cl, shade_cl, a=0.95)


def _far(ctx, W, H, t, P, off):
    """Núi đá vôi: đỉnh tròn, nửa khuất tối, sương ở chân."""
    yb = H * 0.5
    period = W * 1.6
    base = P["far"]
    lit_far = _mul(base, P["lit"])
    shade_far = _shade(lit_far, 0.78)
    o = off % period
    for k in range(-1, 3):
        for i in range(8):
            wx = i * period / 7.0 + k * period + ((i * 37) % 11 - 5) * 8
            x = wx - o
            h = H * (0.20 + 0.13 * (((i * 7) % 5) / 4.0))
            w = H * (0.28 + 0.12 * (((i * 3) % 4) / 3.0))
            if x < -w or x > W + w:
                continue
            pts = [(x - w / 2, yb), (x - w * 0.42, yb - h * 0.55), (x - w * 0.30, yb - h * 0.90),
                   (x - w * 0.10, yb - h), (x + w * 0.12, yb - h * 0.97), (x + w * 0.32, yb - h * 0.80),
                   (x + w * 0.44, yb - h * 0.50), (x + w / 2, yb)]
            _poly(ctx, pts, lit_far, line=OUTLINE, lw=1.0)
            if P["sun_left"]:
                dk = [(x - w * 0.10, yb - h), (x + w * 0.12, yb - h * 0.97), (x + w * 0.32, yb - h * 0.80),
                      (x + w * 0.44, yb - h * 0.50), (x + w / 2, yb), (x, yb)]
            else:
                dk = [(x - w / 2, yb), (x - w * 0.42, yb - h * 0.55), (x - w * 0.30, yb - h * 0.90),
                      (x - w * 0.10, yb - h), (x, yb - h * 0.4), (x, yb)]
            _poly(ctx, dk, shade_far, a=0.85)
    g = cairo.LinearGradient(0, yb - H * 0.05, 0, yb + H * 0.08)
    m = P["mist"]
    g.add_color_stop_rgba(0, m[0], m[1], m[2], 0.0)
    g.add_color_stop_rgba(0.5, m[0], m[1], m[2], 0.75)
    g.add_color_stop_rgba(1, m[0], m[1], m[2], 0.0)
    ctx.set_source(g)
    ctx.rectangle(0, yb - H * 0.05, W, H * 0.13)
    ctx.fill()


def _mid(ctx, W, H, t, P, off):
    """Thành đá gạch, cổng, lầu canh, đạo cụ và sông Ung kéo tới đất."""
    cx = W * 0.5 + off
    yw, yb_w = H * 0.46, H * 0.64
    stone = (0.45, 0.42, 0.38)
    brick = (0.66, 0.62, 0.55)
    x0, x1 = -W * 0.4, W * 1.4
    _rect(ctx, x0, yw, x1 - x0, yb_w - yw, _mul(brick, P["lit"]))
    _rect(ctx, x0, H * 0.56, x1 - x0, yb_w - H * 0.56, _mul(stone, P["lit"]))
    _rect(ctx, x0, yw, x1 - x0, H * 0.012, _shade(_mul(brick, P["lit"]), 0.8))
    # bóng chân châu mai đổ xuống mặt tường
    _rect(ctx, x0, yw + H * 0.012, x1 - x0, H * 0.03, (0.10, 0.08, 0.06), 0.22)
    for yy in (0.49, 0.52):
        _line(ctx, (x0, yy * H), (x1, yy * H), 1.0, _shade(brick, 0.6), 0.35)
    for j in range(0, int(x1 - x0), 60):
        xx = x0 + j + (int(j / 60) % 2) * 30
        _line(ctx, (xx, H * 0.465), (xx, H * 0.555), 1.0, _shade(brick, 0.6), 0.3)
    m = int((x1 - x0) // 40)
    for i in range(m):
        _block(ctx, x0 + i * 40, H * 0.415, 24, H * 0.045, brick, P, depth=6, lw=1.0)
    # vòm cổng có khung gỗ, đèn và bóng đổ đậm
    _ground_shadow(ctx, cx - 60, yb_w, 120, H * 0.1, P, 0.9)
    _rect(ctx, cx - 52, H * 0.55, 104, H * 0.09, (0.30, 0.24, 0.18), line=OUTLINE, lw=1.0)
    ctx.arc(cx, H * 0.555, 46, math.pi, TAU)
    _c(ctx, (0.12, 0.10, 0.08))
    ctx.fill()
    _lantern(ctx, cx - 56, H * 0.56, P, P["night"])
    _lantern(ctx, cx + 56, H * 0.56, P, P["night"])
    _pavilion(ctx, cx, yw, 170, H * 0.11, 30, P, night_glow=P["night"])
    _pavilion(ctx, cx, yw - H * 0.11, 110, H * 0.09, 24, P, night_glow=P["night"])
    _flag(ctx, cx + 42, yw - H * 0.20, t, P, 0.0)
    for side in (-1, 1):
        tx = cx + side * W * 0.42
        _pavilion(ctx, tx, yw, 80, H * 0.18, 22, P, night_glow=P["night"])
        _flag(ctx, tx + 20, yw - H * 0.18, t, P, 0.3 * side)
    _weapon_rack(ctx, cx - W * 0.20, yb_w + H * 0.02, P)
    _drum(ctx, cx + W * 0.16, yb_w + H * 0.02, P)
    _crates(ctx, cx - W * 0.30, yb_w + H * 0.03, P)
    # bờ đá và sông kéo tới đường đất
    yq = H * 0.64
    _rect(ctx, x0, yq, x1 - x0, H * 0.04, _mul(stone, P["lit"]))
    _line(ctx, (x0, yq), (x1, yq), 2, _shade(stone, 0.6), 0.6)
    river = _mix(P["river"], P["bot"], 0.22)
    _rect(ctx, x0, H * 0.68, x1 - x0, H * 0.24, river)
    _rect(ctx, x0, H * 0.68, x1 - x0, H * 0.012, _shade(river, 0.7), 0.5)
    for i in range(16):
        rx = ((i * 157.3 + t * 40) % (W + 200)) - 100
        ry = 0.70 * H + (i % 5) * 0.03 * H
        _line(ctx, (rx, ry), (rx + 40, ry), 2, _mix(river, (1, 1, 1), 0.4), 0.35)
    _ground_shadow(ctx, cx - 85, yb_w, 170, yb_w - yw, P, 0.8)


def _tree(ctx, tx, H, P, s=1.0):
    """Cây đa: thân nhiều nhánh, tán cụm có mặt sáng theo nắng và bóng tán trên đất."""
    trunk_c = _mul((0.30, 0.20, 0.14), P["lit"])
    _ground_shadow(ctx, tx - 60 * s, H * 0.96, 120 * s, H * 0.08, P, 0.9)
    trunk = [(tx - 30 * s, H), (tx - 16 * s, H * 0.30), (tx + 16 * s, H * 0.30), (tx + 30 * s, H)]
    _poly(ctx, trunk, trunk_c, line=OUTLINE, lw=1.6)
    _line(ctx, (tx + 12 * s, H * 0.92), (tx + 12 * s, H * 0.34), 5, _shade(trunk_c, 0.6), 0.8)
    for ang, ex in ((-1, -70), (1, 60)):
        _line(ctx, (tx + ang * 14 * s, H * 0.42), (tx + ex * s * 0.6, H * 0.22), 9 * s, trunk_c)
    dark = _mul((0.18, 0.38, 0.20), P["lit"])
    mid = _mul((0.26, 0.50, 0.26), P["lit"])
    light = _mul((0.42, 0.68, 0.34), P["lit"])
    sdir = -1 if P["sun_left"] else 1
    blobs = ((-90, 0.18, 74), (-10, 0.10, 88), (80, 0.20, 70), (-50, 0.32, 62),
             (30, 0.32, 60), (-110, 0.36, 48), (110, 0.36, 44))
    for dx, dy, r in blobs:
        cxx, cyy, rr = tx + dx * s, H * dy, r * (H / 900.0) * s
        _disk(ctx, cxx + sdir * rr * 0.12, cyy + rr * 0.10, rr, OUTLINE, 0.9)
        _disk(ctx, cxx, cyy, rr * 0.96, dark)
        _disk(ctx, cxx - sdir * rr * 0.3, cyy - rr * 0.1, rr * 0.7, mid)
        _disk(ctx, cxx - sdir * rr * 0.45, cyy - rr * 0.35, rr * 0.35, light)


def _bamboo(ctx, rx0, W, H, P, off):
    """Cụm tre: thân có mắt, lá so le; giữ trong khung."""
    base = _mul((0.36, 0.55, 0.22), P["lit"])
    leaf = _mul((0.24, 0.46, 0.22), P["lit"])
    _ground_shadow(ctx, rx0 - 60, H * 0.86, 120, H * 0.1, P, 0.8)
    for i in range(7):
        sx = rx0 + (i - 3) * 22 * (W / 1280.0)
        top = H * (0.22 + ((i * 3) % 4) * 0.04)
        bot = H * 0.86
        _rect(ctx, sx - 6, top, 12, bot - top, base, line=OUTLINE, lw=1.0)
        _rect(ctx, sx + 3, top, 3, bot - top, _shade(base, 0.7), 0.6)
        for k in range(1, 6):
            ny = top + k * (bot - top) / 6
            _line(ctx, (sx - 6, ny), (sx + 6, ny), 1.5, _shade(base, 0.6), 0.9)
        for k in range(3):
            ly = top + 0.04 * H + k * H * 0.06 + (i % 2) * 6
            sg = 1 if (i + k) % 2 == 0 else -1
            _poly(ctx, [(sx, ly), (sx + 40 * sg, ly - 14), (sx + 4 * sg, ly + 9)], leaf, line=OUTLINE, lw=0.8)


def _near(ctx, W, H, t, P, off):
    """Cây, tre, chuối, mép đá khung; giữa dưới vẫn trống."""
    gy = H * 0.90
    ground = _mul((0.35, 0.28, 0.20), P["lit"])
    grass = _mul((0.36, 0.56, 0.24), P["lit"])
    _rect(ctx, -W * 0.2, gy + H * 0.02, W * 1.4, H * 0.12, ground)
    _rect(ctx, -W * 0.2, gy, W * 1.4, H * 0.025, grass)
    tx = W * 0.12 + off
    _tree(ctx, tx, H, P, 1.0)
    leaf_d = _mul((0.20, 0.42, 0.22), P["lit"])
    leaf_l = _mul((0.36, 0.62, 0.30), P["lit"])
    bx, by = W * 0.06 + off * 0.8, H * 0.98
    for a in (-70, -38, -12, 14, 40, 66):
        rad = math.radians(a)
        L = H * 0.34
        tip = (bx + math.sin(rad) * L, by - math.cos(rad) * L)
        nx, ny = math.cos(rad), math.sin(rad)
        mid = (bx + math.sin(rad) * L * 0.5, by - math.cos(rad) * L * 0.5)
        w = H * 0.035
        _poly(ctx, [(bx, by), (mid[0] + nx * w, mid[1] + ny * w), tip,
                    (mid[0] - nx * w, mid[1] - ny * w)], leaf_d, line=OUTLINE, lw=1.0)
        _line(ctx, (bx, by), tip, 1.2, leaf_l, 0.8)
    _bamboo(ctx, W * 0.86 + off, W, H, P, off)
    _poly(ctx, [(W * 0.93 + off, H), (W * 0.9 + off, H * 0.95), (W * 0.94 + off, H * 0.91),
                (W * 1.02 + off, H * 0.94), (W * 1.04 + off, H)],
          _mul((0.50, 0.48, 0.45), P["lit"]), line=OUTLINE, lw=1.5)
    for i in range(0, int(W), 26):
        xx = i + (off % 26)
        hh = 10 + 8 * abs(math.sin(i * 0.37))
        _poly(ctx, [(xx - 6, gy + 4), (xx, gy - hh * 0.4), (xx + 6, gy + 4)], grass, a=0.9)


# ---------------------------------------------------------------- API
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC30. layer: sky|far|mid|near|all; cam_x (m) gây thị sai."""
    P = _pal(tod, W, H)
    names = META["layers"] if layer == "all" else (layer,)
    fns = {"sky": _sky, "far": _far, "mid": _mid, "near": _near}
    for name in names:
        fn = fns.get(name)
        if fn is None:
            continue
        off = -cam_x * PX_PER_M * PAR.get(name, 0.0)
        ctx.save()
        fn(ctx, W, H, t, P, off)
        ctx.restore()
