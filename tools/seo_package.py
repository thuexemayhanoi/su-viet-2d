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


def chapters(fid, plan):
    """mốc chương theo cảnh của kịch bản (YouTube: mốc đầu 0:00, mỗi chương ≥ 10 s)."""
    sp = jload(os.path.join(ROOT, "screenplay", "films", f"{fid}.json"))
    out = []
    for sc in sp["scenes"]:
        t = float(sc["start"])
        beats = sc.get("beat_timeline") or sc.get("beats") or []
        if isinstance(beats, str):
            try:
                beats = json.loads(beats.replace("'", '"'))
            except ValueError:
                beats = []
        first = ""
        if beats:
            b = beats[0]
            first = b.get("description", "") if isinstance(b, dict) else str(b)
        title = re.sub(r"\s+", " ", first).strip().rstrip(".") or sc["id"]
        if out and t - out[-1]["t"] < 10:
            continue
        out.append({"t": t, "time": hms(t), "scene": sc["id"], "title": subs_numerals(title)[:70]})
    if out:
        out[0]["t"], out[0]["time"] = 0.0, "0:00"
    return out


def keywords(f, sp):
    kw = [f.get("chu_tuong"), f.get("doi_thu"), f.get("ten"), f.get("nam"), f.get("phan"),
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
    for name in (f.get("chu_tuong"),):
        if name:
            tags.append("#" + re.sub(r"\W+", "", name.title().replace(" ", "")))
    m = re.search(r"(\d{3,4})", subs_numerals(f.get("ten", "") + " " + (f.get("nam") or "")))
    if m:
        tags.append("#Năm" + m.group(1))
    return tags[:6]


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
    if len(title) > 100:
        title = f"{ten} | {SERIES}"
    short = ten.split("–")[-1].strip()
    jpg = os.path.join(od, f"{fid}_thumbnail.jpg")
    t = args.frame if args.frame is not None else pick_frame(plan)
    size = thumbnail(fid, mp4, short, f"{f.get('chu_tuong') or ''} · {subs_numerals(f.get('nam') or '')}".strip(" ·"),
                     jpg, t)
    chs = chapters(base, plan) if not fid.startswith("PILOT_") else []
    dur = plan["total_ms"] / 1000.0
    desc = [
        f"{ten}. {sp.get('context', '').strip()}",
        # trường "outcome"/"historical_limits" của kịch bản có ghi chú nội bộ cho người viết → không đưa
        # vào mô tả công khai; bản mô tả hoàn chỉnh viết sau khi đủ 50 phim (có thể qua Claude API).
        "",
        *(["Chương:"] + [f"{c['time']} {c['title']}" for c in chs] + [""] if chs else []),
        "Lưu ý: hình là cảnh tái dựng minh họa; lời thoại nhân vật là hư cấu nghệ thuật, không phải trích sử liệu. "
        "Chi tiết truyền thuyết được nói rõ là truyền thuyết.",
        "Giọng dẫn chuyện được tạo bằng AI (VieNeu-TTS, giọng Ngọc Linh).",
        f"Nguồn tham khảo chính: {f.get('nguon') or ', '.join(sp.get('sources', []))}.",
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
        "ai_generated": {"voice": "VieNeu-TTS v3 Turbo (Ngọc Linh)", "visuals": "dựng bằng code (cairo), cảnh tái dựng",
                         "disclosure": "Nội dung có giọng đọc tạo bằng AI"},
        "sources": sp.get("sources", []), "historical_limits": sp.get("historical_limits", ""),
    }
    json.dump(meta, open(os.path.join(od, f"{fid}.seo.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({"dir": od, "title": title, "thumbnail_bytes": size, "chapters": len(chs)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
