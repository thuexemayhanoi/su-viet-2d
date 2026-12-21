# -*- coding: utf-8 -*-
"""DC11 (mã tạm) - Bia đá: tấm bia đứng trên đế khối / lưng rùa / cắm đất.

Dùng cho P01 (T01-S06), P22 (P22-S04, T35-S03) và mọi cảnh "bia", "văn bia", "bia đá".
Chưa có mã trong Excel: chủ dự án cấp mã chính thức rồi đổi tên file. Vẽ hoàn toàn bằng code (cairo, cắt giấy 2D).
KHÔNG khắc chữ: mặt bia để trơn, chỉ có diềm hoa văn ước lệ (viền kép, mặt trời - mây ở trán bia,
sóng nước ở chân bia). Không bịa văn bia, không mô phỏng chữ Hán/Nôm.
Gốc tọa độ = tâm đáy đế chạm đất. Đơn vị: 100 = 1,8 m (bia cao ~1,6–1,8 m kể cả đế).
Nắng trên-trái, bóng lệch phải; bề dày bia lộ bên phải.

dang:   "tron" (trán bia cong vòm) | "nhon" (trán bia nhọn hình lá đề) | "vuong" (đầu bằng có mũ bia).
de:     "khoi" (đế khối đá hai bậc) | "rua" (đế rùa đội bia) | "dat" (cắm thẳng xuống đất, có ụ đất cỏ).
mau:    "xanh" (đá xanh) | "xam" (đá xám) | "nau" (sa thạch nâu).
cu:     True = bia cũ: rêu, địa y, vết nứt nhỏ, màu sẫm hơn.
hoa_van: True (mặc định) diềm khắc ước lệ | False = mặt bia trơn hoàn toàn.
state:  normal | broken (gãy ngang thân, nửa trên đổ nằm bên phải, đá vụn) | burning (vẽ như normal).
anim:   idle | walk/run/attack (bia đứng yên; attack = rung nhẹ như bị va).
"""
import math
import random
import cairo

META = {"id": "DC11", "ten": "Bia đá: trơn / diềm ước lệ, đế khối - rùa - đất (mã tạm)", "length_m": 0.9,
        "kind": "prop", "provisional": True, "no_text": True,
        "dang": ["tron", "nhon", "vuong"], "de": ["khoi", "rua", "dat"], "mau": ["xanh", "xam", "nau"]}

TAU = math.tau
OUTLINE = (0.10, 0.07, 0.05)
LW = 0.6
STONE = {  # (mặt, tối, rất tối/bề dày)
    "xanh": ((0.56, 0.61, 0.61), (0.40, 0.45, 0.46), (0.29, 0.33, 0.34)),
    "xam": ((0.66, 0.65, 0.61), (0.49, 0.48, 0.45), (0.36, 0.35, 0.33)),
    "nau": ((0.72, 0.62, 0.49), (0.55, 0.46, 0.35), (0.41, 0.34, 0.26)),
}
MOSS = (0.36, 0.47, 0.22)
W, H = 44.0, 64.0          # bề ngang, chiều cao thân (tới vai bia)
TH = 6.0                   # bề dày bia nhìn nghiêng


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 1e-3), max(ry, 1e-3))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()


def _fs(ctx, src, lw=LW):
    if isinstance(src, tuple):
        _c(ctx, src)
    else:
        ctx.set_source(src)
    ctx.fill_preserve()
    ctx.set_line_width(lw)
    _c(ctx, OUTLINE)
    ctx.stroke()


def _lighter(col, k=0.12):
    return tuple(min(1.0, c + k) for c in col)


def _stele_path(ctx, dang, i=0.0, dx=0.0, dy=0.0):
    """viền ngoài tấm bia (i = thụt vào để vẽ diềm). Đáy tại y=0."""
    hw = W / 2 - i
    top = -H + i * 0.6
    ctx.move_to(dx - hw, dy - i * 0.6)
    ctx.line_to(dx - hw, dy + top)
    if dang == "tron":
        r = hw
        ctx.curve_to(dx - hw, dy + top - r * 0.62, dx - hw * 0.55, dy + top - r * 0.62 - 2,
                     dx, dy + top - r * 0.64 - 2)
        ctx.curve_to(dx + hw * 0.55, dy + top - r * 0.62 - 2, dx + hw, dy + top - r * 0.62,
                     dx + hw, dy + top)
    elif dang == "nhon":
        ctx.curve_to(dx - hw * 1.02, dy + top - 9, dx - hw * 0.40, dy + top - 15, dx, dy + top - 22 + i * 0.4)
        ctx.curve_to(dx + hw * 0.40, dy + top - 15, dx + hw * 1.02, dy + top - 9, dx + hw, dy + top)
    else:  # vuong: đầu bằng
        ctx.line_to(dx + hw, dy + top)
    ctx.line_to(dx + hw, dy - i * 0.6)
    ctx.close_path()


def _top_y(dang):
    return -H - {"tron": W / 2 * 0.64 + 2, "nhon": 22, "vuong": 0}[dang]


def _groove(ctx, col_dark, col_light, lw=0.7):
    """nét khắc chìm: mép trên-trái tối, mép dưới-phải sáng (nắng trên-trái)."""
    path = ctx.copy_path()
    ctx.save()
    ctx.translate(0.35, 0.35)
    ctx.new_path()
    ctx.append_path(path)
    ctx.set_line_width(lw)
    _c(ctx, col_light, 0.85)
    ctx.stroke()
    ctx.restore()
    ctx.new_path()
    ctx.append_path(path)
    ctx.set_line_width(lw)
    _c(ctx, col_dark, 0.9)
    ctx.stroke()


def _scroll(ctx, x, y, s, flip):
    """xoắn mây ước lệ."""
    f = -1 if flip else 1
    ctx.move_to(x, y)
    ctx.curve_to(x + f * 3 * s, y - 2.5 * s, x + f * 6.5 * s, y - 0.5 * s, x + f * 5.5 * s, y + 1.8 * s)
    ctx.curve_to(x + f * 4.8 * s, y + 3.2 * s, x + f * 3.0 * s, y + 2.6 * s, x + f * 3.4 * s, y + 1.2 * s)


def _decor(ctx, dang, stone, rng):
    face, dark, deep = stone
    light = _lighter(face, 0.16)
    # viền kép
    _stele_path(ctx, dang, i=3.0)
    _groove(ctx, deep, light, 0.8)
    _stele_path(ctx, dang, i=4.6)
    _groove(ctx, deep, light, 0.5)
    # trán bia: vạch ngăn + mặt trời giữa hai cụm mây
    ty = -H + (10.5 if dang == "vuong" else 6.5)
    ctx.move_to(-W / 2 + 4.6, ty)
    ctx.line_to(W / 2 - 4.6, ty)
    _groove(ctx, deep, light, 0.6)
    sr = 2.4 if dang == "vuong" else 3.2
    sy = -H + 5.6 if dang == "vuong" else -H - 4.5
    _ell(ctx, 0, sy, sr, sr)
    _groove(ctx, deep, light, 0.7)
    for k in range(8):
        a = k / 8 * TAU
        ctx.move_to(sr * 1.3 * math.cos(a), sy + sr * 1.3 * math.sin(a))
        ctx.line_to(sr * 1.68 * math.cos(a), sy + sr * 1.68 * math.sin(a))
    _groove(ctx, deep, light, 0.45)
    for side in (-1, 1):
        k = 0.8 if dang == "vuong" else 1.0
        _scroll(ctx, side * 6.5 * k, sy + 1.0 * k, 1.15 * k, side < 0)
        _scroll(ctx, side * 12.0 * k, sy + 2.6 * k, 0.95 * k, side < 0)
        _groove(ctx, deep, light, 0.55)
    # chân bia: diềm sóng nước
    by = -7.0
    ctx.move_to(-W / 2 + 4.6, by)
    ctx.line_to(W / 2 - 4.6, by)
    _groove(ctx, deep, light, 0.6)
    x = -W / 2 + 6.0
    while x < W / 2 - 7.5:
        ctx.move_to(x, by + 4.2)
        ctx.curve_to(x + 0.6, by + 1.2, x + 3.4, by + 1.2, x + 3.6, by + 3.4)
        x += 4.2
    _groove(ctx, deep, light, 0.5)


def _texture(ctx, dang, stone, rng, cu):
    face, dark, deep = stone
    ctx.save()
    _stele_path(ctx, dang)
    ctx.clip()
    for _ in range(26 if not cu else 40):
        x = rng.uniform(-W / 2, W / 2)
        y = rng.uniform(_top_y(dang), 0)
        r = rng.uniform(0.3, 0.9)
        _ell(ctx, x, y, r, r * 0.8)
        _c(ctx, deep if rng.random() < 0.6 else _lighter(face, 0.2), 0.22)
        ctx.fill()
    if cu:
        # vệt ố chảy dọc + rêu chân bia + địa y
        for _ in range(4):
            x = rng.uniform(-W / 2 + 3, W / 2 - 3)
            ctx.move_to(x, _top_y(dang) + 6)
            ctx.curve_to(x + 1.5, -H * 0.6, x - 1.2, -H * 0.4, x + 0.6, -H * 0.15)
            ctx.set_line_width(rng.uniform(1.2, 2.4))
            _c(ctx, deep, 0.16)
            ctx.stroke()
        for _ in range(9):
            x = rng.uniform(-W / 2, W / 2)
            y = rng.uniform(-9, 0)
            _ell(ctx, x, y, rng.uniform(2.0, 4.5), rng.uniform(1.2, 2.6))
            _c(ctx, MOSS, 0.55)
            ctx.fill()
        for _ in range(7):
            x = rng.uniform(-W / 2, W / 2)
            y = rng.uniform(_top_y(dang), -H * 0.5)
            _ell(ctx, x, y, rng.uniform(1.0, 2.2), rng.uniform(0.8, 1.6))
            _c(ctx, (0.78, 0.76, 0.52), 0.45)
            ctx.fill()
        # vết nứt nhỏ
        x, y = W / 2 - 2, -H * 0.72
        ctx.move_to(x, y)
        for _ in range(4):
            x -= rng.uniform(2.5, 4.0)
            y += rng.uniform(-1.5, 2.5)
            ctx.line_to(x, y)
        ctx.set_line_width(0.55)
        _c(ctx, OUTLINE, 0.75)
        ctx.stroke()
    ctx.restore()


def _stele(ctx, dang, stone, cu, hoa_van, seed=11):
    face, dark, deep = stone
    if cu:
        face = tuple(c * 0.9 for c in face)
        dark = tuple(c * 0.9 for c in dark)
    rng = random.Random(seed)
    tdx, tdy = TH, -TH * 0.38
    # bề dày (đùn khối) bên phải
    _stele_path(ctx, dang, dx=tdx, dy=tdy)
    _fs(ctx, deep)
    for f in (0.75, 0.5, 0.25):
        _stele_path(ctx, dang, dx=tdx * f, dy=tdy * f)
        _c(ctx, deep)
        ctx.fill()
    # mặt bia
    g = cairo.LinearGradient(-W / 2, _top_y(dang), W / 2, 0)
    g.add_color_stop_rgb(0, *_lighter(face, 0.10))
    g.add_color_stop_rgb(0.55, *face)
    g.add_color_stop_rgb(1, *dark)
    _stele_path(ctx, dang)
    _fs(ctx, g)
    _texture(ctx, dang, (face, dark, deep), rng, cu)
    if hoa_van:
        _decor(ctx, dang, (face, dark, deep), rng)
    # mũ bia cho dáng vuông
    if dang == "vuong":
        ctx.rectangle(-W / 2 - 3, -H - 6, W + 6, 6)
        _fs(ctx, dark)
        ctx.move_to(-W / 2 - 3, -H - 6)
        ctx.line_to(-W / 2 - 3 + TH, -H - 6 - TH * 0.38)
        ctx.line_to(W / 2 + 3 + TH, -H - 6 - TH * 0.38)
        ctx.line_to(W / 2 + 3, -H - 6)
        ctx.close_path()
        _fs(ctx, _lighter(face, 0.08))
        ctx.move_to(W / 2 + 3, -H - 6)
        ctx.line_to(W / 2 + 3 + TH, -H - 6 - TH * 0.38)
        ctx.line_to(W / 2 + 3 + TH, -H - TH * 0.38)
        ctx.line_to(W / 2 + 3, -H)
        ctx.close_path()
        _fs(ctx, deep)
    # vệt sáng mép trái
    ctx.move_to(-W / 2 + 1.2, -2)
    ctx.line_to(-W / 2 + 1.2, -H + 2)
    ctx.set_line_width(0.9)
    _c(ctx, (1.0, 0.97, 0.88), 0.35)
    ctx.stroke()


def _base_khoi(ctx, stone):
    face, dark, deep = stone
    for (bw, y0, bh) in ((W + 22, 0, 7), (W + 12, -7, 6)):
        ctx.rectangle(-bw / 2, y0 - bh, bw, bh)
        g = cairo.LinearGradient(-bw / 2, 0, bw / 2, 0)
        g.add_color_stop_rgb(0, *_lighter(face, 0.06))
        g.add_color_stop_rgb(1, *dark)
        _fs(ctx, g)
        ctx.move_to(-bw / 2, y0 - bh)
        ctx.line_to(-bw / 2 + TH, y0 - bh - TH * 0.38)
        ctx.line_to(bw / 2 + TH, y0 - bh - TH * 0.38)
        ctx.line_to(bw / 2, y0 - bh)
        ctx.close_path()
        _fs(ctx, _lighter(face, 0.14))
        ctx.move_to(bw / 2, y0 - bh)
        ctx.line_to(bw / 2 + TH, y0 - bh - TH * 0.38)
        ctx.line_to(bw / 2 + TH, y0 - TH * 0.38)
        ctx.line_to(bw / 2, y0)
        ctx.close_path()
        _fs(ctx, deep)
    return -13.0


def _base_rua(ctx, stone):
    face, dark, deep = stone
    # chân sau, chân trước
    for (x, s) in ((26, 1), (-24, -1)):
        ctx.move_to(x - 5, -6)
        ctx.curve_to(x - 6, -1, x - 5, 0, x - 1, 0)
        ctx.line_to(x + 6 * s if s > 0 else x + 4, 0)
        ctx.curve_to(x + 7, -2, x + 6, -5, x + 4, -7)
        ctx.close_path()
        _fs(ctx, dark)
    # đầu rùa vươn trái
    ctx.move_to(-30, -9)
    ctx.curve_to(-36, -12, -43, -13, -47, -10)
    ctx.curve_to(-50, -7, -48, -2, -43, -2)
    ctx.curve_to(-38, -2, -33, -3, -29, -4)
    ctx.close_path()
    _fs(ctx, face)
    _ell(ctx, -44.5, -8.6, 1.0, 1.0)
    _c(ctx, OUTLINE)
    ctx.fill()
    ctx.move_to(-48.5, -5.5)
    ctx.line_to(-45.5, -5.0)
    ctx.set_line_width(0.5)
    ctx.stroke()
    # mai rùa
    g = cairo.LinearGradient(-36, -24, 36, 0)
    g.add_color_stop_rgb(0, *_lighter(face, 0.12))
    g.add_color_stop_rgb(1, *dark)
    ctx.move_to(-36, -4)
    ctx.curve_to(-36, -18, -20, -25, 2, -25)
    ctx.curve_to(24, -25, 38, -18, 38, -4)
    ctx.curve_to(20, -1, -18, -1, -36, -4)
    ctx.close_path()
    _fs(ctx, g)
    # vảy mai: hàng lục giác ước lệ
    for (x, y) in ((-24, -10), (-12, -11), (14, -11), (26, -10), (-18, -17), (20, -17)):
        ctx.save()
        ctx.translate(x, y)
        ctx.move_to(-4.5, 0)
        for k in range(1, 6):
            a = k / 6 * TAU
            ctx.line_to(-4.5 * math.cos(a), 2.6 * math.sin(a))
        ctx.close_path()
        ctx.restore()
        ctx.set_line_width(0.5)
        _c(ctx, deep, 0.8)
        ctx.stroke()
    ctx.move_to(-35, -5)
    ctx.curve_to(-18, -2.5, 20, -2.5, 37, -5)
    ctx.set_line_width(0.7)
    _c(ctx, deep)
    ctx.stroke()
    return -16.0


def _base_dat(ctx, rng):
    ctx.move_to(-W / 2 - 12, 0)
    ctx.curve_to(-W / 2 - 6, -6, W / 2 + 4, -7, W / 2 + 14, 0)
    ctx.close_path()
    _fs(ctx, (0.50, 0.40, 0.27))
    for _ in range(9):
        x = rng.uniform(-W / 2 - 8, W / 2 + 10)
        for k in (-1, 0, 1):
            ctx.move_to(x, -1.5)
            ctx.line_to(x + k * 1.6, -5.5 - abs(k) * -1.0)
        ctx.set_line_width(0.7)
        _c(ctx, (0.33, 0.46, 0.20))
        ctx.stroke()


def _break_line(rng, y0):
    pts = []
    x = -W / 2 - 4
    while x < W / 2 + TH + 6:
        pts.append((x, y0 + rng.uniform(-2.5, 2.5) + (x * 0.12)))
        x += rng.uniform(3.0, 5.5)
    pts.append((W / 2 + TH + 8, y0 + (W / 2) * 0.12))
    return pts


def _clip_side(ctx, pts, below=True):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    if below:
        ctx.line_to(pts[-1][0], 20)
        ctx.line_to(pts[0][0], 20)
    else:
        ctx.line_to(pts[-1][0], -200)
        ctx.line_to(pts[0][0], -200)
    ctx.close_path()


def _shadow(ctx, w, x=4.0):
    _ell(ctx, x, 0.5, w / 2, 2.4)
    _c(ctx, (0.05, 0.04, 0.03), 0.28)
    ctx.fill()


def draw(ctx, kit=None, anim="idle", ph=0.0, state="normal", dang="tron", de="khoi", mau="xanh",
         cu=False, hoa_van=True):
    dang = dang if dang in ("tron", "nhon", "vuong") else "tron"
    de = de if de in ("khoi", "rua", "dat") else "khoi"
    stone = STONE.get(mau, STONE["xanh"])
    if cu:
        stone = tuple(tuple(c * 0.92 for c in col) for col in stone)
    rng = random.Random(1101)
    ctx.save()
    if anim == "attack":
        ctx.translate(0.8 * math.sin(TAU * ph * 6), 0)
    broken = state == "broken"
    _shadow(ctx, (W + 30) if de != "rua" else 92, 5.0)
    if broken:
        _shadow(ctx, H * 0.6, W / 2 + 34)
    if de == "khoi":
        y0 = _base_khoi(ctx, stone)
    elif de == "rua":
        y0 = _base_rua(ctx, stone)
    else:
        y0 = 0.0
    ctx.save()
    ctx.translate(0, y0)
    if broken:
        pts = _break_line(random.Random(77), -H * 0.52)
        ctx.save()
        _clip_side(ctx, pts, True)
        ctx.clip()
        _stele(ctx, dang, stone, cu, hoa_van)
        ctx.restore()
        # mép gãy (chỉ trong phạm vi mặt + bề dày bia)
        ctx.save()
        _stele_path(ctx, dang)
        _stele_path(ctx, dang, dx=TH, dy=-TH * 0.38)
        ctx.rectangle(-W / 2, -H, W + TH, H)
        ctx.clip()
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        ctx.set_line_width(0.9)
        _c(ctx, OUTLINE)
        ctx.stroke()
        ctx.restore()
    else:
        _stele(ctx, dang, stone, cu, hoa_van)
    ctx.restore()
    if de == "dat":
        _base_dat(ctx, rng)
    if broken:
        # nửa trên đổ nằm bên phải, đá vụn
        ctx.save()
        cut = H * 0.52
        ctx.translate(W / 2 + 16 - cut + TH, -W / 2 - TH * 0.9)
        ctx.rotate(math.pi / 2 - 0.05)
        ctx.save()
        _clip_side(ctx, pts, False)
        ctx.clip()
        _stele(ctx, dang, stone, cu, hoa_van)
        ctx.restore()
        ctx.restore()
        for (x, r) in ((W / 2 + 6, 2.6), (W / 2 + 10, 1.8), (-W / 2 - 8, 2.0), (W / 2 + 40, 1.6)):
            ctx.move_to(x - r, 0)
            ctx.line_to(x - r * 0.4, -r * 1.1)
            ctx.line_to(x + r * 0.8, -r * 0.8)
            ctx.line_to(x + r, 0)
            ctx.close_path()
            _fs(ctx, stone[1], 0.45)
    ctx.restore()
