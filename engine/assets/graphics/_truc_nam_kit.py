# -*- coding: utf-8 -*-
"""Bộ vẽ dùng chung cho các trục năm GFX_TL_Pxx (cùng kiểu GFX_TL_P13). Không phải tài sản riêng.

Dải băng tối mờ phủ nửa trên khung (≈7–55% chiều cao) để chừa phụ đề; trục ngang, năm (số) phía trên trục,
nhãn ngắn phía dưới. Mốc đặt cách đều, KHÔNG theo tỉ lệ thời gian; giữa hai mốc xa nhau có vạch ngắt "//".

Mỗi mốc là tuple (năm, nhãn) hoặc (năm, nhãn, {tùy chọn}) — renderer đọc ev[0], ev[1] để khớp nhịp:
  sub   : dòng phụ nhỏ (str hoặc list)
  kind  : "muted" (mốc nhắc lại / ngoài phạm vi tập, chữ xám) — mặc định thường
  noyear: True → không ghi năm riêng (dùng khi mốc nằm trong nhóm "groups")
Preset (dict): events, highlight (chỉ số mốc hoặc chuỗi năm), breaks [i: ngắt giữa mốc i và i+1],
  groups [(i0, i1, "năm")]: một năm chung có ngoặc phủ nhiều mốc, note: dòng chú thích cuối dải
  (str hoặc list[(chữ, tông)]), head: dòng nhỏ đầu dải, xr: (x trái, x phải) của trục, band: None (giữ cho renderer).

progress 0→1 mở dần: dải nền → trục → từng mốc → ghi chú → tô mốc chính. progress=None: tự tính theo t (≈7 s).
t (giây) chỉ làm nhịp sáng mốc chính.
"""
import math

import cairo

FONT_Y = "DejaVu Serif"
FONT_T = "DejaVu Sans"
GOLD = (1.0, 0.80, 0.36)
INK = (0.97, 0.94, 0.86)
MUTED = (0.64, 0.62, 0.57)
SUB = (0.84, 0.81, 0.74)
TONE = {"a": (1.0, 0.64, 0.52), "b": (0.66, 0.80, 1.0), "n": INK, "m": MUTED, "g": GOLD}


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def _rev(p, p0, d=0.08):
    return smooth((p - p0) / max(1e-6, d))


def text(ctx, txt, x, y, size, rgb, a, bold=False, font=FONT_T, halo=True, align="c"):
    if a <= 0 or not txt:
        return 0.0
    ctx.select_font_face(font, 0, 1 if bold else 0)
    ctx.set_font_size(size)
    w = ctx.text_extents(txt).x_advance
    x0 = x - w / 2 if align == "c" else (x - w if align == "r" else x)
    if halo:
        ctx.new_path()
        ctx.move_to(x0, y)
        ctx.text_path(txt)
        ctx.set_source_rgba(0.05, 0.04, 0.03, 0.78 * a)
        ctx.set_line_width(size * 0.18)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()
    ctx.new_path()
    ctx.move_to(x0, y)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.show_text(txt)
    ctx.new_path()
    return w


def _w(ctx, txt, size, bold=False, font=FONT_T):
    ctx.select_font_face(font, 0, 1 if bold else 0)
    ctx.set_font_size(size)
    return ctx.text_extents(txt).x_advance


def wrap(ctx, txt, size, maxw, bold=False, max_lines=2):
    """bẻ nhãn thành ≤ max_lines dòng cân nhau; ưu tiên ngắt sau dấu '·' / '–' (dấu ở cuối dòng trên)."""
    if _w(ctx, txt, size, bold) <= maxw:
        return [txt]
    words = txt.split(" ")
    if len(words) < 2:
        return [txt]
    best = None
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        if b.startswith(("· ", "– ")):
            continue
        w = max(_w(ctx, a, size, bold), _w(ctx, b, size, bold))
        score = w * (0.82 if a.endswith(("·", "–", ",")) else 1.0)
        if best is None or score < best[0]:
            best = (score, [a, b])
    lines = best[1]
    if max_lines > 2 and _w(ctx, lines[1], size, bold) > maxw:
        lines = [lines[0]] + wrap(ctx, lines[1], size, maxw, bold, max_lines - 1)
    return lines


def fit(ctx, txt, size, maxw, min_size, bold=False, max_lines=2):
    """cỡ chữ lớn nhất (≥ min_size) để nhãn vừa max_lines dòng trong maxw."""
    s = size
    while True:
        lines = wrap(ctx, txt, s, maxw, bold, max_lines)
        if max(_w(ctx, ln, s, bold) for ln in lines) <= maxw or s <= min_size:
            return s, lines
        s *= 0.94


def _ev(e):
    if len(e) >= 3 and isinstance(e[2], dict):
        return str(e[0]), str(e[1]), e[2]
    return str(e[0]), str(e[1]), {}


def draw(ctx, W, H, cfg, t=0.0, a=1.0, progress=1.0, events=None, highlight=None):
    if a <= 0:
        return
    W, H = float(W), float(H)
    if progress is None:
        progress = min(1.0, max(0.0, t / 7.0))
    progress = max(0.0, min(1.0, float(progress)))
    ev = [_ev(e) for e in (events if events is not None else cfg.get("events") or [])]
    if not ev:
        return
    custom = events is not None
    hl = highlight if highlight is not None else (None if custom else cfg.get("highlight"))
    breaks = [] if custom else list(cfg.get("breaks") or [])
    groups = [] if custom else list(cfg.get("groups") or [])
    note = None if custom else cfg.get("note")
    head = None if custom else cfg.get("head")
    ctx.save()
    if W / H < 1.2:                      # khung dọc: đặt dải 16:9 ảo ở phần trên khung
        vh = W * 9.0 / 16.0
        ctx.translate(0, H * 0.10)
        H = vh
    ctx.push_group()
    y0, y1 = 0.07 * H, 0.56 * H
    ay = 0.27 * H
    k_in = _rev(progress, 0.0, 0.08)
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgba(0.0, 0.05, 0.04, 0.03, 0.0)
    g.add_color_stop_rgba(0.16, 0.05, 0.04, 0.03, 0.60 * k_in)
    g.add_color_stop_rgba(0.84, 0.05, 0.04, 0.03, 0.60 * k_in)
    g.add_color_stop_rgba(1.0, 0.05, 0.04, 0.03, 0.0)
    ctx.rectangle(0, y0, W, y1 - y0)
    ctx.set_source(g)
    ctx.fill()
    if head:
        text(ctx, head, W * 0.5, 0.135 * H, H * 0.030, SUB, _rev(progress, 0.03, 0.08), bold=True)
    n = len(ev)
    xl, xr = [f * W for f in (cfg.get("xr") or (0.10, 0.90))] if not custom else (0.10 * W, 0.90 * W)
    xs = [xl + (xr - xl) * (i + 0.5) / n for i in range(n)]
    slot = (xr - xl) / n
    lw = max(2.0, H * 0.004)
    k_axis = _rev(progress, 0.04, 0.20)
    if k_axis > 0:
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        xa0, xa1 = xl - 0.03 * W, xr + 0.03 * W
        x_end = xa0 + (xa1 - xa0) * k_axis
        ctx.new_path()
        ctx.move_to(xa0, ay)
        ctx.line_to(x_end, ay)
        ctx.set_source_rgba(INK[0], INK[1], INK[2], 0.85)
        ctx.set_line_width(lw)
        ctx.stroke()
        if k_axis >= 0.999:                              # mũi nhỏ cuối trục: thời gian trôi về phải
            ctx.new_path()
            ctx.move_to(xa1 + H * 0.016, ay)
            ctx.line_to(xa1 - H * 0.004, ay - H * 0.012)
            ctx.line_to(xa1 - H * 0.004, ay + H * 0.012)
            ctx.close_path()
            ctx.fill()
        for b in breaks:
            if b + 1 >= n:
                continue
            bx = (xs[b] + xs[b + 1]) / 2
            if bx > x_end:
                continue
            ctx.new_path()
            ctx.rectangle(bx - H * 0.013, ay - H * 0.013, H * 0.026, H * 0.026)
            ctx.set_source_rgba(0.05, 0.04, 0.03, 0.95)
            ctx.fill()
            ctx.new_path()
            for d in (-1, 1):
                ctx.move_to(bx + d * H * 0.008 - H * 0.006, ay + H * 0.017)
                ctx.line_to(bx + d * H * 0.008 + H * 0.006, ay - H * 0.017)
            ctx.set_source_rgba(INK[0], INK[1], INK[2], 0.85)
            ctx.set_line_width(lw * 0.8)
            ctx.stroke()
    # mốc nào thuộc nhóm (năm chung)
    in_group = {}
    for gi, (i0, i1, _yr) in enumerate(groups):
        for i in range(i0, i1 + 1):
            in_group[i] = gi
    p_ev0, span = 0.20, 0.58
    step = span / max(1, n)
    ks = [_rev(progress, p_ev0 + i * step, max(0.06, min(0.10, step))) for i in range(n)]
    k_hl = _rev(progress, 0.86, 0.10)
    pulse = 0.5 + 0.5 * math.sin(t * 3.0)

    def is_hl(i, yr):
        if hl is None:
            return False
        if isinstance(hl, int):
            return i == hl
        return yr == str(hl)

    size_y = H * 0.050
    y_year = ay - H * 0.040
    for gi, (i0, i1, yr) in enumerate(groups):            # năm chung + ngoặc phủ các mốc trong nhóm
        kg = ks[i0] if i0 < n else 0.0
        if kg <= 0 or i1 >= n:
            continue
        gx0, gx1 = xs[i0] - slot * 0.32, xs[i1] + slot * 0.32
        kspan = max(ks[i0:i1 + 1])
        gx1v = gx0 + (gx1 - gx0) * min(1.0, sum(ks[i0:i1 + 1]) / (i1 - i0 + 1) * 1.0 + 0.0001)
        ctx.new_path()
        ctx.move_to(gx0, ay - H * 0.008)
        ctx.line_to(gx0, ay - H * 0.024)
        ctx.line_to(gx1v, ay - H * 0.024)
        if gx1v >= gx1 - 1:
            ctx.line_to(gx1, ay - H * 0.008)
        ctx.set_source_rgba(INK[0], INK[1], INK[2], 0.75 * kspan)
        ctx.set_line_width(lw * 0.7)
        ctx.stroke()
        col = GOLD if any(is_hl(i, yr) for i in range(i0, i1 + 1)) and k_hl > 0 else INK
        text(ctx, yr, (gx0 + gx1) / 2, y_year - H * 0.006, size_y, col, kg, bold=True, font=FONT_Y)
    for i, (yr, label, o) in enumerate(ev):
        ke = ks[i]
        if ke <= 0:
            continue
        x = xs[i]
        muted = o.get("kind") == "muted"
        hi = is_hl(i, yr) and k_hl > 0
        base = MUTED if muted else INK
        col = tuple(base[c] + (GOLD[c] - base[c]) * k_hl for c in range(3)) if hi else base
        r = H * (0.0075 if muted else 0.010) * (1.0 + 0.35 * k_hl * (1 if hi else 0))
        if hi:
            ctx.new_path()
            ctx.arc(x, ay, r * (2.0 + 0.7 * pulse), 0, math.tau)
            ctx.set_source_rgba(GOLD[0], GOLD[1], GOLD[2], 0.28 * k_hl)
            ctx.fill()
        ctx.new_path()
        ctx.arc(x, ay, r * (0.6 + 0.4 * ke), 0, math.tau)
        ctx.set_source_rgba(col[0], col[1], col[2], ke)
        ctx.fill_preserve()
        ctx.set_source_rgba(0.05, 0.04, 0.03, ke)
        ctx.set_line_width(lw * 0.6)
        ctx.stroke()
        dy = (1 - ke) * H * 0.02
        if i not in in_group and not o.get("noyear"):
            text(ctx, yr, x, y_year + dy, size_y * (0.86 if muted else 1.0), col, ke, bold=True, font=FONT_Y)
        maxw = slot * 0.94
        s_lab, lines = fit(ctx, label, H * 0.037, maxw, H * 0.029, bold=True, max_lines=2)
        ly = ay + H * 0.068 - dy
        for ln in lines:
            text(ctx, ln, x, ly, s_lab, col if hi else (MUTED if muted else INK), ke, bold=True)
            ly += s_lab * 1.18
        subs = o.get("sub") or []
        if isinstance(subs, str):
            subs = [subs]
        for sb in subs:
            s_sub, sl = fit(ctx, sb, H * 0.032, maxw, H * 0.027, max_lines=2)
            ly += H * 0.004
            for ln in sl:
                text(ctx, ln, x, ly, s_sub, SUB, ke)
                ly += s_sub * 1.18
    if note:
        kn = _rev(progress, 0.80, 0.08)
        if kn > 0:
            segs = [(note, "n")] if isinstance(note, str) else list(note)
            size = H * 0.034
            total = sum(_w(ctx, s, size) for s, _ in segs)
            while total > W * 0.90 and size > H * 0.024:
                size *= 0.95
                total = sum(_w(ctx, s, size) for s, _ in segs)
            x = (xl + xr) / 2 - total / 2
            yn = 0.505 * H
            for s, tone in segs:
                x += text(ctx, s, x, yn, size, TONE.get(tone, INK), kn, align="l")
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)
    ctx.restore()


def load_kit(path):
    """nạp bộ vẽ theo đường dẫn (giữ bản đã nạp nếu file không đổi). Dùng trong GFX_TL_Pxx.py."""
    import importlib.util
    import os
    import sys
    mt = os.path.getmtime(path)
    key = "_su_viet_truc_nam_kit"
    m = sys.modules.get(key)
    if m is None or getattr(m, "_MTIME", None) != mt:
        spec = importlib.util.spec_from_file_location(key, path)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        m._MTIME = mt
        sys.modules[key] = m
    return m
