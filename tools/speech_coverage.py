#!/usr/bin/env python3
"""Ước tính độ phủ lời (thoại + lời dẫn) của kịch bản văn học, trước khi chạy TTS.

Tốc độ đọc thật của VieNeu-TTS Ngọc Linh và các giọng nhân vật đo trên pilot P13
(20/12/2026): khoảng 3,7 từ/giây, đã gồm các nghỉ ngắn giữa câu. Vì vậy lời ước tính
dài bằng số từ / 3,7 giây, đặt ở đầu khung giờ của câu.

Chỉ đọc screenplay/, không ghi gì, không gọi engine hay TTS.

  python3 tools/speech_coverage.py                # bảng tóm tắt 50 phim + 81 trận
  python3 tools/speech_coverage.py P13 T21        # chi tiết từng cảnh
  python3 tools/speech_coverage.py --check P13    # mã thoát 1 nếu chưa đạt ngưỡng
"""
import argparse
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RATE_WPS = 3.7          # từ/giây đo thật
MAX_SLOT_WPS = 3.25     # trần của validator kịch bản
# ngưỡng làm dày (docs/production/DENSIFY_SPEC.md)
TARGET = {"film": 0.55, "battle": 0.45}
SCENE_MIN = {"film": 0.40, "battle": 0.30}
MAX_GAP_S = {"film": 20.0, "battle": 25.0}


def words(text):
    return len([w for w in re.split(r"[\s,.;:!?…\"“”()\-–—]+", text) if w])


def path_for(item_id):
    sub = "films" if item_id.startswith("P") else "battles"
    return os.path.join(ROOT, "screenplay", sub, f"{item_id}.json")


def analyse(item_id):
    kind = "film" if item_id.startswith("P") else "battle"
    d = json.load(open(path_for(item_id), encoding="utf-8"))
    rows, tot_dur, tot_speech, fast = [], 0.0, 0.0, []
    for sc in d["scenes"]:
        if sc.get("battle_ref"):
            continue                      # phút trận tính trong file trận
        a, b = float(sc["start"]), float(sc["end"])
        dur = b - a
        spans = []
        for ln in sorted(sc.get("lines", []), key=lambda x: x["start"]):
            n = words(ln["text"])
            slot = float(ln["end"]) - float(ln["start"])
            if slot > 0 and n / slot > MAX_SLOT_WPS + 1e-9:
                fast.append(f"{sc['id']}@{ln['start']}")
            s = float(ln["start"])
            spans.append((s, min(b, s + n / RATE_WPS)))
        speech = sum(e - s for s, e in spans)
        gaps, t = [], a
        for s, e in spans:
            gaps.append(s - t)
            t = max(t, e)
        gaps.append(b - t)
        rows.append({"scene": sc["id"], "dur": dur, "speech": speech,
                     "cov": speech / dur if dur else 0.0, "max_gap": max(gaps) if gaps else dur,
                     "lines": len(spans), "label": sc.get("label")})
        tot_dur += dur
        tot_speech += speech
    cov = tot_speech / tot_dur if tot_dur else 0.0
    bad_scenes = [r for r in rows if r["cov"] < SCENE_MIN[kind] or r["max_gap"] > MAX_GAP_S[kind]]
    ok = cov >= TARGET[kind] and not bad_scenes and not fast
    return {"id": item_id, "kind": kind, "dur": tot_dur, "speech": tot_speech, "cov": cov,
            "rows": rows, "fast": fast, "bad_scenes": bad_scenes, "ok": ok,
            "words": sum(words(l["text"]) for sc in d["scenes"] for l in sc.get("lines", []))}


def all_ids():
    ids = [os.path.basename(p)[:-5] for p in glob.glob(os.path.join(ROOT, "screenplay", "films", "P*.json"))]
    ids += [os.path.basename(p)[:-5] for p in glob.glob(os.path.join(ROOT, "screenplay", "battles", "T*.json"))]
    return sorted(ids, key=lambda x: (x[0] != "P", int(x[1:])))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--check", action="store_true", help="mã thoát 1 nếu có mục chưa đạt ngưỡng")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    ids = a.ids or all_ids()
    res = [analyse(i) for i in ids]
    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=1))
    elif a.ids:
        for r in res:
            print(f"== {r['id']} ({r['kind']}): phủ {r['cov']:.0%} (ngưỡng {TARGET[r['kind']]:.0%}), "
                  f"{r['words']} từ, lời ~{r['speech']/60:.1f}/{r['dur']/60:.1f} phút, câu quá nhanh: {len(r['fast'])}")
            for x in r["rows"]:
                flag = " <" if x in r["bad_scenes"] else ""
                print(f"   {x['scene']:10s} {x['dur']:6.0f}s  phủ {x['cov']:4.0%}  lặng dài nhất {x['max_gap']:5.1f}s  "
                      f"{x['lines']:3d} câu  {x['label']}{flag}")
    else:
        for kind in ("film", "battle"):
            sub = [r for r in res if r["kind"] == kind]
            if not sub:
                continue
            dur = sum(r["dur"] for r in sub)
            sp = sum(r["speech"] for r in sub)
            need = sum(max(0.0, TARGET[kind] * r["dur"] - r["speech"]) * RATE_WPS for r in sub)
            print(f"{kind}: {len(sub)} mục, phủ {sp/dur:.0%}, đạt {sum(r['ok'] for r in sub)}/{len(sub)}, "
                  f"cần thêm ~{need:,.0f} từ để chạm ngưỡng {TARGET[kind]:.0%}")
        print("chưa đạt:", " ".join(f"{r['id']}({r['cov']:.0%})" for r in res if not r["ok"]))
    if a.check and not all(r["ok"] for r in res):
        sys.exit(1)


if __name__ == "__main__":
    main()
