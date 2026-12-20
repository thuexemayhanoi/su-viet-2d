"""Read-only QA triage: measured text/timeline metrics, never approval or rendering."""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def table(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return {r["id"]: r for r in csv.DictReader(f)}


def measure(scenes):
    spans = sorted((l["start"], l["end"], len(l["text"].split()))
                   for scene in scenes for l in scene["lines"])
    duration = sum(s["end"] - s["start"] for s in scenes)
    # Direct scenes may be noncontiguous; don't count referenced sections as silent.
    coverage, longest = 0, 0
    for scene in scenes:
        edge = scene["start"]
        for l in sorted(scene["lines"], key=lambda line: line["start"]):
            longest = max(longest, l["start"] - edge)
            coverage += max(0, l["end"] - max(l["start"], edge))
            edge = max(edge, l["end"])
        longest = max(longest, scene["end"] - edge)
    return dict(seconds=duration, voice_seconds=coverage,
                voice_pct=round(100 * coverage / duration, 2) if duration else 0,
                words=sum(w for _, _, w in spans), longest_scene_gap_seconds=longest,
                fast_cues=sum(w / (b-a) > 3.25 for a, b, w in spans if b > a))


def inventory(root):
    sp = root / "screenplay"
    literary = table(sp/"master_matrix.csv")
    direction = table(sp/"director/MASTER_DIRECTOR_MATRIX.csv")
    review = read(sp/"director/REVIEW_LEDGER.json")["reviews"]
    wanted = {f"T{i:02}" for i in range(1,82)} | {f"P{i:02}" for i in range(1,51)}
    assert set(literary) == set(direction) == wanted
    docs = {i: read(sp / literary[i]["kind"] / (i+".json")) for i in wanted}
    used = Counter()
    rows = []
    for i, d in sorted(docs.items()):
        kind = literary[i]["kind"]
        direct = [s for s in d["scenes"] if "battle_ref" not in s]
        refs = [s["battle_ref"] for s in d["scenes"] if "battle_ref" in s]
        used.update(refs)
        m = measure(direct)
        referenced = [measure(docs[j]["scenes"]) for j in refs]
        full_seconds = m["seconds"] + sum(x["seconds"] for x in referenced)
        full_voice = m["voice_seconds"] + sum(x["voice_seconds"] for x in referenced)
        assert full_seconds == d["minutes"]*60 == int(literary[i]["minutes"])*60
        assert m["words"] == int(literary[i]["words"])
        assert int(direction[i]["battle_refs"]) == len(refs)
        # Review priorities are triage hints, not scores; silence may be intentional.
        issues = len(d.get("issues", []))
        flags = []
        if d["status"] == "REVISION_REQUIRED":
            flags.append("SOURCE_BLOCKER")
        if m["voice_pct"] < 25:
            flags.append("REVIEW_NONVERBAL_PACING")
        if m["fast_cues"] or any(x["fast_cues"] for x in referenced):
            flags.append("REVIEW_FAST_CUE")
        if i not in review:
            flags.append("PENDING_INDEPENDENT_REVIEW")
        rows.append(dict(id=i, kind=kind, minutes=d["minutes"], status=d["status"],
                         direct_seconds=m["seconds"], refs=" ".join(refs),
                         voice_seconds=m["voice_seconds"], voice_pct=m["voice_pct"],
                         words=m["words"], full_voice_seconds=full_voice,
                         full_voice_pct=round(100*full_voice/full_seconds,2),
                         longest_scene_gap_seconds=max([m["longest_scene_gap_seconds"]]+[x["longest_scene_gap_seconds"] for x in referenced]),
                         fast_cues=m["fast_cues"]+sum(x["fast_cues"] for x in referenced),
                         direct_fast_cues=m["fast_cues"], issue_count=issues,
                         shots=int(direction[i]["shots"]),
                         review_record="PRESENT" if i in review else "MISSING",
                         flags=" | ".join(flags), source_sha256=direction[i]["source_sha256"],
                         plan_sha256=direction[i]["plan_sha256"]))
    assert used == Counter({f"T{i:02}":1 for i in range(1,82)})
    assert sum(r["minutes"] for r in rows if r["kind"]=="films")==2500
    return rows


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--root",type=Path,default=Path(__file__).resolve().parents[1])
    parser.add_argument("--write",type=Path,help="Optional CSV output. Does not modify scripts or reviews.")
    args=parser.parse_args()
    rows=inventory(args.root)
    if args.write:
        with args.write.open("w",encoding="utf-8-sig",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
            writer.writeheader();writer.writerows(rows)
    for kind in ("films","battles"):
        sub=[r for r in rows if r["kind"]==kind]
        total=lambda field:sum(r[field] for r in sub)
        print(kind, json.dumps(dict(count=len(sub), minutes=total("minutes"), direct_seconds=total("direct_seconds"),
             voice_seconds=total("voice_seconds"), direct_voice_pct=round(100*total("voice_seconds")/total("direct_seconds"),2),
             words=total("words"), full_voice_seconds=total("full_voice_seconds"),
             full_voice_pct=round(100*total("full_voice_seconds")/(60*total("minutes")),2),
             source_status=dict(Counter(r["status"] for r in sub)),
             low_direct_voice_ids=[r["id"] for r in sub if r["voice_pct"]<25],
             fast_cue_ids=[r["id"] for r in sub if r["fast_cues"]],
             direct_fast_cues=total("direct_fast_cues"),
             max_gap=max(r["longest_scene_gap_seconds"] for r in sub),
             issues=total("issue_count"),missing_review=sum(r["review_record"]=="MISSING" for r in sub)),ensure_ascii=False))


if __name__=="__main__":
    main()
