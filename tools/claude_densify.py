#!/usr/bin/env python3
"""Làm dày lời thoại và lời dẫn bằng Claude API (Message Batches, giá 50%).

KHÔNG chạy trực tiếp lệnh `submit`: chỉ gọi qua đầu mối `tools/api_budget.py densify-submit`,
nơi tính phần còn lại tới mức dừng (trừ cả tiền giữ chỗ của lô chưa thu). Các lệnh khác không tốn tiền.

    python3 tools/claude_densify.py prompt P01            # xem yêu cầu sẽ gửi (không gọi API)
    python3 tools/api_budget.py densify-submit -- P01 P02 T01   # gửi một lô (qua đầu mối)
    python3 tools/api_budget.py densify-submit -- --pending      # gửi mọi mục chưa đạt, vừa ngân sách
    python3 tools/claude_densify.py collect                # thu kết quả, ghi sổ chi, áp vào kịch bản
    python3 tools/claude_densify.py status

Cách làm: code tìm các khe trống giữa các câu sẵn có và tính số từ cần cho mỗi khe; model chỉ viết câu
(người nói + lời) cho từng khe, code tự đặt giờ (khung = số từ / 3,1, nghỉ chia đều). Câu cũ giữ nguyên.
Câu vi phạm (người nói lạ, chữ số, từ cấm, từ hiện đại trong thoại, thiếu nhãn truyền thuyết) bị loại từng câu;
cảnh còn thiếu lời sẽ được lấp ở vòng sau (`--pending`). Quy tắc nội dung: docs/production/DENSIFY_SPEC.md.
Mỗi tệp được chia thành nhiều yêu cầu theo cảnh (≤ DENSIFY_PART_WORDS từ mục tiêu, mặc định 1100) để phần
nghĩ và đầu ra không vượt max_tokens; kết quả bị cắt cụt vẫn dùng được các khe trọn vẹn (salvage).
Mức nghĩ: biến môi trường DENSIFY_EFFORT (mặc định low).
"""
import argparse
import datetime
import json
import math
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import speech_coverage as SC  # noqa: E402

STATE = os.path.join(ROOT, "bible", "api_densify_state.json")   # lô đã gửi, tiền giữ chỗ, mục đã thu
SPEND = os.path.join(ROOT, "bible", "api_spend.json")
OUT = os.path.join(ROOT, "out", "densify")
MODEL = "claude-opus-5-5"
# USD / 1 triệu token ở giá batch (50% giá thường): vào, ra, ghi cache, đọc cache
BATCH_PRICE = {"claude-opus-5-5": (2.00, 10.00, 4.00, 0.10)}
MAX_TOKENS = {"film": 48000, "battle": 24000}
NARRATOR = "Ngọc Linh"
FICTION = "hư cấu nghệ thuật"
TARGET_SCENE = {"film": 0.60, "battle": 0.50}      # nhắm cao hơn ngưỡng để còn biên
MODERN = ["quyền tự quyết", "chiến lược", "kế hoạch tác chiến", "hệ thống", " ok", "okay", "tâm lý",
          "chính trị gia", "dân chủ", "công nghệ", "hiện đại", "phân tích"]
GORE = ["máu", "xác chết", "đầu lâu", "chặt đầu", "chém đầu", "mổ bụng", "tự vẫn", "tự sát", "thây"]
LEGEND = ["truyền thuyết", "tương truyền", "theo truyện", "chuyện kể", "dân gian kể", "huyền thoại"]


def jload(p):
    return json.load(open(p, encoding="utf-8"))


def jdump(obj, p):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")


def state():
    return jload(STATE) if os.path.exists(STATE) else {"batches": []}


def pending_reserve(st=None):
    st = st or state()
    return round(sum(v for b in st["batches"] for cid, v in b["reserve"].items() if cid not in b["collected"]), 4)


def kind_of(i):
    return "film" if i.startswith("P") else "battle"


# ---------------------------------------------------------------- yêu cầu
# Cách làm: code tìm các KHE trống trong mỗi cảnh (giữa các câu sẵn có) và tính số từ cần cho mỗi khe.
# Model chỉ viết câu (người nói + lời) cho từng khe; code tự đặt giờ, nên model không phải tính toán.
SYSTEM = """Bạn là biên kịch phim tài liệu – chính kịch lịch sử Việt Nam cho series hoạt hình 2D "Sử Việt 2D".
Việc của bạn: viết thêm câu thoại và câu dẫn để lấp các KHE trống trong kịch bản, để lời nói phủ đủ thời lượng,
và tuyệt đối không bịa sử liệu.

CÁCH LÀM
- Mỗi cảnh cho sẵn dòng thời gian: các câu đã có (giữ nguyên) xen với các khe cần viết, kèm hình (beats) theo giây.
- Với mỗi khe: viết các câu theo đúng thứ tự sẽ nói. Tổng số từ của khe nằm trong khoảng "tu" cho sẵn
  (từ = âm tiết tách bằng dấu cách). Không viết quá cận trên. Máy tự đặt giờ, bạn KHÔNG ghi giờ.
- Câu đầu khe nối mạch với câu ngay trước khe, câu cuối khe dẫn được sang câu ngay sau khe.
  Nội dung khe bám hình đang chiếu trong khoảng giờ của khe.
- Mỗi câu thoại 4–28 từ. Mỗi câu dẫn 10–40 từ. Khe dài thì chia nhiều câu, có đối đáp.
- Không cần trả mọi khe nếu khe đó không hợp có lời (ví dụ khoảnh khắc lặng có chủ ý), nhưng cảnh vẫn phải đủ lời.

NGƯỜI NÓI VÀ NHÃN
- Lời dẫn: speaker "Ngọc Linh" (tên preset giọng, MC duy nhất). Trong chữ được ĐỌC, không bao giờ viết "Ngọc Linh";
  khi người kể tự xưng hay nhắc chính mình, dùng "Sử Việt" (ví dụ "Sử Việt mời các bạn…", "cùng Sử Việt").
- Thoại: speaker chỉ được lấy trong danh sách "người nói được phép" của tệp (ghi đúng mã). Không tạo người nói mới.
  Thoại là hư cấu nghệ thuật; máy tự gắn nhãn.

CHỐNG BỊA SỬ LIỆU (quan trọng nhất)
- Lời dẫn chỉ được nêu sự kiện có trong: lời dẫn sẵn có, context, outcome, historical_limits của tệp, và phạm vi
  (scope) các nguồn được liệt kê. Được diễn giải, nối ý, giải thích nguyên nhân – hệ quả đã có trong các trường đó,
  mô tả điều đang hiện trên hình, nói rõ giới hạn của nguồn.
- KHÔNG thêm con số mới (quân số, ngày tháng, năm, khoảng cách, số thuyền), KHÔNG thêm nhân vật lịch sử mới,
  KHÔNG thêm địa danh mới, KHÔNG đặt lời nguyên văn nếu nguồn không chép.
- Điều chưa chắc: nói rõ "sử chưa ghi rõ", "có ý kiến cho rằng", "nhiều nhà nghiên cứu cho rằng".
- Cảnh có nhãn "tradition": MỖI câu dẫn trong cảnh đó phải chứa chữ "truyền thuyết" hoặc "tương truyền".
  Cảnh "uncertain": nói rõ là chưa chắc.
- Tuân thủ tuyệt đối historical_limits của tệp.
- Không mô tả máu, xác, chém giết, tự hại, cái chết bạo lực. Kết quả trận nói ở mức sử chép, không tả cảnh chết.
- Lời dẫn gọi bên kia trung tính ("quân Nam Hán", "quân Tống", "quân Nguyên"…); thoại nhân vật được nói "giặc".
- Không dùng chữ số ở bất cứ đâu: năm và số viết bằng chữ ("năm chín trăm ba mươi tám").
- Không viết câu đính chính kiểu "cảnh này là hư cấu" (khung hình đã có nhãn).

NỘI DUNG NÊN VIẾT
- Thoại: đời thường, cụ thể, đúng thời đại; nói về việc làm, gia đình, ruộng, sông, thời tiết, đồ ăn, nỗi lo,
  lời dặn, phản ứng với điều đang diễn ra trên hình. Câu ngắn, có đối đáp, có cảm xúc. Nhân vật không giảng sử,
  không nói điều lịch sử mà lời dẫn không có căn cứ. Tránh từ hiện đại (chiến lược, hệ thống, tâm lý, quyền tự quyết,
  kế hoạch tác chiến, ok…).
- Lời dẫn: giọng kể ấm, rõ, giải thích điều trên hình, bối cảnh, nguyên nhân, hệ quả, cách sử ghi và giới hạn nguồn.
  Một ý không nhắc quá hai lần trong cả tệp; không lặp lại câu đã có.
- Trận: nhịp ngắn hơn, có lời dẫn diễn biến theo nguồn và tiếng hô, lệnh ngắn của nhân vật.

ĐẦU RA
JSON đúng lược đồ. "slots": mỗi phần tử là một khe (id đúng như cho) với các câu theo thứ tự nói.
"pronunciation_add": tên riêng mới khó đọc (hoặc chuỗi rỗng). "note": tóm tắt ngắn đã làm gì.
"unsourced_claims": liệt kê mọi ý lịch sử bạn đưa vào mà KHÔNG có trong tư liệu được cấp (lý tưởng là rỗng)."""

SCHEMA = {
    "type": "object",
    "properties": {
        "slots": {"type": "array", "items": {
            "type": "object",
            "properties": {
                "id": {"type": "string"},
                "lines": {"type": "array", "items": {
                    "type": "object",
                    "properties": {"speaker": {"type": "string"}, "text": {"type": "string"}},
                    "required": ["speaker", "text"], "additionalProperties": False}}},
            "required": ["id", "lines"], "additionalProperties": False}},
        "pronunciation_add": {"type": "string"},
        "note": {"type": "string"},
        "unsourced_claims": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["slots", "pronunciation_add", "note", "unsourced_claims"],
    "additionalProperties": False,
}

def words(t):
    """số từ để tính khung: lấy số lớn hơn giữa cách đếm của speech_coverage và của screenplay_director
    (tách theo dấu cách, kể cả dấu gạch –)."""
    return max(SC.words(t), len(t.split()))


LEAD_SCENE = 1.0     # câu đầu cách đầu cảnh (giây)
PAD = 0.5            # cách câu trước / câu sau
SLOT_MIN = 4.5       # khe ngắn hơn thì bỏ qua
WIN_WPS = 3.1        # khung mỗi câu = số từ / 3,1 (speech_coverage báo nhanh khi > 3,25)


def allowed_speakers(d):
    sp = {NARRATOR}
    for sc in d["scenes"]:
        for ln in sc.get("lines", []):
            sp.add(ln["speaker"])
    for a in d.get("asset_ids", []) or []:
        if isinstance(a, str) and a.startswith("NV"):
            sp.add(a)
    roles = d.get("fictional_roles") or {}
    if roles:                     # tệp có vai hư cấu: thoại quần chúng phải gắn vai, không dùng "Quân lính" trơn
        sp.discard("Quân lính")
        sp.update(roles)
    return sp


def tight_end(l):
    """Khung gọn của câu có sẵn: đủ đọc ở 3,1 từ/s; phần khung thừa được nhường cho khe."""
    return min(float(l["end"]), float(l["start"]) + max(words(l["text"]) / WIN_WPS, 1.2))


def slots_of(item_id, d=None):
    """Khe trống từng cảnh: [{id, scene, s, e, words, prev, next}]. Số từ tính để cảnh đạt TARGET_SCENE
    và để khe dài không còn quãng lặng quá MAX_GAP_S."""
    k = kind_of(item_id)
    d = d or jload(SC.path_for(item_id))
    target, maxgap = TARGET_SCENE[k], SC.MAX_GAP_S[k]
    out = []
    for sc in d["scenes"]:
        if sc.get("battle_ref"):
            continue
        a, b = float(sc["start"]), float(sc["end"])
        lines = sorted(sc.get("lines", []), key=lambda x: float(x["start"]))
        speech = sum(min(b, float(l["start"]) + SC.words(l["text"]) / SC.RATE_WPS) - float(l["start"]) for l in lines)
        bounds, t, prev = [], a, None
        for l in lines:
            bounds.append((t + (LEAD_SCENE if prev is None else PAD), float(l["start"]) - PAD, prev, l))
            t, prev = max(t, tight_end(l)), l
        bounds.append((t + (LEAD_SCENE if prev is None else PAD), b - 0.3, prev, None))
        usable = [x for x in bounds if x[1] - x[0] >= SLOT_MIN]
        tot = sum(x[1] - x[0] for x in usable)
        if tot <= 0:
            continue
        f_scene = min(0.78, max(0.0, target * (b - a) - speech) / tot)
        for j, (s0, s1, p, n) in enumerate(usable):
            L = s1 - s0
            f = max(f_scene, 0.62) if L > maxgap - 5 else f_scene
            w = min(int(round(f * L * SC.RATE_WPS)), int(L * 2.9))
            if w < 4:
                continue
            out.append({"id": f"{sc['id']}#{j + 1}", "scene": sc["id"], "s": round(s0, 2), "e": round(s1, 2),
                        "words": w, "prev": p, "next": n})
    return out


def parts_of(item_id):
    """Chia các khe theo cảnh thành từng phần ≤ PART_WORDS từ mục tiêu."""
    parts, cur, cw, last = [], [], 0, None
    for s in slots_of(item_id):
        if cur and s["scene"] != last and cw + s["words"] > PART_WORDS:
            parts.append(cur)
            cur, cw = [], 0
        cur.append(s)
        cw += s["words"]
        last = s["scene"]
    if cur:
        parts.append(cur)
    return parts


def item_of(cid):
    return cid.rsplit("-", 1)[0].split("_p")[0]


def build_prompt(item_id, repair=None, part=None, part_no=None):
    k = kind_of(item_id)
    d = jload(SC.path_for(item_id))
    chars = jload(os.path.join(ROOT, "data", "characters.json"))
    sources = jload(os.path.join(ROOT, "screenplay", "sources.json"))
    sp = sorted(allowed_speakers(d))
    who = []
    roles = d.get("fictional_roles") or {}
    for s in sp:
        c = chars.get(s)
        if s in roles:
            who.append(f"- {s}: {roles[s].get('name', s)} (vai hư cấu của phim; ghi đúng mã {s})")
            continue
        who.append(f"- {s}: {c['ten']} — {c.get('vai_tro','')}, {c.get('phe','')}, {c.get('thoi_ky','')}" if c
                   else f"- {s}" + (" (MC dẫn chuyện)" if s == NARRATOR else " (vai quần chúng)"))
    src = []
    for sid in d.get("sources", []):
        s = sources.get(sid)
        if s:
            src.append(f"- {sid}: {s.get('title','')} ({s.get('publisher','')}). Phạm vi: {s.get('scope','')}")
    parts = [f"TỆP {item_id} ({'phim' if k == 'film' else 'trận'}): {d.get('title','')}",
             f"Thời lượng theo Matrix: {d.get('minutes')} phút."]
    for key in ("film", "context", "outcome", "historical_limits", "pronunciation", "visual_convention"):
        if d.get(key):
            parts.append(f"{key}: {d[key]}")
    parts.append("NGUỒN ĐƯỢC LIỆT KÊ:\n" + ("\n".join(src) or "(không có)"))
    parts.append("NGƯỜI NÓI ĐƯỢC PHÉP:\n" + "\n".join(who))
    slots = part if part is not None else slots_of(item_id, d)
    by_scene = {}
    for s in slots:
        by_scene.setdefault(s["scene"], []).append(s)
    blocks = []
    for sc in d["scenes"]:
        if sc.get("battle_ref") or sc["id"] not in by_scene:
            continue
        tl = [("line", float(l["start"]), l) for l in sc.get("lines", [])]
        tl += [("slot", s["s"], s) for s in by_scene[sc["id"]]]
        tl.sort(key=lambda x: (x[1], x[0] == "slot"))
        rows = []
        for kind, _, x in tl:
            if kind == "line":
                rows.append(f"  [câu có sẵn {x['start']}s] {x['speaker']}: {x['text']}")
            else:
                lo, hi = max(4, int(x["words"] * 0.85)), int(x["words"] * 1.12) + 1
                rows.append(f"  >>> KHE {x['id']} ({x['s']:.0f}–{x['e']:.0f}s): viết {lo}–{hi} từ")
        beats = sc.get("beat_timeline") or [{"description": b} for b in sc.get("beats", [])]
        bl = "; ".join((f"{b['start']:.0f}–{b['end']:.0f}s " if "start" in b else "") + b["description"] for b in beats)
        blocks.append(f"CẢNH {sc['id']} ({sc['start']}–{sc['end']}s, nhãn {sc.get('label')}, bối cảnh {sc.get('setting')}, "
                      f"máy {sc.get('camera')}, ánh sáng: {sc.get('light')}, âm thanh: {sc.get('audio_direction')})\n"
                      f"  Hình: {bl}\n" + "\n".join(rows))
    head = f"CÁC CẢNH CẦN LẤP ({len(slots)} khe"
    if part_no:
        head += f"; đây là phần {part_no[0]}/{part_no[1]} của tệp, các cảnh khác do lượt khác viết"
    parts.append(head + "):\n\n" + "\n\n".join(blocks))
    if repair:
        parts.append("LẦN TRƯỚC CÓ CÂU BỊ LOẠI VÌ:\n" + "\n".join(f"- {e}" for e in repair[:40])
                     + "\nTránh lặp lại các lỗi này.")
    parts.append("Hãy viết câu cho các khe theo đúng quy tắc. Trả JSON.")
    return "\n\n".join(parts)


EFFORT = os.environ.get("DENSIFY_EFFORT", "low")
PART_WORDS = int(os.environ.get("DENSIFY_PART_WORDS", "1100"))   # số từ mục tiêu tối đa mỗi yêu cầu
PART_MAX_TOKENS = 24000


def request_params(item_id, repair=None, part=None, part_no=None):
    k = kind_of(item_id)
    return {
        "model": MODEL,
        "max_tokens": PART_MAX_TOKENS if part is not None else MAX_TOKENS[k],
        "system": [{"type": "text", "text": SYSTEM, "cache_control": {"type": "ephemeral"}}],
        "messages": [{"role": "user", "content": build_prompt(item_id, repair, part, part_no)}],
        "output_config": {"effort": EFFORT, "format": {"type": "json_schema", "schema": SCHEMA}},
    }


def worst_cost(params):
    pin, pout, pcw, _ = BATCH_PRICE[params["model"]]
    txt = params["system"][0]["text"] + params["messages"][0]["content"]
    in_tok = len(txt) * 0.75 + 500           # ước lượng dư: tiếng Việt có dấu ~0,4–0,6 token/ký tự
    return (in_tok * pcw + params["max_tokens"] * pout) / 1e6


# ---------------------------------------------------------------- kiểm và áp
def check_line(sc, spk, t, sp):
    """trả lý do loại câu (hoặc None)."""
    low = t.lower()
    if spk not in sp:
        return f"người nói '{spk}' không được phép"
    if re.search(r"\d", t):
        return f"có chữ số: «{t[:60]}»"
    for w in GORE:
        if w in low:
            return f"từ cấm '{w}': «{t[:60]}»"
    if spk != NARRATOR:
        for w in MODERN:
            if w in f" {low}":
                return f"thoại có từ hiện đại '{w.strip()}': «{t[:60]}»"
    if spk == NARRATOR and sc.get("label") == "tradition" and not any(x in low for x in LEGEND):
        return f"cảnh truyền thuyết, câu dẫn thiếu chữ 'truyền thuyết/tương truyền': «{t[:60]}»"
    return None


Q = 0.25             # giờ câu làm tròn theo lưới 0,25 s: x*1000 luôn là số nguyên chính xác (screenplay_director)


def ceilq(x):
    return math.ceil(round(x / Q, 6)) * Q


def floorq(x):
    return math.floor(round(x / Q, 6)) * Q


def quantize(lines, a, b):
    """Đưa giờ các câu (đã xếp) về lưới 0,25 s, giữ thứ tự, không chồng nhau, mật độ ≤ 3,25 từ/s, nằm trong cảnh."""
    lines = sorted(lines, key=lambda x: float(x["start"]))
    need = [words(l["text"]) / 3.2 for l in lines]
    prev = a
    for l, nd in zip(lines, need):
        st = ceilq(max(float(l["start"]), prev))
        en = ceilq(max(float(l["end"]), st + nd))
        l["start"], l["end"] = st, en
        prev = en
    lim = floorq(b)
    for i in range(len(lines) - 1, -1, -1):          # lùi về nếu vượt cuối cảnh / chạm câu sau
        l = lines[i]
        if l["end"] > lim:
            l["end"] = lim
            l["start"] = min(l["start"], floorq(lim - words(l["text"]) / 3.25))
        lim = l["start"]
    for l in lines:
        l["start"], l["end"] = float(l["start"]), float(l["end"])
        if l["start"] == int(l["start"]):
            l["start"] = int(l["start"])
        if l["end"] == int(l["end"]):
            l["end"] = int(l["end"])
    return lines


def place(slot, lines):
    """Đặt giờ các câu trong khe: khung = số từ / 3,1; quãng nghỉ chia đều. Thừa chỗ thì bỏ câu cuối."""
    ws = [max(words(x["text"]) / WIN_WPS, 1.2) for x in lines]
    L = slot["e"] - slot["s"] - Q * len(lines)      # chừa chỗ cho làm tròn lưới 0,25 s
    dropped = 0
    while lines and sum(ws) > L:
        lines, ws, dropped = lines[:-1], ws[:-1], dropped + 1
    if not lines:
        return [], dropped
    p = (L - sum(ws)) / (len(lines) + 1)
    t, out = slot["s"] + p, []
    for x, w in zip(lines, ws):
        out.append({"start": round(t, 2), "end": round(t + w, 2), "speaker": x["speaker"], "text": x["text"],
                    "label": "narration" if x["speaker"] == NARRATOR else FICTION})
        if x.get("cast_role"):
            out[-1]["cast_role"] = x["cast_role"]
        t += w + p
    return out, dropped


def apply(item_id, out, meta, slots=None):
    p = SC.path_for(item_id)
    d = jload(p)
    slots = {s["id"]: s for s in (slots or slots_of(item_id, d))}
    sp = allowed_speakers(d)
    by = {sc["id"]: sc for sc in d["scenes"]}
    errs, added, before = [], {}, SC.analyse(item_id)["cov"]
    for o in out.get("slots", []):
        s = slots.get(o["id"])
        if not s:
            errs.append(f"{o['id']}: khe không có")
            continue
        sc = by[s["scene"]]
        keep = []
        for ln in o["lines"]:
            t, spk = " ".join(ln["text"].split()), ln["speaker"].strip()
            if not t:
                continue
            why = check_line(sc, spk, t, sp)
            if why:
                errs.append(f"{o['id']}: {why}")
                continue
            keep.append({"speaker": spk, "text": t})
            if spk in (d.get("fictional_roles") or {}):
                keep[-1] = {"speaker": "Quân lính", "cast_role": spk, "text": t}
        placed, dropped = place(s, keep)
        if dropped:
            errs.append(f"{o['id']}: viết quá dài, bỏ {dropped} câu cuối")
        added.setdefault(s["scene"], []).extend(placed)
    trial = json.loads(json.dumps(d))
    for sc in trial["scenes"]:
        if sc["id"] in added:
            for l in sc.get("lines", []):          # khung câu cũ thu gọn đúng như lúc tính khe
                l["end"] = round(tight_end(l), 2)
            sc["lines"] = quantize(sc.get("lines", []) + added[sc["id"]], float(sc["start"]), float(sc["end"]))
    tmp = p + ".densify_tmp"
    jdump(trial, tmp)
    real = SC.path_for
    try:
        SC.path_for = lambda i: tmp if i == item_id else real(i)
        cov = SC.analyse(item_id)
    finally:
        SC.path_for = real
        os.remove(tmp)
    for r in cov["bad_scenes"]:
        errs.append(f"{r['scene']}: phủ {r['cov']:.0%}, lặng dài nhất {r['max_gap']:.1f}s — chưa đạt ngưỡng")
    for f in cov["fast"]:
        errs.append(f"{f}: câu quá nhanh (> 3,25 từ/s)")
    n_added = sum(len(v) for v in added.values())
    if not n_added:
        return False, errs or ["không có câu nào dùng được"], cov
    if out.get("pronunciation_add"):
        trial["pronunciation"] = (trial.get("pronunciation", "") + "; " + out["pronunciation_add"]).strip("; ")
    note = (f"DENSIFY API {datetime.date.today().strftime('%d/%m/%Y')} ({meta['model']}, lô {meta['batch']}): "
            f"thêm {n_added} câu, phủ {before:.0%} → {cov['cov']:.0%}. {out.get('note','')}")
    if out.get("unsourced_claims"):
        note += " Ý chưa có trong tư liệu cấp (cần duyệt): " + "; ".join(out["unsourced_claims"])
    trial.setdefault("issues", []).append(note)
    jdump(trial, p)
    return True, errs, cov


# ---------------------------------------------------------------- API
def client():
    import anthropic
    key = os.environ.get("CLAUDE_API_KEY") or os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        sys.exit("Thiếu CLAUDE_API_KEY")
    return anthropic.Anthropic(api_key=key, base_url="https://api.anthropic.com", max_retries=4)


def add_spend(c):
    import fcntl
    with open(SPEND + ".lock", "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        cur = jload(SPEND)["usd"] if os.path.exists(SPEND) else 0.0
        cur += c
        with open(SPEND, "w", encoding="utf-8") as f:
            json.dump({"usd": round(cur, 4)}, f)
    return cur


def cmd_submit(ids, budget_left, repair_map=None):
    st = state()
    left = budget_left - pending_reserve(st)
    reqs, reserve = [], {}
    from anthropic.types.messages.batch_create_params import Request
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%m%d%H%M")
    full = False
    for i in ids:
        parts = parts_of(i)
        for k, part in enumerate(parts, 1):
            params = request_params(i, (repair_map or {}).get(i), part, (k, len(parts)))
            w = worst_cost(params)
            if sum(reserve.values()) + w > left:
                print(f"· dừng thêm ở {i} phần {k}: giữ chỗ {sum(reserve.values()):.2f} + {w:.2f} > còn {left:.2f} USD",
                      file=sys.stderr)
                full = True
                break
            cid = f"{i}_p{k}-{stamp}"
            reqs.append(Request(custom_id=cid, params=params))
            reserve[cid] = round(w, 4)
            os.makedirs(os.path.join(OUT, "slots"), exist_ok=True)
            jdump([{kk: v for kk, v in x.items() if kk not in ("prev", "next")} for x in part],
                  os.path.join(OUT, "slots", f"{cid}.json"))
        if full:
            break
    if not reqs:
        print("Không gửi được mục nào trong hạn mức còn lại.", file=sys.stderr)
        return 3
    batch = client().messages.batches.create(requests=reqs)
    st["batches"].append({"id": batch.id, "created": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                          "model": MODEL, "reserve": reserve, "collected": {}})
    jdump(st, STATE)
    print(json.dumps({"batch": batch.id, "requests": len(reqs), "reserve_usd": round(sum(reserve.values()), 2),
                      "ids": sorted({item_of(c) for c in reserve})}, ensure_ascii=False))
    return 0


def cmd_collect(wait=False):
    import time
    st = state()
    c = client()
    os.makedirs(os.path.join(OUT, "raw"), exist_ok=True)
    report = []
    for b in st["batches"]:
        if len(b["collected"]) == len(b["reserve"]):
            continue
        while True:
            info = c.messages.batches.retrieve(b["id"])
            if info.processing_status == "ended" or not wait:
                break
            print(f"· {b['id']}: {info.processing_status} {info.request_counts}", file=sys.stderr)
            time.sleep(60)
        if info.processing_status != "ended":
            print(f"· {b['id']}: chưa xong ({info.processing_status})", file=sys.stderr)
            continue
        pin, pout, pcw, pcr = BATCH_PRICE[b["model"]]
        for res in c.messages.batches.results(b["id"]):
            cid = res.custom_id
            if cid in b["collected"]:
                continue
            item = item_of(cid)
            rec = {"item": item, "type": res.result.type, "cost": 0.0}
            if res.result.type == "succeeded":
                msg = res.result.message
                u = msg.usage
                cost = (u.input_tokens * pin + u.output_tokens * pout
                        + (u.cache_creation_input_tokens or 0) * pcw + (u.cache_read_input_tokens or 0) * pcr) / 1e6
                add_spend(cost)
                rec.update(cost=round(cost, 4), out_tokens=u.output_tokens, in_tokens=u.input_tokens,
                           stop=msg.stop_reason)
                text = next((x.text for x in msg.content if x.type == "text"), "")
                jdump({"custom_id": cid, "stop_reason": msg.stop_reason, "text": text,
                       "usage": u.model_dump()}, os.path.join(OUT, "raw", f"{cid}.json"))
                try:
                    out = parse_or_salvage(text)
                    sp = os.path.join(OUT, "slots", f"{cid}.json")
                    ok, errs, cov = apply(item, out, {"model": b["model"], "batch": b["id"]},
                                          jload(sp) if os.path.exists(sp) else None)
                    rec.update(applied=ok, errors=errs, cov=round(cov["cov"], 3))
                except Exception as e:   # JSON hỏng hoặc bị cắt
                    rec.update(applied=False, errors=[f"không đọc được kết quả: {e}"])
            b["collected"][cid] = rec
            jdump(st, STATE)
            report.append(rec)
            print(json.dumps(rec, ensure_ascii=False)[:400])
    jdump(st, STATE)
    return report


def parse_or_salvage(text):
    """JSON đầy đủ; nếu bị cắt cụt (max_tokens) thì giữ các khe trọn vẹn cuối cùng."""
    try:
        return json.loads(text)
    except Exception:
        pass
    if '"slots"' not in text:
        raise ValueError("không có khe nào (đầu ra rỗng hoặc chỉ có phần nghĩ)")
    pos = len(text)
    while True:
        j = text.rfind("}]}", 0, pos)
        if j < 0:
            raise ValueError("không cứu được khe trọn vẹn nào")
        try:
            o = json.loads(text[:j + 3] + '],"pronunciation_add":"","note":"(đầu ra bị cắt cụt; chỉ dùng các khe '
                           'trọn vẹn)","unsourced_claims":[]}')
            o["_salvaged"] = True
            return o
        except Exception:
            pos = j


def cmd_salvage():
    """Áp lại các kết quả đã thu nhưng chưa áp được (bị cắt cụt) từ out/densify/raw, không gọi API."""
    st = state()
    for b in st["batches"]:
        for cid, r in b["collected"].items():
            if r.get("applied") or r.get("type") != "succeeded":
                continue
            rp = os.path.join(OUT, "raw", f"{cid}.json")
            sp = os.path.join(OUT, "slots", f"{cid}.json")
            if not os.path.exists(rp):
                continue
            try:
                out = parse_or_salvage(jload(rp)["text"])
                ok, errs, cov = apply(r["item"], out, {"model": b["model"], "batch": b["id"] + " (cứu)"},
                                      jload(sp) if os.path.exists(sp) else None)
                r.update(applied=ok, errors=errs, cov=round(cov["cov"], 3), salvaged=True)
            except Exception as e:
                r.update(errors=[f"không đọc được kết quả: {e}"])
            print(json.dumps({k: r.get(k) for k in ("item", "applied", "cov", "salvaged")}, ensure_ascii=False))
            jdump(st, STATE)


def cmd_status():
    st = state()
    done, failed = {}, {}
    for b in st["batches"]:
        for cid, r in b["collected"].items():
            (done if r.get("applied") else failed)[r["item"]] = r
    print(json.dumps({"batches": [(b["id"], len(b["reserve"]), len(b["collected"])) for b in st["batches"]],
                      "pending_reserve_usd": pending_reserve(st), "applied": sorted(done),
                      "failed": {k: v.get("errors", [])[:3] for k, v in failed.items() if k not in done}},
                     ensure_ascii=False, indent=1))


def pending_ids():
    st = state()
    inflight = {item_of(cid) for b in st["batches"] for cid in b["reserve"] if cid not in b["collected"]}
    return [i for i in SC.all_ids() if i not in inflight and not SC.analyse(i)["ok"]]


def last_errors():
    st = state()
    errs = {}
    for b in st["batches"]:
        for cid, r in b["collected"].items():
            useful = [e for e in r.get("errors", []) if "không đọc được" not in e and "chưa đạt ngưỡng" not in e]
            if useful:
                errs[r["item"]] = useful
            else:
                errs.pop(r["item"], None)
    return errs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prompt")
    p.add_argument("id")
    s = sub.add_parser("submit")
    s.add_argument("ids", nargs="*")
    s.add_argument("--pending", action="store_true")
    s.add_argument("--budget-left", type=float, required=True)
    s.add_argument("--via-gate", action="store_true", help=argparse.SUPPRESS)
    c = sub.add_parser("collect")
    c.add_argument("--wait", action="store_true")
    sub.add_parser("status")
    sub.add_parser("salvage")
    a = ap.parse_args()
    if a.cmd == "prompt":
        pr = request_params(a.id)
        print(pr["messages"][0]["content"])
        print(f"\n[ước tính giữ chỗ xấu nhất: {worst_cost(pr):.3f} USD]", file=sys.stderr)
    elif a.cmd == "submit":
        if not a.via_gate:
            sys.exit("Chỉ gửi qua đầu mối: python3 tools/api_budget.py densify-submit -- ...")
        ids = pending_ids() if a.pending else a.ids
        sys.exit(cmd_submit(ids, a.budget_left, last_errors()))
    elif a.cmd == "collect":
        cmd_collect(a.wait)
    elif a.cmd == "salvage":
        cmd_salvage()
    else:
        cmd_status()


if __name__ == "__main__":
    main()
