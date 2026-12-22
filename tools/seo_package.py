#!/usr/bin/env python3
"""Gói SEO cho một phim đã xong: SRT + JPG thumbnail + JSON (tiêu đề, mô tả, từ khóa, hashtag, metadata).

  python tools/seo_package.py P13            # → out/seo/P13/{P13.srt, P13_thumbnail.jpg, P13.seo.json}
  python tools/seo_package.py P13 --frame 1234.5   # chọn khung nền thumbnail (giây trong phim)

Chủ dự án (21/12/2026): làm gói này SAU khi đủ 50 phim; nơi lưu hỏi lại lúc đó. Công cụ chỉ đọc dữ liệu
trong repo (data/films.json, screenplay/films/<P>.json, out/films/<P>/plan.json) và MP4/SRT đã xuất,
chạy CPU, không gọi API. Mô tả không thêm sử liệu ngoài kịch bản; ghi rõ cảnh tái dựng, lời thoại hư cấu
và giọng đọc AI (Luật Trí tuệ nhân tạo 134/2025/QH15: nội dung AI phát hành phải được đánh dấu).
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from vi_numerals import subs_numerals  # noqa: E402

SERIES = "Sử Việt 2D"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def jload(p):
    return json.load(open(p, encoding="utf-8"))


def hms(sec):
    sec = int(round(sec))
    h, m, s = sec // 3600, (sec % 3600) // 60, sec % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def _names(*fields):
    """tách danh sách tên trong một trường ("Trần Bình Trọng, Trần Nhân Tông") thành từng tên."""
    out = []
    for v in fields:
        for n in re.split(r"\s*(?:,|;|/|\bvà\b)\s*", v or ""):
            n = n.strip(" .")
            if n and n not in out:
                out.append(n)
    return out


def _clean(s):
    s = re.sub(r"\s*\([^)]*\)", "", s or "")          # "Thành Cổ Loa (vòng xoắn)" → "Thành Cổ Loa"
    return re.sub(r"\s+", " ", s).strip(" .–-")


_META = ("màn hình", "khung hình", "cận cảnh", "đoạn phim", "ống kính", "máy quay", "tập trước", "tập sau",
         "tập này", "ngọc linh", "trong phim", "xin hẹn", "xin khép", "các bạn")   # máy 5: câu chào kết, câu về tập phim


def _lead(sc, narrator, budget=64):
    """câu đầu (không nói về máy quay/tập phim) trong lời dẫn của cảnh, gọn ≤ budget ký tự: cắt ở dấu phẩy hoặc
    ranh giới từ, thêm " …"."""
    for ln in sc.get("lines") or []:
        if ln.get("speaker") != narrator:
            continue
        for sent in re.split(r"(?<=[.!?…])\s+", (ln.get("text") or "").strip()):
            sent = subs_numerals(re.sub(r"\s+", " ", sent)).strip().rstrip(".!?…")
            if not sent or any(w in sent.lower() for w in _META):
                continue
            if len(sent) > budget:
                cut = sent[:budget]
                k = cut.rfind(",")
                sent = cut[:k] if k >= budget * 0.45 else cut[:cut.rfind(" ")] + " …"
            return sent
    return ""


_CODE_RE = re.compile(r"\bBible\b|\b(?:BC|NV|CV|QC|K|T|P|S|V)\d{2,3}\b|truyền thuật|\bsprite\b", re.I)


def public_text(s):
    """chữ công khai (mô tả): mã nội bộ của dự án đổi thành tên người xem đọc được.
    "(P21)" sau một tên đã nói → bỏ; P19 → tên phim; T21 → tên trận (QA 22/12: máy 4 báo lộ "Bible", mã BC/T)."""
    films = jload(os.path.join(ROOT, "data", "films.json"))
    battles = jload(os.path.join(ROOT, "data", "battles.json"))
    s = re.sub(r"\s*\((?:P|T)\d\d\)", "", s or "")

    def name(m):
        k = m.group(0)
        src = films if k[0] == "P" else battles
        return f"“{subs_numerals(_clean(src[k]['ten']))}”" if k in src else k
    return re.sub(r"\b[PT]\d\d\b", name, s)


def public_sources(sp, f):
    """nguồn công khai: tên tài liệu, nơi xuất bản, đường dẫn (không dùng mã S.. nội bộ)."""
    lib = jload(os.path.join(ROOT, "screenplay", "sources.json"))
    out = []
    for sid in sp.get("sources", []):
        e = lib.get(sid) or {}
        if e.get("title"):
            out.append({k: e[k] for k in ("title", "publisher", "url") if e.get(k)})
    return out


def leaks(obj):
    """các mã nội bộ còn trong phần công khai (rỗng = sạch)."""
    return sorted(set(m.group(0) for m in _CODE_RE.finditer(json.dumps(obj, ensure_ascii=False))))


def chapters(fid, plan):
    """mốc chương theo cảnh của kịch bản (YouTube: mốc đầu 0:00, mỗi chương ≥ 10 s).

    Tên chương: cảnh trận → tên trận; cảnh khác → câu đầu lời dẫn của cảnh (người xem phân biệt được từng chương;
    máy 3, máy 5 báo 22/12: tên bối cảnh lặp xen kẽ khó dùng), cảnh dàn dựng ghi "Hư cấu:"; không có lời dẫn dùng
    được thì tên bối cảnh trong Bible. Không lấy ghi chú đạo diễn của nhịp (mã nội bộ, chỉ dẫn máy quay)."""
    sp = jload(os.path.join(ROOT, "screenplay", "films", f"{fid}.json"))
    settings = jload(os.path.join(ROOT, "data", "settings.json"))
    battles = jload(os.path.join(ROOT, "data", "battles.json"))
    narrator = sp.get("narrator") or "Ngọc Linh"
    out = []
    for sc in sp["scenes"]:
        t = float(sc["start"])
        br = sc.get("battle_ref")
        if br and br in battles:
            title = _clean(battles[br].get("ten"))
            if (battles[br].get("loai") != "Không giao chiến"     # "Giảng hòa" không phải một trận
                    and not re.search(r"(?i)trận|đánh|chiến|chiếm|vây|công|phá|tiến|rút|khởi nghĩa|truy|kích|vượt", title)):
                title = "Trận " + title                  # "Hàm Tử" → "Trận Hàm Tử"
        else:
            pre = "Hư cấu: " if sc.get("label") == "dramatization" else ""
            title = (_lead(sc, narrator, 64 - len(pre))
                     or _clean((settings.get(sc.get("setting") or "") or {}).get("ten")) or "Bối cảnh")
            if pre and "hư cấu" not in title.lower() and "tưởng tượng" not in title.lower():
                title = pre + title
        title = subs_numerals(title)[:72]
        if out and (out[-1]["title"] == title or t - out[-1]["t"] < 10):
            continue
        out.append({"t": t, "time": hms(t), "scene": sc["id"], "title": title})
    if out:
        out[0]["t"], out[0]["time"] = 0.0, "0:00"
    return out if len(out) >= 3 else []        # YouTube cần ít nhất 3 chương


def keywords(f, sp):
    kw = [*_names(f.get("chu_tuong"), f.get("doi_thu")), f.get("ten"), f.get("nam"), f.get("phan"),
          "lịch sử Việt Nam", "phim hoạt hình lịch sử", "sử Việt", "chiến tranh Việt Nam cổ trung đại"]
    for part in re.split(r"[–\-:]", f.get("ten", "")):
        kw.append(part.strip())
    out, seen = [], set()
    for k in kw:
        k = (k or "").strip()
        if k and k.lower() not in seen and len(k) <= 60:
            seen.add(k.lower())
            out.append(subs_numerals(k))
    return out[:15]


def hashtags(f):
    tags = ["#LịchSửViệtNam", "#SửViệt", "#PhimHoạtHìnhLịchSử"]
    for name in _names(f.get("chu_tuong"))[:3]:          # mỗi người một hashtag, không gộp tên
        tags.append("#" + re.sub(r"\W+", "", name.title().replace(" ", "")))
    m = re.search(r"(\d{3,4})", subs_numerals(f.get("ten", "") + " " + (f.get("nam") or "")))
    if m:
        tags.append("#Năm" + m.group(1))
    return tags[:8]


def thumbnail(fid, mp4, title, sub, out_jpg, t):
    """khung phim + dải tối + tiêu đề lớn; 1280×720 JPG < 2 MB (giới hạn thumbnail YouTube)."""
    frame = out_jpg + ".png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", mp4, "-frames:v", "1",
                    "-vf", "scale=1280:720", frame], check=True)
    import cairo
    img = cairo.ImageSurface.create_from_png(frame)
    W, H = img.get_width(), img.get_height()
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(surf)
    c.set_source_surface(img, 0, 0); c.paint()
    g = cairo.LinearGradient(0, H * 0.45, 0, H)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.0)
    g.add_color_stop_rgba(1, 0, 0, 0, 0.82)
    c.rectangle(0, 0, W, H); c.set_source(g); c.fill()

    def text(s, size, y, rgb, face):
        c.select_font_face(face, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        c.set_font_size(size)
        while c.text_extents(s).x_advance > W * 0.92 and size > 20:
            size -= 2
            c.set_font_size(size)
        e = c.text_extents(s)
        x = (W - e.x_advance) / 2
        c.move_to(x, y); c.text_path(s)
        c.set_source_rgb(0.05, 0.03, 0.02); c.set_line_width(size * 0.12); c.stroke_preserve()
        c.set_source_rgb(*rgb); c.fill()

    text(title.upper(), 92, H * 0.80, (1.0, 0.86, 0.35), "DejaVu Serif")
    text(sub, 44, H * 0.92, (1.0, 1.0, 1.0), "DejaVu Sans")
    c.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(26)
    c.move_to(28, 46); c.set_source_rgba(1, 1, 1, 0.9); c.show_text(SERIES)
    surf.write_to_png(frame)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", frame, "-q:v", "3", out_jpg], check=True)
    os.remove(frame)
    return os.path.getsize(out_jpg)


def pick_frame(plan):
    """giữa đoạn trận dài nhất (thường có chủ tướng và quân); không có trận thì giữa phim."""
    segs = [s for s in plan["segments"] if s.get("renderer") == "battle"] or plan["segments"]
    s = max(segs, key=lambda x: x["dur_ms"])
    return (s["t0_ms"] + s["dur_ms"] * 0.5) / 1000.0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("film")
    ap.add_argument("--frame", type=float, help="giây trong phim cho nền thumbnail")
    ap.add_argument("--out", default=os.path.join(ROOT, "out", "seo"))
    args = ap.parse_args()
    fid = args.film
    fdir = os.path.join(ROOT, "out", "films", fid)
    mp4, srt = os.path.join(fdir, f"{fid}.mp4"), os.path.join(fdir, f"{fid}.srt")
    for p in (mp4, srt):
        if not os.path.exists(p):
            sys.exit(f"thiếu {p}: phim chưa xuất xong")
    plan = jload(os.path.join(fdir, "plan.json"))
    base = fid.replace("PILOT_", "")
    films = jload(os.path.join(ROOT, "data", "films.json"))
    f = films[base]
    sp = jload(os.path.join(ROOT, "screenplay", "films", f"{base}.json"))
    od = os.path.join(args.out, fid)
    os.makedirs(od, exist_ok=True)

    shutil.copyfile(srt, os.path.join(od, f"{fid}.srt"))
    ten = subs_numerals(f["ten"])
    title = f"{ten} | {f['phan']} | {SERIES}"
    if len(title) > 100:                       # giữ "Phần N" như mẫu chung, bỏ tên phần dài
        title = f"{ten} | {f['phan'].split('–')[0].strip()} | {SERIES}"
    if len(title) > 100:
        title = f"{ten} | {SERIES}"
    short = ten.split("–")[-1].strip()
    jpg = os.path.join(od, f"{fid}_thumbnail.jpg")
    t = args.frame if args.frame is not None else pick_frame(plan)
    lead = _names(f.get("chu_tuong"))
    who = ", ".join(lead[:2]) + (" …" if len(lead) > 2 else "")      # dòng phụ ngắn, đọc được cỡ điện thoại
    size = thumbnail(fid, mp4, short, f"{who} · {subs_numerals(f.get('nam') or '')}".strip(" ·"), jpg, t)
    chs = chapters(base, plan) if not fid.startswith("PILOT_") else []
    dur = plan["total_ms"] / 1000.0
    srcs = public_sources(sp, f)
    desc = [
        f"{ten}. {public_text(sp.get('context', '').strip())}",
        # trường "outcome"/"historical_limits" của kịch bản có ghi chú nội bộ cho người viết → không đưa
        # vào mô tả công khai; bản mô tả hoàn chỉnh viết sau khi đủ 50 phim (có thể qua Claude API).
        "",
        *(["Chương:"] + [f"{c['time']} {c['title']}" for c in chs] + [""] if chs else []),
        "Lưu ý: hình là cảnh tái dựng minh họa; lời thoại nhân vật là hư cấu nghệ thuật, không phải trích sử liệu. "
        "Chi tiết truyền thuyết được nói rõ là truyền thuyết.",
        "Giọng dẫn chuyện Sử Việt được tạo bằng AI (VieNeu-TTS).",
        f"Nguồn tham khảo chính: {f.get('nguon') or '; '.join(x['title'] for x in srcs)}.",
        "",
        " ".join(hashtags(f)),
    ]
    meta = {
        "film_id": fid, "series": SERIES, "part": f.get("phan"), "title": title, "title_len": len(title),
        "description": "\n".join(x for x in desc if x is not None).strip(),
        "keywords": keywords(f, sp), "hashtags": hashtags(f), "chapters": chs,
        "language": "vi", "caption_file": f"{fid}.srt", "caption_language": "vi",
        "thumbnail": os.path.basename(jpg), "thumbnail_bytes": size, "thumbnail_frame_s": round(t, 2),
        "duration_s": round(dur, 2), "matrix_minutes": f.get("phut"),
        "category": "Education", "made_for_kids": False,
        "ai_generated": {"voice": "VieNeu-TTS v3 Turbo — giọng dẫn chuyện Sử Việt", "visuals": "dựng bằng code (cairo), cảnh tái dựng",
                         "disclosure": "Nội dung có giọng đọc tạo bằng AI"},
        "sources": srcs,
        # provenance kỹ thuật và ghi chú người viết: nội bộ (CLAUDE.md: giữ preset, không đăng công khai)
        "internal": {"tts_preset": "Ngọc Linh", "source_ids": sp.get("sources", []),
                     "historical_limits": sp.get("historical_limits", ""),
                     "note": "nội bộ — không đưa vào tiêu đề/mô tả/thẻ công khai"},
    }
    pub = {k: meta[k] for k in ("title", "description", "keywords", "hashtags", "chapters", "ai_generated", "sources")}
    public = json.dumps(pub, ensure_ascii=False)
    bad = leaks({k: v for k, v in pub.items() if k not in ("sources", "chapters")}) + leaks([c["title"] for c in chs]) \
        + leaks([x.get("title") for x in srcs])      # "scene" của chương là mã tham chiếu, không hiện công khai
    if bad:
        sys.exit(f"{fid}: SEO_LEAK — phần công khai của gói SEO còn mã/ghi chú nội bộ: {', '.join(bad)}")
    import unicodedata
    folded = "".join(c for c in unicodedata.normalize("NFD", public.lower()) if unicodedata.category(c) != "Mn")
    if re.search(r"ngoc\W*linh", folded):
        sys.exit(f"{fid}: BRAND_TTS — phần công khai của gói SEO còn tên preset 'Ngọc Linh'")
    json.dump(meta, open(os.path.join(od, f"{fid}.seo.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({"dir": od, "title": title, "thumbnail_bytes": size, "chapters": len(chs)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
