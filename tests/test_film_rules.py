# -*- coding: utf-8 -*-
"""Kiểm thử luật chung của bộ dựng cảnh (engine/film_rules.py + phần dùng luật trong engine/film_scene.py):
chọn bối cảnh/biến thể theo dữ liệu cho cả 50 phim, tra bản đồ/trục năm theo hợp đồng META.scene_presets
(dùng mô-đun giả), vai hư cấu, người đứng thay khi tài sản đang cưỡi ngựa, khung theo đường cắt."""
import sys
import types
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine import film_rules as rules  # noqa: E402
from engine import film_scene  # noqa: E402
from engine.film_stage import load_asset  # noqa: E402

RES = (256, 144)


def _scene(film, sid):
    plan, lit = film_scene.load_film(film)
    sp, ls = film_scene.find_scene(plan, lit, sid)
    return plan, sp, ls


def _has(kind, iid):
    return (ROOT / "engine" / "assets" / kind / f"{iid}.py").exists()


class BeatGraphicTests(unittest.TestCase):
    def test_map_timeline_and_negation(self):
        self.assertEqual(rules.beat_graphic("Bản đồ sông Bạch Đằng hiện dần, mũi tên đường thủy"), "map")
        self.assertEqual(rules.beat_graphic("Sơ đồ khu cọc theo con nước"), "map")
        self.assertIsNone(rules.beat_graphic("Không sơ đồ trận, chỉ cảnh người"))
        self.assertIsNone(rules.beat_graphic("Tránh dùng bản đồ có tọa độ"))
        self.assertEqual(rules.beat_graphic("Sơ đồ thời gian 938–968"), "timeline")
        self.assertEqual(rules.beat_graphic("Mốc 931, 937, 938"), "timeline")
        self.assertEqual(rules.beat_graphic("Dòng thời gian hiện từng nấc"), "timeline")
        self.assertIsNone(rules.beat_graphic("Hai người đứng ở bến nước"))


class StageRuleTests(unittest.TestCase):
    def test_setting_params_read_from_draw_signature(self):
        for sid in ("BC22", "BC23"):
            if not _has("settings", sid):
                self.skipTest(f"chưa có {sid}")
        p22 = rules.setting_params(load_asset("settings", "BC22")[0])
        p23 = rules.setting_params(load_asset("settings", "BC23")[0])
        self.assertIn("variant", p22)
        self.assertIn("noi_that", p23.get("variant") or [])

    def test_domestic_dialogue_borrows_interior(self):
        """thoại trong nhà ở bối cảnh không có nội cảnh → mượn BC23 noi_that, không ghi chú địa danh."""
        if not _has("settings", "BC23"):
            self.skipTest("chưa có BC23")
        plan, sp, ls = _scene("P48", "P48-S02")
        st = rules.choose_stage(sp.get("setting"), sp, ls)
        self.assertTrue(st["interior"])
        self.assertEqual((st["sid"], st["opts"].get("variant")), ("BC23", "noi_that"))
        self.assertTrue(st["borrowed"])
        r = film_scene.SceneRenderer(plan, sp, ls, RES[0], RES[1], 12)
        self.assertEqual(r.main_key[0], "BC23")
        self.assertFalse(r.place_captions, "bối cảnh mượn không mang tên địa danh của bối cảnh gốc")

    def test_weather_words_in_light_do_not_make_exterior(self):
        """'Mây che nắng, lịch vẫn cùng mặt bàn' + cha viết bên bàn → trong nhà (mây ngoài cửa sổ)."""
        if not _has("settings", "BC23"):
            self.skipTest("chưa có BC23")
        sp = {"id": "PZZ-S01", "setting": "BC69", "light": "Mây che nắng, lịch vẫn cùng mặt bàn",
              "beats": [{"source_beat": "Cha ngừng viết"}, {"source_beat": "Cha đặt bút ngang"}]}
        ls = {"label": "dramatization", "lines": [{"speaker": "QL", "text": "Thưa cha."}]}
        st = rules.choose_stage("BC69", sp, ls)
        self.assertTrue(st["interior"], st)
        sp2 = dict(sp, light="Gió bờ sông, nắng ruộng",
                   beats=[{"source_beat": "Hai người đi dọc bờ sông"}, {"source_beat": "Thuyền qua bến"}])
        self.assertFalse(rules.choose_stage("BC69", sp2, ls)["interior"])

    def test_exterior_variant_by_keywords_and_battle_default(self):
        for sid in ("BC21", "BC22"):
            if not _has("settings", sid):
                self.skipTest(f"chưa có {sid}")
        sp = {"id": "PZZ-S02", "setting": "BC21", "beats": [{"source_beat": "Gió lùa qua lau sậy ven sông"}]}
        ls = {"label": "historical", "light": "Nắng sớm trên bãi lau sậy", "lines": []}
        self.assertEqual(rules.choose_stage("BC21", sp, ls)["opts"].get("variant"), "lau")
        # BC22 công bố VARIANTS (mặc định = cảnh trận có cọc): cảnh thường luôn nhận một biến thể dân sinh,
        # chữ "làng/xóm" chọn 'lang'; cảnh trận giữ mặc định
        sp2 = {"id": "PZZ-S03", "setting": "BC22", "beats": [{"source_beat": "Dân làng ra bến, xóm ven sông"}]}
        ls2 = {"label": "historical", "light": "Trưa", "lines": []}
        self.assertEqual(rules.choose_stage("BC22", sp2, ls2)["opts"].get("variant"), "lang")
        sp3 = dict(sp2, beats=[{"source_beat": "Toàn cảnh"}])
        self.assertIn(rules.choose_stage("BC22", sp3, ls2)["opts"].get("variant"), ("calm", "lang"))
        self.assertFalse(rules.choose_stage("BC22", sp3, ls2, battle=True)["opts"])

    def test_options_only_when_asset_accepts_all_films(self):
        """mọi cảnh không trận của 50 phim: kwargs bối cảnh luôn nằm trong chữ ký draw của tài sản."""
        n = 0
        for i in range(1, 51):
            fid = f"P{i:02d}"
            try:
                plan, lit = film_scene.load_film(fid)
            except Exception:  # noqa: BLE001 — phim chưa có kịch bản
                continue
            for sp in plan.get("scenes") or []:
                if sp.get("kind") == "battle" or sp.get("battle_id"):
                    continue
                try:
                    _, ls = film_scene.find_scene(plan, lit, sp["id"])
                except Exception:  # noqa: BLE001
                    continue
                st = rules.choose_stage(sp.get("setting"), sp, ls)
                mod, _ = load_asset("settings", st["sid"])
                if mod is None:
                    self.assertFalse(st["opts"])
                    continue
                params = rules.setting_params(mod)
                for k, v in st["opts"].items():
                    self.assertTrue(rules.accepts(mod.draw, k), (sp["id"], st))
                    if params.get(k):
                        self.assertIn(v, params[k], (sp["id"], st))
                n += 1
        self.assertGreater(n, 50)

    def test_p13_override_table_kept(self):
        plan, sp, ls = _scene("P13", "P13-S09")
        r = film_scene.SceneRenderer(plan, sp, ls, RES[0], RES[1], 12)
        self.assertEqual(dict(r.main_key[1]).get("variant"), "noi_that")
        self.assertTrue(dict(r.main_key[1]).get("den"))


def _fake_graphic(kind, presets, scene_presets, calls):
    mod = types.ModuleType(f"fake_{kind}")
    mod.META = {"id": f"FAKE_{kind}", "kind": kind, "presets": list(presets), "scene_presets": dict(scene_presets)}

    def draw(ctx, W, H, t=0.0, preset=None, a=1.0, progress=1.0):
        calls.append((preset, progress))
        ctx.set_source_rgb(0.85, 0.75, 0.55)
        ctx.paint()
        ctx.set_source_rgb(0.1, 0.2, 0.5)
        ctx.rectangle(W * 0.1, H * 0.4, W * 0.8 * max(0.05, progress), H * 0.1)
        ctx.fill()

    mod.draw = draw
    return mod


def _graphic_scene(sid="PZZ-S01"):
    def shot(i, a, b, cam, fp):
        return {"id": f"{sid}-SH{i}", "start_ms": a, "end_ms": b, "camera": cam, "move": "slow_push",
                "framing_profile": fp}
    sp = {"id": sid, "start_ms": 0, "end_ms": 60000, "setting": "BC22", "light": "Nắng sớm",
          "beats": [{"id": "B1", "start_ms": 0, "end_ms": 30000,
                     "source_beat": "Bản đồ sông hiện dần, mũi tên đường thủy",
                     "shots": [shot(1, 0, 15000, "wide", "graphic"), shot(2, 15000, 30000, "medium", "graphic")]},
                    {"id": "B2", "start_ms": 30000, "end_ms": 60000,
                     "source_beat": "Trục năm 938, 968, 979 hiện từng mốc",
                     "shots": [shot(3, 30000, 45000, "wide", "context"), shot(4, 45000, 60000, "medium", "context")]}],
          "voice_cues": [{"vid": f"{sid}-V1", "speaker": "Ngọc Linh", "start_ms": 1000, "end_ms": 28000,
                          "text": "Theo sơ đồ ước lệ, con sông chảy ra biển."}]}
    ls = {"id": sid, "setting": "BC22", "light": "Nắng sớm", "label": "historical",
          "lines": [{"speaker": "Ngọc Linh", "text": "Theo sơ đồ ước lệ, con sông chảy ra biển.",
                     "start": 1.0, "end": 28.0}]}
    plan = {"id": "PZZ", "title": "Phim thử", "asset_ids": [], "scenes": [sp]}
    return plan, sp, ls


class GraphicLookupTests(unittest.TestCase):
    def setUp(self):
        if not _has("settings", "BC22"):
            self.skipTest("chưa có BC22")
        self.orig = film_scene.load_asset

    def tearDown(self):
        film_scene.load_asset = self.orig

    def _patch(self, table):
        orig = self.orig

        def fake(kind, iid):
            if (kind, iid) in table:
                return table[(kind, iid)], None
            if kind in ("maps", "graphics") and iid.endswith("_PZZ"):
                return None, "missing"
            return orig(kind, iid)
        film_scene.load_asset = fake

    def test_map_and_timeline_from_contract_with_progress(self):
        mcalls, tcalls = [], []
        fmap = _fake_graphic("map", ["toan_canh", "cua_song"], {"PZZ-S01": "cua_song"}, mcalls)
        ftl = _fake_graphic("timeline", ["dau", "giua"], {"PZZ-S01": "giua"}, tcalls)
        self._patch({("maps", "MAP_PZZ"): fmap, ("graphics", "GFX_TL_PZZ"): ftl})
        plan, sp, ls = _graphic_scene()
        r = film_scene.SceneRenderer(plan, sp, ls, RES[0], RES[1], 12)
        maps = [s for s in r.shots if s.mode == "map"]
        self.assertEqual(len(maps), 2)
        self.assertEqual({s.map[1] for s in maps}, {"cua_song"})
        tl = [s for s in r.shots if s.gfx]
        self.assertTrue(tl)
        self.assertEqual(tl[0].gfx[1], {"preset": "giua"})
        # tiến độ tăng dần theo cửa sổ nhịp (bản đồ 20–40 s không đứng yên)
        for t in (1.0, 8.0, 16.0, 24.0, 29.5):
            r.frame(t)
        progs = [p for _, p in mcalls]
        self.assertEqual(progs, sorted(progs))
        # đầu nhịp đã thấy tựa + nền + tên vùng (sàn MAP_FLOOR), nhãn/mũi tên còn chờ hiện dần
        self.assertGreaterEqual(progs[0], film_scene.MAP_FLOOR)
        self.assertLess(progs[0], film_scene.MAP_FLOOR + 0.05)
        self.assertGreater(progs[-1], 0.95)
        for t in (31.0, 40.0, 50.0, 59.0):
            r.frame(t)
        tprogs = [p for pr, p in tcalls if pr == "giua"]
        self.assertTrue(tprogs)
        self.assertEqual(tprogs, sorted(tprogs))
        self.assertGreater(tprogs[-1], tprogs[0])

    def test_first_preset_when_scene_not_listed(self):
        calls = []
        fmap = _fake_graphic("map", ["mot", "hai"], {"PZZ-S09": "hai"}, calls)
        self._patch({("maps", "MAP_PZZ"): fmap})
        plan, sp, ls = _graphic_scene()
        warn = []
        r = film_scene.SceneRenderer(plan, sp, ls, RES[0], RES[1], 12, warnings=warn)
        maps = [s for s in r.shots if s.mode == "map"]
        self.assertTrue(maps)
        self.assertEqual(maps[0].map[1], "mot")

    def test_missing_assets_fall_back_to_moving_setting(self):
        self._patch({})
        plan, sp, ls = _graphic_scene()
        warn = []
        r = film_scene.SceneRenderer(plan, sp, ls, RES[0], RES[1], 12, warnings=warn)
        self.assertFalse([s for s in r.shots if s.mode == "map"])
        joined = " ".join(r.warn)
        self.assertIn("MAP_PZZ", joined)
        self.assertIn("GFX_TL_PZZ", joined)
        first = r.shots[0]
        self.assertNotEqual(first.cam0, first.cam1, "thiếu bản đồ: máy phải trôi chậm, không khung tĩnh")
        img = bytes(r.frame(5.0).get_data())
        self.assertGreater(len(set(img[::53])), 10, "không được ra khung đen/trống")
        # trục năm thủ tục khi thiếu tài sản (nhịp có ≥2 năm)
        self.assertTrue(any(s.timeline for s in r.shots if s.bi == 1))


class CastRuleTests(unittest.TestCase):
    def test_fictional_roles_from_cast_role(self):
        plan, sp, ls = _scene("P48", "P48-S02")
        r = film_scene.SceneRenderer(plan, sp, ls, RES[0], RES[1], 12)
        roles = {a.id: a for a in r.actors.values() if a.role == "vai hư cấu"}
        self.assertIn("BAC_HA_CON", roles)
        self.assertIn("BAC_HA_CHA", roles)
        # vai có tài sản riêng engine/assets/characters/<cast_role>.py thì dựng bằng tài sản đó
        self.assertEqual(roles["BAC_HA_CON"].asset_id, "BAC_HA_CON")
        self.assertEqual(roles["BAC_HA_CHA"].asset_id, "BAC_HA_CHA")
        # stature: tầm vóc thật; height là hệ số sân khấu (=1 với tài sản trẻ em tự nhân height khi vẽ)
        self.assertLess(roles["BAC_HA_CON"].stature, roles["BAC_HA_CHA"].stature)
        spk = {c.speaker for c in r.cues}
        self.assertFalse({"Quân lính"} & spk, "lời 'Quân lính' phải gán cho vai cụ thể")

    def test_anonymous_pair_distinguishable(self):
        plan, sp, ls = _scene("P35", "P35-S02")
        r = film_scene.SceneRenderer(plan, sp, ls, RES[0], RES[1], 12)
        a, b = r.actors.get("QL_A"), r.actors.get("QL_B")
        self.assertIsNotNone(a)
        self.assertIsNotNone(b)
        self.assertNotEqual((a.look_key(), a.kit.get("mau_ao")), (b.look_key(), b.kit.get("mau_ao")))

    def test_mounted_asset_standin_and_close(self):
        plan, sp, ls = _scene("P05", "P05-S04")
        r = film_scene.SceneRenderer(plan, sp, ls, RES[0], RES[1], 12)
        mounted = [a for a in r.actors.values() if a.standin]
        if not mounted:
            self.skipTest("không còn tài sản đang cưỡi trong cảnh này")
        ids = {a.id for a in mounted}
        for s in r.shots:
            if s.mode == "stage" and len(s.subjects) == 1 and s.subjects[0].id in ids:
                self.assertLess(s.cam0[2], 2.6, "trung cảnh đơn người đứng thay phải chuyển sang cận")
        # tốp lính hô không đứng trùng chỗ vai chính
        if r.troop:
            for t in r.troop:
                for nid in r.scene_cast:
                    self.assertGreaterEqual(abs(t.x - r.actors[nid].x), 0.09)

    def test_medium_singles_respect_cut_lines(self):
        """trung cảnh/toàn thân đơn: mép dưới khung không cắt ngang ống chân/đầu gối."""
        for film, sid in (("P01", "P01-S02"), ("P48", "P48-S02"), ("P35", "P35-S02"), ("P13", "P13-S02")):
            plan, sp, ls = _scene(film, sid)
            r = film_scene.SceneRenderer(plan, sp, ls, 640, 360, 12)
            for s in r.shots:
                if s.mode != "stage" or len(s.subjects) != 1 or s.cam0 is None:
                    continue
                body = r._body(s.subjects[0])[3]
                for cam in (s.cam0, s.cam1):
                    f = r._cut_of(cam[2], body)
                    self.assertFalse(0.74 < f < 1.04, (sid, s.id, round(f, 3)))

    def test_close_up_keeps_head_in_frame(self):
        plan, sp, ls = _scene("P13", "P13-S09")
        r = film_scene.SceneRenderer(plan, sp, ls, 640, 360, 12)
        closes = [s for s in r.shots if s.mode == "close" and s.subject is not None]
        self.assertTrue(closes)
        img = r.frame(closes[0].t0 + 0.5)
        self.assertGreater(len(set(bytes(img.get_data())[::97])), 10)


if __name__ == "__main__":
    unittest.main()


class WindowPresetTests(unittest.TestCase):
    def test_scene_windows_cover_beat(self):
        import types
        mod = types.SimpleNamespace(META={"scene_windows": {"P99-S01": [[100, 140], [200, 240, "b"]]}})
        self.assertEqual(rules.window_preset(mod, "P99-S01", 100, 136), (True, None))
        self.assertEqual(rules.window_preset(mod, "P99-S01", 205, 245), (True, "b"))
        self.assertEqual(rules.window_preset(mod, "P99-S01", 136, 170), (False, None))
        self.assertEqual(rules.window_preset(mod, "P99-S02", 100, 136), (False, None))
        self.assertEqual(rules.window_preset(None, "P99-S01", 100, 136), (False, None))

    def test_hoa_do_is_map(self):
        self.assertEqual(rules.beat_graphic("Chuyển sang họa đồ lịch sử khái quát"), "map")
