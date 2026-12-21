# -*- coding: utf-8 -*-
"""Bộ vẽ dùng chung cho các sơ đồ giấy cũ MAP_P01 … MAP_P17 (cùng phong cách MAP_P13).

Không phải tài sản riêng (tên bắt đầu bằng "_"): các module MAP_Pxx nạp file này theo đường dẫn
bên cạnh chúng. Chỉ dùng cairo + thư viện chuẩn, không ảnh, không mạng.

Quy ước:
- Tọa độ chuẩn hóa 0..1 trong khung 16:9; khung hẹp hơn 3:2 thì đặt sơ đồ 16:9 vào giữa (như MAP_P13).
- progress 0→1 mở nội dung theo bước; reveal(progress, p0, dp) trả 0..1 cho một phần tử.
- t (giây) chỉ dùng cho chuyển động nhẹ: sóng, dòng nước, nhịp sáng của điểm nhấn.
- Bờ biển, sông vẽ sơ lược theo địa hình ngày nay, không ranh giới hành chính, không tọa độ ghi trên hình.
"""
import math

import cairo

FONT = "DejaVu Serif"
FONT_SANS = "DejaVu Sans"
INK = (0.24, 0.15, 0.07)
INK_SOFT = (0.40, 0.28, 0.15)
DOT = (0.45, 0.10, 0.05)
HL = (0.62, 0.24, 0.04)                 # mực nhấn (nâu đỏ) cho điểm/nhãn được làm rõ
SEA = (0.56, 0.68, 0.70)
LAND = (0.80, 0.78, 0.58)
LAND_EDGE = (0.36, 0.30, 0.18)
RIVER = (0.45, 0.62, 0.70)
RIVER_EDGE = (0.30, 0.36, 0.38)
HALO = (0.95, 0.90, 0.76)
CARD = (0.96, 0.92, 0.80)
NOTE = "Sơ đồ ước lệ, không theo tỉ lệ"

# ---------------------------------------------------------------- địa hình sơ lược (kinh độ, vĩ độ)
# Cùng nét với MAP_P13: bờ biển theo địa hình ngày nay, rất giản lược, chỉ để định hướng.
COAST = [(100.0, 16.5), (107.6, 16.5), (107.2, 16.9), (106.6, 17.5), (106.4, 18.0), (105.75, 18.8),
         (105.8, 19.3), (105.9, 19.8), (106.15, 20.0), (106.6, 20.4), (106.8, 20.75), (107.1, 20.95),
         (107.6, 21.25), (108.0, 21.5), (108.35, 21.6), (108.7, 21.6), (109.1, 21.45), (109.7, 21.0),
         (109.9, 20.4), (110.2, 20.25), (110.5, 20.6), (110.4, 21.2), (111.0, 21.5), (112.0, 21.8),
         (113.0, 22.1), (113.5, 22.2), (113.6, 22.5), (114.2, 22.3), (114.9, 22.6), (115.5, 22.7),
         (115.5, 24.5), (100.0, 24.5)]
HAINAN = [(108.6, 19.1), (108.7, 18.5), (109.5, 18.2), (110.1, 18.4), (110.5, 18.8), (111.0, 19.6),
          (110.7, 20.1), (110.2, 20.05), (109.6, 20.0), (109.2, 19.8), (108.7, 19.4)]
HONG = [(103.4, 22.8), (104.4, 22.1), (105.2, 21.4), (105.85, 21.03), (106.2, 20.6), (106.55, 20.28)]
BACH_DANG = [(106.45, 21.1), (106.68, 20.92), (106.86, 20.8)]
CHAU_GIANG = [(111.4, 23.45), (112.5, 23.12), (113.26, 23.1), (113.5, 22.75), (113.6, 22.45)]
MA = [(104.3, 20.95), (104.9, 20.45), (105.35, 20.1), (105.7, 19.9), (105.92, 19.79)]
LAM = [(104.35, 19.35), (104.9, 19.05), (105.35, 18.85), (105.74, 18.78)]


def proj(lon0, lon1, lat0, lat1):
    """Hàm đổi (kinh, vĩ) sang tọa độ chuẩn hóa của khung."""
    def p(lon, lat):
        return ((lon - lon0) / (lon1 - lon0), (lat1 - lat) / (lat1 - lat0))
    return p


def P(p, seq):
    return [p(*q) for q in seq]


def reveal(progress, p0, dp=0.08):
    x = max(0.0, min(1.0, (progress - p0) / float(dp)))
    return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- khung, giấy, viền
_PAPER = {}


def _paper(W, H):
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
        _PAPER[key] = surf
    return surf


def frame(ctx, W, H, a, body):
    """Nền giấy + body(ctx, W, H) + viền. Khung hẹp hơn 3:2 thì đặt khung 16:9 vào giữa."""
    if a <= 0:
        return
    W, H = float(W), float(H)
    if W / H < 1.5:
        bh = W * 9.0 / 16.0
        ctx.save()
        ctx.push_group()
        ctx.set_source_rgb(0.80, 0.70, 0.50)
        ctx.paint()
        ctx.translate(0, (H - bh) / 2.0)
        _inner(ctx, W, bh, 1.0, body)
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(a)
        ctx.restore()
        return
    _inner(ctx, W, H, a, body)


def _inner(ctx, W, H, a, body):
    ctx.save()
    ctx.new_path()
    ctx.rectangle(0, 0, W, H)
    ctx.clip()
    grouped = a < 0.999
    if grouped:
        ctx.push_group()
    ctx.set_source_surface(_paper(W, H), 0, 0)
    ctx.paint()
    body(ctx, W, H)
    ctx.new_path()
    ctx.rectangle(H * 0.02, H * 0.02, W - H * 0.04, H - H * 0.04)
    ctx.set_source_rgb(0.35, 0.22, 0.10)
    ctx.set_line_width(H * 0.006)
    ctx.stroke()
    if grouped:
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(a)
    ctx.restore()


# ---------------------------------------------------------------- hình học
def _poly(ctx, pts, W, H, close=True):
    ctx.move_to(pts[0][0] * W, pts[0][1] * H)
    for x, y in pts[1:]:
        ctx.line_to(x * W, y * H)
    if close:
        ctx.close_path()


def _dense(pts, n=10):
    """Làm mượt đường gấp khúc (Catmull-Rom) thành dãy điểm dày."""
    if len(pts) < 3:
        return list(pts)
    out = []
    ext = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for s in range(n):
            u = s / float(n)
            u2, u3 = u * u, u * u * u
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * u + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * u2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * u3) for j in (0, 1)))
    out.append(pts[-1])
    return out


def _partial(pts, W, H, k):
    """Phần đầu của đường (theo độ dài) ứng với tỉ lệ k, tính bằng pixel."""
    px = [(x * W, y * H) for x, y in pts]
    if k >= 0.999:
        return px
    seg = [math.hypot(px[i + 1][0] - px[i][0], px[i + 1][1] - px[i][1]) for i in range(len(px) - 1)]
    goal = sum(seg) * max(0.0, k)
    out = [px[0]]
    acc = 0.0
    for i, d in enumerate(seg):
        if acc + d >= goal:
            f = (goal - acc) / d if d > 0 else 0.0
            out.append((px[i][0] + (px[i + 1][0] - px[i][0]) * f, px[i][1] + (px[i + 1][1] - px[i][1]) * f))
            return out
        acc += d
        out.append(px[i + 1])
    return out


def sea(ctx, W, H, polys=None, k=1.0):
    if k <= 0:
        return
    polys = polys or [[(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]]
    for poly in polys:
        ctx.new_path()
        _poly(ctx, poly, W, H)
        ctx.set_source_rgba(SEA[0], SEA[1], SEA[2], 0.55 * k)
        ctx.fill()


def waves(ctx, W, H, t, area, n=14, k=1.0, seed=0):
    """Sóng nét mảnh trôi rất chậm theo t trong vùng area=(x0, y0, x1, y1)."""
    if k <= 0:
        return
    x0, y0, x1, y1 = area
    ctx.new_path()
    s = H * 0.012
    for i in range(n):
        fx = ((i + seed) * 0.6180339 + 0.13 * seed) % 1.0
        fy = ((i + seed) * 0.3819660 + 0.27) % 1.0
        x = (x0 + (x1 - x0) * fx) * W + math.sin(t * 0.5 + i * 1.7) * H * 0.006
        y = (y0 + (y1 - y0) * fy) * H
        ctx.move_to(x, y)
        ctx.curve_to(x + s * 0.7, y - s * 0.45, x + s * 1.3, y - s * 0.45, x + s * 2, y)
        ctx.curve_to(x + s * 2.7, y + s * 0.45, x + s * 3.3, y + s * 0.45, x + s * 4, y)
    ctx.set_source_rgba(0.30, 0.40, 0.44, 0.45 * k)
    ctx.set_line_width(max(1.0, H * 0.0024))
    ctx.stroke()


def land(ctx, W, H, polys, k=1.0):
    if k <= 0:
        return
    for poly in polys:
        ctx.new_path()
        _poly(ctx, poly, W, H)
        ctx.set_source_rgba(LAND[0], LAND[1], LAND[2], 0.92 * k)
        ctx.fill_preserve()
        ctx.set_source_rgba(0.55, 0.62, 0.40, 0.35 * k)
        ctx.fill_preserve()
        ctx.set_source_rgba(LAND_EDGE[0], LAND_EDGE[1], LAND_EDGE[2], k)
        ctx.set_line_width(H * 0.003)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()


def mountains(ctx, W, H, pts, k=1.0, s=1.0):
    """Ký hiệu núi kiểu bản đồ cổ: các nét ^; hiện dần theo thứ tự khi k tăng."""
    if k <= 0:
        return
    n = len(pts)
    for i, (mx, my) in enumerate(pts):
        ki = max(0.0, min(1.0, k * n - i * 0.6)) if n > 1 else k
        if ki <= 0:
            continue
        x, y = mx * W, my * H
        hw, hh = H * 0.025 * s, H * 0.040 * s
        ctx.new_path()
        ctx.move_to(x - hw, y)
        ctx.line_to(x, y - hh)
        ctx.line_to(x + hw, y)
        ctx.set_source_rgba(0.35, 0.28, 0.18, 0.8 * ki)
        ctx.set_line_width(H * 0.004 * max(0.8, s))
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()
        ctx.new_path()                                  # sườn bóng mảnh
        ctx.move_to(x + hw * 0.15, y - hh * 0.75)
        ctx.line_to(x + hw * 0.55, y - hh * 0.05)
        ctx.set_source_rgba(0.35, 0.28, 0.18, 0.35 * ki)
        ctx.set_line_width(H * 0.0025)
        ctx.stroke()


def river(ctx, W, H, pts, w, k=1.0, t=None, smooth=True):
    """Sông vẽ dần theo chiều dài (k); t cho các vạch nước trôi nhẹ trong lòng sông."""
    if k <= 0 or len(pts) < 2:
        return
    path = _partial(_dense(pts) if smooth else pts, W, H, k)
    if len(path) < 2:
        return
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for lw, rgb in ((w * H + H * 0.006, RIVER_EDGE), (w * H, RIVER)):
        ctx.new_path()
        ctx.move_to(*path[0])
        for q in path[1:]:
            ctx.line_to(*q)
        ctx.set_line_width(lw)
        ctx.set_source_rgb(*rgb)
        ctx.stroke()
    if t is not None and w * H > 3.5:
        ctx.new_path()
        ctx.move_to(*path[0])
        for q in path[1:]:
            ctx.line_to(*q)
        ctx.set_dash([H * 0.018, H * 0.030], -t * H * 0.03)
        ctx.set_line_width(max(1.0, w * H * 0.18))
        ctx.set_source_rgba(0.90, 0.95, 0.97, 0.6)
        ctx.stroke()
        ctx.set_dash([])


def zone(ctx, W, H, at, rx, ry, k=1.0, rgb=INK_SOFT, fill=0.10, dash=True, lw=1.0):
    """Vùng mềm hình bầu dục (rx theo bề ngang, ry theo bề cao), nét đứt mảnh; không phải ranh giới."""
    if k <= 0:
        return
    ctx.save()
    ctx.new_path()
    ctx.translate(at[0] * W, at[1] * H)
    ctx.scale(rx * W, ry * H)
    ctx.arc(0, 0, 1.0, 0, math.tau)
    ctx.restore()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], fill * k)
    ctx.fill_preserve()
    if dash:
        ctx.set_dash([H * 0.012, H * 0.009])
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], 0.75 * k)
    ctx.set_line_width(H * 0.003 * lw)
    ctx.stroke()
    ctx.set_dash([])


def glow(ctx, W, H, at, r, k=1.0, rgb=(0.62, 0.40, 0.18), alpha=0.30):
    """Quầng mờ không viền: gợi một vùng mà không vẽ ranh."""
    if k <= 0:
        return
    x, y, rr = at[0] * W, at[1] * H, r * H
    g = cairo.RadialGradient(x, y, 0, x, y, rr)
    g.add_color_stop_rgba(0, rgb[0], rgb[1], rgb[2], alpha * k)
    g.add_color_stop_rgba(1, rgb[0], rgb[1], rgb[2], 0.0)
    ctx.new_path()
    ctx.arc(x, y, rr, 0, math.tau)
    ctx.set_source(g)
    ctx.fill()


def dot(ctx, W, H, at, k=1.0, r=0.008, t=None, rgb=DOT):
    """Chấm địa danh; có t thì thêm vòng sáng nhịp nhẹ để làm rõ."""
    if k <= 0:
        return
    x, y = at[0] * W, at[1] * H
    if t is not None:
        pulse = 0.5 + 0.5 * math.sin(t * 2.6)
        ctx.new_path()
        ctx.arc(x, y, H * r * (2.2 + 1.0 * pulse), 0, math.tau)
        ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], 0.22 * k)
        ctx.fill()
    ctx.new_path()
    ctx.arc(x, y, H * r * (0.5 + 0.5 * k), 0, math.tau)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], k)
    ctx.fill_preserve()
    ctx.set_source_rgba(HALO[0], HALO[1], HALO[2], k)
    ctx.set_line_width(H * 0.002)
    ctx.stroke()


def leader(ctx, W, H, a, b, k=1.0):
    if k <= 0:
        return
    ctx.new_path()
    ctx.move_to(a[0] * W, a[1] * H)
    ctx.line_to(b[0] * W, b[1] * H)
    ctx.set_source_rgba(INK[0], INK[1], INK[2], 0.7 * k)
    ctx.set_line_width(H * 0.0022)
    ctx.stroke()


# ---------------------------------------------------------------- chữ
def _face(ctx, font, bold, italic):
    ctx.select_font_face(font, cairo.FONT_SLANT_ITALIC if italic else cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)


def text_w(ctx, H, s, size, bold=True, italic=False, font=FONT, spacing=0.0):
    """Bề rộng chữ tính bằng pixel."""
    _face(ctx, font, bold, italic)
    ctx.set_font_size(H * size)
    if spacing <= 0:
        return ctx.text_extents(s).x_advance
    return sum(ctx.text_extents(ch).x_advance for ch in s) + spacing * H * (len(s) - 1)


def fit(ctx, W, H, s, size, maxw, bold=True, italic=False, font=FONT, spacing=0.0):
    """Cỡ chữ lớn nhất ≤ size để chữ vừa maxw (theo bề ngang chuẩn hóa)."""
    w = text_w(ctx, H, s, size, bold, italic, font, spacing)
    if w <= maxw * W or w <= 0:
        return size
    return size * maxw * W / w


def text(ctx, W, H, s, at, size=0.03, k=1.0, bold=True, italic=False, rgb=INK, align="c",
         spacing=0.0, font=FONT, halo=True):
    """Chữ có quầng giấy quanh nét để dễ đọc trên sông/núi. align: "c" giữa, "l" trái, "r" phải."""
    if k <= 0 or not s:
        return 0.0
    _face(ctx, font, bold, italic)
    ctx.set_font_size(H * size)
    w = text_w(ctx, H, s, size, bold, italic, font, spacing)
    x = at[0] * W - (w / 2 if align == "c" else (w if align == "r" else 0))
    y = at[1] * H
    _face(ctx, font, bold, italic)
    ctx.set_font_size(H * size)
    chunks = [(s, x)]
    if spacing > 0:
        chunks, cx = [], x
        for ch in s:
            chunks.append((ch, cx))
            cx += ctx.text_extents(ch).x_advance + spacing * H
    if halo:
        ctx.new_path()
        for ch, cx in chunks:
            ctx.move_to(cx, y)
            ctx.text_path(ch)
        ctx.set_source_rgba(HALO[0], HALO[1], HALO[2], 0.85 * k)
        ctx.set_line_width(H * size * 0.22)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], k)
    for ch, cx in chunks:
        ctx.move_to(cx, y)
        ctx.show_text(ch)
    ctx.new_path()
    return w / W


def region(ctx, W, H, s, at, size=0.036, k=1.0, rgb=INK_SOFT, spacing=0.008):
    """Tên vùng/triều đại: chữ nghiêng, giãn cách, màu nhạt kiểu bản đồ cổ (không kèm ranh giới)."""
    return text(ctx, W, H, s, at, size, k, bold=False, italic=True, rgb=rgb, spacing=spacing)


def title(ctx, W, H, s, k=1.0, size=0.050):
    if k <= 0:
        return
    sz = fit(ctx, W, H, s, size, 0.88)
    text(ctx, W, H, s, (0.5, 0.095 + (1 - k) * 0.01), sz, k)


def note(ctx, W, H, k=1.0, extra=None, extra_k=None):
    """Chú thích bắt buộc ở đáy: "Sơ đồ ước lệ, không theo tỉ lệ"; extra là dòng phụ phía trên."""
    if extra:
        ek = k if extra_k is None else extra_k
        sz = fit(ctx, W, H, extra, 0.027, 0.9, bold=False, italic=True)
        text(ctx, W, H, extra, (0.5, 0.905), sz, ek, bold=False, italic=True, rgb=INK_SOFT)
    text(ctx, W, H, NOTE, (0.5, 0.955), 0.027, k, bold=False)


def card(ctx, W, H, rect, k=1.0, fill=CARD, edge=INK_SOFT, dash=False, radius=0.012, alpha=0.92):
    """Khung giấy nhỏ (rect = x, y, w, h chuẩn hóa) cho bảng tên, chú giải."""
    if k <= 0:
        return
    x, y, w, h = rect[0] * W, rect[1] * H, rect[2] * W, rect[3] * H
    r = radius * H
    ctx.new_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()
    ctx.set_source_rgba(fill[0], fill[1], fill[2], alpha * k)
    ctx.fill_preserve()
    if dash:
        ctx.set_dash([H * 0.010, H * 0.007])
    ctx.set_source_rgba(edge[0], edge[1], edge[2], 0.85 * k)
    ctx.set_line_width(H * 0.0028)
    ctx.stroke()
    ctx.set_dash([])


def card_text(ctx, W, H, rect, rows, k=1.0, pad=0.012):
    """Các dòng chữ căn giữa trong rect; rows: (chữ, cỡ, đậm, nghiêng, màu). Tự thu cỡ cho vừa bề ngang."""
    if k <= 0:
        return
    x, y, w, h = rect
    total = sum(r[1] * 1.32 for r in rows)
    cy = y + (h - total) / 2.0
    for s, size, bold, italic, rgb in rows:
        sz = fit(ctx, W, H, s, size, w - 2 * pad * H / W, bold, italic)
        cy += size * 1.32
        text(ctx, W, H, s, (x + w / 2.0, cy - size * 0.36), sz, k, bold=bold, italic=italic, rgb=rgb, halo=False)


def tag(ctx, W, H, s, at, k=1.0, size=0.024, rgb=DOT, italic=True):
    """Nhãn nhỏ đóng khung (vd. "truyền thuyết", "chưa xác định")."""
    if k <= 0:
        return
    w = text_w(ctx, H, s, size, False, italic) / W
    pad = 0.010
    rect = (at[0] - w / 2 - pad, at[1] - size * 1.05, w + 2 * pad, size * 1.55)
    card(ctx, W, H, rect, k, fill=(0.97, 0.93, 0.83), edge=rgb, radius=0.008)
    text(ctx, W, H, s, (at[0], at[1]), size, k, bold=False, italic=italic, rgb=rgb, halo=False)


def qmark(ctx, W, H, at, r=0.03, k=1.0, rgb=DOT):
    """Dấu hỏi trong vòng tròn: địa điểm chưa xác định."""
    if k <= 0:
        return
    x, y = at[0] * W, at[1] * H
    ctx.new_path()
    ctx.arc(x, y, r * H, 0, math.tau)
    ctx.set_source_rgba(0.97, 0.93, 0.83, 0.9 * k)
    ctx.fill_preserve()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], k)
    ctx.set_line_width(H * 0.003)
    ctx.stroke()
    text(ctx, W, H, "?", (at[0], at[1] + r * 0.45), r * 1.3, k, rgb=rgb, halo=False)


def flag(ctx, W, H, at, h=0.12, k=1.0, t=0.0, rgb=(0.55, 0.20, 0.10)):
    """Cờ quy ước, không chữ, không hoa văn (không khẳng định màu cờ lịch sử)."""
    if k <= 0:
        return
    x, y = at[0] * W, at[1] * H
    ph = h * H * k
    ctx.new_path()
    ctx.move_to(x, y)
    ctx.line_to(x, y - ph)
    ctx.set_source_rgba(0.30, 0.20, 0.10, k)
    ctx.set_line_width(H * 0.004)
    ctx.stroke()
    fw, fh = h * H * 0.62, h * H * 0.38
    top = y - ph
    ctx.new_path()
    ctx.move_to(x, top)
    n = 8
    for i in range(1, n + 1):
        u = i / float(n)
        ctx.line_to(x + fw * u, top + math.sin(t * 2.2 + u * 4.0) * fh * 0.08 * u)
    for i in range(n, -1, -1):
        u = i / float(n)
        ctx.line_to(x + fw * u, top + fh + math.sin(t * 2.2 + u * 4.0) * fh * 0.08 * u)
    ctx.close_path()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], 0.85 * k)
    ctx.fill_preserve()
    ctx.set_source_rgba(0.30, 0.15, 0.08, k)
    ctx.set_line_width(H * 0.0022)
    ctx.stroke()


def people(ctx, W, H, at, k=1.0, s=1.0, spread=0.10):
    """Hình người tụ họp dạng ký hiệu (đầu tròn, vai), không đếm, không phân biệt từng người."""
    if k <= 0:
        return
    offs = [(-0.9, 0.2), (-0.55, -0.15), (-0.2, 0.25), (0.15, -0.1), (0.5, 0.22), (0.85, -0.05),
            (-0.35, 0.65), (0.3, 0.6), (0.0, -0.45), (-0.75, -0.55), (0.7, -0.5)]
    n = len(offs)
    for i, (dx, dy) in enumerate(offs):
        ki = max(0.0, min(1.0, k * n - i * 0.7))
        if ki <= 0:
            continue
        x = (at[0] + dx * spread * 0.5) * W
        y = (at[1] + dy * spread * 0.5) * H
        r = H * 0.011 * s
        ctx.new_path()
        ctx.arc(x, y - r * 1.6, r, 0, math.tau)
        ctx.set_source_rgba(0.33, 0.22, 0.12, 0.85 * ki)
        ctx.fill()
        ctx.new_path()
        ctx.move_to(x - r * 1.5, y + r * 1.4)
        ctx.curve_to(x - r * 1.4, y - r * 0.3, x + r * 1.4, y - r * 0.3, x + r * 1.5, y + r * 1.4)
        ctx.close_path()
        ctx.fill()


# ---------------------------------------------------------------- sông lớn nhìn từ cao (bờ bãi ước lệ)
def channel_poly(center, W, H, w0=0.035, w1=0.11, n=8):
    """Đa giác lòng sông (pixel) theo đường giữa center; nửa bề rộng tăng từ w0 tới w1 (theo chiều cao khung)."""
    pts = [(x * W, y * H) for x, y in _dense(center, n)]
    left, right = [], []
    m = len(pts)
    for i, (x, y) in enumerate(pts):
        a = pts[max(0, i - 1)]
        b = pts[min(m - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / d, dx / d
        hw = H * (w0 + (w1 - w0) * (i / float(m - 1)) ** 1.4)
        left.append((x + nx * hw, y + ny * hw))
        right.append((x - nx * hw, y - ny * hw))
    return left + right[::-1], pts


def estuary(ctx, W, H, t, center, k=1.0, w0=0.035, w1=0.11, sand=0.075):
    """Lòng sông + dải bãi cát hai bờ (rộng hẹp nhẹ theo t) + vạch nước trôi. Không cọc, không thuyền."""
    if k <= 0:
        return
    poly, mid = channel_poly(center, W, H, w0, w1)
    ctx.new_path()
    ctx.move_to(*poly[0])
    for q in poly[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_width(H * (sand + 0.012 * math.sin(t * 0.35)))
    ctx.set_source_rgba(0.86, 0.78, 0.56, 0.9 * k)
    ctx.stroke_preserve()
    ctx.set_source_rgba(RIVER[0], RIVER[1], RIVER[2], k)
    ctx.fill_preserve()
    ctx.set_source_rgba(RIVER_EDGE[0], RIVER_EDGE[1], RIVER_EDGE[2], k)
    ctx.set_line_width(H * 0.003)
    ctx.stroke()
    ctx.new_path()
    ctx.move_to(*mid[0])
    for q in mid[1:]:
        ctx.line_to(*q)
    ctx.set_dash([H * 0.02, H * 0.035], -t * H * 0.025)
    ctx.set_line_width(H * 0.004)
    ctx.set_source_rgba(0.90, 0.95, 0.97, 0.65 * k)
    ctx.stroke()
    ctx.set_dash([])
    sub = mid[::2]
    for side in (-1, 1):
        ctx.new_path()
        for i, (x, y) in enumerate(sub):
            f = i / float(max(1, len(sub) - 1))
            off = side * H * (w0 * 0.8 + (w1 - w0) * 0.45 * f)
            xx = x + off + math.sin(t * 0.5 + i) * H * 0.003
            if i == 0:
                ctx.move_to(xx, y)
            else:
                ctx.line_to(xx, y)
        ctx.set_dash([H * 0.012, H * 0.03], -t * H * 0.018)
        ctx.set_line_width(H * 0.0025)
        ctx.set_source_rgba(0.90, 0.95, 0.97, 0.45 * k)
        ctx.stroke()
        ctx.set_dash([])
    return mid


def reeds(ctx, W, H, t, mid, k=1.0, n=26, w0=0.035, w1=0.11, sand=0.075, seed=0):
    """Lau sậy ước lệ trên bờ, ngoài dải bãi (mid: đường giữa tính bằng pixel; w0, w1 như estuary)."""
    if k <= 0 or not mid:
        return
    ctx.new_path()
    m = len(mid)
    for i in range(n):
        f = ((i + seed) * 0.137) % 1.0
        j = int(f * (m - 1))
        c = mid[j]
        a, b = mid[max(0, j - 1)], mid[min(m - 1, j + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / d, dx / d
        side = -1 if i % 2 else 1
        off = H * (w0 + (w1 - w0) * (j / float(m - 1)) ** 1.4 + sand * 0.5 + 0.015 + 0.02 * (i % 3))
        x = c[0] + side * nx * off
        y = c[1] + side * ny * off + H * 0.01
        for d in (-1, 0, 1):
            ctx.move_to(x + d * H * 0.006, y)
            ctx.line_to(x + d * H * 0.009 + math.sin(t * 0.7 + i) * H * 0.002, y - H * 0.022)
    ctx.set_source_rgba(0.38, 0.42, 0.20, 0.55 * k)
    ctx.set_line_width(H * 0.0025)
    ctx.stroke()


def sea_edge(ctx, W, H, t, y0, k=1.0, side="bottom"):
    """Biển ở một cạnh khung với mép sóng nhẹ (side: "bottom" hoặc "right"; y0 là vị trí mép, chuẩn hóa)."""
    if k <= 0:
        return
    ctx.new_path()
    if side == "bottom":
        ctx.move_to(-10, y0 * H)
        for i in range(0, 41):
            ctx.line_to(W * i / 40.0, (y0 + 0.012 * math.sin(i * 0.9 + t * 0.4)) * H)
        ctx.line_to(W + 10, H + 10)
        ctx.line_to(-10, H + 10)
    else:
        ctx.move_to(y0 * W, -10)
        for i in range(0, 25):
            ctx.line_to((y0 + 0.008 * math.sin(i * 0.9 + t * 0.4)) * W, H * i / 24.0)
        ctx.line_to(W + 10, H + 10)
        ctx.line_to(W + 10, -10)
    ctx.close_path()
    ctx.set_source_rgba(0.72, 0.76, 0.70, k)            # đục: che phần cuối lòng sông đi vào biển
    ctx.fill()
