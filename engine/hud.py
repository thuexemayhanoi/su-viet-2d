# -*- coding: utf-8 -*-
"""Chữ trên màn (tiêu đề, phụ đề lời dẫn) và bản đồ chiến thuật nhìn từ trên xuống."""
import math
import cairo
from .core import smooth, clamp, hex2rgb

FONT = "DejaVu Serif"
TEAM_COL = {"A": (0.75, 0.10, 0.08), "B": (0.10, 0.18, 0.40)}


def _alpha(t, t0, dur, fade=0.5):
    if t < t0 or t > t0 + dur:
        return 0.0
    return min(1.0, (t - t0) / fade, (t0 + dur - t) / fade)


def wrap(ctx, text, maxw):
    lines, cur = [], ""
    for w in text.split():
        test = (cur + " " + w).strip()
        if ctx.text_extents(test).x_advance > maxw and cur:
            lines.append(cur); cur = w
        else:
            cur = test
    if cur:
        lines.append(cur)
    return lines


def title_card(ctx, W, H, text, sub, a):
    if a <= 0:
        return
    ctx.save()
    ctx.set_source_rgba(0, 0, 0, 0.45 * a)
    ctx.rectangle(0, H * 0.36, W, H * 0.28); ctx.fill()
    ctx.select_font_face(FONT, 0, 1)
    ctx.set_font_size(H * 0.075)
    e = ctx.text_extents(text)
    ctx.move_to(W / 2 - e.x_advance / 2, H * 0.50)
    ctx.text_path(text)
    ctx.set_source_rgba(0.1, 0.05, 0.02, a); ctx.set_line_width(H * 0.006); ctx.stroke_preserve()
    ctx.set_source_rgba(0.98, 0.86, 0.55, a); ctx.fill()
    if sub:
        ctx.select_font_face(FONT, 1, 0)
        ctx.set_font_size(H * 0.032)
        e = ctx.text_extents(sub)
        ctx.move_to(W / 2 - e.x_advance / 2, H * 0.58)
        ctx.set_source_rgba(1, 1, 1, 0.92 * a); ctx.show_text(sub)
    ctx.restore()


def subtitle(ctx, W, H, text, a):
    if a <= 0 or not text:
        return
    ctx.save()
    ctx.select_font_face(FONT, 0, 0)
    ctx.set_font_size(H * 0.036)
    lines = wrap(ctx, text, W * 0.8)
    lh = H * 0.048
    y0 = H * 0.93 - lh * (len(lines) - 1)
    ctx.set_source_rgba(0, 0, 0, 0.5 * a)
    ctx.rectangle(W * 0.07, y0 - lh * 0.85, W * 0.86, lh * len(lines) + lh * 0.35); ctx.fill()
    for i, ln in enumerate(lines):
        e = ctx.text_extents(ln)
        ctx.move_to(W / 2 - e.x_advance / 2, y0 + i * lh)
        ctx.set_source_rgba(1, 0.97, 0.88, a); ctx.show_text(ln)
    ctx.restore()


def caption(ctx, W, H, text, a):
    """chú thích góc trên trái: địa danh, năm."""
    if a <= 0:
        return
    ctx.save()
    ctx.select_font_face(FONT, 1, 1)
    ctx.set_font_size(H * 0.034)
    e = ctx.text_extents(text)
    ctx.set_source_rgba(0, 0, 0, 0.45 * a)
    ctx.rectangle(W * 0.03, H * 0.05, e.x_advance + H * 0.04, H * 0.06); ctx.fill()
    ctx.move_to(W * 0.03 + H * 0.02, H * 0.092)
    ctx.set_source_rgba(0.98, 0.86, 0.55, a); ctx.show_text(text)
    ctx.restore()


MAP_SAFE_K = 0.82       # tỉ lệ thu sơ đồ vào vùng an toàn trên phụ đề
MAP_SAFE_TOP = 0.015    # lề trên (phần của H)


def tactical_map(ctx, W, H, spec, t, a=1.0):
    """spec: rivers, land, labels, arrows, marks; tọa độ chuẩn hóa 0..1. t là giây kể từ lúc mở bản đồ."""
    ctx.save()
    ctx.push_group()
    # giấy cũ
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.1, W / 2, H / 2, W * 0.7)
    g.add_color_stop_rgb(0, 0.93, 0.86, 0.68)
    g.add_color_stop_rgb(1, 0.72, 0.60, 0.40)
    ctx.set_source(g); ctx.paint()
    # vùng an toàn: phụ đề (SRT) nằm ở ~18% đáy khung, nên cả sơ đồ (kể cả chú thích "ước lệ" ở đáy)
    # thu vào phần trên, giấy cũ vẫn phủ trọn khung.
    ctx.save()
    ctx.translate(W * (1 - MAP_SAFE_K) / 2, H * MAP_SAFE_TOP)
    ctx.scale(MAP_SAFE_K, MAP_SAFE_K)
    ctx.rectangle(0, 0, W, H); ctx.clip()      # đất/sông vẽ tràn mép không lộ ra lề giấy
    P = lambda p: (p[0] * W, p[1] * H)
    for poly in spec.get("land", []):
        ctx.move_to(*P(poly[0]))
        for p in poly[1:]:
            ctx.line_to(*P(p))
        ctx.close_path()
        ctx.set_source_rgba(0.55, 0.62, 0.40, 0.5); ctx.fill()
    for m in spec.get("mountains", []):
        x, y = P(m)
        ctx.move_to(x - H * 0.025, y); ctx.line_to(x, y - H * 0.04); ctx.line_to(x + H * 0.025, y)
        ctx.set_source_rgba(0.35, 0.28, 0.18, 0.8); ctx.set_line_width(H * 0.004); ctx.stroke()
    for river in spec.get("rivers", []):
        w = river.get("w", 0.03) * H
        pts = [P(p) for p in river["path"]]
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        ctx.set_line_join(1); ctx.set_line_cap(1)
        ctx.set_line_width(w + H * 0.006); ctx.set_source_rgb(0.30, 0.36, 0.38); ctx.stroke_preserve()
        ctx.set_line_width(w); ctx.set_source_rgb(0.45, 0.62, 0.70); ctx.stroke()
    for mk in spec.get("marks", []):
        x, y = P(mk["at"])
        if mk.get("type") == "stakes":
            r = mk.get("r", 0.04) * W
            ap = clamp((t - mk.get("t0", 0)) / 1.0, 0, 1)
            for i in range(int(18 * ap)):
                ang = i * 2.399
                rr = r * math.sqrt((i + 0.5) / 18)
                cx, cy = x + math.cos(ang) * rr, y + math.sin(ang) * rr * 0.5
                ctx.move_to(cx - 4, cy - 4); ctx.line_to(cx + 4, cy + 4)
                ctx.move_to(cx + 4, cy - 4); ctx.line_to(cx - 4, cy + 4)
            ctx.set_source_rgb(0.25, 0.12, 0.05); ctx.set_line_width(2); ctx.stroke()
        elif mk.get("type") == "camp":
            ctx.rectangle(x - 10, y - 10, 20, 20)
            ctx.set_source_rgb(*TEAM_COL.get(mk.get("team", "A"))); ctx.fill()
        elif mk.get("type") == "cross":
            ap = clamp((t - mk.get("t0", 0)) / 0.5, 0, 1)
            if ap > 0:
                s = H * 0.03 * ap
                ctx.move_to(x - s, y - s); ctx.line_to(x + s, y + s); ctx.move_to(x + s, y - s); ctx.line_to(x - s, y + s)
                ctx.set_source_rgb(0.7, 0.05, 0.05); ctx.set_line_width(H * 0.008); ctx.stroke()
    for arw in spec.get("arrows", []):
        t0, t1 = arw.get("t0", 0), arw.get("t1", 3)
        k = smooth((t - t0) / max(0.01, t1 - t0))
        if k <= 0:
            continue
        pts = [P(p) for p in arw["path"]]
        segs = [math.dist(a_, b_) for a_, b_ in zip(pts, pts[1:])]
        total = sum(segs) * k
        col = TEAM_COL.get(arw.get("team", "A"))
        ctx.move_to(*pts[0])
        acc, last, ang = 0.0, pts[0], 0.0
        for (a_, b_), L in zip(zip(pts, pts[1:]), segs):
            if acc + L >= total:
                u = (total - acc) / max(1e-6, L)
                last = (a_[0] + (b_[0] - a_[0]) * u, a_[1] + (b_[1] - a_[1]) * u)
                ang = math.atan2(b_[1] - a_[1], b_[0] - a_[0])
                ctx.line_to(*last)
                break
            ctx.line_to(*b_); acc += L; last = b_
            ang = math.atan2(b_[1] - a_[1], b_[0] - a_[0])
        ctx.set_line_width(H * arw.get("w", 0.012)); ctx.set_line_cap(1)
        ctx.set_dash([H * 0.02, H * 0.012] if arw.get("dash") else [])
        ctx.set_source_rgba(*col, 0.9); ctx.stroke()
        ctx.set_dash([])
        hs = H * 0.035
        ctx.move_to(last[0] + math.cos(ang) * hs, last[1] + math.sin(ang) * hs)
        ctx.line_to(last[0] + math.cos(ang + 2.5) * hs, last[1] + math.sin(ang + 2.5) * hs)
        ctx.line_to(last[0] + math.cos(ang - 2.5) * hs, last[1] + math.sin(ang - 2.5) * hs)
        ctx.close_path(); ctx.fill()
    ctx.select_font_face(FONT, 0, 1)
    for lb in spec.get("labels", []):
        if t < lb.get("t0", 0):
            continue
        ctx.set_font_size(H * lb.get("size", 0.03))
        x, y = P(lb["at"])
        e = ctx.text_extents(lb["text"])
        ctx.move_to(x - e.x_advance / 2, y)
        ctx.set_source_rgb(*(hex2rgb(lb["color"]) if "color" in lb else (0.2, 0.12, 0.05)))
        ctx.show_text(lb["text"])
    if spec.get("title"):
        ctx.set_font_size(H * 0.05)
        e = ctx.text_extents(spec["title"])
        ctx.move_to(W / 2 - e.x_advance / 2, H * 0.09)
        ctx.set_source_rgb(0.35, 0.08, 0.04); ctx.show_text(spec["title"])
    # khung viền
    ctx.rectangle(H * 0.02, H * 0.02, W - H * 0.04, H - H * 0.04)
    ctx.set_source_rgb(0.35, 0.22, 0.10); ctx.set_line_width(H * 0.006); ctx.stroke()
    ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)
    ctx.restore()


def speech(ctx, W, H, who, text, a):
    """lời nhân vật trong trận: tên in đậm màu vàng, câu thoại trắng, nằm trên dòng lời dẫn."""
    if a <= 0 or not text:
        return
    ctx.save()
    ctx.select_font_face(FONT, 0, 1)
    ctx.set_font_size(H * 0.04)
    label = (who + ": ") if who else ""
    w1 = ctx.text_extents(label).x_advance
    ctx.select_font_face(FONT, 1, 1)
    w2 = ctx.text_extents(text).x_advance
    x0 = W / 2 - (w1 + w2) / 2
    y = H * 0.80
    ctx.set_source_rgba(0, 0, 0, 0.45 * a)
    ctx.rectangle(x0 - H * 0.02, y - H * 0.045, w1 + w2 + H * 0.04, H * 0.062); ctx.fill()
    ctx.select_font_face(FONT, 0, 1)
    ctx.move_to(x0, y); ctx.set_source_rgba(1.0, 0.82, 0.35, a); ctx.show_text(label)
    ctx.select_font_face(FONT, 1, 1)
    ctx.move_to(x0 + w1, y); ctx.set_source_rgba(1, 1, 1, a); ctx.show_text(text)
    ctx.restore()


def mobile_subtitle(ctx,W,H,text,a):
    """Balance one or two lines above the bottom inset and below the shouts."""
    if a <= 0 or not text:
        return
    ctx.save()
    ctx.select_font_face("DejaVu Sans",0,1)
    ctx.set_font_size(H*.043)
    width = lambda s: ctx.text_extents(s).x_advance
    lines = [text]
    if width(text) > W*.84:
        words = text.split()
        choices = [(' '.join(words[:i]),' '.join(words[i:])) for i in range(1,len(words))]
        if choices:
            lines = min(choices,key=lambda ab:max(map(width,ab)) - (.035*W if ab[0].endswith(',') else 0))
    ctx.set_font_size(H*.043*min(1,W*.88/max(1,max(map(width,lines)))))
    for i,ln in enumerate(lines):
        y = H*(.933-(len(lines)-1-i)*.056)
        ctx.move_to((W-width(ln))*.5,y)
        ctx.text_path(ln)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_source_rgba(.018,.023,.03,.87*a)
        ctx.set_line_width(H*.006)
        ctx.stroke_preserve()
        ctx.set_source_rgba(1,.976,.90,a)
        ctx.fill()
    ctx.restore()


def ost_rect(ctx, W, H, kind, lines, side="left"):
    """(x, y, w, h) của bảng chữ OST trên khung (cùng phép đo với ost_card)."""
    ctx.save()
    if kind == "label":
        ctx.select_font_face(FONT, 1, 1)
        fs = H * 0.032
        ctx.set_font_size(fs)
        w, h = ctx.text_extents(lines[0]).x_advance + 2 * fs * 0.55, fs * 1.7
    else:
        fs = H * (0.052 if kind == "title" else 0.040)
        ctx.select_font_face(FONT, 0, 1)
        ctx.set_font_size(fs)
        widths = [ctx.text_extents(t).x_advance for t in lines]
        k = min(1.0, W * 0.46 / max(widths)) if widths else 1.0
        fs *= k
        w = max(widths) * k + 2 * fs * 0.75
        h = fs * 1.32 * len(lines) + fs * 0.75 * 1.1
    ctx.restore()
    x = W * 0.03 if side != "right" else W - W * 0.03 - w
    return x, H * 0.135, w, h


def ost_card(ctx, W, H, kind, lines, a, side="left"):
    """chữ trên màn hình theo nhịp hình (OST): bảng giấy góc trên trái, dưới chú thích địa danh,
    trên vùng phụ đề. kind: board (1–3 dòng), title (tựa chương, chữ lớn), label (nhãn ngắn).
    side="right" (ostside-1): bảng sang góc trên phải khi góc trái đè đầu nhân vật."""
    if a <= 0 or not lines:
        return
    ctx.save()
    if kind == "label":
        ctx.select_font_face(FONT, 1, 1)
        fs = H * 0.032
        ctx.set_font_size(fs)
        e = ctx.text_extents(lines[0])
        x, y, pad = W * 0.03, H * 0.135, fs * 0.55
        if side == "right":
            x = W - W * 0.03 - (e.x_advance + 2 * pad)
        ctx.set_source_rgba(0, 0, 0, 0.5 * a)
        ctx.rectangle(x, y, e.x_advance + 2 * pad, fs * 1.7); ctx.fill()
        ctx.move_to(x + pad, y + fs * 1.18)
        ctx.set_source_rgba(0.98, 0.86, 0.55, a); ctx.show_text(lines[0])
        ctx.restore()
        return
    fs = H * (0.052 if kind == "title" else 0.040)
    ctx.select_font_face(FONT, 0, 1)
    ctx.set_font_size(fs)
    widths = [ctx.text_extents(t).x_advance for t in lines]
    maxw = W * 0.46
    k = min(1.0, maxw / max(widths)) if widths else 1.0
    if k < 1.0:
        fs *= k
        ctx.set_font_size(fs)
        widths = [w * k for w in widths]
    pad, lh = fs * 0.75, fs * 1.32
    w = max(widths) + 2 * pad
    h = lh * len(lines) + pad * 1.1
    x, y = W * 0.03, H * 0.135
    if side == "right":
        x = W - W * 0.03 - w
    # giấy dó: nền ngà, viền mực nâu, đường chỉ trong
    ctx.set_source_rgba(0.95, 0.90, 0.78, 0.94 * a)
    ctx.rectangle(x, y, w, h); ctx.fill()
    ctx.set_line_width(max(1.5, H * 0.003))
    ctx.set_source_rgba(0.42, 0.29, 0.16, 0.95 * a)
    ctx.rectangle(x, y, w, h); ctx.stroke()
    ctx.set_line_width(max(1.0, H * 0.0012))
    ctx.rectangle(x + fs * 0.22, y + fs * 0.22, w - fs * 0.44, h - fs * 0.44); ctx.stroke()
    ctx.set_source_rgba(0.20, 0.12, 0.06, a)
    for i, t in enumerate(lines):
        ctx.move_to(x + pad, y + pad * 0.55 + lh * (i + 0.78))
        ctx.show_text(t)
    ctx.restore()
