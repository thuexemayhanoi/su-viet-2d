# -*- coding: utf-8 -*-
"""Giao một việc sửa code cho Claude API: gửi đề bài + các file liên quan, nhận lại file hoàn chỉnh.

  python tools/claude_code_task.py --task docs/tasks/noi_tai_san.md --files engine/sprites.py engine/render.py ...
  python tools/claude_code_task.py --task ... --files ... --dry-run     # chỉ in prompt, không gọi API

Model trả lời theo khuôn:
  === FILE: <đường dẫn tương đối> ===
  ```python
  <toàn bộ nội dung file>
  ```
Script ghi đè đúng các file đó (chỉ trong engine/, tools/, battles/), dùng chung sổ chi phí và trần --budget với
tools/claude_build_assets.py. Không đụng data/*.json, bible/*.xlsx hay out/."""
import argparse, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import claude_build_assets as cb  # noqa: E402

ROOT = cb.ROOT
ALLOWED = ("engine/", "tools/", "battles/")
FENCE = re.compile(r"=== FILE: (?P<path>[^\n=]+?) ===\s*\n```[a-zA-Z]*\n(?P<body>.*?)\n```", re.S)


def read(rel, limit=None):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        text = f.read()
    return text if limit is None else text[:limit]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", required=True, help="file .md chứa đề bài")
    ap.add_argument("--files", nargs="+", default=[], help="file gửi kèm nguyên văn (có thể được sửa)")
    ap.add_argument("--context", nargs="*", default=[], help="file gửi kèm để tham khảo; dạng path hoặc path:sốKýTự")
    ap.add_argument("--model", default="claude-opus-5-5")
    ap.add_argument("--effort", default="high")
    ap.add_argument("--budget", type=float, default=68)
    ap.add_argument("--task-budget", type=int, default=60000)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    parts = [read(a.task)]
    for rel in a.files:
        parts.append(f"=== FILE: {rel} ===\n```python\n{read(rel)}\n```")
    for spec in a.context:
        rel, _, lim = spec.partition(":")
        parts.append(f"--- Tham khảo (không sửa): {rel} ---\n```\n{read(rel, int(lim) if lim else None)}\n```")
    parts.append("Trả lời: giải thích ngắn (dưới 15 dòng) rồi in TOÀN BỘ nội dung mỗi file bạn tạo hoặc sửa theo đúng khuôn\n"
                 "=== FILE: <đường dẫn> ===\n```python\n...\n```\nKhông in file không đổi. Chỉ được ghi trong engine/, tools/, battles/."
                 + cb.THINK_NOTE.replace("40 nghìn", f"{a.task_budget // 1000} nghìn"))
    content = "\n\n".join(parts)
    if a.dry_run:
        print(content[:3000], f"\n... ({len(content)} ký tự)")
        return

    cb.BUDGET[0] = a.budget
    cb.SPENT[0] = json.load(open(cb.SPEND))["usd"] if os.path.exists(cb.SPEND) else 0.0
    cb.TASK_BUDGET = a.task_budget
    text, use, cost = cb.ask(cb.client(), a.model, cb.system_blocks(), content, effort=a.effort)
    print(text.split("=== FILE:")[0].strip())
    wrote = []
    for m in FENCE.finditer(text):
        rel = m.group("path").strip()
        if not rel.startswith(ALLOWED) or ".." in rel:
            print(f"BỎ QUA (ngoài vùng được ghi): {rel}")
            continue
        p = os.path.join(ROOT, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(m.group("body") + "\n")
        wrote.append(rel)
    print(f"Đã ghi: {wrote or 'không file nào'}  |  {cost:.3f} USD  (tổng {cb.SPENT[0]:.2f}/{a.budget:.0f})")


if __name__ == "__main__":
    main()
