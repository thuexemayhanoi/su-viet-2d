import copy
import json
import unittest
from pathlib import Path
import cairo
from engine.core import Camera
from engine.cinematic import CinematicLight, ShotTrack
from engine.render import Director
from unittest.mock import Mock

DEMO = Path(__file__).resolve().parents[1] / 'examples/T21_cinematic20.json'

class CinematicTests(unittest.TestCase):
    def setUp(self):
        self.demo = json.loads(DEMO.read_text())
        self.shots = self.demo['cinematic']['shots']

    def test_cut_no_cross_interpolation(self):
        track = ShotTrack(self.shots, 20)
        for i, shot in enumerate(self.shots):
            self.assertEqual(track.at(shot['start'])[0], shot['from'])
            self.assertEqual(track.at(shot['start'])[1]['name'], shot['name'])
            if i:
                pose, old = track.at(shot['start'] - 1e-6)
                self.assertEqual(old['name'], self.shots[i-1]['name'])
                for a,b in zip(pose, old['to']):
                    self.assertAlmostEqual(a,b,places=5)
        self.assertEqual(track.at(20)[0], self.shots[-1]['to'])

    def test_interpolated_horizon(self):
        track=ShotTrack(self.shots,20)
        cam=Camera(1280,720)
        for frame in range(480):
            pose,_=track.at(frame/24)
            cam.set(*pose[:3],cam_h=pose[3],anchor=pose[4])
            self.assertGreaterEqual(cam.horizon/cam.H,.02)
            self.assertLessEqual(cam.horizon/cam.H,.75)

    def test_reject_gap(self):
        bad=copy.deepcopy(self.shots)
        bad[1]['start']+=.1
        with self.assertRaises(ValueError): ShotTrack(bad,20)

    def test_reject_horizon(self):
        bad=copy.deepcopy(self.shots)
        bad[0]['from']=[0,0,4,45,.3]
        with self.assertRaises(ValueError): ShotTrack(bad,20)

    def test_legacy_camera(self):
        cam=Camera(1280,720,25)
        cam.set(120,25,.55)
        self.assertAlmostEqual(cam.horizon,720*.62-25*720*.74*.55/45)
        self.assertAlmostEqual(cam.ground_y(25),720*.62)

    def test_lighting_does_not_paint_outside_sprite(self):
        dst=cairo.ImageSurface(cairo.FORMAT_ARGB32,64,64)
        art=cairo.ImageSurface(cairo.FORMAT_ARGB32,32,32)
        ac=cairo.Context(art);ac.rectangle(8,8,16,16);ac.set_source_rgb(.5,.5,.5);ac.fill()
        CinematicLight({},'dawn').sprite(cairo.Context(dst),art,16,16,1)
        dst.flush()
        data=bytes(dst.get_data())
        self.assertEqual(data[16*dst.get_stride()+16*4:16*dst.get_stride()+16*4+4],b'\0'*4)
        self.assertNotEqual(data[32*dst.get_stride()+32*4:32*dst.get_stride()+32*4+4],b'\0'*4)

    def test_group_volley_preserves_count(self):
        d=Director.__new__(Director)
        d.world=Mock()
        d.events=[dict(t=0,type='volley',group=['a','b'],target='c',n=5,fire=True)]
        d.t=0;d.ev_i=0
        d._fire_events()
        self.assertEqual([call.args[2] for call in d.world.volley.call_args_list],[3,2])

if __name__=='__main__': unittest.main()
