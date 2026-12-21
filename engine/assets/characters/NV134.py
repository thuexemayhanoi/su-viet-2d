# -*- coding: utf-8 -*-
"""NV134 - Nguyễn Cảnh Dị, Tướng Hậu Trần (1407–1409), cưỡi ngựa.
Vẽ kiểu cắt giấy 2D bằng pycairo. Ánh sáng chính phía trên-trái; mảng phải tối hơn."""
import math
import engine.rig as _rig
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix,
                        OUTLINE, draw_human, draw_horse, pose)

_ARMED = [True]     # draw(..., armed=False): cảnh trong nhà / đời thường → vẽ không cầm vũ khí

META = {"id": "NV134", "ten": "Nguyễn Cảnh Dị", "height": 1.0}

TAU = math.tau
CREAM = (0.97, 0.94, 0.88)
INK = (0.16, 0.10, 0.07)
BEARD = (0.20, 0.16, 0.13)
LIP = (0.66, 0.32, 0.26)
MOUTH_IN = (0.22, 0.07, 0.05)
TEETH = (0.97, 0.96, 0.90)
LIGHT = (1.0, 0.97, 0.90)

_LID = {"neutral": 0.10, "angry": 0.50, "determined": 0.38, "sad": 0.24,
        "shout": 0.0, "smile": 0.30, "fear": 0.0}
_BROW = {"neutral": (0.0, 0.0), "angry": (1.4, 0.0), "determined": (0.6, 0.0),
         "sad": (-1.2, 0.0), "shout": (0.0, -1.0), "smile": (0.0, 0.4),
         "fear": (-1.0, -1.2)}
_CORNER = {"neutral": 0.1, "angry": -0.4, "determined": -0.2, "sad": -0.9,
           "shout": 0.0, "smile": 0.9, "fear": 0.0}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _quad(ctx, p0, q, p2):
    c1 = (p0[0] + 2 / 3 * (q[0] - p0[0]), p0[1] + 2 / 3 * (q[1] - p0[1]))
    c2 = (p2[0] + 2 / 3 * (q[0] - p2[0]), p2[1] + 2 / 3 * (q[1] - p2[1]))
    ctx.curve_to(c1[0], c1[1], c2[0], c2[1], p2[0], p2[1])


def _ellipse(ctx, x, y, rx, ry, rgb, outline=False, lw=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    if outline:
        _c(ctx, rgb); ctx.fill_preserve(); _c(ctx, OUTLINE)
        ctx.set_line_width(lw); ctx.stroke()
        return
    _c(ctx, rgb); ctx.fill()


def _shadow(ctx, x, rx, a=0.30, ry=7):
    ctx.save(); ctx.translate(x, 0); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, (0, 0, 0), a); ctx.fill()


def _eye(ctx, ex, ey, k, lid, skin, blink=False):
    _ellipse(ctx, ex, ey, 1.9 * k, 1.2 * k, CREAM, outline=True, lw=0.7)
    if blink:
        ctx.move_to(ex - 2.0 * k, ey); ctx.line_to(ex + 2.0 * k, ey)
        ctx.set_line_width(1.2 * k); _c(ctx, INK); ctx.stroke()
        return
    _circle(ctx, ex + 0.5 * k, ey + 0.1 * k, 1.05 * k, INK, outline=False)
    _circle(ctx, ex + 0.85 * k, ey - 0.25 * k, 0.36 * k, (1, 1, 1), outline=False)
    top = ey - 1.1 * k
    ctx.move_to(ex - 2.0 * k, top + 0.2 * k)
    ctx.line_to(ex + 2.0 * k, top + 0.2 * k)
    ctx.set_line_width(1.2 * k); _c(ctx, INK); ctx.stroke()
    if lid > 0:
        y1 = ey - 1.5 * k + lid * 2.8 * k
        _poly(ctx, [(ex - 2.1 * k, ey - 2.1 * k), (ex + 2.1 * k, ey - 2.1 * k),
                    (ex + 2.1 * k, y1), (ex - 2.1 * k, y1)], skin, outline=False)
        ctx.move_to(ex - 2.0 * k, y1); ctx.line_to(ex + 2.0 * k, y1)
        ctx.set_line_width(1.1 * k); _c(ctx, INK); ctx.stroke()


def _mouth(ctx, x, y, k, mouth, expr, skin):
    c = _CORNER.get(expr, 0.1)
    if expr == "shout":
        _ellipse(ctx, x, y, 2.6 * k, 3.0 * k, LIP, outline=True, lw=0.9)
        _ellipse(ctx, x, y, 2.0 * k, 2.4 * k, MOUTH_IN)
        _ellipse(ctx, x, y - 1.6 * k, 1.4 * k, 0.5 * k, TEETH)
        return
    if expr == "fear" and mouth == "X":
        _ellipse(ctx, x, y, 1.7 * k, 1.9 * k, MOUTH_IN)
        return
    if mouth == "A":
        _circle(ctx, x, y, 2.5 * k, LIP, lw=1.0)
        _ellipse(ctx, x, y, 2.0 * k, 2.8 * k, MOUTH_IN)
    elif mouth == "E":
        _ellipse(ctx, x, y, 3.4 * k, 1.9 * k, LIP, outline=True, lw=1.0)
        _ellipse(ctx, x, y, 2.4 * k, 0.8 * k, MOUTH_IN)
    elif mouth == "I":
        e1, e2 = (x - 3.2 * k, y - 0.6 * k), (x + 3.2 * k, y - 0.6 * k)
        ctx.move_to(*e1)
        _quad(ctx, e1, (x, y + 2.0 * k), e2)
        _quad(ctx, e2, (x, y + 0.1 * k), e1)
        ctx.close_path()
        _c(ctx, MOUTH_IN); ctx.fill_preserve()
        _c(ctx, OUTLINE); ctx.set_line_width(1.0); ctx.stroke()
    elif mouth == "O":
        _circle(ctx, x, y, 2.4 * k, LIP, lw=1.0)
        _circle(ctx, x, y, 1.5 * k, MOUTH_IN, outline=False)
    elif mouth == "U":
        _circle(ctx, x + 0.6 * k, y, 2.0 * k, LIP, lw=1.0)
        _circle(ctx, x + 0.6 * k, y, 1.0 * k, MOUTH_IN, outline=False)
    elif mouth == "F":
        _poly(ctx, [(x - 3.0 * k, y - 0.7 * k), (x + 3.0 * k, y - 0.7 * k),
                    (x + 2.8 * k, y + 0.7 * k), (x - 2.8 * k, y + 0.7 * k)], TEETH, lw=0.9)
        _poly(ctx, [(x - 2.8 * k, y + 0.2 * k), (x + 2.8 * k, y + 0.2 * k),
                    (x + 2.6 * k, y + 1.6 * k), (x - 2.6 * k, y + 1.6 * k)], LIP, lw=1.0)
    else:
        lip = mix(LIP, skin, 0.25)
        e1, e2 = (x - 2.8 * k, y - c * k), (x + 2.8 * k, y - c * k)
        ctx.move_to(*e1)
        _quad(ctx, e1, (x, y + 1.4 * k - c * k), e2)
        _quad(ctx, e2, (x, y - 0.4 * k - c * k), e1)
        ctx.close_path()
        _c(ctx, lip); ctx.fill_preserve()
        _c(ctx, OUTLINE); ctx.set_line_width(0.9); ctx.stroke()
        ctx.move_to(e1[0] + 0.6 * k, y - c * k)
        ctx.line_to(e2[0] - 0.6 * k, y - c * k)
        _c(ctx, INK); ctx.set_line_width(0.6); ctx.stroke()


def _face(ctx, cx, cy, r, expr, mouth, skin, beard_on, feat=1.0, blink=False):
    """Khuôn mặt hướng phải. r = bán kính đầu."""
    k = r / 10.0 * feat
    expr = expr if expr in _LID else "neutral"
    skin_s = shade(skin, 0.72)
    if beard_on:
        _poly(ctx, [(cx - 1.0 * k, cy + 3.6 * k), (cx + 3.0 * k, cy + 4.2 * k), (cx + 5.0 * k, cy + 3.8 * k),
                    (cx + 4.2 * k, cy + 6.8 * k), (cx + 1.6 * k, cy + 7.6 * k), (cx - 1.0 * k, cy + 5.4 * k)],
              BEARD, lw=0.7)
        _seg(ctx, (cx + 2.6 * k, cy + 2.6 * k), (cx + 5.6 * k, cy + 2.2 * k), 1.2 * k, BEARD, outline=False)
    lid = _LID[expr]
    ea, eb = (cx - 1.0 * k, cy - 1.2 * k), (cx + 4.0 * k, cy - 1.2 * k)
    _eye(ctx, ea[0], ea[1], k, lid, skin, blink)
    _eye(ctx, eb[0], eb[1], k, lid, skin, blink)
    tilt, lift = _BROW[expr]
    for (ex, ey), d in ((ea, 1), (eb, -1)):
        inner = (ex + d * 1.4 * k, ey - 2.6 * k + tilt * 0.9 * k - lift * k)
        outer = (ex - d * 1.8 * k, ey - 2.6 * k - tilt * 0.4 * k - lift * k)
        _seg(ctx, outer, inner, 1.9 * k, INK, outline=False)
    _seg(ctx, (cx + 4.4 * k, cy - 0.8 * k), (cx + 5.8 * k, cy + 1.3 * k), 1.0 * k, skin_s, outline=False)
    _seg(ctx, (cx + 5.8 * k, cy + 1.3 * k), (cx + 4.2 * k, cy + 1.8 * k), 1.0 * k, skin_s, outline=False)
    _circle(ctx, cx + 4.0 * k, cy + 1.7 * k, 0.4 * k, INK, outline=False)
    if expr in ("smile", "shout"):
        _circle(ctx, cx + 2.0 * k, cy + 1.8 * k, 1.3 * k, mix(skin, (0.9, 0.4, 0.3), 0.35), outline=False)
    _seg(ctx, (cx + 1.0 * k, cy + 0.2 * k), (cx + 2.4 * k, cy + 3.0 * k), 0.5 * k, skin_s, outline=False)
    _mouth(ctx, cx + 3.0 * k, cy + 3.6 * k, k, mouth, expr, skin)


def _shade_head(ctx, cx, cy, r, skin):
    _circle(ctx, cx - 0.35 * r, cy - 0.4 * r, 0.28 * r, mix(skin, LIGHT, 0.3), outline=False)
    ctx.arc(cx, cy, r, -0.9, 0.9)
    ctx.line_to(cx, cy)
    ctx.close_path()
    _c(ctx, shade(skin, 0.80)); ctx.fill()


def _bust(ctx, kit, expr, mouth, ph):
    cloth = hex2rgb(kit.get("mau_ao", "#1565C0"))
    armor = hex2rgb(kit.get("mau_giap", "#4E342E"))
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    bronze = mix(armor, (0.8, 0.6, 0.2), 0.45)
    br = 1.2 * math.sin(TAU * ph)
    sway = 0.8 * math.sin(TAU * ph + 0.6)
    tilt = 1.6 * math.sin(TAU * ph + 1.2)
    blink = 0.90 < ph < 0.95
    _shadow(ctx, 0, 70, 0.25, 5)
    ctx.save(); ctx.translate(sway, 0)
    # tay xa (phải, tối) và tay gần (trái, sáng): tay áo rủ xuống
    _poly(ctx, [(44, -24 + br), (64, -14 + br), (74, 20), (70, 48), (46, 48), (46, 6)],
          shade(cloth, 0.6), lw=1.8)
    _poly(ctx, [(-44, -24 + br), (-64, -14 + br), (-76, 20), (-72, 48), (-46, 48), (-46, 6)], cloth, lw=1.8)
    _seg(ctx, (-74, 40), (-47, 40), 3, trim, outline=False)
    _seg(ctx, (47, 40), (72, 40), 3, trim, outline=False)
    _seg(ctx, (-60, -8 + br), (-70, 22), 2, mix(cloth, LIGHT, 0.3), outline=False)
    # cổ (có bóng cằm)
    _poly(ctx, [(-11, -52 + br), (11, -52 + br), (13, -30), (-13, -30)], shade(skin, 0.9), lw=1.5)
    _poly(ctx, [(2, -52 + br), (11, -52 + br), (13, -30), (2, -30)], shade(skin, 0.66), outline=False)
    # thân áo
    _poly(ctx, [(-50, 48), (-46, -16 + br), (-30, -30 + br), (-12, -35 + br), (12, -35 + br),
                (30, -30 + br), (46, -16 + br), (50, 48)], cloth)
    _poly(ctx, [(14, -35 + br), (30, -30 + br), (46, -16 + br), (50, 48), (24, 48), (30, -6)],
          shade(cloth, 0.66), outline=False)
    # giáp ngực
    _poly(ctx, [(-30, -28 + br), (30, -28 + br), (34, 26), (-34, 26)], armor, lw=1.6)
    _poly(ctx, [(10, -28 + br), (30, -28 + br), (34, 26), (14, 26)], shade(armor, 0.66), outline=False)
    for i in range(4):
        y = -16 + br + i * 10
        _seg(ctx, (-32, y), (32, y), 1.0, shade(armor, 0.6), outline=False)
    _seg(ctx, (-24, -22 + br), (-12, 16), 2.0, mix(armor, LIGHT, 0.3), outline=False)
    _seg(ctx, (-34, 28), (34, 28), 4, trim)
    # cổ áo chữ V viền vàng
    ctx.move_to(-14, -34 + br); ctx.line_to(0, -18 + br); ctx.line_to(14, -34 + br)
    ctx.set_line_width(3); _c(ctx, trim); ctx.stroke()
    # giáp vai
    _ellipse(ctx, 52, -17 + br, 17, 11, shade(armor, 0.62), outline=True, lw=2)
    _ellipse(ctx, -52, -17 + br, 17, 11, armor, outline=True, lw=2)
    _ellipse(ctx, -55, -20 + br, 7, 3, mix(armor, LIGHT, 0.3))
    _seg(ctx, (-62, -14 + br), (-44, -14 + br), 2, trim, outline=False)
    # đầu nghiêng quanh gốc cổ
    hy = -68 + br
    ctx.save(); ctx.translate(0, -42 + br); ctx.rotate(math.radians(tilt)); ctx.translate(0, 42 - br)
    _circle(ctx, 0, hy, 26, skin)
    _shade_head(ctx, 0, hy, 26, skin)
    _face(ctx, 0, hy, 26, expr, mouth, skin, True, feat=1.25, blink=blink)
    b = hy - 22
    _poly(ctx, [(-30, b), (30, b), (0, b - 36)], bronze)
    _poly(ctx, [(10, b), (30, b), (0, b - 36)], shade(bronze, 0.68), outline=False)
    _seg(ctx, (-30, b), (30, b), 3, trim)
    ctx.restore()
    ctx.restore()


def _general_cap(ctx, hx, hy, kit):
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    ctx.arc(hx, hy - 1.5, 10.5, math.pi * 1.02, math.pi * 1.98)
    ctx.close_path(); _c(ctx, (0.12, 0.10, 0.09)); ctx.fill_preserve()
    ctx.set_line_width(1.5); _c(ctx, OUTLINE); ctx.stroke()
    _seg(ctx, (hx - 10.5, hy - 1.5), (hx + 10.5, hy - 1.5), 2.2, trim)


def _horse_only(ctx, kit, anim, ph):
    """Vẽ ngựa không kèm người cưỡi mặc định (người cưỡi vẽ riêng, to hơn)."""
    orig = _rig.draw_human
    _rig.draw_human = lambda *a, **k: None
    try:
        draw_horse(ctx, kit, anim, ph, rider_unit="general", general=False)
    finally:
        _rig.draw_human = orig


def _draw_impl(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view='full': toàn thân cưỡi ngựa (gốc = chạm đất, nhìn phải).
    view='bust': cận cảnh nửa người (gốc = giữa ngực)."""
    kit = kit or {}
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth, ph)
        ctx.restore()
        return
    if anim in ("die", "dead"):
        _shadow(ctx, -10, 60)
        draw_human(ctx, kit, ("general" if _ARMED[0] else "civilian"), anim, ph, 1.0, cape=True, beard=True)
        rot = pose(anim, ph, "slash")["rot"]
        ctx.save()
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(rot))
        _face(ctx, 0, -92, 9.5, expr if anim == "die" else "shout" if expr == "shout" else "sad",
              mouth, skin, True, feat=1.15)
        _general_cap(ctx, 0, -92 - 9.5 * 0.9, kit)
        ctx.restore()
    else:
        h_anim = anim if anim in ("idle", "walk", "run", "attack") else "idle"
        _shadow(ctx, 0, 80, 0.30, 6)
        _horse_only(ctx, kit, h_anim, ph)
        s = math.sin(TAU * ph)
        bob = (6 if h_anim in ("run", "attack") else 2) * abs(s)
        r_anim = "attack" if h_anim == "attack" else "idle"
        S = 1.25
        ctx.save()
        ctx.translate(-4, -70 - bob)
        ctx.scale(S, S)
        draw_human(ctx, kit, ("general" if _ARMED[0] else "civilian"), r_anim, ph, 1.0, cape=True, beard=False, seated=True)
        lean = math.radians(pose(r_anim, ph, "slash")["lean"])
        hx = -42 * math.sin(lean)
        hy = -28 - 42 * math.cos(lean)
        ctx.translate(hx, hy)
        _face(ctx, 0, 0, 9.5, expr, mouth, skin, True, feat=1.15, blink=0.90 < ph < 0.95)
        _general_cap(ctx, 0, 0, kit)
        ctx.restore()
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", armed=True):
    """như _draw_impl; armed=False: cất vũ khí (cảnh trong nhà, đời thường)."""
    _ARMED[0] = bool(armed)
    try:
        return _draw_impl(ctx, kit, anim, ph, view, expr, mouth)
    finally:
        _ARMED[0] = True
