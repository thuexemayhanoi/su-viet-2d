import json
import unittest
from pathlib import Path
from engine.director_v3 import DollyCamera, plan
from engine.render import Director

ROOT = Path(__file__).resolve().parents[1]


class Direction(unittest.TestCase):
    def setUp(self):
        self.script = json.loads((ROOT/'examples/T21_cinematic20.json').read_text())
        self.script['cinematic'] = {'version': 3}

    def test_auto_beats(self):
        beats = plan(self.script)
        self.assertIn('high', [b['angle'] for b in beats])
        self.assertIn('low', [b['angle'] for b in beats])
        self.assertTrue(all(b['t']-a['t'] >= 2.25 for a,b in zip(beats, beats[1:])))

    def test_inverse_and_parallax(self):
        cam = DollyCamera(1280,720)
        cam.travel = 2
        cam.set(100,24,2)
        for z in (0,10,30,90):
            self.assertAlmostEqual(z,cam.z_at_screen_y(cam.ground_y(z)))
        self.assertGreater(cam.scale(7),cam.scale(60))

    def test_bad_subject(self):
        self.script['cinematic']['beats'] = [dict(t=0,angle='low',group='missing')]
        with self.assertRaises(ValueError):
            plan(self.script)

    def test_production_opt_out(self):
        paths = sorted((ROOT/'battles').glob('T*.json'))
        self.assertEqual(len(paths),81)
        for path in paths:
            s = json.loads(path.read_text())
            self.assertNotEqual((s.get('cinematic') or {}).get('version'),3)
            s['cinematic'] = {'version':3}
            self.assertTrue(plan(s), path)

    def test_ambush_and_horizon(self):
        self.script['cinematic'] = json.loads((ROOT/'examples/T21_v3.json').read_text())
        d = Director(self.script,1280,720,24)
        for i in range(480):
            d.t += 1/24
            d._fire_events()
            d.world.step(1/24)
            d.shots.update(d.cam,d.world,d.t,1/24)
            self.assertEqual(d.world.groups['viet_co'].units[0].visible,d.t>=8.462)
            self.assertTrue(.1 <= d.cam.horizon/d.H <= .75)
            u = d.shots.subject
            self.assertTrue(.19 < d.cam.project(u.x,0,u.z)[0]/d.W < .81)
