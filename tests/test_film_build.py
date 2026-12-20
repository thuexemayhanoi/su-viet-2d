"""tools/film_build.py: plan, mốc giọng, checkpoint dựng, SRT, cập nhật MANIFEST và một vòng ráp nhỏ.
Dùng bộ dựng giả và WAV giả: không gọi VieNeu-TTS thật, không dựng hình thật."""
import csv
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
spec = importlib.util.spec_from_file_location("film_build", ROOT / "tools" / "film_build.py")
FB = importlib.util.module_from_spec(spec)
sys.modules["film_build"] = FB          # để tiến trình con (--jobs) tìm được hàm
spec.loader.exec_module(FB)
import film_srt as FS  # noqa: E402

def wjson(p, obj):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False)


def rjson(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


HAS_FFMPEG = shutil.which("ffmpeg") is not None and shutil.which("ffprobe") is not None

STUB = textwrap.dedent('''
    import json, os, subprocess
    RENDERER_VERSION = "stub-1"

    def _mk(out, dur, res, fps):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
                        f"color=c=0x405060:s={res[0]}x{res[1]}:r={fps}:d={dur:.3f}", "-c:v", "libx264",
                        "-preset", "ultrafast", "-pix_fmt", "yuv420p", out], check=True)

    def _log(name):
        with open(os.environ["STUB_CALLS"], "a") as f:
            f.write(name + "\\n")

    def render_scene(film_plan, scene_plan, literary_scene, out_mp4, *, res=(1280, 720), fps=24,
                     start_ms=None, end_ms=None, cue_timing=None, stills=None):
        if os.environ.get("STUB_FAIL") == scene_plan["id"]:
            raise RuntimeError("stub crash")
        a = scene_plan["start_ms"] if start_ms is None else start_ms
        b = scene_plan["end_ms"] if end_ms is None else end_ms
        _mk(out_mp4, (b - a) / 1000, res, fps)
        _log(scene_plan["id"])
        return {"duration_s": (b - a) / 1000, "frames": round((b - a) / 1000 * fps), "warnings": [],
                "shots_rendered": 1, "cue_timing_seen": len(cue_timing or [])}

    def render_battle_scene(battle_id, scene_plan, literary_scene, out_mp4, *, res=(1280, 720), fps=24,
                            start_ms=None, end_ms=None, stills=None, cinematic_v3=True):
        # như engine/battle_adapter.py: start_ms/end_ms tính từ đầu cảnh trận
        a = 0 if start_ms is None else start_ms
        b = scene_plan["end_ms"] - scene_plan["start_ms"] if end_ms is None else end_ms
        d = (b - a) / 1000
        _mk(out_mp4, d, res, fps)
        ev = out_mp4[:-4] + ".events.json"
        fr = [[t / 10, 30, 80, 4, 0, 6, 2, 100, 0.0, 1.0] for t in range(int(d * 10))]
        evs = [[0.2, "order", "charge", "infantry", "A"], [0.6, "shot", 5.0, 20.0], [1.0, "splash", -3.0, 30.0],
               [1.4, "impact", 2.0, 10.0]]
        with open(ev, "w") as f:
            json.dump({"camera_v3": True, "preset": "river_estuary", "frames": fr, "events": evs}, f)
        _log(scene_plan["id"])
        return {"duration_s": d, "frames": round(d * fps), "warnings": [], "event_log_path": ev}
''')


class FakeTTS:
    """thay VieNeu: WAV 48 kHz mono, độ dài tỉ lệ số ký tự."""
    sec_per_char = 0.05
    calls = 0

    def provenance(self, need):
        return {"engine": "fake", "script_sha256": "0" * 64, "model_pins": {}, "voices_used": {v: {} for v in need},
                "narrator": {"name": FB.NARRATOR, "preset_fingerprint": "fake"}}

    def synth(self, lines, outdir, asr=False, log_path=None):
        type(self).calls += 1
        os.makedirs(outdir, exist_ok=True)
        reps = []
        for k, L in enumerate(lines):
            d = self.sec_per_char * len(L["text"])
            t = np.arange(int(d * 48000)) / 48000
            y = 0.3 * np.sin(2 * np.pi * (180 + 20 * k) * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * t))
            sf.write(os.path.join(outdir, L["id"] + ".wav"), y.astype(np.float32), 48000, subtype="PCM_16")
            reps.append({"id": L["id"], "text": L["text"], "voice": L["voice"], "issues": []})
        rep = {"status": "pass", "lines": reps}
        wjson(os.path.join(outdir, "qa_report.json"), rep)
        return 0, rep


def write_fixture(d):
    """phim giả TST01 (6 s): cảnh phim 3 s có MC + một vai, cảnh trận TB1 3 s có tiếng quân hô."""
    film_dir_ = {"id": "TST01", "title": "Phim thử", "duration_ms": 6000, "scenes": [
        {"id": "TST01-S01", "start_ms": 0, "end_ms": 3000, "setting": "BC22", "beats": [],
         "voice_cues": [
             {"vid": "TST01-S01-V01", "speaker": "Ngọc Linh", "start_ms": 200, "end_ms": 1600, "label": "narration",
              "text": "Sông Bạch Đằng năm ấy."},
             {"vid": "TST01-S01-V02", "speaker": "NV058", "start_ms": 1700, "end_ms": 2700,
              "label": "hư cấu nghệ thuật", "text": "Cụ còn nhớ không?"}]},
        {"id": "TST01-S02", "start_ms": 3000, "end_ms": 6000, "setting": "BC22", "battle_ref": "TB1"}]}
    film_lit = {"id": "TST01", "scenes": [
        {"id": "TST01-S01", "start": 0, "end": 3, "audio_direction": "Gió, tiếng nước", "lines": []},
        {"id": "TST01-S02", "start": 3, "end": 6, "battle_ref": "TB1", "lines": []}]}
    b_dir = {"id": "TB1", "duration_ms": 3000, "scenes": [
        {"id": "TB1-S01", "start_ms": 0, "end_ms": 3000, "setting": "BC22", "beats": [],
         "voice_cues": [{"vid": "TB1-S01-V01", "speaker": "Quân lính", "start_ms": 500, "end_ms": 1500,
                         "label": "hư cấu nghệ thuật", "text": "Tiến lên!"}]}]}
    b_lit = {"id": "TB1", "scenes": [{"id": "TB1-S01", "start": 0, "end": 3, "audio_direction": "Trống, sóng", "lines": []}]}
    files = {}
    for kind, xid, lit, dr in (("film", "TST01", film_lit, film_dir_), ("battle", "TB1", b_lit, b_dir)):
        lp, dp = os.path.join(d, f"lit_{xid}.json"), os.path.join(d, f"dir_{xid}.json")
        wjson(lp, lit)
        wjson(dp, dr)
        files[(kind, xid)] = (lp, dp)
    return files


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="fb_test_")
        self.env0 = dict(os.environ)
        os.environ["FILM_BUILD_OUT"] = os.path.join(self.tmp, "out")
        os.environ["FILM_BUILD_MANIFEST"] = os.path.join(self.tmp, "MANIFEST.csv")
        gate = os.path.join(self.tmp, "VOICE_GATE.md")
        Path(gate).write_text("## Trạng thái cổng\n\n**PASS** — thử\n", encoding="utf-8")
        os.environ["FILM_BUILD_VOICE_GATE"] = gate
        stub_dir = os.path.join(self.tmp, "stub")
        os.makedirs(stub_dir)
        Path(stub_dir, "fb_stub_renderer.py").write_text(STUB, encoding="utf-8")
        sys.path.insert(0, stub_dir)
        os.environ["FILM_BUILD_RENDERERS"] = "film_scene=fb_stub_renderer:render_scene,battle=fb_stub_renderer:render_battle_scene"
        os.environ["STUB_CALLS"] = os.path.join(self.tmp, "calls.txt")
        self.files = write_fixture(self.tmp)
        self._saved = (FB.src_paths, FB.matrix_minutes, FB.TTS_FACTORY)
        FB.src_paths = lambda kind, xid: self.files[(kind, xid)]
        FB.matrix_minutes = lambda fid: 0.1
        FB.TTS_FACTORY = FakeTTS
        FakeTTS.sec_per_char = 0.05

    def tearDown(self):
        FB.src_paths, FB.matrix_minutes, FB.TTS_FACTORY = self._saved
        os.environ.clear()
        os.environ.update(self.env0)
        sys.path = [p for p in sys.path if not p.startswith(self.tmp)]
        sys.modules.pop("fb_stub_renderer", None)
        shutil.rmtree(self.tmp, ignore_errors=True)

    def calls(self):
        p = os.environ["STUB_CALLS"]
        return Path(p).read_text().split() if os.path.exists(p) else []


class TestPlan(unittest.TestCase):
    def test_all_films_match_matrix(self):
        films = rjson(ROOT / "data" / "films.json")
        total = 0
        for fid in sorted(films):
            plan = FB.build_plan(fid)
            self.assertEqual(plan["total_ms"], films[fid]["phut"] * 60000, fid)
            t = 0
            for s in plan["segments"]:
                self.assertEqual(s["t0_ms"], t, s["seg_id"])
                self.assertGreater(s["dur_ms"], 0)
                t += s["dur_ms"]
            for c in plan["cues"]:
                seg = next(s for s in plan["segments"] if s["seg_id"] == c["seg_id"])
                self.assertGreaterEqual(c["plan_start_ms"], seg["t0_ms"])
                self.assertLess(c["plan_start_ms"], seg["t0_ms"] + seg["dur_ms"])
                if c["role"] == "narrator":
                    self.assertEqual(c["voice"], "Ngọc Linh")
                else:
                    self.assertNotIn(c["voice"], ("Ngọc Linh", "Adam bựa"))
            self.assertEqual(len({c["vid"] for c in plan["cues"]}), len(plan["cues"]))
            total += plan["total_ms"]
        self.assertEqual(total, 2500 * 60000)

    def test_mismatch_fails_loudly(self):
        saved = FB.matrix_minutes
        FB.matrix_minutes = lambda fid: 61
        try:
            with self.assertRaises(FB.BuildError) as cm:
                FB.build_plan("P13")
            self.assertEqual(cm.exception.code, FB.EXIT_PLAN)
        finally:
            FB.matrix_minutes = saved

    def test_pilot_plan(self):
        p = FB.build_pilot_plan()
        self.assertTrue(120000 <= p["total_ms"] <= 180000)
        kinds = {s["renderer"] for s in p["segments"]}
        self.assertEqual(kinds, {"film_scene", "battle"})
        roles = {c["role"] for c in p["cues"]}
        self.assertIn("narrator", roles)
        self.assertIn("character", roles)
        for c in p["cues"]:      # cue phải nằm gọn trong khoảng trích
            seg = next(s for s in p["segments"] if s["seg_id"] == c["seg_id"])
            self.assertTrue(seg["t0_ms"] <= c["plan_start_ms"] and c["plan_end_ms"] <= seg["t0_ms"] + seg["dur_ms"])


class TestTiming(unittest.TestCase):
    def test_keeps_plan_when_fits(self):
        fit, over = FB.fit_timing([{"vid": "a", "p": 1.0, "pe": 4.0, "d": 2.0},
                                   {"vid": "b", "p": 5.0, "pe": 9.0, "d": 3.0}], 20.0)
        self.assertEqual(over, 0)
        self.assertEqual([f["start"] for f in fit], [1.0, 5.0])

    def test_slot_overrun_shifts_into_silence(self):
        fit, over = FB.fit_timing([{"vid": "a", "p": 1.0, "pe": 3.0, "d": 4.5},
                                   {"vid": "b", "p": 4.0, "pe": 6.0, "d": 1.0}], 20.0)
        self.assertEqual(over, 0)
        self.assertAlmostEqual(fit[1]["start"], 1.0 + 4.5 + FB.CUE_GAP_S)
        self.assertGreater(fit[0]["slot_over"], 0)
        for f, d in zip(fit, (4.5, 1.0)):
            self.assertAlmostEqual(f["end"] - f["start"], d)     # không cắt lời

    def test_pulls_back_near_segment_end(self):
        fit, over = FB.fit_timing([{"vid": "a", "p": 2.0, "pe": 4.0, "d": 2.0},
                                   {"vid": "b", "p": 8.0, "pe": 9.5, "d": 3.0}], 10.0)
        self.assertEqual(over, 0)
        self.assertLessEqual(fit[1]["end"], 10.0 - FB.CUE_TAIL_S + 1e-9)
        self.assertGreaterEqual(fit[1]["start"] - fit[0]["end"], FB.CUE_GAP_S - 1e-9)

    def test_reports_overrun_never_cuts(self):
        fit, over = FB.fit_timing([{"vid": "a", "p": 0.5, "pe": 2.0, "d": 6.0},
                                   {"vid": "b", "p": 3.0, "pe": 4.0, "d": 5.0}], 8.0)
        self.assertGreater(over, 0)
        for f, d in zip(fit, (6.0, 5.0)):
            self.assertAlmostEqual(f["end"] - f["start"], d)


class TestRendererCall(unittest.TestCase):
    def test_time_bases(self):
        seg = {"renderer": "battle", "battle_id": "T21", "subrange": True, "plan_start_ms": 545000, "plan_end_ms": 600000}
        task = {"seg": seg, "dscene": {"id": "T21-S07", "start_ms": 540000, "end_ms": 630000}, "lscene": None,
                "res": [1280, 720], "fps": 24, "cue_timing": None, "timing_source": "none"}
        args, kw = FB.renderer_call(task, "x.mp4", stills=[1.0])
        self.assertEqual(args[0], "T21")
        self.assertEqual((kw["start_ms"], kw["end_ms"]), (5000, 60000))     # tính từ đầu cảnh trận
        self.assertEqual(kw["stills"], [6.0])
        fseg = {"renderer": "film_scene", "subrange": True, "plan_start_ms": 253000, "plan_end_ms": 320000}
        ftask = {"seg": fseg, "dscene": {"id": "P13-S02", "start_ms": 240000, "end_ms": 480000}, "lscene": None,
                 "res": [1280, 720], "fps": 24, "timing_source": "voice", "film_plan_file": "screenplay/director/films/P13.json",
                 "cue_timing": [{"vid": "P13-S02-V01", "start_ms": 255100, "end_ms": 258300}]}
        args, kw = FB.renderer_call(ftask, "y.mp4", stills=[2.0])
        self.assertEqual((kw["start_ms"], kw["end_ms"]), (253000, 320000))  # tuyệt đối trên phim
        self.assertEqual(kw["cue_timing"], {"P13-S02-V01": {"start_ms": 255100, "end_ms": 258300}})
        self.assertEqual(kw["stills"], [2.0])
        self.assertEqual(args[0]["id"], "P13")

    def test_pilot_voice_status_pending_listen(self):
        g = {"status": "PENDING_LISTEN"}
        self.assertEqual(FB.qa_status_of(FB.PILOT_ID, True, g, {"pass": True}), "AUTO_PASS_VOICE_PENDING_LISTEN")
        self.assertEqual(FB.qa_status_of("P13", True, g, None), "BLOCKED_VOICE_GATE")
        self.assertEqual(FB.qa_status_of("P13", True, {"status": "PASS"}, None), "AUTO_PASS_PENDING_REVIEW")
        self.assertEqual(FB.qa_status_of("P13", True, {"status": "PASS"}, {"pass": True}), "PASS")


class TestSrt(unittest.TestCase):
    def test_srt_from_manifest(self):
        text = ("Toàn thư chép lời Ngô Quyền với các tướng: Hoằng Tháo còn non dại, đem quân từ xa đến, "
                "quân lính còn mỏi mệt. Ta lấy sức khỏe đợi quân mỏi mệt thì tất phá được.")
        pieces = FS.tts_pieces(text)
        off, ps = 0.0, []
        for p in pieces:
            d = 0.07 * len(p)
            ps.append({"text": p, "offset_s": off, "dur_s": d})
            off += d + 0.3
        vman = {"cues": {"A": {"start_s": 5.0, "pieces": ps},
                         "B": {"start_s": 5.0 + off + 0.4, "pieces": [{"text": "Tiến lên!", "offset_s": 0, "dur_s": 0.8}]}}}
        blocks = FB.srt_from_manifest(vman)
        parsed = FS.parse_srt(FS.to_srt(blocks))
        chk = FS.check_srt(parsed, cps_fail=40)
        self.assertEqual(chk["errors"], [])
        self.assertAlmostEqual(parsed[0]["start"], 5.0, places=2)
        for a, b in zip(parsed, parsed[1:]):
            self.assertLessEqual(a["end"], b["start"])
        for b in parsed:
            self.assertLessEqual(len(b["lines"]), 2)
            self.assertTrue(all(len(x) <= 42 for x in b["lines"]))
        joined = " ".join(" ".join(b["lines"]) for b in parsed)
        self.assertEqual(joined.split(), (text + " Tiến lên!").split())


class TestManifestCsv(Base):
    def test_updates_only_three_columns(self):
        p = os.environ["FILM_BUILD_MANIFEST"]
        rows = [["film_id", "title", "matrix_minutes", "mp4_minutes", "export_path", "qa_status", "issues"],
                ["P01", "Nỏ thần", "45", "", "", "", "dòng 1\ndòng 2, có phẩy"],
                ["P02", "Hai Bà", "45", "", "", "", ""]]
        buf = io.StringIO()
        csv.writer(buf, lineterminator="\n").writerows(rows)
        Path(p).write_text(buf.getvalue(), encoding="utf-8-sig")
        FB.update_manifest("P01", 45.02, "out/films/P01/P01.mp4", "AUTO_PASS_PENDING_REVIEW")
        FB.update_manifest("P51X", 1.0, "x.mp4", "FAIL_AUTO")
        raw = Path(p).read_bytes()
        self.assertTrue(raw.startswith(b"\xef\xbb\xbf"))
        got = list(csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline="")))
        self.assertEqual(got[0], rows[0])
        self.assertEqual(got[1], ["P01", "Nỏ thần", "45", "45.02", "out/films/P01/P01.mp4", "AUTO_PASS_PENDING_REVIEW",
                                  "dòng 1\ndòng 2, có phẩy"])
        self.assertEqual(got[2], rows[2])
        self.assertEqual(got[3][0], "P51X")
        self.assertEqual(got[3][5], "FAIL_AUTO")


class TestVoice(Base):
    def test_voice_manifest_and_cue_timing(self):
        FB.write_plan("TST01")
        man = FB.cmd_voice("TST01")
        self.assertEqual(man["status"], "OK")
        self.assertEqual(man["voice_qa_status"], "PASS")
        self.assertEqual(man["narrator_settings"]["temperature"], 0.5)
        self.assertTrue(man["settings"]["asr"])
        self.assertEqual(set(man["cues"]), {"TST01-S01-V01", "TST01-S01-V02", "TB1-S01-V01"})
        c = man["cues"]["TST01-S01-V01"]
        self.assertEqual(c["voice"], "Ngọc Linh")
        self.assertEqual(len(c["sha256"]), 64)
        self.assertAlmostEqual(c["dur_s"], sf.info(os.path.join(FB.ROOT, c["wav"])).duration, places=2)
        self.assertEqual(man["cues"]["TB1-S01-V01"]["role"], "crowd")
        bt = man["cue_timing"]["TST01-S02__TB1-S01"][0]
        self.assertEqual(bt["start_ms"], int(round(bt["seg_start_s"] * 1000)))   # hệ mốc của trận (tính từ đầu trận)
        # chạy lại: checkpoint, không gọi TTS
        n = FakeTTS.calls
        FB.cmd_voice("TST01")
        self.assertEqual(FakeTTS.calls, n)

    def test_overrun_reported_not_cut(self):
        FB.write_plan("TST01")
        FakeTTS.sec_per_char = 0.4          # "Tiến lên!" 9 ký tự → 3,6 s trong đoạn 3 s
        with self.assertRaises(FB.BuildError) as cm:
            FB.cmd_voice("TST01")
        self.assertEqual(cm.exception.code, FB.EXIT_OVERRUN)
        man = rjson(FB.voice_manifest_path("TST01"))
        self.assertEqual(man["status"], "OVERRUN")
        self.assertTrue(man["overruns"])
        for c in man["cues"].values():
            self.assertAlmostEqual(c["seg_end_s"] - c["seg_start_s"], c["dur_s"], places=3)

    def test_blocked_voice_when_vieneu_missing(self):
        FB.write_plan("TST01")
        FB.TTS_FACTORY = FB.VieNeu
        os.environ["VIENEU_PY"] = os.path.join(self.tmp, "khong_co", "python")
        with self.assertRaises(FB.BuildError) as cm:
            FB.cmd_voice("TST01")
        self.assertEqual(cm.exception.code, FB.EXIT_BLOCKED_VOICE)
        self.assertIn("BLOCKED_VOICE", str(cm.exception))

    def test_gate_blocks_batch_films(self):
        Path(os.environ["FILM_BUILD_VOICE_GATE"]).write_text("## Trạng thái cổng\n\n**PENDING_LISTEN**\n", encoding="utf-8")
        FB.write_plan("TST01")
        with self.assertRaises(FB.BuildError) as cm:
            FB.cmd_voice("TST01")
        self.assertEqual(cm.exception.code, FB.EXIT_GATE)
        man = FB.cmd_voice("TST01", allow_pending_gate=True)
        self.assertTrue(man["gate"]["override"])


@unittest.skipUnless(HAS_FFMPEG, "cần ffmpeg")
class TestRenderMix(Base):
    def test_checkpoint_skip_and_crash_resume(self):
        FB.write_plan("TST01")
        FB.cmd_voice("TST01")
        os.environ["STUB_FAIL"] = "TST01-S01"
        with self.assertRaises(FB.BuildError):
            FB.cmd_render("TST01")
        self.assertEqual(self.calls(), ["TB1-S01"])                 # đoạn kia vẫn xong
        self.assertFalse(os.path.exists(FB.seg_paths("TST01", "TST01-S01")["done"]))
        del os.environ["STUB_FAIL"]
        FB.cmd_render("TST01", jobs=2)
        self.assertEqual(sorted(self.calls()), ["TB1-S01", "TST01-S01"])   # chỉ dựng lại đoạn lỗi
        res = FB.cmd_render("TST01")
        self.assertTrue(all(r["skipped"] for r in res))
        self.assertEqual(len(self.calls()), 2)
        FB.cmd_render("TST01", segments="TST01-S02", force=True)    # chọn theo cảnh cha của trận
        self.assertEqual(self.calls()[-1], "TB1-S01")
        done = rjson(FB.seg_paths("TST01", "TST01-S02__TB1-S01")["done"])
        self.assertTrue(done["event_log"].endswith(".events.json"))

    def test_mix_and_qa_small_film(self):
        FB.write_plan("TST01")
        FB.cmd_voice("TST01")
        FB.cmd_render("TST01")
        mix = FB.cmd_mix("TST01")
        mp4 = os.path.join(FB.film_dir("TST01"), "TST01.mp4")
        self.assertTrue(os.path.exists(mp4))
        self.assertTrue(mix["video"]["stream_copy"])
        qa = FB.cmd_qa("TST01")
        ck = qa["checks"]
        for k in ("files", "duration", "video_stream", "audio_stream", "ai_voice_label", "faststart", "decode",
                  "true_peak", "srt_format", "srt_in_film", "srt_sync", "frames"):
            self.assertTrue(ck[k]["ok"], (k, ck[k]))
        self.assertLessEqual(abs(ck["loudness"]["I_lufs"] + 14.0), 1.5, ck["loudness"])
        self.assertIn(qa["qa_status"], ("AUTO_PASS_PENDING_REVIEW", "FAIL_AUTO"))
        self.assertNotEqual(qa["qa_status"], "PASS")          # không tự đạt khi chưa có người xem
        rows = list(csv.reader(io.StringIO(Path(os.environ["FILM_BUILD_MANIFEST"]).read_text(encoding="utf-8-sig"))))
        row = dict(zip(rows[0], next(r for r in rows if r[0] == "TST01")))
        self.assertEqual(row["qa_status"], qa["qa_status"])
        self.assertEqual(row["export_path"], FB.rel(mp4))
        # đổi mốc giọng → đoạn có thoại phải dựng lại, mix từ chối bản cũ
        man = rjson(FB.voice_manifest_path("TST01"))
        man["cue_timing"]["TST01-S01"][0]["start_ms"] += 100
        wjson(FB.voice_manifest_path("TST01"), man)
        with self.assertRaises(FB.BuildError):
            FB.cmd_mix("TST01")
        n = len(self.calls())
        FB.cmd_render("TST01")
        self.assertEqual(self.calls()[n:], ["TST01-S01"])           # trận không đổi → giữ checkpoint


if __name__ == "__main__":
    unittest.main()
