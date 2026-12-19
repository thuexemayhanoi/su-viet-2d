# -*- coding: utf-8 -*-
"""NV036 – Mai Thúc Loan (Mai Hắc Đế). Da đen sạm, vạm vỡ, áo vải thô, khăn đen, cầm đao.
Một nguồn sáng chính từ trên cao phía trước (bên phải), mặt tối đổ về phía sau."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

TAU = math.tau
META = {"id": "NV036", "ten": "Mai Thúc Loan (Mai Hắc Đế)", "height": 1.04}

HAIR = (0.07, 0.06, 0.05)
WRAP = hex2rgb("#1B1B1B")
LIGHT = (1.0, 0.93, 0.78)
SHADOW_A = 0.42


def _rgba(ctx, c, a):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _limb(ctx, p, q, w, col):
    """đoạn chi có viền, mặt tối phía sau, vệt sáng phía trước."""
    _seg(ctx, p, q, w, col)
    dx, dy = q[0] - p[0], q[1] - p[1]
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    if nx < 0:
        nx, ny = -nx, -ny
    o = w * 0.28
    _seg(ctx, (p[0] - nx * o, p[1] - ny * o), (q[0] - nx * o, q[1] - ny * o), w * 0.35, shade(col, 0.72), outline=False)
    _seg(ctx, (p[0] + nx * o, p[1] + ny * o - 0.5), (q[0] + nx * o, q[1] + ny * o - 0.5), w * 0.18,
         mix(col, LIGHT, 0.3), outline=False)


def _colors(kit):
    skin = mix(hex2rgb(kit.get("mau_da", "#B07A4F")), (0.20, 0.12, 0.07), 0.5)
    cloth = hex2rgb(kit.get("mau_ao", "#4E342E"))
    trim = hex2rgb(kit.get("mau_vien", "#FF7043"))
    return skin, cloth, trim


# ---------------------------------------------------------------- mặt (đơn vị: bán kính đầu = 10)
def _face(ctx, skin, trim, expr="neutral", mouth="X", blink=False):
    if expr == "shout" and mouth == "X":
        mouth = "A"
    mshape = {"X": (5.0, 0.0), "A": (4.4, 4.2), "E": (5.2, 2.2), "I": (5.4, 1.2),
              "O": (3.4, 3.4), "U": (2.4, 2.4), "F": (4.6, 1.0)}.get(mouth, (5.0, 0.0))
    mw, mh = mshape
    if expr == "shout":
        mw, mh = mw * 1.15, mh * 1.3
    drop = mh * 0.45
    # tóc gáy và tai sau khăn
    _poly(ctx, [(-9, -3), (-4, -3), (-4, 6), (-10, 4)], HAIR, lw=1.2)
    # hàm vuông (vạm vỡ)
    _poly(ctx, [(-3, 3), (9.5, 2.5), (9.3, 7 + drop), (4, 10.5 + drop), (-2.5, 9)], skin, lw=1.4)
    # đầu
    ctx.arc(0, 0, 10, 0, TAU)
    _rgba(ctx, skin, 1); ctx.fill_preserve(); ctx.set_line_width(1.4); _rgba(ctx, OUTLINE, 1); ctx.stroke()
    # bóng khối phía sau + ánh sáng trán
    ctx.save(); ctx.arc(0, 0, 10, 0, TAU); ctx.clip()
    ctx.arc(-11, 3, 10, 0, TAU); _rgba(ctx, shade(skin, 0.55), SHADOW_A); ctx.fill()
    ctx.arc(5, -4, 4, 0, TAU); _rgba(ctx, LIGHT, 0.16); ctx.fill()
    ctx.restore()
    # gò má
    _seg(ctx, (3, 2.5), (6.5, 3.2), 0.8, shade(skin, 0.7), outline=False)
    # tai
    _circle(ctx, -2.2, 1.5, 2.4, shade(skin, 0.85), lw=1.0)
    _circle(ctx, -2.0, 1.6, 1.0, shade(skin, 0.6), outline=False)
    # râu quai nón ngắn, dày
    _poly(ctx, [(-3, 3.5), (0, 6), (3.5, 8 + drop), (8.5, 7.5 + drop), (7.5, 11 + drop),
                (3, 12.5 + drop), (-2.5, 9)], HAIR, outline=False)
    _seg(ctx, (-3, 3), (-2.5, 7.5), 1.6, HAIR, outline=False)
    # mũi to
    _poly(ctx, [(8.5, -1.5), (12.3, 3.2), (11.2, 4.2), (8.6, 3.8)], skin, lw=1.1)
    _seg(ctx, (9.2, 3.8), (10.8, 3.9), 0.7, shade(skin, 0.5), outline=False)
    # mắt
    open_ = {"angry": 0.8, "determined": 0.75, "sad": 0.75, "fear": 1.35, "shout": 1.1, "smile": 0.6}.get(expr, 1.0)
    if blink:
        open_ = 0.12
    ex, ey = 5.2, -1.2
    ctx.save(); ctx.translate(ex, ey); ctx.scale(2.4, 1.5 * open_)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _rgba(ctx, (0.93, 0.90, 0.82), 1); ctx.fill()
    if open_ > 0.3:
        pr = 1.05 if expr != "fear" else 0.85
        _circle(ctx, ex + 0.8, ey, pr, (0.05, 0.03, 0.02), outline=False)
        _circle(ctx, ex + 1.1, ey - 0.4, 0.3, (1, 1, 1), outline=False)
    _seg(ctx, (ex - 2.5, ey - 1.3 * open_), (ex + 2.4, ey - 1.1 * open_), 0.8, OUTLINE, outline=False)
    _circle(ctx, 10.0, -1.4, 0.7, (0.05, 0.03, 0.02), outline=False)  # mắt xa sau sống mũi
    # lông mày rậm
    b1, b2 = {"angry": (-0.8, 1.6), "determined": (-0.3, 0.9), "sad": (0.6, -1.4), "fear": (-1.2, -1.8),
              "shout": (-0.6, 1.4), "smile": (-0.5, -0.5)}.get(expr, (0.0, 0.0))
    _seg(ctx, (2.2, -4.3 + b1), (7.8, -4.1 + b2), 1.9, HAIR, outline=False)
    if expr in ("angry", "shout", "determined"):
        _seg(ctx, (7.4, -4.0), (7.9, -2.3), 0.6, shade(skin, 0.55), outline=False)  # nếp nhăn giữa mày
    # miệng
    mx, my = 6.6, 6.2 + drop * 0.4
    corner = {"smile": -1.0, "sad": 1.0, "fear": 0.6, "angry": 0.5}.get(expr, 0.0)
    if mh < 0.3:
        ctx.move_to(mx - mw / 2, my + corner)
        ctx.curve_to(mx - 1, my + 0.5 - corner * 0.3, mx + 1, my + 0.5 - corner * 0.3, mx + mw / 2, my + corner * 0.6)
        ctx.set_line_width(1.0); _rgba(ctx, (0.22, 0.08, 0.06), 1); ctx.stroke()
    else:
        ctx.save(); ctx.translate(mx, my + mh * 0.3)
        ctx.move_to(-mw / 2, corner * 0.5)
        ctx.curve_to(-mw / 4, -mh * 0.5, mw / 4, -mh * 0.5, mw / 2, corner * 0.3)
        ctx.curve_to(mw / 3, mh * (0.9 if mouth not in ("O", "U") else 0.7), -mw / 3,
                     mh * (0.9 if mouth not in ("O", "U") else 0.7), -mw / 2, corner * 0.5)
        ctx.close_path()
        _rgba(ctx, (0.25, 0.05, 0.05), 1); ctx.fill_preserve()
        ctx.set_line_width(0.8); _rgba(ctx, OUTLINE, 1); ctx.stroke()
        if mouth in ("A", "E", "I", "F") or expr == "shout":
            _poly(ctx, [(-mw / 2.6, -mh * 0.3), (mw / 2.6, -mh * 0.3), (mw / 3, -mh * 0.05), (-mw / 3, -mh * 0.05)],
                  (0.95, 0.92, 0.85), outline=False)
        if mouth == "F":
            _seg(ctx, (-mw / 2, mh * 0.2), (mw / 2, mh * 0.15), 1.1, (0.45, 0.18, 0.14), outline=False)
        if mh > 2:
            _circle(ctx, 0, mh * 0.35, mw * 0.18, (0.6, 0.2, 0.2), outline=False)
        ctx.restore()
    # ria mép
    _poly(ctx, [(3.2, 5.6), (6.5, 4.5), (9.6, 4.9), (9.8, 6.0), (6.5, 5.4), (4, 7.0)], HAIR, outline=False)
    # mồ hôi khi sợ
    if expr == "fear":
        _poly(ctx, [(1, -6), (1.8, -4), (0.2, -4)], (0.75, 0.85, 0.95), outline=False)
    # khăn đen quấn đầu
    ctx.move_to(-10.6, 0.5)
    ctx.arc(0, -0.5, 10.8, math.pi, TAU)
    ctx.line_to(10.4, -2.6); ctx.curve_to(6, -5.2, -3, -4.6, -10.6, 0.5); ctx.close_path()
    _rgba(ctx, WRAP, 1); ctx.fill_preserve(); ctx.set_line_width(1.4); _rgba(ctx, OUTLINE, 1); ctx.stroke()
    for k in (-8.5, -6.5):
        ctx.arc(0, -0.5, 10.8 + k, math.pi * 1.15, math.pi * 1.85)
        ctx.set_line_width(0.7); _rgba(ctx, (0.25, 0.24, 0.22), 1); ctx.stroke()
    ctx.arc(1, -1, 10.6, math.pi * 1.55, math.pi * 1.85)
    ctx.set_line_width(1.2); _rgba(ctx, LIGHT, 0.25); ctx.stroke()
    _seg(ctx, (10.0, -3.0), (2.0, -4.8), 0.9, trim, outline=False)
    # nút khăn + đuôi khăn sau gáy
    _circle(ctx, -10, -2.5, 2.6, WRAP, lw=1.1)
    _poly(ctx, [(-11, -2), (-17, 6), (-15, 7.5), (-9.5, 0)], WRAP, lw=1.1)


# ---------------------------------------------------------------- đao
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


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    skin, cloth, trim = _colors(kit)
    atk = "slash"
    p = pose(anim if anim in ("idle", "walk", "run", "attack", "die", "dead") else "idle", ph, atk)
    if anim == "idle":
        p["armB"] = (18, 25)
    # bóng đổ dưới chân (nguồn sáng trước-trên)
    lie = abs(p["rot"]) / 95.0
    ctx.save(); ctx.translate(-8 - 30 * lie, 0); ctx.scale(1.0, 0.16)
    ctx.arc(0, 0, 26 + 40 * lie, 0, TAU); ctx.restore()
    _rgba(ctx, (0, 0, 0), 0.3); ctx.fill()
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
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
        _limb(ctx, k, f, 9, mix(c, (0.55, 0.48, 0.36), 0.35))  # xà cạp vải
        _seg(ctx, mix(k, f, 0.4), (mix(k, f, 0.4)[0] + 3, mix(k, f, 0.4)[1] + 2), 0.8, shade(c, 0.6), outline=False)
        _poly(ctx, [(f[0] - 4, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 10, f[1] + 2), (f[0] - 4, f[1] + 2)],
              shade(skin, 0.85 if dark else 1.0), lw=1)
        _seg(ctx, (f[0] - 4, f[1] + 2), (f[0] + 10, f[1] + 2), 1.2, (0.35, 0.25, 0.12), outline=False)

    def arm(a, near):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        c = cloth if near else shade(cloth, 0.78)
        sk = skin if near else shade(skin, 0.8)
        _limb(ctx, sh, e, 11, c)
        mid = mix(sh, e, 0.85)
        _limb(ctx, mid, h, 9, sk)  # tay áo xắn, cẳng tay trần cuồn cuộn
        _seg(ctx, mid, mix(sh, e, 0.7), 10, shade(c, 0.85), outline=False)
        _circle(ctx, h[0], h[1], 4.2, sk, lw=1.1)
        return h, a[0] + a[1]

    arm(p["armF"], False)
    leg(p["legB"], True)
    # thân vạm vỡ
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 13 * n[0], hip[1] - 13 * n[1]), (hip[0] + 13 * n[0], hip[1] + 13 * n[1]),
             (sh[0] + 16 * n[0], sh[1] + 16 * n[1]), (sh[0] - 15 * n[0], sh[1] - 15 * n[1])]
    _poly(ctx, torso, cloth)
    ctx.save()
    ctx.move_to(*torso[0]); [ctx.line_to(*q) for q in torso[1:]]; ctx.close_path(); ctx.clip()
    _poly(ctx, [torso[0], mix(torso[0], torso[1], 0.35), mix(torso[3], torso[2], 0.3), torso[3]],
          shade(cloth, 0.65), outline=False)
    _seg(ctx, mix(torso[1], torso[2], 0.1), mix(torso[1], torso[2], 0.9), 3, mix(cloth, LIGHT, 0.25), outline=False)
    # cổ áo chéo + đường may vá
    _seg(ctx, (sh[0] - 6 * n[0], sh[1] - 6 * n[1]), mix(hip, torso[1], 0.4), 2, shade(cloth, 0.55), outline=False)
    pc = mix(mix(hip, sh, 0.55), torso[1], 0.35)
    _poly(ctx, [(pc[0] - 4, pc[1] - 3), (pc[0] + 3, pc[1] - 4), (pc[0] + 4, pc[1] + 3), (pc[0] - 3, pc[1] + 4)],
          mix(cloth, (0.55, 0.45, 0.32), 0.4), lw=0.8)
    ctx.restore()
    # đai lưng vải + vạt áo
    _poly(ctx, [(hip[0] - 14, hip[1] - 2), (hip[0] + 14, hip[1] - 2), (hip[0] + 17, hip[1] + 16), (hip[0] - 17, hip[1] + 16)],
          shade(cloth, 0.88), lw=1.5)
    _poly(ctx, [(hip[0] - 17, hip[1] + 4), (hip[0] - 5, hip[1] + 4), (hip[0] - 5, hip[1] + 16), (hip[0] - 17, hip[1] + 16)],
          shade(cloth, 0.62), outline=False)
    _seg(ctx, (hip[0] - 14, hip[1] - 1), (hip[0] + 14, hip[1] - 1), 4.5, trim)
    _seg(ctx, (hip[0] + 8, hip[1]), (hip[0] + 11, hip[1] + 13), 2.5, trim)
    leg(p["legF"], False)
    # cổ + đầu
    _limb(ctx, sh, mix(sh, head, 0.6), 9, shade(skin, 0.9))
    ctx.save(); ctx.translate(*head); ctx.rotate(math.radians(-lean * 0.5))
    e = expr
    if anim in ("die", "dead"):
        e = "sad" if anim == "die" else "neutral"
    if anim == "attack" and expr == "neutral":
        e = "shout"
    blink = anim == "dead" or (anim == "idle" and (ph % 1) > 0.94)
    _face(ctx, skin, trim, e, mouth if anim not in ("dead",) else "X", blink)
    ctx.restore()
    # tay gần cầm đao
    hB, aB = arm(p["armB"], True)
    trail = 1.0 if (anim == "attack" and 0.35 < ph < 0.6) else 0.0
    _saber(ctx, hB, aB, trim, trail)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, anim, ph, expr, mouth):
    skin, cloth, trim = _colors(kit)
    br = 1.2 * math.sin(TAU * ph)
    hx, hy = 4, -40 + br * 0.5
    # vai và ngực rộng
    body = [(-48, 46), (-44, 6), (-30, -10 + br), (24, -12 + br), (40, 2), (46, 46)]
    _poly(ctx, body, cloth, lw=2.5)
    ctx.save()
    ctx.move_to(*body[0]); [ctx.line_to(*q) for q in body[1:]]; ctx.close_path(); ctx.clip()
    _poly(ctx, [(-50, 50), (-46, 4), (-30, -12), (-12, -12), (-18, 50)], shade(cloth, 0.62), outline=False)
    ctx.move_to(32, -6); ctx.curve_to(42, 6, 44, 24, 44, 46)
    ctx.set_line_width(4); _rgba(ctx, mix(cloth, LIGHT, 0.35), 1); ctx.stroke()
    for i in range(6):  # thớ vải thô
        y = 8 + i * 7
        _seg(ctx, (-40, y), (40, y + 2), 0.6, shade(cloth, 0.8), outline=False)
    _poly(ctx, [(18, 18), (30, 16), (31, 28), (19, 30)], mix(cloth, (0.55, 0.45, 0.32), 0.4), lw=1.0)
    ctx.restore()
    # cổ áo chéo giao lĩnh
    _poly(ctx, [(-14, -10 + br), (-2, -10 + br), (16, 30), (8, 34)], shade(cloth, 0.75), lw=1.6)
    _seg(ctx, (-12, -9 + br), (10, 33), 2.5, trim, outline=False)
    # cổ to
    _poly(ctx, [(-12, -14 + br), (14, -14 + br), (12, -26 + br), (-10, -28 + br)], shade(skin, 0.85), lw=2)
    _poly(ctx, [(-12, -14 + br), (-2, -14 + br), (-2, -27 + br), (-10, -28 + br)], shade(skin, 0.55), outline=False)
    # đầu (bán kính 30 → cao ~60 đơn vị)
    tilt = {"sad": 6, "fear": -4, "shout": -5, "angry": 3}.get(expr, 0)
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(math.radians(tilt)); ctx.scale(3.0, 3.0)
    ctx.set_line_join(1)
    _face(ctx, skin, trim, expr, mouth, blink=(ph % 1) > 0.95)
    ctx.restore()
    # viền sáng vai trước
    ctx.move_to(24, -12 + br); ctx.line_to(40, 2)
    ctx.set_line_width(2); _rgba(ctx, LIGHT, 0.5); ctx.stroke()
    # nắm tay giơ lên khi hô
    if expr == "shout":
        _circle(ctx, 40, 24, 10, skin, lw=2)
        _seg(ctx, (34, 20), (46, 20), 1.0, shade(skin, 0.6), outline=False)
        _seg(ctx, (34, 25), (46, 25), 1.0, shade(skin, 0.6), outline=False)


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
