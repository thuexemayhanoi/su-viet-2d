# -*- coding: utf-8 -*-
"""MAP_P44 — thẻ chữ và hai dòng niên biểu cho phim P44 (mã tạm, chờ mã chính thức trong Excel).

Kịch bản P44 ghi rõ "không bản đồ" (S06) và "không bản đồ chiến trường" (S11): tài sản này KHÔNG vẽ địa
hình, vị trí, đường tới hay lực lượng. Theo historical_limits P44: Mã Yên thuộc trận Chi Lăng (không đếm
là trận mới); Liễu Thăng tử trận gắn với Chi Lăng – Mã Yên; Lương Minh thuộc chặng Cần Trạm về sau;
Lê Hoa là mạch song song (gắn với Mộc Thạnh), giữ nhãn "nhìn trước".
  "chi_lang_ma_yen" (P44-S06): thẻ kết quả Chi Lăng, thẻ Mã Yên cùng sự kiện nối bằng ngoặc chữ, chữ
                               Liễu Thăng tử trận, nhãn không đếm trận mới, tên Lương Minh để chặng sau.
  "hai_dong" (P44-S11): hai dòng niên biểu bằng chữ (mạch Liễu Thăng / mạch Mộc Thạnh), ô Lê Hoa song
                        song nhìn trước, Cần Trạm – Phố Cát và Xương Giang chưa kể, dấu quay lại, chữ 1427.

Dùng:
  m = engine.assets.load("maps", "MAP_P44")
  m.draw(ctx, W, H, t, preset="hai_dong", a=1.0, progress=p)
Nguồn: vẽ hoàn toàn bằng code trong repo (cairo + stdlib), không dùng ảnh hay dữ liệu bản đồ.
"""
import math

import cairo

META = {"id": "MAP_P44", "ten": "Thẻ Chi Lăng – Mã Yên và hai dòng niên biểu 1427 cho P44 (mã tạm)",
        "kind": "map", "provisional": True, "presets": ["chi_lang_ma_yen", "hai_dong"],
        "scene_presets": {"P44-S06": "chi_lang_ma_yen", "P44-S11": "hai_dong"},
        "no_geography": True, "camera_hint": "tĩnh hoặc đẩy rất nhẹ (≤1,05); thẻ nằm trong 6–94% bề ngang"}
DEFAULT = "chi_lang_ma_yen"
NOTE = "Sơ đồ ước lệ, không theo tỉ lệ – thẻ chữ, không chỉ vị trí"

SPECS = {
    "chi_lang_ma_yen": {
        "title": "Chi Lăng – Mã Yên · năm 1427",
        "note": NOTE,
        "motif": ["hills"],
        "cards": [
            {"text": "Chi Lăng", "sub": "thắng lợi – đầu chặng viện binh", "at": (0.27, 0.30), "w": 0.34},
            {"text": "Mã Yên", "sub": "thuộc cùng sự kiện Chi Lăng", "at": (0.27, 0.52), "w": 0.34},
            {"text": "Liễu Thăng tử trận", "sub": "gắn với Chi Lăng – Mã Yên", "at": (0.70, 0.41), "size": 0.050,
             "hl": True},
            {"text": "Mã Yên không được tính là một trận mới", "style": "tag", "at": (0.5, 0.70)},
            {"text": "Lương Minh – thuộc chặng Cần Trạm (kể sau)", "style": "chip", "at": (0.5, 0.81),
             "dim": True, "alpha": 0.85},
        ],
        "links": [
            {"type": "brace", "cards": [0, 1], "after": 1},
        ],
    },
    "hai_dong": {
        "title": "Hai dòng niên biểu – năm 1427",
        "note": NOTE,
        "motif": [],
        "cards": [
            {"text": "Mạch Liễu Thăng", "style": "chip", "at": (0.13, 0.33), "size": 0.033},
            {"text": "Chi Lăng –\nMã Yên", "sub": "đã kể", "at": (0.36, 0.33), "size": 0.040},
            {"text": "Cần Trạm –\nPhố Cát", "sub": "chưa kể – tập sau", "at": (0.61, 0.33), "size": 0.040,
             "dim": True, "alpha": 0.8},
            {"text": "Xương Giang", "sub": "chưa kể – tập sau", "at": (0.84, 0.33), "size": 0.040, "dim": True,
             "alpha": 0.8},
            {"text": "Mạch Mộc Thạnh", "style": "chip", "at": (0.13, 0.58), "size": 0.033},
            {"text": "Lê Hoa", "sub": "song song – nhìn trước kết quả", "at": (0.72, 0.58), "size": 0.046,
             "hl": True},
            {"text": "1427", "style": "year", "at": (0.12, 0.78), "size": 0.060},
            {"text": "Thứ tự kể chuyện không phải thứ tự xảy ra", "style": "tag", "at": (0.57, 0.78)},
        ],
        "links": [
            {"type": "rule", "from": (0.23, 0.33), "to": (0.95, 0.33), "after": 0, "head": True},
            {"type": "rule", "from": (0.23, 0.58), "to": (0.95, 0.58), "after": 4, "head": True, "dash": True},
            {"type": "return", "from_card": 5, "from_u": 0.12, "to": (0.487, 0.345), "after": 6,
             "p": (0.80, 0.88), "label": "tập sau quay lại mạch phía đông", "label_at": (0.33, 0.47)},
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


# ---------------------------------------------------------------- nền minh họa (mờ, không phải địa hình thật)
def _ridge(ctx, W, H, base, amp, seed, jag=False, step=0.02):
    """đường sống núi/đồi ngang khung (px), khép xuống đáy khung."""
    ctx.new_path()
    ctx.move_to(0, H)
    n = int(1.0 / step) + 1
    for i in range(n + 1):
        u = i / float(n)
        v = (math.sin(u * 6.1 + seed) * 0.55 + math.sin(u * 13.7 + seed * 2.3) * 0.30
             + math.sin(u * 29.3 + seed * 0.7) * (0.25 if jag else 0.08))
        if jag:
            v = abs(v) * 1.4 - 0.3
        ctx.line_to(u * W, (base - amp * v) * H)
    ctx.line_to(W, H)
    ctx.close_path()


def _m_hills(ctx, W, H, k, t):
    """đồi thấp ba lớp, sương nhẹ."""
    for i, (base, amp, al) in enumerate(((0.60, 0.06, 0.16), (0.70, 0.05, 0.22), (0.80, 0.04, 0.28))):
        _ridge(ctx, W, H, base, amp, 1.7 + i * 2.1)
        ctx.set_source_rgba(0.40 - 0.04 * i, 0.47 - 0.03 * i, 0.30, al * k)
        ctx.fill()
    g = cairo.LinearGradient(0, H * 0.55, 0, H * 0.72)      # dải sương
    g.add_color_stop_rgba(0, 0.95, 0.92, 0.82, 0.0)
    g.add_color_stop_rgba(0.5, 0.95, 0.92, 0.82, 0.30 * k)
    g.add_color_stop_rgba(1, 0.95, 0.92, 0.82, 0.0)
    ctx.rectangle(0, H * 0.55, W, H * 0.17)
    ctx.set_source(g)
    ctx.fill()


_MOTIFS = {"hills": _m_hills}


# ---------------------------------------------------------------- vẽ trọn khung
def _steps(n):
    """cửa sổ tiến độ cho từng thẻ theo thứ tự danh sách (sau tựa và nền)."""
    a0, a1 = 0.16, 0.84
    span = (a1 - a0) / max(1, n)
    return [(a0 + i * span, a0 + i * span + max(0.05, span * 0.8)) for i in range(n)]


def _pos(c, p, W, H, win):
    """tâm thẻ (px); thẻ có "from" trượt từ chỗ cũ sang "at" trong cửa sổ "move"."""
    x, y = c["at"]
    if c.get("from"):
        m0, m1 = c.get("move", (win[1], win[1] + 0.12))
        u = _win(p, m0, m1)
        x = c["from"][0] + (x - c["from"][0]) * u
        y = c["from"][1] + (y - c["from"][1]) * u
    return x * W, y * H


def _links(ctx, W, H, s, rects, ks, p, t):
    for ln in s.get("links", []):
        i = ln.get("after", 0)
        k = ks[i] if i < len(ks) else 1.0
        if "p" in ln:
            k = _win(p, ln["p"][0], ln["p"][1])
        if k <= 0.01:
            continue
        ty = ln["type"]
        ctx.new_path()
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        if ty == "brace":                                 # ngoặc chữ nối các thẻ cùng một sự kiện
            ids = ln["cards"]
            y0 = min(rects[j][1] for j in ids)
            y1 = max(rects[j][3] for j in ids)
            x = max(rects[j][2] for j in ids) + H * 0.02
            _brace(ctx, x, y0, y1, H * 0.05)
            ctx.set_source_rgba(INK[0], INK[1], INK[2], 0.8 * k)
            ctx.set_line_width(max(1.0, H * 0.004))
            ctx.stroke()
        elif ty == "rule":                                # đường kẻ (dòng niên biểu / vạch chia)
            (x0, y0), (x1, y1) = ln["from"], ln["to"]
            x1k = x0 + (x1 - x0) * k
            y1k = y0 + (y1 - y0) * k
            if ln.get("dash"):
                ctx.set_dash([H * 0.012, H * 0.009])
            ctx.move_to(x0 * W, y0 * H)
            ctx.line_to(x1k * W, y1k * H)
            if ln.get("head") and k > 0.98:
                _arrowhead(ctx, x1 * W, y1 * H, math.atan2((y1 - y0) * H, (x1 - x0) * W), H * 0.018)
            ctx.set_source_rgba(INK[0], INK[1], INK[2], ln.get("alpha", 0.7) * k)
            ctx.set_line_width(max(1.0, H * ln.get("lw", 0.0035)))
            ctx.stroke()
            ctx.set_dash([])
        elif ty == "return":                              # dấu quay lại niên biểu (nét đứt cong)
            j = ln["from_card"]
            x0 = rects[j][0] + (rects[j][2] - rects[j][0]) * ln.get("from_u", 0.5)
            y0 = rects[j][1] - H * 0.01
            x1, y1 = ln["to"][0] * W, ln["to"][1] * H
            ctx.set_dash([H * 0.010, H * 0.008])
            ctx.move_to(x0, y0)
            cxa, cya = x1, y1 + (y0 - y1) * 0.55
            ctx.curve_to(x1 + (x0 - x1) * 0.35, y0, cxa, cya, x1, y1)
            ctx.set_source_rgba(RED[0], RED[1], RED[2], 0.8 * k)
            ctx.set_line_width(max(1.0, H * 0.0035))
            ctx.stroke()
            ctx.set_dash([])
            ctx.new_path()
            _arrowhead(ctx, x1, y1, math.atan2(y1 - cya, x1 - cxa), H * 0.02)
            ctx.stroke()
            if ln.get("label"):
                lx, ly = ln.get("label_at", ((x0 + x1) / 2 / W, (y0 + y1) / 2 / H))
                _text(ctx, ln["label"], lx * W, ly * H, H * 0.031, RED, k, font=FONT_S, italic=True)


def draw(ctx, W, H, t=0.0, preset=DEFAULT, a=1.0, progress=1.0, **_kw):
    """Vẽ trọn khung. progress 0→1: tựa → nền → từng thẻ → nhấn. t (giây) chỉ cho nhịp sáng/mây trôi.
    Khung hẹp hơn 3:2 (vd. 9:16) thì đặt bảng 16:9 vào giữa, nền giấy hai đầu."""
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
    km = _win(p, 0.03, 0.18)
    for m in s.get("motif", []):
        if km > 0.01:
            _MOTIFS[m](ctx, W, H, km, t)
    cards = s["cards"]
    wins = _steps(len(cards))
    khl = _win(p, 0.86, 0.97)
    lays, rects, ks, cen = [], [], [], []
    wins = [tuple(c["win"]) if c.get("win") else wn for c, wn in zip(cards, wins)]
    for c, wn in zip(cards, wins):
        L = _card_layout(ctx, W, H, c)
        cx, cy = _pos(c, p, W, H, wn)
        lays.append(L)
        cen.append((cx, cy))
        rects.append((cx - L["w"] / 2, cy - L["h"] / 2, cx + L["w"] / 2, cy + L["h"] / 2))
        ks.append(_win(p, wn[0], wn[1]))
    _links(ctx, W, H, s, rects, ks, p, t)
    for c, L, (cx, cy), k in zip(cards, lays, cen, ks):
        if c.get("fade_to") is not None and c.get("from"):
            m0, m1 = c.get("move", (0.3, 0.42))
            k *= 1.0 - (1.0 - c["fade_to"]) * _win(p, m0, m1)
        _card_draw(ctx, W, H, c, L, cx, cy, k, khl if c.get("hl") else 0.0, t)
    _title_note(ctx, W, H, s, p)
    _frame(ctx, W, H)
    ctx.restore()
