# -*- coding: utf-8 -*-
"""DC13 (mã tạm) - Nến và chân nến: một cây nến, chân nến cao, đôi chân nến bàn thờ, cụm nến trên khay.

Dùng cho P28 (T44-S06), P34 (T54-S07) và mọi cảnh "nến", "ánh nến", "chân nến", "bàn thờ".
Chưa có mã trong Excel: chủ dự án cấp mã chính thức rồi đổi tên file. Vẽ hoàn toàn bằng code (cairo, cắt giấy 2D).
Dạng ước lệ: nến sáp (ngà/đỏ), chân nến đồng / gỗ sơn son / gốm; không chữ, không hoa văn tôn giáo cụ thể.
Gốc tọa độ = tâm đáy chạm mặt bàn (form "doi": tâm giữa hai chân nến).
Đơn vị: 100 = 1,8 m (nến ~15 cm ≈ 8 đv; chân nến ~45 cm ≈ 25 đv). Ngọn lửa là nguồn sáng: quầng ấm
(tắt bằng glow=False khi engine tự chiếu sáng). Tông lửa và cách lay giống DC07 (đèn dầu).

form:   "nen" (một cây nến trên đĩa nhỏ) | "chan_nen" (chân nến cao cắm nến) | "doi" (đôi chân nến, cách 30 đv)
        | "cum" (ba cây nến cao thấp trên khay gỗ).
vat_lieu (chân nến): "dong" (đồng vàng sẫm) | "go" (gỗ sơn son) | "gom" (gốm men nâu).
mau_nen: "nga" (sáp ngà) | "do" (nến đỏ, dịp Tết/giỗ).
glow:   True = vẽ quầng sáng ấm quanh ngọn lửa.
state:  normal (đang cháy) | broken (đã tắt: bấc đen, khói mảnh) | burning (lửa to, chập chờn).
anim:   idle/walk/run/attack chỉ đổi nhịp lửa lay (walk/run nghiêng ngọn lửa ra sau).
"""
import math
import cairo

META = {"id": "DC13", "ten": "Nến, chân nến, đôi chân nến, cụm nến (mã tạm)", "length_m": 0.5,
        "kind": "prop", "provisional": True, "no_text": True,
        "forms": ["nen", "chan_nen", "doi", "cum"], "vat_lieu": ["dong", "go", "gom"]}

TAU = math.tau
OUTLINE = (0.10, 0.07, 0.05)
LW = 0.3
WAX = {"nga": ((0.96, 0.92, 0.80), (0.78, 0.71, 0.56)), "do": ((0.80, 0.16, 0.12), (0.52, 0.08, 0.07))}
HOLDER = {  # (màu, tối, sáng)
    "dong": ((0.70, 0.54, 0.26), (0.44, 0.31, 0.13), (0.96, 0.84, 0.52)),
    "go": ((0.62, 0.17, 0.11), (0.36, 0.08, 0.05), (0.86, 0.42, 0.30)),
    "gom": ((0.50, 0.31, 0.17), (0.27, 0.15, 0.08), (0.80, 0.62, 0.44)),
}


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


def _hgrad(x0, x1, col, dark, light):
    g = cairo.LinearGradient(x0, 0, x1, 0)
    g.add_color_stop_rgb(0, *col)
    g.add_color_stop_rgb(0.25, *light)
    g.add_color_stop_rgb(0.55, *col)
    g.add_color_stop_rgb(1, *dark)
    return g


def _glow(ctx, fx, fy, big):
    r = 24.0 * big
    rg = cairo.RadialGradient(fx, fy - 1.5, 0.5, fx, fy - 1.5, r)
    rg.add_color_stop_rgba(0, 1.0, 0.82, 0.45, 0.45)
    rg.add_color_stop_rgba(0.35, 1.0, 0.70, 0.30, 0.16)
    rg.add_color_stop_rgba(1, 1.0, 0.60, 0.20, 0.0)
    ctx.arc(fx, fy - 1.5, r, 0, TAU)
    ctx.set_source(rg)
    ctx.fill()


def _flame(ctx, fx, fy, ph, anim, big, seed=0.0):
    fl = 1.0 + 0.12 * math.sin(TAU * (ph * 2.0 + seed)) + 0.06 * math.sin(TAU * ph * 5.0 + 1.3 + seed * 4)
    lean = 0.4 * math.sin(TAU * (ph * 3.0 + seed))
    if anim in ("walk", "run"):
        lean -= 1.0 if anim == "walk" else 1.8
    h = 3.4 * fl * big
    for k, (w, col, a) in enumerate(((0.95, (1.0, 0.55, 0.12), 0.85), (0.62, (1.0, 0.80, 0.30), 0.95),
                                      (0.30, (1.0, 0.97, 0.80), 1.0))):
        hh = h * (1.0 - 0.22 * k)
        ctx.move_to(fx - w * big, fy)
        ctx.curve_to(fx - w * big, fy - hh * 0.45, fx + lean * 0.6, fy - hh * 0.75, fx + lean, fy - hh)
        ctx.curve_to(fx + lean * 0.5 + w * 0.4, fy - hh * 0.6, fx + w * big, fy - hh * 0.35, fx + w * big, fy)
        ctx.close_path()
        _c(ctx, col, a)
        ctx.fill()


def _smoke(ctx, fx, fy, ph):
    for k in range(3):
        u = (ph + k / 3.0) % 1.0
        ctx.move_to(fx, fy)
        ctx.curve_to(fx + 1.2 * math.sin(u * 6), fy - 4 - 6 * u, fx - 1.0, fy - 6 - 8 * u, fx + 0.6, fy - 9 - 10 * u)
        ctx.set_line_width(0.3)
        ctx.set_source_rgba(0.75, 0.75, 0.78, 0.35 * (1 - u))
        ctx.stroke()


def _candle(ctx, x, y, h, w, wax, lit):
    """thân nến (đáy tại x,y); trả về chân ngọn lửa."""
    col, dark = wax
    light = tuple(min(1.0, c + 0.10) for c in col)
    top = y - h
    ctx.move_to(x - w / 2, y)
    ctx.line_to(x - w / 2, top + 0.5)
    ctx.curve_to(x - w / 4, top + 0.1, x + w / 4, top + 0.9, x + w / 2, top + 0.4)
    ctx.line_to(x + w / 2, y)
    ctx.close_path()
    _fs(ctx, _hgrad(x - w / 2, x + w / 2, col, dark, light))
    # giọt sáp chảy
    for (dx, dl) in ((-w * 0.42, h * 0.22), (w * 0.30, h * 0.12)):
        ctx.move_to(x + dx - 0.35, top + 0.4)
        ctx.line_to(x + dx - 0.35, top + dl)
        ctx.arc_negative(x + dx, top + dl, 0.35, math.pi, 0)
        ctx.line_to(x + dx + 0.35, top + 0.4)
        ctx.close_path()
        _c(ctx, light)
        ctx.fill()
    # bấc
    ctx.move_to(x, top + 0.4)
    ctx.line_to(x + 0.15, top - 0.9)
    ctx.set_line_width(0.28)
    _c(ctx, (0.12, 0.10, 0.08) if not lit else (0.30, 0.22, 0.14))
    ctx.stroke()
    return x + 0.15, top - 0.6


def _dish(ctx, x, y, r, mat):
    col, dark, light = HOLDER[mat]
    ctx.move_to(x - r, y - 1.0)
    ctx.curve_to(x - r * 0.8, y + 0.2, x + r * 0.8, y + 0.2, x + r, y - 1.0)
    ctx.close_path()
    _fs(ctx, _hgrad(x - r, x + r, col, dark, light))
    _ell(ctx, x, y - 1.0, r, r * 0.22)
    _fs(ctx, light)


def _stand(ctx, x, mat):
    """chân nến cao ~25 đv; trả về y miệng cắm nến."""
    col, dark, light = HOLDER[mat]
    g = _hgrad(x - 6, x + 6, col, dark, light)
    # đế loe hai tầng
    ctx.move_to(x - 6.2, 0)
    ctx.curve_to(x - 6.0, -1.8, x - 3.2, -2.4, x - 2.6, -4.2)
    ctx.line_to(x + 2.6, -4.2)
    ctx.curve_to(x + 3.2, -2.4, x + 6.0, -1.8, x + 6.2, 0)
    ctx.close_path()
    _fs(ctx, g)
    _ell(ctx, x, -0.1, 6.2, 0.6)
    ctx.set_line_width(LW)
    _c(ctx, OUTLINE)
    ctx.stroke()
    # thân có đốt
    ctx.rectangle(x - 0.9, -20.5, 1.8, 16.5)
    _fs(ctx, _hgrad(x - 0.9, x + 0.9, col, dark, light))
    for (yy, r) in ((-6.0, 1.9), (-12.5, 2.3), (-18.0, 1.7)):
        _ell(ctx, x, yy, r, 1.05)
        _fs(ctx, _hgrad(x - r, x + r, col, dark, light))
    # đĩa hứng sáp
    _ell(ctx, x, -21.0, 4.8, 1.0)
    _fs(ctx, _hgrad(x - 4.8, x + 4.8, col, dark, light))
    _ell(ctx, x, -21.5, 4.2, 0.7)
    _fs(ctx, light)
    # ống cắm
    ctx.rectangle(x - 1.3, -23.6, 2.6, 2.1)
    _fs(ctx, _hgrad(x - 1.3, x + 1.3, col, dark, light))
    return -23.4


def draw(ctx, kit=None, anim="idle", ph=0.0, state="normal", form="nen", vat_lieu="dong", mau_nen="nga",
         glow=True):
    ph = ph % 1.0
    form = form if form in ("nen", "chan_nen", "doi", "cum") else "nen"
    mat = vat_lieu if vat_lieu in HOLDER else "dong"
    wax = WAX.get(mau_nen, WAX["nga"])
    lit = state != "broken"
    big = 1.35 if state == "burning" else 1.0
    ctx.save()
    flames = []
    if form == "nen":
        sh = [(0.0, 3.6)]
    elif form == "cum":
        sh = [(0.0, 8.0)]
    elif form == "chan_nen":
        sh = [(0.0, 6.4)]
    else:
        sh = [(-15.0, 6.4), (15.0, 6.4)]
    for (x, r) in sh:
        _ell(ctx, x + (0.6 if lit else 1.2), 0.2, r, r * 0.16)
        ctx.set_source_rgba(0, 0, 0, 0.22)
        ctx.fill()
    ctx.push_group()  # vẽ vật vào nhóm để quầng sáng nằm phía sau
    if form == "nen":
        _dish(ctx, 0, 0, 3.4, mat)
        flames.append(_candle(ctx, 0, -1.2, 8.0, 2.2, wax, lit))
    elif form == "cum":
        # khay gỗ thấp
        ctx.rectangle(-8.5, -1.6, 17, 1.6)
        col, dark, light = HOLDER["go" if mat != "gom" else "gom"]
        _fs(ctx, _hgrad(-8.5, 8.5, col, dark, light))
        ctx.move_to(-8.5, -1.6)
        ctx.line_to(-7.6, -2.4)
        ctx.line_to(9.4, -2.4)
        ctx.line_to(8.5, -1.6)
        ctx.close_path()
        _fs(ctx, light)
        for (x, h, w) in ((-4.2, 9.5, 2.3), (4.4, 6.5, 2.2), (0.3, 4.2, 2.6)):  # sau -> trước
            flames.append(_candle(ctx, x, -1.9, h, w, wax, lit))
            # sáp đọng chân nến
            _ell(ctx, x, -1.9, w * 0.75, 0.45)
            _c(ctx, wax[0])
            ctx.fill()
    else:
        xs = [0.0] if form == "chan_nen" else [-15.0, 15.0]
        for x in xs:
            ty = _stand(ctx, x, mat)
            flames.append(_candle(ctx, x, ty, 9.0, 2.2, wax, lit))
    body = ctx.pop_group()
    if lit and glow:
        for (fx, fy) in flames:
            _glow(ctx, fx, fy, big)
    ctx.set_source(body)
    ctx.paint()
    for i, (fx, fy) in enumerate(flames):
        if lit:
            _flame(ctx, fx, fy, ph, anim, big, seed=i * 0.37)
        else:
            _smoke(ctx, fx, fy, (ph + i * 0.3) % 1.0)
    ctx.restore()
