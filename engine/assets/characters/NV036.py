# -*- coding: utf-8 -*-
"""NV036 – Mai Thúc Loan (Mai Hắc Đế). Da đen sạm, vạm vỡ, áo vải thô, khăn đen, cầm đao.
Nguồn sáng chính từ trên cao phía trước (bên phải), mặt tối và bóng đổ về phía sau (trái)."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

TAU = math.tau
META = {"id": "NV036", "ten": "Mai Thúc Loan (Mai Hắc Đế)", "height": 1.04}
HAIR = (0.07, 0.06, 0.05)
WRAP = hex2rgb("#1B1B1B")
LIGHT = (1.0, 0.93, 0.78)
LIP = (0.42, 0.20, 0.16)
MOUTH_IN = (0.22, 0.06, 0.05)
TONGUE = (0.78, 0.45, 0.42)
TEETH = (0.96, 0.93, 0.86)


def _rgba(ctx, c, a):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _limb(ctx, p, q, w, col):
    _seg(ctx, p, q, w, col)
    dx, dy = q[0] - p[0], q[1] - p[1]
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    if nx < 0:
        nx, ny = -nx, -ny
    o = w * 0.28
    _seg(ctx, (p[0] - nx * o, p[1] - ny * o), (q[0] - nx * o, q[1] - ny * o), w * 0.35, shade(col, 0.68), outline=False)
    _seg(ctx, (p[0] + nx * o, p[1] + ny * o - 0.5), (q[0] + nx * o, q[1] + ny * o - 0.5), w * 0.2,
         mix(col, LIGHT, 0.38), outline=False)


def _colors(kit):
    skin = mix(hex2rgb(kit.get("mau_da", "#B07A4F")), (0.20, 0.12, 0.07), 0.45)
    return skin, hex2rgb(kit.get("mau_ao", "#4E342E")), hex2rgb(kit.get("mau_vien", "#FF7043"))


MOUTHS = {  # rộng, cao, răng trên, răng dưới, môi chu
    "X": (5.6, 0.0, 0, 0, 0), "A": (5.4, 6.0, 1, 0, 0), "E": (7.0, 3.0, 1, 1, 0),
    "I": (7.4, 1.6, 1, 1, 0), "O": (4.4, 4.6, 0, 0, 1), "U": (2.8, 2.6, 0, 0, 1), "F": (5.6, 1.6, 1, 0, 0),
}


def _mouth(ctx, mx, my, mouth, expr):
    mw, mh, tu, tl, pucker = MOUTHS.get(mouth, MOUTHS["X"])
    if expr == "shout":
        mw, mh = mw * 1.15, mh * 1.3
    corner = {"smile": -1.4, "sad": 1.6, "fear": 0.9, "angry": 0.8}.get(expr, 0.0)
    if mh < 0.3:
        ctx.move_to(mx - mw / 2, my + corner)
        ctx.curve_to(mx - 1, my + 0.6 - corner * 0.5, mx + 1, my + 0.6 - corner * 0.5, mx + mw / 2, my + corner * 0.6)
        ctx.set_line_width(1.3); _rgba(ctx, MOUTH_IN, 1); ctx.stroke()
        _seg(ctx, (mx - 1.6, my + 1.8), (mx + 1.6, my + 1.8), 1.0, LIP, outline=False)
        return
    ctx.save(); ctx.translate(mx, my)
    if pucker:
        _circle(ctx, 0.5, 0, mw / 2 + 1.6, LIP, lw=0.9)
        ctx.save(); ctx.translate(0.5, 0); ctx.scale(mw / 2, mh / 2); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _rgba(ctx, MOUTH_IN, 1); ctx.fill()
        ctx.restore(); return

    def path():
        ctx.move_to(-mw / 2, corner * 0.5)
        ctx.curve_to(-mw / 4, -mh * 0.5, mw / 4, -mh * 0.5, mw / 2, corner * 0.3)
        ctx.curve_to(mw / 3, mh, -mw / 3, mh, -mw / 2, corner * 0.5)
        ctx.close_path()
    path(); _rgba(ctx, MOUTH_IN, 1); ctx.fill()
    ctx.save(); path(); ctx.clip()
    if tu:
        ctx.rectangle(-mw / 2, -mh, mw, mh * 0.62); _rgba(ctx, TEETH, 1); ctx.fill()
    if tl:
        ctx.rectangle(-mw / 2, mh * 0.5, mw, mh); _rgba(ctx, TEETH, 1); ctx.fill()
    if mh > 2.5 and not tl:
        ctx.save(); ctx.translate(0, mh * 0.75); ctx.scale(mw * 0.34, mh * 0.3)
        ctx.arc(0, 0, 1, 0, TAU); ctx.restore(); _rgba(ctx, TONGUE, 1); ctx.fill()
    if mouth == "F":
        ctx.rectangle(-mw / 2, mh * 0.15, mw, mh); _rgba(ctx, LIP, 1); ctx.fill()
    ctx.restore()
    path(); ctx.set_line_width(1.1); _rgba(ctx, LIP, 1); ctx.stroke()
    ctx.restore()


def _face(ctx, skin, trim, expr="neutral", mouth="X", blink=False):
    if expr == "shout" and mouth == "X":
        mouth = "A"
    mh = MOUTHS.get(mouth, MOUTHS["X"])[1] * (1.3 if expr == "shout" else 1.0)
    drop = mh * 0.45
    _poly(ctx, [(-9, -3), (-4, -3), (-4, 6), (-10, 4)], HAIR, lw=1.2)
    _poly(ctx, [(-3, 3), (9.6, 2.5), (9.8, 7.5 + drop), (4.5, 11.5 + drop), (-2.5, 9)], skin, lw=1.4)
    ctx.arc(0, 0, 10, 0, TAU)
    _rgba(ctx, skin, 1); ctx.fill_preserve(); ctx.set_line_width(1.4); _rgba(ctx, OUTLINE, 1); ctx.stroke()
    ctx.save(); ctx.arc(0, 0, 10, 0, TAU); ctx.clip()
    ctx.arc(-10, 3, 9.5, 0, TAU); _rgba(ctx, shade(skin, 0.5), 0.55); ctx.fill()
    ctx.rectangle(-12, -6.8, 24, 2.4); _rgba(ctx, (0, 0, 0), 0.3); ctx.fill()
    ctx.arc(7, -1, 4, 0, TAU); _rgba(ctx, LIGHT, 0.2); ctx.fill()
    ctx.restore()
    ctx.arc(0, 0, 9.4, -0.9, 0.6); ctx.set_line_width(1.0); _rgba(ctx, LIGHT, 0.45); ctx.stroke()
    ctx.save(); ctx.translate(-4.2, 1.8); ctx.scale(1.6, 2.4); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _rgba(ctx, shade(skin, 0.75), 1); ctx.fill_preserve(); ctx.set_line_width(1.0); _rgba(ctx, OUTLINE, 1); ctx.stroke()
    ctx.arc(-4.0, 1.8, 0.9, -1.2, 1.6); ctx.set_line_width(0.6); _rgba(ctx, shade(skin, 0.45), 1); ctx.stroke()
    _seg(ctx, (2.6, 2.4), (5.6, 3.0), 0.8, shade(skin, 0.65), outline=False)
    # râu quai nón ở cằm, chừa vùng miệng
    _poly(ctx, [(-2.5, 4), (0.5, 7), (3.0, 10.5 + drop), (9.6, 10 + drop), (8.2, 12.6 + drop),
                (3, 13.4 + drop), (-2.5, 9.5)], HAIR, outline=False)
    _seg(ctx, (-2.8, 3), (-2.4, 8), 1.6, HAIR, outline=False)
    _poly(ctx, [(8.5, -1.5), (12.4, 2.6), (11.3, 3.6), (8.6, 3.3)], skin, lw=1.1)
    _seg(ctx, (9.3, 3.2), (10.9, 3.3), 0.7, shade(skin, 0.45), outline=False)
    # mắt
    open_ = {"angry": 0.75, "determined": 0.7, "sad": 0.55, "fear": 1.4, "shout": 1.1, "smile": 0.55}.get(expr, 1.0)
    if blink:
        open_ = 0.1
    ex, ey = 5.0, -0.6
    ctx.save(); ctx.translate(ex, ey); ctx.scale(2.8, 1.9 * open_); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _rgba(ctx, (0.95, 0.92, 0.84), 1); ctx.fill_preserve(); ctx.set_line_width(0.6); _rgba(ctx, OUTLINE, 1); ctx.stroke()
    if open_ > 0.3:
        pr = 1.4 if expr != "fear" else 0.9
        _circle(ctx, ex + 0.9, ey + (0.4 if expr == "sad" else 0.1), pr, (0.05, 0.03, 0.02), outline=False)
        _circle(ctx, ex + 1.3, ey - 0.3, 0.4, (1, 1, 1), outline=False)
    lid = 1.0 if expr == "sad" else 0.0   # mí sụp khi buồn
    _seg(ctx, (ex - 2.9, ey - 1.6 * open_ + lid * 0.3), (ex + 2.8, ey - 1.4 * open_), 1.1, OUTLINE, outline=False)
    # lông mày rậm, nằm dưới mép khăn
    b1, b2 = {"angry": (-0.6, 2.0), "determined": (-0.3, 1.2), "sad": (1.2, -1.6), "fear": (-1.2, -1.8),
              "shout": (-0.5, 1.8), "smile": (-0.6, -0.6)}.get(expr, (0.0, 0.0))
    _seg(ctx, (1.8, -3.8 + b1), (8.2, -3.6 + b2), 2.6, HAIR, outline=False)
    if expr in ("angry", "shout", "determined"):
        _seg(ctx, (8.4, -3.0), (8.8, -1.6), 0.7, shade(skin, 0.45), outline=False)
    if expr in ("sad", "fear"):
        _seg(ctx, (2.2, -5.0 + b1 * 0.5), (5.0, -5.4 + b1 * 0.5), 0.6, shade(skin, 0.5), outline=False)
    _poly(ctx, [(4.0, 4.6), (7, 3.9), (9.8, 4.2), (9.9, 4.9), (7, 4.6), (4.6, 5.5)], HAIR, outline=False)
    _mouth(ctx, 6.8, 6.6 + drop * 0.5, mouth, expr)
    if expr == "fear":
        _poly(ctx, [(0.5, -2), (1.3, 0), (-0.3, 0)], (0.75, 0.85, 0.95), outline=False)
    # khăn đen: mép trước nâng cao để lộ lông mày
    ctx.move_to(-10.6, 0.5)
    ctx.arc(0, -0.5, 10.8, math.pi, TAU)
    ctx.line_to(10.4, -5.0); ctx.curve_to(6, -7.4, -3, -6.6, -10.6, 0.5); ctx.close_path()
    _rgba(ctx, WRAP, 1); ctx.fill_preserve(); ctx.set_line_width(1.4); _rgba(ctx, OUTLINE, 1); ctx.stroke()
    for k in (-8.5, -6.5):
        ctx.arc(0, -0.5, 10.8 + k, math.pi * 1.15, math.pi * 1.85)
        ctx.set_line_width(0.7); _rgba(ctx, (0.25, 0.24, 0.22), 1); ctx.stroke()
    ctx.arc(1, -1, 10.6, math.pi * 1.55, math.pi * 1.9)
    ctx.set_line_width(1.3); _rgba(ctx, LIGHT, 0.35); ctx.stroke()
    _seg(ctx, (10.0, -6.2), (2.0, -7.6), 0.9, trim, outline=False)
    _circle(ctx, -10, -2.5, 2.6, WRAP, lw=1.1)
    _poly(ctx, [(-11, -2), (-17, 6), (-15, 7.5), (-9.5, 0)], WRAP, lw=1.1)


def _saber(ctx, hand, ang, trim, trail=0.0):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    if trail > 0:
        ctx.arc(hand[0], hand[1], 46, -a + math.pi / 2 - 1.3, -a + math.pi / 2 - 0.1)
        ctx.set_line_width(10); _rgba(ctx, (1, 1, 0.9), 0.25 * trail); ctx.stroke()

    def P(t, s):
        return (hand[0] + d[0] * t + n[0] * s, hand[1] + d[1] * t + n[1] * s)
    _seg(ctx, P(-10, 0), P(0, 0), 4.5, (0.30, 0.16, 0.08))
    _seg(ctx, P(-6, 0), P(-4, 0), 5, trim, outline=False)
    _seg(ctx, P(2, -5), P(2, 5), 3, (0.55, 0.42, 0.20))
    iron = (0.74, 0.75, 0.78)
    _poly(ctx, [P(3, -2), P(3, 2.5), P(28, 4.5), P(46, 5.5), P(52, 0), P(44, -2.5), P(26, -2.5)], iron, lw=1.4)
    _seg(ctx, P(6, -1), P(44, -1.2), 1.2, shade(iron, 0.7), outline=False)
    _seg(ctx, P(8, 2.5), P(44, 4), 0.9, (1, 1, 1), outline=False)


def _full(ctx, kit, anim, ph, expr, mouth):
    skin, cloth, trim = _colors(kit)
    p = pose(anim if anim in ("idle", "walk", "run", "attack", "die", "dead") else "idle", ph, "slash")
    if anim == "idle":
        p["armB"] = (18, 25)
    lie = abs(p["rot"]) / 95.0
    # bóng đổ kéo về phía sau (nguồn sáng trước-phải) + bóng tiếp xúc đậm
    ctx.save(); ctx.translate(-16 - 6 * lie, 0); ctx.scale(1.0, 0.15)
    ctx.arc(0, 0, 34 + 30 * lie, 0, TAU); ctx.restore()
    _rgba(ctx, (0, 0, 0), 0.22); ctx.fill()
    ctx.save(); ctx.translate(-2 + 20 * lie, 0); ctx.scale(1.0, 0.18)
    ctx.arc(0, 0, 18 + 30 * lie, 0, TAU); ctx.restore()
    _rgba(ctx, (0, 0, 0), 0.3); ctx.fill()
    if anim == "dead":   # đao rơi nằm trên đất
        _saber(ctx, (34, -3), 92, trim)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10 + 48 * lie, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 31)
    head = _pt(sh, 180 + lean, 14)
    pants = shade(cloth, 0.62)

    def leg(lg, dark):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        c = shade(pants, 0.82 if dark else 1.0)
        _limb(ctx, hip, k, 11, c)
        _limb(ctx, k, f, 9, mix(c, (0.55, 0.48, 0.36), 0.35))
        _poly(ctx, [(f[0] - 4, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 10, f[1] + 2), (f[0] - 4, f[1] + 2)],
              shade(skin, 0.85 if dark else 1.0), lw=1)

    def arm(a, near):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        c = cloth if near else shade(cloth, 0.75)
        sk = skin if near else shade(skin, 0.78)
        _limb(ctx, sh, e, 11, c)
        mid = mix(sh, e, 0.85)
        _limb(ctx, mid, h, 9, sk)
        _seg(ctx, mid, mix(sh, e, 0.7), 10, shade(c, 0.85), outline=False)
        _circle(ctx, h[0], h[1], 4.2, sk, lw=1.1)
        return h, a[0] + a[1]

    arm(p["armF"], False)
    leg(p["legB"], True)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 13 * n[0], hip[1] - 13 * n[1]), (hip[0] + 13 * n[0], hip[1] + 13 * n[1]),
             (sh[0] + 16 * n[0], sh[1] + 16 * n[1]), (sh[0] - 15 * n[0], sh[1] - 15 * n[1])]
    _poly(ctx, torso, cloth)
    ctx.save()
    ctx.move_to(*torso[0]); [ctx.line_to(*q) for q in torso[1:]]; ctx.close_path(); ctx.clip()
    _poly(ctx, [torso[0], mix(torso[0], torso[1], 0.35), mix(torso[3], torso[2], 0.3), torso[3]],
          shade(cloth, 0.62), outline=False)
    _seg(ctx, mix(torso[1], torso[2], 0.1), mix(torso[1], torso[2], 0.9), 3.5, mix(cloth, LIGHT, 0.32), outline=False)
    _seg(ctx, (sh[0] - 6 * n[0], sh[1] - 6 * n[1]), mix(hip, torso[1], 0.4), 2, trim, outline=False)
    ctx.restore()
    _poly(ctx, [(hip[0] - 14, hip[1] - 2), (hip[0] + 14, hip[1] - 2), (hip[0] + 17, hip[1] + 16), (hip[0] - 17, hip[1] + 16)],
          shade(cloth, 0.88), lw=1.5)
    _poly(ctx, [(hip[0] - 17, hip[1] + 4), (hip[0] - 5, hip[1] + 4), (hip[0] - 5, hip[1] + 16), (hip[0] - 17, hip[1] + 16)],
          shade(cloth, 0.6), outline=False)
    _seg(ctx, (hip[0] - 14, hip[1] - 1), (hip[0] + 14, hip[1] - 1), 4.5, trim)
    _seg(ctx, (hip[0] + 8, hip[1]), (hip[0] + 11, hip[1] + 13), 2.5, trim)
    leg(p["legF"], False)
    _limb(ctx, sh, mix(sh, head, 0.6), 9, shade(skin, 0.85))
    _seg(ctx, mix(sh, head, 0.35), mix(sh, head, 0.6), 7, shade(skin, 0.5), outline=False)  # bóng cằm trên cổ
    e = expr
    if anim in ("die", "dead"):
        e = "sad" if anim == "die" else "neutral"
    if anim == "attack" and expr == "neutral":
        e = "shout"
    tilt = {"sad": 8, "fear": -5}.get(e, 0)
    ctx.save(); ctx.translate(*head); ctx.rotate(math.radians(-lean * 0.5 + tilt)); ctx.scale(1.08, 1.08)
    blink = anim == "dead" or (anim == "idle" and ph > 0.94)
    _face(ctx, skin, trim, e, mouth if anim != "dead" else "X", blink)
    ctx.restore()
    hB, aB = arm(p["armB"], True)
    if anim != "dead":
        _saber(ctx, hB, aB, trim, 1.0 if (anim == "attack" and 0.35 < ph < 0.6) else 0.0)
    ctx.restore()


def _bust(ctx, kit, anim, ph, expr, mouth):
    skin, cloth, trim = _colors(kit)
    br = 1.2 * math.sin(TAU * ph)
    hx, hy = 4, -40 + br * 0.5
    body = [(-48, 46), (-44, 6), (-30, -10 + br), (24, -12 + br), (40, 2), (46, 46)]
    _poly(ctx, body, cloth, lw=2.5)
    ctx.save()
    ctx.move_to(*body[0]); [ctx.line_to(*q) for q in body[1:]]; ctx.close_path(); ctx.clip()
    _poly(ctx, [(-50, 50), (-46, 4), (-30, -12), (-12, -12), (-18, 50)], shade(cloth, 0.6), outline=False)
    ctx.move_to(32, -6); ctx.curve_to(42, 6, 44, 24, 44, 46)
    ctx.set_line_width(4); _rgba(ctx, mix(cloth, LIGHT, 0.4), 1); ctx.stroke()
    for i in range(6):
        _seg(ctx, (-40, 8 + i * 7), (40, 10 + i * 7), 0.6, shade(cloth, 0.8), outline=False)
    _poly(ctx, [(18, 18), (30, 16), (31, 28), (19, 30)], mix(cloth, (0.55, 0.45, 0.32), 0.4), lw=1.0)
    ctx.restore()
    _poly(ctx, [(-14, -10 + br), (-2, -10 + br), (16, 30), (8, 34)], shade(cloth, 0.75), lw=1.6)
    _seg(ctx, (-12, -9 + br), (10, 33), 2.5, trim, outline=False)
    _poly(ctx, [(-12, -14 + br), (14, -14 + br), (12, -26 + br), (-10, -28 + br)], shade(skin, 0.85), lw=2)
    _poly(ctx, [(-12, -14 + br), (-2, -14 + br), (-2, -27 + br), (-10, -28 + br)], shade(skin, 0.55), outline=False)
    _poly(ctx, [(-10, -26 + br), (12, -26 + br), (12, -19 + br), (-10, -20 + br)], shade(skin, 0.45), outline=False)
    tilt = {"sad": 9, "fear": -5, "shout": -6, "angry": 3}.get(expr, 0)
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(math.radians(tilt)); ctx.scale(3.0, 3.0)
    _face(ctx, skin, trim, expr, mouth, blink=ph > 0.95)
    ctx.restore()
    ctx.move_to(24, -12 + br); ctx.line_to(40, 2)
    ctx.set_line_width(2); _rgba(ctx, LIGHT, 0.5); ctx.stroke()
    if expr == "shout":   # tay gần giơ cao từ vai, khuỷu gập, nắm đấm cạnh đầu
        sx, sy = 30, -4 + br
        ex, ey = 50, 4
        fx, fy = 56, -30
        _limb(ctx, (sx, sy), (ex, ey), 15, cloth)
        _limb(ctx, (ex, ey), (fx, fy + 6), 11, skin)
        _circle(ctx, ex, ey, 7, cloth, lw=2)
        ctx.rectangle(fx - 8, fy - 7, 16, 14)
        _rgba(ctx, skin, 1); ctx.fill_preserve(); ctx.set_line_width(2); _rgba(ctx, OUTLINE, 1); ctx.stroke()
        for k in range(1, 4):
            _seg(ctx, (fx - 8 + 4 * k, fy - 7), (fx - 8 + 4 * k, fy - 1), 0.9, shade(skin, 0.55), outline=False)
        _seg(ctx, (fx - 8, fy + 2), (fx + 2, fy + 2), 1.5, shade(skin, 0.6), outline=False)
        ctx.rectangle(fx - 8, fy - 7, 5, 14); _rgba(ctx, (0, 0, 0), 0.25); ctx.fill()
        ctx.rectangle(fx + 4, fy - 7, 4, 6); _rgba(ctx, LIGHT, 0.3); ctx.fill()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 đơn vị = 1,8 m.
       view="bust": cận cảnh nửa người, gốc ở giữa ngực, đầu cao ~60 đơn vị."""
    kit = kit or {}
    ph = (ph or 0.0) % 1.0
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, anim, ph, expr, mouth)
    else:
        ctx.scale(META["height"], META["height"])
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
