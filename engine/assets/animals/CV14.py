# -*- coding: utf-8 -*-
"""Rùa vàng (CV14) – linh vật truyền thuyết, vẽ kiểu cắt giấy 2D bằng cairo.

Gốc tọa độ = điểm chạm mặt nước/đất dưới tâm mai. Quay mặt sang phải.
Đơn vị: 100 = 1,8 m. Chỉ dùng math, cairo (qua ctx) và engine.rig.
Không random toàn cục, không đọc file, không mạng.
Ánh sáng: nguồn chính từ trên-trái (bóng đổ lệch phải, mặt tối ở dưới-phải).
"""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "CV14", "ten": "Rùa vàng", "height_m": 1.0}

TAU = math.tau
GOLD = (0.93, 0.74, 0.22)
GOLD_LT = (1.00, 0.88, 0.50)
GOLD_DK = (0.62, 0.42, 0.12)
BELLY = (0.90, 0.78, 0.45)
HEAD = (0.66, 0.58, 0.22)
WATER = (0.16, 0.40, 0.48)
FOAM = (0.80, 0.94, 0.95)
SHADOW = (0.05, 0.04, 0.03)
RIM = (1.0, 0.97, 0.85)

WATER_Y = -16.0
PIVOT_Y = -24.0
SHELL_CY = -42.0
SHELL_RX, SHELL_RY = 56.0, 34.0
NECK_BASE = (40.0, -34.0)


def _rgba(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, cx, cy, rx, ry, rgb, rot=0.0, outline=True, lw=2.0, a=1.0):
    """Ellipse đặc, có viền nâu sẫm (hoặc không viền)."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(rot)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _rgba(ctx, rgb, a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _rgba(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _limb(ctx, root, ang, length, col, width=10.0, far=False):
    """Chi bơi: thân chi (có mặt tối dưới-phải) + mái chèo dẹt + 3 móng."""
    end = _pt(root, ang, length)
    dark = shade(col, 0.68)
    _seg(ctx, (root[0] + 2.2, root[1] + 2.2), (end[0] + 2.2, end[1] + 2.2), width, dark, outline=False)
    _seg(ctx, root, end, width, col)
    rot = math.pi / 2 - math.radians(ang)
    _ell(ctx, end[0] + 1.5, end[1] + 1.5, 15.0, 6.5, dark, rot=rot, outline=False)
    _ell(ctx, end[0], end[1], 15.0, 6.5, col, rot=rot, lw=1.8)
    if not far:
        ux, uy = math.cos(rot), math.sin(rot)
        for k in (-1, 0, 1):
            px = end[0] + ux * 14 + (-uy) * k * 4
            py = end[1] + uy * 14 + ux * k * 4
            _seg(ctx, (px - ux * 3, py - uy * 3), (px + ux * 3, py + uy * 3), 1.4,
                 (0.95, 0.92, 0.80), outline=False)


def _shell(ctx, kit):
    """Mai vàng: nền tối - mặt sáng lệch lên trái - viền sáng - vảy lục giác (clip trong mai) - viền kit."""
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    cy = SHELL_CY
    _ell(ctx, 0, cy, SHELL_RX, SHELL_RY, GOLD_DK)
    _ell(ctx, -4, cy - 4, SHELL_RX - 7, SHELL_RY - 7, GOLD)
    _ell(ctx, -18, cy - 13, 22, 9, GOLD_LT, outline=False, a=0.85)
    ctx.save()
    ctx.translate(0, cy)
    ctx.scale(SHELL_RX - 3, SHELL_RY - 3)
    ctx.arc(0, 0, 1, math.pi * 1.05, math.pi * 1.45)
    ctx.restore()
    ctx.set_line_width(2.0)
    _rgba(ctx, RIM, 0.55)
    ctx.stroke()
    # vảy lục giác: giới hạn trong ellipse mai để không tràn viền
    ctx.save()
    ctx.translate(0, cy)
    ctx.scale(SHELL_RX - 9, SHELL_RY - 9)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.clip()
    edge = mix(GOLD_DK, OUTLINE, 0.4)
    centers = [(0, 0), (-20, 0), (20, 0), (-10, -14), (10, -14),
               (-10, 14), (10, 14), (-34, 0), (34, 0), (0, 16), (0, -16)]
    for (x, y) in centers:
        ctx.new_path()
        for k in range(6):
            a = math.radians(30 + 60 * k)
            px = x + 8.0 * math.cos(a)
            py = cy + y + 6.5 * math.sin(a)
            if k == 0:
                ctx.move_to(px, py)
            else:
                ctx.line_to(px, py)
        ctx.close_path()
        ctx.set_line_width(1.2)
        _rgba(ctx, edge)
        ctx.stroke()
    ctx.reset_clip()
    ctx.save()
    ctx.translate(0, cy)
    ctx.scale(SHELL_RX - 1, SHELL_RY - 1)
    ctx.arc(0, 0, 1, 0.12 * math.pi, 0.88 * math.pi)
    ctx.restore()
    ctx.set_line_width(3.0)
    _rgba(ctx, trim)
    ctx.stroke()


def _head(ctx, p, hx, hy):
    # bóng tối dưới-phải, rồi đầu sáng lệch trên-trái
    _circle(ctx, hx + 2, hy + 2, 16, shade(HEAD, 0.7), outline=False)
    _circle(ctx, hx, hy, 15, HEAD)
    _circle(ctx, hx - 4, hy - 6, 6.5, mix(HEAD, (1, 1, 0.9), 0.35), outline=False)
    for dy in (-3, 2):
        _seg(ctx, (hx - 10, hy + dy), (hx + 1, hy + dy + 2), 1.8, GOLD_LT, outline=False)
    _poly(ctx, [(hx + 9, hy - 4), (hx + 22, hy), (hx + 20, hy + 5), (hx + 9, hy + 6)],
          shade(HEAD, 0.85), lw=1.5)
    ex, ey = hx + 5, hy - 4
    if p["eyes_closed"]:
        _seg(ctx, (ex - 3.5, ey), (ex + 3.5, ey), 2.0, OUTLINE, outline=False)
    else:
        _circle(ctx, ex, ey, 4.6, (0.96, 0.94, 0.86), lw=1.2)
        _circle(ctx, ex + 1.0, ey, 2.5, (0.05, 0.03, 0.02), outline=False)
    if p["angry"]:
        _seg(ctx, (ex - 4, ey - 8), (ex + 5, ey - 3), 2.6, OUTLINE, outline=False)
    else:
        _seg(ctx, (ex - 4, ey - 7), (ex + 4, ey - 7), 1.8, OUTLINE, outline=False)
    if not p["eyes_closed"]:
        _seg(ctx, (hx + 9, hy + 5), (hx + 18, hy + 4), 1.5, OUTLINE, outline=False)


def _pose(anim, ph):
    """Các thông số tư thế theo khung hình. ph trong [0, 1)."""
    s = math.sin(TAU * ph)
    c = math.cos(TAU * ph)
    p = dict(dy=0.0, rot=0.0, lean=0.0, lunge=0.0,
             aN=(55.0, -40.0), aF=(55.0, -40.0),
             head=(0.0, 0.0), tail=0.0,
             eyes_closed=False, angry=False, splash=0.0, rip=0.5, lift=0.0)
    if anim in ("walk", "run"):
        amp = 26.0 if anim == "walk" else 40.0
        bob_k = 1.5 if anim == "walk" else 4.5
        p["dy"] = bob_k * abs(s)
        # thân nghiêng nhịp theo bước chân (chìm-nổi nhẹ), đầu lắc ngược pha
        p["lean"] = (1.5 if anim == "walk" else 5.0) * c
        p["rot"] = math.radians((0.8 if anim == "walk" else 2.0) * s)
        p["aN"] = (55.0 + amp * s, -40.0 - amp * s)
        p["aF"] = (55.0 - amp * s, -40.0 + amp * s)
        p["head"] = (2.0 * c, 2.0 * math.sin(TAU * 2 * ph))
        p["tail"] = 7.0 * s
        p["rip"] = 1.0
    elif anim == "attack":
        k = math.sin(math.pi * min(1.0, ph / 0.6)) if ph < 0.6 else 0.0
        p.update(dy=-2.0 * k, lunge=12.0 * k, lean=-5.0 * k,
                 aN=(85.0 + 10.0 * k, -60.0), aF=(70.0, -55.0),
                 head=(22.0 * k, -5.0 * k), angry=True, splash=k,
                 tail=6.0 * s, rip=1.0)
    elif anim == "die":
        t = min(1.0, ph * 1.1)
        fl = math.sin(TAU * 3 * ph)
        p.update(dy=18.0 * t, rot=math.radians(165.0 * t),
                 aN=(60.0 + 55.0 * fl * (1 - 0.5 * t), -50.0 + 30.0 * math.sin(TAU * 3 * ph + 1.0)),
                 aF=(50.0 - 30.0 * fl * t, -35.0), eyes_closed=True,
                 head=(-6.0 * t, 4.0 * t), rip=t)
    elif anim == "dead":
        p.update(dy=-4.0 + 1.5 * s, rot=math.radians(170.0),
                 aN=(100.0 + 4.0 * s, -80.0 + 3.0 * s), aF=(95.0, -75.0),
                 eyes_closed=True, head=(-6.0, 4.0), rip=0.1, lift=0.0)
    else:  # idle: hiện lên từ dưới nước rồi chìm lại
        e = 0.5 - 0.5 * math.cos(TAU * ph)
        p.update(dy=12.0 - 16.0 * e, aN=(50.0 + 8.0 * s, -30.0 + 6.0 * s),
                 aF=(45.0 - 8.0 * s, -30.0 - 6.0 * s),
                 head=(0.0, -6.0 * e), tail=3.0 * s, rip=e)
    p["lift"] = max(0.0, p["dy"] - 2.0)   # nhấc khỏi nước -> bóng co lại
    return p


def _figure(ctx, kit, p, rider):
    cloth = hex2rgb(kit.get("mau_co", "#B71C1C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    hx = 84.0 + p["head"][0] + p["lunge"]
    hy = -54.0 + p["head"][1]
    far = shade(GOLD, 0.72)

    ctx.save()
    ctx.translate(0, p["dy"])
    ctx.translate(0, PIVOT_Y)
    ctx.rotate(p["rot"] + math.radians(p["lean"]))
    ctx.translate(0, -PIVOT_Y)

    # chi xa (khuất sau mai)
    _limb(ctx, (30.0, -22.0), p["aF"][0], 30.0, far, far=True)
    _limb(ctx, (-30.0, -22.0), p["aF"][1], 26.0, far, far=True)

    # đuôi dài, lắc nhẹ
    _poly(ctx, [(-48, -38), (-100, -30 + p["tail"]), (-56, -22)], shade(GOLD, 0.85), lw=1.8)

    # yếm + bóng tối dưới yếm
    _ell(ctx, 0, -22, 60, 18, shade(BELLY, 0.95))
    _ell(ctx, 8, -10, 46, 6, shade(BELLY, 0.7), outline=False, a=0.6)

    # cổ và đầu
    neck_end = (hx - 6, hy + 4)
    _seg(ctx, NECK_BASE, neck_end, 18, shade(HEAD, 0.8))
    _seg(ctx, (NECK_BASE[0] - 2, NECK_BASE[1] - 3), (neck_end[0] - 2, neck_end[1] - 3),
         5, HEAD, outline=False)

    # khăn quàng: vẽ TRƯỚC mai
    dx, dy = neck_end[0] - NECK_BASE[0], neck_end[1] - NECK_BASE[1]
    L = math.hypot(dx, dy) or 1.0
    d = (dx / L, dy / L)
    n = (-d[1], d[0])
    mid = (NECK_BASE[0] + dx * 0.55, NECK_BASE[1] + dy * 0.55)
    _seg(ctx, (mid[0] - n[0] * 10, mid[1] - n[1] * 10), (mid[0] + n[0] * 10, mid[1] + n[1] * 10), 7, shade(cloth, 0.8))
    knot = (mid[0] + n[0] * 3, mid[1] + n[1] * 3)
    tassel_end = (knot[0] - d[0] * 8 + n[0] * 4, knot[1] + 10)
    _seg(ctx, knot, tassel_end, 2.6, trim)
    _circle(ctx, knot[0], knot[1], 3.2, cloth, lw=1.2)

    # mai
    _shell(ctx, kit)

    _head(ctx, p, hx, hy)

    # chi gần (trước mặt người xem)
    _limb(ctx, (36.0, -20.0), p["aN"][0], 34.0, GOLD)
    _limb(ctx, (-34.0, -20.0), p["aN"][1], 30.0, GOLD)

    if rider is not None:
        ctx.save()
        ctx.translate(0, SHELL_CY - SHELL_RY)
        rider(ctx)
        ctx.restore()

    ctx.restore()


def _reflection(ctx, p):
    """Phản chiếu mờ của mai và đầu dưới mặt nước (clip theo vùng nước)."""
    ctx.save()
    ctx.rectangle(-700, WATER_Y, 1400, 80)
    ctx.clip()
    ctx.translate(0, 2 * WATER_Y)
    ctx.scale(1, -1)
    ctx.translate(0, p["dy"] * 0.4)
    _ell(ctx, 0, SHELL_CY, SHELL_RX, SHELL_RY, GOLD, outline=False, a=0.16)
    _circle(ctx, 84.0 + p["head"][0], -54.0, 14, HEAD, outline=False)
    ctx.restore()


def _water(ctx, ph, rip):
    # mặt nước phủ rộng; mép mờ dần bằng nhiều dải chồng alpha (không có cạnh cứng)
    for k in range(7):
        half = 560.0 + k * 28.0
        ctx.rectangle(-half, WATER_Y, 2 * half, 80)
        _rgba(ctx, WATER, 0.07)
        ctx.fill()
    ctx.set_line_width(2.0)
    for k in range(5):
        half = 560.0 + k * 35.0
        _rgba(ctx, FOAM, 0.16)
        ctx.move_to(-half, WATER_Y)
        ctx.line_to(half, WATER_Y)
        ctx.stroke()
    for i in range(3):
        t = (ph + i / 3.0) % 1.0
        rx = 36.0 + 120.0 * t
        ry = rx * 0.16
        ctx.save()
        ctx.translate(0, WATER_Y + 1)
        ctx.scale(rx, ry)
        ctx.arc(0, 0, 1, 0, TAU)
        ctx.restore()
        ctx.set_line_width(2.0)
        _rgba(ctx, FOAM, (0.35 + 0.4 * rip) * (1 - t))
        ctx.stroke()


def _splash(ctx, hx, k):
    for i in range(5):
        x = hx + 4 + i * 7
        y = WATER_Y - 6 - (i % 2) * 6 - 12 * k * (1 + 0.3 * i)
        _circle(ctx, x, y, 3.0 - 0.3 * (i % 3), FOAM, outline=False)


def draw(ctx, kit, anim="walk", ph=0.0, rider=None):
    """Vẽ rùa vàng quanh gốc (điểm chạm mặt nước/đất). Quay mặt sang phải.

    anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
    rider: hàm vẽ người cưỡi (nhận ctx, đã translate tới chỗ ngồi trên mai) hoặc None.
    """
    ph = ph % 1.0
    p = _pose(anim, ph)
    ctx.save()
    # bóng co lại và mờ dần khi nhấc khỏi nước
    k = max(0.35, 1.0 - p["lift"] / 14.0)
    _ell(ctx, 14, 4, 90 * k, 9 * k, SHADOW, outline=False, a=0.24)
    _ell(ctx, 6, 3, 58 * k, 4.5 * k, SHADOW, outline=False, a=0.36)
    _figure(ctx, kit, p, rider)
    _reflection(ctx, p)
    _water(ctx, ph, p["rip"])
    if p["splash"] > 0.05:
        _splash(ctx, 84.0 + p["head"][0] + p["lunge"], p["splash"])
    ctx.restore()
