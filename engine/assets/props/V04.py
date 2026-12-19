# -*- coding: utf-8 -*-
"""Prop V04 - Nỏ Việt (crossbow) theo phong cách cắt giấy 2D, vẽ bằng cairo.

Gốc (0,0) = điểm chạm đất dưới báng nỏ. Nỏ nằm ngang, đầu mũi hướng sang phải.
Đơn vị: 100 = 1,8 m. anim: idle | reload (lên dây, nạp tên) | fire (bắn).
state: normal | burning | broken.
Ánh sáng: nguồn chính từ trên-trái; bóng đổ và mặt tối nằm về phía phải-dưới."""
import math
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix, OUTLINE

META = {"id": "V04", "ten": "Nỏ Việt", "length_m": 0.8, "kind": "prop"}

TAU = math.tau
WOOD = (0.50, 0.32, 0.17)
WOOD_LT = (0.70, 0.50, 0.30)
WOOD_DK = (0.27, 0.15, 0.08)
IRON = (0.42, 0.40, 0.38)
SHADOW = (0.10, 0.07, 0.05)
STRING = (0.96, 0.93, 0.84)
BOLT_WOOD = (0.88, 0.78, 0.58)

# báng nỏ, đáy tại y = 0; trục tên đi theo rãnh trên mặt báng
STOCK = [(0, -4), (0, -12), (10, -13.5), (22, -12.5), (34, -10), (46, -7.5),
         (49, -4.5), (43, 0), (12, 0), (3, 0)]
LIT = [(0, -12), (10, -13.5), (22, -12.5), (34, -10), (46, -7.5),
       (46, -6.4), (34, -8.9), (22, -11.2), (10, -12.1), (0, -10.6)]
DARK = [(49, -4.5), (43, 0), (12, 0), (3, 0), (3, -1.5), (12, -1.3),
        (43, -1.6), (47.5, -3.6)]
GROOVE = ((8, -11.2), (45, -7.0))


def _ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ellipse(ctx, cx, cy, rx, ry, rgb, a):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1.0, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    ctx.fill()


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)


def _stroke(ctx, pts, w, rgb, outline=True):
    """Nét liền bo tròn, có viền nâu sẫm tùy chọn."""
    ctx.set_line_cap(1)
    ctx.set_line_join(1)
    if outline:
        _path(ctx, pts)
        ctx.set_line_width(w + 2.2)
        _c(ctx, OUTLINE)
        ctx.stroke()
    _path(ctx, pts)
    ctx.set_line_width(w)
    _c(ctx, rgb)
    ctx.stroke()


def _pose(anim, ph):
    """Trạng thái cơ học của nỏ tại khung hình ph."""
    p = {"d": 0.0, "bolt": True, "fly": None, "dust": 0.0}
    if anim == "reload":
        p["d"] = _ease(ph / 0.8)            # kéo dây về phía báng
        p["bolt"] = ph >= 0.8               # nạp tên sau khi lên dây
    elif anim == "fire":
        if ph < 0.12:
            p["d"] = 1.0                    # giữ dây căng
        else:
            r = _ease((ph - 0.12) / 0.15)   # dây bật ra phía trước
            p["d"] = 1.0 - r
            p["bolt"] = False
            fl = (ph - 0.12) / 0.5
            if fl < 1.0:
                p["fly"] = fl
            if ph < 0.32:
                p["dust"] = 1.0 - (ph - 0.12) / 0.2
    else:
        p["d"] = 0.0
    p["bend"] = p["d"]
    return p


def _limb_pts(bend, broken):
    """Nhánh cung: đường cong bậc hai từ đầu trên T tới chân B."""
    T = (30, -27) if broken else (26 - 8 * bend, -35)
    B = (26 - 8 * bend, -12)
    C = (50 - 6 * bend, -23)
    pts = []
    for i in range(13):
        t = i / 12.0
        a, b, c = (1 - t) ** 2, 2 * (1 - t) * t, t * t
        pts.append((a * T[0] + b * C[0] + c * B[0], a * T[1] + b * C[1] + c * B[1]))
    return T, B, pts


def _bolt(ctx, cloth, dx, dy, burnt):
    shaft = (0.25, 0.18, 0.10) if burnt else BOLT_WOOD
    tip_rgb = (0.22, 0.22, 0.22) if burnt else IRON
    ctx.save()
    ctx.translate(dx, dy)
    _seg(ctx, (9, -11.2), (38, -8.6), 2.2, shaft, outline=False)
    _poly(ctx, [(9, -11.2), (13.5, -13.6), (14.2, -11.2), (13.5, -9.0)], cloth, lw=1.0)
    _poly(ctx, [(37, -9.9), (45.5, -8.2), (37, -6.6)], tip_rgb, lw=1.0)
    _seg(ctx, (42, -8.2), (45, -8.2), 1.0, (0.85, 0.85, 0.85), outline=False)
    ctx.restore()


def _flames(ctx, ph):
    for i in range(6):
        x = 8 + i * 7
        r = 3.5 + 2.5 * abs(math.sin(TAU * ph * 2 + i * 1.7))
        y = -15 - (i % 2) * 3 - 2 * math.sin(TAU * ph * 3 + i)
        _circle(ctx, x, y, r, (1.0, 0.45 + 0.2 * (i % 2), 0.1), outline=False)
        _circle(ctx, x, y + 1.5, r * 0.55, (1.0, 0.88, 0.35), outline=False)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    cloth = hex2rgb(kit.get("mau_co", "#B71C1C"))
    gold = hex2rgb(kit.get("mau_vien", "#FFC107"))
    bronze = mix(IRON, gold, 0.4)
    broken = state == "broken"
    burning = state == "burning"
    burnt = burning or broken
    p = _pose(anim, ph)
    d, bend = p["d"], p["bend"]

    ctx.save()

    # 1. bóng: tiếp xúc đất (đậm) + bóng đổ về phải-dưới (đèn trên-trái)
    _ellipse(ctx, 22, 0.6, 26, 2.4, SHADOW, 0.45)
    _ellipse(ctx, 36, 0.9, 30, 2.0, SHADOW, 0.22)
    if burning:
        _ellipse(ctx, 25, -8, 34, 16, (1.0, 0.5, 0.1), 0.22)

    # 2. chốt cò và hộp cò (phía dưới báng, đổ bóng về phải)
    _poly(ctx, [(14, 0), (23, 0), (22, 4.5), (15, 4.5)], WOOD_DK, lw=1.0)
    _seg(ctx, (18, 1.5), (21, 6.0), 1.6, bronze)
    _poly(ctx, [(16.5, 5.0), (22.5, 5.0), (22.5, 6.6), (16.5, 6.6)], bronze, lw=1.0)

    # 3. cung phía xa (tối hơn, lệch về phải vì nằm sau)
    T, B, arc = _limb_pts(bend, broken)
    far = [(x + 2.0, y) for (x, y) in arc]
    _stroke(ctx, far, 4.0, shade(WOOD, 0.75), outline=True)

    # 4. báng gỗ: mặt sáng trên, mặt tối dưới, rãnh tên
    _poly(ctx, STOCK, WOOD)
    _poly(ctx, LIT, WOOD_LT, outline=False)
    _poly(ctx, DARK, shade(WOOD, 0.6), outline=False)
    _seg(ctx, GROOVE[0], GROOVE[1], 1.1, WOOD_DK, outline=False)
    _poly(ctx, [(0, -12), (3.5, -12.4), (3.5, -4.2), (0, -4)], bronze, lw=1.2)  # bịt đầu báng
    _poly(ctx, [(30, -12.6), (33.5, -11.8), (33.5, -1.2), (30, -0.8)], cloth, lw=1.2)  # dải vải quấn
    _ellipse(ctx, 27, -9.2, 4.5, 1.6, SHADOW, 0.35)  # bóng chân cung đổ lên báng
    if broken:
        _seg(ctx, (18, -12), (22, -1), 1.2, WOOD_DK, outline=False)  # vết nứt

    # 5. cung chính (sáng hơn) + đai đồng ở chân cung
    _stroke(ctx, arc, 5.0, WOOD_LT, outline=True)
    _stroke(ctx, arc[1:7], 1.1, mix(WOOD_LT, (1, 1, 0.9), 0.5), outline=False)
    _stroke(ctx, arc[-6:], 1.6, shade(WOOD_LT, 0.8), outline=False)
    _poly(ctx, [(B[0] - 3, B[1] - 2.2), (B[0] + 3, B[1] - 2.2), (B[0] + 3, B[1] + 1.2),
                (B[0] - 3, B[1] + 1.2)], bronze, lw=1.0)
    _circle(ctx, T[0], T[1], 2.6, gold, lw=1.0)

    # 6. rãnh tên + tên đã nạp
    if p["bolt"] and not broken:
        _bolt(ctx, cloth, 0.0, 0.0, burnt)

    # 7. dây nỏ (chùng khi gãy)
    if broken:
        V = (20, -15)
    else:
        V = (24 - 12 * d, -22 + 4 * d)
    _stroke(ctx, [T, V, B], 1.4, STRING, outline=False)
    _circle(ctx, V[0], V[1], 1.5, bronze, lw=0.8)  # móc giữ dây

    # 8. tên đang bay (bóng rơi nhẹ về phải-dưới)
    if p["fly"] is not None:
        fl = p["fly"]
        _ellipse(ctx, 50 + fl * 160, 0.6, 6, 1.2, SHADOW, 0.25)
        _bolt(ctx, cloth, 40 + fl * 160, -2 * fl * fl, burnt)

    # 9. bụi khi bật dây
    if p["dust"] > 0:
        a = 0.35 * p["dust"]
        _ellipse(ctx, 6, -1.2, 6 + 6 * (1 - p["dust"]), 2.2, (0.85, 0.80, 0.70), a)

    # 10. lửa khi cháy
    if burning:
        _flames(ctx, ph)

    ctx.restore()
