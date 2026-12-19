# -*- coding: utf-8 -*-
"""Kiếm Thượng phương (V42) – đạo cụ biểu tượng, vẽ bằng cairo theo kiểu cắt giấy.

Gốc tọa độ = giữa chuôi kiếm (chỗ tay cầm). Lưỡi hướng sang phải (+x) khi theta = 0.
Góc theta đo theo chiều kim đồng hồ của cairo (âm = hướng lên).
Đơn vị: 100 = 1,8 m. Không đọc file, không mạng, không random toàn cục.
Ánh sáng: một nguồn mặt trời buổi sáng ở trên-trái. Bóng đổ được suy ra trực tiếp từ LIGHT_TO
(bóng luôn ngược hướng nguồn sáng); nửa bóng gồm 3 lớp nét mờ dần trước khi tô lõi đậm.
Bóng nhạt và xa hơn khi đầu lưỡi được nâng lên (độ cao thực = -sin(theta)).
"""
import math
from engine.rig import _poly, _seg, _circle, hex2rgb, shade, mix, OUTLINE

META = {"id": "V42", "ten": "Kiếm Thượng phương", "length_m": 0.95, "kind": "prop"}

# ------------------------------------------------------------ hằng số hình học
BLADE_LEN = 40.0
GUARD_X = 6.0
POMMEL_X = -7.0
REST_DEG = 65.0
UP_DEG = -100.0

STEEL = (0.80, 0.82, 0.85)
STEEL_DARK = (0.36, 0.39, 0.45)
SPECULAR = (0.97, 0.98, 1.00)
LIGHT_TO = (-0.6, -0.8)                    # hướng TỚI nguồn sáng (trên-trái), |v| = 1
_LN = math.hypot(LIGHT_TO[0], LIGHT_TO[1])
LIGHT_TO = (LIGHT_TO[0] / _LN, LIGHT_TO[1] / _LN)
SHADOW_DIR = (-LIGHT_TO[0], -LIGHT_TO[1])  # bóng luôn đi ngược nguồn sáng
SHADOW_LEN = 16.0                          # độ dài lệch bóng khi kiếm nằm ngang
SHADOW_A = 0.26


def _ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def _pose(anim, ph):
    """Trả về (theta_độ, độ_trượt_vỏ, độ_đung_tua) cho một khung hình."""
    s = math.sin(2.0 * math.pi * ph)
    sway = 1.2 * math.sin(2.0 * math.pi * ph + 0.4) + 0.4
    span = UP_DEG - REST_DEG
    if anim == "draw":
        slide = (BLADE_LEN + 3.0) * _ease(ph / 0.4)
        theta = REST_DEG + span * _ease((ph - 0.4) / 0.5)
    elif anim == "raise":
        slide = BLADE_LEN + 3.0
        theta = REST_DEG + span * _ease(ph / 0.5)
    elif anim == "hold":
        slide = BLADE_LEN + 3.0
        theta = UP_DEG + 2.5 * s
    else:  # idle và mọi giá trị khác
        slide = 0.0
        theta = REST_DEG + 4.0 * s
    return theta, slide, sway


def _blade_halves(tip, broken):
    """Hai nửa lưỡi (trên = y âm, dưới = y dương) trong hệ tọa độ cục bộ."""
    gx = GUARD_X
    if not broken:
        up = [(gx, 0.0), (gx, -1.7), (tip - 6.0, -1.3), (tip, 0.0)]
        lo = [(gx, 0.0), (tip, 0.0), (tip - 6.0, 1.3), (gx, 1.7)]
    else:
        up = [(gx, 0.0), (gx, -1.7), (tip - 6.0, -1.4), (tip - 3.0, -2.2), (tip, -0.4)]
        lo = [(gx, 0.0), (tip, -0.4), (tip - 2.0, 0.8), (tip - 5.0, 1.5), (gx, 1.7)]
    return up, lo


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _outline(ctx, pts, lw=1.5):
    """Vẽ viền nâu sẫm quanh một đa giác (không tô)."""
    _path(ctx, pts)
    ctx.set_line_width(lw)
    ctx.set_line_join(1)
    ctx.set_source_rgba(OUTLINE[0], OUTLINE[1], OUTLINE[2], 1.0)
    ctx.stroke()


def _fill(ctx, pts, col):
    _path(ctx, pts)
    ctx.set_source_rgba(col[0], col[1], col[2], 1.0)
    ctx.fill()


def _light_term(tr):
    """Tích vô hướng giữa pháp tuyến +y cục bộ (world: (-sinθ, cosθ)) và hướng tới nguồn sáng.
    d > 0 nghĩa là mặt +y hướng về nguồn sáng."""
    nx, ny = -math.sin(tr), math.cos(tr)
    d = nx * LIGHT_TO[0] + ny * LIGHT_TO[1]
    return max(-1.0, min(1.0, d))


def _brightness(d):
    """Độ sáng mặt +y (0 = tối, 1 = sáng). Mặt -y lấy 1 - giá trị này."""
    return 0.5 + 0.5 * math.tanh(2.2 * d)


def _height(tr):
    """Độ cao đầu lưỡi so với mặt đất, chuẩn hóa [0, 1] (0 = nằm ngang, 1 = thẳng đứng lên)."""
    return max(0.0, min(1.0, -math.sin(tr)))


def _shadow(ctx, tr, tip, broken, lift):
    """Bóng đổ trên mặt đất: 3 lớp nửa bóng mở rộng dần rồi lõi đậm.
    lift (0..1) làm bóng nhạt đi và trượt xa hơn theo hướng ngược nguồn sáng."""
    a_core = SHADOW_A * (1.0 - 0.5 * lift)
    k = SHADOW_LEN * (1.0 + 0.6 * lift) / 16.0
    ox, oy = SHADOW_DIR[0] * SHADOW_LEN * k, SHADOW_DIR[1] * SHADOW_LEN * k
    ctx.save()
    ctx.translate(ox, oy)
    ctx.rotate(tr)
    halves = _blade_halves(tip, broken)
    # nửa bóng: nét rộng mờ dần, tạo mép mềm
    for w, a in ((9.0, 0.05), (6.0, 0.07), (3.0, 0.10)):
        for half in halves:
            _path(ctx, half)
            ctx.set_line_join(1)
            ctx.set_line_width(w)
            ctx.set_source_rgba(0.0, 0.0, 0.0, a * a_core / SHADOW_A)
            ctx.stroke()
    # lõi đậm
    for half in halves:
        _path(ctx, half)
        ctx.set_source_rgba(0.0, 0.0, 0.0, a_core)
        ctx.fill()
    ctx.restore()


def _contact_shadow(ctx, lift):
    """Bóng tiếp xúc nhỏ tại điểm cầm, cùng hướng với bóng chính."""
    ctx.save()
    ctx.translate(SHADOW_DIR[0] * 3.0, SHADOW_DIR[1] * 3.0 + 1.5)
    ctx.scale(1.0, 0.45)
    ctx.arc(0, 0, 5.0, 0, math.tau)
    ctx.restore()
    ctx.set_source_rgba(0.0, 0.0, 0.0, 0.18 * (1.0 - 0.5 * lift))
    ctx.fill()


def _sheath(ctx, slide, tip, lac, gold, b):
    """Vỏ kiếm: mặt sáng/tối nội suy theo b; vòng cổ vỏ, đai giữa và phản quang."""
    x0 = GUARD_X + slide
    x1 = tip + 0.5
    if x0 >= x1 - 1.0:
        return
    lit = mix(lac, (1, 1, 1), 0.22)
    dark = shade(lac, 0.5)
    col_pos = mix(dark, lit, b)        # mặt +y
    col_neg = mix(dark, lit, 1.0 - b)  # mặt -y
    up = [(x0, -2.9), (x1 - 2.0, -2.9), (x1, 0.0), (x0, 0.0)]
    lo = [(x0, 0.0), (x1, 0.0), (x1 - 2.0, 2.9), (x0, 2.9)]
    _fill(ctx, up, col_neg)
    _fill(ctx, lo, col_pos)
    body = [(x0, -2.9), (x1 - 2.0, -2.9), (x1, 0.0), (x1 - 2.0, 2.9), (x0, 2.9)]
    _outline(ctx, body, 1.5)
    gold_lit = mix(shade(gold, 0.55), gold, b)
    # vòng cổ vỏ (miệng vỏ, sát chuôi) và đai giữa
    _seg(ctx, (x0 + 0.8, -3.2), (x0 + 0.8, 3.2), 1.8, gold_lit, outline=False)
    if x1 - x0 > 10.0:
        mid = x0 + (x1 - x0) * 0.55
        _seg(ctx, (mid, -2.9), (mid, 2.9), 1.0, shade(gold, 0.7), outline=False)
        # họa tiết nhỏ trên thân vỏ
        for t in (0.25, 0.4):
            xx = x0 + (x1 - x0) * t
            _seg(ctx, (xx, -1.0), (xx + 2.0, 1.0), 0.5, shade(lac, 0.3), outline=False)
    # mũi vỏ bọc đồng ở đầu
    _seg(ctx, (x1 - 4.0, -2.9), (x1 - 4.0, 2.9), 1.1, gold_lit, outline=False)
    # phản quang dọc vỏ ở phía sáng
    hl_y = 1.8 if b >= 0.5 else -1.8
    _seg(ctx, (x0 + 3.0, hl_y), (x1 - 4.5, hl_y), 0.6, mix(lit, (1, 1, 1), 0.4), outline=False)


def _hilt(ctx, gold, wrap, b):
    gx = GUARD_X
    up_g = mix(shade(gold, 0.5), gold, 1.0 - b)
    lo_g = mix(shade(gold, 0.5), gold, b)
    up = [(gx - 1.5, -5.5), (gx + 1.0, -6.5), (gx + 2.2, -5.0), (gx + 2.2, 0.0), (gx - 1.5, 0.0)]
    lo = [(gx - 1.5, 0.0), (gx + 2.2, 0.0), (gx + 2.2, 5.0), (gx + 1.0, 6.5), (gx - 1.5, 5.5)]
    _fill(ctx, up, up_g)
    _fill(ctx, lo, lo_g)
    guard = [(gx - 1.5, -5.5), (gx + 1.0, -6.5), (gx + 2.2, -5.0),
             (gx + 2.2, 5.0), (gx + 1.0, 6.5), (gx - 1.5, 5.5)]
    _outline(ctx, guard, 1.4)
    # sống tsuba và điểm sáng trên mép tsuba
    _seg(ctx, (gx, -4.6), (gx, 4.6), 0.6, shade(gold, 0.7), outline=False)
    _seg(ctx, (gx + 0.8, -5.2 * (2 * b - 1)), (gx + 0.8, 5.2 * (2 * b - 1)), 0.5,
         mix(gold, (1, 1, 1), 0.5), outline=False)
    # chuôi bọc dây: mặt sáng/tối theo b, đường quấn chéo đều
    grip = [(POMMEL_X + 2.0, -2.2), (gx - 1.5, -2.2), (gx - 1.5, 2.2), (POMMEL_X + 2.0, 2.2)]
    _poly(ctx, grip, mix(shade(wrap, 0.6), wrap, b), lw=1.2)
    _seg(ctx, (POMMEL_X + 2.0, -1.0 if b >= 0.5 else 1.0), (gx - 1.5, -1.0 if b >= 0.5 else 1.0), 0.8,
         mix(wrap, (1, 1, 1), 0.2), outline=False)
    dark = shade(wrap, 0.6)
    x = POMMEL_X + 3.0
    while x < gx - 2.5:
        _seg(ctx, (x - 1.2, -2.2), (x + 1.2, 2.2), 0.7, dark, outline=False)
        x += 2.0
    # đầu chuôi: vòng kim loại và điểm sáng về phía nguồn sáng
    _circle(ctx, POMMEL_X, 0.0, 2.6, shade(gold, 0.6), lw=1.2)
    _circle(ctx, POMMEL_X, 0.0, 1.6, mix(shade(gold, 0.8), gold, b), outline=False)
    _circle(ctx, POMMEL_X - 0.7, 0.9 * (2 * b - 1), 0.8, mix(gold, (1, 1, 1), 0.5), outline=False)


def _tassel(ctx, pw, cloth, sway):
    """Tua đỏ: cuống buộc, 5 sợi thon đung theo gió nhẹ, nút thắt nhỏ."""
    _seg(ctx, (pw[0], pw[1] - 0.5), (pw[0], pw[1] + 2.5), 1.6, shade(cloth, 0.7), outline=False)
    _circle(ctx, pw[0], pw[1] + 2.8, 1.1, shade(cloth, 0.8), outline=False)
    for k in range(-2, 3):
        base = (pw[0] + k * 0.6, pw[1] + 3.8)
        tipx = (base[0] + k * 1.3 + sway * (1.0 + 0.2 * abs(k)), base[1] + 10.0 - abs(k) * 1.2)
        col = shade(cloth, 1.05 if k % 2 == 0 else 0.9)
        _seg(ctx, base, tipx, 1.5, col, outline=False)


def _glow(ctx, cx, cy, ph):
    """Ánh lửa nhẹ quanh lưỡi (trạng thái burning) – các vòng đồng tâm, không gradient."""
    for r, a in ((26.0, 0.10), (18.0, 0.16), (11.0, 0.26)):
        ctx.arc(cx, cy, r, 0, math.tau)
        ctx.set_source_rgba(1.0, 0.55, 0.12, a)
        ctx.fill()
    for i in range(6):
        t = ((ph * 40.0 + i * 9.0) % 30.0) / 30.0
        ang = math.tau * (ph + i / 6.0)
        x = cx + math.cos(ang) * (10.0 + 6.0 * (i % 3))
        y = cy - 6.0 - 26.0 * t
        ctx.arc(x, y, 1.1 + 0.4 * (1.0 - t), 0, math.tau)
        ctx.set_source_rgba(1.0, 0.8, 0.3, 1.0 - t * 0.7)
        ctx.fill()


def _fragment(ctx, tip, ct, st, b):
    """Mảnh gãy rơi cạnh đầu lưỡi gãy: nối khớp với đầu lưỡi, có viền và phản quang."""
    tw = (tip * ct, tip * st)
    frag = [(tw[0] + 1.5, tw[1] + 4.5), (tw[0] + 6.0, tw[1] + 8.0),
            (tw[0] + 8.5, tw[1] + 7.2), (tw[0] + 5.0, tw[1] + 10.5)]
    _poly(ctx, frag, mix(STEEL_DARK, STEEL, b), lw=1.0)
    _seg(ctx, (frag[0][0] + 0.5, frag[0][1] + 0.5), (frag[2][0] - 0.8, frag[2][1] - 0.6), 0.5,
         SPECULAR, outline=False)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ kiếm Thượng phương. Gốc = chuôi cầm tay. state: normal | burning | broken."""
    theta, slide, sway = _pose(anim, ph)
    gold = hex2rgb(kit.get("mau_vien", "#FFC107"))
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    wrap = hex2rgb(kit.get("mau_giap", "#5D4037"))
    lac = shade(cloth, 0.6)

    tr = math.radians(theta)
    ct, st = math.cos(tr), math.sin(tr)
    broken = state == "broken"
    tip = GUARD_X + (BLADE_LEN * 0.72 if broken else BLADE_LEN)

    d = _light_term(tr)
    b = _brightness(d)
    lift = _height(tr)  # bóng phụ thuộc độ cao thực của lưỡi
    up_col = mix(STEEL_DARK, STEEL, 1.0 - b)
    lo_col = mix(STEEL_DARK, STEEL, b)

    # 0. bóng tiếp xúc tại điểm cầm
    _contact_shadow(ctx, lift)

    # 1. bóng đổ trên mặt đất
    _shadow(ctx, tr, tip, broken, lift)

    # 2. hiệu ứng lửa phía sau kiếm
    if state == "burning":
        mid = (GUARD_X + tip) * 0.5
        _glow(ctx, mid * ct, mid * st, ph)

    # 3. tua đỏ (hệ thế giới, chịu trọng lực), vẽ trước để không che chuôi
    pw = (POMMEL_X * ct, POMMEL_X * st)
    _tassel(ctx, pw, cloth, sway)

    # 4. lưỡi + vỏ + chuôi, trong hệ cục bộ đã xoay
    up, lo = _blade_halves(tip, broken)
    ctx.save()
    ctx.rotate(tr)
    _poly(ctx, up, up_col, lw=1.6)
    _poly(ctx, lo, lo_col, lw=1.6)
    edge_y = 1.0 if b >= 0.5 else -1.0
    _seg(ctx, (GUARD_X + 1.5, 0.0), (tip - 8.0, 0.0), 0.6, STEEL_DARK, outline=False)
    _seg(ctx, (GUARD_X + 1.0, edge_y * 1.0), (tip - 9.0, edge_y * 1.0), 0.5, SPECULAR, outline=False)
    if broken:
        _seg(ctx, (tip - 1.5, -1.2), (tip + 0.5, 0.2), 0.6, SPECULAR, outline=False)
    _sheath(ctx, slide, tip, lac, gold, b)
    _hilt(ctx, gold, wrap, b)
    ctx.restore()

    # 5. mảnh gãy (trạng thái broken)
    if broken:
        _fragment(ctx, tip, ct, st, b)
