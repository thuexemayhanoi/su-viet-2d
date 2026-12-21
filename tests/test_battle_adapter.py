"""Fast tests for engine/battle_adapter.py (screenplay scene -> engine battle script).

Only tiny renders (160x90, < 1 s of video); the screenplay text may change under these tests, so they
check invariants over whatever T21 currently says rather than exact beats."""
import copy
import json
import os
import shutil
import subprocess
import tempfile
import unittest

from engine import battle_adapter as A
from engine import director_v3


def _t21_scenes():
    doc = A.director_doc("T21")
    return [s["id"] for s in doc["scenes"]]


class BuildScriptTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scripts = {}
        for sid in _t21_scenes():
            plan, lit = A.scene_pair("T21", sid)
            cls.scripts[sid] = (plan, lit, A.build_engine_script("T21", plan, lit))

    def test_every_t21_scene_builds_and_validates(self):
        self.assertGreaterEqual(len(self.scripts), 10)
        for sid, (plan, lit, s) in self.scripts.items():
            with self.subTest(sid=sid):
                A.validate_script(s)
                director_v3.plan(s)       # the V3 beat validator accepts it
                json.dumps(s)

    def test_duration_matches_scene(self):
        for sid, (plan, lit, s) in self.scripts.items():
            with self.subTest(sid=sid):
                ad = s["adapter"]
                want = (plan["end_ms"] - plan["start_ms"]) / 1000.0
                self.assertAlmostEqual(ad["scene_duration"], want, places=3)
                self.assertAlmostEqual(s["duration"], ad["offset"] + want, places=3)
                self.assertEqual(ad["start_ms"], plan["start_ms"])

    def test_no_burned_in_narration(self):
        for sid, (plan, lit, s) in self.scripts.items():
            with self.subTest(sid=sid):
                self.assertEqual(s["subs"], [])
                self.assertEqual(s["captions"], [])
                self.assertEqual(s["shouts"], [])
                spoken = {c["text"] for c in s["adapter"]["cues"]}
                for card in s["adapter"]["cards"]:
                    self.assertNotIn(card["text"], spoken)
                    self.assertLessEqual(len(card["text"]), 60)

    def test_beats_start_at_zero_and_increase(self):
        for sid, (plan, lit, s) in self.scripts.items():
            with self.subTest(sid=sid):
                ts = [b["t"] for b in s["cinematic"]["beats"]]
                self.assertEqual(ts[0], 0)
                self.assertTrue(all(b > a for a, b in zip(ts, ts[1:])))
                self.assertLess(ts[-1], s["duration"])

    def test_long_scenes_vary_framing(self):
        for sid, (plan, lit, s) in self.scripts.items():
            ad = s["adapter"]
            if ad["scene_duration"] < 40:
                continue
            with self.subTest(sid=sid):
                kinds = ad["shot_kinds"]
                self.assertGreaterEqual(len(set(kinds)), 3, kinds)
                gaps = [b["t"] for b in s["cinematic"]["beats"]] + [s["duration"]]
                self.assertLessEqual(max(b - a for a, b in zip(gaps, gaps[1:])), 20.0)

    def test_label_tags(self):
        for sid, (plan, lit, s) in self.scripts.items():
            ad = s["adapter"]
            with self.subTest(sid=sid):
                if ad["label"] in A.LABEL_TAGS:
                    self.assertEqual(ad["label_tag"], A.LABEL_TAGS[ad["label"]])

    def test_no_casualties_anywhere(self):
        for sid, (plan, lit, s) in self.scripts.items():
            with self.subTest(sid=sid):
                for e in s["events"]:
                    self.assertNotEqual(e.get("type"), "kill")
                    if e.get("type") == "volley":
                        self.assertEqual(e.get("hit", 1), 0)
                    if e.get("type") == "cannon":
                        self.assertEqual(e.get("hits", 1), 0)
                    if e.get("type") == "order" and e.get("order") in ("fight", "charge"):
                        self.assertEqual(e.get("power", 1), 0)
                self.assertFalse(s["adapter"]["policy"]["casualties"])

    def test_combat_scene_uses_base_battle(self):
        combat = [s for _, _, s in self.scripts.values() if s["adapter"]["mode"] == "combat"]
        if not combat:
            self.skipTest("T21 screenplay currently has no depicted-combat scene")
        s = combat[0]
        ids = {g["id"] for g in s["groups"]}
        self.assertTrue({"nh_tower", "viet_giao"} & ids)
        self.assertEqual(s["preset"], "river_estuary")
        self.assertEqual(s["adapter"]["label_tag"], A.DEPICT_TAG)


class StagingTests(unittest.TestCase):
    """Pilot QA fixes (battle-2): framing, blades near the commander, repeats, map notes."""

    def _all(self):
        for sid in _t21_scenes():
            plan, lit = A.scene_pair("T21", sid)
            yield sid, A.build_engine_script("T21", plan, lit)

    def test_armed_extras_face_away_from_cast(self):
        for sid, s in self._all():
            g = {x["id"]: x for x in s["groups"]}
            cast = [x for k, x in g.items() if k.startswith("cast_NV")]
            for eid in ("cast_tuong", "cast_linh"):
                if eid not in g or not cast:
                    continue
                with self.subTest(sid=sid, group=eid):
                    e = g[eid]
                    cx = sum(c["area"][0] for c in cast) / len(cast)
                    outward = 1 if (e["area"][0] + e["area"][1]) / 2 > cx else -1
                    self.assertEqual(e["facing"], outward)
                    self.assertGreaterEqual(abs(e["area"][1] - e["area"][0]) / max(1, e["count"]), 2.2)

    def test_no_identical_visible_shot_within_window(self):
        for sid, s in self._all():
            ad = s["adapter"]
            if any(c["speaker"] not in ("", A.NARRATOR) for c in ad["cues"]):
                continue            # dialogue: shot / reverse-shot closes may repeat
            beats = s["cinematic"]["beats"]
            maps = [(m["t0"], m["t1"]) for m in s["maps"]]
            last = {}
            for i, (b, k) in enumerate(zip(beats, ad["shot_kinds"])):
                t1 = beats[i + 1]["t"] if i + 1 < len(beats) else s["duration"]
                cover = sum(max(0, min(t1, m1) - max(b["t"], m0)) for m0, m1 in maps)
                if k == "warmup" or cover >= 0.7 * (t1 - b["t"]):
                    continue
                ref = next((round(c[1][0], 1) for c in s["camera"] if abs(c[0] - b["t"]) < 1e-3), None)
                key = (k, b.get("group") or ref)       # a subject-less shot is identical only at the same place
                with self.subTest(sid=sid, t=b["t"], shot=key):
                    if key in last:
                        self.assertGreaterEqual(b["t"] - last[key], A.REPEAT_WINDOW)
                last[key] = b["t"]

    def test_maps_carry_title_and_scale_note(self):
        for sid, s in self._all():
            for m in s["maps"]:
                with self.subTest(sid=sid):
                    self.assertTrue(m.get("title"))
                    self.assertIn(A.MAP_NOTE, [lb["text"] for lb in m["labels"]])

    def test_close_shots_keep_headroom(self):
        for sid, s in self._all():
            for b in s["cinematic"]["beats"]:
                cu = b.get("cu")
                if cu and cu["s"] >= 0.4:
                    with self.subTest(sid=sid, t=b["t"]):
                        self.assertGreaterEqual(cu["eye"], 0.3)     # eyes near the upper third, guard does the rest


class LabelPolicyTests(unittest.TestCase):
    def _variant(self, label):
        sid = next(s for s in _t21_scenes())
        plan, lit = A.scene_pair("T21", sid)
        plan, lit = copy.deepcopy(plan), copy.deepcopy(lit)
        plan["label"] = lit["label"] = label
        for b in plan["beats"]:
            b["intent"] = "Thuyền Nam Hán giao tranh, quân Việt đánh, thuyền mắc cọc"
        lit["beats"] = ["Thuyền Nam Hán giao tranh, quân Việt đánh, thuyền mắc cọc"]
        return plan, lit

    def test_uncertain_never_depicts_tactics(self):
        plan, lit = self._variant("uncertain")
        ana = A.analyse_scene("T21", plan, lit)
        self.assertLessEqual(ana["level"], 1)
        self.assertFalse(ana["stakes_ok"])
        s = A.build_engine_script("T21", plan, lit)
        self.assertNotIn("stakes", s)
        self.assertEqual(s["adapter"]["label_tag"], A.LABEL_TAGS["uncertain"])

    def test_tradition_capped_at_symbolic(self):
        plan, lit = self._variant("tradition")
        ana = A.analyse_scene("T21", plan, lit)
        self.assertLessEqual(ana["level"], 2)
        s = A.build_engine_script("T21", plan, lit)
        self.assertEqual(s["adapter"]["label_tag"], A.LABEL_TAGS["tradition"])


class TextTests(unittest.TestCase):
    def test_mentions_whole_words_and_negation(self):
        self.assertTrue(A.mentions("Thuyền hai bên giao tranh", "giao tranh"))
        self.assertFalse(A.mentions("Không có giao tranh trên sông", "giao tranh"))
        self.assertFalse(A.mentions("Người đánh cá kéo lưới", "đánh"))
        self.assertFalse(A.mentions("Chiều sâu của bến", "chiều"))
        self.assertTrue(A.negated("Tránh cận người bị thương", "cận"))

    def test_display_tokens(self):
        toks = A.display_tokens("Chữ Bạch Đằng và năm 938 hiện trên nền nước", ["Bạch Đằng"])
        self.assertIn("Bạch Đằng", toks)
        self.assertIn("938", toks)
        self.assertLessEqual(len(toks), 4)

    def test_rebase_log(self):
        log = {"fps": 24, "preset": "river", "frames": [[0.5, 1], [1.0, 2], [2.0, 3]],
               "events": [[0.2, "order"], [1.5, "arrow"], [5.0, "splash"]],
               "camera_v3": [[1.0, 0], [1.5, 1], [3.0, 2]]}
        r = A._rebase_log(log, 1.0, 2.0)
        self.assertEqual([f[0] for f in r["frames"]], [1.0])
        self.assertEqual([e[1] for e in r["events"]], ["order", "arrow"])
        self.assertEqual(r["events"][1][0], 0.5)
        self.assertEqual([c[0] for c in r["camera_v3"]], [0.5])


class TallArmyTests(unittest.TestCase):
    def _script(self, bid, sid):
        d = A.director_doc(bid)
        sc = next(x for x in d["scenes"] if x["id"] == sid)
        lit = next((x for x in A.literary_doc(bid)["scenes"] if x["id"] == sid), {})
        return A.build_engine_script(bid, sc, lit)

    def test_elephant_scene_flags_group_shots_and_tag(self):
        # P04 T05-S08: war elephants behind a mounted general lost their heads on low/close shots
        s = self._script("T05", "T05-S08")
        beats = s["cinematic"]["beats"]
        low = [b for b in beats if b.get("angle") == "low" and b.get("group")]
        self.assertTrue(low and all(b.get("tallfit") for b in low))
        self.assertEqual(A.tallarmy_tag("T05", "T05-S08"), A.TALLARMY_VERSION)

    def test_fit_tall_zooms_out_only_when_a_head_is_cut(self):
        from engine.core import Camera

        class U:
            def __init__(self, x, z, kind):
                self.x, self.z, self.kind, self.visible, self.boat = x, z, kind, True, False

        class G:
            def __init__(self, gid, units):
                self.id, self.units = gid, units

        class W:
            groups = {"voi": G("voi", [U(0.0, 12.0, "elephant")]), "linh": G("linh", [U(1.0, 10.0, "spear")])}

        hgt = lambda u: 4.2 if u.kind == "elephant" else 1.7    # noqa: E731
        cam = Camera(640, 360)
        cam.set(0.0, 10.0, 1.0, cam_h=1.6, anchor=0.7)
        self.assertEqual(A.fit_tall_zoom(cam, W, hgt), cam.zoom)  # whole elephant in view: no change
        cam.set(0.0, 10.0, 10.0, cam_h=1.6, anchor=0.7)
        z = A.fit_tall_zoom(cam, W, hgt)
        self.assertLess(z, 10.0)
        cam.set(0.0, 10.0, z, cam_h=1.6, anchor=0.7)
        top = cam.project(0.0, 4.2, 12.0)[1]
        self.assertAlmostEqual(top, A.HEADROOM * 360, delta=1.0)


class CloseRunTests(unittest.TestCase):
    def test_long_dialogue_close_run_gets_two_shots(self):
        # P31 T49-S02: 50 s of back-and-forth close-ups on two look-alike performers
        d = A.director_doc("T49")
        sc = next(x for x in d["scenes"] if x["id"] == "T49-S02")
        lit = next((x for x in A.literary_doc("T49")["scenes"] if x["id"] == "T49-S02"), {})
        beats = A.build_engine_script("T49", sc, lit)["cinematic"]["beats"]
        run0 = None
        for b in beats:
            close = b.get("angle") == "close" and (b.get("cu") or {}).get("s", 0) >= 0.3
            if close:
                run0 = b["t"] if run0 is None else run0
                self.assertLess(b["t"] - run0, A.CLOSE_RUN + 0.01, f"cận liên tục quá lâu ở {b['t']}")
            else:
                run0 = None
        self.assertTrue(any(b.get("_closerun") for b in beats))
        self.assertEqual(A.closerun_tag("T49", "T49-S02"), A.CLOSERUN_VERSION)


class DryRunTests(unittest.TestCase):
    def test_all_81_battles_build(self):
        rep = A.dry_run_all()
        self.assertEqual(rep["battles"], 81)
        self.assertEqual(rep["failed"], [])
        self.assertEqual(rep["ok"], rep["scenes"])


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs ffmpeg")
class TinyRenderTests(unittest.TestCase):
    def test_subrange_video_and_event_log(self):
        sid = _t21_scenes()[1]
        plan, lit = A.scene_pair("T21", sid)
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "clip.mp4")
            r = A.render_battle_scene("T21", plan, lit, out, res=(160, 90), fps=12, start_ms=1000, end_ms=1500,
                                      stills=[1.25])
            self.assertEqual(r["frames"], 6)
            self.assertAlmostEqual(r["duration_s"], 0.5)
            self.assertTrue(os.path.exists(r["event_log_path"]))
            self.assertEqual(len(r["stills"]), 1)
            with open(r["event_log_path"], encoding="utf-8") as f:
                log = json.load(f)
            self.assertEqual(log["scene"]["scene_id"], sid)
            probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                                    "stream=codec_type,codec_name,pix_fmt,nb_frames", "-of", "json", out],
                                   capture_output=True, text=True, check=True)
            streams = json.loads(probe.stdout)["streams"]
            self.assertEqual([s["codec_type"] for s in streams], ["video"])
            self.assertEqual(streams[0]["codec_name"], "h264")
            self.assertEqual(streams[0]["pix_fmt"], "yuv420p")
            self.assertEqual(int(streams[0]["nb_frames"]), 6)

    def test_odd_resolution_rejected(self):
        sid = _t21_scenes()[0]
        plan, lit = A.scene_pair("T21", sid)
        with self.assertRaises(A.AdapterError):
            A.render_battle_scene("T21", plan, lit, None, res=(161, 90), stills=[0.5])


if __name__ == "__main__":
    unittest.main()
