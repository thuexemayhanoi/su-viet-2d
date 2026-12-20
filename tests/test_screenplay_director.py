"""Text-only director regression tests; no engine, TTS or rendering."""
import copy
import csv
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("screenplay_director",ROOT/"tools"/"screenplay_director.py")
sd=importlib.util.module_from_spec(spec)
spec.loader.exec_module(sd)

class TestDirector(unittest.TestCase):
    def test_exact_intervals(self):
        for size in (1,999,9000,9001,100333):
            segments=sd.split_interval(70,70+size,9000)
            self.assertEqual(segments[0][0],70)
            self.assertEqual(segments[-1][1],70+size)
            self.assertTrue(all(0<b-a<=9000 for a,b in segments))
            self.assertTrue(all(x[1]==y[0] for x,y in zip(segments,segments[1:])))
    def test_authored_beat_timing(self):
        s={"id":"X","start":0,"end":10,"beats":["a","b"],"beat_timeline":[
            {"start":0,"end":3,"description":"a"},{"start":3,"end":10,"description":"b"}]}
        self.assertEqual(sd.intervals(s),[(0,3000,"a"),(3000,10000,"b")])
    def test_unwritten_beat_timing(self):
        s={"id":"X","start":1,"end":6,"beats":["a","b","c"]}
        intervals=sd.intervals(s)
        self.assertEqual((intervals[0][0],intervals[-1][1]),(1000,6000))
        self.assertEqual([x[2] for x in intervals],s["beats"])
    def test_wrong_mc_label_rejected(self):
        s={"id":"X","start":0,"end":10,"lines":[
            {"start":1,"end":7,"speaker":"Ngọc Linh","text":"Lời dẫn","label":"hư cấu nghệ thuật"}]}
        with self.assertRaises(AssertionError):sd.voice_cues(s,set())
    def test_unknown_actor_rejected(self):
        s={"id":"X","start":0,"end":10,"lines":[
            {"start":1,"end":7,"speaker":"NV999","text":"Lời thoại","label":"hư cấu nghệ thuật"}]}
        with self.assertRaises(AssertionError):sd.voice_cues(s,set())
    def test_fictional_role_is_preserved_and_unknown_or_missing_rejected(self):
        line={"start":1,"end":7,"speaker":"Quân lính","text":"Lời thoại","label":"hư cấu nghệ thuật","cast_role":"CHILD"}
        scene={"id":"X","start":0,"end":10,"lines":[line]}
        roles={"CHILD":{"name":"Con","binding":"PENDING"},"PARENT":{"name":"Cha","binding":"PENDING"}}
        self.assertEqual(sd.voice_cues(scene,set(),roles)[0]["cast_role"],"CHILD")
        line["cast_role"]="UNKNOWN"
        with self.assertRaises(AssertionError):sd.voice_cues(scene,set(),roles)
        del line["cast_role"]
        with self.assertRaises(AssertionError):sd.voice_cues(scene,set(),roles)
    def test_full_inventory(self):
        from tools.screenplay_inventory import inventory
        rows=inventory(ROOT)
        self.assertEqual(len(rows),131)
        self.assertEqual(sum(r["minutes"] for r in rows if r["kind"]=="films"),2500)
        self.assertTrue(all(r["review_record"] in {"MISSING","PRESENT"} for r in rows))
    @unittest.skipUnless((ROOT/"screenplay"/"director"/"SUMMARY.json").exists(),"requires committed director snapshot")
    def test_snapshot_rebuild(self):
        summary=sd.build(ROOT,ROOT/"screenplay"/"director",check=True)
        self.assertEqual(summary["battles"]["planned_ids"],81)
        self.assertEqual(summary["battles"]["planned_minutes"],881)
        self.assertEqual(summary["films"]["total_ids"],50)
        self.assertEqual(summary["films"]["total_minutes"],2500)
        self.assertEqual(summary["battles"]["production_ready"],0)
    @unittest.skipUnless((ROOT/"screenplay"/"director"/"battles"/"T21.json").exists(),"requires committed director snapshot")
    def test_t21_preserves_source_and_rejects_changed_line(self):
        script=sd.read(ROOT/"screenplay"/"battles"/"T21.json")
        plan=sd.read(ROOT/"screenplay"/"director"/"battles"/"T21.json")
        sd.validate_plan(plan,script)
        altered=copy.deepcopy(plan)
        altered["scenes"][0]["voice_cues"][0]["text"]+=" thay đổi"
        with self.assertRaises(AssertionError):sd.validate_plan(altered,script)
    @unittest.skipUnless((ROOT/"screenplay"/"director"/"films"/"P01.json").exists(),"requires committed director snapshot")
    def test_references_are_not_duplicate_voice_or_shots(self):
        p=sd.read(ROOT/"screenplay"/"director"/"films"/"P01.json")
        refs=[x for x in p["scenes"] if "battle_ref" in x]
        self.assertTrue(refs)
        for s in refs:
            self.assertNotIn("voice_cues",s)
            self.assertNotIn("beats",s)
            b=sd.read(ROOT/"screenplay"/"director"/"battles"/(s["battle_ref"]+".json"))
            self.assertEqual(s["end_ms"]-s["start_ms"],b["duration_ms"])
            self.assertEqual(s["battle_source_sha256"],b["source_sha256"])
    def test_merge_gate_fail_closed(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d); keys=["id","source_status","director_status","source_sha256","plan_sha256"]
            with (out/"MASTER_DIRECTOR_MATRIX.csv").open("w",newline="") as f:
                w=csv.DictWriter(f,fieldnames=keys);w.writeheader()
                for i in range(131):
                    w.writerow(dict(id=str(i),source_status="DRAFT_REVIEW",director_status="DIRECTION_DRAFT",
                                    source_sha256="a",plan_sha256="b"))
            (out/"REVIEW_LEDGER.json").write_text(json.dumps({"schema_version":1,"reviews":{}}))
            gate=sd.merge_gate(out)
            self.assertEqual(gate["merge_gate"],"BLOCKED")
            self.assertEqual(gate["approved_ids"],0)
            self.assertEqual(len(gate["blocked"]),131)

if __name__=="__main__":
    unittest.main()
