# -*- coding: utf-8 -*-
"""V17 - Rìu đồng (rìu xéo kiểu Đông Sơn), vẽ bằng cairo theo phong cách cắt giấy 2D.

Gốc tọa độ = điểm cầm (cán). Hướng sang phải. 100 đơn vị = 1,8 m.
Mọi hình (cán, lưỡi, bóng) đều đi qua CÙNG một hàm biến đổi _W nên bóng luôn khớp vật thể.
Nguồn sáng cố định: trên trái. Mảng sáng ở cạnh trên/trái, mảng tối ở cạnh dưới/phải.
Bóng đổ cố định theo thế giới (lệch xuống dưới phải), tính từ cùng tọa độ với vật thể.
Kit dùng: mau_giap (cán gỗ), mau_vien (dây quấn). Không dùng chữ Latin."""
import math
from engine.rig import hex2rgb, shade, mix, OUTLINE

META = {"id": "V17", "ten": "Rìu đồng", "length_m": 0.80, "kind": "weapon"}

K = 0.45                                # thu nhỏ: rìu dài khoảng 0,8 m
SH_FAR = (2.6, 2.0)                     # bóng xa, nhạt (ctx units, lệch cố định)
SH_NEAR = (1.2, 1.0)                    # bóng gần, đậm hơn, sát vật thể
BROKEN_ORIGIN = (7 * K, -12 * K)        # đầu rìu gãy lệch khỏi cán (px đã nhân K)
BROKEN_INNER = 0.7

BRONZE = (0.60, 0.45, 0.22)
BRONZE_LIT = (0.90, 0.76, 0.46)
BRONZE_MID = (0.74, 0.58, 0.31)
BRONZE_DARK = shade(BRONZE, 0.55)
BRONZE_RIM = (0.30, 0.20, 0.08)
PATINA = (0.24, 0.55, 0.48)
PATINA_DARK = (0.14, 0.34, 0.30)
EDGE_LIGHT = (1.00, 0.95, 0.72)
FIRE_HOT = (1.00, 0.93, 0.50)
FIRE_RED = (0.95, 0.36, 0.08)

# Hình học đơn vị gốc (nhân K khi vẽ). Cán dọc x=0, đầu cán ở y âm.
HANDLE = [(-2.5, 16), (2.5, 16), (2.5, -62), (-2.5, -62)]
HANDLE_BROKEN = [(-2.5, 16), (2.5, 16), (2.5, -28), (0.5, -22), (-2.5, -30)]
# Ống tra: loe nhẹ, đỉnh bo.
SOCKET = [(-5, -62), (5, -62), (6.5, -78), (4, -86), (-4, -86), (-6.5, -78)]
LOOP_C = (-7.5, -74)                    # quai treo nhô trái ống tra
LOOP_R = 3.4
# Thân lưỡi xéo Đông Sơn: vai rộng, lưỡi loe cong sang phải.
BLADE = [(5, -64), (14, -62), (24, -57), (33, -49), (41, -38), (47, -26),
         (46, -13), (39, -5), (27, -1), (15, -6), (8, -17), (4, -34), (3, -52)]
# Vùng tối đổ khối: mép phải/dưới (đối diện nguồn sáng).
CRESCENT = [(47, -26), (46, -13), (39, -5), (27, -1),
            (33, -8), (39, -16), (42, -27), (38, -39)]
# Vùng sáng giữa: nửa trái lưỡi đón sáng.
LIT_AREA = [(6, -60), (16, -58), (16, -34), (9, -20), (5, -34), (4, -50)]
EDGE_TOP = [(24, -57), (33, -49), (41, -38), (47, -26)]     # mép loe đón sáng
EDGE_BOTTOM = [(46, -13), (39, -5), (27, -1)]               # cạnh cắt tối
FIRE_PTS = [(44, -20), (35, -7), (24, -3), (45, -13)]
SPIRAL_C = (18, -32)
DOTS = ((11, -46), (25, -42), (12, -24), (23, -18))
PATINA_SPOTS = ((10, -14, 1.7), (30, -50, 1.5), (21, -22, 1.3))


def _W(pts, a, origin=(0.0, 0.0), inner=0.0):
    """Đơn vị gốc -> thế giới: nhân K, xoay inner, dịch origin, rồi xoay a. Dùng chung cho mọi hình."""
    ci, si = math.cos(inner), math.sin(inner)
    ca, sa = math.cos(a), math.sin(a)
    out = []
    for x, y in pts:
        x *= K; y *= K
        x1 = x * ci - y * si + origin[0]
        y1 = x * si + y * ci + origin[1]
        out.append((x1 * ca - y1 * sa, x1 * sa + y1 * ca))
    return out


def _P(x, y, a, origin=(0.0, 0.0), inner=0.0):
    return _W([(x, y)], a, origin, inner)[0]


def _path(ctx, pts):
    ctx.new_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _fill(ctx, pts, rgb, alpha=1.0):
    _path(ctx, pts)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], alpha)
    ctx.fill()


def _outline(ctx, pts, rgb=OUTLINE, lw=1.4):
    _path(ctx, pts)
    ctx.set_line_join(1)
    ctx.set_line_width(lw)
    ctx.set_source_rgb(rgb[0], rgb[1], rgb[2])
    ctx.stroke()


def _line(ctx, pts, rgb, lw, alpha=1.0):
    ctx.new_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.set_line_cap(1)
    ctx.set_line_join(1)
    ctx.set_line_width(lw)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], alpha)
    ctx.stroke()


def _dot(ctx, x, y, r, rgb, alpha=1.0):
    ctx.new_path()
    ctx.arc(x, y, r, 0, math.tau)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], alpha)
    ctx.fill()


def _ring(ctx, x, y, r, rgb, lw):
    ctx.new_path()
    ctx.arc(x, y, r, 0, math.tau)
    ctx.set_line_width(lw)
    ctx.set_source_rgb(rgb[0], rgb[1], rgb[2])
    ctx.stroke()


def _cast(ctx, pts_w):
    """Bóng đổ mềm hai lớp từ CÙNG một polygon thế giới (không lệch tỷ lệ)."""
    for off, alpha in ((SH_FAR, 0.13), (SH_NEAR, 0.24)):
        _fill(ctx, [(x + off[0], y + off[1]) for x, y in pts_w], (0.0, 0.0, 0.0), alpha)


def _angle(anim, ph):
    """Góc quay (rad) của cán quanh điểm cầm. 0 = đầu rìu hướng lên trên."""
    if anim in ("attack", "chop", "slash"):
        if ph < 0.45:
            return _lerp(0.25, -1.0, _smooth(ph / 0.45))
        if ph < 0.6:
            return _lerp(-1.0, 2.0, _smooth((ph - 0.45) / 0.15))
        return _lerp(2.0, 0.25, _smooth((ph - 0.6) / 0.4))
    if anim == "walk":
        return 0.25 + 0.25 * math.sin(math.tau * ph)
    if anim == "run":
        return 0.35 + 0.40 * math.sin(math.tau * ph)
    return 0.22 + 0.05 * math.sin(math.tau * ph)


def _lerp(a, b, t):
    return a + (b - a) * t


def _smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def _head_xf(broken):
    if broken:
        return BROKEN_ORIGIN, BROKEN_INNER
    return (0.0, 0.0), 0.0


def _draw_head(ctx, a, origin, inner, state, ph):
    def H(pts):
        return _W(pts, a, origin, inner)

    # lửa khi cháy: nhấp nháy quanh mép loe, kèm quầng sáng nhẹ
    if state == "burning":
        for i, (x, y) in enumerate(FIRE_PTS):
            flick = 0.5 + 0.5 * math.sin(math.tau * (ph * 2) + i * 1.7)
            cx, cy = _P(x, y, a, origin, inner)
            _dot(ctx, cx, cy, 6.0 + 3.0 * flick, FIRE_RED, 0.35)
            _dot(ctx, cx, cy, 3.5 + 2.5 * flick, FIRE_RED)
            _dot(ctx, cx, cy - 1, 2.0 + 1.5 * flick, FIRE_HOT)

    # quai treo (nằm sau ống tra)
    lx, ly = _P(*LOOP_C, a, origin, inner)
    _ring(ctx, lx, ly, LOOP_R * K + 0.6, BRONZE_RIM, 2.4)
    _ring(ctx, lx, ly, LOOP_R * K, BRONZE, 1.6)

    # ống tra: sáng trái, tối phải
    sock = H(SOCKET)
    _fill(ctx, sock, BRONZE)
    _outline(ctx, sock, BRONZE_RIM, 1.4)
    _line(ctx, H([(-3.5, -84), (-3.5, -64)]), BRONZE_LIT, 1.6)
    _line(ctx, H([(3.5, -84), (3.5, -64)]), BRONZE_DARK, 2.0)
    _line(ctx, H([(-5, -72), (5.5, -72)]), BRONZE_RIM, 1.2)

    # thân lưỡi: nền đồng, vùng sáng giữa, vùng tối đổ khối
    blade = H(BLADE)
    _fill(ctx, blade, BRONZE)
    _fill(ctx, H(LIT_AREA), BRONZE_LIT, 0.45)
    _fill(ctx, H(CRESCENT), BRONZE_DARK, 0.92)
    _outline(ctx, blade, BRONZE_RIM, 1.4)

    # mảng giữa sáng (vệt mềm theo nguồn sáng trái) và sống đồng
    _line(ctx, H([(7, -58), (6, -44), (6, -34)]), BRONZE_LIT, 1.8, 0.9)
    _line(ctx, H([(11, -60), (22, -55), (30, -48)]), BRONZE_LIT, 1.2, 0.8)

    # mép loe đón sáng và cạnh cắt tối
    _line(ctx, H(EDGE_TOP), EDGE_LIGHT, 1.3, 0.95)
    _line(ctx, H(EDGE_BOTTOM), BRONZE_RIM, 1.5)

    # hoa văn Đông Sơn: vòng đồng tâm và chấm
    cx, cy = _P(*SPIRAL_C, a, origin, inner)
    _ring(ctx, cx, cy, 4.2 * K, BRONZE_DARK, 1.2)
    _ring(ctx, cx, cy, 2.2 * K, BRONZE_DARK, 0.9)
    _dot(ctx, cx, cy, 0.9 * K, BRONZE_DARK)
    for x, y in DOTS:
        _dot(ctx, *_P(x, y, a, origin, inner), 1.0 * K, BRONZE_DARK)

    # gỉ xanh: đốm có viền tối
    for x, y, r in PATINA_SPOTS:
        px, py = _P(x, y, a, origin, inner)
        _dot(ctx, px, py, r * K, PATINA_DARK)
        _dot(ctx, px, py, (r - 0.5) * K, PATINA, 0.75)

    # điểm sáng phản chiếu cuối cùng trên vai lưỡi
    sx, sy = _P(15, -56, a, origin, inner)
    _dot(ctx, sx, sy, 0.9 * K, (1.0, 1.0, 0.9), 0.7)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ rìu đồng. Gốc = điểm cầm cán. state: normal | burning | broken."""
    kit = kit or {}
    wood = hex2rgb(kit.get("mau_giap", "#5D4037"))
    cord = hex2rgb(kit.get("mau_vien", "#FFC107"))
    ph = ph % 1.0
    a = _angle(anim, ph)
    broken = state == "broken"

    handle_pts = HANDLE_BROKEN if broken else HANDLE
    origin, inner = _head_xf(broken)
    handle_w = _W(handle_pts, a)
    blade_w = _W(BLADE, a, origin, inner)
    sock_w = _W(SOCKET, a, origin, inner)

    # 1) BÓNG ĐỔ: từ cùng polygon thế giới với vật thể, một lượt duy nhất
    _cast(ctx, handle_w)
    _cast(ctx, sock_w)
    _cast(ctx, blade_w)
    # vệt tối dưới điểm cầm (tiếp xúc tay)
    _cast(ctx, _W([(-3, 16), (3, 16), (3, 19), (-3, 19)], a))

    # 2) cán gỗ: trụ, sáng trái, tối phải
    _fill(ctx, handle_w, wood)
    _outline(ctx, handle_w, OUTLINE, 1.4)
    _line(ctx, _W([(-1.4, 14), (-1.4, -26)], a), shade(wood, 1.35), 1.1, 0.9)
    _line(ctx, _W([(1.8, 14), (1.8, -26)], a), shade(wood, 0.6), 1.3, 0.9)
    _dot(ctx, *_P(0, 15, a), 2.8 * K, wood)
    _ring(ctx, *_P(0, 15, a), 2.8 * K, OUTLINE, 1.2)

    # dây quấn cán: màu viền kit, tối bên phải
    for y in (-6, 2, 10):
        _line(ctx, _W([(-3.2, y), (3.2, y)], a), cord, 1.6)
        _line(ctx, _W([(1.6, y), (3.2, y)], a), shade(cord, 0.6), 1.6)

    # 3) đầu rìu (cùng hàm biến đổi với bóng)
    _draw_head(ctx, a, origin, inner, state, ph)
