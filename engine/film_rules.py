# -*- coding: utf-8 -*-
"""Luật chọn theo dữ liệu cho bộ dựng cảnh phim không phải trận (engine/film_scene.py), dùng chung
cho cả 50 phim — không bảng tay theo từng cảnh (P13 giữ bảng riêng làm ngoại lệ trong film_scene).

1. Bối cảnh: từ mã BC của cảnh, chữ "light", nhãn cảnh, chữ các nhịp (trong nhà/ngoài trời,
   đêm/chiều/sớm, lau/làng…) và tham số biến thể mà chính hàm draw(...) của tài sản BC nhận
   (đọc chữ ký + hằng VARIANTS + so sánh chuỗi trong mã). Cảnh đời thường trong nhà mà BC chỉ có
   ngoại cảnh → mượn nội thất nhà gỗ chung (BC23 variant="noi_that"), không ghi chú thích địa danh.
2. Đồ họa của nhịp: "bản đồ/sơ đồ" (không bị phủ định bằng "không …") → MAP_<phim>; "trục năm,
   mốc, dòng thời gian, niên biểu, bảng năm, sơ đồ thời gian" → GFX_TL_<phim>; chọn preset theo
   META["scene_presets"], rồi theo chữ trùng tựa preset, rồi preset đầu.
3. Vai quần chúng có thoại (speaker "Quân lính"): cast_role → vai riêng; không có → hai người vô
   danh nói luân phiên; chỉ lời hô ngắn mới thành tốp lính. Giới/tuổi suy từ tên vai, xưng hô
   trong lời thoại và chữ nhịp (mẹ/chị/bà → nữ; cha/ông/bác/lão → lớn tuổi; con/cháu/bé → trẻ).
"""
import inspect
import re
import unicodedata

from .film_stage import load_asset, load_data

# ---------------------------------------------------------------- chữ
def norm(text):
    return unicodedata.normalize("NFC", (text or "")).lower()


def _count(text, words):
    s = norm(text)
    n = 0
    for w in words:
        n += len(re.findall(r"(?<!\w)" + re.escape(w) + r"(?!\w)", s))
    return n


INTERIOR_WORDS = (
    "trong nhà", "nhà dân", "căn nhà", "gian nhà", "ngôi nhà", "trong phòng", "trong buồng", "buồng",
    "cửa sổ", "khe cửa", "qua cửa", "khép cửa", "mở cửa", "bậc cửa", "ngưỡng cửa", "hiên", "mái hiên",
    "mặt bàn", "bên bàn", "trên bàn", "bàn gỗ", "bàn nhỏ", "bàn giấy", "án thư", "ngọn đèn", "đèn dầu",
    "chiếc đèn", "bên đèn", "ánh đèn", "đèn", "nến", "bếp", "gian bếp", "vách", "phên", "giường",
    "mái nhà", "mái", "trong lều", "trong cung", "trong điện", "chiếu", "giá sách", "kệ", "góc nhà",
    # bàn viết: cầm bút, nghiên mực, trang giấy là việc trong nhà
    "cầm bút", "đặt bút", "ngòi bút", "nghiên mực", "nghiên", "trang giấy", "ngừng viết", "đang viết",
)
EXTERIOR_WORDS = (
    "bờ sông", "mặt sông", "dòng sông", "dòng nước", "mặt nước", "ruộng", "cánh đồng", "đồng lúa",
    "rừng", "núi", "đèo", "chân trời", "bãi", "bến", "chợ", "đường đất", "trời rộng", "ngoài trời",
    "thuyền", "cổng thành", "tường thành", "thành lũy", "trại", "doanh trại", "sườn đồi", "đồi",
    "biển", "cửa biển", "sông", "gió", "mây", "phố", "đường làng",
    # đi lại trên sân (còn 'tiếng ngoài sân', 'nhìn sân' thì người vẫn có thể ở trong nhà)
    "giữa sân", "trên sân", "dọc sân", "vào sân", "ra sân", "khắp sân",
)
# chữ thời tiết trong 'light' (mây che nắng, gió…) tả trời ngoài cửa sổ cũng được: không tính là ngoại cảnh
WEATHER_WORDS = ("gió", "mây", "trời rộng")
LAMP_WORDS = ("đèn", "nến", "bếp lửa", "ánh lửa", "lửa bếp", "đuốc")
TOD_WORDS = {
    "night": ("đêm", "khuya", "trăng", "tối"),
    "dusk": ("hoàng hôn", "chiều", "xế", "tà dương", "chạng vạng"),
    "dawn": ("bình minh", "rạng sáng", "sớm mai", "hừng đông", "tờ mờ"),
}
# biến thể thường gặp của tài sản BC → chữ gợi ý trong cảnh
VARIANT_WORDS = {
    "lau": ("lau", "sậy", "bãi lau", "lau sậy"),
    "lang": ("làng", "xóm", "nhà dân", "mái nhà", "lũy tre", "ruộng", "bến làng", "người làng", "dân làng"),
    "calm": ("yên", "lặng", "êm", "bình yên"),
    "cho": ("chợ", "sạp", "phiên chợ"),
    "dem": ("đêm",),
}
# nội thất chung mượn cho cảnh đời thường trong nhà khi BC của cảnh chỉ có ngoại cảnh
GENERIC_INTERIOR = ("BC23", "variant", "noi_that")

_STD = {"ctx", "W", "H", "t", "cam_x", "layer", "tod", "w", "h"}


def setting_params(mod):
    """tham số biến thể mà draw(...) của tài sản BC nhận: {tên: [giá trị biết được]} (rỗng = mọi giá trị,
    [True, False] = cờ bật/tắt). Đọc chữ ký, hằng VARIANTS và các so sánh chuỗi trong mã."""
    if mod is None:
        return {}
    try:
        ps = inspect.signature(mod.draw).parameters
    except (TypeError, ValueError):
        return {}
    try:
        src = inspect.getsource(mod)
    except (OSError, TypeError):
        src = ""
    out = {}
    for i, (name, p) in enumerate(ps.items()):
        if i < 3 or name in _STD or p.kind in (p.VAR_POSITIONAL, p.VAR_KEYWORD):
            continue
        vals = []
        if name == "variant":
            v = getattr(mod, "VARIANTS", None)
            if isinstance(v, (tuple, list)):
                vals += [x for x in v if isinstance(x, str)]
        n = re.escape(name)
        vals += re.findall(r"\b" + n + r"\s*==\s*[\"'](\w+)[\"']", src)
        vals += re.findall(r"\b" + n + r"\s*\.startswith\(\s*[\"'](\w+)[\"']", src)
        for grp in re.findall(r"\b" + n + r"\s+in\s+\(([^)]*)\)", src):
            vals += re.findall(r"[\"'](\w+)[\"']", grp)
        if isinstance(p.default, bool) or (p.default is None and not vals and name not in ("variant",)):
            vals = [True, False]
        seen = []
        for x in vals:
            if x not in seen:
                seen.append(x)
        out[name] = seen
    return out


def interior_variant(params):
    for v in params.get("variant") or []:
        if isinstance(v, str) and v.startswith("noi"):
            return v
    return None


def scene_texts(scene_plan, literary_scene):
    """(chữ ánh sáng, chữ nhịp gộp) của cảnh."""
    sp, ls = scene_plan or {}, literary_scene or {}
    light = ls.get("light") or sp.get("source_light") or ""
    beats = [b.get("source_beat", "") or "" for b in sp.get("beats") or []]
    beats += [b if isinstance(b, str) else "" for b in ls.get("beats") or []]
    beats += [(b or {}).get("description", "") for b in ls.get("beat_timeline") or [] if isinstance(b, dict)]
    return light, " \n ".join(beats)


def has_dialogue(scene_plan, literary_scene, narrator="Ngọc Linh"):
    src = (scene_plan or {}).get("voice_cues") or (literary_scene or {}).get("lines") or []
    return any((c.get("speaker") or narrator) != narrator for c in src)


def tod_from_beats(light, beats):
    """giờ trong ngày suy từ chữ nhịp khi chữ ánh sáng không nói (None nếu không rõ)."""
    lo = norm(light)
    for words in TOD_WORDS.values():
        if any(w in lo for w in words):
            return None
    best, bn = None, 0
    for tod, words in TOD_WORDS.items():
        n = _count(beats, words)
        if n > bn:
            best, bn = tod, n
    return best if bn >= 2 else None


def choose_stage(sid, scene_plan, literary_scene, battle=False):
    """→ dict(sid, opts, borrowed, interior, reason, light_extra). Luật chung, không bảng theo cảnh."""
    info = load_data("settings").get(sid, {})
    mod, _ = load_asset("settings", sid)
    params = setting_params(mod)
    light, beats = scene_texts(scene_plan, literary_scene)
    label = norm((literary_scene or {}).get("label") or (scene_plan or {}).get("label") or "")
    talk = has_dialogue(scene_plan, literary_scene)
    s_int = 2 * _count(light, INTERIOR_WORDS) + _count(beats, INTERIOR_WORDS)
    s_ext = 2 * _count(light, tuple(w for w in EXTERIOR_WORDS if w not in WEATHER_WORDS)) + \
        _count(beats, EXTERIOR_WORDS)
    kind, preset = info.get("loai", ""), info.get("preset", "")
    native_inside = kind == "Nội cảnh" or preset in ("palace", "temple", "tomb")
    domestic = (label == "dramatization" or talk) and s_int >= 2 and s_int > s_ext
    tod_extra = tod_from_beats(light, beats)
    extra = {"night": "đêm", "dusk": "chiều", "dawn": "bình minh"}.get(tod_extra, "")
    lamp = any(w in norm(light) for w in LAMP_WORDS) or _count(beats, LAMP_WORDS) >= 2
    out = dict(sid=sid, opts={}, borrowed=False, interior=native_inside, reason="", light_extra=extra)
    iv = interior_variant(params)
    if domestic and not native_inside:
        if iv:
            out["opts"] = {"variant": iv}
            out["interior"] = True
            out["reason"] = f"trong nhà (điểm {s_int}>{s_ext}) → {sid} variant={iv}"
        else:
            gid, gk, gv = GENERIC_INTERIOR
            gmod, _ = load_asset("settings", gid)
            if gv in (setting_params(gmod).get(gk) or []):
                out.update(sid=gid, opts={gk: gv}, borrowed=True, interior=True,
                           reason=f"trong nhà (điểm {s_int}>{s_ext}), {sid} không có nội cảnh → mượn {gid} {gv}")
                params = setting_params(gmod)
        if out["interior"] and "den" in params and lamp:
            out["opts"]["den"] = True
        if out["interior"]:
            return out
    # ngoại cảnh: biến thể theo chữ; tài sản công bố VARIANTS (mặc định = cảnh trận) → luôn chọn một biến thể
    vals = [v for v in params.get("variant") or [] if isinstance(v, str) and not v.startswith("noi")]
    if vals:
        text = light + " \n " + beats
        score = {v: _count(text, VARIANT_WORDS.get(v, (v,))) for v in vals}
        best = max(vals, key=lambda v: (score[v], -vals.index(v)))
        declared = isinstance(getattr(mod, "VARIANTS", None), (tuple, list))
        if score[best] > 0 or (declared and not battle):
            out["opts"] = {"variant": best}
            out["reason"] = f"biến thể {best} (khớp {score[best]} chữ)" if score[best] else f"biến thể mặc định {best}"
    return out


# ---------------------------------------------------------------- đồ họa của nhịp
MAP_RE = re.compile(r"(bản đồ|sơ đồ|lược đồ|họa đồ)")
TL_WORDS = ("trục năm", "trục thời gian", "dòng thời gian", "niên biểu", "bảng năm", "sơ đồ thời gian",
            "thẻ mốc", "mốc năm", "mốc")
_NEG = re.compile(r"(không|chẳng|chưa|tránh|bỏ)\s+(?:\S+\s+){0,2}$")


def beat_graphic(text):
    """'map' | 'timeline' | None cho chữ một nhịp đạo diễn."""
    s = norm(text)
    if any(w in s for w in ("sơ đồ thời gian", "sơ đồ năm", "bản đồ thời gian")):
        return "timeline"
    for m in MAP_RE.finditer(s):
        if not _NEG.search(s[:m.start()][-40:]):
            return "map"
    for w in TL_WORDS:
        for m in re.finditer(r"(?<!\w)" + re.escape(w) + r"(?!\w)", s):
            if not _NEG.search(s[:m.start()][-40:]):
                return "timeline"
    return None


def window_preset(mod, scene_id, t0, t1):
    """META["scene_windows"] của tài sản đồ họa: {cảnh: [[đầu_s, cuối_s] hoặc [đầu_s, cuối_s, preset]]} theo giây
    phim. Trả (True, preset|None) khi một cửa sổ phủ quá nửa nhịp [t0, t1], không thì (False, None)."""
    if mod is None:
        return False, None
    wins = ((getattr(mod, "META", {}) or {}).get("scene_windows") or {}).get(scene_id) or []
    dur = max(1e-6, t1 - t0)
    for w in wins:
        try:
            a, b = float(w[0]), float(w[1])
        except (TypeError, ValueError, IndexError):
            continue
        if min(b, t1) - max(a, t0) > 0.5 * dur:
            return True, (w[2] if len(w) > 2 else None)
    return False, None


def window_span(mod, scene_id, t0, t1):
    """(đầu_s, cuối_s) của cửa sổ META.scene_windows phủ quá nửa nhịp [t0, t1], hoặc None. Bản đồ khai một
    cửa sổ trải nhiều nhịp thì chạy liền một mạch theo cửa sổ, không vẽ lại từ đầu ở mỗi nhịp."""
    if mod is None:
        return None
    wins = ((getattr(mod, "META", {}) or {}).get("scene_windows") or {}).get(scene_id) or []
    dur = max(1e-6, t1 - t0)
    for w in wins:
        try:
            a, b = float(w[0]), float(w[1])
        except (TypeError, ValueError, IndexError):
            continue
        if min(b, t1) - max(a, t0) > 0.5 * dur:
            return a, b
    return None


def pick_preset(mod, scene_id, text=""):
    """preset của tài sản đồ họa cho cảnh: META.scene_presets → chữ trùng tựa preset → preset đầu."""
    meta = getattr(mod, "META", {}) or {}
    presets = list(meta.get("presets") or [])
    specs = getattr(mod, "SPECS", None)
    if not presets and isinstance(specs, dict):
        presets = list(specs.keys())
    sp = meta.get("scene_presets") or {}
    if isinstance(sp, dict) and sp.get(scene_id) and (not presets or sp[scene_id] in presets):
        return sp[scene_id], "scene_presets"
    if not presets:
        return None, "none"
    low = norm(text)
    titles = meta.get("titles") or {}

    def score(n):
        title = norm(str((specs or {}).get(n, {}).get("title", "") if isinstance(specs, dict) else "")
                     or titles.get(n, "") or n.replace("_", " "))
        return sum(1 for w in re.findall(r"\w+", title) if len(w) > 2 and w in low)
    best = max(presets, key=lambda n: (score(n), -presets.index(n)))
    return best, ("title" if score(best) else "first")


def accepts(func, name):
    try:
        ps = inspect.signature(func).parameters
    except (TypeError, ValueError):
        return False
    return name in ps or any(p.kind == p.VAR_KEYWORD for p in ps.values())


# ---------------------------------------------------------------- vai quần chúng
FEMALE = ("mẹ", "chị", "bà", "cô", "vợ", "thím", "mợ", "dì", "nàng", "nữ", "gái", "má", "u")
ELDER = ("cha", "bố", "ông", "bác", "lão", "già", "cụ", "thầy", "bà")
CHILD = ("con", "cháu", "bé", "trẻ", "nhỏ")
KIN = ("mẹ", "cha", "bố", "con", "cháu", "chị", "em", "anh", "bà", "ông", "bác", "cô", "chú", "thầy", "trò")


def role_look(name):
    """{'female','elder','child'} cờ từ tên vai (vd 'Chị thợ may', 'Con', 'Cha')."""
    ws = re.findall(r"\w+", norm(name))
    first = ws[0] if ws else ""
    return dict(female=first in FEMALE or any(w in ("nữ", "gái", "vợ") for w in ws),
                elder=first in ELDER, child=first in CHILD and len(ws) <= 2)


def self_terms(text):
    """từ xưng hô đứng đầu câu (thường là tự xưng) và từ gọi người kia ('thưa X', 'X ạ/ơi')."""
    s = norm(text)
    selfs, others = [], []
    for sent in re.split(r"[.!?…]+", s):
        ws = re.findall(r"\w+", sent)
        if not ws:
            continue
        w0 = ws[0]
        if w0 in KIN and not (len(ws) > 1 and ws[1] in ("ơi", "ạ", "à", "nhìn", "xem", "đừng", "nghe")):
            selfs.append(w0)
    for m in re.finditer(r"thưa\s+(\w+)|(\w+)\s+(?:ạ|ơi)\b", s):
        w = m.group(1) or m.group(2)
        if w in KIN:
            others.append(w)
    for m in re.finditer(r"^(\w+)\s+(?:nhìn|xem|đừng|nghe)\b", s):
        if m.group(1) in KIN:
            others.append(m.group(1))
    return selfs, others


def anon_speakers(texts, beats_text=""):
    """gán lời 'Quân lính' không có cast_role cho hai người vô danh A/B (luân phiên, sửa theo xưng hô).
    → (gán [0|1 cho từng lời], {0: tên vai suy ra, 1: …})"""
    n = len(texts)
    pairs = [self_terms(t) for t in texts]
    # cặp vai theo chữ nhịp (vd 'Mẹ gói đồ / Con cầm rổ' → mẹ, con)
    order = []
    for w in re.findall(r"\w+", norm(beats_text)):
        if w in KIN and w not in order:
            order.append(w)
    names = {0: None, 1: None}
    assign = [i % 2 for i in range(n)]
    # xưng hô đầu lời đầu tiên của mỗi phía
    for i, (selfs, others) in enumerate(pairs):
        side = assign[i]
        if names[side] is None and selfs:
            names[side] = selfs[0]
        if names[1 - side] is None and others:
            names[1 - side] = others[0]
    # cùng một tên ở hai phía → bỏ phía sau
    if names[0] and names[0] == names[1]:
        names[1] = None
    if names[1] is None and names[0] and order:
        rest = [w for w in order if w != names[0]]
        names[1] = rest[0] if rest else None
    if names[0] is None and names[1] and order:
        rest = [w for w in order if w != names[1]]
        names[0] = rest[0] if rest else None
    return assign, names


def is_shout(text, dur):
    words = re.findall(r"\w+", text or "")
    return dur <= 4.0 and len(words) <= 8
