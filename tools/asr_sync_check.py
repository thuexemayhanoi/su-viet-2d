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


_HALLU = ("subscribe", "đăng ký kênh", "video hấp dẫn", "bỏ lỡ những video", "ghiền mì gõ", "cảm ơn các bạn đã theo dõi")


def _chunk_words(model, audio, a0, a1, lo, hi, sr, prompt, cond=True):
    segs, _ = model.transcribe(audio[a0:a1], language="vi", word_timestamps=True, vad_filter=True, beam_size=5,
                               initial_prompt=prompt or None, condition_on_previous_text=cond)
    got = []
    for sg in segs:
        if any(h in sg.text.lower() for h in _HALLU):
            continue     # câu "ảo giác" quen thuộc của whisper khi khúc mở đầu bằng nhạc/lặng
        for w in (sg.words or []):
            s0, e0 = float(w.start) + a0 / sr, float(w.end) + a0 / sr
            if lo <= (s0 + e0) / 2 < hi:
                got.append({"s": round(s0, 3), "e": round(e0, 3), "w": w.word.strip()})
    return got


def _cover(words, blocks, lo, hi):
    """tỉ lệ khối phụ đề có tâm trong [lo, hi) nghe được ít nhất một từ."""
    bs = [b for b in blocks if lo <= (b["start"] + b["end"]) / 2 < hi]
    if not bs:
        return 1.0
    ok = sum(1 for b in bs if any(w["e"] > b["start"] - 0.4 and w["s"] < b["end"] + 0.4 for w in words))
    return ok / len(bs)


def _chunked(model, audio, args, blocks, sr=16000, pad=10.0):
    """nghe theo khúc (đệm 10 s hai đầu, chỉ giữ từ có tâm trong lõi khúc; lời cuối khúc trước làm ngữ cảnh
    initial_prompt); khúc nghe được dưới 70 % khối phụ đề thì nghe lại với khúc lùi 30 s, không ngữ cảnh, giữ bản
    phủ nhiều hơn. Lưu từng khúc vào <thư mục --out>/asr_chunks/<khóa media>/ để chạy tiếp sau khi máy khởi động lại.
    22/12: bản đầu (đệm 4 s, không ngữ cảnh) ở P08 khúc 2 nghe ra "Hãy subscribe cho kênh…" và bỏ sót 300–345 s."""
    st = os.stat(args.media)
    key = f"v2_{os.path.basename(args.media)}_{st.st_size}_{int(st.st_mtime)}_{int(args.chunk_s)}"
    cdir = os.path.join(os.path.dirname(args.out or args.media) or ".", "asr_chunks", key)
    os.makedirs(cdir, exist_ok=True)
    n = len(audio)
    step = int(args.chunk_s * sr)
    words = []
    for k, c0 in enumerate(range(0, n, step)):
        cp = os.path.join(cdir, f"chunk_{k:03d}.json")
        if os.path.exists(cp):
            words += json.load(open(cp, encoding="utf-8"))
            continue
        lo, hi = c0 / sr, (c0 + step) / sr
        prompt = " ".join(w["w"] for w in words[-40:])
        a0, a1 = max(0, c0 - int(pad * sr)), min(n, c0 + step + int(pad * sr))
        got = _chunk_words(model, audio, a0, a1, lo, hi, sr, prompt)
        cv = _cover(got, blocks, lo, hi)
        if cv < 0.7:
            b0 = max(0, c0 - int((pad + 30.0) * sr))
            # lượt nghe lại không lấy câu trước làm điều kiện (một câu ảo giác không lan sang cả khúc: máy 2 P20 khúc 8).
            # Chỉ dùng khi khúc nghe thiếu: thử trên 11 phút đầu P08/P09, tắt điều kiện cho mọi khúc làm CER xấu đi
            # (0,21 → 0,25 và 0,50)
            alt = _chunk_words(model, audio, b0, a1, lo, hi, sr, "", cond=False)
            cv2 = _cover(alt, blocks, lo, hi)
            print(f"  khúc {k} ({lo:.0f}–{hi:.0f} s) phủ {cv:.2f} → nghe lại {cv2:.2f}", file=sys.stderr)
            if cv2 > cv:
                got = alt
        tmp = cp + ".tmp"
        json.dump(got, open(tmp, "w", encoding="utf-8"), ensure_ascii=False)
        os.replace(tmp, cp)
        words += got
    return _gapfill(model, audio, words, blocks, cdir, sr)


def _heard(words, b):
    return any(w["e"] > b["start"] - 0.4 and w["s"] < b["end"] + 0.4 for w in words)


def _gapfill(model, audio, words, blocks, cdir, sr=16000):
    """nghe lại riêng những chỗ có khối phụ đề không nghe được chữ nào (gộp các khối rỗng cách nhau < 10 s thành
    một cửa sổ, đệm 15 s, rồi 30 s nếu vẫn rỗng; không ngữ cảnh, có VAD). 22/12: khúc 300 s bỏ sót lời ở P07
    3507–3520 s, P09 1931–1937 s, P26 1479–1516 s (máy 3); nghe riêng cửa sổ quanh đó thì đủ lời."""
    empty = [b for b in blocks if not _heard(words, b)]
    runs = []
    for b in empty:
        if runs and b["start"] - runs[-1][1] < 10.0:
            runs[-1][1] = b["end"]
        else:
            runs.append([b["start"], b["end"]])
    n = len(audio)
    for r0, r1 in runs:
        gp = os.path.join(cdir, f"gap_{r0:.2f}_{r1:.2f}.json")
        if os.path.exists(gp):
            got = json.load(open(gp, encoding="utf-8"))
        else:
            got = []
            for pad in (15.0, 30.0):
                a0, a1 = max(0, int((r0 - pad) * sr)), min(n, int((r1 + pad) * sr))
                got = _chunk_words(model, audio, a0, a1, r0 - 0.5, r1 + 0.5, sr, "", cond=False)
                if got:
                    break
            json.dump(got, open(gp, "w", encoding="utf-8"), ensure_ascii=False)
        print(f"  nghe lại chỗ rỗng {r0:.1f}–{r1:.1f} s: {len(got)} từ", file=sys.stderr)
        if got:
            words = [w for w in words if not (r0 - 0.5 <= (w["s"] + w["e"]) / 2 < r1 + 0.5)] + got
    return sorted(words, key=lambda w: w["s"])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("media")
    ap.add_argument("srt")
    ap.add_argument("--out")
    ap.add_argument("--max-cer", type=float, default=0.25, help="ngưỡng CER trung bình (tên riêng làm CER tăng)")
    ap.add_argument("--max-offset", type=float, default=0.6, help="ngưỡng lệch đầu khối (giây)")
    ap.add_argument("--chunk-s", type=float, default=300.0,
                    help="nghe theo khúc N giây, lưu từng khúc để chạy tiếp sau khi máy khởi động lại (0 = cả file một lượt)")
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
        if args.chunk_s and args.chunk_s > 0:
            words = _chunked(model, audio, args, parse_srt(args.srt))
        else:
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
