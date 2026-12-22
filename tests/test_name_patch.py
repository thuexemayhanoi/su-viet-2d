"""Lời đọc không còn tên preset giọng "Ngọc Linh" (chủ dự án 22/12: MC tự xưng là "Sử Việt")."""
import glob
import json
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class SpokenName(unittest.TestCase):
    def test_no_spoken_preset_name(self):
        bad = []
        for p in sorted(glob.glob(os.path.join(ROOT, "screenplay", "films", "P*.json"))
                        + glob.glob(os.path.join(ROOT, "screenplay", "battles", "T*.json"))):
            d = json.load(open(p, encoding="utf-8"))
            for sc in d.get("scenes", []):
                for i, ln in enumerate(sc.get("lines", [])):
                    if "Ngọc Linh" in (ln.get("text") or ""):
                        bad.append(f"{sc['id']}#{i}")
        self.assertEqual(bad, [])

    def test_patch_map_matches_scripts(self):
        m = json.load(open(os.path.join(ROOT, "screenplay", "name_patch_sv.json"), encoding="utf-8"))
        self.assertEqual(len(m["lines"]), 68)
        for e in m["lines"]:
            d = json.load(open(os.path.join(ROOT, "screenplay", e["src"]), encoding="utf-8"))
            sc = next(s for s in d["scenes"] if s["id"] == e["scene"])
            self.assertEqual(sc["lines"][e["line"]]["text"], e["new"])
            self.assertIn("Sử Việt", e["new"])
            self.assertNotIn("Ngọc Linh", e["new"])
            self.assertEqual(sc["lines"][e["line"]]["speaker"], e["speaker"])

    def test_new_text_for(self):
        import sys
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import name_patch as NP
        m = json.load(open(os.path.join(ROOT, "screenplay", "name_patch_sv.json"), encoding="utf-8"))
        e = m["lines"][0]
        self.assertEqual(NP.new_text_for(e["old"]), (e["new"], "map"))
        self.assertEqual(NP.new_text_for("Ngọc Linh hẹn các bạn.")[0], "Sử Việt hẹn các bạn.")


if __name__ == "__main__":
    unittest.main()


def test_cer_spells_years_written_as_digits():
    import name_patch as NP
    assert NP.vi_number(1075) == "một nghìn không trăm bảy mươi lăm"
    assert NP.vi_number(1409) == "một nghìn bốn trăm linh chín"
    assert NP.vi_number(981) == "chín trăm tám mươi mốt"
    assert NP.vi_number(2000) == "hai nghìn"
    ref = "Sử Việt xin dừng ở năm một nghìn bốn trăm linh chín."
    assert NP.cer(ref, "Sử Việt xin dừng ở năm 1409.") == 0.0
    assert NP.cer(ref, "Sử Việt xin dừng ở năm 1.409") == 0.0
