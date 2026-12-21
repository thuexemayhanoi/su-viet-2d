#!/usr/bin/env python3
"""Chạy lô phim theo thứ tự Matrix: plan → voice → render → mix → qa → nghe lại bằng ASR.

  python tools/film_batch.py P01 P02 P03          # các phim chỉ định
  python tools/film_batch.py --from P01 --to P50  # một khoảng theo thứ tự Matrix
  python tools/film_batch.py --status             # in trạng thái lô

Mỗi bước là một lệnh `tools/film_build.py` có checkpoint theo đoạn, nên chạy lại sau khi ngắt chỉ làm
phần còn thiếu. Phim đã QA tự động đạt (qa.json auto_ok, MP4 không đổi) thì bỏ qua. Phim lỗi thì ghi
nguyên nhân vào out/films/batch_state.json rồi làm phim sau (không dừng cả lô); lần chạy sau thử lại.

Không gọi API trả phí: TTS là VieNeu-TTS offline, dựng hình cairo/ffmpeg trên CPU. Không đăng YouTube.
"""
import argparse
import datetime as dt
import json
import os
import subprocess
import sys
import threading
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(ROOT, "out", "films", "batch_state.json")
LOG = os.path.join(ROOT, "out", "films", "batch.log")
VENV_PY = os.path.expanduser("~/.vieneu-tts/venv/bin/python")
LOCK = threading.RLock()       # QA/nghe lại của phim trước chạy song song với giọng phim sau


def now():
    return dt.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")


def log(msg):
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    line = f"[{now()}] {msg}"
    with LOCK:
        print(line, flush=True)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")


def load_state():
    try:
        return json.load(open(STATE, encoding="utf-8"))
    except (OSError, ValueError):
        return {"films": {}}


def save_state(st):
    with LOCK:
        os.makedirs(os.path.dirname(STATE), exist_ok=True)
        tmp = STATE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(st, f, ensure_ascii=False, indent=1)
        os.replace(tmp, STATE)


def matrix_order():
    films = json.load(open(os.path.join(ROOT, "data", "films.json"), encoding="utf-8"))
    rows = films if isinstance(films, list) else list(films.values())
    ids = [r.get("id") or r.get("ma") for r in rows]
    return [i for i in ids if i and i.startswith("P")]


def plan_sig(fid):
    """chữ ký kế hoạch dựng (đoạn + bộ dựng + lời): đổi thì phim phải dựng lại."""
    import hashlib
    try:
        p = json.load(open(os.path.join(ROOT, "out", "films", fid, "plan.json"), encoding="utf-8"))
    except (OSError, ValueError):
        return None
    parts = [p.get("segments"), p.get("cues")]
    revs = asset_revs(p)
    if revs:        # tài sản đã sửa (engine/assets/revisions.json): phim có mã đó dựng lại, phim khác giữ chữ ký cũ
        parts.append(revs)
    key = json.dumps(parts, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(key.encode("utf-8")).hexdigest()[:24]


def asset_revs(plan):
    try:
        revs = json.load(open(os.path.join(ROOT, "engine", "assets", "revisions.json"), encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    blob = json.dumps(plan.get("segments"), ensure_ascii=False, sort_keys=True)
    return {k: v for k, v in sorted(revs.items()) if not k.startswith("_") and f'"{k}"' in blob}


def rerouted(fid):
    try:
        p = json.load(open(os.path.join(ROOT, "out", "films", fid, "plan.json"), encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return any(s.get("battle_id") and s.get("renderer") == "film_scene" for s in p.get("segments", []))


def up_to_date(fid, st):
    """đã QA đạt với đúng kế hoạch hiện hành. Phim xong trước khi có chữ ký: coi là cũ nếu có cảnh trận
    chuyển sang film_scene (sửa 21/12: cảnh nội thất/phong cảnh không quân)."""
    if not qa_done(fid):
        return False
    subprocess.run([sys.executable, os.path.join("tools", "film_build.py"), "plan", fid], cwd=ROOT,
                   capture_output=True, text=True)
    done = st["films"].get(fid, {}).get("done_sig")
    if done and done != plan_sig(fid):
        return False
    if not done and rerouted(fid):
        return False
    # bộ dựng/tài sản đã sửa sau khi phim xong (RENDERER_VERSION, engine/assets/revisions.json): dựng lại phần cũ
    r = subprocess.run([sys.executable, os.path.join("tools", "film_build.py"), "fresh", fid], cwd=ROOT,
                       capture_output=True, text=True)
    if r.returncode:
        log(f"{fid} cần dựng lại: {(r.stdout or r.stderr).strip()[-300:]}")
        return False
    return True


def qa_done(fid):
    p = os.path.join(ROOT, "out", "films", fid, "qa.json")
    try:
        d = json.load(open(p, encoding="utf-8"))
    except (OSError, ValueError):
        return False
    mp4 = os.path.join(ROOT, "out", "films", fid, f"{fid}.mp4")
    return bool(d.get("auto_ok")) and os.path.exists(mp4) and os.path.getmtime(mp4) <= os.path.getmtime(p) + 5


def run(cmd, fid, step, st):
    t0 = time.time()
    log(f"{fid} ▶ {step}: {' '.join(cmd[1:])}")
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    dt_s = round(time.time() - t0, 1)
    tail = (r.stdout + "\n" + r.stderr).strip().splitlines()[-12:]
    with LOCK:
        rec = st["films"].setdefault(fid, {})
        rec.setdefault("steps", {})[step] = {"rc": r.returncode, "seconds": dt_s, "at": now(), "tail": tail[-4:]}
    save_state(st)
    if r.returncode != 0:
        log(f"{fid} ✗ {step} (mã {r.returncode}, {dt_s}s)\n    " + "\n    ".join(tail))
    else:
        log(f"{fid} ✓ {step} ({dt_s}s)")
    return r.returncode


def _stale_mix(st, fid):
    tail = ((st["films"].get(fid, {}).get("steps") or {}).get("mix") or {}).get("tail") or []
    return any("chưa dựng/đã cũ" in ln for ln in tail)


def build(fid, jobs, st, no_asr=False, overlap=False):
    """plan → voice → render → mix rồi QA + nghe lại. overlap=True: QA + nghe lại chạy trong luồng nền và
    hàm trả về ngay sau mix (phim sau bắt đầu thu giọng trong lúc phim này được kiểm); trả về luồng đó."""
    py = sys.executable
    fb = os.path.join("tools", "film_build.py")
    with LOCK:
        rec = st["films"].setdefault(fid, {})
        rec.update({"status": "running", "started": rec.get("started") or now()})
    save_state(st)
    steps = [
        ("plan", [py, fb, "plan", fid]),
        ("voice", [py, fb, "voice", fid] + (["--no-asr"] if no_asr else [])),
        ("render", [py, fb, "render", fid, "--jobs", str(jobs)]),
        ("mix", [py, fb, "mix", fid, "--jobs", str(jobs)]),
    ]
    for step, cmd in steps:
        rc = run(cmd, fid, step, st)
        # gói sửa engine kéo về giữa lúc dựng: vài đoạn đã dựng bằng mã cũ → mix từ chối. Dựng lại đúng các
        # đoạn cũ (khóa băm tự chọn) rồi trộn lại, tối đa 2 lần, thay vì bỏ phim tới vòng chạy lại (21/12, máy 2)
        tries = 0
        while step == "mix" and rc != 0 and tries < 2 and _stale_mix(st, fid):
            tries += 1
            log(f"{fid} ↻ mix gặp đoạn cũ (mã đổi giữa lúc dựng) — dựng lại đoạn cũ, lần {tries}")
            if run(steps[2][1], fid, "render", st) != 0:
                break
            rc = run(cmd, fid, step, st)
        if rc != 0:
            with LOCK:
                rec.update({"status": "blocked" if rc == 4 else "failed", "failed_step": step, "at": now()})
            save_state(st)
            return None
    if overlap:
        th = threading.Thread(target=finish, args=(fid, st), name=f"qa-{fid}", daemon=False)
        th.start()
        return th
    return finish(fid, st)


def finish(fid, st):
    """QA tự động + nghe lại cả phim bằng ASR, rồi ghi trạng thái."""
    py = sys.executable
    fb = os.path.join("tools", "film_build.py")
    rec = st["films"].setdefault(fid, {})
    if run([py, fb, "qa", fid, "--phone-video"], fid, "qa", st) != 0:
        with LOCK:
            rec.update({"status": "failed", "failed_step": "qa", "at": now()})
        save_state(st)
        return False
    if os.path.exists(VENV_PY):
        mp4 = os.path.join("out", "films", fid, f"{fid}.mp4")
        srt = os.path.join("out", "films", fid, f"{fid}.srt")
        rep = os.path.join("out", "films", fid, "qa", "asr_sync.json")
        run([VENV_PY, os.path.join("tools", "asr_sync_check.py"), mp4, srt, "--out", rep], fid, "asr_listen", st)
    with LOCK:
        rec.update({"status": "auto_pass_pending_review", "finished": now(), "failed_step": None,
                    "done_sig": plan_sig(fid)})
    save_state(st)
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("films", nargs="*")
    ap.add_argument("--from", dest="frm")
    ap.add_argument("--to")
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--overlap", action="store_true",
                    help="QA + nghe lại ASR của phim vừa phối chạy song song với giọng của phim sau (~13 phút/phim)")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--no-asr", action="store_true",
                    help="thu giọng không kiểm từng câu bằng nhận dạng (P01: 73 câu, 0 lần thu lại); "
                         "vẫn nghe lại cả phim bằng tools/asr_sync_check.py sau khi phối")
    args = ap.parse_args()
    st = load_state()
    if args.status:
        for fid, rec in sorted(st["films"].items()):
            print(fid, rec.get("status"), rec.get("failed_step") or "", rec.get("finished") or rec.get("started"))
        return 0
    order = matrix_order()
    films = args.films or order
    if args.frm or args.to:
        a = order.index(args.frm) if args.frm else 0
        b = order.index(args.to) + 1 if args.to else len(order)
        films = order[a:b]
    log(f"lô bắt đầu: {' '.join(films)} (jobs={args.jobs}{', overlap' if args.overlap else ''})")
    pending = []
    for fid in films:
        if up_to_date(fid, st):
            log(f"{fid} = đã QA tự động đạt với kế hoạch hiện hành, bỏ qua")
            st["films"].setdefault(fid, {})["status"] = st["films"][fid].get("status") or "auto_pass_pending_review"
            save_state(st)
            continue
        res = build(fid, args.jobs, st, no_asr=args.no_asr, overlap=args.overlap)
        if isinstance(res, threading.Thread):
            # chờ QA phim trước xong rồi mới thả luồng mới (tối đa một phim đang kiểm song song)
            for th in pending:
                th.join()
            pending = [res]
    for th in pending:
        th.join()
    log("lô kết thúc")
    return 0


if __name__ == "__main__":
    sys.exit(main())
