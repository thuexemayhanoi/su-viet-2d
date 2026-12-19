# -*- coding: utf-8 -*-
"""CV12 - Quạ chiến trường (bird_crow), cutout 2D vẽ bằng cairo.
Gốc tọa độ = điểm chạm đất, mặt quay sang phải. 100 đơn vị = 1,8 m.
Nguồn sáng chính ở trên-trái: mảng sáng lệch trái-trên, mảng tối lệch phải-dưới,
viền sáng (rim) ở cạnh trên-trái, bóng đổ lệch về phải và đậm ở tiếp xúc.
Quạ không mang trang phục nên kit chỉ được nhận để giữ đúng giao diện chung."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

TAU = math.tau
META = {"id": "CV12", "ten": "Quạ chiến trường", "height_m": 0.5}

BLACK = (0.12, 0.11, 0.13)
SHEEN = (0.27, 0.26, 0.40)     # ánh xanh tím trên lông đen
RIM = (0.74, 0.72, 0.90)       # viền sáng từ nguồn trên-trái
BEAK = (0.32, 0.28, 0.20)
LEG = (0.38, 0.29, 0.20)
TOE = (0.22, 0.18, 0.14)
EYE = (0.95, 0.80, 0.25)
SCALE = 0.8                    # quạ cao khoảng 0,5 m
BODY_C = (-2.0, -19.0)         # tâm thân: điểm xoay tilt/rot


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _cr_path(ctx, pts, dx=0.0, dy=0.0):
    """Đường cong khép kín Catmull-Rom qua các điểm (liền mạch, không góc gãy)."""
    n = len(pts)
    P = [(x + dx, y + dy) for x, y in pts]
    ctx.move_to(*P[0])
    for i in range(n):
        p0, p1, p2, p3 = P[(i - 1) % n], P[i], P[(i + 1) % n], P[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        ctx.curve_to(c1[0], c1[1], c2[0], c2[1], p2[0], p2[1])
    ctx.close_path()


def _lit(ctx, pts, base, lw=1.4):
    """Mảng cắt giấy: bóng tối lệch phải-dưới, mảng sáng lệch trái-trên, rim trên-trái, viền nâu."""
    _cr_path(ctx, pts, 1.0, 1.1)
    _c(ctx, shade(base, 0.5)); ctx.fill()
    _cr_path(ctx, pts, -0.6, -0.7)
    _c(ctx, base); ctx.fill()
    _cr_path(ctx, pts, -0.3, -0.4)
    ctx.set_line_width(0.9); _c(ctx, RIM, 0.55); ctx.stroke()
    _cr_path(ctx, pts)
    ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _feather(ctx, root, ang, L, w, col, lw=1.2):
    """Một lông bay: thân mảnh, đầu nhọn, u = hướng theo góc ang (độ, 180 = về phía sau)."""
    a = math.radians(ang)
    u = (math.cos(a), math.sin(a))
    n = (-u[1], u[0])

    def P(t, o):
        return (root[0] + u[0] * L * t + n[0] * o, root[1] + u[1] * L * t + n[1] * o)

    pts = [P(0.0, w * 0.5), P(0.4, w * 0.85), P(0.8, w * 0.55), P(1.0, 0.0),
           P(0.78, -w * 0.6), P(0.35, -w * 0.9), P(0.0, -w * 0.5)]
    _lit(ctx, pts, col, lw)


def _wing(ctx, root, wing_deg, flap):
    """Cánh: 6 lông bay xòe quạt, lông phủ sáng hơn ở vai, vệt sheen theo dải lông."""
    for i in range(6):
        k = i - 2.5
        ang = wing_deg + k * 7.0
        L = 36.0 - abs(k) * 3.0
        col = BLACK if i % 2 else mix(BLACK, SHEEN, 0.22)
        _feather(ctx, (root[0] + i * 0.25, root[1] + i * 0.2), ang, L, 6.5 - abs(k) * 0.4, col)
    # lông phủ (covert) phía trên gốc cánh
    cov_pts = []
    for t in (0.0, 0.35, 0.7):
        a = math.radians(wing_deg)
        u = (math.cos(a), math.sin(a)); n = (-u[1], u[0])
        cov_pts.append((root[0] + u[0] * 20 * t + n[0] * 5.5, root[1] + u[1] * 20 * t + n[1] * 5.5))
    for t in (0.0, 0.35, 0.7):
        a = math.radians(wing_deg)
        u = (math.cos(a), math.sin(a)); n = (-u[1], u[0])
        cov_pts.append((root[0] + u[0] * 20 * t - n[0] * 3.0, root[1] + u[1] * 20 * t - n[1] * 3.0))
    _lit(ctx, cov_pts, mix(BLACK, SHEEN, 0.45), 1.0)
    a = math.radians(wing_deg)
    u = (math.cos(a), math.sin(a)); n = (-u[1], u[0])
    s0 = (root[0] + u[0] * 2 + n[0] * 4.0, root[1] + u[1] * 2 + n[1] * 4.0)
    s1 = (root[0] + u[0] * 22 + n[0] * 4.0, root[1] + u[1] * 22 + n[1] * 4.0)
    _seg(ctx, s0, s1, 0.9, RIM, outline=False)


def _leg(ctx, hip, foot, col):
    """Đùi, ống chân gập ngược kiểu chim, ba ngón trước và một ngón sau."""
    knee = ((hip[0] + foot[0]) / 2 - 1.5, (hip[1] + foot[1]) / 2 - 0.8)
    _seg(ctx, hip, knee, 3.0, col)
    _seg(ctx, knee, foot, 2.3, col)
    fx, fy = foot
    for dx, dy in ((5.5, 0.8), (4.0, 1.5), (-2.8, 1.0), (1.5, -0.4)):
        _seg(ctx, (fx, fy - 0.3), (fx + dx, fy + dy), 1.4, TOE, outline=False)


def _legs(anim, ph):
    """[(hông, bàn chân) xa, (hông, bàn chân) gần]; mặt đất ở y=0."""
    hipF, hipN = (-4.0, -14.0), (1.0, -14.0)
    if anim in ("walk", "run"):
        amp = 6.0 if anim == "walk" else 11.0
        lift = 4.0 if anim == "walk" else 10.0
        out = []
        for hip, off in ((hipF, 0.5), (hipN, 0.0)):
            a = math.sin(TAU * ph + off * TAU)
            c = math.cos(TAU * ph + off * TAU)
            out.append((hip, (hip[0] + 2.0 + amp * a, -lift * max(0.0, c))))
        return out
    if anim == "attack":
        return [(hipF, (-8.0, 0.0)), (hipN, (5.0, 0.0))]
    if anim == "idle":
        s = math.sin(TAU * ph)
        return [(hipF, (-1.5, 0.0)), (hipN, (2.0 + 0.3 * s, 0.0))]
    if anim == "die":
        t = min(1.0, ph)
        return [(hipF, (-3.0 - 7.0 * t, -2.0 * t)), (hipN, (2.0 - 4.0 * t, -1.0 * t))]
    return [(hipF, (-10.0, -1.0)), (hipN, (-2.0, -1.0))]  # dead: chân duỗi


def _pose(anim, ph):
    s = math.sin(TAU * ph)
    p = dict(hop=0.0, tilt=-16.0, head=(0.0, 0.0), beak=0.0, wing=165.0,
             tail=0.0, dx=0.0, rot=0.0, eyes=1.0, breathe=0.0)
    if anim == "idle":
        peck = math.sin(math.pi * (ph - 0.6) / 0.25) if 0.6 < ph < 0.85 else 0.0
        p["head"] = (4.0 * peck, 10.0 * peck + 0.8 * s)
        p["tilt"] = -16.0 + 14.0 * peck
        p["tail"] = 3.0 * math.sin(TAU * ph * 0.5)
        p["eyes"] = 0.0 if 0.12 < ph < 0.18 else 1.0
        p["wing"] = 165 + 3 * s
        p["breathe"] = 0.6 * s
    elif anim == "walk":
        p["hop"] = 1.4 * abs(math.sin(TAU * ph * 2))
        p["head"] = (2.5 * math.cos(TAU * ph * 2), -1.5 * abs(s))  # gật đầu kiểu chim bước
        p["tail"] = 2.5 * s
        p["wing"] = 168 + 10 * s
        p["dx"] = 0.8 * s
    elif anim == "run":
        p["hop"] = 5.0 * abs(s)
        p["head"] = (3.0, 2.0 * s)
        p["tilt"] = -24.0
        p["wing"] = 150 + 38 * s                       # vỗ cánh rõ theo nhịp chạy
        p["tail"] = -2.5
        p["dx"] = 1.5 * s
    elif anim == "attack":
        k = min(1.0, ph / 0.5)
        p["wing"] = 150 + 60 * math.sin(math.pi * k)   # giương rồi khép cánh
        lunge = 7.0 * math.sin(math.pi * (ph - 0.2) / 0.4) if 0.2 < ph < 0.6 else 0.0
        lunge = max(0.0, lunge)
        p["head"] = (lunge, -lunge * 0.4)
        p["beak"] = 1.0 if 0.25 < ph < 0.6 else 0.0
        p["tilt"] = -16.0 - lunge
        p["dx"] = 2.5 * lunge / 7.0
        p["tail"] = 6.0 * lunge / 7.0
    elif anim == "die":
        t = min(1.0, ph)
        p["rot"] = 88.0 * t
        p["wing"] = 165 + 70 * math.sin(TAU * ph * 3) * (1 - t) + 25 * t
        p["eyes"] = 1.0 if ph < 0.5 else 0.0
        p["tilt"] = -16.0 + 10.0 * t
    elif anim == "dead":
        p["rot"] = 88.0
        p["wing"] = 200 + 2.0 * s                      # cánh xòe trên đất, khẽ rung
        p["eyes"] = 0.0
        p["tilt"] = -6.0
    return p


def _body_pts(breathe):
    b = breathe
    return [(-17, -20), (-10, -30), (0, -35 + b), (9, -36 + b), (15, -29), (18, -19 + b),
            (13, -9), (0, -6), (-11, -9)]


def _shadow(ctx, hop):
    """Bóng đổ lệch về phải; mờ dần khi nhảy; tiếp xúc đậm dưới chân."""
    sc = max(0.4, 1.0 - hop / 8.0)
    ctx.save(); ctx.translate(6.0, 0.5); ctx.scale(24.0 * sc, 4.2 * sc); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, (0.05, 0.04, 0.03), 0.30 * sc); ctx.fill()
    ctx.save(); ctx.translate(1.0, 0.3); ctx.scale(11.0 * sc, 2.0 * sc); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, (0.03, 0.02, 0.02), 0.50 * sc); ctx.fill()


def draw(ctx, kit, anim="walk", ph=0.0, rider=None):
    """Gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
    anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
    rider: hàm vẽ người cưỡi hoặc None (gọi rider(ctx) tại chỗ ngồi trên lưng)."""
    ph = ph % 1.0
    p = _pose(anim, ph)
    ctx.save()
    ctx.scale(SCALE, SCALE)

    _shadow(ctx, p["hop"])

    ctx.translate(p["dx"], -p["hop"] + 0.0)
    k = p["rot"] / 88.0
    ctx.translate(BODY_C[0], BODY_C[1] + 13.0 * k)
    ctx.rotate(math.radians(p["rot"]))
    ctx.translate(-BODY_C[0], -BODY_C[1])

    # chân: xa tối hơn, gần sáng hơn; vẽ trước thân để thân che khớp
    legs = _legs(anim, ph)
    _leg(ctx, legs[0][0], legs[0][1], shade(LEG, 0.7))
    _leg(ctx, legs[1][0], legs[1][1], LEG)

    ctx.save()
    ctx.translate(BODY_C[0], BODY_C[1])
    ctx.rotate(math.radians(p["tilt"]))
    ctx.translate(-BODY_C[0], -BODY_C[1])

    # đuôi: ba lông dài, sáng-tối theo nguồn trên-trái
    tl = p["tail"]
    for ang, col in ((152 + tl, BLACK), (162 + tl, mix(BLACK, SHEEN, 0.2)), (172 + tl, BLACK)):
        _feather(ctx, (-12.0, -16.0), ang, 24.0, 4.5, col)

    # thân liền mạch với cổ và đầu
    _lit(ctx, _body_pts(p["breathe"]), BLACK)
    # mảng ngực sáng hơn (bụng) đặt ở phía trước-dưới, cùng hướng sáng
    _lit(ctx, [(4, -15), (11, -18), (14, -13), (9, -8), (2, -9)], mix(BLACK, SHEEN, 0.25), 1.0)

    # cánh
    _wing(ctx, (1.5, -24.0), p["wing"], 0.0)

    # đầu
    hx = 13.0 + p["head"][0]
    hy = -33.0 + p["head"][1] + p["breathe"]
    head_pts = [(hx + 7.6 * math.cos(TAU * i / 9), hy + 7.2 * math.sin(TAU * i / 9)) for i in range(9)]
    _lit(ctx, head_pts, BLACK)

    # mỏ: nửa trên cố định, nửa dưới mở khi tấn công
    b = p["beak"]
    bx = hx + 6.5
    _lit(ctx, [(bx - 1, hy - 3.0), (bx + 6, hy - 2.2), (bx + 12.5, hy + 0.4), (bx + 5, hy + 0.8), (bx - 1, hy + 1.2)],
         BEAK, 1.1)
    _lit(ctx, [(bx - 1, hy + 0.8), (bx + 5, hy + 1.1 + 2.5 * b), (bx + 9.5, hy + 2.6 + 3.0 * b), (bx - 1, hy + 2.6)],
         shade(BEAK, 0.8), 1.0)

    # mắt: vàng, đồng tử, điểm sáng; nhắm khi chết hoặc chớp
    ex, ey = hx + 3.6, hy - 2.2
    if p["eyes"] > 0.5:
        _circle(ctx, ex, ey, 2.3, EYE, lw=0.9)
        _circle(ctx, ex + 0.5, ey + 0.2, 1.1, (0.05, 0.04, 0.03), outline=False)
        _circle(ctx, ex - 0.5, ey - 0.8, 0.45, (1.0, 0.97, 0.85), outline=False)
    else:
        _seg(ctx, (ex - 2.0, ey), (ex + 2.0, ey), 0.9, OUTLINE, outline=False)

    # chỗ ngồi của người cưỡi trên lưng quạ
    if rider is not None:
        ctx.save()
        ctx.translate(-4.0, -29.0)
        rider(ctx)
        ctx.restore()

    ctx.restore()  # hết nhóm thân trên
    ctx.restore()  # hết nhóm xoay/nhảy/thu nhỏ
