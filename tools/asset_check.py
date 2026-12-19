# -*- coding: utf-8 -*-
"""Công cụ cho Claude Code khi tự dựng tài sản (không cần khóa API).

  python tools/asset_check.py todo --type characters --rank A -n 5   # 5 món tiếp theo chưa làm: dữ liệu + hợp đồng hàm + mục tiêu
  python tools/asset_check.py preview NV093 NV149                      # chạy thử module, render out/previews/<ID>.png, báo ms/khung
  python tools/asset_check.py done NV093 --scores '{"Khuôn mặt nhân vật": 8, ...}'   # ghi điểm tự chấm vào tiến độ
  python tools/asset_check.py status                                   # đã làm bao nhiêu / 330
"""
import argparse, json, os, sys, traceback

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import claude_build_assets as cb   # dùng chung danh sách món, hợp đồng hàm, mục tiêu và hàm render


class A:  # tham số giả cho items_for
    def __init__(self, ids=None, rank=None):
        self.ids, self.rank = ids, rank


def all_items(kind="all", rank=None, ids=None):
    items, kits = cb.items_for(kind, A(ids, rank))
    return items, kits


def prog():
    return json.load(open(cb.PROGRESS, encoding="utf-8")) if os.path.exists(cb.PROGRESS) else {}


def cmd_todo(a):
    items, kits = all_items(a.type, a.rank)
    p = prog()
    todo = [x for x in items if not p.get(x[1], {}).get("ok")][: a.n]
    for kind, iid, row in todo:
        print(f"=== {iid} ({kind}) -> engine/assets/{kind}/{iid}.py")
        print(json.dumps(row, ensure_ascii=False))
        print("kit:", json.dumps(cb.kit_for(kind, row, kits), ensure_ascii=False))
    if todo:
        kinds = sorted({k for k, _, _ in todo})
        for k in kinds:
            print(f"\n--- Hợp đồng hàm cho {k} ---\n{cb.CONTRACTS[k]}\nMục tiêu: {json.dumps(cb.TARGETS[k], ensure_ascii=False)}")
        print("\n--- Phong cách ---\n" + cb.STYLE)
    print(f"\nCòn {len([x for x in items if not p.get(x[1], {}).get('ok')])} món chưa đạt trong nhóm này.")


def cmd_preview(a):
    items, kits = all_items("all")
    idx = {i: (k, r) for k, i, r in items}
    os.makedirs(cb.PREV, exist_ok=True)
    for iid in a.ids:
        if iid not in idx:
            print(f"{iid}: không có trong series bible"); continue
        kind, row = idx[iid]
        path = os.path.join(cb.ASSETS, kind, f"{iid}.py")
        png = os.path.join(cb.PREV, f"{iid}.png")
        if not os.path.exists(path):
            print(f"{iid}: chưa có file {path}"); continue
        try:
            ms = cb.preview(kind, path, cb.kit_for(kind, row, kits), png)
            warn = "  (QUÁ CHẬM: cần dưới 50 ms/lần vẽ)" if ms / (19 if kind == "characters" else 4) > 50 else ""
            print(f"{iid}: OK -> {png}  tổng {ms:.0f} ms{warn}")
        except Exception:
            print(f"{iid}: LỖI\n{traceback.format_exc()}")


def cmd_done(a):
    items, _ = all_items("all")
    idx = {i: (k, r) for k, i, r in items}
    kind, row = idx[a.id]
    scores = json.loads(a.scores)
    ok = all(float(scores.get(k, 0)) >= v for k, v in cb.TARGETS[kind].items())
    cb.save_progress(a.id, {"kind": kind, "ten": row.get("ten"), "ok": ok, "scores": scores, "issues": a.issues or [],
                            "model": "claude-code", "tokens": [0, 0], "file": f"engine/assets/{kind}/{a.id}.py"})
    print(f"{a.id}: {'ĐẠT' if ok else 'CHƯA ĐẠT'} {scores}")


def cmd_status(a):
    items, _ = all_items("all")
    p = prog()
    by = {}
    for k, i, _ in items:
        d = by.setdefault(k, [0, 0]); d[1] += 1; d[0] += bool(p.get(i, {}).get("ok"))
    for k, (o, n) in by.items():
        print(f"{k:11s} {o:4d}/{n}")
    print(f"{'tổng':11s} {sum(v[0] for v in by.values()):4d}/{sum(v[1] for v in by.values())}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    t = sp.add_parser("todo"); t.add_argument("--type", default="all"); t.add_argument("--rank"); t.add_argument("-n", type=int, default=5)
    p = sp.add_parser("preview"); p.add_argument("ids", nargs="+")
    d = sp.add_parser("done"); d.add_argument("id"); d.add_argument("--scores", required=True); d.add_argument("--issues", nargs="*")
    sp.add_parser("status")
    a = ap.parse_args()
    {"todo": cmd_todo, "preview": cmd_preview, "done": cmd_done, "status": cmd_status}[a.cmd](a)


if __name__ == "__main__":
    main()
