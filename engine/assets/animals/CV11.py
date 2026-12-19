# -*- coding: utf-8 -*-
"""CV11 - Cò, vạc (bird_crane). Vẽ bằng cairo theo kiểu cắt giấy 2D.

Gốc (0, 0) = điểm chạm đất (bóng của con chim). Chim quay mặt sang phải.
100 đơn vị = 1,8 m. Chim bay ở độ cao 'alt' phía trên gốc.
Chim không mặc quân phục; kit chỉ dùng màu viền để làm vòng chân.
"""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "CV11", "ten": "Cò, vạc", "height_m": 1.2}

TAU = math.tau
WHITE = (0.96, 0.95, 0.92)
WHITE_SH = (0.78, 0.77, 0.76)
WING_TIP = (0.16, 0.16, 0.18)
TAIL = (0.24, 0.24, 0.26)
BEAK = (0.95, 0.74, 0.22)
LEG = (0.30, 0.25, 0.20)
CAP = (0.18, 0.18, 0.20)
SHADOW_RGB = (0.05, 0.04, 0.03)
RIM = (1.0, 0.98, 0.92)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


# ---------------------------------------------------------------- tiện ích
def _ellipse_path(ctx, x, y, rx, ry, rot=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(math.radians(rot))
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()


def _curve(ctx, pts, w, rgb, outline=True):
    """Nét cong bezier 3 bậc: pts = [p0, c1, c2, p3]. Đầu nét tròn."""
    def path():
        ctx.move_to(*pts[0])
        ctx.curve_to(pts[1][0], pts[1][1], pts[2][0], pts[2][1], pts[3][0], pts[3][1])
    ctx.set_line_cap(1)
    if outline:
        path()
        ctx.set_line_width(w + 2.5)
        _c(ctx, OUTLINE)
        ctx.stroke()
    path()
    ctx.set_line_width(w)
    _c(ctx, rgb)
    ctx.stroke()


def _shadow(ctx, alt):
    """Bóng đổ trên đất. Càng cao càng nhạt và nhỏ. Nguồn sáng từ phải nên bóng lệch về trái."""
    k = max(0.0, 1.0 - alt / 110.0)
    rx = 6 + 22 * k
    ry = 2.5 + 4 * k
    ctx.save()
    ctx.translate(-alt * 0.12, 0)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(SHADOW_RGB[0], SHADOW_RGB[1], SHADOW_RGB[2], 0.12 + 0.38 * k)
    ctx.fill()


# ---------------------------------------------------------------- cánh
def _wing_map(root, ang, span, chord):
    """Ánh xạ (t dọc cánh, off ngang mép) -> toạ độ. ang: 0 dựng, 90 xòe ra sau, 180 cụp xuống."""
    a = math.radians(ang)
    d = (-math.sin(a), -math.cos(a))
    p = (-d[1], d[0])

    def at(t, off):
        return (root[0] + d[0] * span * t + p[0] * chord * off,
                root[1] + d[1] * span * t + p[1] * chord * off)
    return at


def _wing_path(ctx, at):
    """Cánh có mép trước cong, mép sau xẻ lông (feather notches)."""
    ctx.move_to(*at(0.0, 0.5))
    c1, c2, e = at(0.4, 0.85), at(0.85, 0.5), at(1.0, 0.1)
    ctx.curve_to(c1[0], c1[1], c2[0], c2[1], e[0], e[1])
    for t, o in ((0.86, -0.22), (0.74, -0.06), (0.60, -0.38), (0.44, -0.2),
                 (0.26, -0.52), (0.0, -0.5)):
        ctx.line_to(*at(t, o))
    ctx.close_path()


def _wing(ctx, root, ang, span, chord, rgb, tip_rgb):
    at = _wing_map(root, ang, span, chord)
    # tô màu gốc, rồi tô phần đầu cánh (t > 0.7) trong vùng cắt của cánh
    ctx.save()
    _wing_path(ctx, at)
    _c(ctx, rgb)
    ctx.fill_preserve()
    ctx.clip()
    _poly(ctx, [at(0.72, 1.2), at(1.4, 1.2), at(1.4, -1.2), at(0.72, -1.2)], tip_rgb, outline=False)
    ctx.restore()
    # viền cánh
    _wing_path(ctx, at)
    ctx.set_line_width(1.8)
    _c(ctx, OUTLINE)
    ctx.stroke()
    # vân lông cánh
    for t in (0.35, 0.6):
        _seg(ctx, at(t, -0.3), at(t + 0.2, -0.22), 1.0, shade(rgb, 0.75), outline=False)


# ---------------------------------------------------------------- tư thế
def _pose(anim, ph):
    """Trả về các thông số hình học cho một khung hình."""
    s = math.sin(TAU * ph)
    if anim == "run":
        f = math.sin(TAU * 2 * ph)
        return dict(alt=78 + 3 * s, pitch=-6, wn=78 + 70 * f, wf=78 - 70 * f,
                    neck=(50, -36), beak=0.5, chord=12, legs=(0.5, 1.4))
    if anim == "walk":
        return dict(alt=66 + 2.5 * s, pitch=-3, wn=80 + 60 * s, wf=80 - 60 * s,
                    neck=(46, -38), beak=0.5, chord=12, legs=(0.0, 1.0))
    if anim == "idle":
        return dict(alt=64 + 1.2 * s, pitch=0, wn=72 + 5 * s, wf=72 + 5 * s,
                    neck=(46, -40 + 1.5 * s), beak=0.0, chord=12, legs=(0.0, 0.8))
    if anim == "attack":
        return dict(alt=72 - 30 * ph, pitch=35, wn=118 + 5 * s, wf=116 - 5 * s,
                    neck=(54, -16), beak=10, chord=9, legs=(0.0, 0.3))
    if anim == "die":
        t = ph
        f = math.sin(TAU * 3 * t) * (1 - 0.5 * t)
        return dict(alt=9 + 56 * (1 - t) ** 1.5, pitch=150 * t,
                    wn=60 + 60 * f, wf=60 - 60 * f,
                    neck=(42, -32 + 20 * t), beak=6, chord=12, legs=(0.7, 0.8))
    if anim == "dead":
        return dict(alt=9, pitch=6, wn=98, wf=104, neck=(50, -8), beak=4, chord=12, legs=(0.0, 0.0))
    return _pose("walk", ph)


def _legs_end(anim, ph):
    """Chân dài của cò/vạc: lúc bay xếp ra sau; lúc lao xuống co lại; lúc chết buông thõng."""
    s = math.sin(TAU * ph)
    if anim == "attack":
        return [(-22, 20), (-20, 24)]
    if anim == "dead":
        return [(-46, 10), (-42, 13)]
    if anim == "die":
        return [(-36 + 4 * s, 26 + 4 * math.cos(TAU * ph)), (-30 - 3 * s, 30)]
    wob = 2.5 * s
    return [(-42 + wob, 20), (-38 - wob, 24)]


# ---------------------------------------------------------------- vẽ chính
def draw(ctx, kit, anim="walk", ph=0.0, rider=None):
    """gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
       anim: idle | walk | run | attack | die | dead ; ph: pha 0..1. rider: hàm vẽ người cưỡi hoặc None
       (nếu có, gọi rider(ctx) sau khi translate tới chỗ ngồi)."""
    ph = ph % 1.0
    band = hex2rgb(kit.get("mau_vien", "#FFC107")) if kit else (1.0, 0.76, 0.03)
    p = _pose(anim, ph)
    alt = p["alt"]
    ctx.save()
    _shadow(ctx, alt)

    ctx.translate(0, -alt)
    if p["pitch"]:
        ctx.rotate(math.radians(p["pitch"]))

    # chân (trước thân để chân dài nằm sau bụng)
    ends = _legs_end(anim, ph)
    hips = [(2, 7), (-3, 7)]
    for (hx, hy), (ex, ey) in zip(hips, ends):
        _seg(ctx, (hx, hy), (ex, ey), 2.2, LEG, outline=False)
        mx, my = hx + (ex - hx) * 0.55, hy + (ey - hy) * 0.55
        _seg(ctx, (mx - 1.0, my - 1.0), (mx + 1.0, my + 1.0), 2.4, band, outline=False)
        # ngón chân ở đầu chân
        _seg(ctx, (ex, ey), (ex - 5, ey + 1.5), 1.6, LEG, outline=False)

    # đuôi
    _poly(ctx, [(-18, -3), (-34, -8), (-37, 0), (-31, 4), (-16, 4)], TAIL, lw=1.6)

    # cánh xa (tối hơn, vẽ sau thân)
    root = (-2, -4)
    _wing(ctx, root, p["wf"], 46, p["chord"], WHITE_SH, shade(WING_TIP, 0.85))

    # thân: tô trắng, bụng tối hơn, viền sáng cạnh trên (nguồn sáng bên phải)
    _ellipse_path(ctx, 0, 0, 24, 11, 0)
    ctx.save()
    ctx.clip()
    _c(ctx, WHITE)
    ctx.rectangle(-30, -14, 60, 16)
    ctx.fill()
    _c(ctx, WHITE_SH)
    ctx.rectangle(-30, 3, 60, 16)
    ctx.fill()
    ctx.restore()
    _ellipse_path(ctx, 0, 0, 24, 11, 0)
    ctx.set_line_width(2)
    _c(ctx, OUTLINE)
    ctx.stroke()
    # viền sáng: cung trên bên phải
    hl = []
    for k in range(7):
        t = math.radians(200 + k * 10)
        hl.append((21.0 * math.cos(t) + 0.5, 9.2 * math.sin(t)))
    for i in range(len(hl) - 1):
        _seg(ctx, hl[i], hl[i + 1], 1.4, RIM, outline=False)

    # người cưỡi (nếu có)
    if rider is not None:
        ctx.save()
        ctx.translate(0, -11)
        rider(ctx)
        ctx.restore()

    # cánh gần
    _wing(ctx, root, p["wn"], 46, p["chord"], WHITE, WING_TIP)

    # cổ hình S và đầu
    ex, ey = p["neck"]
    c1 = (34, -2)
    c2 = (ex - 2, ey + 16)
    _curve(ctx, [(18, -3), c1, c2, (ex, ey)], 6.0, WHITE)
    _curve(ctx, [(18, -4.5), (34, -4), (ex - 3, ey + 14), (ex - 1, ey)], 1.4, RIM, outline=False)
    hx, hy = ex + 1, ey
    _circle(ctx, hx, hy, 4.6, WHITE)
    _circle(ctx, hx - 1.6, hy - 3.0, 2.6, CAP, outline=False)   # chỏm đen
    _poly(ctx, [(hx - 1.5, hy - 2.5), (hx - 6, hy - 1), (hx - 2, hy + 1)], CAP, outline=False)
    # mỏ dài, vàng
    bdy = p["beak"]
    tip = (hx + 25, hy + bdy)
    _poly(ctx, [(hx + 2.5, hy - 2.2), tip, (hx + 2.5, hy + 2.4)], BEAK, lw=1.4)
    _seg(ctx, (hx + 3, hy + 0.2), (hx + 18, hy + bdy * 0.6 + 0.2), 0.8, shade(BEAK, 0.75), outline=False)
    # mắt to, có tròng
    _circle(ctx, hx + 1.6, hy - 1.0, 1.7, (0.05, 0.04, 0.03), outline=False)
    _circle(ctx, hx + 1.2, hy - 1.4, 0.5, (1, 1, 1), outline=False)

    ctx.restore()
