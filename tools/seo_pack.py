"""Gói SEO cho từng phim: SRT (đã có), ảnh thu nhỏ JPG, JSON tiêu đề/mô tả/từ khóa/hashtag/metadata.

Chạy sau khi đủ 50/50 phim đạt (theo yêu cầu chủ dự án). Phần offline (mục lục, ảnh thu nhỏ,
khung metadata) không gọi mạng; phần chữ quảng bá (tiêu đề, mô tả, tên chương, từ khóa, hashtag) do
Claude soạn qua đầu mối ngân sách, chỉ từ dữ liệu có sẵn trong Bible + kịch bản (không thêm sử liệu).

    python tools/seo_pack.py prep P01 [P02 …|--all]          # mục lục + ảnh thu nhỏ + khung JSON (offline)
    python tools/seo_pack.py list [--all]                     # ước lượng chi phí phần chữ
    python tools/api_budget.py seo-submit -- --films P01,P02  # gửi lô (Batch API) qua đầu mối ngân sách
    python tools/seo_pack.py collect --wait                   # thu kết quả, ghi sổ chi, ghép JSON cuối

Kết quả: out/seo/<P>/<P>.jpg, <P>.srt (bản sao), <P>.json. Không commit out/.
"""
import argparse
import datetime
import glob
import json
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import claude_densify as CD  # noqa: E402  (client, add_spend, BATCH_PRICE dùng chung một sổ chi)

OUT = os.path.join(ROOT, "out", "seo")
FILMS_OUT = os.environ.get("FILM_BUILD_OUT") or os.path.join(ROOT, "out", "films")
STATE = os.path.join(ROOT, "bible", "api_seo_state.json")
RAW = os.path.join(ROOT, "out", "claude_seo")
MODEL = CD.MODEL
MAX_TOKENS = 4000
SERIES = "Sử Việt 2D"
NARRATOR = "Ngọc Linh"
AI_NOTE = ("Phim hoạt hình 2D minh họa lịch sử. Giọng dẫn chuyện MC Ngọc Linh được tạo bằng công nghệ "
           "trí tuệ nhân tạo (VieNeu-TTS); hình ảnh là tái hiện ước lệ, lời thoại nhân vật là hư cấu nghệ thuật.")
LEGEND_NOTE = "Các chi tiết truyền thuyết được ghi rõ nhãn \"truyền thuyết\" trong phim."

SYSTEM = f"""Bạn viết chữ giới thiệu (SEO) cho một tập phim tài liệu lịch sử Việt Nam vẽ 2D thuộc series «{SERIES}»,
đăng YouTube. Người xem là khán giả phổ thông Việt Nam. Viết tiếng Việt có dấu, tự nhiên, rõ ràng.

Luật bắt buộc:
1. Chỉ dùng sự kiện, tên người, địa danh, năm có trong dữ liệu được cấp (Bible, bối cảnh, giới hạn sử liệu, lời dẫn).
   Không thêm số liệu, nhận định, chi tiết hay niên đại mới. Niên đại còn tranh luận thì viết "khoảng" hoặc nêu là còn tranh luận.
2. Chi tiết truyền thuyết (theo dữ liệu) phải gọi là truyền thuyết/tương truyền, không trình bày như chính sử.
3. Không giật tít sai sự thật, không dùng từ ngữ máu me, không viết hoa toàn bộ, không emoji.
4. title: ≤ 70 ký tự, có tên phim hoặc nhân vật/trận chính và mốc thời gian nếu có; không ghi tên series (tool tự thêm).
5. description: 2–3 đoạn, tổng 500–900 ký tự: đoạn 1 nêu câu chuyện và vì sao đáng xem; đoạn 2 nêu nội dung chính
   theo mạch phim; đoạn 3 (nếu cần) nói rõ phần nào là truyền thuyết/còn tranh luận. Không chèn mục lục, nguồn,
   hashtag hay lời kêu gọi đăng ký (tool tự thêm).
6. chapters: đúng một tên chương cho MỖI scene_id được liệt kê, theo đúng thứ tự, mỗi tên ≤ 42 ký tự, cụ thể theo
   nội dung cảnh (không ghi "Cảnh 1"). Cảnh trận ghi tên trận/giai đoạn nếu dữ liệu có.
7. keywords: 15–25 cụm từ khóa tìm kiếm tiếng Việt (có dấu), từ cụ thể (tên nhân vật, trận, địa danh, triều đại,
   thế kỷ) đến chung (lịch sử Việt Nam, phim hoạt hình lịch sử). Không lặp, không mã nội bộ.
8. hashtags: 4–6 hashtag tiếng Việt không dấu cách (vd #LichSuVietNam), không lặp.
9. Không bao giờ hiện mã nội bộ (NV…, K…, BC…, T…, P…, S…, V…).
Trả JSON đúng schema."""

SCHEMA = {
    "type": "object",
    "properties": {
        "title": {"type": "string"},
        "description": {"type": "string"},
        "chapters": {"type": "array", "items": {
            "type": "object", "properties": {"scene_id": {"type": "string"}, "title": {"type": "string"}},
            "required": ["scene_id", "title"], "additionalProperties": False}},
        "keywords": {"type": "array", "items": {"type": "string"}},
        "hashtags": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["title", "description", "chapters", "keywords", "hashtags"],
    "additionalProperties": False,
}
CODE_RE = re.compile(r"\b(NV\d{3}|K\d\d|BC\d\d|T\d\d|P\d\d|QC\d\d|S\d\d)\b")


# ---------------------------------------------------------------- dữ liệu
def jload(p):
    return json.load(open(p, encoding="utf-8"))


def film_info(fid):
    return jload(os.path.join(ROOT, "data", "films.json"))[fid]


def fdir(fid, *a):
    return os.path.join(FILMS_OUT, fid, *a)


def ts(ms):
    s = int(ms // 1000)
    h, m, s = s // 3600, (s % 3600) // 60, s % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def chapters(fid):
    """một chương cho mỗi cảnh phim (cảnh trận gộp vào cảnh cha), mốc theo plan dựng (khớp MP4)."""
    plan = jload(fdir(fid, "plan.json"))
    out = []
    for s in plan["segments"]:
        sid = s.get("parent_scene") or s["seg_id"].split("__")[0]
        if out and out[-1]["scene_id"] == sid:
            out[-1]["end_ms"] = s["t0_ms"] + s["dur_ms"]
            out[-1]["battles"] |= {s["battle_id"]} if s.get("battle_id") else set()
            continue
        out.append({"scene_id": sid, "start_ms": s["t0_ms"], "end_ms": s["t0_ms"] + s["dur_ms"],
                    "battles": {s["battle_id"]} if s.get("battle_id") else set()})
    for c in out:
        c["battles"] = sorted(c["battles"])
    return out


def narration(fid, sid, battles, n=5, cap=700):
    lit = jload(os.path.join(ROOT, "screenplay", "films", f"{fid}.json"))
    sc = next((x for x in lit["scenes"] if x["id"] == sid), None)
    lines = [l["text"] for l in (sc or {}).get("lines", []) if l.get("speaker") == NARRATOR][:n]
    for b in battles:
        p = os.path.join(ROOT, "screenplay", "battles", f"{b}.json")
        if os.path.exists(p):
            bl = jload(p)
            lines += [l["text"] for s in bl.get("scenes", [])[:2] for l in s.get("lines", [])
                      if l.get("speaker") == NARRATOR][:3]
    txt = " ".join(lines)
    return (txt[:cap] + " …") if len(txt) > cap else txt, (sc or {}).get("label", "historical")


def battle_names(ids):
    bt = jload(os.path.join(ROOT, "data", "battles.json"))
    return [f"{b}: {bt[b].get('ten', '')} ({bt[b].get('nam', '')})" for b in ids if b in bt]


def mp4_duration(fid):
    p = fdir(fid, f"{fid}.mp4")
    if not os.path.exists(p):
        return None
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                       capture_output=True, text=True)
    try:
        return round(float(r.stdout.strip()), 2)
    except ValueError:
        return None


# ---------------------------------------------------------------- ảnh thu nhỏ
def _interest(img):
    """điểm chọn khung: nhiều màu + nhiều nét + đủ sáng (không chọn bản đồ giấy / khung tối)."""
    import numpy as np
    a = np.asarray(img.convert("RGB").resize((320, 180))).astype("float32")
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    rg, yb = r - g, 0.5 * (r + g) - b
    colorful = (rg.std() ** 2 + yb.std() ** 2) ** 0.5 + 0.3 * (rg.mean() ** 2 + yb.mean() ** 2) ** 0.5
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    edges = (abs(lum[:, 1:] - lum[:, :-1]).mean() + abs(lum[1:, :] - lum[:-1, :]).mean())
    bright = lum.mean()
    pen = 0.0 if 70 < bright < 200 else 40.0
    return colorful + 2.0 * edges - pen


def thumbnail(fid, title, dest):
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    frames = sorted(glob.glob(fdir(fid, "qa", "frames", "*.jpg")))
    if not frames:
        return None
    best = max(frames, key=lambda f: _interest(Image.open(f)))
    src = os.path.join(fdir(fid), f"{fid}.mp4")
    t = float(os.path.basename(best).split("_")[0])
    big = os.path.join(OUT, fid, "_frame.png")
    if os.path.exists(src):           # khung gốc độ phân giải đầy đủ tại cùng thời điểm
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{t:.3f}", "-i", src, "-frames:v", "1", big])
    im = Image.open(big if os.path.exists(big) else best).convert("RGB").resize((1280, 720), Image.LANCZOS)
    # dải tối dưới để chữ đọc được trên điện thoại
    shade = Image.new("L", (1280, 720), 0)
    ds = ImageDraw.Draw(shade)
    for y in range(380, 720):
        ds.line([(0, y), (1280, y)], fill=int(200 * ((y - 380) / 340) ** 1.2))
    im = Image.composite(Image.new("RGB", im.size, (8, 6, 4)), im, shade)
    d = ImageDraw.Draw(im)
    fpath = next((p for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
                              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf") if os.path.exists(p)), None)

    def font(sz):
        return ImageFont.truetype(fpath, sz) if fpath else ImageFont.load_default()

    words, lines, cur = title.split(), [], ""
    f = font(68)
    for w in words:
        test = (cur + " " + w).strip()
        if d.textlength(test, font=f) > 1160 and cur:
            lines.append(cur)
            cur = w
        else:
            cur = test
    lines.append(cur)
    lines = lines[:3]
    y = 690 - 80 * len(lines)
    for ln in lines:
        for dx, dy in ((3, 3), (-1, -1)):
            d.text((60 + dx, y + dy), ln, font=f, fill=(0, 0, 0))
        d.text((60, y), ln, font=f, fill=(250, 232, 190))
        y += 80
    tag = font(30)
    d.rounded_rectangle((52, 36, 60 + d.textlength(SERIES, font=tag) + 24, 84), 10, fill=(150, 28, 24))
    d.text((70, 42), SERIES, font=tag, fill=(255, 245, 225))
    im.save(dest, "JPEG", quality=90, optimize=True)
    if os.path.exists(big):
        os.remove(big)
    return {"file": os.path.basename(dest), "source_time_s": t, "w": 1280, "h": 720}


# ---------------------------------------------------------------- prompt / API
def item(fid):
    info = film_info(fid)
    lit = jload(os.path.join(ROOT, "screenplay", "films", f"{fid}.json"))
    chs = chapters(fid)
    scenes = []
    for c in chs:
        nar, label = narration(fid, c["scene_id"], c["battles"])
        bn = "; ".join(battle_names(c["battles"]))
        scenes.append(f'- scene_id "{c["scene_id"]}" [{ts(c["start_ms"])}, nhãn {label}]'
                      + (f" trận: {bn}." if bn else "") + f" Lời dẫn: {nar or '(không có)'}")
    bible = {k: info.get(k) for k in ("phan", "ten", "nam", "chu_tuong", "doi_thu", "hoi1", "hoi2", "hoi3",
                                      "con_vat", "vu_khi", "nguon", "can_kiem_chung")}
    return (f"Phim {fid} «{info['ten']}», {info['phut']} phút.\n\nBible:\n{json.dumps(bible, ensure_ascii=False, indent=1)}\n\n"
            f"Bối cảnh lịch sử: {lit.get('context', '')}\nKết quả: {lit.get('outcome', '')}\n"
            f"Giới hạn sử liệu: {lit.get('historical_limits', '')}\n\nCác cảnh theo thứ tự (mỗi cảnh một chương):\n"
            + "\n".join(scenes))


def params(fid):
    return {"model": MODEL, "max_tokens": MAX_TOKENS,
            "system": [{"type": "text", "text": SYSTEM, "cache_control": {"type": "ephemeral"}}],
            "messages": [{"role": "user", "content": item(fid)}],
            "output_config": {"effort": "medium", "format": {"type": "json_schema", "schema": SCHEMA}}}


def state():
    return jload(STATE) if os.path.exists(STATE) else {"batches": []}


def pending_reserve(st=None):
    st = st or state()
    return round(sum(v for b in st["batches"] for cid, v in b["reserve"].items() if cid not in b["collected"]), 4)


def all_films():
    return sorted(jload(os.path.join(ROOT, "data", "films.json")))


# ---------------------------------------------------------------- lệnh
def cmd_prep(films):
    for fid in films:
        info = film_info(fid)
        os.makedirs(os.path.join(OUT, fid), exist_ok=True)
        srt = fdir(fid, f"{fid}.srt")
        if os.path.exists(srt):
            shutil.copy2(srt, os.path.join(OUT, fid, f"{fid}.srt"))
        thumb = thumbnail(fid, info["ten"], os.path.join(OUT, fid, f"{fid}.jpg"))
        skel = {"film_id": fid, "series": SERIES, "part": info.get("phan"), "film_title": info["ten"],
                "period": info.get("nam"), "matrix_minutes": info.get("phut"), "mp4_duration_s": mp4_duration(fid),
                "language": "vi", "captions": f"{fid}.srt" if os.path.exists(srt) else None,
                "thumbnail": thumb, "chapters": [{"scene_id": c["scene_id"], "start": ts(c["start_ms"]),
                                                  "start_ms": c["start_ms"]} for c in chapters(fid)],
                "sources": info.get("nguon"), "ai_disclosure": AI_NOTE, "legend_note": LEGEND_NOTE,
                "category": "Education", "made_for_kids": False, "contains_synthetic_media": True,
                "status": "PREP"}
        CD.jdump(skel, os.path.join(OUT, fid, f"{fid}.prep.json"))
        print(f"✓ {fid}: {len(skel['chapters'])} chương, ảnh {'có' if thumb else 'THIẾU'}, srt {'có' if skel['captions'] else 'THIẾU'}")


def cmd_list(films):
    w = sum(CD.worst_cost(params(f)) for f in films)
    print(json.dumps({"films": len(films), "worst_usd": round(w, 2)}, ensure_ascii=False))


def cmd_submit(budget_left, films):
    from anthropic.types.messages.batch_create_params import Request
    st = state()
    left = budget_left - pending_reserve(st)
    done = {cid.split("-")[0] for b in st["batches"] for cid, r in b["collected"].items() if r.get("applied")}
    inflight = {cid.split("-")[0] for b in st["batches"] for cid in b["reserve"] if cid not in b["collected"]}
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%m%d%H%M")
    reqs, reserve = [], {}
    for fid in films:
        if fid in done or fid in inflight:
            continue
        p = params(fid)
        w = CD.worst_cost(p)
        if sum(reserve.values()) + w > left:
            print(f"· dừng ở {fid}: giữ chỗ {sum(reserve.values()):.2f} + {w:.2f} > còn {left:.2f} USD", file=sys.stderr)
            break
        cid = f"{fid}-{stamp}"
        reqs.append(Request(custom_id=cid, params=p))
        reserve[cid] = round(w, 4)
    if not reqs:
        print("Không còn phim nào để gửi trong hạn mức.", file=sys.stderr)
        return 3
    batch = CD.client().messages.batches.create(requests=reqs)
    st["batches"].append({"id": batch.id, "created": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                          "model": MODEL, "reserve": reserve, "collected": {}})
    CD.jdump(st, STATE)
    print(json.dumps({"batch": batch.id, "requests": len(reqs), "reserve_usd": round(sum(reserve.values()), 2)}))
    return 0


def check(fid, res):
    """kiểm chữ của mô hình trước khi ghép: mã nội bộ, độ dài, đủ chương, hashtag."""
    errs = []
    blob = json.dumps(res, ensure_ascii=False)
    if CODE_RE.search(blob.replace(fid, "")):
        errs.append("có mã nội bộ")
    if len(res["title"]) > 70:
        errs.append("tiêu đề > 70 ký tự")
    want = [c["scene_id"] for c in chapters(fid)]
    got = [c["scene_id"] for c in res["chapters"]]
    if got != want:
        errs.append("chương không khớp cảnh")
    if any(len(c["title"]) > 42 for c in res["chapters"]):
        errs.append("tên chương > 42 ký tự")
    if not 10 <= len(res["keywords"]) <= 30:
        errs.append("số từ khóa")
    res["hashtags"] = ["#" + h.lstrip("#").replace(" ", "") for h in res["hashtags"]]
    return errs


def assemble(fid, res):
    prep = jload(os.path.join(OUT, fid, f"{fid}.prep.json"))
    names = {c["scene_id"]: c["title"] for c in res["chapters"]}
    chap = [dict(c, title=names.get(c["scene_id"], "")) for c in prep["chapters"]]
    toc = "\n".join(f"{c['start']} {c['title']}" for c in chap)
    title = f"{res['title']} | {SERIES}"
    desc = (res["description"].strip() + "\n\nMục lục:\n" + toc + f"\n\nNguồn tham khảo: {prep['sources']}\n"
            + f"{LEGEND_NOTE}\n{AI_NOTE}\n\n" + " ".join(res["hashtags"]))
    out = dict(prep, title=title, title_short=res["title"], description=desc[:4900], keywords=res["keywords"],
               tags=res["keywords"], hashtags=res["hashtags"], chapters=chap, status="READY")
    CD.jdump(out, os.path.join(OUT, fid, f"{fid}.json"))
    return out


def cmd_collect(wait=False):
    import time
    st = state()
    c = CD.client()
    os.makedirs(RAW, exist_ok=True)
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
            continue
        pin, pout, pcw, pcr = CD.BATCH_PRICE[b["model"]]
        for r in c.messages.batches.results(b["id"]):
            cid = r.custom_id
            if cid in b["collected"]:
                continue
            fid = cid.split("-")[0]
            rec = {"type": r.result.type, "cost": 0.0}
            if r.result.type == "succeeded":
                msg = r.result.message
                u = msg.usage
                cost = (u.input_tokens * pin + u.output_tokens * pout + (u.cache_creation_input_tokens or 0) * pcw
                        + (u.cache_read_input_tokens or 0) * pcr) / 1e6
                CD.add_spend(cost)
                text = next((x.text for x in msg.content if x.type == "text"), "")
                CD.jdump({"custom_id": cid, "text": text, "usage": u.model_dump()}, os.path.join(RAW, f"{cid}.json"))
                rec["cost"] = round(cost, 5)
                try:
                    res = json.loads(text)
                    errs = check(fid, res)
                    if errs:
                        rec.update(applied=False, error="; ".join(errs))
                    else:
                        assemble(fid, res)
                        rec.update(applied=True)
                except Exception as e:  # noqa: BLE001
                    rec.update(applied=False, error=str(e)[:200])
            b["collected"][cid] = rec
        CD.jdump(st, STATE)
    tot = sum(r.get("cost", 0) for b in st["batches"] for r in b["collected"].values())
    print(json.dumps({"ready": sorted(cid.split("-")[0] for b in st["batches"] for cid, r in b["collected"].items()
                                      if r.get("applied")),
                      "failed": {cid: r.get("error") for b in st["batches"] for cid, r in b["collected"].items()
                                 if not r.get("applied")}, "cost_usd": round(tot, 3)}, ensure_ascii=False))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prep")
    p.add_argument("films", nargs="*")
    p.add_argument("--all", action="store_true")
    li = sub.add_parser("list")
    li.add_argument("films", nargs="*")
    li.add_argument("--all", action="store_true")
    s = sub.add_parser("submit")
    s.add_argument("--films", default="")
    s.add_argument("--all", action="store_true")
    s.add_argument("--budget-left", type=float, required=True)
    s.add_argument("--via-gate", action="store_true")
    c = sub.add_parser("collect")
    c.add_argument("--wait", action="store_true")
    a = ap.parse_args()
    if a.cmd in ("prep", "list"):
        films = all_films() if a.all else a.films
        (cmd_prep if a.cmd == "prep" else cmd_list)(films)
    elif a.cmd == "submit":
        if not a.via_gate:
            sys.exit("Chỉ gửi qua đầu mối: python tools/api_budget.py seo-submit -- --films P01,P02")
        films = all_films() if a.all else [x.strip() for x in a.films.split(",") if x.strip()]
        missing = [f for f in films if not os.path.exists(os.path.join(OUT, f, f"{f}.prep.json"))]
        if missing:
            sys.exit(f"Chưa chạy prep cho: {', '.join(missing)}")
        sys.exit(cmd_submit(a.budget_left, films))
    else:
        cmd_collect(a.wait)


if __name__ == "__main__":
    main()
