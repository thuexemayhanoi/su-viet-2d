# -*- coding: utf-8 -*-
"""Kiệu (CV21) - đạo cụ phương tiện khiêng, vẽ cutout bằng cairo.
Gốc (0,0) = điểm chạm đất giữa kiệu, hướng sang phải. 100 đơn vị = 1,8 m.
Ánh sáng: nguồn chính từ trên-trái, bóng đổ hắt về phải; đèn dầu trong khoang hắt ánh ấm.
Không đọc file, không mạng, không random toàn cục."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix, OUTLINE, draw_human

META = {"id": "CV21", "ten": "Kiệu", "length_m": 3.4, "kind": "prop"}

_BEARER_KIT_BASE = {"mau_ao": "#7A6A4A", "mau_giap": "#4E4A3F", "mau_vien": "#8A6A3A", "mu": "headwrap"}
_LIGHT_TINT = (1.0, 0.93, 0.78)   # ánh sáng ấm từ trên-trái
_LAMP_TINT = (1.0, 0.72, 0.30)    # ánh đèn dầu
_DARK = (0.05, 0.03, 0.02)


def _rgb(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _ellipse(ctx, cx, cy, rx, ry, rgb, a):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, math.tau)
    ctx.restore()
    _rgb(ctx, rgb, a)
    ctx.fill()


def _fillpoly(ctx, pts, rgb, a=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _rgb(ctx, rgb, a)
    ctx.fill()


def _grad(x0, x1, c0, c1):
    """Gradient ngang: c0 ở x0 (phía sáng), c1 ở x1 (phía tối)."""
    g = cairo.LinearGradient(x0, 0, x1, 0)
    g.add_color_stop_rgb(0, *c0)
    g.add_color_stop_rgb(1, *c1)
    return g


def _gpoly(ctx, pts, pat, lw=2.0, outline=True):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source(pat)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _rgb(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _glow(ctx, cx, cy, r, col, a):
    """Quầng sáng mềm (radial), dùng cho đèn dầu và sáng hắt."""
    g = cairo.RadialGradient(cx, cy, 0, cx, cy, r)
    g.add_color_stop_rgba(0, col[0], col[1], col[2], a)
    g.add_color_stop_rgba(1, col[0], col[1], col[2], 0.0)
    ctx.set_source(g)
    ctx.arc(cx, cy, r, 0, math.tau)
    ctx.fill()


def _shadow(ctx, sway):
    """Bóng đổ hắt về phải (nguồn trên-trái), lệch theo nhịp khiêng; tiếp xúc dưới gầm đậm."""
    s = sway * 0.6
    _fillpoly(ctx, [(-80 + s, 1), (62 + s, 1), (134 + s, 5), (122 + s, 10), (-62 + s, 10)], _DARK, 0.14)
    _fillpoly(ctx, [(-72 + s, 1), (60 + s, 1), (96 + s, 4), (-60 + s, 4)], _DARK, 0.26)
    _ellipse(ctx, 0, 0.5, 66, 3.2, _DARK, 0.30)   # vùng nửa tối rộng
    _ellipse(ctx, 0, 0.5, 46, 2.6, _DARK, 0.48)   # tiếp xúc đậm dưới gầm kiệu


def _contact(ctx, xs):
    for x in xs:
        _ellipse(ctx, x + 4, 1, 15, 3.2, _DARK, 0.42)
        _ellipse(ctx, x + 2, 0.5, 8, 1.8, _DARK, 0.45)


def _curtain(ctx, x0, x1, yt, yb, col, trim, n=4):
    """Rèm vải có mép dưới lượn sóng, viền vàng phía trên, có vệt sáng nhẹ."""
    st = (x1 - x0) / n
    ctx.move_to(x0, yt)
    ctx.line_to(x1, yt)
    ctx.line_to(x1, yb)
    for i in range(n):
        xa = x1 - st * i
        xb = xa - st
        ctx.curve_to(xa - st * 0.25, yb + 7, xb + st * 0.25, yb + 7, xb, yb)
    ctx.close_path()
    _rgb(ctx, col)
    ctx.fill_preserve()
    ctx.set_line_width(1.8)
    _rgb(ctx, OUTLINE)
    ctx.stroke()
    _seg(ctx, (x0 + 2, yt + 3), (x1 - 2, yt + 3), 2.8, trim, outline=False)
    for i in range(n):
        xa = x0 + st * (i + 0.5)
        _seg(ctx, (xa - 2, yt + 8), (xa - 2, yb - 3), 1.4, mix(col, _LIGHT_TINT, 0.35), outline=False)
        _seg(ctx, (xa + 2, yt + 8), (xa + 2, yb - 3), 1.2, shade(col, 0.6), outline=False)


def _pole(ctx, y_l, y_r, wood, lit=True):
    _seg(ctx, (-92, y_l), (92, y_r), 5.5, wood)
    if lit:
        hi = mix(wood, _LIGHT_TINT, 0.45)
        _seg(ctx, (-90, y_l - 1.6), (90, y_r - 1.6), 1.6, hi, outline=False)


def _roof(ctx, roof_col, trim):
    outline_pts = [(-62, -100), (-54, -92), (54, -92), (62, -100), (52, -102),
                   (38, -110), (22, -116), (-22, -116), (-38, -110), (-52, -102)]
    lit = mix(roof_col, _LIGHT_TINT, 0.45)
    _gpoly(ctx, outline_pts, _grad(-62, 62, lit, shade(roof_col, 0.5)), lw=2.2)
    # dải ngói ngang, mờ dần về phải
    for i in range(3):
        y = -111 + i * 6
        _seg(ctx, (-40 + i * 3, y), (40 - i * 3, y), 1.0, shade(roof_col, 0.45), outline=False)
    # mép ngói sáng trên cạnh trái (rim light từ nguồn trên-trái)
    _seg(ctx, (-54, -92), (-38, -110), 1.6, mix(lit, (1, 1, 1), 0.4), outline=False)
    _seg(ctx, (-38, -110), (-22, -116), 1.2, mix(lit, (1, 1, 1), 0.3), outline=False)
    # bóng hắt cạnh phải mái
    _seg(ctx, (38, -110), (62, -100), 2.0, shade(roof_col, 0.35), outline=False)
    # sống mái sáng
    _seg(ctx, (-24, -114), (24, -114), 3.5, trim)
    _seg(ctx, (-20, -115.5), (14, -115.5), 1.4, mix(trim, (1, 1, 1), 0.55), outline=False)
    _circle(ctx, -62, -100, 3.5, trim, lw=1.2)
    _circle(ctx, 62, -100, 3.5, trim, lw=1.2)


def _cabin(ctx, kit, armor, trim, red, ph):
    cushion = mix(red, (0.95, 0.75, 0.25), 0.25)
    noble = dict(kit)
    noble["mu"] = "none"
    # bóng mái đổ xuống thân (ambient occlusion)
    _fillpoly(ctx, [(-42, -90), (42, -90), (42, -84), (-42, -84)], shade(armor, 0.42))
    # vách ngoài: sáng trái, tối phải
    _gpoly(ctx, [(-42, -84), (42, -84), (42, -46), (-42, -46)],
           _grad(-42, 42, mix(armor, _LIGHT_TINT, 0.32), shade(armor, 0.5)), lw=2.2)
    # highlight mép trên thân kiệu
    _seg(ctx, (-40, -82.5), (40, -82.5), 1.0, mix(armor, _LIGHT_TINT, 0.6), outline=False)

    # vách trong: gradient ấm, sáng bên trái (phía cửa sáng), tối dần về phải
    inner_rect = [(-36, -82), (16, -82), (16, -52), (-36, -52)]
    inner_pat = _grad(-36, 16, mix(armor, (0.52, 0.42, 0.28), 0.55), mix(armor, (0.22, 0.17, 0.12), 0.6))
    _gpoly(ctx, inner_rect, inner_pat, outline=False)

    ctx.save()
    ctx.move_to(-36, -82); ctx.line_to(16, -82); ctx.line_to(16, -52); ctx.line_to(-36, -52); ctx.close_path()
    ctx.clip()
    # đèn dầu hắt ánh ấm lên vách và người
    flick = 0.9 + 0.1 * math.sin(math.tau * ph * 2)
    _glow(ctx, -30, -73, 30, _LAMP_TINT, 0.40 * flick)
    _glow(ctx, -8, -56, 22, _LAMP_TINT, 0.16 * flick)
    ctx.restore()

    _seg(ctx, (-36, -66), (16, -66), 1.2, shade(armor, 0.5), outline=False)

    # bàn nhỏ + chén + đèn dầu
    lac = (0.55, 0.18, 0.12)
    _poly(ctx, [(4, -62), (14, -62), (13, -58), (5, -58)], lac, lw=1.2)
    _seg(ctx, (6, -58), (6, -52), 1.8, shade(lac, 0.7), outline=False)
    _poly(ctx, [(7, -64.5), (11, -64.5), (10.5, -62), (7.5, -62)], (0.98, 0.94, 0.85), lw=0.9)
    _seg(ctx, (-30, -82), (-30, -72), 1.6, (0.38, 0.27, 0.14), outline=False)
    _circle(ctx, -30, -73, 3.0, (1.0, 0.72, 0.2), lw=1.0)
    _circle(ctx, -30, -74, 1.5, (1.0, 0.96, 0.7), outline=False)

    # người ngồi: lớn hơn để đọc được mặt, đầu nằm gọn trong khoang
    ctx.save()
    ctx.translate(-10, -42)
    ctx.scale(0.54, 0.54)
    draw_human(ctx, noble, "civilian", "idle", (ph * 0.5) % 1, 1.0, seated=True)
    ctx.restore()

    # gối đệm đỏ-vàng
    _poly(ctx, [(-34, -54), (14, -54), (14, -46), (-34, -46)], cushion, lw=1.4)
    _seg(ctx, (-33, -51.5), (13, -51.5), 1.6, (0.98, 0.78, 0.25), outline=False)

    # cột trái rim light, cột phải tối
    _poly(ctx, [(-42, -84), (-37, -84), (-37, -46), (-42, -46)], mix(armor, _LIGHT_TINT, 0.28), lw=1.4)
    _fillpoly(ctx, [(30, -84), (42, -84), (42, -46), (30, -46)], shade(armor, 0.5))
    # viền vàng trên và dưới
    _seg(ctx, (-42, -83), (42, -83), 2.5, trim, outline=False)
    _seg(ctx, (-42, -47), (42, -47), 2.5, trim, outline=False)

    # rèm sau buộc cao
    _poly(ctx, [(-42, -82), (-34, -82), (-34, -70), (-42, -70)], red, lw=1.4)
    _seg(ctx, (-42, -76), (-34, -76), 2.5, trim, outline=False)
    _seg(ctx, (-38, -70), (-38, -63), 1.5, trim, outline=False)

    # rèm trước rủ xuống, không che người ngồi
    _curtain(ctx, 18, 40, -84, -52, red, trim, n=4)

    # sàn gỗ + vệt sáng nhẹ
    _poly(ctx, [(-48, -47), (48, -47), (46, -42), (-46, -42)], shade(armor, 0.8), lw=1.6)
    _seg(ctx, (-44, -45.5), (30, -45.5), 1.0, mix(armor, _LIGHT_TINT, 0.35), outline=False)


def _bearers(ctx, kit, moving, ph):
    bk = dict(_BEARER_KIT_BASE)
    bk["mau_da"] = kit.get("mau_da", "#C68E5A")
    bk["mau_co"] = kit.get("mau_co", "#B71C1C")
    xs = (-64, 64)
    _contact(ctx, xs)
    for x, off in zip(xs, (0.0, 0.5)):
        p = (ph + off) % 1 if moving else 0.0
        ctx.save()
        ctx.translate(x, 0)
        ctx.scale(1.05, 1.05)
        draw_human(ctx, bk, "civilian", "carry", p, 1.0)
        ctx.restore()


def _stools(ctx, wood):
    dark = shade(wood, 0.72)
    light = mix(wood, _LIGHT_TINT, 0.25)
    for x in (-64, 64):
        _ellipse(ctx, x + 3, 1, 14, 3, _DARK, 0.42)
        _poly(ctx, [(x - 10, -46), (x + 10, -46), (x + 7, -40), (x - 7, -40)], dark, lw=1.6)
        _poly(ctx, [(x - 5, -40), (x + 5, -40), (x + 4, 0), (x - 4, 0)], dark, lw=1.6)
        _seg(ctx, (x - 4, -38), (x - 4, -2), 1.2, light, outline=False)


def _flames(ctx, ph):
    for i in range(8):
        fx = -56 + i * 16
        fy = -116 - (i % 3) * 8 - 3 * math.sin(math.tau * ph + i)
        r = 7 + (i % 2) * 5 + 2 * math.sin(i * 1.7 + math.tau * ph)
        col = (1.0, 0.45 + 0.25 * (i % 2), 0.08)
        _circle(ctx, fx, fy, r, col, outline=False)
        _circle(ctx, fx + 1, fy - 2, r * 0.55, (1.0, 0.85, 0.35), outline=False)
    for i in range(3):
        _circle(ctx, -30 + i * 30, -132 - i * 6 - 4 * ((ph * 2 + i * 0.3) % 1),
                9 + i * 2, (0.22, 0.20, 0.19), outline=False)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Gốc = điểm chạm đất giữa kiệu, hướng phải. anim: idle | carry/walk/run | rest.
    state: normal | burning | broken."""
    rest = anim in ("rest", "set_down")
    moving = anim in ("carry", "walk", "run", "khiêng")
    dy = 38 if rest else 0.0
    sway = 2.0 * math.sin(math.tau * ph) if moving else 0.0
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    red = hex2rgb(kit.get("mau_co", "#B71C1C"))
    wood = (0.50, 0.34, 0.18)
    roof_col = mix(armor, (0.30, 0.22, 0.14), 0.25)

    ctx.save()
    _shadow(ctx, sway)

    if rest:
        _stools(ctx, wood)
    else:
        _bearers(ctx, kit, moving, ph)

    # cần xa (phía sau, tối hơn)
    far_y = -81 + dy
    _pole(ctx, far_y, far_y, shade(wood, 0.7), lit=False)

    ctx.save()
    ctx.translate(sway, dy)
    _cabin(ctx, kit, armor, trim, red, ph)

    ctx.save()
    if state == "broken":
        ctx.translate(42, -92)
        ctx.rotate(-0.25)
        ctx.translate(-42, 92)
    _roof(ctx, roof_col, trim)
    ctx.restore()

    if state == "burning":
        _flames(ctx, ph)
    ctx.restore()

    # cần gần (phía trước, sáng hơn) - gãy đầu phải khi broken
    near_y_l = -86 + dy
    near_y_r = near_y_l + (18 if state == "broken" else 0)
    _pole(ctx, near_y_l + sway, near_y_r + sway, wood)

    ctx.restore()
