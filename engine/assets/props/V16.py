# -*- coding: utf-8 -*-
"""V16 - Kiếm cong Mông Cổ (thế kỷ 13), vẽ bằng cairo theo kiểu cắt giấy.

Gốc tọa độ = điểm cầm (chuôi). Lưỡi hướng sang phải khi góc quay = 0.
Đơn vị: 100 = 1,8 m. Ánh sáng chính từ trên-trái: mặt trên/trái sáng,
mặt dưới/phải tối, bóng đổ xuống phải. Bóng được gom vào một nhóm (push_group)
rồi áp alpha một lần, nên các mảnh chồng lên nhau không cộng dồn độ đậm.
Không máu me, không chữ Latin. Chỉ dùng math và cairo (qua engine.rig)."""
import math
from engine.rig import OUTLINE, hex2rgb, shade, mix

TAU = math.tau

META = {
    "id": "V16",
    "ten": "Kiếm cong Mông Cổ",
    "length_m": 0.9,
    "kind": "weapon",
    "engine_type": "saber",
    "pham_vi": "Cận",
    "phe": "Mông Cổ",
    "thoi_ky": "thế kỷ 13",
}

STEEL = (0.74, 0.76, 0.80)
BRASS = (0.66, 0.56, 0.34)
LEATHER = (0.27, 0.17, 0.10)
CORD = (0.14, 0.09, 0.05)
BLADE_X0 = 5.0
BLADE_LEN = 38.0
BOW = 8.0
WIDTH0 = 6.4
N = 18
SHADOW_RGB = (0.16, 0.09, 0.04)   # bóng ấm, không đen thuần
SHADOW_SOFT = (3.6, 6.0, 0.10)    # lớp mờ ngoài: dx, dy, alpha
SHADOW_CORE = (2.4, 4.2, 0.26)    # lớp đậm trong
CONTACT = (1.2, 1.8, 0.30)        # bóng tiếp xúc nhỏ, sát chuôi
LIGHT_RGB = (1.0, 0.98, 0.92)     # ánh sáng ấm từ trên-trái


# ---------------------------------------------------------------- tiện ích nội bộ
# sh: True = chế độ bóng (tô một màu SHADOW_RGB đặc, không viền, không mảng phụ).
def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _rgb(rgb, sh):
    return SHADOW_RGB if sh else rgb


def _fill(ctx, pts, rgb, sh):
    _path(ctx, pts)
    c = _rgb(rgb, sh)
    ctx.set_source_rgba(c[0], c[1], c[2], 1.0)
    ctx.fill()


def _outline(ctx, pts, sh, lw=1.6):
    if sh:
        return
    _path(ctx, pts)
    ctx.set_line_width(lw)
    ctx.set_line_join(1)
    ctx.set_source_rgba(OUTLINE[0], OUTLINE[1], OUTLINE[2], 1.0)
    ctx.stroke()


def _disc(ctx, x, y, r, rgb, sh, lw=1.6, edge=True):
    ctx.arc(x, y, r, 0, TAU)
    c = _rgb(rgb, sh)
    ctx.set_source_rgba(c[0], c[1], c[2], 1.0)
    if sh or not edge or lw <= 0:
        ctx.fill()
        return
    ctx.fill_preserve()
    ctx.set_line_width(lw)
    ctx.set_source_rgba(OUTLINE[0], OUTLINE[1], OUTLINE[2], 1.0)
    ctx.stroke()


def _line(ctx, pts, rgb, w, sh, a=1.0):
    if len(pts) < 2:
        return
    ctx.set_line_cap(1)
    ctx.set_line_width(w)
    c = _rgb(rgb, sh)
    ctx.set_source_rgba(c[0], c[1], c[2], 1.0 if sh else a)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.stroke()


def _facet(ctx, pts, rgb, sh, a=1.0):
    """Mảng phụ đổ khối (sáng/tối), không viền; bỏ qua khi vẽ bóng."""
    if sh:
        return
    _path(ctx, pts)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.fill()


def _guard_pts(cx, cy, rx, ry, t0, t1, n=10):
    return [(cx + rx * math.cos(t0 + (t1 - t0) * i / n),
             cy + ry * math.sin(t0 + (t1 - t0) * i / n)) for i in range(n + 1)]


# ---------------------------------------------------------------- hình học lưỡi
def _frames(tmax):
    """Mẫu dọc lưỡi: (x, y, nx, ny, w). n hướng về phía sống (dưới)."""
    out = []
    for i in range(N + 1):
        t = tmax * i / N
        x = BLADE_X0 + BLADE_LEN * t
        y = -BOW * math.sin(0.8 * math.pi * t)
        dx = BLADE_LEN
        dy = -BOW * 0.8 * math.pi * math.cos(0.8 * math.pi * t)
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L, dx / L
        w = WIDTH0 * (1.0 - t) ** 0.85
        out.append((x, y, nx, ny, w))
    return out


def _angle(anim, ph):
    """Góc quay (độ) của cả thanh kiếm. Âm = mũi hếch lên."""
    ph = ph % 1.0
    if anim in ("slash", "attack", "chem"):
        if ph < 0.3:
            return -110 + 20 * (ph / 0.3)
        if ph < 0.55:
            k = (ph - 0.3) / 0.25
            return -90 + 150 * k * k
        k = (ph - 0.55) / 0.45
        return 60 - 170 * k
    if anim == "dead":
        return 85.0
    if anim in ("walk", "run"):
        return -18 + 6 * math.sin(TAU * ph)
    return 4 * math.sin(TAU * ph)


# ---------------------------------------------------------------- dựng hình
def _render(ctx, kit, ph, state, sh):
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    trim_dark = shade(trim, 0.7)
    trim_lit = mix(trim, LIGHT_RGB, 0.45)
    broken = state == "broken"
    burning = state == "burning"

    frames = _frames(0.62 if broken else 1.0)
    sp = [(x + nx * w * 0.7, y + ny * w * 0.7) for x, y, nx, ny, w in frames]   # sống (dưới)
    cen = [(x + nx * w * 0.2, y + ny * w * 0.2) for x, y, nx, ny, w in frames]
    ed = [(x - nx * w * 0.3, y - ny * w * 0.3) for x, y, nx, ny, w in frames]   # cạnh sắc (trên)
    xe, ye = frames[-1][0], frames[-1][1]
    jag = [(xe + 2.5, ye - 1.0), (xe + 1.0, ye + 1.2), (xe + 3.2, ye + 1.8)] if broken else []
    blade_pts = sp + jag + ed[::-1]

    blade_col = mix(STEEL, (1.0, 0.6, 0.3), 0.35) if burning else STEEL

    # Ánh nung đỏ cam khi burning (chỉ vật thật)
    if burning and not sh:
        flick = 0.5 + 0.5 * math.sin(TAU * ph * 2)
        ctx.set_line_cap(1)
        ctx.set_line_width(10)
        ctx.set_source_rgba(1.0, 0.45, 0.10, 0.22 + 0.14 * flick)
        _path_open = cen
        ctx.move_to(*cen[0])
        for p in cen[1:]:
            ctx.line_to(*p)
        ctx.stroke()

    # Lưỡi: mặt tối phía sống, dải sáng phía cạnh sắc, gờ giữa, điểm sáng
    _fill(ctx, blade_pts, blade_col, sh)
    if not sh:
        _facet(ctx, sp + cen[::-1], shade(blade_col, 0.55), sh)
        _facet(ctx, ed + cen[::-1], mix(blade_col, LIGHT_RGB, 0.5), sh, 0.9)
        _line(ctx, ed[1:-2], (1.0, 1.0, 1.0), 1.4, sh, 1.0)
        _line(ctx, cen[2:-4], mix(blade_col, (1, 1, 1), 0.5), 0.9, sh, 0.75)
        _line(ctx, sp[2:-3], shade(blade_col, 0.4), 0.7, sh, 0.6)
        gi = int(N * 0.35)
        _disc(ctx, cen[gi][0] - 0.5, cen[gi][1] - 0.6, 1.1, (1, 1, 1), sh, lw=0, edge=False)
    _outline(ctx, blade_pts, sh)

    # Chắn tay đồng cong: cung dày hơn, nửa trên sáng, nửa dưới tối
    outer = _guard_pts(2.8, 0.0, 3.4, 7.2, math.pi, 3 * math.pi, 14)
    inner = _guard_pts(2.8, 0.0, 2.2, 5.0, 3 * math.pi, math.pi, 14)
    guard = outer + inner
    _fill(ctx, guard, BRASS, sh)
    if not sh:
        low = _guard_pts(2.8, 0.0, 3.4, 7.2, 0.0, math.pi, 14)
        _facet(ctx, low + _guard_pts(2.8, 0.0, 2.2, 5.0, math.pi, 0.0, 14), shade(BRASS, 0.7), sh)
        hi = _guard_pts(2.8, -0.4, 3.0, 6.4, math.pi, 2 * math.pi, 12)
        _facet(ctx, hi, mix(BRASS, LIGHT_RGB, 0.35), sh, 0.85)
        _line(ctx, _guard_pts(2.8, 0.0, 3.0, 6.4, 0.45 * math.pi, 0.9 * math.pi, 6), trim_lit, 1.0, sh, 0.7)
    _outline(ctx, guard, sh, lw=1.4)

    # Chuôi bọc da: nửa tối phía dưới, dây quấn chéo, mép bo nhẹ
    grip = [(-10.0, -2.8), (0.0, -3.0), (0.0, 3.0), (-10.0, 2.8)]
    _fill(ctx, grip, LEATHER, sh)
    if not sh:
        _facet(ctx, [(-10.0, 0.4), (0.0, 0.2), (0.0, 3.0), (-10.0, 2.8)], shade(LEATHER, 0.55), sh, 0.8)
        _facet(ctx, [(-10.0, -2.8), (0.0, -3.0), (0.0, -1.0), (-10.0, -1.1)], shade(LEATHER, 1.4), sh, 0.8)
    _outline(ctx, grip, sh, lw=1.2)
    for i in range(6):
        gx = -9.4 + i * 1.8
        _line(ctx, [(gx, -2.8), (gx + 1.4, 2.8)], CORD, 1.1, sh, 0.9)
    _line(ctx, [(-9.6, -1.6), (-0.4, -1.6)], shade(LEATHER, 1.3), 0.7, sh, 0.6)

    # Đốc đồng: vành có mặt tối và điểm sáng ở góc trên-trái
    sway = 2.0 * math.sin(TAU * ph)
    _line(ctx, [(-10.0, 0.0), (-13.5, 0.0)], BRASS, 2.2, sh)
    _disc(ctx, -14.5, 0.0, 3.0, shade(BRASS, 0.8), sh, lw=1.3)
    if not sh:
        _disc(ctx, -15.3, -0.9, 1.8, mix(BRASS, LIGHT_RGB, 0.5), sh, lw=0, edge=False)
        _disc(ctx, -17.6, 0.0, 2.4, BRASS, sh, lw=1.2)

    # Dây tua và nút: tua dày hơn, có sọc sáng để đọc được ở cỡ nhỏ
    knot = (-18.5 + sway, 14.0)
    _line(ctx, [(-16.5, 2.4), (-17.5 + sway * 0.5, 7.5), knot], CORD, 1.4, sh)
    for dx in (-2.0, -0.7, 0.7, 2.0):
        strand = [knot, (knot[0] + dx + sway * 0.3, knot[1] + 10.0)]
        _line(ctx, strand, trim_dark, 1.5, sh)
        if dx > 0 and not sh:
            _line(ctx, strand, trim_lit, 0.7, sh, 0.8)
    _disc(ctx, knot[0], knot[1], 2.4, trim, sh, lw=1.2)
    if not sh:
        _disc(ctx, knot[0] - 0.7, knot[1] - 0.7, 0.8, trim_lit, sh, lw=0, edge=False)


def _shadow_layer(ctx, rot, kit, ph, state, dx, dy, alpha):
    """Gom bóng vào một nhóm rồi áp alpha một lần: không cộng dồn khi các mảnh chồng nhau."""
    ctx.push_group()
    ctx.save()
    ctx.translate(dx, dy)
    ctx.rotate(rot)
    _render(ctx, kit, ph, state, True)
    ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ kiếm cong Mông Cổ. Gốc = chuôi cầm tay; lưỡi hướng phải.

    kit: quân phục; dùng mau_vien (dây tua) làm chuẩn trang trí.
    anim: idle | walk | run | slash | attack | chem | dead.
    state: normal | burning | broken.
    Hàm không đọc file, không mạng, không random; chi phí vẽ nhỏ (dưới 50 ms).
    """
    rot = math.radians(_angle(anim, ph))
    ctx.save()
    # Bóng tiếp xúc nhỏ sát chuôi (lệch xuống phải, không xoay theo ánh sáng)
    _shadow_layer(ctx, rot, kit, ph, state, CONTACT[0], CONTACT[1], CONTACT[2])
    # Hai lớp bóng ấm lệch xuống phải theo ánh sáng chính trên-trái
    _shadow_layer(ctx, rot, kit, ph, state, SHADOW_SOFT[0], SHADOW_SOFT[1], SHADOW_SOFT[2])
    _shadow_layer(ctx, rot, kit, ph, state, SHADOW_CORE[0], SHADOW_CORE[1], SHADOW_CORE[2])
    # Kiếm thật
    ctx.save()
    ctx.rotate(rot)
    _render(ctx, kit, ph, state, False)
    ctx.restore()
    ctx.restore()
