# -*- coding: utf-8 -*-
"""NV041 - Dương Tư Húc, tướng hoạn quan nhà Đường cầm quân, mặt lạnh.
Vẽ cắt giấy 2D bằng cairo. Gốc (0,0) là điểm chạm đất (view full) hoặc giữa ngực (view bust).
Quay mặt sang phải. 100 đơn vị = 1,8 m. Nguồn sáng: trên-trái."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV041", "ten": "Dương Tư Húc", "height": 1.0}

TAU = math.tau
CLOAK_HEX = "#7B7D7D"
IRON = (0.80, 0.80, 0.82)
DARK = (0.12, 0.08, 0.06)
BROW = (0.10, 0.07, 0.05)
LIP = (0.62, 0.25, 0.22)
LIP_DK = (0.42, 0.14, 0.14)
MOUTH_IN = (0.14, 0.04, 0.04)
TEETH = (0.97, 0.95, 0.90)
BOOT = (0.15, 0.10, 0.07)
HILT = (0.30, 0.18, 0.10)
WHITE = (0.96, 0.95, 0.92)

# tilt: độ nghiêng lông mày trong (+ = hạ trong xuống); lift: nâng cả lông mày;
# eye: độ mở mắt; curve: khóe miệng (+ cười, - mím/xệ); mo: mở miệng
EXPR = {
    "neutral":    dict(tilt=0.0,  lift=0.0,  eye=0.72, curve=0.0,  mo=1.0),
    "angry":      dict(tilt=2.2,  lift=0.0,  eye=0.42, curve=-1.2, mo=1.0),
    "determined": dict(tilt=0.9,  lift=0.0,  eye=0.55, curve=-0.3, mo=1.0),
    "sad":        dict(tilt=-1.8, lift=0.0,  eye=0.70, curve=-1.6, mo=1.0),
    "shout":      dict(tilt=1.2,  lift=-1.4, eye=0.95, curve=-0.4, mo=1.6),
    "smile":      dict(tilt=-0.3, lift=0.0,  eye=0.40, curve=1.6,  mo=1.0),
    "fear":       dict(tilt=-1.4, lift=-1.8, eye=1.00, curve=-0.6, mo=0.8),
}

# khẩu hình: (nửa rộng, nửa cao, độ dồn môi sang phải)
MOUTH = {
    "X": (2.6, 0.0, 0.0),   # ngậm: m, b, p
    "A": (3.0, 3.0, 0.0),   # a, ă, â: mở rộng, há lớn
    "E": (3.4, 1.8, 0.0),   # e, ê: dẹt, hé
    "I": (3.8, 0.8, 0.0),   # i, y: kéo ngang
    "O": (1.6, 2.2, 0.4),   # o, ô, ơ: tròn đứng
    "U": (1.1, 1.2, 1.6),   # u, ư: chu môi sang phải
}


def _colors(kit):
    return dict(
        cloth=hex2rgb(kit.get("mau_ao", "#6D4C41")),
        armor=hex2rgb(kit.get("mau_giap", "#9E9E9E")),
        trim=hex2rgb(kit.get("mau_vien", "#F44336")),
        skin=hex2rgb(kit.get("mau_da", "#D9B38C")),
        cloak=hex2rgb(CLOAK_HEX),
        metal=hex2rgb(kit.get("mau_giap", "#9E9E9E")),
    )


def _arm(ctx, sh, a, col, skin):
    """Cánh tay hai đoạn; trả về (vị trí bàn tay, góc tổng)."""
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    _seg(ctx, sh, e, 7, shade(col, 0.82))
    _seg(ctx, e, h, 6, col)
    _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
    return h, a[0] + a[1]


def _leg(ctx, hip, lg, col):
    k = _pt(hip, lg[0], 25)
    f = _pt(k, lg[0] - lg[1], 24)
    _seg(ctx, hip, k, 9, col)
    _seg(ctx, k, f, 8, shade(col, 0.9))
    _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)], BOOT, lw=1)


def _sword(ctx, hand, ang, trim):
    """Kiếm thẳng: chuôi, cầm đỏ viền, lưỡi sáng có sống lưỡi."""
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    g = (-d[1], d[0])
    tip = (hand[0] + d[0] * 46, hand[1] + d[1] * 46)
    pommel = (hand[0] - d[0] * 8, hand[1] - d[1] * 8)
    _seg(ctx, pommel, hand, 2.6, HILT)
    _seg(ctx, (hand[0] + g[0] * 6, hand[1] + g[1] * 6), (hand[0] - g[0] * 6, hand[1] - g[1] * 6), 2.2, trim)
    _seg(ctx, hand, tip, 3.2, IRON)
    _seg(ctx, (hand[0] + d[0] * 3, hand[1] + d[1] * 3), (tip[0] - d[0] * 2, tip[1] - d[1] * 2), 0.8,
         WHITE, outline=False)
    _circle(ctx, pommel[0], pommel[1], 2.0, trim, outline=False)


def _armor_plate(ctx, pts, c):
    """Giáp minh quang: mặt sáng bên trái, mặt tối bên phải, viền đỏ, vạch lamen."""
    _poly(ctx, pts, c["armor"], lw=1.5)
    # bóng đổ bên phải (nguồn sáng trên-trái)
    r1 = mix(pts[1], pts[0], 0.45)
    r2 = mix(pts[2], pts[3], 0.45)
    _poly(ctx, [pts[1], pts[2], r2, r1], shade(c["armor"], 0.62), outline=False)
    for i in range(1, 3):
        t = i / 3
        _seg(ctx, mix(pts[0], pts[3], t), mix(pts[1], pts[2], t), 1, shade(c["armor"], 0.6), outline=False)
    l1 = mix(pts[0], pts[1], 0.25)
    l2 = mix(pts[3], pts[2], 0.25)
    _seg(ctx, l1, l2, 1.8, mix(c["armor"], WHITE, 0.55), outline=False)
    _seg(ctx, pts[0], pts[3], 1.2, c["trim"], outline=False)
    _seg(ctx, pts[1], pts[2], 1.2, c["trim"], outline=False)


def _helmet(ctx, c):
    """Mũ sắt tròn nâng lên để lộ trán; tua đỏ, dải viền đỏ, bóng sáng trên-trái."""
    m = c["metal"]
    cy = -8.5
    ctx.arc(0, cy, 10.0, math.pi, TAU)
    ctx.close_path()
    ctx.set_source_rgb(*m)
    ctx.fill_preserve()
    ctx.set_line_width(2)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke()
    ctx.arc(0, cy, 6.8, math.pi * 1.12, math.pi * 1.45)
    ctx.set_line_width(1.2)
    ctx.set_source_rgb(*mix(m, WHITE, 0.6))
    ctx.stroke()
    _poly(ctx, [(-9.8, cy), (-11.6, cy + 6), (-7.6, cy + 6.4), (-7.6, cy)], shade(m, 0.72), lw=1.2)
    _seg(ctx, (-10.0, cy - 0.2), (10.0, cy - 0.2), 2.2, c["trim"], outline=False)
    _seg(ctx, (0, cy - 10), (3.0, cy - 15), 1.5, c["trim"], outline=False)
    _circle(ctx, 3.0, cy - 15.5, 1.6, c["trim"], outline=False)


def _eye(ctx, ex, ey, o, skin):
    """Mắt: lòng trắng, mống đen, mí trên dày theo độ mở."""
    _poly(ctx, [(ex - 2.0, ey + 0.2), (ex + 2.0, ey + 0.2), (ex + 1.5, ey - 1.4 * o - 0.2), (ex - 1.5, ey - 1.4 * o - 0.2)],
          WHITE, outline=False)
    _circle(ctx, ex + 0.4, ey, 0.9 + 0.3 * o, DARK, outline=False)
    _seg(ctx, (ex - 2.2, ey - 1.5 * o), (ex + 2.2, ey - 1.5 * o), 0.9, BROW, outline=False)


def _mouth(ctx, vis, e):
    """Khẩu hình tiếng Việt trên mặt cắt đầu bán kính 10."""
    mx, my = 5.6, 4.6
    if vis == "F":                        # ph, v: răng trên cắn môi dưới
        _poly(ctx, [(mx - 2.4, my - 0.8), (mx + 2.4, my - 0.8), (mx + 2.4, my + 0.6), (mx - 2.4, my + 0.6)],
              TEETH, outline=False)
        _poly(ctx, [(mx - 2.6, my + 0.6), (mx + 2.4, my + 0.6), (mx + 1.6, my + 2.2), (mx - 1.4, my + 2.2)],
              LIP, lw=0.8)
        return
    w, h, dx = MOUTH.get(vis, MOUTH["X"])
    h *= e["mo"]
    cl = -e["curve"] * 0.7                # khóe miệng: + là cười (đi lên)
    if h < 0.3:                           # khép môi
        L = (mx - w, my + cl)
        M = (mx + dx, my + 0.3)
        R = (mx + w, my + cl)
        _seg(ctx, L, M, 1.2, LIP_DK, outline=False)
        _seg(ctx, M, R, 1.2, LIP_DK, outline=False)
        return
    pts = [(mx - w, my + cl), (mx + dx, my - h), (mx + w, my + cl), (mx + dx, my + h)]
    _poly(ctx, pts, LIP, outline=True, lw=0.8)
    cx = mx + dx
    ip = [(cx + (x - cx) * 0.6, my + (y - my) * 0.6) for x, y in pts]
    _poly(ctx, ip, MOUTH_IN, outline=False)
    if h > 1.5 and vis in ("A", "E"):     # hàm trên thấy răng
        _seg(ctx, (mx + dx - w * 0.6, my - h * 0.55), (mx + dx + w * 0.6, my - h * 0.55), 0.9, TEETH, outline=False)


def _face(ctx, c, e, vis):
    """Đầu tròn bán-3/4 quay phải, tâm (0,0), bán kính 10. Bóng đổ bên phải."""
    skin = c["skin"]
    dark = shade(skin, 0.72)
    _circle(ctx, -9.6, 1.2, 2.1, shade(skin, 0.9), lw=1.2)        # tai
    _circle(ctx, 0, 0, 10, dark, lw=1.8)                           # nền tối
    _circle(ctx, -0.8, -0.8, 9.2, skin, outline=False)             # mặt sáng
    _circle(ctx, 7.5, 2.5, 2.4, mix(skin, dark, 0.5), outline=False)  # má phải khuất
    ctx.arc(0, 0, 8.6, math.pi * 1.08, math.pi * 1.45)            # highlight
    ctx.set_line_width(1.0)
    ctx.set_source_rgb(*mix(skin, WHITE, 0.45))
    ctx.stroke()
    eyes = ((1.8, -1.6), (5.6, -1.4))
    for ex, ey in eyes:
        _eye(ctx, ex, ey, e["eye"], skin)
    by = -4.6 + e["lift"]
    t = e["tilt"]
    for ex, _ in eyes:
        _seg(ctx, (ex + 1.6, by + t), (ex - 2.6, by - t * 0.4), 1.6, BROW, outline=False)
    # mũi: sống sáng và cánh mũi tối
    _seg(ctx, (7.4, -0.6), (8.9, 2.4), 1.2, dark, outline=False)
    _seg(ctx, (8.9, 2.4), (7.2, 2.6), 1.1, dark, outline=False)
    # nếp nhăn khóe miệng khi biểu cảm mạnh
    if e["curve"] < -0.9:
        _seg(ctx, (7.2, 3.6), (7.8, 6.2), 0.8, dark, outline=False)
    _mouth(ctx, vis, e)


def _head(ctx, c, e, vis):
    _face(ctx, c, e, vis)
    _helmet(ctx, c)


def _full(ctx, c, anim, ph, e, vis):
    p = pose(anim, ph, "slash")
    ctx.save()
    ctx.translate(0, 1.5)
    ctx.scale(44, 6)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.2 if anim in ("dead",) else 0.28)
    ctx.fill()

    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    lean = p["lean"]
    bob = p["bob"]
    hip = (0, -50 - bob)
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    lr = math.radians(lean)
    n = (math.cos(lr), math.sin(lr))

    _poly(ctx, [(sh[0] - 4, sh[1] - 2), (sh[0] + 4, sh[1]), (hip[0] - 14, hip[1] + 38),
                (hip[0] - 36, hip[1] + 30)], shade(c["cloak"], 0.6))
    _poly(ctx, [(sh[0] - 3, sh[1]), (sh[0] + 2, sh[1] + 1), (hip[0] - 18, hip[1] + 30),
                (hip[0] - 30, hip[1] + 26)], c["cloak"], lw=1)

    # tay xa + kiếm (bóng tối vì nằm sau thân)
    hB, aB = _arm(ctx, sh, p["armB"], shade(c["cloth"], 0.7), shade(c["skin"], 0.75))
    _sword(ctx, hB, aB, c["trim"])
    _leg(ctx, hip, p["legB"], shade(c["cloth"], 0.45))

    _poly(ctx, [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
                (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])], shade(c["cloth"], 0.8))
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _armor_plate(ctx, vest, c)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] - 15, hip[1] + 16)], shade(c["cloth"], 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3.5, c["cloak"], outline=False)
    _seg(ctx, (hip[0] - 12, hip[1] + 1.5), (hip[0] + 12, hip[1] + 1.5), 1.0, shade(c["cloak"], 0.6), outline=False)

    _leg(ctx, hip, p["legF"], shade(c["cloth"], 0.55))

    _seg(ctx, head, sh, 5, shade(c["skin"], 0.8), outline=False)
    ctx.save()
    ctx.translate(head[0], head[1])
    ctx.scale(0.95, 0.95)
    _head(ctx, c, e, vis)
    ctx.restore()

    _arm(ctx, sh, p["armF"], c["cloth"], c["skin"])
    ctx.restore()


def _bust(ctx, c, e, vis):
    """Cận cảnh nửa người: gốc giữa ngực; đơn vị cục bộ × 2,5."""
    ctx.scale(2.5, 2.5)
    _poly(ctx, [(-24, -14), (24, -14), (29, 30), (-29, 30)], shade(c["cloak"], 0.6), lw=1.5)
    _poly(ctx, [(-19, -8), (19, -8), (21, 30), (-21, 30)], c["cloth"], lw=1.5)
    _armor_plate(ctx, [(-15, -10), (15, -10), (13, 18), (-13, 18)], c)
    _circle(ctx, -18, -10, 5.5, c["armor"], lw=1.5)
    _circle(ctx, 18, -10, 5.5, shade(c["armor"], 0.7), lw=1.5)
    _seg(ctx, (-18, -10), (-15, -10), 1.2, c["trim"], outline=False)
    _seg(ctx, (18, -10), (15, -10), 1.2, c["trim"], outline=False)
    _seg(ctx, (0, -12), (0, -7), 6, shade(c["skin"], 0.8), outline=False)
    _seg(ctx, (-21, 26), (21, 26), 3.5, c["cloak"], outline=False)
    ctx.save()
    ctx.translate(0, -20)
    _head(ctx, c, e, vis)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc chạm đất. view="bust": cận cảnh nửa người, gốc giữa ngực.
    anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
    expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    c = _colors(kit or {})
    e = EXPR.get(expr, EXPR["neutral"])
    vis = mouth if (mouth in MOUTH or mouth == "F") else "X"
    ph = float(ph) % 1.0
    ctx.save()
    try:
        if view == "bust":
            _bust(ctx, c, e, vis)
        else:
            _full(ctx, c, anim, ph, e, vis)
    finally:
        ctx.restore()
