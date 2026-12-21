# -*- coding: utf-8 -*-
"""Kiểm thử nhanh bộ dựng cảnh phim không phải trận (engine/film_scene.py).

Dựng ở độ phân giải nhỏ để chạy nhanh trên CPU; phần ghi MP4 chỉ chạy khi có ffmpeg.
"""
import copy
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import cairo  # noqa: E402

from engine import film_scene  # noqa: E402
from engine.film_cast import Cue, mouth_track, syllable_viseme, sentiment  # noqa: E402
from engine.film_stage import LightProfile  # noqa: E402

HAS_FFMPEG = shutil.which("ffmpeg") is not None and shutil.which("ffprobe") is not None
RES = (256, 144)


def _p13():
    plan, lit = film_scene.load_film("P13")
    return plan, lit


class VisemeTests(unittest.TestCase):
    def test_syllables(self):
        self.assertEqual(syllable_viseme("mẹ"), ("X", "E"))
        self.assertEqual(syllable_viseme("phải"), ("F", "A"))
        self.assertEqual(syllable_viseme("hoa"), (None, "A"))
        self.assertIn(syllable_viseme("thuyền")[1], ("I", "E"))  # nguyên âm đôi yê
        self.assertEqual(syllable_viseme("đi"), (None, "I"))
        self.assertEqual(syllable_viseme("cô"), (None, "O"))
        self.assertEqual(syllable_viseme("ngư"), (None, "U"))

    def test_mouth_track_covers_window(self):
        tr = mouth_track("Nước lên rồi, chèo nhanh!", 10.0, 12.0)
        self.assertTrue(tr)
        self.assertGreaterEqual(tr[0][0], 10.0)
        self.assertLessEqual(tr[-1][1], 12.0 + 1e-6)
        for a, b, m in tr:
            self.assertLessEqual(a, b)
            self.assertIn(m, "XAEIOUF")

    def test_cue_mouth_only_inside_window(self):
        c = Cue("c1", "NV055", 5.0, 7.0, "Bà con ơi, giặc tới rồi")
        self.assertEqual(c.mouth(4.9), "X")
        self.assertEqual(c.mouth(7.2), "X")
        inside = {c.mouth(5.0 + i * 0.02) for i in range(100)}
        self.assertTrue(inside - {"X"}, "miệng phải mở khi đang nói")
        self.assertEqual(c.energy(3.0), 0.0)
        self.assertGreater(c.energy(6.0), 0.9)

    def test_sentiment(self):
        self.assertEqual(sentiment("Phải giữ lấy bến này"), "determined")
        self.assertEqual(sentiment("Mẹ sợ lắm"), "fear")
        self.assertEqual(sentiment("Trời hôm nay"), "neutral")


class LightTests(unittest.TestCase):
    def test_time_of_day(self):
        self.assertEqual(LightProfile("Bình minh trên sông").tod, "dawn")
        self.assertEqual(LightProfile("Hoàng hôn đỏ").tod, "dusk")
        self.assertEqual(LightProfile("Đêm, đuốc cháy").tod, "night")

    def test_overcast_and_practical(self):
        L = LightProfile("Sáng xanh xám, mây thấp")
        self.assertGreater(L.overcast, 0)
        self.assertTrue(LightProfile("Đêm, ánh đèn dầu").practical)
        self.assertFalse(LightProfile("Nắng sớm").practical)


class DayLightTests(unittest.TestCase):
    def test_late_day_reads_as_dusk(self):
        # báo cáo P41-S12: "Ánh ấm cuối ngày" dựng thành buổi sáng
        self.assertEqual(LightProfile("Ánh ấm cuối ngày").tod, "dusk")
        self.assertEqual(LightProfile("Ánh ấm cuối ngày", v=2).tod, "morning")

    def test_cloud_shadows_only_on_day_exteriors(self):
        from engine.film_stage import Grade, day_exterior
        day = LightProfile("Sáng trên đồng ruộng")
        self.assertTrue(day_exterior(day, False))
        self.assertFalse(day_exterior(day, True))
        self.assertFalse(day_exterior(LightProfile("Đêm trăng"), False))
        self.assertFalse(day_exterior(LightProfile("Sáng, mưa xám"), False))
        self.assertFalse(day_exterior(LightProfile("Sáng trên đồng ruộng", v=2), False))
        self.assertIsNotNone(Grade(320, 180, day, interior=False).clouds)
        self.assertIsNone(Grade(320, 180, day, interior=True).clouds)

    def test_cloud_shadows_drift_and_stay_below_horizon(self):
        import cairo
        import numpy as np
        from engine.film_stage import Grade
        g = Grade(320, 180, LightProfile("Nắng sáng trên đồng"), horizon=0.5, interior=False)
        g.tone = g.rays = g.glow = None

        def frame(t):
            s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 320, 180)
            c = cairo.Context(s); c.set_source_rgb(0.8, 0.8, 0.8); c.paint()
            g.surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 320, 180)     # bỏ vignette, chỉ đo bóng mây
            g.apply(c, t)
            s.flush()
            return np.frombuffer(s.get_data(), np.uint8).reshape(180, s.get_stride() // 4, 4)[:, :320, 1]

        a, b = frame(0.0), frame(20.0)
        self.assertEqual(int(a[:85].min()), int(a[:85].max()), "bóng mây phủ lên trời")
        self.assertLess(int(a[90:].min()), int(a[:85].min()) - 10, "không thấy bóng mây trên mặt đất")
        self.assertGreater(float(np.abs(a.astype(int) - b.astype(int)).mean()), 0.3, "bóng mây không trôi")


class MoonLiftTests(unittest.TestCase):
    def test_sentence_initial_sang_is_morning_even_on_night_setting(self):
        night = {"gio_thoi_tiet": "Đêm, nước lên"}
        self.assertEqual(LightProfile("Sáng yên, mặt nước phản vàng", night).tod, "morning")
        self.assertEqual(LightProfile("Sáng yên, mặt nước phản vàng", night, v=2).tod, "night")
        # "ánh sáng" (light) is not the morning word
        self.assertEqual(LightProfile("Sông rộng, nền ánh sáng trung tính", night).tod, "night")

    def test_moon_lift_brightens_night_exteriors_only(self):
        import cairo
        import numpy as np
        from engine.film_stage import Grade, moon_lift
        L = LightProfile("Đêm trăng trên sông")
        self.assertTrue(moon_lift(L, False))
        self.assertFalse(moon_lift(L, True))
        self.assertFalse(moon_lift(LightProfile("Đêm trăng trên sông", v=2), False))

        def mean(interior):
            g = Grade(160, 90, LightProfile("Đêm trăng trên sông"), interior=interior)
            s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 160, 90)
            c = cairo.Context(s); c.set_source_rgb(0.15, 0.17, 0.25); c.paint()
            g.apply(c, 0.0)
            s.flush()
            return float(np.frombuffer(s.get_data(), np.uint8).reshape(90, -1, 4)[:, :160, :3].mean())

        self.assertGreater(mean(False), mean(True) * 1.2)


class LetterPropTests(unittest.TestCase):
    def test_letter_beats_pick_the_folded_letter(self):
        from engine.film_props import is_letter, _dc_kwargs
        self.assertTrue(is_letter("Cận bức thư chưa gửi, vết gấp vẫn cũ"))
        self.assertTrue(is_letter("B xếp thư riêng bên khăn"))
        self.assertFalse(is_letter("Binh thư đặt trên án"))
        self.assertFalse(is_letter("Sổ văn thư mở trang trắng"))
        self.assertEqual(_dc_kwargs("scroll", "Cận bức thư chưa gửi")["form"], "thu")
        self.assertEqual(_dc_kwargs("scroll", "Cuộn giấy trắng")["form"], "cuon")

    def test_folded_letter_draws_paper(self):
        import cairo
        import numpy as np
        from engine.film_stage import load_asset
        mod, err = load_asset("props", "DC05")
        self.assertIsNone(err)
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 200, 120)
        c = cairo.Context(s); c.translate(100, 100); c.scale(6, 6)
        mod.draw(c, form="thu")
        s.flush()
        a = np.frombuffer(s.get_data(), np.uint8).reshape(120, -1, 4)[:, :200]
        self.assertGreater(int((a[..., 3] > 200).sum()), 1200)   # ~14 × 4 units × 36 px² of opaque paper


class SceneTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan, cls.lit = _p13()
        cls.tmp = tempfile.mkdtemp(prefix="film_scene_test_")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def scene(self, sid):
        return film_scene.find_scene(self.plan, self.lit, sid)

    def test_stills_png(self):
        sp, ls = self.scene("P13-S01")
        res = film_scene.render_scene(self.plan, sp, ls, self.tmp + "/", res=RES, fps=12, stills=[1.0, 20.0])
        for k in ("duration_s", "frames", "warnings", "shots_rendered"):
            self.assertIn(k, res)
        self.assertEqual(len(res["stills"]), 2)
        for p in res["stills"]:
            self.assertTrue(os.path.isfile(p))
            img = cairo.ImageSurface.create_from_png(p)
            self.assertEqual((img.get_width(), img.get_height()), RES)
        self.assertTrue(res["shots_rendered"])

    def test_frame_not_blank_and_deterministic(self):
        sp, ls = self.scene("P13-S02")
        r1 = film_scene.SceneRenderer(self.plan, sp, ls, RES[0], RES[1], 12)
        r2 = film_scene.SceneRenderer(self.plan, sp, ls, RES[0], RES[1], 12)
        t = sp["start_ms"] / 1000.0 + 30.0
        a = bytes(r1.frame(t).get_data())
        b = bytes(r2.frame(t).get_data())
        self.assertEqual(a, b, "cùng thời điểm phải ra cùng khung")
        self.assertGreater(len(set(a[::97])), 20, "khung không được đơn sắc/đen")

    def test_frames_move_over_time(self):
        """lời dẫn trên phong cảnh vẫn có chuyển động máy/nền, không đứng hình."""
        sp, ls = self.scene("P13-S01")
        r = film_scene.SceneRenderer(self.plan, sp, ls, RES[0], RES[1], 12)
        a = bytes(r.frame(12.0).get_data())
        b = bytes(r.frame(13.0).get_data())
        self.assertNotEqual(a, b)

    def test_fiction_marker(self):
        s1 = film_scene.SceneRenderer(self.plan, *self.scene("P13-S01"), RES[0], RES[1], 12)
        s2 = film_scene.SceneRenderer(self.plan, *self.scene("P13-S02"), RES[0], RES[1], 12)
        s3 = film_scene.SceneRenderer(self.plan, *self.scene("P13-S03"), RES[0], RES[1], 12)
        self.assertFalse(s1.fiction_scene)
        self.assertFalse(s1.fiction_windows)
        self.assertTrue(s2.fiction_scene)
        self.assertFalse(s3.fiction_scene)
        self.assertTrue(s3.fiction_windows, "S03 có lời thoại nhãn hư cấu nghệ thuật")

    def test_cue_timing_override(self):
        sp, ls = self.scene("P13-S02")
        cue = next(c for c in sp["voice_cues"] if c.get("speaker", "").startswith("NV"))
        t0 = sp["start_ms"] / 1000.0 + 100.0
        for ov in ((t0, t0 + 2.0), {"start_s": t0, "end_s": t0 + 2.0},
                   {"start_ms": int(t0 * 1000), "end_ms": int((t0 + 2.0) * 1000)}):
            r = film_scene.SceneRenderer(self.plan, sp, ls, RES[0], RES[1], 12, cue_timing={cue["vid"]: ov})
            c = r.cue_by_id[cue["vid"]]
            self.assertAlmostEqual(c.t0, t0, places=3)
            self.assertAlmostEqual(c.t1, t0 + 2.0, places=3)
            self.assertEqual(c.mouth(t0 - 0.5), "X")

    def test_renderer_version_and_variants(self):
        self.assertTrue(film_scene.RENDERER_VERSION)
        sp, ls = self.scene("P13-S01")
        res = film_scene.render_scene(self.plan, sp, ls, self.tmp + "/", res=RES, fps=12, stills=[3.0])
        self.assertEqual(res["renderer_version"], film_scene.RENDERER_VERSION)
        r = film_scene.SceneRenderer(self.plan, sp, ls, RES[0], RES[1], 12)
        self.assertEqual(r.main_key, ("BC22", (("variant", "lang"),)))
        # trường setting_variant trong kịch bản thắng bảng sản xuất
        sp2 = dict(sp, setting_variant="calm")
        r2 = film_scene.SceneRenderer(self.plan, sp2, ls, RES[0], RES[1], 12)
        self.assertEqual(r2.main_key, ("BC22", (("variant", "calm"),)))

    def test_battle_scene_rejected(self):
        sp, ls = self.scene("P13-S05")
        with self.assertRaises(ValueError):
            film_scene.render_scene(self.plan, sp, ls, self.tmp + "/x.mp4", res=RES, fps=12)

    def test_empty_range_rejected(self):
        sp, ls = self.scene("P13-S01")
        with self.assertRaises(ValueError):
            film_scene.render_scene(self.plan, sp, ls, self.tmp + "/x.mp4", res=RES, fps=12,
                                    start_ms=5000, end_ms=5000)

    def test_missing_assets_fallback(self):
        plan = {"id": "PXX", "title": "Phim thử", "asset_ids": ["NV999", "BC_NOPE"], "scenes": []}
        sp = {"id": "PXX-S01", "start_ms": 0, "end_ms": 20000, "setting": "BC_NOPE",
              "beats": [{"id": "B1", "start_ms": 0, "end_ms": 20000,
                         "shots": [{"id": "SH1", "start_ms": 0, "end_ms": 10000, "camera": "wide", "move": "slow_push"},
                                   {"id": "SH2", "start_ms": 10000, "end_ms": 20000, "camera": "medium",
                                    "move": "lock_or_reframe"}]}],
              "voice_cues": [{"vid": "PXX-V1", "speaker": "NV999", "start_ms": 11000, "end_ms": 14000,
                              "text": "Ta là người lạ."}]}
        ls = {"id": "PXX-S01", "setting": "BC_NOPE", "light": "Chiều", "label": "dramatization",
              "lines": [{"speaker": "NV999", "text": "Ta là người lạ.", "start": 11.0, "end": 14.0,
                         "label": "hư cấu nghệ thuật"}]}
        res = film_scene.render_scene(plan, sp, ls, self.tmp + "/", res=RES, fps=12, stills=[2.0, 12.0])
        joined = " ".join(res["warnings"]).lower()
        self.assertIn("thiếu tài sản", joined)
        self.assertIn("nv999", joined)
        self.assertIn("bc_nope", joined)
        self.assertEqual(len(res["stills"]), 2)

    def test_same_frame_across_processes(self):
        """dựng từng đoạn ở tiến trình khác nhau phải ra cùng khung (không phụ thuộc PYTHONHASHSEED)."""
        code = ("import sys, hashlib; sys.path.insert(0, %r); from engine import film_scene as f; "
                "p, l = f.load_film('P13'); sp, ls = f.find_scene(p, l, 'P13-S02'); "
                "r = f.SceneRenderer(p, sp, ls, 160, 90, 12); "
                "print(hashlib.md5(bytes(r.frame(sp['start_ms'] / 1000.0 + 47.0).get_data())).hexdigest())") % str(ROOT)
        outs = set()
        for seed in ("1", "2"):
            env = dict(os.environ, PYTHONHASHSEED=seed)
            outs.add(subprocess.check_output([sys.executable, "-c", code], env=env, cwd=str(ROOT)).strip())
        self.assertEqual(len(outs), 1)

    def test_map_and_timeline_shots(self):
        sp, ls = self.scene("P13-S11")
        r = film_scene.SceneRenderer(self.plan, sp, ls, RES[0], RES[1], 12)
        tl = [s for s in r.shots if s.timeline or s.gfx]
        self.assertTrue(tl, "nhịp 'Chữ 939, 944, 968, 979 theo trục năm' phải có trục năm")
        if (ROOT / "engine" / "assets" / "graphics" / "GFX_TL_P13.py").exists():
            self.assertEqual(tl[0].gfx[1], {"preset": "S11"})
            # chú thích địa danh không chồng lên trục năm
            for (c0, dur, _) in r.place_captions:
                self.assertFalse(any(s.t0 < c0 + dur and c0 < s.t1 for s in tl))
            # S03: trục năm chỉ ở shot đầu nhịp "Mốc 931, 937, 938", khung rộng
            sp3, ls3 = self.scene("P13-S03")
            r3 = film_scene.SceneRenderer(self.plan, sp3, ls3, RES[0], RES[1], 12)
            g3 = [s for s in r3.shots if s.gfx]
            self.assertEqual(len(g3), 1)
            self.assertLess(g3[0].cam0[2], 1.5)
        else:
            self.assertEqual(tl[0].timeline[1], ["939", "944", "968", "979"])
        # đổi bối cảnh theo nhịp: Hoa Lư → BC24 khi có tài sản
        if (ROOT / "engine" / "assets" / "settings" / "BC24.py").exists():
            self.assertIn("BC24", {s.stage_key[0] for s in r.shots})
            self.assertTrue(any("Hoa Lư" in c[2] for c in r.place_captions))
        if (ROOT / "engine" / "assets" / "maps" / "MAP_P13.py").exists():
            sp, ls = self.scene("P13-S04")
            r = film_scene.SceneRenderer(self.plan, sp, ls, RES[0], RES[1], 12)
            maps = [s for s in r.shots if s.mode == "map"]
            self.assertTrue(maps)
            self.assertEqual(maps[0].map[1], "cua_song")
            img = bytes(r.frame(maps[0].t0 + 1.0).get_data())
            self.assertGreater(len(set(img[::53])), 10)

    def test_no_jump_cuts(self):
        """hai shot sân khấu liền nhau không được gần trùng khung (cùng tâm, cùng cỡ)."""
        import math
        for sid in ("P13-S01", "P13-S02", "P13-S10", "P13-S11"):
            sp, ls = self.scene(sid)
            r = film_scene.SceneRenderer(self.plan, sp, ls, 640, 360, 12)
            for a, b in zip(r.shots, r.shots[1:]):
                if a.mode != "stage" or b.mode != "stage" or a.follow or b.follow:
                    continue
                pa, pb = r.cam_at(a, a.t1 - 1e-3), r.cam_at(b, b.t0)
                same = (abs(pa[0] - pb[0]) * pb[2] < 0.05 * 640 and abs(math.log(pa[2] / pb[2])) < 0.05
                        and [x.id for x in a.subjects] == [x.id for x in b.subjects])
                self.assertFalse(same, f"{sid}: {a.id} → {b.id} gần trùng khung")

    def test_dialogue_shots_capped_and_speaker_on_screen(self):
        """chuỗi thoại: không shot nào giữ quá ~6,5 s; lúc một người đang nói, người đó có trong khung."""
        for sid in ("P13-S02", "P13-S07", "P13-S09"):
            sp, ls = self.scene(sid)
            r = film_scene.SceneRenderer(self.plan, sp, ls, 640, 360, 12)
            for s in r.shots:
                if s.force:
                    self.assertLessEqual(s.dur, r.MAX_DIALOGUE_SHOT + 0.05, f"{sid} {s.id} {s.dur:.1f}s")
            for c in r.cues:
                if c.speaker not in r.actors or c.t1 - c.t0 < 1.0:
                    continue
                t = (c.t0 + c.t1) / 2
                s = r.shot_at(t)
                if not s.force:
                    continue
                shown = [a.id for a in s.subjects if a.id not in s.hide] + ([s.subject.id] if s.subject else [])
                self.assertIn(c.speaker, shown, f"{sid} {c.id}: người nói không có trong khung {s.id}")

    def test_close_backdrop_matches_stage(self):
        """nền mờ của cận phải là đúng vùng sân khấu (không phóng thêm 4× thành sọc ngang)."""
        sp, ls = self.scene("P13-S02")
        W, H = 320, 180
        r = film_scene.SceneRenderer(self.plan, sp, ls, W, H, 12)
        cam = r.stage.clamp_cam(W * 0.45, H * 0.55, 1.5)
        a = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        r._dof_backdrop(cairo.Context(a), None, 300.0, cam)
        b = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        r.stage.draw_layers(cairo.Context(b), cam, 300.0, r.stage.layers, 1.0)
        da, db = bytes(a.get_data()), bytes(b.get_data())
        diff = sum(abs(x - y) for x, y in zip(da[::7], db[::7])) / len(da[::7])
        self.assertLess(diff, 20.0)        # lỗi cũ (phóng 4×) cho ≈31

    def test_map_animation_follows_narration(self):
        if not (ROOT / "engine" / "assets" / "maps" / "MAP_P13.py").exists():
            self.skipTest("chưa có MAP_P13")
        from engine import film_map
        sp, ls = self.scene("P13-S04")
        # mã cue của câu dẫn 763 s (số thứ tự đổi khi cảnh được làm dày thêm câu phía trước)
        vid = next(c["vid"] for c in sp["voice_cues"] if c["start_ms"] == 763000)
        pieces = {vid: {"start_ms": 763000, "end_ms": 786440, "pieces": [
            {"text": "Toàn thư chép kế của Ngô Quyền: sai người đem cọc lớn, vạt nhọn, đầu bịt sắt, đóng ngầm trước cửa biển.",
             "start_ms": 763000, "end_ms": 768830},
            {"text": "Đợi triều lên, cho thuyền nhẹ ra khiêu chiến rồi giả thua, nhử thuyền giặc theo vào trong hàng cọc.",
             "start_ms": 769130, "end_ms": 774180},
            {"text": "Khi triều rút, cọc nhô lên, thuyền lớn mắc lại, khó bề thoát ra.", "start_ms": 774480, "end_ms": 778270},
        ]}}
        r = film_scene.SceneRenderer(self.plan, sp, ls, RES[0], RES[1], 12, cue_timing=pieces)
        maps = [s for s in r.shots if s.mode == "map"]
        self.assertEqual([s.map_role for s in maps], ["first", "mid", "last"])
        rm = maps[0].map_anim
        self.assertIsNotNone(rm)
        T = rm.T
        self.assertTrue(769.0 <= T["tide_in"] <= 769.6, T["tide_in"])
        self.assertTrue(774.3 <= T["tide_out"] <= 775.0, T["tide_out"])
        self.assertTrue(763.0 <= T["stake0"] < T["stake1"] <= 769.0)
        # cọc hiện dần từng hàng; triều lên → chìm; triều rút → mũi tên lật ra biển, thuyền mắc lại
        self.assertEqual(rm.stake_k(0, 0, 7, 762.0), 0.0)
        self.assertGreater(rm.stake_k(0, 0, 7, T["stake1"] + 1.0), 0.99)
        self.assertGreater(rm.water(T["tide_in"] + 2.5), 0.9)
        self.assertEqual(rm.tide_dir(T["tide_in"] + 1.0)[0], 1)
        self.assertEqual(rm.tide_dir(T["tide_out"] + 1.0)[0], -1)
        self.assertLess(rm.water(T["stuck"] + 1.0), 0.05)
        self.assertEqual(len(rm.enemy(T["stuck"] + 2.0)), 3)
        self.assertTrue(all(b[4] for b in rm.enemy(T["stuck"] + 2.0)))
        # máy: rộng → đẩy vào khu cọc → rộng
        self.assertLess(r._map_cam(maps[0], 0.0)[0], 1.05)
        self.assertGreater(r._map_cam(maps[1], 0.5)[0], 1.6)
        self.assertLess(r._map_cam(maps[2], 1.0)[0], 1.05)
        # khung hình đổi theo thời gian trong shot giữa (không phải ảnh tĩnh)
        f1 = bytes(r.frame(maps[1].t0 + 0.5).get_data())
        f2 = bytes(r.frame(maps[1].t0 + 3.0).get_data())
        self.assertGreater(sum(1 for x, y in zip(f1[::11], f2[::11]) if x != y), len(f1[::11]) * 0.05)
        # spec gốc của tài sản không bị đổi sau khi vẽ
        self.assertTrue(maps[0].map[0].SPECS["cua_song"]["title"])
        # không có mốc trong lời dẫn → tỉ lệ dự phòng, vẫn tăng dần
        tt = film_map.keyword_times([("Lời dẫn không có từ khóa.", 10.0, 20.0)], 10.0, 20.0)
        vals = [tt[k] for k, _, _ in film_map.KEYS]
        self.assertEqual(vals, sorted(vals))

    def test_cue_pieces_close_mouth_between(self):
        c = Cue("c", "NV057", 10.0, 16.0, "Một hai ba. Bốn năm sáu.",
                pieces=[("Một hai ba.", 10.0, 12.0), ("Bốn năm sáu.", 14.0, 16.0)])
        self.assertEqual({c.mouth(12.3 + i * 0.1) for i in range(15)}, {"X"})
        self.assertTrue({c.mouth(14.0 + i * 0.05) for i in range(36)} - {"X"})

    def test_draw_option_only_when_asset_accepts(self):
        from engine.film_cast import SpriteBank, Actor
        bank = SpriteBank(LightProfile("trưa"))
        bank.warn = []
        a = Actor("NV054")

        class Mod:
            @staticmethod
            def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", armed=True):
                pass
        a2 = Actor("NV054")
        a2.mod = Mod
        self.assertEqual(bank.accepted(a2, {"armed": False}), {"armed": False})
        got = bank.accepted(a, {"armed": False})
        import inspect
        if "armed" not in inspect.signature(a.mod.draw).parameters:
            self.assertEqual(got, {})
            self.assertTrue(any("armed" in w for w in bank.warn))


    @unittest.skipUnless(HAS_FFMPEG, "cần ffmpeg/ffprobe")
    def test_mp4_subrange(self):
        sp, ls = self.scene("P13-S02")
        out = os.path.join(self.tmp, "s02.mp4")
        a = sp["start_ms"] + 20000
        res = film_scene.render_scene(self.plan, sp, ls, out, res=RES, fps=12, start_ms=a, end_ms=a + 1000)
        self.assertEqual(res["frames"], 12)
        self.assertAlmostEqual(res["duration_s"], 1.0, places=3)
        self.assertEqual((res["start_ms"], res["end_ms"]), (a, a + 1000))
        probe = json.loads(subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", out]))
        streams = probe["streams"]
        self.assertEqual([s["codec_type"] for s in streams], ["video"], "không có luồng tiếng")
        v = streams[0]
        self.assertEqual(v["codec_name"], "h264")
        self.assertEqual(v["pix_fmt"], "yuv420p")
        self.assertEqual((v["width"], v["height"]), RES)
        self.assertAlmostEqual(float(probe["format"]["duration"]), 1.0, delta=0.05)


if __name__ == "__main__":
    unittest.main()


class CrowdHeadTests(unittest.TestCase):
    """21/12, báo cáo máy 3 (P24): khăn vấn vẽ đè lên nón; sông Lục Đầu vẽ như mạng nhện."""

    def _look_pixels(self, kit_id):
        import cairo
        from engine import film_cast
        a = film_cast.Actor("QX_TEST", kit_id=kit_id, asset_id="QC01", name="x")
        a.look = {"female": True}
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 200, 200)
        c = cairo.Context(s)
        c.translate(100, 150)
        film_cast._draw_look(c, a, "bust", "idle", 0.0)
        s.flush()
        buf, st = s.get_data(), s.get_stride()
        return sum(1 for y in range(0, 72) for x in range(200) if buf[y * st + 4 * x + 3] > 20)

    def test_scarf_hidden_under_hat(self):
        self.assertGreater(self._look_pixels("K28"), 50)      # đầu trần: có khăn vấn
        self.assertEqual(self._look_pixels("K06"), 0)         # nón: khăn khuất dưới nón

    def test_luc_dau_confluence_is_water(self):
        import cairo
        import importlib
        m = importlib.import_module("engine.assets.settings.BC41")
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 640, 360)
        m.draw(cairo.Context(s), 640, 360, t=1.0, tod="morning")
        s.flush()
        buf, st = s.get_data(), s.get_stride()
        x, y = int(0.52 * 640), int(0.62 * 360)
        b, g, r = buf[y * st + 4 * x], buf[y * st + 4 * x + 1], buf[y * st + 4 * x + 2]
        self.assertGreater(b, r, "giữa cảnh phải là vùng nước hợp lưu")
