# -*- coding: utf-8 -*-
"""NV074 - Thái hậu Ỷ Lan (năm 1075), vẽ bằng cairo theo kiểu cắt giấy 2D.

Nguồn sáng: mặt trời buổi chiều từ phía trên-trái; mặt tối đổ về phía phải.
Quy ước: full = toàn thân, gốc ở điểm chạm đất, mặt quay sang phải (100 đv = 1,8 m).
bust = cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đv."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV074", "ten": "Thái hậu Ỷ Lan", "height": 1.0}

TAU = math.tau
CHAR_MAU = hex2rgb("#D68910")
HAIR = (0.09, 0.07, 0.06)
LIP = (0.62, 0.26, 0.22)
INK = (0.12, 0.06, 0.04)
BLUSH = (0.92, 0.48, 0.42)
SHOE = (0.16, 0.11, 0.08)
RIM_LIGHT = (1.0, 0.97, 0.88)
HAIR_HI = (0.40, 0.34, 0.32)
SHADOW = (0.10, 0.05, 0.03)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()


def _ellipse(ctx, x, y, rx, ry, rgb, outline=True, lw=1.6):
    _ell(ctx, x, y, rx, ry)
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _brow(ctx, bx, by, w, s1, s2, arch, lw):
    p0 = (bx - w, by + s1); p2 = (bx + w, by + s2); p1 = (bx, by - arch)
    c1 = (p0[0] + 2 / 3 * (p1[0] - p0[0]), p0[1] + 2 / 3 * (p1[1] - p0[1]))
    c2 = (p2[0] + 2 / 3 * (p1[0] - p2[0]), p2[1] + 2 / 3 * (p1[1] - p2[1]))
    ctx.move_to(*p0); ctx.curve_to(c1[0], c1[1], c2[0], c2[1], *p2)
    ctx.set_line_width(lw); ctx.set_line_cap(1); _c(ctx, HAIR); ctx.stroke()


EYE_OPEN = {"neutral": 0.55, "angry": 0.26, "determined": 0.40, "sad": 0.40,
            "shout": 0.85, "smile": 0.0, "fear": 1.0}
# (trái s1, phải s2, độ vồng) — giá trị âm là nâng lên
BROW = {"neutral": (0.02, -0.02, 0.14), "angry": (-0.16, 0.18, 0.02),
        "determined": (0.00, 0.00, 0.06), "sad": (0.16, -0.22, 0.10),
        "shout": (-0.18, 0.16, 0.18), "smile": (-0.04, -0.04, 0.22),
        "fear": (-0.22, -0.22, 0.28)}


def _eye(ctx, ex, ey, w, expr):
    if expr == "smile":
        ctx.move_to(ex - w, ey + w * 0.2)
        ctx.curve_to(ex - w * 0.3, ey - w * 1.4, ex + w * 0.3, ey - w * 1.4, ex + w, ey + w * 0.2)
        ctx.set_line_width(max(1.8, w * 1.0)); ctx.set_line_cap(1); _c(ctx, INK); ctx.stroke()
        return
    op = EYE_OPEN.get(expr, 0.55)
    h = max(0.35, op) * w * 0.95
    tilt = -0.3 * w if expr == "sad" else (0.2 * w if expr == "angry" else 0.0)
    ctx.move_to(ex - w, ey)
    ctx.curve_to(ex - w * 0.4, ey - h, ex + w * 0.4, ey - h, ex + w, ey + tilt)
    ctx.curve_to(ex + w * 0.4, ey + h * 0.8, ex - w * 0.4, ey + h * 0.8, ex - w, ey)
    _c(ctx, INK); ctx.fill_preserve()
    ctx.set_line_width(max(0.7, w * 0.25)); _c(ctx, OUTLINE); ctx.stroke()
    if op > 0.1:
        _circle(ctx, ex + w * 0.35, ey - h * 0.35, max(0.6, w * 0.24), (1, 1, 1), outline=False)
    if expr in ("angry", "determined"):   # mí trên sắc, nếp mí đậm
        ctx.move_to(ex - w * 1.05, ey - h * 0.2)
        ctx.line_to(ex + w * 1.05, ey + tilt - h * 0.5)
        ctx.set_line_width(max(1.2, w * 0.35)); _c(ctx, OUTLINE); ctx.stroke()


def _mouth(ctx, mx, my, R, viseme, expr):
    lw = max(1.6, 0.14 * R)
    if viseme == "X":   # m, b, p: môi ngậm kín, dày
        corner = {"smile": -0.12, "sad": 0.10, "angry": 0.03, "fear": 0.0,
                  "shout": 0.0, "determined": 0.01}.get(expr, 0.0) * R
        ctx.move_to(mx - 0.32 * R, my + corner)
        ctx.curve_to(mx - 0.1 * R, my + 0.05 * R, mx + 0.1 * R, my + 0.05 * R, mx + 0.32 * R, my + corner)
        ctx.set_line_width(lw * 1.5); ctx.set_line_cap(1); _c(ctx, LIP); ctx.stroke()
        return
    dims = {"A": (0.26, 0.36), "E": (0.30, 0.18), "I": (0.28, 0.10),
            "O": (0.18, 0.22), "U": (0.12, 0.13), "F": (0.26, 0.10)}
    w, h = dims.get(viseme, (0.2, 0.1))
    w, h = w * R, h * R
    if expr == "shout":
        w *= 1.15; h *= 1.35
    if viseme == "I":   # môi kéo ngang, khóe hơi lên
        ctx.move_to(mx - w, my - 0.06 * R)
        ctx.curve_to(mx - w * 0.3, my + h, mx + w * 0.3, my + h, mx + w, my - 0.06 * R)
        ctx.curve_to(mx + w * 0.3, my - h * 0.4, mx - w * 0.3, my - h * 0.4, mx - w, my - 0.06 * R)
        _c(ctx, (0.30, 0.09, 0.08)); ctx.fill_preserve()
        ctx.set_line_width(lw); _c(ctx, LIP); ctx.stroke()
        return
    _ell(ctx, mx, my, w, h)
    _c(ctx, (0.30, 0.09, 0.08)); ctx.fill_preserve()
    ctx.set_line_width(lw); _c(ctx, LIP); ctx.stroke()
    if viseme == "A":   # lưỡi đỏ thẫm
        _ell(ctx, mx, my + h * 0.35, w * 0.6, h * 0.42)
        _c(ctx, (0.66, 0.26, 0.26)); ctx.fill()
    if viseme == "F":   # răng trên chạm môi dưới
        _poly(ctx, [(mx - w * 0.85, my - h * 0.95), (mx + w * 0.85, my - h * 0.95),
                    (mx + w * 0.85, my + 0.25 * h), (mx - w * 0.85, my + 0.25 * h)],
              RIM_LIGHT, outline=False)
    if viseme in ("O", "U"):
        _circle(ctx, mx, my - h * 0.55, max(0.9, w * 0.28), (0.95, 0.85, 0.75), outline=False)


def _head(ctx, hc, R, kit, expr, mouth):
    x, y = hc
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    lw = max(1.3, 0.12 * R)
    # búi tóc sau, kẹp vàng
    _circle(ctx, x - 0.25 * R, y - 0.35 * R, 0.85 * R, HAIR, lw=lw)
    _circle(ctx, x - 0.75 * R, y - 1.05 * R, 0.45 * R, HAIR, lw=lw)
    _circle(ctx, x - 0.80 * R, y - 1.00 * R, 0.18 * R, HAIR_HI, outline=False)
    _seg(ctx, (x - 0.9 * R, y - 1.25 * R), (x - 1.7 * R, y - 1.9 * R), max(1.4, 0.13 * R), trim, outline=False)
    # mặt: sáng bên trái, tối bên phải
    ctx.save()
    _ell(ctx, x, y + 0.05 * R, 0.9 * R, 1.0 * R)
    ctx.clip()
    ctx.rectangle(x - 2 * R, y - 2 * R, 4 * R, 4 * R)
    _c(ctx, shade(skin, 0.72)); ctx.fill()
    _circle(ctx, x - 0.28 * R, y - 0.15 * R, 0.92 * R, skin, outline=False)
    ctx.restore()
    _ell(ctx, x, y + 0.05 * R, 0.9 * R, 1.0 * R)
    ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    # tóc mái mỏng, lộ trán
    _poly(ctx, [(x - 0.95 * R, y + 0.1 * R), (x - 1.0 * R, y - 0.6 * R), (x - 0.5 * R, y - 1.05 * R),
                (x + 0.3 * R, y - 1.0 * R), (x + 0.95 * R, y - 0.55 * R), (x + 0.8 * R, y - 0.42 * R),
                (x + 0.3 * R, y - 0.72 * R), (x - 0.3 * R, y - 0.7 * R), (x - 0.7 * R, y - 0.3 * R),
                (x - 0.9 * R, y + 0.2 * R)], HAIR, lw=lw * 0.7)
    ew = 0.21 * R; ey = y - 0.06 * R
    for ex in (x + 0.14 * R, x + 0.52 * R):
        _eye(ctx, ex, ey, ew, expr)
    s1, s2, arch = BROW.get(expr, BROW["neutral"])
    bl = max(1.5, 0.15 * R)
    _brow(ctx, x + 0.14 * R, y - 0.44 * R, 0.2 * R, s1 * R, s1 * R, arch * R, bl)
    _brow(ctx, x + 0.52 * R, y - 0.44 * R, 0.2 * R, s2 * R, s2 * R, arch * R, bl)
    # sống mũi và cánh mũi
    _seg(ctx, (x + 0.36 * R, y - 0.02 * R), (x + 0.48 * R, y + 0.26 * R), max(0.8, 0.08 * R),
         shade(skin, 0.6), outline=False)
    _seg(ctx, (x + 0.38 * R, y + 0.27 * R), (x + 0.48 * R, y + 0.27 * R), max(0.8, 0.07 * R),
         shade(skin, 0.6), outline=False)
    _ellipse(ctx, x + 0.42 * R, y + 0.22 * R, 0.16 * R, 0.10 * R, mix(skin, BLUSH, 0.5), outline=False)
    _mouth(ctx, x + 0.36 * R, y + 0.52 * R, R, mouth, expr)


def _hand(ctx, x, y, r, skin):
    """Bàn tay có ngón: bàn tay bầu dục, bốn ngón và ngón cái."""
    _ellipse(ctx, x, y, r * 1.05, r * 0.8, skin, lw=1.2)
    for i in range(3):
        fy = y - r * 0.35 + i * r * 0.35
        _seg(ctx, (x + r * 0.2, fy), (x + r * 1.1, fy + r * 0.1), max(0.7, r * 0.18), OUTLINE, outline=False)
    _seg(ctx, (x - r * 0.4, y - r * 0.8), (x + r * 0.2, y - r * 0.2), max(1.2, r * 0.42), skin)
    _seg(ctx, (x - r * 0.4, y - r * 0.8), (x + r * 0.2, y - r * 0.2), max(0.6, r * 0.12), OUTLINE, outline=False)


def _sleeve(ctx, shoulder, elbow, hand, w, rgb, trim, shade_side=False):
    """Tay áo có vai và khuỷu: tay trên, tay dưới, cửa tay loe và viền vàng."""
    def band(p0, p1, w0, w1):
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L, dx / L
        return [(p0[0] + nx * w0, p0[1] + ny * w0), (p1[0] + nx * w1, p1[1] + ny * w1),
                (p1[0] - nx * w1, p1[1] - ny * w1), (p0[0] - nx * w0, p0[1] - ny * w0)]
    _circle(ctx, shoulder[0], shoulder[1], w * 1.25, rgb, lw=1.4)
    _poly(ctx, band(shoulder, elbow, w * 1.1, w * 1.2), rgb, lw=1.6)
    _poly(ctx, band(elbow, hand, w * 1.2, w * 1.5), rgb, lw=1.6)
    if shade_side:
        _poly(ctx, band(elbow, hand, w * 0.2, w * 0.7), shade(rgb, 0.78), outline=False)
    e = (hand[0] - (hand[0] - elbow[0]) * 0.1, hand[1] - (hand[1] - elbow[1]) * 0.1)
    _seg(ctx, (e[0] - w * 1.4, e[1]), (e[0] + w * 1.4, e[1]), 1.6, trim, outline=False)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    ctx.save()
    s = math.sin(TAU * ph)
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    under = hex2rgb(kit.get("mau_ao", "#795548"))
    sash = hex2rgb(kit.get("mau_co", "#795548"))
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    robe = mix(CHAR_MAU, (1, 1, 1), 0.55)
    robe_dk = shade(robe, 0.70)

    if view == "bust":
        g = dict(hc=(0, -34), R=19.0, sy=8.0, sw=44.0, flare=1.12, mid=40.0, hem=72.0, hemw=58.0, bob=0.0)
        hand_clasp = (0, 42)
    else:
        bob = 0.8 * s if anim == "idle" else (1.4 * abs(s) if anim in ("walk", "run") else 0.0)
        g = dict(hc=(0, -100 - bob), R=12.0, sy=-84 - bob, sw=14.0, flare=1.7, mid=-50 - bob,
                 hem=0.0, hemw=34.0, bob=bob)
        fall = 0.0
        if anim == "die":
            fall = min(1.0, ph * 1.3)
        elif anim == "dead":
            fall = 1.0
        ctx.save(); ctx.translate(2 - 10 * fall, 1); ctx.scale(1.0 + 0.5 * fall, 0.16)
        ctx.arc(0, 0, 44, 0, TAU); ctx.restore()
        _c(ctx, SHADOW, 0.32 * (1 - 0.3 * fall)); ctx.fill()
        if anim in ("die", "dead"):
            ctx.translate(-10, 0); ctx.rotate(math.radians(-95 * fall))
        hand_clasp = (0, -60 - bob)

    sw, sy, mid, hem, hemw, flare = g["sw"], g["sy"], g["mid"], g["hem"], g["hemw"], g["flare"]
    sway = 3.0 * s if anim in ("walk", "run") else 0.0
    hx = sway if view == "full" else 0.0

    # thân áo
    body = [(-sw, sy), (sw, sy), (sw * flare, mid), (hemw + hx, hem), (-hemw + hx, hem), (-sw * flare, mid)]
    _poly(ctx, [(-sw * 0.5, sy - 2), (sw * 0.5, sy - 2), (0, sy + 0.35 * abs(hem - sy))], under, lw=1.4)
    _poly(ctx, body, robe, lw=2.0)
    ctx.save()
    ctx.move_to(*body[0])
    for p in body[1:]:
        ctx.line_to(*p)
    ctx.close_path(); ctx.clip()
    # ánh sáng trên-trái, bóng đổ về phải
    ctx.rectangle(sw * 0.15, sy - 10, 200, 260)
    _c(ctx, robe_dk, 0.68); ctx.fill()
    ctx.rectangle(-sw * 1.6, sy - 10, sw * 0.5, 260)
    _c(ctx, mix(robe, RIM_LIGHT, 0.6), 0.6); ctx.fill()
    # bóng đầu và cổ hắt xuống cổ áo
    _ell(ctx, g["hc"][0] + 4, sy + 1, sw * 0.42, 6.0)
    _c(ctx, SHADOW, 0.35); ctx.fill()
    ctx.restore()
    for t in (-0.55, -0.2, 0.25):
        x0 = t * sw; x1 = t * hemw + hx
        _seg(ctx, (x0, sy + 6), (x1, hem - 2), 1.0, shade(robe, 0.7), outline=False)
    _seg(ctx, (-sw * 0.9, sy + 1), (sw * 0.9, sy + 1), 2.2, trim, outline=False)
    if view == "full":
        _seg(ctx, (-hemw + hx, hem - 1.5), (hemw + hx, hem - 1.5), 2.2, trim, outline=False)
        for fx, lift in ((-12 + hx, max(0.0, -s)), (10 + hx, max(0.0, s))):
            shift = 3 * s if anim in ("walk", "run") else 0.0
            _ellipse(ctx, fx + shift + 4, hem + 0.5 - 3 * lift, 7, 3.4, SHOE, lw=1.2)

    # đai lưng: nằm trọn trong thân áo, thắt nút cạnh bên phải
    sy_sash = mid + 6 if view == "full" else mid
    lim = sw * (flare - 0.1) if view == "full" else sw * 0.98
    _seg(ctx, (-lim, sy_sash), (lim, sy_sash), 3.4, sash, outline=True)
    _ellipse(ctx, lim * 0.82, sy_sash + 2.0, 3.2, 3.0, sash, lw=1.0)

    # tay: vai, khuỷu, bàn tay
    sh_l, sh_r = (-sw * 0.9, sy + 8), (sw * 0.9, sy + 8)
    if anim == "attack":
        ext = min(1.0, ph * 2.0)
        lean = 5.0 * ext
        if view == "full":
            tip = (sw + 36 * ext + 6, sy + 4 - 12 * ext)
            elbow_r = (sw + 18 * ext, sy + 26)
        else:
            tip = (sw + 38 * ext, sy + 30 - 16 * ext)
            elbow_r = (sw + 14 * ext, sy + 52)
        _sleeve(ctx, sh_l, (-14, sy + 60 if view == "bust" else -40), (-6, hand_clasp[1] + 2), 5.0,
                robe_dk, trim, shade_side=True)
        _sleeve(ctx, sh_r, elbow_r, tip, 5.0, robe, trim)
        _hand(ctx, tip[0], tip[1], 4.2 if view == "full" else 6.5, skin)
    else:
        hy = hand_clasp[1]
        lx = hand_clasp[0] - 9 + sway * 0.4
        rx = hand_clasp[0] + 9 - sway * 0.4
        el_l = (-sw * 1.05, sy + 38 if view == "bust" else sy + 30)
        el_r = (sw * 1.05, sy + 38 if view == "bust" else sy + 30)
        _sleeve(ctx, sh_l, el_l, (lx, hy), 5.0, robe_dk, trim, shade_side=True)
        _sleeve(ctx, sh_r, el_r, (rx, hy), 5.0, robe, trim)
        _hand(ctx, lx + 2, hy + 1, 4.0 if view == "full" else 6.0, skin)
        _hand(ctx, rx - 2, hy + 1, 4.0 if view == "full" else 6.0, skin)

    # cổ nối đầu và thân
    nk = g["hc"][1] + 0.9 * g["R"]
    _poly(ctx, [(-0.38 * g["R"], nk), (0.38 * g["R"], nk), (0.42 * g["R"], sy + 2), (-0.42 * g["R"], sy + 2)],
          shade(skin, 0.80), lw=1.2)
    _head(ctx, (g["hc"][0] + hx * 0.3, g["hc"][1]), g["R"], kit, expr, mouth)
    ctx.restore()
