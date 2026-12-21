# -*- coding: utf-8 -*-
"""Bảng từ khóa hướng âm thanh -> lớp tiếng (tools/film_audio.py) và tính tất định của foley (tools/film_foley.py)."""
import glob
import json
import os
import sys
import tempfile
import unittest

import numpy as np
import soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import film_audio as FA  # noqa: E402
import film_foley as FF  # noqa: E402

SR = FF.SR


def keys(text, preset="", battle=False):
    return set(FA.ambience_spec(text, preset, battle)["foley"])


def variants(text, key):
    return FA.ambience_spec(text, "")["foley"][key]["variants"]


class TestKeywordMapping(unittest.TestCase):
    def test_new_sounds_accented(self):
        self.assertEqual(set(variants("Tiếng bát sành, chén đặt nhẹ", "bat")), {"cham", "dat"})
        self.assertIn("go", variants("Tiếng bát gỗ", "bat"))
        self.assertIn("rot", variants("Nước rót, tiếng lá", "bat"))
        self.assertEqual(set(variants("Âm bút trên giấy, tiếng lật trang, giấy gấp", "but")), {"viet", "lat", "gap"})
        self.assertEqual(variants("Tiếng chiêng", "chieng"), ["chieng"])
        self.assertEqual(variants("Một tiếng chuông ngân xa", "chieng"), ["chuong"])
        self.assertEqual(variants("Sáo kết, chuông nhỏ, nghỉ âm", "chieng"), ["chuong_nho"])
        self.assertIn("sang", variants("Bình minh, chim hót", "chim"))
        self.assertIn("song", variants("Chim nước, cò trắng", "chim"))
        self.assertEqual(variants("Tiếng thở dài", "hoi_tho"), ["dai"])
        self.assertEqual(set(variants("Tre kẽo kẹt, giỏ tre", "tre")), {"keo", "dan"})
        self.assertEqual(set(variants("Vải sột soạt, lá cờ bay phần phật", "vai")), {"vai", "co"})
        self.assertIn("con_trung", keys("Âm đêm, côn trùng, đàn dây thấp"))
        self.assertIn("ech", variants("Tiếng ếch nhái", "con_trung"))

    def test_partial_items(self):
        self.assertEqual(variants("Mưa nhỏ, gió", "mua"), ["nho"])
        self.assertIn("giot", variants("Nước nhỏ giọt", "mua"))
        self.assertEqual(variants("Gió lau, tiếng chim", "la"), ["lau"])
        self.assertIn("mai_cheo", keys("Mái chèo xa, bút trên giấy"))
        self.assertTrue(FA.ambience_spec("Mái chèo xa", "")["foley"]["mai_cheo"]["far"])
        self.assertIn("bau", variants("Đàn bầu thấp, âm giấy", "dan"))
        self.assertEqual(variants("Trống nghi lễ chậm", "trong_le"), ["le"])
        self.assertEqual(variants("Tiếng trống đồng", "trong_le"), ["dong"])
        self.assertIn("sao", keys("Sáo mở chủ đề, gió và chim"))
        self.assertEqual(FA.ambience_spec("Gió thổi cỏ, ba nốt sáo mộc", "")["foley"]["sao"]["count"], 3)

    def test_unaccented(self):
        k = keys("tieng chim, hoi tho nhe, con trung, tieng vai, tieng bat, tieng but, tieng chieng, tre keo ket")
        self.assertTrue({"chim", "hoi_tho", "con_trung", "vai", "bat", "but", "chieng", "tre"} <= k, k)
        self.assertTrue(FA.ambience_spec("tieng nuoc, tieng gio", "")["water"])
        self.assertFalse(FA.ambience_spec("khong nhac khi thoai", "")["music"])

    def test_ambiguous_ascii_and_folded_words_do_not_match(self):
        self.assertEqual(keys("bat dau, tre em, la, mua, vai, but, tho, go, dan"), set())
        self.assertEqual(keys("bắt đầu, người trẻ, là, mua bán, vai trò, bụt, thơ, gò, dân"), set())

    def test_word_boundaries(self):
        self.assertNotIn("vai", keys("Sáo trầm, nhạc chủ đề"))          # "áo" nằm trong "sáo"
        self.assertNotIn("crowd", FA.ambience_spec("Nhạc hòa, không hiện nguồn thần bí", "")["sounds"])
        self.assertFalse(FA.ambience_spec("Nhạc hòa, không hiện nguồn thần bí", "")["crowd"])

    def test_negation_by_clause(self):
        self.assertNotIn("chim", keys("Gió nhẹ, không tiếng chim"))
        self.assertIn("chim", keys("Không nhạc, tiếng chim"))             # phủ định ở vế khác
        self.assertFalse(FA.ambience_spec("Nền không lời; tránh trống chiến trận", "")["drum"])
        self.assertFalse(FA.ambience_spec("Gió núi, không trống chiến thắng quá lớn", "")["drum"])
        self.assertFalse(FA.ambience_spec("Gió, không tiếng reo", "")["crowd"])
        self.assertTrue(FA.ambience_spec("Gió, không gian gỗ", "")["room"])   # "không gian" không phải phủ định

    def test_exclusions(self):
        self.assertNotIn("hoi_tho", keys("Nhạc nền nhẹ có khoảng thở; âm giấy"))
        self.assertNotIn("hoi_tho", keys("Âm chợ, gió, nhạc dừng nhường hơi thở"))
        self.assertNotIn("buoc", keys("Chủ đề Lê Chân giản dị, không lời, tiếng rừng"))
        self.assertFalse(FA.ambience_spec("Giữ hồn đất nước", "")["water"])
        self.assertNotIn("bat", keys("Đồng lúa bát ngát"))
        self.assertEqual(keys("Đàn chim bay"), {"chim"})
        self.assertFalse(FA.ambience_spec("Gió trống, nền mỏng", "")["drum"])
        self.assertFalse(FA.ambience_spec("Mưa nhỏ, trống dừng, tiếng thở nhẹ", "")["drum"])
        self.assertNotIn("la", keys("Lá cờ bay"))
        self.assertNotIn("water", FA.ambience_spec("Nước trong bát, tiếng vải", "")["foley"])
        self.assertFalse(FA.ambience_spec("Nước trong bát, tiếng vải", "")["water"])

    def test_absorb_nested_phrases(self):
        sp = FA.ambience_spec("Âm trống nghi lễ tiết chế", "")
        self.assertFalse(sp["drum"])
        self.assertIn("trong_le", sp["foley"])
        self.assertNotIn("go", keys("Tiếng bát gỗ"))
        self.assertNotIn("go", keys("Tre kẽo kẹt"))

    def test_existing_rules_kept(self):
        sp = FA.ambience_spec("Tiếng nước, gió, lửa, chợ, trống", "")
        for k in ("water", "wind", "fire", "crowd", "drum"):
            self.assertTrue(sp[k], k)
        self.assertTrue(FA.ambience_spec("", "river")["water"])
        self.assertTrue(FA.ambience_spec("", "forest")["birds"])
        self.assertFalse(FA.ambience_spec("Gió, không nhạc", "")["music"])
        self.assertFalse(FA.ambience_spec("Tiếng lau, im nhạc ở câu trao", "")["music"])
        self.assertTrue(FA.ambience_spec("Nhạc ngừng khi đối thoại", "")["music_duck_dialog"])
        self.assertTrue(FA.ambience_spec("Tiếng bát gỗ, vải, hơi thở; nhạc dừng khi thoại", "")["music_duck_dialog"])
        sp = FA.ambience_spec("Tiếng gấp giấy, nước, không nhạc lúc thoại", "")
        self.assertFalse(sp["music"])
        self.assertTrue(sp["music_gaps_only"])
        self.assertEqual(FA.ambience_spec("Nhạc thưa", "")["music_level"], -34.0)
        self.assertLessEqual(FA.ambience_spec("Nhạc dâng", "", battle=True)["music_level"], -32.0)
        self.assertTrue(FA.ambience_spec("Tiếng nan chiếu, gió, thở nhỏ; tắt nền khi nhân vật nói", "")["bed_duck_dialog"])

    def test_modifiers(self):
        c = FA.ambience_spec("Một tiếng chuông nhẹ", "")["foley"]["chieng"]
        self.assertEqual(c["count"], 1)
        self.assertLess(c["gain_db"], 0)
        self.assertEqual(c["variants"], ["chuong_nho"])
        self.assertLess(FA.ambience_spec("Nước, tiếng chân, trống rất thưa", "")["foley"]["drum"]["rate"], 0.5)

    def test_battle_drops_footsteps(self):
        self.assertIn("buoc", keys("Tiếng bước chân, gió"))
        self.assertNotIn("buoc", keys("Tiếng bước chân, gió", battle=True))

    def test_all_screenplay_directions(self):
        """mọi audio_direction của 50 phim + trận: spec JSON được, không lỗi; các mã "chưa có" đều được kích hoạt."""
        dirs = []
        for p in sorted(glob.glob(os.path.join(ROOT, "screenplay", "films", "*.json")) +
                        glob.glob(os.path.join(ROOT, "screenplay", "battles", "*.json"))):
            with open(p, encoding="utf-8") as f:
                d = json.load(f)
            for s in d.get("scenes", []) if isinstance(d, dict) else []:
                if isinstance(s, dict) and s.get("audio_direction"):
                    dirs.append(s["audio_direction"])
        if not dirs:
            self.skipTest("không có kịch bản")
        codes, mapped = set(), 0
        for d in dirs:
            sp = FA.ambience_spec(d, "")
            json.dumps(sp, ensure_ascii=False)
            codes |= set(sp["sounds"])
            mapped += bool(set(sp["sounds"]) - {"MUS:nen"})
        for c in ("SFX:bat", "SFX:but", "SFX:chieng", "SFX:chim", "SFX:hoi_tho", "SFX:tre", "SFX:vai", "AMB:con_trung",
                  "AMB:mua", "AMB:la", "SFX:mai_cheo", "SFX:trong_le", "MUS:dan_day", "MUS:sao_chu_de"):
            self.assertIn(c, codes)
        self.assertGreater(mapped / len(dirs), 0.85)


def _speech_like(n, seed=3):
    rng = np.random.default_rng(seed)
    t = np.arange(n) / SR
    y = np.sin(2 * np.pi * 180 * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 4 * t)) + 0.1 * rng.standard_normal(n)
    return (0.1 * y).astype(np.float32)


class TestFoleyRender(unittest.TestCase):
    N = 10 * SR
    FOLEY = FA.ambience_spec("Tiếng bát sành, âm bút trên giấy, tiếng chiêng, tiếng chim, hơi thở, tre kẽo kẹt, "
                             "tiếng vải, côn trùng, mưa nhỏ, gió qua lá, mái chèo, đàn dây, sáo mở chủ đề", "")["foley"]

    def test_deterministic(self):
        a = FF.render_foley(self.FOLEY, self.N, 1234)
        b = FF.render_foley(self.FOLEY, self.N, 1234)
        for k in a:
            self.assertTrue(np.array_equal(a[k], b[k]), k)
        c = FF.render_foley(self.FOLEY, self.N, 1235)
        self.assertFalse(np.array_equal(a["amb"], c["amb"]))

    def test_layers_independent(self):
        only_bat = {"bat": self.FOLEY["bat"]}
        with_more = {"bat": self.FOLEY["bat"], "chim": self.FOLEY["chim"], "mua": self.FOLEY["mua"]}
        a = FF.render_foley(only_bat, self.N, 77)["sfx"]
        b = FF.render_foley(with_more, self.N, 77)["sfx"]
        self.assertTrue(np.array_equal(a, b))
        w1 = FA.ambience_layers(FA.ambience_spec("Tiếng nước", ""), self.N, 5)
        w2 = FA.ambience_layers(FA.ambience_spec("Tiếng nước, gió", ""), self.N, 5)
        sp_w = FA.ambience_spec("Gió", "")
        self.assertTrue(np.allclose(w2, w1 + FA.ambience_layers(sp_w, self.N, 5), atol=1e-6))

    def test_levels_clean(self):
        o = FF.render_foley(self.FOLEY, self.N, 9)
        y = o["sfx"] + o["amb"] + o["mus"] + o["drums"]
        self.assertTrue(np.isfinite(y).all())
        self.assertLess(float(np.abs(y).max()), 0.5)
        self.assertLess(abs(float(y.mean())), 1e-3)
        x = y.mean(1).astype(np.float64)
        P = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2
        f = np.fft.rfftfreq(len(x), 1 / SR)
        self.assertLess(10 * np.log10(P[f > 10000].sum() / P.sum()), -30.0)

    def test_breath_only_in_gaps(self):
        gate = np.zeros(self.N)
        gate[: 6 * SR] = 1.0
        fol = {"hoi_tho": dict(self.FOLEY["hoi_tho"], rate=12.0)}
        o = FF.render_foley(fol, self.N, 4, gate)["sfx"]
        self.assertLess(float(np.abs(o[: int(5.9 * SR)]).max()), 1e-6)
        self.assertGreater(float(np.abs(o[6 * SR:]).max()), 1e-4)

    def test_music_parts_follow_music_rules(self):
        fol = {k: self.FOLEY[k] for k in ("dan", "sao")}
        self.assertFalse(np.any(FF.render_foley(fol, self.N, 2, music=False)["mus"]))
        self.assertTrue(np.any(FF.render_foley(fol, self.N, 2, music=True)["mus"]))

    def test_mix_segment_deterministic_and_json(self):
        spec = FA.ambience_spec("Mưa, âm vải, tiếng đàn trầm thưa; tiếng chim, bát sành", "river")
        json.dumps(spec, ensure_ascii=False)
        self.assertEqual(FA.AUDIO_VERSION, "film_audio/2")
        with tempfile.TemporaryDirectory() as td:
            v = os.path.join(td, "v.wav")
            sf.write(v, _speech_like(3 * SR), SR)
            seg = {"seg_id": "T-S01", "dur_ms": 8000}
            cues = [{"vid": "V1", "role": "narrator", "seg_start_s": 2.0}]
            outs = []
            for i in range(2):
                w, q = os.path.join(td, f"m{i}.wav"), os.path.join(td, f"q{i}.wav")
                r = FA.mix_segment(seg, cues, {"V1": v}, spec, w, q, seed=42, first=True, last=True)
                outs.append(sf.read(w)[0])
            self.assertTrue(np.array_equal(outs[0], outs[1]))
            self.assertLess(r["peak"], 1.0)
            self.assertLess(r["beds_under_speech_db"], r["speech_mix_db"] - 12.0)


if __name__ == "__main__":
    unittest.main()
