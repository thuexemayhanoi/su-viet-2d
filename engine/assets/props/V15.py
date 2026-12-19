# -*- coding: utf-8 -*-
"""V15 - Kích (halberd) theo phong cách cắt giấy 2D, vẽ bằng cairo.
Gốc (0,0) = chỗ cầm tay; cán hướng sang phải; mũi đâm tới x ≈ +106.
Dài 2,4 m ≈ 133 đơn vị (100 = 1,8 m). Ánh sáng từ trên-trái.
Bóng đổ là một lớp đồng nhất (push_group) lệch xuống-phải, không chồng alpha.
tod ("sang" | "trua" | "chieu") đổi độ lệch bóng, độ đậm bóng và màu ánh rim."""
import math
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix, OUTLINE

META = {"id": "V15", "ten": "Kích", "length_m": 2.4, "kind": "weapon"}

TAU = math.tau
WOOD = (0.45, 0.30, 0.15)
WOOD_HI = (0.66, 0.50, 0.30)
WOOD_LO = (0.26, 0.16, 0.07)
GRIP = (0.22, 0.14, 0.07)
IRON = (0.72, 0.73, 0.76)
IRON_HI = (0.94, 0.95, 0.97)
IRON_LO = (0.38, 0.40, 0.46)
SHADOW = (0.05, 0.03, 0.02)
FLAME_O = (1.0, 0.50, 0.10)
FLAME_I = (1.0, 0.92, 0.45)
FLAME_R = (0.95, 0.25, 0.05)

TOD = {
    "sang":  {"off": (6.0, 1.5), "a": 0.22, "rim": (1.00, 0.80, 0.55)},
    "trua":  {"off": (2.5, 4.0), "a": 0.28, "rim": (1.00, 0.97, 0.90)},
    "chieu": {"off": (7.0, 1.0), "a": 0.22, "rim": (1.00, 0.62, 0.30)},
}


# ---------------------------------------------------------------- hình học
def _qb(p0, c, p2, t):
    u = 1.0 - t
    return (u * u * p0[0] + 2 * u * t * c[0] + t * t * p2[0],
            u * u * p0[1] + 2 * u * t * c[1] + t * t * p2[1])


def _curve(p0, c, p2, n):
    return [_qb(p0, c, p2, i / float(n)) for i in range(n + 1)]


def _motion(anim, ph):
    """Dịch chuyển (dx, dy) và xoay (rad) của cả vũ khí theo hoạt ảnh."""
    s = math.sin(TAU * ph)
    if anim == "attack":
        return 9.0 * max(0.0, s), 0.0, 0.0
    if anim in ("walk", "run"):
        amp = 0.05 if anim == "walk" else 0.09
        return 0.0, 1.2 * abs(s), amp * s
    if anim == "idle":
        return 0.0, 0.6 * s, 0.015 * s
    return 0.0, 0.0, 0.0


# ---------------------------------------------------------------- nét vẽ cơ bản
def _path(ctx, pts):
    ctx.new_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)


def _fill(ctx, pts, rgb, sil, lw=1.5, outline=True):
    """Tô vùng. sil=True: chỉ vẽ bóng (đen, không chi tiết)."""
    _path(ctx, pts)
    ctx.close_path()
    if sil:
        ctx.set_source_rgb(0, 0, 0)
        ctx.fill_preserve()
        ctx.set_line_width(2.0)
        ctx.stroke()
        return
    ctx.set_source_rgb(*rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        ctx.set_source_rgb(*OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _stroke(ctx, pts, w, rgb, sil, outline=False):
    """Vệt nét. outline=True vẽ viền nâu trước rồi tô màu."""
    ctx.set_line_cap(1)
    ctx.set_line_join(1)
    if sil:
        _path(ctx, pts)
        ctx.set_source_rgb(0, 0, 0)
        ctx.set_line_width(w + 2.0)
        ctx.stroke()
        return
    if outline:
        _path(ctx, pts)
        ctx.set_source_rgb(*OUTLINE)
        ctx.set_line_width(w + 2.4)
        ctx.stroke()
    _path(ctx, pts)
    ctx.set_source_rgb(*rgb)
    ctx.set_line_width(w)
    ctx.stroke()


def _hi(ctx, pts, w, rgb, sil):
    """Vệt sáng/tối không viền, chỉ ở lượt vẽ chính."""
    if sil:
        return
    _stroke(ctx, pts, w, rgb, False, outline=False)


def _disc(ctx, x, y, r, rgb, sil):
    if sil:
        ctx.arc(x, y, r, 0, TAU)
        ctx.set_source_rgb(0, 0, 0)
        ctx.fill()
    else:
        _circle(ctx, x, y, r, rgb)


# ---------------------------------------------------------------- các bộ phận
def _shaft(ctx, x0, x1, sil, cfg):
    _stroke(ctx, [(x0, 0), (x1, 0)], 5.6, WOOD, sil, outline=True)
    if sil:
        return
    rim = cfg["rim"]
    _hi(ctx, [(x0 + 2, -1.8), (x1 - 2, -1.8)], 1.2, mix(WOOD_HI, rim, 0.35), sil)  # sáng trên
    _hi(ctx, [(x0 + 2, 1.9), (x1 - 2, 1.9)], 1.1, WOOD_LO, sil)                    # tối dưới
    _hi(ctx, [(x0 + 6, 0.4), (x1 - 8, 0.4)], 0.6, shade(WOOD, 0.8), sil)           # vân gỗ


def _grip(ctx, x0, x1, sil):
    _stroke(ctx, [(x0, 0), (x1, 0)], 7.0, GRIP, sil, outline=True)
    if sil:
        return
    _hi(ctx, [(x0 + 1, -2.6), (x1 - 1, -2.6)], 1.0, mix(GRIP, (1, 1, 1), 0.18), sil)
    x = x0 + 2.0
    while x < x1 - 1:
        _hi(ctx, [(x, -3.4), (x, 3.4)], 1.0, (0.72, 0.62, 0.42), sil)  # dây quấn cán
        x += 4.0


def _tassel(ctx, cloth, ph, sil, burnt, cfg):
    """Cờ tua buông từ ống đồng, đung đưa theo ph; ba sợi có sắc độ."""
    sway = 3.5 * math.sin(TAU * ph)
    col = shade(cloth, 0.5) if burnt else cloth
    for k in range(3):
        p = (60.0 + k * 1.2, 4.0)
        q = (66.0 + k * 2.2 + sway, 24.0 + k * 2.0)
        _stroke(ctx, [p, q], 2.8, col, sil, outline=True)
        if not sil and not burnt:
            lit = mix(cloth, cfg["rim"], 0.35)
            _hi(ctx, [(p[0] + 0.6, p[1]), (q[0] - 0.6, q[1] - 0.6)], 0.9, lit, sil)
            _hi(ctx, [(p[0] + 1.2, p[1] + 1.2), (q[0] + 0.2, q[1] + 1.0)], 0.9, shade(cloth, 0.6), sil)


def _blade(ctx, sil, cfg):
    """Lưỡi chém cong kiểu kích: mặt sáng ngoài, mặt tối trong, sống lưỡi sáng."""
    outer = _curve((58.0, -5.0), (80.0, -56.0), (102.0, -28.0), 12)
    inner = _curve((102.0, -28.0), (78.0, -22.0), (60.0, -3.0), 8)
    _fill(ctx, outer + inner[1:], IRON, sil, lw=1.7)
    if sil:
        return
    rim = cfg["rim"]
    # mảng tối phía trong lưỡi
    band = _curve((100.0, -27.0), (79.0, -20.0), (60.0, -3.0), 8)
    band_up = _curve((60.0, -3.0), (74.0, -24.0), (100.0, -27.0), 8)
    _fill(ctx, band + band_up[1:], IRON_LO, False, outline=False)
    # sống lưỡi sáng dọc mép ngoài
    edge = [(x, y - 1.6) for (x, y) in outer[2:-1]]
    _stroke(ctx, edge, 1.4, mix(IRON_HI, rim, 0.3), False)
    _circle(ctx, 86.0, -38.0, 1.1, IRON_HI, outline=False)


def _hook(ctx, sil, cfg):
    """Ngạnh móc phụ phía sau, cong xuống-sau."""
    pts = [(46.0, 3.0), (57.0, 3.0), (46.0, 13.0), (34.0, 27.0), (24.0, 31.0), (36.0, 20.0)]
    _fill(ctx, pts, IRON, sil, lw=1.5)
    if not sil:
        _hi(ctx, [(47.0, 5.0), (35.0, 20.0)], 1.0, mix(IRON_HI, cfg["rim"], 0.3), sil)
        _fill(ctx, [(46.0, 8.0), (34.0, 24.0), (38.0, 20.0)], IRON_LO, False, outline=False)


def _spear(ctx, sil):
    """Mũi đâm thẳng phía trước, nửa dưới tối."""
    _fill(ctx, [(57.0, -4.0), (57.0, 4.0), (106.0, 0.0)], IRON, sil, lw=1.4)
    if not sil:
        _fill(ctx, [(57.0, 0.5), (57.0, 4.0), (106.0, 0.0)], IRON_LO, False, outline=False)
        _hi(ctx, [(62.0, -1.4), (98.0, -0.3)], 1.1, IRON_HI, sil)


def _ferrule(ctx, kit, sil):
    """Ống tra đồng với đai và điểm sáng."""
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    bronze = mix(trim, (0.55, 0.38, 0.12), 0.45)
    _fill(ctx, [(44.0, -5.0), (58.0, -5.0), (58.0, 5.0), (44.0, 5.0)], bronze, sil, lw=1.5)
    if not sil:
        _hi(ctx, [(45.5, -3.4), (56.5, -3.4)], 1.0, mix(bronze, (1, 1, 1), 0.35), sil)
        _hi(ctx, [(45.5, 2.8), (56.5, 2.8)], 1.0, shade(bronze, 0.6), sil)
        _hi(ctx, [(51.0, -5.0), (51.0, 5.0)], 1.0, shade(bronze, 0.65), sil)


def _glow(ctx, ph):
    f = 0.5 + 0.5 * math.sin(TAU * ph * 2)
    for i in range(5):
        r = 30 - i * 5 + 2.0 * f
        ctx.set_source_rgba(FLAME_O[0], FLAME_O[1], FLAME_O[2], 0.07 + 0.02 * i)
        ctx.arc(80.0, -10.0, r, 0, TAU)
        ctx.fill()


def _flames(ctx, ph):
    for cx, cy, seed in ((86.0, -28.0, 0.0), (74.0, 18.0, 1.7), (94.0, -14.0, 2.9)):
        f = math.sin(TAU * ph * 2 + seed)
        tip = (cx + 1.5 * f, cy - 12.0 - 3.0 * f)
        _fill(ctx, [tip, (cx + 7.0, cy + 2.0), (cx, cy + 6.0), (cx - 7.0, cy + 2.0)], FLAME_R, False, outline=False)
        _fill(ctx, [(tip[0], tip[1] + 3), (cx + 4.5, cy + 1.5), (cx, cy + 3.5), (cx - 4.5, cy + 1.5)], FLAME_O, False, outline=False)
        _disc(ctx, cx, cy + 0.5, 2.6 + f, FLAME_I, False)


def _head(ctx, kit, sil, ph, state, cfg):
    cloth = hex2rgb(kit.get("mau_co", "#B71C1C"))
    burnt = state == "burning"
    _tassel(ctx, cloth, ph, sil, burnt, cfg)
    _hook(ctx, sil, cfg)
    _blade(ctx, sil, cfg)
    _spear(ctx, sil)
    _ferrule(ctx, kit, sil)
    if burnt and not sil:
        _glow(ctx, ph)
        _flames(ctx, ph)


# ---------------------------------------------------------------- toàn bộ vũ khí
def _body(ctx, kit, sil, ph, state, cfg):
    if state == "broken":
        _shaft(ctx, -35.0, 4.0, sil, cfg)
        _grip(ctx, -9.0, 2.0, sil)
        _disc(ctx, -35.0, 0.0, 2.6, WOOD, sil)
        ctx.save()
        ctx.translate(10.0, 9.0)
        ctx.rotate(0.22)
        _shaft(ctx, 8.0, 48.0, sil, cfg)
        _head(ctx, kit, sil, ph, state, cfg)
        ctx.restore()
        if not sil:
            _hi(ctx, [(3.0, -2.6), (6.0, 2.6)], 1.5, WOOD_LO, sil)  # vết gãy
        return
    _shaft(ctx, -35.0, 48.0, sil, cfg)
    _grip(ctx, -9.0, 9.0, sil)
    _disc(ctx, -35.0, 0.0, 2.6, WOOD, sil)
    _head(ctx, kit, sil, ph, state, cfg)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal", tod="trua"):
    """Vẽ kích. Gốc = chỗ cầm tay, hướng sang phải.
    anim: idle | attack | walk | run. state: normal | burning | broken.
    tod: sang | trua | chieu (đổi bóng đổ và ánh rim)."""
    cfg = TOD.get(tod, TOD["trua"])
    if state not in ("normal", "burning", "broken"):
        state = "normal"
    ph = ph % 1.0
    dx, dy, rot = _motion(anim, ph)
    ox, oy = cfg["off"]

    ctx.save()
    ctx.translate(dx, dy)
    ctx.rotate(rot)

    # bóng đổ: vẽ cả vũ khí vào group rồi phủ một lần với alpha, nên không bị đậm chồng
    ctx.push_group()
    ctx.save()
    ctx.translate(ox, oy)
    _body(ctx, kit, True, ph, state, cfg)
    ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(cfg["a"])

    # thân chính với viền, mặt sáng/tối và ánh rim
    _body(ctx, kit, False, ph, state, cfg)

    ctx.restore()
