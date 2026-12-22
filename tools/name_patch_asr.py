"""Nghe lại các khúc tiếng (WAV 16 kHz) bằng faster-whisper offline, không gợi ý chữ (không initial_prompt),
để name_patch kiểm câu mới thật sự được đọc trên bản phối cuối. Chạy bằng Python trong venv VieNeu-TTS.

  python name_patch_asr.py req.json res.json      # req: {"items": [{"id", "wav"}]} → res: {"items": [{"id", "text"}]}
"""
import json
import os
import sys

MODEL_DIR = os.path.expanduser("~/.vieneu-tts/models/whisper-large-v3-turbo")


def main():
    import soundfile as sf
    from faster_whisper import WhisperModel
    req = json.load(open(sys.argv[1], encoding="utf-8"))
    model = WhisperModel(MODEL_DIR, device="cpu", compute_type="int8", cpu_threads=os.cpu_count() or 4)
    out = []
    for it in req["items"]:
        audio, sr = sf.read(it["wav"], dtype="float32")      # không qua PyAV (bản av trong venv không nhận)
        if audio.ndim > 1 or sr != 16000:                     # whisper cần mono 16 kHz
            import subprocess
            import numpy as np
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", it["wav"], "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                                 capture_output=True, check=True).stdout
            audio = np.frombuffer(raw, dtype=np.float32)
        segs, _ = model.transcribe(audio, language="vi", beam_size=5, vad_filter=False,
                                   condition_on_previous_text=False)
        out.append({"id": it["id"], "text": " ".join(s.text.strip() for s in segs).strip()})
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        json.dump({"items": out}, f, ensure_ascii=False)


if __name__ == "__main__":
    main()
