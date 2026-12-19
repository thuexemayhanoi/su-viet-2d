# -*- coding: utf-8 -*-
"""NV134 - Nguyễn Cảnh Dị, Tướng Hậu Trần (1407–1409), cưỡi ngựa.
Vẽ kiểu cắt giấy 2D bằng pycairo. Chỉ dùng math, cairo và engine.rig.
Ánh sáng: nguồn chính phía trên-trái; mảng phải tối hơn; bóng đổ dưới chân và dưới cằm."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix,
                        OUTLINE, draw_human, draw_horse, pose)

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
        ctx.fill_preserve(); _c(ctx, rgb if False else OUTLINE)
        ctx.set_line_width(lw); ctx.stroke()
        return
    _c(ctx, rgb); ctx.fill()


def _shadow(ctx, x, rx, a=0.30, ry=7):
    _ellipse(ctx, x, 0, rx, ry, (0, 0, 0)) if False else None
    ctx.save(); ctx.translate(x, 0); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, (0, 0, 0), a); ctx.fill()


def _eye(ctx, ex, ey, k, lid, skin, blink=False):
    # lòng trắng là hình bầu dục, mống đen, điểm sáng; mí trên dày
    _ellipse(ctx, ex, ey, 1.9 * k, 1.2 * k, CREAM)
    ctx.save(); ctx.translate(ex, ey); ctx.scale(1.9 * k, 1.2 * k)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_line_width(0.7); _c(ctx, OUTLINE); ctx.stroke()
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
        # miệng há tròn, môi dưới sáng, răng trên nhỏ
        _ellipse(ctx, x, y, 2.6 * k, 3.0 * k, LIP)
        ctx.save(); ctx.translate(x, y); ctx.scale(2.0 * k, 2.4 * k)
        ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _c(ctx, MOUTH_IN); ctx.fill()
        _ellipse(ctx, x, y - 1.6 * k, 1.4 * k, 0.5 * k, TEETH)
        ctx.set_line_width(0.9); _c(ctx, OUTLINE)
        ctx.save(); ctx.translate(x, y); ctx.scale(2.6 * k, 3.0 * k)
        ctx.arc(0, 0, 1, 0, TAU); ctx.restore(); ctx.stroke()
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
    else:  # X: môi khép (m, b, p), môi nhạt hơn để tách khỏi da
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
    """Khuôn mặt hướng phải. r = bán kính đầu; feat phóng đại đặc trưng."""
    k = r / 10.0 * feat
    expr = expr if expr in _LID else "neutral"
    skin_s = shade(skin, 0.72)
    if beard_on:
        # râu bám theo hàm, ôm dưới cằm, không tràn ra thân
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
    # ánh sáng từ trên-trái: highlight sáng, mảng phải tối, đường cắt giấy
    _circle(ctx, cx - 0.35 * r, cy - 0.4 * r, 0.28 * r, mix(skin, LIGHT, 0.3), outline=False)
    ctx.arc(cx, cy, r, -0.9, 0.9)
    ctx.line_to(cx + 0.0, cy)
    ctx.close_path()
    _c(ctx, shade(skin, 0.80)); ctx.fill()


def _bust(ctx, kit, expr, mouth, ph):
    cloth = hex2rgb(kit.get("mau_ao", "#1565C0"))
    armor = hex2rgb(kit.get("mau_giap", "#4E342E"))
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    bronze = mix(armor, (0.8, 0.6, 0.2), 0.45)
    br = 1.2 * math.sin(TAU * ph)            # nhịp thở
    sway = 0.8 * math.sin(TAU * ph + 0.6)    # lệch ngang nhẹ
    tilt = 1.6 * math.sin(TAU * ph + 1.2)    # đầu nghiêng nhẹ
    blink = 0.90 < ph < 0.95
    _shadow(ctx, 0, 70, 0.25, 5)
    ctx.save(); ctx.translate(sway, 0)
    # cổ và bóng cổ dưới cằm (ánh sáng trên-trái nên bóng ở phải)
    _poly(ctx, [(-12, -46 + br), (12, -46 + br), (12, -28), (-12, -28)], shade(skin, 0.88), lw=1.5)
    _poly(ctx, [(4, -46 + br), (12, -46 + br), (12, -28), (4, -28)], shade(skin, 0.66), outline=False)
    # thân áo
    _poly(ctx, [(-62, 46), (-60, -10 + br), (-44, -30 + br), (-22, -36 + br), (22, -36 + br),
                (44, -30 + br), (60, -10 + br), (62, 46)], cloth)
    _poly(ctx, [(14, -36 + br), (44, -30 + br), (60, -10 + br), (62, 46), (26, 46), (34, -10 + br)],
          shade(cloth, 0.66), outline=False)
    _seg(ctx, (-40, -30 + br), (-18, -34 + br), 3, mix(cloth, LIGHT, 0.35), outline=False)
    for dx in (-30, -12, 20):
        _seg(ctx, (dx, 10), (dx + 4, 46), 1.2, shade(cloth, 0.7), outline=False)
    # giáp ngực
    _poly(ctx, [(-40, -28 + br), (40, -28 + br), (38, 24), (-38, 24)], armor, lw=1.6)
    for i in range(4):
        y = -18 + br + i * 10
        _seg(ctx, (-38, y), (38, y), 1.0, shade(armor, 0.6), outline=False)
    _poly(ctx, [(12, -28 + br), (40, -28 + br), (38, 24), (16, 24)], shade(armor, 0.68), outline=False)
    _seg(ctx, (-34, -24 + br), (-16, 18), 2.0, mix(armor, LIGHT, 0.3), outline=False)
    _seg(ctx, (-32, -34 + br), (32, -34 + br), 4, trim)
    _circle(ctx, -56, -16 + br, 14, armor, lw=2)
    _circle(ctx, 56, -16 + br, 14, shade(armor, 0.65), lw=2)
    _seg(ctx, (-60, -10 + br), (-50, -18 + br), 2, trim, outline=False)
    # đầu, nghiêng quanh điểm cổ
    hc = (0, -60 + br)
    ctx.save(); ctx.translate(0, -46 + br); ctx.rotate(math.radians(tilt)); ctx.translate(0, 46 - br)
    _circle(ctx, -25, -58 + br - hc[1] + 0, 5, shade(skin, 0.9)) if False else None
    _circle(ctx, 0, hc[1] + 0, 26, skin)
    _shade_head(ctx, hc[0], hc[1], 26, skin)
    _face(ctx, hc[0], hc[1], 26, expr, mouth, skin, True, feat=1.25, blink=blink)
    # nón đồng, bóng đổ lên trán phải
    _poly(ctx, [(-30, -82 + br), (30, -82 + br), (0, -118 + br)], bronze)
    _poly(ctx, [(10, -82 + br), (30, -82 + br), (0, -118 + br)], shade(bronze, 0.68), outline=False)
    _seg(ctx, (-30, -82 + br), (30, -82 + br), 3, trim)
    ctx.restore()
    ctx.restore()


def _general_cap(ctx, hx, hy, kit):
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    dark = (0.12, 0.10, 0.09)
    ctx.arc(hx, hy - 1.5, 10.5, math.pi * 1.02, math.pi * 1.98)
    ctx.close_path(); _c(ctx, dark); ctx.fill_preserve()
    ctx.set_line_width(1.5); _c(ctx, OUTLINE); ctx.stroke()
    _seg(ctx, (hx - 10.5, hy - 1.5), (hx + 10.5, hy - 1.5), 2.2, trim)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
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
        draw_human(ctx, kit, "general", anim, ph, 1.0, cape=True, beard=True)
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
        _shadow(ctx, 0, 95)
        draw_horse(ctx, kit, h_anim, ph, rider_unit="general", general=False)
        s = math.sin(TAU * ph)
        bob = (6 if h_anim in ("run", "attack") else 2) * abs(s)
        r_anim = "attack" if h_anim == "attack" else "idle"
        lean = pose(r_anim, ph, "slash")["lean"]
        a = math.radians(lean)
        hx = -4 - 42 * math.sin(a)
        hy = -98 - bob - 42 * math.cos(a)
        blink = 0.90 < ph < 0.95
        ctx.save()
        ctx.translate(hx, hy)
        _face(ctx, 0, 0, 9.5, expr, mouth, skin, True, feat=1.15, blink=blink)
        _general_cap(ctx, 0, 0, kit)
        ctx.restore()
    ctx.restore()
