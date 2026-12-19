# -*- coding: utf-8 -*-
"""V03 - Nỏ liên châu (prop vũ khí tầm xa, thế kỷ 3–2 TCN, phe Âu Lạc).
Vẽ bằng cairo theo kiểu cắt giấy 2D. Gốc = điểm cầm tay (giữa thân nỏ).
Hướng sang phải; 100 đơn vị = 1,8 m. Ánh sáng chính từ trên-trái.
Chỉ dùng math và cairo; không đọc file, không mạng, không random toàn cục."""
import math
from engine.rig import _poly, _circle, hex2rgb, shade, mix, OUTLINE

META = {"id": "V03", "ten": "Nỏ liên châu", "length_m": 0.9, "kind": "weapon"}

TAU = math.tau
WOOD = (0.50, 0.33, 0.18)
WOOD_HI = (0.70, 0.52, 0.34)
WOOD_DK = (0.30, 0.19, 0.10)
WOOD_SH = (0.20, 0.12, 0.06)
IRON = (0.74, 0.74, 0.77)
IRON_HI = (0.93, 0.93, 0.96)
SHAFT = (0.84, 0.78, 0.60)
STRING = (0.93, 0.91, 0.84)
FLAME_OUT = (1.0, 0.50, 0.10)
FLAME_IN = (1.0, 0.92, 0.45)
BLACK = (0.0, 0.0, 0.0)
ROWS = (-21.0, -17.0, -13.0, -9.0)     # độ cao mũi tên; ba mũi đầu lộ trên nắp hộp
FAN = (-9.0, -3.0, 3.0, 9.0)           # góc quạt khi bắn loạt (độ)
FIRE_LEN = 200.0                       # quãng bay tối đa của mũi tên
GROUND_Y = 21.5                        # điểm tiếp xúc đất thấp nhất


def _clamp(x, lo=0.0, hi=1.0):
    return lo if x < lo else (hi if x > hi else x)


def _col(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _stroke(ctx, pts, w, rgb, outline=True, a=1.0, lw=1.8):
    """Nét gấp khúc tròn đầu, viền đậm đồng nhất."""
    def trace():
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
    ctx.set_line_join(1)
    ctx.set_line_cap(1)
    if outline:
        trace()
        _col(ctx, OUTLINE, a)
        ctx.set_line_width(w + 2 * lw)
        ctx.stroke()
    trace()
    _col(ctx, rgb, a)
    ctx.set_line_width(w)
    ctx.stroke()


def _tri(ctx, pts, rgb, a=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _col(ctx, rgb, a)
    ctx.fill()


def _bez(p0, c, p1, n=12):
    """Các điểm trên đường bậc hai Bezier từ p0 qua c tới p1."""
    out = []
    for i in range(n):
        t = i / (n - 1)
        u = 1.0 - t
        out.append((u * u * p0[0] + 2 * u * t * c[0] + t * t * p1[0],
                    u * u * p0[1] + 2 * u * t * c[1] + t * t * p1[1]))
    return out


def _ribbon(ctx, pts, w0, w1, rgb, lw=1.8):
    """Dải thon dọc theo đường pts: rộng w0 ở đầu, w1 ở cuối."""
    n = len(pts)
    left, right = [], []
    for i, p in enumerate(pts):
        a = pts[max(0, i - 1)]
        b = pts[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / d, dx / d
        w = (w0 + (w1 - w0) * (i / (n - 1))) / 2.0
        left.append((p[0] + nx * w, p[1] + ny * w))
        right.append((p[0] - nx * w, p[1] - ny * w))
    _poly(ctx, left + right[::-1], rgb, lw=lw)


def _arrow_static(ctx, y, armor_alpha=1.0):
    """Mũi tên nằm trong hộp: đuôi lông đỏ phía sau, mũi sắt phía trước."""
    _stroke(ctx, [(-14.0, y), (23.0, y)], 1.3, SHAFT, outline=True, a=armor_alpha, lw=1.0)
    # lông chim: ba sợi mảnh xòe ra từ đuôi
    _tri(ctx, [(-14.5, y), (-10.0, y - 2.6), (-10.0, y + 2.6)], (0.85, 0.22, 0.18), armor_alpha)
    _tri(ctx, [(-14.5, y), (-11.5, y - 2.2), (-13.6, y - 0.4)], (0.62, 0.12, 0.10), armor_alpha)
    _tri(ctx, [(-14.5, y), (-11.5, y + 2.2), (-13.6, y + 0.4)], (0.62, 0.12, 0.10), armor_alpha)
    _stroke(ctx, [(-12.0, y - 0.6), (-10.4, y - 0.6)], 0.5, (1.0, 0.8, 0.7), outline=False, a=armor_alpha * 0.6)
    _tri(ctx, [(22.0, y - 2.2), (27.5, y), (22.0, y + 2.2)], IRON_HI, armor_alpha)


def _arrow_flying(ctx, x, y, dx, dy, a, burning, t):
    """Mũi tên đang bay: thân, đầu sắt, vệt mờ phía sau, lửa nếu cháy."""
    tail = (x - dx * 16.0, y - dy * 16.0)
    _stroke(ctx, [tail, (x, y)], 1.3, SHAFT, outline=True, a=a, lw=1.0)
    nx, ny = -dy * 2.4, dx * 2.4
    bx, by = x - dx * 4.5, y - dy * 4.5
    _tri(ctx, [(x, y), (bx + nx, by + ny), (bx - nx, by - ny)], IRON, a)
    _stroke(ctx, [(x - dx * 40.0, y - dy * 40.0), tail], 0.7, (1.0, 1.0, 1.0),
            outline=False, a=a * 0.30)
    if burning:
        f = 0.5 + 0.5 * math.sin(TAU * (t * 4.0))
        _circle(ctx, tail[0], tail[1], 3.0 + 2.0 * f, FLAME_OUT, outline=False)


def _limb(ctx, pts, rgb, dark, hi, w0, w1):
    """Cánh nỏ: thân thon, vệt sáng phía trên-trái (đón sáng), vệt tối phía dưới-phải."""
    _ribbon(ctx, pts, w0, w1, rgb, lw=1.8)
    lit = [(x - 0.5, y - 0.9) for (x, y) in pts[1:-1]]
    _stroke(ctx, lit, 1.2, hi, outline=False, a=0.95)
    shd = [(x + 0.6, y + 1.0) for (x, y) in pts[1:-1]]
    _stroke(ctx, shd, 1.2, dark, outline=False, a=0.85)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    ph = ph % 1.0
    bronze = hex2rgb(kit.get("mau_vien", "#FFC107"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    red = hex2rgb(kit.get("mau_co", "#B71C1C"))
    burning = state == "burning"
    broken = state == "broken"
    bronze_hi = mix(bronze, (1.0, 1.0, 1.0), 0.35)
    bronze_dk = shade(bronze, 0.6)

    # ---- tư thế theo animation
    ang = {"aim": -10.0, "fire": -6.0, "reload": -3.0}.get(anim, 0.0)
    if anim == "reload":
        nock = 25.0 - 10.0 * min(1.0, ph / 0.7)
    elif anim == "fire":
        if ph < 0.12:
            nock = 15.0
        elif ph < 0.22:
            nock = 15.0 + 10.0 * (ph - 0.12) / 0.10
        else:
            nock = 25.0
    else:
        nock = 15.0
    recoil = 0.0
    if anim == "fire" and ph >= 0.12:
        recoil = max(0.0, 1.0 - (ph - 0.12) / 0.15)

    # ---- hình học cánh nỏ (tính trước để dùng cho bóng hắt)
    upper = ([(24.0, -3.0), (38.0, -14.0), (27.0, -23.0)] if not broken
             else [(24.0, -3.0), (36.0, -12.0), (30.0, -15.0)])
    lower = [(24.0, 2.0), (38.0, 10.0), (27.0, 18.0)]
    lower_pts = _bez(lower[0], lower[1], lower[2])
    upper_pts = _bez(upper[0], upper[1], upper[-1]) if not broken else _bez(upper[0], upper[1], upper[-1], 8)
    stock = [(-17.0, -5.0), (-6.0, -5.0), (24.0, -4.0), (25.0, 1.0),
             (20.0, 4.0), (-2.0, 4.0), (-12.0, 7.0), (-17.0, 6.0)]
    box = [(-8.0, -12.0), (18.0, -12.0), (18.0, -5.0), (-8.0, -5.0)]

    ctx.save()
    ctx.rotate(math.radians(ang))
    ctx.translate(-3.0 * recoil, 0.0)

    # ---- bóng đất: lớp mềm rộng, bóng tiếp xúc đậm (nguồn sáng trên-trái nên bóng lệch phải)
    ctx.save()
    ctx.translate(7.0, GROUND_Y + 2.0)
    ctx.scale(1.0, 0.16)
    ctx.arc(0, 0, 30.0, 0, TAU)
    _col(ctx, BLACK, 0.13)
    ctx.fill()
    ctx.restore()
    ctx.save()
    ctx.translate(3.0, GROUND_Y)
    ctx.scale(1.0, 0.09)
    ctx.arc(0, 0, 16.0, 0, TAU)
    _col(ctx, BLACK, 0.30)
    ctx.fill()
    ctx.restore()

    # ---- bóng hắt của thân, hộp và cánh nỏ lên mặt đất (dẹt, lệch phải)
    ctx.save()
    ctx.translate(9.0, GROUND_Y - 1.0)
    ctx.scale(1.0, 0.22)
    _tri(ctx, stock, BLACK, 0.16)
    _tri(ctx, box, BLACK, 0.12)
    _stroke(ctx, lower_pts, 3.0, BLACK, outline=False, a=0.14)
    _stroke(ctx, upper_pts, 3.0, BLACK, outline=False, a=0.16)
    ctx.restore()

    # ---- mũi tên trong hộp (phía sau nắp hộp, ba mũi đầu lộ ra)
    for y in ROWS:
        _arrow_static(ctx, y)

    # ---- cánh nỏ phía xa (tối hơn, nằm sau thân)
    _limb(ctx, lower_pts, WOOD_DK, WOOD_SH, WOOD, 4.2, 2.2)
    _circle(ctx, lower[-1][0], lower[-1][1], 2.0, bronze_dk, lw=1.2)

    # ---- hộp tên liên châu (nắp thấp, da kit, viền đồng)
    _poly(ctx, box, armor, lw=1.8)
    _stroke(ctx, [(-6.0, -10.8), (16.0, -10.8)], 1.1, mix(armor, (1.0, 1.0, 1.0), 0.28), outline=False)
    _stroke(ctx, [(-6.0, -6.4), (16.0, -6.4)], 1.5, shade(armor, 0.55), outline=False)
    # bóng tiếp xúc dưới mép hộp (ambient occlusion)
    _stroke(ctx, [(-7.0, -4.2), (17.0, -4.2)], 1.0, BLACK, outline=False, a=0.35)
    for bx in (-2.0, 9.0):
        _stroke(ctx, [(bx, -12.0), (bx, -5.0)], 1.2, bronze, outline=False)
    # đinh tán đồng
    for rx, ry in ((-6.5, -11.0), (-6.5, -6.0), (15.0, -11.0), (15.0, -6.0)):
        _circle(ctx, rx, ry, 0.9, bronze_hi, outline=False)
    _poly(ctx, [(16.0, -13.5), (19.5, -13.5), (19.5, -3.5), (16.0, -3.5)], bronze, lw=1.2)
    _stroke(ctx, [(17.0, -12.5), (17.0, -4.5)], 0.8, bronze_hi, outline=False)

    if burning:
        for i, y in enumerate(ROWS):
            f = 0.5 + 0.5 * math.sin(TAU * (ph * 3.0) + i * 1.7)
            _circle(ctx, 28.0 + 4.0 * f, y, 3.0 + 3.0 * f, FLAME_OUT, outline=False)
            _circle(ctx, 27.0 + 2.0 * f, y, 1.5 + 1.5 * f, FLAME_IN, outline=False)

    # ---- thân nỏ (gỗ, sáng trên, tối dưới, có thớ gỗ)
    _poly(ctx, stock, WOOD, lw=2.0)
    _stroke(ctx, [(-14.0, -3.8), (22.0, -3.0)], 1.4, WOOD_HI, outline=False)
    _stroke(ctx, [(-8.0, -3.0), (6.0, -2.6)], 0.8, (0.92, 0.82, 0.62), outline=False, a=0.55)  # điểm sáng bóng
    _stroke(ctx, [(-12.0, 5.2), (20.0, 2.8)], 1.8, WOOD_DK, outline=False)
    _stroke(ctx, [(-14.0, 6.2), (-3.0, 5.2)], 1.0, WOOD_SH, outline=False)
    # thớ gỗ mờ
    _stroke(ctx, [(-10.0, -1.6), (4.0, -1.1), (16.0, -1.9)], 0.6, WOOD_DK, outline=False, a=0.7)
    _stroke(ctx, [(-4.0, 1.4), (12.0, 1.0)], 0.6, WOOD_DK, outline=False, a=0.6)
    # đai đồng ở đầu thân và đệm đầu báng (da kit)
    _poly(ctx, [(22.0, -5.6), (25.6, -5.6), (25.6, 2.6), (22.0, 2.6)], bronze, lw=1.2)
    _stroke(ctx, [(23.0, -4.8), (23.0, 1.6)], 0.7, bronze_hi, outline=False)
    _poly(ctx, [(-17.0, -5.0), (-12.5, -6.0), (-11.5, 7.5), (-17.0, 6.0)], shade(armor, 0.85), lw=1.4)
    _stroke(ctx, [(-15.0, -4.0), (-14.0, 5.0)], 0.9, mix(armor, (1, 1, 1), 0.3), outline=False)
    # cò và báng cầm
    _poly(ctx, [(-2.0, 4.0), (4.0, 4.0), (3.0, 13.0), (-4.0, 13.0)], WOOD_DK, lw=1.4)
    _stroke(ctx, [(-1.0, 5.0), (-1.5, 11.5)], 0.8, WOOD_HI, outline=False)
    _stroke(ctx, [(3.0, 4.0), (6.0, 10.0), (2.0, 10.5)], 1.6, bronze, outline=False)
    _stroke(ctx, [(4.4, 6.0), (5.2, 8.2)], 0.7, bronze_hi, outline=False)
    # dây tua đỏ (chạm đất, điểm thấp nhất)
    _stroke(ctx, [(-15.0, 6.0), (-16.5, 14.0), (-13.5, 19.0)], 1.4, red, outline=True, lw=1.0)
    _circle(ctx, -13.5, 19.5, 1.8, red, outline=False)
    if broken:
        _stroke(ctx, [(4.0, -4.0), (7.0, 0.5), (5.0, 3.0)], 0.9, (0.10, 0.06, 0.04), outline=False)

    # ---- cánh nỏ phía gần (sáng nhất) và đầu đồng
    _limb(ctx, upper_pts, WOOD, WOOD_DK, WOOD_HI, 4.8, 2.4)
    _circle(ctx, upper[-1][0], upper[-1][1], 2.0, bronze, lw=1.2)
    _circle(ctx, 24.0, -2.0, 2.4, bronze, lw=1.2)
    _circle(ctx, 23.4, -2.8, 0.9, bronze_hi, outline=False)

    # ---- dây nỏ
    tip_t = upper_pts[-1]
    tip_b = lower_pts[-1]
    if broken:
        sag = [tip_t, (nock - 2.0, 6.0), (nock, -2.0)]
    else:
        sag = [tip_t, (nock, -2.0)]
    _stroke(ctx, sag, 1.0, STRING, outline=False)
    _stroke(ctx, [(nock, -2.0), tip_b], 1.0, STRING, outline=False)
    _poly(ctx, [(nock - 1.6, -3.8), (nock + 1.6, -3.8), (nock + 1.6, -0.4), (nock - 1.6, -0.4)],
          WOOD_DK, outline=False)

    # ---- mũi tên bắn loạt (quạt bốn mũi, rơi dần do trọng lực)
    if anim == "fire" and ph >= 0.12:
        for i, deg in enumerate(FAN):
            t = _clamp((ph - 0.12 - 0.015 * i) / 0.45)
            if t <= 0.0:
                continue
            a_rad = math.radians(deg)
            dx, dy = math.cos(a_rad), math.sin(a_rad)
            dist = FIRE_LEN * t
            x = 26.0 + dx * dist
            y = ROWS[i] + dy * dist + 60.0 * t * t
            alpha = 1.0 if t < 0.6 else _clamp((1.0 - t) / 0.4)
            if alpha <= 0.0:
                continue
            _arrow_flying(ctx, x, y, dx, dy, alpha, burning, t)

    ctx.restore()
