# -*- coding: utf-8 -*-
"""Cận đạo cụ (insert) cho cảnh phim: bát nước, khăn vải, vạt lau, mái chèo, giỏ, cờ, thẻ/văn tự
(không chữ đọc được), đèn dầu, lưới, mặt nước. Dùng bởi engine/film_scene.py.

Ưu tiên tài sản đạo cụ dựng sẵn engine/assets/props/DCxx.py (cùng nét vẽ với nhân vật, nạp lại mỗi
lần gọi); chỉ khi thiếu tài sản mới vẽ thủ tục bằng cairo ngay trong file này. Có chuyển động nhẹ theo t.
"""
import math
import re
import unicodedata
import random

import cairo

from .core import mix, clamp
from .rig import OUTLINE
from .film_stage import load_asset

TAU = math.tau

# từ khóa trong nhịp kịch bản → đạo cụ
# bản propword-1 (đóng băng): film_scene.propword_tag so với bản này để biết cảnh nào đổi khung chèn ở propword-2
KEYWORDS_V1 = [
    (("bát nước", "bát", "chén"), "bowl"),
    (("khăn", "vải", "tay nải"), "cloth"),
    (("mái chèo", "chèo"), "oar"),
    (("lau", "sậy", "cỏ"), "reeds"),
    (("giỏ", "rổ"), "basket"),
    (("đèn",), "lamp"),
    (("lưới",), "net"),
    (("hốt", "thẻ quan", "thẻ"), "tablet"),
    (("cờ",), "flag"),
    (("án thư", "cái sập", "sập gỗ", "trên sập", "bàn gỗ", "bàn thấp", "ghế gỗ"), "furniture"),
    (("bao lương", "bao gạo", "bao thóc", "lương thực", "bao tải"), "sack"),
    (("bia đá", "tấm bia", "văn bia", "dựng bia"), "stele"),
    (("chum", "vò rượu", "vò nước", "hũ", "ấm trà", "ấm nước", "đồ gốm", "bình gốm", "gốm"), "pottery"),
    (("ngọn nến", "chân nến", "cây nến", "nến"), "candle"),
    (("sổ", "văn tự", "văn thư", "chiếu", "sách", "thư", "dòng chữ", "chữ"), "scroll"),
    (("cọc",), "stakes"),
    (("mặt nước", "giọt nước", "sóng", "nước"), "water"),
]

# propword-2 (21/12, báo cáo P23): "quả cam" có đạo cụ riêng; "nan/nong/nia" là đồ đan tre; "chiếu" một mình là
# tấm chiếu, chỉ "chiếu chỉ/chiếu thư/tờ chiếu/ban chiếu…" mới là văn bản
KEYWORDS = [
    (("quả cam", "trái cam", "quả quýt", "quả bưởi", "trái cây", "hoa quả"), "fruit"),
    (("đầu nan", "nan tre", "nan đan", "nan", "nong", "nia", "mẹt", "đan lát"), "weave"),
    (("bát nước", "bát", "chén"), "bowl"),
    (("khăn", "vải", "tay nải"), "cloth"),
    (("mái chèo", "chèo"), "oar"),
    (("lau", "sậy", "cỏ"), "reeds"),
    (("giỏ", "rổ"), "basket"),
    (("đèn",), "lamp"),
    (("lưới",), "net"),
    (("hốt", "thẻ quan", "thẻ"), "tablet"),
    (("cờ",), "flag"),
    (("án thư", "cái sập", "sập gỗ", "trên sập", "bàn gỗ", "bàn thấp", "ghế gỗ"), "furniture"),
    (("bao lương", "bao gạo", "bao thóc", "lương thực", "bao tải"), "sack"),
    (("bia đá", "tấm bia", "văn bia", "dựng bia"), "stele"),
    (("chum", "vò rượu", "vò nước", "hũ", "ấm trà", "ấm nước", "đồ gốm", "bình gốm", "gốm"), "pottery"),
    (("ngọn nến", "chân nến", "cây nến", "nến"), "candle"),
    (("sổ", "văn tự", "văn thư", "chiếu chỉ", "chiếu thư", "tờ chiếu", "ban chiếu", "đọc chiếu", "xuống chiếu",
      "sách", "thư", "dòng chữ", "chữ"), "scroll"),
    (("cọc",), "stakes"),
    (("mặt nước", "giọt nước", "sóng", "nước"), "water"),
]

# đạo cụ → tài sản DC (mã tạm, xem engine/assets/provisional.json) và tham số theo chữ trong nhịp
DC_MAP = {"bowl": "DC01", "basket": "DC02", "oar": "DC03", "cloth": "DC04", "scroll": "DC05",
          "tablet": "DC06", "lamp": "DC07", "net": "DC08",
          "furniture": "DC09", "sack": "DC10", "stele": "DC11", "pottery": "DC12", "candle": "DC13"}


_LETTER_RE = re.compile(r"\b(bức|lá|phong|gấp|xếp|cất|giữ|đọc|viết|gửi|nhận|trao|cầm)\s+(?:\w+\s+)?thư\b|\bthư\s+(tay|riêng|nhà|chưa|cũ|gấp)\b")


def is_letter(text):
    """nhịp nói về một bức thư (không phải sổ, sách, văn thư, binh thư): đạo cụ DC05 dạng 'thu'."""
    s = (text or "").lower()
    if any(w in s for w in ("binh thư", "văn thư", "thư tịch", "sách", "sổ", "chiếu thư")):
        return False
    return bool(_LETTER_RE.search(s))


# một tờ/mảnh giấy rời (không phải sổ, sách, cuộn, thư): DC05 dạng "to" (21/12, báo cáo P26-S01-B06)
PAPER_VERSION = "paper-1"
_PAPER_RE = re.compile(r"(?<!\w)(?:mảnh|tờ|tấm|mẩu|lá) giấy(?!\w)|(?<!\w)giấy (?:nháp|dó|bản)(?!\w)")
_NOT_PAPER_RE = re.compile(r"(?<!\w)(?:sổ|sách|cuộn|binh thư|văn thư|thư tịch|chiếu thư)(?!\w)")


def is_paper(text):
    if not PAPER_VERSION:
        return False
    s = unicodedata.normalize("NFC", (text or "").lower())
    return bool(_PAPER_RE.search(s)) and not _NOT_PAPER_RE.search(s.replace("cửa sổ", " "))


def paper_ink(text):
    s = unicodedata.normalize("NFC", (text or "").lower())
    if re.search(r"không (?:có |còn )?(?:chữ|ghi|viết)|để trắng|giấy trắng|khoảng trống", s):
        return False
    return bool(re.search(r"(?<!\w)(?:chữ|viết|ghi|tên|nét|mực|bút)(?!\w)", s))


def _dc_kwargs(name, text):
    s = (text or "").lower()
    if name == "cloth":
        return {"form": "tay_nai" if "tay nải" in s else "khan", "uot": "ướt" in s}
    if name == "scroll":
        if is_letter(s):
            return {"form": "thu"}
        if is_paper(s):
            return {"form": "to", "ink": paper_ink(s)}
        return {"form": "cuon" if "cuộn" in s else ("so_mo" if any(w in s for w in ("văn tự", "mở", "trắng")) else "so")}
    if name == "tablet":
        return {"form": "the" if "thẻ" in s and "hốt" not in s else "hot"}
    if name == "oar":
        return {"wet": True}
    if name == "net":
        return {"form": "phoi"}
    if name == "basket":
        if BASKETHAND_VERSION:
            return {"quai_moi": "quai mới" in s or bool(re.search(r"(?<!\w)(?:nối|buộc)(?!\w)", s))}
        return {"quai_moi": "quai mới" in s or "nối" in s}
    if name == "furniture":
        form = ("an_thu" if "án thư" in s else "sap" if "sập" in s else "ghe" if "ghế" in s else "ban")
        return {"form": form, "do_tren": "giay" if form == "an_thu" else None}
    if name == "sack":
        return {"form": "dong" if any(w in s for w in ("chất", "đống", "kho")) else "bao",
                "hat": "thoc" if "thóc" in s else "gao"}
    if name == "pottery":
        for w, f in (("chum", "chum"), ("vò", "vo"), ("hũ", "hu"), ("ấm", "am"), ("bình", "binh")):
            if w in s:
                return {"form": f}
        return {"form": "nhom"}
    if name == "candle":
        return {"form": "chan_nen" if "chân nến" in s else "nen"}
    return {}


_EXT = {}

# khung chèn giỏ trơ (21/12, báo cáo P19 ~44:00 "Cận chiếc giỏ, dây buộc còn nguyên"): nhịp có việc tay
# (buộc, nối, xách, trao, cầm…) thì một bàn tay vào khung kiểm nút buộc quai rồi rút ra; "buộc" vẽ nút buộc.
BASKETHAND_VERSION = "baskethand-1"
_HAND_RE = re.compile(r"(?<!\w)(?:buộc|nối|xách|trao|cầm|sửa|đặt|gánh|đưa|giữ)(?!\w)")


def basket_hand(text):
    return bool(BASKETHAND_VERSION) and bool(_HAND_RE.search(unicodedata.normalize("NFC", (text or "").lower())))


def _hand(ctx, tx, ty, u, phase=0.0):
    """bàn tay người dân (da nâu, tay áo vải nâu) vươn từ dưới phải tới điểm (tx, ty) ở đơn vị tài sản
    (100 = 1,8 m), giữ và giật nhẹ, rồi rút ra; u là tiến độ khung chèn 0..1."""
    def ease(x):
        x = max(0.0, min(1.0, x))
        return x * x * (3 - 2 * x)
    reach = ease((u - 0.18) / 0.22) * (1 - ease((u - 0.70) / 0.20))
    if reach <= 0.001:
        return
    tug = 0.7 * math.sin(max(0.0, u - 0.42) * 18.0) if 0.42 < u < 0.68 else 0.0
    # cổ tay tới gần nút buộc, cẳng tay chạy ra mép phải dưới khung
    wx, wy = tx + 4.2 + 30 * (1 - reach), ty + 3.0 + 26 * (1 - reach) + tug * 0.4
    ex, ey = wx + 110, wy + 92          # cẳng tay chạy hẳn ra ngoài mép khung
    skin, sleeve = (0.78, 0.56, 0.36), (0.40, 0.28, 0.20)
    ang = math.atan2(ty - wy, tx - wx)
    ctx.save()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    # tay áo
    ctx.move_to(ex, ey); ctx.line_to(wx + 2.2 * math.cos(ang + math.pi), wy + 2.2 * math.sin(ang + math.pi))
    ctx.set_line_width(7.6); ctx.set_source_rgb(*OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(6.8); ctx.set_source_rgb(*sleeve); ctx.stroke()
    # mép cổ tay áo
    ca, sa = math.cos(ang), math.sin(ang)
    cx0, cy0 = wx - 2.6 * ca, wy - 2.6 * sa
    ctx.move_to(cx0 - 3.4 * sa, cy0 + 3.4 * ca); ctx.line_to(cx0 + 3.4 * sa, cy0 - 3.4 * ca)
    ctx.set_line_width(0.9); ctx.set_source_rgba(*OUTLINE, 0.8); ctx.stroke()
    # bàn tay: lòng bàn tay + bốn ngón cong ôm dây + ngón cái
    ctx.translate(wx, wy); ctx.rotate(ang); ctx.scale(1.35, 1.35)
    ctx.save(); ctx.translate(2.4, 0); ctx.scale(2.9, 2.1); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgb(*skin); ctx.fill_preserve()
    ctx.set_line_width(0.45); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    for i, off in enumerate((-1.5, -0.5, 0.5, 1.5)):
        ctx.move_to(4.6, off * 1.05)
        ctx.curve_to(6.4, off * 1.1 - 0.4, 7.2, off * 0.9 + 0.6, 6.6, off * 0.7 + 1.4)
        ctx.set_line_width(1.35); ctx.set_source_rgb(*OUTLINE); ctx.stroke_preserve()
        ctx.set_line_width(0.95); ctx.set_source_rgb(*skin); ctx.stroke()
    ctx.move_to(2.8, -1.8); ctx.curve_to(4.0, -3.4, 5.4, -3.2, 5.8, -2.4)
    ctx.set_line_width(1.45); ctx.set_source_rgb(*OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(1.0); ctx.set_source_rgb(*skin); ctx.stroke()
    ctx.restore()


def _dc_extents(mod, iid, kw):
    """khung mực (x0, y0, x1, y1) của đạo cụ ở đơn vị tài sản; đệm theo mtime của module."""
    key = (iid, id(mod), tuple(sorted(kw.items())))
    if key not in _EXT:
        rs = cairo.RecordingSurface(cairo.CONTENT_COLOR_ALPHA, None)
        c = cairo.Context(rs)
        mod.draw(c, None, "idle", 0.0, **kw)
        x, y, w, h = rs.ink_extents()
        _EXT[key] = (x, y, x + max(w, 1e-3), y + max(h, 1e-3))
    return _EXT[key]


def _draw_dc(ctx, name, W, H, t, L, cx, cy, scale, text, u=None):
    """vẽ tài sản DC vừa khung cận: rộng ≤ 46% khung, cao ≤ 44% khung, đáy đặt ở cy + 10% H."""
    iid = DC_MAP.get(name)
    if not iid:
        return False
    mod, err = load_asset("props", iid)
    if mod is None:
        return False
    kw = _dc_kwargs(name, text)
    # lampfit-1 (22/12, P19-S07 "cận khói hương và ánh đèn"): khung mực của đèn gồm cả quầng sáng nên đèn chỉ còn
    # ~1/6 khung, giữa sàn gỗ trống. Đo khung khi tắt quầng (glow=False), vẽ vẫn có quầng.
    ext_kw = dict(kw, glow=False) if (LAMPFIT_VERSION and name == "lamp") else kw
    try:
        x0, y0, x1, y1 = _dc_extents(mod, iid, ext_kw)
    except TypeError:
        kw = ext_kw = {}
        x0, y0, x1, y1 = _dc_extents(mod, iid, kw)
    k = min(0.46 * W / (x1 - x0), 0.44 * H / (y1 - y0)) * scale
    ctx.save()
    ctx.push_group()
    ctx.translate(cx - (x0 + x1) / 2 * k, cy + 0.10 * H - y1 * k)
    ctx.scale(k, k)
    ph = (t * 0.35) % 1.0
    mod.draw(ctx, None, "idle", ph, **kw)
    if name == "basket" and u is not None and basket_hand(text):
        _hand(ctx, 9.6, -25.2, u)
    # không khí của cảnh phủ nhẹ lên màu đạo cụ (cùng cách nướng sáng nhân vật)
    ctx.identity_matrix()
    ctx.set_operator(cairo.OPERATOR_ATOP)
    ctx.set_source_rgba(*L.amb, min(0.22, 0.6 * L.amb_a))
    ctx.paint()
    ctx.pop_group_to_source()
    ctx.paint()
    ctx.restore()
    return True


# So khớp nguyên từ (21/12, báo cáo P21-S02: "thước gỗ" khớp "thư" → khung chèn cuốn sổ giữa sân; tương tự
# "bình thường", "khó khăn", "cửa sổ", "đất nước"). Đặt None để quay về so khớp chuỗi con cũ.
PROPWORD_VERSION = "propword-1"
PROPWORD2_VERSION = "propword-2"
LAMPFIT_VERSION = "lampfit-1"


def _kw_res(table):
    return [(re.compile(r"(?<!\w)(?:" + "|".join(re.escape(w) for w in sorted(words, key=len, reverse=True)) + r")(?!\w)"),
             name) for words, name in table]


_KW_RES = _kw_res(KEYWORDS)
_KW_RES_V1 = _kw_res(KEYWORDS_V1)
# cụm chứa từ khóa nhưng không chỉ đồ vật: bỏ trước khi so khớp
_NOT_PROP_V1 = re.compile(r"cửa sổ|khó khăn|đất nước|nước (?:ta|nhà|ngoài|láng giềng|lớn|nhỏ|nam|việt|đại|tống|nguyên|minh|thanh|"
                          r"xiêm|chiêm|lào|hán|ngô|đường|lương|sở|tần|triệu|mông)(?!\w)")
# nhịp mở đầu bằng "Thẻ/Nhãn/Bảng/Dòng chữ …" là chữ trên màn hình (gói OST), không phải đạo cụ thẻ bài/văn tự
# (báo cáo P42-S06 "Thẻ Tốt Động–Chúc Động" → khung chèn thẻ treo)
_NOT_PROP = re.compile(_NOT_PROP_V1.pattern + r"|nan giải|^\s*(?:thẻ|nhãn|bảng chữ|bảng|dòng chữ|chữ)(?!\w)")


def props_for_substr(text):
    """so khớp chuỗi con (trước propword-1); film_scene.propword_tag dùng để biết cảnh nào đổi khung chèn."""
    s = (text or "").lower()
    out = []
    for words, name in KEYWORDS_V1:
        if any(w in s for w in words) and name not in out:
            out.append(name)
    return out


def _props_words(text, table, notprop):
    s = notprop.sub(" ", unicodedata.normalize("NFC", (text or "").lower()))
    out = []
    for rx, name in table:
        if rx.search(s) and name not in out:
            out.append(name)
    return out


def props_for_v1(text):
    """so khớp nguyên từ bản propword-1 (đóng băng)."""
    return _props_words(text, _KW_RES_V1, _NOT_PROP_V1)


def props_for(text):
    if not PROPWORD_VERSION:
        return props_for_substr(text)
    if not PROPWORD2_VERSION:
        return props_for_v1(text)
    return _props_words(text, _KW_RES, _NOT_PROP)


def _ell(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(max(rx, 0.01), max(ry, 0.01)); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()


def _stroke(ctx, lw, a=1.0):
    ctx.set_line_width(lw); ctx.set_source_rgba(*OUTLINE, a); ctx.stroke()


def draw_prop(ctx, name, W, H, t, light, cx=None, cy=None, scale=1.0, stage=None, text=None, u=None):
    cx = W * 0.5 if cx is None else cx
    cy = H * 0.6 if cy is None else cy
    try:
        if _draw_dc(ctx, name, W, H, t, light, cx, cy, scale, text, u):
            return
    except Exception:  # noqa: BLE001 — tài sản do tác nhân khác viết; lỗi thì vẽ thủ tục
        pass
    if name in ("lamp", "net", "tablet"):
        name = {"lamp": "bowl", "net": "cloth", "tablet": "scroll"}[name]
    u = H / 720.0 * scale
    fn = {"bowl": _bowl, "cloth": _cloth, "oar": _oar, "reeds": _reeds, "basket": _basket,
          "flag": _flag, "scroll": _scroll, "stakes": _stakes, "water": _water,
          "fruit": _fruit, "weave": _weave}.get(name, _water)
    ctx.save()
    fn(ctx, W, H, t, light, cx, cy, u)
    ctx.restore()


def _shadow(ctx, x, y, rx, ry, a=0.35):
    g = cairo.RadialGradient(x, y, 0, x, y, rx)
    g.add_color_stop_rgba(0, 0.03, 0.02, 0.02, a)
    g.add_color_stop_rgba(1, 0.03, 0.02, 0.02, 0)
    ctx.save(); ctx.translate(0, y); ctx.scale(1, ry / rx); ctx.translate(0, -y)
    ctx.arc(x, y, rx, 0, TAU); ctx.set_source(g); ctx.fill(); ctx.restore()


def _bowl(ctx, W, H, t, L, cx, cy, u):
    """bát sành men nâu, nước trong gợn tròn, ánh phản lấp lánh."""
    rx, ry = 170 * u, 52 * u
    dep = 120 * u
    _shadow(ctx, cx + L.side * -30 * u, cy + dep + 8 * u, rx * 1.25, 26 * u, 0.4)
    glaze = (0.42, 0.26, 0.16)
    # thân bát
    ctx.move_to(cx - rx, cy)
    ctx.curve_to(cx - rx * 0.95, cy + dep * 0.75, cx - rx * 0.45, cy + dep, cx - rx * 0.32, cy + dep)
    ctx.line_to(cx + rx * 0.32, cy + dep)
    ctx.curve_to(cx + rx * 0.45, cy + dep, cx + rx * 0.95, cy + dep * 0.75, cx + rx, cy)
    ctx.close_path()
    g = cairo.LinearGradient(cx - rx, 0, cx + rx, 0)
    lit, dark = mix(glaze, L.key, 0.35), mix(glaze, (0.05, 0.03, 0.05), 0.45)
    a, b = (lit, dark) if L.side < 0 else (dark, lit)
    g.add_color_stop_rgb(0, *a); g.add_color_stop_rgb(1, *b)
    ctx.set_source(g); ctx.fill_preserve(); _stroke(ctx, 3 * u)
    # chân đế
    ctx.rectangle(cx - rx * 0.30, cy + dep, rx * 0.6, 14 * u)
    ctx.set_source_rgb(*mix(glaze, (0, 0, 0), 0.3)); ctx.fill_preserve(); _stroke(ctx, 2.5 * u)
    # đường men
    ctx.move_to(cx - rx * 0.93, cy + dep * 0.32)
    ctx.curve_to(cx - rx * 0.4, cy + dep * 0.46, cx + rx * 0.4, cy + dep * 0.46, cx + rx * 0.93, cy + dep * 0.32)
    ctx.set_line_width(5 * u); ctx.set_source_rgba(0.85, 0.72, 0.45, 0.45); ctx.stroke()
    # miệng bát + nước
    _ell(ctx, cx, cy, rx, ry)
    ctx.set_source_rgb(*mix(glaze, (0.9, 0.85, 0.75), 0.25)); ctx.fill_preserve(); _stroke(ctx, 3 * u)
    _ell(ctx, cx, cy + 4 * u, rx * 0.9, ry * 0.8)
    wc = mix((0.30, 0.50, 0.58), L.key, 0.25)
    g = cairo.LinearGradient(0, cy - ry, 0, cy + ry)
    g.add_color_stop_rgb(0, *mix(wc, (1, 1, 1), 0.25)); g.add_color_stop_rgb(1, *mix(wc, (0, 0, 0), 0.25))
    ctx.set_source(g); ctx.fill()
    # gợn tròn lan dần
    ctx.save()
    _ell(ctx, cx, cy + 4 * u, rx * 0.9, ry * 0.8); ctx.clip()
    for k in range(4):
        ph = (t * 0.33 + k / 4.0) % 1.0
        _ell(ctx, cx + 10 * u, cy + 4 * u, rx * 0.9 * ph, ry * 0.8 * ph)
        ctx.set_line_width(2.2 * u); ctx.set_source_rgba(1, 1, 1, 0.35 * (1 - ph)); ctx.stroke()
    # ánh phản
    gx = cx + (-0.35 if L.side < 0 else 0.35) * rx
    for i in range(3):
        a = 0.5 + 0.5 * math.sin(t * 2.3 + i * 2.1)
        _ell(ctx, gx + i * 14 * u, cy - 6 * u + i * 3 * u, 16 * u, 3 * u)
        ctx.set_source_rgba(1, 0.98, 0.9, 0.35 * a); ctx.fill()
    ctx.restore()


def _cloth(ctx, W, H, t, L, cx, cy, u):
    """khăn vải chàm gấp, mép lay theo gió, hoa văn kẻ."""
    rng = random.Random(5)
    base = (0.20, 0.27, 0.45)
    w, h = 420 * u, 200 * u
    _shadow(ctx, cx, cy + h * 0.55, w * 0.6, 30 * u, 0.35)
    for layer in range(3):
        y = cy - layer * 36 * u
        x = cx - w / 2 + layer * 18 * u
        ctx.move_to(x, y + h * 0.45)
        n = 14
        for i in range(n + 1):
            xx = x + w * i / n
            yy = y - h * 0.05 + 8 * u * math.sin(t * 1.7 + i * 0.7 + layer)
            ctx.line_to(xx, yy)
        ctx.line_to(x + w, y + h * 0.45)
        ctx.close_path()
        col = mix(base, (0.05, 0.05, 0.1), 0.25 * (2 - layer))
        g = cairo.LinearGradient(x, 0, x + w, 0)
        a, b = (mix(col, L.key, 0.25), col) if L.side < 0 else (col, mix(col, L.key, 0.25))
        g.add_color_stop_rgb(0, *a); g.add_color_stop_rgb(1, *b)
        ctx.set_source(g); ctx.fill_preserve(); _stroke(ctx, 2.5 * u)
        for k in range(5):
            yy = y + h * (0.05 + 0.07 * k)
            ctx.move_to(x + 10 * u, yy); ctx.line_to(x + w - 10 * u, yy + 2 * u * math.sin(t + k))
            ctx.set_line_width(2 * u); ctx.set_source_rgba(0.85, 0.75, 0.55, 0.35); ctx.stroke()
    # tua rua
    for i in range(16):
        xx = cx - w / 2 + 36 * u + i * (w / 16)
        ctx.move_to(xx, cy + h * 0.45)
        ctx.line_to(xx + 4 * u * math.sin(t * 2 + i), cy + h * 0.45 + 18 * u)
        ctx.set_line_width(2 * u); ctx.set_source_rgba(0.8, 0.7, 0.5, 0.7); ctx.stroke()
    _ = rng


def _reeds(ctx, W, H, t, L, cx, cy, u):
    """vạt lau sát máy, bông lau sáng viền theo nắng, đưa theo gió."""
    rng = random.Random(11)
    for i in range(26):
        x0 = cx + (rng.random() - 0.5) * W * 1.1
        hgt = H * (0.55 + 0.4 * rng.random())
        sway = (10 + 14 * rng.random()) * u * math.sin(t * (0.7 + 0.3 * rng.random()) + i)
        col = mix((0.36, 0.42, 0.20), (0.15, 0.17, 0.10), rng.random() * 0.6)
        ctx.move_to(x0, H + 10)
        ctx.curve_to(x0 + sway * 0.3, H - hgt * 0.5, x0 + sway * 0.8, H - hgt * 0.8, x0 + sway, H - hgt)
        ctx.set_line_width((3 + 3 * rng.random()) * u); ctx.set_source_rgb(*col); ctx.stroke()
        # bông lau
        bx, by = x0 + sway, H - hgt
        for k in range(7):
            ang = -math.pi / 2 + (k - 3) * 0.18 + sway * 0.004
            ln = (30 + 25 * rng.random()) * u
            ctx.move_to(bx, by)
            ctx.line_to(bx + math.cos(ang) * ln + sway * 0.3, by + math.sin(ang) * ln)
            ctx.set_line_width(4 * u)
            ctx.set_source_rgba(*mix((0.92, 0.88, 0.78), L.key, 0.4), 0.75)
            ctx.stroke()


def _oar(ctx, W, H, t, L, cx, cy, u):
    """mái chèo gỗ đặt chéo, giọt nước rơi từ lưỡi chèo."""
    ang = math.radians(-14)
    ln = 900 * u
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(ang)
    _shadow(ctx, 0, 40 * u, ln * 0.5, 22 * u, 0.3)
    wood = (0.50, 0.33, 0.18)
    ctx.rectangle(-ln / 2, -9 * u, ln * 0.72, 18 * u)
    ctx.set_source_rgb(*wood); ctx.fill_preserve(); _stroke(ctx, 3 * u)
    bx = -ln / 2 + ln * 0.72
    ctx.move_to(bx, -9 * u)
    ctx.curve_to(bx + 60 * u, -46 * u, bx + 230 * u, -40 * u, bx + 260 * u, 0)
    ctx.curve_to(bx + 230 * u, 40 * u, bx + 60 * u, 46 * u, bx, 9 * u)
    ctx.close_path()
    g = cairo.LinearGradient(0, -46 * u, 0, 46 * u)
    g.add_color_stop_rgb(0, *mix(wood, L.key, 0.35)); g.add_color_stop_rgb(1, *mix(wood, (0, 0, 0), 0.35))
    ctx.set_source(g); ctx.fill_preserve(); _stroke(ctx, 3 * u)
    # vệt ướt
    ctx.move_to(bx + 30 * u, 0); ctx.line_to(bx + 240 * u, 0)
    ctx.set_line_width(5 * u); ctx.set_source_rgba(0.85, 0.92, 1.0, 0.35); ctx.stroke()
    ctx.restore()
    # giọt nước (chu kỳ 1,6 s)
    tipx = cx + math.cos(ang) * (bx + 250 * u)
    tipy = cy + math.sin(ang) * (bx + 250 * u) + 30 * u
    for k in range(2):
        ph = ((t + k * 0.8) / 1.6) % 1.0
        y = tipy + ph * ph * H * 0.35
        r = 6 * u * (1.0 - 0.2 * ph)
        ctx.move_to(tipx, y - 2.2 * r)
        ctx.curve_to(tipx + r, y - r, tipx + r, y + r, tipx, y + r)
        ctx.curve_to(tipx - r, y + r, tipx - r, y - r, tipx, y - 2.2 * r)
        ctx.set_source_rgba(0.85, 0.93, 1.0, 0.85 * (1 - ph * 0.6)); ctx.fill()


def _basket(ctx, W, H, t, L, cx, cy, u):
    """giỏ tre đan, vài con cá bạc (không máu)."""
    w, h = 300 * u, 210 * u
    _shadow(ctx, cx, cy + h * 0.5, w * 0.75, 26 * u, 0.4)
    bam = (0.62, 0.48, 0.26)
    ctx.move_to(cx - w / 2, cy - h * 0.4)
    ctx.curve_to(cx - w * 0.55, cy + h * 0.2, cx - w * 0.35, cy + h * 0.5, cx, cy + h * 0.5)
    ctx.curve_to(cx + w * 0.35, cy + h * 0.5, cx + w * 0.55, cy + h * 0.2, cx + w / 2, cy - h * 0.4)
    ctx.close_path()
    ctx.set_source_rgb(*bam); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    for i in range(-12, 13):
        ctx.move_to(cx + i * 16 * u, cy - h); ctx.line_to(cx + i * 16 * u + 60 * u, cy + h)
        ctx.move_to(cx + i * 16 * u, cy - h); ctx.line_to(cx + i * 16 * u - 60 * u, cy + h)
    ctx.set_line_width(2 * u); ctx.set_source_rgba(0.30, 0.20, 0.10, 0.5); ctx.stroke()
    ctx.restore()
    ctx.move_to(cx - w / 2, cy - h * 0.4)
    ctx.curve_to(cx - w * 0.55, cy + h * 0.2, cx - w * 0.35, cy + h * 0.5, cx, cy + h * 0.5)
    ctx.curve_to(cx + w * 0.35, cy + h * 0.5, cx + w * 0.55, cy + h * 0.2, cx + w / 2, cy - h * 0.4)
    _stroke(ctx, 3 * u)
    _ell(ctx, cx, cy - h * 0.4, w / 2, 26 * u)
    ctx.set_source_rgb(*mix(bam, (0, 0, 0), 0.35)); ctx.fill_preserve(); _stroke(ctx, 3 * u)
    for i in range(3):
        fx = cx - 70 * u + i * 60 * u
        fy = cy - h * 0.43 - 6 * u * math.sin(t * 0.8 + i)
        _ell(ctx, fx, fy, 38 * u, 10 * u)
        ctx.set_source_rgb(*mix((0.72, 0.76, 0.80), L.key, 0.2)); ctx.fill_preserve(); _stroke(ctx, 2 * u)


def _lit(base, L, k=0.35):
    return mix(base, L.key, k), mix(base, (0.05, 0.03, 0.05), 0.45)


def _fruit(ctx, W, H, t, L, cx, cy, u):
    """quả cam chín đặt trên mảnh vải chàm gấp (truyền thuyết Trần Quốc Toản): vỏ sần, cuống, một lá."""
    # vải nền: tấm chàm phẳng, hai nếp gấp
    cloth = (0.20, 0.24, 0.40)
    pts = [(cx - 330 * u, cy + 120 * u), (cx + 300 * u, cy + 135 * u), (cx + 250 * u, cy - 40 * u), (cx - 270 * u, cy - 55 * u)]
    _shadow(ctx, cx, cy + 130 * u, 360 * u, 30 * u, 0.35)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    a, b = _lit(cloth, L, 0.25)
    g = cairo.LinearGradient(0, cy - 60 * u, 0, cy + 140 * u)
    g.add_color_stop_rgb(0, *a); g.add_color_stop_rgb(1, *b)
    ctx.set_source(g); ctx.fill_preserve(); _stroke(ctx, 3 * u)
    for k in (-0.35, 0.30):
        ctx.move_to(cx + k * 600 * u - 30 * u, cy - 45 * u); ctx.curve_to(cx + k * 600 * u - 10 * u, cy + 20 * u,
                                                                           cx + k * 600 * u + 5 * u, cy + 70 * u,
                                                                           cx + k * 600 * u + 20 * u, cy + 125 * u)
        ctx.set_line_width(4 * u); ctx.set_source_rgba(0.06, 0.07, 0.14, 0.55); ctx.stroke()
    # quả cam
    r = 112 * u
    ox, oy = cx + 10 * u, cy + 40 * u - r
    _shadow(ctx, ox + L.side * -40 * u, cy + 52 * u, r * 1.15, 22 * u, 0.55)
    orange = (0.93, 0.52, 0.10)
    ctx.arc(ox, oy, r, 0, TAU)
    g = cairo.RadialGradient(ox - L.side * 0.38 * r, oy - 0.40 * r, 0.1 * r, ox, oy, r * 1.05)
    g.add_color_stop_rgb(0, *mix(orange, (1.0, 0.92, 0.65), 0.55))
    g.add_color_stop_rgb(0.55, *mix(orange, L.key, 0.15))
    g.add_color_stop_rgb(1, *mix(orange, (0.30, 0.08, 0.02), 0.45))
    ctx.set_source(g); ctx.fill_preserve(); _stroke(ctx, 3.5 * u)
    # vỏ sần: chấm nhỏ cố định
    rnd = random.Random(23)
    ctx.save(); ctx.arc(ox, oy, r * 0.96, 0, TAU); ctx.clip()
    for _ in range(70):
        ang, rr = rnd.uniform(0, TAU), r * math.sqrt(rnd.random()) * 0.92
        _ell(ctx, ox + math.cos(ang) * rr, oy + math.sin(ang) * rr * 0.95, 2.6 * u, 2.2 * u)
        ctx.set_source_rgba(0.55, 0.25, 0.04, 0.35); ctx.fill()
    ctx.restore()
    # cuống + lá (lá lay rất nhẹ)
    sx, sy = ox + 6 * u, oy - r + 4 * u
    ctx.move_to(sx, sy); ctx.curve_to(sx + 2 * u, sy - 14 * u, sx + 8 * u, sy - 22 * u, sx + 14 * u, sy - 26 * u)
    ctx.set_line_width(7 * u); ctx.set_source_rgb(0.30, 0.22, 0.10); ctx.stroke()
    sway = 0.06 * math.sin(t * 0.9)
    ctx.save(); ctx.translate(sx + 12 * u, sy - 24 * u); ctx.rotate(-0.35 + sway)
    ctx.move_to(0, 0); ctx.curve_to(40 * u, -36 * u, 105 * u, -30 * u, 135 * u, -4 * u)
    ctx.curve_to(100 * u, 20 * u, 40 * u, 22 * u, 0, 0); ctx.close_path()
    ctx.set_source_rgb(*mix((0.18, 0.45, 0.16), L.key, 0.2)); ctx.fill_preserve(); _stroke(ctx, 3 * u)
    ctx.move_to(6 * u, 0); ctx.curve_to(50 * u, -8 * u, 95 * u, -10 * u, 128 * u, -4 * u)
    ctx.set_line_width(2 * u); ctx.set_source_rgba(0.75, 0.85, 0.55, 0.7); ctx.stroke()
    ctx.restore()


def _weave(ctx, W, H, t, L, cx, cy, u):
    """nia tre đan đặt trên tấm chiếu cói; một đầu nan gãy gập vểnh lên ở mép (cảnh sửa đồ đan)."""
    # chiếu cói: sọc ngang, mép viền
    mat = (0.80, 0.68, 0.42)
    x0, x1, y0, y1 = cx - 520 * u, cx + 520 * u, cy - 20 * u, cy + 220 * u
    ctx.move_to(x0 + 70 * u, y0); ctx.line_to(x1 - 70 * u, y0); ctx.line_to(x1, y1); ctx.line_to(x0, y1); ctx.close_path()
    a, b = _lit(mat, L, 0.25)
    g = cairo.LinearGradient(0, y0, 0, y1); g.add_color_stop_rgb(0, *b); g.add_color_stop_rgb(1, *a)
    ctx.set_source(g); ctx.fill_preserve(); _stroke(ctx, 3 * u)
    ctx.save(); ctx.move_to(x0 + 70 * u, y0); ctx.line_to(x1 - 70 * u, y0); ctx.line_to(x1, y1); ctx.line_to(x0, y1)
    ctx.close_path(); ctx.clip()
    for i in range(1, 16):
        yy = y0 + (y1 - y0) * (i / 16.0) ** 1.15
        ctx.move_to(x0, yy); ctx.line_to(x1, yy)
    ctx.set_line_width(2 * u); ctx.set_source_rgba(0.45, 0.33, 0.16, 0.45); ctx.stroke()
    for xx in (x0 + 0.18 * (x1 - x0), x1 - 0.18 * (x1 - x0)):
        ctx.move_to(xx - 20 * u, y0); ctx.line_to(xx, y1)
        ctx.set_line_width(9 * u); ctx.set_source_rgba(0.55, 0.18, 0.12, 0.55); ctx.stroke()
    ctx.restore()
    # nia: hình elip phối cảnh, nan đan chéo
    rx, ry = 300 * u, 105 * u
    nx, ny = cx - 10 * u, cy + 70 * u
    _shadow(ctx, nx + L.side * -25 * u, ny + 30 * u, rx * 1.1, 34 * u, 0.4)
    bam = (0.70, 0.55, 0.30)
    _ell(ctx, nx, ny, rx, ry)
    a, b = _lit(bam, L, 0.3)
    g = cairo.LinearGradient(nx - rx, 0, nx + rx, 0)
    g.add_color_stop_rgb(0, *(a if L.side < 0 else b)); g.add_color_stop_rgb(1, *(b if L.side < 0 else a))
    ctx.set_source(g); ctx.fill()
    ctx.save(); _ell(ctx, nx, ny, rx * 0.97, ry * 0.95); ctx.clip()
    for i in range(-30, 31):
        d = i * 22 * u
        ctx.move_to(nx + d - 120 * u, ny - ry); ctx.line_to(nx + d + 120 * u, ny + ry)
        ctx.set_line_width(9 * u); ctx.set_source_rgba(*mix(bam, (1, 0.95, 0.8), 0.25), 0.55 if i % 2 else 0.25)
        ctx.stroke()
        ctx.move_to(nx + d + 120 * u, ny - ry); ctx.line_to(nx + d - 120 * u, ny + ry)
        ctx.set_line_width(2 * u); ctx.set_source_rgba(0.32, 0.22, 0.10, 0.45); ctx.stroke()
    ctx.restore()
    # vành nia (cạp tre)
    _ell(ctx, nx, ny, rx, ry); ctx.set_line_width(16 * u); ctx.set_source_rgb(*mix(bam, (0.25, 0.15, 0.05), 0.35))
    ctx.stroke_preserve(); _stroke(ctx, 3 * u)
    # đầu nan gãy gập vểnh lên ở mép phải trước
    ex, ey = nx + rx * 0.62, ny + ry * 0.78
    lift = 4 * u * math.sin(t * 0.7)
    ctx.move_to(ex, ey); ctx.curve_to(ex + 30 * u, ey - 30 * u, ex + 55 * u, ey - 70 * u - lift, ex + 95 * u, ey - 92 * u - lift)
    ctx.set_line_width(13 * u); ctx.set_source_rgb(*mix(bam, (1, 0.95, 0.8), 0.2)); ctx.stroke_preserve()
    ctx.set_line_width(13 * u + 5 * u); ctx.set_source_rgba(*OUTLINE, 0.9)
    ctx.stroke()
    ctx.move_to(ex, ey); ctx.curve_to(ex + 30 * u, ey - 30 * u, ex + 55 * u, ey - 70 * u - lift, ex + 95 * u, ey - 92 * u - lift)
    ctx.set_line_width(11 * u); ctx.set_source_rgb(*mix(bam, (1, 0.95, 0.8), 0.2)); ctx.stroke()
    # đầu gãy tưa
    for k in (-1, 0, 1):
        ctx.move_to(ex + 95 * u, ey - 92 * u - lift); ctx.line_to(ex + 108 * u + k * 6 * u, ey - 100 * u - lift + k * 8 * u)
    ctx.set_line_width(2.5 * u); ctx.set_source_rgba(*OUTLINE, 0.9); ctx.stroke()


def _flag(ctx, W, H, t, L, cx, cy, u):
    """lá cờ vải đỏ không chữ, bay theo gió."""
    pole_x = cx - 260 * u
    ctx.rectangle(pole_x - 6 * u, cy - 300 * u, 12 * u, H)
    ctx.set_source_rgb(0.38, 0.24, 0.12); ctx.fill_preserve(); _stroke(ctx, 2.5 * u)
    n = 18
    top, bot = cy - 290 * u, cy - 40 * u
    pts_t, pts_b = [], []
    for i in range(n + 1):
        f = i / n
        x = pole_x + f * 520 * u
        wv = 22 * u * f * math.sin(t * 3.0 - f * 5.0)
        pts_t.append((x, top + wv + f * 12 * u))
        pts_b.append((x, bot + wv - f * 18 * u))
    ctx.move_to(*pts_t[0])
    for p in pts_t[1:]:
        ctx.line_to(*p)
    for p in reversed(pts_b):
        ctx.line_to(*p)
    ctx.close_path()
    g = cairo.LinearGradient(pole_x, 0, pole_x + 520 * u, 0)
    for i in range(7):
        f = i / 6
        sh = 0.82 + 0.18 * math.sin(t * 3.0 - f * 5.0 + 1.2)
        g.add_color_stop_rgb(f, 0.72 * sh, 0.11 * sh, 0.10 * sh)
    ctx.set_source(g); ctx.fill_preserve(); _stroke(ctx, 3 * u)


def _scroll(ctx, W, H, t, L, cx, cy, u):
    """thẻ tre/văn tự trải trên chiếu: nét chấm gạch trừu tượng, KHÔNG có chữ đọc được."""
    w, h = 560 * u, 300 * u
    _shadow(ctx, cx, cy + h * 0.55, w * 0.62, 30 * u, 0.35)
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(math.radians(-4 + 0.6 * math.sin(t * 0.3)))
    n = 13
    rng = random.Random(3)
    for i in range(n):
        x = -w / 2 + i * w / n
        ctx.rectangle(x, -h / 2, w / n - 4 * u, h)
        col = mix((0.86, 0.76, 0.52), (0.70, 0.56, 0.32), rng.random() * 0.5)
        ctx.set_source_rgb(*col); ctx.fill_preserve(); _stroke(ctx, 1.8 * u)
        y = -h / 2 + 22 * u
        while y < h / 2 - 22 * u:
            seg = (8 + 18 * rng.random()) * u
            ctx.move_to(x + (w / n) * 0.5 - 2 * u, y); ctx.line_to(x + (w / n) * 0.5 - 2 * u, y + seg)
            ctx.set_line_width(4.5 * u); ctx.set_source_rgba(0.12, 0.08, 0.06, 0.55); ctx.stroke()
            y += seg + (10 + 16 * rng.random()) * u
    for yy in (-h * 0.32, h * 0.32):
        ctx.move_to(-w / 2 - 10 * u, yy); ctx.line_to(w / 2 + 10 * u, yy)
        ctx.set_line_width(3 * u); ctx.set_source_rgb(0.45, 0.25, 0.12); ctx.stroke()
    ctx.restore()


def _stakes(ctx, W, H, t, L, cx, cy, u):
    """cụm cọc gỗ bịt sắt nhô trên mặt nước (tài sản V25 nếu có)."""
    _water(ctx, W, H, t, L, cx, cy, u, back=True)
    from .film_stage import load_asset
    mod, _ = load_asset("props", "V25")
    for i, (dx, s) in enumerate(((-0.22, 2.6), (0.05, 3.3), (0.28, 2.4))):
        x = cx + dx * W
        y = cy + 40 * u + i * 12 * u
        ctx.save(); ctx.translate(x, y); ctx.scale(s * u, s * u)
        try:
            if mod is None:
                raise RuntimeError
            mod.draw(ctx, {}, "idle", (t * 0.2 + i * 0.3) % 1.0)
        except Exception:  # noqa: BLE001
            ctx.move_to(-8, 0); ctx.line_to(-6, -110); ctx.line_to(0, -128); ctx.line_to(6, -110); ctx.line_to(8, 0)
            ctx.close_path(); ctx.set_source_rgb(0.40, 0.27, 0.15); ctx.fill_preserve()
            ctx.set_line_width(2); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
        ctx.restore()


def _water(ctx, W, H, t, L, cx, cy, u, back=False):
    """mặt nước cận: dải gợn, ánh phản lấp lánh theo phía nắng."""
    top = cy - 120 * u if not back else cy - 40 * u
    g = cairo.LinearGradient(0, top, 0, H)
    wc = mix((0.22, 0.40, 0.48), L.key, 0.15)
    g.add_color_stop_rgba(0, *mix(wc, (0.9, 0.92, 0.95), 0.25), 0.85)
    g.add_color_stop_rgba(1, *mix(wc, (0, 0, 0), 0.35), 0.95)
    ctx.rectangle(0, top, W, H - top); ctx.set_source(g); ctx.fill()
    rng = random.Random(9)
    for i in range(70):
        y = top + (H - top) * (rng.random() ** 1.6)
        x = (rng.random() * W * 1.3 + t * (12 + 20 * rng.random()) * u) % (W * 1.3) - W * 0.15
        ln = (30 + 80 * rng.random()) * u * (0.4 + (y - top) / (H - top))
        a = 0.18 + 0.25 * (0.5 + 0.5 * math.sin(t * 1.5 + i))
        ctx.move_to(x, y); ctx.curve_to(x + ln * 0.3, y - 3 * u, x + ln * 0.7, y - 3 * u, x + ln, y)
        ctx.set_line_width(2.5 * u); ctx.set_source_rgba(0.92, 0.96, 1.0, a); ctx.stroke()
    sx = W * (0.25 if L.side < 0 else 0.75)
    for i in range(24):
        x = sx + (rng.random() - 0.5) * W * 0.35
        y = top + (H - top) * rng.random() * 0.7
        a = max(0.0, math.sin(t * (2.0 + rng.random() * 2) + i * 1.7))
        _ell(ctx, x, y, 7 * u, 1.6 * u)
        ctx.set_source_rgba(1.0, 0.97, 0.85, 0.6 * a * (0.5 if L.overcast > 0.4 else 1.0)); ctx.fill()
