# -*- coding: utf-8 -*-
"""NV167 Trần Quang Diệu, Đô đốc Tây Sơn (1784–1785). Vạm vỡ, khăn đỏ, áo chẽn đỏ,
vest đen, đao, râu ngắn. Vẽ đứng (full) hoặc cận cảnh nửa người (bust).
Nguồn sáng: trên-trái. Vùng sáng ở mặt trên-trái, vùng tối ở mặt dưới-phải."""
import math
from engine.rig import _seg, _poly, _circle, _pt, pose, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV167", "ten": "Trần Quang Diệu", "height": 1.0}

TAU = math.tau
SKIN_DARK = (0.42, 0.25, 0.14)
HAIR = (0.08, 0.06, 0.05)
BEARD = (0.20, 0.14, 0.10)
MOUTH_IN = (0.30, 0.10, 0.09)
LIP = (0.40, 0.18, 0.14)
WHITE = (0.96, 0.95, 0.92)
PANTS = (0.16, 0.13, 0.12)
STEEL = (0.80, 0.82, 0.85)
WOOD = (0.32, 0.20, 0.10)
BOOT = (0.10, 0.07, 0.05)

# khẩu hình: (mở dọc, rộng) — phóng to để đọc được ở cỡ nhỏ
VISEME = {
    "X": (0.0, 3.0),   # ngậm: m, b, p
    "A": (6.0, 3.4),   # a, ă, â
    "E": (3.8, 4.2),   # e, ê
    "I": (1.6, 5.0),   # i, y (môi kéo ngang)
    "O": (5.2, 2.2),   # o, ô, ơ (tròn)
    "U": (2.4, 1.4),   # u, ư (chu nhỏ)
    "F": (1.8, 3.6),   # ph, v (răng trên chạm môi dưới)
}

# expr: (lông mày trong hạ xuống (+), nâng lông mày (+ = lên), độ mở mắt, khóe miệng (+ = cười))
EXPR = {
    "neutral":    (0.0, 0.0, 1.0, 0.0),
    "angry":      (3.2, 0.0, 0.7, -1.0),
    "determined": (1.8, 0.0, 0.9, 0.0),
    "sad":        (-2.8, 0.0, 0.8, -1.8),
    "shout":      (-0.6, -1.6, 1.35, -0.3),
    "smile":      (0.0, 0.0, 0.5, 2.0),
    "fear":       (-2.6, -2.4, 1.5, -0.5),
}

FULL_FACE_K = 1.25   # phóng đặc trưng khuôn mặt cho cảnh toàn thân
HEAD_R_FULL = 11.5   # đầu toàn thân to hơn một chút để đọc khuôn mặt


def _shadow(ctx, rx=48, ry=8):
    """Bóng tiếp xúc dưới chân: ellipse tối, lệch nhẹ về phía bên phải (đối diện nguồn sáng)."""
    ctx.save()
    ctx.translate(6, 0)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.32)
    ctx.fill()


def _overlay(ctx, pts, a=0.20):
    """Lớp tối đổ khối ở phía khuất sáng (bên phải)."""
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgba(0, 0, 0, a)
    ctx.fill()


def _highlight(ctx, pts, a=0.16):
    """Vệt sáng trên mặt hướng về nguồn sáng (trên-trái)."""
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgba(1, 0.97, 0.9, a)
    ctx.fill()


def _face(ctx, cx, cy, k, expr, mouth, beard):
    """Mắt có lòng trắng đủ lớn, lông mày dày, mũi, râu quai nón, miệng theo khẩu hình.
    Toạ độ gốc theo đầu R=10.5; k là hệ số phóng đặc trưng."""
    bri, rai, eye, curl = EXPR.get(expr, EXPR["neutral"])

    def P(dx, dy):
        return (cx + dx * k, cy + dy * k)

    # tai
    _circle(ctx, *P(-2.6, 1.2), 2.2 * k, SKIN_DARK, outline=False)
    # mắt: lòng trắng tối thiểu 1.8 để đọc ở cỡ nhỏ, đồng tử lớn, mí trên đậm
    for ex in (1.6, 6.2):
        h = max(1.8, 2.1 * eye)
        _poly(ctx, [P(ex - 1.7, -2.0), P(ex, -2.0 - h), P(ex + 1.7, -2.0), P(ex, -2.0 + 1.0 * h)],
              WHITE, outline=False)
        _circle(ctx, *P(ex + 0.4, -2.0), 1.1 * k, HAIR, outline=False)
        _seg(ctx, P(ex - 1.9, -2.0 - 0.35 * h), P(ex + 1.9, -2.0 - 0.35 * h), 1.0 * k, HAIR, outline=False)
        _seg(ctx, P(ex - 1.2, -2.0 + 0.9 * h), P(ex + 1.2, -2.0 + 0.9 * h), 0.5 * k, SKIN_DARK, outline=False)
    # lông mày dày: đầu trong hạ xuống khi giận, nhướn khi sợ
    ob = (-0.6, -5.8 - rai * 0.5 - bri * 0.2)
    ib = (4.8, -5.4 - rai + bri)
    _seg(ctx, P(*ob), P(*ib), 2.4 * k, HAIR, outline=False)
    # mũi có vệt sáng bên trái (nguồn trên-trái) và bóng bên phải
    _seg(ctx, P(5.2, -0.8), P(7.8, 1.5), 1.0 * k, mix(SKIN_DARK, (0, 0, 0), 0.3), outline=False)
    _seg(ctx, P(4.6, 0.2), P(5.8, 0.4), 0.5 * k, (0.66, 0.46, 0.30), outline=False)
    # râu quai nón: dải theo hàm + ria mép
    if beard:
        _poly(ctx, [P(-1.8, 2.8), P(1.4, 8.6), P(4.6, 11.0), P(8.8, 8.2),
                    P(9.6, 2.6), P(7.2, 4.4), P(4.2, 5.6), P(2.0, 5.2)], BEARD, outline=False)
        _seg(ctx, P(3.4, 4.6), P(7.2, 4.4), 1.4 * k, HAIR, outline=False)
    # miệng theo khẩu hình
    ho, wd = VISEME.get(mouth, VISEME["X"])
    if expr == "shout":
        ho += 2.0
    mx, my = 6.4, 4.8 - curl * 0.3
    if ho < 0.6:
        L, R_, C = P(mx - wd, my - curl), P(mx + wd, my - curl), P(mx, my + 1.0 - curl * 0.9)
        ctx.move_to(*L)
        ctx.curve_to(C[0], C[1], C[0], C[1], R_[0], R_[1])
        ctx.set_line_cap(1)
        ctx.set_line_width(1.8 * k)
        ctx.set_source_rgba(LIP[0], LIP[1], LIP[2], 1.0)
        ctx.stroke()
    else:
        cy_m = my - curl * 0.3
        pts = [P(mx + wd * math.cos(t), cy_m + ho / 2 * math.sin(t))
               for t in [TAU * i / 14 for i in range(14)]]
        _poly(ctx, pts, MOUTH_IN, lw=1.0 * k)
        if ho > 3.0:
            _circle(ctx, *P(mx, cy_m + ho * 0.25), 0.9 * k, LIP, outline=False)
        if mouth == "F":
            # răng trên chạm môi dưới: dải trắng ngang đỉnh miệng
            _poly(ctx, [P(mx - wd * 0.8, cy_m - ho * 0.42), P(mx + wd * 0.8, cy_m - ho * 0.42),
                        P(mx + wd * 0.8, cy_m - ho * 0.05), P(mx - wd * 0.8, cy_m - ho * 0.05)],
                  WHITE, outline=False)
            _seg(ctx, P(mx - wd * 0.6, cy_m + ho * 0.1), P(mx + wd * 0.6, cy_m + ho * 0.1),
                 0.7 * k, LIP, outline=False)
        elif mouth == "E":
            # khóe miệng kéo ngang: thêm đường môi trên
            _seg(ctx, P(mx - wd, cy_m - ho * 0.5), P(mx + wd, cy_m - ho * 0.5), 0.6 * k, LIP, outline=False)


def _wrap(ctx, cx, cy, R, k, cloth):
    """Khăn đỏ phủ đỉnh đầu, cắt theo vòng đầu; đuôi khăn rủ ra sau có viền."""
    edge = cy - 7.5 * k
    ctx.save()
    ctx.new_path()
    ctx.arc(cx, cy, R, 0, TAU)
    ctx.clip()
    ctx.rectangle(cx - R - 4, cy - R - 4, 2 * R + 8, (edge - (cy - R - 4)))
    ctx.set_source_rgba(cloth[0], cloth[1], cloth[2], 1.0)
    ctx.fill()
    ctx.restore()
    _highlight(ctx, [(cx - R * 0.6, cy - R * 0.8), (cx + R * 0.1, cy - R * 0.95),
                     (cx + R * 0.1, cy - R * 0.55), (cx - R * 0.6, cy - R * 0.4)], 0.18)
    tail = [(cx - R * 0.9, cy - R * 0.55), (cx - R * 1.2, cy - R * 0.25),
            (cx - R * 1.75, cy + R * 0.3), (cx - R * 1.45, cy + R * 0.45),
            (cx - R * 0.95, cy + R * 0.0)]
    _poly(ctx, tail, cloth, lw=1.6)


def _dao(ctx, hand, ang, trim):
    """Đao: chuôi gỗ, tsuba vàng viền, lưỡi thép rộng cong ở đầu."""
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])

    def P(s, t):
        return (hand[0] + d[0] * s + n[0] * t, hand[1] + d[1] * s + n[1] * t)

    _seg(ctx, P(-8, 0), P(0, 0), 3.5, WOOD)
    _seg(ctx, P(0, 9), P(0, -9), 3, trim)
    blade = [P(4, -4), P(30, -5.5), P(54, -4.5), P(70, 0.5), P(54, 1.5), P(30, 2.0), P(4, 3.5)]
    _poly(ctx, blade, STEEL, lw=1.4)
    _seg(ctx, P(8, -1.8), P(50, -2.0), 1.1, (0.96, 0.97, 0.98), outline=False)


def _leg(ctx, hip, lg, col):
    """Chân dày, ống quần tối, ủng nâu sẫm để tách khỏi nền."""
    k = _pt(hip, lg[0], 26)
    f = _pt(k, lg[0] - lg[1], 25)
    _seg(ctx, hip, k, 15, col)
    _seg(ctx, k, f, 13, col)
    _poly(ctx, [(f[0] - 6, f[1] - 4), (f[0] + 12, f[1] - 4), (f[0] + 12, f[1] + 4), (f[0] - 6, f[1] + 4)],
          BOOT, lw=1)


def _arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 16)
    h = _pt(e, a[0] + a[1], 15)
    _seg(ctx, sh, e, 11.5, col)
    _seg(ctx, e, h, 10, col)
    _circle(ctx, h[0], h[1], 4.2, skin, lw=1)
    return h, a[0] + a[1]


def _bust(ctx, kit, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#C62828"))
    armor = hex2rgb(kit.get("mau_giap", "#212121"))
    trim = hex2rgb(kit.get("mau_vien", "#FFEB3B"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    k = 2.6
    R = 10.5 * k
    hc = (0, -58)
    # cổ và thân áo chẽn
    _poly(ctx, [(-8, -44), (8, -44), (9, -32), (-9, -32)], shade(skin, 0.8))
    _poly(ctx, [(-16, -42), (16, -42), (62, -30), (68, 62), (-68, 62), (-62, -30)], cloth)
    _overlay(ctx, [(30, -36), (62, -30), (68, 62), (34, 62)], 0.24)
    _highlight(ctx, [(-60, -28), (-30, -36), (-26, 50), (-58, 60)], 0.12)
    # vest đen, cổ viền vàng
    _poly(ctx, [(-14, -42), (14, -42), (30, -30), (26, 62), (-26, 62), (-30, -30)], armor)
    _highlight(ctx, [(-22, -28), (-12, -28), (-14, 50), (-22, 50)], 0.10)
    _seg(ctx, (-14, -42), (14, -42), 3, trim)
    _seg(ctx, (-28, 52), (28, 52), 4, trim)
    # bóng đầu đổ xuống cổ (lớp mờ, lệch về phải theo nguồn trên-trái)
    _overlay(ctx, [(-R * 0.5, -48), (R * 0.9, -50), (R * 0.9, -38), (-R * 0.4, -40)], 0.30)
    # đầu
    _circle(ctx, hc[0], hc[1], R, skin)
    _overlay(ctx, [(R * 0.2, hc[1] - R * 0.2), (R * 1.0, hc[1] + R * 0.1),
                   (R * 0.6, hc[1] + R * 0.9), (R * 0.1, hc[1] + R * 0.6)], 0.16)
    _highlight(ctx, [(-R * 0.8, hc[1] - R * 0.4), (-R * 0.2, hc[1] - R * 0.85),
                     (-R * 0.1, hc[1] - R * 0.2), (-R * 0.7, hc[1] + R * 0.2)], 0.14)
    _wrap(ctx, hc[0], hc[1], R, k, cloth)
    _face(ctx, hc[0], hc[1], k, expr, mouth, True)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    if view == "bust":
        _bust(ctx, kit, expr, mouth)
        return

    cloth = hex2rgb(kit.get("mau_ao", "#C62828"))
    armor = hex2rgb(kit.get("mau_giap", "#212121"))
    trim = hex2rgb(kit.get("mau_vien", "#FFEB3B"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))

    p = pose(anim, ph, "slash")
    ctx.save()
    _shadow(ctx)
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))

    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 32)
    head = _pt(sh, 180 + lean, 10)
    nrm = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    # tay xa + đao (sau thân)
    hB, aB = _arm(ctx, sh, p["armB"], shade(cloth, 0.75), skin)
    _dao(ctx, hB, aB, trim)
    _leg(ctx, hip, p["legB"], shade(PANTS, 0.8))

    # thân vạm vỡ: vai rộng (20), hông dày (15)
    torso = [(hip[0] - 15 * nrm[0], hip[1] - 15 * nrm[1]), (hip[0] + 15 * nrm[0], hip[1] + 15 * nrm[1]),
             (sh[0] + 20 * nrm[0], sh[1] + 20 * nrm[1]), (sh[0] - 20 * nrm[0], sh[1] - 20 * nrm[1])]
    _poly(ctx, torso, cloth)
    _overlay(ctx, [(hip[0] + 6, hip[1] + 6), (hip[0] + 15, hip[1] + 6),
                   (sh[0] + 20, sh[1] - 2), (sh[0] + 5, sh[1] - 2)], 0.22)
    _highlight(ctx, [(sh[0] - 16, sh[1] + 2), (sh[0] - 4, sh[1] + 2),
                     (hip[0] - 6, hip[1] + 4), (hip[0] - 14, hip[1] + 4)], 0.12)
    # viền sáng trên vai trái (nguồn trên-trái)
    _highlight(ctx, [(sh[0] - 20, sh[1] - 1), (sh[0] - 8, sh[1] - 4),
                     (sh[0] - 8, sh[1] + 1), (sh[0] - 20, sh[1] + 4)], 0.20)
    # vest đen phía trước
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 13 * nrm[0] - 3 * nrm[1], mid[1] - 13 * nrm[1] + 3 * nrm[0]),
            (mid[0] + 13 * nrm[0] - 3 * nrm[1], mid[1] + 13 * nrm[1] + 3 * nrm[0]),
            (sh[0] + 15 * nrm[0], sh[1] + 15 * nrm[1]), (sh[0] - 13 * nrm[0], sh[1] - 13 * nrm[1])]
    _poly(ctx, vest, armor, lw=1.5)
    _seg(ctx, (hip[0] - 15 * nrm[0], hip[1] - 2), (hip[0] + 15 * nrm[0], hip[1] - 2), 4, trim, outline=False)

    _leg(ctx, hip, p["legF"], PANTS)

    # cổ và đầu (đầu to hơn để đọc mặt; bóng đầu đổ xuống vai bên phải)
    _seg(ctx, sh, head, 10, shade(skin, 0.8))
    _circle(ctx, head[0], head[1], HEAD_R_FULL, skin)
    _overlay(ctx, [(head[0] + 4, head[1] + 2), (head[0] + HEAD_R_FULL, head[1] - 2),
                   (head[0] + HEAD_R_FULL, head[1] + 8), (head[0] + 4, head[1] + 9)], 0.22)
    _highlight(ctx, [(head[0] - 8, head[1] - 4), (head[0] - 1, head[1] - 9),
                     (head[0] - 1, head[1] - 2), (head[0] - 7, head[1] + 2)], 0.14)
    _wrap(ctx, head[0], head[1], HEAD_R_FULL, 1.0, cloth)
    # khuôn mặt phóng đặc trưng để đọc được ở cỡ nhỏ
    _face(ctx, head[0], head[1], FULL_FACE_K, expr, mouth, True)

    # tay gần
    _arm(ctx, sh, p["armF"], cloth, skin)
    ctx.restore()
