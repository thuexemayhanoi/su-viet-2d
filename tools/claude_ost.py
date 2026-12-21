"""Chữ trên màn hình (OST) cho các nhịp hình kiểu "Chữ…/Thẻ…/Bảng…/Tên…/Mốc…" của 50 phim.

Claude soạn đúng chữ hiển thị cho từng nhịp, chỉ từ chữ có sẵn trong nhịp hình và lời dẫn của
cảnh (không thêm sử liệu). Kết quả: screenplay/onscreen_text.json {beat_id: {kind, lines, scene}}.
Chỉ gọi qua đầu mối tools/api_budget.py (ost-submit); thu kết quả bằng `collect`.

    python tools/claude_ost.py list                 # đếm nhịp ứng viên và ước lượng chi phí
    python tools/api_budget.py ost-submit -- --all  # gửi lô (Batch API) qua đầu mối ngân sách
    python tools/claude_ost.py collect --wait       # thu kết quả, ghi sổ chi, ghi onscreen_text.json
"""
import argparse
import datetime
import glob
import json
import os
import re
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import claude_densify as CD  # noqa: E402  (client, add_spend, BATCH_PRICE dùng chung một sổ chi)

OUT_JSON = os.path.join(ROOT, "screenplay", "onscreen_text.json")
STATE = os.path.join(ROOT, "bible", "api_ost_state.json")
RAW = os.path.join(ROOT, "out", "claude_ost")
MODEL = CD.MODEL
MAX_TOKENS = 3000
NARRATOR = "Ngọc Linh"

START = re.compile(r"^(chữ|thẻ|bảng|tên|dòng chữ|màn chữ|tựa|nhãn|mốc|niên biểu|chú thích|hàng chữ|biển chữ|"
                   r"câu chữ|đồ họa chữ)(\s|$|:)")
CONTAINS = ("bảng chữ", "dòng chữ", "màn chữ", "thẻ chữ", "chữ hiện", "hiện chữ", "hiện tên", "tên hiện",
            "trên màn hình chữ")

SYSTEM = """Bạn soạn chữ hiển thị trên màn hình (bảng chữ, thẻ năm, tựa chương, nhãn) cho một bộ phim tài liệu
lịch sử Việt Nam vẽ 2D có MC dẫn chuyện. Mỗi nhịp hình bên dưới là chỉ dẫn của đạo diễn. Với từng nhịp, viết đúng
dòng chữ người xem sẽ thấy trên màn hình, hoặc trả kind "none".

Luật bắt buộc:
1. Chỉ dùng tên người, địa danh, năm, cụm từ đã có trong nhịp hình hoặc trong lời dẫn của cảnh. Không thêm sự kiện,
   số liệu, chức danh, niên đại hay nhận định mới. Không tự suy năm từ kiến thức riêng.
2. Năm viết bằng chữ số (1426, 938). Thế kỷ viết số La Mã như trong nhịp (thế kỷ XIII).
3. Không bao giờ hiện mã nội bộ (NV…, K…, BC…, T…, P…, S…, V…). Bảng có mã nhân vật thì dùng tên nhân vật đi kèm.
4. kind "none" khi nhịp chỉ là chỉ dẫn máy quay, bố cục, ánh sáng, âm thanh, chuyển cảnh, hoặc không thể viết chữ mà
   không bịa. "Thẻ tên <nhân vật>" / "Tên <nhân vật>" chỉ một người: kind "none" (đã có hệ thống thẻ tên riêng).
5. kind "title" cho tựa chương/hồi (vd "Hồi II", "Như Nguyệt III · 1077"); "label" cho nhãn ngắn một dòng
   (vd "Truyền thuyết", "Minh họa hư cấu", "Sơ đồ ước lệ"); "board" cho bảng chữ 1–3 dòng (tên, năm, mốc, so sánh).
6. Mỗi dòng ≤ 34 ký tự, tối đa 3 dòng, viết hoa chữ đầu, không dấu chấm cuối. Dùng " · " hoặc " – " để nối.
7. Cảnh có nhãn "tradition" mà chữ nói về chi tiết truyền thuyết: giữ chữ "truyền thuyết" trong dòng chữ.
8. Nhịp "Nhãn truyền thuyết" → label "Truyền thuyết". Nhịp nói "nhãn hư cấu" → label "Minh họa hư cấu".
Trả JSON đúng schema, một mục cho mỗi beat_id được hỏi."""

SCHEMA = {
    "type": "object",
    "properties": {"items": {"type": "array", "items": {
        "type": "object",
        "properties": {"beat_id": {"type": "string"}, "kind": {"type": "string", "enum": ["board", "title", "label", "none"]},
                       "lines": {"type": "array", "items": {"type": "string"}}},
        "required": ["beat_id", "kind", "lines"], "additionalProperties": False}}},
    "required": ["items"], "additionalProperties": False,
}


def norm(t):
    return unicodedata.normalize("NFC", t or "").strip().lower()


def is_candidate(text):
    s = norm(text)
    return bool(START.match(s)) or any(k in s for k in CONTAINS)


def jload(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def scenes():
    """[(film_id, film_title, scene_id, label, [beats], [narration], [mọi nhịp])] cho mọi cảnh có nhịp ứng viên:
    cảnh phim (screenplay/director/films) rồi cảnh trận (screenplay/director/battles)."""
    out = []
    srcs = [(f, "films") for f in sorted(glob.glob(os.path.join(ROOT, "screenplay", "director", "films", "P*.json")))] + \
           [(f, "battles") for f in sorted(glob.glob(os.path.join(ROOT, "screenplay", "director", "battles", "T*.json")))]
    for f, kind in srcs:
        fid = os.path.basename(f)[:-5]
        d = jload(f)
        lp = os.path.join(ROOT, "screenplay", kind, fid + ".json")
        lit = jload(lp) if os.path.exists(lp) else {"scenes": []}
        lits = {s["id"]: s for s in lit.get("scenes", [])}
        title = d.get("title") or lit.get("title") or lit.get("name") or lit.get("ten") or fid
        for sc in d.get("scenes", []):
            beats = [b for b in sc.get("beats") or [] if is_candidate(b.get("source_beat", ""))]
            if not beats:
                continue
            ls = lits.get(sc["id"], {})
            nar = [l["text"] for l in ls.get("lines", []) if l.get("speaker") == NARRATOR]
            out.append((fid, title, sc["id"], sc.get("label") or ls.get("label") or "", beats, nar,
                        [b.get("source_beat", "") for b in sc.get("beats") or []]))
    return out


def prompt(item):
    fid, title, sid, label, beats, nar, all_beats = item
    narr = "\n".join(f"- {t}" for t in nar)
    if len(narr) > 6000:
        narr = narr[:6000] + " …"
    ask = "\n".join(f'- beat_id "{b["id"]}": {b.get("source_beat", "")}' for b in beats)
    return (f"{'Trận' if fid.startswith('T') else 'Phim'} {fid} «{title}», cảnh {sid}, nhãn cảnh: {label or 'historical'}.\n\n"
            f"Toàn bộ nhịp hình của cảnh (để hiểu mạch):\n" + "\n".join(f"- {b}" for b in all_beats) +
            f"\n\nLời dẫn của MC trong cảnh:\n{narr or '- (không có)'}\n\n"
            f"Hãy soạn chữ hiển thị cho các nhịp sau:\n{ask}")


def params(item):
    return {"model": MODEL, "max_tokens": MAX_TOKENS,
            "system": [{"type": "text", "text": SYSTEM, "cache_control": {"type": "ephemeral"}}],
            "messages": [{"role": "user", "content": prompt(item)}],
            "output_config": {"effort": "low", "format": {"type": "json_schema", "schema": SCHEMA}}}


def worst(p):
    return CD.worst_cost(p)


def state():
    return jload(STATE) if os.path.exists(STATE) else {"batches": []}


def pending_reserve(st=None):
    st = st or state()
    return round(sum(v for b in st["batches"] for cid, v in b["reserve"].items() if cid not in b["collected"]), 4)


def done_scenes():
    st = state()
    return {cid.rsplit("-", 1)[0] for b in st["batches"] for cid, r in b["collected"].items() if r.get("applied")}


def cmd_list():
    items = scenes()
    nb = sum(len(i[4]) for i in items)
    w = sum(worst(params(i)) for i in items)
    films = sorted({i[0] for i in items})
    print(json.dumps({"scenes": len(items), "beats": nb, "films": len(films), "worst_usd": round(w, 2)}, ensure_ascii=False))


def cmd_submit(budget_left, only=None):
    from anthropic.types.messages.batch_create_params import Request
    st = state()
    left = budget_left - pending_reserve(st)
    done = done_scenes()
    inflight = {cid.rsplit("-", 1)[0] for b in st["batches"] for cid in b["reserve"] if cid not in b["collected"]}
    reqs, reserve = [], {}
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%m%d%H%M")
    for it in scenes():
        if (only and it[0] not in only) or it[2] in done or it[2] in inflight:
            continue
        p = params(it)
        w = worst(p)
        if sum(reserve.values()) + w > left:
            print(f"· dừng ở {it[2]}: giữ chỗ {sum(reserve.values()):.2f} + {w:.2f} > còn {left:.2f} USD", file=sys.stderr)
            break
        cid = f"{it[2]}-{stamp}"
        reqs.append(Request(custom_id=cid, params=p))
        reserve[cid] = round(w, 4)
    if not reqs:
        print("Không còn cảnh nào để gửi trong hạn mức.", file=sys.stderr)
        return 3
    batch = CD.client().messages.batches.create(requests=reqs)
    st["batches"].append({"id": batch.id, "created": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                          "model": MODEL, "reserve": reserve, "collected": {}})
    CD.jdump(st, STATE)
    print(json.dumps({"batch": batch.id, "requests": len(reqs), "reserve_usd": round(sum(reserve.values()), 2)}))
    return 0


CODE_RE = re.compile(r"\b(NV\d{3}|K\d\d|BC\d\d|T\d\d|P\d\d|QC\d\d)\b")


def clean(it, beat_text):
    kind = it.get("kind", "none")
    lines = [unicodedata.normalize("NFC", x).strip().rstrip(".") for x in it.get("lines") or [] if x and x.strip()]
    if kind == "none" or not lines:
        return None
    if any(CODE_RE.search(x) for x in lines):
        return None
    lines = [x if len(x) <= 40 else x[:39].rstrip() + "…" for x in lines[:3]]
    return {"kind": kind, "lines": lines, "beat": beat_text}


def cmd_collect(wait=False):
    import time
    st = state()
    c = CD.client()
    os.makedirs(RAW, exist_ok=True)
    out = jload(OUT_JSON) if os.path.exists(OUT_JSON) else {}
    beats_by_scene = {it[2]: {b["id"]: b.get("source_beat", "") for b in it[4]} for it in scenes()}
    for b in st["batches"]:
        if len(b["collected"]) == len(b["reserve"]):
            continue
        while True:
            info = c.messages.batches.retrieve(b["id"])
            if info.processing_status == "ended" or not wait:
                break
            print(f"· {b['id']}: {info.processing_status} {info.request_counts}", file=sys.stderr)
            time.sleep(30)
        if info.processing_status != "ended":
            print(f"· {b['id']}: chưa xong", file=sys.stderr)
            continue
        pin, pout, pcw, pcr = CD.BATCH_PRICE[b["model"]]
        for res in c.messages.batches.results(b["id"]):
            cid = res.custom_id
            if cid in b["collected"]:
                continue
            sid = cid.rsplit("-", 1)[0]
            rec = {"type": res.result.type, "cost": 0.0}
            if res.result.type == "succeeded":
                msg = res.result.message
                u = msg.usage
                cost = (u.input_tokens * pin + u.output_tokens * pout + (u.cache_creation_input_tokens or 0) * pcw
                        + (u.cache_read_input_tokens or 0) * pcr) / 1e6
                CD.add_spend(cost)
                text = next((x.text for x in msg.content if x.type == "text"), "")
                CD.jdump({"custom_id": cid, "text": text, "usage": u.model_dump()}, os.path.join(RAW, f"{cid}.json"))
                rec["cost"] = round(cost, 5)
                try:
                    items = json.loads(text)["items"]
                    asked = beats_by_scene.get(sid, {})
                    n = 0
                    for it in items:
                        if it.get("beat_id") not in asked:
                            continue
                        v = clean(it, asked[it["beat_id"]])
                        if v:
                            out[it["beat_id"]] = dict(v, scene=sid)
                            n += 1
                        else:
                            out.pop(it["beat_id"], None)
                    rec.update(applied=True, shown=n, asked=len(asked))
                except Exception as e:  # noqa: BLE001
                    rec.update(applied=False, error=str(e)[:200])
            b["collected"][cid] = rec
        CD.jdump(st, STATE)
    out = dict(sorted(out.items()))
    CD.jdump(out, OUT_JSON)
    tot = sum(r.get("cost", 0) for b in st["batches"] for r in b["collected"].values())
    print(json.dumps({"beats_with_text": len(out), "cost_usd": round(tot, 3),
                      "failed": [cid for b in st["batches"] for cid, r in b["collected"].items() if not r.get("applied")]},
                     ensure_ascii=False))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    s = sub.add_parser("submit")
    s.add_argument("--all", action="store_true")
    s.add_argument("--films", default="")
    s.add_argument("--budget-left", type=float, required=True)
    s.add_argument("--via-gate", action="store_true")
    c = sub.add_parser("collect")
    c.add_argument("--wait", action="store_true")
    a = ap.parse_args()
    if a.cmd == "list":
        cmd_list()
    elif a.cmd == "submit":
        if not a.via_gate:
            sys.exit("Chỉ gửi qua đầu mối: python tools/api_budget.py ost-submit -- --all")
        only = {x.strip() for x in a.films.split(",") if x.strip()} or None
        sys.exit(cmd_submit(a.budget_left, only))
    else:
        cmd_collect(a.wait)


if __name__ == "__main__":
    main()
