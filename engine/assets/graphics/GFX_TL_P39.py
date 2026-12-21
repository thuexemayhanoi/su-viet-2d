# -*- coding: utf-8 -*-
"""GFX_TL_P39 — trục năm (timeline) phủ lên cảnh cho phim P39 (mã tạm, chờ mã chính thức trong Excel).

Mốc chỉ lấy từ context và lời dẫn P39: 1423 (khoảng hòa hoãn, kể ở P38), 1424 (đề xuất của Nguyễn Chích về
Nghệ An), khoảng 1424–1425 (Đa Căng, Trà Lân, Khả Lưu – Bồ Ải nối tiếp), 1425 (Tân Bình – Thuận Hóa, chương
sau). Ngày cụ thể của Khả Lưu – Bồ Ải còn cần duyệt (historical_limits P39) nên chỉ ghi khoảng năm.
Đa Căng ghi là đồn theo sử, vị trí còn khảo chứng. Nghệ An, Thanh Hóa chỉ là chữ, không vẽ đường đi.
Mốc đặt cách đều (không theo tỉ lệ thời gian). Dải băng ở nửa trên khung để chừa phụ đề phía dưới.

Preset (đuôi mã cảnh, renderer chọn theo cảnh):
  "S03" (P39-S03): 1423 → 1424 (Nguyễn Chích, mốc chính) → Đa Căng.
  "S11" (P39-S11): 1424 → khoảng 1424–1425 (bốn tên đất) → 1425 Tân Bình – Thuận Hóa (chương sau).

Dùng:
  g = engine.assets.load("graphics", "GFX_TL_P39")
  g.draw(ctx, W, H, t, preset="S03", a=1.0, progress=p)      # p 0→1 trong nhịp; t chỉ cho nhịp sáng
  g.draw(ctx, W, H, t, events=[("1424", "Kế Nghệ An")], highlight="1424")   # tự đặt mốc
Nguồn: vẽ bằng code trong repo, không dùng ảnh.
"""
import math

import cairo

META = {"id": "GFX_TL_P39", "ten": "Trục năm P39 – kế Nghệ An (mã tạm)", "kind": "graphic", "provisional": True,
        "presets": ["S03", "S11"], "scene_presets": {"P39-S03": "S03", "P39-S11": "S11"}}
DEFAULT = "S03"

PRESETS = {
    "S03": dict(events=[("1423", "Khoảng hòa hoãn", "past"),
                        ("1424", "Nguyễn Chích đề xuất\nvề Nghệ An", "hl"),
                        ("1424–1425", "Đa Căng – đồn theo sử\nvị trí còn khảo chứng")],
                highlight=None, breaks=[], band="Thanh Hóa · Nghệ An – tên vùng dạng chữ, không vẽ đường đi",
                note="Mốc cách đều, không theo tỉ lệ thời gian"),
    "S11": dict(events=[("1424", "Đề xuất về Nghệ An", "past"),
                        ("1424–1425", "Đa Căng · Trà Lân\nKhả Lưu – Bồ Ải", "hl"),
                        ("1425", "Tân Bình – Thuận Hóa\n(chương sau)", "future")],
                highlight=None, breaks=[], band="Lam Sơn phát triển ở Nghệ An",
                note="Không phải mọi thành đều đã được thu phục ngay"),
}

FONT_Y = "DejaVu Serif"
FONT_T = "DejaVu Sans"
GOLD = (1.0, 0.80, 0.36)
INK = (0.97, 0.94, 0.86)
DIM = (0.78, 0.74, 0.66)


def _smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def _win(p, a, b):
    if b <= a:
        return 1.0 if p >= a else 0.0
    return _smooth((p - a) / (b - a))


def _font(ctx, font, size, bold=False, italic=False):
    ctx.select_font_face(font, cairo.FONT_SLANT_ITALIC if italic else cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)


def _text(ctx, txt, x, y, size, rgb, a, bold=False, font=FONT_T, halo=True, italic=False, anchor="center"):
    if a <= 0.01 or not txt:
        return 0.0
    _font(ctx, font, size, bold, italic)
    e = ctx.text_extents(txt)
    x0 = x - e.x_advance / 2 if anchor == "center" else (x - e.x_advance if anchor == "right" else x)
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


def _fit(ctx, txt, size, maxw, bold=False, font=FONT_T):
    """cỡ chữ lớn nhất ≤ size để cả dòng vừa maxw."""
    _font(ctx, font, size, bold)
    w = ctx.text_extents(txt).x_advance
    return size if w <= maxw or w <= 0 else max(size * 0.6, size * maxw / w)


def _wrap(ctx, txt, size, maxw, bold=False):
    """xuống dòng theo "\\n" có sẵn, rồi tách đôi dòng quá dài (ưu tiên sau dấu " – ")."""
    out = []
    for part in str(txt).split("\n"):
        _font(ctx, FONT_T, size, bold)
        if ctx.text_extents(part).x_advance <= maxw:
            out.append(part)
            continue
        best = None
        for sep in (" – ", " · ", " "):
            bits = part.split(sep)
            for i in range(1, len(bits)):
                a_, b_ = sep.join(bits[:i]), sep.join(bits[i:])
                if sep != " ":
                    a_ = a_ + sep.rstrip()
                w = max(ctx.text_extents(a_).x_advance, ctx.text_extents(b_).x_advance)
                if best is None or w < best[0]:
                    best = (w, [a_, b_])
            if best and best[0] <= maxw:
                break
        out.extend(best[1] if best else [part])
    return out


def _norm(evs):
    """(năm, nhãn[, dấu]) → (năm, nhãn, dấu); dấu: "past" đã kể, "future" chưa kể, "hl" mốc chính."""
    out = []
    for e in evs or []:
        e = tuple(e)
        out.append((str(e[0]), str(e[1]) if len(e) > 1 else "", e[2] if len(e) > 2 else ""))
    return out


def _band(ctx, W, H, y0, y1, k):
    g = cairo.LinearGradient(0, y0, 0, y1)                 # dải nền mờ
    g.add_color_stop_rgba(0.0, 0.05, 0.04, 0.03, 0.0)
    g.add_color_stop_rgba(0.15, 0.05, 0.04, 0.03, 0.60 * k)
    g.add_color_stop_rgba(0.85, 0.05, 0.04, 0.03, 0.60 * k)
    g.add_color_stop_rgba(1.0, 0.05, 0.04, 0.03, 0.0)
    ctx.new_path()
    ctx.rectangle(0, y0, W, y1 - y0)
    ctx.set_source(g)
    ctx.fill()


def _node(ctx, x, y, r, col, ke, tag, lw):
    ctx.new_path()
    ctx.arc(x, y, r * (0.6 + 0.4 * ke), 0, math.tau)
    if tag == "future":                                    # chưa kể: vòng rỗng nét đứt
        ctx.set_source_rgba(0.05, 0.04, 0.03, 0.9 * ke)
        ctx.fill_preserve()
        ctx.set_dash([r * 0.6, r * 0.45])
        ctx.set_source_rgba(col[0], col[1], col[2], ke)
        ctx.set_line_width(lw * 0.7)
        ctx.stroke()
        ctx.set_dash([])
        return
    ctx.set_source_rgba(col[0], col[1], col[2], ke)
    ctx.fill_preserve()
    ctx.set_source_rgba(0.05, 0.04, 0.03, ke)
    ctx.set_line_width(lw * 0.6)
    ctx.stroke()


def _glow(ctx, x, y, r, k, t):
    pulse = 0.5 + 0.5 * math.sin(t * 3.0)
    ctx.new_path()
    ctx.arc(x, y, r * (2.0 + 0.6 * pulse), 0, math.tau)
    ctx.set_source_rgba(GOLD[0], GOLD[1], GOLD[2], 0.30 * k)
    ctx.fill()


def _arrowhead(ctx, x, y, ang, size):
    ctx.move_to(x, y)
    ctx.line_to(x - size * math.cos(ang - 0.45), y - size * math.sin(ang - 0.45))
    ctx.move_to(x, y)
    ctx.line_to(x - size * math.cos(ang + 0.45), y - size * math.sin(ang + 0.45))


def draw(ctx, W, H, t=0.0, preset=DEFAULT, a=1.0, progress=1.0, events=None, highlight=None, **_kw):
    """Dải trục năm phủ lên cảnh (≈8–56% chiều cao, chừa phụ đề phía dưới).
    progress 0→1: dải nền → tiêu đề → trục → từng mốc → ghi chú → nhấn mốc chính; t (giây) cho nhịp sáng.
    events=[(năm, nhãn[, dấu])] và highlight=năm|chỉ số để tự đặt mốc (bỏ qua preset)."""
    p = 1.0 if progress is None else max(0.0, min(1.0, float(progress)))
    cfg = PRESETS.get(preset, PRESETS[DEFAULT])
    if a <= 0:
        return
    W, H = float(W), float(H)
    ctx.save()
    ctx.push_group()
    if events is None and cfg.get("lanes"):
        _draw_lanes(ctx, W, H, t, cfg, p)
    else:
        _draw_line(ctx, W, H, t, cfg, p, events, highlight)
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)
    ctx.restore()


def _draw_line(ctx, W, H, t, cfg, p, events, highlight):
    custom = events is not None
    ev = _norm(events if custom else cfg["events"])
    if not ev:
        return
    n = len(ev)
    hl = set()
    if custom:
        if isinstance(highlight, int) and 0 <= highlight < n:
            hl.add(highlight)
        elif highlight is not None:
            js = [i for i, e in enumerate(ev) if e[0] == str(highlight)] or \
                 [i for i, e in enumerate(ev) if str(highlight) in e[1]]
            if js:
                hl.add(js[-1])
        hl |= {i for i, e in enumerate(ev) if e[2] == "hl"}
    else:
        hl = {i for i, e in enumerate(ev) if e[2] == "hl" or (cfg.get("highlight") and e[0] == cfg["highlight"])}
    breaks = [] if custom else cfg.get("breaks", [])
    band = None if custom else cfg.get("band")
    note = None if custom else cfg.get("note")
    y0, y1 = 0.06 * H, 0.58 * H
    ay = 0.33 * H
    _band(ctx, W, H, y0, y1, _win(p, 0.0, 0.08))
    if band:
        _text(ctx, band, W / 2, 0.122 * H, _fit(ctx, band, H * 0.034, W * 0.9), INK,
              0.92 * _win(p, 0.05, 0.14), italic=True)
    xl, xr = 0.07 * W, 0.93 * W
    xs = [xl + (xr - xl) * (i + 0.5) / n for i in range(n)]
    k_axis = _win(p, 0.08, 0.24)
    lw = max(2.0, H * 0.004)
    if k_axis > 0:
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        x0 = xl - 0.03 * W
        x_end = x0 + (xr + 0.03 * W - x0) * k_axis
        ctx.new_path()
        ctx.move_to(x0, ay)
        ctx.line_to(x_end, ay)
        if k_axis > 0.98:
            _arrowhead(ctx, x_end, ay, 0.0, H * 0.018)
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
    size_y = H * 0.056
    size_t = H * 0.040
    maxw = (xr - xl) / n * 1.75
    span = (0.84 - 0.22) / n
    khl = _win(p, 0.86, 0.97)
    for i, (yr, label, tag) in enumerate(ev):
        ke = _win(p, 0.22 + i * span, 0.22 + i * span + max(0.05, span * 0.8))
        if ke <= 0:
            continue
        x = xs[i]
        is_hl = i in hl
        col = GOLD if is_hl else (DIM if tag in ("past", "future") else INK)
        al = ke * (0.72 if tag in ("past", "future") else 1.0)
        r = H * (0.013 if is_hl else 0.009)
        if is_hl:
            _glow(ctx, x, ay, r, max(0.35 * ke, khl) * ke, t)
        _node(ctx, x, ay, r, col, ke, tag, lw)
        up = (i % 2 == 0)
        dy = (1 - ke) * H * 0.02
        sy = _fit(ctx, yr, size_y if len(yr) <= 4 else size_y * 0.82, maxw * 0.95, True, FONT_Y)
        lines = _wrap(ctx, label, size_t, maxw)[:3]
        if up:
            _text(ctx, yr, x, ay - H * 0.030 + dy, sy, col, al, bold=True, font=FONT_Y)
            top = ay - H * 0.030 - (sy * 1.05 if yr else 0.0)
            for j, ln in enumerate(lines):
                _text(ctx, ln, x, top - (len(lines) - 1 - j) * size_t * 1.18 + dy, size_t, INK, al)
        else:
            by = ay + H * 0.030 + (sy * 0.8 if yr else 0.0)
            _text(ctx, yr, x, by - dy, sy, col, al, bold=True, font=FONT_Y)
            for j, ln in enumerate(lines):
                _text(ctx, ln, x, by + size_t * 1.22 * (j + 1) - dy, size_t, INK, al)
    if note:
        _text(ctx, note, W / 2, 0.552 * H, H * 0.030, INK, 0.9 * _win(p, 0.80, 0.90), italic=True)


def _draw_lanes(ctx, W, H, t, cfg, p):
    """hai (hoặc nhiều) dòng niên biểu song song; dòng sau có thể có dấu quay lại dòng đầu."""
    lanes = cfg["lanes"]
    y0, y1 = 0.06 * H, 0.63 * H
    _band(ctx, W, H, y0, y1, _win(p, 0.0, 0.08))
    if cfg.get("band"):
        _text(ctx, cfg["band"], W / 2, 0.122 * H, H * 0.034, INK, 0.92 * _win(p, 0.05, 0.14), italic=True)
    lw = max(2.0, H * 0.004)
    items = []                                             # (làn, chỉ số) theo thứ tự hiện
    for li, ln in enumerate(lanes):
        for j in range(len(ln["items"])):
            items.append((li, j))
    span = (0.80 - 0.20) / max(1, len(items) + len(lanes))
    step = 0
    khl = _win(p, 0.86, 0.97)
    pos = {}
    for li, ln in enumerate(lanes):
        ay = ln["y"] * H
        kl = _win(p, 0.20 + step * span, 0.20 + step * span + span)
        step += 1
        _text(ctx, ln["name"], 0.205 * W, ay + H * 0.012, H * 0.033, INK, kl, bold=True, anchor="right")
        if kl > 0:
            ctx.new_path()
            xa, xb = 0.225 * W, 0.95 * W
            ctx.move_to(xa, ay)
            ctx.line_to(xa + (xb - xa) * kl, ay)
            if ln.get("dash"):
                ctx.set_dash([H * 0.014, H * 0.010])
            ctx.set_source_rgba(INK[0], INK[1], INK[2], 0.85 * kl)
            ctx.set_line_width(lw)
            ctx.stroke()
            ctx.set_dash([])
            if kl > 0.98:
                ctx.new_path()
                _arrowhead(ctx, xb, ay, 0.0, H * 0.018)
                ctx.set_source_rgba(INK[0], INK[1], INK[2], 0.85)
                ctx.stroke()
        for j, it in enumerate(ln["items"]):
            yr, label, tag = _norm([it[:3]])[0]
            x = it[3] * W
            pos[(li, j)] = (x, ay)
            ke = _win(p, 0.20 + step * span, 0.20 + step * span + span * 0.9)
            step += 1
            if ke <= 0:
                continue
            is_hl = tag == "hl"
            col = GOLD if is_hl else (DIM if tag in ("past", "future") else INK)
            al = ke * (0.75 if tag in ("past", "future") else 1.0)
            r = H * (0.013 if is_hl else 0.009)
            if is_hl:
                _glow(ctx, x, ay, r, max(0.35 * ke, khl) * ke, t)
            _node(ctx, x, ay, r, col, ke, tag, lw)
            sub = it[4] if len(it) > 4 else ""
            if ln.get("below"):
                _text(ctx, label, x, ay + H * 0.060, H * 0.040, col if is_hl else INK, al, bold=True)
                _text(ctx, sub, x, ay + H * 0.103, H * 0.031, DIM, al, italic=True)
            else:
                _text(ctx, label, x, ay - H * 0.030, H * 0.040, col if is_hl else INK, al, bold=True)
                _text(ctx, sub, x, ay - H * 0.083, H * 0.031, DIM, al, italic=True)
    ret = cfg.get("ret")
    kr = _win(p, 0.78, 0.86)
    if ret and kr > 0:                                     # dấu quay lại niên biểu: nét đứt cong
        x0, ya = pos[tuple(ret["from"])]
        x0 -= H * 0.03
        ya -= H * 0.018
        x1, y1 = ret["to"][0] * W, ret["to"][1] * H
        ctx.new_path()
        ctx.set_dash([H * 0.010, H * 0.008])
        ctx.move_to(x0, ya)
        ctx.curve_to(x1 + (x0 - x1) * 0.35, ya, x1, y1 + (ya - y1) * 0.55, x1, y1)
        ctx.set_source_rgba(GOLD[0], GOLD[1], GOLD[2], 0.9 * kr)
        ctx.set_line_width(lw * 0.8)
        ctx.stroke()
        ctx.set_dash([])
        ctx.new_path()
        _arrowhead(ctx, x1, y1, -math.pi / 2, H * 0.02)
        ctx.stroke()
        lx, ly = ret.get("label_at", (0.40, 0.40))
        _text(ctx, ret.get("label", ""), lx * W, ly * H, H * 0.032, GOLD, kr, italic=True)
    if cfg.get("note"):
        _text(ctx, cfg["note"], W / 2, 0.600 * H, H * 0.030, INK, 0.9 * _win(p, 0.80, 0.90), italic=True)
