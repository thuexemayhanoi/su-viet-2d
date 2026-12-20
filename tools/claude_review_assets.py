# -*- coding: utf-8 -*-
"""Opus duyệt lại ảnh xem trước của mọi tài sản qua Claude API, theo một chuẩn chung (không phải model tự chấm bài mình).

  python tools/claude_review_assets.py                 # ghép out/previews/*.png thành tấm lớn, gửi Opus, ghi kết quả
  python tools/claude_review_assets.py --dry-run       # chỉ ghép tấm, không gọi API

Mỗi món nhận một kết luận: "ok" (dùng được trong phim) hoặc "loi" (hỏng rõ, cần làm lại) kèm lỗi.
Kết quả ghi vào bible/assets_progress.json: trường "opus_duyet" = {"ket_luan", "loi"}; món "loi" bị đặt ok = False.
Ngưỡng điểm trong tools/claude_build_assets.py không đổi."""
import argparse, base64, json, os, re, sys
import cairo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import claude_build_assets as cb  # noqa: E402

SHEETS = os.path.join(cb.ROOT, "out", "review_sheets")
GRID = {"characters": (2, 3), "props": (3, 3), "animals": (3, 3), "settings": (3, 3)}
W = 1560

PROMPT = """Bạn là đạo diễn duyệt tài sản cho series hoạt hình 2D cắt giấy "Sử Việt 2D" (lịch sử Việt Nam, vẽ bằng code cairo).
Ảnh là một tấm ghép gồm nhiều ô; góc trên trái mỗi ô có mã món. Mỗi ô là ảnh xem trước của một món ({kind}).
{hint}
Danh sách món trong tấm này:
{items}

Với TỪNG món, kết luận:
- "ok": dùng được trong phim (có thể chưa đẹp, nhưng đọc được, đúng loại, không vỡ hình).
- "loi": hỏng rõ, cần làm lại: vỡ hình/lệch bộ phận, mặt méo không đọc được, sai hẳn loại hoặc thời kỳ, chữ Latin trên
  trang phục/cờ, máu me, ảnh trống hoặc gần như trống, bối cảnh không có chiều sâu hoặc che khoảng giữa dưới cho nhân vật.
Khắt khe nhưng công bằng: chỉ "loi" khi thật sự không dùng được. Trả lời đúng một khối:
```json
{{"<mã>": {{"ket_luan": "ok" | "loi", "loi": "<ngắn gọn, bỏ trống nếu ok>"}}, ...}}
```"""

HINT = {
    "characters": "Ô nhân vật gồm toàn thân các động tác và cận cảnh bust với biểu cảm/khẩu hình; xem kỹ khuôn mặt và trang phục.",
    "props": "Ô gồm vũ khí, phương tiện hoặc đạo cụ ở các trạng thái.",
    "animals": "Ô gồm con vật ở các động tác.",
    "settings": "Ô là bối cảnh nhiều lớp (trời, xa, giữa, gần) theo giờ trong ngày.",
}


def make_sheets(prog):
    os.makedirs(SHEETS, exist_ok=True)
    by = {}
    for iid, rec in sorted(prog.items()):
        png = os.path.join(cb.PREV, f"{iid}.png")
        if rec.get("file") and os.path.exists(png):
            by.setdefault(rec["kind"], []).append(iid)
    out = []
    for kind, ids in by.items():
        cols, rows = GRID[kind]
        n = cols * rows
        tw = W // cols
        th = tw * 9 // 16
        for i in range(0, len(ids), n):
            chunk = ids[i:i + n]
            surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, th * rows)
            c = cairo.Context(surf)
            c.set_source_rgb(1, 1, 1); c.paint()
            for j, iid in enumerate(chunk):
                x, y = (j % cols) * tw, (j // cols) * th
                img = cairo.ImageSurface.create_from_png(os.path.join(cb.PREV, f"{iid}.png"))
                c.save(); c.translate(x, y); c.scale(tw / img.get_width(), th / img.get_height())
                c.set_source_surface(img, 0, 0); c.paint(); c.restore()
                c.set_source_rgb(0, 0, 0); c.rectangle(x, y, tw, th); c.set_line_width(2); c.stroke()
                c.rectangle(x, y, 92, 30); c.fill()
                c.set_source_rgb(1, 1, 0); c.select_font_face("sans", 0, 1); c.set_font_size(22)
                c.move_to(x + 6, y + 23); c.show_text(iid)
            path = os.path.join(SHEETS, f"{kind}_{i // n:03d}.png")
            surf.write_to_png(path)
            out.append((kind, chunk, path))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="claude-opus-5-5")
    ap.add_argument("--effort", default="low")
    ap.add_argument("--budget", type=float, default=113)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    prog = json.load(open(cb.PROGRESS, encoding="utf-8"))
    sheets = make_sheets({k: v for k, v in prog.items() if "opus_duyet" not in v})   # chỉ món chưa duyệt
    todo = [s for s in sheets if any("opus_duyet" not in prog[i] for i in s[1])]
    print(f"{len(sheets)} tấm ghép, cần duyệt {len(todo)}")
    if a.dry_run:
        return
    cb.BUDGET[0] = a.budget
    cb.TASK_BUDGET = 20000
    cl = cb.client()
    system = [{"type": "text", "text": cb.STYLE}]
    bad = 0
    for kind, chunk, path in todo:
        items = "\n".join(f"- {i}: {prog[i].get('ten')}" for i in chunk)
        content = [{"type": "image", "source": {"type": "base64", "media_type": "image/png",
                                                "data": base64.b64encode(open(path, "rb").read()).decode()}},
                   {"type": "text", "text": PROMPT.format(kind=kind, hint=HINT[kind], items=items)}]
        try:
            text, use, cost = cb.ask(cl, a.model, system, content, effort=a.effort, max_tokens=16000)
        except cb.BudgetExceeded as e:
            print(f"dừng: {e}")
            break
        m = re.search(r"```json\s*(\{.*?\})\s*```", text, re.S)
        try:
            res = json.loads(m.group(1)) if m else {}
        except json.JSONDecodeError:
            res = {}
        for iid in chunk:
            r = res.get(iid)
            if not r:
                continue
            verdict = "loi" if r.get("ket_luan") == "loi" else "ok"
            prog[iid]["opus_duyet"] = {"ket_luan": verdict, "loi": r.get("loi", "")}
            if verdict == "loi":
                bad += 1
                prog[iid]["ok"] = False
                prog[iid]["nguong"] = None
                prog[iid].setdefault("issues", []).append("Opus duyệt ảnh: " + r.get("loi", ""))
        # ghi tiến độ sau mỗi tấm (dưới khóa, như claude_build_assets.save_progress)
        import fcntl
        with open(cb.PROGRESS + ".lock", "w") as lk:
            fcntl.flock(lk, fcntl.LOCK_EX)
            cur = json.load(open(cb.PROGRESS, encoding="utf-8"))
            for iid in chunk:
                if iid in cur and "opus_duyet" in prog[iid]:
                    cur[iid].update({k: prog[iid][k] for k in ("opus_duyet", "ok", "nguong", "issues") if k in prog[iid]})
            with open(cb.PROGRESS + ".tmp", "w", encoding="utf-8") as f:
                json.dump(cur, f, ensure_ascii=False, indent=1)
            os.replace(cb.PROGRESS + ".tmp", cb.PROGRESS)
        print(f"{os.path.basename(path)}: {sum(1 for i in chunk if prog[i].get('opus_duyet', {}).get('ket_luan') == 'loi')} lỗi / "
              f"{len(chunk)}  {cost:.3f} USD (tổng {cb.SPENT[0]:.2f})", flush=True)
    print(f"Xong: {bad} món bị Opus đánh dấu lỗi.")


if __name__ == "__main__":
    main()
