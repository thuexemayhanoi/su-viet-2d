# -*- coding: utf-8 -*-
"""Bộ vẽ dùng chung cho các tài sản MAP_Pxx (giấy cũ cùng kiểu MAP_P13). Không phải tài sản riêng.

Mỗi MAP_Pxx.py chỉ khai báo SPECS (dữ liệu) rồi gọi draw() ở đây. Hai kiểu trang:
  - sơ đồ (map): biển/đất/sông/núi nhìn từ trên, có thể đặt trong một khung "panel" giữa trang giấy;
  - bảng tên (board): phong cảnh ước lệ nhìn ngang (dãy núi mực nhạt, mặt nước, bờ cây) làm nền cho
    thẻ tên/thẻ năm. Dùng khi kịch bản ghi "không sơ đồ / không dùng như bản đồ".
Mọi tọa độ chuẩn hóa 0..1 theo khung 16:9; khung hẹp hơn 3:2 thì đặt trang 16:9 vào giữa (như MAP_P13).

progress 0→1 mở dần: tựa → địa hình + chú thích chân → từng mục (nhãn, thẻ, chấm, ghi chú) → tô điểm nhấn.
t (giây) chỉ làm chuyển động nhẹ: sóng, gợn nước, dòng chảy, nhịp sáng điểm nhấn.
Không ảnh, không mạng; chỉ cairo + stdlib.
"""
import math

import cairo

FONT = "DejaVu Serif"
FONT_S = "DejaVu Sans"
INK = (0.24, 0.15, 0.07)
HALO = (0.95, 0.90, 0.76)
SEA = (0.56, 0.68, 0.70)
LAND = (0.80, 0.78, 0.58)
LAND_EDGE = (0.36, 0.30, 0.18)
RIVER = (0.45, 0.62, 0.70)
CARD = (0.97, 0.93, 0.82)
GOLD = (0.80, 0.55, 0.12)
# hai hệ màu nhận diện (cùng sắc với hud.TEAM_COL nhưng dịu hơn cho nền giấy): a = Đại Việt, b = phía đối địch
TONE = {"a": (0.62, 0.16, 0.09), "b": (0.15, 0.25, 0.45), "n": INK, "m": (0.38, 0.33, 0.27)}
NOTE_MAP = "Sơ đồ ước lệ, không theo tỉ lệ"
NOTE_BOARD = "Minh họa ước lệ, không theo tỉ lệ – không phải bản đồ"


# ---------------------------------------------------------------- tiện ích
def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def reveal(progress, p0, d=0.07):
    return smooth((progress - p0) / max(1e-6, d))


def projector(lon0, lon1, lat0, lat1, box=(0.0, 0.0, 1.0, 1.0)):
    """kinh/vĩ độ → tọa độ chuẩn hóa trong hộp box=(x0, y0, x1, y1) của khung. Chỉ để vẽ phác bờ biển."""
    bx0, by0, bx1, by1 = box

    def p(lon, lat):
        return (bx0 + (lon - lon0) / (lon1 - lon0) * (bx1 - bx0), by0 + (lat1 - lat) / (lat1 - lat0) * (by1 - by0))
    return p


def _path(ctx, pts, W, H, close=True):
    ctx.move_to(pts[0][0] * W, pts[0][1] * H)
    for x, y in pts[1:]:
        ctx.line_to(x * W, y * H)
    if close:
        ctx.close_path()


def _round_rect(ctx, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


def _noise(x, seed):
    """nhiễu 1 chiều tất định (tổng sin) cho đường núi/bờ cây."""
    s = seed * 1.7
    return (math.sin(x * 6.1 + s) * 0.50 + math.sin(x * 13.7 + s * 2.3) * 0.28
            + math.sin(x * 29.3 + s * 0.7) * 0.14 + math.sin(x * 61.0 + s * 3.1) * 0.08)


def text_w(ctx, txt, size, bold=False, font=FONT):
    ctx.select_font_face(font, 0, 1 if bold else 0)
    ctx.set_font_size(size)
    return ctx.text_extents(txt).x_advance


def label(ctx, W, H, text, x, y, size, a, bold=True, color=INK, font=FONT, halo=True, align="c", spacing=0.0):
    """chữ có quầng giấy (đọc được trên sông/núi). x, y là pixel; size là tỉ lệ theo H. Trả (x0, y0, x1, y1)."""
    if a <= 0 or not text:
        return None
    fs = H * size
    ctx.select_font_face(font, 0, 1 if bold else 0)
    ctx.set_font_size(fs)
    if spacing:
        widths = [ctx.text_extents(c).x_advance for c in text]
        tw = sum(widths) + spacing * fs * (len(text) - 1)
    else:
        widths = None
        tw = ctx.text_extents(text).x_advance
    x0 = x - tw / 2 if align == "c" else (x - tw if align == "r" else x)

    def run(op):
        ctx.new_path()
        if widths is None:
            ctx.move_to(x0, y)
            op(text)
        else:
            cx = x0
            for c, w in zip(text, widths):
                ctx.move_to(cx, y)
                op(c)
                cx += w + spacing * fs
    if halo:
        run(ctx.text_path)
        ctx.set_source_rgba(HALO[0], HALO[1], HALO[2], 0.85 * a)
        ctx.set_line_width(fs * 0.22)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()
    ctx.set_source_rgba(color[0], color[1], color[2], a)
    run(ctx.show_text)
    ctx.new_path()
    return (x0, y - fs * 0.80, x0 + tw, y + fs * 0.25)


# ---------------------------------------------------------------- nền giấy
_PAPER = {}


def _paper(W, H):
    """giấy cũ: gradient tròn như MAP_P13 + vài vệt ố và thớ giấy mảnh (tất định), dựng một lần mỗi cỡ khung."""
    key = (int(round(W)), int(round(H)))
    surf = _PAPER.get(key)
    if surf is None:
        if len(_PAPER) > 4:
            _PAPER.clear()
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, max(1, key[0]), max(1, key[1]))
        c = cairo.Context(surf)
        g = cairo.RadialGradient(W / 2, H / 2, H * 0.1, W / 2, H / 2, W * 0.7)
        g.add_color_stop_rgb(0, 0.93, 0.86, 0.68)
        g.add_color_stop_rgb(1, 0.72, 0.60, 0.40)
        c.set_source(g)
        c.paint()
        for i in range(7):                                   # vệt ố tròn mờ
            cx = ((i * 0.377 + 0.11) % 1.0) * W
            cy = ((i * 0.613 + 0.23) % 1.0) * H
            r = H * (0.10 + 0.05 * ((i * 0.29) % 1.0))
            rg = cairo.RadialGradient(cx, cy, 0, cx, cy, r)
            rg.add_color_stop_rgba(0, 0.62, 0.48, 0.28, 0.10)
            rg.add_color_stop_rgba(1, 0.62, 0.48, 0.28, 0.0)
            c.set_source(rg)
            c.paint()
        c.set_line_width(max(0.5, H * 0.0012))
        for i in range(60):                                  # thớ giấy
            x = ((i * 0.1618 + 0.07) % 1.0) * W
            y = ((i * 0.4142 + 0.31) % 1.0) * H
            ln = H * (0.03 + 0.05 * ((i * 0.7071) % 1.0))
            ang = 0.15 * math.sin(i * 1.3)
            c.move_to(x, y)
            c.line_to(x + math.cos(ang) * ln, y + math.sin(ang) * ln)
            c.set_source_rgba(0.55, 0.43, 0.25, 0.10)
            c.stroke()
        _PAPER[key] = surf
    return surf


# ---------------------------------------------------------------- địa hình kiểu sơ đồ (nhìn từ trên)
def _waves(ctx, W, H, rows, t, x0=0.0, x1=1.0, y0=0.0, y1=1.0, a=1.0):
    ctx.new_path()
    drift = (t * 0.006) % 0.05
    for i in range(rows):
        x = (x0 + ((i * 0.137 + 0.05 + drift) % 0.92) * (x1 - x0)) * W
        y = (y0 + ((i * 0.083 + 0.04) % 0.94) * (y1 - y0)) * H
        L = H * 0.06
        ctx.move_to(x, y)
        ctx.curve_to(x + L / 6, y - L / 10, x + L / 3, y - L / 10, x + L / 2, y)
        ctx.curve_to(x + 2 * L / 3, y + L / 10, x + 5 * L / 6, y + L / 10, x + L, y)
    ctx.set_source_rgba(0.30, 0.40, 0.44, 0.45 * a)
    ctx.set_line_width(max(1.0, H * 0.0022))
    ctx.stroke()


def _leaves(ctx, W, H, s, t):
    """tiền cảnh lá (góc khung), lay rất nhẹ theo t."""
    for cl in s.get("leaves") or []:
        cx, cy = cl["at"][0] * W, cl["at"][1] * H
        n = cl.get("n", 7)
        for i in range(n):
            ang = cl.get("dir", 0.0) + (i - (n - 1) / 2) * cl.get("spread", 0.28) + 0.03 * math.sin(t * 0.9 + i)
            L = H * cl.get("len", 0.16) * (0.75 + 0.25 * math.sin(i * 2.3 + 1.1) ** 2)
            wdt = L * 0.22
            ex, ey = cx + math.cos(ang) * L, cy + math.sin(ang) * L
            nx, ny = -math.sin(ang) * wdt, math.cos(ang) * wdt
            ctx.new_path()
            ctx.move_to(cx, cy)
            ctx.curve_to(cx + math.cos(ang) * L * 0.3 + nx, cy + math.sin(ang) * L * 0.3 + ny,
                         cx + math.cos(ang) * L * 0.7 + nx, cy + math.sin(ang) * L * 0.7 + ny, ex, ey)
            ctx.curve_to(cx + math.cos(ang) * L * 0.7 - nx, cy + math.sin(ang) * L * 0.7 - ny,
                         cx + math.cos(ang) * L * 0.3 - nx, cy + math.sin(ang) * L * 0.3 - ny, cx, cy)
            ctx.set_source_rgba(0.20, 0.26, 0.14, 0.78)
            ctx.fill_preserve()
            ctx.set_source_rgba(0.12, 0.14, 0.08, 0.8)
            ctx.set_line_width(max(1.0, H * 0.0018))
            ctx.stroke()
            ctx.move_to(cx, cy)
            ctx.line_to(ex, ey)
            ctx.set_source_rgba(0.55, 0.60, 0.40, 0.55)
            ctx.stroke()


def _map_terrain(ctx, W, H, s, t):
    box = s.get("panel")
    if box:
        bx0, by0, bx1, by1 = box
        ctx.save()
        ctx.rectangle(bx0 * W, by0 * H, (bx1 - bx0) * W, (by1 - by0) * H)
        ctx.clip()
    sea = s.get("sea") or []
    for poly in sea:
        ctx.new_path()
        _path(ctx, poly, W, H)
        ctx.set_source_rgba(SEA[0], SEA[1], SEA[2], 0.55)
        ctx.fill()
    if sea and s.get("waves", 18):
        ctx.save()                                           # sóng chỉ trong biển, ngoài đất
        ctx.new_path()
        for poly in sea:
            _path(ctx, poly, W, H)
        ctx.clip()
        wb = s.get("wave_box") or (box or (0.0, 0.0, 1.0, 1.0))
        _waves(ctx, W, H, s.get("waves", 18), t, wb[0], wb[2], wb[1], wb[3])
        ctx.restore()
    for poly in s.get("land") or []:
        ctx.new_path()
        _path(ctx, poly, W, H)
        ctx.set_source_rgb(*LAND)
        ctx.fill_preserve()
        ctx.set_source_rgba(0.55, 0.62, 0.40, 0.35)
        ctx.fill_preserve()
        ctx.set_source_rgb(*LAND_EDGE)
        ctx.set_line_width(H * 0.003)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()
    grass = s.get("grass") or []
    if grass:                                                # ký hiệu cỏ thảo nguyên: chùm 3 nét
        ctx.new_path()
        for gx, gy in grass:
            x, y = gx * W, gy * H
            for dx, ang in ((-0.006, -0.5), (0.0, 0.0), (0.006, 0.5)):
                ctx.move_to(x + dx * H, y)
                ctx.line_to(x + dx * H + math.sin(ang) * H * 0.012, y - math.cos(ang) * H * 0.016)
        ctx.set_source_rgba(0.38, 0.42, 0.18, 0.85)
        ctx.set_line_width(max(1.0, H * 0.0028))
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
    ctx.new_path()
    ms = s.get("mountain_size", 1.0)
    for mx, my in s.get("mountains") or []:
        x, y = mx * W, my * H
        ctx.move_to(x - H * 0.022 * ms, y)
        ctx.line_to(x, y - H * 0.034 * ms)
        ctx.line_to(x + H * 0.022 * ms, y)
    ctx.set_source_rgba(0.35, 0.28, 0.18, 0.8)
    ctx.set_line_width(H * 0.0035)
    ctx.set_line_join(cairo.LINE_JOIN_MITER)
    ctx.stroke()
    for r in s.get("rivers") or []:
        ctx.new_path()
        _path(ctx, r["path"], W, H, close=False)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_width(r["w"] * H + H * 0.004)
        ctx.set_source_rgb(0.30, 0.36, 0.38)
        ctx.stroke_preserve()
        ctx.set_line_width(r["w"] * H)
        ctx.set_source_rgb(*RIVER)
        ctx.stroke_preserve()
        ctx.set_dash([H * 0.010, H * 0.022], -t * H * 0.02)  # dòng chảy: nét sáng trôi chậm
        ctx.set_line_width(max(1.0, r["w"] * H * 0.35))
        ctx.set_source_rgba(0.88, 0.94, 0.96, 0.55)
        ctx.stroke()
        ctx.set_dash([])
    if box:
        ctx.restore()
        ctx.new_path()                                       # viền khung sơ đồ: hai nét
        ctx.rectangle(bx0 * W, by0 * H, (bx1 - bx0) * W, (by1 - by0) * H)
        ctx.set_source_rgb(0.35, 0.22, 0.10)
        ctx.set_line_width(H * 0.004)
        ctx.stroke()
        ctx.rectangle(bx0 * W - H * 0.008, by0 * H - H * 0.008, (bx1 - bx0) * W + H * 0.016,
                      (by1 - by0) * H + H * 0.016)
        ctx.set_line_width(H * 0.0016)
        ctx.stroke()


# ---------------------------------------------------------------- địa hình kiểu phong cảnh (nhìn ngang)
def _ridge_pts(L, W, H):
    x0, x1 = L.get("x0", -0.02), L.get("x1", 1.02)
    n = 90
    pts = []
    for i in range(n + 1):
        u = i / n
        x = x0 + (x1 - x0) * u
        env = math.sin(math.pi * min(1.0, max(0.0, (u - L.get("e0", 0.0)) / max(1e-3, L.get("e1", 1.0) - L.get("e0", 0.0)))))
        env = env ** L.get("peak", 0.6) if L.get("peak") else 1.0
        h = L["amp"] * (0.55 + 0.45 * _noise(x * L.get("freq", 1.0), L.get("seed", 1))) * (env if L.get("peak") else 1.0)
        pts.append((x * W, (L["y"] - max(0.0, h)) * H))
    return pts


def _ridges(ctx, W, H, ridges):
    for L in ridges:                                         # dãy núi mực nhạt, xa nhạt gần đậm, chân núi tan vào sương
        pts = _ridge_pts(L, W, H)
        tone = L.get("tone", 0.5)
        ctx.new_path()
        ctx.move_to(pts[0][0], (L["y"] + 0.12) * H)
        for x, y in pts:
            ctx.line_to(x, y)
        ctx.line_to(pts[-1][0], (L["y"] + 0.12) * H)
        ctx.close_path()
        top = L["y"] - L["amp"]
        g = cairo.LinearGradient(0, top * H, 0, (L["y"] + 0.10) * H)
        c = (0.30 + 0.30 * (1 - tone), 0.30 + 0.25 * (1 - tone), 0.24 + 0.22 * (1 - tone))
        g.add_color_stop_rgba(0.0, c[0], c[1], c[2], 0.55 + 0.35 * tone)
        g.add_color_stop_rgba(0.75, c[0], c[1], c[2], 0.20 + 0.20 * tone)
        g.add_color_stop_rgba(1.0, c[0], c[1], c[2], 0.0)
        ctx.set_source(g)
        ctx.fill()
        ctx.new_path()                                       # nét mực sống núi
        ctx.move_to(*pts[0])
        for x, y in pts[1:]:
            ctx.line_to(x, y)
        ctx.set_source_rgba(0.22, 0.16, 0.10, 0.35 + 0.45 * tone)
        ctx.set_line_width(H * (0.0018 + 0.0022 * tone))
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()


def _landscape(ctx, W, H, s, t):
    rid = s.get("ridges") or []
    _ridges(ctx, W, H, [L for L in rid if not L.get("front")])
    for m in s.get("mist") or []:                            # dải sương trôi chậm
        y = m["y"] * H
        x = ((m.get("x", 0.5) + t * m.get("v", 0.004)) % 1.4 - 0.2) * W
        g = cairo.RadialGradient(x, y, 0, x, y, m.get("r", 0.3) * W)
        g.add_color_stop_rgba(0, 0.96, 0.92, 0.82, 0.55)
        g.add_color_stop_rgba(1, 0.96, 0.92, 0.82, 0.0)
        ctx.save()
        ctx.translate(0, y)
        ctx.scale(1.0, m.get("flat", 0.18))
        ctx.translate(0, -y)
        ctx.set_source(g)
        ctx.paint()
        ctx.restore()
    rv = s.get("river_view")
    if rv:                                                   # dòng sông nhìn ngang: dải nước thu hẹp về chân trời
        ctx.new_path()
        _path(ctx, rv, W, H)
        g = cairo.LinearGradient(0, min(p[1] for p in rv) * H, 0, max(p[1] for p in rv) * H)
        g.add_color_stop_rgba(0, 0.70, 0.78, 0.78, 0.55)
        g.add_color_stop_rgba(1, 0.50, 0.64, 0.68, 0.80)
        ctx.set_source(g)
        ctx.fill_preserve()
        ctx.set_source_rgba(0.30, 0.34, 0.32, 0.6)
        ctx.set_line_width(H * 0.0025)
        ctx.stroke()
        ys = [p[1] for p in rv]
        ya, yb = min(ys), max(ys)
        ctx.save()
        ctx.new_path()
        _path(ctx, rv, W, H)
        ctx.clip()
        ctx.new_path()
        for i in range(14):                                  # gợn nước: ngắn ở xa, dài ở gần, trôi theo t
            f = ((i * 0.618 + t * 0.03) % 1.0)
            y = (ya + (yb - ya) * f ** 1.4) * H
            L = W * (0.02 + 0.10 * f)
            x = (0.18 + ((i * 0.377) % 0.64)) * W
            ctx.move_to(x - L / 2, y)
            ctx.line_to(x + L / 2, y)
        ctx.set_source_rgba(0.93, 0.96, 0.96, 0.75)
        ctx.set_line_width(max(1.0, H * 0.0025))
        ctx.stroke()
        ctx.restore()
    wt = s.get("water")
    if wt:                                                   # mặt nước tiền cảnh nhiều lớp
        y0, y1 = wt["y0"] * H, wt.get("y1", 1.0) * H
        g = cairo.LinearGradient(0, y0, 0, y1)
        g.add_color_stop_rgba(0, 0.62, 0.72, 0.72, 0.0)
        g.add_color_stop_rgba(0.12, 0.60, 0.70, 0.72, 0.55)
        g.add_color_stop_rgba(1, 0.46, 0.60, 0.66, 0.80)
        ctx.rectangle(0, y0, W, y1 - y0)
        ctx.set_source(g)
        ctx.fill()
        for j in range(3):                                   # các lớp nước đậm nhạt xen nhau, trôi rất chậm
            f0 = 0.18 + 0.27 * j
            ya = y0 + (y1 - y0) * f0
            hb = (y1 - y0) * (0.06 + 0.03 * j)
            ctx.new_path()
            ctx.move_to(0, ya)
            for i in range(0, 41):
                x = W * i / 40
                ctx.line_to(x, ya + H * 0.006 * math.sin(i * 0.7 + t * 0.4 + j * 2.0))
            for i in range(40, -1, -1):
                x = W * i / 40
                ctx.line_to(x, ya + hb + H * 0.006 * math.sin(i * 0.6 + t * 0.35 + j * 1.3))
            ctx.close_path()
            ctx.set_source_rgba(0.32, 0.44, 0.48, 0.16)
            ctx.fill()
        ctx.new_path()
        rows = wt.get("rows", 7)
        for j in range(rows):
            f = (j + 0.5) / rows
            y = y0 + (y1 - y0) * (0.12 + 0.88 * f)
            ph = t * (0.4 + 0.3 * f) + j * 1.7
            seg = W * (0.05 + 0.06 * f)
            gap = W * (0.05 + 0.03 * f)
            x = -((ph * W * 0.01) % (seg + gap))
            while x < W:
                ctx.move_to(x, y)
                ctx.curve_to(x + seg / 3, y - H * 0.004, x + 2 * seg / 3, y + H * 0.004, x + seg, y)
                x += seg + gap
        ctx.set_source_rgba(0.93, 0.96, 0.96, 0.60)
        ctx.set_line_width(max(1.0, H * 0.0022))
        ctx.stroke()
    _ridges(ctx, W, H, [L for L in rid if L.get("front")])   # đồi tiền cảnh che mép sông
    rules = s.get("rules")
    if rules:                                                # bảng niên biểu: dòng kẻ mảnh như sổ ghi
        ctx.new_path()
        for y in rules:
            ctx.move_to(W * 0.06, y * H)
            ctx.line_to(W * 0.94, y * H)
        ctx.set_source_rgba(0.45, 0.33, 0.18, 0.28)
        ctx.set_line_width(max(1.0, H * 0.0018))
        ctx.stroke()
    tr = s.get("trees")
    if tr:                                                   # bờ cây ước lệ (tán tròn mực nhạt)
        ctx.new_path()
        n = tr.get("n", 16)
        for i in range(n):
            u = (i + 0.5) / n
            x = (tr.get("x0", 0.0) + (tr.get("x1", 1.0) - tr.get("x0", 0.0)) * u) * W
            h = H * tr.get("h", 0.07) * (0.7 + 0.3 * _noise(u * 3.0, tr.get("seed", 2)))
            y = tr["y"] * H
            ctx.move_to(x, y)
            ctx.line_to(x, y - h * 0.55)
            for dx, dy, rr in ((-0.28, -0.62, 0.24), (0.26, -0.66, 0.22), (0.0, -0.86, 0.28)):
                ctx.new_sub_path()
                ctx.arc(x + dx * h, y + dy * h, h * rr * (0.9 + 0.2 * math.sin(i * 1.7)), 0, math.tau)
        ctx.set_source_rgba(0.26, 0.28, 0.18, 0.55)
        ctx.set_line_width(H * 0.0026)
        ctx.stroke_preserve()
        ctx.set_source_rgba(0.38, 0.43, 0.27, 0.45)
        ctx.fill()


# ---------------------------------------------------------------- các mục hiện dần
def _card(ctx, W, H, it, k, t):
    tone = TONE.get(it.get("tone", "n"), INK)
    size = H * it.get("size", 0.050)
    subs = it.get("sub") or []
    if isinstance(subs, str):
        subs = [subs]
    ss = size * it.get("sub_ratio", 0.64)
    tw = text_w(ctx, it["text"], size, bold=True)
    sw = max([text_w(ctx, x, ss, font=FONT_S) for x in subs] or [0.0])
    pad = H * 0.022
    band = H * 0.012
    w = max(tw, sw) + pad * 2 + band
    if it.get("w"):
        w = max(w, it["w"] * W)
    h = size * 1.25 + len(subs) * ss * 1.35 + pad * 1.1
    cx, cy = it["at"][0] * W, it["at"][1] * H + (1 - k) * H * 0.02
    x, y = cx - w / 2, cy - h / 2
    ctx.new_path()
    _round_rect(ctx, x + H * 0.005, y + H * 0.006, w, h, H * 0.012)
    ctx.set_source_rgba(0.25, 0.16, 0.06, 0.22 * k)
    ctx.fill()
    _round_rect(ctx, x, y, w, h, H * 0.012)
    muted = it.get("tone") == "m"
    ctx.set_source_rgba(CARD[0], CARD[1], CARD[2], (0.80 if muted else 0.95) * k)
    ctx.fill_preserve()
    ctx.save()
    ctx.clip()
    ctx.rectangle(x, y, band, h)                             # dải màu nhận diện bên trái thẻ
    ctx.set_source_rgba(tone[0], tone[1], tone[2], 0.9 * k)
    ctx.fill()
    ctx.restore()
    _round_rect(ctx, x, y, w, h, H * 0.012)
    if it.get("dashed"):
        ctx.set_dash([H * 0.010, H * 0.006])
    ctx.set_source_rgba(tone[0] * 0.8, tone[1] * 0.8, tone[2] * 0.8, 0.9 * k)
    ctx.set_line_width(H * 0.0028)
    ctx.stroke()
    ctx.set_dash([])
    tx = x + band + (w - band) / 2
    ty = y + pad * 0.55 + size * 0.95
    label(ctx, W, H, it["text"], tx, ty, size / H, k, bold=True, color=tone, halo=False)
    for i, sub in enumerate(subs):
        label(ctx, W, H, sub, tx, ty + ss * 1.35 * (i + 1), ss / H, k, bold=False, color=INK, font=FONT_S, halo=False)
    return (x, y, x + w, y + h)


def _compass(ctx, W, H, it, k, t):
    cx, cy, r = it["at"][0] * W, it["at"][1] * H, it.get("r", 0.07) * H
    ctx.save()
    ctx.translate(cx, cy)
    hl = it.get("hl")
    if hl:                                                   # tô góc phần tư được nhắc (vd. Đông Bắc)
        a0 = {"NE": -math.pi / 2, "NW": math.pi, "SE": 0.0, "SW": math.pi / 2}[hl]
        pulse = 0.75 + 0.25 * math.sin(t * 2.4)
        ctx.new_path()
        ctx.move_to(0, 0)
        ctx.arc(0, 0, r * 0.98, a0, a0 + math.pi / 2)
        ctx.close_path()
        tone = TONE.get(it.get("tone", "a"))
        ctx.set_source_rgba(tone[0], tone[1], tone[2], 0.30 * k * pulse)
        ctx.fill()
    ctx.new_path()
    ctx.arc(0, 0, r, 0, math.tau)
    ctx.set_source_rgba(CARD[0], CARD[1], CARD[2], 0.35 * k)
    ctx.fill_preserve()
    ctx.set_source_rgba(INK[0], INK[1], INK[2], 0.85 * k)
    ctx.set_line_width(H * 0.0028)
    ctx.stroke()
    ctx.new_path()
    for i in range(8):
        ang = i * math.pi / 4
        r0 = r * (0.78 if i % 2 else 0.62)
        ctx.move_to(math.cos(ang) * r0, math.sin(ang) * r0)
        ctx.line_to(math.cos(ang) * r, math.sin(ang) * r)
    ctx.set_line_width(H * 0.002)
    ctx.stroke()
    ctx.new_path()                                           # kim chỉ Bắc
    ctx.move_to(0, -r * 0.92)
    ctx.line_to(r * 0.16, 0)
    ctx.line_to(0, r * 0.18)
    ctx.line_to(-r * 0.16, 0)
    ctx.close_path()
    ctx.set_source_rgba(INK[0], INK[1], INK[2], 0.9 * k)
    ctx.fill()
    ctx.new_path()
    ctx.move_to(0, r * 0.92)
    ctx.line_to(r * 0.16, 0)
    ctx.line_to(-r * 0.16, 0)
    ctx.close_path()
    ctx.set_source_rgba(INK[0], INK[1], INK[2], 0.35 * k)
    ctx.fill()
    ctx.restore()
    label(ctx, W, H, "Bắc", cx, cy - r - H * 0.012, 0.032, k, bold=True)
    if it.get("text"):
        label(ctx, W, H, it["text"], cx + r * 0.5, cy + r + H * 0.045, it.get("size", 0.036), k, bold=True,
              color=TONE.get(it.get("tone", "a")))
    return (cx - r, cy - r, cx + r, cy + r)


def _draw_item(ctx, W, H, it, k, t):
    kind = it.get("kind", "label")
    if kind == "label":
        x, y = it["at"][0] * W, it["at"][1] * H + (1 - k) * H * 0.012
        col = TONE.get(it.get("tone", "n"), INK)
        bb = label(ctx, W, H, it["text"], x, y, it.get("size", 0.04), k, bold=it.get("bold", True), color=col,
                   font=it.get("font", FONT), align=it.get("align", "c"), spacing=it.get("spacing", 0.0))
        for i, sub in enumerate(([it["sub"]] if isinstance(it.get("sub"), str) else it.get("sub")) or []):
            ss = it.get("sub_size", 0.03)
            sb = label(ctx, W, H, sub, x, y + H * (ss * 1.3 * (i + 1) + 0.004), ss, k, bold=False, font=FONT_S,
                       align=it.get("align", "c"), color=TONE["m"] if it.get("sub_muted", True) else INK)
            if bb and sb:
                bb = (min(bb[0], sb[0]), bb[1], max(bb[2], sb[2]), sb[3])
        return bb
    if kind == "card":
        return _card(ctx, W, H, it, k, t)
    if kind == "dot":
        x, y = it["at"][0] * W, it["at"][1] * H
        r = H * it.get("r", 0.009) * (0.5 + 0.5 * k)
        ctx.new_path()
        ctx.arc(x, y, r, 0, math.tau)
        ctx.set_source_rgba(0.45, 0.10, 0.05, k)
        ctx.fill_preserve()
        ctx.set_source_rgba(HALO[0], HALO[1], HALO[2], k)
        ctx.set_line_width(H * 0.0025)
        ctx.stroke()
        return (x - r, y - r, x + r, y + r)
    if kind == "leader":
        ctx.new_path()
        ctx.move_to(it["from"][0] * W, it["from"][1] * H)
        ctx.line_to(it["to"][0] * W, it["to"][1] * H)
        ctx.set_source_rgba(INK[0], INK[1], INK[2], 0.7 * k)
        ctx.set_line_width(H * 0.0022)
        if it.get("dashed"):
            ctx.set_dash([H * 0.008, H * 0.006])
        ctx.stroke()
        ctx.set_dash([])
        return None
    if kind == "note":                                       # ghi chú nhỏ, có thể trong khung nét đứt
        x, y = it["at"][0] * W, it["at"][1] * H
        size = it.get("size", 0.032)
        lines = it["text"] if isinstance(it["text"], list) else [it["text"]]
        if it.get("box"):
            fs = H * size
            w = max(text_w(ctx, ln, fs, font=FONT_S) for ln in lines) + H * 0.04
            h = fs * 1.35 * len(lines) + H * 0.022
            ctx.new_path()
            _round_rect(ctx, x - w / 2, y - fs * 1.0 - H * 0.006, w, h, H * 0.010)
            ctx.set_source_rgba(CARD[0], CARD[1], CARD[2], 0.75 * k)
            ctx.fill_preserve()
            ctx.set_dash([H * 0.008, H * 0.006])
            col = TONE.get(it.get("tone", "m"))
            ctx.set_source_rgba(col[0], col[1], col[2], 0.85 * k)
            ctx.set_line_width(H * 0.0022)
            ctx.stroke()
            ctx.set_dash([])
        bb = None
        for i, ln in enumerate(lines):
            b = label(ctx, W, H, ln, x, y + i * H * size * 1.35, size, k, bold=it.get("bold", False), font=FONT_S,
                      color=TONE.get(it.get("tone", "n"), INK), halo=not it.get("box"))
            if b:
                bb = b if bb is None else (min(bb[0], b[0]), min(bb[1], b[1]), max(bb[2], b[2]), max(bb[3], b[3]))
        return bb
    if kind == "divider":
        x = it["x"] * W
        ctx.new_path()
        ctx.move_to(x, it["y0"] * H)
        ctx.line_to(x, it["y0"] * H + (it["y1"] - it["y0"]) * H * k)
        ctx.set_dash([H * 0.012, H * 0.008])
        ctx.set_source_rgba(INK[0], INK[1], INK[2], 0.7 * k)
        ctx.set_line_width(H * 0.003)
        ctx.stroke()
        ctx.set_dash([])
        return None
    if kind == "compass":
        return _compass(ctx, W, H, it, k, t)
    return None


def _highlight(ctx, W, H, it, bb, k, t):
    if not bb:
        return
    pulse = 0.5 + 0.5 * math.sin(t * 2.6)
    x0, y0, x1, y1 = bb
    if it.get("kind") in ("card", "compass") or it.get("hl_style") == "ring":
        m = H * (0.010 + 0.004 * pulse)
        ctx.new_path()
        _round_rect(ctx, x0 - m, y0 - m, (x1 - x0) + 2 * m, (y1 - y0) + 2 * m, H * 0.02)
        ctx.set_source_rgba(GOLD[0], GOLD[1], GOLD[2], (0.55 + 0.3 * pulse) * k)
        ctx.set_line_width(H * 0.005)
        ctx.stroke()
        return
    col = TONE.get(it.get("tone", "n"), INK) if it.get("tone") in ("a", "b") else GOLD
    yb = y1 + H * 0.006                                      # gạch chân bút lông dưới tên được nhấn
    ctx.new_path()
    ctx.move_to(x0 - H * 0.01, yb)
    xe = x0 - H * 0.01 + (x1 - x0 + H * 0.02) * k
    ctx.curve_to(x0 + (xe - x0) * 0.3, yb + H * 0.006, x0 + (xe - x0) * 0.7, yb - H * 0.004, xe, yb + H * 0.002)
    ctx.set_source_rgba(col[0], col[1], col[2], 0.75 + 0.2 * pulse)
    ctx.set_line_width(H * 0.007)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke()


def schedule(items, p_start=0.26, p_end=0.84):
    """mốc mở (p0, d) cho từng mục: mục có 'p' riêng giữ nguyên, còn lại chia đều [p_start, p_end]."""
    auto = [i for i, it in enumerate(items) if "p" not in it and not it.get("with_prev")]
    out = {}
    n = max(1, len(auto))
    step = (p_end - p_start) / n
    for j, i in enumerate(auto):
        out[i] = (p_start + j * step, max(0.05, min(0.10, step * 1.2)))
    for i, it in enumerate(items):
        if "p" in it:
            out[i] = (it["p"], it.get("d", 0.07))
        elif it.get("with_prev"):
            out[i] = out.get(i - 1, (p_start, 0.07))
    return out


# ---------------------------------------------------------------- vẽ trọn trang
def draw(ctx, W, H, s, t=0.0, a=1.0, progress=1.0):
    """vẽ trọn khung theo spec s. Khung hẹp hơn 3:2 (vd. 9:16) thì đặt trang 16:9 vào giữa, nền giấy hai đầu."""
    if a <= 0:
        return
    W, H = float(W), float(H)
    progress = 1.0 if progress is None else max(0.0, min(1.0, float(progress)))
    if W / H < 1.5:
        bh = W * 9.0 / 16.0
        ctx.save()
        ctx.push_group()
        ctx.set_source_rgb(0.80, 0.70, 0.50)
        ctx.paint()
        ctx.translate(0, (H - bh) / 2.0)
        ctx.rectangle(0, 0, W, bh)
        ctx.clip()
        _draw(ctx, W, bh, s, t, 1.0, progress)
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(a)
        ctx.restore()
        return
    _draw(ctx, W, H, s, t, a, progress)


def _draw(ctx, W, H, s, t, a, progress):
    ctx.save()
    ctx.rectangle(0, 0, W, H)
    ctx.clip()
    grouped = a < 0.999
    if grouped:
        ctx.push_group()
    ctx.set_source_surface(_paper(W, H), 0, 0)
    ctx.paint()
    k_ter = reveal(progress, s.get("p_terrain", 0.04), 0.20)
    if k_ter > 0:
        ctx.push_group()
        _landscape(ctx, W, H, s, t)
        _map_terrain(ctx, W, H, s, t)
        _leaves(ctx, W, H, s, t)
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(k_ter)
    items = s.get("items") or []
    sch = schedule(items, s.get("p_items", 0.26), s.get("p_items_end", 0.84))
    boxes = {}
    for i, it in enumerate(items):
        p0, d = sch[i]
        k = reveal(progress, p0, d)
        if k > 0:
            boxes[i] = _draw_item(ctx, W, H, it, k, t)
    k_hl = reveal(progress, s.get("p_hl", 0.86), 0.10)
    if k_hl > 0:
        for i, it in enumerate(items):
            if it.get("hl") and i in boxes:
                _highlight(ctx, W, H, it, boxes[i], k_hl, t)
    if s.get("title"):
        label(ctx, W, H, s["title"], W / 2, H * 0.105, 0.052, reveal(progress, 0.0, 0.08), bold=True)
    if s.get("note"):
        kn = reveal(progress, 0.06, 0.10)
        if kn > 0:
            fs = H * 0.034
            w = text_w(ctx, s["note"], fs) + H * 0.05
            h = H * 0.056
            ctx.new_path()
            ctx.rectangle((W - w) / 2, H * 0.935 - h * 0.72, w, h)
            ctx.set_source_rgba(0.93, 0.87, 0.70, 0.78 * kn)
            ctx.fill()
            label(ctx, W, H, s["note"], W / 2, H * 0.935, 0.034, kn, bold=False)
    ctx.new_path()
    ctx.rectangle(H * 0.02, H * 0.02, W - H * 0.04, H - H * 0.04)
    ctx.set_source_rgb(0.35, 0.22, 0.10)
    ctx.set_line_width(H * 0.006)
    ctx.stroke()
    if grouped:
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(a)
    ctx.restore()


def hud_spec(s):
    """rút gọn cho hud.tactical_map (land, mountains, rivers, labels, title); hud không tô biển, không thẻ."""
    labels = [{"text": it["text"], "at": it["at"], "size": it.get("size", 0.03)}
              for it in s.get("items") or [] if it.get("kind", "label") == "label"]
    if s.get("note"):
        labels.append({"text": s["note"], "at": (0.5, 0.955), "size": 0.03})
    return {"title": s.get("title", ""), "land": [list(p) for p in s.get("land") or []],
            "mountains": list(s.get("mountains") or []), "rivers": [dict(r) for r in s.get("rivers") or []],
            "marks": [], "labels": labels}


def load_kit(path):
    """nạp lại bộ vẽ này theo đường dẫn (giữ bản đã nạp nếu file không đổi). Dùng trong MAP_Pxx.py."""
    import importlib.util
    import os
    import sys
    mt = os.path.getmtime(path)
    key = "_su_viet_ban_do_kit"
    m = sys.modules.get(key)
    if m is None or getattr(m, "_MTIME", None) != mt:
        spec = importlib.util.spec_from_file_location(key, path)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        m._MTIME = mt
        sys.modules[key] = m
    return m
