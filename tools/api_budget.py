"""Đầu mối duy nhất gọi Claude API trong một lượt sản xuất, với sổ chi chung.

Sổ chi gốc là bible/api_spend.json (USD cộng dồn mọi lần chạy, ghi dưới khóa file
bởi tools/claude_build_assets.py). Tệp này thêm mức chặn cho từng lượt:

    python tools/api_budget.py start --stop 18 --max 50   # mở lượt, chốt mốc sổ hiện tại
    python tools/api_budget.py status                     # đã chi trong lượt / còn lại tới mức dừng
    python tools/api_budget.py build -- --type characters --ids NV053,NV054
                                                          # gọi claude_build_assets.py qua đầu mối này
    python tools/api_budget.py densify-submit -- --pending   # gửi lô làm dày kịch bản (claude_densify.py)

Lệnh build tự đặt --budget = mốc + mức dừng − đệm một lượt gọi xấu nhất, và --workers 1
để không có hai lượt gọi chạy song song vượt mức. Hết hạn mức thì từ chối gọi, thoát mã 3.
Không gọi API nào khác ngoài đường này. Không tự nạp thêm tiền.
"""
import argparse, datetime, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPEND = os.path.join(ROOT, "bible", "api_spend.json")
TURN = os.path.join(ROOT, "bible", "api_budget_turn.json")
# chi phí xấu nhất của một lượt gọi trong claude_build_assets.py: opus, 64k token ra, ~60k vào
WORST_CALL_USD = 64000 * 20.0 / 1e6 + 60000 * 4.0 / 1e6


def ledger():
    return json.load(open(SPEND))["usd"] if os.path.exists(SPEND) else 0.0


def turn():
    if not os.path.exists(TURN):
        sys.exit("Chưa mở lượt: chạy `python tools/api_budget.py start --stop 18 --max 50`")
    return json.load(open(TURN))


def reserved():
    """tiền giữ chỗ của các lô làm dày đã gửi mà chưa thu kết quả (chưa vào sổ)."""
    p = os.path.join(ROOT, "bible", "api_densify_state.json")
    if not os.path.exists(p):
        return 0.0
    st = json.load(open(p, encoding="utf-8"))
    return round(sum(v for b in st["batches"] for cid, v in b["reserve"].items() if cid not in b["collected"]), 4)


def status():
    t = turn()
    spent = round(ledger() - t["baseline_usd"], 4)
    res = reserved()
    left = round(t["stop_usd"] - spent - res, 4)
    return {"baseline_usd": t["baseline_usd"], "ledger_usd": ledger(), "spent_this_turn": spent,
            "reserved_pending": res, "stop_usd": t["stop_usd"], "max_usd": t["max_usd"], "left_to_stop": left,
            "can_call": left > WORST_CALL_USD, "opened": t["opened"]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("start")
    s.add_argument("--stop", type=float, required=True, help="dừng gọi khi chi trong lượt chạm mức này (USD)")
    s.add_argument("--max", type=float, required=True, help="trần đã duyệt cho lượt (USD)")
    s.add_argument("--baseline", type=float, help="mốc sổ khi mở lượt (mặc định: giá trị hiện tại)")
    sub.add_parser("status")
    b = sub.add_parser("build")
    b.add_argument("rest", nargs=argparse.REMAINDER)
    dz = sub.add_parser("densify-submit")
    dz.add_argument("rest", nargs=argparse.REMAINDER)
    a = ap.parse_args()

    if a.cmd == "start":
        if a.stop > a.max:
            sys.exit("--stop phải ≤ --max")
        base = a.baseline if a.baseline is not None else ledger()
        json.dump({"baseline_usd": base, "stop_usd": a.stop, "max_usd": a.max,
                   "opened": datetime.datetime.now().astimezone().isoformat(timespec="seconds")},
                  open(TURN, "w"), indent=2)
        print(json.dumps(status(), ensure_ascii=False))
    elif a.cmd == "status":
        print(json.dumps(status(), ensure_ascii=False))
    elif a.cmd == "densify-submit":
        st = status()
        rest = [x for x in a.rest if x != "--"]
        if any(x.startswith("--budget") for x in rest):
            sys.exit("Không tự đặt --budget-left: đầu mối này đặt thay")
        # claude_densify tự trừ tiền giữ chỗ của lô đang chờ; ở đây chỉ chuyển phần còn lại theo sổ
        left = round(st["baseline_usd"] + st["stop_usd"] - st["ledger_usd"], 4)
        if left - st["reserved_pending"] <= 0.5:
            print(json.dumps(st, ensure_ascii=False))
            print("Hết hạn mức của lượt: không gọi API.", file=sys.stderr)
            sys.exit(3)
        cmd = [sys.executable, os.path.join(ROOT, "tools", "claude_densify.py"), "submit", *rest,
               "--budget-left", str(left), "--via-gate"]
        print("gọi:", " ".join(cmd), file=sys.stderr)
        rc = subprocess.call(cmd, cwd=ROOT)
        print(json.dumps(status(), ensure_ascii=False))
        sys.exit(rc)
    else:
        st = status()
        if not st["can_call"]:
            print(json.dumps(st, ensure_ascii=False))
            print("Hết hạn mức của lượt: không gọi API.", file=sys.stderr)
            sys.exit(3)
        rest = [x for x in a.rest if x != "--"]
        if any(x.startswith("--budget") or x.startswith("--workers") for x in rest):
            sys.exit("Không tự đặt --budget/--workers: đầu mối này đặt thay")
        ceiling = round(st["baseline_usd"] + st["stop_usd"] - WORST_CALL_USD, 4)
        cmd = [sys.executable, os.path.join(ROOT, "tools", "claude_build_assets.py"), *rest,
               "--budget", str(ceiling), "--workers", "1"]
        print("gọi:", " ".join(cmd), file=sys.stderr)
        rc = subprocess.call(cmd, cwd=ROOT)
        print(json.dumps(status(), ensure_ascii=False))
        sys.exit(rc)


if __name__ == "__main__":
    main()
