# -*- coding: utf-8 -*-
"""V07 - Cung tre (vũ khí tầm xa), vẽ kiểu cắt giấy bằng cairo.

Gốc (0,0) = chỗ cầm (giữa thân cung). Hướng sang phải = phía trước.
100 đơn vị = 1,8 m. Cung nằm trong mặt phẳng đứng, dây quay về phía người bắn.
anim: idle | walk | run | draw (giương) | shoot / attack / bow (giương rồi bắn).
state: normal | burning | broken.
"""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "V07", "ten": "Cung tre", "length_m": 1.4, "kind": "weapon"}

TAU = math.tau
R = 48.0                     # bán kính cong của cung
HALF = 0.95                  # nửa góc cung khi nghỉ (rad)
ARROW = 62.0                 # chiều dài mũi tên
LIGHT = (-0.6, -0.8)         # hướng tới nguồn sáng (buổi sáng, từ trên-trái)
SHADOW_OFF = (-LIGHT[0] * 6.0, -LIGHT[1] * 6.0)   # bóng đổ ngược hướng sáng
SHADOW_A = 0.32
BAMBOO = (0.55, 0.62, 0.28)
WOOD = (0.86, 0.76, 0.50)
IRON = (0.75, 0.75, 0.78)
HORN = (0.85, 0.80, 0.62)
STRING = (0.90, 0.88, 0.80)


def _ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3.0 - 2.0 * x)


def _limb_pt(a, pull):
    """Điểm trên cung ứng với tham số a in [-1, 1] (âm = nhánh trên).
    Tâm cung ở (-R, 0). Khi giương, cung cong thêm."""
    ang = a * (HALF + 0.10 * pull)
    return (-R + R * math.cos(ang), R * math.sin(ang))


def _pass(ctx, pts, widths, ox, oy, k, wadd, rgb, alpha=1.0, side=(0.0, 0.0)):
    """Vẽ từng đoạn với bề rộng thay đổi (thuôn dần về ngọn)."""
    ctx.set_line_cap(1)
    for i, w in enumerate(widths):
        p, q = pts[i], pts[i + 1]
        ctx.set_line_width(w * k + wadd)
        ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], alpha)
        ctx.move_to(p[0] + ox + side[0], p[1] + oy + side[1])
        ctx.line_to(q[0] + ox + side[0], q[1] + oy + side[1])
        ctx.stroke()


def _shadow_seg(ctx, p, q, w):
    """Bóng đổ của một đoạn thẳng: cùng alpha SHADOW_A với mọi bóng khác."""
    _pass(ctx, [p, q], [w], SHADOW_OFF[0], SHADOW_OFF[1], 1.0, 0.0, (0, 0, 0), SHADOW_A)


def _shadow_poly(ctx, pts):
    """Bóng đổ của một đa giác: tô đặc với alpha SHADOW_A."""
    ctx.move_to(pts[0][0] + SHADOW_OFF[0], pts[0][1] + SHADOW_OFF[1])
    for p in pts[1:]:
        ctx.line_to(p[0] + SHADOW_OFF[0], p[1] + SHADOW_OFF[1])
    ctx.close_path()
    ctx.set_source_rgba(0, 0, 0, SHADOW_A)
    ctx.fill()


def _limb(ctx, a0, a1, pull, shadow=False, scorch=0.0):
    """Một nhánh cung: viền, thân, dải sáng (trên-trái), dải tối (dưới-phải), mắt tre."""
    n = 14
    pts = [_limb_pt(a0 + (a1 - a0) * i / n, pull) for i in range(n + 1)]
    widths = [6.5 - 4.3 * abs(a0 + (a1 - a0) * (i + 0.5) / n) for i in range(n)]
    if shadow:
        _pass(ctx, pts, widths, SHADOW_OFF[0], SHADOW_OFF[1], 1.0, 2.0, (0, 0, 0), SHADOW_A * 0.6)
        _pass(ctx, pts, widths, SHADOW_OFF[0], SHADOW_OFF[1], 1.0, 0.0, (0, 0, 0), SHADOW_A)
        return
    _pass(ctx, pts, widths, 0, 0, 1.0, 2.6, OUTLINE)
    base = mix(BAMBOO, (0.18, 0.10, 0.04), scorch)
    _pass(ctx, pts, widths, 0, 0, 1.0, 0.0, base)
    _pass(ctx, pts, widths, 0, 0, 0.30, 0.0, mix(base, (1, 1, 0.85), 0.50), side=(-0.9, -1.4))
    _pass(ctx, pts, widths, 0, 0, 0.34, 0.0, shade(base, 0.52), side=(1.3, 1.5))
    for f in (0.30, 0.68):
        a = a0 + (a1 - a0) * f
        p = _limb_pt(a - 0.02, pull); q = _limb_pt(a + 0.02, pull)
        tx, ty = q[0] - p[0], q[1] - p[1]
        L = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / L, tx / L
        c = _limb_pt(a, pull)
        h = 3.6 - 1.6 * abs(a)
        node_col = shade(base, 0.40)
        _seg(ctx, (c[0] - nx * h, c[1] - ny * h), (c[0] + nx * h, c[1] + ny * h), 2.0,
             node_col, outline=False)
        _seg(ctx, (c[0] - nx * h - 0.8, c[1] - ny * h - 0.8), (c[0] + nx * h - 0.8, c[1] + ny * h - 0.8),
             0.8, mix(base, (1, 1, 0.9), 0.45), outline=False)


def _string(ctx, top, nock, bottom, slack=False, shadow=False):
    ctx.set_line_cap(1)
    if shadow:
        ctx.move_to(top[0] + SHADOW_OFF[0], top[1] + SHADOW_OFF[1])
        ctx.line_to(nock[0] + SHADOW_OFF[0], nock[1] + SHADOW_OFF[1])
        ctx.line_to(bottom[0] + SHADOW_OFF[0], bottom[1] + SHADOW_OFF[1])
        ctx.set_line_width(1.4)
        ctx.set_source_rgba(0, 0, 0, SHADOW_A)
        ctx.stroke()
        return
    ctx.move_to(*top)
    ctx.line_to(*nock)
    ctx.line_to(*bottom)
    ctx.set_line_width(1.6 if slack else 1.2)
    ctx.set_source_rgba(0.05, 0.04, 0.03, 0.35)
    ctx.stroke_preserve()
    ctx.set_source_rgba(STRING[0], STRING[1], STRING[2], 1.0)
    ctx.set_line_width(1.0)
    ctx.stroke()


def _arrow(ctx, nock_x, dx, alpha, trim, burning, ph, shadow=False):
    """Mũi tên: thân gỗ hai tông, rãnh nock, lông hai mặt đậm hơn, đầu sắt có sống giữa."""
    x0 = nock_x + dx
    x1 = x0 + ARROW
    if shadow:
        _pass(ctx, [(x0, 0.0), (x1, 0.0)], [2.6], SHADOW_OFF[0], SHADOW_OFF[1], 1.0, 1.0, (0, 0, 0), SHADOW_A)
        return
    feather = mix((0.95, 0.93, 0.88), trim, 0.30)
    _seg(ctx, (x0, 0.0), (x1 - 8, 0.0), 2.4, WOOD)
    _seg(ctx, (x0 + 1, -0.7), (x1 - 9, -0.7), 0.7, mix(WOOD, (1, 1, 0.9), 0.45), outline=False)
    _seg(ctx, (x0 + 1, 0.9), (x1 - 9, 0.9), 0.8, shade(WOOD, 0.6), outline=False)
    # gờ nock: hai má kẹp dây
    _poly(ctx, [(x0 - 0.5, -2.6), (x0 + 2.5, -2.6), (x0 + 2.5, 2.6), (x0 - 0.5, 2.6)], shade(WOOD, 0.45), lw=0.9)
    _seg(ctx, (x0 + 0.5, 0.0), (x0 + 1.5, 0.0), 1.0, trim, outline=False)
    # lông: cánh trên sáng, cánh dưới tối, rộng để đọc được
    _poly(ctx, [(x0 + 2, 0.0), (x0 + 12, -8.0), (x0 + 17, 0.0)], mix(feather, (1, 1, 1), 0.25), lw=1.0)
    _poly(ctx, [(x0 + 2, 0.0), (x0 + 12, 8.0), (x0 + 17, 0.0)], shade(feather, 0.7), lw=1.0)
    _seg(ctx, (x0 + 3, 0.0), (x0 + 14, 0.0), 0.8, shade(feather, 0.5), outline=False)
    # đầu sắt: mặt sáng trên, mặt tối dưới, sống giữa
    _poly(ctx, [(x1 - 11, -3.8), (x1, 0.0), (x1 - 11, 0.0)], mix(IRON, (1, 1, 1), 0.3), lw=1.1)
    _poly(ctx, [(x1 - 11, 0.0), (x1, 0.0), (x1 - 11, 3.8)], shade(IRON, 0.6), lw=1.1)
    _seg(ctx, (x1 - 10, 0.0), (x1 - 1, 0.0), 0.7, mix(IRON, (1, 1, 1), 0.6), outline=False)
    if burning:
        for i in range(4):
            r = 7.0 - i * 1.4 + 1.6 * math.sin(ph * TAU * 3 + i)
            fy = math.sin(ph * TAU * 2 + i * 1.3) * 2.0
            col = mix((1.0, 0.92, 0.35), (0.9, 0.22, 0.05), i / 3.0)
            _circle(ctx, x1 + 3 + i * 4.0, fy, max(1.5, r), col, outline=False)


def _grip(ctx, trim, cord, tassel, ph, sway, shadow=False):
    """Tay cầm: đệm da, quấn dây chéo có dải sáng/tối, gờ nock, tua đỏ rủ xuống."""
    tx = 3.0 + 1.5 * sway
    if shadow:
        _shadow_poly(ctx, [(-4.5, -6.0), (4.5, -6.0), (4.5, 6.0), (-4.5, 6.0)])
        _shadow_seg(ctx, (2.0, 6.0), (tx, 21.0), 2.4)
        return
    _poly(ctx, [(-5.0, -7.0), (5.0, -7.0), (5.0, 7.0), (-5.0, 7.0)], shade(cord, 0.75), lw=1.2)
    _poly(ctx, [(-4.5, -6.0), (4.5, -6.0), (4.5, 6.0), (-4.5, 6.0)], cord, lw=1.0)
    for dy in (-4.5, -1.5, 1.5, 4.5):
        _seg(ctx, (-4.5, dy - 1.8), (4.5, dy + 1.8), 1.2, shade(cord, 0.55), outline=False)
        _seg(ctx, (-4.5, dy - 2.9), (4.5, dy + 0.7), 0.6, mix(cord, (1, 1, 0.9), 0.45), outline=False)
    _seg(ctx, (-3.2, -5.0), (-3.2, 5.0), 1.2, mix(cord, (1, 1, 0.9), 0.40), outline=False)
    _seg(ctx, (3.4, -5.0), (3.4, 5.0), 1.6, shade(cord, 0.5), outline=False)
    _seg(ctx, (-5.5, -6.5), (5.5, -6.5), 1.6, trim, outline=False)
    _seg(ctx, (-5.5, 6.5), (5.5, 6.5), 1.6, trim, outline=False)
    _seg(ctx, (2.0, 7.0), (tx, 21.0), 2.2, tassel)
    _circle(ctx, tx, 22.5, 2.6, tassel, lw=1.0)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    cord = mix(trim, (0.25, 0.15, 0.08), 0.45)
    tassel = hex2rgb(kit.get("mau_co", "#B71C1C"))
    if anim in ("attack", "bow"):
        anim = "shoot"
    burning = state == "burning"
    broken = state == "broken"
    scorch = 0.35 if burning else 0.0

    pull, nocked, arrow_dx, arrow_alpha = 0.0, False, 0.0, 0.0
    tilt, bob, sway = 0.0, 0.0, math.sin(TAU * ph)
    arrow_visible = False
    if anim == "draw":
        pull = _ease(min(1.0, ph / 0.9)); nocked = True
    elif anim == "shoot":
        if ph < 0.55:
            pull = _ease(min(1.0, ph / 0.5)); nocked = True
        else:
            pull = max(0.0, 1.0 - (ph - 0.55) / 0.08)
            arrow_dx = (ph - 0.55) * 600.0
            arrow_alpha = max(0.0, min(1.0, 1.0 - (arrow_dx - 200.0) / 100.0))
            arrow_visible = arrow_alpha > 0.01
    elif anim in ("walk", "run"):
        tilt = (0.20 if anim == "run" else 0.12) * math.sin(TAU * ph)
        bob = (3.0 if anim == "run" else 1.5) * abs(math.sin(TAU * ph))
    else:  # idle
        tilt = 0.03 * sway

    tip_x = -R * (1.0 - math.cos(HALF + 0.10 * pull))
    nock_x = tip_x - 30.0 * pull

    ctx.save()
    ctx.translate(0.0, -bob)
    ctx.rotate(tilt)

    # --- bóng đổ (cùng alpha SHADOW_A, lệch theo ánh sáng) ---
    if not broken:
        _limb(ctx, -1.0, 0.0, pull, shadow=True)
        _limb(ctx, 0.0, 1.0, pull, shadow=True)
        top_s, bot_s = _limb_pt(-1.0, pull), _limb_pt(1.0, pull)
        _string(ctx, top_s, (nock_x, 0.0), bot_s, shadow=True)
    else:
        _limb(ctx, 0.0, 1.0, 0.0, shadow=True)
        _limb(ctx, 0.0, -0.62, 0.0, shadow=True)
    _grip(ctx, trim, cord, tassel, ph, sway, shadow=True)
    if nocked:
        _arrow(ctx, nock_x, 0.0, 1.0, trim, False, ph, shadow=True)
    if arrow_visible:
        _arrow(ctx, nock_x, arrow_dx, 1.0, trim, False, ph, shadow=True)

    # --- thân cung ---
    if broken:
        _limb(ctx, 0.0, 1.0, 0.0, scorch=scorch)
        _limb(ctx, 0.0, -0.62, 0.0, scorch=scorch)
        ctx.save()
        ctx.translate(-7.0, -11.0); ctx.rotate(0.45)
        _limb(ctx, -0.62, -1.0, 0.0, scorch=scorch)
        ctx.restore()
        p0 = _limb_pt(-0.62, 0.0)
        _seg(ctx, p0, (p0[0] + 2.0, p0[1] + 1.5), 1.2, (0.12, 0.08, 0.04), outline=False)
        top = (p0[0] + 6.0, p0[1] + 2.0)
        bottom = _limb_pt(1.0, 0.0)
        _string(ctx, top, (tip_x + 6.0, 8.0), bottom, slack=True)
    else:
        _limb(ctx, -1.0, 0.0, pull, scorch=scorch)
        _limb(ctx, 0.0, 1.0, pull, scorch=scorch)
        top, bottom = _limb_pt(-1.0, pull), _limb_pt(1.0, pull)
        _string(ctx, top, (nock_x, 0.0), bottom)
        for tp in (top, bottom):
            _circle(ctx, tp[0], tp[1], 2.6, HORN, lw=1.0)
            _circle(ctx, tp[0] - 0.8, tp[1] - 0.8, 0.9, mix(HORN, (1, 1, 1), 0.5), outline=False)

    # --- tay cầm ---
    _grip(ctx, trim, cord, tassel, ph, sway)

    # --- mũi tên ---
    if nocked:
        _arrow(ctx, nock_x, 0.0, 1.0, trim, burning, ph)
    if arrow_visible:
        ctx.push_group()
        _arrow(ctx, nock_x, arrow_dx, 1.0, trim, burning, ph)
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(arrow_alpha)

    # --- cháy khi không có mũi tên: lửa bốc ở ngọn cung ---
    if burning and not (nocked or arrow_visible):
        for tp in (_limb_pt(-1.0, pull), _limb_pt(1.0, pull)):
            for i in range(3):
                r = 6.0 - i * 1.5 + 1.2 * math.sin(ph * TAU * 3 + i)
                col = mix((1.0, 0.92, 0.35), (0.9, 0.22, 0.05), i / 2.0)
                _circle(ctx, tp[0] - 3.0 * i, tp[1] - 4.0 - 2.5 * i, max(1.2, r), col, outline=False)
    ctx.restore()
