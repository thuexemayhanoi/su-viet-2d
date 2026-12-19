# -*- coding: utf-8 -*-
"""V08 - Cung phức hợp Mông Cổ (prop, vẽ bằng cairo theo kiểu cutout).

Gốc tọa độ = chỗ cầm (grip). Hướng sang phải = phía trước của người bắn.
Đơn vị: 100 = 1,8 m. Cung dài ~1,2 m (khoảng 67 đơn vị).
Ánh sáng: nguồn trên-trái. Bóng đổ lệch xuống-phải, bóng tiếp xúc nằm dưới tay cầm."""
import math
from engine.rig import _seg, _poly, _circle, OUTLINE, hex2rgb, shade, mix

META = {"id": "V08", "ten": "Cung phức hợp Mông Cổ", "length_m": 1.2, "kind": "prop"}

TAU = math.tau
NS = 14
HORN = (0.93, 0.88, 0.74)
HORN_LIT = (1.0, 0.97, 0.88)
SINEW = (0.80, 0.70, 0.48)
IRON = (0.75, 0.75, 0.78)
SHAFT = (0.62, 0.48, 0.30)
STRING = (0.92, 0.90, 0.85)
FLAME_OUT = (1.0, 0.45, 0.08)
FLAME_IN = (1.0, 0.88, 0.35)
SHADOW_RGBA = (0.05, 0.03, 0.02, 0.28)
LIGHT = (-0.7, -0.7)          # hướng tới nguồn sáng trên-trái (hệ cairo, y xuống)


# ---------------------------------------------------------------- tiện ích an toàn
def _solid(ctx, pts, col, lw=1.8):
    """Tô đa giác; col = None là chế độ bóng (silhouette bán trong suốt)."""
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    if col is None:
        ctx.set_source_rgba(*SHADOW_RGBA)
        ctx.fill()
    else:
        _poly(ctx, pts, col, lw=lw)


def _dot(ctx, x, y, r, col, lw=1.0):
    if col is None:
        return
    _circle(ctx, x, y, r, col, lw=lw)


def _line(ctx, p, q, w, col, outline=True):
    if col is None:
        return
    _seg(ctx, p, q, w, col, outline=outline)


def _shadow_stroke(ctx, p, q, w):
    """Nét bóng đổ (không viền) dùng cho chế độ sil."""
    ctx.set_line_cap(1)
    ctx.set_line_width(w)
    ctx.set_source_rgba(*SHADOW_RGBA)
    ctx.move_to(*p)
    ctx.line_to(*q)
    ctx.stroke()


# ---------------------------------------------------------------- hình học
def _bez(P, t):
    u = 1.0 - t
    a, b, c, d = u * u * u, 3 * u * u * t, 3 * u * t * t, t * t * t
    return (a * P[0][0] + b * P[1][0] + c * P[2][0] + d * P[3][0],
            a * P[0][1] + b * P[1][1] + c * P[2][1] + d * P[3][1])


def _limb_ctrl(sign, pull):
    """Điểm điều khiển Bezier của một nhánh (sign = -1 trên, +1 dưới).
    Khi giương (pull -> 1) đầu nhánh cong về phía người bắn (-x)."""
    raw = [(0.0, -4.0), (10.0 - 4 * pull, -18.0), (5.0 - 10 * pull, -34.0), (-10.0 - 14 * pull, -42.0)]
    return [(x, y * sign) for x, y in raw]


def _limb_pts(sign, pull, t0, t1, n=NS):
    """Đa giác đoạn nhánh từ t0 đến t1, bề rộng thon dần về phía đầu."""
    P = _limb_ctrl(sign, pull)
    left, right = [], []
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        c = _bez(P, t)
        a = _bez(P, min(1.0, t + 0.01))
        b = _bez(P, max(0.0, t - 0.01))
        dx, dy = a[0] - b[0], a[1] - b[1]
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L, dx / L
        w = (6.2 - 3.6 * t) / 2
        left.append((c[0] + nx * w, c[1] + ny * w))
        right.append((c[0] - nx * w, c[1] - ny * w))
    return left + right[::-1]


def _side(P, t):
    """Pháp tuyến tại t, luôn chỉ về phía nguồn sáng."""
    c = _bez(P, t)
    a = _bez(P, min(1.0, t + 0.02))
    b = _bez(P, max(0.0, t - 0.02))
    dx, dy = a[0] - b[0], a[1] - b[1]
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    if nx * LIGHT[0] + ny * LIGHT[1] < 0:
        nx, ny = -nx, -ny
    return nx, ny


def _band(ctx, P, t0, t1, off, w, rgba, n=10):
    """Dải sáng (off > 0, về phía nguồn sáng) hoặc dải tối (off < 0) chạy dọc nhánh."""
    pts = []
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        c = _bez(P, t)
        nx, ny = _side(P, t)
        pts.append((c[0] + nx * off, c[1] + ny * off))
    ctx.set_line_cap(1)
    ctx.set_line_width(w)
    ctx.set_source_rgba(*rgba)
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.stroke()


def _pull(anim, ph):
    """Mức giương dây 0..1 theo khung hình."""
    if anim != "attack":
        return 0.0
    if ph < 0.55:
        x = ph / 0.55
        return x * x * (3 - 2 * x)
    return 0.0


# ---------------------------------------------------------------- vẽ phần
def _limb(ctx, sign, pull, t_end, wood, col_inner, sil):
    """Thân gỗ + sừng với dải sáng/tối liền mạch theo nguồn sáng trên-trái."""
    P = _limb_ctrl(sign, pull)
    mid = wood if sign < 0 else shade(wood, 0.85)
    t_horn = min(t_end, 0.72)
    _solid(ctx, _limb_pts(sign, pull, 0.0, t_horn), None if sil else mid)
    if t_end > 0.72:
        _solid(ctx, _limb_pts(sign, pull, 0.72, t_end), None if sil else HORN)
    if sil:
        return
    # khối: terminator tối ở phía xa ánh sáng, dải sáng rõ ở phía gần ánh sáng
    _band(ctx, P, 0.0, t_horn, -2.6, 2.6, (0.14, 0.08, 0.04, 0.70))
    _band(ctx, P, 0.0, t_horn, +1.8, 1.8, (1.0, 0.88, 0.62, 0.75))
    _band(ctx, P, 0.05, t_horn - 0.05, +0.4, 0.7, (1.0, 0.97, 0.85, 0.55))
    if t_end > 0.72:
        _band(ctx, P, 0.72, t_end, -1.8, 2.0, (0.34, 0.26, 0.16, 0.65))
        _band(ctx, P, 0.72, t_end, +1.4, 1.2, (1.0, 1.0, 0.96, 0.85))
    # vân gỗ mảnh
    ctx.set_line_width(0.8)
    ctx.set_source_rgba(0.35, 0.22, 0.12, 0.5)
    for t in (0.1, 0.3, 0.5):
        q = _bez(P, t)
        ctx.arc(q[0], q[1], 0.9, 0, TAU)
        ctx.stroke()
    if t_end > 0.72:
        f = _bez(P, 0.72)
        _dot(ctx, f[0], f[1], 2.8, col_inner, lw=1.2)   # gờ vàng nối sừng với gỗ
    if t_end >= 1.0:
        e = _bez(P, 1.0)
        _dot(ctx, e[0], e[1], 2.4, col_inner, lw=1.0)   # nắp vàng đầu nhánh


def _grip(ctx, kit, sil):
    """Tay cầm bọc gân; mặt sáng trái, mặt tối phải, tua tơ đỏ."""
    silk = hex2rgb(kit.get("mau_co", "#B71C1C"))
    _solid(ctx, [(-6, -8), (7, -8), (7, 8), (-6, 8)], None if sil else SINEW, lw=1.3)
    if sil:
        _solid(ctx, [(4, 8), (9, 9), (10, 22), (6, 22)], None)
        return
    _solid(ctx, [(-6, -8), (-3, -8), (-3, 8), (-6, 8)], (0.97, 0.90, 0.70), lw=0)   # mặt sáng
    _solid(ctx, [(4, -8), (7, -8), (7, 8), (4, 8)], shade(SINEW, 0.62), lw=0)       # mặt tối
    for y in (-5.5, -2.5, 0.5, 3.5, 6.5):          # các vòng gân quấn
        _line(ctx, (-6, y), (7, y + 0.8), 1.0, (0.45, 0.33, 0.18), outline=False)
    _line(ctx, (-5, -7), (-5, 7), 0.8, (1.0, 0.98, 0.9), outline=False)            # viền sáng
    _line(ctx, (4, 8), (7, 22), 3.2, silk)
    _dot(ctx, 7, 24, 3.6, silk, lw=1.0)


def _bow(ctx, kit, pull, state, sil):
    wood = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    for sign in (-1, 1):
        broken = (state == "broken" and sign == 1)
        _limb(ctx, sign, pull, 0.5 if broken else 1.0, wood, trim, sil)
    _grip(ctx, kit, sil)

    nock_x = -10 - 30 * pull
    top_end = _bez(_limb_ctrl(-1, pull), 1.0)
    bot_end = _bez(_limb_ctrl(1, pull), 0.5 if state == "broken" else 1.0)
    ctx.set_line_cap(1)
    if sil:
        ctx.set_line_width(1.2)
        ctx.set_source_rgba(*SHADOW_RGBA)
    else:
        ctx.set_line_width(1.4)
        ctx.set_source_rgba(STRING[0], STRING[1], STRING[2], 1.0)
    ctx.move_to(*top_end)
    ctx.line_to(nock_x, 0.0)
    ctx.line_to(*bot_end)
    ctx.stroke()

    if state == "broken" and not sil:
        bp = _bez(_limb_ctrl(1, pull), 0.5)
        _seg(ctx, bp, (bp[0] + 6, bp[1] + 8), 1.6, wood, outline=False)
        _seg(ctx, bp, (bp[0] - 4, bp[1] + 10), 1.4, wood, outline=False)
        _seg(ctx, bp, (bp[0] + 2, bp[1] + 12), 1.2, HORN, outline=False)


def _arrow(ctx, kit, ph, pull, state, sil=False):
    """Mũi tên với lông hai cánh, ngạnh sắt và nock; sil=True cho bóng riêng."""
    silk = hex2rgb(kit.get("mau_co", "#B71C1C"))
    nock_x = -10 - 30 * pull
    if ph < 0.55:
        dx = 0.0
    elif ph < 0.62:
        k = (ph - 0.55) / 0.07
        dx = 20 + 220 * k
        if not sil:  # vệt chuyển động phía sau mũi tên đang bay
            for j in range(3):
                y = -5 + 5 * j
                _seg(ctx, (nock_x - 30 + dx * 0.4, y), (nock_x - 4 + dx * 0.4, y), 0.9,
                     (0.96, 0.94, 0.85), outline=False)
    else:
        return
    x0 = nock_x + dx
    x1 = 70 + dx
    if sil:
        _shadow_stroke(ctx, (x0, 0.0), (x1, 0.0), 2.4)   # thân tên có bóng riêng
    else:
        _seg(ctx, (x0, 0.0), (x1, 0.0), 2.2, SHAFT)
        _line(ctx, (x0, -0.9), (x1 - 12, -0.9), 0.6, (0.85, 0.7, 0.5), outline=False)  # sáng trên thân
    for sg in (-1, 1):                               # lông hai cánh cong
        pts = [(x0 + 1, 0.0), (x0 + 4, sg * 6.5), (x0 + 10, sg * 6.0), (x0 + 12, 0.0)]
        _solid(ctx, pts, None if sil else silk, lw=0.9)
        if not sil:
            _line(ctx, (x0 + 3, 0.0), (x0 + 9, sg * 4.0), 0.6, (1.0, 0.82, 0.72), outline=False)
    _solid(ctx, [(x1, 0.0), (x1 - 10, -3.5), (x1 - 8, 0.0), (x1 - 10, 3.5)], None if sil else IRON, lw=1.0)
    _dot(ctx, x0, 0.0, 1.3, None if sil else (0.2, 0.15, 0.1), lw=0.5)  # rãnh nock
    if state == "burning" and not sil:
        for i in range(4):
            flick = math.sin(ph * TAU * 4 + i * 1.7) * 1.5
            _circle(ctx, x1 + 3 + i * 3.0, flick, 6.0 - i, FLAME_OUT, outline=False)
        for i in range(2):
            flick = math.sin(ph * TAU * 5 + i) * 1.0
            _circle(ctx, x1 + 4 + i * 3.0, flick, 3.2 - i, FLAME_IN, outline=False)


def _grip_embers(ctx, ph):
    """Than lửa bay lên quanh tay cầm khi cung đang cháy."""
    for i in range(5):
        t = (ph + i * 0.2) % 1.0
        x = -6 + 4 * math.sin(i * 2.3) + 6 * t
        y = -10 - 22 * t
        r = 1.6 * (1.0 - t) + 0.4
        _circle(ctx, x, y, r, FLAME_IN if i % 2 else FLAME_OUT, outline=False)


def _contact_shadow(ctx):
    """Bóng tiếp xúc dưới tay cầm: dải dài theo hướng nguồn sáng, đậm dần về phía chân."""
    for r, a in ((16, 0.05), (10, 0.09), (5, 0.14)):
        ctx.save()
        ctx.translate(6, 12)
        ctx.scale(1.4, 0.22)
        ctx.arc(0, 0, r, 0, TAU)
        ctx.restore()
        ctx.set_source_rgba(0.05, 0.03, 0.02, a)
        ctx.fill()


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ cung phức hợp. Gốc = chỗ cầm. state: normal | burning | broken."""
    pull = _pull(anim, ph)
    attack = anim == "attack"
    ctx.save()
    if not attack:
        ctx.rotate(math.radians(-16 + 3 * math.sin(TAU * ph)))
    _contact_shadow(ctx)
    # bóng đổ chính: nguồn trên-trái nên bóng lệch xuống phải
    ctx.save()
    ctx.translate(5, 7)
    _bow(ctx, kit, pull, state, True)
    if attack:
        _arrow(ctx, kit, ph, pull, state, sil=True)
    ctx.restore()
    _bow(ctx, kit, pull, state, False)
    if attack:
        _arrow(ctx, kit, ph, pull, state)
    if state == "burning":
        _grip_embers(ctx, ph)
    ctx.restore()
