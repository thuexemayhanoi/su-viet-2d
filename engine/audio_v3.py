"""Provenance gate for preview mixes made with tools/v3_narrator.py."""

import hashlib
import json
import wave
from pathlib import Path

SPEAKER = "8435fe8b4052a28ef3b80f7caa51509149687eae25097f1677fa7bf98706dfaf"


def validate_cues(script, folder):
    folder = Path(folder)
    try:
        report = json.loads((folder / "qa_report.json").read_text())
        if (
            script.get("narrator") != "Ngọc Linh"
            or report["preset"] != "Ngọc Linh"
            or report["speaker_f32le"] != SPEAKER
            or report["engine"] != "VieNeu-TTS v3 Turbo ONNX int8"
            or not report["backbone"]
            or not report["version"]
            or report["status"] not in ("PENDING_LISTEN", "PASS")
        ):
            raise ValueError("Unknown narrator or invalid source")
        cues = script["subs"]
        if [s["vid"] for s in cues] != ["N00", "N01"]:
            raise ValueError("Expected both T21 preview cues, in order")
        for s in cues:
            key = s["vid"]
            path = folder / (key + ".wav")
            meta = report["cues"][key]
            if (
                s["text"].replace("938", "chín trăm ba mươi tám") != meta["text"]
                or hashlib.sha256(path.read_bytes()).hexdigest() != meta["sha256"]
            ):
                raise ValueError("Mismatched cue " + key)
            with wave.open(str(path)) as wav:
                duration = wav.getnframes() / wav.getframerate()
                if (
                    wav.getframerate() != 48000
                    or duration <= 0
                    or abs(duration - meta["seconds"]) > 0.001
                    or duration + 0.1 > s["dur"]
                    or duration + s["t"] + 0.1 > script["duration"]
                ):
                    raise ValueError("Invalid duration or sample rate " + key)
    except (OSError, KeyError, ValueError, TypeError, wave.Error, EOFError) as exc:
        raise ValueError(f"BLOCKED_VOICE: {exc}") from exc
    return report["status"]
