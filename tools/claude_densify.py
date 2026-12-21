#!/usr/bin/env python3
"""Làm dày lời thoại và lời dẫn bằng Claude API (Message Batches, giá 50%).

KHÔNG chạy trực tiếp lệnh `submit`: chỉ gọi qua đầu mối `tools/api_budget.py densify-submit`,
nơi tính phần còn lại tới mức dừng (trừ cả tiền giữ chỗ của lô chưa thu). Các lệnh khác không tốn tiền.

    python3 tools/claude_densify.py prompt P01            # xem yêu cầu sẽ gửi (không gọi API)
    python3 tools/api_budget.py densify-submit -- P01 P02 T01   # gửi một lô (qua đầu mối)
    python3 tools/api_budget.py densify-submit -- --pending      # gửi mọi mục chưa đạt, vừa ngân sách
    python3 tools/claude_densify.py collect                # thu kết quả, ghi sổ chi, áp vào kịch bản
    python3 tools/claude_densify.py status

Quy tắc nội dung: docs/production/DENSIFY_SPEC.md. Kết quả chỉ được áp vào file khi qua kiểm tra máy
(khung giờ, mật độ, người nói, nhãn, độ phủ, từ cấm); mục trượt được ghi lỗi để gửi lại.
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
MAX_TOKENS = {"film": 40000, "battle": 16000}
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
SYSTEM = """Bạn là biên kịch phim tài liệu – chính kịch lịch sử Việt Nam cho series hoạt hình 2D "Sử Việt 2D".
Việc của bạn: viết thêm và căn lại giờ các câu thoại, câu dẫn trong một tệp kịch bản để lời nói phủ đủ thời lượng,
giữ nguyên cấu trúc cảnh, và tuyệt đối không bịa sử liệu.

BỐI CẢNH KỸ THUẬT
- Lời được đọc bằng TTS tiếng Việt, tốc độ thật khoảng 3,7 từ/giây (từ = âm tiết tách bằng dấu cách).
- Mỗi câu có khung giờ [start, end] tính bằng giây phim. Câu thật dài ≈ số từ / 3,7 giây, đặt ở đầu khung.
- Mật độ khung = số từ / (end − start) PHẢI ≤ 3,2. Nên 2,7–3,1.
- Câu nằm trọn trong cảnh; câu đầu bắt đầu ≥ 1 giây sau đầu cảnh; các câu không chồng nhau, câu sau bắt đầu
  sau end của câu trước ít nhất 0,5 giây. Thứ tự tăng dần theo start.
- Mục tiêu mỗi cảnh: tổng (số từ / 3,7) của các câu ≥ tỉ lệ phủ yêu cầu × độ dài cảnh, và không có quãng nào
  dài hơn khoảng lặng tối đa mà không có lời (tính từ chỗ lời thật kết thúc tới câu sau). Tệp cho sẵn số từ nên đạt.
- Lời dẫn dài thì tách nhiều câu, mỗi câu 12–45 từ. Thoại thường 4–25 từ một câu.

NGƯỜI NÓI VÀ NHÃN
- Lời dẫn: speaker "Ngọc Linh", label "narration". Ngọc Linh là MC duy nhất.
- Thoại: speaker chỉ được lấy trong danh sách "người nói được phép" của tệp; label luôn "hư cấu nghệ thuật".
- Không tạo người nói mới.

CHỐNG BỊA SỬ LIỆU (quan trọng nhất)
- Lời dẫn chỉ được nêu sự kiện có trong: lời dẫn sẵn có, context, outcome, historical_limits của tệp, và phạm vi
  (scope) các nguồn được liệt kê. Được diễn giải, nối ý, giải thích nguyên nhân – hệ quả đã có trong các trường đó,
  mô tả điều đang hiện trên hình (beats), nói rõ giới hạn của nguồn.
- KHÔNG thêm con số mới (quân số, ngày tháng, năm, khoảng cách, số thuyền), KHÔNG thêm nhân vật lịch sử mới,
  KHÔNG thêm địa danh mới, KHÔNG đặt lời nguyên văn nếu nguồn không chép.
- Điều chưa chắc: nói rõ "sử chưa ghi rõ", "có ý kiến cho rằng", "nhiều nhà nghiên cứu cho rằng".
- Cảnh có nhãn "tradition": mọi câu dẫn kể chi tiết truyền thuyết phải có chữ "truyền thuyết" hoặc "tương truyền"
  ngay trong câu đó. Cảnh "uncertain": nói rõ là chưa chắc.
- Tuân thủ tuyệt đối historical_limits của tệp.
- Không mô tả máu, xác, chém giết, tự hại, cái chết bạo lực. Kết quả trận nói ở mức sử chép, không tả cảnh chết.
- Lời dẫn gọi bên kia trung tính ("quân Nam Hán", "quân Tống", "quân Nguyên"…); thoại nhân vật được nói "giặc".
- Năm và số trong lời dẫn viết bằng chữ ("năm chín trăm ba mươi tám"), không dùng chữ số.
- Câu đính chính kiểu "cảnh này là hư cấu" tối đa một lần cả tệp (khung hình đã có nhãn).

NỘI DUNG NÊN VIẾT
- Thoại: đời thường, cụ thể, đúng thời đại; nói về việc làm, gia đình, ruộng, sông, thời tiết, đồ ăn, nỗi lo,
  lời dặn, phản ứng với điều đang diễn ra trên hình. Câu ngắn, có đối đáp, có cảm xúc. Nhân vật không giảng sử,
  không nói điều lịch sử mà lời dẫn không có căn cứ. Tránh từ hiện đại (chiến lược, hệ thống, tâm lý, quyền tự quyết…).
- Lời dẫn: giọng kể ấm, rõ, giải thích điều trên hình, bối cảnh, nguyên nhân, hệ quả, cách sử ghi và giới hạn nguồn.
  Một ý không nhắc quá hai lần trong tệp. Bám beat_timeline: lời ở giây nào hợp với hình ở beat đó.
- Trận: nhịp ngắn hơn, có lời dẫn diễn biến theo nguồn và tiếng hô, lệnh ngắn của nhân vật (hư cấu nghệ thuật).
- Giữ các câu cũ tốt (có thể dời giờ trong cảnh); sửa câu cũ có từ hiện đại hoặc lặp ý.

ĐẦU RA
Trả JSON đúng lược đồ. "scenes" chỉ gồm các cảnh bạn thay đổi; mỗi cảnh trả TOÀN BỘ danh sách câu cuối cùng của cảnh
đó (cả câu cũ giữ lại). "pronunciation_add": tên riêng mới khó đọc (hoặc chuỗi rỗng). "note": tóm tắt ngắn đã làm gì.
"unsourced_claims": liệt kê mọi ý lịch sử bạn đưa vào mà KHÔNG có trong tư liệu được cấp (lý tưởng là rỗng)."""

SCHEMA = {
    "type": "object",
    "properties": {
        "scenes": {"type": "array", "items": {
            "type": "object",
            "properties": {
                "id": {"type": "string"},
                "lines": {"type": "array", "items": {
                    "type": "object",
                    "properties": {"start": {"type": "number"}, "end": {"type": "number"},
                                   "speaker": {"type": "string"}, "label": {"type": "string"},
                                   "text": {"type": "string"}},
                    "required": ["start", "end", "speaker", "label", "text"],
                    "additionalProperties": False}}},
            "required": ["id", "lines"], "additionalProperties": False}},
        "pronunciation_add": {"type": "string"},
        "note": {"type": "string"},
        "unsourced_claims": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["scenes", "pronunciation_add", "note", "unsourced_claims"],
    "additionalProperties": False,
}


def allowed_speakers(d):
    sp = {NARRATOR}
    for sc in d["scenes"]:
        for ln in sc.get("lines", []):
            sp.add(ln["speaker"])
    for a in d.get("asset_ids", []) or []:
        if isinstance(a, str) and a.startswith("NV"):
            sp.add(a)
    return sp


def build_prompt(item_id, repair=None):
    k = kind_of(item_id)
    d = jload(SC.path_for(item_id))
    chars = jload(os.path.join(ROOT, "data", "characters.json"))
    sources = jload(os.path.join(ROOT, "screenplay", "sources.json"))
    cov = SC.analyse(item_id)
    rowmap = {r["scene"]: r for r in cov["rows"]}
    target = TARGET_SCENE[k]
    gap = SC.MAX_GAP_S[k] - 4
    sp = sorted(allowed_speakers(d))
    who = []
    for s in sp:
        c = chars.get(s)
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
    parts.append(f"YÊU CẦU ĐỘ PHỦ: mỗi cảnh ≥ {int(target*100)}% thời lượng cảnh có lời thật; "
                 f"không quãng lặng lời nào dài quá {gap} giây. Hiện tệp phủ {cov['cov']:.0%}.")
    scenes = []
    for sc in d["scenes"]:
        if sc.get("battle_ref"):
            continue
        r = rowmap[sc["id"]]
        dur = r["dur"]
        need_words = max(0, math.ceil((target * dur - r["speech"]) * SC.RATE_WPS))
        scenes.append({
            "id": sc["id"], "start": sc["start"], "end": sc["end"], "label": sc.get("label"),
            "setting": sc.get("setting"), "camera": sc.get("camera"), "light": sc.get("light"),
            "audio_direction": sc.get("audio_direction"),
            "beat_timeline": sc.get("beat_timeline") or sc.get("beats"),
            "lines": [[ln["start"], ln["end"], ln["speaker"], ln["label"], ln["text"]] for ln in sc.get("lines", [])],
            "phu_hien_tai": f"{r['cov']:.0%}", "lang_dai_nhat_s": round(r["max_gap"], 1),
            "can_them_khoang_tu": need_words,
        })
    parts.append("CÁC CẢNH (lines: [start, end, speaker, label, text]):\n" + json.dumps(scenes, ensure_ascii=False))
    if repair:
        parts.append("LẦN TRƯỚC KẾT QUẢ BỊ TRẢ LẠI VÌ:\n" + "\n".join(f"- {e}" for e in repair[:60])
                     + "\nHãy viết lại đầy đủ các cảnh liên quan để khắc phục hết.")
    parts.append("Hãy viết lại các cảnh chưa đạt yêu cầu độ phủ (và các cảnh cần sửa) theo đúng quy tắc.")
    return "\n\n".join(parts)


def request_params(item_id, repair=None):
    k = kind_of(item_id)
    return {
        "model": MODEL,
        "max_tokens": MAX_TOKENS[k],
        "system": [{"type": "text", "text": SYSTEM, "cache_control": {"type": "ephemeral"}}],
        "messages": [{"role": "user", "content": build_prompt(item_id, repair)}],
        "output_config": {"effort": "medium", "format": {"type": "json_schema", "schema": SCHEMA}},
    }


def worst_cost(params):
    pin, pout, pcw, _ = BATCH_PRICE[params["model"]]
    txt = params["system"][0]["text"] + params["messages"][0]["content"]
    in_tok = len(txt) * 0.75 + 500           # ước lượng dư: tiếng Việt có dấu ~0,4–0,6 token/ký tự
    return (in_tok * pcw + params["max_tokens"] * pout) / 1e6


# ---------------------------------------------------------------- kiểm và áp
def words(t):
    return SC.words(t)


def validate_and_fix(item_id, d, out):
    """trả (scenes_moi {id: lines}, lỗi[]). Tự sửa lỗi khung giờ nhỏ; lỗi nội dung thì báo."""
    k = kind_of(item_id)
    sp = allowed_speakers(d)
    by = {sc["id"]: sc for sc in d["scenes"]}
    errs, new = [], {}
    for s in out.get("scenes", []):
        sid = s["id"]
        sc = by.get(sid)
        if not sc:
            errs.append(f"{sid}: cảnh không có trong tệp")
            continue
        if sc.get("battle_ref"):
            errs.append(f"{sid}: cảnh battle_ref không được có câu")
            continue
        a, b = float(sc["start"]), float(sc["end"])
        lines = sorted(s["lines"], key=lambda x: x["start"])
        fixed = []
        for i, ln in enumerate(lines):
            t = ln["text"].strip()
            n = words(t)
            if not t or n == 0:
                continue
            spk, lab = ln["speaker"], ln["label"]
            if spk not in sp:
                errs.append(f"{sid}@{ln['start']}: người nói '{spk}' không được phép")
                continue
            if spk == NARRATOR and lab != "narration":
                lab = "narration"
            if spk != NARRATOR and lab != FICTION:
                lab = FICTION
            st = max(float(ln["start"]), a + 1.0, (fixed[-1]["end"] + 0.5) if fixed else a + 1.0)
            need = n / 3.2
            nxt = float(lines[i + 1]["start"]) if i + 1 < len(lines) else b
            en = max(float(ln["end"]), st + need)
            en = min(en, b - 0.2)
            if en - st < need - 1e-6:
                # không đủ chỗ trước câu sau: kéo giãn, câu sau sẽ bị đẩy; nếu hết cảnh thì báo lỗi
                if st + need > b - 0.2:
                    errs.append(f"{sid}@{ln['start']}: câu {n} từ không vừa trong cảnh (thiếu chỗ)")
                    continue
                en = st + need
            if en > nxt and i + 1 < len(lines):
                pass   # câu sau sẽ được đẩy lùi ở vòng sau
            low = t.lower()
            if re.search(r"\d", t):
                errs.append(f"{sid}@{ln['start']}: có chữ số, phải viết bằng chữ: «{t[:60]}»")
            for w in GORE:
                if w in low:
                    errs.append(f"{sid}@{ln['start']}: từ cấm '{w}': «{t[:60]}»")
            if spk != NARRATOR:
                for w in MODERN:
                    if w in f" {low}":
                        errs.append(f"{sid}@{ln['start']}: thoại có từ hiện đại '{w.strip()}'")
            if spk == NARRATOR and sc.get("label") == "tradition" and not any(x in low for x in LEGEND):
                errs.append(f"{sid}@{ln['start']}: cảnh truyền thuyết, câu dẫn thiếu chữ 'truyền thuyết/tương truyền'")
            fixed.append({"start": round(st, 2), "end": round(en, 2), "speaker": spk, "text": t, "label": lab})
        if fixed and fixed[-1]["end"] > b - 0.2 + 1e-6:
            errs.append(f"{sid}: câu cuối vượt cuối cảnh")
        new[sid] = fixed
    return new, errs


def apply(item_id, out, meta):
    p = SC.path_for(item_id)
    d = jload(p)
    new, errs = validate_and_fix(item_id, d, out)
    trial = json.loads(json.dumps(d))
    for sc in trial["scenes"]:
        if sc["id"] in new:
            sc["lines"] = new[sc["id"]]
    # đo độ phủ trên bản thử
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
    if cov["cov"] < SC.TARGET[kind_of(item_id)]:
        errs.append(f"toàn tệp phủ {cov['cov']:.0%}, chưa đạt {SC.TARGET[kind_of(item_id)]:.0%}")
    hard = [e for e in errs if "người nói" in e or "chữ số" in e or "từ cấm" in e or "không có trong tệp" in e
            or "battle_ref" in e]
    if hard:
        return False, errs, cov
    if out.get("pronunciation_add"):
        trial["pronunciation"] = (trial.get("pronunciation", "") + "; " + out["pronunciation_add"]).strip("; ")
    note = (f"DENSIFY API {datetime.date.today().strftime('%d/%m/%Y')} ({meta['model']}, lô {meta['batch']}): "
            f"phủ {SC.analyse(item_id)['cov']:.0%} → {cov['cov']:.0%}. {out.get('note','')}")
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
    stamp = datetime.datetime.utcnow().strftime("%m%d%H%M")
    for i in ids:
        params = request_params(i, (repair_map or {}).get(i))
        w = worst_cost(params)
        if sum(reserve.values()) + w > left:
            print(f"· dừng thêm ở {i}: giữ chỗ {sum(reserve.values()):.2f} + {w:.2f} > còn {left:.2f} USD", file=sys.stderr)
            break
        cid = f"{i}-{stamp}"
        reqs.append(Request(custom_id=cid, params=params))
        reserve[cid] = round(w, 4)
    if not reqs:
        print("Không gửi được mục nào trong hạn mức còn lại.", file=sys.stderr)
        return 3
    batch = client().messages.batches.create(requests=reqs)
    st["batches"].append({"id": batch.id, "created": datetime.datetime.utcnow().isoformat(timespec="seconds"),
                          "model": MODEL, "reserve": reserve, "collected": {}})
    jdump(st, STATE)
    print(json.dumps({"batch": batch.id, "requests": len(reqs), "reserve_usd": round(sum(reserve.values()), 2),
                      "ids": [c.rsplit("-", 1)[0] for c in reserve]}, ensure_ascii=False))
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
            item = cid.rsplit("-", 1)[0]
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
                    out = json.loads(text)
                    ok, errs, cov = apply(item, out, {"model": b["model"], "batch": b["id"]})
                    rec.update(applied=ok, errors=errs, cov=round(cov["cov"], 3))
                except Exception as e:   # JSON hỏng hoặc bị cắt
                    rec.update(applied=False, errors=[f"không đọc được kết quả: {e}"])
            b["collected"][cid] = rec
            jdump(st, STATE)
            report.append(rec)
            print(json.dumps(rec, ensure_ascii=False)[:400])
    jdump(st, STATE)
    return report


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
    inflight = {cid.rsplit("-", 1)[0] for b in st["batches"] for cid in b["reserve"] if cid not in b["collected"]}
    return [i for i in SC.all_ids() if i not in inflight and not SC.analyse(i)["ok"]]


def last_errors():
    st = state()
    errs = {}
    for b in st["batches"]:
        for cid, r in b["collected"].items():
            if not r.get("applied"):
                errs[r["item"]] = r.get("errors", [])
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
    else:
        cmd_status()


if __name__ == "__main__":
    main()
