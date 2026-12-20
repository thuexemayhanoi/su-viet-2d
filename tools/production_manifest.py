"""Sinh docs/production/MANIFEST.csv (50 phim P01–P50) từ Excel Series Bible + kịch bản screenplay/.

Nguồn chuẩn cho ID, tiêu đề, số phút, thứ tự phim và tham chiếu trận là
bible/Su_Viet_2D_Series_Bible.xlsx (sheet Phim, Tran_danh), đọc trực tiếp bằng openpyxl.
Công cụ chỉ đọc; không nhập engine, không render, không TTS, không sửa Excel hay data/*.json.

Cột:
  film_id, title, order, matrix_minutes   — lấy nguyên từ Excel (order = thứ tự dòng trong sheet Phim)
  scene_count                              — số cảnh dựng khi mở rộng: cảnh riêng của Pxx.json
                                             + toàn bộ cảnh của các Txx.json được tham chiếu
  battle_refs                              — "Txx:phút;Tyy:phút" theo thứ tự và số phút Excel
  screenplay_status                        — trạng thái trong screenplay/films/Pxx.json
  mp4_minutes, export_path, qa_status, next_step — cột sản xuất; công cụ để trống và GIỮ NGUYÊN
                                             giá trị đã điền khi chạy lại
  issues                                   — sinh lại mỗi lần: lệch Matrix (MATRIX), trạng thái trận
                                             tham chiếu (TRẬN), issues của kịch bản phim (KỊCH BẢN).
                                             Đoạn bắt đầu bằng "PROD:" (do khâu sản xuất ghi) được giữ lại.

Dùng:
  python tools/production_manifest.py            # ghi docs/production/MANIFEST.csv
  python tools/production_manifest.py --check    # không ghi; exit 1 nếu file cũ/khác
  python tools/production_manifest.py --diff     # in mọi chênh lệch Excel ↔ kịch bản ↔ ma trận
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
XLSX = ROOT / "bible" / "Su_Viet_2D_Series_Bible.xlsx"
OUT = ROOT / "docs" / "production" / "MANIFEST.csv"
TOTAL_MINUTES = 2500
FIELDS = ["film_id", "title", "order", "matrix_minutes", "scene_count", "battle_refs",
          "screenplay_status", "mp4_minutes", "export_path", "qa_status", "issues", "next_step"]
PRODUCTION = ("mp4_minutes", "export_path", "qa_status", "next_step")
TREF = re.compile(r"T\d{2}")
BCREF = re.compile(r"BC\d+")


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def load_bible(path: Path = XLSX):
    """Trả về (films theo thứ tự dòng, battles theo thứ tự dòng) với khóa tiếng Việt gốc."""
    from openpyxl import load_workbook  # chỉ cần khi đọc Excel
    wb = load_workbook(path, data_only=True, read_only=True)

    def sheet(name):
        it = wb[name].iter_rows(values_only=True)
        head = [h.strip() if isinstance(h, str) else h for h in next(it)]
        rows = []
        for r in it:
            if r and r[0]:
                rows.append({h: v for h, v in zip(head, r)})
        return rows

    films = [{"id": str(r["ID"]).strip(), "title": r["Tên phim"], "minutes": r["Thời lượng (phút)"],
              "part": r["Phần"], "refs": TREF.findall(r["Trận trong phim"] or ""), "n_refs": r["Số trận"],
              "settings": BCREF.findall(r["Bối cảnh chính"] or ""), "status": r.get("Trạng thái sản xuất")}
             for r in sheet("Phim")]
    battles = [{"id": str(r["ID"]).strip(), "title": r["Tên trận"], "minutes": r["Phút trên màn"],
                "film": r["Phim"], "part": r["Phần"], "setting": r["Bối cảnh"]}
               for r in sheet("Tran_danh")]
    wb.close()
    return films, battles


def matrix_diff(root: Path, films, battles):
    """Danh sách (id, loại, mức, thông điệp). mức: LECH = lệch cấu trúc; INFO = ghi nhận."""
    sp = root / "screenplay"
    out = []
    add = lambda ident, cat, msg, level="LECH": out.append((ident, cat, level, msg))
    F = {f["id"]: f for f in films}
    B = {b["id"]: b for b in battles}

    # 1. Excel nội bộ
    if [f["id"] for f in films] != [f"P{i:02d}" for i in range(1, 51)]:
        add("*", "excel", "Thứ tự/bộ ID phim trong sheet Phim không phải P01–P50 liên tục")
    if [b["id"] for b in battles] != [f"T{i:02d}" for i in range(1, 82)]:
        add("*", "excel", "Thứ tự/bộ ID trận trong sheet Tran_danh không phải T01–T81 liên tục")
    total = sum(f["minutes"] for f in films)
    if total != TOTAL_MINUTES:
        add("*", "excel", f"Tổng phút phim {total} ≠ {TOTAL_MINUTES}")
    by_film = defaultdict(list)
    for b in battles:
        by_film[b["film"]].append(b["id"])
        if b["film"] not in F:
            add(b["id"], "excel", f"Trận trỏ tới phim không tồn tại {b['film']}")
        elif F[b["film"]]["part"] != b["part"]:
            add(b["id"], "excel", f"Phần của trận khác Phần của phim {b['film']}")
        elif b["setting"] not in F[b["film"]]["settings"]:
            add(b["film"], "excel_setting", f"{b['id']} dùng {b['setting']}, không có trong 'Bối cảnh chính' "
                f"của phim ({', '.join(F[b['film']]['settings'])})", "INFO")
    for f in films:
        if f["refs"] != by_film.get(f["id"], []):
            add(f["id"], "excel", f"Cột 'Trận trong phim' {f['refs']} ≠ Tran_danh.Phim {by_film.get(f['id'], [])}")
        if f["n_refs"] != len(f["refs"]):
            add(f["id"], "excel", f"'Số trận' {f['n_refs']} ≠ {len(f['refs'])} mã trận")
        bm = sum(B[t]["minutes"] for t in f["refs"] if t in B)
        if bm >= f["minutes"]:
            add(f["id"], "excel", f"Phút trận {bm} ≥ phút phim {f['minutes']}")

    # 2. data/*.json (bản xuất của Excel) — chỉ đối chiếu các trường sản xuất dùng
    for kind, src, keys in (("films", F, (("ten", "title"), ("phut", "minutes"))),
                            ("battles", B, (("ten", "title"), ("phut", "minutes"), ("phim", "film")))):
        p = root / "data" / f"{kind}.json"
        data = read_json(p) if p.is_file() else {}
        if set(data) != set(src):
            add("*", "data_export", f"data/{kind}.json khác bộ ID Excel; chạy python tools/excel_to_json.py")
        for ident, item in src.items():
            for dk, ek in keys:
                if ident in data and data[ident].get(dk) != item[ek]:
                    add(ident, "data_export", f"data/{kind}.json {dk}={data[ident].get(dk)!r} ≠ Excel {item[ek]!r}")
        if kind == "films":
            for ident, item in src.items():
                if ident in data and TREF.findall(data[ident].get("tran") or "") != item["refs"]:
                    add(ident, "data_export", "data/films.json 'tran' khác Excel")

    # 3. Hai ma trận CSV của lớp kịch bản
    expected = [b["id"] for b in battles] + [f["id"] for f in films]
    for rel in ("master_matrix.csv", "director/MASTER_DIRECTOR_MATRIX.csv"):
        p = sp / rel
        if not p.is_file():
            add("*", "matrix_csv", f"Thiếu screenplay/{rel}")
            continue
        with p.open(encoding="utf-8-sig", newline="") as fh:
            rows = list(csv.DictReader(fh))
        if [r["id"] for r in rows] != expected:
            add("*", "matrix_csv", f"screenplay/{rel}: thứ tự/bộ ID khác Excel")
        for r in rows:
            item = B.get(r["id"]) or F.get(r["id"])
            if not item:
                continue
            if r["title"] != item["title"]:
                add(r["id"], "matrix_csv", f"screenplay/{rel} title {r['title']!r} ≠ Excel {item['title']!r}")
            if int(r["minutes"]) != item["minutes"]:
                add(r["id"], "matrix_csv", f"screenplay/{rel} minutes {r['minutes']} ≠ Excel {item['minutes']}")
            if "battle_refs" in r and r["kind"] == "films" and int(r["battle_refs"]) != len(item["refs"]):
                add(r["id"], "matrix_csv", f"screenplay/{rel} battle_refs {r['battle_refs']} ≠ {len(item['refs'])}")

    # 4. Kịch bản văn học
    for b in battles:
        p = sp / "battles" / f"{b['id']}.json"
        if not p.is_file():
            add(b["id"], "screenplay", "Chưa có screenplay/battles/%s.json" % b["id"])
            continue
        s = read_json(p)
        if s.get("title") != b["title"]:
            add(b["id"], "screenplay", f"title {s.get('title')!r} ≠ Excel {b['title']!r}")
        if s.get("minutes") != b["minutes"]:
            add(b["id"], "screenplay", f"minutes {s.get('minutes')} ≠ Excel {b['minutes']}")
        if s.get("film") != b["film"]:
            add(b["id"], "screenplay", f"film {s.get('film')} ≠ Excel {b['film']}")
        if s["scenes"][-1]["end"] != b["minutes"] * 60:
            add(b["id"], "screenplay", f"timeline {s['scenes'][-1]['end']} s ≠ {b['minutes'] * 60} s")
    for f in films:
        p = sp / "films" / f"{f['id']}.json"
        if not p.is_file():
            add(f["id"], "screenplay", "Chưa có screenplay/films/%s.json" % f["id"])
            continue
        s = read_json(p)
        if s.get("title") != f["title"]:
            add(f["id"], "screenplay", f"title {s.get('title')!r} ≠ Excel {f['title']!r}")
        if s.get("minutes") != f["minutes"]:
            add(f["id"], "screenplay", f"minutes {s.get('minutes')} ≠ Excel {f['minutes']}")
        if s["scenes"][-1]["end"] != f["minutes"] * 60:
            add(f["id"], "screenplay", f"timeline {s['scenes'][-1]['end']} s ≠ {f['minutes'] * 60} s")
        refs = [(sc["battle_ref"], sc["end"] - sc["start"]) for sc in s["scenes"] if sc.get("battle_ref")]
        if [r for r, _ in refs] != f["refs"]:
            add(f["id"], "screenplay", f"battle_ref {[r for r, _ in refs]} ≠ Excel {f['refs']}")
        for r, d in refs:
            if r in B and d != B[r]["minutes"] * 60:
                add(f["id"], "screenplay", f"{r} chiếm {d} s ≠ {B[r]['minutes'] * 60} s theo Excel")
        acts = [sc.get("act") for sc in s["scenes"]]
        if acts != sorted(acts):
            add(f["id"], "screenplay", f"thứ tự hồi không tăng dần {acts}")
        used = {sc["setting"] for sc in s["scenes"] if not sc.get("battle_ref")}
        for r in f["refs"]:
            bp = sp / "battles" / f"{r}.json"
            if bp.is_file():
                used |= {sc["setting"] for sc in read_json(bp)["scenes"]}
        miss = [x for x in f["settings"] if x not in used]
        if miss:
            add(f["id"], "screenplay_setting", f"'Bối cảnh chính' Excel {miss} không được cảnh nào dùng", "INFO")

    # 5. Kế hoạch đạo diễn
    for kind, items in (("battles", battles), ("films", films)):
        for it in items:
            p = sp / "director" / kind / f"{it['id']}.json"
            if not p.is_file():
                add(it["id"], "director", f"Thiếu screenplay/director/{kind}/{it['id']}.json")
                continue
            d = read_json(p)
            if d.get("title") != it["title"]:
                add(it["id"], "director", f"title {d.get('title')!r} ≠ Excel {it['title']!r}")
            if d.get("duration_ms") != it["minutes"] * 60000:
                add(it["id"], "director", f"duration_ms {d.get('duration_ms')} ≠ {it['minutes'] * 60000}")
            if kind == "films":
                refs = [sc for sc in d["scenes"] if sc.get("battle_ref")]
                if [sc["battle_ref"] for sc in refs] != it["refs"]:
                    add(it["id"], "director", "battle_ref trong kế hoạch khác Excel")
                for sc in refs:
                    if sc["end_ms"] - sc["start_ms"] != B[sc["battle_ref"]]["minutes"] * 60000 or \
                            sc.get("timeline_offset_ms") != sc["start_ms"]:
                        add(it["id"], "director", f"{sc['battle_ref']} sai thời lượng/offset trong kế hoạch")

    # 6. JSON engine gốc (battles/) — chỉ ghi nhận, không phải nguồn số phút
    eng_total, short = 0, 0
    for b in battles:
        files = sorted((root / "battles").glob(b["id"] + "_*.json"))
        if not files:
            add(b["id"], "engine", "Thiếu file engine battles/%s_*.json" % b["id"], "INFO")
            continue
        e = read_json(files[0])
        eng_total += e.get("duration") or 0
        short += (e.get("duration") or 0) < b["minutes"] * 60
        if e.get("title") != b["title"]:
            add(b["id"], "engine", f"{files[0].name} title {e.get('title')!r} ≠ Excel {b['title']!r}", "INFO")
        if e.get("film") != b["film"] or e.get("setting") != b["setting"]:
            add(b["id"], "engine", f"{files[0].name} film/setting khác Excel", "LECH")
    add("*", "engine", f"JSON engine gốc: {eng_total} s ≈ {eng_total / 60:.1f} phút cho 81 trận, "
        f"{short}/81 ngắn hơn Matrix (881 phút); đây là khung demo, không phải nguồn thời lượng", "INFO")
    return out


def build_rows(root: Path, films, battles, diffs, previous):
    sp = root / "screenplay"
    B = {b["id"]: b for b in battles}
    per_id = defaultdict(list)
    for ident, cat, level, msg in diffs:
        if level == "LECH" and ident != "*":
            per_id[ident].append(f"{ident} {msg}")
    rows = []
    for order, f in enumerate(films, 1):
        p = sp / "films" / f"{f['id']}.json"
        script = read_json(p) if p.is_file() else None
        scenes = 0
        tran = []
        for t in f["refs"]:
            bp = sp / "battles" / f"{t}.json"
            if bp.is_file():
                bs = read_json(bp)
                scenes += len(bs["scenes"])
                tran.append(f"{t}={bs['status']}")
            else:
                tran.append(f"{t}=NOT_WRITTEN")
        if script:
            scenes += sum(1 for sc in script["scenes"] if not sc.get("battle_ref"))
        parts = []
        matrix = per_id[f["id"]] + [m for t in f["refs"] for m in per_id[t]]
        if matrix:
            parts.append("MATRIX: " + " / ".join(matrix))
        if tran:
            parts.append("TRẬN: " + ", ".join(tran))
        if script and script.get("issues"):
            parts.append("KỊCH BẢN: " + " / ".join(i.strip() for i in script["issues"]))
        old = previous.get(f["id"], {})
        parts += [x for x in (old.get("issues") or "").split(" || ") if x.startswith("PROD:")]
        row = {"film_id": f["id"], "title": f["title"], "order": order, "matrix_minutes": f["minutes"],
               "scene_count": scenes,
               "battle_refs": ";".join(f"{t}:{B[t]['minutes']}" for t in f["refs"] if t in B),
               "screenplay_status": script["status"] if script else "NOT_WRITTEN",
               "issues": " || ".join(parts)}
        for k in PRODUCTION:
            row[k] = old.get(k, "")
        rows.append({k: row.get(k, "") for k in FIELDS})
    return rows


def render_csv(rows):
    handle = io.StringIO(newline="")
    w = csv.DictWriter(handle, fieldnames=FIELDS, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return handle.getvalue()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--xlsx", type=Path, default=None)
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--check", action="store_true", help="Không ghi; exit 1 nếu MANIFEST.csv khác bản sinh lại.")
    ap.add_argument("--diff", action="store_true", help="In danh sách chênh lệch Excel ↔ kịch bản ↔ ma trận.")
    args = ap.parse_args(argv)
    root = args.root
    out = args.out or root / "docs" / "production" / "MANIFEST.csv"
    films, battles = load_bible(args.xlsx or root / "bible" / "Su_Viet_2D_Series_Bible.xlsx")
    diffs = matrix_diff(root, films, battles)
    if args.diff:
        for ident, cat, level, msg in diffs:
            print(f"{level}\t{cat}\t{ident}\t{msg}")
    fatal = [d for d in diffs if d[0] == "*" and d[2] == "LECH" and d[1] == "excel"]
    if fatal:
        print("Lỗi Excel, không ghi manifest:", fatal, file=sys.stderr)
        return 3
    previous = {}
    if out.is_file():
        with out.open(encoding="utf-8-sig", newline="") as fh:
            previous = {r["film_id"]: r for r in csv.DictReader(fh)}
    rows = build_rows(root, films, battles, diffs, previous)
    text = render_csv(rows)
    total = sum(r["matrix_minutes"] for r in rows)
    lech = sum(1 for d in diffs if d[2] == "LECH")
    print(f"{len(rows)} phim, {total} phút Matrix, {sum(r['scene_count'] for r in rows)} cảnh mở rộng, "
          f"{lech} lệch cấu trúc, {len(diffs) - lech} ghi nhận")
    if args.check:
        current = out.read_text(encoding="utf-8-sig") if out.is_file() else ""
        if current != text:
            print(f"{out} cũ hoặc khác bản sinh lại", file=sys.stderr)
            return 1
        return 0
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8-sig")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
