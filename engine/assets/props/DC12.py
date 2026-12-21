# -*- coding: utf-8 -*-
"""DC12 (mã tạm) - Đồ gốm: chum, vò, hũ, bình, ấm (đất nung / sành / men nâu / men ngọc / men lam).

Dùng cho P02 (P02-S01), P27 (T43-S02) và mọi cảnh "chum", "vò", "ấm", "đồ gốm", "hũ".
Chưa có mã trong Excel: chủ dự án cấp mã chính thức rồi đổi tên file. Vẽ hoàn toàn bằng code (cairo, cắt giấy 2D).
Hoa văn chỉ là băng ước lệ (vạch khắc, thừng in, cánh sen, sóng) - không chữ, không hiệu đề.
Gốc tọa độ = tâm đáy chạm đất. Đơn vị: 100 = 1,8 m (chum cao ~80 cm ≈ 46 đv; ấm ~20 cm ≈ 11 đv).
Nắng trên-trái, bóng lệch phải.

form: "chum" | "vo" | "hu" (hũ có nắp) | "binh" (bình cổ cao) | "am" (ấm có vòi, quai, nắp)
      | "nhom" (cụm chum + vò + hũ, cho góc bếp / kho).
men:  "dat" (đất nung đỏ, mộc) | "sanh" (sành xám nâu) | "nau" (men nâu bóng) | "ngoc" (men ngọc xanh)
      | "lam" (men trắng vẽ lam - thời Lê/Mạc về sau).
nap:  None = tự chọn (hũ/ấm có nắp; chum vò để ngỏ) | True | False. Chum có nắp = vung gỗ.
state: normal | broken (vỡ một mảng, vết nứt, mảnh vỡ dưới đất) | burning (vẽ như normal).
anim: idle | walk/run (được bê: lắc nhẹ) | attack (chao nghiêng như sắp đổ).
"""
import math
import random
import cairo

META = {"id": "DC12", "ten": "Đồ gốm: chum, vò, hũ, bình, ấm (mã tạm)", "length_m": 0.5,
        "kind": "prop", "provisional": True, "no_text": True,
        "forms": ["chum", "vo", "hu", "binh", "am", "nhom"], "men": ["dat", "sanh", "nau", "ngoc", "lam"]}

TAU = math.tau
OUTLINE = (0.10, 0.07, 0.05)
LW = 0.55
_S = {"lw": LW}  # nét viền co theo cỡ vật (ấm nhỏ không bị viền quá dày khi phóng to)
INSIDE = (0.14, 0.09, 0.06)
GLAZE = {  # (màu, tối, bóng?)
    "dat": ((0.76, 0.44, 0.27), (0.50, 0.26, 0.15), False),
    "sanh": ((0.56, 0.48, 0.39), (0.34, 0.28, 0.22), False),
    "nau": ((0.50, 0.31, 0.17), (0.27, 0.15, 0.08), True),
    "ngoc": ((0.63, 0.75, 0.60), (0.40, 0.53, 0.42), True),
    "lam": ((0.93, 0.92, 0.87), (0.68, 0.69, 0.68), True),
}
BLUE = (0.18, 0.30, 0.60)
# hồ sơ tiện (bán kính, y) từ đáy lên miệng
PROFILE = {
    "chum": [(13, 0), (18.5, -7), (22, -18), (21, -29), (16.5, -38), (12.5, -42.5), (14.2, -46)],
    "vo": [(6.5, 0), (10.5, -7), (11.5, -12), (9.5, -18), (5.0, -23), (4.4, -25), (6.0, -28)],
    "hu": [(6.0, 0), (8.6, -4), (9.0, -8), (8.0, -12), (5.6, -14.5), (5.2, -15.5)],
    "binh": [(5.6, 0), (5.0, -1.6), (8.6, -6), (10.0, -11), (7.6, -17), (3.4, -22), (3.0, -26), (5.4, -31)],
    "am": [(5.0, 0), (7.4, -3), (7.8, -6), (6.6, -9), (4.2, -10.6)],
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 1e-3), max(ry, 1e-3))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()


def _fs(ctx, src, lw=None):
    if isinstance(src, tuple):
        _c(ctx, src)
    else:
        ctx.set_source(src)
    ctx.fill_preserve()
    ctx.set_line_width(_S["lw"] if lw is None else lw * _S["lw"] / LW)
    _c(ctx, OUTLINE)
    ctx.stroke()


def _lighter(col, k=0.12):
    return tuple(min(1.0, c + k) for c in col)


def _smooth(ctx, pts):
    """Catmull-Rom qua các điểm (đã move_to điểm đầu)."""
    n = len(pts)
    for i in range(n - 1):
        p0 = pts[max(i - 1, 0)]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[min(i + 2, n - 1)]
        ctx.curve_to(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6,
                     p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, p2[0], p2[1])


def _body_path(ctx, prof):
    left = [(-r, y) for r, y in prof]
    right = [(r, y) for r, y in reversed(prof)]
    ctx.move_to(*left[0])
    _smooth(ctx, left)
    ctx.line_to(*right[0])
    _smooth(ctx, right)
    r0 = prof[0][0]
    ctx.curve_to(r0 * 0.6, 0.9, -r0 * 0.6, 0.9, -r0, 0)
    ctx.close_path()


def _r_at(prof, y):
    for (r1, y1), (r2, y2) in zip(prof, prof[1:]):
        if y2 <= y <= y1:
            t = (y - y1) / (y2 - y1) if y2 != y1 else 0
            return r1 + (r2 - r1) * t
    return prof[-1][0]


def _band(ctx, prof, y, col, a=1.0, lw=0.6, sag=0.22):
    r = _r_at(prof, y)
    ctx.move_to(-r * 0.98, y)
    ctx.curve_to(-r * 0.5, y + r * sag, r * 0.5, y + r * sag, r * 0.98, y)
    ctx.set_line_width(lw)
    _c(ctx, col, a)
    ctx.stroke()


def _decor(ctx, form, prof, men, col, dark):
    top = prof[-1][1]
    h = -top
    if men in ("dat", "sanh"):
        # băng thừng in + hai vạch khắc
        y = top + h * 0.30
        _band(ctx, prof, y - 1.2, dark, 0.8, 0.5)
        _band(ctx, prof, y + 1.6, dark, 0.8, 0.5)
        r = _r_at(prof, y)
        d = min(0.55, 0.045 * r)
        x = -r * 0.85
        while x < r * 0.85:
            _ell(ctx, x, y + 0.2 + 0.18 * r * (1 - (x / r) ** 2) * 0.9, d, d * 0.8)
            x += d * 3.6
        _c(ctx, dark, 0.75)
        ctx.fill()
        _band(ctx, prof, -h * 0.12, dark, 0.6, 0.45)
    elif men == "lam":
        y1 = top + h * 0.26
        _band(ctx, prof, y1 - 2.2, BLUE, 0.95, 0.6)
        _band(ctx, prof, y1 + 2.4, BLUE, 0.95, 0.6)
        r = _r_at(prof, y1)
        x = -r * 0.8
        while x < r * 0.82:  # băng cánh sen
            yy = y1 + 0.2 * r * (1 - (x / r) ** 2) * 0.9
            ctx.move_to(x - 1.1, yy + 1.8)
            ctx.curve_to(x - 1.1, yy - 0.6, x + 1.1, yy - 0.6, x + 1.1, yy + 1.8)
            x += 2.6
        ctx.set_line_width(0.5)
        _c(ctx, BLUE, 0.9)
        ctx.stroke()
        y2 = top + h * 0.58
        r = _r_at(prof, y2)
        x = -r * 0.8
        ctx.move_to(x, y2)
        while x < r * 0.78:  # sóng / mây cuộn
            ctx.curve_to(x + 0.9, y2 - 2.2, x + 2.8, y2 - 2.2, x + 3.2, y2)
            x += 3.2
        ctx.set_line_width(0.7)
        _c(ctx, BLUE, 0.85)
        ctx.stroke()
        _band(ctx, prof, -h * 0.10, BLUE, 0.95, 0.7)
    else:
        # men nâu / ngọc: hai vạch khắc chìm ở vai và chân
        _band(ctx, prof, top + h * 0.28, dark, 0.7, 0.5)
        _band(ctx, prof, top + h * 0.33, dark, 0.7, 0.5)
        _band(ctx, prof, -h * 0.10, dark, 0.6, 0.5)


def _vessel(ctx, form, men, nap, seed=0):
    col, dark, gloss = GLAZE.get(men, GLAZE["dat"])
    prof = PROFILE[form]
    rmax = max(r for r, _ in prof)
    top_r, top_y = prof[-1][0], prof[-1][1]
    # quai ấm (sau thân) - vẽ trước
    if form == "am":
        ctx.move_to(-6.6, -8.2)
        ctx.curve_to(-12.5, -9.5, -12.5, -1.5, -6.8, -2.4)
        ctx.set_line_width(1.3 + 2 * _S["lw"])
        _c(ctx, OUTLINE)
        ctx.stroke_preserve()
        ctx.set_line_width(1.3)
        _c(ctx, dark)
        ctx.stroke()
    g = cairo.LinearGradient(-rmax, 0, rmax, 0)
    g.add_color_stop_rgb(0, *col)
    g.add_color_stop_rgb(0.28, *_lighter(col, 0.10))
    g.add_color_stop_rgb(0.62, *col)
    g.add_color_stop_rgb(1, *dark)
    _body_path(ctx, prof)
    _fs(ctx, g)
    ctx.save()
    _body_path(ctx, prof)
    ctx.clip()
    if men == "sanh":
        rng = random.Random(seed + 5)
        for _ in range(16):
            _ell(ctx, rng.uniform(-rmax, rmax), rng.uniform(top_y, 0), 0.5, 0.4)
            _c(ctx, dark, 0.35)
            ctx.fill()
    _decor(ctx, form, prof, men, col, dark)
    # tóe sáng
    hx = -rmax * 0.48
    ctx.move_to(hx, top_y * 0.82)
    ctx.curve_to(hx - rmax * 0.10, top_y * 0.6, hx - rmax * 0.10, top_y * 0.35, hx + rmax * 0.02, top_y * 0.18)
    ctx.set_line_width(max(1.0, rmax * (0.16 if gloss else 0.10)))
    _c(ctx, (1.0, 0.98, 0.92), 0.55 if gloss else 0.18)
    ctx.stroke()
    if gloss:
        _ell(ctx, hx + rmax * 0.05, top_y * 0.72, rmax * 0.06, rmax * 0.04)
        _c(ctx, (1, 1, 1), 0.8)
        ctx.fill()
    # chân đế mộc (men không phủ hết chân)
    if men in ("nau", "ngoc", "lam"):
        r0 = prof[0][0]
        ctx.rectangle(-rmax, -max(1.2, -top_y * 0.05), rmax * 2, 3)
        _c(ctx, (0.72, 0.55, 0.38), 0.85)
        ctx.fill()
    ctx.restore()
    _body_path(ctx, prof)
    ctx.set_line_width(_S["lw"])
    _c(ctx, OUTLINE)
    ctx.stroke()
    # miệng
    ry = top_r * 0.28
    if form == "am":
        nap = True if nap is None else nap
    if form == "hu":
        nap = True if nap is None else nap
    if nap:
        if form == "chum":  # vung gỗ
            _ell(ctx, 0, top_y + 0.4, top_r * 1.12, ry * 1.1)
            _fs(ctx, (0.55, 0.38, 0.22))
            _ell(ctx, 0, top_y - 0.6, top_r * 1.12, ry * 1.1)
            _fs(ctx, (0.66, 0.47, 0.28))
            ctx.rectangle(-1.6, top_y - 3.4, 3.2, 2.8)
            _fs(ctx, (0.50, 0.34, 0.20), 0.45)
        else:  # nắp gốm có núm
            ctx.move_to(-top_r * 1.05, top_y + 0.3)
            ctx.curve_to(-top_r * 0.9, top_y - top_r * 0.55, top_r * 0.9, top_y - top_r * 0.55,
                         top_r * 1.05, top_y + 0.3)
            ctx.curve_to(top_r * 0.5, top_y + ry * 0.9, -top_r * 0.5, top_y + ry * 0.9, -top_r * 1.05, top_y + 0.3)
            ctx.close_path()
            g2 = cairo.LinearGradient(-top_r, 0, top_r, 0)
            g2.add_color_stop_rgb(0, *_lighter(col, 0.08))
            g2.add_color_stop_rgb(1, *dark)
            _fs(ctx, g2)
            _ell(ctx, 0, top_y - top_r * 0.48, top_r * 0.26, top_r * 0.2)
            _fs(ctx, col, 0.45)
    else:
        _ell(ctx, 0, top_y, top_r, ry)
        _fs(ctx, _lighter(col, 0.06))
        _ell(ctx, 0, top_y + ry * 0.15, top_r * 0.78, ry * 0.68)
        _c(ctx, INSIDE)
        ctx.fill()
    # vòi ấm (trước thân, bên phải)
    if form == "am":
        ctx.move_to(6.9, -6.5)
        ctx.curve_to(9.5, -6.8, 10.6, -9.0, 12.4, -11.6)
        ctx.line_to(13.6, -11.0)
        ctx.curve_to(12.6, -8.0, 11.0, -4.4, 7.2, -3.2)
        ctx.close_path()
        _fs(ctx, dark, 0.5)
    return rmax


def _broken(ctx, form, men, seed=4):
    prof = PROFILE[form]
    col, dark, _ = GLAZE.get(men, GLAZE["dat"])
    rng = random.Random(seed)
    top_y = prof[-1][1]
    rm = max(r for r, _ in prof)
    cx, cy = rm * 0.42, top_y * 0.42
    ctx.save()
    _body_path(ctx, prof)
    ctx.clip()
    pts = []
    for k in range(9):
        a = k / 9 * TAU
        rr = rm * rng.uniform(0.18, 0.34)
        pts.append((cx + rr * math.cos(a) * 1.1, cy + rr * math.sin(a)))
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _c(ctx, INSIDE)
    ctx.fill_preserve()
    ctx.set_line_width(0.6 * _S["lw"] / LW)
    _c(ctx, OUTLINE)
    ctx.stroke()
    # mép dày lộ sáng
    ctx.move_to(*pts[5])
    for p in pts[6:]:
        ctx.line_to(*p)
    ctx.set_line_width(0.8 * _S["lw"] / LW)
    _c(ctx, _lighter(col, 0.2), 0.9)
    ctx.stroke()
    # vết nứt
    for p in (pts[1], pts[4], pts[7]):
        x, y = p
        ctx.move_to(x, y)
        for _ in range(3):
            x += (x - cx) * rng.uniform(0.25, 0.5)
            y += (y - cy) * rng.uniform(0.25, 0.5) + rng.uniform(-1, 1)
            ctx.line_to(x, y)
        ctx.set_line_width(0.45 * _S["lw"] / LW)
        _c(ctx, OUTLINE, 0.85)
        ctx.stroke()
    ctx.restore()
    # mảnh vỡ dưới đất
    for (x, s, a) in ((rm + 3, 1.0, 0.3), (rm + 8.5, 0.7, -0.5), (rm + 1.5, 0.55, 1.2)):
        ctx.save()
        ctx.translate(x, -s * 1.2)
        ctx.rotate(a)
        ctx.scale(s * max(1.0, rm / 12), s * max(1.0, rm / 12))
        ctx.move_to(-2.6, 0.8)
        ctx.curve_to(-1.5, -1.6, 1.4, -1.8, 2.8, -0.4)
        ctx.line_to(1.2, 1.2)
        ctx.close_path()
        _fs(ctx, col, 0.4)
        ctx.restore()


def _shadow(ctx, r, x=0.0):
    _ell(ctx, x + r * 0.25, 0.4, r * 1.15, max(1.0, r * 0.16))
    _c(ctx, (0.05, 0.04, 0.03), 0.28)
    ctx.fill()


def _one(ctx, form, men, nap, broken, seed=0):
    prof = PROFILE[form]
    _S["lw"] = max(0.22, min(LW, 0.012 * (-prof[-1][1]) + 0.04))
    _vessel(ctx, form, men, nap, seed)
    if broken:
        _broken(ctx, form, men, seed + 4)


def draw(ctx, kit=None, anim="idle", ph=0.0, state="normal", form="chum", men="dat", nap=None):
    form = form if form in PROFILE or form == "nhom" else "chum"
    men = men if men in GLAZE else "dat"
    broken = state == "broken"
    layout = ([("chum", -16), ("vo", 13), ("hu", 30)] if form == "nhom" else [(form, 0)])
    for f, x in layout:  # bóng đứng yên dưới đất
        ctx.save()
        ctx.translate(x, 0)
        _shadow(ctx, max(r for r, _ in PROFILE[f]))
        ctx.restore()
    ctx.save()
    if anim in ("walk", "run"):
        ctx.translate(0, -1.0 * abs(math.sin(TAU * ph)))
        ctx.rotate((0.04 if anim == "walk" else 0.08) * math.sin(TAU * ph))
    elif anim == "attack":
        ctx.translate(6, 0)
        ctx.rotate(0.22 * math.sin(math.pi * min(1.0, ph * 1.4)))
        ctx.translate(-6, 0)
    if form == "nhom":
        for (f, x, m, sd) in (("chum", -16, "sanh" if men == "dat" else men, 1),
                              ("vo", 13, men, 2), ("hu", 30, "dat" if men == "sanh" else men, 3)):
            ctx.save()
            ctx.translate(x, 0)
            _one(ctx, f, m, nap if f != "hu" else (True if nap is None else nap), broken and f == "vo", sd)
            ctx.restore()
    else:
        _one(ctx, form, men, nap, broken)
    ctx.restore()
