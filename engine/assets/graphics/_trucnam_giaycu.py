# -*- coding: utf-8 -*-
"""Bộ vẽ chung cho các trục năm GFX_TL_Pxx (mã tạm). Không phải tài sản riêng: loader chỉ nạp file có mã ID.

Trục năm phủ lên cảnh, theo bố cục của GFX_TL_P13 (dải ở nửa trên khung, chừa chỗ phụ đề phía dưới):
- style "toi": dải nền tối mờ, chữ sáng (phủ lên cảnh quay);
- style "giay": tờ giấy cũ, mực nâu (cảnh "cận mặt giấy minh họa dòng thời gian").
Mốc đặt cách đều, không theo tỉ lệ thời gian (trừ khi preset cho vị trí "x" ước lệ); không ghi số liệu nào ngoài năm.

Một preset (dict):
  style, title (chữ nhỏ đầu dải, có thể bỏ), note (dòng chú cuối dải),
  events: list dict(y="905" | "1075–1076" | None (mốc không ghi năm), pre="khoảng", label="…",
          state=None|"hl"|"dim"|"next", side="up"|"down" (mặc định xen kẽ), x=0..1 (tùy chọn), chip="…"),
  bands: [(i0, i1, "chữ")] — ngoặc trên đầu nhóm mốc; gaps: {i: "nhiều thập niên"} — đoạn trục nét đứt giữa i và i+1;
  breaks: [i] — vạch ngắt trục "//" giữa i và i+1.
progress 0→1: dải → trục → từng mốc → ngoặc, ghi chú nhỏ → mốc chính sáng lên, mốc cũ mờ đi → dòng chú.
t chỉ làm mốc chính nhịp sáng nhẹ.
"""
import math

import cairo

FONT_Y = "DejaVu Serif"
FONT_T = "DejaVu Sans"

STYLES = {
    "toi": dict(ink=(0.97, 0.94, 0.86), soft=(0.80, 0.76, 0.66), hl=(1.0, 0.80, 0.36), halo=(0.05, 0.04, 0.03),
                dot_edge=(0.05, 0.04, 0.03), chip_fill=(0.10, 0.08, 0.06), chip_edge=(0.80, 0.76, 0.66)),
    "giay": dict(ink=(0.24, 0.15, 0.07), soft=(0.42, 0.30, 0.17), hl=(0.62, 0.24, 0.04), halo=None,
                 dot_edge=(0.24, 0.15, 0.07), chip_fill=(0.97, 0.93, 0.83), chip_edge=(0.42, 0.30, 0.17)),
}


def _smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def reveal(progress, p0, dp=0.08):
    return _smooth((progress - p0) / dp) if dp > 0 else (1.0 if progress >= p0 else 0.0)


def _box(W, H):
    """Khung 16:9 lớn nhất; khung dọc thì đặt ở phần trên."""
    if W / H >= 16.0 / 9.0:
        bh = H
        bw = H * 16.0 / 9.0
        return (W - bw) / 2.0, 0.0, bw, bh
    bw = W
    bh = W * 9.0 / 16.0
    return 0.0, H * 0.06, bw, bh


def _face(ctx, font, bold, italic, size):
    ctx.select_font_face(font, cairo.FONT_SLANT_ITALIC if italic else cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)


def _tw(ctx, s, size, bold=False, italic=False, font=FONT_T):
    _face(ctx, font, bold, italic, size)
    return ctx.text_extents(s).x_advance


def _text(ctx, st, s, x, y, size, rgb, a, bold=False, italic=False, font=FONT_T, align="c"):
    if a <= 0 or not s:
        return 0.0
    _face(ctx, font, bold, italic, size)
    w = ctx.text_extents(s).x_advance
    x0 = x - w / 2 if align == "c" else (x - w if align == "r" else x)
    if st["halo"] is not None:
        ctx.new_path()
        ctx.move_to(x0, y)
        ctx.text_path(s)
        h = st["halo"]
        ctx.set_source_rgba(h[0], h[1], h[2], 0.75 * a)
        ctx.set_line_width(size * 0.16)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()
    ctx.new_path()
    ctx.move_to(x0, y)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.show_text(s)
    ctx.new_path()
    return w


def _wrap(ctx, s, size, maxw, italic=False):
    """Ngắt dòng theo từ, ưu tiên ngắt sau dấu "–"; tối đa 3 dòng (thu cỡ chữ nếu vẫn dài)."""
    for sz in (size, size * 0.9, size * 0.8):
        words = s.split(" ")
        lines, cur = [], ""
        for w in words:
            cand = (cur + " " + w).strip()
            if cur and _tw(ctx, cand, sz, italic=italic) > maxw:
                lines.append(cur)
                cur = w
            else:
                cur = cand
            if cur.endswith("–") and _tw(ctx, cur, sz, italic=italic) > maxw * 0.45:
                lines.append(cur)
                cur = ""
        if cur:
            lines.append(cur)
        if len(lines) <= 3 and all(_tw(ctx, ln, sz, italic=italic) <= maxw * 1.02 for ln in lines):
            return lines, sz
    return lines, sz


def _year(ctx, st, ev, x, y, size, rgb, a):
    """Năm (có thể kèm chữ "khoảng" nhỏ phía trước), căn giữa cả cụm."""
    pre = ev.get("pre")
    yr = ev.get("y") or ""
    ps = size * 0.55
    wp = (_tw(ctx, pre + " ", ps, italic=True, font=FONT_Y) if pre else 0.0)
    wy = _tw(ctx, yr, size, bold=True, font=FONT_Y)
    x0 = x - (wp + wy) / 2
    if pre:
        _text(ctx, st, pre, x0, y, ps, rgb, a, italic=True, font=FONT_Y, align="l")
    _text(ctx, st, yr, x0 + wp, y, size, rgb, a, bold=True, font=FONT_Y, align="l")


def _rrect(ctx, x, y, w, h, r):
    ctx.new_path()
    ctx.move_to(x + r, y)
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


def _chip(ctx, st, s, x, y, size, a, rgb=None):
    if a <= 0:
        return
    w = _tw(ctx, s, size, italic=True)
    pad = size * 0.55
    _rrect(ctx, x - w / 2 - pad, y - size * 1.05, w + 2 * pad, size * 1.55, size * 0.35)
    f, e = st["chip_fill"], st["chip_edge"]
    ctx.set_source_rgba(f[0], f[1], f[2], 0.85 * a)
    ctx.fill_preserve()
    ctx.set_source_rgba(e[0], e[1], e[2], 0.9 * a)
    ctx.set_line_width(max(1.0, size * 0.06))
    ctx.stroke()
    col = rgb or st["ink"]
    old = st["halo"]
    st["halo"] = None
    _text(ctx, st, s, x, y, size, col, a, italic=True)
    st["halo"] = old


def _backdrop(ctx, st_name, W, H, bx, by, bw, bh, k):
    if k <= 0:
        return
    y0, y1 = by + 0.05 * bh, by + 0.655 * bh
    if st_name == "toi":
        g = cairo.LinearGradient(0, y0, 0, y1)
        g.add_color_stop_rgba(0.0, 0.05, 0.04, 0.03, 0.0)
        g.add_color_stop_rgba(0.14, 0.05, 0.04, 0.03, 0.58 * k)
        g.add_color_stop_rgba(0.86, 0.05, 0.04, 0.03, 0.58 * k)
        g.add_color_stop_rgba(1.0, 0.05, 0.04, 0.03, 0.0)
        ctx.new_path()
        ctx.rectangle(0, y0, W, y1 - y0)
        ctx.set_source(g)
        ctx.fill()
        return
    x0, w = bx + 0.03 * bw, 0.94 * bw                     # tờ giấy: bóng đổ, nền ngà, viền mực, đốm cũ
    _rrect(ctx, x0 + bh * 0.008, y0 + bh * 0.012, w, y1 - y0, bh * 0.012)
    ctx.set_source_rgba(0.0, 0.0, 0.0, 0.28 * k)
    ctx.fill()
    _rrect(ctx, x0, y0, w, y1 - y0, bh * 0.012)
    g = cairo.RadialGradient(x0 + w / 2, (y0 + y1) / 2, bh * 0.05, x0 + w / 2, (y0 + y1) / 2, w * 0.62)
    g.add_color_stop_rgba(0, 0.95, 0.91, 0.80, k)
    g.add_color_stop_rgba(1, 0.86, 0.78, 0.62, k)
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_source_rgba(0.42, 0.30, 0.17, 0.85 * k)
    ctx.set_line_width(max(1.0, bh * 0.004))
    ctx.stroke()
    _rrect(ctx, x0 + bh * 0.012, y0 + bh * 0.012, w - bh * 0.024, y1 - y0 - bh * 0.024, bh * 0.008)
    ctx.set_source_rgba(0.42, 0.30, 0.17, 0.35 * k)
    ctx.set_line_width(max(0.8, bh * 0.0018))
    ctx.stroke()


def render(ctx, W, H, cfg, t=0.0, a=1.0, progress=1.0):
    ev = cfg.get("events") or []
    if not ev or a <= 0:
        return
    W, H = float(W), float(H)
    st_name = cfg.get("style", "toi")
    st = dict(STYLES[st_name])
    bx, by, bw, bh = _box(W, H)

    def X(u):
        return bx + u * bw

    def Y(v):
        return by + v * bh

    pr = max(0.0, min(1.0, progress))
    ctx.save()
    ctx.push_group()
    _backdrop(ctx, st_name, W, H, bx, by, bw, bh, reveal(pr, 0.0, 0.06))
    ink, soft, hlc = st["ink"], st["soft"], st["hl"]
    n = len(ev)
    xl, xr = 0.09, 0.91
    xs = []
    for i, e in enumerate(ev):
        u = e.get("x")
        xs.append(X(xl + (xr - xl) * (u if u is not None else (i + 0.5) / n)))
    ay = Y(cfg.get("axis_y", 0.37))
    fs = cfg.get("fs", 1.0)
    lw = max(1.6, bh * 0.0045)
    title = cfg.get("title")
    if title:
        _text(ctx, st, title, X(0.5), Y(0.118), bh * 0.036, soft, reveal(pr, 0.03, 0.06), bold=True)
    k_axis = reveal(pr, 0.05, 0.15)
    gaps = cfg.get("gaps") or {}
    nxt = [i for i, e in enumerate(ev) if e.get("state") == "next"]
    if k_axis > 0:                                          # trục: liền, nét đứt ở khoảng trống và đoạn tới mốc "tập sau"
        x_a, x_b = X(xl - 0.03), X(xr + 0.03)
        x_end = x_a + (x_b - x_a) * k_axis
        segs = [(x_a, xs[0], False)]
        for i in range(n - 1):
            dashed = (i in gaps) or ((i + 1) in nxt)
            segs.append((xs[i], xs[i + 1], dashed))
        segs.append((xs[-1], x_b, bool(nxt) and nxt[-1] == n - 1))
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for s0, s1, dashed in segs:
            if s0 >= x_end:
                continue
            ctx.new_path()
            ctx.move_to(s0, ay)
            ctx.line_to(min(s1, x_end), ay)
            if dashed:
                ctx.set_dash([bh * 0.012, bh * 0.010])
            ctx.set_source_rgba(ink[0], ink[1], ink[2], 0.85 * (0.6 if dashed else 1.0))
            ctx.set_line_width(lw)
            ctx.stroke()
            ctx.set_dash([])
        if x_end >= x_b - 1:                                # đầu mũi nhẹ ở cuối trục (chỉ chiều thời gian)
            ctx.new_path()
            ctx.move_to(x_b + bh * 0.004, ay)
            ctx.line_to(x_b - bh * 0.018, ay - bh * 0.012)
            ctx.line_to(x_b - bh * 0.018, ay + bh * 0.012)
            ctx.close_path()
            ctx.set_source_rgba(ink[0], ink[1], ink[2], 0.85)
            ctx.fill()
        for b in cfg.get("breaks") or []:                  # vạch ngắt trục "//"
            if b + 1 >= n:
                continue
            mx = (xs[b] + xs[b + 1]) / 2
            if mx > x_end:
                continue
            ctx.new_path()
            for d in (-1, 1):
                ctx.move_to(mx + d * bh * 0.008 - bh * 0.006, ay + bh * 0.016)
                ctx.line_to(mx + d * bh * 0.008 + bh * 0.006, ay - bh * 0.016)
            ctx.set_source_rgba(ink[0], ink[1], ink[2], 0.9)
            ctx.set_line_width(lw * 0.8)
            ctx.stroke()
    t0, span = 0.14, 0.50                                   # các mốc lần lượt hiện
    step = span / max(1, n - 1)
    ke_list = [reveal(pr, t0 + step * i, 0.08) for i in range(n)]
    k_hl = reveal(pr, 0.72, 0.10)
    k_dim = reveal(pr, 0.70, 0.10)
    for i, txt in gaps.items():                            # chữ ở khoảng trống
        if i + 1 >= n:
            continue
        kg = ke_list[i + 1]
        _text(ctx, st, txt, (xs[i] + xs[i + 1]) / 2, ay - bh * 0.028, bh * 0.030, soft, kg, italic=True)
    for i0, i1, txt in cfg.get("bands") or []:             # ngoặc nhóm mốc ở đầu dải
        kb = reveal(pr, t0 + step * i1 + 0.04, 0.08)
        if kb <= 0:
            continue
        pad = bw * 0.07
        x0, x1 = xs[i0] - pad, xs[i1] + pad
        yb = Y(0.175)
        ctx.new_path()
        ctx.move_to(x0, yb + bh * 0.022)
        ctx.line_to(x0, yb)
        ctx.line_to(x1, yb)
        ctx.line_to(x1, yb + bh * 0.022)
        ctx.set_source_rgba(soft[0], soft[1], soft[2], 0.8 * kb)
        ctx.set_line_width(lw * 0.6)
        ctx.stroke()
        tw = _tw(ctx, txt, bh * 0.030, italic=True) + bh * 0.03
        xm = (x0 + x1) / 2
        if st_name == "giay":
            ctx.new_path()
            ctx.rectangle(xm - tw / 2, yb - bh * 0.01, tw, bh * 0.02)
            ctx.set_source_rgba(0.93, 0.88, 0.75, kb)
            ctx.fill()
        else:
            ctx.new_path()
            ctx.rectangle(xm - tw / 2, yb - bh * 0.01, tw, bh * 0.02)
            ctx.set_source_rgba(0.05, 0.04, 0.03, 0.9 * kb)
            ctx.fill()
        _text(ctx, st, txt, xm, yb + bh * 0.011, bh * 0.030, soft, kb, italic=True)
    size_y = bh * 0.050 * fs
    size_t = bh * 0.034 * fs
    lo, hi = X(0.035), X(0.965)

    def cx(x, w):
        return min(max(x, lo + w / 2), hi - w / 2)
    room = (xr - xl) / n * bw
    for i, e in enumerate(ev):
        ke = ke_list[i]
        if ke <= 0:
            continue
        x = xs[i]
        state = e.get("state")
        is_hl = state == "hl" or e.get("hl")
        is_next = state == "next"
        dim = 1.0 - 0.55 * k_dim if state == "dim" else 1.0
        col = hlc if (is_hl and k_hl > 0) else ink
        if is_hl:
            col = tuple(ink[j] + (hlc[j] - ink[j]) * k_hl for j in range(3))
        al = ke * dim
        r = bh * (0.009 + 0.004 * (k_hl if is_hl else 0.0))
        if is_hl and k_hl > 0:                              # mốc chính nhịp sáng nhẹ
            pulse = 0.5 + 0.5 * math.sin(t * 3.0)
            ctx.new_path()
            ctx.arc(x, ay, r * (2.0 + 0.6 * pulse), 0, math.tau)
            ctx.set_source_rgba(hlc[0], hlc[1], hlc[2], 0.28 * ke * k_hl)
            ctx.fill()
        ctx.new_path()
        ctx.arc(x, ay, r * (0.6 + 0.4 * ke), 0, math.tau)
        hollow = (e.get("y") is None) or is_next
        if hollow:
            bg = (0.05, 0.04, 0.03) if st_name == "toi" else (0.93, 0.88, 0.75)
            ctx.set_source_rgba(bg[0], bg[1], bg[2], al)
            ctx.fill_preserve()
            ctx.set_source_rgba(col[0], col[1], col[2], al)
            ctx.set_line_width(lw * 0.8)
            ctx.stroke()
        else:
            ctx.set_source_rgba(col[0], col[1], col[2], al)
            ctx.fill_preserve()
            de = st["dot_edge"]
            ctx.set_source_rgba(de[0], de[1], de[2], al)
            ctx.set_line_width(lw * 0.6)
            ctx.stroke()
        side = e.get("side") or ("up" if i % 2 == 0 else "down")
        maxw = room * (1.75 if not e.get("narrow") else 1.0)
        lines, ls = _wrap(ctx, e.get("label", ""), size_t, maxw, italic=is_next)
        dy = (1 - ke) * bh * 0.02
        sy = size_y * (1.0 + 0.10 * (k_hl if is_hl else 0.0))
        has_year = e.get("y") is not None
        lw_max = max([_tw(ctx, ln, ls, italic=is_next) for ln in lines] + [0.0])
        xt = cx(x, lw_max)
        if side == "up":
            yy = ay - bh * 0.032 + dy
            if has_year:
                _year(ctx, st, e, cx(x, sy * 3.2), yy, sy, col, al)
                top = yy - sy * 0.95
            else:
                top = yy + ls * 0.35
            for j, ln in enumerate(reversed(lines)):
                _text(ctx, st, ln, xt, top - j * ls * 1.22, ls, ink, al, italic=is_next)
            far = top - (len(lines) - 1) * ls * 1.22 - ls * 1.05     # đỉnh cụm nhãn
        else:
            yy = ay + bh * 0.032 + size_y * 0.80 - dy
            if has_year:
                _year(ctx, st, e, cx(x, sy * 3.2), yy, sy, col, al)
                base = yy + ls * 1.30
            else:
                base = ay + bh * 0.032 + ls * 0.9 - dy
            for j, ln in enumerate(lines):
                _text(ctx, st, ln, xt, base + j * ls * 1.22, ls, ink, al, italic=is_next)
            far = base + (len(lines) - 1) * ls * 1.22 + ls * 0.35    # chân cụm nhãn
        chip = e.get("chip")
        if chip:
            kc = reveal(pr, t0 + step * i + 0.06, 0.08) * dim
            cs = bh * 0.028 * fs
            cy = (ay + bh * 0.075) if side == "up" else (ay - bh * 0.052)
            if e.get("chip_far"):
                cy = (far - cs * 0.75) if side == "up" else (far + cs * 1.35)
            cw = _tw(ctx, chip, cs, italic=True) + cs * 1.1
            _chip(ctx, st, chip, cx(x, cw), cy, cs, kc, rgb=hlc if is_hl else None)
    note = cfg.get("note")
    if note:
        kn = reveal(pr, 0.82, 0.08)
        ns = bh * 0.028
        w = _tw(ctx, note, ns, italic=True)
        if w > bw * 0.86:
            ns *= bw * 0.86 / w
        _text(ctx, st, note, X(0.5), Y(0.615), ns, soft, kn, italic=True)
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)
    ctx.restore()
