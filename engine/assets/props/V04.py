# -*- coding: utf-8 -*-
"""Prop V04 - Nỏ Việt (crossbow) theo phong cách cắt giấy 2D, vẽ bằng cairo.

Gốc (0,0) = điểm chạm đất dưới đế báng. Nỏ nằm ngang, đầu mũi hướng sang phải.
Đơn vị: 100 = 1,8 m. anim: idle | reload (lên dây, nạp tên) | fire (bắn).
state: normal | burning | broken.
Ánh sáng: nguồn chính từ trên-trái; mặt tối và bóng đổ nằm về phải-dưới."""
import math
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix, OUTLINE

META = {"id": "V04", "ten": "Nỏ Việt", "length_m": 0.8, "kind": "prop"}

TAU = math.tau
WOOD = (0.50, 0.32, 0.17)
WOOD_LT = (0.74, 0.54, 0.33)
WOOD_HI = (0.92, 0.77, 0.56)
WOOD_DK = (0.25, 0.14, 0.07)
IRON = (0.42, 0.40, 0.38)
IRON_HI = (0.82, 0.82, 0.84)
SHADOW = (0.08, 0.05, 0.03)
STRING = (0.98, 0.95, 0.88)
BOLT_WOOD = (0.90, 0.80, 0.60)
LIGHT = (-0.7, -0.7)                       # hướng ánh sáng (từ trên-trái)

# báng: thon về đầu cò (trái) và đầu mũi (phải); đáy tại y = 0
STOCK = [(0, -14), (8, -15), (20, -13.2), (34, -11.5), (48, -8.5), (53, -6.4),
         (50, -4.2), (40, -2.8), (20, -1.6), (6, 0), (0, -2)]
LIT_BAND = [(0, -14), (8, -15), (20, -13.2), (34, -11.5), (48, -8.5), (53, -6.4),
            (48, -7.4), (34, -9.2), (20, -11.0), (8, -12.8), (2, -12.2)]
DARK_BAND = [(53, -6.4), (50, -4.2), (40, -2.8), (20, -1.6), (6, 0), (0, -2),
             (3, -3.4), (20, -3.5), (40, -4.5), (49, -5.6)]


def _ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)


def _ellipse(ctx, cx, cy, rx, ry, rgb, a):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1.0, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    ctx.fill()


def _stroke(ctx, pts, w, rgb, outline=True):
    """Nét liền bo tròn, viền nâu sẫm tùy chọn."""
    ctx.set_line_cap(1)
    ctx.set_line_join(1)
    if outline:
        _path(ctx, pts)
        ctx.set_line_width(w + 2.0)
        _c(ctx, OUTLINE)
        ctx.stroke()
    _path(ctx, pts)
    ctx.set_line_width(w)
    _c(ctx, rgb)
    ctx.stroke()


def _pose(anim, ph):
    """d: độ kéo dây (1 = căng hết, sát báng); bolt: đã nạp tên; fly: tiến độ tên bay."""
    p = {"d": 0.0, "bolt": True, "fly": None, "dust": 0.0}
    if anim == "reload":
        p["d"] = _ease(ph / 0.8)
        p["bolt"] = ph >= 0.8
    elif anim == "fire":
        if ph < 0.12:
            p["d"] = 1.0
        else:
            r = _ease((ph - 0.12) / 0.15)
            p["d"] = 1.0 - r
            p["bolt"] = False
            fl = (ph - 0.12) / 0.5
            if fl < 1.0:
                p["fly"] = fl
            if ph < 0.32:
                p["dust"] = 1.0 - (ph - 0.12) / 0.2
    return p


def _groove_y(x):
    """Độ cao rãnh tên trên báng theo x."""
    return -12.0 + 0.1 * (x - 10)


def _limb_pts(bend, broken):
    """Nhánh cung: đường cong bậc hai từ đầu trên T qua C tới đầu dưới B (13 điểm).
    Cung kéo căng (bend=1) thì đầu cung cong về phía sau."""
    T = (38, -30) if broken else (34 - 4 * bend, -39)
    B = (34 - 4 * bend, -13)
    C = (52 - 8 * bend, -26)
    pts = []
    for i in range(13):
        t = i / 12.0
        a, b, c = (1 - t) ** 2, 2 * (1 - t) * t, t * t
        pts.append((a * T[0] + b * C[0] + c * B[0], a * T[1] + b * C[1] + c * B[1]))
    return T, B, pts


def _ribbon(ctx, arc, wmax, base, lit_rgb, dark_rgb, outline=True):
    """Nhánh cung dạng dải thon: giữa dày, hai đầu mỏng; cạnh hướng về ánh sáng sáng hơn."""
    n = len(arc)
    L, R, lt, dk = [], [], [], []
    for i, (x, y) in enumerate(arc):
        a = arc[max(0, i - 1)]
        b = arc[min(n - 1, i + 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        l = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / l, tx / l
        w = wmax * (0.35 + 0.65 * math.sin(math.pi * i / (n - 1)))
        P = (x + nx * w, y + ny * w)
        Q = (x - nx * w, y - ny * w)
        L.append(P)
        R.append(Q)
        if nx * LIGHT[0] + ny * LIGHT[1] >= 0:
            near, far_ = P, Q
        else:
            near, far_ = Q, P
        lt.append((x + (near[0] - x) * 0.55, y + (near[1] - y) * 0.55))
        dk.append((x + (far_[0] - x) * 0.55, y + (far_[1] - y) * 0.55))
    _path(ctx, L + R[::-1])
    ctx.close_path()
    _c(ctx, base)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(1.8)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()
    _stroke(ctx, lt, 1.5, lit_rgb, outline=False)
    _stroke(ctx, dk, 1.5, dark_rgb, outline=False)


def _cast_shadow(ctx, arc, alpha):
    """Bóng đổ chiếu xuống đất về phải: điểm càng cao càng lệch xa."""
    def proj(x, y):
        h = max(0.0, -y)
        return (x + 0.55 * h + 3.0, 0.5 + 0.04 * h)
    ctx.push_group()
    pts = [proj(x, y) for (x, y) in STOCK] + [proj(x, y) for (x, y) in arc[::-1]]
    _path(ctx, pts)
    ctx.close_path()
    _c(ctx, SHADOW)
    ctx.fill()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)


def _bolt(ctx, cloth, tail_x, burnt):
    """Tên nỏ nằm trên rãnh: lông đuôi màu cờ, thân gỗ, đầu sắt sáng."""
    shaft = (0.28, 0.20, 0.12) if burnt else BOLT_WOOD
    head = (0.20, 0.18, 0.17) if burnt else IRON_HI
    tx, ty = tail_x, _groove_y(tail_x)
    hx, hy = tail_x + 40, _groove_y(tail_x + 40)
    _seg(ctx, (tx, ty), (hx, hy), 2.2, shaft, outline=False)
    _poly(ctx, [(tx, ty), (tx - 5.5, ty - 3.6), (tx - 3.2, ty), (tx - 5.5, ty + 3.6)], cloth, lw=1.0)
    _poly(ctx, [(hx, hy - 2.6), (hx + 7, hy), (hx, hy + 2.6)], head, lw=1.0)


def _flames(ctx, ph):
    for i in range(6):
        x = 10 + i * 7
        r = 3.5 + 2.5 * abs(math.sin(TAU * ph * 2 + i * 1.7))
        y = -17 - (i % 2) * 3 - 2 * math.sin(TAU * ph * 3 + i)
        _circle(ctx, x, y, r, (1.0, 0.45 + 0.2 * (i % 2), 0.1), outline=False)
        _circle(ctx, x, y + 1.5, r * 0.55, (1.0, 0.88, 0.35), outline=False)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    cloth = hex2rgb(kit.get("mau_co", "#B71C1C"))
    gold = hex2rgb(kit.get("mau_vien", "#FFC107"))
    bronze = mix(IRON, gold, 0.45)
    broken = state == "broken"
    burning = state == "burning"
    burnt = burning or broken
    p = _pose(anim, ph)
    d = p["d"]
    bend = d
    T, B, arc = _limb_pts(bend, broken)
    # dây: kéo về phía đuôi báng khi lên dây; chùng khi gãy
    nock = (16 + 22 * (1 - d), -13.2)
    if broken:
        nock = (24, -6)

    ctx.save()

    # 1. bóng: tiếp xúc đất (đậm) + bóng chiếu về phải
    _ellipse(ctx, 26, 0.6, 30, 2.2, SHADOW, 0.45)
    _cast_shadow(ctx, arc, 0.42)
    if burning:
        _ellipse(ctx, 26, -9, 36, 16, (1.0, 0.5, 0.1), 0.22)

    # 2. bàn đạp (dưới đáy báng, phía trước) và cò (giữa đáy)
    _stroke(ctx, [(34, 0), (36, 5.5), (42, 5.5), (44, 0)], 1.6, bronze)
    _poly(ctx, [(16, 0), (24, 0), (23, 5), (17, 5)], WOOD_DK, lw=1.0)
    _poly(ctx, [(17.5, 4.2), (22.5, 4.2), (22.5, 5.8), (17.5, 5.8)], bronze, lw=1.0)
    _seg(ctx, (20, 2), (22, 6.4), 1.8, bronze)

    # 3. nhánh cung phía xa: tối hơn, lệch phải vì nằm sau
    far = [(x + 2.2, y) for (x, y) in arc]
    _ribbon(ctx, far, 2.2, shade(WOOD, 0.70), shade(WOOD_LT, 0.70), shade(WOOD, 0.45))

    # 4. báng gỗ: nền + dải sáng trên + dải tối dưới + rãnh tên
    _poly(ctx, STOCK, WOOD)
    _poly(ctx, LIT_BAND, WOOD_LT, outline=False)
    _poly(ctx, DARK_BAND, shade(WOOD, 0.55), outline=False)
    _stroke(ctx, [(4, -13.5), (20, -14.0), (44, -10.2)], 0.9, WOOD_HI, outline=False)
    _stroke(ctx, [(10, _groove_y(10)), (46, _groove_y(46))], 1.6, WOOD_DK, outline=False)
    _poly(ctx, [(0, -14.5), (3.5, -14.5), (3.5, -1.5), (0, -1.5)], bronze, lw=1.2)   # bịt đầu cò
    _poly(ctx, [(30, -12.8), (34, -12.0), (34, -1.2), (30, -1.2)], cloth, lw=1.2)     # dải vải quấn
    _poly(ctx, [(49, -8.9), (53, -6.4), (49, -4.2)], bronze, lw=1.0)                  # đầu mũi bịt đồng
    if broken:
        _stroke(ctx, [(24, -13.5), (27, -7.5), (25, -1)], 1.2, WOOD_DK, outline=False)  # vết nứt

    # 5. bóng nhánh cung đổ xuống báng (ánh sáng trên-trái nên lệch phải-dưới)
    shadow_on_stock = [(x + 2.0, y + 1.8) for (x, y) in arc[3:-2]]
    _stroke(ctx, shadow_on_stock, 2.4, shade(WOOD, 0.40), outline=False)

    # 6. tên đã nạp (nằm trên rãnh, bên trong ngay phía sau dây)
    if p["bolt"] and not broken:
        _bolt(ctx, cloth, nock[0] - 6, burnt)

    # 7. nhánh cung chính: bệ giữa (riser) + dải cung + đai đồng và cuộn đầu
    _ribbon(ctx, arc, 2.8, WOOD_LT, WOOD_HI, shade(WOOD, 0.62))
    _poly(ctx, [(B[0] - 4.0, B[1] - 2.8), (B[0] + 4.0, B[1] - 2.8),
                (B[0] + 4.0, B[1] + 1.8), (B[0] - 4.0, B[1] + 1.8)], bronze, lw=1.0)   # đai chân cung
    _poly(ctx, [(B[0] - 5.0, B[1] - 14.0), (B[0] + 2.0, B[1] - 14.0),
                (B[0] + 2.0, B[1] - 11.0), (B[0] - 5.0, B[1] - 11.0)], cloth, lw=1.0)  # quấn vải ở bệ
    _circle(ctx, T[0], T[1], 2.6, gold, lw=1.0)                                          # đầu cung

    # 8. dây nỏ: T -> nock -> B; cung cấp viền sáng để đọc được ở cỡ nhỏ
    _stroke(ctx, [T, nock, B], 1.8, STRING, outline=True)
    _circle(ctx, nock[0], nock[1], 1.9, bronze, lw=0.9)    # móc giữ dây
    _seg(ctx, (nock[0] - 0.3, nock[1] - 2.2), (nock[0] + 0.3, nock[1] + 2.2), 1.6,
         (0.80, 0.72, 0.55), outline=False)

    # 9. tên đang bay: bóng rơi nhẹ về phải-dưới
    if p["fly"] is not None:
        fl = p["fly"]
        dx = 50 + fl * 170
        dy = -18 * 4 * fl * (1 - fl)
        _ellipse(ctx, dx + 2, 0.6, 7, 1.3, SHADOW, 0.30)
        ctx.save()
        ctx.translate(dx - 40, dy)
        _bolt(ctx, cloth, 0.0 + 0.0, burnt)
        ctx.restore()

    # 10. bụi khi bật dây
    if p["dust"] > 0:
        a = 0.35 * p["dust"]
        _ellipse(ctx, 8, -1.2, 6 + 6 * (1 - p["dust"]), 2.2, (0.85, 0.80, 0.70), a)

    # 11. lửa khi cháy
    if burning:
        _flames(ctx, ph)

    ctx.restore()
