# -*- coding: utf-8 -*-
"""MAP_P48 — bản đồ khái quát vùng Bắc Hà và dải năm 1785–1788 cho phim P48 (mã tạm, chờ mã chính thức).

Sơ đồ ước lệ: KHÔNG ranh giới hiện đại, KHÔNG tuyến di chuyển, đội hình hay lịch hành động (historical_limits
P48). Bờ biển và sông vẽ giản lược theo địa hình ngày nay (dùng lại nét của MAP_P13); sông không ghi tên vì
kịch bản P48 không nêu. Chỉ ghi các tên có trong lời dẫn/beats P48-S01: Bắc Hà, Thăng Long, Rạch Gầm –
Xoài Mút; các năm 1785, 1786, 1787, 1788 là thẻ năm (1786, 1787 không gắn sự kiện vì tập này không kể).
  "bac_ha" (P48-S01): thẻ 1785, 1786, 1787, 1788; bản đồ vùng Bắc Hà khái quát.

Dùng:
  m = engine.assets.load("maps", "MAP_P48")
  m.draw(ctx, W, H, t, preset="bac_ha", a=1.0, progress=p)
  hud.tactical_map(ctx, W, H, m.spec("bac_ha"), t, a)
Nguồn: vẽ hoàn toàn bằng code trong repo, không dùng ảnh hay dữ liệu bản đồ có bản quyền.
"""
import math

import cairo

META = {"id": "MAP_P48", "ten": "Bản đồ khái quát Bắc Hà và dải năm 1785–1788 cho P48 (mã tạm)", "kind": "map",
        "provisional": True, "presets": ["bac_ha"], "scene_presets": {"P48-S01": "bac_ha"},
        "camera_hint": "đẩy nhẹ (≤1,1) quanh tâm khung; cột thẻ năm nằm trong 76–95% bề ngang"}
DEFAULT = "bac_ha"
NOTE = "Sơ đồ ước lệ, không theo tỉ lệ – bờ biển vẽ theo địa hình ngày nay, không ranh giới"
SEA = (0.56, 0.68, 0.70)
LAND = (0.80, 0.78, 0.58)
LAND_EDGE = (0.36, 0.30, 0.18)
RIVER = (0.45, 0.62, 0.70)

# ---------------------------------------------------------------- phép chiếu khái quát (khung 16:9)
LON0, LON1, LAT0, LAT1 = 102.55, 109.23, 19.5, 23.0


def _p(lon, lat):
    return ((lon - LON0) / (LON1 - LON0), (LAT1 - lat) / (LAT1 - LAT0))


_COAST = [(100.0, 16.5), (107.6, 16.5), (107.2, 16.9), (106.6, 17.5), (106.4, 18.0), (105.75, 18.8),
          (105.8, 19.3), (105.9, 19.8), (106.15, 20.0), (106.6, 20.4), (106.8, 20.75), (107.1, 20.95),
          (107.6, 21.25), (108.0, 21.5), (108.35, 21.6), (108.7, 21.6), (109.1, 21.45), (109.7, 21.0),
          (109.9, 20.4), (110.2, 20.25), (110.5, 20.6), (110.4, 21.2), (111.0, 21.5), (112.0, 21.8),
          (113.0, 22.1), (113.5, 22.2), (113.6, 22.5), (114.2, 22.3), (114.9, 22.6), (115.5, 22.7),
          (115.5, 24.5), (100.0, 24.5)]
_HAINAN = [(108.6, 19.1), (108.7, 18.5), (109.5, 18.2), (110.1, 18.4), (110.5, 18.8), (111.0, 19.6),
           (110.7, 20.1), (110.2, 20.05), (109.6, 20.0), (109.2, 19.8), (108.7, 19.4)]
_HONG = [(103.4, 22.8), (104.4, 22.1), (105.2, 21.4), (105.85, 21.03), (106.2, 20.6), (106.55, 20.28)]
_COL = 0.865                                             # cột thẻ năm bên phải

SPECS = {
    "bac_ha": {
        "title": "Bắc Hà – sơ đồ khái quát",
        "note": NOTE,
        "sea": [[(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]],
        "land": [[_p(*q) for q in _COAST], [_p(*q) for q in _HAINAN]],
        "mountains": [_p(103.2, 22.3), _p(104.0, 22.55), _p(103.4, 21.0), _p(104.6, 20.25), _p(106.4, 22.4),
                      _p(107.5, 22.55), _p(104.0, 21.6)],
        "rivers": [{"path": [_p(*q) for q in _HONG], "w": 0.011, "name": "hong"}],
        "waves": [(0.62, 0.70), (0.68, 0.80), (0.56, 0.86), (0.74, 0.62)],
        "items": [
            {"kind": "label", "text": "Bắc Hà", "sub": "vùng, khái quát", "at": _p(104.75, 21.95), "size": 0.056},
            {"kind": "dot", "at": _p(105.85, 21.03)},
            {"kind": "label", "text": "Thăng Long", "at": _p(106.55, 21.12), "size": 0.036},
            {"kind": "label", "text": "Biển", "at": _p(107.35, 20.1), "size": 0.040, "bold": False,
             "italic": True},
            {"kind": "card", "text": "1785", "style": "year", "sub": "Rạch Gầm – Xoài Mút", "at": (_COL, 0.255),
             "size": 0.046, "w": 0.21, "dim": True},
            {"kind": "card", "text": "1786", "style": "year", "at": (_COL, 0.385), "size": 0.046, "w": 0.21},
            {"kind": "card", "text": "1787", "style": "year", "at": (_COL, 0.495), "size": 0.046, "w": 0.21},
            {"kind": "card", "text": "1788", "style": "year", "sub": "Bắc Hà · Thăng Long", "at": (_COL, 0.625),
             "size": 0.052, "w": 0.21, "hl": True},
        ],
    },
}

FONT = "DejaVu Serif"
FONT_S = "DejaVu Sans"
INK = (0.24, 0.15, 0.07)
RED = (0.55, 0.13, 0.06)
GOLD = (0.88, 0.62, 0.14)
HALO = (0.95, 0.90, 0.76)
CARD = (0.97, 0.93, 0.82)


# ---------------------------------------------------------------- tiện ích chung
def _smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def _win(p, a, b):
    """độ hiện 0..1 của một bước trong cửa sổ tiến độ [a, b]."""
    if b <= a:
        return 1.0 if p >= a else 0.0
    return _smooth((p - a) / (b - a))


def _rrect(ctx, x, y, w, h, r):
    r = max(0.0, min(r, w / 2.0, h / 2.0))
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


def _font(ctx, font, size, bold=False, italic=False):
    ctx.select_font_face(font, cairo.FONT_SLANT_ITALIC if italic else cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)


def _tw(ctx, txt, font, size, bold=False, italic=False):
    _font(ctx, font, size, bold, italic)
    return ctx.text_extents(txt).x_advance


def _text(ctx, txt, x, y, size, rgb, a, font=FONT, bold=False, italic=False, halo=True, anchor="center"):
    """chữ mực có quầng giấy; (x, y) là đường chân chữ (px)."""
    if a <= 0.01 or not txt:
        return 0.0
    _font(ctx, font, size, bold, italic)
    w = ctx.text_extents(txt).x_advance
    x0 = x - w / 2 if anchor == "center" else (x - w if anchor == "right" else x)
    if halo:
        ctx.new_path()
        ctx.move_to(x0, y)
        ctx.text_path(txt)
        ctx.set_source_rgba(HALO[0], HALO[1], HALO[2], 0.85 * a)
        ctx.set_line_width(size * 0.22)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()
    ctx.new_path()
    ctx.move_to(x0, y)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.show_text(txt)
    ctx.new_path()
    return w


_PAPER = {}


def _paper(W, H):
    """nền giấy cũ (gradient tròn) dựng một lần cho mỗi cỡ khung, giữ trong bộ nhớ."""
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


def _title_note(ctx, W, H, s, p):
    """tựa (trên) và chú thích "ước lệ" (dải giấy dưới). Chuỗi rỗng thì bỏ qua (renderer tự vẽ)."""
    if s.get("title"):
        _text(ctx, s["title"], W * 0.5, H * 0.09, H * 0.05, INK, _win(p, 0.0, 0.07), bold=True)
    note = s.get("note")
    k = _win(p, 0.03, 0.12)
    if note and k > 0.01:
        fs = H * 0.028
        w = _tw(ctx, note, FONT_S, fs) + H * 0.04
        h = H * 0.046
        ctx.new_path()
        _rrect(ctx, (W - w) / 2, H * 0.952 - h * 0.74, w, h, h * 0.3)
        ctx.set_source_rgba(0.95, 0.90, 0.76, 0.80 * k)
        ctx.fill()
        _text(ctx, note, W * 0.5, H * 0.952, fs, (0.30, 0.22, 0.12), k, font=FONT_S, halo=False)


def _frame(ctx, W, H):
    ctx.new_path()
    ctx.rectangle(H * 0.02, H * 0.02, W - H * 0.04, H - H * 0.04)
    ctx.set_source_rgb(0.35, 0.22, 0.10)
    ctx.set_line_width(H * 0.006)
    ctx.stroke()


# ---------------------------------------------------------------- thẻ chữ
# kiểu thẻ: (phông, đậm, nghiêng, cỡ chữ × H)
STYLE = {
    "name": (FONT, True, False, 0.058),      # tên đất / tên người
    "year": (FONT, True, False, 0.070),      # mốc năm (mực đỏ nâu)
    "phrase": (FONT, False, True, 0.044),    # câu chữ không khung, gạch dưới
    "chip": (FONT_S, True, False, 0.034),    # nhãn tròn nhỏ
    "tag": (FONT_S, False, False, 0.030),    # ghi chú khung nét đứt
    "empty": (FONT, True, False, 0.040),     # khung trống (chỉ có nhãn trên)
}
SUB = 0.031


def _card_layout(ctx, W, H, c):
    st = c.get("style", "name")
    font, bold, italic, size = STYLE[st]
    fs = H * c.get("size", size)
    ss = H * c.get("sub_size", SUB)
    main = str(c.get("text", "")).split("\n") if c.get("text") else []
    sub = str(c["sub"]).split("\n") if c.get("sub") else []
    maxw = W * c.get("maxw", 0.86)
    for _ in range(12):                                 # thu chữ cho vừa bề ngang cho phép
        mw = max([_tw(ctx, ln, font, fs, bold, italic) for ln in main] or [0.0])
        sw = max([_tw(ctx, ln, FONT_S, ss) for ln in sub] or [0.0])
        pad = fs * 0.55
        if max(mw, sw) + 2 * pad <= maxw:
            break
        fs *= 0.93
        ss *= 0.93
    pad_x, pad_y = fs * 0.55, fs * 0.30
    w = max(mw, sw) + 2 * pad_x
    h = len(main) * fs * 1.18 + len(sub) * ss * 1.30 + 2 * pad_y + (fs * 0.08 if sub and main else 0.0)
    if st == "empty" and c.get("box"):
        w, h = c["box"][0] * W, c["box"][1] * H
    if c.get("w"):
        w = max(w, c["w"] * W)
    return {"st": st, "font": font, "bold": bold, "italic": italic, "fs": fs, "ss": ss,
            "main": main, "sub": sub, "w": w, "h": h, "pad_y": pad_y}


def _card_draw(ctx, W, H, c, L, cx, cy, k, khl, t):
    """vẽ một thẻ tâm (cx, cy) px; k = độ hiện, khl = độ nhấn (viền vàng nhịp nhẹ theo t)."""
    if k <= 0.01:
        return
    st = L["st"]
    dim = c.get("dim", False)
    al = k * c.get("alpha", 0.62 if dim else 1.0)
    w, h = L["w"], L["h"]
    x, y = cx - w / 2, cy - h / 2 + (1 - k) * H * 0.02
    r = h / 2 if st == "chip" else H * 0.012
    dashed = dim or st in ("tag", "empty")
    if st != "phrase":
        ctx.new_path()
        _rrect(ctx, x + H * 0.005, y + H * 0.006, w, h, r)    # bóng giấy
        ctx.set_source_rgba(0.20, 0.12, 0.05, 0.16 * al)
        ctx.fill()
        ctx.new_path()
        _rrect(ctx, x, y, w, h, r)
        fill = CARD if st != "tag" else (0.95, 0.90, 0.78)
        ctx.set_source_rgba(fill[0], fill[1], fill[2], (0.80 if st in ("tag", "empty") else 0.94) * al)
        ctx.fill_preserve()
        if dashed:
            ctx.set_dash([H * 0.010, H * 0.007])
        ctx.set_source_rgba(INK[0], INK[1], INK[2], 0.75 * al)
        ctx.set_line_width(max(1.0, H * 0.0028))
        ctx.stroke()
        ctx.set_dash([])
    if khl > 0.01:                                       # nhấn: viền vàng nhịp sáng nhẹ
        pulse = 0.65 + 0.35 * math.sin(t * 2.4)
        ctx.new_path()
        e = H * 0.008
        _rrect(ctx, x - e, y - e, w + 2 * e, h + 2 * e, r + e)
        ctx.set_source_rgba(GOLD[0], GOLD[1], GOLD[2], 0.85 * khl * pulse * al)
        ctx.set_line_width(H * 0.007)
        ctx.stroke()
    col = RED if (st == "year" or c.get("color") == "red") else INK
    if dim:
        col = (0.36, 0.28, 0.20)
    fs, ss = L["fs"], L["ss"]
    by = y + L["pad_y"] + fs * 0.86
    for ln in L["main"]:
        _text(ctx, ln, cx, by, fs, col, al, font=L["font"], bold=L["bold"], italic=L["italic"],
              halo=(st == "phrase"))
        if st == "phrase":                               # gạch dưới mềm như nét bút
            tw = _tw(ctx, ln, L["font"], fs, L["bold"], L["italic"])
            ctx.new_path()
            ctx.move_to(cx - tw / 2, by + fs * 0.22)
            ctx.curve_to(cx - tw / 6, by + fs * 0.34, cx + tw / 6, by + fs * 0.10, cx + tw / 2, by + fs * 0.24)
            ctx.set_source_rgba(RED[0], RED[1], RED[2], 0.65 * al)
            ctx.set_line_width(max(1.0, H * 0.003))
            ctx.stroke()
        by += fs * 1.18
    if L["sub"]:
        by += (fs * 0.08 if L["main"] else 0.0) - fs * 0.86 + ss * 0.95
        for ln in L["sub"]:
            _text(ctx, ln, cx, by, ss, (0.30, 0.22, 0.12), al, font=FONT_S, halo=(st == "phrase"))
            by += ss * 1.30


def _brace(ctx, x, y0, y1, d, side=1):
    """ngoặc nhọn "}" đứng (side=1) hoặc "{" (side=-1) từ y0 tới y1 tại x."""
    ym = (y0 + y1) / 2
    q = d * side
    c = min(abs(d), (y1 - y0) / 4)
    ctx.move_to(x, y0)
    ctx.curve_to(x + q * 0.5, y0, x + q * 0.5, y0, x + q * 0.5, y0 + c)
    ctx.line_to(x + q * 0.5, ym - c)
    ctx.curve_to(x + q * 0.5, ym, x + q * 0.5, ym, x + q, ym)
    ctx.curve_to(x + q * 0.5, ym, x + q * 0.5, ym, x + q * 0.5, ym + c)
    ctx.line_to(x + q * 0.5, y1 - c)
    ctx.curve_to(x + q * 0.5, y1, x + q * 0.5, y1, x, y1)


def _arrowhead(ctx, x, y, ang, size):
    ctx.move_to(x, y)
    ctx.line_to(x - size * math.cos(ang - 0.45), y - size * math.sin(ang - 0.45))
    ctx.move_to(x, y)
    ctx.line_to(x - size * math.cos(ang + 0.45), y - size * math.sin(ang + 0.45))


# ---------------------------------------------------------------- spec cho hud.tactical_map
def spec(name=None):
    """Spec cho hud.tactical_map (land, mountains, rivers, marks, labels, title). hud không tô biển."""
    s = SPECS.get(name or DEFAULT, SPECS[DEFAULT])
    labels = [{"text": it["text"], "at": it["at"], "size": it.get("size", 0.03)}
              for it in s["items"] if it.get("kind") == "label"]
    return {"title": s["title"], "land": [list(p) for p in s["land"]], "mountains": list(s["mountains"]),
            "rivers": [{"path": list(r["path"]), "w": r["w"]} for r in s["rivers"]], "marks": [],
            "labels": labels + [{"text": s["note"], "at": (0.5, 0.955), "size": 0.022}]}


# ---------------------------------------------------------------- vẽ trọn khung
def _path(ctx, pts, W, H, close=True):
    ctx.move_to(pts[0][0] * W, pts[0][1] * H)
    for x, y in pts[1:]:
        ctx.line_to(x * W, y * H)
    if close:
        ctx.close_path()


def _partial(pts, k):
    """phần đầu của đường gấp khúc theo tỉ lệ độ dài k (để sông "vẽ dần")."""
    if k >= 0.999:
        return list(pts)
    seg = [math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)]
    goal = sum(seg) * max(0.0, k)
    out = [pts[0]]
    for i, d in enumerate(seg):
        if goal <= d:
            u = goal / d if d > 0 else 0.0
            out.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * u, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * u))
            return out
        goal -= d
        out.append(pts[i + 1])
    return out


def _river(ctx, W, H, pts, w, k):
    pts = _partial(pts, k)
    if len(pts) < 2:
        return
    ctx.new_path()
    _path(ctx, pts, W, H, close=False)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(w * H + H * 0.005)
    ctx.set_source_rgb(0.30, 0.36, 0.38)
    ctx.stroke_preserve()
    ctx.set_line_width(w * H)
    ctx.set_source_rgb(*RIVER)
    ctx.stroke()


def draw(ctx, W, H, t=0.0, preset=DEFAULT, a=1.0, progress=1.0, **_kw):
    """Vẽ trọn khung. progress 0→1: tựa → biển, đất → sông → núi → nhãn, thẻ lần lượt → nhấn.
    t (giây) chỉ cho nhịp sáng của phần nhấn. Khung hẹp hơn 3:2 thì đặt bản đồ 16:9 vào giữa."""
    p = 1.0 if progress is None else max(0.0, min(1.0, float(progress)))
    if W / float(H) < 1.5:
        bh = W * 9.0 / 16.0
        ctx.save()
        ctx.push_group()
        ctx.set_source_rgb(0.80, 0.70, 0.50)
        ctx.paint()
        ctx.translate(0, (H - bh) / 2.0)
        ctx.rectangle(0, 0, W, bh)
        ctx.clip()
        _draw(ctx, W, bh, t, preset, p)
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(a)
        ctx.restore()
        return
    ctx.save()
    if a < 0.999:
        ctx.push_group()
    _draw(ctx, W, H, t, preset, p)
    if a < 0.999:
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(a)
    ctx.restore()


def _draw(ctx, W, H, t, preset, p):
    s = SPECS.get(preset, SPECS[DEFAULT])
    W, H = float(W), float(H)
    ctx.save()
    ctx.rectangle(0, 0, W, H)
    ctx.clip()
    ctx.set_source_surface(_paper(W, H), 0, 0)
    ctx.paint()
    kb = _win(p, 0.03, 0.18)                             # biển + đất
    if kb > 0.01:
        for poly in s["sea"]:
            ctx.new_path()
            _path(ctx, poly, W, H)
            ctx.set_source_rgba(SEA[0], SEA[1], SEA[2], 0.55 * kb)
            ctx.fill()
        ctx.new_path()                                   # sóng nét mảnh ngoài khơi
        for x, y in s.get("waves", []):
            x, y = x * W, y * H
            ctx.move_to(x, y)
            ctx.curve_to(x + H * 0.015, y - H * 0.01, x + H * 0.03, y - H * 0.01, x + H * 0.045, y)
            ctx.curve_to(x + H * 0.06, y + H * 0.01, x + H * 0.075, y + H * 0.01, x + H * 0.09, y)
        ctx.set_source_rgba(0.30, 0.40, 0.44, 0.45 * kb)
        ctx.set_line_width(max(1.0, H * 0.0022))
        ctx.stroke()
        for poly in s["land"]:
            ctx.new_path()
            _path(ctx, poly, W, H)
            ctx.set_source_rgba(LAND[0], LAND[1], LAND[2], 0.92 * kb)
            ctx.fill_preserve()
            ctx.set_source_rgba(0.55, 0.62, 0.40, 0.35 * kb)
            ctx.fill_preserve()
            ctx.set_source_rgba(LAND_EDGE[0], LAND_EDGE[1], LAND_EDGE[2], kb)
            ctx.set_line_width(H * 0.003)
            ctx.set_line_join(cairo.LINE_JOIN_ROUND)
            ctx.stroke()
    items = s["items"]
    n = len(items)
    span = (0.86 - 0.30) / max(1, n)
    wins = [tuple(it["win"]) if it.get("win") else (0.30 + i * span, 0.30 + i * span + max(0.05, span * 0.8))
            for i, it in enumerate(items)]
    ks = [_win(p, w0, w1) for w0, w1 in wins]
    khl = _win(p, 0.86, 0.97)
    pulse = 0.65 + 0.35 * math.sin(t * 2.4)
    for it, k in zip(items, ks):                         # vùng tô mềm (không viền, không ranh giới)
        if it["kind"] == "wash" and k > 0.01:
            x, y = it["at"][0] * W, it["at"][1] * H
            rx, ry = it["r"][0] * W, it["r"][1] * H
            col = it.get("color", RED)
            al = it.get("alpha", 0.2) * k * (1.0 + (0.5 * khl * pulse if it.get("hl") else 0.0))
            ctx.save()
            ctx.translate(x, y)
            ctx.scale(1.0, ry / rx)
            g = cairo.RadialGradient(0, 0, 0, 0, 0, rx)
            g.add_color_stop_rgba(0, col[0], col[1], col[2], al)
            g.add_color_stop_rgba(0.65, col[0], col[1], col[2], al * 0.6)
            g.add_color_stop_rgba(1, col[0], col[1], col[2], 0.0)
            ctx.new_path()
            ctx.arc(0, 0, rx, 0, math.tau)
            ctx.set_source(g)
            ctx.fill()
            ctx.restore()
    kr = _win(p, 0.14, 0.32)                             # sông vẽ dần
    for r in s["rivers"]:
        if kr > 0.01:
            _river(ctx, W, H, r["path"], r["w"], kr)
    for it, k in zip(items, ks):                         # sông được nhấn: quầng vàng nhịp nhẹ
        if it["kind"] == "glow" and k > 0.01:
            r = next(rv for rv in s["rivers"] if rv.get("name") == it["river"])
            ctx.new_path()
            _path(ctx, r["path"], W, H, close=False)
            ctx.set_line_join(cairo.LINE_JOIN_ROUND)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.set_line_width(r["w"] * H + H * 0.022)
            hv = khl * pulse if it.get("hl") else 0.0
            ctx.set_source_rgba(GOLD[0], GOLD[1], GOLD[2], (0.30 + 0.35 * hv) * k)
            ctx.stroke()
            _river(ctx, W, H, r["path"], r["w"], 1.0)
    km = _win(p, 0.18, 0.32)
    if km > 0.01:
        ctx.new_path()
        for mx, my in s["mountains"]:
            x, y = mx * W, my * H
            ctx.move_to(x - H * 0.025, y)
            ctx.line_to(x, y - H * 0.04)
            ctx.line_to(x + H * 0.025, y)
        ctx.set_source_rgba(0.35, 0.28, 0.18, 0.8 * km)
        ctx.set_line_width(H * 0.004)
        ctx.stroke()
    for it, k in zip(items, ks):
        if k <= 0.01:
            continue
        kind = it["kind"]
        if kind == "leader":
            ctx.new_path()
            ctx.move_to(it["from"][0] * W, it["from"][1] * H)
            ctx.line_to(it["to"][0] * W, it["to"][1] * H)
            ctx.set_source_rgba(INK[0], INK[1], INK[2], 0.7 * k)
            ctx.set_line_width(max(1.0, H * 0.0025))
            ctx.stroke()
        elif kind == "dot":
            ctx.new_path()
            ctx.arc(it["at"][0] * W, it["at"][1] * H, H * 0.010, 0, math.tau)
            ctx.set_source_rgba(0.45, 0.10, 0.05, k)
            ctx.fill_preserve()
            ctx.set_source_rgba(0.95, 0.90, 0.76, k)
            ctx.set_line_width(max(1.0, H * 0.0025))
            ctx.stroke()
        elif kind == "label":
            al = k * it.get("alpha", 1.0)
            x, y = it["at"][0] * W, it["at"][1] * H
            fs = H * it.get("size", 0.032)
            col = RED if it.get("color") == "red" else INK
            _text(ctx, it["text"], x, y, fs, col, al, bold=it.get("bold", True), italic=it.get("italic", False))
            if it.get("sub"):
                _text(ctx, it["sub"], x, y + fs * 0.95, H * 0.026, (0.30, 0.22, 0.12), al, font=FONT_S)
    for it, k in zip(items, ks):                         # thẻ chữ vẽ sau cùng, nằm trên bản đồ
        if it["kind"] == "card" and k > 0.01:
            L = _card_layout(ctx, W, H, it)
            _card_draw(ctx, W, H, it, L, it["at"][0] * W, it["at"][1] * H, k, khl if it.get("hl") else 0.0, t)
    _title_note(ctx, W, H, s, p)
    _frame(ctx, W, H)
    ctx.restore()
