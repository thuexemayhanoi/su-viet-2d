"""Validate and index screenplay documents only. No engine import, TTS or rendering."""
import csv
import json
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SP=ROOT/"screenplay"
DATA={p.stem:json.loads(p.read_text(encoding="utf-8")) for p in (ROOT/"data").glob("*.json")}
ENGINE={p.name[:3]:json.loads(p.read_text(encoding="utf-8")) for p in (ROOT/"battles").glob("T*.json")}
ASSETS={id:(key,value) for key in ("characters","kits","settings","weapons","animals") for id,value in DATA[key].items()}
RUBRIC={"history":9,"story":8,"mc":8,"dialogue":8,"camera":8,"continuity":8,"integration":8,"timing":8}

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def check(script,kind,item,sources):
    ident=item["id"]
    assert script["id"]==ident and script["minutes"]==item["phut"] and script["narrator"]=="Ngọc Linh",ident
    assert script["sources"] and all(s in sources for s in script["sources"]),ident
    known=script["asset_ids"]
    assert len(set(known))==len(known) and all(a in ASSETS for a in known),ident
    # File presence only; never import assets or renderer.
    for a in known:
        sub={"NV":"characters","BC":"settings"}.get(a[:2])
        if sub:
            assert (ROOT/"engine"/"assets"/sub/(a+".py")).is_file(),(ident,a)
    assert all(script[k].strip() for k in ("context","outcome","historical_limits","pronunciation")),ident
    assert set(script["qa"])==set(RUBRIC),ident
    assert all(0<=v["score"]<=10 and v["evidence"].strip() for v in script["qa"].values()),ident
    assert script["status"] in ("DRAFT_REVIEW","REVISION_REQUIRED","TEXT_QA_PASS"),ident
    t=0; ids=set(); words=0; covered=[]
    for scene in script["scenes"]:
        assert scene["id"] not in ids and scene["start"]==t and scene["end"]>t, (ident,scene["id"])
        ids.add(scene["id"]);t=scene["end"]
        assert scene["camera"] in ("wide","medium","close","high","low"),ident
        assert scene["label"] in ("historical","tradition","dramatization","uncertain"),ident
        assert scene["setting"] in DATA["settings"] and scene["setting"] in known,ident
        assert len(scene["beats"])>=3 and all(isinstance(b,str) and b.strip() for b in scene["beats"]),ident
        assert scene["audio_direction"].strip() and scene["light"].strip(),ident
        if "beat_timeline" in scene:
            u=scene["start"]
            assert [b["description"] for b in scene["beat_timeline"]]==scene["beats"],ident
            for b in scene["beat_timeline"]:
                assert b["start"]==u and b["end"]>u,(ident,scene["id"],b)
                u=b["end"]
            assert u==scene["end"],(ident,scene["id"])
        if "battle_ref" in scene:
            ref=scene["battle_ref"]; assert kind=="films" and ref in DATA["battles"] and DATA["battles"][ref]["phim"]==ident,ident
            path=SP/"battles"/(ref+".json"); assert path.exists(),(ident,ref)
            assert scene["end"]-scene["start"]==DATA["battles"][ref]["phut"]*60,(ident,ref)
            covered.append(ref)
            continue
        assert scene["lines"],ident
        u=scene["start"]
        for line in scene["lines"]:
            assert line["start"]>=u and line["end"]>line["start"] and line["end"]<=scene["end"],(ident,scene["id"],line)
            u=line["end"]
            assert line["text"].strip() and line["speaker"],ident
            if line["speaker"]=="Ngọc Linh":
                assert line["label"]=="narration",ident
            else:
                assert line["label"]=="hư cấu nghệ thuật",ident
                assert line["speaker"]=="Quân lính" or (line["speaker"] in DATA["characters"] and line["speaker"] in known),ident
            count=len(line["text"].split());words+=count
            assert count/(line["end"]-line["start"])<=3.25,(ident,scene["id"],line["text"])
    assert t==item["phut"]*60,ident
    assert {"wide","medium","close"}.issubset({scene["camera"] for scene in script["scenes"]}),ident
    if kind=="films":
        assert covered==re.findall(r"T\d{2}",item["tran"]),(ident,covered)
        assert {scene["act"] for scene in script["scenes"]}=={1,2,3},ident
    else:
        assert script["film"]==item["phim"] and script["engine_id"]==ident,ident
    if script["status"]=="TEXT_QA_PASS":
        assert all(script["qa"][k]["score"]>=v for k,v in RUBRIC.items()),ident
        assert not script["issues"],ident
    return words

def main():
    sources=read(SP/"sources.json")
    rows=[]
    for kind in ("battles","films"):
        for ident,item in sorted(DATA[kind].items()):
            p=SP/kind/(ident+".json")
            base={"id":ident,"kind":kind,"title":item["ten"],"minutes":item["phut"],
                  "scene_count":0,"words":0,"asset_ids":"","sources":"","status":"NOT_WRITTEN",
                  "issues":"","file":"","engine_baseline_seconds":ENGINE.get(ident,{}).get("duration","")}
            for k in RUBRIC:base[k]=""
            if kind=="battles":
                base["asset_ids"]=" ".join(sorted({ENGINE[ident]["setting"]}|{g["kit"] for g in ENGINE[ident]["groups"]}|{g["unit"] for g in ENGINE[ident]["groups"] if g["unit"] in ASSETS}))
                base["issues"]="T21/T79: existing technical demo, full text review pending" if ident in ("T21","T79") else "Engine stub retained; full text pending"
                if ident in ("T21","T79"):
                    base["status"]="TECH_DEMO_REVIEWED"
                    base["issues"]="Demo audited, not full script; see docs/SCREENPLAY_DEMO_REVIEW.md"
                    base["file"]="docs/SCREENPLAY_DEMO_REVIEW.md"
                    base["sources"]="S14 S15" if ident=="T21" else "S26 S27 S28"
            if p.exists():
                script=read(p);base["words"]=check(script,kind,item,sources)
                base.update(scene_count=len(script["scenes"]),asset_ids=" ".join(script["asset_ids"]),
                            sources=" ".join(script["sources"]),status=script["status"],
                            issues=" | ".join(script["issues"]),file=str(p.relative_to(ROOT)))
                base.update({k:v["score"] for k,v in script["qa"].items()})
            rows.append(base)
    assert len(rows)==131 and len({r["id"] for r in rows})==131
    with (SP/"master_matrix.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n"); w.writeheader();w.writerows(rows)
    from collections import Counter
    for kind in ("battles","films"):
        sub=[r for r in rows if r["kind"]==kind]
        print(kind,len(sub),sum(r["minutes"] for r in sub),"minutes",Counter(r["status"] for r in sub),sum(r["words"] for r in sub),"spoken words")

if __name__=="__main__":
    main()
