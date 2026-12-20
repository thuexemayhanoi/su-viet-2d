"""Generate reviewable direction plans from literary scripts; never render or synthesize audio."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SP = ROOT / "screenplay"
OUT = SP / "director"
VERSION = 1
MC = "Ngọc Linh"
CAMERAS = {"wide", "medium", "close", "high", "low"}

def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":")).encode()).hexdigest()

def fold(value):
    return "".join(c for c in unicodedata.normalize("NFD", value.lower().replace("đ", "d"))
                   if not unicodedata.combining(c))

def contains(text, words):
    return any(w in text for w in words)

def beat_intent(description):
    t = fold(description)
    if contains(t, ("ban do", "chu ", "dong chu", "tieu de", "so do", "moc nam", "tu lieu")):
        return "graphic"
    if contains(t, ("nhin nhau", "doi thoai", "khuon mat", "anh mat", "nghe ", "tam trang", "net mat", "bieu cam", "noi ", "tra loi", "lang nghe", "doi mat")):
        return "performance"
    if contains(t, ("tay ", "vat chung", "can canh", "cat can", "chi tiet", "mui ten dong", "be mat", "trang sach", "do vat")):
        return "detail"
    if contains(t, ("di qua", "buoc", "chay", "di chuyen", "doi hinh", "tien ve", "qua lai", "mai cheo", "ngua", "thuyen", "quan ", "chuyen dong", "giao tranh", "chong do", "va cham")):
        return "action"
    if contains(t, ("toan canh", "khung rong", "chan troi", "khong gian", "bai song", "nui xa", "thien nhien", "canh dai", "mo khung")):
        return "space"
    return "context"

# This is an editorial proposal, not engine coordinates. Movement is relative to
# the planned shot; assign absolute positions only after staging assets.
STYLE = {
    "graphic": ("wide", "lock", "Giữ vùng chữ/đồ họa ổn định, đủ thời gian đọc; không tự thêm quân số hoặc địa danh."),
    "performance": ("medium", "lock_or_slow_push", "Giữ đường mắt, cận vừa biểu cảm; người nghe có phản ứng nhẹ theo câu."),
    "detail": ("close", "lock_or_slow_push", "Chỉ cận chi tiết được mô tả, không đưa hiện vật hoặc nhân vật chưa có nguồn vào khung."),
    "action": ("medium", "smooth_follow", "Bám chuyển động đã viết, giữ hướng màn hình; không dựng động tác hoặc kết quả khác kịch bản."),
    "space": ("wide", "slow_reframe", "Tạo lớp gần–giữa–xa, giữ chân trời và trục không gian."),
    "context": ("medium", "lock_or_slow_reframe", "Ưu tiên chủ thể của nhịp gốc, không thêm sự kiện; đổi cỡ khung khi cần.")
}

# Keep reusable directions in a single ledger; shots reference stable profiles.
RULES = {
    "framing": {k: v[2] for k,v in STYLE.items()},
    "performance": {
        "dialogue": "Dựa đường mắt người nói/người nghe; giữ vị trí giữa các góc, khẩu hình theo WAV sau duyệt.",
        "action": "Chỉ thực hiện động tác ghi trong nhịp; tránh lặp cứng, kiểm tiếp đất/va chạm và hướng.",
        "detail": "Động tác nhỏ chỉ khi cần cho vật/đối tượng trong nhịp; không thêm vai diễn.",
        "context": "Giữ chuyển động nền có chủ đích; phản ứng nhỏ khi nhịp đã chỉ rõ chủ thể."
    },
    "lighting": {
        "scene_continuity": "Giữ nguồn sáng và độ tương phản cảnh gốc, kiểm chi tiết chủ thể/viền bóng; chưa thiết lập đèn engine."
    },
    "audio": {
        "speech_duck": "Ưu tiên thoại, duck nhạc/SFX; không định vị sự kiện trước hình.",
        "nonverbal": "Giữ nhạc/nền theo hướng dẫn cảnh, gắn SFX vào sự kiện nhìn thấy."
    }
}

def split_interval(start, end, target):
    # Inputs are integer milliseconds; exact non-overlapping coverage.
    size = end - start
    n = max(1, math.ceil(size / target))
    return [(start + (size * i)//n, start + (size * (i+1))//n) for i in range(n)]

def intervals(scene):
    if "beat_timeline" in scene:
        result = [(int(b["start"]*1000), int(b["end"]*1000), b["description"]) for b in scene["beat_timeline"]]
    else:
        start, end = scene["start"]*1000, scene["end"]*1000
        n = len(scene["beats"])
        assert n > 0 and end-start >= n
        result = [(start+(end-start)*i//n, start+(end-start)*(i+1)//n, beat)
                  for i, beat in enumerate(scene["beats"])]
    assert [x[2] for x in result] == scene["beats"]
    t = scene["start"] * 1000
    for a,b,_ in result:
        assert a == t and b > a, scene["id"]
        t = b
    assert t == scene["end"]*1000
    return result

def voice_cues(scene, known, fictional_roles=None):
    fictional_roles = fictional_roles or {}
    result = []
    last = scene["start"] * 1000
    for i, line in enumerate(scene["lines"], 1):
        a,b = int(line["start"]*1000), int(line["end"]*1000)
        speaker = line["speaker"]
        assert last <= a < b <= scene["end"]*1000, scene["id"]
        last = b
        assert line["text"].strip() and speaker
        assert (speaker == MC and line["label"] == "narration") or (
            speaker != MC and line["label"] == "hư cấu nghệ thuật"
            and (speaker == "Quân lính" or speaker in known)), (scene["id"],speaker)
        role = line.get("cast_role")
        if role is not None:
            assert speaker == "Quân lính" and role in fictional_roles, (scene["id"], role)
        elif speaker == "Quân lính" and fictional_roles:
            raise AssertionError((scene["id"], "missing fictional cast_role"))
        count = len(line["text"].split())
        speed = count*1000/(b-a)
        assert speed <= 3.25, (scene["id"],speed)
        tone = ("điềm tĩnh, rõ dấu giọng và tên riêng; giữ nhịp nghỉ đã viết"
                if speaker == MC else
                "đọc đúng nội dung tái dựng; phản ứng theo bạn diễn, không bổ sung lời")
        result.append({
            "vid": f"{scene['id']}-V{i:02d}", "speaker": speaker,
            "start_ms": a, "end_ms": b, "label": line["label"],
            "text": line["text"], "words_per_second": round(speed,3),
            "direction": tone,
            "voice": "Ngọc Linh/VieNeu-TTS v3 Turbo offline (verify provenance)" if speaker == MC
                     else "cast_voice_pending"
        })
        if role is not None:
            result[-1]["cast_role"] = role
    return result

def overlap(cues, a, b):
    return [c for c in cues if c["start_ms"] < b and c["end_ms"] > a]

def silence_windows(scene, cues):
    # These are places to preserve the intended non-verbal storytelling, not
    # claims of actual silence in a mixed track.
    t=scene["start"]*1000
    out=[]
    for c in cues:
        if c["start_ms"]>t:
            out.append([t,c["start_ms"]])
        t=c["end_ms"]
    if t<scene["end"]*1000:
        out.append([t,scene["end"]*1000])
    return out

def make_scene(scene, script, battle_plans):
    sid=scene["id"]
    base={"id":sid,"start_ms":scene["start"]*1000,"end_ms":scene["end"]*1000,
          "setting":scene["setting"],"label":scene["label"],
          "source_camera":scene["camera"],"source_light":scene["light"],
          "source_audio":scene["audio_direction"]}
    if "act" in scene:
        base["act"]=scene["act"]
    if "battle_ref" in scene:
        ref=scene["battle_ref"]
        plan=battle_plans[ref]
        assert base["end_ms"]-base["start_ms"]==plan["duration_ms"],sid
        base.update(battle_ref=ref, battle_plan=f"../battles/{ref}.json",
                    battle_source_sha256=plan["source_sha256"],
                    timeline_offset_ms=base["start_ms"],
                    transition="Cắt/hoà hình theo cảnh kề; giữ nguyên nhãn từng cảnh trận.",
                    audio_bridge="Dùng timeline trận một lần; không đè trùng MC, nhạc, SFX.",
                    review_status="BLOCKED_REFERENCED_BATTLE" if plan["review_status"]=="BLOCKED_SOURCE_REVIEW" else "REFERENCE_REVIEW")
        return base
    cues=voice_cues(scene,set(script["asset_ids"]),script.get("fictional_roles"))
    plans=[]
    for n,(a,b,description) in enumerate(intervals(scene),1):
        intent=beat_intent(description)
        default_cam,move,frame_note=STYLE[intent]
        # Shorter cuts for actions, longer for maps or measured narration.
        limit={"action":9000,"performance":14000,"detail":10000,
               "space":14000,"graphic":18000,"context":12000}[intent]
        shots=[]
        for j,(x,y) in enumerate(split_interval(a,b,limit),1):
            active=overlap(cues,x,y)
            dialogue=[c for c in active if c["speaker"]!=MC]
            cam=default_cam
            if n==1 and j==1 and intent not in ("graphic","detail"):
                cam=scene["camera"]
            if intent=="performance" and dialogue:
                cam="medium" if j%2 else "close"
            elif j>1 and intent=="action":
                cam="wide" if j%2==0 else "medium"
            elif j>1 and intent=="space":
                cam="high" if scene["camera"]=="high" else "wide"
            if intent=="graphic":
                move="lock"
            if dialogue and intent=="performance":
                acting="dialogue"
            elif intent=="action":
                acting="action"
            elif intent=="detail":
                acting="detail"
            else:
                acting="context"
            shots.append({
                "id":f"{sid}-B{n:02d}-C{j:02d}","start_ms":x,"end_ms":y,
                "camera":cam,"move":move if j==1 else "lock_or_reframe",
                "framing_profile":intent,
                "visible_dialogue_candidates":[c.get("cast_role",c["speaker"]) for c in dialogue],
                "performance_profile":acting,
                "voice_cues":[c["vid"] for c in active],
                "cut_in":"dissolve_candidate" if j==1 and contains(fold(description),("hoa tan","hoa hinh","chuyen mo")) else "cut",
                "lighting_profile":"scene_continuity",
                "audio_profile":"speech_duck" if active else "nonverbal"
            })
        plans.append({"id":f"{sid}-B{n:02d}","start_ms":a,"end_ms":b,
                      "source_beat":description,"intent":intent,
                      "timing_origin":"authored" if "beat_timeline" in scene else "proportional_draft",
                      "shots":shots})
    base.update(beats=plans,voice_cues=cues,
                nonverbal_windows_ms=silence_windows(scene,cues),
                audio_layers={
                    "mc":"Ngọc Linh; cue id, nguồn giọng và QA nghe bắt buộc",
                    "dialogue":"Giọng vai riêng; không thay MC, chưa chọn preset",
                    "music_and_ambience":scene["audio_direction"],
                    "foley_sfx":"Chỉ gắn hiệu ứng theo nhịp/sự kiện hình sau adapter; chưa chốt frame.",
                    "ducking":"Giảm nhạc/SFX khi có cue, giữ khoảng nghỉ; -14 LUFS / true peak <= -1.5 dBTP đo sau mã hóa."
                },
                continuity="Giữ ID BC, asset, hướng màn hình và nhãn sử liệu; chưa có tọa độ blocking/rig.",
                review_status="DIRECTION_DRAFT")
    return base

def make_plan(script, kind, item, sources, assets, battle_plans):
    assert script["id"]==item["id"] and script["minutes"]==item["phut"]
    assert script["narrator"]==MC and script["sources"] and set(script["sources"])<=set(sources)
    assert set(script["asset_ids"])<=assets and len(set(script["asset_ids"]))==len(script["asset_ids"])
    assert script["status"] in ("DRAFT_REVIEW","REVISION_REQUIRED","TEXT_QA_PASS")
    if kind=="battles":
        assert script["film"]==item["phim"] and script["engine_id"]==item["id"]
    else:
        assert [s["battle_ref"] for s in script["scenes"] if "battle_ref" in s]==re.findall(r"T\d{2}",item["tran"])
        assert {s["act"] for s in script["scenes"]}=={1,2,3}
    t=0; ids=set(); scenes=[]
    for s in script["scenes"]:
        assert s["start"]==t<s["end"] and s["id"] not in ids
        assert s["camera"] in CAMERAS and s["setting"] in set(script["asset_ids"])
        assert s["label"] in ("historical","tradition","uncertain","dramatization")
        ids.add(s["id"]);t=s["end"]
        scenes.append(make_scene(s,script,battle_plans))
    assert t==script["minutes"]*60
    blocked=script["status"]=="REVISION_REQUIRED" or any(s["review_status"]=="BLOCKED_REFERENCED_BATTLE" for s in scenes)
    return {
        "schema_version":VERSION,"id":script["id"],"kind":kind,"title":script["title"],
        "source_file":f"screenplay/{kind}/{script['id']}.json",
        "source_sha256":digest(script),"source_status":script["status"],
        "review_status":"BLOCKED_SOURCE_REVIEW" if blocked else "DIRECTION_DRAFT",
        "duration_ms":t*1000,"narrator":MC,"asset_ids":script["asset_ids"],"sources":script["sources"],
        "source_issues":script["issues"],
        "qa_gates":{
            "structure":"VALIDATED_BY_GENERATOR",
            "historical_review":"PENDING_INDEPENDENT_REVIEW",
            "direction_review":"PENDING_HUMAN_REVIEW",
            "blocking_adapter":"NOT_VERIFIED",
            "camera_light_preview":"NOT_RENDERED",
            "voice_provenance_and_listening":"NOT_RUN",
            "mix_measurement":"NOT_RUN",
            "production_ready":False
        },
        "scenes":scenes,
        **({"fictional_roles":script["fictional_roles"]} if "fictional_roles" in script else {})
    }

def validate_plan(plan, script):
    assert plan.get("fictional_roles")==script.get("fictional_roles")
    assert plan["source_sha256"]==digest(script)
    assert plan["duration_ms"]==script["minutes"]*60*1000
    assert plan["narrator"]==MC and plan["asset_ids"]==script["asset_ids"]
    assert plan["source_status"]==script["status"] and not plan["qa_gates"]["production_ready"]
    assert len(plan["scenes"])==len(script["scenes"])
    last=0; shot_ids=set(); voice_ids=set()
    for scene,original in zip(plan["scenes"],script["scenes"]):
        assert scene["id"]==original["id"] and scene["start_ms"]==last
        assert scene["end_ms"]==original["end"]*1000
        assert scene["label"]==original["label"] and scene["setting"]==original["setting"]
        assert scene["source_light"]==original["light"] and scene["source_audio"]==original["audio_direction"]
        last=scene["end_ms"]
        if "battle_ref" in original:
            assert scene["battle_ref"]==original["battle_ref"] and "beats" not in scene
            continue
        cues=scene["voice_cues"]
        assert len(cues)==len(original["lines"])
        for cue,line in zip(cues,original["lines"]):
            assert cue["vid"] not in voice_ids;voice_ids.add(cue["vid"])
            assert (cue["speaker"],cue["text"],cue["label"],cue["start_ms"],cue["end_ms"]) == (
                line["speaker"],line["text"],line["label"],line["start"]*1000,line["end"]*1000)
            assert cue.get("cast_role")==line.get("cast_role")
        assert [b["source_beat"] for b in scene["beats"]]==original["beats"]
        bpos=scene["start_ms"]
        for beat in scene["beats"]:
            assert beat["start_ms"]==bpos and beat["end_ms"]>bpos
            spos=bpos
            for shot in beat["shots"]:
                assert shot["id"] not in shot_ids;shot_ids.add(shot["id"])
                assert shot["start_ms"]==spos and shot["end_ms"]>spos
                assert shot["camera"] in CAMERAS
                for family in ("framing","performance","lighting","audio"):
                    assert shot[family+"_profile"] in RULES[family]
                assert shot["voice_cues"]==[c["vid"] for c in overlap(cues,spos,shot["end_ms"])]
                spos=shot["end_ms"]
            assert spos==beat["end_ms"]
            bpos=spos
        assert bpos==last
        assert scene["nonverbal_windows_ms"]==silence_windows(original,cues)
    assert last==plan["duration_ms"]

def counts(plan):
    scenes=plan["scenes"]
    return {
        "scenes":len(scenes),"direct_scenes":sum("battle_ref" not in s for s in scenes),
        "battle_refs":sum("battle_ref" in s for s in scenes),
        "beats":sum(len(s.get("beats",[])) for s in scenes),
        "shots":sum(len(b["shots"]) for s in scenes for b in s.get("beats",[])),
        "voice_cues":sum(len(s.get("voice_cues",[])) for s in scenes)
    }

def build(root:Path, out:Path, check=False):
    sp=root/"screenplay"
    data={k:read(root/"data"/(k+".json")) for k in
          ("battles","films","characters","kits","settings","weapons","animals")}
    sources=read(sp/"sources.json")
    assets=set().union(*(set(data[k]) for k in ("characters","kits","settings","weapons","animals")))
    battle_plans={}; rows=[]; built=[]
    for kind,total in (("battles",81),("films",50)):
        assert len(data[kind])==total
        for ident,item in sorted(data[kind].items()):
            source=sp/kind/(ident+".json")
            row={"id":ident,"kind":kind,"title":item["ten"],"minutes":item["phut"],
                 "source_status":"NOT_WRITTEN","director_status":"WAITING_SCREENPLAY",
                 "source_sha256":"","plan_sha256":"","scenes":0,"direct_scenes":0,"battle_refs":0,
                 "beats":0,"shots":0,"voice_cues":0,"production_ready":False,"plan":""}
            if source.is_file():
                script=read(source)
                plan=make_plan(script,kind,item,sources,assets,battle_plans)
                validate_plan(plan,script)
                if kind=="battles":
                    battle_plans[ident]=plan
                file=out/kind/(ident+".json")
                if check:
                    assert file.is_file() and read(file)==plan, f"stale/missing plan {file}"
                else:
                    file.parent.mkdir(parents=True,exist_ok=True)
                    # A compact JSON object with one scene per line makes review
                    # and diffs practical without bloating the repository.
                    header={k:v for k,v in plan.items() if k!="scenes"}
                    prefix=json.dumps(header,ensure_ascii=False,indent=2)
                    lines=[json.dumps(s,ensure_ascii=False,separators=(",",":")) for s in plan["scenes"]]
                    file.write_text(prefix[:-2]+',\n  "scenes": [\n    '+',\n    '.join(lines)+'\n  ]\n}\n',encoding="utf-8")
                    assert read(file)==plan
                row.update(source_status=script["status"],director_status=plan["review_status"],
                           source_sha256=plan["source_sha256"],plan_sha256=digest(plan),plan=f"director/{kind}/{ident}.json",**counts(plan))
                built.append((kind,plan))
            elif check:
                assert not (out/kind/(ident+".json")).exists(),f"orphan plan {ident}"
            rows.append(row)
    assert len(rows)==131
    assert sum(r["minutes"] for r in rows if r["kind"]=="battles")==881
    assert sum(r["minutes"] for r in rows if r["kind"]=="films")==2500
    import io
    handle=io.StringIO(newline="")
    writer=csv.DictWriter(handle, fieldnames=list(rows[0]),lineterminator="\n")
    writer.writeheader();writer.writerows(rows)
    matrix_text=handle.getvalue()
    summary={}
    for kind in ("battles","films"):
        rr=[r for r in rows if r["kind"]==kind]
        existing=[r for r in rr if r["plan"]]
        summary[kind]={"planned_ids":len(existing),"total_ids":len(rr),
                       "planned_minutes":sum(r["minutes"] for r in existing),
                       "total_minutes":sum(r["minutes"] for r in rr),
                       "director_status":dict(Counter(r["director_status"] for r in rr)),
                       **{k:sum(r[k] for r in rr) for k in counts({"scenes":[]})},
                       "production_ready":0}
    summary["note"]="Draft direction proposals, not rendered; film battle references are not additional minutes. Structural checks are not historical or artistic QA."
    matrix=out/"MASTER_DIRECTOR_MATRIX.csv"
    report=out/"SUMMARY.json"
    profiles=out/"PROFILES.json"
    if check:
        assert matrix.read_text(encoding="utf-8-sig")==matrix_text, "stale director matrix"
        assert read(report)==summary, "stale director summary"
        assert read(profiles)==RULES, "stale director profiles"
    else:
        matrix.write_text(matrix_text,encoding="utf-8-sig")
        report.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        profiles.write_text(json.dumps(RULES,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    return summary

REVIEW_THRESHOLDS = {
    "history":9, "story":8, "direction":8, "camera":8, "lighting":8,
    "acting_motion":8, "dialogue_mc":8, "sound_plan":8, "timing":8, "integration":8
}

def merge_gate(out:Path):
    # Separate human/independent QA evidence from deterministic generation.
    # A draft or a stale or missing review can never authorize merging.
    with (out/"MASTER_DIRECTOR_MATRIX.csv").open(encoding="utf-8-sig",newline="") as f:
        rows=list(csv.DictReader(f))
    ledger=read(out/"REVIEW_LEDGER.json")
    assert ledger["schema_version"]==1 and len(rows)==131
    reviews=ledger["reviews"]
    blocked={}
    for row in rows:
        ident=row["id"]; reasons=[]
        if row["source_status"]!="TEXT_QA_PASS":
            reasons.append("source_not_TEXT_QA_PASS")
        if row["director_status"]!="DIRECTION_DRAFT":
            reasons.append(row["director_status"])
        review=reviews.get(ident,{})
        if review.get("status")!="APPROVED_TEXT_AND_DIRECTION":
            reasons.append("independent_review_missing")
        if review.get("source_sha256")!=row["source_sha256"] or review.get("plan_sha256")!=row["plan_sha256"]:
            reasons.append("review_revision_mismatch")
        if not review.get("reviewer","").strip() or not review.get("reviewed_on","").strip():
            reasons.append("review_provenance_missing")
        for criterion,threshold in REVIEW_THRESHOLDS.items():
            rating=review.get("criteria",{}).get(criterion,{})
            if not isinstance(rating.get("score"),(int,float)) or not threshold<=rating.get("score",0)<=10 or not rating.get("evidence","").strip():
                reasons.append("criterion:"+criterion)
        if review.get("blockers")!=[]:
            reasons.append("unresolved_blockers")
        if reasons:
            blocked[ident]=reasons
    return {"merge_gate":"PASS" if not blocked else "BLOCKED",
            "approved_ids":len(rows)-len(blocked),"required_ids":len(rows),
            "blocked":blocked,
            "note":"Text/director merge gate only; no production/render/TTS approval."}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,default=ROOT)
    parser.add_argument("--check",action="store_true",help="Read, validate and compare; never write.")
    parser.add_argument("--merge-gate",action="store_true",help="Require all 131 text/direction reviews at matching revisions; implies --check.")
    args=parser.parse_args()
    out=args.root/"screenplay"/"director"
    print(json.dumps(build(args.root,out,args.check or args.merge_gate),ensure_ascii=False,indent=2))
    if args.merge_gate:
        gate=merge_gate(out)
        print(json.dumps(gate,ensure_ascii=False,indent=2))
        if gate["merge_gate"]!="PASS":
            raise SystemExit(2)

if __name__=="__main__":
    main()
