#!/usr/bin/env python3
"""Nghe lại bản phối cuối bằng nhận dạng giọng nói (faster-whisper, offline, CPU) và so với phụ đề SRT.

Dùng để kiểm hai điều mà đo loudness không nói được:
  1. lời còn nghe rõ trên nền nhạc/tiếng động (CER của lời nhận dạng so với chữ phụ đề, theo từng khối);
  2. phụ đề khớp thời điểm lời nói (độ lệch đầu khối SRT so với từ nhận dạng đầu tiên trùng chữ).

Chạy bằng Python trong venv của VieNeu-TTS (có faster-whisper và model large-v3-turbo đã tải):
  ~/.vieneu-tts/venv/bin/python tools/asr_sync_check.py out/films/PILOT_P13/PILOT_P13.mp4 \
      out/films/PILOT_P13/PILOT_P13.srt --out out/films/PILOT_P13/qa/asr_sync.json

Không gọi mạng, không API trả phí. Chỉ đọc file; ghi một báo cáo JSON.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import unicodedata

MODEL_DIR = os.path.expanduser("~/.vieneu-tts/models/whisper-large-v3-turbo")


def norm(t):
    t = unicodedata.normalize("NFC", t.lower())
    t = re.sub(r"[^\w\s]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def cer(ref, hyp):
    r, h = norm(ref).replace(" ", ""), norm(hyp).replace(" ", "")
    if not r:
        return 0.0
    prev = list(range(len(h) + 1))
    for i, rc in enumerate(r, 1):
        cur = [i] + [0] * len(h)
        for j, hc in enumerate(h, 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (rc != hc))
        prev = cur
    return prev[-1] / len(r)


def parse_srt(path):
    blocks = []
    for chunk in re.split(r"\n\s*\n", open(path, encoding="utf-8").read().strip()):
        lines = chunk.strip().splitlines()
        if len(lines) < 3:
            continue
        m = re.match(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)", lines[1])
        if not m:
            continue
        g = [int(x) for x in m.groups()]
        a = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
        b = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
        blocks.append({"i": int(lines[0]), "start": a, "end": b, "text": " ".join(lines[2:])})
    return blocks


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("media")
    ap.add_argument("srt")
    ap.add_argument("--out")
    ap.add_argument("--max-cer", type=float, default=0.25, help="ngưỡng CER trung bình (tên riêng làm CER tăng)")
    ap.add_argument("--max-offset", type=float, default=0.6, help="ngưỡng lệch đầu khối (giây)")
    args = ap.parse_args()
    from faster_whisper import WhisperModel

    with tempfile.TemporaryDirectory() as td:
        wav = os.path.join(td, "a.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", args.media, "-ac", "1", "-ar", "16000", wav], check=True)
        model = WhisperModel(MODEL_DIR, device="cpu", compute_type="int8", cpu_threads=os.cpu_count() or 4)
        import numpy as np
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                             check=True, capture_output=True).stdout
        audio = np.frombuffer(raw, dtype=np.float32)   # mảng thay cho đường dẫn: bản av trong venv không nhận
        segs, _ = model.transcribe(audio, language="vi", word_timestamps=True, vad_filter=True, beam_size=5)
        words = [{"s": float(w.start), "e": float(w.end), "w": w.word.strip()} for sg in segs for w in (sg.words or [])]

    blocks = parse_srt(args.srt)
    rows = []
    for b in blocks:
        inside = [w for w in words if w["e"] > b["start"] - 0.4 and w["s"] < b["end"] + 0.4]
        hyp = " ".join(w["w"] for w in inside)
        c = cer(b["text"], hyp)
        first_ref = norm(b["text"]).split(" ")[0] if norm(b["text"]) else ""
        off = None
        for w in inside:
            if norm(w["w"]) == first_ref:
                off = round(w["s"] - b["start"], 3)
                break
        rows.append({"block": b["i"], "start": b["start"], "ref": b["text"], "asr": hyp, "cer": round(c, 3),
                     "onset_offset_s": off})
    cers = [r["cer"] for r in rows]
    offs = [abs(r["onset_offset_s"]) for r in rows if r["onset_offset_s"] is not None]
    mean_cer = sum(cers) / max(1, len(cers))
    med_off = sorted(offs)[len(offs) // 2] if offs else None
    bad = [r for r in rows if r["cer"] > 0.5]
    rep = {
        "media": args.media, "srt": args.srt, "blocks": len(rows), "words_heard": len(words),
        "mean_cer": round(mean_cer, 3), "blocks_cer_gt_0.5": len(bad),
        "onset_matched": len(offs), "median_abs_onset_offset_s": med_off,
        "max_abs_onset_offset_s": max(offs) if offs else None,
        "ok": bool(mean_cer <= args.max_cer and (med_off is None or med_off <= args.max_offset)),
        "rows": rows,
    }
    if args.out:
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        json.dump(rep, open(args.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in rep.items() if k != "rows"}, ensure_ascii=False))
    for r in rows:
        if r["cer"] > 0.3:
            print(f"  khối {r['block']} @{r['start']:.1f}s CER {r['cer']:.2f}\n    SRT: {r['ref']}\n    ASR: {r['asr']}")
    return 0 if rep["ok"] else 2


if __name__ == "__main__":
    sys.exit(main())
