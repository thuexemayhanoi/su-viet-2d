# -*- coding: utf-8 -*-
"""NV181 - Trương Triều Long, Tổng binh quân Thanh, Tết Kỷ Dậu 1789.
Vẽ bằng pycairo theo phong cách cắt giấy 2D: viền nâu sẫm, mảng màu phẳng, một nguồn sáng
phía trên-trái (buổi sáng đầu xuân), mặt tối đổ khối, bóng dưới chân.
Quân phục: áo xanh viền trắng, giáp lam (giáp kit pha màu #34495E), mũ thanh (qing_cap), vũ khí kích, cưỡi ngựa xám.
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

EXPR = {  # (lông mày, độ mở mắt, độ cong khóe miệng, độ mở miệng)
    "neutral":    (0.00, 1.00, 0.0, 1.0),
    "angry":      (0.18, 0.62, -0.6, 0.9),
    "determined": (0.07, 0.70, -0.2, 0.8),
    "sad":        (-0.14, 0.85, -1.0, 0.9),
    "shout":      (-0.16, 1.15, 0.0, 1.6),
    "smile":      (-0.04, 0.30, 1.0, 1.0),
    "fear":       (-0.20, 1.30, -0.3, 1.3),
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


def _ground_shadow(ctx, w):
    ctx.save()
    ctx.translate(0, 0)
    ctx.scale(w, 7)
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
        "armor": mix(giap, lam, 0.35),          # giáp lam: xanh đen pha xám lam
        "trim": hex2rgb(kit.get("mau_vien", "#FFFFFF")),
        "skin": hex2rgb(kit.get("mau_da", "#D9B38C")),
        "pants": shade(cloth, 0.6),
        "horse": (0.66, 0.66, 0.63),            # ngựa xám
        "mane": lam,
        "cap": shade(giap, 0.9),
    }


# ---------------------------------------------------------------- khuôn mặt
def _face(ctx, cx, cy, r, pal, expr, mouth, beard=True, hat=True):
    brow, eyeo, corner, mopen = EXPR.get(expr, EXPR["neutral"])
    skin = pal["skin"]
    # tóc đuôi sam sau đầu
    _seg(ctx, (cx - r * 0.6, cy - r * 0.5), (cx - r * 1.35, cy + r * 0.45), r * 0.34, HAIR)
    _ball(ctx, cx, cy, r, skin)
    _ell(ctx, cx - r * 0.86, cy + r * 0.08, r * 0.20, r * 0.26, shade(skin, 0.85), lw=1.1)  # tai
    # mắt
    eyes = (cx + r * 0.02, cx + r * 0.46)
    ey = cy - r * 0.14
    for i, ex in enumerate(eyes):
        rx, ry = r * 0.17, max(r * 0.10, r * 0.13 * eyeo)
        if expr == "smile":
            ctx.set_line_width(max(1.2, r * 0.09)); _c(ctx, INK)
            ctx.arc(ex, ey + r * 0.02, rx * 0.9, math.pi * 1.15, math.pi * 1.85); ctx.stroke()
        else:
            _ell(ctx, ex, ey, rx, ry, (0.97, 0.96, 0.92), outline=False)
            _ell(ctx, ex + r * 0.03, ey + r * 0.02, rx * 0.55, ry * 0.85, HAIR, outline=False)
            # mí trên: góc nghiêng theo cảm xúc
            tilt = {"angry": 0.35, "determined": 0.2, "sad": -0.25}.get(expr, 0.0)
            lid_y = ey - ry - r * 0.02
            _seg(ctx, (ex - rx * 1.1, lid_y - tilt * rx * 0.5), (ex + rx * 1.1, lid_y + tilt * rx * 0.5),
                 max(1.2, r * 0.11), INK, outline=False)
        # lông mày: đầu gần sống mũi (bên phải) hạ/nâng theo cảm xúc
        by = ey - r * 0.34 - (brow * r if i == 1 else brow * r * 0.6)
        inner = brow * r * 1.3 * (1 if i == 1 else 0.7)
        _seg(ctx, (ex - rx * 1.4, by - (inner * -0.4)), (ex + rx * 1.4, by + inner),
             max(1.3, r * 0.14), HAIR, outline=False)
    # mũi
    _seg(ctx, (cx + r * 0.62, cy + r * 0.02), (cx + r * 0.74, cy + r * 0.34), max(1.0, r * 0.09), shade(skin, 0.7), outline=False)
    _seg(ctx, (cx + r * 0.74, cy + r * 0.34), (cx + r * 0.5, cy + r * 0.36), max(1.0, r * 0.09), shade(skin, 0.7), outline=False)
    if beard:
        _poly(ctx, [(cx - r * 0.55, cy + r * 0.12), (cx - r * 0.45, cy + r * 0.85), (cx + r * 0.05, cy + r * 1.42),
                    (cx + r * 0.52, cy + r * 0.92), (cx + r * 0.58, cy + r * 0.22), (cx + r * 0.2, cy + r * 0.48)],
              HAIR, outline=False)
    # ria mép
    _seg(ctx, (cx + r * 0.18, cy + r * 0.40 + corner * 0.0), (cx + r * 0.72, cy + r * 0.44),
         max(1.3, r * 0.14), HAIR, outline=False)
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
    """Khẩu hình tiếng Việt: X ngậm, A há, E hé ngang, I cười hẹp, O tròn, U chu môi, F răng-môi."""
    my -= corner * 0.03 * r
    lipc = (0.50, 0.22, 0.20)
    if v == "X":   # m, b, p: hai môi ép sát
        _seg(ctx, (mx - r * 0.28, my - corner * 0.04 * r), (mx + r * 0.28, my - corner * 0.04 * r),
             max(1.3, r * 0.13), lipc, outline=False)
        _seg(ctx, (mx - r * 0.12, my + r * 0.06), (mx + r * 0.12, my + r * 0.06), max(1.0, r * 0.06),
             shade(lipc, 1.2), outline=False)
    elif v == "A":  # a, ă, â: há rộng
        _ell(ctx, mx, my, r * 0.22, r * 0.24 * mopen, MOUTH_IN, outline=True, lw=1.1)
        _ell(ctx, mx, my + r * 0.10 * mopen, r * 0.14, r * 0.07 * mopen, (0.70, 0.30, 0.28), outline=False)
    elif v == "E":  # e, ê: hé ngang
        _ell(ctx, mx, my, r * 0.30, r * 0.13 * mopen, MOUTH_IN, outline=True, lw=1.1)
    elif v == "I":  # i, y: môi kéo ngang, khóe hơi lên
        _seg(ctx, (mx - r * 0.32, my - r * 0.04), (mx + r * 0.32, my - r * 0.04 - 0.02 * r),
             max(1.2, r * 0.10), MOUTH_IN, outline=False)
        _seg(ctx, (mx - r * 0.32, my - r * 0.04), (mx - r * 0.30, my - r * 0.10), 1.0, MOUTH_IN, outline=False)
        _seg(ctx, (mx + r * 0.32, my - r * 0.06), (mx + r * 0.34, my - r * 0.12), 1.0, MOUTH_IN, outline=False)
    elif v == "O":  # o, ô, ơ: tròn
        _ell(ctx, mx - r * 0.02, my, r * 0.13, r * 0.16 * mopen, MOUTH_IN, outline=True, lw=1.1)
    elif v == "U":  # u, ư: môi chu ra
        _ell(ctx, mx - r * 0.10, my, r * 0.12, r * 0.11 * mopen, lipc, outline=True, lw=1.2)
        _ell(ctx, mx - r * 0.10, my, r * 0.06, r * 0.05 * mopen, MOUTH_IN, outline=False)
    elif v == "F":  # ph, v: răng trên chạm môi dưới
        _poly(ctx, [(mx - r * 0.22, my - r * 0.10), (mx + r * 0.22, my - r * 0.10),
                    (mx + r * 0.22, my - r * 0.01), (mx - r * 0.22, my - r * 0.01)], TEETH, lw=0.9)
        _poly(ctx, [(mx - r * 0.24, my - r * 0.01), (mx + r * 0.24, my - r * 0.01),
                    (mx + r * 0.18, my + r * 0.12), (mx - r * 0.18, my + r * 0.12)], lipc, lw=0.9)


# ---------------------------------------------------------------- vũ khí
def _kich(ctx, hand, ang, pal, flash=0.0):
    """Kích: cán gỗ dài, lưỡi cong, tua đỏ ở gốc lưỡi."""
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
    _seg(ctx, (base[0] + n[0] * 2, base[1] + n[1] * 2), (tip[0] + d[0] * 22 + n[0] * 10, tip[1] + d[1] * 22 + n[1] * 10),
         1.0, (0.45, 0.45, 0.48), outline=False)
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
    coat, dark, mane = pal["horse"], shade(pal["horse"], 0.70), pal["mane"]
    nod = 3 * s if run else 0.0

    def leg(x, off, col):
        a = amp * math.sin(TAU * (ph + off))
        top = (x, -72 - bob)
        k = _pt(top, a, 34)
        f = _pt(k, a - (25 if a > 0 else 5), 30)
        _limb(ctx, top, k, 9, col)
        _limb(ctx, k, f, 6.5, col)
        _poly(ctx, [(f[0] - 3, f[1] - 2), (f[0] + 6, f[1] - 2), (f[0] + 6, f[1] + 2), (f[0] - 3, f[1] + 2)],
              (0.12, 0.09, 0.07), lw=0.8)

    leg(-50, 0.5, dark)
    leg(-30, 0.0, dark)
    ctx.move_to(-68, -100 - bob)
    ctx.curve_to(-96, -86, -100, -52 + 6 * s, -90, -40 + 6 * s)
    ctx.set_line_width(7); _c(ctx, mane); ctx.stroke()
    _ell(ctx, -5, -96 - bob, 68, 28, dark, lw=2.0)
    _ell(ctx, -6, -98 - bob, 62, 24, coat, outline=False)
    _poly(ctx, [(40, -104 - bob), (62, -150 - bob + nod), (80, -144 - bob + nod), (62, -92 - bob)], coat, lw=2)
    _seg(ctx, (56, -146 - bob + nod), (34, -102 - bob), 7, mane, outline=False)
    _poly(ctx, [(70, -152 - bob + nod), (100, -134 - bob + nod), (98, -120 - bob + nod), (72, -130 - bob + nod)], coat, lw=1.8)
    _circle(ctx, 90, -132 - bob + nod, 1.8, (0.05, 0.04, 0.03), outline=False)
    leg(38, 0.0, coat)
    leg(50, 0.5, coat)
    # yên và thảm yên xanh viền trắng
    _poly(ctx, [(-28, -122 - bob), (22, -122 - bob), (18, -106 - bob), (-24, -106 - bob)], pal["cloth"], lw=1.5)
    _seg(ctx, (-26, -107 - bob), (20, -107 - bob), 3, pal["trim"], outline=False)


# ---------------------------------------------------------------- thân người
def _rider_legs(ctx, hip, col, mounted):
    if mounted:
        k = (hip[0] + 22, hip[1] + 2)
        f = (hip[0] + 26, hip[1] + 24)
        _limb(ctx, hip, k, 9, col)
        _limb(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] + 2), (f[0] + 8, f[1] + 2), (f[0] + 8, f[1] + 6), (f[0] - 3, f[1] + 6)],
              (0.15, 0.10, 0.07), lw=1)


def _full(ctx, kit, anim, ph, pal, mounted, expr, mouth):
    attack = "slash" if anim == "attack" else "idle"
    p = pose(anim, ph, attack)
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    if mounted:
        hip = (0, -124 - 1.5 * abs(math.sin(TAU * ph)))
    else:
        hip = (0, -52 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 13)
    cloth, armor, skin = pal["cloth"], pal["armor"], pal["skin"]

    # chân xa
    if not mounted:
        for lg, col in ((p["legB"], shade(pal["pants"], 0.85)),):
            k = _pt(hip, lg[0], 25)
            f = _pt(k, lg[0] - lg[1], 24)
            _limb(ctx, hip, k, 9, col)
            _limb(ctx, k, f, 8, col)
            _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
                  (0.15, 0.10, 0.07), lw=1)
    # cánh tay xa
    hB, aB = _arm(ctx, sh, p["armB"], shade(cloth, 0.8), skin)
    # thân giáp lam (lamellar)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 10 * n[0], sh[1] + 10 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])]
    _poly(ctx, torso, cloth, lw=2)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, armor, lw=1.5)
    for i in range(1, 4):
        t = i / 4
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1, shade(armor, 0.6), outline=False)
    _poly(ctx, [(hip[0] - 13, hip[1] - 2), (hip[0] + 13, hip[1] - 2), (hip[0] + 16, hip[1] + 16), (hip[0] - 16, hip[1] + 16)],
          shade(armor, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 13, hip[1] - 1), (hip[0] + 13, hip[1] - 1), 3, pal["trim"], outline=False)
    # kích (sau người khi chém)
    if anim != "dead":
        _kich(ctx, hB, aB, pal) if p["armB"][0] > 90 else None
    if mounted:
        _rider_legs(ctx, hip, shade(pal["pants"], 1.1), True)
    else:
        k = _pt(hip, p["legF"][0], 25)
        f = _pt(k, p["legF"][0] - p["legF"][1], 24)
        _limb(ctx, hip, k, 9, pal["pants"])
        _limb(ctx, k, f, 8, pal["pants"])
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.15, 0.10, 0.07), lw=1)
    # đầu
    _face(ctx, head[0], head[1], 10.5, pal, expr, mouth, beard=True, hat=True)
    # cánh tay gần + kích
    hF, aF = _arm(ctx, sh, p["armF"], cloth, skin)
    weapon_ang = aF if anim != "attack" else aB
    _kich(ctx, hF, weapon_ang, pal)


def _bust(ctx, kit, pal, expr, mouth, anim, ph):
    cloth, armor, skin = pal["cloth"], pal["armor"], pal["skin"]
    _poly(ctx, [(-14, -50), (14, -50), (14, -34), (-14, -34)], shade(skin, 0.85), lw=1.5)   # cổ
    _poly(ctx, [(-54, -36), (54, -36), (60, 60), (-60, 60)], armor, lw=2.5)                 # thân giáp
    for i in range(5):
        y = -24 + i * 16
        _seg(ctx, (-56, y), (56, y), 1.4, shade(armor, 0.6), outline=False)
        _seg(ctx, (-56, y + 2), (56, y + 2), 1.0, shade(armor, 1.25), outline=False)
    _poly(ctx, [(-26, -44), (26, -44), (18, -30), (-18, -30)], cloth, lw=1.5)               # cổ áo
    _seg(ctx, (-26, -44), (26, -44), 2.5, pal["trim"], outline=False)
    _ell(ctx, -50, -34, 17, 14, cloth, lw=2)                                                  # vai
    _ell(ctx, 50, -34, 17, 14, cloth, lw=2)
    _seg(ctx, (-54, -30), (-42, 6), 3, pal["trim"], outline=False)
    # tay phải nâng kích
    hand = (68, -46) if expr == "shout" else (66, -26)
    _limb(ctx, (48, -32), (72, 10), 12, cloth)
    _limb(ctx, (72, 10), hand, 10, cloth)
    _ball(ctx, hand[0], hand[1], 5, skin)
    _kich(ctx, hand, 180, pal)
    _face(ctx, 0, -68, 26, pal, expr, mouth, beard=True, hat=True)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc tọa độ ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
       anim: idle | walk | run | attack | die | dead ; ph: pha 0..1 của chu kỳ động tác.
       view="bust": cận cảnh nửa người cho cảnh thoại, gốc ở giữa ngực, đầu cao khoảng 60 đơn vị,
       expr: neutral | angry | determined | sad | shout | smile | fear
       mouth (khẩu hình tiếng Việt): X (ngậm: m, b, p) | A (a, ă, â) | E (e, ê) | I (i, y) | O (o, ô, ơ) | U (u, ư) | F (ph, v)."""
    pal = _pal(kit)
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, pal, expr, mouth, anim, ph)
    else:
        dead = anim in ("die", "dead")
        if not dead:
            _ground_shadow(ctx, 150)
        if dead:
            _full(ctx, kit, anim, ph, pal, False, expr, mouth)
        elif anim in ("idle", "walk", "run", "attack"):
            # cưỡi ngựa xám: ngựa vẽ trước, người sau
            ctx.save()
            _ground_shadow(ctx, 110)
            _horse(ctx, kit, anim, ph, pal)
            ctx.restore()
            ctx.save()
            ctx.translate(-6, 0)
            _full(ctx, kit, "idle" if anim == "idle" else anim, ph, pal, True, expr, mouth)
            ctx.restore()
        else:
            _full(ctx, kit, anim, ph, pal, False, expr, mouth)
    ctx.restore()
