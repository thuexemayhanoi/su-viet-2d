# -*- coding: utf-8 -*-
"""NV033 - Trần Bá Tiên (tướng nhà Lương, 545–550). Giáp minh quang đen bạc, mặt góc cạnh, kiếm thẳng.
Nguồn sáng chính: trước-trên bên phải (phía mặt nhân vật), mặt tối ở phía lưng, bóng đổ dưới chân lệch trái."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV033", "ten": "Trần Bá Tiên", "height": 1.03}

TAU = math.tau
NAVY = hex2rgb("#212F3D")
SILVER = (0.80, 0.83, 0.86)
HAIR = (0.07, 0.06, 0.06)
LIGHT = (1.0, 0.97, 0.88)

EXPR = {  # brow_in (+ = hạ đầu mày trong), brow_out, độ mở mắt, khóe miệng (+ = cười)
    "neutral": (0.0, 0.0, 1.0, 0.0),
    "angry": (1.7, -0.7, 0.85, -0.6),
    "determined": (1.0, -0.2, 0.8, -0.25),
    "sad": (-1.5, 0.7, 0.7, -0.9),
    "shout": (1.9, -0.6, 1.1, -0.4),
    "smile": (-0.2, -0.3, 0.65, 1.0),
    "fear": (-1.6, -0.2, 1.4, -0.7),
}


def _col(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _path(ctx, pts, close=True):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    if close:
        ctx.close_path()


def _fill(ctx, pts, col, lw=0.0, a=1.0):
    _path(ctx, pts)
    _col(ctx, col, a)
    if lw > 0:
        ctx.fill_preserve(); ctx.set_line_width(lw); _col(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _st(ctx, pts, w, col, a=1.0):
    ctx.set_line_cap(1); ctx.set_line_join(1)
    _path(ctx, pts, close=False)
    ctx.set_line_width(w); _col(ctx, col, a); ctx.stroke()


def _limb(ctx, p, q, w, col):
    """đoạn chi có đổ khối: viền, mặt tối phía lưng, vệt sáng phía trước."""
    _seg(ctx, p, q, w, col)
    dx, dy = q[0] - p[0], q[1] - p[1]
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    if nx > 0:
        nx, ny = -nx, -ny
    o = w * 0.27
    _seg(ctx, (p[0] + nx * o, p[1] + ny * o), (q[0] + nx * o, q[1] + ny * o), w * 0.42, shade(col, 0.65), outline=False)
    _seg(ctx, (p[0] - nx * o, p[1] - ny * o), (q[0] - nx * o, q[1] - ny * o), w * 0.18, mix(col, LIGHT, 0.3), outline=False)


# ---------------------------------------------------------------- đầu & mặt
def _mouth(ctx, mx, my, mouth, corner, lw, shout=False):
    k = 1.35 if shout else 1.0
    cy = -corner * 0.8
    dark, teeth, lip, tongue = (0.22, 0.06, 0.05), (0.96, 0.94, 0.88), (0.62, 0.36, 0.30), (0.75, 0.32, 0.30)
    shapes = {"A": (2.4, 3.0), "E": (2.7, 1.7), "I": (2.8, 0.9), "O": (1.6, 2.6), "U": (1.1, 1.5)}
    if shout and mouth == "X":
        mouth = "A"
    if mouth in shapes:
        w, h = shapes[mouth]
        w *= k; h *= k
        pts = [(mx - w, my + cy), (mx - w * 0.5, my - h * 0.35), (mx + w * 0.6, my - h * 0.35), (mx + w * 0.9, my + cy),
               (mx + w * 0.5, my + h * 0.8), (mx - w * 0.4, my + h * 0.8)]
        if mouth in ("O", "U"):
            pts = [(mx + w * math.cos(t) * 0.9, my + h * 0.25 + h * 0.55 * math.sin(t)) for t in [i * TAU / 10 for i in range(10)]]
        _fill(ctx, pts, dark, lw)
        if mouth in ("A", "E", "I"):
            _fill(ctx, [(mx - w * 0.6, my - h * 0.3), (mx + w * 0.6, my - h * 0.3), (mx + w * 0.55, my - h * 0.3 + min(0.8, h * 0.35)),
                        (mx - w * 0.55, my - h * 0.3 + min(0.8, h * 0.35))], teeth)
        if mouth == "A":
            ctx.save(); ctx.translate(mx, my + h * 0.55); ctx.scale(w * 0.55, h * 0.22)
            ctx.arc(0, 0, 1, 0, TAU); ctx.restore(); _col(ctx, tongue); ctx.fill()
        if mouth in ("O", "U"):
            _st(ctx, pts + [pts[0]], lw * 1.6, lip)
    elif mouth == "F":
        _st(ctx, [(mx - 2.0, my), (mx + 1.8, my - 0.2)], lw, OUTLINE)
        _fill(ctx, [(mx - 1.4, my - 0.1), (mx + 1.2, my - 0.2), (mx + 1.0, my + 0.7), (mx - 1.2, my + 0.7)], teeth)
        _st(ctx, [(mx - 1.9, my + 1.1), (mx, my + 0.6), (mx + 1.8, my + 1.0)], lw * 2.2, lip)
    else:  # X: môi ngậm
        _st(ctx, [(mx - 2.4, my + cy), (mx - 0.6, my + 0.15), (mx + 1.0, my + 0.1), (mx + 2.2, my + cy * 0.8)], lw * 1.3, OUTLINE)
        _st(ctx, [(mx - 1.2, my + 1.2), (mx + 1.2, my + 1.1)], lw * 0.8, shade(lip, 0.9), 0.6)


def _head(ctx, x, y, s, kit, expr="neutral", mouth="X", blink=False, closed=False, helmet=True):
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    metal = mix(hex2rgb(kit.get("mau_giap", "#37474F")), NAVY, 0.5)
    trim = SILVER
    lw = 1.1 if s < 1.5 else 2.4 / s
    bi, bo, op, corner = EXPR.get(expr, EXPR["neutral"])
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    # tấm che gáy (sau đầu)
    if helmet:
        _fill(ctx, [(-10, -3), (-3, -3), (-4, 9), (-13, 10)], shade(metal, 0.75), lw)
        for yy in (1, 5):
            _st(ctx, [(-11, yy), (-4, yy - 0.5)], lw * 0.8, trim, 0.7)
    # cổ
    _fill(ctx, [(-4, 6), (4, 6), (5, 14), (-5, 14)], skin, lw)
    _fill(ctx, [(-4, 6), (0, 7), (-1, 14), (-5, 14)], shade(skin, 0.7))
    # mặt góc cạnh
    face = [(-9, -6), (-3, -10), (6, -9), (9, -4), (9.6, -1.5), (11.4, 1.4), (9.4, 2.6), (9.6, 5.5), (8.2, 9.2),
            (5.5, 11), (1.5, 10.6), (-4.5, 7.5), (-9, 2)]
    _fill(ctx, face, skin, lw)
    # mặt tối phía gò má sau + gờ xương gò má
    _fill(ctx, [(-9, -6), (-3, -10), (-1, -4), (0, 4), (1.5, 10.6), (-4.5, 7.5), (-9, 2)], shade(skin, 0.72), a=0.85)
    _fill(ctx, [(3.5, 3.5), (8.5, 5.5), (8.2, 9.2), (5.5, 11), (4, 8)], shade(skin, 0.82), a=0.7)
    _st(ctx, [(7.4, -6.5), (9.2, -4.2)], lw * 1.4, mix(skin, LIGHT, 0.5), 0.8)
    # tai
    _fill(ctx, [(-4.5, -1.5), (-2, -2), (-1.6, 2.6), (-4, 3.6)], shade(skin, 0.85), lw)
    # tóc mai
    _fill(ctx, [(-3.5, -6), (0, -6), (-1.5, 1), (-3, 1)], HAIR)
    # mũi: sống mũi thẳng
    _st(ctx, [(8.6, -3.6), (11.4, 1.4), (9.2, 2.4)], lw, OUTLINE)
    _fill(ctx, [(8.6, -3.6), (11.0, 1.0), (9.3, 2.2), (8.0, 0.5)], shade(skin, 0.85), a=0.6)
    # mắt
    for ex, ey, r, inner_right in ((3.2, -2.4, 1.9, True), (8.2, -2.6, 1.25, False)):
        h = 0.0 if (blink or closed) else r * 0.62 * op
        if h < 0.15:
            _st(ctx, [(ex - r, ey + 0.2), (ex, ey + 0.6), (ex + r, ey + 0.2)], lw * 1.2, OUTLINE)
        else:
            pts = [(ex - r, ey), (ex - r * 0.3, ey - h), (ex + r * 0.6, ey - h * 0.9), (ex + r, ey),
                   (ex + r * 0.3, ey + h * 0.7), (ex - r * 0.5, ey + h * 0.6)]
            _fill(ctx, pts, (0.97, 0.95, 0.9), lw * 0.8)
            ir = min(h, r * 0.55)
            _circle(ctx, ex + r * 0.3, ey, ir, (0.12, 0.08, 0.05), outline=False)
            _circle(ctx, ex + r * 0.45, ey - ir * 0.4, ir * 0.3, (1, 1, 1), outline=False)
            _st(ctx, [(ex - r * 1.05, ey - 0.1), (ex - r * 0.3, ey - h), (ex + r * 0.6, ey - h * 0.9), (ex + r * 1.05, ey)],
                lw * 1.5, OUTLINE)
        # lông mày rậm, xếch
        by = ey - 2.6
        if inner_right:
            p1, p2 = (ex - r * 1.3, by + bo - 0.4), (ex + r * 1.1, by + bi)
        else:
            p1, p2 = (ex - r * 1.0, by + bi), (ex + r * 1.3, by + bo - 0.3)
        _fill(ctx, [(p1[0], p1[1] - 0.5), (p2[0], p2[1] - 0.7), (p2[0], p2[1] + 0.4), (p1[0], p1[1] + 0.5)], HAIR)
    if expr in ("angry", "shout", "determined"):
        _st(ctx, [(5.6, -4.6), (5.9, -3.2)], lw * 0.8, shade(skin, 0.6))
    # miệng
    _mouth(ctx, 7.0, 6.2, mouth, corner, lw, shout=(expr == "shout"))
    # ria mép mỏng và chòm râu cằm ngắn
    _fill(ctx, [(4.4, 4.6), (7.2, 4.0), (9.6, 4.7), (9.0, 5.2), (7.2, 4.9), (4.8, 5.5)], HAIR)
    _fill(ctx, [(6.0, 9.6), (8.6, 9.0), (7.6, 12.6), (6.6, 12.8)], HAIR)
    # mũ sắt tròn đen bạc
    if helmet:
        ctx.arc(0.5, -4, 11.2, math.pi * 1.02, math.pi * 1.98)
        ctx.close_path(); _col(ctx, metal); ctx.fill_preserve(); ctx.set_line_width(lw); _col(ctx, OUTLINE); ctx.stroke()
        ctx.arc(0.5, -4, 11.2, math.pi * 1.02, math.pi * 1.45); ctx.line_to(0.5, -4); ctx.close_path()
        _col(ctx, shade(metal, 0.6)); ctx.fill()
        ctx.arc(0.5, -4, 8.5, math.pi * 1.6, math.pi * 1.85); ctx.set_line_width(lw * 1.6); _col(ctx, mix(trim, LIGHT, 0.4)); ctx.stroke()
        _fill(ctx, [(-11, -4.6), (12, -4.6), (11.5, -2.6), (-10.6, -2.6)], trim, lw)
        for i in range(-3, 4):
            _st(ctx, [(0.5 + i * 3, -14.5 + abs(i) * 0.6), (0.5 + i * 3.4, -5)], lw * 0.7, shade(metal, 0.55))
        _st(ctx, [(0.5, -15), (0.5, -19)], lw * 2.2, trim)
        _fill(ctx, [(0.5, -19), (-4, -25), (-1.5, -20), (2.5, -26), (1.8, -19.5)], (0.55, 0.10, 0.08), lw * 0.7)
    else:
        _circle(ctx, -3, -9, 4.5, HAIR, outline=False)
        _fill(ctx, [(-9, -6), (-3, -11), (6, -10), (8, -7), (0, -7.5), (-6, -3)], HAIR)
    ctx.restore()


# ---------------------------------------------------------------- vũ khí
def _sword(ctx, hand, ang, trail=0.0):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    if trail > 0:
        ctx.arc(hand[0] - 8, hand[1] + 8, 52, -2.6, 0.4)
        ctx.set_line_width(10); _col(ctx, (0.92, 0.95, 1.0), 0.35 * trail); ctx.stroke()
    P = lambda t, o: (hand[0] + d[0] * t + n[0] * o, hand[1] + d[1] * t + n[1] * o)
    _seg(ctx, P(-9, 0), P(0, 0), 3.5, (0.15, 0.10, 0.08))
    _circle(ctx, *P(-11, 0), 2.6, SILVER, lw=1)
    _poly(ctx, [P(4, -2.6), P(50, -2.6), P(56, 0), P(50, 2.6), P(4, 2.6)], (0.70, 0.73, 0.77), lw=1.2)
    _seg(ctx, P(5, 1.0), P(52, 0.6), 1.4, (0.97, 0.98, 1.0), outline=False)
    _seg(ctx, P(5, -1.4), P(50, -1.0), 1.0, (0.45, 0.48, 0.52), outline=False)
    _seg(ctx, P(3, -6), P(3, 6), 3, SILVER)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#455A64"))
    armor = mix(hex2rgb(kit.get("mau_giap", "#37474F")), NAVY, 0.6)
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    p = pose(anim, ph, "slash")
    # bóng đổ dưới chân (nằm trên mặt đất, không xoay theo thân)
    sw = 1.0 if p["rot"] == 0 else 1.6
    ctx.save(); ctx.translate(-10 if p["rot"] else -6, 0); ctx.scale(sw * 30, 6)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore(); _col(ctx, (0.05, 0.04, 0.03), 0.35); ctx.fill()
    ctx.save()
    ctx.scale(1.03, 1.03)
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 13)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, col):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _limb(ctx, hip, k, 10, col)
        _limb(ctx, k, f, 9, (0.10, 0.09, 0.09))        # ủng da đen
        _poly(ctx, [(f[0] - 4, f[1] - 4), (f[0] + 10, f[1] - 2), (f[0] + 10, f[1] + 2), (f[0] - 4, f[1] + 2)],
              (0.08, 0.07, 0.07), lw=1)
        return k

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _limb(ctx, sh, e, 8, col); _limb(ctx, e, h, 7, armor)
        _seg(ctx, _pt(e, a[0] + a[1], 9), _pt(e, a[0] + a[1], 13), 7.5, SILVER, outline=False)
        _circle(ctx, h[0], h[1], 3.4, skin, lw=1)
        return h, a[0] + a[1]

    # áo choàng xanh đen (phía sau)
    fl = 4 * math.sin(TAU * ph) + (10 if anim == "run" else 0)
    _poly(ctx, [(sh[0] - 4, sh[1] - 2), (sh[0] + 3, sh[1]), (hip[0] - 12, hip[1] + 40), (hip[0] - 32 - fl, hip[1] + 32)],
          shade(NAVY, 0.85))
    _seg(ctx, (hip[0] - 12, hip[1] + 40), (hip[0] - 32 - fl, hip[1] + 32), 2, SILVER, outline=False)
    # tay xa cầm kiếm
    hB, aB = arm(p["armB"], shade(cloth, 0.75))
    trail = 1.0 if (anim == "attack" and 0.35 < ph < 0.6) else 0.0
    if anim not in ("die", "dead"):
        _sword(ctx, hB, aB, trail)
    leg(p["legB"], shade(cloth, 0.62))
    # thân: giáp minh quang
    torso = [(hip[0] - 12 * n[0], hip[1] - 12 * n[1]), (hip[0] + 12 * n[0], hip[1] + 12 * n[1]),
             (sh[0] + 11 * n[0], sh[1] + 11 * n[1]), (sh[0] - 11 * n[0], sh[1] - 11 * n[1])]
    _poly(ctx, torso, armor)
    for i in range(1, 6):
        t = i / 6
        _seg(ctx, mix(torso[0], torso[3], t), mix(torso[1], torso[2], t), 1, SILVER, outline=False)
    _fill(ctx, [torso[0], mix(torso[0], torso[1], 0.38), mix(torso[3], torso[2], 0.38), torso[3]], (0, 0, 0), a=0.35)
    _seg(ctx, mix(torso[1], torso[2], 0.05), mix(torso[1], torso[2], 0.95), 1.6, mix(SILVER, LIGHT, 0.5), outline=False)
    mid = mix(hip, sh, 0.68)
    for dx in (-4.5, 4.5):
        c = (mid[0] + dx * n[0], mid[1] + dx * n[1])
        _circle(ctx, c[0], c[1], 4.6, SILVER, lw=1.2)
        _circle(ctx, c[0] + 1.2, c[1] - 1.2, 1.6, (1, 1, 1), outline=False)
    # váy giáp + đai bạc
    sk = [(hip[0] - 13, hip[1] - 2), (hip[0] + 13, hip[1] - 2), (hip[0] + 16, hip[1] + 20), (hip[0] - 16, hip[1] + 20)]
    _poly(ctx, sk, shade(armor, 0.9), lw=1.5)
    for i in (1, 2):
        _seg(ctx, mix(sk[0], sk[3], i / 3), mix(sk[1], sk[2], i / 3), 1, SILVER, outline=False)
    _fill(ctx, [sk[0], mix(sk[0], sk[1], 0.35), mix(sk[3], sk[2], 0.35), sk[3]], (0, 0, 0), a=0.3)
    _seg(ctx, (hip[0] - 13, hip[1] - 1), (hip[0] + 13, hip[1] - 1), 3.5, SILVER)
    leg(p["legF"], cloth)
    # đầu
    if anim == "attack" and expr == "neutral":
        expr = "shout" if 0.3 < ph < 0.65 else "determined"
    if anim == "die" and expr == "neutral":
        expr = "fear"
    mth = "A" if expr == "shout" and mouth == "X" else mouth
    _head(ctx, head[0], head[1] - 1, 0.95, kit, expr, mth,
          blink=(anim == "idle" and (ph % 0.5) < 0.03), closed=(anim == "dead" or (anim == "die" and ph > 0.7)))
    # tay gần + vai giáp
    hF, aF = arm(p["armF"], cloth)
    _poly(ctx, [(sh[0] - 7, sh[1] - 3), (sh[0] + 8, sh[1] - 4), (sh[0] + 9, sh[1] + 8), (sh[0] - 6, sh[1] + 9)], armor, lw=1.5)
    _seg(ctx, (sh[0] - 6, sh[1] + 8), (sh[0] + 9, sh[1] + 7), 2, SILVER, outline=False)
    _seg(ctx, (sh[0] + 1, sh[1] - 3), (sh[0] + 7, sh[1] - 3.5), 1.5, mix(SILVER, LIGHT, 0.6), outline=False)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#455A64"))
    armor = mix(hex2rgb(kit.get("mau_giap", "#37474F")), NAVY, 0.6)
    br = 1.2 * math.sin(TAU * ph)
    tilt = {"angry": 3, "shout": 5, "sad": -4, "fear": -6, "determined": 2}.get(expr, 0)
    ctx.save(); ctx.translate(0, br * 0.4)
    # áo choàng sau vai
    _fill(ctx, [(-58, 10), (-46, -30), (40, -32), (54, 12), (60, 40), (-62, 40)], shade(NAVY, 0.85), 2.2)
    # ngực giáp
    _fill(ctx, [(-44, 40), (-40, -18), (-18, -30), (22, -30), (40, -16), (44, 40)], armor, 2.4)
    for i in range(5):
        y = -14 + i * 11
        _st(ctx, [(-40, y), (42, y - 1)], 1.6, SILVER, 0.75)
    _fill(ctx, [(-44, 40), (-40, -18), (-18, -30), (-10, -30), (-14, 40)], (0, 0, 0), a=0.35)
    for cx, r in ((-6, 11), (20, 11)):
        _circle(ctx, cx, -4, r, SILVER, lw=2)
        _circle(ctx, cx, -4, r * 0.65, mix(SILVER, armor, 0.3), outline=False)
        _circle(ctx, cx + 3, -7, r * 0.3, (1, 1, 1), outline=False)
    _st(ctx, [(-6, -30), (2, -16), (12, -30)], 3, SILVER)
    # vai giáp
    for sx, k in ((-34, 0.6), (34, 1.0)):
        _fill(ctx, [(sx - 18, -26), (sx + 16, -30), (sx + 20, -4), (sx - 16, 0)], shade(armor, k), 2.2)
        _st(ctx, [(sx - 16, -2), (sx + 19, -6)], 3, SILVER)
    # cổ áo vải
    _fill(ctx, [(-14, -30), (14, -30), (10, -24), (-10, -24)], cloth, 1.8)
    ctx.save(); ctx.translate(4, -62); ctx.rotate(math.radians(tilt * 0.5))
    blink = (ph * 3) % 1 < 0.05
    _head(ctx, 0, 0, 2.55, kit, expr, mouth, blink=blink)
    ctx.restore()
    # ánh sáng ven viền phía trước
    _st(ctx, [(42, -14), (44, 38)], 2.5, mix(SILVER, LIGHT, 0.6), 0.8)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc tọa độ ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
       anim: idle | walk | run | attack | die | dead ; ph: pha 0..1 của chu kỳ động tác.
       view="bust": cận cảnh nửa người cho cảnh thoại, gốc ở giữa ngực, đầu cao khoảng 60 đơn vị,
       expr: neutral | angry | determined | sad | shout | smile | fear
       mouth (khẩu hình tiếng Việt): X (ngậm: m, b, p) | A (a, ă, â) | E (e, ê) | I (i, y) | O (o, ô, ơ) | U (u, ư) | F (ph, v)."""
    kit = kit or {}
    ph = ph % 1.0
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in ("X", "A", "E", "I", "O", "U", "F"):
        mouth = "X"
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        if anim not in ("idle", "walk", "run", "attack", "die", "dead"):
            anim = "idle"
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
