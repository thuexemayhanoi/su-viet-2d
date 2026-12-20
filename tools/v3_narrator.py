"""VIENEU_SCRIPT for the two narration cues in the T21 preview, CPU only.

Use locally provisioned VieNeu 3.9.0 with its ONNX int8 files and cached
OpenMOSS codec. Never infer another speaker or mark listening QA complete.
"""

import hashlib
import json
import os
import sys
from importlib.metadata import version
from pathlib import Path

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    import numpy as np
    import onnxruntime as ort
    import soundfile as sf

    ort.disable_telemetry_events()
    from vieneu.v3turbo import V3TurboVieNeuTTS

    lines = json.loads(Path(sys.argv[2]).read_text())
    ids = [x["id"] for x in lines]
    if (
        sys.argv[1] != "lines"
        or ids != ["N00", "N01"]
        or any(x["voice"] != "Ngọc Linh" or x["speed"] != 1 for x in lines)
    ):
        raise ValueError(
            "Only the two original Ngọc Linh preview cues at 1x are supported"
        )
    output = Path(sys.argv[3])
    output.mkdir(exist_ok=True, parents=True)
    model = Path(os.environ["VIENEU_ONNX_DIR"])
    tts = V3TurboVieNeuTTS(
        onnx_dir=str(model), device="cpu", threads=3, precision="int8"
    )
    if "Ngọc Linh" not in dict(tts.list_preset_voices()).values():
        raise ValueError("Missing Ngọc Linh preset")
    voice = tts.get_preset_voice("Ngọc Linh")
    fingerprint = hashlib.sha256(
        np.asarray(voice["speaker_emb"], dtype="<f4").tobytes()
    ).hexdigest()
    report = {
        "status": "PENDING_LISTEN",
        "engine": "VieNeu-TTS v3 Turbo ONNX int8",
        "version": version("vieneu"),
        "preset": "Ngọc Linh",
        "speaker_f32le": fingerprint,
        "backbone": digest(model / "vieneu_backbone_shared.data"),
        "cues": {},
    }
    durations = {}
    for i, line in enumerate(lines):
        np.random.seed(938 + i)
        text = line["text"].replace("938", "chín trăm ba mươi tám")
        wav = tts.infer(text=text, voice=voice)
        if not np.isfinite(wav).all() or np.max(np.abs(wav)) < 0.01:
            raise ValueError("Invalid waveform")
        path = output / (line["id"] + ".wav")
        sf.write(path, wav, tts.sample_rate)
        durations[line["id"]] = sf.info(path).duration
        report["cues"][line["id"]] = {
            "text": text,
            "sha256": digest(path),
            "seconds": durations[line["id"]],
        }
    (output / "dur.json").write_text(json.dumps(durations))
    (output / "qa_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2)
    )


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001 - CLI boundary, always exits with a failure code
        sys.exit(f"BLOCKED_VOICE: {exc}")
