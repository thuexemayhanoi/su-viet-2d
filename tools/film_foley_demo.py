# -*- coding: utf-8 -*-
"""Nghe thử và đo các lớp tiếng mới (tools/film_foley.py) – chạy CPU, không gọi API, không TTS.

  python3 tools/film_foley_demo.py                    # 60 s mỗi tiếng + 3 cảnh 90 s, ghi vào out/audio_demo/
  python3 tools/film_foley_demo.py --only bat,chim     # vài tiếng
  python3 tools/film_foley_demo.py --no-scenes
  python3 tools/film_foley_demo.py --voice-dir out/films/PILOT_P13/voice/cues

Mỗi tiếng: <tên>.wav (PCM 24-bit, đúng mức đặt trong phim, trước khi master) và <tên>.mp3 (nâng về −20 LUFS để nghe).
Mật độ sự kiện ×4 so với trong phim để 60 s nghe đủ các biến thể. Hướng âm thanh đi qua bảng từ khóa của
film_audio như trong phim.

Cảnh 90 s (P01-S02, P07-S03, P07-S06): lịch cue thật của kế hoạch phim, hướng âm thanh/preset/seed thật; tiếng nói là
WAV giữ chỗ lấy từ phim thử PILOT_P13 (giọng MC Ngọc Linh + vai, VieNeu-TTS, đã sinh sẵn), chỉ để đo mức nền dưới lời –
không phải lời của P01/P07, không phát hành. Không có thư mục giọng thì trộn không lời.

Đo (report.json): ebur128 (I, LRA, TP), astats (DC, đỉnh, RMS), số mẫu chạm 0 dBFS, năng lượng > 10 kHz so với toàn
dải, mức nền dưới lời / trong khoảng lặng so với lời (cảnh 90 s, lấy từ film_audio.mix_segment).
"""
import argparse
import json
import os
import re
import sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for _p in (HERE, ROOT):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import film_audio as FA  # noqa: E402
import film_foley as FF  # noqa: E402

SR = FF.SR
DEMO_RATE = 4.0
# (tên file, mã, hướng âm thanh viết như kịch bản, preset)
DEMOS = (
    ("bat", "SFX:bat", "Tiếng bát sành, chén đặt nhẹ; bát gỗ; tiếng đồng chạm; nước rót", ""),
    ("but", "SFX:but", "Âm bút trên giấy; tiếng lật trang; giấy gấp; tiếng giấy", ""),
    ("chieng", "SFX:chieng", "Tiếng chiêng; chuông chùa; chuông nhỏ", ""),
    ("trong_le", "SFX:trong_le", "Trống nghi lễ chậm; trống đồng", ""),
    ("chim_ngay", "SFX:chim", "Tiếng chim, cu gáy", ""),
    ("chim_binh_minh", "SFX:chim", "Bình minh, chim hót ríu rít", ""),
    ("chim_nuoc", "SFX:chim", "Chim nước, cò, vạc, bói cá", ""),
    ("hoi_tho", "SFX:hoi_tho", "Tiếng thở nhẹ; thở dài; thở gấp", ""),
    ("tre", "SFX:tre", "Tre kẽo kẹt; gõ tre; tiếng nan đan; giỏ đặt xuống", ""),
    ("vai", "SFX:vai", "Vải sột soạt, tà áo; lá cờ bay phần phật", ""),
    ("con_trung", "AMB:con_trung", "Âm đêm, côn trùng; ếch nhái", ""),
    ("mua", "AMB:mua", "Mưa nhỏ; giọt nước nhỏ giọt; sấm xa", ""),
    ("mua_to", "AMB:mua", "Mưa rào", ""),
    ("la", "AMB:la", "Gió qua lá, lá khô xào xạc", ""),
    ("lau_say", "AMB:la", "Gió lau, lau sậy", ""),
    ("mai_cheo", "SFX:mai_cheo", "Mái chèo, nhịp chèo đều", ""),
    ("go", "SFX:go", "Tiếng gỗ chạm nhẹ; cửa gỗ kẽo kẹt; quét sân; mõ", ""),
    ("buoc", "SFX:buoc", "Tiếng bước chân đất; guốc; bước trên sỏi", ""),
    ("dan_day", "MUS:dan_day", "Đàn dây trầm; đàn bầu; đàn tranh", ""),
    ("nhac_tre", "SFX:tre", "Nhạc tre mềm", ""),
    ("sao_chu_de", "MUS:sao_chu_de", "Sáo mở chủ đề", ""),
)
SCENES = (("P01", "P01-S02"), ("P07", "P07-S03"), ("P07", "P07-S06"))
SCENE_SECONDS = 90.0


def ff(args):
    return FA.ff(args)


def astats(path):
    r = ff(["-nostats", "-i", path, "-af", "astats=measure_perchannel=none:measure_overall=DC_offset+Peak_level+RMS_level",
            "-f", "null", "-"])
    s = r.stderr
    g = lambda k: (lambda m: float(m.group(1)) if m else None)(re.search(k + r":\s+(-?[\d.]+|-inf)", s[s.rfind("Overall"):]))
    return {"dc_offset": g("DC offset"), "peak_db": g("Peak level dB"), "rms_db": g("RMS level dB")}


def hf_ratio_db(x):
    """năng lượng > 10 kHz so với toàn dải (dB), trung bình phổ Welch 8192 điểm."""
    x = np.asarray(x, np.float64)
    if x.ndim > 1:
        x = x.mean(1)
    k = 8192
    m = len(x) // k
    if m == 0:
        return None
    w = np.hanning(k)
    P = np.zeros(k // 2 + 1)
    for i in range(m):
        P += np.abs(np.fft.rfft(x[i * k:(i + 1) * k] * w)) ** 2
    f = np.fft.rfftfreq(k, 1 / SR)
    tot = P.sum() + 1e-30
    return float(10 * np.log10(P[f > 10000].sum() / tot + 1e-30))


def measure(path, x=None):
    if x is None:
        x, _ = sf.read(path, dtype="float64", always_2d=True)
    e = FA.ebur128(path)
    a = astats(path)
    return {"I_lufs": e["I"], "LRA": e["LRA"], "TP_dbtp": e["TP"], **a,
            "clipped_samples": int(np.sum(np.abs(x) >= 0.999)), "hf_above_10k_db": hf_ratio_db(x)}


def to_mp3(wav, mp3, target_i=-20.0, tp_max=-1.5):
    """MP3 để nghe: một mức tăng cố định (không nén) về target_i, nhưng không để đỉnh thật vượt tp_max."""
    e = FA.ebur128(wav)
    g = 0.0
    if e["I"] is not None and e["TP"] is not None:
        g = min(target_i - e["I"], tp_max - 0.5 - e["TP"])
    r = ff(["-y", "-loglevel", "error", "-i", wav, "-af", f"volume={g:.2f}dB", "-c:a", "libmp3lame", "-b:a", "192k", mp3])
    if r.returncode:
        raise RuntimeError(r.stderr[-600:])
    return round(g, 2)


def demo_sound(name, code, direction, preset, outdir, seconds=60.0, seed=20261221):
    spec = FA.ambience_spec(direction, preset)
    fol = {k: dict(v) for k, v in spec["foley"].items() if v["code"] == code or k in ("tre_nhac",) and code == "SFX:tre"}
    for v in fol.values():
        v["rate"] = v.get("rate", 1.0) * DEMO_RATE
        if v["code"] == "SFX:chieng":
            v["count"] = 6
    n = int(seconds * SR)
    if code == "MUS:sao_chu_de":                         # motif lặp mỗi 15 s
        y = np.zeros((n, 2), np.float32)
        rng = FF.layer_rng(seed, "demo:sao")
        for i, t in enumerate(np.arange(1.0, seconds - 6, 15.0)):
            FF.place(y, FF.s_sao_motif(rng, None, False, i % 2 == 1), t, -30.5 + 6.0, 0.0)
    else:
        o = FF.render_foley(fol, n, seed, None, music=True, music_level=-30.5, water=False)
        y = o["sfx"] + o["amb"] + o["mus"] + o["drums"] * 0.6
    wav = os.path.join(outdir, f"{name}.wav")
    sf.write(wav, y, SR, subtype="PCM_24")
    mp3 = os.path.join(outdir, f"{name}.mp3")
    g = to_mp3(wav, mp3)
    m = measure(wav, y)
    return {"name": name, "code": code, "direction": direction, "foley": fol, "wav": os.path.relpath(wav, ROOT),
            "mp3": os.path.relpath(mp3, ROOT), "mp3_gain_db": g, **m}


def pick_placeholders(slots, voice_dir):
    """chọn WAV giữ chỗ cho từng cue: narrator lấy file dài (MC), vai lấy file vai dài nhất vừa khung, tránh lặp."""
    files = []
    for p in sorted(os.listdir(voice_dir)):
        if p.endswith(".wav"):
            fp = os.path.join(voice_dir, p)
            files.append((fp, sf.info(fp).duration))
    narr = [f for f in files if f[1] > 15]
    char = [f for f in files if f[1] <= 15]
    used, out = set(), {}
    for c in slots:
        pool = narr if c["role"] == "narrator" else char
        fit = [f for f in pool if f[1] <= c["slot_s"] - 0.2 and f[0] not in used] or \
              [f for f in pool if f[1] <= c["slot_s"] - 0.2]
        if fit:
            best = max(fit, key=lambda f: f[1])
            used.add(best[0])
            out[c["vid"]] = best[0]
    return out


def demo_scene(fid, seg_id, outdir, voice_dir, seconds=SCENE_SECONDS):
    import film_build as FB
    plan = FB.build_plan(fid)
    seg = next(s for s in plan["segments"] if s["seg_id"] == seg_id)
    inp = FB.seg_audio_inputs(plan, seg, None, {})
    s0 = seg["plan_start_ms"]
    slots = []
    for c in plan["cues"]:
        if c["seg_id"] != seg_id:
            continue
        st = (c["start_ms"] - s0) / 1000.0
        if st + 0.5 < seconds:
            slots.append({"vid": c["vid"], "role": c["role"], "speaker": c["speaker"], "seg_start_s": st,
                          "slot_s": min((c["end_ms"] - c["start_ms"]) / 1000.0, seconds - st)})
    wavs = pick_placeholders(slots, voice_dir) if voice_dir and os.path.isdir(voice_dir) else {}
    timed = []
    for c in slots:
        if c["vid"] in wavs:
            pan = 0.0 if c["role"] == "narrator" else (-0.18 if int(FB.hobj(c["speaker"], 4), 16) % 2 else 0.18)
            timed.append({"vid": c["vid"], "role": c["role"], "seg_start_s": c["seg_start_s"], "pan": pan})
    spec = FA.ambience_spec(inp["direction"], inp["preset"], inp["battle"])
    seg90 = dict(seg, dur_ms=int(seconds * 1000))
    base = os.path.join(outdir, f"{seg_id}_90s")
    r = FA.mix_segment(seg90, timed, wavs, spec, base + ".premix.wav", base + ".voice.wav", seed=inp["seed"],
                       first=True, last=True)
    x, _ = sf.read(base + ".premix.wav", dtype="float32", always_2d=True)
    x = x[:r["samples"]]
    sf.write(base + ".premix.wav", x, SR, subtype="FLOAT")
    pre = measure(base + ".premix.wav", x)
    wd = os.path.join(outdir, f"_{seg_id}_master")
    os.makedirs(wd, exist_ok=True)
    m4a, mst = FA.master(base + ".premix.wav", wd, log=lambda *a: None)
    mp3 = base + ".mp3"
    ff(["-y", "-loglevel", "error", "-i", m4a, "-c:a", "libmp3lame", "-b:a", "192k", mp3])
    final = FA.ebur128(m4a)
    os.replace(m4a, base + ".m4a")
    try:
        os.rmdir(wd)
    except OSError:
        pass
    return {"seg_id": seg_id, "direction": inp["direction"], "preset": inp["preset"], "seed": inp["seed"],
            "sounds": spec["sounds"], "foley": spec["foley"], "music": spec["music"],
            "music_gaps_only": spec.get("music_gaps_only"), "cues": [dict(c, wav=os.path.relpath(wavs[c["vid"]], ROOT)
                                                                          if c["vid"] in wavs else None) for c in slots],
            "voice_placeholder": "WAV giữ chỗ từ PILOT_P13 (Ngọc Linh + vai, VieNeu-TTS), chỉ để đo mức",
            "mix": {k: r[k] for k in ("peak", "speech_rms_db", "speech_mix_db", "beds_rms_db", "foley_rms_db",
                                      "beds_under_speech_db", "beds_gap_db")},
            "premix": pre, "master_m4a": final, "master_gain": mst["final"],
            "files": {k: os.path.relpath(base + ext, ROOT) for k, ext in
                      (("premix", ".premix.wav"), ("voice_qa", ".voice.wav"), ("m4a", ".m4a"), ("mp3", ".mp3"))}}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default=os.path.join(ROOT, "out", "audio_demo"))
    ap.add_argument("--only", default="")
    ap.add_argument("--no-scenes", action="store_true")
    ap.add_argument("--no-sounds", action="store_true")
    ap.add_argument("--voice-dir", default=os.path.join(ROOT, "out", "films", "PILOT_P13", "voice", "cues"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    only = {s.strip() for s in a.only.split(",") if s.strip()}
    rep = {"foley_version": FF.FOLEY_VERSION, "audio_version": FA.AUDIO_VERSION, "sounds": [], "scenes": []}
    if not a.no_sounds:
        for name, code, d, pr in DEMOS:
            if only and name not in only:
                continue
            r = demo_sound(name, code, d, pr, a.out)
            rep["sounds"].append(r)
            print(f"{name:15s} I={r['I_lufs']} TP={r['TP_dbtp']} DC={r['dc_offset']} HF>10k={r['hf_above_10k_db']:.1f} dB "
                  f"clip={r['clipped_samples']}", flush=True)
    if not a.no_scenes:
        for fid, sid in SCENES:
            if only and sid not in only:
                continue
            r = demo_scene(fid, sid, a.out, a.voice_dir)
            rep["scenes"].append(r)
            mx = r["mix"]
            print(f"{sid}: {r['sounds']} | lời {mx['speech_mix_db']:.1f} dBFS, nền dưới lời {mx['beds_under_speech_db']}, "
                  f"nền lúc lặng {mx['beds_gap_db']} | master {r['master_m4a']}", flush=True)
    with open(os.path.join(a.out, "report.json"), "w", encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, indent=1, default=float)
    print("→", os.path.relpath(os.path.join(a.out, "report.json"), ROOT))


if __name__ == "__main__":
    main()
