import itertools
import json
import unittest
from pathlib import Path

from engine.director_v3 import DollyCamera, plan
from engine.render import Director

ROOT = Path(__file__).resolve().parents[1]


class Direction(unittest.TestCase):
    def setUp(self):
        self.script = json.loads((ROOT / "examples/T21_cinematic20.json").read_text())
        self.script["cinematic"] = {"version": 3}

    def test_auto_beats(self):
        beats = plan(self.script)
        self.assertTrue(
            {"high", "low", "wide", "close", "medium", "reveal"}.issubset(
                {b["angle"] for b in beats}
            )
        )
        volley = next(e for e in self.script["events"] if e["type"] == "volley")
        shot = next(b for b in beats if b["angle"] == "high")
        self.assertEqual(shot["group"], volley["target"])
        self.assertAlmostEqual(shot["t"], volley["t"] - 0.28)
        self.assertTrue(
            all(b["t"] - a["t"] >= 2.25 for a, b in itertools.pairwise(beats))
        )

    def test_inverse_and_parallax(self):
        cam = DollyCamera(1280, 720)
        cam.travel = 2
        cam.set(100, 24, 2)
        for z in (0, 10, 30, 90):
            self.assertAlmostEqual(z, cam.z_at_screen_y(cam.ground_y(z)))
        self.assertGreater(cam.scale(7), cam.scale(60))

    def test_bad_subject(self):
        self.script["cinematic"]["beats"] = [
            {"t": 0, "angle": "low", "group": "missing"}
        ]
        with self.assertRaises(ValueError):
            plan(self.script)

    def test_production_opt_out(self):
        paths = sorted((ROOT / "battles").glob("T*.json"))
        self.assertEqual(len(paths), 81)
        for path in paths:
            s = json.loads(path.read_text())
            self.assertNotEqual((s.get("cinematic") or {}).get("version"), 3)
            s["cinematic"] = {"version": 3}
            self.assertTrue(plan(s), path)

    def test_ambush_and_horizon(self):
        self.script["cinematic"] = json.loads(
            (ROOT / "examples/T21_v3.json").read_text()
        )
        d = Director(self.script, 1280, 720, 24)
        for i in range(480):
            d.t += 1 / 24
            d._fire_events()
            d.world.step(1 / 24)
            d.shots.update(d.cam, d.world, d.t, 1 / 24)
            self.assertEqual(d.world.groups["viet_co"].units[0].visible, d.t >= 8.462)
            self.assertTrue(0.1 <= d.cam.horizon / d.H <= 0.75)
            u = d.shots.subject
            self.assertTrue(0.19 < d.cam.project(u.x, 0, u.z)[0] / d.W < 0.81)

    def test_invalid_pose(self):
        for attr in ({"height": -3}, {"pan": [1]}, {"zoom": 0}, {"dz": float("nan")}):
            self.script["cinematic"]["beats"] = [{"t": 0, "angle": "close", **attr}]
            with self.assertRaises(ValueError):
                plan(self.script)

    def test_volley_ignites_on_arrival(self):
        d = Director(self.script, 320, 180, 24)
        w = d.world
        w.volley("viet_cung", "nh_tower", 100, True)
        hits = [e for e in w.effects if e["k"] == "pending_fire"]
        self.assertTrue(hits)
        self.assertFalse(any(u.burn for u in w.units))
        for _ in range(240):
            w.step(1 / 24)
        self.assertTrue(any(u.burn for u in w.units))

    def test_legacy_directors(self):
        for path in (ROOT / "battles").glob("T*.json"):
            d = Director(json.loads(path.read_text()), 320, 180, 24)
            self.assertFalse(d.v3)
            self.assertIsNone(d.sprites.shader)

    def test_six_settings(self):
        import cairo

        from tools.v3_scenes import CASES, sample

        for case in CASES:
            d = Director(sample(*case), 320, 180, 24)
            surface = cairo.ImageSurface(cairo.FORMAT_RGB24, 320, 180)
            d.frame(cairo.Context(surface), 1 / 24)
            self.assertIsNotNone(d.bg.mod)
            self.assertTrue(any(surface.get_data()))

    def test_mask_and_direction(self):
        import cairo
        import numpy as np

        from engine.lighting_v3 import shade_sprite

        light = Director(self.script, 320, 180, 24).light
        surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 64, 48)
        c = cairo.Context(surface)
        c.set_source_rgba(0.5, 0.5, 0.5, 0.75)
        c.rectangle(8, 8, 48, 32)
        c.fill()
        pixels = np.frombuffer(surface.get_data(), np.uint8).reshape(48, 64, 4)
        alpha = pixels[:, :, 3].copy()
        shade_sprite(surface, light, "human", 32)
        np.testing.assert_array_equal(pixels[:, :, 3], alpha)
        self.assertTrue((pixels[:, :, :3] <= alpha[:, :, None]).all())
        self.assertGreater(pixels[24, 8, 2], pixels[24, 55, 2])

    def test_audio_replay_no_duplicates(self):
        d = Director(self.script, 320, 180, 24)
        for _ in range(480):
            d.frame(None, 1 / 24)
        events = d.log["events"]
        self.assertEqual(
            sum(e[1] == "arrow" for e in events),
            sum(e["n"] for e in self.script["events"] if e["type"] == "volley"),
        )
        self.assertEqual(len(d.log["camera_v3"]), 480)

    def test_missing_narration_is_blocked(self):
        import tempfile

        from engine.audio_v3 import validate_cues

        with (
            tempfile.TemporaryDirectory() as folder,
            self.assertRaisesRegex(ValueError, "BLOCKED_VOICE"),
        ):
            validate_cues(self.script, folder)
