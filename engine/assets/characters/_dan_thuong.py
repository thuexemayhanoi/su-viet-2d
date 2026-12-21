# -*- coding: utf-8 -*-
"""Bộ vẽ chung cho các vai hư cấu dân thường thế kỷ XVIII (P46–P50): thợ may Đàng Trong, mẹ con bến sông
Gia Định, cha con nhà dân Bắc Hà.

Không phải tài sản (không có META/draw cấp module): các file vai (P46_CHI.py, BAC_HA_CHA.py, ...) gọi
draw_role(ctx, CFG, ...). Cùng phong cách cắt giấy với NV166: quay phải 3/4, nắng trên-phải, viền nâu đậm.
Mỗi vai là một cấu hình CFG: giới, lứa tuổi, kiểu tóc/khăn, kiểu áo, màu vải, vật cầm tay.

Kiểu áo:  "canh"  áo cánh ngắn tới đùi, cổ tròn, khuy giữa (lao động, trẻ em)
          "dai"   áo dài năm thân thời đầu (cổ đứng thấp, vạt chéo cài khuy bên phải, dài tới gối) - Đàng Trong
          "giao"  áo giao lĩnh dài, cổ chéo, ống tay rộng, thắt lưng - Bắc Hà
Kiểu tóc: "chom" (trẻ em cạo đầu để chỏm) | "bui_khan" (nữ búi tóc, khăn vấn) | "khan_buoc" (nam trẻ,
          tóc búi nhỏ, dải khăn buộc trán) | "khan_van" (nam Bắc Hà, khăn vấn đen nhiều lớp).
Vật cầm: "giay" (tờ giấy trắng trơn, không chữ) | "but" (bút lông) | "vai" (mấy mảnh vải vá) | "tui" (túi tiền vải)
          | "nan" (bó nan tre) | "goi" (gói hàng bọc lá) | None. Nhân vật toàn thân có thể xách "gio" (giỏ tre).
"""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

TAU = math.tau
LIGHT = (1.0, 0.95, 0.82)
HAIR = (0.07, 0.06, 0.06)
BAMBOO = (0.72, 0.58, 0.32)
PAPER = (0.95, 0.92, 0.82)
INNER = (0.93, 0.91, 0.84)

# khung xương theo lứa tuổi: (đùi, ống chân, thân, cánh tay, cẳng tay, cỡ đầu, nửa bề vai)
BODY = {
    "lon": (25, 24, 30, 14, 13, 1.06, 10.0),
    "thieu": (24, 23, 28, 13.5, 12.5, 1.10, 9.0),
    "tre": (20, 19, 24, 11.5, 10.5, 1.28, 7.6),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(max(rx, 1e-3), max(ry, 1e-3)); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()


def _fill(ctx, src, lw=1.5):
    if isinstance(src, tuple):
        _c(ctx, src)
    else:
        ctx.set_source(src)
    if lw:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _grad(x0, x1, col):
    """nắng chính từ trên-phải: phía sau tối, phía trước sáng (giống NV166)."""
    g = cairo.LinearGradient(x0, 0, x1, 0)
    g.add_color_stop_rgb(0, *shade(col, 0.55))
    g.add_color_stop_rgb(0.55, *col)
    g.add_color_stop_rgb(1, *mix(col, (1, 1, 1), 0.22))
    return g


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


# ================================================================ ĐẦU (tâm mặt = 0,0; quay phải 3/4)
def _scalp(skin):
    return mix(shade(skin, 0.92), (0.26, 0.28, 0.33), 0.30)


def _hair_back(ctx, cfg, skin):
    kind = cfg["hair"]
    hc = cfg.get("hair_col", HAIR)
    if kind == "chom":
        _ell(ctx, -2.6, -2.2, 8.4, 8.0); _fill(ctx, _scalp(skin), 1.0)               # sọ cạo, liền một khối với mặt
        _ell(ctx, -8.0, -8.6, 2.4, 1.9); _fill(ctx, hc, 0.6)                       # chỏm nhỏ sau gáy
    elif kind == "bui_khan":
        _ell(ctx, -3, -2, 8.6, 8.2); _fill(ctx, hc, 0)
        _ell(ctx, -10.2, -3.4, 4.4, 3.8); _fill(ctx, hc, 0.8)                       # búi tóc sau gáy
        _seg(ctx, (-12.0, -4.4), (-8.6, -2.4), 0.5, (0.30, 0.28, 0.27), outline=False)
    elif kind == "khan_buoc":
        _ell(ctx, -3, -2.5, 8.6, 8.2); _fill(ctx, hc, 0)
        _ell(ctx, -7.4, -10.6, 3.2, 2.8); _fill(ctx, hc, 0.8)                       # búi nhỏ
    elif kind == "bui_bac":
        _ell(ctx, -3.2, -2.2, 8.6, 8.3); _fill(ctx, hc, 1.0)
        _ell(ctx, -5.6, -11.2, 4.0, 3.2); _fill(ctx, hc, 0.9)                       # búi tó trên đỉnh
        _seg(ctx, (-10.6, -12.6), (-0.6, -10.2), 0.9, (0.42, 0.27, 0.14))           # trâm gỗ
        _seg(ctx, (-7.6, -12.8), (-4.0, -12.0), 0.5, (1, 1, 1), outline=False)
    else:  # khan_van
        _ell(ctx, -3, -2, 8.5, 8); _fill(ctx, hc, 0)


def _hair_front(ctx, cfg, skin):
    kind = cfg["hair"]
    hc = cfg.get("hair_col", HAIR)
    khan = cfg.get("khan", (0.12, 0.11, 0.12))
    if kind == "chom":
        # da đầu cạo xanh nhạt + chỏm tóc trước trán
        ctx.save(); _ell(ctx, 0.8, 0.5, 8.6, 9.2); ctx.clip()
        ctx.move_to(-10, -3.0); ctx.curve_to(-4, -5.6, 4, -6.8, 11, -5.6); ctx.line_to(11, -14); ctx.line_to(-10, -14)
        ctx.close_path(); _c(ctx, _scalp(skin)); ctx.fill()
        ctx.restore()
        ctx.move_to(-0.8, -7.6)
        ctx.curve_to(-1.4, -11.4, 1.8, -13.8, 5.6, -13.0)
        ctx.curve_to(4.4, -12.2, 4.2, -11.0, 5.2, -9.8)
        ctx.curve_to(3.8, -8.2, 1.2, -7.2, -0.8, -7.6)
        ctx.close_path(); _fill(ctx, hc, 0.7)
        _seg(ctx, (0.6, -9.6), (3.8, -12.2), 0.45, (0.30, 0.28, 0.27), outline=False)
    elif kind == "bui_khan":
        # mái tóc rẽ, ôm trán
        ctx.move_to(-9.0, 1.0); ctx.curve_to(-9.6, -8.0, -2.0, -11.6, 4.0, -10.8)
        ctx.curve_to(8.4, -10.0, 10.2, -7.2, 9.2, -4.4)
        ctx.curve_to(6.8, -6.4, 3.4, -6.4, 1.2, -5.0)
        ctx.curve_to(-2.0, -6.0, -5.6, -4.6, -6.6, 1.2)
        ctx.close_path(); _fill(ctx, hc, 0.9)
        _seg(ctx, (1.0, -9.6), (6.4, -8.4), 0.6, (0.32, 0.30, 0.29), outline=False)
        # khăn vấn vòng quanh đầu
        ctx.move_to(-10.2, -6.4); ctx.curve_to(-5, -12.0, 5, -12.6, 9.0, -9.6)
        ctx.line_to(8.6, -12.2); ctx.curve_to(4, -15.2, -6, -14.6, -10.8, -9.0); ctx.close_path()
        _fill(ctx, _grad(-11, 9, khan), 0.9)
        for i in range(2):
            y = -10.8 - i * 1.4
            _seg(ctx, (-8.6, y + 1.6), (7.6, y - 0.4), 0.45, shade(khan, 0.55), outline=False)
    elif kind == "khan_buoc":
        ctx.move_to(-9.0, 0.0); ctx.curve_to(-9.4, -8.6, -1.0, -12.0, 5.0, -11.0)
        ctx.curve_to(9.2, -10.0, 10.0, -7.0, 9.4, -5.0)
        ctx.curve_to(6.0, -6.2, 2.0, -6.0, -1.0, -5.6)
        ctx.curve_to(-4.6, -5.0, -6.4, -3.0, -6.8, 0.6)
        ctx.close_path(); _fill(ctx, hc, 0.9)
        # dải khăn buộc trán + đuôi nút sau gáy
        ctx.move_to(-9.6, -5.6); ctx.curve_to(-4, -8.6, 4, -9.6, 9.6, -7.6)
        ctx.line_to(9.4, -5.4); ctx.curve_to(4, -7.2, -4, -6.4, -9.4, -3.4); ctx.close_path()
        _fill(ctx, _grad(-10, 10, khan), 0.8)
        _poly(ctx, [(-9.4, -4.6), (-14.6, -2.0), (-13.6, 0.4), (-9.0, -3.2)], shade(khan, 0.8), lw=0.6)
        _poly(ctx, [(-9.4, -4.8), (-13.0, -7.8), (-14.4, -6.4), (-9.6, -3.8)], shade(khan, 0.7), lw=0.6)
    elif kind == "bui_bac":
        # tóc bạc chải ngược, trán cao; mái chỉ phủ đỉnh đầu
        ctx.move_to(-9.2, 1.4); ctx.curve_to(-9.8, -7.4, -3.0, -11.4, 3.0, -10.6)
        ctx.curve_to(6.6, -10.0, 8.0, -8.8, 7.8, -8.0)
        ctx.curve_to(4.0, -8.8, -1.0, -8.4, -3.6, -6.6)
        ctx.curve_to(-6.0, -4.6, -6.4, -1.6, -6.8, 1.6)
        ctx.close_path(); _fill(ctx, hc, 0.9)
        for (a, b) in (((-6.4, -6.4), (1.0, -9.8)), ((-7.6, -3.2), (-4.0, -8.6))):
            _seg(ctx, a, b, 0.45, shade(hc, 0.75), outline=False)
    else:  # khan_van: khăn vấn đen nhiều lớp (Bắc Hà)
        _path(ctx, [(-8.6, -3.2), (9.4, -4.6), (9.0, -10.4), (-8.0, -11.2)]); _fill(ctx, _grad(-9, 9, khan), 1.0)
        for i in range(4):
            y = -4.6 - i * 1.6
            _seg(ctx, (-8.2, y + 1.0), (9.0, y - 0.4), 0.5, mix(khan, (0.5, 0.5, 0.55), 0.35), outline=False)
        _ell(ctx, 0.2, -11.0, 8.4, 2.6); _fill(ctx, shade(mix(khan, (0.2, 0.2, 0.22), 0.3), 1.1), 0.8)
        _seg(ctx, (2.0, -12.4), (6.5, -11.6), 0.7, mix(khan, (0.6, 0.6, 0.65), 0.5), outline=False)


def _head(ctx, cfg, skin, expr="neutral", mouth="X", blink=False):
    child = cfg["age"] == "tre"
    female = cfg["sex"] == "nu"
    sk_d = shade(skin, 0.7)
    m = mouth if mouth in ("A", "E", "I", "O", "U", "F") else "X"
    if expr == "shout" and m == "X":
        m = "A"
    jaw = {"A": 1.6, "O": 1.2, "E": 0.5, "U": 0.5, "I": 0.2}.get(m, 0.0) * (1.3 if expr == "shout" else 1)
    frx, fry = (8.6, 9.2) if child else ((8.0, 9.8) if female else (8.3, 10.0))
    fy = 0.5 + jaw * 0.3
    _hair_back(ctx, cfg, skin)
    _ell(ctx, -6.2, 1.5, 1.9, 2.7); _fill(ctx, sk_d, 0.6)                          # tai
    _ell(ctx, 0.8, fy, frx, fry + jaw * 0.3); _fill(ctx, skin, 0)
    ctx.save(); _ell(ctx, 0.8, fy, frx, fry + jaw * 0.3); ctx.clip()
    ctx.arc(-10, 3, 10.5, 0, TAU); _c(ctx, sk_d, 0.55); ctx.fill()               # mặt khuất nắng
    _ell(ctx, 3.5, -2.2, 3.5, 1.6); _c(ctx, sk_d, 0.25); ctx.fill()
    _ell(ctx, 6.0, -4.0, 3.2, 2.0); _c(ctx, LIGHT, 0.25); ctx.fill()               # trán sáng
    cheek = 1.0 if expr == "smile" else 0.0
    _ell(ctx, 6.0, 2.8 - cheek, 2.4, 1.5); _c(ctx, (0.88, 0.40, 0.32), (0.26 if (child or female) else 0.16) + 0.15 * cheek); ctx.fill()
    if cfg.get("tuoi_gia", 0) > 0:                                                  # nếp nhăn nhẹ
        a = 0.35 * cfg["tuoi_gia"]
        ctx.move_to(5.6, 3.4); ctx.curve_to(5.0, 5.0, 5.0, 6.4, 5.8, 7.8)
        ctx.set_line_width(0.5); _c(ctx, sk_d, a + 0.2); ctx.stroke()
        _seg(ctx, (7.9, -0.6), (9.0, -1.2), 0.35, sk_d, outline=False)
        _seg(ctx, (7.9, 0.2), (8.9, 0.4), 0.35, sk_d, outline=False)
        if cfg["tuoi_gia"] >= 1.5:   # trán nhăn + bọng mắt (chỉ khi trán lộ)
            for i, yy in enumerate((-5.2, -6.6)):
                ctx.move_to(0.6 + i * 0.6, yy + 0.3); ctx.curve_to(3, yy - 0.5, 5.5, yy - 0.5, 7.6, yy + 0.2)
                ctx.set_line_width(0.45); _c(ctx, sk_d, 0.8); ctx.stroke()
            for ex in (0.8, 5.5):
                ctx.arc(ex + 0.3, 0.6, 1.6, 0.3, math.pi - 0.3)
                ctx.set_line_width(0.4); _c(ctx, sk_d, 0.7); ctx.stroke()
    ctx.restore()
    if cfg["hair"] == "chom":   # đầu cạo: bỏ nét viền chỗ mặt nối sọ sau
        ctx.save(); ctx.translate(0.8, fy); ctx.scale(frx, fry + jaw * 0.3)
        ctx.arc(0, 0, 1, -1.75, 2.55); ctx.restore()
    else:
        _ell(ctx, 0.8, fy, frx, fry + jaw * 0.3)
    ctx.set_line_width(1.0); _c(ctx, OUTLINE); ctx.stroke()
    ctx.arc(0.8, 0.5, frx - 0.7, -1.2, 0.5); ctx.set_line_width(0.7); _c(ctx, LIGHT, 0.5); ctx.stroke()
    # mắt
    wide = {"fear": 1.45, "shout": 1.25, "angry": 0.9, "determined": 0.85}.get(expr, 1.0)
    tilt = {"angry": 2.0, "determined": 1.1, "shout": 1.4, "sad": -1.7, "fear": -1.9, "smile": -0.5}.get(expr, 0.0)
    ey = 0.2 if child else -0.8
    eyes = ((0.9, 1.9), (5.6, 2.3)) if child else ((0.8, 1.7), (5.5, 2.1))
    eh = 1.55 if child else 1.35
    for ex, w in eyes:
        if blink:
            _seg(ctx, (ex - w, ey), (ex + w, ey), 0.8, OUTLINE, outline=False)
        elif expr == "smile":
            ctx.arc(ex, ey + 0.9, w * 0.9, math.pi * 1.15, math.pi * 1.85)
            ctx.set_line_width(0.9); _c(ctx, OUTLINE); ctx.stroke()
        else:
            _ell(ctx, ex, ey, w, eh * wide); _fill(ctx, (0.97, 0.95, 0.9), 0.5)
            r = 0.6 if expr == "fear" else (1.15 if child else 0.95)
            _circle(ctx, ex + 0.45, ey + 0.1, r, (0.08, 0.05, 0.04), outline=False)
            _circle(ctx, ex + 0.75, ey - 0.35, 0.34, (1, 1, 1), outline=False)
            if expr in ("angry", "determined"):
                inner = ex + w if ex < 3 else ex - w
                _poly(ctx, [(ex - w, ey - 1.6), (ex + w, ey - 1.6), (inner, ey - 0.1)], sk_d, outline=False)
            _seg(ctx, (ex - w, ey - 1.15 * wide), (ex + w, ey - 1.25 * wide), 0.7 if female else 0.6, OUTLINE, outline=False)
            if female:   # mi ngoài khóe mắt
                _seg(ctx, (ex + w * 0.9, ey - 1.1 * wide), (ex + w * 1.35, ey - 1.6 * wide), 0.45, OUTLINE, outline=False)
        if expr in ("sad", "fear"):
            _seg(ctx, (ex - w * 0.6, ey + 2.0), (ex + w * 0.6, ey + 1.8), 0.4, sk_d, outline=False)
    # lông mày: nữ/trẻ mảnh cong, nam đậm
    by = ey - 3.1 - (0.8 if expr in ("fear", "sad") else 0) - (0.6 if expr == "shout" else 0)
    bw = 1.0 if female else (1.2 if child else (2.0 if cfg.get("brow_col") else 1.6))
    bc = cfg.get("brow_col", cfg.get("hair_col", HAIR))
    ctx.move_to(-1.2, by + 0.1); ctx.curve_to(-0.2, by - 0.8, 1.6, by - 0.6 + tilt * 0.5, 2.5, by + tilt)
    ctx.set_line_width(bw); _c(ctx, bc); ctx.stroke()
    ctx.move_to(3.9, by + tilt); ctx.curve_to(5.0, by - 0.9 + tilt * 0.5, 6.8, by - 1.0, 7.8, by - 0.2)
    ctx.set_line_width(bw * 1.08); _c(ctx, bc); ctx.stroke()
    if expr in ("angry", "determined", "shout"):
        _seg(ctx, (3.0, ey - 2.4), (3.3, ey - 0.9), 0.5, sk_d, outline=False)
    # mũi (trẻ: nhỏ, tròn)
    if child:
        _poly(ctx, [(6.9, 0.2), (8.6, 3.0), (7.3, 3.6), (6.6, 3.2)], skin, lw=0.55)
        _seg(ctx, (6.1, 3.9), (7.6, 3.9), 0.6, sk_d, outline=False)
    else:
        _poly(ctx, [(6.8, -1.0), (9.0, 2.7), (7.4, 3.5), (6.5, 3.0)], skin, lw=0.6)
        _seg(ctx, (6.0, 3.9), (7.9, 3.9), 0.7, sk_d, outline=False)
    # miệng
    mx, my = (4.6, 6.2) if child else ((4.1, 6.6) if female else (4.6, 6.8))
    msz = 0.9 if child else (0.86 if female else 1.0)
    smile = {"smile": 1.6, "sad": -1.4, "angry": -0.9, "fear": -0.7, "determined": -0.4}.get(expr, 0.0)
    shapes = {"A": (3.2, 4.0), "E": (3.5, 2.2), "I": (3.4, 1.4), "O": (2.3, 3.4), "U": (1.5, 2.0), "F": (2.8, 1.1)}
    lipc = (0.62, 0.24, 0.22) if female else (0.38, 0.13, 0.11)
    if m == "X":
        ctx.move_to(mx - 2.7 * msz, my - 0.5 * smile)
        ctx.curve_to(mx - 1, my + 0.9 * smile, mx + 1, my + 0.9 * smile, mx + 2.5 * msz, my - 0.6 * smile)
        ctx.set_line_width(1.0 if not female else 1.15); _c(ctx, lipc); ctx.stroke()
        _seg(ctx, (mx - 1, my + 1.7), (mx + 1.2, my + 1.7), 0.5, shade(skin, 0.82), outline=False)
    else:
        w, h = shapes[m]
        if expr == "shout":
            w, h = w * 1.15, h * 1.3
        w, h = w * msz, h * (0.5 + 0.5 * msz)
        _ell(ctx, mx, my + h * 0.4, w, h * 0.6 + 0.3); _fill(ctx, (0.30, 0.07, 0.06), 0.7)
        ctx.save(); _ell(ctx, mx, my + h * 0.4, w, h * 0.6 + 0.3); ctx.clip()
        if m in ("A", "E", "I", "F"):
            ctx.rectangle(mx - w, my - 1, 2 * w, 1.0 + (0.4 if m == "I" else 0)); _c(ctx, (0.96, 0.94, 0.88)); ctx.fill()
        if m in ("A", "O", "E"):
            _ell(ctx, mx, my + h * 0.9, w * 0.6, h * 0.3); _c(ctx, (0.80, 0.35, 0.32)); ctx.fill()
        ctx.restore()
        if m == "F":
            _seg(ctx, (mx - 2.4, my + 1.5), (mx + 2.4, my + 1.4), 1.2, (0.72, 0.42, 0.36), outline=False)
        if m in ("O", "U"):
            _ell(ctx, mx, my + h * 0.4, w + 0.5, h * 0.6 + 0.8); ctx.set_line_width(0.9); _c(ctx, lipc); ctx.stroke()
    # râu (cha Bắc Hà): ria + râu cằm ngắn dày
    if cfg.get("rau") == "dai":
        rc = cfg.get("rau_col", (0.92, 0.91, 0.88))
        jb = jaw * 1.6
        for p, q in (((6.3, 4.4), (1.6, 6.6)), ((6.9, 4.4), (9.0, 6.8))):
            ctx.move_to(*p); ctx.curve_to(p[0] - 0.4, p[1] + 0.8, q[0] + 0.6, q[1] - 0.9, *q)
            ctx.set_line_width(1.4); _c(ctx, rc); ctx.stroke()
        # chòm râu bạc dài, chừa khoảng miệng
        ctx.move_to(0.0, 7.6 + jb); ctx.curve_to(0.6, 10.6 + jb, 1.8, 16.0 + jb, 3.6, 21.0 + jb)
        ctx.curve_to(4.6, 19.6 + jb, 5.4, 19.2 + jb, 6.2, 21.6 + jb)
        ctx.curve_to(7.2, 16.4 + jb, 8.8, 11.6 + jb, 8.8, 8.2 + jb)
        ctx.curve_to(7.6, 9.6 + jb, 6.2, 10.0 + jb, 4.6, 10.0 + jb)
        ctx.curve_to(3.0, 10.0 + jb, 1.4, 9.4 + jb, 0.0, 7.6 + jb)
        ctx.close_path(); _fill(ctx, _grad(0, 9, rc), 0.6)
        for (a, b) in (((3.0, 11.6), (4.0, 18.4)), ((6.0, 11.4), (5.6, 17.0))):
            _seg(ctx, (a[0], a[1] + jb), (b[0], b[1] + jb), 0.4, shade(rc, 0.78), outline=False)
    elif cfg.get("rau") == "tuong":
        # tướng: ria rủ dày hai bên miệng + chòm râu cằm đầy, chừa môi
        rc = cfg.get("rau_col", (0.12, 0.10, 0.09))
        jb = jaw * 1.6
        for p, q in (((6.2, 4.3), (1.4, 7.4)), ((7.0, 4.3), (9.2, 7.6))):
            ctx.move_to(*p); ctx.curve_to(p[0] - 0.6, p[1] + 0.6, q[0] + 0.8, q[1] - 1.6, *q)
            ctx.set_line_width(1.7); _c(ctx, rc); ctx.stroke()
        ctx.move_to(1.2, 9.0 + jb); ctx.curve_to(2.0, 12.0 + jb, 3.8, 15.6 + jb, 5.4, 16.0 + jb)
        ctx.curve_to(7.0, 15.4 + jb, 8.6, 12.0 + jb, 8.8, 8.8 + jb)
        ctx.curve_to(6.6, 10.0 + jb, 3.4, 10.0 + jb, 1.2, 9.0 + jb)
        ctx.close_path(); _fill(ctx, rc, 0.5)
        for (a, b) in (((3.6, 10.6), (4.6, 14.6)), ((6.4, 10.6), (6.0, 14.0))):
            _seg(ctx, (a[0], a[1] + jb), (b[0], b[1] + jb), 0.4, mix(rc, (0.6, 0.6, 0.6), 0.45), outline=False)
    elif cfg.get("rau"):
        rc = cfg.get("rau_col", (0.22, 0.20, 0.19))
        for p, q in (((6.3, 4.4), (2.2, 6.0)), ((6.9, 4.4), (8.6, 6.0))):
            ctx.move_to(*p); ctx.curve_to(p[0] - 0.4, p[1] + 0.6, q[0] + 0.6, q[1] - 0.8, *q)
            ctx.set_line_width(1.1); _c(ctx, rc); ctx.stroke()
        jb = jaw * 1.6
        ctx.move_to(1.6, 9.0 + jb); ctx.curve_to(2.8, 11.0 + jb, 4.6, 13.2 + jb, 5.6, 13.0 + jb)
        ctx.curve_to(6.8, 12.6 + jb, 8.0, 10.4 + jb, 8.2, 8.8 + jb)
        ctx.curve_to(6.4, 9.8 + jb, 3.4, 9.8 + jb, 1.6, 9.0 + jb)
        ctx.close_path(); _fill(ctx, rc, 0.5)
        _seg(ctx, (4.2, 10.4 + jb), (5.0, 12.2 + jb), 0.4, (0.50, 0.48, 0.46), outline=False)
    _hair_front(ctx, cfg, skin)


# ================================================================ TƯ THẾ (giống NV166, cử chỉ dân thường)
def _pose(anim, ph):
    s = math.sin(TAU * ph)
    p = dict(bob=0.6 * s, lean=2, legF=(4, 3), legB=(-3, 3), armF=(28, 70), armB=(10, 25), rot=0.0, blink=False)
    if anim == "idle":
        p["armF"] = (26 + 3 * s, 75); p["armB"] = (8 - 2 * s, 22)
        p["blink"] = 0.90 < ph < 0.95
    elif anim in ("walk", "run"):
        run = anim == "run"
        amp = 34 if run else 22
        c = math.cos(TAU * ph)
        p["legF"] = (amp * s, 6 + (26 if run else 14) * max(0.0, -c))
        p["legB"] = (-amp * s, 6 + (26 if run else 14) * max(0.0, c))
        p["bob"] = (3.5 if run else 2.0) * abs(s)
        p["lean"] = 11 if run else 4
        sw = (34 if run else 24) * s
        p["armF"] = (32 - sw * 0.4, 75 if run else 60)
        p["armB"] = (8 + sw, 50 if run else 22)
    elif anim == "attack":
        # dân thường: không đánh, chỉ đưa tay ra (đưa đồ / chỉ / gạt)
        p["legF"] = (14, 6); p["legB"] = (-10, 4)
        k = math.sin(math.pi * min(1.0, ph * 1.25))
        p["armF"] = (30 + 70 * k, 60 - 50 * k); p["lean"] = 2 + 6 * k
        p["armB"] = (4, 30)
    elif anim == "die":
        k = min(1.0, ph * 1.3)
        p["rot"] = -90 * k * k
        p["armF"] = (30 + 90 * k, 40); p["armB"] = (20 + 60 * k, 20)
        p["legF"] = (20 * k, 15); p["legB"] = (-8, 8); p["blink"] = ph > 0.5
    elif anim == "dead":
        p["rot"] = -90; p["armF"] = (120, 40); p["armB"] = (80, 20)
        p["legF"] = (20, 15); p["legB"] = (-8, 8); p["blink"] = True
    return p


# ================================================================ VẬT CẦM TAY
def _item(ctx, item, hand, ang, k=1.0):
    """vật trong tay (toàn thân); ang = góc cẳng tay (độ, từ phương thẳng đứng xuống)."""
    if not item:
        return
    x, y = hand
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k)
    if item == "but":
        a = math.radians(ang + 80)
        d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
        L = 15
        tip = (d[0] * L, d[1] * L)
        _seg(ctx, (-d[0] * 4, -d[1] * 4), tip, 1.6, BAMBOO)
        _poly(ctx, [(tip[0] + n[0] * 1.2, tip[1] + n[1] * 1.2), (tip[0] + d[0] * 5, tip[1] + d[1] * 5),
                    (tip[0] - n[0] * 1.2, tip[1] - n[1] * 1.2)], (0.06, 0.05, 0.05), lw=0.6)
    elif item == "giay":
        ctx.rotate(-0.25)
        ctx.rectangle(-3, -2, 13, 17); _fill(ctx, PAPER, 1.0)
        ctx.rectangle(-1.4, -0.4, 9.8, 13.8); ctx.set_line_width(0.4); _c(ctx, (0.55, 0.22, 0.12), 0.55); ctx.stroke()
    elif item == "vai":
        ctx.rotate(-0.2)
        for i, col in enumerate(((0.35, 0.46, 0.62), (0.70, 0.36, 0.24), (0.82, 0.74, 0.52))):
            _path(ctx, [(-4 + i * 1.5, -1 + i * 2.0), (7 + i * 1.2, -2 + i * 2.0), (8 + i, 2.5 + i * 2), (-3 + i, 3 + i * 2)])
            _fill(ctx, col, 0.8)
    elif item == "tui":
        _seg(ctx, (0, 0), (0.6, 4.0), 0.5, (0.40, 0.28, 0.16), outline=False)
        ctx.move_to(-3.6, 4.6); ctx.curve_to(-5.0, 10.6, 5.6, 10.8, 4.4, 4.6)
        ctx.curve_to(2.0, 3.2, -1.6, 3.2, -3.6, 4.6); ctx.close_path()
        _fill(ctx, (0.62, 0.45, 0.30), 0.9)
        _seg(ctx, (-2.6, 4.8), (3.4, 4.8), 0.9, (0.36, 0.24, 0.14), outline=False)
    elif item == "nan":
        a = math.radians(ang + 70)
        d = (math.sin(a), math.cos(a))
        for o in (-1.2, 0.0, 1.2):
            _seg(ctx, (-d[0] * 6 + o * d[1], -d[1] * 6 - o * d[0]), (d[0] * 16 + o * d[1], d[1] * 16 - o * d[0]),
                 0.7, BAMBOO, outline=False)
    elif item == "goi":
        ctx.rotate(0.1)
        _ell(ctx, 2.5, 3.0, 5.6, 4.0); _fill(ctx, (0.42, 0.54, 0.26), 1.0)
        _seg(ctx, (-2.6, 1.6), (7.6, 4.4), 0.6, (0.62, 0.50, 0.30), outline=False)
        _seg(ctx, (2.0, -0.8), (3.0, 6.8), 0.6, (0.62, 0.50, 0.30), outline=False)
    elif item == "gio":
        _seg(ctx, (0, 0), (-3.0, 7.0), 0.8, BAMBOO, outline=False)
        _seg(ctx, (0, 0), (5.0, 7.0), 0.8, BAMBOO, outline=False)
        ctx.move_to(-6.0, 7.0); ctx.line_to(8.0, 7.0); ctx.curve_to(7.6, 13.0, 5.0, 15.0, 1.0, 15.0)
        ctx.curve_to(-3.0, 15.0, -5.6, 13.0, -6.0, 7.0); ctx.close_path()
        _fill(ctx, _grad(-6, 8, (0.74, 0.60, 0.36)), 1.0)
        for xx in (-3.0, 0.0, 3.0, 6.0):
            _seg(ctx, (xx, 7.6), (xx * 0.8, 14.4), 0.4, (0.50, 0.38, 0.20), outline=False)
        _seg(ctx, (-5.6, 10.6), (7.6, 10.6), 0.4, (0.50, 0.38, 0.20), outline=False)
    ctx.restore()


# ================================================================ TOÀN THÂN
def _arm(ctx, cfg, sh, a, col, skin, L1, L2):
    e = _pt(sh, a[0], L1)
    h = _pt(e, a[0] + a[1], L2)
    wide = cfg["top"] == "giao"
    w = 8 if cfg["age"] != "tre" else 6.8
    _seg(ctx, sh, e, w + 1, col); _seg(ctx, e, h, w, col)
    ang = math.radians(a[0] + a[1]); d = (math.sin(ang), math.cos(ang)); n = (-d[1], d[0])
    if wide:   # ống tay giao lĩnh loe rộng
        c0 = (h[0] - d[0] * 8, h[1] - d[1] * 8)
        _poly(ctx, [(c0[0] + n[0] * 4, c0[1] + n[1] * 4), (h[0] - d[0] * 2 + n[0] * 8, h[1] - d[1] * 2 + n[1] * 8),
                    (h[0] - d[0] * 1 - n[0] * 7, h[1] - d[1] * 1 - n[1] * 7), (c0[0] - n[0] * 4, c0[1] - n[1] * 4)],
              shade(col, 0.92), lw=1.2)
    else:      # cổ tay áo hẹp, có viền gấu
        c0 = (h[0] - d[0] * 2.2, h[1] - d[1] * 2.2)
        _seg(ctx, (c0[0] + n[0] * w * 0.5, c0[1] + n[1] * w * 0.5), (c0[0] - n[0] * w * 0.5, c0[1] - n[1] * w * 0.5),
             1.0, shade(col, 0.6), outline=False)
    _circle(ctx, h[0], h[1], 2.8 if cfg["age"] != "tre" else 2.4, skin, lw=1)
    return h, a[0] + a[1]


def _foot(ctx, f, skin, kind, lw_k=1.0):
    if kind == "dep":   # dép cói: đế mỏng + quai
        _poly(ctx, [(f[0] - 3.4, f[1] + 0.6), (f[0] + 9.6, f[1] + 0.6), (f[0] + 9.4, f[1] + 2.2), (f[0] - 3.4, f[1] + 2.2)],
              (0.55, 0.42, 0.24), lw=0.8)
    # bàn chân trần: gót tròn, mu bàn chân thấp, ngón tròn
    ctx.move_to(f[0] - 2.4, f[1] - 3.0)
    ctx.curve_to(f[0] + 1.5, f[1] - 3.6, f[0] + 5.5, f[1] - 2.0, f[0] + 8.4, f[1] - 1.0)
    ctx.curve_to(f[0] + 10.2, f[1] - 0.4, f[0] + 10.0, f[1] + 1.4, f[0] + 8.0, f[1] + 1.4)
    ctx.line_to(f[0] - 2.0, f[1] + 1.4)
    ctx.curve_to(f[0] - 4.0, f[1] + 1.2, f[0] - 4.2, f[1] - 2.0, f[0] - 2.4, f[1] - 3.0); ctx.close_path()
    _fill(ctx, skin, 1.0 * lw_k)
    _seg(ctx, (f[0] + 7.0, f[1] - 0.6), (f[0] + 7.4, f[1] + 1.0), 0.35, shade(skin, 0.6), outline=False)
    if kind == "dep":
        _seg(ctx, (f[0] + 2.6, f[1] - 2.0), (f[0] + 4.4, f[1] + 0.6), 0.9, (0.45, 0.32, 0.18), outline=False)


def _kitcol(cfg, kit, key, kitkey):
    v = cfg[key]
    if v == "kit":
        return hex2rgb(kit.get(kitkey, "#795548"))
    return v


def _full(ctx, cfg, kit, anim, ph, expr, mouth, item, gio, non):
    skin = hex2rgb(kit.get("mau_da", cfg.get("skin", "#C68E5A")))
    if cfg.get("skin"):
        skin = mix(skin, hex2rgb(cfg["skin"]), 0.6)
    top_col = _kitcol(cfg, kit, "top_col", "mau_ao")
    pants = cfg["pants"]
    thigh, shin, torso, ua, fa, hk, shw = BODY[cfg["age"]]
    if cfg["sex"] == "nu":
        shw *= 0.9
    p = _pose(anim, ph)
    if item == "gay" and anim in ("idle", "walk", "run"):
        p["armF"] = (18 + 0.25 * (p["armF"][0] - 28), 34)       # tay chống gậy trước bụng
    p["lean"] += cfg.get("cong", 0)
    lying = abs(p["rot"]) / 90.0
    hipy = thigh + shin - 1
    ctx.save(); ctx.translate(-6 - 34 * lying, 0); ctx.scale(17 + 28 * lying, 4.2)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore(); _c(ctx, (0, 0, 0), 0.28); ctx.fill()
    ctx.save()
    if p["rot"]:
        ctx.translate(0, -hipy + (hipy - 8) * lying); ctx.rotate(math.radians(p["rot"])); ctx.translate(0, hipy)
    hip = (0, -hipy - p["bob"]); lean = p["lean"]
    sh = _pt(hip, 180 + lean, torso)
    neck = _pt(sh, 180 + lean, 4.5)
    head = _pt(sh, 180 + lean, 14.5 * hk)
    # tay sau (+ giỏ xách)
    hB, aB = _arm(ctx, cfg, sh, p["armB"], shade(top_col, 0.72), shade(skin, 0.82), ua, fa)
    if gio:
        _item(ctx, "gio", hB, aB, 1.0 if cfg["age"] != "tre" else 0.85)
    short = cfg.get("quan_ngan", False)

    def leg(lg, col, sk):
        k = _pt(hip, lg[0], thigh); f = _pt(k, lg[0] - lg[1], shin)
        w = 8 if cfg["age"] != "tre" else 6.6
        if short:   # quần lửng tới gối, ống chân để trần
            _seg(ctx, k, f, w - 2.4, sk)
            _seg(ctx, hip, _pt(hip, lg[0], thigh + 1.5), w + 0.6, col)
        else:
            _seg(ctx, hip, k, w, col)
            _seg(ctx, k, f, w - 0.6, col)
            ank = _pt(k, lg[0] - lg[1], shin - 4)
            _seg(ctx, ank, f, w - 3.2, sk)
        _foot(ctx, f, sk, cfg.get("chan", "tran"))
    leg(p["legB"], shade(pants, 0.75), shade(skin, 0.85))
    leg(p["legF"], pants, skin)
    # thân áo
    nx, ny = math.cos(math.radians(lean)), math.sin(math.radians(lean))
    sway = 0.09 * (p["legF"][0] - p["legB"][0])
    L = {"canh": 13, "dai": 30, "giao": 32}[cfg["top"]] * (torso / 30.0)
    hemy = hip[1] + L
    hw = 11.5 if cfg["age"] != "tre" else 9.5
    if cfg["sex"] == "nu":
        waist = (hip[0] + hw * 0.82, hip[1] - torso * 0.35)
    else:
        waist = (hip[0] + hw * 0.95, hip[1] - torso * 0.35)
    front = [(sh[0] + shw * nx, sh[1] + shw * ny), waist, (hip[0] + hw + 0.5, hip[1]),
             (hip[0] + hw + 2.5 + sway, hemy - 1)]
    robe = [(sh[0] - (shw - 0.5) * nx, sh[1] - (shw - 0.5) * ny)] + front + \
           [(hip[0] - hw - 1.5 + sway * 0.5, hemy + 1), (hip[0] - hw + 0.5, hip[1])]
    _path(ctx, robe); _fill(ctx, _grad(hip[0] - hw - 2, hip[0] + hw + 2, top_col), 1.6)
    ctx.move_to(*front[0]); ctx.line_to(*front[1]); ctx.line_to(*front[2]); ctx.line_to(*front[3])
    ctx.set_line_width(1.1); _c(ctx, LIGHT, 0.4); ctx.stroke()
    cx, cy = neck
    if cfg["top"] == "giao":
        for dx in (-7, 3):
            _seg(ctx, (hip[0] + dx, hip[1] + 4), (hip[0] + dx * 1.2 + sway * 0.6, hemy - 2), 0.8, shade(top_col, 0.6), outline=False)
        _poly(ctx, [(cx - 4, cy), (cx + 3, cy), (hip[0] + 6, hip[1] - 12), (hip[0] + 3, hip[1] - 12)], INNER, lw=0.8)
        _seg(ctx, (hip[0] + 6, hip[1] - 12), (hip[0] + 12 + sway, hemy - 2), 0.9, shade(top_col, 0.5), outline=False)
        sash = cfg.get("sash", shade(top_col, 0.6))
        _seg(ctx, (hip[0] - 11, hip[1] - 1), (hip[0] + 11, hip[1] - 1), 3.0, sash)
        _seg(ctx, (hip[0] + 4, hip[1]), (hip[0] + 6 + sway, hip[1] + 13), 1.8, sash)
    elif cfg["top"] == "dai":
        # cổ đứng + vạt chéo cài khuy bên phải, xẻ tà hai bên
        _seg(ctx, (cx - 3.5, cy + 0.5), (cx + 3.5, cy + 0.2), 2.2, shade(top_col, 0.7))
        ctx.move_to(cx + 3.0, cy + 1.6); ctx.curve_to(cx + 7, cy + 4, sh[0] + shw * 0.9, sh[1] + 6, waist[0] - 0.5, waist[1] - 2)
        ctx.set_line_width(0.9); _c(ctx, shade(top_col, 0.5)); ctx.stroke()
        for t in (0.35, 0.65):
            bx = cx + 3 + (waist[0] - cx - 3) * t
            by = cy + 1.6 + (waist[1] - 2 - cy - 1.6) * t
            _circle(ctx, bx, by, 0.8, shade(top_col, 0.45), outline=False)
        _seg(ctx, (hip[0] + hw * 0.55, hip[1] + 2), (hip[0] + hw * 0.6 + sway, hemy - 1), 0.9, shade(top_col, 0.5), outline=False)
        _seg(ctx, (hip[0] - 2, hip[1] + 4), (hip[0] - 2.5 + sway * 0.6, hemy - 1), 0.7, shade(top_col, 0.6), outline=False)
    else:  # canh: cổ tròn, nẹp khuy giữa
        _ell(ctx, cx + 0.5, cy + 1.0, 3.6, 1.6); _c(ctx, shade(skin, 0.8)); ctx.fill()
        top_y = cy + 2.0
        ctx.move_to(cx + 1.5, top_y); ctx.line_to(hip[0] + 3 + sway * 0.3, hemy - 0.5)
        ctx.set_line_width(0.9); _c(ctx, shade(top_col, 0.5)); ctx.stroke()
        for t in (0.25, 0.5, 0.75):
            _circle(ctx, cx + 1.5 + (hip[0] + 3 - cx - 1.5) * t + 0.9, top_y + (hemy - top_y) * t, 0.7,
                    shade(top_col, 0.45), outline=False)
    _seg(ctx, sh, neck, 5.5 if cfg["age"] != "tre" else 4.6, shade(skin, 0.75))
    _ell(ctx, sh[0] - 1, sh[1] + 1, 6, 2.0); _c(ctx, (0, 0, 0), 0.22); ctx.fill()
    ctx.save(); ctx.translate(head[0] + 1, head[1]); ctx.rotate(math.radians(lean) * 0.5); ctx.scale(hk, hk)
    _head(ctx, cfg, skin, expr, mouth, p["blink"])
    if non:
        _non(ctx)
    ctx.restore()
    hF, aF = _arm(ctx, cfg, sh, p["armF"], top_col, skin, ua, fa)
    if item == "gay":
        if not p["rot"]:
            gx = hF[0] + 2.5
            _seg(ctx, (gx + 1.5, 0.0), (gx - 0.8, hF[1] - 9), 2.6, cfg.get("gay_col", (0.42, 0.27, 0.14)))
            _seg(ctx, (gx + 0.8, -4.0), (gx - 1.2, hF[1] - 6), 0.7, (0.66, 0.48, 0.30), outline=False)
            _circle(ctx, hF[0], hF[1], 2.8, skin, lw=1)
    else:
        _item(ctx, item, hF, aF, 1.0 if cfg["age"] != "tre" else 0.85)
    ctx.restore()
    if item == "gay" and p["rot"]:   # gậy rơi đổ theo người, nằm dọc thân trên mặt đất
        k = abs(p["rot"]) / 90.0
        ctx.save(); ctx.translate(10, 0); ctx.rotate(-math.radians(86) * k)
        _seg(ctx, (0, -1.6), (0, -64), 2.6, cfg.get("gay_col", (0.42, 0.27, 0.14)))
        ctx.restore()


def _non(ctx):
    """nón lá (chỉ dùng toàn thân)."""
    ctx.move_to(-15.0, -7.0); ctx.line_to(1.0, -21.0); ctx.line_to(17.0, -8.6)
    ctx.curve_to(8, -5.4, -6, -5.0, -15.0, -7.0); ctx.close_path()
    _fill(ctx, _grad(-15, 17, (0.86, 0.78, 0.56)), 1.0)
    for t in (0.35, 0.65):
        ctx.move_to(-15 + 16 * t, -7 - 14 * t); ctx.line_to(17 - 16 * t, -8.6 - 12.4 * t)
        ctx.set_line_width(0.4); _c(ctx, (0.60, 0.52, 0.34)); ctx.stroke()
    _seg(ctx, (-6.0, -6.2), (-2.0, 6.0), 0.4, (0.55, 0.30, 0.22), outline=False)


# ================================================================ CẬN CẢNH (gốc giữa ngực, đầu cao ~60 đv)
def _bust(ctx, cfg, kit, ph, expr, mouth, item):
    skin = hex2rgb(kit.get("mau_da", cfg.get("skin", "#C68E5A")))
    if cfg.get("skin"):
        skin = mix(skin, hex2rgb(cfg["skin"]), 0.6)
    col = _kitcol(cfg, kit, "top_col", "mau_ao")
    child = cfg["age"] == "tre"
    female = cfg["sex"] == "nu"
    W = 38 if child else (43 if female else 47)
    S = -24 if child else -27
    br = 1.2 * math.sin(TAU * ph)
    ctx.save(); ctx.translate(0, -br * 0.5)
    # thân: vai dốc, ngực thu dần
    ctx.move_to(-W, 70); ctx.curve_to(-W + 1, 30, -W + 2, 4, -W * 0.84, -6)
    ctx.curve_to(-W * 0.66, S + 7, -W * 0.37, S + 2, -6, S); ctx.line_to(13, S)
    ctx.curve_to(W * 0.58, S + 2, W * 0.84, S + 11, W * 0.93, -2); ctx.curve_to(W * 0.99, 20, W, 45, W + 1, 70)
    ctx.close_path()
    _fill(ctx, _grad(-W, W + 1, col), 2.2)
    ctx.move_to(13, S + 1); ctx.curve_to(W * 0.58, S + 3, W * 0.83, S + 12, W * 0.92, -2); ctx.curve_to(W * 0.98, 20, W, 45, W, 68)
    ctx.set_line_width(2.0); _c(ctx, LIGHT, 0.35); ctx.stroke()
    for x0, x1 in ((-W * 0.62, -W * 0.75), (-W * 0.28, -W * 0.40)):
        _seg(ctx, (x0, 10), (x1, 68), 1.3, shade(col, 0.58), outline=False)
    # cổ + bóng cằm
    nw = 6.5 if child else (7.5 if female else 8.5)
    _poly(ctx, [(3.5 - nw, -38), (3.5 + nw, -38), (3.5 + nw, S + 4), (3.5 - nw, S + 6)], shade(skin, 0.8), lw=1.5)
    _ell(ctx, 3, -33, 10, 4.6); _c(ctx, (0, 0, 0), 0.28); ctx.fill()
    top = cfg["top"]
    if top == "giao":
        _poly(ctx, [(-12, S + 1), (-3, S), (18, 26), (11, 28)], INNER, lw=1.3)
        _poly(ctx, [(20, S), (11, S + 2), (8, 6), (13, 4)], INNER, lw=1.3)
        _ell(ctx, 3, S + 7, 13, 3.5); _c(ctx, (0, 0, 0), 0.2); ctx.fill()
        _seg(ctx, (18, 26), (36, 68), 1.2, shade(col, 0.5), outline=False)
        _seg(ctx, (-W + 1, 60), (W, 60), 5, cfg.get("sash", shade(col, 0.6)))
    elif top == "dai":
        # cổ đứng thấp + vạt chéo sang nách phải, khuy tết
        _poly(ctx, [(3.5 - nw - 3, S - 4), (3.5 + nw + 3, S - 4), (3.5 + nw + 4, S + 3), (3.5 - nw - 4, S + 3)],
              shade(col, 0.78), lw=1.4)
        _seg(ctx, (3.5 - nw - 3, S - 1), (3.5 + nw + 3, S - 1), 0.8, mix(col, LIGHT, 0.3), outline=False)
        ctx.move_to(3.5 + nw + 2, S + 3); ctx.curve_to(W * 0.45, S + 8, W * 0.70, S + 16, W * 0.86, 2)
        ctx.set_line_width(1.5); _c(ctx, shade(col, 0.45)); ctx.stroke()
        for (bx, by) in ((3.5 + nw + 8, S + 5.6), (W * 0.58, S + 12), (W * 0.76, S + 20)):
            _circle(ctx, bx, by, 1.7, shade(col, 0.45), lw=0.8)
    else:  # canh: cổ tròn hở cổ, nẹp khuy giữa
        ctx.move_to(3.5 - nw - 4, S + 1); ctx.curve_to(3.5 - nw, S + 9, 3.5 + nw, S + 9, 3.5 + nw + 4, S + 1)
        ctx.line_to(3.5 + nw, S - 1); ctx.line_to(3.5 - nw, S - 1); ctx.close_path()
        _fill(ctx, shade(skin, 0.78), 1.2)
        ctx.move_to(3.5 - nw - 4, S + 1); ctx.curve_to(3.5 - nw, S + 9, 3.5 + nw, S + 9, 3.5 + nw + 4, S + 1)
        ctx.set_line_width(2.4); _c(ctx, shade(col, 0.7)); ctx.stroke()
        ctx.move_to(5, S + 8); ctx.line_to(7, 70)
        ctx.set_line_width(1.4); _c(ctx, shade(col, 0.45)); ctx.stroke()
        for by in (S + 16, S + 34, S + 52):
            _circle(ctx, 8.4, by, 1.6, shade(col, 0.42), lw=0.7)
    hk = 2.5 if child else 2.3
    hy = -56 if child else -58
    tilt = {"sad": 0.08, "shout": -0.08, "angry": 0.04, "fear": -0.05}.get(expr, 0.0)
    nod = {"A": 1.4, "O": 1.0, "E": 0.7, "U": 0.5, "I": 0.3, "F": 0.3}.get(mouth, 0.0)   # gật nhẹ theo khẩu hình
    ctx.save(); ctx.translate(4, hy + nod); ctx.rotate(tilt - 0.012 * nod); ctx.scale(hk, hk)
    _head(ctx, cfg, skin, expr, mouth, 0.93 < ph < 0.97 and expr in ("neutral", "determined"))
    ctx.restore()
    if item == "gay":
        _bust_staff(ctx, cfg, col, skin, W)
    elif item:
        _bust_hand(ctx, cfg, col, skin, expr, br, item, W)
    ctx.restore()


def _bust_staff(ctx, cfg, col, skin, W):
    """bô lão chống gậy: gậy dựng đứng bên phải thân, không cắt qua mặt."""
    gx = W * 0.62
    wood = cfg.get("gay_col", (0.42, 0.27, 0.14))
    ex, ey = W * 0.84, 50.0
    ctx.move_to(W * 0.80, -6); ctx.curve_to(W * 0.96, 10, W * 0.97, 30, ex + 2, ey - 6)
    ctx.set_line_width(1.6); _c(ctx, shade(col, 0.42)); ctx.stroke()
    _seg(ctx, (gx + 1.0, 74), (gx - 1.0, -10), 5.0, wood)
    _seg(ctx, (gx - 0.4, 70), (gx - 2.0, -6), 1.2, (0.66, 0.48, 0.30), outline=False)
    _ell(ctx, gx - 1.2, -11, 4.2, 3.0); _fill(ctx, shade(wood, 1.15), 1.4)          # đầu gậy u
    hx, hy = gx, 26.0
    if cfg["top"] == "giao":
        ctx.move_to(ex + 4, ey - 14); ctx.curve_to(ex + 8, ey + 4, hx + 10, hy + 18, hx - 2, hy + 14)
        ctx.curve_to(hx - 10, hy + 10, hx - 6, hy + 2, hx + 2, hy + 4)
        ctx.curve_to(hx + 8, hy + 6, ex - 4, ey - 10, ex + 4, ey - 14); ctx.close_path()
        _fill(ctx, _grad(hx - 10, ex + 8, col), 1.8)
    else:
        _seg(ctx, (ex, ey), (hx + 3, hy + 6), 14, col)
    _ell(ctx, hx, hy, 6.2, 5.6); _fill(ctx, skin, 1.5)
    for i in range(3):
        _seg(ctx, (hx - 4, hy - 1.6 + i * 2.2), (hx + 4, hy - 1.6 + i * 2.2), 0.8, shade(skin, 0.65), outline=False)


def _bust_hand(ctx, cfg, col, skin, expr, br, item, W):
    """tay trước ngực cầm vật (tay áo hẹp; giao lĩnh tay rộng)."""
    child = cfg["age"] == "tre"
    up = {"shout": 18, "determined": 9, "angry": 12, "fear": 6, "smile": 4}.get(expr, 0) + 2 * br
    hx, hy = (19, 30 - up) if child else (23, 32 - up)
    hr = 5.0 if child else 5.8
    _ell(ctx, hx - 4, hy + 20, 18, 6.5); _c(ctx, (0, 0, 0), 0.2); ctx.fill()
    if cfg["top"] == "giao":
        ctx.move_to(W * 0.72, -4); ctx.curve_to(W * 0.98, 10, W * 0.94, hy, hx + 14, hy + 12)
        ctx.curve_to(hx + 4, hy + 26, hx - 14, hy + 26, hx - 18, hy + 14)
        ctx.curve_to(hx - 8, hy + 4, 18, 10, W * 0.72, -4); ctx.close_path()
        _fill(ctx, _grad(hx - 18, hx + 22, col), 1.8)
        cuff = (hx - 2, hy + 12)
    else:
        # tay áo hẹp: cánh tay áp sườn (chỉ một nét gấp), cẳng tay gập ngang trước ngực
        ex, ey = W * 0.80, 46.0
        ctx.move_to(W * 0.80, -6); ctx.curve_to(W * 0.96, 10, W * 0.97, 30, ex + 2, ey - 6)
        ctx.set_line_width(1.6); _c(ctx, shade(col, 0.42)); ctx.stroke()
        wx, wy = hx + 5, hy + 7
        tw = 12.5 if child else 15.0
        _seg(ctx, (ex, ey), (wx, wy), tw, col)
        dx, dy = wx - ex, wy - ey
        dl = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / dl, dx / dl
        _seg(ctx, (ex + nx * tw * 0.28, ey + ny * tw * 0.28), (wx + nx * tw * 0.28 - dx / dl * 3, wy + ny * tw * 0.28 - dy / dl * 3),
             tw * 0.32, mix(col, (1, 1, 1), 0.16), outline=False)
        cx0, cy0 = wx + dx / dl * -2.5, wy + dy / dl * -2.5
        _seg(ctx, (cx0 + nx * tw * 0.5, cy0 + ny * tw * 0.5), (cx0 - nx * tw * 0.5, cy0 - ny * tw * 0.5), 2.0,
             shade(col, 0.55), outline=False)
        cuff = (hx + 2, hy + 9)
    # vật cầm (vẽ trước bàn tay để ngón tay ôm lên)
    if item == "but":
        ctx.save(); ctx.translate(hx, hy + 4); ctx.scale(1.9, 1.9)
        a = math.radians(168); d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
        tip = (d[0] * 15, d[1] * 15)
        _seg(ctx, (-d[0] * 4, -d[1] * 4), tip, 1.7, BAMBOO)
        _poly(ctx, [(tip[0] + n[0] * 1.3, tip[1] + n[1] * 1.3), (tip[0] + d[0] * 6, tip[1] + d[1] * 6),
                    (tip[0] - n[0] * 1.3, tip[1] - n[1] * 1.3)], (0.06, 0.05, 0.05), lw=0.6)
        ctx.restore()
    elif item == "giay":
        ctx.save(); ctx.translate(hx - 4, hy + 2); ctx.rotate(-0.12)
        ctx.rectangle(-34, -24, 30, 38); _fill(ctx, PAPER, 1.6)
        ctx.rectangle(-31, -21, 24, 32); ctx.set_line_width(0.8); _c(ctx, (0.55, 0.22, 0.12), 0.5); ctx.stroke()
        _ell(ctx, -20, -6, 9, 7); _c(ctx, LIGHT, 0.25); ctx.fill()
        ctx.restore()
    elif item == "vai":
        ctx.save(); ctx.translate(hx - 6, hy + 4); ctx.rotate(-0.15)
        for i, c in enumerate(((0.35, 0.46, 0.62), (0.72, 0.38, 0.25), (0.84, 0.76, 0.54))):
            _path(ctx, [(-22 + i * 3, -12 + i * 6), (6 + i * 2, -14 + i * 6), (8 + i * 2, -6 + i * 6), (-20 + i * 3, -4 + i * 6)])
            _fill(ctx, c, 1.3)
        ctx.move_to(-18, -12); ctx.line_to(4, -13.4)
        ctx.set_line_width(0.6); ctx.set_dash([1.6, 1.4]); _c(ctx, (0.95, 0.92, 0.85)); ctx.stroke(); ctx.set_dash([])
        ctx.restore()
    elif item == "tui":
        ctx.save(); ctx.translate(hx - 1, hy + 4)
        ctx.move_to(-9, -2); ctx.curve_to(-13, 14, 11, 15, 8, -2); ctx.curve_to(4, -6, -5, -6, -9, -2); ctx.close_path()
        _fill(ctx, _grad(-12, 10, (0.62, 0.45, 0.30)), 1.4)
        _seg(ctx, (-7, -2.5), (7, -2.5), 1.8, (0.36, 0.24, 0.14), outline=False)
        ctx.restore()
    elif item == "nan":
        ctx.save(); ctx.translate(hx, hy + 4); ctx.rotate(-0.95)
        for o in (-2.4, 0.0, 2.4):
            ctx.rectangle(-34, o - 0.8, 46, 1.6); _fill(ctx, BAMBOO, 0.7)
        ctx.restore()
    elif item == "goi":
        ctx.save(); ctx.translate(hx - 8, hy + 2)
        _ell(ctx, -6, 0, 14, 10); _fill(ctx, _grad(-20, 8, (0.42, 0.55, 0.26)), 1.6)
        _seg(ctx, (-19, -3), (7, 4), 1.0, (0.66, 0.54, 0.32), outline=False)
        _seg(ctx, (-8, -10), (-4, 10), 1.0, (0.66, 0.54, 0.32), outline=False)
        for t in (-14, -2):
            _seg(ctx, (t, -6), (t + 5, -1), 0.6, (0.30, 0.40, 0.18), outline=False)
        ctx.restore()
    # bàn tay
    _ell(ctx, cuff[0] + 1, cuff[1] - 4, hr, hr * 0.88); _fill(ctx, skin, 1.5)
    _ell(ctx, cuff[0] + 4.4, cuff[1] - 7, hr * 0.42, hr * 0.32); _fill(ctx, mix(skin, LIGHT, 0.2), 1.0)
    for i in range(3):
        _seg(ctx, (cuff[0] - 2, cuff[1] - 5 + i * 2.1), (cuff[0] + 3, cuff[1] - 5 + i * 2.1), 0.8, shade(skin, 0.65), outline=False)


def draw_role(ctx, cfg, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", cam="mac_dinh",
              gio=None, non=False):
    """view="full": toàn thân, gốc = điểm chạm đất, quay phải, 100 đv = 1,8 m.
       view="bust": cận cảnh, gốc giữa ngực, đầu cao ~60 đv."""
    kit = kit or {}
    ph = ph % 1.0
    item = cfg.get("cam") if cam == "mac_dinh" else cam
    gio = cfg.get("gio", False) if gio is None else gio
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, cfg, kit, ph, expr, mouth, item)
    else:
        ctx.scale(cfg["height"], cfg["height"])
        _full(ctx, cfg, kit, anim, ph, expr, mouth, item, gio, non)
    ctx.restore()
