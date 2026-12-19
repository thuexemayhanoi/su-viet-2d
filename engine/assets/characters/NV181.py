# -*- coding: utf-8 -*-
"""NV181 - Trương Triều Long, Tổng binh quân Thanh, Tết Kỷ Dậu 1789.
Vẽ bằng pycairo theo phong cách cắt giấy 2D: viền nâu sẫm, mảng màu phẳng, một nguồn sáng
phía trên-trái (buổi sáng đầu xuân), mặt tối đổ khối, bóng dưới chân.
Quân phục: áo xanh viền trắng, giáp lam (tông tối hơn áo), mũ thanh (qing_cap), kích, cưỡi ngựa xám.
Gốc tọa độ view="full" là điểm chạm đất; view="bust" gốc ở giữa ngực."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV181", "ten": "Trương Triều Long", "height": 1.0}
MAU_CHAR = "#34495E"
TAU = math.tau
INK = OUTLINE
HAIR = (0.08, 0.07, 0.07)
LACQUER = (0.36, 0.22, 0.12)
IRON = (0.78, 0.78, 0.80)
RED = (0.78, 0.12, 0.10)
MOUTH_IN = (0.30, 0.09, 0.08)
TEETH = (0.96, 0.95, 0.90)
LIGHT_SIDE = 0.78          # mảng tối bên phải (đối diện nguồn sáng)
MOUTH_K = 1.35             # phóng to khẩu hình cho dễ đọc ở cỡ nhỏ

EXPR = {  # (lông mày, độ mở mắt, độ cong khóe miệng, độ mở miệng)
    "neutral":    (0.00, 1.00, 0.0, 1.0),
    "angry":      (0.22, 0.60, -0.6, 0.9),
    "determined": (0.09, 0.70, -0.2, 0.8),
    "sad":        (-0.16, 0.85, -1.0, 0.9),
    "shout":      (-0.18, 1.15, 0.0, 1.6),
    "smile":      (-0.04, 0.30, 1.0, 1.0),
    "fear":       (-0.22, 1.30, -0.3, 1.3),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, col, outline=True, lw=1.6):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, col)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, INK)
        ctx.stroke()
    else:
        ctx.fill()


def _limb(ctx, p, q, w, col):
    """Chi có bóng: nửa tối ở rìa, phần sáng lệch về nguồn sáng (trên-trái)."""
    _seg(ctx, p, q, w, shade(col, 0.70))
    off = -w * 0.14
    _seg(ctx, (p[0] + off, p[1] + off), (q[0] + off, q[1] + off), w * 0.62, col, outline=False)


def _ball(ctx, x, y, r, col):
    _circle(ctx, x, y, r, shade(col, 0.70))
    _circle(ctx, x - r * 0.14, y - r * 0.14, r * 0.86, col, outline=False)


def _ground_shadow(ctx, w, k=1.0):
    ctx.save()
    ctx.scale(w, 7 * k)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, (0.05, 0.04, 0.03), 0.32)
    ctx.fill()


def _pal(kit):
    cloth = hex2rgb(kit.get("mau_ao", "#1565C0"))
    giap = hex2rgb(kit.get("mau_giap", "#1A237E"))
    lam = hex2rgb(MAU_CHAR)
    return {
        "cloth": cloth,
        "armor": shade(mix(giap, lam, 0.5), 0.72),   # giáp lam tối, khác tông áo
        "trim": hex2rgb(kit.get("mau_vien", "#FFFFFF")),
        "skin": hex2rgb(kit.get("mau_da", "#D9B38C")),
        "pants": shade(cloth, 0.6),
        "horse": (0.70, 0.70, 0.67),
        "mane": lam,
        "cap": shade(giap, 0.9),
    }


def _shade_half(ctx, pts, col):
    """Mảng tối bên phải (x lớn) để tạo khối dưới nguồn sáng trái-trên."""
    cx = sum(p[0] for p in pts) / len(pts)
    right = [p for p in pts if p[0] >= cx]
    if len(right) >= 3:
        _poly(ctx, right, shade(col, LIGHT_SIDE), outline=False)


# ---------------------------------------------------------------- khuôn mặt
def _face(ctx, cx, cy, r, pal, expr, mouth, beard=True, hat=True):
    brow, eyeo, corner, mopen = EXPR.get(expr, EXPR["neutral"])
    skin = pal["skin"]
    _seg(ctx, (cx - r * 0.6, cy - r * 0.5), (cx - r * 1.35, cy + r * 0.45), r * 0.34, HAIR)
    _ball(ctx, cx, cy, r, skin)
    _ell(ctx, cx - r * 0.86, cy + r * 0.08, r * 0.20, r * 0.26, shade(skin, 0.85), lw=1.1)
    eyes = (cx + r * 0.02, cx + r * 0.46)
    ey = cy - r * 0.14
    for i, ex in enumerate(eyes):
        rx, ry = r * 0.19, max(r * 0.11, r * 0.13 * eyeo)
        if expr == "smile":
            ctx.set_line_width(max(1.4, r * 0.11)); _c(ctx, INK)
            ctx.arc(ex, ey + r * 0.02, rx * 0.9, math.pi * 1.15, math.pi * 1.85); ctx.stroke()
        else:
            _ell(ctx, ex, ey, rx, ry, (0.97, 0.96, 0.92), outline=False)
            _ell(ctx, ex + r * 0.03, ey + r * 0.02, rx * 0.6, ry * 0.9, HAIR, outline=False)
            tilt = {"angry": 0.4, "determined": 0.2, "sad": -0.3}.get(expr, 0.0)
            lid_y = ey - ry - r * 0.02
            _seg(ctx, (ex - rx * 1.1, lid_y - tilt * rx * 0.5), (ex + rx * 1.1, lid_y + tilt * rx * 0.5),
                 max(1.6, r * 0.14), INK, outline=False)
        by = ey - r * 0.36 - (brow * r if i == 1 else brow * r * 0.6)
        inner = brow * r * 1.3 * (1 if i == 1 else 0.7)
        _seg(ctx, (ex - rx * 1.4, by - (inner * -0.4)), (ex + rx * 1.4, by + inner),
             max(1.6, r * 0.17), HAIR, outline=False)
    _seg(ctx, (cx + r * 0.62, cy + r * 0.02), (cx + r * 0.74, cy + r * 0.34), max(1.0, r * 0.09), shade(skin, 0.7), outline=False)
    _seg(ctx, (cx + r * 0.74, cy + r * 0.34), (cx + r * 0.5, cy + r * 0.36), max(1.0, r * 0.09), shade(skin, 0.7), outline=False)
    if beard:
        _poly(ctx, [(cx - r * 0.55, cy + r * 0.12), (cx - r * 0.45, cy + r * 0.85), (cx + r * 0.05, cy + r * 1.42),
                    (cx + r * 0.52, cy + r * 0.92), (cx + r * 0.58, cy + r * 0.22), (cx + r * 0.2, cy + r * 0.48)],
              HAIR, outline=False)
    _seg(ctx, (cx + r * 0.18, cy + r * 0.40), (cx + r * 0.72, cy + r * 0.44), max(1.3, r * 0.14), HAIR, outline=False)
    _mouth(ctx, cx + r * 0.42, cy + r * 0.62, r, mouth, corner, mopen)
    if hat:
        _hat(ctx, cx, cy, r, pal)


def _hat(ctx, cx, cy, r, pal):
    """Mũ thanh: chóp tròn, vành trắng, nút đỏ và tua đỏ."""
    cap = pal["cap"]
    _poly(ctx, [(cx - r * 1.05, cy - r * 0.30), (cx + r * 1.10, cy - r * 0.32),
                (cx + r * 0.85, cy - r * 1.02), (cx - r * 0.85, cy - r * 1.05)], cap)
    _seg(ctx, (cx - r * 1.05, cy - r * 0.30), (cx + r * 1.10, cy - r * 0.32), max(1.5, r * 0.16), pal["trim"], outline=False)
    _circle(ctx, cx, cy - r * 1.10, r * 0.18, RED, lw=1.0)
    _seg(ctx, (cx - r * 0.1, cy - r * 1.08), (cx - r * 0.7, cy - r * 0.55), max(1.0, r * 0.12), RED, outline=False)


def _mouth(ctx, mx, my, r, v, corner, mopen):
    """Khẩu hình tiếng Việt, phóng to MOUTH_K để đọc được ở cỡ nhỏ."""
    k = MOUTH_K
    my -= corner * 0.03 * r
    lipc = (0.50, 0.22, 0.20)
    if v == "X":   # m, b, p: hai môi ép sát, vạch môi đậm
        _seg(ctx, (mx - r * 0.30 * k, my), (mx + r * 0.30 * k, my), max(1.6, r * 0.15), lipc, outline=False)
        _seg(ctx, (mx - r * 0.14, my + r * 0.08), (mx + r * 0.14, my + r * 0.08), max(1.0, r * 0.07),
             shade(lipc, 1.2), outline=False)
    elif v == "A":  # a, ă, â: há rộng
        _ell(ctx, mx, my, r * 0.26 * k, r * 0.26 * k * mopen, MOUTH_IN, outline=True, lw=1.2)
        _ell(ctx, mx, my + r * 0.10 * mopen, r * 0.16 * k, r * 0.08 * mopen, (0.70, 0.30, 0.28), outline=False)
    elif v == "E":  # e, ê: hé ngang
        _ell(ctx, mx, my, r * 0.34 * k, r * 0.15 * k * mopen, MOUTH_IN, outline=True, lw=1.2)
    elif v == "I":  # i, y: môi kéo ngang, khóe hơi lên
        _seg(ctx, (mx - r * 0.34 * k, my), (mx + r * 0.34 * k, my - r * 0.03), max(1.4, r * 0.11), MOUTH_IN, outline=False)
        _seg(ctx, (mx - r * 0.34 * k, my), (mx - r * 0.32 * k, my - r * 0.10), 1.2, MOUTH_IN, outline=False)
        _seg(ctx, (mx + r * 0.34 * k, my - r * 0.03), (mx + r * 0.36 * k, my - r * 0.13), 1.2, MOUTH_IN, outline=False)
    elif v == "O":  # o, ô, ơ: tròn
        _ell(ctx, mx - r * 0.02, my, r * 0.15 * k, r * 0.18 * k * mopen, MOUTH_IN, outline=True, lw=1.2)
    elif v == "U":  # u, ư: môi chu ra
        _ell(ctx, mx - r * 0.10, my, r * 0.14 * k, r * 0.13 * k * mopen, lipc, outline=True, lw=1.3)
        _ell(ctx, mx - r * 0.10, my, r * 0.07 * k, r * 0.06 * k * mopen, MOUTH_IN, outline=False)
    elif v == "F":  # ph, v: răng trên chạm môi dưới
        _poly(ctx, [(mx - r * 0.24 * k, my - r * 0.12), (mx + r * 0.24 * k, my - r * 0.12),
                    (mx + r * 0.24 * k, my - r * 0.01), (mx - r * 0.24 * k, my - r * 0.01)], TEETH, lw=1.0)
        _poly(ctx, [(mx - r * 0.26 * k, my - r * 0.01), (mx + r * 0.26 * k, my - r * 0.01),
                    (mx + r * 0.20 * k, my + r * 0.14), (mx - r * 0.20 * k, my + r * 0.14)], lipc, lw=1.0)


# ---------------------------------------------------------------- vũ khí
def _kich(ctx, hand, ang, pal, flash=0.0):
    """Kích: cán gỗ, lưỡi cong, tua đỏ ở gốc lưỡi."""
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    back = (hand[0] - d[0] * 40, hand[1] - d[1] * 40)
    tip = (hand[0] + d[0] * 98, hand[1] + d[1] * 98)
    _seg(ctx, back, tip, 3.5, LACQUER)
    _seg(ctx, (hand[0] - d[0] * 10, hand[1] - d[1] * 10), (hand[0] + d[0] * 10, hand[1] + d[1] * 10), 1.2,
         pal["trim"], outline=False)
    base = (tip[0] - d[0] * 6, tip[1] - d[1] * 6)
    _poly(ctx, [(base[0] + n[0] * 4, base[1] + n[1] * 4), (tip[0] + d[0] * 18 + n[0] * 16, tip[1] + d[1] * 18 + n[1] * 16),
                (tip[0] + d[0] * 30 + n[0] * 4, tip[1] + d[1] * 30 + n[1] * 4),
                (base[0] - n[0] * 3, base[1] - n[1] * 3)], IRON, lw=1.3)
    tass = (base[0] - d[0] * 4, base[1] - d[1] * 4)
    _seg(ctx, tass, (tass[0] - d[0] * 10 - n[0] * 12, tass[1] - d[1] * 10 - n[1] * 12), 4, RED)


def _arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    _limb(ctx, sh, e, 8, col)
    _limb(ctx, e, h, 6.5, col)
    _ball(ctx, h[0], h[1], 3.4, skin)
    return h, a[0] + a[1]


# ---------------------------------------------------------------- ngựa
def _horse(ctx, kit, anim, ph, pal):
    run = anim in ("run", "attack")
    s = math.sin(TAU * ph)
    bob = (5 if run else 1.5) * abs(s)
    amp = 30 if run else 14
    coat, dark, mane = pal["horse"], shade(pal["horse"], 0.68), pal["mane"]
    nod = 3 * s if run else 0.0

    def leg(x, off, col):
        a = amp * math.sin(TAU * (ph + off))
        top = (x, -78 - bob)
        k = _pt(top, a, 38)
        f = _pt(k, a - (25 if a > 0 else 5), 34)
        _limb(ctx, top, k, 10, col)
        _limb(ctx, k, f, 7, col)
        _poly(ctx, [(f[0] - 3, f[1] - 2), (f[0] + 7, f[1] - 2), (f[0] + 7, f[1] + 2), (f[0] - 3, f[1] + 2)],
              (0.12, 0.09, 0.07), lw=0.8)

    leg(-50, 0.5, dark)
    leg(-30, 0.0, dark)
    ctx.move_to(-68, -104 - bob)
    ctx.curve_to(-98, -88, -104, -52 + 6 * s, -94, -38 + 6 * s)
    ctx.set_line_width(8); _c(ctx, mane); ctx.stroke()
    _ell(ctx, -5, -100 - bob, 74, 32, dark, lw=2.2)
    _ell(ctx, -6, -102 - bob, 68, 28, coat, outline=False)
    _shade_half(ctx, [(-70, -102 - bob), (-6, -130 - bob), (60, -102 - bob), (-6, -74 - bob)], coat)
    _poly(ctx, [(40, -108 - bob), (62, -156 - bob + nod), (82, -150 - bob + nod), (62, -96 - bob)], coat, lw=2)
    _seg(ctx, (56, -150 - bob + nod), (34, -106 - bob), 8, mane, outline=False)
    _poly(ctx, [(70, -158 - bob + nod), (102, -138 - bob + nod), (100, -124 - bob + nod), (72, -134 - bob + nod)], coat, lw=1.8)
    _circle(ctx, 92, -136 - bob + nod, 2, (0.05, 0.04, 0.03), outline=False)
    leg(38, 0.0, coat)
    leg(50, 0.5, coat)
    _poly(ctx, [(-30, -128 - bob), (24, -128 - bob), (20, -110 - bob), (-26, -110 - bob)], pal["cloth"], lw=1.5)
    _seg(ctx, (-28, -111 - bob), (22, -111 - bob), 3, pal["trim"], outline=False)


# ---------------------------------------------------------------- thân người
def _full(ctx, kit, anim, ph, pal, mounted, expr, mouth):
    attack = "slash" if anim == "attack" else "idle"
    p = pose(anim, ph, attack)
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    if mounted:
        hip = (0, -130 - 1.5 * abs(math.sin(TAU * ph)))
    else:
        hip = (0, -52 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 13)
    cloth, armor, skin = pal["cloth"], pal["armor"], pal["skin"]

    if not mounted:
        k = _pt(hip, p["legB"][0], 25)
        f = _pt(k, p["legB"][0] - p["legB"][1], 24)
        _limb(ctx, hip, k, 9, shade(pal["pants"], 0.85))
        _limb(ctx, k, f, 8, shade(pal["pants"], 0.85))
    hB, aB = _arm(ctx, sh, p["armB"], shade(cloth, 0.8), skin)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 10 * n[0], sh[1] + 10 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])]
    _poly(ctx, torso, cloth, lw=2)
    _shade_half(ctx, torso, cloth)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, armor, lw=1.5)
    _shade_half(ctx, vest, armor)
    for i in range(1, 4):
        t = i / 4
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1.2, shade(armor, 0.5), outline=False)
    _poly(ctx, [(hip[0] - 13, hip[1] - 2), (hip[0] + 13, hip[1] - 2), (hip[0] + 16, hip[1] + 16), (hip[0] - 16, hip[1] + 16)],
          shade(armor, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 13, hip[1] - 1), (hip[0] + 13, hip[1] - 1), 3, pal["trim"], outline=False)
    if anim != "dead" and p["armB"][0] > 90:
        _kich(ctx, hB, aB, pal)
    if mounted:
        k = (hip[0] + 22, hip[1] + 2)
        f = (hip[0] + 26, hip[1] + 24)
        _limb(ctx, hip, k, 9, shade(pal["pants"], 1.1))
        _limb(ctx, k, f, 8, shade(pal["pants"], 1.1))
    else:
        k = _pt(hip, p["legF"][0], 25)
        f = _pt(k, p["legF"][0] - p["legF"][1], 24)
        _limb(ctx, hip, k, 9, pal["pants"])
        _limb(ctx, k, f, 8, pal["pants"])
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.15, 0.10, 0.07), lw=1)
    _face(ctx, head[0], head[1], 11.5, pal, expr, mouth, beard=True, hat=True)
    hF, aF = _arm(ctx, sh, p["armF"], cloth, skin)
    weapon_ang = aF if anim != "attack" else aB
    _kich(ctx, hF, weapon_ang, pal)


def _bust(ctx, kit, pal, expr, mouth, anim, ph):
    cloth, armor, skin = pal["cloth"], pal["armor"], pal["skin"]
    _poly(ctx, [(-14, -50), (14, -50), (14, -34), (-14, -34)], shade(skin, 0.85), lw=1.5)
    body = [(-54, -36), (54, -36), (60, 60), (-60, 60)]
    _poly(ctx, body, armor, lw=2.5)
    _shade_half(ctx, body, armor)
    for i in range(5):
        y = -24 + i * 16
        _seg(ctx, (-56, y), (56, y), 1.4, shade(armor, 0.5), outline=False)
        _seg(ctx, (-56, y + 2), (56, y + 2), 1.0, shade(armor, 1.3), outline=False)
    _poly(ctx, [(-26, -44), (26, -44), (18, -30), (-18, -30)], cloth, lw=1.5)
    _seg(ctx, (-26, -44), (26, -44), 2.5, pal["trim"], outline=False)
    _ell(ctx, -50, -34, 17, 14, cloth, lw=2)
    _ell(ctx, 50, -34, 17, 14, cloth, lw=2)
    _seg(ctx, (-54, -30), (-42, 6), 3, pal["trim"], outline=False)
    hand = (68, -46) if expr == "shout" else (66, -26)
    _limb(ctx, (48, -32), (72, 10), 12, cloth)
    _limb(ctx, (72, 10), hand, 10, cloth)
    _ball(ctx, hand[0], hand[1], 5, skin)
    _kich(ctx, hand, 180, pal)
    _face(ctx, 0, -68, 26, pal, expr, mouth, beard=True, hat=True)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
       anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
       view="bust": cận cảnh nửa người, gốc giữa ngực.
       expr: neutral | angry | determined | sad | shout | smile | fear
       mouth: X (m, b, p) | A (a, ă, â) | E (e, ê) | I (i, y) | O (o, ô, ơ) | U (u, ư) | F (ph, v)."""
    pal = _pal(kit)
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, pal, expr, mouth, anim, ph)
    else:
        dead = anim in ("die", "dead")
        if dead:
            _ground_shadow(ctx, 130, 1.0)
            _full(ctx, kit, anim, ph, pal, False, expr, mouth)
        elif anim in ("idle", "walk", "run", "attack"):
            ctx.save()
            _ground_shadow(ctx, 135, 1.0)
            _horse(ctx, kit, anim, ph, pal)
            ctx.restore()
            ctx.save()
            ctx.translate(-6, 0)
            _full(ctx, kit, anim, ph, pal, True, expr, mouth)
            ctx.restore()
        else:
            _ground_shadow(ctx, 150)
            _full(ctx, kit, anim, ph, pal, False, expr, mouth)
    ctx.restore()
