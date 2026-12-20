# -*- coding: utf-8 -*-
"""GFX_TL_P13 — trục năm (timeline) phủ lên cảnh cho phim P13 (mã tạm, chờ mã chính thức trong Excel).

Các mốc chỉ ghi năm và nhãn trung tính, theo phần chính sử đã có trong kịch bản P13; không thêm số liệu.
Mốc đặt cách đều (không theo tỉ lệ thời gian), giữa hai mốc xa nhau có vạch ngắt trục "//".
Dải băng nằm ở nửa trên khung (≈10–50% chiều cao) để chừa chỗ phụ đề và lời thoại phía dưới.

Dùng:
  g = engine.assets.load("graphics", "GFX_TL_P13")
  g.draw(ctx, W, H, t, preset="S10", a=1.0)          # t: giây kể từ lúc hiện trục
  g.draw(ctx, W, H, t, events=[("938", "Bạch Đằng")], highlight="938")   # tự đặt mốc
Preset: "S03" (931–937–938), "S10" (các mốc tự chủ trước 938, rồi 938, 939), "S11" (939–944–968–979).
Nguồn: vẽ bằng code trong repo, không dùng ảnh.
"""
import math

import cairo

META = {"id": "GFX_TL_P13", "ten": "Trục năm cho P13 (mã tạm)", "kind": "graphic", "provisional": True,
        "presets": ["S03", "S10", "S11"]}

FONT_Y = "DejaVu Serif"
FONT_T = "DejaVu Sans"
GOLD = (1.0, 0.80, 0.36)
INK = (0.97, 0.94, 0.86)

PRESETS = {
    "S03": dict(events=[("931", "Dương Đình Nghệ làm Tiết độ sứ"), ("937", "Dương Đình Nghệ bị giết"),
                        ("938", "Trận Bạch Đằng")],
                highlight="938", breaks=[], band=None),
    "S10": dict(events=[("40", "Hai Bà Trưng"), ("544", "Vạn Xuân"), ("905", "Khúc Thừa Dụ"),
                        ("931", "Dương Đình Nghệ"), ("938", "Bạch Đằng"), ("939", "Cổ Loa")],
                highlight="938", breaks=[0, 1, 2], band="Bắc thuộc kéo dài, có những lần gián đoạn"),
    "S11": dict(events=[("939", "Ngô Quyền xưng vương"), ("944", "Ngô Quyền mất"),
                        ("968", "Đinh Bộ Lĩnh – Đại Cồ Việt"), ("979", "Đinh Tiên Hoàng mất")],
                highlight="968", breaks=[1, 2], band=None),
}


def _smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def _text(ctx, txt, x, y, size, rgb, a, bold=False, font=FONT_T, halo=True):
    ctx.select_font_face(font, 0, 1 if bold else 0)
    ctx.set_font_size(size)
    e = ctx.text_extents(txt)
    x0 = x - e.x_advance / 2
    if halo:
        ctx.new_path()
        ctx.move_to(x0, y)
        ctx.text_path(txt)
        ctx.set_source_rgba(0.05, 0.04, 0.03, 0.75 * a)
        ctx.set_line_width(size * 0.16)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()
    ctx.new_path()
    ctx.move_to(x0, y)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.show_text(txt)
    ctx.new_path()
    return e.x_advance


def _wrap(ctx, txt, size, maxw, bold=False):
    ctx.select_font_face(FONT_T, 0, 1 if bold else 0)
    ctx.set_font_size(size)
    if ctx.text_extents(txt).x_advance <= maxw:
        return [txt]
    for sep in (" – ", " "):
        parts = txt.split(sep)
        best = None
        for i in range(1, len(parts)):
            a, b = sep.join(parts[:i]), sep.join(parts[i:])
            if sep == " – ":
                a = a + " –"
            w = max(ctx.text_extents(a).x_advance, ctx.text_extents(b).x_advance)
            if best is None or w < best[0]:
                best = (w, [a, b])
        if best:
            return best[1]
    return [txt]


def draw(ctx, W, H, t=0.0, preset="S11", a=1.0, events=None, highlight=None):
    cfg = PRESETS.get(preset, PRESETS["S11"])
    ev = events if events is not None else cfg["events"]
    hl = highlight if highlight is not None else (cfg["highlight"] if events is None else None)
    breaks = cfg["breaks"] if events is None else []
    band = cfg["band"] if events is None else None
    if not ev or a <= 0:
        return
    W, H = float(W), float(H)
    ctx.save()
    ctx.push_group()
    y0, y1 = 0.10 * H, 0.50 * H
    ay = 0.33 * H
    k_in = _smooth(t / 0.6)
    g = cairo.LinearGradient(0, y0, 0, y1)                 # dải nền mờ
    g.add_color_stop_rgba(0.0, 0.05, 0.04, 0.03, 0.0)
    g.add_color_stop_rgba(0.2, 0.05, 0.04, 0.03, 0.55 * k_in)
    g.add_color_stop_rgba(0.8, 0.05, 0.04, 0.03, 0.55 * k_in)
    g.add_color_stop_rgba(1.0, 0.05, 0.04, 0.03, 0.0)
    ctx.rectangle(0, y0, W, y1 - y0)
    ctx.set_source(g)
    ctx.fill()
    n = len(ev)
    xl, xr = 0.10 * W, 0.90 * W
    xs = [xl + (xr - xl) * (i + 0.5) / n for i in range(n)]
    k_axis = _smooth((t - 0.2) / 0.9)
    lw = max(2.0, H * 0.004)
    if k_axis > 0:                                         # trục
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        x_end = xl - 0.04 * W + (xr - xl + 0.08 * W) * k_axis
        ctx.new_path()
        ctx.move_to(xl - 0.04 * W, ay)
        ctx.line_to(x_end, ay)
        ctx.set_source_rgba(INK[0], INK[1], INK[2], 0.85)
        ctx.set_line_width(lw)
        ctx.stroke()
        for b in breaks:                                   # vạch ngắt trục giữa hai mốc xa nhau
            if b + 1 >= n:
                continue
            bx = (xs[b] + xs[b + 1]) / 2
            if bx > x_end:
                continue
            ctx.new_path()
            ctx.rectangle(bx - H * 0.012, ay - H * 0.012, H * 0.024, H * 0.024)
            ctx.set_source_rgba(0.05, 0.04, 0.03, 0.9)
            ctx.fill()
            ctx.new_path()
            for d in (-1, 1):
                ctx.move_to(bx + d * H * 0.008 - H * 0.006, ay + H * 0.016)
                ctx.line_to(bx + d * H * 0.008 + H * 0.006, ay - H * 0.016)
            ctx.set_source_rgba(INK[0], INK[1], INK[2], 0.85)
            ctx.set_line_width(lw * 0.8)
            ctx.stroke()
    if band and k_axis > 0:                                # chú thích dải Bắc thuộc phía trên các mốc đầu
        kb = _smooth((t - 1.0) / 0.8)
        if kb > 0 and n >= 3:
            bx0, bx1 = xs[0] - 0.03 * W, xs[2] + 0.03 * W
            yb = y0 + 0.055 * H
            ctx.set_dash([H * 0.010, H * 0.008])
            ctx.new_path()
            ctx.move_to(bx0, yb + 0.014 * H)
            ctx.line_to(bx1, yb + 0.014 * H)
            ctx.set_source_rgba(INK[0], INK[1], INK[2], 0.55 * kb)
            ctx.set_line_width(lw * 0.6)
            ctx.stroke()
            ctx.set_dash([])
            _text(ctx, band, (bx0 + bx1) / 2, yb, H * 0.030, INK, 0.9 * kb)
    size_y = H * 0.048
    size_t = H * 0.034
    maxw = (xr - xl) / n * 1.7
    for i, (yr, label) in enumerate(ev):
        ke = _smooth((t - (0.7 + 0.45 * i)) / 0.5)
        if ke <= 0:
            continue
        x = xs[i]
        is_hl = (yr == hl)
        col = GOLD if is_hl else INK
        r = H * (0.013 if is_hl else 0.009)
        if is_hl:                                          # mốc chính nhịp sáng nhẹ
            pulse = 0.5 + 0.5 * math.sin(t * 3.0)
            ctx.new_path()
            ctx.arc(x, ay, r * (2.0 + 0.6 * pulse), 0, math.tau)
            ctx.set_source_rgba(GOLD[0], GOLD[1], GOLD[2], 0.25 * ke)
            ctx.fill()
        ctx.new_path()
        ctx.arc(x, ay, r * (0.6 + 0.4 * ke), 0, math.tau)
        ctx.set_source_rgba(col[0], col[1], col[2], ke)
        ctx.fill_preserve()
        ctx.set_source_rgba(0.05, 0.04, 0.03, ke)
        ctx.set_line_width(lw * 0.6)
        ctx.stroke()
        up = (i % 2 == 0)
        dy = (1 - ke) * H * 0.02
        if up:
            _text(ctx, yr, x, ay - H * 0.030 + dy, size_y, col, ke, bold=True, font=FONT_Y)
            lines = _wrap(ctx, label, size_t, maxw)
            for j, ln in enumerate(lines):
                _text(ctx, ln, x, ay - H * 0.030 - size_y * 1.05 - (len(lines) - 1 - j) * size_t * 1.2 + dy,
                      size_t, INK, ke)
        else:
            _text(ctx, yr, x, ay + H * 0.030 + size_y * 0.8 - dy, size_y, col, ke, bold=True, font=FONT_Y)
            lines = _wrap(ctx, label, size_t, maxw)
            for j, ln in enumerate(lines):
                _text(ctx, ln, x, ay + H * 0.030 + size_y * 0.8 + size_t * 1.25 * (j + 1) - dy, size_t, INK, ke)
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)
    ctx.restore()
