# -*- coding: utf-8 -*-
"""MAP_P07 — bảng tên địa danh và sơ đồ thời gian 548–550 cho phim P07 (mã tạm, chờ mã chính thức trong Excel).

Preset:
- "gia_ninh"   (P07-S03, 780–816 s): "chữ Gia Ninh và năm 546, nền hình không xác định thành". Lời dẫn: sau biến
  cố ở vùng Tô Lịch, Lương thư ghi Gia Ninh thất thủ năm 546; "phim chỉ đưa tên địa danh và mốc năm".
- "dien_triet" (P07-S03, 924–960 s): "cắt từ chữ Gia Ninh tới Điển Triệt, không sơ đồ chiến thuật"; Điển Triệt chưa
  xác định tọa độ (historical_limits) nên chỉ có tên, dấu hỏi, chữ "vị trí chưa xác định".
- "548_550"    (P07-S09, 2736–2772 s): "sơ đồ thời gian 548–550 không mũi tên". Hai mạch song song: phương bắc
  (biến loạn Hầu Cảnh, Trần Bá Tiên trở về phương bắc — "cuối thập niên 540", không gán năm chính xác) và Dạ Trạch
  (Lý Nam Đế mất năm 548; Triệu Quang Phục khôi phục quyền cai trị khoảng 550).
Các bảng tên xếp theo thứ tự thời gian kể, không theo vị trí, không nối bằng đường đi hay mũi tên.

Dùng:
  m = engine.assets.load("maps", "MAP_P07")
  m.draw(ctx, W, H, t, preset="gia_ninh"|"dien_triet"|"548_550", a=1.0, progress=p)
Nguồn: vẽ bằng code trong repo, không dùng ảnh.
"""
import importlib.util
import math
import os
import sys


def _kit():
    name = "_asset_kit_bando_giaycu"
    mod = sys.modules.get(name)
    if mod is None:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_bando_giaycu.py")
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    return mod


K = _kit()

META = {"id": "MAP_P07", "ten": "Bảng địa danh Gia Ninh – Điển Triệt và sơ đồ thời gian 548–550 cho P07 (mã tạm)",
        "kind": "map", "provisional": True, "presets": ["gia_ninh", "dien_triet", "548_550"],
        "scene_presets": {"P07-S03": "gia_ninh", "P07-S09": "548_550"},
        "scene_windows": {"P07-S03": [[780, 816, "gia_ninh"], [924, 960, "dien_triet"]],
                          "P07-S09": [[2736, 2772, "548_550"]]}}

_CARDS = [("Tô Lịch", "biến cố trước Gia Ninh", 0.20),
          ("Gia Ninh", "Lương thư ghi thất thủ", 0.50),
          ("Điển Triệt", "vị trí chưa xác định", 0.80)]


def draw(ctx, W, H, t=0.0, preset="gia_ninh", a=1.0, progress=1.0):
    fn = _PRESETS.get(preset, _gia_ninh)
    K.frame(ctx, W, H, a, lambda c, w, h: fn(c, w, h, t, progress))


def _lowland(ctx, W, H, t, k):
    """Nền đồng nước ước lệ (không phải địa hình thật): đất phẳng, vài vệt nước, lau sậy."""
    if k <= 0:
        return
    K.land(ctx, W, H, [[(-0.1, -0.1), (1.1, -0.1), (1.1, 1.1), (-0.1, 1.1)]], k=k)
    ctx.new_path()
    for i in range(9):
        x = (0.08 + (i * 0.113) % 0.86) * W
        y = (0.76 + (i * 0.047) % 0.10) * H
        ctx.move_to(x, y)
        ctx.line_to(x + H * 0.08 + math.sin(t * 0.4 + i) * H * 0.004, y)
    ctx.set_source_rgba(0.45, 0.60, 0.66, 0.55 * k)
    ctx.set_line_width(H * 0.005)
    ctx.stroke()
    ctx.new_path()
    for i in range(14):
        x = (0.05 + (i * 0.071) % 0.92) * W
        y = (0.25 + (i * 0.031) % 0.06) * H
        for d in (-1, 0, 1):
            ctx.move_to(x + d * H * 0.008, y)
            ctx.line_to(x + d * H * 0.012, y - H * 0.025)
    ctx.set_source_rgba(0.40, 0.42, 0.22, 0.35 * k)
    ctx.set_line_width(H * 0.0025)
    ctx.stroke()


def _name_card(ctx, W, H, name, sub, cx, k, dim=1.0, hl=0.0, year=None, ky=0.0, q=0.0):
    if k <= 0:
        return
    w, h = 0.25, 0.25
    rect = (cx - w / 2, 0.36, w, h)
    edge = K.HL if hl > 0.5 else K.INK_SOFT
    K.card(ctx, W, H, rect, k=k * dim, edge=edge)
    col = K.HL if hl > 0.5 else K.INK
    K.text(ctx, W, H, name, (cx, 0.445), K.fit(ctx, W, H, name, 0.052, w - 0.03), k=k * dim, rgb=col, halo=False)
    if year:
        K.text(ctx, W, H, year, (cx, 0.53), 0.056, k=ky * dim, rgb=col, halo=False)
    K.text(ctx, W, H, sub, (cx, 0.585 if year else 0.52), K.fit(ctx, W, H, sub, 0.026, w - 0.03, False, True),
           k=k * dim, bold=False, italic=True, rgb=K.DOT if q > 0 else K.INK_SOFT, halo=False)
    if q > 0:
        K.qmark(ctx, W, H, (cx, 0.572), 0.026, k=q * dim)


def _dots_between(ctx, W, H, x0, x1, k):
    if k <= 0:
        return
    for i in range(3):
        x = x0 + (x1 - x0) * (i + 1) / 4.0
        ctx.new_path()
        ctx.arc(x * W, 0.485 * H, H * 0.006, 0, math.tau)
        ctx.set_source_rgba(K.INK_SOFT[0], K.INK_SOFT[1], K.INK_SOFT[2], 0.8 * k)
        ctx.fill()


def _sequence(ctx, W, H, t, pr, focus):
    def r(p0, dp=0.08):
        return K.reveal(pr, p0, dp)
    _lowland(ctx, W, H, t, r(0.03, 0.12))
    if focus == "gia_ninh":
        kg, ky, kt, kd, kq = r(0.14), r(0.28), r(0.44), r(0.60), 0.0
        dim_t, dim_g, dim_d, hl_g, hl_d = 0.55, 1.0, 0.45, r(0.80), 0.0
    else:                                               # dien_triet: Gia Ninh đã có, nhấn sang Điển Triệt
        kg, ky, kt, kd, kq = r(0.0, 0.06), r(0.0, 0.06), r(0.06), r(0.30), r(0.50)
        fade = r(0.28, 0.14)
        dim_t, dim_g, dim_d, hl_g, hl_d = 0.55, 1.0 - 0.45 * fade, 1.0, 0.0, r(0.78)
    _name_card(ctx, W, H, _CARDS[0][0], _CARDS[0][1], _CARDS[0][2], kt, dim=dim_t)
    _name_card(ctx, W, H, _CARDS[1][0], _CARDS[1][1], _CARDS[1][2], kg, dim=dim_g, hl=hl_g, year="546", ky=ky)
    _name_card(ctx, W, H, _CARDS[2][0], _CARDS[2][1], _CARDS[2][2], kd, dim=dim_d, hl=hl_d, q=kq or r(0.70))
    _dots_between(ctx, W, H, 0.325, 0.375, min(kt, kg))
    _dots_between(ctx, W, H, 0.625, 0.675, min(kg, kd))
    kb = r(0.66)
    if kb > 0:                                          # trục thứ tự thời gian (không phải đường đi)
        ctx.new_path()
        ctx.move_to(0.10 * W, 0.685 * H)
        ctx.line_to(0.90 * W, 0.685 * H)
        ctx.set_dash([H * 0.012, H * 0.010])
        ctx.set_source_rgba(K.INK_SOFT[0], K.INK_SOFT[1], K.INK_SOFT[2], 0.7 * kb)
        ctx.set_line_width(H * 0.003)
        ctx.stroke()
        ctx.set_dash([])
        K.text(ctx, W, H, "thứ tự theo thời gian kể – không phải đường đi", (0.5, 0.735), 0.027, k=kb, bold=False,
               italic=True, rgb=K.INK_SOFT)
    K.title(ctx, W, H, "Tô Lịch – Gia Ninh – Điển Triệt", k=r(0.0, 0.06))
    K.note(ctx, W, H, k=r(0.02, 0.06), extra="Chỉ tên địa danh và mốc năm; nguồn không đủ dựng vị trí, kiến trúc",
           extra_k=r(0.84))


def _gia_ninh(ctx, W, H, t, pr):
    _sequence(ctx, W, H, t, pr, "gia_ninh")


def _dien_triet(ctx, W, H, t, pr):
    _sequence(ctx, W, H, t, pr, "dien_triet")


def _band(ctx, W, H, x0, x1, y, text, k, rgb=K.INK_SOFT, soft_ends=(False, False), alpha=0.22):
    """Dải thời gian (không mũi tên); đầu mờ = mốc không chính xác."""
    if k <= 0:
        return
    xe = x0 + (x1 - x0) * k
    h = 0.055
    g = K.cairo.LinearGradient(x0 * W, 0, x1 * W, 0)
    a0 = 0.0 if soft_ends[0] else alpha
    a1 = 0.0 if soft_ends[1] else alpha
    g.add_color_stop_rgba(0.0, rgb[0], rgb[1], rgb[2], a0)
    g.add_color_stop_rgba(0.15, rgb[0], rgb[1], rgb[2], alpha)
    g.add_color_stop_rgba(0.85, rgb[0], rgb[1], rgb[2], alpha)
    g.add_color_stop_rgba(1.0, rgb[0], rgb[1], rgb[2], a1)
    ctx.new_path()
    ctx.rectangle(x0 * W, (y - h / 2) * H, (xe - x0) * W, h * H)
    ctx.set_source(g)
    ctx.fill()
    K.text(ctx, W, H, text, ((x0 + x1) / 2, y + 0.012), K.fit(ctx, W, H, text, 0.028, x1 - x0 - 0.02, False, True),
           k=k, bold=False, italic=True, rgb=K.INK)


def _chip(ctx, W, H, x, y, lines, k, hl=False, w=0.22):
    if k <= 0:
        return
    h = 0.035 + 0.038 * len(lines)
    rect = (x - w / 2, y - h / 2, w, h)
    K.card(ctx, W, H, rect, k=k, edge=K.HL if hl else K.INK_SOFT)
    rows = [(s, 0.030 if i == 0 else 0.025, i == 0, i > 0, K.HL if (hl and i == 0) else (K.INK if i == 0 else K.INK_SOFT))
            for i, s in enumerate(lines)]
    K.card_text(ctx, W, H, rect, rows, k=k)


def _t548_550(ctx, W, H, t, pr):
    def r(p0, dp=0.08):
        return K.reveal(pr, p0, dp)
    kt = r(0.03, 0.12)
    K.land(ctx, W, H, [[(-0.1, -0.1), (1.1, -0.1), (1.1, 1.1), (-0.1, 1.1)]], k=kt)
    # trục năm: chỉ ghi 548 và khoảng 550, vạch giữa không ghi năm
    xa, xb = 0.34, 0.86
    ka = r(0.08, 0.12)
    if ka > 0:
        ctx.new_path()
        ctx.move_to(xa * W - H * 0.03, 0.235 * H)
        ctx.line_to((xa + (xb - xa) * ka) * W + H * 0.03 * ka, 0.235 * H)
        ctx.set_source_rgba(K.INK[0], K.INK[1], K.INK[2], 0.8 * ka)
        ctx.set_line_width(H * 0.004)
        ctx.stroke()
        for x, lb in ((xa, "548"), ((xa + xb) / 2, ""), (xb, "khoảng 550")):
            ctx.new_path()
            ctx.move_to(x * W, 0.22 * H)
            ctx.line_to(x * W, 0.25 * H)
            ctx.stroke()
            K.text(ctx, W, H, lb, (x, 0.205), 0.036, k=ka)
    # hai hàng
    ky1, ky2 = 0.43, 0.71
    for y, name, sub, p0 in ((ky1, "Phương bắc", "nhà Lương", 0.16), (ky2, "Dạ Trạch", "kháng chiến ở đầm", 0.20)):
        k = r(p0)
        K.text(ctx, W, H, name, (0.155, y), 0.040, k=k)
        K.text(ctx, W, H, sub, (0.155, y + 0.045), 0.026, k=k, bold=False, italic=True, rgb=K.INK_SOFT)
    kr = r(0.20)
    if kr > 0:                                          # lau sậy ước lệ ở hàng Dạ Trạch
        ctx.new_path()
        for i in range(10):
            x = (0.06 + i * 0.022) * W
            y = (ky2 + 0.11) * H
            ctx.move_to(x, y)
            ctx.line_to(x + math.sin(t * 0.8 + i) * H * 0.004, y - H * (0.03 + 0.012 * (i % 3)))
        ctx.set_source_rgba(0.40, 0.42, 0.22, 0.6 * kr)
        ctx.set_line_width(H * 0.0028)
        ctx.stroke()
    ctx.new_path()
    ctx.move_to(0.05 * W, 0.575 * H)
    ctx.line_to(0.95 * W, 0.575 * H)
    ctx.set_source_rgba(K.INK_SOFT[0], K.INK_SOFT[1], K.INK_SOFT[2], 0.4 * kr)
    ctx.set_line_width(H * 0.002)
    ctx.stroke()
    # phương bắc: cuối thập niên 540, không gán năm chính xác (hai đầu mờ)
    _band(ctx, W, H, 0.26, 0.74, ky1 - 0.04, "biến loạn Hầu Cảnh – cuối thập niên 540", r(0.30, 0.12),
          soft_ends=(True, True))
    _chip(ctx, W, H, 0.62, ky1 + 0.07, ["Trần Bá Tiên", "trở về phương bắc"], r(0.42), w=0.24)
    # Dạ Trạch
    _chip(ctx, W, H, xa, ky2 - 0.03, ["548", "Lý Nam Đế mất"], r(0.52), w=0.19)
    _band(ctx, W, H, xa + 0.10, xb - 0.10, ky2 + 0.075, "Triệu Quang Phục tiếp tục kháng chiến", r(0.60, 0.12))
    hl = r(0.80, 0.10)
    _chip(ctx, W, H, xb - 0.02, ky2 - 0.03, ["khoảng 550", "khôi phục quyền cai trị"], r(0.70), hl=hl > 0, w=0.23)
    K.title(ctx, W, H, "548–550: hai mạch diễn biến song song", k=r(0.0, 0.06))
    K.note(ctx, W, H, k=r(0.02, 0.06), extra="Sơ đồ thời gian: không mũi tên, không đường đi", extra_k=r(0.86))


_PRESETS = {"gia_ninh": _gia_ninh, "dien_triet": _dien_triet, "548_550": _t548_550}
