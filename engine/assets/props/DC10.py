# -*- coding: utf-8 -*-
"""DC10 (mã tạm) - Bao lương thực: bao gạo / bao thóc, đứng lẻ hoặc chất đống.

Dùng cho 10 phim (cảnh "lương thực", "bao gạo", "thóc": kho lương, thuyền lương, đường vận lương).
Chưa có mã trong Excel: chủ dự án cấp mã chính thức rồi đổi tên file. Vẽ hoàn toàn bằng code (cairo, cắt giấy 2D).
Bao đan cói/gai hoặc bao vải buộc túm miệng; dạng ước lệ, không ghi chữ/dấu kho trên bao.
Gốc tọa độ = tâm đáy (bao lẻ) hoặc tâm đáy đống bao chạm đất. Đơn vị: 100 = 1,8 m (bao cao ~60 cm ≈ 33 đv).
Nắng trên-trái, bóng lệch phải.

form:     "bao" (một bao đứng, miệng buộc) | "mo" (bao mở miệng, lộ hạt) | "nam" (bao nằm ngang)
          | "dong" (đống bao chất tầng, n = số bao 2..10).
vat_lieu: "coi" (cói vàng) | "gai" (gai/đay nâu xám) | "vai" (vải mộc trắng ngà).
hat:      "gao" (gạo trắng) | "thoc" (thóc vàng) — thấy ở miệng bao mở hoặc khi bao rách.
n:        số bao cho form="dong" (mặc định 6).
state:    normal | broken (bao rách một góc, hạt đổ thành ụ dưới đất) | burning (bỏ qua, vẽ như normal).
anim:     idle | walk/run (bao được vác: lắc nhẹ) | attack (ném xuống: bẹp rồi nảy).
"""
import math
import random
import cairo

META = {"id": "DC10", "ten": "Bao lương thực: bao gạo / thóc, đống bao (mã tạm)", "length_m": 0.6,
        "kind": "prop", "provisional": True, "no_text": True,
        "forms": ["bao", "mo", "nam", "dong"], "vat_lieu": ["coi", "gai", "vai"]}

TAU = math.tau
OUTLINE = (0.10, 0.07, 0.05)
LIGHT = (1.0, 0.95, 0.82)
LW = 0.55
MAT = {  # (màu, tối, sợi)
    "coi": ((0.80, 0.68, 0.42), (0.55, 0.44, 0.25), (0.62, 0.50, 0.30)),
    "gai": ((0.62, 0.54, 0.42), (0.40, 0.34, 0.25), (0.48, 0.41, 0.31)),
    "vai": ((0.90, 0.86, 0.76), (0.66, 0.61, 0.52), (0.74, 0.69, 0.60)),
}
GRAIN = {"gao": ((0.97, 0.95, 0.88), (0.80, 0.77, 0.68)), "thoc": ((0.88, 0.70, 0.30), (0.66, 0.48, 0.17))}
ROPE = (0.45, 0.33, 0.20)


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


def _grad(x0, x1, col, dark):
    g = cairo.LinearGradient(x0, 0, x1, 0)
    g.add_color_stop_rgb(0, *[min(1.0, c * 1.10 + 0.03) for c in col])
    g.add_color_stop_rgb(0.5, *col)
    g.add_color_stop_rgb(1, *dark)
    return g


def _sack_path(ctx, w, h, squash=0.0, open_top=False):
    """bao đứng: đáy phẳng phình, thân tròn, cổ túm (hoặc miệng loe khi mở)."""
    hw = w / 2 * (1 + 0.12 * squash)
    h = h * (1 - 0.18 * squash)
    ctx.move_to(-hw * 0.78, 0)
    ctx.curve_to(-hw * 1.08, -h * 0.05, -hw * 1.12, -h * 0.55, -hw * 0.92, -h * 0.72)
    if open_top:
        ctx.curve_to(-hw * 0.80, -h * 0.84, -hw * 0.95, -h * 0.94, -hw * 0.98, -h * 0.98)
        ctx.line_to(hw * 0.98, -h * 0.98)
        ctx.curve_to(hw * 0.95, -h * 0.94, hw * 0.80, -h * 0.84, hw * 0.92, -h * 0.72)
    else:
        ctx.curve_to(-hw * 0.72, -h * 0.86, -hw * 0.22, -h * 0.84, -hw * 0.16, -h * 0.86)
        ctx.line_to(hw * 0.16, -h * 0.86)
        ctx.curve_to(hw * 0.22, -h * 0.84, hw * 0.72, -h * 0.86, hw * 0.92, -h * 0.72)
    ctx.curve_to(hw * 1.12, -h * 0.55, hw * 1.08, -h * 0.05, hw * 0.78, 0)
    ctx.close_path()
    return hw, h


def _weave(ctx, hw, h, fib, mat):
    """vân đan: hàng ngang cong theo thân (cói/gai) hoặc vài nếp vải."""
    if mat == "vai":
        for x0, x1 in ((-0.5, -0.35), (0.25, 0.45)):
            ctx.move_to(hw * x0, -h * 0.80)
            ctx.curve_to(hw * (x0 - 0.1), -h * 0.55, hw * (x1 - 0.1), -h * 0.30, hw * x1, -h * 0.08)
            ctx.set_line_width(0.4)
            _c(ctx, fib, 0.6)
            ctx.stroke()
        return
    for k in range(1, 9):
        y = -h * k / 9.5
        bulge = 0.18 * math.sin(math.pi * k / 9.5)
        ctx.move_to(-hw * 1.1, y)
        ctx.curve_to(-hw * 0.4, y + h * bulge * 0.3, hw * 0.4, y + h * bulge * 0.3, hw * 1.1, y)
        ctx.set_line_width(0.28)
        _c(ctx, fib, 0.55)
        ctx.stroke()
    for k in range(-4, 5):
        x = hw * k / 4.6
        ctx.move_to(x * 0.9, -h * 0.05)
        ctx.line_to(x * 0.8, -h * 0.75)
        ctx.set_line_width(0.15)
        _c(ctx, fib, 0.35)
        ctx.stroke()


def _sack(ctx, w, h, mat, hat, open_top=False, squash=0.0, torn=False, seed=0):
    col, dark, fib = MAT.get(mat, MAT["coi"])
    ctx.save()
    hw, hh = _sack_path(ctx, w, h, squash, open_top)
    _fs(ctx, _grad(-hw, hw, col, dark))
    ctx.save()
    _sack_path(ctx, w, h, squash, open_top)
    ctx.clip()
    _weave(ctx, hw, hh, fib, mat)
    # khối: mặt phải tối, vệt sáng trái, bóng đáy
    _ell(ctx, hw * 0.65, -hh * 0.4, hw * 0.55, hh * 0.55)
    _c(ctx, dark, 0.28)
    ctx.fill()
    _ell(ctx, -hw * 0.5, -hh * 0.52, hw * 0.22, hh * 0.25)
    _c(ctx, LIGHT, 0.22)
    ctx.fill()
    ctx.rectangle(-hw * 1.2, -hh * 0.10, hw * 2.4, hh * 0.12)
    _c(ctx, (0, 0, 0), 0.12)
    ctx.fill()
    ctx.restore()
    if open_top:
        gc, gd = GRAIN.get(hat, GRAIN["gao"])
        _ell(ctx, 0, -hh * 0.98, hw * 0.98, hh * 0.09)
        _fs(ctx, dark, 0.45)
        ctx.move_to(-hw * 0.86, -hh * 0.98)
        ctx.curve_to(-hw * 0.5, -hh * 1.10, hw * 0.4, -hh * 1.12, hw * 0.86, -hh * 0.98)
        ctx.curve_to(hw * 0.4, -hh * 0.93, -hw * 0.4, -hh * 0.93, -hw * 0.86, -hh * 0.98)
        ctx.close_path()
        _c(ctx, gc)
        ctx.fill()
        rng = random.Random(7 + seed)
        for _ in range(26):
            x = rng.uniform(-hw * 0.7, hw * 0.7)
            y = -hh * 1.0 - rng.uniform(0, hh * 0.06) * (1 - abs(x) / hw)
            _ell(ctx, x, y, 0.45, 0.22)
            _c(ctx, gd, 0.8)
            ctx.fill()
        # mép bao cuộn ra ngoài
        ctx.move_to(-hw * 0.98, -hh * 0.98)
        ctx.curve_to(-hw * 0.6, -hh * 0.92, hw * 0.6, -hh * 0.92, hw * 0.98, -hh * 0.98)
        ctx.set_line_width(1.0)
        _c(ctx, col)
        ctx.stroke()
    else:
        # túm cổ + dây buộc + chỏm bao xòe
        ny = -hh * 0.86
        ctx.move_to(-hw * 0.16, ny)
        ctx.curve_to(-hw * 0.30, ny - hh * 0.08, -hw * 0.34, ny - hh * 0.14, -hw * 0.26, ny - hh * 0.17)
        ctx.line_to(hw * 0.30, ny - hh * 0.17)
        ctx.curve_to(hw * 0.36, ny - hh * 0.13, hw * 0.28, ny - hh * 0.07, hw * 0.16, ny)
        ctx.close_path()
        _fs(ctx, _grad(-hw * 0.3, hw * 0.3, col, dark), 0.45)
        for k in range(-2, 3):
            ctx.move_to(k * hw * 0.06, ny - hh * 0.02)
            ctx.line_to(k * hw * 0.11, ny - hh * 0.16)
            ctx.set_line_width(0.2)
            _c(ctx, fib, 0.7)
            ctx.stroke()
        ctx.rectangle(-hw * 0.2, ny - hh * 0.035, hw * 0.4, hh * 0.05)
        _fs(ctx, ROPE, 0.35)
        ctx.move_to(hw * 0.18, ny - hh * 0.01)
        ctx.curve_to(hw * 0.32, ny + hh * 0.04, hw * 0.36, ny + hh * 0.08, hw * 0.30, ny + hh * 0.12)
        ctx.set_line_width(0.6)
        _c(ctx, ROPE)
        ctx.stroke()
    if torn:
        gc, gd = GRAIN.get(hat, GRAIN["gao"])
        tx, ty = hw * 0.62, -hh * 0.20
        rng = random.Random(11 + seed)
        pts = []
        ca, sa = math.cos(0.5), math.sin(0.5)
        for k in range(14):                              # vết rách dài chéo, mép sờn không đều
            a = TAU * k / 14
            r = rng.uniform(0.7, 1.15)
            u, v = 1.5 * r * math.cos(a), 4.6 * r * math.sin(a)
            pts.append((tx + u * ca - v * sa * 0.35, ty + u * sa * 0.35 + v * ca))
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        ctx.close_path()
        _fs(ctx, gc, 0.4)
        for _ in range(7):                               # hạt trong lỗ và rơi xuống
            _ell(ctx, tx + rng.uniform(-1.4, 1.4), ty + rng.uniform(-1.6, 1.6), 0.45, 0.22)
            _c(ctx, gd)
            ctx.fill()
        for k in range(4):
            _ell(ctx, tx + 0.8 + 0.5 * k, ty + 3.5 + k * 1.6, 0.4, 0.2)
            _c(ctx, gc)
            ctx.fill()
    ctx.restore()


def _pile(ctx, x, w, hat, seed=3):
    """ụ hạt đổ dưới đất."""
    gc, gd = GRAIN.get(hat, GRAIN["gao"])
    ctx.move_to(x - w, 0)
    ctx.curve_to(x - w * 0.5, -w * 0.12, x - w * 0.2, -w * 0.38, x + w * 0.1, -w * 0.36)
    ctx.curve_to(x + w * 0.4, -w * 0.30, x + w * 0.7, -w * 0.10, x + w, 0)
    ctx.close_path()
    _fs(ctx, _grad(x - w, x + w, gc, gd), 0.4)
    rng = random.Random(seed)
    for _ in range(18):
        u = rng.uniform(-0.9, 0.9)
        y = -rng.uniform(0, 0.30) * w * (1 - abs(u))
        _ell(ctx, x + u * w, y, 0.45, 0.22)
        _c(ctx, gd, 0.8)
        ctx.fill()
    # hạt lăn tản ra
    for _ in range(10):
        _ell(ctx, x + rng.uniform(-1.4, 1.5) * w, -0.25, 0.4, 0.2)
        _c(ctx, gc)
        ctx.fill()


def _shadow(ctx, w, x=0.0):
    ctx.save()
    ctx.translate(x + w * 0.12, 0.2)
    ctx.scale(w * 0.62, max(1.2, w * 0.06))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.25)
    ctx.fill()


def _lying(ctx, w, h, mat, hat, torn=False):
    """bao nằm ngang: thân thuôn, đầu buộc bên phải."""
    col, dark, fib = MAT.get(mat, MAT["coi"])
    L, D = h * 1.05, w * 0.72
    ctx.move_to(-L * 0.5, 0)
    ctx.curve_to(-L * 0.60, -D * 0.1, -L * 0.60, -D * 0.9, -L * 0.48, -D)
    ctx.curve_to(-L * 0.1, -D * 1.08, L * 0.25, -D * 1.02, L * 0.38, -D * 0.82)
    ctx.curve_to(L * 0.44, -D * 0.66, L * 0.44, -D * 0.46, L * 0.42, -D * 0.40)
    ctx.curve_to(L * 0.44, -D * 0.30, L * 0.42, -D * 0.12, L * 0.36, 0)
    ctx.close_path()
    _fs(ctx, _grad(-L * 0.6, L * 0.45, col, dark))
    for k in range(1, 7):
        x = -L * 0.5 + k * L * 0.13
        ctx.move_to(x, -D * 0.02)
        ctx.curve_to(x - 1.0, -D * 0.4, x - 1.0, -D * 0.7, x, -D * 0.98)
        ctx.set_line_width(0.25 if mat != "vai" else 0.0)
        _c(ctx, fib, 0.5)
        ctx.stroke()
    _ell(ctx, -L * 0.18, -D * 0.78, L * 0.2, D * 0.12)
    _c(ctx, LIGHT, 0.2)
    ctx.fill()
    # chỏm buộc
    ctx.move_to(L * 0.40, -D * 0.52)
    ctx.line_to(L * 0.56, -D * 0.66)
    ctx.line_to(L * 0.58, -D * 0.22)
    ctx.line_to(L * 0.40, -D * 0.30)
    ctx.close_path()
    _fs(ctx, col, 0.45)
    ctx.rectangle(L * 0.40, -D * 0.52, 1.4, D * 0.24)
    _fs(ctx, ROPE, 0.35)
    if torn:
        _pile(ctx, L * 0.62, w * 0.35, hat)


def draw(ctx, kit=None, anim="idle", ph=0.0, state="normal", form="bao", vat_lieu="coi", hat="gao", n=6):
    ph = ph % 1.0
    W, H = 26.0, 33.0
    torn = state == "broken"
    ctx.save()
    squash = 0.0
    if anim in ("walk", "run"):
        ctx.rotate((0.04 if anim == "walk" else 0.07) * math.sin(TAU * ph))
    elif anim == "attack":
        s = math.sin(math.pi * ph)
        squash = max(0.0, s) if ph < 0.5 else 0.0
        ctx.translate(0, -3.0 * max(0.0, math.sin(TAU * ph)) if ph >= 0.5 else 0.0)
    if form == "nam":
        _shadow(ctx, H * 1.1)
        _lying(ctx, W, H, vat_lieu, hat, torn)
    elif form == "dong":
        n = max(2, min(10, int(n)))
        # xếp tầng: hàng dưới nhiều bao, mỗi tầng ít đi một
        rows, left = [], n
        base = 1
        while base * (base + 1) // 2 < n:
            base += 1
        k = base
        while left > 0:
            m = min(k, left)
            rows.append(m)
            left -= m
            k -= 1
        span = rows[0] * W * 0.86
        _shadow(ctx, span)
        for r, m in enumerate(rows):
            y = -r * H * 0.62
            x0 = -(m - 1) * W * 0.86 / 2
            for i in range(m):
                ctx.save()
                ctx.translate(x0 + i * W * 0.86, y)
                ctx.scale(1, 0.9)
                if r == len(rows) - 1 and i == m - 1 and form == "dong":
                    _sack(ctx, W, H, vat_lieu, hat, open_top=False, seed=r * 7 + i)
                else:
                    _lying(ctx, W * 1.02, H * 0.84, vat_lieu, hat) if r < len(rows) - 1 else \
                        _sack(ctx, W, H, vat_lieu, hat, seed=r * 7 + i)
                ctx.restore()
        if torn:
            _pile(ctx, span * 0.55, W * 0.45, hat)
    else:
        _shadow(ctx, W)
        _sack(ctx, W, H, vat_lieu, hat, open_top=(form == "mo"), squash=squash, torn=torn)
        if torn:
            _pile(ctx, W * 0.72, W * 0.42, hat)
    ctx.restore()
