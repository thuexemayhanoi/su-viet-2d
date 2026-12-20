# -*- coding: utf-8 -*-
"""Giọng VieNeu-TTS v3 Turbo cho MC và vai diễn (tools/film_build.py).

- MC duy nhất: "Ngọc Linh" (docs/MC_VOICE_GUIDE.md). Giọng này KHÔNG cấp cho vai nào khác.
- Vai (NVxxx, "Quân lính", cast_role) lấy giọng preset khác của VieNeu v3turbo; không dùng TTS nào ngoài VieNeu.
- Bảng CAST_TABLE bên dưới được đóng băng (sinh một lần bằng `python tools/film_cast.py --freeze`) để một nhân vật
  giữ cùng một giọng qua mọi phim, kể cả khi kịch bản thêm vai mới. Vai chưa có trong bảng được gán tất định
  bằng cùng thuật toán, tránh trùng giọng với vai cùng cảnh/cùng phim đã có trong bảng.
- Giới tính suy từ data/characters.json (xuất từ Excel): tên/vai trò có dấu hiệu nữ → nhóm giọng nữ.
"""
import glob
import hashlib
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
NARRATOR = "Ngọc Linh"
# "Adam bựa" là giọng hài, không hợp phim sử; "Ngọc Linh" dành riêng cho MC.
RESERVED = {NARRATOR, "Adam bựa"}
MALE_POOL = ["Thiện Minh", "Thiền Tâm Đức", "Thanh Bình", "Hải Đăng", "Phạm Tuyên", "Xuân Vĩnh", "Quốc Tuấn",
             "Minh Đức", "Quang Sơn", "Thái Sơn", "Đức Trí", "Minh Triết", "Adam"]
FEMALE_POOL = ["Ngọc Huyền", "Đoan Trang", "Quỳnh Anh", "Trúc Ly", "Mai Anh", "Ngọc Trân", "Thục Đoan",
               "Mỹ Duyên", "Kim Thanh", "Thùy Dung"]
# chọn tay cho vài vai chính (giữ nguyên khi đóng băng lại)
OVERRIDES = {
    "NV054": "Thiện Minh",       # Ngô Quyền: nam, kể chuyện, điềm tĩnh
    "NV057": "Thiền Tâm Đức",    # Lão ngư Bạch Đằng: giọng trầm lớn tuổi
    "NV058": "Hải Đăng",         # Trinh sát Bạch Đằng: nam trẻ tự nhiên
    "NV055": "Đoan Trang",       # Dương hậu
    "Quân lính": "Phạm Tuyên",
}
FEMALE_ROLE_SUFFIX = ("_CHI", "_ME", "_BA", "_CO", "_VO", "_NU", "_GAI")

# --- bảng đóng băng: sinh bằng `python tools/film_cast.py --freeze` (không sửa tay trừ khi chủ dự án đổi vai) ---
CAST_TABLE = {
    "BAC_HA_CHA": "Đức Trí",  # BAC_HA_CHA (nam)
    "BAC_HA_CON": "Quốc Tuấn",  # BAC_HA_CON (nam)
    "NV001": "Minh Đức",  # An Dương Vương (Thục Phán) (nam)
    "NV002": "Minh Triết",  # Cao Lỗ (nam)
    "NV003": "Ngọc Huyền",  # Mỵ Châu (nữ)
    "NV004": "Thiền Tâm Đức",  # Trọng Thủy (nam)
    "NV006": "Thanh Bình",  # Rùa vàng Kim Quy (nam)
    "NV007": "Xuân Vĩnh",  # Lạc tướng Cổ Loa (nam)
    "NV008": "Thục Đoan",  # Trưng Trắc (nữ)
    "NV009": "Mai Anh",  # Trưng Nhị (nữ)
    "NV010": "Đức Trí",  # Thi Sách (nam)
    "NV011": "Trúc Ly",  # Bà Man Thiện (nữ)
    "NV016": "Mỹ Duyên",  # Lê Chân (nữ)
    "NV017": "Đoan Trang",  # Thánh Thiên (nữ)
    "NV018": "Ngọc Trân",  # Bát Nàn (nữ)
    "NV021": "Ngọc Trân",  # Bà Triệu (Triệu Thị Trinh) (nữ)
    "NV022": "Hải Đăng",  # Triệu Quốc Đạt (nam)
    "NV024": "Đức Trí",  # Nghĩa binh núi Nưa (nam)
    "NV025": "Quang Sơn",  # Lý Nam Đế (Lý Bí) (nam)
    "NV026": "Thanh Bình",  # Tinh Thiều (nam)
    "NV027": "Thiền Tâm Đức",  # Phạm Tu (nam)
    "NV028": "Quốc Tuấn",  # Triệu Túc (nam)
    "NV029": "Thái Sơn",  # Triệu Quang Phục (nam)
    "NV030": "Xuân Vĩnh",  # Lý Thiên Bảo (nam)
    "NV036": "Thiện Minh",  # Mai Thúc Loan (Mai Hắc Đế) (nam)
    "NV037": "Hải Đăng",  # Phùng Hưng (nam)
    "NV038": "Đức Trí",  # Phùng Hải (nam)
    "NV039": "Minh Triết",  # Phùng An (nam)
    "NV040": "Thái Sơn",  # Đỗ Anh Hàn (nam)
    "NV043": "Quang Sơn",  # Phu gánh vải (nam)
    "NV044": "Xuân Vĩnh",  # Khúc Thừa Dụ (nam)
    "NV045": "Minh Đức",  # Khúc Hạo (nam)
    "NV046": "Thanh Bình",  # Khúc Thừa Mỹ (nam)
    "NV048": "Hải Đăng",  # Dương Đình Nghệ (nam)
    "NV050": "Minh Đức",  # Đinh Công Trứ (nam)
    "NV054": "Thiện Minh",  # Ngô Quyền (nam)
    "NV055": "Đoan Trang",  # Dương hậu (nữ)
    "NV057": "Thiền Tâm Đức",  # Lão ngư Bạch Đằng (nam)
    "NV058": "Hải Đăng",  # Trinh sát Bạch Đằng (nam)
    "NV059": "Quốc Tuấn",  # Lê Hoàn (Lê Đại Hành) (nam)
    "NV060": "Quỳnh Anh",  # Thái hậu Dương Vân Nga (nữ)
    "NV062": "Phạm Tuyên",  # Đinh Toàn (nam)
    "NV063": "Minh Đức",  # Đinh Điền (nam)
    "NV064": "Quang Sơn",  # Nguyễn Bặc (nam)
    "NV065": "Adam",  # Phạm Cự Lượng (nam)
    "NV071": "Adam",  # Lý Thường Kiệt (nam)
    "NV072": "Thiền Tâm Đức",  # Tông Đản (nam)
    "NV075": "Minh Triết",  # Lý Kế Nguyên (nam)
    "NV076": "Thái Sơn",  # Hoàng tử Hoằng Chân (nam)
    "NV077": "Hải Đăng",  # Hoàng tử Chiêu Văn (nam)
    "NV078": "Thiện Minh",  # Thân Cảnh Phúc (nam)
    "NV087": "Minh Triết",  # Trần Thái Tông (nam)
    "NV089": "Thiền Tâm Đức",  # Lê Phụ Trần (nam)
    "NV090": "Quang Sơn",  # Trần Thánh Tông (nam)
    "NV091": "Thái Sơn",  # Trần Nhân Tông (nam)
    "NV092": "Thanh Bình",  # Trần Hưng Đạo (Trần Quốc Tuấn) (nam)
    "NV093": "Minh Triết",  # Trần Quang Khải (nam)
    "NV094": "Đức Trí",  # Trần Nhật Duật (nam)
    "NV095": "Adam",  # Trần Quốc Toản (nam)
    "NV096": "Xuân Vĩnh",  # Trần Bình Trọng (nam)
    "NV097": "Minh Đức",  # Trần Khánh Dư (nam)
    "NV101": "Quốc Tuấn",  # Nguyễn Khoái (nam)
    "NV102": "Adam",  # Đỗ Hành (nam)
    "NV106": "Quốc Tuấn",  # Triệu Trung (nam)
    "NV107": "Thiện Minh",  # Bô lão Diên Hồng (nam)
    "NV122": "Xuân Vĩnh",  # Hồ Quý Ly (nam)
    "NV123": "Quang Sơn",  # Hồ Nguyên Trừng (nam)
    "NV129": "Thanh Bình",  # Giản Định Đế (Trần Ngỗi) (nam)
    "NV130": "Hải Đăng",  # Đặng Tất (nam)
    "NV131": "Quốc Tuấn",  # Nguyễn Cảnh Chân (nam)
    "NV132": "Quốc Tuấn",  # Trùng Quang Đế (Trần Quý Khoáng) (nam)
    "NV133": "Quang Sơn",  # Đặng Dung (nam)
    "NV134": "Adam",  # Nguyễn Cảnh Dị (nam)
    "NV136": "Minh Triết",  # Lê Lợi (nam)
    "NV137": "Thái Sơn",  # Nguyễn Trãi (nam)
    "NV138": "Thanh Bình",  # Lê Lai (nam)
    "NV139": "Đức Trí",  # Nguyễn Chích (nam)
    "NV140": "Xuân Vĩnh",  # Lê Sát (nam)
    "NV141": "Hải Đăng",  # Lê Ngân (nam)
    "NV142": "Thanh Bình",  # Trần Nguyên Hãn (nam)
    "NV143": "Đức Trí",  # Nguyễn Xí (nam)
    "NV144": "Minh Triết",  # Đinh Lễ (nam)
    "NV145": "Thiền Tâm Đức",  # Lê Văn An (nam)
    "NV146": "Adam",  # Lê Thạch (nam)
    "NV147": "Thiện Minh",  # Lý Triện (nam)
    "NV148": "Quang Sơn",  # Phạm Văn Xảo (nam)
    "NV149": "Thiện Minh",  # Lưu Nhân Chú (nam)
    "NV150": "Minh Đức",  # Trần Lựu (nam)
    "NV163": "Thiện Minh",  # Nguyễn Nhạc (nam)
    "NV164": "Xuân Vĩnh",  # Nguyễn Huệ (Quang Trung) (nam)
    "NV166": "Minh Đức",  # Ngô Thì Nhậm (nam)
    "NV170": "Phạm Tuyên",  # Ngô Văn Sở (nam)
    "P46_CHI": "Kim Thanh",  # P46_CHI (nữ)
    "P46_EM": "Thái Sơn",  # P46_EM (nam)
    "P47_CON": "Adam",  # P47_CON (nam)
    "P47_ME": "Thùy Dung",  # P47_ME (nữ)
    "Quân lính": "Phạm Tuyên",  # Quân lính (nam)
}
# --- hết bảng ---


def load_characters():
    p = os.path.join(ROOT, "data", "characters.json")
    if not os.path.exists(p):
        return {}
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def is_female(key, chars=None, cast_role=None):
    if cast_role:
        return str(cast_role).upper().endswith(FEMALE_ROLE_SUFFIX)
    c = (chars if chars is not None else load_characters()).get(key)
    if not c:
        return False
    ten = (c.get("ten") or "").strip()
    vai = (c.get("vai_tro") or "").strip().lower()
    if ten.startswith(("Bà ", "Cô ", "Công chúa", "Thái hậu", "Hoàng hậu", "Mỵ ")) or ten.endswith(" hậu") or " Thị " in f" {ten} ":
        return True
    if vai.startswith(("nữ", "công chúa", "thái hậu", "hoàng hậu", "mẹ", "vợ", "phu nhân", "cung nữ", "hoàng phi")):
        return True
    return any(w in vai for w in ("nữ tướng", "nữ vương", "nữ chủ tướng", "nữ anh hùng"))


def speaker_key(speaker, cast_role=None):
    """khóa giọng: cast_role nếu có (vai quần chúng có tên riêng), còn lại là mã NV/tên người nói."""
    return str(cast_role) if cast_role else str(speaker)


def corpus_speakers(root=ROOT):
    """{key: {"cues": n, "scenes": set, "films": set, "cast_role": ...}} từ kế hoạch đạo diễn (films + battles)."""
    film_of_battle = {}
    for f in sorted(glob.glob(os.path.join(root, "screenplay", "director", "films", "P*.json"))):
        d = json.load(open(f, encoding="utf-8"))
        for s in d["scenes"]:
            if s.get("battle_ref"):
                film_of_battle.setdefault(s["battle_ref"], set()).add(d["id"])
    out = {}
    files = sorted(glob.glob(os.path.join(root, "screenplay", "director", "films", "P*.json"))) + \
        sorted(glob.glob(os.path.join(root, "screenplay", "director", "battles", "T*.json")))
    for f in files:
        d = json.load(open(f, encoding="utf-8"))
        films = {d["id"]} if d["id"].startswith("P") else set(film_of_battle.get(d["id"], ())) | {d["id"]}
        for s in d["scenes"]:
            for v in s.get("voice_cues", []):
                if v["speaker"] == NARRATOR:
                    continue
                k = speaker_key(v["speaker"], v.get("cast_role"))
                e = out.setdefault(k, {"cues": 0, "scenes": set(), "films": set(), "cast_role": v.get("cast_role")})
                e["cues"] += 1
                e["scenes"].add(s["id"])
                e["films"] |= films
    return out


def assign(speakers, chars=None, fixed=None):
    """gán giọng tất định: giữ `fixed`, rồi lần lượt (nhiều cue trước) chọn giọng ít trùng nhất với vai cùng cảnh
    (nặng) / cùng phim (nhẹ) trong nhóm giới tính. Trả về {key: voice}."""
    chars = load_characters() if chars is None else chars
    table = dict(fixed or {})
    for k, v in OVERRIDES.items():
        if k in speakers and k not in table:
            table[k] = v
    order = sorted((k for k in speakers if k not in table), key=lambda k: (-speakers[k]["cues"], k))
    usage = {}
    for v in table.values():
        usage[v] = usage.get(v, 0) + 1
    for k in order:
        info = speakers[k]
        pool = FEMALE_POOL if is_female(k, chars, info.get("cast_role")) else MALE_POOL
        best = None
        for rank, voice in enumerate(pool):
            scene_hits = film_hits = 0
            for o, ov in table.items():
                if ov != voice or o not in speakers:
                    continue
                if info["scenes"] & speakers[o]["scenes"]:
                    scene_hits += 1
                if info["films"] & speakers[o]["films"]:
                    film_hits += 1
            h = int(hashlib.sha256(f"{k}|{voice}".encode()).hexdigest()[:6], 16) / 16 ** 6
            cost = scene_hits * 100 + film_hits * 5 + usage.get(voice, 0) * 0.2 + h * 0.1
            if best is None or cost < best[0]:
                best = (cost, voice)
        table[k] = best[1]
        usage[best[1]] = usage.get(best[1], 0) + 1
    return table


_CACHE = {}


def voice_for(speaker, cast_role=None, root=ROOT):
    """giọng VieNeu cho một người nói. MC → "Ngọc Linh". Vai → CAST_TABLE, rồi gán tất định nếu chưa có."""
    if speaker == NARRATOR and not cast_role:
        return NARRATOR
    k = speaker_key(speaker, cast_role)
    if k in CAST_TABLE:
        return CAST_TABLE[k]
    if k in OVERRIDES:
        return OVERRIDES[k]
    if "table" not in _CACHE:
        sp = corpus_speakers(root)
        _CACHE["speakers"] = sp
        _CACHE["table"] = assign(sp, fixed=CAST_TABLE)
    t = _CACHE["table"]
    if k not in t:     # người nói không có trong kế hoạch đạo diễn (ví dụ dữ liệu thử): gán riêng, vẫn tất định
        sp = dict(_CACHE["speakers"])
        sp[k] = {"cues": 0, "scenes": set(), "films": set(), "cast_role": cast_role}
        t[k] = assign(sp, fixed=t)[k]
    v = t[k]
    assert v not in RESERVED, f"giọng {v} dành riêng, không cấp cho vai {k}"
    return v


def freeze():
    """in lại khối CAST_TABLE cho toàn bộ kịch bản hiện có (giữ các mục cũ)."""
    sp = corpus_speakers()
    t = assign(sp, fixed=CAST_TABLE)
    chars = load_characters()
    lines = ["CAST_TABLE = {"]
    for k in sorted(t):
        name = (chars.get(k) or {}).get("ten") or (sp.get(k) or {}).get("cast_role") or k
        g = "nữ" if is_female(k, chars, (sp.get(k) or {}).get("cast_role")) else "nam"
        lines.append(f"    {json.dumps(k, ensure_ascii=False)}: {json.dumps(t[k], ensure_ascii=False)},  # {name} ({g})")
    lines.append("}")
    return "\n".join(lines)


if __name__ == "__main__":
    if "--freeze" in sys.argv:
        block = freeze()
        p = os.path.abspath(__file__)
        src = open(p, encoding="utf-8").read()
        a = src.index("CAST_TABLE = {")
        b = src.index("# --- hết bảng ---")
        src = src[:a] + block + "\n" + src[b:]
        open(p, "w", encoding="utf-8").write(src)
        print(block)
    else:
        sp = corpus_speakers()
        for k in sorted(sp):
            print(k, voice_for(k, sp[k].get("cast_role")), sp[k]["cues"], len(sp[k]["films"]))
