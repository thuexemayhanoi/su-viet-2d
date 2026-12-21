# -*- coding: utf-8 -*-
"""DC09 (mã tạm) - Đồ nội thất gỗ: án thư, sập, bàn, ghế đẩu, chiếu cói.

Đạo cụ nội thất dùng cho 26 phim (cảnh "án thư", "sập", "trên bàn", "kéo ghế", "chiếu").
Chưa có mã trong Excel: chủ dự án cấp mã chính thức rồi đổi tên file. Vẽ hoàn toàn bằng code (cairo, cắt giấy 2D).
Dạng ước lệ của đồ gỗ Việt, không phục dựng một hiện vật cụ thể; KHÔNG có chữ (câu đối, hoành phi để trơn).
Gốc tọa độ = tâm cạnh trước chạm sàn. Đơn vị: 100 = 1,8 m. Nhìn chính diện hơi cao (thấy mặt trên), nắng trên-trái.

form:   "an_thu" (bàn viết thấp, ngồi chiếu) | "sap" (sập gỗ nằm/ngồi) | "ban" (bàn vuông chân cao, thời Lê–Tây Sơn)
        | "ghe" (ghế đẩu gỗ) | "chieu" (chiếu cói trải sàn) | "chieu_cuon" (chiếu cuộn).
muc:    mức giàu: "dan" (gỗ mộc, chân thẳng, không chạm) | "kha" (gỗ nâu đánh dầu, yếm chạm đơn giản)
        | "quy" (sơn son thếp vàng, chạm mây – dùng cho cung điện, dinh quan).
thoi_ky: "co" (trước thế kỷ X: đồ thấp, chân khối) | "trung" (Lý–Trần–Lê sơ: chân quỳ đơn giản)
        | "muon" (Lê trung hưng–Tây Sơn, thế kỷ XVII–XVIII: chân quỳ dạ cá cuốn, yếm chạm). "ban"/"ghe" ở "co" tự hạ thấp.
do_tren: đồ đặt trên mặt (án thư, bàn, sập): None | "giay" (giấy trắng + nghiên + bút, không chữ)
        | "tra" (ấm chén gốm) | "nen" (một cây nến đứng).
chieu:  True -> trải chiếu trên mặt sập. state: normal | broken (gãy một chân, mặt nghiêng; chiếu rách mép).
anim:   idle | walk/run (đồ bị kéo: nghiêng nhẹ) | attack (đặt mạnh: nảy).
"""
import math
import cairo

META = {"id": "DC09", "ten": "Đồ nội thất gỗ: án thư, sập, bàn, ghế, chiếu (mã tạm)", "length_m": 1.1,
        "kind": "prop", "provisional": True, "no_text": True,
        "forms": ["an_thu", "sap", "ban", "ghe", "chieu", "chieu_cuon"], "muc": ["dan", "kha", "quy"],
        "thoi_ky": ["co", "trung", "muon"]}

TAU = math.tau
OUTLINE = (0.10, 0.07, 0.05)
LIGHT = (1.0, 0.95, 0.82)
LW = 0.55

# bảng màu theo mức giàu: (gỗ, gỗ tối, gỗ sáng, viền trang trí)
PALETTE = {
    "dan": ((0.60, 0.45, 0.29), (0.40, 0.28, 0.17), (0.74, 0.60, 0.42), None),
    "kha": ((0.43, 0.25, 0.14), (0.27, 0.15, 0.08), (0.60, 0.40, 0.25), (0.62, 0.44, 0.26)),
    "quy": ((0.58, 0.12, 0.08), (0.36, 0.06, 0.04), (0.74, 0.25, 0.16), (0.86, 0.66, 0.26)),
}
SEDGE = (0.83, 0.74, 0.50)          # cói phơi
SEDGE_D = (0.64, 0.54, 0.33)
DYE_RED = (0.66, 0.16, 0.12)        # cói nhuộm đỏ (chiếu hoa)
PAPER = (0.95, 0.91, 0.78)
INK = (0.12, 0.11, 0.12)
CLAY = (0.52, 0.40, 0.28)
GLAZE = (0.44, 0.50, 0.40)

# kích thước (dài, cao mặt, dày mặt, sâu mặt nhìn thấy) theo form
DIMS = {
    "an_thu": (62.0, 20.0, 2.4, 5.0),
    "sap": (104.0, 25.0, 3.6, 8.0),
    "ban": (52.0, 42.0, 2.6, 6.0),
    "ghe": (22.0, 25.0, 2.2, 4.0),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _fs(ctx, col, lw=LW):
    if isinstance(col, tuple):
        _c(ctx, col)
    else:
        ctx.set_source(col)
    ctx.fill_preserve()
    ctx.set_line_width(lw)
    _c(ctx, OUTLINE)
    ctx.stroke()


def _ell(ctx, x, y, rx, ry):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 1e-3), max(ry, 1e-3))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()


def _grad(x0, x1, col, dark):
    """nắng trên-trái: trái sáng, phải tối."""
    g = cairo.LinearGradient(x0, 0, x1, 0)
    g.add_color_stop_rgb(0, *[min(1.0, c * 1.12 + 0.03) for c in col])
    g.add_color_stop_rgb(0.55, *col)
    g.add_color_stop_rgb(1, *dark)
    return g


def _shadow(ctx, w, depth=6.0):
    ctx.save()
    ctx.translate(w * 0.08, -depth * 0.35)
    ctx.scale(w * 0.62, depth * 0.55)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.22)
    ctx.fill()


# ---------------------------------------------------------------- chân bàn
def _leg(ctx, x, top, h, w, style, wood, dark, side):
    """một chân từ y=top xuống y=top+h; side=-1 chân trái (chân quỳ cuốn ra ngoài), +1 chân phải."""
    bot = top + h
    if style == "co":                                    # chân khối thấp
        _path(ctx, [(x - w * 0.75, top), (x + w * 0.75, top), (x + w * 0.8, bot), (x - w * 0.8, bot)])
        _fs(ctx, wood)
        return
    if style == "trung":                                 # chân vuông thon dần
        _path(ctx, [(x - w * 0.55, top), (x + w * 0.55, top), (x + w * 0.38, bot), (x - w * 0.38, bot)])
        _fs(ctx, wood)
        _path(ctx, [(x - w * 0.55, bot - 0.9), (x + w * 0.55, bot - 0.9), (x + w * 0.6, bot), (x - w * 0.6, bot)])
        _fs(ctx, dark, 0.4)
        return
    # "muon": chân quỳ dạ cá — bụng cong vào trong, bàn chân cuốn ra ngoài
    o = side
    ctx.move_to(x - w * 0.5, top)
    ctx.line_to(x + w * 0.5, top)
    ctx.curve_to(x + w * 0.5 - o * w * 0.6, top + h * 0.35, x + w * 0.25 - o * w * 0.9, top + h * 0.7,
                 x + o * w * 0.9 + w * 0.2, bot - 1.4)
    ctx.curve_to(x + o * w * 1.4, bot - 1.6, x + o * w * 1.5, bot, x + o * w * 1.0, bot)
    ctx.line_to(x - w * 0.45 + o * w * 0.2, bot)
    ctx.curve_to(x - w * 0.5 - o * w * 0.3, top + h * 0.72, x - w * 0.5 - o * w * 0.2, top + h * 0.35,
                 x - w * 0.5, top)
    ctx.close_path()
    _fs(ctx, wood)
    # vòng cuốn bàn chân
    _ell(ctx, x + o * w * 0.95, bot - 1.0, 0.9, 0.8)
    _fs(ctx, dark, 0.35)


def _apron(ctx, x0, x1, y, h, muc, wood, dark, trim, thoi_ky):
    """yếm dưới mặt bàn: dân = thanh trơn; khá = yếm lượn; quý = yếm lượn + chạm mây thếp vàng."""
    if muc == "dan" or thoi_ky == "co":
        _path(ctx, [(x0, y), (x1, y), (x1, y + h * 0.55), (x0, y + h * 0.55)])
        _fs(ctx, dark, 0.45)
        return
    ctx.move_to(x0, y)
    ctx.line_to(x1, y)
    ctx.line_to(x1, y + h)
    n = 3 if (x1 - x0) > 40 else 2
    seg = (x1 - x0) / n
    for i in range(n):
        xa = x1 - i * seg
        xb = xa - seg
        ctx.curve_to(xa - seg * 0.15, y + h * 0.35, xb + seg * 0.15, y + h * 0.35, xb, y + h)
    ctx.close_path()
    _fs(ctx, wood, 0.45)
    if trim is not None:
        # chạm mây: các vòng xoắn nhỏ dọc yếm (không phải chữ)
        cx = (x0 + x1) / 2
        for k in (-1, 0, 1) if n == 3 else (-0.5, 0.5):
            px = cx + k * seg
            ctx.arc(px, y + h * 0.45, h * 0.22, math.pi * 0.2, math.pi * 1.7)
            ctx.set_line_width(0.45)
            _c(ctx, trim, 0.95 if muc == "quy" else 0.6)
            ctx.stroke()
        _path(ctx, [(x0, y), (x1, y), (x1, y + 0.6), (x0, y + 0.6)])
        _c(ctx, trim, 0.9 if muc == "quy" else 0.5)
        ctx.fill()


def _top(ctx, w, y, thick, depth, wood, dark, light, trim, muc):
    """mặt bàn: mặt trên (hình thang lùi sâu) + cạnh dày phía trước."""
    hw = w / 2
    ins = depth * 0.45
    _path(ctx, [(-hw, y), (hw, y), (hw - ins, y - depth), (-hw + ins, y - depth)])
    g = cairo.LinearGradient(0, y - depth, 0, y)
    g.add_color_stop_rgb(0, *light)
    g.add_color_stop_rgb(1, *wood)
    _fs(ctx, g)
    # vân gỗ trên mặt
    for i in range(3):
        yy = y - depth * (0.25 + 0.25 * i)
        ctx.move_to(-hw + ins * 0.6, yy)
        ctx.curve_to(-hw * 0.3, yy - 0.4, hw * 0.3, yy + 0.4, hw - ins * 0.6, yy)
        ctx.set_line_width(0.3)
        _c(ctx, dark, 0.35)
        ctx.stroke()
    # vệt bóng nắng trên mặt (trái)
    _path(ctx, [(-hw + 2, y - 0.6), (-hw * 0.35, y - 0.6), (-hw * 0.4 + ins, y - depth + 0.6),
                (-hw + ins + 1.5, y - depth + 0.6)])
    _c(ctx, LIGHT, 0.18)
    ctx.fill()
    # cạnh trước
    _path(ctx, [(-hw - 0.6, y), (hw + 0.6, y), (hw + 0.6, y + thick), (-hw - 0.6, y + thick)])
    _fs(ctx, _grad(-hw, hw, wood, dark))
    if trim is not None and muc in ("kha", "quy"):
        ctx.move_to(-hw, y + thick * 0.5)
        ctx.line_to(hw, y + thick * 0.5)
        ctx.set_line_width(0.4 if muc == "kha" else 0.6)
        _c(ctx, trim, 0.9)
        ctx.stroke()


# ---------------------------------------------------------------- đồ đặt trên mặt (không chữ)
def _items(ctx, kind, y, w, ph, lit=True):
    if kind == "giay":
        # hai tờ giấy dó trắng chồng lệch + nghiên đá + bút lông gác giá
        _path(ctx, [(-w * 0.30, y - 0.2), (-w * 0.02, y - 0.2), (w * 0.0, y - 3.2), (-w * 0.26, y - 3.2)])
        _fs(ctx, (0.88, 0.84, 0.70), 0.3)
        _path(ctx, [(-w * 0.22, y - 0.5), (w * 0.08, y - 0.5), (w * 0.10, y - 3.6), (-w * 0.18, y - 3.6)])
        _fs(ctx, PAPER, 0.3)
        for k in range(2):                               # nếp gấp mờ, không chữ
            yy = y - 1.3 - k * 1.2
            ctx.move_to(-w * 0.16, yy)
            ctx.line_to(w * 0.06, yy)
            ctx.set_line_width(0.15)
            _c(ctx, (0.70, 0.64, 0.50), 0.6)
            ctx.stroke()
        _path(ctx, [(w * 0.18, y), (w * 0.30, y), (w * 0.29, y - 1.6), (w * 0.19, y - 1.6)])
        _fs(ctx, (0.25, 0.25, 0.27), 0.3)
        _ell(ctx, w * 0.245, y - 1.6, w * 0.05, 0.5)
        _c(ctx, INK)
        ctx.fill()
        ctx.move_to(w * 0.14, y - 0.2)
        ctx.line_to(w * 0.36, y - 1.9)
        ctx.set_line_width(0.55)
        _c(ctx, (0.72, 0.58, 0.32))
        ctx.stroke()
        _ell(ctx, w * 0.375, y - 2.0, 0.6, 0.35)
        _c(ctx, INK)
        ctx.fill()
    elif kind == "tra":
        # ấm đất nhỏ + hai chén
        ax = w * 0.08
        ctx.move_to(ax - 2.6, y)
        ctx.curve_to(ax - 3.6, y - 1.5, ax - 3.0, y - 4.0, ax, y - 4.2)
        ctx.curve_to(ax + 3.0, y - 4.0, ax + 3.6, y - 1.5, ax + 2.6, y)
        ctx.close_path()
        _fs(ctx, _grad(ax - 3, ax + 3, CLAY, (0.32, 0.23, 0.15)), 0.35)
        ctx.move_to(ax + 3.0, y - 2.8)
        ctx.line_to(ax + 5.0, y - 4.2)
        ctx.set_line_width(0.7)
        _c(ctx, CLAY)
        ctx.stroke()
        _ell(ctx, ax, y - 4.4, 1.1, 0.5)
        _fs(ctx, (0.40, 0.30, 0.20), 0.3)
        for cx in (-w * 0.18, -w * 0.08):
            _path(ctx, [(cx - 1.3, y - 1.6), (cx + 1.3, y - 1.6), (cx + 0.8, y), (cx - 0.8, y)])
            _fs(ctx, GLAZE, 0.3)
    elif kind == "nen":
        cx = w * 0.22
        _path(ctx, [(cx - 0.8, y), (cx + 0.8, y), (cx + 0.8, y - 5.5), (cx - 0.8, y - 5.5)])
        _fs(ctx, (0.93, 0.86, 0.70), 0.3)
        if lit:
            fl = 1.0 + 0.12 * math.sin(TAU * ph * 2.0)
            ctx.move_to(cx - 0.55, y - 5.7)
            ctx.curve_to(cx - 0.6, y - 6.8, cx, y - 7.6 * fl, cx, y - 8.2 * fl)
            ctx.curve_to(cx + 0.2, y - 7.4, cx + 0.6, y - 6.8, cx + 0.55, y - 5.7)
            ctx.close_path()
            _c(ctx, (1.0, 0.78, 0.30), 0.95)
            ctx.fill()


# ---------------------------------------------------------------- chiếu
def _mat(ctx, w, muc, state, rolled=False, y=0.0, depth=14.0):
    hw = w / 2
    border = None if muc == "dan" else DYE_RED
    if rolled:
        L = w * 0.75
        _path(ctx, [(-L / 2, y), (L / 2, y), (L / 2, y - 7), (-L / 2, y - 7)])
        _fs(ctx, _grad(-L / 2, L / 2, SEDGE, SEDGE_D))
        _ell(ctx, L / 2, y - 3.5, 1.8, 3.5)
        _fs(ctx, SEDGE_D, 0.4)
        ctx.arc(L / 2, y - 3.5, 1.2, 0, TAU * 0.8)
        ctx.set_line_width(0.3)
        _c(ctx, OUTLINE, 0.7)
        ctx.stroke()
        for k in range(9):                               # sợi cói chạy dọc cuộn
            yy = y - 0.7 - k * 0.7
            ctx.move_to(-L / 2 + 0.4, yy)
            ctx.line_to(L / 2 - 0.4, yy)
            ctx.set_line_width(0.15)
            _c(ctx, SEDGE_D, 0.55)
            ctx.stroke()
        for xx in (-L * 0.3, L * 0.3):                   # dây buộc
            ctx.move_to(xx, y)
            ctx.line_to(xx, y - 7)
            ctx.set_line_width(0.6)
            _c(ctx, (0.45, 0.32, 0.20))
            ctx.stroke()
        if border is not None:
            _path(ctx, [(-L / 2, y - 0.2), (L / 2, y - 0.2), (L / 2, y - 1.1), (-L / 2, y - 1.1)])
            _c(ctx, border, 0.85)
            ctx.fill()
        return
    ins = depth * 0.35
    pts = [(-hw, y), (hw, y), (hw - ins, y - depth), (-hw + ins, y - depth)]
    if state == "broken":
        pts = [(-hw, y), (hw - 6, y), (hw - 3, y - 2.5), (hw, y - 3.5), (hw - ins, y - depth), (-hw + ins, y - depth)]
    _path(ctx, pts)
    g = cairo.LinearGradient(0, y - depth, 0, y)
    g.add_color_stop_rgb(0, *[c * 0.92 for c in SEDGE])
    g.add_color_stop_rgb(1, *SEDGE)
    _fs(ctx, g, 0.45)
    ctx.save()
    _path(ctx, pts)
    ctx.clip()
    # sợi cói ngang (hàng dệt) — co dần theo chiều sâu
    n = 16
    for k in range(n):
        u = (k + 0.5) / n
        yy = y - depth * u
        ctx.move_to(-hw + ins * u, yy)
        ctx.line_to(hw - ins * u, yy)
        ctx.set_line_width(0.18)
        _c(ctx, SEDGE_D, 0.5)
        ctx.stroke()
    # sợi dọc (gai) hội tụ nhẹ
    for k in range(-6, 7):
        x = k * hw / 6.5
        ctx.move_to(x, y)
        ctx.line_to(x * (1 - ins / hw), y - depth)
        ctx.set_line_width(0.12)
        _c(ctx, SEDGE_D, 0.35)
        ctx.stroke()
    if border is not None:                               # viền cói đỏ (chiếu hoa), khá/quý
        for (a, b) in ((0.12, 0.2), (0.80, 0.88)):
            ya, yb = y - depth * a, y - depth * b
            _path(ctx, [(-hw + ins * a, ya), (hw - ins * a, ya), (hw - ins * b, yb), (-hw + ins * b, yb)])
            _c(ctx, border, 0.75)
            ctx.fill()
        if muc == "quy":                                 # hoa văn trám ở giữa (hình học, không chữ)
            for k in range(-3, 4):
                cx, cy = k * hw * 0.18, y - depth * 0.5
                _path(ctx, [(cx - 1.4, cy), (cx, cy - 1.6), (cx + 1.4, cy), (cx, cy + 1.6)])
                _c(ctx, border, 0.6)
                ctx.fill()
    # nắng trái
    _path(ctx, [(-hw, y), (-hw * 0.2, y), (-hw * 0.25 + ins, y - depth), (-hw + ins, y - depth)])
    _c(ctx, LIGHT, 0.12)
    ctx.fill()
    ctx.restore()
    # mép chiếu dày (viền gấp)
    ctx.move_to(-hw, y)
    ctx.line_to(hw if state != "broken" else hw - 6, y)
    ctx.set_line_width(1.0)
    _c(ctx, SEDGE_D)
    ctx.stroke()


# ---------------------------------------------------------------- vẽ chính
def draw(ctx, kit=None, anim="idle", ph=0.0, state="normal", form="an_thu", muc="kha", thoi_ky="trung",
         do_tren=None, chieu=False):
    ph = ph % 1.0
    muc = muc if muc in PALETTE else "kha"
    thoi_ky = thoi_ky if thoi_ky in ("co", "trung", "muon") else "trung"
    wood, dark, light, trim = PALETTE[muc]
    ctx.save()
    tilt = 0.0
    if anim in ("walk", "run"):                          # bị kéo lê: nghiêng nhẹ về phía kéo
        tilt = (0.025 if anim == "walk" else 0.045) * (1 + math.sin(TAU * ph)) * 0.5
    elif anim == "attack":                               # đặt mạnh: nảy một chút
        ctx.translate(0, -1.6 * max(0.0, math.sin(TAU * ph)) ** 2)

    if form in ("chieu", "chieu_cuon"):
        w = 100.0 if form == "chieu" else 70.0
        _shadow(ctx, w * 0.7, 3.0)
        _mat(ctx, w, muc, state, rolled=(form == "chieu_cuon"))
        ctx.restore()
        return

    if form not in DIMS:
        form = "an_thu"
    w, h, thick, depth = DIMS[form]
    if thoi_ky == "co" and form in ("ban", "ghe"):
        h *= 0.6                                         # thời cổ: đồ ngồi bệt, thấp
    _shadow(ctx, w, depth + 4)
    if tilt:
        ctx.translate(-w / 2, 0)
        ctx.rotate(-tilt)
        ctx.translate(w / 2, 0)
    broken = state == "broken"
    if broken:                                           # gãy chân phải trước: mặt nghiêng về phải
        ctx.translate(w / 2, 0)
        ctx.rotate(0.06 if form != "sap" else 0.03)
        ctx.translate(-w / 2, 0)
    top = -h
    legw = {"an_thu": 3.0, "sap": 5.0, "ban": 3.0, "ghe": 2.8}[form]
    if thoi_ky == "co":
        legw *= 1.4
    hw = w / 2
    # chân sau (lùi sâu, tối hơn, nhìn thấy giữa hai chân trước)
    for x, side in ((-hw + legw * 1.1 + depth * 0.45, -1), (hw - legw * 1.1 - depth * 0.45, 1)):
        _leg(ctx, x, top - depth * 0.5, h - thick + depth * 0.5 - 0.6, legw * 0.85, thoi_ky,
             tuple(c * 0.72 for c in wood), dark, side)
    if form == "sap":                                    # sập: thêm chân giữa phía sau
        _leg(ctx, 0, top - depth * 0.5, h - thick + depth * 0.5 - 0.6, legw * 0.85, thoi_ky,
             tuple(c * 0.72 for c in wood), dark, 1)
    # thanh giằng chân (ghế, bàn cao, sập)
    if form in ("ghe", "ban") and thoi_ky != "co":
        yb = top + h * 0.72
        _path(ctx, [(-hw + legw, yb), (hw - legw, yb), (hw - legw, yb + 1.0), (-hw + legw, yb + 1.0)])
        _fs(ctx, dark, 0.4)
    # chân trước
    xl, xr = -hw + legw * 1.1, hw - legw * 1.1
    for x, side in ((xl, -1), (xr, 1)):
        hh = h - thick
        if broken and side == 1:
            hh *= 0.62
        _leg(ctx, x, top + thick, hh, legw, thoi_ky, wood, dark, side)
    if broken:                                           # khúc chân gãy nằm dưới sàn
        _path(ctx, [(xr + 3, -0.2), (xr + 3 + (h - thick) * 0.36, -0.2), (xr + 3 + (h - thick) * 0.36, -2.2),
                    (xr + 3, -2.2)])
        _fs(ctx, wood)
        for k in range(3):
            ctx.move_to(xr - legw * 0.5 + k * legw * 0.5, top + thick + (h - thick) * 0.62)
            ctx.line_to(xr - legw * 0.3 + k * legw * 0.5, top + thick + (h - thick) * 0.62 + 1.2)
            ctx.set_line_width(0.3)
            _c(ctx, OUTLINE)
            ctx.stroke()
    if form == "sap":
        _leg(ctx, 0, top + thick, h - thick, legw, thoi_ky, wood, dark, 1)
    # yếm dưới mặt
    if form != "ghe":
        ah = 3.6 if form == "sap" else 2.6
        _apron(ctx, xl + legw * 0.5, xr - legw * 0.5, top + thick, ah, muc, wood, dark, trim, thoi_ky)
    # mặt
    _top(ctx, w, top, thick, depth, wood, dark, light, trim, muc)
    if form == "sap" and chieu:                          # chiếu trải trên sập
        ctx.save()
        ctx.translate(0, top - 0.2)
        ctx.scale(0.94, 1.0)
        _mat(ctx, w, muc if muc != "dan" else "kha", "normal", depth=depth - 0.6)
        ctx.restore()
    if do_tren and form != "ghe":
        ctx.save()
        ctx.translate(0, top - depth * 0.45)
        _items(ctx, do_tren, 0.0, w * (0.6 if form == "sap" else 1.0), ph)
        ctx.restore()
    # viền sáng cạnh trái
    ctx.move_to(-hw - 0.6, top)
    ctx.line_to(-hw - 0.6, top + thick)
    ctx.set_line_width(0.5)
    _c(ctx, LIGHT, 0.5)
    ctx.stroke()
    ctx.restore()
